/* Plunder Bay -- Hulltown (app/game/maps/events/plunder_bay/hulltown.py).

   The city's own moving scenery, its painted boards, its sounds, the client
   half of its twist (the Black Spot: app/game/worlds/area_rules/plunder_bay/
   hulltown.py), its arrival scene and its picture.  Everything here is drawn
   from the wall clock and touches nothing.

     painters   strakes, decking, stone, puddles, glows; shop fronts, hanging
                signs, wanted posters, slates, rules, charts
     the place  hulltown_lanterns  hulltown_sky  hulltown_weather
                hulltown_gleams  hulltown_caustics  hulltown_drips
                hulltown_motes  hulltown_washing  hulltown_cloths
                hulltown_signs  hulltown_ensign
     people     hulltown_folk  hulltown_stroll  hulltown_dance
                hulltown_acrobat  hulltown_stowaway  hulltown_figures
     animals    hulltown_cats  hulltown_gulls  hulltown_seal  hulltown_rats
                hulltown_court  hulltown_gibbet
     machines   hulltown_salvage  hulltown_ropewalk  hulltown_crucible
                hulltown_shot  hulltown_beam  hulltown_pump  hulltown_hoist
                hulltown_scales  hulltown_punts  hulltown_fireworks
     the twist  PBTwists 'blackspot' (the gull, the mark, the hands, the gold
                seen through walls), and the town's notice of it: lanterns
                burn violet round the Spot, the figureheads turn to look */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }

  // ================================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var P = T.registerPainter;
    /* A small random number source of its own, so a board is painted the
       same way every time. */
    var dice = function (seed) {
      return function () { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
    };

    /* Strakes: ``n`` planks one over the other across a hull's side, the
       light catching the top of each, a dark seam under it, the grain, the
       trenails and the butts. */
    var strakes = function (n, upright) {
      return function (c) {
        var r = dice(77 + n * 13), h = 128 / n, i, k;
        c.save();
        if (upright) { c.translate(128, 0); c.rotate(Math.PI / 2); }
        for (i = 0; i < n; i++) {
          var y = i * h, g = c.createLinearGradient(0, y, 0, y + h);
          g.addColorStop(0, 'rgba(255,240,215,0.20)');
          g.addColorStop(0.22, 'rgba(255,240,215,0.03)');
          g.addColorStop(0.7, 'rgba(20,8,10,0.02)');
          g.addColorStop(1, 'rgba(20,8,10,0.30)');
          c.fillStyle = g; c.fillRect(0, y, 128, h);
          c.fillStyle = 'rgba(16,8,10,0.62)'; c.fillRect(0, y + h - Math.max(2.4, h * 0.045), 128, Math.max(2.4, h * 0.045));
          c.strokeStyle = 'rgba(30,14,10,0.16)'; c.lineWidth = 1;
          for (k = 0; k < 5; k++) {
            var gy = y + h * (0.12 + 0.72 * r());
            c.beginPath(); c.moveTo(0, gy);
            c.bezierCurveTo(40, gy + r() * 5 - 2.5, 86, gy + r() * 5 - 2.5, 128, gy);
            c.stroke();
          }
          var bx = 14 + r() * 100;
          c.fillStyle = 'rgba(16,8,10,0.5)'; c.fillRect(bx, y, 2, h);
          c.fillStyle = 'rgba(24,12,10,0.42)';
          for (k = -1; k <= 1; k += 2) {
            c.beginPath(); c.arc(bx + 1 + k * 5, y + h * 0.28, 1.7, 0, TAU); c.fill();
            c.beginPath(); c.arc(bx + 1 + k * 5, y + h * 0.68, 1.7, 0, TAU); c.fill();
          }
        }
        c.restore();
      };
    };
    P('hulltown_seam1', strakes(1));
    P('hulltown_seam2', strakes(2));
    P('hulltown_seam3', strakes(3));
    P('hulltown_seam5', strakes(5));
    P('hulltown_vseam', strakes(3, true));

    /* Three deck planks side by side, each a shade of its own, the caulked
       seams between them, butts and trenails; ``v`` picks where the butts
       are, ``up`` runs them the other way. */
    var decking = function (v, up) {
      return function (c) {
        var r = dice(311 + v * 97), h = 128 / 3, i, k;
        c.save();
        if (up) { c.translate(128, 0); c.rotate(Math.PI / 2); }
        for (i = 0; i < 3; i++) {
          var y = i * h, shade = r();
          c.fillStyle = shade > 0.5 ? 'rgba(255,236,205,' + ((shade - 0.5) * 0.26).toFixed(3) + ')' : 'rgba(26,12,10,' + ((0.5 - shade) * 0.34).toFixed(3) + ')';
          c.fillRect(0, y, 128, h);
          c.strokeStyle = 'rgba(40,20,14,0.13)'; c.lineWidth = 1.2;
          for (k = 0; k < 4; k++) {
            var gy = y + h * (0.15 + 0.7 * r());
            c.beginPath(); c.moveTo(0, gy); c.bezierCurveTo(40, gy + r() * 6 - 3, 86, gy + r() * 6 - 3, 128, gy); c.stroke();
          }
          if (i) { c.fillStyle = 'rgba(18,9,9,0.78)'; c.fillRect(0, y - 1.3, 128, 2.6); }
          var bx = 18 + ((v * 37 + i * 47) % 92);
          c.fillStyle = 'rgba(18,9,9,0.6)'; c.fillRect(bx, y, 2, h);
          c.fillStyle = 'rgba(24,12,10,0.4)';
          for (k = -1; k <= 1; k += 2) {
            c.beginPath(); c.arc(bx + 1 + k * 5, y + h * 0.3, 1.8, 0, TAU); c.fill();
            c.beginPath(); c.arc(bx + 1 + k * 5, y + h * 0.7, 1.8, 0, TAU); c.fill();
          }
        }
        c.restore();
      };
    };
    for (var dk = 0; dk < 3; dk++) {
      P('hulltown_deckx' + dk, decking(dk, false));
      P('hulltown_deckz' + dk, decking(dk, true));
    }

    /* A gunport: the lamp-lit square (or the dark one) in its frame. */
    P('hulltown_port', function (c) {
      var g = c.createRadialGradient(64, 78, 6, 64, 70, 76);
      g.addColorStop(0, 'rgba(255,255,225,0.5)'); g.addColorStop(1, 'rgba(120,40,0,0.35)');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = '#4a3324'; c.lineWidth = 26; c.strokeRect(0, 0, 128, 128);
      c.strokeStyle = 'rgba(20,10,8,0.7)'; c.lineWidth = 3; c.strokeRect(14, 14, 100, 100);
    });

    /* Leaded panes: a lamp behind bottle glass. */
    P('hulltown_lattice', function (c) {
      var r = dice(41);
      for (var i = 0; i < 4; i++) {
        for (var j = 0; j < 4; j++) {
          c.fillStyle = ['rgba(255,255,230,0.30)', 'rgba(255,150,40,0.24)', 'rgba(255,220,140,0.10)', 'rgba(190,90,20,0.24)'][Math.floor(r() * 4)];
          c.fillRect(i * 32, j * 32, 32, 32);
        }
      }
      var g = c.createRadialGradient(64, 74, 8, 64, 70, 84);
      g.addColorStop(0, 'rgba(255,255,220,0.55)'); g.addColorStop(1, 'rgba(150,60,10,0.34)');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = '#3a2413'; c.lineWidth = 4.5;
      for (i = 0; i <= 4; i++) {
        c.beginPath(); c.moveTo(i * 32, 0); c.lineTo(i * 32, 128); c.stroke();
        c.beginPath(); c.moveTo(0, i * 32); c.lineTo(128, i * 32); c.stroke();
      }
    });

    /* The light a lantern lays on whatever is by it: a soft round of it. */
    var glow = function (stops) {
      return function (c) {
        var g = c.createRadialGradient(64, 64, 2, 64, 64, 63);
        stops.forEach(function (s) { g.addColorStop(s[0], s[1]); });
        c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      };
    };
    P('hulltown_glow_amber', glow([[0, 'rgba(255,190,96,0.50)'], [0.3, 'rgba(255,164,70,0.30)'], [0.65, 'rgba(255,140,50,0.10)'], [1, 'rgba(255,130,40,0)']]));
    P('hulltown_glow_green', glow([[0, 'rgba(90,255,170,0.42)'], [0.3, 'rgba(50,235,150,0.24)'], [0.65, 'rgba(30,200,130,0.09)'], [1, 'rgba(20,180,120,0)']]));
    P('hulltown_glow_rose', glow([[0, 'rgba(255,110,96,0.46)'], [0.3, 'rgba(255,80,76,0.27)'], [0.65, 'rgba(240,60,70,0.09)'], [1, 'rgba(230,50,60,0)']]));
    /* ... and what the great window throws on the terrace: its colours. */
    P('hulltown_glow_glass', function (c) {
      var spots = [[34, 40, '255,80,60'], [64, 30, '255,210,80'], [94, 42, '60,120,255'], [44, 78, '60,190,230'], [82, 82, '255,150,50'], [64, 62, '255,240,210'], [62, 100, '50,190,120']];
      spots.forEach(function (s) {
        var g = c.createRadialGradient(s[0], s[1], 1, s[0], s[1], 34);
        g.addColorStop(0, 'rgba(' + s[2] + ',0.42)'); g.addColorStop(1, 'rgba(' + s[2] + ',0)');
        c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      });
      c.globalCompositeOperation = 'destination-in';
      var e = c.createRadialGradient(64, 64, 20, 64, 64, 63);
      e.addColorStop(0, 'rgba(0,0,0,1)'); e.addColorStop(1, 'rgba(0,0,0,0)');
      c.fillStyle = e; c.fillRect(0, 0, 128, 128);
      c.globalCompositeOperation = 'source-over';
    });

    /* Light off moving water: a net of bright lines. */
    P('hulltown_caustic', function (c) {
      var r = dice(61), pts = [], i, k;
      for (i = 0; i < 11; i++) pts.push([14 + r() * 100, 14 + r() * 100]);
      c.lineCap = 'round';
      for (i = 0; i < 11; i++) {
        for (k = i + 1; k < 11; k++) {
          var d = Math.hypot(pts[i][0] - pts[k][0], pts[i][1] - pts[k][1]);
          if (d > 46) continue;
          c.strokeStyle = 'rgba(130,255,205,' + (0.34 * (1 - d / 52)).toFixed(3) + ')'; c.lineWidth = 5 - d * 0.06;
          c.beginPath(); c.moveTo(pts[i][0], pts[i][1]);
          c.quadraticCurveTo((pts[i][0] + pts[k][0]) / 2 + r() * 16 - 8, (pts[i][1] + pts[k][1]) / 2 + r() * 16 - 8, pts[k][0], pts[k][1]); c.stroke();
        }
      }
    });
    P('hulltown_zed', function (c) {
      c.font = 'bold 110px Georgia, serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = 'rgba(230,240,255,0.9)'; c.fillText('Z', 64, 68);
    });
    P('hulltown_net', function (c) {
      c.strokeStyle = 'rgba(214,204,160,0.95)'; c.lineWidth = 2;
      for (var i = -128; i < 256; i += 14) {
        c.beginPath(); c.moveTo(i, 0); c.lineTo(i + 128, 128); c.stroke();
        c.beginPath(); c.moveTo(i + 128, 0); c.lineTo(i, 128); c.stroke();
      }
      c.lineWidth = 5; c.beginPath(); c.moveTo(0, 3); c.lineTo(128, 3); c.stroke();
      ['#e8843a', '#efe2c0', '#c8443a'].forEach(function (col, k) {
        c.fillStyle = col; c.beginPath(); c.arc(22 + k * 42, 8, 6, 0, TAU); c.fill();
      });
    });
    P('hulltown_grate', function (c) {
      c.fillStyle = 'rgba(48,26,14,0.94)';
      for (var i = 0; i < 9; i++) { c.fillRect(i * 16 - 3, 0, 6, 128); c.fillRect(0, i * 16 - 3, 128, 6); }
      c.strokeStyle = 'rgba(48,26,14,1)'; c.lineWidth = 12; c.strokeRect(0, 0, 128, 128);
    });
    P('hulltown_door', function (c) {
      c.fillStyle = '#6a452c'; c.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 5; i++) {
        c.fillStyle = ['#7a5236', '#6e4930', '#835a3c', '#6a452c', '#774f33'][i]; c.fillRect(i * 25.6, 0, 25.6, 128);
        c.fillStyle = 'rgba(20,10,8,0.6)'; c.fillRect(i * 25.6, 0, 2.5, 128);
      }
      c.fillStyle = '#2b2d33';
      [20, 92].forEach(function (y) { c.fillRect(0, y, 96, 9); c.beginPath(); c.arc(98, y + 4.5, 7, 0, TAU); c.fill(); });
      c.fillStyle = '#e8b24a'; c.beginPath(); c.arc(104, 62, 7, 0, TAU); c.fill();
      c.fillStyle = '#2b2d33'; c.beginPath(); c.arc(104, 62, 3, 0, TAU); c.fill();
      var g = c.createRadialGradient(64, 34, 2, 64, 34, 17);
      g.addColorStop(0, '#fff0b8'); g.addColorStop(1, '#ff9c3a');
      c.fillStyle = g; c.beginPath(); c.arc(64, 38, 15, 0, TAU); c.fill();
      c.strokeStyle = '#2b2d33'; c.lineWidth = 5; c.beginPath(); c.arc(64, 38, 15, 0, TAU); c.stroke();
      c.beginPath(); c.moveTo(49, 38); c.lineTo(79, 38); c.moveTo(64, 23); c.lineTo(64, 53); c.stroke();
    });
  }

  // ================================================================ painted boards
  /* What is painted on the shops' cupboards, the posters, the slates and the
     walls: each a cell of its own, only painted when the town is played. */
  if (T && T.registerPainter) {
    var pen = function (c, text, x, y, size, colour, font, align) {
      c.font = (font || 'bold ') + size + 'px ' + 'Georgia, serif';
      c.textAlign = align || 'center'; c.textBaseline = 'middle';
      c.fillStyle = colour; c.fillText(text, x, y);
    };
    var paper = function (c, base, seed) {
      var r = dice(seed || 5);
      c.fillStyle = base; c.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 26; i++) {
        c.fillStyle = 'rgba(120,80,30,' + (0.03 + r() * 0.06).toFixed(3) + ')';
        c.beginPath(); c.arc(r() * 128, r() * 128, 4 + r() * 15, 0, TAU); c.fill();
      }
      c.strokeStyle = 'rgba(90,50,20,0.55)'; c.lineWidth = 3; c.strokeRect(2, 2, 124, 124);
    };
    var boards = function (c, rows, back) {
      c.fillStyle = back || '#4a3224'; c.fillRect(0, 0, 128, 128);
      for (var i = 0; i < rows; i++) {
        var y = (i + 1) * 128 / rows;
        c.fillStyle = 'rgba(0,0,0,0.28)'; c.fillRect(0, y - 128 / rows, 128, 7);
        c.fillStyle = '#a87a4c'; c.fillRect(0, y - 6, 128, 6);
        c.fillStyle = 'rgba(255,235,190,0.35)'; c.fillRect(0, y - 6, 128, 1.6);
      }
    };
    var skull = function (c, x, y, s, bone, dark) {
      c.fillStyle = bone;
      c.beginPath(); c.arc(x, y, s, 0, TAU); c.fill();
      c.fillRect(x - s * 0.55, y + s * 0.5, s * 1.1, s * 0.85);
      c.fillStyle = dark;
      c.beginPath(); c.arc(x - s * 0.4, y + s * 0.05, s * 0.27, 0, TAU); c.fill();
      c.beginPath(); c.arc(x + s * 0.4, y + s * 0.05, s * 0.27, 0, TAU); c.fill();
      c.beginPath(); c.moveTo(x, y + s * 0.3); c.lineTo(x - s * 0.13, y + s * 0.6); c.lineTo(x + s * 0.13, y + s * 0.6); c.fill();
      for (var i = -1; i <= 1; i++) c.fillRect(x + i * s * 0.3 - s * 0.04, y + s * 0.85, s * 0.08, s * 0.5);
    };

    P('hulltown_jars', function (c) {
      var r = dice(19);
      boards(c, 4);
      for (var i = 0; i < 4; i++) {
        var x = 5;
        while (x < 118) {
          var w = 8 + r() * 7, h = 12 + r() * 10, y = (i + 1) * 32 - 6;
          var col = ['#4a9a6a', '#8a4a2a', '#5a8ab8', '#c8963a', '#7a3a5a', '#d8d0b0', '#3a6a5a'][Math.floor(r() * 7)];
          c.fillStyle = col; c.fillRect(x, y - h, w, h);
          c.fillStyle = 'rgba(255,255,255,0.35)'; c.fillRect(x + 1.5, y - h + 2, 2, h - 5);
          c.fillStyle = '#e8dcb8'; c.fillRect(x + 1, y - h * 0.62, w - 2, h * 0.34);
          c.fillStyle = '#6a4a2e'; c.fillRect(x + w * 0.28, y - h - 4, w * 0.44, 4);
          x += w + 3 + r() * 4;
        }
      }
    });
    P('hulltown_books', function (c) {
      var r = dice(23);
      boards(c, 4, '#3a2820');
      for (var i = 0; i < 4; i++) {
        var x = 4;
        while (x < 120) {
          var w = 5 + r() * 6, h = 17 + r() * 8, y = (i + 1) * 32 - 6;
          c.fillStyle = ['#8e2f28', '#28487a', '#2f6a4a', '#8a6a3a', '#4c3a72', '#5a3a2a'][Math.floor(r() * 6)];
          c.fillRect(x, y - h, w, h);
          c.fillStyle = '#e8c060'; c.fillRect(x, y - h + 4, w, 1.4); c.fillRect(x, y - 6, w, 1.4);
          x += w + 0.8;
          if (r() > 0.88) x += 9;
        }
      }
    });
    P('hulltown_wigs', function (c) {
      boards(c, 3, '#5a3a4a');
      var cols = ['#f4e8c6', '#c8542e', '#3a2a22', '#eead44', '#de8092', '#87949e', '#7d62ac', '#f6f0e0', '#36a8ac'];
      for (var i = 0; i < 9; i++) {
        var x = 22 + (i % 3) * 42, y = Math.floor(i / 3) * 42.6 + 37;
        c.fillStyle = '#8a6a4a'; c.fillRect(x - 2, y - 12, 4, 12); c.fillRect(x - 9, y - 2, 18, 2.5);
        c.fillStyle = cols[i];
        c.beginPath(); c.arc(x, y - 19, 10.5, 0, TAU); c.fill();
        for (var k = 0; k < 5; k++) { c.beginPath(); c.arc(x - 11 + k * 5.5, y - 10 - (k % 2) * 3, 4.4, 0, TAU); c.fill(); }
        c.fillStyle = 'rgba(255,255,255,0.28)'; c.beginPath(); c.arc(x - 4, y - 23, 3.4, 0, TAU); c.fill();
        c.fillStyle = '#1c1618'; c.beginPath(); c.arc(x + 4, y - 14, 2.6, 0, TAU); c.fill();
      }
    });
    P('hulltown_hooks', function (c) {
      c.fillStyle = '#3c4a56'; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = 'rgba(255,255,255,0.08)'; c.lineWidth = 1;
      for (var i = 0; i < 128; i += 8) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i, 128); c.moveTo(0, i); c.lineTo(128, i); c.stroke(); }
      for (i = 0; i < 12; i++) {
        var x = 18 + (i % 4) * 30, y = 14 + Math.floor(i / 4) * 40;
        c.fillStyle = ['#c8963a', '#a03a32', '#8a5a3a'][i % 3]; c.fillRect(x - 6, y, 12, 9);
        c.strokeStyle = i % 5 === 3 ? '#ffd860' : '#dfe6ea'; c.lineWidth = 3.6;
        c.beginPath(); c.moveTo(x, y + 9); c.lineTo(x, y + 14); c.arc(x + 1, y + 21, 7, -Math.PI / 2, Math.PI * 0.95); c.stroke();
      }
    });
    P('hulltown_patches', function (c) {
      paper(c, '#e8dab4', 9);
      for (var i = 0; i < 9; i++) {
        var x = 24 + (i % 3) * 40, y = 24 + Math.floor(i / 3) * 40;
        c.strokeStyle = '#4a2e1e'; c.lineWidth = 2; c.beginPath(); c.moveTo(x - 18, y - 9); c.lineTo(x + 18, y - 2); c.stroke();
        c.fillStyle = ['#1c1618', '#a03a32', '#28487a', '#2f6a4a', '#1c1618', '#7d62ac', '#c8963a', '#1c1618', '#de8092'][i];
        c.beginPath(); c.ellipse(x, y, 11, 13, 0, 0, TAU); c.fill();
        if (i === 4) skull(c, x, y - 2, 5, '#f4ecd8', '#1c1618');
        if (i === 7) pen(c, 'L', x, y + 1, 12, '#f4ecd8');
      }
    });
    P('hulltown_legs', function (c) {
      c.fillStyle = '#5a3c28'; c.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 10; i++) {
        var x = (i % 5) * 25.6, y = Math.floor(i / 5) * 64;
        c.fillStyle = '#2e1e16'; c.fillRect(x + 2, y + 2, 21.6, 60);
        c.fillStyle = ['#c08a54', '#a87246', '#d8d0c0', '#c8443a', '#b08050', '#8a5a36', '#c8963a', '#a87246', '#35899e', '#c08a54'][i];
        c.beginPath(); c.moveTo(x + 6, y + 14); c.lineTo(x + 20, y + 14); c.lineTo(x + 15, y + 54); c.lineTo(x + 11, y + 54); c.fill();
        c.fillStyle = '#6a4a30'; c.fillRect(x + 4, y + 10, 18, 7);
        c.fillStyle = '#f0e2be'; c.fillRect(x + 7, y + 55, 12, 6);
        c.fillStyle = '#4a2e1e'; c.font = 'bold 6px Georgia, serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText(['LEFT', 'LEFT', 'RIGHT', 'LEFT', '???', 'LEFT', 'GOLD', 'LEFT', 'SPARE', 'LEFT'][i], x + 13, y + 58.5);
      }
    });
    P('hulltown_bottles', function (c) {
      boards(c, 3, '#3a3a44');
      for (var i = 0; i < 6; i++) {
        var x = 34 + (i % 2) * 62, y = Math.floor(i / 2) * 42.6 + 22;
        c.fillStyle = 'rgba(180,235,215,0.55)';
        c.beginPath(); c.ellipse(x - 4, y, 21, 12, 0, 0, TAU); c.fill(); c.fillRect(x + 13, y - 4, 10, 8);
        c.fillStyle = '#a8784a'; c.fillRect(x + 22, y - 3.5, 5, 7);
        c.fillStyle = '#2f86a8'; c.beginPath(); c.ellipse(x - 4, y + 5, 18, 5, 0, 0, TAU); c.fill();
        c.fillStyle = ['#a03a32', '#28487a', '#2f6a4a', '#1c1618', '#c8963a', '#7d62ac'][i];
        c.beginPath(); c.moveTo(x - 15, y + 1); c.lineTo(x + 8, y + 1); c.lineTo(x + 4, y + 6); c.lineTo(x - 13, y + 6); c.fill();
        c.fillStyle = '#fbf3dc'; c.fillRect(x - 12, y - 8, 6, 8); c.fillRect(x - 5, y - 9, 6, 9); c.fillRect(x + 2, y - 7, 4, 7);
        c.strokeStyle = 'rgba(255,255,255,0.8)'; c.lineWidth = 1.6; c.beginPath(); c.arc(x - 4, y, 17, -2.6, -1.7); c.stroke();
      }
    });
    P('hulltown_coils', function (c) {
      boards(c, 2, '#4a3426');
      for (var i = 0; i < 6; i++) {
        var x = 22 + (i % 3) * 42, y = 32 + Math.floor(i / 3) * 64;
        for (var k = 0; k < 4; k++) {
          c.strokeStyle = k % 2 ? '#b8965e' : '#dcc08a'; c.lineWidth = 4.4;
          c.beginPath(); c.arc(x, y, 18 - k * 4.2, 0, TAU); c.stroke();
        }
      }
    });
    P('hulltown_flash0', function (c) {
      paper(c, '#efe2c0', 3);
      // an anchor
      c.strokeStyle = '#28487a'; c.lineWidth = 4;
      c.beginPath(); c.arc(30, 16, 5, 0, TAU); c.moveTo(30, 21); c.lineTo(30, 52); c.moveTo(20, 28); c.lineTo(40, 28);
      c.moveTo(16, 42); c.quadraticCurveTo(18, 54, 30, 54); c.quadraticCurveTo(42, 54, 44, 42); c.stroke();
      // a heart for somebody
      c.fillStyle = '#c8302a'; c.beginPath(); c.moveTo(94, 56); c.bezierCurveTo(62, 32, 76, 8, 94, 24); c.bezierCurveTo(112, 8, 126, 32, 94, 56); c.fill();
      c.fillStyle = '#f4e8c6'; c.fillRect(70, 28, 48, 12); pen(c, 'MUM', 94, 34.5, 10, '#4a2e1e');
      // a swallow, a kraken, no name
      c.fillStyle = '#28487a'; c.beginPath(); c.moveTo(10, 84); c.quadraticCurveTo(28, 70, 34, 86); c.quadraticCurveTo(46, 72, 60, 78);
      c.quadraticCurveTo(46, 84, 42, 94); c.lineTo(48, 108); c.lineTo(37, 100); c.lineTo(26, 108); c.lineTo(30, 94); c.fill();
      skull(c, 94, 82, 13, '#3a3034', '#efe2c0');
      pen(c, 'NO REFUNDS', 64, 119, 11, '#a03a32');
    });
    P('hulltown_flash1', function (c) {
      paper(c, '#f0e4c4', 8);
      pen(c, 'SPELLING', 64, 15, 13, '#28487a'); pen(c, 'EXTRA', 64, 30, 13, '#28487a');
      c.strokeStyle = '#2f6a4a'; c.lineWidth = 5;
      c.beginPath(); c.moveTo(12, 66); c.bezierCurveTo(30, 40, 44, 92, 62, 62); c.bezierCurveTo(76, 40, 90, 90, 112, 56); c.stroke();
      c.fillStyle = '#2f6a4a'; c.beginPath(); c.arc(114, 54, 7, 0, TAU); c.fill();
      c.fillStyle = '#c8302a'; c.fillRect(120, 52, 7, 2);
      c.fillStyle = '#c8302a'; c.beginPath(); c.arc(34, 104, 13, 0, TAU); c.fill();
      c.fillStyle = '#f0e4c4'; pen(c, 'THIS', 34, 100, 8, '#f0e4c4'); pen(c, 'SPOT', 34, 109, 8, '#f0e4c4');
      c.fillStyle = '#1c1618'; c.beginPath(); c.arc(92, 102, 15, 0, TAU); c.fill();
      pen(c, 'NOT', 92, 97, 8, '#f0e4c4'); pen(c, 'THIS ONE', 92, 106, 6.4, '#f0e4c4');
    });
    P('hulltown_portrait', function (c) {
      var g = c.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, '#3a4a4a'); g.addColorStop(1, '#241a18'); c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      c.fillStyle = '#8e2f28'; c.beginPath(); c.moveTo(22, 128); c.lineTo(38, 84); c.lineTo(90, 84); c.lineTo(106, 128); c.fill();
      c.fillStyle = '#e8c060'; c.fillRect(30, 90, 12, 5); c.fillRect(86, 90, 12, 5);
      for (var i = 0; i < 4; i++) { c.beginPath(); c.arc(64, 94 + i * 9, 2, 0, TAU); c.fill(); }
      c.fillStyle = '#e8d9b8'; c.fillRect(47, 40, 34, 40);
      c.fillStyle = '#f0ece0'; c.fillRect(45, 62, 38, 22); c.fillRect(50, 80, 28, 10);
      c.fillStyle = '#1c1618'; c.beginPath(); c.moveTo(20, 42); c.quadraticCurveTo(64, 8, 108, 42); c.quadraticCurveTo(64, 34, 20, 42); c.fill();
      c.fillRect(38, 26, 52, 14); c.strokeStyle = '#e8c060'; c.lineWidth = 2; c.beginPath(); c.moveTo(24, 41); c.quadraticCurveTo(64, 32, 104, 41); c.stroke();
      c.fillStyle = '#1c1618'; c.beginPath(); c.ellipse(72, 52, 7, 6, 0, 0, TAU); c.fill(); c.fillRect(47, 47, 34, 2);
      pen(c, 'STILL DEAD', 64, 121, 9, '#e8c060');
    });
    P('hulltown_chart', function (c) {
      paper(c, '#fbf6e6', 4);
      pen(c, 'I', 64, 20, 30, '#1c1618'); pen(c, 'S P Y', 64, 47, 21, '#1c1618'); pen(c, 'W I T H M Y', 64, 68, 15, '#1c1618');
      pen(c, 'O N E  G O O D', 64, 85, 12, '#1c1618'); pen(c, 'L I T T L E  E Y E', 64, 99, 9, '#1c1618'); pen(c, 'AND THE OTHER ONE IS GLASS', 64, 112, 6, '#1c1618');
    });
    var wanted = function (what, crime, sum, seed) {
      return function (c) {
        paper(c, '#e4d2a2', seed);
        pen(c, 'WANTED', 64, 16, 24, '#4a2214');
        c.fillStyle = 'rgba(90,50,20,0.25)'; c.fillRect(24, 30, 80, 58);
        what(c);
        pen(c, crime, 64, 98, 9.4, '#4a2214'); pen(c, sum, 64, 115, 13, '#a03a32');
      };
    };
    P('hulltown_wanted0', wanted(function (c) {          // a monkey king's courtier
      c.fillStyle = '#6a4630'; c.beginPath(); c.arc(64, 58, 19, 0, TAU); c.fill(); c.fillRect(38, 52, 9, 13); c.fillRect(81, 52, 9, 13);
      c.fillStyle = '#d8a878'; c.beginPath(); c.arc(64, 63, 12, 0, TAU); c.fill();
      c.fillStyle = '#1c1618'; c.fillRect(56, 56, 4, 5); c.fillRect(68, 56, 4, 5);
      c.fillStyle = '#ffd040'; c.beginPath(); c.moveTo(50, 42); c.lineTo(52, 31); c.lineTo(59, 38); c.lineTo(64, 30); c.lineTo(69, 38); c.lineTo(76, 31); c.lineTo(78, 42); c.fill();
    }, 'ROBBING EVERYBODY', '6 BANANAS', 11));
    P('hulltown_wanted1', wanted(function (c) {          // eight arms
      c.fillStyle = '#7a3a6a'; c.beginPath(); c.arc(64, 50, 16, 0, TAU); c.fill();
      c.strokeStyle = '#7a3a6a'; c.lineWidth = 6;
      for (var i = 0; i < 6; i++) { c.beginPath(); c.moveTo(52 + i * 5, 62); c.quadraticCurveTo(36 + i * 12, 74, 30 + i * 14, 86 - (i % 2) * 8); c.stroke(); }
      c.fillStyle = '#fff'; c.beginPath(); c.arc(58, 48, 4, 0, TAU); c.arc(70, 48, 4, 0, TAU); c.fill();
      c.fillStyle = '#1c1618'; c.beginPath(); c.arc(58, 49, 2, 0, TAU); c.arc(70, 49, 2, 0, TAU); c.fill();
    }, '8 COUNTS OF HANDLING', '800 GOLD', 12));
    P('hulltown_wanted2', wanted(function (c) {          // a very large lizard
      c.fillStyle = '#4e6e34'; c.fillRect(44, 40, 34, 22); c.fillRect(66, 46, 26, 9); c.fillRect(66, 57, 22, 6); c.fillRect(38, 56, 24, 30);
      c.fillStyle = '#fff'; for (var i = 0; i < 5; i++) c.fillRect(69 + i * 4.4, 55, 2.4, 4);
      c.fillStyle = '#ffd23a'; c.fillRect(66, 43, 5, 4);
    }, 'EATING THE JURY', '2000 GOLD', 13));
    P('hulltown_wanted3', wanted(function (c) {          // whoever drew this
      c.strokeStyle = '#4a2214'; c.lineWidth = 3;
      c.beginPath(); c.arc(64, 50, 13, 0, TAU); c.moveTo(64, 63); c.lineTo(64, 78); c.moveTo(50, 70); c.lineTo(78, 70); c.moveTo(64, 78); c.lineTo(54, 87); c.moveTo(64, 78); c.lineTo(74, 87); c.stroke();
      pen(c, '?', 64, 51, 16, '#4a2214');
    }, 'DRAWING ON THIS POSTER', '1 GOLD', 14));
    P('hulltown_prices', function (c) {
      c.fillStyle = '#223039'; c.fillRect(0, 0, 128, 128);
      pen(c, "TODAY'S ROPE", 64, 14, 13, '#ffe09a');
      [['OLD', '2'], ['NEW', '5'], ['TOO SHORT', '1'], ['FOR SWINGING', '9'], ['FOR HANGING', 'SEE COURT'], ['MONEY FOR', 'SOLD OUT']].forEach(function (row, i) {
        c.font = '10px Georgia, serif'; c.fillStyle = '#e6eee8'; c.textBaseline = 'middle';
        c.textAlign = 'left'; c.fillText(row[0], 8, 33 + i * 16); c.textAlign = 'right'; c.fillText(row[1], 120, 33 + i * 16);
      });
    });
    P('hulltown_rules', function (c) {
      paper(c, '#efe2c0', 6);
      pen(c, 'COURT RULES', 64, 15, 13, '#8e2f28');
      ['1. All rise.', '2. (Those with legs.)', '3. No parrots on oath.', '4. The judge is right.', '5. Bribes: use the slot.', '6. Guilty until rich.'].forEach(function (s, i) {
        c.font = '10.4px Georgia, serif'; c.fillStyle = '#3a2418'; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText(s, 9, 34 + i * 16);
      });
    });
    P('hulltown_menu', function (c) {
      c.fillStyle = '#223039'; c.fillRect(0, 0, 128, 128);
      pen(c, 'BILL OF FARE', 64, 14, 14, '#ffe09a');
      ['Grog ........... 1', 'More grog ...... 1', 'Soup (falls up). 3', 'Upside-down cake 2', 'Chair, spare ... 4', 'Mind your head  0'].forEach(function (s, i) {
        c.font = '10.6px Georgia, serif'; c.fillStyle = '#e6eee8'; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText(s, 10, 34 + i * 16);
      });
    });
    P('hulltown_sail', function (c) {
      c.fillStyle = 'rgba(120,96,60,0.35)';
      for (var i = 1; i < 8; i++) c.fillRect(i * 16 - 1, 0, 2, 128);
      [[14, 18, 26, 22, '#c8443a'], [74, 60, 32, 26, '#35899e'], [34, 84, 22, 26, '#eead44'], [92, 12, 20, 24, '#87949e']].forEach(function (p) {
        c.fillStyle = p[4]; c.globalAlpha = 0.8; c.fillRect(p[0], p[1], p[2], p[3]); c.globalAlpha = 1;
        c.setLineDash([4, 3]); c.strokeStyle = '#4a3426'; c.lineWidth = 1.6; c.strokeRect(p[0] - 1.5, p[1] - 1.5, p[2] + 3, p[3] + 3); c.setLineDash([]);
      });
      skull(c, 62, 40, 13, 'rgba(40,30,34,0.85)', '#efe2c0');
    });
    P('hulltown_bench', function (c) {
      c.fillStyle = '#6e1f1c'; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = '#f0bc46'; c.lineWidth = 6; c.strokeRect(7, 7, 114, 114); c.lineWidth = 2; c.strokeRect(15, 15, 98, 98);
      skull(c, 64, 46, 19, '#fff4da', '#4a1512');
      c.strokeStyle = '#f0bc46'; c.lineWidth = 5; c.beginPath(); c.moveTo(30, 34); c.lineTo(98, 84); c.moveTo(98, 34); c.lineTo(30, 84); c.globalCompositeOperation = 'destination-over'; c.stroke(); c.globalCompositeOperation = 'source-over';
      pen(c, 'JUSTICE', 64, 97, 16, '#f0bc46'); pen(c, '(APPROX.)', 64, 110, 9, '#f0bc46');
    });
    P('hulltown_rug', function (c) {
      c.fillStyle = '#8e2f28'; c.fillRect(0, 0, 128, 128);
      [['#f0bc46', 6, 5], ['#28487a', 16, 9], ['#f0e2be', 28, 3]].forEach(function (b) { c.strokeStyle = b[0]; c.lineWidth = b[2]; c.strokeRect(b[1], b[1], 128 - 2 * b[1], 128 - 2 * b[1]); });
      c.fillStyle = '#f0bc46'; c.beginPath(); c.moveTo(64, 38); c.lineTo(90, 64); c.lineTo(64, 90); c.lineTo(38, 64); c.fill();
      c.fillStyle = '#28487a'; c.beginPath(); c.moveTo(64, 50); c.lineTo(78, 64); c.lineTo(64, 78); c.lineTo(50, 64); c.fill();
    });
    P('hulltown_brick', function (c) {
      c.strokeStyle = 'rgba(40,20,16,0.55)'; c.lineWidth = 3;
      for (var j = 0; j < 8; j++) {
        c.beginPath(); c.moveTo(0, j * 16); c.lineTo(128, j * 16); c.stroke();
        for (var i = 0; i < 5; i++) { var x = i * 32 + (j % 2) * 16; c.beginPath(); c.moveTo(x, j * 16); c.lineTo(x, j * 16 + 16); c.stroke(); }
      }
    });
    P('hulltown_gunplan', function (c) {
      paper(c, '#dfe6e4', 7);
      c.strokeStyle = '#28487a'; c.lineWidth = 2.4;
      c.beginPath(); c.moveTo(18, 52); c.lineTo(104, 44); c.lineTo(104, 40); c.lineTo(112, 40); c.lineTo(112, 74); c.lineTo(104, 74); c.lineTo(104, 70); c.lineTo(18, 80); c.quadraticCurveTo(6, 66, 18, 52); c.stroke();
      c.setLineDash([5, 3]); c.beginPath(); c.moveTo(4, 57 + 4); c.lineTo(122, 57); c.stroke(); c.setLineDash([]);
      pen(c, 'THIS END LOUD', 74, 96, 10, '#28487a'); pen(c, 'No. 42', 26, 18, 12, '#28487a');
    });
    P('hulltown_clock', function (c) {
      c.fillStyle = '#f6f0dc'; c.beginPath(); c.arc(64, 64, 60, 0, TAU); c.fill();
      c.strokeStyle = '#4a3324'; c.lineWidth = 5; c.beginPath(); c.arc(64, 64, 58, 0, TAU); c.stroke();
      for (var i = 0; i < 12; i++) { var a = i * TAU / 12; c.lineWidth = i % 3 ? 3 : 6; c.beginPath(); c.moveTo(64 + Math.sin(a) * 46, 64 - Math.cos(a) * 46); c.lineTo(64 + Math.sin(a) * 54, 64 - Math.cos(a) * 54); c.stroke(); }
      pen(c, 'HIGH', 64, 34, 10, '#28487a'); pen(c, 'LOW', 64, 96, 10, '#28487a');
      c.lineWidth = 5; c.beginPath(); c.moveTo(64, 64); c.lineTo(92, 46); c.stroke();
    });
    P('hulltown_crest', function (c) {
      c.fillStyle = '#f0bc46'; c.fillRect(0, 0, 128, 128); c.fillStyle = '#26343e'; c.fillRect(8, 8, 112, 112);
      pen(c, 'SALVAGED', 64, 28, 17, '#ffe09a'); skull(c, 64, 62, 15, '#fff4da', '#26343e'); pen(c, 'WITH LOVE', 64, 105, 15, '#ffe09a');
    });
  }

  /* The hanging signs over Keel Alley: a picture each, for those who cannot
     read (and most of the lawyers can't). */
  if (T && T.registerPainter) {
    var board = function (draw) {
      return function (c) {
        c.fillStyle = '#26343e'; c.fillRect(0, 0, 128, 128);
        c.strokeStyle = '#ffb63e'; c.lineWidth = 5; c.strokeRect(6, 6, 116, 116);
        c.lineCap = 'round'; c.lineJoin = 'round';
        draw(c);
      };
    };
    T.registerPainter('hulltown_sign_ink', board(function (c) {
      c.fillStyle = '#e8c49a'; c.beginPath(); c.moveTo(24, 78); c.quadraticCurveTo(40, 40, 70, 48); c.quadraticCurveTo(98, 52, 106, 78); c.lineTo(104, 100); c.lineTo(26, 100); c.fill();
      c.strokeStyle = '#28487a'; c.lineWidth = 5; c.beginPath(); c.arc(62, 62, 4, 0, TAU); c.moveTo(62, 67); c.lineTo(62, 88); c.moveTo(50, 80); c.quadraticCurveTo(62, 96, 74, 80); c.stroke();
      c.strokeStyle = '#dfe6ea'; c.lineWidth = 4; c.beginPath(); c.moveTo(108, 22); c.lineTo(72, 58); c.stroke();
    }));
    T.registerPainter('hulltown_sign_wig', board(function (c) {
      c.fillStyle = '#f4f0e6'; c.beginPath(); c.arc(64, 48, 27, 0, TAU); c.fill();
      for (var k = 0; k < 6; k++) { c.beginPath(); c.arc(38 + (k % 2) * 52, 58 + Math.floor(k / 2) * 14, 10, 0, TAU); c.fill(); }
      c.fillStyle = '#368660'; c.beginPath(); c.arc(64, 64, 18, 0, TAU); c.fill();
      c.fillStyle = '#ffb63e'; c.beginPath(); c.moveTo(56, 68); c.lineTo(72, 68); c.lineTo(64, 92); c.fill();
      c.fillStyle = '#1b1820'; c.beginPath(); c.arc(56, 60, 6.5, 0, TAU); c.fill(); c.fillStyle = '#ffffff'; c.beginPath(); c.arc(73, 60, 5, 0, TAU); c.fill();
      c.fillStyle = '#1b1820'; c.beginPath(); c.arc(74, 60, 2.2, 0, TAU); c.fill();
    }));
    T.registerPainter('hulltown_sign_will', board(function (c) {
      c.fillStyle = '#efe2c0'; c.fillRect(34, 28, 56, 72); c.strokeStyle = '#6a4a2e'; c.lineWidth = 2.4;
      for (var k = 0; k < 6; k++) { c.beginPath(); c.moveTo(42, 40 + k * 8); c.lineTo(k === 5 ? 60 : 82, 40 + k * 8); c.stroke(); }
      c.fillStyle = '#a03a32'; c.beginPath(); c.arc(76, 92, 9, 0, TAU); c.fill();
      c.strokeStyle = '#f4f0e6'; c.lineWidth = 6; c.beginPath(); c.moveTo(108, 20); c.quadraticCurveTo(84, 40, 72, 78); c.stroke();
    }));
    T.registerPainter('hulltown_sign_eye', board(function (c) {
      c.fillStyle = '#f8f2e2'; c.beginPath(); c.moveTo(16, 64); c.quadraticCurveTo(64, 20, 112, 64); c.quadraticCurveTo(64, 108, 16, 64); c.fill();
      c.fillStyle = '#35899e'; c.beginPath(); c.arc(64, 64, 19, 0, TAU); c.fill(); c.fillStyle = '#1b1820'; c.beginPath(); c.arc(64, 64, 9, 0, TAU); c.fill();
      c.fillStyle = '#ffffff'; c.beginPath(); c.arc(70, 58, 4, 0, TAU); c.fill();
      c.strokeStyle = '#ffb63e'; c.lineWidth = 6; c.beginPath(); c.arc(64, 64, 30, 0, TAU); c.moveTo(94, 64); c.lineTo(116, 92); c.stroke();
    }));
    T.registerPainter('hulltown_sign_rope', board(function (c) {
      for (var k = 0; k < 4; k++) { c.strokeStyle = k % 2 ? '#a8844e' : '#dcc08a'; c.lineWidth = 10; c.beginPath(); c.arc(60, 68, 38 - k * 9.6, 0, TAU); c.stroke(); }
      c.strokeStyle = '#dcc08a'; c.lineWidth = 10; c.beginPath(); c.moveTo(96, 60); c.lineTo(108, 22); c.stroke();
    }));
    T.registerPainter('hulltown_sign_beer', board(function (c) {
      c.fillStyle = '#d89a2a'; c.fillRect(36, 34, 44, 60); c.strokeStyle = '#d89a2a'; c.lineWidth = 9; c.beginPath(); c.arc(82, 62, 15, -1.3, 1.3); c.stroke();
      c.fillStyle = '#fbf6e8'; c.fillRect(32, 86, 52, 14); c.beginPath(); c.arc(42, 100, 9, 0, TAU); c.arc(58, 102, 10, 0, TAU); c.arc(74, 100, 9, 0, TAU); c.fill();
      c.fillStyle = 'rgba(255,255,255,0.35)'; c.fillRect(44, 40, 6, 42);
    }));
    T.registerPainter('hulltown_sign_gun', board(function (c) {
      c.fillStyle = '#8a929c'; c.save(); c.translate(64, 60); c.rotate(-0.3); c.fillRect(-44, -12, 80, 24); c.fillRect(34, -16, 12, 32); c.beginPath(); c.arc(-46, 0, 9, 0, TAU); c.fill(); c.restore();
      c.fillStyle = '#8a4a34'; c.beginPath(); c.arc(48, 88, 16, 0, TAU); c.fill(); c.fillStyle = '#26343e'; c.beginPath(); c.arc(48, 88, 6, 0, TAU); c.fill();
      c.fillStyle = '#ffb63e'; c.beginPath(); c.arc(108, 36, 8, 0, TAU); c.fill();
    }));
    T.registerPainter('hulltown_sign_bottle', board(function (c) {
      c.fillStyle = 'rgba(170,235,215,0.85)'; c.beginPath(); c.ellipse(56, 66, 40, 25, 0, 0, TAU); c.fill(); c.fillRect(88, 58, 18, 16);
      c.fillStyle = '#a8784a'; c.fillRect(104, 60, 9, 12); c.fillStyle = '#2f86a8'; c.beginPath(); c.ellipse(56, 78, 33, 10, 0, 0, TAU); c.fill();
      c.fillStyle = '#a03a32'; c.beginPath(); c.moveTo(34, 68); c.lineTo(80, 68); c.lineTo(72, 80); c.lineTo(40, 80); c.fill();
      c.fillStyle = '#fbf3dc'; c.fillRect(40, 48, 11, 18); c.fillRect(53, 45, 11, 21); c.fillRect(66, 50, 8, 16);
    }));
    T.registerPainter('hulltown_sign_leg', board(function (c) {
      c.fillStyle = '#c08a54'; c.beginPath(); c.moveTo(46, 42); c.lineTo(82, 42); c.lineTo(70, 106); c.lineTo(58, 106); c.fill();
      c.fillStyle = '#8a4a34'; c.fillRect(40, 26, 48, 18); c.fillStyle = '#ffb63e'; c.fillRect(40, 36, 48, 5); c.fillRect(56, 100, 16, 8);
    }));
    T.registerPainter('hulltown_lottery', function (c) {
      c.fillStyle = '#efe2c0'; c.fillRect(0, 0, 128, 128); c.fillStyle = '#a03a32'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.font = 'bold 26px Georgia, serif'; c.fillText('LOTTERY', 64, 34); c.font = 'bold 19px Georgia, serif'; c.fillStyle = '#3a2418'; c.fillText('1 IN 4 WINS', 64, 66); c.fillText('(NOT YOU)', 64, 96);
    });
  }

  // ------------------------------------------------- stone, water and weather
  if (T && T.registerPainter) {
    /* A big wet stone: lit along its top, worn at the corners, a crack, the
       weed creeping up from the bottom of it. */
    [0, 1, 2].forEach(function (v) {
      T.registerPainter('hulltown_stone' + v, function (c) {
        var r = dice(900 + v * 71), i, g = c.createLinearGradient(0, 0, 0, 128);
        g.addColorStop(0, 'rgba(235,245,255,0.24)'); g.addColorStop(0.16, 'rgba(235,245,255,0.05)'); g.addColorStop(0.72, 'rgba(8,16,24,0.02)'); g.addColorStop(1, 'rgba(8,16,24,0.34)');
        c.fillStyle = g; c.fillRect(0, 0, 128, 128);
        for (i = 0; i < 46; i++) {
          c.fillStyle = r() > 0.5 ? 'rgba(230,240,250,' + (0.03 + r() * 0.07).toFixed(3) + ')' : 'rgba(6,12,20,' + (0.04 + r() * 0.10).toFixed(3) + ')';
          c.beginPath(); c.ellipse(r() * 128, r() * 128, 3 + r() * 13, 2 + r() * 6, r() * 3, 0, TAU); c.fill();
        }
        c.strokeStyle = 'rgba(6,12,20,0.5)'; c.lineWidth = 1.8; c.beginPath();
        var x = 18 + r() * 84, y = 0; c.moveTo(x, y);
        for (i = 0; i < 6; i++) { x += (r() - 0.5) * 26; y += 7 + r() * 11; c.lineTo(x, y); }
        c.stroke();
        for (i = 0; i < 26; i++) {
          var h = 4 + r() * r() * 34;
          c.fillStyle = ['rgba(70,150,96,0.42)', 'rgba(46,120,92,0.46)', 'rgba(104,170,92,0.30)'][i % 3];
          c.fillRect(i * 5 + r() * 2, 128 - h, 3 + r() * 3, h);
        }
        c.fillStyle = 'rgba(240,250,255,0.22)'; c.fillRect(2, 2, 124, 3);
        c.fillStyle = 'rgba(4,10,16,0.42)'; c.fillRect(0, 124, 128, 4); c.fillRect(0, 0, 2.5, 128); c.fillRect(125.5, 0, 2.5, 128);
      });
    });
    /* A puddle: the evening sky lying in it, a lamp's gleam, a bright lip. */
    [0, 1, 2].forEach(function (v) {
      T.registerPainter('hulltown_puddle' + v, function (c) {
        var r = dice(50 + v * 37), n = 22, pts = [], i, a;
        for (i = 0; i < n; i++) { a = i / n * TAU; var q = 44 + Math.sin(a * 2 + v) * 8 + Math.sin(a * 3 + v * 2) * 6 + r() * 5; pts.push([64 + Math.cos(a) * q * 1.18, 64 + Math.sin(a) * q * 0.86]); }
        var blob = function (k) { c.beginPath(); for (i = 0; i <= n; i++) { var p = pts[i % n], p2 = pts[(i + 1) % n], m = [(p[0] + p2[0]) / 2, (p[1] + p2[1]) / 2]; var f = function (w) { return 64 + (w - 64) * k; }; if (!i) c.moveTo(f(m[0]), f(m[1])); else c.quadraticCurveTo(f(p[0]), f(p[1]), f(m[0]), f(m[1])); } c.closePath(); };
        blob(1); c.fillStyle = 'rgba(14,30,48,0.34)'; c.fill();
        var g = c.createLinearGradient(0, 20, 0, 108); g.addColorStop(0, 'rgba(74,140,172,0.62)'); g.addColorStop(0.5, 'rgba(34,84,118,0.62)'); g.addColorStop(1, 'rgba(20,52,86,0.66)');
        blob(0.93); c.fillStyle = g; c.fill();
        c.save(); blob(0.9); c.clip();
        c.fillStyle = 'rgba(255,206,128,0.50)'; c.beginPath(); c.ellipse(74 - v * 14, 58 + v * 7, 15, 5, -0.2, 0, TAU); c.fill();
        c.fillStyle = 'rgba(255,236,190,0.72)'; c.beginPath(); c.ellipse(74 - v * 14, 57 + v * 7, 7, 2.2, -0.2, 0, TAU); c.fill();
        c.strokeStyle = 'rgba(214,240,255,0.34)'; c.lineWidth = 1.6;
        for (i = 0; i < 4; i++) { c.beginPath(); c.moveTo(18 + r() * 24, 38 + i * 15); c.quadraticCurveTo(64, 34 + i * 15 + r() * 8, 92 + r() * 20, 38 + i * 15); c.stroke(); }
        c.restore();
        blob(0.97); c.strokeStyle = 'rgba(206,236,250,0.40)'; c.lineWidth = 1.8; c.stroke();
      });
    });
    /* A bank of mist, and sheet lightning behind a bank of cloud. */
    T.registerPainter('hulltown_mist', function (c) {
      var r = dice(5);
      for (var i = 0; i < 34; i++) {
        var x = 16 + r() * 96, y = 46 + r() * 52, q = 10 + r() * 20, a = 0.10 * (1 - Math.abs(x - 64) / 64), g = c.createRadialGradient(x, y, 0, x, y, q);
        g.addColorStop(0, 'rgba(190,222,234,' + a.toFixed(3) + ')'); g.addColorStop(1, 'rgba(190,222,234,0)');
        c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      }
    });
    T.registerPainter('hulltown_storm', function (c) {
      var g = c.createRadialGradient(64, 92, 2, 64, 92, 62), r = dice(12), i;
      g.addColorStop(0, 'rgba(236,244,255,0.95)'); g.addColorStop(0.35, 'rgba(160,200,255,0.50)'); g.addColorStop(1, 'rgba(110,150,230,0)');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      for (i = 0; i < 15; i++) { c.fillStyle = 'rgba(20,38,70,0.42)'; c.beginPath(); c.ellipse(r() * 128, 62 + r() * 44, 14 + r() * 18, 4 + r() * 6, 0, 0, TAU); c.fill(); }
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, rgb = Rigs.rgb;
    var players = function (ctx) { return ctx && ctx.players ? ctx.players() : []; };
    var near = function (ctx, p, r) {
      var v = ctx && ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[1] - p[1], v.eye[2] - p[2]) < r);
    };
    var nearest = function (ctx, p, r) {
      var best = null, bd = r;
      players(ctx).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - p[0], (pl.pos[1] - p[1]) * 2, pl.pos[2] - p[2]);
        if (d < bd) { bd = d; best = pl; }
      });
      return best;
    };
    var wrap = function (a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; };
    var person = function (pen, f, o) { var M = global.Mannequin; return M && o ? M.draw(pen, f, o) : null; };
    var dress = function (look) {
      var o = {}, F = global.PBFolk;
      for (var k in look) if (look.hasOwnProperty(k)) o[k] = look[k];
      if (typeof o.hat === 'string' && F && F.HATS[o.hat]) o.hat = F.HATS[o.hat];
      return o;
    };
    /* Straight to the renderer, for the many small things that need no frame. */
    var put = function (pen, kind, x, y, z, sx, sy, sz, colour, a, m, rx, ry, rz, dec) {
      pen.r.pushRaw(kind, x, y, z, rx || 0, ry || 0, rz || 0, sx, sy, sz, rgb(colour), a === undefined ? 1 : a, 0, m || 0, 0,
                    dec && T ? T.decal(dec) : null, false);
      pen.count++;
    };

    /* Where the Black Spot's bearer is, if it is out (worked out once a frame). */
    var bearer = { t: -1, p: null };
    var spotAt = function (ctx, t) {
      if (bearer.t === t) return bearer.p;
      bearer.t = t; bearer.p = null;
      if (SPOT && SPOT.who) {
        var all = players(ctx);
        for (var i = 0; i < all.length; i++) if (String(all[i].id) === String(SPOT.who)) bearer.p = all[i].pos;
      }
      return bearer.p;
    };

    // --------------------------------------------------------- lights and sky
    /* Every hanging lantern in town, swinging on its hook, each on a beat of
       its own under one slow breath of wind; far ones are a spark.  They
       burn violet round whoever has the Black Spot. */
    var LAMP = [{ g: '#ffcf7a', c: '#34302e', s: 1 }, { g: '#4dffb0', c: '#2c3a36', s: 0.9 }, { g: '#ff6a58', c: '#3a2628', s: 1 }, { g: '#ffd98a', c: '#a8782c', s: 1.7 }];
    Rigs.register('hulltown_lanterns', function (spec, ctx) {
      var H = spec.hooks || [];
      return {
        radius: spec.r || 60,
        draw: function (pen, t) {
          var wind = 0.6 + 0.4 * Math.sin(t * 0.23) + 0.25 * Math.sin(t * 0.61), sp = spotAt(ctx, t);
          for (var i = 0; i < H.length; i++) {
            var h = H[i], L = LAMP[h[4]] || LAMP[0], d = pen.away(h), g = L.g;
            if (d > 460) continue;
            if (sp) {
              var q = Math.hypot(h[0] - sp[0], (h[1] - sp[1]) * 1.3, h[2] - sp[2]);
              if (q < 25) g = q < 19 || Math.sin(t * 23 + i * 5) > 0 ? '#a04cff' : L.g;
            }
            if (d > 120) {
              put(pen, 'box', h[0], h[1] - h[3] - 0.75 * L.s, h[2], 0.8 * L.s, 1.0 * L.s, 0.8 * L.s, g, 1, 2);
              continue;
            }
            var ph = h[0] * 0.71 + h[2] * 1.31, len = h[3] + 0.7;
            var w = 1.5 / Math.sqrt(0.5 + len * 0.5);
            var f = child(frame(h, 0, 1), [0, 0, 0], Math.sin(t * w + ph) * 0.085 * wind, 0, Math.sin(t * w * 0.83 + ph * 1.7) * 0.07 * wind);
            pen.part(f, 'box', [0, -h[3] / 2, 0], [0.09, h[3], 0.09], '#2c2a2c');
            pen.part(f, 'cone', [0, -h[3] - 0.1 * L.s, 0], [1.05 * L.s, 0.42 * L.s, 1.05 * L.s], L.c, { m: 'metal' });
            pen.part(f, 'box', [0, -h[3] - 0.76 * L.s, 0], [0.62 * L.s, 0.92 * L.s, 0.62 * L.s], g, { m: 'neon' });
            if (g !== L.g) pen.part(f, 'sph', [0, -h[3] - 0.76 * L.s, 0], [2.6, 2.6, 2.6], '#8a3aff', { m: 'neon', a: 0.16 });
            pen.part(f, 'box', [0, -h[3] - 1.28 * L.s, 0], [0.86 * L.s, 0.16 * L.s, 0.86 * L.s], L.c, { m: 'metal' });
            if (d < 50) {
              for (var k = 0; k < 4; k++) {
                pen.part(f, 'box', [(k % 2 ? 0.33 : -0.33) * L.s, -h[3] - 0.76 * L.s, (k > 1 ? 0.33 : -0.33) * L.s], [0.08, 0.96 * L.s, 0.08], L.c);
              }
            }
          }
        }
      };
    });

    /* The sky over the bay: the stars coming out, the moon up over the
       harbour mouth with its path on the water, and now and then a star
       that falls.  All of it goes with the eye, as a sky does. */
    Rigs.register('hulltown_sky', function (spec) {
      var D = spec.dir || [0.28, 0.44, 0.85], n = Math.hypot(D[0], D[1], D[2]);
      D = [D[0] / n, D[1] / n, D[2] / n];
      var stars = [];
      for (var i = 0; i < 150; i++) {
        var a = hash(i * 1.37) * TAU, e = 0.06 + Math.pow(hash(i * 2.91), 1.3) * 1.35;
        var v = [Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)];
        if (v[0] * D[0] + v[1] * D[1] + v[2] * D[2] > 0.985) continue;
        stars.push([v[0], v[1], v[2], 0.55 + hash(i * 5.1) * 1.2, hash(i * 7.7) * TAU, i % 9 === 0 ? '#ffe2b8' : i % 5 === 0 ? '#bfe0ff' : '#f4f8ff']);
      }
      return {
        radius: 4000,
        draw: function (pen, t) {
          var E = pen.eye || [0, 20, 0], R = 372;
          stars.forEach(function (s) {
            var k = s[3] * (0.72 + 0.28 * Math.sin(t * 1.7 + s[4]));
            put(pen, 'box', E[0] + s[0] * R, E[1] + s[1] * R, E[2] + s[2] * R, k, k, k, s[5], 1, 2, 0.7, s[4], 0.6);
          });
          var mx = E[0] + D[0] * R, my = E[1] + D[1] * R, mz = E[2] + D[2] * R;
          put(pen, 'sph', mx, my, mz, 32, 32, 32, '#d4d6c6', 1, 2);
          // her seas, on the side she shows us
          [[0.32, 0.22, 7], [-0.30, 0.34, 5], [-0.12, -0.30, 9], [0.42, -0.26, 4.4], [0.02, 0.05, 4]].forEach(function (c) {
            var yaw = Math.atan2(D[0], D[2]), cx = Math.cos(yaw), sx = Math.sin(yaw), q = 15.4;
            var u = c[0] * q, v = c[1] * q, w = -Math.sqrt(Math.max(0, q * q - u * u - v * v));
            put(pen, 'sph', mx + u * cx + w * sx, my + v, mz - u * sx + w * cx, c[2], c[2], c[2], '#b4b8ac', 1, 2);
          });
          put(pen, 'sph', mx + D[0] * 10, my + D[1] * 10, mz + D[2] * 10, 52, 52, 52, '#9ec4dc', 0.13, 2);
          put(pen, 'sph', mx + D[0] * 20, my + D[1] * 20, mz + D[2] * 20, 84, 84, 84, '#7fb0d0', 0.07, 2);
          // her path on the water, broken by the swell
          var hx = D[0] / Math.hypot(D[0], D[2]), hz = D[2] / Math.hypot(D[0], D[2]), yaw2 = Math.atan2(hx, hz);
          if (E[1] > 0) {
            for (var g = 0; g < 26; g++) {
              var dist = 26 + g * g * 0.42 + g * 5, wob = Math.sin(t * 0.9 + g * 2.3) * (1.5 + g * 0.16);
              var w3 = 3.2 + g * 0.62 + Math.sin(t * 1.3 + g) * 1.4;
              put(pen, 'box', E[0] + hx * dist + hz * wob, -0.92, E[2] + hz * dist - hx * wob, w3, 0.03, 1.1 + g * 0.1, '#cfe6f0',
                  0.20 + 0.10 * Math.sin(t * 1.9 + g * 1.7), 2, 0, yaw2, 0);
            }
          }
          var ph = (t % 23) / 1.1;
          if (ph < 1) {
            var k2 = Math.floor(t / 23), sa = hash(k2) * TAU, se = 0.5 + hash(k2 * 3.1) * 0.5;
            var p = [Math.sin(sa + ph * 0.3) * Math.cos(se - ph * 0.2), Math.sin(se - ph * 0.2), Math.cos(sa + ph * 0.3) * Math.cos(se - ph * 0.2)];
            var q2 = [Math.sin(sa + ph * 0.3 - 0.07) * Math.cos(se - ph * 0.2 + 0.05), Math.sin(se - ph * 0.2 + 0.05), Math.cos(sa + ph * 0.3 - 0.07) * Math.cos(se - ph * 0.2 + 0.05)];
            pen.rod([E[0] + p[0] * R, E[1] + p[1] * R, E[2] + p[2] * R], [E[0] + q2[0] * R, E[1] + q2[1] * R, E[2] + q2[2] * R], 0.9, '#ffffff', { m: 'neon', a: 1 - ph }, 'box');
          }
        }
      };
    });

    /* The lamps along the water, lying in it: a long broken gleam under
       each, drawn out toward whoever is looking. */
    Rigs.register('hulltown_gleams', function (spec) {
      var L = spec.lamps || [], y = spec.y === undefined ? -0.94 : spec.y;
      return {
        radius: spec.r || 80,
        draw: function (pen, t) {
          var E = pen.eye;
          if (!E || E[1] < y) return;
          for (var i = 0; i < L.length; i++) {
            var l = L[i], dx = E[0] - l[0], dz = E[2] - l[1], d = Math.hypot(dx, dz) || 1;
            if (d > 240) continue;
            var ux = dx / d, uz = dz / d, yaw = Math.atan2(ux, uz);
            for (var k = 0; k < 4; k++) {
              var o = 1.5 + k * 2.5 + Math.sin(t * 1.1 + i + k) * 0.3;
              if (o > d) break;
              put(pen, 'box', l[0] + ux * o + uz * Math.sin(t * 1.6 + k * 2 + i) * 0.4, y, l[1] + uz * o - ux * Math.sin(t * 1.6 + k * 2 + i) * 0.4,
                  1.5 - k * 0.14 + Math.sin(t * 2.3 + k + i * 1.3) * 0.35, 0.03, 1.5, l[2] || '#ffb860', 0.42 - k * 0.08, 2, 0, yaw, 0);
            }
          }
        }
      };
    });

    /* Light thrown up off moving water onto the beams over it. */
    Rigs.register('hulltown_caustics', function (spec) {
      var A = spec.at || [];
      return {
        radius: spec.r || 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < A.length; i++) {
            var c = A[i];
            for (var k = 0; k < 2; k++) {
              var s = c[3] * (0.9 + 0.16 * Math.sin(t * (0.5 + k * 0.17) + i));
              put(pen, 'box', c[0] + Math.sin(t * 0.31 + k * 2 + i) * 1.2, c[1] - 0.02 * k, c[2] + Math.cos(t * 0.27 + k + i) * 1.2, s, s, 0.02, '#ffffff',
                  -1, 2, Math.PI / 2, 0, t * (k ? 0.05 : -0.07) + i, 'hulltown_caustic');
            }
          }
        }
      };
    });

    // -------------------------------------------------------- after the rain
    /* The last of the rain coming off the eaves: a drop gathering, falling,
       the ring where it lands. */
    Rigs.register('hulltown_drips', function (spec) {
      var A = spec.at || [];
      return {
        radius: spec.r || 60,
        draw: function (pen, t) {
          for (var i = 0; i < A.length; i++) {
            var p = A[i];
            if (pen.away(p) > 70) continue;
            var T0 = 1.3 + hash(i * 3.3) * 2.2, u = (t + hash(i * 9.1) * 7) % T0, fall = Math.sqrt(2 * (p[1] - p[3]) / 40);
            if (u < fall) {
              var y = p[1] - 20 * u * u;
              put(pen, 'box', p[0], y, p[2], 0.07, 0.34, 0.07, '#cfe8f4', 0.8, 2);
            } else if (u < fall + 0.45) {
              var k = (u - fall) / 0.45;
              put(pen, 'torus', p[0], p[3] + 0.12, p[2], 0.3 + k * 1.5, 0.12, 0.3 + k * 1.5, '#cfe8f4', 0.55 * (1 - k), 2);
            }
          }
        }
      };
    });

    /* Washing across a street: shirts, drawers, the odd stocking (always
       one), sagging and blowing. */
    var WASH = ['#efe2c0', '#c8443a', '#35899e', '#f6f0e0', '#7d62ac', '#eead44', '#368660'];
    Rigs.register('hulltown_washing', function (spec) {
      var a = spec.p, b = spec.q, seed = spec.seed || 0, span = Math.hypot(b[0] - a[0], b[2] - a[2]);
      var n = Math.max(2, Math.floor(span / 2.1)), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
      var at = function (u, t) {
        var s = Math.sin(u * Math.PI);
        return [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - s * (0.5 + span * 0.035), lerp(a[2], b[2], u) + 0 * t];
      };
      return {
        radius: span / 2 + 20,
        draw: function (pen, t) {
          if (pen.away(a) > 130) return;
          var last = at(0, t);
          for (var i = 1; i <= 6; i++) { var q = at(i / 6, t); pen.rod(last, q, 0.07, '#d8c8a0', null, 'box'); last = q; }
          for (i = 0; i < n; i++) {
            var u = (i + 0.5) / n, p = at(u, t), blow = Math.sin(t * 1.9 + i * 1.3 + seed) * 0.24 + 0.12;
            var f = child(frame(p, yaw + Math.PI / 2, 1), [0, 0, 0], blow, 0, 0), c = WASH[(i * 3 + seed) % WASH.length];
            switch ((i * 5 + seed) % 5) {
              case 0:
                pen.part(f, 'box', [0, -0.85, 0], [1.2, 1.6, 0.08], c); pen.part(f, 'box', [0, -0.35, 0], [2.0, 0.5, 0.08], c); break;
              case 1:
                pen.part(f, 'box', [0, -0.3, 0], [1.1, 0.5, 0.08], c); pen.part(f, 'box', [-0.3, -1.1, 0], [0.46, 1.2, 0.08], c); pen.part(f, 'box', [0.3, -1.1, 0], [0.46, 1.2, 0.08], c); break;
              case 2:
                pen.part(f, 'box', [0, -0.6, 0], [0.36, 1.1, 0.08], c); pen.part(f, 'box', [0.16, -1.15, 0], [0.66, 0.3, 0.08], c); break;
              case 3:
                pen.part(f, 'box', [0, -0.9, 0], [1.8, 1.7, 0.07], c); pen.part(f, 'box', [0, -0.9, 0.05], [1.8, 0.3, 0.02], '#efe2c0'); break;
              default:
                pen.part(f, 'box', [0, -0.7, 0], [1.0, 1.3, 0.08], '#1f1c22'); pen.part(f, 'box', [0, -0.66, 0.05], [0.42, 0.42, 0.03], '#f4ecd8');
            }
          }
        }
      };
    });

    /* The shop signs over Keel Alley, creaking on their irons. */
    Rigs.register('hulltown_signs', function (spec) {
      var S = spec.at || [];
      return {
        radius: spec.r || 90,
        draw: function (pen, t) {
          for (var i = 0; i < S.length; i++) {
            var s = S[i];
            if (pen.away(s) > 150) continue;
            var f = child(frame(s, s[3], 1), [0, 0, 0], 0, 0, Math.sin(t * 1.25 + i * 1.9) * 0.10);
            for (var e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * 0.8, -0.25, 0], [0.08, 0.5, 0.08], '#2c2a2c');
            pen.part(f, 'box', [0, -1.55, 0], [2.6, 2.2, 0.16], '#ffb63e');
            pen.part(f, 'box', [0, -1.55, 0.09], [2.3, 1.9, 0.06], '#26343e', { dec: s[4] });
            pen.part(f, 'box', [0, -1.55, -0.09], [2.3, 1.9, 0.06], '#26343e', { dec: s[4], ry: Math.PI });
          }
        }
      };
    });

    /* The Unsinkable's own colours, still flying: the cloth in strips, the
       skull riding on it.  (Flags at the mastheads are smaller ones.) */
    Rigs.register('hulltown_ensign', function (spec) {
      var W = spec.w || 16, H = spec.h || 9, n = spec.n || 9, seed = spec.seed || 0, ground = spec.colour || '#1b1820', bone = spec.bone || '#f4ecd8';
      return {
        radius: W + 20,
        draw: function (pen, t) {
          var f = frame(spec.p, (spec.yaw || 0) + Math.sin(t * 0.21 + seed) * 0.12, 1), x = 0, z = 0, ang = 0, seg = W / n;
          for (var i = 0; i < n; i++) {
            ang = Math.sin(t * 3.1 - i * 0.75 + seed) * (0.10 + 0.34 * i / n);
            var cx = x + Math.cos(ang) * seg / 2, cz = z + Math.sin(ang) * seg / 2, u = (i + 0.5) / n;
            pen.part(f, 'box', [cx, -H / 2 - u * 0.5, cz], [seg + 0.12, H * (1 - (i === n - 1 ? 0.22 : 0)), 0.12], ground, { ry: -ang });
            var bones = function (dy, h, back) { pen.part(f, 'box', [cx, -H / 2 - u * 0.5 + dy, cz], [seg + 0.14, h, 0.2], back || bone, { ry: -ang }); };
            if (!spec.plain) {
              // the skull and the crossed bones, a strip at a time
              if (u > 0.30 && u < 0.62) bones(H * 0.12, H * 0.36);
              if (u > 0.36 && u < 0.56) bones(-H * 0.12, H * 0.14);
              if ((u > 0.33 && u < 0.43) || (u > 0.49 && u < 0.59)) bones(H * 0.12, H * 0.11, '#c8302a');
              var slope = (u - 0.46) * H * 0.9;
              if (u > 0.16 && u < 0.78) { bones(-H * 0.29 + slope * 0.32, H * 0.08); bones(-H * 0.29 - slope * 0.32, H * 0.08); }
            } else {
              bones(0, H * 0.3);
            }
            x += Math.cos(ang) * seg; z += Math.sin(ang) * seg;
          }
        }
      };
    });

    /* Dust and moths in the moonlight that comes down the Drop. */
    Rigs.register('hulltown_motes', function (spec) {
      var h = spec.h || 30, r = spec.r || 4;
      return {
        radius: h,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 46; i++) {
            var u = (hash(i * 3.7) + t * (0.012 + hash(i) * 0.014)) % 1, a = hash(i * 1.9) * TAU + t * 0.12 * (i % 2 ? 1 : -1), q = r * Math.sqrt(hash(i * 5.3));
            var s = 0.09 + hash(i * 8.1) * 0.12;
            put(pen, 'box', spec.p[0] + Math.cos(a) * q, spec.p[1] - u * h, spec.p[2] + Math.sin(a) * q, s, s, s, i % 6 ? '#bfe4f2' : '#ffe2a8', 0.35 + 0.4 * Math.sin(t * 1.3 + i), 2, t + i, i, 0);
          }
          for (i = 0; i < 4; i++) {
            put(pen, 'box', spec.p[0], spec.p[1] - h / 2, spec.p[2], (r * 1.5) - i * 1.2, h, (r * 1.5) - i * 1.2, '#a9d8ea', 0.022, 2, 0, i * 0.4 + 0.2, 0);
          }
        }
      };
    });

    // ------------------------------------------------------------ the people
    /* The townspeople, each where the map puts them and doing what it says
       (``at``: [x, y, z, yaw, what, seed]), in whatever hat came ashore. */
    var LOOKS = [
      { hat: 'tricorn', kit: ['neckerchief'] }, { hat: 'bandana', hatColour: '#c8443a' }, { hat: 'flatcap', kit: [{ k: 'scarf', c: '#35899e' }] },
      { hat: 'straw' }, { hat: 'bonnet', hatColour: '#eead44' }, { hat: 'beanie', hatColour: '#35899e' }, { hat: 'tricorn', hatColour: '#7a2a2a', band: '#ffb63e' },
      { hat: 'sou' }, { hat: 'bandana', hatColour: '#3862a0', kit: ['tie'] }, { hat: 'bonnet', hatColour: '#7d62ac' }, { hat: 'bucket' }, { hat: 'peaked', hatColour: '#28487a' }];
    var wig = function (pen, f) {
      pen.part(f, 'rbox', [0, -0.34, -0.1], [1.8, 0.9, 1.5], '#f4f0e6');
      for (var e = -1; e <= 1; e += 2) for (var k = 0; k < 3; k++) pen.part(f, 'cyl', [e * 0.86, -0.7 - k * 0.42, -0.05 + k * 0.1], [0.5, 1.0, 0.5], '#eae4d6', { rx: Math.PI / 2 });
    };
    var FX = { };
    var BUSY = {
      idle: function (o, t, k) { return o; },
      drink: function (o, t, k, M) { return M.merge(o, M.sip(t, k), { hold: 'beer' }); },
      seat: function (o, t, k, M) {
        var F = global.PBFolk, pr = F ? F.perch(1.35) : {};
        return M.merge(o, M.sip(t, k), pr, { hold: 'beer', sit: 'chair', seat: 1.35 });
      },
      sit: function (o, t, k, M) { return M.merge(o, M.talk(t, k, k % 2 ? 1 : -1), { sit: 'chair', seat: 1.35 }); },
      listen: function (o, t, k, M) { return M.merge(o, { sit: 'chair', seat: 1.35, nod: 0.22 + Math.sin(t * 0.7 + k) * 0.08, aimL: [0.3, 0.4, 0.9], aimR: [-0.3, 0.4, 0.9] }); },
      talk: function (o, t, k, M) { return M.merge(o, M.talk(t, k, k % 2 ? 1 : -1)); },
      sell: function (o, t, k, M) {
        var s = Math.sin(t * 0.5 + k);
        return M.merge(o, s > 0.2 ? M.wave(t * 0.8 + k, -1) : M.talk(t, k, 1), { kit: ['apron'], turn: Math.sin(t * 0.4 + k) * 0.5 });
      },
      tend: function (o, t, k, M) { return M.merge(o, { aimL: [0.4, 1.0, 1.3], aimR: [-0.25 + Math.sin(t * 5 + k) * 0.22, 1.05, 1.35], kit: ['apron'], nod: 0.2 }); },
      sew: function (o, t, k, M) {
        var up = Math.max(0, Math.sin(t * 1.7 + k));
        return M.merge(o, { sit: 'ground', aimL: [0.35, 0.3, 1.1], aimR: [-0.3 - up * 0.5, 0.35 + up * 1.4, 1.0], nod: 0.35, lean: 0.18 });
      },
      read: function (o, t, k, M) { return M.merge(o, { aimL: [0.4, 1.5, 1.3], aimR: [-0.4, 1.5, 1.3], nod: 0.18 + Math.sin(t * 2.6) * 0.05, turn: Math.sin(t * 0.5) * 0.2 }); },
      sleep: function (o, t, k, M) { return M.merge(o, { sit: 'ground', lean: -0.25 + Math.sin(t * 0.9 + k) * 0.03, nod: 0.55, tilt: 0.3, aimL: [0.4, 0.3, 0.7], aimR: [-0.4, 0.3, 0.7] }); },
      fish: function (o, t, k, M) { return M.merge(o, { sit: 'chair', seat: 0.4, aimR: [-0.2, 1.0, 1.4], aimL: [0.25, 0.8, 1.2] }); },
      smith: function (o, t, k, M) {
        var ph = (t * 1.1 + k) % 1, lift = ph < 0.2 ? 0 : Math.sin((ph - 0.2) / 0.8 * Math.PI);
        return M.merge(o, { kit: [{ k: 'apron', c: '#5a3a22' }], aimR: [-0.5, 0.9 + lift * 1.9, 1.5 - lift * 0.7], aimL: [0.4, 0.7, 1.4], nod: 0.35, lean: 0.14 });
      },
      cower: function (o, t, k, M) { return M.merge(o, { sit: 'ground', aimL: [0.2, 1.5, 0.8], aimR: [-0.2, 1.5, 0.8], nod: 0.3, sway: Math.sin(t * 9) * 0.02 }); },
      bars: function (o, t, k, M) { return M.merge(o, { aimL: [0.5, 1.9, 1.2], aimR: [-0.5, 1.9, 1.2], nod: 0.1, turn: Math.sin(t * 0.6 + k) * 0.5, sway: Math.sin(t * 0.8 + k) * 0.05 }); },
      cheer: function (o, t, k, M) { return M.merge(o, M.cheer(t * 0.6, k)); },
      judge: function (o, t, k, M) {
        var ph = (t % 7) / 7, bang = ph > 0.72 ? Math.abs(Math.sin((ph - 0.72) / 0.28 * Math.PI * 3)) : 0;
        return M.merge(o, { hat: wig, sit: 'chair', seat: 1.2, aimR: [-0.6, 0.8 + bang * 1.5, 1.5], aimL: [0.4, 0.8, 1.2], nod: 0.12 - bang * 0.2, turn: ph < 0.72 ? Math.sin(t * 0.7) * 0.6 : 0,
                            kit: [{ k: 'scarf', c: '#c8302a' }] });
      }
    };
    Rigs.register('hulltown_folk', function (spec, ctx) {
      var list = spec.at || [];
      return {
        radius: spec.r || 80,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M) return;
          for (var i = 0; i < list.length; i++) {
            var s = list[i], d = pen.away(s);
            if (d > 105 || pen.eye && Math.abs(pen.eye[1] - s[1]) > 34) continue;
            var k = s[5] || i, act = s[4], over = act.charAt(0) === '^';
            if (over) act = act.slice(1);
            var f = frame(s, s[3], 1);
            // (the regulars who never came down: feet on the ceiling)
            if (over) f = child(f, [0, 0, 0], 0, 0, Math.PI);
            var o = M.merge(M.idle(t, k), dress(LOOKS[(k * 5 + 1) % LOOKS.length]), { t: t, seed: k });
            var who = d < 40 && act !== 'judge' && act !== 'sleep' ? nearest(ctx, s, 13) : null;
            o = (BUSY[act] || BUSY.idle)(o, t, k, M);
            if (who && !over) o.turn = clamp(wrap(Math.atan2(who.pos[0] - s[0], who.pos[2] - s[2]) - s[3]), -1.1, 1.1) * 0.8;
            var fr = person(pen, f, o);
            if (fr && d < 60) {
              if (act === 'judge') {
                var h = fr.hand.r;
                pen.part(h, 'cyl', [0, 0.1, 0.5], [0.16, 1.3, 0.16], '#8a5a3c', { rx: Math.PI / 2 });
                pen.part(h, 'cyl', [0, 0.1, 1.1], [0.5, 0.8, 0.5], '#6a3a26', { rz: Math.PI / 2 });
              } else if (act === 'read') {
                pen.part(fr.trunk, 'box', [0, 1.6, 1.42], [1.1, 1.5, 0.05], '#f4ecd4', { rx: -0.25 });
              } else if (act === 'fish') {
                var tip = point(fr.trunk, [-0.3, 2.6, 6.2]);
                pen.rod(fr.hand.r.p, tip, 0.08, '#8a6a42');
                pen.rod(tip, [tip[0], -0.9, tip[2]], 0.03, '#e8e8e8');
              } else if (act === 'sleep') {
                for (var z = 0; z < 3; z++) {
                  var u = (t * 0.35 + z / 3) % 1;
                  put(pen, 'box', s[0] + Math.sin(u * 5) * 0.5 + 0.5, s[1] + 3.2 + u * 3, s[2], 0.5 + u * 0.4, 0.5 + u * 0.4, 0.04, '#ffffff', -1, 2, 0, pen.eye ? Math.atan2(pen.eye[0] - s[0], pen.eye[2] - s[2]) : 0, 0, 'hulltown_zed');
                }
              }
            }
          }
        }
      };
    });

    /* Somebody out for a walk along the streets and back (``path``, places in
       order), a lantern on a pole in their hand; they stop to look at you. */
    Rigs.register('hulltown_stroll', function (spec, ctx) {
      var P = spec.walk_path || [], legs = [], total = 0, k = spec.seed || 1;
      for (var i = 1; i < P.length; i++) {
        var L = Math.hypot(P[i][0] - P[i - 1][0], P[i][2] - P[i - 1][2]);
        legs.push([total, L]); total += L;
      }
      return {
        radius: total / 2 + 30,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M || !total) return;
          var speed = 3.4 + (k % 3) * 0.5, u = (t * speed + k * 37) % (total * 2), back = u > total, s = back ? total * 2 - u : u, i2 = 0;
          while (i2 < legs.length - 1 && s > legs[i2][0] + legs[i2][1]) i2++;
          var a = P[i2], b = P[i2 + 1], q = clamp((s - legs[i2][0]) / legs[i2][1], 0, 1);
          var p = [lerp(a[0], b[0], q), lerp(a[1], b[1], q), lerp(a[2], b[2], q)];
          if (pen.away(p) > 110) return;
          var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + (back ? Math.PI : 0);
          var F = global.PBFolk, o = M.merge(F ? F.walk(back ? -s : s, 0.42) : {}, dress(LOOKS[(k * 5) % LOOKS.length]), { t: t });
          if (back && F) o = M.merge(F.walk(total * 2 - s, 0.42), dress(LOOKS[(k * 5) % LOOKS.length]), { t: t });
          if (k % 2) o.aimR = [-1.0, 1.7, 1.2];
          var fr = person(pen, frame(p, yaw, 1), o);
          if (fr && k % 2) {
            var h = fr.hand.r.p, top = [h[0], h[1] + 1.9, h[2]];
            pen.rod([h[0], h[1] - 2.6, h[2]], top, 0.13, '#7a583e');
            put(pen, 'box', top[0], top[1] + 0.4, top[2], 0.55, 0.8, 0.55, '#ffcf7a', 1, 2);
            put(pen, 'cone', top[0], top[1] + 1.0, top[2], 0.9, 0.4, 0.9, '#34302e', 1, 1);
          }
        }
      };
    });

    /* Two couples dancing to the band on the tavern floor, round each other
       and round the room; one pair is dancing on the ceiling. */
    Rigs.register('hulltown_dance', function (spec) {
      var S = spec.at || [];
      return {
        radius: 30,
        draw: function (pen, t) {
          var M = global.Mannequin, F = global.PBFolk;
          if (!pen.near || !M || !F) return;
          S.forEach(function (s, i) {
            var a = t * 1.1 * (i % 2 ? -1 : 1) + i * 2, over = s[4];
            var c = [s[0] + Math.cos(a * 0.4) * 1.1, s[1] + (over ? -1 : 1) * Math.abs(Math.sin(t * 4.2)) * 0.18, s[2] + Math.sin(a * 0.4) * 1.1];
            for (var e = 0; e < 2; e++) {
              var yaw = a + e * Math.PI, f = child(frame(c, yaw, 1), [0, 0, 0], 0, 0, over ? Math.PI : 0);
              f = child(f, [0, 0, -1.15], 0, 0, 0);
              var o = M.merge(M.walk(t * 8.4 + e * Math.PI, 0.32), dress(LOOKS[(i * 4 + e * 3 + 1) % LOOKS.length]), { t: t });
              o.aimL = [0.75, 1.6, 1.5]; o.aimR = [-0.75, 1.6, 1.5]; o.bob = 0;
              person(pen, f, o);
            }
          });
        }
      };
    });

    /* A rope dancer over the market's well: out along the line from one side
       to the other with a pole, a wobble in the middle, and back. */
    Rigs.register('hulltown_acrobat', function (spec) {
      var a = spec.p, b = spec.q, span = Math.hypot(b[0] - a[0], b[2] - a[2]), yaw0 = Math.atan2(b[0] - a[0], b[2] - a[2]);
      return {
        radius: span / 2 + 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var T0 = 26, u = (t % T0) / T0, back = u > 0.5, k = smooth(back ? (1 - u) * 2 * 1.06 - 0.03 : u * 2 * 1.06 - 0.03);
          var sag = Math.sin(k * Math.PI) * 0.7, p = [lerp(a[0], b[0], k), lerp(a[1], b[1], k) - sag, lerp(a[2], b[2], k)];
          pen.rod(a, p, 0.13, '#d2b684', null, 'box'); pen.rod(p, b, 0.13, '#d2b684', null, 'box');
          var M = global.Mannequin;
          if (!M) return;
          var wob = Math.sin(t * 2.1) * 0.07 + (k > 0.42 && k < 0.58 ? Math.sin(t * 9) * 0.10 : 0);
          var f = child(frame(p, yaw0 + (back ? Math.PI : 0), 1), [0, 0, 0], 0, 0, wob);
          var o = M.merge(M.walk(k * span * 1.6, 0.26), dress({ hat: 'bandana', hatColour: '#eead44', kit: [{ k: 'scarf', c: '#c8443a' }] }), { t: t });
          o.aimL = [1.5, 1.4, 1.1]; o.aimR = [-1.5, 1.4, 1.1]; o.bob = 0;
          var fr = person(pen, f, o);
          if (fr) pen.rod(point(fr.trunk, [-5.6, 1.25 - wob * 6, 1.2]), point(fr.trunk, [5.6, 1.25 + wob * 6, 1.2]), 0.14, '#efe2c0');
        }
      };
    });

    /* The Unknown Stowaway: a pair of eyes in the bung of the barrel, that
       look about, follow whoever comes near, and shut when you look back. */
    Rigs.register('hulltown_stowaway', function (spec, ctx) {
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var who = nearest(ctx, spec.p, 26), y = spec.p[1] + 2.35;
          var a = who ? Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) : Math.sin(t * 0.3) * 2.2;
          var v = ctx && ctx.viewer ? ctx.viewer() : null, seen = 0;
          if (v && v.dir) {
            var dx = spec.p[0] - v.eye[0], dy = y - v.eye[1], dz = spec.p[2] - v.eye[2], n = Math.hypot(dx, dy, dz) || 1;
            seen = (dx * v.dir[0] + dy * v.dir[1] + dz * v.dir[2]) / n > 0.985 && n < 16 ? 1 : 0;
          }
          var open = seen ? 0.12 : (Math.sin(t * 1.7) > 0.97 ? 0.1 : 1), R = 1.38;
          var f = frame([spec.p[0] + Math.sin(a) * R, y, spec.p[2] + Math.cos(a) * R], a, 1);
          pen.part(f, 'box', [0, 0, 0], [1.3, 0.62, 0.12], '#17120f');
          for (var e = -1; e <= 1; e += 2) {
            pen.part(f, 'box', [e * 0.3, 0, 0.05], [0.4, 0.4 * open, 0.08], '#fff8e0', { m: 'neon' });
            if (open > 0.5) pen.part(f, 'box', [e * 0.3 + Math.sin(t * 0.9) * 0.06, 0, 0.10], [0.16, 0.2, 0.04], '#1b1820');
          }
        }
      };
    });

    /* Mist lying on the water round the town, and a storm that has gone by
       still flickering behind the clouds out at sea, its thunder late. */
    Rigs.register('hulltown_weather', function (spec, ctx) {
      var heard = -1;
      var flash = function (t) {                          // 0..1: how bright, now
        var c = Math.floor(t / 13), u = t % 13 - 2 - hash(c) * 6;
        if (u < 0 || u > 0.9) return 0;
        return (u < 0.08 ? u / 0.08 : u < 0.2 ? 1 - (u - 0.08) / 0.16 : u < 0.28 ? (u - 0.2) / 0.08 : Math.max(0, 1 - (u - 0.28) / 0.6));
      };
      return {
        radius: 4000,
        update: function (dt, t) {
          var c = Math.floor(t / 13), u = t % 13 - 2 - hash(c) * 6, v = ctx && ctx.viewer ? ctx.viewer() : null;
          if (u > 2.4 && u < 3.4 && heard !== c) { heard = c; if (v && v.eye && ctx.sound) ctx.sound('pb_hulltown_thunder', v.eye, 0.35); }
        },
        draw: function (pen, t) {
          var E = pen.eye || [0, 20, 0], k = flash(t), c = Math.floor(t / 13);
          if (k > 0.01) {
            var a = 2.2 + hash(c * 7.1) * 2.6, R = 360;
            for (var q = 0; q < 2; q++) {
              var b = a + q * 0.34, w = 190 - q * 70;
              put(pen, 'box', E[0] + Math.sin(b) * R, E[1] + 44 + q * 14, E[2] + Math.cos(b) * R, w * (0.7 + 0.3 * k), 120 * (0.6 + 0.4 * k), 0.1, '#ffffff', -1, 2, 0, b + Math.PI, 0, 'hulltown_storm');
            }
          }
          for (var i = 0; i < 15; i++) {
            var g = i / 15 * TAU + t * 0.006 * (i % 2 ? 1 : -1), d = 176 + hash(i * 4.1) * 110, x = Math.sin(g) * d * 1.12 + spec.p[0], z = Math.cos(g) * d + spec.p[2];
            var yaw = Math.atan2(E[0] - x, E[2] - z), s = 74 + hash(i * 2.7) * 54;
            put(pen, 'box', x, 3.6 + hash(i * 9.3) * 5, z, s, 17 + hash(i) * 9, 0.1, '#ffffff', -1, 2, 0, yaw, 0, 'hulltown_mist');
          }
        }
      };
    });

    /* The cloths hung over the market from the loft's beams: flags of ships
       that no longer need them, stirring as people go by underneath. */
    var CLOTH = [['#c8443a', '#f0e2be'], ['#35899e', '#fad066'], ['#eead44', '#a03a32'], ['#7d62ac', '#f0e2be'], ['#368660', '#eedda6'], ['#f0e2be', '#3862a0']];
    Rigs.register('hulltown_cloths', function (spec) {
      var S = spec.at || [];
      return {
        radius: spec.r || 60,
        draw: function (pen, t) {
          for (var i = 0; i < S.length; i++) {
            var s = S[i];
            if (pen.away(s) > 85) continue;
            var C = CLOTH[(s[5] || i) % CLOTH.length], f = frame(s, s[3], 1), h = s[4], q = child(f, [0, 0, 0], Math.sin(t * 0.9 + i * 1.7) * 0.05, 0, 0);
            pen.part(f, 'box', [0, 0.05, 0], [4.6, 0.22, 0.22], '#7a583e');
            for (var k = 0; k < 3; k++) {
              pen.part(q, 'box', [0, -h / 6, 0], [4.0 - k * 0.02, h / 3 + 0.04, 0.09], k === 1 ? C[1] : C[0]);
              if (k === 1) pen.part(q, 'box', [0, -h / 6, 0], [h / 4.4, h / 4.4, 0.14], C[0], { rz: Math.PI / 4 });
              q = child(q, [0, -h / 3, 0], Math.sin(t * 1.3 + i * 1.7 - k) * 0.11, 0, 0);
            }
            for (var e = -1; e <= 1; e++) pen.part(q, 'box', [e * 1.3, -0.16, 0], [0.5, 0.36, 0.08], C[1]);
          }
        }
      };
    });

    /* The salvage crane: a boom as long as a street on the Unsinkable's
       mainmast, and in its slings the next house -- another wreck, dripping,
       going round over the rooftops with somebody aboard telling it where. */
    var WRECK = ['#35899e', '#26606e', '#efe0ba', '#fad066'];
    Rigs.register('hulltown_salvage', function (spec, ctx) {
      var reach = spec.reach || 46, rise = spec.rise || 15, swing = spec.swing || 0.78, drop = spec.drop || 25, T0 = 52;
      return {
        radius: reach + 40,
        draw: function (pen, t) {
          var u = (t % T0) / T0, k = u < 0.5 ? smooth(clamp((u - 0.06) / 0.38, 0, 1)) : 1 - smooth(clamp((u - 0.56) / 0.38, 0, 1));
          var a = Math.PI + lerp(-swing, swing, k), ux = Math.sin(a), uz = Math.cos(a), p = spec.p;
          var dip = Math.sin(clamp(u < 0.5 ? (u - 0.42) / 0.16 : (u - 0.92) / 0.16, 0, 1) * Math.PI) * 5;
          var tip = [p[0] + ux * reach, p[1] + rise, p[2] + uz * reach], heel = [p[0] + ux * 1.6, p[1], p[2] + uz * 1.6];
          var mid = [lerp(heel[0], tip[0], 0.55), lerp(heel[1], tip[1], 0.55), lerp(heel[2], tip[2], 0.55)];
          // the boom, its stays, the blocks
          pen.rod(heel, tip, 1.5, '#8a6242', null, 'cyl'); pen.rod(mid, tip, 1.1, '#a87a4e', null, 'cyl');
          for (var b = 1; b < 6; b++) pen.rod([lerp(heel[0], tip[0], b / 6 - 0.006), lerp(heel[1], tip[1], b / 6 - 0.006), lerp(heel[2], tip[2], b / 6 - 0.006)], [lerp(heel[0], tip[0], b / 6 + 0.006), lerp(heel[1], tip[1], b / 6 + 0.006), lerp(heel[2], tip[2], b / 6 + 0.006)], 1.8, '#ffb63e', { m: 'metal' }, 'cyl');
          pen.rod([p[0], p[1] + rise + 16, p[2]], tip, 0.22, '#d2b684'); pen.rod([p[0], p[1] + rise + 10, p[2]], mid, 0.2, '#d2b684');
          pen.part(frame(tip, a, 1), 'box', [0, -0.9, 0], [1.2, 1.9, 1.6], '#4a4a54', { m: 'metal' });
          put(pen, 'box', tip[0], tip[1] + 1.3, tip[2], 1.0, 1.3, 1.0, '#ff6a58', 1, 2);
          // the load: turning a little on its rope, swinging out as the boom starts and stops
          var sway = Math.sin(t * 0.9) * 0.035, L = drop + dip, hook = [tip[0] + Math.sin(t * 0.7) * 0.8, tip[1] - L, tip[2] + Math.cos(t * 0.83) * 0.8];
          pen.rod([tip[0], tip[1] - 1.6, tip[2]], [hook[0], hook[1] + 7.4, hook[2]], 0.34, '#d2b684');
          var f = child(frame(hook, a + Math.PI / 2 + Math.sin(t * 0.31) * 0.22, 1.25), [0, 0, 0], sway, 0, Math.sin(t * 0.77) * 0.05), top = [hook[0], hook[1] + 7.4, hook[2]], e, i;
          for (e = -1; e <= 1; e += 2) for (i = -1; i <= 1; i += 2) pen.rod(top, point(f, [i * 2.7, 0.9, e * 5.2]), 0.18, '#c4a670');
          for (e = -1; e <= 1; e += 2) pen.part(f, 'box', [0, -1.0, e * 5.2], [6.1, 4.9, 0.5], '#c4a670');
          pen.part(f, 'box', [0, -0.5, -0.6], [5.6, 3.6, 14.0], WRECK[0], { dec: 'hulltown_seam2' });
          pen.part(f, 'box', [0, -2.7, -0.4], [4.0, 1.4, 12.6], WRECK[1]); pen.part(f, 'box', [0, -3.6, 0], [0.7, 0.8, 15.0], '#3a2d23');
          pen.part(f, 'box', [0, 0.55, -0.6], [5.8, 0.4, 14.1], WRECK[3]); pen.part(f, 'box', [0, 1.5, -0.6], [5.9, 0.3, 14.2], WRECK[2]);
          [[4.4, 2.4, 7.4], [2.9, 1.9, 9.4], [1.3, 1.5, 11.0]].forEach(function (s, n) { pen.part(f, 'box', [0, -0.3 + n * 0.25, s[2]], [s[0], 3.8 - n * 0.3, s[1]], WRECK[0]); pen.part(f, 'box', [0, 1.6, s[2]], [s[0] + 0.3, 0.3, s[1] + 0.05], WRECK[2]); });
          pen.part(f, 'box', [0, 2.6, -5.6], [5.2, 2.4, 4.0], WRECK[0]); pen.part(f, 'box', [0, 3.9, -5.6], [5.5, 0.3, 4.3], WRECK[2]);
          for (i = 0; i < 3; i++) pen.part(f, 'box', [(i - 1) * 1.55, 2.5, -7.66], [1.1, 1.3, 0.1], '#1d1820');
          for (e = -1; e <= 1; e += 2) for (i = 0; i < 4; i++) pen.part(f, 'box', [e * 2.84, -0.5, -4.2 + i * 2.9], [0.1, 1.0, 1.0], i === 1 ? '#ffc56a' : '#1d1820', i === 1 ? { m: 'neon' } : null);
          pen.part(f, 'box', [0, 4.4, 1.6], [0.8, 6.0, 0.8], '#7a583e'); pen.part(f, 'box', [0.4, 7.4, 1.7], [0.4, 1.0, 0.4], '#a87a4e', { rz: -0.4 });
          for (i = 0; i < 5; i++) pen.part(f, 'box', [((i * 7) % 5 - 2) * 0.9, -3.9 - (i % 3) * 0.5, -5 + i * 2.4], [0.5, 1.4 + (i % 3) * 0.9, 0.12], i % 2 ? '#3f8a5a' : '#2f6e58');
          if (pen.away(hook) < 150) {
            for (i = 0; i < 12; i++) {
              var g = (t * 0.55 + hash(i * 3.3)) % 1, w = point(f, [(hash(i) - 0.5) * 4.4, -3.6, (hash(i * 7.7) - 0.5) * 13]);
              put(pen, 'box', w[0], w[1] - g * g * 26, w[2], 0.12, 0.7, 0.12, '#cfe8f4', 0.7 * (1 - g), 2);
            }
            var M = global.Mannequin;
            if (M) {
              var o = M.merge(M.idle(t, 3), dress({ hat: 'sou', kit: [{ k: 'scarf', c: '#c8443a' }] }), { t: t }), wv = Math.sin(t * 2.6) * 0.5;
              o.aimR = [-0.7 + wv, 3.1, 0.7]; o.aimL = [0.6, 1.0, 0.9];
              var fr = person(pen, child(f, [0, 0.9, 4.6], 0, k > 0.5 ? 0.4 : -0.4, 0, 0.8), o);
              if (fr) { var h = fr.hand.r.p; put(pen, 'box', h[0], h[1] + 0.5, h[2], 0.7, 1.0, 0.7, '#ffcf7a', 1, 2); }
            }
          }
        }
      };
    });

    /* The forty figureheads of the square.  Good carvings, and that is all
       they are -- until the Black Spot is out.  Then every one of them turns
       on its post, creaking, to look at whoever has it, and its eyes are lit.
       (One of them looks at you all the time.  Not while you are looking.) */
    Rigs.register('hulltown_figures', function (spec, ctx) {
      var S = spec.statues || [], K = spec.carved || [], D = spec.dyes || [], Y = spec.eyes || [], yaw = S.map(function (s) { return s[3]; }), last = 0, creaked = 0;
      var toward = function (s, p) { return s[3] + clamp(wrap(Math.atan2(p[0] - s[0], p[2] - s[2]) - s[3]), -1.45, 1.45); };
      return {
        radius: 320,
        update: function (dt, t) {
          var who = SPOT && SPOT.who ? SPOT.who : 0;
          if (who && who !== creaked && near(ctx, spec.p, 62) && ctx.sound) ctx.sound('pb_hulltown_creak', spec.p, 0.8);
          creaked = who;
        },
        draw: function (pen, t) {
          var d = pen.away(spec.p), sp = spotAt(ctx, t), step = clamp(t - last, 0, 0.1) * 1.5, i, j;
          last = t;
          if (d > 380) return;
          var v = ctx && ctx.viewer ? ctx.viewer() : null, w = S[spec.watcher];
          for (i = 0; i < S.length; i++) {
            var s = S[i], want = sp ? toward(s, sp) : s[3];
            if (!sp && i === spec.watcher && v && v.eye && v.dir) {
              var dx = s[0] - v.eye[0], dy = s[1] + 3 - v.eye[1], dz = s[2] - v.eye[2], n = Math.hypot(dx, dy, dz) || 1;
              if (n < 60 && (dx * v.dir[0] + dy * v.dir[1] + dz * v.dir[2]) / n < 0.45) yaw[i] = toward(s, v.eye);
              want = yaw[i];
            }
            yaw[i] += clamp(wrap(want - yaw[i]), -step, step);
            var A = K[s[4]], C = D[s[4]][s[5]], far = pen.away(s);
            if (far > 105) {
              var c = Math.cos(yaw[i]), q = Math.sin(yaw[i]);
              for (j = 0; j < 4 && j < A.length; j++) {
                var o = A[j][0], z2 = o[2] + o[1] * 0.2;
                put(pen, 'box', s[0] + o[0] * c + z2 * q, s[1] + o[1], s[2] - o[0] * q + z2 * c, A[j][1][0], A[j][1][1], A[j][1][2], C[A[j][2]], 1, 0, 0, yaw[i], 0);
              }
              continue;
            }
            var f = child(frame(s, yaw[i], 1), [0, 0, 0], spec.lean || 0.2, 0, 0);
            for (j = 0; j < A.length; j++) {
              var a = A[j], r = a[3];
              pen.part(f, 'box', a[0], a[1], C[a[2]], r[0] || r[1] || r[2] ? { rx: r[0], ry: r[1], rz: r[2] } : null);
            }
            if (sp) {
              var e = Y[s[4]], lit = 0.75 + 0.25 * Math.sin(t * 7 + i);
              for (j = -1; j <= 1; j += 2) pen.part(f, 'box', [j * e[0], e[1], e[2]], [0.24, 0.2 * lit, 0.14], '#c27aff', { m: 'neon' });
            }
          }
        }
      };
    });

    /* The fireworks barge: a rocket out of one of her mortars every so often,
       and what it opens into is a skull, a ring, an anchor or a coin. */
    var BURSTS = [
      { c: '#fff4da', c2: '#ff5a4a', rows: ['..XXXXX..', '.XXXXXXX.', 'XXXXXXXXX', 'XooXXXooX', 'XooXXXooX', 'XXXXoXXXX', '.XXXXXXX.', '..X.X.X..', '..XXXXX..'] },
      { c: '#5ae8ff', c2: '#fad066', rows: ['...XXX...', '.XX...XX.', '.X.....X.', 'X...o...X', 'X..ooo..X', 'X...o...X', '.X.....X.', '.XX...XX.', '...XXX...'] },
      { c: '#ffb63e', c2: '#fff4da', rows: ['....o....', '...o.o...', '....o....', '..XXXXX..', '....X....', 'X...X...X', 'XX..X..XX', '.XX.X.XX.', '...XXX...'] },
      { c: '#ff7ad0', c2: '#fff4da', rows: ['.XX...XX.', 'XXXX.XXXX', 'XXXXXXXXX', 'XXXXXXXXX', '.XXXXXXX.', '..XXXXX..', '...XXX...', '....X....', '.........'] }];
    BURSTS.forEach(function (B) {
      B.at = [];
      B.rows.forEach(function (row, j) { for (var i = 0; i < row.length; i++) if (row.charAt(i) !== '.') B.at.push([i - 4, 4 - j, row.charAt(i) === 'o']); });
    });
    Rigs.register('hulltown_fireworks', function (spec, ctx) {
      var every = spec.every || 9, H = spec.h || 56, popped = -1;
      return {
        radius: 420,
        update: function (dt, t) {
          var n = Math.floor(t / every), u = t % every;
          if (u > 1.5 && popped !== n) { popped = n; if (u < 2.2 && near(ctx, spec.p, 300) && ctx.sound) ctx.sound('pb_pop', spec.p, 0.6); }
        },
        draw: function (pen, t) {
          var n = Math.floor(t / every), u = t % every, B = BURSTS[n % BURSTS.length], k, i;
          var x0 = spec.p[0] + (n % 3 - 1) * 3, x1 = spec.p[0] + (hash(n * 1.3) - 0.5) * 60, y1 = spec.p[1] + H * (0.8 + hash(n * 3.7) * 0.35), z = spec.p[2];
          if (u < 1.5) {
            for (i = 0; i < 7; i++) {
              k = clamp((u - i * 0.045) / 1.5, 0, 1);
              put(pen, 'box', lerp(x0, x1, k), lerp(spec.p[1], y1, 1 - (1 - k) * (1 - k)), z, 0.9 - i * 0.1, 1.3 - i * 0.13, 0.9 - i * 0.1, i ? '#ffb84a' : '#fff6d0', 1 - i * 0.13, 2);
            }
            return;
          }
          var v = u - 1.5;
          if (v > 3.4) return;
          var open = 1 - Math.pow(1 - clamp(v / 0.55, 0, 1), 3), a = v < 1.7 ? 1 : 1 - (v - 1.7) / 1.7, g = v * v * 1.1;
          if (v < 0.22) put(pen, 'sph', x1, y1, z, 15 * (1 - v / 0.3), 15 * (1 - v / 0.3), 15 * (1 - v / 0.3), '#ffffff', 0.6, 2);
          for (i = 0; i < B.at.length; i++) {
            var q = B.at[i], s = (v < 0.5 ? 1.7 : 1.35) * (0.72 + 0.28 * Math.sin(t * 21 + i * 2.1)) * (0.35 + 0.65 * a), w = (hash(i * 7.3 + n) - 0.5) * v * 0.8;
            put(pen, 'box', x1 + (q[0] * 2.9 + w) * open, y1 + q[1] * 2.9 * open - g * (0.8 + hash(i) * 0.5), z + w, s, s, s, q[2] ? B.c2 : B.c, a, 2, 0.6, i, 0.5);
          }
          // and all of it again, upside down in the harbour
          put(pen, 'box', x1, -0.93, z - 6, 30 * open, 0.03, 12, B.c, 0.13 * a, 2);
        }
      };
    });

    // ----------------------------------------------------------- the animals
    /* Everything with fur, feathers or flippers is made of blocks. */
    var CATS = [['#e8873a', '#f4e8d0', '#c86a26'], ['#3a3438', '#f4ecd8', '#2a2428'], ['#8a8e96', '#e8e8e8', '#6e727a'], ['#e8dcc4', '#ffffff', '#c8a878'], ['#6a4a34', '#d8b890', '#4a3224']];
    /* The ships' cats, one to every ledge worth sitting on: sat with the
       tail going, washing a paw, or looking at whoever comes by. */
    Rigs.register('hulltown_cats', function (spec, ctx) {
      var S = spec.at || [], heads = [];
      return {
        blocks: true, radius: spec.r || 140,
        draw: function (pen, t) {
          for (var i = 0; i < S.length; i++) {
            var s = S[i], d = pen.away(s);
            if (d > 90) continue;
            var C = CATS[i % CATS.length], f = frame(s, s[3], 0.95), who = nearest(ctx, s, 18), mode = (Math.floor(t / 9 + i * 1.7) + i) % 3;
            var want = who ? clamp(wrap(Math.atan2(who.pos[0] - s[0], who.pos[2] - s[2]) - s[3]), -1.4, 1.4) : Math.sin(t * 0.4 + i * 2) * 0.8;
            heads[i] = (heads[i] === undefined ? want : heads[i] + (want - heads[i]) * 0.08);
            if (s[4]) {                                  // curled up asleep
              var br = 1 + Math.sin(t * 1.6 + i) * 0.03;
              pen.part(f, 'box', [0, 0.36 * br, 0], [1.5, 0.72 * br, 1.1], C[0]);
              pen.part(f, 'box', [0.62, 0.4, 0.4], [0.6, 0.55, 0.56], C[0]);
              pen.part(f, 'box', [0.45, 0.74, 0.32], [0.16, 0.2, 0.1], C[2]); pen.part(f, 'box', [0.8, 0.74, 0.32], [0.16, 0.2, 0.1], C[2]);
              pen.part(f, 'box', [-0.1, 0.18, 0.66], [1.3, 0.24, 0.26], C[2]);
              continue;
            }
            pen.part(f, 'box', [0, 0.42, -0.25], [0.95, 0.84, 0.95], C[0]);
            pen.part(child(f, [0, 0.72, 0.12], -0.28, 0, 0), 'box', [0, 0.16, 0], [0.74, 1.1, 0.62], C[0]);
            pen.part(f, 'box', [0, 0.82, 0.38], [0.44, 0.7, 0.16], C[1]);
            for (var e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * 0.22, 0.28, 0.42], [0.2, 0.56, 0.24], C[1]);
            var h = child(f, [0, 1.42, 0.24], mode === 1 && !who ? 0.5 + Math.sin(t * 6) * 0.12 : Math.sin(t * 0.9 + i) * 0.06, heads[i], 0);
            pen.part(h, 'box', [0, 0.18, 0.1], [0.72, 0.6, 0.64], C[0]);
            pen.part(h, 'box', [0, 0.06, 0.46], [0.34, 0.24, 0.12], C[1]);
            pen.part(h, 'box', [0, 0.13, 0.53], [0.1, 0.08, 0.04], '#d86a78');
            var blink = Math.sin(t * 0.8 + i * 3) > 0.96 ? 0.03 : 0.15;
            for (e = -1; e <= 1; e += 2) {
              pen.part(h, 'box', [e * 0.18, 0.26, 0.43], [0.13, blink, 0.04], i % 2 ? '#8af07a' : '#ffd84a', { m: 'neon' });
              pen.part(h, 'wedge', [e * 0.24, 0.58, 0.02], [0.2, 0.26, 0.16], C[2]);
            }
            // the tail, a joint at a time
            var q = child(f, [0, 0.3, -0.7], 0, 0, 0), sw = Math.sin(t * 1.7 + i * 2);
            for (var k = 0; k < 4; k++) {
              q = child(q, [0, 0, 0], k ? 0.45 : -0.5, sw * 0.32, 0);
              pen.part(q, 'box', [0, 0, -0.22], [0.2 - k * 0.02, 0.2 - k * 0.02, 0.5], k === 3 ? C[1] : C[0]);
              q = child(q, [0, 0, -0.44], 0, 0, 0);
            }
          }
        }
      };
    });

    /* A gull in blocks: ``wing`` the beat, ``hold`` what it has in its beak. */
    var gull = function (pen, f, wing, hold, s) {
      var g = s && s !== 1 ? child(f, [0, 0, 0], 0, 0, 0, s) : f;
      pen.part(g, 'box', [0, 0, 0], [0.7, 0.6, 1.7], '#f4f4f0');
      pen.part(g, 'box', [0, 0.06, -1.0], [0.6, 0.18, 0.7], '#c8ccd0');
      pen.part(g, 'box', [0, 0.32, 0.92], [0.52, 0.5, 0.56], '#ffffff');
      pen.part(g, 'box', [0, 0.24, 1.36], [0.18, 0.18, 0.46], '#ffa630');
      for (var e = -1; e <= 1; e += 2) {
        pen.part(g, 'box', [e * 0.27, 0.4, 1.02], [0.04, 0.12, 0.12], '#1b1820');
        var a = child(g, [e * 0.32, 0.16, 0.05], 0, 0, e * wing);
        pen.part(a, 'box', [e * 0.75, 0, 0], [1.5, 0.12, 0.8], '#b8c0c8');
        var b = child(a, [e * 1.5, 0, 0], 0, 0, -e * wing * 0.75);
        pen.part(b, 'box', [e * 0.7, 0, -0.08], [1.4, 0.1, 0.6], '#a8b0ba');
        pen.part(b, 'box', [e * 1.5, 0, -0.14], [0.5, 0.09, 0.42], '#33343a');
        pen.part(g, 'box', [e * 0.16, -0.36, -0.55], [0.1, 0.1, 0.6], '#ffa630');
      }
      if (hold) hold(pen, child(g, [0, 0.1, 1.62], 0, 0, 0));
    };
    global.PBHullGull = gull;
    var HATS_TAKEN = [
      function (pen, f) { pen.part(f, 'box', [0, -0.3, 0], [1.5, 0.14, 1.3], '#1f1b22'); pen.part(f, 'box', [0, -0.05, 0], [0.8, 0.5, 0.8], '#1f1b22'); pen.part(f, 'box', [0, -0.16, 0], [0.86, 0.12, 0.86], '#ffb63e'); },
      function (pen, f) { pen.part(f, 'box', [0, -0.3, 0], [1.6, 0.12, 1.6], '#e2c878'); pen.part(f, 'box', [0, -0.05, 0], [0.8, 0.42, 0.8], '#e2c878'); pen.part(f, 'box', [0, -0.16, 0], [0.86, 0.12, 0.86], '#c8443a'); },
      function (pen, f) { pen.part(f, 'box', [0, -0.24, 0], [0.3, 0.3, 1.1], '#8ab8c8'); pen.part(f, 'box', [0, -0.24, -0.66], [0.4, 0.46, 0.2], '#6a98a8'); },
      function (pen, f) { pen.part(f, 'box', [0, -0.3, 0], [0.9, 0.7, 0.24], '#c8443a'); pen.part(f, 'box', [0, -0.72, 0], [0.4, 0.4, 0.2], '#c8443a'); }
    ];
    /* The gulls: round and round the masts, and every other one has stolen
       something; now and then one drops down on somebody's hat. */
    Rigs.register('hulltown_gulls', function (spec) {
      var n = spec.n || 8, R = spec.r || 50, seed = spec.seed || 0;
      return {
        blocks: true, radius: R + 40,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var way = i % 3 ? 1 : -1, a = t * (0.16 + hash(i + seed) * 0.12) * way + i * 2.4 + seed, r = R * (0.45 + 0.55 * hash(i * 3 + seed));
            var stoop = Math.pow(Math.max(0, Math.sin(t * 0.21 + i * 1.9)), 8);
            var p = [spec.p[0] + Math.cos(a) * r, spec.p[1] + Math.sin(t * 0.37 + i * 2) * 5 - stoop * 13 + hash(i) * 10, spec.p[2] + Math.sin(a) * r];
            if (pen.away(p) > 260) continue;
            var glide = Math.sin(t * 0.5 + i * 1.3) > 0.1, w = glide && !stoop ? 0.12 + Math.sin(t * 1.3 + i) * 0.05 : Math.sin(t * 9 + i) * 0.62;
            var f = child(frame(p, Math.atan2(-Math.sin(a) * way, Math.cos(a) * way), 1), [0, 0, 0], stoop * 0.5, 0, -way * 0.32);
            gull(pen, f, w, i % 2 ? HATS_TAKEN[(i >> 1) % HATS_TAKEN.length] : null, 1.15);
          }
        }
      };
    });

    /* The harbour's seal: up through the water by the hulk, a look round, a
       clap and a bark for whoever is on the quay, and under again. */
    Rigs.register('hulltown_seal', function (spec, ctx) {
      var barked = -1;
      return {
        blocks: true, radius: 60,
        update: function (dt, t) {
          var c = Math.floor(t / 14), u = t % 14;
          if (u > 4 && u < 5 && barked !== c) { barked = c; if (near(ctx, spec.p, 60) && ctx.sound) ctx.sound('pb_hulltown_seal', spec.p, 0.7); }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var c = Math.floor(t / 14), u = t % 14, up = smooth(clamp(u / 1.4, 0, 1)) * (1 - smooth(clamp((u - 11) / 1.4, 0, 1)));
          var x = spec.p[0] + (hash(c * 3.1) - 0.5) * (spec.w || 40), z = spec.p[2] + (hash(c * 5.7) - 0.5) * (spec.d || 8);
          put(pen, 'torus', x, -0.9, z, 3 + (u % 1.5) * 2.4, 0.2, 3 + (u % 1.5) * 2.4, '#bfe6ee', 0.4 * (1 - (u % 1.5) / 1.5) * up, 2);
          if (up < 0.02) return;
          var yaw = Math.atan2(spec.p[0] - x, 60 - z) + Math.sin(t * 0.7) * 0.6, f = child(frame([x, -3.4 + up * 2.9 + Math.sin(t * 1.4) * 0.12, z], yaw, 1.25), [0, 0, 0], -0.15, 0, 0);
          pen.part(f, 'box', [0, 0.6, 0], [1.5, 2.6, 1.3], '#5a6470'); pen.part(f, 'box', [0, 0.7, 0.62], [1.0, 2.2, 0.2], '#8e98a2');
          var h = child(f, [0, 2.0, 0.1], Math.sin(t * 1.1) * 0.16 - 0.1, Math.sin(t * 0.8) * 0.4, 0);
          pen.part(h, 'box', [0, 0.45, 0.1], [1.15, 1.0, 1.15], '#5a6470'); pen.part(h, 'box', [0, 0.25, 0.8], [0.72, 0.52, 0.42], '#9aa4ae');
          pen.part(h, 'box', [0, 0.42, 1.04], [0.26, 0.18, 0.1], '#1b1820');
          for (var e = -1; e <= 1; e += 2) {
            pen.part(h, 'box', [e * 0.4, 0.66, 0.68], [0.2, 0.24, 0.06], '#15131a'); pen.part(h, 'box', [e * 0.36, 0.72, 0.72], [0.07, 0.08, 0.03], '#ffffff', { m: 'neon' });
            pen.part(h, 'box', [e * 0.55, 0.2, 0.92], [0.6, 0.03, 0.03], '#e8ecf0', { rz: e * 0.14 });
            var clap = u > 4 && u < 7 ? Math.abs(Math.sin(t * 8)) : 0.8;
            var a = child(f, [e * 0.8, 0.9, 0.2], -0.6, e * (0.2 - clap * 0.9), e * 0.4);
            pen.part(a, 'box', [0, -0.5, 0.35], [0.3, 1.3, 0.7], '#4c5662');
          }
        }
      };
    });

    /* Rats in a row through the Bilges with a whole cheese between them. */
    Rigs.register('hulltown_rats', function (spec) {
      var P = spec.walk_path || [], legs = [], total = 0;
      for (var i = 1; i < P.length; i++) { var L = Math.hypot(P[i][0] - P[i - 1][0], P[i][2] - P[i - 1][2]); legs.push([total, L]); total += L; }
      var at = function (s) {
        s = ((s % total) + total) % total;
        var i = 0; while (i < legs.length - 1 && s > legs[i][0] + legs[i][1]) i++;
        var a = P[i], b = P[i + 1], q = (s - legs[i][0]) / legs[i][1];
        return { p: [lerp(a[0], b[0], q), lerp(a[1], b[1], q), lerp(a[2], b[2], q)], yaw: Math.atan2(b[0] - a[0], b[2] - a[2]) };
      };
      return {
        blocks: true, radius: total / 2 + 20,
        draw: function (pen, t) {
          if (!total) return;
          var s0 = t * 3.0, mid = at(s0 - 2.6);
          if (pen.away(mid.p) > 90) return;
          for (var i = 0; i < 6; i++) {
            var lead = i === 0, s = lead ? s0 + 1.6 : s0 - 1.4 - Math.floor((i - 1) / 2) * 2.0, side = lead || i === 5 ? 0 : (i % 2 ? 0.75 : -0.75);
            if (i === 5) s = s0 - 6.4;
            var q = at(s), f = child(frame(q.p, q.yaw, 0.8), [side, Math.abs(Math.sin(t * 9 + i)) * 0.09, 0], 0, 0, 0), c = i % 2 ? '#7a6a62' : '#5e565c';
            pen.part(f, 'box', [0, 0.42, 0], [0.6, 0.56, 1.2], c); pen.part(f, 'box', [0, 0.52, 0.76], [0.42, 0.4, 0.5], c);
            pen.part(f, 'box', [0, 0.46, 1.05], [0.14, 0.12, 0.12], '#e89a9a');
            for (var e = -1; e <= 1; e += 2) {
              pen.part(f, 'box', [e * 0.2, 0.8, 0.64], [0.2, 0.22, 0.06], '#e8b0a8'); pen.part(f, 'box', [e * 0.16, 0.6, 1.0], [0.07, 0.07, 0.04], '#ffe27a', { m: 'neon' });
              pen.part(f, 'box', [e * 0.2, 0.1, 0.4 + Math.sin(t * 9 + i + e) * 0.16], [0.12, 0.2, 0.2], '#e8b0a8'); pen.part(f, 'box', [e * 0.2, 0.1, -0.4 - Math.sin(t * 9 + i + e) * 0.16], [0.12, 0.2, 0.2], '#e8b0a8');
            }
            pen.part(child(f, [0, 0.36, -0.6], 0.2, Math.sin(t * 5 + i) * 0.3, 0), 'box', [0, 0, -0.5], [0.08, 0.08, 1.1], '#e8b0a8');
            if (lead) { pen.part(f, 'box', [0, 0.98, 0.72], [0.5, 0.18, 0.5], '#28487a'); pen.part(f, 'box', [0, 0.92, 0.96], [0.5, 0.06, 0.2], '#1b1820'); }
          }
          var cf = child(frame(mid.p, mid.yaw, 1), [0, 0.86 + Math.sin(t * 9) * 0.05, 0], 0, 0, Math.sin(t * 4.5) * 0.05);
          pen.part(cf, 'box', [0, 0.42, 0], [1.7, 0.84, 2.6], '#ffc83a');
          [[0.5, 0.2, 0.9], [-0.4, 0.5, 0.2], [0.3, 0.4, -0.6], [-0.5, 0.2, -0.9]].forEach(function (h) {
            pen.part(cf, 'box', [h[0] > 0 ? 0.86 : -0.86, h[1] + 0.1, h[2]], [0.03, 0.3, 0.36], '#c8882a'); pen.part(cf, 'box', [h[0], 0.85, h[2]], [0.34, 0.03, 0.34], '#c8882a');
          });
        }
      };
    });

    /* A parrot, a goat: the jury and the accused. */
    var parrot = function (pen, f, t, k) {
      var C = [['#368660', '#fad066'], ['#c8443a', '#3862a0'], ['#3862a0', '#fad066'], ['#f4f0e6', '#eead44']][k % 4], tilt = Math.sin(t * 0.8 + k * 2) * 0.3, squawk = Math.max(0, Math.sin(t * 2.3 + k * 1.7) - 0.7) * 3;
      pen.part(f, 'box', [0, 0.8, 0], [0.9, 1.4, 0.9], C[0]); pen.part(f, 'box', [0, 0.1, -0.6], [0.44, 1.2, 0.18], C[1], { rx: 0.5 });
      for (var e = -1; e <= 1; e += 2) pen.part(child(f, [e * 0.5, 1.2, 0], 0, 0, e * squawk * 0.9), 'box', [e * 0.08, -0.5, -0.05], [0.18, 1.1, 0.74], C[1]);
      var h = child(f, [0, 1.6, 0.05], 0, tilt, tilt * 0.5);
      pen.part(h, 'box', [0, 0.3, 0], [0.8, 0.74, 0.8], C[0]); pen.part(h, 'box', [0, 0.34, 0.52], [0.34, 0.24, 0.42], '#2c2624', { rx: -squawk * 0.3 }); pen.part(h, 'box', [0, 0.14, 0.48], [0.28, 0.14, 0.3], '#2c2624', { rx: squawk * 0.4 });
      for (e = -1; e <= 1; e += 2) pen.part(h, 'box', [e * 0.41, 0.42, 0.14], [0.04, 0.2, 0.2], '#fff8e0', { m: 'neon' });
      return h;
    };
    /* The court in session: a jury of parrots in wigs (and one cat), and in
       the cage the accused, a goat, who has started on the evidence. */
    Rigs.register('hulltown_court', function (spec, ctx) {
      var J = spec.jury || [], G = spec.goat, banged = -1;
      return {
        blocks: true, radius: 40,
        update: function (dt, t) {
          var c = Math.floor(t / 7), u = (t % 7) / 7;
          if (u > 0.76 && banged !== c) { banged = c; if (near(ctx, spec.p, 45) && ctx.sound) ctx.sound('pb_hulltown_gavel', spec.p, 0.8); }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          J.forEach(function (s, i) {
            var h = parrot(pen, frame(s, s[3], 1.25), t + i * 3, i);
            pen.part(h, 'box', [0, 0.72, -0.06], [0.98, 0.3, 0.9], '#f4f0e6');
            for (var e = -1; e <= 1; e += 2) pen.part(h, 'box', [e * 0.52, 0.3, -0.12], [0.2, 0.8, 0.6], '#eae4d6');
          });
          if (!G) return;
          var f = frame(G, G[3] + Math.sin(t * 0.3) * 0.5, 1.15), chew = Math.sin(t * 7) * 0.09;
          pen.part(f, 'box', [0, 1.7, -0.1], [1.1, 1.2, 2.2], '#efe6d4'); pen.part(f, 'box', [0, 1.9, -0.6], [1.14, 0.86, 0.9], '#8a6a4a');
          [[-1, 0.7], [1, 0.7], [-1, -0.9], [1, -0.9]].forEach(function (l) { pen.part(f, 'box', [l[0] * 0.36, 0.58, l[1]], [0.3, 1.2, 0.32], '#e0d4be'); pen.part(f, 'box', [l[0] * 0.36, 0.1, l[1]], [0.34, 0.2, 0.36], '#3a3030'); });
          pen.part(child(f, [0, 2.2, -1.2], -0.9, Math.sin(t * 6) * 0.4, 0), 'box', [0, 0.2, 0], [0.26, 0.6, 0.18], '#efe6d4');
          pen.part(child(f, [0, 2.2, 0.9], 0.5, 0, 0), 'box', [0, 0.4, 0], [0.6, 1.2, 0.6], '#efe6d4');
          var h2 = child(f, [0, 3.0, 1.3], 0.15 + Math.sin(t * 0.9) * 0.15, Math.sin(t * 0.6) * 0.6, 0);
          pen.part(h2, 'box', [0, 0.1, 0.3], [0.7, 0.72, 1.1], '#efe6d4'); pen.part(h2, 'box', [0, -0.18 + chew, 0.72], [0.5, 0.26, 0.5], '#e0d4be'); pen.part(h2, 'box', [0, -0.55, 0.72], [0.2, 0.6, 0.12], '#d8ccb4');
          for (var e2 = -1; e2 <= 1; e2 += 2) {
            pen.part(h2, 'box', [e2 * 0.22, 0.75, -0.02], [0.18, 0.8, 0.18], '#8a7a62', { rx: -0.6 }); pen.part(h2, 'box', [e2 * 0.52, 0.22, 0.02], [0.5, 0.16, 0.24], '#d8ccb4', { rz: e2 * -0.3 });
            pen.part(h2, 'box', [e2 * 0.36, 0.24, 0.42], [0.03, 0.16, 0.2], '#ffd84a', { m: 'neon' });
          }
          pen.part(h2, 'box', [0.1, -0.22 + chew, 1.1], [0.6, 0.5, 0.05], '#efe2c0', { rz: 0.2 + chew });
        }
      };
    });

    /* The gibbet over the Strand, and the parrot in it, who only sells the
       lottery tickets. */
    Rigs.register('hulltown_gibbet', function (spec) {
      return {
        blocks: true, radius: 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, 0], Math.sin(t * 1.1) * 0.05, Math.sin(t * 0.37) * 0.5, Math.sin(t * 0.9 + 1) * 0.06), h = spec.h || 3;
          pen.part(f, 'box', [0, -h / 2, 0], [0.12, h, 0.12], '#3a3a42');
          for (var k = 0; k < 8; k++) { var a = k * TAU / 8; pen.part(f, 'box', [Math.sin(a) * 1.0, -h - 1.8, Math.cos(a) * 1.0], [0.1, 3.4, 0.1], '#4a4a54'); }
          pen.part(f, 'box', [0, -h - 0.1, 0], [2.2, 0.14, 2.2], '#4a4a54'); pen.part(f, 'box', [0, -h - 3.5, 0], [2.3, 0.18, 2.3], '#4a4a54');
          parrot(pen, child(f, [0, -h - 3.4, 0], 0, Math.sin(t * 0.7) * 0.8, 0, 1.1), t, 3);
          pen.part(f, 'box', [0, -h - 4.3, 1.1], [2.4, 1.2, 0.1], '#efe2c0', { dec: 'hulltown_lottery' });
        }
      };
    });

    // ---------------------------------------------------------- the machines
    /* The ropewalk at work: three strands on their hooks at the jack, the
       top cart coming down the walk laying them into one behind it. */
    Rigs.register('hulltown_ropewalk', function (spec) {
      var a = spec.p, b = spec.q;
      return {
        radius: Math.abs(b[0] - a[0]) / 2 + 30, at: [(a[0] + b[0]) / 2, a[1], a[2]],
        draw: function (pen, t) {
          if (pen.eye && (Math.abs(pen.eye[1] - a[1]) > 14 || Math.abs(pen.eye[2] - a[2]) > 40)) return;
          var u = (t * 0.028) % 1, x = lerp(b[0] - 4, a[0] + 8, u), y = a[1], z = a[2], spin = t * 7;
          // the jack and its wheel
          pen.part(frame([a[0], y, z], 0, 1), 'box', [0, -1.8, 0], [1.0, 3.6, 2.6], '#7a583e');
          var w = child(frame([a[0] - 0.7, y + 0.2, z], Math.PI / 2, 1), [0, 0, 0], 0, 0, spin * 0.4);
          pen.part(w, 'torus', [0, 0, 0], [3.6, 1.6, 3.6], '#9a6a42', { rx: Math.PI / 2 });
          for (var k = 0; k < 4; k++) pen.part(w, 'box', [0, 0, 0], [0.2, 3.4, 0.2], '#9a6a42', { rz: k * Math.PI / 4 });
          for (k = 0; k < 3; k++) {
            var g = k * TAU / 3 + spin, p0 = [a[0] + 0.6, y + Math.sin(k * TAU / 3) * 0.7 + 0.3, z + Math.cos(k * TAU / 3) * 0.8];
            pen.rod(p0, [x - 0.8, y + Math.sin(g * 0.02 + k * TAU / 3) * 0.3 + 0.2, z + Math.cos(g * 0.02 + k * TAU / 3) * 0.3], 0.16, ['#e4cb96', '#d2b684', '#c4a670'][k]);
            pen.part(child(frame(p0, 0, 1), [0, 0, 0], spin, 0, 0), 'box', [-0.3, 0, 0], [0.2, 0.7, 0.2], '#4a4a54');
          }
          // the cart, the new rope behind it, twist on twist
          pen.part(frame([x, y, z], 0, 1), 'cone', [0, 0.2, 0], [1.3, 1.6, 1.3], '#9a6a42', { rz: Math.PI / 2 });
          pen.part(frame([x, y, z], 0, 1), 'box', [0, -1.6, 0], [2.0, 0.4, 1.8], '#7a583e');
          pen.part(frame([x, y, z], 0, 1), 'box', [0, -0.8, 0], [0.5, 1.8, 0.5], '#7a583e');
          for (var e = -1; e <= 1; e += 2) for (var q = -1; q <= 1; q += 2) pen.part(frame([x + q * 0.7, y - 1.98, z + e * 0.95], 0, 1), 'cyl', [0, 0, 0], [0.9, 0.2, 0.9], '#4a4a54', { rx: Math.PI / 2, m: 'metal' });
          var n = Math.max(1, Math.floor((b[0] - x) / 2.2));
          for (k = 0; k < n; k++) {
            var xx = x + 1 + (b[0] - x - 1) * (k + 0.5) / n;
            pen.part(child(frame([xx, y + 0.2, z], Math.PI / 2, 1), [0, 0, 0], 0, 0, spin * 0.3 + k * 0.9), 'box', [0, 0, 0], [0.42, 0.42, (b[0] - x) / n + 0.05], k % 2 ? '#d2b684' : '#c4a670');
          }
          var M = global.Mannequin, F = global.PBFolk;
          if (M && F) {
            var o = M.merge(F.walk(-x, 0.4), dress({ hat: 'flatcap' }), { t: t }); o.aimL = [0.5, 0.6, 1.5]; o.aimR = [-0.5, 0.6, 1.5];
            person(pen, frame([x + 2.6, y - 3.0, z], -Math.PI / 2, 1), o);
            var o2 = M.merge(M.idle(t, 2), dress({ hat: 'bandana', hatColour: '#35899e' }), { t: t }); o2.aimR = [-0.3, 1.2 + Math.sin(spin * 0.4) * 0.8, 1.4 + Math.cos(spin * 0.4) * 0.4]; o2.lean = 0.12;
            person(pen, frame([a[0] - 2.6, y - 3.0, z + 0.4], Math.PI / 2, 1), o2);
          }
        }
      };
    });

    /* The crucible on the foundry's crane: over the furnace, round to a
       mould, tipped, and back; the metal running, sparks going up. */
    Rigs.register('hulltown_crucible', function (spec, ctx) {
      var a = spec.p, b = spec.q, poured = -1;
      return {
        radius: 40,
        update: function (dt, t) {
          var c = Math.floor(t / 12), u = (t % 12) / 12;
          if (u > 0.45 && u < 0.6 && poured !== c) { poured = c; if (near(ctx, a, 45) && ctx.sound) ctx.sound('pb_hulltown_pour', b, 0.7); }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var u = (t % 12) / 12, k = u < 0.3 ? 0 : u < 0.42 ? smooth((u - 0.3) / 0.12) : u < 0.7 ? 1 : u < 0.82 ? 1 - smooth((u - 0.7) / 0.12) : 0;
          var tip = u > 0.44 && u < 0.68 ? smooth(clamp((u - 0.44) / 0.06, 0, 1)) * (1 - smooth(clamp((u - 0.62) / 0.06, 0, 1))) : 0;
          var p = [lerp(a[0], b[0], k), lerp(a[1], b[1], k) - Math.sin(k * Math.PI) * -1.0, lerp(a[2], b[2], k)], top = [p[0], spec.top || a[1] + 6, p[2]];
          pen.rod(top, [p[0], p[1] + 1.4, p[2]], 0.12, '#4a4a54', { m: 'metal' });
          var f = child(frame(p, 0, 1), [0, 0, 0], 0, 0, tip * 1.25 + Math.sin(t * 1.4) * 0.04);
          pen.part(f, 'cyl', [0, 0, 0], [2.0, 2.0, 2.0], '#4a4048', { m: 'metal' }); pen.part(f, 'cyl', [0, 0.9, 0], [2.2, 0.3, 2.2], '#5a5058', { m: 'metal' });
          pen.part(f, 'cyl', [0, 1.02, 0], [1.7, 0.08, 1.7], tip > 0.6 ? '#ff7a2a' : '#ffd060', { m: 'neon' });
          if (tip > 0.4) {
            var lip = point(f, [-1.0, 1.0, 0]);
            pen.rod(lip, [lip[0] - 0.3, spec.floor || p[1] - 4, lip[2]], 0.36, '#ffc850', { m: 'neon' });
            for (var s = 0; s < 14; s++) {
              var q = (t * 1.7 + s / 14) % 1, g = s * 2.4;
              put(pen, 'box', lip[0] - 0.3 + Math.cos(g) * q * 2.6, (spec.floor || p[1] - 4) + Math.sin(q * Math.PI) * 2.4, lip[2] + Math.sin(g) * q * 2.6, 0.16, 0.16, 0.16, '#ffe08a', 1 - q, 2);
            }
          }
        }
      };
    });

    /* Molten lead falling down the shot tower, a bead at a time, into the
       tub: a hiss, a ring, a puff of steam. */
    Rigs.register('hulltown_shot', function (spec, ctx) {
      var h = spec.h || 26, hissed = 0;
      return {
        radius: 40,
        update: function (dt, t) { if (t - hissed > 1.6) { hissed = t; if (near(ctx, spec.p, 26) && ctx.sound) ctx.sound('pb_hulltown_hiss', spec.p, 0.5); } },
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 26; i++) {
            var u = (t * 0.62 + i / 26 + hash(i) * 0.02) % 1, y = h * (1 - u * u), a = hash(i * 3.1) * TAU, r = hash(i * 5.9) * 1.6;
            put(pen, 'sph', spec.p[0] + Math.cos(a) * r, spec.p[1] + y, spec.p[2] + Math.sin(a) * r, 0.2, 0.26 + u * 0.3, 0.2, u < 0.5 ? '#ffd880' : u < 0.8 ? '#ff9a4a' : '#c8d0d8', 1, 2);
          }
          for (i = 0; i < 5; i++) {
            var v = (t * 0.5 + i / 5) % 1;
            put(pen, 'sph', spec.p[0] + Math.sin(i * 2.4) * 1.2, spec.p[1] + 0.3 + v * 4, spec.p[2] + Math.cos(i * 2.4) * 1.2, 0.7 + v * 1.8, 0.7 + v * 1.4, 0.7 + v * 1.8, '#dfe8ec', 0.26 * (1 - v));
            put(pen, 'torus', spec.p[0], spec.p[1] + 0.1, spec.p[2], 1 + v * 3, 0.1, 1 + v * 3, '#e8f8ff', 0.4 * (1 - v), 2);
          }
        }
      };
    });

    /* The harbour light: two beams going round, a mile long. */
    Rigs.register('hulltown_beam', function (spec) {
      return {
        radius: 500,
        draw: function (pen, t) {
          var a = t * 0.42, p = spec.p;
          for (var e = 0; e < 2; e++) {
            var yaw = a + e * Math.PI, dx = Math.sin(yaw), dz = Math.cos(yaw);
            for (var k = 0; k < 3; k++) {
              var L = 150 - k * 40;
              pen.rod([p[0] + dx * L, p[1] - k * 0.1, p[2] + dz * L], p, 22 - k * 7, '#ffeec0', { m: 'neon', a: 0.045 }, 'cone');
            }
            put(pen, 'box', p[0] + dx * 3.4, p[1], p[2] + dz * 3.4, 3.0, 3.4, 0.3, '#fffbe6', 1, 2, 0, yaw, 0);
          }
        }
      };
    });

    /* The great bilge pump: the beam rocking, the rods up and down, water
       coming out of the spout in gulps. */
    Rigs.register('hulltown_pump', function (spec, ctx) {
      var last = 0;
      return {
        radius: 30,
        update: function (dt, t) { if (t - last > 2.9) { last = t; if (near(ctx, spec.p, 32) && ctx.sound) ctx.sound('pb_hulltown_pump', spec.p, 0.6); } },
        draw: function (pen, t) {
          if (!pen.near) return;
          var a = Math.sin(t * 2.17) * 0.26, f = frame(spec.p, 0, 1), b = child(f, [0, 0, 0], 0, 0, a);
          pen.part(b, 'box', [0, 0, 0], [10.4, 0.7, 0.8], '#8a5a3c'); pen.part(f, 'cyl', [0, 0, 0], [0.9, 1.6, 0.9], '#dc963c', { rx: Math.PI / 2, m: 'metal' });
          for (var e = -1; e <= 1; e += 2) {
            var tip = point(b, [e * 3.6, -0.3, 0]);
            pen.rod(tip, [spec.p[0] + e * 3.6, tip[1] - 2.6, spec.p[2]], 0.34, '#c8ccd2', { m: 'metal' });
            pen.part(b, 'box', [e * 5.0, 0, 0], [0.8, 1.2, 1.2], '#4a4a54');
          }
          var g = Math.max(0, Math.sin(t * 2.17 + 0.6));
          if (g > 0.1 && spec.q) for (var k = 0; k < 6; k++) { var u = (t * 1.8 + k / 6) % 1; put(pen, 'box', spec.q[0], spec.q[1] - u * u * 2.6, spec.q[2] + u * 2.2, 0.7 * g, 0.5, 0.6, '#7ff0c8', 0.6, 2); }
        }
      };
    });

    /* The rope lift: barrels and crates going up the city's side on an
       endless rope, over the wheel at the top and down the other side. */
    Rigs.register('hulltown_hoist', function (spec) {
      var h = spec.h || 22, n = spec.n || 6, yaw = spec.yaw || 0;
      return {
        radius: h + 20,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 190) return;
          var f = frame(spec.p, yaw, 1), run = (t * 1.5) % (2 * h);
          pen.part(child(f, [0, h + 0.4, 0], 0, 0, t * 1.2), 'cyl', [0, 0, 0], [2.4, 0.5, 2.4], '#8a5a3c', { rx: Math.PI / 2 });
          for (var e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * 1.2, h / 2, 0], [0.12, h, 0.12], '#d2b684');
          for (var i = 0; i < n; i++) {
            var s = (run + i * 2 * h / n) % (2 * h), up = s < h, y = up ? s : 2 * h - s, c = child(f, [up ? -1.2 : 1.2, y, 0], 0, 0, Math.sin(t * 1.4 + i) * 0.07);
            if (y < 0.6 || y > h - 0.6) continue;
            pen.part(c, 'box', [0, 0.6, 0], [0.1, 1.2, 0.1], '#d2b684');
            if (i % 3 === 0) { pen.part(c, 'cyl', [0, -0.9, 0], [1.5, 1.8, 1.5], '#9a6a42'); pen.part(c, 'cyl', [0, -0.5, 0], [1.58, 0.16, 1.58], '#4a4a54'); pen.part(c, 'cyl', [0, -1.3, 0], [1.58, 0.16, 1.58], '#4a4a54'); }
            else if (i % 3 === 1) pen.part(c, 'box', [0, -0.8, 0], [1.5, 1.5, 1.5], '#b98a5a', { dec: 'planks' });
            else { pen.part(c, 'box', [0, -0.7, 0], [1.3, 0.3, 1.3], '#7a583e'); pen.part(c, 'box', [0, -0.35, 0], [0.7, 0.5, 0.7], '#ff9a2e'); pen.part(c, 'box', [0.3, -0.2, 0.2], [0.5, 0.5, 0.5], '#ffdb52'); }
          }
        }
      };
    });

    /* The scales of justice over the bench: an anchor in one pan, a duck in
       the other, and it is the duck that is heavier. */
    Rigs.register('hulltown_scales', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0, 1), a = 0.17 + Math.sin(t * 0.8) * 0.06, h = spec.h || 4;
          pen.part(f, 'box', [0, h / 2, 0], [0.16, h, 0.16], '#dc963c', { m: 'metal' });
          var b = child(f, [0, 0, 0], 0, 0, a);
          pen.part(b, 'box', [0, 0, 0], [9.0, 0.36, 0.36], '#ffb63e', { m: 'metal' }); pen.part(f, 'sph', [0, 0, 0], [1.0, 1.0, 1.0], '#ffb63e', { m: 'metal' });
          for (var e = -1; e <= 1; e += 2) {
            var p = point(b, [e * 4.4, 0, 0]), q = child(frame(p, 0, 1), [0, 0, 0], 0, 0, Math.sin(t * 1.1 + e) * 0.05);
            for (var k = 0; k < 3; k++) { var g = k * TAU / 3; pen.rod(p, point(q, [Math.cos(g) * 1.3, -3.4, Math.sin(g) * 1.3]), 0.06, '#dc963c'); }
            pen.part(q, 'cyl', [0, -3.5, 0], [3.0, 0.22, 3.0], '#ffb63e', { m: 'metal' });
            if (e > 0) {
              pen.part(q, 'box', [0, -2.4, 0], [0.34, 2.2, 0.34], '#6a7078', { m: 'metal' }); pen.part(q, 'box', [0, -3.1, 0], [1.8, 0.34, 0.34], '#6a7078', { m: 'metal' }); pen.part(q, 'box', [0, -1.7, 0], [1.3, 0.24, 0.24], '#7a583e');
            } else {
              pen.part(q, 'box', [0, -3.0, 0], [1.0, 0.8, 1.4], '#ffdb52'); pen.part(q, 'box', [0, -2.4, 0.5], [0.66, 0.66, 0.66], '#ffdb52'); pen.part(q, 'box', [0, -2.45, 0.96], [0.4, 0.16, 0.4], '#ff8a2a'); pen.part(q, 'box', [0.34, -2.3, 0.62], [0.04, 0.14, 0.14], '#1b1820'); pen.part(q, 'box', [-0.34, -2.3, 0.62], [0.04, 0.14, 0.14], '#1b1820');
            }
          }
        }
      };
    });

    /* Punts about the harbour, a lantern on a pole in the bow of each and
       somebody at the sweep. */
    Rigs.register('hulltown_punts', function (spec) {
      var P = spec.walk_path || [], total = 0, legs = [], k0 = spec.seed || 0;
      for (var i = 1; i < P.length; i++) { var L = Math.hypot(P[i][0] - P[i - 1][0], P[i][2] - P[i - 1][2]); legs.push([total, L]); total += L; }
      return {
        radius: total / 2 + 30,
        draw: function (pen, t) {
          if (!total) return;
          var s = (t * (1.9 + (k0 % 3) * 0.3) + k0 * 31) % total, i2 = 0;
          while (i2 < legs.length - 1 && s > legs[i2][0] + legs[i2][1]) i2++;
          var a = P[i2], b = P[i2 + 1], q = (s - legs[i2][0]) / legs[i2][1], p = [lerp(a[0], b[0], q), -0.85 + Math.sin(t * 1.3 + k0) * 0.08, lerp(a[2], b[2], q)];
          if (pen.away(p) > 200) return;
          var want = Math.atan2(b[0] - a[0], b[2] - a[2]), nx = P[(i2 + 2) % P.length], turn = q > 0.82 ? smooth((q - 0.82) / 0.18) * 0.5 : 0;
          if (nx) want += wrap(Math.atan2(nx[0] - b[0], nx[2] - b[2]) - want) * turn;
          var f = child(frame(p, want, 1), [0, 0, 0], Math.sin(t * 1.1 + k0) * 0.03, 0, Math.sin(t * 0.9 + k0) * 0.05), c = ['#c8443a', '#35899e', '#eead44', '#368660'][k0 % 4];
          pen.part(f, 'box', [0, 0.3, 0], [2.8, 0.9, 8.4], c); pen.part(f, 'box', [0, 0.78, 0], [3.0, 0.14, 8.6], '#efe2c0'); pen.part(f, 'box', [0, 0.82, 0], [2.3, 0.12, 7.8], '#4a372a');
          pen.part(f, 'box', [0, 0.5, 4.8], [2.0, 0.7, 1.4], c, { rx: -0.3 }); pen.part(f, 'box', [0, 0.5, -4.8], [2.0, 0.7, 1.4], c, { rx: 0.3 });
          pen.part(f, 'box', [0, 2.2, 4.4], [0.16, 3.2, 0.16], '#7a583e'); pen.part(f, 'box', [0, 3.4, 4.9], [0.6, 0.9, 0.6], '#ffcf7a', { m: 'neon' }); pen.part(f, 'box', [0, 3.95, 4.9], [0.8, 0.18, 0.8], '#34302e');
          for (var e = 0; e < 3; e++) pen.part(f, 'box', [(e % 2 ? 0.5 : -0.5), 1.3, 0.4 + e * 1.0], [1.1, 0.9, 0.9], ['#9a6a42', '#b98a5a', '#c8a86a'][e]);
          var M = global.Mannequin;
          if (M && pen.near) {
            var st = Math.sin(t * 1.5 + k0), o = M.merge(M.idle(t, k0), dress({ hat: k0 % 2 ? 'straw' : 'sou' }), { t: t });
            o.lean = 0.12 + st * 0.12; o.aimL = [0.3, 1.2 + st * 0.2, 1.5]; o.aimR = [-0.5, 1.0 + st * 0.2, 1.4];
            var fr = person(pen, child(f, [0, 0.86, -3.0], 0, Math.PI + 0.5, 0), o);
            if (fr) pen.rod(fr.hand.l.p, point(f, [2.4 + st * 1.2, -1.2, -5.4]), 0.18, '#7a583e');
          }
          put(pen, 'box', p[0], -0.93, p[2] - Math.cos(want) * 0, 4.4, 0.03, 10.4, '#8fd0dc', 0.16, 2, 0, want, 0);
        }
      };
    });
  }

  // ============================================================ the Black Spot
  /* The client half of the twist: the gull that brings it, whoever has it
     (marked for all to see, through walls too), the gold that they and their
     crew can suddenly see, the clock, and the hands. */
  var EXT = global.PBTwists = global.PBTwists || { kinds: {}, register: function (kind, def) { this.kinds[kind] = def; } };
  var SPOT = null;
  var spotReset = function () {
    SPOT = { who: 0, at: 0, until: 0, of: 20, gull: null, drag: null, zap: null, beat: 0, tick: 0, n: 0 };
  };
  spotReset();
  var TOUCH = 4.6;

  /* Something put right in front of the eye, in the direction of a place, so
     that no wall is in the way of it: [x, y, z] and how big a unit is there. */
  var through = function (E, p, d) {
    var v = [p[0] - E[0], p[1] - E[1], p[2] - E[2]], n = Math.hypot(v[0], v[1], v[2]) || 1;
    return { p: [E[0] + v[0] / n * d, E[1] + v[1] / n * d, E[2] + v[2] / n * d], far: n };
  };

  /* A hand of bones up through the floor: the wrist, the palm, four fingers
     and a thumb, closing (``grip`` 0 open, 1 shut). */
  var boneHand = function (pen, f, grip, s) {
    var R = global.Rigs, B = '#efe8d4', D = '#c8bfa6', g = R.child(f, [0, 0, 0], 0, 0, 0, s || 1);
    pen.part(g, 'box', [-0.18, -0.9, 0], [0.26, 2.2, 0.26], D); pen.part(g, 'box', [0.18, -0.9, 0], [0.26, 2.2, 0.26], B);
    pen.part(g, 'box', [0, 0.45, 0], [1.1, 0.9, 0.34], B);
    for (var k = 0; k < 4; k++) {
      var q = R.child(g, [-0.42 + k * 0.28, 0.9, 0], grip * 1.1, 0, 0);
      for (var j = 0; j < 3; j++) {
        pen.part(q, 'box', [0, 0.26, 0], [0.2, 0.46, 0.2], j % 2 ? D : B);
        q = R.child(q, [0, 0.52, 0], grip * 0.9, 0, 0);
      }
    }
    var th = R.child(g, [0.6, 0.35, 0], grip * 0.6, 0, -0.9 + grip * 0.5);
    pen.part(th, 'box', [0, 0.28, 0], [0.22, 0.5, 0.22], B); pen.part(R.child(th, [0, 0.54, 0], grip * 0.7, 0, 0), 'box', [0, 0.22, 0], [0.2, 0.42, 0.2], D);
  };

  EXT.register('blackspot', {
    text: { warn: 'THE HARBOUR BELL IS TOLLING', warnSub: "The Harbourmaster's gull has a scrap of black paper for somebody...",
            on: 'THE BLACK SPOT!', onSub: 'Whoever has it must touch a rival before the time runs out -- or be taken',
            off: 'The bell falls silent -- for now', colour: '#ffb04a', chip: 'BLACK SPOT' },
    map: spotReset,
    reset: spotReset,
    message: function (msg, api) {
      if (msg.k !== 'tw_spot') return;
      var t = api.now(), me = api.client.myId, S = SPOT, parts, p, nameOf = function (id) { return api.esc(api.nameOf(id)); };
      if (msg.s === 'bell') {
        spotReset();
        if (!msg.quiet) [0, 1100, 2200].forEach(function (ms) { api.client.audio.later(ms, function () { api.client.audio.play('pb_hulltown_toll', { volume: 0.7 }); }); });
      } else if (msg.s === 'gull') {
        var a = hash(t) * TAU;
        S.gull = { who: msg.who, t0: t, T: msg['in'] || 1.9, from: [Math.sin(a) * 46, 30, Math.cos(a) * 46] };
        p = api.playerPos(msg.who);
        if (p) api.playAt('pb_hulltown_gull', p, 1);
        if (msg.who === me) api.banner('A GULL IS MAKING FOR YOU', 'It has something in its beak...', 'bad', 1800);
      } else if (msg.s === 'give') {
        var was = S.who;
        S.who = msg.who; S.at = t; S.until = t + (msg.left || 20); S.of = msg.of || 20; S.n = msg.n || S.n;
        S.beat = 0; S.tick = 0;
        p = api.playerPos(msg.who);
        if (msg.by && msg.how !== 'gull') {
          var from = api.playerPos(msg.by);
          if (from && p) S.zap = { a: from.slice(), b: p.slice(), t0: t };
          if (p) api.playAt('pb_hulltown_pass', p, 1);
        }
        if (msg.who === me) {
          api.banner('YOU HAVE THE BLACK SPOT!', 'Touch a rival to pass it on -- ' + Math.ceil(msg.left || 20) + ' seconds', 'bad', 2600);
          api.flash('rgba(10,0,20,0.6)', 380); api.shake(0.5, 0.4);
          api.client.audio.play('pb_hulltown_given', { volume: 0.9 });
        } else if (msg.by === me) {
          api.banner('PASSED ON!', nameOf(msg.who) + ' has it now -- run', 'good', 1900);
          api.client.audio.play('pb_hulltown_laugh', { volume: 0.5 });
        } else if (p && Math.hypot(api.myPos()[0] - p[0], api.myPos()[2] - p[2]) < 60 || was === 0) {
          api.toast(nameOf(msg.who) + ' has the Black Spot' + (api.teamOf(msg.who) === api.myTeam() ? ' -- and your crew can see the gold' : ' -- keep away from them'),
                    api.teamOf(msg.who) === api.myTeam() ? 'good' : 'bad');
        }
      } else if (msg.s === 'drag') {
        S.who = 0;
        S.drag = { who: msg.who, p: msg.p, t0: t, T: msg.t || 1.5 };
        api.playAt('pb_hulltown_drag', msg.p, 1);
        if (msg.who === me) { api.banner('TIME IS UP', 'The Black Spot has come to collect', 'bad', 2400); api.shake(1, 1.4); api.flash('rgba(0,0,0,0.75)', 1500); }
      } else if (msg.s === 'burst') {
        if (S.drag) S.drag.gone = t;
        api.playAt('pb_hulltown_burst', msg.p, 1);
        parts = api.particles();
        if (parts) {
          parts.burst('explosion', [msg.p[0], msg.p[1] + 1, msg.p[2]], { radius: 3 });
          for (var i = 0; i < 46; i++) {
            var b = Math.random() * TAU, sp = 3 + Math.random() * 11;
            parts.spawn({ p: [msg.p[0], msg.p[1] + 1, msg.p[2]], v: [Math.cos(b) * sp, 12 + Math.random() * 16, Math.sin(b) * sp], life: 1.5, size: 0.5, grow: -0.2,
              gravity: -42, spin: 7, blend: i % 3 ? 'normal' : 'add', shape: 'spark', colors: i % 4 ? ['#ffd040', '#fff0b0', '#e8a020'] : ['#7a3ae0', '#c08aff'] });
          }
        }
        if (Math.hypot(api.myPos()[0] - msg.p[0], api.myPos()[2] - msg.p[2]) < 90 && msg.who !== me) api.toast('The Black Spot has taken ' + nameOf(msg.who) + ' -- cursed gold!', 'good');
      } else if (msg.s === 'gone') {
        S.who = 0;
      }
    },
    draw: function (r, dt, time, api) {
      var R = global.Rigs, S = SPOT, t = api.now(), E = api.eye(), tw = (api.ax() || {}).tw || {};
      if (!R || !S) return;
      var pen = new R.Pen(r), put3 = api.put;
      pen.near = true; pen.eye = E;
      // (somebody who joined in the middle of it knows from the snapshots)
      if (tw.who && !S.who && !S.drag) { S.who = tw.who; S.at = t; S.until = t + (tw.left || 10); }
      if (tw.who && tw.left !== undefined && Math.abs(S.until - t - tw.left) > 0.6) S.until = t + tw.left;
      // ---- the gull, in over the roofs, and off again when it has let go
      if (S.gull) {
        var G = S.gull, u = (t - G.t0) / G.T, to = api.playerPos(G.who) || G.last;
        if (to) G.last = to.slice();
        if (!to || u > 2.4) S.gull = null;
        else {
          var k = u < 1 ? u : 1, e = k * k * (3 - 2 * k), gp, yaw, away = u > 1 ? (u - 1) * 34 : 0;
          gp = [to[0] + G.from[0] * (1 - e) - G.from[0] / 46 * away, to[1] + 9 + G.from[1] * (1 - e) + away * 0.55, to[2] + G.from[2] * (1 - e) - G.from[2] / 46 * away];
          yaw = Math.atan2(-G.from[0], -G.from[2]);
          pen.blocks = true;
          if (global.PBHullGull) global.PBHullGull(pen, R.child(R.frame(gp, yaw, 1), [0, 0, 0], u < 1 ? 0.35 : -0.3, 0, Math.sin(t * 2) * 0.1), Math.sin(t * 13) * 0.7, u < 1 ? function (q, f) {
            q.part(f, 'box', [0, -0.3, 0.1], [0.9, 1.0, 0.06], '#efe2c0'); q.part(f, 'box', [0, -0.3, 0.16], [0.5, 0.5, 0.06], '#0a0810');
          } : null, 1.9);
          pen.blocks = false;
          if (u < 1) put3(r, 'cyl', to[0], to[1] + 0.12, to[2], 0, 0, 0, 7 * (1.4 - k * 0.7), 0.05, 7 * (1.4 - k * 0.7), '#0a0614', 0.25 + 0.3 * k, 0, 0);
        }
      }
      // ---- it changing hands
      if (S.zap) {
        var z = (t - S.zap.t0) / 0.4;
        if (z > 1) S.zap = null;
        else for (var q = 0; q < 7; q++) {
          var v = clamp(z * 1.4 - q * 0.05, 0, 1);
          put3(r, 'sph', lerp(S.zap.a[0], S.zap.b[0], v), lerp(S.zap.a[1], S.zap.b[1], v) + 3.4 + Math.sin(v * Math.PI) * 2, lerp(S.zap.a[2], S.zap.b[2], v), 0, 0, 0,
                    0.9 - q * 0.1, 0.9 - q * 0.1, 0.9 - q * 0.1, q ? '#5a1aa0' : '#0a0614', 1 - z * 0.6, q ? 2 : 0, 0);
        }
      }
      // ---- whoever has it
      var pos = S.who ? api.playerPos(S.who) : null, left = Math.max(0, S.until - t);
      if (pos) {
        var mine = S.who === api.client.myId, hurry = 1 - clamp(left / 20, 0, 1), pulse = 0.5 + 0.5 * Math.sin(t * (5 + hurry * 14));
        if (!mine || api.client.thirdPerson) {
          put3(r, 'cyl', pos[0], pos[1] + 30, pos[2], 0, 0, 0, 2.6, 60, 2.6, '#1a0630', 0.42, 0, 0);
          put3(r, 'cyl', pos[0], pos[1] + 30, pos[2], 0, 0, 0, 3.6 + pulse * 0.5, 60, 3.6 + pulse * 0.5, '#9a4aff', 0.10 + 0.08 * pulse, 2, 1);
          // the Spot itself, turning over their head
          var fc = E ? Math.atan2(E[0] - pos[0], E[2] - pos[2]) : t, pf = R.child(R.frame([pos[0], pos[1] + 8.1 + Math.sin(t * 2.4) * 0.25, pos[2]], fc + Math.sin(t * 1.9) * 0.5, 1), [0, 0, 0], 0, 0, Math.sin(t * 1.3) * 0.12);
          pen.part(pf, 'box', [0, 0, 0], [1.9, 2.1, 0.08], '#efe2c0', { dec: 'hulltown_spot' });
          pen.part(pf, 'box', [0, 0, -0.06], [1.9, 2.1, 0.06], '#efe2c0', { dec: 'hulltown_spot', ry: Math.PI });
        }
        put3(r, 'torus', pos[0], pos[1] + 0.25, pos[2], 0, t * 2, 0, TOUCH * 2, 0.9, TOUCH * 2, '#9a4aff', 0.35 + 0.4 * pulse, 2, 1);
        put3(r, 'cyl', pos[0], pos[1] + 0.1, pos[2], 0, 0, 0, TOUCH * 1.9, 0.05, TOUCH * 1.9, '#0a0614', 0.32, 0, 0);
        // drips of it where they have been
        if (api.particles() && Math.random() < 0.5) {
          api.particles().spawn({ p: [pos[0] + (Math.random() - 0.5) * 2, pos[1] + 1 + Math.random() * 4, pos[2] + (Math.random() - 0.5) * 2], v: [0, 2.2, 0], life: 0.9, size: 0.7, grow: -0.4,
            gravity: 0, spin: 2, blend: 'normal', shape: 'smoke', colors: ['#1a0630', '#3a1260', '#0a0614'] });
        }
        if (!mine && E) {
          var far = through(E, [pos[0], pos[1] + 8.1, pos[2]], 3);
          if (far.far > 14) {
            var sz = clamp(0.13 - far.far * 0.0003, 0.07, 0.12);
            put3(r, 'sph', far.p[0], far.p[1], far.p[2], 0, 0, 0, sz * 1.35, sz * 1.35, sz * 1.35, '#9a4aff', 0.55 + 0.4 * pulse, 2, 1);
            put3(r, 'sph', far.p[0], far.p[1], far.p[2], 0, 0, 0, sz, sz, sz, '#07040c', 1, 0, 0);
          }
          if (r.queueTag) r.queueTag('pb_blackspot', 'THE BLACK SPOT', '#d8a8ff', Math.ceil(left) + 's', far.far > 14 ? [far.p[0], far.p[1] + 0.19, far.p[2]] : [pos[0], pos[1] + 10.6, pos[2]], far.far > 14 ? 0.085 : 1.1);
        }
        // ---- what it is good for: its bearer's crew sees the gold through the walls
        if (E && api.teamOf(S.who) === api.myTeam()) {
          var items = api.items(), list = [];
          Object.keys(items).forEach(function (id) { var it = items[id], d = Math.hypot(it.p[0] - E[0], it.p[1] - E[1], it.p[2] - E[2]); if (d > 9 && d < 190) list.push([d, it]); });
          list.sort(function (a, b) { return a[0] - b[0]; });
          for (var i = 0; i < Math.min(26, list.length); i++) {
            var it = list[i][1], g2 = through(E, [it.p[0], it.p[1] + 1.2, it.p[2]], 2.6), big = it.kind === 'chest' || it.kind === 'idol' ? 1.6 : it.kind === 'gem' ? 1.2 : 0.9;
            var s2 = (0.046 - 0.00014 * list[i][0]) * big;
            put3(r, 'box', g2.p[0], g2.p[1], g2.p[2], 0.7, t * 1.6 + i, 0.6, s2, s2, s2, it.kind === 'gem' ? '#5af0d0' : '#ffd040', 0.9, 2, 1);
          }
        }
        // ---- the clock, in the ears of whoever has it
        if (mine) {
          var gap = left > 10 ? 1.0 : left > 5 ? 0.62 : 0.34;
          if (t - S.beat > gap) { S.beat = t; api.client.audio.play('pb_hulltown_heart', { volume: 0.45 + 0.5 * hurry }); if (left < 5) api.flash('rgba(40,0,70,0.28)', 200); }
        } else if (left < 5 && t - S.tick > 1) {
          S.tick = t; api.playAt('pb_hulltown_tick', pos, 0.8);
        }
      }
      // ---- the hands
      if (S.drag) {
        var D = S.drag, w = t - D.t0, up = smooth(clamp(w / 0.3, 0, 1)), sink = D.gone ? smooth(clamp((t - D.gone) / 0.6, 0, 1)) : 0;
        if (D.gone && t - D.gone > 0.8 || w > D.T + 2) S.drag = null;
        else {
          var hole = 5.4 * up * (1 - sink);
          put3(r, 'cyl', D.p[0], D.p[1] + 0.11, D.p[2], 0, 0, 0, hole, 0.06, hole, '#050308', 1, 0, 0);
          put3(r, 'torus', D.p[0], D.p[1] + 0.16, D.p[2], 0, t * 3, 0, hole * 1.06, 0.7, hole * 1.06, '#9a4aff', 0.8, 2, 1);
          for (var h = 0; h < 6; h++) {
            var an = h * TAU / 6 + 0.3, rise = up * (1 - sink), grab = smooth(clamp((w - 0.25) / 0.35, 0, 1)), pull = smooth(clamp((w - 0.7) / 0.8, 0, 1));
            var hp = [D.p[0] + Math.sin(an) * (2.3 - grab * 1.1), D.p[1] - 2.4 + rise * (3.4 + (h % 3) * 0.9) - pull * 1.8 + Math.sin(t * 17 + h) * 0.07, D.p[2] + Math.cos(an) * (2.3 - grab * 1.1)];
            boneHand(pen, R.child(R.frame(hp, an + Math.PI, 1), [0, 0, 0], grab * 0.45, 0, 0), grab, 1.15);
          }
          if (api.particles() && Math.random() < 0.8) {
            api.particles().spawn({ p: [D.p[0] + (Math.random() - 0.5) * 4, D.p[1] + 0.3, D.p[2] + (Math.random() - 0.5) * 4], v: [0, 3 + Math.random() * 4, 0], life: 1.1, size: 1.3, grow: 0.8,
              gravity: 0, spin: 1, blend: 'normal', shape: 'smoke', colors: ['#1a0630', '#3a1260', '#5a2a8a'] });
          }
        }
      }
    },
    moveScale: function (api) {
      var me = api.client.myId;
      if (SPOT && SPOT.drag && SPOT.drag.who === me && !SPOT.drag.gone) return 0;
      return SPOT && SPOT.who === me ? 1.15 : 1;
    },
    jumpScale: function (api) { return SPOT && SPOT.drag && SPOT.drag.who === api.client.myId && !SPOT.drag.gone ? 0 : 1; },
    prompt: function (api) {
      var S = SPOT, t = api.now(), me = api.client.myId;
      if (!S) return '';
      if (S.drag && S.drag.who === me) return 'The hands have you!';
      if (!S.who) return '';
      var left = Math.max(0, Math.ceil(S.until - t));
      if (S.who === me) return 'THE BLACK SPOT: ' + left + ' -- touch a rival to pass it on (you run faster, and your crew sees the gold)';
      var p = api.playerPos(S.who), q = api.myPos();
      if (p && Math.hypot(p[0] - q[0], p[2] - q[2]) < 16 && Math.abs(p[1] - q[1]) < 8) {
        var who = api.esc(api.nameOf(S.who));
        return api.teamOf(S.who) === api.myTeam() ? who + ' has the Black Spot -- do not get in arm\'s reach' : who + ' has the Black Spot -- KEEP AWAY (' + left + ')';
      }
      return '';
    }
  });
  if (T && T.registerPainter) {
    T.registerPainter('hulltown_spot', function (c) {
      var r = dice(7);
      c.fillStyle = '#e8d8b0'; c.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 18; i++) { c.fillStyle = 'rgba(120,80,30,' + (0.05 + r() * 0.08).toFixed(3) + ')'; c.beginPath(); c.arc(r() * 128, r() * 128, 5 + r() * 14, 0, TAU); c.fill(); }
      c.strokeStyle = 'rgba(90,50,20,0.7)'; c.lineWidth = 4; c.strokeRect(3, 3, 122, 122);
      c.fillStyle = '#07040c'; c.beginPath();
      for (i = 0; i <= 28; i++) { var a = i / 28 * TAU, q = 37 + Math.sin(a * 3) * 3 + r() * 4; c.lineTo(64 + Math.cos(a) * q, 62 + Math.sin(a) * q); }
      c.fill();
      c.fillRect(70, 92, 6, 20); c.fillRect(54, 90, 5, 13);
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    var toll = function (vol, f) {
      this.tone({ type: 'sine', freq: f, freqEnd: f * 0.995, dur: 2.6, gain: 0.20 * vol });
      this.tone({ type: 'sine', freq: f * 2.4, freqEnd: f * 2.39, dur: 1.7, gain: 0.08 * vol });
      this.tone({ type: 'triangle', freq: f * 3.01, freqEnd: f * 2.99, dur: 0.9, gain: 0.04 * vol });
      this.noise({ filter: 'bandpass', freq: 1800, freqEnd: 900, dur: 0.08, gain: 0.16 * vol });
    };
    GA.register('pb_hulltown_toll', function (vol) { toll.call(this, vol, 146); });
    GA.register('pb_twist_blackspot', function (vol) {
      toll.call(this, vol, 130);
      this.later(900, function () { toll.call(this, vol * 0.8, 123); });
      this.tone({ type: 'sawtooth', freq: 65, freqEnd: 49, dur: 2.2, gain: 0.07 * vol });
    });
    GA.register('pb_hulltown_gull', function (vol) {
      [0, 230, 430].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'sawtooth', freq: 1150 - i * 90, freqEnd: 620 - i * 40, dur: 0.24, gain: 0.07 * vol }); this.tone({ type: 'square', freq: 1700 - i * 90, freqEnd: 900, dur: 0.16, gain: 0.02 * vol }); });
      }, this);
    });
    GA.register('pb_hulltown_given', function (vol) {
      this.tone({ type: 'sawtooth', freq: 220, freqEnd: 82, dur: 0.9, gain: 0.13 * vol }); this.tone({ type: 'sawtooth', freq: 233, freqEnd: 87, dur: 0.9, gain: 0.10 * vol });
      this.noise({ filter: 'lowpass', freq: 700, freqEnd: 120, dur: 0.8, gain: 0.24 * vol });
    });
    GA.register('pb_hulltown_pass', function (vol) {
      this.noise({ filter: 'highpass', freq: 1400, freqEnd: 3800, dur: 0.16, gain: 0.3 * vol }); this.tone({ type: 'square', freq: 330, freqEnd: 760, dur: 0.14, gain: 0.07 * vol });
    });
    GA.register('pb_hulltown_laugh', function (vol) {
      [0, 130, 260, 390].forEach(function (ms, i) { this.later(ms, function () { this.tone({ type: 'sawtooth', freq: 300 - i * 24, freqEnd: 210 - i * 18, dur: 0.11, gain: 0.08 * vol }); }); }, this);
    });
    GA.register('pb_hulltown_heart', function (vol) {
      [0, 150].forEach(function (ms, i) { this.later(ms, function () { this.tone({ type: 'sine', freq: i ? 54 : 64, freqEnd: 38, dur: 0.15, gain: 0.5 * vol }); }); }, this);
    });
    GA.register('pb_hulltown_tick', function (vol) { this.tone({ type: 'square', freq: 1400, freqEnd: 1100, dur: 0.04, gain: 0.07 * vol }); });
    GA.register('pb_hulltown_drag', function (vol) {
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 90, dur: 1.5, gain: 0.5 * vol }); this.tone({ type: 'sawtooth', freq: 120, freqEnd: 36, dur: 1.5, gain: 0.14 * vol });
      for (var i = 0; i < 7; i++) this.later(90 + i * 170, function () { this.noise({ filter: 'highpass', freq: 2600, freqEnd: 1700, dur: 0.05, gain: 0.3 * vol }); });
    });
    GA.register('pb_hulltown_burst', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1600, freqEnd: 120, dur: 0.5, gain: 0.5 * vol });
      for (var i = 0; i < 9; i++) this.later(40 + i * 60, function () { this.tone({ type: 'triangle', freq: 1500 + Math.random() * 1400, freqEnd: 1300, dur: 0.2, gain: 0.05 * vol }); });
    });
    GA.register('pb_hulltown_seal', function (vol) {
      [0, 260, 520].forEach(function (ms) { this.later(ms, function () { this.tone({ type: 'sawtooth', freq: 260, freqEnd: 170, dur: 0.17, gain: 0.12 * vol }); this.noise({ filter: 'bandpass', freq: 700, dur: 0.15, gain: 0.12 * vol }); }); }, this);
    });
    GA.register('pb_hulltown_gavel', function (vol) {
      [0, 330, 660].forEach(function (ms) { this.later(ms, function () { this.noise({ filter: 'lowpass', freq: 900, freqEnd: 200, dur: 0.09, gain: 0.5 * vol }); this.tone({ type: 'sine', freq: 210, freqEnd: 110, dur: 0.1, gain: 0.3 * vol }); }); }, this);
    });
    GA.register('pb_hulltown_pour', function (vol) { this.noise({ filter: 'bandpass', freq: 420, freqEnd: 900, dur: 1.6, gain: 0.22 * vol }); this.noise({ filter: 'highpass', freq: 3200, freqEnd: 2200, dur: 1.4, gain: 0.08 * vol }); });
    GA.register('pb_hulltown_hiss', function (vol) { this.noise({ filter: 'highpass', freq: 2600, freqEnd: 4200, dur: 0.5, gain: 0.10 * vol }); });
    GA.register('pb_hulltown_creak', function (vol) {
      for (var i = 0; i < 5; i++) this.later(i * 210, function () { this.tone({ type: 'sawtooth', freq: 120 + Math.random() * 90, freqEnd: 190 + Math.random() * 120, dur: 0.2, gain: 0.05 * vol }); this.noise({ filter: 'bandpass', freq: 500 + Math.random() * 500, dur: 0.16, gain: 0.07 * vol }); });
    });
    GA.register('pb_hulltown_thunder', function (vol) {
      this.noise({ filter: 'lowpass', freq: 150, freqEnd: 50, dur: 2.6, gain: 0.5 * vol });
      this.later(500, function () { this.noise({ filter: 'lowpass', freq: 110, freqEnd: 40, dur: 2.8, gain: 0.34 * vol }); });
    });
    GA.register('pb_hulltown_pump', function (vol) { this.tone({ type: 'sine', freq: 70, freqEnd: 44, dur: 0.5, gain: 0.22 * vol }); this.later(700, function () { this.noise({ filter: 'lowpass', freq: 600, freqEnd: 300, dur: 0.6, gain: 0.16 * vol }); }); });
  }

  // ==== arrival and picture ====
  // (plain ones for now: wrecks piling up on a rock at dusk, a lamp lit in each)
  var HULLS = [['#c8443a', 800, 690, 560], ['#3862a0', 520, 600, 380], ['#36a8ac', 1090, 600, 380],
               ['#eead44', 800, 520, 460], ['#7d62ac', 610, 440, 280], ['#368660', 1000, 440, 280], ['#c8443a', 800, 360, 300]];
  var Intro = global.AreaIntro;
  if (Intro && Intro.register) {
    Intro.register('pb_hulltown', {
      name: 'Hulltown', accent: '#ffb04a',
      tagline: 'A city of wrecked ships, a thousand lanterns -- and the Black Spot, looking for an owner.',
      cues: [[0.3, 'pb_gull', 0.5], [1.0, 'pb_hulltown_toll', 0.6], [3.2, 'pb_hulltown_toll', 0.6]],
      shakes: [], tagY: 800, tagAt: 3.6,
      setup: function () { return {}; },
      draw: function (c, t) {
        var g = c.createLinearGradient(0, 0, 0, 900), i, k;
        g.addColorStop(0, '#0f2750'); g.addColorStop(0.75, '#2f7686'); g.addColorStop(1, '#123246');
        c.fillStyle = g; c.fillRect(0, 0, 1600, 900);
        for (i = 0; i < HULLS.length; i++) {
          k = smooth((t - 0.3 - i * 0.38) / 0.3);
          if (k <= 0) continue;
          var h = HULLS[i], w = h[3] / 2, y = h[2] - (1 - k) * 500;
          c.fillStyle = h[0];
          c.beginPath(); c.moveTo(h[1] - w, y - 70); c.lineTo(h[1] + w, y - 70); c.lineTo(h[1] + w * 0.82, y + 34); c.lineTo(h[1] - w * 0.9, y + 34); c.fill();
          c.fillStyle = '#332523'; c.fillRect(h[1] - w, y - 76, w * 2, 12);
          for (var q = -3; q <= 3; q++) {
            c.fillStyle = t > 0.9 + i * 0.38 ? '#ffc56a' : '#1d1820';
            c.fillRect(h[1] + q * w * 0.24 - 11, y - 38, 22, 24);
          }
        }
        c.fillStyle = '#14384c'; c.fillRect(0, 724, 1600, 176);
      },
      title: function (c, t, d, run) {
        var k = smooth((t - 2.9) / 0.4);
        if (k <= 0) return;
        c.save(); c.globalAlpha = k * run.alpha; c.textAlign = 'center';
        c.font = "bold 120px 'Arial Black', Impact, sans-serif";
        c.lineWidth = 14; c.strokeStyle = '#241f20'; c.strokeText('HULLTOWN', 800, 190);
        c.fillStyle = '#ffb63e'; c.fillText('HULLTOWN', 800, 190);
        c.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pb_hulltown', {
      sky: { top: '#0f2750', horizon: '#2f7686', sun: [0.28, 0.44, 0.85], clouds: 0.3, tint: '#a9c8dc' },
      camera: [[-26, 15, 50], [0, 12, 0], 46],
      build: function (parts, k) {
        k.box([0, -1, -30], [500, 1, 500], '#1d5a6c', { m: 'glass', a: 0.8 });
        [[0, 3, 0, 40, '#c8443a'], [-9, 9, -2, 24, '#3862a0'], [10, 9, -2, 24, '#36a8ac'], [0, 15, -4, 28, '#eead44'], [-3, 21, -6, 18, '#7d62ac']].forEach(function (h, n) {
          k.box([h[0], h[1], h[2]], [h[3], 5, 14 - n], h[4]);
          k.box([h[0], h[1] + 2.7, h[2]], [h[3] + 1, 0.6, 15 - n], '#f0e2be');
          for (var i = 0; i < 6; i++) k.box([h[0] + (i - 2.5) * h[3] / 6.5, h[1], h[2] + 7.1 - n / 2], [1.5, 1.7, 0.2], '#ffc56a', { m: 'neon' });
        });
        k.box([0, 31, -6], [0.9, 18, 0.9], '#7a583e');
        k.box([0, 34, -6], [14, 0.6, 0.6], '#7a583e');
      }
    });
  }
})(window);
