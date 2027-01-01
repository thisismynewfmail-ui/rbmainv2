/* Colonel Kernel Popcorn Works -- Last Light's popcorn town: its patterns, its
   sounds, its moving scenery, what its infected wear, its arrival scene and its
   world-page picture (app/game/maps/lastlight/popcorn.py builds the place and
   names the rigs). */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  // ============================================================== patterns
  /* Printed all the way round a part (``dw``) or on its front.  A cell of the
     atlas is 128 pixels square whatever shape it is printed on, so anything
     with words on it is laid out at the board's own shape first and squeezed
     (``board``). */
  var T = global.Textures;
  if (T && T.registerPainter) {
    var S = 128;
    var RAINBOW = ['#e8322e', '#f58a1f', '#ffd21f', '#2fae4a', '#2a7ad8', '#8a4ac8'];

    var seeded = function (seed) {
      var s = seed % 2147483647;
      if (s <= 0) s += 2147483646;
      return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
    };
    /* Draw at (x, y) and again across every edge it hangs over, so a cell meets
       the next one without a seam. */
    var wrapped = function (c, x, y, r, fn) {
      for (var i = -1; i <= 1; i++) {
        for (var j = -1; j <= 1; j++) {
          var px = x + i * S, py = y + j * S;
          if (px + r < 0 || px - r > S || py + r < 0 || py - r > S) continue;
          c.save(); c.translate(px, py); fn(c); c.restore();
        }
      }
    };
    var ball = function (c, x, y, r, col) {
      c.fillStyle = col;
      c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill();
    };

    /* One popped piece: lobes round a middle, each with a warm underside and a
       bright top, and now and then the hull it burst out of. */
    var piece = function (r, tones, rnd) {
      var turn = rnd() * TAU, lobes = [], n = 4 + Math.floor(rnd() * 2);
      for (var i = 0; i < n; i++) {
        var a = turn + i / n * TAU + (rnd() - 0.5) * 0.5;
        lobes.push([Math.cos(a) * r * 0.52, Math.sin(a) * r * 0.52, r * (0.46 + rnd() * 0.14)]);
      }
      var hull = rnd() < 0.42, ha = rnd() * TAU;
      return function (c) {
        var k;
        for (k = 0; k < lobes.length; k++) ball(c, lobes[k][0] + 1.6, lobes[k][1] + 2.4, lobes[k][2] + 0.6, tones.under);
        for (k = 0; k < lobes.length; k++) ball(c, lobes[k][0], lobes[k][1], lobes[k][2], tones.body);
        ball(c, 0, 0, r * 0.5, tones.body);
        for (k = 0; k < lobes.length; k++) ball(c, lobes[k][0] - r * 0.1, lobes[k][1] - r * 0.13, lobes[k][2] * 0.62, tones.top);
        if (hull) {
          c.fillStyle = tones.hull;
          c.beginPath(); c.ellipse(Math.cos(ha) * r * 0.2, Math.sin(ha) * r * 0.2, r * 0.24, r * 0.13, ha, 0, TAU); c.fill();
        }
      };
    };
    /* A bed of it.  The pieces along the edges are the same ones in every
       variant, so any cell can lie against any other. */
    var bed = function (name, seed, tones) {
      T.registerPainter(name, function (c) {
        c.fillStyle = tones.gap; c.fillRect(0, 0, S, S);
        var edge = seeded(4177), mid = seeded(seed), N = 5, d = S / N;
        for (var pass = 0; pass < 2; pass++) {
          var e = pass ? edge : seeded(911), m = pass ? mid : seeded(seed + 77);
          for (var j = 0; j < N; j++) {
            for (var i = 0; i < N; i++) {
              var rnd = (i === 0 || j === 0) ? e : m;
              var x = (i + (pass ? 0 : 0.5) + (rnd() - 0.5) * 0.4) * d, y = (j + (pass ? 0 : 0.5) + (rnd() - 0.5) * 0.4) * d;
              var r = d * (0.5 + rnd() * 0.12);
              wrapped(c, x, y, r * 1.4, piece(r, tones, rnd));
            }
          }
        }
      });
    };
    var POPPED = { gap: '#dfa040', under: '#f0bc62', body: '#ffe4a2', top: '#fff2d2', hull: '#c4761c' };
    var CARAMELLED = { gap: '#8a4a16', under: '#a45c1c', body: '#dc9440', top: '#f2bd6c', hull: '#7a3e10' };
    for (var v = 0; v < 4; v++) bed('popcorn_drift' + v, 1301 + v * 613, POPPED);
    for (v = 0; v < 2; v++) bed('popcorn_caracorn' + v, 2207 + v * 419, CARAMELLED);

    /* A raw kernel: a tooth of corn, its pale tip in, a shine on its crown. */
    var kernel = function (r, a, col, dark) {
      return function (c) {
        c.rotate(a);
        c.fillStyle = dark;
        c.beginPath(); c.moveTo(0, r * 1.05); c.quadraticCurveTo(r * 1.05, r * 0.2, r * 0.72, -r * 0.62);
        c.quadraticCurveTo(0, -r * 1.15, -r * 0.72, -r * 0.62); c.quadraticCurveTo(-r * 1.05, r * 0.2, 0, r * 1.05); c.fill();
        c.save(); c.scale(0.84, 0.84); c.translate(-r * 0.06, -r * 0.1);
        c.fillStyle = col;
        c.beginPath(); c.moveTo(0, r * 1.05); c.quadraticCurveTo(r * 1.05, r * 0.2, r * 0.72, -r * 0.62);
        c.quadraticCurveTo(0, -r * 1.15, -r * 0.72, -r * 0.62); c.quadraticCurveTo(-r * 1.05, r * 0.2, 0, r * 1.05); c.fill();
        c.restore();
        c.fillStyle = 'rgba(255,250,225,0.85)';
        c.beginPath(); c.ellipse(0, r * 0.62, r * 0.24, r * 0.3, 0, 0, TAU); c.fill();
        c.fillStyle = 'rgba(255,255,255,0.55)';
        c.beginPath(); c.ellipse(-r * 0.26, -r * 0.5, r * 0.2, r * 0.12, -0.5, 0, TAU); c.fill();
      };
    };
    var grain = function (name, seed, ground, colours) {
      T.registerPainter(name, function (c) {
        c.fillStyle = ground; c.fillRect(0, 0, S, S);
        var edge = seeded(733), mid = seeded(seed), N = 7, d = S / N;
        for (var j = 0; j < N; j++) {
          for (var i = 0; i < N; i++) {
            var rnd = (i === 0 || j === 0) ? edge : mid;
            var col = colours[Math.floor(rnd() * colours.length)];
            var x = (i + (rnd() - 0.5) * 0.5) * d, y = (j + (rnd() - 0.5) * 0.5) * d;
            wrapped(c, x, y, d, kernel(d * (0.56 + rnd() * 0.08), rnd() * TAU, col[0], col[1]));
          }
        }
      });
    };
    var CORN = [['#ffc93a', '#c07a14'], ['#f5b02a', '#b87010'], ['#ffd862', '#c8861a'], ['#f0a01e', '#a86410']];
    var MIXED = [['#f04a40', '#8a1a18'], ['#ff9a34', '#a85210'], ['#ffd83a', '#b88a10'], ['#40c05a', '#1a6a2a'],
                 ['#3a90ea', '#16508a'], ['#a062dc', '#52267a']];
    grain('popcorn_kernels0', 3109, '#a8660e', CORN);
    grain('popcorn_kernels1', 5501, '#a8660e', CORN);
    grain('popcorn_rainbow0', 3307, '#4a3040', MIXED);
    grain('popcorn_rainbow1', 6113, '#4a3040', MIXED);
    // the same grains with no colour of their own: whatever they are printed on
    T.registerPainter('popcorn_grain', function (c) {
      c.clearRect(0, 0, S, S);
      var rnd = seeded(8111), N = 6, d = S / N;
      for (var j = 0; j < N; j++) {
        for (var i = 0; i < N; i++) {
          wrapped(c, (i + 0.5 + (rnd() - 0.5) * 0.4) * d, (j + 0.5 + (rnd() - 0.5) * 0.4) * d, d,
                  kernel(d * 0.52, rnd() * TAU, 'rgba(255,255,255,0.16)', 'rgba(0,0,0,0.26)'));
        }
      }
    });
    T.registerPainter('popcorn_salt', function (c) {
      c.fillStyle = '#f3f6fb'; c.fillRect(0, 0, S, S);
      var rnd = seeded(977);
      for (var i = 0; i < 90; i++) {
        var s = 4 + rnd() * 9, a = rnd() * TAU, col = ['#ffffff', '#dfe8f4', '#ffe4ec', '#e6f2ff', '#ffffff'][i % 5];
        wrapped(c, rnd() * S, rnd() * S, s, (function (q, ang, fill) {
          return function (g) {
            g.rotate(ang);
            g.fillStyle = 'rgba(120,140,180,0.22)'; g.fillRect(-q / 2 + 1, -q / 2 + 1.4, q, q);
            g.fillStyle = fill; g.fillRect(-q / 2, -q / 2, q, q);
            g.fillStyle = 'rgba(255,255,255,0.9)'; g.fillRect(-q / 2, -q / 2, q, q * 0.3);
          };
        })(s, a, col));
      }
    });
    // a giant cob: rows of fat square grains, each with its own light and dark
    T.registerPainter('popcorn_cob', function (c) {
      c.fillStyle = '#b87812'; c.fillRect(0, 0, S, S);
      var rnd = seeded(431), N = 4, d = S / N;
      for (var j = 0; j < N; j++) {
        for (var i = 0; i < N; i++) {
          var x = i * d, y = j * d + (i % 2 ? d * 0.5 : 0);
          for (var w = 0; w < 2; w++) {
            var yy = y - (w ? S : 0);
            if (yy > S) continue;
            c.fillStyle = ['#ffcf3e', '#ffd95e', '#f8c02e', '#ffe07a'][Math.floor(rnd() * 4)];
            K_round(c, x + 1.5, yy + 1.5, d - 3, d - 3, 9); c.fill();
            c.fillStyle = 'rgba(255,255,255,0.5)';
            K_round(c, x + 6, yy + 5, d - 14, 7, 3.5); c.fill();
            c.fillStyle = 'rgba(160,96,10,0.35)';
            K_round(c, x + 5, yy + d - 9, d - 10, 5, 2.5); c.fill();
          }
        }
      }
    });
    // the company's stripes, with the label round the middle
    T.registerPainter('popcorn_stripes', function (c) {
      for (var i = 0; i < 8; i++) { c.fillStyle = i % 2 ? '#fff3d6' : '#dc342c'; c.fillRect(i * 16, 0, 16, S); }
      c.fillStyle = 'rgba(120,20,10,0.14)'; c.fillRect(0, 112, S, 16);
      c.fillStyle = '#ffd84a'; K_round(c, 14, 44, 100, 42, 12); c.fill();
      c.lineWidth = 4; c.strokeStyle = '#a82420'; c.stroke();
      c.fillStyle = '#a82420'; c.font = '900 23px Verdana, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('POP!', 64, 66);
    });

    /* Lay a board out at ``w`` by ``h`` pixels of its own shape and squeeze it
       into the cell. */
    var board = function (name, w, h, fn) {
      T.registerPainter(name, function (c) {
        c.save(); c.scale(S / w, S / h); fn(c, w, h); c.restore();
      });
    };
    var write = function (c, text, x, y, size, col, font, align) {
      c.font = (font || '900 #px Verdana, sans-serif').replace('#', size);
      c.textAlign = align || 'center'; c.textBaseline = 'middle';
      c.fillStyle = col; c.fillText(text, x, y);
    };
    var SERIF = '900 #px Georgia, serif';

    /* The Colonel, wherever the company prints him: a golden kernel in a
       plumed shako, a moustache like a pair of wings, a glass in one eye. */
    var colonel = function (c, x, y, s) {
      c.save(); c.translate(x, y); c.scale(s, s);
      // the coat and its gold
      c.fillStyle = '#c42a24'; c.beginPath(); c.moveTo(-34, 66); c.quadraticCurveTo(-32, 28, 0, 26); c.quadraticCurveTo(32, 28, 34, 66); c.fill();
      c.fillStyle = '#f0b02c'; c.fillRect(-36, 34, 15, 7); c.fillRect(21, 34, 15, 7); c.fillRect(-3, 40, 6, 6); c.fillRect(-3, 52, 6, 6);
      // the head: a tooth of corn, the pale tip down
      c.fillStyle = '#e09a20'; c.beginPath(); c.moveTo(0, 42); c.quadraticCurveTo(36, 8, 24, -24); c.quadraticCurveTo(0, -36, -24, -24);
      c.quadraticCurveTo(-36, 8, 0, 42); c.fill();
      c.fillStyle = '#ffcf45'; c.beginPath(); c.moveTo(0, 36); c.quadraticCurveTo(29, 6, 20, -22); c.quadraticCurveTo(0, -31, -20, -22);
      c.quadraticCurveTo(-29, 6, 0, 36); c.fill();
      // brows, the eyes and the glass
      c.fillStyle = '#fffdf2'; c.fillRect(-19, -13, 14, 5); c.fillRect(5, -13, 14, 5);
      ball(c, -11, -2, 3.4, '#2a2230'); ball(c, 11, -2, 3.4, '#2a2230');
      c.strokeStyle = '#8a5a10'; c.lineWidth = 2.6; c.beginPath(); c.arc(11, -2, 8.4, 0, TAU); c.stroke();
      // the moustache
      c.fillStyle = '#fffdf2'; c.strokeStyle = '#e2cfa0'; c.lineWidth = 1.6;
      for (var side = -1; side <= 1; side += 2) {
        c.beginPath(); c.moveTo(0, 8); c.quadraticCurveTo(side * 18, 6, side * 34, 14); c.quadraticCurveTo(side * 42, 14, side * 44, 4);
        c.quadraticCurveTo(side * 47, 20, side * 34, 23); c.quadraticCurveTo(side * 14, 26, 0, 16); c.fill(); c.stroke();
      }
      // the shako, its plate and its plume
      c.fillStyle = '#2a2a5a'; c.beginPath(); c.moveTo(-25, -22); c.lineTo(-20, -54); c.lineTo(20, -54); c.lineTo(25, -22); c.closePath(); c.fill();
      c.fillStyle = '#f0b02c'; c.fillRect(-27, -26, 54, 6); c.fillRect(-21, -57, 42, 5);
      ball(c, 0, -40, 7, '#ffe27a');
      c.fillStyle = '#fffdf2'; for (var p = 0; p < 4; p++) ball(c, -3 + p * 3, -62 - p * 5, 6.5 - p * 0.6, p % 2 ? '#fff3cc' : '#fffdf2');
      c.restore();
    };
    T.registerPainter('popcorn_carton', function (c) {
      c.fillStyle = '#d8a868'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#c89454'; for (var i = 0; i < 16; i++) c.fillRect(0, i * 8, S, 1.4);
      c.fillStyle = 'rgba(240,226,190,0.75)'; c.fillRect(56, 0, 16, S);
      c.fillStyle = '#dc342c'; K_round(c, 14, 20, 100, 88, 12); c.fill();
      c.fillStyle = '#fff3d6'; K_round(c, 19, 25, 90, 78, 9); c.fill();
      colonel(c, 64, 68, 0.62);
      write(c, 'COL. KERNEL', 64, 116, 12, '#6a3a12');
    });
    T.registerPainter('popcorn_colonel', function (c) {
      var g = c.createRadialGradient(64, 60, 8, 64, 60, 90);
      g.addColorStop(0, '#fff6c8'); g.addColorStop(1, '#f2a81e');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      c.save(); c.translate(64, 64); c.fillStyle = 'rgba(220,52,44,0.30)';
      for (var i = 0; i < 12; i++) { c.rotate(TAU / 12); c.beginPath(); c.moveTo(0, 0); c.lineTo(-11, -96); c.lineTo(11, -96); c.fill(); }
      c.restore();
      colonel(c, 64, 74, 0.92);
    });
    // the galleries' murals: what the company likes its people to think about
    board('popcorn_mural0', 256, 128, function (c, w, h) {
      c.fillStyle = '#7ad0f2'; c.fillRect(0, 0, w, h);
      c.fillStyle = '#ffe27a'; ball(c, 210, 28, 18, '#ffe27a');
      c.fillStyle = '#7cb648'; c.fillRect(0, 92, w, 36);
      c.fillStyle = '#c8602a'; c.beginPath(); c.ellipse(74, 88, 36, 26, 0, 0, TAU); c.fill();
      c.fillStyle = '#eb9a54'; c.beginPath(); c.ellipse(74, 68, 36, 10, 0, 0, TAU); c.fill();
      c.fillStyle = '#ff7a2a'; for (var i = 0; i < 6; i++) { c.beginPath(); c.moveTo(46 + i * 10, 122); c.lineTo(52 + i * 10, 104 - (i % 2) * 6); c.lineTo(58 + i * 10, 122); c.fill(); }
      var rnd = seeded(12);
      for (i = 0; i < 7; i++) { c.save(); c.translate(52 + i * 9, 50 - Math.abs(3 - i) * -5 - rnd() * 26); piece(9, POPPED, rnd)(c); c.restore(); }
      write(c, '1911', 178, 48, 40, '#a82420', SERIF); write(c, 'THE FIRST POP', 178, 80, 17, '#2a2230');
    });
    board('popcorn_mural1', 256, 128, function (c, w, h) {
      c.fillStyle = '#fff0cc'; c.fillRect(0, 0, w, h);
      for (var i = 0; i < 6; i++) {
        c.strokeStyle = RAINBOW[i]; c.lineWidth = 9; c.beginPath(); c.arc(128, 142, 118 - i * 9, Math.PI, TAU); c.stroke();
      }
      c.fillStyle = '#fff0cc'; K_round(c, 26, 80, 204, 46, 8); c.fill();
      write(c, 'EVERY KERNEL', 128, 92, 23, '#a82420'); write(c, 'COUNTS', 128, 114, 21, '#a82420');
    });
    board('popcorn_mural2', 256, 128, function (c, w, h) {
      c.fillStyle = '#1e9a94'; c.fillRect(0, 0, w, h);
      c.fillStyle = 'rgba(255,255,255,0.14)'; for (var i = 0; i < 9; i++) c.fillRect(i * 30, 0, 15, h);
      c.fillStyle = '#5a5866'; c.fillRect(24, 62, 74, 50); c.fillRect(12, 70, 98, 9);
      c.save(); c.translate(62, 40); c.rotate(-0.3); c.fillStyle = '#7a7886'; c.fillRect(-42, -7, 84, 13); c.fillRect(-7, -16, 14, 10); c.restore();
      var rnd = seeded(5);
      for (i = 0; i < 5; i++) { c.save(); c.translate(34 + i * 14, 54 - (i % 2) * 7); piece(8, POPPED, rnd)(c); c.restore(); }
      write(c, 'KEEP YOUR', 180, 48, 24, '#fff0cc'); write(c, 'LID ON', 180, 82, 34, '#ffd84a');
    });
    board('popcorn_mural3', 256, 128, function (c, w, h) {
      c.fillStyle = '#7a2a4a'; c.fillRect(0, 0, w, h);
      var g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#fff0a0'); g.addColorStop(1, '#f2a81e');
      c.fillStyle = g; c.beginPath(); c.moveTo(26, 0); c.lineTo(84, 0); c.lineTo(92, 92); c.quadraticCurveTo(140, 98, 256, 104); c.lineTo(256, 128); c.lineTo(0, 128); c.lineTo(0, 104); c.lineTo(22, 92); c.fill();
      c.strokeStyle = 'rgba(255,255,255,0.7)'; c.lineWidth = 4;
      for (var i = 0; i < 4; i++) { c.beginPath(); c.moveTo(36 + i * 13, 4 + i * 6); c.lineTo(35 + i * 14, 84); c.stroke(); }
      write(c, 'STILL BUTTER', 174, 40, 20, '#ffe27a'); write(c, 'RUNS DEEP', 174, 68, 23, '#ffe27a');
    });
    // floors: the company's checks, marble with a gold vein, kitchen tiles
    T.registerPainter('popcorn_checker', function (c) {
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        c.fillStyle = (i + j) % 2 ? '#e04a40' : '#fff0d0'; c.fillRect(i * 32, j * 32, 32, 32);
        c.fillStyle = 'rgba(255,255,255,0.18)'; c.fillRect(i * 32 + 1, j * 32 + 1, 30, 3);
        c.fillStyle = 'rgba(0,0,0,0.10)'; c.fillRect(i * 32 + 1, j * 32 + 28, 30, 3);
      }
    });
    T.registerPainter('popcorn_marble', function (c) {
      for (var i = 0; i < 2; i++) for (var j = 0; j < 2; j++) {
        c.fillStyle = (i + j) % 2 ? '#f0e2f6' : '#fffaf0'; c.fillRect(i * 64, j * 64, 64, 64);
      }
      var rnd = seeded(63);
      c.strokeStyle = 'rgba(200,170,120,0.55)'; c.lineWidth = 1.6;
      for (i = 0; i < 7; i++) {
        var x = rnd() * S, y = rnd() * S;
        c.beginPath(); c.moveTo(x, y);
        for (j = 0; j < 4; j++) { x += (rnd() - 0.3) * 26; y += (rnd() - 0.4) * 26; c.lineTo(x, y); }
        c.stroke();
      }
      c.strokeStyle = '#d8a83a'; c.lineWidth = 3; c.strokeRect(1.5, 1.5, 125, 125); c.strokeRect(0, 62.5, 128, 3); c.strokeRect(62.5, 0, 3, 128);
    });
    T.registerPainter('popcorn_tile', function (c) {
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        c.fillStyle = (i * j) % 3 === 2 ? '#bfe6f0' : '#f8fbfc'; c.fillRect(i * 32, j * 32, 32, 32);
        c.fillStyle = 'rgba(120,160,180,0.45)'; c.fillRect(i * 32, j * 32, 32, 2); c.fillRect(i * 32, j * 32, 2, 32);
        c.fillStyle = 'rgba(255,255,255,0.8)'; c.fillRect(i * 32 + 5, j * 32 + 5, 12, 3);
      }
    });
    // standing corn: blades and stalks, darker the deeper you look
    T.registerPainter('popcorn_corn', function (c) {
      var g = c.createLinearGradient(0, 0, 0, S); g.addColorStop(0, '#5fae40'); g.addColorStop(1, '#2f6a26');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      var rnd = seeded(2027);
      for (var i = 0; i < 46; i++) {
        var x = rnd() * S, y = rnd() * S, len = 26 + rnd() * 34, lean = (rnd() - 0.5) * 34;
        var col = ['#3f8a30', '#74c04e', '#4f9a36', '#2f7424', '#8ace5c'][i % 5];
        wrapped(c, x, y, 60, (function (l, n, k) {
          return function (q) {
            q.strokeStyle = k; q.lineWidth = 5; q.lineCap = 'round';
            q.beginPath(); q.moveTo(0, l * 0.5); q.quadraticCurveTo(0, -l * 0.2, n, -l * 0.5); q.stroke();
          };
        })(len, lean, col));
      }
      for (i = 0; i < 5; i++) {
        wrapped(c, 14 + i * 25, 30 + (i * 53) % 90, 16, function (q) {
          q.fillStyle = '#7cc04e'; q.beginPath(); q.ellipse(0, 3, 6.5, 13, 0, 0, TAU); q.fill();
          q.fillStyle = '#ffd24a'; q.beginPath(); q.ellipse(0, -2, 4.4, 10, 0, 0, TAU); q.fill();
          q.fillStyle = 'rgba(160,96,10,0.5)'; for (var k = -2; k < 3; k++) q.fillRect(-4, k * 4 - 2, 8, 1);
        });
      }
    });
    // toffee, where it set in folds
    T.registerPainter('popcorn_toffee', function (c) {
      c.fillStyle = '#e09a3c'; c.fillRect(0, 0, S, S);
      for (var i = 0; i < 9; i++) {
        c.strokeStyle = ['rgba(255,220,140,0.75)', 'rgba(150,84,20,0.40)', 'rgba(244,184,92,0.9)'][i % 3];
        c.lineWidth = 3 + (i % 3) * 2;
        c.beginPath();
        for (var x = 0; x <= S; x += 4) {
          var y = i * 14.22 + 7 + Math.sin(x / S * TAU + i * 0.9) * 5 + Math.sin(x / S * TAU * 2 + i) * 2.5;
          if (x) c.lineTo(x, y); else c.moveTo(x, y);
        }
        c.stroke();
      }
      c.fillStyle = 'rgba(255,250,225,0.75)';
      c.beginPath(); c.ellipse(34, 30, 13, 3.4, -0.12, 0, TAU); c.fill();
      c.beginPath(); c.ellipse(92, 86, 16, 3.6, 0.1, 0, TAU); c.fill();
    });
    // dials
    T.registerPainter('popcorn_gauge', function (c) {
      c.fillStyle = '#c4861c'; c.fillRect(0, 0, S, S); ball(c, 64, 64, 58, '#8a4a20'); ball(c, 64, 64, 52, '#fffaf0');
      c.lineWidth = 9; c.strokeStyle = '#2fae4a'; c.beginPath(); c.arc(64, 64, 42, Math.PI * 0.8, Math.PI * 1.5); c.stroke();
      c.strokeStyle = '#ffd21f'; c.beginPath(); c.arc(64, 64, 42, Math.PI * 1.5, Math.PI * 1.85); c.stroke();
      c.strokeStyle = '#e8322e'; c.beginPath(); c.arc(64, 64, 42, Math.PI * 1.85, Math.PI * 2.2); c.stroke();
      c.strokeStyle = '#2a2230'; c.lineWidth = 5; c.beginPath(); c.moveTo(64, 64); c.lineTo(98, 74); c.stroke(); ball(c, 64, 64, 7, '#2a2230');
      write(c, 'POP', 64, 96, 18, '#a82420');
    });
    var dial = function (c, x, y, r, hr, mn) {
      ball(c, x, y, r, '#2a2230'); ball(c, x, y, r * 0.9, '#fffaf0');
      c.strokeStyle = '#2a2230';
      for (var i = 0; i < 12; i++) {
        c.lineWidth = i % 3 ? r * 0.04 : r * 0.09;
        c.beginPath(); c.moveTo(x + Math.sin(i / 12 * TAU) * r * 0.82, y - Math.cos(i / 12 * TAU) * r * 0.82);
        c.lineTo(x + Math.sin(i / 12 * TAU) * r * 0.66, y - Math.cos(i / 12 * TAU) * r * 0.66); c.stroke();
      }
      var ha = (hr + mn / 60) / 12 * TAU, ma = mn / 60 * TAU;
      c.lineWidth = r * 0.12; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(ha) * r * 0.46, y - Math.cos(ha) * r * 0.46); c.stroke();
      c.lineWidth = r * 0.08; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(ma) * r * 0.7, y - Math.cos(ma) * r * 0.7); c.stroke();
      ball(c, x, y, r * 0.09, '#d8322a');
    };
    T.registerPainter('popcorn_clock', function (c) {
      c.fillStyle = '#f0b02c'; c.fillRect(0, 0, S, S); dial(c, 64, 64, 58, 2, 45);
    });
    // the time clocks: two that ran, and the one that knows
    board('popcorn_clocks', 200, 128, function (c, w, h) {
      c.fillStyle = '#3a4a6a'; c.fillRect(0, 0, w, h);
      dial(c, 40, 48, 28, 2, 45); dial(c, 100, 48, 28, 2, 45); dial(c, 160, 48, 28, 2, 46);
      write(c, 'IN', 40, 92, 15, '#ffd84a'); write(c, 'OUT', 100, 92, 15, '#ffd84a'); write(c, 'BANG', 160, 92, 15, '#ff7a5a');
      write(c, 'PLEASE CLOCK OFF BEFORE RUNNING', 100, 114, 9.5, '#fff0cc');
    });

    // the sunburst in the middle of the parade ground
    board('popcorn_burst', 190, 140, function (c, w, h) {
      c.fillStyle = '#ffd84a'; c.fillRect(0, 0, w, h);
      c.save(); c.translate(w / 2, h / 2);
      for (var i = 0; i < 16; i++) { c.rotate(TAU / 16); c.fillStyle = i % 2 ? '#dc342c' : '#fff3d6'; c.beginPath(); c.moveTo(0, 0); c.lineTo(-26, -140); c.lineTo(26, -140); c.fill(); }
      c.restore();
      ball(c, w / 2, h / 2, 50, '#f0b02c'); ball(c, w / 2, h / 2, 45, '#fff3d6');
      c.save(); c.translate(w / 2, h / 2 + 2); piece(34, POPPED, seeded(29))(c); c.restore();
      c.strokeStyle = '#a82420'; c.lineWidth = 5; c.strokeRect(2.5, 2.5, w - 5, h - 5);
    });

    // the Bijou: the letter board, and what is on
    board('popcorn_marquee', 512, 92, function (c, w, h) {
      c.fillStyle = '#fffdf0'; c.fillRect(0, 0, w, h);
      c.fillStyle = 'rgba(60,40,30,0.16)'; for (var i = 1; i < 3; i++) c.fillRect(0, i * h / 3, w, 2);
      write(c, 'NOW SHOWING', w / 2, 17, 21, '#a82420'); write(c, 'THE MALTESE KERNEL', w / 2, 47, 29, '#2a2230');
      write(c, 'NO OUTSIDE FOOD   NO ROOM FOR IT', w / 2, 77, 18, '#2a2230');
    });
    board('popcorn_poster0', 90, 128, function (c, w, h) {
      var g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#1a1a4a'); g.addColorStop(1, '#8a2a5a');
      c.fillStyle = g; c.fillRect(0, 0, w, h);
      ball(c, 45, 50, 30, '#ffe27a');
      c.save(); c.translate(45, 56); c.scale(0.62, 0.62); c.translate(0, 0); colonel(c, 0, 0, 1); c.restore();
      write(c, 'THE MALTESE', 45, 101, 11.5, '#ffd84a'); write(c, 'KERNEL', 45, 115, 17, '#ffd84a');
    });
    board('popcorn_poster1', 90, 128, function (c, w, h) {
      c.fillStyle = '#ffb02e'; c.fillRect(0, 0, w, h);
      c.fillStyle = '#d8322a'; c.beginPath(); c.moveTo(0, 90); c.lineTo(45, 40); c.lineTo(90, 90); c.lineTo(90, 128); c.lineTo(0, 128); c.fill();
      var rnd = seeded(77);
      for (var i = 0; i < 9; i++) { c.save(); c.translate(14 + (i % 3) * 30, 20 + Math.floor(i / 3) * 17); piece(8, POPPED, rnd)(c); c.restore(); }
      write(c, 'IT CAME', 45, 92, 15, '#fff3d6'); write(c, 'FROM THE', 45, 105, 11, '#fff3d6'); write(c, 'MICROWAVE', 45, 118, 13, '#ffd84a');
    });
    board('popcorn_poster2', 90, 128, function (c, w, h) {
      c.fillStyle = '#7ad0f2'; c.fillRect(0, 0, w, h);
      c.fillStyle = '#ffd22e'; c.beginPath(); c.moveTo(0, 74); c.quadraticCurveTo(22, 62, 45, 74); c.quadraticCurveTo(68, 86, 90, 74); c.lineTo(90, 128); c.lineTo(0, 128); c.fill();
      c.fillStyle = '#fff3d6'; K_round(c, 30, 30, 30, 38, 6); c.fill(); c.fillStyle = '#dc342c'; for (var i = 0; i < 3; i++) c.fillRect(34 + i * 9, 30, 4.5, 38);
      write(c, 'SOME LIKE IT', 45, 94, 11, '#7a2a1a'); write(c, 'BUTTERED', 45, 110, 15.5, '#7a2a1a');
    });
    board('popcorn_menu', 300, 104, function (c, w, h) {
      c.fillStyle = '#26323a'; c.fillRect(0, 0, w, h);
      write(c, 'SALT & BUTTER', w / 2, 16, 19, '#ffd84a');
      [['POPCORN', 'FREE'], ['MORE POPCORN', 'FREE'], ['SOMETHING ELSE', '$40']].forEach(function (r, i) {
        write(c, r[0], 20, 42 + i * 18, 14, '#fff0cc', null, 'left'); write(c, r[1], w - 20, 42 + i * 18, 14, i === 2 ? '#ff8a7a' : '#8af0a0', null, 'right');
      });
      write(c, 'COFFEE COMES WITH SALT', w / 2, 95, 11, '#9ac0d0');
    });
    // Dr. Molard's
    board('popcorn_brush', 170, 100, function (c, w, h) {
      c.fillStyle = '#e8faff'; c.fillRect(0, 0, w, h);
      c.fillStyle = '#ffffff'; c.strokeStyle = '#8ac4d8'; c.lineWidth = 3;
      c.beginPath(); c.moveTo(26, 34); c.quadraticCurveTo(30, 12, 48, 20); c.quadraticCurveTo(66, 12, 70, 34); c.quadraticCurveTo(70, 54, 62, 78);
      c.quadraticCurveTo(54, 80, 52, 58); c.quadraticCurveTo(48, 50, 44, 58); c.quadraticCurveTo(42, 80, 34, 78); c.quadraticCurveTo(26, 54, 26, 34); c.fill(); c.stroke();
      ball(c, 41, 36, 3, '#2a2230'); ball(c, 55, 36, 3, '#2a2230'); c.strokeStyle = '#2a2230'; c.beginPath(); c.arc(48, 42, 7, 0.2, Math.PI - 0.2); c.stroke();
      write(c, 'TWICE A DAY', 122, 34, 13, '#1e6a8a'); write(c, 'THREE TIMES', 122, 56, 13, '#d8322a'); write(c, 'TODAY', 122, 74, 15, '#d8322a');
    });
    board('popcorn_dentist', 256, 128, function (c, w, h) {
      c.fillStyle = '#3a9ad8'; c.fillRect(0, 0, w, h);
      c.fillStyle = 'rgba(255,255,255,0.16)'; for (var i = 0; i < 6; i++) { c.beginPath(); c.moveTo(0, 0); c.lineTo(i * 60, h); c.lineTo(i * 60 + 28, h); c.fill(); }
      c.fillStyle = '#ffffff'; K_round(c, 16, 30, 76, 62, 26); c.fill(); c.fillStyle = '#ff8a9a'; K_round(c, 24, 42, 60, 38, 16); c.fill();
      c.fillStyle = '#ffffff'; for (i = 0; i < 5; i++) { if (i !== 2) c.fillRect(28 + i * 11, 42, 9, 11); c.fillRect(28 + i * 11, 68, 9, 11); }
      write(c, 'DR. MOLARD', 176, 34, 24, '#ffffff'); write(c, 'DENTIST', 176, 58, 19, '#cfeeff');
      write(c, '"I DID SAY."', 176, 94, 23, '#ffe27a', 'italic 900 #px Georgia, serif');
    });
    // the south gate, coming and going
    board('popcorn_welcome', 360, 100, function (c, w, h) {
      c.fillStyle = '#fff3d6'; c.fillRect(0, 0, w, h); c.strokeStyle = '#d8322a'; c.lineWidth = 6; c.strokeRect(6, 6, w - 12, h - 12);
      write(c, 'WELCOME TO', w / 2, 27, 19, '#6a3a12', SERIF); write(c, 'BUTTERFIELD', w / 2, 54, 37, '#d8322a', SERIF); write(c, 'POP. 2,316 AND RISING', w / 2, 82, 16, '#6a3a12');
    });
    board('popcorn_leaving', 360, 100, function (c, w, h) {
      c.fillStyle = '#fff3d6'; c.fillRect(0, 0, w, h); c.strokeStyle = '#d8322a'; c.lineWidth = 6; c.strokeRect(6, 6, w - 12, h - 12);
      write(c, 'LEAVING SO SOON?', w / 2, 38, 28, '#d8322a', SERIF); write(c, 'THERE IS SOMETHING IN YOUR TEETH', w / 2, 72, 14, '#6a3a12');
    });
    // the works: employee of the month (it is always the same cob), the shift
    // board, the ball park's score
    board('popcorn_eotm', 98, 128, function (c, w, h) {
      c.fillStyle = '#7ad0f2'; c.fillRect(0, 0, w, h);
      c.fillStyle = '#4f9a36'; c.beginPath(); c.ellipse(49, 96, 30, 24, 0, 0, TAU); c.fill();
      c.fillStyle = '#ffcf3e'; K_round(c, 29, 18, 40, 82, 19); c.fill();
      c.fillStyle = 'rgba(180,110,10,0.35)'; for (var i = 0; i < 4; i++) for (var j = 0; j < 8; j++) K_round(c, 32 + i * 9, 24 + j * 9, 7, 7, 3), c.fill();
      c.fillStyle = '#7cc04e'; c.beginPath(); c.moveTo(49, 108); c.quadraticCurveTo(14, 96, 20, 58); c.quadraticCurveTo(40, 80, 49, 108); c.fill();
      c.beginPath(); c.moveTo(49, 108); c.quadraticCurveTo(84, 96, 78, 58); c.quadraticCurveTo(58, 80, 49, 108); c.fill();
      ball(c, 41, 44, 3.6, '#2a2230'); ball(c, 57, 44, 3.6, '#2a2230'); c.strokeStyle = '#2a2230'; c.lineWidth = 3; c.beginPath(); c.arc(49, 52, 8, 0.2, Math.PI - 0.2); c.stroke();
      c.fillStyle = '#f0b02c'; c.fillRect(10, 110, 78, 14); write(c, 'KEITH', 49, 117.5, 11.5, '#2a2230');
    });
    board('popcorn_shift', 256, 128, function (c, w, h) {
      c.fillStyle = '#1e6a66'; c.fillRect(0, 0, w, h);
      write(c, 'DAYS SINCE THE', 74, 28, 14, '#fff0cc'); write(c, 'LAST POP:', 74, 46, 14, '#fff0cc');
      c.fillStyle = '#fffaf0'; K_round(c, 46, 60, 56, 52, 6); c.fill(); write(c, '0', 74, 88, 46, '#d8322a');
      ['1 RED', '2 BUTTER', '3 PLAIN', '4 DO NOT'].forEach(function (t, i) { write(c, t, 160, 28 + i * 25, 15, i === 3 ? '#ff9a8a' : '#ffd84a', null, 'left'); });
      write(c, 'KETTLE', 196, 10, 9, '#9ad8d0');
    });
    board('popcorn_score', 330, 143, function (c, w, h) {
      c.fillStyle = '#1f5a3a'; c.fillRect(0, 0, w, h);
      write(c, 'KERNELS PARK', w / 2, 20, 23, '#ffd84a');
      var row = function (y, name, runs, tot, col) {
        write(c, name, 16, y, 17, col, null, 'left');
        runs.forEach(function (r, i) { c.fillStyle = '#143a26'; c.fillRect(140 + i * 19, y - 12, 16, 24); write(c, r, 148 + i * 19, y, 14, '#fffaf0'); });
        c.fillStyle = '#a82420'; c.fillRect(290, y - 13, 28, 26); write(c, tot, 304, y, 18, '#fffaf0');
      };
      row(56, 'KERNELS', ['0', '1', '0', '2', '1', '0', '4'], '8', '#ffd84a');
      row(90, 'CRACKERS', ['1', '0', '3', '0', '0', '2', ''], '6', '#cfe8ff');
      write(c, 'GAME CALLED: POPCORN', w / 2, 124, 17, '#ff9a8a');
    });
    // the watch room's plan of the town
    board('popcorn_plan', 200, 128, function (c, w, h) {
      c.fillStyle = '#f6ecd2'; c.fillRect(0, 0, w, h);
      c.fillStyle = '#b8d88a'; c.fillRect(8, 8, w - 16, h - 16);
      c.fillStyle = '#fff6dc'; c.fillRect(50, 58, 104, 62);
      c.fillStyle = '#8a8694'; c.fillRect(98, 58, 6, 62); c.fillRect(8, 52, w - 16, 4);
      c.fillStyle = '#dc342c'; c.fillRect(80, 14, 52, 26);
      c.fillStyle = '#d0822c'; c.fillRect(150, 12, 34, 24);
      RAINBOW.forEach(function (col, i) { ball(c, 22 + (i % 3) * 12, 18 + Math.floor(i / 3) * 12, 5, col); });
      c.fillStyle = '#3f97e8'; c.fillRect(60, 64, 28, 14); c.fillStyle = '#8a4ac8'; c.fillRect(66, 84, 20, 10);
      c.fillStyle = '#f0b02c'; c.fillRect(110, 64, 22, 12); c.fillStyle = '#dc342c'; c.fillRect(110, 84, 26, 16);
      c.fillStyle = '#4f9a36'; c.fillRect(158, 88, 30, 30);
      c.strokeStyle = '#a82420'; c.lineWidth = 3; c.beginPath(); c.arc(123, 92, 18, 0, TAU); c.stroke();
      write(c, 'YOU ARE HERE', 123, 116, 9, '#a82420'); write(c, 'BUTTERFIELD', 44, 118, 10, '#6a3a12');
    });
  }

  /* A rounded rectangle's outline. */
  function K_round(c, x, y, w, h, r) {
    c.beginPath();
    c.moveTo(x + r, y); c.lineTo(x + w - r, y); c.quadraticCurveTo(x + w, y, x + w, y + r);
    c.lineTo(x + w, y + h - r); c.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    c.lineTo(x + r, y + h); c.quadraticCurveTo(x, y + h, x, y + h - r);
    c.lineTo(x, y + r); c.quadraticCurveTo(x, y, x + r, y); c.closePath();
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    // one kernel going off
    GA.register('ll_popcorn_pop', function (vol) {
      this.tone({ type: 'sine', freq: 340, freqEnd: 900, dur: 0.05, gain: 0.12 * vol });
      this.noise({ filter: 'highpass', freq: 2400, dur: 0.04, gain: 0.08 * vol });
    });
    // a panful of them
    GA.register('ll_popcorn_pops', function (vol) {
      for (var i = 0; i < 9; i++) {
        this.later(i * 70 + (i * 37) % 50, function () {
          this.tone({ type: 'sine', freq: 300 + (i * 53) % 260, freqEnd: 820, dur: 0.045, gain: 0.07 * vol });
          this.noise({ filter: 'highpass', freq: 2600, dur: 0.03, gain: 0.05 * vol });
        });
      }
    });
    // the cannon: a roll on the drums, and then the cannon
    GA.register('ll_popcorn_cannon', function (vol) {
      for (var i = 0; i < 26; i++) {
        this.later(i * 62, (function (k) {
          return function () { this.noise({ filter: 'bandpass', freq: 420 + (k % 2) * 60, dur: 0.05, gain: (0.03 + k * 0.0042) * vol }); };
        })(i));
      }
      this.later(1700, function () {
        this.tone({ type: 'sine', freq: 88, freqEnd: 26, dur: 1.5, gain: 0.34 * vol });
        this.noise({ filter: 'lowpass', freq: 1500, freqEnd: 90, dur: 1.6, gain: 0.3 * vol });
      });
      this.later(3000, function () {
        for (var j = 0; j < 22; j++) {
          this.later(j * 55 + (j * 31) % 40, (function (k) {
            return function () { this.tone({ type: 'sine', freq: 420 + (k * 71) % 500, freqEnd: 1100, dur: 0.05, gain: 0.06 * vol }); };
          })(j));
        }
      });
    });
    GA.register('ll_popcorn_boom', function (vol) {
      this.tone({ type: 'sine', freq: 84, freqEnd: 26, dur: 1.3, gain: 0.28 * vol });
      this.noise({ filter: 'lowpass', freq: 1300, freqEnd: 90, dur: 1.4, gain: 0.24 * vol });
      this.later(1250, function () {
        for (var j = 0; j < 16; j++) {
          this.later(j * 60, (function (k) {
            return function () { this.tone({ type: 'sine', freq: 460 + (k * 83) % 480, freqEnd: 1100, dur: 0.05, gain: 0.05 * vol }); };
          })(j));
        }
      });
    });
    // the works' whistles, one after another
    GA.register('ll_popcorn_whistle', function (vol) {
      [[0, 523], [380, 659], [760, 784]].forEach(function (n) {
        this.later(n[0], function () {
          this.tone({ type: 'sine', freq: n[1] * 0.94, freqEnd: n[1], dur: 0.9, gain: 0.05 * vol });
          this.noise({ filter: 'bandpass', freq: 2200, dur: 0.9, gain: 0.03 * vol });
        });
      }, this);
    });
    // a kettle going over, and what was in it
    GA.register('ll_popcorn_tip', function (vol) {
      this.tone({ type: 'sawtooth', freq: 92, freqEnd: 130, dur: 1.1, gain: 0.05 * vol });
      this.tone({ type: 'triangle', freq: 410, freqEnd: 360, dur: 0.5, gain: 0.05 * vol });
      this.later(900, function () { this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 700, dur: 2.4, gain: 0.07 * vol }); });
    });
    GA.register('ll_popcorn_slide', function (vol) {
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 1600, dur: 0.9, gain: 0.07 * vol });
      this.later(1000, function () { this.noise({ filter: 'lowpass', freq: 1400, freqEnd: 200, dur: 0.9, gain: 0.13 * vol }); });
    });
    GA.register('ll_popcorn_bag', function (vol) {
      this.noise({ filter: 'highpass', freq: 700, dur: 0.12, gain: 0.2 * vol });
      this.tone({ type: 'square', freq: 170, freqEnd: 60, dur: 0.1, gain: 0.1 * vol });
    });
    GA.register('ll_popcorn_ding', function (vol) {
      this.tone({ type: 'triangle', freq: 1318, dur: 0.35, gain: 0.05 * vol });
      this.later(420, function () { this.tone({ type: 'triangle', freq: 1108, dur: 0.35, gain: 0.05 * vol }); });
    });
    // the bandstand: oom-pah, oom-pah, and the cornet has nearly got it
    GA.register('ll_popcorn_band', function (vol) {
      var tune = [392, 440, 494, 392, 523, 494, 440, 0, 440, 494, 523, 440, 587, 523, 494, 0];
      for (var i = 0; i < 16; i++) {
        this.later(i * 230, (function (k) {
          return function () {
            this.tone({ type: 'sawtooth', freq: k % 2 ? 196 : (k % 4 ? 98 : 131), dur: 0.14, gain: (k % 2 ? 0.02 : 0.05) * vol });
            if (tune[k]) this.tone({ type: 'square', freq: tune[k], freqEnd: tune[k] * 1.006, dur: 0.18, gain: 0.022 * vol });
          };
        })(i));
      }
    });
    // the picture house piano
    GA.register('ll_popcorn_piano', function (vol) {
      [523, 659, 784, 659, 698, 587, 494, 587, 523, 392, 440, 494, 523].forEach(function (f, i) {
        this.later(i * 165, function () {
          this.tone({ type: 'triangle', freq: f, dur: 0.22, gain: 0.035 * vol });
          if (i % 2 === 0) this.tone({ type: 'triangle', freq: f / 4, dur: 0.18, gain: 0.03 * vol });
        });
      }, this);
    });
    GA.register('ll_popcorn_glug', function (vol) {
      for (var i = 0; i < 4; i++) {
        this.later(i * 210, function () { this.tone({ type: 'sine', freq: 130, freqEnd: 210, dur: 0.12, gain: 0.07 * vol }); });
      }
    });
  }

  // ================================================================= rigs
  var PUFF = ['#fff0c8', '#ffe9b4', '#ffdf98', '#fff6dc'];
  var RED = '#d8322a', CREAM = '#fff0cc', GOLD = '#f0b02c', GOLD_DARK = '#c4861c', BUTTER = '#ffd84a';
  var COPPER = '#d07a3a', COPPER_HI = '#eb9a54', COPPER_DARK = '#8a4a20', INK = '#2a2230', KERNEL = '#ffc23a';
  var HUES = ['#e8322e', '#f58a1f', '#ffd21f', '#2fae4a', '#2a7ad8', '#8a4ac8'];
  var PI = Math.PI;
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }

  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, clamp = Rigs.clamp, approach = Rigs.approach;
    var GLOW = { m: 'neon' }, METAL = { m: 'metal' };

    function ease(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
    function frac(x) { return x - Math.floor(x); }
    function near(ctx, p, d) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[1] - p[1], v.eye[2] - p[2]) < d);
    }
    function fighting(ctx) {
      var w = ctx.wave ? ctx.wave() : null;
      return !!(w && w.phase === 'active');
    }
    /* A sound once each time the clock enters a beat of ``every`` seconds (at
       ``at`` into it), for whoever is within ``reach``. */
    function beat(st, key, t, every, at, ctx, name, p, reach, vol) {
      var n = Math.floor((t - at) / every);
      if (st[key] === undefined) { st[key] = n; return; }
      if (st[key] === n) return;
      st[key] = n;
      if (ctx.sound && near(ctx, p, reach)) ctx.sound(name, p, vol || 1);
    }
    /* One popped piece in the air: two blocks tumbled together. */
    function popped(pen, p, s, a, k) {
      var f = { p: p, r: Rigs.rot(a, a * 1.3, 0), s: 1 };
      pen.part(f, 'box', [0, 0, 0], [s, s * 0.8, s * 0.86], PUFF[k % 4]);
      if (pen.near) pen.part(f, 'box', [s * 0.3, s * 0.26, s * 0.2], [s * 0.7, s * 0.62, s * 0.7], PUFF[(k + 1) % 4]);
    }
    function steam(pen, p, u, size, a, col) {
      pen.part({ p: p, r: Rigs.rot(0, u * 2, 0), s: 1 }, 'sph', [0, 0, 0], [size, size * 0.86, size], col || '#fffaf0', { a: a });
    }

    /* The tin Colonel: what of him is clockwork.  The moustache is wound on
       an eighth of a turn at a time, and runs away with itself while a wave is
       on; the key in his back goes round; once a minute -- and whenever a wave
       starts -- he salutes. */
    Rigs.register('popcorn_colonel', function (spec) {
      var f = frame(spec.p, 0);
      var st = { spin: 0, rate: 0, salute: -100, arm: 0 };
      return {
        radius: 90,
        event: function (kind) { if (kind === 'wave' || kind === 'lure') st.salute = Rigs.clock(); },
        update: function (dt, t, ctx) {
          st.rate = approach(st.rate, fighting(ctx) ? 1 : 0, 0.8, dt);
          st.spin += dt * st.rate * 5.2;
          var due = t % 60 < 5.2 || t - st.salute < 5.2;
          st.arm = approach(st.arm, due ? 1 : 0, 3.4, dt);
        },
        draw: function (pen, t) {
          var s, k;
          // the moustache, on its spindle
          var step = Math.floor(t / 1.6), tick = (step + ease((t / 1.6 - step) * 3)) * TAU / 8;
          var m = child(f, [0, 46.6, -6.9], 0, 0, tick * (1 - st.rate) + st.spin);
          for (s = -1; s <= 1; s += 2) {
            pen.part(m, 'box', [s * 2.5, 0.1, 0], [4.8, 2.5, 1.5], '#fffdf4');
            pen.part(m, 'box', [s * 6.4, -0.4, 0.1], [4.0, 2.1, 1.4], '#fff8e4');
            pen.part(m, 'box', [s * 9.5, 0.3, 0], [3.0, 1.8, 1.3], '#fffdf4');
            pen.part(m, 'box', [s * 11.3, 1.9, 0], [1.5, 3.2, 1.2], '#fff8e4');
          }
          pen.part(m, 'cyl', [0, 0, -0.9], [2.2, 1.0, 2.2], GOLD, { rx: PI / 2, m: 'metal' });
          pen.part(m, 'box', [0, 0, -1.5], [1.8, 0.4, 0.3], GOLD_DARK, METAL);
          // the key in his back
          var key = child(f, [0, 33, 5.2], 0, 0, -t * (0.5 + st.rate));
          pen.part(key, 'cyl', [0, 0, 3.0], [1.4, 6.0, 1.4], GOLD, { rx: PI / 2, m: 'metal' });
          for (s = -1; s <= 1; s += 2) {
            for (k = 0; k < 4; k++) {
              var a = k * PI / 2 + PI / 4;
              pen.part(key, 'box', [s * 4.6 + Math.cos(a) * 2.9, Math.sin(a) * 2.9, 6.2], [1.2, 4.9, 1.3], k % 2 ? GOLD : '#ffc84a', { rz: a, m: 'metal' });
            }
          }
          pen.part(key, 'box', [0, 0, 6.2], [3.4, 2.2, 1.2], GOLD_DARK, METAL);
          // the right arm, up to the peak of his shako and down
          var up = ease(st.arm), sway = Math.sin(t * 0.7) * 0.03 * (1 - up);
          var arm = child(f, [10.4, 38.6, 0], -0.25 * up, 0, sway + up * 1.5);
          pen.part(arm, 'box', [0, -4.6, 0], [4.4, 10.2, 5.2], RED, METAL);
          var fore = child(arm, [0, -9.4, 0], 0, 0, up * 2.06);
          pen.part(fore, 'box', [0, -4.4, 0], [4.0, 9.4, 4.8], RED, METAL);
          pen.part(fore, 'box', [0, -8.6, 0], [4.7, 1.5, 5.5], GOLD, METAL);
          pen.part(fore, 'box', [0, -11.2, 0], [3.7, 4.2, 3.7], '#fdfbf4');
          pen.part(fore, 'box', [0, -14.0, -0.3], [3.4, 2.6, 1.8], '#fdfbf4');
        }
      };
    });

    /* The kettles of the popping hall.  Each one fills, rattles, throws popcorn
       at the roof, and then rolls over in its frame and pours the lot down the
       chute; they take it in turns. */
    Rigs.register('popcorn_kettles', function (spec) {
      var pts = spec.points || [], CYC = 36, N = pts.length;
      var st = {};
      function at(t, i) {
        var u = ((t / CYC + i / N) % 1) * CYC;
        var tip = u < 22 ? 0 : (u < 25 ? ease((u - 22) / 3) : (u < 31 ? 1 : (u < 34 ? 1 - ease((u - 31) / 3) : 0)));
        var boil = u < 22 ? ease(u / 16) : (u < 25 ? 1 - ease((u - 22) / 2) : 0);
        return { u: u, tip: tip, boil: boil, full: u < 24 ? ease(u / 20) : (u < 31 ? 1 - ease((u - 25) / 6) : 0) };
      }
      return {
        radius: 70,
        update: function (dt, t, ctx) {
          for (var i = 0; i < N; i++) {
            beat(st, 'tip' + i, t, CYC, 22 - i * CYC / N, ctx, 'll_popcorn_tip', pts[i], 90, 0.9);
            if (at(t, i).boil > 0.5) beat(st, 'pop' + i, t, 1.9, i * 0.6, ctx, 'll_popcorn_pops', pts[i], 60, 0.5);
          }
        },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 170) return;
          for (var i = 0; i < N; i++) {
            var s = at(t, i), p = pts[i], k;
            var rattle = s.boil * 0.02;
            var f = child(frame(p, 0), [0, Math.abs(Math.sin(t * 23 + i)) * s.boil * 0.12, 0], -s.tip * 1.32 + Math.sin(t * 19 + i) * rattle, 0,
                          Math.sin(t * 17 + i * 2) * rattle);
            pen.part(f, 'sph', [0, -3.0, 0], [18.8, 13.0, 18.8], COPPER, METAL);
            pen.part(f, 'cyl', [0, 0.6, 0], [18.8, 7.2, 18.8], COPPER, METAL);
            pen.part(f, 'cyl', [0, 0.2, 0], [19.3, 1.0, 19.3], COPPER_DARK, METAL);
            pen.part(f, 'cyl', [0, 4.4, 0], [20.2, 1.2, 20.2], COPPER_HI, METAL);
            pen.part(f, 'cyl', [0, 4.75, 0], [17.6, 0.7, 17.6], s.full > 0.25 ? '#ffe4a4' : '#5a3018');
            pen.part(f, 'cyl', [0, 0.4, 0], [3.0, 27.0, 3.0], '#4a5a78', { rz: PI / 2, m: 'metal' });
            // the heap, rising
            for (k = 0; k < 11; k++) {
              var a = k * 2.4, r = Math.sqrt(k / 11) * 7.0, q = (3.2 + hash(k + i * 7) * 1.8) * s.full;
              if (q < 0.5) continue;
              pen.part(f, 'box', [Math.cos(a) * r, 5.0 + q * 0.3 + Math.sin(t * 9 + k * 1.7) * s.boil * 0.35 + (1 - r / 7) * 2.2 * s.full, Math.sin(a) * r],
                       [q, q * 0.84, q * 0.94], PUFF[k % 4], { ry: a });
            }
            // what gets away
            for (k = 0; k < 14; k++) {
              if (hash(k * 3.1 + i) > s.boil) continue;
              var c = frac(t * 0.62 + hash(k + i * 11)), vx = (hash(k * 1.7) - 0.5) * 13, vz = (hash(k * 2.3) - 0.5) * 13;
              var yy = 5 + c * 30 - c * c * 31;
              popped(pen, [p[0] + vx * (0.35 + c), p[1] + yy, p[2] + vz * (0.35 + c)], 1.3, t * 3 + k, k);
            }
            // steam off the top of it
            for (k = 0; k < 3; k++) {
              var g = frac(t * 0.3 + k / 3);
              steam(pen, [p[0] + Math.sin(t * 0.7 + k * 2) * 2.5, p[1] + 7 + g * 9, p[2] + 1], k, 4 + g * 6, 0.2 * (1 - g) * (0.3 + s.boil));
            }
            // the pour: over the lip, on to the chute, down it, off on to the belt
            if (s.tip > 0.7 && s.full > 0.03) {
              var lip = point(f, [0, 4.6, -9.6]);
              for (k = 0; k < 34; k++) {
                var w = frac(t * 0.8 + k / 34), sx = (hash(k * 5.3) - 0.5) * 7.4, pp;
                var c1 = [p[0] + sx * 0.9, spec.chute, lip[2] - 1.8], c2 = [p[0] + sx * 0.7, spec.chute - 0.4, spec.z0];
                if (w < 0.34) { var j = w / 0.34; pp = [p[0] + sx, lip[1] + (c1[1] - lip[1]) * j * j, lip[2] + (c1[2] - lip[2]) * j]; }
                else if (w < 0.74) { var j2 = (w - 0.34) / 0.4; pp = [c1[0] + (c2[0] - c1[0]) * j2, c1[1] + (c2[1] - c1[1]) * j2 + Math.abs(Math.sin(j2 * 9 + k)) * 0.8, c1[2] + (c2[2] - c1[2]) * j2]; }
                else { var j3 = (w - 0.74) / 0.26; pp = [c2[0], c2[1] - j3 * j3 * 4.6, c2[2] + j3 * 0.6]; }
                popped(pen, pp, 1.5, t * 4 + k, k);
              }
            }
            // the fire under it
            for (k = 0; k < 6; k++) {
              var fl = 1.5 + Math.abs(Math.sin(t * (7 + k) + k * 2 + i)) * 1.7;
              pen.part(frame([p[0] - 5.4 + (k % 3) * 1.5 - 1.5 + (k > 2 ? 10.8 : 0), spec.fire + fl / 2, spec.z1], 0), 'box', [0, 0, 0],
                       [0.9, fl, 0.5], k % 2 ? '#ffd24a' : '#ff8a2a', GLOW);
            }
          }
        }
      };
    });

    /* The belts.  ``runs``: [xa, za, xb, zb] each; ``load`` what is on them. */
    Rigs.register('popcorn_belts', function (spec) {
      var runs = spec.runs || [], y = spec.p[1], load = spec.load || 'pop', speed = spec.speed || 3.4, gap = spec.gap || 2.6;
      return {
        radius: spec.reach || 60,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 170) return;
          for (var r = 0; r < runs.length; r++) {
            var a = runs[r], dx = a[2] - a[0], dz = a[3] - a[1], len = Math.hypot(dx, dz), yaw = Math.atan2(dx, dz);
            var n = Math.floor(len / gap), off = (t * speed / gap) % 1, lap = Math.floor(t * speed / gap);
            for (var i = 0; i < n; i++) {
              var u = (i + off) * gap, id = i - lap;
              var p = [a[0] + dx * u / len, y, a[1] + dz * u / len];
              if (pen.away(p) > 130) continue;
              var h = hash(id * 1.31 + r * 17);
              if (load === 'corn') {
                for (var c = 0; c < 3; c++) {
                  var hc = hash(id * 3.1 + c * 7 + r);
                  pen.part(frame([p[0] + (hc - 0.5) * 1.6, y + 0.3, p[2] + (c - 1) * 1.1], hc * 6), 'box', [0, 0, 0], [0.7, 0.5, 0.9], HUES[Math.floor(hc * 5.99)]);
                }
              } else if (load === 'box') {
                pen.part(frame(p, yaw + (h - 0.5) * 0.3), 'box', [0, 0.95, 0], [1.9, 1.9, 1.9], '#d8a868', { dec: 'popcorn_carton', dw: 1 });
              } else {
                popped(pen, [p[0] + (h - 0.5) * 1.6 * (dz ? 1 : 0), y + 0.5, p[2] + (h - 0.5) * 1.6 * (dx ? 1 : 0)], 1.2 + h * 0.7, h * 6, Math.floor(h * 40));
                if (pen.near) {
                  var h2 = hash(id * 2.17 + r * 5);
                  popped(pen, [p[0] + (h2 - 0.5) * 2.4, y + 0.35, p[2] + (h2 - 0.5) * 2.0], 0.9, h2 * 6, Math.floor(h2 * 40));
                }
              }
            }
          }
        }
      };
    });

    /* The rivers of corn in the galleries: whole grains riding on the bed, in
       lanes that do not quite keep up with one another. */
    Rigs.register('popcorn_river', function (spec) {
      var runs = spec.runs || [], y = spec.p[1], w = spec.w || 6, mixed = spec.mixed;
      return {
        radius: spec.reach || 110,
        draw: function (pen, t) {
          if (pen.eye && pen.eye[1] > 5) return;              // (nobody up there can see it)
          for (var r = 0; r < runs.length; r++) {
            var a = runs[r], dx = a[2] - a[0], dz = a[3] - a[1], len = Math.hypot(dx, dz);
            dx /= len; dz /= len;
            var eye = pen.eye || [a[0], 0, a[1]];
            var here = (eye[0] - a[0]) * dx + (eye[2] - a[1]) * dz;      // where along it we are
            var lo = Math.max(0, here - 64), hi = Math.min(len, here + 64), gap = 1.7;
            for (var lane = 0; lane < 5; lane++) {
              var v = 5.2 + Math.sin(lane * 2.1) * 1.1, shift = t * v;
              var first = Math.ceil((lo - shift) / gap), last = Math.floor((hi - shift) / gap);
              for (var i = first; i <= last; i++) {
                var h = hash(i * 1.37 + lane * 9.1 + r * 31), u = i * gap + shift;
                var side = (lane - 2 + (h - 0.5) * 0.9) * w / 5.4;
                var x = a[0] + dx * u - dz * side, z = a[1] + dz * u + dx * side;
                var bob = Math.sin(u * 0.9 + lane + t * 2) * 0.16;
                pen.part(frame([x, y + 0.16 + bob + h * 0.16, z], h * 6), 'box', [0, 0, 0], [0.62, 0.42, 0.9],
                         mixed ? HUES[Math.floor(h * 5.99)] : (h < 0.5 ? KERNEL : '#f0a01e'), { rx: h });
              }
            }
          }
        }
      };
    });

    /* The sorting drum: six staves of colour round a cage of corn, rolling;
       what drops through the cage bounces off down the bins' pipes. */
    Rigs.register('popcorn_drum', function (spec) {
      var f0 = frame(spec.p, 0);
      return {
        radius: 30,
        draw: function (pen, t) {
          if (pen.eye && pen.eye[1] > 5) return;
          var roll = child(f0, [0, 0, 0], 0, 0, t * 0.7), k, j;
          for (k = 0; k < 12; k++) {
            var a = k / 12 * TAU, st = child(roll, [0, 0, 0], 0, 0, a);
            pen.part(st, 'box', [0, 3.9, 0], [k % 2 ? 0.5 : 1.3, 0.5, 11.6], k % 2 ? GOLD_DARK : HUES[k / 2], METAL);
          }
          for (j = -1; j <= 1; j++) {
            for (k = 0; k < 8; k++) {
              pen.part(child(roll, [0, 0, j * 5.4], 0, 0, k / 8 * TAU), 'box', [0, 4.1, 0], [3.5, 0.9, 1.0], GOLD, METAL);
            }
          }
          pen.part(f0, 'cyl', [0, 0, 0], [1.2, 15.0, 1.2], '#6a7488', { rx: PI / 2, m: 'metal' });
          // the corn, carried up one side and falling back
          for (k = 0; k < 46; k++) {
            var u = frac(t * 0.34 + hash(k)), z = (hash(k * 1.9) - 0.5) * 10.4, x, y;
            if (u < 0.55) { var b = -0.5 + u / 0.55 * 2.2; x = Math.sin(b) * 3.1; y = -Math.cos(b) * 3.1; }
            else { var c = (u - 0.55) / 0.45; x = 3.07 - c * 3.6; y = 0.4 + c * 1.0 - c * c * 4.2; }
            pen.part(frame([spec.p[0] + x, spec.p[1] + y, spec.p[2] + z], k), 'box', [0, 0, 0], [0.5, 0.4, 0.66], HUES[k % 6]);
          }
          for (k = 0; k < 14; k++) {
            var d = frac(t * 0.8 + hash(k * 2.3)), side = k % 2 ? 1 : -1;
            pen.part(frame([spec.p[0] + side * (1 + d * 5.4), spec.p[1] - 3.6 + d * 1.9 - d * d * 4.0, spec.p[2] + (hash(k) - 0.5) * 9], k), 'box',
                     [0, 0, 0], [0.5, 0.4, 0.66], HUES[k % 6]);
          }
        }
      };
    });

    /* The butterfall: a sheet of it over the lip of the spout, streaks running
       down the face, the froth where it lands and the rings going out across
       the lake.  People walk straight through it. */
    Rigs.register('popcorn_butterfall', function (spec) {
      var w = spec.w || 30, top = spec.p[1], foot = spec.foot, H = top - foot, x0 = spec.p[0], z0 = spec.p[2], st = {};
      return {
        radius: 60,
        update: function (dt, t, ctx) { beat(st, 'glug', t, 7, 0, ctx, 'll_popcorn_glug', [x0, foot, z0], 46, 0.6); },
        draw: function (pen, t) {
          if (pen.away([x0, foot, z0]) > 150) return;
          var k, f = frame([x0, foot, z0], 0);
          pen.part(f, 'box', [0, H / 2, 0], [w, H, 0.7], '#ffc81e', { a: 0.86 });
          pen.part(f, 'cyl', [0, H + 0.2, 0.9], [2.6, w, 2.6], '#ffd84a', { rz: PI / 2, m: 'metal' });
          for (k = 0; k < 30; k++) {
            var h = hash(k * 3.7), u = frac(t * (0.34 + h * 0.16) + hash(k * 1.3));
            var len = 3.4 + h * 5.2, y = H - u * (H + len) + len / 2, lo = Math.max(0, y - len / 2), hi = Math.min(H, y + len / 2);
            if (hi - lo < 0.3) continue;
            pen.part(f, 'box', [(k / 29 - 0.5) * (w - 1.4) + Math.sin(t * 0.8 + k) * 0.3, (lo + hi) / 2, -0.44 - h * 0.18],
                     [0.8 + h * 1.5, hi - lo, 0.26], ['#ffe88a', '#fff3b0', '#ffb400'][k % 3], { m: 'metal' });
          }
          for (k = 0; k < 16; k++) {
            var b = Math.abs(Math.sin(t * (2.4 + hash(k)) + k * 1.9)), q = 1.6 + b * 1.5;
            pen.part(f, 'sph', [(k / 15 - 0.5) * w, 0.2 + b * 0.5, -1.2 - hash(k * 2.7) * 1.4], [q, q * 0.8, q], k % 3 ? '#fff6c8' : '#ffe88a');
          }
          for (k = 0; k < 7; k++) {
            var r = frac(t * 0.16 + k / 7), d = 3 + r * 30;
            pen.part(f, 'box', [Math.sin(k * 2.6) * 5, 0.05 + k * 0.012, -3 - r * 30], [w * (0.5 + r * 0.5), 0.1, 0.9], '#fff0a0', { a: 0.55 * (1 - r) });
          }
          for (k = 0; k < 4; k++) {
            var g = frac(t * 0.12 + k / 4);
            steam(pen, [x0 - 12 + k * 8, foot + 2 + g * 8, z0 - 4], k, 6 + g * 7, 0.1 * (1 - g), '#fff3c0');
          }
        }
      };
    });

    /* The churns: a dasher in each, up and down, out of step; butter flecks. */
    Rigs.register('popcorn_churns', function (spec) {
      var pts = spec.points || [];
      return {
        radius: 30,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          for (var i = 0; i < pts.length; i++) {
            var y = Math.sin(t * 2.6 + i * 2.1), p = pts[i];
            pen.part(frame([p[0], p[1] + 3.2 + y * 1.3, p[2]], 0), 'cyl', [0, 0, 0], [0.8, 6.6, 0.8], '#e8c89a');
            pen.part(frame([p[0], p[1] + 6.6 + y * 1.3, p[2]], 0), 'cyl', [0, 0, 0], [3.0, 0.7, 0.7], '#c89a5c', { rz: PI / 2 });
            for (var k = 0; k < 4; k++) {
              var u = frac(t * 0.9 + k / 4 + i * 0.3);
              pen.part(frame([p[0] + Math.cos(k * 1.7) * (0.6 + u * 2.2), p[1] + 0.4 + u * 3 - u * u * 3.4, p[2] + Math.sin(k * 1.7) * (0.6 + u * 2.2)], k), 'box',
                       [0, 0, 0], [0.4, 0.4, 0.4], BUTTER);
            }
          }
        }
      };
    });

    /* The popping cannon.  Quiet, it smokes a little at the touch-hole.  Light
       it and the drums roll, the barrel shakes, and off it goes -- and again,
       and again, while the horde pours into the parade ground under it: a
       shell of corn climbs over the town and pops, and comes down as popcorn. */
    Rigs.register('popcorn_cannon', function (spec, ctx0) {
      var SHOTS = [1.7, 5.6, 9.5, 13.4], st = { lit: -100, heard: 0 };
      var pivot = spec.p, pitch = -0.62;
      function shell(pen, t, u, n) {
        // u seconds after it left the muzzle; where it bursts is over Main Street
        var m = spec.muzzle_p, b = spec.burst_p, RISE = 1.25, k;
        var bx = b[0] + (n - 1.5) * 26, by = b[1] + (n % 2) * 12, bz = b[2] - n * 8;
        if (u < RISE) {
          var c = u / RISE, e = 1 - (1 - c) * (1 - c);
          var p = [m[0] + (bx - m[0]) * c, m[1] + (by - m[1]) * e, m[2] + (bz - m[2]) * c];
          pen.part(frame(p, u * 7), 'box', [0, 0, 0], [3.6, 3.0, 3.6], KERNEL, { rx: u * 9, m: 'neon' });
          for (k = 1; k < 9; k++) {
            var q = Math.max(0, c - k * 0.05), qe = 1 - (1 - q) * (1 - q);
            steam(pen, [m[0] + (bx - m[0]) * q, m[1] + (by - m[1]) * qe, m[2] + (bz - m[2]) * q], k, 1.6 + k * 0.7, 0.5 - k * 0.05);
          }
          return;
        }
        var v = u - RISE;
        if (v < 0.35) pen.part(frame([bx, by, bz], 0), 'sph', [0, 0, 0], [30 * v / 0.35 + 6, 30 * v / 0.35 + 6, 30 * v / 0.35 + 6], '#fff6c0', { a: 0.75 * (1 - v / 0.35), m: 'neon' });
        if (v > 9) return;
        var open = 1 - Math.exp(-v * 3.0), fade = v > 7.5 ? 1 - (v - 7.5) / 1.5 : 1;
        for (k = 0; k < 64; k++) {
          var a = k * 2.39996, yk = 1 - 2 * (k + 0.5) / 64, rr = Math.sqrt(1 - yk * yk), R = (k % 3 ? 30 : 20) * open;
          var px = bx + Math.cos(a) * rr * R + Math.sin(v * 1.6 + k) * v * 0.5, pz = bz + Math.sin(a) * rr * R + Math.cos(v * 1.3 + k) * v * 0.5;
          var py = by + yk * R * 0.85 - Math.max(0, v - 0.4) * (4.4 + hash(k) * 3.2) - Math.max(0, v - 0.4) * v * 0.45;
          if (py < 0.5) continue;
          var sz = (2.0 + hash(k * 1.9) * 2.0) * fade;
          var f = { p: [px, py, pz], r: Rigs.rot(v * 2 + k, v * 1.4 + k, 0), s: 1 };
          pen.part(f, 'box', [0, 0, 0], [sz, sz * 0.84, sz * 0.9], k % 3 === 0 && v < 2.6 ? HUES[(k + n) % 6] : PUFF[k % 4], v < 1.2 ? GLOW : null);
          if (k % 2) pen.part(f, 'box', [sz * 0.34, sz * 0.3, sz * 0.2], [sz * 0.7, sz * 0.66, sz * 0.7], PUFF[(k + 1) % 4], v < 1.2 ? GLOW : null);
        }
      }
      return {
        radius: 260,
        event: function (kind) { if (kind === 'lure') { st.lit = Rigs.clock(); st.heard = 1; } },
        update: function (dt, t, ctx) {
          var u = t - st.lit;
          while (st.heard > 0 && st.heard < SHOTS.length && u > SHOTS[st.heard]) {
            if (ctx.sound) ctx.sound('ll_popcorn_boom', pivot, 1);      // (the first is in the lure's own sound)
            st.heard++;
          }
        },
        draw: function (pen, t) {
          var u = t - st.lit, live = u >= 0 && u < 24, k, n, kick = 0, since = 99;
          for (n = 0; n < SHOTS.length; n++) if (live && u >= SHOTS[n]) since = u - SHOTS[n];
          if (since < 3) kick = since < 0.08 ? since / 0.08 : Math.exp(-(since - 0.08) * 2.6) * Math.cos((since - 0.08) * 5);
          var shake = live && u < SHOTS[3] && (since > 1.6 || since === 99) ? 0.05 : 0;
          var base = frame([pivot[0] + Math.sin(t * 61) * shake, pivot[1] + Math.sin(t * 47) * shake, pivot[2] + Math.max(0, kick) * 1.5], PI);
          var g = child(base, [0, 0, 0], pitch - Math.max(0, kick) * 0.1, 0, 0);
          var gun = child(g, [0, 0, -Math.max(0, kick) * 2.4], 0, 0, 0);
          var turn = { rx: PI / 2, m: 'metal' };
          pen.part(gun, 'sph', [0, 0, -7.2], [7.4, 7.4, 6.4], GOLD, METAL);
          pen.part(gun, 'sph', [0, 0, -11.0], [2.6, 2.6, 2.6], GOLD_DARK, METAL);
          pen.part(gun, 'cyl', [0, 0, -2.0], [7.8, 10.4, 7.8], '#ffc23a', turn);
          for (k = 0; k < 6; k++) pen.part(gun, 'cyl', [0, 0, 4.2 + k * 2.2], [7.2 - k * 0.1, 2.2, 7.2 - k * 0.1], k % 2 ? CREAM : RED, turn);
          pen.part(gun, 'cyl', [0, 0, 17.4], [7.0, 2.4, 7.0], '#ffc23a', turn);
          pen.part(gun, 'cyl', [0, 0, 19.3], [8.8, 1.6, 8.8], GOLD, turn);
          pen.part(gun, 'cyl', [0, 0, 20.2], [5.6, 0.4, 5.6], '#1a1420', { rx: PI / 2 });
          [-7.0, 2.8, 16.0].forEach(function (z) { pen.part(gun, 'cyl', [0, 0, z], [8.3, 0.9, 8.3], GOLD_DARK, turn); });
          // popcorn still stuck in the muzzle
          for (k = 0; k < 7; k++) pen.part(gun, 'box', [Math.cos(k * 2.1) * 1.5, Math.sin(k * 2.1) * 1.5, 20.4 + (k % 2) * 0.5], [1.7, 1.6, 1.5], PUFF[k % 4], { rz: k });
          // the touch-hole: a wisp, or a fuse going
          var hole = point(gun, [0, 4.1, -5.4]), fuse = live && u < SHOTS[0] ? 1 - u / SHOTS[0] : 0;
          pen.rod(hole, [hole[0] + 0.5, hole[1] + 1.2 + fuse * 2.2, hole[2] + 0.6], 0.22, '#c8a878');
          if (live && u < SHOTS[3]) {
            for (k = 0; k < 7; k++) {
              var sp = frac(t * 3.1 + k / 7);
              pen.part(frame([hole[0] + 0.5 + Math.cos(k * 2.3) * sp * 1.7, hole[1] + 1.3 + fuse * 2.2 + sp * 1.6, hole[2] + 0.6 + Math.sin(k * 2.3) * sp * 1.7], k), 'box', [0, 0, 0],
                       [0.3, 0.3, 0.3], k % 2 ? '#fff6c0' : '#ffa02a', GLOW);
            }
          } else {
            for (k = 0; k < 3; k++) { var w = frac(t * 0.25 + k / 3); steam(pen, [hole[0] + Math.sin(t + k) * w, hole[1] + 1.4 + w * 4, hole[2]], k, 0.5 + w * 1.6, 0.3 * (1 - w)); }
          }
          if (!live) return;
          for (n = 0; n < SHOTS.length; n++) {
            var v = u - SHOTS[n];
            if (v < 0 || v > 11) continue;
            var mz = spec.muzzle_p;
            if (v < 0.16) pen.part(frame(mz, 0), 'sph', [0, 0, 0], [15, 15, 15], '#ffe27a', { m: 'neon', a: 0.9 });
            if (v < 2.6) {
              // the smoke ring, rolling off down its line
              var ring = child(frame([mz[0], mz[1] + Math.sin(0.62) * v * 15, mz[2] - Math.cos(0.62) * v * 15], PI), [0, 0, 0], pitch, 0, 0);
              for (k = 0; k < 12; k++) {
                var a2 = k / 12 * TAU, r2 = 4 + v * 5.2;
                pen.part(ring, 'sph', [Math.cos(a2) * r2, Math.sin(a2) * r2, 0], [3.4 + v * 1.5, 3.4 + v * 1.5, 3.0], '#fffaf0', { a: 0.55 * (1 - v / 2.6) });
              }
              for (k = 0; k < 8; k++) steam(pen, [mz[0] + (hash(k) - 0.5) * 12 * v, mz[1] + 1 + v * 3, mz[2] - 3 + (hash(k * 3) - 0.5) * 10 * v], k, 5 + v * 4, 0.34 * (1 - v / 2.6));
            }
            shell(pen, t, v, n);
          }
        }
      };
    });

    /* The Bijou's picture: silent, tinted, a minute round.  A title; the
       Colonel chased across town by a ball of popcorn; a kernel, close up, on
       a hot plate; the finale, with hats and canes; the end. */
    if (T && T.registerPainter) {
      var card = function (name, fn) {
        T.registerPainter(name, function (c) {
          c.fillStyle = '#241c22'; c.fillRect(0, 0, 128, 128);
          c.strokeStyle = '#e8dcc0'; c.lineWidth = 2; c.strokeRect(5, 8, 118, 112); c.strokeRect(9, 13, 110, 102);
          c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#f2e8d0';
          c.save(); c.scale(0.5, 1); fn(c); c.restore();
        });
      };
      card('popcorn_card0', function (c) {
        c.font = 'italic 700 20px Georgia, serif'; c.fillText('Kernel Pictures presents', 128, 32);
        c.font = '900 38px Georgia, serif'; c.fillText('THE MALTESE', 128, 64); c.fillText('KERNEL', 128, 98);
      });
      card('popcorn_card1', function (c) {
        c.font = 'italic 700 30px Georgia, serif'; c.fillText('"It is', 128, 44); c.fillText('getting warm', 128, 70); c.fillText('in here."', 128, 96);
      });
      card('popcorn_card2', function (c) { c.font = '900 54px Georgia, serif'; c.fillText('THE', 128, 48); c.fillText('END', 128, 88); });
    }
    Rigs.register('popcorn_movie', function (spec) {
      var W = spec.w || 40, H = spec.h || 12.4, f = frame(spec.p, spec.yaw || 0), from = spec.from_p, st = {};
      var PALE = '#f4ead0', MID = '#a89a88', DARK = '#3a3038', BLACK = '#1e181e';
      function put(pen, x, y, w, h, c, z, rz) {
        // clipped to the screen: nothing of the picture hangs off it
        var l = Math.max(-W / 2, x - w / 2), r = Math.min(W / 2, x + w / 2), b = Math.max(-H / 2, y - h / 2), u = Math.min(H / 2, y + h / 2);
        if (r - l < 0.05 || u - b < 0.05) return;
        pen.part(f, 'box', [(l + r) / 2, (b + u) / 2, z || 0.1], [r - l, u - b, 0.04], c, rz ? { m: 'neon', rz: rz } : GLOW);
      }
      function title(pen, name) { pen.part(f, 'box', [0, 0, 0.1], [W, H, 0.04], '#ffffff', { dec: name, m: 'neon' }); }
      function corn(pen, x, y, r, a, z) {
        for (var k = 0; k < 5; k++) { var b = a + k / 5 * TAU; put(pen, x + Math.cos(b) * r * 0.5, y + Math.sin(b) * r * 0.5, r, r * 0.9, k % 2 ? '#fffaf0' : PALE, (z || 0.2) + k * 0.006); }
      }
      return {
        radius: 60,
        update: function (dt, t, ctx) { beat(st, 'piano', t, 5.5, 0, ctx, 'll_popcorn_piano', spec.p, 62, 0.55); },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 200) return;
          var u = t % 60, k, x;
          if (u < 6) title(pen, 'popcorn_card0');
          else if (u < 20) {
            var v = u - 6, run = v * 9;
            put(pen, 0, 0, W, H, PALE, 0.06); put(pen, 0, -H / 2 + 1.0, W, 2.0, DARK, 0.1);
            for (k = 0; k < 9; k++) {
              x = ((k * 6 - run * 0.5) % 54 + 54) % 54 - 27;
              var bh = 3 + hash(k) * 4.5;
              put(pen, x, -H / 2 + 2 + bh / 2, 4.4, bh, MID, 0.08); put(pen, x - 0.8, -H / 2 + 2 + bh * 0.6, 0.9, 1.1, PALE, 0.09); put(pen, x + 0.9, -H / 2 + 2 + bh * 0.6, 0.9, 1.1, PALE, 0.09);
            }
            // the ball, and who is in front of it
            corn(pen, -9 + Math.sin(v * 1.7) * 2, -H / 2 + 5.2 + Math.abs(Math.sin(v * 5)) * 0.8, 6.2, -v * 4, 0.2);
            x = 8 + Math.sin(v * 1.1) * 3;
            var leg = Math.sin(v * 14), by = -H / 2 + 2.2 + Math.abs(Math.cos(v * 14)) * 0.5;
            put(pen, x - leg * 0.9, by + 0.8, 0.8, 1.7, BLACK, 0.3); put(pen, x + leg * 0.9, by + 0.8, 0.8, 1.7, BLACK, 0.31);
            put(pen, x, by + 2.7, 2.0, 2.4, DARK, 0.32); put(pen, x, by + 4.7, 1.9, 1.8, '#d8ccb0', 0.33); put(pen, x + 0.3, by + 4.4, 2.8, 0.6, '#ffffff', 0.35);
            put(pen, x, by + 6.2, 1.7, 1.4, BLACK, 0.34); put(pen, x - 0.2, by + 7.3, 0.7, 1.0, '#ffffff', 0.34);
          } else if (u < 23) title(pen, 'popcorn_card1');
          else if (u < 36) {
            var w = u - 23, heat = clamp(w / 11, 0, 1), sh = Math.sin(t * 41) * heat * 0.35;
            put(pen, 0, 0, W, H, '#cfc2a8', 0.06); put(pen, 0, -H / 2 + 1.4, W, 2.8, BLACK, 0.1);
            if (w < 11) {
              var g = 3.4 + heat * 1.3;
              put(pen, sh, -H / 2 + 2.8 + g * 0.5, g * 1.1, g, DARK, 0.2); put(pen, sh, -H / 2 + 2.8 + g * 0.54, g * 0.9, g * 0.84, '#b8a888', 0.22); put(pen, sh, -H / 2 + 3.3, g * 0.4, g * 0.3, '#ffffff', 0.24);
              put(pen, sh - 0.8, -H / 2 + 3.4 + g * 0.5, 0.5, 0.7, BLACK, 0.25); put(pen, sh + 0.8, -H / 2 + 3.4 + g * 0.5, 0.5, 0.7, BLACK, 0.25);
              for (k = 0; k < 5; k++) { var d = frac(w * 0.8 + k / 5); put(pen, sh + (k - 2) * (1 + d * 2), -H / 2 + 7 + d * 3.2, 0.3, 0.6, '#ffffff', 0.26); }
            } else if (w < 11.4) put(pen, 0, 0, W, H, '#ffffff', 0.4);
            else corn(pen, 0, -0.4, 7.4 + Math.sin(w * 6) * 0.3, 0.4, 0.2);
          } else if (u < 52) {
            var n = u - 36;
            put(pen, 0, 0, W, H, DARK, 0.06); put(pen, 0, -H / 2 + 1, W, 2, MID, 0.1);
            for (k = 0; k < 7; k++) put(pen, -W / 2 + 3 + k * 5.7, H / 2 - 1, 3.0, 2.0, k % 2 ? PALE : MID, 0.1);
            for (k = 0; k < 5; k++) {
              var px = (k - 2) * 6.6 + Math.sin(n * 2) * 2, hop = Math.abs(Math.sin(n * 4 + k)) * 0.9, py = -H / 2 + 3 + hop, kick = Math.sin(n * 4 + k) > 0 ? 1 : -1;
              put(pen, px - 0.7, py - 0.2, 0.4, 1.7, PALE, 0.2); put(pen, px + 0.7 + kick * 0.9, py + 0.5, 1.8, 0.4, PALE, 0.2);
              corn(pen, px, py + 2.4, 2.6, k + n * 0.3, 0.22); put(pen, px, py + 4.6, 1.6, 1.3, BLACK, 0.3); put(pen, px, py + 4.1, 2.6, 0.35, BLACK, 0.31);
              put(pen, px + 2.0, py + 1.6, 0.25, 3.0, '#ffffff', 0.3);
            }
          } else title(pen, 'popcorn_card2');
          // the flicker, a scratch, and the beam it comes down
          if (hash(Math.floor(t * 12)) < 0.3) put(pen, (hash(Math.floor(t * 12) * 3) - 0.5) * W, 0, 0.12, H, '#ffffff', 0.5);
          if (!from) return;
          for (k = 0; k < 6; k++) {
            var tip = point(f, [((k % 3) - 1) * W * 0.44, (k < 3 ? 1 : -1) * H * 0.42, 0.4]);
            pen.rod(from, tip, 0.5 + 0.1 * Math.sin(t * 20 + k), '#fff6dc', { a: 0.09, m: 'neon' }, 'box');
          }
          for (k = 0; k < 2; k++) {
            var reel = child(frame([from[0] + 2.2 + (k ? 1.3 : -1.3), from[1] + 1.7, from[2]], 0), [0, 0, 0], 0, 0, t * 2);
            for (var j = 0; j < 3; j++) pen.part(reel, 'box', [0, 0, 0], [2.3, 0.3, 0.66], '#c8ccd4', { rz: j * PI / 3, m: 'metal' });
          }
        }
      };
    });

    /* The one that never popped.  It thinks about it, now and then. */
    Rigs.register('popcorn_unpopped', function (spec) {
      return {
        radius: 12,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 60) return;
          var u = t % 23, shake = u > 17 && u < 20.4 ? Math.sin((u - 17) / 3.4 * PI) : 0;
          var f = child(frame(spec.p, Math.sin(t * 0.3) * 0.4), [0, 0.5 + shake * 0.06 * Math.abs(Math.sin(t * 31)), 0], 0, 0, Math.sin(t * 37) * shake * 0.2, 0.9);
          pen.part(f, 'box', [0, 0.1, 0], [0.9, 0.8, 0.7], KERNEL, METAL);
          pen.part(f, 'box', [0, 0.5, 0], [0.64, 0.34, 0.54], '#ffd25a', METAL);
          pen.part(f, 'box', [0, -0.34, 0], [0.44, 0.3, 0.4], '#fff0c8');
          if (shake > 0.05) steam(pen, [spec.p[0], spec.p[1] + 1.4 + shake, spec.p[2]], 0, 0.5 + shake * 0.5, 0.3 * shake);
        }
      };
    });

    /* A roof letting go of its popcorn: it creeps to the eaves, hangs there,
       goes, and bursts in the street. ``yaw`` is the way it falls. */
    Rigs.register('popcorn_avalanche', function (spec) {
      var CYC = 47 + hash(spec.p[0] + spec.p[2]) * 26, off = hash(spec.p[2] * 1.7) * CYC, w = spec.w || 16, drop = spec.drop || 10, st = {};
      var f = frame(spec.p, spec.yaw || 0);
      return {
        radius: 30,
        update: function (dt, t, ctx) { beat(st, 'go', t, CYC, off, ctx, 'll_popcorn_slide', spec.p, 70, 0.9); },
        draw: function (pen, t) {
          var u = (((t - off) % CYC) + CYC) % CYC, n = 12, k;
          var creep = u < CYC - 6 && u > 6 ? 0 : (u >= CYC - 6 ? (u - CYC + 6) / 6 : 1);
          for (k = 0; k < n; k++) {
            var x = (k / (n - 1) - 0.5) * (w - 2), h = hash(k * 2.9 + off), s = 2.6 + h * 1.8, late = h * 0.35;
            if (u > 6 && u < CYC - 6) {                     // it gathers again
              var g = clamp((u - 8 - h * 10) / 18, 0, 1);
              if (g > 0.02) pen.part(f, 'box', [x, s * 0.3 * g, -4.0], [s * g, s * 0.8 * g, s * g], PUFF[k % 4], { ry: h * 3 });
            } else if (u >= CYC - 6) pen.part(f, 'box', [x, s * 0.3, -4.0 + creep * creep * 4.2], [s, s * 0.8, s], PUFF[k % 4], { ry: h * 3, rx: creep * 0.3 });
            else {
              var v = u - late;
              if (v < 0) { pen.part(f, 'box', [x, s * 0.3, 0.2], [s, s * 0.8, s], PUFF[k % 4], { ry: h * 3, rx: 0.3 }); continue; }
              var fall = Math.min(drop, 2 + 24 * v * v), land = Math.sqrt(Math.max(0, drop - 2) / 24);
              if (v < land) pen.part(f, 'box', [x, s * 0.3 - fall, 1.4 + v * 2.4], [s, s * 0.8, s], PUFF[k % 4], { rx: v * 4, ry: h * 3 });
              else {
                var b = v - land;
                for (var j = 0; j < 4; j++) {
                  var a = j / 4 * TAU + h * 5, q = s * 0.42 * clamp(1.6 - b * 0.4, 0, 1);
                  if (q < 0.1) continue;
                  pen.part(f, 'box', [x + Math.cos(a) * Math.min(b, 0.7) * 5, q * 0.4 - drop + Math.max(0, 5 * b - 11 * b * b), 2.4 + Math.sin(a) * Math.min(b, 0.7) * 4], [q, q * 0.8, q],
                           PUFF[(k + j) % 4], { ry: a });
                }
                if (b < 1.2 && k % 3 === 0) steam(pen, point(f, [x, 1 - drop + b * 2, 2.4]), k, 4 + b * 4, 0.35 * (1 - b / 1.2));
              }
            }
          }
        }
      };
    });

    /* The balloon from the birthday parade: a piece of popcorn the size of a
       house in the Colonel's hat, got loose and caught by its rope. */
    Rigs.register('popcorn_balloon', function (spec) {
      var anchor = spec.p, L = spec.h || 64;
      return {
        radius: 120,
        draw: function (pen, t) {
          var sway = Math.sin(t * 0.23) * 15 + Math.sin(t * 0.61) * 4, sz = Math.cos(t * 0.19) * 11;
          var c = [anchor[0] + sway, anchor[1] + L + Math.sin(t * 0.5) * 2.4, anchor[2] + sz], k;
          var f = child(frame(c, Math.sin(t * 0.11) * 0.7), [0, 0, 0], Math.sin(t * 0.4) * 0.08, 0, -sway * 0.008);
          var lobes = [[0, 0, 0, 20], [-10, 4, 2, 15], [10.4, 3, -1, 15.6], [-5, 11, -3, 14], [6, 11.4, 2, 14.4], [-7, -7, -2, 13], [7.4, -7.4, 1, 13.4], [0, 2, 9, 13], [0, 3, -9, 13]];
          for (k = 0; k < lobes.length; k++) pen.part(f, 'sph', [lobes[k][0], lobes[k][1], lobes[k][2]], [lobes[k][3], lobes[k][3] * 0.94, lobes[k][3]], PUFF[k % 4]);
          for (k = 0; k < 3; k++) pen.part(f, 'sph', [-8 + k * 8, -2 - (k % 2) * 3, 12 - Math.abs(k - 1) * 3.4], [4.6, 3.2, 2.4], '#d8923e');
          // the hat
          pen.part(f, 'cyl', [0, 19.4, 0], [16, 1.4, 16], INK); pen.part(f, 'cyl', [0, 24.6, 0], [12.4, 10.0, 12.4], '#2a3a8a');
          pen.part(f, 'cyl', [0, 20.8, 0], [13.0, 1.6, 13.0], GOLD, METAL); pen.part(f, 'cyl', [0, 30.0, 0], [13.4, 1.2, 13.4], GOLD, METAL);
          pen.part(f, 'sph', [0, 34.0, 0], [5.4, 7.6, 5.4], '#fffdf4');
          // the rope, and the streamer on it
          var tie = point(f, [0, -13.6, 0]), mid = [(anchor[0] + tie[0]) / 2 + 1.5, (anchor[1] + tie[1]) / 2 - 2, (anchor[2] + tie[2]) / 2];
          pen.rod(anchor, mid, 0.36, '#c8a878'); pen.rod(mid, tie, 0.36, '#c8a878');
          for (k = 0; k < 9; k++) {
            var yy = Math.sin(t * 2.4 - k * 0.7) * 1.1 * (k / 8);
            pen.part(frame([mid[0] + 2.2 + k * 3.6, mid[1] + yy, mid[2] + Math.cos(t * 2 - k * 0.6) * 0.8 * (k / 8)], 0), 'box', [0, 0, 0], [3.7, 4.6, 0.2],
                     k % 2 ? CREAM : RED, k === 4 ? { dec: 'popcorn_colonel' } : null);
          }
        }
      };
    });

    /* Gulls: a whole coast's worth, a hundred miles inland, for the popcorn.
       ``mode`` 'soar' wheels them; else they walk about on ``area`` and eat. */
    Rigs.register('popcorn_gulls', function (spec, ctx) {
      var F = global.Fauna;
      if (!F) return null;
      var rig = F.Flock(spec, ctx, spec.mode === 'soar' ? { kind: 'gull', mode: 'soar', n: spec.n || 7, r: spec.r || 70 } :
        { kind: 'gull', n: spec.n || 7, area: spec.area, y: spec.p[1], alt: 20, r: 26, shy: 12, restless: 0.04 });
      rig.blocks = true;
      return rig;
    });
    Rigs.register('popcorn_crows', function (spec, ctx) {
      var F = global.Fauna;
      if (!F) return null;
      var rig = F.Flock(spec, ctx, { kind: 'crow', perches: spec.points, n: spec.n || 5, r: 24, alt: 12, shy: 16, restless: 0.05 });
      rig.blocks = true;
      return rig;
    });

    /* Strings of bulbs from one thing to another: ``runs`` [xa, za, xb, zb] at
       the rig's own height, sagging ``sag`` in the middle. */
    Rigs.register('popcorn_bulbs', function (spec) {
      var runs = spec.runs || [], y = spec.p[1], sag = spec.sag || 2.4, COL = ['#fff2b0', '#ff6a5a', '#fff2b0', '#7ad8ff'];
      return {
        radius: spec.reach || 110,
        draw: function (pen, t) {
          for (var r = 0; r < runs.length; r++) {
            var a = runs[r], n = Math.max(4, Math.round(Math.hypot(a[2] - a[0], a[3] - a[1]) / 3.2)), last = null;
            for (var i = 0; i <= n; i++) {
              var u = i / n, bow = Math.sin(u * PI), p = [a[0] + (a[2] - a[0]) * u, y - bow * sag, a[1] + (a[3] - a[1]) * u + Math.sin(t * 0.9 + r) * bow * 0.35];
              if (last && pen.near) pen.rod(last, p, 0.09, '#3a3038', null, 'box');
              last = p;
              if (i === 0 || i === n) continue;
              var on = Math.sin(t * 2.2 + i * 2.1 + r * 1.3) > -0.72;
              pen.part(frame([p[0], p[1] - 0.45, p[2]], 0), 'box', [0, 0, 0], [0.5, 0.62, 0.5], on ? COL[(i + r) % 4] : '#8a7a5a', on ? GLOW : null);
            }
          }
        }
      };
    });

    /* Lamps running round an edge: the Bijou's marquee.  ``w`` by ``d``. */
    Rigs.register('popcorn_chase', function (spec) {
      var w = spec.w || 24, h = spec.h || 4, f = frame(spec.p, spec.yaw || 0), n = Math.round(2 * (w + h) / 1.5);
      return {
        radius: w,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var u = i / n * 2 * (w + h), x, y;
            if (u < w) { x = -w / 2 + u; y = h / 2; } else if (u < w + h) { x = w / 2; y = h / 2 - (u - w); }
            else if (u < 2 * w + h) { x = w / 2 - (u - w - h); y = -h / 2; } else { x = -w / 2; y = -h / 2 + (u - 2 * w - h); }
            var on = (i + Math.floor(t * 7)) % 4 < 2;
            pen.part(f, 'box', [x, y, 0], [0.55, 0.55, 0.4], on ? '#fff6c0' : '#a86a2a', on ? GLOW : null);
          }
        }
      };
    });

    /* Steam whistles: three in a row, each its own length and its own note. */
    Rigs.register('popcorn_whistles', function (spec) {
      var pts = spec.points || [], st = { at: -100 };
      return {
        radius: 50,
        event: function (kind) { if (kind === 'wave' || kind === 'cleared') st.at = Rigs.clock(); },
        update: function (dt, t, ctx) {
          beat(st, 'w', t, 52, 0, ctx, 'll_popcorn_whistle', pts[0] || spec.p, 130, 0.8);
          if (st.at > 0 && t - st.at < 0.1 && ctx.sound && st.told !== st.at) { st.told = st.at; if (near(ctx, spec.p, 260)) ctx.sound('ll_popcorn_whistle', spec.p, 0.9); }
        },
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var u = Math.min(t % 52, t - st.at) - i * 0.38;
            if (u < 0 || u > 2.6) continue;
            for (var k = 0; k < 7; k++) {
              var v = clamp(u * 1.4 - k * 0.12, 0, 1.6);
              if (v <= 0) continue;
              steam(pen, [pts[i][0] + Math.sin(k * 2 + t) * v * 0.8, pts[i][1] + v * 9, pts[i][2] + v * 1.2], k, 1.2 + v * 3.6, 0.5 * (1 - v / 1.6) * (1 - u / 2.6));
            }
          }
        }
      };
    });

    /* The stacks, which have never smoked anything but popcorn. */
    Rigs.register('popcorn_stacks', function (spec) {
      var pts = spec.points || [];
      return {
        radius: 140,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            for (var k = 0; k < 6; k++) {
              var u = frac(t * 0.085 + k / 6 + i * 0.31), s = 5 + u * 13;
              steam(pen, [pts[i][0] + u * 17 + Math.sin(u * 7 + i) * 2, pts[i][1] + 2 + u * 25, pts[i][2] + u * 7], k + i, s, 0.5 * (1 - u) * Math.min(1, u * 8));
            }
            for (k = 0; k < 4; k++) {
              var v = frac(t * 0.3 + hash(k + i * 5)), a = hash(k * 2.1 + i) * TAU;
              popped(pen, [pts[i][0] + Math.cos(a) * v * 10, pts[i][1] + 1 + v * 24 - v * v * 31, pts[i][2] + Math.sin(a) * v * 10], 1.9, t * 2 + k, k);
            }
          }
        }
      };
    });

    /* The mountain is not finished.  Every half minute or so it coughs: a
       fountain of popcorn out of the stump of the west tower, as high as the
       Colonel's knees.  A fuel drum going up sets it off as well. */
    Rigs.register('popcorn_geyser', function (spec) {
      var CYC = spec.every || 31, st = { at: -100 }, p = spec.p, R = spec.r || 26, UP = spec.up || 40;
      return {
        radius: 90,
        event: function (kind, msg) { if (kind === 'blast' || kind === 'roar') st.at = Rigs.clock(); },
        update: function (dt, t, ctx) { beat(st, 'g', t, CYC, 0, ctx, 'll_popcorn_pops', p, 150, 1); },
        draw: function (pen, t) {
          var u = Math.min(t % CYC, t - st.at);
          if (u > 7) {
            for (var q = 0; q < 3; q++) { var g = frac(t * 0.15 + q / 3); steam(pen, [p[0] + Math.sin(q * 3) * 4, p[1] + g * 9, p[2] + Math.cos(q * 2) * 4], q, 3 + g * 6, 0.22 * (1 - g)); }
            return;
          }
          for (var k = 0; k < 70; k++) {
            var v = u - hash(k * 1.1) * 3.2;
            if (v < 0) continue;
            var T1 = 2.5, a = hash(k * 2.3) * TAU, r = (0.25 + hash(k * 3.7)) * R * 0.8, c = v / T1;
            if (c > 1.35) continue;
            var y = p[1] + UP * (0.5 + 0.5 * hash(k * 5.1)) * 4 * (c * 0.52 - c * c * 0.52);
            if (c > 0.5 && y < p[1] - 6) continue;
            popped(pen, [p[0] + Math.cos(a) * r * c, y, p[2] + Math.sin(a) * r * c], 2.4 + hash(k) * 2.2, v * 4 + k, k);
          }
          if (u < 3.4) for (k = 0; k < 5; k++) { var w = frac(u * 0.9 + k / 5); steam(pen, [p[0] + Math.sin(k * 2.2) * 4, p[1] + w * 22, p[2] + Math.cos(k * 1.9) * 4], k, 6 + w * 12, 0.36 * (1 - w) * (1 - u / 3.4)); }
        }
      };
    });

    /* The engine at the crossing, still in steam. */
    Rigs.register('popcorn_engine', function (spec) {
      var stack = spec.p, low = spec.cyl_p || spec.p;
      return {
        radius: 50,
        draw: function (pen, t) {
          for (var k = 0; k < 6; k++) {
            var puff = Math.floor(t * 1.1) - k, u = (t * 1.1 - puff) / 6;
            steam(pen, [stack[0] + u * 12 + Math.sin(puff * 1.9) * 1.2, stack[1] + u * 17, stack[2] + Math.cos(puff) * 1.4], puff, 2.2 + u * 7, 0.55 * (1 - u));
          }
          for (k = 0; k < 4; k++) {
            var v = frac(t * 0.5 + k / 4), side = k % 2 ? 1 : -1;
            steam(pen, [low[0] - v * 1.5, low[1] + v * 1.2, low[2] + side * (3.6 + v * 6)], k, 1 + v * 3.6, 0.34 * (1 - v));
          }
        }
      };
    });

    /* Corn on hot iron: it sits, it fidgets, it jumps, and it goes.  One
       little crowd of it at each of ``points``, ``w`` by ``d``. */
    Rigs.register('popcorn_jumpers', function (spec) {
      var pts = spec.points || [], w = spec.w || 5, d = spec.d || 1.8, n = spec.n || 7, st = {};
      return {
        radius: spec.reach || 20,
        update: function (dt, t, ctx) { for (var i = 0; i < pts.length; i++) beat(st, i, t, 2.3, i * 0.7, ctx, 'll_popcorn_pop', pts[i], 26, 0.5); },
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            if (pen.away(pts[i]) > 90) continue;
            for (var k = 0; k < n; k++) {
              var cyc = 2.3 + hash(k + i * 9) * 2.6, lap = Math.floor(t / cyc + hash(k * 3 + i)), u = frac(t / cyc + hash(k * 3 + i));
              var x = (hash(lap * 1.7 + k) - 0.5) * w, z = (hash(lap * 2.9 + k) - 0.5) * d, p = pts[i];
              if (u < 0.62) {
                var hop = Math.abs(Math.sin(u * 34 + k)) * u * u * 1.5;
                pen.part(frame([p[0] + x, p[1] + 0.16 + hop, p[2] + z], k + u * 8), 'box', [0, 0, 0], [0.42, 0.32, 0.5], KERNEL);
              } else {
                var v = (u - 0.62) / 0.38, a = hash(lap + k * 7) * TAU;
                popped(pen, [p[0] + x + Math.cos(a) * v * 1.9, p[1] + 0.4 + v * 4.6 - v * v * 4.6, p[2] + z + Math.sin(a) * v * 0.8], 0.95, v * 7, k);
              }
            }
          }
        }
      };
    });

    /* The bags: four on the bench, blown up by turns.  Three are sealed and go
       along; the fourth has never once been switched off in time. */
    Rigs.register('popcorn_bags', function (spec) {
      var pts = spec.points || [], CYC = 8, st = {};
      return {
        radius: 30,
        update: function (dt, t, ctx) { beat(st, 'bang', t, CYC, 6.1 + (pts.length - 1) * 2, ctx, 'll_popcorn_bag', pts[pts.length - 1], 40, 0.8); },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          for (var i = 0; i < pts.length; i++) {
            var u = (((t - i * 2) % CYC) + CYC) % CYC, p = pts[i], bad = i === pts.length - 1, k;
            var full = u < 6 ? ease(u / 5.4) : 1, w = 0.9 + full * 2.5 + (bad && u > 5 ? (u - 5) * 1.5 : 0), h = 1.4 + full * 3.0;
            if (bad && u > 6.1) {
              for (k = 0; k < 12; k++) {
                var v = u - 6.1, a = k / 12 * TAU;
                if (v > 1.3) break;
                pen.part(frame([p[0] + Math.cos(a) * v * 8, p[1] + 2 + Math.sin(k * 2.3) * v * 4 + 3 * v - 6 * v * v, p[2] + Math.sin(a) * v * 6], k), 'box', [0, 0, 0], [0.9, 0.1, 0.7], k % 2 ? RED : CREAM, { rx: v * 9 });
              }
              continue;
            }
            var lift = u > 6.6 ? (u - 6.6) / 1.4 : 0, f = frame([p[0], p[1] + lift * lift * 0.5, p[2] + ease(lift) * 2.4], Math.sin(t * 9) * 0.03 * full);
            pen.part(f, 'box', [0, h / 2, 0], [w, h, w * 0.7], CREAM, { dec: 'popcorn_stripes', dw: 1 });
            pen.part(f, 'box', [0, h + 0.2, 0], [w * (u > 6 ? 0.9 : 0.5), 0.5, 0.4], u > 6 ? RED : CREAM);
          }
        }
      };
    });

    /* The taffy hooks: two arms going round each other, a rope of pink between
       them folding and folding. */
    Rigs.register('popcorn_taffy', function (spec) {
      var f = frame(spec.p, spec.yaw || 0);
      return {
        radius: 20,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          var a = t * 1.5, hooks = [], k;
          for (k = 0; k < 2; k++) {
            var c = child(f, [k ? 1.6 : -1.6, 0, 0], 0, 0, k ? -a : a + 0.8);
            pen.part(c, 'box', [0, 0, 0], [0.8, 5.2, 0.6], '#aab2c0', METAL);
            pen.part(c, 'cyl', [0, 0, -0.5], [1.4, 1.0, 1.4], GOLD, { rx: PI / 2, m: 'metal' });
            hooks.push(point(c, [0, 2.4, 0.9]), point(c, [0, -2.4, 0.9]));
          }
          [[0, 2], [2, 1], [1, 3], [3, 0]].forEach(function (e, i) {
            var p = hooks[e[0]], q = hooks[e[1]], m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - 0.9 - Math.sin(t * 3 + i) * 0.3, (p[2] + q[2]) / 2];
            pen.rod(p, m, 0.95, i % 2 ? '#ff9ab8' : '#ffc0d0', METAL); pen.rod(m, q, 0.95, i % 2 ? '#ffc0d0' : '#ff9ab8', METAL);
          });
          for (k = 0; k < 4; k++) pen.part(frame(hooks[k], 0), 'sph', [0, 0, 0], [1.2, 1.2, 1.2], '#ffb0c4', METAL);
        }
      };
    });

    /* The whisk on the mill, thirty feet of it, going round with a tail of
       caramel that never quite falls off. */
    Rigs.register('popcorn_whisk', function (spec) {
      var f = frame(spec.p, 0);
      return {
        radius: 50,
        draw: function (pen, t) {
          var g = child(f, [0, 0, 0], Math.sin(t * 0.4) * 0.03, t * 1.1, 0), k, j;
          pen.part(g, 'cyl', [0, 3.4, 0], [3.0, 7.0, 3.0], RED, METAL);
          pen.part(g, 'cyl', [0, 7.2, 0], [3.8, 1.0, 3.8], GOLD, METAL);
          for (k = 0; k < 5; k++) {
            var w = child(g, [0, 0, 0], 0, k / 5 * PI, 0), last = null;
            for (j = 0; j <= 12; j++) {
              var u = j / 12 * 2 - 1, r = (1 - Math.pow(Math.abs(u), 2.6)) , y = 7.4 + r * 21, x = u < 0 ? -1 : 1;
              var xx = x * (1.0 + 7.4 * Math.sin(Math.min(1, r * 1.02) * PI * 0.72) * (Math.abs(u) > 0.001 ? 1 : 0)) * (Math.abs(u) < 0.09 ? 0 : 1);
              var p = point(w, [xx, y, 0]);
              if (last) pen.rod(last, p, 0.5, '#dfe5ee', METAL);
              last = p;
            }
          }
          for (k = 0; k < 7; k++) {
            var a = -k * 0.34, d = 8 + Math.sin(k + t) * 0.6, yy = 20 - k * 0.9 - Math.sin(t * 2 + k) * 0.4;
            pen.part(child(g, [Math.cos(a) * d, yy, Math.sin(a) * d], 0, -a, 0), 'box', [0, 0, 0], [1.1, 1.3 - k * 0.12, 3.2], k % 2 ? '#d0822c' : '#eaa548', METAL);
          }
        }
      };
    });

    /* The dipping house: apples on sticks riding a rail round the vat, green
       until they have been through it. */
    Rigs.register('popcorn_apples', function (spec) {
      var rx = spec.rx || 13, rz = spec.rz || 7, n = spec.n || 11, p0 = spec.p, dip = spec.dip || 4.6;
      return {
        radius: 30,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 120) return;
          var k, last = null;
          for (k = 0; k <= 24; k++) {
            var b = k / 24 * TAU, q = [p0[0] + Math.cos(b) * rx, p0[1], p0[2] + Math.sin(b) * rz];
            if (last) pen.rod(last, q, 0.3, '#5a6a8a', METAL, 'box');
            last = q;
          }
          for (k = 0; k < n; k++) {
            var u = frac(k / n + t * 0.03), a = u * TAU, over = Math.exp(-Math.pow((u - 0.5) / 0.09, 2));
            // the rail's far end swings in over the vat and lets them down
            var x = p0[0] + Math.cos(a) * rx * (1 - over * 0.72), z = p0[2] + Math.sin(a) * rz, y = p0[1] - 1.2 - over * dip;
            var done = u > 0.5;
            pen.rod([p0[0] + Math.cos(a) * rx, p0[1], z], [x, y + 0.6, z], 0.12, '#8a94a8');
            var f = frame([x, y, z], t * 0.8 + k);
            pen.part(f, 'box', [0, 0, 0], [0.3, 2.0, 0.3], '#e8c89a');
            pen.part(f, 'box', [0, -1.7, 0], [1.9, 1.8, 1.9], done ? '#d8201c' : '#8ac83a', done ? METAL : null);
            pen.part(f, 'box', [0, -1.7, 0], [2.2, 1.2, 1.3], done ? '#e8302a' : '#9ad84a', done ? METAL : null);
            if (done && u < 0.62) pen.part(f, 'box', [0, -3.0 - frac(t * 1.4 + k) * 1.2, 0], [0.3, 0.6, 0.3], '#d8201c', METAL);
          }
        }
      };
    });

    /* The shaker light: two arms of light going round, and every so often the
       whole thing gives itself a shake. */
    Rigs.register('popcorn_shaker', function (spec) {
      var p = spec.p, cap = spec.cap_p || p;
      return {
        radius: 190,
        draw: function (pen, t) {
          var f = frame(p, t * 0.45), k, s;
          for (s = -1; s <= 1; s += 2) {
            for (k = 0; k < 3; k++) {
              pen.part(f, 'box', [0, -k * 0.3, s * (17 + k * 32)], [3 + k * 7, 2.6 + k * 4.4, 34], '#fff4c4', { a: 0.17 - k * 0.05, m: 'neon' });
            }
          }
          pen.part(f, 'box', [0, 0, 0], [5.4, 3.0, 1.2], '#fffbe6', GLOW);
          var u = t % 29;
          if (u > 9) return;
          for (k = 0; k < 44; k++) {
            var v = u - hash(k * 1.3) * 5;
            if (v < 0 || v > 3.4) continue;
            var a = hash(k * 2.9) * TAU, r = 4 + v * 6.5;
            pen.part(frame([cap[0] + Math.cos(a) * r, cap[1] + 2.5 * v - 5.2 * v * v, cap[2] + Math.sin(a) * r], k), 'box', [0, 0, 0], [0.9, 0.9, 0.9], k % 4 ? '#ffffff' : '#ffe0ea', { rx: v * 3 });
          }
        }
      };
    });

    /* Flags, flying to the north-east: the company's stripes and its corn. */
    Rigs.register('popcorn_flags', function (spec) {
      var pts = spec.points || [], w = spec.w || 9, h = spec.h || 5.4, COL = [[RED, CREAM], [BUTTER, RED], ['#2a7ad8', CREAM], ['#2fae4a', BUTTER]];
      return {
        radius: spec.reach || 110,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], n = 7, c = COL[i % 4];
            if (pen.away(p) > 460) continue;
            for (var k = 0; k < n; k++) {
              var u = (k + 0.5) / n, lag = Math.sin(t * 5.2 - k * 0.95 + i * 1.7) * u;
              pen.part(frame([p[0] + 0.5 + u * w * 0.94, p[1] - h / 2 - u * 0.5 + lag * 0.28, p[2] + u * w * 0.24 + lag * 1.15], -0.25 + Math.cos(t * 5.2 - k * 0.95 + i * 1.7) * 0.55 * u), 'box',
                       [0, 0, 0], [w / n + 0.14, h, 0.16], c[k % 2]);
            }
          }
        }
      };
    });

    /* The level crossing: two lamps a side, turn and turn about, and its bell. */
    Rigs.register('popcorn_crossing', function (spec) {
      var pts = spec.points || [], st = {};
      return {
        radius: 60,
        update: function (dt, t, ctx) { beat(st, 'd', t, 1.7, 0, ctx, 'll_popcorn_ding', spec.p, 52, 0.45); },
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            for (var s = -1; s <= 1; s += 2) {
              var on = (Math.floor(t * 1.7) % 2 ? 1 : -1) === s, z = i % 2 ? 1 : -1;
              pen.part(frame([pts[i][0] + s * 1.25, pts[i][1], pts[i][2]], 0), 'box', [0, 0, 0], [1.0, 1.0, 1.1], on ? '#ff4a3a' : '#5a1a1a', on ? GLOW : null);
            }
          }
        }
      };
    });

    /* The scarecrow in the maze: a sack, a hat and a pair of works overalls;
       he turns to look at whoever is nearest, when they are not looking. */
    Rigs.register('popcorn_scarecrow', function (spec) {
      var st = { yaw: spec.yaw || 0 };
      return {
        radius: 20, blocks: true,
        update: function (dt, t, ctx) {
          var ps = ctx.players ? ctx.players() : [], best = null, bd = 40;
          for (var i = 0; i < ps.length; i++) { var d = ps[i].pos ? Math.hypot(ps[i].pos[0] - spec.p[0], ps[i].pos[2] - spec.p[2]) : 99; if (d < bd) { bd = d; best = ps[i].pos; } }
          if (best) st.yaw = Rigs.approachAngle(st.yaw, Math.atan2(best[0] - spec.p[0], best[2] - spec.p[2]), 0.9, dt);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, st.yaw), sway = Math.sin(t * 0.8) * 0.05;
          pen.part(f, 'box', [0, 4.2, 0], [0.5, 8.4, 0.5], '#7a5335');
          var g = child(f, [0, 6.4, 0], 0, 0, sway);
          pen.part(g, 'box', [0, 1.2, 0], [9.4, 0.45, 0.45], '#7a5335');
          pen.part(g, 'box', [0, -0.2, 0], [2.6, 3.4, 1.4], '#3a6ac8'); pen.part(g, 'box', [0, 1.1, 0], [6.2, 1.1, 1.2], CREAM, { dec: 'popcorn_stripes', dw: 1 });
          pen.part(g, 'box', [-0.7, -2.6, 0], [1.0, 1.8, 1.2], '#3a6ac8'); pen.part(g, 'box', [0.7, -2.6, 0], [1.0, 1.8, 1.2], '#3a6ac8');
          for (var s = -1; s <= 1; s += 2) for (var k = 0; k < 3; k++) pen.part(g, 'box', [s * 3.7, 1.0 - k * 0.5, 0], [1.4, 0.16, 0.2], '#ecc868', { rz: s * (k - 1) * 0.5 });
          var h = child(g, [0, 2.0, 0], Math.sin(t * 0.6) * 0.06, 0, Math.sin(t * 0.9) * 0.07);
          pen.part(h, 'box', [0, 0.9, 0], [1.8, 1.8, 1.7], '#e2bc58'); pen.part(h, 'box', [0, 1.9, 0], [3.4, 0.25, 3.2], '#c8a050'); pen.part(h, 'box', [0, 2.5, 0], [1.7, 1.2, 1.6], '#c8a050');
          pen.part(h, 'box', [-0.4, 1.05, 0.88], [0.3, 0.3, 0.08], INK); pen.part(h, 'box', [0.4, 1.05, 0.88], [0.3, 0.3, 0.08], INK); pen.part(h, 'box', [0, 0.45, 0.88], [0.9, 0.14, 0.08], INK);
        }
      };
    });

    /* The few who have not noticed, or will not be told: the town band, still
       playing; a couple at the pictures; a guest who asked not to be disturbed
       and one in the bath; the engine driver; the museum's guard; a fan in the
       stand.  Faceless mannequins, every one. */
    Rigs.register('popcorn_folk', function (spec) {
      var role = spec.role, f0 = frame(spec.p, spec.yaw || 0), seed = spec.seed || 1, st = {};
      function bucket(pen, h) {
        pen.part(h, 'box', [0, -0.1, 0.5], [1.1, 1.3, 1.1], CREAM, { dec: 'popcorn_stripes', dw: 1 });
        pen.part(h, 'box', [0, 0.65, 0.5], [1.15, 0.4, 1.15], PUFF[0]);
      }
      return {
        radius: 14,
        update: function (dt, t, ctx) {
          if (role === 'tuba') beat(st, 'band', t, 3.68, 0, ctx, 'll_popcorn_band', spec.p, 74, 0.7);
        },
        draw: function (pen, t) {
          var M = global.Mannequin, F = global.LastLightFolk;
          if (!M || !F || pen.away(spec.p) > 190) return;
          var o, f = f0, pulse = t * TAU / 0.92;                      // the band's beat
          if (role === 'tuba') {
            o = M.merge(M.idle(t, seed), { t: t, hat: 'peaked', hatColour: RED, aimL: [0.5, 1.1, 0.95], aimR: [-0.4, 0.8, 1.0], bob: Math.max(0, Math.sin(pulse)) * 0.12, lean: -0.06 });
            o.kit = [function (pen2, body, fr) {
              var g = child(fr.trunk, [0.25, 1.1, 0.95], 0, 0, 0.12);
              pen2.part(g, 'torus', [0, 0, 0], [2.3, 2.0, 2.3], GOLD, { rx: PI / 2, m: 'metal' });
              pen2.part(g, 'cyl', [0.9, 1.3, 0], [0.5, 2.6, 0.5], GOLD, METAL);
              pen2.part(g, 'cone', [0.9, 3.0, 0], [2.5, 1.5, 2.5], GOLD, { rx: PI, m: 'metal' });
              var toot = Math.max(0, Math.sin(pulse));
              if (toot > 0.5) popped(pen2, point(g, [0.9 + Math.sin(t) * 0.3, 3.6 + toot * 1.2, 0]), 0.7, t * 4, 1);
            }];
          } else if (role === 'drum') {
            var hit = Math.sin(pulse * 2);
            o = M.merge(M.idle(t, seed), { t: t, hat: 'peaked', hatColour: RED, aimL: [0.5, 0.95 + Math.max(0, hit) * 0.8, 1.15], aimR: [-0.5, 0.95 + Math.max(0, -hit) * 0.8, 1.15] });
            o.kit = [function (pen2, body, fr) {
              var d = child(fr.trunk, [0, 0.35, 1.25], 0, 0, 0);
              pen2.part(d, 'cyl', [0, 0, 0], [2.5, 1.3, 2.5], CREAM, { dec: 'popcorn_stripes', dw: 1 });
              pen2.part(d, 'cyl', [0, 0.7, 0], [2.6, 0.16, 2.6], GOLD, METAL);
            }];
            o.hold = function (pen2, h) { pen2.part(h, 'box', [0, 0.1, 0.6], [0.12, 0.12, 1.3], '#e8c89a'); };
            o.holdL = function (pen2, h) { pen2.part(h, 'box', [0, 0.1, 0.6], [0.12, 0.12, 1.3], '#e8c89a'); };
          } else if (role === 'cornet') {
            o = M.merge(M.idle(t, seed), { t: t, hat: 'peaked', hatColour: RED, aimL: [0.25, 2.1, 1.1], aimR: [-0.25, 2.15, 1.1], nod: -0.1 + Math.sin(pulse) * 0.06, sway: Math.sin(pulse / 2) * 0.05 });
            o.hold = function (pen2, h) {
              pen2.part(h, 'cyl', [0.25, 0.15, 0.5], [0.24, 1.7, 0.24], GOLD, { rx: PI / 2, m: 'metal' });
              pen2.part(h, 'cone', [0.25, 0.15, 1.5], [1.1, 0.7, 1.1], GOLD, { rx: -PI / 2, m: 'metal' });
            };
          } else if (role === 'leader') {
            var b = Math.sin(pulse), c = Math.cos(pulse);
            o = M.merge(M.idle(t, seed), { t: t, hat: 'tophat', hatColour: INK, band: RED, aimR: [-1.1 - c * 0.5, 2.0 + b * 0.5, 1.0], aimL: [1.1 + c * 0.4, 1.9 + b * 0.4, 1.0], kit: ['tie'] });
            o.hold = function (pen2, h) { pen2.part(h, 'box', [0, 0.35, 0.7], [0.1, 0.1, 1.5], '#ffffff', { rx: -0.3 }); };
          } else if (role === 'viewer') {
            var eat = Math.max(0, Math.sin(t * 1.3 + seed * 2));
            o = { t: t, sit: 'chair', seat: 1.4, hat: seed % 2 ? 'boater' : 'sunhat', nod: 0.05 - eat * 0.08, aimL: [0.35, 0.7, 1.0], aimR: [-0.2, 0.8 + eat * 1.5, 0.95 - eat * 0.25], bob: 0 };
            o.holdL = bucket;
            if (eat > 0.3) o.hold = function (pen2, h) { pen2.part(h, 'box', [0.1, 0.2, 0.2], [0.35, 0.32, 0.35], PUFF[0]); };
          } else if (role === 'sleeper') {
            // flat on their back under the quilt, and not to be disturbed
            f = child(f0, [0, 0, 0], -PI / 2, 0, 0);
            o = { t: t, la: 0.08, ra: 0.08, lx: 0.12, rx: 0.12, hat: 'beanie', hatColour: RED };
            pen.part(f0, 'box', [0, 0.3 + Math.sin(t * 1.1) * 0.06, -1.5], [3.3, 1.1, 3.6], '#1e9a94');
            for (var z = 0; z < 3; z++) {
              var u = frac(t * 0.22 + z / 3), zp = [spec.p[0] + 1.2 + u * 2.4 + Math.sin(u * 7) * 0.4, spec.p[1] + 2.2 + u * 4.4, spec.p[2] + (spec.head || 0) * 4], zs = 0.5 + u * 0.8, zf = frame(zp, spec.yaw || 0);
              [[0, 0.5, 1, 0], [0, 0, 1.3, 0.85], [0, -0.5, 1, 0]].forEach(function (b2) { pen.part(zf, 'box', [b2[0], b2[1] * zs, 0], [b2[2] * zs, 0.2 * zs, 0.14], '#ffffff', { rz: b2[3], a: 1 - u }); });
            }
          } else if (role === 'bather') {
            var rub = Math.sin(t * 3.2);
            o = { t: t, sit: 'ground', aimR: [0.3 + rub * 0.5, 2.5, 0.5], aimL: [0.9, 0.6, 0.6], nod: 0.1, hat: function (pen2, top) {
              pen2.part(top, 'sph', [0, 0.05, 0], [1.9, 1.1, 1.8], '#7ad8f2'); pen2.part(top, 'box', [0, 0.1, 0.88], [1.2, 0.5, 0.14], '#fffaf0'); } };
            o.hold = function (pen2, h) { pen2.part(h, 'box', [0, 0.1, 0.2], [0.3, 0.3, 2.0], '#e8c89a'); pen2.part(h, 'box', [0, 0.1, 1.1], [0.6, 0.5, 0.8], '#ffffff'); };
          } else if (role === 'driver') {
            o = M.merge(M.idle(t, seed), { t: t, hat: 'peaked', hatColour: '#2a5ab8', kit: [{ k: 'neckerchief', c: RED }], aimL: [1.2, 0.7, 0.5] });
            if (t % 9 < 4) o = M.merge(o, M.wave(t, -1));
          } else if (role === 'guard') {
            o = M.merge(M.idle(t * 0.5, seed), { t: t, hat: 'peaked', hatColour: '#3a2a5a', nod: 0.42 + Math.sin(t * 0.9) * 0.06, la: 0.1, ra: 0.1 });
          } else if (role === 'vendor') {
            o = M.merge(M.talk(t, seed, 1), { t: t, hat: 'boater', band: RED, kit: ['apron', 'tie'] });
            o.holdL = bucket; o.aimL = [0.6, 1.2, 1.0];
          } else {
            o = M.merge(M.cheer(t, seed), { t: t, hat: 'cap', hatColour: RED });
            o.hold = function (pen2, h) { pen2.part(h, 'box', [0, 0.9, 0.1], [1.3, 1.9, 0.5], BUTTER); pen2.part(h, 'box', [0.1, 2.3, 0.1], [0.45, 1.3, 0.5], BUTTER); };
          }
          F.person(pen, f, o);
        }
      };
    });

    /* It is snowing popcorn.  The pieces belong to the sky, not to whoever is
       looking: walk about and they fall past you where they were falling.
       ``grid`` is the height of whatever is over each square of the place, a
       letter for every two units, so none of it comes down indoors. */
    Rigs.register('popcorn_snow', function (spec) {
      var grid = spec.grid || '', nx = spec.n || 1, cell = spec.cell || 8, x0 = spec.x0, z0 = spec.z0;
      var N = 130, W = 92, H = 62, KEY = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ', over = [];
      for (var i = 0; i < grid.length; i++) over.push(KEY.indexOf(grid.charAt(i)) * 2);
      function roof(x, z) {
        var i = Math.floor((x - x0) / cell), j = Math.floor((z - z0) / cell);
        return i < 0 || j < 0 || i >= nx || j >= nx ? 0 : over[j * nx + i] || 0;
      }
      return {
        radius: 4000,
        draw: function (pen, t) {
          var e = pen.eye;
          if (!e) return;
          for (var k = 0; k < N; k++) {
            var h1 = hash(k * 1.17), h2 = hash(k * 2.31), h3 = hash(k * 3.77), v = 4.6 + h1 * 4.2;
            var x = h2 * W + t * 1.5 + Math.sin(t * 0.7 + k) * 1.6 - e[0], z = h3 * W + t * 0.8 + Math.cos(t * 0.6 + k * 1.3) * 1.6 - e[2], y = h1 * 31 * H - t * v - e[1];
            x = e[0] + x - Math.floor(x / W + 0.5) * W; z = e[2] + z - Math.floor(z / W + 0.5) * W; y = e[1] + y - Math.floor(y / H + 0.5) * H;
            if (y < roof(x, z) + 0.3) continue;
            var d = Math.hypot(x - e[0], y - e[1], z - e[2]);
            if (d < 2.4) continue;
            var s = 0.5 + h3 * 0.55, f = { p: [x, y, z], r: Rigs.rot(t * (0.8 + h1) + k, t * (0.6 + h2) + k, 0), s: 1 };
            pen.part(f, 'box', [0, 0, 0], [s, s * 0.8, s * 0.86], PUFF[k % 4]);
            if (d < 34) pen.part(f, 'box', [s * 0.3, s * 0.3, s * 0.1], [s * 0.72, s * 0.66, s * 0.74], PUFF[(k + 3) % 4]);
          }
        }
      };
    });
  }

  // ============================================================== what they wear
  var Z = global.Zombies;
  if (Z && Z.wardrobe) {
    if (T && T.registerPainter) {
      T.registerPainter('popcorn_ticking', function (c) {
        for (var i = 0; i < 8; i++) { c.fillStyle = i % 2 ? '#fff6e4' : '#dc342c'; c.fillRect(i * 16, 0, 16, 128); }
      });
      T.registerPainter('popcorn_dots', function (c) {
        c.clearRect(0, 0, 128, 128);
        var cols = ['#e8322e', '#ffd21f', '#2fae4a', '#2a7ad8', '#f58a1f'];
        for (var i = 0; i < 16; i++) { c.fillStyle = cols[(i * 3) % 5]; c.beginPath(); c.arc(16 + (i % 4) * 32, 16 + Math.floor(i / 4) * 32 + (i % 2) * 4, 9, 0, TAU); c.fill(); }
      });
    }
    var D = Z.dress, CLASSIC = D.CLASSIC;
    var shirt = D.shirt, pants = D.pants, hat = D.hat, hair = D.hair;
    Z.wardrobe('popcorn', [
      CLASSIC,
      // an usherette from the Bijou: the red jacket and its brass, the pillbox
      // hat on one side, the tray round her neck with the intermission on it
      { shirt: shirt('#c8242a', '#c8242a', { stripe: '#f0b02c' }), pants: pants('#2a2230', { stripe: '#f0b02c' }),
        hat: hat([{ t: 'cyl', p: [0.3, 0.22, 0], s: [1.2, 0.5, 1.2], c: '#c8242a' }, { t: 'cyl', p: [0.3, 0.06, 0], s: [1.26, 0.14, 1.26], c: '#f0b02c', m: 'metal' },
                  { t: 'box', p: [0, -2.35, 1.35], s: [1.9, 0.18, 1.2], c: '#a8783a' }, { t: 'box', p: [-0.45, -2.05, 1.3], s: [0.55, 0.6, 0.55], c: '#fff0cc', decal: 'popcorn_stripes' },
                  { t: 'box', p: [0.45, -2.05, 1.4], s: [0.55, 0.6, 0.55], c: '#fff0cc', decal: 'popcorn_stripes' }, { t: 'box', p: [-0.45, -1.68, 1.3], s: [0.6, 0.2, 0.6], c: '#fff6dc' },
                  { t: 'box', p: [0.45, -1.68, 1.4], s: [0.6, 0.2, 0.6], c: '#fff6dc' }]),
        hair: hair([{ p: [0, -0.3, -0.42], s: [1.1, 0.9, 0.3], c: '#7a3a1a' }]) },
      // a popcorn vendor: ticking stripes, the boater, a bow tie
      { shirt: shirt('#fff6e4', '#fff6e4', { weave: 'popcorn_ticking' }), pants: pants('#fdfbf4'),
        hat: hat([{ t: 'cyl', p: [0, 0.06, 0], s: [2.3, 0.14, 2.3], c: '#ecd08a' }, { t: 'cyl', p: [0, 0.34, 0], s: [1.54, 0.5, 1.54], c: '#ecd08a' },
                  { t: 'cyl', p: [0, 0.2, 0], s: [1.6, 0.2, 1.6], c: '#d8322a' }, { t: 'box', p: [0, -1.5, 0.62], s: [0.7, 0.3, 0.14], c: '#d8322a' }]) },
      // a hand off the popping floor: whites, a hairnet, goggles pushed up
      { shirt: shirt('#f2f6fa', '#f2f6fa', { stripe: '#3aa8d8' }), pants: pants('#dfe8f0', { weave: 'canvas' }),
        hat: hat([{ t: 'box', p: [0, 0.1, -0.06], s: [1.66, 0.5, 1.6], c: '#bfe0f0', a: 0.8 }, { t: 'box', p: [0, -0.14, 0.74], s: [1.5, 0.4, 0.16], c: '#2a2230' },
                  { t: 'box', p: [-0.36, -0.14, 0.84], s: [0.5, 0.34, 0.08], c: '#8ad8f2', m: 'glass' }, { t: 'box', p: [0.36, -0.14, 0.84], s: [0.5, 0.34, 0.08], c: '#8ad8f2', m: 'glass' },
                  { t: 'box', p: [0, -2.5, 0.6], s: [1.7, 1.7, 0.1], c: '#e8d8a8' }]) },
      // a majorette from the birthday parade: frogging, a shako, a plume
      { shirt: shirt('#2a4ab8', '#2a4ab8', { stripes: 4, stripe: '#f0b02c' }), pants: pants('#fdfbf4', { length: 0.5, cuff: '#fdfbf4' }),
        hat: hat([{ t: 'cyl', p: [0, 0.62, 0], s: [1.5, 1.3, 1.5], c: '#d8322a' }, { t: 'cyl', p: [0, 0.06, 0], s: [1.7, 0.2, 1.7], c: '#f0b02c', m: 'metal' },
                  { t: 'box', p: [0, 0.6, 0.78], s: [0.6, 0.6, 0.08], c: '#f0b02c', m: 'metal' }, { t: 'box', p: [0, 1.7, 0.2], s: [0.44, 1.1, 0.44], c: '#fffdf4' }]),
        hair: hair([{ p: [0, -0.4, -0.46], s: [1.0, 0.9, 0.24], c: '#e8c860' }]) },
      // Keith, or somebody in his suit: a cob from the chin up
      { shirt: shirt('#ffcf3e', '#5aa83e', { weave: 'popcorn_cob' }), pants: pants('#3a7a2a'),
        hat: hat([{ t: 'box', p: [0, 0.4, -0.1], s: [1.9, 1.3, 1.7], c: '#ffcf3e', decal: 'popcorn_cob' }, { t: 'box', p: [0, 1.3, -0.1], s: [1.5, 0.7, 1.4], c: '#ffd95e' },
                  { t: 'box', p: [0, 1.85, -0.1], s: [0.9, 0.5, 0.9], c: '#ffe88a' }, { t: 'box', p: [-0.98, -0.5, -0.1], s: [0.16, 1.9, 1.5], c: '#4f9a36', r: [0, 0, 0.12] },
                  { t: 'box', p: [0.98, -0.5, -0.1], s: [0.16, 1.9, 1.5], c: '#4f9a36', r: [0, 0, -0.12] }, { t: 'box', p: [0, -0.5, -0.94], s: [1.7, 2.0, 0.16], c: '#5aa83e' }]) },
      // the clown from the party at number two, who has had a long afternoon
      { shirt: shirt('#fffaf0', '#fffaf0', { weave: 'popcorn_dots' }), pants: pants('#ffd84a', { weave: 'popcorn_dots' }),
        hat: hat([{ t: 'box', p: [-0.95, -0.35, -0.1], s: [0.7, 1.1, 1.2], c: '#ff5a2a' }, { t: 'box', p: [0.95, -0.35, -0.1], s: [0.7, 1.1, 1.2], c: '#ff5a2a' },
                  { t: 'cone', p: [0.2, 0.66, 0], s: [0.9, 1.3, 0.9], c: '#2a7ad8', r: [0, 0, -0.2] }, { t: 'box', p: [0.38, 1.36, 0], s: [0.36, 0.36, 0.36], c: '#ffd21f' },
                  { t: 'box', p: [0, -0.66, 0.84], s: [0.36, 0.36, 0.3], c: '#e8322e' }, { t: 'cyl', p: [0, -1.36, 0], s: [2.5, 0.24, 2.2], c: '#7ad8f2' }]) },
      // Dr. Molard's nurse: mint, a starched cap, the big brush on her back
      { shirt: shirt('#9ae0d0', '#9ae0d0', { sleeves: 0.5 }), pants: pants('#9ae0d0', { cuff: '#ffffff' }),
        hat: hat([{ t: 'box', p: [0, 0.2, 0.1], s: [1.3, 0.44, 0.9], c: '#ffffff' }, { t: 'box', p: [0, 0.22, 0.58], s: [0.34, 0.12, 0.06], c: '#d8322a' }, { t: 'box', p: [0, 0.22, 0.58], s: [0.12, 0.34, 0.06], c: '#d8322a' },
                  { t: 'box', p: [0.5, -2.0, -0.85], s: [0.24, 4.4, 0.24], c: '#3a9ad8', r: [0, 0, 0.5] }, { t: 'box', p: [-0.7, 0.2, -0.95], s: [0.5, 1.2, 0.5], c: '#ffffff', r: [0, 0, 0.5] }]),
        hair: hair([{ p: [0, -0.2, -0.46], s: [1.06, 0.7, 0.26], c: '#2a2230' }]) }
    ]);
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    Intro.register('popcorn', {
      tagline: 'The works blew at a quarter to three. It is still coming down.',
      accent: '#ffc93a',
      cues: [[1.4, 'll_popcorn_pop', 1], [1.6, 'll_popcorn_pops', 0.8]],
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var g = ctx.createLinearGradient(0, 0, 0, K.VH);
        g.addColorStop(0, '#a6befa'); g.addColorStop(1, '#ffd892');
        ctx.fillStyle = g; ctx.fillRect(0, 0, K.VW, K.VH);
        for (var i = 0; i < 90; i++) {
          ctx.fillStyle = PUFF[i % 4];
          var x = hash(i) * K.VW, y = (hash(i * 3) * K.VH + t * (60 + hash(i * 7) * 90)) % K.VH, r = 8 + hash(i * 5) * 16;
          ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.arc(x + r * 0.8, y - r * 0.4, r * 0.7, 0, TAU); ctx.fill();
        }
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('ll_popcorn', {
      camera: [[0, 30, -60], [0, 16, 20], 60],
      sky: { top: '#a6befa', horizon: '#ffd892', sun: [-0.5, 0.6, -0.62], clouds: 0.5, tint: '#fff6e4' },
      build: function (parts, k) {
        k.box([0, -1, 20], [200, 2, 160], '#ffe4a4', { st: 1 });
        for (var i = 0; i < 9; i++) k.box([-32 + i * 8, 14, 40], [8, 28, 10], i % 2 ? CREAM : RED);
        k.box([0, 29, 40], [76, 2, 14], GOLD);
        for (i = 0; i < 9; i++) k.zombie('common', -24 + i * 6, -4 + (i % 3) * 7, PI, i % 8, 'popcorn', i, 0);
        k.survivor(-6, -24, 0, 0, 0); k.survivor(6, -24, 0, 1, 0);
      }
    });
  }
})(window);
