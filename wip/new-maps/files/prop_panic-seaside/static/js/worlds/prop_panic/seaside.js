/* Sandcastle Bay (Prop Panic) -- the place's own client script
   (app/game/maps/events/prop_panic/seaside.py builds the place,
   app/game/worlds/area_rules/prop_panic/seaside.py keeps its rules): its
   decals, its sounds, its moving scenery, the client's half of the gulls,
   its arrival scene and its world-page picture.

   Rigs (all drawn, none solid):
     sea_surf        the waves coming in: foam up the sand and back, glints
     sea_admiral     the Admiral, on the Old Light: he watches whoever is
                     nearest, and gets up when it is time
     sea_perch       gulls sat along rails and roofs; they get up if you come
     sea_wheel       gulls going round over the bay, or a crowd at a cliff
     sea_donkeys     the donkey ride: three of them, in hats
     sea_carousel    the sea-horses going round, up and down
     sea_slide       somebody on a mat, down the helter-skelter
     sea_steamer     the paddle steamer, up and down the bay
     sea_plane       the aeroplane and its banner
     sea_kites       the kites over the meadow, and who is on the string
     sea_punch       Punch and Judy, the crocodile, the sausages
     sea_pennies     the penny falls; sea_reels the machines round them
     sea_crabs       crabs, sideways
     sea_band        the band on the bandstand
     sea_drippy      Mr Drippy's cone, turning; the queue; the drips
     sea_bunting     bunting; sea_bulbs lamps on a wire, chasing
     sea_cliffrail   the two cars of the cliff railway, one up, one down
     sea_golf        the windmill, the whale and the rest of the obstacles
     sea_lamp        the light on the end of the mole, and the Old Light's
     sea_fish        what lives in the aquarium
     sea_dancers     the tea dance; sea_chandelier over it
     sea_ghosts      what gets out in the ghost train
     sea_bathers     people in the water, rubber rings
     sea_counting    the officer counting sand, and the tally
     sea_deckchair   somebody and a deckchair (the deckchair wins)
     sea_train       the model village's railway
     sea_folk        everybody else: sunbathers, diners, drinkers, a crowd
     sea_kraken      it is made of sand.  It blinked.
     sea_washing     sheets on a line */
(function (global) {
  'use strict';
  var NAME = 'Sandcastle Bay', ACCENT = '#2fc0b8';
  var TAU = Math.PI * 2;
  var RED = '#e23b34', CREAM = '#fbf3dc', TURQ = '#2fc0b8', YELLOW = '#ffd23c', NAVY = '#24407a', PINK = '#ff8fb4',
      WHITE = '#fdfdf8', GOLD = '#e6b83c', SAND = '#ffdf98';

  // =============================================================== decals
  /* 128 by 128, drawn once each.  The ones that clear first are laid over
     whatever colour the part has. */
  var Tx = global.Textures;
  if (Tx && Tx.registerPainter) {
    var S = 128;
    var paint = function (name, fn) {
      Tx.registerPainter('sea_' + name, function (c) { c.lineJoin = 'round'; c.lineCap = 'round'; fn(c, seeded(name.length * 977 + name.charCodeAt(0) * 31)); });
    };
    var seeded = function (s) {
      return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
    };
    var fill = function (c, colour) { c.fillStyle = colour; c.fillRect(0, 0, S, S); };
    var text = function (c, words, x, y, px, colour, face) {
      c.font = 'bold ' + px + 'px ' + (face || 'Verdana, sans-serif');
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillStyle = colour; c.fillText(words, x, y);
    };
    var dot = function (c, x, y, r, colour, ry) { c.fillStyle = colour; c.beginPath(); c.ellipse(x, y, r, ry || r, 0, 0, TAU); c.fill(); };
    var line = function (c, pts, w, colour) {
      c.strokeStyle = colour; c.lineWidth = w; c.beginPath();
      pts.forEach(function (p, i) { c[i ? 'lineTo' : 'moveTo'](p[0], p[1]); }); c.stroke();
    };
    var shape = function (c, pts, colour) {
      c.fillStyle = colour; c.beginPath();
      pts.forEach(function (p, i) { c[i ? 'lineTo' : 'moveTo'](p[0], p[1]); }); c.closePath(); c.fill();
    };
    // a gull, side on, about ``s`` pixels long, looking right
    var gull = function (c, x, y, s, hat) {
      c.save(); c.translate(x, y); c.scale(s / 60, s / 60);
      shape(c, [[-34, -6], [-10, -14], [14, -12], [20, 0], [10, 12], [-14, 10]], '#f8f8f4');
      shape(c, [[-38, -8], [-6, -12], [4, 2], [-20, 6]], '#a8b4c0');
      shape(c, [[-44, -8], [-28, -10], [-24, 0]], '#2a2e36');
      dot(c, 20, -16, 10, '#fbfbf8'); shape(c, [[28, -18], [44, -13], [28, -10]], '#f8b820'); dot(c, 23, -18, 2.2, '#1a1a1a');
      line(c, [[-2, 12], [-2, 24], [5, 24]], 3, '#f09a30'); line(c, [[6, 11], [6, 24], [13, 24]], 3, '#f09a30');
      if (hat) { shape(c, [[4, -24], [36, -24], [20, -38]], '#1c2c5c'); line(c, [[5, -24], [35, -24]], 3, '#e8c048'); }
      c.restore();
    };
    [['red', RED], ['blue', '#2f7ae0'], ['yellow', '#ffc420'], ['pink', '#ff86b0']].forEach(function (d) {
      paint(d[0], function (c) {
        fill(c, '#fffdf4');
        c.fillStyle = d[1];
        for (var x = 0; x < S; x += 32) c.fillRect(x, 0, 16, S);
      });
    });
    paint('news', function (c, r) {
      fill(c, '#f6f2e4');
      text(c, 'THE BAY GULL', 64, 13, 15, '#2a2a2a', 'Georgia, serif');
      c.fillStyle = '#2a2a2a'; c.fillRect(4, 23, 120, 2);
      text(c, 'CHIPS: IT WAS US', 64, 36, 11, '#2a2a2a', 'Georgia, serif');
      c.fillStyle = 'rgba(30,30,30,0.45)';
      for (var k = 0; k < 3; k++) for (var y = 48; y < 124; y += 5) c.fillRect(6 + k * 40, y, 30 + r() * 6, 2);
      c.fillStyle = '#c8c4b4'; c.fillRect(46, 48, 36, 30); gull(c, 62, 64, 26);
    });
    paint('jar', function (c) {
      fill(c, '#fffdf2'); c.strokeStyle = RED; c.lineWidth = 6; c.strokeRect(5, 5, 118, 118);
      text(c, 'SAND', 64, 38, 34, RED); text(c, '1,048,576', 64, 72, 20, NAVY); text(c, 'grains (checked)', 64, 98, 12, NAVY);
    });
    paint('cards', function (c) {
      fill(c, '#e8e0cc');
      var skies = ['#6ac8f4', '#ffb870', '#9ae0d8', '#f89ab8', '#7ab0f0', '#ffd878'];
      for (var y = 0; y < 5; y++) for (var x = 0; x < 3; x++) {
        var px = 5 + x * 41, py = 4 + y * 25, k = x + y * 3;
        c.fillStyle = '#ffffff'; c.fillRect(px, py, 37, 22);
        c.fillStyle = skies[k % 6]; c.fillRect(px + 2, py + 2, 33, 11);
        c.fillStyle = k % 3 ? '#2a8ac8' : '#5ab848'; c.fillRect(px + 2, py + 13, 33, 7);
        if (k % 4 === 0) dot(c, px + 26, py + 7, 4, '#ffe24a');
        else if (k % 4 === 1) { c.fillStyle = RED; c.fillRect(px + 10, py + 4, 4, 12); c.fillStyle = '#fff'; c.fillRect(px + 10, py + 8, 4, 3); }
        else if (k % 4 === 2) shape(c, [[px + 8, py + 14], [px + 18, py + 4], [px + 18, py + 14]], '#ffffff');
        else gull(c, px + 18, py + 9, 17);
      }
    });
    paint('slot', function (c) {
      fill(c, '#fdf0d0');
      c.fillStyle = '#8a1a14'; c.fillRect(6, 6, 116, 26); text(c, 'ALL THE GULLS', 64, 19, 13, YELLOW);
      c.fillStyle = '#2a1a1a'; c.fillRect(10, 40, 108, 44);
      for (var k = 0; k < 3; k++) {
        c.fillStyle = '#fffdf4'; c.fillRect(15 + k * 34, 44, 30, 36);
        if (k < 2) gull(c, 29 + k * 34, 64, 26); else { dot(c, 98, 62, 11, '#ffb020'); text(c, '7', 98, 63, 18, RED); }
      }
      line(c, [[10, 62], [118, 62]], 1.5, 'rgba(226,59,52,0.7)');
      text(c, '1d', 26, 102, 20, '#8a1a14'); dot(c, 64, 102, 11, '#c8a040'); dot(c, 64, 102, 7, '#8a6a20');
      text(c, 'NO GULLS', 98, 102, 9, '#8a1a14');
    });
    paint('front1', function (c) {
      fill(c, '#fff4dc');
      c.fillStyle = '#4a7ac0'; c.fillRect(52, 74, 24, 54); dot(c, 71, 102, 2, GOLD);
      [[14, 16], [86, 16], [14, 74], [86, 74]].forEach(function (p) {
        c.fillStyle = '#ffffff'; c.fillRect(p[0] - 3, p[1] - 3, 34, 38); c.fillStyle = '#8ac8e8'; c.fillRect(p[0], p[1], 28, 32);
        c.fillStyle = '#ffffff'; c.fillRect(p[0] + 13, p[1], 2, 32); c.fillRect(p[0], p[1] + 15, 28, 2);
        c.fillStyle = '#d85a7a'; c.fillRect(p[0] - 2, p[1] + 34, 32, 5);
      });
      c.fillStyle = 'rgba(0,0,0,0.10)'; c.fillRect(0, 60, S, 3);
    });
    paint('front2', function (c) {
      fill(c, '#bfe6f4');
      c.fillStyle = '#ffffff'; c.fillRect(8, 58, 112, 52); c.fillStyle = '#ffe9b0'; c.fillRect(12, 62, 66, 44);
      c.fillStyle = RED; c.fillRect(86, 62, 28, 66); dot(c, 108, 98, 2, GOLD);
      for (var k = 0; k < 6; k++) { c.fillStyle = k % 2 ? '#fff' : RED; c.fillRect(6 + k * 19.5, 46, 19.5, 12); }
      text(c, 'TEAS', 64, 34, 22, NAVY);
      [16, 40, 64].forEach(function (x, i) { dot(c, x + 6, 96, 8, ['#f0b060', '#d87a5a', '#f8d8a0'][i]); });
      c.fillStyle = '#8ac8e8'; c.fillRect(20, 4, 24, 18); c.fillRect(84, 4, 24, 18);
    });
    paint('grab', function (c, r) {
      fill(c, '#ffd8ec');
      line(c, [[64, 0], [64, 34]], 3, '#8a8a92'); line(c, [[50, 52], [56, 36], [72, 36], [78, 52]], 4, '#8a8a92');
      var cs = ['#ffffff', '#f8c020', '#5ac8e8', '#ff7a5c', '#a8e06a', '#c8a0f0'];
      for (var k = 0; k < 34; k++) {
        var x = r() * 124, y = 84 + r() * 44, q = 8 + r() * 6;
        dot(c, x, y, q, cs[k % 6]); dot(c, x - 3, y - 2, 1.4, '#1a1a1a'); dot(c, x + 3, y - 2, 1.4, '#1a1a1a');
      }
      gull(c, 62, 96, 44);
    });
    paint('fortune', function (c) {
      fill(c, '#2a1050');
      for (var k = 0; k < 18; k++) dot(c, (k * 47) % 128, (k * 31) % 60, 1.4, '#ffe890');
      shape(c, [[64, 26], [112, 66], [64, 98], [16, 66]], '#b8a8c8'); shape(c, [[64, 34], [100, 66], [64, 88], [28, 66]], '#d8ccdc');
      dot(c, 52, 58, 5, '#ffffff'); dot(c, 76, 58, 5, '#ffffff'); dot(c, 53, 59, 2.4, '#1a1a1a'); dot(c, 77, 59, 2.4, '#1a1a1a');
      line(c, [[54, 72], [64, 76], [74, 72]], 3, '#8a3a5a');
      shape(c, [[36, 44], [64, 18], [92, 44], [64, 36]], RED); dot(c, 64, 26, 4, GOLD);
      dot(c, 64, 108, 15, '#9ae8ff'); dot(c, 58, 102, 4, '#ffffff'); c.fillStyle = GOLD; c.fillRect(46, 118, 36, 10);
    });
    // the seafront's cast iron: what is not iron is not there
    paint('lace', function (c) {
      c.strokeStyle = '#fdfdf8'; c.lineWidth = 5;
      for (var k = 0; k <= 4; k++) { c.beginPath(); c.moveTo(k * 32, 0); c.lineTo(k * 32, S); c.stroke(); }
      c.lineWidth = 4;
      for (k = 0; k < 4; k++) {
        c.beginPath(); c.arc(16 + k * 32, 30, 12, 0, TAU); c.stroke();
        c.beginPath(); c.moveTo(k * 32 + 4, 58); c.lineTo(k * 32 + 28, 104); c.moveTo(k * 32 + 28, 58); c.lineTo(k * 32 + 4, 104); c.stroke();
        dot(c, 16 + k * 32, 81, 5, '#fdfdf8');
      }
      c.fillStyle = '#fdfdf8'; c.fillRect(0, 118, S, 10); c.fillRect(0, 46, S, 5);
    });
    paint('lattice', function (c) {
      for (var x = 0; x < S; x += 32) {
        c.fillStyle = 'rgba(40,30,50,0.42)'; c.fillRect(x + 4, 10, 24, 108);
        c.fillStyle = '#fffaf0'; c.fillRect(x + 13, 10, 6, 108); dot(c, x + 16, 64, 7, '#fffaf0'); dot(c, x + 16, 34, 5, '#fffaf0'); dot(c, x + 16, 94, 5, '#fffaf0');
      }
    });
    paint('chalk', function (c, r) {
      for (var y = 22; y < S; y += 30 + r() * 10) {
        for (var x = -4; x < S;) {
          var w = 6 + r() * 16;
          if (r() < 0.72) dot(c, x + w / 2, y + (r() - 0.5) * 5, w / 2, r() < 0.5 ? 'rgba(96,92,88,0.75)' : 'rgba(130,124,112,0.7)', 2 + r() * 2);
          x += w + 2;
        }
      }
      for (var k = 0; k < 7; k++) {
        var px = r() * S, py = r() * S;
        line(c, [[px, py], [px + r() * 12 - 6, py + 14 + r() * 14], [px + r() * 18 - 9, py + 30 + r() * 20]], 1.6, 'rgba(120,108,88,0.45)');
      }
    });
    // ---- the beach
    paint('ripple', function (c) {
      for (var k = 0; k < 9; k++) {
        c.strokeStyle = k % 2 ? 'rgba(180,122,40,0.30)' : 'rgba(255,250,220,0.55)'; c.lineWidth = 3; c.beginPath();
        for (var x = 0; x <= S; x += 4) c[x ? 'lineTo' : 'moveTo'](x, 8 + k * 14 + Math.sin(x / S * TAU * 2 + k * 1.3) * 4);
        c.stroke();
      }
    });
    paint('prints', function (c, r) {
      // one pair of feet, one gull, and where they met
      for (var k = 0; k < 6; k++) {
        c.save(); c.translate(24 + k * 12 + (k % 2) * 10, 116 - k * 19); c.rotate(0.45);
        dot(c, 0, 0, 4.6, 'rgba(150,100,40,0.5)', 8); dot(c, 0, 9, 3.6, 'rgba(150,100,40,0.5)');
        for (var t = 0; t < 4; t++) dot(c, -4 + t * 2.8, -10 - (t === 1 ? 1 : 0), 1.5, 'rgba(150,100,40,0.5)');
        c.restore();
      }
      for (k = 0; k < 7; k++) {
        var x = 112 - k * 13, y = 18 + k * 9 + (k % 2) * 7;
        line(c, [[x - 5, y - 4], [x, y + 3], [x + 5, y - 4]], 2, 'rgba(140,90,40,0.55)'); line(c, [[x, y + 5], [x, y - 6]], 2, 'rgba(140,90,40,0.55)');
      }
    });
    paint('shells', function (c, r) {
      var cs = ['#fff4e8', '#ffb8a8', '#f8d8ff', '#ff9a70', '#ffffff'];
      for (var k = 0; k < 16; k++) {
        var x = 8 + r() * 112, y = 8 + r() * 112, q = 3 + r() * 3;
        c.fillStyle = 'rgba(130,86,30,0.35)'; c.beginPath(); c.arc(x + 1, y + 2, q, 0, TAU); c.fill();
        c.fillStyle = cs[k % 5]; c.beginPath(); c.arc(x, y, q, Math.PI, TAU); c.lineTo(x, y + q); c.closePath(); c.fill();
      }
      for (k = 0; k < 2; k++) {
        var sx = 30 + k * 66, sy = 88 - k * 52;
        c.fillStyle = k ? '#ff7a4a' : '#ff9ab8'; c.beginPath();
        for (var i = 0; i < 10; i++) { var a = i * Math.PI / 5 + k, R = i % 2 ? 4 : 11; c[i ? 'lineTo' : 'moveTo'](sx + Math.cos(a) * R, sy + Math.sin(a) * R); }
        c.closePath(); c.fill();
      }
    });
    paint('wrack', function (c, r) {
      for (var k = 0; k < 60; k++) {
        var x = r() * S, y = 60 + Math.sin(x / S * TAU) * 12 + (r() - 0.5) * 22;
        line(c, [[x, y], [x + 6 - r() * 12, y + 4 - r() * 8], [x + 12 - r() * 24, y + 6 - r() * 12]], 2.4, ['#5a6a2a', '#7a7a34', '#4a4a24', '#8a6a34'][k % 4]);
      }
      dot(c, 96, 56, 4, '#ffffff'); dot(c, 30, 70, 5, '#ff9a5a'); c.fillStyle = '#c8a070'; c.fillRect(54, 52, 18, 4);
    });
    paint('pool', function (c, r) {
      fill(c, '#eedaa0');
      for (var k = 0; k < 9; k++) dot(c, r() * S, r() * S, 8 + r() * 10, 'rgba(120,130,110,0.55)', 6 + r() * 7);
      for (k = 0; k < 6; k++) { var x = 12 + r() * 104, y = 12 + r() * 104; for (var i = 0; i < 8; i++) line(c, [[x, y], [x + Math.cos(i * 0.785) * 9, y + Math.sin(i * 0.785) * 9]], 2.6, k % 2 ? '#e85a7a' : '#ff9a3a'); dot(c, x, y, 3, '#fff0c8'); }
      for (k = 0; k < 4; k++) line(c, [[r() * S, r() * S], [r() * S, r() * S]], 3, 'rgba(70,130,60,0.8)');
      c.fillStyle = '#e04a2a'; c.beginPath(); for (i = 0; i < 10; i++) { var a = i * Math.PI / 5, R = i % 2 ? 5 : 14; c[i ? 'lineTo' : 'moveTo'](84 + Math.cos(a) * R, 40 + Math.sin(a) * R); } c.closePath(); c.fill();
      dot(c, 38, 92, 9, '#f06a40', 6); dot(c, 27, 88, 4, '#f06a40'); dot(c, 49, 88, 4, '#f06a40');
    });
    // ---- floors
    paint('waves', function (c) {
      for (var k = -1; k < 4; k++) {
        c.fillStyle = k % 2 ? 'rgba(38,176,170,0.95)' : 'rgba(255,196,64,0.92)';
        c.beginPath();
        for (var x = 0; x <= S; x += 4) c[x ? 'lineTo' : 'moveTo'](x, 14 + k * 32 + Math.sin(x / S * TAU) * 13);
        for (x = S; x >= 0; x -= 4) c.lineTo(x, 28 + k * 32 + Math.sin(x / S * TAU) * 13);
        c.closePath(); c.fill();
      }
    });
    paint('cobble', function (c, r) {
      for (var y = 0; y < 6; y++) for (var x = -1; x < 6; x++) {
        var px = x * 24 + (y % 2) * 12 + r() * 3, py = y * 21.5 + r() * 2;
        c.fillStyle = ['rgba(255,240,210,0.30)', 'rgba(60,44,30,0.20)', 'rgba(255,250,235,0.14)'][Math.floor(r() * 3)];
        c.beginPath(); c.ellipse(px + 11, py + 10, 10.5, 9, 0, 0, TAU); c.fill();
        c.strokeStyle = 'rgba(50,36,24,0.42)'; c.lineWidth = 2; c.stroke();
      }
    });
    paint('carpet', function (c) {
      for (var y = 0; y < 2; y++) for (var x = 0; x < 2; x++) {
        var px = x * 64 + 32, py = y * 64 + 32, k = (x + y) % 2;
        c.strokeStyle = k ? '#ffd23c' : '#48d8d0'; c.lineWidth = 6; c.beginPath(); c.arc(px, py, 20, 0, 4.6); c.stroke();
        c.beginPath(); c.arc(px + 4, py + 2, 9, 1, 5.6); c.stroke();
        dot(c, px, py, 5, '#ffffff'); dot(c, px + 28, py + 28, 6, k ? '#ff86b0' : '#ff9a3a'); dot(c, px - 26, py - 26, 4, '#ffffff');
      }
    });
    paint('parquet', function (c) {
      for (var y = 0; y < 8; y++) for (var x = 0; x < 8; x++) {
        c.fillStyle = (x + y) % 2 ? 'rgba(110,60,20,0.30)' : 'rgba(255,240,200,0.28)';
        if ((x + y) % 2) { c.fillRect(x * 16, y * 16, 16, 16); c.fillStyle = 'rgba(70,36,10,0.5)'; for (var k = 0; k < 4; k++) c.fillRect(x * 16, y * 16 + k * 4, 16, 1); }
        else { c.fillRect(x * 16, y * 16, 16, 16); c.fillStyle = 'rgba(70,36,10,0.4)'; for (k = 0; k < 4; k++) c.fillRect(x * 16 + k * 4, y * 16, 1, 16); }
      }
    });
    paint('tile', function (c) {
      fill(c, '#fbf4e2');
      for (var y = 0; y < 2; y++) for (var x = 0; x < 2; x++) {
        var px = x * 64 + 32, py = y * 64 + 32;
        shape(c, [[px, py - 30], [px + 30, py], [px, py + 30], [px - 30, py]], '#4ab8a8'); shape(c, [[px, py - 19], [px + 19, py], [px, py + 19], [px - 19, py]], '#fbf4e2');
        shape(c, [[px, py - 10], [px + 10, py], [px, py + 10], [px - 10, py]], '#f07a8a');
        dot(c, x * 64, y * 64, 8, '#f0b83c');
      }
      dot(c, S, 0, 8, '#f0b83c'); dot(c, 0, S, 8, '#f0b83c'); dot(c, S, S, 8, '#f0b83c'); dot(c, S, 64, 8, '#f0b83c'); dot(c, 64, S, 8, '#f0b83c');
      c.strokeStyle = 'rgba(80,70,50,0.35)'; c.lineWidth = 2; c.strokeRect(0, 0, 64, 64); c.strokeRect(64, 64, 64, 64); c.strokeRect(64, 0, 64, 64); c.strokeRect(0, 64, 64, 64);
    });
    paint('rose', function (c) {
      c.strokeStyle = 'rgba(200,160,90,0.8)'; c.lineWidth = 4; c.strokeRect(7, 7, 114, 114); c.lineWidth = 2; c.strokeRect(14, 14, 100, 100);
      for (var k = 0; k < 12; k++) { var a = k * TAU / 12; dot(c, 64 + Math.cos(a) * 25, 64 + Math.sin(a) * 25, 9, 'rgba(226,188,120,0.7)'); }
      dot(c, 64, 64, 17, 'rgba(250,236,200,1)'); dot(c, 64, 64, 8, 'rgba(214,170,90,0.9)');
      [[24, 24], [104, 24], [24, 104], [104, 104]].forEach(function (p) { dot(c, p[0], p[1], 7, 'rgba(226,188,120,0.8)'); });
    });
    // ---- things on walls
    paint('crate', function (c) {
      c.fillStyle = 'rgba(40,24,10,0.35)'; for (var k = 0; k < 5; k++) c.fillRect(0, k * 26 + 24, S, 3);
      c.strokeStyle = 'rgba(40,24,10,0.55)'; c.lineWidth = 9; c.strokeRect(5, 5, 118, 118);
      text(c, 'NOT', 64, 38, 20, '#2a1a0c'); text(c, 'RUM', 64, 66, 32, '#2a1a0c'); text(c, 'honest', 64, 94, 16, '#2a1a0c', 'Georgia, serif');
    });
    paint('poster1', function (c) {
      fill(c, '#ffd860'); c.fillStyle = '#2aa8d8'; c.fillRect(0, 70, S, 58); dot(c, 98, 28, 18, '#ff7a3a');
      c.fillStyle = '#fff'; for (var k = 0; k < 5; k++) c.fillRect(10 + k * 24, 62, 4, 30); c.fillRect(4, 56, 112, 7);
      shape(c, [[30, 56], [50, 36], [70, 56]], RED); text(c, 'END OF THE PIER', 64, 14, 13, RED); text(c, 'SHOW', 40, 30, 17, NAVY);
      text(c, 'TWICE NIGHTLY', 64, 108, 13, '#ffffff'); text(c, '(ONCE IF WET)', 64, 121, 9, '#ffffff');
    });
    paint('poster2', function (c) {
      fill(c, '#7ad0e8'); text(c, 'DO NOT', 64, 20, 21, RED); text(c, 'FEED THE GULLS', 64, 38, 13, NAVY);
      gull(c, 58, 76, 84, true); text(c, 'THEY ARE COMING', 64, 108, 11, NAVY); text(c, 'BACK FOR YOU', 64, 121, 11, RED);
    });
    paint('cutout1', function (c) {       // a strong swimmer, in stripes
      fill(c, '#9adcf0'); c.fillStyle = '#f4d890'; c.fillRect(0, 100, S, 28);
      dot(c, 64, 20, 19, '#1a2a3a'); c.fillStyle = '#ffd0a8'; c.fillRect(18, 44, 92, 20); c.fillRect(46, 88, 14, 34); c.fillRect(70, 88, 14, 34);
      for (var k = 0; k < 6; k++) { c.fillStyle = k % 2 ? '#ffffff' : RED; c.fillRect(40, 42 + k * 9, 48, 9); }
      dot(c, 14, 54, 13, '#3a3a40'); dot(c, 114, 54, 13, '#3a3a40');
    });
    paint('cutout2', function (c) {       // a mermaid, on a rock
      fill(c, '#9adcf0'); c.fillStyle = '#3a9ac8'; c.fillRect(0, 84, S, 44); dot(c, 60, 104, 40, '#8a8478', 16);
      dot(c, 64, 26, 26, '#e8602a'); dot(c, 64, 22, 17, '#1a2a3a'); c.fillStyle = '#ffd0a8'; c.fillRect(48, 42, 32, 30);
      dot(c, 56, 52, 7, '#c85ad0'); dot(c, 72, 52, 7, '#c85ad0');
      shape(c, [[46, 70], [82, 70], [96, 96], [116, 92], [104, 104], [118, 116], [94, 108], [60, 98]], '#2ab88a');
    });
    var bay = function (c, sky, sea, sand) {
      var g = c.createLinearGradient(0, 0, 0, 76); g.addColorStop(0, sky[0]); g.addColorStop(1, sky[1]);
      c.fillStyle = g; c.fillRect(0, 0, S, 76); c.fillStyle = sea; c.fillRect(0, 70, S, 34); c.fillStyle = sand; c.fillRect(0, 100, S, 28);
    };
    paint('mural1', function (c) {
      bay(c, ['#e8b878', '#fbe8c0'], '#6ab0b0', '#e8d0a0');
      shape(c, [[0, 74], [0, 40], [22, 44], [34, 74]], '#fbf4e4');
      [[54, 72, 1], [88, 78, 1.5]].forEach(function (p) {
        shape(c, [[p[0] - 14 * p[2], p[1]], [p[0] + 14 * p[2], p[1]], [p[0] + 9 * p[2], p[1] + 7 * p[2]], [p[0] - 10 * p[2], p[1] + 7 * p[2]]], '#8a4a2a');
        shape(c, [[p[0], p[1] - 2], [p[0], p[1] - 34 * p[2]], [p[0] + 15 * p[2], p[1] - 4]], '#fffaf0'); shape(c, [[p[0] - 2, p[1] - 2], [p[0] - 2, p[1] - 27 * p[2]], [p[0] - 12 * p[2], p[1] - 4]], '#f4e0c8');
      });
    });
    paint('mural2', function (c) {
      bay(c, ['#8ac0d0', '#f8e8c8'], '#5aa8b8', '#ecd4a0');
      [[24, 96, RED], [60, 104, '#3a8ac0'], [100, 98, '#e8a83a']].forEach(function (p) {
        c.fillStyle = '#8a6a44'; c.fillRect(p[0] - 1, p[1] - 14, 2, 32); c.fillStyle = p[2]; c.beginPath(); c.arc(p[0], p[1] - 10, 15, Math.PI, TAU); c.fill();
      });
      dot(c, 40, 114, 4, '#f0c8a0'); c.fillStyle = '#c84a5a'; c.fillRect(44, 111, 15, 6); dot(c, 82, 116, 4, '#f0c8a0'); c.fillStyle = '#3a6ab0'; c.fillRect(86, 113, 15, 6);
      gull(c, 92, 34, 24); gull(c, 34, 24, 16);
    });
    paint('mural3', function (c) {
      bay(c, ['#ff9a70', '#ffe0a0'], '#4a90b8', '#f0cc88'); dot(c, 64, 62, 17, '#fff0a8');
      c.fillStyle = '#5a3a4a'; c.fillRect(0, 66, 96, 5); for (var k = 0; k < 7; k++) c.fillRect(6 + k * 14, 70, 3, 26);
      shape(c, [[66, 66], [78, 50], [90, 66]], '#5a3a4a'); c.fillRect(20, 54, 22, 12);
      line(c, [[112, 124], [108, 90], [112, 56]], 5, '#6a4a34');
      for (k = 0; k < 6; k++) { var a = -2.8 + k * 0.5; line(c, [[112, 56], [112 + Math.cos(a) * 14, 50 + Math.sin(a) * 12], [112 + Math.cos(a) * 24, 60 + Math.sin(a) * 12]], 4, '#3a7a4a'); }
    });
    paint('upside', function (c) {
      c.save(); c.translate(S, S); c.rotate(Math.PI); bay(c, ['#6ac0f0', '#d8f4ff'], '#2a9ad0', '#f8dc98'); dot(c, 98, 24, 11, '#ffe24a');
      c.fillStyle = RED; c.fillRect(28, 40, 9, 40); c.fillStyle = '#fff'; c.fillRect(28, 50, 9, 9); c.fillRect(28, 68, 9, 9); gull(c, 74, 40, 24); c.restore();
      c.strokeStyle = GOLD; c.lineWidth = 12; c.strokeRect(5, 5, 118, 118);
    });
    paint('portrait', function (c) {
      fill(c, '#5a4030'); dot(c, 64, 70, 56, '#7a5a40'); gull(c, 58, 82, 104, true);
      c.strokeStyle = GOLD; c.lineWidth = 12; c.strokeRect(5, 5, 118, 118); c.fillStyle = GOLD; c.fillRect(32, 108, 64, 14); text(c, 'THE ADMIRAL', 64, 115, 8, '#3a2414');
    });
    paint('keys', function (c) {
      fill(c, '#6a4426');
      for (var y = 0; y < 4; y++) for (var x = 0; x < 7; x++) {
        c.fillStyle = '#3a2414'; c.fillRect(5 + x * 17.4, 6 + y * 30, 14, 25);
        if (y * 7 + x === 12) continue;
        dot(c, 12 + x * 17.4, 13 + y * 30, 3, GOLD); c.fillStyle = GOLD; c.fillRect(11 + x * 17.4, 15 + y * 30, 2.4, 11); c.fillRect(13 + x * 17.4, 22 + y * 30, 4, 2);
      }
    });
    paint('rack', function (c) {
      c.fillStyle = '#2a1810'; c.fillRect(4, 4, 120, 120);
      for (var y = 0; y < 5; y++) for (var x = 0; x < 6; x++) if ((x * 3 + y * 5) % 7) { dot(c, 14 + x * 20, 15 + y * 24, 7, ['#2a5a3a', '#4a2a2a', '#3a4a2a'][(x + y) % 3]); dot(c, 14 + x * 20, 15 + y * 24, 3.4, ['#c8302a', '#e8c040', '#c8c8c8'][(x * 2 + y) % 3]); }
      c.strokeStyle = '#8a6240'; c.lineWidth = 3; for (var k = 0; k <= 6; k++) { c.beginPath(); c.moveTo(4 + k * 20, 4); c.lineTo(4 + k * 20, 124); c.stroke(); } for (k = 0; k <= 5; k++) { c.beginPath(); c.moveTo(4, 4 + k * 24); c.lineTo(124, 4 + k * 24); c.stroke(); }
    });
    paint('sash', function (c) {
      fill(c, '#7ab8dc'); shape(c, [[0, 0], [70, 0], [0, 90]], 'rgba(255,255,255,0.35)');
      c.fillStyle = '#ffffff'; c.fillRect(60, 0, 8, S); c.fillRect(0, 60, S, 8); c.fillRect(0, 0, S, 5); c.fillRect(0, 123, S, 5); c.fillRect(0, 0, 5, S); c.fillRect(123, 0, 5, S);
      shape(c, [[5, 5], [34, 5], [5, 74]], 'rgba(255,214,190,0.9)'); shape(c, [[123, 5], [94, 5], [123, 74]], 'rgba(255,214,190,0.9)');
    });
    paint('pingpong', function (c) {
      c.strokeStyle = '#ffffff'; c.lineWidth = 5; c.strokeRect(4, 4, 120, 120); c.lineWidth = 3; line(c, [[4, 64], [124, 64]], 3, '#ffffff');
    });
    // ---- the ones laid over a colour: brick, check, felt, sand, leaves
    paint('brick', function (c, r) {
      for (var y = 0; y < 8; y++) for (var x = -1; x < 5; x++) {
        c.fillStyle = ['rgba(120,40,20,0.22)', 'rgba(255,200,160,0.20)', 'rgba(80,20,10,0.12)', 'rgba(255,230,200,0.08)'][Math.floor(r() * 4)];
        c.fillRect(x * 32 + (y % 2) * 16, y * 16, 31, 15);
      }
      c.fillStyle = 'rgba(255,240,216,0.62)';
      for (y = 0; y < 8; y++) { c.fillRect(0, y * 16 + 14, S, 2.4); for (x = 0; x < 5; x++) c.fillRect(x * 32 + (y % 2) * 16 - 1, y * 16, 2.4, 15); }
    });
    paint('check', function (c) {
      for (var y = 0; y < 4; y++) for (var x = 0; x < 4; x++) {
        c.fillStyle = (x + y) % 2 ? 'rgba(255,250,236,0.94)' : 'rgba(255,255,255,0.05)'; c.fillRect(x * 32, y * 32, 32, 32);
        c.fillStyle = 'rgba(255,255,255,0.22)'; shape(c, [[x * 32 + 3, y * 32 + 3], [x * 32 + 14, y * 32 + 3], [x * 32 + 3, y * 32 + 14]], 'rgba(255,255,255,0.25)');
      }
      c.strokeStyle = 'rgba(60,50,60,0.22)'; c.lineWidth = 1.4;
      for (x = 0; x <= 4; x++) { c.beginPath(); c.moveTo(x * 32, 0); c.lineTo(x * 32, S); c.moveTo(0, x * 32); c.lineTo(S, x * 32); c.stroke(); }
    });
    paint('felt', function (c, r) {
      for (var x = 0; x < 8; x++) { c.fillStyle = x % 2 ? 'rgba(255,255,255,0.13)' : 'rgba(0,40,0,0.07)'; c.fillRect(x * 16, 0, 16, S); }
      for (var k = 0; k < 90; k++) { c.fillStyle = r() < 0.5 ? 'rgba(20,80,30,0.35)' : 'rgba(220,255,200,0.4)'; c.fillRect(r() * S, r() * S, 1.6, 3); }
      c.strokeStyle = 'rgba(255,255,255,0.5)'; c.lineWidth = 2; c.setLineDash([5, 6]); c.beginPath(); c.moveTo(6, 64); c.lineTo(122, 64); c.stroke(); c.setLineDash([]);
    });
    paint('castle', function (c, r) {
      // patted sand: grains, the flat of a spade, a wet patch or two, what was in it
      for (var k = 0; k < 5; k++) dot(c, r() * S, r() * S, 16 + r() * 18, k % 2 ? 'rgba(176,112,36,0.14)' : 'rgba(255,248,214,0.26)', 9 + r() * 10);
      for (k = 0; k < 260; k++) { c.fillStyle = ['rgba(160,100,30,0.42)', 'rgba(255,250,225,0.6)', 'rgba(210,150,70,0.42)'][k % 3]; c.fillRect(r() * S, r() * S, 2, 2); }
      for (k = 0; k < 7; k++) { var x = 8 + r() * 104, y = 10 + r() * 104; c.strokeStyle = k % 2 ? 'rgba(168,106,34,0.30)' : 'rgba(255,248,214,0.55)'; c.lineWidth = 2.4; c.beginPath(); c.arc(x, y, 9 + r() * 6, 0.5, 2.5); c.stroke(); }
      for (k = 0; k < 6; k++) {
        var px = 10 + r() * 108, py = 10 + r() * 108, cs = ['#ffb8a8', '#fff4e8', '#ffffff', '#f8d8ff'];
        c.fillStyle = 'rgba(140,90,30,0.4)'; c.beginPath(); c.arc(px + 1, py + 1.6, 4.6, Math.PI, TAU); c.lineTo(px + 1, py + 6); c.closePath(); c.fill();
        c.fillStyle = cs[k % 4]; c.beginPath(); c.arc(px, py, 4.4, Math.PI, TAU); c.lineTo(px, py + 4.4); c.closePath(); c.fill();
      }
    });
    paint('rosette', function (c) {       // the sweet shop's wallpaper
      for (var y = 0; y < 4; y++) for (var x = 0; x < 4; x++) {
        var px = x * 32 + 16 * (y % 2) + 8, py = y * 32 + 16; dot(c, px, py, 7, (x + y) % 2 ? 'rgba(255,120,160,0.55)' : 'rgba(90,200,190,0.5)'); dot(c, px, py, 3.4, 'rgba(255,255,255,0.9)');
      }
      for (x = 0; x < 4; x++) { c.fillStyle = 'rgba(255,150,180,0.22)'; c.fillRect(x * 32 + 22, 0, 5, S); }
    });
    paint('blooms', function (c, r) {
      for (var k = 0; k < 90; k++) dot(c, r() * S, r() * S, 3 + r() * 4, ['rgba(30,90,30,0.5)', 'rgba(130,210,90,0.5)', 'rgba(60,140,50,0.5)'][k % 3], 2 + r() * 3);
      var cs = ['#ff4a4a', '#ffd23c', '#ff86b0', '#ffffff', '#c88af0', '#ff8a3a'];
      for (k = 0; k < 30; k++) {
        var x = (k % 6) * 21 + 10 + (Math.floor(k / 6) % 2) * 9, y = Math.floor(k / 6) * 25 + 12 + r() * 6, col = cs[(k * 5 + Math.floor(k / 6)) % 6];
        for (var i = 0; i < 5; i++) dot(c, x + Math.cos(i * 1.257) * 4.4, y + Math.sin(i * 1.257) * 4.4, 3.8, col);
        dot(c, x, y, 2.6, col === '#ffd23c' ? '#c86a10' : '#ffe24a');
      }
    });
    var shrub = function (flowers) {
      return function (c, r) {
        for (var k = 0; k < 80; k++) dot(c, r() * S, r() * S, 4 + r() * 5, ['rgba(20,70,24,0.45)', 'rgba(110,190,80,0.42)', 'rgba(50,120,40,0.45)'][k % 3], 3 + r() * 3);
        for (k = 0; k < 46; k++) { var x = r() * S, y = r() * S, q = 2.4 + r() * 2.6; dot(c, x, y, q, flowers[k % flowers.length]); dot(c, x - 1, y - 1, q * 0.4, 'rgba(255,255,255,0.7)'); }
      };
    };
    paint('gorse', shrub(['#ffd21e', '#ffe45a', '#f8b810']));
    paint('thrift', shrub(['#ff8ab8', '#ffb0d0', '#e86aa0']));
    paint('fields', function (c, r) {
      // the downs from far off: hedges, ploughland, one field of something yellow
      var cs = ['rgba(255,240,120,0.55)', 'rgba(40,110,30,0.22)', 'rgba(200,170,90,0.45)', 'rgba(190,240,120,0.35)', 'rgba(60,140,40,0.20)', 'rgba(230,250,170,0.3)'];
      for (var y = 0; y < 3; y++) for (var x = 0; x < 3; x++) {
        c.fillStyle = cs[(x * 2 + y * 3) % 6]; c.fillRect(x * 43, y * 43, 43, 43);
        if ((x + y) % 2) { c.fillStyle = 'rgba(40,90,20,0.16)'; for (var k = 0; k < 6; k++) c.fillRect(x * 43 + k * 7, y * 43, 3, 43); }
      }
      c.strokeStyle = 'rgba(40,96,30,0.8)'; c.lineWidth = 3.4;
      for (k = 0; k <= 3; k++) { c.beginPath(); c.moveTo(0, k * 43); c.lineTo(S, k * 43 + 3); c.moveTo(k * 43, 0); c.lineTo(k * 43 + 3, S); c.stroke(); }
      for (k = 0; k < 14; k++) dot(c, r() * S, Math.round(r() * 3) * 43, 3.6, 'rgba(34,84,28,0.9)');
      for (k = 0; k < 8; k++) dot(c, 52 + r() * 28, 50 + r() * 28, 1.5, '#ffffff');
    });
    paint('groyne', function (c, r) {
      for (var k = 0; k < 5; k++) { c.fillStyle = 'rgba(30,18,8,0.45)'; c.fillRect(0, k * 26, S, 3); c.fillStyle = 'rgba(255,230,190,0.16)'; c.fillRect(0, k * 26 + 3, S, 2); }
      for (k = 0; k < 40; k++) { var x = r() * S; line(c, [[x, 90 + r() * 10], [x + 4 - r() * 8, 112 + r() * 14]], 3.4, ['rgba(70,120,50,0.8)', 'rgba(110,150,60,0.7)', 'rgba(50,90,40,0.8)'][k % 3]); }
      for (k = 0; k < 26; k++) dot(c, r() * S, 70 + r() * 50, 1.8 + r() * 1.6, 'rgba(240,236,220,0.85)');
      for (k = 0; k < 4; k++) dot(c, 14 + k * 33, 13, 3, 'rgba(40,40,44,0.8)');
    });
    paint('rock', function (c) {          // a stick of rock: pink stripes, wound round
      fill(c, '#fff6f4');
      for (var k = -5; k < 9; k++) shape(c, [[k * 26, 0], [k * 26 + 12, 0], [k * 26 + 76, S], [k * 26 + 64, S]], k % 2 ? '#ff6a94' : '#e23b54');
    });
    paint('stucco', function (c, r) {     // a rendered wall, a little sea-worn
      for (var k = 0; k < 70; k++) dot(c, r() * S, r() * S, 1 + r() * 3, r() < 0.5 ? 'rgba(255,255,255,0.35)' : 'rgba(90,50,50,0.12)', 1 + r());
      for (k = 0; k < 5; k++) { var x = r() * S; c.fillStyle = 'rgba(70,40,40,0.08)'; c.fillRect(x, 0, 2 + r() * 4, 40 + r() * 80); }
      c.fillStyle = 'rgba(255,255,255,0.28)'; c.fillRect(0, 0, S, 3); c.fillStyle = 'rgba(60,30,30,0.14)'; c.fillRect(0, 124, S, 4);
      line(c, [[84, 30], [90, 42], [86, 54], [94, 66]], 1.6, 'rgba(80,40,40,0.35)'); line(c, [[90, 42], [98, 46]], 1.2, 'rgba(80,40,40,0.3)');
    });
    paint('boards', function (c, r) {     // weatherboarding, across
      for (var k = 0; k < 8; k++) {
        c.fillStyle = 'rgba(30,20,30,0.30)'; c.fillRect(0, k * 16 + 13, S, 3); c.fillStyle = 'rgba(255,255,255,0.24)'; c.fillRect(0, k * 16, S, 3);
        dot(c, 10 + (k % 2) * 60, k * 16 + 8, 1.5, 'rgba(30,20,30,0.4)'); dot(c, 118 - (k % 2) * 40, k * 16 + 8, 1.5, 'rgba(30,20,30,0.4)');
      }
    });
    // ---- things to read
    paint('chart', function (c) {
      fill(c, '#f2dfae'); c.fillStyle = '#9ac8c8'; c.fillRect(0, 78, S, 50);
      shape(c, [[0, 60], [16, 60], [22, 84], [6, 96], [0, 96]], '#cfe0a0'); shape(c, [[0, 0], [S, 0], [S, 34], [0, 34]], '#d8e4a4');
      c.fillStyle = '#b08a50'; c.fillRect(66, 52, 10, 46); c.fillRect(54, 94, 36, 14); c.fillStyle = '#e89a9a'; c.fillRect(24, 40, 28, 9);
      line(c, [[10, 78], [18, 66], [34, 58], [38, 46]], 2.6, RED); c.setLineDash([4, 4]); line(c, [[84, 60], [112, 58], [118, 48]], 2.6, RED); c.setLineDash([]);
      text(c, 'X', 118, 42, 17, RED); text(c, 'X', 8, 88, 13, RED); text(c, 'BARRELS', 32, 72, 8, '#5a3a1a', 'Georgia, serif'); text(c, 'NOT HERE', 96, 70, 8, '#5a3a1a', 'Georgia, serif');
      gull(c, 108, 104, 22); text(c, 'HERE BE GULLS', 42, 116, 9, '#5a3a1a', 'Georgia, serif');
      c.strokeStyle = 'rgba(110,70,30,0.6)'; c.lineWidth = 5; c.strokeRect(3, 3, 122, 122);
    });
    paint('plan', function (c) {
      fill(c, '#2a5a9a'); c.strokeStyle = 'rgba(255,255,255,0.25)'; c.lineWidth = 1;
      for (var k = 0; k < 13; k++) { c.beginPath(); c.moveTo(k * 10, 0); c.lineTo(k * 10, S); c.moveTo(0, k * 10); c.lineTo(S, k * 10); c.stroke(); }
      c.strokeStyle = '#ffffff'; c.lineWidth = 2.4; c.strokeRect(34, 56, 60, 38); c.strokeRect(26, 44, 16, 50); c.strokeRect(86, 44, 16, 50); c.strokeRect(56, 74, 16, 20);
      line(c, [[34, 44], [34, 28], [44, 32], [34, 36]], 2, '#ffffff'); line(c, [[14, 100], [114, 100]], 2, '#ffffff');
      text(c, 'SANDCASTLE, MK 9', 64, 14, 11, '#ffffff'); text(c, 'sand: all of it', 64, 112, 11, '#ffe88a');
    });
    paint('menu', function (c) {
      fill(c, '#22222c'); text(c, "BATTERBY'S", 64, 15, 15, YELLOW);
      [['CHIPS', '5d'], ['MORE CHIPS', '4d'], ['FISH (SOME)', '9d'], ['BATTER, LOOSE', '1d'], ['A PEA', '-'], ['GULL', 'NO']].forEach(function (row, i) {
        c.font = 'bold 10px Verdana, sans-serif'; c.textBaseline = 'middle'; c.fillStyle = i === 5 ? '#ff7a6a' : '#fdfdf8'; c.textAlign = 'left'; c.fillText(row[0], 8, 36 + i * 15); c.textAlign = 'right'; c.fillText(row[1], 120, 36 + i * 15);
      });
    });
    paint('screen', function (c) {        // the cinema in hut six: what the gull saw
      fill(c, '#fdfaf0'); c.fillStyle = '#1c1c24'; c.fillRect(6, 10, 116, 108); c.fillStyle = '#c8ccd4'; c.fillRect(12, 16, 104, 96);
      c.fillStyle = '#8a919c'; c.fillRect(12, 78, 104, 34); shape(c, [[70, 78], [82, 40], [94, 78]], '#5a606a'); gull(c, 44, 60, 40);
      text(c, 'THE CHIP', 64, 98, 15, '#fdfaf0', 'Georgia, serif'); c.fillStyle = '#1c1c24'; for (var k = 0; k < 9; k++) { c.fillRect(6 + k * 14, 2, 8, 5); c.fillRect(6 + k * 14, 121, 8, 5); }
    });
    paint('strength', function (c) {      // it goes right up a tall thin tower
      fill(c, '#fffdf4');
      var cs = ['#5ac8e8', '#8ae06a', '#ffe24a', '#ffb03a', '#ff6a4a', RED];
      for (var k = 0; k < 6; k++) { c.fillStyle = cs[k]; c.fillRect(0, S - (k + 1) * 21.3, S, 21.3); c.fillStyle = 'rgba(255,255,255,0.6)'; c.fillRect(0, S - (k + 1) * 21.3, S, 2); }
      ['?', 'NO', 'HM', 'OH', 'MY', '!!'].forEach(function (w, i) { c.save(); c.translate(64, S - 10.6 - i * 21.3); c.scale(4.6, 1); text(c, w, 0, 0, 13, i > 4 ? '#ffffff' : '#3a2a3a'); c.restore(); });
    });
    paint('ghoul', function (c) {         // a haddock with something on its mind
      fill(c, '#12303a');
      for (var k = 0; k < 10; k++) dot(c, 10 + k * 13, 116 - (k % 3) * 8, 5, 'rgba(90,232,255,0.25)');
      shape(c, [[8, 62], [30, 34], [78, 30], [104, 54], [122, 36], [120, 86], [104, 70], [78, 94], [30, 92]], '#6affc0');
      for (k = 0; k < 4; k++) line(c, [[58 + k * 11, 40], [54 + k * 11, 62], [58 + k * 11, 84]], 3, '#1c6a5a');
      dot(c, 34, 54, 11, '#fffbe0'); dot(c, 36, 55, 5, '#c8201a'); line(c, [[10, 72], [24, 68], [34, 76], [44, 70]], 4, '#12303a');
      for (k = 0; k < 3; k++) shape(c, [[14 + k * 9, 69], [18 + k * 9, 77], [22 + k * 9, 70]], '#fffbe0');
    });
    paint('spook1', function (c) {        // the bones of somebody's supper, going past
      for (var k = 0; k < 5; k++) line(c, [[8 + k * 26, 128], [14 + k * 26 + (k % 2) * 8, 96], [6 + k * 26, 70], [16 + k * 26, 48 + k * 5]], 6, 'rgba(70,220,150,0.55)');
      [[40, 36, 1], [90, 72, -0.8]].forEach(function (p) {
        c.save(); c.translate(p[0], p[1]); c.scale(p[2], Math.abs(p[2]));
        line(c, [[-24, 0], [22, 0]], 4, '#d8fff0'); for (k = 0; k < 5; k++) line(c, [[-16 + k * 8, -10 + Math.abs(k - 2) * 2], [-16 + k * 8, 10 - Math.abs(k - 2) * 2]], 3, '#d8fff0');
        shape(c, [[22, -10], [38, 0], [22, 10]], '#d8fff0'); dot(c, 27, -2, 2.4, '#1a1030'); shape(c, [[-24, 0], [-36, -9], [-36, 9]], '#d8fff0'); c.restore();
      });
    });
    paint('spook2', function (c) {        // eyes, at various heights
      [[24, 30, 9], [74, 22, 6], [104, 54, 11], [44, 74, 7], [84, 98, 9], [18, 106, 5]].forEach(function (p, i) {
        var col = ['#ffe85a', '#8affa0', '#ff8ad0'][i % 3];
        dot(c, p[0] - p[2], p[1], p[2], col, p[2] * 0.7); dot(c, p[0] + p[2] * 1.2, p[1], p[2], col, p[2] * 0.7);
        dot(c, p[0] - p[2] + 1.5, p[1], p[2] * 0.36, '#1a1030'); dot(c, p[0] + p[2] * 1.2 + 1.5, p[1], p[2] * 0.36, '#1a1030');
      });
    });
    paint('fish', function (c, r) {       // the wall of the aquarium, past the glass
      for (var k = 0; k < 7; k++) line(c, [[6 + k * 20, 128], [10 + k * 20 + (k % 2) * 6, 100], [4 + k * 20, 78 + (k * 13) % 20]], 6, 'rgba(60,200,150,0.6)');
      [[34, 34, 1, '#ffb03a'], [88, 52, -1, '#ff7aa8'], [52, 78, 0.8, '#8af0ff']].forEach(function (p) {
        c.save(); c.translate(p[0], p[1]); c.scale(p[2], Math.abs(p[2])); dot(c, 0, 0, 17, p[3], 10); shape(c, [[-14, 0], [-28, -10], [-28, 10]], p[3]); dot(c, 9, -2, 2.6, '#12203a'); c.restore();
      });
      for (k = 0; k < 10; k++) { c.strokeStyle = 'rgba(220,250,255,0.7)'; c.lineWidth = 1.6; c.beginPath(); c.arc(r() * S, r() * 110, 2 + r() * 3, 0, TAU); c.stroke(); }
    });
    paint('floats', function (c) {        // the banner behind the aeroplane, the drapes, a flag: scallops
      for (var x = 0; x < 4; x++) dot(c, 16 + x * 32, 0, 16, x % 2 ? RED : YELLOW, 40);
    });
  }

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    // the gulls themselves: a run of three, each falling
    var cry = function (n, f0, gap) {
      return function (vol) {
        for (var i = 0; i < n; i++) {
          (function (i) {
            this.later(i * gap, function () {
              this.tone({ type: 'sawtooth', freq: f0 * (1.12 - i * 0.05), freqEnd: f0 * 0.66, dur: gap / 1000 * 0.9, gain: 0.07 * vol });
              this.tone({ type: 'triangle', freq: f0 * 1.9, freqEnd: f0 * 1.2, dur: gap / 1000 * 0.7, gain: 0.05 * vol });
            });
          }).call(this, i);
        }
      };
    };
    GA.register('pp_sea_cry', cry(3, 1150, 240));
    GA.register('pp_sea_laugh', cry(7, 980, 120));
    // the Admiral: the same, out of something the size of a bus
    GA.register('pp_sea_admiral', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 520, function () {
          this.tone({ type: 'sawtooth', freq: 420, freqEnd: 170, dur: 0.46, gain: 0.16 * vol });
          this.tone({ type: 'square', freq: 212, freqEnd: 90, dur: 0.46, gain: 0.08 * vol });
          this.noise({ filter: 'bandpass', freq: 1400, freqEnd: 500, dur: 0.4, gain: 0.1 * vol });
        });
      }
    });
    GA.register('pp_sea_spot', function (vol) {       // one of them has seen something
      this.tone({ type: 'triangle', freq: 1500, freqEnd: 2100, dur: 0.12, gain: 0.12 * vol });
      this.later(150, function () { this.tone({ type: 'triangle', freq: 2100, freqEnd: 1700, dur: 0.16, gain: 0.12 * vol }); });
    });
    GA.register('pp_sea_dive', function (vol) {
      this.noise({ filter: 'bandpass', freq: 2600, freqEnd: 500, dur: 0.55, gain: 0.2 * vol });
      this.tone({ type: 'sawtooth', freq: 1300, freqEnd: 500, dur: 0.45, gain: 0.06 * vol });
    });
    GA.register('pp_sea_grab', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 300, dur: 0.16, gain: 0.3 * vol });
      for (var i = 0; i < 4; i++) this.later(90 + i * 150, function () { this.noise({ filter: 'lowpass', freq: 500, freqEnd: 160, dur: 0.1, gain: 0.22 * vol }); });
    });
    GA.register('pp_sea_drop', function (vol) {
      this.tone({ type: 'sine', freq: 900, freqEnd: 180, dur: 0.3, gain: 0.14 * vol });
      this.later(290, function () { this.noise({ filter: 'lowpass', freq: 600, freqEnd: 120, dur: 0.16, gain: 0.34 * vol }); });
    });
    GA.register('pp_sea_chips', function (vol) {
      for (var i = 0; i < 3; i++) this.later(i * 70, function () { this.noise({ filter: 'highpass', freq: 2600, dur: 0.05, gain: 0.14 * vol }); });
      this.later(230, function () { this.tone({ type: 'sine', freq: 1568, dur: 0.2, gain: 0.08 * vol }); });
    });
    // the bay
    GA.register('pp_sea_wave', function (vol) {
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 1500, dur: 1.4, gain: 0.07 * vol });
      this.later(1200, function () { this.noise({ filter: 'bandpass', freq: 1800, freqEnd: 600, dur: 2.0, gain: 0.05 * vol }); });
    });
    GA.register('pp_sea_hoot', function (vol) {
      this.tone({ type: 'sawtooth', freq: 138, dur: 1.5, gain: 0.1 * vol }); this.tone({ type: 'square', freq: 207, dur: 1.5, gain: 0.04 * vol });
      this.noise({ filter: 'bandpass', freq: 900, dur: 1.4, gain: 0.04 * vol });
    });
    GA.register('pp_sea_plane', function (vol) {
      this.tone({ type: 'sawtooth', freq: 92, freqEnd: 80, dur: 1.9, gain: 0.07 * vol }); this.tone({ type: 'square', freq: 46, freqEnd: 40, dur: 1.9, gain: 0.05 * vol });
    });
    GA.register('pp_sea_blow', function (vol) {
      this.tone({ type: 'sine', freq: 52, freqEnd: 40, dur: 1.3, gain: 0.24 * vol });
      this.later(900, function () { this.noise({ filter: 'bandpass', freq: 500, freqEnd: 2600, dur: 1.5, gain: 0.26 * vol }); });
    });
    GA.register('pp_sea_foghorn', function (vol) {
      this.tone({ type: 'sawtooth', freq: 87, dur: 1.5, gain: 0.3 * vol }); this.tone({ type: 'sawtooth', freq: 88.5, dur: 1.5, gain: 0.2 * vol });
      this.later(1600, function () { this.tone({ type: 'sawtooth', freq: 65, dur: 1.1, gain: 0.3 * vol }); });
    });
    // the front
    var tune = function (notes, beat, type, gain, len) {
      return function (vol) {
        notes.forEach(function (n, i) {
          if (!n) return;
          this.later(i * beat, function () { this.tone({ type: type, freq: n, dur: len || beat / 1000 * 1.5, gain: gain * vol }); });
        }, this);
      };
    };
    GA.register('pp_sea_van', tune([784, 988, 1175, 988, 880, 1047, 0, 1319, 1175, 988, 784], 190, 'triangle', 0.07, 0.4));
    GA.register('pp_sea_organ', function (vol) {          // the sea-horses' own waltz
      [[392, 0, 0], [0, 494, 587], [0, 494, 587], [440, 0, 0], [0, 523, 659], [0, 523, 659], [294, 0, 740], [0, 440, 659], [0, 440, 587], [392, 494, 784]].forEach(function (c, i) {
        this.later(i * 250, function () {
          for (var k = 0; k < 3; k++) if (c[k]) { this.tone({ type: 'square', freq: c[k], dur: 0.2, gain: 0.028 * vol }); this.tone({ type: 'sine', freq: c[k] * 2, dur: 0.2, gain: 0.03 * vol }); }
        });
      }, this);
    });
    GA.register('pp_sea_band', function (vol) {
      [98, 196, 147, 196, 98, 196, 147, 196].forEach(function (f, i) { this.later(i * 260, function () { this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 0.97, dur: 0.2, gain: (i % 2 ? 0.05 : 0.09) * vol }); }); }, this);
      [0, 587, 659, 587, 494, 0, 440, 494].forEach(function (f, i) { if (f) this.later(i * 260, function () { this.tone({ type: 'square', freq: f, dur: 0.22, gain: 0.03 * vol }); }); }, this);
    });
    GA.register('pp_sea_punch', function (vol) {
      [0, 1, 2, 3].forEach(function (i) { this.later(i * 110, function () { this.tone({ type: 'square', freq: 700 + (i % 2) * 260, freqEnd: 900, dur: 0.08, gain: 0.05 * vol }); }); }, this);
    });
    GA.register('pp_sea_bonk', function (vol) { this.tone({ type: 'square', freq: 340, freqEnd: 110, dur: 0.09, gain: 0.12 * vol }); });
    GA.register('pp_sea_bray', function (vol) {
      [0, 1, 2].forEach(function (i) {
        this.later(i * 560, function () {
          this.tone({ type: 'sawtooth', freq: 620, freqEnd: 700, dur: 0.24, gain: 0.06 * vol });
          this.later(260, function () { this.tone({ type: 'sawtooth', freq: 240, freqEnd: 190, dur: 0.26, gain: 0.1 * vol }); });
        });
      }, this);
    });
    GA.register('pp_sea_rail', tune([1047, 0, 1047], 170, 'sine', 0.1, 0.5));
    GA.register('pp_sea_pennies', function (vol) {
      for (var i = 0; i < 5; i++) { (function (i) { this.later(i * 62 + (i % 2) * 24, function () { this.tone({ type: 'sine', freq: 2100 + (i * 373) % 900, dur: 0.09, gain: 0.04 * vol }); }); }).call(this, i); }
    });
    GA.register('pp_sea_rimshot', function (vol) {
      this.noise({ filter: 'bandpass', freq: 420, dur: 0.07, gain: 0.2 * vol }); this.later(170, function () { this.noise({ filter: 'bandpass', freq: 300, dur: 0.07, gain: 0.2 * vol }); });
      this.later(400, function () { this.noise({ filter: 'highpass', freq: 5000, dur: 0.5, gain: 0.1 * vol }); });
    });
    GA.register('pp_sea_ghost', function (vol) {
      this.tone({ type: 'sine', freq: 330, freqEnd: 520, dur: 0.9, gain: 0.07 * vol }); this.later(800, function () { this.tone({ type: 'sine', freq: 520, freqEnd: 250, dur: 1.1, gain: 0.07 * vol }); });
    });
    GA.register('pp_sea_snap', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1500, dur: 0.05, gain: 0.24 * vol }); this.later(70, function () { this.noise({ filter: 'lowpass', freq: 500, dur: 0.12, gain: 0.2 * vol }); });
    });
    GA.register('pp_sea_bell', function (vol) { this.tone({ type: 'sine', freq: 1244, dur: 0.9, gain: 0.12 * vol }); this.tone({ type: 'triangle', freq: 2490, dur: 0.4, gain: 0.05 * vol }); });
  }

  // ======================================================= moving scenery
  var Rigs = global.Rigs, Mq = global.Mannequin, PR = global.PPRigs, Fauna = global.Fauna;
  if (Rigs && Mq && PR && Fauna) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, hash = Rigs.hash, clamp = Rigs.clamp, wander = Rigs.wander;
    var sin = Math.sin, cos = Math.cos, PI = Math.PI;
    var mod = function (a, n) { return a - Math.floor(a / n) * n; };
    var mix = function (a, b, k) { return a + (b - a) * k; };
    var ease = function (k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
    var sign = function (words, back, ink, aspect) { return 't~' + words + '~' + back + '~' + ink + '~' + aspect; };
    var who = function (pen, p, yaw, pose) { if (pen.away(p) < 190) return PR.person(pen, frame(p, yaw, 1), pose); };
    var twist = function (ctx) { return ctx && ctx.twist ? ctx.twist() : null; };
    var close = function (ctx, p, r) {                 // the nearest player within r of p, or null
      var best = null, far = r;
      (ctx && ctx.players ? ctx.players() : []).forEach(function (q) {
        if (!q || !q.pos) return;
        var d = Math.hypot(q.pos[0] - p[0], q.pos[1] - p[1], q.pos[2] - p[2]);
        if (d < far) { far = d; best = q; }
      });
      return best;
    };
    // a sound on a beat of the clock: once every ``every`` seconds, for whoever is near enough
    var beat = function (every, off, name, vol) {
      var last = null;
      return function (t, ctx, p) {
        var n = Math.floor((t + off) / every);
        if (last !== null && n !== last && ctx && ctx.sound) ctx.sound(name, p, vol);
        last = n;
      };
    };
    // somewhere along a list of points, ``s`` units from the start of it
    var along = function (path, loop) {
      var legs = [], total = 0, n = loop ? path.length : path.length - 1;
      for (var i = 0; i < n; i++) {
        var a = path[i], b = path[(i + 1) % path.length], L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
        legs.push({ a: a, b: b, at: total, L: L, yaw: Math.atan2(b[0] - a[0], b[2] - a[2]), up: Math.atan2(b[1] - a[1], Math.hypot(b[0] - a[0], b[2] - a[2])) });
        total += L;
      }
      return {
        total: total, legs: legs,
        at: function (s) {
          s = loop ? mod(s, total) : clamp(s, 0, total - 1e-3);
          var i = 0;
          while (i < legs.length - 1 && legs[i + 1].at <= s) i++;
          var g = legs[i], u = (s - g.at) / (g.L || 1), next = legs[(i + 1) % legs.length], back = legs[(i + legs.length - 1) % legs.length];
          var yaw = g.yaw, r = Math.min(1.6, g.L / 2), d = s - g.at;
          if (d > g.L - r && (loop || i < legs.length - 1)) yaw = PR.turnTo(g.yaw, next.yaw, (d - g.L + r) / r * 0.5);
          else if (d < r && (loop || i > 0)) yaw = PR.turnTo(back.yaw, g.yaw, 0.5 + d / r * 0.5);
          return { p: [mix(g.a[0], g.b[0], u), mix(g.a[1], g.b[1], u), mix(g.a[2], g.b[2], u)], yaw: yaw, up: g.up };
        }
      };
    };

    /* The waves.  Three to a stretch of beach at any time: they stand up
       out in the shallows, come in, run up the sand and slide back. */
    Rigs.register('sea_surf', function (spec) {
      var line = spec.shore_path, half = spec.half, hush = [beat(7, 0, 'pp_sea_wave', 0.9), beat(7, 3.5, 'pp_sea_wave', 0.7)];
      return {
        radius: 220,
        update: function (dt, t, ctx) {
          if (!ctx || !ctx.viewer) return;
          var eye = ctx.viewer().eye, z = line[0][2], x = clamp(eye[0], line[0][0], line[line.length - 1][0]);
          hush[0](t, ctx, [x, 0, z]); hush[1](t, ctx, [x + 20, 0, z]);
        },
        draw: function (pen, t) {
          for (var i = 0; i < line.length; i++) {
            var q = line[i], n = Math.max(1, Math.round(half[i] / 7)), w = half[i] * 2 / n;
            if (pen.away(q) > 300) continue;
            for (var k = 0; k < 3; k++) for (var j = 0; j < n; j++) {
              var u = mod(t / 10.5 + k / 3 + hash(i * 7 + j) * 0.16, 1), x = q[0] - half[i] + (j + 0.5) * w, z, h;
              if (u < 0.72) {                            // coming
                var a = u / 0.72;
                z = q[2] + mix(19, 0.6, a * a * 0.4 + a * 0.6); h = sin(a * PI) * 0.75 + 0.08;
                pen.part(frame([x, -0.3 + h * 0.4, z], 0, 1), 'box', [0, 0, 0], [w + 0.1, h, 1.5 - a * 0.5], a > 0.5 ? '#f4ffff' : '#b8f4f0', { a: 0.35 + a * 0.55 });
                if (a > 0.45) pen.part(frame([x, -0.24, z + 1.8], 0, 1), 'box', [0, 0, 0], [w * 0.9, 0.06, 2.4], '#ffffff', { a: (a - 0.45) * 0.9 });
              } else {                                   // up the sand, and back
                var b = (u - 0.72) / 0.28, run = sin(b * PI) * 3.4 * (0.7 + hash(j + k * 3) * 0.5);
                pen.part(frame([x, 0.06, q[2] - run / 2 + 0.2], 0, 1), 'box', [0, 0, 0], [w + 0.06, 0.05, run + 0.3], '#dffaf6', { a: 0.5 * (1 - b * 0.6) });
                pen.part(frame([x, 0.1, q[2] - run + 0.2], 0, 1), 'box', [0, 0, 0], [w * 0.94, 0.07, 0.5], '#ffffff', { a: 0.9 * (1 - b) });
              }
            }
          }
          // the sun on it
          for (var g = 0; g < 46; g++) {
            var c = Math.floor(t / 1.7 + g * 0.37), life = mod(t / 1.7 + g * 0.37, 1);
            var gx = spec.p[0] + (hash(c * 3.1 + g) - 0.5) * 330, gz = spec.p[2] + 30 + hash(c * 5.7 + g) * 130;
            if (pen.away([gx, 0, gz]) < 260) pen.part(frame([gx, -0.2, gz], 0, 1), 'box', [0, 0, 0], [1.1 * sin(life * PI), 0.05, 0.34], '#ffffff', { m: 'neon', a: 0.9 });
          }
        }
      };
    });

    /* The Saucy Sue: a paddle steamer that has been going to the other side
       of the bay, and back, since anybody can remember. */
    Rigs.register('sea_steamer', function (spec, ctx) {
      var a = spec.a_p, b = spec.b_p, long = 92, hoot = beat(46, 20, 'pp_sea_hoot', 3);
      var windows = [];
      for (var i = 0; i < 9; i++) windows.push(-16 + i * 4);
      return {
        radius: 420, at: [(a[0] + b[0]) / 2, 0, a[2]],
        draw: function (pen, t, ctx2) {
          var u = mod(t / long, 2), out = u < 1, k = out ? u : 2 - u;
          var p = [mix(a[0], b[0], k), -0.3 + sin(t * 0.7) * 0.14, a[2] + (out ? 0 : 26)], f = child(frame(p, out ? PI / 2 : -PI / 2, 1), [0, 0, 0], sin(t * 0.6) * 0.012, 0, sin(t * 0.9) * 0.02);
          hoot(t, ctx2, p);
          pen.part(f, 'box', [0, 1.6, 0], [9, 4.6, 46], '#1f2f52'); pen.part(f, 'box', [0, 0.3, 0], [9.2, 1.4, 46.2], RED); pen.part(f, 'box', [0, 4.1, 0], [9.6, 0.5, 47], WHITE);
          pen.part(f, 'wedge', [0, 1.6, 27.5], [9, 9, 4.6], '#1f2f52', { rx: PI / 2 }); pen.part(f, 'box', [0, 4.1, 26], [6, 0.5, 6], WHITE);
          pen.part(f, 'box', [0, 6.2, -1], [7.4, 4, 36], '#fff4dc'); pen.part(f, 'box', [0, 8.4, -1], [8.8, 0.4, 38], WHITE);
          pen.part(f, 'box', [0, 10.2, 2], [6, 3.4, 20], '#fff4dc'); pen.part(f, 'box', [0, 12.1, 2], [7.2, 0.4, 22], TURQ);
          pen.part(f, 'box', [0, 13.6, 9], [5, 2.8, 5], WHITE); pen.part(f, 'box', [0, 13.8, 11.55], [4.4, 1.5, 0.1], '#3a5a78'); pen.part(f, 'box', [0, 15.2, 9], [5.8, 0.4, 5.8], RED);
          windows.forEach(function (z, n) { for (var s = -1; s < 2; s += 2) { pen.part(f, 'box', [s * 3.72, 6.5, z], [0.1, 1.5, 2], '#6ab4d8'); if (n > 1 && n < 7) pen.part(f, 'box', [s * 3.02, 10.5, z + 2], [0.1, 1.3, 1.8], '#6ab4d8'); } });
          for (var c = 0; c < 2; c++) {
            var cz = 2.5 - c * 8;
            pen.part(f, 'cyl', [0, 16.4, cz], [2.6, 8.4, 2.6], YELLOW, { rx: -0.08 }); pen.part(f, 'cyl', [0, 20.6, cz - 0.33], [2.75, 1.6, 2.75], '#1a1a22', { rx: -0.08 });
            for (var q = 0; q < 6; q++) {
              var life = mod(t / 7 + q / 6 + c * 0.1, 1), back = point(f, [0, 21.6 + life * 11, cz - 2 - life * 26]);
              PR.puff(pen, [back[0], back[1], back[2] + sin(q * 3 + t * 0.3) * 1.5], life, 2 + life * 5, '#f2eee6', 0.5 * (1 - life));
            }
          }
          for (var s2 = -1; s2 < 2; s2 += 2) {             // the paddles, in their boxes
            pen.part(f, 'box', [s2 * 6.2, 5.4, 0], [3.2, 1, 12], WHITE); pen.part(f, 'box', [s2 * 7.5, 3.2, 0], [0.4, 4.4, 11.4], RED, { dec: null });
            pen.part(f, 'box', [s2 * 7.74, 3.6, 0], [1.9, 9, 0.1], WHITE, { ry: s2 * PI / 2, dec: sign('SAUCY SUE', '#fffaf0', RED, 4.6), rz: 0 });
            for (var w = 0; w < 8; w++) { var an = -t * 2.2 + w * PI / 4; pen.part(f, 'box', [s2 * 6.1, 1.4 + sin(an) * 3.4, cos(an) * 3.4], [2.4, 0.3, 2], '#8a5a34', { rx: -an }); }
          }
          [14, -18].forEach(function (z, n) {
            pen.part(f, 'cyl', [0, 15, z], [0.5, 20, 0.5], '#c8a060');
            for (var j = 0; j < 4; j++) pen.part(f, 'box', [0, 23.6 - n, z - 0.9 - j * 1.1], [0.1, 1.9, 1.1], [RED, WHITE, YELLOW, TURQ][j], { ry: sin(t * 5 - j) * 0.16 * (j + 1) });
          });
          for (var m = 0; m < 12; m++) {                   // flags all along, people at the rail
            pen.part(f, 'box', [0, 24 - Math.abs(m - 5.5) * 0.24, 12 - m * 2.5], [0.08, 1.1, 1], [YELLOW, RED, TURQ, PINK][m % 4], { rx: PI / 4 + sin(t * 3 + m) * 0.2 });
            var at = [3.9 * (m % 2 ? 1 : -1), 4.35 + Math.max(0, sin(t * 3 + m * 2)) * 0.2, -19 + m * 3.3];
            pen.part(f, 'box', [at[0], at[1] + 1.4, at[2]], [1, 2.8, 1], '#6a5a48'); pen.part(f, 'box', [at[0], at[1] + 3.3, at[2]], [0.8, 0.8, 0.8], '#e8d9b8');
          }
          for (var y = 0; y < 5; y++) for (var s3 = -1; s3 < 2; s3 += 2) pen.part(f, 'box', [s3 * (3.5 + y * 2.6), 0.2, 26 - y * 9], [0.8, 0.26, 9], '#ffffff', { ry: s3 * 0.26, a: 0.75 - y * 0.12 });
        }
      };
    });

    /* Sails, further out. */
    Rigs.register('sea_yachts', function (spec) {
      return {
        radius: 420,
        draw: function (pen, t) {
          for (var i = 0; i < 6; i++) {
            var w = 0.045 + hash(i) * 0.02, ph = hash(i * 3.3) * TAU, x = spec.p[0] + sin(t * w + ph) * (150 + i * 30) + (i - 2.5) * 46, z = spec.p[2] + i * 34;
            var right = cos(t * w + ph) > 0, heel = 0.16 + sin(t * 0.8 + i) * 0.05, f = child(frame([x, -0.2 + sin(t + i) * 0.2, z], right ? PI / 2 : -PI / 2, 1), [0, 0, 0], 0, 0, heel);
            var c = [RED, TURQ, YELLOW, PINK, '#2f7ae0', '#c8b0f0'][i];
            pen.part(f, 'box', [0, 0.8, 0], [3, 1.8, 10], WHITE); pen.part(f, 'wedge', [0, 0.8, 6.4], [3, 2.8, 1.8], WHITE, { rx: PI / 2 }); pen.part(f, 'box', [0, 1.9, -1], [2.2, 0.5, 7], '#c89a5a');
            pen.part(f, 'cyl', [0, 9, 1], [0.3, 16, 0.3], '#e8d8b8');
            for (var k = 0; k < 6; k++) { var h = 2.2, d = 6.4 * (1 - k / 6.4); pen.part(f, 'box', [0.1 + sin(k) * 0.1, 3.4 + k * h, 0.8 - d / 2], [0.12, h + 0.02, d], k % 3 === 1 ? c : '#fffdf6'); }
            for (k = 0; k < 4; k++) pen.part(f, 'box', [0.1, 3.2 + k * 2.2, 1.4 + (4 - k) * 0.55], [0.1, 2.2, (4 - k) * 1.1], c);
          }
        }
      };
    });

    /* The aeroplane, and what it has to say. */
    Rigs.register('sea_plane', function (spec) {
      var c = spec.p, R = spec.r || 170, every = 64, hum = beat(1.7, 0, 'pp_sea_plane', 1.5);
      var words = ['SEE THE SEA', '(IT IS BELOW)'];
      var at = function (u) { var a = u * TAU; return [c[0] + cos(a) * R * 1.25, c[1] + sin(a * 2) * 7, c[2] + sin(a) * R]; };
      return {
        radius: 320,
        draw: function (pen, t, ctx) {
          var u = mod(t / every, 1), p = at(u), q = at(u + 0.004), yaw = Math.atan2(q[0] - p[0], q[2] - p[2]);
          var f = child(frame(p, yaw, 1), [0, 0, 0], -Math.atan2(q[1] - p[1], Math.hypot(q[0] - p[0], q[2] - p[2])), 0, 0.3 + sin(t) * 0.05);
          if (pen.away(p) < 210) hum(t, ctx, p);
          pen.part(f, 'box', [0, 0, 0], [2.4, 2.4, 11], RED); pen.part(f, 'box', [0, 0.1, 6], [2, 2, 1.6], '#c8ccd2', { m: 'metal' }); pen.part(f, 'box', [0, 1.7, -0.6], [1.2, 1.2, 1.2], '#e8d9b8'); pen.part(f, 'box', [0, 2.3, -0.6], [1.4, 0.5, 1.4], '#6a4a2a');
          pen.part(f, 'box', [0, 2.9, 1.6], [19, 0.3, 3], YELLOW); pen.part(f, 'box', [0, -1, 1.6], [17, 0.3, 3], YELLOW);
          for (var s = -1; s < 2; s += 2) { pen.part(f, 'box', [s * 6.4, 0.95, 1.6], [0.24, 3.7, 0.24], '#8a6240'); pen.part(f, 'box', [s * 2.2, 0.95, 1.6], [0.24, 3.7, 0.24], '#8a6240'); pen.part(f, 'box', [s * 2.6, -2.6, 1.8], [0.4, 1.5, 1.5], '#2a2a30'); }
          pen.part(f, 'box', [0, 0.4, -5.2], [7, 0.24, 2], YELLOW); pen.part(f, 'box', [0, 1.7, -5.2], [0.24, 2.8, 2], WHITE);
          pen.part(f, 'box', [0, 0.1, 7], [0.3, 6, 0.2], '#4a3a2a', { rz: t * 31 }); pen.part(f, 'box', [0, 0.1, 7.02], [5.6, 5.6, 0.04], '#ffffff', { rz: t * 13, a: 0.14 });
          // the banner: panels on the plane's own track, a moment later
          var last = point(f, [0, 0, -6]);
          for (var k = 0; k < 9; k++) {
            var a = at(u - 0.0135 - k * 0.0058), b = at(u - 0.0135 - (k + 1) * 0.0058), y = Math.atan2(a[0] - b[0], a[2] - b[2]), wv = sin(t * 3.4 - k * 0.8) * 0.8;
            var g = frame([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 2 + wv, (a[2] + b[2]) / 2], y, 1), L = Math.hypot(a[0] - b[0], a[2] - b[2]) + 0.2;
            pen.part(g, 'box', [0, 0, 0], [0.16, 6.6, L], k % 2 ? WHITE : '#ffe9a0');
            if (k === 0) pen.rod(last, [a[0], a[1] - 2 + wv, a[2]], 0.14, '#4a4a50');
            if (k === 2 || k === 6) for (s = -1; s < 2; s += 2) pen.part(g, 'box', [s * 0.24, 0, 0], [L * 3.6, 5.2, 0.06], WHITE, { ry: s * PI / 2, dec: sign(words[(k === 2) === (s > 0) ? 0 : 1], '#fffaf0', RED, 4.4) });
          }
        }
      };
    });

    /* The only cloud in the sky.  It is not having a good day either. */
    Rigs.register('sea_cloud', function (spec) {
      var go = along(spec.sky_path, true);
      return {
        radius: 130,
        draw: function (pen, t) {
          var q = go.at(t * 2.6).p, p = [q[0], q[1] + sin(t * 0.4) * 1.2, q[2]], f = frame(p, t * 0.02, 1);
          this.at = p;
          [[0, 0, 0, 13], [-7, -1, 2, 9], [7, -0.6, -1, 10], [3, 2.6, 2, 9], [-3.4, 2, -3, 9], [1, -1.4, 5, 8]].forEach(function (b, i) { pen.part(f, 'sph', [b[0], b[1] + sin(t * 0.5 + i) * 0.3, b[2]], [b[3], b[3] * 0.62, b[3] * 0.9], i % 2 ? '#8a94a8' : '#a4aebe'); });
          if (pen.away(p) > 170) return;
          for (var i = 0; i < 46; i++) {
            var life = mod(t * 1.5 + hash(i), 1), a = hash(i * 3 + Math.floor(t * 1.5 + hash(i))) * TAU, r = Math.sqrt(hash(i * 7)) * 9;
            pen.part(frame([p[0] + cos(a) * r, p[1] - 3 - life * (p[1] - 3 - spec.floor), p[2] + sin(a) * r], 0, 1), 'box', [0, 0, 0], [0.1, 1.9, 0.1], '#9ad0f0', { a: 0.6 });
          }
        }
      };
    });

    /* The blowhole: the sea, by way of the cave roof. */
    Rigs.register('sea_blowhole', function (spec) {
      var every = 27, boom = beat(every, 1.2, 'pp_sea_blow', 1.6);
      return {
        radius: 40,
        draw: function (pen, t, ctx) {
          boom(t, ctx, spec.p);
          var u = mod(t, every), foot = spec.sea_p;
          for (var k = 0; k < 7; k++) { var w = mod(t * 0.3 + k / 7, 1); pen.part(frame([foot[0] + sin(k * 9) * 3, foot[1] + 0.05, foot[2] + cos(k * 7) * 3], 0, 1), 'cyl', [0, 0, 0], [1 + w * 4, 0.06, 1 + w * 4], '#ffffff', { a: 0.3 * (1 - w) }); }
          if (u > 3.4) return;
          var up = ease(u / 0.5) * (1 - ease((u - 1.7) / 1.7)), top = mix(foot[1], spec.p[1] + 17, up), n = 13;
          for (k = 0; k < n; k++) {
            var h = mix(foot[1], top, k / (n - 1)), s = (h > spec.p[1] ? 3.2 + (h - spec.p[1]) * 0.24 : 4.4) * (0.5 + up * 0.5);
            pen.part(frame([spec.p[0] + sin(t * 7 + k) * 0.3, h, spec.p[2] + cos(t * 6 + k) * 0.3], t * 2 + k, 1), 'box', [0, 0, 0], [s, (top - foot[1]) / n + 0.3, s], k % 2 ? '#e4fbff' : '#b4eef6', { a: 0.62 });
          }
          for (k = 0; k < 30; k++) {
            var life = mod(u * 0.8 + hash(k), 1), a = hash(k * 5) * TAU, v = 3 + hash(k * 11) * 8;
            if (up > 0.15) pen.part(frame([spec.p[0] + cos(a) * v * life, top + 3 * life - 16 * life * life, spec.p[2] + sin(a) * v * life], a, 1), 'box', [0, 0, 0], [0.5, 0.5, 0.5], '#ffffff', { a: 0.8 * (1 - life) });
          }
        }
      };
    });

    /* The light on the end of the mole; the lamp in the cave; the lamp that used to be the Old Light's. */
    Rigs.register('sea_lamp', function (spec) {
      return {
        radius: 120,
        draw: function (pen, t) {
          var k = mod(t, spec.every || 5), on = k < 0.5 || (k > 0.9 && k < 1.4), f = frame(spec.p, t * 0.8, 1);
          pen.part(f, 'box', [0, 0, 0], [1.8, 2.6, 1.8], on ? '#eafff4' : '#4ac88a', { m: 'neon' });
          if (on) for (var s = -1; s < 2; s += 2) pen.part(f, 'box', [0, 0, s * 12], [1.2, 1.2, 22], '#eafff4', { m: 'neon', a: 0.14 });
        }
      };
    });

    // ------------------------------------------------------------- the gulls
    /* A gull drawn by hand, for the ones too big for the flock: boxes, as
       every animal here.  ``o``: open (0 folded .. 1 wings out), beat (the
       wings' phase), look [yaw, pitch] for the head, gape (the beak), legs,
       hat. */
    var bigGull = function (pen, f, s, o) {
      var g = child(f, [0, 0, 0], o.pitch || 0, 0, o.roll || 0, s), open = o.open || 0, beatA = sin(o.beat || 0) * 0.62 * open + (o.lift || 0);
      var white = '#fbfbf6', grey = '#a9b6c4', dark = '#23272f';
      pen.part(g, 'box', [0, 2.0, 0], [1.9, 1.7, 3.3], white); pen.part(g, 'box', [0, 2.1, 1.5], [1.6, 1.5, 1.0], white); pen.part(g, 'box', [0, 2.45, -1.9], [1.5, 0.9, 1.3], white); pen.part(g, 'box', [0, 2.5, -2.9], [1.3, 0.3, 1.2], white);
      pen.part(g, 'box', [0, 2.52, -3.4], [1.32, 0.32, 0.5], dark);
      if (open < 0.95) for (var s0 = -1; s0 < 2; s0 += 2) { pen.part(g, 'box', [s0 * 1.02 * (1 - open * 0.3), 2.3, -0.4], [0.24, 1.2 * (1 - open) + 0.1, 3.3], grey); pen.part(g, 'box', [s0 * 0.9, 2.45, -2.3], [0.26, 0.6 * (1 - open) + 0.06, 1.5], dark); }
      if (open > 0.04) for (var side = -1; side < 2; side += 2) {
        var a = child(g, [side * 0.8, 2.6, 0.2], 0, 0, side * (beatA + 0.08)), L = 3.3 * open;
        pen.part(a, 'box', [side * L / 2, 0, 0], [L, 0.26, 2.0], grey); pen.part(a, 'box', [side * L / 2, -0.02, -1.15], [L, 0.14, 0.5], white);
        var b = child(a, [side * L, 0, 0], 0, side * 0.24 * open, side * (-beatA * 0.7 + 0.05 + (o.tip || 0)));
        pen.part(b, 'box', [side * L * 0.52, 0, -0.1], [L * 1.06, 0.2, 1.5], grey); pen.part(b, 'box', [side * L * 1.25, 0, -0.3], [L * 0.5, 0.18, 1.05], dark); pen.part(b, 'box', [side * L * 1.3, 0.02, -0.1], [L * 0.14, 0.2, 0.34], white);
      }
      var n = child(g, [0, 2.7, 1.6], 0, 0, 0), look = o.look || [0, 0];
      pen.part(n, 'box', [0, 0.5, 0.1], [0.95, 1.3, 0.95], white);
      var h = child(n, [0, 1.2, 0.2], look[1], look[0], o.tilt || 0), gape = o.gape || 0;
      pen.part(h, 'box', [0, 0.35, 0.1], [1.2, 1.1, 1.4], white);
      pen.part(h, 'box', [0, 0.36, 1.25], [0.5, 0.34, 1.2], YELLOW, { rx: -gape * 0.3 }); pen.part(h, 'box', [0, 0.2, 1.72], [0.52, 0.26, 0.3], '#f0a020', { rx: -gape * 0.3 });
      pen.part(h, 'box', [0, 0.12 - gape * 0.3, 1.1], [0.42, 0.18, 0.95], '#f0b830', { rx: gape * 0.55 }); if (gape > 0.1) pen.part(h, 'box', [0, 0.16, 0.86], [0.38, 0.3 * gape + 0.08, 0.3], '#d8404a');
      pen.part(h, 'box', [0.61, 0.52, 0.34], [0.06, 0.34, 0.34], '#f8e89a'); pen.part(h, 'box', [-0.61, 0.52, 0.34], [0.06, 0.34, 0.34], '#f8e89a');
      var shut = o.blink ? 0.06 : 0.2;
      pen.part(h, 'box', [0.64, 0.52, 0.38], [0.06, shut, 0.2], '#14141a'); pen.part(h, 'box', [-0.64, 0.52, 0.38], [0.06, shut, 0.2], '#14141a');
      pen.part(h, 'box', [0.64, 0.75, 0.34], [0.08, 0.1, 0.46], '#5a6068', { rx: -0.3 }); pen.part(h, 'box', [-0.64, 0.75, 0.34], [0.08, 0.1, 0.46], '#5a6068', { rx: -0.3 });
      if (o.hat) { pen.part(h, 'box', [0, 1.0, 0], [0.9, 0.3, 1.0], '#1c2c5c'); pen.part(h, 'box', [0, 1.25, 0], [1.1, 0.34, 1.15], '#1c2c5c'); pen.part(h, 'box', [0, 1.06, 0.55], [0.94, 0.14, 0.2], GOLD); pen.part(h, 'box', [0, 1.28, 0.6], [0.26, 0.24, 0.06], GOLD); pen.part(h, 'box', [0, 0.9, 0.72], [0.9, 0.06, 0.4], '#14141a'); }
      var legs = o.legs === undefined ? 1 : o.legs;
      for (side = -1; side < 2; side += 2) {
        var lg = child(g, [side * 0.5, 1.2, -0.1 - (1 - legs) * 0.3], (1 - legs) * 1.4, 0, 0);
        pen.part(lg, 'box', [0, -0.6, 0], [0.2, 1.2, 0.2], '#f0a078'); pen.part(lg, 'box', [0, -1.14, 0.24], [0.66, 0.12, 0.8], '#f0a078', { rx: (1 - legs) * 1.0 });
      }
      return { head: h, frame: g };
    };
    global.PPSeaGull = bigGull;

    /* The Admiral.  He is on top of the Old Light, he has a hat, and he is
       looking at whoever is nearest.  When the squadron comes he gets up,
       screams, and goes round the bay over their heads; then he comes back
       and is smug about it. */
    Rigs.register('sea_admiral', function (spec) {
      var home = spec.p, centre = spec.bay_p, S = {}, look = [0, 0], from = -1, was = 'idle', rise = 0, gape = 0, yaw = spec.yaw || 0, flyAt = null, at = home.slice(), cried = -99, roll = 0;
      var ring = function (u) { var a = u * TAU - 2.3; return [centre[0] + cos(a) * 128, centre[1] + sin(a * 2) * 9, centre[2] + sin(a) * 104]; };
      return {
        radius: 260, blocks: true,
        update: function (dt, t, ctx) {
          dt = Math.min(dt, 0.1);
          var tw = twist(ctx), phase = tw ? tw.phase || 'idle' : (mod(t, 90) < 6 ? 'warn' : (mod(t, 90) < 32 ? 'on' : 'idle'));
          if (phase !== was) {
            if (phase === 'warn' && ctx && ctx.sound) ctx.sound('pp_sea_admiral', at, 3);
            if (phase === 'warn') gape = 1;
            was = phase;
          }
          if (phase === 'on' && flyAt === null) flyAt = 0;
          if (flyAt !== null) {
            flyAt += dt;
            if (flyAt > 24) flyAt = null;
          }
          if (phase === 'warn' || flyAt !== null) { if (t - cried > 4.2) { cried = t; gape = 1; if (ctx && ctx.sound && flyAt !== null) ctx.sound('pp_sea_cry', at, 2); } }
          gape = Math.max(0, gape - dt * 0.55);
          rise = Rigs.approach(rise, phase === 'warn' ? 1 : 0, 4, dt);
          if (flyAt === null) {
            var q = close(ctx, home, 400), want = [0, 0];
            if (q) {
              var bear = Math.atan2(q.pos[0] - home[0], q.pos[2] - home[2]), d = Math.hypot(q.pos[0] - home[0], q.pos[2] - home[2]);
              var off = PR.wrap(bear - yaw);
              if (Math.abs(off) > 1.2) yaw = Rigs.approachAngle(yaw, bear, 1.2, dt);
              want = [clamp(off, -1.3, 1.3), clamp(Math.atan2(home[1] + 20 - q.pos[1], d + 6), -0.2, 1.1)];
            } else want = [wander(t * 0.5, 3) * 0.9, 0.2];
            look[0] = Rigs.approach(look[0], want[0], 5, dt); look[1] = Rigs.approach(look[1], want[1], 5, dt);
            at = [home[0], home[1], home[2]]; roll = Rigs.approach(roll, 0, 3, dt);
          } else {
            var u = flyAt / 24, k = ease(u / 0.12) * (1 - ease((u - 0.86) / 0.14)), p = ring(u), n = ring(u + 0.004);
            var np = [mix(home[0], p[0], k), mix(home[1], p[1], k) + sin(t * 1.1) * 0.8, mix(home[2], p[2], k)];
            var hd = Math.atan2(np[0] - at[0], np[2] - at[2]);
            if (Math.hypot(np[0] - at[0], np[2] - at[2]) > 0.01) { var turn = PR.wrap(hd - yaw); roll = Rigs.approach(roll, clamp(-turn * 1.6, -0.5, 0.5), 3, dt); yaw = Rigs.approachAngle(yaw, hd, 3, dt); }
            at = np; look[0] = Rigs.approach(look[0], sin(t * 0.9) * 0.5, 3, dt); look[1] = Rigs.approach(look[1], 0.7, 3, dt);
          }
          this.at = at;
        },
        draw: function (pen, t) {
          var fly = flyAt !== null, k = fly ? ease(flyAt / 1.2) * (1 - ease((flyAt - 22.8) / 1.2)) : 0;
          var f = frame([at[0], at[1] + rise * 0.6, at[2]], yaw, 1);
          bigGull(pen, f, spec.s || 3.4, { open: Math.max(k, rise), beat: t * (fly ? 5 : 7.5), tip: fly ? 0.1 : 0.3, lift: rise * 0.5, look: look, gape: clamp(gape * 1.6, 0, 1), legs: 1 - k, hat: true, roll: roll, pitch: fly ? -0.05 : sin(t * 1.3) * 0.015, blink: mod(t, 4.7) < 0.14, tilt: sin(t * 0.3) > 0.8 ? 0.3 : 0 });
          if (fly && pen.away(at) < 260) pen.part(frame([at[0], spec.floor === undefined ? 0 : spec.floor, at[2]], yaw, 1), 'box', [0, 0, 0], [0.1, 0.1, 0.1], '#000000', { a: 0.01 });
        }
      };
    });

    /* Gulls along a rail, on a roof, on the sand: the ordinary sort.  They
       get up if you walk at them, and come back when they think you have gone. */
    Rigs.register('sea_perch', function (spec, ctx) {
      return Fauna.Flock(spec, ctx, { kind: 'gull', n: spec.n || spec.sit_path.length, perches: spec.sit_path, mode: 'perch', r: spec.r || 26, alt: spec.alt || 16, centre: spec.p, shy: 8, look: function (i) { return { scale: 1.25 + hash(i * 3.1 + spec.p[0]) * 0.5 }; } });
    });
    Rigs.register('sea_wheel', function (spec, ctx) {
      return Fauna.Flock(spec, ctx, { kind: 'gull', n: spec.n || 7, mode: 'soar', r: spec.r || 40, alt: 10, centre: spec.p, look: function (i) { return { scale: 1.5 + hash(i * 5.7) * 0.6 }; } });
    });

    // ------------------------------------------------------------- the beach
    var SADDLES = [[RED, 'GERALD'], ['#2f7ae0', 'DUCHESS'], ['#2f9a4a', 'KEITH']];
    /* A donkey: boxes, ears, opinions.  ``s`` the ground it has covered. */
    var donkey = function (pen, f, s, t, k, halt) {
      var coat = ['#8f857c', '#6f625a', '#a89a8a'][k], pale = '#efe6d6', dark = '#3a322c', ph = s / 3.5 * TAU, amp = halt ? 0 : 0.4;
      [[0.62, 1.5, 0], [-0.62, 1.5, PI], [0.62, -1.5, PI * 1.5], [-0.62, -1.5, PI * 0.5]].forEach(function (l) {
        var g = child(f, [l[0], 2.35, l[1]], sin(ph + l[2]) * amp, 0, 0);
        pen.part(g, 'box', [0, -0.95, 0], [0.56, 1.9, 0.62], coat); pen.part(g, 'box', [0, -2.1, 0.03], [0.6, 0.5, 0.7], dark);
      });
      var b = child(f, [0, Math.abs(sin(ph)) * 0.06 * (halt ? 0 : 1), 0], 0, 0, sin(ph) * 0.02);
      pen.part(b, 'box', [0, 3.0, 0], [1.9, 1.6, 4.1], coat); pen.part(b, 'box', [0, 2.36, 0], [1.5, 0.5, 3.5], pale); pen.part(b, 'box', [0, 3.86, -0.1], [0.3, 0.2, 4.0], dark);
      pen.part(b, 'box', [0, 3.5, -0.1], [2.1, 1.4, 1.9], SADDLES[k][0]); pen.part(b, 'box', [0, 4.28, -0.1], [1.5, 0.3, 1.7], '#7a4a2a'); pen.part(b, 'box', [0, 4.5, 0.66], [1.1, 0.3, 0.3], '#7a4a2a');
      var nod = halt ? (k === 2 ? sin(t * 9) * 0.05 - 0.5 : 0.15 + wander(t, k) * 0.1) : sin(ph) * 0.07;
      var n = child(b, [0, 3.5, 1.9], 0.62 + nod * 0.4, 0, 0); pen.part(n, 'box', [0, 0.9, 0], [0.9, 2.2, 1.2], coat); pen.part(n, 'box', [0, 1.1, -0.66], [0.26, 2.3, 0.3], dark);
      var h = child(n, [0, 2.0, 0.1], -0.2 + nod, halt ? wander(t * 0.7, k * 5) * 0.5 : 0, 0);
      pen.part(h, 'box', [0, 0.1, 0.7], [1.0, 1.1, 2.0], coat); pen.part(h, 'box', [0, 0, 1.9], [1.04, 0.94, 0.8], pale); pen.part(h, 'box', [0, -0.5 - (halt && k === 2 ? 0.3 + sin(t * 9) * 0.2 : 0), 1.5], [0.8, 0.3, 1.3], pale);
      for (var s2 = -1; s2 < 2; s2 += 2) {
        pen.part(h, 'box', [s2 * 0.28, 0.12, 2.32], [0.16, 0.16, 0.04], dark); pen.part(h, 'box', [s2 * 0.52, 0.32, 0.72], [0.04, 0.34, 0.3], '#14141a');
        var flick = Math.max(0, sin(t * 1.3 + k * 2 + s2)) > 0.94 ? sin(t * 30) * 0.3 : 0, e = child(h, [s2 * 0.34, 0.7, -0.1], -0.24 + flick, 0, -s2 * (0.24 + flick));
        pen.part(e, 'box', [0, 0.8, 0], [0.34, 1.6, 0.24], coat); pen.part(e, 'box', [0, 0.76, 0.13], [0.2, 1.3, 0.04], '#f0b8a8');
      }
      pen.part(h, 'box', [0, 0.72, 0.2], [2.1, 0.12, 2.0], '#f0d488'); pen.part(h, 'box', [0, 1.0, 0.2], [0.44, 0.56, 1.0], '#f0d488'); pen.part(h, 'box', [0, 0.86, 0.2], [0.5, 0.2, 1.06], SADDLES[k][0]); pen.part(h, 'box', [0.34, 0.96, 0.6], [0.36, 0.36, 0.36], [YELLOW, PINK, WHITE][k]);
      pen.part(h, 'box', [0, 0.28, 1.28], [1.1, 0.24, 0.12], SADDLES[k][0]);
      for (s2 = -1; s2 < 2; s2 += 2) pen.part(b, 'box', [s2 * 1.09, 3.5, -0.1], [1.7, 0.7, 0.05], SADDLES[k][0], { ry: s2 * PI / 2, dec: sign(SADDLES[k][1], SADDLES[k][0], '#ffffff', 2.4) });
      var tl = child(b, [0, 3.6, -2.0], -0.24, 0, sin(t * 2.1 + k) * 0.3); pen.part(tl, 'box', [0, -0.7, -0.1], [0.22, 1.5, 0.22], coat); pen.part(tl, 'box', [0, -1.6, -0.1], [0.4, 0.7, 0.4], dark);
      return point(b, [0, 4.4, -0.2]);
    };
    Rigs.register('sea_donkeys', function (spec) {
      var go = along(spec.ring_path, true), cyc = 34, walk = 27, v = 3.1, bray = beat(cyc, cyc - walk - 0.8, 'pp_sea_bray', 1.1);
      return {
        radius: 40,
        draw: function (pen, t, ctx) {
          var n = Math.floor(t / cyc), u = t - n * cyc, halt = u > walk, s = (n * walk + Math.min(u, walk)) * v, self = this;
          bray(t, ctx, go.at(s).p);
          for (var k = 0; k < 3; k++) {
            var q = go.at(s - k * 9.4), y = mix(spec.hi, spec.lo, ease((q.p[2] - spec.step_p[2] + 0.9) / 1.8)), f = frame([q.p[0], y, q.p[2]], q.yaw, 1);
            pen.blocks = true; var seat = donkey(pen, f, s, t, k, halt); pen.blocks = false;
            if (k !== 2) PR.person(pen, frame(seat, q.yaw, 1), Mq.merge({ sit: 'astride', seat: -0.15, scale: 0.72, hat: k ? 'sunhat' : 'cap', hatColour: k ? '#ffe9a0' : RED, bob: sin(s * 1.7) * 0.05 }, halt ? Mq.wave(t, k ? 1 : -1) : { aimL: [0.4, 0.9, 1.5], aimR: [-0.4, 0.9, 1.5] }));
          }
          // whoever is meant to be leading them
          var m = go.at(s + 5.2), my = mix(spec.hi, spec.lo, ease((m.p[2] - spec.step_p[2] + 0.9) / 1.8));
          who(pen, [m.p[0], my, m.p[2]], halt ? m.yaw + PI : m.yaw, Mq.merge(halt ? Mq.talk(t, 3) : PR.stride(s, 0.4), { hat: 'boater', kit: [{ k: 'neckerchief', c: RED }] }));
        }
      };
    });

    /* Punch and Judy.  That is the way he does it. */
    Rigs.register('sea_punch', function (spec) {
      var p = spec.p, cyc = 24, squeak = beat(6, 2, 'pp_sea_punch', 0.8), bonk = [0, 1, 2].map(function (i) { return beat(cyc, cyc - 6.6 - i * 0.9, 'pp_sea_bonk', 1); });
      var puppet = function (pen, f, c, hat, o) {
        pen.part(f, 'cone', [0, 0.9, 0], [1.7, 2.4, 1.3], c); pen.part(f, 'sph', [0, 2.2, 0], [1.1, 1.15, 1.05], '#ffd0a8'); pen.part(f, 'cone', [0, 2.15, 0.62], [0.3, 0.6, 0.3], '#ff8a6a', { rx: PI / 2 });
        pen.part(f, 'sph', [0.24, 2.4, 0.46], [0.18, 0.18, 0.12], '#14141a'); pen.part(f, 'sph', [-0.24, 2.4, 0.46], [0.18, 0.18, 0.12], '#14141a');
        if (hat === 'punch') { pen.part(f, 'cone', [0, 3.1, -0.15], [1.0, 1.3, 1.0], YELLOW, { rx: -0.3 }); pen.part(f, 'sph', [0, 3.72, -0.36], [0.3, 0.3, 0.3], WHITE); }
        else { pen.part(f, 'sph', [0, 2.5, -0.16], [1.36, 1.2, 1.1], WHITE); pen.part(f, 'sph', [0, 2.2, 0.06], [1.12, 1.16, 1.0], '#ffd0a8'); }
        pen.rod(point(f, [0.6, 1.3, 0.2]), point(f, [1.3 + (o.reach || 0), 1.5 + (o.up || 0), 0.5]), 0.34, c); pen.rod(point(f, [-0.6, 1.3, 0.2]), point(f, [-1.3, 1.3, 0.5]), 0.34, c);
      };
      return {
        radius: 46,
        draw: function (pen, t, ctx) {
          var u = mod(t, cyc), y = p[1], z = p[2];
          if (close(ctx, p, 60)) { squeak(t, ctx, p); bonk.forEach(function (b) { b(t, ctx, p); }); }
          var up = function (a, b) { return ease((u - a) / 0.5) * (1 - ease((u - b) / 0.5)); };
          var ph = up(0.3, 21.6), jh = up(1.2, 9.6), ch = up(10.8, 18.6), hit = u > 6 && u < 9 ? Math.max(0, sin((u - 6) / 0.9 * TAU)) : 0;
          var px = -1.2 + (u > 11 && u < 18 ? sin(u * 2.2) * 1.0 : 0) + sin(t * 2.4) * 0.1;
          if (ph > 0.02) { var f = child(frame([p[0] + px, y - 3.6 + ph * 3.3 + Math.abs(sin(t * 5)) * 0.14, z], 0, 1), [0, 0, 0], 0, sin(t * 3) * 0.3, sin(t * 4.2) * 0.12); puppet(pen, f, RED, 'punch', { up: hit * 1.2 - 0.3 }); pen.rod(point(f, [1.2, 1.3 + hit * 1.2, 0.5]), point(f, [1.9 + hit * 0.4, 3.2 - hit * 1.7, 0.5]), 0.24, '#c89a5a'); }
          if (jh > 0.02) puppet(pen, child(frame([p[0] + 1.3, y - 3.6 + jh * 3.3 - hit * 0.9 + Math.abs(sin(t * 4 + 1)) * 0.12, z], 0, 1), [0, 0, 0], 0, sin(t * 2.6) * 0.3, hit * -0.3), '#7ab0f0', 'judy', {});
          if (ch > 0.02) {                                 // the crocodile, and what the crocodile has got
            var c = child(frame([p[0] + 1.5 - sin(u * 2.2) * 0.9, y - 2.6 + ch * 3.2, z + 0.1], -PI / 2, 1), [0, 0, 0], sin(t * 6) * 0.06, 0, 0), jaw = 0.18 + Math.max(0, sin(t * 7)) * 0.34;
            pen.blocks = true; pen.part(c, 'box', [0, 0.2, -1.0], [1.0, 1.0, 1.6], '#3aa04a'); pen.part(c, 'box', [0, 0.55, 0.5], [0.9, 0.34, 2.0], '#46b456', { rx: -jaw }); pen.part(c, 'box', [0, 0.05, 0.5], [0.8, 0.28, 1.9], '#46b456', { rx: jaw * 0.4 });
            for (var k = 0; k < 4; k++) { pen.part(c, 'box', [0.34, 0.34 + k * 0.1, 0.1 + k * 0.4], [0.1, 0.18, 0.14], WHITE); pen.part(c, 'box', [-0.34, 0.34 + k * 0.1, 0.1 + k * 0.4], [0.1, 0.18, 0.14], WHITE); }
            pen.part(c, 'box', [0.3, 0.92, -0.4], [0.3, 0.3, 0.3], WHITE); pen.part(c, 'box', [-0.3, 0.92, -0.4], [0.3, 0.3, 0.3], WHITE); pen.part(c, 'box', [0.3, 0.94, -0.24], [0.14, 0.18, 0.04], '#14141a'); pen.part(c, 'box', [-0.3, 0.94, -0.24], [0.14, 0.18, 0.04], '#14141a'); pen.blocks = false;
            for (k = 0; k < 5; k++) pen.part(c, 'capsule', [0, -0.2 - k * 0.42 + sin(t * 5 - k) * 0.1, 1.3 + sin(t * 5 - k * 0.7) * 0.2], [0.3, 0.5, 0.3], '#e8785a');
          }
          // the house is full: three benches of them
          spec.seat_path.forEach(function (q, i) {
            var joy = hit > 0.2 || (u > 20.6 && u < 22.6), sd = i * 1.7;
            who(pen, q, PI + sin(i * 9) * 0.1, Mq.merge(Mq.idle(t, sd), joy ? (i % 2 ? Mq.clap(t, sd) : { la: -2.6 + sin(t * 9 + i) * 0.3, ra: -2.6 - sin(t * 9 + i) * 0.3 }) : { aimL: [0.5, 0.4, 1.2], aimR: [-0.5, 0.4, 1.2] },
              PR.seated(spec.seat || 1.5, { scale: i % 3 ? 0.76 : 1, hat: ['sunhat', 'cap', 'bucket', null, 'boater'][i % 5], hatColour: ['#ffe9a0', RED, TURQ, WHITE, null][i % 5] || undefined })));
          });
        }
      };
    });

    /* Crabs.  They have somewhere to be, and it is always to the side. */
    Rigs.register('sea_crabs', function (spec) {
      var r = spec.in_rect, n = spec.n || 4;
      return {
        radius: 40, blocks: true,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var T = 3.4 + hash(i) * 2, c = Math.floor(t / T + hash(i * 5)), u = mod(t / T + hash(i * 5), 1);
            var spot = function (k) { return [mix(r[0], r[1], hash(k * 3.1 + i * 17)), mix(r[2], r[3], hash(k * 7.7 + i * 29))]; };
            var a = spot(c), b = spot(c + 1), k = ease(u / 0.42), x = mix(a[0], b[0], k), z = mix(a[1], b[1], k), run = u < 0.42;
            var f = frame([x, spec.p[1] + (run ? Math.abs(sin(t * 24)) * 0.1 : 0), z], Math.atan2(b[0] - a[0], b[1] - a[1]) + PI / 2, 0.8), col = ['#f0603a', '#e8783a', '#d84a4a'][i % 3];
            if (pen.away(f.p) > 90) continue;
            pen.part(f, 'box', [0, 0.62, 0], [1.9, 0.7, 1.2], col); pen.part(f, 'box', [0, 0.98, -0.05], [1.5, 0.2, 0.9], '#ff8a5a');
            for (var s = -1; s < 2; s += 2) {
              for (var l = 0; l < 3; l++) pen.part(f, 'box', [s * 1.2, 0.34, -0.4 + l * 0.4], [0.9, 0.16, 0.16], col, { rz: s * (-0.5 + (run ? sin(t * 26 + l * 2 + s) * 0.34 : 0)) });
              var snap = Math.max(0, sin(t * 3 + i * 2 + s)) > 0.8 ? 0.3 : 0.06, cl = child(f, [s * 1.05, 0.95 + (run ? 0 : 0.3), 0.75], 0, 0, s * 0.3);
              pen.part(cl, 'box', [0, 0, 0], [0.5, 0.5, 0.6], col); pen.part(cl, 'box', [0.14, 0.1, 0.5], [0.18, 0.3, 0.5], col, { ry: snap }); pen.part(cl, 'box', [-0.14, 0.1, 0.5], [0.18, 0.3, 0.5], col, { ry: -snap });
              pen.part(f, 'box', [s * 0.36, 1.24, 0.5], [0.12, 0.4, 0.12], col); pen.part(f, 'box', [s * 0.36, 1.5, 0.52], [0.24, 0.24, 0.24], '#14141a');
            }
          }
        }
      };
    });

    /* Somebody is under there.  They have been under there since lunch. */
    Rigs.register('sea_buried', function (spec) {
      return {
        radius: 20,
        draw: function (pen, t, ctx) {
          var p = spec.p, near = close(ctx, p, 14), f = frame(p, near ? clamp(PR.wrap(Math.atan2(near.pos[0] - p[0], near.pos[2] - p[2]) - PI), -0.9, 0.9) + PI : PI, 1);
          var h = child(f, [0, 0.7, 0], -0.5, 0, sin(t * 0.7) * 0.08);
          pen.part(h, 'rhead', [0, 0, 0], [1.46, 1.28, 1.4], Mq.SKIN); pen.part(h, 'box', [0.34, 0.14, 0.72], [0.56, 0.34, 0.08], '#14141a'); pen.part(h, 'box', [-0.34, 0.14, 0.72], [0.56, 0.34, 0.08], '#14141a'); pen.part(h, 'box', [0, 0.2, 0.74], [0.3, 0.1, 0.06], '#14141a');
          pen.part(h, 'rbox', [0, 0.66, 0], [1.56, 0.24, 1.5], WHITE); [[1, 1], [1, -1], [-1, 1], [-1, -1]].forEach(function (k) { pen.part(h, 'sph', [k[0] * 0.78, 0.66, k[1] * 0.75], [0.34, 0.34, 0.34], WHITE); });
          for (var s = -1; s < 2; s += 2) for (var k = 0; k < 4; k++) pen.part(frame(spec.toes_p, 0, 1), 'capsule', [s * 1.0 + (k - 1.5) * 0.28, 0.9 + (near ? Math.abs(sin(t * 8 + k)) * 0.16 : 0), 0.2], [0.26, 0.5 - k * 0.04, 0.26], Mq.SKIN, { rx: 0.2 + (near ? sin(t * 9 + k + s) * 0.34 : 0) });
        }
      };
    });

    /* It is made of sand.  It has been made of sand all day.  (It only
       looks when you do not.) */
    Rigs.register('sea_kraken', function (spec) {
      var open = 0;
      return {
        radius: 30, blocks: true,
        update: function (dt, t, ctx) {
          var v = ctx && ctx.viewer ? ctx.viewer() : null, want = 0;
          if (v) {
            var d = [spec.p[0] - v.eye[0], spec.p[1] - v.eye[1], spec.p[2] - v.eye[2]], L = Math.hypot(d[0], d[1], d[2]) || 1, dot = (d[0] * v.dir[0] + d[1] * v.dir[1] + d[2] * v.dir[2]) / L;
            want = L < 90 && dot < 0.94 && dot > 0.1 ? 1 : 0;
          } else want = mod(t, 9) > 6 ? 1 : 0;
          open = Rigs.approach(open, want, want ? 1.6 : 16, Math.min(dt, 0.1));
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          for (var s = -1; s < 2; s += 2) {
            pen.part(f, 'box', [s * 1.45, 0, 0], [1.7, 1.5, 0.5], '#e6a94a');
            if (open > 0.05) { pen.part(f, 'box', [s * 1.45, 0, 0.27], [1.3, 1.1 * open, 0.1], '#ffe85a', { m: 'neon' }); pen.part(f, 'box', [s * 1.45 + sin(t * 0.8) * 0.2, 0, 0.34], [0.26, 1.0 * open, 0.08], '#1a1020'); }
            else pen.part(f, 'box', [s * 1.45, -0.1, 0.27], [1.2, 0.1, 0.06], '#b87a2a');
          }
        }
      };
    });

    /* Somebody and a deckchair.  The deckchair wins: it always has. */
    Rigs.register('sea_deckchair', function (spec) {
      var cyc = 18, snap = beat(cyc, cyc - 8.6, 'pp_sea_snap', 1);
      return {
        radius: 24,
        draw: function (pen, t, ctx) {
          var u = mod(t, cyc), p = spec.p, f = frame(p, spec.yaw || 0, 1);
          snap(t, ctx, p);
          var open = u < 4 ? 0.25 + Math.abs(sin(t * 3.1)) * 0.5 * (u / 4) : (u < 8.6 ? 1 : Math.max(0, 1 - (u - 8.6) * 7)), a = open * 0.62;
          var c = child(f, [0, 0.1 + open * 1.2, 0], 0, 0, 0);
          for (var s = -1; s < 2; s += 2) { pen.part(c, 'box', [s * 1.35, 0.3, 0], [0.22, 0.24, 5.0], '#d8a868', { rx: -a }); pen.part(c, 'box', [s * 1.15, 0.1, 0], [0.22, 0.24, 4.2], '#c8985a', { rx: a * 0.9 }); }
          for (var k = 0; k < 4; k++) { var z = -1.8 + k * 1.1; pen.part(c, 'box', [0, 0.2 - z * sin(a) * 0.9 + 0.1 - open * (1.5 - Math.abs(k - 1.5)) * 0.24, z * cos(a)], [2.3, 0.1, 1.16], k % 2 ? WHITE : RED, { rx: -a }); }
          var pose, at, yaw = spec.yaw || 0;
          if (u < 4) { at = point(f, [0, 0, 3.2]); yaw += PI; pose = Mq.merge(Mq.idle(t, 1), { lean: 0.5, aimL: [0.8, 0.4 + sin(t * 3.1) * 0.4, 1.7], aimR: [-0.8, 0.4 - sin(t * 3.1) * 0.4, 1.7] }); }
          else if (u < 6) { at = point(f, [0, 0, 3.4]); yaw += PI; pose = Mq.merge(Mq.idle(t, 1), { aimL: [1.3, 0.2, 0.3], aimR: [-1.3, 0.2, 0.3], lean: -0.1 }); }
          else if (u < 8.6) { at = point(f, [0, 0, mix(3.0, 0.9, ease((u - 6) / 1.2))]); pose = Mq.merge(Mq.idle(t, 1), PR.seated(1.3, { sitK: ease((u - 6.4) / 1.2), lean: -0.34 * ease((u - 7) / 1), la: -0.5, ra: -0.5 })); }
          else if (u < 14) { at = point(f, [0, 0.2, 0.9]); pose = Mq.merge({ sit: 'ground', lean: u < 9.6 ? 0.5 : -0.1, la: u < 9.6 ? -2.4 : -0.3, ra: u < 9.6 ? -2.4 : -0.3, lx: 0.5, rx: 0.5, ll: u < 9.4 ? -0.9 : 0, rl: u < 9.4 ? -1.1 : 0, turn: sin(t * 1.4) * 0.5 }); }
          else { at = point(f, [0, 0, mix(0.9, 3.2, ease((u - 14) / 2))]); yaw += PI * ease((u - 15.4) / 1.6); pose = Mq.merge(Mq.idle(t, 1), { sit: 'ground', sitK: 1 - ease((u - 14) / 1.4), aimR: [-0.3, 2.9, 0.4] }); }
          who(pen, at, yaw, Mq.merge(pose, { hat: 'boater', kit: [{ k: 'neckerchief', c: TURQ }] }));
        }
      };
    });

    /* The water's full of people, in a manner of speaking. */
    Rigs.register('sea_bathers', function (spec) {
      var c = spec.p, splash = function (pen, p, k) { for (var i = 0; i < 8; i++) { var a = i * 0.785, r = k * 2.6; pen.part(frame([p[0] + cos(a) * r, p[1] + Math.max(0, sin(k * PI)) * 2.2, p[2] + sin(a) * r], a, 1), 'box', [0, 0, 0], [0.4, 0.6, 0.4], '#ffffff', { a: 0.9 * (1 - k) }); } };
      return {
        radius: 130,
        draw: function (pen, t) {
          for (var i = 0; i < 3; i++) {                     // lengths
            var w = 0.11 + i * 0.02, ph = t * w + i * 2.1, x = c[0] + sin(ph) * (34 - i * 6) + (i - 1) * 24, z = c[2] + 6 + i * 11, yaw = cos(ph) > 0 ? PI / 2 : -PI / 2, k = t * 4 + i;
            if (pen.away([x, 0, z]) > 180) continue;
            var f = child(frame([x, -0.5, z], yaw, 1), [0, 0, -2.4], PI / 2 - 0.12, 0, sin(k) * 0.2);
            PR.person(pen, f, { la: -k % TAU, ra: -(k + PI) % TAU, ll: sin(k * 3) * 0.3, rl: -sin(k * 3) * 0.3, nod: -0.5, turn: sin(k) * 0.6, hat: 'swimcap', hatColour: [RED, YELLOW, TURQ][i] });
            for (var q = 0; q < 3; q++) { var l = mod(t * 1.6 + q / 3, 1); pen.part(frame([x - sin(yaw) * (3 + l * 3), -0.24, z], 0, 1), 'box', [0, 0, 0], [0.7 + l * 1.4, 0.06, 0.7 + l * 1.4], '#ffffff', { a: 0.6 * (1 - l) }); }
          }
          for (i = 0; i < 3; i++) {                         // going round and round
            var at = spec.ring_path[i], y = -0.14 + sin(t * 1.1 + i * 2) * 0.14, g = child(frame([at[0] + wander(t * 0.3, i) * 2, y, at[2] + wander(t * 0.3, i + 5) * 2], t * 0.24 + i, 1), [0, 0, 0], sin(t + i) * 0.05, 0, cos(t * 0.9 + i) * 0.05);
            pen.part(g, 'torus', [0, 0.1, 0], [4.6, 3.2, 4.6], [PINK, YELLOW, RED][i]); for (q = 0; q < 4; q++) { var an = q * PI / 2; pen.part(g, 'box', [cos(an) * 1.9, 0.12, sin(an) * 1.9], [0.86, 0.9, 0.5], WHITE, { ry: -an }); }
            PR.person(pen, child(g, [0, -0.5, -0.5], 0, 0, 0), Mq.merge({ sit: 'ground', lean: -0.3, lx: 0.9, rx: 0.9, la: -0.4, ra: -0.4, hat: i === 1 ? 'sunhat' : null, kit: ['sunnies'] }, i === 2 ? Mq.wave(t, 1) : {}));
          }
          // the raft: a run-up, a shout, a splash, and back round to the ladder
          var r = spec.raft_p, T = 11, u = mod(t, T), yaw2 = PI / 2, p2, pose;
          if (u < 1.1) { p2 = [r[0] - 5 + u * 9, r[1], r[2]]; pose = Mq.run(u * 15, 0.9); }
          else if (u < 2.1) { var v = u - 1.1; p2 = [r[0] + 5 + v * 9, r[1] + v * 9 - v * v * 12, r[2]]; pose = { la: -3, ra: -3, lx: 0.3, rx: 0.3, ll: -1.3, rl: -1.3, lk: 1.4, rk: 1.4 }; }
          else if (u < 2.9) { splash(pen, [r[0] + 14, -0.2, r[2]], (u - 2.1) / 0.8); p2 = null; }
          else if (u < 9.4) { var b = (u - 2.9) / 6.5, ang = b * PI; p2 = [r[0] + cos(ang) * 12 + 1, -0.5, r[2] + sin(ang) * 11]; yaw2 = Math.atan2(-sin(ang), cos(ang)); pose = null; }
          else { p2 = [r[0] - 9 + (u - 9.4) * 2.6, mix(-2.6, r[1], ease((u - 9.4) / 1)), r[2]]; pose = PR.stride(u * 5, 0.4); }
          if (p2 && pose) who(pen, p2, yaw2, Mq.merge(pose, { hat: 'swimcap', hatColour: '#2f7ae0' }));
          else if (p2) { var k2 = t * 4; PR.person(pen, child(frame(p2, yaw2, 1), [0, 0, -2.4], PI / 2 - 0.12, 0, sin(k2) * 0.2), { la: -k2 % TAU, ra: -(k2 + PI) % TAU, ll: sin(k2 * 3) * 0.3, rl: -sin(k2 * 3) * 0.3, nod: -0.5, hat: 'swimcap', hatColour: '#2f7ae0' }); }
          who(pen, [r[0] + 3, r[1], r[2] - 2.2], -0.5, { sit: 'ground', lean: -0.5, la: 0.5, ra: 0.5, hat: 'sunhat', kit: ['sunnies'] });
          // the lifeguard, who has seen worse
          var g2 = spec.guard_p; who(pen, g2, sin(t * 0.25) * 0.4, Mq.merge(Mq.idle(t, 4), PR.seated(0, { hat: 'peaked', hatColour: RED, kit: ['sunnies', { k: 'lanyard', c: YELLOW }] }), mod(t, 14) < 6 ? { holdL: 'binoculars', hold: 'binoculars', aimL: [0.5, 2.6, 1.3], aimR: [-0.5, 2.6, 1.3] } : { la: -0.7, ra: -0.7 }));
        }
      };
    });

    // -------------------------------------------------------------- the pier
    /* The sea-horses: eight of them, and whoever got on. */
    Rigs.register('sea_carousel', function (spec) {
      var cols = ['#ff8fb4', '#7cc8f4', '#ffd23c', '#a8e6c4', '#c8b0f0', '#ff9a6a', '#5ad0c8', '#fff0f4'], organ = beat(13, 0, 'pp_sea_organ', 1);
      var seahorse = function (pen, g, c, t, k) {
        pen.blocks = true;
        pen.part(g, 'box', [0, 2.0, 0], [1.2, 1.7, 1.5], c); pen.part(g, 'box', [0, 2.1, 0.62], [0.9, 1.3, 0.5], WHITE); pen.part(g, 'box', [0, 3.1, 0.3], [0.9, 1.0, 1.0], c);
        var h = child(g, [0, 3.7, 0.5], sin(t * 2 + k) * 0.06, 0, 0); pen.part(h, 'box', [0, 0.2, 0.1], [1.0, 1.0, 1.2], c); pen.part(h, 'box', [0, 0.06, 1.0], [0.5, 0.5, 1.0], c); pen.part(h, 'box', [0, 0.06, 1.5], [0.64, 0.6, 0.2], GOLD);
        pen.part(h, 'box', [0.52, 0.3, 0.3], [0.06, 0.3, 0.26], '#14141a'); pen.part(h, 'box', [-0.52, 0.3, 0.3], [0.06, 0.3, 0.26], '#14141a');
        for (var i = 0; i < 4; i++) pen.part(h, 'box', [0, 0.72 - i * 0.66, -0.5 - i * 0.12], [0.24, 0.5, 0.5], GOLD, { rx: PI / 4 });
        pen.part(g, 'box', [0, 2.9, -0.5], [1.34, 0.34, 1.0], RED); pen.part(g, 'box', [0, 2.2, -1.0], [0.2, 1.2, 0.8], GOLD, { rx: sin(t * 6 + k) * 0.14 });
        pen.part(g, 'box', [0, 0.95, -0.2], [0.9, 0.8, 1.0], c); pen.part(g, 'box', [0, 0.3, 0.05], [0.7, 0.7, 0.8], c); pen.part(g, 'box', [0, 0.06, 0.66], [0.56, 0.5, 0.7], c); pen.part(g, 'box', [0, 0.44, 0.9], [0.44, 0.44, 0.44], GOLD);
        pen.blocks = false;
      };
      return {
        radius: 40,
        draw: function (pen, t, ctx) {
          var p = spec.p, turn = t * 0.42; if (pen.away(p) < 70) organ(t, ctx, p);
          for (var k = 0; k < 8; k++) {
            var a = turn + k * PI / 4, r = 8.7, x = p[0] + sin(a) * r, z = p[2] + cos(a) * r, up = 1.7 + sin(t * 1.9 + k * 2.4) * 0.9, f = frame([x, p[1] + up, z], a + PI / 2, 1);
            pen.part(frame([x, p[1] + 4.9, z], 0, 1), 'cyl', [0, 0, 0], [0.3, 9.8, 0.3], GOLD, { m: 'metal' }); seahorse(pen, f, cols[k], t, k);
            if (k % 2 === 0) PR.person(pen, child(f, [0, 3.05, -0.5], 0, 0, 0), Mq.merge({ sit: 'astride', seat: -0.1, scale: k === 4 ? 1 : 0.76, hat: ['cap', 'sunhat', 'tophat', 'bucket'][k / 2], hatColour: [RED, '#ffe9a0', '#2a2a34', TURQ][k / 2] }, k === 6 ? Mq.cheer(t, k) : (k === 4 ? Mq.wave(t, -1) : { aimL: [0.3, 1.4, 1.5], aimR: [-0.3, 1.4, 1.5] }), { bob: 0 }));
          }
          for (k = 0; k < 12; k++) { var b = turn + k * TAU / 12 + 0.13; pen.part(frame([p[0] + sin(b) * 6.6, p[1] + 0.05, p[2] + cos(b) * 6.6], b, 1), 'box', [0, 0, 0], [0.7, 0.07, 6.4], k % 2 ? RED : TURQ); }
          for (k = 0; k < 16; k++) {                       // the rounding boards, mirrors and bulbs
            var c = turn + k * TAU / 16, g = frame([p[0] + sin(c) * 12.34, p[1] + 10.8, p[2] + cos(c) * 12.34], c, 1);
            pen.part(g, 'box', [0, 0, 0], [4.86, 2.1, 0.2], k % 2 ? '#fff4dc' : RED, k % 2 ? { dec: 'sea_mural' + (1 + (k >> 1) % 3) } : { dec: 'sea_rose' });
            pen.part(g, 'box', [2.4, 0, 0.12], [0.3, 2.3, 0.3], GOLD); pen.part(g, 'sph', [0, 1.3, 0.1], [0.5, 0.5, 0.5], mod(Math.floor(t * 6) + k, 4) < 2 ? '#fff6c0' : '#ff9a5a', { m: 'neon' });
            if (k % 2) pen.part(g, 'cone', [0, -1.5, 0], [0.9, 1.1, 0.3], GOLD, { rx: PI });
          }
        }
      };
    });

    /* Down the helter-skelter on a mat, round the back of it with the mat
       under an arm, in at the door, and up. */
    Rigs.register('sea_slide', function (spec) {
      var run = along(spec.slide_path), back = along(spec.back_path), down = 8.5, walk = back.total / 7.5, climb = 9, cyc = down + 1.6 + walk + climb;
      return {
        radius: 60,
        draw: function (pen, t) {
          for (var k = 0; k < 2; k++) {
            var u = mod(t + k * cyc / 2, cyc), hat = k ? { hat: 'boater' } : { hat: 'cap', hatColour: YELLOW }, mat = k ? '#2f7ae0' : RED;
            if (u < down) {
              var q = run.at(Math.pow(u / down, 1.25) * run.total), f = child(frame([q.p[0], q.p[1] + 0.34, q.p[2]], q.yaw, 1), [0, 0, 0], 0.17, 0, sin(t * 5) * 0.06);
              pen.part(f, 'box', [0, 0, 0.9], [2.2, 0.16, 4.4], mat); pen.part(f, 'box', [0, 0.34, 2.9], [2.2, 0.6, 0.16], mat);
              PR.person(pen, child(f, [0, 0.06, -0.2], 0, 0, 0), Mq.merge({ sit: 'ground', lean: -0.3, la: -2.7 + sin(t * 8) * 0.2, ra: -2.7 - sin(t * 8) * 0.2, lx: 0.4, rx: 0.4 }, hat));
            } else if (u < down + 1.6) {
              var e = back.at(0); who(pen, e.p, e.yaw, Mq.merge(Mq.cheer(t, k), hat));
            } else if (u < down + 1.6 + walk) {
              var s = (u - down - 1.6) * 7.5, g = back.at(s);
              who(pen, g.p, g.yaw, Mq.merge(PR.stride(s, 0.5), hat, { la: 0.1, lx: 0.3, holdL: function (pn, h) { pn.part(h, 'box', [0.1, 0.3, 0], [0.24, 2.2, 3.6], mat); } }));
            }
          }
        }
      };
    });

    /* The penny falls: a shelf that pushes, pennies that nearly go. */
    Rigs.register('sea_pennies', function (spec) {
      var clink = beat(4.4, hash(spec.p[2]) * 4, 'pp_sea_pennies', 0.6);
      return {
        radius: 8,
        draw: function (pen, t, ctx) {
          if (pen.away(spec.p) > 46) return;
          clink(t, ctx, spec.p);
          for (var s = -1; s < 2; s += 2) {
            var f = frame(spec.p, s > 0 ? 0 : PI, 1), push = sin(t * 1.5) * 0.34;
            pen.part(f, 'box', [0, 1.75, 1.36 + push], [8.0, 0.24, 1.3], '#c8ccd4', { m: 'metal' }); pen.part(f, 'box', [0, 0.6, 2.0], [8.0, 0.2, 1.9], '#8a4ad0');
            for (var k = 0; k < 22; k++) {
              var x = -3.7 + (k % 11) * 0.74 + hash(k) * 0.3, top = k < 11, edge = hash(k * 7) > 0.7;
              pen.part(f, 'cyl', [x, top ? 1.94 + (k % 3) * 0.07 : 0.76 + (k % 4) * 0.07, top ? 1.3 + push + hash(k * 3) * 0.6 : 2.0 + hash(k * 3) * 0.8 + (edge ? 0.1 : 0)], [0.62, 0.09, 0.62], k % 5 ? '#c87a3a' : '#e8c050', { m: 'metal', rx: !top && edge ? 0.2 + sin(t * 1.5) * 0.12 : 0 });
            }
            var d = mod(t / 2.2, 1); pen.part(f, 'cyl', [sin(Math.floor(t / 2.2) * 9) * 3, 3.9 - d * d * 2, 1.2], [0.62, 0.09, 0.62], '#c87a3a', { m: 'metal', rx: t * 6 });
            for (k = 0; k < 5; k++) pen.part(f, 'sph', [-3.2 + k * 1.6, 3.6, 1.06], [0.3, 0.3, 0.3], mod(Math.floor(t * 4) + k, 3) ? '#8a3a6a' : '#ffe86a', { m: 'neon' });
          }
        }
      };
    });

    /* Bulbs on a wire, chasing one another: along each pair of points. */
    Rigs.register('sea_bulbs', function (spec) {
      var a = spec.from_path, b = spec.to_path, cs = spec.colours || ['#ffe86a', '#ff6ad0', '#6affe8'];
      return {
        radius: 90,
        draw: function (pen, t) {
          for (var i = 0; i < a.length; i++) {
            var A = a[i], B = b[i], L = Math.hypot(B[0] - A[0], B[1] - A[1], B[2] - A[2]), n = Math.max(2, Math.round(L / (spec.gap || 1.5)));
            if (pen.away(A) > 200) continue;
            for (var k = 0; k <= n; k++) {
              var u = k / n, on = mod(k - Math.floor(t * 7), 4) < 2, sag = (spec.sag || 0) * 4 * u * (1 - u);
              pen.part(frame([mix(A[0], B[0], u), mix(A[1], B[1], u) - sag, mix(A[2], B[2], u)], 0, 1), 'sph', [0, 0, 0], on ? [0.5, 0.5, 0.5] : [0.4, 0.4, 0.4], on ? cs[k % cs.length] : '#8a6a5a', on ? { m: 'neon' } : null);
            }
          }
        }
      };
    });

    /* Bunting: a line from here to there, flags on it, a breeze. */
    Rigs.register('sea_bunting', function (spec) {
      var a = spec.from_path, b = spec.to_path, cs = [RED, WHITE, '#2f7ae0', YELLOW, TURQ, PINK];
      return {
        radius: spec.reach || 130,
        draw: function (pen, t) {
          for (var i = 0; i < a.length; i++) {
            var A = a[i], B = b[i], L = Math.hypot(B[0] - A[0], B[2] - A[2]), n = Math.max(3, Math.round(L / 1.9)), yaw = Math.atan2(B[0] - A[0], B[2] - A[2]) - PI / 2, sag = spec.sag === undefined ? L * 0.06 : spec.sag, last = A;
            if (pen.away([(A[0] + B[0]) / 2, A[1], (A[2] + B[2]) / 2]) > 150) continue;
            for (var k = 1; k <= n; k++) {
              var u = k / n, q = [mix(A[0], B[0], u), mix(A[1], B[1], u) - sag * 4 * u * (1 - u) + sin(t * 1.6 + u * 6 + i) * 0.1, mix(A[2], B[2], u)];
              pen.rod(last, q, 0.1, '#f4ead2', null, 'box');
              var f = child(frame([(last[0] + q[0]) / 2, (last[1] + q[1]) / 2, (last[2] + q[2]) / 2], yaw, 1), [0, 0, 0], sin(t * 3.1 + k * 0.9 + i * 2) * 0.34 + 0.1, 0, 0);
              pen.part(f, 'cone', [0, -0.72, 0], [1.3, 1.5, 0.1], cs[(k + i) % 6], { rx: PI });
              last = q;
            }
          }
        }
      };
    });

    /* What gets out, in the ghost train. */
    Rigs.register('sea_ghosts', function (spec) {
      var r = spec.in_rect, y = spec.p[1], moan = beat(17, 4, 'pp_sea_ghost', 1);
      return {
        radius: 30,
        draw: function (pen, t, ctx) {
          if (pen.away(spec.p) > 60) return;
          moan(t, ctx, spec.p);
          pen.blocks = true;
          for (var i = 0; i < 2; i++) {                     // somebody's supper
            var u = t * 0.16 + i * 0.5, a = u * TAU, x = mix(r[0], r[1], 0.5 + sin(a) * 0.36), z = mix(r[2], r[3], 0.5 + cos(a * 0.5 + i) * 0.42), f = frame([x, y + 7.2 + sin(t * 1.3 + i * 2) * 0.9, z], Math.atan2(cos(a) * 0.36 * (r[1] - r[0]), -sin(a * 0.5 + i) * 0.21 * (r[3] - r[2])), 1.2), g = { m: 'neon', a: 0.5 + sin(t * 2 + i) * 0.16 }, c = i ? '#b8a8ff' : '#9affd0', w = sin(t * 5 + i) * 0.3;
            pen.part(f, 'box', [0, 0, 0], [0.3, 0.3, 4.4], c, g); for (var k = 0; k < 6; k++) pen.part(f, 'box', [sin(t * 5 + k) * 0.06, 0, 1.3 - k * 0.55], [0.2, 2.2 - Math.abs(k - 1.5) * 0.3, 0.2], c, g);
            pen.part(f, 'box', [0, 0.1, 2.6], [0.9, 1.5, 1.3], c, g); pen.part(f, 'box', [0.48, 0.34, 2.8], [0.06, 0.5, 0.5], '#1a1030'); pen.part(f, 'box', [-0.48, 0.34, 2.8], [0.06, 0.5, 0.5], '#1a1030'); pen.part(f, 'box', [0, -0.5 - Math.max(0, w), 2.9], [0.7, 0.2, 1.1], c, g);
            pen.part(child(f, [0, 0, -2.2], 0, w, 0), 'box', [0, 0, -0.5], [0.16, 2.0, 1.0], c, g);
          }
          // the large thing in the second bay: asleep, until you stand next to it
          var b = spec.beast_p, near = close(ctx, b, 9), br = 1 + sin(t * 1.1) * 0.05;
          for (var s = -1; s < 2; s += 2) pen.part(frame([b[0], b[1] + 0.3, b[2] + s * 1.2], 0, 1), 'box', [0, 0, 0], [0.16, near ? 1.5 : 0.18, 1.1], '#ffe85a', { m: 'neon' });
          if (near) for (s = -1; s < 2; s += 2) pen.part(frame([b[0] + 0.1, b[1] + 0.3, b[2] + s * 1.2 + clamp((near.pos[2] - b[2]) * 0.1, -0.3, 0.3)], 0, 1), 'box', [0, 0, 0], [0.16, 0.9, 0.36], '#1a1030');
          else for (k = 0; k < 3; k++) { var l = mod(t * 0.3 + k / 3, 1); pen.part(frame([b[0] + 0.6 + l * 1.5, b[1] + 2.4 + l * 3, b[2] + sin(l * 6) * 0.5], 0.3, 1), 'box', [0, 0, 0], [0.1, 0.3 + l * 0.7, 0.3 + l * 0.7], '#c8b0ff', { m: 'neon', a: 1 - l }); }
          pen.part(frame([b[0] - 1.2, b[1] - 3.4, b[2]], 0, 1), 'box', [0, 0, 0], [4.4 * br, 0.1, 7.2 * br], '#6a2ab0');
          // a deckchair, unfolding itself
          var d = spec.chair_p, o = 0.4 + sin(t * 0.8) * 0.35, h = frame([d[0], d[1] + 2.2 + sin(t * 0.9) * 0.6, d[2]], t * 0.4, 1);
          for (s = -1; s < 2; s += 2) { pen.part(h, 'box', [s * 1.2, 0, 0], [0.2, 0.2, 4], '#ff9ad8', { rx: -o, m: 'neon', a: 0.55 }); pen.part(h, 'box', [s * 1.0, 0, 0], [0.2, 0.2, 3.4], '#ff9ad8', { rx: o, m: 'neon', a: 0.55 }); }
          for (k = 0; k < 4; k++) pen.part(h, 'box', [0, -(-1.5 + k) * sin(-o), (-1.5 + k) * cos(o)], [2, 0.08, 0.9], k % 2 ? '#ffffff' : '#ff6ab8', { rx: -o, m: 'neon', a: 0.4 });
          pen.blocks = false;
        }
      };
    });

    /* The End of the Pier Show.  It is always the same one. */
    Rigs.register('sea_show', function (spec) {
      var cyc = 15, tish = beat(cyc, cyc - 9.4, 'pp_sea_rimshot', 1);
      return {
        radius: 40,
        draw: function (pen, t, ctx) {
          var p = spec.p, u = mod(t, cyc), x = p[0] + PR.swayed(1, 0.4, 0) + sin(t * 0.42) * 3.4, joke = u < 9, face = PI + sin(t * 0.3) * 0.4;
          if (pen.away(p) > 90) return;
          tish(t, ctx, p);
          who(pen, [x, p[1], p[2]], face, Mq.merge(joke ? Mq.talk(t, 2) : (u < 12 ? { lean: 0.9 * ease((u - 9.4) / 0.5) * (1 - ease((u - 11.2) / 0.6)), la: -0.3, ra: 0.3 } : Mq.wave(t, -1)), { hat: 'boater', wear: [{ k: 'bowtie', c: RED }], kit: [{ k: 'vest', c: '#ffd23c' }], hold: joke ? 'baton' : null }));
          pen.part(frame([x, p[1] + 0.06, p[2]], 0, 1), 'cyl', [0, 0, 0], [6, 0.04, 6], '#fff6c8', { m: 'neon', a: 0.35 });
          var from = spec.spot_p, to = [x, p[1], p[2]]; pen.rod(from, to, 1.9, '#fff6c8', { m: 'neon', a: 0.1 });
          // the swags, and three people who have been coming since 1952
          for (var s = -1; s < 2; s += 2) for (var k = 0; k < 4; k++) pen.part(frame([p[0] + s * (8.6 - k * 1.25), p[1] + 9.2 - k * 0.1, p[2] - 1.5], 0, 1), 'box', [0, 0, 0], [1.3, 2.6 + k * 0.5 - Math.abs(k - 1.5) * 0.4, 0.5 + (k % 2) * 0.2], k % 2 ? '#c8283a' : '#a81e30', { rz: s * (0.1 + sin(t * 0.8 + k) * 0.02) });
          spec.seat_path.forEach(function (q, i) {
            var laugh = u > 9.2 && u < 12.4;
            who(pen, q, 0, Mq.merge(Mq.idle(t, i), i === 1 ? { nod: 0.5 + sin(t * 0.9) * 0.06, lean: 0.1 } : (laugh ? Mq.clap(t, i) : {}), PR.seated(1.5, { hat: ['sunhat', 'flatcap', 'bowler'][i % 3], hatColour: i ? undefined : '#ffd8e8' })));
            if (i === 1) for (var z = 0; z < 2; z++) { var l = mod(t * 0.4 + z / 2, 1); pen.part(frame([q[0] + 1 + l, q[1] + 5 + l * 2, q[2]], 0, 1), 'box', [0, 0, 0], [0.3 + l * 0.4, 0.3 + l * 0.4, 0.08], '#ffffff', { a: 1 - l }); }
          });
        }
      };
    });

    /* People with rods, at the end of it.  Now and then there is a boot. */
    Rigs.register('sea_anglers', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          spec.at_path.forEach(function (q, i) {
            if (pen.away(q) > 120) return;
            var u = mod(t + i * 7.7, 21), bite = u > 14 && u < 17.5, k = bite ? ease((u - 14) / 1) * (1 - ease((u - 16.8) / 0.7)) : 0, yaw = (spec.yaws || [])[i] || 0, f = frame(q, yaw, 1);
            var pose = Mq.merge(Mq.idle(t, i), { aimL: [0.2, 1.3 + k * 0.8, 1.6], aimR: [-0.4, 0.9 + k * 0.5, 1.2], lean: -0.1 - k * 0.24, hat: ['bucket', 'flatcap', 'sunhat', 'beanie'][i % 4], hatColour: [TURQ, undefined, '#ffe9a0', RED][i % 4] });
            who(pen, q, yaw, pose);
            var a = point(f, [0, 2.9 + k * 0.5, 1.5]), b = point(f, [0, 6.0 + k * 3, 6.6 - k]), c = point(f, [sin(t * 0.7 + i) * 0.6, bite ? -0.3 + k * 9 : -0.3, 9.4 - k * 3]);
            pen.rod(a, b, 0.14, '#8a5a34'); pen.rod(b, c, 0.04, '#ffffff');
            if (bite) { pen.blocks = true; pen.part(frame(c, t * 3, 1), 'box', [0, -0.6, 0], [0.6, 1.3, 0.6], '#5a3a24'); pen.part(frame(c, t * 3, 1), 'box', [0, -1.1, 0.4], [0.6, 0.5, 1.2], '#5a3a24'); pen.blocks = false; }
            else { pen.part(frame(c, 0, 1), 'sph', [0, 0.1 + sin(t * 2.2 + i) * 0.1, 0], [0.5, 0.6, 0.5], RED); }
          });
        }
      };
    });

    // ------------------------------------------------- the front and the town
    /* Mr Drippy: the cone goes round, the queue goes nowhere, one of them
       has just been given the wrong thing. */
    Rigs.register('sea_drippy', function (spec) {
      var tune = beat(21, 3, 'pp_sea_van', 1);
      return {
        radius: 34,
        draw: function (pen, t, ctx) {
          var p = spec.p, f = frame(p, t * 0.9, 1);
          if (pen.away(p) < 90) tune(t, ctx, p);
          pen.part(f, 'cyl', [0, 0.3, 0], [2.4, 0.6, 2.4], PINK); pen.part(f, 'cone', [0, 2.5, 0], [3.2, 4.0, 3.2], '#e8a850', { rx: PI, dec: 'ea_wicker', dw: 1 }); pen.part(f, 'cyl', [0, 4.6, 0], [3.6, 0.9, 3.6], '#f0b860');
          [[3.6, 5.5], [3.0, 6.5], [2.2, 7.4], [1.3, 8.2]].forEach(function (s, i) { pen.part(f, 'sph', [sin(i * 2.1) * 0.16, s[1], cos(i * 2.1) * 0.16], [s[0], 1.5, s[0]], i % 2 ? '#fff4f8' : '#ffe4ee'); });
          pen.part(f, 'box', [1.0, 7.6, 0.2], [0.5, 3.2, 0.5], '#8a4a2a', { rz: -0.4 }); pen.part(f, 'sph', [0, 8.9, 0], [0.8, 0.8, 0.8], RED);
          // one drip, always the same one
          var d = mod(t / 5, 1); pen.part(frame([p[0] + 1.3, p[1] + (d < 0.6 ? 4.9 - d : 4.3 - (d - 0.6) * (d - 0.6) * 26), p[2] + 1.0], 0, 1), 'sph', [0, 0, 0], [0.3, 0.44 + (d < 0.6 ? d * 0.5 : 0), 0.3], '#fff4f8');
          var h = spec.hatch_p, give = mod(t, 9) < 2.6;
          who(pen, h, 0, Mq.merge(Mq.idle(t, 2), { lean: 0.34, hat: 'paper', kit: [{ k: 'apron', c: WHITE }] }, give ? { aimR: [-0.3, 1.5, 1.8], hold: coneProp } : Mq.talk(t, 2)));
          spec.queue_path.forEach(function (q, i) {
            var step = ease((mod(t, 9) - 7.8) / 1.2) * 0.3;
            who(pen, [q[0], q[1], q[2] - step], PI, Mq.merge(Mq.idle(t, i * 3 + 1), i === 0 ? (give ? { aimR: [-0.3, 1.9, 1.7] } : {}) : (i === 2 ? { aimL: [0.5, 2.9, 0.4] } : { aimL: [1.2, 0.3, 0.5] }), { scale: i === 1 ? 0.74 : 1, hat: ['sunhat', 'cap', 'boater', 'bucket'][i % 4], hatColour: ['#ffe9a0', RED, undefined, TURQ][i % 4], kit: i === 2 ? ['sunnies', { k: 'satchel', c: '#a87848' }] : [] }));
          });
        }
      };
    });
    var coneProp = function (pen, h) {
      pen.part(h, 'cone', [0, 0.1, 0], [0.5, 0.9, 0.5], '#e8a850', { rx: PI }); pen.part(h, 'sph', [0, 0.66, 0], [0.66, 0.6, 0.66], '#fff4f8'); pen.part(h, 'sph', [0, 1.0, 0], [0.44, 0.44, 0.44], '#ffe4ee');
    };
    var chipProp = function (pen, h) {
      pen.part(h, 'cone', [0, 0.1, 0], [0.9, 1.2, 0.9], WHITE, { rx: PI, dec: 'sea_red', dw: 1 });
      for (var i = 0; i < 5; i++) pen.part(h, 'box', [sin(i * 2.2) * 0.2, 0.86, cos(i * 2.2) * 0.2], [0.16, 0.7, 0.16], i % 2 ? '#ffcc48' : '#ffd868', { rz: sin(i * 2.2) * 0.3 });
    };

    /* The cliff railway: one goes up, one comes down; they wait if there is
       somebody on the line. */
    Rigs.register('sea_cliffrail', function (spec) {
      var a = spec.low_p, b = spec.high_p, gap = spec.gap, cyc = 44, u = null, ding = -99;
      var goal = function (t) { var k = mod(t, cyc); return k < 7 ? 0 : (k < 22 ? ease((k - 7) / 15) : (k < 29 ? 1 : 1 - ease((k - 29) / 15))); };
      var at = function (k, side) { return [a[0] + side * gap, mix(a[1], b[1], k), mix(a[2], b[2], k)]; };
      return {
        radius: 70, at: [a[0], (a[1] + b[1]) / 2, (a[2] + b[2]) / 2],
        update: function (dt, t, ctx) {
          var want = goal(t), busy = false;
          if (u === null || !ctx || !ctx.players) { u = want; return; }
          var dir = want > u ? 1 : -1, ps = ctx.players();
          if (Math.abs(want - u) > 0.002) for (var i = 0; i < ps.length && !busy; i++) for (var s = -1; s < 2; s += 2) {
            var c = at(s < 0 ? u : 1 - u, s), q = ps[i].pos; if (!q) continue;
            if (Math.abs(q[0] - c[0]) < 4.6 && Math.abs(q[2] - c[2]) < 7.5 && Math.abs(q[1] - c[1]) < 8) busy = true;
          }
          if (busy) { if (t - ding > 2.4) { ding = t; if (ctx.sound) ctx.sound('pp_sea_rail', at(u, -1), 1); } return; }
          var step = Math.min(Math.abs(want - u), dt * 0.16); u += dir * step;
        },
        draw: function (pen, t) {
          for (var s = -1; s < 2; s += 2) {
            var k = s < 0 ? u : 1 - u, p = at(k || 0, s), f = frame(p, 0, 1), c = s < 0 ? RED : '#2f7ae0';
            pen.part(f, 'wedge', [0, -0.2, 0], [5.6, 2.3, 5.4], '#3a4a54', { ry: PI });
            for (var w = 0; w < 4; w++) pen.part(f, 'cyl', [w % 2 ? 2.0 : -2.0, w < 2 ? -1.3 : 0.5, w < 2 ? 2.0 : -2.2], [0.9, 0.4, 0.9], '#2a2a30', { rz: PI / 2 });
            pen.part(f, 'box', [0, 1.05, 0], [6.2, 0.3, 5.8], '#c89a66');
            for (w = -1; w < 2; w += 2) { pen.part(f, 'box', [w * 3.0, 2.4, 0], [0.24, 2.4, 5.8], c); pen.part(f, 'box', [0, 2.4, w * 2.8], [6.0, 2.4, 0.24], c); pen.part(f, 'box', [w * 3.0, 3.7, 0], [0.34, 0.24, 5.9], GOLD); pen.part(f, 'box', [0, 3.7, w * 2.8], [6.1, 0.24, 0.34], GOLD); }
            for (w = 0; w < 4; w++) pen.part(f, 'box', [w % 2 ? 2.95 : -2.95, 5.2, w < 2 ? 2.75 : -2.75], [0.3, 3.0, 0.3], '#fff4dc');
            pen.part(f, 'box', [0, 6.8, 0], [7.0, 0.4, 6.6], '#fff4dc'); pen.part(f, 'box', [0, 7.15, 0], [5.6, 0.4, 5.2], c); pen.part(f, 'box', [0, 6.2, 2.95], [5, 0.9, 0.1], c, { dec: sign(s < 0 ? 'UP' : 'DOWN', s < 0 ? RED : '#2f7ae0', '#ffffff', 5.0) });
            pen.rod(point(f, [0, 0, -2.6]), [p[0], b[1] + 0.9, b[2] - 3], 0.14, '#4a4a50');
            who(pen, point(f, [-1.4, 1.2, 0.8]), sin(t * 0.3 + s) * 0.5, Mq.merge(Mq.idle(t, s * 3), { hat: 'peaked', hatColour: NAVY }, mod(t, 12) > 9 ? Mq.wave(t, 1) : {}));
            if (s > 0) who(pen, point(f, [1.4, 1.2, -0.4]), 0.3, Mq.merge(Mq.idle(t, 7), { hat: 'sunhat', scale: 0.8, aimL: [0.6, 1.2, 1.6] }));
          }
          pen.part(frame([a[0], b[1] + 0.9, b[2] - 3], 0, 1), 'cyl', [0, 0, 0], [3, 0.6, 3], '#4a4a50', { rz: PI / 2, rx: (u || 0) * 30, m: 'metal' });
        }
      };
    });

    /* The obstacles: sails, a spout, a mountain with a temper; two people
       who have been on the first green since ten o'clock. */
    Rigs.register('sea_golf', function (spec) {
      return {
        radius: 110,
        draw: function (pen, t) {
          var h = frame(spec.sails_p, 0, 1), turn = t * 0.7;
          pen.part(h, 'cyl', [0, 0, 0.3], [1.6, 1.4, 1.6], GOLD, { rx: PI / 2 });
          for (var k = 0; k < 4; k++) {
            var f = child(h, [0, 0, 0.9 + (k % 2) * 0.01], 0, 0, turn + k * PI / 2);
            pen.part(f, 'box', [0, 4.8, 0], [0.44, 9.4, 0.3], '#8a6240'); pen.part(f, 'box', [0.95, 5.4, 0.1], [1.7, 7.8, 0.1], k % 2 ? RED : WHITE); for (var r = 0; r < 4; r++) pen.part(f, 'box', [0.95, 2.3 + r * 2.05, 0.2], [1.8, 0.2, 0.1], '#8a6240');
          }
          // the whale, every so often
          var u = mod(t, 9), sp = spec.spout_p;
          if (u < 2.4) for (k = 0; k < 22; k++) { var l = mod(u * 1.2 + k / 22, 1), a = k * 2.4, v = 1.4 + (k % 3) * 0.9, on = ease(u * 3) * (1 - ease((u - 1.8) / 0.6)); pen.part(frame([sp[0] + cos(a) * v * l * 1.6, sp[1] + (9 * l - 9.6 * l * l) * 1.4, sp[2] + sin(a) * v * l * 1.6], a, 1), 'box', [0, 0, 0], [0.6, 0.8, 0.6], k % 2 ? '#dff8ff' : '#9ae0f4', { a: 0.85 * on }); }
          // the volcano
          var vp = spec.lava_p;
          for (k = 0; k < 5; k++) { var s = mod(t * 0.14 + k / 5, 1); PR.puff(pen, [vp[0] + sin(k * 4 + t * 0.2) * 1.2, vp[1] + 1 + s * 15, vp[2] + cos(k * 3) * 1.1], s, 2 + s * 4, '#6a5a5a', 0.5 * (1 - s)); }
          for (k = 0; k < 9; k++) { var z = mod(t * 0.55 + hash(k), 1), an = hash(k + Math.floor(t * 0.55 + hash(k))) * TAU; pen.part(frame([vp[0] + cos(an) * z * 6, vp[1] + 11 * z - 15 * z * z, vp[2] + sin(an) * z * 6], an, 1), 'box', [0, 0, 0], [0.7, 0.7, 0.7], k % 2 ? '#ffb03a' : '#ff5a2a', { m: 'neon' }); }
          pen.part(frame(vp, 0, 1), 'box', [0, 0.06, 0], [6.4, 0.1, 5.2], mod(t, 1.4) < 0.7 ? '#ffc04a' : '#ff9a3a', { m: 'neon', a: 0.6 + sin(t * 3) * 0.3 });
          // a putt: back, through, a long look, in
          spec.tee_path.forEach(function (q, i) {
            var c = 11, w = mod(t + i * 4.3, c), to = spec.cup_path[i], swing = w < 1.4 ? -ease(w / 1.4) * 0.5 : (w < 1.8 ? -0.5 + ease((w - 1.4) / 0.3) * 1.1 : 0.6 * (1 - ease((w - 3) / 1))), yaw = Math.atan2(to[0] - q[0], to[2] - q[2]);
            if (pen.away(q) < 130) {
              PR.person(pen, frame([q[0] + cos(yaw) * 1.9, q[1], q[2] - sin(yaw) * 1.9], yaw - PI / 2, 1), Mq.merge(Mq.idle(t, i), { lean: 0.34, nod: w < 2 ? 0.5 : 0, turn: w < 2 ? 0 : 1.1, hat: i ? 'visor' : 'flatcap', hatColour: i ? YELLOW : undefined, aimL: [0.25 - swing * 0.6, 0.15, 1.5], aimR: [-0.25 - swing * 0.6, 0.15, 1.5], hold: function (pn, hnd) { var g = child(hnd, [0, 0, 0], 0.5, 0, -swing); pn.part(g, 'box', [0, -1.3, 0], [0.12, 2.9, 0.12], '#c8ccd4', { m: 'metal' }); pn.part(g, 'box', [0.2, -2.7, 0], [0.7, 0.34, 0.24], '#4a4a50'); } }));
            }
            var g2 = clamp((w - 1.6) / 4.2, 0, 1), roll = 1 - Math.pow(1 - g2, 2), y = q[1] + 0.34 - (w > 6 ? ease((w - 6) * 3) * 0.5 : 0);
            pen.part(frame([mix(q[0], to[0], roll), y, mix(q[2], to[2], roll)], 0, 1), 'sph', [0, 0, 0], [0.6, 0.6, 0.6], i ? '#ffe86a' : WHITE);
          });
        }
      };
    });

    /* What lives in the aquarium.  Boxes: they are very old fish. */
    Rigs.register('sea_fish', function (spec) {
      var tanks = spec.tank_path, cs = [['#ff9a3a', WHITE], ['#ffd23c', '#2a2a4a'], ['#ff6a9a', '#ffd0e0'], ['#5ae0c0', '#1f7a8a'], ['#8a8aff', '#ffe86a'], ['#ff5a4a', '#fff0c8']];
      var fish = function (pen, f, c, k, t) {
        var w = sin(t * 8 + k) * 0.3;
        pen.part(f, 'box', [0, 0, 0.1], [0.34, 0.8, 1.3], c[0]); pen.part(f, 'box', [0, 0, 0.2], [0.36, 0.82, 0.24], c[1]); pen.part(f, 'box', [0, 0, 0.9], [0.3, 0.5, 0.4], c[0]); pen.part(child(f, [0, 0, -0.55], 0, w, 0), 'box', [0, 0, -0.34], [0.1, 0.9, 0.6], c[1]);
        pen.part(f, 'box', [0, 0.5, 0], [0.1, 0.34, 0.7], c[1]); pen.part(f, 'box', [0.19, 0.12, 0.8], [0.04, 0.18, 0.18], '#14141a'); pen.part(f, 'box', [-0.19, 0.12, 0.8], [0.04, 0.18, 0.18], '#14141a');
      };
      return {
        radius: 30, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 62) return;
          for (var i = 0; i < tanks.length; i++) {
            var q = tanks[i], half = spec.long[i], axis = spec.axes[i], n = Math.round(half / 1.5);
            for (var k = 0; k < n; k++) {
              var w = 0.3 + hash(i * 9 + k) * 0.25, ph = t * w + hash(k * 3 + i) * TAU, s = sin(ph) * (half - 1.4), y = q[1] + (hash(k * 7 + i) - 0.5) * 4 + sin(t * 1.1 + k) * 0.3, o = (hash(k * 5 + i) - 0.5) * 1.3, fw = cos(ph) > 0;
              fish(pen, frame(axis === 'z' ? [q[0] + o, y, q[2] + s] : [q[0] + s, y, q[2] + o], axis === 'z' ? (fw ? 0 : PI) : (fw ? PI / 2 : -PI / 2), 0.9 + hash(k + i * 3) * 0.5), cs[(i * 2 + k) % 6], k, t);
            }
          }
          // the one that is not a shark (the moustache is stuck on)
          var z = spec.shark_p, a = t * 0.5, x = z[0] + sin(a) * 2.6, f = frame([x, z[1] + sin(t) * 0.3, z[2]], cos(a) > 0 ? PI / 2 : -PI / 2, 1.1), g = '#8a9aaa';
          pen.part(f, 'box', [0, 0, 0], [0.9, 1.2, 3.0], g); pen.part(f, 'box', [0, -0.1, 1.9], [0.7, 0.9, 1.0], g); pen.part(f, 'box', [0, -0.44, 0.6], [0.8, 0.36, 2.8], WHITE); pen.part(f, 'wedge', [0, 1.0, -0.1], [0.2, 1.0, 1.0], g, { ry: 0 }); pen.part(child(f, [0, 0, -1.5], 0, sin(t * 5) * 0.34, 0), 'box', [0, 0.2, -0.6], [0.16, 1.7, 0.9], g);
          pen.part(f, 'box', [0.37, 0.2, 2.0], [0.04, 0.2, 0.2], '#14141a'); pen.part(f, 'box', [-0.37, 0.2, 2.0], [0.04, 0.2, 0.2], '#14141a'); pen.part(f, 'box', [0, -0.16, 2.44], [1.2, 0.26, 0.16], '#4a2a1a'); pen.part(f, 'box', [0.62, -0.02, 2.4], [0.2, 0.34, 0.16], '#4a2a1a'); pen.part(f, 'box', [-0.62, -0.02, 2.4], [0.2, 0.34, 0.16], '#4a2a1a');
          // jellyfish, in the middle
          var j = spec.jelly_p;
          for (k = 0; k < 5; k++) {
            var b = mod(t * 0.07 + k / 5, 1), pulse = 0.5 + 0.5 * sin(t * 2.4 + k * 2), an = k * 1.26 + t * 0.1, jf = frame([j[0] + cos(an) * 1.5, j[1] - 2.6 + (b < 0.9 ? b / 0.9 : (1 - b) / 0.1) * 5, j[2] + sin(an) * 1.5], an, 0.8), c2 = ['#ff9ae0', '#8ae8ff', '#c8a8ff', '#ffe08a', '#9affc8'][k];
            pen.part(jf, 'box', [0, 0.5, 0], [1.5 - pulse * 0.3, 0.7 + pulse * 0.2, 1.5 - pulse * 0.3], c2, { m: 'neon', a: 0.62 }); pen.part(jf, 'box', [0, 0.95, 0], [0.9, 0.3, 0.9], c2, { m: 'neon', a: 0.62 });
            for (var l = 0; l < 4; l++) pen.part(jf, 'box', [(l % 2 - 0.5) * 0.7 + sin(t * 2 + l + k) * 0.12, -0.5, (l > 1 ? 0.35 : -0.35)], [0.12, 1.6, 0.12], c2, { a: 0.7, rz: sin(t * 2 + l) * 0.14 });
          }
          for (k = 0; k < 9; k++) { var bb = mod(t * 0.3 + hash(k), 1); pen.part(frame([j[0] + sin(k * 7) * 2, j[1] - 3.2 + bb * 6, j[2] + cos(k * 7) * 2], 0, 1), 'box', [0, 0, 0], [0.16, 0.16, 0.16], '#ffffff', { a: 0.7 }); }
        }
      };
    });

    /* The Ministry of Grains.  One more.  One more.  One more. */
    Rigs.register('sea_counting', function (spec) {
      var SEG = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg' };
      var POS = { a: [0, 0.62, 1], d: [0, -0.62, 1], g: [0, 0, 1], b: [0.3, 0.31, 0], c: [0.3, -0.31, 0], e: [-0.3, -0.31, 0], f: [-0.3, 0.31, 0] };
      return {
        radius: 24,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 70) return;
          var n = Math.floor(t / 1.6), s = String(7204118 + mod(n, 2000000)), b = spec.tally_p;
          while (s.length < 8) s = '0' + s;
          for (var i = 0; i < 8; i++) {
            var on = SEG[s.charAt(i)], x = b[0] - 4.55 + i * 1.3;
            for (var k in POS) if (on.indexOf(k) >= 0) pen.part(frame([x + POS[k][0], b[1] + POS[k][1], b[2]], 0, 1), 'box', [0, 0, 0], POS[k][2] ? [0.56, 0.14, 0.1] : [0.14, 0.56, 0.1], '#ffb03a', { m: 'neon' });
          }
          // the officer, a pair of tweezers, a grain
          var u = mod(t, 1.6) / 1.6, d = spec.desk_p, go = ease(u * 2) * (1 - ease(u * 2 - 1)), pose = Mq.merge({ nod: 0.42, lean: 0.24, aimL: [0.9, 0.9, 1.3], aimR: [mix(-0.5, -1.3, go), 0.95 + sin(u * PI) * 0.3, 1.4] }, PR.seated(spec.seat, { hat: 'bowler', wear: ['specs'], kit: [{ k: 'tie', c: RED }] }));
          who(pen, d, 0, pose);
          pen.part(frame([d[0] - mix(0.5, 1.3, go), d[1] + 3.8 + sin(u * PI) * 0.3, d[2] + 1.9], 0, 1), 'box', [0, 0, 0], [0.16, 0.16, 0.16], '#ffe08a', { m: 'neon' });
          // the under-clerk, who carries the uncounted in and the counted out
          var w = PR.tour([{ p: spec.heap_p, face: -PI / 2, dwell: 3 }, { p: spec.shelf_p, face: PI / 2, dwell: 2.4 }, { p: spec.door_p, face: 0, dwell: 2 }], t, 3.6, true);
          who(pen, w.p, w.yaw, Mq.merge(w.moving ? PR.stride(w.s, 0.42) : Mq.idle(t, 4), { hat: 'boater', kit: [{ k: 'apron', c: '#d8c08a' }], hold: 'pail', aimR: [-1.2, 0.5, 1.2] }, w.at && !w.moving && w.at.face < 0 ? { lean: 0.6, aimL: [0.5, 0.2, 1.6] } : {}));
        }
      };
    });

    /* The tea dance: three couples, and somebody who will be asked in a minute. */
    Rigs.register('sea_dancers', function (spec) {
      var r = spec.in_rect, cx = (r[0] + r[1]) / 2, cz = (r[2] + r[3]) / 2, y = spec.p[1];
      return {
        radius: 30,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 110) return;
          for (var i = 0; i < 3; i++) {
            var a = t * 0.24 + i * TAU / 3, x = cx + cos(a) * (r[1] - r[0]) * 0.33, z = cz + sin(a) * (r[3] - r[2]) * 0.33, spin = -t * 1.05 + i * 2, bob = Math.abs(sin(t * 3.3 + i)) * 0.1, st = t * 3.3 + i;
            for (var s = -1; s < 2; s += 2) {
              var p = [x + sin(spin) * 1.0 * s, y, z + cos(spin) * 1.0 * s], yaw = spin + (s > 0 ? PI : 0), lead = s > 0;
              PR.person(pen, frame(p, yaw, 1), { ll: sin(st) * 0.3 * s, rl: -sin(st) * 0.3 * s, bob: bob - 0.06, aimL: lead ? [1.7, 1.9, 1.1] : [0.9, 2.2, 1.2], aimR: lead ? [-0.3, 1.0, 1.5] : [-1.7, 1.9, 1.1], nod: -0.05, tilt: 0.1 * s, turn: lead ? 0.3 : -0.3, hat: lead ? ['tophat', 'boater', 'bowler'][i] : ['flowers', 'sunhat', 'tiara'][i], hatColour: lead ? undefined : ['#ff9ac0', '#ffe9a0', undefined][i], wear: lead ? [{ k: 'bowtie', c: RED }] : ['pearls'] });
            }
          }
          var l = spec.lamp_p, sw = sin(t * 0.5) * 0.03, c = child(frame(l, 0, 1), [0, 0, 0], sw, t * 0.06, sw * 0.7);      // the chandelier
          pen.part(c, 'cyl', [0, -2.4, 0], [0.2, 4.8, 0.2], GOLD, { m: 'metal' }); pen.part(c, 'sph', [0, -4.6, 0], [1.3, 1.3, 1.3], GOLD, { m: 'metal' });
          [[3.6, -5.6, 10], [2.2, -4.0, 6]].forEach(function (g, m) {
            for (var k = 0; k < g[2]; k++) {
              var an = k * TAU / g[2], px = cos(an) * g[0], pz = sin(an) * g[0];
              pen.part(c, 'box', [px / 2, g[1] - 0.1, pz / 2], [g[0], 0.14, 0.14], GOLD, { ry: -an, m: 'metal' }); pen.part(c, 'cyl', [px, g[1] + 0.34, pz], [0.24, 0.7, 0.24], '#fffaf0'); pen.part(c, 'sph', [px, g[1] + 0.9, pz], [0.36, 0.5, 0.36], '#fff0b0', { m: 'neon' });
              pen.part(c, 'box', [px, g[1] - 0.7, pz], [0.24, 0.7, 0.24], '#e0f6ff', { m: 'glass', a: 0.8, ry: t + k }); if (sin(t * 2 + k * 2.3 + m) > 0.86) pen.part(c, 'box', [px, g[1] - 0.7, pz], [0.5, 0.08, 0.08], '#ffffff', { m: 'neon', ry: k });
            }
          });
        }
      };
    });

    /* Sheets on a line, and one pair of very large combinations. */
    Rigs.register('sea_washing', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          for (var q = 0; q < spec.from_path.length; q++) {
            var a = spec.from_path[q], b = spec.to_path[q], n = spec.n || 5, L = Math.hypot(b[0] - a[0], b[2] - a[2]), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) - PI / 2;
            if (pen.away(a) > 130) continue;
            pen.rod(a, b, 0.1, '#f4f0e0');
            for (var k = 0; k < n; k++) {
              var u = (k + 0.5) / n, f = frame([mix(a[0], b[0], u), a[1] - 0.06, mix(a[2], b[2], u)], yaw, 1), w = L / n * 0.84, prev = f, drop = k === 2 ? 3 : 4, c = k === 2 ? '#ffd8e0' : (k % 2 ? '#dff0ff' : WHITE);
              for (var j = 0; j < drop; j++) {
                prev = child(prev, [0, j ? -1.1 : 0, 0], sin(t * 1.9 - j * 0.7 + k) * 0.14 * (1 + j * 0.3) + 0.06, 0, 0);
                if (k === 2 && j === 2) { pen.part(prev, 'box', [-w * 0.24, -0.55, 0], [w * 0.36, 1.12, 0.1], c); pen.part(prev, 'box', [w * 0.24, -0.55, 0], [w * 0.36, 1.12, 0.1], c); }
                else pen.part(prev, 'box', [0, -0.55, 0], [w, 1.12, 0.1], c, k === 2 && j === 0 ? { dec: 'sea_red' } : null);
              }
              pen.part(f, 'box', [w * 0.4, 0.06, 0], [0.16, 0.4, 0.3], RED); pen.part(f, 'box', [-w * 0.4, 0.06, 0], [0.16, 0.4, 0.3], RED);
            }
          }
        }
      };
    });

    /* The strength machine: a mallet, a puck, a bell.  Mostly not the bell. */
    Rigs.register('sea_strength', function (spec) {
      var cyc = 7, thump = beat(cyc, cyc - 2.0, 'pp_sea_bonk', 1), ring = beat(cyc * 5, cyc * 5 - 2.7, 'pp_sea_bell', 1.2);
      return {
        radius: 30,
        draw: function (pen, t, ctx) {
          var u = mod(t, cyc), n = Math.floor(t / cyc), p = spec.p, top = mod(n, 5) === 0 ? 15.4 : 4 + hash(n) * 7;
          if (pen.away(p) < 60) { thump(t, ctx, p); ring(t, ctx, p); }
          var up = u < 2 ? 0 : (u < 2.7 ? ease((u - 2) / 0.7) : Math.max(0, 1 - (u - 2.7) * (u - 2.7) * 0.7));
          pen.part(frame([p[0], p[1] + 1.5 + up * top, p[2] - 0.55], 0, 1), 'box', [0, 0, 0], [1.5, 0.7, 0.5], RED); pen.part(frame([p[0], p[1] + 1.06, p[2] + 1.0], 0, 1), 'cyl', [0, 0, 0], [1.5, 0.3, 1.5], YELLOW);
          if (top > 15 && u > 2.6 && u < 3.6) for (var k = 0; k < 8; k++) pen.part(frame([p[0] + cos(k * 0.785) * (1.6 + (u - 2.6) * 3), p[1] + 18 + sin(k * 0.785) * (1.6 + (u - 2.6) * 3), p[2] - 1], 0, 1), 'box', [0, 0, 0], [0.3, 0.3, 0.3], '#ffe86a', { m: 'neon', a: 3.6 - u });
          var s = u < 1.5 ? ease(u / 1.5) : (u < 2 ? 1 - ease((u - 1.5) / 0.45) : 0), won = top > 15 && u > 2.8;
          who(pen, spec.at_p, PI, Mq.merge(won ? Mq.cheer(t, 2) : { lean: 0.42 - s * 0.6, aimL: [0.3, 0.7 + s * 2.6, 1.6 - s * 1.5], aimR: [-0.3, 0.7 + s * 2.6, 1.6 - s * 1.5] }, { hat: 'flatcap', wear: ['braces'], hold: won ? null : function (pn, h) { var g = child(h, [0.3, 0, 0], 1.5 - s * 2.3, 0, 0); pn.part(g, 'cyl', [0, 1.2, 0], [0.2, 3.0, 0.2], '#c8a060'); pn.part(g, 'cyl', [0, 2.7, 0], [1.1, 1.5, 1.1], '#8a5a34', { rx: PI / 2 }); } }));
        }
      };
    });

    // --------------------------------------------------------- the cliff top
    /* The Bay Silver Band.  They know one tune, and they know it well. */
    var brass = function (pen, h, k, t) {
      if (k === 0) { pen.part(h, 'cone', [0, 0.9, 0.9], [2.4, 1.7, 2.4], '#f0c040', { m: 'metal', rx: -PI / 2 + PI }); pen.part(h, 'cyl', [0, 0.3, -0.1], [0.5, 2.4, 0.5], '#e0b030', { m: 'metal' }); pen.part(h, 'torus', [0, -0.3, 0], [1.9, 1.6, 1.9], '#e0b030', { m: 'metal', rx: PI / 2 }); }
      else if (k === 1) { var s = 0.7 + sin(t * 4) * 0.5; pen.part(h, 'cyl', [0.12, 0.2, 1.2 + s * 0.5], [0.16, 2.6 + s, 0.16], '#f0c040', { m: 'metal', rx: PI / 2 }); pen.part(h, 'cyl', [-0.12, 0.36, 0.9], [0.16, 2.6, 0.16], '#e0b030', { m: 'metal', rx: PI / 2 }); pen.part(h, 'cone', [-0.12, 0.36, 2.5], [1.1, 0.9, 1.1], '#f0c040', { m: 'metal', rx: -PI / 2 }); }
      else if (k === 2) { pen.part(h, 'cyl', [0, 0.1, 0.9], [0.2, 2.0, 0.2], '#f0c040', { m: 'metal', rx: PI / 2 }); pen.part(h, 'cone', [0, 0.1, 2.1], [0.9, 0.8, 0.9], '#f0c040', { m: 'metal', rx: -PI / 2 }); pen.part(h, 'box', [0, 0.3, 0.7], [0.2, 0.5, 0.6], '#e0b030', { m: 'metal' }); }
    };
    Rigs.register('sea_band', function (spec) {
      var play = beat(8.4, 0, 'pp_sea_band', 1);
      return {
        radius: 30,
        draw: function (pen, t, ctx) {
          if (pen.away(spec.p) < 60) play(t, ctx, spec.p);
          spec.at_path.forEach(function (q, k) {
            var b = t * 7.5 + k, yaw = spec.yaws[k], pose = { bob: Math.abs(sin(b / 2)) * 0.08, sway: sin(b / 2) * 0.05, hat: 'peaked', hatColour: '#2f6f5a', wear: [{ k: 'sash', c: GOLD }] };
            if (k < 3) pose = Mq.merge(pose, { aimL: [0.6, 1.9, 1.5], aimR: [-0.3, 1.8, 1.5], nod: -0.1, hold: function (pn, h) { brass(pn, h, k, t); } });
            else if (k === 3) pose = Mq.merge(pose, { aimL: [0.9, 1.1 + Math.abs(sin(b)) * 0.9, 1.5], aimR: [-0.9, 1.1 + Math.abs(cos(b)) * 0.9, 1.5] });
            else pose = Mq.merge(pose, { aimR: [-0.7 + sin(t * 3.75) * 0.9, 2.4 + cos(t * 7.5) * 0.6, 1.4], aimL: [0.8, 2.2 + sin(t * 3.75) * 0.4, 1.3], hold: 'baton', hat: 'tophat', hatColour: undefined });
            who(pen, q, yaw, pose);
            if (k === 3) { var f = frame(q, yaw, 1); pen.part(f, 'cyl', [0, 1.9, 1.5], [3.0, 1.5, 3.0], RED, { rx: PI / 2 - 0.5 }); pen.part(f, 'cyl', [0, 2.34, 1.74], [2.8, 0.66, 2.8], WHITE, { rx: PI / 2 - 0.5 }); }
          });
          for (var k = 0; k < 4; k++) {                     // and the notes going off downwind
            var l = mod(t * 0.22 + k / 4, 1), q = spec.at_path[k % 3]; if (pen.away(q) > 80) continue;
            var f = child(frame([q[0] + l * 5 + sin(l * 8 + k) * 0.6, q[1] + 6 + l * 5, q[2] + l * 2], 0, 0.9), [0, 0, 0], 0, 0, sin(t * 3 + k) * 0.3);
            pen.part(f, 'sph', [0, 0, 0], [0.5, 0.4, 0.3], '#24407a', { a: 1 - l }); pen.part(f, 'box', [0.2, 0.55, 0], [0.1, 1.1, 0.1], '#24407a', { a: 1 - l }); pen.part(f, 'box', [0.42, 1.0, 0], [0.4, 0.24, 0.1], '#24407a', { a: 1 - l });
          }
        }
      };
    });

    /* Kites: a diamond, a box, a fish, one shaped like a gull (it does not
       fool them), and who is on the other end. */
    Rigs.register('sea_kites', function (spec) {
      return {
        radius: 130,
        draw: function (pen, t) {
          spec.at_path.forEach(function (q, i) {
            var hgt = 19 + i * 5, x = q[0] + 13 + sin(t * 0.43 + i * 2) * 8, y = q[1] + hgt + sin(t * 0.7 + i) * 2.6, z = q[2] + sin(t * 0.37 + i * 3) * 9 + 6, yaw = Math.atan2(q[0] - x, q[2] - z), hand = [q[0] + sin(yaw + PI) * 1.3, q[1] + 5.3, q[2] + cos(yaw + PI) * 1.3];
            var tug = sin(t * 1.3 + i) * 0.3, pose = Mq.merge(Mq.idle(t, i), { aimL: [0.3, 3.2 + tug * 0.5, 1.2], aimR: [-0.3, 2.9 + tug, 1.3], lean: -0.14 - tug * 0.1, nod: -0.5, hat: ['cap', 'sunhat', 'visor', 'beanie'][i % 4], hatColour: [RED, '#ffe9a0', YELLOW, TURQ][i % 4], scale: i % 2 ? 0.78 : 1 });
            who(pen, q, yaw + PI, pose);
            var n = 6, last = hand;
            for (var k = 1; k <= n; k++) { var u = k / n, p = [mix(hand[0], x, u), mix(hand[1], y, u) - sin(u * PI) * 2.2, mix(hand[2], z, u)]; pen.rod(last, p, 0.05, '#ffffff', null, 'box'); last = p; }
            var f = child(frame([x, y, z], yaw, 1.25), [0, 0, 0], 0.5 + sin(t * 2 + i) * 0.1, 0, sin(t * 1.7 + i) * 0.24), c = [RED, '#2f7ae0', YELLOW, WHITE][i % 4], d = [YELLOW, WHITE, RED, '#a9b6c4'][i % 4];
            if (i % 4 === 0) { pen.part(f, 'box', [0, 0, 0], [3.2, 3.2, 0.1], c, { rz: PI / 4 }); pen.part(f, 'box', [0, 0, 0.06], [1.6, 1.6, 0.1], d, { rz: PI / 4 }); pen.part(f, 'box', [0, 0, 0.1], [0.12, 4.5, 0.1], '#8a6240'); pen.part(f, 'box', [0, 0, 0.1], [4.5, 0.12, 0.1], '#8a6240'); }
            else if (i % 4 === 1) { for (var s = -1; s < 2; s += 2) { pen.part(f, 'box', [s * 1.3, 1.6, 0], [0.1, 1.4, 2.6], c); pen.part(f, 'box', [s * 1.3, -1.6, 0], [0.1, 1.4, 2.6], c); pen.part(f, 'box', [0, 1.6, s * 1.3], [2.6, 1.4, 0.1], d); pen.part(f, 'box', [0, -1.6, s * 1.3], [2.6, 1.4, 0.1], d); for (var r = -1; r < 2; r += 2) pen.part(f, 'box', [s * 1.3, 0, r * 1.3], [0.16, 4.8, 0.16], '#8a6240'); } }
            else if (i % 4 === 2) { for (k = 0; k < 5; k++) pen.part(f, 'box', [sin(t * 4 - k) * 0.24, 1.4 - k * 0.9, 0], [2.2 - Math.abs(k - 1.2) * 0.4, 0.94, 0.2], k % 2 ? c : d); pen.part(f, 'box', [0.5, 1.5, 0.12], [0.4, 0.4, 0.06], '#14141a'); pen.part(f, 'box', [sin(t * 4 - 5) * 0.3, -3.1, 0], [2.0, 1.0, 0.1], c); }
            else { pen.part(f, 'box', [0, 0, 0], [0.9, 2.6, 0.2], c); pen.part(f, 'box', [2.0, 0.5, 0], [3.4, 1.1, 0.1], d, { rz: 0.24 }); pen.part(f, 'box', [-2.0, 0.5, 0], [3.4, 1.1, 0.1], d, { rz: -0.24 }); pen.part(f, 'box', [0, 1.6, 0], [0.8, 0.8, 0.2], c); pen.part(f, 'box', [0, 2.2, 0], [0.3, 0.6, 0.2], YELLOW); }
            var tail = point(f, [0, -2.2, 0]);
            for (k = 0; k < 7; k++) { var nx = [tail[0] + sin(t * 3 - k * 0.8 + i) * 0.5, tail[1] - 0.9, tail[2] + cos(t * 2.3 - k * 0.7) * 0.4]; pen.rod(tail, nx, 0.05, '#ffffff', null, 'box'); pen.part(frame(nx, t + k, 1), 'box', [0, 0, 0], [0.8, 0.34, 0.1], [RED, YELLOW, TURQ][k % 3]); tail = nx; }
          });
        }
      };
    });

    /* The model village's railway, its weather, its one cow. */
    Rigs.register('sea_train', function (spec) {
      var go = along(spec.line_path, true), hide = spec.tunnel_rect;
      return {
        radius: 50,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 120) return;
          go.legs.forEach(function (g) {                    // two rails and the sleepers under them
            var f = frame([(g.a[0] + g.b[0]) / 2, (g.a[1] + g.b[1]) / 2, (g.a[2] + g.b[2]) / 2], g.yaw, 1); if (pen.near) for (var k = 0, n = Math.floor(g.L / 0.9); k < n; k++) pen.part(f, 'box', [0, 0.03, -g.L / 2 + (k + 0.5) * g.L / n], [1.3, 0.06, 0.3], '#6a4a30');
            pen.part(f, 'box', [0.36, 0.1, 0], [0.1, 0.1, g.L + 0.1], '#a8b0b8', { m: 'metal' }); pen.part(f, 'box', [-0.36, 0.1, 0], [0.1, 0.1, g.L + 0.1], '#a8b0b8', { m: 'metal' });
          });
          var s = t * 3.6;
          for (var i = 0; i < 4; i++) {
            var q = go.at(s - i * 2.5), f = frame([q.p[0], q.p[1] + 0.14, q.p[2]], q.yaw, 1);
            if (hide && q.p[0] > hide[0] && q.p[0] < hide[1] && q.p[2] > hide[2] && q.p[2] < hide[3]) continue;
            if (!i) {
              pen.part(f, 'box', [0, 0.34, 0], [0.9, 0.3, 2.1], '#2a2a30'); pen.part(f, 'cyl', [0, 0.84, 0.3], [0.76, 1.3, 0.76], '#2f9a4a', { rx: PI / 2 }); pen.part(f, 'box', [0, 1.05, -0.66], [0.9, 1.1, 0.8], '#2f9a4a'); pen.part(f, 'box', [0, 1.66, -0.66], [1.06, 0.14, 1.0], RED); pen.part(f, 'cyl', [0, 1.44, 0.66], [0.26, 0.6, 0.26], GOLD, { m: 'metal' });
              for (var w = 0; w < 3; w++) for (var d = -1; d < 2; d += 2) pen.part(f, 'cyl', [d * 0.46, 0.3, -0.7 + w * 0.7], [0.5, 0.1, 0.5], RED, { rz: PI / 2, rx: 0 });
              for (w = 0; w < 5; w++) { var l = mod(t * 0.7 + w / 5, 1), b = go.at(s - l * 4 + 0.6).p; PR.puff(pen, [b[0], b[1] + 1.9 + l * 2.6, b[2]], l, 0.5 + l * 1.4, '#ffffff', 0.7 * (1 - l)); }
            } else { pen.part(f, 'box', [0, 0.9, 0], [0.92, 1.0, 2.1], i % 2 ? '#fff4dc' : RED); pen.part(f, 'box', [0, 1.0, 0], [0.96, 0.44, 1.8], '#6ab4d8'); pen.part(f, 'box', [0, 1.48, 0], [1.02, 0.16, 2.24], '#6a4a3a'); pen.part(f, 'box', [0, 0.3, 0], [0.8, 0.3, 2.0], '#2a2a30'); }
          }
          // on the hill, a cow; now and then she looks up
          var c = frame(spec.cow_p, 0.8, 0.5), up = mod(t, 11) > 8; pen.blocks = true;
          pen.part(c, 'box', [0, 1.3, 0], [1.1, 1.1, 2.2], WHITE); pen.part(c, 'box', [0.1, 1.5, 0.3], [1.12, 0.74, 0.8], '#2a2420'); for (var m = 0; m < 4; m++) pen.part(c, 'box', [m % 2 ? 0.36 : -0.36, 0.4, m < 2 ? 0.8 : -0.8], [0.3, 0.8, 0.3], WHITE);
          pen.part(c, 'box', [0, up ? 1.8 : 0.5, 1.5], [0.6, 0.6, 0.9], '#2a2420'); pen.part(c, 'box', [0, up ? 1.7 : 0.34, 1.95], [0.5, 0.4, 0.2], '#f0a8a8'); pen.blocks = false;
        }
      };
    });

    /* The foghorn: shout near it and it shouts back. */
    Rigs.register('sea_foghorn', function (spec) {
      var at = -99, due = 0, owed = false;
      return {
        radius: 50,
        event: function (kind, msg) {
          if (kind !== 'pp_taunt' || !msg || !msg.p || owed) return;
          if (Math.hypot(msg.p[0] - spec.p[0], msg.p[1] - spec.p[1], msg.p[2] - spec.p[2]) < 34) { owed = true; due = Rigs.clock() + 0.9; }
        },
        update: function (dt, t, ctx) { if (owed && t > due) { owed = false; at = t; if (ctx && ctx.sound) ctx.sound('pp_sea_foghorn', spec.p, 3); } },
        draw: function (pen, t) {
          var u = t - at; if (u > 3.4 || u < 0) return;
          for (var k = 0; k < 5; k++) { var l = u * 1.2 - k * 0.34; if (l < 0 || l > 1.6) continue; pen.part(frame([spec.p[0], spec.p[1], spec.p[2] + 2 + l * 22], 0, 1), 'torus', [0, 0, 0], [5 + l * 10, 2, 5 + l * 10], '#ffffff', { rx: PI / 2, a: 0.5 * (1 - l / 1.6) }); }
          for (k = 0; k < 10; k++) { var f = clamp(u * 0.7, 0, 1); pen.part(frame([spec.p[0] + sin(k * 2.4) * (1 + f * 5), spec.p[1] + cos(k * 1.7) * 2 - f * 3, spec.p[2] + 3 + f * (6 + k)], t + k, 1), 'box', [0, 0, 0], [0.3, 0.06, 0.9], '#ffffff', { rx: t * 3 + k, a: 1 - f }); }
        }
      };
    });

    /* Everybody else.  Each of them is doing one thing, and means it. */
    var FOLK = {
      towel: function (pen, p, yaw, t, k) {
        var f = frame(p, yaw, 1); pen.part(f, 'box', [0, 0.05, 0.9], [3.0, 0.08, 6.4], [PINK, TURQ, YELLOW, '#2f7ae0'][k % 4], { dec: null }); pen.part(f, 'box', [0, 0.1, 0.9], [2.0, 0.04, 6.0], WHITE);
        PR.person(pen, f, Mq.merge({ sit: 'ground', lean: -0.66, la: 0.7, ra: 0.7, lx: 0.3, rx: 0.3, nod: 0.24, turn: wander(t * 0.3, k) * 0.5, hat: k % 2 ? 'sunhat' : null, hatColour: '#ffe9a0', kit: ['sunnies'] }, k % 3 === 0 ? { lean: -0.2, holdL: 'newspaper', hold: 'newspaper', aimL: [0.6, 1.6, 1.5], aimR: [-0.6, 1.6, 1.5], nod: 0.2 } : {}));
      },
      cone: function (pen, p, yaw, t, k) { var l = Math.max(0, sin(t * 1.3 + k)); who(pen, p, yaw, Mq.merge(Mq.idle(t, k), { aimR: [-0.3, 1.5 + l * 0.9, 1.5 - l * 0.3], nod: l * 0.2, hold: coneProp, hat: k % 2 ? 'boater' : 'sunhat', hatColour: k % 2 ? undefined : '#ffd0e0', scale: k % 3 === 2 ? 0.76 : 1 })); },
      chips: function (pen, p, yaw, t, k) { var l = Math.max(0, sin(t * 1.1 + k)); who(pen, p, yaw + sin(t * 0.6 + k) * 0.5, Mq.merge(Mq.idle(t, k), { aimL: [0.5, 1.2, 1.3], holdL: chipProp, aimR: [-0.2 + l * 0.1, 1.2 + l * 1.4, 1.3], nod: -0.5 * Math.max(0, sin(t * 0.4 + k)), hat: 'flatcap' })); },
      photo: function (pen, p, yaw, t, k) { who(pen, p, yaw, Mq.merge(Mq.idle(t, k), mod(t + k * 3, 8) < 4 ? { hold: 'camera', holdL: 'camera', aimL: [0.4, 2.5, 1.4], aimR: [-0.4, 2.5, 1.4] } : { aimL: [0.5, 1.2, 1.3], aimR: [-0.5, 1.2, 1.3], hold: 'camera' }, { hat: 'bucket', hatColour: '#f0e0b0', kit: ['backpack'] })); },
      wave: function (pen, p, yaw, t, k) { who(pen, p, yaw, Mq.merge(Mq.idle(t, k), Mq.wave(t + k, k % 2 ? 1 : -1), { hat: k % 2 ? 'sunhat' : 'boater', hatColour: k % 2 ? '#ffe9a0' : undefined })); },
      talk: function (pen, p, yaw, t, k) { who(pen, p, yaw, Mq.merge(Mq.idle(t, k), Mq.talk(t, k, k % 2 ? 1 : -1), { hat: ['sunhat', 'boater', 'flatcap', 'bucket'][k % 4], hatColour: ['#ffd0e0', undefined, undefined, TURQ][k % 4], kit: k % 2 ? ['satchel'] : [] })); },
      sip: function (pen, p, yaw, t, k) { who(pen, p, yaw, Mq.merge(Mq.idle(t, k), Mq.sip(t, k), { hold: k % 2 ? 'tankard' : 'mug', hat: ['flatcap', 'peaked', null][k % 3], hatColour: [undefined, NAVY][k % 2] })); },
      tea: function (pen, p, yaw, t, k) { who(pen, p, yaw, Mq.merge(Mq.idle(t, k), Mq.sip(t, k), PR.seated(1.5, { hold: 'mug', hat: ['sunhat', 'bowler', 'flowers'][k % 3], hatColour: k % 3 ? undefined : '#ffe9a0', wear: k % 3 === 2 ? ['pearls'] : [] }))); },
      bench: function (pen, p, yaw, t, k) { who(pen, p, yaw, Mq.merge(Mq.idle(t, k), PR.seated(1.9, k % 3 === 0 ? { holdL: 'newspaper', hold: 'newspaper', aimL: [0.6, 1.5, 1.5], aimR: [-0.6, 1.5, 1.5], nod: 0.2, hat: 'flatcap' } : (k % 3 === 1 ? { nod: 0.5 + sin(t * 0.8) * 0.05, hat: 'bowler', lean: 0.06 } : Mq.merge({ hat: 'sunhat', hatColour: '#ffd0e0' }, Mq.talk(t, k)))))); },
      cook: function (pen, p, yaw, t, k) { var s = sin(t * 5); who(pen, p, yaw, Mq.merge(Mq.idle(t, k), { aimR: [-0.6, 0.9 + s * 0.24, 1.6], aimL: [0.9, 1.0, 1.4], hold: k % 2 ? 'spatula' : 'pan', hat: k % 2 ? 'paper' : 'toque', kit: [{ k: 'apron', c: WHITE }], lean: 0.14, nod: 0.24 })); for (var i = 0; i < 2; i++) { var l = mod(t * 0.6 + i / 2, 1), q = point(frame(p, yaw, 1), [-0.6 + sin(l * 7 + i) * 0.3, 3.6 + l * 2.6, 2.4]); PR.puff(pen, q, l, 0.6 + l, '#ffffff', 0.4 * (1 - l)); } },
      desk: function (pen, p, yaw, t, k) { who(pen, p, yaw, Mq.merge(Mq.idle(t, k), mod(t, 10) < 6 ? { aimR: [-0.5 + sin(t * 6) * 0.1, 0.9, 1.5], aimL: [0.8, 0.8, 1.4], nod: 0.35 } : Mq.talk(t, k), { hat: 'station', wear: ['specs'] })); },
      polish: function (pen, p, yaw, t, k) { who(pen, p, yaw, Mq.merge(Mq.idle(t, k), { aimL: [0.4, 1.7, 1.3], holdL: k % 2 ? 'bowl' : 'tankard', aimR: [-0.1 + sin(t * 7) * 0.2, 1.8 + cos(t * 7) * 0.2, 1.4], hold: 'rag', hat: k % 2 ? 'waitress' : 'flatcap', kit: [{ k: 'apron', c: k % 2 ? WHITE : '#3a5a4a' }] })); },
      paddle: function (pen, p, yaw, t, k) { var d = PR.swayed(7, 0.24, t + k * 3), x = p[0] + sin((t + k * 3) * 0.24) * 7, go = cos((t + k * 3) * 0.24) > 0; who(pen, [x, p[1], p[2]], go ? PI / 2 : -PI / 2, Mq.merge(PR.stride(d, 0.44), { hat: k % 2 ? 'sunhat' : 'boater', hatColour: k % 2 ? '#ffe9a0' : undefined, la: 0.1, ra: 0.1, hold: 'pail' })); for (var i = 0; i < 2; i++) { var l = mod(t * 1.3 + i / 2, 1); pen.part(frame([x - (go ? 1 : -1) * l * 2, -0.22, p[2]], 0, 1), 'cyl', [0, 0, 0], [0.8 + l * 2, 0.05, 0.8 + l * 2], '#ffffff', { a: 0.5 * (1 - l) }); } },
      dig: function (pen, p, yaw, t, k) { var s = sin(t * 3 + k); who(pen, p, yaw, Mq.merge({ sit: 'ground', lean: 0.3 + s * 0.14, aimR: [-0.4, 0.3 + s * 0.5, 1.8], aimL: [0.7, 0.3, 1.5], nod: 0.3, scale: 0.74, hat: ['cap', 'sunhat'][k % 2], hatColour: [RED, '#ffe9a0'][k % 2] })); if (s > 0.2) for (var i = 0; i < 3; i++) { var q = point(frame(p, yaw, 1), [-0.3 + i * 0.2, 0.6 + s * 1.2 + i * 0.1, 1.9 + i * 0.2]); pen.part(frame(q, i, 1), 'box', [0, 0, 0], [0.18, 0.18, 0.18], SAND); } },
      paint: function (pen, p, yaw, t, k) { var f = frame(p, yaw, 1), s = sin(t * 1.6) * 0.4; [[-1.1, 0], [1.1, 0], [0, 1.1]].forEach(function (l) { pen.rod(point(f, [l[0], 0, 2.4 + l[1]]), point(f, [0, 5.2, 2.5]), 0.18, '#8a6240'); }); pen.part(f, 'box', [0, 3.9, 2.16], [3.2, 2.5, 0.16], WHITE, { ry: PI, dec: 'sea_mural1' }); who(pen, p, yaw, Mq.merge(Mq.idle(t, k), { aimR: [-0.3 + s, 2.1 + sin(t * 2.3) * 0.4, 1.5], hold: 'brush', aimL: [0.9, 1.0, 1.2], holdL: 'palette', hat: 'beret', hatColour: '#8a2a5a' })); },
      busk: function (pen, p, yaw, t, k) { who(pen, p, yaw, { play: 'guitar', t: t, seed: k, hat: 'bandana', sway: sin(t * 2) * 0.06, bob: Math.abs(sin(t * 4)) * 0.07 }); },
      flag: function (pen, p, yaw, t, k) { var a = sin(t * 2.2) * 0.7; who(pen, p, yaw, Mq.merge(Mq.idle(t, k), { la: -1.57 + a, ra: -1.57 - a, lx: 1.1, rx: 1.1, hold: 'flag', holdL: 'flag', hat: 'peaked', hatColour: WHITE })); },
      sweep: function (pen, p, yaw, t, k) { var s = sin(t * 2.4); who(pen, p, yaw + s * 0.2, Mq.merge(Mq.idle(t, k), { lean: 0.2, aimL: [0.5 + s * 0.3, 1.2, 1.4], aimR: [0.1 + s * 0.5, 0.5, 1.5], hat: 'peaked', hatColour: '#2f9a4a', hold: function (pn, h) { pn.part(h, 'cyl', [0.3, -0.3, 0.6], [0.16, 4.6, 0.16], '#c8a060', { rx: 0.5, rz: s * 0.3 }); pn.part(h, 'box', [0.3 - s * 0.7, -2.3, 1.7], [1.4, 0.8, 0.5], '#e8c868', { rz: s * 0.3 }); } })); },
      spy: function (pen, p, yaw, t, k) { who(pen, p, yaw + sin(t * 0.3 + k) * 0.5, Mq.merge(Mq.idle(t, k), { aimL: [0.4, 2.6, 1.3], aimR: [-0.4, 2.6, 1.3], hold: 'binoculars', holdL: 'binoculars', hat: k % 2 ? 'flatcap' : 'sunhat', hatColour: k % 2 ? undefined : '#ffe9a0', kit: ['satchel'] })); },
      knit: function (pen, p, yaw, t, k) { var s = sin(t * 6) * 0.14; who(pen, p, yaw, Mq.merge(Mq.idle(t, k), PR.seated(k % 2 ? 1.9 : 1.5, { aimL: [0.4 + s, 1.1, 1.4], aimR: [-0.4 - s, 1.1, 1.4], hold: 'needles', holdL: 'needles', nod: 0.3, hat: 'sunhat', hatColour: '#e8d0f8', wear: ['specs'] }))); pen.part(frame(p, yaw, 1), 'box', [0, 2.2, 1.7], [1.1, 1.8, 0.24], RED, { dec: 'xm_fairisle', rx: 0.3 }); },
      roll: function (pen, p, yaw, t, k) { var s = sin(t * 1.9) * 0.5; who(pen, p, yaw, Mq.merge(Mq.idle(t, k), { lean: 0.3, aimL: [0.9, 0.5, 1.5 + s * 0.3], aimR: [-0.9, 0.5, 1.5 + s * 0.3], nod: 0.3, sway: s * 0.05, hat: 'paper', kit: [{ k: 'apron', c: '#ffd8e8' }] })); },
      cheer: function (pen, p, yaw, t, k) { who(pen, p, yaw, Mq.merge(Mq.cheer(t, k), { hat: ['cap', 'sunhat'][k % 2], hatColour: [YELLOW, '#ffd0e0'][k % 2], scale: k % 2 ? 1 : 0.76 })); }
    };
    Rigs.register('sea_folk', function (spec) {
      return {
        radius: spec.reach || 70,
        draw: function (pen, t) {
          for (var i = 0; i < spec.at_path.length; i++) {
            var q = spec.at_path[i]; if (pen.away(q) > 150) continue;
            var fn = FOLK[spec.does[i]]; if (fn) fn(pen, q, spec.yaws[i], t, i + (spec.seed || 0));
          }
        }
      };
    });
    /* And the ones who have somewhere to be. */
    Rigs.register('sea_walkers', function (spec) {
      var goes = spec.ways.map(function (w) { return along(w); });
      return {
        radius: spec.reach || 120,
        draw: function (pen, t) {
          goes.forEach(function (g, i) {
            var v = 4.6 + (i % 3) * 0.9, T = g.total / v, u = mod(t + i * 17, T * 2 + 6), out = u < T, rest = (u >= T && u < T + 3) || u >= 2 * T + 3;
            var s = out ? u * v : (u < T + 3 ? g.total - 0.01 : Math.max(0, g.total - (u - T - 3) * v)), q = g.at(s);
            if (pen.away(q.p) > 170) return;
            var n = i % 4 === 3 ? 2 : 1, f = frame(q.p, q.yaw + (out || u < T + 3 ? 0 : PI), 1);
            for (var k = 0; k < n; k++) {
              var at = point(f, [n > 1 ? (k ? -1.5 : 1.5) : 0, 0, 0]);
              who(pen, at, f.r ? Math.atan2(f.r[2], f.r[8]) + (rest ? sin(t * 0.7) * 0.4 : 0) : 0, Mq.merge(rest ? Mq.idle(t, i) : PR.stride(out ? s : 2 * g.total - s, 0.5), [{ hat: 'boater', hold: 'baton' }, { hat: 'sunhat', hatColour: '#ffe9a0', hold: 'bag' }, { hat: 'cap', hatColour: RED, scale: 0.76, hold: 'pail', holdColour: RED }, { hat: k ? 'sunhat' : 'bowler', hatColour: k ? '#ffd0e0' : undefined, aimL: k ? null : [1.5, 1.0, 0.4] }][i % 4]));
            }
          });
        }
      };
    });
  }

  // ================================================== the gulls: the client's half
  if (global.PPTwists && Rigs && global.PPSeaGull) {
    var squad = new global.PPTwists.Movers({ rate: 11, jump: 26 }), gullAt = {}, baits = [], feathers = [], stars = [];
    var HUNT = 0, EYE = 1, STOOP = 2, LIFT = 3, MUG = 4, FEED = 5;
    var floorUnder = function (api, p) {
      var ph = api.client && api.client.physics;
      return ph && ph.rayDistance ? p[1] - ph.rayDistance([p[0], p[1], p[2]], [0, -1, 0], 90) : p[1] - 90;
    };
    var fluff = function (p, n, v) { for (var i = 0; i < n; i++) feathers.push({ p: p.slice(), v: [(Rigs.hash(i * 3.1 + p[0]) - 0.5) * (v || 9), 2 + Rigs.hash(i * 7.7 + p[2]) * 4, (Rigs.hash(i * 5.3 + p[1]) - 0.5) * (v || 9)], t: 0, s: i }); };
    global.PPTwists.register('gulls', {
      reset: function () { squad.clear(); gullAt = {}; baits = []; feathers = []; stars = []; },
      snapshot: function (data) { if (data) squad.set(data.g); else squad.clear(); },
      warn: function () {
        this.sound2d('pp_sea_admiral', 1);
        this.banner('GULLS!', this.amHider() ? 'Get under something, or be something too big to carry' : 'Watch what they pick up, and where they drop it', 'area', 3000);
      },
      on: function () { this.sound2d('pp_sea_laugh', 0.9); },
      messages: {
        eyed: function (msg) {
          this.play('pp_sea_spot', msg.p, 1.4);
          if (this.isMe(msg.id)) { this.banner('A GULL HAS SEEN YOU', 'Get a roof over you. Quickly.', 'bad', 2400); this.sound2d('pp_sea_cry', 1); }
        },
        safe: function () { this.toast('The gull has lost interest. You are safe.', 'good'); },
        stoop: function (msg) { this.play('pp_sea_dive', msg.p, 1.5); },
        lift: function (msg) {
          this.play('pp_sea_grab', msg.p, 1.5); this.play('pp_sea_laugh', msg.p, 1.4); fluff([msg.p[0], msg.p[1] + 2, msg.p[2]], 12);
          if (this.isMe(msg.id)) this.banner('UP YOU GO', 'Thank you for flying Gull Airways', 'bad', 2600);
        },
        drop: function (msg) {
          this.play('pp_sea_drop', msg.p, 1.6); fluff([msg.p[0], msg.p[1] + 3, msg.p[2]], 8, 12); stars.push({ p: msg.p, t: 0 });
          var at = msg.nest ? "the Admiral's nest" : (msg.what || 'the open');
          if (this.isMe(msg.id)) this.toast('Dropped at <b>' + this.esc(at) + '</b>. Everybody saw. Run!', 'bad');
          else this.toast((this.amHider() ? 'A gull has dropped one of you at <b>' : 'A gull has dropped something at <b>') + this.esc(at) + '</b>', this.amHider() ? 'bad' : 'good');
        },
        chips: function (msg) { this.play('pp_sea_chips', msg.p, 1); if (this.isMe(msg.id)) this.toast('A bag of chips. E throws them: the gulls will look at whatever is beside them.', 'good'); },
        thrown: function (msg) { this.play('pp_whoosh', msg.a, 0.8); baits.push({ a: [msg.a[0], msg.a[1] + 4.4, msg.a[2]], b: msg.b, t: 0, life: msg['for'] || 10 }); },
        mug: function (msg) {
          this.play('pp_sea_laugh', msg.p, 1.6); this.play('pp_sea_chips', msg.p, 1); fluff([msg.p[0], msg.p[1] + 4, msg.p[2]], 14, 14);
          if (this.isMe(msg.id)) this.banner('YOUR CHIPS!', 'They were never really yours', 'bad', 2200);
        },
        feathers: function (msg) { this.play('pp_sea_cry', msg.p, 1.2); fluff(msg.p, 16, 14); }
      },
      hud: function () {
        var mine = this.me(), on = this.phase() === 'on', left = Math.ceil(this.left());
        if (mine.eyed) return '<b>A GULL IS LOOKING AT YOU</b> ' + Math.max(0, mine.left).toFixed(0) + 's: get under something!';
        if (mine.chips) return '<b>CHIPS</b> E: throw them' + (on ? ', before the gulls have them off you' : '; whatever small is near them gets looked at');
        if (this.phase() === 'warn') return '<b>GULLS</b> in ' + left + 's' + (mine.open ? (mine.small ? ' &bull; <b>you are small, and out in the open!</b>' : ' &bull; out in the open, but too big to carry') : (this.amHider() ? ' &bull; you have something over you' : ''));
        if (on) return '<b>GULLS</b> ' + left + 's' + (mine.open ? (mine.small ? ' &bull; <b>you look like lunch</b>' : ' &bull; too big to carry') : (this.amHider() ? '' : ' &bull; watch what they pick up'));
        return this.amHider() ? 'the gulls carry off small things with only sky over them' : 'chip counters sell bait: throw it, and see what the gulls find';
      },
      reveal: { gulls: 'The gulls have dropped you in front of everybody!' },
      sky: function (tw) { return tw.phase === 'on' ? { top: '#86a8c8', horizon: '#f6ecd2', tint: '#fff2dc', clouds: 0.85 } : null; },
      veil: function () {
        var mine = this.me();
        if (!mine.eyed) return null;
        return { bg: 'radial-gradient(ellipse at 50% 42%, rgba(20,24,40,0) 42%, rgba(20,24,40,0.62) 100%)', a: 0.6 + 0.4 * Math.sin(Date.now() / 110) };
      },
      held: { chips: [
        { t: 'cone', p: [0, 0.1, 0], s: [1.1, 1.5, 1.1], c: '#fffaf0', r: [Math.PI, 0, 0], dec: 'sea_red', dw: 1 },
        { t: 'box', p: [0.2, 1.0, 0.1], s: [0.18, 0.8, 0.18], c: '#ffcc48', r: [0.1, 0, -0.2] }, { t: 'box', p: [-0.2, 1.05, 0.05], s: [0.18, 0.9, 0.18], c: '#ffd868', r: [0, 0, 0.24] },
        { t: 'box', p: [0, 1.15, -0.15], s: [0.18, 0.9, 0.18], c: '#f4b838', r: [-0.2, 0, 0] }, { t: 'box', p: [0.06, 1.0, 0.26], s: [0.18, 0.7, 0.18], c: '#ffd868', r: [0.3, 0, 0.1] }] },
      ray: function (origin, dir, dist) {
        var best = dist, self = this;
        Object.keys(gullAt).forEach(function (id) { var p = gullAt[id], d = self.rayAt(origin, dir, [p[0], p[1] - 0.4, p[2]], [3, 2.4, 3]); if (d !== null && d !== undefined && d < best) best = d; });
        return best;
      },
      draw: function (renderer, dt, time) {
        var self = this, pen = this.pen(renderer), R2 = Rigs, sin = Math.sin, cos = Math.cos; if (!pen) return;
        dt = Math.min(dt, 0.1); gullAt = {};
        pen.blocks = true;
        squad.step(dt).forEach(function (m) {
          var st = m.more[0], prey = m.more[1], p = m.p.slice(), s = m.id === 0 ? 0.7 : 0.62;
          if (st === LIFT && prey) { var at = self.posOf(prey), sz = self.sizeOf(prey); if (at) p = [at[0], at[1] + sz.h, at[2]]; }
          gullAt[m.id] = p;
          if (!self.near(p, 420)) return;
          var fast = st === LIFT ? 12 : (st === EYE || st === MUG ? 8 : (st === FEED ? 9 : 5)), glide = st === HUNT && sin(time * 0.7 + m.id) > 0.1;
          global.PPSeaGull(pen, R2.frame([p[0], p[1] - (st === LIFT ? 0.5 : 0.9), p[2]], m.yaw, 1), s, {
            open: 1, beat: glide ? 0 : time * fast + m.id, lift: st === STOOP ? 0.85 : (st === LIFT ? 0.15 : 0.06), tip: st === STOOP ? -0.4 : 0.1, pitch: st === STOOP ? 0.9 : (st === LIFT ? -0.24 : (st === EYE ? 0.12 : 0)),
            roll: st === EYE || st === FEED ? -0.4 : sin(time * 0.6 + m.id) * 0.12, look: [st === HUNT ? sin(time * 0.9 + m.id * 2) * 0.7 : 0, st === HUNT ? 0.5 : 0.9], gape: st === STOOP || st === MUG ? 1 : Math.max(0, sin(time * 1.3 + m.id * 2.1) - 0.8) * 4,
            legs: st === LIFT || st === STOOP || st === FEED ? 1 : 0, blink: (time + m.id) % 4 < 0.12 });
          if (m.id === 0) { var n = R2.frame([p[0], p[1] + 0.9, p[2]], m.yaw, 1); pen.part(n, 'box', [0.24, -0.1, 1.5], [0.34, 0.3, 0.1], '#e23b34', { rz: 0.4 }); pen.part(n, 'box', [-0.24, -0.1, 1.5], [0.34, 0.3, 0.1], '#e23b34', { rz: -0.4 }); }
          if (self.near(p, 150)) {                        // its shadow, going over the ground
            var y = floorUnder(self, [p[0], p[1] - 1.4, p[2]]), deep = Math.max(0.1, 0.42 - (p[1] - y) * 0.008), g = R2.frame([p[0], y + 0.07, p[2]], m.yaw, 1), w = glide ? 1 : 0.8 + Math.abs(cos(time * fast + m.id)) * 0.2;
            pen.part(g, 'box', [0, 0, 0], [1.2, 0.04, 3.6], '#1c2438', { a: deep }); pen.part(g, 'box', [2.9 * w, 0, 0.1], [4.6 * w, 0.04, 1.2], '#1c2438', { a: deep }); pen.part(g, 'box', [-2.9 * w, 0, 0.1], [4.6 * w, 0.04, 1.2], '#1c2438', { a: deep });
          }
        });
        pen.blocks = false;
        // the ring that only the one it is for can see
        var mine = this.me(), me = this.posOf(this.myId());
        if (mine.eyed && me) for (var k = 0; k < 10; k++) { var a = time * 1.8 + k * Math.PI / 5, r = 2.4 + mine.left * 1.1; pen.part(R2.frame([me[0] + cos(a) * r, me[1] + 0.12, me[2] + sin(a) * r], -a, 1), 'box', [0, 0, 0], [0.5, 0.1, 1.5], k % 2 ? '#ff3a2a' : '#ffffff', { m: 'neon' }); }
        // chips: on their way, then all over the place
        baits = baits.filter(function (b) { b.t += dt; return b.t < b.life + 0.7; });
        baits.forEach(function (b) {
          var u = Math.min(1, b.t / 0.7), p = [b.a[0] + (b.b[0] - b.a[0]) * u, b.a[1] + (b.b[1] - b.a[1]) * u + sin(u * Math.PI) * 5, b.a[2] + (b.b[2] - b.a[2]) * u], f = R2.frame(p, b.t < 0.7 ? b.t * 9 : 0.8, 1);
          pen.part(f, 'cone', [0, 0.5, 0], [1.2, 1.7, 1.2], '#fffaf0', { rx: u < 1 ? b.t * 12 : 1.5, dec: 'sea_red', dw: 1 });
          if (u < 1) return;
          for (var i = 0; i < 12; i++) if (i > (b.t - 1) / b.life * 12 - 1) { var q = i * 2.4, rr = 0.9 + (i * 7 % 5) * 0.34; pen.part(f, 'box', [cos(q) * rr, 0.12, sin(q) * rr], [0.2, 0.2, 0.9], i % 2 ? '#ffcc48' : '#ffd868', { ry: q * 2 }); }
          var l = b.t % 1.2 / 1.2; pen.part(R2.frame([b.b[0], b.b[1] + 0.1, b.b[2]], 0, 1), 'torus', [0, 0, 0], [2 + l * 20, 0.5, 2 + l * 20], '#ffe86a', { m: 'neon', a: 0.5 * (1 - l) });
        });
        feathers = feathers.filter(function (f) { f.t += dt; return f.t < 2.4; });
        feathers.forEach(function (f) {
          f.v[1] = Math.max(-1.6, f.v[1] - 9 * dt); f.v[0] *= 1 - dt * 1.4; f.v[2] *= 1 - dt * 1.4; for (var i = 0; i < 3; i++) f.p[i] += f.v[i] * dt;
          pen.part(R2.frame([f.p[0] + sin(f.t * 5 + f.s) * 0.4, f.p[1], f.p[2]], f.s, 1), 'box', [0, 0, 0], [0.24, 0.05, 0.9], f.s % 3 ? '#ffffff' : '#a9b6c4', { rx: sin(f.t * 5 + f.s) * 0.7, a: Math.min(1, 2.4 - f.t) });
        });
        stars = stars.filter(function (s) { s.t += dt; return s.t < 1; });
        stars.forEach(function (s) { for (var i = 0; i < 7; i++) { var a = i * 0.9; pen.part(R2.frame([s.p[0] + cos(a) * s.t * 6, s.p[1] + 0.6 + sin(s.t * Math.PI) * 1.4, s.p[2] + sin(a) * s.t * 6], a, 1), 'sph', [0, 0, 0], [1.6 * (1 - s.t), 1.1 * (1 - s.t), 1.6 * (1 - s.t)], '#f0dcae', { a: 0.8 * (1 - s.t) }); } });
      }
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, seg = K.seg;
    Intro.register('pp_seaside', {
      name: NAME, tagline: 'Hold on to your chips.', accent: ACCENT,
      cues: [[0.5, 'pp_sea_wave', 0.8], [1.6, 'pp_sea_cry', 0.8], [3.4, 'slam', 0.3]], shakes: [[3.4, 3, 0.25]], tagY: 660, tagAt: 3.9,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var g = ctx.createLinearGradient(0, 0, 0, 480);
        g.addColorStop(0, '#66b0f2'); g.addColorStop(1, '#d6f1ff'); ctx.fillStyle = g; ctx.fillRect(0, 0, VW, 480);
        ctx.fillStyle = '#2fa8d8'; ctx.fillRect(0, 440, VW, 200); ctx.fillStyle = '#ffdf98'; ctx.fillRect(0, 620, VW, VH - 620);
        ctx.fillStyle = '#ffffff';
        for (var i = 0; i < 12; i++) ctx.fillRect((i * 150 + t * 20) % (VW + 150) - 150, 606 + Math.sin(t * 1.4 + i) * 8, 130, 12);
        var x = K.lerp(-300, 1900, seg(t, 0.8, 6.4)), y = 300 + Math.sin(t * 2) * 30, w = Math.sin(t * 7) * 60;
        ctx.fillStyle = '#fbfbf6'; ctx.fillRect(x, y, 190, 54); ctx.fillRect(x + 160, y - 50, 60, 70);
        ctx.fillStyle = '#a9b6c4'; ctx.fillRect(x + 50, y - (w > 0 ? w : 0), 80, 18 + Math.abs(w)); ctx.fillStyle = '#ffd23c'; ctx.fillRect(x + 220, y - 26, 60, 18); ctx.fillStyle = '#1c2c5c'; ctx.fillRect(x + 164, y - 74, 54, 26);
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase(), k = K.outBack(seg(t, 3.2, 3.7), 1.6);
        if (k <= 0) return;
        ctx.save(); ctx.translate(800, 260); ctx.scale(k, k);
        var size = K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 100, 1150, 0.05);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#24407a'; ctx.fillText(name, 5, 9); ctx.fillStyle = '#ffffff'; ctx.fillText(name, 0, 4); ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pp_seaside', {
      sky: { top: '#66b0f2', horizon: '#d6f1ff', sun: [0.34, 0.66, 0.67], clouds: 0.34, tint: '#fff8ea' },
      camera: [[10, 6, 15], [0, 3, -2], 46],
      build: function (parts, k) {
        k.box([0, -0.25, 6], [90, 0.5, 30], '#ffdf98'); k.box([0, -0.2, -40], [200, 0.4, 62], '#2fa8d8');
        k.box([-5, 2, -2], [8, 4, 6], '#ffcf70'); [[-8.4, -4.4], [-1.6, -4.4], [-8.4, 0.4], [-1.6, 0.4]].forEach(function (p) { k.box([p[0], 3, p[1]], [2, 6, 2], '#eeb252'); });
        k.attach(5, 0, 1, -0.6, [{ t: 'box', p: [0, 2.2, 0], s: [1.9, 1.7, 3.3], c: '#fbfbf6' }, { t: 'box', p: [0, 3.9, 1.8], s: [1.2, 1.1, 1.4], c: '#fbfbf6' }, { t: 'box', p: [0, 3.9, 2.9], s: [0.5, 0.34, 1.2], c: '#ffd23c' },
          { t: 'box', p: [0, 4.7, 1.7], s: [1.1, 0.5, 1.1], c: '#1c2c5c' }, { t: 'box', p: [0.5, 0.6, 0], s: [0.2, 1.4, 0.2], c: '#f0a078' }, { t: 'box', p: [-0.5, 0.6, 0], s: [0.2, 1.4, 0.2], c: '#f0a078' }]);
      }
    });
  }
})(window);
