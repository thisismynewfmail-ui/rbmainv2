/* The Midnight Mystery Hour (app/game/maps/events/whodunit/onair.py): its
   painted surfaces, its moving parts, the client half of its twist, its
   arrival and its picture.

   The surfaces are mostly glazes: a pattern in thin darks and lights over
   whatever colour the part is, so one herringbone does for honey floors and
   walnut ones, one set of folds for every curtain.  The light is painted
   too: soft pools and washes (parts that are nothing but their decal). */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var HONEY = '#e2a254', INK = '#14161e', CREAM = '#f6e8c8', GOLD = '#f2bc3c', JADE = '#1fa08e', CORAL = '#f2603e',
      NAVY = '#223070', RED = '#e02c2c', CHROME = '#d6dde6', AMBER = '#ffb84a', MINT = '#a8e8cc', BRASSY = '#d8a040';
  var DECO = '"Futura", "Century Gothic", "Trebuchet MS", Verdana, sans-serif';

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) (function () {
    var paint = function (name, fn) { T.registerPainter('onair_' + name, fn); };
    function noise(seed) {
      var s = seed;
      return function () { s = (s * 16807 + 11) % 2147483647; return s / 2147483647; };
    }
    function fill(ctx, c, x, y, w, h) {
      ctx.fillStyle = c;
      ctx.fillRect(x || 0, y || 0, w === undefined ? 128 : w, h === undefined ? 128 : h);
    }
    function line(ctx, pts, c, w, close) {
      ctx.strokeStyle = c; ctx.lineWidth = w || 2; ctx.lineJoin = 'miter';
      ctx.beginPath();
      pts.forEach(function (p, i) { if (i) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); });
      if (close) ctx.closePath();
      ctx.stroke();
    }
    function shape(ctx, pts, c) {
      ctx.fillStyle = c;
      ctx.beginPath();
      pts.forEach(function (p, i) { if (i) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); });
      ctx.closePath(); ctx.fill();
    }
    function disc(ctx, x, y, r, c) { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); }
    function ring(ctx, x, y, r, c, w) { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.stroke(); }
    function text(ctx, s, x, y, px, c, o) {
      o = o || {};
      ctx.save();
      ctx.font = (o.style || 'bold') + ' ' + px + 'px ' + (o.font || DECO);
      ctx.textAlign = o.align || 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = c;
      var w = ctx.measureText(s).width, k = o.fit && w > o.fit ? o.fit / w : 1;
      ctx.translate(x, y); ctx.scale(k * (o.sx || 1), o.sy || 1);
      if (o.stroke) { ctx.strokeStyle = o.stroke; ctx.lineWidth = o.sw || 3; ctx.lineJoin = 'round'; ctx.strokeText(s, 0, 0); }
      ctx.fillText(s, 0, 0);
      ctx.restore();
    }
    function shade(ctx, a, b, vertical) {
      var g = vertical === false ? ctx.createLinearGradient(0, 0, 128, 0) : ctx.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, a); g.addColorStop(1, b);
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
    }
    var D = function (a) { return 'rgba(20,8,0,' + a + ')'; }, L = function (a) { return 'rgba(255,244,214,' + a + ')'; };

    // ---- glazes: floors
    paint('parquet', function (ctx) {
      // herringbone, two to one, that meets itself at every edge
      var r = noise(77), u = 16;
      function block(x, y, w, h) {
        var g = r();
        ctx.fillStyle = g > 0.5 ? D(0.03 + (g - 0.5) * 0.4) : L(0.03 + g * 0.3);
        [[0, 0], [128, 0], [0, 128], [-128, 0], [0, -128], [128, 128]].forEach(function (o) {
          ctx.fillStyle = g > 0.5 ? D(0.03 + (g - 0.5) * 0.4) : L(0.03 + g * 0.3);
          ctx.fillRect(x + o[0], y + o[1], w, h);
          ctx.strokeStyle = D(0.42); ctx.lineWidth = 1.2; ctx.strokeRect(x + o[0], y + o[1], w, h);
        });
      }
      for (var c = 0; c < 8; c++) for (var m = 0; m < 2; m++) {
        block(c * u, ((c + 4 * m) % 8) * u, 2 * u, u);
        block(c * u, ((c + 1 + 4 * m) % 8) * u, u, 2 * u);
      }
    });
    paint('boards', function (ctx) {
      var r = noise(31);
      for (var i = 0; i < 6; i++) {
        var y = i * 21.34;
        fill(ctx, i % 2 ? D(0.06 + r() * 0.08) : L(0.05 + r() * 0.06), 0, y, 128, 21.4);
        fill(ctx, D(0.5), 0, y, 128, 1.6);
        var x = 20 + r() * 90;
        fill(ctx, D(0.45), x, y, 1.4, 21);
        disc(ctx, x - 4, y + 6, 1.1, D(0.5)); disc(ctx, x + 5, y + 6, 1.1, D(0.5));
        ctx.strokeStyle = D(0.1); ctx.lineWidth = 1;
        for (var g = 0; g < 3; g++) { ctx.beginPath(); ctx.moveTo(0, y + 5 + g * 6); ctx.bezierCurveTo(40, y + 2 + g * 6, 80, y + 9 + g * 6, 128, y + 5 + g * 6); ctx.stroke(); }
      }
    });
    paint('terrazzo', function (ctx) {
      var r = noise(5), cols = ['rgba(246,232,200,0.85)', 'rgba(31,160,142,0.8)', 'rgba(242,188,60,0.75)', 'rgba(242,96,62,0.7)', 'rgba(150,160,180,0.6)'];
      for (var i = 0; i < 170; i++) {
        var x = r() * 128, y = r() * 128, s = 1.4 + r() * 3.2, a = r() * 3;
        ctx.save(); ctx.translate(x, y); ctx.rotate(a);
        shape(ctx, [[-s, -s * 0.5], [s * 0.4, -s * 0.8], [s, s * 0.3], [-s * 0.3, s * 0.7]], cols[(r() * cols.length) | 0]);
        ctx.restore();
      }
      ctx.strokeStyle = GOLD; ctx.lineWidth = 3; ctx.strokeRect(0.5, 0.5, 127, 127);
    });
    paint('checker', function (ctx) {
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        if ((i + j) % 2) fill(ctx, 'rgba(12,16,30,0.82)', i * 32, j * 32, 32, 32);
        fill(ctx, L(0.12), i * 32 + 2, j * 32 + 2, 28, 3);
      }
      for (var g = 0; g < 128; g += 32) { fill(ctx, D(0.25), g, 0, 1, 128); fill(ctx, D(0.25), 0, g, 128, 1); }
    });
    paint('grid', function (ctx) {
      var r = noise(12);
      for (var i = 0; i < 6; i++) for (var j = 0; j < 6; j++) {
        fill(ctx, r() > 0.5 ? L(0.02 + r() * 0.14) : D(r() * 0.07), i * 21.33, j * 21.33, 21.33, 21.33);
        fill(ctx, L(0.32), i * 21.33 + 3, j * 21.33 + 3, 9, 2);
      }
      for (var g = 0; g <= 6; g++) { fill(ctx, D(0.34), g * 21.33 - 0.7, 0, 1.5, 128); fill(ctx, D(0.34), 0, g * 21.33 - 0.7, 128, 1.5); }
    });
    paint('plate', function (ctx) {
      for (var i = 0; i < 8; i++) for (var j = 0; j < 8; j++) {
        ctx.save(); ctx.translate(i * 16 + 8, j * 16 + 8); ctx.rotate((i + j) % 2 ? Math.PI / 4 : -Math.PI / 4);
        ctx.fillStyle = L(0.3); ctx.beginPath(); ctx.ellipse(-0.6, -0.6, 6, 2, 0, 0, TAU); ctx.fill();
        ctx.fillStyle = D(0.4); ctx.beginPath(); ctx.ellipse(0.6, 0.8, 6, 2, 0, 0, TAU); ctx.fill();
        ctx.restore();
      }
      ctx.strokeStyle = D(0.6); ctx.lineWidth = 2.4; ctx.strokeRect(0, 0, 128, 128);
      [[6, 6], [122, 6], [6, 122], [122, 122]].forEach(function (p) { disc(ctx, p[0], p[1], 2.6, D(0.5)); disc(ctx, p[0] - 0.6, p[1] - 0.6, 1.6, L(0.4)); });
    });
    paint('wet', function (ctx) {
      // big wet pavers: the joints dark, the sky and the sign lying in them
      var r = noise(9);
      for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) {
        fill(ctx, r() > 0.5 ? 'rgba(160,190,255,' + (r() * 0.12) + ')' : D(r() * 0.16), i * 42.7, j * 42.7, 42.7, 42.7);
      }
      for (var k = 0; k < 9; k++) {
        ctx.fillStyle = 'rgba(190,214,255,' + (0.08 + r() * 0.12) + ')';
        ctx.beginPath(); ctx.ellipse(r() * 128, r() * 128, 8 + r() * 20, 3 + r() * 6, 0, 0, TAU); ctx.fill();
      }
      for (var s = 0; s < 26; s++) { ring(ctx, r() * 128, r() * 128, 1.5 + r() * 3, 'rgba(210,228,255,0.3)', 1); }
      for (var g = 0; g < 3; g++) { fill(ctx, 'rgba(6,8,24,0.5)', g * 42.7 - 1, 0, 2.4, 128); fill(ctx, 'rgba(6,8,24,0.5)', 0, g * 42.7 - 1, 128, 2.4); }
    });
    paint('carpet', function (ctx) {
      // the house carpet: bolts of lightning between fans, in gold and jade
      [[32, 34], [96, 98]].forEach(function (p) {
        for (var k = 0; k < 5; k++) {
          ctx.fillStyle = k % 2 ? 'rgba(242,188,60,0.85)' : 'rgba(31,160,142,0.9)';
          ctx.beginPath(); ctx.moveTo(p[0], p[1] + 14);
          ctx.arc(p[0], p[1] + 14, 27, Math.PI + k * Math.PI / 5 + 0.05, Math.PI + (k + 1) * Math.PI / 5 - 0.05); ctx.closePath(); ctx.fill();
        }
        disc(ctx, p[0], p[1] + 14, 7, 'rgba(246,232,200,0.95)');
      });
      [[96, 30], [32, 94]].forEach(function (p) {
        shape(ctx, [[p[0] + 6, p[1] - 26], [p[0] - 13, p[1] + 3], [p[0] - 2, p[1] + 3], [p[0] - 8, p[1] + 26], [p[0] + 13, p[1] - 6], [p[0] + 2, p[1] - 6]], 'rgba(255,214,110,0.95)');
      });
      line(ctx, [[0, 64], [16, 56], [32, 64], [48, 56], [64, 64], [80, 56], [96, 64], [112, 56], [128, 64]], 'rgba(246,232,200,0.35)', 2);
      line(ctx, [[0, 128], [16, 120], [32, 128], [48, 120], [64, 128], [80, 120], [96, 128], [112, 120], [128, 128]], 'rgba(246,232,200,0.35)', 2);
      line(ctx, [[0, 0], [16, -8], [32, 0], [48, -8], [64, 0]], 'rgba(246,232,200,0.35)', 2);
    });
    paint('rays', function (ctx) {
      // a sunburst off the bottom edge: for a ceiling, a floor, a pediment
      for (var k = 0; k < 12; k++) {
        if (k % 2) continue;
        var a = Math.PI + k * Math.PI / 12, b = a + Math.PI / 12;
        shape(ctx, [[64, 128], [64 + Math.cos(a) * 190, 128 + Math.sin(a) * 190], [64 + Math.cos(b) * 190, 128 + Math.sin(b) * 190]], 'rgba(242,188,60,0.85)');
      }
      for (var q = 0; q < 3; q++) {
        ctx.strokeStyle = 'rgba(255,240,200,0.75)'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.arc(64, 128, 26 + q * 9, Math.PI, 0); ctx.stroke();
      }
      ctx.fillStyle = 'rgba(255,214,110,1)'; ctx.beginPath(); ctx.arc(64, 128, 20, Math.PI, 0); ctx.fill();
    });

    // ---- glazes: walls and ceilings
    paint('veneer', function (ctx) {
      // two leaves of the same tree, opened like a book
      [0, 1].forEach(function (m) {
        ctx.save();
        if (m) { ctx.translate(128, 0); ctx.scale(-1, 1); }
        ctx.beginPath(); ctx.rect(0, 0, 64, 128); ctx.clip();
        var r = noise(41);
        for (var k = 0; k < 17; k++) {
          ctx.strokeStyle = k % 3 ? D(0.07 + r() * 0.12) : L(0.1 + r() * 0.1);
          ctx.lineWidth = 1 + r() * 2.2;
          var x = 66 - k * 4.4;
          ctx.beginPath(); ctx.moveTo(x, -4); ctx.bezierCurveTo(x - 6 - k, 34, x + 12 - k * 1.6, 66, x - 2, 132); ctx.stroke();
        }
        ctx.restore();
      });
      fill(ctx, D(0.35), 63.4, 0, 1.2, 128);
      shade(ctx, D(0.0), D(0.26));
      fill(ctx, D(0.3), 0, 0, 1.4, 128); fill(ctx, L(0.25), 126.6, 0, 1.4, 128);
    });
    paint('panel', function (ctx) {
      // plaster drawn into a stepped deco panel
      shade(ctx, L(0.1), D(0.2));
      function step(i, c, w) {
        line(ctx, [[i + 12, i], [128 - i - 12, i], [128 - i - 12, i + 6], [128 - i - 6, i + 6], [128 - i - 6, i + 12], [128 - i, i + 12],
                   [128 - i, 128 - i - 12], [128 - i - 6, 128 - i - 12], [128 - i - 6, 128 - i - 6], [128 - i - 12, 128 - i - 6], [128 - i - 12, 128 - i],
                   [i + 12, 128 - i], [i + 12, 128 - i - 6], [i + 6, 128 - i - 6], [i + 6, 128 - i - 12], [i, 128 - i - 12],
                   [i, i + 12], [i + 6, i + 12], [i + 6, i + 6], [i + 12, i + 6]], c, w, true);
      }
      step(9, 'rgba(184,132,42,0.9)', 2.4); step(14, 'rgba(184,132,42,0.45)', 1.2);
      [[64, 9], [64, 119]].forEach(function (p) { shape(ctx, [[p[0], p[1] - 6], [p[0] + 9, p[1]], [p[0], p[1] + 6], [p[0] - 9, p[1]]], 'rgba(184,132,42,0.95)'); });
    });
    paint('flute', function (ctx) {
      for (var i = 0; i < 6; i++) {
        var g = ctx.createLinearGradient(i * 21.33, 0, (i + 1) * 21.33, 0);
        g.addColorStop(0, D(0.42)); g.addColorStop(0.3, D(0.12)); g.addColorStop(0.62, L(0.28)); g.addColorStop(0.86, D(0.05)); g.addColorStop(1, D(0.42));
        ctx.fillStyle = g; ctx.fillRect(i * 21.33, 0, 21.4, 128);
      }
    });
    paint('folds', function (ctx) {
      var x = 0, r = noise(8);
      while (x < 128) {
        var w = 9 + r() * 9;
        var g = ctx.createLinearGradient(x, 0, x + w, 0);
        g.addColorStop(0, 'rgba(0,0,10,0.5)'); g.addColorStop(0.35, 'rgba(0,0,10,0.05)'); g.addColorStop(0.6, 'rgba(255,255,255,0.22)'); g.addColorStop(1, 'rgba(0,0,10,0.42)');
        ctx.fillStyle = g; ctx.fillRect(x, 0, w + 0.5, 128);
        x += w;
      }
      shade(ctx, 'rgba(0,0,10,0.3)', 'rgba(0,0,10,0)');
    });
    paint('acoustic', function (ctx) {
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        fill(ctx, (i + j) % 2 ? L(0.08) : D(0.06), i * 32, j * 32, 32, 32);
        fill(ctx, D(0.35), i * 32, j * 32 + 30.6, 32, 1.4); fill(ctx, D(0.35), i * 32 + 30.6, j * 32, 1.4, 32);
        for (var a = 0; a < 4; a++) for (var c = 0; c < 4; c++) disc(ctx, i * 32 + 5.5 + a * 7, j * 32 + 5.5 + c * 7, 1.5, D(0.42));
      }
    });
    paint('quilt', function (ctx) {
      for (var i = -1; i < 5; i++) for (var j = -1; j < 5; j++) {
        var x = i * 32 + (j % 2 ? 16 : 0), y = j * 32;
        var g = ctx.createRadialGradient(x + 16, y + 12, 1, x + 16, y + 16, 20);
        g.addColorStop(0, L(0.3)); g.addColorStop(1, D(0.26));
        shape(ctx, [[x + 16, y - 0], [x + 32, y + 16], [x + 16, y + 32], [x, y + 16]], g);
      }
      for (var k = -4; k < 9; k++) { line(ctx, [[k * 32 - 16, -16], [k * 32 + 144, 144]], D(0.3), 1.6); line(ctx, [[k * 32 + 144, -16], [k * 32 - 16, 144]], D(0.3), 1.6); }
      for (var m = 0; m < 5; m++) for (var n = 0; n < 5; n++) { disc(ctx, m * 32, n * 32, 2.4, 'rgba(242,188,60,0.95)'); disc(ctx, m * 32 + 16, n * 32 + 16, 2.4, 'rgba(242,188,60,0.95)'); }
    });
    paint('coffer', function (ctx) {
      fill(ctx, D(0.24), 0, 0, 128, 128);
      [[6, D(0.3)], [14, L(0.16)], [22, D(0.24)], [30, L(0.22)]].forEach(function (q) { fill(ctx, q[1], q[0], q[0], 128 - q[0] * 2, 128 - q[0] * 2); });
      for (var k = 0; k < 8; k++) {
        var a = k * TAU / 8;
        shape(ctx, [[64, 64], [64 + Math.cos(a) * 26, 64 + Math.sin(a) * 26], [64 + Math.cos(a + 0.36) * 26, 64 + Math.sin(a + 0.36) * 26]], 'rgba(242,188,60,0.75)');
      }
      disc(ctx, 64, 64, 8, 'rgba(255,236,190,0.95)');
      ctx.strokeStyle = 'rgba(242,188,60,0.8)'; ctx.lineWidth = 2; ctx.strokeRect(30, 30, 68, 68);
    });
    paint('fans', function (ctx) {
      // a deco paper: scallop on scallop
      for (var j = 5; j >= -1; j--) for (var i = -1; i < 5; i++) {
        var x = i * 32 + (j % 2 ? 16 : 0), y = j * 24 + 24;
        [[16, D(0.24)], [13, L(0.2)], [9, 'rgba(242,188,60,0.6)'], [6, D(0.2)], [3, 'rgba(242,188,60,0.9)']].forEach(function (q) {
          ctx.fillStyle = q[1]; ctx.beginPath(); ctx.arc(x + 16, y, q[0], Math.PI, 0); ctx.fill();
        });
      }
    });
    paint('brick', function (ctx) {
      var r = noise(3);
      for (var j = 0; j < 8; j++) for (var i = -1; i < 4; i++) {
        var x = i * 42.7 + (j % 2 ? 21 : 0);
        fill(ctx, r() > 0.5 ? D(r() * 0.22) : L(r() * 0.14), x, j * 16, 42.7, 16);
        fill(ctx, L(0.22), x, j * 16, 1.6, 16); fill(ctx, L(0.22), x, j * 16, 42.7, 1.6);
      }
    });

    // ---- light, painted
    var HUES = { w: '255,214,140', r: '255,60,36', v: '176,116,255', b: '120,190,255', g: '110,255,190', p: '255,140,190', a: '255,176,60' };
    Object.keys(HUES).forEach(function (k) {
      paint('pool_' + k, function (ctx) {
        var g = ctx.createRadialGradient(64, 64, 2, 64, 64, 63);
        [[0, 0.55], [0.25, 0.4], [0.55, 0.17], [0.8, 0.05], [1, 0]].forEach(function (q) { g.addColorStop(q[0], 'rgba(' + HUES[k] + ',' + q[1] + ')'); });
        ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      });
      paint('wash_' + k, function (ctx) {
        var g = ctx.createLinearGradient(0, 0, 0, 128);
        [[0, 0.62], [0.2, 0.36], [0.55, 0.13], [1, 0]].forEach(function (q) { g.addColorStop(q[0], 'rgba(' + HUES[k] + ',' + q[1] + ')'); });
        ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      });
    });
    paint('wash_u', function (ctx) {
      // up a wall from its foot: a floodlight on the tower
      var g = ctx.createLinearGradient(0, 128, 0, 0);
      [[0, 0.7], [0.25, 0.42], [0.6, 0.14], [1, 0]].forEach(function (q) { g.addColorStop(q[0], 'rgba(255,196,110,' + q[1] + ')'); });
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
    });
    paint('beam', function (ctx) {
      // a shaft of light, narrow at the top
      var g = ctx.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, 'rgba(255,240,200,0.5)'); g.addColorStop(1, 'rgba(255,240,200,0)');
      shape(ctx, [[54, 0], [74, 0], [124, 128], [4, 128]], g);
    });

    // ---- the city
    function windows(name, cols, rows, lit, wide, tall, seed, colours) {
      paint(name, function (ctx) {
        var r = noise(seed), w = 128 / cols, h = 128 / rows;
        for (var j = 0; j < rows; j++) {
          var floorLit = r() < 0.12 ? 0.95 : lit;
          for (var i = 0; i < cols; i++) {
            if (r() > floorLit) continue;
            ctx.fillStyle = colours[(r() * colours.length) | 0];
            ctx.globalAlpha = 0.55 + r() * 0.45;
            ctx.fillRect(i * w + w * (1 - wide) / 2, j * h + h * (1 - tall) / 2, w * wide, h * tall);
          }
        }
        ctx.globalAlpha = 1;
      });
    }
    var LIT = ['#ffd27a', '#ffe2a4', '#ffc05a', '#fff1c8', '#ffb35a', '#cfe8ff'];
    windows('lights_a', 10, 22, 0.42, 0.52, 0.56, 101, LIT);
    windows('lights_b', 7, 26, 0.26, 0.5, 0.5, 203, LIT);
    windows('lights_c', 14, 14, 0.5, 0.45, 0.62, 307, LIT.concat(['#ff9a8a']));
    paint('tower', function (ctx) {
      // our own shaft: stone piers, dark spandrels, a few people working late
      var r = noise(63);
      fill(ctx, 'rgba(20,18,40,0.34)');
      for (var i = 0; i < 4; i++) {
        for (var j = 0; j < 6; j++) {
          var x = i * 32 + 9, y = j * 21.3 + 3, on = r() < 0.34;
          fill(ctx, on ? '#ffd88a' : '#1a2044', x, y, 14, 13);
          fill(ctx, 'rgba(10,10,24,0.7)', x + 6.4, y, 1.4, 13);
          fill(ctx, GOLD, x, y + 14.4, 14, 1.4);
        }
        fill(ctx, 'rgba(255,240,210,0.2)', i * 32 + 1, 0, 3, 128); fill(ctx, 'rgba(0,0,20,0.35)', i * 32 + 28, 0, 3, 128);
      }
    });
    paint('streets', function (ctx) {
      // forty floors down: blocks, avenues, headlamps and tail lamps
      fill(ctx, '#0c1230');
      for (var i = 0; i < 4; i++) for (var j = 0; j < 6; j++) {
        fill(ctx, '#141b42', i * 32 + 5, j * 21.3 + 3, 23, 15.6);
      }
      var r = noise(90);
      for (var k = 0; k < 4; k++) for (var s = 0; s < 30; s++) {
        fill(ctx, s % 2 ? '#ffe2a4' : '#ff5a3a', k * 32 + (s % 2 ? 0.2 : 2.6), r() * 128, 1.5, 1.8);
      }
      for (var m = 0; m < 6; m++) for (var t = 0; t < 22; t++) fill(ctx, t % 3 ? '#ffc878' : '#ff7a4a', r() * 128, m * 21.3 + (t % 2 ? 0.2 : 1.5), 1.6, 1.2);
      for (var q = 0; q < 60; q++) fill(ctx, 'rgba(255,220,150,0.8)', r() * 128, r() * 128, 1, 1);
    });

    // ---- signs with a light in them
    function box(ctx, back, edge) { fill(ctx, edge); fill(ctx, back, 5, 5, 118, 118); }
    paint('on', function (ctx) {
      var g = ctx.createRadialGradient(64, 64, 10, 64, 64, 90);
      g.addColorStop(0, '#ff5a40'); g.addColorStop(1, '#c81414');
      box(ctx, g, '#ffd8c0');
      text(ctx, 'ON AIR', 64, 68, 74, '#fff6e4', { sx: 0.42, font: DECO });
    });
    paint('off', function (ctx) {
      box(ctx, '#3a1418', '#6a5a5a');
      text(ctx, 'ON AIR', 64, 68, 74, '#7a3a3a', { sx: 0.42 });
    });
    paint('standby', function (ctx) {
      box(ctx, '#ffb02a', '#fff0c8');
      text(ctx, 'STAND', 64, 42, 46, '#3a1c00', { sx: 0.62 }); text(ctx, 'BY', 64, 90, 46, '#3a1c00', { sx: 0.9 });
    });
    paint('applause', function (ctx) {
      box(ctx, '#fff0b8', '#f2bc3c');
      text(ctx, 'APPLAUSE', 64, 68, 66, '#c81e1e', { sx: 0.31 });
    });
    paint('applause_off', function (ctx) {
      box(ctx, '#4a4238', '#6a5a4a');
      text(ctx, 'APPLAUSE', 64, 68, 66, '#6a4a40', { sx: 0.31 });
    });

    // ---- metalwork and instruments
    paint('liftdoor', function (ctx) {
      fill(ctx, 'rgba(60,34,8,0.28)');
      for (var k = 0; k < 9; k++) {
        var a = -Math.PI / 2 + (k - 4) * 0.17;
        line(ctx, [[64, 122], [64 + Math.cos(a) * 128, 122 + Math.sin(a) * 128]], k % 2 ? 'rgba(255,240,190,0.75)' : 'rgba(70,36,4,0.8)', 3);
      }
      [18, 30, 42].forEach(function (r) { ctx.strokeStyle = 'rgba(255,236,170,0.9)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(64, 122, r, Math.PI, 0); ctx.stroke(); });
      shape(ctx, [[64, 6], [74, 22], [64, 38], [54, 22]], 'rgba(255,240,190,0.95)');
      ctx.strokeStyle = 'rgba(70,36,4,0.8)'; ctx.lineWidth = 4; ctx.strokeRect(3, 3, 122, 122);
    });
    paint('liftdial', function (ctx) {
      fill(ctx, INK); disc(ctx, 64, 88, 62, GOLD); fill(ctx, INK, 0, 104, 128, 24);
      disc(ctx, 64, 88, 56, '#fff2d0'); fill(ctx, GOLD, 0, 101, 128, 5); fill(ctx, INK, 0, 106, 128, 22);
      for (var k = 0; k <= 8; k++) {
        var a = Math.PI + k * Math.PI / 8, f = k === 0 ? 'G' : String(k * 5);
        text(ctx, f, 64 + Math.cos(a) * 43, 90 + Math.sin(a) * 43, 14, INK);
      }
      disc(ctx, 64, 88, 8, GOLD);
    });
    paint('clock', function (ctx) {
      fill(ctx, INK); disc(ctx, 64, 64, 60, GOLD); disc(ctx, 64, 64, 55, '#fff6e0');
      for (var k = 0; k < 12; k++) {
        ctx.save(); ctx.translate(64, 64); ctx.rotate(k * TAU / 12);
        fill(ctx, k % 3 ? INK : RED, k % 3 ? -2 : -4, -52, k % 3 ? 4 : 8, k % 3 ? 10 : 16); ctx.restore();
      }
      ring(ctx, 64, 64, 30, 'rgba(184,132,42,0.7)', 2);
    });
    paint('gauge', function (ctx) {
      fill(ctx, '#2a2e3a'); disc(ctx, 64, 64, 56, BRASSY); disc(ctx, 64, 64, 49, '#fff6dc');
      ctx.lineWidth = 7; ctx.strokeStyle = '#e8402a'; ctx.beginPath(); ctx.arc(64, 64, 38, -0.7, 0.75); ctx.stroke();
      ctx.strokeStyle = '#3aa05a'; ctx.beginPath(); ctx.arc(64, 64, 38, 2.4, 5.4); ctx.stroke();
      for (var k = 0; k <= 10; k++) { var a = 2.4 + k * 0.46; line(ctx, [[64 + Math.cos(a) * 44, 64 + Math.sin(a) * 44], [64 + Math.cos(a) * 33, 64 + Math.sin(a) * 33]], INK, 2); }
      ctx.save(); ctx.translate(64, 64); ctx.rotate(-0.9); fill(ctx, INK, -3, -38, 6, 46); ctx.restore(); disc(ctx, 64, 64, 7, INK);
    });
    paint('vu', function (ctx) {
      fill(ctx, '#ffe9b8'); ctx.strokeStyle = INK; ctx.lineWidth = 6; ctx.strokeRect(3, 3, 122, 122);
      ctx.lineWidth = 5; ctx.strokeStyle = INK; ctx.beginPath(); ctx.arc(64, 132, 88, -2.35, -1.2); ctx.stroke();
      ctx.lineWidth = 11; ctx.strokeStyle = '#e02c1c'; ctx.beginPath(); ctx.arc(64, 132, 88, -1.2, -0.78); ctx.stroke();
      for (var k = 0; k < 8; k++) { var a = -2.35 + k * 0.224; line(ctx, [[64 + Math.cos(a) * 88, 132 + Math.sin(a) * 88], [64 + Math.cos(a) * 76, 132 + Math.sin(a) * 76]], INK, 3); }
      text(ctx, 'VOLUME', 64, 104, 17, INK);
    });
    paint('knobs', function (ctx) {
      fill(ctx, 'rgba(10,12,20,0.35)');
      var cols = ['#ff5a3a', '#ffb02a', '#5aff9a', '#5ac8ff'];
      for (var j = 0; j < 3; j++) for (var i = 0; i < 5; i++) {
        var x = 15 + i * 24.5, y = 26 + j * 38;
        disc(ctx, x, y, 9, '#0a0c14'); disc(ctx, x, y, 7.4, j === 1 ? '#c8d0dc' : '#3a3f50');
        var a = (i * 1.7 + j * 2.3) % 5; line(ctx, [[x, y], [x + Math.cos(a) * 7, y + Math.sin(a) * 7]], j === 1 ? INK : '#ffffff', 2);
        disc(ctx, x, y - 15, 2.8, cols[(i + j) % 4]);
      }
      ctx.strokeStyle = 'rgba(214,221,230,0.8)'; ctx.lineWidth = 2; ctx.strokeRect(2, 2, 124, 124);
    });
    paint('switches', function (ctx) {
      fill(ctx, '#ece6d8');
      for (var i = 0; i < 3; i++) {
        var x = 24 + i * 40;
        [18, 108].forEach(function (y) { disc(ctx, x - 7, y, 5, BRASSY); disc(ctx, x + 7, y, 5, BRASSY); });
        fill(ctx, BRASSY, x - 9, 20, 4, 88); fill(ctx, BRASSY, x + 5, 20, 4, 88); fill(ctx, '#1a1a1e', x - 12, 40 + i * 9, 24, 13);
      }
    });
    paint('stops', function (ctx) {
      fill(ctx, 'rgba(20,8,0,0.35)');
      for (var j = 0; j < 3; j++) for (var i = 0; i < 12; i++) disc(ctx, 9 + i * 10, 24 + j * 38, 4.6, ['#f6e8c8', '#e02c2c', '#f2bc3c', '#1fa08e'][(i + j * 2) % 4]);
    });
    paint('cloth', function (ctx) {
      // a wireless's cloth behind its fretwork
      fill(ctx, '#c8903a');
      for (var i = 0; i < 32; i++) for (var j = 0; j < 32; j++) if ((i + j) % 2) fill(ctx, 'rgba(80,40,8,0.45)', i * 4, j * 4, 4, 4);
      fill(ctx, '#3a2010', 0, 0, 128, 8); fill(ctx, '#3a2010', 0, 120, 128, 8);
      [10, 28, 46, 64, 82, 100, 118].forEach(function (x) { fill(ctx, '#3a2010', x - 3, 0, 6, 128); });
      shape(ctx, [[0, 0], [54, 0], [0, 60]], '#3a2010'); shape(ctx, [[128, 0], [74, 0], [128, 60]], '#3a2010');
    });
    paint('stand', function (ctx) {
      fill(ctx, 'rgba(120,20,10,0.25)'); ctx.strokeStyle = GOLD; ctx.lineWidth = 6; ctx.strokeRect(6, 6, 116, 116);
      text(ctx, 'WMMH', 64, 66, 40, '#fff2d0', { fit: 104, sy: 1.4 });
    });
    paint('spines_a', function (ctx) { spines(ctx, 11, ['#e0402e', '#f2bc3c', '#1fa08e', '#f6e8c8', '#223070', '#8a2a5a', '#e8803a']); });
    paint('spines_b', function (ctx) { spines(ctx, 47, ['#3a6ac8', '#5cd0b8', '#f6e8c8', '#a03ae0', '#e87a94', '#f2bc3c', '#2a5a3a']); });
    paint('spines_c', function (ctx) { spines(ctx, 83, ['#c8503a', '#7a3a1a', '#d8a040', '#f6e8c8', '#4a7a5a', '#b02a44', '#3a3a6a']); });
    function spines(ctx, seed, cols) {
      var r = noise(seed);
      fill(ctx, '#2a1408');
      for (var j = 0; j < 4; j++) {
        var x = 2;
        while (x < 125) {
          var w = 3 + r() * 3.6, h = 25 + r() * 4;
          if (r() < 0.05) { x += w; continue; }
          fill(ctx, cols[(r() * cols.length) | 0], x, j * 32 + 30 - h, w - 0.7, h);
          fill(ctx, 'rgba(255,255,255,0.5)', x + 0.6, j * 32 + 30 - h + 4 + r() * 5, w - 2, 3);
          fill(ctx, 'rgba(0,0,0,0.25)', x + w - 1.6, j * 32 + 30 - h, 1, h);
          x += w;
        }
        fill(ctx, '#8a5a2a', 0, j * 32 + 30, 128, 2.4);
      }
    }
    paint('tubes', function (ctx) {
      fill(ctx, 'rgba(90,50,8,0.35)');
      ['NEWS', 'STUDIOS', 'ARCHIVE', 'PRESIDENT', 'KITCHEN', 'LOST'].forEach(function (n, k) {
        var x = 34 + (k % 2) * 60, y = 24 + ((k / 2) | 0) * 40;
        disc(ctx, x, y, 12, '#1a1008'); ring(ctx, x, y, 12.5, '#ffe2a0', 3);
        fill(ctx, '#fff2d0', x - 25, y + 14, 50, 10); text(ctx, n, x, y + 19.5, 9, INK, { fit: 46 });
      });
    });
    paint('firedoor', function (ctx) {
      var g = ctx.createRadialGradient(64, 70, 6, 64, 70, 80); g.addColorStop(0, '#fff0a0'); g.addColorStop(0.5, '#ff9a2a'); g.addColorStop(1, '#c8300a');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#1a1418'; ctx.lineWidth = 18; ctx.strokeRect(4, 4, 120, 120);
      for (var k = 0; k < 4; k++) fill(ctx, '#1a1418', 10, 24 + k * 25, 108, 9);
    });

    // ---- paper, chalk, boxes
    paint('candy', function (ctx) {
      for (var i = 0; i < 8; i++) fill(ctx, i % 2 ? '#f2603e' : '#fbf4e2', i * 16, 0, 16, 128);
      var r = noise(17), c = ['#f42a6a', '#7af03a', '#ffe02a', '#4a6aff', '#ff8c1a', '#a03ae0'];
      for (var j = 0; j < 3; j++) for (var k = 0; k < 9; k++) { fill(ctx, INK, k * 14 + 2, 20 + j * 36, 12, 20); fill(ctx, c[(r() * 6) | 0], k * 14 + 3, 21 + j * 36, 10, 18); fill(ctx, 'rgba(255,255,255,0.7)', k * 14 + 4, 25 + j * 36, 8, 4); }
    });
    paint('rundown', function (ctx) {
      fill(ctx, '#1c2e28'); ctx.strokeStyle = '#a87a3a'; ctx.lineWidth = 7; ctx.strokeRect(2, 2, 124, 124);
      text(ctx, 'TONIGHT', 64, 15, 13, '#ffe9a8', { font: '"Comic Sans MS", cursive' });
      ['11.58 chimes', '12.00 MYSTERY HOUR', '12.07 scream (LOUDER)', '12.14 body falls', '12.15 another body??', '12.16 nobody move', '12.28 JELLY'].forEach(function (l, i) {
        text(ctx, l, 9, 31 + i * 13.4, 10.4, i === 4 ? '#ff9a8a' : '#eef4ea', { align: 'left', font: '"Comic Sans MS", cursive', style: '', fit: 112 });
      });
    });
    function paper(ctx, tone) { fill(ctx, tone || '#f6ecd2'); shade(ctx, 'rgba(120,80,20,0.02)', 'rgba(120,80,20,0.18)'); }
    paint('maybe', function (ctx) {
      paper(ctx, '#f4ecd0');
      text(ctx, 'BULLETIN', 64, 14, 16, INK, { font: '"Courier New", monospace' });
      ['STRANGE LIGHTS OVER', 'NEW JERSEY. FARMER', 'SAYS TALL THINGS ON', 'THREE LEGS ATE HIS', 'FENCE. INVASION FROM', 'MARS? STAND BY. STOP.', 'FENCE WAS NEW. STOP.'].forEach(function (l, i) {
        text(ctx, l, 8, 32 + i * 12.6, 9.4, '#2a2a30', { align: 'left', font: '"Courier New", monospace', fit: 114 });
      });
      ctx.save(); ctx.translate(68, 78); ctx.rotate(-0.28);
      ctx.strokeStyle = 'rgba(208,20,20,0.86)'; ctx.lineWidth = 5; ctx.strokeRect(-50, -19, 100, 38);
      text(ctx, 'MAYBE', 0, 2, 31, 'rgba(208,20,20,0.86)', { fit: 88 }); ctx.restore();
    });
    paint('fanletter', function (ctx) {
      paper(ctx, '#fff4dc');
      for (var k = 0; k < 9; k++) fill(ctx, 'rgba(80,120,200,0.3)', 6, 26 + k * 11.4, 116, 1);
      var f = '"Comic Sans MS", "Segoe Script", cursive';
      ['Dear Murderer,', 'I think you are swell.', 'Do you do birthdays?', 'Please not my brother', 'Walter. (Or, you know.)', '       Your pal,', '       Edna, age 9'].forEach(function (l, i) {
        text(ctx, l, 8, 16 + i * 14.6, 11, i ? '#3a3a8a' : '#c81e1e', { align: 'left', font: f, style: 'bold', fit: 114 });
      });
      ctx.fillStyle = '#e02c4c'; ctx.beginPath(); ctx.moveTo(26, 118); ctx.bezierCurveTo(6, 104, 14, 94, 26, 102); ctx.bezierCurveTo(38, 94, 46, 104, 26, 118); ctx.fill();
    });
    paint('script', function (ctx) {
      paper(ctx, '#fbf6e4');
      text(ctx, 'THE MIDNIGHT MYSTERY HOUR', 64, 10, 9, '#8a1420', { fit: 116 });
      ['NARR: The killer paused in', 'THE RECORD ARCHIVE...', '(GRAVEL. A DOOR.)', 'VIVIENNE: Who is there?', '(NOBODY ANSWERS.)', '...then in THE GREEN ROOM', 'a glass was set down.', '(SCREAM. No. 4, if any left)', '   turn page QUIETLY'].forEach(function (l, i) {
        text(ctx, l, 6, 24 + i * 12, 8.8, i % 3 === 2 ? '#a02a2a' : '#26262e', { align: 'left', font: '"Courier New", monospace', fit: 116 });
      });
    });
    paint('pigeonholes', function (ctx) {
      fill(ctx, '#5a3418');
      var r = noise(55), c = ['#fbf4e2', '#f0dcc0', '#ffd8d0', '#d8e8f8', '#fff0b0'];
      for (var i = 0; i < 4; i++) for (var j = 0; j < 7; j++) {
        fill(ctx, '#2a1408', i * 32 + 2, j * 18.3 + 2, 28, 14.6);
        var n = (r() * 6) | 0;
        for (var k = 0; k < n; k++) fill(ctx, c[(r() * 5) | 0], i * 32 + 4 + r() * 3, j * 18.3 + 14.6 - k * 2, 21 + r() * 3, 1.6);
        fill(ctx, GOLD, i * 32 + 11, j * 18.3 + 0.4, 10, 1.8);
      }
    });
    paint('mailbag', function (ctx) {
      for (var i = 0; i < 128; i += 5) fill(ctx, 'rgba(90,60,20,0.16)', i, 0, 2, 128);
      text(ctx, 'WMMH', 64, 52, 30, '#7a2a1a'); text(ctx, 'FAN MAIL', 64, 82, 20, '#7a2a1a');
    });
    paint('crate', function (ctx) {
      for (var k = 0; k < 5; k++) { fill(ctx, k % 2 ? 'rgba(90,50,10,0.14)' : 'rgba(255,240,200,0.1)', 0, k * 25.6, 128, 25.6); fill(ctx, 'rgba(50,24,4,0.7)', 0, k * 25.6, 128, 2); }
      ctx.strokeStyle = 'rgba(90,48,12,0.9)'; ctx.lineWidth = 12; ctx.strokeRect(5, 5, 118, 118);
      text(ctx, 'QUIVER', 64, 58, 27, '#c81e5a', { fit: 98 }); text(ctx, 'THIS WAY UP', 64, 82, 12, '#3a1a08');
    });
    paint('fragile', function (ctx) {
      for (var k = 0; k < 5; k++) fill(ctx, 'rgba(50,24,4,0.6)', 0, k * 25.6, 128, 2);
      ctx.strokeStyle = 'rgba(70,36,8,0.9)'; ctx.lineWidth = 10; ctx.strokeRect(4, 4, 120, 120);
      text(ctx, 'FRAGILE', 64, 54, 27, '#b01818', { fit: 100 }); text(ctx, '(VERY)', 64, 82, 16, '#b01818');
    });
    paint('danger', function (ctx) {
      fill(ctx, '#ffe02a'); for (var i = -2; i < 10; i++) { shape(ctx, [[i * 20, 0], [i * 20 + 10, 0], [i * 20 - 4, 16], [i * 20 - 14, 16]], INK); shape(ctx, [[i * 20, 112], [i * 20 + 10, 112], [i * 20 - 4, 128], [i * 20 - 14, 128]], INK); }
      shape(ctx, [[26, 24], [10, 66], [20, 66], [12, 104], [36, 56], [25, 56], [36, 24]], '#e02c1c');
      text(ctx, 'DANGER', 82, 42, 24, INK, { fit: 78, sy: 1.5 }); text(ctx, '50,000', 82, 72, 21, '#c81414', { sy: 1.4 }); text(ctx, 'WATTS', 82, 97, 19, INK, { sy: 1.3 });
    });
    paint('echoes', function (ctx) {
      fill(ctx, 'rgba(0,40,48,0.4)');
      [['HELLO?', 34, 34, 1], ['HELLO?', 78, 24, 0.7], ['hello?', 34, 17, 0.5], ['hello?', 84, 12, 0.38], ['hello?', 110, 8, 0.28]].forEach(function (q, i) {
        text(ctx, q[0], [54, 78, 36, 66, 92][i], [28, 60, 86, 102, 115][i], q[2] * 0.8, 'rgba(170,255,255,' + q[3] + ')');
      });
    });
    paint('star', function (ctx) {
      ctx.fillStyle = GOLD; ctx.beginPath();
      for (var k = 0; k < 10; k++) { var a = -Math.PI / 2 + k * Math.PI / 5, r = k % 2 ? 24 : 58; ctx.lineTo(64 + Math.cos(a) * r, 68 + Math.sin(a) * r); }
      ctx.closePath(); ctx.fill(); ctx.lineWidth = 4; ctx.strokeStyle = '#fff0b8'; ctx.stroke();
    });
    paint('quiver', function (ctx) {
      // the sponsor, in lights: the jelly, the word, the promise
      ctx.save(); ctx.scale(0.47, 1);
      var g = ctx.createLinearGradient(0, 30, 0, 112); g.addColorStop(0, '#c8ff7a'); g.addColorStop(1, '#3ad02a');
      shape(ctx, [[22, 108], [28, 66], [40, 66], [44, 34], [72, 34], [76, 66], [88, 66], [94, 108]], g);
      line(ctx, [[22, 108], [28, 66], [40, 66], [44, 34], [72, 34], [76, 66], [88, 66], [94, 108]], '#f2ffd8', 4, true);
      fill(ctx, 'rgba(255,255,255,0.65)', 46, 40, 6, 22); fill(ctx, 'rgba(255,255,255,0.5)', 32, 72, 6, 30);
      text(ctx, 'QUIVER', 182, 54, 50, '#ff5aa8', { stroke: '#ffe0f0', sw: 3, sy: 1.25, fit: 152 });
      text(ctx, 'SIX SHAKY FLAVORS', 182, 98, 15, '#ffe05a', { fit: 150, sy: 1.4 });
      ctx.restore();
    });

    // ---- people on the wall
    paint('portrait', function (ctx) {
      // the President, who would not turn round for it
      var g = ctx.createRadialGradient(64, 50, 8, 64, 60, 90); g.addColorStop(0, '#8a5a34'); g.addColorStop(1, '#2a160c'); ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#1c2030'; ctx.beginPath(); ctx.moveTo(12, 108); ctx.quadraticCurveTo(20, 74, 50, 70); ctx.lineTo(78, 70); ctx.quadraticCurveTo(108, 74, 116, 108); ctx.closePath(); ctx.fill();
      fill(ctx, '#e8d9b8', 54, 58, 20, 14); fill(ctx, '#f6f2e8', 50, 66, 28, 6);
      ctx.fillStyle = '#e8d9b8'; ctx.beginPath(); ctx.ellipse(64, 42, 19, 23, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#c8ccd4'; ctx.beginPath(); ctx.ellipse(64, 38, 20, 20, 0, Math.PI * 0.94, TAU + 0.18); ctx.fill();
      fill(ctx, '#c8ccd4', 44, 38, 40, 14);
      fill(ctx, GOLD, 8, 108, 112, 16); text(ctx, 'T. P. QUILL, PRESIDENT', 64, 116.5, 9.4, INK, { fit: 106 });
    });
    paint('aldo', function (ctx) {
      fill(ctx, '#5a2a9a'); for (var k = 0; k < 14; k++) if (k % 2) { var a = k * TAU / 14; shape(ctx, [[64, 62], [64 + Math.cos(a) * 130, 62 + Math.sin(a) * 130], [64 + Math.cos(a + 0.45) * 130, 62 + Math.sin(a + 0.45) * 130]], '#7a4ac0'); }
      fill(ctx, INK, 34, 26, 26, 6); fill(ctx, INK, 38, 8, 18, 20); ctx.fillStyle = '#e8d9b8'; ctx.beginPath(); ctx.ellipse(47, 42, 11, 13, 0, 0, TAU); ctx.fill();
      shape(ctx, [[28, 92], [34, 56], [60, 56], [66, 92]], INK); fill(ctx, RED, 42, 57, 10, 6);
      fill(ctx, '#d8a068', 72, 48, 20, 20); fill(ctx, '#7a3a1a', 72, 44, 20, 7); fill(ctx, '#7a3a1a', 78, 62, 8, 8); disc(ctx, 78, 57, 2.4, INK); disc(ctx, 87, 57, 2.4, INK); shape(ctx, [[68, 92], [72, 68], [92, 68], [96, 92]], '#e0402e');
      fill(ctx, '#fff0b8', 0, 92, 128, 36); text(ctx, 'THE GREAT ALDO & CHUM', 64, 101, 11, '#5a2a9a', { fit: 118 }); text(ctx, 'a ventriloquist, on the radio', 64, 112, 8.6, INK, { fit: 118, style: 'italic' }); text(ctx, '(you will have to take his word)', 64, 121, 7.6, INK, { fit: 118, style: 'italic' });
    });

    // ---- the other shows: posters, four wide and five and a half high
    function poster(name, sky, title, when, art, ink) {
      paint('show_' + name, function (ctx) {
        ctx.save(); ctx.scale(128 / 92, 1);
        var g = ctx.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, sky[0]); g.addColorStop(1, sky[1]); ctx.fillStyle = g; ctx.fillRect(0, 0, 92, 128);
        art(ctx);
        fill(ctx, ink || INK, 0, 94, 92, 34); fill(ctx, GOLD, 0, 93, 92, 2);
        title.forEach(function (l, i) { text(ctx, l, 46, (title.length > 1 ? 102 : 105) + i * 10.4, title.length > 1 ? 10.6 : 13, '#fff2d0', { fit: 84 }); });
        text(ctx, when, 46, 122.6, 6.8, GOLD, { fit: 84 });
        ctx.restore();
      });
    }
    poster('a', ['#142a5a', '#5a7ab8'], ['MURDER ON', 'THE EXPRESS'], 'TUESDAYS AT EIGHT', function (c) {
      shape(c, [[0, 60], [20, 30], [36, 52], [56, 20], [80, 56], [92, 44], [92, 94], [0, 94]], '#e8eef8'); shape(c, [[20, 94], [38, 62], [54, 62], [72, 94]], '#3a2a1e');
      fill(c, '#1a1a22', 30, 36, 32, 46); disc(c, 46, 46, 13, '#2a2a34'); disc(c, 46, 46, 6.5, '#fff2a0'); shape(c, [[46, 46], [0, 88], [0, 60]], 'rgba(255,242,160,0.3)'); shape(c, [[46, 46], [92, 88], [92, 60]], 'rgba(255,242,160,0.3)'); shape(c, [[26, 92], [32, 78], [60, 78], [66, 92]], '#c8301e');
    });
    poster('b', ['#7a0e1c', '#2a0610'], ['THE GHOST OF', 'THE PARAGON'], 'WEDNESDAYS, BOX FIVE', function (c) {
      for (var k = 0; k < 8; k++) shape(c, [[k * 12, 0], [k * 12 + 7, 0], [k * 9 + 12, 94], [k * 9 + 8, 94]], 'rgba(0,0,0,0.3)');
      c.fillStyle = '#fbf6ea'; c.beginPath(); c.moveTo(20, 26); c.quadraticCurveTo(46, 12, 72, 26); c.quadraticCurveTo(78, 60, 60, 70); c.quadraticCurveTo(50, 60, 46, 58); c.quadraticCurveTo(30, 58, 22, 46); c.closePath(); c.fill();
      c.fillStyle = '#1a0a10'; c.beginPath(); c.ellipse(34, 38, 7, 5, 0.2, 0, TAU); c.fill(); c.beginPath(); c.ellipse(60, 38, 7, 5, -0.2, 0, TAU); c.fill(); disc(c, 76, 78, 5, '#e02c4c'); line(c, [[76, 78], [62, 92]], '#2a7a3a', 2);
    });
    poster('c', ['#0e4a4e', '#1a8a8a'], ['THE BLUE', 'PARROT'], 'MUSIC FROM A CELLAR IN CHICAGO', function (c) {
      ring(c, 46, 46, 36, GOLD, 4); c.fillStyle = '#3a7aff'; c.beginPath(); c.ellipse(44, 52, 13, 23, -0.3, 0, TAU); c.fill(); disc(c, 53, 28, 10, '#3a7aff'); shape(c, [[62, 24], [73, 30], [61, 36]], GOLD); disc(c, 55, 27, 2.4, '#ffffff');
      shape(c, [[36, 68], [22, 92], [32, 92], [46, 74]], '#e8402e'); fill(c, GOLD, 16, 76, 60, 4);
    });
    poster('d', ['#e8963a', '#7a2a1a'], ['CURSE OF', 'THE TOMB'], 'THURSDAYS AT DUSK', function (c) {
      disc(c, 66, 24, 13, '#fff0b0'); shape(c, [[4, 94], [46, 26], [88, 94]], '#5a2a18'); shape(c, [[46, 26], [88, 94], [54, 94]], '#3a180e');
      c.fillStyle = '#fff0b0'; c.beginPath(); c.ellipse(44, 70, 16, 8, 0, 0, TAU); c.fill(); disc(c, 44, 70, 6, '#1fa08e'); disc(c, 44, 70, 2.6, INK); line(c, [[34, 78], [30, 88], [40, 86]], '#fff0b0', 3);
    });
    poster('e', ['#0a3a6a', '#041428'], ['FATHOMS', 'OF FEAR'], 'FRIDAYS (HOLD YOUR BREATH)', function (c) {
      disc(c, 46, 48, 31, '#c8963a'); disc(c, 46, 48, 21, '#0c2a4a'); ring(c, 46, 48, 21, '#7a5418', 4); disc(c, 39, 41, 6, 'rgba(190,230,255,0.7)'); fill(c, '#a87a2a', 28, 78, 36, 14);
      [[14, 20, 5], [22, 8, 3], [78, 14, 4], [84, 32, 6]].forEach(function (b) { ring(c, b[0], b[1], b[2], 'rgba(200,240,255,0.9)', 1.6); });
    });
    poster('f', ['#f2a05a', '#8a3a6a'], ['DEATH IN', 'THE CLOUDS'], 'SATURDAYS AT 10,000 FEET', function (c) {
      c.fillStyle = '#e4e8f0'; c.beginPath(); c.ellipse(46, 40, 42, 15, -0.12, 0, TAU); c.fill(); c.fillStyle = 'rgba(60,60,90,0.4)'; c.beginPath(); c.ellipse(46, 46, 40, 9, -0.12, 0, TAU); c.fill(); shape(c, [[2, 40], [-4, 22], [14, 34]], '#c8301e'); fill(c, '#3a3a4a', 40, 55, 18, 7);
      [[16, 82, 14], [40, 88, 18], [70, 82, 16], [86, 90, 14]].forEach(function (q) { disc(c, q[0], q[1], q[2], '#ffe8e0'); }); line(c, [[54, 62], [56, 74]], INK, 2); disc(c, 56, 78, 3, INK);
    });
    poster('g', ['#1a1a4a', '#4a3a7a'], ['THE MANOR AT', 'MIDNIGHT'], 'SUNDAYS. BRING A CANDLE', function (c) {
      disc(c, 70, 20, 11, '#fff2c0'); shape(c, [[8, 94], [8, 56], [22, 40], [36, 56], [36, 46], [50, 28], [64, 46], [64, 60], [84, 60], [84, 94]], '#0e0a1e');
      [[18, 62], [44, 54], [56, 54], [44, 74], [72, 72]].forEach(function (w) { fill(c, '#ffc83a', w[0], w[1], 6, 9); }); line(c, [[20, 0], [12, 16], [20, 16], [8, 36]], '#e8f0ff', 3);
    });
    poster('h', ['#ff9ac8', '#ffe0f0'], ['THE QUIVER', 'HALF HOUR'], 'EVERY NIGHT, LIKE IT OR NOT', function (c) {
      shape(c, [[14, 86], [20, 56], [30, 56], [34, 30], [58, 30], [62, 56], [72, 56], [78, 86]], '#5ad83a'); fill(c, 'rgba(255,255,255,0.6)', 37, 36, 5, 16); fill(c, 'rgba(255,255,255,0.5)', 24, 62, 5, 20); disc(c, 46, 22, 8, '#e02c4c'); fill(c, '#ffffff', 8, 86, 76, 5);
    }, '#c81e6a');

    // ---- big pictures over several cells: drawn whole, printed a piece to each
    function sheet(name, cols, rows, w, h, art) {
      for (var i = 0; i < cols; i++) for (var j = 0; j < rows; j++) (function (i, j) {
        paint(name + (rows > 1 ? '_' + i + '_' + j : '_' + i), function (ctx) {
          ctx.save(); ctx.scale(cols * 128 / w, rows * 128 / h); ctx.translate(-i * w / cols, -j * h / rows); art(ctx); ctx.restore();
        });
      })(i, j);
    }
    // the Spirit of the Ether, over the lobby's stair
    sheet('mural', 6, 2, 696, 264, function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 0, 264); g.addColorStop(0, '#0c2a4a'); g.addColorStop(0.6, '#125a66'); g.addColorStop(1, '#1f8a80'); ctx.fillStyle = g; ctx.fillRect(0, 0, 696, 264);
      var r = noise(222), cx = 348, k;
      for (k = 0; k < 40; k++) { var a0 = Math.PI + (k + 0.5) * Math.PI / 40; if (k % 2) shape(ctx, [[cx, 150], [cx + Math.cos(a0) * 560, 150 + Math.sin(a0) * 560], [cx + Math.cos(a0 + 0.079) * 560, 150 + Math.sin(a0 + 0.079) * 560]], 'rgba(242,188,60,0.17)'); }
      for (k = 0; k < 9; k++) { ctx.strokeStyle = 'rgba(255,214,110,' + (0.95 - k * 0.09) + ')'; ctx.lineWidth = 7 - k * 0.5; ctx.beginPath(); ctx.arc(cx, 128, 74 + k * 32, Math.PI * 1.04, Math.PI * 1.96); ctx.stroke(); }
      for (k = 0; k < 60; k++) disc(ctx, r() * 696, r() * 110, 1 + r() * 1.6, '#fff2c8');
      // the city to the left, the sea and the trains to the right
      for (k = 0; k < 15; k++) {
        var w = 15 + r() * 9, h = 46 + r() * 96, x = 4 + k * 17.5;
        fill(ctx, ['#f6e8c8', '#e8c88a', '#c89a5a'][k % 3], x, 244 - h, w, h); fill(ctx, ['#f6e8c8', '#e8c88a', '#c89a5a'][k % 3], x + w * 0.25, 244 - h - 12, w * 0.5, 14);
        if (k % 4 === 1) fill(ctx, GOLD, x + w / 2 - 1.4, 244 - h - 34, 2.8, 24);
        for (var q = 0; q < 7; q++) if (244 - h + 8 + q * 13 < 236) fill(ctx, '#0c2a4a', x + 3, 244 - h + 8 + q * 13, w - 6, 5);
      }
      shape(ctx, [[436, 244], [520, 150], [560, 194], [610, 128], [696, 226], [696, 264], [436, 264]], '#0e4450'); shape(ctx, [[520, 150], [500, 172], [516, 170], [528, 180], [540, 172]], '#f6e8c8'); shape(ctx, [[610, 128], [586, 158], [604, 154], [618, 166], [634, 154]], '#f6e8c8');
      shape(ctx, [[470, 226], [600, 226], [584, 250], [486, 250]], '#e0402e'); fill(ctx, '#fbf4e2', 498, 208, 70, 18); [508, 530, 552].forEach(function (x) { fill(ctx, '#f2603e', x, 188, 11, 21); fill(ctx, INK, x, 188, 11, 5); });
      ctx.fillStyle = '#d6dde6'; ctx.beginPath(); ctx.ellipse(150, 52, 74, 19, -0.06, 0, TAU); ctx.fill(); ctx.fillStyle = 'rgba(12,42,74,0.35)'; ctx.beginPath(); ctx.ellipse(150, 60, 70, 11, -0.06, 0, TAU); ctx.fill(); shape(ctx, [[80, 56], [66, 34], [94, 48]], '#e0402e');
      for (k = 0; k < 9; k++) { ctx.strokeStyle = k % 2 ? '#5cd0b8' : '#f6e8c8'; ctx.lineWidth = 4; ctx.beginPath(); for (var x2 = 0; x2 <= 696; x2 += 12) ctx.lineTo(x2, 250 + k * 3 + Math.sin(x2 * 0.05 + k) * 3); ctx.stroke(); }
      // the figure: wings of lightning, a globe held up, a microphone for a sceptre
      [-1, 1].forEach(function (s) {
        for (var b = 0; b < 5; b++) {
          var y = 92 + b * 17, l = 150 - b * 21;
          shape(ctx, [[cx + s * 20, y], [cx + s * (l * 0.5), y - 30 + b * 4], [cx + s * (l * 0.45), y - 12 + b * 4], [cx + s * l, y - 44 + b * 7], [cx + s * (l * 0.62), y + 2 + b * 2], [cx + s * (l * 0.66), y - 10 + b * 3], [cx + s * 24, y + 14]], b % 2 ? '#fbf4e2' : GOLD);
        }
      });
      shape(ctx, [[cx - 34, 264], [cx - 26, 130], [cx, 108], [cx + 26, 130], [cx + 34, 264]], '#e0402e'); shape(ctx, [[cx - 14, 264], [cx - 9, 128], [cx + 9, 128], [cx + 14, 264]], '#f2bc3c');
      for (k = 0; k < 5; k++) line(ctx, [[cx - 26 - k, 158 + k * 22], [cx, 146 + k * 22], [cx + 26 + k, 158 + k * 22]], '#fbf4e2', 3);
      ctx.fillStyle = '#f6dcb0'; ctx.beginPath(); ctx.ellipse(cx, 84, 17, 23, 0, 0, TAU); ctx.fill(); shape(ctx, [[cx - 22, 80], [cx - 17, 54], [cx, 44], [cx + 17, 54], [cx + 22, 80], [cx + 12, 66], [cx - 12, 66]], GOLD);
      line(ctx, [[cx - 24, 128], [cx - 62, 92], [cx - 52, 40]], '#f6dcb0', 13); line(ctx, [[cx + 24, 128], [cx + 62, 92], [cx + 52, 40]], '#f6dcb0', 13);
      disc(ctx, cx - 50, 22, 21, '#1fa08e'); ring(ctx, cx - 50, 22, 21, GOLD, 4); ctx.strokeStyle = '#f6e8c8'; ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(cx - 50, 22, 9, 20, 0, 0, TAU); ctx.stroke(); line(ctx, [[cx - 70, 22], [cx - 30, 22]], '#f6e8c8', 2);
      fill(ctx, CHROME, cx + 40, 4, 24, 34); fill(ctx, GOLD, cx + 37, 18, 30, 7);
    });
    // the haunted house on the cloth in Studio A
    sheet('set', 2, 1, 170, 128, function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, '#1a1048'); g.addColorStop(0.7, '#5a3a8a'); g.addColorStop(1, '#2a1a4a'); ctx.fillStyle = g; ctx.fillRect(0, 0, 170, 128);
      disc(ctx, 118, 28, 19, '#fff0c0'); disc(ctx, 111, 24, 4, 'rgba(200,170,110,0.5)'); disc(ctx, 124, 35, 5, 'rgba(200,170,110,0.5)');
      ctx.fillStyle = '#1a2a2a'; ctx.beginPath(); ctx.moveTo(0, 128); ctx.quadraticCurveTo(80, 66, 170, 118); ctx.lineTo(170, 128); ctx.closePath(); ctx.fill();
      shape(ctx, [[46, 98], [46, 62], [40, 62], [54, 46], [66, 60], [66, 50], [62, 50], [78, 24], [94, 50], [90, 50], [90, 66], [104, 54], [118, 68], [114, 68], [114, 100]], '#0c0820');
      [[52, 70], [74, 46], [74, 68], [82, 68], [100, 74], [58, 86], [104, 88]].forEach(function (w, i) { fill(ctx, i === 1 ? '#ff5a3a' : '#ffc83a', w[0], w[1], 5, 8); });
      line(ctx, [[24, 0], [16, 22], [25, 22], [12, 52], [22, 52], [14, 74]], '#e8f0ff', 3);
      [[136, 118, 1], [20, 120, -1]].forEach(function (t) { line(ctx, [[t[0], t[1]], [t[0] + 3 * t[2], 88], [t[0] - 8 * t[2], 70]], '#080414', 5); line(ctx, [[t[0] + 3 * t[2], 88], [t[0] + 16 * t[2], 74]], '#080414', 3); line(ctx, [[t[0] + 1, 98], [t[0] - 12 * t[2], 86]], '#080414', 3); });
      [[140, 20], [92, 12], [150, 46]].forEach(function (b) { shape(ctx, [[b[0], b[1]], [b[0] - 9, b[1] - 5], [b[0] - 13, b[1] + 2], [b[0] - 5, b[1] + 1], [b[0], b[1] + 6], [b[0] + 5, b[1] + 1], [b[0] + 13, b[1] + 2], [b[0] + 9, b[1] - 5]], '#080414'); });
    });
    // the world on the newsroom's wall, with New York in the middle of it
    sheet('world', 2, 1, 256, 121, function (ctx) {
      fill(ctx, '#17506e', 0, 0, 256, 121);
      for (var g = 0; g < 256; g += 16) fill(ctx, 'rgba(180,230,240,0.16)', g, 0, 1, 121); for (var q = 0; q < 121; q += 15) fill(ctx, 'rgba(180,230,240,0.16)', 0, q, 256, 1);
      var land = '#e8c88a';
      shape(ctx, [[18, 22], [52, 14], [84, 18], [92, 34], [76, 44], [72, 58], [60, 62], [66, 72], [58, 70], [44, 52], [28, 40]], land); shape(ctx, [[66, 74], [86, 76], [94, 90], [80, 112], [74, 114], [70, 92]], land);
      shape(ctx, [[96, 10], [116, 8], [112, 22], [100, 26]], '#f6f0e0'); shape(ctx, [[128, 26], [150, 18], [186, 14], [232, 20], [244, 32], [222, 46], [214, 60], [196, 64], [190, 78], [180, 62], [162, 60], [152, 48], [134, 48], [126, 38]], land);
      shape(ctx, [[130, 54], [156, 56], [166, 70], [158, 92], [148, 104], [142, 84], [128, 72]], land); shape(ctx, [[210, 84], [232, 82], [238, 98], [220, 102], [208, 94]], land); [[238, 44], [242, 50], [206, 72], [214, 76], [130, 32]].forEach(function (i) { disc(ctx, i[0], i[1], 3, land); });
      [[132, 34], [160, 58], [238, 46], [22, 66], [148, 100], [84, 96], [226, 92], [186, 40]].forEach(function (t) { ctx.strokeStyle = '#ff6a4a'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(78, 42); ctx.quadraticCurveTo((78 + t[0]) / 2, Math.min(42, t[1]) - 22, t[0], t[1]); ctx.stroke(); disc(ctx, t[0], t[1], 2.4, '#ffe05a'); });
      disc(ctx, 78, 42, 5, '#e02c2c'); disc(ctx, 78, 42, 2, '#ffffff');
    });

    // ---- what the moving things wear
    paint('globe', function (ctx) {
      fill(ctx, '#12707a');
      for (var g = 0; g < 8; g++) fill(ctx, 'rgba(190,240,235,0.25)', g * 16, 0, 1.4, 128);
      for (var q = 1; q < 6; q++) fill(ctx, 'rgba(190,240,235,0.25)', 0, q * 21, 128, 1.4);
      var c = '#f2bc3c';
      shape(ctx, [[8, 30], [26, 20], [44, 26], [48, 40], [38, 52], [34, 62], [26, 56], [14, 42]], c); shape(ctx, [[34, 66], [46, 68], [50, 82], [42, 104], [38, 104], [36, 84]], c);
      shape(ctx, [[66, 34], [80, 24], [104, 20], [124, 28], [120, 46], [108, 60], [98, 52], [90, 66], [82, 50], [68, 46]], c); shape(ctx, [[64, 54], [78, 56], [86, 70], [78, 94], [72, 90], [62, 68]], c); shape(ctx, [[106, 84], [120, 82], [122, 98], [108, 98]], c);
    });
    paint('disc', function (ctx) {
      fill(ctx, '#0e0e14'); for (var r = 60; r > 26; r -= 4) ring(ctx, 64, 64, r, r % 8 ? 'rgba(255,255,255,0.14)' : 'rgba(255,255,255,0.05)', 1.4);
      shape(ctx, [[64, 64], [128, 40], [128, 60]], 'rgba(255,255,255,0.12)'); shape(ctx, [[64, 64], [0, 88], [0, 70]], 'rgba(255,255,255,0.12)');
      disc(ctx, 64, 64, 22, RED); text(ctx, 'WMMH', 64, 57, 11, '#fff2d0'); disc(ctx, 64, 66, 3, INK); text(ctx, 'SCREAMS', 64, 77, 7, '#fff2d0');
    });
    paint('chum', function (ctx) {
      // a wooden face: this one is allowed a face, and makes the most of it
      fill(ctx, '#d8a068'); disc(ctx, 38, 52, 13, '#ffffff'); disc(ctx, 90, 52, 13, '#ffffff'); disc(ctx, 40, 54, 6.5, INK); disc(ctx, 88, 54, 6.5, INK);
      disc(ctx, 24, 82, 11, 'rgba(226,60,60,0.55)'); disc(ctx, 104, 82, 11, 'rgba(226,60,60,0.55)'); line(ctx, [[24, 32], [50, 36]], '#5a2a10', 6); line(ctx, [[104, 32], [78, 36]], '#5a2a10', 6);
      shape(ctx, [[58, 62], [70, 62], [66, 78], [62, 78]], '#b87a44'); line(ctx, [[40, 128], [40, 98]], '#5a2a10', 3); line(ctx, [[88, 128], [88, 98]], '#5a2a10', 3); line(ctx, [[36, 98], [92, 98]], '#8a1a1a', 7);
    });
    paint('page', function (ctx) { paper(ctx, '#fbf8ee'); for (var k = 0; k < 9; k++) fill(ctx, 'rgba(40,40,60,0.75)', 12, 16 + k * 11.5, k % 3 === 2 ? 60 : 100, 4); });
    sheet('zip', 10, 1, 1340, 48, function (ctx) {
      fill(ctx, '#0a0c16', 0, 0, 1340, 48);
      ctx.font = 'bold 35px "Courier New", monospace'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#ffb02a';
      ctx.fillText('WMMH * THE KILLER IS IN THE BUILDING * QUIVER, SIX SHAKY FLAVORS', 6, 25, 1300); ctx.fillText('*', 1312, 25);
      for (var x = 0; x < 1340; x += 5) fill(ctx, 'rgba(10,12,22,0.55)', x, 0, 1.4, 48); for (var y = 0; y < 48; y += 5) fill(ctx, 'rgba(10,12,22,0.55)', 0, y, 1340, 1.4);
    });
    sheet('zep', 2, 1, 320, 80, function (ctx) {
      fill(ctx, '#160a2a', 0, 0, 320, 80); text(ctx, 'EAT MORE JELLY', 160, 27, 34, '#ff6ab8', { fit: 296 }); text(ctx, 'QUIVER KNOWS WHAT YOU DID', 160, 60, 19, '#ffe05a', { fit: 296 });
      ctx.strokeStyle = '#ffe05a'; ctx.lineWidth = 4; ctx.strokeRect(3, 3, 314, 74);
    });
  })();

  // ================================================================ rigs
  var Rigs = global.Rigs, W = global.WdRig;
  var strike = function () { return -1; };
  if (Rigs && W) (function () {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, point = Rigs.point;
    var N = { m: 'neon' }, ME = { m: 'metal' };
    function glow(a) { return { m: 'neon', a: a }; }
    function twist(ctx) { return ctx.twist ? ctx.twist() : null; }
    function live(ctx) { var t = twist(ctx); return !!(t && t.on && t.kind === 'onair'); }
    function soon(ctx) { var t = twist(ctx); return !!(t && t.warn && !t.on); }
    function rules(ctx) { return (ctx.tw && ctx.tw()) || {}; }
    function ease(v, to, rate, dt) { return v + (to - v) * (1 - Math.exp(-rate * dt)); }
    function smooth(k) { k = k < 0 ? 0 : (k > 1 ? 1 : k); return k * k * (3 - 2 * k); }
    /* A kind: ``cull`` is how far off it stops being drawn (the walls hide
       it long before that); ``k`` eases from 0 to 1 as the show goes live;
       ``hit`` how long ago its toy was played with. */
    function reg(name, cull, factory) {
      Rigs.register('onair_' + name, function (spec, ctx) {
        var rig = factory(spec, ctx), st = { k: 0, hit: 99, by: 0 };
        var draw = rig.draw, update = rig.update;
        return {
          radius: rig.radius || 30, blocks: !!rig.blocks, at: rig.at || spec.p,
          update: function (dt, t) {
            st.k = ease(st.k, live(ctx) ? 1 : 0, 3, dt); st.hit += dt;
            if (update) update(dt, t, st);
          },
          draw: function (pen, t) { if (pen.away(rig.at || spec.p) < cull) draw(pen, t, st); },
          event: function (kind, msg) {
            if (kind === 'tw' && msg.what === 'toy' && rig.toy && msg.toy === rig.toy) st.hit = 0;
            if (rig.event) rig.event(kind, msg, st);
          }
        };
      });
    }
    function person(pen, p, yaw, o) { return W.person(pen, frame(p, yaw, 1), o); }
    function merge() { return W.mix.apply(null, arguments); }
    function role(n) { return W.ROLES[n] || {}; }

    // ---------------------------------------------------- the lamps and the sets
    reg('lamp', 150, function (s, ctx) {
      return { draw: function (pen, t, st) {
        var f = frame(s.p, s.yaw, 1), on = live(ctx), wait = soon(ctx) && Math.sin(t * 9) > -0.1;
        pen.part(f, 'box', [0, 0, 0], [s.w, s.h, 0.1], on ? '#ff2a1a' : (wait ? '#ffb02a' : '#3a1418'),
                 { dec: on ? 'onair_on' : (wait ? 'onair_standby' : 'onair_off'), m: on || wait ? 'neon' : '' });
        if (on || wait) pen.part(f, 'box', [0, 0, 0.3], [s.w * 2.6, s.h * 3.6, 0.01], '#ffffff', { dec: on ? 'onair_pool_r' : 'onair_pool_a', a: -1, m: 'neon' });
      } };
    });
    reg('radio', 90, function (s, ctx) {
      var dead = 0, loud = 0;
      return {
        update: function (dt) { var r = rules(ctx), bit = 1 << s.i; dead = (r.d || 0) & bit; loud = ease(loud, (r.u || 0) & bit ? 1 : 0, 5, dt); },
        draw: function (pen, t, st) {
          var f = frame(s.p, s.yaw, 1), w = s.w, lit = dead ? 0 : 0.55 + 0.45 * st.k;
          if (s.horn) pen.part(f, 'bell', [0, 0, 0.8], [2.6, 1.6, 2.6], '#b8842a', { m: 'metal', rx: Math.PI / 2 });
          else {
            // the dial: a half moon of amber, a needle hunting along it
            pen.part(f, 'box', [0, 0, 0], [w, w * 0.42, 0.08], dead ? '#2a1a10' : '#ff9a2a', dead ? null : N);
            pen.part(f, 'box', [0, -w * 0.02, 0.05], [w * 0.9, w * 0.3, 0.03], dead ? '#3a2818' : '#ffe2a0', dead ? null : N);
            for (var k = 0; k < 7; k++) pen.part(f, 'box', [(k - 3) * w * 0.13, w * 0.05, 0.08], [0.05, w * 0.1, 0.02], '#5a2a08');
            var at = dead ? -0.38 : Math.sin(t * 0.21 + s.i) * 0.3 + Math.sin(t * 7) * 0.012 * st.k;
            pen.part(f, 'box', [at * w, 0, 0.09], [0.07, w * 0.32, 0.03], '#e02c1c', dead ? null : N);
            [-1, 1].forEach(function (d) { pen.part(f, 'cyl', [d * w * 0.38, -w * 0.36, 0.08], [w * 0.17, 0.2, w * 0.17], '#3a2010', { rx: Math.PI / 2 }); });
          }
          if (!dead) pen.part(f, 'box', [0, 0, 0.25], [w * 2.8 * lit, w * 2.2 * lit, 0.01], '#fff', { dec: 'onair_pool_a', a: -1, m: 'neon' });
          if (dead) W.puff(pen, point(f, [0, 0.4, 0]), t, { n: 3, rise: 2.6, spread: 0.4, size: 0.4, a: 0.3, colour: '#8a8a92' });
          else if (st.k > 0.05) {
            // the story coming out of it, round as far as it carries
            for (var q = 0; q < 3; q++) {
              var u = (t * 0.55 + q / 3) % 1, r = (3 + u * (loud > 0.5 ? 26 : 16)) * 2.5;
              pen.part(frame([s.p[0], s.p[1] - 2.0, s.p[2]], 0, 1), 'torus', [0, 0, 0], [r, 0.5, r], loud > 0.5 ? '#ffd23a' : '#ffa04a', glow(0.24 * st.k * (1 - u)));
            }
          }
        }
      };
    });
    reg('beam', 120, function (s) {
      return { at: [s.p[0], s.p[1] - s.h / 2, s.p[2]], draw: function (pen, t, st) {
        var f = frame(s.p, 0, 1), a = Math.sin(t * 0.4 + s.p[0]) * 0.03;
        pen.part(child(f, [0, 0, 0], a, 0, a), 'cone', [0, -s.h / 2, 0], [s.w, s.h, s.w], '#ffe8b0', glow(0.045 + 0.05 * st.k));
      } };
    });

    // ---------------------------------------------------- the lobby
    reg('globe', 160, function (s) {
      return { radius: 12, draw: function (pen, t, st) {
        var R = s.r, f = frame([s.p[0], s.p[1] + Math.sin(t * 0.5) * 0.3, s.p[2]], 0, 1);
        pen.part(f, 'cyl', [0, R + 3.4, 0], [0.24, 7.0, 0.24], '#d8a040', ME);
        pen.part(child(f, [0, 0, 0], 0.3, t * 0.25, 0), 'sph', [0, 0, 0], [R * 1.5, R * 1.5, R * 1.5], '#12707a', { dec: 'onair_globe', dw: true });
        var red = st.k > 0.5;
        [[0.3, 0.0, 1.0], [-0.42, 0.7, 1.16], [0.9, 1.9, 1.3]].forEach(function (q, i) {
          var g = child(f, [0, 0, 0], q[0], t * (0.3 - i * 0.22) + q[1], 0);
          pen.part(g, 'torus', [0, 0, 0], [R * 2.5 * q[2], 0.5, R * 2.5 * q[2]], red ? '#ff3a1a' : ['#ff9c34', '#ffd27a', '#5cffd8'][i], N);
        });
        for (var k = 0; k < 4; k++) {                          // the station's name goes round the world
          var a = -t * 0.5 + (k - 1.5) * 0.34, c = child(f, [Math.sin(a) * R * 1.24, 0, Math.cos(a) * R * 1.24], 0, a, 0);
          pen.part(c, 'box', [0, 0, 0], [1.7, 2.0, 0.24], '#14161e', { dec: 't~' + 'WMMH'.charAt(k) + '~#14161e~#ffd23a~0.85', m: 'neon' });
          var b = child(f, [Math.sin(a + Math.PI) * R * 1.24, 0, Math.cos(a + Math.PI) * R * 1.24], 0, a + Math.PI, 0);
          pen.part(b, 'box', [0, 0, 0], [1.7, 2.0, 0.24], '#14161e', { dec: 't~' + 'WMMH'.charAt(k) + '~#14161e~#ffd23a~0.85', m: 'neon' });
        }
        for (var j = 0; j < 5; j++) {
          var z = j * TAU / 5 + t * 0.4, up = Math.sin(t * 2 + j * 2) > 0.2 ? 1 : 0.35;
          pen.part(child(f, [Math.sin(z) * R * 0.95, -R * 0.6, Math.cos(z) * R * 0.95], 0, z, 0.3), 'bolt', [0, 0, 0], [0.9, 2.2, 0.2], '#fff0a0', glow(up));
        }
      } };
    });
    reg('dial', 60, function (s, ctx) {
      var up = 99;
      return {
        event: function (kind, msg) { if (kind === 'tw' && msg.what === 'up' && s.i === 2) up = 0; },
        update: function (dt) { up += dt; },
        draw: function (pen, t) {
          var k = s.i === 2 ? (up < 2.4 ? smooth(up / 2.2) : 1) : 0.5 + 0.5 * Math.sin(t * (0.23 + s.i * 0.07) + s.i * 2);
          var a = Math.PI * (1 - k), f = child(frame(s.p, s.yaw, 1), [0, 0.5, 0.04], 0, 0, 0), x = Math.cos(a) * 1.35, y = Math.sin(a) * 0.8;
          pen.part(child(f, [0, 0, 0], 0, 0, Math.atan2(y, x)), 'box', [Math.hypot(x, y) / 2, 0, 0], [Math.hypot(x, y), 0.12, 0.08], '#c81414');
        }
      };
    });
    reg('lift', 70, function (s, ctx) {
      // the third lift's folding gate: it rattles shut, and open again, when somebody comes up
      var up = 99;
      return {
        event: function (kind, msg) { if (kind === 'tw' && msg.what === 'up') { up = 0; if (ctx.sound) ctx.sound('wd_onair_ding', s.p, 1); } },
        update: function (dt) { up += dt; },
        draw: function (pen) {
          var open = up < 1.2 ? 0 : smooth((up - 1.2) / 0.9), f = frame(s.p, s.yaw, 1), w = s.w * (1 - 0.86 * open);
          for (var k = 0; k <= 9; k++) {
            var x = -s.w / 2 + w * k / 9;
            pen.part(f, 'box', [x, s.h / 2, 0], [0.12, s.h, 0.12], '#e8b84a', ME);
            if (k < 9) for (var j = 0; j < 4; j++) {
              var dx = w / 9, a = Math.atan2(s.h / 4, dx);
              pen.part(f, 'box', [x + dx / 2, s.h * (j + 0.5) / 4, 0.04], [Math.hypot(dx, s.h / 4), 0.07, 0.05], '#c8963a', { rz: (k + j) % 2 ? a : -a, m: 'metal' });
            }
          }
          if (up < 4) pen.part(f, 'box', [0, s.h * 0.5, -0.6], [s.w * 1.6, s.h * 1.2, 0.01], '#fff', { dec: 'onair_pool_w', a: -1, m: 'neon' });
        }
      };
    });
    reg('chute', 60, function (s) {
      return { draw: function (pen, t) {
        for (var k = 0; k < 2; k++) {
          var u = (t / (3.4 + k * 1.7) + k * 0.4) % 1, y = s.top - (s.top - s.p[1]) * u * u;
          pen.part(frame([s.p[0], y, s.p[2]], 0.3 + k, 1), 'box', [0, 0, 0], [0.06, 0.5, 0.32], k ? '#ffd8d0' : '#fbf4e2', { rx: u * 9 });
        }
      } };
    });

    // ---------------------------------------------------- studio A
    reg('cast', 80, function (s) {
      var looks = [role('gent'), role('lady'), merge(role('gent'), { hatColour: '#2a3a5a' }), merge(role('lady'), { hatColour: '#1f8a80', band: '#ffe0a0' }), { hat: 'tophat' }];
      function pages(pen, h, o, side) { pen.part(h, 'box', [-side * 0.42, 0.55, 0.16], [1.0, 1.36, 0.05], '#fbf8ee', { dec: 'onair_page', rx: -0.5 }); }
      return { draw: function (pen, t, st) {
        s.who_path.forEach(function (p, i) {
          var turn = (Math.floor(t / 3.2) + i) % 5 === 0, big = st.k > 0.5 && turn;
          var o = merge(global.Mannequin.idle(t, i), { aimR: [-0.3, 1.5, 1.4], hold: pages, tip: 0.3, nod: 0.22 },
                        turn ? global.Mannequin.talk(t * (big ? 1.5 : 1), i, 1) : null, big ? { la: -2.2 + Math.sin(t * 5) * 0.3, lx: 0.4, lean: -0.06 } : null, looks[i], { t: t, seed: i });
          person(pen, p, i === 4 ? 0.0 : (i - 1.5) * -0.16, o);
        });
        // a page let go of, now and then: nobody may rustle one
        var u = (t / 7.5) % 1, k = Math.floor(t / 7.5) % 5, a = s.who_path[k];
        if (u < 0.55) {
          var q = u / 0.55;
          pen.part(frame([a[0] + 1.2 + Math.sin(q * 9) * 0.9, a[1] + 3.6 * (1 - q) + 0.06, a[2] + 1.0 + q], q * 5, 1), 'box', [0, 0, 0], [0.8, 0.03, 1.1], '#fbf8ee', { rx: Math.sin(q * 11) * 0.5, rz: Math.cos(q * 8) * 0.4 });
        }
      } };
    });
    reg('boom', 100, function (s) {
      return { radius: 40, draw: function (pen, t, st) {
        var y = s.high + (s.low - s.high) * smooth(st.k), sw = Math.sin(t * 0.9 + s.p[0]) * 0.05 * (1 - st.k * 0.6);
        var f = child(frame(s.p, 0, 1), [0, 0, 0], sw, 0, sw * 0.7), len = s.p[1] - y;
        pen.part(f, 'cyl', [0, -len / 2, 0], [0.12, len, 0.12], '#2a2e3a');
        pen.part(f, 'rbox', [0, -len - 0.8, 0], [1.1, 1.7, 0.8], '#d6dde6', ME);
        pen.part(f, 'box', [0, -len - 0.8, 0], [1.2, 0.36, 0.9], '#f2bc3c', ME);
        for (var k = -1; k <= 1; k++) pen.part(f, 'box', [k * 0.3, -len - 0.8, 0.41], [0.08, 1.4, 0.04], '#6a7280');
        if (st.k > 0.4) pen.part(f, 'sph', [0, -len + 0.3, 0], [0.4, 0.4, 0.4], '#ff2a1a', N);
      } };
    });
    reg('foley', 80, function (s, ctx) {
      // the sound man: gravel, cobbles, planks, coconuts, and never a word
      var beat = 0;
      return { draw: function (pen, t, st) {
        var c = Math.floor(t / 4) % 4, u = (t / 4) % 1, xs = [-3.8, 0, 3.8, 2.8], from = xs[(c + 3) % 4], to = xs[c];
        var mv = smooth(u * 5), x = from + (to - from) * mv, z = c === 3 ? -3.4 : 0, z0 = c === 0 ? -3.4 : 0, busy = st.k > 0.3 && u > 0.22;
        var p = [s.p[0] + x, s.p[1] + (c < 3 ? 0.3 : 0), s.p[2] + z0 + (z - z0) * mv], o;
        if (c === 3 && u > 0.2) {
          var cl = Math.sin(t * 11);
          o = { aimL: [0.5, 1.1 + Math.max(0, cl) * 0.5, 1.5], aimR: [-0.5, 1.1 + Math.max(0, -cl) * 0.5, 1.5], nod: 0.4, lean: 0.12 };
        } else {
          var ph = t * (busy ? 9 : 2.4);
          o = merge(global.Mannequin.walk(ph, busy ? 0.42 : 0.12), { nod: 0.35, aimL: [0.9, 1.2, 1.2], aimR: [-0.9, 1.2, 1.2] });
        }
        person(pen, p, c === 3 ? Math.PI : 0, merge(o, { kit: [{ k: 'vest', c: '#5a3a24' }], hat: 'visor', hatColour: '#2a6a3a', wear: [W.WEAR.garters('#c8202a')], t: t, seed: 2 }));
        if (busy && c < 3 && pen.near) for (var k = 0; k < 6; k++) {
          var q = (t * 3 + k / 6) % 1;
          pen.part(frame([p[0] + Math.sin(k * 2.4) * (0.6 + q), p[1] + q * (1 - q) * 3, p[2] + Math.cos(k * 2.4) * (0.6 + q)], k, 1), 'box', [0, 0, 0], [0.16, 0.16, 0.16], ['#b8b0a0', '#8a8a96', '#c89a5a'][c]);
        }
        var b = Math.floor(t * 2.8);
        if (busy && b !== beat && ctx.sound) { beat = b; ctx.sound(c === 0 ? 'wd_onair_gravel' : 'wd_onair_step', p, 0.35); }
      } };
    });
    reg('chalk', 70, function (s) {
      var seg = [[0, 5.6, 1.3, 0.16], [-0.62, 4.9, 0.16, 1.4], [0.62, 4.9, 0.16, 1.4], [-1.6, 4.2, 1.9, 0.16], [2.1, 4.6, 2.8, 0.16], [-2.5, 3.4, 0.16, 1.7], [3.4, 4.0, 0.16, 1.2], [-1.1, 2.0, 0.16, 2.6], [1.0, 2.0, 0.16, 3.0],
                 [-1.4, -0.4, 0.16, 2.6], [1.5, -0.6, 0.16, 2.8], [0, 0.2, 0.16, 1.8], [-0.7, -1.7, 1.5, 0.16], [0.8, -2.0, 1.5, 0.16]];
      return { draw: function (pen, t) {
        var f = frame(s.p, s.yaw, 1);
        seg.forEach(function (q) { pen.part(f, 'box', [q[0], 0.09, q[1] - 2], [q[2], 0.03, q[3]], '#ffffff'); });
        pen.part(f, 'cyl', [0.9, 0.08, 3.0], [1.9, 0.02, 1.5], '#7a0e14');
        [[-2.6, 1.0, 0.4], [2.9, -0.6, 1.9], [-1.9, -3.2, 2.8], [3.4, 3.2, 0.9]].forEach(function (q, i) { pen.part(child(f, [q[0], 0.1 + i * 0.01, q[1]], 0, q[2], 0), 'box', [0, 0, 0], [0.9, 0.03, 1.2], '#fbf8ee'); });
        var c = child(f, [-3.6, 0, 2.0], 0, 0.5, 0);               // the marker: exhibit "?"
        pen.part(c, 'box', [0, 0.8, 0.3], [1.3, 1.6, 0.06], '#ffd23a', { rx: -0.32, dec: 't~?~#ffd23a~#14161e~0.8' });
        pen.part(c, 'box', [0, 0.8, -0.3], [1.3, 1.6, 0.06], '#ffd23a', { rx: 0.32 });
        var h = child(f, [3.6, 0.7, -2.6], 0, 0.8, 1.45);           // the chair that went over
        pen.part(h, 'box', [0, 0, 0], [1.6, 0.2, 1.6], '#8a5a2a'); pen.part(h, 'box', [0, 1.2, -0.7], [1.6, 2.2, 0.2], '#8a5a2a');
        [[-0.6, -0.6], [0.6, -0.6], [-0.6, 0.6], [0.6, 0.6]].forEach(function (l) { pen.part(h, 'box', [l[0], -0.8, l[1]], [0.2, 1.5, 0.2], '#6a3c1c'); });
        void t;
      } };
    });
    reg('applause', 120, function (s, ctx) {
      return { toy: 'laugh', draw: function (pen, t, st) {
        var tw = twist(ctx), end = tw && tw.on && tw.until ? tw.until - performance.now() / 1000 : 99;
        var lit = (st.hit < 5 || end < 5) && Math.sin(t * 14) > -0.5, f = frame(s.p, 0, 1);
        [0, Math.PI].forEach(function (r) {
          var g = child(f, r ? [0, 0, -0.9] : [0, 0, 0], 0, r, 0);
          pen.part(g, 'box', [0, 0, 0], [s.w, s.h, 0.08], lit ? '#fff0b8' : '#4a4238', { dec: lit ? 'onair_applause' : 'onair_applause_off', m: lit ? 'neon' : '' });
        });
        for (var k = 0; k < 14; k++) { var x = (k / 13 - 0.5) * s.w, b = lit && (k + Math.floor(t * 8)) % 2; pen.part(f, 'sph', [x, s.h / 2 + 0.24, 0], [0.34, 0.34, 0.34], b ? '#fff0c0' : '#8a6a3a', b ? N : null); }
      } };
    });
    reg('audience', 70, function (s, ctx) {
      var hats = [role('gent'), role('lady'), {}, merge(role('gent'), { hatColour: '#6a6a74' }), merge(role('lady'), { hatColour: '#a02438' }), {}];
      return { toy: 'laugh', draw: function (pen, t, st) {
        var tw = twist(ctx), end = tw && tw.on && tw.until ? tw.until - performance.now() / 1000 : 99, clap = st.hit < 5 || end < 5;
        s.seats_path.forEach(function (p, i) {
          if (pen.away(p) > 60) return;
          var o = merge(global.Mannequin.idle(t, i * 1.7), { aimL: [0.6, 0.55, 1.5], aimR: [-0.6, 0.55, 1.5], lean: 0.02 + st.k * 0.16, nod: 0.02 }, clap ? global.Mannequin.clap(t + i * 0.13, i) : null, hats[i % 6], { sit: 'chair', seat: 1.3, t: t, seed: i });
          if (clap && i % 4 === 0) o = merge(o, { sit: null }, global.Mannequin.cheer(t, i));
          person(pen, [p[0], p[1] - 1.3, p[2] - (clap && i % 4 === 0 ? 0 : 0.15)], Math.PI, o);
        });
      } };
    });
    reg('door', 70, function (s, ctx) {
      var was = 0;
      return { draw: function (pen, t) {
        var c = (t * 0.16) % 1, k = c < 0.35 ? smooth(c / 0.35) : (c < 0.62 ? 1 : (c < 0.66 ? 1 - smooth((c - 0.62) / 0.04) : 0));
        var f = child(frame(s.p, 0, 1), [0, 0, 0], 0, -k * 1.5, 0);
        pen.part(f, 'box', [s.w / 2, s.h / 2, 0], [s.w, s.h, 0.3], s.c);
        [0.27, 0.72].forEach(function (y) { [0.28, 0.72].forEach(function (x) { [-1, 1].forEach(function (z) { pen.part(f, 'box', [s.w * x, s.h * y, z * 0.17], [s.w * 0.32, s.h * 0.3, 0.06], '#7a3a8a'); }); }); });
        pen.part(f, 'sph', [s.w * 0.9, s.h * 0.47, 0.32], [0.4, 0.4, 0.4], '#f2bc3c', ME); pen.part(f, 'sph', [s.w * 0.9, s.h * 0.47, -0.32], [0.4, 0.4, 0.4], '#f2bc3c', ME);
        if (ctx.sound) { if (was < 0.05 && k >= 0.05 && c < 0.3) ctx.sound('wd_creak', s.p, 0.5); if (was > 0.3 && k <= 0.3 && c > 0.6) ctx.sound('wd_onair_slam', s.p, 0.6); }
        was = k;
      } };
    });
    reg('fakefire', 60, function (s) {
      return { draw: function (pen, t) {
        for (var k = 0; k < 5; k++) {                              // crepe paper and a fan under it
          var h = 1.6 + Math.sin(t * 9 + k * 2) * 0.5 + (k % 2) * 0.5;
          pen.part(child(frame(s.p, 0, 1), [(k - 2) * 0.6, 0, 0.1], 0, 0, Math.sin(t * 7 + k) * 0.16), 'box', [0, h / 2, 0], [0.5, h, 0.06], ['#ff5a1a', '#ff9a2a', '#ffd23a'][k % 3], N);
        }
        pen.part(frame(s.p, 0, 1), 'box', [0, 0.5, 1.2], [8, 6, 0.01], '#fff', { dec: 'onair_pool_a', a: -1, m: 'neon' });
      } };
    });
    reg('clockhands', 110, function (s) {
      return { draw: function (pen, t) {
        var f = frame(s.p, s.yaw, 1), m = (t / 60) % 60, h = (s.zone || 0) + m / 60, R = s.r;
        pen.part(child(f, [0, 0, 0.08], 0, 0, -h / 12 * TAU), 'box', [0, R * 0.28, 0], [R * 0.13, R * 0.56, 0.06], '#14161e');
        pen.part(child(f, [0, 0, 0.13], 0, 0, -m / 60 * TAU), 'box', [0, R * 0.38, 0], [R * 0.09, R * 0.78, 0.06], '#14161e');
        var sec = Math.floor(t % 60) + smooth(((t % 60) % 1) * 6);
        pen.part(child(f, [0, 0, 0.18], 0, 0, -sec / 60 * TAU), 'box', [0, R * 0.34, 0], [R * 0.045, R * 0.96, 0.04], '#e02c1c', s.red ? N : null);
        pen.part(f, 'cyl', [0, 0, 0.2], [R * 0.2, 0.08, R * 0.2], '#e02c1c', { rx: Math.PI / 2 });
      } };
    });

    // ---------------------------------------------------- studio B
    reg('band', 85, function (s) {
      return { radius: 40, draw: function (pen, t, st) {
        s.seats_path.forEach(function (p, i) {
          if (pen.away(p) > 75) return;
          var what = s.plays[i], rest = st.k < 0.3 && (Math.floor(t / 6) + i) % 5 === 0, sit = p[1] < 18, tempo = 0.8 + st.k * 0.4;
          var f = frame(p, Math.atan2(28 + (p[0] - s.p[0]) * 0 - 28, 1) + (s.p[0] - p[0]) * 0.03, 1);
          if (rest) { W.person(pen, f, merge(global.Mannequin.idle(t, i), role('musician'), sit ? { sit: 'chair', seat: 1.3 } : null, { t: t, seed: i })); return; }
          var in_ = W.play(what === 'drum' ? 'drum' : what, t * tempo, i, what === 'drum' ? { top: 1.2, at: 1.5 } : { solo: st.k > 0.5 && what === 'trumpet' && Math.floor(t / 4) % 2 });
          var o = merge(in_ ? in_.o : {}, sit ? { sit: 'chair', seat: 1.3 } : null, role('musician'), { t: t, seed: i });
          var fr = W.person(pen, f, o);
          if (fr && in_ && in_.draw) in_.draw(pen, fr);
          if (pen.near && (i * 3 + Math.floor(t * 1.5)) % 7 === 0) {          // notes, going up
            var u = (t * 0.7 + i * 0.37) % 1;
            var n = child(f, [Math.sin(t * 2 + i) * 0.8, 6 + u * 4, 0.6], 0, 0, Math.sin(t * 3 + i) * 0.3);
            pen.part(n, 'sph', [0, 0, 0], [0.44, 0.34, 0.2], '#ffe05a', glow(1 - u)); pen.part(n, 'box', [0.2, 0.5, 0], [0.07, 1.0, 0.07], '#ffe05a', glow(1 - u));
          }
        });
      } };
    });
    reg('trio', 75, function (s) {
      return { draw: function (pen, t, st) {
        for (var k = 0; k < 3; k++) {
          var ph = t * 3.1, p = [s.p[0] + (k - 1) * 2.5, s.p[1], s.p[2] - (k === 1 ? 0.7 : 0)], up = Math.max(0, Math.sin(t * 0.8 + k * 0.3)) * (0.4 + st.k * 0.6);
          var o = merge({ sway: Math.sin(ph) * 0.09, twist: Math.sin(ph) * 0.14, bob: Math.abs(Math.sin(ph)) * 0.08, turn: (1 - k) * 0.24, nod: -0.05 + Math.sin(ph * 2) * 0.05, la: -0.3 - up * 1.5, ra: -0.3 - up * 1.5, lx: 0.3 + up * 0.5, rx: 0.3 + up * 0.5 },
                        role('lady'), { hatColour: ['#e02c5a', '#f2bc3c', '#1fa08e'][k], band: '#ffffff', t: t, seed: k });
          person(pen, p, (1 - k) * 0.22, o);
        }
      } };
    });

    // ---------------------------------------------------- the booth and the archive
    reg('vu', 60, function (s) {
      return { draw: function (pen, t, st) {
        var f = frame(s.p, s.yaw, 1), dir = s.yaw > 0 ? -1 : 1;
        for (var k = 0; k < s.n; k++) for (var d = -1; d <= 1; d += 2) {
          var z = (-s.span / 2 + s.span * (k + 0.5) / s.n + d * 0.55 * s.w * 0.42) * dir, i = k * 2 + (d > 0 ? 1 : 0);
          var v = 0.25 + 0.2 * Math.sin(t * 3 + i) + (0.35 + 0.2 * st.k) * Math.abs(Math.sin(t * (5.1 + i * 0.7)) * Math.sin(t * 1.9 + i * 2)) + st.k * 0.12;
          pen.part(child(f, [z, -0.5, 0.06], 0, 0, 0.75 - Math.min(1, v) * 1.5), 'box', [0, 0.4, 0], [0.05, 0.86, 0.03], v > 0.82 ? '#e01414' : '#14161e');
          if (v > 0.82) pen.part(f, 'sph', [z, 0.62, 0.05], [0.26, 0.26, 0.2], '#ff2a1a', N);
        }
      } };
    });
    reg('discs', 60, function (s) {
      return { draw: function (pen, t) {
        for (var k = 0; k < s.n; k++) {
          var f = frame([s.p[0] + (k - (s.n - 1) / 2) * s.gap, s.p[1], s.p[2]], 0, 1);
          pen.part(f, 'cyl', [0, 0.06, 0], [2.0, 0.12, 2.0], '#8f98a6', ME);
          pen.part(child(f, [0, 0.15, 0], 0, t * 5 + k, 0), 'cyl', [0, 0, 0], [1.9, 0.06, 1.9], '#0e0e14', { dec: 'onair_disc', dw: true });
          var arm = child(f, [0.95, 0.3, -0.7], 0, -0.5 - ((t * 0.02 + k * 0.4) % 1) * 0.5, 0);
          pen.part(arm, 'box', [0, 0, 0.6], [0.12, 0.12, 1.3], '#d6dde6', ME); pen.part(arm, 'box', [0, -0.06, 1.2], [0.24, 0.2, 0.3], '#e02c2c');
        }
      } };
    });
    reg('cat', 55, function (s, ctx) {
      var look = 0;
      return { blocks: true,
        update: function (dt) {
          var best = 1e9, to = 0;
          (ctx.players ? ctx.players() : []).forEach(function (p) { var d = Math.hypot(p.pos[0] - s.p[0], p.pos[2] - s.p[2]); if (d < best && d < 26) { best = d; to = Math.atan2(p.pos[0] - s.p[0], p.pos[2] - s.p[2]) - s.yaw; } });
          look = Rigs.approachAngle(look, Math.max(-1.3, Math.min(1.3, W.wrap(to))), 4, dt);
        },
        draw: function (pen, t) {
          var f = frame(s.p, s.yaw, 1), c = '#22222c';
          pen.part(f, 'box', [0, 0.4, -0.1], [0.9, 0.8, 1.5], c); pen.part(f, 'box', [0, 0.75, 0.55], [0.72, 1.1, 0.6], c); pen.part(f, 'box', [0, 0.72, 0.87], [0.4, 0.6, 0.06], '#fbf4e2');
          var h = child(f, [0, 1.4, 0.7], Math.sin(t * 0.7) * 0.05, look, 0);
          pen.part(h, 'box', [0, 0.14, 0.06], [0.74, 0.62, 0.62], c); pen.part(h, 'box', [0, 0.0, 0.42], [0.34, 0.22, 0.12], '#fbf4e2');
          [-1, 1].forEach(function (d) {
            pen.part(h, 'box', [d * 0.24, 0.54, 0], [0.2, 0.26, 0.12], c);
            var blink = (t * 0.31) % 1 > 0.965 ? 0.2 : 1; pen.part(h, 'box', [d * 0.18, 0.2, 0.38], [0.14, 0.16 * blink, 0.03], '#c8ff3a', N);
            pen.part(f, 'box', [d * 0.24, 0.12, 0.95], [0.24, 0.24, 0.5], c);
          });
          var tl = child(f, [0.4, 0.2, -0.8], 0, 0, 0);
          for (var k = 0; k < 4; k++) { tl = child(tl, [0, 0, k ? -0.42 : 0], 0, Math.sin(t * 1.6 - k * 0.6) * 0.35 + 0.2, 0); pen.part(tl, 'box', [0, 0, -0.2], [0.2, 0.2, 0.46], c); }
        } };
    });
    reg('mobile', 90, function (s) {
      var cols = ['#ff5a4a', '#ffc83a', '#3ad0a8', '#5a9aff', '#c86aff', '#ff8ac0', '#ffe8a0', '#7af03a'];
      return { radius: 24, at: [s.p[0], s.p[1] - s.drop / 2, s.p[2]], draw: function (pen, t) {
        for (var k = 0; k < s.n; k++) {
          var a = k * 2.4 + t * 0.12, r = s.r * (0.3 + 0.7 * hash(k + 3)), y = s.drop * (0.14 + 0.86 * k / s.n), x = s.p[0] + Math.cos(a) * r * 0.62, z = s.p[2] + Math.sin(a) * r * 1.5, w = 1.8 + hash(k) * 1.4;
          pen.part(frame([x, s.p[1] - y / 2, z], 0, 1), 'box', [0, 0, 0], [0.04, y, 0.04], '#d8c890');
          var f = child(frame([x, s.p[1] - y - w / 2, z], t * (0.3 + hash(k + 9) * 0.5) * (k % 2 ? 1 : -1) + k, 1), [0, 0, 0], Math.PI / 2, 0, 0);
          pen.part(f, 'cyl', [0, 0, 0], [w, 0.1, w], cols[k % 8], glow(0.62)); pen.part(f, 'cyl', [0, 0, 0], [w * 0.34, 0.16, w * 0.34], '#fff2d0', N);
        }
      } };
    });

    // ---------------------------------------------------- the library of noises
    reg('smalldoor', 60, function (s, ctx) {
      var was = 0;
      return { toy: 'doors', draw: function (pen, t, st) {
        var c = ((t + s.seed * 5.3) / 13) % 1, k = c < 0.06 ? smooth(c / 0.06) * 0.8 : (c < 0.1 ? 0.8 * (1 - smooth((c - 0.06) / 0.04)) : 0);
        var h = st.hit - s.seed * 0.35; if (h > 0 && h < 1.6) k = Math.max(k, Math.sin(h / 1.6 * Math.PI) * 1.3);
        var f = child(frame(s.p, 0, 1), [0, 0, 0], 0, -k, 0);
        pen.part(f, 'box', [0.0, s.h / 2, s.w / 2], [0.2, s.h, s.w], s.c); pen.part(f, 'box', [0.13, s.h * 0.72, s.w / 2], [0.06, s.h * 0.34, s.w * 0.66], '#fbf4e2', { a: 0.9 }); pen.part(f, 'box', [0.13, s.h * 0.26, s.w / 2], [0.06, s.h * 0.34, s.w * 0.66], '#14161e', { a: 0.25 });
        pen.part(f, 'sph', [0.22, s.h * 0.46, s.w * 0.86], [0.26, 0.3, 0.3], '#f2bc3c', ME);
        if (ctx.sound && was < 0.1 && k >= 0.1) ctx.sound('wd_creak', s.p, 0.3 + (st.hit < 3 ? 0.5 : 0)); was = k;
      } };
    });
    reg('thunder', 80, function (s) {
      return { toy: 'thunder', draw: function (pen, t, st) {
        var amp = 0.03 + (st.hit < 3.5 ? 0.34 * Math.exp(-st.hit * 0.9) : 0), n = 9;
        for (var k = 0; k < n; k++) for (var j = 0; j < 2; j++) {
          var y = -(k + 0.5) * s.h / n, x = Math.sin(t * 17 - k * 0.9 + j) * amp * (k + 1) * 0.35;
          pen.part(frame([s.p[0] + x, s.p[1] + y, s.p[2] + (j - 0.5) * s.w / 2], 0, 1), 'box', [0, 0, 0], [0.08, s.h / n + 0.04, s.w / 2 + 0.02], (k + j) % 2 ? '#aab4c4' : '#c4cedc', { m: 'metal', rz: Math.cos(t * 17 - k * 0.9 + j) * amp * 0.5 });
        }
        if (st.hit < 0.5) pen.part(frame(s.p, Math.PI / 2, 1), 'box', [0, -s.h / 2, 0.6], [16, 16, 0.01], '#fff', { dec: 'onair_pool_b', a: -1, m: 'neon' });
      } };
    });
    reg('wind', 60, function (s) {
      var a = 0;
      return { toy: 'wind', update: function (dt, t, st) { a += dt * (0.7 + st.k * 2 + (st.hit < 4 ? 12 * (1 - st.hit / 4) : 0)); }, draw: function (pen) {
        var f = frame(s.p, s.yaw, 1);
        pen.part(f, 'cyl', [0, 0, 0], [0.4, 3.8, 0.4], '#3a4050', { rz: Math.PI / 2 });
        for (var k = 0; k < 10; k++) { var g = child(f, [0, 0, 0], a + k * TAU / 10, 0, 0); pen.part(g, 'box', [0, 1.35, 0], [2.8, 0.3, 0.5], k % 2 ? '#f2bd74' : '#e2a254'); }
        [-1.35, 1.35].forEach(function (x) { pen.part(child(f, [x, 0, 0], a, 0, 0), 'cyl', [0, 0, 0], [2.7, 0.2, 2.7], '#b8742c', { rz: Math.PI / 2 }); });
        pen.part(f, 'box', [0, 1.0, -1.2], [2.7, 2.6, 0.08], '#fbf4e2', { rx: -0.5 }); pen.part(child(f, [2.1, 0, 0], a, 0, 0), 'box', [0, 0.5, 0], [0.16, 1.1, 0.16], '#e02c2c');
      } };
    });
    reg('march', 60, function (s, ctx) {
      var b0 = 0;
      return { toy: 'march', draw: function (pen, t, st) {
        var on = st.hit < 4.5, f = frame(s.p, s.yaw, 1), left = Math.max(0, Math.sin(t * (on ? 11 : 1.4))), right = Math.max(0, -Math.sin(t * (on ? 11 : 1.4)));
        [-1, 1].forEach(function (d) {                              // two ranks of wooden boots, a rope to each
          var y = 0.5 + (d < 0 ? left : right) * 0.9;
          pen.part(f, 'box', [0, y + 1.3, d * 0.6], [4.6, 0.2, 0.8], '#e2a254');
          for (var k = 0; k < 6; k++) { pen.part(f, 'box', [(k - 2.5) * 0.76, y + 0.65, d * 0.6], [0.3, 1.2, 0.3], '#b8742c'); pen.part(f, 'box', [(k - 2.5) * 0.76, y + 0.1, d * 0.6 + 0.12], [0.36, 0.24, 0.6], '#14161e'); }
          pen.part(f, 'box', [0, (y + 1.4 + 2.6) / 2, d * 0.6], [0.06, Math.max(0.1, 2.6 - y - 1.4), 0.06], '#fbf4e2');
        });
        var b = Math.floor(t * 11 / Math.PI); if (on && b !== b0 && ctx.sound) { b0 = b; ctx.sound('wd_onair_step', s.p, 0.8); }
      } };
    });
    reg('bells', 60, function (s) {
      return { toy: 'bells', draw: function (pen, t, st) {
        for (var k = 0; k < 7; k++) {
          var z = (k / 6 - 0.5) * s.span, w = 0.5 + k * 0.17, h = st.hit - k * 0.16, sw = h > 0 && h < 3 ? Math.sin(h * 11) * 0.6 * Math.exp(-h) : Math.sin(t * 0.9 + k) * 0.03;
          var f = child(frame([s.p[0], s.p[1], s.p[2] + z], 0, 1), [0, 0, 0], 0, 0, sw);
          pen.part(f, 'cyl', [0, -0.5 - k * 0.12, 0], [0.06, 1.0 + k * 0.24, 0.06], '#3a4050'); pen.part(f, 'bell', [0, -1.0 - k * 0.24 - w * 0.5, 0], [w, w, w], k % 2 ? '#f2bc3c' : '#d8a040', ME);
        }
      } };
    });

    // ---------------------------------------------------- paper and air
    reg('capsule', 60, function (s, ctx) {
      var was = 1;
      return { draw: function (pen, t) {
        var c = ((t + s.seed * 2.7) / (5.5 + (s.seed % 4))) % 1, u = c / 0.16;
        if (u > 1) { was = 1; return; }
        if (was >= 1 && ctx.sound) { ctx.sound('wd_onair_whoosh', s.p, 0.25); } was = u;
        var down = s.seed % 3 === 0, k = down ? 1 - u * u : u * u, y = s.p[1] + (s.top - s.p[1]) * k, f = frame([s.p[0], y, s.p[2]], 0, 1);
        pen.part(f, 'cyl', [0, 0, 0], [0.56, 1.1, 0.56], ['#e02c2c', '#f2bc3c', '#1fa08e'][s.seed % 3], ME); pen.part(f, 'cyl', [0, 0, 0], [0.62, 0.2, 0.62], '#fff2d0', N);
      } };
    });
    reg('teletype', 60, function (s, ctx) {
      var b0 = 0;
      return { draw: function (pen, t, st) {
        var f = frame(s.p, s.yaw, 1), c = (t + s.seed * 3.1) % 9, run = c < 5.5 || st.k > 0.5, up = (t * 0.5 + s.seed * 0.3) % 1;
        pen.part(f, 'box', [0, 1.5 + up * 0.35, -0.5], [1.7, 2.0 + up * 0.7, 0.05], '#fbf8ee', { rx: -0.2, dec: 'onair_page' });
        if (run) pen.part(f, 'box', [Math.sin(t * 13) * 0.7, 0.62, -0.36], [0.34, 0.24, 0.24], '#e02c2c');
        for (var k = 0; k < 3; k++) pen.part(f, 'box', [0.1 * (k - 1), -2.7 + k * 0.16, 0.9 + 0.12 * k], [1.7, 0.1, 1.2], k % 2 ? '#f4ecd8' : '#fbf8ee', { ry: k * 0.2 });
        var b = Math.floor(t * 7); if (run && b !== b0 && ctx.sound && hash(b) > 0.35) ctx.sound('wd_onair_tick', s.p, 0.16); b0 = b;
      } };
    });
    reg('papers', 55, function (s) {
      return { draw: function (pen, t) {
        for (var k = 0; k < 9; k++) {
          var x = (hash(k) - 0.5) * s.w, z = (hash(k + 20) - 0.5) * s.d, lift = Math.max(0, Math.sin(t * 0.7 + k * 1.9) - 0.86) * 3;
          pen.part(frame([s.p[0] + x, s.p[1] + 0.03 + k * 0.008 + lift * 0.5, s.p[2] + z], hash(k + 40) * 6, 1), 'box', [0, 0, 0], [0.9, 0.02, 1.2], '#fbf8ee', { rx: lift * 0.5, dec: null });
        }
      } };
    });
    reg('letters_fall', 60, function (s) {
      return { draw: function (pen, t) {
        for (var k = 0; k < 9; k++) {
          var u = (t * 0.42 + k / 9) % 1, y = s.p[1] - (s.p[1] - s.floor) * u, r = u * 2.6;
          pen.part(frame([s.p[0] + Math.sin(k * 2.4 + u * 4) * r, y, s.p[2] + Math.cos(k * 1.9 + u * 3) * r], k + u * 6, 1), 'box', [0, 0, 0], [1.1, 0.05, 0.75], ['#fbf4e2', '#ffd8d0', '#d8e8f8', '#fff0b0'][k % 4], { rx: u * 7 + k, rz: Math.sin(u * 9 + k) });
        }
      } };
    });
    reg('parcels', 70, function (s) {
      var c = ['#c89a5a', '#b87a3a', '#d8b078', '#e02c5a', '#5a9ad8'];
      return { radius: 20, draw: function (pen, t) {
        for (var k = 0; k < 8; k++) {
          var x = ((k * s.span / 8 + t * 1.8) % s.span) - s.span / 2, w = 1.1 + hash(k) * 0.9, h = 0.8 + hash(k + 5) * 0.9, f = frame([s.p[0] + x, s.p[1], s.p[2] + (hash(k + 9) - 0.5) * 0.7], hash(k + 2) * 0.6, 1);
          pen.part(f, 'box', [0, h / 2, 0], [w, h, 1.2], c[k % 5]); pen.part(f, 'box', [0, h / 2, 0], [0.12, h + 0.04, 1.24], '#fbf4e2'); pen.part(f, 'box', [0, h / 2, 0], [w + 0.04, h + 0.04, 0.12], '#fbf4e2');
        }
        for (var j = 0; j < 11; j++) { var q = ((j * s.span / 11 + t * 1.8) % s.span) - s.span / 2; pen.part(frame([s.p[0] + q, s.p[1] - 0.02, s.p[2]], 0, 1), 'box', [0, 0, 0], [0.12, 0.03, 2.2], '#4a5468'); }
      } };
    });

    // ---------------------------------------------------- jelly
    function jelly(pen, f, w, h, c, t, wob, seed) {
      // a mould of it: three storeys of slices, each a little behind the one under it
      for (var k = 0; k < 6; k++) {
        var u = (k + 0.5) / 6, sw = Math.sin(t * 9 - u * 2.2 + seed) * wob * u * u, sz = Math.cos(t * 7.6 - u * 2.0 + seed) * wob * u * u, r = w * (k < 3 ? 1 : 0.74) * (1 - (k % 3) * 0.05);
        pen.part(f, 'cask', [sw, h * u, sz], [r, h / 6 + 0.03, r], c, { a: 0.72, m: 'glass' });
      }
      pen.part(f, 'box', [-w * 0.3 + Math.sin(t * 9 - 1 + seed) * wob * 0.3, h * 0.36, w * 0.36], [w * 0.08, h * 0.4, 0.03], '#ffffff', glow(0.5));
    }
    var FLAVOUR = ['#7af03a', '#f42a6a', '#ff8c1a', '#ffe02a', '#4a6aff', '#a03ae0'];
    reg('jelly', 130, function (s, ctx) {
      // the giant: what is set inside it is nobody's business
      var wob = 0.12;
      return { radius: 20,
        event: function (kind, msg) { if (kind === 'tw' && (msg.what === 'boing' || (msg.what === 'toy' && msg.toy === 'jelly'))) { wob = 0.95; if (ctx.sound) ctx.sound('wd_onair_boing', s.p, 1); } },
        update: function (dt) { wob = ease(wob, 0.12, 1.1, dt); },
        draw: function (pen, t) {
          var y = s.p[1], f = frame(s.p, 0, 1), base = 0, H = s.tiers[0][1] + s.tiers[1][1];
          function sway(h) { var u = h / H; return [Math.sin(t * 6.5 - u * 2) * wob * u * u * 1.6, Math.cos(t * 5.6 - u * 1.8) * wob * u * u * 1.6]; }
          s.tiers.forEach(function (q, i) {
            for (var k = 0; k < 4; k++) {
              var h0 = base + q[1] * (k + 0.5) / 4, sw = sway(h0), w = q[0] * 2 - 0.3 - k * 0.12;
              pen.part(f, 'rbox', [sw[0], h0, sw[1]], [w, q[1] / 4 + 0.02, w], s.c, { a: 0.5, m: 'glass' });
              pen.part(f, 'box', [sw[0], h0, sw[1]], [w * 0.4, q[1] / 4, w * 0.4], '#c8ff6a', glow(0.16));
            }
            for (var e = 0; e < 4; e++) for (var r = -1; r <= 1; r++) {          // the flutes of the mould
              var a = e * Math.PI / 2, sm = sway(base + q[1] * 0.45), g = child(f, [sm[0], base + q[1] * 0.42, sm[1]], 0, a, 0);
              pen.part(g, 'rbox', [r * q[0] * 0.62, 0, q[0] - 0.02], [q[0] * 0.5, q[1] * 0.84, 0.7], '#a0ff5a', { a: 0.42, m: 'glass' });
            }
            base += q[1];
          });
          // a glove, a pocket watch, a key, some cherries
          [[-2.2, 1.8, 1.2, 'glove'], [2.0, 2.4, -1.6, 'watch'], [0.6, 4.2, 1.2, 'key'], [-1.6, 4.0, -1.0, 'cherry'], [2.8, 1.0, 2.4, 'cherry'], [-3.0, 0.9, -2.6, 'cherry'], [1.2, 1.2, 0.2, 'cherry']].forEach(function (o, i) {
            var sw = sway(o[1]), g = child(f, [o[0] + sw[0], o[1], o[2] + sw[1]], Math.sin(t * 2 + i) * 0.1, i, 0.3);
            if (o[3] === 'glove') { pen.part(g, 'rbox', [0, 0, 0], [0.9, 1.1, 0.4], '#c81e3a'); for (var q = 0; q < 4; q++) pen.part(g, 'rbox', [(q - 1.5) * 0.24, 0.8, 0], [0.2, 0.7, 0.26], '#c81e3a'); }
            else if (o[3] === 'watch') { pen.part(g, 'cyl', [0, 0, 0], [1.1, 0.24, 1.1], '#f2bc3c', { rx: Math.PI / 2, m: 'metal' }); pen.part(g, 'cyl', [0, 0, 0.13], [0.9, 0.04, 0.9], '#fffdf0', { rx: Math.PI / 2 }); }
            else if (o[3] === 'key') { pen.part(g, 'box', [0, 0, 0], [0.2, 1.4, 0.2], '#f2bc3c', ME); pen.part(g, 'torus', [0, 0.9, 0], [0.7, 0.16, 0.7], '#f2bc3c', { rx: Math.PI / 2, m: 'metal' }); }
            else pen.part(g, 'sph', [0, 0, 0], [0.7, 0.7, 0.7], '#f42a4a');
          });
          var top = sway(H); pen.part(f, 'sph', [top[0], H + 0.5, top[1]], [1.5, 1.4, 1.5], '#ff2a4a'); pen.part(f, 'cyl', [top[0] + 0.2, H + 1.6, top[1]], [0.1, 1.2, 0.1], '#3a8a2a', { rz: -0.3 });
          void y;
        } };
    });
    reg('jellies', 60, function (s) {
      return { draw: function (pen, t, st) { for (var k = 0; k < s.n; k++) jelly(pen, frame([s.p[0] + ((k + 0.5) / s.n - 0.5) * s.span, s.p[1], s.p[2]], 0, 1), 1.2, 1.2, FLAVOUR[k % 6], t, 0.09 + st.k * 0.05, k); } };
    });
    reg('belt', 75, function (s) {
      return { radius: 16, draw: function (pen, t) {
        for (var k = 0; k < 7; k++) {
          var z = ((k * s.span / 7 + t * 1.3) % s.span) - s.span / 2; if (Math.abs(z) > s.span / 2 - 0.7) continue;
          var f = frame([s.p[0], s.p[1], s.p[2] + z], 0, 1);
          pen.part(f, 'cyl', [0, 0.06, 0], [1.7, 0.12, 1.7], '#fbf4e2'); jelly(pen, child(f, [0, 0.12, 0], 0, 0, 0), 1.3, 1.25, FLAVOUR[(k + Math.floor((k * s.span / 7 + t * 1.3) / s.span)) % 6], t, 0.16, k * 2);
        }
      } };
    });
    reg('bubbles', 70, function (s) {
      return { draw: function (pen, t) { for (var k = 0; k < 6; k++) { var u = (t * (0.16 + hash(k + s.seed) * 0.12) + hash(k * 3 + s.seed)) % 1, w = 0.24 + hash(k + 7) * 0.4; pen.part(frame([s.p[0] + Math.sin(t * 1.4 + k * 2) * s.r * 0.7, s.p[1] + u * s.h, s.p[2] + Math.cos(t * 1.1 + k * 3) * s.r * 0.7], 0, 1), 'sph', [0, 0, 0], [w, w, w], '#ffffff', glow(0.55)); } } };
    });

    // ---------------------------------------------------- upstairs
    reg('dummy', 45, function (s, ctx) {
      // Chum.  He is only wood.  He looks at whoever comes in.
      var look = 0;
      return { update: function (dt) {
          var best = 1e9, to = 0; (ctx.players ? ctx.players() : []).forEach(function (p) { var d = Math.hypot(p.pos[0] - s.p[0], p.pos[2] - s.p[2]); if (d < best && d < 22) { best = d; to = Math.atan2(p.pos[0] - s.p[0], p.pos[2] - s.p[2]); } });
          look = Rigs.approachAngle(look, Math.max(-1.5, Math.min(1.5, to)), 2.2, dt);
        },
        draw: function (pen, t, st) {
          var f = frame(s.p, 0, 1), talk = st.k > 0.4 ? Math.max(0, Math.sin(t * 13)) * 0.22 : (Math.sin(t * 0.8) > 0.985 ? 0.2 : 0);
          pen.part(f, 'box', [0, 0.9, 0], [1.3, 1.5, 0.8], '#c8302e'); pen.part(f, 'box', [0, 1.2, 0.42], [0.3, 0.9, 0.05], '#fbf4e2'); pen.part(f, 'box', [0, 1.5, 0.46], [0.6, 0.24, 0.06], '#f2bc3c');
          [-1, 1].forEach(function (d) { pen.part(f, 'box', [d * 0.4, 0.2, 0.9], [0.42, 0.42, 1.7], '#2a2a3a'); pen.part(f, 'box', [d * 0.4, -0.3, 1.7], [0.42, 1.0, 0.42], '#2a2a3a'); pen.part(f, 'box', [d * 0.4, -0.8, 1.9], [0.46, 0.26, 0.8], '#14161e'); pen.part(child(f, [d * 0.8, 1.5, 0], -0.5, 0, d * 0.2), 'box', [0, -0.6, 0], [0.34, 1.3, 0.34], '#c8302e'); });
          var h = child(f, [0, 1.8, 0], 0.05, look, 0);
          pen.part(h, 'box', [0, 0.62, 0], [1.1, 1.1, 1.0], '#d8a068', { dec: 'onair_chum' }); pen.part(h, 'box', [0, 0.12 - talk, 0.06], [0.46, 0.26, 0.94], '#c88a50'); pen.part(h, 'box', [0, 1.26, -0.06], [1.16, 0.3, 1.0], '#7a3a1a'); pen.part(h, 'cyl', [0, 1.6, 0], [0.8, 0.5, 0.8], '#14161e'); pen.part(h, 'cyl', [0, 1.4, 0], [1.4, 0.08, 1.4], '#14161e');
        } };
    });
    reg('fish', 55, function (s) {
      return { blocks: true, draw: function (pen, t) {
        ['#ff8a2a', '#ffe05a', '#ff5a8a', '#5affc8'].forEach(function (c, k) {
          var a = t * (0.5 + k * 0.13) + k * 1.7, x = Math.sin(a) * s.w * 0.42, y = Math.sin(t * 0.8 + k * 2) * s.h * 0.3, z = Math.cos(a) * 0.3, f = frame([s.p[0] + x, s.p[1] + y, s.p[2] + z], Math.cos(a) > 0 ? Math.PI / 2 : -Math.PI / 2, 0.8);
          pen.part(f, 'box', [0, 0, 0], [0.22, 0.5, 0.8], c); pen.part(f, 'box', [0, 0, 0.44], [0.2, 0.3, 0.2], c); pen.part(child(f, [0, 0, -0.4], 0, Math.sin(t * 8 + k) * 0.5, 0), 'box', [0, 0, -0.2], [0.08, 0.56, 0.4], '#fbf4e2'); pen.part(f, 'box', [0.12, 0.08, 0.3], [0.03, 0.1, 0.1], '#14161e');
        });
      } };
    });
    reg('valve', 100, function (s) {
      return { radius: 16, draw: function (pen, t, st) {
        var f = frame(s.p, 0, 1), p = 0.5 + 0.5 * Math.sin(t * (2.2 + st.k * 6) + s.seed * 2.1), q = 0.5 + 0.5 * Math.sin(t * 13 + s.seed) * Math.sin(t * 3.1);
        pen.part(f, 'cyl', [0, s.h * 0.46, 0], [s.r * 1.1, s.h * 0.8, s.r * 1.1], '#8a4aff', glow(0.18 + 0.24 * p + st.k * 0.12));
        for (var k = 0; k < 5; k++) pen.part(f, 'torus', [0, s.h * (0.18 + k * 0.16), 0], [s.r * 2.4, 0.3, s.r * 2.4], '#d6dde6', ME);
        for (var j = 0; j < 4; j++) { var a = j * TAU / 4; pen.part(f, 'cyl', [Math.cos(a) * s.r * 0.95, s.h * 0.48, Math.sin(a) * s.r * 0.95], [0.12, s.h * 0.86, 0.12], '#d6dde6', ME); }
        pen.part(f, 'box', [0, s.h * 0.46, 0], [0.3, s.h * 0.7, 0.3], '#ffb84a', N); pen.part(f, 'box', [0, s.h * 0.46, 0], [0.7 + q * 0.5, s.h * 0.5, 0.7 + q * 0.5], '#ff8a3a', glow(0.3));
        var u = (t * (0.5 + st.k) + s.seed * 0.33) % 1; pen.part(f, 'torus', [0, s.h * (0.05 + u * 0.9), 0], [s.r * 3.6, 0.5, s.r * 3.6], '#c89aff', glow(0.8 * (1 - u)));
        pen.part(f, 'box', [0, s.h * 0.4, s.r * 1.7], [14, 16, 0.01], '#fff', { dec: 'onair_pool_v', a: -1, m: 'neon' });
      } };
    });
    reg('arc', 80, function (s, ctx) {
      var was = 0;
      return { draw: function (pen, t, st) {
        var f = frame(s.p, -Math.PI / 2, 1), u = (t * (0.55 + st.k * 0.5)) % 1, y = u * s.h, w = 0.4 + u * 1.7;
        [-1, 1].forEach(function (d) { pen.part(child(f, [d * 0.2, 0, 0], 0, 0, -d * 0.18), 'cyl', [0, s.h / 2, 0], [0.12, s.h, 0.12], '#e08a4a', ME); });
        var px = -w / 2, py = y; for (var k = 1; k <= 6; k++) { var x = -w / 2 + w * k / 6, yy = y + (k < 6 ? (hash(Math.floor(t * 26) + k) - 0.5) * 0.9 + Math.sin(k / 6 * Math.PI) * 0.5 : 0); pen.rod(point(f, [px, py, 0]), point(f, [x, yy, 0]), 0.14, '#d8c0ff', N, 'box'); px = x; py = yy; }
        pen.part(f, 'sph', [0, y + 0.2, 0], [w * 1.8, 2, 1.4], '#a070ff', glow(0.2)); if (u < was && ctx.sound) ctx.sound('wd_onair_zap', s.p, 0.22); was = u;
      } };
    });
    reg('fountain', 110, function (s) {
      return { draw: function (pen, t) {
        for (var k = 0; k < 26; k++) { var u = (t * 0.9 + hash(k)) % 1, a = k * 2.4, r = u * 2.9, y = s.p[1] + u * 5.4 - u * u * (5.4 + s.p[1] - s.base); pen.part(frame([s.p[0] + Math.cos(a) * r, y, s.p[2] + Math.sin(a) * r], a, 1), 'box', [0, 0, 0], [0.16, 0.42, 0.16], '#c8f0ff', glow(0.75)); }
        for (var j = 0; j < 3; j++) { var q = (t * 0.6 + j / 3) % 1; pen.part(frame([s.p[0], s.base + 0.08, s.p[2]], 0, 1), 'torus', [0, 0, 0], [(1.8 + q * 1.4) * 2.4, 0.1, (1.8 + q * 1.4) * 2.4], '#ffffff', glow(0.5 * (1 - q))); }
      } };
    });
    reg('signjelly', 400, function (s) {
      return { radius: 30, draw: function (pen, t) {
        var n = 34, per = 2 * (s.w + s.h);
        for (var k = 0; k < n; k++) {
          var d = per * k / n, x, y; if (d < s.w) { x = d - s.w / 2; y = s.h / 2; } else if (d < s.w + s.h) { x = s.w / 2; y = s.h / 2 - (d - s.w); } else if (d < 2 * s.w + s.h) { x = s.w / 2 - (d - s.w - s.h); y = -s.h / 2; } else { x = -s.w / 2; y = -s.h / 2 + (d - 2 * s.w - s.h); }
          var b = (k + Math.floor(t * 7)) % 3 === 0; pen.part(frame(s.p, 0, 1), 'sph', [x * 1.1, y * 1.12, 0], [0.56, 0.56, 0.4], b ? '#fff2c0' : '#c81e6a', N);
        }
      } };
    });

    // ---------------------------------------------------- the roofs
    reg('ventilator', 100, function (s) {
      return { draw: function (pen, t) { var f = frame(s.p, t * (3 + s.seed * 0.7), 1); pen.part(f, 'sph', [0, 0.8, 0], [2.2, 1.8, 2.2], '#c8d2dc', ME); for (var k = 0; k < 8; k++) pen.part(child(f, [0, 0.8, 0], 0, k * TAU / 8, 0), 'box', [0, 0, 1.0], [0.3, 1.3, 0.1], '#5a6478', { ry: 0.6 }); pen.part(f, 'cyl', [0, 0.1, 0], [1.7, 0.3, 1.7], '#8f98a6', ME); } };
    });
    reg('bigfan', 90, function (s) {
      return { draw: function (pen, t) { var f = child(frame(s.p, s.side ? Math.PI / 2 : 0, 1), [0, 0, 0], s.side ? Math.PI / 2 : 0, 0, 0), g = child(f, [0, 0, 0], 0, t * 2.6, 0); pen.part(g, 'cyl', [0, 0, 0], [s.r * 0.36, 0.5, s.r * 0.36], '#e02c2c', ME); for (var k = 0; k < 5; k++) pen.part(child(g, [0, 0, 0], 0, k * TAU / 5, 0), 'box', [0, 0, s.r * 0.55], [s.r * 0.42, 0.1, s.r * 0.86], '#d6dde6', { rz: 0.45, m: 'metal' }); pen.part(f, 'torus', [0, 0, 0], [s.r * 2.5, 0.6, s.r * 2.5], '#5a6478', ME); } };
    });
    reg('pigeons', 80, function (s, ctx) {
      var fly = 0;
      return { blocks: true,
        event: function (kind) { if (kind === 'shot' || kind === 'body') fly = 6; },
        update: function (dt) { fly = Math.max(0, fly - dt); (ctx.players ? ctx.players() : []).forEach(function (p) { if (Math.hypot(p.pos[0] - s.p[0], p.pos[2] - s.p[2]) < 5 && Math.abs(p.pos[1] - s.p[1]) < 9) fly = Math.max(fly, 2.5); }); },
        draw: function (pen, t) {
          for (var k = 0; k < s.n; k++) {
            var up = smooth(fly / 1.5), a = t * 1.3 + k * 1.3, p = [s.p[0] + (k / (s.n - 1) - 0.5) * s.w + Math.cos(a) * up * 9, s.p[1] + up * (5 + k), s.p[2] + Math.sin(a) * up * 9];
            var f = frame(p, up > 0.1 ? -a : (hash(k) - 0.5) * 2, 0.8), c = k % 2 ? '#9aa6bc' : '#c8ccd8', nod = up > 0.1 ? 0 : Math.max(0, Math.sin(t * 2.2 + k * 2)) * 0.5;
            pen.part(f, 'box', [0, 0.5, 0], [0.6, 0.6, 1.1], c); pen.part(f, 'box', [0, 0.45, -0.8], [0.44, 0.16, 0.6], '#6a7488');
            var h = child(f, [0, 0.8, 0.5], nod, 0, 0); pen.part(h, 'box', [0, 0.2, 0.05], [0.4, 0.5, 0.4], k % 2 ? '#3a8a7a' : '#6a5aa0'); pen.part(h, 'box', [0, 0.2, 0.34], [0.12, 0.12, 0.24], '#ff9a3a');
            if (k === 2) { pen.part(h, 'box', [0, 0.5, 0.02], [0.56, 0.08, 0.14], '#14161e'); [-1, 1].forEach(function (d) { pen.part(h, 'box', [d * 0.26, 0.22, 0.02], [0.12, 0.3, 0.3], '#e02c2c'); }); }
            if (up > 0.1) [-1, 1].forEach(function (d) { pen.part(child(f, [d * 0.3, 0.7, 0], 0, 0, d * Math.sin(t * 16 + k) * 0.9), 'box', [d * 0.6, 0, 0], [1.2, 0.08, 0.7], c); });
          }
        } };
    });
    reg('washing', 90, function (s) {
      var c = ['#e02c5a', '#fbf4e2', '#4a6aff', '#f2bc3c', '#1fa08e', '#a03ae0'];
      return { radius: 16, draw: function (pen, t) {
        pen.part(frame([s.p[0] + s.span / 2, s.p[1], s.p[2]], 0, 1), 'box', [0, 0, 0], [s.span, 0.06, 0.06], '#fbf4e2');
        for (var k = 0; k < 6; k++) { var f = child(frame([s.p[0] + s.span * (k + 0.5) / 6, s.p[1], s.p[2]], 0, 1), [0, 0, 0], Math.sin(t * 2.4 + k * 0.8) * 0.35 + 0.2, 0, 0), h = 2.0 + (k % 3) * 0.7; pen.part(f, 'box', [0, -h / 2, 0], [1.4, h, 0.1], c[k]); if (k % 2 === 0) [-1, 1].forEach(function (d) { pen.part(f, 'box', [d * 0.95, -0.5, 0], [0.5, 0.9, 0.1], c[k], { rz: d * 0.3 }); }); }
      } };
    });
    reg('beacons', 1200, function (s) {
      return { radius: 120, draw: function (pen, t) { s.tops.forEach(function (q, k) { var on = (t * 0.6 + k * 0.33) % 1 < 0.5, f = frame([s.p[0] + q[0], q[1], s.p[2]], 0, 1); pen.part(f, 'sph', [0, 0.6, 0], [1.5, 1.7, 1.5], on ? '#ff2a1a' : '#5a1414', on ? N : null); if (on) pen.part(f, 'sph', [0, 0.6, 0], [6, 6, 6], '#ff3a2a', glow(0.16)); }); } };
    });
    reg('searchlight', 700, function (s) {
      return { radius: 200, draw: function (pen, t, st) {
        var yaw = Math.sin(t * 0.17 + s.seed) * 1.5 + s.seed, f = child(frame(s.p, yaw, 1), [0, 0, 0], -0.85 + Math.sin(t * 0.23 + s.seed) * 0.25, 0, 0);
        pen.part(f, 'cyl', [0, 0, 0], [2.4, 2.4, 2.4], '#5a6478', { rx: Math.PI / 2, m: 'metal' }); pen.part(f, 'cyl', [0, 0, 1.24], [2.1, 0.1, 2.1], '#fff8e0', { rx: Math.PI / 2, m: 'neon' });
        pen.part(f, 'cone', [0, 0, 121], [20, 240, 20], st.k > 0.5 ? '#ffb8a0' : '#d8e4ff', { rx: -Math.PI / 2, m: 'neon', a: 0.055 }); pen.part(f, 'cone', [0, 0, 61], [6, 120, 6], '#ffffff', { rx: -Math.PI / 2, m: 'neon', a: 0.06 });
      } };
    });
    // the letters: tubes of neon on black steel; each comes on by itself, one of them badly
    var STROKES = {
      W: [[-0.5, 0.5, -0.27, -0.5], [-0.27, -0.5, 0, 0.16], [0, 0.16, 0.27, -0.5], [0.27, -0.5, 0.5, 0.5]],
      M: [[-0.45, -0.5, -0.45, 0.5], [-0.45, 0.5, 0, -0.1], [0, -0.1, 0.45, 0.5], [0.45, 0.5, 0.45, -0.5]],
      H: [[-0.42, -0.5, -0.42, 0.5], [0.42, -0.5, 0.42, 0.5], [-0.42, 0, 0.42, 0]]
    };
    reg('letters', 900, function (s) {
      return { radius: 40, draw: function (pen, t, st) {
        var n = s.text.length, step = s.w + s.gap, cyc = (t / 26) % 1;
        for (var k = 0; k < n; k++) {
          var x = (k - (n - 1) / 2) * step, f = frame([s.p[0] + x, s.p[1] + s.h / 2, s.p[2]], 0, 1), up = st.k > 0.5 ? 1 : (cyc > 0.02 + k * 0.022 ? 1 : 0);
          var since = cyc * 26 - (0.02 + k * 0.022) * 26; if (st.k < 0.5 && since > 0 && since < 0.7) up = hash(Math.floor(t * 24) + k) > 0.45 ? 1 : 0;
          if (k === 2 && st.k < 0.5 && hash(Math.floor(t * 9)) > 0.93) up = 0;                       // (the second M buzzes)
          (STROKES[s.text.charAt(k)] || []).forEach(function (q) {
            var ax = q[0] * s.w * 0.92, ay = q[1] * s.h * 0.94, bx = q[2] * s.w * 0.92, by = q[3] * s.h * 0.94, len = Math.hypot(bx - ax, by - ay), a = Math.atan2(by - ay, bx - ax), m = [(ax + bx) / 2, (ay + by) / 2];
            pen.part(f, 'box', [m[0], m[1], -0.1], [len + 1.5, 1.9, 0.7], '#181a26', { rz: a }); pen.part(f, 'box', [m[0], m[1], 0.42], [len + 0.9, 1.2, 0.36], up ? '#ff2a1a' : '#4a1a1e', { rz: a, m: up ? 'neon' : '' });
            if (up) { pen.part(f, 'box', [m[0], m[1], 0.62], [len + 0.5, 0.4, 0.1], '#ffc8b0', { rz: a, m: 'neon' }); pen.part(f, 'box', [m[0], m[1], -0.5], [len + 0.6, 0.5, 0.1], '#ff5a3a', { rz: a, m: 'neon' }); }
          });
          if (up) { pen.part(f, 'box', [0, 0, 1.0], [s.w * 1.9, s.h * 1.7, 0.01], '#fff', { dec: 'onair_pool_r', a: -1, m: 'neon' }); pen.part(f, 'box', [0, 0, -1.0], [s.w * 1.7, s.h * 1.5, 0.01], '#fff', { dec: 'onair_pool_r', a: -1, m: 'neon', ry: Math.PI }); }
        }
      } };
    });
    reg('zipper', 500, function (s) {
      return { radius: 40, draw: function (pen, t) {
        var w = 5.6, n = 10, span = n * w, d = (t * 5.5) % span;
        for (var k = 0; k < n; k++) { var x = ((k * w - d) % span + span) % span - s.half - w / 2; if (x > s.half + w / 2) continue; pen.part(frame([s.p[0] + x, s.p[1], s.p[2]], 0, 1), 'box', [0, 0, 0], [w + 0.01, s.h, 0.12], '#0a0c16', { dec: 'onair_zip_' + k, m: 'neon' }); }
      } };
    });

    // ---------------------------------------------------- the Works
    reg('sheave', 90, function (s) {
      return { draw: function (pen, t) {
        var a = Math.sin(t * 0.35 + s.seed * 2.1) * 9, f = child(frame(s.p, 0, 1), [0, 0, 0], 0, 0, a);
        for (var k = 0; k < 16; k++) { var g = child(f, [0, 0, 0], 0, 0, k * TAU / 16); pen.part(g, 'box', [0, s.r - 0.2, 0], [1.24, 0.5, 1.3], k % 2 ? '#e02c2c' : '#c82020', ME); if (k % 4 === 0) pen.part(g, 'box', [0, s.r / 2, 0], [0.4, s.r, 0.5], '#8a1420', ME); }
        pen.part(f, 'cyl', [0, 0, 0], [1.3, 2.8, 1.3], '#f2bc3c', { rx: Math.PI / 2, m: 'metal' });
      } };
    });
    reg('compressor', 80, function (s, ctx) {
      var b0 = 0;
      return { draw: function (pen, t, st) {
        var v = 4 + st.k * 3; for (var k = 0; k < s.n; k++) { var y = 0.7 + Math.sin(t * v + k * 2.1) * 0.6, f = frame([s.p[0] + (k - 1) * s.gap, s.p[1], s.p[2]], 0, 1); pen.part(f, 'cyl', [0, y, 0], [0.5, 1.8, 0.5], '#d6dde6', ME); pen.part(f, 'box', [0, y + 1.0, 0], [1.2, 0.5, 1.2], '#e02c2c', ME); if (Math.sin(t * v + k * 2.1) > 0.92) W.puff(pen, [f.p[0] + 0.8, f.p[1] + 0.6, f.p[2]], t, { n: 2, rise: 2, size: 0.6, a: 0.4, colour: '#ffffff' }); }
        var g = child(frame([s.p[0] + s.gap * 1.9, s.p[1] - 1.6, s.p[2]], 0, 1), [0, 0, 0], t * v, 0, 0); pen.part(g, 'torus', [0, 0, 0], [6.6, 1.6, 6.6], '#3a4050', { rz: Math.PI / 2, m: 'metal' }); for (var j = 0; j < 3; j++) pen.part(child(g, [0, 0, 0], j * TAU / 6, 0, 0), 'box', [0, 0, 0], [0.3, 5.0, 0.4], '#f2bc3c', ME);
        var b = Math.floor(t * v / TAU); if (b !== b0 && ctx.sound) { b0 = b; ctx.sound('wd_onair_chuff', s.p, 0.3); }
      } };
    });
    reg('echo', 90, function (s, ctx) {
      // whatever is done in there is done four times
      var rings = [];
      return { event: function (kind, msg) { if (kind === 'tw' && msg.what === 'toy') rings.push(0); }, update: function (dt, t, st) { rings = rings.map(function (r) { return r + dt; }).filter(function (r) { return r < 3; }); if (hash(Math.floor(t * 0.8)) > 0.55 && (!rings.length || rings[rings.length - 1] > 1.2)) rings.push(0); void ctx; void st; },
        draw: function (pen) { rings.forEach(function (r) { for (var k = 0; k < 4; k++) { var u = r - k * 0.28; if (u < 0 || u > 2.2) continue; pen.part(frame([s.p[0], s.p[1], s.p[2] + u * 11], 0, 1), 'torus', [0, 0, 0], [(3 + u * 3.6) * 2.5, 0.6, (3 + u * 3.6) * 2.5], '#c8ffff', { rx: Math.PI / 2, m: 'neon', a: (0.5 - k * 0.1) * (1 - u / 2.2) }); } }); } };
    });

    // ---------------------------------------------------- the rain, where it lands
    reg('splash', 1e9, function (s) {
      var areas = s.inside || [];
      return { radius: 1e6, draw: function (pen, t) {
        var e = pen.eye || s.p;
        for (var i = 0; i < 46; i++) {
          var u = t * 1.7 + i * 0.618, n = Math.floor(u), x = e[0] + (hash(n * 1.3 + i * 7.1) - 0.5) * 52, z = e[2] + (hash(n * 2.1 + i * 3.7) - 0.5) * 52; u -= n;
          for (var k = 0; k < areas.length; k++) {
            var a = areas[k]; if (x < a[0] || x > a[1] || z < a[2] || z > a[3] || a[4] > e[1] || a[4] < e[1] - 40) continue;
            var w = (0.16 + u * 0.75) * 2.5;
            pen.part(frame([x, a[4] + 0.16, z], 0, 1), 'torus', [0, 0, 0], [w, 0.05, w], '#e8f0ff', glow(0.5 * (1 - u)));
            break;
          }
        }
      } };
    });
    reg('panes', 1e9, function (s) {
      var pts = s.pts || [], size = s.sizes || [];
      return { radius: 1e6, draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          if (pen.away(pts[i]) > 44) continue;
          var q = size[i], f = frame(pts[i], q[2], 1), n = Math.ceil(q[0] * 1.5);
          for (var k = 0; k < n; k++) {
            var h = hash(i * 31 + k), v = 0.1 + h * 0.34, u = (t * v + hash(k * 5 + i)) % 1, x = ((k + 0.5) / n - 0.5) * q[0] + Math.sin(u * 9 + k) * 0.1, l = 0.5 + h * 1.5;
            pen.part(f, 'box', [x, -u * (q[1] - l) - l / 2, 0], [0.07, l, 0.03], '#dce8ff', glow(0.34));
            if (k % 2) pen.part(f, 'box', [x + 0.3, -hash(k * 9 + i) * q[1], 0], [0.1, 0.13, 0.03], '#dce8ff', glow(0.4));
          }
        }
      } };
    });
    // ---------------------------------------------------- the band's number: our tune, all eight bars of it
    reg('tune', 62, function (s, ctx) {
      var BASS = [0, 3, 7, 8, 10, 8, 7, 3, 5, 8, 0, 3, 2, 5, 7, 4, 0, 3, 7, 8, 10, 8, 7, 6, 5, 2, 7, 4, 0, 7, 0, -1];
      var LEAD = [0, -1, 3, 5, -1, 7, -1, -1, 6, 5, 3, -1, 0, -1, -1, -1, 5, -1, 8, 7, -1, 5, -1, 3, 4, -1, -1, 7, -1, -1, -1, -1,
                  12, -1, 10, 8, -1, 7, -1, -1, 6, 5, 3, -1, 0, -1, 3, -1, 5, 3, 2, -1, 4, 7, 10, -1, 0, -1, -1, 0, -1, -1, -1, -1];
      var was = -1, beat = 0.36, len = 64 * beat / 2;
      return { draw: function (pen, t, st) {
        var c = t % (len * 2 + 9); if (!ctx.sound || (c >= len * 2 && st.k < 0.5)) { was = -1; return; }
        // (swung: the first of each pair holds on to half of the second)
        var u = (c % len) / beat, b = Math.floor(u), n = b * 2 + (u - b > 0.64 ? 1 : 0); if (n === was) return; was = n;
        if (n % 2 === 0 && BASS[n / 2 % 32] >= 0) ctx.sound('wd_onair_b' + BASS[n / 2 % 32], s.p, 0.55);
        if (LEAD[n % 64] >= 0) ctx.sound('wd_onair_n' + LEAD[n % 64], s.p, 0.5);
        if (n % 4 === 2 || n % 4 === 3) ctx.sound('wd_onair_hat', s.p, 0.5);
      } };
    });

    // ---------------------------------------------------- the city
    reg('traffic', 1500, function (s) {
      return { radius: 600, draw: function (pen, t) {
        for (var k = 0; k < 44; k++) {
          var ew = k % 2, lane = (Math.floor(k / 2) % 7 - 3) * 110 + 55 + (k % 4 < 2 ? 3 : -3), sp = 26 + hash(k) * 20, dir = k % 4 < 2 ? 1 : -1, d = (((hash(k + 50) * 900 + t * sp * dir) % 900) + 900) % 900 - 450;
          var f = frame(ew ? [s.p[0] + d, s.p[1], s.p[2] + lane] : [s.p[0] + lane, s.p[1], s.p[2] + d], (ew ? Math.PI / 2 : 0) + (dir < 0 ? Math.PI : 0), 1);
          pen.part(f, 'box', [0, 0, 3], [4.4, 1.2, 1.2], '#fff0c0', N); pen.part(f, 'box', [0, 0, -4], [4.0, 1.0, 1.0], '#ff3a1a', N);
        }
      } };
    });
    reg('bridge', 1500, function (s) {
      return { radius: 600, draw: function (pen, t) {
        var xs = [-s.ends, s.towers[0], s.towers[1], s.ends];
        for (var b = 0; b < 3; b++) { var x0 = xs[b], x1 = xs[b + 1], n = b === 1 ? 9 : 15, side = b !== 1; for (var k = 0; k <= n; k++) { var u = k / n, sag = side ? (b === 0 ? u * u : (1 - u) * (1 - u)) : 1 - 4 * u * (1 - u) * 0.6, y = s.deck + 8 + (s.p[1] - s.deck - 8) * sag; pen.part(frame([s.p[0] + x0 + (x1 - x0) * u, y, s.p[2]], 0, 1), 'box', [0, 0, 0], [1.8, 1.8, 1.8], '#ffe2a4', glow(0.75 + 0.25 * Math.sin(t * 2 + k))); } }
        for (var c = 0; c < 16; c++) { var d = ((hash(c) * 460 + t * (c % 2 ? 22 : -22)) % 460 + 460) % 460 - 230; pen.part(frame([s.p[0] + d, s.deck + 2, s.p[2] + (c % 2 ? 2 : -2)], 0, 1), 'box', [0, 0, 0], [2.4, 1.2, 1.2], c % 2 ? '#ff4a2a' : '#fff0c0', N); }
      } };
    });
    reg('zeppelin', 1600, function (s) {
      // the sponsor's airship: over from the river every couple of minutes, its lights along its side
      return { radius: 900, draw: function (pen, t) {
        var u = (t / 130) % 1, x = -620 + u * 1240, y = s.p[1] + Math.sin(t * 0.13) * 6, z = s.p[2] + Math.sin(u * TAU) * 40, f = child(frame([s.p[0] + x, y, z], Math.PI / 2 - Math.cos(u * TAU) * 0.2, 1), [0, 0, 0], Math.sin(t * 0.3) * 0.03, 0, 0);
        pen.part(f, 'sph', [0, 0, 0], [26, 26, 118], '#aab4cc', ME); pen.part(f, 'sph', [0, -1.4, 0], [25, 25, 112], '#8a94b0', ME);
        for (var k = -3; k <= 3; k++) pen.part(f, 'torus', [0, 0, k * 13], [27.4 * Math.sqrt(1 - Math.pow(k * 13 / 60, 2)) * 1.22, 0.6, 27.4 * Math.sqrt(1 - Math.pow(k * 13 / 60, 2)) * 1.22], '#6a748e', { rx: Math.PI / 2 });
        [[0, 14, 0], [0, -13, 0], [14, 0, 1], [-14, 0, 1]].forEach(function (q) { pen.part(f, 'box', [q[0], q[1], -50], q[2] ? [16, 1, 16] : [1, 16, 16], '#c8302e'); });
        pen.part(f, 'rbox', [0, -15.5, 14], [5, 4, 18], '#3a4460'); for (var w = 0; w < 6; w++) pen.part(f, 'box', [0, -15.2, 7 + w * 2.8], [5.2, 1.4, 1.5], '#ffe2a4', N);
        [1, -1].forEach(function (d) { for (var j = 0; j < 2; j++) pen.part(child(f, [d * 13.4, 0.5, 0], 0, d * Math.PI / 2, 0), 'box', [(j - 0.5) * 25, 0, 0], [25, 12, 0.6], '#160a2a', { dec: 'onair_zep_' + j, m: 'neon' }); });
        pen.part(f, 'sph', [0, -18, 22], [1.6, 1.6, 1.6], (t % 1.4) < 0.7 ? '#ff2a1a' : '#5a1414', (t % 1.4) < 0.7 ? N : null); pen.part(child(f, [0, -17.6, 4], 0.3 + Math.sin(t * 0.4) * 0.3, 0, Math.sin(t * 0.31) * 0.4), 'cone', [0, -90, 0], [34, 180, 34], '#e8f0ff', glow(0.05));
      } };
    });
    /* The storm over the river: when it strikes is the same for everybody.
       How long ago the last stroke began, or -1. */
    strike = function (t) {
      var slot = Math.floor(t / 9), u = t - slot * 9 - hash(slot) * 8;
      return hash(slot + 40) < 0.35 || u < 0 || u > 0.5 ? -1 : u;
    };
    reg('storm', 1600, function (s, ctx) {
      var last = 0;
      return { radius: 1500, draw: function (pen, t) {
        var slot = Math.floor(t / 9), u = strike(t); if (u < 0) return;
        if (last !== slot) { last = slot; if (ctx.sound2d) ctx.sound2d('wd_thunder', 0.22 + hash(slot + 3) * 0.2); }
        if (u > 0.09 && u < 0.17) return;
        var a = hash(slot + 9) * TAU, r = 330 + hash(slot + 5) * 80, x = s.p[0] + Math.cos(a) * r, z = s.p[2] + Math.sin(a) * r, y = 260, k, px = x, pz = z;
        for (k = 0; k < 11; k++) { var nx = px + (hash(slot * 13 + k) - 0.5) * 44, nz = pz + (hash(slot * 17 + k) - 0.5) * 44, ny = y - 32; pen.rod([px, y, pz], [nx, ny, nz], 3.2 - k * 0.2, '#e8f0ff', glow(1 - u), 'box'); if (k % 3 === 1) pen.rod([px, y, pz], [px + (hash(slot + k * 7) - 0.5) * 90, y - 50, pz + 20], 1.2, '#c8d8ff', glow(0.9 - u), 'box'); px = nx; pz = nz; y = ny; }
      } };
    });
  })();

  // ============================================================ the twist
  if (global.WdTwists) global.WdTwists.register('onair', function (api) {
    var line = null;                       // what the narrator is saying: {m, p, at, n}
    var marching = 0, shaken = 0, counted = 9, sets = null, beat = 0;
    var BULLETIN = 'FLASH. TALL THINGS ON THREE LEGS ARE EATING FENCES IN NEW JERSEY. (MAYBE.)';
    var HUE = { toy: '#ffe05a', me: '#8ae8ff', them: '#ffb040', blood: '#ff3a2a' };

    /* Where the wirelesses are: the place's own list of its scenery has them. */
    function wirelesses() {
      if (!sets) {
        sets = ((api.extra() || {}).rigs || []).filter(function (r) { return r.kind === 'onair_radio'; });
      }
      return sets;
    }
    function away(p) { var me = api.eye(); return Math.hypot(p[0] - me[0], p[1] - me[1], p[2] - me[2]); }
    /* A noise, as it looks: a ring opening on the floor, and through the walls. */
    function noise(p, to, hue, life) {
      var d = away(p);
      if (!p || d > 95) return;
      api.ring(p, { to: to, life: life || 1.0, colour: hue, a: 0.75, through: 0.42 * (1 - d / 110) });
    }
    function caption(text, p) { line = { m: text, p: p, at: api.now(), n: 0 }; }

    // ---- the narrator's words, typed on a slip of black lacquer and gold
    function drawLine(g, w, h) {
      var age = api.now() - line.at, typed = Math.min(line.m.length, Math.floor(age * 30)), all = line.m.length / 30 + 2.6;
      if (age > all + 0.5) { line = null; return; }
      if (typed > line.n) {
        if (Math.floor(typed / 3) !== Math.floor(line.n / 3) && line.m.charAt(typed - 1) !== ' ') api.play('wd_onair_voice', line.p, 0.5);
        line.n = typed;
      }
      var a = Math.min(1, age * 5, (all + 0.5 - age) * 2), size = Math.max(15, Math.min(25, w / 52));
      g.save();
      g.globalAlpha = a; g.textAlign = 'left'; g.textBaseline = 'middle';
      g.font = 'italic bold ' + size + 'px Georgia, serif';
      var full = g.measureText(line.m).width, bw = Math.min(w * 0.92, full + size * 5), x = (w - bw) / 2, y = h * 0.7, bh = size * 2.5;
      g.fillStyle = 'rgba(12,14,24,0.86)'; g.fillRect(x, y, bw, bh);
      g.fillStyle = '#f2bc3c'; g.fillRect(x, y, bw, 2); g.fillRect(x, y + bh - 2, bw, 2);
      [0, 1, 2].forEach(function (k) { g.fillRect(x - 5 - k * 6, y + k * 5, 3, bh - k * 10); g.fillRect(x + bw + 2 + k * 6, y + k * 5, 3, bh - k * 10); });
      // a little wireless, with the sound coming out of it
      var r = size * 0.5, cx = x + size * 1.6, cy = y + bh / 2, k2, talk = typed < line.m.length;
      g.fillStyle = '#e2a254'; g.fillRect(cx - r * 1.3, cy - r * 0.9, r * 2.6, r * 1.9); g.fillStyle = '#3a2010'; g.fillRect(cx - r * 0.9, cy - r * 0.5, r * 1.1, r * 1.1);
      g.fillStyle = '#ffe2a0'; g.fillRect(cx + r * 0.4, cy - r * 0.5, r * 0.6, r * 0.5);
      g.strokeStyle = '#ffb040'; g.lineWidth = 2;
      for (k2 = 1; k2 <= 2; k2++) if (talk) { g.globalAlpha = a * (0.4 + 0.6 * Math.abs(Math.sin(api.now() * 9 + k2))); g.beginPath(); g.arc(cx + r * 1.2, cy, r * (0.5 + k2 * 0.5), -0.8, 0.8); g.stroke(); }
      g.globalAlpha = a; g.fillStyle = '#fff2d0';
      var room = bw - size * 4.4;
      g.fillText(line.m.slice(0, typed) + (talk && Math.floor(api.now() * 6) % 2 ? '_' : ''), x + size * 3.5, cy, Math.max(room, 10));
      g.restore();
    }
    // ---- the nearest sets that still work: where to go and hear it
    function drawSets(g) {
      var dead = (api.tw() || {}).d || 0, best = wirelesses().filter(function (r) { return !(dead & (1 << r.i)); })
        .map(function (r) { return { r: r, d: away(r.p) + Math.abs(r.p[1] - api.eye()[1]) * 1.6 }; })
        .sort(function (a, b) { return a.d - b.d; }).slice(0, 3);
      best.forEach(function (q) {
        if (q.d < 11 || q.d > 95) return;
        var at = api.screen(q.r.p);
        if (!at) return;
        var k = (api.now() * 0.8 + q.r.i * 0.3) % 1;
        g.save(); g.translate(at[0], at[1]); g.strokeStyle = '#ffb040'; g.lineWidth = 2.4;
        [0, 0.5].forEach(function (o) { var u = (k + o) % 1; g.globalAlpha = 0.75 * (1 - u); g.beginPath(); g.arc(0, 0, 7 + u * 15, 0, Math.PI * 2); g.stroke(); });
        g.globalAlpha = 0.9; g.fillStyle = '#ffb040'; g.beginPath(); g.arc(0, 0, 4.6, 0, Math.PI * 2); g.fill();
        g.font = 'bold 12px Georgia, serif'; g.textAlign = 'center'; g.fillStyle = '#fff2d0'; g.fillText('WIRELESS', 0, -28);
        g.restore();
      });
    }
    // ---- the floor manager counts them in, on a white glove, without a word
    function drawHand(g, w, n, k) {
      var s = Math.min(w / 1200, 1) * (1.5 + 0.25 * (1 - k)), i;
      g.save(); g.translate(w / 2, 232 * Math.min(1, s)); g.scale(s, s); g.globalAlpha = 0.95;
      g.fillStyle = '#14161e'; g.fillRect(-26, 26, 52, 34); g.fillStyle = '#fbf8ee'; g.fillRect(-24, 20, 48, 12);
      g.strokeStyle = '#8a8a9a'; g.lineWidth = 1.5;
      function finger(x, y, h, rot) { g.save(); g.translate(x, y); g.rotate(rot); g.beginPath(); g.rect(-5, -h, 10, h); g.fill(); g.stroke(); g.restore(); }
      for (i = 0; i < 4; i++) finger(-16 + i * 11, -14, n > i ? 34 + (i === 1 || i === 2 ? 6 : 0) : 7, (i - 1.5) * 0.09);
      g.beginPath(); g.rect(-23, -16, 46, 40); g.fill(); g.stroke();
      finger(23, 6, n >= 5 ? 28 : 8, 0.9);
      g.restore();
    }

    return {
      text: { warn: 'STAND BY', warnSub: 'On the air in six seconds: finish your sentences',
              on: 'ON THE AIR', onSub: 'Not a word! Running is heard through the walls, and the wireless knows where the killer is',
              off: 'Off the air. You may breathe, and talk, and run', colour: '#ff5a3a', chip: 'ON THE AIR',
              warnSound: 'wd_onair_gong', onSound: 'wd_onair_tune', offSound: 'wd_onair_tuneout' },
      reset: function () { line = null; marching = shaken = 0; counted = 9; sets = null; },
      end: function () { counted = 9; },
      hud: function () {
        if (!api.on()) return '';
        return (api.me() || {}).h ? 'the wireless is in earshot: listen' : 'find a <b>wireless</b>, and walk';
      },
      prompt: function () {
        var me = api.on() && api.people().filter(function (w) { return w.me; })[0];
        return me && me.anim === 'run' ? 'They can <b>hear</b> you run. Hold <b>Shift</b> to walk' : '';
      },
      message: function (msg) {
        var p = msg.p, what = msg.what;
        if (what === 'line') {
          var set = wirelesses().filter(function (r) { return r.i === msg.i; })[0];
          caption(msg.m, set ? set.p : null);
        } else if (what === 'plug') {
          api.burst(p, { n: 26, colours: ['#fff0a0', '#ffb040', '#8ae8ff'], m: 'neon', size: 0.22, speed: 10, up: 7, life: 0.7, floor: 4 });
          api.puff(p, { n: 8, colours: ['#4a4a52', '#6a6a72'], size: 0.9 });
          api.play('wd_onair_zap', p, 1); api.play('wd_onair_dead', p, 1);
          if (away(p) < 30) api.client.hud.toast('The wireless goes dead. Somebody <b>pulled the plug</b>', 'bad');
        } else if (what === 'loud') {
          api.play('wd_onair_click', p, 1); noise(p, 32, HUE.toy, 1.8);
        } else if (what === 'up') {
          var mine = msg.id === api.client.myId;
          api.play('wd_onair_ding', mine ? null : api.playerPos(msg.id), 1);
          if (mine) api.arena.banner('GOING UP!', 'Fortieth floor: bodies, alibis, ladies\' hats. Mind the doors', 'go', 3200);
          else api.client.hud.toast(api.esc(api.nameOf(msg.id)) + ' went off the roof, and is <b>coming up in the lift</b>');
        } else if (what === 'boing') {
          api.play('wd_onair_boing', p, 1);
          api.burst(p, { n: 16, colours: ['#a0ff5a', '#7af03a', '#d8ffb0'], m: 'glass', a: 0.8, size: 0.5, speed: 8, up: 9, floor: 0 });
          if (api.on()) noise(p, 20, HUE.toy, 1.3);
        } else if (what === 'toy') this.toy(msg.toy, p);
      },
      toy: function (toy, p) {
        var near = away(p), many = { doors: [0, 130, 250, 420], bells: [0], march: [] };
        var sound = { laugh: 'wd_onair_laugh', piano: 'wd_onair_chord', chimes: 'wd_onair_chimes', doors: 'wd_onair_slam', thunder: 'wd_thunder',
                      scream: 'wd_scream', wind: 'wd_gust', bells: 'wd_onair_bells', horn: 'wd_onair_horn', jelly: 'wd_onair_boing', bulletin: 'wd_onair_tick' }[toy];
        (many[toy] || [0]).forEach(function (ms) { setTimeout(function () { api.play(sound, p, 1); }, ms); });
        if (toy === 'laugh') setTimeout(function () { api.play('wd_applause', p, 0.8); }, 1100);
        if (toy === 'march') marching = api.now() + 4.5;
        if (toy === 'march') this.marchAt = p;
        if (toy === 'thunder' && near < 40) shaken = api.now() + 1.4;
        if (toy === 'bulletin' && near < 16) caption(BULLETIN, p);
        if (toy === 'scream') {
          api.burst(p, { n: 12, colours: ['#f42a6a', '#ffd8e4'], size: 0.3, speed: 9, up: 8, floor: 4 });
          if (near < 30) setTimeout(function () { api.client.hud.toast('(Scream no. 4. Tinned.)'); }, 900);
        }
        if (api.on()) noise(p, toy === 'scream' || toy === 'thunder' ? 36 : 22, HUE.toy, 1.4);
      },
      // blood is not quiet
      event: function (msg) {
        if (!api.on()) return;
        if (msg.k === 'swing') noise(api.playerPos(msg.id) || api.eye(), 15, HUE.blood, 1.2);
        else if (msg.k === 'throw') noise(msg.p, 15, HUE.blood, 1.2);
        else if (msg.k === 'shot' && msg.a) noise(msg.a, 42, '#fff0c0', 1.8);
      },
      step: function (dt) {
        var t = api.now();
        if (marching > t && this.marchAt) {
          var b = Math.floor(t * 3.4);
          if (b !== beat) { beat = b; if (api.on()) noise([this.marchAt[0] + Math.sin(b * 2.4) * 3, this.marchAt[1] - 2, this.marchAt[2] + Math.cos(b * 1.7) * 3], 9, HUE.them); }
        }
        if (!api.on()) return this.lightning(api.eye());
        api.footfalls(dt, function (f) {
          if (!f.run) return;
          noise(f.p, 9, f.me ? HUE.me : HUE.them);
          if (!f.me) api.play('wd_onair_step', f.p, 0.3);
        });
        return { dark: 0.16, veil: '#ff2a10', veilAlpha: 0.035 + 0.015 * Math.sin(t * 2.2) };
      },
      draw: function () {
        var n = 0, g;
        if (api.coming() && !api.on()) {
          // (five, four, three: the last of them are never said aloud)
          n = Math.ceil((this.warnLeft || 0) - api.now());
          if (n !== counted) { counted = n; if (n > 0 && n <= 5) api.play('wd_onair_tick', null, 0.5); }
        }
        if (!line && !api.on() && !(n > 0 && n <= 5)) return;
        g = api.sketch();
        var w = g.canvas.width, h = g.canvas.height;
        if (n > 0 && n <= 5) drawHand(g, w, n, (this.warnLeft - api.now()) % 1);
        if (api.on() && !(api.me() || {}).h) drawSets(g);
        if (line) drawLine(g, w, h);
      },
      // the storm in the windows: a paleness, more of it out of doors
      lightning: function (eye) {
        var u = Rigs ? strike(Rigs.clock()) : -1;
        if (u < 0 || u > 0.34 || (u > 0.09 && u < 0.17)) return null;
        var rain = ((api.extra() || {}).rigs || []).filter(function (r) { return r.kind === 'wd_weather' && r.weather === 'rain'; })[0];
        var under = rain && rain.inside.some(function (r) { return eye[0] > r[0] && eye[0] < r[1] && eye[2] > r[2] && eye[2] < r[3] && eye[1] > r[4] && eye[1] < r[5]; });
        return { veil: '#dfe8ff', veilAlpha: (under ? 0.03 : 0.11) * (1 - u) };
      },
      warn: function (msg) { this.warnLeft = api.now() + (msg['in'] || 6); counted = 9; },
      jolt: function () {
        var k = shaken - api.now();
        return k > 0 ? [Math.sin(api.now() * 61) * 0.1 * k, Math.sin(api.now() * 47) * 0.1 * k, 0, 0] : null;
      }
    };
  });

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) (function () {
    function notes(name, type, list, gap, dur, gain) {
      GA.register(name, function (vol) {
        list.forEach(function (f, i) { if (f) this.later(i * gap, function () { this.tone({ type: type, freq: f, dur: dur, gain: gain * vol }); }); }, this);
      });
    }
    notes('wd_onair_chimes', 'sine', [587, 740, 494, 659], 260, 1.5, 0.12);
    notes('wd_onair_bells', 'triangle', [1318, 1174, 1046, 880, 784, 659, 587], 150, 1.1, 0.08);
    notes('wd_onair_ding', 'sine', [1046, 1318], 170, 0.9, 0.13);
    // the band in Studio B, a note at a time: a walking bass, a section of brass, a brush on a cymbal
    for (var semi = 0; semi <= 12; semi++) (function (n) {
      GA.register('wd_onair_b' + n, function (vol) { var f = 87.3 * Math.pow(2, n / 12); this.tone({ type: 'triangle', freq: f, freqEnd: f * 0.99, dur: 0.3, gain: 0.16 * vol }); });
      GA.register('wd_onair_n' + n, function (vol) { var f = 349.2 * Math.pow(2, n / 12); this.tone({ type: 'sawtooth', freq: f, dur: 0.17, gain: 0.03 * vol }); this.tone({ type: 'square', freq: f * 1.5, dur: 0.14, gain: 0.011 * vol }); this.tone({ type: 'sawtooth', freq: f / 2, dur: 0.17, gain: 0.02 * vol }); });
    })(semi);
    GA.register('wd_onair_hat', function (vol) { this.noise({ filter: 'highpass', freq: 6000, dur: 0.06, gain: 0.05 * vol }); });
    // the station's tune, and the same going home
    GA.register('wd_onair_tune', function (vol) {
      [[0, 392, 0.2], [170, 523, 0.2], [340, 466, 0.2], [510, 622, 0.34], [840, 587, 0.2], [1010, 784, 0.9]].forEach(function (n) {
        this.later(n[0], function () { this.tone({ type: 'sawtooth', freq: n[1], dur: n[2], gain: 0.05 * vol }); this.tone({ type: 'square', freq: n[1] / 2, dur: n[2], gain: 0.03 * vol }); });
      }, this);
    });
    GA.register('wd_onair_tuneout', function (vol) {
      [[0, 784], [200, 587], [400, 466], [620, 388]].forEach(function (n) { this.later(n[0], function () { this.tone({ type: 'triangle', freq: n[1], dur: 0.5, gain: 0.09 * vol }); }); }, this);
    });
    GA.register('wd_onair_gong', function (vol) {
      [131, 196, 277, 349].forEach(function (f, i) { this.tone({ type: i ? 'sine' : 'triangle', freq: f, freqEnd: f * 0.985, dur: 2.6 - i * 0.4, gain: 0.13 * vol / (1 + i * 0.5) }); }, this);
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 300, dur: 0.5, gain: 0.06 * vol });
    });
    // a voice on a small loudspeaker: no words, all importance
    GA.register('wd_onair_voice', function (vol) {
      var f = 96 + (performance.now() % 7) * 9;
      this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 0.86, dur: 0.09, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 700 + (performance.now() % 5) * 220, dur: 0.07, gain: 0.05 * vol });
    });
    GA.register('wd_onair_click', function (vol) { this.tone({ type: 'square', freq: 1400, dur: 0.03, gain: 0.08 * vol }); this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 2600, dur: 0.3, gain: 0.06 * vol }); });
    GA.register('wd_onair_dead', function (vol) { this.tone({ type: 'sawtooth', freq: 420, freqEnd: 40, dur: 0.7, gain: 0.08 * vol }); });
    GA.register('wd_onair_zap', function (vol) { this.noise({ filter: 'highpass', freq: 2600, dur: 0.18, gain: 0.16 * vol }); this.tone({ type: 'sawtooth', freq: 118, dur: 0.22, gain: 0.05 * vol }); });
    GA.register('wd_onair_step', function (vol) { this.noise({ filter: 'lowpass', freq: 520, freqEnd: 120, dur: 0.11, gain: 0.3 * vol }); });
    GA.register('wd_onair_gravel', function (vol) { this.noise({ filter: 'bandpass', freq: 2400, freqEnd: 1500, dur: 0.14, gain: 0.16 * vol }); });
    GA.register('wd_onair_slam', function (vol) { this.noise({ filter: 'lowpass', freq: 800, freqEnd: 90, dur: 0.22, gain: 0.4 * vol }); this.tone({ type: 'sine', freq: 92, freqEnd: 50, dur: 0.2, gain: 0.2 * vol }); });
    GA.register('wd_onair_whoosh', function (vol) { this.noise({ filter: 'bandpass', freq: 500, freqEnd: 2200, dur: 0.5, gain: 0.12 * vol }); this.later(480, function () { this.tone({ type: 'sine', freq: 240, freqEnd: 120, dur: 0.1, gain: 0.12 * vol }); }); });
    GA.register('wd_onair_tick', function (vol) { this.tone({ type: 'square', freq: 1900, dur: 0.02, gain: 0.06 * vol }); this.noise({ filter: 'highpass', freq: 3000, dur: 0.03, gain: 0.08 * vol }); });
    GA.register('wd_onair_boing', function (vol) { this.tone({ type: 'sine', freq: 130, freqEnd: 460, dur: 0.32, gain: 0.24 * vol }); this.later(190, function () { this.tone({ type: 'sine', freq: 420, freqEnd: 190, dur: 0.4, gain: 0.13 * vol }); }); });
    GA.register('wd_onair_chuff', function (vol) { this.noise({ filter: 'lowpass', freq: 700, freqEnd: 160, dur: 0.16, gain: 0.16 * vol }); });
    GA.register('wd_onair_horn', function (vol) { [0, 190].forEach(function (ms) { this.later(ms, function () { this.tone({ type: 'square', freq: 311, dur: 0.15, gain: 0.07 * vol }); this.tone({ type: 'sawtooth', freq: 392, dur: 0.15, gain: 0.06 * vol }); }); }, this); });
    GA.register('wd_onair_chord', function (vol) { [98, 147, 233, 311, 392, 554].forEach(function (f, i) { this.later(i * 22, function () { this.tone({ type: 'triangle', freq: f, dur: 2.0, gain: 0.08 * vol }); }); }, this); });
    // sixty people, all of them paid
    GA.register('wd_onair_laugh', function (vol) {
      for (var k = 0; k < 9; k++) this.later(k * 120, (function (k) {
        return function () { var f = 300 - k * 11; this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 0.8, dur: 0.09, gain: 0.03 * vol }); this.tone({ type: 'sawtooth', freq: f * 1.62, freqEnd: f * 1.3, dur: 0.08, gain: 0.02 * vol }); this.noise({ filter: 'bandpass', freq: 1300 + (k % 3) * 300, dur: 0.1, gain: 0.07 * vol }); };
      })(k));
    });
  })();

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) (function () {
    var K = Intro.kit, seg = K.seg;
    Intro.register('wd_onair', {
      name: 'The Midnight Mystery Hour', tagline: 'New York, 1938. We are live. Not all of us, for long.', accent: '#ffb84a',
      cues: [[0.4, 'wd_onair_gong', 0.8], [2.4, 'wd_onair_tune', 0.9]], tagY: 330, tagAt: 3.4,
      setup: function (r) { return { stars: K.makeStars(r, 80, 0, 420) }; },
      draw: function (ctx, t, d) {
        ctx.fillStyle = '#141f58'; ctx.fillRect(0, 0, K.VW, K.VH); K.stars(ctx, d.stars, t, 0.7);
        for (var k = 0; k < 14; k++) { var h = 150 + (k * 97) % 260; ctx.fillStyle = k % 2 ? '#1e2658' : '#1a2150'; ctx.fillRect(k * 120 - 20, 900 - h, 112, h); }
        ctx.fillStyle = '#dccaa2'; ctx.fillRect(640, 460, 320, 440); ctx.fillStyle = '#e8402e'; ctx.fillRect(794, 240, 12, 220);
        ctx.fillStyle = K.rgba('#ff2a1a', seg(t, 2.3, 2.5)); ctx.fillRect(690, 520, 220, 90);
      },
      title: function (ctx, t, d, run) {
        ctx.globalAlpha = run.alpha * seg(t, 2.6, 3.2); ctx.fillStyle = '#fff2d0'; ctx.textAlign = 'center';
        ctx.font = 'bold ' + K.fitSize(ctx, run.info.name || '', 'bold #px Georgia', 92, 1300, 0.04) + 'px Georgia';
        ctx.fillText(run.info.name || 'The Midnight Mystery Hour', 800, 250); ctx.textAlign = 'left'; ctx.globalAlpha = 1;
      }
    });
  })();
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) Thumbs.registerWorld('wd_onair', {
    sky: { top: '#141f58', horizon: '#3a3f86', sun: [0.4, 0.5, 0.5], clouds: 0.3, tint: '#8a94d8' },
    camera: [[14, 8, 20], [0, 5, 0], 50],
    build: function (parts, k) {
      k.box([0, -0.5, 0], [44, 1, 30], '#e2a254'); k.box([0, 8, -9], [44, 18, 1], '#1a7a86');
      k.box([0, 13, -8.3], [9, 3.4, 0.4], '#ff2a1a', { m: 'neon', dec: 'onair_on' });
      k.shape('cyl', [0, 2.2, 0], [0.24, 4.4, 0.24], '#d6dde6', { m: 'metal' }); k.shape('rbox', [0, 4.9, 0], [1.1, 1.7, 0.8], '#f2bc3c', { m: 'metal' });
      k.player(-3, 0, 1.2, { anim: 'idle', time: 0.4 }); k.player(4, -4, -2.2, { anim: 'run', time: 0.3 });
    }
  });
})(window);
