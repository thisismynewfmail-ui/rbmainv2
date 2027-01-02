/* Roundhouse Harvest -- harvest day among the great round earth houses: its
   painted walls and trays, its moving scenery, its arrival scene and its
   world-page picture. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  // ================================================================ decals
  var T = global.Textures;
  function seeded(seed) {
    var s = seed % 2147483647;
    if (s <= 0) s += 2147483646;
    return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
  }
  function disc(c, x, y, r) { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); }
  /* Brush strokes: [x0, y0, x1, y1] on a unit square, ``w`` thick. */
  function strokes(c, list, x, y, s, w) {
    c.lineCap = 'round'; c.lineJoin = 'round'; c.lineWidth = w;
    for (var i = 0; i < list.length; i++) {
      var p = list[i];
      c.beginPath(); c.moveTo(x + p[0] * s, y + p[1] * s);
      for (var k = 2; k < p.length; k += 2) c.lineTo(x + p[k] * s, y + p[k + 1] * s);
      c.stroke();
    }
  }
  // the characters the signs here are written with, stroke by stroke:
  // harvest, good fortune, double happiness, wine, tea, salt's hill, field
  var GLYPH = {
    feng: [[0.18, 0.24, 0.82, 0.24], [0.24, 0.48, 0.76, 0.48], [0.08, 0.72, 0.92, 0.72], [0.5, 0.06, 0.5, 0.98]],
    fu: [[0.2, 0.04, 0.26, 0.14], [0.06, 0.24, 0.4, 0.24, 0.06, 0.58], [0.24, 0.42, 0.24, 0.98], [0.3, 0.5, 0.4, 0.62],
         [0.5, 0.1, 0.96, 0.1], [0.56, 0.24, 0.9, 0.24, 0.9, 0.42, 0.56, 0.42, 0.56, 0.24],
         [0.52, 0.56, 0.94, 0.56, 0.94, 0.96, 0.52, 0.96, 0.52, 0.56], [0.52, 0.76, 0.94, 0.76], [0.73, 0.56, 0.73, 0.96]],
    xi: [[0.1, 0.1, 0.44, 0.1], [0.27, 0.02, 0.27, 0.2], [0.14, 0.2, 0.4, 0.2], [0.14, 0.3, 0.4, 0.3, 0.4, 0.42, 0.14, 0.42, 0.14, 0.3],
         [0.18, 0.5, 0.22, 0.56], [0.36, 0.5, 0.32, 0.56], [0.06, 0.6, 0.94, 0.6],
         [0.14, 0.72, 0.4, 0.72, 0.4, 0.94, 0.14, 0.94, 0.14, 0.72],
         [0.56, 0.1, 0.9, 0.1], [0.73, 0.02, 0.73, 0.2], [0.6, 0.2, 0.86, 0.2], [0.6, 0.3, 0.86, 0.3, 0.86, 0.42, 0.6, 0.42, 0.6, 0.3],
         [0.64, 0.5, 0.68, 0.56], [0.82, 0.5, 0.78, 0.56], [0.6, 0.72, 0.86, 0.72, 0.86, 0.94, 0.6, 0.94, 0.6, 0.72]],
    jiu: [[0.08, 0.16, 0.16, 0.24], [0.04, 0.42, 0.13, 0.5], [0.04, 0.92, 0.18, 0.62], [0.28, 0.12, 0.96, 0.12],
          [0.34, 0.3, 0.92, 0.3, 0.92, 0.96, 0.34, 0.96, 0.34, 0.3], [0.52, 0.12, 0.52, 0.5, 0.42, 0.6],
          [0.74, 0.12, 0.74, 0.54, 0.86, 0.56], [0.34, 0.76, 0.92, 0.76]],
    cha: [[0.08, 0.16, 0.92, 0.16], [0.32, 0.04, 0.32, 0.28], [0.68, 0.04, 0.68, 0.28], [0.5, 0.28, 0.06, 0.58],
          [0.5, 0.28, 0.94, 0.58], [0.2, 0.62, 0.8, 0.62], [0.5, 0.48, 0.5, 0.98], [0.34, 0.74, 0.2, 0.9], [0.66, 0.74, 0.8, 0.9]],
    tian: [[0.12, 0.12, 0.88, 0.12, 0.88, 0.9, 0.12, 0.9, 0.12, 0.12], [0.5, 0.12, 0.5, 0.9], [0.12, 0.5, 0.88, 0.5]],
    mi: [[0.24, 0.14, 0.34, 0.3], [0.76, 0.14, 0.66, 0.3], [0.08, 0.44, 0.92, 0.44], [0.5, 0.06, 0.5, 0.96], [0.46, 0.48, 0.12, 0.84], [0.54, 0.48, 0.88, 0.84]],
    shan: [[0.5, 0.08, 0.5, 0.88], [0.12, 0.36, 0.12, 0.88, 0.88, 0.88, 0.88, 0.36]]
  };
  function glyph(c, name, x, y, s, colour, w) {
    c.strokeStyle = colour;
    strokes(c, GLYPH[name], x, y, s, w || s * 0.09);
  }

  if (T && T.registerPainter) {
    var P = T.registerPainter, S = 128;

    // ---------------------------------------------------------- the walls
    // rammed earth: the lifts it was tamped in, the marks of the shutters,
    // putlog holes, old rain down from the eaves
    P('tulou_earth', function (c) {
      var r = seeded(311), i;
      for (var y = 0; y < S; y += 10) {
        c.fillStyle = r() < 0.5 ? 'rgba(255,226,170,' + (0.05 + r() * 0.12) + ')' : 'rgba(110,60,16,' + (0.03 + r() * 0.1) + ')';
        c.fillRect(0, y, S, 10);
        c.fillStyle = 'rgba(84,44,12,0.34)'; c.fillRect(0, y, S, 1.4);
        c.fillStyle = 'rgba(255,236,196,0.2)'; c.fillRect(0, y + 1.4, S, 1.1);
        var jx = r() * S;
        c.fillStyle = 'rgba(84,44,12,0.2)'; c.fillRect(jx, y, 1.2, 10);
        if (r() < 0.6) { c.fillStyle = 'rgba(52,26,8,0.5)'; c.fillRect(r() * S, y + 4, 3, 3); }
      }
      for (i = 0; i < 260; i++) {
        c.fillStyle = r() < 0.5 ? 'rgba(255,240,206,0.28)' : 'rgba(96,52,16,0.22)';
        c.fillRect(r() * S, r() * S, 1 + r() * 2.4, 1 + r());
      }
      for (i = 0; i < 9; i++) {
        var g = c.createLinearGradient(0, 0, 0, 40 + r() * 50);
        g.addColorStop(0, 'rgba(70,36,14,0.26)'); g.addColorStop(1, 'rgba(70,36,14,0)');
        c.fillStyle = g; c.fillRect(r() * S, 0, 2 + r() * 6, 100);
      }
      c.fillStyle = 'rgba(60,30,10,0.3)'; c.fillRect(0, 0, S, 3);
    });
    // the footing: river cobbles in lime
    P('tulou_cobble', function (c) {
      var r = seeded(97);
      c.fillStyle = '#8a7d6a'; c.fillRect(0, 0, S, S);
      var tones = ['#b8ad9a', '#a49884', '#c8beaa', '#968a78', '#b0a08a', '#8f8672'];
      for (var row = 0; row < 8; row++) {
        for (var k = -1; k < 8; k++) {
          var x = k * 18 + (row % 2) * 9 + r() * 5, y = row * 16 + 8 + r() * 3;
          c.fillStyle = tones[Math.floor(r() * 6)];
          c.beginPath(); c.ellipse(x + 8, y, 8.4 + r() * 1.6, 6.6 + r() * 1.4, r() * 0.5 - 0.25, 0, TAU); c.fill();
          c.fillStyle = 'rgba(255,255,255,0.18)';
          c.beginPath(); c.ellipse(x + 6, y - 2.4, 4.6, 2.2, 0, 0, TAU); c.fill();
        }
      }
    });
    // grey tiles laid in rows down the slope, lapped, the old ones mossy
    P('tulou_tiles', function (c) {
      var r = seeded(43);
      for (var k = 0; k < 8; k++) {
        var x = k * 16;
        c.fillStyle = 'rgba(16,18,26,0.5)'; c.fillRect(x, 0, 5, S);
        var g = c.createLinearGradient(x + 5, 0, x + 16, 0);
        g.addColorStop(0, 'rgba(255,255,255,0.04)'); g.addColorStop(0.45, 'rgba(255,255,255,0.34)');
        g.addColorStop(1, 'rgba(0,0,0,0.12)');
        c.fillStyle = g; c.fillRect(x + 5, 0, 11, S);
        for (var y = 0; y < S; y += 12) {
          c.fillStyle = 'rgba(16,18,26,0.42)'; c.fillRect(x + 5, y + 10 + (k % 2), 11, 1.8);
          if (r() < 0.12) { c.fillStyle = 'rgba(150,170,80,0.42)'; c.fillRect(x + 6, y, 8, 9); }
          if (r() < 0.1) { c.fillStyle = 'rgba(206,150,96,0.36)'; c.fillRect(x + 6, y, 9, 10); }
        }
      }
    });
    // the ends of the tiles along the eaves: round ends, pointed drips
    P('tulou_eave', function (c) {
      c.fillStyle = 'rgba(20,22,30,0.7)'; c.fillRect(0, 0, S, S);
      for (var k = 0; k < 6; k++) {
        var x = k * 21.4 + 10.7;
        c.fillStyle = '#8c93a2';
        c.beginPath(); c.moveTo(x - 10.7, 30); c.lineTo(x, 118); c.lineTo(x + 10.7, 30); c.fill();
        c.fillStyle = '#aab2c0'; c.beginPath(); c.ellipse(x, 52, 8.6, 40, 0, 0, TAU); c.fill();
        c.fillStyle = '#5c6472'; c.beginPath(); c.ellipse(x, 52, 4.6, 22, 0, 0, TAU); c.fill();
      }
    });
    // a little window high in the earth wall, limewashed round
    P('tulou_window', function (c) {
      c.fillStyle = '#f4ead6'; c.fillRect(0, 0, S, S);
      c.fillStyle = 'rgba(120,80,40,0.24)'; c.fillRect(0, 118, S, 10); c.fillRect(0, 0, 6, S);
      c.fillStyle = '#2a1a10'; c.fillRect(26, 20, 76, 88);
      c.fillStyle = '#7a4a2a';
      for (var k = 0; k < 4; k++) c.fillRect(38 + k * 17, 20, 5, 88);
      c.fillRect(26, 60, 76, 5);
      c.strokeStyle = '#5a321c'; c.lineWidth = 7; c.strokeRect(26, 20, 76, 88);
    });
    // a room's front on the gallery: fir frame, a door with a fortune
    // paper on it, a lattice window, limewash over
    P('tulou_cell', function (c) {
      c.fillStyle = '#f2e6cc'; c.fillRect(0, 0, S, S);
      c.fillStyle = 'rgba(150,110,60,0.18)';
      for (var k = 0; k < 5; k++) c.fillRect(0, 8 + k * 5, S, 1.4);
      c.fillStyle = '#7a4426';
      c.fillRect(0, 0, 7, S); c.fillRect(S - 7, 0, 7, S); c.fillRect(0, 30, S, 7); c.fillRect(0, 0, S, 6);
      c.fillRect(58, 30, 6, S - 30);
      // the door
      c.fillStyle = '#9a5a30'; c.fillRect(66, 37, 54, S - 37);
      c.fillStyle = '#6a3a1e'; c.fillRect(91.5, 37, 3, S - 37); c.fillRect(66, 78, 54, 3);
      c.save(); c.translate(93, 60); c.rotate(Math.PI / 4);
      c.fillStyle = '#d8281c'; c.fillRect(-12, -12, 24, 24); c.restore();
      glyph(c, 'fu', 84, 51, 18, '#ffd84a', 2.4);
      c.fillStyle = '#e8b84a'; disc(c, 87, 92, 2.6); disc(c, 99, 92, 2.6);
      // the lattice window over its panel
      c.fillStyle = '#fff4d8'; c.fillRect(11, 40, 44, 46);
      c.strokeStyle = '#7a4426'; c.lineWidth = 3;
      for (k = 0; k <= 4; k++) {
        c.beginPath(); c.moveTo(11 + k * 11, 40); c.lineTo(11 + k * 11, 86); c.stroke();
        c.beginPath(); c.moveTo(11, 40 + k * 11.5); c.lineTo(55, 40 + k * 11.5); c.stroke();
      }
      c.fillStyle = '#fff4d8'; c.fillRect(22, 52, 22, 22); c.strokeRect(22, 52, 22, 22);
      c.fillStyle = '#a4683a'; c.fillRect(7, 88, 51, S - 88);
      c.fillStyle = '#7a4426'; c.fillRect(7, 88, 51, 4); c.fillRect(30, 92, 4, 36);
    });
    // the painted edge of a gallery: scrolls of cloud, a flower, gold line
    P('tulou_beam', function (c) {
      c.fillStyle = '#6a2a1a'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#e8b84a'; c.fillRect(0, 0, S, 12); c.fillRect(0, 116, S, 12);
      for (var k = 0; k < 4; k++) {
        var x = 16 + k * 32;
        c.fillStyle = k % 2 ? '#2f8a7a' : '#2a5aa0';
        c.beginPath(); c.ellipse(x, 64, 12, 40, 0, 0, TAU); c.fill();
        c.fillStyle = '#f4ead6'; c.beginPath(); c.ellipse(x, 64, 7, 24, 0, 0, TAU); c.fill();
        c.fillStyle = '#d8402a'; c.beginPath(); c.ellipse(x, 64, 3.6, 13, 0, 0, TAU); c.fill();
      }
    });
    // the gallery's rail, cut out: posts, a fret of short bars
    P('tulou_rail', function (c) {
      c.clearRect(0, 0, S, S);
      c.fillStyle = '#7a4426';
      c.fillRect(0, 2, S, 10); c.fillRect(0, 112, S, 14); c.fillRect(0, 56, S, 8);
      for (var k = 0; k < 8; k++) {
        c.fillRect(k * 16 + 5, 12, 6, 46);
        if (k % 2 === 0) { c.fillRect(k * 16 + 5, 64, 6, 50); } else { c.fillRect(k * 16 + 5, 84, 6, 30); c.fillRect(k * 16 - 6, 82, 28, 6); }
      }
      c.fillStyle = 'rgba(255,214,150,0.35)'; c.fillRect(0, 2, S, 3);
    });

    // ---------------------------------------------------------- the trays
    // every one is a round winnowing tray seen from above: the woven rim,
    // then what is drying on it over the tray's own colour
    var tray = function (name, fill) {
      P(name, function (c) {
        c.clearRect(0, 0, S, S);
        c.save();
        c.beginPath(); c.arc(64, 64, 58, 0, TAU); c.clip();
        fill(c, seeded(name.length * 131 + name.charCodeAt(7) * 17));
        c.restore();
        c.lineWidth = 9; c.strokeStyle = '#caa05a'; c.beginPath(); c.arc(64, 64, 58, 0, TAU); c.stroke();
        c.lineWidth = 2; c.strokeStyle = '#8a6230';
        for (var k = 0; k < 40; k++) {
          var a = k * TAU / 40;
          c.beginPath(); c.moveTo(64 + Math.cos(a) * 54, 64 + Math.sin(a) * 54);
          c.lineTo(64 + Math.cos(a + 0.1) * 63, 64 + Math.sin(a + 0.1) * 63); c.stroke();
        }
      });
    };
    tray('tulou_chili', function (c, r) {
      for (var i = 0; i < 190; i++) {
        var x = r() * S, y = r() * S, a = r() * TAU, l = 7 + r() * 7;
        c.strokeStyle = ['#ff3a22', '#b8140c', '#e8281a', '#ff5a36', '#8e0e08'][Math.floor(r() * 5)];
        c.lineWidth = 3.2; c.lineCap = 'round';
        c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + Math.cos(a) * l * 0.6, y + Math.sin(a) * l * 0.6 + 2, x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke();
        if (i % 5 === 0) { c.fillStyle = '#5aa032'; c.fillRect(x - 1.5, y - 1.5, 3.4, 3.4); }
      }
    });
    tray('tulou_corn', function (c, r) {
      for (var i = 0; i < 520; i++) {
        c.fillStyle = ['#ffd83a', '#ffb81a', '#ffe468', '#e89c10', '#fff0a0'][Math.floor(r() * 5)];
        c.fillRect(r() * S, r() * S, 4.4, 4);
      }
      for (i = 0; i < 7; i++) {
        c.save(); c.translate(22 + r() * 84, 22 + r() * 84); c.rotate(r() * TAU);
        c.fillStyle = '#f2a81a'; c.fillRect(-13, -4.5, 26, 9);
        c.fillStyle = '#ffe05a'; for (var k = 0; k < 6; k++) { c.fillRect(-12 + k * 4.2, -3.6, 3, 3); c.fillRect(-12 + k * 4.2, 0.8, 3, 3); }
        c.restore();
      }
    });
    tray('tulou_persimmon', function (c, r) {
      for (var row = 0; row < 7; row++) {
        for (var k = 0; k < 7; k++) {
          var x = 10 + k * 18 + (row % 2) * 9, y = 10 + row * 18;
          c.fillStyle = r() < 0.5 ? '#ff7a1c' : '#ff942e'; disc(c, x, y, 8.4);
          c.fillStyle = 'rgba(255,230,180,0.55)'; disc(c, x - 2.6, y - 2.6, 2.6);
          c.fillStyle = '#6a7a2a'; c.fillRect(x - 3, y - 1, 6, 2); c.fillRect(x - 1, y - 3, 2, 6);
        }
      }
    });
    tray('tulou_mum', function (c, r) {
      for (var i = 0; i < 90; i++) {
        var x = r() * S, y = r() * S, s = 5 + r() * 3.4;
        c.fillStyle = i % 4 ? '#fff29a' : '#ffffff';
        for (var k = 0; k < 7; k++) disc(c, x + Math.cos(k * 0.9) * s * 0.7, y + Math.sin(k * 0.9) * s * 0.7, s * 0.42);
        c.fillStyle = '#f2a81a'; disc(c, x, y, s * 0.42);
      }
    });
    tray('tulou_beans', function (c, r) {
      for (var i = 0; i < 420; i++) {
        c.fillStyle = ['rgba(255,255,255,0.5)', 'rgba(0,0,0,0.3)', 'rgba(255,255,255,0.24)', 'rgba(0,0,0,0.16)'][Math.floor(r() * 4)];
        c.beginPath(); c.ellipse(r() * S, r() * S, 3.4, 2.2, r() * 3, 0, TAU); c.fill();
      }
    });
    tray('tulou_noodle', function (c, r) {
      for (var j = 0; j < 4; j++) for (var k = 0; k < 4; k++) {
        var x = 14 + k * 27, y = 14 + j * 27;
        c.fillStyle = '#fffaf0'; c.fillRect(x, y, 23, 23);
        c.strokeStyle = 'rgba(190,150,90,0.6)'; c.lineWidth = 1.2;
        for (var i = 0; i < 6; i++) { c.beginPath(); c.moveTo(x + 2, y + 3 + i * 3.6); c.quadraticCurveTo(x + 11, y + 1 + i * 3.6 + r() * 5, x + 21, y + 3 + i * 3.6); c.stroke(); }
      }
    });
    // somebody's idea of a joke: a tray of corn with a face in chilies
    tray('tulou_smiley', function (c, r) {
      for (var i = 0; i < 420; i++) { c.fillStyle = ['#ffd83a', '#ffc21a', '#ffe468'][Math.floor(r() * 3)]; c.fillRect(r() * S, r() * S, 4.4, 4); }
      c.fillStyle = '#d8200e'; disc(c, 44, 48, 9); disc(c, 84, 48, 9);
      c.strokeStyle = '#d8200e'; c.lineWidth = 10; c.lineCap = 'round';
      c.beginPath(); c.arc(64, 62, 30, 0.35, Math.PI - 0.35); c.stroke();
      c.strokeStyle = '#ff6a4a'; c.lineWidth = 2;
      for (i = 0; i < 16; i++) { var a = 0.35 + i * 0.16; c.beginPath(); c.moveTo(64 + Math.cos(a) * 26, 62 + Math.sin(a) * 26); c.lineTo(64 + Math.cos(a + 0.1) * 34, 62 + Math.sin(a + 0.1) * 34); c.stroke(); }
    });

    // --------------------------------------------------------- the fields
    // ripe rice from above: heavy heads leaning, row on row
    P('tulou_rice', function (c) {
      var r = seeded(7);
      for (var row = 0; row < 11; row++) {
        c.fillStyle = 'rgba(120,70,0,0.26)'; c.fillRect(row * 11.7, 0, 3, S);
        for (var i = 0; i < 26; i++) {
          var x = row * 11.7 + 4 + r() * 6, y = r() * S;
          c.strokeStyle = ['rgba(255,236,140,0.85)', 'rgba(200,130,10,0.6)', 'rgba(255,220,90,0.8)', 'rgba(150,150,40,0.5)'][Math.floor(r() * 4)];
          c.lineWidth = 2; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + 2, y - 5, x + 5, y - 3); c.stroke();
        }
      }
    });
    P('tulou_shoots', function (c) {
      var r = seeded(19);
      for (var row = 0; row < 10; row++) for (var k = 0; k < 10; k++) {
        var x = 6.4 + row * 12.8 + r() * 2, y = 6.4 + k * 12.8 + r() * 2;
        c.fillStyle = 'rgba(30,90,20,0.35)'; c.beginPath(); c.ellipse(x + 1.5, y + 1.5, 5.4, 4.4, 0, 0, TAU); c.fill();
        c.strokeStyle = r() < 0.5 ? '#c8f27a' : '#5cb82e'; c.lineWidth = 2;
        for (var b = 0; b < 5; b++) { var a = b * 1.26 + r(); c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * 5, y + Math.sin(a) * 5); c.stroke(); }
      }
    });
    // a flooded terrace: the sky lying in it, a few seedlings standing
    P('tulou_mirror', function (c) {
      var r = seeded(61), g = c.createLinearGradient(0, 0, S, S);
      g.addColorStop(0, '#7cc4f0'); g.addColorStop(0.5, '#c4ecfa'); g.addColorStop(1, '#8accf2');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      c.fillStyle = 'rgba(255,255,255,0.8)';
      [[34, 38, 22, 9], [52, 34, 16, 11], [92, 88, 24, 10], [74, 94, 16, 8], [104, 26, 12, 5]].forEach(function (q) {
        c.beginPath(); c.ellipse(q[0], q[1], q[2], q[3], 0, 0, TAU); c.fill();
      });
      c.fillStyle = 'rgba(255,240,196,0.6)'; c.fillRect(0, 60, S, 2.4); c.fillRect(20, 68, 70, 1.6);
      c.strokeStyle = '#5aa032'; c.lineWidth = 1.8;
      for (var i = 0; i < 26; i++) { var x = 8 + (i % 6) * 21 + r() * 5, y = 10 + Math.floor(i / 6) * 26 + r() * 5; c.beginPath(); c.moveTo(x, y); c.lineTo(x - 2, y - 6); c.moveTo(x, y); c.lineTo(x + 3, y - 5); c.stroke(); }
    });
    P('tulou_stubble', function (c) {
      var r = seeded(83);
      for (var row = 0; row < 12; row++) for (var k = 0; k < 12; k++) {
        var x = 5 + row * 10.7, y = 5 + k * 10.7 + r() * 2;
        c.fillStyle = 'rgba(110,76,30,0.45)'; disc(c, x + 1, y + 1, 3.2);
        c.fillStyle = r() < 0.6 ? '#f8e6a8' : '#c8a050'; disc(c, x, y, 2.4);
      }
    });
    P('tulou_furrow', function (c) {
      var r = seeded(5);
      for (var k = 0; k < 10; k++) {
        c.fillStyle = 'rgba(40,20,8,0.42)'; c.fillRect(k * 12.8, 0, 5, S);
        c.fillStyle = 'rgba(255,220,170,0.2)'; c.fillRect(k * 12.8 + 6, 0, 3, S);
      }
      for (k = 0; k < 90; k++) { c.fillStyle = r() < 0.5 ? 'rgba(40,20,8,0.4)' : 'rgba(255,230,190,0.24)'; c.fillRect(r() * S, r() * S, 4, 3); }
    });
    // a kitchen garden: cabbages in rows, onions between
    P('tulou_greens', function (c) {
      var r = seeded(29);
      c.fillStyle = 'rgba(120,80,40,0.55)';
      for (var k = 0; k < 4; k++) c.fillRect(0, 26 + k * 32, S, 7);
      for (var row = 0; row < 4; row++) for (k = 0; k < 5; k++) {
        var x = 13 + k * 25.6, y = 12 + row * 32;
        for (var b = 0; b < 7; b++) {
          var a = b * 0.9 + r();
          c.fillStyle = b % 2 ? '#8ad24a' : '#5cb038';
          c.beginPath(); c.ellipse(x + Math.cos(a) * 6, y + Math.sin(a) * 6, 6, 4, a, 0, TAU); c.fill();
        }
        c.fillStyle = '#d8f29a'; disc(c, x, y, 5);
        c.strokeStyle = 'rgba(40,110,30,0.5)'; c.lineWidth = 1; c.beginPath(); c.arc(x, y, 3, 0.4, 4); c.stroke();
      }
    });
    // chrysanthemums, packed
    P('tulou_flowers', function (c) {
      var r = seeded(101);
      c.fillStyle = 'rgba(50,120,30,0.55)'; c.fillRect(0, 0, S, S);
      for (var i = 0; i < 74; i++) {
        var x = r() * S, y = r() * S, s = 6 + r() * 4;
        c.fillStyle = ['#ffe04a', '#ffb020', '#fff2a0', '#ff8a2a', '#ffd23a'][Math.floor(r() * 5)];
        for (var k = 0; k < 8; k++) disc(c, x + Math.cos(k * 0.785) * s * 0.66, y + Math.sin(k * 0.785) * s * 0.66, s * 0.4);
        c.fillStyle = '#c86a10'; disc(c, x, y, s * 0.36);
      }
    });
    // grain spread on a mat and raked in long curves
    P('tulou_grain', function (c) {
      var r = seeded(17);
      for (var i = 0; i < 700; i++) {
        c.fillStyle = ['rgba(255,255,255,0.35)', 'rgba(160,96,10,0.3)', 'rgba(255,240,170,0.5)'][Math.floor(r() * 3)];
        c.fillRect(r() * S, r() * S, 3.2, 2.2);
      }
      c.lineWidth = 2.2;
      for (var k = 0; k < 13; k++) {
        c.strokeStyle = k % 2 ? 'rgba(140,84,10,0.45)' : 'rgba(255,250,210,0.5)';
        c.beginPath(); c.moveTo(0, 5 + k * 10);
        c.bezierCurveTo(40, -3 + k * 10, 88, 15 + k * 10, S, 5 + k * 10); c.stroke();
      }
    });
    // anything heaped: lumps with light on them
    P('tulou_heap', function (c) {
      var r = seeded(23);
      for (var i = 0; i < 170; i++) {
        var x = r() * S, y = r() * S, q = 3 + r() * 5;
        c.fillStyle = 'rgba(60,20,0,0.28)'; disc(c, x + 1.4, y + 1.8, q);
        c.fillStyle = 'rgba(255,255,255,0.2)'; disc(c, x, y, q);
        c.fillStyle = 'rgba(255,255,255,0.4)'; disc(c, x - q * 0.3, y - q * 0.3, q * 0.3);
      }
    });
    // a bunch: cobs, peppers, whatever is tied up to dry
    P('tulou_bunch', function (c) {
      var r = seeded(31);
      for (var i = 0; i < 46; i++) {
        var x = r() * S, y = r() * S, l = 26 + r() * 20;
        c.lineCap = 'round'; c.lineWidth = 11; c.strokeStyle = 'rgba(60,10,0,0.34)';
        c.beginPath(); c.moveTo(x + 2, y + 2); c.lineTo(x + 4, y + l); c.stroke();
        c.lineWidth = 8; c.strokeStyle = r() < 0.5 ? 'rgba(255,255,255,0.22)' : 'rgba(255,255,255,0.08)';
        c.beginPath(); c.moveTo(x, y); c.lineTo(x + 2, y + l); c.stroke();
      }
    });
    P('tulou_straw', function (c) {
      var r = seeded(37);
      for (var i = 0; i < 200; i++) {
        c.strokeStyle = r() < 0.5 ? 'rgba(140,90,20,0.4)' : 'rgba(255,250,200,0.55)'; c.lineWidth = 1.8;
        var x = r() * S; c.beginPath(); c.moveTo(x, r() * S); c.lineTo(x + r() * 8 - 4, r() * S); c.stroke();
      }
    });
    // woven bamboo: over two, under two
    P('tulou_weave', function (c) {
      for (var j = 0; j < 16; j++) for (var k = 0; k < 16; k++) {
        var up = ((j + k) % 4) < 2;
        c.fillStyle = up ? 'rgba(255,240,196,0.42)' : 'rgba(110,64,20,0.36)'; c.fillRect(k * 8, j * 8, 7, 7);
        c.fillStyle = 'rgba(60,32,8,0.3)'; c.fillRect(k * 8 + 7, j * 8, 1, 8); c.fillRect(k * 8, j * 8 + 7, 8, 1);
      }
    });
    P('tulou_matting', function (c) {
      for (var k = 0; k < 11; k++) {
        c.fillStyle = k % 2 ? 'rgba(255,240,190,0.2)' : 'rgba(90,50,14,0.22)'; c.fillRect(k * 11.7, 0, 11, S);
        c.fillStyle = 'rgba(50,26,6,0.5)'; c.fillRect(k * 11.7, 0, 1.6, S);
      }
      c.fillStyle = 'rgba(70,40,10,0.5)'; c.fillRect(0, 20, S, 4); c.fillRect(0, 104, S, 4);
    });
    P('tulou_bamboo', function (c) {
      var g = c.createLinearGradient(0, 0, S, 0);
      g.addColorStop(0, 'rgba(40,80,10,0.3)'); g.addColorStop(0.3, 'rgba(255,255,220,0.36)'); g.addColorStop(1, 'rgba(40,80,10,0.34)');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      for (var k = 0; k < 8; k++) {
        c.fillStyle = 'rgba(60,90,20,0.75)'; c.fillRect(0, k * 16, S, 2.6);
        c.fillStyle = 'rgba(244,255,214,0.7)'; c.fillRect(0, k * 16 + 2.6, S, 1.8);
      }
    });
    P('tulou_leaves', function (c) {
      var r = seeded(53);
      for (var i = 0; i < 300; i++) {
        c.fillStyle = ['rgba(20,70,20,0.5)', 'rgba(190,240,110,0.42)', 'rgba(255,255,200,0.2)', 'rgba(16,60,24,0.4)'][Math.floor(r() * 4)];
        c.beginPath(); c.ellipse(r() * S, r() * S, 6 + r() * 3, 2.8, r() * 3, 0, TAU); c.fill();
      }
    });
    // persimmons thick on the bough
    P('tulou_fruit', function (c) {
      var r = seeded(59), i;
      for (i = 0; i < 150; i++) {
        c.fillStyle = ['rgba(60,80,20,0.5)', 'rgba(240,190,70,0.4)', 'rgba(120,50,20,0.4)'][Math.floor(r() * 3)];
        c.beginPath(); c.ellipse(r() * S, r() * S, 7, 3.4, r() * 3, 0, TAU); c.fill();
      }
      for (i = 0; i < 30; i++) {
        var x = r() * S, y = 14 + r() * 100, q = 6.5 + r() * 2;
        c.fillStyle = 'rgba(80,20,0,0.5)'; disc(c, x + 1.6, y + 2, q);
        c.fillStyle = i % 3 ? '#ff7a14' : '#ff9a2c'; disc(c, x, y, q);
        c.fillStyle = 'rgba(255,240,200,0.75)'; disc(c, x - 2, y - 2.4, 2);
      }
    });
    P('tulou_net', function (c) {
      c.clearRect(0, 0, S, S);
      c.strokeStyle = 'rgba(226,240,230,0.95)'; c.lineWidth = 1.8;
      for (var k = -8; k < 18; k++) {
        c.beginPath(); c.moveTo(k * 10, 0); c.lineTo(k * 10 + 100, S); c.stroke();
        c.beginPath(); c.moveTo(k * 10 + 100, 0); c.lineTo(k * 10, S); c.stroke();
      }
      c.fillStyle = '#ff8a3a'; for (k = 0; k < 6; k++) disc(c, 10 + k * 21, 5, 5);
    });
    P('tulou_awning', function (c) {
      for (var k = 0; k < 8; k++) { c.fillStyle = k % 2 ? 'rgba(255,248,226,0.95)' : 'rgba(255,255,255,0)'; c.fillRect(k * 16, 0, 16, S); }
      c.fillStyle = 'rgba(0,0,0,0.12)'; c.fillRect(0, 0, S, 5); c.fillRect(0, 123, S, 5);
    });
    // resist-dyed cloth: white flowers left in the colour
    P('tulou_batik', function (c) {
      c.fillStyle = 'rgba(255,255,255,0.94)';
      for (var row = 0; row < 9; row++) for (var k = 0; k < 4; k++) {
        var x = 16 + k * 32 + (row % 2) * 16, y = 8 + row * 15;
        if (x > S) x -= S;
        for (var p = 0; p < 5; p++) { c.beginPath(); c.ellipse(x + Math.cos(p * 1.257) * 6, y + Math.sin(p * 1.257) * 3, 4.4, 2, p * 1.257, 0, TAU); c.fill(); }
      }
      c.fillRect(0, 0, 4, S); c.fillRect(S - 4, 0, 4, S);
      for (k = 0; k < 16; k++) { c.fillRect(8, k * 8, 2.6, 4); c.fillRect(S - 11, k * 8, 2.6, 4); }
    });

    // ----------------------------------------------- signs, doors, papers
    // a wine jar: brown glaze, a red paper with its word on, the clay lid
    P('tulou_jar', function (c) {
      c.translate(S, 0); c.scale(-1, 1);        // (round a jar a picture runs backwards)
      var g = c.createLinearGradient(0, 0, 0, S);
      g.addColorStop(0, 'rgba(40,18,6,0.4)'); g.addColorStop(0.3, 'rgba(255,214,150,0.24)'); g.addColorStop(1, 'rgba(30,12,4,0.45)');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      c.fillStyle = '#e8d8b0'; c.fillRect(0, 0, S, 14); c.fillStyle = 'rgba(60,30,10,0.5)'; c.fillRect(0, 14, S, 4);
      for (var k = 0; k < 2; k++) {
        c.save(); c.translate(32 + k * 64, 68); c.rotate(Math.PI / 4);
        c.fillStyle = '#d8281c'; c.fillRect(-19, -19, 38, 38); c.strokeStyle = '#ffd84a'; c.lineWidth = 2; c.strokeRect(-16, -16, 32, 32); c.restore();
        glyph(c, 'jiu', 18 + k * 64, 54, 28, '#1c0e08', 3);
      }
    });
    // a paper lantern: ribs, gilt caps, its word in gold
    P('tulou_paper', function (c) {
      c.translate(S, 0); c.scale(-1, 1);
      for (var k = 0; k < 12; k++) {
        c.fillStyle = 'rgba(120,10,0,0.42)'; c.fillRect(k * 10.67, 0, 2.2, S);
        c.fillStyle = 'rgba(255,230,150,0.3)'; c.fillRect(k * 10.67 + 3.4, 24, 4, 80);
      }
      c.fillStyle = 'rgba(120,10,0,0.3)'; c.fillRect(0, 16, S, 10); c.fillRect(0, 102, S, 10);
      c.fillStyle = '#e8b040'; c.fillRect(0, 0, S, 17); c.fillRect(0, 111, S, 17);
      for (k = 0; k < 3; k++) glyph(c, k % 2 ? 'fu' : 'feng', 8 + k * 42.6, 46, 28, 'rgba(255,226,120,0.95)', 4);
    });
    // split bamboo: a rail you see the drop through
    P('tulou_fence', function (c) {
      c.clearRect(0, 0, S, S);
      var g, k;
      for (k = 0; k < 9; k++) {
        g = c.createLinearGradient(k * 14.2 + 3, 0, k * 14.2 + 9, 0);
        g.addColorStop(0, '#7aa032'); g.addColorStop(0.4, '#c8e06a'); g.addColorStop(1, '#6c8c28');
        c.fillStyle = g; c.fillRect(k * 14.2 + 3, 0, 6, S);
        c.fillStyle = 'rgba(70,90,20,0.8)'; c.fillRect(k * 14.2 + 3, 34 + (k % 3) * 9, 6, 2.4); c.fillRect(k * 14.2 + 3, 88 - (k % 2) * 8, 6, 2.4);
      }
      c.fillStyle = '#a8c848'; c.fillRect(0, 26, S, 7); c.fillRect(0, 96, S, 7);
      c.fillStyle = '#7a5a2a'; for (k = 0; k < 9; k += 2) { c.fillRect(k * 14.2 + 1.5, 24, 9, 11); c.fillRect(k * 14.2 + 1.5, 94, 9, 11); }
    });
    P('tulou_fu', function (c) {
      c.fillStyle = '#d8281c'; c.fillRect(0, 0, S, S);
      c.strokeStyle = '#ffd84a'; c.lineWidth = 5; c.strokeRect(7, 7, S - 14, S - 14);
      glyph(c, 'feng', 30, 26, 68, '#ffd84a', 9);
    });
    P('tulou_xi', function (c) {
      c.fillStyle = '#fbf2e0'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#e03222'; c.beginPath(); c.arc(64, 64, 54, 0, TAU); c.fill();
      c.strokeStyle = '#ffd84a'; c.lineWidth = 3; c.beginPath(); c.arc(64, 64, 48, 0, TAU); c.stroke();
      glyph(c, 'xi', 34, 32, 60, '#ffe89a', 5);
    });
    // spring couplets: red paper down either side of a door
    P('tulou_couplet', function (c) {
      c.fillStyle = '#d8281c'; c.fillRect(0, 0, S, S);
      c.fillStyle = 'rgba(255,216,90,0.25)'; for (var k = 0; k < 40; k++) c.fillRect((k * 53) % S, (k * 37) % S, 5, 1.4);
      c.fillStyle = '#ffd84a'; c.fillRect(0, 0, S, 3); c.fillRect(0, S - 3, S, 3);
      ['feng', 'fu', 'tian', 'mi', 'cha'].forEach(function (g, i) {
        c.save(); c.translate(14, 7 + i * 24); c.scale(1, 0.2); glyph(c, g, 0, 0, 100, '#1c0e08', 11); c.restore();
      });
    });
    P('tulou_lattice', function (c) {
      c.fillStyle = '#fff2d0'; c.fillRect(0, 0, S, S);
      c.strokeStyle = '#7a4426'; c.lineWidth = 6; c.strokeRect(3, 3, S - 6, S - 6); c.lineWidth = 4;
      for (var k = 1; k < 5; k++) {
        c.beginPath(); c.moveTo(k * 25.6, 0); c.lineTo(k * 25.6, S); c.stroke();
        c.beginPath(); c.moveTo(0, k * 25.6); c.lineTo(S, k * 25.6); c.stroke();
      }
      c.fillStyle = '#fff2d0'; c.fillRect(40, 40, 48, 48); c.strokeRect(40, 40, 48, 48);
      c.fillStyle = '#d8281c'; c.save(); c.translate(64, 64); c.rotate(Math.PI / 4); c.fillRect(-13, -13, 26, 26); c.restore();
    });
    // the painted boards between a pagoda's roofs
    P('tulou_frieze', function (c) {
      c.fillStyle = '#f8ecd0'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#96502c'; c.fillRect(0, 0, S, 14); c.fillRect(0, 114, S, 14); c.fillRect(0, 0, 9, S); c.fillRect(119, 0, 9, S);
      c.fillStyle = '#2f8a7a'; c.beginPath(); c.arc(64, 64, 34, 0, TAU); c.fill();
      c.fillStyle = '#ffd84a'; c.beginPath(); c.arc(64, 64, 25, 0, TAU); c.fill();
      c.fillStyle = '#d8402a'; c.beginPath(); c.arc(64, 64, 17, 0, TAU); c.fill();
      c.fillStyle = '#d8402a'; [[22, 28], [106, 28], [22, 100], [106, 100]].forEach(function (q) { disc(c, q[0], q[1], 7); });
    });
    // two folding screens: herons in the reeds, mountains and a boat
    P('tulou_screen_a', function (c) {
      var g = c.createLinearGradient(0, 0, 0, S); g.addColorStop(0, '#ffe8b8'); g.addColorStop(1, '#cfe8d8');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      c.fillStyle = '#f04a2a'; disc(c, 92, 28, 14);
      c.strokeStyle = '#3a7a4a'; c.lineWidth = 2.4;
      for (var k = 0; k < 16; k++) { c.beginPath(); c.moveTo(6 + k * 8, S); c.quadraticCurveTo(4 + k * 8, 90, 12 + k * 8, 66 + (k * 7) % 30); c.stroke(); }
      c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(52, 72, 18, 10, -0.2, 0, TAU); c.fill();
      c.strokeStyle = '#ffffff'; c.lineWidth = 5; c.beginPath(); c.moveTo(66, 68); c.quadraticCurveTo(76, 56, 66, 44); c.stroke();
      c.strokeStyle = '#e08a2a'; c.lineWidth = 3; c.beginPath(); c.moveTo(66, 43); c.lineTo(80, 46); c.moveTo(48, 80); c.lineTo(48, 108); c.moveTo(56, 80); c.lineTo(57, 108); c.stroke();
      c.strokeStyle = '#66391f'; c.lineWidth = 6; c.strokeRect(3, 3, S - 6, S - 6);
    });
    P('tulou_screen_b', function (c) {
      c.fillStyle = '#f6ecd4'; c.fillRect(0, 0, S, S);
      [['#a8c4c8', 60, 30], ['#7aa8a8', 76, 18], ['#4a8078', 94, 40]].forEach(function (m, i) {
        c.fillStyle = m[0]; c.beginPath(); c.moveTo(0, S);
        for (var x = 0; x <= S; x += 8) c.lineTo(x, m[1] - Math.abs(Math.sin(x * 0.05 + i * 2)) * m[2]);
        c.lineTo(S, S); c.fill();
      });
      c.fillStyle = '#cfe4e0'; c.fillRect(0, 98, S, 30);
      c.fillStyle = '#5a321c'; c.beginPath(); c.moveTo(34, 104); c.lineTo(78, 104); c.lineTo(70, 111); c.lineTo(42, 111); c.fill();
      c.fillRect(54, 88, 2.6, 16); c.fillStyle = '#d8402a'; disc(c, 100, 22, 8);
      c.strokeStyle = '#66391f'; c.lineWidth = 6; c.strokeRect(3, 3, S - 6, S - 6);
    });
    // the ancestors: rows of name tablets under a gilt canopy
    P('tulou_altar', function (c) {
      c.fillStyle = '#7a1a12'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#ffd84a'; c.fillRect(0, 0, S, 7);
      for (var k = 0; k < 8; k++) { c.beginPath(); c.arc(8 + k * 16, 7, 8, 0, Math.PI); c.fill(); }
      for (var row = 0; row < 4; row++) for (k = 0; k < 7; k++) {
        var x = 9 + k * 16 + (row % 2) * 1.6, y = 22 + row * 25;
        c.fillStyle = '#d8a030'; c.fillRect(x, y, 12, 20); c.fillStyle = '#2a7a52'; c.fillRect(x + 2, y + 2.5, 8, 15);
        c.fillStyle = '#ffe89a'; for (var q = 0; q < 3; q++) c.fillRect(x + 4, y + 4 + q * 4.4, 4, 2.4);
      }
      c.fillStyle = '#4a120c'; c.fillRect(0, 122, S, 6);
    });
    // a door guardian, painted by somebody's uncle
    P('tulou_door_god', function (c) {
      c.fillStyle = '#fbf2e0'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#d8281c'; c.fillRect(6, 6, 116, 116); c.fillStyle = '#fbeac0'; c.fillRect(11, 11, 106, 106);
      c.fillStyle = '#2a60c0'; c.fillRect(38, 52, 52, 46); c.fillStyle = '#d8402a'; c.fillRect(34, 50, 12, 34); c.fillRect(82, 50, 12, 34);
      c.fillStyle = '#e8a868'; c.fillRect(48, 24, 32, 28); c.fillStyle = '#1c0e08'; c.fillRect(48, 42, 32, 6); c.fillRect(58, 46, 12, 14);
      c.fillRect(54, 32, 5, 4); c.fillRect(69, 32, 5, 4); c.fillStyle = '#ffd84a'; c.fillRect(44, 15, 40, 10); c.fillRect(58, 6, 12, 10);
      c.fillStyle = '#8a5a2a'; c.fillRect(100, 14, 5, 92); c.fillStyle = '#c8d0d8'; c.fillRect(94, 12, 17, 24);
      c.fillStyle = '#3a8a4a'; c.fillRect(42, 98, 18, 16); c.fillRect(68, 98, 18, 16);
    });
    // the grandparents' card game, chalked on the gate's wall since 1983
    P('tulou_score', function (c) {
      var r = seeded(83);
      c.fillStyle = '#4a5a50'; c.fillRect(0, 0, S, S); c.strokeStyle = '#8a5a30'; c.lineWidth = 8; c.strokeRect(4, 4, S - 8, S - 8);
      c.fillStyle = '#f4f4ea'; c.font = 'bold 13px Verdana, sans-serif'; c.textAlign = 'left';
      c.fillText('CARDS SINCE 1983', 12, 24, 104); c.fillRect(12, 28, 104, 1.6);
      [['GRAN LIN', 4, 0], ['OLD CHEN', 3, 1], ['AUNT MEI', 5, 2], ['UNCLE WU', 0, 3]].forEach(function (q) {
        var y = 44 + q[2] * 18;
        c.font = 'bold 10px Verdana, sans-serif'; c.fillText(q[0], 12, y);
        c.strokeStyle = '#f4f4ea'; c.lineWidth = 1.5;
        for (var g = 0; g < q[1]; g++) {
          for (var k = 0; k < 4; k++) { c.beginPath(); c.moveTo(70 + g * 10 + k * 2, y - 8 + r()); c.lineTo(70 + g * 10 + k * 2, y); c.stroke(); }
          c.beginPath(); c.moveTo(68 + g * 10, y - 1); c.lineTo(78 + g * 10, y - 7); c.stroke();
        }
        if (!q[1]) c.fillText('(owes rice)', 66, y, 50);
      });
      c.fillText('NEXT GAME: NOW', 12, 116, 104);
    });
    // the smugglers' slate: what was owed, and by whom
    P('tulou_ledger', function (c) {
      c.fillStyle = '#34383c'; c.fillRect(0, 0, S, S); c.strokeStyle = '#8a5a30'; c.lineWidth = 7; c.strokeRect(3, 3, S - 6, S - 6);
      c.fillStyle = '#e8ece0'; c.font = 'bold 14px Verdana, sans-serif'; c.textAlign = 'left'; c.fillText('SALT OWED', 14, 26);
      c.font = '10px Verdana, sans-serif';
      ['Wang .... 6 bags', 'Zhang ... 2 bags', 'the magistrate', '.......... 40 bags', '"for soup"'].forEach(function (l, i) { c.fillText(l, 14, 46 + i * 15, 100); });
      c.strokeStyle = '#ff8a6a'; c.lineWidth = 2; c.beginPath(); c.moveTo(12, 57); c.lineTo(92, 57); c.stroke();
    });
    P('tulou_wine', function (c) {
      c.fillStyle = '#fbf2e0'; c.fillRect(0, 0, S, S); c.strokeStyle = '#96502c'; c.lineWidth = 7; c.strokeRect(4, 4, S - 8, S - 8);
      c.fillStyle = '#d8281c'; c.beginPath(); c.arc(40, 62, 27, 0, TAU); c.fill(); glyph(c, 'jiu', 24, 45, 32, '#ffe89a', 4);
      c.fillStyle = '#5a2a14'; c.font = 'bold 13px Verdana, sans-serif'; c.textAlign = 'center';
      c.fillText('WINE', 94, 46); c.fillText('SHOP', 94, 62); c.fillText('UP', 94, 78); c.fillRect(74, 88, 40, 5);
      c.beginPath(); c.moveTo(94, 98); c.lineTo(84, 110); c.lineTo(104, 110); c.fill();
    });
    // a string of firecrackers: red tubes in pairs, plaited on a gold cord
    P('tulou_crackers', function (c) {
      c.fillStyle = '#b81410'; c.fillRect(0, 0, S, S);
      for (var row = 0; row < 8; row++) for (var k = 0; k < 4; k++) {
        c.save(); c.translate(k * 32 + 16, row * 16 + 8); c.rotate((k % 2 ? 1 : -1) * 0.34);
        c.fillStyle = '#f0301c'; c.fillRect(-15, -6, 30, 11); c.fillStyle = 'rgba(255,255,255,0.3)'; c.fillRect(-15, -5, 30, 3);
        c.fillStyle = '#ffd23a'; c.fillRect(-15, -6, 4, 11); c.fillRect(11, -6, 4, 11); c.restore();
      }
      c.fillStyle = '#ffd23a'; for (k = 0; k < 4; k++) c.fillRect(k * 32 + 14.5, 0, 3, S);
    });
    // long rice noodles hung up to dry, cut out so the light comes through
    P('tulou_threads', function (c) {
      c.clearRect(0, 0, S, S);
      var r = seeded(71);
      for (var k = 0; k < 40; k++) {
        c.strokeStyle = k % 3 ? 'rgba(255,250,232,0.95)' : 'rgba(232,214,176,0.95)'; c.lineWidth = 2;
        var x = 2 + k * 3.2; c.beginPath(); c.moveTo(x, 0); c.quadraticCurveTo(x + r() * 3 - 1.5, 70, x + r() * 4 - 2, 118 + r() * 10); c.stroke();
      }
    });
    P('tulou_paving', function (c) {
      var r = seeded(41), y = 0;
      c.fillStyle = 'rgba(110,84,50,0.55)'; c.fillRect(0, 0, S, S);
      for (var row = 0; row < 5; row++) {
        var x = -r() * 20, h = 25.6;
        while (x < S) {
          var w = 24 + r() * 26;
          c.fillStyle = ['#efdcb4', '#e2cca0', '#f6e8c8', '#d8c090'][Math.floor(r() * 4)]; c.fillRect(x + 1.2, y + 1.2, w - 2.4, h - 2.4);
          c.fillStyle = 'rgba(255,255,255,0.28)'; c.fillRect(x + 1.2, y + 1.2, w - 2.4, 2);
          x += w;
        }
        y += h;
      }
    });
    // what there is to be done today
    P('tulou_notices', function (c) {
      c.fillStyle = '#8a5230'; c.fillRect(0, 0, S, S);
      var note = function (x, y, w, h, bg, a, title, lines) {
        c.save(); c.translate(x + w / 2, y + h / 2); c.rotate(a);
        c.fillStyle = bg; c.fillRect(-w / 2, -h / 2, w, h); c.fillStyle = '#d8281c'; disc(c, 0, -h / 2 + 3, 2.6);
        c.fillStyle = '#3a1c0c'; c.textAlign = 'center'; c.font = 'bold 9px Verdana, sans-serif'; c.fillText(title, 0, -h / 2 + 14, w - 6);
        c.font = '7px Verdana, sans-serif'; lines.forEach(function (l, i) { c.fillText(l, 0, -h / 2 + 24 + i * 9, w - 5); });
        c.restore();
      };
      note(6, 6, 58, 54, '#fff4d8', -0.05, 'TODAY', ['turn the chilies', 'turn the corn', 'turn the chilies']);
      note(68, 8, 54, 48, '#ffe08a', 0.06, 'LOST', ['one buffalo.', 'Not lost. Just', 'not moving.']);
      note(8, 66, 54, 56, '#ffd0c0', 0.04, 'WEDDING', ['all welcome', 'bring a bowl', '(and a chair)']);
      note(66, 62, 56, 60, '#d8f0ff', -0.04, 'PLEASE', ['return flags', 'to the hall', 'after use']);
    });
    // a house's door: two leaves, studs, a fortune paper on each
    P('tulou_door', function (c) {
      c.fillStyle = '#8a4a28'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#66391f'; c.fillRect(0, 0, S, 9); c.fillRect(0, 0, 9, S); c.fillRect(119, 0, 9, S); c.fillRect(62, 0, 4, S);
      for (var k = 0; k < 2; k++) {
        c.fillStyle = 'rgba(40,16,4,0.3)'; for (var j = 1; j < 4; j++) c.fillRect(9 + k * 57 + j * 13, 9, 1.6, S);
        c.fillStyle = '#d8281c'; c.fillRect(17 + k * 57, 30, 37, 50); glyph(c, k ? 'feng' : 'fu', 21 + k * 57, 38, 29, '#ffd84a', 4);
        c.fillStyle = '#f0be48'; disc(c, 56 + k * 16, 94, 4.4);
      }
    });
    // persimmons peeled and strung up, curtain after curtain of them
    P('tulou_curtain', function (c) {
      c.clearRect(0, 0, S, S);
      var r = seeded(89);
      for (var k = 0; k < 11; k++) {
        var x = 6 + k * 11.6, n = 9 + Math.floor(r() * 2);
        c.fillStyle = '#e8d8a8'; c.fillRect(x - 0.7, 0, 1.4, n * 12);
        for (var j = 0; j < n; j++) {
          var y = 8 + j * 12 + r() * 2;
          c.fillStyle = 'rgba(120,40,0,0.5)'; disc(c, x + 0.8, y + 1.2, 5.6);
          c.fillStyle = ['#ff7e1c', '#ff942e', '#f2661a'][Math.floor(r() * 3)]; disc(c, x, y, 5.4);
          c.fillStyle = 'rgba(255,236,190,0.8)'; disc(c, x - 1.6, y - 1.8, 1.5); c.fillStyle = '#6a7a2a'; c.fillRect(x - 2, y - 5.4, 4, 1.8);
        }
      }
    });
    // the bands of a rainbow, across the arc's width
    P('tulou_rainbow', function (c) {
      c.clearRect(0, 0, S, S);
      ['255,60,60', '255,150,40', '255,232,70', '90,220,110', '70,180,255', '130,110,240'].forEach(function (q, i) {
        var g = c.createLinearGradient(0, 0, S, 0);
        g.addColorStop(0, 'rgba(' + q + ',0)'); g.addColorStop(0.2, 'rgba(' + q + ',0.42)'); g.addColorStop(0.8, 'rgba(' + q + ',0.42)'); g.addColorStop(1, 'rgba(' + q + ',0)');
        c.fillStyle = g; c.fillRect(0, 14 + i * 16.6, S, 17);
      });
    });

    // ------------------------------------------- the lantern's paper figures
    var INKED = 'rgba(70,16,6,0.9)';
    var shadow = function (name, draw) { P(name, function (c) { c.clearRect(0, 0, S, S); c.fillStyle = INKED; c.strokeStyle = INKED; c.lineCap = 'round'; c.lineJoin = 'round'; draw(c); }); };
    var legs = function (c, x, y, l, a, w) {
      c.lineWidth = w || 9;
      c.beginPath(); c.moveTo(x, y); c.lineTo(x + a, y + l * 0.5); c.lineTo(x + a * 1.5, y + l); c.stroke();
      c.beginPath(); c.moveTo(x, y); c.lineTo(x - a * 0.9, y + l * 0.5); c.lineTo(x - a * 1.9, y + l * 0.86); c.stroke();
    };
    shadow('tulou_shadow_0', function (c) {                // a buffalo, a child on its back
      c.beginPath(); c.ellipse(60, 74, 36, 20, 0, 0, TAU); c.fill(); c.beginPath(); c.ellipse(102, 70, 14, 10, 0.4, 0, TAU); c.fill();
      c.lineWidth = 5; c.beginPath(); c.arc(100, 52, 15, 0.2, Math.PI * 0.9, true); c.stroke();
      c.lineWidth = 9; [34, 46, 76, 88].forEach(function (x, i) { c.beginPath(); c.moveTo(x, 86); c.lineTo(x + (i % 2 ? 5 : -4), 116); c.stroke(); });
      c.lineWidth = 3; c.beginPath(); c.moveTo(25, 68); c.quadraticCurveTo(12, 80, 14, 98); c.stroke();
      disc(c, 54, 30, 8); c.fillRect(46, 37, 16, 20); c.lineWidth = 3; c.beginPath(); c.moveTo(60, 44); c.lineTo(82, 36); c.stroke();
    });
    shadow('tulou_shadow_1', function (c) {                // a porter, two baskets on a pole
      disc(c, 64, 30, 9); c.beginPath(); c.moveTo(44, 28); c.lineTo(64, 12); c.lineTo(84, 28); c.fill();
      c.fillRect(54, 40, 20, 34); legs(c, 64, 72, 44, 13);
      c.lineWidth = 4; c.beginPath(); c.moveTo(10, 50); c.quadraticCurveTo(64, 36, 118, 50); c.stroke();
      [12, 116].forEach(function (x) { c.lineWidth = 2; c.beginPath(); c.moveTo(x, 50); c.lineTo(x - 9, 74); c.moveTo(x, 50); c.lineTo(x + 9, 74); c.stroke(); c.fillRect(x - 12, 74, 24, 17); });
    });
    shadow('tulou_shadow_2', function (c) {                // three ducks
      [[28, 84, 0.8], [66, 78, 1], [106, 88, 0.66]].forEach(function (q) {
        c.save(); c.translate(q[0], q[1]); c.scale(q[2], q[2]);
        c.beginPath(); c.ellipse(0, 0, 20, 12, 0, 0, TAU); c.fill(); disc(c, 16, -20, 8); c.fillRect(11, -20, 8, 18); c.fillRect(22, -21, 11, 4);
        c.beginPath(); c.moveTo(-18, -4); c.lineTo(-30, -14); c.lineTo(-16, 6); c.fill(); c.lineWidth = 3; c.beginPath(); c.moveTo(-3, 10); c.lineTo(-3, 22); c.moveTo(5, 10); c.lineTo(7, 22); c.stroke(); c.restore();
      });
    });
    shadow('tulou_shadow_3', function (c) {                // a child and a kite
      disc(c, 38, 62, 9); c.fillRect(30, 70, 16, 24); legs(c, 38, 92, 28, 9, 7);
      c.lineWidth = 5; c.beginPath(); c.moveTo(44, 76); c.lineTo(60, 60); c.stroke(); c.lineWidth = 1.6; c.beginPath(); c.moveTo(60, 60); c.lineTo(94, 30); c.stroke();
      c.beginPath(); c.moveTo(94, 8); c.lineTo(112, 28); c.lineTo(94, 48); c.lineTo(78, 28); c.fill(); c.lineWidth = 2.4; c.beginPath(); c.moveTo(94, 48); c.quadraticCurveTo(84, 62, 98, 74); c.stroke();
    });
    shadow('tulou_shadow_run', function (c) {              // somebody with your flag
      disc(c, 74, 30, 10); c.save(); c.translate(64, 58); c.rotate(0.34); c.fillRect(-11, -20, 22, 38); c.restore();
      legs(c, 56, 74, 44, 20, 10);
      c.lineWidth = 7; c.beginPath(); c.moveTo(70, 48); c.lineTo(92, 56); c.stroke();
      c.lineWidth = 4; c.beginPath(); c.moveTo(92, 66); c.lineTo(66, 4); c.stroke();
      c.beginPath(); c.moveTo(66, 4); c.quadraticCurveTo(40, 2, 14, 12); c.lineTo(20, 24); c.lineTo(10, 34); c.quadraticCurveTo(44, 28, 77, 30); c.fill();
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    // a string of firecrackers: a rattle of pops, tight, then a big one
    GA.register('br_tulou_crackers', function (vol) {
      for (var i = 0; i < 16; i++) {
        this.later(i * 46 + (i * 37) % 23, function () {
          this.noise({ filter: 'highpass', freq: 1800, freqEnd: 900, dur: 0.05, gain: 0.13 * vol });
          this.noise({ filter: 'lowpass', freq: 700, freqEnd: 180, dur: 0.06, gain: 0.1 * vol });
        });
      }
    });
    GA.register('br_tulou_bang', function (vol) {
      this.noise({ filter: 'lowpass', freq: 2400, freqEnd: 200, dur: 0.22, gain: 0.22 * vol });
      this.tone({ type: 'sine', freq: 150, freqEnd: 60, dur: 0.2, gain: 0.12 * vol });
    });
    GA.register('br_tulou_gong', function (vol) {
      this.tone({ type: 'sine', freq: 174, freqEnd: 158, dur: 2.6, gain: 0.14 * vol });
      this.tone({ type: 'sine', freq: 411, freqEnd: 402, dur: 1.9, gain: 0.05 * vol });
      this.tone({ type: 'triangle', freq: 662, freqEnd: 640, dur: 1.2, gain: 0.025 * vol });
      this.noise({ filter: 'bandpass', freq: 1200, dur: 0.16, gain: 0.07 * vol });
    });
    // the lion's drum: dong, dong, dong-ka-dong
    GA.register('br_tulou_drum', function (vol) {
      [0, 210, 420, 525, 630].forEach(function (at, i) {
        this.later(at, function () {
          this.tone({ type: 'sine', freq: i === 3 ? 230 : 128, freqEnd: i === 3 ? 180 : 70, dur: 0.17, gain: 0.13 * vol });
          this.noise({ filter: 'lowpass', freq: 900, freqEnd: 200, dur: 0.05, gain: 0.06 * vol });
        });
      }, this);
      this.later(420, function () { this.noise({ filter: 'highpass', freq: 5200, dur: 0.3, gain: 0.03 * vol }); });
    });
    // a trip-hammer landing in its mortar
    GA.register('br_tulou_thump', function (vol) {
      this.tone({ type: 'sine', freq: 92, freqEnd: 48, dur: 0.16, gain: 0.16 * vol });
      this.noise({ filter: 'lowpass', freq: 420, freqEnd: 120, dur: 0.1, gain: 0.1 * vol });
      this.later(60, function () { this.tone({ type: 'square', freq: 210, freqEnd: 160, dur: 0.05, gain: 0.02 * vol }); });
    });
    // the great wheel: old wood, and water let go
    GA.register('br_tulou_creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 96, freqEnd: 128, dur: 0.5, gain: 0.03 * vol });
      this.later(420, function () { this.tone({ type: 'sawtooth', freq: 122, freqEnd: 88, dur: 0.6, gain: 0.026 * vol }); });
      this.later(240, function () { this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 700, dur: 0.8, gain: 0.04 * vol }); });
    });
    GA.register('br_tulou_fall', function (vol) {
      this.noise({ filter: 'bandpass', freq: 620, freqEnd: 540, dur: 2.3, gain: 0.075 * vol });
      this.noise({ filter: 'highpass', freq: 3000, dur: 2.1, gain: 0.018 * vol });
    });
    GA.register('br_tulou_brook', function (vol) {
      for (var i = 0; i < 5; i++) {
        this.later(i * 170 + (i * 53) % 70, function () {
          var f = 700 + ((i * 211) % 500);
          this.tone({ type: 'sine', freq: f, freqEnd: f * 1.5, dur: 0.07, gain: 0.02 * vol });
        });
      }
    });
    // the wedding's shawm: a bright five-note tune
    GA.register('br_tulou_suona', function (vol) {
      [587, 659, 784, 880, 784, 988, 880].forEach(function (f, i) {
        this.later(i * 190, function () {
          this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 1.012, dur: i === 6 ? 0.44 : 0.17, gain: 0.034 * vol });
          this.tone({ type: 'square', freq: f * 2, dur: i === 6 ? 0.4 : 0.14, gain: 0.01 * vol });
        });
      }, this);
    });
    GA.register('br_tulou_burp', function (vol) {
      this.tone({ type: 'sawtooth', freq: 118, freqEnd: 64, dur: 0.42, gain: 0.08 * vol });
      this.noise({ filter: 'lowpass', freq: 380, freqEnd: 140, dur: 0.4, gain: 0.05 * vol });
    });
    GA.register('br_tulou_cheer', function (vol) {
      for (var i = 0; i < 4; i++) {
        this.later(i * 70, function () {
          this.tone({ type: 'triangle', freq: 330 + i * 60, freqEnd: 520 + i * 70, dur: 0.32, gain: 0.035 * vol });
          this.noise({ filter: 'bandpass', freq: 1300, freqEnd: 1900, dur: 0.3, gain: 0.025 * vol });
        });
      }
    });
    GA.register('br_tulou_card', function (vol) {
      this.noise({ filter: 'highpass', freq: 3600, freqEnd: 2000, dur: 0.06, gain: 0.07 * vol });
      this.later(70, function () { this.tone({ type: 'square', freq: 900, dur: 0.02, gain: 0.02 * vol }); });
    });
    GA.register('br_tulou_rake', function (vol) {
      this.noise({ filter: 'bandpass', freq: 2600, freqEnd: 1500, dur: 0.34, gain: 0.035 * vol });
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var child = Rigs.child, point = Rigs.point, hash = Rigs.hash, approach = Rigs.approach, clamp = Rigs.clamp;
    var TEAM = { red: '#c4281c', blue: '#0d69ac' }, TEAM_NEON = { red: '#ff6a54', blue: '#63c0ff' };
    var STRAWC = '#e6c878', WOODC = '#96502c', DARKW = '#66391f', CANE = '#98c440', CANED = '#6c9c30';
    var ease = function (x) { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
    var flat = function (a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); };
    var wrapA = function (a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; };
    var lerp = function (a, b, k) { return a + (b - a) * k; };

    /* A rig nobody across the valley need draw: skipped past ``far``. */
    var near = function (far, factory) {
      return function (spec, ctx) {
        var me = factory(spec, ctx);
        if (!me) return me;
        me.at = me.at || spec.p; me.radius = me.radius || 12;
        var draw = me.draw;
        me.draw = function (pen, t, c) { if (pen.away(me.at) < far + me.radius) draw(pen, t, c); };
        return me;
      };
    };
    var viewer = function (ctx) { var v = ctx && ctx.viewer ? ctx.viewer() : null; return v && v.eye ? v.eye : null; };
    var heard = function (ctx, p, r) { var e = viewer(ctx); return !!e && Math.hypot(e[0] - p[0], e[1] - p[1], e[2] - p[2]) < r; };
    /* true once every ``s`` seconds, on the same beat for everybody */
    var beat = function (me, key, t, s) {
      var k = Math.floor(t / s), was = me['_' + key];
      me['_' + key] = k;
      return was !== undefined && was !== k;
    };
    var flags = function (ctx) { return ctx && ctx.flagSpots ? ctx.flagSpots() || [] : []; };
    var people = function (ctx) { return ctx && ctx.players ? ctx.players() || [] : []; };
    /* Whoever has a flag in their arms and is nearest ``p`` (or null). */
    var runnerNear = function (ctx, p, reach) {
      var best = null, bd = reach;
      flags(ctx).forEach(function (f) {
        if (f.state !== 'carried' || !f.pos) return;
        var d = flat(f.pos, p);
        if (d < bd) { bd = d; best = { pos: f.pos, team: f.team, d: d }; }
      });
      return best;
    };
    var nearest = function (ctx, p, reach) {
      var list = people(ctx), best = null, bd = reach;
      for (var i = 0; i < list.length; i++) {
        if (!list[i].pos) continue;
        var d = Math.hypot(list[i].pos[0] - p[0], list[i].pos[1] - p[1], list[i].pos[2] - p[2]);
        if (d < bd) { bd = d; best = list[i]; }
      }
      return best;
    };

    // ------------------------------------------------------- the villagers
    /* Everybody out today is one of the shared mannequins (static/js/game/
       mannequin.js, through RelayFolk in blackout_relay_rigs.js), under the
       hats of a sunny valley. */
    var MQ = function () { return global.Mannequin; };
    var person = function (pen, f, o, fine) {
      var F = global.RelayFolk;
      return F && MQ() ? F.person(pen, f, o, fine) : null;
    };
    var pose = function () { var m = MQ(); return m ? m.merge.apply(null, arguments) : {}; };
    var HAT = {
      // a pointed straw hat, its rim underneath
      cone: function (pen, top, o) {
        pen.part(top, 'cone', [0, 0.2, 0], [3.1, 1.1, 3.1], o.hatColour || STRAWC);
        if (pen.near !== false) pen.part(top, 'cyl', [0, -0.33, 0], [3.12, 0.07, 3.12], '#b8934a');
      },
      // grey hair in a bun with a pin through it
      bun: function (pen, top) {
        pen.part(top, 'hemi', [0, -0.1, -0.06], [1.56, 0.6, 1.5], '#d8d8d4');
        pen.part(top, 'sph', [0, 0.18, -0.6], [0.7, 0.62, 0.62], '#c8c8c4');
        if (pen.near !== false) pen.part(top, 'cyl', [0, 0.2, -0.6], [0.09, 1.2, 0.09], '#e02c20', { rz: 1.2 });
      },
      // a square scarf tied under the chin
      shawl: function (pen, top, o) {
        pen.part(top, 'rbox', [0, -0.1, -0.05], [1.64, 0.5, 1.58], o.hatColour || '#e02c20');
        pen.part(top, 'rbox', [0, -0.7, -0.7], [1.62, 1.0, 0.24], o.hatColour || '#e02c20');
      }
    };
    /* A palm-leaf fan. */
    var fan = function (c) {
      return function (pen, h) {
        pen.part(h, 'cyl', [0, 0.75, 0.2], [1.5, 0.07, 1.5], c, { rx: Math.PI / 2 - 0.3 });
        pen.part(h, 'box', [0, 0.0, 0.1], [0.12, 0.9, 0.12], DARKW);
      };
    };
    /* A long rake: held across the body by both hands, its head ahead. */
    var rake = function (pen, f, reach, y0, y1, c) {
      var a = point(f, [0.3, y0, 0.4]), b = point(f, [0, y1, reach]);
      pen.rod(a, b, 0.14, '#c89a5a', null, 'box');
      var g = child(f, [0, y1, reach], 0, 0, 0);
      pen.part(g, 'box', [0, 0, 0], [2.0, 0.24, 0.3], c || DARKW);
      if (pen.near) for (var k = -2; k <= 2; k++) pen.part(g, 'box', [k * 0.42, -0.24, 0], [0.12, 0.4, 0.12], DARKW);
    };

    // ----------------------------------------------------- the great wheel
    /* Forty units across: bamboo and fir, a paddle and a slung tube to every
       foot of rim, turned by the river and emptying itself into the flumes. */
    Rigs.register('tulou_noria', near(900, function (spec, ctx) {
      var R = spec.r, W = spec.w, me = { at: spec.p, radius: R + 6, boost: 0, extra: 0 };
      me.event = function (kind) { if (kind === 'flag_capture') me.boost = 1; };
      me.update = function (dt, t) {
        me.boost = approach(me.boost, 0, 0.14, dt);
        me.extra += me.boost * dt * 1.1;
        if (beat(me, 'creak', t, 3.7) && heard(ctx, spec.p, 75)) ctx.sound('br_tulou_creak', spec.p, 0.7);
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1), fine = pen.away(spec.p) < 260, k, e;
        var w = child(f, [0, 0, 0], t * 0.17 + me.extra, 0, 0);
        var N = fine ? 28 : 16, step = TAU / N, ch = 2 * R * Math.tan(step / 2) * 1.03;
        for (k = 0; k < N; k++) {
          var s = child(w, [0, 0, 0], k * step, 0, 0);
          for (e = -1; e <= 1; e += 2) {
            pen.part(s, 'box', [e * W * 0.36, R - 0.5, 0], [0.5, 1.0, ch], k % 2 ? '#8a5a2e' : '#a06a34');
            pen.part(s, 'box', [e * W * 0.36, R * 0.7, 0], [0.34, 0.6, ch * 0.72], '#a8703a');
            if (k % 2 === 0) pen.part(s, 'box', [e * W * 0.36, R * 0.5, 0], [0.4, R - 0.8, 0.4], '#9a6434');
          }
          if (!fine) continue;
          pen.part(s, 'box', [0, R - 1.0, 0], [W * 0.86, 1.8, 0.24], '#d0a058');
          var g = child(s, [W * 0.42 * (k % 2 ? 1 : -1), R - 1.0, ch * 0.4], 1.86, 0, 0);
          pen.part(g, 'cyl', [0, 0, 0], [1.0, 3.2, 1.0], CANE, { dec: 'tulou_bamboo', dw: 1 });
          if (k % 7 === 0) pen.part(s, 'box', [0, R + 0.25, 0], [W * 0.95, 0.5, 0.5], '#e02c20');
        }
        pen.part(f, 'cyl', [0, 0, 0], [1.7, W + 8.6, 1.7], '#5a3a20', { rz: Math.PI / 2 });
        for (e = -1; e <= 1; e += 2) pen.part(w, 'cyl', [e * W * 0.36, 0, 0], [5.6, 0.5, 5.6], '#7a4a26', { rz: Math.PI / 2 });
        // what the tubes let go as they come over, and the river round the foot
        for (e = -1; e <= 1; e += 2) {
          pen.part(f, 'box', [e * 3.3, R - 1.9, -2.2], [0.9, 3.6, 2.8 + Math.sin(t * 9) * 0.3], '#d8f6ff', { a: 0.6, m: 'glass' });
          for (k = 0; k < 5; k++) {
            var u = (t * 1.7 + k / 5 + (e > 0 ? 0.13 : 0)) % 1;
            pen.part(f, 'box', [e * (2.6 + u * 1.0), R - u * u * 5.4, -4.6 + k * 1.1], [0.3, 0.9, 0.3], '#f2fbff', { a: 0.85 });
          }
        }
        for (k = 0; k < 7; k++) {
          var q = (t * 0.9 + k * 0.37) % 1;
          pen.part(f, 'sph', [(hash(k) - 0.5) * 5, -R + 1.3 + q * 1.6, -2.5 + (k - 3) * 1.4], [1.7 * (1 - q * 0.5), 1.0, 1.7 * (1 - q * 0.5)],
                   '#f2fbff', { a: 0.7 * (1 - q) });
        }
      };
      return me;
    }));

    /* A small wheel under the mill floor. */
    Rigs.register('tulou_millwheel', near(170, function (spec) {
      var R = spec.r, me = { at: spec.p, radius: R + 2 };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1), w = child(f, [0, 0, 0], t * 0.62 + (spec.seed || 0), 0, 0);
        for (var k = 0; k < 14; k++) {
          var s = child(w, [0, 0, 0], k * TAU / 14, 0, 0), ch = 2 * R * Math.tan(Math.PI / 14) * 1.03;
          for (var e = -1; e <= 1; e += 2) pen.part(s, 'box', [e * 1.1, R - 0.6, 0], [0.34, 0.7, ch], '#8a5a2e');
          pen.part(s, 'box', [0, R - 0.5, 0], [2.6, 1.5, 0.2], '#c8964e');
          if (k % 2 === 0) pen.part(s, 'box', [0, R * 0.5, 0], [0.3, R, 0.3], '#7a4a26');
        }
        pen.part(f, 'cyl', [0, 0, 0], [0.9, 7.6, 0.9], '#5a3a20', { rz: Math.PI / 2 });
        for (k = 0; k < 4; k++) {
          var q = (t * 1.3 + k * 0.27) % 1;
          pen.part(f, 'sph', [(k - 1.5) * 0.8, -R + 0.6 + q, -1.4 - q * 2], [1.0, 0.7, 1.0], '#f2fbff', { a: 0.7 * (1 - q) });
        }
      };
      return me;
    }));

    /* The trip-hammers: a camshaft along the wall treads their tails down
       one after another, and lets go. */
    Rigs.register('tulou_hammers', near(150, function (spec, ctx) {
      var n = spec.n, gap = spec.gap, me = { at: spec.p, radius: 14, was: [] };
      var phase = function (t, k) { return (t * 0.52 + k * 0.29 + (spec.seed > 0 ? 0.13 : 0)) % 1; };
      me.update = function (dt, t) {
        for (var k = 0; k < n; k++) {
          var u = phase(t, k);
          if (me.was[k] !== undefined && me.was[k] < 0.9 && u >= 0.9 && k % 2 === 0 && heard(ctx, spec.p, 34)) {
            ctx.sound('br_tulou_thump', [spec.p[0] + (k - (n - 1) / 2) * gap, spec.p[1], spec.p[2]], 0.5);
          }
          me.was[k] = u;
        }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        pen.part(f, 'cyl', [0, 3.0, -5.0], [0.9, Math.abs(gap) * n + 1.4, 0.9], '#7a4a26', { rz: Math.PI / 2 });
        for (var k = 0; k < n; k++) {
          var u = phase(t, k), x = (k - (n - 1) / 2) * gap;
          var up = u < 0.78 ? ease(u / 0.78) : (u < 0.9 ? 1 - Math.pow((u - 0.78) / 0.12, 2) : 0);
          pen.part(child(f, [x, 3.0, -5.0], 0, 0, 0), 'box', [0, 0, 0], [0.5, 2.2, 0.5], '#5a3a20', { rx: -u * TAU });
          var L = child(f, [x, 2.7, -3.0], -0.04 - up * 0.5, 0, 0);
          pen.part(L, 'box', [0, 0, 0.8], [0.5, 0.5, 6.2], '#a8703a');
          pen.part(L, 'cyl', [0, -0.35, 3.0], [1.1, 2.0, 1.1], '#d8c8a8');
          pen.part(L, 'box', [0, 0.5, 3.0], [1.3, 0.5, 1.3], DARKW);
          if (u > 0.9 && pen.near) for (var p = 0; p < 4; p++) {
            var q = (u - 0.9) * 10, a = p * 1.7 + k;
            pen.part(f, 'sph', [x + Math.cos(a) * q * 1.4, 2.0 + q * 0.7, Math.sin(a) * q * 1.4], [0.6, 0.5, 0.6], '#fbf6e8', { a: 0.6 * (1 - q) });
          }
        }
      };
      return me;
    }));

    // ------------------------------------------- the lantern with runners in it
    /* A running-horse lantern hung through both decks of the bridge: the
       heat of its lamp turns a drum of paper figures, and their shadows go
       round the paper for ever -- buffalo, ducks, a porter, a child with a
       kite.  Let anybody lift a flag and the figures are runners with it,
       going round three times as fast, in that flag's own colour. */
    Rigs.register('tulou_lantern', near(620, function (spec, ctx) {
      var R = spec.r, H = spec.h, me = { at: spec.p, radius: 12, spin: 0, heat: 0, team: 'red' };
      me.update = function (dt) {
        var out = null;
        flags(ctx).forEach(function (f) { if (f.state && f.state !== 'home') out = f.team; });
        if (out) me.team = out;
        me.heat = approach(me.heat, out ? 1 : 0, 1.8, dt);
        me.spin += dt * (0.24 + me.heat * 1.3);
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1), k, s, hot = me.heat > 0.5;
        var sway = child(f, [0, H / 2 + 1.6, 0], Math.sin(t * 0.7) * 0.012, 0, Math.cos(t * 0.6) * 0.012);
        var b = child(sway, [0, -H / 2 - 1.6, 0], 0, 0, 0);
        pen.part(b, 'cyl', [0, 0, 0], [R * 1.74, H * 0.8, R * 1.74], hot ? TEAM_NEON[me.team] : '#ffcf74', { m: 'neon' });
        for (k = 0; k < 8; k++) {
          s = child(b, [0, 0, 0], 0, me.spin + k * TAU / 8, 0);
          pen.part(s, 'box', [0, -0.2, R * 0.9], [R * 0.74, H * 0.6, 0.05], '#ffffff',
                   { dec: hot ? 'tulou_shadow_run' : 'tulou_shadow_' + (k % 4), a: -1 });
        }
        for (k = 0; k < 8; k++) {
          s = child(b, [0, 0, 0], 0, (k + 0.5) * TAU / 8, 0);
          pen.part(s, 'box', [0, 0, R], [0.34, H * 0.86, 0.34], '#c8281c');
          pen.part(s, 'box', [0, -H * 0.36, R * 1.0], [R * 0.8, 0.3, 0.2], '#f0be48');
          pen.part(child(s, [0, H * 0.43, R * 1.22], Math.sin(t * 1.6 + k) * 0.12, 0, 0), 'box', [0, -1.1, 0], [0.3, 2.2, 0.3], k % 2 ? '#f0be48' : '#e02c20');
        }
        pen.part(b, 'cyl', [0, H * 0.43, 0], [R * 2.5, 0.7, R * 2.5], '#c8281c');
        pen.part(b, 'cyl', [0, H * 0.43 + 0.45, 0], [R * 2.6, 0.24, R * 2.6], '#f0be48');
        pen.part(b, 'cone', [0, H * 0.43 + 1.5, 0], [R * 2.3, 1.9, R * 2.3], '#c8281c');
        pen.part(b, 'cyl', [0, -H * 0.43, 0], [R * 2.1, 0.7, R * 2.1], '#c8281c');
        pen.part(b, 'cyl', [0, -H * 0.43 - 0.44, 0], [R * 1.5, 0.3, R * 1.5], '#f0be48');
        pen.part(b, 'sph', [0, -H * 0.43 - 1.1, 0], [1.3, 1.1, 1.3], '#f0be48', { m: 'metal' });
      };
      return me;
    }));

    // ------------------------------------------------------------- water
    /* The water going away down a flume. */
    Rigs.register('tulou_run', near(150, function (spec) {
      var L = Math.hypot(spec.q[0] - spec.p[0], spec.q[2] - spec.p[2]), dir = spec.q[0] > spec.p[0] ? 1 : -1;
      var me = { at: [(spec.p[0] + spec.q[0]) / 2, spec.p[1], spec.p[2]], radius: L / 2 };
      me.draw = function (pen, t) {
        for (var k = 0; k < 30; k++) {
          var u = (t * 8 / L + k / 30) % 1, x = spec.p[0] + dir * u * L;
          if (pen.eye && Math.abs(pen.eye[0] - x) > 120) continue;
          var f = Rigs.frame([x, spec.p[1] + 0.02, spec.p[2] + (hash(k * 3.1) - 0.5) * spec.w * 0.7], 0, 1);
          pen.part(f, 'box', [0, 0, 0], [2.0 + hash(k) * 2, 0.07, 0.24], '#f2fbff', { a: 0.75 });
        }
      };
      return me;
    }));

    /* A little fall: threads of water, and what it does to the pool. */
    Rigs.register('tulou_fall', near(200, function (spec, ctx) {
      var me = { at: spec.p, radius: 14 };
      me.update = function (dt, t) { if (beat(me, 's', t, 2.2) && heard(ctx, spec.p, 42)) ctx.sound('br_tulou_fall', spec.p, 0.32); };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), h = spec.h, w = spec.w, k, u;
        for (k = 0; k < 14; k++) {
          u = (t * 0.95 + hash(k * 1.7)) % 1;
          pen.part(f, 'box', [(hash(k * 4.3) - 0.5) * w, -u * u * h, 0.5 + hash(k) * 0.5], [0.34, 2.4 + u * 2.2, 0.16], '#f6fdff', { a: 0.75 });
        }
        for (k = 0; k < 9; k++) {
          u = (t * 0.8 + k * 0.111) % 1;
          pen.part(f, 'sph', [(hash(k * 7.7) - 0.5) * w * 1.3, -h + 0.4 + u * 1.8, 0.6 + u * 2.0], [2.4, 1.3 * (1 - u) + 0.3, 2.0], '#f6fdff', { a: 0.55 * (1 - u) });
        }
      };
      return me;
    }));

    /* The Hundred-Jar Fall: fifty units of it, its spray, and the rainbow
       that has stood in the spray since anybody can remember. */
    Rigs.register('tulou_bigfall', near(900, function (spec, ctx) {
      var me = { at: spec.p, radius: 60 };
      me.update = function (dt, t) { if (beat(me, 's', t, 2.1) && heard(ctx, [spec.p[0], 10, spec.p[2]], 120)) ctx.sound('br_tulou_fall', [spec.p[0], 12, spec.p[2]], 1.0); };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, Math.PI, 1), h = spec.h, w = spec.w, k, u, fine = pen.away([spec.p[0], 20, spec.p[2]]) < 330;
        var n = fine ? 40 : 14;
        for (k = 0; k < n; k++) {
          u = (t * (0.42 + hash(k) * 0.14) + hash(k * 1.7)) % 1;
          pen.part(f, 'box', [(hash(k * 4.3) - 0.5) * w, -u * u * h, 0.3 + hash(k * 2.2) * 1.0],
                   [0.5 + hash(k * 9.1) * 1.3, 5 + u * 7, 0.2], k % 3 ? '#ffffff' : '#d4f4ff', { a: 0.62 });
        }
        for (k = 0; k < 16; k++) {
          u = (t * 0.46 + k / 16) % 1;
          pen.part(f, 'sph', [(hash(k * 7.7) - 0.5) * w * 1.15, -h + 0.6 + u * 7, 1.6 + u * 7], [6 + u * 5, 3.4, 5 + u * 4], '#ffffff', { a: 0.4 * (1 - u) });
        }
        if (fine) for (k = 0; k < 5; k++) {
          u = (t * 0.05 + k / 5) % 1;
          pen.part(f, 'sph', [(hash(k * 3.9) - 0.5) * 40, -h + 8 + u * 26, 8 + u * 22], [26, 12, 20], '#ffffff', { a: 0.13 * Math.sin(u * Math.PI) });
        }
        pen.part(f, 'rainbowarc', [6, -h + 3, 17], [66, 58, 0.4], '#ffffff', { dec: 'tulou_rainbow', dw: 1, a: -1 });
      };
      return me;
    }));

    /* Gold fish in the half-moon pond (built square, as fish are here). */
    Rigs.register('tulou_koi', near(110, function (spec) {
      var me = { at: spec.p, radius: 12, blocks: true };
      var C = [['#ff7a1c', '#fff4e6'], ['#fff4e6', '#e02c20'], ['#f0be48', '#ff7a1c'], ['#e02c20', '#fff4e6'], ['#2a2a30', '#ff9a3a'], ['#ff7a1c', '#ffcc20']];
      me.draw = function (pen, t) {
        for (var k = 0; k < 6; k++) {
          var w = 0.16 + hash(k + 1) * 0.12, a = t * w * (k % 2 ? 1 : -1) + k * 1.9 + (spec.seed || 0), r = 3 + (k % 3) * 2.2;
          var x = Math.cos(a) * r * 0.55 - 1.0, z = Math.sin(a) * r * 1.25;
          var yaw = Math.atan2(-Math.sin(a) * 0.55 * (k % 2 ? 1 : -1), Math.cos(a) * 1.25 * (k % 2 ? 1 : -1));
          var f = Rigs.frame([spec.p[0] + x, spec.p[1], spec.p[2] + z], yaw + Math.sin(t * 5 + k) * 0.12, 1.0);
          pen.part(f, 'box', [0, 0, 0], [0.6, 0.5, 1.5], C[k][0]);
          pen.part(f, 'box', [0, 0.06, 0.25], [0.62, 0.42, 0.5], C[k][1]);
          pen.part(f, 'box', [0, 0, 0.95], [0.46, 0.4, 0.5], C[k][0]);
          pen.part(child(f, [0, 0, -0.75], 0, Math.sin(t * 7 + k) * 0.6, 0), 'box', [0, 0, -0.4], [0.1, 0.6, 0.8], C[k][1]);
          pen.part(f, 'box', [0.4, -0.05, 0.3], [0.5, 0.06, 0.3], C[k][1], { ry: 0.5 });
          pen.part(f, 'box', [-0.4, -0.05, 0.3], [0.5, 0.06, 0.3], C[k][1], { ry: -0.5 });
        }
      };
      return me;
    }));

    // ---------------------------------------------------------- air
    /* Steam off whatever is cooking. */
    Rigs.register('tulou_steam', near(140, function (spec) {
      var s = spec.s || 1, n = spec.n || 4, seed = (spec.seed || 0) * 1.31, me = { at: spec.p, radius: 6 };
      me.draw = function (pen, t) {
        for (var k = 0; k < n; k++) {
          var u = (t * 0.34 + k / n + hash(seed + k) * 0.2) % 1;
          var f = Rigs.frame([spec.p[0] + Math.sin(t * 0.9 + k * 2 + seed) * 0.5 * s * (0.4 + u), spec.p[1] + u * 5.2 * s,
                              spec.p[2] + Math.cos(t * 0.7 + k + seed) * 0.4 * s * (0.4 + u)], 0, s);
          var w = 0.9 + u * 2.0;
          pen.part(f, 'sph', [0, 0, 0], [w, w * 0.86, w], '#ffffff', { a: 0.5 * Math.sin(Math.min(1, u * 1.15) * Math.PI) });
        }
      };
      return me;
    }));

    /* Mist getting up off the wet terraces and climbing the hill. */
    Rigs.register('tulou_mist', near(900, function (spec) {
      var w = spec.w, me = { at: spec.p, radius: w }, side = spec.p[0] > 0 ? 1 : -1;
      me.draw = function (pen, t) {
        for (var k = 0; k < 5; k++) {
          var u = (t * 0.011 + k / 5 + hash((spec.seed || 0) + k) * 0.1) % 1;
          var f = Rigs.frame([spec.p[0] + side * (u - 0.5) * w * 0.9, spec.p[1] - 6 + u * 22, spec.p[2] + (hash(k * 3 + (spec.seed || 0)) - 0.5) * w], 0, 1);
          pen.part(f, 'sph', [0, 0, 0], [46, 6, 62], '#fff8ea', { a: 0.15 * Math.sin(u * Math.PI) });
        }
      };
      return me;
    }));

    Rigs.register('tulou_clouds', near(1e6, function (spec) {
      var me = { at: spec.p, radius: 1e6 };
      me.draw = function (pen, t) {
        for (var k = 0; k < spec.n; k++) {
          var x = ((hash(k * 5.1) * 1700 + t * (2.2 + hash(k) * 2)) % 1700) - 850, z = (hash(k * 7.7) - 0.5) * 1500;
          var f = Rigs.frame([spec.p[0] + x, spec.p[1] + hash(k * 3.3) * 80, spec.p[2] + z], 0, 0.9 + hash(k * 2.3) * 1.2);
          pen.part(f, 'sph', [0, 0, 0], [70, 20, 40], '#fffaf0', { a: 0.92 });
          pen.part(f, 'sph', [20, 9, 5], [44, 24, 30], '#ffffff', { a: 0.92 });
          pen.part(f, 'sph', [-22, 6, -4], [40, 20, 28], '#fff4e0', { a: 0.92 });
        }
      };
      return me;
    }));

    /* Lanterns on a line over the street, a breeze going down it. */
    Rigs.register('tulou_string', near(260, function (spec) {
      var a = spec.p, b = spec.q, n = spec.n || 5, sag = spec.sag || 2, me = { at: [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2], radius: 12 };
      var at = function (u, t) {
        return [lerp(a[0], b[0], u) + Math.sin(t * 1.1 + (spec.seed || 0)) * 0.3 * Math.sin(u * Math.PI),
                lerp(a[1], b[1], u) - Math.sin(u * Math.PI) * sag, lerp(a[2], b[2], u)];
      };
      me.draw = function (pen, t) {
        var prev = at(0, t), k;
        for (k = 1; k <= n + 1; k++) { var q = at(k / (n + 1), t); pen.rod(prev, q, 0.1, '#4a3020', null, 'box'); prev = q; }
        for (k = 1; k <= n; k++) {
          var f = child(Rigs.frame(at(k / (n + 1), t), 0.6 * k, 0.86), [0, 0, 0], Math.sin(t * 1.7 + k + (spec.seed || 0)) * 0.12, 0, Math.cos(t * 1.4 + k) * 0.1);
          pen.part(f, 'box', [0, -1.8, 0], [0.24, 3.8, 0.24], '#f0be48');
          pen.part(f, 'sph', [0, -1.7, 0], [2.3, 2.0, 2.3], k % 2 ? '#ff4a2a' : '#ffb02a', { m: 'neon', dec: 'tulou_paper', dw: 1 });
        }
      };
      return me;
    }));

    /* A length of dyed cloth hung from a pole: it bellies in the wind, and
       swings aside for anybody who goes through it. */
    Rigs.register('tulou_cloth', near(330, function (spec, ctx) {
      var w = spec.w, h = spec.h, me = { at: [spec.p[0], spec.p[1] - h / 2, spec.p[2]], radius: 8, push: 0, side: 1 };
      var dec = spec.pattern ? { dec: 'tulou_batik', dw: 1 } : null;
      me.update = function (dt) {
        var p = nearest(ctx, me.at, 7), want = 0;
        if (p) {
          var dx = p.pos[0] - spec.p[0], dz = p.pos[2] - spec.p[2], yaw = spec.yaw || 0;
          var out = dx * Math.sin(yaw) + dz * Math.cos(yaw);
          if (Math.abs(out) < 3.4) { me.side = out > 0 ? -1 : 1; want = 1 - Math.abs(out) / 3.4; }
        }
        me.push = approach(me.push, want, want > me.push ? 9 : 2.4, dt);
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), s = spec.seed || 0, away = pen.away(me.at);
        if (away > 120) {
          pen.part(child(f, [0, 0, 0], Math.sin(t * 1.1 + s) * 0.1, 0, 0), 'box', [0, -h / 2, 0], [w, h, 0.1], spec.c, dec);
          return;
        }
        var cols = 4, cw = w / cols, rows = 3, rh = h / rows;
        for (var c = 0; c < cols; c++) {
          var g = child(f, [-w / 2 + (c + 0.5) * cw, 0, 0], 0, 0, 0);
          for (var r = 0; r < rows; r++) {
            var a = Math.sin(t * 1.5 + s + c * 0.7 - r * 0.9) * (0.05 + r * 0.05) + me.push * me.side * (0.28 + r * 0.1);
            g = child(g, [0, 0, 0], -a, 0, 0);
            pen.part(g, 'box', [0, -rh / 2, 0], [cw + 0.03, rh + 0.06, 0.08], spec.c, dec);
            g = child(g, [0, -rh, 0], 0, 0, 0);
          }
        }
      };
      return me;
    }));

    /* The wishing tree's ribbons. */
    Rigs.register('tulou_ribbons', near(180, function (spec) {
      var me = { at: spec.p, radius: 9 };
      me.draw = function (pen, t) {
        for (var k = 0; k < spec.n; k++) {
          var a = k * 2.4 + (spec.seed || 0), r = spec.r * (0.45 + hash(k) * 0.6);
          var f = Rigs.frame([spec.p[0] + Math.cos(a) * r, spec.p[1] + hash(k * 3) * 2.4, spec.p[2] + Math.sin(a) * r], a, 1);
          var g = child(f, [0, 0, 0], Math.sin(t * 1.9 + k) * 0.25, 0, Math.cos(t * 1.3 + k) * 0.15);
          pen.part(g, 'box', [0, -1.2, 0], [0.5, 2.4, 0.05], k % 4 ? '#e8281a' : '#ffd23a');
          pen.part(child(g, [0, -2.4, 0], Math.sin(t * 2.3 + k * 1.3) * 0.4, 0, 0), 'box', [0, -0.9, 0], [0.5, 1.8, 0.05], k % 4 ? '#ff4a34' : '#ffe27a');
        }
      };
      return me;
    }));

    /* Swallows: they hawk over the river and round the rings all day. */
    Rigs.register('tulou_swallows', near(420, function (spec) {
      var me = { at: spec.p, radius: spec.r + 10, blocks: true };
      var where = function (t, k) {
        var s = (spec.seed || 0) + k * 1.37, w = 0.5 + hash(s) * 0.35;
        return [spec.p[0] + Math.sin(t * w + s * 3) * spec.r * (0.4 + hash(s * 2) * 0.6), spec.p[1] + Math.sin(t * w * 1.7 + s) * 7,
                spec.p[2] + Math.cos(t * w * 0.8 + s * 5) * spec.r * (0.4 + hash(s * 5) * 0.6)];
      };
      me.draw = function (pen, t) {
        for (var k = 0; k < spec.n; k++) {
          var p = where(t, k), q = where(t + 0.06, k);
          var yaw = Math.atan2(q[0] - p[0], q[2] - p[2]), beatA = Math.sin(t * 13 + k * 2) * (Math.sin(t * 0.9 + k) > 0.2 ? 0.7 : 0.08);
          var f = child(Rigs.frame(p, yaw, 1.15), [0, 0, 0], -(q[1] - p[1]) * 1.4, 0, 0);
          pen.part(f, 'box', [0, 0, 0], [0.4, 0.36, 1.2], '#20284a');
          pen.part(f, 'box', [0, -0.12, 0.1], [0.34, 0.2, 0.9], '#fbf2e0');
          pen.part(f, 'box', [0, 0.02, 0.66], [0.32, 0.3, 0.3], '#c8482a');
          for (var e = -1; e <= 1; e += 2) {
            var g = child(f, [e * 0.18, 0.1, 0.1], 0, e * 0.35, e * beatA);
            pen.part(g, 'box', [e * 0.8, 0, -0.1], [1.6, 0.06, 0.42], '#20284a');
            pen.part(f, 'box', [e * 0.14, 0, -0.95], [0.1, 0.05, 0.9], '#20284a', { ry: -e * 0.22 });
          }
        }
      };
      return me;
    }));

    // ------------------------------------------------------- who is out today
    /* The grandparents on their bench outside the gate.  They have opinions
       about everybody: heads follow whoever comes past, and when somebody
       comes past with a flag every head on the bench goes with it, one after
       another, the fans going faster and faster -- and if it comes close they
       are up on their feet. */
    Rigs.register('tulou_elders', near(230, function (spec, ctx) {
      var n = spec.n || 5, base = [spec.p[0], spec.p[1] - 1.6, spec.p[2]], me = { at: spec.p, radius: 12, stir: 0, near: 0, who: [] };
      var LOOK = [{ hat: HAT.bun }, { hat: 'beret', hatColour: '#3a5a8a' }, { hat: HAT.shawl, hatColour: '#8a3ab8' }, { hat: 'bucket', hatColour: '#e8dcc0' },
                  { hat: HAT.bun }, { hat: HAT.cone }];
      for (var i = 0; i < n; i++) me.who.push({ look: 0, up: 0 });
      me.update = function (dt, t) {
        var r = runnerNear(ctx, spec.p, 95), seen = r ? r.pos : null, k;
        if (!seen) { var p = nearest(ctx, spec.p, 24); seen = p ? p.pos : null; }
        me.stir = approach(me.stir, r ? 1 : 0, 2.0, dt);
        me.near = r && r.d < 24 ? 1 : 0;
        if (me.near && !me.was && heard(ctx, spec.p, 70)) ctx.sound('br_tulou_cheer', spec.p, 0.8);
        me.was = me.near;
        for (k = 0; k < n; k++) {
          var w = me.who[k], at = point(Rigs.frame(base, spec.yaw, 1), [(k - (n - 1) / 2) * spec.along, 0, 0]);
          var want = seen ? clamp(wrapA(Math.atan2(seen[0] - at[0], seen[2] - at[2]) - spec.yaw), -1.5, 1.5)
                          : Math.sin(t * 0.23 + k * 2.1 + spec.seed) * 0.7;
          w.look = approach(w.look, want, seen ? 5.5 - k * 0.7 : 1.2, dt);
          w.up = approach(w.up, me.near, 3.4 - k * 0.3, dt);
        }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(base, spec.yaw, 1), fine = pen.away(spec.p) < 80, FC = ['#e8d49a', '#f0be48', '#e02c20', '#e8d49a', '#8ac24a'];
        for (var k = 0; k < n; k++) {
          var w = me.who[k], g = child(f, [(k - (n - 1) / 2) * spec.along, 0, 0], 0, 0, 0);
          var beatF = Math.sin(t * (2.6 + me.stir * 7) + k * 1.9) * (0.22 + me.stir * 0.14);
          var o = { sit: 'chair', seat: 1.6, sitK: 1 - ease(w.up), turn: w.look * 0.72, twist: w.look * 0.28, nod: Math.sin(t * 0.9 + k) * 0.05,
                    scale: 0.94 - (k % 3) * 0.03, hat: LOOK[k % 6].hat, hatColour: LOOK[k % 6].hatColour, t: t, seed: k };
          if (k === 1) { o.aimR = [-0.3, 0.4, 1.7]; o.aimL = [0.3, 0.4, 1.7]; }        // both hands on a stick
          else { o.hold = fan(FC[k % 5]); o.aimR = [-0.6 + beatF * 0.6, 1.5 + beatF, 1.5]; o.tip = beatF; o.la = -0.5; }
          if (w.up > 0.5) { o.la = -2.6 + Math.sin(t * 8 + k) * 0.3; o.lx = 0.3; }
          person(pen, g, o, fine);
          if (k === 1 && fine) pen.part(g, 'cyl', [0, 1.25, 1.9], [0.16, 2.5, 0.16], DARKW);
        }
      };
      return me;
    }));

    /* The card game under the longan: three grandparents and an empty stool.
       Stand at it and you are dealt in. */
    Rigs.register('tulou_cards', near(150, function (spec, ctx) {
      var side = spec.seed > 0 ? 1 : -1, seat = [spec.p[0] + side * 3.4, spec.p[1], spec.p[2]], me = { at: spec.p, radius: 8, hand: 0 };
      me.update = function (dt, t) {
        var p = nearest(ctx, seat, 3.6);
        var was = me.hand;
        me.hand = approach(me.hand, p ? 1 : 0, p ? 3 : 1.4, dt);
        if (was < 0.2 && me.hand >= 0.2 && ctx.sound) ctx.sound('br_tulou_card', spec.p, 0.9);
        if (beat(me, 'c', t, 2.6) && heard(ctx, spec.p, 22)) ctx.sound('br_tulou_card', spec.p, 0.3);
      };
      me.draw = function (pen, t) {
        var fine = pen.away(spec.p) < 60, f = Rigs.frame(spec.p, 0, 1), k, j, u = (t / 2.6) % 1, turn = Math.floor(t / 2.6) % 3;
        var S = [[-side * 3.4, 0], [0, -3.4], [0, 3.4]];
        for (k = 0; k < 3; k++) {
          var x = S[k][0], z = S[k][1], g = child(f, [x, 0, z], 0, Math.atan2(-x, -z), 0), play = turn === k ? Math.sin(Math.min(1, u * 2.2) * Math.PI) : 0;
          person(pen, g, { sit: 'chair', seat: 1.5, scale: 0.94, hat: [HAT.bun, 'boater', HAT.shawl][k], hatColour: ['#ddd', '#e8d49a', '#2c60d0'][k],
                           aimL: [0.5, 1.3, 1.4], aimR: [-0.4, 1.1 + play * 0.3, 1.4 + play * 0.9], nod: 0.18 + play * 0.1,
                           turn: me.hand > 0.3 ? (k === 0 ? 0 : (k === 1 ? -side : side) * 0.5) : Math.sin(t * 0.6 + k * 2) * 0.25, t: t }, fine);
          if (fine) for (j = 0; j < 5; j++) pen.part(child(g, [0.45, 2.55, 1.5], 0, 0, (j - 2) * 0.2), 'box', [0, 0.35, 0], [0.34, 0.6, 0.03], '#fffaf0');
        }
        if (!fine) return;
        for (k = 0; k < 9; k++) pen.part(f, 'box', [(hash(k) - 0.5) * 1.2, 2.74 + k * 0.02, (hash(k * 3) - 0.5) * 1.2], [0.4, 0.03, 0.6], k % 3 ? '#fffaf0' : '#ffd8c8', { ry: hash(k * 7) * 3 });
        for (k = 0; k < 5; k++) if (me.hand > 0.05) {
          pen.part(f, 'box', [side * lerp(0.2, 1.4, me.hand), 2.8, (k - 2) * 0.46 * me.hand], [0.6, 0.03, 0.38], '#fffaf0', { ry: (k - 2) * 0.1 });
          pen.part(f, 'box', [side * lerp(0.2, 1.4, me.hand), 2.83, (k - 2) * 0.46 * me.hand], [0.2, 0.02, 0.14], '#e02c20', { ry: (k - 2) * 0.1 });
        }
      };
      return me;
    }));

    /* Up on the roof, turning the trays: a push, a pull, a look at the sky. */
    Rigs.register('tulou_turner', near(300, function (spec) {
      var me = { at: spec.p, radius: 8 };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), s = spec.seed || 0, u = (t * 0.3 + hash(s)) % 1, fine = pen.away(spec.p) < 70;
        var rest = u > 0.8 ? ease((u - 0.8) * 8) * (1 - ease((u - 0.95) * 20)) : 0, push = Math.sin(t * 2.3 + s * 2) * (1 - rest);
        person(pen, f, { hat: HAT.cone, lean: 0.22 + push * 0.12 - rest * 0.3, twist: 0.25, aimR: [-0.2, 0.7, 1.5 + push * 0.4], aimL: [0.5, 1.2, 1.2 + push * 0.4],
                         ll: -0.25, rl: 0.2, nod: 0.3 - rest * 0.7, kit: [{ k: 'apron', c: spec.seed > 2 ? '#2c60d0' : '#e8dcc0' }], t: t }, fine);
        rake(pen, f, 4.6 + push * 1.1, 2.9, 0.1, '#c89a5a');
      };
      return me;
    }));

    /* On the threshing floor: one rakes, one tosses, one leans on it. */
    Rigs.register('tulou_rakers', near(260, function (spec, ctx) {
      var me = { at: spec.p, radius: 14 };
      me.update = function (dt, t) { if (beat(me, 'r', t, 2.8) && heard(ctx, spec.p, 34)) ctx.sound('br_tulou_rake', spec.p, 0.5); };
      me.draw = function (pen, t) {
        var fine = pen.away(spec.p) < 80, f = Rigs.frame(spec.p, 0, 1), s = spec.seed || 0;
        // the raker, going round backwards
        var a = -t * 0.09 + s, R = spec.r, st = t * 2.2;
        var g = child(f, [Math.cos(a) * R, 0, Math.sin(a) * R], 0, -a, 0);
        person(pen, g, pose(MQ() ? MQ().walk(st, 0.28) : {}, { hat: HAT.cone, lean: 0.2, aimR: [-0.3, 0.6, 1.4], aimL: [0.4, 1.1, 1.2] }), fine);
        rake(pen, g, 4.4, 2.8, 0.1, '#e8d49a');
        // the tosser: a basket up, the chaff away on the wind
        var g2 = child(f, [-3.0, 0, 3.4], 0, 0.6 + s, 0), up = Math.max(0, Math.sin(t * 2.6)), dn = Math.sin(t * 2.6);
        person(pen, g2, { hat: HAT.shawl, hatColour: '#e02c20', aimR: [-0.85, 1.0 + dn * 0.6, 1.5], aimL: [0.85, 1.0 + dn * 0.6, 1.5], lean: 0.1 - dn * 0.12, bob: up * 0.1 }, fine);
        pen.part(g2, 'cyl', [0, 2.9 + dn * 0.6, 1.9], [2.6, 0.24, 2.6], '#d8b070', { dec: 'tulou_weave', dw: 1, rx: -0.2 - dn * 0.2 });
        for (var k = 0; k < 14; k++) {
          var q = (t * 0.42 * 2.6 / TAU * 2 + k / 14) % 1;
          pen.part(g2, 'box', [Math.sin(k * 2.2) * 1.0 + q * 2.6, 3.2 + Math.sin(q * Math.PI) * 3.2 * (0.6 + hash(k) * 0.5), 1.9 + Math.cos(k * 1.9) * 0.9 - q * 1.4],
                   [0.2, 0.2, 0.2], k % 3 ? '#ffd040' : '#fff4d0', { ry: k + t * 3 });
        }
        var g3 = child(f, [5.0, 0, 5.6], 0, -2.4, 0);
        person(pen, g3, pose(MQ() ? MQ().idle(t, 3) : {}, { hat: HAT.cone, aimL: [0.7, 1.5, 0.9], twist: 0.1 }), fine);
        pen.part(g3, 'box', [0.9, 3.0, 1.0], [0.16, 6.0, 0.16], '#c89a5a');
        pen.part(g3, 'box', [0.9, 6.0, 1.0], [2.0, 0.24, 0.3], DARKW);
      };
      return me;
    }));

    /* The winnowing machine: somebody on the crank, the chaff out of its end. */
    Rigs.register('tulou_winnow', near(200, function (spec) {
      var me = { at: spec.p, radius: 9 };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), a = t * 4.2, k;
        var c = child(f, [3.0, 3.6, 2.0], 0, 0, a);
        pen.part(c, 'box', [0.5, 0, 0], [1.2, 0.2, 0.2], '#4a3020');
        pen.part(c, 'cyl', [1.0, 0, 0.3], [0.2, 0.8, 0.2], '#e8c890', { rx: Math.PI / 2 });
        for (k = 0; k < 4; k++) pen.part(child(f, [3.0, 3.6, 1.86], 0, 0, a + k * Math.PI / 2), 'box', [0, 1.1, 0], [0.7, 2.0, 0.06], '#d8a868');
        var hx = 3.0 + Math.cos(a) * 1.0, hy = 3.6 + Math.sin(a) * 1.0, g = child(f, [3.6, 0, 4.0], 0, Math.PI, 0);
        person(pen, g, { hat: HAT.cone, aimR: [-(3.6 - hx) * -1.0, hy - 2.0, 1.7], la: -0.3, lean: 0.12 + Math.sin(a) * 0.06 }, pen.away(spec.p) < 70);
        for (k = 0; k < 18; k++) {
          var q = (t * 0.9 + k / 18) % 1;
          pen.part(f, 'box', [-4.6 - q * 6, 3.6 - q * q * 3.2 + Math.sin(k * 3) * 0.6, Math.sin(k * 2.4) * (0.6 + q * 1.4)], [0.26, 0.12, 0.26], k % 4 ? '#ffe9a0' : '#ffd040', { a: 1 - q * 0.5, ry: k + t * 5 });
        }
      };
      return me;
    }));

    /* A child, a kite shaped like a carp, and all the sky there is. */
    Rigs.register('tulou_kite', near(500, function (spec) {
      var me = { at: [spec.p[0], spec.p[1] + 16, spec.p[2]], radius: 34 };
      me.draw = function (pen, t) {
        var s = spec.seed || 0, f = Rigs.frame(spec.p, Math.sin(t * 0.3 + s) * 0.4 + 2.2 * (s > 0 ? -1 : 1), 1), fine = pen.away(spec.p) < 80;
        var kx = spec.p[0] + Math.sin(t * 0.31 + s) * 11 + s * 10, ky = spec.p[1] + 38 + Math.sin(t * 0.53 + s) * 5, kz = spec.p[2] + 14 + Math.cos(t * 0.27) * 9;
        person(pen, f, { scale: 0.72, aimR: [-0.3, 2.6 + Math.sin(t * 2) * 0.2, 1.2], aimL: [0.3, 2.2, 1.2], nod: -0.5, lean: -0.14, hat: 'cap', hatColour: spec.colour }, fine);
        var hand = point(f, [0, 3.0, 0.9]), prev = hand;
        for (var k = 1; k <= 6; k++) {
          var u = k / 6, q = [lerp(hand[0], kx, u), lerp(hand[1], ky, u) - Math.sin(u * Math.PI) * 3.2, lerp(hand[2], kz, u)];
          pen.rod(prev, q, 0.07, '#ffffff', null, 'box'); prev = q;
        }
        var g = child(Rigs.frame([kx, ky, kz], Math.sin(t * 0.4) * 0.3 + (s > 0 ? -2.6 : 2.6), 1.4), [0, 0, 0], -0.5 + Math.sin(t * 1.1) * 0.12, 0, Math.sin(t * 0.8) * 0.2);
        pen.part(g, 'box', [0, 0, 0], [3.4, 2.0, 0.12], spec.colour);
        pen.part(g, 'box', [1.9, 0, 0], [0.8, 1.5, 0.14], '#ffcc20');
        pen.part(g, 'box', [1.2, 0.3, 0.1], [0.6, 0.6, 0.1], '#ffffff'); pen.part(g, 'box', [1.2, 0.3, 0.17], [0.3, 0.3, 0.06], '#1a1a1e');
        for (k = 0; k < 3; k++) pen.part(g, 'box', [0.2 - k * 0.7, 0, 0.09], [0.24, 1.7, 0.08], '#ffcc20');
        var tail = child(g, [-1.7, 0, 0], 0, 0, 0);
        for (k = 0; k < 7; k++) {
          tail = child(tail, [0, 0, 0], 0, Math.sin(t * 3 - k * 0.8) * 0.2, Math.sin(t * 2.4 - k * 0.7) * 0.22);
          pen.part(tail, 'box', [-0.6, 0, 0], [1.25, 1.1 - k * 0.12, 0.08], k % 2 ? '#ffcc20' : spec.colour);
          tail = child(tail, [-1.2, 0, 0], 0, 0, 0);
        }
      };
      return me;
    }));

    /* Picking persimmons from a ladder. */
    Rigs.register('tulou_ladder', near(220, function (spec) {
      var me = { at: spec.p, radius: 8 };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), k, s = spec.seed || 0, u = (t * 0.22 + hash(s)) % 1, reach = Math.sin(Math.min(1, u * 1.6) * Math.PI);
        for (k = -1; k <= 1; k += 2) pen.rod(point(f, [k * 0.9, 0, -1.6]), point(f, [k * 0.7, 8.6, 1.3]), 0.24, CANED, null, 'box');
        for (k = 1; k < 8; k++) pen.part(f, 'box', [0, k * 1.06, -1.6 + k * 0.36], [1.7, 0.16, 0.2], CANE);
        person(pen, child(f, [0, 3.7, -0.75], 0, 0, 0), { hat: HAT.cone, aimR: [-0.7, 2.2 + reach * 0.8, 0.9 + reach * 0.7], aimL: [0.7, 1.7, 1.1], ll: -0.2, lk: 0.4, nod: -0.35, sway: -0.08 - reach * 0.12 }, pen.away(spec.p) < 60);
        pen.part(f, 'cyl', [1.3, 5.6, -0.2], [1.2, 1.1, 1.2], '#d8b070', { dec: 'tulou_weave', dw: 1 });
        pen.part(f, 'sph', [1.3, 6.15, -0.2], [1.1, 0.7, 1.1], '#ff7e1c');
      };
      return me;
    }));

    /* Tea pickers, working along a row, both hands going like birds. */
    Rigs.register('tulou_pickers', near(220, function (spec) {
      var me = { at: spec.p, radius: 14 };
      me.draw = function (pen, t) {
        var fine = pen.away(spec.p) < 70;
        for (var k = 0; k < spec.n; k++) {
          var z = Math.sin(t * 0.07 + k * 2.2 + (spec.seed || 0)) * 3.4 + (k ? -7.5 : 7.5), f = Rigs.frame([spec.p[0], spec.p[1], spec.p[2] + z * 0.6], spec.yaw || 0, 1);
          var a = t * 5.5 + k * 2;
          person(pen, f, { hat: HAT.cone, hatColour: k ? '#f0d890' : STRAWC, lean: 0.4, nod: 0.2, aimR: [-0.5 + Math.sin(a) * 0.3, 0.6 + Math.abs(Math.sin(a)) * 0.4, 1.7],
                           aimL: [0.5 + Math.cos(a) * 0.3, 0.6 + Math.abs(Math.cos(a)) * 0.4, 1.7],
                           kit: [function (pen2, B, fr) {
                             pen2.part(fr.trunk, 'cyl', [0, 1.0, -1.2], [1.5, 1.9, 1.5], '#d8b070', { dec: 'tulou_weave', dw: 1 });
                             pen2.part(fr.trunk, 'sph', [0, 1.95, -1.2], [1.4, 0.7, 1.4], '#5cb038');
                           }] }, fine);
        }
      };
      return me;
    }));

    /* The dyer (or the chili man) at the vats. */
    Rigs.register('tulou_stirrer', near(200, function (spec) {
      var me = { at: spec.p, radius: 8 };
      me.draw = function (pen, t) {
        var a = t * 1.7, f = Rigs.frame(spec.p, 0, 1), g = child(f, [0, 0, 0], 0, spec.seed > 0 ? -2.2 : 2.2, 0);
        var hx = Math.cos(a) * 0.7, hz = Math.sin(a) * 0.5;
        person(pen, g, { hat: 'headband', hatColour: '#fff4da', lean: 0.16 + hz * 0.1, twist: hx * 0.18, aimR: [-0.3 + hx * 0.6, 1.5, 1.6 + hz * 0.4], aimL: [0.3 + hx * 0.6, 1.1, 1.5 + hz * 0.4],
                         kit: [{ k: 'apron', c: spec.seed > 0 ? '#2c60d0' : '#e02c20' }] }, pen.away(spec.p) < 60);
        pen.rod(point(g, [hx * 0.6, 4.6, 1.6 + hz * 0.3]), point(g, [hx * 1.7, 2.2, 4.4 + hz * 1.6]), 0.2, '#c89a5a', null, 'box');
      };
      return me;
    }));

    /* The dumpling cook: a lid up, a cloud, a lid down. */
    Rigs.register('tulou_cook', near(130, function (spec) {
      var me = { at: spec.p, radius: 6 };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), u = (t * 0.24 + (spec.seed || 0) * 0.3) % 1, up = Math.sin(Math.min(1, u * 1.5) * Math.PI);
        person(pen, f, { hat: 'chef', kit: [{ k: 'apron', c: '#fffaf0' }], aimR: [-0.8, 1.8 + up * 0.9, 1.4], aimL: [0.6, 1.2, 1.4], lean: 0.08, nod: 0.1 - up * 0.2, turn: Math.sin(t * 0.5) * 0.3 }, pen.away(spec.p) < 60);
        pen.part(f, 'cyl', [-0.9, 3.9 + up * 1.0, 2.5], [2.2, 0.4, 2.2], '#e8cc90', { dec: 'tulou_weave', dw: 1, rx: -up * 0.5 });
      };
      return me;
    }));

    /* The noodle maker: one rope of dough, pulled, doubled, pulled again. */
    Rigs.register('tulou_noodler', near(130, function (spec) {
      var me = { at: spec.p, radius: 6 };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), u = (t * 0.42) % 1, open = 0.5 - 0.5 * Math.cos(u * TAU), n = 2 + Math.floor((t * 0.42) % 4) * 3;
        var w = 0.7 + open * 1.25, y = 1.4 + Math.sin(u * TAU * 2) * 0.35;
        var o = { hat: 'headband', hatColour: '#e02c20', kit: [{ k: 'apron', c: '#fffaf0' }], aimR: [-w, y, 1.4], aimL: [w, y, 1.4], bob: -open * 0.12 };
        var fr = person(pen, f, o, pen.away(spec.p) < 60);
        if (!fr) return;
        var a = fr.hand.r.p, b = fr.hand.l.p;
        for (var k = 0; k < n; k++) {
          var sag = 1.6 - open * 0.9 + (k % 4) * 0.12 + Math.sin(t * 9 + k) * 0.06, off = (k / n - 0.5) * 0.5, prev = a;
          for (var j = 1; j <= 5; j++) {
            var v = j / 5, q = [lerp(a[0], b[0], v), lerp(a[1], b[1], v) - Math.sin(v * Math.PI) * sag, lerp(a[2], b[2], v) + off * Math.sin(v * Math.PI)];
            pen.rod(prev, q, 0.1, '#fff4da', null, 'box'); prev = q;
          }
        }
      };
      return me;
    }));

    /* The tray-maker in the bamboo, over and under. */
    Rigs.register('tulou_weaver', near(120, function (spec) {
      var me = { at: spec.p, radius: 6 };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), a = t * 3.1, k;
        person(pen, f, { sit: 'ground', hat: HAT.cone, aimR: [-0.5 + Math.sin(a) * 0.4, 0.7 + Math.cos(a) * 0.2, 1.7], aimL: [0.5 - Math.sin(a) * 0.4, 0.7 - Math.cos(a) * 0.2, 1.7], nod: 0.4, spread: 0.3 }, pen.away(spec.p) < 60);
        var g = child(f, [0, 1.25, 1.9], 0.5, Math.floor(t / 2) * 0.6 + ease((t / 2) % 1) * 0.6, 0);
        pen.part(g, 'cyl', [0, 0, 0], [3.2, 0.14, 3.2], '#d8b070', { dec: 'tulou_weave', dw: 1 });
        for (k = 0; k < 9; k++) pen.part(child(g, [0, 0.02, 0], 0, k * TAU / 9, 0), 'box', [0, 0, 2.0], [0.16, 0.06, 1.3 + hash(k) * 0.8], CANE);
      };
      return me;
    }));

    /* Upstairs in the Square House, everybody's favourite programme. */
    Rigs.register('tulou_tv', near(110, function (spec) {
      var me = { at: spec.p, radius: 8 };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), k, scene = Math.floor(t / 4) % 3, snow = (t % 13) < 0.7;
        pen.part(f, 'box', [0, 0.1, 0.06], [2.8, 2.0, 0.08], snow ? '#c8d0d8' : ['#7ad0ff', '#ffd27a', '#8ae08a'][scene], { m: 'neon' });
        if (snow) for (k = 0; k < 10; k++) pen.part(f, 'box', [(hash(k + Math.floor(t * 20)) - 0.5) * 2.4, (hash(k * 3 + Math.floor(t * 20)) - 0.4) * 1.6, 0.12], [0.3, 0.1, 0.03], '#3a4048');
        else {
          var x = Math.sin(t * 2.2) * 0.7;
          pen.part(f, 'box', [x, -0.2 + Math.abs(Math.sin(t * 6)) * 0.2, 0.13], [0.8, 0.7, 0.05], scene === 1 ? '#2a60c0' : '#e02c20');
          pen.part(f, 'box', [x + 0.2, 0.35 + Math.abs(Math.sin(t * 6)) * 0.2, 0.14], [0.4, 0.4, 0.05], '#ffe0b0');
          pen.part(f, 'box', [0, -0.75, 0.13], [2.6, 0.24, 0.05], '#3a8a3a');
        }
        pen.part(f, 'box', [1.2, -0.95, 0.12], [0.14, 0.14, 0.06], '#ff3a2a', { m: 'neon' });
        for (k = 0; k < 3; k++) {
          person(pen, child(f, [(k - 1) * 2.3, -4.3, 5.0 + (k % 2) * 0.8], 0, Math.PI, 0),
                 { sit: 'ground', scale: k === 1 ? 0.92 : 0.66, nod: -0.24, turn: Math.sin(t * 0.7 + k * 2) * 0.16, la: -0.4, ra: k === 2 && !snow ? -1.4 + Math.sin(t * 5) * 0.4 : -0.4,
                   hat: k === 1 ? HAT.bun : 'cap', hatColour: k ? '#2c60d0' : '#e02c20', lean: 0.1 }, pen.away(spec.p) < 60);
        }
      };
      return me;
    }));

    /* One jar in the wine cave is not quite finished fermenting. */
    Rigs.register('tulou_burp', near(70, function (spec, ctx) {
      var me = { at: spec.p, radius: 4 };
      me.update = function (dt, t) { if (beat(me, 'b', t + (spec.seed || 0) * 2, 11) && heard(ctx, spec.p, 20)) ctx.sound('br_tulou_burp', spec.p, 0.9); };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1), u = ((t + (spec.seed || 0) * 2) % 11) / 1.1, up = u < 1 ? Math.sin(u * Math.PI) : 0;
        pen.part(child(f, [0.7, 0.1, 0], 0, 0, -up * 0.6), 'cyl', [-0.7, 0.1, 0], [2.6, 0.4, 2.6], '#e02c20');
        for (var k = 0; k < 6 && u < 3; k++) {
          var q = u / 3;
          pen.part(f, 'sph', [Math.sin(k * 2) * (0.4 + q), 0.5 + q * (2.4 + hash(k) * 2), Math.cos(k * 2) * (0.4 + q)], [0.5, 0.5, 0.5], '#ffe0f0', { a: 0.7 * (1 - q) });
        }
      };
      return me;
    }));

    // ------------------------------------------------------- the great days
    /* Strings of firecrackers hung by the gates and the bridge.  They are
       for a capture: the scorer's own go up from the bottom, a rattle and a
       flash and red paper everywhere, and a new string is hung after. */
    Rigs.register('tulou_crackers', near(520, function (spec, ctx) {
      var h = spec.h, me = { at: [spec.p[0], spec.p[1] - h / 2, spec.p[2]], radius: h, lit: -99 };
      me.event = function (kind, msg) { if (kind === 'flag_capture' && (!msg || !msg.team || msg.team === spec.team)) me.lit = Rigs.clock() + hash(spec.p[0] + spec.p[2]) * 0.5; };
      me.update = function (dt, t) {
        var u = (t - me.lit) / 6.5;
        if (u > 0 && u < 1 && beat(me, 'c', t, 0.72) && heard(ctx, me.at, 190)) ctx.sound('br_tulou_crackers', me.at, 0.9);
        if (u >= 1 && me.last < 1 && heard(ctx, me.at, 240)) ctx.sound('br_tulou_bang', spec.p, 1.2);
        me.last = u;
      };
      me.draw = function (pen, t) {
        var u = (t - me.lit) / 6.5, left = u < 0 ? 1 : (u < 1 ? 1 - u : clamp((u - 2.6) * 1.4, 0, 1)), f = Rigs.frame(spec.p, 0, 1), k;
        var sway = child(f, [0, 0, 0], Math.sin(t * 1.3 + (spec.seed || 0)) * 0.03, 0, Math.cos(t * 1.1 + (spec.seed || 0)) * 0.03);
        var L = h * left, n = Math.max(1, Math.round(L / 2.2));
        if (left > 0.02) for (k = 0; k < n; k++) pen.part(sway, 'box', [0, -(k + 0.5) * L / n, 0], [1.3, L / n, 1.3], '#e8281a', { dec: 'tulou_crackers', dw: 1 });
        pen.part(sway, 'box', [0, 0.1, 0], [1.6, 0.6, 1.6], '#f0be48');
        if (u < 0 || u > 1.5) return;
        var burn = point(sway, [0, -L, 0]);
        for (k = 0; k < 8 && u < 1; k++) {
          var q = Math.floor(t * 22) * 7 + k;
          pen.part(Rigs.frame([burn[0] + (hash(q) - 0.5) * 2.6, burn[1] + (hash(q * 3) - 0.4) * 3, burn[2] + (hash(q * 5) - 0.5) * 2.6], 0, 1), 'sph', [0, 0, 0],
                   [0.5 + hash(q * 7) * 1.5, 0.5 + hash(q * 7) * 1.5, 0.5 + hash(q * 7) * 1.5], k % 2 ? '#fff6c0' : '#ffb040', { m: 'neon' });
        }
        for (k = 0; k < 26; k++) {
          var v = ((t - me.lit) * 0.42 + k / 26) % 1;
          if ((t - me.lit) * 0.42 + k / 26 < 0.05) continue;
          pen.part(Rigs.frame([burn[0] + Math.sin(k * 2.4) * v * 7, burn[1] + 1 + Math.sin(v * 2.6) * 3 - v * v * 9, burn[2] + Math.cos(k * 1.9) * v * 7], k + t * 6, 1), 'box', [0, 0, 0],
                   [0.44, 0.06, 0.3], k % 4 ? '#e8281a' : '#ff8a6a', { a: 1 - v * 0.6 });
        }
        for (k = 0; k < 6; k++) {
          var w = (t * 0.34 + k / 6) % 1;
          pen.part(Rigs.frame([burn[0] + Math.sin(k) * w * 3, burn[1] + w * 8, burn[2] + Math.cos(k) * w * 3], 0, 1), 'sph', [0, 0, 0], [2 + w * 5, 2 + w * 4, 2 + w * 5], '#e8e0d8', { a: 0.34 * (1 - w) });
        }
      };
      return me;
    }));

    /* The lion, rehearsing in the court: two people under it, a drum to keep
       them honest.  It goes for whoever is nearest, and rears for a capture. */
    Rigs.register('tulou_lion', near(300, function (spec, ctx) {
      var R = spec.r, me = { at: spec.p, radius: R + 8, look: 0, rear: 0, won: -99 }, C = spec.colour, G = '#ffcc20';
      me.event = function (kind, msg) { if (kind === 'flag_capture' && msg && msg.team === spec.team) me.won = Rigs.clock(); };
      var at = function (t) {
        var a = t * 0.42 + (spec.seed || 0);
        return [spec.p[0] + Math.sin(a) * R * 0.55, spec.p[2] + Math.sin(a * 2) * R * 0.72];
      };
      me.update = function (dt, t) {
        var h = at(t), p = nearest(ctx, [h[0], spec.p[1], h[1]], 22), q = at(t + 0.1), yaw = Math.atan2(q[0] - h[0], q[1] - h[1]);
        me.look = approach(me.look, p ? clamp(wrapA(Math.atan2(p.pos[0] - h[0], p.pos[2] - h[1]) - yaw), -1.0, 1.0) : 0, 4, dt);
        me.rear = approach(me.rear, t - me.won < 7 ? 1 : 0, 2.4, dt);
        if (beat(me, 'd', t, 3.2) && heard(ctx, spec.p, 60)) ctx.sound('br_tulou_drum', spec.p, 0.5);
      };
      me.draw = function (pen, t) {
        var y = spec.p[1], k, e, step = t * 6, fine = pen.away(spec.p) < 90, legC = C;
        var h = at(t), q = at(t + 0.1), yaw = Math.atan2(q[0] - h[0], q[1] - h[1]), hop = Math.abs(Math.sin(step * 0.5)) * 0.4 + me.rear * 2.2;
        var F = Rigs.frame([h[0], y, h[1]], yaw, 1);
        var H = child(F, [0, 4.2 + hop, 0.6], -0.1 + Math.sin(t * 3.1) * 0.16 - me.rear * 0.4, me.look + Math.sin(t * 1.7) * 0.22, Math.sin(t * 2.3) * 0.14);
        // the head: a great square puppet, its jaw going, its eyes blinking
        pen.part(H, 'box', [0, 0.3, 0], [3.8, 2.8, 2.8], C);
        pen.part(H, 'box', [0, 0.1, 1.5], [3.2, 1.2, 1.0], G);
        pen.part(H, 'box', [0, 0.36, 2.06], [0.9, 0.7, 0.4], '#ff7a6a');
        var jaw = child(H, [0, -0.8, 0.4], 0.12 + Math.abs(Math.sin(t * 4.4)) * 0.34, 0, 0);
        pen.part(jaw, 'box', [0, -0.2, 0.9], [3.0, 0.5, 2.0], C); pen.part(jaw, 'box', [0, 0.08, 0.9], [2.6, 0.14, 1.7], '#b81410');
        pen.part(jaw, 'box', [0, -0.9, 1.7], [1.5, 1.4, 0.24], '#ffffff', { dec: 'fa_wool', dw: 1 });
        for (e = -1; e <= 1; e += 2) {
          var lid = (t * 0.7 + hash(3)) % 1 < 0.05 ? 0.15 : 1;
          pen.part(H, 'box', [e * 1.05, 1.0, 1.45], [1.1, 1.1 * lid, 0.4], '#ffffff'); pen.part(H, 'box', [e * 1.0, 1.0, 1.68], [0.5, 0.6 * lid, 0.14], '#1a1a1e');
          pen.part(H, 'box', [e * 1.05, 1.74, 1.4], [1.4, 0.4, 0.5], '#ffffff', { dec: 'fa_wool', dw: 1 });
          pen.part(child(H, [e * 1.9, 1.2, -0.4], 0, 0, -e * (0.5 + Math.sin(t * 6 + e) * 0.3)), 'box', [e * 0.6, 0, 0], [1.3, 0.2, 0.9], G);
          pen.part(H, 'box', [e * 1.2, -0.1, 1.98], [0.5, 0.5, 0.1], '#ff9ab0');
        }
        pen.part(H, 'box', [0, 2.0, 0.2], [0.7, 0.9, 0.7], G); pen.part(H, 'box', [0, 1.5, 1.42], [0.8, 0.5, 0.2], '#8ae8ff', { m: 'metal' });
        pen.part(H, 'box', [0, 0.6, -1.5], [4.2, 3.2, 0.5], '#ffffff', { dec: 'fa_wool', dw: 1 });
        // the body, following where the head has been
        var prev = point(H, [0, 0.2, -1.6]);
        for (k = 1; k <= 5; k++) {
          var hb = at(t - k * 0.62), pb = [hb[0], y + 3.7 + Math.sin(step - k * 1.2) * 0.3 + (k < 3 ? me.rear * (2.2 - k * 0.8) : 0), hb[1]];
          var g = { p: [(prev[0] + pb[0]) / 2, (prev[1] + pb[1]) / 2, (prev[2] + pb[2]) / 2], r: Rigs.rot(Math.asin(clamp((pb[1] - prev[1]) / 3, -0.6, 0.6)), Math.atan2(prev[0] - pb[0], prev[2] - pb[2]), 0), s: 1 };
          var len = Math.hypot(prev[0] - pb[0], prev[1] - pb[1], prev[2] - pb[2]) + 0.5;
          pen.part(g, 'box', [0, 0, 0], [3.0 - k * 0.12, 1.7, len], k % 2 ? C : G, { dec: 'tulou_batik', dw: 1 });
          pen.part(g, 'box', [0, 1.0, 0], [0.8, 0.5, len], '#ffffff', { dec: 'fa_wool', dw: 1 });
          if (fine) for (e = -1; e <= 1; e += 2) pen.part(g, 'box', [e * 1.5, -1.0, 0], [0.2, 0.6, len], '#ffffff', { dec: 'fa_wool', dw: 1 });
          if (k === 1 || k === 4) for (e = -1; e <= 1; e += 2) {
            var sw = Math.sin(step + (e > 0 ? Math.PI : 0) + k) * 0.5, L = child(Rigs.frame([pb[0], y + 3.0 + (k === 1 ? me.rear * 1.4 : 0), pb[2]], Math.atan2(prev[0] - pb[0], prev[2] - pb[2]), 1), [e * 0.62, 0, 0], -sw, 0, 0);
            pen.part(L, 'box', [0, -1.4, 0], [0.95, 2.8, 1.0], legC); pen.part(L, 'box', [0, -1.7, 0], [1.2, 0.5, 1.25], '#ffffff', { dec: 'fa_wool', dw: 1 });
            pen.part(L, 'box', [0, -2.75, 0.2], [1.1, 0.4, 1.5], G);
          }
          prev = pb;
        }
        pen.part(Rigs.frame([prev[0], prev[1] + 0.8, prev[2]], t * 2, 1), 'box', [0, 0.5, 0], [0.5, 1.6, 0.5], '#ffffff', { dec: 'fa_wool', dw: 1, rz: Math.sin(t * 8) * 0.5 });
        if (me.rear > 0.3) {
          // the scroll it keeps in its mouth for the day
          var S = child(H, [0, -1.0, 2.0], 0.2, 0, 0);
          pen.part(S, 'box', [0, -1.9, 0], [1.7, 3.6, 0.08], '#e8281a', { dec: 'tulou_couplet' });
          pen.part(S, 'box', [0, -3.7, 0], [2.0, 0.24, 0.24], G);
        }
      };
      return me;
    }));

    /* The drum that keeps the lion's time, and a pair of cymbals. */
    Rigs.register('tulou_band', near(220, function (spec) {
      var me = { at: spec.p, radius: 6 };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), fine = pen.away(spec.p) < 60, u = (t % 3.2) / 3.2, hit = Math.max(0, Math.sin(u * TAU * 5)) * (u < 0.3 ? 1 : 0.35);
        pen.part(f, 'cyl', [0, 1.8, 2.0], [2.8, 2.2, 2.8], '#c8281c'); pen.part(f, 'cyl', [0, 2.95, 2.0], [2.6, 0.12, 2.6], '#f6e6c4');
        pen.part(f, 'cyl', [0, 2.7, 2.0], [2.95, 0.2, 2.95], '#f0be48', { m: 'metal' }); pen.part(f, 'box', [0, 0.4, 2.0], [2.4, 0.8, 2.4], DARKW);
        person(pen, f, { hat: 'headband', hatColour: '#e02c20', aimR: [-0.5, 1.3 + hit * 1.0, 1.4], aimL: [0.5, 1.3 + (1 - hit) * 0.7, 1.4], hold: 'mallet', holdL: 'mallet', nod: 0.1 + hit * 0.1 }, fine);
        var c = Math.abs(Math.sin(u * TAU * 2.5)) * 0.6, g = child(f, [3.2, 0, 0.6], 0, -0.3, 0);
        person(pen, g, { hat: 'headband', hatColour: '#ffcc20', aimR: [-0.25 - c, 1.7, 1.5], aimL: [0.25 + c, 1.7, 1.5], sway: Math.sin(t * 2) * 0.05 }, fine);
        for (var e = -1; e <= 1; e += 2) pen.part(g, 'cyl', [e * (0.25 + c), 3.7, 1.75], [1.3, 0.1, 1.3], '#f0be48', { rz: Math.PI / 2, m: 'metal' });
      };
      return me;
    }));

    /* The wedding: over the moon bridge and back again, all day, because the
       groom keeps wanting to see it from the other side. */
    Rigs.register('tulou_wedding', near(420, function (spec, ctx) {
      var X = 56, L2 = 2.4, loop = 4 * X + TAU * L2, V = 3.3, me = { at: [spec.p[0], 34, spec.p[2]], radius: X + 8 };
      var ground = function (x) { x = Math.abs(x); return x > spec.half ? spec.foot : spec.crown - (spec.crown - spec.foot) * ease(Math.ceil(x / 4 - 0.5) * 4 / spec.half); };
      var where = function (s) {
        s = ((s % loop) + loop) % loop;
        if (s < 2 * X) return [-X + s, -L2, Math.PI / 2];
        s -= 2 * X;
        if (s < Math.PI * L2) { var a = s / L2; return [X + Math.sin(a) * L2, -Math.cos(a) * L2, Math.PI / 2 - a]; }
        s -= Math.PI * L2;
        if (s < 2 * X) return [X - s, L2, -Math.PI / 2];
        s -= 2 * X; var b = s / L2;
        return [-X - Math.sin(b) * L2, Math.cos(b) * L2, -Math.PI / 2 - b];
      };
      var put = function (s, side) {
        var w = where(s), x = w[0] + Math.cos(w[2]) * -(side || 0) * 0, y = ground(w[0]);
        return child(Rigs.frame([spec.p[0] + x, y, spec.p[2] + w[1]], w[2], 1), [side || 0, 0, 0], 0, 0, 0);
      };
      me.update = function (dt, t) {
        if (beat(me, 'm', t, 5.6)) { var w = where(t * V - 14); var at = [spec.p[0] + w[0], ground(w[0]) + 4, spec.p[2] + w[1]]; if (heard(ctx, at, 85)) ctx.sound('br_tulou_suona', at, 0.7); }
      };
      me.draw = function (pen, t) {
        var M = MQ(), s0 = t * V, fine = pen.away(me.at) < 130, k, e, f;
        if (!M) return;
        var stride = function (i) { return M.walk(t * 4.6 + i * 1.3, 0.42); };
        // two lanterns on poles in front
        for (e = -1; e <= 1; e += 2) {
          f = put(s0, e * 0.9);
          person(pen, f, pose(stride(e), { hat: 'peaked', hatColour: '#e02c20', band: '#8c1c15', aimR: [-0.3, 1.4, 1.2] }), fine);
          pen.part(f, 'box', [-0.3, 4.2, 1.3], [0.14, 5.0, 0.14], DARKW);
          pen.part(f, 'sph', [-0.3, 7.2, 1.3], [1.7, 1.7, 1.7], '#ff4a2a', { m: 'neon', dec: 'tulou_paper', dw: 1 });
        }
        // two shawms and a gong
        for (k = 0; k < 2; k++) {
          f = put(s0 - 4 - k * 3.2, 0);
          person(pen, f, pose(stride(k + 2), { hat: 'cap', hatColour: '#e02c20', aimR: [-0.16, 2.1, 1.4], aimL: [0.16, 1.9, 1.7], nod: -0.16 + Math.sin(t * 5 + k) * 0.08 }), fine);
          pen.part(child(f, [0, 4.1, 1.5], 0.35, 0, 0), 'cone', [0, 0, 0.9], [0.9, 2.4, 0.9], '#f0be48', { rx: -Math.PI / 2, m: 'metal' });
        }
        f = put(s0 - 10.4, 0);
        person(pen, f, pose(stride(5), { hat: 'cap', hatColour: '#e02c20', aimL: [0.7, 1.9, 1.4], aimR: [-0.2 + Math.abs(Math.sin(t * 2.4)) * 0.5, 1.6, 1.6], hold: 'mallet' }), fine);
        pen.part(f, 'cyl', [0.8, 3.3, 1.7], [1.8, 0.16, 1.8], '#e8b040', { rx: Math.PI / 2, m: 'metal' });
        // the groom, on a small horse he does not trust
        f = put(s0 - 16, 0);
        if (global.Fauna) {
          me.A = me.A || global.Fauna.quad('horse', 3, { coat: '#f2ece0', scale: 0.72 });
          var gp = [f.p[0], f.p[1], f.p[2]];
          me.S = me.S || global.Fauna.state(gp, 0, 3);
          var dtH = me.tH ? t - me.tH : 0.016; me.tH = t;
          global.Fauna.drive(me.A, me.S, gp, clamp(dtH, 0.004, 0.09), t, {});
          var bl = pen.blocks; pen.blocks = true;
          global.Fauna.drawQuad(pen, me.A, me.S, t, fine ? 2 : 1);
          pen.blocks = bl;
          var up = Rigs.frame([gp[0], gp[1] + 4.5, gp[2]], me.S.yaw, 0.95);
          person(pen, up, { sit: 'astride', hat: 'tophat', hatColour: '#1a1a22', band: '#e02c20', kit: [{ k: 'scarf', c: '#e8281a' }], aimR: [-0.4, 0.8, 1.3], aimL: [0.4, 0.8, 1.3], turn: Math.sin(t * 0.8) * 0.9 }, fine);
        }
        // the sedan chair, and the four who drew the short straws
        var a = put(s0 - 22.4, 0), b = put(s0 - 30.4, 0), m = put(s0 - 26.4, 0), yaw = Math.atan2(a.p[0] - b.p[0], a.p[2] - b.p[2]);
        for (k = 0; k < 4; k++) {
          f = put(s0 - (k < 2 ? 22.4 : 30.4), k % 2 ? 0.95 : -0.95);
          person(pen, f, pose(stride(k * 2), { hat: HAT.cone, aimR: k % 2 ? null : [-0.9, 2.2, 0.3], aimL: k % 2 ? [0.9, 2.2, 0.3] : null }), fine);
        }
        var C = Rigs.frame([(a.p[0] + b.p[0]) / 2, Math.max(m.p[1], (a.p[1] + b.p[1]) / 2) + 2.2 + Math.sin(t * 4.6) * 0.12, (a.p[2] + b.p[2]) / 2], yaw, 1);
        var tip = Math.atan2(a.p[1] - b.p[1], 8); C = child(C, [0, 0, 0], -tip * 0.5, 0, Math.sin(t * 2.3) * 0.03);
        for (e = -1; e <= 1; e += 2) pen.part(C, 'box', [e * 0.95, 1.4, 0], [0.24, 0.24, 11.5], '#f0be48');
        pen.part(C, 'box', [0, 2.0, 0], [3.0, 4.2, 3.4], '#e8281a');
        for (e = -1; e <= 1; e += 2) {
          pen.part(C, 'box', [e * 1.52, 2.2, 0], [0.08, 3.0, 2.4], '#ffcc20', { dec: 'tulou_xi', ry: e * Math.PI / 2 });
          for (k = -1; k <= 1; k += 2) { pen.part(C, 'box', [e * 1.45, 2.0, k * 1.65], [0.3, 4.3, 0.3], '#f0be48'); pen.part(C, 'box', [e * 1.9, 4.3, k * 2.0], [0.4, 0.9 + Math.sin(t * 3 + k + e) * 0.1, 0.4], '#ffcc20'); }
        }
        pen.part(C, 'box', [0, 2.3, 1.74], [1.6, 2.4, 0.1], '#8c1210');
        pen.part(C, 'box', [0, 4.35, 0], [3.9, 0.5, 4.3], '#f0be48'); pen.part(C, 'box', [0, 4.85, 0], [2.9, 0.6, 3.2], '#e8281a'); pen.part(C, 'box', [0, 5.4, 0], [1.6, 0.6, 1.8], '#f0be48');
        pen.part(C, 'sph', [0, 6.1, 0], [0.9, 0.9, 0.9], '#ffcc20', { m: 'metal' });
        // the presents, and an aunt throwing rice
        for (k = 0; k < 3; k++) {
          f = put(s0 - 36 - k * 3.6, 0);
          person(pen, f, pose(stride(k + 1), k === 2 ? { hat: HAT.shawl, hatColour: '#ffcc20', aimR: [-0.6, 2.2 + Math.sin(t * 4) * 0.7, 1.3] } : { hat: 'boater', aimR: [-0.5, 1.0, 1.4], aimL: [0.5, 1.0, 1.4] }), fine);
          if (k < 2) { pen.part(f, 'box', [0, 3.0, 1.7], [1.7, 1.3, 1.3], k ? '#ffcc20' : '#e8281a'); pen.part(f, 'box', [0, 3.0, 1.7], [0.3, 1.34, 1.34], k ? '#e8281a' : '#ffcc20'); }
          else for (e = 0; e < 8; e++) { var v = (t * 0.66 + e / 8) % 1; pen.part(f, 'box', [-0.6 + Math.sin(e * 2) * v * 1.4, 4.6 + v * 2.6 - v * v * 6, 1.4 + v * 2.2], [0.12, 0.12, 0.12], '#ffffff'); }
        }
      };
      return me;
    }));

    /* The raft, its fisher, and the cormorants who do the work. */
    if (global.Fauna) {
      global.Fauna.BIRD.tulou_cormorant = { upright: 0.7, len: 1.7, span: 3.8, flap: 4, glide: 0.3, body: '#20242e', wing: '#181c24', tip: '#101318', belly: '#2a2e38', head: '#20242e',
        beak: '#e8a83a', leg: '#2a2a2e', beakLen: 0.5, hook: true, tail: 0.6, neckLen: 0.5, legLen: 0.3, walk: 'waddle' };
      global.Fauna.QUAD.tulou_buffalo = (function () {
        var D = {}, B = global.Fauna.QUAD.bull;
        for (var k in B) D[k] = B[k];
        D.hump = false; D.dewlap = false; D.coats = ['#5c5e6a', '#525460', '#666874']; D.alert = 30; D.flee = 0; D.decal = 'fa_hair';
        D.horns = { chance: 1, type: 'longhorn', colour: '#4a4438' }; D.walk = 2.2; D.ears = 'side'; D.earLen = 1.0;
        return D;
      })();
    }
    Rigs.register('tulou_raft', near(330, function (spec) {
      var z0 = spec.z0, z1 = spec.z1, me = { at: [spec.p[0], spec.p[1], (z0 + z1) / 2], radius: (z1 - z0) / 2 + 8, birds: [] };
      var B = global.Fauna;
      if (B) for (var i = 0; i < 3; i++) me.birds.push(B.bird('tulou_cormorant', i + (spec.seed || 0) * 3, { scale: 0.95 }));
      me.draw = function (pen, t) {
        var T = 92, u = ((t + (spec.seed || 0) * 31) % T) / T, go = u < 0.5 ? ease(u * 2) : 1 - ease(u * 2 - 1), dir = u < 0.5 ? 0 : Math.PI;
        var turning = Math.min(1, Math.min(Math.abs(u - 0.5), Math.min(u, 1 - u)) * 24);
        var yaw = dir + (1 - turning) * Math.PI * 0.5, z = lerp(z0, z1, go), x = spec.p[0] + Math.sin(t * 0.3) * 1.4;
        var p = [x, spec.p[1] + 0.12 + Math.sin(t * 1.3) * 0.08, z];
        if (pen.away(p) > 330) return;
        var f = child(Rigs.frame(p, yaw, 1), [0, 0, 0], Math.sin(t * 1.1) * 0.015, 0, Math.sin(t * 0.9) * 0.03), k, fine = pen.away(p) < 80;
        for (k = -3; k <= 3; k++) {
          pen.part(f, 'cyl', [k * 0.72, 0, 0], [0.74, 10.5, 0.74], k % 2 ? CANE : '#a8c850', { rx: Math.PI / 2, dec: 'tulou_bamboo', dw: 1 });
          pen.part(child(f, [k * 0.72, 0, 5.2], -0.42, 0, 0), 'cyl', [0, 0, 0.9], [0.7, 2.0, 0.7], CANE, { rx: Math.PI / 2 });
        }
        for (k = -1; k <= 1; k++) pen.part(f, 'box', [0, 0.42, k * 3.4], [5.4, 0.24, 0.4], DARKW);
        // poling: reach, lean on it, walk it back
        var w = (t * 0.42) % 1, push = Math.sin(w * TAU);
        person(pen, child(f, [0, 0.4, -2.4], 0, 0, 0), { hat: HAT.cone, hatColour: '#d8b860', lean: 0.12 + push * 0.16, twist: 0.5, aimR: [0.7, 1.9 + push * 0.4, 1.0], aimL: [1.1, 1.0 + push * 0.3, 0.9], ll: -0.2, rl: 0.24,
          kit: [function (pen2, B2, fr) { pen2.part(fr.trunk, 'cone', [0, 1.0, -0.1], [3.0, 2.4, 2.6], '#c8a050', { dec: 'tulou_straw', dw: 1 }); }] }, fine);
        pen.rod(point(f, [1.6, 7.4, -2.2 + push * 1.2]), point(f, [2.9, -1.4, -3.4 - push * 2.4]), 0.2, '#d8c060', null, 'box');
        pen.part(f, 'cyl', [-1.0, 1.0, 0.6], [1.8, 1.2, 1.8], '#d8b070', { dec: 'tulou_weave', dw: 1 });
        for (k = 0; k < 3; k++) pen.part(f, 'box', [-1.2 + k * 0.4, 1.7, 0.6 + (k % 2) * 0.3], [0.3, 0.24, 1.1], '#c8d8e0', { m: 'metal', ry: k });
        // the lamp on its bent cane, for the night shift
        pen.rod(point(f, [1.4, 0.4, 4.2]), point(f, [1.2, 5.0, 4.8]), 0.16, CANED, null, 'box');
        pen.part(f, 'sph', [1.2, 4.3, 5.2], [1.2, 1.2, 1.2], '#ffb02a', { m: 'neon', dec: 'tulou_paper', dw: 1 });
        var bl = pen.blocks; pen.blocks = true;
        for (k = 0; k < me.birds.length; k++) {
          var at = point(f, [[-1.6, 0.55, 3.0], [1.0, 0.55, 2.2], [0.2, 0.55, 4.6]][k]), dry = k === 1 ? 0.5 + 0.5 * Math.sin(t * 0.4) : 0;
          B.drawBird(pen, me.birds[k], { pos: at, yaw: yaw + (k - 1) * 0.7 + Math.sin(t * 0.3 + k) * 0.4, pitch: 0, roll: 0, spread: dry > 0.6 ? 0.8 : 0, flap: 1.2 + Math.sin(t * 5) * 0.2, glide: 0.4, legs: 1,
            peck: Math.max(0, Math.sin(t * 0.8 + k * 2) - 0.8) * 4, look: Math.sin(t * 0.9 + k * 2) * 0.8 }, t, fine ? 2 : 1);
        }
        pen.blocks = bl;
      };
      return me;
    }));

    // -------------------------------------------------------------- animals
    /* Ploughing: the buffalo, the plough, and somebody behind it talking to
       the buffalo. */
    Rigs.register('tulou_plough', near(330, function (spec, ctx) {
      var B = global.Fauna, a = spec.a, d = spec.d * 0.5, loop = 4 * a + TAU * d, me = { at: spec.p, radius: a + 14, s: null };
      if (!B) return null;
      var A = B.quad('tulou_buffalo', 5 + (spec.seed || 0), { horns: true }); if (A.horns) A.horns.len = 2.0;
      var where = function (s) {
        s = ((s % loop) + loop) % loop;
        if (s < 2 * a) return [-a + s, -d];
        s -= 2 * a;
        if (s < Math.PI * d) return [a + Math.sin(s / d) * d, -Math.cos(s / d) * d];
        s -= Math.PI * d;
        if (s < 2 * a) return [a - s, d];
        s -= 2 * a;
        return [-a - Math.sin(s / d) * d, Math.cos(s / d) * d];
      };
      var S = null;
      me.update = function (dt, t) {
        var w = where(t * 1.9 + (spec.seed || 0) * 20), p = [spec.p[0] + w[0], spec.p[1] - 0.25, spec.p[2] + w[1]];
        if (!S) S = B.state(p, 0, 5);
        var who = nearest(ctx, p, 18);
        B.drive(A, S, p, dt, t, { look: who ? who.pos : null, alert: who ? 0.5 : 0 });
        if (beat(me, 'moo', t, 17) && heard(ctx, p, 60)) ctx.sound('fa_moo', p, 0.4);
      };
      me.draw = function (pen, t) {
        if (!S) return;
        var s = t * 1.9 + (spec.seed || 0) * 20, fine = pen.away(S.pos) < 80;
        var bl = pen.blocks; pen.blocks = true; B.drawQuad(pen, A, S, t, fine ? 2 : 1); pen.blocks = bl;
        var w = where(s - 9.4), v = where(s - 9.0), y = Math.atan2(v[0] - w[0], v[1] - w[1]), f = Rigs.frame([spec.p[0] + w[0], spec.p[1] - 0.2, spec.p[2] + w[1]], y, 1);
        var M = MQ();
        if (M) person(pen, f, pose(M.walk(t * 3.4, 0.36), { hat: HAT.cone, aimR: [-0.35, 0.7, 1.6], aimL: [0.7, 1.9 + Math.max(0, Math.sin(t * 0.9)) * 0.7, 1.2], lean: 0.16 }), fine);
        var pl = where(s - 6.2), g = Rigs.frame([spec.p[0] + pl[0], spec.p[1], spec.p[2] + pl[1]], y, 1);
        pen.rod(point(f, [-0.3, 2.6, 1.6]), point(g, [0, 0.1, 0.2]), 0.3, '#7a4a26', null, 'box');
        pen.rod(point(g, [0, 1.0, -0.4]), point(Rigs.frame(S.pos, S.yaw, 1), [0, 3.6, 1.6]), 0.22, '#7a4a26', null, 'box');
        pen.part(g, 'wedge', [0, 0.1, 0.5], [0.9, 0.9, 1.4], '#8a9098', { m: 'metal' });
        for (var e = -1; e <= 1; e += 2) pen.rod(point(g, [e * 0.3, 0.8, 0]), point(Rigs.frame(S.pos, S.yaw, 1), [e * 1.6, 4.0, 1.9]), 0.1, '#e8d8a8', null, 'box');
        for (var k = 0; k < 7; k++) { var q = (t * 1.1 + k / 7) % 1; pen.part(g, 'box', [Math.sin(k * 2.3) * q * 1.6, 0.2 + Math.sin(q * 3) * 0.7, -0.4 - q * 1.2], [0.34, 0.24, 0.34], '#8a5e38'); }
      };
      return me;
    }));

    /* And the one who will not.  He has been standing on that path since
       Tuesday; an egret has moved in. */
    Rigs.register('tulou_buffalo', near(260, function (spec, ctx) {
      var B = global.Fauna, me = { at: spec.p, radius: 12 };
      if (!B) return null;
      var A = B.quad('tulou_buffalo', 9 + (spec.seed || 0), { horns: true, scale: 1.04 }), side = spec.seed > 0 ? 1 : -1; if (A.horns) A.horns.len = 2.4;
      var yaw = side * 0.5, S = B.state(spec.p, yaw, 9), egret = B.bird('heron', 4, { scale: 0.72 });
      egret.body = egret.wing = egret.belly = egret.head = egret.breast = '#fffdf6'; egret.tip = '#f0ece0';
      me.update = function (dt, t) {
        var who = nearest(ctx, spec.p, 16);
        B.drive(A, S, spec.p, dt, t, { look: who ? who.pos : null, alert: who ? 0.35 : 0, graze: 0, face: yaw });
        S.chew = Math.abs(Math.sin(t * 3.2));
        if (who && beat(me, 'sn', t, 6)) ctx.sound('fa_snort', spec.p, 0.5);
      };
      me.draw = function (pen, t) {
        var fine = pen.away(spec.p) < 80, bl = pen.blocks, u = (t % 11) / 11, pull = u < 0.66 ? 0.6 + 0.4 * Math.sin(t * 6) : 0;
        pen.blocks = true;
        B.drawQuad(pen, A, S, t, fine ? 2 : 1);
        B.drawBird(pen, egret, { pos: [spec.p[0], spec.p[1] + 5.7, spec.p[2]], yaw: yaw + 1.2, pitch: 0, roll: 0, spread: 0, flap: 0, glide: 0, legs: 1, oneLeg: true, peck: Math.max(0, Math.sin(t * 0.9) - 0.85) * 5, look: Math.sin(t * 0.5) * 0.8 }, t, fine ? 2 : 1);
        pen.blocks = bl;
        var F = Rigs.frame(spec.p, yaw, 1), nose = point(F, [0, 4.0, 5.4]);
        var g = child(F, [0, 0, 11.4 - (pull ? 0 : 0.6)], 0, Math.PI, 0);
        var o = pull ? { scale: 0.86, hat: HAT.cone, lean: -0.5 - pull * 0.1, aimR: [-0.2, 1.3, 1.5], aimL: [0.2, 1.0, 1.6], ll: -0.75, rl: -0.2, lk: 0.2, nod: 0.3, bob: -0.24 }
                     : { scale: 0.86, hat: HAT.cone, sit: 'ground', ra: -0.4, la: -1.6 + Math.sin(t * 5) * 0.4, nod: 0.3, turn: Math.sin(t * 2) * 0.4 };
        var fr = person(pen, g, o, fine);
        if (fr) { var hnd = fr.hand.r.p, mid = [(hnd[0] + nose[0]) / 2, Math.min(hnd[1], nose[1]) - (pull ? 0.1 : 1.9), (hnd[2] + nose[2]) / 2]; pen.rod(hnd, mid, 0.12, '#e8d8a8', null, 'box'); pen.rod(mid, nose, 0.12, '#e8d8a8', null, 'box'); }
      };
      return me;
    }));

    /* Ducks, in order of importance. */
    Rigs.register('tulou_ducks', near(150, function (spec, ctx) {
      var B = global.Fauna, me = { at: spec.p, radius: spec.r + 3, flock: [] };
      if (!B) return null;
      for (var i = 0; i < spec.n; i++) me.flock.push(B.bird('duck', i * 3 + (spec.seed || 0) * 7, { scale: i ? 0.52 : 1.05 }));
      me.update = function (dt, t) { if (beat(me, 'q', t, 7.5) && heard(ctx, spec.p, 36)) ctx.sound('fa_quack', spec.p, 0.4); };
      me.draw = function (pen, t) {
        var bl = pen.blocks, fine = pen.away(spec.p) < 60; pen.blocks = true;
        for (var k = 0; k < spec.n; k++) {
          var s = t * 0.24 - (k ? 0.2 + k * 0.16 : 0) + (spec.seed || 0), w = function (q) { return [Math.cos(q) * spec.r * (0.8 + 0.2 * Math.sin(q * 3)), Math.sin(q) * spec.r * (0.8 + 0.2 * Math.cos(q * 2))]; };
          var p = w(s), q = w(s + 0.03);
          B.drawBird(pen, me.flock[k], { pos: [spec.p[0] + p[0], spec.p[1] + Math.sin(t * 2 + k) * 0.04, spec.p[2] + p[1]], yaw: Math.atan2(q[0] - p[0], q[1] - p[1]), pitch: 0, roll: Math.sin(t * 3 + k) * 0.05,
            spread: 0, flap: 0, glide: 0, legs: 0.4, swim: true, step: t * 6 + k, peck: Math.max(0, Math.sin(t * 0.6 + k * 1.7) - 0.86) * 5, look: Math.sin(t * 0.7 + k) * 0.5 }, t, fine ? 2 : 1);
        }
        pen.blocks = bl;
      };
      return me;
    }));

    Rigs.register('tulou_hens', function (spec, ctx) {
      if (!global.Fauna) return null;
      var me = global.Fauna.Flock(spec, ctx, { kind: 'chicken', n: spec.n, r: spec.r, y: spec.p[1], shy: 5 });
      me.blocks = true;
      var draw = me.draw;
      me.draw = function (pen, t, c) { if (pen.away(spec.p) < 150) draw.call(me, pen, t, c); };
      return me;
    });

    /* The rooster over the gate.  He crows when his house's flag is lifted --
       long, loud, and until somebody does something about it -- and is
       convinced that this is what stops the thieves.  He also crows at
       nothing, to keep his hand in. */
    Rigs.register('tulou_rooster', near(330, function (spec, ctx) {
      var B = global.Fauna, me = { at: spec.p, radius: 6, alarm: 0, crow: -9 };
      if (!B) return null;
      var A = B.bird('chicken', 2, { rooster: true, scale: 2.1 });
      A.body = '#c8501c'; A.belly = '#e87a2a'; A.wing = '#7a2a14'; A.tip = '#1a4a3a'; A.head = '#ffb02a'; A.breast = '#8a2a16';
      me.update = function (dt, t) {
        var out = false;
        flags(ctx).forEach(function (f) { if (f.team === spec.team && f.state && f.state !== 'home') out = true; });
        me.alarm = approach(me.alarm, out ? 1 : 0, 2, dt);
        if ((out && beat(me, 'a', t, 4.2)) || (!out && beat(me, 'b', t + (spec.team === 'red' ? 0 : 19), 43))) {
          me.crow = t;
          if (ctx.sound) ctx.sound('fa_crow', spec.p, out ? 1.6 : 0.7);
        }
      };
      me.draw = function (pen, t) {
        var u = clamp((t - me.crow) / 1.4, 0, 1), c = Math.sin(u * Math.PI), bl = pen.blocks;
        pen.blocks = true;
        B.drawBird(pen, A, { pos: [spec.p[0], spec.p[1] + Math.abs(Math.sin(t * 9)) * 0.5 * me.alarm, spec.p[2]], yaw: (spec.yaw || 0) + Math.sin(t * 0.7) * 0.5, pitch: -0.3 * c, roll: 0, spread: Math.max(c * 0.7, me.alarm * (0.5 + 0.4 * Math.sin(t * 14))),
          flap: t * 14, glide: 0, legs: 1, tailUp: 0.4 + c * 0.3, headPitch: -0.7 * c, peck: 0, look: Math.sin(t * 1.4) * 0.7 * (1 - c), step: 0 }, t, pen.away(spec.p) < 90 ? 2 : 1);
        pen.blocks = bl;
      };
      return me;
    }));

    /* The cat asleep in the chrysanthemums, where it is not allowed. */
    Rigs.register('tulou_cat', near(130, function (spec, ctx) {
      var me = { at: spec.p, radius: 4, blocks: true, wake: 0 };
      me.update = function (dt) { me.wake = approach(me.wake, nearest(ctx, spec.p, 9) ? 1 : 0, 2, dt); };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0.7, 1), b = 1 + Math.sin(t * 1.5) * 0.03, C = '#fff4e2', O = '#f08a2a', w = me.wake, k;
        pen.part(f, 'cyl', [0, 0.2, 0], [5.6, 0.4, 5.6], '#ffe650', { dec: 'tulou_mum', dw: 1 });
        pen.part(f, 'box', [0, 0.95, 0], [2.6, 1.1 * b, 1.7], O); pen.part(f, 'box', [-0.4, 1.5 * b, 0], [0.5, 0.1, 1.72], C); pen.part(f, 'box', [0.5, 1.5 * b, 0], [0.4, 0.1, 1.72], C);
        var H = child(f, [1.5, 0.95 + w * 0.7, 0.7], 0, 0.6 - w * 0.4 + Math.sin(t * 0.8) * 0.3 * w, (1 - w) * 0.24);
        pen.part(H, 'box', [0, 0, 0], [1.2, 1.0, 1.1], O); pen.part(H, 'box', [0, -0.2, 0.6], [0.6, 0.44, 0.24], C); pen.part(H, 'box', [0, -0.04, 0.74], [0.2, 0.14, 0.06], '#ff8a9a');
        for (k = -1; k <= 1; k += 2) {
          pen.part(H, 'box', [k * 0.4, 0.62, 0], [0.34, 0.4, 0.2], O, { rz: -k * 0.2 });
          pen.part(H, 'box', [k * 0.3, 0.14, 0.57], [0.26, 0.05 + w * 0.2, 0.06], '#2a4a1a');
        }
        var T0 = child(f, [-1.4, 0.8, 0.5], 0, -0.6, 0);
        for (k = 0; k < 4; k++) { T0 = child(T0, [0, 0, 0], 0, 0.55 + Math.sin(t * 1.2 + k) * 0.14 * (0.4 + w), 0); pen.part(T0, 'box', [0, 0, 0.45], [0.36, 0.36, 1.0], k === 3 ? C : O); T0 = child(T0, [0, 0, 0.85], 0, 0, 0); }
        pen.part(f, 'box', [1.2, 0.6, 1.0], [0.9, 0.34, 0.4], C);
      };
      return me;
    }));
  }
  if (Rigs) {
    /* People with somewhere to be: a round of ``way`` points ([x, y, z],
       closed), full baskets going up and empty ones coming down.  They stop
       to gape at anybody who comes through with a flag. */
    Rigs.register('tulou_walkers', near(250, function (spec, ctx) {
      var way = spec.way, legs = [], total = 0, i;
      for (i = 0; i < way.length; i++) {
        var a = way[i], b = way[(i + 1) % way.length], len = Math.hypot(b[0] - a[0], b[2] - a[2]);
        if (len < 0.01) continue;
        legs.push({ a: a, b: b, len: len, from: total, yaw: Math.atan2(b[0] - a[0], b[2] - a[2]) });
        total += len;
      }
      var at = function (s) {
        s = ((s % total) + total) % total;
        var lo = 0, hi = legs.length - 1;
        while (lo < hi) { var m = (lo + hi + 1) >> 1; if (legs[m].from <= s) lo = m; else hi = m - 1; }
        var g = legs[lo], u = (s - g.from) / g.len;
        return { p: [lerp(g.a[0], g.b[0], u), lerp(g.a[1], g.b[1], u), lerp(g.a[2], g.b[2], u)], yaw: g.yaw };
      };
      var cx = 0, cz = 0, cy = 0, far = 0;
      way.forEach(function (q) { cx += q[0] / way.length; cy += q[1] / way.length; cz += q[2] / way.length; });
      way.forEach(function (q) { far = Math.max(far, Math.hypot(q[0] - cx, q[2] - cz)); });
      var me = { at: [cx, cy, cz], radius: far + 4, who: [] };
      var n = spec.n || 6, kinds = spec.kinds || 'ptbkuc';
      for (i = 0; i < n; i++) me.who.push({ k: kinds.charAt(i % kinds.length), yaw: 0, gape: 0, slow: 0, set: false });
      var HC = [STRAWC, '#f0d890', '#d8b860'], TC = ['#f02c1a', '#ffcc20', '#ff7e1c', '#ffe650', '#9450c4', '#fbf6e8'];
      me.update = function (dt, t) {
        for (var k = 0; k < n; k++) {
          var w = me.who[k], run = w.k === 'k' ? 2.1 : 1, s = t * 2.7 * run + k * total / n * (w.k === 'k' ? 1.37 : 1), q = at(s + 1.0);
          w.at = at(s); w.s = s;
          if (!w.set) { w.yaw = q.yaw; w.set = true; }
          w.yaw = Rigs.approachAngle(w.yaw, Math.atan2(q.p[0] - w.at.p[0], q.p[2] - w.at.p[2]), 6, dt);
          var r = pen0(w.at.p) ? runnerNear(ctx, w.at.p, 15) : null;
          w.gape = approach(w.gape, r ? 1 : 0, 4, dt);
          w.look = r ? clamp(wrapA(Math.atan2(r.pos[0] - w.at.p[0], r.pos[2] - w.at.p[2]) - w.yaw), -1.3, 1.3) : 0;
        }
      };
      var pen0 = function (p) { var e = viewer(ctx); return !e || flat(e, p) < 180; };
      me.draw = function (pen, t) {
        var M = MQ();
        if (!M) return;
        for (var k = 0; k < n; k++) {
          var w = me.who[k];
          if (!w.at || pen.away(w.at.p) > 210) continue;
          var kid = w.k === 'k', sc = kid ? 0.68 : 1, fine = pen.away(w.at.p) < 70, f = Rigs.frame(w.at.p, w.yaw, 1), ph = w.s / (3.26 * sc) * TAU;
          var o = pose(kid ? M.run(ph, 0.7) : M.walk(ph, 0.42), { scale: sc, turn: w.look * 0.8, t: t, seed: k });
          if (w.k === 'p') {                      // two baskets on a pole
            o.hat = HAT.cone; o.hatColour = HC[k % 3]; o.aimR = [-0.9, 2.3, 0.7]; person(pen, f, o, fine);
            var bob = Math.sin(ph * 2) * 0.1;
            pen.part(f, 'box', [-0.95, 4.3, 0], [0.2, 0.2, 7.4], '#c89a5a');
            for (var e = -1; e <= 1; e += 2) {
              pen.part(f, 'box', [-0.95, 3.1 - bob, e * 3.3], [0.08, 2.3, 0.08], '#8a6a3a');
              pen.part(f, 'cyl', [-0.95, 1.5 - bob, e * 3.3], [1.8, 1.1, 1.8], '#d8b070', { dec: 'tulou_weave', dw: 1 });
              pen.part(f, 'sph', [-0.95, 2.1 - bob, e * 3.3], [1.6, 0.8, 1.6], TC[(k + (e > 0 ? 1 : 0)) % 6]);
            }
          } else if (w.k === 't') {               // a tray on the head
            o.aimR = [-1.0, 2.9, 0.3]; o.aimL = [1.0, 2.9, 0.3]; person(pen, f, o, fine);
            pen.part(f, 'cyl', [0, 5.56, 0], [3.6, 0.26, 3.6], TC[k % 6], { dec: ['tulou_chili', 'tulou_corn', 'tulou_persimmon', 'tulou_mum', 'tulou_beans', 'tulou_noodle'][k % 6], dw: 1 });
          } else if (w.k === 'b') {               // a tall basket on the back
            o.hat = HAT.cone; o.hatColour = HC[k % 3]; o.lean = 0.2; person(pen, f, o, fine);
            pen.part(f, 'cyl', [0, 3.3, -1.15], [1.6, 2.2, 1.5], '#d8b070', { dec: 'tulou_weave', dw: 1, rx: 0.12 });
            pen.part(f, 'sph', [0, 4.5, -1.1], [1.5, 0.9, 1.4], TC[k % 6]);
          } else if (w.k === 'u') {               // a paper parasol
            o.hat = HAT.bun; o.aimR = [-0.3, 1.9, 1.2]; person(pen, f, o, fine);
            pen.part(f, 'box', [-0.3, 5.0, 0.9], [0.12, 3.4, 0.12], '#8a5a2e');
            pen.part(f, 'cone', [-0.3, 6.7, 0.8], [4.4, 1.0, 4.4], k % 2 ? '#e8281a' : '#3a8ad8');
            pen.part(f, 'cyl', [-0.3, 6.24, 0.8], [4.42, 0.06, 4.42], '#fff4da');
          } else if (w.k === 'c') {               // off to market with a hen under one arm
            o.hat = HAT.shawl; o.hatColour = ['#2c60d0', '#e02c20', '#9450c4'][k % 3]; o.aimL = [0.9, 1.1, 0.9]; person(pen, f, o, fine);
            pen.part(f, 'box', [1.15, 3.1, 0.6], [0.8, 0.9, 1.5], '#fffaf0'); pen.part(f, 'box', [1.15, 3.8, 1.3], [0.4, 0.8, 0.4], '#fffaf0');
            pen.part(f, 'box', [1.15, 4.3, 1.3], [0.12, 0.3, 0.36], '#e8281a'); pen.part(f, 'box', [1.15, 3.9, 1.6], [0.16, 0.16, 0.3], '#f0a020');
          } else {                                // a child, late for something, with a pinwheel
            o.hat = 'cap'; o.hatColour = k % 2 ? '#e8281a' : '#2c60d0'; o.ra = -2.3; person(pen, f, o, fine);
            var g = child(f, [-1.0, 4.4, 0.7], 0, 0, t * 9);
            pen.part(f, 'box', [-1.0, 3.9, 0.6], [0.09, 1.4, 0.09], '#fff4da');
            for (var v = 0; v < 4; v++) pen.part(child(g, [0, 0, 0], 0, 0, v * Math.PI / 2), 'box', [0.34, 0.2, 0.06], [0.6, 0.34, 0.05], v % 2 ? '#ffcc20' : '#e8281a');
          }
        }
      };
      return me;
    }));

    /* The neighbours, leaning on the gallery rails to see what the noise is
       about.  Everybody looks at whoever is making it. */
    Rigs.register('tulou_neighbours', near(190, function (spec, ctx) {
      var n = spec.n, me = { at: spec.p, radius: spec.r, won: -99, who: [] }, i;
      for (i = 0; i < n; i++) me.who.push({ look: 0, a: (spec.seed || 0) * 0.9 + (i + hash(i + (spec.seed || 0)) * 0.5) * TAU / n });
      me.event = function (kind, msg) { if (kind === 'flag_capture' && msg && msg.team === spec.team) me.won = Rigs.clock(); };
      me.update = function (dt, t) {
        var c = [spec.p[0], spec.p[1] - 6, spec.p[2]], r = runnerNear(ctx, c, 46), p = r || nearest(ctx, c, 40);
        for (var k = 0; k < n; k++) {
          var w = me.who[k], x = spec.p[0] + Math.cos(w.a) * spec.r, z = spec.p[2] + Math.sin(w.a) * spec.r, yaw = Math.atan2(spec.p[0] - x, spec.p[2] - z);
          w.p = [x, spec.p[1], z]; w.yaw = yaw;
          w.look = approach(w.look, p ? clamp(wrapA(Math.atan2(p.pos[0] - x, p.pos[2] - z) - yaw), -1.2, 1.2) : Math.sin(t * 0.3 + k * 2.3) * 0.6, p ? 4 : 1, dt);
          w.down = approach(w.down || 0.2, p ? clamp(Math.atan2(spec.p[1] + 4 - p.pos[1] - 3, flat(p.pos, w.p)), -0.2, 0.7) : 0.24, 3, dt);
        }
      };
      me.draw = function (pen, t) {
        var M = MQ(), joy = t - me.won < 8, H = ['bandana', HAT.bun, HAT.cone, 'cap', HAT.shawl, 'bucket', 'chef'];
        if (!M) return;
        for (var k = 0; k < n; k++) {
          var w = me.who[k];
          if (!w.p || pen.away(w.p) > 130) continue;
          var o = { lean: 0.26, aimL: [0.6, 1.0, 1.5], aimR: [-0.6, 1.0, 1.5], turn: w.look, nod: w.down - 0.2, hat: H[(k + spec.seed) % 7], hatColour: ['#e02c20', '#2c60d0', STRAWC, '#3a8a4a', '#ffb02a'][(k * 3 + spec.seed) % 5], t: t, scale: k % 4 === 3 ? 0.8 : 1 };
          if (joy) o = pose(o, M.cheer(t, k), { aimL: null, aimR: null });
          else if (k % 3 === 1) o = pose(o, { aimR: null }, M.wave(t * 0.6 + k, -1), w.look ? {} : {});
          person(pen, Rigs.frame(w.p, w.yaw, 1), o, pen.away(w.p) < 55);
          if (k % 3 === 2 && !joy) pen.part(Rigs.frame(w.p, w.yaw, 1), 'box', [0, 2.2, 1.9], [1.8, 1.9 + Math.sin(t * 1.4 + k) * 0.1, 0.08], k % 2 ? spec.cloth : '#fff4da', { dec: 'tulou_batik', dw: 1, rx: Math.sin(t * 1.9 + k) * 0.08 });
        }
      };
      return me;
    }));
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro && Intro.kit) {
    var K = Intro.kit;
    Intro.register('br_tulou', {
      tagline: 'Everybody is out. Everything is ripe.',
      accent: '#ff8a2a',
      cues: [[0.3, 'br_tulou_gong', 0.8], [1.6, 'br_tulou_crackers', 0.6]],
      tagY: 760, tagAt: 2.4,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        ctx.fillStyle = '#ffe2a6'; ctx.fillRect(0, 0, K.VW, K.VH);
        ctx.fillStyle = '#7cc242'; ctx.fillRect(0, 560, K.VW, K.VH - 560);
        ctx.fillStyle = '#f0bc68'; ctx.fillRect(420, 330, 760, 260);
        ctx.fillStyle = '#667080'; ctx.fillRect(380, 300, 840, 44);
        ['#f02c1a', '#ffcc20', '#ff7e1c', '#f02c1a', '#ffe650', '#ff7e1c', '#ffcc20'].forEach(function (c, i) {
          ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(440 + i * 120, 314 + Math.sin(t * 2 + i) * 2, 46, 14, 0, 0, TAU); ctx.fill();
        });
      },
      title: function (ctx, t, d, run) {
        var s = K.seg(t, 1.4, 2.0);
        if (s <= 0) return;
        var name = (run.info.name || 'Roundhouse Harvest').toUpperCase();
        ctx.save(); ctx.globalAlpha = s; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.font = K.fitSize(ctx, name, '#px ' + K.HEAVY, 110, 1300, 0.02) + 'px ' + K.HEAVY;
        ctx.lineWidth = 14; ctx.strokeStyle = '#5a1a0e'; ctx.strokeText(name, K.VW / 2, 200);
        ctx.fillStyle = '#ffcc20'; ctx.fillText(name, K.VW / 2, 200);
        ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('br_tulou', {
      camera: [[-34, 34, 52], [0, 5, 0], 50],
      sky: { top: '#86c4f4', horizon: '#ffe2a6', sun: [0.24, 0.66, 0.5], clouds: 0.55, tint: '#fff0d0' },
      build: function (parts, k) {
        k.box([0, -0.5, 0], [200, 1, 200], '#7cc242', { st: 1 });
        var C = ['#f02c1a', '#ffcc20', '#ff7e1c', '#ffe650'];
        for (var i = 0; i < 20; i++) {
          var a = i * TAU / 20, x = Math.cos(a) * 20, z = Math.sin(a) * 20;
          k.box([x, 5, z], [4, 10, 4], '#f0bc68');
          k.shape('cyl', [x, 11.4, z], [5.6, 0.5, 5.6], C[i % 4]);
          k.box([x, 10.6, z], [6.6, 1.1, 6.6], '#667080');
        }
        k.box([0, 3, 0], [9, 6, 9], '#e02c20');
        k.box([0, 6.6, 0], [12, 1.2, 12], '#667080');
      }
    });
  }
})(window);
