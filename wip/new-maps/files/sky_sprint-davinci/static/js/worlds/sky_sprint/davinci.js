/* Leonardo's Skyworks (app/game/maps/events/sky_sprint/davinci.py): the
   browser's half of the course.  In here, in this order:

     the painters   walls, roofs, hay, hides -- and the notebooks' pages, drawn
                    in sepia with the writing running backwards
     the machines   the same sums as app/game/worlds/area_rules/sky_sprint/
                    davinci.py (keep the two in step), and how they look:
                      davinci_weight    the trebuchet's weight, the crane's block
                      davinci_catapult  the spoons in the yard
                      davinci_gear      the gears you ride
                      davinci_helix     the water-screw
                      davinci_bow       the great crossbow
                      davinci_figure    the figure in the square and the circle
                      davinci_ink       the quill, and the steps it draws
                      davinci_bird      the great bird
                      davinci_sketch    EUREKA!'s golden steps
                      davinci_keeper    the sacristan's roofs, the dome's tiles
                    and the looks of the stock ones: davinci_wing (the glider),
                    davinci_screw (the aerial screws), davinci_tortoise (the
                    ferry), davinci_wheel (the buckets), davinci_wind
     the rigs       everything else that moves: the workshop's people and its
                    cat, the mill, the haymakers, the town, the sky
     the sounds */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var INK = '#46280f', SEPIA = '#8a5426', PARCH = '#f6e4b4', PARCH_D = '#dcc084', CANVAS = '#ffe8b4', CANVAS_D = '#efcf8c',
      TIMBER = '#b0743c', TIMBER_L = '#d49a56', TIMBER_M = '#c4864a', TIMBER_D = '#6e4424', BRASS = '#e8b03c',
      GOLD = '#ffd040', VERM = '#ee4426', AZURE = '#3a9ae8', TERRA = '#e2662e', IRON = '#5a5650', STONE = '#e2d2a8',
      WATER = '#4cb8e4', FOAM = '#f0fbff', HAY = '#f2cf58', ROPE = '#b89a5e';

  // ================================================================ painters
  /* The surfaces.  Most are drawn see-through, in light and shade only, so
     one pattern does for a wall of any colour. */
  var T = global.Textures;
  if (T && T.registerPainter) (function () {
    var paint = T.registerPainter;
    var rnd = function (n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
    // rows of half-round roof tiles
    paint('davinci_tiles', function (c) {
      for (var i = 0; i < 16; i++) {
        var x = i * 8;
        c.fillStyle = 'rgba(70,20,0,0.34)'; c.fillRect(x, 0, 2.4, 128);
        c.fillStyle = 'rgba(255,200,140,0.26)'; c.fillRect(x + 4, 0, 2, 128);
        for (var j = 0; j < 8; j++) {
          c.fillStyle = 'rgba(70,20,0,0.30)'; c.fillRect(x, j * 16 + (i % 2) * 5, 8, 2);
          var k = rnd(i * 13 + j * 7);
          if (k > 0.72) { c.fillStyle = 'rgba(255,190,110,0.26)'; c.fillRect(x + 2, j * 16 + 2 + (i % 2) * 5, 6, 14); }
          else if (k < 0.2) { c.fillStyle = 'rgba(110,30,10,0.22)'; c.fillRect(x + 2, j * 16 + 2 + (i % 2) * 5, 6, 14); }
        }
      }
    });
    // town house fronts: shuttered windows, a door, a stone foot
    var shutters = [['#3f7a4e', 3, 2], ['#7a4a2a', 2, 3], ['#3a6a8a', 3, 3]];
    shutters.forEach(function (s, n) {
      paint('davinci_windows' + n, function (c) {
        var cols = s[1], rows = s[2];
        c.fillStyle = 'rgba(120,70,20,0.16)'; c.fillRect(0, 112, 128, 16);
        c.fillStyle = 'rgba(255,255,255,0.25)'; c.fillRect(0, 0, 128, 4);
        for (var i = 0; i < cols; i++) {
          for (var j = 0; j < rows; j++) {
            var w = 128 / cols, h = 108 / rows, x = i * w + w / 2, y = j * h + h / 2 + 4;
            if (j === rows - 1 && i === (n % cols)) {
              c.fillStyle = '#5a3218'; c.fillRect(x - 9, y - 8, 18, 128 - y + 8);
              c.beginPath(); c.arc(x, y - 8, 9, Math.PI, 0); c.fill();
              c.fillStyle = 'rgba(255,240,200,0.6)'; c.fillRect(x - 12, y - 10, 3, 60); c.fillRect(x + 9, y - 10, 3, 60);
              continue;
            }
            c.fillStyle = '#fff2d0'; c.fillRect(x - 9, y - 13, 18, 26);
            c.fillStyle = '#4a3a34'; c.fillRect(x - 6, y - 10, 12, 20);
            c.fillStyle = 'rgba(160,210,240,0.5)'; c.fillRect(x - 6, y - 10, 5, 9);
            c.fillStyle = s[0]; c.fillRect(x - 15, y - 11, 8, 22); c.fillRect(x + 7, y - 11, 8, 22);
            c.fillStyle = 'rgba(0,0,0,0.22)';
            for (var q = 0; q < 5; q++) { c.fillRect(x - 15, y - 9 + q * 4.4, 8, 1.4); c.fillRect(x + 7, y - 9 + q * 4.4, 8, 1.4); }
            c.fillStyle = 'rgba(120,70,20,0.5)'; c.fillRect(x - 11, y + 12, 22, 2.6);
            if ((i + j + n) % 3 === 0) {
              c.fillStyle = '#e8402a'; for (var f = 0; f < 5; f++) c.fillRect(x - 10 + f * 4.4, y + 8 + (f % 2) * 2, 3.2, 3.2);
              c.fillStyle = '#4a9a3a'; c.fillRect(x - 10, y + 11, 21, 2);
            }
          }
        }
      });
    });
    // dressed stone in courses, a slit window
    paint('davinci_stone', function (c) {
      for (var j = 0; j < 12; j++) {
        var h = 128 / 12, off = (j % 2) * 9;
        for (var i = -1; i < 8; i++) {
          var x = i * 18 + off, k = rnd(j * 17 + i * 5);
          c.fillStyle = k > 0.6 ? 'rgba(255,250,225,0.24)' : (k < 0.28 ? 'rgba(110,80,40,0.17)' : 'rgba(0,0,0,0)');
          c.fillRect(x, j * h, 18, h);
          c.fillStyle = 'rgba(96,66,30,0.30)'; c.fillRect(x, j * h, 1.6, h);
        }
        c.fillStyle = 'rgba(96,66,30,0.32)'; c.fillRect(0, j * h, 128, 1.6);
      }
      c.fillStyle = 'rgba(255,246,214,0.9)'; c.fillRect(54, 44, 20, 38); c.beginPath(); c.arc(64, 44, 10, Math.PI, 0); c.fill();
      c.fillStyle = '#4a3424'; c.fillRect(58, 46, 12, 34); c.beginPath(); c.arc(64, 46, 6, Math.PI, 0); c.fill();
    });
    // brick, the builders' putlog holes, an arched window
    paint('davinci_brick', function (c) {
      for (var j = 0; j < 20; j++) {
        var h = 6.4;
        for (var i = -1; i < 11; i++) {
          var x = i * 12.8 + (j % 2) * 6.4, k = rnd(j * 11 + i * 3);
          c.fillStyle = k > 0.66 ? 'rgba(255,190,130,0.26)' : (k < 0.3 ? 'rgba(90,24,6,0.22)' : 'rgba(0,0,0,0)');
          c.fillRect(x, j * h, 12.8, h);
          c.fillStyle = 'rgba(255,226,180,0.30)'; c.fillRect(x, j * h, 1.1, h);
        }
        c.fillStyle = 'rgba(255,226,180,0.34)'; c.fillRect(0, j * h, 128, 1.2);
      }
      c.fillStyle = 'rgba(60,24,10,0.75)';
      [[20, 24], [104, 24], [20, 98], [104, 98]].forEach(function (p) { c.fillRect(p[0], p[1], 5, 5); });
      c.fillStyle = '#ffe9c0'; c.fillRect(50, 48, 28, 40); c.beginPath(); c.arc(64, 48, 14, Math.PI, 0); c.fill();
      c.fillStyle = '#46281a'; c.fillRect(54, 50, 20, 36); c.beginPath(); c.arc(64, 50, 10, Math.PI, 0); c.fill();
      c.fillStyle = '#ffe9c0'; c.fillRect(62.6, 42, 2.8, 46);
    });
    // a dry-stone terrace wall
    paint('davinci_drystone', function (c) {
      for (var j = 0; j < 9; j++) {
        var x = -rnd(j) * 14, h = 128 / 9;
        while (x < 128) {
          var w = 8 + rnd(x * 3 + j * 19) * 14, k = rnd(x + j * 31);
          c.fillStyle = k > 0.55 ? 'rgba(255,246,214,' + (0.12 + k * 0.2) + ')' : 'rgba(96,70,36,' + (0.10 + k * 0.3) + ')';
          c.fillRect(x + 1, j * h + 1, w - 2, h - 2);
          x += w;
        }
        c.fillStyle = 'rgba(70,46,20,0.34)'; c.fillRect(0, j * h, 128, 1.4);
      }
      c.fillStyle = 'rgba(96,150,60,0.55)';
      for (var g = 0; g < 9; g++) c.fillRect(rnd(g * 3 + 1) * 120, rnd(g * 7 + 2) * 110, 7, 9 + rnd(g) * 9);
    });
    // the cathedral's flank: white marble panelled in green and rose
    paint('davinci_marble', function (c) {
      c.fillStyle = '#faf6ec'; c.fillRect(0, 0, 128, 128);
      for (var j = 0; j < 4; j++) {
        c.fillStyle = j % 2 ? '#efb09c' : '#4e8a64'; c.fillRect(0, j * 32, 128, 4);
        for (var i = 0; i < 4; i++) {
          var x = i * 32 + 4, y = j * 32 + 8;
          c.strokeStyle = '#4e8a64'; c.lineWidth = 2; c.strokeRect(x, y, 24, 20);
          if (j === 1 || j === 2) {
            c.fillStyle = '#5a4438'; c.fillRect(x + 8, y + 7, 8, 13); c.beginPath(); c.arc(x + 12, y + 7, 4, Math.PI, 0); c.fill();
          } else { c.fillStyle = '#efb09c'; c.fillRect(x + 5, y + 5, 14, 10); }
        }
      }
      c.fillStyle = 'rgba(120,90,60,0.12)'; c.fillRect(0, 118, 128, 10);
    });
    paint('davinci_belltower', function (c) {
      c.fillStyle = '#faf6ec'; c.fillRect(0, 0, 128, 128);
      c.fillStyle = '#4e8a64'; c.fillRect(0, 0, 10, 128); c.fillRect(118, 0, 10, 128); c.fillRect(0, 58, 128, 5);
      c.fillStyle = '#efb09c'; c.fillRect(10, 0, 5, 128); c.fillRect(113, 0, 5, 128); c.fillRect(0, 63, 128, 4);
      for (var i = 0; i < 2; i++) {
        var x = 38 + i * 52;
        c.save(); c.translate(x, 30); c.rotate(Math.PI / 4); c.fillStyle = '#efb09c'; c.fillRect(-11, -11, 22, 22);
        c.fillStyle = '#4e8a64'; c.fillRect(-6, -6, 12, 12); c.restore();
        c.fillStyle = '#4e8a64'; c.fillRect(x - 15, 76, 30, 52);
        c.fillStyle = '#faf6ec'; c.fillRect(x - 12, 80, 24, 48);
        c.fillStyle = '#5a4438'; c.fillRect(x - 9, 92, 7, 30); c.fillRect(x + 2, 92, 7, 30);
        c.beginPath(); c.arc(x - 5.5, 92, 3.5, Math.PI, 0); c.arc(x + 5.5, 92, 3.5, Math.PI, 0); c.fill();
      }
    });
    // one side of the drum: a great round window, green-framed panels
    paint('davinci_drum', function (c) {
      c.fillStyle = '#faf6ec'; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = '#4e8a64'; c.lineWidth = 5; c.strokeRect(6, 10, 116, 108);
      c.lineWidth = 3; c.strokeRect(14, 18, 24, 92); c.strokeRect(90, 18, 24, 92);
      c.fillStyle = '#efb09c'; c.fillRect(19, 24, 14, 80); c.fillRect(95, 24, 14, 80);
      c.save(); c.translate(64, 64); c.scale(0.8, 1.05);
      c.fillStyle = '#efb09c'; c.beginPath(); c.arc(0, 0, 34, 0, TAU); c.fill();
      c.fillStyle = '#faf6ec'; c.beginPath(); c.arc(0, 0, 29, 0, TAU); c.fill();
      c.fillStyle = '#4e8a64'; c.beginPath(); c.arc(0, 0, 25, 0, TAU); c.fill();
      c.fillStyle = '#33506a'; c.beginPath(); c.arc(0, 0, 20, 0, TAU); c.fill();
      c.fillStyle = 'rgba(190,226,250,0.6)'; c.beginPath(); c.arc(-6, -7, 8, 0, TAU); c.fill();
      c.restore();
    });
    // the south front: rose window, three doors
    paint('davinci_front', function (c) {
      c.fillStyle = '#faf6ec'; c.fillRect(0, 0, 128, 128);
      c.fillStyle = '#4e8a64'; for (var j = 0; j < 6; j++) c.fillRect(0, j * 22, 128, 2.4);
      c.fillStyle = '#efb09c'; for (var i = 0; i < 7; i++) c.fillRect(i * 21, 0, 2.4, 128);
      c.fillStyle = '#e8b03c'; c.beginPath(); c.arc(64, 34, 19, 0, TAU); c.fill();
      c.fillStyle = '#3a5a8a'; c.beginPath(); c.arc(64, 34, 16, 0, TAU); c.fill();
      c.strokeStyle = '#faf6ec'; c.lineWidth = 2;
      for (var k = 0; k < 8; k++) { c.beginPath(); c.moveTo(64, 34); c.lineTo(64 + Math.cos(k * TAU / 8) * 16, 34 + Math.sin(k * TAU / 8) * 16); c.stroke(); }
      [24, 64, 104].forEach(function (x, n) {
        var w = n === 1 ? 13 : 9;
        c.fillStyle = '#4e8a64'; c.beginPath(); c.moveTo(x - w - 5, 128); c.lineTo(x - w - 5, 92); c.lineTo(x, 70); c.lineTo(x + w + 5, 92); c.lineTo(x + w + 5, 128); c.fill();
        c.fillStyle = '#5a3218'; c.beginPath(); c.moveTo(x - w, 128); c.lineTo(x - w, 98); c.arc(x, 98, w, Math.PI, 0); c.lineTo(x + w, 128); c.fill();
      });
    });
    // limewash over rough brick, patched and stained
    paint('davinci_plaster', function (c) {
      for (var i = 0; i < 46; i++) {
        var x = rnd(i * 3 + 1) * 128, y = rnd(i * 7 + 2) * 128, r = 5 + rnd(i * 11) * 16;
        c.fillStyle = rnd(i * 5) > 0.5 ? 'rgba(255,250,230,0.10)' : 'rgba(120,80,40,0.055)';
        c.beginPath(); c.ellipse(x, y, r * 1.5, r, 0, 0, TAU); c.fill();
      }
      // where it has come away
      [[18, 92], [96, 30], [70, 112]].forEach(function (p, n) {
        c.fillStyle = 'rgba(160,80,44,0.5)';
        c.beginPath(); c.moveTo(p[0] - 9, p[1]); c.lineTo(p[0] - 3, p[1] - 7); c.lineTo(p[0] + 8, p[1] - 4); c.lineTo(p[0] + 10, p[1] + 5);
        c.lineTo(p[0] - 2, p[1] + 7); c.fill();
        c.strokeStyle = 'rgba(255,226,180,0.55)'; c.lineWidth = 1;
        for (var k = 0; k < 3; k++) { c.beginPath(); c.moveTo(p[0] - 7, p[1] - 3 + k * 4); c.lineTo(p[0] + 8, p[1] - 3 + k * 4); c.stroke(); }
      });
      c.strokeStyle = 'rgba(100,66,34,0.28)'; c.lineWidth = 0.9;
      for (var q = 0; q < 4; q++) {
        var cx = rnd(q * 31) * 128, cy = rnd(q * 17 + 3) * 60;
        c.beginPath(); c.moveTo(cx, cy);
        for (var s = 0; s < 6; s++) { cx += (rnd(q * 9 + s) - 0.5) * 14; cy += 6 + rnd(q + s * 3) * 8; c.lineTo(cx, cy); }
        c.stroke();
      }
    });
    // a plank door: battens, nails, long iron hinges
    paint('davinci_door', function (c) {
      for (var i = 0; i < 8; i++) {
        c.fillStyle = i % 2 ? 'rgba(0,0,0,0.10)' : 'rgba(255,220,180,0.12)'; c.fillRect(i * 16, 0, 16, 128);
        c.fillStyle = 'rgba(50,10,0,0.5)'; c.fillRect(i * 16, 0, 1.6, 128);
      }
      c.fillStyle = 'rgba(70,16,6,0.55)'; c.fillRect(0, 16, 128, 13); c.fillRect(0, 99, 128, 13);
      c.save(); c.translate(64, 64); c.rotate(-0.72); c.fillRect(-70, -6, 140, 12); c.restore();
      c.fillStyle = '#4a4640'; c.fillRect(0, 19, 100, 5); c.fillRect(0, 103, 100, 5);
      for (var k = 0; k < 6; k++) { c.beginPath(); c.arc(8 + k * 17, 21.5, 2.4, 0, TAU); c.arc(8 + k * 17, 105.5, 2.4, 0, TAU); c.fill(); }
    });
    // a crate: a frame, a cross, boards behind
    paint('davinci_crate', function (c) {
      for (var i = 0; i < 6; i++) { c.fillStyle = i % 2 ? 'rgba(80,40,10,0.16)' : 'rgba(255,230,180,0.10)'; c.fillRect(0, i * 21.4, 128, 21.4); }
      c.strokeStyle = 'rgba(80,42,14,0.75)'; c.lineWidth = 13; c.strokeRect(6.5, 6.5, 115, 115);
      c.lineWidth = 10; c.beginPath(); c.moveTo(12, 12); c.lineTo(116, 116); c.stroke();
      c.fillStyle = 'rgba(40,20,8,0.8)';
      [[8, 8], [120, 8], [8, 120], [120, 120]].forEach(function (p) { c.beginPath(); c.arc(p[0], p[1], 2.6, 0, TAU); c.fill(); });
    });
    // straw, every which way but mostly down
    paint('davinci_hay', function (c) {
      for (var i = 0; i < 260; i++) {
        var x = rnd(i * 3) * 128, y = rnd(i * 7 + 1) * 128, l = 8 + rnd(i * 5) * 18, a = (rnd(i * 11) - 0.5) * 0.9;
        c.strokeStyle = i % 3 ? (i % 3 === 1 ? 'rgba(160,110,20,0.42)' : 'rgba(255,246,190,0.55)') : 'rgba(120,80,10,0.28)';
        c.lineWidth = 1.3;
        c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(a) * l, y + Math.cos(a) * l); c.stroke();
      }
    });
    // a row of vines, leaves and dark bunches
    paint('davinci_vine', function (c) {
      for (var i = 0; i < 170; i++) {
        var x = rnd(i * 3) * 128, y = rnd(i * 7 + 1) * 128, r = 3 + rnd(i * 5) * 5;
        c.fillStyle = i % 3 ? (i % 3 === 1 ? 'rgba(30,80,20,0.42)' : 'rgba(170,220,90,0.42)') : 'rgba(20,60,20,0.35)';
        c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill();
      }
      for (var g = 0; g < 11; g++) {
        var gx = 6 + g * 12, gy = 60 + rnd(g) * 40;
        c.fillStyle = '#5a2a6a';
        for (var b = 0; b < 7; b++) { c.beginPath(); c.arc(gx + (b % 3) * 3 - 3, gy + Math.floor(b / 3) * 4, 2.3, 0, TAU); c.fill(); }
      }
    });
    // canvas stretched between two ribs (wings, sails): seams, pulls, a patch
    paint('davinci_canvas', function (c) {
      var g = c.createLinearGradient(0, 0, 128, 0);
      g.addColorStop(0, 'rgba(130,70,20,0.30)'); g.addColorStop(0.16, 'rgba(130,70,20,0)'); g.addColorStop(0.5, 'rgba(255,255,255,0.18)');
      g.addColorStop(0.84, 'rgba(130,70,20,0)'); g.addColorStop(1, 'rgba(130,70,20,0.30)');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = 'rgba(120,70,26,0.55)'; c.lineWidth = 1.4; c.setLineDash([5, 5]);
      [7, 121].forEach(function (x) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, 128); c.stroke(); });
      c.setLineDash([]);
      c.strokeStyle = 'rgba(140,84,34,0.20)'; c.lineWidth = 2;
      for (var k = 0; k < 7; k++) { var y = 8 + k * 18; c.beginPath(); c.moveTo(0, y); c.quadraticCurveTo(64, y + 9 + rnd(k) * 8, 128, y - 2); c.stroke(); }
      c.fillStyle = 'rgba(214,96,48,0.50)'; c.fillRect(74, 78, 20, 17);
      c.strokeStyle = 'rgba(110,50,20,0.8)'; c.lineWidth = 1.2; c.setLineDash([3, 2]); c.strokeRect(75, 79, 18, 15); c.setLineDash([]);
    });
    // the workshop's mark, as big as a cart, on every wing: a sun in a wheel
    paint('davinci_roundel', function (c) {
      c.clearRect(0, 0, 128, 128);
      [['#ee4426', 62], ['#ffe8b4', 52], ['#3a9ae8', 46], ['#ffe8b4', 28]].forEach(function (r) { c.fillStyle = r[0]; c.beginPath(); c.arc(64, 64, r[1], 0, TAU); c.fill(); });
      c.fillStyle = '#ffd040';
      for (var i = 0; i < 12; i++) { c.save(); c.translate(64, 64); c.rotate(i / 12 * TAU); c.beginPath(); c.moveTo(-5, -25); c.lineTo(0, i % 2 ? -36 : -43); c.lineTo(5, -25); c.fill(); c.restore(); }
      c.beginPath(); c.arc(64, 64, 25, 0, TAU); c.fill();
      c.strokeStyle = '#8a4a14'; c.lineWidth = 3; c.stroke();
      c.lineWidth = 2; [-10, 10].forEach(function (x) { c.beginPath(); c.arc(64 + x, 60, 3.4, Math.PI, 0); c.stroke(); });
      c.beginPath(); c.arc(64, 66, 10, 0.25, Math.PI - 0.25); c.stroke();
    });
    // a wicker screen
    paint('davinci_wicker', function (c) {
      c.fillStyle = 'rgba(90,50,16,0.30)'; c.fillRect(0, 0, 128, 128);
      for (var j = 0; j < 16; j++) {
        for (var i = 0; i < 8; i++) {
          var over = (i + j) % 2;
          c.fillStyle = over ? 'rgba(255,226,160,0.5)' : 'rgba(110,64,22,0.45)';
          c.beginPath(); c.ellipse(i * 16 + 8, j * 8 + 4, 8, 3.3, 0, 0, TAU); c.fill();
        }
      }
    });
    // the armoured tortoise's plates
    paint('davinci_plates', function (c) {
      for (var i = 0; i < 8; i++) {
        c.fillStyle = i % 2 ? 'rgba(90,46,14,0.22)' : 'rgba(255,220,160,0.16)'; c.fillRect(i * 16, 0, 16, 128);
        c.fillStyle = 'rgba(60,30,8,0.55)'; c.fillRect(i * 16, 0, 1.8, 128);
      }
      c.fillStyle = 'rgba(70,66,60,0.85)'; c.fillRect(0, 26, 128, 7); c.fillRect(0, 88, 128, 7);
      c.fillStyle = 'rgba(230,220,190,0.8)';
      for (var k = 0; k < 16; k++) { c.beginPath(); c.arc(k * 8 + 4, 29.5, 1.8, 0, TAU); c.arc(k * 8 + 4, 91.5, 1.8, 0, TAU); c.fill(); }
    });
    // where to come down: rings, a cross, and the advice the wrong way round
    paint('davinci_target', function (c) {
      c.fillStyle = PARCH; c.fillRect(0, 0, 128, 128);
      ['#ee4426', '#fbf0d2', '#ee4426', '#fbf0d2', '#ffd040'].forEach(function (col, i) {
        c.fillStyle = col; c.beginPath(); c.arc(64, 64, 60 - i * 12, 0, TAU); c.fill();
      });
      c.strokeStyle = 'rgba(70,40,15,0.55)'; c.lineWidth = 1.4;
      c.beginPath(); c.moveTo(64, 0); c.lineTo(64, 128); c.moveTo(0, 64); c.lineTo(128, 64); c.stroke();
      c.strokeStyle = 'rgba(70,40,15,0.8)'; c.lineWidth = 2; c.strokeRect(2, 2, 124, 124);
      c.save(); c.translate(64, 41); c.scale(-1, 1); c.fillStyle = INK; c.font = 'italic bold 13px Georgia, serif'; c.textAlign = 'center';
      c.fillText('LAND HERE', 0, 0); c.fillText('gently', 0, 52); c.restore();
    });

    /* ---- the notebooks' pages: a sheet with its stains, lines of writing that
       run from right to left, and a machine drawn on it */
    var sheet = function (c, seed) {
      c.fillStyle = PARCH; c.fillRect(0, 0, 128, 128);
      var g = c.createRadialGradient(64, 64, 30, 64, 64, 92);
      g.addColorStop(0, 'rgba(255,246,214,0.6)'); g.addColorStop(1, 'rgba(176,120,50,0.42)');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 7; i++) {
        c.fillStyle = 'rgba(160,104,40,' + (0.05 + rnd(seed + i) * 0.08) + ')';
        c.beginPath(); c.arc(rnd(seed * 3 + i * 7) * 128, rnd(seed * 5 + i * 11) * 128, 6 + rnd(seed + i * 3) * 14, 0, TAU); c.fill();
      }
      c.strokeStyle = 'rgba(120,76,30,0.55)'; c.lineWidth = 1.6; c.strokeRect(1, 1, 126, 126);
    };
    var scrawl = function (c, x, y, w, rows, seed, step) {
      c.strokeStyle = 'rgba(84,46,18,0.78)'; c.lineWidth = 1.05;
      for (var r = 0; r < rows; r++) {
        var px = x + w, py = y + r * (step || 5), end = x + rnd(seed + r * 5) * w * 0.25;
        while (px > end) {
          var word = 6 + rnd(px * 3 + r * 7 + seed) * 13;
          c.beginPath(); c.moveTo(px, py);
          for (var k = 0; k < word; k += 1.7) c.lineTo(px - k, py + (rnd(px + k * 13 + r) - 0.5) * 3.4 - (rnd(k * 7 + px) > 0.86 ? 3 : 0));
          c.stroke();
          px -= word + 3.4;
        }
      }
    };
    var pen_ = function (c, w, col) { c.strokeStyle = col || INK; c.lineWidth = w || 1.6; c.lineCap = 'round'; c.lineJoin = 'round'; };
    var line = function (c, pts, shut) {
      c.beginPath(); pts.forEach(function (p, i) { c[i ? 'lineTo' : 'moveTo'](p[0], p[1]); });
      if (shut) c.closePath(); c.stroke();
    };
    var ring_ = function (c, x, y, r, w) { c.beginPath(); c.arc(x, y, r, 0, TAU); if (w) c.lineWidth = w; c.stroke(); };
    var wash = function (c, col, pts) { c.fillStyle = col; c.beginPath(); pts.forEach(function (p, i) { c[i ? 'lineTo' : 'moveTo'](p[0], p[1]); }); c.fill(); };
    var cog = function (c, x, y, r, n, turn) {
      c.beginPath();
      for (var i = 0; i < n * 2; i++) {
        var a = i / (n * 2) * TAU + (turn || 0), q = i % 2 ? r : r * 1.18;
        c.lineTo(x + Math.cos(a - 0.06) * q, y + Math.sin(a - 0.06) * q); c.lineTo(x + Math.cos(a + 0.2) * q, y + Math.sin(a + 0.2) * q);
      }
      c.closePath(); c.stroke(); ring_(c, x, y, r * 0.24); ring_(c, x, y, r * 0.78);
      for (var s = 0; s < 6; s++) { var b = s / 6 * TAU + (turn || 0); line(c, [[x + Math.cos(b) * r * 0.24, y + Math.sin(b) * r * 0.24], [x + Math.cos(b) * r * 0.78, y + Math.sin(b) * r * 0.78]]); }
    };
    var pages = [
      function (c) {                                     // a wing
        wash(c, 'rgba(190,130,60,0.22)', [[12, 52], [58, 26], [118, 40], [102, 60], [80, 58], [62, 74], [44, 66], [24, 74]]);
        pen_(c, 2.2); line(c, [[12, 52], [58, 26], [118, 40]]);
        pen_(c, 1.3); line(c, [[118, 40], [102, 60], [80, 58], [62, 74], [44, 66], [24, 74], [12, 52]]);
        [[102, 60], [80, 58], [62, 74], [44, 66]].forEach(function (p) { line(c, [[58, 26], p]); });
        ring_(c, 58, 26, 3.4); scrawl(c, 12, 88, 104, 6, 3); scrawl(c, 74, 10, 44, 3, 9);
      },
      function (c) {                                     // the aerial screw
        pen_(c, 1.8); c.beginPath();
        for (var i = 0; i <= 60; i++) { var a = i / 60 * TAU * 1.6, r = 8 + (1 - i / 60) * 34; c.lineTo(64 + Math.cos(a) * r, 62 - i * 0.62 + Math.sin(a) * r * 0.32); }
        c.stroke();
        for (var k = 0; k < 11; k++) { var b = k / 11 * TAU * 1.6, q = 8 + (1 - k / 11) * 34; pen_(c, 1); line(c, [[64, 58 - k * 3.2], [64 + Math.cos(b) * q, 62 - k * 6.8 * 0.5 + Math.sin(b) * q * 0.32]]); }
        pen_(c, 2.2); line(c, [[64, 92], [64, 18]]); pen_(c, 1.8);
        c.beginPath(); c.ellipse(64, 88, 30, 8, 0, 0, TAU); c.stroke(); c.beginPath(); c.ellipse(64, 93, 30, 8, 0, 0, Math.PI); c.stroke();
        [-20, -8, 8, 20].forEach(function (x) { line(c, [[64, 62], [64 + x, 88]]); });
        scrawl(c, 8, 106, 112, 4, 21); scrawl(c, 92, 14, 28, 5, 5);
      },
      function (c) {                                     // gears
        pen_(c, 1.6); cog(c, 42, 44, 25, 14, 0.1); cog(c, 88, 58, 18, 10, 0.24); cog(c, 58, 88, 14, 8, 0);
        pen_(c, 1); line(c, [[42, 44], [88, 58], [58, 88], [42, 44]]);
        scrawl(c, 84, 88, 36, 7, 8); scrawl(c, 78, 10, 42, 5, 14);
      },
      function (c) {                                     // the armoured tortoise
        wash(c, 'rgba(170,110,50,0.25)', [[16, 78], [64, 26], [112, 78]]);
        pen_(c, 2); line(c, [[16, 78], [64, 26], [112, 78]], true); line(c, [[52, 39], [76, 39]]);
        pen_(c, 1.1); [28, 40, 52, 64, 76, 88, 100].forEach(function (x) { line(c, [[64, 26], [x, 78]]); });
        pen_(c, 2.4); [22, 40, 58, 76, 94].forEach(function (x) { line(c, [[x + 6, 76], [x + 2, 86]]); });
        pen_(c, 1.4); ring_(c, 34, 88, 6); ring_(c, 94, 88, 6); ring_(c, 64, 90, 6);
        scrawl(c, 10, 104, 108, 4, 31); scrawl(c, 84, 12, 34, 4, 2);
      },
      function (c) {                                     // the figure in the square and the circle
        pen_(c, 1.5); ring_(c, 64, 60, 44); c.strokeRect(27, 22, 74, 82);
        pen_(c, 5, '#7a4a20'); line(c, [[64, 42], [64, 66]]);
        pen_(c, 3.4, '#7a4a20');
        line(c, [[64, 66], [58, 103]]); line(c, [[64, 66], [70, 103]]); line(c, [[64, 66], [38, 97]]); line(c, [[64, 66], [90, 97]]);
        line(c, [[28, 45], [100, 45]]); line(c, [[64, 45], [32, 30]]); line(c, [[64, 45], [96, 30]]);
        c.fillStyle = '#7a4a20'; c.beginPath(); c.arc(64, 32, 6.4, 0, TAU); c.fill();
        scrawl(c, 8, 6, 112, 2, 6); scrawl(c, 8, 112, 112, 3, 17);
      },
      function (c) {                                     // the giant crossbow
        pen_(c, 2.4); c.beginPath(); c.moveTo(14, 66); c.quadraticCurveTo(30, 28, 64, 26); c.quadraticCurveTo(98, 28, 114, 66); c.stroke();
        pen_(c, 1.2); line(c, [[14, 66], [64, 82], [114, 66]]);
        pen_(c, 2); c.strokeRect(59, 20, 10, 78); pen_(c, 1.4);
        [[44, 60], [84, 60], [44, 84], [84, 84]].forEach(function (p) { ring_(c, p[0], p[1], 7); });
        pen_(c, 2.4); line(c, [[64, 8], [64, 78]]); line(c, [[60, 14], [64, 6], [68, 14]]);
        scrawl(c, 8, 106, 112, 4, 12); scrawl(c, 6, 10, 38, 4, 40);
      },
      function (c) {                                     // the great bird
        wash(c, 'rgba(190,130,60,0.20)', [[64, 46], [30, 20], [6, 40], [20, 46], [36, 56], [58, 62], [70, 62], [92, 56], [108, 46], [122, 40], [98, 20]]);
        pen_(c, 2); line(c, [[64, 46], [30, 20], [6, 40]]); line(c, [[64, 46], [98, 20], [122, 40]]);
        pen_(c, 1.2); [[20, 46], [36, 56], [52, 60]].forEach(function (p) { line(c, [[30, 20], p]); line(c, [[98, 20], [128 - p[0], p[1]]]); });
        line(c, [[6, 40], [20, 46], [36, 56], [58, 62]]); line(c, [[122, 40], [108, 46], [92, 56], [70, 62]]);
        pen_(c, 2.2); c.beginPath(); c.ellipse(64, 58, 6.5, 19, 0, 0, TAU); c.stroke(); line(c, [[60, 38], [64, 26], [68, 38]]);
        line(c, [[58, 76], [50, 90], [78, 90], [70, 76]]);
        scrawl(c, 8, 100, 112, 5, 23);
      },
      function (c) {                                     // the bicycle nobody believes in
        pen_(c, 2); ring_(c, 34, 66, 20); ring_(c, 94, 66, 20); pen_(c, 1);
        for (var i = 0; i < 8; i++) { var a = i / 8 * TAU; line(c, [[34, 66], [34 + Math.cos(a) * 20, 66 + Math.sin(a) * 20]]); line(c, [[94, 66], [94 + Math.cos(a) * 20, 66 + Math.sin(a) * 20]]); }
        pen_(c, 2.4); line(c, [[34, 66], [52, 40], [84, 40], [64, 68], [34, 66]]); line(c, [[64, 68], [50, 32]]); line(c, [[84, 40], [94, 66]]); line(c, [[84, 40], [82, 28], [94, 26]]);
        line(c, [[44, 31], [57, 31]]); pen_(c, 1.4); ring_(c, 64, 68, 6);
        scrawl(c, 10, 100, 86, 3, 13);
        c.save(); c.translate(78, 118); c.rotate(-0.08); c.fillStyle = '#c03a20'; c.font = 'italic bold 13px Georgia, serif'; c.fillText('no!', 14, 0); c.restore();
      },
      function (c) {                                     // the water-screw
        c.save(); c.translate(64, 56); c.rotate(-0.6); pen_(c, 1.8); c.strokeRect(-52, -13, 104, 26);
        for (var i = 0; i < 8; i++) { pen_(c, 1.6); c.beginPath(); c.ellipse(-44 + i * 12.6, 0, 4, 13, 0.25, 0, TAU); c.stroke(); }
        pen_(c, 2.6); line(c, [[-60, 0], [60, 0]]); c.restore();
        pen_(c, 1.4); for (var k = 0; k < 4; k++) { c.beginPath(); c.moveTo(6, 96 + k * 3); c.quadraticCurveTo(22, 91 + k * 3, 38, 96 + k * 3); c.stroke(); }
        scrawl(c, 56, 100, 64, 5, 3); scrawl(c, 8, 10, 46, 5, 27);
      },
      function (c) {                                     // the horse
        wash(c, 'rgba(170,110,50,0.22)', [[30, 52], [84, 48], [96, 28], [112, 34], [104, 46], [92, 60], [90, 72], [36, 72]]);
        pen_(c, 2.2); c.beginPath(); c.moveTo(34, 74); c.quadraticCurveTo(22, 56, 38, 50); c.quadraticCurveTo(62, 44, 80, 50); c.quadraticCurveTo(88, 34, 98, 26);
        c.lineTo(102, 20); c.lineTo(104, 28); c.lineTo(116, 38); c.lineTo(110, 44); c.lineTo(100, 42); c.quadraticCurveTo(96, 58, 92, 72); c.stroke();
        line(c, [[36, 72], [34, 98], [40, 98]]); line(c, [[48, 72], [52, 86], [46, 98], [52, 98]]); line(c, [[92, 72], [92, 98], [98, 98]]);
        line(c, [[82, 70], [92, 82], [84, 90]]); line(c, [[36, 72], [92, 72]]); pen_(c, 1.6);
        c.beginPath(); c.moveTo(32, 56); c.quadraticCurveTo(16, 62, 20, 86); c.stroke();
        scrawl(c, 8, 108, 112, 3, 19); scrawl(c, 8, 10, 60, 5, 33);
      },
      function (c) {                                     // a page of cats
        var cat = function (x, y, s, up) {
          pen_(c, 1.7); c.beginPath(); c.ellipse(x, y, 13 * s, 8 * s, 0, 0, TAU); c.stroke(); ring_(c, x + 13 * s, y - 7 * s, 5.4 * s);
          line(c, [[x + 9 * s, y - 11 * s], [x + 9.6 * s, y - 16 * s], [x + 13 * s, y - 12.6 * s]]); line(c, [[x + 14 * s, y - 12.6 * s], [x + 17.6 * s, y - 16 * s], [x + 17.6 * s, y - 10.6 * s]]);
          c.beginPath(); c.moveTo(x - 12 * s, y); c.quadraticCurveTo(x - 24 * s, y - (up ? 22 : -4) * s, x - 14 * s, y - (up ? 26 : -8) * s); c.stroke();
          [-7, -3, 5, 9].forEach(function (l) { line(c, [[x + l * s, y + 7 * s], [x + l * s, y + 14 * s]]); });
        };
        cat(34, 32, 1, true); cat(88, 34, 0.9, false); cat(40, 74, 1.2, true); cat(94, 78, 1.0, true);
        scrawl(c, 8, 102, 112, 5, 9);
      },
      function (c) {                                     // the parachute
        wash(c, 'rgba(190,130,60,0.20)', [[64, 12], [100, 50], [28, 50]]);
        pen_(c, 2); line(c, [[64, 12], [104, 48], [76, 58], [24, 50], [64, 12]]); line(c, [[64, 12], [76, 58]]);
        pen_(c, 1); [[104, 48], [76, 58], [24, 50]].forEach(function (p) { line(c, [p, [64, 84]]); });
        pen_(c, 2.4); line(c, [[64, 84], [64, 98]]); line(c, [[64, 98], [59, 108]]); line(c, [[64, 98], [69, 108]]); line(c, [[56, 80], [64, 88], [72, 80]]); ring_(c, 64, 79, 3.4);
        scrawl(c, 84, 74, 36, 8, 7); scrawl(c, 6, 72, 40, 8, 44);
      }
    ];
    pages.forEach(function (draw, n) { paint('davinci_p' + n, function (c) { sheet(c, n * 7 + 2); draw(c); }); });
    // the back of a page: writing, and only writing
    paint('davinci_writing', function (c) { sheet(c, 91); scrawl(c, 10, 14, 108, 20, 52, 5.6); });
    // a sheet of cloud: the writing alone, faint
    paint('davinci_cloud', function (c) {
      scrawl(c, 8, 22, 112, 15, 77, 6.2);
      pen_(c, 1.4, 'rgba(84,46,18,0.6)'); ring_(c, 34, 66, 15); line(c, [[19, 66], [49, 66]]); line(c, [[34, 51], [34, 81]]);
    });
    // over the figure's gate, for anybody with a looking-glass
    paint('davinci_mirrored', function (c) {
      c.fillStyle = PARCH; c.fillRect(0, 0, 128, 128);
      c.save(); c.scale(-1, 1); c.translate(-64, 88); c.scale(0.30, 3.2); c.fillStyle = INK; c.font = 'italic bold 27px Georgia, serif'; c.textAlign = 'center';
      c.fillText('one leg at a time', 0, 0); c.restore();
    });

    /* ---- and the things pinned up */
    paint('davinci_wanted', function (c) {
      sheet(c, 33);
      c.fillStyle = '#a02a14'; c.textAlign = 'center'; c.font = 'bold 21px Georgia, serif'; c.fillText('WANTED', 64, 25);
      c.fillStyle = INK; c.font = 'bold 13px Georgia, serif'; c.fillText('TEST PILOT', 64, 41);
      // the last one, as they were drawn
      pen_(c, 2); ring_(c, 64, 60, 8); line(c, [[64, 68], [64, 84]]); line(c, [[50, 60], [64, 73], [78, 60]]); line(c, [[64, 84], [57, 94]]); line(c, [[64, 84], [71, 94]]);
      pen_(c, 1.2, '#a02a14'); line(c, [[52, 50], [76, 92]]); line(c, [[76, 50], [52, 92]]);
      c.fillStyle = INK; c.font = 'italic 12px Georgia, serif'; c.fillText('(again)', 98, 58); c.fillText('meals. mostly soup.', 64, 108); c.fillText('own legs preferred', 64, 120);
    });
    paint('davinci_pizza', function (c) {
      sheet(c, 57);
      pen_(c, 2); c.beginPath(); c.arc(64, 58, 28, Math.PI, 0); c.lineTo(92, 76); c.lineTo(36, 76); c.closePath(); c.stroke();
      c.fillStyle = '#5a2a10'; c.beginPath(); c.arc(64, 70, 12, Math.PI, 0); c.lineTo(76, 76); c.lineTo(52, 76); c.fill();
      c.fillStyle = '#ff9a3a'; c.beginPath(); c.arc(64, 74, 7, Math.PI, 0); c.fill();
      pen_(c, 1.4); c.strokeRect(58, 18, 12, 13); c.beginPath(); c.moveTo(64, 16); c.quadraticCurveTo(56, 8, 66, 4); c.stroke();
      c.fillStyle = '#e8b050'; c.beginPath(); c.arc(105, 62, 12, 0, TAU); c.fill(); c.fillStyle = '#c83a20'; c.beginPath(); c.arc(105, 62, 9.4, 0, TAU); c.fill();
      c.fillStyle = '#fbf0d2'; [[102, 58], [109, 63], [103, 67]].forEach(function (p) { c.beginPath(); c.arc(p[0], p[1], 2.4, 0, TAU); c.fill(); });
      c.fillStyle = INK; c.textAlign = 'center'; c.font = 'bold 12px Georgia, serif'; c.fillText('ROUND DINNER', 64, 92); c.font = 'italic 11px Georgia, serif'; c.fillText('patent refused:', 64, 105); c.fillText('"too greasy"', 64, 118);
    });
    // the sitter with the smile, half done
    var smile = function (c, dim) {
      var g = c.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, '#8aa88a'); g.addColorStop(0.55, '#a8a068'); g.addColorStop(1, '#5a4a30');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      c.fillStyle = 'rgba(70,96,80,0.6)'; c.beginPath(); c.moveTo(0, 60); c.lineTo(22, 40); c.lineTo(40, 56); c.lineTo(92, 50); c.lineTo(110, 34); c.lineTo(128, 52); c.lineTo(128, 74); c.lineTo(0, 78); c.fill();
      c.fillStyle = '#2e2218'; c.beginPath(); c.ellipse(64, 50, 25, 33, 0, 0, TAU); c.fill(); c.fillRect(40, 50, 48, 40);
      c.fillStyle = '#4a3a24'; c.beginPath(); c.ellipse(64, 122, 46, 40, 0, Math.PI, 0); c.fill();
      c.fillStyle = '#e8cf9a'; c.beginPath(); c.ellipse(64, 50, 17, 23, 0, 0, TAU); c.fill(); c.fillRect(56, 66, 16, 22);
      c.beginPath(); c.ellipse(64, 90, 18, 9, 0, 0, TAU); c.fill();
      // no face at all but the smile
      c.strokeStyle = '#8a4a34'; c.lineWidth = 2.6; c.lineCap = 'round'; c.beginPath(); c.moveTo(55, 60); c.quadraticCurveTo(66, 67, 75, 57); c.stroke();
      c.strokeStyle = 'rgba(90,54,20,0.6)'; c.lineWidth = 1; for (var i = 0; i < 7; i++) { c.beginPath(); c.moveTo(20 + i * 14, 124); c.lineTo(28 + i * 13, 100); c.stroke(); }
      if (dim) { c.fillStyle = 'rgba(190,220,230,0.35)'; c.fillRect(0, 0, 128, 128); c.fillStyle = 'rgba(255,255,255,0.35)'; c.beginPath(); c.moveTo(10, 0); c.lineTo(46, 0); c.lineTo(0, 74); c.lineTo(0, 16); c.fill(); }
    };
    paint('davinci_smile', function (c) { smile(c); });
    paint('davinci_mirror', function (c) { c.save(); c.translate(128, 0); c.scale(-1, 1); smile(c, true); c.restore(); });
  })();

  // ================================================================ helpers
  var Rigs = global.Rigs, SM = global.SkyMachines;
  var frame, child, point, hash, clamp;
  if (Rigs) { frame = Rigs.frame; child = Rigs.child; point = Rigs.point; hash = Rigs.hash; clamp = Rigs.clamp; }
  function ease(f) { f = f < 0 ? 0 : (f > 1 ? 1 : f); return f * f * (3 - 2 * f); }
  function lerp(a, b, f) { return a + (b - a) * f; }
  function frac(v) { return v - Math.floor(v); }
  function play(ctx, name, at, vol) { if (ctx && ctx.sound) ctx.sound(name, at, vol); }
  /* How far frame f is from whoever is looking (0 in a picture of one thing). */
  function off(pen, f) { return pen.eye ? pen.away(f.p) : 0; }
  /* One of the maps' mannequins (static/js/game/mannequin.js) in frame f: plainer
     with distance, and nobody at all from the far side of the town. */
  function folk(pen, f, o) {
    var F = global.SkySprintFolk, d = off(pen, f), was = pen.near;
    if (!F || d > 230) return null;
    if (d > 70) pen.near = false;
    var fr = F.person(pen, f, o);
    pen.near = was;
    return fr;
  }
  function pose() { var M = global.Mannequin; return M ? M.merge.apply(M, arguments) : {}; }
  function idle(t, k) { var M = global.Mannequin; return M ? M.idle(t, k) : {}; }
  /* The hats of the place: an apprentice's soft red cap, the inventor's own. */
  var CAP = function (pen, f, o) {
    var c = o.hatColour || VERM;
    pen.part(f, 'cyl', [0, -0.12, 0], [1.86, 0.34, 1.8], o.band || '#8a2a14');
    pen.part(f, 'sph', [0.12, 0.16, -0.12], [2.2, 0.86, 2.1], c);
  };
  var MAESTRO = function (pen, f, o) {
    pen.part(f, 'cyl', [0, -0.14, 0], [1.9, 0.36, 1.84], '#5a2a6a');
    pen.part(f, 'cyl', [0, 0.16, -0.06], [2.5, 0.42, 2.4], '#7a3a8a');
    pen.part(f, 'feather', [0.9, 0.8, -0.4], [0.5, 1.9, 0.12], CANVAS, { rz: -0.5, rx: -0.3 });
  };
  var BEARD = function (pen, B, fr) { pen.part(fr.head, 'beard', [0, -0.02, 0.62], [1.15, 1.7, 0.5], '#f0ece0'); };
  var HATS = [VERM, AZURE, '#e8b03c', '#4e8a64', '#c8643a'];

  // =============================================================== machines
  if (SM && Rigs) {
    var HALF_W = 1.2, HALF_D = 0.9, HEIGHT = 5.4;
    var gap = function (px, py, a, b) {
      var dx = b[0] - a[0], dy = b[1] - a[1], size2 = dx * dx + dy * dy;
      var f = size2 < 1e-9 ? 0 : clamp(((px - a[0]) * dx + (py - a[1]) * dy) / size2, 0, 1);
      return Math.hypot(px - a[0] - dx * f, py - a[1] - dy * f);
    };
    var cooled = function (mem, dt) { mem.cool = Math.max(0, (mem.cool || 0) - dt); return mem.cool; };

    // ------------------------------------------------------------ the weight
    SM.register('davinci_weight', {
      clock: 'hammer',
      init: function (m) { m.ax = m.s.axis === 'x' ? 0 : 2; },
      angle: function (m, t) {
        var a = TAU * (t + (m.s.ph || 0)) / m.s.period;
        return [m.s.amp * Math.sin(a), Math.cos(a) >= 0 ? 1 : -1];
      },
      head: function (m, t) {
        var g = this.angle(m, t), at = m.s.pivot.slice();
        at[1] -= Math.cos(g[0]) * m.s.len;
        at[m.ax] += Math.sin(g[0]) * m.s.len;
        return [at, g[1]];
      },
      touch: function (m, body, t, dt) {
        var s = m.s, pos = body.pos, mem = SM.of(body, m), h = this.head(m, t), at = h[0], hd = s.head;
        cooled(mem, dt);
        if (mem.cool <= 0 && Math.abs(pos[0] - at[0]) < hd[0] / 2 + HALF_W && Math.abs(pos[2] - at[2]) < hd[2] / 2 + HALF_D &&
            pos[1] < at[1] + hd[1] / 2 && pos[1] + HEIGHT > at[1] - hd[1] / 2) {
          mem.cool = 0.8;
          return { knock: [m.ax === 0 ? h[1] : 0, m.ax === 0 ? 0 : h[1], s.force === undefined ? 34 : s.force, s.up === undefined ? 15 : s.up],
                   e: 'thwack' };
        }
        return null;
      },
      draw: function (pen, m, t, ctx) {
        var s = m.s, g = this.angle(m, t), hd = s.head, L = s.len;
        var f = child(frame(s.pivot, m.ax === 0 ? Math.PI / 2 : 0, 1), [0, 0, 0], -g[0], 0, 0);
        var low = Math.abs(g[0]) < 0.12;
        if (low !== m.st.low) { m.st.low = low; if (low) play(ctx, s.what === 'block' ? 'davinci_creak' : 'davinci_swoop', s.pivot, 0.55); }
        if (s.what === 'block') {
          // the crane's rope, its iron claw, and a block of marble
          pen.part(f, 'cyl', [0, -(L - hd[1] / 2 - 1.4) / 2, 0], [0.22, L - hd[1] / 2 - 1.4, 0.22], ROPE);
          pen.part(f, 'box', [0, -L + hd[1] / 2 + 1.1, 0], [2.0, 0.5, 0.6], IRON, { m: 'metal' });
          for (var e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * (hd[2] / 2 + 0.1), -L + hd[1] / 2 - 0.2, 0], [0.4, 2.6, 0.7], IRON, { m: 'metal' });
          pen.part(f, 'box', [0, -L, 0], [hd[2], hd[1], hd[0]], '#faf6ec', { dec: 'davinci_marble', dw: 1 });
          pen.part(f, 'box', [0, -L, 0], [hd[2] + 0.24, 0.5, hd[0] + 0.24], ROPE);
          return;
        }
        // the trebuchet: the beam on its axle, the bin of stones on the short
        // end, the long arm and its sling whipping about overhead
        pen.part(f, 'box', [0, -(L - 3) / 2, 0], [1.5, L - 3, 1.5], TIMBER);
        pen.part(f, 'box', [0, 8, 0], [1.2, 16, 1.2], TIMBER);
        pen.part(f, 'cyl', [0, 0, 0], [3.4, 2.4, 3.4], IRON, { rz: Math.PI / 2, m: 'metal' });
        for (var k = 0; k < 5; k++) pen.part(f, 'box', [0, -15 + k * 6.4, 0], [1.8, 0.5, 1.8], IRON, { m: 'metal' });
        var sling = child(f, [0, 16, 0], g[0] * 1.6, 0, 0);
        pen.part(sling, 'cyl', [0, 3, 0], [0.18, 6, 0.18], ROPE);
        pen.part(sling, 'box', [0, 6.4, 0], [1.6, 0.8, 1.4], '#8a5a2a');
        pen.part(f, 'box', [0, -L, 0], [hd[0], hd[1], hd[2]], TIMBER_D, { dec: 'davinci_crate', dw: 1 });
        for (var b = -1; b <= 1; b += 2) pen.part(f, 'box', [0, -L + b * hd[1] * 0.3, 0], [hd[0] + 0.3, 0.6, hd[2] + 0.3], IRON, { m: 'metal' });
        for (var q = 0; q < 5; q++) {
          pen.part(f, 'box', [(hash(q) - 0.5) * 3, -L + hd[1] / 2 + 0.5, (hash(q * 3) - 0.5) * 3], [1.7, 1.3, 1.5], q % 2 ? '#c0b090' : '#a89a7c', { ry: q });
        }
      },
      heard: function (m, e, msg, ctx) { if (e === 'thwack') play(ctx, 'davinci_thud', SM.where(ctx, msg), 0.9); }
    });

    // --------------------------------------------------------- the catapults
    SM.register('davinci_catapult', {
      clock: 'hazard',
      init: function (m) { m.st.shot = {}; },
      touch: function (m, body, t, dt) {
        var s = m.s, pos = body.pos, mem = SM.of(body, m);
        cooled(mem, dt);
        if (body.airborne || mem.cool > 0 || Math.abs(pos[1] - s.y) > 0.9) return null;
        for (var k = 0; k < s.arms.length; k++) {
          if (Math.abs(pos[0] - s.arms[k][0]) < s.r && Math.abs(pos[2] - s.arms[k][1]) < s.r) {
            mem.cool = 1.2;
            var v = SM.thrown(pos, s.lands[k], s.secs, 1, dt);
            return { fling: [v[0], v[1], v[2], s.secs + 0.3], legs: 0.2, e: 'sling', n: k };
          }
        }
        return null;
      },
      draw: function (pen, m, t) {
        var s = m.s;
        for (var k = 0; k < s.arms.length; k++) {
          var age = t - (m.st.shot[k] === undefined ? -99 : m.st.shot[k]);
          var up = age < 0 ? 0 : (age < 0.1 ? age / 0.1 : (age < 0.35 ? 1 : Math.max(0, 1 - (age - 0.35) / 0.8)));
          var f = frame([s.arms[k][0] + 5.8, s.y + 1.3, s.arms[k][1]], Math.PI / 2, 1);
          var a = child(f, [0, 0, 0], up * 1.32 + (age > 0.1 && age < 0.6 ? Math.sin(age * 60) * 0.05 : 0), 0, 0);
          // the skein it turns in, the arm, the spoon you step on
          pen.part(f, 'cyl', [0, 0, 0], [1.7, 5.0, 1.7], ROPE, { rz: Math.PI / 2 });
          pen.part(f, 'cyl', [2.3, 0, 0], [2.3, 0.5, 2.3], IRON, { rz: Math.PI / 2, m: 'metal' });
          pen.part(f, 'cyl', [-2.3, 0, 0], [2.3, 0.5, 2.3], IRON, { rz: Math.PI / 2, m: 'metal' });
          pen.part(a, 'box', [0, -0.35, -2.2], [0.9, 0.7, 4.6], TIMBER);
          pen.part(a, 'box', [0, -1.08, -5.8], [4.2, 0.36, 4.2], '#e0b070', { st: 1 });
          pen.part(a, 'box', [0, -0.9, -7.8], [4.4, 0.6, 0.3], VERM);
          for (var e = -1; e <= 1; e += 2) pen.part(a, 'box', [e * 2.1, -0.9, -5.8], [0.3, 0.6, 4.2], VERM);
          // an arrow on it, pointing the only way there is
          pen.part(a, 'arrow', [0, -0.86, -5.8], [2.0, 3.0, 0.1], up > 0.02 ? GOLD : '#ffe8a8', { rx: Math.PI / 2, m: 'neon' });
          pen.rod(point(f, [0, 0.4, -1.4]), point(a, [0, -0.5, -4.6]), 0.16, ROPE);
        }
      },
      heard: function (m, e, msg, ctx) {
        if (e !== 'sling') return;
        m.st.shot[msg.n || 0] = msg.t;
        play(ctx, 'davinci_twang', SM.where(ctx, msg), 1);
      }
    });

    // ------------------------------------------------- the canvas wings
    // (the stock glider: only the bots know there is more than one way)
    SM.register('davinci_glider', SM.KINDS.glider);

    // ------------------------------------------------------------- the gears
    SM.register('davinci_gear', {
      clock: 'hammer',
      init: function (m) {
        m.bodies = 1;
        var r = m.s.r, th = m.s.th;
        m.boxes = [0.2, 0.46, Math.PI / 4, Math.PI / 2 - 0.46, Math.PI / 2 - 0.2].map(function (a) {
          return [0, 0, Math.round(2000 * r * Math.cos(a)) / 1000, Math.round(2000 * r * Math.sin(a)) / 1000, -th, 0];
        });
      },
      pose: function (m, k, t) { var p = m.s.p; return [p[0], p[1], p[2], SM.wrap((m.s.ph || 0) + m.s.w * t)]; },
      shapes: function (m) { return m.boxes; },
      draw: function (pen, m, t) {
        var s = m.s, c = SM.colours(m), r = s.r, f = SM.frame(m, 0, t), n = Math.round(r * 2.3), k, a;
        if (!f) return;
        pen.part(f, 'cyl', [0, -s.th / 2, 0], [r * 2, s.th, r * 2], c[0], { st: 1 });
        if (off(pen, f) > 130) {                      // (a gear, from over the town)
          for (k = 0; k < 4; k++) pen.part(f, 'box', [0, 0.04, 0], [r * 1.8, 0.1, 1.2], c[3], { ry: k * Math.PI / 4 });
          for (k = 0; k < 12; k++) { a = k / 12 * TAU; pen.part(f, 'box', [Math.cos(a) * (r + 0.45), -s.th / 2, Math.sin(a) * (r + 0.45)], [1.5, s.th * 0.8, 2.0], k % 2 ? c[1] : c[3], { ry: -a }); }
          return;
        }
        // the felloes of the rim, darker, with their pegs
        for (k = 0; k < 12; k++) {
          a = (k + 0.5) / 12 * TAU;
          pen.part(f, 'box', [Math.cos(a) * r * 0.9, 0.03, Math.sin(a) * r * 0.9], [r * 0.47, 0.08, r * 0.18], k % 2 ? c[3] : TIMBER_M, { ry: -a + Math.PI / 2 });
          pen.part(f, 'cyl', [Math.cos(a) * r * 0.9, 0.12, Math.sin(a) * r * 0.9], [0.55, 0.16, 0.55], c[2], { m: 'metal' });
        }
        for (k = 0; k < 6; k++) {
          a = k / 6 * TAU;
          pen.part(f, 'box', [Math.cos(a) * r * 0.45, 0.04, Math.sin(a) * r * 0.45], [r * 0.7, 0.1, 1.1], c[3], { ry: -a });
        }
        for (k = 0; k < n; k++) {
          a = k / n * TAU;
          pen.part(f, 'box', [Math.cos(a) * (r + 0.45), -s.th / 2, Math.sin(a) * (r + 0.45)], [1.5, s.th * 0.8, 1.15], k % 2 ? c[1] : c[3], { ry: -a });
        }
        pen.part(f, 'cyl', [0, 0.1, 0], [3.6, 0.24, 3.6], IRON, { m: 'metal' });
        pen.part(f, 'cyl', [0, 0.2, 0], [2.4, 0.3, 2.4], c[2], { m: 'metal' });
        pen.part(f, 'box', [0, 0.32, 0], [1.2, 0.2, 1.2], IRON, { m: 'metal' });
        pen.part(f, 'cyl', [0, -s.th - 0.2, 0], [r * 1.7, 0.4, r * 1.7], c[1]);
        // which way it goes, chalked on
        for (k = 0; k < 2; k++) {
          a = k * Math.PI + 0.3;
          pen.part(f, 'arrow', [Math.cos(a) * r * 0.62, 0.13, Math.sin(a) * r * 0.62], [1.3, 2.6, 0.06], CANVAS,
                   { rx: Math.PI / 2, ry: 0, rz: s.w > 0 ? a : a + Math.PI });
        }
      },
      heard: function (m, e, msg, ctx) { if (e === 'ride' && msg.me) play(ctx, 'davinci_cog', m.s.p, 0.7); }
    });

    // ------------------------------------------------------- the water-screw
    SM.register('davinci_helix', {
      clock: 'hammer',
      init: function (m) { m.bodies = m.s.n; m.len = m.s.cum[m.s.cum.length - 1]; },
      place: function (m, k, t) { return SM.mod(m.s.v * t + k * m.len / m.bodies, m.len); },
      pose: function (m, k, t) { var q = SM.along(m.s.pts, m.s.cum, this.place(m, k, t)); return [q[0], q[1], q[2], 0]; },
      shapes: function (m) { var z = m.s.size; return [[0, 0, z[0], z[2], -z[1], 0]]; },
      draw: function (pen, m, t) {
        var s = m.s, w = s.size[0], th = s.size[1], d = s.size[2], k, q;
        for (k = 0; k < m.bodies; k++) {
          var at = this.pose(m, k, t), u = this.place(m, k, t), f = frame(at, 0, 1);
          if (u < s.cum[1] - 6 || u > s.cum[2] + 5) continue;           // (under a floor)
          pen.part(f, 'box', [0, -th / 2, 0], [w, th, d], '#e0b070', { st: 1 });
          pen.part(f, 'box', [0, 0.02, 0], [w - 1.2, 0.1, d - 1.2], WATER, { m: 'glass', a: 0.55 });
          for (q = -1; q <= 1; q += 2) {
            pen.part(f, 'box', [0, -0.35, q * (d / 2 - 0.12)], [w, 0.9, 0.3], q > 0 ? TIMBER_D : VERM);
            pen.part(f, 'box', [q * (w / 2 - 0.12), -0.35, 0], [0.3, 0.9, d], TIMBER_D);
          }
          // what spills over its lip
          for (q = 0; q < 4 && off(pen, f) < 90; q++) {
            var v = frac(t * 1.3 + q * 0.25 + k * 0.31);
            pen.part(f, 'box', [(hash(q + k * 7) - 0.5) * w * 0.9, -0.8 - v * v * 9, d / 2 + 0.3 + v * 1.2], [0.24, 0.9, 0.24], FOAM, { a: 0.7 * (1 - v) });
          }
        }
        // the screw itself: its shaft over the pockets, and the blade that comes
        // down between every two of them, travelling as they do
        var a = s.pts[1], b = s.pts[2], run = a[2] - b[2], rise = b[1] - a[1], L = Math.hypot(run, rise), lean = Math.atan2(rise, run);
        var F = child(frame([a[0], a[1], a[2]], Math.PI, 1), [0, 0, 0], -lean, 0, 0), up = 8.6, gapL = m.len / m.bodies / Math.cos(lean);
        pen.part(F, 'cyl', [0, up, L / 2], [1.7, L + 9, 1.7], TIMBER_D, { rx: Math.PI / 2 });
        pen.part(F, 'cyl', [0, up, L + 4.4], [3.0, 1.0, 3.0], BRASS, { rx: Math.PI / 2, m: 'metal' });
        pen.part(F, 'cyl', [0, up, -3.6], [3.0, 1.0, 3.0], BRASS, { rx: Math.PI / 2, m: 'metal' });
        var zero = (SM.mod(s.v * t, m.len / m.bodies) - s.cum[1]) / Math.cos(lean) + gapL / 2;
        var turns = off(pen, F) > 150 ? 8 : 14, n = Math.floor(L / gapL * turns), r0 = 0.8, r1 = 6.6, wide = TAU * r1 / turns * 0.92;
        for (k = 0; k < n; k++) {
          var z = (k + 0.5) / n * L, phi = TAU * (z - zero) / gapL, g = child(F, [0, up, z], 0, 0, phi);
          pen.part(g, 'box', [0, -(r0 + r1) / 2, 0], [wide, r1 - r0, 0.2], k % 2 ? CANVAS : '#f8d48c', { ry: 0.2, a: 0.86 });
          if (k % 2) pen.part(g, 'box', [0, -r1, 0], [wide + 0.2, 0.34, 0.5], VERM);
        }
      },
      heard: function (m, e, msg, ctx) { if (e === 'ride' && msg.me) play(ctx, 'davinci_slosh', SM.where(ctx, msg), 0.7); }
    });

    // --------------------------------------------------- the great crossbow
    SM.register('davinci_bow', {
      clock: 'hazard',
      touch: function (m, body, t, dt) {
        var s = m.s, pos = body.pos, mem = SM.of(body, m), p = s.p;
        cooled(mem, dt);
        if (mem.cool > 0 || Math.abs(pos[0] - p[0]) > s.r || Math.abs(pos[2] - p[2]) > s.r || !(pos[1] - p[1] > -1 && pos[1] - p[1] < 2.5)) {
          mem.t = 0;
          return null;
        }
        var first = !mem.t;
        mem.t = (mem.t || 0) + dt;
        if (mem.t >= s.fuse) {
          mem.t = 0;
          mem.cool = 2;
          var v = SM.thrown(pos, s.land, s.secs, s.g, dt);
          return { fling: [v[0], v[1], v[2], s.secs + 0.3], g: s.g, legs: 0.1, e: 'loose' };
        }
        var fx = { push: [(p[0] - pos[0]) * 5, (p[2] - pos[2]) * 5], legs: 0 };
        if (first) fx.e = 'seat';
        return fx;
      },
      draw: function (pen, m, t) {
        // in its own frame: +z the way it shoots, the sling at the middle
        var s = m.s, f = frame([s.p[0], s.p[1], s.p[2]], Math.atan2(s.nose[0] - s.p[0], s.nose[2] - s.p[2]), 1);
        var age = t - (m.st.shot === undefined ? -99 : m.st.shot);
        var drawn = age < 0 ? 1 : (age < 0.07 ? 1 - age / 0.07 : (age < 0.5 ? 0 : ease((age - 0.5) / 1.1)));
        var hum = age >= 0 && age < 0.9 ? Math.sin(age * 70) * 0.5 * (1 - age / 0.9) : 0;
        var front = 13.2, e, k;
        // the bow: five staves a side, sprung further back the more it is drawn
        for (e = -1; e <= 1; e += 2) {
          var at = child(f, [e * 1.6, 1.9, front], 0, 0, 0), bend = 0.05 + 0.115 * drawn - hum * 0.03;
          for (k = 0; k < 6; k++) {
            at = child(at, [k ? e * 4.4 : 0, 0, 0], 0, e * bend * (0.7 + k * 0.16), 0);
            pen.part(at, 'box', [e * 2.2, 0, 0], [4.7, 2.0 - k * 0.2, 1.7 - k * 0.17], k % 2 ? TIMBER : '#c88a4a');
            pen.part(at, 'box', [e * 4.2, 0, 0], [0.6, 2.3 - k * 0.2, 2.0 - k * 0.17], k === 5 ? BRASS : VERM, { m: k === 5 ? 'metal' : undefined });
          }
          var tip = point(at, [e * 4.3, 0, 0]), nock = point(f, [e * 1.3, 1.9, lerp(front - 3.4, -0.6, drawn) + hum]);
          pen.rod(tip, nock, 0.42, ROPE);
        }
        var z = lerp(front - 3.4, -0.6, drawn) + hum;
        pen.part(f, 'box', [0, 1.9, z], [3.0, 0.5, 0.5], ROPE);
        // the sling: a leather seat that goes with the string
        pen.part(f, 'box', [0, 0.06, z + 1.9], [3.6, 0.14, 3.4], '#8a4a2a');
        pen.part(f, 'box', [0, 1.4, z + 0.3], [3.4, 2.4, 0.3], '#a05a30', { dec: 'davinci_canvas' });
        for (e = -1; e <= 1; e += 2) {
          pen.part(f, 'cyl', [e * 3.9, 1.7, front], [2.2, 4.6, 2.2], ROPE);
          for (k = 0; k < 4; k++) pen.part(f, 'cyl', [e * 3.9, -0.2 + k * 1.25, front], [2.5, 0.34, 2.5], IRON, { m: 'metal' });
        }
        // the winch that hauls it back
        var turn = age > 0.5 && age < 1.6 ? age * 7 : t * 0.1;
        pen.part(f, 'cyl', [0, 0.9, -4.6], [1.4, 6.4, 1.4], TIMBER_D, { rz: Math.PI / 2 });
        for (e = -1; e <= 1; e += 2) for (k = 0; k < 4; k++) pen.part(child(f, [e * 3.5, 0.9, -4.6], turn + k * Math.PI / 2, 0, 0), 'box', [0, 1.3, 0], [0.3, 2.6, 0.3], VERM);
      },
      prompt: function (m, body) { var mem = body.mem[m.id]; return mem && mem.t > 0 ? 'Hold on to your hat...' : ''; },
      heard: function (m, e, msg, ctx) {
        if (e === 'loose') { m.st.shot = msg.t; play(ctx, 'davinci_bow', m.s.p, 1); }
        else if (e === 'seat') play(ctx, 'davinci_ratchet', m.s.p, msg.me ? 0.9 : 0.4);
      }
    });

    // ------------------------------------------- the figure in the square
    var KEYS = [[0, 0], [0.36, 0], [0.47, 1], [0.89, 1], [1, 0]];
    SM.register('davinci_figure', {
      clock: 'hammer',
      spread: function (m, t) { return SM.keyed(KEYS, SM.phase(t, m.s.period, m.s.ph || 0)); },
      limbs: function (m, t) {
        var s = m.s, out = [], k;
        if (s.mode === 'legs') {
          var w = 1.5 + this.spread(m, t) * s.foot, drop = Math.sqrt(Math.max(1, s.r * s.r - (w - 1.2) * (w - 1.2)));
          for (k = -1; k <= 1; k += 2) out.push([[k * 1.2, s.h], [k * w, s.h - drop]]);
          return out;
        }
        for (k = 0; k < s.n; k++) {
          var a = (s.ph || 0) + s.w * t + TAU * k / s.n;
          out.push([[0, s.h], [Math.sin(a) * s.r, s.h - Math.cos(a) * s.r]]);
        }
        return out;
      },
      touch: function (m, body, t, dt) {
        var s = m.s, pos = body.pos, mem = SM.of(body, m), dx = pos[0] - s.p[0];
        cooled(mem, dt);
        if (Math.abs(dx) > s.d + HALF_W || mem.cool > 0) return null;
        var z = pos[2] - s.p[2], y = pos[1] - s.p[1], rows = this.limbs(m, t), ups = [0.5, 2, 3.5, 5];
        for (var i = 0; i < rows.length; i++) {
          for (var k = 0; k < 4; k++) {
            if (gap(z, y + ups[k], rows[i][0], rows[i][1]) < s.th + 0.7) {
              mem.cool = 0.8;
              return { knock: [dx >= 0 ? 1 : -1, 0, s.force === undefined ? 26 : s.force, 13], e: 'limb' };
            }
          }
        }
        return null;
      },
      draw: function (pen, m, t) {
        // drawn in the gate's plane: x of its frame is z of the map
        var s = m.s, f = frame(s.p, -Math.PI / 2, 1), rows = this.limbs(m, t), M = global.Mannequin;
        var SKIN = M ? M.SKIN : '#e8d9b8', TOP = M ? M.TOP : '#6a5a48', LEGS = M ? M.LEGS : '#3a3d42';
        var th = s.th * 2, H = [0, s.h, 0];
        var limb = function (a, b, colour, w, foot) {
          var len = Math.hypot(b[0] - a[0], b[1] - a[1]), turn = Math.atan2(b[0] - a[0], a[1] - b[1]);
          var g = child(f, [a[0], a[1], 0], 0, 0, turn);
          pen.part(g, 'rlimb', [0, -len / 2, 0], [w, len, w * 0.95], colour);
          for (var j = 1; j <= 2; j++) pen.part(g, 'cyl', [0, -len * j / 3, 0], [w * 1.12, 0.42, w * 1.08], BRASS, { m: 'metal' });
          pen.part(g, foot ? 'rbox' : 'sph', [0, -len + (foot ? 0.3 : 0), foot ? -0.7 : 0], foot ? [w * 1.05, 1.1, w * 1.8] : [w * 1.05, w * 1.05, w * 1.05], foot ? LEGS : SKIN);
        };
        if (s.mode === 'legs') {
          var sp = this.spread(m, t), lift = -0.12 + sp * 0.72;
          limb(rows[0][0], rows[0][1], LEGS, th, true);
          limb(rows[1][0], rows[1][1], LEGS, th, true);
          pen.part(f, 'rbox', [0, s.h + 0.7, 0], [5.2, 2.6, 3.0], LEGS);
          pen.part(f, 'rbox', [0, s.h + 3.6, 0], [4.7, 4.2, 2.9], TOP);
          pen.part(f, 'rbox', [0, s.h + 7.0, 0], [6.2, 4.4, 3.1], TOP);
          pen.part(f, 'cyl', [0, s.h + 9.6, 0], [1.9, 1.2, 1.9], SKIN);
          pen.part(f, 'rhead', [0, s.h + 11.7, 0], [3.7, 3.7, 3.5], SKIN);
          for (var e = -1; e <= 1; e += 2) {
            var sh = [e * 3.6, s.h + 8.2], hand = [e * (3.6 + Math.cos(lift) * 9.2), s.h + 8.2 + Math.sin(lift) * 9.2];
            limb(sh, hand, SKIN, 2.0, false);
          }
          // the navel, which is where the circle's middle is, as everybody knows
          pen.part(f, 'cyl', [0, s.h + 2.4, -1.5], [0.7, 0.2, 0.7], BRASS, { rx: Math.PI / 2, m: 'metal' });
          // clear or not: the lamps on the frame
          for (e = -1; e <= 1; e += 2) {
            pen.part(f, 'sph', [e * 10.8, 24.6, -1.9], [1.5, 1.5, 1.0], sp < 0.25 ? '#7ae86a' : '#8a3a2a', { m: 'neon', a: sp < 0.25 ? 1 : 0.7 });
          }
          pen.part(f, 'sph', [0, 26.2, -2.0], [1.7, 1.7, 1.0], sp > 0.85 ? '#7ae86a' : '#8a3a2a', { m: 'neon', a: sp > 0.85 ? 1 : 0.7 });
          return;
        }
        var spin = (s.ph || 0) + s.w * t;
        rows.forEach(function (r, i) { limb(r[0], r[1], i % 4 < 2 ? LEGS : SKIN, i % 4 < 2 ? th : th * 0.86, i % 4 < 2); });
        // the body, head up between the arms, cartwheeling with them
        var g = child(f, H, 0, 0, spin + Math.PI / 4);
        pen.part(g, 'rbox', [0, -0.6, 0], [4.6, 3.0, 2.9], LEGS);
        pen.part(g, 'rbox', [0, 2.4, 0], [4.9, 4.6, 3.0], TOP);
        pen.part(g, 'cyl', [0, 5.1, 0], [1.8, 1.2, 1.8], SKIN);
        pen.part(g, 'rhead', [0, 7.1, 0], [3.3, 3.3, 3.1], SKIN);
        pen.part(f, 'cyl', [0, s.h, -1.9], [1.8, 0.6, 1.8], BRASS, { rx: Math.PI / 2, m: 'metal' });
      },
      prompt: function (m, body) {
        var p = body.pos, d = p[0] - m.s.p[0];
        if (d < 0 || d > 10 || Math.abs(p[2] - m.s.p[2]) > 14 || Math.abs(p[1] - m.s.p[1]) > 4) return '';
        return m.s.mode === 'legs' ? 'Legs apart: run between them. Legs together: round the outside' : 'Between two of its limbs, like a mill\'s sails';
      },
      heard: function (m, e, msg, ctx) { if (e === 'limb') play(ctx, 'davinci_bonk', SM.where(ctx, msg), 0.9); }
    });

    // --------------------------------------------------- the quill, the ink
    SM.register('davinci_ink', {
      clock: 'beat',
      init: function (m) { m.bodies = m.s.steps.length; },
      age: function (m, k, t) { return SM.mod(t + (m.s.ph || 0) - k * m.s.tau, m.s.period); },
      pose: function (m, k, t) {
        if (this.age(m, k, t) > m.s.hold) return null;
        var q = m.s.steps[k];
        return [q[0], q[1], q[2], 0];
      },
      shapes: function (m, k) { var q = m.s.steps[k]; return [[0, 0, q[3], q[4], -0.8, 0]]; },
      draw: function (pen, m, t, ctx) {
        var s = m.s, n = s.steps.length, k, q, u = SM.mod(t + (s.ph || 0), s.period);
        var ax = Math.abs(s.steps[n - 1][0] - s.steps[0][0]) > Math.abs(s.steps[n - 1][2] - s.steps[0][2]) ? 0 : 2;
        for (k = 0; k < n; k++) {
          q = s.steps[k];
          var age = this.age(m, k, t), f = frame([q[0], q[1], q[2]], 0, 1), w = q[3], d = q[4];
          if (age > s.hold) {
            // only pencilled in: four corners and a guess
            for (var c = 0; c < 4; c++) {
              var sx = c % 2 ? 1 : -1, sz = c < 2 ? 1 : -1;
              pen.part(f, 'box', [sx * (w / 2 - 0.6), -0.05, sz * d / 2], [1.2, 0.08, 0.1], SEPIA, { a: 0.45 });
              pen.part(f, 'box', [sx * w / 2, -0.05, sz * (d / 2 - 0.6)], [0.1, 0.08, 1.2], SEPIA, { a: 0.45 });
            }
            continue;
          }
          var grow = Math.min(1, age / 0.16), left = s.hold - age, wet = Math.max(0, 1 - age / 0.7);
          var fade = left < 0.6 ? 0.35 + 0.65 * Math.abs(Math.sin(left * 16)) : 1;
          // the wash, the outline, the hatching; the ink bleeds a little while it is wet
          pen.part(f, 'box', [0, -0.4, 0], [w * grow, 0.8, d * grow], left < 0.6 ? '#e6cf96' : PARCH, { st: 1, a: fade < 1 ? fade * 0.9 : undefined });
          for (var e = -1; e <= 1; e += 2) {
            pen.part(f, 'box', [0, -0.38, e * d / 2 * grow], [w * grow + 0.3, 0.92, 0.34], INK, { a: fade });
            pen.part(f, 'box', [e * w / 2 * grow, -0.38, 0], [0.34, 0.92, d * grow], INK, { a: fade });
          }
          for (var h = 0; h < 5 && off(pen, f) < 120; h++) {
            var hz = (h - 2) * 1.3, long = (ax === 0 ? d : w) * (0.5 - Math.abs(h - 2) * 0.08) * grow;
            pen.part(f, 'box', ax === 0 ? [hz, 0.03, 0] : [0, 0.03, hz], ax === 0 ? [0.12, 0.06, long] : [long, 0.06, 0.12], SEPIA, { ry: 0.5, a: 0.8 * fade });
          }
          if (wet > 0) pen.part(f, 'box', [0, 0.06, 0], [w * grow, 0.05, d * grow], '#5a3a8a', { a: wet * 0.4 });
          for (var b = 0; b < 5 && age < 0.8; b++) {
            var v = age / 0.8;
            pen.part(f, 'sph', [(hash(b + k) - 0.5) * w * (1 + v), v * 5 - v * v * 12, (hash(b * 3 + k) - 0.5) * d * (1 + v)], [0.35, 0.35, 0.35], INK, { a: 1 - v });
          }
        }
        // the quill: down to the page as it draws, back to the pot between
        var at = u / s.tau, busy = at < n - 0.2, i = Math.min(n - 1, Math.floor(at)), a0 = s.steps[i], tip;
        if (busy) {
          var fr = frac(at), sw = Math.sin(fr * TAU * 1.5);
          tip = ax === 0 ? [a0[0] + (fr - 0.5) * a0[3] * (s.steps[n - 1][0] > s.steps[0][0] ? 1 : -1), a0[1] + 0.3, a0[2] + sw * a0[4] * 0.42]
                         : [a0[0] + sw * a0[3] * 0.42, a0[1] + 0.3, a0[2] + (fr - 0.5) * a0[4] * (s.steps[n - 1][2] > s.steps[0][2] ? 1 : -1)];
        } else {
          var z0 = s.steps[0], z1 = s.steps[n - 1], back = ease((at - n + 0.2) / Math.max(0.5, s.period / s.tau - n));
          tip = [lerp(z1[0], z0[0], back), lerp(z1[1], z0[1], back) + 2 + Math.sin(back * Math.PI) * 13, lerp(z1[2], z0[2], back)];
        }
        var qf = child(frame(tip, ax === 0 ? Math.PI / 2 : 0, 1), [0, 0, 0], 0.5 + (busy ? Math.sin(t * 26) * 0.07 : 0.1), 0, 0.35);
        pen.part(qf, 'cone', [0, 0.8, 0], [0.5, 1.7, 0.5], INK, { rx: Math.PI });
        pen.part(qf, 'cyl', [0, 5, 0], [0.42, 7.4, 0.42], '#fff8e4');
        for (k = 0; k < 9; k++) {
          var vw = [1.5, 2.3, 2.9, 3.2, 3.2, 3.0, 2.5, 1.8, 0.9][k];
          pen.part(qf, 'box', [0.2, 6.2 + k * 1.35, 0], [vw, 1.45, 0.14], k % 3 === 2 ? '#e4ecf4' : '#ffffff', { rz: -0.18 - k * 0.02, ry: k * 0.03 });
        }
        if (busy && m.st.at !== i) { m.st.at = i; play(ctx, 'davinci_scratch', tip, 0.6); }
      },
      prompt: function (m, body) {
        var q = m.s.steps[0], p = body.pos, d = Math.hypot(p[0] - q[0], p[2] - q[2]);
        return d < 13 && d > 3 && Math.abs(p[1] - q[1]) < 2.5 ? 'Run with the quill -- each step fades a moment after it is drawn' : '';
      },
      heard: function (m, e, msg, ctx) { if (e === 'ride' && msg.me) play(ctx, 'davinci_page', SM.where(ctx, msg), 0.5); }
    });

    // ------------------------------------------------------- the great bird
    SM.register('davinci_bird', {
      clock: 'beat',
      LEE: 5.4,
      init: function (m) {
        var segs = m.s.segs;
        m.bodies = segs.length;
        m.x0 = Math.min.apply(null, segs.map(function (q) { return q[0] - q[3] / 2; }));
        m.x1 = Math.max.apply(null, segs.map(function (q) { return q[0] + q[3] / 2; }));
      },
      beat: function (m, t) { return SM.phase(t, m.s.period, m.s.ph || 0); },
      heave: function (m, k, t) {
        var x = this.beat(m, t);
        return m.s.heave * Math.sin(TAU * (x - 0.05)) + 0.22 * Math.sin(TAU * (x - k * 0.09));
      },
      pose: function (m, k, t) { var q = m.s.segs[k]; return [q[0], q[1] + this.heave(m, k, t), q[2], 0]; },
      shapes: function (m, k) {
        var q = m.s.segs[k], rows = [[0, 0, q[3], q[4], -1.4, 0]];
        m.s.walls.forEach(function (w) { if (w[0] === k) rows.push([q[3] / 2 - 0.5, w[1], 0.8, w[2], 0, 5]); });
        return rows;
      },
      blowing: function (m, t) {
        var x = this.beat(m, t) / m.s.gust;
        return x > 0 && x < 1 ? Math.sqrt(Math.sin(x * Math.PI)) : 0;
      },
      lee: function (m, pos) {
        for (var i = 0; i < m.s.walls.length; i++) {
          var w = m.s.walls[i], q = m.s.segs[w[0]], ahead = q[0] + q[3] / 2 - 0.5 - pos[0];
          if (ahead >= -0.5 && ahead <= this.LEE && Math.abs(pos[2] - q[2] - w[1]) <= w[2] / 2 + 0.2) return true;
        }
        return false;
      },
      touch: function (m, body, t) {
        var blow = this.blowing(m, t), pos = body.pos, mem = SM.of(body, m);
        if (blow <= 0) { mem.hit = false; return null; }
        if (!(m.x0 <= pos[0] && pos[0] <= m.x1) || Math.abs(pos[2] - m.s.segs[0][2]) > 7) return null;
        if (this.lee(m, pos)) return null;
        var fx = { push: [-SM.p(m, 'push') * blow, 0] };
        if (!mem.hit) {
          mem.hit = true;
          fx.e = 'gust';
          if (!body.airborne) fx.vy = SM.p(m, 'lift');
        }
        return fx;
      },
      draw: function (pen, m, t, ctx) {
        // each board's own frame faces the way the bird does (+z forward, +x its left)
        var s = m.s, self = this, n = m.bodies, x = this.beat(m, t), k, e, j, F = [];
        for (k = 0; k < n; k++) { var at = this.pose(m, k, t); F.push(frame([at[0], at[1], at[2]], Math.PI / 2, 1)); }
        if (m.st.beat === undefined || (x < 0.2 && m.st.beat > 0.8)) play(ctx, 'davinci_wingbeat', F[5].p, 1);
        m.st.beat = x;
        for (k = 0; k < n; k++) {
          var q = s.segs[k], L = q[3], W = q[4], f = F[k], fat = [0.5, 0.7, 0.9, 1, 1.08, 1.08, 1, 0.9, 0.75, 0.6][k];
          pen.part(f, 'box', [0, -0.7, 0], [W, 1.4, L + 0.04], k % 2 ? '#e0b070' : TIMBER_L, { st: 1 });
          // the hull under it: ribs, a keel, canvas stretched over them
          pen.part(f, 'box', [0, -1.4 - 4.2 * fat, 0], [2.2, 1.2, L + 0.1], TIMBER_D);
          for (e = -1; e <= 1; e += 2) {
            pen.part(f, 'box', [e * (W / 2 + 0.12), -0.3, 0], [0.5, 1.5, L + 0.1], VERM);
            var side = child(f, [e * (W / 2 - 0.1), -1.1, 0], 0, 0, -e * Math.atan2(W / 2 - 1.2, 4.2 * fat));
            var len = Math.hypot(W / 2 - 1.2, 4.2 * fat);
            pen.part(side, 'box', [0, -len / 2, 0], [0.34, len, L + 0.05], k % 2 ? CANVAS : '#f6d288', { dec: 'davinci_canvas', dw: 1 });
            pen.part(side, 'box', [e * 0.2, -len / 2, 0], [0.5, len, 0.7], TIMBER_D);
          }
        }
        // the screens on its back
        s.walls.forEach(function (w) {
          var q = s.segs[w[0]], f = F[w[0]], z = q[3] / 2 - 0.5;
          pen.part(f, 'box', [-w[1], 2.5, z], [w[2], 5, 0.5], '#d8a860', { dec: 'davinci_wicker', dw: 1 });
          for (var u = -1; u <= 1; u += 1) pen.part(f, 'box', [-w[1] + u * (w[2] / 2 - 0.2), 2.7, z], [0.5, 5.4, 0.8], TIMBER_D);
          pen.part(f, 'box', [-w[1], 5.2, z], [w[2] + 0.5, 0.5, 0.8], VERM);
          pen.part(child(f, [-w[1], 3.2, z - 0.32], 0, Math.PI, 0), 'box', [0, 0, 0], [2.4, 2.4, 0.08], PARCH, { dec: 'davinci_p' + (w[0] % 12) });
        });
        // the arch amidships that carries the cables
        var mid = F[5], H = 11;
        for (e = -1; e <= 1; e += 2) pen.rod(point(mid, [e * 5.4, -1, -3]), point(mid, [e * 2.2, H, -3]), 0.8, TIMBER);
        pen.part(mid, 'box', [0, H, -3], [6.4, 1.0, 1.0], VERM);
        pen.part(mid, 'cyl', [0, H + 1.2, -3], [2.4, 0.7, 2.4], BRASS, { rx: Math.PI / 2, m: 'metal' });

        // ---- the wings: down hard from the start of the beat, up slowly
        var A = 0.52, swing = function (u) { u = frac(u); return u < 0.4 ? A * Math.cos(Math.PI * u / 0.4) : -A * Math.cos(Math.PI * (u - 0.4) / 0.6); };
        var up = swing(x), bend = swing(x - 0.12) - up * 0.55, fold = x > 0.4 ? Math.sin((x - 0.4) / 0.6 * Math.PI) * 0.22 : 0;
        for (e = -1; e <= 1; e += 2) {
          var root = child(mid, [e * 5.2, 0.6, 1], 0, 0, e * (up * 0.9 + 0.12));
          var inner = 29, outer = 35, chord = [27, 29.5, 28, 29, 26], i, w;
          pen.part(root, 'box', [e * inner / 2, 0, 6.6], [inner, 1.7, 1.7], TIMBER);
          pen.part(root, 'box', [e * inner / 2, -0.1, -3], [inner, 0.7, 0.7], TIMBER_D);
          for (i = 0; i < 5; i++) {
            w = inner / 5;
            pen.part(root, 'box', [e * (i + 0.5) * w, 0, 6.6 - chord[i] / 2], [w + 0.04, 0.2, chord[i]], i % 2 ? CANVAS : '#fbd692', { dec: 'davinci_canvas', dw: 1 });
            pen.part(root, 'box', [e * i * w, 0.06, 6.6 - chord[i] / 2 - 0.4], [0.6, 0.66, chord[i] + 1.6], TIMBER_D);
            pen.part(root, 'wedge', [e * (i + 0.5) * w, 0, 6.6 - chord[i] - 0.9], [w, 0.2, 1.8], VERM, { ry: Math.PI });
          }
          for (i = -1; i <= 1; i += 2) pen.part(child(root, [e * 15.5, i * 0.16, -6.4], -i * Math.PI / 2, 0, 0), 'box', [0, 0, 0], [15, 15, 0.1], CANVAS, { dec: 'davinci_roundel', a: -1 });
          var elbow = child(root, [e * inner, 0, 0], 0, e * fold, e * (bend + 0.05));
          pen.part(elbow, 'sph', [0, 0, 6.6], [3.0, 3.0, 3.0], BRASS, { m: 'metal' });
          pen.part(elbow, 'box', [e * outer * 0.46, 0.1, 5.4], [outer * 0.94, 1.3, 1.3], TIMBER, { ry: e * 0.07 });
          var reach = [25, 24, 21, 17, 12, 7];
          for (i = 0; i < 6; i++) {
            w = outer / 6;
            var z0 = 6.4 - i * 0.55;
            pen.part(elbow, 'box', [e * (i + 0.5) * w, 0, z0 - reach[i] / 2], [w + 0.04, 0.2, reach[i]], i % 2 ? '#fbd692' : CANVAS, { dec: 'davinci_canvas', dw: 1 });
            pen.part(elbow, 'box', [e * i * w, 0.06, z0 - reach[i] / 2 - 0.8], [0.5, 0.56, reach[i] + 2.4], TIMBER_D);
            if (i === 5) pen.part(elbow, 'cone', [e * outer, 0, z0 - 3], [1.6, 6, 0.6], VERM, { rz: -e * Math.PI / 2 });
          }
          // the crank at the shoulder, and the cables up over the arch
          pen.part(child(mid, [e * 5.6, -0.6, 1], t * 3.2, 0, 0), 'cyl', [0, 0, 0], [4.2, 0.6, 4.2], IRON, { rz: Math.PI / 2, m: 'metal' });
          pen.part(child(mid, [e * 6.0, -0.6, 1], t * 3.2, 0, 0), 'box', [0, 1.4, 0], [0.6, 3.2, 0.6], BRASS, { m: 'metal' });
          pen.rod(point(mid, [e * 2.4, H, -3]), point(root, [e * inner, 0.8, 6.6]), 0.26, ROPE);
          pen.rod(point(mid, [e * 2.4, H, -3]), point(elbow, [e * outer * 0.8, 0.6, 3]), 0.2, ROPE);
          pen.rod(point(mid, [e * 4.4, -5, 0]), point(root, [e * inner * 0.86, -0.6, 2]), 0.24, ROPE);

          // whoever makes it go: a crew in baskets under each wing, at the pedals
          for (j = 0; j < 2 && off(pen, mid) < 190; j++) {
            var bay = F[j ? 7 : 3], bz = j ? 0 : -1, bx = s.segs[j ? 7 : 3][4] / 2 + 2.2;
            var b = child(bay, [e * bx, -3.0, bz], 0, 0, 0), a = t * 5 + j * 1.7 + e;
            pen.part(b, 'box', [0, -0.5, -0.4], [3.2, 1.0, 3.6], '#c89a50', { dec: 'davinci_wicker', dw: 1 });
            pen.part(b, 'box', [0, 0.9, -2.0], [3.2, 2.4, 0.4], '#c89a50', { dec: 'davinci_wicker', dw: 1 });
            pen.rod(point(b, [e * -1.4, 0, -1.8]), point(bay, [e * (bx - 2.4), 0.2, bz - 1.8]), 0.3, ROPE);
            pen.rod(point(b, [e * -1.4, 0, 1.4]), point(bay, [e * (bx - 2.4), 0.2, bz + 1.4]), 0.3, ROPE);
            pen.part(child(b, [0, 0.4, 3.0], a, 0, 0), 'box', [0, 0, 0], [2.4, 0.3, 2.0], BRASS, { m: 'metal' });
            folk(pen, child(b, [0, 0, -0.6], 0, 0, 0), pose(idle(t, j * 3 + e), { sit: 'chair', seat: 0.2, ll: Math.sin(a) * 0.35, rl: -Math.sin(a) * 0.35, lk: -0.5 + Math.cos(a) * 0.4,
              rk: -0.5 - Math.cos(a) * 0.4, aimL: [0.9, 0.9, 1.6], aimR: [-0.9, 0.9, 1.6], lean: 0.12, hat: CAP, hatColour: HATS[(j * 2 + e + 3) % 5], t: t }));
          }
        }

        // ---- the tail: a fan either side of the way on to it
        for (e = -1; e <= 1; e += 2) {
          for (j = 0; j < 4; j++) {
            var tf = child(F[0], [e * 3.0, -1.5 - j * 0.12, -1.6], 0, e * (0.98 + j * 0.27) + Math.PI, 0);
            var tilt = child(tf, [0, 0, 0], -0.12 + Math.sin(TAU * (x - 0.3 - j * 0.05)) * 0.16, 0, 0);
            pen.part(tilt, 'box', [0, 0, 9], [4.2, 0.2, 17 - j], j % 2 ? CANVAS : VERM, { dec: 'davinci_canvas', dw: 1 });
            pen.part(tilt, 'box', [0, 0.14, 8.6], [0.5, 0.5, 18 - j], TIMBER_D);
          }
        }

        // ---- the neck and the head, looking down at whoever is coming
        var N = F[n - 1], rows = [[3.2, 0.2, 2.6], [5.4, 5.2, 5.6], [6.6, 10.4, 7.6], [5.8, 14.6, 9.4]], prev = null, nod = Math.sin(t * 0.7) * 0.05 + (x < 0.24 ? 0.06 : 0);
        for (k = 0; k < rows.length; k++) {
          var p = point(N, [rows[k][0] + Math.sin(t * 0.5) * k * 0.14, rows[k][1] + Math.sin(TAU * (x - k * 0.05)) * k * 0.16, rows[k][2]]);
          if (prev) { pen.rod(prev, p, 3.5 - k * 0.42, k % 2 ? CANVAS : '#f6d288', { dec: 'davinci_canvas', dw: 1 }, 'box'); }
          pen.part(frame(p, Math.PI / 2, 1), 'sph', [0, 0, 0], [3.7 - k * 0.4, 3.7 - k * 0.4, 3.7 - k * 0.4], BRASS, { m: 'metal' });
          prev = p;
        }
        var h = child(frame(prev, Math.PI / 2, 1), [0, 1.8, 1.2], 0.42 + nod, 0.34 + Math.sin(t * 0.43) * 0.22, 0);
        pen.part(h, 'rbox', [0, 0.4, 0], [5.0, 4.6, 6.6], '#fbd692', { dec: 'davinci_canvas', dw: 1 });
        for (j = 0; j < 3; j++) pen.part(h, 'box', [0, 0.5, -2.4 + j * 2.4], [5.4, 5.0, 0.5], TIMBER_D);
        var gape = 0.10 + Math.max(0, Math.sin(t * 0.9)) * 0.16;
        pen.part(child(h, [0, 0.6, 3.1], -0.06, 0, 0), 'cone', [0, 0, 3.4], [3.4, 7.4, 3.0], BRASS, { rx: Math.PI / 2, m: 'metal' });
        pen.part(child(h, [0, -0.9, 3.0], gape, 0, 0), 'cone', [0, 0, 2.6], [2.7, 5.8, 1.6], '#c88a28', { rx: Math.PI / 2, m: 'metal' });
        var lid = frac(t * 0.21) > 0.96 ? 0.12 : 1;
        for (e = -1; e <= 1; e += 2) {
          pen.part(h, 'cyl', [e * 2.6, 1.0, 1.3], [2.7, 0.5, 2.7], BRASS, { rz: Math.PI / 2, m: 'metal' });
          pen.part(h, 'cyl', [e * 2.86, 1.0, 1.3], [2.0, 0.2, 2.0 * lid], '#fffbe8', { rz: Math.PI / 2, m: 'neon' });
          pen.part(h, 'cyl', [e * 2.98, 0.85 + Math.sin(t * 0.9) * 0.14, 1.5], [0.95, 0.14, 0.95 * lid], INK, { rz: Math.PI / 2 });
        }
        for (j = 0; j < 5; j++) pen.part(child(h, [0, 2.6, -1.4 - j * 0.5], 0.5 + j * 0.24 + Math.sin(t * 2 + j) * 0.05, 0, (j - 2) * 0.24), 'box', [0, 2.2, 0], [1.1, 4.6 - j * 0.3, 0.16], j % 2 ? VERM : AZURE);
        // the one who thought of it, on a stool strapped to the neck
        var pilot = child(N, [-5.3, 0.6, 1.6], 0, 0.5 + Math.sin(t * 0.4) * 0.4, 0);
        pen.part(pilot, 'box', [0, -0.6, -0.2], [2.6, 1.3, 2.6], VERM);
        pen.rod(point(N, [-3.4, -1.0, 1.6]), point(pilot, [0, -1.0, 0]), 0.7, TIMBER_D);
        folk(pen, pilot, pose(idle(t, 9), { sit: 'chair', seat: 0.1, hat: MAESTRO, kit: [BEARD, { k: 'scarf', c: AZURE }], aimR: x < 0.24 ? [-1.4, 3.4, 0.8] : [-1.0, 1.0, 1.7],
          aimL: [1.0, 0.9, 1.6], ll: 0.1, t: t }));

        // moored fore and aft
        pen.rod(point(F[0], [2.6, -0.6, -3.4]), [m.x0 - 1.1, s.segs[0][1] + 4.9, s.segs[0][2] - 7], 0.34, ROPE);
        pen.rod(point(F[0], [-2.6, -0.6, -3.4]), [m.x0 - 1.1, s.segs[0][1] + 4.9, s.segs[0][2] + 7], 0.34, ROPE);

        // what the beat does: a wind you can see, a moment's warning in the pennants
        var blow = this.blowing(m, t);
        for (k = 0; k < n; k += 3) for (e = -1; e <= 1; e += 2) {
          var pf = child(F[k], [e * (s.segs[k][4] / 2 + 0.2), 0.4, 0], 0, 0, 0), lie = x > 0.84 ? (x - 0.84) / 0.16 : blow;
          pen.part(pf, 'box', [0, 1.6, 0], [0.2, 3.2, 0.2], TIMBER_D);
          pen.part(child(pf, [0, 2.9, 0], (1 - lie) * 0.9, Math.sin(t * 7 + k) * 0.25, 0), 'box', [0, 0, -1.3], [0.08, 0.7, 2.6], lie > 0.2 ? VERM : GOLD);
        }
        if (blow > 0) {
          for (j = 0; j < 26; j++) {
            var u = frac(t * 1.9 + hash(j)), kk = Math.floor(hash(j * 3.1) * n), g = F[kk];
            pen.part(g, 'box', [(hash(j * 7.7) - 0.5) * 11, 0.6 + hash(j * 5.3) * 6, 9 - u * 20], [0.12, 0.12, 5 + blow * 5], '#ffffff', { a: 0.55 * blow * Math.sin(u * Math.PI) });
          }
        }
      },
      prompt: function (m, body) {
        var p = body.pos, q = m.s.segs[0];
        if (p[0] < m.x0 - 8 || p[0] > m.x0 + 22 || Math.abs(p[2] - q[2]) > 6 || Math.abs(p[1] - q[1]) > 7) return '';
        return 'Its wings blow you back as they come down -- wait behind a screen, run as they go up';
      },
      heard: function (m, e, msg, ctx) {
        if (e === 'gust') play(ctx, 'davinci_gust', SM.where(ctx, msg), msg.me ? 1 : 0.5);
      }
    });

    // ------------------------------------------------ eureka!: golden steps
    // (how long it has left: from when this browser saw it begin)
    var endsIn = function (ctx, age) { var ex = ctx && ctx.extra ? ctx.extra() : null; return ex && ex.twist_for ? ex.twist_for - age : 99; };
    SM.register('davinci_sketch', {
      clock: 'hazard',
      init: function (m) { m.bodies = m.s.steps.length; m.st.since = -99; m.st.was = false; },
      pose: function (m, k) { var q = m.s.steps[k]; return [q[0], q[1], q[2], 0]; },
      shapes: function (m, k) { var q = m.s.steps[k]; return [[0, 0, q[3], q[4], -0.7, 0]]; },
      draw: function (pen, m, t, ctx) {
        var s = m.s, on = SM.live(m);
        if (on !== m.st.was) { m.st.was = on; m.st.since = t; }
        if (!on && m.st.since > 0 && t - m.st.since > 1.2 || !on && m.st.since < 0) {
          // three steps of it in pencil, as if somebody might think of it
          for (var g = 0; g < 3; g++) {
            var q0 = s.steps[g], f0 = frame([q0[0], q0[1], q0[2]], 0, 1);
            for (var e0 = -1; e0 <= 1; e0 += 2) {
              pen.part(f0, 'box', [0, -0.1, e0 * q0[4] / 2], [q0[3], 0.08, 0.1], SEPIA, { a: 0.34 - g * 0.1 });
              pen.part(f0, 'box', [e0 * q0[3] / 2, -0.1, 0], [0.1, 0.08, q0[4]], SEPIA, { a: 0.34 - g * 0.1 });
            }
          }
          return;
        }
        var age = t - m.st.since, left = endsIn(ctx, age);
        for (var k = 0; k < s.steps.length; k++) {
          var q = s.steps[k], born = on ? clamp((age - k * 0.12) * 4, 0, 1) : 1 - clamp(age * 1.4, 0, 1);
          if (born <= 0) continue;
          var f = frame([q[0], q[1], q[2]], 0, 1), w = q[3] * born, d = q[4] * born;
          var warn = on && left < 3 ? 0.4 + 0.6 * Math.abs(Math.sin(t * 9)) : 1;
          pen.part(f, 'box', [0, -0.35, 0], [w, 0.7, d], '#fff0b0', { st: 1, a: warn < 1 ? warn : undefined });
          for (var e = -1; e <= 1; e += 2) {
            pen.part(f, 'box', [0, -0.32, e * d / 2], [w + 0.4, 0.86, 0.4], GOLD, { m: 'neon', a: warn });
            pen.part(f, 'box', [e * w / 2, -0.32, 0], [0.4, 0.86, d], GOLD, { m: 'neon', a: warn });
          }
          pen.part(f, 'sparkle', [0, 1.4 + Math.sin(t * 3 + k) * 0.4, 0], [1.4, 1.4, 0.2], GOLD, { m: 'neon', a: 0.8 * warn, ry: t * 2 + k });
          for (var j = 0; j < 3; j++) {
            var u = frac(t * 0.6 + j / 3 + k * 0.17);
            pen.part(f, 'sph', [(hash(j + k * 5) - 0.5) * w, u * 4, (hash(j * 3 + k) - 0.5) * d], [0.24, 0.24, 0.24], '#fff2a0', { m: 'neon', a: 1 - u });
          }
        }
      },
      heard: function (m, e, msg, ctx) { if (e === 'ride' && msg.me) play(ctx, 'davinci_chime', SM.where(ctx, msg), 0.6); }
    });

    // --------------------------------------------- the sacristan, the tiles
    SM.register('davinci_keeper', {
      clock: 'hazard',
      shell: function (m, pos) {
        var d = m.s.dome, y = pos[1] - d[2];
        if (!(y >= -1 && y <= d[5] - d[2])) return null;
        var h = Math.max(0, y) / d[3], out = d[4] * Math.sqrt(Math.max(0, 1 - h * h)), best = [-1e9, 0, 0];
        for (var k = 0; k < 8; k++) {
          var nx = Math.sin(k * Math.PI / 4), nz = Math.cos(k * Math.PI / 4), e = (pos[0] - d[0]) * nx + (pos[2] - d[1]) * nz;
          if (e > best[0]) best = [e, nx, nz];
        }
        return best[0] - out < 0.9 ? [best[1], best[2]] : null;
      },
      touch: function (m, body, t, dt) {
        var pos = body.pos, mem = SM.of(body, m), at = this.shell(m, pos);
        if (at) {
          var fx = { push: [at[0] * 26, at[1] * 26], vy: -20, g: 0, legs: 0.15 };
          if (!(mem.quiet > 0)) fx.e = 'slide';
          mem.quiet = 2;
          return fx;
        }
        mem.quiet = Math.max(0, (mem.quiet || 0) - dt);
        if (!body.airborne) {
          for (var i = 0; i < m.s.roofs.length; i++) {
            var r = m.s.roofs[i];
            if (r[0] <= pos[0] && pos[0] <= r[1] && r[2] <= pos[2] && pos[2] <= r[3] && Math.abs(pos[1] - r[4]) < 1) {
              mem.on = (mem.on || 0) + dt;
              if (mem.on > 0.55) { mem.on = 0; return { back: true, e: 'shoo' }; }
              return null;
            }
          }
        }
        mem.on = 0;
        return null;
      },
      heard: function (m, e, msg, ctx) {
        if (e === 'slide') play(ctx, 'davinci_tiles', SM.where(ctx, msg), msg.me ? 0.9 : 0.4);
        if (e === 'shoo') {
          play(ctx, 'davinci_flutter', SM.where(ctx, msg), 0.9);
          if (msg.me && ctx.toast) ctx.toast('The sacristan shoos you off the roof', 'bad');
        }
      }
    });
    SM.register('davinci_lines', {});            // (the bots' business)

    // =============================================== the stock ones' looks
    /* A canvas wing with somebody (or nobody yet) under it: a bat's bones, the
       harness, a tail to steer by. */
    var canvasWing = function (pen, f, t, flap, col) {
      var top = 6.5, e, i;
      pen.part(f, 'box', [0, top, 0.4], [0.7, 0.7, 9.2], TIMBER);
      for (e = -1; e <= 1; e += 2) {
        var w = child(f, [e * 0.3, top + 0.2, 1.6], 0, e * -0.10, e * (0.10 + flap));
        pen.part(w, 'box', [e * 4.6, 0, 1.6], [9.2, 0.5, 0.5], TIMBER, { ry: e * 0.10 });
        var chord = [6.6, 6.0, 5.0, 3.6];
        for (i = 0; i < 4; i++) {
          pen.part(w, 'box', [e * (1.2 + i * 2.3), -0.02, 1.4 - i * 0.24 - chord[i] / 2], [2.34, 0.14, chord[i]], i % 2 ? col : CANVAS, { dec: 'davinci_canvas', dw: 1 });
          pen.part(w, 'box', [e * (0.1 + i * 2.3), 0.05, 1.2 - i * 0.24 - chord[i] / 2], [0.24, 0.26, chord[i] + 0.9], TIMBER_D);
        }
        pen.part(w, 'cone', [e * 9.9, 0, 0.4], [0.7, 1.7, 0.3], VERM, { rz: -e * Math.PI / 2 });
        pen.rod(point(f, [e * 0.9, 4.0, 0.2]), point(w, [e * 6.2, -0.1, 1.2]), 0.1, ROPE);
        // the bar, and the straps
        pen.rod(point(f, [e * 1.5, 5.2, 1.0]), point(f, [e * 0.5, top, 1.0]), 0.16, ROPE);
        pen.part(child(f, [0, top + 0.1, -4.0], 0.1, e * 0.42, 0), 'box', [0, 0, -1.8], [1.5, 0.12, 3.6], VERM, { dec: 'davinci_canvas', dw: 1 });
      }
      pen.part(f, 'cyl', [0, 5.2, 1.0], [0.24, 3.4, 0.24], TIMBER_D, { rz: Math.PI / 2 });
    };
    SM.look('davinci_wing', {
      draw: function (pen, m, t, ctx) {
        var s = m.s, f = frame(s.p, s.yaw, 1), cols = [VERM, AZURE, GOLD, '#4e8a64'];
        canvasWing(pen, child(f, [0, 0.6 + Math.sin(t * 1.7) * 0.16, 0], 0, 0, Math.sin(t * 1.3) * 0.05), t, Math.sin(t * 2.1) * 0.03, VERM);
        for (var c = 0; c < 3; c++) {
          var v = frac(t * 0.8 - c / 3);
          pen.part(f, 'arrow', [0, 0.14, -2 + c * 2.2], [2.2, 1.6, 0.06], GOLD, { rx: Math.PI / 2, m: 'neon', a: 0.35 + 0.5 * v });
        }
        if (!ctx || !ctx.playerPos) return;
        var mine = ctx.myId ? ctx.myId() : 0, body = ctx.body ? ctx.body() : null, mem = body && body.mem[m.id];
        (m.st.flying || []).forEach(function (id) {
          if (id === mine) return;
          var at = ctx.playerPos(id);
          if (at) canvasWing(pen, frame(at, ctx.playerYaw ? ctx.playerYaw(id) : 0, 1), t, Math.sin(t * 4 + id) * 0.06, cols[id % 4]);
        });
        if (mem && mem.held !== undefined && mem.held !== null) {
          var bank = clamp(SM.wrap(body.look - mem.yaw), -1, 1) * 0.5;
          canvasWing(pen, child(frame(body.pos, mem.yaw, 1), [0, 0, 0], 0, 0, bank), t, Math.sin(t * 4) * 0.05, VERM);
        }
      },
      heard: function (m, e, msg, ctx) {
        if (e === 'glide') { play(ctx, 'davinci_canvas', SM.where(ctx, msg), msg.me ? 1 : 0.5); return true; }
      }
    });

    /* An aerial screw in frame f: the round deck, the mast, and a sail of linen
       wound up it. */
    var airScrew = function (pen, f, R, spin, high, n) {
      var i, a;
      for (i = 0; i < 4; i++) {
        a = i * Math.PI / 2 + 0.78;
        pen.rod(point(f, [Math.cos(a) * R * 0.78, 0, Math.sin(a) * R * 0.78]), point(f, [0, high * 0.62, 0]), 0.3 * R / 5, TIMBER_D);
      }
      pen.part(f, 'cyl', [0, high * 0.62, 0], [0.8 * R / 5, high * 1.24, 0.8 * R / 5], TIMBER);
      var turns = 1.55, N = n || 26, r1 = R * 1.34, r0 = R * 0.08;
      for (i = 0; i < N; i++) {
        var u = (i + 0.5) / N, ang = -u * turns * TAU, r = lerp(r1, r1 * 0.42, u), y = high * (0.66 + u * 0.62);
        var g = child(f, [0, y, 0], 0, spin + ang, 0);
        pen.part(g, 'box', [0, 0, (r0 + r) / 2], [TAU * r * turns / N * 0.86, 0.16, r - r0], i % 2 ? CANVAS : '#f8d48c', { rz: 0.16, dec: 'davinci_canvas' });
        if (i % 2) pen.part(g, 'box', [0, 0.02, r], [TAU * r * turns / N * 1.9, 0.34, 0.34], VERM, { rz: 0.16 });
      }
      pen.part(f, 'sph', [0, high * 1.32, 0], [1.2 * R / 5, 1.2 * R / 5, 1.2 * R / 5], GOLD, { m: 'metal' });
    };
    SM.look('davinci_screw', function (pen, m, t) {
      for (var k = 0; k < m.bodies; k++) {
        var f = SM.frame(m, k, t), R = 5.4;
        if (!f) continue;
        pen.part(f, 'cyl', [0, -0.45, 0], [R * 2, 0.9, R * 2], TIMBER_L, { st: 1 });
        pen.part(f, 'cyl', [0, -0.5, 0], [R * 2.1, 0.5, R * 2.1], VERM);
        pen.part(f, 'box', [0, -0.42, 0], [8.98, 0.8, 8.98], TIMBER_M, { st: 1 });
        for (var i = 0; i < 8; i++) {
          var a = i / 8 * TAU;
          pen.part(f, 'box', [Math.cos(a) * R * 0.96, 0.05, Math.sin(a) * R * 0.96], [1.4, 0.12, 0.5], BRASS, { ry: -a + Math.PI / 2, m: 'metal' });
        }
        airScrew(pen, f, R, -t * 5.2 - k, 9.6, off(pen, f) > 120 ? 16 : 26);
        // the engine: two apprentices in slings underneath, at the treadles
        pen.part(f, 'cone', [0, -2.2, 0], [5.6, 2.8, 5.6], TIMBER_D, { rx: Math.PI });
        if (off(pen, f) < 130) for (var e = -1; e <= 1; e += 2) {
          var b = child(f, [e * 2.6, -7.4, 0], 0, e * Math.PI / 2, 0), q = t * 6 + e;
          pen.rod(point(b, [0, 3.4, 0]), point(f, [e * 2.6, -0.9, 0]), 0.2, ROPE);
          folk(pen, child(b, [0, 0.2, 0], 0.2, 0, 0), pose(idle(t, k * 3 + e), { ll: Math.sin(q) * 0.6, rl: -Math.sin(q) * 0.6, lk: 0.6, rk: 0.6, aimL: [0.8, 3.2, 0.9], aimR: [-0.8, 3.2, 0.9], hat: CAP, hatColour: HATS[(k + e + 2) % 5], t: t }));
        }
      }
    });

    /* The armoured tortoise, wading: a shell of planks, guns all round it that
       only cough, and a head somebody has carved for the look of the thing. */
    SM.look('davinci_tortoise', function (pen, m, t) {
      if (off(pen, SM.frame(m, 0, t)) > 110) return;            // (it is at the bottom of the mill)
      var f = SM.frame(m, 0, t), going = SM.pose(m, 0, t + 0.1), dir = going[0] - f.p[0] >= -0.001 ? 1 : -1, i, a;
      pen.part(f, 'box', [0, -0.5, 0], [m.s.size[0], 1.0, m.s.size[2]], '#e0b070', { st: 1 });
      pen.part(f, 'cyl', [0, -0.4, 0], [9.6, 0.7, 9.6], TIMBER_L, { st: 1 });
      pen.part(f, 'cyl', [0, -1.0, 0], [11.4, 0.7, 11.4], VERM);
      for (i = 0; i < 12; i++) {
        a = i / 12 * TAU;
        var g = child(f, [0, -0.9, 0], 0, a, 0);
        pen.part(child(g, [0, 0, 4.9], 0.72, 0, 0), 'box', [0, 0, 1.6], [2.9, 0.4, 3.6], i % 2 ? TIMBER : TIMBER_M, { dec: 'davinci_plates', dw: 1 });
        if (i % 2 === 0) {
          pen.part(g, 'cyl', [0, -1.0, 6.4], [0.8, 1.8, 0.8], IRON, { rx: Math.PI / 2, m: 'metal' });
          var puff = frac(t * 0.16 + hash(i)) * 6;
          if (puff < 1) pen.part(g, 'sph', [0, -0.9 + puff, 7.6 + puff * 2.4], [0.7 + puff * 1.8, 0.7 + puff * 1.8, 0.7 + puff * 1.8], '#f4f0e4', { a: 0.6 * (1 - puff) });
        }
      }
      var h = child(f, [dir * 6.6, -0.7 + Math.sin(t * 1.3) * 0.2, 0], 0, dir * Math.PI / 2, 0), look = child(h, [0, 0.4, 1.0], -0.1, Math.sin(t * 0.6) * 0.4, 0);
      pen.part(h, 'box', [0, 0, 0], [1.4, 1.2, 2.6], '#7aa04a');
      pen.part(look, 'box', [0, 0.4, 0.9], [2.0, 1.7, 2.2], '#8ab45a');
      pen.part(look, 'box', [0, -0.1, 2.1], [1.5, 0.3, 0.3], '#5a7a34');
      for (i = -1; i <= 1; i += 2) { pen.part(look, 'box', [i * 1.02, 0.8, 1.3], [0.14, 0.6, 0.6], '#fffbe8'); pen.part(look, 'box', [i * 1.1, 0.8, 1.4], [0.08, 0.34, 0.3], INK); }
      // the wash it pushes
      for (i = 0; i < 6; i++) {
        var u = frac(t * 0.7 + i / 6);
        pen.part(frame([f.p[0] - dir * (5 + u * 6), 10.62, f.p[2] + (i % 2 ? 1 : -1) * (3 + u * 3)], 0, 1), 'box', [0, 0, 0], [2.4, 0.08, 0.3], FOAM, { a: 0.6 * (1 - u) });
      }
    });

    /* The bucket wheel: rims, spokes and paddles turning with the buckets,
       which hang level all the way round. */
    SM.look('davinci_wheel', function (pen, m, t) {
      var s = m.s, k, i, e;
      if (!m.st.hub) {
        var c = [0, 0, 0], pts = s.pts.slice(0, -1);
        pts.forEach(function (p) { c[0] += p[0] / pts.length; c[1] += p[1] / pts.length; c[2] += p[2] / pts.length; });
        m.st.hub = c;
      }
      if (off(pen, { p: m.st.hub }) > 110) return;
      var hub = m.st.hub, at = SM.pose(m, 0, t), R = Math.hypot(at[0] - hub[0], at[1] - hub[1]), turn = Math.atan2(at[1] - hub[1], at[0] - hub[0]);
      var f = child(frame(hub, 0, 1), [0, 0, 0], 0, 0, turn);
      pen.part(f, 'cyl', [0, 0, 0], [3.4, 9.6, 3.4], TIMBER_D, { rx: Math.PI / 2 });
      pen.part(f, 'cyl', [0, 0, 4.9], [2.2, 0.5, 2.2], BRASS, { rx: Math.PI / 2, m: 'metal' });
      for (e = -1; e <= 1; e += 2) {
        for (i = 0; i < 18; i++) {
          var a = (i + 0.5) / 18 * TAU;
          pen.part(f, 'box', [Math.cos(a) * R, Math.sin(a) * R, e * 3.9], [1.1, TAU * R / 18 + 0.2, 0.7], i % 3 ? TIMBER : VERM, { rz: a });
          if (e > 0 && i % 3 === 1) pen.part(f, 'box', [Math.cos(a) * (R + 1.0), Math.sin(a) * (R + 1.0), 0], [2.6, 0.3, 7.6], TIMBER_L, { rz: a });
        }
        for (i = 0; i < m.bodies; i++) {
          var b = i / m.bodies * TAU;
          pen.part(f, 'box', [Math.cos(b) * R / 2, Math.sin(b) * R / 2, e * 3.9], [R, 0.8, 0.6], TIMBER_D, { rz: b });
        }
      }
      for (k = 0; k < m.bodies; k++) {
        var g = SM.frame(m, k, t);
        pen.part(g, 'box', [0, -0.45, 0], [6, 0.9, 7], '#e0b070', { st: 1 });
        for (e = -1; e <= 1; e += 2) { pen.part(g, 'box', [e * 2.9, -0.5, 0], [0.4, 1.1, 7.1], VERM); pen.part(g, 'box', [0, -1.4, e * 2.6], [4.6, 1.0, 0.5], TIMBER_D); }
        for (i = 0; i < 3; i++) {
          var v = frac(t * 0.9 + i / 3 + k * 0.2);
          if (g.p[1] > 13) pen.part(g, 'box', [(hash(i + k * 3) - 0.5) * 5, -1.4 - v * v * 10, (hash(i * 5 + k) - 0.5) * 6], [0.2, 0.9, 0.2], FOAM, { a: 0.7 * (1 - v) });
        }
      }
    });

    /* The golden wind: ink and leaves of gold going up it. */
    SM.look('davinci_wind', function (pen, m, t) {
      if (!SM.live(m)) return;
      var s = m.s, L = s.cum[s.cum.length - 1], k;
      for (k = 0; k < 60; k++) {
        var u = frac(t * s.v / L + hash(k)), p = SM.along(s.pts, s.cum, u * L), a = t * 3 + k * 2.4, r = s.r * (0.4 + 0.6 * hash(k * 3));
        pen.part(frame([p[0] + Math.cos(a) * r, p[1] + Math.sin(a) * r, p[2] + Math.sin(a * 0.7) * r * 0.6], a, 1), k % 3 ? 'box' : 'sparkle', [0, 0, 0],
                 k % 3 ? [0.16, 0.16, 3.4] : [1.4, 1.4, 0.2], k % 2 ? GOLD : '#fff2a0', { m: 'neon', a: 0.85 * Math.sin(u * Math.PI) });
      }
      for (k = 0; k < 9; k++) {
        var q = SM.along(s.pts, s.cum, frac(k / 9 + t * 0.05) * L), z = SM.along(s.pts, s.cum, Math.min(L, frac(k / 9 + t * 0.05) * L + 2));
        var yaw = Math.atan2(z[0] - q[0], z[2] - q[2]), pitch = Math.atan2(Math.hypot(z[0] - q[0], z[2] - q[2]), z[1] - q[1]);
        pen.part(child(frame(q, yaw, 1), [0, 0, 0], pitch, 0, 0), 'torus', [0, 0, 0], [s.r * 2, 0.7, s.r * 2], GOLD, { m: 'neon', a: 0.5 });
      }
    });
  }

  // ================================================================== rigs
  if (Rigs) {
    var near = function (ctx, at, radius, dy) {
      var best = null, bd = radius, list = ctx && ctx.players ? ctx.players() : [];
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos;
        if (!q) continue;
        var d = Math.hypot(q[0] - at[0], q[2] - at[2]);
        if (d < bd && Math.abs(q[1] - at[1]) < (dy || 14)) { bd = d; best = q; }
      }
      return best;
    };
    var eureka = function (ctx) { var tw = ctx && ctx.twist ? ctx.twist() : null; return !!(tw && tw.on); };
    /* A rig that is only drawn -- and, for the small ones, only from as far off
       as anybody could make it out. */
    var still = function (name, radius, draw, far) {
      Rigs.register(name, function (spec) {
        return { radius: radius, draw: function (pen, t, ctx) { if (off(pen, spec) > (far || 200)) return; draw(pen, t, spec, ctx); } };
      });
    };
    var puff = function (pen, p, r, a, col) { pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [r, r * 0.86, r], col || '#f4efe2', { a: a, m: 'glass' }); };

    // ------------------------------------------------------------- the cat
    /* Boxes, and opinions.  mode 'loaf' (on whatever is being worked on),
       'sit' or 'stalk'. */
    var cat = function (pen, f, t, seed, mode, look) {
      var coat = ['#e8963a', '#4a4640', '#f0e6d4', '#8a6a4a'][seed % 4], pale = '#fff4e0', dark = seed % 4 === 1 ? '#2a2622' : '#b86a22', e;
      var breathe = 1 + Math.sin(t * 1.8 + seed) * 0.03, loaf = mode === 'loaf', sit = mode === 'sit';
      var body = child(f, [0, loaf ? 0.45 : (sit ? 0.95 : 1.1), 0], sit ? -0.55 : 0, 0, 0);
      pen.part(body, 'box', [0, 0, 0], [1.0, 0.9 * breathe, 2.1], coat);
      for (e = 0; e < 3; e++) pen.part(body, 'box', [0, 0.02, -0.7 + e * 0.6], [1.03, 0.93 * breathe, 0.2], dark);
      if (!loaf) for (e = 0; e < 4; e++) {
        var step = mode === 'stalk' ? Math.sin(t * 5 + (e % 3 ? 0 : Math.PI)) * 0.5 : 0;
        pen.part(child(f, [e % 2 ? 0.32 : -0.32, 0.8, e < 2 ? 0.75 : (sit ? -0.3 : -0.75)], step, 0, 0), 'box', [0, -0.4, 0], [0.3, 0.8, 0.34], e < 2 ? pale : coat);
      }
      var head = child(f, [0, loaf ? 0.95 : (sit ? 2.05 : 1.6), loaf ? 1.15 : (sit ? 0.75 : 1.2)], loaf ? 0.12 : 0, look === undefined ? Math.sin(t * 0.5 + seed) * 0.6 : look, 0);
      pen.part(head, 'box', [0, 0, 0], [0.95, 0.8, 0.8], coat);
      pen.part(head, 'box', [0, -0.16, 0.42], [0.5, 0.34, 0.16], pale);
      pen.part(head, 'box', [0, -0.04, 0.51], [0.14, 0.1, 0.06], '#e87a8a');
      var shut = loaf && Math.sin(t * 0.23 + seed) > 0 || frac(t * 0.17 + seed * 0.3) > 0.97;
      for (e = -1; e <= 1; e += 2) {
        pen.part(child(head, [e * 0.3, 0.5, 0], 0, 0, e * -0.12 + (frac(t * 0.31 + e) > 0.95 ? 0.3 : 0)), 'wedge', [0, 0, 0], [0.26, 0.36, 0.2], coat, { ry: e * Math.PI / 2 });
        pen.part(head, 'box', [e * 0.24, 0.1, 0.41], [0.2, shut ? 0.04 : 0.2, 0.04], shut ? INK : '#8ae05a');
        if (!shut) pen.part(head, 'box', [e * 0.24, 0.1, 0.44], [0.07, 0.18, 0.02], INK);
      }
      var tail = child(f, [loaf ? 0.4 : 0, loaf ? 0.25 : (sit ? 0.3 : 1.35), -1.0], loaf ? 0 : -0.9, loaf ? 2.2 : 0, 0);
      for (e = 0; e < 5; e++) {
        pen.part(tail, 'box', [0, 0, -0.24], [0.24, 0.24, 0.5], e % 2 ? dark : coat);
        tail = child(tail, [0, 0, -0.46], loaf ? 0 : 0.18 + Math.sin(t * 1.7 - e * 0.6 + seed) * 0.16, Math.sin(t * 1.4 - e * 0.7 + seed) * 0.3 + (loaf ? 0.25 : 0), 0);
      }
    };
    Rigs.register('davinci_cat', function (spec) {
      var yaw = 0, who = null;
      return {
        radius: 30,
        blocks: true,
        update: function (dt, t, ctx) {
          who = near(ctx, spec.p, 16);
          var want = who ? clamp(SM ? SM.wrap(Math.atan2(who[0] - spec.p[0], who[2] - spec.p[2]) - (spec.yaw || 0)) : 0, -1.2, 1.2) : Math.sin(t * 0.4 + spec.seed) * 0.7;
          yaw = Rigs.approach(yaw, want, 4, dt);
        },
        draw: function (pen, t) { if (off(pen, spec) < 90) cat(pen, frame(spec.p, spec.yaw || 0, 1.15), t, spec.seed || 0, spec.mode || 'sit', yaw); }
      };
    });

    // ---------------------------------------------------------- pennants, bells
    Rigs.register('davinci_pennant', function (spec) {
      var H = spec.h || 10, col = spec.c || VERM, seed = spec.seed || 0, L = spec.l || H * 0.8, pole = spec.pole === undefined ? 1 : spec.pole;
      return {
        radius: H + L,
        draw: function (pen, t) {
          var far = off(pen, spec);
          if (far > (H > 9 ? 420 : 170)) return;
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [0, H / 2, 0], [pole ? 0.4 : 0.2, H, pole ? 0.4 : 0.2], TIMBER_D);
          pen.part(f, 'box', [0, H + 0.3, 0], [0.8, 0.8, 0.8], GOLD, { m: 'metal' });
          var at = child(f, [0, H - L * 0.16, 0], 0, 0.5 + Math.sin(t * 0.4 + seed) * 0.3, 0), n = far > 150 ? 3 : 6, seg = L / n;
          for (var k = 0; k < n; k++) {
            at = child(at, [0, 0, k ? seg : 0], 0, Math.sin(t * 5 + seed - k * 5.4 / n) * 0.3, 0);
            pen.part(at, 'box', [0, 0, seg / 2], [0.12, L * 0.3 * (1 - k / (n + 0.6)), seg + 0.05], k % 2 ? CANVAS : col);
          }
        }
      };
    });
    /* Bells swinging on their headstock, one after another; harder when
       somebody comes home, and when a wing goes through the belfry. */
    Rigs.register('davinci_bells', function (spec, ctx) {
      var n = spec.n || 3, W = spec.w || 10, big = spec.big || 1.6, rung = -99;
      function ring(c, vol) {
        var t = Rigs.clock();
        if (t - rung < 2.5) return;
        rung = t;
        if (c && c.sound) c.sound('davinci_bells', spec.p, vol);
      }
      return {
        radius: 40,
        event: function (kind, msg, c) { if (kind === 'cp' && msg && msg.finish) ring(c || ctx, 1.4); },
        update: function (dt, t, c) { if (near(c, spec.p, 8, 14)) ring(c, 1); },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), age = t - rung;
          var amp = 0.22 + (age >= 0 && age < 9 ? 0.75 * (1 - age / 9) : 0);
          pen.part(f, 'box', [0, 0, 0], [W + 2, 0.9, 0.9], TIMBER_D);
          for (var i = 0; i < n; i++) {
            var s = big * (1 - i * 0.16), g = child(f, [(i - (n - 1) / 2) * W / n * 1.05, 0, 0], Math.sin(t * 2.4 + i * 1.1) * amp, 0, 0, s);
            pen.part(g, 'box', [0, -0.1, 0], [1.3, 0.7, 0.9], '#8a5a2a');
            pen.part(g, 'handbell', [0, -1.75, 0], [2.1, 2.6, 2.1], BRASS, { m: 'metal' });
            pen.part(g, 'cyl', [0, -2.75, 0], [2.2, 0.3, 2.2], '#c88a28', { m: 'metal' });
            pen.part(child(g, [0, -0.6, 0], -Math.sin(t * 2.4 + i * 1.1) * amp * 0.8, 0, 0), 'sph', [0, -2.4, 0], [0.5, 0.6, 0.5], '#4a3a2a');
          }
        }
      };
    });

    // -------------------------------------------------------- the workshop
    still('davinci_hoist', 40, function (pen, t, s) {
      var u = Math.sin(t * 0.32) * 0.5 + 0.5, d = 3 + ease(u) * (s.drop || 8), f = frame(s.p, 0, 1), sw = Math.sin(t * 1.1) * 0.06;
      pen.part(f, 'cyl', [0, -0.5, 0], [1.6, 0.5, 1.6], BRASS, { rx: Math.PI / 2, m: 'metal', rz: 0 });
      var g = child(f, [0, -0.6, 0], sw, 0, sw * 0.7);
      pen.part(g, 'cyl', [0, -d / 2, 0], [0.16, d, 0.16], ROPE);
      // a wing's worth of rolled canvas going up
      for (var i = -1; i <= 1; i++) pen.part(g, 'cyl', [i * 0.9, -d - 1.3 - Math.abs(i) * 0.2, 0], [1.1, 6.4, 1.1], i ? CANVAS : '#f2cd84', { rx: Math.PI / 2 });
      for (i = -1; i <= 1; i += 2) pen.part(g, 'box', [0, -d - 1.2, i * 2], [3.2, 1.7, 0.3], '#8a5a2a');
    });

    /* The models on their strings: what = bird | screw | chute. */
    still('davinci_model', 30, function (pen, t, s) {
      var f = child(frame(s.p, (s.yaw || 0) + Math.sin(t * 0.3) * 0.5, 1), [0, Math.sin(t * 0.9 + s.p[0]) * 0.25, 0], 0, 0, Math.sin(t * 0.7) * 0.06), e, i;
      pen.part(f, 'box', [0, (s.hang || 6) / 2 + 0.6, 0], [0.08, s.hang || 6, 0.08], ROPE);
      if (s.what === 'screw') {
        pen.part(f, 'cyl', [0, -1.6, 0], [3.6, 0.3, 3.6], TIMBER_L);
        pen.part(f, 'cyl', [0, -0.4, 0], [0.24, 2.6, 0.24], TIMBER_D);
        for (i = 0; i < 14; i++) pen.part(child(f, [0, -0.6 + i * 0.13, 0], 0, -t * 4 - i * 0.72, 0), 'box', [0, 0, 1.3 - i * 0.05], [0.9, 0.08, 2.4 - i * 0.1], i % 2 ? CANVAS : VERM);
      } else if (s.what === 'chute') {
        var turn = child(f, [0, 0.4, 0], 0, t * 0.5, 0);
        for (i = 0; i < 4; i++) pen.part(child(turn, [0, 0.6, 0], 0, i * Math.PI / 2, 0), 'box', [0, -0.9, 0.95], [2.9 - 0.4, 0.1, 2.6], i % 2 ? CANVAS : '#f2cd84', { rx: 0.92 });
        for (i = 0; i < 4; i++) pen.rod(point(turn, [i % 2 ? 1.7 : -1.7, -1.8, i < 2 ? 1.7 : -1.7]), point(turn, [0, -4.0, 0]), 0.06, ROPE);
        var M = global.Mannequin;
        folk(pen, child(turn, [0, -6.1, 0], 0, 0, 0, 0.42), M ? M.merge(M.cheer(t * 0.6, 2), { t: t }) : {});
      } else {
        pen.part(f, 'box', [0, 0, 0], [0.7, 0.7, 4.2], TIMBER);
        pen.part(f, 'cone', [0, 0.1, 2.7], [0.6, 1.4, 0.6], BRASS, { rx: Math.PI / 2, m: 'metal' });
        for (e = -1; e <= 1; e += 2) {
          var a = Math.sin(t * 3.4) * 0.5, w = child(f, [e * 0.3, 0.2, 0.5], 0, 0, e * a);
          pen.part(w, 'box', [e * 1.6, 0, 0], [3.0, 0.08, 2.4], CANVAS, { dec: 'davinci_canvas', dw: 1 });
          pen.part(child(w, [e * 3.1, 0, 0], 0, 0, e * (a * 0.7 - 0.1)), 'box', [e * 1.4, 0, -0.1], [2.8, 0.08, 1.9], VERM, { dec: 'davinci_canvas', dw: 1 });
        }
        pen.part(f, 'box', [0, 0, -2.6], [1.8, 0.08, 1.6], CANVAS);
      }
    });

    still('davinci_forge', 26, function (pen, t, s) {
      for (var i = 0; i < 4; i++) {
        var u = frac(t * 1.6 + i / 4), blow = 0.7 + 0.5 * Math.max(0, Math.sin(t * 2.2));
        pen.part(frame(s.p, i * 1.6 + t, 1), 'flame', [(hash(i) - 0.5) * 1.6, 0.6 + u * 1.2, 0], [0.9, 1.8 * blow * (1 - u * 0.5), 0.9], i % 2 ? '#ff8a2a' : '#ffd040', { m: 'neon', a: 0.9 * (1 - u) });
      }
      for (i = 0; i < 6; i++) { var v = frac(t * 0.8 + hash(i * 3)); pen.part(frame(s.p, 0, 1), 'box', [Math.sin(i * 9 + v * 4) * 1.4, v * 4, Math.cos(i * 5) * 0.8], [0.1, 0.1, 0.1], '#ffb040', { m: 'neon', a: 1 - v }); }
    });
    /* An apprentice at the bellows, leaning into it. */
    still('davinci_bellows', 30, function (pen, t, s) {
      var f = frame(s.p, s.yaw || 0, 1), k = Math.sin(t * 2.2), b = child(f, [0, 2.4, 3.2], 0, 0, 0), sq = 0.35 + 0.28 * k;
      pen.part(b, 'cone', [0, 0, 2.6], [0.6, 2.0, 0.6], IRON, { rx: Math.PI / 2, m: 'metal' });
      pen.part(child(b, [0, 0, 1.6], sq * 0.4, 0, 0), 'box', [0, -0.2, -1.6], [2.2, 0.24, 3.4], TIMBER);
      pen.part(child(b, [0, 0, 1.6], -sq, 0, 0), 'box', [0, 0.2, -1.6], [2.2, 0.24, 3.4], TIMBER_D);
      for (var i = 0; i < 3; i++) pen.part(b, 'box', [0, 0.16 + sq * 0.5, -0.8 + i * 0.8], [1.9, 0.5 + sq * (2.4 - i * 0.7), 0.7], '#8a4a2a');
      pen.part(b, 'box', [0, -1.5, 0], [0.5, 2.0, 0.5], TIMBER_D);
      var up = 0.6 - k * 0.7;
      folk(pen, f, pose({ lean: 0.24 + k * 0.12, aimR: [-0.4, up + 1.0, 2.0], aimL: [0.4, up + 1.0, 2.0], ll: 0.28, rl: -0.2, hat: CAP, hatColour: VERM, kit: [{ k: 'apron', c: '#8a5a2a' }], t: t }));
    });
    /* Two at one saw, one pulling while the other pushes. */
    still('davinci_sawyers', 30, function (pen, t, s) {
      var f = frame(s.p, s.yaw || 0, 1), k = Math.sin(t * 3.2), e;
      pen.part(f, 'box', [0, 0.45, 0], [2.0, 0.9, 6.4], '#e0b070');
      pen.part(child(f, [k * 0.9, 1.3, 0.8], 0, 0, 0.0), 'box', [0, 0, 0], [5.6, 0.7, 0.1], '#d8dce0', { m: 'metal' });
      for (e = -1; e <= 1; e += 2) {
        pen.part(f, 'box', [k * 0.9 + e * 2.9, 1.5, 0.8], [0.4, 1.4, 0.4], TIMBER_D);
        folk(pen, child(f, [e * 4.6, -2.5, 0.8], 0, -e * Math.PI / 2, 0), pose({ lean: 0.18 + k * e * 0.16, aimR: [-0.3, 1.0, 1.9 - k * e * 0.4], aimL: [0.3, 1.0, 1.9 - k * e * 0.4], ll: -0.3, rl: 0.3,
          hat: CAP, hatColour: e > 0 ? AZURE : GOLD, kit: [{ k: 'apron', c: CANVAS_D }], t: t }));
      }
      for (var i = 0; i < 7; i++) { var u = frac(t * 1.4 + i / 7); pen.part(f, 'box', [(hash(i) - 0.5) * 1.6, 0.9 - u * 3.2, 0.9 + u * 0.6], [0.12, 0.12, 0.12], HAY, { a: 1 - u }); }
    });
    still('davinci_globe', 20, function (pen, t, s) {
      var f = frame(s.p, 0, 1), i;
      pen.part(f, 'cyl', [0, 0.25, 0], [2.4, 0.5, 2.4], TIMBER_D); pen.part(f, 'cyl', [0, 1.4, 0], [0.5, 2.2, 0.5], TIMBER);
      var g = child(f, [0, 4.0, 0], 0.3, 0, 0.2);
      for (i = 0; i < 4; i++) pen.part(child(g, [0, 0, 0], i * 0.8 + t * 0.2, t * (0.3 + i * 0.11), i * 0.5), 'torus', [0, 0, 0], [4.0 - i * 0.5, 0.5, 4.0 - i * 0.5], BRASS, { m: 'metal' });
      pen.part(child(g, [0, 0, 0], 0, t * 0.6, 0), 'sph', [0, 0, 0], [1.3, 1.3, 1.3], AZURE); pen.part(child(g, [0, 0, 0], 0, t * 0.6, 0), 'box', [0.4, 0.1, 0.3], [0.7, 0.6, 0.6], '#6ab04a');
    });
    /* Last month's wings: a heap of ribs, one of them still trying. */
    still('davinci_wreck', 30, function (pen, t, s) {
      var f = frame(s.p, s.yaw || 0, 1), i, twitch = Math.max(0, Math.sin(t * 1.3)) * Math.sin(t * 14) * 0.12;
      for (i = 0; i < 3; i++) {
        var w = child(f, [i * 1.2 - 1.2, 1.0 + i * 0.8, 0], 0.3 - i * 0.2, i * 0.8 - 0.6, 0.35 * (i - 1) + (i === 2 ? twitch : 0));
        pen.part(w, 'box', [0, 0, 0], [7.0, 0.16, 3.6], i % 2 ? '#f2cd84' : CANVAS, { dec: 'davinci_canvas', dw: 1 });
        for (var j = -1; j <= 1; j++) pen.part(w, 'box', [j * 3, 0.1, 0.2], [0.26, 0.3, 4.6 - (i + j + 1) % 2], TIMBER_D);
      }
      pen.part(child(f, [2.4, 2.6, 0.8], 0.3, 0, -0.7 + twitch), 'box', [0, 1.4, 0], [0.3, 3.4, 0.3], TIMBER); pen.part(f, 'cyl', [-2.4, 1.6, 1.2], [2.2, 0.3, 2.2], TIMBER_D, { rx: 1.2, rz: 0.4 });
    });
    /* Whoever waves the flags: over their head when it is clear to come in. */
    still('davinci_flagger', 34, function (pen, t, s) {
      var k = Math.sin(t * 3 + s.seed), M = global.Mannequin, both = s.wave ? Math.sin(t * 2.4 + s.seed) : 0;
      folk(pen, frame(s.p, s.yaw || 0, 1), M ? M.merge(M.idle(t, s.seed), s.wave ? { aimR: [-1.4 - both, 3.4, 0.9], aimL: [1.4 + both, 3.4, 0.9], hold: 'flag', holdL: 'flag', holdColour: VERM, holdColourL: GOLD }
        : { aimR: [-1.3, 3.2 + k * 0.4, 1.0], hold: 'flag', holdColour: s.seed % 2 ? VERM : AZURE, la: -0.2 }, { hat: CAP, hatColour: HATS[s.seed % 5], t: t }) : {});
    });
    /* Turning a crank. */
    still('davinci_winder', 30, function (pen, t, s) {
      var f = frame(s.p, s.yaw || 0, 1), a = t * 2.6 + (s.seed || 0), y = 2.6 + Math.sin(a) * 0.8, z = 2.3 + Math.cos(a) * 0.8;
      pen.part(f, 'box', [0, 1.3, 2.7], [2.6, 2.6, 0.8], TIMBER_D); pen.part(child(f, [0, 2.6, 2.3], a, 0, 0), 'box', [0, 0, 0], [0.3, 2.0, 0.3], IRON, { m: 'metal' });
      pen.part(f, 'cyl', [0, 2.6, 3.0], [2.4, 1.0, 2.4], ROPE, { rx: 0, rz: Math.PI / 2 }); pen.part(child(f, [0, 2.6, 3.4], -a, 0, 0), 'cog', [0, 0, 0], [2.6, 2.6, 2.6], BRASS, { ry: Math.PI / 2, m: 'metal' });
      folk(pen, f, pose({ lean: 0.2 + Math.sin(a) * 0.12, aimR: [-0.4, y - 1.9, z], aimL: [0.4, y - 1.9, z], hat: CAP, hatColour: HATS[(s.seed || 0) % 5], ll: 0.2, rl: -0.15, t: t }));
    });
    /* Wings waiting their turn, folded like bats. */
    still('davinci_spare', 34, function (pen, t, s) {
      for (var i = 0; i < (s.n || 3); i++) {
        var f = child(frame(s.p, s.yaw || 0, 1), [(i - 1) * 4.6, 0.9, 0], -0.1, 0, Math.sin(t * 0.9 + i) * 0.03), c = [VERM, AZURE, GOLD][i % 3];
        pen.part(f, 'box', [0, 3.8, 0], [0.4, 7.4, 0.4], TIMBER);
        for (var e = -1; e <= 1; e += 2) for (var k = 0; k < 3; k++) {
          pen.part(child(f, [0, 7.2, 0.1 + k * 0.16], 0, 0, e * (0.10 + k * 0.10)), 'box', [e * 0.5, -3.2, 0], [1.2, 6.4 - k, 0.12], k % 2 ? c : CANVAS, { dec: 'davinci_canvas', dw: 1 });
        }
        pen.part(f, 'cone', [0, 8.0, 0], [0.8, 1.2, 0.8], c);
      }
    });
    still('davinci_sock', 30, function (pen, t, s) {
      var H = s.h || 10, f = frame(s.p, 0, 1), g = child(f, [0, H, 0], 0, 1.2 + Math.sin(t * 0.3) * 0.6, 0);
      pen.part(f, 'box', [0, H / 2, 0], [0.4, H, 0.4], TIMBER_D);
      for (var i = 0; i < 6; i++) { g = child(g, [0, 0, i ? 1.1 : 0], 0.08 + Math.sin(t * 3 - i * 0.8) * 0.1, Math.sin(t * 2.2 - i * 0.6) * 0.12, 0); pen.part(g, 'cyl', [0, 0, 0.55], [1.7 - i * 0.2, 1.14, 1.7 - i * 0.2], i % 2 ? CANVAS : VERM, { rx: Math.PI / 2 }); }
    });

    // ------------------------------------------------ the hill, the haymakers
    Rigs.register('davinci_sheep', function (spec, ctx) {
      if (!global.Fauna || !global.Fauna.Herd) return { radius: 1, draw: function () {} };
      return global.Fauna.Herd(spec, ctx, { kind: 'sheep', n: spec.n || 8, area: spec.area, seed: spec.seed || 1, margin: 3 });
    });
    Rigs.register('davinci_ducks', function (spec) {
      var A = [], S = [], n = spec.n || 4, R = spec.r || 6, Fa = global.Fauna;
      for (var i = 0; i < n && Fa; i++) { A.push(Fa.bird(i % 5 === 4 ? 'swan' : 'duck', (spec.seed || 0) + i * 3)); S.push({ pos: spec.p.slice(), yaw: 0 }); }
      return {
        radius: R + 20, blocks: true,
        draw: function (pen, t) {
          if (!Fa || off(pen, spec) > 130) return;
          for (var i = 0; i < n; i++) {
            var a = t * 0.13 * (i % 2 ? 1 : -1) + i * TAU / n, r = R * (0.45 + 0.5 * hash(i + (spec.seed || 0)));
            Fa.place(A[i], S[i], [spec.p[0] + Math.cos(a) * r, spec.p[1], spec.p[2] + Math.sin(a) * r * 0.6], t, 'swim', { peck: Math.sin(t * 0.7 + i * 2) > 0.8 ? 1 : 0, look: Math.sin(t + i) * 0.5 });
            Fa.draw(pen, A[i], S[i], t, Fa.lod(pen, spec.p));
          }
        }
      };
    });
    /* The great clay horse on its plinth: twice as big as a house, drying.  It
       keeps still when you look.  Mostly. */
    Rigs.register('davinci_horse', function (spec) {
      return {
        radius: 60, blocks: true,
        draw: function (pen, t, ctx) {
          var C = '#c88a5c', D = '#a86a42', L = '#e0a878', f = frame(spec.p, spec.yaw || 0, 3.0), g, i, e;
          var wild = eureka(ctx), stamp = wild ? Math.max(0, Math.sin(t * 5)) * 0.5 : (frac(t * 0.07) > 0.93 ? Math.sin(frac(t * 0.07) * 90) * 0.12 : 0);
          pen.part(f, 'box', [0, 5.2, 0], [2.6, 2.7, 5.6], C); pen.part(f, 'box', [0, 5.5, 1.9], [2.8, 3.0, 2.2], L); pen.part(f, 'box', [0, 5.4, -2.0], [2.8, 2.9, 2.0], L);
          pen.part(f, 'box', [0, 4.0, 0], [2.0, 0.6, 5.0], D);
          for (i = 0; i < 4; i++) {
            e = i % 2 ? 1 : -1;
            var front = i < 2, lift = i === 0 ? 0.95 + stamp : (i === 3 ? -0.12 : 0.03 * e);
            g = child(f, [e * 0.85, 4.4, front ? 2.2 : -2.2], -lift, 0, 0);
            pen.part(g, 'box', [0, -1.1, 0], [0.95, 2.5, 1.1], C);
            g = child(g, [0, -2.2, 0], i === 0 ? 1.5 + stamp : 0.06, 0, 0);
            pen.part(g, 'box', [0, -1.0, 0], [0.62, 2.2, 0.7], L); pen.part(g, 'box', [0, -2.05, 0.08], [0.86, 0.5, 1.0], D);
          }
          g = child(f, [0, 6.6, 2.6], 0.72, Math.sin(t * 0.17) * 0.04 + (wild ? Math.sin(t * 3) * 0.2 : 0), 0);
          pen.part(g, 'box', [0, 1.3, 0], [1.5, 3.6, 1.7], C); pen.part(g, 'box', [0, 1.6, -0.95], [0.5, 3.8, 0.5], D);
          for (i = 0; i < 5; i++) pen.part(g, 'box', [0, 0.2 + i * 0.75, -1.2], [0.6, 0.6, 0.5], i % 2 ? L : D);
          var h = child(g, [0, 3.1, 0.3], 0.85, 0, 0);
          pen.part(h, 'box', [0, 0.1, 0.8], [1.15, 1.25, 2.9], C); pen.part(h, 'box', [0, -0.1, 2.2], [0.98, 0.98, 0.8], D);
          for (e = -1; e <= 1; e += 2) { pen.part(h, 'box', [e * 0.36, 0.95, -0.3], [0.26, 0.7, 0.3], L); pen.part(h, 'box', [e * 0.6, 0.35, 0.5], [0.1, 0.3, 0.36], INK); pen.part(h, 'box', [e * 0.3, 0.0, 2.62], [0.2, 0.2, 0.06], INK); }
          g = child(f, [0, 6.4, -2.9], -0.5, Math.sin(t * (wild ? 6 : 0.6)) * (wild ? 0.5 : 0.10), 0);
          for (i = 0; i < 4; i++) { pen.part(g, 'box', [0, -0.5, -0.3], [0.8 - i * 0.1, 1.3, 0.7], i % 2 ? D : C); g = child(g, [0, -1.0, -0.2], 0.2, Math.sin(t * 0.8 - i * 0.5) * 0.12, 0); }
          // a joint nobody has filled in yet
          pen.part(f, 'box', [1.32, 5.3, 0.4], [0.06, 1.8, 0.14], D); pen.part(f, 'box', [1.33, 6.2, 0.9], [0.06, 0.14, 1.2], D);
        }
      };
    });
    still('davinci_painters', 40, function (pen, t, s) {
      for (var i = 0; i < 2; i++) {
        var k = Math.sin(t * (2.2 + i) + i), f = frame([s.p[0] + i * 7, s.p[1], s.p[2]], s.yaw || 0, 1);
        folk(pen, f, pose(idle(t, i + s.seed), i ? { aimR: [-0.6 + k * 0.5, 3.0 + k * 0.4, 1.5], hold: function (p2, h) { p2.part(h, 'box', [0, 0.5, 0.2], [0.2, 1.4, 0.2], TIMBER); p2.part(h, 'box', [0, 1.2, 0.2], [0.5, 0.4, 0.5], SEPIA); } }
          : { aimL: [0.5, 2.2, 1.7], aimR: [-0.2, 2.4 + Math.max(0, k) * 0.6, 1.4 + k * 0.3], hold: function (p2, h) { p2.part(h, 'box', [0, 0.5, 0], [0.2, 1.2, 0.2], TIMBER); p2.part(h, 'box', [0, 1.1, 0], [0.5, 0.5, 0.9], IRON, { m: 'metal' }); } },
          { hat: CAP, hatColour: HATS[i + 2], kit: [{ k: 'apron', c: CANVAS_D }], t: t }));
      }
    });
    still('davinci_fire', 60, function (pen, t, s) {
      for (var i = 0; i < 7; i++) {
        var u = frac(t * 1.2 + i / 7), a = i * 2.4;
        pen.part(frame(s.p, a + t * 0.6, 1), 'flame', [Math.cos(a) * 1.1 * (1 - u), 0.8 + u * 3.6, Math.sin(a) * 1.1 * (1 - u)], [2.2 * (1.1 - u), 3.6 * (1.1 - u * 0.6), 2.2 * (1.1 - u)], i % 3 ? (i % 3 === 1 ? '#ff8a2a' : '#ffb63a') : '#ffe060', { m: 'neon', a: 0.95 * (1 - u) });
      }
      for (i = 0; i < 9; i++) { var v = frac(t * 0.33 + hash(i)); puff(pen, [s.p[0] + Math.sin(i * 7 + v * 3) * (1 + v * 3), s.p[1] + 4 + v * 26, s.p[2] + Math.cos(i * 5 + v * 2) * (1 + v * 3)], 2 + v * 5, 0.30 * (1 - v)); }
    });
    /* An ox cart, the ox chewing, hay coming off the back of it. */
    Rigs.register('davinci_cart', function (spec) {
      var Fa = global.Fauna, A = Fa && Fa.quad('bull', 4, { scale: 0.95, coat: '#f0e8d8' }), S = null;
      return {
        radius: 40, blocks: true,
        draw: function (pen, t) {
          if (off(pen, spec) > 190) return;
          var f = frame(spec.p, spec.yaw || 0, 1), e, i, ox = point(f, [0, 0, 8.4]);
          if (Fa) {
            if (!S) S = Fa.state(ox, spec.yaw || 0, 4);
            Fa.drive(A, S, ox, 1 / 60, t, { graze: Math.sin(t * 0.2) > 0.2 ? 1 : 0, face: spec.yaw || 0 });
            Fa.draw(pen, A, S, t, Fa.lod(pen, ox));
          }
          pen.part(f, 'box', [0, 2.6, 0], [4.4, 0.5, 7.0], TIMBER);
          for (e = -1; e <= 1; e += 2) {
            pen.part(f, 'box', [e * 2.3, 3.8, 0], [0.3, 2.0, 7.0], TIMBER_M); pen.part(f, 'box', [e * 1.0, 2.5, 6.4], [0.3, 0.3, 7.0], TIMBER_D);
            pen.blocks = false;
            pen.part(f, 'cyl', [e * 2.8, 2.0, -0.6], [4.0, 0.5, 4.0], TIMBER_D, { rz: Math.PI / 2 }); pen.part(f, 'cyl', [e * 3.0, 2.0, -0.6], [3.2, 0.3, 3.2], '#e0b070', { rz: Math.PI / 2 }); pen.part(f, 'cyl', [e * 3.1, 2.0, -0.6], [1.0, 0.5, 1.0], IRON, { rz: Math.PI / 2 });
            pen.blocks = true;
          }
          pen.part(f, 'box', [0, 4.6, -0.2], [4.0, 3.2, 6.4], HAY, { dec: 'davinci_hay', dw: 1 }); pen.part(f, 'box', [0, 6.5, -0.4], [3.2, 1.4, 5.0], '#e0bc48', { dec: 'davinci_hay', dw: 1 });
          for (i = 0; i < 4; i++) { var u = frac(t * 0.4 + i / 4); pen.part(f, 'box', [(hash(i) - 0.5) * 3, 5 - u * 5, -4 - u * 1.5], [0.1, 0.5, 0.1], HAY, { a: 1 - u }); }
        }
      };
    });
    still('davinci_scarecrow', 30, function (pen, t, s) {
      var f = child(frame(s.p, s.yaw || 0, 1), [0, 0, 0], 0, Math.sin(t * 0.5) * 0.16, Math.sin(t * 1.2) * 0.05), e;
      pen.part(f, 'box', [0, 3.4, 0], [0.4, 6.8, 0.4], TIMBER_D); pen.part(f, 'box', [0, 5.0, 0], [7.4, 0.3, 0.3], TIMBER_D);
      pen.part(f, 'box', [0, 4.6, 0], [2.0, 2.4, 1.0], '#8a5a2a', { dec: 'davinci_hay' }); pen.part(f, 'sph', [0, 6.6, 0], [1.6, 1.6, 1.5], CANVAS); pen.part(f, 'cone', [0, 7.9, 0], [2.6, 1.6, 2.6], HAY);
      for (e = -1; e <= 1; e += 2) pen.part(child(f, [e * 1.0, 5.2, -0.2], 0, e * 0.2, e * (0.15 + Math.sin(t * 2) * 0.12)), 'box', [e * 2.4, -0.4, 0], [4.6, 2.2, 0.1], CANVAS, { dec: 'davinci_canvas', dw: 1 });
    });
    /* Haymakers: one fork, one swing, over and over. */
    still('davinci_haymaker', 40, function (pen, t, s) {
      var k = Math.sin(t * 1.7 + s.seed), f = frame(s.p, (s.yaw || 0) + k * 0.16, 1), up = Math.max(0, k);
      folk(pen, f, pose({ twist: k * 0.4, lean: 0.25 - up * 0.2, aimR: [-0.6, 1.0 + up * 1.4, 1.8], aimL: [0.7, 0.5 + up * 1.8, 1.6], ll: 0.2, rl: -0.2, hat: 'sunhat', hatColour: HAY, kit: [{ k: 'neckerchief', c: HATS[s.seed % 5] }], t: t,
        hold: function (p2, h) {
          var g = child(h, [0, 0, 0], 1.05 - up * 0.9, 0, 0);
          p2.part(g, 'box', [0, 1.2, 0], [0.18, 6.0, 0.18], TIMBER); p2.part(g, 'box', [0, 4.3, 0], [1.0, 0.16, 0.16], TIMBER_D);
          for (var e = -1; e <= 1; e++) p2.part(g, 'box', [e * 0.45, 5.0, 0], [0.12, 1.4, 0.12], TIMBER_D);
          if (up > 0.1) p2.part(g, 'box', [0, 5.0, 0.1], [1.9, 1.3, 1.5], HAY, { dec: 'davinci_hay', dw: 1 });
        } }));
    });

    // ------------------------------------------------------------- the mill
    /* A cog standing up in frame f, facing its +z. */
    var cog = function (pen, f, r, n, turn, col, rim) {
      var g = child(f, [0, 0, 0], 0, 0, turn), i, a;
      pen.part(g, 'cyl', [0, 0, 0], [r * 2, 0.7, r * 2], col, { rx: Math.PI / 2 });
      pen.part(g, 'cyl', [0, 0, 0.06], [r * 1.5, 0.74, r * 1.5], TIMBER_D, { rx: Math.PI / 2 });
      for (i = 0; i < 4; i++) { a = i * Math.PI / 4; pen.part(g, 'box', [0, 0, 0.1], [r * 1.7, r * 0.2, 0.78], col, { rz: a }); }
      for (i = 0; i < n; i++) { a = i / n * TAU; pen.part(g, 'box', [Math.cos(a) * (r + 0.3), Math.sin(a) * (r + 0.3), 0], [0.9, TAU * r / n * 0.5, 0.66], rim, { rz: a }); }
      pen.part(g, 'cyl', [0, 0, 0.3], [r * 0.4, 0.8, r * 0.4], BRASS, { rx: Math.PI / 2, m: 'metal' });
    };
    /* A train of gears up a wall, each turning the next. */
    still('davinci_train', 40, function (pen, t, s, ctx) {
      var f = frame(s.p, s.yaw || 0, 1), W = s.w || 20, sp = 0.8 * (eureka(ctx) ? 1.8 : 1), row = W > 16 ? [[-0.42, 0, 3.6], [-0.15, 1.8, 2.6], [0.06, -0.8, 2.2], [0.31, 0.6, 3.2]] : [[-0.30, 0, 3.0], [0.06, 0.8, 2.0], [0.34, -0.6, 2.2]], dir = 1;
      for (var i = 0; i < row.length; i++) { cog(pen, child(f, [row[i][0] * W, row[i][1], 0.4 + (i % 2) * 0.12], 0, 0, 0), row[i][2], Math.round(row[i][2] * 4.6), dir * t * sp * 3 / row[i][2] + i * 0.13, i % 2 ? '#e0b070' : TIMBER, i % 2 ? VERM : TIMBER_L); dir = -dir; }
    }, 900);
    still('davinci_hammers', 40, function (pen, t, s, ctx) {
      var f = frame(s.p, 0, 1), n = s.n || 4, sp = eureka(ctx) ? 2 : 1;
      pen.part(f, 'cyl', [0, 7.4, 0.4], [1.2, n * 3.6, 1.2], TIMBER_D, { rz: Math.PI / 2 });
      for (var i = 0; i < n; i++) {
        var u = frac(t * 0.62 * sp + i / n), up = u < 0.7 ? ease(u / 0.7) : 1 - (u - 0.7) / 0.08, x = (i - (n - 1) / 2) * 3.4;
        if (up < 0) up = 0;
        pen.part(f, 'box', [x, 2.6 + up * 2.4, 0], [0.8, 5.0, 0.8], TIMBER); pen.part(f, 'box', [x, 0.6 + up * 2.4, 0], [1.8, 1.3, 1.8], IRON, { m: 'metal' });
        pen.part(child(f, [x, 7.4, 0.4], 0, 0, 0), 'box', [0, Math.cos(u * TAU) * 0.8, Math.sin(u * TAU) * 0.8], [0.7, 0.5, 0.5], BRASS, { m: 'metal' });
        if (u > 0.78 && u < 0.92) for (var j = 0; j < 4; j++) pen.part(f, 'box', [x + (hash(j + i) - 0.5) * 3 * (u - 0.7) * 5, 0.2 + (u - 0.78) * 9, 1], [0.14, 0.14, 0.14], '#ffd060', { m: 'neon', a: 1 - (u - 0.78) * 7 });
      }
    });
    /* A miller with a sack to shift, or a word to say about it. */
    still('davinci_miller', 30, function (pen, t, s) {
      var M = global.Mannequin, f = frame(s.p, s.yaw || 0, 1), k = Math.sin(t * 0.8 + s.seed);
      folk(pen, f, M ? M.merge(M.idle(t, s.seed), M.talk(t, s.seed, 1), { ra: -2.7, rx: 0.2, hat: CAP, hatColour: CANVAS, band: CANVAS_D, kit: [{ k: 'apron', c: '#ffffff' }], t: t }) : {});
      pen.part(child(f, [-1.0, 6.4, 0], 0, 0.2, 0.2 + k * 0.05), 'rbox', [0, 0.3, 0], [3.4, 1.8, 2.2], CANVAS_D);
    });
    /* The water in the channel: ripples going by, and what spills at the end. */
    still('davinci_race', 60, function (pen, t, s) {
      var W = s.w || 40, D = s.d || 4, i, u;
      for (i = 0; i < 12; i++) { u = frac(t * 0.24 + i / 12); pen.part(frame([s.p[0] + W * (1 - u), s.p[1] + 0.04, s.p[2] + (hash(i) - 0.5) * D * 0.7], 0, 1), 'box', [0, 0, 0], [2.6, 0.05, 0.24], FOAM, { a: 0.7 * Math.sin(u * Math.PI) }); }
      for (i = 0; i < 16; i++) { u = frac(t * 1.1 + hash(i)); pen.part(frame([s.p[0] - 0.6 - u * 3.2, s.p[1] - u * u * 9, s.p[2] + (hash(i * 3) - 0.5) * D], 0, 1), 'box', [0, 0, 0], [0.5, 2.0, 0.6], i % 2 ? FOAM : WATER, { a: 0.75 * (1 - u * 0.6) }); }
    });
    /* The mill's own wheel, overshot, its paddles brimming on one side. */
    still('davinci_millwheel', 60, function (pen, t, s, ctx) {
      var R = s.r || 14, f = child(frame(s.p, 0, 1), [0, 0, 0], 0, 0, t * 0.42 * (eureka(ctx) ? 1.8 : 1)), i, e, a;
      for (e = -1; e <= 1; e += 2) {
        for (i = 0; i < 20; i++) { a = (i + 0.5) / 20 * TAU; pen.part(f, 'box', [Math.cos(a) * R, Math.sin(a) * R, e * 2.4], [1.5, TAU * R / 20 + 0.2, 0.6], i % 5 ? TIMBER : VERM, { rz: a }); }
        for (i = 0; i < 4; i++) pen.part(f, 'box', [0, 0, e * 2.4], [R * 2, 0.9, 0.6], TIMBER_D, { rz: i * Math.PI / 4 });
      }
      for (i = 0; i < 20; i++) {
        a = i / 20 * TAU;
        pen.part(f, 'box', [Math.cos(a) * (R - 0.4), Math.sin(a) * (R - 0.4), 0], [2.8, 0.3, 4.6], TIMBER_L, { rz: a + 0.5 });
        var w = a + t * 0.42, cx = Math.cos(w);
        if (cx > 0.1 || Math.sin(w) > 0.85) pen.part(f, 'box', [Math.cos(a) * (R - 0.6), Math.sin(a) * (R - 0.6), 0], [1.7, 0.9, 4.3], WATER, { rz: a, m: 'glass', a: 0.7 });
      }
      for (i = 0; i < 14; i++) { var u = frac(t * 1.2 + hash(i)); pen.part(frame([s.p[0] + (hash(i * 7) - 0.4) * R * 1.3, s.p[1] - R * 0.3 - u * u * R * 0.95, s.p[2] + (hash(i * 3) - 0.5) * 5], 0, 1), 'box', [0, 0, 0], [0.3, 1.5, 0.3], FOAM, { a: 0.7 * (1 - u) }); }
    }, 900);
    Rigs.register('davinci_smoke', function (spec) {
      var s = spec.s || 1;
      return { radius: 60, draw: function (pen, t) {
        for (var i = 0; i < 8; i++) { var u = frac(t * 0.16 + i / 8 + (spec.seed || 0) * 0.13); puff(pen, [spec.p[0] + (u * 7 + Math.sin(u * 6 + i)) * s, spec.p[1] + u * 15 * s, spec.p[2] + Math.cos(i * 3) * u * 2 * s], (1.2 + u * 4) * s, 0.42 * (1 - u)); }
      } };
    });
    /* The baker of the round dinners: one in, one out, one in the air. */
    still('davinci_baker', 34, function (pen, t, s) {
      var u = frac(t * 0.28), f = frame(s.p, s.yaw || 0, 1), toss = u > 0.5 ? (u - 0.5) * 2 : 0, reach = u < 0.5 ? Math.sin(u * TAU) : 0;
      folk(pen, f, pose(idle(t, 3), { lean: 0.1 + reach * 0.2, aimR: toss ? [-0.7, 2.6, 1.3] : [-0.4, 1.1, 1.6 + reach * 0.5], aimL: toss ? [0.7, 2.6, 1.3] : [0.4, 0.9, 1.2 + reach * 0.5], hat: 'chef', kit: [{ k: 'apron', c: '#ffffff' }, { k: 'neckerchief', c: VERM }], t: t }));
      if (!toss) { pen.part(f, 'box', [-0.3, 3.2, 3.4 + reach * 1.6], [0.2, 0.2, 5.0], TIMBER); pen.part(f, 'cyl', [-0.3, 3.24, 6.2 + reach * 1.6], [2.0, 0.16, 2.0], TIMBER_L); }
      var y = toss ? 5.4 + Math.sin(toss * Math.PI) * 4.5 : 3.42, z = toss ? 1.6 : 6.2 + reach * 1.6, g = child(f, [toss ? 0 : -0.3, y, z], toss ? Math.sin(t * 9) * 0.2 : 0, t * (toss ? 9 : 0), 0);
      pen.part(g, 'cyl', [0, 0, 0], [2.0, 0.2, 2.0], '#e8b050'); pen.part(g, 'cyl', [0, 0.1, 0], [1.6, 0.1, 1.6], '#d83a20'); for (var i = 0; i < 4; i++) pen.part(g, 'cyl', [Math.cos(i * 1.6) * 0.45, 0.16, Math.sin(i * 1.6) * 0.45], [0.4, 0.06, 0.4], CANVAS);
    });
    /* Lunch under the vines: bread, cheese, a game that has gone on for years. */
    still('davinci_lunch', 26, function (pen, t, s) {
      var f = frame(s.p, 0, 1), i, M = global.Mannequin;
      pen.part(f, 'box', [0, 0.12, 0], [2.6, 0.2, 2.6], CANVAS); for (i = 0; i < 8; i++) pen.part(f, 'box', [-0.96 + (i % 4) * 0.64, 0.24, -0.96 + Math.floor(i / 4) * 1.28 + (i % 2) * 0.64], [0.6, 0.04, 0.6], SEPIA);
      for (i = 0; i < 6; i++) pen.part(f, i % 2 ? 'cone' : 'cyl', [-0.9 + hash(i) * 1.8, 0.55, -0.9 + hash(i * 3) * 1.8], [0.34, 0.7, 0.34], i % 2 ? VERM : INK);
      pen.part(f, 'cyl', [2.2, 0.3, 0.6], [1.2, 0.5, 1.2], '#ffd060'); pen.part(f, 'capsule', [-2.2, 0.32, -0.5], [0.6, 1.8, 0.6], '#c88a40', { rx: Math.PI / 2 });
      for (i = -1; i <= 1; i += 2) {
        var g = child(f, [0.4 * i, -2.9 + 1.5, i * 3.6], 0, i > 0 ? Math.PI : 0, 0);
        folk(pen, g, M ? M.merge(M.idle(t, i + 4), i > 0 ? M.sip(t, 2, 1) : M.talk(t, 5, 1), { sit: 'chair', seat: 0, hat: i > 0 ? CAP : 'sunhat', hatColour: i > 0 ? AZURE : HAY, holdL: i > 0 ? 'mug' : undefined, hold: i > 0 ? 'mug' : undefined, t: t }) : {});
      }
    });
    /* Washing on a line from p to q. */
    still('davinci_washing', 40, function (pen, t, s) {
      var a = s.p, b = s.q || s.p, n = s.n || 5, yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + Math.PI / 2, L = Math.hypot(b[0] - a[0], b[2] - a[2]), prev = a, i;
      var at = function (u) { return [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - Math.sin(u * Math.PI) * L * 0.06, lerp(a[2], b[2], u)]; };
      for (i = 1; i <= 6; i++) { var q = at(i / 6); pen.rod(prev, q, 0.1, ROPE); prev = q; }
      for (i = 0; i < n; i++) {
        var f = child(frame(at((i + 0.7) / (n + 0.4)), yaw, 1), [0, 0, 0], Math.sin(t * 2.1 + i * 1.3 + (s.seed || 0)) * 0.28, 0, 0), w = L / n * 0.62, c = ['#ffffff', VERM, '#fff0c8', AZURE, GOLD][(i + (s.seed || 0)) % 5];
        if (i % 3 === 1) { pen.part(f, 'box', [0, -1.3, 0], [w, 2.6, 0.1], c); for (var e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * w * 0.6, -0.6, 0], [w * 0.5, 0.9, 0.1], c, { rz: e * 0.5 }); }
        else if (i % 3 === 2) { for (e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * w * 0.24, -1.7, 0], [w * 0.4, 3.2, 0.1], c); }
        else pen.part(f, 'box', [0, -1.6, 0], [w * 1.1, 3.2, 0.08], c);
      }
    });
    Rigs.register('davinci_storks', function (spec) {
      var Fa = global.Fauna, A = [], S = [], i;
      for (i = 0; i < 2 && Fa; i++) { A.push(Fa.bird('stork', 7 + i * 4, { scale: 1.2 })); S.push({ pos: spec.p.slice(), yaw: 0 }); }
      return { radius: 40, blocks: true, draw: function (pen, t) {
        if (!Fa || off(pen, spec) > 190) return;
        for (i = 0; i < 2; i++) {
          var out = i === 1 && frac(t * 0.021) > 0.5, u = frac(t * 0.042) * TAU, p = out ? [spec.p[0] + Math.sin(u) * 40, spec.p[1] + 8 + Math.sin(u * 2) * 5, spec.p[2] + (Math.cos(u) - 1) * 26] : [spec.p[0] - 1 + i * 2.2, spec.p[1], spec.p[2]];
          Fa.place(A[i], S[i], p, t, out ? 'fly' : 'stand', out ? {} : { yaw: i * 2.4 + Math.sin(t * 0.2) * 0.4, look: Math.sin(t * 0.7 + i) * 0.7, headPitch: Math.sin(t * 9) > 0.4 && frac(t * 0.13) > 0.7 ? -0.9 : 0, oneLeg: i === 0 });
          Fa.draw(pen, A[i], S[i], t, Fa.lod(pen, p));
        }
        for (i = 0; i < 9; i++) { var a = i * 0.7; pen.part(frame(spec.p, a, 1), 'box', [0, 0.1, 2.4], [2.6, 0.5, 0.4], i % 2 ? '#a88a5a' : TIMBER_D, { rz: 0.16 }); }
      } };
    });
    /* Three at a capstan, round and round (it is not clear what it does). */
    still('davinci_capstan', 30, function (pen, t, s, ctx) {
      var a = t * 0.8 * (eureka(ctx) ? 1.8 : 1), f = child(frame(s.p, 0, 1), [0, 0, 0], 0, -a, 0), i, M = global.Mannequin;
      pen.part(f, 'cyl', [0, 1.6, 0], [2.0, 3.2, 2.0], TIMBER_D); pen.part(f, 'cyl', [0, 3.2, 0], [2.8, 0.6, 2.8], VERM); pen.part(f, 'cyl', [0, 1.5, 0], [2.4, 1.2, 2.4], ROPE);
      for (i = 0; i < 3; i++) {
        var g = child(f, [0, 0, 0], 0, i * TAU / 3, 0);
        pen.part(g, 'box', [0, 2.7, 2.6], [0.36, 0.36, 5.2], TIMBER);
        folk(pen, child(g, [1.7, 0, 4.0], 0, -Math.PI / 2, 0), M ? M.merge(M.walk(t * 5 + i, 0.8), { lean: 0.32, aimR: [-0.5, 0.9, 1.7], aimL: [0.5, 0.9, 1.7], hat: CAP, hatColour: HATS[i], t: t }) : {});
      }
    });
    /* The great crossbow's six canted wheels, which have never moved it. */
    still('davinci_bowwheels', 40, function (pen, t, s) {
      var f = frame(s.p, 0, 1), i, e;
      for (i = 0; i < 3; i++) for (e = -1; e <= 1; e += 2) {
        var g = child(f, [-7 + i * 6.4, 2.4, e * 6.4], e * 0.36, 0, 0);
        pen.part(g, 'cyl', [0, 0, 0], [5.4, 0.7, 5.4], TIMBER_D, { rx: Math.PI / 2 }); pen.part(g, 'cyl', [0, 0, e * 0.1], [4.4, 0.7, 4.4], '#e0b070', { rx: Math.PI / 2 });
        for (var k = 0; k < 4; k++) pen.part(g, 'box', [0, 0, e * 0.42], [5.0, 0.5, 0.16], TIMBER_D, { rz: k * Math.PI / 4 });
        pen.part(g, 'cyl', [0, 0, e * 0.4], [1.3, 0.8, 1.3], BRASS, { rx: Math.PI / 2, m: 'metal' });
      }
      pen.part(f, 'box', [-0.6, 2.4, 0], [16, 0.7, 0.9], TIMBER_D);
    });
    /* Somebody with a pair of dividers as tall as they are, and a notebook. */
    still('davinci_measurer', 34, function (pen, t, s) {
      var f = frame(s.p, s.yaw || 0, 1), k = Math.sin(t * 0.9);
      folk(pen, f, pose(idle(t, 6), { nod: 0.1 + k * 0.1, aimR: [-1.4, 2.6, 1.5], aimL: [0.7, 1.2, 1.5], hat: MAESTRO, kit: [{ k: 'satchel', c: '#8a5a2a' }], t: t, holdL: function (p2, h) { p2.part(h, 'box', [0, 0.2, 0.3], [1.3, 0.1, 1.6], PARCH, { rx: -0.6 }); },
        hold: function (p2, h) { for (var e = -1; e <= 1; e += 2) p2.part(child(h, [0, 1.6, 0], 0, 0, e * (0.22 + k * 0.08)), 'box', [0, -2.2, 0], [0.16, 4.6, 0.16], BRASS, { m: 'metal' }); p2.part(h, 'sph', [0, 1.7, 0], [0.5, 0.5, 0.5], BRASS, { m: 'metal' }); } }));
    });

    // ------------------------------------------------------ the top of the dome
    Rigs.register('davinci_flame', function (spec) {
      var home = -99;
      return { radius: 60, event: function (kind, msg) { if (kind === 'cp' && msg && msg.finish) home = Rigs.clock(); }, draw: function (pen, t) {
        var f = frame(spec.p, 0, 1), big = 1 + Math.max(0, 1 - (t - home) / 6) * 1.4, i;
        pen.part(f, 'cyl', [0, 1.4, 0], [0.2, 3.0, 0.2], IRON); pen.part(f, 'cyl', [0, -0.4, 0], [2.6, 0.5, 2.6], BRASS, { m: 'metal' });
        for (i = 0; i < 5; i++) { var u = frac(t * 1.3 + i / 5); pen.part(child(f, [0, 0, 0], 0, i * 1.3 + t, 0), 'flame', [0, 0.5 + u * 1.1, 0], [1.6 * (1.1 - u) * big, 2.6 * (1.1 - u * 0.5) * big, 1.6], i % 2 ? '#ffb040' : '#fff0a0', { m: 'neon', a: 0.95 * (1 - u) }); }
        pen.part(f, 'sph', [0, 0.8, 0], [6 * big, 6 * big, 6 * big], '#ffe8a0', { m: 'neon', a: 0.16 });
        for (i = 0; i < 30 && t - home < 7; i++) { var v = (t - home) / 7, a = i * 2.4; pen.part(frame([spec.p[0] + Math.cos(a) * (3 + v * 16), spec.p[1] + 6 - v * v * 18 + hash(i) * 8, spec.p[2] + Math.sin(a) * (3 + v * 16)], t * 3 + i, 1), 'box', [0, 0, 0], [1.0, 0.06, 1.3], i % 3 ? PARCH : (i % 2 ? VERM : GOLD), { rx: t * 4 + i, a: 1 - v }); }
      } };
    });
    still('davinci_builders', 34, function (pen, t, s) {
      var f = frame(s.p, 0, 1), M = global.Mannequin, k = Math.max(0, Math.sin(t * 3.4));
      if (!M) return;
      pen.part(f, 'box', [0, 0.6, 0], [3.0, 1.2, 2.0], '#faf6ec');
      folk(pen, child(f, [0, 0, -2.6], 0, 0, 0), pose(idle(t, 1), { lean: 0.3, aimL: [0.4, 0.4, 1.9], aimR: [-0.3, 1.2 + k * 1.4, 1.5], hat: CAP, hatColour: GOLD, kit: [{ k: 'apron', c: '#8a5a2a' }], t: t, hold: function (p2, h) { p2.part(h, 'box', [0, 0.5, 0], [0.2, 1.3, 0.2], TIMBER); p2.part(h, 'box', [0, 1.1, 0], [0.5, 0.5, 1.0], IRON, { m: 'metal' }); } }));
      folk(pen, child(f, [-1.8, 1.2, 0.2], 0, 1.1, 0), M.merge(M.idle(t, 5), M.sip(t, 1, -1), { sit: 'chair', seat: 0, hold: 'mug', hat: CAP, hatColour: AZURE, t: t }));
    });
    /* The builders' crane: a mast, a jib out over the scaffold, a wheel for
       somebody to walk in. */
    still('davinci_crane', 60, function (pen, t, s) {
      var f = frame(s.p, 0, 1), q = s.q || s.p, top = [s.p[0], q[1] + 2, s.p[2]], M = global.Mannequin, i;
      pen.part(f, 'box', [0, (q[1] + 2 - s.p[1]) / 2, 0], [1.2, q[1] + 2 - s.p[1], 1.2], TIMBER);
      pen.rod([s.p[0], q[1] + 0.4, s.p[2]], q, 1.0, TIMBER_D, null, 'box'); pen.rod([s.p[0], s.p[1] + 5, s.p[2]], [lerp(s.p[0], q[0], 0.6), q[1] + 0.1, lerp(s.p[2], q[2], 0.6)], 0.6, TIMBER_D, null, 'box');
      pen.rod(top, q, 0.18, ROPE); pen.part(frame(q, Math.atan2(q[0] - s.p[0], q[2] - s.p[2]), 1), 'cyl', [0, 0, 0], [1.9, 0.6, 1.9], BRASS, { rz: Math.PI / 2, m: 'metal' });
      var w = child(f, [3.6, 3.4, 0.4], 0, 0, 0), a = Math.sin(t * 0.5) * 2.2;
      for (i = 0; i < 14; i++) { var b = i / 14 * TAU + a; for (var e = -1; e <= 1; e += 2) pen.part(w, 'box', [e * 1.5, Math.sin(b) * 3.2, Math.cos(b) * 3.2], [0.24, 0.4, 1.6], TIMBER_D, { rx: -b + Math.PI / 2 }); if (i % 2) pen.part(w, 'box', [0, Math.sin(b) * 3.2, Math.cos(b) * 3.2], [3.0, 0.16, 0.5], TIMBER_L, { rx: -b }); }
      if (M) folk(pen, child(w, [0, -3.0, 0], 0, 0, 0, 0.9), M.merge(M.walk(a * 3, 0.8), { hat: CAP, hatColour: VERM, t: t }));
    }, 900);

    // ================================================================ the sky
    /* Clouds that are pages of the notebooks: heaps of parchment with somebody's
       writing on them, sailing by. */
    Rigs.register('davinci_clouds', function (spec) {
      var n = spec.n || 14, cl = [];
      for (var i = 0; i < n; i++) cl.push({ a: i / n * TAU + hash(i) * 0.4, d: 190 + hash(i * 3) * 300, y: 96 + hash(i * 5) * 120, s: 15 + hash(i * 7) * 22, k: i });
      return { radius: 900, draw: function (pen, t) {
        cl.forEach(function (c) {
          var a = c.a + t * 0.0042 * (1 + hash(c.k)), p = [spec.p[0] + Math.cos(a) * c.d, c.y + Math.sin(t * 0.13 + c.k) * 3, spec.p[2] + Math.sin(a) * c.d];
          var f = frame(p, Math.atan2(spec.p[0] - p[0], spec.p[2] - p[2]), 1), s = c.s;
          var C0 = '#e8d4a4', C1 = '#f2e2ba', C2 = '#d8be86', lit = { m: 'neon', dec: 'davinci_cloud' }, bare = { m: 'neon' };
          pen.part(f, 'box', [0, 0, 0], [s * 3.0, s * 0.9, s * 0.5], C1, lit);
          pen.part(f, 'box', [-s * 0.5, s * 0.62, -s * 0.1], [s * 1.6, s * 0.8, s * 0.5], C0, lit);
          pen.part(f, 'box', [s * 0.75, s * 0.5, -s * 0.18], [s * 1.0, s * 0.56, s * 0.5], C1, bare);
          pen.part(f, 'box', [s * 1.2, -s * 0.24, s * 0.12], [s * 1.5, s * 0.46, s * 0.5], C0, bare); pen.part(f, 'box', [-s * 1.3, -s * 0.2, s * 0.14], [s * 1.3, s * 0.5, s * 0.5], C0, bare);
          pen.part(f, 'box', [-s * 0.36, s * 1.1, -s * 0.16], [s * 0.8, s * 0.42, s * 0.4], C1, bare); pen.part(f, 'box', [0, -s * 0.5, s * 0.02], [s * 2.4, s * 0.16, s * 0.44], C2, bare);
        });
      } };
    });
    /* Ink lines in the air: a machine draws itself, stands, and is rubbed out.
       A drawing is a list of strokes, in units of half its width. */
    var circle = function (x, y, r, n, from, to) { var out = []; for (var i = 0; i <= n; i++) { var a = lerp(from === undefined ? 0 : from, to === undefined ? TAU : to, i / n); out.push([x + Math.cos(a) * r, y + Math.sin(a) * r]); } return out; };
    var spokes = function (x, y, r, n) { var out = []; for (var i = 0; i < n; i++) { var a = i / n * TAU; out.push([[x, y], [x + Math.cos(a) * r, y + Math.sin(a) * r]]); } return out; };
    var spiral = []; for (var si = 0; si <= 42; si++) { var sa = si / 42 * TAU * 2.4, sr = 0.62 * (1 - si / 60); spiral.push([Math.cos(sa) * sr, -0.05 + si / 42 * 0.42 + Math.sin(sa) * sr * 0.2]); }
    var DRAWINGS = [
      // a bird of a machine
      [[[0, 0.1], [-0.42, 0.5], [-1, 0.2], [-0.8, 0.08], [-0.52, -0.02], [-0.12, -0.08]], [[0, 0.1], [0.42, 0.5], [1, 0.2], [0.8, 0.08], [0.52, -0.02], [0.12, -0.08]], [[-0.42, 0.5], [-0.8, 0.08]], [[-0.42, 0.5], [-0.52, -0.02]], [[0.42, 0.5], [0.8, 0.08]], [[0.42, 0.5], [0.52, -0.02]],
        circle(0, -0.1, 0.16, 16), [[-0.1, -0.22], [-0.24, -0.5], [0.24, -0.5], [0.1, -0.22]], [[-0.05, 0.04], [0, 0.26], [0.05, 0.04]]],
      // the screw
      [spiral, [[0, -0.6], [0, 0.56]], circle(0, -0.5, 0.36, 22).map(function (p) { return [p[0], -0.5 + (p[1] + 0.5) * 0.26]; }), [[0, -0.16], [-0.32, -0.5]], [[0, -0.16], [0.32, -0.5]], [[-0.7, -0.56], [0.7, -0.56]]],
      // a bicycle, of all things
      [circle(-0.45, -0.2, 0.32, 24), circle(0.45, -0.2, 0.32, 24)].concat(spokes(-0.45, -0.2, 0.32, 7), spokes(0.45, -0.2, 0.32, 7), [[[-0.45, -0.2], [-0.2, 0.2], [0.3, 0.2], [-0.02, -0.2], [-0.45, -0.2]], [[-0.02, -0.2], [-0.24, 0.34]], [[0.45, -0.2], [0.26, 0.38], [0.42, 0.42]], [[-0.34, 0.34], [-0.14, 0.34]]]),
      // a tortoise with guns
      [[[-0.8, -0.2], [0, 0.42], [0.8, -0.2], [-0.8, -0.2]], [[-0.3, 0.18], [0.3, 0.18]], [[0, 0.42], [-0.5, -0.2]], [[0, 0.42], [-0.2, -0.2]], [[0, 0.42], [0.2, -0.2]], [[0, 0.42], [0.5, -0.2]], circle(-0.45, -0.32, 0.11, 14), circle(0, -0.32, 0.11, 14), circle(0.45, -0.32, 0.11, 14), [[-0.8, -0.2], [-1, -0.2]], [[0.8, -0.2], [1, -0.2]]]
    ];
    Rigs.register('davinci_sketchsky', function (spec) {
      var W = (spec.w || 100) / 2, H = (spec.h || 60) / 2, P = 26, segs = DRAWINGS.map(function (d) {
        var out = [], L = 0;
        d.forEach(function (st) { for (var i = 1; i < st.length; i++) { var l = Math.hypot(st[i][0] - st[i - 1][0], st[i][1] - st[i - 1][1]); out.push([st[i - 1], st[i], L, l]); L += l; } });
        return { s: out, L: L };
      });
      return { radius: W + 400, draw: function (pen, t) {
        var turn = Math.floor(t / P + (spec.seed || 0) * 0.5), u = frac(t / P + (spec.seed || 0) * 0.5), d = segs[(turn + (spec.seed || 0)) % segs.length], f = frame(spec.p, spec.yaw || 0, 1), tip = null;
        var drawn = d.L * clamp(u / 0.42, 0, 1), fade = u > 0.82 ? 1 - (u - 0.82) / 0.18 : 1;
        for (var i = 0; i < d.s.length; i++) {
          var g = d.s[i];
          if (g[2] >= drawn) break;
          var k = Math.min(1, (drawn - g[2]) / g[3]), a = [g[0][0] * W, g[0][1] * W * 0.62, 0], b = [lerp(g[0][0], g[1][0], k) * W, lerp(g[0][1], g[1][1], k) * W * 0.62, 0];
          pen.rod(point(f, a), point(f, b), 1.0, '#6a3a16', { a: 0.8 * fade }, 'box');
          tip = b;
        }
        if (tip && u < 0.42) {
          var q = child(f, tip, 0.2, 0, -0.5, 4.2);
          pen.part(q, 'cone', [0, 0.8, 0], [0.5, 1.7, 0.5], INK, { rx: Math.PI });
          for (i = 0; i < 6; i++) pen.part(q, 'box', [0.1, 2.4 + i * 1.2, 0], [[0.5, 1.2, 1.9, 2.0, 1.6, 0.8][i], 1.3, 0.14], '#ffffff');
        }
      } };
    });
    /* Doves, a wheel of them, breaking up and coming together. */
    Rigs.register('davinci_doves', function (spec) {
      var Fa = global.Fauna, n = spec.n || 10, A = [], S = [], i, seed = spec.seed || 0;
      for (i = 0; i < n && Fa; i++) { var b = Fa.bird('pigeon', seed * 11 + i * 3, { scale: 1.5 }); b.body = b.belly = '#ffffff'; b.wing = '#f4f6fa'; b.tip = '#dfe6ee'; b.head = '#ffffff'; b.neck = null; A.push(b); S.push({ pos: spec.p.slice(), yaw: 0 }); }
      return { radius: (spec.r || 30) + 60, blocks: true, draw: function (pen, t) {
        if (!Fa) return;
        for (var i = 0; i < n; i++) {
          var a = t * 0.26 + i * 0.16 + Math.sin(t * 0.21 + i) * 0.2 + seed * 2, r = spec.r * (0.8 + 0.2 * Math.sin(t * 0.17 + i * 1.7));
          var p = [spec.p[0] + Math.cos(a) * r + Math.sin(t * 0.7 + i * 2) * 3, spec.p[1] + Math.sin(a * 2 + seed) * 9 + Math.sin(t * 0.9 + i * 1.3) * 2.6, spec.p[2] + Math.sin(a) * r];
          if (pen.eye && pen.away(p) > 150) { S[i].lastT = 0; continue; }
          Fa.place(A[i], S[i], p, t, 'fly', {});
          Fa.draw(pen, A[i], S[i], t, Fa.lod(pen, p));
        }
      } };
    });
    /* The smaller machines out for a turn: little flappers with a pilot apiece,
       and screws that have got away. */
    Rigs.register('davinci_fliers', function (spec) {
      var ways = [[-20, 104, 70, 116, 60, 0.10, 0], [70, 118, -30, 74, 66, 0.12, 1], [-70, 76, 30, 100, 80, -0.085, 0], [120, 92, 60, 60, 60, -0.10, 1]];
      return { radius: 500, draw: function (pen, t) {
        ways.forEach(function (w, i) {
          var a = t * w[5] + i * 2, p = [spec.p[0] + w[0] + Math.cos(a) * w[3], w[1] + Math.sin(t * 0.5 + i) * 5, spec.p[2] + w[2] + Math.sin(a) * w[4]], dir = w[5] > 0 ? 1 : -1;
          var f = child(frame(p, Math.atan2(-Math.sin(a) * w[3] * dir, Math.cos(a) * w[4] * dir), 1), [0, 0, 0], 0, 0, dir * 0.24), e;
          if (w[6]) {
            pen.part(f, 'cyl', [0, 0, 0], [5.6, 0.5, 5.6], TIMBER_L); airMini(pen, f, t, i);
            folk(pen, child(f, [0, 0.25, 1.2], 0, 0, 0, 0.8), pose(idle(t, i), { aimR: [-1.4, 3.2, 0.6], la: -0.3, hat: CAP, hatColour: HATS[i], t: t }));
          } else {
            var fl = Math.sin(t * 5.4 + i) * 0.55;
            pen.part(f, 'box', [0, 0.2, 0], [0.8, 0.8, 7.0], TIMBER); pen.part(f, 'cone', [0, 0.3, 4.4], [0.9, 2.2, 0.9], BRASS, { rx: Math.PI / 2, m: 'metal' }); pen.part(f, 'box', [0, 0.3, -4.4], [3.4, 0.14, 2.6], VERM, { dec: 'davinci_canvas', dw: 1 });
            for (e = -1; e <= 1; e += 2) {
              var g = child(f, [e * 0.4, 0.8, 0.8], 0, 0, e * fl);
              pen.part(g, 'box', [e * 2.9, 0, 0], [5.6, 0.14, 4.4], CANVAS, { dec: 'davinci_canvas', dw: 1 }); pen.part(g, 'box', [e * 2.9, 0.1, 2.2], [5.8, 0.34, 0.34], TIMBER_D);
              pen.part(child(g, [e * 5.7, 0, 0], 0, 0, e * (fl * 0.6 - 0.12)), 'box', [e * 2.5, 0, 0], [5.0, 0.12, 3.4], [AZURE, GOLD][i % 2 ? 1 : 0], { dec: 'davinci_canvas', dw: 1 });
            }
            folk(pen, child(f, [0, 0.5, -0.4], 0, 0, 0, 0.8), pose({ sit: 'astride', lean: 0.3, aimR: [-0.6, 0.6, 1.8], aimL: [0.6, 0.6, 1.8], hat: CAP, hatColour: HATS[i], t: t }));
          }
        });
      } };
    });
    function airMini(pen, f, t, k) {
      pen.part(f, 'cyl', [0, 3.6, 0], [0.4, 7.2, 0.4], TIMBER_D);
      for (var i = 0; i < 11; i++) { var u = i / 11, r = lerp(4.4, 1.6, u); pen.part(child(f, [0, 5.0 + u * 2.6, 0], 0, -t * 7 - u * 9 + k, 0), 'box', [0, 0, r / 2], [2.7 - u, 0.1, r], i % 2 ? CANVAS : VERM); }
    }
    /* Loose pages, everywhere, always. */
    Rigs.register('davinci_pages', function (spec) {
      var n = spec.n || 24, W = spec.w || 200, H = spec.h || 60, D = spec.d || 200;
      return { radius: W, draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var u = frac(hash(i) + t * (0.008 + hash(i * 3) * 0.008)), x = spec.p[0] + (u - 0.5) * W, y = spec.p[1] + (hash(i * 5) - 0.5) * H + Math.sin(t * 0.6 + i) * 5, z = spec.p[2] + (hash(i * 7) - 0.5) * D + Math.sin(t * 0.3 + i * 2) * 9;
          var f = child(frame([x, y, z], t * 0.5 + i, 1), [0, 0, 0], Math.sin(t * 1.3 + i) * 0.9, 0, Math.cos(t * 1.1 + i * 2) * 0.8), s = 2.0 + hash(i * 9) * 1.6;
          pen.part(f, 'box', [0, 0, 0], [s, s * 1.3, 0.08], PARCH, { dec: 'davinci_p' + (i % 12) });
        }
      } };
    });
    /* Warm air: leaves and sparks winding up a column, a gold hoop at the height
       to come through it, held there by two small screws. */
    Rigs.register('davinci_thermal', function (spec) {
      var R = spec.r || 7, y0 = spec.p[1], y1 = spec.top || y0 + 40, passed = -99;
      return { radius: 60,
        update: function (dt, t, ctx) { var q = near(ctx, spec.p, R + 1, 400); if (q && Math.abs(q[1] + 2.7 - spec.hoop) < 7 && t - passed > 2) { passed = t; if (ctx && ctx.sound) ctx.sound('davinci_chime', q, 1); } },
        draw: function (pen, t) {
          var i, f = frame([spec.p[0], spec.hoop, spec.p[2]], Math.PI / 2, 1), glow = Math.max(0, 1 - (t - passed) / 1.2);
          var many = off(pen, { p: [spec.p[0], spec.hoop, spec.p[2]] }) > 130 ? 14 : 30;
          for (i = 0; i < many; i++) { var u = frac(t * 0.24 + hash(i)), a = t * 1.7 + i * 2.4 + u * 5, r = R * (0.25 + 0.75 * hash(i * 3)); pen.part(frame([spec.p[0] + Math.cos(a) * r, lerp(y0, y1, u), spec.p[2] + Math.sin(a) * r], a, 1), 'box', [0, 0, 0], i % 3 ? [0.14, 2.6, 0.14] : [0.7, 0.12, 0.5], i % 3 ? '#fff8e0' : (i % 2 ? VERM : GOLD), { a: (i % 3 ? 0.45 : 0.9) * Math.sin(u * Math.PI), rx: i % 3 ? 0 : t * 3 }); }
          for (i = 0; i < 20; i++) { a = (i + 0.5) / 20 * TAU; pen.part(f, 'box', [Math.cos(a) * R, Math.sin(a) * R, 0], [0.8, TAU * R / 20 + 0.2, 0.8], i % 2 ? GOLD : VERM, { rz: a, m: i % 2 || glow > 0 ? 'neon' : undefined }); }
          if (glow > 0) pen.part(f, 'cyl', [0, 0, 0], [R * 2, 0.2, R * 2], '#fff0a0', { rx: Math.PI / 2, m: 'neon', a: glow * 0.5 });
          for (var e = -1; e <= 1; e += 2) { var g = child(f, [e * R * 0.72, R * 0.72 + 0.4, 0], 0, 0, 0, 0.62); pen.part(g, 'cyl', [0, 0, 0], [2.2, 0.8, 2.2], TIMBER); airMini(pen, child(g, [0, -1.4, 0], 0, 0, 0), t, e); }
        } };
    });
    /* A kite and whoever is on the other end of it. */
    still('davinci_kite', 120, function (pen, t, s) {
      var M = global.Mannequin, a = 0.5 + Math.sin(t * 0.23 + s.seed) * 0.6, up = s.up || 50, k = [s.p[0] + Math.sin(a) * up * 0.5 + Math.sin(t * 0.9) * 3, s.p[1] + up + Math.sin(t * 0.7 + s.seed) * 4, s.p[2] - Math.cos(a) * up * 0.4], hand = [s.p[0], s.p[1] + 5.4, s.p[2]];
      var f = child(frame(k, a + 0.6, 1), [0, 0, 0], -0.5 + Math.sin(t * 1.3) * 0.12, 0, Math.PI / 4 + Math.sin(t * 1.1) * 0.14), prev = k, i;
      pen.part(f, 'box', [0, 0, 0], [8, 8, 0.16], s.c || VERM, { dec: 'davinci_canvas' }); pen.part(f, 'box', [0, 0, 0.12], [11, 0.3, 0.2], TIMBER_D, { rz: Math.PI / 4 }); pen.part(f, 'box', [0, 0, 0.12], [11, 0.3, 0.2], TIMBER_D, { rz: -Math.PI / 4 });
      for (i = 1; i <= 7; i++) { var q = [k[0] + Math.sin(t * 2 - i * 0.7) * i * 0.4, k[1] - 5 - i * 2.2, k[2] + Math.cos(t * 1.7 - i * 0.6) * i * 0.4]; pen.part(frame(q, i + t, 1), 'box', [0, 0, 0], [1.7, 0.8, 0.16], i % 2 ? GOLD : CANVAS); }
      for (i = 1; i <= 8; i++) { var u = i / 8, p = [lerp(k[0], hand[0], u), lerp(k[1], hand[1], u) - Math.sin(u * Math.PI) * up * 0.12, lerp(k[2], hand[2], u)]; pen.rod(prev, p, 0.1, '#fff8e0', { a: 0.8 }); prev = p; }
      if (M) folk(pen, frame(s.p, a, 0.8), M.merge(M.idle(t, s.seed), { aimR: [-0.5, 3.4, 1.2], aimL: [0.5, 2.4, 1.6], lean: -0.14, hat: CAP, hatColour: s.c || VERM, t: t }));
    }, 900);
    /* The parachute: up the bell tower, off it, and slowly down.  Again. */
    Rigs.register('davinci_parachute', function (spec) {
      return { radius: 160, draw: function (pen, t) {
        var P = 34, u = frac(t / P), M = global.Mannequin, v = clamp((u - 0.08) / 0.86, 0, 1), y = spec.p[1] + 10 - v * (spec.down || 100), a = v * 5, r = 13 + v * 22;
        if (u < 0.08) { y = spec.p[1] + 0.2; r = 9; a = 0; }
        var f = child(frame([spec.p[0] + Math.cos(a) * r, y, spec.p[2] + Math.sin(a) * r], t * 0.3, 1), [0, 0, 0], Math.sin(t * 1.2) * 0.12, 0, Math.cos(t * 0.9) * 0.12), i;
        for (i = 0; i < 4; i++) { var g = child(f, [0, 14, 0], 0, i * Math.PI / 2, 0); pen.part(child(g, [0, 0, 0], 0.98, 0, 0), 'tri', [0, -4.4, 0], [10.4, 9.2, 0.6], i % 2 ? CANVAS : '#f2cd84', { ry: 0 }); pen.rod(point(g, [4.6, -5.6, 4.6]), point(f, [0, 4.6, 0]), 0.12, ROPE); pen.rod(point(g, [0, 0, 0]), point(g, [4.6, -5.6, 4.6]), 0.4, TIMBER_D); }
        if (M) folk(pen, child(f, [0, 0, 0], 0, 0, 0), u < 0.08 ? M.merge(M.idle(t, 2), { nod: 0.5, hat: CAP, t: t }) : M.merge(M.cheer(t, 2), { aimR: [-0.7, 3.6, 0.2], aimL: [0.7, 3.6, 0.2], ll: Math.sin(t * 5) * 0.6, rl: -Math.sin(t * 5) * 0.6, hat: CAP, hatColour: VERM, t: t }));
      } };
    });
    /* The bicycle.  Along the ridge of the cathedral's roof, there and back.
       Nobody down in the town has ever looked up at the right moment. */
    still('davinci_bicycle', 120, function (pen, t, s) {
      var M = global.Mannequin, z0 = s.p[2], z1 = s.z1 || z0 + 60, u = frac(t * 0.045), back = u > 0.5, v = ease(back ? 2 - u * 2 : u * 2), f = child(frame([s.p[0], s.p[1], lerp(z0, z1, v)], back ? Math.PI : 0, 1.5), [0, 0, 0], 0, 0, Math.sin(t * 2.3) * 0.07), i, e;
      var spin = v * (z1 - z0) / 1.9 * (back ? -1 : 1);
      for (e = -1; e <= 1; e += 2) { var w = child(f, [0, 1.25, e * 1.7], spin * (back ? -1 : 1), 0, 0); pen.part(w, 'torus', [0, 0, 0], [2.5, 0.8, 2.5], TIMBER_D, { rz: Math.PI / 2 }); for (i = 0; i < 4; i++) pen.part(w, 'box', [0, 0, 0], [0.12, 2.3, 0.16], TIMBER_L, { rx: i * Math.PI / 4 }); }
      pen.rod(point(f, [0, 1.25, -1.7]), point(f, [0, 2.6, -0.9]), 0.26, TIMBER); pen.rod(point(f, [0, 2.6, -0.9]), point(f, [0, 2.7, 1.2]), 0.26, TIMBER); pen.rod(point(f, [0, 1.2, 0]), point(f, [0, 2.7, 1.2]), 0.26, TIMBER); pen.rod(point(f, [0, 1.2, 0]), point(f, [0, 3.0, -1.0]), 0.26, TIMBER); pen.rod(point(f, [0, 1.25, 1.7]), point(f, [0, 3.7, 1.2]), 0.26, TIMBER);
      pen.part(f, 'box', [0, 3.7, 1.1], [1.7, 0.16, 0.16], TIMBER_D); pen.part(f, 'box', [0, 3.06, -1.0], [0.6, 0.2, 1.0], '#8a4a2a');
      var a = t * 6;
      if (M) folk(pen, child(f, [0, 3.0, -0.9], 0, 0, 0, 0.72), { sit: 'astride', lean: 0.45, ll: -0.3 + Math.sin(a) * 0.4, rl: -0.3 - Math.sin(a) * 0.4, lk: 0.3 + Math.cos(a) * 0.4, rk: 0.3 - Math.cos(a) * 0.4, aimL: [0.8, 0.7, 2.0], aimR: [-0.8, 0.7, 2.0], hat: MAESTRO, kit: [{ k: 'scarf', c: VERM }], t: t });
    }, 900);

    // ================================================================ the town
    still('davinci_piazza', 60, function (pen, t, s) {
      var M = global.Mannequin, n = s.n || 10, R = s.r || 14, i;
      if (!M) return;
      var f0 = frame(s.p, 0, 1); pen.part(f0, 'cyl', [0, 0.6, 0], [9, 1.2, 9], STONE); pen.part(f0, 'cyl', [0, 1.3, 0], [7.6, 0.3, 7.6], WATER, { m: 'glass', a: 0.8 }); pen.part(f0, 'cyl', [0, 3, 0], [1.4, 4.4, 1.4], STONE); pen.part(f0, 'cyl', [0, 5.2, 0], [4, 0.5, 4], STONE);
      for (i = 0; i < 8; i++) { var u = frac(t * 0.9 + i / 8), a0 = i * 0.785; pen.part(f0, 'box', [Math.cos(a0) * (1.6 + u * 1.6), 5.4 - u * u * 4, Math.sin(a0) * (1.6 + u * 1.6)], [0.24, 0.6, 0.24], FOAM, { a: 0.8 * (1 - u) }); }
      for (i = 0; i < n; i++) {
        var a = i * 2.4 + t * (i % 3 ? 0 : 0.07) * (i % 2 ? 1 : -1), r = R * (0.5 + 0.5 * hash(i)), f = frame([s.p[0] + Math.cos(a) * r, s.p[1], s.p[2] + Math.sin(a) * r], i % 3 ? -a + 1 + hash(i) * 2 : -a + (i % 2 ? 0 : Math.PI), 1);
        folk(pen, f, M.merge(i % 3 ? M.idle(t, i) : M.walk(t * 4 + i, 0.7), i % 3 === 1 ? { aimR: [-0.6, 3.4, 1.0], nod: -0.5 } : (i % 3 === 2 ? M.talk(t, i, 1) : {}), { hat: i % 4 ? CAP : 'sunhat', hatColour: HATS[i % 5], t: t }));
      }
    }, 900);
    /* Ploughing: two white oxen, up the field and down it. */
    Rigs.register('davinci_oxen', function (spec) {
      var Fa = global.Fauna, A = [], S = [], i, yaw = 0;
      for (i = 0; i < 2 && Fa; i++) { A.push(Fa.quad('bull', 9 + i * 5, { scale: 1.25, coat: '#f4eee0', horns: true })); S.push(null); }
      return { radius: 120, blocks: true, draw: function (pen, t) {
        if (!Fa) return;
        var L = spec.l || 60, u = frac(t * 0.012), back = u > 0.5, v = back ? 2 - u * 2 : u * 2, z = spec.p[2] + (v - 0.5) * L, x = spec.p[0] + (Math.floor(t * 0.024) % 6) * 3, want = back ? Math.PI : 0;
        yaw = Rigs.approachAngle(yaw, want, 1.2, 1 / 60);
        var f = frame([x, spec.p[1], z], yaw, 1);
        for (i = 0; i < 2; i++) { var p = point(f, [i ? 2.6 : -2.6, 0, 8]); if (!S[i]) S[i] = Fa.state(p, yaw, i); Fa.drive(A[i], S[i], p, 1 / 60, t, { face: yaw }); Fa.draw(pen, A[i], S[i], t, Fa.lod(pen, p)); }
        pen.part(f, 'box', [0, 4.0, 9.4], [7.0, 0.5, 0.5], TIMBER_D); pen.part(f, 'box', [0, 2.6, 4], [0.4, 0.4, 10], TIMBER); pen.part(f, 'wedge', [0, 0.6, -1], [1.6, 1.4, 2.4], IRON);
        var M = global.Mannequin; if (M) folk(pen, child(f, [0, 0, -4.4], 0, 0, 0, 1.2), M.merge(M.walk(t * 4, 0.7), { aimR: [-0.6, 0.8, 1.8], aimL: [0.6, 0.8, 1.8], lean: 0.2, hat: 'sunhat', hatColour: HAY, t: t }));
      } };
    });
    still('davinci_boat', 160, function (pen, t, s) {
      var u = frac(t * 0.008 + s.seed * 0.37), back = u > 0.5, v = back ? 2 - u * 2 : u * 2, f = child(frame([s.p[0] + (v - 0.5) * (s.l || 80), s.p[1], s.p[2]], back ? -Math.PI / 2 : Math.PI / 2, 1.3), [0, 0, 0], Math.sin(t * 0.9 + s.seed) * 0.03, 0, Math.sin(t * 0.7) * 0.05), c = [VERM, GOLD, AZURE][s.seed % 3];
      pen.part(f, 'box', [0, 0.8, 0], [4.2, 1.8, 11], TIMBER); pen.part(f, 'wedge', [0, 0.8, 7.0], [4.2, 1.8, 3.0], TIMBER_D, { ry: 0 }); pen.part(f, 'box', [0, 1.8, 0], [4.8, 0.3, 11.4], c);
      pen.part(f, 'box', [0, 7, 0.6], [0.4, 11, 0.4], TIMBER_D); pen.part(child(f, [0, 7.6, 0.8], 0.08, 0.3, 0), 'box', [0, 0, 0], [7.6, 7.4, 0.2], CANVAS, { dec: 'davinci_canvas', dw: 1 }); pen.part(child(f, [0, 7.6, 0.8], 0.08, 0.3, 0), 'box', [0, 0, 0.14], [2.4, 7.4, 0.1], c);
      for (var i = 0; i < 4; i++) { var q = frac(t * 0.5 + i / 4); pen.part(f, 'box', [(i % 2 ? 1 : -1) * (1.6 + q * 2), 0.1, -6 - q * 8], [0.3, 0.1, 3], FOAM, { a: 0.6 * (1 - q) }); }
    }, 900);
  }

  // ================================================================= sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    // (a stroke of genius: a run up the lute, and the whole workshop shouting)
    GA.register('ss_twist_eureka', function (v) {
      [392, 494, 587, 784, 988, 1175].forEach(function (f, i) { this.later(i * 70, function () { this.tone({ type: 'triangle', freq: f, dur: 0.5, gain: 0.11 * v }); this.tone({ type: 'sine', freq: f * 2, dur: 0.24, gain: 0.04 * v }); }); }, this);
      this.later(480, function () { this.tone({ type: 'triangle', freq: 784, dur: 1.1, gain: 0.12 * v }); this.tone({ type: 'triangle', freq: 988, dur: 1.1, gain: 0.10 * v }); this.tone({ type: 'sine', freq: 1568, dur: 1.2, gain: 0.05 * v }); });
    });
    GA.register('davinci_swoop', function (v) { this.noise({ filter: 'bandpass', freq: 240, freqEnd: 760, dur: 0.55, gain: 0.16 * v }); });
    GA.register('davinci_creak', function (v) { this.tone({ type: 'sawtooth', freq: 92, freqEnd: 128, dur: 0.34, gain: 0.03 * v }); this.noise({ filter: 'bandpass', freq: 800, dur: 0.2, gain: 0.05 * v }); });
    GA.register('davinci_thud', function (v) { this.tone({ type: 'sine', freq: 130, freqEnd: 44, dur: 0.26, gain: 0.36 * v }); this.noise({ filter: 'lowpass', freq: 700, dur: 0.16, gain: 0.32 * v }); });
    GA.register('davinci_twang', function (v) {
      this.tone({ type: 'sawtooth', freq: 210, freqEnd: 74, dur: 0.34, gain: 0.12 * v }); this.noise({ filter: 'lowpass', freq: 900, dur: 0.1, gain: 0.34 * v });
      this.later(60, function () { this.noise({ filter: 'bandpass', freq: 500, freqEnd: 1900, dur: 0.6, gain: 0.16 * v }); });
    });
    GA.register('davinci_cog', function (v) { [0, 70, 150].forEach(function (ms, i) { this.later(ms, function () { this.tone({ type: 'square', freq: 150 + i * 26, freqEnd: 90, dur: 0.05, gain: 0.07 * v }); this.noise({ filter: 'lowpass', freq: 1200, dur: 0.04, gain: 0.14 * v }); }); }, this); });
    GA.register('davinci_slosh', function (v) { this.noise({ filter: 'lowpass', freq: 520, freqEnd: 1300, dur: 0.34, gain: 0.22 * v }); this.later(170, function () { this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 500, dur: 0.3, gain: 0.13 * v }); }); });
    GA.register('davinci_ratchet', function (v) { for (var i = 0; i < 5; i++) this.later(i * 80, function () { this.tone({ type: 'square', freq: 320, freqEnd: 180, dur: 0.03, gain: 0.07 * v }); }); });
    GA.register('davinci_bow', function (v) {
      this.tone({ type: 'sawtooth', freq: 150, freqEnd: 42, dur: 0.6, gain: 0.16 * v }); this.tone({ type: 'sine', freq: 72, freqEnd: 34, dur: 0.5, gain: 0.34 * v }); this.noise({ filter: 'lowpass', freq: 1600, freqEnd: 300, dur: 0.24, gain: 0.4 * v });
      this.later(120, function () { this.noise({ filter: 'bandpass', freq: 700, freqEnd: 2400, dur: 1.0, gain: 0.2 * v }); });
    });
    GA.register('davinci_bonk', function (v) { this.tone({ type: 'triangle', freq: 330, freqEnd: 150, dur: 0.16, gain: 0.2 * v }); this.noise({ filter: 'lowpass', freq: 500, dur: 0.12, gain: 0.26 * v }); });
    GA.register('davinci_scratch', function (v) { for (var i = 0; i < 4; i++) this.later(i * 55, function () { this.noise({ filter: 'highpass', freq: 3200, dur: 0.04, gain: 0.07 * v }); }); });
    GA.register('davinci_page', function (v) { this.noise({ filter: 'highpass', freq: 1800, freqEnd: 4200, dur: 0.12, gain: 0.08 * v }); });
    GA.register('davinci_wingbeat', function (v) { this.noise({ filter: 'lowpass', freq: 420, freqEnd: 110, dur: 0.9, gain: 0.4 * v }); this.tone({ type: 'sine', freq: 62, freqEnd: 32, dur: 0.7, gain: 0.2 * v }); });
    GA.register('davinci_gust', function (v) { this.noise({ filter: 'bandpass', freq: 1100, freqEnd: 260, dur: 0.8, gain: 0.32 * v }); });
    GA.register('davinci_chime', function (v) { [784, 988, 1319].forEach(function (f, i) { this.later(i * 60, function () { this.tone({ type: 'triangle', freq: f, dur: 0.4, gain: 0.08 * v }); }); }, this); });
    GA.register('davinci_tiles', function (v) { for (var i = 0; i < 9; i++) this.later(i * 70, function () { this.tone({ type: 'triangle', freq: 900 + Math.random() * 700, freqEnd: 500, dur: 0.05, gain: 0.08 * v }); this.noise({ filter: 'bandpass', freq: 2000, dur: 0.05, gain: 0.1 * v }); }); });
    GA.register('davinci_flutter', function (v) { for (var i = 0; i < 8; i++) this.later(i * 60, function () { this.noise({ filter: 'bandpass', freq: 900 + i * 60, dur: 0.05, gain: 0.16 * v }); }); });
    GA.register('davinci_canvas', function (v) { [0, 110, 240].forEach(function (ms, i) { this.later(ms, function () { this.noise({ filter: 'lowpass', freq: 1000, freqEnd: 260, dur: 0.14, gain: (0.34 - i * 0.07) * v }); }); }, this); });
    GA.register('davinci_bells', function (v) {
      [[0, 392], [420, 494], [840, 587], [1260, 784], [1900, 392]].forEach(function (b) {
        this.later(b[0], function () { this.tone({ type: 'sine', freq: b[1], dur: 1.7, gain: 0.10 * v }); this.tone({ type: 'sine', freq: b[1] * 2.76, dur: 0.8, gain: 0.03 * v }); this.tone({ type: 'triangle', freq: b[1] * 0.5, dur: 1.9, gain: 0.05 * v }); });
      }, this);
    });
  }

  // ==== arrival and picture ====
  // (short, plain placeholders: a page with a wing on it)
  var Intro = global.AreaIntro;
  if (Intro && Intro.register) {
    Intro.register('ss_davinci', {
      name: "Leonardo's Skyworks",
      tagline: 'Fly the wing, ride the screws, be the bolt -- and run up the back of the great bird.',
      accent: '#ffb020',
      cues: [[0.4, 'davinci_scratch', 0.8], [1.6, 'davinci_canvas', 0.8], [3.2, 'davinci_bells', 0.6]],
      shakes: [], tagY: 640, tagAt: 3.0,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        ctx.fillStyle = PARCH; ctx.fillRect(0, 0, 1600, 900);
        ctx.strokeStyle = INK; ctx.lineWidth = 6; ctx.lineJoin = 'round';
        var pts = [[300, 520], [700, 330], [1250, 420], [1140, 560], [960, 540], [800, 640], [640, 570], [440, 640], [300, 520]];
        var n = Math.min(pts.length, 1 + Math.floor(t * 4));
        ctx.beginPath();
        for (var i = 0; i < n; i++) ctx[i ? 'lineTo' : 'moveTo'](pts[i][0], pts[i][1] + Math.sin(t * 3) * (i > 1 && t > 2.4 ? 20 : 0));
        ctx.stroke();
      },
      title: function (ctx, t, d, run) {
        ctx.globalAlpha = run.alpha;
        ctx.fillStyle = SEPIA; ctx.font = 'italic bold 92px Georgia, serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText((run.info && run.info.name) || "Leonardo's Skyworks", 800, 190);
        ctx.globalAlpha = 1; ctx.textAlign = 'left';
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('ss_davinci', {
      sky: { top: '#2f86dc', horizon: '#ffe6b4', sun: [-0.46, 0.55, 0.62], clouds: 0.42, tint: '#fff0cc' },
      camera: [[30, 20, 40], [0, 8, -4], 50],
      build: function (parts, k) {
        k.box([0, -1, 0], [60, 2, 40], TIMBER_L, { st: 1 });
        k.box([0, 12, -12], [40, 26, 1], PARCH);
        k.box([-6, 13, -11], [22, 1, 10], CANVAS);
        k.player(2, 4, 0.4, { anim: 'run', time: 0.3 });
      }
    });
  }
})(window);
