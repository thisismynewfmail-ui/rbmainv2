/* The Ant Farm -- the decals, sounds, moving scenery and (at the end) the
   arrival scene and world-page picture of the Blackout Relay's gel ant farm
   on a bedroom desk (app/game/maps/relay/antfarm.py places the rigs).
@@KINDS@@ */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, PI = Math.PI;
  var TEAM = { red: '#c4281c', blue: '#0d69ac' };
  var TEAM_NEON = { red: '#ff6a54', blue: '#63c0ff' };
  var SPRINKLES = ['#ff5a8a', '#ffd23a', '#3ac8ff', '#7ae04a', '#ff8a2a', '#b46aff'];

  // ================================================================ decals
  var T = global.Textures;
  if (T && T.registerPainter) {
    var P = function (name, fn) { T.registerPainter('antfarm_' + name, fn); };
    var dice = function (seed) { var s = seed; return function () { s = (s * 16807) % 2147483647; return s / 2147483647; }; };
    // everything is painted at the board's own proportions, ``w`` by ``h``,
    // and squeezed into the square cell, so letters come out letter-shaped
    var sized = function (name, w, h, fn) {
      P(name, function (ctx) {
        ctx.save(); ctx.scale(128 / w, 128 / h); fn(ctx, w, h); ctx.restore();
      });
    };
    var F = function (ctx, c, x, y, w, h) { ctx.fillStyle = c; ctx.fillRect(x, y, w, h); };
    var disc = function (ctx, c, x, y, r, ry) {
      ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(x, y, r, ry || r, 0, 0, TAU); ctx.fill();
    };
    var ring = function (ctx, c, x, y, r, lw) {
      ctx.strokeStyle = c; ctx.lineWidth = lw; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.stroke();
    };
    var line = function (ctx, c, lw, pts) {
      ctx.strokeStyle = c; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.beginPath();
      for (var i = 0; i < pts.length; i++) ctx[i ? 'lineTo' : 'moveTo'](pts[i][0], pts[i][1]);
      ctx.stroke();
    };
    var poly = function (ctx, c, pts) {
      ctx.fillStyle = c; ctx.beginPath();
      for (var i = 0; i < pts.length; i++) ctx[i ? 'lineTo' : 'moveTo'](pts[i][0], pts[i][1]);
      ctx.closePath(); ctx.fill();
    };
    var word = function (ctx, c, text, x, y, size, align, font) {
      ctx.fillStyle = c; ctx.font = (font || 'bold ') + size + 'px Verdana, sans-serif';
      ctx.textAlign = align || 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, x, y);
    };
    /* An ant in profile, walking to the right, ``s`` high at the back. */
    var ant = function (ctx, x, y, s, c, o) {
      o = o || {};
      ctx.save(); ctx.translate(x, y); if (o.flip) ctx.scale(-1, 1); if (o.rot) ctx.rotate(o.rot);
      disc(ctx, c, -s * 0.75, -s * 0.62, s * 0.52, s * 0.36);
      disc(ctx, c, 0.02 * s, -s * 0.58, s * 0.3, s * 0.2);
      disc(ctx, c, s * 0.52, -s * 0.72, s * 0.28, s * 0.25);
      for (var k = -1; k <= 1; k++) {
        line(ctx, c, s * 0.09, [[k * s * 0.14, -s * 0.52], [k * s * 0.42 - s * 0.05, -s * 0.72], [k * s * 0.56, 0]]);
      }
      line(ctx, c, s * 0.07, [[s * 0.62, -s * 0.9], [s * 0.86, -s * 1.16], [s * 1.08, -s * 0.98]]);
      if (o.eye) disc(ctx, '#ffffff', s * 0.6, -s * 0.76, s * 0.07);
      ctx.restore();
    };

    // ------------------------------------------------------------ the gel
    /* Light coming up through jelly: a pale lip along the top, deep at the
       foot, bubbles hung in it.  The ``w`` prints are for long low blocks
       (the bubbles drawn thin so they come out round), the ``t`` ones have
       somebody's tunnel going by behind the surface. */
    var bubbles = function (ctx, r, n, big, squash) {
      for (var i = 0; i < n; i++) {
        var x = 8 + r() * 112, y = 10 + r() * 108, s = 1.6 + r() * r() * big, q = s * squash;
        ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.beginPath(); ctx.ellipse(x, y, q, s, 0, 0, TAU); ctx.fill();
        ctx.strokeStyle = 'rgba(255,255,255,0.42)'; ctx.lineWidth = squash < 1 ? 0.7 : 1.2;
        ctx.beginPath(); ctx.ellipse(x, y, q, s, 0, 0, TAU); ctx.stroke();
        ctx.fillStyle = 'rgba(255,255,255,0.85)';
        ctx.beginPath(); ctx.ellipse(x - q * 0.35, y - s * 0.35, Math.max(0.4, q * 0.24), Math.max(0.7, s * 0.24), 0, 0, TAU); ctx.fill();
      }
    };
    var glow = function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      var g = ctx.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, 'rgba(255,255,255,0.34)'); g.addColorStop(0.08, 'rgba(255,255,255,0.16)');
      g.addColorStop(0.3, 'rgba(255,255,255,0.05)'); g.addColorStop(0.65, 'rgba(0,30,60,0.0)');
      g.addColorStop(1, 'rgba(0,24,60,0.30)');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
    };
    [0, 1, 2].forEach(function (v) {
      P('gel' + v, function (ctx) {
        var r = dice(77 + v * 911); for (var i = 0; i < 9; i++) r();
        glow(ctx); bubbles(ctx, r, 9 + v * 3, 7 + v * 2, 1);
      });
      P('gelw' + v, function (ctx) {
        var r = dice(177 + v * 733); for (var i = 0; i < 9; i++) r();
        glow(ctx); bubbles(ctx, r, 12 + v * 4, 22, 0.3);
      });
    });
    [0, 1].forEach(function (v) {
      P('gelt' + v, function (ctx) {
        var r = dice(277 + v * 577); for (var i = 0; i < 9; i++) r();
        glow(ctx);
        var way = v ? [[0, 30], [34, 34], [58, 64], [92, 66], [128, 98]] : [[0, 92], [28, 84], [50, 52], [84, 46], [106, 22], [128, 18]];
        ctx.save(); ctx.globalAlpha = 0.2; line(ctx, '#ffffff', 21, way); ctx.restore();
        ctx.save(); ctx.globalAlpha = 0.16; line(ctx, '#06304a', 16, way); ctx.restore();
        ctx.save(); ctx.globalAlpha = 0.34;
        for (var k = 0; k < 4; k++) {
          var u = 0.12 + k * 0.25, seg = u * (way.length - 1), j = Math.floor(seg), f = seg - j;
          var a = way[j], c = way[j + 1];
          ant(ctx, a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f + 6, 9, '#052238', { rot: Math.atan2(c[1] - a[1], c[0] - a[0]) });
        }
        ctx.restore();
        bubbles(ctx, r, 6, 6, 1);
      });
    });

    // --------------------------------------------------------- things to eat
    P('sugar', function (ctx) {
      var r = dice(5); ctx.clearRect(0, 0, 128, 128);
      ctx.strokeStyle = 'rgba(150,170,205,0.55)'; ctx.lineWidth = 5; ctx.strokeRect(2, 2, 124, 124);
      for (var i = 0; i < 70; i++) {
        F(ctx, r() < 0.5 ? 'rgba(170,190,220,0.35)' : 'rgba(255,255,255,0.95)', r() * 122, r() * 122, 3 + r() * 5, 3 + r() * 5);
      }
      [[30, 34], [92, 24], [70, 88], [22, 98], [108, 70]].forEach(function (q) {
        poly(ctx, 'rgba(255,255,255,1)', [[q[0], q[1] - 8], [q[0] + 2, q[1] - 2], [q[0] + 8, q[1]], [q[0] + 2, q[1] + 2], [q[0], q[1] + 8], [q[0] - 2, q[1] + 2], [q[0] - 8, q[1]], [q[0] - 2, q[1] - 2]]);
      });
    });
    P('cubes', function (ctx) {
      var r = dice(9); ctx.clearRect(0, 0, 128, 128);
      for (var i = 0; i < 16; i++) {
        for (var j = 0; j < 16; j++) if (r() < 0.4) F(ctx, r() < 0.5 ? 'rgba(160,184,224,0.16)' : 'rgba(255,255,255,0.5)', i * 8, j * 8, 8, 8);
      }
      ctx.strokeStyle = 'rgba(130,154,200,0.5)'; ctx.lineWidth = 1;
      for (i = 0; i <= 16; i++) {
        ctx.beginPath(); ctx.moveTo(i * 8, 0); ctx.lineTo(i * 8, 128); ctx.moveTo(0, i * 8); ctx.lineTo(128, i * 8); ctx.stroke();
      }
    });
    sized('custard', 126, 96, function (c, w, h) {
      c.clearRect(0, 0, w, h);
      c.strokeStyle = 'rgba(140,86,28,0.75)'; c.lineWidth = 3; c.strokeRect(4, 4, w - 8, h - 8);
      c.lineWidth = 1.6; c.strokeRect(9, 9, w - 18, h - 18);
      for (var i = 0; i < 11; i++) { disc(c, 'rgba(120,70,20,0.55)', 14 + i * 9.8, 6.4, 1.4); disc(c, 'rgba(120,70,20,0.55)', 14 + i * 9.8, h - 6.4, 1.4); }
      // the baroque curls every custard cream has, and nobody has looked at
      [[1, 1], [-1, 1], [1, -1], [-1, -1]].forEach(function (q) {
        c.save(); c.translate(w / 2, h / 2); c.scale(q[0], q[1]);
        c.strokeStyle = 'rgba(150,92,30,0.85)'; c.lineWidth = 3.4; c.lineCap = 'round';
        c.beginPath(); c.moveTo(6, 30); c.bezierCurveTo(24, 36, 48, 30, 44, 16); c.bezierCurveTo(41, 6, 28, 12, 34, 19); c.stroke();
        c.strokeStyle = 'rgba(255,238,190,0.7)'; c.lineWidth = 1.2;
        c.beginPath(); c.moveTo(6, 28.6); c.bezierCurveTo(24, 34.6, 46.6, 28.6, 42.6, 16); c.stroke();
        c.restore();
      });
      F(c, 'rgba(150,92,30,0.35)', 28, h / 2 - 9, w - 56, 18);
      word(c, '#7a4414', 'CUSTARD CREAM', w / 2, h / 2 + 1, 8.4);
    });
    P('wafer', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      for (var i = 0; i < 8; i++) for (var j = 0; j < 8; j++) {
        F(ctx, 'rgba(170,40,80,0.28)', i * 16 + 3, j * 16 + 3, 10, 10); F(ctx, 'rgba(255,255,255,0.35)', i * 16 + 3, j * 16 + 3, 10, 2);
      }
    });
    P('seed', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      for (var i = 0; i < 6; i++) { F(ctx, 'rgba(248,242,226,0.92)', 8 + i * 21, 0, 7, 128); F(ctx, 'rgba(248,242,226,0.5)', 18 + i * 21, 0, 2, 128); }
    });
    P('gold', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      for (var i = 0; i < 6; i++) { F(ctx, 'rgba(255,246,190,0.6)', i * 22, 0, 6, 128); F(ctx, 'rgba(120,70,0,0.25)', i * 22 + 12, 0, 6, 128); }
      F(ctx, 'rgba(40,110,190,0.8)', 0, 10, 128, 12); F(ctx, 'rgba(190,40,60,0.8)', 0, 106, 128, 12);
    });
    P('comb', function (ctx) {
      F(ctx, 'rgba(255,190,60,0.5)', 0, 0, 128, 128);
      for (var j = -1; j < 7; j++) for (var i = -1; i < 6; i++) {
        var x = i * 26 + (j % 2 ? 13 : 0) + 8, y = j * 22 + 10, pts = [];
        for (var k = 0; k < 6; k++) pts.push([x + Math.sin(k * PI / 3) * 12.4, y + Math.cos(k * PI / 3) * 12.4]);
        poly(ctx, (i * 7 + j * 3) % 5 ? 'rgba(196,96,0,0.75)' : 'rgba(255,236,150,0.95)', pts);
      }
    });
    P('paper', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      for (var i = 0; i < 8; i += 2) F(ctx, 'rgba(255,255,255,0.6)', i * 16, 0, 16, 128);
      for (i = 0; i < 8; i++) { disc(ctx, 'rgba(255,240,120,0.95)', i * 16 + 8, 96, 5); disc(ctx, 'rgba(230,60,100,0.9)', i * 16 + 8, 96, 2); }
      F(ctx, 'rgba(255,255,255,0.8)', 0, 116, 128, 4);
    });
    P('straw', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      for (var i = -2; i < 6; i++) poly(ctx, '#f0304a', [[0, i * 32], [128, i * 32 + 64], [128, i * 32 + 80], [0, i * 32 + 16]]);
    });

    // --------------------------------------------------------------- nursery
    sized('frieze', 280, 52, function (c, w, h) {
      F(c, '#fff0dc', 0, 0, w, h); F(c, '#ffb8a0', 0, h - 6, w, 6); F(c, '#ffb8a0', 0, 0, w, 3);
      for (var i = 0; i < 7; i++) {
        var x = 20 + i * 40;
        ant(c, x, h - 8, 15, '#3a2a4a', { eye: true });
        line(c, '#8a7a9a', 0.8, [[x + 8, h - 20], [x + 10, 15]]);
        disc(c, SPRINKLES[i % 6], x + 10, 11, 7, 8);
        disc(c, 'rgba(255,255,255,0.7)', x + 8, 8, 1.6);
      }
    });
    sized('abc', 120, 100, function (c, w, h) {
      F(c, '#fff0dc', 0, 0, w, h); c.strokeStyle = '#ff9a7a'; c.lineWidth = 5; c.strokeRect(3, 3, w - 6, h - 6);
      word(c, '#e0486a', 'A', 28, 32, 34); word(c, '#3a2a4a', 'is for ANT', 76, 34, 11);
      word(c, '#2a8ae0', 'B', 28, 70, 34); word(c, '#3a2a4a', 'is for', 72, 62, 11); word(c, '#3a2a4a', 'BIG ANT', 74, 77, 11);
    });
    sized('royal', 54, 94, function (c, w, h) {
      F(c, '#c0203a', 0, 0, w, h); c.strokeStyle = '#ffd24a'; c.lineWidth = 3; c.strokeRect(4, 4, w - 8, h - 8);
      poly(c, '#ffd24a', [[13, 30], [13, 14], [20, 22], [27, 10], [34, 22], [41, 14], [41, 30]]);
      disc(c, '#ff7ad0', 27, 12, 2.6); disc(c, '#ffd24a', 13, 13, 2.4); disc(c, '#ffd24a', 41, 13, 2.4);
      disc(c, '#1c1a28', 27, 41, 7); disc(c, '#1c1a28', 27, 52, 5.4, 7); disc(c, '#1c1a28', 27, 70, 9, 13);
      for (var s = -1; s <= 1; s += 2) for (var k = 0; k < 3; k++) line(c, '#1c1a28', 2, [[27 + s * 4, 49 + k * 4], [27 + s * 13, 44 + k * 7], [27 + s * 17, 52 + k * 10]]);
      disc(c, '#ffffff', 24, 40, 1.6); disc(c, '#ffffff', 30, 40, 1.6);
    });
    P('swag', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      for (var i = 0; i < 8; i++) {
        ctx.strokeStyle = '#ffd24a'; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(i * 16, 12); ctx.quadraticCurveTo(i * 16 + 8, 118, i * 16 + 16, 12); ctx.stroke();
      }
      F(ctx, '#ffd24a', 0, 0, 128, 14);
    });

    // --------------------------------------------------------- the exchange
    [1, 2].forEach(function (v) {
      sized('market' + v, 200, 60, function (c, w, h) {
        F(c, '#0c1430', 0, 0, w, h); c.strokeStyle = '#ffd24a'; c.lineWidth = 2; c.strokeRect(2, 2, w - 4, h - 4);
        var rows = v === 1 ? [['CRUMB', '4.20', 1], ['SUGAR', '9.10', 0], ['JAM', '12.5', 1], ['LINT', '0.02', 0]] :
          [['CHEESE', '31.0', 1], ['CRISP', '7.75', 1], ['PEA', '1.10', 0], ['RAISIN', '3.33', 0]];
        rows.forEach(function (q, k) {
          var x = k % 2 ? 104 : 10, y = k < 2 ? 18 : 42;
          word(c, '#ffe08a', q[0], x, y, 12, 'left'); word(c, q[2] ? '#5aff8a' : '#ff6a6a', q[1], x + 74, y, 12, 'right');
          poly(c, q[2] ? '#5aff8a' : '#ff6a6a', q[2] ? [[x + 78, y + 4], [x + 82, y - 5], [x + 86, y + 4]] : [[x + 78, y - 4], [x + 82, y + 5], [x + 86, y - 4]]);
        });
      });
    });

    // -------------------------------------------------------- the outposts
    P('strike', function (ctx) {
      var r = dice(3); F(ctx, '#7a4a3a', 0, 0, 128, 128);
      for (var i = 0; i < 500; i++) F(ctx, r() < 0.5 ? 'rgba(40,16,10,0.5)' : 'rgba(190,130,110,0.5)', r() * 128, r() * 128, 2, 3);
      for (i = 0; i < 5; i++) line(ctx, 'rgba(255,220,190,0.35)', 2, [[10 + i * 22, 20 + i * 14], [40 + i * 18, 10 + i * 18]]);
    });
    sized('matchbox', 208, 144, function (c, w, h) {
      F(c, '#ffe08a', 0, 0, w, h); c.strokeStyle = '#c4281c'; c.lineWidth = 6; c.strokeRect(5, 5, w - 10, h - 10);
      disc(c, '#ffb03a', w / 2, 74, 40);
      for (var k = 0; k < 20; k++) { var a = k * PI / 10; line(c, '#ff8a2a', 3, [[w / 2 + Math.cos(a) * 44, 74 + Math.sin(a) * 44], [w / 2 + Math.cos(a) * 56, 74 + Math.sin(a) * 56]]); }
      ant(c, w / 2 - 4, 92, 36, '#2a1a2a', { eye: true });
      F(c, '#f0d6a4', w / 2 + 34, 34, 4, 40); disc(c, '#e0342a', w / 2 + 36, 32, 5, 7);
      word(c, '#c4281c', 'FORMICA', w / 2, 21, 22); word(c, '#7a2a14', 'SAFETY MATCHES', w / 2, 122, 14);
      word(c, '#7a2a14', 'STRIKE SOFTLY', w / 2, 134, 7);
    });
    var pips = function (name, a, b2) {
      sized(name, 60, 110, function (c, w, h) {
        F(c, '#262634', 0, 0, w, h); c.strokeStyle = '#4a4a62'; c.lineWidth = 3; c.strokeRect(2, 2, w - 4, h - 4);
        F(c, '#e8e4f4', 8, h / 2 - 1.4, w - 16, 2.8);
        var at = { 1: [[0, 0]], 2: [[-1, -1], [1, 1]], 3: [[-1, -1], [0, 0], [1, 1]], 4: [[-1, -1], [1, 1], [-1, 1], [1, -1]],
                   5: [[-1, -1], [1, 1], [-1, 1], [1, -1], [0, 0]], 6: [[-1, -1], [1, 1], [-1, 1], [1, -1], [-1, 0], [1, 0]] };
        [[a, h * 0.25], [b2, h * 0.75]].forEach(function (q) {
          at[q[0]].forEach(function (p) { disc(c, '#ffffff', w / 2 + p[0] * 15, q[1] + p[1] * 14, 5.2); disc(c, 'rgba(0,0,0,0.18)', w / 2 + p[0] * 15 + 0.8, q[1] + p[1] * 14 + 0.8, 3.4); });
        });
      });
    };
    pips('pips1', 6, 3); pips('pips2', 5, 2); pips('pips3', 1, 4);
    P('die', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      ctx.strokeStyle = 'rgba(120,120,150,0.35)'; ctx.lineWidth = 5; ctx.strokeRect(2, 2, 124, 124);
      [[32, 32], [96, 32], [64, 64], [32, 96], [96, 96]].forEach(function (q) { disc(ctx, '#22222e', q[0], q[1], 11); });
    });

    // ---------------------------------------------------------- the pyramid
    sized('glyphs', 200, 80, function (c, w, h) {
      F(c, '#f4d890', 0, 0, w, h); F(c, '#3a7ac8', 0, 0, w, 6); F(c, '#c84a2a', 0, h - 6, w, 6);
      // walking like Egyptians, and carrying the usual
      for (var i = 0; i < 5; i++) {
        var x = 22 + i * 39;
        disc(c, '#6a2a1a', x, 30, 6, 7); poly(c, '#3a7ac8', [[x - 9, 24], [x + 6, 22], [x + 5, 30], [x - 8, 42]]);
        poly(c, '#8a3a22', [[x - 8, 40], [x + 8, 40], [x, 56]]); poly(c, '#f8f0dc', [[x - 6, 54], [x + 7, 54], [x + 10, 66], [x - 8, 66]]);
        line(c, '#6a2a1a', 3, [[x + 7, 41], [x + 14, 36], [x + 16, 26]]); line(c, '#6a2a1a', 3, [[x - 7, 42], [x - 14, 50], [x - 8, 56]]);
        line(c, '#6a2a1a', 3, [[x - 3, 66], [x - 5, 73]]); line(c, '#6a2a1a', 3, [[x + 5, 66], [x + 9, 73]]);
        line(c, '#6a2a1a', 1.6, [[x + 3, 24], [x + 9, 14], [x + 14, 17]]);
        F(c, '#ffffff', x + 12, 18, 9, 8); c.strokeStyle = '#9ab0d0'; c.lineWidth = 1; c.strokeRect(x + 12, 18, 9, 8);
      }
    });

    // ------------------------------------------------------------ the rift
    P('ruler', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      for (var i = 0; i < 10; i++) { var hh = i === 0 ? 46 : (i === 5 ? 34 : 22); F(ctx, '#3a2a1a', i * 12.8, 0, i ? 1.6 : 2.6, hh); F(ctx, '#3a2a1a', i * 12.8, 128 - hh * 0.6, 1.4, hh * 0.6); }
      F(ctx, 'rgba(255,255,255,0.28)', 0, 60, 128, 14);
    });
    P('penny', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      ring(ctx, 'rgba(120,60,20,0.8)', 64, 64, 60, 3); ring(ctx, 'rgba(255,220,170,0.7)', 64, 64, 57, 1.6);
      disc(ctx, 'rgba(120,60,20,0.75)', 62, 78, 22, 16); disc(ctx, 'rgba(120,60,20,0.75)', 72, 52, 15, 14);
      poly(ctx, 'rgba(120,60,20,0.8)', [[60, 42], [60, 26], [66, 34], [72, 24], [78, 34], [85, 27], [85, 42]]);
      line(ctx, 'rgba(120,60,20,0.8)', 3, [[80, 44], [92, 34], [100, 42]]);
      disc(ctx, 'rgba(255,226,180,0.95)', 77, 51, 2.6);
      ctx.save(); ctx.translate(64, 64); ctx.fillStyle = 'rgba(110,52,16,0.95)'; ctx.font = 'bold 9px Verdana, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      var s = 'FORMICA REGINA  ONE PENNY  ';
      for (var i = 0; i < s.length; i++) { ctx.save(); ctx.rotate(-2.4 + i * TAU / s.length); ctx.fillText(s[i], 0, -49); ctx.restore(); }
      ctx.restore();
    });
    P('crayon', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      F(ctx, 'rgba(255,255,255,0.2)', 0, 16, 128, 96); F(ctx, 'rgba(20,16,30,0.85)', 0, 20, 128, 5); F(ctx, 'rgba(20,16,30,0.85)', 0, 103, 128, 5);
      for (var i = 0; i < 8; i++) { line(ctx, 'rgba(20,16,30,0.85)', 3, [[i * 16, 40], [i * 16 + 8, 32], [i * 16 + 16, 40]]); line(ctx, 'rgba(20,16,30,0.85)', 3, [[i * 16, 88], [i * 16 + 8, 96], [i * 16 + 16, 88]]); }
    });
    P('cap', function (ctx) {
      ctx.clearRect(0, 0, 128, 128); ring(ctx, 'rgba(255,255,255,0.9)', 64, 64, 52, 5);
      ant(ctx, 60, 84, 34, '#ffffff'); word(ctx, '#ffffff', 'ANTADE', 64, 106, 16);
    });
    P('towel', function (ctx) {
      ctx.clearRect(0, 0, 128, 128); for (var i = 0; i < 4; i++) F(ctx, 'rgba(255,255,255,0.85)', 0, i * 32 + 6, 128, 12);
    });

    // --------------------------------------------------- the dig, the nests
    P('track', function (ctx) {
      F(ctx, '#2a2a34', 0, 0, 128, 128); for (var i = 0; i < 9; i++) F(ctx, '#5a5a68', i * 14.4, 0, 6, 128);
      for (i = 0; i < 5; i++) disc(ctx, '#8a8a98', 14 + i * 25, 64, 9);
    });
    sized('poster', 70, 90, function (c, w, h) {
      F(c, '#f8e6b0', 0, 0, w, h); F(c, '#c4281c', 0, 0, w, 20); word(c, '#fff6dc', 'TONIGHT', w / 2, 11, 12);
      disc(c, '#ff9ac0', w / 2, 46, 20); disc(c, '#1c1a28', w / 2 - 12, 56, 9, 6); disc(c, '#1c1a28', w / 2, 52, 5, 6); disc(c, '#1c1a28', w / 2 + 8, 43, 6);
      poly(c, '#ffd24a', [[w / 2 + 2, 38], [w / 2 + 2, 30], [w / 2 + 7, 34], [w / 2 + 11, 28], [w / 2 + 15, 38]]);
      line(c, '#1c1a28', 2, [[w / 2 + 2, 56], [w / 2 + 10, 62], [w / 2 + 6, 68]]); line(c, '#1c1a28', 2, [[w / 2 - 4, 57], [w / 2 - 2, 66], [w / 2 - 8, 68]]);
      word(c, '#7a1a2a', 'RITA HAYANT', w / 2, 76, 8.6); word(c, '#7a1a2a', 'LIVE IN THE DRAIN', w / 2, 84, 5.4);
    });
    sized('cab', 76, 46, function (c, w, h) {
      F(c, '#d8322a', 0, 0, w, h); F(c, '#bfeaff', 6, 6, 28, 22); F(c, '#bfeaff', 40, 6, 28, 22); F(c, '#ffffff', 0, 33, w, 4);
      poly(c, 'rgba(255,255,255,0.7)', [[10, 6], [18, 6], [10, 28], [6, 28], [6, 18]]); poly(c, 'rgba(255,255,255,0.7)', [[44, 6], [52, 6], [44, 28], [40, 28], [40, 18]]);
      disc(c, '#ffe08a', 30, 41, 2);
    });
    P('thread', function (ctx) {
      ctx.clearRect(0, 0, 128, 128); for (var i = 0; i < 20; i++) { F(ctx, 'rgba(0,0,0,0.18)', 0, i * 6.4, 128, 2); F(ctx, 'rgba(255,255,255,0.22)', 0, i * 6.4 + 3, 128, 1.6); }
    });
    var framed = function (c, w, h) {
      F(c, '#ffd24a', 0, 0, w, h); F(c, '#b8842a', 3, 3, w - 6, h - 6); F(c, '#ffe89a', 4.6, 4.6, w - 9.2, h - 9.2); F(c, '#fff6dc', 7, 7, w - 14, h - 14);
    };
    sized('art1', 100, 86, function (c, w, h) {     // a lady, with antennae, almost smiling
      framed(c, w, h); F(c, '#6a8a6a', 7, 7, w - 14, h - 14); F(c, '#8a9a5a', 7, 48, w - 14, 31);
      poly(c, '#2a2a1a', [[30, 79], [36, 52], [64, 52], [72, 79]]); disc(c, '#1c1a28', 50, 38, 15, 17); disc(c, '#e8d8a0', 44, 36, 2.4); disc(c, '#e8d8a0', 56, 36, 2.4);
      line(c, '#e8d8a0', 1.6, [[45, 45], [50, 47], [56, 44]]); line(c, '#1c1a28', 2, [[44, 24], [38, 14]]); line(c, '#1c1a28', 2, [[56, 24], [63, 14]]);
    });
    sized('art2', 100, 86, function (c, w, h) {     // the big picnic
      framed(c, w, h); F(c, '#8ad8ff', 7, 7, w - 14, 34); F(c, '#5ac84a', 7, 41, w - 14, 38); disc(c, '#ffe08a', 78, 20, 7);
      poly(c, '#ffffff', [[20, 68], [80, 68], [70, 48], [30, 48]]); for (var i = 0; i < 4; i++) line(c, '#e0486a', 1.4, [[34 + i * 10, 48], [27 + i * 15, 68]]);
      F(c, '#d8a058', 42, 44, 16, 9); F(c, '#e0243c', 42, 47, 16, 2.4); ant(c, 28, 78, 8, '#1c1a28'); ant(c, 50, 78, 8, '#1c1a28'); ant(c, 72, 78, 8, '#1c1a28');
    });
    sized('art3', 100, 86, function (c, w, h) {     // modern
      framed(c, w, h); F(c, '#e0342a', 7, 7, 40, 30); F(c, '#ffffff', 47, 7, 46, 30); F(c, '#2a62c0', 7, 37, 24, 42); F(c, '#ffffff', 31, 37, 40, 42); F(c, '#ffd23a', 71, 55, 22, 24);
      F(c, '#1a1a22', 45, 7, 4, 72); F(c, '#1a1a22', 7, 35, 86, 4); F(c, '#1a1a22', 29, 37, 4, 42); F(c, '#1a1a22', 69, 37, 4, 42); F(c, '#1a1a22', 71, 53, 22, 4);
      ant(c, 58, 74, 9, '#1a1a22');
    });
    P('target', function (ctx) {
      F(ctx, '#f8f6ee', 0, 0, 128, 128); ['#e0342a', '#ffffff', '#e0342a', '#ffffff', '#e0342a'].forEach(function (c, i) { disc(ctx, c, 64, 64, 58 - i * 11.6); });
      [[50, 44], [78, 90], [30, 70], [92, 40]].forEach(function (q) { disc(ctx, '#1c1a28', q[0], q[1], 3); });
    });
    var nose = function (c, x, y, s) {              // the enemy: all nose
      disc(c, '#8a7a6a', x, y, 20 * s, 12 * s); poly(c, '#7a6a5a', [[x - 14 * s, y - 6 * s], [x - 44 * s, y + 4 * s], [x - 44 * s, y + 7 * s], [x - 12 * s, y + 8 * s]]);
      disc(c, '#1a1a22', x - 17 * s, y - 2 * s, 1.8 * s); poly(c, '#6a5a4a', [[x + 16 * s, y - 6 * s], [x + 42 * s, y - 14 * s], [x + 36 * s, y + 8 * s], [x + 16 * s, y + 6 * s]]);
      for (var k = 0; k < 4; k++) F(c, '#6a5a4a', x - 12 * s + k * 7 * s, y + 9 * s, 4 * s, 11 * s);
      line(c, '#ff7a9a', 1.8 * s, [[x - 44 * s, y + 6 * s], [x - 56 * s, y + 10 * s], [x - 62 * s, y + 5 * s]]);
    };
    sized('wanted', 70, 80, function (c, w, h) {
      F(c, '#f0dca8', 0, 0, w, h); c.strokeStyle = '#7a4a1a'; c.lineWidth = 2; c.strokeRect(3, 3, w - 6, h - 6);
      word(c, '#5a2a0a', 'WANTED', w / 2, 14, 14); F(c, '#fff6dc', 8, 24, w - 16, 32); nose(c, 44, 40, 0.52);
      word(c, '#5a2a0a', 'THE NOSE', w / 2, 64, 9); word(c, '#5a2a0a', '1000 CRUMBS', w / 2, 73, 6);
    });
    sized('enlist', 70, 80, function (c, w, h) {
      F(c, '#ffe08a', 0, 0, w, h); disc(c, '#1c1a28', 35, 38, 16, 14); disc(c, '#ffffff', 28, 36, 4.4); disc(c, '#ffffff', 42, 36, 4.4); disc(c, '#1c1a28', 28, 37, 2); disc(c, '#1c1a28', 42, 37, 2);
      line(c, '#1c1a28', 2.4, [[28, 26], [20, 16], [13, 19]]); line(c, '#1c1a28', 2.4, [[42, 26], [50, 16], [57, 19]]); line(c, '#1c1a28', 5, [[50, 60], [40, 52], [35, 46]]); disc(c, '#1c1a28', 35, 48, 4);
      word(c, '#c4281c', 'YOUR NEST', w / 2, 9, 9.6); word(c, '#c4281c', 'NEEDS', w / 2, 65, 9); word(c, '#c4281c', 'ALL 6 OF YOUR LEGS', w / 2, 74, 5.6);
    });

    // ---------------------------------------------------- the plastic farm
    sized('barn', 144, 110, function (c, w, h) {
      F(c, '#d8322a', 0, 0, w, h); for (var i = 0; i < 12; i++) F(c, 'rgba(90,10,10,0.35)', i * 12 + 11, 0, 1.4, h);
      c.strokeStyle = '#ffffff'; c.lineWidth = 6; c.strokeRect(20, 24, 104, 80); line(c, '#ffffff', 5, [[22, 26], [122, 102]]); line(c, '#ffffff', 5, [[122, 26], [22, 102]]);
    });
    sized('hayloft', 80, 46, function (c, w, h) {
      F(c, '#ffffff', 0, 0, w, h); F(c, '#4a2a1a', 5, 5, w - 10, h - 5); var r = dice(12);
      for (var i = 0; i < 60; i++) { var x = 6 + r() * 66, y = 26 + r() * 20; line(c, r() < 0.5 ? '#ffd860' : '#e8b83a', 1.6, [[x, y], [x + r() * 12 - 6, y - r() * 9]]); }
    });
    P('window', function (ctx) {
      F(ctx, '#ffffff', 0, 0, 128, 128); [[12, 12], [68, 12], [12, 68], [68, 68]].forEach(function (q) { F(ctx, '#7ad0ff', q[0], q[1], 48, 48); poly(ctx, 'rgba(255,255,255,0.7)', [[q[0] + 6, q[1]], [q[0] + 22, q[1]], [q[0], q[1] + 24], [q[0], q[1] + 8]]); });
    });
    sized('door', 50, 80, function (c, w, h) {
      F(c, '#5a8ae0', 0, 0, w, h); c.strokeStyle = '#ffffff'; c.lineWidth = 5; c.strokeRect(2.5, 2.5, w - 5, h - 2); F(c, '#4a72c8', 10, 12, 30, 24); F(c, '#4a72c8', 10, 44, 30, 28); disc(c, '#ffd23a', 41, 44, 2.6);
    });
    P('silo', function (ctx) {
      ctx.clearRect(0, 0, 128, 128); for (var i = 0; i < 9; i++) { F(ctx, 'rgba(60,80,110,0.28)', 0, i * 14.4, 128, 3); F(ctx, 'rgba(255,255,255,0.5)', 0, i * 14.4 + 4, 128, 2); }
      for (i = 0; i < 6; i++) F(ctx, 'rgba(60,80,110,0.16)', i * 21.3, 0, 2, 128);
    });
    P('hay', function (ctx) {
      var r = dice(8); ctx.clearRect(0, 0, 128, 128);
      for (var i = 0; i < 90; i++) { var x = r() * 128, y = r() * 128; line(ctx, r() < 0.5 ? 'rgba(170,110,10,0.5)' : 'rgba(255,250,200,0.8)', 1.8, [[x, y], [x + 14 * (r() - 0.5), y + 10 * (r() - 0.5)]]); }
      F(ctx, '#c8482a', 34, 0, 5, 128); F(ctx, '#c8482a', 90, 0, 5, 128);
    });
    P('gingham', function (ctx) {
      F(ctx, '#ffffff', 0, 0, 128, 128); for (var i = 0; i < 8; i++) { F(ctx, 'rgba(230,50,70,0.5)', i * 16, 0, 8, 128); F(ctx, 'rgba(230,50,70,0.5)', 0, i * 16, 128, 8); }
    });

    // ----------------------------------------- printed on the clear plastic
    P('sheen', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      [[10, 26, 0.13], [44, 10, 0.09], [62, 34, 0.11]].forEach(function (q) { poly(ctx, 'rgba(255,255,255,' + q[2] + ')', [[q[0] + 40, 0], [q[0] + 40 + q[1], 0], [q[0] + q[1] - 6, 128], [q[0] - 6, 128]]); });
    });
    var backwards = function (name, w, h, fn) {     // (it is printed for the other side)
      sized(name, w, h, function (c) { c.clearRect(0, 0, w, h); c.save(); c.translate(w, 0); c.scale(-1, 1); fn(c, w, h); c.restore(); });
    };
    backwards('logo', 220, 110, function (c, w) {
      c.lineWidth = 9; c.lineJoin = 'round'; c.font = 'bold 60px Verdana, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.strokeStyle = '#ffffff'; c.strokeText('GEL-O-', 84, 36); c.strokeText('NEST', 136, 82); c.fillStyle = '#ff5a8a'; c.fillText('GEL-O-', 84, 36); c.fillStyle = '#1ab8d8'; c.fillText('NEST', 136, 82);
      ant(c, 40, 98, 24, '#ffffff'); word(c, '#ffffff', 'AGES 6 LEGS AND UP', w / 2 + 14, 105, 8.6);
    });
    sized('shake', 150, 100, function (c, w, h) {   // stuck on by somebody small: upside down
      c.clearRect(0, 0, w, h); c.save(); c.translate(w, h); c.rotate(PI); c.translate(w, 0); c.scale(-1, 1);
      F(c, '#ffd23a', 0, 0, w, h); c.strokeStyle = '#1c1a28'; c.lineWidth = 6; c.strokeRect(5, 5, w - 10, h - 10);
      word(c, '#1c1a28', 'DO NOT', w / 2, 34, 28); word(c, '#c4281c', 'SHAKE', w / 2, 66, 32); word(c, '#1c1a28', 'THIS WAY UP', w / 2, 88, 9); c.restore();
    });
    backwards('steps', 170, 130, function (c, w, h) {
      F(c, 'rgba(255,255,255,0.88)', 0, 0, w, h); word(c, '#2a62c0', 'INSTRUCTIONS', w / 2, 14, 15);
      ['1  ADD ANTS', '2  WAIT', '3  DO NOT ADD CAT', '4  ONE DROP A WEEK', '5  LIGHTS OUT AT 8'].forEach(function (s, i) { word(c, '#1c1a28', s, 12, 36 + i * 19, 11.6, 'left'); });
      line(c, '#c4281c', 3, [[34, 74], [140, 74]]);
    });
    backwards('price', 100, 70, function (c, w, h) {
      F(c, '#ff5a3a', 0, 0, w, h); word(c, '#ffffff', 'ONLY', 24, 16, 12); word(c, '#ffe03a', '3.99', w / 2, 38, 30); word(c, '#ffffff', 'ANTS SOLD SEPARATELY', w / 2, 61, 6.6);
    });

    // -------------------------------------------------------- the bedroom
    P('wallpaper', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      var star = function (x, y, s, c) { var p = []; for (var k = 0; k < 10; k++) { var a = -PI / 2 + k * PI / 5, q = k % 2 ? s * 0.45 : s; p.push([x + Math.cos(a) * q, y + Math.sin(a) * q]); } poly(ctx, c, p); };
      star(22, 26, 9, 'rgba(255,226,130,0.75)'); star(92, 14, 5, 'rgba(255,255,255,0.55)'); star(54, 100, 6, 'rgba(255,255,255,0.55)'); star(112, 78, 8, 'rgba(255,226,130,0.7)'); star(12, 78, 4, 'rgba(255,255,255,0.5)');
      ctx.save(); ctx.translate(70, 54); ctx.rotate(0.5); disc(ctx, 'rgba(255,255,255,0.72)', 0, 0, 7, 16); poly(ctx, 'rgba(255,110,120,0.8)', [[-7, 4], [-15, 16], [-5, 13]]); poly(ctx, 'rgba(255,110,120,0.8)', [[7, 4], [15, 16], [5, 13]]); disc(ctx, 'rgba(110,200,255,0.95)', 0, -4, 3.4); poly(ctx, 'rgba(255,190,70,0.85)', [[-4, 15], [4, 15], [0, 27]]); ctx.restore();
      disc(ctx, 'rgba(180,140,255,0.6)', 30, 60, 8); ctx.strokeStyle = 'rgba(255,220,160,0.7)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(30, 60, 14, 4, -0.3, 0, TAU); ctx.stroke();
      disc(ctx, 'rgba(255,170,120,0.5)', 98, 110, 6);
    });
    P('wood', function (ctx) {
      var r = dice(21); ctx.clearRect(0, 0, 128, 128);
      for (var i = 0; i < 26; i++) { var y = r() * 128; line(ctx, 'rgba(70,30,8,' + (0.1 + r() * 0.2) + ')', 1 + r() * 2, [[0, y], [40, y + r() * 6 - 3], [86, y + r() * 6 - 3], [128, y]]); }
      F(ctx, 'rgba(50,20,4,0.4)', 0, 0, 128, 2.6);
    });
    P('earth', function (ctx) {
      ctx.clearRect(0, 0, 128, 128); [[20, 40, 16, 12], [34, 76, 9, 18], [72, 44, 12, 20], [84, 34, 22, 11], [106, 84, 12, 8], [60, 12, 14, 4]].forEach(function (q) { disc(ctx, '#5ac85a', q[0], q[1], q[2], q[3]); });
      disc(ctx, '#ffffff', 64, 126, 60, 7); disc(ctx, '#ffffff', 64, 1, 60, 5);
    });
    sized('cereal', 128, 194, function (c, w, h) {
      F(c, '#ff8a2a', 0, 0, w, h); for (var i = 0; i < 14; i++) poly(c, i % 2 ? '#ff9e3e' : '#ff8a2a', [[64, 110], [64 + Math.cos(i * 0.449) * 200, 110 + Math.sin(i * 0.449) * 200], [64 + Math.cos((i + 1) * 0.449) * 200, 110 + Math.sin((i + 1) * 0.449) * 200]]);
      c.lineWidth = 6; c.strokeStyle = '#7a1a2a'; c.lineJoin = 'round'; c.font = 'bold 28px Verdana, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.strokeText('CRUNCHY', 64, 28); c.fillStyle = '#ffe03a'; c.fillText('CRUNCHY', 64, 28); c.strokeText('ELEVENSES', 64, 56); c.fillText('ELEVENSES', 64, 56);
      disc(c, '#ffffff', 64, 142, 44, 14); poly(c, '#4ac8ff', [[20, 142], [108, 142], [94, 178], [34, 178]]); disc(c, '#f8f0d8', 64, 141, 38, 10);
      for (i = 0; i < 15; i++) { ring(c, '#d89030', 34 + (i * 23) % 62, 134 + (i * 7) % 13, 4.4, 3.4); }
      ant(c, 66, 128, 26, '#1c1a28', { eye: true }); word(c, '#7a1a2a', 'FREE ANT INSIDE*', 64, 187, 8);
    });
    sized('juice', 60, 150, function (c, w, h) {
      F(c, '#7ad84a', 0, 0, w, h); F(c, '#ffffff', 0, 0, w, 16); disc(c, '#ff4a5a', 30, 92, 21, 20); disc(c, '#5ac83a', 34, 70, 9, 4); disc(c, 'rgba(255,255,255,0.7)', 22, 84, 5, 7);
      word(c, '#ffffff', 'APPLE', 30, 34, 14); word(c, '#ffe03a', 'JUICE', 30, 50, 14); word(c, '#ffffff', 'NOT FOR ANTS', 30, 130, 6.4);
    });
    sized('parcel', 106, 92, function (c, w, h) {
      F(c, '#d8a468', 0, 0, w, h); F(c, 'rgba(255,240,200,0.7)', w / 2 - 9, 0, 18, h); F(c, '#ffffff', 8, 12, 52, 32); c.strokeStyle = '#c4281c'; c.lineWidth = 2; c.strokeRect(8, 12, 52, 32);
      word(c, '#c4281c', 'LIVE ANTS', 34, 23, 8); word(c, '#1c1a28', 'BY AIR MAIL', 34, 35, 6); word(c, '#7a4a1a', 'THIS WAY UP', 76, 78, 7);
      line(c, '#7a4a1a', 4, [[84, 68], [84, 48]]); line(c, '#7a4a1a', 4, [[76, 56], [84, 47], [92, 56]]); for (var i = 0; i < 6; i++) disc(c, '#3a2410', 14 + i * 8, 62, 2.2);
      ant(c, 30, 86, 12, '#1c1a28');
    });
    sized('night', 134, 142, function (c, w, h) {
      var g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#141e58'); g.addColorStop(1, '#3a4a9a'); c.fillStyle = g; c.fillRect(0, 0, w, h);
      var r = dice(44); for (var i = 0; i < 40; i++) F(c, 'rgba(255,255,240,' + (0.4 + r() * 0.6) + ')', r() * w, r() * h * 0.8, 1.2, 1.2);
      disc(c, 'rgba(255,250,210,0.18)', 92, 40, 30); disc(c, '#fff6cc', 92, 40, 20); disc(c, 'rgba(210,196,140,0.6)', 86, 36, 4); disc(c, 'rgba(210,196,140,0.6)', 98, 46, 5.4); disc(c, 'rgba(210,196,140,0.6)', 96, 32, 2.6);
      for (i = 0; i < 7; i++) { F(c, '#0e1440', i * 21 - 4, 112 - (i * 13) % 17, 19, 60); F(c, '#ffd87a', i * 21 + 2, 122 - (i * 13) % 17, 3.4, 4); }
    });
    P('duvet', function (ctx) {
      ctx.clearRect(0, 0, 128, 128); [[24, 30, '#ffd23a', 11], [78, 22, '#ff7a5a', 8], [104, 74, '#8affd8', 12], [46, 84, '#ff9ad8', 10], [14, 106, '#ffffff', 5], [82, 112, '#ffd23a', 6]].forEach(function (q) { disc(ctx, q[2], q[0], q[1], q[3]); ctx.strokeStyle = 'rgba(255,255,255,0.7)'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.ellipse(q[0], q[1], q[3] * 1.6, q[3] * 0.4, 0.3, 0, TAU); ctx.stroke(); });
    });
    sized('rocket', 92, 124, function (c, w, h) {
      F(c, '#101848', 0, 0, w, h); var r = dice(2); for (var i = 0; i < 40; i++) F(c, '#ffffff', r() * w, r() * h, 1.2, 1.2);
      disc(c, '#ffb84a', 74, 26, 12); c.strokeStyle = '#ffe8b0'; c.lineWidth = 2; c.beginPath(); c.ellipse(74, 26, 21, 5, -0.3, 0, TAU); c.stroke();
      disc(c, '#f4f6fa', 42, 60, 13, 34); poly(c, '#e8483a', [[31, 38], [42, 16], [53, 38]]); poly(c, '#e8483a', [[30, 70], [16, 92], [32, 86]]); poly(c, '#e8483a', [[54, 70], [68, 92], [52, 86]]); disc(c, '#4ac8ff', 42, 54, 6); poly(c, '#ffb03a', [[34, 92], [50, 92], [42, 118]]);
      word(c, '#ffe03a', 'TO THE MOON', w / 2, 10, 9);
    });
    sized('dino', 96, 72, function (c, w, h) {
      F(c, '#ffe08a', 0, 0, w, h); disc(c, '#4ab04a', 44, 44, 20, 12); poly(c, '#4ab04a', [[58, 40], [72, 18], [80, 18], [84, 24], [74, 28], [64, 48]]); poly(c, '#4ab04a', [[28, 42], [4, 54], [30, 52]]);
      F(c, '#4ab04a', 34, 50, 6, 14); F(c, '#4ab04a', 50, 50, 6, 14); disc(c, '#1a1a22', 78, 21, 1.4); for (var i = 0; i < 5; i++) poly(c, '#ff7a3a', [[28 + i * 7, 33], [32 + i * 7, 25], [36 + i * 7, 33]]);
      word(c, '#7a3a1a', 'BRONTOSNORUS', w / 2, 8, 8);
    });
    // what the child has drawn: the ants, the cat, the house and everybody
    var scrawl = function (c, col, lw, pts) { line(c, col, lw, pts); };
    sized('drawing1', 80, 96, function (c, w, h) {
      F(c, '#fffdf4', 0, 0, w, h); for (var k = 0; k < 3; k++) {
        var y = 26 + k * 25; disc(c, '#3a2a4a', 26, y, 9, 7); disc(c, '#3a2a4a', 41, y - 1, 7, 6); disc(c, '#3a2a4a', 54, y - 3, 7);
        for (var j = 0; j < 6; j++) scrawl(c, '#3a2a4a', 1.6, [[24 + j * 6, y + 3], [20 + j * 7, y + 12]]); scrawl(c, '#3a2a4a', 1.6, [[56, y - 9], [62, y - 16]]); disc(c, '#ffffff', 56, y - 4, 2);
      }
      word(c, '#e0486a', 'MY ANTS', w / 2, 9, 11); word(c, '#2a62c0', 'keith keith and keith', w / 2, 90, 6.4, 'center', '');
    });
    sized('drawing2', 84, 62, function (c, w, h) {
      F(c, '#fffdf4', 0, 0, w, h); poly(c, '#ffb0a0', [[14, 50], [14, 28], [46, 28], [46, 50]]); poly(c, '#e0486a', [[10, 28], [30, 12], [50, 28]]); F(c, '#8a5a32', 26, 38, 8, 12); F(c, '#7ad0ff', 17, 32, 7, 6); F(c, '#7ad0ff', 37, 32, 7, 6);
      scrawl(c, '#4ab04a', 4, [[2, 52], [82, 52]]); disc(c, '#ffd23a', 72, 12, 7); for (var k = 0; k < 3; k++) { var x = 56 + k * 9; disc(c, SPRINKLES[k], x, 36 + k * 2, 3); scrawl(c, SPRINKLES[k], 1.6, [[x, 39], [x, 46]]); scrawl(c, SPRINKLES[k], 1.4, [[x - 3, 42], [x + 3, 42]]); }
    });
    sized('drawing3', 72, 88, function (c, w, h) {
      F(c, '#fffdf4', 0, 0, w, h); disc(c, '#ff9a4a', 36, 36, 18, 16); poly(c, '#ff9a4a', [[20, 28], [20, 8], [32, 22]]); poly(c, '#ff9a4a', [[52, 28], [52, 8], [40, 22]]); disc(c, '#ff9a4a', 36, 66, 16, 15);
      disc(c, '#4ad06a', 29, 34, 3.6); disc(c, '#4ad06a', 43, 34, 3.6); disc(c, '#1a1a22', 29, 34, 1.4); disc(c, '#1a1a22', 43, 34, 1.4); [-1, 1].forEach(function (s) { for (var k = 0; k < 3; k++) scrawl(c, '#7a4a2a', 1, [[36 + s * 6, 41 + k], [36 + s * 28, 36 + k * 5]]); });
      word(c, '#c4281c', 'BAD CAT', w / 2, 82, 11);
    });
    sized('height', 60, 340, function (c, w, h) {
      F(c, '#8ae0ff', 0, 0, w, h); F(c, '#ffe08a', 22, 0, 16, h); for (var i = 0; i < 34; i++) F(c, '#7a4a1a', 22, i * 10, i % 5 ? 5 : 11, 1.4);
      poly(c, '#ffc83a', [[4, 60], [18, 40], [30, 20], [38, 24], [34, 60], [30, h], [10, h]]); for (i = 0; i < 20; i++) disc(c, '#c87a2a', 12 + (i * 7) % 18, 70 + i * 13, 4); word(c, '#c4281c', '6', 48, 210, 14); word(c, '#c4281c', '7', 48, 178, 14); word(c, '#c4281c', '8!', 48, 150, 14);
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    var S = function (name, fn) { GA.register('br_antfarm_' + name, fn); };
    // a finger on the glass, from the inside: three dull booms and a rattle
    S('tap', function (vol) {
      [0, 420, 840].forEach(function (ms) {
        this.later(ms, function () {
          this.tone({ type: 'sine', freq: 82, freqEnd: 46, dur: 0.42, gain: 0.3 * vol });
          this.noise({ filter: 'lowpass', freq: 300, freqEnd: 90, dur: 0.3, gain: 0.2 * vol });
          this.tone({ type: 'triangle', freq: 1240, freqEnd: 980, dur: 0.05, gain: 0.03 * vol });
        });
      }, this);
      this.later(980, function () { this.noise({ filter: 'highpass', freq: 3800, freqEnd: 2000, dur: 0.9, gain: 0.05 * vol }); });
    });
    // the drop letting go, and landing
    S('drip', function (vol) {
      this.tone({ type: 'sine', freq: 420, freqEnd: 1280, dur: 0.12, gain: 0.12 * vol });
      this.later(70, function () { this.tone({ type: 'sine', freq: 760, freqEnd: 300, dur: 0.22, gain: 0.08 * vol }); });
      this.later(40, function () { this.noise({ filter: 'bandpass', freq: 1600, freqEnd: 500, dur: 0.35, gain: 0.06 * vol }); });
    });
    // ants, talking: clicks and a rasp
    S('chitter', function (vol) {
      for (var i = 0; i < 6; i++) {
        this.later(i * 46 + (i % 2) * 18, function () { this.tone({ type: 'square', freq: 1900 + (i * 137) % 700, freqEnd: 1500, dur: 0.025, gain: 0.025 * vol }); });
      }
    });
    // the soldiers drumming on the gel: somebody has the flag
    S('drum', function (vol) {
      [0, 130, 260, 520, 650, 780].forEach(function (ms, i) {
        this.later(ms, function () {
          this.tone({ type: 'triangle', freq: i % 3 ? 150 : 210, freqEnd: 90, dur: 0.12, gain: 0.14 * vol });
          this.noise({ filter: 'bandpass', freq: 1200, dur: 0.04, gain: 0.05 * vol });
        });
      }, this);
    });
    // the Queen, pleased; the Queen, not
    S('queen', function (vol) {
      [196, 247, 294, 392].forEach(function (f, i) { this.later(i * 110, function () { this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 1.02, dur: 0.5, gain: 0.035 * vol }); this.tone({ type: 'sine', freq: f * 2, dur: 0.6, gain: 0.03 * vol }); }); }, this);
    });
    S('egg', function (vol) {
      this.tone({ type: 'sine', freq: 300, freqEnd: 620, dur: 0.09, gain: 0.08 * vol });
      this.later(90, function () { this.tone({ type: 'sine', freq: 880, dur: 0.18, gain: 0.03 * vol }); });
    });
    S('paw', function (vol) {
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 120, dur: 0.22, gain: 0.24 * vol });
      this.tone({ type: 'sine', freq: 120, freqEnd: 60, dur: 0.25, gain: 0.18 * vol });
      this.later(240, function () { this.tone({ type: 'sawtooth', freq: 2300, freqEnd: 1700, dur: 0.28, gain: 0.014 * vol }); });
    });
    S('purr', function (vol) {
      for (var i = 0; i < 12; i++) this.later(i * 70, function () { this.tone({ type: 'sawtooth', freq: 48, dur: 0.05, gain: 0.05 * vol }); });
    });
    S('whistle', function (vol) {
      for (var i = 0; i < 9; i++) this.later(i * 45, function () { this.tone({ type: 'square', freq: i % 2 ? 2350 : 2150, dur: 0.05, gain: 0.05 * vol }); });
    });
    S('click', function (vol) {
      this.tone({ type: 'square', freq: 900, freqEnd: 240, dur: 0.05, gain: 0.1 * vol });
      this.noise({ filter: 'bandpass', freq: 2600, dur: 0.03, gain: 0.08 * vol });
    });
    S('creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 190, freqEnd: 330, dur: 0.9, gain: 0.03 * vol });
      this.later(500, function () { this.tone({ type: 'sawtooth', freq: 330, freqEnd: 240, dur: 0.6, gain: 0.025 * vol }); });
    });
    S('giggle', function (vol) {
      [880, 990, 880, 1100, 990].forEach(function (f, i) { this.later(i * 85, function () { this.tone({ type: 'triangle', freq: f, freqEnd: f * 1.12, dur: 0.07, gain: 0.05 * vol }); }); }, this);
    });
    S('ratchet', function (vol) {
      for (var i = 0; i < 5; i++) this.later(i * 60, function () { this.noise({ filter: 'bandpass', freq: 1500, dur: 0.02, gain: 0.07 * vol }); this.tone({ type: 'square', freq: 260, dur: 0.02, gain: 0.03 * vol }); });
    });
    S('bell', function (vol) {
      [1318, 1976, 2637].forEach(function (f, i) { this.tone({ type: 'sine', freq: f, dur: 1.2 - i * 0.3, gain: (0.06 - i * 0.015) * vol }); }, this);
    });
    S('hooray', function (vol) {
      for (var i = 0; i < 10; i++) this.later(i * 60, function () { this.tone({ type: 'square', freq: 1200 + (i * 331) % 1400, freqEnd: 2200, dur: 0.06, gain: 0.02 * vol }); });
      [523, 659, 784, 1046].forEach(function (f, i) { this.later(120 + i * 120, function () { this.tone({ type: 'triangle', freq: f, dur: 0.3, gain: 0.07 * vol }); }); }, this);
    });
    S('snore', function (vol) {
      this.noise({ filter: 'lowpass', freq: 180, freqEnd: 420, dur: 0.9, gain: 0.06 * vol });
      this.later(1000, function () { this.tone({ type: 'sine', freq: 700, freqEnd: 420, dur: 0.6, gain: 0.018 * vol }); });
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var child = Rigs.child, point = Rigs.point, frame = Rigs.frame, clamp = Rigs.clamp, hash = Rigs.hash;
    var wander = Rigs.wander, approach = Rigs.approach, approachAngle = Rigs.approachAngle, rgb = Rigs.rgb;
    var smooth = function (k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
    var mod = function (a, n) { return ((a % n) + n) % n; };
    var dist = function (a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); };
    /* Every kind below is made through here: what is behind the camera,
       too far off to be made out, or under the floor while you are on it is
       not drawn, and the fine blocks only come out close to. */
    var kind = function (fn) {
      return function (spec, ctx) {
        var me = fn(spec, ctx), draw = me.draw, r = me.radius, reach = me.reach || 360, fine = me.fine || 72;
        if (me.always || r > 150) return me;
        me.draw = function (pen, t) {
          var e = pen.eye, a = me.at;
          if (!e) { draw(pen, t); return; }
          var dx = a[0] - e[0], dy = a[1] - e[1], dz = a[2] - e[2], flat = Math.sqrt(dx * dx + dz * dz), d = Math.sqrt(flat * flat + dy * dy);
          if (d > reach + r || (a[1] < -9 && e[1] > 3 && flat > 64 + r)) return;
          var v = d > r + 8 && ctx.viewer ? ctx.viewer() : null;
          if (v && v.dir && dx * v.dir[0] + dy * v.dir[1] + dz * v.dir[2] < -r) return;
          var was = pen.near; pen.near = d < fine + r; draw(pen, t); pen.near = was;
        };
        return me;
      };
    };
    var play = function (ctx, name, at, vol, range) {
      if (!ctx.sound) return;
      if (range) { var v = ctx.viewer ? ctx.viewer() : null; if (!v || dist(v.eye, at) > range) return; }
      ctx.sound('br_antfarm_' + name, at, vol || 1);
    };
    var carried = function (ctx) {
      var out = [];
      (ctx.flagSpots ? ctx.flagSpots() : []).forEach(function (f) { if (f.state === 'carried' && f.pos) out.push(f); });
      return out;
    };
    /* Who a creature at ``at`` looks at: whoever has a flag, however far (to
       ``far``), else the nearest player within ``near``. */
    var regard = function (ctx, at, far, near) {
      var best = null, bd = far;
      carried(ctx).forEach(function (f) { var d = dist(f.pos, at); if (d < bd) { bd = d; best = f.pos; } });
      if (best) return { p: best, flag: true };
      bd = near;
      (ctx.players ? ctx.players() : []).forEach(function (p) { var d = dist(p.pos, at); if (d < bd) { bd = d; best = p.pos; } });
      return best ? { p: best, flag: false } : null;
    };

    // ------------------------------------------------- the house's clock
    /* Two things happen to everybody at once, off the wall clock: the child
       taps on the glass (every ant stops dead and listens), and the bedroom
       door opens a crack (the child is suddenly not there). */
    var TAP_EVERY = 71, TAP_AT = 43, HOLD = 2.0, DOOR_EVERY = 163, DOOR_AT = 97, DOOR_FOR = 13;
    var sinceTap = function (t) { return mod(t - TAP_AT, TAP_EVERY); };
    var marching = function (t) {
      var n = Math.floor((t - TAP_AT) / TAP_EVERY), u = t - TAP_AT - n * TAP_EVERY;
      return t - n * HOLD - Math.min(u, HOLD);
    };
    var doorOpen = function (t) {
      var u = mod(t - DOOR_AT, DOOR_EVERY);
      return u > DOOR_FOR ? 0 : smooth(Math.min(1, u / 1.8, (DOOR_FOR - u) / 1.4));
    };
    var ducked = function (t) {
      var u = mod(t - DOOR_AT + 1.1, DOOR_EVERY);
      return u > DOOR_FOR + 2.6 ? 0 : smooth(Math.min(1, u / 0.7, (DOOR_FOR + 2.6 - u) / 1.6));
    };
    var SPOT = { p: [0, 0, 0], on: 0, oz: 0 };        // where the child's torch is pointing (the cat wants to know)
    var party = { at: -100, team: 'red' };     // the last capture

    // ============================================================== the ants
    /* Every ant on the farm is the same thirty-odd blocks.  A walk is baked
       once -- sixteen moments of it, each part's own turn and place -- so a
       column of them costs a few multiplications a block and nothing
       allocated.  Three legs down, three legs up, stepped by the ground
       covered, so no foot slides; three levels of detail. */
    var PH = 16, STRIDE = 5.2;
    var C_BODY = 0, C_BACK = 1, C_SHINE = 2, C_LEG = 3, C_WHITE = 4, C_DARK = 5;
    var TONES = {
      black: ['#1e1b2c', '#322d4a', '#b4bcf0', '#2a2638'], red: ['#7a2018', '#a03022', '#ffc0a8', '#5a1812'],
      blue: ['#1c3a86', '#2a52b0', '#b8dcff', '#142a62'], gold: ['#a8621a', '#d08a2a', '#fff0b0', '#7a4612'],
      ghost: ['#d8b070', '#e8c888', '#fff6d8', '#c89a58']
    };
    var palettes = {};
    var tones = function (name) {
      if (!palettes[name]) palettes[name] = (TONES[name] || TONES.black).concat(['#ffffff', '#0c0a14']).map(rgb);
      return palettes[name];
    };
    var bone = function (a, b, w, c) {          // a block from a to b, as the bake keeps it
      var dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], len = Math.sqrt(dx * dx + dy * dy + dz * dz);
      return { r: Rigs.rot(Math.atan2(Math.sqrt(dx * dx + dz * dz), dy), Math.atan2(dx, dz), 0),
               o: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], s: [w, len, w], c: c };
    };
    var block = function (o, s, c, rx, ry, rz) { return { r: Rigs.rot(rx || 0, ry || 0, rz || 0), o: o, s: s, c: c, still: !(rx || ry || rz) }; };
    var LEGS = [[1.7, 3.5, 4.3], [0.7, 4.2, 0.5], [-0.3, 3.7, -3.4]];     // hip z, foot x, foot z
    var leg = function (side, k, ph) {
      var L = LEGS[k], group = (k + (side > 0 ? 0 : 1)) % 2, u = mod(ph + group * 0.5, 1), A = STRIDE / 4;
      var z, y = 0;
      if (u < 0.5) z = A * (1 - 4 * u); else { var q = (u - 0.5) * 2; z = -A + 2 * A * smooth(q); y = Math.sin(q * PI) * 1.2; }
      var hip = [side * 0.8, 2.8, L[0]], foot = [side * L[1], y, L[2] + z];
      return [hip, [side * L[1] * 0.6, 4.3 + y * 0.5, (L[0] + foot[2]) * 0.55], foot];
    };
    var BAKED = null;
    var bake = function () {
      BAKED = [[], [], []];
      for (var p = 0; p < PH; p++) {
        var ph = p / PH, near = [], mid = [], far = [], s, k, bob = Math.sin(ph * TAU * 2) * 0.08;
        var gaster = block([0, 3.2 + bob, -3.5], [3.0, 2.6, 4.0], C_BODY, 0.14), back = block([0, 3.3 + bob, -3.4], [2.4, 3.1, 3.2], C_BACK, 0.14);
        var chest = block([0, 3.0 + bob, 0.7], [1.7, 1.7, 3.0], C_BODY), head = block([0, 3.35 + bob, 3.35], [2.5, 2.1, 2.2], C_BODY);
        near.push(gaster, back, chest, head, block([0, 3.55 + bob, -5.65], [1.7, 1.5, 0.9], C_BODY, 0.14),
                  block([0.62, 4.98 + bob, -3.3], [0.7, 0.1, 1.9], C_SHINE, 0.14), block([0, 2.7, -1.1], [0.8, 1.1, 0.9], C_BACK),
                  block([0, 3.75 + bob, 1.1], [1.1, 0.7, 1.6], C_BACK), block([0, 3.1 + bob, 3.7], [2.0, 1.7, 2.5], C_BACK),
                  block([0.6, 4.43 + bob, 3.4], [0.6, 0.1, 1.1], C_SHINE));
        mid.push(gaster, back, chest, head, block([0, 2.7, -1.1], [0.8, 1.0, 0.8], C_BODY));
        far.push(gaster, chest, head);
        for (s = -1; s <= 1; s += 2) {
          near.push(block([s * 0.92, 3.8 + bob, 4.5], [0.78, 0.9, 0.36], C_WHITE), block([s * 0.86, 3.76 + bob, 4.66], [0.36, 0.48, 0.12], C_DARK),
                    block([s * 0.52, 2.45 + bob, 5.2], [0.32, 0.4, 1.0], C_LEG, 0, -s * 0.36));
          mid.push(block([s * 0.92, 3.8 + bob, 4.4], [0.78, 0.9, 0.36], C_WHITE));
          var sway = Math.sin(ph * TAU + s) * 0.3;
          var elbow = [s * 1.3, 5.9, 5.0 + sway * 0.4], tip = [s * 1.7 + sway * 0.3, 5.1 + sway * 0.4, 7.0];
          near.push(bone([s * 0.6, 4.3, 4.0], elbow, 0.24, C_LEG), bone(elbow, tip, 0.18, C_LEG));
          mid.push(bone([s * 0.6, 4.3, 4.0], tip, 0.22, C_LEG));
          for (k = 0; k < 3; k++) {
            var j = leg(s, k, ph);
            near.push(bone(j[0], j[1], 0.44, C_LEG), bone(j[1], j[2], 0.32, C_LEG));
            mid.push(bone([j[1][0] * 0.5, j[1][1] * 0.86, j[1][2]], j[2], 0.42, C_LEG));
          }
        }
        for (k = 0; k < 3; k++) far.push(bone([-LEGS[k][1], 0.6, LEGS[k][2]], [LEGS[k][1], 0.6, LEGS[k][2]], 0.5, C_LEG));
        BAKED[0].push(near); BAKED[1].push(mid); BAKED[2].push(far);
      }
    };
    /* One ant: ``m`` is its turn (3x3, row-major), ``x y z`` the ground under
       it, ``k`` its size, ``ph`` how far through a stride it is. */
    var drawAnt = function (R, m, x, y, z, k, ph, pal, lod) {
      if (!BAKED) bake();
      var parts = BAKED[lod][Math.floor(mod(ph, 1) * PH) % PH];
      // the turn shared by every block that has none of its own
      var s0 = -m[5], ex = Math.asin(s0 > 1 ? 1 : (s0 < -1 ? -1 : s0)), ey = Math.atan2(m[2], m[8]), ez = Math.atan2(m[3], m[4]);
      for (var i = 0; i < parts.length; i++) {
        var q = parts[i], o = q.o, s = q.s, ax = ex, ay = ey, az = ez;
        if (!q.still) {
          var l = q.r, v = -(m[3] * l[2] + m[4] * l[5] + m[5] * l[8]);
          ax = Math.asin(v > 1 ? 1 : (v < -1 ? -1 : v));
          if (v > 0.99999 || v < -0.99999) {
            ay = Math.atan2(-(m[6] * l[0] + m[7] * l[3] + m[8] * l[6]), m[0] * l[0] + m[1] * l[3] + m[2] * l[6]); az = 0;
          } else {
            ay = Math.atan2(m[0] * l[2] + m[1] * l[5] + m[2] * l[8], m[6] * l[2] + m[7] * l[5] + m[8] * l[8]);
            az = Math.atan2(m[3] * l[0] + m[4] * l[3] + m[5] * l[6], m[3] * l[1] + m[4] * l[4] + m[5] * l[7]);
          }
        }
        R.pushRaw('box', x + (m[0] * o[0] + m[1] * o[1] + m[2] * o[2]) * k, y + (m[3] * o[0] + m[4] * o[1] + m[5] * o[2]) * k,
                  z + (m[6] * o[0] + m[7] * o[1] + m[8] * o[2]) * k, ax, ay, az, s[0] * k, s[1] * k, s[2] * k, pal[q.c], 1, 0,
                  q.c < 2 ? 1 : 0, 0, null, false);
      }
      return parts.length;
    };
    var lodAt = function (d, k) { d /= k || 1; return d < 78 ? 0 : (d < 190 ? 1 : 2); };

    /* What an ant has in its jaws, drawn in the ant's own frame ``f``. */
    var LOADS = {
      leaf: function (pen, f, i, t) {
        var g = child(f, [0, 5.0, 3.2], 0.12, 0, Math.sin(t * 2.3 + i) * 0.16 + (i % 2 ? 0.2 : -0.2)), c = ['#58c84c', '#7ade5a', '#3fae42', '#a8e05a'][i % 4];
        pen.part(g, 'box', [0, 2.4, 0], [0.22, 4.6, 5.4], c); pen.part(g, 'box', [0, 2.6, 0.3], [0.2, 5.6, 3.6], c);
        if (pen.near) { pen.part(g, 'box', [0, 2.6, 0.2], [0.34, 5.2, 0.3], '#c8f0a0'); pen.part(g, 'box', [0, 3.2, 1.2], [0.32, 0.26, 2.2], '#c8f0a0', { rx: -0.5 }); }
      },
      crumb: function (pen, f, i) { var s = 2.0 + (i % 3) * 0.4; pen.part(f, 'box', [0, 3.0, 6.2], [s, s * 0.9, s], i % 2 ? '#e2ac58' : '#c88a3a', { ry: i, rx: 0.2 }); if (pen.near) pen.part(f, 'box', [0.5, 3.9, 6.0], [1.1, 0.9, 1.2], '#f0c880', { ry: i * 2 }); },
      sugar: function (pen, f, i) { pen.part(f, 'box', [0, 3.2, 6.3], [2.5, 2.5, 2.5], '#fbf9f4', { dec: 'antfarm_sugar', dw: 1, rx: 0.12 }); },
      seed: function (pen, f, i) { pen.part(f, 'box', [0, 3.0, 6.0], [4.6, 1.3, 2.2], '#2c2620', { dec: 'antfarm_seed', dw: 1, rz: 0.1 }); },
      egg: function (pen, f) { pen.part(f, 'egg', [0, 3.2, 6.3], [2.0, 2.8, 2.0], '#fff4d8', { m: 'neon', rx: 0.5 }); },
      petal: function (pen, f, i, t) { pen.part(f, 'box', [0, 6.4, 3.0], [4.6, 0.2, 4.0], ['#ff8ac8', '#ffd23a', '#ffffff'][i % 3], { rx: -0.5, rz: Math.sin(t * 2 + i) * 0.14 }); },
      corn: function (pen, f) { pen.part(f, 'box', [0, 3.1, 6.2], [2.2, 2.2, 2.0], '#ffc42e'); pen.part(f, 'box', [0, 2.2, 6.2], [1.4, 0.7, 1.4], '#f8f6ee'); },
      carrot: function (pen, f) { pen.part(f, 'box', [0, 4.9, -1.0], [1.4, 1.4, 6.0], '#ff8a2a'); pen.part(f, 'box', [0, 5.3, -4.8], [2.2, 0.5, 2.2], '#58d04c', { ry: 0.6 }); },
      flag: function (pen, f, i, t) {
        pen.part(f, 'box', [0, 8.4, 0.6], [0.36, 9.4, 0.36], '#f0d6a4', { rx: -0.12 });
        for (var k = 0; k < 3; k++) pen.part(f, 'box', [0, 11.2 + Math.sin(t * 6 + k) * 0.2, -0.7 - k * 1.7], [0.16, 3.4, 1.8], k === 1 ? '#ffffff' : '#ffd23a', { ry: Math.sin(t * 6 + k * 1.1) * 0.3 });
      },
      brolly: function (pen, f) { pen.part(f, 'box', [0, 7.0, 1.0], [0.3, 5.4, 0.3], '#f0d6a4'); for (var k = 0; k < 3; k++) pen.part(f, 'box', [0, 9.4 + k * 0.5, 1.0], [6.4 - k * 2, 0.5, 6.4 - k * 2], k % 2 ? '#ffffff' : '#ff5a8a'); },
      pea: function (pen, f) { pen.part(f, 'box', [0, 3.2, 6.4], [2.8, 2.8, 2.8], '#6ad84a'); pen.part(f, 'box', [0.6, 4.7, 6.8], [0.8, 0.1, 0.8], '#e8ffd8'); },
      button: function (pen, f) { pen.part(f, 'box', [0, 5.6, -1.4], [5.0, 0.7, 5.0], '#5ac8ff', { rx: 0.1 }); if (pen.near) for (var k = 0; k < 4; k++) pen.part(f, 'box', [(k % 2 ? 1 : -1) * 0.8, 6.0, -1.4 + (k < 2 ? 0.8 : -0.8)], [0.7, 0.1, 0.7], '#1a4a7a', { rx: 0.1 }); }
    };
    var MIXED = ['crumb', 'seed', 'sugar', 'petal', 'crumb', 'pea', 'corn', 'crumb', 'button', 'brolly'];

    /* A way, sampled a unit at a time: where an ant is on it and how it
       stands -- over steps it leans into the climb, and on a wall its feet
       are to the wall.  ``ups`` are the ways up at each corner (the ground's
       if there are none). */
    var Way = function (pts, ups, loop) {
      var P0 = [], U0 = [], i, k, n;
      var last = pts.length - (loop ? 0 : 1);
      for (i = 0; i < last; i++) {
        var a = pts[i], b = pts[(i + 1) % pts.length], ua = ups ? ups[i] : [0, 1, 0], ub = ups ? ups[(i + 1) % pts.length] : ua;
        n = Math.max(1, Math.round(dist(a, b)));
        for (k = 0; k < n; k++) {
          var u = k / n; P0.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]);
          U0.push(u < 0.5 ? ua : ub);
        }
      }
      if (!loop) { P0.push(pts[pts.length - 1]); U0.push(ups ? ups[ups.length - 1] : [0, 1, 0]); }
      n = this.n = P0.length; this.loop = !!loop; this.len = loop ? n : n - 1;
      var at = function (list, j) { return list[loop ? mod(j, n) : clamp(j, 0, n - 1)]; };
      this.p = new Float64Array(n * 3); this.m = new Float32Array(n * 9);
      for (i = 0; i < n; i++) {
        var s = [0, 0, 0], q = [0, 0, 0];
        for (k = -2; k <= 2; k++) { var w = at(P0, i + k), v = at(U0, i + k); s[0] += w[0] / 5; s[1] += w[1] / 5; s[2] += w[2] / 5; q[0] += v[0]; q[1] += v[1]; q[2] += v[2]; }
        this.p[i * 3] = s[0]; this.p[i * 3 + 1] = s[1]; this.p[i * 3 + 2] = s[2];
        var f0 = at(P0, i - 4), f1 = at(P0, i + 4), fx = f1[0] - f0[0], fy = f1[1] - f0[1], fz = f1[2] - f0[2], l = Math.hypot(fx, fy, fz) || 1;
        fx /= l; fy /= l; fz /= l;
        var d = fx * q[0] + fy * q[1] + fz * q[2]; q[0] -= fx * d; q[1] -= fy * d; q[2] -= fz * d; l = Math.hypot(q[0], q[1], q[2]) || 1; q[0] /= l; q[1] /= l; q[2] /= l;
        // x = up x forward: the columns of the turn are x, up, forward
        var xx = q[1] * fz - q[2] * fy, xy = q[2] * fx - q[0] * fz, xz = q[0] * fy - q[1] * fx, o = i * 9, m = this.m;
        m[o] = xx; m[o + 1] = q[0]; m[o + 2] = fx; m[o + 3] = xy; m[o + 4] = q[1]; m[o + 5] = fy; m[o + 6] = xz; m[o + 7] = q[2]; m[o + 8] = fz;
      }
    };
    var M9 = new Float32Array(9);
    /* The turn and place at ``s`` along the way: writes M9, returns the point. */
    Way.prototype.at = function (s) {
      s = this.loop ? mod(s, this.len) : clamp(s, 0, this.len);
      var i = Math.floor(s), f = s - i, j = this.loop ? (i + 1) % this.n : Math.min(i + 1, this.n - 1), a = i * 9, c = j * 9;
      for (var k = 0; k < 9; k++) M9[k] = this.m[a + k] + (this.m[c + k] - this.m[a + k]) * f;
      a = i * 3; c = j * 3;
      return [this.p[a] + (this.p[c] - this.p[a]) * f, this.p[a + 1] + (this.p[c + 1] - this.p[a + 1]) * f, this.p[a + 2] + (this.p[c + 2] - this.p[a + 2]) * f];
    };

    /* A column of ants on their way: ``way`` its corners, ``n`` of them at
       ``v`` a second carrying ``load`` (between the fractions ``full`` of
       the way, if it is only one way that they carry).  They stop dead when
       the glass is tapped, and step aside for anybody who runs at them. */
    Rigs.register('antfarm_march', kind(function (spec, ctx) {
      var way = new Way(spec.way, spec.ups, spec.loop !== false), n = spec.n || 8, v = spec.v || 7, k = spec.s || 1;
      var pal = tones(spec.tone || 'black'), full = spec.full || [0, 1], lat = new Float32Array(n), side = new Float32Array(n);
      var gap = spec.gap || way.len / n, seed = spec.seed || 0, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], i, c;
      for (i = 0; i < way.n; i++) for (c = 0; c < 3; c++) { lo[c] = Math.min(lo[c], way.p[i * 3 + c]); hi[c] = Math.max(hi[c], way.p[i * 3 + c]); }
      var me = { at: [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2], radius: dist(lo, hi) / 2 + 8, kind: 'antfarm_march', last: 0 };
      me.draw = function (pen, t) {
        var eye = pen.eye, look = ctx.viewer ? ctx.viewer() : null, dir = look && look.dir, d0 = marching(t) * v + seed * 13.7;
        var dt = clamp(t - me.last, 0, 0.1), people = ctx.players ? ctx.players() : [], R = pen.r, still = sinceTap(t) < HOLD; me.last = t;
        for (var i = 0; i < n; i++) {
          var s = d0 + i * gap + (hash(i * 3.1 + seed) - 0.5) * gap * 0.3;
          if (!way.loop) s = mod(s, way.len);
          var p = way.at(s), dx = p[0] - eye[0], dy = p[1] - eye[1], dz = p[2] - eye[2], away = Math.sqrt(dx * dx + dy * dy + dz * dz);
          if (dir && away > 14 && dx * dir[0] + dy * dir[1] + dz * dir[2] < away * 0.25 - 10) continue;
          if (away > 620 || (p[1] < -9 && eye[1] > 3 && dx * dx + dz * dz > 3600)) continue;
          // somebody coming through: over to the side, whichever is quicker
          var want = 0;
          for (var q = 0; q < people.length; q++) {
            var e = people[q].pos, ex = e[0] - p[0], ey = e[1] - p[1], ez = e[2] - p[2], ed = Math.sqrt(ex * ex + ey * ey + ez * ez);
            if (ed < 9 * k + 2) { if (!side[i]) side[i] = ex * M9[0] + ey * M9[3] + ez * M9[6] > 0 ? -1 : 1; want = Math.max(want, 9 * k + 2 - ed); }
          }
          lat[i] += ((want ? side[i] * want * 0.6 : 0) - lat[i]) * (1 - Math.exp(-7 * dt));
          if (!want && Math.abs(lat[i]) < 0.05) side[i] = 0;
          var kk = k * (0.92 + hash(i * 7.7 + seed) * 0.18);
          if (!way.loop) { var at = mod(s, way.len), edge = Math.min(at, way.len - at); if (edge < 5) kk *= Math.max(0.05, edge / 5); }
          p[0] += M9[0] * lat[i]; p[1] += M9[3] * lat[i]; p[2] += M9[6] * lat[i];
          var lod = lodAt(away, kk);
          pen.count += drawAnt(R, M9, p[0], p[1], p[2], kk, s / (STRIDE * kk), pal, lod);
          var frac = way.loop ? mod(s, way.len) / way.len : 0.5;
          if (spec.load && lod < 2 && frac >= full[0] && frac <= full[1]) {
            var name = spec.load === 'mixed' ? MIXED[Math.floor(hash(i * 1.7 + seed) * MIXED.length)] : (spec.lead && i === n - 1 ? spec.lead : spec.load);
            if (LOADS[name]) LOADS[name](pen, { p: p, r: [M9[0], M9[1], M9[2], M9[3], M9[4], M9[5], M9[6], M9[7], M9[8]], s: kk }, i, still ? Math.floor(t) : t);
          }
        }
      };
      return me;
    }));

    /* A single ant stood somewhere and posed, in frames of its own: for the
       ones with something to do.  ``o``: turn and nod (the head), rear (up on
       the back legs), salute, wave (both front legs), jaw (open), big (a
       soldier's jaws), hat, tone, walk (a stride), droop (asleep), sit. */
    var figure = function (pen, f, t, o) {
      var c = TONES[o.tone] || TONES.black, seed = o.seed || 0, near = pen.near, s, k;
      if (!near) {
        var off = pen.away(f.p);
        if (off > 130) {                       // far off, it is an ant like any other
          pen.count += drawAnt(pen.r, f.r, f.p[0], f.p[1], f.p[2], f.s, 0.1, tones(o.tone), lodAt(off, f.s));
          return { body: f, head: child(f, [0, 3.2, 2.4], 0, 0, 0), hand: point(f, [-2.4, 2.6, 4.0]) };
        }
      }
      var breathe = Math.sin(t * 1.7 + seed * 2.1) * 0.06, B = child(f, [0, 2.6 + (o.lift || 0), -0.4], -(o.rear || 0), 0, 0);
      pen.part(B, 'box', [0, 0.5 + breathe, -3.1], [3.0, 2.6, 4.0], c[0], { rx: 0.14, m: 'metal' });
      pen.part(B, 'box', [0, 0.6 + breathe, -3.0], [2.4, 3.1, 3.2], c[1], { rx: 0.14, m: 'metal' });
      pen.part(B, 'box', [0, 0.0, -0.7], [0.8, 1.1, 0.9], c[1]);
      pen.part(B, 'box', [0, 0.35, 1.1], [1.7, 1.7, 3.0], c[0], { m: 'metal' });
      if (near) { pen.part(B, 'box', [0.62, 2.3 + breathe, -2.9], [0.7, 0.1, 1.9], c[2], { rx: 0.14 }); pen.part(B, 'box', [0, 1.1, 1.5], [1.1, 0.7, 1.6], c[1]); }
      var H = child(B, [0, 0.6, 2.7], (o.nod || 0) + (o.rear || 0) * 0.8 + (o.droop || 0), o.turn || 0, o.tilt || 0);
      pen.part(H, 'box', [0, 0.2, 1.0], [2.5, 2.1, 2.2], c[0], { m: 'metal' });
      pen.part(H, 'box', [0, 0.0, 1.35], [2.0, 1.7, 2.5], c[1], { m: 'metal' });
      var shut = o.droop || mod(t + seed * 1.7, 4.1 + seed % 2) < 0.13, big = o.big ? 1 : 0, jaw = (o.jaw || 0) + (big ? 0.2 : 0.1) + Math.max(0, Math.sin(t * 3.1 + seed)) * 0.1;
      for (s = -1; s <= 1; s += 2) {
        pen.part(H, 'box', [s * 0.92, shut ? 0.4 : 0.62, 2.15], [0.78, shut ? 0.18 : 0.9, 0.36], shut ? c[2] : '#ffffff');
        if (!shut) pen.part(H, 'box', [s * 0.92 + clamp((o.look || 0) * 0.3, -0.2, 0.2), 0.6, 2.32], [0.36, 0.48, 0.12], '#0c0a14');
        if (o.shades) pen.part(H, 'box', [s * 0.8, 0.62, 2.4], [1.3, 0.8, 0.2], '#16161e', { m: 'metal' });
        var J = child(H, [s * (0.5 + big * 0.35), -0.65, 2.4], 0, s * jaw, 0);
        pen.part(J, 'box', [0, 0, 0.55 + big * 0.6], [0.36 + big * 0.3, 0.44 + big * 0.2, 1.1 + big * 1.4], big ? c[1] : c[3]);
        if (big) pen.part(J, 'box', [-s * 0.42, 0, 1.9], [0.8, 0.5, 0.5], c[2]);
        var wig = Math.sin(t * (o.alarm ? 17 : 2.6) + s + seed) * (o.alarm ? 0.5 : 0.22) - (o.droop ? 0.6 : 0);
        var a0 = point(H, [s * 0.6, 1.2, 1.7]), a1 = point(H, [s * 1.4, 2.7 - (o.droop ? 1.4 : 0), 2.5 + wig * 0.4]), a2 = point(H, [s * 1.8 + wig * 0.4, 2.1 + wig - (o.droop ? 1.6 : 0), 4.3]);
        pen.rod(a0, a1, 0.24 * f.s, c[3], null, 'box'); pen.rod(a1, a2, 0.18 * f.s, c[3], null, 'box');
        for (k = 0; k < 3; k++) {
          var j = leg(s, k, o.walk !== undefined ? o.walk : 0.12 + (k % 2) * 0.02), hip = point(B, [s * 0.8, 0.2, LEGS[k][0] + 0.4]), knee = point(f, [j[1][0], j[1][1] + (o.lift || 0) * 0.6, j[1][2]]), foot = point(f, j[2]);
          var saluting = k === 0 && s < 0 && o.salute, waving = k === 0 && (o.wave || (o.rear && !o.salute));
          if (saluting) { knee = point(H, [-3.0, 0.4, 1.4]); foot = point(H, [-1.2, 1.5, 2.2]); }
          else if (waving) { var up = Math.sin(t * 9 + s * 1.4 + seed) * 0.6; knee = point(B, [s * 2.4, 1.6, 3.2]); foot = point(B, [s * (2.8 + up * 0.5), 4.6 + up, 3.8]); }
          else if (o.sit && k === 0) { knee = point(B, [s * 1.9, 0.2, 2.8]); foot = point(B, [s * 0.9, -0.4, 4.2]); }
          pen.rod(hip, knee, 0.46 * f.s, c[3], null, 'box'); pen.rod(knee, foot, 0.34 * f.s, c[3], null, 'box');
          if (k === 0 && s < 0) H.hand = foot;
        }
      }
      if (o.hat && HATS[o.hat]) HATS[o.hat](pen, child(H, [0, 1.25, 1.0], 0, 0, 0), o, t);
      return { body: B, head: H, hand: H.hand };
    };
    var HATS = {
      cap: function (pen, h, o) { var c = o.hatC || '#ff5a5a'; pen.part(h, 'box', [0, 0.3, 0], [2.4, 0.7, 2.2], c); pen.part(h, 'box', [0, 0.7, 0], [1.6, 0.5, 1.5], c); for (var k = 0; k < 8; k++) pen.part(h, 'box', [Math.sin(k * PI / 4) * 1.25, 0.05, Math.cos(k * PI / 4) * 1.15], [0.5, 0.36, 0.3], c, { ry: k * PI / 4 }); },
      cowboy: function (pen, h) { pen.part(h, 'box', [0, 0.1, 0], [4.2, 0.24, 3.0], '#a8703a'); pen.part(h, 'box', [2.0, 0.42, 0], [0.24, 0.6, 2.8], '#a8703a', { rz: -0.4 }); pen.part(h, 'box', [-2.0, 0.42, 0], [0.24, 0.6, 2.8], '#a8703a', { rz: 0.4 }); pen.part(h, 'box', [0, 0.95, 0], [1.9, 1.5, 1.7], '#b87c42'); pen.part(h, 'box', [0, 0.45, 0], [2.0, 0.4, 1.8], '#d8322a'); pen.part(h, 'box', [0, 1.75, 0], [0.5, 0.2, 1.3], '#8a5a2a'); },
      hard: function (pen, h) { pen.part(h, 'box', [0, 0.35, 0], [2.6, 0.9, 2.4], '#ffc21e'); pen.part(h, 'box', [0, 0.95, 0], [1.8, 0.4, 1.7], '#ffd23a'); pen.part(h, 'box', [0, 0.0, 0.5], [2.8, 0.2, 3.4], '#ffc21e'); pen.part(h, 'box', [0, 0.6, 1.3], [0.7, 0.6, 0.3], '#fff6c0', { m: 'neon' }); },
      crown: function (pen, h) { for (var k = 0; k < 4; k++) pen.part(h, 'box', [(k % 2 ? 1 : -1) * 0.9, 0.6, k < 2 ? 0.8 : -0.8], [0.4, 1.2, 0.4], '#ffd24a', { m: 'metal' }); pen.part(h, 'box', [0, 0.2, 0], [2.3, 0.5, 2.1], '#ffd24a', { m: 'metal' }); },
      bonnet: function (pen, h) { pen.part(h, 'box', [0, 0.2, -0.1], [2.7, 0.8, 2.3], '#ffffff'); pen.part(h, 'box', [0, 0.7, -0.2], [1.8, 0.5, 1.6], '#ffffff'); pen.part(h, 'box', [0, 0.3, 1.12], [0.8, 0.26, 0.1], '#ff5a6a'); pen.part(h, 'box', [0, 0.3, 1.13], [0.26, 0.8, 0.1], '#ff5a6a'); },
      peaked: function (pen, h) { pen.part(h, 'box', [0, 0.2, 0], [2.4, 0.5, 2.2], '#1c3a86'); pen.part(h, 'box', [0, 0.6, 0.1], [2.8, 0.4, 2.6], '#2a52b0', { rx: -0.1 }); pen.part(h, 'box', [0, 0.05, 1.4], [2.0, 0.14, 0.9], '#0c0a14', { rx: 0.2 }); pen.part(h, 'box', [0, 0.35, 1.13], [0.5, 0.4, 0.1], '#ffd24a', { m: 'metal' }); },
      bowler: function (pen, h) { pen.part(h, 'box', [0, 0.06, 0], [3.0, 0.22, 2.8], '#2a2a34'); pen.part(h, 'box', [0, 0.65, 0], [2.0, 1.0, 1.9], '#34343f'); pen.part(h, 'box', [0, 0.3, 0], [2.1, 0.3, 2.0], '#d8b84a'); }
    };

    // =========================================================== the soldiers
    /* On guard: big jaws, a bottle-top helmet in the nest's colour.  Watches
       whoever has a flag, wherever they are; drums and rears when its own is
       taken; salutes whoever wins.  ``nap`` is the one in the museum, who is
       asleep until there is a shot. */
    Rigs.register('antfarm_guard', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 14, kind: 'antfarm_guard', turn: 0, nod: 0, rear: 0, salute: 0, woke: -100, alarm: -100 };
      var seed = spec.seed || 0, team = spec.team, S1 = spec.s || 1;
      me.event = function (kind, msg) {
        var t = Rigs.clock();
        if (kind === 'flag_take' && msg && msg.team === team) { me.alarm = t; if (spec.drum) play(ctx, 'drum', spec.p, 1.6); }
        if (kind === 'shot' && msg && msg.from && spec.nap && dist(msg.from, spec.p) < 70) { if (t - me.woke > 6) play(ctx, 'chitter', spec.p, 1.4, 60); me.woke = t; }
      };
      me.update = function (dt, t) {
        var saw = regard(ctx, spec.p, 520, 46), turn = Math.sin(t * 0.35 + seed) * 0.5, nod = 0;
        me.sees = !!(saw && saw.flag);
        if (saw) {
          var v = Rigs.local(frame(spec.p, spec.yaw || 0, 1), [saw.p[0] - spec.p[0], saw.p[1] - spec.p[1], saw.p[2] - spec.p[2]]);
          turn = clamp(Math.atan2(v[0], v[2]), -1.15, 1.15); nod = clamp(-Math.atan2(v[1] - 2, Math.hypot(v[0], v[2])), -0.6, 0.6);
        }
        me.turn = approach(me.turn, turn, 6, dt); me.nod = approach(me.nod, nod, 6, dt);
        me.rear = approach(me.rear, t - me.alarm < 5 ? 0.5 : 0, 5, dt);
        me.salute = t - party.at > 0.3 && t - party.at < 6 ? 1 : 0;
      };
      me.draw = function (pen, t) {
        var asleep = spec.nap && t - me.woke > 9 && !me.sees, k = party.team === 'red' ? '#ff6a54' : '#63c0ff';
        var f = frame(spec.p, spec.yaw || 0, S1);
        var g = figure(pen, f, t, { big: !spec.nap, seed: seed, turn: asleep ? 0.2 : me.turn, nod: asleep ? 0 : me.nod, rear: me.rear, look: me.turn,
          alarm: t - me.alarm < 6 || me.sees, salute: me.salute, tone: spec.tone || team || 'black', hat: spec.hat || 'cap', hatC: TEAM_NEON[team] || '#ffd23a', droop: asleep ? 0.5 + Math.sin(t * 1.1) * 0.08 : 0, lift: asleep ? -1.4 : 0, jaw: me.sees ? 0.35 : 0 });
        if (asleep) for (var i = 0; i < 3; i++) { var u = mod(t * 0.4 + i / 3, 1); pen.part(g.head, 'box', [1.2 + u * 2.4 + Math.sin(u * 7) * 0.4, 2.2 + u * 5, 1.0], [0.3 + u * 0.7, 0.3 + u * 0.7, 0.12], '#e8ffe8', { a: 1 - u, m: 'neon', rz: 0.3 }); }
        else if (pen.near && spec.spear) { var h = g.hand; pen.rod([h[0], spec.p[1], h[2]], [h[0], spec.p[1] + 11, h[2]], 0.34, '#f0d6a4', null, 'box'); pen.part(frame([h[0], spec.p[1] + 11.6, h[2]], 0, 1), 'box', [0, 0, 0], [1.2, 1.2, 1.2], me.salute ? k : TEAM_NEON[team] || '#ffd23a', { m: 'neon', rx: 0.7, rz: 0.7 }); }
      };
      return me;
    }));

    // ============================================================== the Queen
    /* She breathes, looks about her, and every seven seconds or so lays: a
       squeeze goes down her, and an egg is on the cushion for the next nurse.
       Whoever has a flag, she looks at them; a capture pleases her. */
    Rigs.register('antfarm_queen', kind(function (spec, ctx) {
      var EVERY = spec.every || 6.5, me = { at: [spec.p[0], spec.p[1] + 10, spec.p[2]], radius: 60, reach: 620, fine: 60, kind: 'antfarm_queen', turn: 0, nod: 0, glad: -100, cross: -100 };
      var B = '#3d2c68', B2 = '#58428f', SH = '#e6dcff', GOLD = '#ffd24a', RED = '#c0203a';
      me.event = function (kind) {
        if (kind === 'flag_capture') { me.glad = Rigs.clock(); play(ctx, 'queen', spec.p, 2.2); }
        if (kind === 'flag_take') me.cross = Rigs.clock();
      };
      me.update = function (dt, t) {
        var head = [spec.p[0], spec.p[1] + 14, spec.p[2] + 26], saw = regard(ctx, head, 600, 60), turn = Math.sin(t * 0.23) * 0.5, nod = 0.06 + Math.sin(t * 0.31) * 0.08;
        if (saw) { turn = clamp(Math.atan2(saw.p[0] - head[0], saw.p[2] - head[2]), -0.95, 0.95); if (saw.p[2] < head[2] - 30) turn = saw.p[0] < head[0] ? -0.95 : 0.95; nod = clamp(-Math.atan2(saw.p[1] - head[1], Math.hypot(saw.p[0] - head[0], saw.p[2] - head[2])), -0.35, 0.55); }
        if (t - me.glad < 4) nod = Math.sin((t - me.glad) * 7) * 0.25;
        me.turn = approach(me.turn, turn, 2.6, dt); me.nod = approach(me.nod, nod, 2.6, dt);
        var lay = Math.floor(t / EVERY); if (me.lay !== undefined && lay !== me.lay) play(ctx, 'egg', [spec.p[0], spec.p[1] + 5, spec.p[2] - 38], 1.4, 80); me.lay = lay;
      };
      me.draw = function (pen, t) {
        var f = frame(spec.p, 0, 1), near = pen.near, u = mod(t, EVERY) / EVERY, s, i;
        // the squeeze: where along her it has got to
        var wave = -10 - 30 * u;
        var puff = function (z) { return 1 + Math.sin(t * 1.25) * 0.014 + 0.05 * Math.exp(-Math.pow((z - wave) / 5, 2)) * (u < 0.95 ? 1 : 0); };
        var tiers = [[-9.6, 4.0], [-14.2, 5.4], [-19.8, 6.0], [-25.8, 6.2], [-31.4, 5.2], [-36.0, 4.2]];
        for (i = 0; i < tiers.length; i++) {
          var q = tiers[i], k = puff(q[0]), w = i === 0 || i === 5 ? 19.4 : 23.0, h = i === 0 || i === 5 ? 12.2 : 13.8, y = i === 0 || i === 5 ? 8.7 : 9.2;
          pen.part(f, 'box', [0, y, q[0]], [w * k, h * (0.98 + (k - 1) * 0.6), q[1]], i % 2 ? B2 : B, { m: 'metal' });
          pen.part(f, 'box', [0, y + 0.4, q[0] - q[1] / 2 - 0.35], [w * 0.97, h * 0.97, 0.9], GOLD, { m: 'metal' });
          pen.part(f, 'box', [4.2, y + h / 2 + 0.24 * k, q[0]], [3.2, 0.3, q[1] * 0.62], SH);
          if (near) pen.part(f, 'box', [-5.4, y + h / 2 + 0.22 * k, q[0] + 0.4], [1.4, 0.26, q[1] * 0.4], SH);
        }
        // the egg: coming, come
        if (u > 0.86 || u < 0.5) { var e = u > 0.86 ? (u - 0.86) / 0.14 : 1; pen.part(f, 'egg', [0, 5.2 - 0.9 * e, -38.4 - 2.6 * e], [2.6, 3.6, 2.6], '#fff4d8', { m: 'neon', rx: 1.2 }); }
        // waist and chest, and her robe over them
        pen.part(f, 'box', [0, 10.2, -5.2], [6.0, 5.6, 3.6], B2); pen.part(f, 'box', [0, 10.3, -2.4], [4.3, 3.7, 3.2], B); pen.part(f, 'box', [0, 10.2, 0.6], [6.2, 5.4, 3.2], B2);
        pen.part(f, 'box', [0, 12.1, 8.4], [10.0, 8.3, 13.6], B, { m: 'metal' }); pen.part(f, 'box', [0, 15.4, 7.4], [7.0, 2.6, 9.4], B2, { m: 'metal' });
        pen.part(f, 'box', [0, 16.95, 5.0], [11.4, 0.5, 11.0], RED); pen.part(f, 'box', [0, 16.98, -1.4], [12.0, 0.8, 1.8], '#ffffff'); pen.part(f, 'box', [0, 16.98, 11.2], [12.0, 0.8, 1.6], '#ffffff');
        for (s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 5.6, 14.6, 4.9], [0.5, 5.0, 11.0], RED); pen.part(f, 'box', [s * 5.72, 12.0, 4.9], [0.6, 0.9, 11.6], '#ffffff'); }
        if (near) for (i = 0; i < 6; i++) pen.part(f, 'box', [-4.4 + i * 1.76, 17.0, -1.4], [0.4, 0.86, 0.8], '#2a2436');
        // the head: the crown, long lashes, a small and dangerous smile
        var glad = t - me.glad < 5, H = child(f, [0, 13.8, 20.0], me.nod, me.turn, Math.sin(t * 0.6) * 0.03);
        pen.part(H, 'box', [0, 0, 1.6], [12.4, 9.6, 9.4], B, { m: 'metal' }); pen.part(H, 'box', [0, -0.6, 3.0], [10.4, 7.6, 9.4], B2, { m: 'metal' }); pen.part(H, 'box', [3.4, 4.9, 1.6], [2.6, 0.3, 4.6], SH);
        var shut = mod(t, 5.3) < 0.16 || glad && mod(t, 1.4) < 0.7;
        for (s = -1; s <= 1; s += 2) {
          pen.part(H, 'box', [s * 3.7, 1.3, 7.9], [3.6, shut ? 0.7 : 4.2, 0.6], shut ? SH : '#ffffff');
          if (!shut) { pen.part(H, 'box', [s * 3.7 + me.turn * 0.8, 1.2, 8.24], [1.9, 2.6, 0.2], '#7a3ae0'); pen.part(H, 'box', [s * 3.7 + me.turn * 0.9, 1.1, 8.4], [1.0, 1.7, 0.16], '#0c0a14'); pen.part(H, 'box', [s * 3.7 + me.turn * 0.9 + 0.4, 1.8, 8.5], [0.5, 0.5, 0.1], '#ffffff'); }
          for (i = 0; i < 3; i++) pen.part(H, 'box', [s * (2.8 + i * 1.3), 3.6 + i * 0.12, 8.3], [0.32, 1.5, 0.32], '#0c0a14', { rz: -s * (0.1 + i * 0.35), rx: 0.5 });
          pen.part(H, 'box', [s * 4.6, -1.7, 7.9], [1.9, 1.1, 0.3], '#e0608a');
          var J = child(H, [s * 2.2, -3.6, 6.6], 0.1, s * (0.12 + Math.max(0, Math.sin(t * 1.1)) * 0.16), 0); pen.part(J, 'box', [0, 0, 1.7], [1.5, 1.5, 3.6], '#7a64b4', { m: 'metal' }); pen.part(J, 'box', [-s * 0.6, 0, 3.6], [1.4, 1.1, 0.9], SH);
          var sw = Math.sin(t * 1.4 + s) * 0.8, a0 = point(H, [s * 3.0, 4.6, 4.0]), a1 = point(H, [s * 6.0 + sw * 0.4, 11.0, 7.0]), a2 = point(H, [s * 8.0 + sw, 9.4 + sw * 0.5, 14.0]);
          pen.rod(a0, a1, 0.9, B2, null, 'box'); pen.rod(a1, a2, 0.6, B2, null, 'box'); pen.part(frame(a2, 0, 1), 'box', [0, 0, 0], [1.4, 1.4, 1.4], '#ff9af0', { m: 'neon', rx: t, ry: t * 0.7 });
        }
        var C = child(H, [0, 4.8, 0.6], -0.06, 0, 0); pen.part(C, 'box', [0, 0.7, 0], [9.0, 1.5, 7.4], GOLD, { m: 'metal' });
        for (i = 0; i < 5; i++) { var cx = -3.8 + i * 1.9; pen.part(C, 'box', [cx, 2.2 + (i === 2 ? 0.7 : 0), 3.1], [1.1, 2.2 + (i === 2 ? 1.4 : 0), 1.1], GOLD, { m: 'metal' }); pen.part(C, 'box', [cx, 2.2, -3.1], [1.1, 2.0, 1.1], GOLD, { m: 'metal' }); if (near) pen.part(C, 'box', [cx, 3.7 + (i === 2 ? 1.4 : 0), 3.1], [0.9, 0.9, 0.9], SPRINKLES[i], { m: 'neon', rx: 0.6, rz: 0.6 }); }
      };
      return me;
    }));

    /* Strings of dew hung from the dome, each drop with a light in it; they
       swing when the glass is tapped. */
    Rigs.register('antfarm_dew', kind(function (spec) {
      var me = { at: [spec.p[0], spec.p[1] - 5, spec.p[2]], radius: 18, reach: 220, kind: 'antfarm_dew' }, c = spec.c || '#ff8ae8', seed = spec.seed || 0, L = spec.len || 9;
      me.draw = function (pen, t) {
        var u = sinceTap(t), swing = 0.05 + (u < 14 ? 0.32 * Math.exp(-u * 0.32) : 0);
        for (var i = 0; i < 7; i++) {
          var a = i * 2.399 + seed, r = i ? 1.2 + (i % 3) * 1.3 : 0, len = L * (0.55 + hash(i * 3.3 + seed) * 0.5), sx = Math.sin(t * 1.7 + i) * swing, sz = Math.cos(t * 1.5 + i * 1.3) * swing;
          var top = [spec.p[0] + Math.sin(a) * r, spec.p[1] + 0.1, spec.p[2] + Math.cos(a) * r], end = [top[0] + sx * len, top[1] - len, top[2] + sz * len];
          pen.rod(top, end, 0.12, '#f4f0ff', null, 'box'); var f = frame(end, 0, 1); pen.part(f, 'teardrop', [0, -0.5, 0], [1.1, 1.7, 1.1], i % 2 ? c : '#9ae8ff', { m: 'neon' });
          if (pen.near) { var mid = [top[0] + (end[0] - top[0]) * 0.55, top[1] - len * 0.55, top[2] + (end[2] - top[2]) * 0.55]; pen.part(frame(mid, t + i, 1), 'gem', [0, 0, 0], [0.5, 0.5, 0.5], '#ffe08a', { m: 'neon' }); }
        }
      };
      return me;
    }));

    // ============================================= nurseries and hatcheries
    /* A paper mobile over the pads: stars, a moon, and (for the nerves) an
       anteater. */
    Rigs.register('antfarm_mobile', kind(function (spec) {
      var me = { at: spec.p, radius: 12, reach: 150, kind: 'antfarm_mobile' };
      me.draw = function (pen, t) {
        var f = frame(spec.p, t * 0.3 + (spec.seed || 0), 1); pen.part(f, 'box', [0, -1.0, 0], [0.12, 2.0, 0.12], '#ffffff'); pen.part(f, 'box', [0, -2.0, 0], [10, 0.24, 0.24], '#ff9ab8'); pen.part(f, 'box', [0, -2.0, 0], [0.24, 0.24, 10], '#8ad8ff');
        [[4.6, 0, '#ffe08a', 'star'], [-4.6, 0, '#ffffff', 'crescent'], [0, 4.6, '#ff9ab8', 'heart'], [0, -4.6, '#c8a0ff', 'star']].forEach(function (q, i) {
          var g = child(f, [q[0], -2.0, q[1]], 0, t * 1.1 + i, 0); pen.part(g, 'box', [0, -0.9, 0], [0.08, 1.8, 0.08], '#ffffff'); pen.part(g, q[3], [0, -2.6, 0], [2.0, 2.0, 0.4], q[2], { m: 'neon' });
        });
      };
      return me;
    }));

    /* Grubs, tucked in and wriggling, one of them always about to sit up; and
       the nurse who reads to them, a page at a time. */
    Rigs.register('antfarm_grubs', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 20, reach: 130, blocks: true, kind: 'antfarm_grubs' }, beds = spec.beds;
      me.draw = function (pen, t) {
        for (var i = 0; i < beds.length; i++) {
          var b = beds[i], up = smooth(Math.sin(t * 0.5 + i * 2.1) * 3 - 2.2), f = frame(b, spec.yaws ? spec.yaws[i] : 0, 1);
          for (var k = 0; k < 4; k++) { var y = 0.8 + Math.abs(Math.sin(t * 2.2 + k * 0.9 + i)) * 0.16 + (k === 3 ? up * 1.5 : (k === 2 ? up * 0.6 : 0)); pen.part(f, 'box', [0, y, 1.8 - k * 1.25], [1.7 - Math.abs(k - 1.4) * 0.18, 1.5, 1.4], k % 2 ? '#fff6e4' : '#ffe4c0', { m: 'neon' }); }
          var h = child(f, [0, 1.0 + up * 1.5, -3.1], -0.3 * up, Math.sin(t * 0.8 + i) * 0.3, 0); pen.part(h, 'box', [0, 0, 0], [1.5, 1.4, 1.1], '#ffd0a0');
          for (var s = -1; s <= 1; s += 2) pen.part(h, 'box', [s * 0.4, 0.2, -0.58], [0.3, mod(t + i, 3.7) < 0.2 ? 0.06 : 0.4, 0.1], '#1c1a28');
          if (i % 3 === 0) { pen.part(h, 'box', [0, 0.85, 0.1], [1.2, 0.4, 1.1], '#8ad8ff'); pen.part(h, 'box', [0.8, 0.9, 0.1], [0.5, 0.3, 0.3], '#ffffff'); }
        }
      };
      return me;
    }));
    Rigs.register('antfarm_reader', kind(function (spec) {
      var me = { at: spec.p, radius: 12, reach: 150, blocks: true, kind: 'antfarm_reader' };
      me.draw = function (pen, t) {
        var f = frame(spec.p, spec.yaw || 0, 0.9), up = Math.sin(t * 0.7) > 0.86, g = figure(pen, f, t, { hat: 'bonnet', nod: up ? 0 : 0.42, turn: up ? Math.sin(t * 2) * 0.5 : 0, seed: 3, sit: true, tone: spec.tone });
        var b = child(f, [0, 3.4, 5.6], -0.7, 0, 0), flip = clamp(mod(t, 6) - 5, 0, 1); pen.part(b, 'box', [-1.05, 0, 0], [2.0, 0.2, 2.8], '#e0486a', { rz: 0.12 }); pen.part(b, 'box', [1.05, 0, 0], [2.0, 0.2, 2.8], '#e0486a', { rz: -0.12 });
        pen.part(b, 'box', [-1.0, 0.16, 0], [1.8, 0.14, 2.5], '#fffdf4', { rz: 0.12 }); pen.part(b, 'box', [1.0, 0.16, 0], [1.8, 0.14, 2.5], '#fffdf4', { rz: -0.12 });
        if (flip > 0) { var pg = child(b, [0, 0.3, 0], 0, 0, flip * PI); pen.part(pg, 'box', [0.9, 0, 0], [1.7, 0.05, 2.4], '#ffffff'); }
        return g;
      };
      return me;
    }));

    // ============================================================ the granary
    /* A bucket on a string, up and down past the ledge: seed up, nothing
       much down. */
    Rigs.register('antfarm_hoist', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 30, kind: 'antfarm_hoist' }, H = spec.h || 18, EV = 11;
      me.update = function (dt, t) { var k = Math.floor(t / EV); if (me.k !== undefined && k !== me.k) play(ctx, 'ratchet', spec.p, 1.2, 60); me.k = k; };
      me.draw = function (pen, t) {
        var u = mod(t, EV) / EV, y = u < 0.45 ? smooth(u / 0.4) : (u < 0.55 ? 1 : 1 - smooth((u - 0.55) / 0.4)), at = [spec.p[0] + Math.sin(t * 1.3) * 0.3, spec.p[1] - H + y * (H - 7), spec.p[2]], f = frame(at, t * 0.2, 1);
        pen.rod(spec.p, [at[0], at[1] + 3.2, at[2]], 0.2, '#fff6dc', null, 'box'); pen.part(frame(spec.p, 0, 1), 'cyl', [0, 0, 0], [2.4, 0.9, 2.4], '#b8843a', { rz: PI / 2, ry: t });
        pen.part(f, 'cyl', [0, 0, 0], [4.4, 3.0, 4.4], SPRINKLES[2]); pen.part(f, 'cyl', [0, 1.5, 0], [4.8, 0.5, 4.8], '#ffffff'); pen.part(f, 'box', [0, 2.6, 0], [0.3, 1.8, 3.8], '#ffffff');
        if (u < 0.56) for (var i = 0; i < 4; i++) pen.part(f, 'box', [Math.sin(i * 1.6) * 1.0, 1.9, Math.cos(i * 1.6) * 1.0], [1.5, 1.3, 1.5], '#ffc42e', { ry: i });
      };
      return me;
    }));
    /* Popcorn: a kernel in the warm corner goes off now and then. */
    Rigs.register('antfarm_pop', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 26, kind: 'antfarm_pop' }, EV = spec.every || 5.3, seed = spec.seed || 0;
      me.update = function (dt, t) { var k = Math.floor((t + seed) / EV); if (me.k !== undefined && k !== me.k) play(ctx, 'click', spec.p, 1.6, 50); me.k = k; };
      me.draw = function (pen, t) {
        var u = mod(t + seed, EV), k = Math.floor((t + seed) / EV); if (u > 1.7) return;
        var a = hash(k) * TAU, d = 3 + hash(k * 2.3) * 5, y = 17 * u * (1 - u / 1.7) * 1.4;
        pen.part(frame([spec.p[0] + Math.sin(a) * d * u, spec.p[1] + y, spec.p[2] + Math.cos(a) * d * u], u * 5, 1 + Math.min(1, u * 6)), 'box', [0, 0, 0], [1.0, 1.0, 1.0], '#fff6d8', { rx: u * 7 }); if (u < 0.2) pen.part(frame(spec.p, 0, 1), 'sph', [0, 0.6, 0], [3 * u * 6, 3 * u * 6, 3 * u * 6], '#fff0a0', { m: 'neon', a: 0.5 });
      };
      return me;
    }));

    // ===================================================== the fungus garden
    /* Spores: pink sparks let go by the toadstools, going up on the warm. */
    Rigs.register('antfarm_spores', kind(function (spec) {
      var a = spec.half || [22, 26], H = spec.h || 24, n = spec.n || 46, me = { at: [spec.p[0], spec.p[1] + H / 2, spec.p[2]], radius: 40, reach: 110, kind: 'antfarm_spores' }, cs = ['#ffb0f0', '#fff0a0', '#ff7ad8', '#d8a0ff'];
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var u = mod(t * (0.03 + hash(i * 1.3) * 0.04) + hash(i * 5.1), 1), x = (hash(i * 2.7) - 0.5) * 2 * a[0] + wander(t * 0.6, i) * 2.4, z = (hash(i * 3.9) - 0.5) * 2 * a[1] + wander(t * 0.5, i + 40) * 2.4, s = 0.16 + hash(i * 7.1) * 0.24;
          pen.part(frame([spec.p[0] + x, spec.p[1] + u * H, spec.p[2] + z], 0, 1), 'box', [0, 0, 0], [s, s, s], cs[i % 4], { m: 'neon', a: Math.min(1, Math.sin(u * PI) * 2) * (0.55 + 0.4 * Math.sin(t * 3 + i)), rx: t + i, ry: t * 0.7 });
        }
      };
      return me;
    }));
    /* A light that comes and goes under a toadstool's cap. */
    Rigs.register('antfarm_gills', kind(function (spec) {
      var me = { at: spec.p, radius: 14, reach: 160, kind: 'antfarm_gills' }, w = spec.w || 8, c = spec.c || '#ffb8f4';
      me.draw = function (pen, t) { var k = 0.5 + 0.5 * Math.sin(t * 0.9 + (spec.seed || 0)); pen.part(frame(spec.p, 0, 1), 'cone', [0, -(spec.h || 7) / 2, 0], [w * (1.1 + k * 0.2), spec.h || 7, w * (1.1 + k * 0.2)], c, { m: 'neon', a: 0.05 + 0.07 * k }); };
      return me;
    }));

    // ====================================================== the honeypot ants
    /* Hung by their feet from the cellar roof with the colony's whole larder
       inside them, glowing.  The sign says not to tickle them.  They would
       very much like you to. */
    Rigs.register('antfarm_honeypots', kind(function (spec, ctx) {
      var me = { at: [spec.p[0], spec.p[1] - 8, spec.p[2]], radius: 46, blocks: true, kind: 'antfarm_honeypots' }, spots = spec.spots, shy = new Float32Array(spots.length);
      me.update = function (dt, t) {
        var people = ctx.players ? ctx.players() : [];
        for (var i = 0; i < spots.length; i++) {
          var close = false; for (var q = 0; q < people.length; q++) if (Math.hypot(people[q].pos[0] - spots[i][0], people[q].pos[2] - spots[i][2]) < 6 && Math.abs(people[q].pos[1] - spots[i][1]) < 16) close = true;
          if (close && shy[i] < 0.05) play(ctx, 'giggle', spots[i], 1.6, 60); shy[i] = approach(shy[i], close ? 1 : 0, close ? 9 : 1.4, dt);
        }
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < spots.length; i++) {
          var k = shy[i], sw = Math.sin(t * (0.8 + k * 9) + i * 1.9) * (0.05 + k * 0.12), f = child(frame(spots[i], i * 1.7, 1), [0, 0, 0], sw, 0, Math.cos(t * (0.7 + k * 8) + i) * (0.05 + k * 0.1)), g = 0.94 + 0.05 * Math.sin(t * 1.1 + i);
          for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.8, -0.7, 0.5], [0.2, 1.5, 0.2], '#4a2a10', { rz: s * 0.4 }); if (pen.near) pen.part(f, 'box', [s * 0.8, -0.7, -0.5], [0.2, 1.5, 0.2], '#4a2a10', { rz: s * 0.4 }); }
          pen.part(f, 'box', [0, -1.7, 0], [1.2, 1.1, 2.0], '#6a3a14'); pen.part(f, 'box', [0, -1.6, 1.6], [1.4, 1.2, 1.2], '#7a4418'); pen.part(f, 'box', [0.4, -1.4, 2.22], [0.3, 0.4, 0.08], '#ffffff'); pen.part(f, 'box', [-0.4, -1.4, 2.22], [0.3, 0.4, 0.08], '#ffffff');
          pen.part(f, 'box', [0, -4.6, -0.6], [4.4 * g, 4.4 * g, 4.4 * g], '#ffb42a', { m: 'neon' }); pen.part(f, 'box', [0, -4.6, -0.6], [5.0 * g, 3.2 * g, 3.4 * g], '#ff9a1a', { m: 'neon' }); pen.part(f, 'box', [0, -4.6, -0.6], [3.4 * g, 3.3 * g, 5.0 * g], '#ff9a1a', { m: 'neon' });
          pen.part(f, 'box', [0, -2.4, -0.6], [2.4, 0.4, 2.4], '#5a2e0e'); pen.part(f, 'box', [1.2, -3.4, 1.62], [0.8, 1.2, 0.1], '#fff6d0');
        }
      };
      return me;
    }));

    // =================================================== the crumb exchange
    /* The dealers: up on their hind legs, waving, slips of paper going up in
       the air; and the scales behind them, which keep the score -- a cube of
       sugar on a pan for every flag brought home. */
    Rigs.register('antfarm_dealers', kind(function (spec) {
      var me = { at: [spec.p[0], 4, spec.p[2]], radius: 60, reach: 200, fine: 20, blocks: true, kind: 'antfarm_dealers' }, L = spec.dealers;
      me.draw = function (pen, t) {
        var mad = t - party.at < 8, i;
        for (i = 0; i < L.length; i++) {
          var q = L[i], shout = mad || Math.sin(t * 0.9 + i * 2.3) > -0.1;
          figure(pen, frame(q.p, q.yaw, 0.8), t, { seed: i * 1.9, rear: shout ? 0.95 : 0.1, wave: shout, turn: Math.sin(t * 1.3 + i) * 0.5, tone: ['black', 'red', 'blue', 'gold'][i % 4], hat: i % 3 === 0 ? 'bowler' : '', jaw: shout ? Math.abs(Math.sin(t * 8 + i)) * 0.5 : 0 });
        }
        for (i = 0; i < 26; i++) {
          var u = mod(t * (0.16 + hash(i) * 0.1) + hash(i * 3.7), 1), y = 8.5 * Math.sin(u * PI) * (0.6 + hash(i * 1.9) * 0.6) * (mad ? 1.3 : 1);
          pen.part(frame([spec.p[0] + (hash(i * 2.1) - 0.5) * 72 + wander(t, i) * 3, 1.2 + y, spec.p[2] + (hash(i * 4.3) - 0.5) * 36], 0, 1), 'box', [0, 0, 0], [0.9, 0.04, 0.6], ['#ffffff', '#ffe08a', '#ff9ab8'][i % 3], { rx: t * 2 + i, ry: i, rz: Math.sin(t * 3 + i) });
        }
      };
      return me;
    }));
    Rigs.register('antfarm_scales', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 14, kind: 'antfarm_scales', tilt: 0, n: { red: 0, blue: 0 } };
      me.event = function (kind, msg) { if (kind === 'flag_capture' && msg && me.n[msg.team] !== undefined) { me.n[msg.team]++; play(ctx, 'bell', spec.p, 2.4, 160); } if (kind === 'relay_area') me.n = { red: 0, blue: 0 }; };
      me.update = function (dt, t) { me.tilt = approach(me.tilt, clamp((me.n.red - me.n.blue) * 0.13, -0.32, 0.32) + Math.sin(t * 1.1) * 0.03, 2, dt); };
      me.draw = function (pen, t) {
        var f = frame(spec.p, 0, 1), beam = child(f, [0, 0, 0], 0, 0, me.tilt); pen.part(beam, 'box', [0, 0, 0], [17, 0.9, 1.1], '#ffd24a', { m: 'metal' }); pen.part(f, 'box', [0, 1.2, 0], [1.6, 2.0, 1.6], '#ffd24a', { m: 'metal' });
        [['red', -1], ['blue', 1]].forEach(function (q) {
          var h = point(beam, [q[1] * 8, 0, 0]), g = frame([h[0], h[1] - 4.0, h[2]], 0, 1); for (var s = -1; s <= 1; s += 2) pen.rod(h, point(g, [s * 1.9, 0.3, 0]), 0.12, '#f8e8a0', null, 'box');
          pen.part(g, 'cyl', [0, 0, 0], [4.6, 0.5, 4.6], TEAM_NEON[q[0]]); pen.part(g, 'cyl', [0, 0.3, 0], [4.0, 0.2, 4.0], TEAM[q[0]]);
          for (var i = 0; i < Math.min(5, me.n[q[0]]); i++) pen.part(g, 'box', [i % 2 ? 0.95 : -0.95, 1.2 + (i > 1 ? 1.7 : 0) + (i > 3 ? 1.7 : 0), 0], [1.6, 1.6, 1.6], '#fbf9f4', { dec: 'antfarm_sugar', dw: 1, ry: i * 0.2 });
        });
      };
      return me;
    }));

    /* The gallery: a row of them on the benches, glasses up, watching the
       child the way the child watches them.  They all lean as it moves, they
       all duck when it taps, and a crumb gets a standing ovation. */
    Rigs.register('antfarm_audience', kind(function (spec) {
      var me = { at: spec.p, radius: 30, reach: 190, fine: 30, blocks: true, kind: 'antfarm_audience' }, S0 = spec.seats;
      me.draw = function (pen, t) {
        var u = sinceTap(t), duck = u < 2.2 ? 1 : 0, up = t - party.at < 7, lx = SPOT.on ? clamp(SPOT.p[0] * 0.8, -205, 205) : 0;
        for (var i = 0; i < S0.length; i++) {
          var p = S0[i], f = frame(p, 0, 0.7), look = clamp(Math.atan2(lx - p[0], 200) + Math.sin(t * 0.6 + i) * 0.12, -0.9, 0.9), g = figure(pen, f, t, { seed: i * 2.3, rear: up ? 1.0 : 0.55, wave: up, sit: !up, turn: look, nod: duck ? 0.5 : -0.3, lift: duck ? -0.9 : 0, tone: ['black', 'gold', 'red', 'blue', 'black'][i % 5], hat: ['bowler', '', 'bonnet', '', 'crown'][i % 5] });
          if (pen.near && !up && i % 2 === 0) for (var s = -1; s <= 1; s += 2) pen.part(g.head, 'box', [s * 0.8, 0.6, 3.0], [1.0, 1.0, 1.5], '#ffd24a', { m: 'metal' });
          if (i % 3 === 1) { pen.part(f, 'box', [3.0, 1.4, 3.0], [2.0, 2.6, 2.0], '#ffffff'); pen.part(f, 'box', [3.0, 1.4, 4.02], [0.7, 2.6, 0.1], '#e0342a'); pen.part(f, 'box', [3.0, 2.9, 3.0], [1.8, 0.7, 1.8], '#fff0c0'); }
        }
      };
      return me;
    }));
    /* The crossing on the rift road: a real lollipop, and the whole column
       of leaf-cutters waiting for it to go down. */
    Rigs.register('antfarm_crossing', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 14, blocks: true, kind: 'antfarm_crossing', up: 0 };
      me.update = function (dt, t) { var near = (ctx.players ? ctx.players() : []).some(function (p) { return dist(p.pos, spec.p) < 34; }); me.up = approach(me.up, near || mod(t, 17) < 6 ? 1 : 0, 5, dt); };
      me.draw = function (pen, t) {
        var f = frame(spec.p, spec.yaw || 0, 0.86), g = figure(pen, f, t, { hat: 'peaked', turn: Math.sin(t * 0.9) * 0.7, rear: 0.12 + me.up * 0.3, tone: 'gold', seed: 6 }), at = point(f, [-3.6, 0, 3.4]), h = 8.4 + me.up * 3.4, d = frame([at[0], spec.p[1] + h, at[2]], spec.yaw || 0, 1);
        pen.rod([at[0], spec.p[1] + 0.2 + me.up * 2.6, at[2]], [at[0], spec.p[1] + h, at[2]], 0.5, '#ffffff', null, 'box'); pen.part(d, 'disc', [0, 1.8, 0], [6.2, 6.2, 1.1], '#ff3a5a'); for (var s = -1; s <= 1; s += 2) pen.part(d, 'box', [0, 1.8, s * 0.56], [4.6, 1.9, 0.1], '#ffffff', { dec: 't~STOP~#ffffff~#c4281c~2.40', ry: s < 0 ? PI : 0 });
        pen.part(g.body, 'box', [0, 0.45, 1.1], [2.0, 1.1, 2.2], '#e8ff3a', { m: 'neon' });
      };
      return me;
    }));

    // ================================================================ the pool
    /* The dropper: a drop swells for seven seconds, lets go, and the pool
       jumps to meet it. */
    var DROP = 9;
    var dropping = function (t) {               // -1..0 swelling, 0..1 falling, then how long since it hit
      var u = mod(t, DROP); return u < 6.6 ? { swell: u / 6.6 } : (u < 7.6 ? { fall: u - 6.6 } : { hit: u - 7.6 });
    };
    Rigs.register('antfarm_drop', kind(function (spec, ctx) {
      var top = spec.p, y1 = spec.water, H = top[1] - y1, me = { at: [top[0], (top[1] + y1) / 2, top[2]], radius: 50, reach: 620, kind: 'antfarm_drop' };
      me.update = function (dt, t) { var k = Math.floor((t - 7.6) / DROP); if (me.k !== undefined && k !== me.k) play(ctx, 'drip', [top[0], y1, top[2]], 2.6, 170); me.k = k; };
      me.draw = function (pen, t) {
        var d = dropping(t), f, i, c = '#8af0ff';
        if (d.swell !== undefined) {
          var s = 1.2 + 4.6 * smooth(d.swell), sag = 1 + 0.35 * d.swell + Math.sin(t * 5) * 0.03; f = frame([top[0], top[1] - s * 0.5 * sag, top[2]], 0, 1);
          pen.part(f, 'teardrop', [0, 0, 0], [s, s * 1.3 * sag, s], c, { m: 'glass', a: 0.72 }); pen.part(f, 'sph', [s * 0.2, -s * 0.1, s * 0.3], [s * 0.2, s * 0.3, s * 0.1], '#ffffff', { m: 'neon', a: 0.9 });
        } else if (d.fall !== undefined) {
          f = frame([top[0], Math.max(y1, top[1] - 4 - H * d.fall * d.fall), top[2]], 0, 1); pen.part(f, 'teardrop', [0, 0, 0], [5.2, 8.0, 5.2], c, { m: 'glass', a: 0.75 }); pen.part(f, 'sph', [1.0, -1.0, 1.4], [0.9, 1.4, 0.5], '#ffffff', { m: 'neon', a: 0.9 });
        }
        var since = d.hit !== undefined ? d.hit : mod(t, DROP) + DROP - 7.6;
        if (since < 4.6) {
          for (i = 0; i < 4; i++) { var r = (since - i * 0.32) * 13; if (r > 0 && r < 33) pen.part(frame([top[0], y1 + 0.06 + i * 0.02, top[2]], 0, 1), 'torus', [0, 0, 0], [r * 2, 0.6, r * 2], '#ffffff', { a: 0.6 * (1 - r / 33) }); }
          if (since < 1.3) { for (i = 0; i < 16; i++) { var a = i * 0.3927, v = 9 + hash(i) * 7, y = (13 + hash(i * 3) * 9) * since - 31 * since * since; if (y > -0.4) pen.part(frame([top[0] + Math.sin(a) * v * since, y1 + y, top[2] + Math.cos(a) * v * since], 0, 1), 'sph', [0, 0, 0], [1.1, 1.3, 1.1], c, { a: 0.8, m: 'glass' }); }
            var h2 = 7 * Math.sin(clamp(since / 0.9, 0, 1) * PI); if (h2 > 0.2) pen.part(frame([top[0], y1, top[2]], 0, 1), 'cyl', [0, h2 / 2, 0], [2.0, h2, 2.0], c, { a: 0.7, m: 'glass' }); }
        }
      };
      return me;
    }));
    /* Light on water: glints on the pool and running down the overflow. */
    Rigs.register('antfarm_glints', kind(function (spec) {
      var a = spec.rect, y = spec.p[1], n = spec.n || 40, flow = spec.flow || 0, me = { at: spec.p, radius: Math.max(a[1] - a[0], a[3] - a[2]) / 2 + 4, kind: 'antfarm_glints' };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var w = a[1] - a[0], x = a[0] + mod(hash(i * 1.7) * w + t * flow * (0.7 + hash(i) * 0.6), w), z = a[2] + hash(i * 3.1) * (a[3] - a[2]) + Math.sin(t * 0.8 + i) * 0.5, k = Math.max(0, Math.sin(t * 1.9 + i * 2.7)); if (k < 0.12) continue;
          if (spec.round && Math.hypot(x - spec.p[0], z - spec.p[2]) > spec.round) continue; var at = [x, y, z]; if (pen.away(at) > 190) continue;
          pen.part(frame(at, flow ? PI / 2 : hash(i) * 3, 1), 'box', [0, 0, 0], [0.26, 0.05, (1.0 + hash(i * 5) * 2.4) * k], '#ffffff', { a: 0.7 * k, m: 'neon' });
        }
      };
      return me;
    }));
    /* The lifeguard, who blows the whistle at guns, and bathers who will not
       be told. */
    Rigs.register('antfarm_lifeguard', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 14, kind: 'antfarm_lifeguard', blown: -100, turn: 0 };
      me.event = function (kind, msg) { var t = Rigs.clock(); if (kind === 'shot' && msg && msg.from && dist(msg.from, spec.p) < 60 && t - me.blown > 5) { me.blown = t; me.at2 = msg.from; play(ctx, 'whistle', spec.p, 1.6, 110); } };
      me.update = function (dt, t) { var a = Math.sin(t * 0.5) * 0.9; if (t - me.blown < 3 && me.at2) { var v = Rigs.local(frame(spec.p, spec.yaw || 0, 1), [me.at2[0] - spec.p[0], 0, me.at2[2] - spec.p[2]]); a = clamp(Math.atan2(v[0], v[2]), -1.2, 1.2); } me.turn = approach(me.turn, a, 5, dt); };
      me.draw = function (pen, t) {
        var cross = t - me.blown < 2.4, f = frame(spec.p, spec.yaw || 0, 0.8), g = figure(pen, f, t, { hat: 'cap', hatC: '#ff5a4a', shades: true, rear: 0.7, sit: true, turn: me.turn, wave: cross, tone: 'gold', seed: 5 });
        pen.part(g.head, 'box', [0, -0.8, 2.9], [0.5, 0.5, 0.9], '#ffd24a', { m: 'metal' }); if (cross && mod(t, 0.3) < 0.2) for (var i = -1; i <= 1; i++) pen.part(g.head, 'box', [i * 0.7, -0.6 + Math.abs(i) * 0.3, 4.2], [0.14, 0.14, 1.1], '#ffffff', { m: 'neon', ry: i * 0.5 });
      };
      return me;
    }));
    Rigs.register('antfarm_bather', kind(function (spec) {
      var me = { at: spec.p, radius: 10, blocks: true, kind: 'antfarm_bather' }, tone = spec.tone || 'black', seed = spec.seed || 0;
      me.draw = function (pen, t) {
        // on their back, all six in the air, one foot keeping time
        var c = TONES[tone], f = child(frame(spec.p, spec.yaw || 0, 0.85), [0, 1.5, 0], 0, 0, PI), s, k; pen.part(f, 'box', [0, 0.2, -3.2], [3.0, 2.4, 4.0], c[0], { m: 'metal' }); pen.part(f, 'box', [0, 0.2, 0.9], [1.7, 1.6, 3.2], c[1]); var h = child(f, [0, 0.3, 2.6], 0.4, 0, 0); pen.part(h, 'box', [0, 0, 1.0], [2.5, 2.0, 2.2], c[0], { m: 'metal' });
        for (s = -1; s <= 1; s += 2) { pen.part(h, 'box', [s * 0.75, -0.6, 2.16], [1.2, 0.8, 0.2], '#16161e', { m: 'metal' }); for (k = 0; k < 3; k++) { var tap = (k === 0 && s > 0 ? Math.max(0, Math.sin(t * 5 + seed)) * 0.7 : 0) + Math.sin(t * 0.7 + k + seed) * 0.15, a = [s * 0.8, 0.6, 1.7 - k], b = [s * 2.6, -1.8 - tap, 2.0 - k * 1.7], e = [s * 3.4, 0.2 - tap * 2, 2.4 - k * 2.2]; pen.rod(point(f, a), point(f, b), 0.36, c[3], null, 'box'); pen.rod(point(f, b), point(f, e), 0.3, c[3], null, 'box'); } }
        pen.part(frame(spec.p, spec.yaw || 0, 1), 'cyl', [3.8, 0.9, 1.4], [1.1, 1.8, 1.1], '#ff9a3a'); pen.part(frame(spec.p, spec.yaw || 0, 1), 'box', [4.0, 2.4, 1.4], [0.16, 1.8, 0.16], '#ffffff', { rz: -0.3 });
      };
      return me;
    }));

    // =============================================================== the works
    /* Diggy, wound up: down, scoop, round, tip, and back; the key in its back
       runs down as it goes and is wound again. */
    Rigs.register('antfarm_digger', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 34, kind: 'antfarm_digger' }, sx = spec.side || 1, EV = 8;
      me.update = function (dt, t) { var k = Math.floor(t / EV * 2); if (me.k !== undefined && k !== me.k) play(ctx, 'ratchet', spec.p, 1.3, 90); me.k = k; };
      me.draw = function (pen, t) {
        var u = mod(marching(t), EV) / EV, dig = u < 0.3 ? smooth(u / 0.3) : (u < 0.45 ? 1 : (u < 0.62 ? 1 - smooth((u - 0.45) / 0.17) : 0)), round = u < 0.45 ? 0 : (u < 0.7 ? smooth((u - 0.45) / 0.25) : (u < 0.82 ? 1 : 1 - smooth((u - 0.82) / 0.18))), tip = u > 0.7 && u < 0.82 ? smooth((u - 0.7) / 0.08) : 0, full = u > 0.3 && u < 0.77;
        var f = frame(spec.p, spec.yaw + round * 1.5 * -sx, 1), Y = '#ffc21e', D = '#3a3a44'; pen.part(f, 'box', [0, 0, 0], [3.4, 1.6, 3.4], D);
        var boom = child(f, [0, 0.8, 1.0], -0.85 + dig * 0.45, 0, 0); pen.part(boom, 'box', [0, 0, 5.4], [1.8, 1.9, 11], Y); pen.part(boom, 'box', [0, 1.1, 5.4], [0.6, 0.5, 9.4], '#e8e8ee', { m: 'metal' });
        var arm = child(boom, [0, 0, 10.6], 1.75 + dig * 0.35, 0, 0); pen.part(arm, 'box', [0, 0, 3.8], [1.5, 1.5, 8.4], Y); pen.part(arm, 'box', [0, 0, 0], [2.4, 2.2, 2.2], D);
        var b = child(arm, [0, 0, 7.8], 0.5 - dig * 0.9 + tip * 1.6, 0, 0); pen.part(b, 'box', [0, -0.4, 1.6], [4.6, 3.2, 0.6], D); pen.part(b, 'box', [0, -1.9, 0.2], [4.6, 0.6, 3.2], D); for (var s = -1; s <= 1; s += 2) pen.part(b, 'box', [s * 2.1, -0.4, 0.2], [0.5, 3.0, 3.0], D); for (s = -1; s <= 1; s++) pen.part(b, 'box', [s * 1.5, -2.2, -1.7], [0.7, 0.5, 1.2], '#e8e8ee', { m: 'metal' }); if (full) pen.part(b, 'box', [0, -0.2, 0.0], [3.8, 2.4, 2.6], '#7aeadc', { m: 'neon' });
        if (tip > 0) { var at = point(b, [0, -2, -1]); for (var i = 0; i < 9; i++) { var k = mod(tip + i / 9, 1); pen.part(frame([at[0] + (hash(i) - 0.5) * 3, at[1] - k * k * 9, at[2] + (hash(i * 3) - 0.5) * 3], 0, 1), 'box', [0, 0, 0], [0.9, 0.9, 0.9], '#9af4e8', { m: 'neon', rx: k * 5 }); } }
        var key = child(frame(spec.key, 0, 1), [0, 0, 0], 0, 0, 0), a = marching(t) * -2.2; var w = child(key, [0, 0, 0], a, 0, 0); pen.part(key, 'box', [0, 0, 0], [3.0, 0.8, 0.8], '#e8c24a', { m: 'metal' }); pen.part(w, 'box', [spec.side * 1.8, 2.0, 0], [0.7, 3.2, 3.0], '#e8c24a', { m: 'metal' }); pen.part(w, 'box', [spec.side * 1.8, -2.0, 0], [0.7, 3.2, 3.0], '#e8c24a', { m: 'metal' }); pen.part(w, 'box', [spec.side * 1.8, 0, 0], [0.8, 1.6, 1.2], '#c89a2a', { m: 'metal' });
      };
      return me;
    }));
    /* The one digging the tunnel nobody is to mention.  Busy, until anybody
       comes near -- then there is no tunnel, and what lovely weather. */
    Rigs.register('antfarm_escapee', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 14, kind: 'antfarm_escapee', out: 0 };
      me.update = function (dt, t) { var near = (ctx.players ? ctx.players() : []).some(function (p) { return dist(p.pos, spec.p) < 26; }); if (near && me.out < 0.1) play(ctx, 'chitter', spec.p, 1.2, 60); me.out = approach(me.out, near || sinceTap(t) < 3 ? 1 : 0, near ? 9 : 2, dt); };
      me.draw = function (pen, t) {
        var k = me.out, f = frame([spec.p[0], spec.p[1], spec.p[2]], spec.yaw, 0.9);
        if (k < 0.6) { // head down the hole, back end out, spoil flying
          var g = child(f, [0, 0.4, 2.5 - Math.abs(Math.sin(t * 7)) * 0.8], 0.25, Math.sin(t * 6) * 0.12, 0), c = TONES.black; pen.part(g, 'box', [0, 3.0, -3.0], [3.0, 2.6, 4.0], c[0], { m: 'metal', rx: -0.2 }); pen.part(g, 'box', [0, 3.2, -2.9], [2.4, 3.0, 3.2], c[1], { rx: -0.2 }); pen.part(g, 'box', [0, 2.4, 0.6], [1.7, 1.7, 3.0], c[0]);
          for (var s = -1; s <= 1; s += 2) for (var i = 0; i < 2; i++) { var kick = Math.sin(t * 14 + i * 2 + s) * 1.2; pen.rod(point(g, [s * 0.8, 2.2, -0.2 + i]), point(g, [s * 3.0, 3.6, -1.2 + i * 2 + kick * 0.4]), 0.4, c[3], null, 'box'); pen.rod(point(g, [s * 3.0, 3.6, -1.2 + i * 2 + kick * 0.4]), point(g, [s * 3.8, 0.2, -2.6 + i * 2 + kick]), 0.3, c[3], null, 'box'); }
          for (i = 0; i < 10; i++) { var u = mod(t * 1.3 + i / 10, 1); pen.part(child(f, [(hash(i) - 0.5) * 5 * (0.5 + u), 2 + 9 * u * (1 - u) * 1.6, -3 - u * 9], u * 6, 0, 0), 'box', [0, 0, 0], [0.6, 0.6, 0.6], i % 2 ? '#36b244' : '#5ad060'); }
        } else figure(pen, child(f, [0, 0, -4], 0, PI, 0), t, { seed: 2, turn: Math.sin(t * 1.7) * 0.8, rear: 0.35, nod: -0.4, tilt: 0.2, tone: 'black', hat: 'hard' });
      };
      return me;
    }));
    /* The last cube for the child's head, on its way up, as it has been for
       some time. */
    Rigs.register('antfarm_crane', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 40, kind: 'antfarm_crane' };
      me.draw = function (pen, t) {
        var u = mod(marching(t), 26) / 26, y = u < 0.5 ? smooth(u / 0.5) : (u < 0.8 ? 1 + Math.sin((u - 0.5) * 40) * 0.02 : 1 - smooth((u - 0.8) / 0.12)), f = frame(spec.p, spec.yaw + Math.sin(t * 0.3) * 0.08, 1);
        pen.part(f, 'box', [0, 8, 0], [1.4, 16, 1.4], '#dcbc84'); var jib = child(f, [0, 16, 0], -0.25, 0, 0); pen.part(jib, 'box', [0, 0, 5], [1.0, 1.0, 17], '#f0d6a4'); pen.rod(point(f, [0, 19, 0]), point(jib, [0, 0.4, 12.6]), 0.3, '#fff6dc', null, 'box'); pen.part(f, 'box', [0, 17.4, 0], [0.8, 4, 0.8], '#d8342a');
        var hook = point(jib, [0, -0.6, 12.8]), H = hook[1] - spec.ground - 3, at = [hook[0] + Math.sin(t * 0.9) * 0.5, spec.ground + 2 + (H - 3) * y, hook[2]]; pen.rod(hook, [at[0], at[1] + 2, at[2]], 0.2, '#fff6dc', null, 'box'); pen.part(frame(at, Math.sin(t * 0.5) * 0.5, 1), 'box', [0, 0, 0], [3.8, 3.8, 3.8], '#fbf9f4', { dec: 'antfarm_sugar', dw: 1 }); pen.part(frame(at, Math.sin(t * 0.5) * 0.5, 1), 'box', [0, 0, 0], [4.0, 0.4, 4.0], '#d8342a');
      };
      return me;
    }));

    // ============================================================ nest things
    Rigs.register('antfarm_beacon', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 30, kind: 'antfarm_beacon' };
      me.draw = function (pen, t) {
        var out = (ctx.flagSpots ? ctx.flagSpots() : []).some(function (f) { return f.team === spec.team && f.state !== 'home'; }), f = frame(spec.p, 0, 1), a = t * (out ? 9 : 2);
        for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [0, 0.3, s * 5.6], [2.6, 0.6, 2.6], '#2a2a34'); pen.part(f, 'cyl', [0, 1.3, s * 5.6], [1.9, 1.6, 1.9], spec.colour, { m: 'neon' }); pen.part(child(f, [0, 1.4, s * 5.6], 0, a * s, 0), 'box', [0, 0, 0.7], [1.3, 1.1, 0.7], '#ffffff', { m: 'neon' }); if (out) { var g = child(f, [0, 1.4, s * 5.6], 0, a * s, 0); pen.part(g, 'box', [0, 0, 13], [3.4, 1.6, 24], spec.colour, { m: 'neon', a: 0.12 }); } }
      };
      return me;
    }));
    Rigs.register('antfarm_periscope', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 14, kind: 'antfarm_periscope', yaw: 0, up: 0 };
      me.update = function (dt, t) { var saw = regard(ctx, [spec.p[0], spec.p[1] + 5, spec.p[2]], 400, 60), yaw = Math.sin(t * 0.4) * 2.6; if (saw) yaw = Math.atan2(saw.p[0] - spec.p[0], saw.p[2] - spec.p[2]); me.yaw = approachAngle(me.yaw, yaw, 3, dt); me.up = approach(me.up, saw ? 1 : 0.55 + Math.sin(t * 0.3) * 0.3, 2, dt); };
      me.draw = function (pen, t) {
        var h = 3 + me.up * 4.4, f = frame(spec.p, me.yaw, 1); pen.part(f, 'cyl', [0, h / 2, 0], [1.3, h, 1.3], '#ffd23a', { m: 'metal' }); pen.part(f, 'box', [0, h + 0.5, 0.7], [2.0, 1.9, 3.0], '#ffd23a'); pen.part(f, 'box', [0, h + 0.5, 2.25], [1.5, 1.4, 0.2], '#a8f0ff', { m: 'neon' }); pen.part(f, 'box', [0.36, h + 0.8, 2.38], [0.4, 0.4, 0.1], '#ffffff', { m: 'neon' });
        pen.part(frame(spec.p, 0, 1), 'cyl', [0, 0.3, 0], [2.6, 0.6, 2.6], '#0a3c69'); var m = frame([spec.p[0], spec.p[1], spec.p[2] + 5.4], 0, 1); pen.part(m, 'box', [0, 3.4, 0], [0.3, 6.8, 0.3], '#e8e8ee'); pen.part(child(m, [0, 6.0, 0], 0, Math.sin(t * 5) * 0.3 + PI / 2, 0), 'box', [0, 0, 1.4], [0.14, 1.7, 2.7], '#ffd23a');
      };
      return me;
    }));
    Rigs.register('antfarm_screw', kind(function (spec) {
      var me = { at: spec.p, radius: 8, kind: 'antfarm_screw' };
      me.draw = function (pen, t) { var f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, 0.7], 0, 0, t * 1.4); pen.part(f, 'cyl', [0, 0, 0], [1.8, 1.8, 1.8], '#ffd24a', { rx: PI / 2, m: 'metal' }); for (var k = 0; k < 4; k++) pen.part(child(f, [0, 0, 0], 0, 0, k * PI / 2), 'box', [0, 2.4, 0.2], [1.7, 3.6, 0.4], '#ffc23a', { m: 'metal', ry: 0.6 }); };
      return me;
    }));
    /* Drill: a sergeant, five recruits, and the one who is always out of
       step. */
    Rigs.register('antfarm_drill', kind(function (spec) {
      var me = { at: spec.p, radius: 26, reach: 180, fine: 40, blocks: true, kind: 'antfarm_drill' };
      me.draw = function (pen, t) {
        var beat = marching(t) * 1.5, still = sinceTap(t) < HOLD, base = frame(spec.p, spec.yaw || 0, 1), pal = tones(spec.tone), w = Math.floor(t / 13) % 5, hail = t - party.at < 6;
        for (var i = 0; i < 5; i++) { var f = child(base, [0, 0, -i * 5.4], 0, 0, 0, 0.62), off = i === w ? 0.5 : 0; if (hail) figure(pen, f, t, { salute: true, seed: i, tone: spec.tone, hat: 'cap', hatC: SPRINKLES[i] }); else { f.p[1] += Math.abs(Math.sin((beat + off) * PI)) * 0.3; pen.count += drawAnt(pen.r, f.r, f.p[0], f.p[1], f.p[2], 0.62, beat + off, pal, 0); if (pen.near) { var h = child(f, [0, 4.5, 3.3], 0, 0, 0); HATS.cap(pen, h, { hatC: SPRINKLES[i] }); } } }
        figure(pen, child(base, [6.4, 0, -8], 0, -PI / 2, 0, 0.8), t, { seed: 4, jaw: still ? 0 : Math.max(0, Math.sin(beat * TAU)) * 0.6, turn: Math.sin(t * 0.8) * 0.5, tone: spec.tone, hat: 'peaked', big: true, wave: false, rear: 0.12, salute: hail });
      };
      return me;
    }));

    // =========================================================== on the lid
    /* Aphids: the ants' cattle, green, square, and entirely content; and the
       hand who minds them, hat, lasso and all. */
    Rigs.register('antfarm_aphids', kind(function (spec, ctx) {
      var a = spec.rect, n = spec.n || 9, me = { at: spec.p, radius: 30, reach: 420, blocks: true, kind: 'antfarm_aphids', spook: new Float32Array(n), bolt: 0 }, W = a[1] - a[0], D = a[3] - a[2];
      me.event = function (kind, msg) { if (kind === 'shot' && msg && msg.from && dist(msg.from, spec.p) < 60) me.bolt = 1; };
      me.update = function (dt) { me.bolt = Math.max(0, me.bolt - dt * 0.35); };
      var walk = function (i, t) { return [a[0] + W * (0.5 + 0.4 * Math.sin(t * (0.05 + hash(i) * 0.05) + i * 2.4)), spec.p[1], a[2] + D * (0.5 + 0.4 * Math.sin(t * (0.06 + hash(i * 3) * 0.05) + i * 1.7))]; };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var p = walk(i, t), q = walk(i, t + 0.4), v = dist(p, q), hop = Math.abs(Math.sin(t * (4 + me.bolt * 10) + i)) * (0.12 + me.bolt * 1.4), f = frame([p[0], p[1] + hop, p[2]], Math.atan2(q[0] - p[0], q[2] - p[2]), 0.9 + hash(i * 5) * 0.35), c = ['#8ae04a', '#a4ee5a', '#76cc3e'][i % 3], munch = Math.sin(t * 1.3 + i * 2) > 0.2;
          pen.part(f, 'box', [0, 1.9, -0.4], [2.8, 2.4, 3.6], c); pen.part(f, 'box', [0, 2.2, -0.6], [2.2, 2.7, 2.6], '#c4f88a'); var h = child(f, [0, 1.7, 1.6], munch ? 0.4 + Math.sin(t * 7 + i) * 0.1 : 0, Math.sin(t * 0.7 + i) * 0.4, 0); pen.part(h, 'box', [0, 0, 0.7], [1.7, 1.6, 1.4], c);
          for (var s = -1; s <= 1; s += 2) { pen.part(h, 'box', [s * 0.6, 0.35, 1.42], [0.44, 0.5, 0.1], '#16201a'); pen.part(h, 'box', [s * 0.5, 1.2, 0.9], [0.14, 1.3, 0.14], '#5a9a2a', { rx: 0.5, rz: -s * 0.3 }); pen.part(f, 'box', [s * 0.8, 3.4, -1.9], [0.3, 1.1, 0.3], '#5a9a2a', { rx: -0.5 }); for (var k = 0; k < 3; k++) pen.part(f, 'box', [s * 1.4, 0.5, 1.0 - k * 1.2], [0.26, 1.1, 0.26], '#5a9a2a', { rx: Math.sin(t * 6 * (v > 0.05 ? 1 : 0.2) + k * 2 + i) * 0.3, rz: s * 0.3 }); }
          if (i % 4 === 1) pen.part(f, 'box', [0, 1.6, -2.5], [0.9, 0.9, 0.9], '#ffc23a', { m: 'neon' });
        }
        var u = t * 0.2, cp = [(a[0] + a[1]) / 2 + Math.sin(u) * (W / 2 + 5), spec.p[1], (a[2] + a[3]) / 2 + Math.cos(u) * (D / 2 + 5)], hail = t - party.at < 6, cf = frame(cp, u + PI / 2, 1), g = figure(pen, cf, t, { hat: 'cowboy', walk: marching(t) * 0.2 * (W / 2 + 5) / STRIDE, turn: -1.0, tone: 'red', seed: 7, rear: hail ? 0.6 : 0, wave: hail });
        // the lasso going round over their head
        var c0 = point(g.head, [0, 5.4, 0]); for (i = 0; i < 12; i++) { var a0 = i * TAU / 12 + t * 5, a1 = (i + 1) * TAU / 12 + t * 5, R = 3.4 + Math.sin(t * 3) * 0.4; pen.rod([c0[0] + Math.sin(a0) * R, c0[1] + Math.sin(a0 + t) * 0.5, c0[2] + Math.cos(a0) * R], [c0[0] + Math.sin(a1) * R, c0[1] + Math.sin(a1 + t) * 0.5, c0[2] + Math.cos(a1) * R], 0.2, '#f8e8b8', null, 'box'); }
        var hd = g.hand; pen.rod(hd, [c0[0] + Math.sin(t * 5) * 3.4, c0[1], c0[2] + Math.cos(t * 5) * 3.4], 0.18, '#f8e8b8', null, 'box');
      };
      return me;
    }));
    /* The weather ant on the barn's roof, which points wherever the torch is. */
    Rigs.register('antfarm_vane', kind(function (spec) {
      var me = { at: spec.p, radius: 10, kind: 'antfarm_vane', yaw: 0 };
      me.update = function (dt, t) { var y = SPOT.on ? Math.atan2(SPOT.p[0] - spec.p[0], SPOT.p[2] - spec.p[2]) : t * 0.2; me.yaw = approachAngle(me.yaw, y, 1.6, dt); };
      me.draw = function (pen) { var f = frame(spec.p, 0, 1), G = '#ffd24a'; pen.part(f, 'box', [0, 2.4, 0], [0.4, 4.8, 0.4], '#3a3a44'); pen.part(f, 'box', [0, 3.2, 0], [4.4, 0.3, 0.3], '#3a3a44'); pen.part(f, 'box', [0, 3.2, 0], [0.3, 0.3, 4.4], '#3a3a44'); var g = child(f, [0, 5.6, 0], 0, me.yaw, 0); pen.part(g, 'box', [0, 0.2, -2.0], [0.5, 1.6, 2.4], G, { m: 'metal' }); pen.part(g, 'box', [0, 0, 0], [0.4, 0.9, 2.0], G, { m: 'metal' }); pen.part(g, 'box', [0, 0.3, 1.7], [0.5, 1.3, 1.4], G, { m: 'metal' }); pen.part(g, 'box', [0, 1.3, 2.4], [0.2, 1.4, 0.2], G, { rx: 0.7 }); for (var k = -1; k <= 1; k++) pen.part(g, 'box', [0, -0.8, k * 0.9], [0.24, 1.2, 0.24], G, { rx: k * 0.4 }); };
      return me;
    }));

    // ============================================================= in the gel
    /* Bubbles let go inside the gel and climbing up behind its skin: ``cols``
       are the lines they climb, from the foot of a cliff to the lid. */
    Rigs.register('antfarm_bubbles', kind(function (spec) {
      var cols = spec.cols, me = { at: spec.p, radius: spec.r || 200, kind: 'antfarm_bubbles' };
      me.draw = function (pen, t) {
        for (var i = 0; i < cols.length; i++) {
          var c = cols[i]; if (pen.away(c[0]) > 260) continue;
          for (var j = 0; j < 3; j++) {
            var u = mod(t * (0.05 + hash(i * 3 + j) * 0.05) + hash(i * 1.9 + j * 5.3), 1), q = u * (c.length - 1), k = Math.min(c.length - 2, Math.floor(q)), f = q - k, a = c[k], b = c[k + 1], s = (0.7 + hash(i + j * 7) * 1.9) * (0.7 + u * 0.5) * Math.min(1, (1 - u) * 12, u * 12);
            pen.part(frame([a[0] + (b[0] - a[0]) * f + Math.sin(t * 2 + i + j) * 0.25, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f + Math.cos(t * 1.7 + i) * 0.25], 0, 1), 'sph', [0, 0, 0], [s, s, s], '#f0ffff', { m: 'glass', a: 0.34 });
          }
        }
      };
      return me;
    }));
    /* Dust and sugar shaken down when the glass is tapped, wherever you are. */
    Rigs.register('antfarm_tapping', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 1e6, kind: 'antfarm_tapping' };
      me.update = function (dt, t) { var k = Math.floor((t - TAP_AT) / TAP_EVERY); if (me.k !== undefined && k !== me.k && !ducked(t)) { var v = ctx.viewer ? ctx.viewer() : null; if (ctx.sound) ctx.sound('br_antfarm_tap', v ? v.eye : spec.p, 1.1); } me.k = k; };
      me.draw = function (pen, t) {
        var u = sinceTap(t); if (u > 4.5) return; var e = pen.eye || spec.p;
        for (var i = 0; i < 90; i++) { var born = hash(i * 1.3) * 1.5, v = u - born; if (v < 0 || v > 3) continue; var a = hash(i * 2.9) * TAU, r = 4 + hash(i * 4.7) * 40, s = 0.12 + hash(i * 6.1) * 0.26; pen.part(frame([e[0] + Math.sin(a) * r, e[1] + 13 - v * (5 + hash(i) * 5), e[2] + Math.cos(a) * r], 0, 1), 'box', [0, 0, 0], [s, s, s], i % 3 ? '#ffffff' : '#c8fff4', { m: 'neon', a: 0.85 * (1 - v / 3), rx: v * 3, rz: i }); }
      };
      return me;
    }));
    /* Hundreds and thousands, over everybody, when a flag comes home. */
    Rigs.register('antfarm_sprinkles', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 1e6, kind: 'antfarm_sprinkles' };
      me.event = function (kind, msg) { if (kind === 'flag_capture') { party.at = Rigs.clock(); party.team = (msg && msg.team) || 'red'; var v = ctx.viewer ? ctx.viewer() : null; if (ctx.sound) ctx.sound('br_antfarm_hooray', v ? v.eye : spec.p, 1.2); } };
      me.draw = function (pen, t) {
        var u = t - party.at; if (u < 0 || u > 7.5) return; var e = pen.eye || spec.p, tc = TEAM_NEON[party.team];
        for (var i = 0; i < 120; i++) { var v = u - hash(i * 1.7) * 3.4; if (v < 0 || v > 4) continue; var a = hash(i * 3.3) * TAU, r = 3 + Math.sqrt(hash(i * 5.1)) * 42; pen.part(frame([e[0] + Math.sin(a) * r + Math.sin(v * 2 + i) * 0.8, e[1] + 17 - v * 9, e[2] + Math.cos(a) * r], v * 2 + i, 1), 'box', [0, 0, 0], [0.24, 0.24, 1.3], i % 3 ? SPRINKLES[i % 6] : tc, { m: 'neon', a: Math.min(1, 4 - v), rx: v * 3 + i, rz: i }); }
      };
      return me;
    }));

    // ============================================================== the child
    /* Up long past bedtime, a blanket round their shoulders, a propeller cap,
       a magnifying glass in one hand and a torch in the other.  They follow
       whoever has a flag along the glass, and the torch follows closer: a
       pool of light goes with the carrier wherever they run.  Nobody
       carrying, it wanders over the farm.  When the bedroom door opens they
       are not there, and neither is the light. */
    var SIGHTS = [[0, 34.2, 20], [-150, 18.6, 2], [60, 34.2, 60], [0, 16.4, 150], [-262, 8.4, 0], [30, 0.4, -120], [150, 0.4, 66], [262, 8.4, 0], [88, 16.2, -150], [0, 34.2, -40], [-240, 34.2, 80], [150, 34.2, -56]];
    /* Feeding time: now and then a crumb comes over the top of the glass --
       the size of a piano -- and lands on the sill, and is gone in no time. */
    var FEED_EVERY = 127, FEED_AT = 71, FEED_X = [-74, 66, -30, 92, 28];
    var feeding = function (t) {
      var u = mod(t - FEED_AT, FEED_EVERY); if (u > 18) return null;
      for (var k = -2; k < 20; k += 4) if (ducked(t - u + k) > 0.01) return null;
      return { u: u, x: FEED_X[Math.floor((t - FEED_AT) / FEED_EVERY) % FEED_X.length] };
    };
    Rigs.register('antfarm_child', kind(function (spec, ctx) {
      var K = 46, base = spec.p, me = { at: [base[0], 40, base[2] - 20], radius: 320, always: true, kind: 'antfarm_child', x: 0, G: null, step: 0, clicked: 0 }, zoff = spec.oz || 0;
      me.event = function (kind) { if (kind === 'flag_capture') me.cheer = Rigs.clock(); };
      me.update = function (dt, t) {
        var F = carried(ctx), glad = t - (me.cheer || -100) < 6, down = ducked(t), want, fast = 70, lost = false, f = F.length ? F[Math.floor(t / 4) % F.length] : null;
        if (glad) { want = [party.team === 'red' ? -262 : 262, 8.4, zoff + Math.sin(t * 5) * 8]; fast = 260; }
        else if (f) { want = [f.pos[0], f.pos[1], f.pos[2]]; fast = 150; if (f.pos[1] < -3) { lost = true; want = [f.pos[0] + Math.sin(t * 1.7) * 13, 0.4, f.pos[2] + Math.cos(t * 1.3) * 13]; } }
        else { var s = SIGHTS[Math.floor(t / 11) % SIGHTS.length]; want = [s[0] + Math.sin(t * 0.7) * 9, s[1], s[2] + zoff + Math.cos(t * 0.6) * 9]; }
        if (!me.G) me.G = want.slice();
        var d = dist(want, me.G), k = d > 0 ? Math.min(1, fast * dt / d + (1 - Math.exp(-2.4 * dt))) : 0; for (var i = 0; i < 3; i++) me.G[i] += (want[i] - me.G[i]) * k;
        me.lost = lost; me.busy = !!f;
        var meal = me.meal = glad ? null : feeding(t), tx = meal ? meal.x + 22 : clamp(me.G[0] * 0.8, -205, 205), was = me.x; me.x += clamp(tx - me.x, -62 * dt, 62 * dt);
        if (meal && meal.u > 5.25 && (me.fed === undefined || t - me.fed > 30)) { me.fed = t; play(ctx, 'tap', [meal.x, 20, base[2] - 144], 0.9, 300); play(ctx, 'hooray', [meal.x, 20, base[2] - 144], 1.2, 160); } me.step += Math.abs(me.x - was);
        var on = down < 0.4 ? 1 : 0; if (on !== me.on) { if (me.on !== undefined) play(ctx, 'click', [me.x, 40, base[2] - 60], 2.4, 420); me.on = on; }
        SPOT.p = me.G; SPOT.on = on; SPOT.oz = zoff;
        me.at[0] = me.x;
      };
      me.draw = function (pen, t) {
        var M = global.Mannequin, Fk = global.RelayFolk; if (!M || !Fk || !me.G) return;
        var down = ducked(t), glad = t - (me.cheer || -100) < 5.4, u = sinceTap(t), knock = u < 1.3 && !down ? Math.max(0, Math.sin(clamp(mod(u, 0.42) / 0.3, 0, 1) * PI)) * 11 : 0, hop = Math.abs(Math.sin(me.step * 0.09)) * 4 + (glad ? Math.abs(Math.sin(t * 7)) * 12 : 0);
        var meal = me.meal, up = meal ? smooth(Math.min(1, meal.u / 1.8, Math.max(0, 7.4 - meal.u) / 1.6)) : 0; if (meal) feast(pen, t, meal);
        if (down > 0.985) return;
        var f = frame([me.x, base[1] + hop - down * 210 + up * 44, base[2]], PI, K), o = { t: t, lean: glad ? 0.18 : 0.36, sway: Math.sin(me.step * 0.045) * 0.05, hat: beanie, kit: [blanket] };
        var hx = me.x, hy = base[1] + 4.7 * K, hz = base[2] - 46, G = me.G;
        o.turn = clamp(Math.atan2(-(G[0] - hx), -(G[2] - hz)), -0.85, 0.85); o.nod = clamp(Math.atan2(hy - G[1], Math.hypot(G[0] - hx, G[2] - hz)) - o.lean, -0.5, 0.35); o.tilt = Math.sin(t * 0.43) * 0.08 + (me.lost ? 0.16 : 0);
        if (glad) { o.la = -2.7 + Math.sin(t * 8) * 0.3; o.lx = 0.4; }
        else if (up > 0.02) o.aimL = Fk.trunk(Fk.inFrame(f, [meal.x + 4, 20 + up * 74 + (meal.u > 3.6 ? -12 : 0), base[2] - 100 - up * 12]), o);
        else o.aimL = Fk.trunk(Fk.inFrame(f, [me.x - 46, 16 - down * 210, base[2] - 100]), o);
        o.aimR = Fk.trunk(Fk.inFrame(f, [me.x + 84, 58 - down * 210 + (glad ? 40 : 0), base[2] - 84 - knock]), o);
        var fr = M.draw(pen, f, o), hl = fr.hand.l.p, hr = fr.hand.r.p;
        // the torch, pointed at it; its beam, and the light where it lands
        var to = [G[0] - hr[0], G[1] - hr[1], G[2] - hr[2]], L = Math.hypot(to[0], to[1], to[2]) || 1, T1 = { p: hr, r: Rigs.rot(Math.atan2(-to[1], Math.hypot(to[0], to[2])), Math.atan2(to[0], to[2]), 0), s: 1 };
        pen.part(T1, 'cyl', [0, 0, -4], [15, 44, 15], '#e0343a', { rx: PI / 2 }); pen.part(T1, 'cyl', [0, 0, 20], [25, 12, 25], '#ffd23a', { rx: PI / 2 }); pen.part(T1, 'cyl', [0, 0, 26.6], [21, 1.6, 21], me.on ? '#fffbe0' : '#8a8a7a', { rx: PI / 2, m: me.on ? 'neon' : '' }); pen.part(T1, 'box', [0, 8, -2], [4, 3, 10], '#2a2a34');
        if (me.on) {
          var tip = point(T1, [0, 0, 27]), wide = 15 + L * 0.028; pen.rod(G, tip, wide * 1.5, '#fff2b8', { m: 'neon', a: 0.1 }, 'cone'); pen.rod(G, tip, wide, '#fff8d8', { m: 'neon', a: 0.13 }, 'cone');
          var g = frame([G[0], G[1] + 0.16, G[2]], 0, 1); pen.part(g, 'cyl', [0, 0, 0], [wide * 1.24, 0.12, wide * 1.24], '#fff2b8', { m: 'neon', a: 0.26 }); pen.part(g, 'cyl', [0, 0.05, 0], [wide * 0.86, 0.12, wide * 0.86], '#fffbe4', { m: 'neon', a: 0.3 });
          pen.part(frame(tip, 0, 1), 'sph', [0, 0, 0], [30, 30, 30], '#fff6c8', { m: 'neon', a: 0.16 });
        }
        // the magnifying glass, up in front: what is in it is the farm, and
        // one of us
        if (up > 0.02) { if (meal.u < 3.7) pen.part(frame([hl[0], hl[1] + 3, hl[2] - 12], 0.4, 1), 'box', [0, 0, 0], [11, 9, 10], '#e2ac58', { rx: 0.4 }); }
        else if (!glad) {
          var c = [me.x - 13, 51 - down * 210, base[2] - 104], lf = frame(c, PI, 1), lx = clamp((G[0] - me.x) / 130, -1, 1), ly = clamp((G[1] - 24) / 60, -0.7, 0.5);
          pen.rod(hl, [c[0] - 20, c[1] - 21, c[2]], 7, '#8a4a2a', null, 'cyl'); for (var q = 0; q < 20; q++) { var qa = q * TAU / 20; pen.part(lf, 'box', [Math.sin(qa) * 28.6, Math.cos(qa) * 28.6, 0], [9.8, 5, 6], q % 5 ? '#ffd24a' : '#ffe89a', { rz: -qa, m: 'metal' }); } pen.part(lf, 'cyl', [0, 0, 0], [54, 1.4, 54], '#c8fbff', { rx: PI / 2, m: 'glass', a: 0.42 });
          pen.part(lf, 'cyl', [-lx * 6, ly * 6, 1.0], [34, 0.6, 34], '#2ad4d8', { rx: PI / 2, m: 'neon', a: 0.8 }); pen.part(lf, 'cyl', [-lx * 7, ly * 7, 1.6], [25, 0.6, 25], '#0a7f96', { rx: PI / 2, m: 'neon', a: 0.9 });
          var af = child(lf, [-lx * 8.5, ly * 8.5, 2.4], 0, 0, Math.sin(t * 1.3) * 0.1), D = '#14121e'; pen.part(af, 'box', [-6.5, 0, 0], [9, 7.4, 1.2], D); pen.part(af, 'box', [0, 0.4, 0], [5, 4, 1.2], D); pen.part(af, 'box', [5.6, 1.4, 0], [6, 5.4, 1.2], D);
          for (var i = -1; i <= 1; i++) for (var s = -1; s <= 1; s += 2) pen.part(af, 'box', [i * 3 + s * 0.6, -3.8 - Math.abs(Math.sin(t * 9 + i + s)) * 0.6, 0], [0.9, 5.4, 0.8], D, { rz: i * 0.4 + Math.sin(t * 9 + i * 2 + s) * 0.2 });
          pen.part(lf, 'sph', [12, 14, 2.6], [11, 7, 1.4], '#ffffff', { m: 'neon', a: 0.85, rz: -0.6 }); pen.part(lf, 'sph', [-13, -15, 2.6], [5, 4, 1.2], '#ffffff', { m: 'neon', a: 0.6 });
        }
      };
      return me;
    }));
    /* The crumb's own short life: over the edge, down, a bounce, and mobbed. */
    var feast = function (pen, t, meal) {
      var u = meal.u - 3.7, y0 = 16.3, X = meal.x; if (u < 0) return;
      var zz = SPOT.oz + 200, fall = 1.35, y, zc = zz + Math.max(0, 1 - u / fall) * 26, size = 1;
      if (u < fall) y = y0 + 4 + (84 - y0) * (1 - Math.pow(u / fall, 2)) + Math.sin(u / fall * PI) * 10;
      else { var b = u - fall; y = y0 + 4 + (b < 0.7 ? 34 * b * (0.7 - b) : 0) + (b > 2.6 ? 1.6 : 0); size = Math.max(0, 1 - Math.max(0, b - 3.4) / 7); }
      var drift = Math.max(0, u - fall - 3.0) * 3.2, cx = X + drift * (X < 0 ? 1 : -1);
      if (size > 0.02) { var c = frame([cx, y, zc], 0.3 + (u < fall ? u * 3 : fall * 3), size); pen.part(c, 'box', [0, 0, 0], [11, 8, 10], '#e2ac58', { rx: u < fall ? u * 4 : 0 }); pen.part(c, 'box', [1.5, 1.4, -1], [7, 8, 7.4], '#f0c880'); pen.part(c, 'box', [-3.6, -0.6, 1.4], [5, 6, 8.4], '#c88a3a'); pen.part(c, 'box', [1, 3.8, 3], [2.4, 2, 2.4], '#6a3a24'); }
      if (u > fall && u < fall + 0.5) for (var k = 0; k < 12; k++) { var a = k * 0.52, r = (u - fall) * 26; pen.part(frame([X + Math.sin(a) * r, y0 + 2 + 8 * (u - fall) - 14 * (u - fall) * (u - fall), zz + Math.cos(a) * r * 0.5], a, 1), 'box', [0, 0, 0], [1.3, 1.3, 1.3], '#f0c880', { rx: u * 9 }); }
      var v = u - fall - 0.25; if (v < 0) return;
      for (var i = 0; i < 8; i++) { // in from both ends of the sill, and off again when it is finished
        var s = i % 2 ? 1 : -1, off = 6.4 + (i % 4 > 1 ? 1.6 : 0), run = Math.max(0, 62 + i * 3 - v * 27), leave = Math.max(0, v - 9.6 - i * 0.12) * 27, x = cx + s * (off + run + leave), ang = [0, 0.9, -0.9, 0][i >> 1], zi = zz + Math.sin(ang) * 8 + (i >> 1 === 3 ? 7 : 0) * (run > 1 || leave > 0 ? 1 : 1), go = run > 0.5 || leave > 0, yaw = leave > 0 ? s * PI / 2 : Math.atan2(cx - x, zz - zi), kk = 0.84 * Math.min(1, Math.max(0, (62 - leave) / 8));
        if (leave > 62) continue;
        pen.count += drawAnt(pen.r, Rigs.rot(go ? 0 : Math.sin(t * 9 + i) * 0.1, yaw, 0), x, y0 + (go ? 0 : Math.abs(Math.sin(t * 9 + i)) * 0.3), zi, kk, go ? (run + leave) * (run > 0.5 ? -1 : 1) / STRIDE : 0.1, tones(['black', 'red', 'blue', 'gold'][i % 4]), lodAt(pen.away([x, y0, zi]), 1));
        if (leave > 0) LOADS.crumb(pen, { p: [x, y0, zi], r: Rigs.rot(0, yaw, 0), s: kk }, i);
      }
    };
    var beanie = function (pen, top, o) {
      var M = global.Mannequin; M.HATS.cap(pen, top, { hatColour: '#ffd23a', band: '#e0343a', backwards: true }); var t = o.t || 0; pen.part(top, 'cyl', [0, 0.72, 0], [0.14, 0.5, 0.14], '#e0343a');
      var p = child(top, [0, 0.98, 0], 0, t * 5.2, 0); pen.part(p, 'box', [0.62, 0, 0], [1.1, 0.06, 0.4], '#3ac8ff', { rx: 0.35 }); pen.part(p, 'box', [-0.62, 0, 0], [1.1, 0.06, 0.4], '#ff5a8a', { rx: -0.35 }); pen.part(p, 'sph', [0, 0.02, 0], [0.24, 0.2, 0.24], '#ffffff');
      for (var k = 0; k < 4; k++) pen.part(top, 'box', [Math.sin(k * PI / 2 + 0.78) * 0.72, 0.0, Math.cos(k * PI / 2 + 0.78) * 0.7], [0.34, 0.5, 0.06], k % 2 ? '#3ac8ff' : '#e0343a', { ry: k * PI / 2 + 0.78, rx: -0.4 });
    };
    var blanket = function (pen, B, fr) {
      var T1 = fr.trunk, c = '#3a5ae0', q = { dec: 'antfarm_duvet', dw: 1 }; pen.part(T1, 'rbox', [0, 0.9, -0.74], [2.9, 3.4, 0.34], c, q); for (var s = -1; s <= 1; s += 2) { pen.part(T1, 'rbox', [s * 1.32, 1.96, -0.1], [1.0, 0.5, 1.5], c, q); pen.part(T1, 'rbox', [s * 0.86, 1.0, 0.62], [0.62, 2.4, 0.24], c, { dec: 'antfarm_duvet', dw: 1, rz: s * 0.12 }); } pen.part(T1, 'rbox', [0, 2.12, 0.5], [1.0, 0.36, 0.4], '#5a7af0');
    };

    // =============================================================== the door
    /* Every few minutes somebody comes to see why there is a light on. */
    Rigs.register('antfarm_door', kind(function (spec, ctx) {
      var w = spec.w, h = spec.h, p = spec.p, me = { at: [p[0], p[1] + h / 2, p[2]], radius: 260, always: true, kind: 'antfarm_door' };
      me.update = function (dt, t) { var k = doorOpen(t) > 0.01 ? 1 : 0; if (me.k !== undefined && k && !me.k) play(ctx, 'creak', [p[0] * 0.6, 40, p[2] - 200], 2.6, 700); me.k = k; };
      me.draw = function (pen, t) {
        var k = doorOpen(t), f = frame(p, 0, 1), leaf;
        pen.part(f, 'box', [0, h / 2, -4.2], [w, h, 1.4], k > 0.01 ? '#ffe2a0' : '#3a3658', { m: k > 0.01 ? 'neon' : '' });
        leaf = child(f, [w / 2, h / 2, -6], 0, k * 1.15, 0); pen.part(leaf, 'box', [-w / 2, 0, 0], [w, h, 5], '#f4f0e8'); for (var i = 0; i < 2; i++) for (var j = 0; j < 2; j++) pen.part(leaf, 'box', [-w * (0.27 + i * 0.46), -h * 0.24 + j * h * 0.46, -2.8], [w * 0.36, h * 0.36, 1.2], '#e4dccc');
        pen.part(leaf, 'sph', [-w + 12, -6, -6], [10, 10, 10], '#ffd24a', { m: 'metal' }); pen.part(leaf, 'box', [-w / 2, h * 0.2, -4.2], [66, 44, 1], '#fff6dc', { dec: 't~KEEP OUT. ANTS WELCOME~#fff6dc~#c4281c~1.50', ry: PI });
        if (k < 0.02) { pen.part(f, 'box', [0, 2, -9.4], [w, 3, 0.8], '#ffe2a0', { m: 'neon' }); return; }
        var M = global.Mannequin, u = mod(t - DOOR_AT, DOOR_EVERY); pen.rod([p[0], p[1] + h * 0.45, p[2] - 8], [p[0] - 170, p[1] + 60, p[2] - 190], w * k, '#ffe2a0', { m: 'neon', a: 0.07 * k }, 'box');
        if (M) { var o = M.merge(M.idle(t, 3), { t: t, turn: Math.sin(u * 1.1) * 0.9, nod: 0.12, lean: 0.1, ra: -1.2, rx: 0.5, la: -0.3, lx: 0.5, kit: ['apron'] }); M.draw(pen, frame([p[0] - 14 * k, p[1], p[2] - 26 * k], PI, 56), o); }
      };
      return me;
    }));

    // ================================================================ the cat
    /* On the desk behind the south glass.  It watches the drops fall, and it
       watches the torch's light, and if the light comes near enough it has to
       have it: a paw on the glass, all four beans. */
    Rigs.register('antfarm_cat', kind(function (spec, ctx) {
      var p = spec.p, me = { at: [p[0], p[1] + 70, p[2]], radius: 170, always: true, blocks: true, kind: 'antfarm_cat', turn: 0, nod: 0.3, want: 0, slap: -100, pawX: 0, pawY: 30, wide: 0 }, C1 = '#ff9a3c', C2 = '#d86a22', W = '#fff4e4', zoff = spec.oz || 0;
      me.update = function (dt, t) {
        var head = [p[0], p[1] + 112, p[2] + 24], look = null, near = SPOT.on && SPOT.p[2] - zoff < -96 && Math.abs(SPOT.p[0] - p[0]) < 150;
        if (SPOT.on && SPOT.p[2] - zoff < 60) look = SPOT.p; else { var d = dropping(t); look = [0, d.fall !== undefined ? 36 - 34 * d.fall * d.fall : (d.hit !== undefined ? 4 : 34), zoff - 156]; }
        var v = [look[0] - head[0], look[1] - head[1], look[2] - head[2]]; me.turn = approach(me.turn, clamp(Math.atan2(v[0], Math.max(12, v[2])), -0.95, 0.95), near ? 9 : 4, dt); me.nod = approach(me.nod, clamp(Math.atan2(-v[1], Math.hypot(v[0], v[2])), -0.2, 1.0), near ? 9 : 5, dt);
        me.want = approach(me.want, near ? 1 : 0, 3, dt); me.wide = approach(me.wide, near ? 1 : 0.35, 4, dt);
        if (near && me.want > 0.8 && t - me.slap > 2.6 && hash(Math.floor(t * 2)) < 0.4) { me.slap = t; me.pawX = clamp(SPOT.p[0], p[0] - 62, p[0] + 62); me.pawY = clamp(SPOT.p[1] + 26, 22, 56); play(ctx, 'paw', [me.pawX, 30, zoff - 217], 2.8, 330); }
        if (!near && mod(t, 57) < dt * 1.5) { me.slap = t; me.pawX = p[0] - 40; me.pawY = 40; play(ctx, 'paw', [me.pawX, 30, zoff - 217], 1.8, 260); }
        if (mod(t, 21) < dt * 1.5 && !near) play(ctx, 'purr', [p[0], 40, zoff - 230], 1.6, 150);
      };
      me.draw = function (pen, t) {
        var f = frame(p, 0, 1), br = Math.sin(t * 1.4) * 0.8, wig = me.want * Math.sin(t * 13) * 2.2, low = me.want * 8, s, i;
        // haunches and back, striped; the chest; the tail round the side
        pen.part(f, 'box', [wig, 27 - low * 0.3, -14], [66, 54, 58], C1); pen.part(f, 'box', [wig, 30 - low * 0.3, -16], [58, 54, 50], C1); for (i = 0; i < 4; i++) pen.part(f, 'box', [wig, 30 - low * 0.3, -34 + i * 13], [67, 48, 4.4], C2);
        pen.part(f, 'box', [wig * 0.5, 66 - low, 10], [48 + br, 58, 40], C1); pen.part(f, 'box', [wig * 0.5, 62 - low, 29], [30, 50, 6 + br * 0.4], W); for (i = 0; i < 3; i++) pen.part(f, 'box', [wig * 0.5, 54 + i * 14 - low, 8], [49.4 + br, 4.2, 38], C2);
        for (i = 0; i < 9; i++) { var a = i * 0.42 + 0.4, sw = Math.sin(t * (1.2 + me.want * 4) - i * 0.5) * (2 + i * 0.9); pen.part(f, 'box', [36 + Math.sin(a) * 22 + sw * 0.4, 8 + (i > 6 ? (i - 6) * 6 : 0) + Math.max(0, sw), -20 + i * 8.6], [13 - i * 0.5, 13 - i * 0.5, 11], i % 2 ? C2 : C1); }
        // front paws: one planted, the other on the glass when it has to be
        var u = t - me.slap, out = u < 0.16 ? u / 0.16 : (u < 1.1 ? 1 : Math.max(0, 1 - (u - 1.1) / 0.5));
        for (s = -1; s <= 1; s += 2) {
          if (s > 0 || out <= 0) { pen.part(f, 'box', [s * 14 + wig * 0.4, 26 - low * 0.5, 30], [15, 54, 15], C1); pen.part(f, 'box', [s * 14 + wig * 0.4, 5, 34], [17, 11, 22], W); for (i = -1; i <= 1; i++) pen.part(f, 'box', [s * 14 + i * 5 + wig * 0.4, 5, 45.4], [1.2, 6, 0.6], C2); }
        }
        if (out > 0) {
          var from = [p[0] - 16, p[1] + 62, p[2] + 28], glass = zoff - 224, to = [from[0] + (me.pawX - from[0]) * out, from[1] + (me.pawY + 10 - from[1]) * out, from[2] + (glass - from[2]) * out - (u > 0.16 && u < 1.1 ? 0 : 0), 1], drag = u > 0.3 ? Math.min(1, (u - 0.3) / 0.8) * 9 : 0; to[1] -= drag;
          pen.rod(from, to, 15, C1, null, 'box'); var g = frame([to[0], to[1], to[2]], 0, 1); pen.part(g, 'box', [0, 0, -1], [23, 22, 9], W); if (out > 0.9) { pen.part(g, 'box', [0, -4, 4.0], [10, 8, 1.2], '#ff9ab0'); for (i = 0; i < 4; i++) pen.part(g, 'box', [-7.6 + i * 5.1, 5.6 + (i === 1 || i === 2 ? 2.4 : 0), 4.0], [4.0, 4.6, 1.2], '#ff9ab0'); }
        }
        // the head: ears that swing to what it hears, eyes that go black
        var H = child(f, [wig * 0.3, 100 - low * 1.4, 22], me.nod, me.turn, Math.sin(t * 0.5) * 0.05); pen.part(H, 'box', [0, 6, 4], [50, 38, 36], C1); pen.part(H, 'box', [0, 3, 10], [44, 30, 32], C1); pen.part(H, 'box', [0, 25.2, 4], [7, 1.2, 30], C2); pen.part(H, 'box', [-11, 25.2, 2], [4, 1.2, 24], C2); pen.part(H, 'box', [11, 25.2, 2], [4, 1.2, 24], C2);
        pen.part(H, 'box', [0, -4, 27], [22, 13, 8], W); pen.part(H, 'box', [0, 1.6, 31.4], [6, 4, 2], '#ff8aa0'); pen.part(H, 'box', [0, -4.6, 31.4], [1.0, 6, 0.8], C2); pen.part(H, 'box', [0, -11.4, 24], [16, 4, 8], W);
        var blink = mod(t, 6.1) < 0.18 || (!me.want && mod(t, 19) > 13) ? 0.18 : 1; for (s = -1; s <= 1; s += 2) {
          var E = child(H, [s * 17, 25, -2], Math.max(0, Math.sin(t * 0.8 + s * 2)) * 0.12, s * (0.25 - me.want * 0.2), -s * 0.22); pen.part(E, 'box', [0, 5, 0], [15, 11, 6], C1); pen.part(E, 'box', [0, 13, 0], [9, 8, 5], C1); pen.part(E, 'box', [0, 6, 3.2], [8, 9, 1], '#ffb0b8');
          pen.part(H, 'box', [s * 12.4, 8, 26.2], [12.6, 11 * blink + 0.4, 1.2], '#8aff5a', { m: 'neon' }); if (blink > 0.5) { pen.part(H, 'box', [s * 12.4 + me.turn, 8, 27.0], [2.4 + me.wide * 6.4, 10, 0.8], '#0c0c12'); pen.part(H, 'box', [s * 12.4 + 2.6, 11, 27.6], [2.4, 2.4, 0.6], '#ffffff', { m: 'neon' }); }
          for (i = -1; i <= 1; i++) pen.part(H, 'box', [s * 25, -3 + i * 3.4, 27], [30, 0.7, 0.7], '#ffffff', { rz: s * i * 0.12, ry: -s * 0.3 });
        }
        pen.part(H, 'box', [0, -13.4, 6], [36, 4.4, 30], '#e0343a'); pen.part(H, 'box', [0, -17, 21], [7, 7, 6], '#ffd24a', { m: 'metal' });
      };
      return me;
    }));

    // ======================================================= on the desk
    Rigs.register('antfarm_goldfish', kind(function (spec) {
      var me = { at: spec.p, radius: 60, blocks: true, reach: 900, fine: 300, kind: 'antfarm_goldfish' }, R = spec.r;
      me.draw = function (pen, t) {
        for (var i = 0; i < 2; i++) { var a = t * (i ? -0.33 : 0.42) + i * 2.4, r = R * (0.72 + 0.2 * Math.sin(t * 0.5 + i)), at = [spec.p[0] + Math.sin(a) * r, spec.p[1] + Math.sin(t * 0.7 + i * 2) * 13, spec.p[2] + Math.cos(a) * r], f = frame(at, a + (i ? -1 : 1) * PI / 2, i ? 0.8 : 1.15), wag = Math.sin(t * 7 + i), c = i ? '#ffffff' : '#ff8a1a', c2 = '#ff5a1a'; pen.part(f, 'box', [0, 0, 0], [7, 10, 15], c); pen.part(f, 'box', [0, 0, 1], [8, 7.4, 11], c2); pen.part(f, 'box', [0, 0, 8.6], [5, 6, 3.6], c); var q = child(f, [0, 0, -7.4], 0, wag * 0.5, 0); pen.part(q, 'box', [0, 0, -2], [3, 5, 5], c2); pen.part(q, 'box', [0, 4, -6], [1, 6, 7], c, { rx: 0.5 }); pen.part(q, 'box', [0, -4, -6], [1, 6, 7], c, { rx: -0.5 }); pen.part(f, 'box', [0, 6.6, -1], [1, 5, 8], c2); for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 3.9, 1.4, 6], [0.8, 2.6, 2.6], '#ffffff'); pen.part(f, 'box', [s * 4.3, 1.4, 6.4], [0.5, 1.4, 1.4], '#101018'); pen.part(f, 'box', [s * 5, -2, 1], [4, 0.8, 4.4], c, { rz: s * (0.5 + wag * 0.3) }); } }
        for (i = 0; i < 6; i++) { var u = mod(t * 0.22 + i / 6, 1); pen.part(frame([spec.p[0] + 22 + Math.sin(t * 2 + i) * 2, spec.p[1] - 30 + u * 66, spec.p[2] + 12], 0, 1), 'box', [0, 0, 0], [2.4, 2.4, 2.4], '#e8fcff', { a: 0.6 }); }
      };
      return me;
    }));
    /* The alarm clock: what it says is how long the round has left. */
    Rigs.register('antfarm_clock', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 60, reach: 900, fine: 300, kind: 'antfarm_clock' }, SEG = [[0, 12, 1], [6.4, 6, 0], [6.4, -6, 0], [0, -12, 1], [-6.4, -6, 0], [-6.4, 6, 0], [0, 0, 1]], N = [63, 6, 91, 79, 102, 109, 125, 7, 127, 111];
      me.draw = function (pen, t) {
        var r = ctx.round ? ctx.round() : null, left = r && r.time_left !== undefined && r.time_left !== null ? Math.max(0, Math.round(r.time_left)) : 480 - Math.floor(mod(t, 480)), s = [Math.floor(left / 600) % 6, Math.floor(left / 60) % 10, Math.floor(left % 60 / 10), left % 10], f = frame(spec.p, 0, 1), hot = left < 60, on = !hot || mod(t, 0.5) < 0.34;
        for (var i = 0; i < 4; i++) { var x = -30 + i * 17.4 + (i > 1 ? 7.6 : 0), m = N[s[i]]; for (var k = 0; k < 7; k++) { var q = SEG[k], lit = (m >> k) & 1 && on; if (lit) pen.part(f, 'box', [x + q[0], q[1], 0], q[2] ? [10, 2.6, 0.7] : [2.6, 10, 0.7], '#ff3a3a', { m: 'neon' }); } }
        if (mod(t, 1) < 0.6) { pen.part(f, 'box', [0.2, 5, 0], [2.8, 2.8, 0.7], '#ff3a3a', { m: 'neon' }); pen.part(f, 'box', [0.2, -5, 0], [2.8, 2.8, 0.7], '#ff3a3a', { m: 'neon' }); }
      };
      return me;
    }));
    Rigs.register('antfarm_globe', kind(function (spec) {
      var me = { at: spec.p, radius: 44, reach: 900, fine: 300, kind: 'antfarm_globe' };
      me.draw = function (pen, t) { var stir = sinceTap(t) < 9 ? 3 : 1; for (var i = 0; i < 34; i++) { var u = mod(t * 0.05 * stir + hash(i), 1), a = hash(i * 3) * TAU + t * 0.2 * stir, y = 28 - u * 54, r = Math.sqrt(Math.max(0, 1 - y * y / 1150)) * spec.r * hash(i * 7); pen.part(frame([spec.p[0] + Math.sin(a) * r, spec.p[1] + y, spec.p[2] + Math.cos(a) * r], 0, 1), 'box', [0, 0, 0], [1.6, 1.6, 1.6], '#ffffff', { m: 'neon' }); } };
      return me;
    }));
    Rigs.register('antfarm_lava', kind(function (spec) {
      var me = { at: [spec.p[0], spec.p[1] + spec.h / 2, spec.p[2]], radius: 80, reach: 900, fine: 300, kind: 'antfarm_lava' }, H = spec.h, R = spec.r;
      me.draw = function (pen, t) { for (var i = 0; i < 7; i++) { var u = 0.5 + 0.5 * Math.sin(t * (0.13 + i * 0.017) + i * 1.9), y = 6 + u * (H - 14), s = 12 + 12 * hash(i) + Math.sin(t * 0.4 + i) * 3, sq = 1 + 0.3 * Math.cos(t * (0.13 + i * 0.017) + i * 1.9); pen.part(frame([spec.p[0] + Math.sin(t * 0.21 + i * 2.2) * (R - 12), spec.p[1] + y, spec.p[2] + Math.cos(t * 0.17 + i * 1.3) * (R - 12)], 0, 1), 'sph', [0, 0, 0], [s, s * sq, s], i % 2 ? '#ff4ac0' : '#ff8a4a', { m: 'neon' }); } pen.part(frame(spec.p, 0, 1), 'cyl', [0, 4, 0], [R * 1.9, 9, R * 1.9], '#ff5ab0', { m: 'neon' }); };
      return me;
    }));
    Rigs.register('antfarm_steam', kind(function (spec) {
      var me = { at: [spec.p[0], spec.p[1] + 30, spec.p[2]], radius: 70, reach: 900, fine: 300, kind: 'antfarm_steam' };
      me.draw = function (pen, t) { for (var i = 0; i < 7; i++) { var u = mod(t * 0.13 + i / 7, 1), s = 9 + u * 24; pen.part(frame([spec.p[0] + Math.sin(t * 0.6 + i * 2) * (4 + u * 12), spec.p[1] + u * 74, spec.p[2] + Math.cos(t * 0.5 + i) * 6], 0, 1), 'sph', [0, 0, 0], [s, s * 0.8, s], '#ffffff', { a: 0.13 * Math.sin(u * PI) }); } };
      return me;
    }));
    /* The night light: a moon in a nightcap, breathing. */
    Rigs.register('antfarm_nightlight', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 70, reach: 900, fine: 300, kind: 'antfarm_nightlight' };
      me.draw = function (pen, t) {
        var k = 0.5 + 0.5 * Math.sin(t * 0.78), f = frame(spec.p, 0, 1 + k * 0.05); pen.part(f, 'sph', [0, 0, 0], [96, 96, 70], '#ffe89a', { m: 'neon', a: 0.05 + 0.06 * k }); pen.part(f, 'crescent', [0, 0, 0], [40, 66, 12], '#fff0b0', { m: 'neon' });
        pen.part(f, 'box', [-9, 6, 7], [7, 1.4, 1], '#a88a3a', { rz: -0.2 }); pen.part(f, 'cone', [2, 38, 0], [22, 26, 18], '#5a7ae0', { rz: -0.5 }); pen.part(f, 'sph', [14, 48, 0], [8, 8, 8], '#ffffff');
        for (var i = 0; i < 3; i++) { var u = mod(t * 0.125 + i / 3, 1), g = child(f, [22 + u * 34, 16 + u * 56, 6], 0, 0, 0.2 * Math.sin(t + i)), s = 5 + u * 10, c = { a: 1 - u, m: 'neon' }; pen.part(g, 'box', [0, s * 0.5, 0], [s, s * 0.2, 1], '#ffffff', c); pen.part(g, 'box', [0, 0, 0], [s * 0.2, s * 1.1, 1], '#ffffff', { a: 1 - u, m: 'neon', rz: -0.7 }); pen.part(g, 'box', [0, -s * 0.5, 0], [s, s * 0.2, 1], '#ffffff', c); }
      };
      return me;
    }));
    Rigs.register('antfarm_moth', kind(function (spec) {
      var me = { at: spec.p, radius: 70, blocks: true, reach: 900, fine: 300, kind: 'antfarm_moth' };
      me.draw = function (pen, t) { for (var i = 0; i < 3; i++) { var a = t * (0.9 + i * 0.23) + i * 2, r = 44 + 14 * Math.sin(t * 0.7 + i * 3), at = [spec.p[0] + Math.sin(a) * r, spec.p[1] - 8 + Math.sin(t * 1.6 + i * 2) * 12, spec.p[2] + Math.cos(a) * r], f = frame(at, a + PI / 2, 1.4), w = Math.sin(t * 21 + i) * 0.9; pen.part(f, 'box', [0, 0, 0], [2, 2, 6.4], '#e8dcc0'); for (var s = -1; s <= 1; s += 2) { var q = child(f, [s * 0.8, 0.4, 0], 0, 0, s * w); pen.part(q, 'box', [s * 4, 0, 1], [7.4, 0.4, 6], '#f4ecd8'); pen.part(q, 'box', [s * 3.4, 0, -3], [5.4, 0.36, 4], '#e0d0a8'); pen.part(q, 'box', [s * 4.6, 0.3, 1.2], [1.8, 0.1, 1.8], '#a87a4a'); } } };
      return me;
    }));

    // =================================================== what the war leaves
    /* Scent.  Ants find their way by smell and so do these: whoever carries a
       flag leaves a trail on the floor that glows in its colour and fades
       behind them, and three soldiers from its nest run along it, noses
       down. */
    Rigs.register('antfarm_scent', kind(function (spec, ctx) {
      var KEEP = 15, me = { at: spec.p, radius: 1e6, always: true, kind: 'antfarm_scent' }, sides = { red: { list: [], d: 0, hunt: null }, blue: { list: [], d: 0, hunt: null } };
      me.update = function (dt, t) {
        (ctx.flagSpots ? ctx.flagSpots() : []).forEach(function (f) {
          var s = sides[f.team]; if (!s) return;
          if (f.state === 'carried' && f.pos) {
            // only where their feet are down: the height has to have held
            s.held = Math.abs(f.pos[1] - (s.y === undefined ? f.pos[1] : s.y)) < 0.03 + dt * 1.5 ? (s.held || 0) + dt : 0; s.y = f.pos[1];
            var last = s.list[s.list.length - 1], d = last ? dist(f.pos, last.p) : 99;
            if (s.held > 0.04 && d > 1.7) { if (d > 40) { s.list.length = 0; s.hunt = null; } else s.d += d; s.list.push({ p: [f.pos[0], f.pos[1], f.pos[2]], t: t, d: s.d, yaw: last && d < 40 ? Math.atan2(f.pos[0] - last.p[0], f.pos[2] - last.p[2]) : 0 }); }
            if (!s.hunt && s.list.length > 8) s.hunt = [0, 1, 2].map(function () { return { s: s.list[0].d, k: 0 }; });
            s.on = true;
          } else s.on = false;
          while (s.list.length && t - s.list[0].t > KEEP) s.list.shift();
          if (s.hunt) {
            var end = s.d, gone = f.state === 'home' || !s.list.length;
            s.hunt.forEach(function (h, i) { var to = end - (f.state === 'dropped' ? 5 : 13) - i * 7.5; h.go = to > h.s; h.s = Math.min(Math.max(h.s, s.list.length ? s.list[0].d : h.s) + 25 * dt, Math.max(h.s, to)); h.k = approach(h.k, gone ? 0 : 1, gone ? 5 : 3, dt); });
            if (gone && s.hunt[0].k < 0.03) s.hunt = null;
          }
        });
      };
      var along = function (list, d) { var lo = 0, hi = list.length - 1; if (hi < 1) return null; while (hi - lo > 1) { var m = (lo + hi) >> 1; if (list[m].d <= d) lo = m; else hi = m; } var a = list[lo], b = list[hi], u = clamp((d - a.d) / Math.max(0.01, b.d - a.d), 0, 1); return { p: [a.p[0] + (b.p[0] - a.p[0]) * u, a.p[1] + (b.p[1] - a.p[1]) * u, a.p[2] + (b.p[2] - a.p[2]) * u], yaw: b.yaw, pitch: -Math.atan2(b.p[1] - a.p[1], Math.max(0.5, Math.hypot(b.p[0] - a.p[0], b.p[2] - a.p[2]))) }; };
      me.draw = function (pen, t) {
        ['red', 'blue'].forEach(function (team) {
          var s = sides[team], c = TEAM_NEON[team], pal = tones(team), i;
          for (i = 0; i < s.list.length; i++) {
            var q = s.list[i], age = (t - q.t) / KEEP, a = (1 - age) * (0.75 + 0.25 * Math.sin(t * 6 - i * 0.7)); if (a <= 0.03 || pen.away(q.p) > 330) continue;
            var f = frame([q.p[0], q.p[1] + 0.14, q.p[2]], q.yaw, 1), side = i % 2 ? 0.7 : -0.7, w = 1 - age * 0.4; pen.part(f, 'box', [side, 0, 0], [0.7 * w, 0.1, 1.2 * w], c, { m: 'neon', a: a }); pen.part(f, 'box', [side, -0.02, 0], [1.7 * w, 0.06, 2.3 * w], c, { m: 'neon', a: a * 0.24 });
            if (pen.near && i % 3 === 0) { var u = mod(t * 0.7 + i * 0.37, 1); pen.part(f, 'box', [side + Math.sin(t * 2 + i) * 0.5, u * 3.4, 0], [0.22, 0.22, 0.22], c, { m: 'neon', a: a * (1 - u), rx: t, rz: i }); }
          }
          if (s.hunt) s.hunt.forEach(function (h, k) { var w2 = along(s.list, h.s); if (!w2 || h.k < 0.03) return; var m = Rigs.rot(w2.pitch, w2.yaw, 0), off = (k - 1) * 1.7, sc = 0.72 * h.k; pen.count += drawAnt(pen.r, m, w2.p[0] + m[0] * off, w2.p[1], w2.p[2] + m[6] * off, sc, h.go ? h.s / (STRIDE * 0.72) : 0.1, pal, lodAt(pen.away(w2.p), 1)); if (pen.near) { var g = { p: w2.p, r: m, s: sc }, sn = Math.sin(t * 15 + k) * 0.4; pen.part(g, 'box', [off / sc, 0.5, 6.4], [1.2 + sn, 0.12, 1.0], c, { m: 'neon', a: 0.6 }); } });
        });
      };
      return me;
    }));

    /* The war room: the farm at a twentieth on a tray of sand, a counter on
       it for every one of us where we really are, two little flags; and two
       generals, who point. */
    Rigs.register('antfarm_warroom', kind(function (spec, ctx) {
      var me = { at: spec.p, radius: 24, reach: 260, kind: 'antfarm_warroom', look: [0, 0] }, k = spec.k, c = spec.c;
      var on = function (p) { return [spec.p[0] + (p[0] - c[0]) * k, spec.p[1] + 0.1 + Math.max(0, p[1]) * k * 1.2, spec.p[2] + (p[2] - c[2]) * k]; };
      me.draw = function (pen, t) {
        var people = ctx.players ? ctx.players() : [], flags = ctx.flagSpots ? ctx.flagSpots() : [], i, hot = null;
        for (i = 0; i < people.length; i++) { var q = on(people[i].pos), team = people[i].team === 'red' ? 'red' : 'blue', f = frame(q, 0, 1), bob = Math.abs(Math.sin(t * 5 + i)) * 0.1; if (people[i].pos[1] < -3) f.p[1] = spec.p[1] - 0.1; pen.part(f, 'box', [0, 0.42 + bob, 0], [0.6, 0.84, 0.5], TEAM_NEON[team], { m: 'neon' }); pen.part(f, 'box', [0, 1.02 + bob, 0], [0.42, 0.42, 0.42], '#fff0d0'); if (people[i].me) { pen.part(f, 'box', [0, 2.0 + bob, 0], [0.4, 0.4, 0.4], '#ffffff', { m: 'neon', rx: 0.78, rz: 0.78, ry: t * 2 }); } }
        for (i = 0; i < flags.length; i++) { if (!flags[i].pos) continue; var g = frame(on(flags[i].pos), 0, 1), col = TEAM_NEON[flags[i].team], out = flags[i].state !== 'home'; if (out) hot = g.p; pen.part(g, 'box', [0, 1.3, 0], [0.12, 2.6, 0.12], '#f0d6a4'); pen.part(g, 'box', [0.6, 2.2, 0], [1.2, 0.8, 0.1], col, { m: 'neon', ry: Math.sin(t * 5) * 0.3 }); if (out) pen.part(g, 'cyl', [0, 0.04, 0], [2.0 + Math.sin(t * 6) * 0.6, 0.06, 2.0 + Math.sin(t * 6) * 0.6], col, { m: 'neon', a: 0.4 }); }
        // the generals, either side of the tray
        (spec.generals || []).forEach(function (G, j) { var gf = frame(G.p, G.yaw, 0.92), aim = hot || [spec.p[0] + Math.sin(t * 0.5 + j) * 8, spec.p[1], spec.p[2] + Math.cos(t * 0.4 + j) * 5], v = Rigs.local(gf, [aim[0] - G.p[0], 0, aim[2] - G.p[2]]), g2 = figure(pen, gf, t, { seed: j * 3 + 1, rear: 0.55, wave: false, sit: true, hat: 'peaked', turn: clamp(Math.atan2(v[0], v[2]), -0.8, 0.8), nod: 0.5, tone: j ? 'blue' : 'red', jaw: hot ? Math.abs(Math.sin(t * 7 + j)) * 0.4 : 0 }), h = g2.hand; pen.rod(h, [aim[0], aim[1] + 1.4, aim[2]], 0.22, '#f0d6a4', null, 'box'); });
      };
      return me;
    }));
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH;
    Intro.register('br_antfarm', {
      tagline: 'Lights out was an hour ago.',
      accent: '#4ff0e0',
      cues: [[0.3, 'br_antfarm_tap', 0.6], [2.4, 'br_antfarm_chitter', 0.8], [3.4, 'br_antfarm_drip', 0.6]],
      tagY: 640, tagAt: 4.0,
      setup: function (r) { var d = []; for (var i = 0; i < 60; i++) d.push([r() * VW, r() * VH, 4 + r() * 22, 20 + r() * 50]); return d; },
      draw: function (ctx, t, d) {
        var g = ctx.createLinearGradient(0, 0, 0, VH); g.addColorStop(0, '#18b6c0'); g.addColorStop(1, '#0a5a70'); ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
        ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.lineWidth = 2;
        d.forEach(function (q) { var y = VH + 40 - ((q[1] + t * q[3]) % (VH + 80)); ctx.beginPath(); ctx.arc(q[0], y, q[2], 0, K.TAU); ctx.stroke(); });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'The Ant Farm').toUpperCase(), k = K.outBack(K.seg(t, 2.2, 3.0), 1.4); if (k <= 0) return;
        ctx.save(); ctx.translate(VW / 2, 440); ctx.scale(k, k); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.font = 'bold ' + K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 150, 1300, 0) + 'px ' + K.HEAVY;
        ctx.lineWidth = 16; ctx.strokeStyle = '#06384a'; ctx.strokeText(name, 0, 0); ctx.fillStyle = '#eafffb'; ctx.fillText(name, 0, 0); ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('br_antfarm', {
      camera: [[40, 34, 62], [0, 8, 0], 46],
      sky: { top: '#5a68c0', horizon: '#34376f', sun: [0.31, 0.82, -0.48], clouds: 0, tint: '#ffe8c0' },
      build: function (parts, k) {
        k.box([0, -1, 0], [120, 2, 90], '#f4dcae', { st: 1 });
        k.box([-26, 9, -14], [34, 18, 30], '#18b6c0', { m: 'neon' }); k.box([26, 9, -14], [34, 18, 30], '#1ea8d8', { m: 'neon' });
        k.box([-26, 19, -14], [38, 2, 34], '#3cb043', { st: 1 }); k.box([26, 19, -14], [38, 2, 34], '#3cb043', { st: 1 });
        k.player(-6, 14, 2.6, { anim: 'run', time: 0.3 });
      }
    });
  }
})(window);
