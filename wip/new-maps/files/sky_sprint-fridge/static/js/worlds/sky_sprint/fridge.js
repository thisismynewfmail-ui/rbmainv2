/* Fridge Magnet Mountain (app/game/maps/events/sky_sprint/fridge.py): a
   giant's kitchen at breakfast.  This script carries the browser's half of its
   machines (app/game/worlds/area_rules/sky_sprint/fridge.py: the same sums,
   keep them in step), everything that moves about the place, what is printed
   on it, its sounds, its arrival scene and its world-page picture.

   The machines:
     fridge_rafts    biscuits drifting across a sink of coffee
     fridge_toaster  toast that goes down into the glow and throws you out
     fridge_letters  SEE FOOD: letters that hold you, and kick you, in turn
     fridge_door     the great door on its hinge, everything in its racks, and
                     the shelf that slides out through it
     fridge_runner   whatever rolls, runs or hops along a line at you: wax
                     crayons, a mummy's bandage, mice, peas, dust bunnies
   and how the stock ones look here: the round magnets, the magnetic tape.

   What moves:
     fridge_giant     somebody in a dressing gown, with the cord of it tied to
                      the fridge door so as not to have to walk over
     fridge_reader    somebody behind a newspaper        fridge_child  and who
                      will not eat their egg
     fridge_cat       the cat at the window: it has seen you
     fridge_curtain   curtains in the draught            fridge_sunbeams
     fridge_motes     dust in the sun                    fridge_lamp
     fridge_kettle    coming to the boil                 fridge_radio
     fridge_clock     the right time    fridge_oven  12:00, 12:00, 12:00
     fridge_microwave somebody's porridge going round    fridge_flowers
     fridge_robot     the robot that does the floor
     fridge_coffee    the coffee going round in the sink, steaming
     fridge_drip      the tap     fridge_pour  the mug   fridge_cereal
     fridge_ants      ants making off with a crisp       fridge_towel
     fridge_lever, fridge_toastsmoke                     the toaster's
     fridge_photo     photographs that will not keep still
     fridge_note      notes that flutter                 fridge_windmill
     fridge_words     small letters that keep spelling something else
     fridge_fly       a fly, taking its time
     fridge_mummy     the mummy who would like you to leave
     fridge_camel, fridge_pennant                        the souvenir's
     fridge_sun       a child's sun: it looks where you go
     fridge_scribble  the birds and the cloud in the drawing
     fridge_ticks     the shopping list ticking itself off
     fridge_light     the light in the fridge -- and all the light there is
                      turns blue as you go in
     fridge_mist      the cold rolling out along the shelves
     fridge_pickles, fridge_thing (do not open it), fridge_eggs
     fridge_jelly, fridge_bulb, fridge_milkfall, fridge_slurp, fridge_spinner
     fridge_fan       what blows you out of the top
     fridge_plane     a paper aeroplane, still going     fridge_string
     fridge_toy, fridge_bunting, fridge_balloon          the castle's
     fridge_filings   iron filings, when the poles flip  fridge_spider */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, PI = Math.PI;
  var MINT = '#9fe3cb', MINT_DARK = '#6fc3a8', CHROME = '#dfe6ee', INK = '#22262c';
  var RED = '#e8352b', BLUE = '#1f6fe0', YELLOW = '#ffd21a', GREEN = '#34b24a', ORANGE = '#ff8b1f',
      PURPLE = '#8f48d8';
  var PINK = '#ff72b0', TEAL = '#17b8b2';
  // a magnet's colours: what holds is blue and what pushes is red -- until the
  // poles flip, and then it is the other way about
  var HOLD = '#2f8dff', KICK = '#ff3b30';

  // ============================================================ the printing
  var T = global.Textures;
  if (T && T.registerPainter) {
    var S = T.CELL || 128;
    var paint = function (name, fn) { T.registerPainter(name, fn); };
    var seeded = function (seed) {
      var s = seed;
      return function () { s = (s * 16807 + 11) % 2147483647; return (s % 100000) / 100000; };
    };
    var words = function (c, text, x, y, size, colour, font, align, max) {
      c.fillStyle = colour || INK;
      c.font = (font === undefined ? 'bold ' : font === 'hand' ? 'bold ' : '') + size + 'px ' +
          (font === 'hand' ? '"Comic Sans MS", "Chalkboard SE", cursive' : font === 'serif' ? 'Georgia, serif' :
           'Verdana, sans-serif');
      c.textAlign = align || 'center';
      c.textBaseline = 'middle';
      if (max) c.fillText(text, x, y, max); else c.fillText(text, x, y);
    };
    var sheet = function (c, colour) { c.fillStyle = colour; c.fillRect(0, 0, S, S); };

    paint('fridge_floor', function (c) {
      sheet(c, '#fbf3e2');
      c.fillStyle = '#7cc7b4'; c.fillRect(0, 0, 64, 64); c.fillRect(64, 64, 64, 64);
      c.fillStyle = 'rgba(255,255,255,0.18)'; c.fillRect(4, 4, 56, 5); c.fillRect(68, 68, 56, 5);
      c.fillStyle = 'rgba(90,60,30,0.10)'; c.fillRect(4, 54, 56, 6); c.fillRect(68, 118, 56, 6);
      c.fillRect(68, 54, 56, 6); c.fillRect(4, 118, 56, 6);
      c.strokeStyle = '#d9cdb4'; c.lineWidth = 2; c.strokeRect(0, 0, 64, 64); c.strokeRect(64, 64, 64, 64);
    });
    paint('fridge_tiles', function (c) {
      sheet(c, '#d5e6f0');
      for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) {
        var x = i * 42.7 + 1.5, y = j * 42.7 + 1.5;
        c.fillStyle = '#fbfeff'; c.fillRect(x, y, 39.6, 39.6);
        c.fillStyle = 'rgba(255,255,255,0.9)'; c.fillRect(x + 3, y + 3, 33, 3);
        c.fillStyle = 'rgba(120,160,190,0.22)'; c.fillRect(x, y + 35, 39.6, 4.6);
        if ((i + j * 2) % 3 === 0) {
          c.save(); c.translate(x + 20, y + 20);
          c.fillStyle = '#3f86e0';
          for (var k = 0; k < 4; k++) { c.rotate(PI / 2); c.beginPath(); c.ellipse(0, -9, 4.4, 8, 0, 0,
              TAU); c.fill(); }
          c.fillStyle = '#ffcf3a'; c.beginPath(); c.arc(0, 0, 4, 0, TAU); c.fill();
          c.restore();
        }
      }
    });
    paint('fridge_gingham', function (c) {
      sheet(c, '#ffffff');
      for (var i = 0; i < 8; i++) {
        c.fillStyle = 'rgba(232,53,43,0.45)';
        if (i % 2 === 0) { c.fillRect(i * 16, 0, 16, S); c.fillRect(0, i * 16, S, 16); }
      }
    });
    paint('fridge_robe', function (c) {
      for (var i = 0; i < 8; i++) { c.fillStyle = i % 2 ? '#3d62b8' : '#e9f1ff'; c.fillRect(i * 16, 0, 16, S); }
      c.fillStyle = 'rgba(232,53,43,0.8)'; for (var k = 0; k < 4; k++) c.fillRect(k * 32 + 15, 0, 2, S);
    });
    paint('fridge_coffee', function (c) {
      sheet(c, '#4a2410');
      var r = seeded(9);
      for (var i = 0; i < 34; i++) {
        c.strokeStyle = i % 3 ? 'rgba(192,138,76,0.35)' : 'rgba(255,220,170,0.28)';
        c.lineWidth = 1 + r() * 3;
        var y = r() * S, x = r() * S;
        c.beginPath(); c.moveTo(x - 26, y);
        c.quadraticCurveTo(x, y + (r() - 0.5) * 18, x + 26, y + (r() - 0.5) * 8); c.stroke();
      }
    });
    paint('fridge_dust', function (c) {
      c.clearRect(0, 0, S, S);
      var r = seeded(77);
      c.fillStyle = 'rgba(206,204,190,0.42)'; c.fillRect(0, 0, S, S);
      for (var i = 0; i < 60; i++) {
        c.fillStyle = i % 2 ? 'rgba(232,230,218,0.35)' : 'rgba(150,150,138,0.22)';
        c.beginPath(); c.arc(r() * S, r() * S, 2 + r() * 9, 0, TAU); c.fill();
      }
      c.strokeStyle = 'rgba(120,120,112,0.4)'; c.lineWidth = 1;
      for (var k = 0; k < 9; k++) {
        var x = r() * S, y2 = r() * S;
        c.beginPath();
        c.moveTo(x, y2);
        c.quadraticCurveTo(x + 9, y2 - 6, x + 18, y2 + 3);
        c.stroke();
      }
    });
    paint('fridge_news', function (c) {
      sheet(c, '#f6f1e2');
      words(c, 'THE DAILY CRUMB', 64, 13, 13, INK, 'serif');
      c.fillStyle = INK; c.fillRect(5, 22, 118, 1.5);
      words(c, 'WHO KNOCKED', 64, 34, 14); words(c, 'IT OVER?', 64, 48, 14);
      c.fillStyle = '#b8a890'; c.fillRect(66, 60, 56, 34);
      c.fillStyle = '#5a3418'; c.beginPath(); c.ellipse(94, 84, 20, 6, 0, 0, TAU); c.fill();
      c.fillStyle = '#3a9ff0'; c.fillRect(80, 66, 16, 13);
      c.fillStyle = 'rgba(40,40,40,0.5)';
      for (var i = 0; i < 9; i++) c.fillRect(6, 62 + i * 7, 52 - (i % 3) * 6, 2.6);
      for (var j = 0; j < 4; j++) c.fillRect(66, 99 + j * 7, 54 - (j % 2) * 9, 2.6);
    });
    paint('fridge_mug', function (c) {
      c.clearRect(0, 0, S, S);
      words(c, "WORLD'S", 64, 26, 21, '#ffffff'); words(c, 'OKAYEST', 64, 52, 22, '#ffe35a');
      words(c, 'GIANT', 64, 78, 24, '#ffffff');
      c.fillStyle = '#ff5a6a'; c.beginPath(); c.moveTo(64, 120);
      c.bezierCurveTo(36, 102, 48, 88, 64, 98); c.bezierCurveTo(80, 88, 92, 102, 64, 120); c.fill();
    });
    paint('fridge_speaker', function (c) {
      sheet(c, '#0f8f8a');
      c.fillStyle = '#0a5f5c';
      for (var i = 0; i < 9; i++) for (var j = 0; j < 9; j++) {
        c.beginPath();
        c.arc(16 + i * 12, 16 + j * 12, 3.4, 0, TAU);
        c.fill();
      }
    });
    paint('fridge_calendar', function (c) {
      sheet(c, '#ffffff');
      c.fillStyle = RED; c.fillRect(0, 0, S, 26); words(c, 'BREAKFAST MONTH', 64, 13, 11, '#ffffff');
      c.strokeStyle = '#c8ccd4'; c.lineWidth = 1;
      for (var d = 0; d < 30; d++) {
        var x = 6 + (d % 7) * 17, y = 32 + Math.floor(d / 7) * 18;
        c.strokeRect(x, y, 16, 17); words(c, String(d + 1), x + 6, y + 6, 6.5, '#5a6070');
      }
      c.strokeStyle = RED; c.lineWidth = 3; c.beginPath(); c.arc(66, 77, 11, 0, TAU); c.stroke();
      words(c, 'DUST THE FRIDGE', 64, 122, 9, RED);
      c.strokeStyle = RED; c.lineWidth = 2; c.beginPath(); c.moveTo(14, 122); c.lineTo(114, 122); c.stroke();
    });
    paint('fridge_menu', function (c) {
      sheet(c, '#2a8a4a');
      c.fillStyle = '#fff4d8'; c.fillRect(7, 7, 114, 114);
      words(c, 'SLICE OF LIFE', 64, 19, 12, RED); words(c, 'PIZZA', 64, 35, 19, '#2a8a4a');
      c.fillStyle = '#f0b848'; c.beginPath(); c.moveTo(64, 92); c.lineTo(36, 48);
      c.quadraticCurveTo(64, 38, 92, 48); c.fill();
      c.fillStyle = '#c8302a';
      [[54, 56], [70, 60], [62,
                            72]].forEach(function (q) { c.beginPath(); c.arc(q[0], q[1], 4.6, 0, TAU); c.fill(); });
      words(c, 'ALSO CHEESE', 64, 102, 9); words(c, 'BY THE BLOCK', 64, 113, 9);
    });
    paint('fridge_stars', function (c) {
      sheet(c, '#ffffff');
      c.fillStyle = PURPLE; c.fillRect(0, 0, S, 24); words(c, 'STAR CHART', 64, 12, 13, '#ffffff');
      [['TEETH', 4], ['TIDYING', 1], ['HOMEWORK', 2], ['EATING EGG', 0]].forEach(function (row, k) {
        words(c, row[0], 6, 40 + k * 24, 9, '#4a4a58', undefined, 'left');
        for (var i = 0; i < 5; i++) {
          c.save(); c.translate(72 + i * 12, 40 + k * 24);
          c.fillStyle = i < row[1] ? '#ffc21a' : '#e2e4ea'; c.beginPath();
          for (var p = 0; p < 10; p++) {
            var a = p / 10 * TAU - PI / 2, q = p % 2 ? 2.2 : 5.4;
            c[p ? 'lineTo' : 'moveTo'](Math.cos(a) * q, Math.sin(a) * q);
          }
          c.closePath(); c.fill(); c.restore();
        }
      });
    });
    paint('fridge_dentist', function (c) {
      sheet(c, '#e8fbff');
      c.fillStyle = '#ffffff'; c.strokeStyle = '#6ac0e0'; c.lineWidth = 4;
      c.beginPath(); c.moveTo(22, 40); c.bezierCurveTo(10, 14, 50, 14, 38, 34);
      c.bezierCurveTo(60, 14, 60, 44, 48, 60); c.lineTo(42, 86);
      c.lineTo(34, 62); c.lineTo(26, 86); c.closePath(); c.fill(); c.stroke();
      words(c, 'DENTIST', 90, 36, 13, '#2a7ab0'); words(c, 'TUES 2:30', 90, 56, 11);
      words(c, '(TOOTH HURTY)', 64, 108, 12, '#2a7ab0');
    });
    [['WHO ATE', 'MY', 'YOGHURT'], ['not me', '-- the', 'cat'], ['BUY', 'MORE', 'EGGS!!']].forEach(function (lines,
        k) {
      paint('fridge_note' + (k + 1), function (c) {
        c.clearRect(0, 0, S, S);
        lines.forEach(function (text, i) {
          words(c, text, 64, 32 + i * 32, k === 0 ? 22 : 27, ['#2a3a8a', '#8a2a4a', '#1f5a2a'][k], 'hand');
        });
      });
    });

    // the tomb's walls: an eye, a fish, a wedge of cheese, a wave, an egg, a cat
    var glyph = function (c, kind, x, y) {
      c.save(); c.translate(x, y); c.strokeStyle = '#7a3a12'; c.fillStyle = '#7a3a12';
      c.lineWidth = 2.4; c.lineJoin = 'round';
      c.beginPath();
      if (kind === 0) {
        c.moveTo(-9, 0);
        c.quadraticCurveTo(0, -9, 9, 0);
        c.quadraticCurveTo(0, 7, -9, 0);
        c.stroke();
        c.beginPath();
        c.arc(0, -0.5, 3, 0, TAU);
        c.fill();
        c.beginPath();
        c.moveTo(-2, 5);
        c.lineTo(-5, 11);
        c.stroke();
      }
      if (kind === 1) {
        c.ellipse(-1, 0, 7, 4, 0, 0, TAU);
        c.fill();
        c.beginPath();
        c.moveTo(5, 0);
        c.lineTo(11, -5);
        c.lineTo(11, 5);
        c.fill();
      }
      if (kind === 2) {
        c.moveTo(-9, 5);
        c.lineTo(9, 5);
        c.lineTo(9, -1);
        c.lineTo(-3, -7);
        c.closePath();
        c.stroke();
        c.beginPath();
        c.arc(2, 1, 1.8, 0, TAU);
        c.fill();
      }
      if (kind === 3) {
        c.moveTo(-10, 3);
        for (var i = 0; i < 5; i++) { c.lineTo(-8 + i * 4, -3); c.lineTo(-6 + i * 4, 3); }
        c.stroke();
      }
      if (kind === 4) {
        c.ellipse(0, 0, 5, 7, 0, 0, TAU);
        c.stroke();
        c.beginPath();
        c.moveTo(-5, 0);
        c.lineTo(-2, -2);
        c.lineTo(1, 1);
        c.lineTo(5, -1);
        c.stroke();
      }
      if (kind === 5) {
        c.rect(-5, -4, 10, 11);
        c.fill();
        c.beginPath();
        c.moveTo(-5, -4);
        c.lineTo(-5, -10);
        c.lineTo(-1, -5);
        c.lineTo(1, -5);
        c.lineTo(5, -10);
        c.lineTo(5, -4);
        c.fill();
      }
      c.restore();
    };
    ['', '2'].forEach(function (n, which) {
      paint('fridge_glyphs' + n, function (c) {
        sheet(c, '#f2d596');
        c.fillStyle = 'rgba(150,90,30,0.18)'; for (var q = 0; q < 4; q++) c.fillRect(0, 30 + q * 32, S, 2);
        c.fillStyle = which ? '#2f7fb8' : '#c8482a'; c.fillRect(0, 0, S, 6); c.fillRect(0, S - 6, S, 6);
        for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) glyph(c,
                                                                      (i * 2 + j * 3 + which * 2 + (i * j) % 2) % 6,
                                                                      18 + i * 31, 20 + j * 30);
      });
    });

    /* The child's drawing, on six sheets of the printer's: one picture 384 by
       256, of which each paints its own piece. */
    var wax = function (c, colour, w, pts) {
      // crayon: the same line three times, not quite in the same place
      var r = seeded(Math.floor(pts[0][0] * 7 + pts[0][1] * 13 + 5));
      c.strokeStyle = colour; c.lineCap = 'round'; c.lineJoin = 'round';
      for (var k = 0; k < 3; k++) {
        c.globalAlpha = 0.62; c.lineWidth = w * (0.55 + k * 0.2);
        c.beginPath();
        pts.forEach(function (p, i) { c[i ? 'lineTo' : 'moveTo'](p[0] + (r() - 0.5) * 2.4,
                                                                 p[1] + (r() - 0.5) * 2.4); });
        c.stroke();
      }
      c.globalAlpha = 1;
    };
    var scrub = function (c, colour, x0, y0, x1, y1, step) {
      // filled in the way they do: back and forth, not all of it
      var pts = [], k = 0;
      for (var y = y0; y <= y1; y += step) {
        pts.push([k % 2 ? x1 : x0, y]);
        pts.push([k % 2 ? x0 : x1, y + step * 0.5]);
        k++;
      }
      wax(c, colour, step * 0.9, pts);
    };
    var person = function (c, x, y, h, colour, name) {
      wax(c, colour, 4, [[x, y - h * 0.62], [x, y - h * 0.26]]);
      wax(c, colour, 4, [[x, y - h * 0.26], [x - h * 0.16, y]]); wax(c, colour, 4,
                                                                     [[x, y - h * 0.26], [x + h * 0.16, y]]);
      wax(c, colour, 4, [[x - h * 0.24, y - h * 0.6], [x, y - h * 0.5], [x + h * 0.24, y - h * 0.62]]);
      var ring = [];
      for (var i = 0; i <= 12; i++) ring.push([x + Math.cos(i / 12 * TAU) * h * 0.16,
                                               y - h * 0.8 + Math.sin(i / 12 * TAU) * h * 0.16]);
      wax(c, '#2a2a2a', 3, ring);
      words(c, name, x, y + 8, 9, '#3a3a44', 'hand');
    };
    var drawing = function (c) {
      c.fillStyle = '#fffdf6'; c.fillRect(0, 0, 384, 256);
      scrub(c, '#7cc4ff', -4, 6, 388, 34, 9);
      scrub(c, '#58c24a', -6, 236, 390, 262, 8);
      // our house: a door, four windows, smoke
      wax(c, '#c8402a', 5, [[70, 238], [70, 176], [138, 176], [138, 238], [70, 238]]);
      wax(c, '#8a4a22', 6, [[60, 178], [104, 140], [148, 178], [60, 178]]);
      scrub(c, '#e88a5a', 76, 184, 132, 232, 10);
      wax(c, '#2a5ab8', 5, [[96, 238], [96, 210], [112, 210], [112, 238]]);
      [[78, 184], [118, 184]].forEach(function (q) {
        wax(c, '#f2c21a', 4, [[q[0], q[1]], [q[0] + 13, q[1]], [q[0] + 13, q[1] + 14], [q[0], q[1] + 14], q]);
      });
      wax(c, '#5a5a62', 4, [[126, 158], [126, 144], [134, 144], [134, 164]]);
      // us, and the cat
      person(c, 186, 236, 62, '#e0402f', 'MUM'); person(c, 222, 236, 68, '#2f6fd8', 'DAD');
      person(c, 254, 238, 42, '#e85aa8', 'ME');
      wax(c, '#ff8b1f', 7, [[282, 226], [306, 226]]);
      wax(c, '#ff8b1f', 4, [[284, 228], [284, 240]]);
      wax(c, '#ff8b1f', 4, [[303, 228], [303, 240]]);
      wax(c, '#ff8b1f', 4, [[306, 224], [308, 212], [313, 218], [318, 212], [320, 226], [308, 228]]);
      wax(c, '#ff8b1f', 4, [[282, 226], [274, 208]]);
      words(c, 'KITTY', 298, 250, 9, '#3a3a44', 'hand');
      // a tree, some flowers, the title
      wax(c, '#8a5a2a', 9, [[24, 240], [24, 200]]); scrub(c, '#3fa83a', 6, 160, 44, 202, 9);
      [[158, 240, '#e85aa8'], [340, 240, '#8f48d8'], [360, 238, '#e8352b']].forEach(function (q) {
        wax(c, '#3fa83a', 3, [[q[0], q[1]], [q[0], q[1] - 16]]);
        for (var i = 0; i < 5; i++) wax(c, q[2], 5,
                                        [[q[0], q[1] - 20], [q[0] + Math.cos(i * 1.26) * 5,
                                                             q[1] - 20 + Math.sin(i * 1.26) * 5]]);
      });
      words(c, 'MY FAMLY', 96, 54, 24, '#8f48d8', 'hand'); words(c, 'by Mo age 6', 330, 206, 11, '#3a3a44', 'hand');
    };
    for (var piece = 0; piece < 6; piece++) (function (k) {
      paint('fridge_draw' + k, function (c) {
        c.save(); c.translate(-(k % 3) * 128, -(k < 3 ? 1 : 0) * 128); drawing(c); c.restore();
      });
    })(piece);

    ['MILK', 'EGGS', 'MORE EGGS', 'CHEESE'].forEach(function (item, k) {
      paint('fridge_list' + k, function (c) {
        sheet(c, '#fffef8');
        c.fillStyle = 'rgba(90,150,230,0.4)'; c.fillRect(0, 120, S, 4);
        c.fillStyle = 'rgba(232,53,43,0.5)'; c.fillRect(26, 0, 3, S);
        c.save(); c.translate(0, 64); c.scale(1, 2.5);
        c.strokeStyle = '#3a4a9a'; c.lineWidth = 2; c.strokeRect(8, -7, 13, 13);
        words(c, item, 78, 0, item.length > 6 ? 15 : 21, '#3a4a9a', 'hand', 'center', 92);
        c.restore();
      });
    });
    paint('fridge_milk', function (c) {
      sheet(c, '#ffffff');
      c.fillStyle = '#20242a';
      [[18, 104, 22, 14], [110, 100, 20, 17], [106, 18, 16, 10]].forEach(function (q) {
        c.beginPath();
        c.ellipse(q[0], q[1], q[2], q[3], 0.3, 0, TAU);
        c.fill();
      });
      words(c, 'HAVE YOU SEEN', 64, 14, 12, RED); words(c, 'THIS SLICE?', 64, 28, 13, RED);
      c.fillStyle = '#b9732f'; c.fillRect(40, 40, 48, 50); c.beginPath(); c.arc(50, 42, 11, 0, TAU);
      c.arc(78, 42, 11, 0, TAU); c.fill();
      c.fillStyle = '#f2d39a'; c.fillRect(45, 44, 38, 41);
      words(c, 'last seen: airborne', 64, 104, 10, INK); words(c, 'SEMI-SKIMMED', 64, 119, 9, BLUE);
    });
    paint('fridge_peas', function (c) {
      sheet(c, '#36b45a');
      c.save(); c.scale(1, 1.0);
      c.fillStyle = '#ffffff'; c.beginPath(); c.moveTo(0, 34);
      for (var x = 0; x <= 128; x += 16) c.quadraticCurveTo(x + 8, 22, x + 16, 34);
      c.lineTo(128, 0); c.lineTo(0, 0); c.fill();
      words(c, 'GIVE PEAS', 64, 58, 21, '#ffffff'); words(c, 'A CHANCE', 64, 84, 21, '#eaff9a');
      for (var i = 0; i < 9; i++) {
        c.fillStyle = i % 2 ? '#8ae05a' : '#b4f07a';
        c.beginPath();
        c.arc(10 + i * 14, 112 + (i % 3) * 5, 8, 0, TAU);
        c.fill();
      }
      c.restore();
    });
    paint('fridge_book', function (c) {
      c.clearRect(0, 0, S, S);
      words(c, '1001', 64, 26, 30, '#ffe35a'); words(c, 'THINGS TO DO', 64, 52, 14, '#ffffff');
      words(c, 'WITH TOAST', 64, 70, 17, '#ffffff');
      c.fillStyle = '#b9732f'; c.fillRect(46, 84, 36, 34); c.fillStyle = '#f2d39a'; c.fillRect(50, 88, 28, 27);
    });
    var knight = function (c, x, y, s) {
      c.fillStyle = '#c8d0da'; c.fillRect(x - 14 * s, y - 20 * s, 28 * s, 26 * s);
      c.fillStyle = '#4a5260'; c.fillRect(x - 11 * s, y - 10 * s, 22 * s, 5 * s);
      c.fillStyle = '#e8352b'; c.beginPath(); c.moveTo(x, y - 20 * s);
      c.quadraticCurveTo(x + 16 * s, y - 40 * s, x + 20 * s, y - 16 * s);
      c.lineTo(x + 6 * s, y - 18 * s); c.fill();
      c.fillStyle = '#9aa6b4'; c.fillRect(x - 18 * s, y + 6 * s, 36 * s, 24 * s);
      c.fillStyle = '#ffd21a'; c.fillRect(x - 5 * s, y + 10 * s, 10 * s, 14 * s);
    };
    paint('fridge_cereal1', function (c) {
      sheet(c, '#d8412f'); c.fillStyle = '#ffd21a'; c.beginPath(); c.arc(64, 78, 46, 0, TAU); c.fill();
      words(c, 'KNIGHTY', 64, 17, 20, '#ffffff'); knight(c, 64, 78, 1.2);
    });
    paint('fridge_cereal2', function (c) {
      sheet(c, '#d8412f'); words(c, 'NIBBLES', 64, 17, 20, '#ffffff');
      c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(64, 86, 50, 26, 0, 0, TAU); c.fill();
      for (var i = 0; i < 16; i++) {
        c.strokeStyle = ['#e8a23a', '#ff72b0', '#34b24a', '#1f6fe0'][i % 4];
        c.lineWidth = 5;
        c.beginPath();
        c.arc(28 + (i % 8) * 10.4, 72 + Math.floor(i / 8) * 18 + (i % 2) * 5, 4.4, 0, TAU);
        c.stroke();
      }
    });
    paint('fridge_cereal3', function (c) {
      sheet(c, '#ffd21a'); words(c, 'KNIGHTY NIBBLES', 64, 14, 13, '#d8412f'); knight(c, 30, 72, 0.9);
      words(c, 'NOW WITH', 88, 44, 11, INK); words(c, '100%', 88, 64, 24, '#d8412f'); words(c, 'MORE BOX', 88, 84, 13,
          INK);
      words(c, 'FREE TOY INSIDE!', 64, 114, 12, BLUE);
    });
    paint('fridge_facts', function (c) {
      sheet(c, '#ffffff'); c.strokeStyle = INK; c.lineWidth = 3; c.strokeRect(6, 6, 116, 116);
      words(c, 'NUTRITION', 64, 20, 15);
      [['Crunch', '94%'], ['Air', '40%'], ['Bits at bottom', '100%'], ['Toy', '1'],
       ['Castles', 'up to 1']].forEach(function (row, i) {
        words(c, row[0], 12, 42 + i * 17, 10, INK, '', 'left');
        words(c, row[1], 116, 42 + i * 17, 10, INK, undefined, 'right');
        c.fillStyle = '#9aa0a8'; c.fillRect(10, 50 + i * 17, 108, 1);
      });
    });
  }

  var Rigs = global.Rigs, SM = global.SkyMachines;
  var frame, child, point, hash;
  if (Rigs) { frame = Rigs.frame; child = Rigs.child; point = Rigs.point; hash = Rigs.hash; }
  var lerp = function (a, b, f) { return a + (b - a) * f; };
  var clamp = function (v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); };
  var smooth = function (f) { f = clamp(f, 0, 1); return f * f * (3 - 2 * f); };
  var shade = function (hex, k) {
    var n = parseInt(hex.slice(1), 16), to = k < 0 ? 0 : 255, a = Math.abs(k), out = '#';
    for (var i = 16; i >= 0; i -= 8) out += ('0' + Math.round(((n >> i) & 255) +
                                                              (to - ((n >> i) & 255)) * a).toString(16)).slice(-2);
    return out;
  };
  var play = function (ctx, name, at, vol) { if (ctx && ctx.sound && at) ctx.sound(name, at, vol); };
  var twistOn = function (ctx) { var tw = ctx && ctx.twist ? ctx.twist() : null; return !!(tw && tw.on); };
  var clocks = function (ctx) {
    var now = Rigs.clock();
    return (ctx && ctx.clocks ? ctx.clocks() : null) || { ht: now, hc: now, lc: now, bt: now };
  };
  var near = function (ctx, at, radius, dy) {
    var best = null, bd = radius, list = ctx && ctx.players ? ctx.players() : [];
    for (var i = 0; i < list.length; i++) {
      var q = list[i].pos;
      if (!q) continue;
      var d = Math.hypot(q[0] - at[0], q[2] - at[2]);
      if (d < bd && Math.abs(q[1] - at[1]) < (dy || 14)) { bd = d; best = list[i]; }
    }
    return best;
  };
  /* A word on something: the decal of a sign. */
  var sign = function (text, back, ink, w, h) {
    return 't~' + text + '~' + back + '~' + ink + '~' + Math.max(0.25, w / h).toFixed(2);
  };

  // ============================================================== the machines
  if (SM && Rigs) {
    var of = SM.of, phase = SM.phase, HALF_W = 1.2, HALF_D = 0.9, HEIGHT = 5.4;

    // -------------------------------------------------------------- biscuits
    SM.register('fridge_rafts', Object.create(SM.KINDS.mover));
    /* Three sorts, by turns: custard creams, chocolate fingers' fat cousins,
       pink wafers -- a bite out of one here and there. */
    SM.look('fridge_biscuit', function (pen, m, t) {
      var s = m.s, w = s.size[0], h = s.size[1], d = s.size[2];
      for (var k = 0; k < m.bodies; k++) {
        var f = SM.frame(m, k, t);
        if (!f) continue;
        var sort = (k + m.id) % 3, bob = Math.sin(t * 2.1 + k * 1.9 + m.id) * 0.1;
        f = child(f, [0, bob * 0.6, 0], Math.sin(t * 1.4 + k) * 0.02, 0, Math.cos(t * 1.7 + k * 2) * 0.025);
        if (sort === 0) {
          pen.part(f, 'box', [0, -0.3, 0], [w, 0.6, d], '#e9b867', { st: 1 });
          pen.part(f, 'box', [0, -0.85, 0], [w * 0.94, 0.5, d * 0.92], '#fff3c4');
          pen.part(f, 'box', [0, -h + 0.3, 0], [w, 0.6, d], '#dba655');
          pen.part(f, 'box', [0, 0.03, 0], [w * 0.36, 0.08, d * 0.5], '#d39a48', { ry: PI / 4 });
          for (var q = -1; q <= 1; q += 2) pen.part(f, 'box', [q * w * 0.36, 0.03, 0], [0.5, 0.07, d * 0.8],
                                                    '#d39a48');
        } else if (sort === 1) {
          pen.part(f, 'box', [0, -0.3, 0], [w, 0.6, d], '#6b3a1c', { st: 1 });
          pen.part(f, 'box', [0, -0.85, 0], [w * 0.95, 0.5, d * 0.92], '#3d1e0e');
          pen.part(f, 'box', [0, -h + 0.3, 0], [w, 0.6, d], '#5c3017');
          for (var j = 0; j < 10; j++) pen.part(f, 'box', [(j % 5 - 2) * w * 0.19, 0.03, (j < 5 ? -1 : 1) * d * 0.25],
                                                [0.5, 0.08, 0.5], '#4a2611');
        } else {
          for (var l = 0; l < 4; l++) pen.part(f, 'box', [0, -0.22 - l * 0.42, 0],
                                               [w - (l % 2) * 0.5, 0.42, d - (l % 2) * 0.5], l % 2 ? '#fff0f4' :
                                               '#ff9ec4', { st: l === 0 ? 1 : 0 });
          for (var g = 0; g < 4; g++) pen.part(f, 'box', [(g - 1.5) * w * 0.24, 0.03, 0], [0.24, 0.07, d], '#f07fae');
        }
        // the ripple it pushes along
        pen.part(f, 'box', [0, -h - 0.36, 0], [w + 1.6, 0.06, d + 1.2], '#d8a468', { a: 0.4 });
      }
    });

    // --------------------------------------------------------------- toaster
    SM.register('fridge_toaster', {
      clock: 'hammer',
      init: function (m) { m.bodies = m.s.slices.length; },
      at: function (m, k, t) { return phase(t, m.s.period, (m.s.ph || 0) + m.s.slices[k][3] * m.s.period); },
      pose: function (m, k, t) {
        var q = m.s.slices[k];
        return [q[0], q[1] + SM.keyed(m.s.keys, this.at(m, k, t)), q[2], 0];
      },
      shapes: function (m) { var s = m.s; return [[0, 0, s.w, s.d, -s.h, 0]]; },
      touch: function (m, body, t, dt) {
        var s = m.s, pos = body.pos, mem = of(body, m);
        mem.cool = Math.max(0, (mem.cool || 0) - dt);
        if (mem.cool > 0) return null;
        for (var k = 0; k < m.bodies; k++) {
          var x = this.at(m, k, t);
          if (!(s.pop <= x && x < s.pop + 0.05)) continue;
          var p = this.pose(m, k, t);
          if (Math.abs(pos[0] - p[0]) > s.w / 2 + HALF_W || Math.abs(pos[2] - p[2]) > s.d / 2 + HALF_D ||
              !(-1.5 < pos[1] - p[1] && pos[1] - p[1] < 2.5)) continue;
          var v = SM.thrown(pos, [s.land[0] + (pos[0] - p[0]) * s.fan, s.land[1], s.land[2]], s.secs, 1, dt);
          mem.cool = 2;
          return { fling: [v[0], v[1], v[2], s.secs + 0.4], legs: 0.2, e: 'toast', n: k };
        }
        return null;
      },
      draw: function (pen, m, t, ctx) {
        var s = m.s;
        for (var k = 0; k < m.bodies; k++) {
          var q = s.slices[k], x = this.at(m, k, t), y = SM.keyed(s.keys, x), f = frame([q[0], q[1] + y, q[2]], 0, 1);
          var hot = clamp((x - 0.55) / 0.3, 0, 1), done = x < 0.47 ? 1 - x * 0.7 : 0, brown = Math.max(hot, done);
          var crumb = SM.mix('#f8e0ac', '#c98a3e', brown * 0.9), crust = SM.mix('#b9732f', '#7a4218', brown);
          pen.part(f, 'box', [0, -s.h / 2 - 0.4, 0], [s.w - 1.2, s.h - 0.8, s.d - 0.5], crumb);
          pen.part(f, 'box', [0, -0.4, 0], [s.w, 0.8, s.d], crust, { st: 1 });
          pen.part(f, 'box', [-s.w / 2 + 0.4, -s.h / 2 - 0.4, 0], [0.8, s.h - 0.8, s.d], crust);
          pen.part(f, 'box', [s.w / 2 - 0.4, -s.h / 2 - 0.4, 0], [0.8, s.h - 0.8, s.d], crust);
          // the glow coming up out of the slot, the little arrow of what is next
          if (y < -1) {
            var glow = clamp(-y / 8, 0, 1) * (0.75 + 0.25 * Math.sin(t * 9));
            pen.part(frame([q[0], q[1] - 0.9, q[2]], 0, 1), 'box', [0, 0, 0], [s.w - 0.4, 0.1, s.d + 0.5], '#ff6a1a',
                     { m: 'neon', a: 0.5 * glow });
            pen.part(frame([q[0], q[1] + 2.4, q[2]], 0, 1), 'box', [0, 0, 0], [s.w - 1, 6, s.d - 1], '#ff8a3a',
                     { m: 'neon', a: 0.16 * glow });
          }
          if (x < 0.47) {
            var ready = 0.5 + 0.5 * Math.sin(t * 6);
            pen.part(f, 'chevron', [0, 5 + ready * 0.8, 0], [3.4, 2.6, 0.5], '#ffe03a',
                     { rz: PI, m: 'neon', a: 0.55 });
          }
          // DING, and a cloud of crumbs
          var cycle = Math.floor((t + (s.ph || 0) + q[3] * s.period) / s.period);
          if (x > s.pop && m.st['pop' + k] !== cycle) {
            m.st['pop' + k] = cycle;
            play(ctx, 'ss_fridge_ding', [q[0], q[1], q[2]], 0.9);
          }
          if (x > s.pop && x < s.pop + 0.12) {
            var u = (x - s.pop) / 0.12;
            for (var c = 0; c < 14; c++) {
              var a = hash(c * 3.7 + k) * TAU, r = 2 + u * (6 + hash(c) * 10);
              pen.part(frame([q[0] + Math.cos(a) * r * 1.8, q[1] + 2 + u * 14 * (0.5 + hash(c * 7.1)) - u * u * 9,
                              q[2] + Math.sin(a) * r * 0.5], a + u * 6, 1), 'box', [0, 0, 0], [0.9, 0.5, 0.7],
                       c % 2 ? '#b9732f' : '#f2d39a', { a: 1 - u });
            }
          }
          if (x > 0.5 && x < 0.56 && m.st['down' + k] !== cycle) {
            m.st['down' + k] = cycle;
            play(ctx, 'ss_fridge_clunk', [q[0], q[1], q[2]], 0.6);
          }
        }
      },
      heard: function (m, e, msg, ctx) {
        if (e !== 'toast') return;
        play(ctx, 'ss_fridge_launch', SM.where(ctx, msg), msg.me ? 1 : 0.6);
        if (msg.me && ctx.toast && !m.st.said) { m.st.said = 1; ctx.toast('Ding!', 'good'); }
      }
    });

    // --------------------------------------------------------------- letters
    /* Is the twist on, for the colours?  (A blue one holds; a red one kicks:
       the flip swaps them, and nothing else.) */
    var flipped = function (m) { return m.mix > 0.5; };
    var poleColour = function (m, holds) { return holds !== flipped(m) ? HOLD : KICK; };
    SM.register('fridge_letters', {
      clock: 'beat',
      init: function (m) { m.bodies = m.s.letters.length; m.st.kicked = {}; },
      at: function (m, k, t) { return phase(t, m.s.period, (m.s.ph || 0) + (m.s.letters[k][3] ? 0.5 * m.s.period :
                                                                            0)); },
      kicks: function (m, k, t) { return this.at(m, k, t) < m.s.kick; },
      pose: function (m, k) { var q = m.s.letters[k]; return [q[0], q[1], q[2], 0]; },
      shapes: function (m, k) { return m.s.strokes[k]; },
      touch: function (m, body, t) {
        var s = m.s, pos = body.pos, mem = of(body, m);
        for (var k = 0; k < s.letters.length; k++) {
          var q = s.letters[k];
          if (Math.abs(pos[0] - q[0]) < s.w / 2 + HALF_W * 0.7 && Math.abs(pos[2] - q[2]) < s.d / 2 + HALF_D * 0.7 &&
              -0.6 < pos[1] - q[1] && pos[1] - q[1] < 0.9) {
            if (this.kicks(m, k, t)) return { knock: [0, 1, 32, 13], e: 'kick', n: k };
            mem.letter = k;
            return null;
          }
        }
        return null;
      },
      draw: function (pen, m, t, ctx) {
        var s = m.s, shaking = m.twisted !== m.st.was;
        m.st.was = m.twisted;
        if (shaking) m.st.flip = t;
        for (var k = 0; k < s.letters.length; k++) {
          var q = s.letters[k], x = this.at(m, k, t), kicks = x < s.kick, col = poleColour(m, !kicks);
          // it hums as it is about to change over, and jumps as it does
          var soon = kicks ? clamp((x - s.kick + 0.1) / 0.1, 0, 1) : clamp((x - 0.82) / 0.18, 0, 1);
          var jig = soon * Math.sin(t * 70 + k) * 0.14, hop = kicks ? Math.max(0, 1 - x * 9) * 0.7 : 0;
          var hit = m.st.kicked[k] !== undefined ? Math.max(0, 1 - (t - m.st.kicked[k]) * 2.4) : 0;
          var f = child(frame([q[0], q[1], q[2]], 0, 1), [jig, 0, hop + hit * 1.6], 0, 0, jig * 0.12);
          var paint = s.paints[k];
          for (var i = 0; i < s.strokes[k].length; i++) {
            var b = s.strokes[k][i], top = b[5] > -0.01;
            pen.part(f, 'box', [b[0], (b[4] + b[5]) / 2, b[1]], [b[2], b[5] - b[4], b[3]], paint,
                     { st: top ? 1 : 0 });
            // a gloss down its left side
            if (pen.near && b[2] > 1.4) pen.part(f, 'box', [b[0] - b[2] / 2 + 0.35, (b[4] + b[5]) / 2,
                                                            s.d / 2 + 0.02], [0.3, b[5] - b[4] - 0.6, 0.06],
                                                 shade(paint, 0.45));
          }
          // the pole it is just now: a lit rim round its top, a plate on it
          var pulse = kicks ? 0.75 + 0.25 * Math.sin(t * 22) : 0.6 + 0.2 * Math.sin(t * 3 + k), w2 = s.w / 2 + 0.16,
              d2 = s.d / 2 + 0.16;
          var o = { m: 'neon', a: soon > 0.02 && Math.sin(t * 34) > 0 ? 0.35 : 1 };
          pen.part(f, 'box', [0, -0.28, d2], [w2 * 2, 0.56, 0.34], col, o);
          pen.part(f, 'box', [w2, -0.28, 0], [0.34, 0.56, d2 * 2], col, o);
          pen.part(f, 'box', [-w2, -0.28, 0], [0.34, 0.56, d2 * 2], col, o);
          pen.part(f, 'box', [0, 0.07, 0], [s.w - 1.4, 0.06, s.d - 1.4], col, { m: 'neon', a: 0.34 * pulse });
          // what it is doing to whoever is up there: arrows out, or rings down
          for (var r = 0; r < 3; r++) {
            var u = (t * (kicks ? 2.4 : 0.8) + r / 3) % 1;
            if (kicks) pen.part(f, 'chevron', [0, 1.4, 1 + u * 7], [3.4, 2.2, 0.3], col,
                                { rx: PI / 2, rz: 0, m: 'neon', a: 0.8 * (1 - u) });
            else pen.part(f, 'box', [0, 2.6 - u * 2.4, 0], [(s.w - 2) * (1 - u * 0.5), 0.08,
                                                            (s.d - 2) * (1 - u * 0.5)], col,
                          { m: 'neon', a: 0.3 * Math.sin(u * PI) });
          }
          if (kicks && m.st['k' + k] !== Math.floor(t / s.period + (q[3] ? 0.5 : 0)) && x < 0.1) {
            m.st['k' + k] = Math.floor(t / s.period + (q[3] ? 0.5 : 0));
            if (k === 1 || k === 4) play(ctx, 'ss_fridge_buzz', q, 0.32);
          }
        }
      },
      heard: function (m, e, msg, ctx) {
        if (e !== 'kick') return;
        m.st.kicked[msg.n || 0] = msg.t;
        play(ctx, 'ss_fridge_kick', m.s.letters[msg.n || 0], 0.9);
      }
    });

    // ------------------------------------------- the round magnets, the tape
    /* A round enamel magnet the size of a cartwheel on the door behind each
       point of the chain, blue while it holds and red as it throws. */
    SM.look('fridge_magnet', {
      draw: function (pen, m, t) {
        var s = m.s, def = m.def;
        for (var i = 0; i < s.pts.length; i++) {
          var q = s.pts[i], holds = def.blue(m, i, t), col = poleColour(m, holds), hit = (m.st.hit || {})[i];
          var x = phase(t, s.hold[0], (s.ph || 0) - i * s.hold[2] * s.hold[0]);
          var soon = holds ? clamp((x - s.hold[1] + 0.12) / 0.12, 0, 1) : clamp((x - 0.88) / 0.12, 0, 1);
          var jump = hit !== undefined ? Math.max(0, 1 - (t - hit) * 3) : 0, jig = soon * Math.sin(t * 60 + i) * 0.12;
          var back = q[2] - 5.4, f = frame([q[0] + jig, q[1], back], 0, 1);
          pen.part(f, 'cyl', [0, 0, 0.3], [11.4, 2.2, 11.4], '#2a2e36', { rx: PI / 2 });
          pen.part(f, 'cyl', [0, 0, 1.6 + jump * 0.6], [10.6, 1.2, 10.6], col, { rx: PI / 2 });
          pen.part(f, 'torus', [0, 0, 2.1 + jump * 0.6], [9.4, 1.6, 9.4], '#f6f9fc', { rx: PI / 2 });
          // what is on the enamel: a plain arrow the way it throws
          var to = i + 1 < s.pts.length ? s.pts[i + 1] : s.land, a = Math.atan2(to[1] - q[1], to[0] - q[0]);
          pen.part(child(f, [0, 0, 2.5 + jump], 0, 0, a - PI / 2), 'arrow', [0, 0, 0], [6.2, 6.6, 1.2], '#ffffff',
                   holds ? null : { m: 'neon' });
          // the pull: rings closing on it; the push: rings leaving
          for (var r = 0; r < 4; r++) {
            var u = ((holds ? -1 : 1) * t * (holds ? 0.9 : 1.8) + r / 4) % 1;
            if (u < 0) u += 1;
            pen.part(f, 'torus', [0, 0, 3 + u * 4.6], [5 + u * 7, 0.7, 5 + u * 7], col,
                     { rx: PI / 2, m: 'neon', a: 0.75 * (1 - u) });
          }
          pen.part(f, 'sph', [0, 0, 5.4], [4.4 + jump * 4, 4.4 + jump * 4, 4.4 + jump * 4], col,
                   { m: 'glass', a: 0.16 + 0.3 * jump });
        }
      }
    });
    /* Magnetic tape: brown, with its chevrons running up it. */
    SM.look('fridge_tape', {
      draw: function (pen, m, t) {
        var s = m.s, h = s.y1 - s.p[1], f = frame([s.p[0] + s.n[0] * 0.07, s.p[1], s.p[2] + s.n[1] * 0.07],
                                                  Math.atan2(s.n[0], s.n[1]), 1);
        pen.part(f, 'box', [0, h / 2, 0], [s.w, h, 0.14], '#4a2f24');
        for (var q = -1; q <= 1; q += 2) {
          pen.part(f, 'box', [q * (s.w / 2 - 0.3), h / 2, 0.08], [0.6, h, 0.16], '#ffd21a');
          for (var k = 0; k * 2.4 < h; k++) pen.part(f, 'box', [q * (s.w / 2 - 0.3), k * 2.4 + 0.6, 0.12],
                                                     [0.62, 1.1, 0.14], INK);
        }
        for (var y = 0; y < h - 1; y += 3.2) {
          var u = (y + t * 8) % (h - 1);
          pen.part(f, 'chevron', [0, u + 1, 0.14], [s.w * 0.56, 2.2, 0.3], poleColour(m, true),
                   { m: 'neon', a: 0.85 * Math.min(1, (h - 1 - u) / 3, u / 2 + 0.2) });
        }
      }
    });

    // ------------------------------------------------ the door and the shelf
    var shelfAt = function (m, t) { return SM.keyed(m.s.slide, phase(t, m.s.period, m.s.ph)); };
    var doorAt = function (m, t) { return SM.keyed(m.s.swing, phase(t, m.s.period, m.s.ph)); };
    /* A bottle or a jar standing in one of the door's racks. */
    var bottle = function (pen, f, x, y, z, r, h, col, cap, label, glass) {
      pen.part(f, 'cyl', [x, y + h * 0.34, z], [r * 2, h * 0.68, r * 2], col, glass ? { m: 'glass', a: 0.82 } : null);
      pen.part(f, 'cyl', [x, y + h * 0.78, z], [r * 0.9, h * 0.24, r * 0.9], col, glass ? { m: 'glass', a: 0.82 } :
               null);
      pen.part(f, 'cyl', [x, y + h * 0.94, z], [r * 1.05, h * 0.12, r * 1.05], cap);
      pen.part(f, 'cyl', [x, y + h * 0.36, z], [r * 2.06, h * 0.3, r * 2.06], label);
    };
    SM.register('fridge_door', {
      clock: 'hammer',
      init: function (m) {
        var s = m.s, n = Math.ceil((s.len - 1) / 3.4), step = (s.len - s.th / 2) / n, side = Math.max(step + 0.2,
            s.th * 0.72);
        m.bodies = 2;
        m.beads = [];
        for (var j = 0; j < n; j++) m.beads.push([-(j + 0.5) * step - 0.8, 0, side, side, s.y0, s.y1]);
      },
      pose: function (m, k, t) {
        var s = m.s;
        if (k === 0) return [s.shelf[0], s.shelf[1], s.shelf[2] - (1 - shelfAt(m, t)) * s.reach, 0];
        return [s.hinge[0], s.hinge[1], s.hinge[2], doorAt(m, t) * PI / 2];
      },
      shapes: function (m, k) { var s = m.s; return k === 0 ? [[0, 0, s.shelf[3], s.shelf[4], -1.2, 0]] : m.beads; },
      draw: function (pen, m, t, ctx) {
        var s = m.s, p = this.pose(m, 0, t), w = s.shelf[3], d = s.shelf[4], f = frame(p, 0, 1), out = shelfAt(m, t);
        // the shelf: ribbed glass in a chrome rim, a butter dish and a trifle on it
        pen.part(f, 'box', [0, -0.6, 0], [w, 1.2, d], '#9fd4fa', { st: 1 });
        pen.part(f, 'box', [0, -0.7, d / 2 + 0.35], [w + 1.4, 1.5, 0.7], CHROME, { m: 'metal' });
        pen.part(f, 'box', [0, -0.7, -d / 2 - 0.1], [w + 1.4, 1.5, 0.2], CHROME, { m: 'metal' });
        for (var e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * (w / 2 + 0.35), -0.7, 0], [0.7, 1.5, d], CHROME,
                                                  { m: 'metal' });
        for (var a = 0; a < 5; a++) pen.part(f, 'chevron', [-w / 2 + 6 + a * 6, 0.06, 6], [3.6, 3, 0.1], '#ffffff',
                                             { rx: -PI / 2, m: 'neon', a: 0.5 + 0.3 * Math.sin(t * 5 - a) });
        for (var rail = -1; rail <= 1; rail += 2) pen.part(f, 'box', [rail * (w / 2 - 1), -1.7, 0], [1, 1, d + 10],
                                                           '#8fa6b8', { m: 'metal' });
        // (what stands on it, at the hinge end, out of everybody's way)
        pen.part(f, 'box', [w / 2 - 6, 0.5, 9], [9, 1, 6], '#ffffff');
        pen.part(f, 'box', [w / 2 - 6, 2.2, 9], [6.6, 2.4, 3.6], '#ffe88a');
        pen.part(f, 'cyl', [w / 2 - 7, 3.4, -5], [10, 6.8, 10], '#ffd0dc', { m: 'glass', a: 0.75 });
        pen.part(f, 'cyl', [w / 2 - 7, 7.2, -5], [9.6, 1.4, 9.6], '#fffdf4');
        pen.part(f, 'sph', [w / 2 - 7, 8.6 + Math.sin(t * 7) * (out > 0.02 && out < 0.98 ? 0.3 : 0.05), -5],
                 [2, 2, 2], '#e0203a');

        // the door: its slab, in and out, about its hinge
        var open = doorAt(m, t), L = s.len, th = s.th, g = frame(s.hinge, open * PI / 2, 1), y0 = -166, y1 = s.y1,
            H = y1 - y0, my = (y0 + y1) / 2;
        pen.part(g, 'box', [-L / 2, my, 0.8], [L, H, th - 1.6], MINT_DARK);
        pen.part(g, 'box', [-L / 2, my, th / 2 - 0.8], [L - 4.8, H - 5, 1.6], MINT);
        pen.part(g, 'box', [-L / 2, my, -th / 2 + 0.7], [L - 3, H - 4, 1.4], '#dff2ff');
        pen.part(g, 'box', [-L + 0.6, my, 0], [1.2, H - 1, th - 0.6], CHROME, { m: 'metal' });
        pen.part(g, 'box', [-L / 2, -72.2, th / 2 + 0.25], [L - 4.8, 1.2, 0.5], CHROME, { m: 'metal' });
        pen.part(g, 'box', [-L / 2, -57.8, th / 2 + 0.25], [L - 4.8, 1.2, 0.5], CHROME, { m: 'metal' });
        // its handle, the cord on it goes to somebody's hand
        pen.part(g, 'cyl', [-L + 9, -26, th / 2 + 4.4], [3, 50, 3], CHROME, { m: 'metal' });
        pen.part(g, 'box', [-L + 9, -4, th / 2 + 2], [3, 3, 5], CHROME, { m: 'metal' });
        pen.part(g, 'box', [-L + 9, -48, th / 2 + 2], [3, 3, 5], CHROME, { m: 'metal' });
        // what is stuck on the outside of it
        pen.part(g, 'box', [-30, 26, th / 2 + 0.1], [30, 38, 0.2], '#ffffff', { dec: 'fridge_calendar' });
        pen.part(g, 'cyl', [-30, 43, th / 2 + 0.7], [3, 1, 3], RED, { rx: PI / 2 });
        pen.part(g, 'box', [-56, -22, th / 2 + 0.1], [18, 9, 0.2], YELLOW,
                 { dec: sign('KEEP SHUT', YELLOW, INK, 18, 9) });
        pen.part(g, 'box', [-24, -22, th / 2 + 0.1], [22, 22, 0.2], '#ffffff', { dec: 'fridge_menu' });
        pen.part(g, 'heart', [-54, 12, th / 2 + 0.7], [10, 10, 5], PINK);
        // the racks inside, and what is in them
        var racks = [[-14, 9], [12, 9], [32, 8]], i, k;
        for (i = 0; i < racks.length; i++) {
          var ry = racks[i][0];
          pen.part(g, 'box', [-L / 2 + 1, ry, -th / 2 - 4.4], [L - 9, 1, 8.8], '#f4fbff');
          pen.part(g, 'box', [-L / 2 + 1, ry + 3.2, -th / 2 - 8.6], [L - 9, 4.4, 0.7], '#bfe4ff',
                   { m: 'glass', a: 0.75 });
          pen.part(g, 'box', [-L / 2 + 1, ry + 5.7, -th / 2 - 8.6], [L - 8, 0.8, 1], CHROME, { m: 'metal' });
        }
        var z = -th / 2 - 4.4, clink = open > 0.02 && open < 0.98 ? Math.sin(t * 40) * 0.06 : 0;
        bottle(pen, g, -12 + clink, -13.5, z, 3.4, 22, '#c8281e', '#ffffff', '#fff4d8');            // ketchup
        bottle(pen, g, -21 - clink, -13.5, z, 3.2, 20, '#f2c21a', '#2a8a4a', '#2a8a4a');            // mustard
        bottle(pen, g, -31 + clink, -13.5, z, 3.8, 24, '#fdfdfd', BLUE, '#3a9ff0');                 // milk
        bottle(pen, g, -41 - clink, -13.5, z, 3.6, 24, '#ff9a2a', GREEN, '#ffffff');                // juice
        bottle(pen, g, -51 + clink, -13.5, z, 3.2, 23, '#3a8a4a', YELLOW, '#fff4d8', true);
        bottle(pen, g, -61 - clink, -13.5, z, 3.4, 21, '#7a3a1a', RED, '#ffd21a', true);
        for (k = 0; k < 7; k++) pen.part(g, 'egg', [-12 - k * 7.6, 15.6, z], [5, 6, 5], k % 3 ? '#f8e8d0' :
                                         '#e2b98a');
        pen.part(g, 'box', [-18, 36, z], [20, 7, 7], '#fff8d8'); pen.part(g, 'box', [-18, 40, z], [22, 1.4, 8],
                                                                          '#ffe88a');
        bottle(pen, g, -38, 32.5, z, 3, 16, '#e8f0d0', '#2a8a4a', PINK);
        bottle(pen, g, -46, 32.5, z, 2.6, 14, '#6a2a5a', INK, '#ffffff');
        bottle(pen, g, -56, 32.5, z, 3.2, 16, '#d8f0ff', RED, TEAL, true);
        // creak, clunk
        var cyc = Math.floor((t + (s.ph || 0)) / s.period), x = phase(t, s.period, s.ph),
            at = [s.hinge[0] - 40, s.hinge[1], s.hinge[2] + 20];
        if (x < 0.17 && m.st.opened !== cyc) { m.st.opened = cyc; play(ctx, 'ss_fridge_open', at, 0.9); }
        if (x > 0.87 && m.st.shut !== cyc) { m.st.shut = cyc; play(ctx, 'ss_fridge_shut', at, 1); }
        if (x > 0.1 && x < 0.2 && m.st.slid !== cyc) { m.st.slid = cyc; play(ctx, 'ss_fridge_slide', p, 0.7); }
        if (x > 0.63 && x < 0.7 && m.st.back !== cyc) { m.st.back = cyc; play(ctx, 'ss_fridge_slide', p, 0.7); }
      },
      heard: function (m, e, msg, ctx) {
        if (e === 'shove' && msg.n === 1) {
          play(ctx, 'ss_fridge_shut', SM.where(ctx, msg), 0.8);
          if (msg.me && ctx.toast) ctx.toast('Swatted by the fridge door!', 'bad');
        } else if (e === 'ride' && msg.me) play(ctx, 'sm_board', SM.where(ctx, msg), 0.6);
      }
    });

    // --------------------------------------------------------------- runners
    SM.register('fridge_runner', {
      clock: 'laser',
      init: function (m) {
        m.far = Math.max.apply(null, m.s.cums.map(function (c) { return c[c.length - 1]; }));
        m.seq = m.s.seq || m.s.paths.map(function (_, i) { return i; });
      },
      going: function (m, t) {
        var s = m.s, u = t + (s.ph || 0), now = Math.floor(u / s.period),
            back = Math.floor(m.far / (s.v * s.period)) + 1,
            out = [];
        for (var j = now - back; j <= now; j++) {
          var path = m.seq[SM.mod(j, m.seq.length)], gone = (u - j * s.period) * s.v, c = s.cums[path];
          if (gone >= 0 && gone < c[c.length - 1]) out.push([j, path, gone]);
        }
        return out;
      },
      place: function (m, path, gone) {
        var s = m.s, pts = s.paths[path], cum = s.cums[path], p = SM.along(pts, cum, gone);
        var a = SM.along(pts, cum, gone - 0.6), b = SM.along(pts, cum, gone + 0.6), dx = b[0] - a[0],
            dz = b[2] - a[2],
            d = Math.hypot(dx, dz);
        if (s.hop) p[1] += Math.abs(Math.sin(PI * gone / s.hop[0])) * s.hop[1];
        return { p: p, dx: d > 1e-6 ? dx / d : 0, dz: d > 1e-6 ? dz / d : 0 };
      },
      touch: function (m, body, t) {
        var s = m.s, pos = body.pos, list = this.going(m, t);
        for (var i = 0; i < list.length; i++) {
          var q = this.place(m, list[i][1], list[i][2]), p = q.p;
          if (!(p[1] - HEIGHT + 0.3 < pos[1] && pos[1] < p[1] + 2 * s.r - 0.2)) continue;
          var ox = pos[0] - p[0], oz = pos[2] - p[2], way = null;
          if (!q.dx && !q.dz) {
            var d = Math.hypot(ox, oz);
            if (d < s.r + 1.2) way = d > 1e-6 ? [ox / d, oz / d] : [1, 0];
          } else if (Math.abs(ox * q.dx + oz * q.dz) < s.r + 1 && Math.abs(ox * q.dz - oz * q.dx) < s.w +
                     0.9) way = [q.dx, q.dz];
          if (way) return { knock: [way[0], way[1], s.force || 34, s.up || 15], e: 'bowled',
                            n: SM.mod(list[i][0], 64) };
        }
        return null;
      },
      draw: function (pen, m, t) {
        var s = m.s, def = this;
        this.going(m, t).forEach(function (r) {
          var q = def.place(m, r[1], r[2]), f = frame(q.p, Math.atan2(q.dx, q.dz), 1);
          pen.part(f, 'sph', [0, s.r, 0], [s.r * 2, s.r * 2, s.r * 2], '#c8c8d0');
        });
      },
      heard: function (m, e, msg, ctx) { if (e === 'bowled') play(ctx, 'ss_fridge_bowl', SM.where(ctx, msg), 0.9); }
    });
    /* A look for a runner: ``one(pen, f, r)`` draws one of them, ``f`` its frame
       with its foot at the origin going along +z, ``r`` what there is to know:
       {s, gone, j, t, last (how far its line goes)}. */
    var runs = function (name, one, heard) {
      SM.look(name, {
        draw: function (pen, m, t, ctx) {
          var s = m.s, list = m.def.going(m, t);
          for (var i = 0; i < list.length; i++) {
            var q = m.def.place(m, list[i][1], list[i][2]), c = s.cums[list[i][1]];
            if (q.dx || q.dz) m.st['yaw' + SM.mod(list[i][0], 8)] = Math.atan2(q.dx, q.dz);
            one(pen, frame(q.p, m.st['yaw' + SM.mod(list[i][0], 8)] || 0, 1), { s: s, gone: list[i][2], j: list[i][0],
                                                                                path: list[i][1], t: t, last: c[c.length - 1], m: m, ctx: ctx, up: !q.dx && !q.dz });
          }
        },
        heard: heard
      });
    };
    var WAX = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, PINK, TEAL];
    runs('fridge_crayon', function (pen, f, r) {
      // a stub of wax crayon on its side, rolling
      var col = WAX[SM.mod(r.j * 3, WAX.length)], R = r.s.r, w = r.s.w * 2, g = child(f, [0, R, 0], r.gone / R, 0, 0);
      pen.part(g, 'cyl', [0, 0, 0], [R * 2, w * 0.86, R * 2], col, { rz: PI / 2 });
      pen.part(g, 'cyl', [-w * 0.05, 0, 0], [R * 2.1, w * 0.5, R * 2.1], shade(col, -0.25), { rz: PI / 2 });
      pen.part(g, 'cone', [w * 0.52, 0, 0], [R * 1.7, w * 0.22, R * 1.7], col, { rz: -PI / 2 });
      for (var k = 0; k < 4; k++) {
        var a = k * PI / 2;
        pen.part(g, 'box', [-w * 0.05, Math.cos(a) * R * 1.04, Math.sin(a) * R * 1.04], [w * 0.5, 0.12, 0.4],
                 k ? '#2a2a32' : '#ffffff', { rx: a });
      }
    });
    runs('fridge_bandage', function (pen, f, r) {
      // a roll of bandage unrolling as it comes, smaller as it goes
      var left = 1 - r.gone / r.last, R = r.s.r * (0.55 + 0.45 * left), w = r.s.w * 2,
          g = child(f, [0, R, 0], r.gone / R, 0, 0);
      pen.part(g, 'cyl', [0, 0, 0], [R * 2, w, R * 2], '#fbf3dc', { rz: PI / 2 });
      pen.part(g, 'cyl', [0, 0, 0], [R * 0.8, w + 0.1, R * 0.8], '#b89a6a', { rz: PI / 2 });
      for (var k = 0; k < 5; k++) pen.part(g, 'cyl', [(k - 2) * w * 0.2, 0, 0], [R * 2.05, 0.08, R * 2.05], '#d8c89c',
                                           { rz: PI / 2 });
      for (var j = 1; j < 9; j++) {
        if (j * 2 > r.gone) break;
        pen.part(f, 'box', [Math.sin(r.gone * 0.4 + j) * 0.15, 0.05, -j * 2], [w * 0.92, 0.06, 2.02], '#f4ead0',
                 { a: 1 - j * 0.1 });
      }
    });
    /* Animals are blocks. */
    var mouse = function (pen, f, t, fast, col, hat) {
      var bob = fast ? Math.abs(Math.sin(t * 22)) * 0.14 : 0, g = child(f, [0, bob, 0], 0, 0, 0);
      pen.part(g, 'box', [0, 0.95, -0.1], [1.5, 1.3, 2.4], col);
      pen.part(g, 'box', [0, 0.8, -0.1], [1.2, 1.2, 1.9], shade(col, 0.3));
      pen.part(g, 'box', [0, 1.35, 1.35], [1.1, 1.0, 1.1], col);
      pen.part(g, 'box', [0, 1.15, 2.05], [0.6, 0.55, 0.5], shade(col, 0.2));
      pen.part(g, 'box', [0, 1.2, 2.36], [0.28, 0.24, 0.2], '#ff8aa8');
      for (var q = -1; q <= 1; q += 2) {
        pen.part(g, 'box', [q * 0.62, 2.1, 1.1], [0.72, 0.8, 0.18], shade(col, -0.12));
        pen.part(g, 'box', [q * 0.62, 2.1, 1.2], [0.46, 0.54, 0.06], '#ffb0c0');
        pen.part(g, 'box', [q * 0.34, 1.5, 1.92], [0.2, 0.26, 0.08], INK);
        for (var z = 0; z < 2; z++) pen.part(child(g, [q * 0.5, 0.5, z ? 0.8 : -0.9],
                                                   fast ? Math.sin(t * 34 + z * PI + q) * 0.8 : 0, 0, 0), 'box',
                                             [0, -0.28, 0], [0.32, 0.6, 0.4], '#ffb0c0');
      }
      var tail = child(g, [0, 1.0, -1.3], 0, 0, 0);
      for (var k = 0; k < 4; k++) {
        pen.part(tail, 'box', [0, 0, -0.35], [0.2, 0.2, 0.8], '#ff9ab4');
        tail = child(tail, [0, 0, -0.7], 0.12, Math.sin(t * 9 - k) * 0.35, 0);
      }
      if (hat) pen.part(g, 'box', [0, 2.05, 1.3], [0.9, 0.5, 0.9], hat);
    };
    runs('fridge_mouse', function (pen, f, r) {
      mouse(pen, f, r.t, true, ['#9a8f88', '#c8b8a0', '#7a7078'][SM.mod(r.j, 3)]);
      // every other one has got what it came for
      if (SM.mod(r.j, 2)) pen.part(f, 'wedge', [0, 2.6 + Math.sin(r.t * 20) * 0.08, 0.1], [1.4, 1, 1.8], '#ffd24a');
    });
    runs('fridge_pea', function (pen, f, r) {
      var R = r.s.r, hop = Math.abs(Math.sin(r.gone * 0.32)) * 0.5, g = child(f, [0, R + hop, 0], r.gone / R, 0, 0);
      pen.part(g, 'sph', [0, 0, 0], [R * 2, R * 2, R * 2], '#6fce3f');
      pen.part(g, 'sph', [0.2, R * 0.36, 0.2], [R * 1.5, R * 1.4, R * 1.5], '#9be86a');
      pen.part(g, 'sph', [R * 0.4, -R * 0.5, R * 0.3], [R * 1.1, R * 0.9, R * 1.1], '#eefaff', { a: 0.8 });
      pen.part(g, 'sph', [-R * 0.5, 0.1, -R * 0.5], [R * 0.9, R * 0.8, R * 0.9], '#eefaff', { a: 0.7 });
      pen.part(f, 'box', [0, 0.04, -2.2], [R * 1.1, 0.04, 3.4], '#ffffff', { a: 0.4 });
    });
    runs('fridge_bunny', function (pen, f, r) {
      // a dust bunny: boxes of fluff, ears, a clothes peg it has picked up
      var up = Math.abs(Math.sin(PI * r.gone / r.s.hop[0])), squash = 1 - 0.22 * Math.max(0, 1 - up * 3),
          g = child(f, [0, 0, 0], (0.5 - up) * 0.3, 0, 0);
      var fluff = ['#c8c6ba', '#b4b2a6', '#d8d6cb', '#a8a69a'];
      pen.part(g, 'box', [0, 1.7 * squash, -0.3], [3.2, 2.9 * squash, 3.6], fluff[SM.mod(r.j, 2)]);
      for (var k = 0; k < 9; k++) {
        pen.part(g, 'box', [(hash(k * 3.1 + 1) - 0.5) * 3, (0.7 + hash(k * 5.7) * 2.3) * squash,
                            (hash(k * 7.9) - 0.5) * 3.4 - 0.3], [1.3, 1.2, 1.3], fluff[k % 4],
                 { rx: k, ry: k * 2 + Math.sin(r.t * 3 + k) * 0.1 });
      }
      pen.part(g, 'box', [0, 2.9 * squash, 1.7], [2.1, 1.9, 1.8], fluff[2]);
      for (var q = -1; q <= 1; q += 2) {
        pen.part(child(g, [q * 0.55, 3.8 * squash, 1.4], -0.3 - up * 0.5, 0, -q * 0.14), 'box', [0, 1.1, 0],
                 [0.62, 2.4, 0.4], fluff[0]);
        pen.part(g, 'box', [q * 0.5, 3.1 * squash, 2.62], [0.34, 0.44, 0.1], INK);
        pen.part(g, 'box', [q * 0.8, 0.4, 1.1], [0.8, 0.8, 1.2], fluff[1]);
        pen.part(g, 'box', [q * 1.0, 0.45, -1.2], [0.9, 0.9, 1.9], fluff[3]);
      }
      pen.part(g, 'box', [0, 2.6 * squash, 2.66], [0.36, 0.26, 0.12], '#e89ab0');
      if (SM.mod(r.j, 3) === 0) pen.part(g, 'box', [0.9, 3.4 * squash, -0.6], [0.5, 1.9, 0.5], WAX[SM.mod(r.j, 8)],
                                         { rz: 0.6 });
      for (var p = 0; p < 4; p++) {
        var u = clamp(1 - up * 1.5, 0, 1);
        pen.part(f, 'box', [Math.cos(p * 1.6) * (2 + up * 3), 0.3, Math.sin(p * 1.6) * (2 + up * 3)], [0.9, 0.5, 0.9],
                 '#d8d6cb', { a: 0.5 * u });
      }
    });
  }

  // ============================================================== the scenery
  if (Rigs) {
    var Folk = function () { return global.SkySprintFolk; };
    var reg = Rigs.register;
    /* What the great door is up to just now, for whoever has to do with it. */
    var theDoor = function (ctx, t) {
      var list = ((ctx && ctx.extra ? ctx.extra() : null) || {}).machines || [], c = clocks(ctx),
          now = ctx && ctx.clocks ? c.hc : t;
      for (var i = 0; i < list.length; i++) {
        if (list[i].k !== 'fridge_door' || !SM) continue;
        var s = list[i], x = SM.phase(now, s.period, s.ph);
        return { s: s, x: x, open: SM.keyed(s.swing, x), out: SM.keyed(s.slide, x) };
      }
      return { s: null, x: 0, open: 1, out: 1 };
    };

    // ------------------------------------------------------------ the people
    /* A dressing gown on the frames a mannequin gives back: striped, belted,
       down to the shins. */
    var gown = function (pen, fr, dec, trim) {
      pen.part(fr.trunk, 'rbox', [0, 1.16, 0.02], [2.16, 1.7, 1.3], '#e9f1ff', { dec: dec, dw: 1 });
      pen.part(fr.trunk, 'rbox', [0, 0.18, 0.02], [2.2, 0.36, 1.36], trim);
      pen.part(fr.trunk, 'box', [0, 1.5, 0.66], [0.5, 1.0, 0.1], '#ffffff');
      pen.part(fr.pelvis, 'rbox', [0, -0.6, 0], [2.24, 1.7, 1.36], '#e9f1ff', { dec: dec, dw: 1 });
      ['l', 'r'].forEach(function (k) {
        if (fr.arm && fr.arm[k]) pen.part(fr.arm[k], 'rbox', [0, -0.78, 0], [1.0, 1.7, 1.12], '#e9f1ff',
                                          { dec: dec, dw: 1 });
      });
    };
    /* Somebody enormous: they have tied the cord of their dressing gown to the
       fridge door, and tug it open to see whether there is anything new; lean
       to look; sigh; let go. */
    reg('fridge_giant', function (spec) {
      var head = 0, said = -1;
      return {
        radius: 420,
        update: function (dt, t, ctx) {
          var d = theDoor(ctx, t);
          head = Rigs.approach(head, d.open > 0.6 ? 1 : 0, 3, dt);
          var cyc = Math.floor(t / 10.4);
          if (d.x > 0.72 && d.x < 0.8 && said !== cyc) {
            said = cyc;
            if (cyc % 3 === 0) play(ctx, 'ss_fridge_sigh', [spec.p[0], spec.p[1] + 190, spec.p[2]], 0.8);
          }
        },
        draw: function (pen, t, ctx) {
          var F = Folk();
          if (!F) return;
          var d = theDoor(ctx, t), s = spec.s || 40, f = frame(spec.p, spec.yaw || 0, 1), pull = d.open;
          var tug = d.x < 0.17 ? Math.sin(d.x / 0.17 * PI) : 0, sip = Math.max(0, Math.sin(t * 0.31)) > 0.86 ? 1 : 0;
          var o = { scale: s, t: t, lean: 0.05 + head * 0.12 - tug * 0.14, twist: 0.1 - pull * 0.24,
                    sway: Math.sin(t * 0.7) * 0.015, nod: 0.1 + head * 0.06 + (d.x > 0.68 && d.x < 0.95 ? 0.22 : 0),
                    turn: 0.18 * Math.sin(t * 0.5) * head, tilt: 0.05 * Math.sin(t * 0.4), ll: 0.02, rl: -0.02,
                    bob: Math.sin(t * 1.1) * 0.012, aimR: [-1.0 - pull * 0.5, 1.15 + tug * 0.2, 1.9 - pull * 1.5],
                    aimL: sip ? [0.5, 2.4, 1.1] : [1.5, 0.9, 1.35], hat: F.HATS.nightcap, hatColour: RED,
                    band: '#fffaf0' };
          var fr = F.person(pen, f, o);
          if (!fr) return;
          gown(pen, fr, 'fridge_robe', RED);
          // a mug, bunny slippers
          pen.part(fr.hand.l, 'cyl', [0, 0.2, 0.3], [0.72, 0.8, 0.72], YELLOW);
          pen.part(fr.hand.l, 'cyl', [0, 0.61, 0.3], [0.6, 0.02, 0.6], '#4a2410');
          var feet = F.feet ? F.feet(fr, o) : [];
          feet.forEach(function (g, k) {
            pen.part(g, 'box', [0, 0.1, 0.2], [1.24, 0.56, 1.7], PINK);
            pen.part(g, 'box', [-0.3, 0.6, 0.5], [0.26, 0.7, 0.16], PINK, { rx: -0.4 + Math.sin(t * 2 + k) * 0.05 });
            pen.part(g, 'box', [0.3, 0.6, 0.5], [0.26, 0.7, 0.16], PINK, { rx: -0.4 - Math.sin(t * 2 + k) * 0.05 });
          });
          // the cord: from that hand to the handle, tight when it pulls
          if (d.s) {
            var hinge = d.s.hinge, L = d.s.len, a = d.open * PI / 2, ox = -L + 9, oz = d.s.th / 2 + 6;
            var at = [hinge[0] + ox * Math.cos(a) + oz * Math.sin(a), hinge[1] - 14, hinge[2] - ox * Math.sin(a) +
                      oz * Math.cos(a)];
            var from = point(fr.hand.r, [0, 0, 0]), n = 14, slack = d.x < 0.2 ? 2 : (d.x < 0.7 ? 8 : 26), prev = from;
            for (var k = 1; k <= n; k++) {
              var u = k / n, q = [lerp(from[0], at[0], u), lerp(from[1], at[1], u) - Math.sin(u * PI) * slack,
                                  lerp(from[2], at[2], u)];
              pen.rod(prev, q, 1.5, k % 2 ? RED : '#c4241c', null);
              prev = q;
            }
            for (var w = 0; w < 3; w++) pen.part(frame([at[0], at[1] - w * 1.6 + 1.6, at[2]], a, 1), 'torus',
                                                 [0, 0, 0], [5.4, 3, 5.4], RED);
            pen.part(frame([at[0], at[1] - 6, at[2]], a, 1), 'box', [0, 0, 1.6], [1.6, 9, 1.6], RED,
                     { rx: 0.2 + Math.sin(t * 3) * 0.1 });
          }
        }
      };
    });
    reg('fridge_reader', function (spec) {
      return {
        radius: 420,
        draw: function (pen, t) {
          var F = Folk();
          if (!F) return;
          var peek = clamp(Math.sin(t * 0.23) * 4 - 3, 0, 1), s = spec.s || 40;
          var o = { scale: s, t: t, sit: 'chair', seat: (spec.seat || 66) / s, aimL: [0.95, 1.7 - peek * 0.9, 2.0],
                    aimR: [-0.95, 1.7 - peek * 0.9, 2.0], nod: 0.12 - peek * 0.2, turn: peek * 0.5, lean: 0.03 };
          var fr = F.person(pen, frame(spec.p, spec.yaw || 0, 1), o);
          if (!fr) return;
          gown(pen, fr, null, TEAL);
          var g = child(fr.trunk, [0, 2.0 - peek * 0.95, 2.0], -0.12 + peek * 0.5, 0, 0);
          for (var q = -1; q <= 1; q += 2) pen.part(child(g, [0, 0, 0], 0, q * (0.16 + Math.sin(t * 1.3) * 0.02), 0),
                                                    'box', [q * 0.86, 0, 0], [1.7, 2.3, 0.05], '#f6f1e2',
                                                    { dec: 'fridge_news' });
        }
      };
    });
    reg('fridge_child', function (spec) {
      return {
        radius: 380,
        draw: function (pen, t) {
          var F = Folk();
          if (!F) return;
          var s = spec.s || 27, no = Math.sin(t * 0.4) > 0.3 ? Math.sin(t * 6) * 0.5 : 0,
              fly = Math.max(0, Math.sin(t * 1.2));
          var o = { scale: s, t: t, sit: 'chair', seat: (spec.seat || 66) / s, turn: no, nod: 0.1,
                    aimR: [-0.6, 1.5 + fly * 0.9, 1.9], aimL: [1.1, 0.7, 1.6], hat: 'beanie', hatColour: GREEN,
                    band: YELLOW };
          var fr = F.person(pen, frame(spec.p, spec.yaw || 0, 1), o);
          if (!fr) return;
          pen.part(fr.trunk, 'rbox', [0, 1.1, 0.04], [2.1, 1.5, 1.2], YELLOW);
          pen.part(fr.hand.r, 'box', [0, 0.5, 0.3], [0.14, 1.6, 0.1], CHROME, { m: 'metal', rx: 0.6 });
          pen.part(fr.hand.r, 'sph', [0, 1.2, 0.85], [0.5, 0.16, 0.66], CHROME, { m: 'metal' });
          // the toast soldier that got away
          var u = (t * 0.35) % 1, q = point(fr.trunk, [-0.6, 2.4 + Math.sin(u * PI) * 3, 2.4 + u * 5]);
          pen.part(frame(q, t * 5, 1), 'box', [0, 0, 0], [5, 3, 14], '#e2b46a', { rx: t * 7, a: u < 0.96 ? 1 : 0 });
        }
      };
    });

    // --------------------------------------------------------------- the cat
    /* The cat at the window, all blocks: its eyes go where the nearest racer
       goes; now and then a paw on the glass. */
    reg('fridge_cat', function (spec) {
      var look = [0, 0], paw = 0, seen = -9;
      return {
        radius: 300, blocks: true,
        update: function (dt, t, ctx) {
          var q = near(ctx, spec.p, 400, 300), to = q ? [clamp((q.pos[2] - spec.p[2]) / 90, -1, 1),
                                                         clamp((q.pos[1] - spec.p[1] - 40) / 70, -1, 1)] :
              [Math.sin(t * 0.4), Math.sin(t * 0.27) * 0.5];
          look[0] = Rigs.approach(look[0], to[0], 3, dt); look[1] = Rigs.approach(look[1], to[1], 3, dt);
          paw = Rigs.approach(paw, Math.sin(t * 0.37) > 0.72 ? 1 : 0, 5, dt);
          if (paw > 0.9 && t - seen > 14) { seen = t; play(ctx, 'ss_fridge_meow', spec.p, 0.5); }
        },
        draw: function (pen, t) {
          var s = (spec.s || 30) / 10, f = frame(spec.p, spec.yaw || 0, s), col = '#f0913a', dark = '#cf6f20',
              white = '#fff6ea';
          pen.part(f, 'box', [0, 3, -4], [16, 14, 10], col); pen.part(f, 'box', [0, 1, 0.6], [9, 9, 2], white);
          var h = child(f, [0, 12.6, 0], -look[1] * 0.12, look[0] * 0.24, Math.sin(t * 0.5) * 0.05);
          pen.part(h, 'box', [0, 0, 0], [15, 12, 10], col);
          for (var i = 0; i < 3; i++) pen.part(h, 'box', [(i - 1) * 2.6, 5, 3.2], [1.2, 3.4, 4.2], dark);
          pen.part(h, 'box', [0, -2.8, 5.6], [7.4, 5, 3], white);
          pen.part(h, 'box', [0, -1, 7.4], [1.8, 1.3, 0.8], '#ff8aa0');
          var blink = (t % 4.3) < 0.14 ? 0.1 : 1;
          for (var q = -1; q <= 1; q += 2) {
            var ear = child(h, [q * 5, 7.6, 0], 0, 0, -q * (0.16 + (Math.sin(t * 1.7 + q) > 0.95 ? 0.3 : 0)));
            pen.part(ear, 'box', [0, 0, 0], [4.4, 5, 2.2], col);
            pen.part(ear, 'box', [0, 2.8, 0], [2.4, 2, 2], col);
            pen.part(ear, 'box', [0, -0.2, 1.2], [2.6, 3, 0.4], '#ffb0a0');
            pen.part(h, 'box', [q * 3.7, 1.5, 5.1], [4.2, 4.2 * blink, 0.6], '#e6f26a', { m: 'neon' });
            pen.part(h, 'box', [q * 3.7 + look[0] * 0.9, 1.5 + look[1] * 0.7, 5.5], [1.3, 3.6 * blink, 0.4], INK);
            for (var w = 0; w < 2; w++) pen.part(h, 'box', [q * 7, -2.4 - w * 1.4, 6], [6.5, 0.24, 0.24], '#ffffff',
                                                 { rz: q * (0.1 - w * 0.18) });
            var up = q > 0 ? paw : 0;
            pen.part(child(f, [q * 5.6, -1 + up * 11, 2 + up * 2], 0, 0, Math.sin(t * 9) * 0.1 * up), 'box',
                     [0, 0, 0], [4.4, 9, 4], q > 0 && up > 0.5 ? white : col);
            if (up > 0.4) for (var b = -1; b <= 1; b++) pen.part(f, 'box', [q * 5.6 + b * 1.3, 11.6 * up + 1.6,
                                                                            4.2 + up * 2], [0.9, 1.1, 0.3],
                                                                 '#ff9aa8');
          }
          var tail = child(f, [9, 0, -6], 0, 0, -0.5);
          for (var k = 0; k < 5; k++) {
            pen.part(tail, 'box', [0, 2, 0], [2.6, 4.4, 2.6], k > 3 ? white : (k % 2 ? dark : col));
            tail = child(tail, [0, 3.8, 0], 0, 0, Math.sin(t * 1.6 - k * 0.6) * 0.3);
          }
        }
      };
    });

    // ------------------------------------------------- the room: air and light
    reg('fridge_curtain', function (spec) {
      var w = spec.w || 40, h = spec.h || 150, side = spec.side || 1, seed = spec.seed || 0, n = 6;
      return {
        radius: h,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'cyl', [-side * w * 0.5, 2, 0], [3, w * 2.6, 3], '#a86f3c', { rz: PI / 2 });
          for (var i = 0; i < n; i++) {
            var x = -side * (i + 0.5) * w / n, blow = (Math.sin(t * 0.9 + seed + i * 0.5) * 0.5 + 0.5) * (i / n);
            for (var j = 0; j < 4; j++) {
              var y = -(j + 0.5) * h / 4, out = blow * (j + 1) * 3.4 + Math.sin(i * 1.7) * 1.6;
              pen.part(f, 'box', [x + side * blow * j, y, out], [w / n + 0.6, h / 4 + 0.4, 1.4], i % 2 ? '#fff6e8' :
                       '#ffdede', { rx: -blow * 0.06 * (j + 1) });
              if ((i + j) % 2 === 0) pen.part(f, 'box', [x + side * blow * j, y, out + 0.9], [3, 3, 0.3], '#ff8a8a',
                                              { rz: PI / 4 });
            }
          }
        }
      };
    });
    reg('fridge_sunbeams', function (spec) {
      var L = spec.len || 300;
      return {
        radius: 400,
        draw: function (pen, t) {
          for (var i = 0; i < 5; i++) {
            var z = (i - 2) * spec.w / 5, wob = 0.7 + 0.3 * Math.sin(t * 0.3 + i * 1.9);
            var a = [spec.p[0], spec.p[1] + 30, spec.p[2] + z], b = [spec.p[0] + L, spec.p[1] - 190,
                                                                     spec.p[2] + z - 110];
            pen.rod(a, b, 15 + (i % 2) * 9, '#ffe9a8', { a: 0.055 * wob, m: 'neon' }, 'box');
          }
        }
      };
    });
    reg('fridge_motes', function (spec) {
      var n = spec.n || 60, R = spec.r || 120;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var x = (hash(i * 1.3) - 0.5) * 2 * R, z = (hash(i * 2.9) - 0.5) * 1.5 * R,
                y = ((hash(i * 4.1) * 120 - t * (0.6 + hash(i) * 0.9)) % 120 + 120) % 120 - 50;
            var s = 0.22 + hash(i * 6.7) * 0.34, gl = 0.35 + 0.35 * Math.sin(t * 1.3 + i * 2.1);
            pen.part(frame([spec.p[0] + x + Math.sin(t * 0.4 + i) * 5, spec.p[1] + y,
                            spec.p[2] + z + Math.cos(t * 0.3 + i) * 5], i + t * 0.4, 1), 'box', [0, 0, 0], [s, s, s],
                     '#fff3c0', { m: 'neon', a: gl });
          }
        }
      };
    });
    reg('fridge_lamp', function (spec) {
      return {
        radius: 160,
        draw: function (pen, t) {
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], Math.sin(t * 0.7) * 0.012, 0, Math.cos(t * 0.6) * 0.016);
          pen.part(f, 'cyl', [0, -26, 0], [1.4, 52, 1.4], INK);
          pen.part(f, 'cone', [0, -58, 0], [52, 22, 52], RED); pen.part(f, 'cyl', [0, -69, 0], [52, 1.6, 52],
                                                                        '#fff8e8');
          pen.part(f, 'sph', [0, -68, 0], [16, 14, 16], '#fff2b8', { m: 'neon' });
        }
      };
    });

    // ------------------------------------------------------ the fitted kitchen
    /* Puffs going up: a kettle's, the coffee's, a slice of toast's. */
    var steam = function (pen, at, t, n, rise, size, seed, a, col) {
      for (var i = 0; i < n; i++) {
        var u = (t * 0.32 + hash(i * 3.3 + seed)) % 1, s = size * (0.4 + u);
        pen.part(frame([at[0] + Math.sin(t * 0.8 + i * 2 + seed) * size * 0.5 * u, at[1] + u * rise,
                        at[2] + Math.cos(t * 0.7 + i * 1.7) * size * 0.5 * u], i, 1), 'sph', [0, 0, 0],
                 [s, s * 0.9, s], col || '#ffffff', { a: (a || 0.3) * Math.sin(Math.min(1, u * 1.15) * PI),
                                                      m: 'glass' });
      }
    };
    reg('fridge_kettle', function (spec) {
      return {
        radius: 80,
        draw: function (pen, t) {
          var boil = 0.6 + 0.4 * Math.sin(t * 0.2);
          steam(pen, spec.p, t * (1 + boil), 9, 46, 14, 2, 0.34 * boil);
        }
      };
    });
    reg('fridge_clock', function (spec) {
      var R = spec.r || 20;
      return {
        radius: 80,
        draw: function (pen) {
          var f = frame(spec.p, spec.yaw || 0, 1), now = new Date(), sec = now.getSeconds(),
              min = now.getMinutes() + sec / 60, hr = now.getHours() % 12 + min / 60;
          pen.part(f, 'cyl', [0, 0, 1.4], [R * 2, 1.4, R * 2], '#fffdf4', { rx: PI / 2 });
          for (var k = 0; k < 12; k++) {
            var a = k / 12 * TAU;
            pen.part(f, 'box', [Math.sin(a) * R * 0.82, Math.cos(a) * R * 0.82, 2.3], [k % 3 ? 1 : 2, k % 3 ? 2.4 : 4,
                0.4], INK, { rz: -a });
          }
          var hand = function (ang, len, w, col, z) {
            pen.part(child(f, [0, 0, z], 0, 0, -ang), 'box', [0, len / 2 - 1, 0], [w, len, 0.4], col);
          };
          hand(hr / 12 * TAU, R * 0.52, 1.8, INK, 2.7);
          hand(min / 60 * TAU, R * 0.76, 1.3, INK, 3.0);
          hand(sec / 60 * TAU, R * 0.8, 0.5, RED, 3.3);
          pen.part(f, 'cyl', [0, 0, 3.4], [2.6, 0.8, 2.6], RED, { rx: PI / 2 });
        }
      };
    });
    /* Seven strokes a digit: 12:00, and it has been since they had it put in. */
    var SEG = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc',
                8: 'abcdefg', 9: 'abfgcd' };
    var digit = function (pen, f, x, n, s, col) {
      var at = { a: [0, 2, 1.6, 0.4], g: [0, 0, 1.6, 0.4], d: [0, -2, 1.6, 0.4], b: [1, 1, 0.4, 1.6],
                 c: [1, -1, 0.4, 1.6], f: [-1, 1, 0.4, 1.6], e: [-1, -1, 0.4, 1.6] };
      SEG[n].split('').forEach(function (k) {
        var q = at[k];
        pen.part(f, 'box', [x + q[0] * s, q[1] * s, 0.3], [q[2] * s, q[3] * s, 0.2], col, { m: 'neon' });
      });
    };
    reg('fridge_oven', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 0, 0], [24, 9, 0.4], '#0c1410');
          if ((t * 1.0) % 1 < 0.55) {
            digit(pen, f, -7.6, 1, 1.4, '#5aff8a');
            digit(pen, f, -3.2, 2, 1.4, '#5aff8a');
            digit(pen, f, 3.2, 0, 1.4, '#5aff8a');
            digit(pen, f, 7.6, 0, 1.4, '#5aff8a');
          }
          pen.part(f, 'box', [0, 1.3, 0.3], [0.7, 0.7, 0.2], '#5aff8a', { m: 'neon' });
          pen.part(f, 'box', [0, -1.3, 0.3], [0.7, 0.7, 0.2], '#5aff8a', { m: 'neon' });
        }
      };
    });
    reg('fridge_microwave', function (spec) {
      var done = 0;
      return {
        radius: 60,
        update: function (dt, t, ctx) {
          var c = Math.floor(t / 26);
          if (t % 26 > 22 && done !== c) { done = c; play(ctx, 'ss_fridge_ping', spec.p, 0.35); }
        },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), on = t % 26 < 22;
          pen.part(f, 'box', [0, 0, 0], [spec.w, spec.h, 0.2], on ? '#ffdf9a' : '#1c242c',
                   on ? { m: 'neon', a: 0.75 } : null);
          var x = Math.cos(t * 1.4) * 7;
          pen.part(f, 'box', [0, -14, 0.3], [30, 1.2, 0.3], '#8a94a0');
          pen.part(f, 'box', [on ? x : 0, -9.6, 0.4], [14, 7.6, 0.4], RED);
          pen.part(f, 'box', [on ? x : 0, -5.6, 0.5], [12, 1.4, 0.3], '#fff0c8');
          if (!on && (t * 3) % 1 < 0.5) pen.part(f, 'box', [0, 10, 0.4], [18, 6, 0.3], '#0c1410',
                                                 { dec: sign('END', '#0c1410', '#5aff8a', 18, 6) });
          for (var k = 0; k < 6; k++) pen.part(f, 'box', [(k - 2.5) * 6, 0, 0.7], [0.5, spec.h, 0.2], INK,
                                               { a: 0.5 });
        }
      };
    });
    reg('fridge_radio', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), beat = Math.abs(Math.sin(t * 5.2));
          pen.rod(point(f, [-18, 0, 18]), point(f, [-10, 42, 26]), 0.8, CHROME, { m: 'metal' });
          pen.part(f, 'box', [0.4, -9 + 0, 7 + Math.sin(t * 0.15) * 5], [0.4, 6, 0.6], RED);
          for (var i = 0; i < 4; i++) {
            var u = (t * 0.4 + i / 4) % 1,
                g = frame([spec.p[0] + 8 + u * 20, spec.p[1] - 8 + u * 40 + Math.sin(t * 3 + i) * 2,
                           spec.p[2] - 10 + i * 7], t + i, 2.2 * (0.7 + 0.3 * beat));
            pen.part(g, 'sph', [0, 0, 0], [1.3, 1, 0.8], INK, { a: 1 - u });
            pen.part(g, 'box', [0.55, 1.5, 0], [0.2, 3, 0.2], INK, { a: 1 - u });
            pen.part(g, 'box', [1, 2.7, 0], [0.9, 0.4, 0.2], INK, { a: 1 - u });
          }
        }
      };
    });
    reg('fridge_flowers', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          for (var i = 0; i < 7; i++) {
            var a = i / 7 * TAU, f = child(frame(spec.p, a, 1), [0, -2, 0], 0.28 + Math.sin(t * 0.9 + i) * 0.04, 0,
                                           0),
                h = 22 + (i % 3) * 6;
            pen.part(f, 'cyl', [0, h / 2, 0], [0.9, h, 0.9], '#3f9a42');
            pen.part(child(f, [0, h, 0], 0.5, 0, 0), 'flower', [0, 0, 0], [11, 11, 12], [RED, YELLOW, PINK, '#ffffff',
                ORANGE][i % 5], { rx: -PI / 2 });
            pen.part(f, 'sph', [0, h + 0.6, 0], [3.4, 2, 3.4], YELLOW);
          }
        }
      };
    });
    /* A ladle, a slotted spoon, a whisk, a fish slice: on their hooks, never
       quite still. */
    reg('fridge_utensils', function (spec) {
      var n = 6, w = spec.w || 70;
      return {
        radius: 70,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var f = child(frame(spec.p, 0, 1), [(i - (n - 1) / 2) * w / n, 0, 0], Math.sin(t * 1.1 + i) * 0.03, 0,
                          Math.sin(t * 1.5 + i * 1.3) * (0.05 + 0.05 * Math.sin(t * 0.3 + i)));
            pen.part(f, 'torus', [0, -0.8, 0], [3.4, 2, 3.4], CHROME, { rx: PI / 2, m: 'metal' });
            pen.part(f, 'box', [0, -13, 0], [1.3, 23, 0.9], i % 2 ? CHROME : '#a86f3c', i % 2 ? { m: 'metal' } :
                     null);
            if (i % 3 === 0) pen.part(f, 'sph', [0, -27, 1], [9, 7, 7], CHROME, { m: 'metal' });
            else if (i % 3 === 1) {
              pen.part(f, 'box', [0, -29, 0], [8, 11, 0.7], CHROME, { m: 'metal' });
              for (var s = -1; s <= 1; s++) pen.part(f, 'box', [s * 2.2, -29, 0.4], [0.8, 8, 0.2], INK);
            } else {
              for (var k = 0; k < 4; k++) pen.part(f, 'torus', [0, -30, 0], [8, 1, 13], CHROME,
                                                   { rx: PI / 2, rz: 0, ry: k * PI / 4, m: 'metal' });
            }
          }
        }
      };
    });
    /* Somebody's telephone, face up on the island: it lights, it buzzes round a
       little way, it has the same thing to say as last time. */
    var TEXTS = ['SHUT THE FRIDGE', 'IS IT SHUT?', 'DID YOU SHUT IT', 'I CAN HEAR IT HUMMING'];
    reg('fridge_phone', function (spec) {
      var rang = -1;
      return {
        radius: 40,
        draw: function (pen, t, ctx) {
          var c = Math.floor(t / 13), u = t % 13, on = u < 5, buzz = (u < 0.5 || u > 0.9 && u < 1.4) ? 1 : 0;
          if (on && rang !== c) { rang = c; play(ctx, 'ss_fridge_phone', spec.p, 0.4); }
          var f = frame([spec.p[0] + buzz * Math.sin(t * 90) * 0.12, spec.p[1], spec.p[2]],
                        buzz * Math.sin(t * 71) * 0.01, 1);
          pen.part(f, 'box', [0, 0.06, 0], [10.2, 0.12, 21.2], on ? '#dff0ff' : '#10161e',
                   on ? { m: 'neon', a: 0.95 } : null);
          pen.part(f, 'box', [0, 0.1, -9.6], [2.6, 0.1, 0.5], INK);
          if (!on) return;
          pen.part(f, 'box', [0, 0.16, -3], [9, 0.06, 5], '#ffffff');
          pen.part(child(f, [0, 0.24, -3], -PI / 2, 0, 0), 'box', [0, 0, 0], [8.4, 3.4, 0.04], '#ffffff',
                   { dec: sign(TEXTS[c % TEXTS.length], '#ffffff', INK, 8.4, 3.4) });
          pen.part(child(f, [0, 0.24, -6.4], -PI / 2, 0, 0), 'box', [0, 0, 0], [3.4, 1.5, 0.04], '#dff0ff',
                   { dec: sign('MUM', '#dff0ff', RED, 3.4, 1.5) });
          pen.part(f, 'sph', [-2.4, 0.1, 6], [2.6, 0.3, 2.6], KICK);
          pen.part(f, 'sph', [2.4, 0.1, 6], [2.6, 0.3, 2.6], '#3ad06a');
        }
      };
    });
    /* The whole family in a frame: they would rather you did not stare. */
    reg('fridge_portrait', function (spec) {
      return {
        radius: 80,
        draw: function (pen, t) {
          var F = Folk();
          if (!F) return;
          var base = frame(spec.p, spec.yaw || 0, 1);
          [[-19, 7.4, {}], [-3, 8, { hat: 'bowler' }],
           [13, 5.4, { hat: 'beanie', hatColour: GREEN, band: YELLOW }]].forEach(function (q, i) {
            var o = q[2], g = child(base, [q[0], 0, 0.6], 0, 0, 0);
            o.scale = q[1];
            o.t = t;
            o.turn = Math.sin(t * 0.35 + i * 0.4) > 0.6 ? 0.9 : 0;
            o.nod = Math.sin(t * 0.8 + i) * 0.03;
            F.person(pen, { p: g.p, r: g.r, s: 1 }, o);
          });
          // the cat got in at the end of it
          var c = child(base, [24, 5, 2], 0, 0, 0);
          pen.part(c, 'box', [0, 0, 0], [6, 9, 4], '#f0913a');
          pen.part(c, 'box', [0, 7, 0.6], [6.4, 5.4, 4.4], '#f0913a');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(c, 'box', [s * 2, 10.4, 0.6], [1.8, 2.2, 1.2], '#cf6f20');
            pen.part(c, 'box', [s * 1.5, 7.6, 2.9], [1.5, 1.5 * ((t % 3.7) < 0.12 ? 0.1 : 1), 0.2], '#e6f26a',
                     { m: 'neon' });
          }
        }
      };
    });
    /* The robot that does the floor: round and round the table, a light on. */
    reg('fridge_robot', function (spec) {
      var R = spec.r || 70;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          var a = t * 0.16, x = Math.cos(a) * R + Math.sin(t * 0.37) * 14,
              z = Math.sin(a * 1.0) * R * 0.5 + Math.cos(t * 0.29) * 10, b = (t + 0.4);
          var x2 = Math.cos(b * 0.16) * R + Math.sin(b * 0.37) * 14,
              z2 = Math.sin(b * 0.16) * R * 0.5 + Math.cos(b * 0.29) * 10;
          var f = frame([spec.p[0] + x, spec.p[1], spec.p[2] + z], Math.atan2(x2 - x, z2 - z), 1);
          pen.part(f, 'cyl', [0, 5, 0], [42, 8, 42], '#f4f7fa');
          pen.part(f, 'cyl', [0, 9.4, 0], [34, 1.2, 34], INK);
          pen.part(f, 'cyl', [0, 11, -4], [9, 3, 9], '#c8d0d8');
          pen.part(f, 'box', [0, 6, 20], [22, 3, 3], (t * 2) % 1 < 0.5 ? '#6affc0' : '#2a8a6a', { m: 'neon' });
          for (var q = -1; q <= 1; q += 2) for (var k = 0; k < 3; k++) pen.part(f, 'box', [q * 17, 0.8, 13],
                                                                                [11, 0.6, 1], INK, { ry: t * 9 * q +
              k * TAU / 3 });
          pen.part(f, 'box', [-6, 10.4, 6], [4, 0.6, 4], RED, { m: 'neon', a: 0.8 });
          // (somebody has given it a sock to look after)
          pen.part(f, 'box', [10, 11.6, -8], [9, 3, 14], BLUE, { ry: 0.5 });
          pen.part(f, 'box', [14, 11.7, -1], [7, 3, 8], BLUE, { ry: 1.7 });
        }
      };
    });

    // -------------------------------------------------------------- the island
    reg('fridge_towel', function (spec) {
      var w = spec.w || 20, h = spec.h || 30, n = 7;
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), g = child(f, [0, 0.6, 0.9], 0, 0, 0);
          for (var i = 0; i < n; i++) {
            pen.part(g, 'box', [0, -h / n / 2, 0], [w, h / n + 0.2, 0.7], i % 2 ? '#ffffff' : '#ff8a8a');
            pen.part(g, 'box', [w * 0.32, -h / n / 2, 0.02], [w * 0.1, h / n + 0.22, 0.74], '#3a78d8');
            g = child(g, [0, -h / n, 0], Math.sin(t * 1.8 - i * 0.7) * 0.07 - 0.03, 0,
                      Math.sin(t * 1.1 - i * 0.5) * 0.02);
          }
          var b = child(f, [0, 0.6, -0.9], 0, 0, 0);
          pen.part(b, 'box', [0, -h * 0.36, 0], [w, h * 0.72, 0.6], '#ffe0e0');
        }
      };
    });
    /* The coffee: a skin of crema going slowly round, steam off it. */
    reg('fridge_coffee', function (spec) {
      var w = spec.w, d = spec.d;
      return {
        radius: w,
        draw: function (pen, t, ctx) {
          for (var i = 0; i < 26; i++) {
            var u = (hash(i * 3.1) + t * (0.018 + 0.012 * hash(i))) % 1, lane = i % 3,
                z = (lane - 1) * -8 + (hash(i * 5.3) - 0.5) * 5;
            var x = (lane === 1 ? 1 - u : u) * (w - 24) - (w - 24) / 2, s = 2 + hash(i * 7.7) * 5;
            pen.part(frame([spec.p[0] + x, spec.p[1] + 0.06 + (i % 5) * 0.012, spec.p[2] + z], i, 1), 'cyl',
                     [0, 0, 0], [s * 1.7, 0.05, s * 0.8], i % 3 ? '#a8713c' : '#e2b478', { a: 0.55 });
          }
          for (var b = 0; b < 12; b++) {
            var v = (t * 0.5 + hash(b * 2.3)) % 1, q = 0.3 + v * 0.9;
            pen.part(frame([spec.p[0] + (hash(b * 9.1) - 0.5) * (w - 30), spec.p[1] + 0.1,
                            spec.p[2] + (hash(b * 4.7) - 0.5) * (d - 4)], 0, 1), 'sph', [0, 0, 0], [q, q * 0.6, q],
                     '#d9a765', { a: 1 - v * 0.7 });
          }
          for (var k = 0; k < 5; k++) steam(pen, [spec.p[0] + (k - 2) * 19, spec.p[1], spec.p[2] + (k % 2 ? 5 : -5)],
                                            t * 0.7, 4, 24, 8, k * 7, 0.2, '#fff4e4');
        }
      };
    });
    reg('fridge_drip', function (spec) {
      var last = -1;
      return {
        radius: 50,
        draw: function (pen, t, ctx) {
          var u = (t / 1.7) % 1, y0 = spec.p[1], fall = y0 - spec.floor, cyc = Math.floor(t / 1.7);
          var grow = Math.min(1, u / 0.6), f = frame([spec.p[0], y0, spec.p[2]], 0, 1);
          if (u < 0.6) pen.part(f, 'teardrop', [0, -0.8 * grow, 0], [1.3 * grow, 2.0 * grow, 1.3 * grow], '#8adcff',
                                { m: 'glass', a: 0.85 });
          else {
            var v = (u - 0.6) / 0.4, y = v * v * fall * 1.4;
            if (y < fall) pen.part(f, 'teardrop', [0, -y, 0], [1.2, 2.2, 1.2], '#8adcff', { m: 'glass', a: 0.85 });
            else {
              if (last !== cyc) { last = cyc; play(ctx, 'ss_fridge_drip', [spec.p[0], spec.floor, spec.p[2]], 0.35); }
              var r = (v - 0.845) / 0.155;
              pen.part(frame([spec.p[0], spec.floor + 0.12, spec.p[2]], 0, 1), 'torus', [0, 0, 0],
                       [2 + r * 8, 0.8, 2 + r * 8], '#e8c8a0', { a: 0.7 * (1 - r) });
            }
          }
        }
      };
    });
    reg('fridge_pour', function (spec) {
      return {
        radius: 50,
        draw: function (pen, t) {
          var y0 = spec.p[1], fall = y0 - spec.floor, prev = [spec.p[0] + 1.6, y0 + 0.4, spec.p[2]];
          for (var k = 1; k <= 6; k++) {
            var u = k / 6, q = [spec.p[0] - 2.4 * Math.sqrt(u) * 1.2, y0 - fall * u * u,
                                spec.p[2] + Math.sin(t * 5 + k) * 0.12];
            pen.rod(prev, q, 4.4 - u * 1.2 + Math.sin(t * 9 + k * 2) * 0.2, k % 2 ? '#5b2e14' : '#4a2410', null);
            prev = q;
          }
          for (var i = 0; i < 7; i++) {
            var v = (t * 1.6 + i / 7) % 1, a = i * 2.4;
            pen.part(frame([prev[0] + Math.cos(a) * v * 5, spec.floor + 0.3 + Math.sin(v * PI) * 2.4,
                            prev[2] + Math.sin(a) * v * 4], 0, 1), 'sph', [0, 0, 0], [0.7, 0.7, 0.7], '#7a4420',
                     { a: 1 - v });
          }
          pen.part(frame([prev[0], spec.floor + 0.14, prev[2]], 0, 1), 'torus', [0, 0, 0],
                   [6 + Math.sin(t * 7), 1.2, 6 + Math.sin(t * 7)], '#e2b478', { a: 0.7 });
        }
      };
    });
    reg('fridge_cereal', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          for (var i = 0; i < 16; i++) {
            var a = i * 2.4 + t * 0.1, r = Math.sqrt((i + 0.6) / 16) * spec.r,
                f = frame([spec.p[0] + Math.cos(a) * r, spec.p[1] + 0.3 + Math.sin(t * 1.6 + i) * 0.16,
                           spec.p[2] + Math.sin(a) * r], i, 1);
            pen.part(f, 'torus', [0, 0, 0], [3.2, 4.4, 3.2], ['#e8a23a', PINK, '#7ad05a', '#5aa8ff'][i % 4],
                     { rx: Math.sin(t + i) * 0.1 });
          }
        }
      };
    });
    /* Ants, all blocks, making off with a crisp: along the edge of the
       island and down the cupboard, for as long as you care to watch. */
    reg('fridge_ants', function (spec) {
      var pts = spec.pts, cum = [0], n = spec.n || 8, i;
      for (i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0],
                                                                        pts[i][1] - pts[i - 1][1],
                                                                        pts[i][2] - pts[i - 1][2]));
      var L = cum[cum.length - 1];
      var at = function (s) {
        for (var k = 1; k < pts.length; k++) if (s <= cum[k]) {
          var u = (s - cum[k - 1]) / (cum[k] - cum[k - 1]), a = pts[k - 1], b = pts[k];
          return { p: [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)], d: [b[0] - a[0], b[1] - a[1],
              b[2] - a[2]] };
        }
        return { p: pts[pts.length - 1], d: [0, -1, 0] };
      };
      return {
        radius: 90, blocks: true,
        draw: function (pen, t) {
          for (var k = 0; k < n; k++) {
            var s = (t * 2.6 + k * 3.1) % (L + 6);
            if (s > L) continue;
            var q = at(s), flat = Math.hypot(q.d[0], q.d[2]), down = Math.abs(q.d[1]) > flat,
                f = child(frame(q.p, flat > 0.01 ? Math.atan2(q.d[0], q.d[2]) : PI, 1), [0, 0, 0], down ? PI / 2 : 0,
                          0, 0);
            var c = '#3a1a14';
            pen.part(f, 'box', [0, 0.8, -1.1], [1, 0.9, 1.4], c);
            pen.part(f, 'box', [0, 0.8, 0], [0.7, 0.7, 0.9], '#5a2a1e');
            pen.part(f, 'box', [0, 0.95, 1], [0.9, 0.8, 0.9], c);
            for (var l = 0; l < 6; l++) {
              var side = l % 2 ? 1 : -1, z = (Math.floor(l / 2) - 1) * 0.7;
              pen.part(child(f, [side * 0.35, 0.7, z], 0, Math.sin(t * 16 + l * 2 + k) * 0.4, -side * 0.7), 'box',
                       [side * 0.6, 0, 0], [1.2, 0.14, 0.14], c);
            }
            pen.part(child(f, [0.2, 1.3, 1.4], -0.6, 0.3, 0), 'box', [0, 0, 0.4], [0.1, 0.1, 1], c);
            pen.part(child(f, [-0.2, 1.3, 1.4], -0.6, -0.3, 0), 'box', [0, 0, 0.4], [0.1, 0.1, 1], c);
            if (k === 3) {
              pen.part(f, 'box', [0, 2.3 + Math.sin(t * 8) * 0.1, 0], [7.6, 0.4, 6.4], '#ffcf5a',
                       { rx: 0.12, rz: Math.sin(t * 3) * 0.08 });
              pen.part(f, 'box', [0, 2.7 + Math.sin(t * 8) * 0.1, 0.4], [5.4, 0.4, 4.4], '#f2b23a', { rx: -0.1 });
            }
            else if (k % 3 === 1) pen.part(f, 'box', [0, 1.8, 0], [1.1, 0.9, 1], '#e2be82');
          }
        }
      };
    });
    reg('fridge_lever', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t, ctx) {
          var list = ((ctx && ctx.extra ? ctx.extra() : null) || {}).machines || [], down = 0, i;
          for (i = 0; i < list.length; i++) if (list[i].k === 'fridge_toaster' &&
                                                SM) down = clamp(-SM.keyed(list[i].keys,
                                                                           SM.phase(ctx.clocks ? clocks(ctx).hc : t,
              list[i].period, list[i].ph || 0)) / 8.6, -0.2, 1);
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 4, 0.1], [1.2, 11, 0.3], INK);
          pen.part(f, 'box', [0, 8 - down * 7, 1], [3.6, 1.6, 2.4], '#2a2e36');
          pen.part(f, 'box', [0, 8 - down * 7, 2.2], [3.9, 0.6, 0.3], CHROME, { m: 'metal' });
        }
      };
    });
    reg('fridge_toastsmoke', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          for (var k = -1; k <= 1; k++) steam(pen, [spec.p[0] + k * 11, spec.p[1], spec.p[2] + k * 2], t, 3, 20, 5,
                                              k * 5 + 9, 0.2, '#fff0dc');
        }
      };
    });

    // ------------------------------------------------------- what is on the door
    /* Photographs, and they move: the seaside (a wave comes in), the dog who
       will not sit, and everybody saying cheese -- the ones in them are the
       kitchen's own people, faceless as ever. */
    reg('fridge_photo', function (spec) {
      var w = spec.w, h = spec.h;
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), F = Folk(), b = h / 2, z = 0.12;
          var stand = function (x, s, o) {
            if (F && pen.near) {
              o.scale = s;
              o.t = t;
              var g = child(f, [x, -b + 0.4, 0.5], 0, 0, 0);
              F.person(pen, { p: g.p, r: g.r, s: 1 }, o);
            }
          };
          if (spec.scene === 0) {
            pen.part(f, 'box', [0, b * 0.36, z], [w, h * 0.64, 0.1], '#8ad8ff');
            pen.part(f, 'box', [0, -b * 0.62, z], [w, h * 0.38, 0.12], '#ffe09a');
            pen.part(f, 'cyl', [w * 0.28, b * 0.62, z + 0.1], [3, 0.1, 3], YELLOW, { rx: PI / 2, m: 'neon' });
            for (var k = 0; k < 7; k++) pen.part(f, 'box',
                                                 [(k - 3) * w / 7, -b * 0.2 + Math.sin(t * 1.6 + k * 0.9) * 0.7 - 0.4,
                                                  z + 0.12], [w / 7, 3, 0.1], k % 2 ? '#2f9be8' : '#49b2f4');
            stand(-w * 0.2, 1.5, { ra: -2.7 + Math.sin(t * 5) * 0.3, hat: 'sunhat', kit: ['sunnies'] });
            stand(w * 0.18, 1.0, { la: -2.6 - Math.sin(t * 6) * 0.3, hat: 'cap',
                                   bob: Math.abs(Math.sin(t * 4)) * 0.3 });
          } else if (spec.scene === 1) {
            pen.part(f, 'box', [0, b * 0.3, z], [w, h * 0.7, 0.1], '#bfeaff');
            pen.part(f, 'box', [0, -b * 0.66, z], [w, h * 0.36, 0.12], '#7ed35a');
            var run = ((t * 0.32) % 1.5) * (w + 8) - w / 2 - 4, dir = 1,
                g2 = child(f, [clamp(run, -w / 2 + 2, w / 2 - 2), -b + 1.5 + Math.abs(Math.sin(t * 11)) * 1.2, 0.6],
                           0, PI / 2 * dir, 0);
            if (run > -w / 2 && run < w / 2) {
              pen.part(g2, 'box', [0, 2, 0], [0.7, 1.7, 4], '#a8682a');
              pen.part(g2, 'box', [0, 3.4, 2.4], [0.8, 1.6, 1.7], '#a8682a');
              pen.part(g2, 'box', [0, 3, 3.5], [0.7, 0.8, 1], '#fff2dc');
              pen.part(g2, 'box', [0.1, 2.6, 3.4], [0.2, 1, 0.5], '#ff6a8a');
              pen.part(g2, 'box', [0, 3.2, -2.2], [0.4, 1.8, 0.4], '#a8682a', { rx: Math.sin(t * 20) * 0.6 });
              for (var l = 0; l < 4; l++) pen.part(g2, 'box', [0, 0.8 + Math.abs(Math.sin(t * 11 + l)) * 0.4,
                                                               l < 2 ? 1.4 : -1.4], [0.5, 1.4, 0.5], '#8a5420');
            }
            stand(-w * 0.32, 1.45, { ra: -1.6, turn: 0.4 });
            stand(w * 0.34, 1.35, { la: -2.4 + Math.sin(t * 7) * 0.2, hat: 'beanie' });
          } else {
            pen.part(f, 'box', [0, 0, z], [w, h, 0.1], '#ffd9a0');
            pen.part(f, 'box', [0, b * 0.7, z + 0.06], [w, 1.4, 0.1], RED);
            var flash = t % 6 < 0.12 ? 1 : 0;
            stand(-w * 0.3, 1.9, { turn: 0.2 });
            stand(w * 0.02, 2.05, { hat: 'tophat', nod: Math.sin(t * 1.4) * 0.1 });
            stand(w * 0.32, 1.2, { la: -2.9, bob: Math.max(0, Math.sin(t * 3)) * 0.5, hat: 'cap', hatColour: BLUE });
            if (flash) pen.part(f, 'box', [0, 0, 2.6], [w, h, 0.1], '#ffffff', { m: 'neon', a: 0.9 });
          }
        }
      };
    });
    reg('fridge_note', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), w = spec.w, h = spec.h, g = child(f, [0, h / 2, 0], 0, 0,
                                                                         Math.sin(seed) * 0.08),
              gust = 0.1 + 0.14 * Math.max(0, Math.sin(t * 0.9 + seed)) + 0.05 * Math.sin(t * 6 + seed);
          pen.part(g, 'box', [0, -h * 0.16, 0.02], [w, h * 0.32, 0.1], shade(spec.colour, -0.06));
          var lower = child(g, [0, -h * 0.3, 0.04], -gust, 0, 0);
          pen.part(lower, 'box', [0, -h * 0.34, 0], [w, h * 0.7, 0.1], spec.colour, { dec: spec.decal });
          pen.part(g, 'cyl', [0, -h * 0.12, 0.5], [1.6, 0.8, 1.6], WAXY[Math.floor(seed) % WAXY.length],
                   { rx: PI / 2 });
        }
      };
    });
    var WAXY = [RED, BLUE, YELLOW, GREEN, ORANGE, PURPLE];
    reg('fridge_windmill', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t, ctx) {
          var f = frame(spec.p, 0, spec.s || 1), spin = t * (twistOn(ctx) ? 9 : 1.6);
          pen.part(f, 'box', [0, -4, 0.7], [3.4, 11, 1.4], '#fff4dc');
          pen.part(f, 'box', [0, 2, 0.8], [4.2, 1.4, 1.6], RED);
          pen.part(f, 'box', [0, -8.4, 1.5], [1.2, 2, 0.2], '#8a4a22');
          pen.part(f, 'box', [0, -4, 1.5], [1, 1, 0.2], '#7ac8ff');
          for (var k = 0; k < 4; k++) {
            var g = child(f, [0, 0, 2], 0, 0, spin + k * PI / 2);
            pen.part(g, 'box', [0, 3.4, 0], [0.4, 6.4, 0.3], '#8a4a22');
            pen.part(g, 'box', [0.8, 3.8, 0], [1.5, 5, 0.16], '#ffffff');
          }
          pen.part(f, 'cyl', [0, 0, 2.3], [1.2, 0.6, 1.2], RED, { rx: PI / 2 });
        }
      };
    });
    /* Small letters somebody keeps rearranging: they slide about the enamel
       and settle into the next thing they have to say. */
    var PHRASES = ['SEE FOOD/EAT FOOD', 'WHO LET/THE COLD OUT', 'LETTUCE/IN', 'IT WAS/THE CAT', 'SHUT/THE DOOR',
                   'DO NOT FEED/THE GIANT', 'SEND MORE/CHEESE'];
    reg('fridge_words', function (spec) {
      var pool = [], need = {}, slots = [], W = 3.4, H = 4.2;
      PHRASES.forEach(function (text) {
        var c = {};
        text.replace(/[ \/]/g, '').split('').forEach(function (ch) {
          c[ch] = (c[ch] || 0) + 1;
          if (c[ch] > (need[ch] || 0)) { need[ch] = c[ch]; pool.push(ch); }
        });
      });
      PHRASES.forEach(function (text) {
        // where each magnet of the pool is for this phrase; the idle ones
        // wait in a jumble along the bottom
        var used = {}, where = new Array(pool.length), idle = 0;
        text.split('/').forEach(function (row, r) {
          var x = -row.length * (W + 0.2) / 2;
          row.split('').forEach(function (ch) {
            if (ch !== ' ') {
              for (var i = 0; i < pool.length; i++) {
                if (pool[i] !== ch || used[i]) continue;
                used[i] = 1;
                where[i] = [x + W / 2, (r ? -2.7 : 2.7) + Math.sin(x * 1.7) * 0.4, 0, Math.sin(x * 3.1) * 0.12];
                break;
              }
            }
            x += W + 0.2;
          });
        });
        var rest = pool.length - text.replace(/[ \/]/g, '').length;
        for (var j = 0; j < pool.length; j++) {
          if (where[j]) continue;
          where[j] = [(idle / Math.max(1, rest - 1) - 0.5) * (spec.w - 4), -9.2 + (idle % 2) * 1.6, (idle % 3) * 0.3,
                      (hash(j) - 0.5) * 2];
          idle++;
        }
        slots.push(where);
      });
      var last = -1;
      return {
        radius: 80,
        draw: function (pen, t, ctx) {
          var span = 9, c = Math.floor(t / span), u = (t % span) / span, f = frame(spec.p, 0, 1);
          var a = slots[c % slots.length], b = slots[(c + 1) % slots.length];
          if (u > 0.72 && last !== c) { last = c; play(ctx, 'ss_fridge_shuffle', spec.p, 0.25); }
          for (var i = 0; i < pool.length; i++) {
            var k = smooth((u - 0.7 - hash(i * 3.3) * 0.12) / 0.16), p = a[i], q = b[i], col = WAXY[i % WAXY.length];
            var arc = Math.sin(k * PI) * (3 + hash(i) * 4) * (i % 2 ? 1 : -1);
            var g = child(f, [lerp(p[0], q[0], k), lerp(p[1], q[1], k) + arc, 0.4 + lerp(p[2], q[2], k) +
                              Math.sin(k * PI) * 0.8], 0, 0, lerp(p[3], q[3], k) + k * (1 - k) * 4);
            pen.part(g, 'box', [0, 0, 0], [W, H, 0.9], col, { dec: sign(pool[i], col, '#ffffff', W, H) });
          }
        }
      };
    });
    /* A fly in no hurry: slow wings, long loops, blocks. */
    reg('fridge_fly', function (spec) {
      var R = spec.r || 30;
      return {
        radius: R + 40, blocks: true,
        draw: function (pen, t) {
          var pos = function (u) {
            return [spec.p[0] + Math.sin(u * 0.21) * R + Math.sin(u * 0.53) * 7, spec.p[1] + Math.sin(u * 0.37) * 13,
                    spec.p[2] + Math.cos(u * 0.29) * 13];
          };
          var p = pos(t), q = pos(t + 0.3), f = child(frame(p, Math.atan2(q[0] - p[0], q[2] - p[2]), 1.5), [0, 0, 0],
                                                      -0.12, 0, Math.sin(t * 0.8) * 0.2);
          pen.part(f, 'box', [0, 0, -0.9], [1.5, 1.4, 2.4], '#2f4a5a');
          pen.part(f, 'box', [0, 0.1, -1.5], [1.54, 0.4, 0.5], '#5a7a8a');
          pen.part(f, 'box', [0, 0.1, 0.6], [1.2, 1.2, 1.2], '#22303a');
          pen.part(f, 'box', [0, 0.1, 1.6], [1, 1, 0.8], '#22303a');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 0.52, 0.25, 1.75], [0.6, 0.8, 0.8], RED);
            pen.part(child(f, [s * 0.5, 0.75, 0], 0, s * -0.3, s * (0.35 + Math.sin(t * 7) * 0.75)), 'box',
                     [s * 1.7, 0, -0.4], [3.2, 0.08, 1.5], '#dff4ff', { m: 'glass', a: 0.6 });
            for (var l = 0; l < 3; l++) pen.part(f, 'box', [s * 0.7, -0.9, 0.9 - l * 0.6], [0.14, 1.1, 0.14],
                                                 '#22303a', { rz: s * 0.4, rx: Math.sin(t * 2 + l) * 0.2 });
          }
        }
      };
    });

    // ------------------------------------------------------------ the souvenir
    reg('fridge_mummy', function (spec) {
      var out = 0;
      return {
        radius: 50,
        update: function (dt, t, ctx) {
          var q = near(ctx, spec.p, 22, 8), was = out;
          out = Rigs.approach(out, q || Math.sin(t * 0.6) > 0.6 ? 1 : 0.12, 4, dt);
          if (was < 0.5 && out >= 0.5) play(ctx, 'ss_fridge_groan', spec.p, 0.45);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), F = Folk();
          // the lid, on its hinge; the one inside, all bandage
          var lid = child(f, [-3.9, 0, 0.1], 0, -out * 1.5, 0);
          pen.part(lid, 'box', [3.9, 5.2, 0.3], [7.8, 10.2, 0.6], '#2a5aa8');
          pen.part(lid, 'box', [3.9, 5, 0.64], [5.4, 8.6, 0.12], '#ffc82a', { m: 'metal' });
          pen.part(lid, 'box', [3.9, 8, 0.8], [3.2, 2.6, 0.3], '#2a5aa8');
          pen.part(lid, 'box', [3.9, 5.2, 0.74], [4.6, 0.5, 0.1], RED);
          pen.part(lid, 'box', [3.9, 3.8, 0.74], [4.2, 0.5, 0.1], '#2a8a8a');
          if (!F || out < 0.2) return;
          var o = { scale: 1.45, t: t, la: -1.3 * out, ra: -1.45 * out, sway: Math.sin(t * 2) * 0.06,
                    nod: Math.sin(t * 1.3) * 0.1 }, fr = F.person(pen, child(f, [0, 0.6, 0.2 + out * 0.5], 0, 0, 0),
                                                                  o);
          if (!fr) return;
          for (var k = 0; k < 5; k++) pen.part(fr.trunk, 'rbox', [0, 0.1 + k * 0.4, 0], [2.14, 0.34, 1.18],
                                               k % 2 ? '#fbf3dc' : '#e6d8b4', { rz: (k % 3 - 1) * 0.06 });
          for (var j = 0; j < 4; j++) pen.part(fr.head, 'rbox', [0, 0.12 + j * 0.32, 0], [1.54, 0.28, 1.48],
                                               j % 2 ? '#fbf3dc' : '#e6d8b4', { rz: (j % 2 ? 1 : -1) * 0.07 });
          pen.part(fr.pelvis, 'rbox', [0, -0.8, 0], [2.1, 1.8, 1.16], '#f2e6c4');
          pen.part(fr.head, 'box', [0.3, 0.72, 0.76], [0.26, 0.2, 0.06], '#ffe35a', { m: 'neon' });
          pen.part(fr.head, 'box', [-0.3, 0.72, 0.76], [0.26, 0.2, 0.06], '#ffe35a', { m: 'neon' });
        }
      };
    });
    reg('fridge_camel', function (spec) {
      return {
        radius: 40, blocks: true,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, spec.s || 1), c = '#d2a05a', d = '#b4813e',
              chew = Math.sin(t * 4) * 0.08;
          pen.part(f, 'box', [0, 6, 0], [2.6, 2.8, 6], c);
          pen.part(f, 'box', [0, 8, 1.3], [2, 1.8, 1.8], d);
          pen.part(f, 'box', [0, 8, -1.3], [2, 1.8, 1.8], d);
          pen.part(f, 'box', [0, 7.5, 0], [2.8, 0.5, 1.8], RED);
          pen.part(f, 'box', [0, 6.6, 0], [2.8, 1.6, 0.4], YELLOW);
          for (var k = 0; k < 4; k++) pen.part(f, 'box', [k % 2 ? 0.8 : -0.8, 2.3, k < 2 ? 2.2 : -2.2],
                                               [0.8, 4.6, 0.8], d);
          var n = child(f, [0, 6.4, 3], 0.5 + Math.sin(t * 0.6) * 0.06, 0, 0);
          pen.part(n, 'box', [0, 1.8, 0], [1.2, 4, 1.2], c);
          var h = child(n, [0, 4, 0], -0.5, Math.sin(t * 0.4) * 0.6, 0);
          pen.part(h, 'box', [0, 0.4, 0.8], [1.4, 1.4, 2.6], c);
          pen.part(h, 'box', [chew, -0.3, 1.8], [1.1, 0.6, 1.2], d);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(h, 'box', [s * 0.5, 1.3, 0], [0.3, 0.6, 0.3], d);
            pen.part(h, 'box', [s * 0.72, 0.7, 1.2], [0.06, 0.24, 0.5], INK);
          }
          pen.part(child(f, [0, 6.8, -3], -0.6 + Math.sin(t * 2.3) * 0.3, 0, 0), 'box', [0, -1.2, 0], [0.4, 2.4, 0.4],
                   d);
        }
      };
    });
    reg('fridge_pennant', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var s = spec.s || 1, g = frame(spec.p, 0.4, s), n = 6;
          for (var k = 0; k < n; k++) {
            var h = 3.2 * (1 - k / n * 0.85);
            pen.part(g, 'box', [0.5, 0, 0], [1.08, h, 0.12], k % 2 ? spec.colour : shade(spec.colour, 0.12));
            g = child(g, [1, 0, 0], 0, Math.sin(t * 5 - k * 0.8) * 0.26, 0);
          }
        }
      };
    });

    // ------------------------------------------------------------- the drawing
    /* The sun in the corner, felt pen and a smile: the rays go round, the
       eyes go where you go. */
    reg('fridge_sun', function (spec) {
      var look = [0, 0], R = spec.r || 5;
      return {
        radius: 60,
        update: function (dt, t, ctx) {
          var q = near(ctx, spec.p, 80, 60), to = q ? [clamp((q.pos[0] - spec.p[0]) / 26, -1, 1),
                                                       clamp((q.pos[1] - spec.p[1]) / 20, -1, 1)] :
              [Math.sin(t * 0.5), -0.4];
          look[0] = Rigs.approach(look[0], to[0], 4, dt);
          look[1] = Rigs.approach(look[1], to[1], 4, dt);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), beam = 0.5 + 0.5 * Math.sin(t * 2);
          for (var k = 0; k < 12; k++) {
            var g = child(f, [0, 0, 0], 0, 0, t * 0.35 + k * TAU / 12), l = (k % 2 ? 3.4 : 2.4) +
                Math.sin(t * 4 + k) * 0.4;
            pen.part(g, 'box', [0, R + 0.8 + l / 2, 0], [0.9, l, 0.4], k % 2 ? ORANGE : YELLOW);
          }
          pen.part(f, 'cyl', [0, 0, 0.1], [R * 2, 0.8, R * 2], YELLOW, { rx: PI / 2 });
          pen.part(f, 'cyl', [0, 0, 0.14], [R * 1.72, 0.84, R * 1.72], '#ffe35a', { rx: PI / 2 });
          for (var q = -1; q <= 1; q += 2) {
            pen.part(f, 'cyl', [q * R * 0.36, R * 0.2, 0.6], [R * 0.44, 0.2, R * 0.52], '#ffffff', { rx: PI / 2 });
            pen.part(f, 'cyl', [q * R * 0.36 + look[0] * R * 0.1, R * 0.2 + look[1] * R * 0.12, 0.74],
                     [R * 0.2, 0.2, R * 0.24], INK, { rx: PI / 2 });
            pen.part(f, 'cyl', [q * R * 0.62, -R * 0.2, 0.6], [R * 0.3, 0.1, R * 0.2], '#ff9a7a', { rx: PI / 2 });
          }
          for (var m = 0; m < 7; m++) {
            var a = PI * 1.2 + m / 6 * PI * 0.6;
            pen.part(f, 'box', [Math.cos(a) * R * 0.52, Math.sin(a) * R * 0.52 + R * 0.06, 0.66],
                     [R * 0.24, R * 0.12 + beam * 0.1, 0.1], '#c8402a', { rz: a + PI / 2 });
          }
        }
      };
    });
    reg('fridge_scribble', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), wax2 = function (x, y, w, h, c, rz) {
            pen.part(f, 'box', [x, y, 0], [w, h, 0.3], c, { rz: rz || 0 });
          };
          var cx = -4 + Math.sin(t * 0.3) * 3;
          for (var i = 0; i < 6; i++) wax2(cx + Math.cos(i * 1.05) * 3.4, 6 + Math.sin(i * 1.05) * 1.3, 3, 1.4,
                                           i % 2 ? '#a8d8ff' : '#c8e8ff', i * 1.05);
          for (var b = 0; b < 3; b++) {
            var fl = Math.sin(t * 5 + b * 2) * 0.35, bx = 6 + b * 6 + Math.sin(t * 0.4 + b) * 1.5, by = 4.4 - b * 1.4;
            wax2(bx - 0.9, by, 2.2, 0.4, INK, 0.45 + fl);
            wax2(bx + 0.9, by, 2.2, 0.4, INK, -0.45 - fl);
          }
        }
      };
    });
    /* The list ticking itself off as somebody goes down it. */
    reg('fridge_ticks', function (spec) {
      var pts = [], done = {}, i;
      for (i = 0; i + 2 < (spec.pts || []).length; i += 3) pts.push([spec.pts[i], spec.pts[i + 1], spec.pts[i + 2]]);
      return {
        radius: 70,
        update: function (dt, t, ctx) {
          for (var k = 1; k < pts.length - 1; k += 2) {
            var q = near(ctx, pts[k], 3.2, 3.4);
            if (q && !(t - (done[k] || -99) < 1.4)) play(ctx, 'ss_fridge_tick', pts[k], 0.5);
            if (q) done[k] = t;
          }
        },
        draw: function (pen, t) {
          for (var k = 1; k < pts.length - 1; k += 2) {
            var age = t - (done[k] === undefined ? -99 : done[k]);
            if (age > 6) continue;
            var a = pts[k - 1], b = pts[k + 1], f = frame([pts[k][0], pts[k][1], pts[k][2]],
                                                          Math.atan2(b[0] - a[0], b[2] - a[2]), 1),
                g = child(f, [-2.6, 0.2, 0], Math.atan2(a[1] - b[1], Math.hypot(b[0] - a[0], b[2] - a[2])), 0, 0),
                fade = Math.min(1, (6 - age) / 1.5);
            pen.part(g, 'box', [-0.4, 0, 0.2], [0.4, 0.2, 1.1], RED, { ry: -0.7, a: fade });
            pen.part(g, 'box', [0.5, 0, -0.2], [0.4, 0.2, 2.2], RED, { ry: 0.6, a: fade });
          }
        }
      };
    });

    // -------------------------------------------------------------- the inside
    /* The light in the fridge.  As you go in, the light everything is lit by
       goes from morning gold to cold blue with you, and comes back as you
       leave.  The sky puts its own colours back when another place is laid
       out; the sun's is put back here, once nobody draws this any more. */
    var COLD = { sun: [0.52, 0.72, 1.0], sky: [0.38, 0.53, 0.78], ground: [0.17, 0.27, 0.43],
                 fog: [0.60, 0.82, 1.0] };
    var chill = { warm: null, at: 0, guard: 0 };
    var mix3 = function (a, b, k) { return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; };
    reg('fridge_light', function (spec) {
      var ox = spec.p[0] - 69, oz = spec.p[2] + 61;
      return {
        radius: 500,
        draw: function (pen, t, ctx) {
          var r = pen.r, e = pen.eye, d = theDoor(ctx, t), k = 0;
          if (e && r && r.sunColor) {
            var x = e[0] - ox, y = e[1], z = e[2] - oz;
            if (x > -47 && x < 92 && y > 4 && y < 153) k = smooth((-z - 30) / 26);
            if (k > 0) {
              if (!chill.warm) chill.warm = { sun: r.sunColor, sky: r.skyAmbient, ground: r.groundAmbient,
                                              fog: r.fogColor, r: r };
              var w = chill.warm;
              r.sunColor = mix3(w.sun, COLD.sun, k); r.skyAmbient = mix3(w.sky, COLD.sky, k);
              r.groundAmbient = mix3(w.ground, COLD.ground, k);
              r.fogColor = mix3(w.fog, COLD.fog, k);
              chill.at = Date.now();
              if (!chill.guard && global.setInterval) chill.guard = global.setInterval(function () {
                if (Date.now() - chill.at < 700) return;
                if (chill.warm) chill.warm.r.sunColor = chill.warm.sun;
                chill.warm = null; global.clearInterval(chill.guard); chill.guard = 0;
              }, 350);
            } else if (chill.warm) {
              r.sunColor = chill.warm.sun; r.skyAmbient = chill.warm.sky;
              r.groundAmbient = chill.warm.ground; r.fogColor = chill.warm.fog;
              chill.warm = null;
            }
          }
          // the lamp's cone, and what of it falls out through the door
          var f = frame(spec.p, 0, 1), fl = 0.9 + 0.1 * Math.sin(t * 17) * Math.sin(t * 3.1);
          for (var i = 0; i < 3; i++) pen.part(f, 'cone', [0, -28 - i * 3, 0], [44 + i * 14, 56 + i * 6, 40 + i * 12],
                                               '#cfefff', { m: 'neon', a: 0.045 * fl });
          if (d.open > 0.05) {
            var s = d.open, gx = ox + 58, gz = oz - 36;
            pen.rod([gx, 118, gz], [gx - 24, 40, gz + 130 * s], 46 * s, '#c8ecff', { m: 'neon', a: 0.05 * s }, 'box');
            pen.rod([gx, 100, gz], [gx + 4, 60, gz + 90 * s], 58 * s, '#e2f6ff', { m: 'neon', a: 0.05 * s }, 'box');
          }
        }
      };
    });
    reg('fridge_mist', function (spec) {
      var n = spec.n || 24, w = spec.w, d = spec.d;
      return {
        radius: 160,
        draw: function (pen, t, ctx) {
          var door = theDoor(ctx, t);
          for (var i = 0; i < n; i++) {
            var u = (t * 0.05 + hash(i * 2.7)) % 1, x = (hash(i * 5.1) - 0.5) * w + Math.sin(t * 0.3 + i) * 4,
                s = 12 + hash(i * 8.3) * 12;
            pen.part(frame([spec.p[0] + x, spec.p[1] - u * 7, spec.p[2] - d / 2 + u * d], i, 1), 'sph', [0, 0, 0],
                     [s, s * 0.34, s * 0.7], '#eefaff', { a: 0.13 * Math.sin(u * PI) });
          }
          if (door.open < 0.1) return;
          for (var k = 0; k < 20; k++) {
            var v = (t * 0.22 + hash(k * 3.9)) % 1, sx = 26 + hash(k * 6.1) * 66 - 69 + 47, q = 8 + v * 16;
            pen.part(frame([spec.p[0] + sx, spec.p[1] + (k % 3) * 20 - v * v * 46, spec.p[2] + 26 + v * 54], k, 1),
                     'sph', [0, 0, 0], [q, q * 0.5, q], '#f4fcff', { a: 0.16 * door.open * Math.sin(v * PI) });
          }
        }
      };
    });
    reg('fridge_pickles', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          for (var i = 0; i < 9; i++) {
            var a = i * 2.2 + t * 0.12, r = spec.r * (0.3 + 0.55 * hash(i * 3)),
                y = spec.h * (0.12 + ((hash(i * 5) + t * 0.02 * (1 + hash(i))) % 1) * 0.72);
            pen.part(frame([spec.p[0] + Math.cos(a) * r, spec.p[1] + y, spec.p[2] + Math.sin(a) * r], a, 1),
                     'capsule', [0, 0, 0], [1.9, 3.6, 1.9], i % 2 ? '#6f9a2a' : '#8ab83a',
                     { rx: 0.4 + Math.sin(t * 0.7 + i) * 0.3, rz: i });
          }
        }
      };
    });
    /* Whatever it was, it has been in there since the summer. */
    reg('fridge_thing', function (spec) {
      var up = 0;
      return {
        radius: 60,
        update: function (dt, t, ctx) {
          var q = near(ctx, spec.p, 26, 10), was = up;
          up = Rigs.approach(up, q ? 1 : 0, 3, dt);
          if (was < 0.5 && up >= 0.5) play(ctx, 'ss_fridge_blub', spec.p, 0.5);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), rattle = up * Math.sin(t * 24) * 0.2;
          for (var k = 0; k < 6; k++) pen.part(f, 'sph', [(hash(k) - 0.5) * 3.8, -1.4 + hash(k * 3) * 2.6,
                                                          -4 - hash(k * 5) * 4], [3, 2.6, 3], k % 2 ? '#7fae5a' :
                                               '#a5c84a');
          for (var q = -1; q <= 1; q += 2) {
            var blink = (t * 0.7 + (q > 0 ? 0.04 : 0)) % 3 < 0.12 ? 0.12 : 1;
            pen.part(f, 'sph', [q * 1.3, 0.8 + up * 0.8, -0.2], [1.7, 1.7 * blink, 1], '#fff6a0', { m: 'neon' });
            pen.part(f, 'sph', [q * 1.3, 0.8 + up * 0.8, 0.34], [0.6, 1.0 * blink, 0.4], INK);
          }
          pen.part(f, 'box', [rattle, 4.6 + up * 1.4 + Math.abs(rattle), -5], [7.4, 0.7, 12], GREEN,
                   { rx: -up * 0.14 });
          if (up > 0.3) for (var a = -1; a <= 1; a += 2) {
            var g = child(f, [a * 3, 3.6, 0.6], 0, 0, -a * 0.6);
            for (var j = 0; j < 4; j++) {
              pen.part(g, 'sph', [0, 0.6, 0], [1 - j * 0.16, 1.4, 1 - j * 0.16], '#8ab84a');
              g = child(g, [0, 1.1 * up, 0], 0, 0, Math.sin(t * 3 - j + a) * 0.5);
            }
          }
        }
      };
    });
    /* The ones still in the box: worried, and with every reason. */
    reg('fridge_eggs', function (spec) {
      var n = spec.n || 5, gap = spec.gap || 5, fear = 0;
      return {
        radius: 60,
        update: function (dt, t, ctx) {
          fear = Rigs.approach(fear, near(ctx, [spec.p[0], spec.p[1] - 13, spec.p[2] + 18], 26, 14) ? 1 : 0, 5, dt);
        },
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var f = child(frame(spec.p, 0, 1), [(i - (n - 1) / 2) * gap, 0, 0], 0, 0,
                          Math.sin(t * (3 + fear * 22) + i * 1.7) * (0.04 + fear * 0.05)),
                col = ['#fbe6c8', '#e8bf90', '#fff4e2'][i % 3];
            pen.part(f, 'cyl', [0, -0.3, 0], [4.6, 1.6, 4.6], '#9c8c74');
            pen.part(f, 'egg', [0, 2.5, 0], [4.2, 5.6, 4.2], col);
            for (var q = -1; q <= 1; q += 2) {
              pen.part(f, 'sph', [q * 0.8, 3.0, 1.7], [1.0 + fear * 0.3, 1.2 + fear * 0.4, 0.5], '#ffffff');
              pen.part(f, 'sph', [q * 0.8 + Math.sin(t * 0.9 + i) * 0.14, 2.95 - fear * 0.1, 1.94], [0.36, 0.46, 0.2],
                       INK);
              pen.part(f, 'box', [q * 0.86, 4.0 + fear * 0.2, 1.62], [1, 0.2, 0.2], '#8a5a30', { rz: -q * 0.45 });
            }
            pen.part(f, 'sph', [0, 1.7, 1.96], [0.7, 0.4 + fear * 0.7, 0.3], '#7a2a2a');
            if (i === 2) {
              pen.part(f, 'box', [0, 6.6, 0.4], [0.4, 3.2, 0.3], '#b8864a');
              pen.part(f, 'box', [0, 8.8, 0.5], [6.4, 2.8, 0.3], '#fffaf0',
                       { dec: sign('HELP', '#fffaf0', RED, 6.4, 2.8), rz: Math.sin(t * 4) * 0.08 });
            }
          }
        }
      };
    });
    reg('fridge_jelly', function (spec) {
      var hit = -9;
      return {
        radius: 50,
        event: function (kind) { if (kind === 'pad') hit = Rigs.clock(); },
        draw: function (pen, t) {
          var w = Math.exp(-(t - hit) * 3) * Math.sin((t - hit) * 22) * 0.4 + Math.sin(t * 2.4) * 0.05,
              f = frame(spec.p, 0, 1);
          for (var i = 0; i < 9; i++) {
            var a = i * 2.4, r = 1.2 + (i % 4) * 1.15;
            pen.part(f, i % 3 ? 'sph' : 'box', [Math.cos(a) * r + w, -1.1 + (i % 3) * 0.32, Math.sin(a) * r],
                     [1.4, 1, 1.4], ['#ffd23a', '#ff8a3a', '#8ad84a'][i % 3], { ry: a });
          }
          for (var k = 0; k < 4; k++) {
            var b = k * PI / 2 + PI / 4;
            pen.part(f, 'sph', [Math.cos(b) * 7.4 + w, -0.6, Math.sin(b) * 7.4], [2, 2, 2], '#d8203a');
            pen.part(f, 'box', [Math.cos(b) * 7.4 + w, 0.8, Math.sin(b) * 7.4], [0.16, 1.4, 0.16], '#4a8a2a',
                     { rz: 0.3 });
          }
        }
      };
    });
    reg('fridge_bulb', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], Math.sin(t * 1.3) * 0.12, 0, Math.cos(t * 1.1) * 0.1),
              on = Math.sin(t * 31) * Math.sin(t * 7.3) > 0.86 ? 0.5 : 1;
          pen.part(f, 'cyl', [0, -1.4, 0], [0.14, 2.8, 0.14], INK);
          pen.part(f, 'cyl', [0, -3, 0], [0.8, 0.9, 0.8], '#8a94a0', { m: 'metal' });
          pen.part(f, 'sph', [0, -4, 0], [1.6, 1.8, 1.6], '#fff0a0', { m: 'neon' });
          pen.part(f, 'sph', [0, -4, 0], [7, 7, 7], '#ffe48a', { m: 'neon', a: 0.14 * on });
        }
      };
    });
    reg('fridge_milkfall', function (spec) {
      var h = spec.h, w = spec.w;
      return {
        radius: 80,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'box', [0, 0.06, -5], [w, 0.12, 10], '#ffffff');
          pen.part(f, 'cyl', [0, -0.3, 0.6], [1.6, w, 1.6], '#ffffff', { rz: PI / 2 });
          for (var i = 0; i < 6; i++) {
            var x = (i - 2.5) * w / 6, wob = Math.sin(t * 5 + i * 1.7) * 0.2;
            pen.part(f, 'box', [x, -h / 2, 1.2 + wob * 0.4], [w / 6 + 0.1, h, 0.9 + wob], i % 2 ? '#ffffff' :
                     '#eef6ff');
            var u = (t * 1.1 + hash(i * 3)) % 1;
            pen.part(f, 'box', [x, -u * h, 1.9 + wob * 0.4], [0.7, 5, 0.3], '#cfe4fa', { a: 0.7 });
          }
          for (var k = 0; k < 9; k++) {
            var v = (t * 0.9 + k / 9) % 1, s = 3 + v * 6;
            pen.part(f, 'sph', [(hash(k) - 0.5) * w * 1.4, -h + v * 5, 1.4 + (hash(k * 5) - 0.5) * 6],
                     [s, s * 0.7, s], '#ffffff', { a: 0.45 * (1 - v) });
          }
          pen.part(f, 'cyl', [0, -h + 0.3, 1], [22 + Math.sin(t * 2), 0.6, 15], '#ffffff');
        }
      };
    });
    reg('fridge_slurp', function (spec) {
      var h = spec.h;
      return {
        radius: 60,
        draw: function (pen, t, ctx) {
          var q = near(ctx, [spec.p[0], spec.p[1], spec.p[2]], 5, 22), fast = q ? 5 : 1;
          for (var i = 0; i < 12; i++) {
            var u = (t * 0.32 * fast + i / 12) % 1, a = i * 2.4 + t * 2, s = 0.7 + hash(i) * 0.9;
            pen.part(frame([spec.p[0] + Math.cos(a) * 1.7, spec.p[1] - 8 + u * h, spec.p[2] + Math.sin(a) * 1.7], a,
                           1), 'sph', [0, 0, 0], [s, s, s], '#ffffff', { a: 0.85 });
          }
          for (var k = 0; k < 3; k++) {
            var v = 1 - (t * 0.8 * (q ? 2 : 1) + k / 3) % 1;
            pen.part(frame([spec.p[0], spec.p[1] - 8.8, spec.p[2]], 0, 1), 'torus', [0, 0, 0],
                     [4 + v * 9, 0.7, 4 + v * 9], '#cfe4fa', { a: 0.8 * (1 - v) });
          }
          pen.part(frame([spec.p[0], spec.p[1] - 1, spec.p[2]], t * 2, 1), 'chevron', [0, 0, 0], [2.4, 2.2, 0.3],
                   HOLD, { m: 'neon', a: 0.6 });
        }
      };
    });
    /* The salad spinner's basket, going round with whoever is in it. */
    reg('fridge_spinner', function (spec) {
      var R = spec.r || 10;
      return {
        radius: R + 40,
        draw: function (pen, t, ctx) {
          var a = (spec.w || 1) * clocks(ctx).hc, f = frame([spec.p[0], spec.p[1], spec.p[2]], -a, 1), i;
          pen.part(f, 'cyl', [0, 0.18, 0], [R * 2, 0.36, R * 2], '#f6fbf4');
          for (i = 0; i < 24; i++) {
            var b = i / 24 * TAU, r = i % 2 ? R * 0.78 : R * 0.54;
            pen.part(f, 'box', [Math.cos(b) * r, 0.38, Math.sin(b) * r], [2.2, 0.05, 0.6], '#3f7a5a', { ry: -b });
          }
          for (i = 0; i < 26; i++) {
            var c = i / 26 * TAU;
            pen.part(f, 'box', [Math.cos(c) * (R + 0.1), 0.9, Math.sin(c) * (R + 0.1)], [0.7, 1.5, 1.3], '#e2efe0',
                     { ry: -c });
          }
          pen.part(f, 'torus', [0, 1.7, 0], [R * 2 + 1.1, 1.2, R * 2 + 1.1], GREEN);
          for (i = 0; i < 9; i++) {
            var l = i / 9 * TAU + 0.3, q = R * (0.86 - (i % 3) * 0.16);
            pen.part(f, 'leaf', [Math.cos(l) * q, 0.6 + (i % 2) * 0.16, Math.sin(l) * q], [3.6, 5.4, 1.4],
                     i % 2 ? '#7ed34a' : '#a6e36a', { rx: PI / 2 - 0.1, ry: -l });
          }
          for (i = 0; i < 4; i++) {
            var m = i / 4 * TAU + 0.9;
            pen.part(f, 'sph', [Math.cos(m) * R * 0.9, 0.9, Math.sin(m) * R * 0.9], [1.8, 1.7, 1.8], '#e8352b');
          }
          for (i = 0; i < 6; i++) {
            var k = i / 6 * TAU;
            pen.part(f, 'chevron', [Math.cos(k) * R * 0.66, 0.44, Math.sin(k) * R * 0.66], [2.4, 2.2, 0.3], '#22c07a',
                     { rx: -PI / 2, ry: -k + PI, m: 'neon', a: 0.85 });
          }
          pen.part(f, 'cyl', [0, 0.7, 0], [3, 1, 3], GREEN); pen.part(f, 'cyl', [0, 1.4, 0], [1.6, 0.6, 1.6],
                                                                      '#ffffff');
          // drops flung off it
          for (i = 0; i < 8; i++) {
            var u = (t * 1.4 + i / 8) % 1, d = a + i * 2.4;
            pen.part(frame([spec.p[0] + Math.cos(d) * (R + u * 7), spec.p[1] + 1.6 + u * 1.4 - u * u * 4,
                            spec.p[2] + Math.sin(d) * (R + u * 7)], 0, 1), 'sph', [0, 0, 0], [0.5, 0.5, 0.5],
                     '#bfe8ff', { a: 1 - u });
          }
        }
      };
    });
    reg('fridge_fan', function (spec) {
      var R = spec.r || 4.4;
      return {
        radius: 80,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), g = child(f, [0, 0, 0], 0, t * 11, 0);
          for (var k = 0; k < 4; k++) pen.part(child(g, [0, 0, 0], 0, k * PI / 2, 0), 'box', [R * 0.52, 0, 0],
                                               [R * 0.9, 0.16, 1.7], '#5fa8ea', { rx: 0.5, a: 0.75 });
          pen.part(g, 'cyl', [0, 0, 0], [1.6, 0.9, 1.6], CHROME, { m: 'metal' });
          for (var i = 0; i < 4; i++) pen.part(f, 'box', [0, -0.7, (i - 1.5) * 2.6], [R * 2.2, 0.16, 0.16], CHROME,
                                               { m: 'metal' });
          for (var s = 0; s < 14; s++) {
            var u = (t * 1.3 + hash(s * 3)) % 1, a = s * 2.4 + t * 2;
            pen.part(frame([spec.p[0] + Math.cos(a) * R * 0.8, spec.p[1] - 14 + u * 40,
                            spec.p[2] + Math.sin(a) * R * 0.8], a, 1), 'box', [0, 0, 0], [0.18, 3.4, 0.18], '#ffffff',
                     { a: 0.5 * Math.sin(u * PI) });
          }
        }
      };
    });

    // --------------------------------------------------------------- on the top
    reg('fridge_plane', function (spec) {
      var R = spec.r || 60;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          var pos = function (u) {
            return [spec.p[0] + Math.sin(u * 0.22) * R, spec.p[1] + Math.sin(u * 0.61) * 9,
                    spec.p[2] + Math.sin(u * 0.44) * R * 0.62];
          };
          var p = pos(t), q = pos(t + 0.2), dx = q[0] - p[0], dz = q[2] - p[2],
              f = child(frame(p, Math.atan2(dx, dz), 1.5), [0, 0, 0], -(q[1] - p[1]) * 0.25, 0,
                        Math.sin(t * 0.44) * 0.5);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'wedge', [s * 1.5, 0.3, -0.4], [3, 0.1, 7], '#ffffff', { rz: s * 0.16, ry: s * 0.18 });
            pen.part(f, 'box', [s * 0.18, -0.6, -0.2], [0.1, 1.7, 7], '#e8edf4', { rz: s * 0.1 });
          }
        }
      };
    });
    reg('fridge_string', function (spec) {
      return { radius: 30, draw: function (pen) { if (spec.q) pen.rod(spec.p, spec.q, 0.22, '#f4f0e0', null); } };
    });
    reg('fridge_toy', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var hop = Math.abs(Math.sin(t * 4)) * 0.9, f = child(frame([spec.p[0], spec.p[1] + hop, spec.p[2]],
                                                                     Math.sin(t * 0.8) * 0.8, 1), [0, 0, 0], 0, 0,
                                                               Math.sin(t * 8) * 0.08);
          pen.part(frame(spec.p, 0, 1), 'cyl', [0, 0.1 + hop / 2, 0], [0.9, 0.3 + hop, 0.9], CHROME, { m: 'metal' });
          pen.part(f, 'box', [0, 1.2, 0], [1.5, 1.7, 1], '#9aa6b4', { m: 'metal' });
          pen.part(f, 'box', [0, 2.6, 0], [1.2, 1.2, 1.1], '#c8d0da', { m: 'metal' });
          pen.part(f, 'box', [0, 2.6, 0.57], [0.9, 0.24, 0.06], INK);
          pen.part(f, 'box', [0, 3.5, -0.2], [0.3, 0.8, 1], RED);
          pen.part(f, 'box', [1, 1.5, 0.5], [0.24, 0.24, 2.4], CHROME,
                   { m: 'metal', rx: -0.8 - Math.sin(t * 4) * 0.5 });
          pen.part(f, 'box', [-1, 1.3, 0.4], [0.2, 1.5, 1.2], YELLOW);
        }
      };
    });
    reg('fridge_bunting', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 50,
        draw: function (pen, t) {
          var a = spec.p, b = spec.q, n = 11, prev = a, yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + PI / 2;
          for (var k = 1; k <= n; k++) {
            var u = k / n, q = [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - Math.sin(u * PI) * 2.2,
                                lerp(a[2], b[2], u) + Math.sin(t * 1.3 + u * 6 + seed) * 0.3];
            pen.rod(prev, q, 0.16, '#fffaf0', null);
            pen.part(child(frame([(prev[0] + q[0]) / 2, (prev[1] + q[1]) / 2, (prev[2] + q[2]) / 2], yaw, 1),
                           [0, 0, 0], Math.sin(t * 3 + k + seed) * 0.3, 0, 0), 'tri', [0, -0.95, 0], [1.8, 1.9, 0.9],
                     WAXY[(k + Math.floor(seed)) % WAXY.length], { rz: PI });
            prev = q;
          }
        }
      };
    });
    /* The birthday balloon that got away and never got any further. */
    reg('fridge_balloon', function (spec) {
      var h = spec.h || 20, joy = -9;
      return {
        radius: 80,
        event: function (kind, msg, ctx) {
          if (kind === 'cp' && msg && msg.finish) { joy = Rigs.clock(); play(ctx, 'ss_fridge_party', spec.p, 0.8); }
        },
        draw: function (pen, t) {
          var age = t - joy, up = age < 3 ? Math.abs(Math.sin(age * 6)) * 3 * (1 - age / 3) : 0,
              top = [spec.p[0] + Math.sin(t * 0.7) * 2.6, spec.p[1] + h + Math.sin(t * 1.1) * 0.9 + up,
                     spec.p[2] + Math.cos(t * 0.6) * 1.8], prev = spec.p;
          for (var k = 1; k <= 10; k++) {
            var u = k / 10, q = [lerp(spec.p[0], top[0], u) + Math.sin(u * 7 + t * 2) * 0.5 * (1 - u),
                                 lerp(spec.p[1], top[1] - 7, u), lerp(spec.p[2], top[2], u) +
                                 Math.cos(u * 6 + t * 1.7) * 0.4 * (1 - u)];
            pen.rod(prev, q, 0.2, '#ffffff', null);
            prev = q;
          }
          var f = child(frame(top, Math.sin(t * 0.4) * 0.4, 1), [0, 0, 0], Math.sin(t * 0.9) * 0.08, 0,
                        Math.sin(t * 0.7) * 0.1);
          pen.part(f, 'balloon', [0, 0, 0], [13, 15, 13], '#ff3f5e', { m: 'glass' });
          pen.part(f, 'sph', [-3, 3.2, 3.6], [2.4, 3.6, 1.2], '#ffb8c4', { a: 0.8 });
          pen.part(f, 'box', [0, 1.2, 6.4], [9, 5, 0.1], '#ff3f5e',
                   { dec: sign('5 TODAY', '#ff3f5e', '#ffffff', 9, 5) });
          pen.part(f, 'cone', [0, -7.4, 0], [1.8, 1.4, 1.8], '#e02a48');
          if (age < 2.6) for (var c = 0; c < 26; c++) {
            var a = c * 2.4, v = age / 2.6, r = 3 + v * (8 + hash(c) * 14);
            pen.part(frame([spec.p[0] - 8 + Math.cos(a) * r,
                            spec.p[1] + 9 + v * 15 * (0.6 + hash(c * 3)) - v * v * 26,
                            spec.p[2] + 8 + Math.sin(a) * r], a, 1), 'box', [0, 0, 0], [0.9, 0.1, 0.6], WAXY[c % 6],
                     { rx: t * 9 + c, a: 1 - v * 0.6 });
          }
        }
      };
    });
    /* A spider on her thread from the ceiling: she comes down to see who has
       won, and goes up again.  Blocks. */
    reg('fridge_spider', function (spec) {
      return {
        radius: 80, blocks: true,
        draw: function (pen, t) {
          var drop = 18 + 15 * (0.5 - 0.5 * Math.cos(t * 0.32)), at = [spec.p[0] + Math.sin(t * 0.9) * 1.2,
                                                                       spec.p[1] - drop, spec.p[2]],
              f = frame(at, Math.sin(t * 0.3), 1);
          pen.rod(spec.p, at, 0.18, '#ffffff', { a: 0.7 }, 'box');
          pen.part(f, 'box', [0, 0, -1.4], [3.6, 3, 3.8], '#4a3a5a');
          pen.part(f, 'box', [0, 0.2, -1.4], [1.4, 3.1, 1.6], '#c84a6a');
          pen.part(f, 'box', [0, -0.3, 1.2], [2.4, 2.2, 2], '#3a2c48');
          for (var e = 0; e < 4; e++) pen.part(f, 'box', [(e % 2 ? 1 : -1) * (0.4 + (e > 1 ? 0.4 : 0)),
                                                          0.1 + (e > 1 ? 0.5 : 0), 2.24], [0.4, 0.4, 0.1], '#fff6a0',
                                               { m: 'neon' });
          for (var l = 0; l < 8; l++) {
            var s = l % 2 ? 1 : -1, i = Math.floor(l / 2), g = child(f, [s * 1.4, 0.4, 0.8 - i * 0.7], 0,
                                                                     s * (0.5 - i * 0.36), s * (0.7 +
                Math.sin(t * 5 + l) * 0.14));
            pen.part(g, 'box', [s * 1.6, 0, 0], [3.2, 0.36, 0.36], '#3a2c48');
            pen.part(child(g, [s * 3.2, 0, 0], 0, 0, -s * 1.5), 'box', [s * 1.5, 0, 0], [3, 0.3, 0.3], '#3a2c48');
          }
        }
      };
    });
    /* Iron filings: while the poles are flipped they stand up off everything
       and go round the magnets in clouds. */
    reg('fridge_filings', function (spec) {
      var on = 0, R = spec.r || 60, n = spec.n || 90;
      return {
        radius: R + 80,
        update: function (dt, t, ctx) { on = Rigs.approach(on, twistOn(ctx) ? 1 : 0, 2, dt); },
        draw: function (pen, t) {
          if (on < 0.03) return;
          for (var i = 0; i < n; i++) {
            var lobe = i % 3, a = t * (0.9 + hash(i) * 0.9) * (i % 2 ? 1 : -1) + hash(i * 3.1) * TAU,
                r = (0.25 + 0.75 * hash(i * 5.7)) * R * 0.5, cx = (lobe - 1) * R * 0.62;
            var p = [spec.p[0] + cx + Math.cos(a) * r * 1.2, spec.p[1] + Math.sin(a) * r * 0.7 + (lobe - 1) * 9,
                     spec.p[2] + 5 + Math.sin(a * 2 + i) * 4];
            pen.part(frame(p, 0, 1), 'box', [0, 0, 0], [0.24, 1.8, 0.24], i % 5 ? '#2a2e36' : '#8a94a4',
                     { rz: a, a: on, m: 'metal' });
          }
        }
      };
    });
  }

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('ss_fridge_ding', function (vol) {
      this.tone({ type: 'sine', freq: 2093, dur: 1.2, gain: 0.16 * vol });
      this.tone({ type: 'sine', freq: 4190, dur: 0.6, gain: 0.05 * vol });
      this.tone({ type: 'triangle', freq: 1047, dur: 0.5, gain: 0.05 * vol });
    });
    GA.register('ss_fridge_clunk', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, dur: 0.07, gain: 0.3 * vol });
      this.tone({ type: 'square', freq: 140, freqEnd: 90, dur: 0.09, gain: 0.08 * vol });
    });
    GA.register('ss_fridge_launch', function (vol) {
      this.tone({ type: 'sine', freq: 180, freqEnd: 940, dur: 0.42, gain: 0.16 * vol });
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 3200, dur: 0.8, gain: 0.2 * vol });
    });
    GA.register('ss_fridge_buzz', function (vol) {
      this.tone({ type: 'sawtooth', freq: 96, freqEnd: 74, dur: 0.24, gain: 0.05 * vol });
      this.tone({ type: 'square', freq: 48, dur: 0.24, gain: 0.03 * vol });
    });
    GA.register('ss_fridge_kick', function (vol) {
      this.tone({ type: 'sawtooth', freq: 320, freqEnd: 70, dur: 0.28, gain: 0.12 * vol });
      this.noise({ filter: 'bandpass', freq: 1800, freqEnd: 500, dur: 0.18, gain: 0.26 * vol });
    });
    GA.register('ss_fridge_open', function (vol) {
      this.noise({ filter: 'lowpass', freq: 700, freqEnd: 200, dur: 0.18, gain: 0.34 * vol });
      this.later(120, function () {
        this.tone({ type: 'sawtooth', freq: 150, freqEnd: 240, dur: 1.1, gain: 0.03 * vol });
        this.noise({ filter: 'bandpass', freq: 420, freqEnd: 900, dur: 1.3, gain: 0.1 * vol });
      });
    });
    GA.register('ss_fridge_shut', function (vol) {
      this.tone({ type: 'sine', freq: 84, freqEnd: 34, dur: 0.4, gain: 0.42 * vol });
      this.noise({ filter: 'lowpass', freq: 360, dur: 0.2, gain: 0.4 * vol });
      this.later(90, function () { this.noise({ filter: 'highpass', freq: 3600, dur: 0.22, gain: 0.07 * vol }); });
    });
    GA.register('ss_fridge_slide', function (vol) {
      this.noise({ filter: 'bandpass', freq: 520, freqEnd: 760, dur: 1.2, gain: 0.16 * vol });
    });
    GA.register('ss_fridge_bowl', function (vol) {
      this.tone({ type: 'sine', freq: 260, freqEnd: 90, dur: 0.2, gain: 0.22 * vol });
      this.noise({ filter: 'lowpass', freq: 800, dur: 0.12, gain: 0.3 * vol });
    });
    GA.register('ss_fridge_sigh', function (vol) {
      this.noise({ filter: 'bandpass', freq: 520, freqEnd: 210, dur: 1.5, gain: 0.2 * vol });
      this.tone({ type: 'sine', freq: 130, freqEnd: 84, dur: 1.2, gain: 0.05 * vol });
    });
    GA.register('ss_fridge_meow', function (vol) {
      this.tone({ type: 'sawtooth', freq: 420, freqEnd: 700, dur: 0.2, gain: 0.05 * vol });
      this.later(170, function () { this.tone({ type: 'sawtooth', freq: 700, freqEnd: 360, dur: 0.42,
                                                gain: 0.05 * vol }); });
    });
    GA.register('ss_fridge_phone', function (vol) {
      [0, 900].forEach(function (ms) {
        this.later(ms, function () { this.tone({ type: 'sawtooth', freq: 58, dur: 0.45, gain: 0.07 * vol }); });
      }, this);
    });
    GA.register('ss_fridge_ping', function (vol) {
      [0, 380, 760].forEach(function (ms) {
        this.later(ms, function () { this.tone({ type: 'square', freq: 1568, dur: 0.18, gain: 0.03 * vol }); });
      }, this);
    });
    GA.register('ss_fridge_drip', function (vol) {
      this.tone({ type: 'sine', freq: 1500, freqEnd: 620, dur: 0.09, gain: 0.1 * vol });
    });
    GA.register('ss_fridge_shuffle', function (vol) {
      for (var i = 0; i < 7; i++) this.later(i * 75, function () {
        this.noise({ filter: 'bandpass', freq: 2400 + Math.random() * 900, dur: 0.03, gain: 0.2 * vol });
      });
    });
    GA.register('ss_fridge_groan', function (vol) {
      this.tone({ type: 'sawtooth', freq: 92, freqEnd: 70, dur: 1.1, gain: 0.06 * vol });
      this.tone({ type: 'sine', freq: 140, freqEnd: 104, dur: 1.0, gain: 0.06 * vol });
    });
    GA.register('ss_fridge_blub', function (vol) {
      [0, 160, 290].forEach(function (ms, i) {
        this.later(ms, function () {
          this.tone({ type: 'sine', freq: 180 + i * 60, freqEnd: 90 + i * 40, dur: 0.13, gain: 0.14 * vol });
        });
      }, this);
    });
    GA.register('ss_fridge_tick', function (vol) {
      this.noise({ filter: 'bandpass', freq: 2600, dur: 0.05, gain: 0.16 * vol });
      this.later(70, function () { this.noise({ filter: 'bandpass', freq: 3400, dur: 0.07, gain: 0.16 * vol }); });
    });
    // the poles letting go of each other and coming back the other way round
    GA.register('ss_twist_polarity', function (vol) {
      this.tone({ type: 'sawtooth', freq: 62, freqEnd: 248, dur: 0.7, gain: 0.1 * vol });
      this.tone({ type: 'sine', freq: 740, freqEnd: 110, dur: 0.7, gain: 0.12 * vol });
      this.later(620, function () {
        this.tone({ type: 'sawtooth', freq: 248, freqEnd: 62, dur: 0.9, gain: 0.1 * vol });
        this.tone({ type: 'sine', freq: 110, freqEnd: 740, dur: 0.9, gain: 0.12 * vol });
        this.noise({ filter: 'bandpass', freq: 3000, freqEnd: 900, dur: 0.5, gain: 0.14 * vol });
      });
    });
    GA.register('ss_fridge_party', function (vol) {
      [[523, 0], [659, 130], [784, 260], [659, 390], [880, 560], [1047, 760], [784, 900],
       [1047, 1040]].forEach(function (n) {
        this.later(n[1], function () {
          this.tone({ type: 'triangle', freq: n[0], dur: 0.24, gain: 0.1 * vol });
          this.tone({ type: 'square', freq: n[0] * 2, dur: 0.1, gain: 0.02 * vol });
        });
      }, this);
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    Intro.register('ss_fridge', {
      name: 'Fridge Magnet Mountain',
      tagline: 'Hop the biscuits, ride the toast, trust the blue ones -- and get on the shelf when the door opens.',
      accent: '#ff8a3a',
      cues: [[0.4, 'ss_fridge_open', 0.9], [1.4, 'ss_fridge_ding', 0.6]],
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var K = Intro.kit, k = clamp((t - 0.5) / 1.4, 0, 1);
        ctx.fillStyle = '#0c1524'; ctx.fillRect(0, 0, K.VW, K.VH);
        ctx.fillStyle = '#9fe3cb'; ctx.fillRect(420, 0, 760, K.VH);
        var g = ctx.createLinearGradient(800 - 380 * k, 0, 800 + 380 * k, 0);
        g.addColorStop(0, '#cdeaff'); g.addColorStop(0.5, '#ffffff'); g.addColorStop(1, '#cdeaff');
        ctx.fillStyle = g; ctx.fillRect(800 - 380 * k, 0, 760 * k, K.VH);
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('ss_fridge', {
      sky: { top: '#86c8f4', horizon: '#ffe6b4', sun: [-0.46, 0.52, 0.72], clouds: 0.5, tint: '#fff2d8' },
      camera: [[20, 18, 46], [0, 12, 0], 52],
      build: function (parts, k) {
        k.box([0, 12, -8], [40, 44, 10], '#9fe3cb');
        k.box([0, 34.4, -8], [41, 1, 11], '#dfe6ee', { m: 'metal' });
        ['#ffd21a', '#34b24a', '#ff8b1f', '#8f48d8'].forEach(function (c, i) {
          k.box([-13 + i * 9, 6 + i * 3, 0], [6, 7, 6], c, { st: 1 });
        });
        k.player(-13, 0, 1.5, { y: 9.6, anim: 'run', time: 0.3 });
        k.player(5, 0, 1.5, { y: 15.6, anim: 'jump', time: 0.4 });
      }
    });
  }
})(window);
