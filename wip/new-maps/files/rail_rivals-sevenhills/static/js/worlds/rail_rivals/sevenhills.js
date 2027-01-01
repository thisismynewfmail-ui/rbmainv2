/* Rail Rivals -- Seven Hills (app/game/maps/events/rail_rivals/sevenhills.py).

   One script for the line, loaded with the game after the world's own and
   on the world page for its picture:

   * its sounds: water filling a tank and gushing out of one, the great
     wheel, tram bells, a guitar and a voice from a window, gulls, the
     station's chime, a ball against a wall, a sardine grill;
   * its painted faces (decals): azulejos in a dozen patterns, windows,
     doors and shop fronts, wrought iron, roof tiles, the wave pavements,
     sardine tins, the station's murals of every railroad that ever raced;
   * its twist as the Game View draws it (RailTwists.waterlift, for the
     plugin in rail_rivals.js): the counterweight cars with the water
     showing in their tanks, the cables, the wheels, the valves and the
     drain cocks, the rings that say what E does, the gauges on the HUD;
   * its moving scenery (rigs): the ferry, the trams (one of them never
     quite gets there), washing, garlands, cascades, cats in windows, a
     wedding, a football game, a fado singer, the giant rooster over the
     river, and the rest of a city on its feast day;
   * its arrival scene and its world-page picture. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function mix(a, b, k) { return a + (b - a) * k; }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function h1(n) { var s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
  function seeded(n) {
    var x = (n * 2654435761) % 4294967296;
    return function () { x = (x * 1664525 + 1013904223) % 4294967296; return x / 4294967296; };
  }

  // the city's colours
  var LIME = '#f5eddb', WHITE = '#fdf9f0', COBALT = '#1f52b0', NAVY = '#17336e', SKY = '#86bdf0', LEMON = '#ffd23a';
  var OCHRE = '#f0ab3c', TERRA = '#cf6439', TERRA_DARK = '#a94c2b', IRON = '#1f5148', IRON_DARK = '#2a2f38';
  var BRASS = '#e8b23a', RED = '#d8322a', LEAF = '#3f8a3a';

  // ============================================================= decals
  /* The city's painted faces, drawn once into the atlas the first time
     anything asks for them (a map part names them in its "dec"). */
  var T = global.Textures;
  var S = (T && T.CELL) || 128;
  function painter(name, fn) { if (T && T.registerPainter) T.registerPainter(name, fn); }

  function dot(c, x, y, r, col) { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); }
  function ring(c, x, y, r, w, col) { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.arc(x, y, r, 0, TAU); c.stroke(); }
  function poly(c, pts, col) {
    c.fillStyle = col; c.beginPath();
    for (var i = 0; i < pts.length; i++) c[i ? 'lineTo' : 'moveTo'](pts[i][0], pts[i][1]);
    c.closePath(); c.fill();
  }
  function star(c, x, y, r, inner, n, col, turn) {
    var pts = [];
    for (var i = 0; i < n * 2; i++) {
      var a = i / (n * 2) * TAU + (turn || 0), q = i % 2 ? inner : r;
      pts.push([x + Math.cos(a) * q, y + Math.sin(a) * q]);
    }
    poly(c, pts, col);
  }

  /* Azulejos: a pattern is one tile's drawing, laid n by n in the cell with
     a hairline of grout between, so a sheet of them butts against the next. */
  function azulejo(name, n, ground, draw, odd) {
    painter(name, function (c) {
      var s = S / n;
      for (var i = 0; i < n; i++) {
        for (var j = 0; j < n; j++) {
          c.save();
          c.beginPath(); c.rect(i * s, j * s, s, s); c.clip();
          c.translate(i * s + s / 2, j * s + s / 2);
          if (odd && i === odd[0] && j === odd[1]) c.rotate(Math.PI);
          c.fillStyle = ground; c.fillRect(-s / 2, -s / 2, s, s);
          draw(c, s, i, j);
          c.restore();
          c.strokeStyle = 'rgba(70,80,110,0.28)'; c.lineWidth = 1;
          c.strokeRect(i * s + 0.5, j * s + 0.5, s, s);
        }
      }
    });
  }
  function corners(c, s, r, col) {
    [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(function (k) { dot(c, k[0] * s / 2, k[1] * s / 2, r, col); });
  }
  // a cobalt star between quarter rings
  function az1(c, s) {
    corners(c, s, s * 0.36, COBALT); corners(c, s, s * 0.26, WHITE); corners(c, s, s * 0.13, LEMON);
    star(c, 0, 0, s * 0.33, s * 0.14, 8, COBALT, Math.PI / 8); dot(c, 0, 0, s * 0.1, WHITE); dot(c, 0, 0, s * 0.05, OCHRE);
  }
  azulejo('sh_az1', 4, '#f7fbff', az1);
  // lozenges
  azulejo('sh_az2', 4, '#cfe2f6', function (c, s) {
    poly(c, [[0, -s / 2], [s / 2, 0], [0, s / 2], [-s / 2, 0]], WHITE);
    poly(c, [[0, -s * 0.3], [s * 0.3, 0], [0, s * 0.3], [-s * 0.3, 0]], COBALT);
    poly(c, [[0, -s * 0.15], [s * 0.15, 0], [0, s * 0.15], [-s * 0.15, 0]], '#9fc8f2');
    corners(c, s, s * 0.12, NAVY);
  });
  // green leaves
  azulejo('sh_az3', 4, '#f4faf0', function (c, s) {
    c.fillStyle = '#2f9466';
    for (var k = 0; k < 4; k++) {
      c.save(); c.rotate(k * Math.PI / 2 + Math.PI / 4);
      c.beginPath(); c.ellipse(s * 0.34, 0, s * 0.3, s * 0.13, 0, 0, TAU); c.fill();
      c.restore();
    }
    dot(c, 0, 0, s * 0.11, OCHRE); corners(c, s, s * 0.14, '#1f6e8c');
  });
  // pinwheels
  azulejo('sh_az4', 4, '#fafdff', function (c, s) {
    for (var k = 0; k < 4; k++) {
      c.save(); c.rotate(k * Math.PI / 2);
      poly(c, [[0, 0], [s / 2, 0], [s / 2, -s / 2]], k % 2 ? COBALT : '#3f86d8');
      c.restore();
    }
    dot(c, 0, 0, s * 0.08, WHITE);
  });
  // flowers on deep blue
  azulejo('sh_az5', 4, '#2458b8', function (c, s) {
    for (var k = 0; k < 4; k++) {
      c.save(); c.rotate(k * Math.PI / 2);
      c.fillStyle = WHITE; c.beginPath(); c.ellipse(s * 0.2, 0, s * 0.17, s * 0.12, 0, 0, TAU); c.fill();
      c.fillStyle = '#9fc8f2'; c.beginPath(); c.ellipse(s * 0.2, 0, s * 0.09, s * 0.05, 0, 0, TAU); c.fill();
      c.restore();
    }
    dot(c, 0, 0, s * 0.09, LEMON); corners(c, s, s * 0.2, WHITE); corners(c, s, s * 0.11, NAVY);
  });
  // yellow rings
  azulejo('sh_az6', 4, '#fff6d8', function (c, s) {
    ring(c, 0, 0, s * 0.34, s * 0.09, OCHRE);
    [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(function (k) { ring(c, k[0] * s / 2, k[1] * s / 2, s * 0.34, s * 0.09, '#f7c948'); });
    dot(c, 0, 0, s * 0.1, COBALT); corners(c, s, s * 0.1, COBALT);
  });
  // rose lattice
  azulejo('sh_az7', 4, '#fdf0ea', function (c, s) {
    poly(c, [[0, -s * 0.42], [s * 0.2, 0], [0, s * 0.42], [-s * 0.2, 0]], '#d9596a');
    poly(c, [[-s * 0.42, 0], [0, -s * 0.2], [s * 0.42, 0], [0, s * 0.2]], '#d9596a');
    dot(c, 0, 0, s * 0.12, '#fbe0a0'); corners(c, s, s * 0.15, '#2f6f8f'); corners(c, s, s * 0.07, WHITE);
  });
  // fish scales
  azulejo('sh_az8', 4, '#1f7f88', function (c, s) {
    [[0, -s / 2], [-s / 2, 0], [s / 2, 0], [0, s / 2]].forEach(function (p) {
      dot(c, p[0], p[1] - s * 0.02, s * 0.5, '#d8f2ee'); dot(c, p[0], p[1] - s * 0.06, s * 0.42, '#36a7ab');
      dot(c, p[0], p[1] - s * 0.12, s * 0.27, '#8fd8d2');
    });
  });
  // a running wave, for a band along a wall
  painter('sh_az9', function (c) {
    c.fillStyle = '#f7fbff'; c.fillRect(0, 0, S, S);
    c.fillStyle = COBALT; c.fillRect(0, 0, S, 12); c.fillRect(0, S - 12, S, 12);
    c.fillStyle = LEMON; c.fillRect(0, 14, S, 5); c.fillRect(0, S - 19, S, 5);
    for (var k = 0; k < 2; k++) {
      var x = k * 64;
      c.strokeStyle = COBALT; c.lineWidth = 9; c.lineCap = 'round';
      c.beginPath(); c.moveTo(x - 6, 92); c.bezierCurveTo(x + 16, 92, x + 14, 34, x + 38, 36);
      c.bezierCurveTo(x + 58, 38, x + 54, 70, x + 40, 66); c.bezierCurveTo(x + 32, 62, x + 36, 52, x + 42, 54); c.stroke();
      c.lineWidth = 6; c.beginPath(); c.moveTo(x + 14, 92); c.lineTo(x + 72, 92); c.stroke();
      dot(c, x + 58, 78, 4, '#3f86d8');
    }
    c.strokeStyle = 'rgba(70,80,110,0.3)'; c.lineWidth = 1;
    for (k = 1; k < 4; k++) { c.beginPath(); c.moveTo(k * 32, 0); c.lineTo(k * 32, S); c.stroke(); }
    c.beginPath(); c.moveTo(0, 64); c.lineTo(S, 64); c.stroke();
  });
  // orange stars
  azulejo('sh_az10', 4, '#fff1dc', function (c, s) {
    star(c, 0, 0, s * 0.46, s * 0.22, 4, '#e0752e', 0); star(c, 0, 0, s * 0.4, s * 0.17, 4, '#8a4a2a', Math.PI / 4);
    dot(c, 0, 0, s * 0.11, '#fff1dc'); corners(c, s, s * 0.16, '#2f7f8f');
  });
  // olive basket weave
  azulejo('sh_az11', 4, '#f2f6e2', function (c, s, i, j) {
    c.fillStyle = (i + j) % 2 ? '#7f9a3e' : '#a9bf5e';
    for (var k = -1; k <= 1; k++) {
      if ((i + j) % 2) c.fillRect(-s * 0.44, k * s * 0.3 - s * 0.1, s * 0.88, s * 0.2);
      else c.fillRect(k * s * 0.3 - s * 0.1, -s * 0.44, s * 0.2, s * 0.88);
    }
  });
  /* The perfect wall: a little boat on every tile, all of them the same way
     up -- and the same again with one that is not. */
  function boat(c, s) {
    c.strokeStyle = COBALT; c.lineWidth = s * 0.05; c.strokeRect(-s * 0.4, -s * 0.4, s * 0.8, s * 0.8);
    corners(c, s, s * 0.14, COBALT);
    poly(c, [[-s * 0.28, s * 0.1], [s * 0.28, s * 0.1], [s * 0.17, s * 0.25], [-s * 0.17, s * 0.25]], COBALT);
    poly(c, [[-s * 0.02, -s * 0.3], [-s * 0.02, s * 0.06], [-s * 0.24, s * 0.06]], '#3f86d8');
    poly(c, [[s * 0.03, -s * 0.24], [s * 0.03, s * 0.06], [s * 0.2, s * 0.06]], OCHRE);
    c.fillStyle = '#7fb4ea'; c.fillRect(-s * 0.32, s * 0.29, s * 0.64, s * 0.05);
  }
  azulejo('sh_azb', 4, '#f7fbff', boat);
  azulejo('sh_azbx', 4, '#f7fbff', boat, [2, 1]);

  // ---- plaster, roof tiles, wrought iron, awnings
  painter('sh_plaster', function (c) {
    var rnd = seeded(41);
    c.clearRect(0, 0, S, S);
    var g = c.createLinearGradient(0, 0, 0, S);
    g.addColorStop(0, 'rgba(255,255,255,0.20)'); g.addColorStop(0.5, 'rgba(255,255,255,0)');
    g.addColorStop(1, 'rgba(120,80,50,0.20)');
    c.fillStyle = g; c.fillRect(0, 0, S, S);
    for (var i = 0; i < 26; i++) {
      c.fillStyle = rnd() < 0.5 ? 'rgba(255,255,255,0.13)' : 'rgba(110,80,60,0.09)';
      c.beginPath(); c.ellipse(rnd() * S, rnd() * S, 6 + rnd() * 20, 3 + rnd() * 9, rnd() * 3, 0, TAU); c.fill();
    }
    c.strokeStyle = 'rgba(90,60,40,0.22)'; c.lineWidth = 1;
    for (i = 0; i < 5; i++) {
      var x = rnd() * S, y = rnd() * S; c.beginPath(); c.moveTo(x, y);
      for (var k = 0; k < 4; k++) { x += (rnd() - 0.5) * 16; y += rnd() * 12; c.lineTo(x, y); }
      c.stroke();
    }
    // a patch where the plaster has come away from the bricks
    c.fillStyle = 'rgba(190,96,60,0.55)';
    c.beginPath(); c.ellipse(24, 100, 11, 7, 0.3, 0, TAU); c.fill();
    c.fillStyle = 'rgba(255,240,220,0.35)';
    for (i = 0; i < 4; i++) c.fillRect(14, 95 + i * 4, 21, 1);
  });
  painter('sh_roof', function (c) {
    c.clearRect(0, 0, S, S);
    for (var i = 0; i < 16; i++) {
      c.fillStyle = 'rgba(70,18,4,0.42)'; c.fillRect(i * 8, 0, 2.4, S);
      c.fillStyle = 'rgba(255,226,190,0.30)'; c.fillRect(i * 8 + 4, 0, 2.2, S);
    }
    c.fillStyle = 'rgba(70,18,4,0.20)';
    for (i = 0; i < 4; i++) c.fillRect(0, i * 32 + 28, S, 3);
  });
  painter('sh_iron', function (c) {
    c.clearRect(0, 0, S, S);
    c.strokeStyle = '#1c2b2a'; c.fillStyle = '#1c2b2a'; c.lineCap = 'round';
    c.fillRect(0, S - 12, S, 7); c.fillRect(0, 2, S, 6); c.fillRect(0, 26, S, 4);
    c.lineWidth = 5;
    for (var i = 0; i < 9; i++) { c.beginPath(); c.moveTo(i * 16, 28); c.lineTo(i * 16, S - 8); c.stroke(); }
    c.lineWidth = 4;
    for (i = 0; i < 4; i++) {
      var x = i * 32 + 16;
      ring(c, x, 17, 7, 3, '#1c2b2a');
      c.beginPath(); c.moveTo(x, 104); c.bezierCurveTo(x - 20, 92, x - 14, 62, x, 74); c.stroke();
      c.beginPath(); c.moveTo(x, 104); c.bezierCurveTo(x + 20, 92, x + 14, 62, x, 74); c.stroke();
      dot(c, x, 74, 4, BRASS);
    }
  });
  painter('sh_awn', function (c) {
    c.clearRect(0, 0, S, S);
    c.fillStyle = '#fffaf0';
    for (var i = 0; i < 8; i += 2) c.fillRect(i * 16, 0, 16, S);
  });

  // ---- windows, all with the city's limestone round them
  function surround(c, draw) {
    c.fillStyle = '#f1e6cf'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#d9caa9'; c.fillRect(0, S - 9, S, 9); c.fillRect(0, 0, 4, S); c.fillRect(S - 4, 0, 4, S);
    c.fillStyle = '#fffaf0'; c.fillRect(4, 0, S - 8, 5);
    poly(c, [[S / 2 - 9, 0], [S / 2 + 9, 0], [S / 2 + 6, 14], [S / 2 - 6, 14]], '#e4d5b6');
    draw(c);
  }
  function panes(c, x, y, w, h, dark, cols, rows, bar) {
    var g = c.createLinearGradient(x, y, x + w, y + h);
    g.addColorStop(0, dark ? '#39536b' : '#9fd0ee'); g.addColorStop(0.5, dark ? '#24384c' : '#5d97c6');
    g.addColorStop(1, dark ? '#16222f' : '#38648f');
    c.fillStyle = g; c.fillRect(x, y, w, h);
    c.fillStyle = 'rgba(255,255,255,0.35)';
    c.beginPath(); c.moveTo(x + w * 0.1, y); c.lineTo(x + w * 0.42, y); c.lineTo(x, y + h * 0.5); c.lineTo(x, y + h * 0.16); c.fill();
    c.fillStyle = bar || '#fffdf6';
    for (var i = 0; i <= cols; i++) c.fillRect(x + (w - 4) * i / cols, y, 4, h);
    for (i = 0; i <= rows; i++) c.fillRect(x, y + (h - 4) * i / rows, w, 4);
  }
  function louvres(c, x, y, w, h, col) {
    c.fillStyle = col; c.fillRect(x, y, w, h);
    for (var i = 0; i < 11; i++) {
      c.fillStyle = 'rgba(0,0,0,0.28)'; c.fillRect(x + 4, y + 6 + i * (h - 10) / 11, w - 8, 3);
      c.fillStyle = 'rgba(255,255,255,0.22)'; c.fillRect(x + 4, y + 9 + i * (h - 10) / 11, w - 8, 2);
    }
    c.strokeStyle = 'rgba(0,0,0,0.35)'; c.lineWidth = 2; c.strokeRect(x + 1, y + 1, w - 2, h - 2);
  }
  function box(c, y, blooms) {
    c.fillStyle = '#b8562e'; c.fillRect(16, y, S - 32, 14); c.fillStyle = '#d87243'; c.fillRect(14, y - 3, S - 28, 5);
    var rnd = seeded(blooms.length * 7 + y);
    for (var i = 0; i < 26; i++) dot(c, 18 + rnd() * (S - 36), y - 4 - rnd() * 13, 5, i % 3 ? '#3f8a3a' : '#58a848');
    for (i = 0; i < 15; i++) dot(c, 18 + rnd() * (S - 36), y - 6 - rnd() * 13, 3.6, blooms[Math.floor(rnd() * blooms.length)]);
  }
  painter('sh_w1', function (c) {
    surround(c, function () {
      panes(c, 36, 16, 56, 100, false, 2, 3); louvres(c, 10, 16, 26, 100, '#2f8f5a'); louvres(c, 92, 16, 26, 100, '#2f8f5a');
    });
  });
  painter('sh_w2', function (c) {
    surround(c, function () { louvres(c, 14, 16, 49, 100, '#2f6fc4'); louvres(c, 65, 16, 49, 100, '#2f6fc4'); });
  });
  painter('sh_w3', function (c) {
    surround(c, function () {
      panes(c, 16, 16, 96, 100, true, 2, 2, '#a8402c');
      c.fillStyle = 'rgba(255,252,240,0.92)';
      c.beginPath(); c.moveTo(20, 20); c.quadraticCurveTo(50, 60, 22, 112); c.lineTo(20, 112); c.fill();
      c.beginPath(); c.moveTo(108, 20); c.quadraticCurveTo(78, 60, 106, 112); c.lineTo(108, 112); c.fill();
      c.fillStyle = '#a8402c'; c.fillRect(62, 16, 5, 100); c.fillRect(16, 62, 96, 5);
    });
  });
  painter('sh_w4', function (c) {
    surround(c, function () { panes(c, 16, 16, 96, 100, false, 3, 4); box(c, 102, ['#e8344a', '#ff6a7a', '#ff9ab0']); });
  });
  painter('sh_w5', function (c) {
    surround(c, function () {
      c.fillStyle = '#2a2230'; c.fillRect(16, 16, 96, 100);
      var g = c.createRadialGradient(76, 40, 4, 76, 40, 60);
      g.addColorStop(0, '#ffd98a'); g.addColorStop(1, 'rgba(255,200,110,0)');
      c.fillStyle = g; c.fillRect(16, 16, 96, 100);
      poly(c, [[66, 30], [86, 30], [92, 46], [60, 46]], '#e8783a'); c.fillStyle = '#5a3a2a'; c.fillRect(74, 16, 4, 14);
      louvres(c, 10, 16, 20, 100, '#e0a02e'); louvres(c, 98, 16, 20, 100, '#e0a02e'); box(c, 104, [LEMON, '#fff4d0', '#ff9d2e']);
    });
  });
  painter('sh_w6', function (c) {
    surround(c, function () {
      louvres(c, 14, 16, 49, 100, '#a8402c'); louvres(c, 65, 16, 49, 100, '#a8402c');
      // a quilt hung out over the sill to air
      var cols = ['#f2f0e8', '#e8567a', '#3f86d8', LEMON];
      for (var i = 0; i < 7; i++) for (var j = 0; j < 4; j++) { c.fillStyle = cols[(i + j) % 4]; c.fillRect(22 + i * 12, 76 + j * 12, 12, 12); }
    });
  });
  painter('sh_w7', function (c) {
    surround(c, function () {
      panes(c, 16, 16, 96, 100, true, 2, 3, '#f7f2e4');
      c.fillStyle = 'rgba(255,196,70,0.95)';
      c.beginPath(); c.moveTo(20, 18); c.lineTo(62, 18); c.bezierCurveTo(60, 60, 84, 70, 72, 112); c.lineTo(20, 112); c.fill();
      c.strokeStyle = 'rgba(200,120,20,0.6)'; c.lineWidth = 2;
      for (var i = 0; i < 4; i++) { c.beginPath(); c.moveTo(28 + i * 9, 18); c.quadraticCurveTo(30 + i * 10, 70, 30 + i * 12, 112); c.stroke(); }
    });
  });
  // the glazed doors onto a balcony
  painter('sh_w8', function (c) {
    surround(c, function () {
      c.fillStyle = '#2f8f5a'; c.fillRect(12, 14, S - 24, S - 14);
      panes(c, 18, 20, 43, 80, false, 2, 3, '#2f8f5a'); panes(c, 67, 20, 43, 80, false, 2, 3, '#2f8f5a');
      c.fillStyle = 'rgba(0,0,0,0.25)'; c.fillRect(20, 104, 39, 18); c.fillRect(69, 104, 39, 18);
    });
  });

  function door(name, col, light) {
    painter(name, function (c) {
      c.fillStyle = '#f1e6cf'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#d9caa9'; c.fillRect(0, 0, 6, S); c.fillRect(S - 6, 0, 6, S);
      panes(c, 16, 12, S - 32, 22, false, 4, 1);
      c.fillStyle = col; c.fillRect(16, 36, S - 32, S - 36);
      c.fillStyle = 'rgba(0,0,0,0.35)'; c.fillRect(62, 36, 4, S);
      [[22, 44, 34, 30], [72, 44, 34, 30], [22, 80, 34, 40], [72, 80, 34, 40]].forEach(function (q) {
        c.fillStyle = 'rgba(0,0,0,0.25)'; c.fillRect(q[0], q[1], q[2], q[3]);
        c.fillStyle = light; c.fillRect(q[0] + 3, q[1] + 3, q[2] - 4, q[3] - 4);
      });
      dot(c, 58, 82, 3.4, BRASS); dot(c, 70, 82, 3.4, BRASS);
      ring(c, 39, 58, 5, 2.4, BRASS);
    });
  }
  door('sh_d1', '#1f6b46', '#2f8f5f');
  door('sh_d2', '#a02a24', '#c84a3a');
  door('sh_d3', '#1f4fa0', '#3a78d0');
  door('sh_d4', '#6a4326', '#94643a');

  // ---- shop windows: pastries, tins, china, records
  function shop(name, band, word, goods) {
    painter(name, function (c) {
      c.fillStyle = band; c.fillRect(0, 0, S, S);
      c.fillStyle = '#fff6dc'; c.fillRect(6, 28, S - 12, S - 40);
      c.fillStyle = '#fffaf0'; c.font = 'bold 19px Georgia, serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(word, S / 2, 15, S - 12);
      goods(c);
      c.fillStyle = 'rgba(255,255,255,0.28)';
      poly(c, [[14, 28], [40, 28], [14, 74]], 'rgba(255,255,255,0.3)');
      c.fillStyle = band; c.fillRect(0, S - 12, S, 12); c.fillRect(S / 2 - 2, 28, 4, S - 40);
      c.fillStyle = 'rgba(0,0,0,0.2)'; c.fillRect(0, S - 4, S, 4);
    });
  }
  shop('sh_shop1', '#8a3a22', 'PASTRIES', function (c) {
    for (var r = 0; r < 3; r++) {
      c.fillStyle = '#c89a62'; c.fillRect(8, 58 + r * 24, S - 16, 4);
      for (var k = 0; k < 8; k++) { dot(c, 16 + k * 14, 52 + r * 24, 6, '#e8a24a'); dot(c, 16 + k * 14, 50 + r * 24, 4.4, r % 2 ? '#fff0c0' : '#8a4a20'); }
    }
  });
  shop('sh_shop2', '#174f86', 'SARDINES', function (c) {
    var cols = ['#e8344a', LEMON, '#2f9a7a', '#3f86d8', '#f08a2e'];
    for (var r = 0; r < 4; r++) for (var k = 0; k < 7; k++) {
      c.fillStyle = cols[(r * 3 + k) % 5]; c.fillRect(11 + k * 15.4, 34 + r * 20, 13, 9);
      c.fillStyle = '#f7f2e4'; c.fillRect(13 + k * 15.4, 37 + r * 20, 9, 3);
      c.fillStyle = '#c0a070'; c.fillRect(8, 46 + r * 20, S - 16, 3);
    }
  });
  shop('sh_shop3', '#1f7f6a', 'AZULEJOS', function (c) {
    for (var r = 0; r < 3; r++) for (var k = 0; k < 4; k++) {
      c.save(); c.translate(23 + k * 27.5, 46 + r * 26); c.beginPath(); c.rect(-11, -11, 22, 22); c.clip();
      c.fillStyle = '#f7fbff'; c.fillRect(-11, -11, 22, 22); [az1, boat][(r + k) % 2](c, 22); c.restore();
    }
  });
  shop('sh_shop4', '#5a2a5e', 'FADO & DISCS', function (c) {
    for (var k = 0; k < 4; k++) { dot(c, 24 + k * 27, 48, 11, '#1a1a20'); dot(c, 24 + k * 27, 48, 4, [RED, LEMON, SKY, '#2f9a7a'][k]); }
    c.fillStyle = '#c07a3a'; c.beginPath(); c.ellipse(40, 92, 17, 20, 0, 0, TAU); c.fill(); dot(c, 40, 90, 6, '#3a2010');
    c.fillStyle = '#5a3418'; c.fillRect(37, 58, 6, 26); c.fillStyle = RED; c.fillRect(74, 66, 34, 46);
    c.fillStyle = '#fff'; c.font = 'bold 11px Georgia'; c.textAlign = 'center'; c.fillText('SAUDADE', 91, 90, 32);
  });

  /* The strips on the risers of the stairs: eight tiles in a row, drawn
     narrow because the strip is far wider than it is high. */
  function riser(name, ground, draw) {
    painter(name, function (c) {
      c.fillStyle = ground; c.fillRect(0, 0, S, S);
      for (var k = 0; k < 8; k++) { c.save(); c.translate(k * 16 + 8, 64); draw(c, k); c.restore(); }
      c.fillStyle = 'rgba(40,40,60,0.35)';
      for (k = 0; k <= 8; k++) c.fillRect(k * 16 - 0.5, 0, 1, S);
    });
  }
  riser('sh_ris1', '#f7fbff', function (c, k) {
    poly(c, [[0, -52], [7, 0], [0, 52], [-7, 0]], k % 2 ? COBALT : '#3f86d8'); poly(c, [[0, -24], [3, 0], [0, 24], [-3, 0]], k % 2 ? LEMON : WHITE);
  });
  riser('sh_ris2', '#fff3cf', function (c, k) {
    c.fillStyle = OCHRE; c.beginPath(); c.ellipse(0, 0, 6.6, 50, 0, 0, TAU); c.fill();
    c.fillStyle = k % 2 ? '#c8442e' : COBALT; c.beginPath(); c.ellipse(0, 0, 3.6, 28, 0, 0, TAU); c.fill();
  });
  riser('sh_ris3', '#eaf7ee', function (c, k) {
    poly(c, [[-8, -64], [8, -64], [8, 64]], k % 2 ? '#1f8f7a' : '#2f6fc4'); poly(c, [[-4, 20], [0, 20], [0, 50]], LEMON);
  });

  /* Flowers over anything: the part's own colour is the blossom, this is
     the leaves between and the light and shade on the petals. */
  painter('sh_bloom', function (c) {
    c.clearRect(0, 0, S, S);
    for (var k = 0; k < 90; k++) {
      var x = (k * 47.3) % S, y = (k * 83.7 + 11) % S, r = 3 + (k * 7) % 5;
      c.fillStyle = k % 3 === 0 ? 'rgba(46,112,48,0.95)' : (k % 3 === 1 ? 'rgba(255,255,255,0.34)' : 'rgba(70,10,40,0.2)');
      c.beginPath(); c.ellipse(x, y, r + 2, r * 0.7, k * 0.9, 0, TAU); c.fill();
      if (k % 6 === 1) dot(c, x + 1, y, 1.6, '#ffe27a');
    }
  });

  // ---- pavements in black and white stone
  painter('sh_wave', function (c) {
    c.clearRect(0, 0, S, S);
    c.fillStyle = 'rgba(48,54,66,0.92)';
    for (var k = -1; k < 3; k++) {
      c.beginPath();
      var y0 = k * 64 + 16, x;
      for (x = 0; x <= S; x += 4) c[x ? 'lineTo' : 'moveTo'](x, y0 + Math.sin(x / S * TAU) * 19);
      for (x = S; x >= 0; x -= 4) c.lineTo(x, y0 + 31 + Math.sin(x / S * TAU) * 19);
      c.closePath(); c.fill();
    }
  });
  painter('sh_cal2', function (c) {
    c.clearRect(0, 0, S, S);
    ring(c, 64, 64, 58, 7, 'rgba(48,54,66,0.92)'); ring(c, 64, 64, 44, 3, 'rgba(48,54,66,0.92)');
    star(c, 64, 64, 42, 13, 8, 'rgba(48,54,66,0.92)', Math.PI / 8); star(c, 64, 64, 26, 9, 8, 'rgba(236,178,58,0.95)', 0);
    dot(c, 64, 64, 6, '#fdf9f0');
  });
  painter('sh_cal3', function (c) {
    c.clearRect(0, 0, S, S);
    for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
      var x = i * 32 + 16, y = j * 32 + 16;
      if ((i + j) % 2) poly(c, [[x, y - 9], [x + 9, y], [x, y + 9], [x - 9, y]], 'rgba(48,54,66,0.8)');
      else dot(c, x, y, 3.4, 'rgba(48,54,66,0.55)');
    }
  });
  painter('sh_cal4', function (c) {            // sardines swimming, nose to tail
    c.clearRect(0, 0, S, S);
    for (var j = 0; j < 2; j++) for (var i = 0; i < 2; i++) {
      var x = i * 64 + 32 + (j ? 0 : 0), y = j * 64 + 32, d = j ? 1 : -1;
      c.fillStyle = 'rgba(48,54,66,0.9)';
      c.beginPath(); c.ellipse(x, y, 22, 8.5, 0, 0, TAU); c.fill();
      poly(c, [[x - d * 18, y], [x - d * 30, y - 9], [x - d * 26, y], [x - d * 30, y + 9]], 'rgba(48,54,66,0.9)');
      dot(c, x + d * 14, y - 2, 2.4, '#fdf9f0');
      c.strokeStyle = '#fdf9f0'; c.lineWidth = 1.6; c.beginPath(); c.arc(x + d * 6, y, 6, -1, 1); c.stroke();
    }
  });
  painter('sh_cal5', function (c) {            // a quarter of a drop's rings: four of them make the whole
    c.clearRect(0, 0, S, S);
    c.strokeStyle = 'rgba(48,54,66,0.9)';
    [14, 36, 60, 86, 114].forEach(function (r, i) { c.lineWidth = 11 - i * 1.2; c.beginPath(); c.arc(0, 0, r, 0, TAU / 4); c.stroke(); });
  });
  painter('sh_cal6', function (c) {            // somebody has walked up and down here on four feet
    c.clearRect(0, 0, S, S);
    [[36, 22], [88, 52], [38, 86], [90, 116]].forEach(function (p) {
      var ink = 'rgba(48,54,66,0.9)';
      c.fillStyle = ink; c.beginPath(); c.ellipse(p[0], p[1] + 5, 9, 7, 0, 0, TAU); c.fill();
      for (var k = -1.5; k <= 1.5; k++) dot(c, p[0] + k * 6.4, p[1] - 7 + Math.abs(k) * 2.6, 3.4, ink);
    });
    c.fillStyle = 'rgba(48,54,66,0.9)'; c.fillRect(0, 0, 7, S); c.fillRect(S - 7, 0, 7, S);
  });
  function cask(name, words) {
    painter(name, function (c) {
      c.fillStyle = '#b8783f'; c.fillRect(0, 0, S, S);
      for (var i = 0; i < 8; i++) { c.fillStyle = i % 2 ? 'rgba(70,34,10,0.25)' : 'rgba(255,220,170,0.12)'; c.fillRect(i * 16, 0, 16, S); }
      c.strokeStyle = '#5a3015'; c.lineWidth = 6; c.strokeRect(6, 6, S - 12, S - 12);
      c.fillStyle = '#4a240e'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.font = 'bold 24px Georgia, serif'; c.fillText(words[0], 64, 40, 100);
      c.font = 'bold 34px Georgia, serif'; c.fillText(words[1], 64, 82, 100);
    });
  }
  cask('sh_cask1', ['CROWN', '1888']);
  cask('sh_cask2', ['OLD TAWNY', 'No. 7']);
  painter('sh_balus', function (c) {
    c.clearRect(0, 0, S, S);
    for (var i = 0; i < 6; i++) {
      var x = i * 21.3 + 10.6;
      c.fillStyle = '#ead2a6';
      c.beginPath(); c.moveTo(x - 4, 0); c.bezierCurveTo(x - 3, 26, x - 9, 40, x - 9, 74); c.bezierCurveTo(x - 9, 104, x - 4, 108, x - 6, S);
      c.lineTo(x + 6, S); c.bezierCurveTo(x + 4, 108, x + 9, 104, x + 9, 74); c.bezierCurveTo(x + 9, 40, x + 3, 26, x + 4, 0); c.fill();
      c.fillStyle = 'rgba(255,250,236,0.85)'; c.fillRect(x - 5, 58, 3, 40); c.fillRect(x - 3, 6, 2, 30);
      c.fillStyle = 'rgba(120,84,40,0.35)'; c.fillRect(x + 4, 56, 3, 44);
    }
  });
  painter('sh_truss', function (c) {
    c.clearRect(0, 0, S, S);
    c.strokeStyle = '#1f5148'; c.lineCap = 'butt'; c.lineWidth = 7;
    c.beginPath(); c.moveTo(0, 0); c.lineTo(S, S); c.moveTo(S, 0); c.lineTo(0, S); c.stroke();
    c.lineWidth = 6; c.strokeRect(2, 2, S - 4, S - 4);
    c.lineWidth = 4; c.beginPath(); c.moveTo(64, 0); c.lineTo(S, 64); c.lineTo(64, S); c.lineTo(0, 64); c.closePath(); c.stroke();
    dot(c, 64, 64, 10, '#1f5148'); dot(c, 64, 64, 5, BRASS);
  });
  painter('sh_net', function (c) {
    c.clearRect(0, 0, S, S);
    c.strokeStyle = 'rgba(255,250,236,0.9)'; c.lineWidth = 2;
    for (var i = -8; i < 17; i++) {
      c.beginPath(); c.moveTo(i * 16, 0); c.lineTo(i * 16 + S, S); c.moveTo(i * 16, 0); c.lineTo(i * 16 - S, S); c.stroke();
    }
  });
  painter('sh_eye', function (c) {                 // the eye at a boat's bow
    c.fillStyle = '#fdf9f0'; c.beginPath(); c.ellipse(64, 64, 58, 40, 0, 0, TAU); c.fill();
    c.strokeStyle = '#17336e'; c.lineWidth = 9; c.beginPath(); c.ellipse(64, 64, 56, 38, 0, 0, TAU); c.stroke();
    dot(c, 64, 64, 27, COBALT); dot(c, 64, 64, 15, '#141a26'); dot(c, 72, 54, 6, '#ffffff');
  });
  painter('sh_banner', function (c) {
    c.fillStyle = '#8a1f2e'; c.fillRect(0, 0, S, S);
    c.fillStyle = LEMON; c.fillRect(0, 0, 8, S); c.fillRect(S - 8, 0, 8, S);
    // the city's arms: seven hills under a crown, a fish below
    poly(c, [[34, 40], [38, 18], [50, 32], [64, 12], [78, 32], [90, 18], [94, 40]], LEMON);
    for (var i = 0; i < 7; i++) dot(c, 28 + i * 12, 70 - (i % 2) * 5, 8, '#fdf9f0');
    c.fillStyle = '#fdf9f0'; c.beginPath(); c.ellipse(60, 96, 28, 9, 0, 0, TAU); c.fill();
    poly(c, [[84, 96], [104, 84], [98, 96], [104, 108]], '#fdf9f0'); dot(c, 42, 94, 2.5, '#8a1f2e');
  });
  painter('sh_kiln', function (c) {
    c.fillStyle = '#7a3a22'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#2a120a'; c.beginPath(); c.moveTo(20, S); c.lineTo(20, 60); c.arc(64, 60, 44, Math.PI, 0); c.lineTo(108, S); c.fill();
    var g = c.createRadialGradient(64, 100, 6, 64, 100, 56);
    g.addColorStop(0, '#fff0a0'); g.addColorStop(0.4, '#ff9a2a'); g.addColorStop(1, 'rgba(160,30,0,0)');
    c.fillStyle = g; c.fillRect(20, 30, 88, 98);
  });
  // the wall of tins in the museum, a year to each
  painter('sh_tins', function (c) {
    var cols = ['#e8344a', '#ffd23a', '#2f9a7a', '#3f86d8', '#f08a2e', '#7a4ab0', '#fdf9f0'];
    c.fillStyle = '#4a2c1a'; c.fillRect(0, 0, S, S);
    for (var r = 0; r < 5; r++) {
      for (var k = 0; k < 4; k++) {
        var x = 4 + k * 31, y = 4 + r * 24.4, q = (r * 3 + k * 5) % 7;
        c.fillStyle = '#c9ccd2'; c.fillRect(x, y, 27, 17); c.fillStyle = cols[q]; c.fillRect(x + 2, y + 2, 23, 13);
        c.fillStyle = q === 1 || q === 6 ? NAVY : '#fdf9f0'; c.font = 'bold 9px Verdana'; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText(String(1888 + r * 4 + k), x + 13.5, y + 9);
        c.fillStyle = '#7a4a2a'; c.fillRect(0, y + 18, S, 4);
      }
    }
  });
  // the city's own map in tiles
  painter('sh_map', function (c) {
    c.fillStyle = '#eef5fc'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#7fb4ea'; c.fillRect(0, 0, 26, S);
    [[36, 24], [36, 104], [58, 64], [74, 26], [74, 102], [90, 64], [112, 64]].forEach(function (p, i) {
      c.strokeStyle = COBALT; c.lineWidth = 2; for (var k = 0; k < 3; k++) { c.beginPath(); c.arc(p[0], p[1], 5 + k * 3.4, 0, TAU); c.stroke(); }
      c.fillStyle = NAVY; c.font = 'bold 11px Georgia'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(String(i + 1), p[0], p[1]);
    });
    c.strokeStyle = RED; c.lineWidth = 3; c.beginPath(); c.moveTo(28, 40); c.lineTo(48, 40); c.lineTo(66, 58); c.lineTo(82, 70); c.lineTo(98, 88); c.lineTo(122, 90); c.stroke();
    c.strokeStyle = OCHRE; c.beginPath(); c.moveTo(28, 88); c.lineTo(48, 88); c.lineTo(66, 70); c.lineTo(82, 58); c.lineTo(98, 40); c.lineTo(122, 38); c.stroke();
    c.strokeStyle = 'rgba(70,80,110,0.4)'; c.lineWidth = 1;
    for (var i = 1; i < 8; i++) { c.beginPath(); c.moveTo(i * 16, 0); c.lineTo(i * 16, S); c.moveTo(0, i * 16); c.lineTo(S, i * 16); c.stroke(); }
  });
  // whole fronts for the houses at the city's edge
  function far(name, shut, kind) {
    painter(name, function (c) {
      c.clearRect(0, 0, S, S);
      var rnd = seeded(kind * 13 + 5);
      for (var r = 0; r < 2; r++) for (var k = 0; k < 2; k++) {
        var x = 12 + k * 60, y = 10 + r * 62;
        c.fillStyle = '#f7ecd4'; c.fillRect(x - 5, y - 5, 54, 50);
        panes(c, x + 11, y, 22, 40, rnd() < 0.4, 2, 2);
        if (rnd() < 0.8) { louvres(c, x, y, 11, 40, shut); louvres(c, x + 33, y, 11, 40, shut); }
        else louvres(c, x + 11, y, 22, 40, shut);
        if ((r + k + kind) % 3 === 0) { c.fillStyle = '#c4582e'; c.fillRect(x + 6, y + 38, 32, 7); for (var i = 0; i < 9; i++) dot(c, x + 8 + i * 3.6, y + 35, 3, i % 2 ? '#e8344a' : LEAF); }
        c.fillStyle = 'rgba(120,80,40,0.25)'; c.fillRect(x - 5, y + 45, 54, 4);
      }
      c.fillStyle = 'rgba(255,246,226,0.8)'; c.fillRect(0, S - 5, S, 5);
    });
  }
  far('sh_far1', '#2f8f5a', 1); far('sh_far2', '#2f6fc4', 2); far('sh_far3', '#a8402c', 3); far('sh_far4', '#e0a02e', 4);

  // ---- the station's murals: every railroad the Rail Rivals ever raced, in
  // ---- blue on white, ten of them and a border to match
  function mural(n, title, draw) {
    painter('sh_mur' + n, function (c) {
      var g = c.createLinearGradient(0, 0, 0, S);
      g.addColorStop(0, '#dcebfa'); g.addColorStop(1, '#f7fbff');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      c.save(); c.beginPath(); c.rect(9, 9, S - 18, S - 28); c.clip();
      draw(c); c.restore();
      c.strokeStyle = COBALT; c.lineWidth = 6; c.strokeRect(5, 5, S - 10, S - 10);
      c.strokeStyle = LEMON; c.lineWidth = 2; c.strokeRect(9.5, 9.5, S - 19, S - 19);
      c.fillStyle = NAVY; c.fillRect(8, S - 22, S - 16, 14);
      c.fillStyle = '#fdf9f0'; c.font = 'bold 9px Georgia, serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(title, S / 2, S - 15, S - 22);
      c.strokeStyle = 'rgba(40,70,130,0.22)'; c.lineWidth = 1;
      for (var i = 1; i < 8; i++) { c.beginPath(); c.moveTo(i * 16, 0); c.lineTo(i * 16, S); c.moveTo(0, i * 16); c.lineTo(S, i * 16); c.stroke(); }
    });
  }
  var B1 = '#17336e', B2 = '#2a5cb8', B3 = '#5f93dc', B4 = '#a5c8f0';
  function cart(c, x, y, k) {                       // the ore cart, in blue
    c.save(); c.translate(x, y); c.scale(k, k);
    poly(c, [[-16, -14], [16, -14], [12, 0], [-12, 0]], B1); c.fillStyle = B4; c.fillRect(-14, -18, 28, 4);
    c.fillStyle = B1; c.fillRect(8, -30, 5, 14); dot(c, -8, 3, 4.4, B2); dot(c, 8, 3, 4.4, B2);
    dot(c, 12, -34, 4, B4); dot(c, 6, -39, 5, B4); dot(c, -3, -42, 6, '#cfe2f6');
    c.restore();
  }
  function track(c, y0, y1) {
    c.strokeStyle = B2; c.lineWidth = 2; c.beginPath(); c.moveTo(0, y0); c.lineTo(S, y1); c.stroke();
    c.lineWidth = 3; for (var i = 0; i < 11; i++) { var x = i * 12 + 4; c.beginPath(); c.moveTo(x, y0 + (y1 - y0) * x / S); c.lineTo(x, y0 + (y1 - y0) * x / S + 5); c.stroke(); }
  }
  mural(1, 'THE FIRST RACE', function (c) {         // mesas and cactus
    poly(c, [[0, 80], [10, 44], [44, 44], [52, 80]], B3); poly(c, [[70, 80], [78, 34], [108, 34], [118, 80]], B2);
    c.fillStyle = B4; c.fillRect(0, 80, S, 40); c.fillStyle = B1; c.fillRect(24, 62, 6, 26); c.fillRect(16, 66, 4, 10); c.fillRect(16, 74, 10, 4); c.fillRect(34, 60, 4, 12); c.fillRect(28, 70, 10, 4);
    track(c, 98, 98); cart(c, 78, 94, 0.9); dot(c, 100, 22, 8, LEMON);
  });
  mural(2, 'THE SNOW PASS', function (c) {
    poly(c, [[0, 90], [34, 26], [60, 90]], B3); poly(c, [[24, 45], [34, 26], [43, 46], [36, 42], [31, 48]], '#ffffff');
    poly(c, [[40, 90], [84, 18], [S, 90]], B2); poly(c, [[72, 38], [84, 18], [98, 40], [88, 36], [80, 44]], '#ffffff');
    for (var i = 0; i < 5; i++) { var x = 10 + i * 26; poly(c, [[x - 8, 94], [x, 66], [x + 8, 94]], B1); }
    track(c, 102, 96); cart(c, 60, 96, 0.8);
    c.fillStyle = '#ffffff'; for (i = 0; i < 30; i++) c.fillRect((i * 37) % 118, (i * 53) % 90, 2, 2);
  });
  mural(3, 'THE LAST SPIKE', function (c) {
    c.fillStyle = B4; c.fillRect(0, 70, S, 50); track(c, 92, 92);
    [[34, 1], [94, -1]].forEach(function (p) {
      dot(c, p[0], 44, 7, B1); c.fillStyle = B1; c.fillRect(p[0] - 7, 51, 14, 22); c.fillRect(p[0] - 6, 73, 5, 16); c.fillRect(p[0] + 1, 73, 5, 16);
      c.fillStyle = B2; c.fillRect(p[0] - 10, 34, 20, 4); c.save(); c.translate(p[0] + p[1] * 8, 56); c.rotate(p[1] * 0.7); c.fillStyle = B1; c.fillRect(-2, -26, 4, 30); c.fillRect(-8, -30, 16, 9); c.restore();
    });
    c.fillStyle = LEMON; c.fillRect(61, 74, 6, 18); c.fillRect(57, 71, 14, 5); star(c, 64, 58, 13, 4, 8, LEMON, 0);
  });
  mural(4, 'THE LIFT BRIDGE', function (c) {
    c.fillStyle = B3; c.fillRect(0, 92, S, 30); c.fillStyle = '#dcebfa'; for (var i = 0; i < 6; i++) c.fillRect(8 + i * 20, 98 + (i % 2) * 8, 12, 2);
    c.fillStyle = B1; c.fillRect(34, 20, 8, 76); c.fillRect(86, 20, 8, 76); c.fillRect(30, 16, 68, 7);
    c.fillStyle = B2; c.fillRect(42, 46, 44, 7); c.strokeStyle = B2; c.lineWidth = 2; c.beginPath(); c.moveTo(48, 23); c.lineTo(48, 46); c.moveTo(80, 23); c.lineTo(80, 46); c.stroke();
    c.fillStyle = B2; c.fillRect(0, 82, 34, 6); c.fillRect(94, 82, 34, 6); cart(c, 17, 78, 0.6);
  });
  mural(5, 'THE LONG DROVE', function (c) {
    c.fillStyle = B4; c.fillRect(0, 74, S, 46); track(c, 104, 100);
    [[28, 74, 1], [72, 66, 1.2], [104, 80, 0.8]].forEach(function (p) {
      c.save(); c.translate(p[0], p[1]); c.scale(p[2], p[2]); c.fillStyle = B1; c.fillRect(-14, -10, 28, 13); c.fillRect(-13, 2, 4, 12); c.fillRect(9, 2, 4, 12); c.fillRect(12, -14, 10, 9);
      c.strokeStyle = B2; c.lineWidth = 3; c.beginPath(); c.moveTo(6, -20); c.quadraticCurveTo(17, -10, 28, -20); c.stroke(); c.restore();
    });
    dot(c, 24, 26, 9, LEMON);
  });
  mural(6, 'THE BAYOU FERRY', function (c) {
    c.fillStyle = B3; c.fillRect(0, 78, S, 44); c.fillStyle = B1; c.fillRect(30, 74, 66, 10); cart(c, 62, 68, 0.9);
    [[10, 40], [112, 34]].forEach(function (p) {
      c.fillStyle = B1; c.fillRect(p[0] - 4, p[1], 8, 46); c.fillStyle = B2; c.beginPath(); c.ellipse(p[0], p[1], 24, 13, 0, 0, TAU); c.fill();
      c.strokeStyle = B3; c.lineWidth = 2; for (var i = -2; i <= 2; i++) { c.beginPath(); c.moveTo(p[0] + i * 8, p[1] + 6); c.lineTo(p[0] + i * 8, p[1] + 26 - Math.abs(i) * 4); c.stroke(); }
    });
    c.fillStyle = B1; c.beginPath(); c.ellipse(30, 104, 18, 4, 0, 0, TAU); c.fill(); dot(c, 42, 100, 3, B1); dot(c, 43, 99, 1.3, LEMON);
  });
  mural(7, 'THE FIRE MOUNTAIN', function (c) {
    poly(c, [[6, 100], [50, 34], [78, 34], [122, 100]], B2); poly(c, [[50, 34], [78, 34], [72, 42], [56, 42]], B1);
    c.strokeStyle = '#ff9d2e'; c.lineWidth = 6; c.beginPath(); c.moveTo(62, 38); c.quadraticCurveTo(58, 66, 74, 78); c.quadraticCurveTo(84, 90, 78, 106); c.stroke();
    for (var i = 0; i < 6; i++) dot(c, 48 + i * 7, 22 - (i % 3) * 5, 8, i % 2 ? B4 : '#cfe2f6');
    track(c, 104, 104); cart(c, 32, 100, 0.8);
  });
  mural(8, 'THE DRAGON DANCE', function (c) {
    c.fillStyle = B1; for (var i = 0; i < 6; i++) c.fillRect(i * 22, 34 + (i * 31 % 24), 18, 70);
    c.fillStyle = LEMON; for (i = 0; i < 24; i++) c.fillRect(4 + (i * 17) % 118, 48 + (i * 13) % 34, 3, 4);
    c.strokeStyle = '#7fb4ea'; c.lineWidth = 12; c.lineCap = 'round'; c.beginPath(); c.moveTo(-4, 98); for (i = 0; i <= 90; i += 6) c.lineTo(i, 92 + Math.sin(i * 0.13) * 10); c.stroke();
    dot(c, 100, 88, 12, '#7fb4ea'); dot(c, 104, 84, 3, B1); poly(c, [[106, 92], [120, 88], [108, 98]], LEMON); dot(c, 118, 70, 5, LEMON);
  });
  mural(9, 'THE HIGH VIADUCT', function (c) {
    poly(c, [[0, 100], [30, 56], [70, 100]], B4); poly(c, [[50, 100], [96, 48], [S, 100]], B4);
    c.fillStyle = B2; c.fillRect(0, 58, S, 9);
    for (var i = 0; i < 5; i++) { c.fillRect(i * 27 + 2, 66, 8, 40); }
    c.fillStyle = B2; for (i = 0; i < 4; i++) { c.beginPath(); c.rect(i * 27 + 10, 66, 19, 10); c.arc(i * 27 + 19.5, 77, 9.5, 0, Math.PI, true); c.fill('evenodd'); }
    cart(c, 74, 54, 0.8); c.fillStyle = B1; c.fillRect(14, 86, 22, 12); dot(c, 38, 88, 6, B1); c.strokeStyle = B1; c.lineWidth = 2; c.beginPath(); c.moveTo(34, 82); c.lineTo(30, 76); c.moveTo(42, 82); c.lineTo(46, 76); c.stroke();
  });
  mural(10, 'THE RED ROCK', function (c) {
    c.fillStyle = B3; c.beginPath(); c.ellipse(64, 80, 52, 28, 0, Math.PI, 0); c.fill(); c.fillStyle = B4; c.fillRect(0, 80, S, 40);
    dot(c, 100, 28, 10, LEMON); track(c, 104, 104);
    c.fillStyle = B1; c.beginPath(); c.ellipse(36, 80, 9, 14, 0.3, 0, TAU); c.fill(); dot(c, 45, 58, 6, B1); poly(c, [[44, 54], [46, 42], [50, 54]], B1);
    c.strokeStyle = B1; c.lineWidth = 5; c.beginPath(); c.moveTo(28, 90); c.quadraticCurveTo(12, 96, 6, 88); c.stroke(); c.fillRect(34, 90, 14, 5);
  });
  mural(11, 'THE CLOUD ZIGZAG', function (c) {
    poly(c, [[0, 108], [70, 14], [S, 108]], B4); c.strokeStyle = B2; c.lineWidth = 4;
    c.beginPath(); c.moveTo(8, 100); c.lineTo(108, 80); c.lineTo(34, 62); c.lineTo(92, 46); c.lineTo(58, 32); c.stroke();
    cart(c, 62, 86, 0.6); c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(24, 40, 22, 7, 0, 0, TAU); c.ellipse(104, 30, 20, 6, 0, 0, TAU); c.fill();
  });
  mural(12, 'SEVEN HILLS, TODAY', function (c) {
    for (var i = 0; i < 7; i++) { c.fillStyle = [B3, B2, B4][i % 3]; c.beginPath(); c.ellipse(10 + i * 18, 104, 18, 30 + (i * 29) % 40, 0, Math.PI, 0); c.fill(); }
    for (i = 0; i < 16; i++) { var x = 6 + (i * 29) % 114, y = 66 + (i * 17) % 34; c.fillStyle = '#ffffff'; c.fillRect(x, y, 9, 8); poly(c, [[x - 2, y], [x + 4.5, y - 5], [x + 11, y]], TERRA); }
    cart(c, 44, 104, 0.7); dot(c, 98, 26, 9, LEMON);
  });

  // ============================================================= sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('rr_sh_fill', function (vol) {
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 1500, dur: 0.9, gain: 0.09 * vol });
      this.noise({ filter: 'highpass', freq: 2600, dur: 0.8, gain: 0.03 * vol });
      for (var i = 0; i < 4; i++) {
        this.later(i * 190 + 40, function () { this.tone({ type: 'sine', freq: 320 + Math.random() * 260, freqEnd: 620, dur: 0.09, gain: 0.03 * vol }); });
      }
    });
    GA.register('rr_sh_gush', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 420, dur: 1.1, gain: 0.16 * vol });
      for (var i = 0; i < 5; i++) {
        this.later(i * 170, function () { this.tone({ type: 'sine', freq: 210, freqEnd: 90, dur: 0.12, gain: 0.07 * vol }); });
      }
    });
    GA.register('rr_sh_full', function (vol) {        // the tank's bell
      [1046, 1318, 1568].forEach(function (f, i) {
        this.later(i * 110, function () { this.tone({ type: 'triangle', freq: f, freqEnd: f * 0.995, dur: 0.7, gain: 0.07 * vol }); });
      }, this);
    });
    GA.register('rr_sh_wheel', function (vol) {
      this.tone({ type: 'sawtooth', freq: 62, freqEnd: 70, dur: 0.7, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 420, dur: 0.6, gain: 0.04 * vol });
      this.later(320, function () { this.tone({ type: 'square', freq: 380, freqEnd: 330, dur: 0.05, gain: 0.02 * vol }); });
    });
    GA.register('rr_sh_tug', function (vol) {
      this.tone({ type: 'sawtooth', freq: 180, freqEnd: 60, dur: 0.5, gain: 0.1 * vol });
      this.noise({ filter: 'bandpass', freq: 1400, freqEnd: 500, dur: 0.4, gain: 0.1 * vol });
    });
    GA.register('rr_sh_tram', function (vol) {        // ding ding
      [0, 210].forEach(function (ms) {
        this.later(ms, function () {
          this.tone({ type: 'triangle', freq: 1760, freqEnd: 1740, dur: 0.5, gain: 0.05 * vol });
          this.tone({ type: 'sine', freq: 2637, dur: 0.3, gain: 0.02 * vol });
        });
      }, this);
    });
    GA.register('rr_sh_fado', function (vol) {        // twelve strings and a sigh
      [440, 415, 440, 523, 494, 440, 415, 330].forEach(function (f, i) {
        this.later(i * 230, function () {
          this.tone({ type: 'triangle', freq: f, freqEnd: f * 0.998, dur: 0.34, gain: 0.04 * vol });
          this.tone({ type: 'triangle', freq: f * 2, dur: 0.2, gain: 0.014 * vol });
        });
      }, this);
      this.later(500, function () { this.tone({ type: 'sine', freq: 440, freqEnd: 392, dur: 1.5, gain: 0.03 * vol }); });
    });
    GA.register('rr_sh_chime', function (vol) {       // the station
      [784, 659, 523, 1046].forEach(function (f, i) {
        this.later(i * 260, function () { this.tone({ type: 'sine', freq: f, dur: 0.9, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('rr_sh_bell', function (vol) {
      this.tone({ type: 'sine', freq: 330, freqEnd: 326, dur: 2.6, gain: 0.09 * vol });
      this.tone({ type: 'triangle', freq: 660, freqEnd: 655, dur: 1.6, gain: 0.04 * vol });
    });
    GA.register('rr_sh_ball', function (vol) {
      this.tone({ type: 'sine', freq: 150, freqEnd: 70, dur: 0.1, gain: 0.12 * vol });
      this.noise({ filter: 'lowpass', freq: 900, dur: 0.05, gain: 0.07 * vol });
    });
    GA.register('rr_sh_grill', function (vol) {
      this.noise({ filter: 'highpass', freq: 3400, dur: 0.9, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 900, dur: 0.2, gain: 0.03 * vol });
    });
    GA.register('rr_sh_horn', function (vol) {        // the ferry
      this.tone({ type: 'sawtooth', freq: 110, freqEnd: 108, dur: 1.6, gain: 0.07 * vol });
      this.tone({ type: 'square', freq: 165, freqEnd: 163, dur: 1.5, gain: 0.03 * vol });
    });
    GA.register('rr_sh_crow', function (vol) {        // the giant rooster, from across the river
      [[392, 523, 0.22], [523, 659, 0.24], [659, 784, 0.7]].forEach(function (n, i) {
        this.later(i * 240, function () { this.tone({ type: 'sawtooth', freq: n[0], freqEnd: n[1], dur: n[2], gain: 0.05 * vol }); });
      }, this);
      this.later(1200, function () { this.tone({ type: 'sawtooth', freq: 784, freqEnd: 440, dur: 0.7, gain: 0.045 * vol }); });
    });
    GA.register('rr_sh_miaow', function (vol) {
      this.tone({ type: 'sawtooth', freq: 620, freqEnd: 880, dur: 0.16, gain: 0.025 * vol });
      this.later(150, function () { this.tone({ type: 'sawtooth', freq: 880, freqEnd: 520, dur: 0.34, gain: 0.025 * vol }); });
    });
    GA.register('rr_sh_peacock', function (vol) {
      this.tone({ type: 'square', freq: 700, freqEnd: 1180, dur: 0.3, gain: 0.03 * vol });
      this.later(330, function () { this.tone({ type: 'square', freq: 1180, freqEnd: 760, dur: 0.5, gain: 0.03 * vol }); });
    });
    GA.register('rr_sh_piano', function (vol) {
      [523, 659, 784, 1046, 784, 880, 698, 659].forEach(function (f, i) {
        this.later(i * 150, function () { this.tone({ type: 'triangle', freq: f, dur: 0.26, gain: 0.035 * vol }); });
      }, this);
      [262, 330].forEach(function (f, i) { this.later(i * 600, function () { this.tone({ type: 'triangle', freq: f, dur: 0.5, gain: 0.03 * vol }); }); }, this);
    });
    GA.register('rr_sh_glass', function (vol) {
      this.tone({ type: 'sine', freq: 2093, dur: 0.4, gain: 0.03 * vol });
      this.later(60, function () { this.tone({ type: 'sine', freq: 2637, dur: 0.5, gain: 0.02 * vol }); });
    });
    GA.register('rr_sh_march', function (vol) {       // the festival parade going by: a drum, a fife, one wrong note
      for (var i = 0; i < 8; i++) {
        this.later(i * 230, function () { this.noise({ filter: 'bandpass', freq: 240, dur: 0.07, gain: 0.1 * vol }); });
      }
      [784, 880, 988, 784, 1175, 988, 932, 784].forEach(function (f, i) {
        this.later(i * 230, function () { this.tone({ type: 'square', freq: f, dur: 0.17, gain: 0.018 * vol }); this.tone({ type: 'sine', freq: f * 2, dur: 0.15, gain: 0.014 * vol }); });
      }, this);
    });
    GA.register('rr_sh_bleat', function (vol) {
      for (var i = 0; i < 5; i++) {
        this.later(i * 70, function () { this.tone({ type: 'sawtooth', freq: 410, freqEnd: 360, dur: 0.06, gain: 0.03 * vol }); });
      }
    });
    GA.register('rr_sh_splash', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 400, dur: 0.35, gain: 0.09 * vol });
    });
  }

  // ========================================================= the twist
  /* The water lifts, drawn from the race's state: a yellow counterweight
     car on its track beside each lift, its glass tank showing how much
     water it has, going down as the cart comes up; the cables over the
     great wheel, which turns with them; water falling from the spout while
     a tank fills and bursting from the cock while one is drained; and where
     E does something, a ring, with a beacon over whichever one matters to
     your cart next. */
  var Twists = global.RailTwists || (global.RailTwists = {});
  Twists.waterlift = function (ctx) {
    var R = 5.0, WHEEL = 6.0;
    var lifts = { a: [], b: [] }, soundAt = {}, little = null;

    function now() { return performance.now() / 1000; }
    function rgb(hex) { return ctx.rgb(hex); }
    var C = { iron: rgb('#2a2f38'), yellow: rgb('#ffc52e'), cream: rgb('#fff6e0'), brass: rgb('#e8b23a'), red: rgb('#d8322a'),
              water: [0.24, 0.72, 0.9], foam: [0.88, 0.97, 1.0], glass: [0.8, 0.94, 1.0], cable: rgb('#3a3f48'), wood: rgb('#8a5a36') };

    function load(map) {
      var extra = ((map && map.markers) || {}).extra || {};
      lifts = { a: [], b: [] };
      little = extra.little || null;
      Object.keys(extra.waterlift || {}).forEach(function (lane) {
        lifts[lane] = extra.waterlift[lane].map(function (r, i) {
          return { lane: lane, i: i, s0: r.s0, s1: r.s1, name: r.name, valve: r.valve, drain: r.drain, post: r.post, cock: r.cock,
                   wheel: r.wheel, foot: r.foot, head: r.head, spout: r.spout, side: r.side, lv: 0, shown: 0, flow: 0, full: 0, turn: 0, f: 0 };
        });
      });
    }
    function apply(tw) {
      var st = tw.waterlift || {};
      Object.keys(st).forEach(function (lane) {
        st[lane].forEach(function (s, i) {
          var l = lifts[lane] && lifts[lane][i];
          if (l) { l.lv = s.lv; l.flow = s.flow; l.full = s.full; }
        });
      });
    }
    function cartD(lane) {
      var d = ctx.shown(ctx.teamOfLane(lane));
      return d === undefined ? 0 : d;
    }
    function spent(l) { return cartD(l.lane) >= l.s1 - 0.02; }
    function onIt(l) { var d = cartD(l.lane); return d >= l.s0 && d < l.s1 - 0.02; }
    function next(lane) {
      var list = lifts[lane] || [];
      for (var i = 0; i < list.length; i++) if (!spent(list[i])) return list[i];
      return null;
    }
    function rod(r, a, b, w, col, alpha, mat, emit) {
      var dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], flatLen = Math.hypot(dx, dz), len = Math.hypot(flatLen, dy);
      if (len < 0.01) return;
      r.pushRaw('cyl', (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, Math.atan2(flatLen, dy), Math.atan2(dx, dz), 0, w, len, w,
                col, alpha === undefined ? 1 : alpha, 0, mat || 0, emit || 0, null);
    }
    function sound(key, name, at, vol, every) {
      var t = now();
      if (soundAt[key] && t - soundAt[key] < every) return;
      soundAt[key] = t;
      var v = ctx.client.volumeAt ? ctx.client.volumeAt(at) : 1;
      if (v > 0.02) ctx.client.audio.play(name, { volume: vol * v });
    }

    function drawCar(r, l, p, pitch, time) {
      var yaw = Math.PI / 2, base = [p[0], p[1] + 0.44, p[2], pitch], level = [p[0], p[1] + 0.44, p[2], 0], L = ctx.local;
      for (var sx = -1; sx <= 1; sx += 2) for (var sz = -1; sz <= 1; sz += 2) {
        L(r, 'cyl', base, yaw, [sx * 1.7, 0.7, sz * 2.8], [1.4, 0.4, 1.4], '#22262c', { r: [l.turn, 0, Math.PI / 2], m: 1 });
      }
      L(r, 'box', base, yaw, [0, 1.15, 0], [4.0, 0.5, 8.6], '#2a2f38', { m: 1 });
      // the body rides level whatever the hill does, on a wedge of framing
      L(r, 'box', level, yaw, [0, 2.0, -1.6], [3.2, 1.8, 3.6], '#3a4250', { m: 1 });
      L(r, 'box', level, yaw, [0, 2.9, 0], [4.4, 0.4, 8.8], '#8a5a36');
      for (sz = -1; sz <= 1; sz += 2) {
        L(r, 'box', level, yaw, [0, 5.1, sz * 3.6], [4.2, 4.0, 1.5], '#ffc52e');
        L(r, 'box', level, yaw, [0, 5.8, sz * 4.38], [3.0, 1.5, 0.1], '#9fd6f0', { m: 3 });
        L(r, 'box', level, yaw, [0, 4.0, sz * 4.4], [4.3, 0.5, 0.12], '#fff6e0');
        L(r, 'box', level, yaw, [0, 4.6, sz * 4.42], [0.7, 0.7, 0.1], '#fff3c4', { m: 2, e: 0.5 });
      }
      L(r, 'box', level, yaw, [0, 7.3, 0], [4.8, 0.4, 9.2], '#fff6e0');
      L(r, 'box', level, yaw, [0, 7.65, 0], [3.4, 0.3, 7.6], '#d8322a');
      // the tank between the cabs, the water standing in it
      var k = clamp(l.shown, 0, 1), wob = l.flow ? Math.sin(time * 7 + l.i) * 0.06 : Math.sin(time * 2 + l.i) * 0.02;
      if (k > 0.01) {
        L(r, 'box', level, yaw, [0, 3.15 + 1.85 * k, 0], [3.5, 3.7 * k, 5.3], C.water, { a: 0.92, m: 3 });
        L(r, 'box', level, yaw, [0, 3.18 + 3.7 * k + wob, 0], [3.5, 0.1, 5.3], C.foam, { a: 0.85 });
      }
      L(r, 'box', level, yaw, [0, 5.1, 0], [3.9, 3.9, 5.7], C.glass, { a: 0.24, m: 3 });
      for (sz = -1; sz <= 1; sz++) L(r, 'box', level, yaw, [0, 5.1, sz * 1.9], [4.1, 4.0, 0.22], '#e8b23a', { m: 1 });
    }

    function drawWheel(r, l) {
      var w = l.wheel, a0 = l.turn * 0.32;
      for (var k = 0; k < 16; k++) {
        var a = a0 + k / 16 * TAU, c = Math.cos(a), s = Math.sin(a);
        r.pushRaw('box', w[0], w[1] + c * WHEEL, w[2] + s * WHEEL, a, 0, 0, 0.9, 0.8, WHEEL * 0.41, k % 4 ? C.red : C.brass, 1, 0, 1, 0, null);
        if (k % 2 === 0) {
          r.pushRaw('box', w[0], w[1] + c * WHEEL / 2, w[2] + s * WHEEL / 2, a, 0, 0, 0.45, WHEEL, 0.5, C.red, 1, 0, 1, 0, null);
        }
      }
      r.pushRaw('cyl', w[0], w[1], w[2], 0, 0, Math.PI / 2, 2.2, 1.5, 2.2, C.brass, 1, 0, 1, 0, null);
    }

    /* The two carts in the little city on the crown's lawn, where the big
       ones are: a box no bigger than a shoe, and a flag so you can tell
       from the terrace who is ahead. */
    function drawLittle(r, eye, time) {
      if (!little) return;
      ['a', 'b'].forEach(function (lane) {
        var pts = little[lane], d = cartD(lane), i = 1, team = ctx.teamOfLane(lane);
        if (!pts || Math.hypot(pts[0][0] - eye[0], pts[0][2] - eye[2]) > 190) return;
        while (i < pts.length - 1 && pts[i][3] < d) i++;
        var a = pts[i - 1], b = pts[i], k = clamp((d - a[3]) / Math.max(0.01, b[3] - a[3]), 0, 1);
        var p = [mix(a[0], b[0], k), mix(a[1], b[1], k), mix(a[2], b[2], k)], yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
        var col = rgb(team === 'red' ? '#d8322a' : '#2f6fe0'), up = Math.abs(Math.sin(time * 9)) * 0.03;
        r.pushRaw('box', p[0], p[1] + 0.3 + up, p[2], 0, yaw, 0, 0.5, 0.42, 0.9, col, 1, 0, 0, 0.25, null);
        r.pushRaw('box', p[0], p[1] + 0.56 + up, p[2], 0, yaw, 0, 0.4, 0.14, 0.74, C.brass, 1, 0, 1, 0, null);
        r.pushRaw('box', p[0], p[1] + 1.3, p[2], 0, yaw, 0, 0.07, 1.5, 0.07, C.iron, 1, 0, 0, 0, null);
        r.pushRaw('box', p[0] + 0.36, p[1] + 1.85, p[2], 0, Math.sin(time * 3) * 0.2, 0, 0.7, 0.42, 0.05, col, 1, 0, 2, 0.4, null);
      });
    }

    function ring(r, at, col, time, big) {
      var k = 0.5 + 0.5 * Math.sin(time * 4);
      r.pushRaw('cyl', at[0], at[1] - 0.1, at[2], 0, 0, 0, R * 2, 0.06, R * 2, col, 0.16 + 0.14 * k, 0, 2, 0.6, null);
      if (big) r.pushRaw('cyl', at[0], at[1] - 0.06, at[2], 0, 0, 0, R * 2 * (0.3 + 0.7 * k), 0.05, R * 2 * (0.3 + 0.7 * k), col, 0.12, 0, 2, 0.6, null);
    }
    function beacon(r, at, col, time, tall) {
      var bob = Math.sin(time * 3) * 0.6;
      r.pushRaw('cone', at[0], at[1] + 11 + bob, at[2], Math.PI, 0, 0, 2.2, 2.4, 2.2, col, 0.85, 0, 2, 0.8, null);
      r.pushRaw('cyl', at[0], at[1] + 12 + tall / 2, at[2], 0, 0, 0, 0.8, tall, 0.8, col, 0.22, 0, 2, 0.6, null);
    }

    function draw(renderer, time, dt) {
      var p = ctx.client.local.pos, mine = ctx.myLane(), lanes = ctx.lanes(), eye = ctx.eye ? ctx.eye() : p;
      drawLittle(renderer, eye, time);
      ['a', 'b'].forEach(function (lane) {
        var ours = lane === mine, soon = next(lane), d = cartD(lane);
        (lifts[lane] || []).forEach(function (l) {
          l.shown += (l.lv - l.shown) * Math.min(1, dt * 4);
          var f = clamp((d - l.s0) / (l.s1 - l.s0), 0, 1), was = l.f;
          l.f = f;
          var len = l.s1 - l.s0;
          l.turn += (f - was) * len / 1.2;
          if (Math.hypot(l.wheel[0] - eye[0], l.wheel[2] - eye[2]) > 620) return;
          var hx = l.head, fx = l.foot;
          var at = [mix(hx[0], fx[0], f), mix(hx[1], fx[1], f), mix(hx[2], fx[2], f)];
          var pitch = Math.atan2(hx[1] - fx[1], hx[0] - fx[0]);
          drawCar(renderer, l, at, pitch, time);
          drawWheel(renderer, l);
          // the cables: over the wheel's two sides, one to the car, one to the cart (or its hook at the foot)
          var w = l.wheel, away = l.side, top1 = [w[0], w[1] - 0.6, w[2] + away * WHEEL], top2 = [w[0], w[1] - 0.6, w[2] - away * WHEEL];
          rod(renderer, [at[0] + 4.2, at[1] + 2.4, at[2]], top1, 0.16, C.cable, 1, 1);
          var path = lanes[lane];
          if (path) {
            var hook = path.at(clamp(d + 4.4, l.s0 + 2, l.s1 - 0.5));
            var hp = [hook[0], hook[3] + (onIt(l) ? 2.0 : 0.9), hook[1]];
            rod(renderer, hp, top2, 0.16, C.cable, 1, 1);
            if (!onIt(l)) renderer.pushRaw('box', hp[0], hp[1], hp[2], 0, time * 0.4, 0, 0.9, 0.5, 0.9, C.brass, 1, 0, 1, 0, null);
          }
          var turning = Math.abs(f - was) > 1e-5;
          if (turning && onIt(l)) sound('wheel' + lane, 'rr_sh_wheel', l.wheel, 0.5, 0.62);
          // the valve's hand wheel, spinning while the water runs
          var q = l.post, spin = l.flow === 1 ? time * 5 : 0.4;
          for (var k = 0; k < 4; k++) {
            renderer.pushRaw('box', q[0], q[1] + 0.35, q[2], 0, spin + k * Math.PI / 4, 0, 0.24, 0.24, 3.0, C.red, 1, 0, 1, 0, null);
          }
          renderer.pushRaw('torus', q[0], q[1] + 0.35, q[2], 0, spin, 0, 3.4, 1.6, 3.4, C.red, 1, 0, 1, 0, null);
          // its gauge: a glass on the wall of the winding house
          var gx = q[0] - 1.4, gy = q[1] + 1.0, gz = q[2] - away * 1.4;
          renderer.pushRaw('cyl', gx, gy + 2.4, gz, 0, 0, 0, 0.9, 5.0, 0.9, C.glass, 0.4, 0, 3, 0, null);
          if (l.shown > 0.01) renderer.pushRaw('cyl', gx, gy + 2.3 * l.shown, gz, 0, 0, 0, 0.7, 4.6 * l.shown, 0.7, C.water, 0.95, 0, 2, 0.4, null);
          renderer.pushRaw('box', gx, gy - 0.6, gz, 0, 0, 0, 1.3, 1.6, 1.3, C.brass, 1, 0, 1, 0, null);
          renderer.pushRaw('box', gx, gy + 5.0, gz, 0, 0, 0, 1.2, 0.4, 1.2, C.brass, 1, 0, 1, 0, null);
          if (l.flow === 1 && l.f < 0.05) {
            // from the spout into the tank
            var top = l.spout[1] + 1.6, bot = l.head[1] + 3.4 + 3.6 * l.shown;
            for (k = 0; k < 5; k++) {
              var u = (time * 2.2 + k / 5) % 1;
              renderer.pushRaw('box', l.spout[0], mix(top, bot, u), l.spout[2], 0, k, 0, 0.75, 1.2, 0.75, C.foam, 0.6, 0, 0, 0.3, null);
            }
            renderer.pushRaw('cyl', l.spout[0], (top + bot) / 2, l.spout[2], 0, 0, 0, 0.7, top - bot, 0.7, C.water, 0.75, 0, 3, 0.2, null);
            sound('fill' + lane + l.i, 'rr_sh_fill', l.spout, 0.7, 0.85);
          }
          if (l.flow === -1) {
            var c = l.cock;
            for (k = 0; k < 9; k++) {
              var v = (time * 1.9 + k / 9) % 1, ang = k * 0.7;
              renderer.pushRaw('box', c[0] + Math.cos(ang) * v * 1.4, c[1] - 0.8 - v * v * 2.6, c[2] - l.side * (0.4 + v * 1.6), v * 3, ang, 0, 0.8 - v * 0.3, 0.8 - v * 0.3, 0.8 - v * 0.3,
                               k % 2 ? C.foam : C.water, 0.8 * (1 - v * 0.5), 0, 0, 0.3, null);
            }
            sound('drain' + lane + l.i, 'rr_sh_gush', c, 0.8, 0.9);
          }
          if (l.flow === 2) {
            // spray off the wheels of a car going down full
            for (k = 0; k < 4; k++) {
              v = (time * 2 + k / 4) % 1;
              renderer.pushRaw('box', at[0] - 3 + k * 2, at[1] + 0.6 + v * 1.2, at[2] + (k % 2 ? 2.4 : -2.4) * (1 + v * 0.4), v, v * 4, 0, 0.4, 0.4, 0.4, C.foam, 0.7 * (1 - v), 0, 0, 0.3, null);
            }
          }
          // where E does something
          if (spent(l)) return;
          var near = Math.hypot(l.valve[0] - p[0], l.valve[2] - p[2]) < 90;
          if (ours && l.lv < 1 && near) ring(renderer, l.valve, [0.4, 1, 0.5], time, true);
          if (!ours && l.lv > 0.02 && Math.hypot(l.drain[0] - p[0], l.drain[2] - p[2]) < 90) ring(renderer, l.drain, [1, 0.6, 0.2], time, true);
          if (ours && l === soon && l.lv < 0.9 && l.s0 - d < 200) beacon(renderer, l.valve, [0.4, 1, 0.5], time, 22);
          if (!ours && l === soon && l.lv > 0.3) beacon(renderer, l.drain, [1, 0.6, 0.2], time, 46);
        });
      });
    }

    function here(p) {
      var mine = ctx.myLane(), lanes = ['a', 'b'];
      for (var i = 0; i < 2; i++) {
        var list = lifts[lanes[i]] || [];
        for (var k = 0; k < list.length; k++) {
          var l = list[k], ours = l.lane === mine, pc = Math.round(l.lv * 100);
          if (spent(l)) continue;
          if (flat(p, l.valve) <= R && Math.abs(p[1] - l.valve[1]) < 4) {
            if (!ours) return { k: 'x', text: 'Their valve &bull; the drain cock is in the gallery underneath' };
            if (l.lv >= 1) return { k: 'x', text: 'Counterweight full &bull; bring the cart' };
            return { k: 'fill', text: 'Hold <b>E</b> to fill your counterweight (' + pc + '%)' };
          }
          if (flat(p, l.drain) <= R && Math.abs(p[1] - l.drain[1]) < 4) {
            if (ours) return { k: 'x', text: 'Your own drain cock &bull; keep them off it' };
            if (l.lv <= 0.01) return { k: 'x', text: 'Their counterweight is empty' };
            return { k: 'drain', text: 'Hold <b>E</b> to pull the plug on their counterweight (' + pc + '% full)' };
          }
        }
      }
      return null;
    }

    function gauge(l) {
      var pc = Math.round(l.shown * 100);
      return '<span style="display:inline-block;vertical-align:middle;width:58px;height:9px;border-radius:3px;border:1px solid rgba(255,255,255,.75);' +
        'background:linear-gradient(90deg,#38c0ea ' + pc + '%,rgba(10,30,50,.45) ' + pc + '%)"></span>';
    }
    function hud() {
      var parts = [];
      ['a', 'b'].forEach(function (lane) {
        var who = ctx.esc(ctx.arena.teamName(ctx.teamOfLane(lane))), l = next(lane);
        if (!l) { parts.push(who + ': both lifts climbed'); return; }
        var name = ctx.esc(l.name);
        if (onIt(l)) parts.push(who + ' ' + (l.lv > 0 ? '<b>hauled up</b> ' : '<b>crawling up</b> ') + name + ' ' + gauge(l));
        else parts.push(who + ': ' + name + ' ' + gauge(l));
      });
      return parts.join(' &bull; ');
    }

    function message(msg) {
      if (msg.k !== 'lift') return false;
      var mine = msg.lane === ctx.myLane(), l = (lifts[msg.lane] || [])[msg.i], name = l ? l.name : 'the lift', by = ctx.esc(msg.by || '');
      if (msg.state === 'full') {
        if (mine) ctx.say('lift', 'COUNTERWEIGHT FULL', 'go', 'rr_sh_full', by + ' filled ' + ctx.esc(name) + ' &bull; get the cart on it');
        else ctx.say('liftx', 'THEIR TANK IS FULL', 'bad', null, 'Drain ' + ctx.esc(name) + ' from the gallery underneath');
      } else if (msg.state === 'drained') {
        if (mine) ctx.say('lift', 'THEY PULLED THE PLUG!', 'bad', 'rr_sh_gush', by + ' drained ' + ctx.esc(name) + ' &bull; fill it again at the valve');
        else ctx.say('liftx', 'PLUG PULLED', 'go', 'rr_sh_gush', by + ' drained ' + ctx.esc(name));
      } else if (msg.state === 'hauled') {
        if (mine) ctx.say('lift', 'UP THE HILL!', 'go', 'rr_sh_full', 'The water hauled your cart up ' + ctx.esc(name));
      } else if (msg.state === 'tug') {
        if (mine) ctx.say('lift', 'TUGGED BACK!', 'bad', 'rr_sh_tug', 'Their full tank pulled your cart back down the lift');
        else ctx.say('liftx', 'YOUR TANK TUGGED THEM BACK', 'go', 'rr_sh_tug');
      }
      return true;
    }

    return {
      load: load, apply: apply, draw: draw, here: here, hud: hud, message: message,
      labels: { fill: 'Filling the counterweight', drain: 'Pulling the plug' }
    };
  };

  // =============================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, hash = Rigs.hash;
    var FACING = { 'z+': 0, 'z-': Math.PI, 'x+': Math.PI / 2, 'x-': -Math.PI / 2 };

    function players(ctx) { return ctx.players ? ctx.players() : []; }
    function nearest(ctx, at) {
      var best = null, bd = 1e9;
      players(ctx).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - at[0], pl.pos[2] - at[2]) + Math.abs(pl.pos[1] - at[1]);
        if (d < bd) { bd = d; best = pl; }
      });
      return { p: best, d: bd };
    }
    function say(ctx, name, at, vol) { if (ctx.sound) ctx.sound(name, at, vol); }
    function every(rig, key, t, secs) {
      if (rig[key] !== undefined && t - rig[key] < secs && t >= rig[key]) return false;
      rig[key] = t;
      return true;
    }
    function wrap(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }
    function far(pen, at, d) { return pen.away(at) > d; }
    /* Somebody in the pen's frame: one of the map's mannequins
       (static/js/game/mannequin.js), doing whatever ``o`` says. */
    function person(pen, f, o) { var M = global.Mannequin; return M && o ? M.draw(pen, f, o) : null; }
    var HATS = [{ hat: 'boater', band: '#d8322a' }, { hat: 'sunhat', band: '#1f52b0' }, { hat: 'cap', hatColour: '#2f8f5a' }, { hat: 'beret', hatColour: '#2a2f38' },
                { hat: 'boater', band: '#1f52b0' }, { hat: 'bandana', hatColour: '#d8322a' }, { hat: 'sunhat', band: '#ffd23a' }, { hat: 'bucket' }];
    function hatFor(k) { return HATS[Math.abs(Math.floor(k)) % HATS.length]; }

    // ------------------------------------------------------------ water
    /* Water coming down steps: foam sliding down each fall, ripples running
       along the basin to the next lip.  pts: [x, y, z, width, drop] with the
       fall on the +x side of each and the water running toward -x. */
    Rigs.register('sh_cascade', function (spec) {
      var pts = spec.pts || [], step = spec.step || 4.7;
      return {
        radius: 60,
        draw: function (pen, t, ctx) {
          var rig = this;
          pts.forEach(function (p, i) {
            if (far(pen, p, 230)) return;
            var f = frame(p, 0);
            for (var k = 0; k < 4; k++) {
              var u = (t * 1.5 + k / 4 + i * 0.31) % 1, z = (hash(i * 7 + k) - 0.5) * (p[3] - 0.8);
              pen.part(f, 'box', [step - 0.32, 1.35 + (1 - u) * p[4], z], [0.16, 0.7, 0.5], '#ffffff', { a: 0.75 });
            }
            for (k = 0; k < 2; k++) {
              u = (t * 0.45 + k / 2 + i * 0.17) % 1;
              pen.part(f, 'box', [step - 0.7 - u * (step - 1.6), 1.34, 0], [0.24, 0.05, p[3] * (0.9 - u * 0.3)], '#e6faff', { a: 0.7 * (1 - u) });
            }
            pen.part(f, 'box', [step - 0.7, 1.4, 0], [0.8, 0.16, p[3] - 0.6 + Math.sin(t * 9 + i) * 0.2], '#ffffff', { a: 0.6 });
          });
          var mid = pts[Math.floor(pts.length / 2)];
          if (mid && ctx.sound && !far(pen, mid, 60) && every(rig, 'snd', t, 1.3)) say(ctx, 'rr_sh_splash', mid, 0.35);
        }
      };
    });
    /* A tall fall of water (the aqueduct's, inside the Water House). */
    Rigs.register('sh_fall', function (spec) {
      var top = spec.p[1], bot = spec.bottom, w = spec.w || 3, h = top - bot;
      return {
        radius: 30,
        draw: function (pen, t, ctx) {
          if (far(pen, spec.p, 260)) return;
          var f = frame([spec.p[0], bot, spec.p[2]], 0);
          pen.part(f, 'box', [0, h / 2, 0], [w * 0.9, h, 0.35], '#9fe2f6', { a: 0.5, m: 'glass' });
          for (var k = 0; k < 16; k++) {
            var u = (t * 0.9 + hash(k * 3.1)) % 1, y = h * (1 - u * u);
            pen.part(f, 'box', [(hash(k) - 0.5) * w * 0.85, y, 0.1 + (hash(k * 2) - 0.5) * 0.5], [0.3, 1.2 + u * 1.6, 0.3], '#ffffff', { a: 0.7 });
          }
          for (k = 0; k < 9; k++) {
            u = (t * 1.3 + k / 9) % 1;
            var a = k * 0.7;
            pen.part(f, 'box', [Math.cos(a) * u * 2.6, 0.3 + Math.sin(u * Math.PI) * 1.4, Math.sin(a) * u * 1.6], [0.5, 0.5, 0.5], '#eafaff', { a: 0.6 * (1 - u) });
          }
          if (!far(pen, spec.p, 70) && every(this, 'snd', t, 0.9)) say(ctx, 'rr_sh_splash', [spec.p[0], bot, spec.p[2]], 0.5);
        }
      };
    });
    /* Every fountain of the city: a ring of jets, one in the middle. */
    Rigs.register('sh_fountains', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 900,
        draw: function (pen, t) {
          pts.forEach(function (p, j) {
            var d = pen.away(p);
            if (d > 330) return;
            var r = p[3], n = p[4], f = frame(p, 0), k, q, u, a, drops = d < 130 ? 5 : 3;
            for (k = 0; k < n; k++) {
              a = k / n * TAU + j;
              for (q = 0; q < drops; q++) {
                u = (t * 0.8 + q / drops + k * 0.13) % 1;
                var rr = r * (1 - u * 0.86), y = Math.sin(u * Math.PI) * r * 0.62;
                pen.part(f, 'box', [Math.cos(a) * rr, y, Math.sin(a) * rr], [0.26, 0.5, 0.26], '#eefbff', { a: 0.75, ry: a });
              }
            }
            var g = 1 + 0.16 * Math.sin(t * 3 + j);
            pen.part(f, 'cyl', [0, r * 0.42 * g, 0], [0.4, r * 0.84 * g, 0.4], '#c8f0fc', { a: 0.6, m: 'glass' });
            pen.part(f, 'box', [0, r * 0.86 * g, 0], [0.9, 0.5, 0.9], '#ffffff', { a: 0.7, ry: t * 3 });
          });
        }
      };
    });
    /* The mural on the great stair: light running over the wet tiles in
       waves, and now and then the sardine winks. */
    Rigs.register('sh_mural', function (spec) {
      var rows = spec.rows || [];
      return {
        radius: 80,
        draw: function (pen, t) {
          if (far(pen, spec.p, 260)) return;
          rows.forEach(function (r, i) {
            for (var k = 0; k < 3; k++) {
              var u = (t * 0.07 + k / 3) % 1, z = -22 + ((u * 60 + i * 1.7 + Math.sin(t * 0.8 + i) * 1.5) % 44);
              if (z > 21 || z < -21) continue;
              pen.part(frame([r[0] - 0.16, r[1] + 0.5, r[2] + z], 0), 'box', [0, 0, 0], [0.03, 0.9, 0.5 + 0.5 * Math.sin(t + i + k)], '#ffffff', { a: 0.34, m: 'neon' });
            }
          });
          if (t % 11 < 0.35 && rows[13]) {
            pen.part(frame([rows[13][0] - 0.2, rows[13][1] + 0.1, rows[13][2] + 11.5], 0), 'box', [0, 0.3, 0], [0.06, 1.7, 2.1], '#1f52b0');
          }
        }
      };
    });
    /* The Old Cistern: light off the water playing over the vault, the
       boatman poling round between the columns with his lamp, and the pale
       fish that have never seen the sun. */
    Rigs.register('sh_cistern', function (spec) {
      var x0 = spec.p[0] - spec.hx, x1 = spec.p[0] + spec.hx, z0 = spec.p[2] - spec.hz, z1 = spec.p[2] + spec.hz, y = spec.p[1];
      function lane(u) {                              // round the water, a long loop
        var w = x1 - x0 - 16, h = 13, L = 2 * (w + 2 * h), d = (u % 1) * L, cx = x0 + 8, mid = (z0 + z1) / 2;
        if (d < w) return [cx + d, mid - h, Math.PI / 2];
        d -= w; if (d < 2 * h) return [cx + w, mid - h + d, 0];
        d -= 2 * h; if (d < w) return [cx + w - d, mid + h, -Math.PI / 2];
        d -= w; return [cx, mid + h - d, Math.PI];
      }
      return {
        radius: 70,
        draw: function (pen, t) {
          if (far(pen, [(x0 + x1) / 2, y, (z0 + z1) / 2], 130)) return;
          for (var k = 0; k < 26; k++) {
            var px = mix(x0 + 4, x1 - 4, hash(k * 1.7)), pz = mix(z0 + 2, z1 - 2, hash(k * 2.9));
            var s = 1.4 + Math.sin(t * 1.4 + k) * 0.8;
            pen.part(frame([px + Math.sin(t * 0.5 + k) * 1.4, y + 13.6, pz + Math.cos(t * 0.4 + k) * 1.4], k), 'box', [0, 0, 0], [s * 1.6, 0.05, 0.35], '#c8f6ff', { a: 0.5, m: 'neon' });
            pen.part(frame([px, y + 0.66, pz], k + t * 0.1), 'box', [0, 0, 0], [s, 0.03, 0.22], '#ffffff', { a: 0.55 });
          }
          for (k = 0; k < 7; k++) {
            var u = t * 0.02 + k / 7, fp = lane(u), sw = Math.sin(t * 5 + k) * 0.4;
            var ff = frame([fp[0] + Math.sin(k * 5) * 2, y + 0.4, fp[1] + Math.cos(k * 3) * 2], fp[2]);
            pen.part(ff, 'box', [0, 0, 0], [0.32, 0.24, 1.3], '#fdf0e6'); pen.part(ff, 'box', [sw * 0.4, 0, -0.9], [0.08, 0.3, 0.6], '#f6d8cc', { ry: sw });
          }
          var q = lane(t * 0.008 + 0.3), boat = frame([q[0], y + 0.62 + Math.sin(t) * 0.05, q[1]], q[2]);
          pen.part(boat, 'box', [0, 0.35, 0], [2.6, 0.6, 7.4], '#8a5a36'); pen.part(boat, 'box', [0, 0.85, 0], [3.0, 0.4, 8.0], '#d8322a');
          pen.part(boat, 'box', [0, 1.0, 4.4], [1.4, 0.9, 1.2], '#8a5a36'); pen.part(boat, 'box', [0, 1.0, -4.4], [1.4, 0.9, 1.2], '#8a5a36');
          pen.part(boat, 'box', [0, 3.4, 4.2], [0.16, 4.2, 0.16], '#5e3b22'); pen.part(boat, 'box', [0, 5.3, 4.2], [0.8, 1.0, 0.8], '#ffd98a', { m: 'neon' });
          var M = global.Mannequin;
          if (M) {
            var st = Math.sin(t * 0.9), o = M.merge(M.idle(t, 3), { hat: 'boater', band: '#1f52b0', aimL: [0.3, 1.9 + st * 0.3, 1.0], aimR: [-0.2, 1.0 + st * 0.3, 1.1], lean: 0.08 + st * 0.06 });
            person(pen, child(boat, [0, 0.9, -2.6], 0, 0, 0), o);
            pen.rod(point(boat, [0.9, 6.6 + st * 0.6, -1.6]), point(boat, [1.6, -0.5, -4.6 - st]), 0.16, '#a8845c');
          }
        }
      };
    });

    // ------------------------------------------------------- the city's kit
    /* A clock on a wall: right, all day long. */
    Rigs.register('sh_clock', function (spec) {
      var r = spec.r || 2.6;
      return {
        radius: 12,
        draw: function (pen, t) {
          if (far(pen, spec.p, 340)) return;
          var f = frame(spec.p, FACING[spec.side] || 0), now = new Date(t * 1000);
          var m = now.getMinutes() + now.getSeconds() / 60, h = (now.getHours() % 12) + m / 60;
          pen.part(f, 'cyl', [0, 0, 0], [r * 2.3, 0.3, r * 2.3], BRASS, { rx: Math.PI / 2, m: 'metal' });
          pen.part(f, 'cyl', [0, 0, 0.06], [r * 2, 0.3, r * 2], '#fffaf0', { rx: Math.PI / 2 });
          if (pen.near) for (var k = 0; k < 12; k++) {
            var a = k / 12 * TAU;
            pen.part(f, 'box', [Math.sin(a) * r * 0.82, Math.cos(a) * r * 0.82, 0.24], [0.14 * r * 0.4, r * 0.18, 0.05], NAVY, { rz: -a });
          }
          [[h / 12 * TAU, 0.5, 0.15], [m / 60 * TAU, 0.76, 0.1]].forEach(function (q) {
            pen.part(f, 'box', [Math.sin(q[0]) * r * q[1] / 2, Math.cos(q[0]) * r * q[1] / 2, 0.28], [r * q[2], r * q[1], 0.06], '#141a26', { rz: -q[0] });
          });
          pen.part(f, 'cyl', [0, 0, 0.3], [r * 0.2, 0.1, r * 0.2], BRASS, { rx: Math.PI / 2, m: 'metal' });
        }
      };
    });
    /* Festival garlands: paper lanterns and pennants from one post to the next. */
    Rigs.register('sh_garland', function (spec) {
      var a = spec.p, b = spec.q, len = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), n = Math.max(6, Math.round(len / 2.2));
      var cols = ['#d8322a', '#ffd23a', '#1f6fb8', '#2f9a62', '#e8567a', '#fffaf0'], mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
      var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), sag = spec.sag || len * 0.07;
      function at(u, t) {
        var bow = Math.sin(u * Math.PI);
        return [mix(a[0], b[0], u) + Math.sin(t * 1.1 + a[2]) * bow * 0.25, mix(a[1], b[1], u) - bow * sag, mix(a[2], b[2], u) + Math.cos(t * 0.9 + a[0]) * bow * 0.25];
      }
      return {
        at: mid, radius: len / 2 + 6,
        draw: function (pen, t) {
          var d = pen.away(mid);
          if (d > 260) return;
          var last = at(0, t);
          for (var k = 1; k <= n; k++) {
            var p = at(k / n, t);
            if (d < 170) pen.rod(last, p, 0.07, '#4a3a30', null, 'box');
            if (k < n) {
              var f = frame(p, yaw), sw = Math.sin(t * 2.4 + k * 1.3 + a[0]) * 0.3, c = cols[(k + Math.floor(a[0])) % 6];
              if (k % 3 === 0) {
                pen.part(f, 'box', [0, -0.85, 0], [0.95, 1.2, 0.95], c, { rx: sw * 0.4, m: 'neon' });
                pen.part(f, 'box', [0, -0.2, 0], [0.5, 0.14, 0.5], '#4a3a30');
              } else pen.part(f, 'wedge', [0, -0.55, 0], [0.08, 0.95, 1.0], c, { rx: Math.PI, rz: sw });
            }
            last = p;
          }
        }
      };
    });
    /* Washing on a line across a street: shirts, a sheet, socks, a
       football shirt, long johns. */
    Rigs.register('sh_wash', function (spec) {
      var a = spec.p, b = spec.q, len = Math.hypot(b[0] - a[0], b[2] - a[2]), n = Math.max(3, Math.round(len / 2.6)), seed = spec.seed || 0;
      var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
      var cols = ['#fffaf0', '#d8322a', '#3f86d8', '#ffd23a', '#fffaf0', '#2f9a7a', '#f3aaa2', '#fffaf0'];
      function at(u) { return [mix(a[0], b[0], u), mix(a[1], b[1], u) - Math.sin(u * Math.PI) * 0.7, mix(a[2], b[2], u)]; }
      return {
        at: mid, radius: len / 2 + 4,
        draw: function (pen, t) {
          if (far(pen, mid, 230)) return;
          pen.rod(at(0), at(0.5), 0.06, '#d8d0c0', null, 'box'); pen.rod(at(0.5), at(1), 0.06, '#d8d0c0', null, 'box');
          for (var k = 0; k < n; k++) {
            var kind = Math.floor(hash(seed * 5 + k) * 5), c = cols[Math.floor(hash(seed * 3 + k * 2) * 8)];
            var sw = Math.sin(t * 1.7 + k * 0.9 + seed) * 0.22 + Math.sin(t * 0.6 + seed) * 0.12;
            var f = child(frame(at((k + 0.7) / (n + 0.4)), yaw), [0, 0, 0], 0, 0, sw);
            if (kind === 0) pen.part(f, 'box', [0, -1.7, 0], [0.07, 3.4, 2.2], c);
            else if (kind === 1 || kind === 4) {
              pen.part(f, 'box', [0, -1.1, 0], [0.12, 2.2, 1.4], c);
              pen.part(f, 'box', [0, -0.5, 0.95], [0.12, 0.8, 0.7], c, { rx: 0.3 }); pen.part(f, 'box', [0, -0.5, -0.95], [0.12, 0.8, 0.7], c, { rx: -0.3 });
              if (kind === 4) { pen.part(f, 'box', [0.07, -1.1, 0], [0.04, 2.2, 0.35], '#fffaf0'); pen.part(f, 'box', [-0.07, -1.1, 0], [0.04, 2.2, 0.35], '#fffaf0'); }
            } else if (kind === 2) {
              pen.part(f, 'box', [0, -0.3, 0], [0.12, 0.6, 1.4], c); pen.part(f, 'box', [0, -1.6, 0.36], [0.12, 2.2, 0.6], c); pen.part(f, 'box', [0, -1.6, -0.36], [0.12, 2.2, 0.6], c);
            } else for (var q = -1; q <= 1; q += 2) { pen.part(f, 'box', [0, -0.6, q * 0.4], [0.1, 1.1, 0.4], c); pen.part(f, 'box', [0, -1.05, q * 0.4 + 0.2], [0.1, 0.3, 0.7], c); }
          }
        }
      };
    });
    /* Smoke from the city's chimneys and its kilns, all in one rig. */
    Rigs.register('sh_smoke', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 900,
        draw: function (pen, t) {
          pts.forEach(function (p, j) {
            if (pen.away(p) > 420) return;
            var big = p[3] || 1;
            for (var k = 0; k < 5; k++) {
              var u = (t * 0.16 + k / 5 + j * 0.23) % 1, s = big * (0.8 + u * 2.6);
              pen.part(frame([p[0] + u * u * 9 * big + Math.sin(t + k + j) * 0.3, p[1] + u * 11 * big, p[2] - u * 3 * big], k + t * 0.2), 'box', [0, 0, 0], [s, s * 0.8, s], '#f2ece2', { a: 0.42 * (1 - u) });
            }
          });
        }
      };
    });
    /* Weather vanes: a brass sardine, a brass caravel. */
    Rigs.register('sh_vane', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (far(pen, spec.p, 480)) return;
          var f = frame(spec.p, 0.9 + Math.sin(t * 0.23) * 0.5 + Math.sin(t * 0.9) * 0.08);
          if (spec.what === 'fish') {
            pen.part(f, 'box', [0, 0.5, 0], [0.3, 1.5, 4.4], BRASS, { m: 'metal' }); pen.part(f, 'box', [0, 0.5, 2.6], [0.28, 0.9, 1.0], BRASS, { m: 'metal' });
            pen.part(f, 'box', [0, 1.1, -2.6], [0.24, 1.3, 0.8], BRASS, { m: 'metal', rx: 0.6 }); pen.part(f, 'box', [0, -0.1, -2.6], [0.24, 1.3, 0.8], BRASS, { m: 'metal', rx: -0.6 });
          } else {
            pen.part(f, 'box', [0, 0, 0], [0.5, 0.9, 5.0], BRASS, { m: 'metal' }); pen.part(f, 'box', [0, 0.7, 2.4], [0.5, 0.7, 1.0], BRASS, { m: 'metal' });
            pen.part(f, 'box', [0, 2.2, 0.8], [0.16, 2.8, 2.0], '#fffaf0', { ry: 0.2 }); pen.part(f, 'box', [0, 1.9, -1.4], [0.16, 2.2, 1.6], '#fffaf0', { ry: 0.2 });
          }
        }
      };
    });
    /* Flags on the towers: plain ones, and the city's own arms. */
    Rigs.register('sh_flag', function (spec) {
      var arms = spec.colour === 'arms', c = arms ? '#8a1f2e' : spec.colour, h = spec.h || 7, w = arms ? 7 : 5;
      return {
        radius: 16,
        draw: function (pen, t) {
          if (far(pen, spec.p, 480)) return;
          pen.part(frame(spec.p, 0), 'cyl', [0, h / 2, 0], [0.3, h, 0.3], '#5e3b22');
          var f = child(frame(spec.p, 2.0 + Math.sin(t * 0.3) * 0.2), [0, h - 1.5, 0], 0, 0, 0), n = 6, seg = f;
          for (var i = 0; i < n; i++) {
            seg = child(seg, [0, 0, i ? -w / n : -0.2], 0, Math.sin(t * 5 - i * 0.8) * 0.16, 0);
            pen.part(seg, 'box', [0, 0, -w / n / 2], [0.08, 2.8, w / n + 0.05], c);
            if (arms && i > 0 && i < 5) { pen.part(seg, 'box', [0, 0.5, -w / n / 2], [0.12, 0.6, w / n + 0.05], LEMON); pen.part(seg, 'box', [0, -0.7, -w / n / 2], [0.12, 0.35, w / n + 0.05], '#fffaf0'); }
          }
        }
      };
    });
    /* Candles on the casks: small flames that never quite agree. */
    Rigs.register('sh_candles', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 900,
        draw: function (pen, t) {
          pts.forEach(function (p, i) {
            if (pen.away(p) > 90) return;
            var f = frame(p, 0), k = 1 + 0.2 * Math.sin(t * 13 + i * 2) + 0.12 * Math.sin(t * 29 + i);
            pen.part(f, 'cyl', [0, 0.35, 0], [0.34, 0.7, 0.34], '#fff6e0');
            pen.part(f, 'box', [Math.sin(t * 7 + i) * 0.03, 0.75 + 0.24 * k, 0], [0.18, 0.46 * k, 0.18], '#ffb52e', { m: 'neon' });
            pen.part(f, 'sph', [0, 0.95, 0], [1.6 * k, 1.6 * k, 1.6 * k], '#ffd27a', { a: 0.13, m: 'neon' });
          });
        }
      };
    });
    /* Garden sprinklers, going round. */
    Rigs.register('sh_sprinklers', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 900,
        draw: function (pen, t) {
          pts.forEach(function (p, j) {
            if (pen.away(p) > 150) return;
            var f = frame(p, t * 1.6 + j);
            pen.part(f, 'cyl', [0, 0.5, 0], [0.3, 1.0, 0.3], BRASS, { m: 'metal' }); pen.part(f, 'box', [0, 1.05, 0], [0.2, 0.2, 2.0], BRASS, { m: 'metal' });
            for (var arm = -1; arm <= 1; arm += 2) for (var k = 0; k < 6; k++) {
              var u = (t * 1.8 + k / 6) % 1;
              pen.part(f, 'box', [arm * u * u * 1.6, 1.1 + Math.sin(u * 2.6) * 1.5, arm * (1 + u * 4.2)], [0.16, 0.16, 0.34], '#e6faff', { a: 0.7 * (1 - u * 0.6) });
            }
          });
        }
      };
    });

    // ------------------------------------------------------------- trams
    /* One of the city's yellow trams in its own frame, +z the way it goes:
       the skirt, the windows, the roof with its pole, the lamp, its name
       along the side; somebody always hanging on the back for the ride. */
    function tram(pen, f, t, o) {
      var c = o.colour || '#ffc52e', roll = o.roll || 0;
      for (var sz = -1; sz <= 1; sz += 2) for (var sx = -1; sx <= 1; sx += 2) {
        pen.part(f, 'cyl', [sx * 1.3, 0.6, sz * 2.1], [1.2, 0.3, 1.2], '#2a2f38', { rx: roll, rz: Math.PI / 2, m: 'metal' });
      }
      pen.part(f, 'box', [0, 1.0, 0], [3.2, 0.9, 11.4], '#7a4a2a');
      pen.part(f, 'box', [0, 2.5, 0], [3.9, 2.3, 11.8], c);
      pen.part(f, 'box', [0, 3.72, 0], [4.02, 0.24, 11.9], '#fff6e0');
      pen.part(f, 'box', [0, 4.75, 0], [3.7, 1.9, 11.4], '#2e4a62', { m: 'glass' });
      for (var k = 0; k < 6; k++) for (sx = -1; sx <= 1; sx += 2) pen.part(f, 'box', [sx * 1.86, 4.75, -5.2 + k * 2.08], [0.16, 1.9, 0.5], c);
      for (sz = -1; sz <= 1; sz += 2) {
        pen.part(f, 'box', [0, 4.75, sz * 5.76], [0.5, 1.9, 0.16], c); pen.part(f, 'box', [1.7, 4.75, sz * 5.7], [0.5, 1.9, 0.3], c); pen.part(f, 'box', [-1.7, 4.75, sz * 5.7], [0.5, 1.9, 0.3], c);
        pen.part(f, 'cyl', [0, 2.7, sz * 5.98], [1.0, 0.2, 1.0], '#fff3c4', { rx: Math.PI / 2, m: 'neon' });
        pen.part(f, 'box', [0, 1.3, sz * 6.05], [3.0, 0.5, 0.4], '#2a2f38', { m: 'metal' });
        pen.part(f, 'box', [0, 6.35, sz * 4.9], [2.6, 0.9, 0.24], '#17336e', o.name ? { dec: 't~' + o.name + '~#17336e~#ffffff~3.2', ry: sz < 0 ? Math.PI : 0 } : null);
      }
      pen.part(f, 'box', [0, 5.85, 0], [4.1, 0.36, 12.2], '#fff6e0'); pen.part(f, 'box', [0, 6.2, 0], [2.6, 0.5, 9.2], '#d9c9a4');
      pen.rod(point(f, [0, 6.5, -1.0]), point(f, [0, 9.6, -4.6]), 0.16, '#2a2f38'); pen.part(f, 'box', [0, 9.6, -4.6], [0.9, 0.2, 0.3], '#2a2f38');
      if (o.name && pen.near) for (sx = -1; sx <= 1; sx += 2) {
        pen.part(f, 'box', [sx * 1.98, 2.7, 0], [7.4, 1.1, 0.06], c, { ry: sx * Math.PI / 2, dec: 't~' + o.name + '~' + c + '~#8a1f2e~6.7' });
      }
      var M = global.Mannequin;
      if (M && pen.near) {
        person(pen, child(f, [0.7, 1.6, 4.4], 0, 0, 0), M.merge(M.idle(t, 5), { hat: 'peaked', hatColour: '#17336e', aimR: [-0.2, 1.1, 1.3] }));
        if (o.surfers) {
          // hanging on behind, one foot up, waving at everybody
          var s = Math.sin(t * 3);
          person(pen, child(f, [0.9, 1.1, -6.7], 0, 0, 0), M.merge(M.idle(t, 8), { hat: 'cap', hatColour: '#d8322a', backwards: true, aimL: [0.6, 2.4, 0.9], ra: -2.4 - s * 0.3, rx: 0.7, lean: -0.2, rk: 0.7, rl: -0.5 }));
          person(pen, child(f, [-1.0, 1.1, -6.7], 0, 0, 0), M.merge(M.idle(t, 9), { hat: 'bandana', hatColour: '#1f6fb8', aimR: [-0.6, 2.4, 0.9], la: -0.6, lx: 1.2 + s * 0.2, lean: -0.14 }));
        }
      }
    }
    /* A tram up and down its line: q the far end; it stops at both, dings,
       and comes back. */
    Rigs.register('sh_tram', function (spec, ctx) {
      var a = spec.p, b = spec.q, len = Math.hypot(b[0] - a[0], b[2] - a[2]), v = spec.v || 9, wait = 5, T0 = len / v + 1.2;
      var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), mid = [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2], stage = -1;
      return {
        at: mid, radius: len / 2 + 14,
        draw: function (pen, t) {
          var cyc = 2 * (T0 + wait), u = (t + (spec.phase || 0)) % cyc, back = u >= T0 + wait, w = back ? u - T0 - wait : u;
          var k = smooth(clamp(w / T0, 0, 1)), d = back ? 1 - k : k, moving = w < T0;
          var p = [mix(a[0], b[0], d), mix(a[1], b[1], d) + (moving ? Math.abs(Math.sin(t * 9)) * 0.05 : 0), mix(a[2], b[2], d)];
          if (far(pen, p, 420)) return;
          tram(pen, frame(p, yaw), t, { name: spec.name, colour: spec.colour, surfers: spec.surfers, roll: d * len / 0.6 });
          var st = (back ? 2 : 0) + (moving ? 0 : 1);
          if (st !== stage) { if (stage >= 0) say(ctx, 'rr_sh_tram', p, 0.7); stage = st; }
        }
      };
    });
    /* The tram named "Almost There": up the steep street it goes, slower
       and slower, wheels spinning, until its nose is at the stop -- and then
       it thinks better of it and slides all the way back down.  It has been
       doing this since 1911.  Somebody leans out and shrugs. */
    Rigs.register('sh_almost', function (spec, ctx) {
      var a = spec.p, b = spec.q, run = Math.hypot(b[0] - a[0], b[2] - a[2]), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), pitch = Math.atan2(b[1] - a[1], run);
      var mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], stage = 0;
      return {
        at: mid, radius: run / 2 + 14,
        draw: function (pen, t) {
          if (far(pen, mid, 420)) return;
          var u = (t % 34) / 34, d, slip = 0, hold = 0;
          if (u < 0.1) d = 0;
          else if (u < 0.62) { var k = (u - 0.1) / 0.52; d = 0.955 * (1 - Math.pow(1 - k, 2.4)); slip = k; }
          else if (u < 0.72) { d = 0.955 + 0.012 * Math.sin((u - 0.62) * 260); hold = 1; slip = 1; }
          else if (u < 0.93) { k = (u - 0.72) / 0.21; d = 0.955 * (1 - k * k * (3 - 2 * k)); hold = 2; }
          else d = 0;
          var p = [mix(a[0], b[0], d), mix(a[1], b[1], d) + 0.1, mix(a[2], b[2], d)];
          var f = child(frame(p, yaw), [0, 0, 0], -pitch, 0, slip > 0.7 && hold < 2 ? Math.sin(t * 17) * 0.012 : 0);
          tram(pen, f, t, { name: 'ALMOST THERE', roll: hold === 1 ? t * 14 : d * run / 0.6 });
          if (hold === 1 || (slip > 0.8 && hold === 0)) for (k = 0; k < 6; k++) {
            var v = (t * 2.4 + k / 6) % 1;
            pen.part(child(f, [k % 2 ? 1.4 : -1.4, 0.4 + v * 1.4, -2.4 - v * 2.6], 0, 0, 0), 'box', [0, 0, 0], [0.7 + v, 0.6 + v * 0.8, 0.7 + v], '#e8ddc8', { a: 0.5 * (1 - v) });
          }
          var M = global.Mannequin;
          if (M && hold && pen.near) person(pen, child(f, [2.0, 1.9, 4.0], 0, Math.PI / 2, 0), M.merge(M.idle(t, 2), { hat: 'peaked', hatColour: '#17336e', la: -0.9, ra: -0.9, lx: 0.9, rx: 0.9, tilt: 0.22 }));
          if (stage !== hold) { stage = hold; if (hold === 1) say(ctx, 'rr_sh_tug', p, 0.4); if (hold === 2) say(ctx, 'rr_sh_tram', p, 0.7); }
        }
      };
    });
    /* The iron lift's cage: up its shaft and down again, a few aboard. */
    Rigs.register('sh_cage', function (spec, ctx) {
      var y0 = spec.p[1], y1 = spec.top, h = y1 - y0, last = 0;
      return {
        radius: 40,
        draw: function (pen, t) {
          if (far(pen, spec.p, 330)) return;
          var u = (t % 26) / 26, k = u < 0.1 ? 0 : (u < 0.45 ? smooth((u - 0.1) / 0.35) : (u < 0.6 ? 1 : (u < 0.95 ? 1 - smooth((u - 0.6) / 0.35) : 0)));
          var f = frame([spec.p[0], y0 + h * k, spec.p[2]], 0);
          pen.part(f, 'box', [0, 0.2, 0], [6.4, 0.4, 6.4], '#8a5a36'); pen.part(f, 'box', [0, 7.4, 0], [6.6, 0.5, 6.6], '#8a5a36');
          pen.part(f, 'box', [0, 7.9, 0], [4.0, 0.5, 4.0], BRASS, { m: 'metal' });
          for (var x = -1; x <= 1; x += 2) for (var z = -1; z <= 1; z += 2) pen.part(f, 'box', [x * 3.0, 3.8, z * 3.0], [0.4, 7.0, 0.4], BRASS, { m: 'metal' });
          for (x = -1; x <= 1; x += 2) { pen.part(f, 'box', [x * 3.1, 1.7, 0], [0.1, 2.6, 5.6], '#8a5a36'); pen.part(f, 'box', [0, 1.7, x * 3.1], [5.6, 2.6, 0.1], '#8a5a36');
                                           pen.part(f, 'box', [x * 3.1, 5.0, 0], [0.06, 4.0, 5.6], '#cfeefa', { a: 0.25, m: 'glass' }); }
          pen.part(f, 'box', [0, 7.0, 0], [1.0, 0.4, 1.0], '#ffe9a8', { m: 'neon' });
          pen.rod(point(f, [0, 8.1, 0]), [spec.p[0], y1 + 13.6, spec.p[2]], 0.18, '#2a2f38');
          // the counterweight, down as the cage goes up
          pen.part(frame([spec.p[0] - 3.95, y1 - h * k + 1.5, spec.p[2]], 0), 'box', [0, 0, 0], [0.5, 4.0, 2.6], '#2a2f38', { m: 'metal' });
          var M = global.Mannequin;
          if (M && !far(pen, spec.p, 170)) {
            person(pen, child(f, [-1.4, 0.4, 1.3], 0, -2.2, 0), M.merge(M.idle(t, 1), { hat: 'peaked', hatColour: '#1f5148', aimR: [-1.2, 1.7, 0.9] }));
            person(pen, child(f, [1.4, 0.4, -0.6], 0, -1.4, 0), M.merge(M.idle(t, 2), { hat: 'sunhat', hold: 'camera', aimR: [-0.3, 2.2, 1.1] }));
            person(pen, child(f, [0.2, 0.4, -1.8], 0, 3.0, 0), M.merge(M.idle(t, 4), { hat: 'boater', holdL: 'bag' }));
          }
          var top = k > 0.99;
          if (top !== last) { last = top; say(ctx, 'rr_sh_full', point(f, [0, 4, 0]), 0.35); }
        }
      };
    });

    // -------------------------------------------------------- the river
    /* The ferry, orange and white, in from across the river, alongside for a
       while with its ramp down, and away again with its horn. */
    Rigs.register('sh_ferry', function (spec, ctx) {
      var dock = spec.p, state = -1;
      return {
        radius: 420,
        draw: function (pen, t) {
          var T1 = 78, u = (t % T1) / T1, x, z = 0, yaw = Math.PI, k, there = 0;      // bow to the north, side to the quay
          if (u < 0.3) { k = 1 - Math.pow(1 - u / 0.3, 2); x = -330 + 316 * k; z = 90 * (1 - k); yaw = Math.PI + 0.7 * (1 - k); }
          else if (u < 0.62) { x = -14; there = 1; }
          else { k = (u - 0.62) / 0.38; x = -14 - 316 * k * k; z = -110 * k * k; yaw = Math.PI - 0.8 * Math.min(1, k * 1.6); there = 2; }
          var bob = Math.sin(t * 0.8) * 0.18, f = child(frame([dock[0] + x, dock[1] + bob - 0.3, dock[2] + z], yaw), [0, 0, 0], 0, 0, Math.sin(t * 0.6) * 0.012);
          pen.part(f, 'box', [0, 1.4, 0], [13.0, 4.2, 44.0], '#f07a1e'); pen.part(f, 'box', [0, 1.4, 23.6], [9.0, 4.0, 4.0], '#f07a1e'); pen.part(f, 'box', [0, 1.4, 26.4], [5.0, 3.6, 2.6], '#f07a1e');
          pen.part(f, 'box', [0, 3.6, 0], [13.6, 0.5, 44.6], '#fffaf0'); pen.part(f, 'box', [0, 1.0, 0], [13.2, 0.6, 44.2], '#fffaf0');
          pen.part(f, 'box', [0, 6.2, -1], [11.6, 4.8, 36.0], '#fffaf0'); pen.part(f, 'box', [0, 6.6, -1], [11.8, 1.9, 33.0], '#2e4a62', { m: 'glass' });
          pen.part(f, 'box', [0, 8.9, -1], [13.0, 0.5, 38.0], '#f07a1e'); pen.part(f, 'box', [0, 11.0, 9], [8.4, 3.8, 8.0], '#fffaf0'); pen.part(f, 'box', [0, 11.6, 9.2], [8.6, 1.6, 7.8], '#2e4a62', { m: 'glass' });
          pen.part(f, 'box', [0, 13.2, 9], [9.6, 0.5, 9.2], '#f07a1e'); pen.part(f, 'cyl', [0, 12.4, -8], [4.0, 6.6, 4.0], '#fffaf0'); pen.part(f, 'cyl', [0, 14.6, -8], [4.1, 1.8, 4.1], '#f07a1e');
          for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 6.3, 10.2, -9], [0.2, 0.2, 21.0], '#fffaf0'); for (k = 0; k < 6; k++) pen.part(f, 'box', [s * 6.3, 9.7, -18.6 + k * 3.8], [0.2, 1.2, 0.2], '#fffaf0');
                                                for (k = 0; k < 4; k++) pen.part(f, 'torus', [s * 6.62, 2.4, -14 + k * 9], [1.9, 1.6, 1.9], '#2a2f38', { rz: Math.PI / 2 }); }
          pen.part(f, 'box', [0, 15.6, 11], [0.3, 4.4, 0.3], '#fffaf0');
          for (k = 0; k < 5; k++) { var v = (t * 0.3 + k / 5) % 1; pen.part(child(f, [Math.sin(k + t) * 0.6, 15.6 + v * 9, -8 - v * 7], 0, 0, 0), 'box', [0, 0, 0], [1.6 + v * 3, 1.4 + v * 2, 1.6 + v * 3], '#e8e2d8', { a: 0.4 * (1 - v) }); }
          if (there !== 1) for (k = 0; k < 6; k++) { v = (t * 0.7 + k / 6) % 1; pen.part(child(f, [0, -0.4, -23 - v * 26], 0, 0, 0), 'box', [0, 0, 0], [9 + v * 10, 0.2, 2.6], '#ffffff', { a: 0.5 * (1 - v) }); }
          var M = global.Mannequin;
          if (M && !far(pen, dock, 190)) for (k = 0; k < 5; k++) {
            var o = k % 2 ? M.merge(M.idle(t, k), M.wave(t + k, k % 4 === 1 ? 1 : -1)) : M.idle(t, k * 3);
            person(pen, child(f, [-5.2, 9.15, -18 + k * 4.4], 0, -Math.PI / 2, 0), M.merge(o, hatFor(k + 2)));
          }
          if (there !== state) { state = there; if (there) say(ctx, 'rr_sh_horn', dock, 0.8); }
        }
      };
    });
    /* Fishing boats out on the river: a bright hull, an eye at the bow, a
       brown sail, rocking; one of them always being followed by gulls. */
    Rigs.register('sh_boats', function (spec) {
      var n = spec.n || 6, cols = ['#e8443a', '#1f8fb0', '#ffd23a', '#2f9a62', '#fffaf0', '#d9569a'];
      return {
        radius: 420,
        draw: function (pen, t) {
          for (var k = 0; k < n; k++) {
            var u = ((t * (0.006 + hash(k) * 0.004) + hash(k * 7)) % 1), dir = k % 2 ? 1 : -1;
            var z = (u - 0.5) * 620 * dir, x = spec.p[0] - 60 - hash(k * 3) * 210;
            var f = child(frame([x, spec.p[1] + Math.sin(t * 1.1 + k) * 0.25, z + spec.p[2]], dir > 0 ? 0 : Math.PI), [0, 0, 0], Math.sin(t * 0.9 + k * 2) * 0.04, 0, Math.sin(t * 1.2 + k) * 0.06);
            var c = cols[k % 6];
            pen.part(f, 'box', [0, 0.9, 0], [4.4, 2.0, 13.0], c); pen.part(f, 'box', [0, 1.9, 0], [5.0, 0.5, 14.0], '#fffaf0'); pen.part(f, 'box', [0, 1.8, 7.4], [2.6, 2.4, 2.4], c); pen.part(f, 'box', [0, 2.7, 9.0], [1.2, 2.2, 1.2], c);
            pen.part(f, 'box', [0, 6.0, 1.0], [0.3, 9.0, 0.3], '#5e3b22'); pen.part(f, 'box', [0.1, 6.0, -1.8], [0.14, 6.4, 5.0], k % 2 ? '#c4582e' : '#fff1d6', { ry: 0.18 + Math.sin(t * 0.5 + k) * 0.08 });
            pen.part(f, 'box', [0, 3.3, -4.2], [3.0, 2.4, 2.6], '#fffaf0');
            for (var q = 0; q < 3; q++) { var v = (t * 0.5 + q / 3) % 1; pen.part(child(f, [0, -0.2, -7 - v * 9], 0, 0, 0), 'box', [0, 0, 0], [3 + v * 4, 0.12, 1.2], '#ffffff', { a: 0.45 * (1 - v) }); }
          }
        }
      };
    });
    /* The giant rooster over the far bank, all in tiles and gilt: turns his
       head, and every so often stands up, beats his wings and lets the whole
       city know. */
    Rigs.register('sh_rooster', function (spec, ctx) {
      var K = spec.k || 3.4;
      return {
        blocks: true, radius: 90,
        draw: function (pen, t) {
          var u = t % 47, up = u < 5 ? smooth(Math.min(u / 0.9, (5 - u) / 0.9)) : 0, beat = up * Math.sin(t * 7) * 0.5;
          var f = frame(spec.p, spec.yaw !== undefined ? spec.yaw : Math.PI / 2, K), sway = Math.sin(t * 0.4) * 0.03;
          var body = child(f, [0, 7.4 + up * 0.8, 0], -0.12 - up * 0.3, sway, 0);
          pen.part(f, 'box', [1.3, 2.4, 0], [0.9, 4.8, 0.9], OCHRE); pen.part(f, 'box', [-1.3, 2.4, 0], [0.9, 4.8, 0.9], OCHRE);
          for (var s = -1; s <= 1; s += 2) for (var k = -1; k <= 1; k++) pen.part(f, 'box', [s * 1.3 + k * 0.6, 0.2, 0.9 + (k ? 0 : 0.4)], [0.45, 0.4, 2.0], OCHRE);
          pen.part(body, 'box', [0, 0, 0], [5.0, 5.2, 8.0], '#1b2430'); pen.part(body, 'box', [0, -0.4, 3.4], [4.2, 4.4, 2.0], '#1b2430');
          pen.part(body, 'box', [0, 0.2, 0], [5.1, 1.0, 8.1], RED); pen.part(body, 'box', [0, 1.6, 0], [5.1, 0.5, 8.1], LEMON); pen.part(body, 'box', [0, -1.2, 0], [5.1, 0.5, 8.1], '#fffaf0');
          for (k = 0; k < 4; k++) for (s = -1; s <= 1; s += 2) pen.part(body, 'box', [s * 2.58, 0.2, -2.7 + k * 1.8], [0.12, 0.9, 0.9], LEMON, { rx: Math.PI / 4 });
          for (s = -1; s <= 1; s += 2) {
            var w = child(body, [s * 2.6, 1.6, 0.8], 0, 0, s * (0.12 + up * 1.15 + beat));
            pen.part(w, 'box', [s * 0.3, -1.6, -0.8], [0.6, 3.8, 5.6], '#1f52b0'); pen.part(w, 'box', [s * 0.36, -2.9, -1.4], [0.6, 1.4, 5.6], RED); pen.part(w, 'box', [s * 0.4, -3.9, -1.9], [0.6, 1.0, 5.0], LEMON);
          }
          for (k = 0; k < 5; k++) {
            var tail = child(body, [(k - 2) * 0.7, 1.6, -3.6], 0.5 + k % 2 * 0.2 + Math.sin(t * 0.9 + k) * 0.04, (k - 2) * 0.12, 0);
            pen.part(tail, 'box', [0, 2.6, -0.6], [0.7, 5.4, 1.2], ['#2f9a62', RED, '#1f52b0', LEMON, '#2f9a62'][k]); pen.part(tail, 'box', [0, 4.9, -1.7], [0.7, 1.4, 2.6], ['#2f9a62', RED, '#1f52b0', LEMON, '#2f9a62'][k]);
          }
          var look = Math.sin(t * 0.33) * 0.7 * (1 - up), neck = child(body, [0, 2.0, 3.4], -0.1 - up * 0.35, look, 0);
          pen.part(neck, 'box', [0, 1.9, 0], [2.6, 4.6, 2.6], '#1b2430'); pen.part(neck, 'box', [0, 0.9, 0], [2.8, 0.7, 2.8], LEMON); pen.part(neck, 'box', [0, 2.1, 0], [2.8, 0.7, 2.8], RED);
          var head = child(neck, [0, 4.6, 0.4], up * -0.35 + Math.sin(t * 1.3) * 0.04, 0, 0);
          pen.part(head, 'box', [0, 0.6, 0.2], [2.6, 2.6, 3.0], '#1b2430');
          for (s = -1; s <= 1; s += 2) { pen.part(head, 'box', [s * 1.32, 0.9, 0.7], [0.14, 0.9, 0.9], '#fffaf0'); pen.part(head, 'box', [s * 1.4, 0.9, 0.8], [0.1, 0.44, 0.44], '#141a26'); }
          pen.part(head, 'box', [0, 0.6 + up * 0.25, 2.3], [1.0, 0.6, 1.8], OCHRE); pen.part(head, 'box', [0, 0.0 - up * 0.3, 2.1], [0.9, 0.4, 1.3], '#d8902a');
          for (k = 0; k < 4; k++) pen.part(head, 'box', [0, 2.4 + (k === 1 ? 0.5 : 0), 1.2 - k * 0.8], [0.7, 1.3 + (k === 1 ? 0.7 : 0), 0.7], RED);
          pen.part(head, 'box', [0, -0.9, 1.6], [0.6, 1.4, 0.6], RED);
          if (up > 0.6 && every(this, 'crow', t, 20)) { if (ctx.sound2d) ctx.sound2d('rr_sh_crow', 0.35); }
        }
      };
    });
    /* A little traffic on the red bridge. */
    Rigs.register('sh_bridge', function (spec) {
      return {
        radius: 260,
        draw: function (pen, t) {
          for (var k = 0; k < 9; k++) {
            var u = (t * 0.02 * (k % 2 ? 1 : -1) + k / 9 + 10) % 1;
            pen.part(frame([spec.p[0] + (u - 0.5) * 400, spec.p[1] + 1.4, spec.p[2] + (k % 2 ? 2.4 : -2.4)], 0), 'box', [0, 0, 0], [k % 3 ? 5 : 11, 2.4, 2.4], ['#fffaf0', '#ffd23a', '#1f6fb8', '#d8322a'][k % 4]);
          }
        }
      };
    });
    /* The lighthouse lamp, going round even at noon out of habit. */
    Rigs.register('sh_light', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, t * 0.7);
          for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [0, 0, s * 9], [1.8, 1.2, 15], '#fff3c4', { a: 0.2, m: 'neon' });
          pen.part(f, 'box', [0, 0, 0], [1.0, 2.2, 2.4], '#fff6d8', { m: 'neon' });
        }
      };
    });

    // ------------------------------------------------- golden things
    function goldSardine(pen, f) {
      pen.part(f, 'box', [0, 0, 0], [1.6, 2.6, 7.4], BRASS, { m: 'metal' }); pen.part(f, 'box', [0, 0.1, 4.2], [1.4, 2.0, 1.8], BRASS, { m: 'metal' }); pen.part(f, 'box', [0, 0, 5.4], [1.1, 1.1, 1.0], '#ffd25a', { m: 'metal' });
      pen.part(f, 'box', [0, 0.1, -4.2], [1.1, 1.7, 1.6], BRASS, { m: 'metal' });
      pen.part(f, 'box', [0, 1.1, -5.8], [0.7, 0.9, 2.6], '#ffd25a', { m: 'metal', rx: 0.7 }); pen.part(f, 'box', [0, -1.0, -5.8], [0.7, 0.9, 2.6], '#ffd25a', { m: 'metal', rx: -0.7 });
      pen.part(f, 'box', [0, 1.7, 0.4], [0.5, 1.2, 2.2], '#ffd25a', { m: 'metal', rx: -0.3 });
      for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.76, 0.4, 4.3], [0.1, 0.6, 0.6], '#141a26'); for (var k = 0; k < 4; k++) pen.part(f, 'box', [s * 0.84, -0.1, 2.4 - k * 1.5], [0.08, 1.5, 0.3], '#fff0b0', { m: 'metal' }); }
    }
    Rigs.register('sh_goldfish', function (spec) {
      return { radius: 24, draw: function (pen, t) {
        if (far(pen, spec.p, 420)) return;
        goldSardine(pen, child(frame(spec.p, t * 0.25, spec.k || 1), [0, Math.sin(t * 0.8) * 0.5, 0], -0.5 + Math.sin(t * 0.8) * 0.14, 0, 0));
      } };
    });
    /* The crown at the top of the city. */
    Rigs.register('sh_crown', function (spec) {
      var jewels = ['#d8322a', '#1f8fe0', '#2fb36a', '#e8567a'];
      return { radius: 40, draw: function (pen, t) {
        if (far(pen, spec.p, 620)) return;
        var f = child(frame(spec.p, t * 0.18), [0, 1.0 + Math.sin(t * 0.7) * 0.3, 0], 0, 0, 0), n = 16;
        for (var k = 0; k < n; k++) {
          var a = k / n * TAU, g = child(f, [Math.sin(a) * 6.6, 0, Math.cos(a) * 6.6], 0, a, 0);
          pen.part(g, 'box', [0, 1.4, 0], [2.75, 2.8, 0.7], BRASS, { m: 'metal' }); pen.part(g, 'box', [0, 0.2, 0.1], [2.8, 0.6, 0.9], '#ffd25a', { m: 'metal' });
          if (k % 2 === 0) {
            pen.part(g, 'box', [0, 4.6, 0.3], [1.5, 4.2, 0.6], BRASS, { m: 'metal', rx: 0.1 }); pen.part(g, 'box', [0, 7.3, 0.6], [1.1, 1.1, 1.1], '#ffd25a', { m: 'metal', rx: 0.7, rz: 0.7 });
            pen.part(g, 'box', [0, 1.5, 0.42], [1.2, 1.2, 0.4], jewels[(k / 2) % 4], { m: 'neon', rz: Math.PI / 4 });
            pen.part(g, 'box', [0, 6.6 - 0.6, -1.4], [0.7, 0.7, 3.6], '#ffd25a', { m: 'metal', rx: -0.55 });
          } else pen.part(g, 'box', [0, 3.3, 0.1], [1.0, 1.4, 0.6], '#ffd25a', { m: 'metal' });
        }
        pen.part(f, 'cyl', [0, 1.6, 0], [12.0, 2.2, 12.0], '#8a1f2e'); pen.part(f, 'sph', [0, 4.6, 0], [10.6, 7.0, 10.6], '#a8283a'); pen.part(f, 'sph', [0, 9.0, 0], [2.4, 2.4, 2.4], '#ffd25a', { m: 'metal' });
        pen.part(f, 'box', [0, 11.0, 0], [0.7, 2.4, 0.7], '#ffd25a', { m: 'metal' }); pen.part(f, 'box', [0, 11.3, 0], [2.0, 0.7, 0.7], '#ffd25a', { m: 'metal' });
        for (k = 0; k < 5; k++) { var tw = Math.sin(t * 2.1 + k * 2.4); if (tw > 0.7) pen.part(child(f, [Math.sin(k * 1.3) * 7.2, 2 + k * 1.3, Math.cos(k * 1.3) * 7.2], 0, 0, 0), 'box', [0, 0, 0], [tw * 1.4, 0.12, 0.12], '#ffffff', { m: 'neon', ry: t + k }); }
      } };
    });
    /* The golden tin on its velvet: turns, and opens a crack. */
    Rigs.register('sh_goldtin', function (spec, ctx) {
      return { radius: 8, draw: function (pen, t) {
        if (far(pen, spec.p, 90)) return;
        var near = nearest(ctx, spec.p).d < 9, f = child(frame(spec.p, t * 0.6), [0, 0.7 + Math.sin(t * 1.6) * 0.1, 0], 0.25, 0, 0);
        this.open = (this.open || 0) + ((near ? 1 : 0) - (this.open || 0)) * 0.06;
        if (near && every(this, 'ding', t, 12)) say(ctx, 'rr_sh_glass', spec.p, 0.7);
        pen.part(f, 'box', [0, 0, 0], [2.2, 0.7, 3.4], '#ffd25a', { m: 'metal' }); pen.part(f, 'box', [0, 0.3, 0], [1.8, 0.2, 3.0], '#8a5a1c');
        for (var k = 0; k < 3; k++) pen.part(f, 'box', [-0.55 + k * 0.55, 0.42, 0], [0.4, 0.2, 2.5], '#c8d2dc', { m: 'metal' });
        pen.part(child(f, [0, 0.42, -1.7], -this.open * 1.1, 0, 0), 'box', [0, 0.06, 1.7], [2.24, 0.12, 3.44], BRASS, { m: 'metal' });
      } };
    });

    // ------------------------------------------------------ the people
    function wineGlass(pen, h) {
      pen.part(h, 'cyl', [0, 0.42, 0.3], [0.36, 0.42, 0.36], '#7a1830'); pen.part(h, 'cyl', [0, 0.1, 0.3], [0.07, 0.5, 0.07], '#e8f0f2');
      pen.part(h, 'cyl', [0, -0.12, 0.3], [0.32, 0.05, 0.32], '#e8f0f2');
    }
    function cup(pen, h) { pen.part(h, 'cyl', [0, 0.1, 0.3], [0.42, 0.36, 0.42], '#fffaf0'); pen.part(h, 'cyl', [0, -0.1, 0.3], [0.7, 0.05, 0.7], '#fffaf0'); }
    function fan(pen, h) { pen.part(h, 'box', [0, 0.7, 0.2], [1.1, 1.1, 0.06], '#e8c86a'); pen.part(h, 'cyl', [0, 0.05, 0.2], [0.1, 0.6, 0.1], '#8a5a36'); }
    function brush(pen, h) { pen.part(h, 'cyl', [0, 0.1, 0.5], [0.08, 1.0, 0.08], '#8a5a36', { rx: 1.2 }); pen.part(h, 'box', [0, -0.08, 0.98], [0.12, 0.12, 0.24], COBALT); }
    function parasol(pen, h, o) { pen.part(h, 'cyl', [0, 1.6, 0], [0.09, 3.6, 0.09], '#e8e0d0'); pen.part(h, 'cone', [0, 3.5, 0], [4.0, 0.9, 4.0], o.propColour || '#fffaf0'); }
    function cloth(pen, h) { pen.part(h, 'box', [0, 0.1, 0.35], [0.7, 0.1, 0.5], '#fffaf0'); }
    /* A shawl with a fringe, for whoever sings. */
    function shawl(pen, B, fr) {
      var T2 = fr.trunk;
      pen.part(T2, 'rbox', [0, 1.55, 0], [2.3, 1.0, 1.36], '#16171b'); pen.part(T2, 'box', [0, 1.0, 0], [2.34, 0.16, 1.4], RED);
    }

    var ROLES = {
      porter: function (pen, f, t, k, M) {
        var w = (t + k * 3) % 9 < 2.4;
        person(pen, f, M.merge(M.idle(t, k), w ? M.wave(t, -1) : null, { hat: 'peaked', hatColour: '#8a1f2e', hold: w ? 'flag' : null, holdColour: '#2f9a62', t: t }));
      },
      tourist: function (pen, f, t, k, M) {
        var up = (t * 0.3 + k) % 1 < 0.6;
        person(pen, f, M.merge(M.idle(t, k), hatFor(k), { hold: 'camera', aimR: up ? [-0.25, 2.2, 1.1] : [-0.9, 0.6, 1.3], aimL: up ? [0.3, 2.1, 1.1] : null, kit: ['satchel'], nod: up ? -0.12 : 0.1 }));
      },
      cafe: function (pen, f, t, k, M) {
        for (var i = 0; i < 2; i++) {
          var a = i * Math.PI + 0.5, g = child(f, [Math.cos(a) * 2.5, 0, Math.sin(a) * 2.5], 0, Math.atan2(-Math.cos(a), -Math.sin(a)), 0);
          var o = M.merge(M.idle(t, k + i), hatFor(k + i * 3), { sit: 'chair', seat: 1.2 });
          if (i) { var s = M.sip(t, k + i, -1); o.hold = cup; o.aimR = s.aimR; o.tip = s.tip; o.nod = s.nod; } else o = M.merge(o, M.talk(t, k, 1), { sit: 'chair', seat: 1.2 });
          person(pen, g, o);
        }
        pen.part(f, 'cyl', [0.5, 2.3, 0.2], [0.42, 0.3, 0.42], '#fffaf0'); pen.part(f, 'cyl', [-0.4, 2.22, -0.5], [1.0, 0.08, 1.0], '#fffaf0'); pen.part(f, 'cyl', [-0.4, 2.32, -0.5], [0.6, 0.2, 0.6], '#e8a24a');
      },
      baker: function (pen, f, t, k, M) {
        var s = Math.sin(t * 4) * 0.3;
        person(pen, f, M.merge(M.idle(t, k), { hat: 'chef', kit: ['apron'], aimL: [0.4, 1.1 + s * 0.3, 1.5 + s], aimR: [-0.4, 1.1 - s * 0.3, 1.5 - s], nod: 0.25 }));
      },
      clerk: function (pen, f, t, k, M) {
        var st = Math.max(0, Math.sin(t * 3));
        person(pen, f, M.merge(M.idle(t, k), { hat: 'visor', hatColour: '#2f7f5a', aimR: [-0.5, 0.9 + st * 0.9, 1.4], nod: 0.2, kit: ['tie'] }));
      },
      painter: function (pen, f, t, k, M) {
        var s = Math.sin(t * 2.4), c = Math.cos(t * 1.7);
        person(pen, f, M.merge(M.idle(t, k), { hat: 'beret', hatColour: '#a8322a', kit: ['apron'], hold: brush, aimR: [-0.3 + c * 0.4, 0.9 + s * 0.12, 1.9], holdL: cup, aimL: [0.9, 0.7, 1.0], lean: 0.24, nod: 0.3 }));
      },
      listener: function (pen, f, t, k, M) {
        for (var i = -1; i <= 1; i += 2) {
          var g = child(f, [0, 0, i * 2.6], 0, i > 0 ? Math.PI * 0.72 : Math.PI * 0.28, 0), clap = (t * 0.1 + k * 0.3) % 1 > 0.8;
          person(pen, g, M.merge(M.idle(t, k + i), clap ? M.clap(t, k + i) : { hold: wineGlass, aimR: M.sip(t, k + i, -1).aimR }, { sit: 'chair', seat: 1.2, sway: Math.sin(t * 0.9) * 0.06 }));
        }
      },
      barman: function (pen, f, t, k, M) {
        var s = Math.sin(t * 5) * 0.2;
        person(pen, f, M.merge(M.idle(t, k), { kit: ['apron'], hold: cloth, aimR: [-0.1 + s, 1.3, 1.4], holdL: wineGlass, aimL: [0.4, 1.3, 1.4], nod: 0.15 }));
      },
      mender: function (pen, f, t, k, M) {
        var s = Math.sin(t * 2.2);
        person(pen, f, M.merge(M.idle(t, k), { hat: 'beanie', aimL: [0.6, 1.0, 1.4], aimR: [-0.3 - s * 0.6, 1.1 + Math.abs(s) * 0.6, 1.5], nod: 0.3, turn: s * 0.1 }));
        pen.part(f, 'box', [0.4, 1.7, 1.7], [2.0, 2.4, 0.1], '#d8c79a', { a: 0.5, dec: 'sh_net', dw: true });
      },
      taster: function (pen, f, t, k, M) {
        var s = M.sip(t, k, -1);
        person(pen, f, M.merge(M.idle(t, k), { sit: 'chair', seat: 0, hold: wineGlass, aimR: s.aimR, tip: s.tip * 0.6, nod: s.nod, hat: k % 2 ? 'boater' : 'beret', turn: Math.sin(t * 0.4 + k) * 0.4 }));
      },
      gazer: function (pen, f, t, k, M) {
        person(pen, f, M.merge(M.idle(t, k), hatFor(k), { aimL: [0.4, 1.8, 1.8], aimR: [-0.4, 1.8, 1.8], lean: 0.2, nod: -0.1 }));
      },
      feast: function (pen, f, t, k, M) {
        for (var i = 0; i < 6; i++) {
          if (i === (k * 5) % 6) continue;                  // one of them is off dancing
          var sd = i % 2 ? 1 : -1, x = -2.8 + Math.floor(i / 2) * 2.8, g = child(f, [x, 0, sd * 2.5], 0, sd > 0 ? Math.PI : 0, 0), n = k * 7 + i, o = M.idle(t, n), toast = t % 16 > 13.2;
          if (toast) o = M.merge(o, { hold: wineGlass, aimR: [-0.3, 2.6, 1.5], nod: -0.15 });
          else if (i % 3 === 0) { var s = M.sip(t, n, -1); o = M.merge(o, { hold: wineGlass, aimR: s.aimR, tip: s.tip * 0.6, nod: s.nod }); }
          else if (i % 3 === 1) o = M.merge(o, M.talk(t, n, 1));
          else o = M.merge(o, { aimL: [0.5, 1.2, 1.4], aimR: [-0.5, 1.2 + Math.max(0, Math.sin(t * 2 + n)) * 0.9, 1.4], nod: 0.2 });
          person(pen, g, M.merge(o, hatFor(n), { sit: 'chair', seat: 0 }));
        }
        for (i = 0; i < 5; i++) {
          pen.part(f, 'cyl', [-3.4 + i * 1.7, 1.12, i % 2 ? 0.6 : -0.6], [1.1, 0.08, 1.1], '#fffaf0'); pen.part(f, 'box', [-3.4 + i * 1.7, 1.24, i % 2 ? 0.6 : -0.6], [0.24, 0.2, 0.9], '#8a9ab0', { ry: i });
        }
        pen.part(f, 'cyl', [0, 1.5, 0], [0.5, 0.9, 0.5], '#2f5a34'); pen.part(f, 'cyl', [2.4, 1.4, 0.1], [0.7, 0.6, 0.7], TERRA);
      },
      busker: function (pen, f, t, k, M) {                 // an accordion, breathing in and out
        var s = Math.sin(t * 2.6) * 0.35, F = person(pen, f, M.merge(M.idle(t, k), { hat: 'beret', aimL: [1.1 + s, 1.0, 1.2], aimR: [-1.1 - s, 1.0, 1.2], tilt: Math.sin(t * 1.3) * 0.14, bob: Math.abs(Math.sin(t * 2.6)) * 0.12 }));
        if (F) { pen.part(F.trunk, 'box', [0, 1.0, 1.2], [1.5 + s * 1.6, 1.4, 0.8], '#2a2f38'); pen.part(F.trunk, 'box', [0.95 + s * 0.8, 1.0, 1.2], [0.5, 1.6, 0.9], '#a8182a'); pen.part(F.trunk, 'box', [-0.95 - s * 0.8, 1.0, 1.2], [0.5, 1.6, 0.9], '#a8182a'); }
        pen.part(f, 'cyl', [1.6, 0.1, 2.0], [1.4, 0.2, 1.4], '#2a2f38'); pen.part(f, 'cyl', [1.6, 0.2, 2.0], [0.9, 0.1, 0.9], BRASS, { m: 'metal' });
      },
      dancers: function (pen, f, t, k, M) {                // two couples in a ring, arms up, fingers clicking
        for (var i = 0; i < 4; i++) {
          var a = t * 0.8 + i * Math.PI / 2, hop = Math.abs(Math.sin(t * 5.2 + i * Math.PI));
          var g = child(f, [Math.cos(a) * 3.0, 0, Math.sin(a) * 3.0], 0, -a + (i % 2 ? Math.PI : 0), 0);
          person(pen, g, M.merge(M.walk(t * 5.2 + i, 0.5), { la: -2.7, ra: -2.7, lx: 0.55, rx: 0.55, bob: hop * 0.4, twist: Math.sin(t * 2.6 + i) * 0.2, hat: i % 2 ? 'bandana' : 'boater', hatColour: i % 2 ? ['#d8322a', '#2f9a62'][k % 2] : null }));
        }
      },
      seller: function (pen, f, t, k, M) {                 // balloons, and one that is getting away
        var F = person(pen, f, M.merge(M.idle(t, k), { hat: 'boater', band: '#d8322a', aimR: [-0.6, 2.8, 0.6], kit: ['apron'] })), cols = [RED, LEMON, '#3f86d8', '#2fb36a', '#e8567a', '#ff9d2e'];
        if (!F) return;
        var hand = point(F.hand.r, [0, 0, 0]);
        for (var i = 0; i < 9; i++) {
          var a = i * 2.4, up = 5.2 + (i % 3) * 1.2, b = [hand[0] + Math.cos(a) * (0.8 + i * 0.16) + Math.sin(t * 0.8 + i) * 0.3, hand[1] + up, hand[2] + Math.sin(a) * (0.8 + i * 0.16)];
          pen.rod(hand, b, 0.03, '#fffaf0', null, 'box'); pen.part(frame(b, 0), 'sph', [0, 0.7, 0], [1.3, 1.6, 1.3], cols[i % 6]);
        }
        var u = (t % 24) / 24; b = [hand[0] + Math.sin(u * 14) * 3 * u, hand[1] + 6 + u * 70, hand[2] + u * 12];
        pen.part(frame(b, 0), 'sph', [0, 0, 0], [1.3, 1.6, 1.3], cols[Math.floor(t / 24) % 6]);
      }
    };
    /* Everybody with something to do in one spot: [x, y, z, yaw, role, seed]. */
    Rigs.register('sh_folk', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 900,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M) return;
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i], d = pen.away(q);
            if (d > 145) continue;
            var was = pen.near;
            pen.near = d < 80;
            if (ROLES[q[4]]) ROLES[q[4]](pen, frame(q, q[3]), t, q[5], M);
            pen.near = was;
          }
        }
      };
    });
    /* People going somewhere: each line [a, b, n, kind] walked to and fro --
       "stroll" with bags and parasols, "run" children after each other. */
    Rigs.register('sh_walkers', function (spec) {
      var lines = (spec.lines || []).map(function (l) {
        var yaw = Math.atan2(l[1][0] - l[0][0], l[1][2] - l[0][2]), len = Math.hypot(l[1][0] - l[0][0], l[1][2] - l[0][2]);
        return { a: l[0], b: l[1], n: l[2], kind: l[3], yaw: yaw, len: len, mid: [(l[0][0] + l[1][0]) / 2, (l[0][1] + l[1][1]) / 2, (l[0][2] + l[1][2]) / 2] };
      });
      return {
        radius: 900,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M) return;
          lines.forEach(function (l, j) {
            if (pen.away(l.mid) > 150 + l.len / 2) return;
            var run = l.kind === 'run', v = run ? 9 : 3.1;
            for (var i = 0; i < l.n; i++) {
              var k = j * 7 + i, T1 = l.len / v, wait = run ? 0.6 : 3, cyc = 2 * (T1 + wait), u = (t + (run ? i * 0.7 : hash(k) * cyc)) % cyc, back = u >= T1 + wait;
              if (back) u -= T1 + wait;
              var walking = u < T1, d = clamp(u / T1, 0, 1), e = back ? 1 - d : d, off = run ? Math.sin(t * 2 + i) * 0.6 : (i - (l.n - 1) / 2) * 1.6;
              var p = [mix(l.a[0], l.b[0], e) + Math.cos(l.yaw) * off, mix(l.a[1], l.b[1], e), mix(l.a[2], l.b[2], e) - Math.sin(l.yaw) * off];
              if (pen.away(p) > 150) continue;
              var turn = walking ? 0 : smooth((u - T1) / wait) * Math.PI, o;
              if (walking) o = run ? M.run(u * 10 + i, 0.8) : M.walk(d * l.len / 3.8 * TAU, 0.5); else o = M.idle(t, k);
              if (run) o = M.merge(o, { scale: 0.78, hat: i ? null : 'cap', hatColour: RED });
              else o = M.merge(o, hatFor(k), k % 3 === 0 ? { hold: parasol, holdColour: ['#fffaf0', '#f3aaa2', '#bfe0f2'][k % 3], aimR: [-0.7, 1.3, 0.8], t: t } : (k % 3 === 1 ? { holdL: 'bag', la: -0.1 } : { kit: ['satchel'] }));
              person(pen, frame(p, l.yaw + (back ? Math.PI : 0) + turn), o);
            }
          });
        }
      };
    });

    /* The sardine grills: the coals, the row of fish, the one with the straw
       fan, smoke enough for the whole quay. */
    Rigs.register('sh_grill', function (spec, ctx) {
      return {
        radius: 30,
        draw: function (pen, t) {
          if (far(pen, spec.p, 260)) return;
          var f = frame(spec.p, 0), k;
          for (k = 0; k < 7; k++) {
            var turn = Math.floor((t + k * 1.7) / 7) % 2, fl = (t + k * 1.7) % 7, hop = fl < 0.5 ? Math.sin(fl / 0.5 * Math.PI) : 0;
            pen.part(f, 'box', [0, 0.16 + hop * 1.2, -2.7 + k * 0.9], [1.6, 0.2, 0.42], turn ? '#6a7688' : '#93a0b4', { rz: hop * Math.PI }); pen.part(f, 'box', [-0.95, 0.16 + hop * 1.2, -2.7 + k * 0.9], [0.4, 0.1, 0.5], '#6a7688');
          }
          for (k = 0; k < 8; k++) {
            var u = (t * 0.22 + k / 8) % 1, s = 1.2 + u * 5;
            pen.part(frame([spec.p[0] + u * u * 12, spec.p[1] + 0.6 + u * 15, spec.p[2] - 2 + (k % 3) * 2 - u * 4], k + t * 0.1), 'box', [0, 0, 0], [s, s * 0.8, s], '#e8e4de', { a: 0.36 * (1 - u) });
          }
          for (k = 0; k < 5; k++) { u = (t * 1.4 + k / 5) % 1; pen.part(f, 'box', [Math.sin(k * 3 + t) * 0.7, u * 2.4, -2.4 + k * 1.2], [0.1, 0.1, 0.1], '#ffb52e', { m: 'neon', a: 1 - u }); }
          var M = global.Mannequin;
          if (M && !far(pen, spec.p, 150)) {
            var w = Math.sin(t * 9) * 0.3;
            person(pen, child(f, [2.9, -2.1, -0.8], 0, -Math.PI / 2, 0), M.merge(M.idle(t, spec.side), { hat: 'chef', kit: ['apron'], hold: fan, aimR: [-0.5 + w, 1.0, 1.6], nod: 0.2 }));
            person(pen, child(f, [2.9, -2.1, 2.2], 0, -Math.PI / 2 - 0.3, 0), M.merge(M.idle(t, spec.side + 3), { hat: 'bandana', kit: ['apron'], aimR: [-0.4, 0.8 + Math.max(0, Math.sin(t * 1.6)) * 0.5, 1.9], aimL: [0.6, 0.8, 1.4] }));
          }
          if (!far(pen, spec.p, 45) && every(this, 'hiss', t, 2.6)) say(ctx, 'rr_sh_grill', spec.p, 0.5);
        }
      };
    });
    /* The fish market's hands: the catch goes down each row from one to the
       next through the air. */
    Rigs.register('sh_fishers', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 60,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M || far(pen, spec.p, 170)) return;
          var beat = 1.5, slot = Math.floor(t / beat), u = (t % beat) / beat;
          pts.forEach(function (q, i) {
            var r = Math.floor(i / 4), k = i % 4, has = (slot + r * 2) % 4, throwing = k === has && u < 0.35, catching = k === (has + 1) % 4 && k > 0 && u > 0.5;
            var next = k < 3 ? 1 : -1, side = q[3] === 0 ? next : -next;
            person(pen, frame(q, q[3]), M.merge(M.idle(t, i), { hat: i % 2 ? 'bandana' : 'beanie', hatColour: ['#d8322a', '#1f52b0', '#2f9a62', '#ffd23a'][k], kit: ['apron'],
              aimL: throwing || catching ? [1.0 * side + 0.4, 2.2, 1.2] : [0.5, 0.9, 1.3], aimR: throwing || catching ? [1.0 * side - 0.4, 2.2, 1.2] : [-0.5, 0.9 + Math.max(0, Math.sin(t * 4 + i)) * 0.5, 1.3], turn: side * (throwing || catching ? 0.7 : 0) }));
          });
          for (var r = 0; r < pts.length / 4; r++) {
            var h2 = (slot + r * 2) % 4;
            if (h2 > 2) continue;
            var a = pts[r * 4 + h2], b = pts[r * 4 + h2 + 1];
            if (!a || !b) continue;
            var v = clamp((u - 0.2) / 0.5, 0, 1), p = [mix(a[0], b[0], v), a[1] + 4.2 + Math.sin(v * Math.PI) * 2.6, a[2]], f = child(frame(p, Math.PI / 2), [0, 0, 0], v * 7, 0, 0);
            pen.part(f, 'box', [0, 0, 0], [0.6, 0.9, 2.4], '#8a9ab0'); pen.part(f, 'box', [0, 0.2, 0], [0.62, 0.5, 2.3], '#4a6a92'); pen.part(f, 'box', [0, 0, -1.5], [0.3, 1.2, 0.5], '#4a6a92');
          }
        }
      };
    });
    /* A singer and a guitar: in the tavern, or at a window over the street. */
    Rigs.register('sh_fado', function (spec, ctx) {
      return {
        radius: 16,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M || far(pen, spec.p, 130)) return;
          var f = frame(spec.p, spec.yaw || 0), s = Math.sin(t * 0.7), big = Math.max(0, Math.sin(t * 0.35));
          person(pen, child(f, [-1.6, 0, 0.8], 0, 0, 0), M.merge(M.idle(t, 2), { kit: [shawl], aimL: [0.7 + big * 0.9, 1.4 + big * 0.7, 1.2], aimR: [-0.7 - big * 0.9, 1.4 + big * 0.7, 1.2], nod: -0.16 - big * 0.16, sway: s * 0.07 }));
          if (!spec.solo) {
            pen.part(f, 'box', [1.8, 0.6, -0.4], [1.3, 1.2, 1.3], '#5e3b22');
            person(pen, child(f, [1.8, 0, -0.4], 0, -0.25, 0), { sit: 'chair', seat: 1.2, play: 'guitar', t: t, seed: 1, hat: 'beret' });
          }
          for (var k = 0; k < 4; k++) {
            var u = (t * 0.25 + k / 4) % 1, g = child(f, [-1.6 + Math.sin(u * 7 + k) * 1.2, 5.4 + u * 3.4, 1.6 + u * 2.4], 0, 0, 0.2);
            pen.part(g, 'box', [0, 0, 0], [0.36, 0.28, 0.1], NAVY, { a: 1 - u }); pen.part(g, 'box', [0.15, 0.4, 0], [0.07, 0.8, 0.08], NAVY, { a: 1 - u });
          }
          if (!far(pen, spec.p, 48) && every(this, 'song', t, 5.2)) say(ctx, 'rr_sh_fado', spec.p, 0.8);
        }
      };
    });
    Rigs.register('sh_piano', function (spec, ctx) {
      return {
        radius: 12,
        draw: function (pen, t) {
          if (far(pen, spec.p, 130)) return;
          var M = global.Mannequin, f = frame(spec.p, Math.PI), near = nearest(ctx, spec.p).d < 16;
          for (var k = 0; k < 14; k++) { var dn = Math.sin(t * 6 + k * 2.3) > 0.7; pen.part(f, 'box', [-2.1 + k * 0.32, 2.9 - (dn ? 0.07 : 0), 0], [0.28, 0.1, 0.7], k % 3 === 1 ? '#1b1a20' : '#fffdf6'); }
          if (M) person(pen, child(f, [0, 0, -2.3], 0, 0, 0), M.merge(M.idle(t, 6), { sit: 'chair', seat: 1.2, hat: 'tophat', aimL: [0.6 + Math.sin(t * 3) * 0.5, 1.0, 1.7], aimR: [-0.6 + Math.sin(t * 2.3) * 0.5, 1.0, 1.7], sway: Math.sin(t * 1.5) * 0.1, nod: 0.12 }));
          if (near && every(this, 'tune', t, 3.0)) say(ctx, 'rr_sh_piano', spec.p, 0.6);
        }
      };
    });
    /* The timetable over the arch: turns over a page every few seconds. */
    Rigs.register('sh_board', function (spec) {
      var pages = [['CROWN  UPHILL', 'QUAY  DOWNHILL', 'CASTLE  STAIRS'], ['ALMOST THERE  1911', 'LUNCH  13:00 SHARP', 'NAP  UNTIL 15:00']];
      return {
        radius: 20,
        draw: function (pen, t) {
          if (far(pen, spec.p, 150)) return;
          var f = frame(spec.p, Math.PI / 2), u = (t % 9) / 9, pg = Math.floor(t / 9) % 2;
          pen.part(f, 'box', [0, 0, 0], [17, 6.4, 0.6], '#1b1a20'); pen.part(f, 'box', [0, 3.4, 0], [17.6, 0.5, 0.9], BRASS, { m: 'metal' });
          for (var r = 0; r < 3; r++) {
            var flip = clamp((u * 9 - r * 0.25) / 0.4, 0, 1), ang = (1 - flip) * -Math.PI / 2;
            pen.part(f, 'box', [0, 1.9 - r * 1.9, 0.36], [16, 1.6, 0.1], '#22262c', { rx: ang, dec: 't~' + pages[pg][r] + '~#22262c~#ffd98a~10.0' });
          }
        }
      };
    });
    /* The bandstand's four: a tuba, a drum, a trumpet, a triangle. */
    Rigs.register('sh_band', function (spec, ctx) {
      return {
        radius: 20,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M || far(pen, spec.p, 170)) return;
          for (var i = 0; i < 4; i++) {
            var a = i * Math.PI / 2 + 0.4, f = child(frame(spec.p, 0), [Math.sin(a) * 4.4, 0, Math.cos(a) * 4.4], 0, a, 0), b = Math.sin(t * 5 + i) * 0.1;
            var o = M.merge(M.idle(t, i), { hat: 'peaked', hatColour: '#8a1f2e', bob: Math.abs(Math.sin(t * 2.5)) * 0.1 });
            if (i === 0) { o.aimL = [0.6, 1.0, 1.3]; o.aimR = [-0.6, 1.4, 1.2]; }
            if (i === 1) { o.aimL = [0.6, 0.6 + Math.max(0, Math.sin(t * 5)) * 0.8, 1.4]; o.aimR = [-0.6, 0.6 + Math.max(0, -Math.sin(t * 5)) * 0.8, 1.4]; }
            if (i === 2) { o.aimL = [0.3, 2.3, 1.5]; o.aimR = [-0.1, 2.4, 1.3]; o.nod = -0.2; }
            if (i === 3) { o.aimL = [0.7, 2.2, 1.2]; o.aimR = [-0.2, 1.9 + b * 3, 1.4]; }
            person(pen, f, o);
            if (i === 0) { pen.part(f, 'cyl', [0, 3.2, 1.6], [1.5, 2.4, 1.5], BRASS, { m: 'metal' }); pen.part(f, 'cyl', [0, 5.4 + b, 1.5], [2.8, 1.0, 2.8], BRASS, { m: 'metal' }); }
            if (i === 1) { pen.part(f, 'cyl', [0, 2.2, 1.8], [2.6, 1.5, 2.6], '#fffaf0'); pen.part(f, 'cyl', [0, 2.2, 1.8], [2.7, 0.8, 2.7], RED); }
            if (i === 2) { pen.part(f, 'cyl', [0, 4.7, 2.6], [0.24, 2.6, 0.24], BRASS, { m: 'metal', rx: Math.PI / 2 - 0.2 }); pen.part(f, 'cyl', [0, 4.95 + b * 0.5, 4.0], [1.2, 0.5, 1.2], BRASS, { m: 'metal', rx: Math.PI / 2 - 0.2 }); }
            if (i === 3) { pen.rod(point(f, [0.3, 4.6, 1.6]), point(f, [0.9, 3.6, 1.6]), 0.1, '#d8dde2'); pen.rod(point(f, [0.9, 3.6, 1.6]), point(f, [-0.3, 3.6, 1.6]), 0.1, '#d8dde2'); pen.rod(point(f, [-0.3, 3.6, 1.6]), point(f, [0.3, 4.6, 1.6]), 0.1, '#d8dde2'); }
          }
          if (!far(pen, spec.p, 60) && every(this, 'tune', t, 3.1)) say(ctx, 'rr_sh_piano', spec.p, 0.4);
        }
      };
    });
    /* The wedding on the convent's steps: the two of them in the door, the
       guests either side throwing rice, somebody with a camera telling them
       to stand closer. */
    Rigs.register('sh_wedding', function (spec, ctx) {
      return {
        radius: 24,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M || far(pen, spec.p, 180)) return;
          var f = frame(spec.p, Math.PI), s = Math.sin(t * 0.8), kiss = t % 20 < 3;
          function veil(p2, B, fr) {
            var H = fr.head; p2.part(H, 'box', [0, 0.5, -0.8], [1.5, 1.7, 0.1], '#ffffff', { a: 0.75 }); p2.part(H, 'box', [0, -0.7, -1.0], [1.7, 2.0, 0.1], '#ffffff', { a: 0.6, rx: 0.12 });
            p2.part(H, 'cyl', [0, 1.3, 0], [1.6, 0.2, 1.5], '#fff4f8'); p2.part(fr.pelvis, 'cone', [0, -0.5, 0], [3.6, 3.4, 3.6], '#ffffff');
          }
          function bouquet(p2, h) { p2.part(h, 'cone', [0, 0.1, 0.3], [0.5, 0.8, 0.5], LEAF, { rx: Math.PI }); for (var q = 0; q < 5; q++) p2.part(h, 'box', [Math.cos(q * 1.3) * 0.3, 0.6, 0.3 + Math.sin(q * 1.3) * 0.3], [0.32, 0.32, 0.32], ['#e8344a', '#fffaf0', '#f05ab4'][q % 3]); }
          person(pen, child(f, [-1.1, 0, 0], 0, kiss ? 0.9 : 0.15, 0), M.merge(M.idle(t, 1), { hat: 'tophat', kit: ['tie'], aimL: [0.9, 1.4, 0.8], ra: kiss ? 0 : -2.5 - s * 0.2, rx: 0.4 }));
          person(pen, child(f, [1.1, 0, 0], 0, kiss ? -0.9 : -0.15, 0), M.merge(M.idle(t, 2), { kit: [veil], hold: bouquet, aimR: [-0.3, 0.9, 1.3], la: kiss ? 0 : -2.5 + s * 0.2, lx: 0.4 }));
          for (var i = 0; i < 8; i++) {
            var sd = i % 2 ? 1 : -1, z = 3.6 + Math.floor(i / 2) * 2.7, toss = Math.max(0, Math.sin(t * 2.2 + i * 1.7));
            person(pen, child(f, [sd * 4.4, 0, z], 0, -sd * Math.PI / 2 + sd * 0.4, 0), M.merge(M.idle(t, i + 5), hatFor(i), { ra: -1.2 - toss * 1.6, rx: 0.3, la: i % 3 ? -1.2 - toss * 1.4 : 0 }));
          }
          for (i = 0; i < 40; i++) {
            var u = (t * 0.55 + hash(i)) % 1, a = hash(i * 3) * TAU, r = 1 + hash(i * 5) * 2.6;
            pen.part(child(f, [Math.cos(a) * r, 0.2 + Math.sin(u * Math.PI) * 7 * (1 - u * 0.3), 2 + Math.sin(a) * r], t * 3 + i, i, 0), 'box', [0, 0, 0], [0.16, 0.16, 0.3], ['#ffffff', '#ffd23a', '#f3aaa2'][i % 3]);
          }
          person(pen, child(f, [0.6, 0, 13], 0, Math.PI, 0), M.merge(M.idle(t, 9), { hat: 'beret', hold: 'camera', aimR: [-0.25, 2.2, 1.1], aimL: t % 6 < 1.5 ? [2.0, 1.8, 0.8] : [0.3, 2.1, 1.1] }));
          if (!far(pen, spec.p, 60) && every(this, 'cheer', t, 9)) say(ctx, 'rr_sh_glass', spec.p, 0.6);
        }
      };
    });
    Rigs.register('sh_bells', function (spec, ctx) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (far(pen, spec.p, 330)) return;
          var peal = t % 24 < 9;
          for (var k = -1; k <= 1; k += 2) {
            var sw = Math.sin(t * 2.4 + (k > 0 ? 1.4 : 0)) * (peal ? 0.7 : 0.06), f = child(frame(spec.p, 0), [k * 2.3, 0, 0], sw, 0, 0);
            pen.part(f, 'box', [0, 0, 0], [2.4, 0.5, 0.5], '#5e3b22'); pen.part(f, 'cyl', [0, -1.5, 0], [2.0, 2.2, 2.0], BRASS, { m: 'metal' }); pen.part(f, 'cyl', [0, -2.7, 0], [2.6, 0.6, 2.6], BRASS, { m: 'metal' }); pen.part(f, 'sph', [0, -3.1, 0], [0.6, 0.6, 0.6], '#5a4a2a', { m: 'metal' });
          }
          if (peal && every(this, 'ring', t, 1.3)) say(ctx, 'rr_sh_bell', spec.p, 0.6);
        }
      };
    });
    /* Football on the convent's court: five of them and a ball that is
       always on its way to somebody; every so often it goes in. */
    Rigs.register('sh_football', function (spec, ctx) {
      var hx = spec.hx || 20, hz = spec.hz || 26, step = 1.5, n = 5;
      function spot(i, s) { return [(hash(i * 3 + s * 7.7) - 0.5) * hx * 1.5, (hash(i * 5 + s * 3.3) - 0.5) * hz * 1.5]; }
      function kid(i, t) { var T1 = 4.5 + i, s = Math.floor(t / T1 + i * 0.3), u = smooth((t / T1 + i * 0.3) % 1), a = spot(i, s), b = spot(i, s + 1); return [mix(a[0], b[0], u), mix(a[1], b[1], u), Math.atan2(b[0] - a[0], b[1] - a[1])]; }
      return {
        radius: 40, last: -1,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M || far(pen, spec.p, 200)) return;
          var s = Math.floor(t / step), u = (t % step) / step, goal = s % 9 === 8, from = kid(s % n, t), to = goal ? [Math.sin(s) * 3, (s % 2 ? 1 : -1) * (hz + 3)] : kid((s + 1) % n, t);
          var hop = goal ? 3.2 : 1.6 + hash(s) * 2.4, b = [mix(from[0], to[0], u), 0.6 + Math.sin(u * Math.PI) * hop, mix(from[1], to[1], u)];
          var f = frame(spec.p, 0), g = child(f, b, t * 9, t * 3, 0);
          pen.part(g, 'sph', [0, 0, 0], [1.1, 1.1, 1.1], '#fffaf0'); pen.part(g, 'box', [0, 0, 0], [1.02, 0.3, 0.3], '#1b1a20'); pen.part(g, 'box', [0, 0, 0], [0.3, 1.02, 0.3], '#1b1a20');
          for (var i = 0; i < n; i++) {
            var q = kid(i, t), kick = i === s % n && u < 0.3, o = goal && u > 0.6 ? M.cheer(t, i) : M.run(t * 9 + i * 2, 0.7);
            if (kick) o = M.merge(o, { rl: -1.3 * (1 - u / 0.3), lean: -0.1 });
            person(pen, child(f, [q[0], 0, q[1]], 0, kick ? Math.atan2(to[0] - q[0], to[1] - q[1]) : q[2], 0), M.merge(o, { scale: 0.8, hat: i % 2 ? 'cap' : 'headband', hatColour: i % 2 ? RED : COBALT }));
          }
          if (s !== this.last) { this.last = s; say(ctx, 'rr_sh_ball', point(f, b), 0.5); }
        }
      };
    });
    /* Kites over the square at the top, a child on the end of each. */
    Rigs.register('sh_kites', function (spec) {
      var pts = spec.pts || [], cols = [[RED, LEMON], [COBALT, '#fffaf0'], ['#2f9a62', '#ff9d2e'], ['#e8567a', LEMON]];
      return {
        radius: 90,
        draw: function (pen, t) {
          var M = global.Mannequin;
          pts.forEach(function (p, i) {
            if (pen.away(p) > 420) return;
            var a = t * 0.35 + i * 2, k = [p[0] + 14 + Math.sin(a) * 7, p[1] + 26 + Math.sin(a * 1.7) * 5 + i * 3, p[2] - 10 + Math.cos(a * 0.8) * 9], hand = [p[0], p[1] + 4.4, p[2]];
            var f = child(frame(k, Math.sin(a) * 0.5 + 1), [0, 0, 0], -0.5, 0, Math.sin(a * 2) * 0.35), c = cols[i % 4];
            pen.part(f, 'box', [0, 0, 0], [3.0, 3.0, 0.1], c[0], { rz: Math.PI / 4 }); pen.part(f, 'box', [0, 0, 0.08], [1.6, 1.6, 0.1], c[1], { rz: Math.PI / 4 });
            var last = point(f, [0, -2.1, 0]);
            for (var q = 1; q < 6; q++) { var w = [last[0] - 0.5 + Math.sin(t * 3 + q) * 0.5, last[1] - 1.1, last[2] + 0.4 + Math.cos(t * 2.4 + q) * 0.4]; pen.rod(last, w, 0.06, '#fffaf0', null, 'box'); pen.part(frame(w, q), 'box', [0, 0, 0], [0.8, 0.35, 0.1], c[q % 2]); last = w; }
            if (pen.away(p) > 160) return;
            pen.rod(hand, k, 0.035, '#fffaf0', null, 'box');
            if (M) person(pen, frame(p, Math.atan2(k[0] - p[0], k[2] - p[2])), M.merge(M.idle(t, i), hatFor(i + 1), { scale: 0.8, aimR: [-0.2, 2.6, 1.0], aimL: [0.3, 2.2, 0.9], nod: -0.4, lean: -0.1 }));
          });
        }
      };
    });

    // ------------------------------------------------------ the animals
    /* A cat in every window of the Cat Street: boxes, each a colour and a
       temper of its own.  They watch whoever comes by; one in ten could not
       care less. */
    Rigs.register('sh_cats', function (spec, ctx) {
      var pts = spec.pts || [], coats = [['#1b1a20', '#1b1a20'], ['#e8903a', '#fff1d6'], ['#fffaf0', '#fffaf0'], ['#8a93a0', '#fffaf0'], ['#7a5a3a', '#c8a070'], ['#1b1a20', '#fffaf0'], ['#f0d0a0', '#fffaf0']];
      return {
        radius: 140, blocks: true,
        draw: function (pen, t) {
          if (far(pen, spec.p, 210)) return;
          var who = players(ctx), rig = this;
          pts.forEach(function (q, i) {
            var d = pen.away(q);
            if (d > 110) return;
            var c = coats[Math.floor(hash(i * 3.1) * 7)], aloof = hash(i * 9.7) > 0.9, f = frame(q, q[3]), best = null, bd = 34;
            if (!aloof) who.forEach(function (pl) { var e = Math.hypot(pl.pos[0] - q[0], pl.pos[1] - q[1], pl.pos[2] - q[2]); if (e < bd) { bd = e; best = pl; } });
            var turn = Math.sin(t * 0.3 + i) * 0.7, nod = 0.1 + Math.sin(t * 0.5 + i * 2) * 0.1;
            if (best) {
              var l = Rigs.local(f, [best.pos[0] - q[0], best.pos[1] + 4 - q[1] - 1.2, best.pos[2] - q[2]]);
              turn = clamp(Math.atan2(l[0], l[2]), -1.3, 1.3); nod = clamp(-Math.atan2(l[1], Math.hypot(l[0], l[2])), -0.6, 0.7);
            }
            q.turn = q.turn === undefined ? turn : q.turn + (turn - q.turn) * 0.08; q.nod = q.nod === undefined ? nod : q.nod + (nod - q.nod) * 0.08;
            pen.part(f, 'box', [0, 0.55, 0.1], [0.75, 1.1, 0.7], c[0]); pen.part(f, 'box', [0, 0.5, 0.42], [0.5, 0.8, 0.12], c[1]);
            pen.part(f, 'box', [0.2, 0.12, 0.45], [0.22, 0.24, 0.3], c[1]); pen.part(f, 'box', [-0.2, 0.12, 0.45], [0.22, 0.24, 0.3], c[1]);
            var h = child(f, [0, 1.2, 0.2], q.nod, q.turn, 0);
            pen.part(h, 'box', [0, 0.26, 0.1], [0.72, 0.6, 0.62], c[0]); pen.part(h, 'box', [0, 0.14, 0.45], [0.36, 0.26, 0.14], c[1]); pen.part(h, 'box', [0, 0.22, 0.53], [0.1, 0.08, 0.06], '#e8848a');
            var blink = (t * 0.4 + hash(i) * 5) % 5 < 0.12 || (aloof && Math.sin(t * 0.2 + i) > 0);
            for (var s = -1; s <= 1; s += 2) {
              pen.part(h, 'box', [s * 0.25, 0.66, 0.05], [0.2, 0.26, 0.12], c[0]);
              if (!blink) { pen.part(h, 'box', [s * 0.18, 0.32, 0.42], [0.15, 0.15, 0.04], ['#ffd23a', '#7fe06a', '#8ad8ff'][i % 3], { m: 'neon' }); pen.part(h, 'box', [s * 0.18, 0.32, 0.45], [0.05, 0.14, 0.04], '#141a26'); }
            }
            var sw = Math.sin(t * (1.2 + hash(i)) + i) * 0.5, tl = child(f, [0.3, 0.1, 0.3], 0, 0, 0.1 + sw * 0.4);
            pen.part(tl, 'box', [0, -0.5, 0.25], [0.18, 1.1, 0.18], c[0]); pen.part(child(tl, [0, -1.0, 0.25], 0, 0, sw), 'box', [0, -0.3, 0], [0.16, 0.7, 0.16], c[1]);
            if (best && bd < 9 && every(rig, 'mew' + i, t, 14)) say(ctx, 'rr_sh_miaow', q, 0.6);
          });
        }
      };
    });
    /* The castle's peacocks: they strut, and whoever comes too close gets
       the full tail. */
    Rigs.register('sh_peacocks', function (spec, ctx) {
      var n = spec.n || 4, r = spec.r || 26, birds = [];
      for (var i = 0; i < n; i++) birds.push({ fan: 0, yaw: i * 2 });
      function way(i, t) { var a = t * 0.045 * (i % 2 ? 1 : -1) + i * TAU / n; return [Math.cos(a) * (r - i * 3.2), Math.sin(a * 2 + i) * 9]; }
      return {
        blocks: true, radius: 60,
        draw: function (pen, t) {
          if (far(pen, spec.p, 190)) return;
          for (var i = 0; i < n; i++) {
            var pause = (t * 0.07 + i * 0.37) % 1 > 0.72, tt = pause ? Math.floor(t * 0.07 + i * 0.37) / 0.07 + (0.72 - i * 0.37) / 0.07 : t;
            var a = way(i, t), a2 = way(i, t + 0.4), p = [spec.p[0] + a[0], spec.p[1], spec.p[2] + a[1]], b = birds[i], near = nearest(ctx, p);
            var show = near.d < 13 || (t * 0.05 + i * 0.4) % 1 > 0.8;
            b.fan += ((show ? 1 : 0) - b.fan) * 0.05; b.yaw += wrap((near.d < 13 && near.p ? Math.atan2(near.p.pos[0] - p[0], near.p.pos[2] - p[2]) : Math.atan2(a2[0] - a[0], a2[1] - a[1])) - b.yaw) * 0.05;
            var f = frame(p, b.yaw, 1.15), step = Math.sin(t * 6 + i);
            for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.35, 1.3, 0], s * step * 0.4, 0, 0), 'box', [0, -0.65, 0], [0.14, 1.3, 0.14], '#8a7a62');
            pen.part(f, 'box', [0, 1.9, 0], [1.1, 1.1, 2.0], '#1f5fd0'); pen.part(f, 'box', [0, 2.0, -0.7], [1.2, 0.9, 1.2], '#1f8f6a');
            var nk = child(f, [0, 2.2, 0.9], 0.2 + step * 0.06, 0, 0);
            pen.part(nk, 'box', [0, 0.9, 0], [0.5, 1.9, 0.5], '#1f52e0'); pen.part(nk, 'box', [0, 2.0, 0.12], [0.56, 0.56, 0.74], '#1f52e0'); pen.part(nk, 'box', [0, 1.94, 0.6], [0.2, 0.18, 0.4], '#d8c8a0');
            for (s = -1; s <= 1; s += 2) { pen.part(nk, 'box', [s * 0.3, 2.08, 0.2], [0.05, 0.16, 0.3], '#fffaf0'); pen.part(nk, 'box', [s * 0.32, 2.08, 0.24], [0.05, 0.1, 0.12], '#141a26'); }
            for (s = -1; s <= 1; s++) { pen.part(nk, 'box', [s * 0.14, 2.6, 0], [0.05, 0.6, 0.05], '#1f8f6a', { rz: -s * 0.3 }); pen.part(nk, 'box', [s * 0.24, 2.92, 0], [0.16, 0.16, 0.08], '#ffd23a'); }
            var m = 11;
            for (var k = 0; k < m; k++) {
              var u = (k - (m - 1) / 2) / ((m - 1) / 2), spread = u * 1.35 * b.fan, lift = mix(-1.72, 0.12, b.fan), g = child(child(f, [0, 2.0, -1.2], lift, 0, 0), [0, 0, 0], 0, 0, -spread + (1 - b.fan) * u * 0.1);
              var L = 4.3 - Math.abs(u) * 0.7, sh = b.fan > 0.9 ? Math.sin(t * 22 + k) * 0.02 : 0;
              pen.part(g, 'box', [sh, L / 2, 0], [0.5, L, 0.1], k % 2 ? '#2f9a62' : '#1f8f6a'); pen.part(g, 'box', [sh, L - 0.35, 0.08], [0.72, 0.72, 0.1], '#c8a83a'); pen.part(g, 'box', [sh, L - 0.35, 0.15], [0.42, 0.42, 0.1], '#1f5fd0'); pen.part(g, 'box', [sh, L - 0.35, 0.21], [0.18, 0.18, 0.08], '#141a26');
            }
            if (near.d < 12 && every(this, 'cry' + i, t, 16)) say(ctx, 'rr_sh_peacock', p, 0.6);
          }
        }
      };
    });
    /* Swallows: a dozen black crescents round and round a place, in boxes. */
    Rigs.register('sh_swallows', function (spec) {
      var n = spec.n || 12, r = spec.r || 26, h = spec.h || 8;
      return {
        blocks: true, radius: r + 20,
        draw: function (pen, t) {
          if (far(pen, spec.p, 300)) return;
          for (var i = 0; i < n; i++) {
            var v = 0.7 + hash(i) * 0.5, a = t * v * (i % 3 ? 1 : -1) + i * 2.1, rr = r * (0.45 + 0.55 * hash(i * 3));
            function at(w) { return [spec.p[0] + Math.cos(w) * rr * (1 + 0.25 * Math.sin(w * 3 + i)), spec.p[1] + Math.sin(w * 2.3 + i) * h * 0.5, spec.p[2] + Math.sin(w) * rr * (spec.flat || 0.8)]; }
            var p = at(a), q = at(a + (i % 3 ? 0.05 : -0.05)), yaw = Math.atan2(q[0] - p[0], q[2] - p[2]);
            var f = child(frame(p, yaw), [0, 0, 0], -Math.atan2(q[1] - p[1], Math.hypot(q[0] - p[0], q[2] - p[2])), 0, (i % 3 ? -1 : 1) * 0.5), flap = Math.sin(t * 16 + i * 3) * (Math.sin(t * 0.9 + i) > 0 ? 0.6 : 0.08);
            pen.part(f, 'box', [0, 0, 0], [0.34, 0.3, 1.2], '#17203a'); pen.part(f, 'box', [0, -0.1, 0.35], [0.3, 0.16, 0.5], '#fffaf0'); pen.part(f, 'box', [0, 0, 0.7], [0.26, 0.22, 0.3], '#a83a2a');
            for (var s = -1; s <= 1; s += 2) { pen.part(child(f, [s * 0.15, 0.06, 0.1], 0, s * -0.35, s * flap), 'box', [s * 0.75, 0, 0], [1.5, 0.06, 0.42], '#17203a'); pen.part(f, 'box', [s * 0.16, 0, -0.95], [0.08, 0.06, 0.9], '#17203a', { ry: s * -0.22 }); }
          }
        }
      };
    });
    Rigs.register('sh_pigeons', function (spec, ctx) {
      return global.Fauna ? global.Fauna.Flock(spec, ctx, { kind: 'pigeon', n: spec.n || 14, r: spec.r || 14, alt: 16 }) : null;
    });
    Rigs.register('sh_gulls', function (spec, ctx) {
      return global.Fauna ? global.Fauna.Flock(spec, ctx, { kind: 'gull', mode: 'soar', n: spec.n || 7, r: spec.r || 40 }) : null;
    });

    // ------------------------------------------------------------- odds
    /* The windmill: four sails of white cloth, and the clay pots along the
       ropes that moan as it turns. */
    Rigs.register('sh_mill', function (spec) {
      return {
        radius: 24,
        draw: function (pen, t) {
          if (far(pen, spec.p, 620)) return;
          var f = child(frame(spec.p, 0), [0, 0, 0], 0, 0, t * 0.55);
          pen.part(f, 'cyl', [0, 0, 0], [1.6, 1.2, 1.6], '#5e3b22', { rx: Math.PI / 2 });
          for (var k = 0; k < 8; k++) {
            var g = child(f, [0, 0, 0.3], 0, 0, k * Math.PI / 4);
            pen.part(g, 'box', [0, 5.8, 0], [0.34, 11.6, 0.34], '#8a5a36');
            if (k % 2 === 0) { pen.part(g, 'box', [1.5, 6.6, 0.1], [2.8, 8.4, 0.12], '#fffaf0', { ry: 0.25 }); pen.part(g, 'box', [1.5, 10.0, 0.16], [2.8, 0.6, 0.12], COBALT, { ry: 0.25 }); }
            var h2 = child(f, [Math.sin(k * Math.PI / 4 + 0.39) * 9.4, Math.cos(k * Math.PI / 4 + 0.39) * 9.4, 0.3], 0, 0, -k * Math.PI / 4);
            pen.part(h2, 'box', [0, 0, 0], [0.7, 0.8, 0.7], TERRA);
          }
          for (k = 0; k < 8; k++) pen.rod(point(f, [Math.sin(k * Math.PI / 4) * 11, Math.cos(k * Math.PI / 4) * 11, 0.3]), point(f, [Math.sin((k + 1) * Math.PI / 4) * 11, Math.cos((k + 1) * Math.PI / 4) * 11, 0.3]), 0.09, '#d8c79a', null, 'box');
        }
      };
    });
    Rigs.register('sh_steam', function (spec) {
      return { radius: 16, draw: function (pen, t) {
        if (far(pen, spec.p, 120)) return;
        for (var k = 0; k < 6; k++) { var u = (t * 0.35 + k / 6) % 1, s = 0.5 + u * 2.2; pen.part(frame([spec.p[0] + Math.sin(t + k * 2) * 0.5 * (1 + u), spec.p[1] + u * 5, spec.p[2] + Math.cos(t * 0.8 + k) * 0.5 * (1 + u)], k), 'box', [0, 0, 0], [s, s, s], '#ffffff', { a: 0.3 * (1 - u) }); }
      } };
    });
    Rigs.register('sh_kiln', function (spec) {
      return { radius: 10, draw: function (pen, t) {
        if (far(pen, spec.p, 90)) return;
        var f = frame(spec.p, 0), k = 0.7 + 0.3 * Math.sin(t * 9) * Math.sin(t * 5.3);
        pen.part(f, 'sph', [0, 0, 0], [3.4 * k + 1.6, 3.4 * k + 1.6, 4.4], '#ff8a2a', { a: 0.16, m: 'neon' });
        for (var i = 0; i < 5; i++) { var u = (t * 1.1 + i / 5) % 1; pen.part(f, 'box', [-0.3 - u * 1.2, u * 2.2, Math.sin(i * 4 + t) * 0.8], [0.12, 0.12, 0.12], '#ffd23a', { m: 'neon', a: 1 - u }); }
      } };
    });
    /* The scarecrow in the vines, dressed for the festival, who lifts his
       hat to whoever walks up; the crow on his arm does not. */
    Rigs.register('sh_scarecrow', function (spec, ctx) {
      return { radius: 12, blocks: true, draw: function (pen, t) {
        if (far(pen, spec.p, 150)) return;
        var f = frame(spec.p, Math.PI), near = nearest(ctx, spec.p).d < 14, sw = Math.sin(t * 1.1) * 0.05;
        this.hat = (this.hat || 0) + ((near ? 1 : 0) - (this.hat || 0)) * 0.07;
        pen.part(f, 'box', [0, 2.6, 0], [0.4, 5.2, 0.4], '#8a5a36'); var b = child(f, [0, 4.0, 0], 0, 0, sw);
        pen.part(b, 'box', [0, 0.6, 0], [2.2, 2.6, 1.2], '#d8322a'); pen.part(b, 'box', [0, 0.6, 0.62], [0.5, 2.6, 0.06], '#ffd23a'); pen.part(b, 'box', [0, 1.4, 0], [6.4, 0.5, 0.5], '#8a5a36');
        for (var s = -1; s <= 1; s += 2) { pen.part(b, 'box', [s * 2.2, 1.4, 0], [2.0, 0.9, 0.9], '#d8322a'); for (var k = 0; k < 4; k++) pen.part(b, 'box', [s * 3.3, 1.2 + k * 0.14, -0.3 + k * 0.2], [0.8, 0.08, 0.08], '#e8c86a', { rz: k * 0.2 - 0.3 }); }
        var h = child(b, [0, 2.2, 0], 0, Math.sin(t * 0.4) * 0.3, 0); pen.part(h, 'box', [0, 0.7, 0], [1.5, 1.4, 1.4], '#e8c86a');
        var hat = child(h, [0, 1.4 + this.hat * 1.4, 0], 0, 0, this.hat * 0.5); pen.part(hat, 'box', [0, 0.1, 0], [3.0, 0.2, 3.0], '#fff1d6'); pen.part(hat, 'box', [0, 0.6, 0], [1.6, 0.9, 1.6], '#fff1d6'); pen.part(hat, 'box', [0, 0.35, 0], [1.66, 0.3, 1.66], '#1f6fb8');
        var c = child(b, [2.6, 1.66, 0], 0, 0.6, 0), peck = Math.max(0, Math.sin(t * 2)) * 0.5;
        pen.part(c, 'box', [0, 0.5, 0], [0.6, 0.7, 1.3], '#17171c'); var ch = child(c, [0, 0.9, 0.6], peck, 0, 0); pen.part(ch, 'box', [0, 0.2, 0.1], [0.5, 0.5, 0.6], '#17171c'); pen.part(ch, 'box', [0, 0.14, 0.55], [0.16, 0.16, 0.5], '#3a3f48'); pen.part(c, 'box', [0, 0.45, -0.9], [0.4, 0.16, 0.9], '#17171c');
      } };
    });

    // ------------------------------------------- the festival, the hill folk
    /* The parade: round and round the quay all day.  Somebody with a baton,
       two drums, four pairs under paper arches full of lanterns, and the
       great paper sardine on its poles, swimming along behind. */
    Rigs.register('sh_parade', function (spec, ctx) {
      var H = spec.len || 50, RR = 4.2, LOOP = 4 * H + TAU * RR, cols = ['#d8322a', '#ffd23a', '#2fb36a', '#3f86d8', '#e8567a'];
      function at(d) {                                 // a long loop, down one side and back up the other
        d = ((d % LOOP) + LOOP) % LOOP;
        var p = spec.p;
        if (d < 2 * H) return [p[0] - RR, p[1], p[2] - H + d, 0];
        d -= 2 * H;
        if (d < Math.PI * RR) { var a = d / RR; return [p[0] - Math.cos(a) * RR, p[1], p[2] + H + Math.sin(a) * RR, a]; }
        d -= Math.PI * RR;
        if (d < 2 * H) return [p[0] + RR, p[1], p[2] + H - d, Math.PI];
        d -= 2 * H; a = d / RR;
        return [p[0] + Math.cos(a) * RR, p[1], p[2] - H - Math.sin(a) * RR, Math.PI + a];
      }
      function major(pen, h, o) { pen.part(h, 'cyl', [0, 0.6, 0.2], [0.14, 3.4, 0.14], '#fffaf0'); pen.part(h, 'sph', [0, 2.5, 0.2], [0.7, 0.7, 0.7], BRASS, { m: 'metal' }); }
      return {
        radius: H + 12,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M || far(pen, spec.p, H + 190)) return;
          var d0 = t * 3.3, step = t * 5.4, close = !far(pen, spec.p, H + 95);
          function body(d, side, o, k) {
            var q = at(d), f = child(frame(q, q[3]), [side, 0, 0], 0, 0, 0);
            return { f: f, b: person(pen, f, M.merge(M.walk(step + (k || 0), 0.42), o)) };
          }
          body(d0, 0, { hat: 'tophat', band: RED, hold: major, aimR: [-0.9, 1.9 + Math.abs(Math.sin(step / 2)) * 1.1, 1.0], lean: -0.08 });
          for (var s = -1; s <= 1; s += 2) {
            var hit = Math.max(0, Math.sin(step * 2 + s)), m = body(d0 - 4.5, s * 1.7, { hat: 'boater', band: COBALT, aimL: [0.5, 0.5 + hit * 0.8, 1.5], aimR: [-0.5, 0.5 + (1 - hit) * 0.8, 1.5] }, s);
            pen.part(m.f, 'cyl', [0, 2.1, 1.5], [2.0, 1.3, 2.0], '#fffaf0'); pen.part(m.f, 'cyl', [0, 2.1, 1.5], [2.1, 0.7, 2.1], s > 0 ? RED : COBALT);
          }
          for (var i = 0; i < 4; i++) {
            var d = d0 - 10 - i * 5.4, c = cols[i], q = at(d), mid = frame(q, q[3]), up = 4.9 + Math.sin(step + i) * 0.14, last = null;
            for (s = -1; s <= 1; s += 2) body(d, s * 2.0, { hat: s > 0 ? 'boater' : 'bandana', hatColour: c, band: c, kit: [{ k: 'scarf', c: c }], aimL: s > 0 ? [0.9, 2.7, 0.3] : [0.2, 1.0, 1.0], aimR: s > 0 ? [-0.2, 1.0, 1.0] : [-0.9, 2.7, 0.3] }, i * 2 + s);
            for (var k = 0; k <= 8; k++) {
              var a = k / 8 * Math.PI, p = point(mid, [Math.cos(a) * 2.9, up + Math.sin(a) * 2.9, 0]);
              if (last) { pen.rod(last, p, 0.24, k % 2 ? c : '#fffaf0', null, 'box'); }
              if (k > 0 && k < 8 && close) { var g = frame(p, q[3] + Math.sin(t * 2 + k) * 0.2); pen.part(g, 'box', [0, -0.75, 0], [0.66, 0.86, 0.66], cols[(k + i) % 5], { m: 'neon' }); }
              last = p;
            }
            pen.part(child(mid, [0, up + 3.5, 0], 0, 0, Math.sin(t * 2 + i) * 0.12), 'box', [0, 0, 0], [2.6, 0.9, 0.16], '#8fb4e8'); pen.part(child(mid, [0, up + 3.5, 0], 0, 0, Math.sin(t * 2 + i) * 0.12), 'box', [-1.6, 0, 0], [0.7, 1.3, 0.14], '#5f86c8', { rz: 0.2 });
          }
          // the great sardine, bending as the road bends, four carrying it
          var base = d0 - 34, seg = [[1.6, 2.2, 2.0], [2.6, 3.2, 3.2], [3.0, 3.7, 3.4], [2.9, 3.4, 3.4], [2.4, 2.8, 3.2], [1.7, 2.0, 3.0], [1.0, 1.2, 2.2]];
          for (k = 0; k < seg.length; k++) {
            var b = at(base - k * 2.9), sw = Math.sin(t * 2.6 - k * 0.7) * (0.25 + k * 0.1), lift2 = 7.6 + Math.sin(t * 1.8 - k * 0.6) * 0.5, h = child(frame(b, b[3]), [sw, lift2, 0], 0, Math.sin(t * 2.6 - k * 0.7) * 0.14, 0), z = seg[k];
            pen.part(h, 'box', [0, 0, 0], [z[0], z[1], z[2]], k ? '#9fc0f0' : '#c8dcf8'); pen.part(h, 'box', [0, z[1] * 0.34, 0], [z[0] + 0.06, z[1] * 0.34, z[2] + 0.04], '#2f5fc0'); pen.part(h, 'box', [0, -z[1] * 0.42, 0], [z[0] * 0.8, z[1] * 0.2, z[2]], '#fffaf0');
            if (k === 0) {
              var jaw = 0.3 + Math.max(0, Math.sin(t * 1.9)) * 0.5;
              pen.part(h, 'box', [0, 0.5, 1.5], [1.3, 1.0, 1.2], '#9fc0f0'); pen.part(h, 'box', [0, -0.6 - jaw * 0.4, 1.4], [1.2, 0.5, 1.2], '#c8dcf8', { rx: jaw * 0.6 }); pen.part(h, 'box', [0, -0.1, 1.2], [1.0, 0.6, 0.9], '#a8182a');
              for (s = -1; s <= 1; s += 2) { pen.part(h, 'box', [s * 0.84, 0.5, 0.5], [0.12, 1.0, 1.0], '#fffaf0'); pen.part(h, 'box', [s * 0.92, 0.5, 0.6], [0.1, 0.5, 0.5], '#141a26'); }
            } else if (k < 5) for (s = -1; s <= 1; s += 2) { pen.part(h, 'box', [s * (z[0] / 2 + 0.05), -0.1, 0.7], [0.08, 0.9, 0.5], '#ffd23a'); pen.part(h, 'box', [s * (z[0] / 2 + 0.05), -0.1, -0.8], [0.08, 0.9, 0.5], '#ff8c1f'); }
            if (k === 2) pen.part(h, 'box', [0, z[1] / 2 + 0.7, 0], [0.2, 1.6, 2.4], '#ffd23a', { rx: -0.3 });
            if (k === 6) { pen.part(h, 'box', [0, 1.1, -1.9], [0.24, 2.4, 1.3], '#2f5fc0', { rx: 0.7 }); pen.part(h, 'box', [0, -1.1, -1.9], [0.24, 2.4, 1.3], '#2f5fc0', { rx: -0.7 }); }
            if (k % 2 === 1 || k === 0) {
              var w = body(base - k * 2.9, sw * 0.5, { hat: 'boater', band: cols[k % 5], aimL: [0.35, 2.6, 0.6], aimR: [-0.35, 2.3, 0.7] }, k);
              pen.rod(point(w.f, [0, 2.6, 0.9]), point(h, [0, -z[1] / 2, 0]), 0.16, '#a8845c');
            }
          }
          if (close && every(this, 'tune', t, 1.84)) say(ctx, 'rr_sh_march', at(d0 - 4), 0.5);
        }
      };
    });

    /* A goat or a sheep, in boxes: o.coat, o.horns, o.wool, o.graze 0..1,
       o.walk the legs' phase (null standing). */
    function hoofed(pen, f, o) {
      var c = o.coat, w = o.wool ? 1 : 0, leg = w ? 1.0 : 1.5, high = leg + 0.75 + w * 0.15;
      for (var sz = -1; sz <= 1; sz += 2) for (var sx = -1; sx <= 1; sx += 2) {
        var sw = o.walk === null ? 0 : Math.sin(o.walk + (sx * sz > 0 ? 0 : Math.PI)) * 0.5;
        pen.part(child(f, [sx * 0.42, leg, sz * 0.8], sw, 0, 0), 'box', [0, -leg / 2, 0], [0.28, leg, 0.3], o.legs || '#3a3230');
      }
      pen.part(f, 'box', [0, high, 0], [1.2 + w * 0.7, 1.2 + w * 0.5, 2.4 + w * 0.4], c);
      if (w) { pen.part(f, 'box', [0, high + 0.2, 0.1], [2.05, 1.1, 2.3], '#fffdf4'); pen.part(f, 'box', [0, high + 0.95, -0.1], [1.4, 0.3, 2.0], '#fffdf4'); }
      else if (o.patch) pen.part(f, 'box', [0, high + 0.1, 0.4], [1.24, 1.06, 0.9], o.patch);
      pen.part(f, 'box', [0, high + 0.5, -1.35 - w * 0.2], [0.24, 0.5, 0.24], c, { rx: 0.5 });
      var n = child(f, [0, high + 0.35, 1.15 + w * 0.2], mix(-0.35, 1.15, o.graze), o.look || 0, 0), h = child(n, [0, 0.2, 0.9], mix(0.35, 0.1, o.graze), 0, 0);
      pen.part(n, 'box', [0, 0.1, 0.35], [0.55, 0.6, 1.1], w ? '#fffdf4' : c);
      pen.part(h, 'box', [0, 0.25, 0.25], [0.66, 0.66, 1.0], o.face || c); pen.part(h, 'box', [0, 0.1, 0.8], [0.46, 0.4, 0.3], o.muzzle || '#e8d0c0');
      for (sx = -1; sx <= 1; sx += 2) {
        pen.part(h, 'box', [sx * 0.34, 0.38, 0.4], [0.05, 0.16, 0.16], '#141a26'); pen.part(h, 'box', [sx * 0.5, 0.4, -0.1], [0.44, 0.16, 0.26], o.face || c, { rz: sx * -0.4 });
        if (o.horns) { pen.part(h, 'box', [sx * 0.2, 0.85, 0.0], [0.16, 0.7, 0.2], '#d8c8a0', { rx: -0.4 }); pen.part(h, 'box', [sx * 0.24, 1.15, -0.34], [0.14, 0.2, 0.5], '#d8c8a0', { rx: 0.3 }); }
      }
      if (o.beard) pen.part(h, 'box', [0, -0.28, 0.55], [0.2, 0.5, 0.2], '#fffaf0');
      if (o.bell) { pen.part(n, 'box', [0, -0.3, 0.55], [0.62, 0.14, 0.2], '#8a1f2e'); pen.part(n, 'box', [0, -0.58, 0.55], [0.3, 0.36, 0.3], BRASS, { m: 'metal' }); }
      if (o.vest) { pen.part(f, 'box', [0, high + 0.05, 0.05], [2.16, 1.66, 1.1], '#ff8c1f'); pen.part(f, 'box', [0, high + 0.05, 0.05], [2.2, 1.7, 0.3], '#f4f8c8', { m: 'neon' }); }
    }
    /* Goats on the terraces of the castle's hill, each along its own ledge. */
    Rigs.register('sh_goats', function (spec, ctx) {
      var pts = spec.pts || [], coats = [['#fffaf0', '#8a5a36'], ['#8a5a36', null], ['#2a2628', '#fffaf0'], ['#c8a070', '#fffaf0'], ['#fffaf0', null]];
      return {
        blocks: true, radius: 120,
        draw: function (pen, t) {
          pts.forEach(function (p, i) {
            if (far(pen, p, 170)) return;
            var span = p[3], T1 = span / 2.2, cyc = 2 * (T1 + 7), u = (t + i * 11.3) % cyc, back = u >= T1 + 7;
            if (back) u -= T1 + 7;
            var on = u < T1, k = clamp(u / T1, 0, 1), z = p[2] + (back ? 1 - k : k) * span, still = u - T1, c = coats[i % 5];
            var turn = on ? 0 : smooth(clamp((still - 5.4) / 1.6, 0, 1)) * Math.PI, hop = on && Math.sin(u * 0.7 + i) > 0.96 ? 0.5 : 0;
            hoofed(pen, frame([p[0], p[1] + hop, z], (back ? Math.PI : 0) + turn, 0.95 + (i % 3) * 0.12), {
              coat: c[0], patch: c[1], horns: i % 4 !== 3, beard: i % 2 === 0, bell: i % 3 === 0, graze: on ? 0 : Math.min(1, still, Math.max(0, 5 - still)), walk: on ? t * 7 + i : null, look: Math.sin(t * 0.4 + i) * 0.4
            });
            if (!on && nearest(ctx, p).d < 24 && every(pts, 'b' + i, t, 9 + i)) say(ctx, 'rr_sh_bleat', p, 0.5);
          });
        }
      };
    });
    /* The city's lawnmowers, in their orange vests. */
    Rigs.register('sh_sheep', function (spec, ctx) {
      var n = spec.n || 6, hx = spec.hx, hz = spec.hz, rig0 = {};
      function spot(i, s) { return [(hash(i * 3.3 + s * 7.1) - 0.5) * 2 * hx, (hash(i * 5.7 + s * 2.3) - 0.5) * 2 * hz]; }
      return {
        blocks: true, radius: 40,
        draw: function (pen, t) {
          if (far(pen, spec.p, 190)) return;
          for (var i = 0; i < n; i++) {
            var T1 = 15 + i * 1.7, s = Math.floor(t / T1 + i * 0.31), u = (t / T1 + i * 0.31) % 1, a = spot(i, s), b = spot(i, s + 1), dist = Math.hypot(b[0] - a[0], b[1] - a[1]);
            var go = clamp(dist / 2.4 / T1, 0.1, 0.6), k = smooth(clamp(u / go, 0, 1)), on = u < go, yaw = Math.atan2(b[0] - a[0], b[1] - a[1]), prev = spot(i, s - 1), y0 = Math.atan2(a[0] - prev[0], a[1] - prev[1]);
            var f = frame([spec.p[0] + mix(a[0], b[0], k), spec.p[1], spec.p[2] + mix(a[1], b[1], k)], y0 + wrap(yaw - y0) * smooth(clamp(u / 0.06, 0, 1)));
            hoofed(pen, f, { wool: true, vest: true, coat: '#f4eee0', face: i === 2 ? '#fffdf4' : '#2a2628', muzzle: i === 2 ? '#f3c8c0' : '#4a4244', legs: '#2a2628', graze: on ? 0.15 : 0.85 + Math.sin(t * 5 + i) * 0.1, walk: on ? t * 7 + i : null, look: on ? 0 : Math.sin(t * 0.5 + i) * 0.3 });
          }
          if (nearest(ctx, spec.p).d < 30 && every(rig0, 'baa', t, 8)) say(ctx, 'rr_sh_bleat', spec.p, 0.5);
        }
      };
    });
    /* The nuns' bees: a few boxes of gold round each hive. */
    Rigs.register('sh_bees', function (spec) {
      var pts = spec.pts || [];
      return {
        blocks: true, radius: 90,
        draw: function (pen, t) {
          pts.forEach(function (p, i) {
            if (far(pen, p, 70)) return;
            for (var k = 0; k < 6; k++) {
              var a = t * (1.3 + hash(k + i) * 1.4) * (k % 2 ? 1 : -1) + k * 1.9, r = 0.8 + 1.6 * Math.abs(Math.sin(t * 0.7 + k * 2)), q = [p[0] + Math.cos(a) * r, p[1] + Math.sin(t * 2.2 + k * 1.7) * 0.9, p[2] + 0.6 + Math.sin(a) * r];
              var f = frame(q, -a + (k % 2 ? Math.PI : 0));
              pen.part(f, 'box', [0, 0, 0], [0.16, 0.16, 0.3], '#ffc52e'); pen.part(f, 'box', [0, 0, -0.02], [0.17, 0.17, 0.08], '#1b1a20'); pen.part(f, 'box', [0, 0.14, 0], [0.5 + 0.1 * Math.sin(t * 40 + k), 0.02, 0.14], '#ffffff', { a: 0.6 });
            }
          });
        }
      };
    });
    /* What moves in the little city: a ferry the size of a loaf, smoke from
       the chimneys, a mill; and its mayor, waving from the palace. */
    Rigs.register('sh_little', function (spec) {
      var k = spec.k, up = spec.up;
      function at(x, y, z) { return [spec.p[0] + x * k, spec.p[1] + 0.5 + y * up, spec.p[2] + z * k]; }
      return {
        radius: 34,
        draw: function (pen, t) {
          if (far(pen, spec.p, 150)) return;
          var z = Math.sin(t * 0.13) * 180, f = frame(at(-394, 2, z), Math.cos(t * 0.13) > 0 ? 0 : Math.PI);
          pen.part(f, 'box', [0, 0.12, 0], [0.6, 0.3, 1.6], '#f07a1e'); pen.part(f, 'box', [0, 0.36, 0], [0.5, 0.24, 1.2], '#fffaf0'); pen.part(f, 'box', [0, 0.56, 0.2], [0.24, 0.3, 0.24], '#f07a1e');
          var m = child(frame(at(-346, 46, -218), 0), [0, 0, 0], 0, 0, t * 0.9);
          for (var q = 0; q < 4; q++) pen.part(child(m, [0, 0, 0], 0, 0, q * Math.PI / 2), 'box', [0, 0.6, 0.1], [0.22, 1.1, 0.05], '#fffaf0');
          [[-244, 40, -60], [-204, 40, 70], [20, 46, -84], [-30, 34, 50], [140, 36, 30], [172, 50, -36]].forEach(function (c, i) {
            for (q = 0; q < 3; q++) { var u = (t * 0.3 + q / 3 + i * 0.21) % 1, s = 0.16 + u * 0.4, p = at(c[0], c[1], c[2]); pen.part(frame([p[0] + u * 0.5, p[1] + u * 1.1, p[2]], i), 'box', [0, 0, 0], [s, s, s], '#ffffff', { a: 0.5 * (1 - u) }); }
          });
          var M = global.Mannequin;
          if (M && !far(pen, spec.p, 80)) person(pen, frame(at(360, 60, 0), -Math.PI / 2, 0.24), M.merge(M.idle(t, 1), M.wave(t, 1), { hat: 'tophat', band: RED, kit: ['tie'] }));
          var w = child(frame(at(334, 86, 0), t * 0.6), [0, 0, 0], 0, 0, 0);
          pen.part(w, 'box', [0, 0.1, 0], [0.9, 0.3, 0.9], '#ffd25a', { m: 'metal' });
        }
      };
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    Intro.register('rr_sevenhills', {
      name: 'Seven Hills',
      tagline: 'Water down, cart up -- and never mind the stairs.',
      accent: '#1f52b0',
      cues: [[0.3, 'rr_sh_chime', 0.7], [1.6, 'rr_sh_fill', 0.7], [3.4, 'rr_sh_full', 0.7]],
      shakes: [],
      tagY: 620, tagAt: 2.2,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var K = Intro.kit, sky = ctx.createLinearGradient(0, 0, 0, 900), i;
        sky.addColorStop(0, '#4a95ea'); sky.addColorStop(0.7, '#ffe9c8');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, K.VW, K.VH);
        var cols = ['#e8b04a', '#f3aaa2', '#9cc8e8', '#fff1d6', '#b8d8a8', '#f0c88a', '#d8e4f0'];
        for (i = 0; i < 7; i++) {
          var h = (200 + i * 62) * K.outCubic(K.seg(t, 0.2 + i * 0.16, 1.2 + i * 0.16));
          ctx.fillStyle = cols[i]; ctx.fillRect(60 + i * 212, 800 - h, 196, h);
          ctx.fillStyle = '#c4582e'; ctx.fillRect(50 + i * 212, 786 - h, 216, 18);
        }
        ctx.fillStyle = '#3f9fe0'; ctx.fillRect(0, 800, K.VW, 100);
      },
      title: function (ctx, t, d, run) {
        var K = Intro.kit, name = (run.info.name || 'Seven Hills').toUpperCase(), k = K.seg(t, 1.6, 2.2);
        if (k <= 0) return;
        ctx.save();
        ctx.globalAlpha = k; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.font = 'bold ' + K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 110, 1200, 0.06) + 'px ' + K.HEAVY;
        ctx.lineWidth = 16; ctx.strokeStyle = '#17336e'; ctx.strokeText(name, 800, 480);
        ctx.fillStyle = '#ffffff'; ctx.fillText(name, 800, 480);
        ctx.restore();
      }
    });
  }

  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('rr_sevenhills', {
      sky: { top: '#4a95ea', horizon: '#ffe9c8', sun: [-0.5, 0.78, 0.38], clouds: 0.3, tint: '#fff4dc' },
      camera: [[-46, 16, 30], [6, 12, -4], 50],
      build: function (parts, k) {
        var cols = ['#e8b04a', '#f3aaa2', '#9cc8e8', '#fff1d6', '#b8d8a8'];
        k.box([0, -0.5, 0], [300, 1, 300], '#3f9fe0');
        for (var i = 0; i < 5; i++) {
          k.box([-20 + i * 14, 2 + i * 3, 0], [14, 6 + i * 6, 60], i % 2 ? '#e8dcc0' : '#f2e6c8');
          for (var s = -1; s <= 1; s += 2) {
            k.box([-18 + i * 14, 9.5 + i * 6, s * 13], [9, 9, 10], cols[i]);
            k.box([-18 + i * 14, 14.6 + i * 6, s * 13], [10, 1.2, 11], '#c4582e');
          }
        }
      }
    });
  }
})(window);
