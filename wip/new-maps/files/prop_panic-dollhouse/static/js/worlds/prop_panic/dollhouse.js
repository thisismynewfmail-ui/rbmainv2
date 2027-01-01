/* The Doll's House (Prop Panic): its painted things, its moving scenery, its
   twist's client half, its arrival scene and its world-page picture
   (app/game/maps/events/prop_panic/dollhouse.py builds the place;
   app/game/worlds/area_rules/prop_panic/dollhouse.py has the hand's rules).

   Rigs (all drawn, none solid):
     dh_little     the Little One, as big as a hill: looks about, swoops a toy
                   aeroplane, kicks a toe when somebody tickles it, leans in
                   over the house at playtime
     dh_cat        the nursery cat, along the skirting behind the house, with
                   a stop to put one eye to a back window
     dh_paw        the other cat's paw, under the nursery door
     dh_train      the train that goes all the way round the world
     dh_window     curtains, sunbeams, the weather outside
     dh_mobile     planets turning on their threads over the garden
     dh_bubbles    somebody has left the bubble machine on
     dh_waltz      two dolls on a musical box
     dh_doll       a doll who is always in another chair
     dh_tinies     who is in the doll's house in the doll's house
     dh_top        the humming top    dh_mouse  the wind-up mouse
     dh_plush      the tea party's guests, nodding off
     dh_marbles    the marble run     dh_dominoes  the domino run, on the books
     dh_dust       dust bunnies       dh_eyes   something shy in a slipper
     dh_band       tin soldiers on the bandstand
     dh_nurse      the dolls' hospital's nurse
     dh_ducks      wooden ducks on the mirror
     dh_clocks     hands for the clocks that are watches
     dh_drip       the tap under the floor, the lights in the crawlways
     dh_bowl       a goldfish, enormous, on the chest of drawers
     dh_jack       a jack-in-the-box with a temper */
(function (global) {
  'use strict';
  var NAME = "The Doll's House", ACCENT = '#e8779c', TAU = Math.PI * 2;
  var INK = '#3a3444', WHITE = '#fdfaf2', CREAM = '#fbf0d6', RED = '#e8402a', BLUE = '#2a72dc', YELLOW = '#ffcf2e',
      GREEN = '#45b04c', ORANGE = '#ff8a2a', PURPLE = '#8a5ad0', GOLD = '#e8b83a', PINK = '#f8a8c2', SKIN = '#f2dfbf';
  var TOYS = [RED, BLUE, YELLOW, GREEN, ORANGE, PURPLE];

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    var dot = function (c, x, y, r, col) { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
    var oval = function (c, x, y, w, h, col, a) { c.fillStyle = col; c.beginPath(); c.ellipse(x, y, w, h, a || 0, 0, TAU); c.fill(); };
    var line = function (c, pts, col, w) {
      c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath();
      pts.forEach(function (p, i) { if (i) c.lineTo(p[0], p[1]); else c.moveTo(p[0], p[1]); });
      c.stroke();
    };
    var words = function (c, text, x, y, size, col, font) {
      c.fillStyle = col; c.font = 'bold ' + size + 'px ' + (font || 'Verdana, sans-serif'); c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(text, x, y);
    };
    var rnd = function (seed) { return function () { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }; };

    // a floorboard: its grain, a nail at either end, the shadow down its edge
    paint('dh_board', function (c) {
      var r = rnd(77);
      for (var i = 0; i < 16; i++) {
        var y = 6 + i * 7.6;
        c.strokeStyle = i % 3 ? 'rgba(120,70,20,0.13)' : 'rgba(255,240,200,0.2)'; c.lineWidth = 1 + r() * 2;
        c.beginPath(); c.moveTo(0, y); c.bezierCurveTo(40, y + r() * 8 - 4, 90, y + r() * 8 - 4, 128, y); c.stroke();
      }
      c.fillStyle = 'rgba(90,50,20,0.35)';
      [[5, 28], [5, 100], [123, 28], [123, 100]].forEach(function (p) { c.beginPath(); c.ellipse(p[0], p[1], 1.4, 5, 0, 0, TAU); c.fill(); });
      c.fillStyle = 'rgba(90,50,20,0.28)'; c.fillRect(0, 125, 128, 3); c.fillRect(126.6, 0, 1.4, 128);
    });
    // ---- the papers on the walls
    paint('dh_cherry', function (c) {
      [[34, 40], [98, 104]].forEach(function (p) {
        line(c, [[p[0] - 9, p[1] + 10], [p[0] + 2, p[1] - 16], [p[0] + 11, p[1] + 8]], '#3a9a5a', 3);
        dot(c, p[0] - 9, p[1] + 14, 9, '#e8405a'); dot(c, p[0] + 11, p[1] + 12, 9, '#e8405a');
        dot(c, p[0] - 12, p[1] + 11, 2.6, '#ffd0d8'); dot(c, p[0] + 8, p[1] + 9, 2.6, '#ffd0d8');
        oval(c, p[0] + 10, p[1] - 16, 9, 4, '#4ab86a', -0.4);
      });
      dot(c, 98, 34, 3, '#ffffff'); dot(c, 34, 100, 3, '#ffffff');
    });
    paint('dh_damask', function (c) {
      c.fillStyle = 'rgba(160,230,220,0.34)';
      [[64, 64, 1], [0, 0, 0.8], [128, 0, 0.8], [0, 128, 0.8], [128, 128, 0.8]].forEach(function (p) {
        for (var k = 0; k < 4; k++) {
          c.save(); c.translate(p[0], p[1]); c.rotate(k * Math.PI / 2); c.scale(p[2], p[2]);
          c.beginPath(); c.moveTo(0, -6); c.bezierCurveTo(-20, -20, -10, -40, 0, -50); c.bezierCurveTo(10, -40, 20, -20, 0, -6); c.fill(); c.restore();
        }
        c.beginPath(); c.arc(p[0], p[1], 7, 0, TAU); c.fill();
      });
    });
    paint('dh_fleur', function (c) {
      [[32, 34], [96, 98]].forEach(function (p) {
        c.save(); c.translate(p[0], p[1]);
        oval(c, 0, -8, 5, 13, '#e8b83a'); oval(c, -10, -3, 4.4, 10, '#e8b83a', -0.6); oval(c, 10, -3, 4.4, 10, '#e8b83a', 0.6);
        c.fillStyle = '#e8b83a'; c.fillRect(-11, 5, 22, 4); oval(c, 0, 13, 3, 7, '#e8b83a'); c.restore();
      });
      [[96, 34], [32, 98]].forEach(function (p) { dot(c, p[0], p[1], 4, '#ffffff'); });
    });
    paint('dh_cloud', function (c) {
      [[36, 40, 1], [96, 92, 0.8]].forEach(function (p) {
        c.fillStyle = '#ffffff';
        [[-16, 4, 11], [0, -3, 15], [16, 4, 11], [0, 7, 12]].forEach(function (q) { dot(c, p[0] + q[0] * p[2], p[1] + q[1] * p[2], q[2] * p[2], '#ffffff'); });
      });
      dot(c, 100, 26, 3, '#fff3a8'); dot(c, 24, 100, 3, '#fff3a8');
    });
    paint('dh_bow', function (c) {
      c.fillStyle = 'rgba(255,255,255,0.35)'; for (var i = 0; i < 4; i++) c.fillRect(i * 32 + 4, 0, 8, 128);
      [[56, 36], [120, 100], [-8, 100]].forEach(function (p) {
        c.fillStyle = '#f07a92';
        c.beginPath(); c.moveTo(p[0], p[1]); c.lineTo(p[0] - 16, p[1] - 10); c.lineTo(p[0] - 16, p[1] + 10); c.closePath(); c.fill();
        c.beginPath(); c.moveTo(p[0], p[1]); c.lineTo(p[0] + 16, p[1] - 10); c.lineTo(p[0] + 16, p[1] + 10); c.closePath(); c.fill();
        dot(c, p[0], p[1], 5, '#d85a76');
        line(c, [[p[0], p[1]], [p[0] - 8, p[1] + 20]], '#f07a92', 4); line(c, [[p[0], p[1]], [p[0] + 8, p[1] + 20]], '#f07a92', 4);
      });
    });
    paint('dh_seahorse', function (c) {
      c.strokeStyle = 'rgba(255,255,255,0.9)'; c.lineWidth = 4;
      for (var i = 0; i <= 4; i++) { c.beginPath(); c.moveTo(i * 32, 0); c.lineTo(i * 32, 128); c.moveTo(0, i * 32); c.lineTo(128, i * 32); c.stroke(); }
      [[48, 48], [112, 112]].forEach(function (p) {                 // a scallop shell
        c.fillStyle = '#ff8aa8'; c.beginPath(); c.moveTo(p[0], p[1] + 10); c.arc(p[0], p[1] - 1, 12, Math.PI * 0.95, Math.PI * 0.05); c.closePath(); c.fill();
        for (var k = -2; k <= 2; k++) line(c, [[p[0], p[1] + 9], [p[0] + k * 4.6, p[1] - 8]], '#ffd6e0', 1.6);
      });
      dot(c, 80, 16, 4, '#bfeaff'); dot(c, 16, 80, 5, '#bfeaff');
    });
    paint('dh_ward', function (c) {
      c.strokeStyle = 'rgba(120,200,170,0.5)'; c.lineWidth = 3;
      for (var i = 0; i <= 3; i++) { c.beginPath(); c.moveTo(i * 42.7, 0); c.lineTo(i * 42.7, 128); c.moveTo(0, i * 42.7); c.lineTo(128, i * 42.7); c.stroke(); }
      c.fillStyle = '#e8405a'; c.fillRect(58, 50, 12, 28); c.fillRect(50, 58, 28, 12);
    });
    // ---- floors
    paint('dh_check', function (c) {
      c.fillStyle = '#4fb894'; c.fillRect(0, 0, 64, 64); c.fillRect(64, 64, 64, 64);
      c.fillStyle = 'rgba(255,255,255,0.5)'; c.fillRect(6, 6, 20, 5); c.fillRect(70, 70, 20, 5);
    });
    paint('dh_dominofloor', function (c) {
      c.fillStyle = '#3a3050'; c.fillRect(2, 2, 60, 124);
      c.fillStyle = '#fbf6ea'; c.fillRect(66, 2, 60, 124);
      var pip = function (x, y, col) { dot(c, x, y, 6, col); };
      [[16, 16], [48, 48], [32, 32], [16, 80], [48, 80], [16, 112], [48, 112]].forEach(function (p) { pip(p[0], p[1], '#fbf6ea'); });
      [[80, 16], [112, 48], [96, 96]].forEach(function (p) { pip(p[0], p[1], '#3a3050'); });
      c.fillStyle = '#e8b83a'; c.fillRect(6, 62, 52, 3); c.fillRect(70, 62, 52, 3);
    });
    paint('dh_stampfloor', function (c) {
      var cols = ['#e8604a', '#4a8ad8', '#4ab06a', '#d8a83a', '#a86ac8', '#e88ab0'];
      for (var i = 0; i < 9; i++) {
        var x = (i % 3) * 43, y = Math.floor(i / 3) * 43;
        c.fillStyle = '#fdf6e4'; c.fillRect(x + 1, y + 1, 41, 41);
        c.fillStyle = cols[(i * 4 + 1) % 6]; c.fillRect(x + 6, y + 6, 31, 31);
        oval(c, x + 21, y + 24, 8, 10, 'rgba(255,255,255,0.75)');
      }
    });
    // ---- the ancestors: postage stamps
    var stamp = function (name, bg, value, draw) {
      paint(name, function (c) {
        c.fillStyle = '#fdf6e4'; c.fillRect(0, 0, 128, 128);
        c.fillStyle = bg; c.fillRect(12, 12, 104, 104);
        for (var i = 0; i < 9; i++) [[i * 16, 0], [i * 16, 128], [0, i * 16], [128, i * 16]].forEach(function (p) { dot(c, p[0], p[1], 4.6, 'rgba(120,90,60,0.8)'); });
        c.strokeStyle = 'rgba(255,255,255,0.8)'; c.lineWidth = 2.5; c.strokeRect(17, 17, 94, 94);
        draw(c); words(c, value, 98, 28, 15, '#ffffff', 'Georgia');
      });
    };
    stamp('dh_stamp1', '#b8405a', '1d', function (c) {              // Her Majesty, who is a bear
      oval(c, 60, 104, 34, 26, '#fbe4c0'); oval(c, 60, 66, 24, 23, '#fbe4c0'); dot(c, 42, 46, 9, '#fbe4c0'); dot(c, 78, 46, 9, '#fbe4c0');
      oval(c, 60, 74, 11, 8, '#e0b888'); dot(c, 60, 71, 3.4, '#5a3020'); dot(c, 51, 62, 3, '#5a3020'); dot(c, 69, 62, 3, '#5a3020');
      c.fillStyle = '#ffd84a'; c.beginPath(); c.moveTo(42, 42); c.lineTo(40, 22); c.lineTo(51, 33); c.lineTo(60, 18); c.lineTo(69, 33); c.lineTo(80, 22); c.lineTo(78, 42); c.closePath(); c.fill();
    });
    stamp('dh_stamp2', '#3a7ac0', '2d', function (c) {              // Uncle, who was in the Express
      c.fillStyle = '#a8e0a0'; c.beginPath(); c.moveTo(22, 96); c.quadraticCurveTo(30, 80, 60, 84); c.lineTo(96, 84); c.quadraticCurveTo(110, 72, 104, 56); c.lineTo(96, 58);
      c.quadraticCurveTo(98, 74, 84, 76); c.lineTo(40, 96); c.closePath(); c.fill();
      dot(c, 56, 64, 24, '#ffd0a0'); dot(c, 56, 64, 16, '#f0a868'); dot(c, 56, 64, 8, '#ffd0a0');
      line(c, [[100, 58], [96, 40]], '#a8e0a0', 4); line(c, [[104, 56], [108, 40]], '#a8e0a0', 4); dot(c, 96, 40, 3.4, INK); dot(c, 108, 40, 3.4, INK);
      words(c, 'EXPRESS', 58, 106, 13, '#ffffff', 'Georgia');
    });
    stamp('dh_stamp3', '#2f8c74', '3d', function (c) {              // the family yacht (a walnut)
      c.fillStyle = '#cfeee4'; c.fillRect(19, 86, 90, 23);
      c.fillStyle = '#b8783c'; c.beginPath(); c.moveTo(30, 78); c.quadraticCurveTo(62, 104, 96, 78); c.closePath(); c.fill();
      line(c, [[62, 78], [62, 30]], '#5a3a20', 4);
      c.fillStyle = '#ffffff'; c.beginPath(); c.moveTo(66, 32); c.lineTo(94, 70); c.lineTo(66, 70); c.closePath(); c.fill();
      c.fillStyle = '#ffd84a'; c.beginPath(); c.moveTo(58, 40); c.lineTo(36, 70); c.lineTo(58, 70); c.closePath(); c.fill();
      for (var i = 0; i < 4; i++) { c.strokeStyle = '#2f8c74'; c.lineWidth = 2; c.beginPath(); c.arc(32 + i * 21, 96, 8, Math.PI, 0); c.stroke(); }
    });
    stamp('dh_stamp4', '#7a4ab0', '4d', function (c) {              // Great-aunt: a cat, a pearl, an opinion
      oval(c, 60, 108, 32, 26, '#3a3444'); oval(c, 60, 66, 25, 22, '#4a4458');
      c.fillStyle = '#4a4458'; c.beginPath(); c.moveTo(36, 60); c.lineTo(38, 30); c.lineTo(56, 48); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(84, 60); c.lineTo(82, 30); c.lineTo(64, 48); c.closePath(); c.fill();
      oval(c, 50, 64, 5, 6, '#ffd84a'); oval(c, 70, 64, 5, 6, '#ffd84a'); c.fillStyle = INK; c.fillRect(49, 59, 2.4, 10); c.fillRect(69, 59, 2.4, 10);
      c.strokeStyle = '#ffd84a'; c.lineWidth = 2; c.beginPath(); c.arc(70, 64, 9, 0, TAU); c.stroke(); line(c, [[78, 68], [84, 96]], '#ffd84a', 1.6);
      for (var i = 0; i < 6; i++) dot(c, 44 + i * 6.4, 88 + Math.sin(i / 5 * Math.PI) * 6, 3.4, '#fdf6e4');
    });
    // ---- small prints
    paint('dh_thimble', function (c) {
      for (var y = 0; y < 8; y++) for (var x = 0; x < 16; x++) dot(c, x * 8 + (y % 2) * 4, 8 + y * 16, 2.6, 'rgba(60,70,90,0.4)');
      c.fillStyle = '#e8b83a'; c.fillRect(0, 116, 128, 12);
    });
    paint('dh_match', function (c) {
      c.fillStyle = '#ffd84a'; c.fillRect(0, 0, 128, 128); c.fillStyle = '#c8303a'; c.fillRect(6, 10, 116, 108); c.fillStyle = '#ffd84a'; c.fillRect(11, 16, 106, 96);
      words(c, 'LUCKY', 64, 36, 25, '#c8303a'); words(c, 'MOUSE', 64, 64, 27, INK); words(c, 'MATCHES', 64, 94, 20, '#c8303a');
    });
    paint('dh_keys', function (c) {
      c.fillStyle = '#fffdf6'; c.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 14; i++) { c.fillStyle = 'rgba(0,0,0,0.35)'; c.fillRect(i * 9.14, 0, 1.4, 128); }
      c.fillStyle = INK; [0, 1, 3, 4, 5, 7, 8, 10, 11, 12].forEach(function (i) { c.fillRect(i * 9.14 + 6.4, 0, 5.4, 78); });
    });
    paint('dh_wrapper', function (c) {
      c.fillStyle = 'rgba(30,24,40,0.82)';
      [10, 104].forEach(function (y) {
        c.beginPath(); c.moveTo(0, y); for (var x = 0; x <= 128; x += 4) c.lineTo(x, y + Math.sin(x / 128 * TAU * 4) * 3); c.lineTo(128, y + 10);
        for (x = 128; x >= 0; x -= 4) c.lineTo(x, y + 10 + Math.sin(x / 128 * TAU * 4) * 3); c.closePath(); c.fill();
      });
      oval(c, 32, 64, 26, 32, 'rgba(30,24,40,0.82)'); oval(c, 96, 64, 26, 32, 'rgba(30,24,40,0.82)');
      // (a drawing wrapped round a cylinder comes out back to front)
      c.save(); c.translate(128, 0); c.scale(-1, 1);
      words(c, 'WAX', 32, 58, 17, '#ffffff'); words(c, 'TREE', 32, 74, 13, '#ffffff'); words(c, 'WAX', 96, 58, 17, '#ffffff'); words(c, 'TREE', 96, 74, 13, '#ffffff');
      c.restore();
    });
    paint('dh_star', function (c) {
      c.fillStyle = '#ffffff'; c.beginPath();
      for (var i = 0; i < 10; i++) { var a = i * Math.PI / 5 - Math.PI / 2, r = i % 2 ? 22 : 50; c[i ? 'lineTo' : 'moveTo'](64 + Math.cos(a) * r, 66 + Math.sin(a) * r); }
      c.closePath(); c.fill();
    });
    paint('dh_pips', function (c) {
      c.strokeStyle = 'rgba(0,0,0,0.12)'; c.lineWidth = 6; c.strokeRect(3, 3, 122, 122);
      [[34, 34], [94, 34], [64, 64], [34, 94], [94, 94]].forEach(function (p) { dot(c, p[0], p[1], 12, p[0] === 64 ? RED : INK); });
    });
    paint('dh_domino', function (c) {
      c.fillStyle = '#3a3050'; c.fillRect(0, 0, 128, 128); c.fillStyle = '#e8b83a'; c.fillRect(10, 62, 108, 4);
      [[30, 14], [98, 14], [64, 31], [30, 48], [98, 48], [30, 82], [98, 82], [30, 112], [98, 112]].forEach(function (p) { oval(c, p[0], p[1], 11, 6, '#fbf6ea'); });
    });
    paint('dh_queen', function (c) {                               // the Queen of Buttons
      c.fillStyle = '#fffdf6'; c.fillRect(0, 0, 128, 128); c.strokeStyle = '#c8303a'; c.lineWidth = 3; c.strokeRect(9, 7, 110, 114);
      words(c, 'Q', 24, 21, 20, '#c8303a', 'Georgia'); words(c, 'Q', 104, 108, 20, '#c8303a', 'Georgia');
      oval(c, 64, 92, 30, 22, '#e8405a'); oval(c, 64, 52, 17, 15, '#f2dfbf'); oval(c, 64, 42, 22, 11, '#a85a2a');
      c.fillStyle = '#ffd84a'; c.beginPath(); c.moveTo(46, 36); c.lineTo(48, 20); c.lineTo(58, 29); c.lineTo(64, 16); c.lineTo(70, 29); c.lineTo(80, 20); c.lineTo(82, 36); c.closePath(); c.fill();
      dot(c, 64, 88, 13, '#ffd84a'); [[60, 84], [68, 84], [60, 92], [68, 92]].forEach(function (p) { dot(c, p[0], p[1], 2.2, '#8a5a1a'); });
    });
    paint('dh_dapple', function (c) {
      var r = rnd(9); for (var i = 0; i < 26; i++) oval(c, r() * 128, r() * 128, 5 + r() * 6, 4 + r() * 5, 'rgba(150,150,170,0.5)', r());
    });
    paint('dh_button', function (c) {
      c.strokeStyle = 'rgba(0,0,0,0.22)'; c.lineWidth = 6; c.beginPath(); c.arc(64, 64, 44, 0, TAU); c.stroke();
      [[50, 50], [78, 50], [50, 78], [78, 78]].forEach(function (p) { dot(c, p[0], p[1], 8, 'rgba(60,40,30,0.8)'); });
    });
    // building-block letters: a border and a letter, white on whatever the block is
    'abcdefghiklmnoprstuwy'.split('').forEach(function (l) {
      paint('dh_' + l, function (c) {
        c.strokeStyle = 'rgba(255,255,255,0.92)'; c.lineWidth = 7; c.strokeRect(9, 9, 110, 110);
        c.lineWidth = 10; c.strokeStyle = 'rgba(40,30,50,0.35)'; c.font = 'bold 92px Verdana, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.strokeText(l.toUpperCase(), 64, 69); c.fillStyle = '#ffffff'; c.fillText(l.toUpperCase(), 64, 69);
      });
    });
    paint('dh_watch', function (c) {
      c.fillStyle = '#fffdf6'; c.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 60; i++) { var a = i * TAU / 60, r = i % 5 ? 56 : 51; line(c, [[64 + Math.sin(a) * r, 64 - Math.cos(a) * r], [64 + Math.sin(a) * 60, 64 - Math.cos(a) * 60]], INK, i % 5 ? 1.2 : 3); }
      for (i = 1; i <= 12; i++) { a = i * TAU / 12; words(c, String(i), 64 + Math.sin(a) * 41, 65 - Math.cos(a) * 41, 14, INK, 'Georgia'); }
      words(c, 'WATER', 64, 82, 7, '#8a2a3a'); words(c, 'RESENTFUL', 64, 90, 7, '#8a2a3a');
    });
    paint('dh_scallop', function (c) {
      c.lineWidth = 3;
      for (var y = 0; y < 4; y++) for (var x = -1; x < 5; x++) {
        c.fillStyle = (x + y) % 2 ? 'rgba(255,255,255,0.16)' : 'rgba(40,40,120,0.10)'; c.strokeStyle = 'rgba(40,40,110,0.4)';
        c.beginPath(); c.arc(x * 32 + (y % 2) * 16 + 16, y * 32, 16, 0, Math.PI); c.fill(); c.stroke();
      }
    });
    // ---- inside the lid: what Gramps wrote, and what somebody added in crayon
    var lid = function (name, draw) {
      paint(name, function (c) {
        for (var i = 0; i < 9; i++) line(c, [[0, 8 + i * 15], [128, 10 + i * 15]], 'rgba(150,100,50,0.16)', 2);
        draw(c);
      });
    };
    lid('dh_lid1', function (c) {
      line(c, [[24, 100], [24, 56], [50, 30], [76, 56], [76, 100], [24, 100]], '#e8402a', 4); line(c, [[24, 56], [76, 56]], '#e8402a', 4);
      line(c, [[44, 100], [44, 78], [56, 78], [56, 100]], '#2a72dc', 4); c.strokeStyle = '#ffb82e'; c.lineWidth = 4; c.beginPath(); c.arc(104, 28, 11, 0, TAU); c.stroke();
      for (var i = 0; i < 8; i++) { var a = i * TAU / 8; line(c, [[104 + Math.cos(a) * 15, 28 + Math.sin(a) * 15], [104 + Math.cos(a) * 22, 28 + Math.sin(a) * 22]], '#ffb82e', 3); }
      line(c, [[4, 110], [20, 104], [40, 112], [60, 104], [84, 112], [124, 105]], '#45b04c', 5);
      c.beginPath(); c.strokeStyle = '#8a5ad0'; c.lineWidth = 4; c.arc(98, 76, 8, 0, TAU); c.stroke(); line(c, [[98, 84], [98, 104], [90, 116]], '#8a5ad0', 4); line(c, [[98, 104], [106, 116]], '#8a5ad0', 4); line(c, [[86, 92], [110, 92]], '#8a5ad0', 4);
    });
    lid('dh_lid2', function (c) {
      words(c, 'For the', 64, 24, 20, '#5a3a24', '"Comic Sans MS", cursive'); words(c, 'Little One', 64, 50, 24, '#5a3a24', '"Comic Sans MS", cursive');
      words(c, 'Mind the lid.', 64, 80, 17, '#5a3a24', '"Comic Sans MS", cursive'); words(c, 'Christmas 1951', 64, 106, 14, '#7a5a3a', '"Comic Sans MS", cursive');
    });
    lid('dh_lid3', function (c) {
      words(c, 'love, Gramps', 60, 26, 17, '#5a3a24', '"Comic Sans MS", cursive');
      c.fillStyle = '#e8405a'; c.beginPath(); c.moveTo(64, 74); c.bezierCurveTo(40, 56, 46, 38, 64, 50); c.bezierCurveTo(82, 38, 88, 56, 64, 74); c.fill();
      line(c, [[12, 96], [30, 86], [44, 102], [60, 84], [78, 104], [94, 86], [116, 100]], '#ff8a2a', 5); line(c, [[14, 110], [48, 118], [90, 108], [118, 116]], '#2a72dc', 5);
    });
    lid('dh_lid4', function (c) {                                // gold stars, for being good (two of them are stuck on twice)
      [[28, 30, '#ffcf2e'], [70, 22, '#ffcf2e'], [104, 44, '#45b04c'], [38, 74, '#e8402a'], [44, 78, '#ffcf2e'], [90, 86, '#2a72dc']].forEach(function (s) {
        c.fillStyle = s[2]; c.beginPath();
        for (var i = 0; i < 10; i++) { var a = i * Math.PI / 5 - Math.PI / 2, r = i % 2 ? 6 : 14; c[i ? 'lineTo' : 'moveTo'](s[0] + Math.cos(a) * r, s[1] + Math.sin(a) * r); }
        c.closePath(); c.fill();
      });
      words(c, 'GOOD GIRL', 64, 114, 13, '#7a5a3a'); line(c, [[24, 114], [104, 114]], '#e8402a', 3);
    });
    // ---- the nursery's frieze: ducks and elephants, all going the same way
    paint('dh_frieze', function (c) {
      c.fillStyle = '#fff6dc'; c.fillRect(0, 0, 128, 128); c.fillStyle = '#f8a8c2'; c.fillRect(0, 0, 128, 12); c.fillStyle = '#5fc8a4'; c.fillRect(0, 110, 128, 18);
      c.fillStyle = '#8ab4e0'; c.fillRect(8, 52, 40, 38); c.fillRect(42, 44, 20, 28); c.fillRect(58, 58, 7, 38); c.fillRect(10, 88, 9, 22); c.fillRect(36, 88, 9, 22);
      c.fillStyle = '#6a98cc'; c.fillRect(40, 48, 10, 20); c.fillStyle = INK; c.fillRect(54, 54, 3, 5);
      c.fillStyle = '#ffcf2e'; c.fillRect(78, 76, 28, 22); c.fillRect(98, 58, 16, 20); c.fillRect(74, 72, 8, 10); c.fillStyle = '#ff8a2a'; c.fillRect(114, 66, 9, 6); c.fillRect(84, 98, 4, 12); c.fillRect(96, 98, 4, 12);
      c.fillStyle = INK; c.fillRect(106, 63, 3, 5);
      [[70, 28], [96, 34], [24, 30]].forEach(function (p) { dot(c, p[0], p[1], 5, '#ffffff'); dot(c, p[0] + 6, p[1] + 1, 4, '#ffffff'); });
    });
    // ---- the ward
    paint('dh_plaster', function (c) {
      c.fillStyle = '#ffe6cc'; c.fillRect(30, 36, 68, 56);
      for (var y = 0; y < 12; y++) for (var x = 0; x < 9; x++) if (y < 3 || y > 8) dot(c, 12 + x * 13, 6 + y * 10.6, 2.2, 'rgba(150,90,50,0.6)');
    });
    paint('dh_chart', function (c) {
      c.fillStyle = '#fffdf6'; c.fillRect(0, 0, 128, 128); c.strokeStyle = '#cfe0ea'; c.lineWidth = 1.5;
      for (var i = 0; i < 9; i++) { c.beginPath(); c.moveTo(0, i * 16); c.lineTo(128, i * 16); c.moveTo(i * 16, 0); c.lineTo(i * 16, 128); c.stroke(); }
      line(c, [[6, 84], [24, 62], [40, 78], [58, 30], [74, 90], [92, 58], [122, 104]], '#e8405a', 5);
    });
    paint('dh_xray', function (c) {
      c.fillStyle = '#12202e'; c.fillRect(0, 0, 128, 128); c.globalAlpha = 0.5;
      oval(c, 64, 40, 26, 23, '#7ab8d8'); oval(c, 64, 92, 32, 32, '#7ab8d8'); dot(c, 42, 20, 9, '#7ab8d8'); dot(c, 86, 20, 9, '#7ab8d8'); c.globalAlpha = 1;
      line(c, [[64, 62], [64, 112]], '#e8f8ff', 5); for (var i = 0; i < 4; i++) line(c, [[46, 72 + i * 9], [82, 72 + i * 9]], '#e8f8ff', 3);
      dot(c, 56, 98, 9, '#ffe88a'); [[53, 95], [59, 95], [53, 101], [59, 101]].forEach(function (p) { dot(c, p[0], p[1], 1.8, '#12202e'); });
      words(c, 'SWALLOWED: 1', 64, 122, 11, '#ffe88a');
    });
    paint('dh_frock', function (c) {
      c.fillStyle = 'rgba(255,255,255,0.95)'; [[34, 0], [84, 0], [6, 40], [112, 40], [10, 104], [108, 104]].forEach(function (p) { c.fillRect(p[0], p[1], 10, 10); });
      c.fillStyle = 'rgba(255,255,255,0.55)'; c.beginPath(); c.moveTo(44, 12); c.lineTo(84, 12); c.lineTo(78, 52); c.lineTo(114, 122); c.lineTo(14, 122); c.lineTo(50, 52); c.closePath(); c.fill();
      c.fillStyle = 'rgba(200,60,90,0.8)'; c.fillRect(48, 48, 32, 7); for (var i = 0; i < 5; i++) dot(c, 28 + i * 18, 112, 5, 'rgba(200,60,90,0.8)');
    });
    // ---- quilt squares
    paint('dh_patch1', function (c) { c.fillStyle = 'rgba(255,255,255,0.75)'; for (var y = 0; y < 4; y++) for (var x = 0; x < 4; x++) dot(c, 16 + x * 32, 16 + y * 32, 8, 'rgba(255,255,255,0.75)'); seam(c); });
    paint('dh_patch2', function (c) { c.fillStyle = 'rgba(255,255,255,0.5)'; for (var i = 0; i < 4; i++) c.fillRect(i * 32, 0, 14, 128); seam(c); });
    paint('dh_patch3', function (c) {
      [[36, 36], [92, 92], [92, 32], [34, 94]].forEach(function (p) { for (var k = 0; k < 5; k++) { var a = k * TAU / 5; dot(c, p[0] + Math.cos(a) * 10, p[1] + Math.sin(a) * 10, 7, 'rgba(255,255,255,0.85)'); } dot(c, p[0], p[1], 6, '#ffcf2e'); }); seam(c);
    });
    paint('dh_patch4', function (c) { c.fillStyle = 'rgba(255,255,255,0.38)'; for (var i = 0; i < 4; i++) { c.fillRect(i * 32, 0, 16, 128); c.fillRect(0, i * 32, 128, 16); } seam(c); });
    var seam = function (c) {
      c.strokeStyle = 'rgba(255,255,255,0.95)'; c.lineWidth = 3.5; c.setLineDash([9, 7]); c.strokeRect(6, 6, 116, 116); c.setLineDash([]);
    };
    // ---- outside
    var rule = function (name, bg, fg, first, metal) {
      paint(name, function (c) {
        c.fillStyle = bg; c.fillRect(0, 0, 128, 128);
        for (var i = 0; i <= 20; i++) { c.fillStyle = fg; c.fillRect(i * 6.4 - 0.7, 0, 1.4, i % 10 === 0 ? 52 : (i % 5 === 0 ? 38 : 24)); }
        words(c, String(first), 32, 88, 38, fg); words(c, String(first + 1), 96, 88, 38, fg);
        if (metal) { c.fillStyle = '#c8302a'; c.fillRect(0, 118, 128, 10); }
      });
    };
    rule('dh_ruler1', '#f6d488', '#5a3a1a', 1); rule('dh_ruler2', '#f6d488', '#5a3a1a', 3); rule('dh_ruler3', '#f6d488', '#5a3a1a', 5);
    rule('dh_tape1', '#ffd83a', '#2a2430', 11, true); rule('dh_tape2', '#ffd83a', '#2a2430', 13, true); rule('dh_tape3', '#ffd83a', '#2a2430', 15, true);
    paint('dh_clay', function (c) {                                // somebody's thumb
      c.strokeStyle = 'rgba(0,0,0,0.13)'; c.lineWidth = 2.4;
      [[36, 40], [94, 88]].forEach(function (p) { for (var i = 1; i < 6; i++) { c.beginPath(); c.ellipse(p[0], p[1], i * 3.6, i * 5, 0.4, 0, TAU); c.stroke(); } });
      c.strokeStyle = 'rgba(255,255,255,0.2)'; c.beginPath(); c.moveTo(0, 104); c.quadraticCurveTo(50, 92, 128, 112); c.stroke();
    });
    paint('dh_biscuit', function (c) {                             // a custard cream
      c.strokeStyle = 'rgba(150,90,30,0.65)'; c.lineWidth = 4; c.strokeRect(8, 8, 112, 112); c.strokeRect(20, 20, 88, 88);
      c.beginPath(); c.moveTo(64, 28); c.lineTo(100, 64); c.lineTo(64, 100); c.lineTo(28, 64); c.closePath(); c.stroke(); dot(c, 64, 64, 10, 'rgba(150,90,30,0.5)');
      [[32, 32], [96, 32], [32, 96], [96, 96]].forEach(function (p) { dot(c, p[0], p[1], 5, 'rgba(150,90,30,0.5)'); });
    });
    var crayon = function (c, pts, col, w) { line(c, pts, col, w || 5); };
    paint('dh_box1', function (c) {                                // GARIDJ, by the management
      crayon(c, [[10, 20], [30, 12], [26, 30], [18, 40]], '#2a72dc'); words(c, 'GARIDJ', 64, 34, 27, '#e8402a', '"Comic Sans MS", cursive');
      crayon(c, [[14, 96], [14, 78], [36, 78], [46, 64], [84, 64], [94, 78], [114, 80], [114, 96], [14, 96]], '#2a72dc');
      [[36, 98], [92, 98]].forEach(function (p) { c.strokeStyle = INK; c.lineWidth = 5; c.beginPath(); c.arc(p[0], p[1], 10, 0, TAU); c.stroke(); });
    });
    paint('dh_box2', function (c) {                                // us, and the sun with a hat on
      [[30, '#e8402a', 50], [62, '#2a72dc', 38], [92, '#8a5ad0', 60]].forEach(function (q) {
        c.strokeStyle = q[1]; c.lineWidth = 5; c.beginPath(); c.arc(q[0], q[2], 9, 0, TAU); c.stroke();
        crayon(c, [[q[0], q[2] + 9], [q[0], 96], [q[0] - 9, 116]], q[1]); crayon(c, [[q[0], 96], [q[0] + 9, 116]], q[1]); crayon(c, [[q[0] - 13, q[2] + 24], [q[0] + 13, q[2] + 20]], q[1]);
      });
      c.strokeStyle = '#ffb82e'; c.lineWidth = 5; c.beginPath(); c.arc(112, 18, 10, 0, TAU); c.stroke(); crayon(c, [[2, 120], [126, 118]], '#45b04c', 6);
    });
    paint('dh_box3', function (c) {
      words(c, "LITTLE", 64, 26, 24, '#8a3a2a'); words(c, "STOMPERS", 64, 50, 19, '#8a3a2a'); c.strokeStyle = '#8a3a2a'; c.lineWidth = 3; c.strokeRect(8, 8, 112, 58);
      words(c, 'SIZE 5 (WIDE)', 64, 84, 13, INK); for (var i = 0; i < 22; i++) { c.fillStyle = INK; c.fillRect(26 + i * 3.5, 96, i % 3 ? 1.4 : 2.4, 22); }
    });
    paint('dh_colour', function (c) {                              // a page to colour in; somebody got as far as the roof
      c.fillStyle = '#fffdf6'; c.fillRect(0, 0, 128, 128);
      c.fillStyle = '#ff9a8a'; c.beginPath(); c.moveTo(30, 58); c.lineTo(64, 26); c.lineTo(98, 58); c.closePath(); c.fill();
      for (var i = 0; i < 8; i++) crayon(c, [[92 + i * 2, 36 + i * 5], [116 - i, 30 + i * 6]], 'rgba(232,64,42,0.6)', 4);
      line(c, [[30, 58], [64, 26], [98, 58], [30, 58]], INK, 3); line(c, [[36, 58], [36, 104], [92, 104], [92, 58]], INK, 3); line(c, [[56, 104], [56, 80], [72, 80], [72, 104]], INK, 3);
      c.strokeStyle = INK; c.lineWidth = 3; c.strokeRect(42, 66, 10, 10); c.strokeRect(76, 66, 10, 10); c.beginPath(); c.arc(18, 22, 9, 0, TAU); c.stroke(); line(c, [[4, 110], [124, 110]], INK, 3);
    });
    paint('dh_timetable', function (c) {
      c.fillStyle = '#24405a'; c.fillRect(0, 0, 128, 128); words(c, 'DEPARTURES', 64, 14, 14, '#ffd84a');
      ['ROUND', 'AND ROUND', 'ROUND', 'UNDER BED', 'ROUND'].forEach(function (s, i) { c.textAlign = 'left'; c.fillStyle = '#ffffff'; c.font = 'bold 12px Verdana'; c.fillText(s, 8, 38 + i * 19); c.fillText(i === 3 ? 'LOST' : 'NOW', 92, 38 + i * 19); });
    });
    paint('dh_jigsaw', function (c) {                             // the picture on the lid: a hill, a tree, a gap
      c.fillStyle = '#8ad0f4'; c.fillRect(0, 0, 128, 70); c.fillStyle = '#6cc85a'; c.beginPath(); c.moveTo(0, 82); c.quadraticCurveTo(50, 44, 128, 76); c.lineTo(128, 128); c.lineTo(0, 128); c.fill();
      c.strokeStyle = 'rgba(40,40,60,0.45)'; c.lineWidth = 2.4; for (var i = 1; i < 4; i++) { c.beginPath(); c.moveTo(i * 32, 0); c.lineTo(i * 32, 128); c.moveTo(0, i * 32); c.lineTo(128, i * 32); c.stroke(); }
    });
    paint('dh_lost', function (c) {
      c.fillStyle = '#fffdf6'; c.fillRect(0, 0, 128, 128); words(c, 'LOST', 64, 20, 28, '#c8303a'); words(c, 'one (1) piece', 64, 42, 12, INK); words(c, 'of sky', 64, 56, 12, INK);
      c.fillStyle = '#8ad0f4'; c.fillRect(46, 70, 34, 30); dot(c, 80, 85, 8, '#8ad0f4'); dot(c, 63, 68, 8, '#8ad0f4'); words(c, 'REWARD: PICTURE', 64, 116, 11, '#c8303a');
    });
    paint('dh_wood', function (c) {                              // a toy's painted plank: just grain
      for (var i = 0; i < 9; i++) line(c, [[0, 8 + i * 14], [50, 5 + i * 14], [128, 9 + i * 14]], 'rgba(120,70,30,0.16)', 3);
    });
    paint('dh_label', function (c) {                             // sewn in at the back of the Little One's pyjamas
      c.fillStyle = '#fffdf6'; c.fillRect(0, 0, 128, 128); c.strokeStyle = '#8a8494'; c.lineWidth = 2; c.setLineDash([5, 4]); c.strokeRect(5, 5, 118, 118); c.setLineDash([]);
      words(c, 'AGE 2-3', 64, 24, 21, INK); words(c, 'WASH OFTEN', 64, 50, 14, '#c8303a'); words(c, 'DO NOT IRON', 64, 72, 14, INK); words(c, 'DO NOT TUMBLE', 64, 92, 13, INK); words(c, '(WILL ANYWAY)', 64, 110, 11, '#6a6474');
    });
    paint('dh_giraffe', function (c) {
      words(c, 'YOU', 64, 40, 34, '#e8402a'); words(c, 'ARE', 64, 74, 26, INK); words(c, 'HERE', 64, 104, 30, INK);
    });
  }
  if (T && T.registerPainter) {
    T.registerPainter('dh_tabby', function (c) {                 // the cat's stripes
      c.strokeStyle = 'rgba(190,100,30,0.55)'; c.lineWidth = 9; c.lineCap = 'round';
      for (var i = 0; i < 5; i++) { c.beginPath(); c.moveTo(12 + i * 26, 4); c.quadraticCurveTo(20 + i * 26, 30, 10 + i * 26, 52 + (i % 2) * 14); c.stroke(); }
      c.strokeStyle = 'rgba(255,240,210,0.35)'; c.lineWidth = 4; for (i = 0; i < 9; i++) { c.beginPath(); c.moveTo(6 + i * 15, 88 + (i % 3) * 10); c.lineTo(9 + i * 15, 104 + (i % 3) * 10); c.stroke(); }
    });
    T.registerPainter('dh_win', function (c) {                   // a window with its curtains drawn back
      c.fillStyle = '#fdfaf2'; c.fillRect(0, 0, 128, 128); c.fillStyle = '#8ad0f4'; c.fillRect(12, 12, 104, 104);
      c.fillStyle = '#ffe9a8'; c.fillRect(12, 80, 104, 36); c.fillStyle = '#f07a92';
      c.beginPath(); c.moveTo(12, 12); c.lineTo(56, 12); c.quadraticCurveTo(40, 60, 12, 84); c.fill(); c.beginPath(); c.moveTo(116, 12); c.lineTo(72, 12); c.quadraticCurveTo(88, 60, 116, 84); c.fill();
      c.fillStyle = '#fdfaf2'; c.fillRect(60, 12, 8, 104); c.fillRect(12, 58, 104, 8);
    });
    T.registerPainter('dh_wrap', function (c) {                  // sweet wrappers, smoothed out and pasted up
      [[32, 32, '#e8405a'], [96, 32, '#3a9ae0'], [32, 96, '#45b04c'], [96, 96, '#ff9a2e']].forEach(function (p, i) {
        c.save(); c.translate(p[0], p[1]); c.rotate((i % 2 ? 1 : -1) * 0.3); c.fillStyle = p[2]; c.beginPath(); c.ellipse(0, 0, 14, 11, 0, 0, TAU); c.fill();
        c.beginPath(); c.moveTo(-12, 0); c.lineTo(-27, -10); c.lineTo(-27, 10); c.closePath(); c.fill(); c.beginPath(); c.moveTo(12, 0); c.lineTo(27, -10); c.lineTo(27, 10); c.closePath(); c.fill();
        c.strokeStyle = 'rgba(255,255,255,0.8)'; c.lineWidth = 3; c.beginPath(); c.moveTo(-6, -9); c.lineTo(-2, 10); c.moveTo(4, -10); c.lineTo(8, 8); c.stroke(); c.restore();
      });
    });
    T.registerPainter('dh_plush', function (c) {                 // short pile, brushed one way, and the seams
      for (var i = 0; i < 90; i++) {
        var x = (i * 47) % 128, y = (i * 83) % 128; c.strokeStyle = i % 2 ? 'rgba(255,255,255,0.16)' : 'rgba(60,30,20,0.10)'; c.lineWidth = 2.4;
        c.beginPath(); c.moveTo(x, y); c.lineTo(x + 3, y + 8); c.stroke();
      }
      c.strokeStyle = 'rgba(60,30,20,0.34)'; c.lineWidth = 2.4; c.setLineDash([7, 6]); c.strokeRect(5, 5, 118, 118); c.setLineDash([]);
    });
    T.registerPainter('dh_lozenge', function (c) {
      c.fillStyle = '#fffaf0'; c.fillRect(0, 0, 128, 128);
      [[0, 0], [128, 0], [0, 128], [128, 128], [64, 64]].forEach(function (p, i) {
        c.fillStyle = i === 4 ? '#f4a63a' : '#5a7ac8'; c.beginPath(); c.moveTo(p[0], p[1] - 34); c.lineTo(p[0] + 34, p[1]); c.lineTo(p[0], p[1] + 34); c.lineTo(p[0] - 34, p[1]); c.closePath(); c.fill();
      });
      c.strokeStyle = 'rgba(120,90,60,0.35)'; c.lineWidth = 2; c.beginPath(); c.moveTo(0, 64); c.lineTo(64, 0); c.lineTo(128, 64); c.lineTo(64, 128); c.closePath(); c.stroke();
    });
    // The picture book on their lap: "The Very Small Person Who Hid"
    var page = function (name, draw) { T.registerPainter(name, function (c) { c.fillStyle = '#fffdf6'; c.fillRect(0, 0, 128, 128); draw(c); }); };
    var say = function (c, lines) {
      c.fillStyle = INK; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = 'bold 15px Georgia, serif';
      lines.forEach(function (l, i) { c.fillText(l, 64, 26 + i * 21); });
    };
    page('dh_page1', function (c) { say(c, ['Once there was', 'a very small', 'person, who', 'hid. Nobody', 'looked in the', 'TEAPOT.']); });
    page('dh_page2', function (c) {
      c.fillStyle = '#aadcf6'; c.fillRect(8, 8, 112, 112); c.fillStyle = '#6cc85a'; c.fillRect(8, 88, 112, 32); c.fillStyle = '#f8a8c2'; c.fillRect(34, 40, 60, 56); c.fillStyle = '#8a96e6';
      c.beginPath(); c.moveTo(26, 42); c.lineTo(64, 14); c.lineTo(102, 42); c.closePath(); c.fill(); c.fillStyle = '#fff0a4'; [[42, 50], [72, 50], [42, 74]].forEach(function (p) { c.fillRect(p[0], p[1], 14, 14); }); c.fillStyle = '#7a4e2c'; c.fillRect(72, 74, 14, 22);
    });
    page('dh_page3', function (c) {
      c.fillStyle = '#ffd3de'; c.fillRect(8, 8, 112, 112); c.fillStyle = '#2a72dc'; c.beginPath(); c.ellipse(62, 78, 34, 28, 0, 0, TAU); c.fill(); c.fillRect(92, 62, 22, 8); c.beginPath(); c.arc(62, 46, 9, 0, TAU); c.fill();
      c.fillStyle = '#ffffff'; c.beginPath(); c.arc(50, 74, 7, 0, TAU); c.arc(74, 74, 7, 0, TAU); c.fill(); c.fillStyle = INK; c.beginPath(); c.arc(52, 75, 3, 0, TAU); c.arc(76, 75, 3, 0, TAU); c.fill();
    });
    page('dh_page4', function (c) { say(c, ['"Is it a teapot?"', 'said the', 'Little One.', '"Yes," said', 'the teapot.', '']); });
  }

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    var notes = function (self, list, step, vol, type, dur) {
      list.forEach(function (f, i) { if (f) self.later(i * step, function () { this.tone({ type: type || 'sine', freq: f, dur: dur || 0.4, gain: 0.05 * vol }); }); });
    };
    // somebody very large finds something very funny
    GA.register('pp_dh_giggle', function (vol) {
      [620, 760, 640, 800, 660, 720].forEach(function (f, i) {
        this.later(i * 115, function () {
          this.tone({ type: 'triangle', freq: f, freqEnd: f * 1.22, dur: 0.09, gain: 0.075 * vol });
          this.noise({ filter: 'bandpass', freq: f * 2.2, dur: 0.06, gain: 0.03 * vol });
        });
      }, this);
    });
    GA.register('pp_dh_clap', function (vol) {
      [0, 210, 420].forEach(function (at) { this.later(at, function () { this.noise({ filter: 'bandpass', freq: 900, freqEnd: 500, dur: 0.09, gain: 0.22 * vol }); }); }, this);
    });
    GA.register('pp_dh_whoosh', function (vol) { this.noise({ filter: 'bandpass', freq: 260, freqEnd: 900, dur: 0.7, gain: 0.16 * vol }); });
    GA.register('pp_dh_grab', function (vol) {
      this.noise({ filter: 'lowpass', freq: 520, freqEnd: 140, dur: 0.24, gain: 0.3 * vol });
      this.tone({ type: 'sine', freq: 190, freqEnd: 90, dur: 0.22, gain: 0.12 * vol });
    });
    GA.register('pp_dh_plop', function (vol) {
      this.tone({ type: 'sine', freq: 420, freqEnd: 170, dur: 0.16, gain: 0.13 * vol });
      this.later(110, function () { this.noise({ filter: 'lowpass', freq: 700, freqEnd: 200, dur: 0.1, gain: 0.12 * vol }); });
    });
    // a musical box winding down: playtime is over
    GA.register('pp_dh_lullaby', function (vol) { notes(this, [784, 659, 523, 0, 698, 587, 494, 0, 659, 523, 440, 494, 523], 330, vol, 'sine', 0.75); });
    GA.register('pp_dh_waltz', function (vol) { notes(this, [523, 784, 784, 587, 784, 784, 659, 880, 784, 698, 659, 587], 240, vol * 0.7, 'sine', 0.4); });
    GA.register('pp_dh_whistle', function (vol) {
      [0, 330].forEach(function (at, i) { this.later(at, function () {
        this.tone({ type: 'triangle', freq: 932, dur: i ? 0.5 : 0.2, gain: 0.05 * vol }); this.tone({ type: 'triangle', freq: 1175, dur: i ? 0.5 : 0.2, gain: 0.04 * vol }); }); }, this);
    });
    GA.register('pp_dh_marble', function (vol) { this.tone({ type: 'sine', freq: 1900, freqEnd: 1500, dur: 0.05, gain: 0.05 * vol }); });
    GA.register('pp_dh_pop', function (vol) {
      this.noise({ filter: 'highpass', freq: 1200, dur: 0.06, gain: 0.2 * vol });
      [300, 420, 360, 480, 400].forEach(function (f, i) { this.later(60 + i * 70, function () { this.tone({ type: 'square', freq: f, freqEnd: f * 1.3, dur: 0.06, gain: 0.03 * vol }); }); }, this);
    });
    GA.register('pp_dh_drip', function (vol) { this.tone({ type: 'sine', freq: 900, freqEnd: 1700, dur: 0.07, gain: 0.05 * vol }); });
    GA.register('pp_dh_purr', function (vol) {
      for (var i = 0; i < 14; i++) this.later(i * 62, function () { this.noise({ filter: 'lowpass', freq: 160, dur: 0.045, gain: 0.2 * vol }); });
    });
    GA.register('pp_dh_band', function (vol) { notes(this, [523, 523, 659, 784, 784, 659, 523, 0, 587, 587, 698, 587, 523], 170, vol * 0.7, 'square', 0.1); });
    GA.register('pp_dh_tock', function (vol) { this.tone({ type: 'square', freq: 1400, dur: 0.02, gain: 0.02 * vol }); });
  }

  // ================================================================= rigs
  var Rigs = global.Rigs, PP = global.PPRigs || {};
  /* Where the hand is, for whoever wants to know: worked out by ``dh_little``
     every frame from the go the rules have announced (``HAND.go``), read by
     the twist's client half below. */
  var HAND = { go: null, palm: null, open: 1, side: 1, held: [], who: [], calm: 0, clock: null };
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function mix(a, b, k) { return a + (b - a) * k; }
  function mix3(a, b, k) { return [mix(a[0], b[0], k), mix(a[1], b[1], k), mix(a[2], b[2], k)]; }
  function dist(a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); }
  /* A point ``u`` (0..1) of the way along ``pts``, by length. */
  function along(pts, u) {
    var legs = [], all = 0, i;
    for (i = 0; i + 1 < pts.length; i++) { legs.push(dist(pts[i], pts[i + 1])); all += legs[i]; }
    var s = clamp(u, 0, 1) * all;
    for (i = 0; i < legs.length; i++) { if (s <= legs[i] || i === legs.length - 1) return mix3(pts[i], pts[i + 1], legs[i] ? Math.min(1, s / legs[i]) : 1); s -= legs[i]; }
    return pts[0].slice();
  }
  function people(ctx) { return ctx && ctx.players ? ctx.players() || [] : []; }
  function nearest(ctx, p, far, dy) {
    var best = null, bd = far || 1e9;
    people(ctx).forEach(function (q) {
      if (!q.pos) return;
      var d = Math.hypot(q.pos[0] - p[0], q.pos[2] - p[2]);
      if (d < bd && Math.abs(q.pos[1] - p[1]) < (dy || 10)) { bd = d; best = q; }
    });
    return best ? { p: best.pos, d: bd } : null;
  }
  function heard(ctx, p, far) { var v = ctx && ctx.viewer ? ctx.viewer() : null, e = v && v.eye; return !!(e && dist(e, p) < far); }
  function sound(ctx, name, p, vol, far) { if (ctx && ctx.sound && heard(ctx, p, far || 80)) ctx.sound(name, p, vol || 1); }
  function phase(ctx) { var s = ctx && ctx.twist ? ctx.twist() : null; return (s && s.phase) || 'idle'; }

  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, hash = Rigs.hash, approach = Rigs.approach;
    var STRIPES = ['#ffd75a', '#fffaf0'];

    // ------------------------------------------------ the Little One
    /* From the waist up, and the toes: the rest of them is hills
       (dollhouse.py, _little_one).  They face -z, towards the house, so their
       own left is the world's -x. */
    Rigs.register('dh_little', function (spec, ctx) {
      var W = spec.p, lean = 0, turnTo = 0, twistTo = 0, nodTo = 0, tick = [0, 0], tickled = [-99, -99], grin = 0, was = 'idle', wasAt = -99;
      var hands = [null, null], elbows = [null, null], open = [1, 1], suck = 0;
      function at(x, y, z) { return [W[0] + x, y, W[2] + z]; }              // (z from the waist: -1 is towards the house)
      /* The hand on ``side`` (-1 west, 1 east) with nothing to do. */
      function idle(side, t) {
        if (side < 0) {                                                    // swooping an aeroplane about
          var a = t * 0.9;
          return at(-46 + Math.sin(a) * 16, 66 + Math.sin(a * 2) * 9, -44 + Math.cos(a) * 14);
        }
        var beat = Math.max(0, Math.sin(t * 0.35)) > 0.55 ? Math.sin(t * 13) * 3 : Math.sin(t * 1.1) * 1.5;   // ... and a rattle to shake
        return at(42, 56 + beat, -34 + Math.sin(t * 0.6) * 4);
      }
      /* Where the hand should be ``T`` seconds into a go, and how open. */
      function going(g, T, side) {
        var rest = at(side * 26, 62, -36), a = g.a, b = g.b, via = g.via;
        if (g.let) { var l = (HAND.now() - g.let) / 1.1; return { p: mix3([g.letAt[0], g.letAt[1] + Math.sin(l * 22) * 2, g.letAt[2]], rest, smooth(l)), open: 1.2 }; }   // (that tickled)
        if (T < g.show) {
          var hover = [a[0] + Math.sin(T * 5) * 1.6, a[1] + 8.4, a[2] + Math.cos(T * 4.1) * 1.4];
          var k = T / (g.show - 0.4);
          var p = k < 1 ? along([rest, [via[1][0], via[1][1] + 3, via[1][2]], hover, hover], smooth(k * 1.25)) : mix3(hover, [a[0], a[1] + 4, a[2]], smooth((T - g.show + 0.4) / 0.4));
          return { p: p, open: 1.15 };
        }
        var R = T - g.show;
        if (R < g.carry) {
          return { p: along([[a[0], a[1] + 4, a[2]]].concat(via.slice(1, 4), [[b[0], b[1] + 4, b[2]]]), R / g.carry), open: R < 0.3 ? 1.1 - R / 0.3 * 1.1 : (R > g.carry - 0.3 ? (R - g.carry + 0.3) / 0.3 : 0) };
        }
        return { p: along([[b[0], b[1] + 6, b[2]], via[3], rest], (R - g.carry) / 1.5), open: 1 };
      }
      return {
        radius: 400,
        event: function (kind) { if (kind === 'pp_drop' || kind === 'pp_tickled') grin = 1.4; },
        update: function (dt, t) {
          HAND.clock = t;
          var ph = phase(ctx), g = HAND.go, k;
          if (ph !== was) { was = ph; wasAt = t; }
          grin = Math.max(0, grin - dt); suck += dt;
          var T = g ? HAND.now() - g.t0 : 0, side = g ? g.side : 1;
          if (g && (T > g.show + g.carry + 1.7 || (g.let && HAND.now() - g.let > 1.4))) { g = null; if (ph !== 'on') HAND.go = null; }
          var far = g ? Math.max(0, Math.hypot(g.a[0] - W[0], g.a[2] - W[2]), Math.hypot(g.b[0] - W[0], g.b[2] - W[2])) : 0;
          lean = approach(lean, ph === 'on' ? clamp((far - 60) / 150, 0.12, 0.72) : (ph === 'warn' ? 0.24 : Math.sin(t * 0.7) * 0.05), 2.6, dt);
          for (var s = 0; s < 2; s++) {
            var sd = s ? 1 : -1, goal, op = 1;
            if (g && sd === side) { var w = going(g, T, sd); goal = w.p; op = w.open; }
            else if (ph === 'warn') { k = Math.abs(Math.sin((t - wasAt) * 7)); goal = at(sd * (3 + k * 13), 68, -46); }      // clapping
            else if (ph === 'on') goal = at(sd * 36, 34 + Math.sin(t * 2) * 1.5, -26);                                  // the other on a knee
            else if (ph === 'idle' && t - wasAt < 3.2 && wasAt > 0) goal = at(sd * 40, 106 + Math.sin(t * 3) * 2, -6);       // a stretch, when it is over
            else { goal = idle(sd, t); op = 0.12; }
            hands[s] = hands[s] ? mix3(hands[s], goal, 1 - Math.exp(-(g && sd === side ? 17 : 6) * dt)) : goal;
            open[s] = approach(open[s], op, 14, dt);
          }
          if (g) { HAND.palm = hands[side > 0 ? 1 : 0]; HAND.open = open[side > 0 ? 1 : 0]; HAND.side = side; } else HAND.palm = null;
          // looking: at the hand, or at whatever is about
          var look = g ? HAND.palm : (ph === 'warn' ? [W[0] + Math.sin(t) * 40, 20, W[2] - 130] :
            (Math.sin(t * 0.21) > 0 ? hands[0] : [W[0] + Math.sin(t * 0.33) * 150, 30 + Math.sin(t * 0.5) * 26, W[2] - 90]));
          for (s = 0; s < 2; s++) {
            var foot = at((s ? 1 : -1) * 41, 4, -89), q = nearest(ctx, foot, 9, 6);
            tick[s] = approach(tick[s], q ? 1 : 0, q ? 9 : 1.4, dt);
            if (q && t - tickled[s] > 7) { tickled[s] = t; sound(ctx, 'pp_dh_giggle', foot, 1, 90); }
            if (tick[s] > 0.3 && !g) look = foot;
          }
          var dx = -(look[0] - W[0]), dz = -(look[2] - W[2]), dy = look[1] - 98;
          turnTo = approach(turnTo, clamp(Math.atan2(dx, Math.max(12, dz)), -0.9, 0.9), 3, dt);
          nodTo = approach(nodTo, clamp(-Math.atan2(dy, Math.hypot(dx, dz)) - lean, -0.5, 0.75), 3, dt);
          twistTo = approach(twistTo, g ? clamp(turnTo * 0.6, -0.5, 0.5) : Math.sin(t * 0.4) * 0.05, 2.5, dt);
        },
        draw: function (pen, t) {
          var bounce = Math.max(tick[0], tick[1], grin > 0 ? 0.6 : 0) * Math.abs(Math.sin(t * 9)) * 1.6;
          var f = frame([W[0], W[1] + bounce, W[2]], Math.PI, 1), body = child(f, [0, 0, 0], lean, twistTo, Math.sin(t * 0.9) * 0.03), i, s;
          // the body, in its stripes: broad at the seat, round at the shoulder
          var rows = [[53, 27, -1.4], [54, 27.6, 5], [54, 27.6, 11.4], [53, 27, 17.8], [50, 25.6, 24.2], [44, 23, 30.4]];
          rows.forEach(function (r, n) { pen.part(body, 'rbox', [0, r[2] + 3.2, 0], [r[0], n === 5 ? 9 : 6.9, r[1]], STRIPES[(n + 1) % 2]); });
          pen.part(body, 'rbox', [0, 36.4, 0.6], [31, 5, 22], WHITE);                     // a round collar
          [10, 22].forEach(function (y) { pen.part(body, 'disc', [0, y, 14], [4.4, 4.4, 1.2], RED, { dec: 'dh_button' }); });
          // the head: no face, like everybody; a dummy, a curl
          var neck = child(body, [0, 37, 0], nodTo, turnTo - twistTo, Math.sin(t * 0.53) * 0.07), head = child(neck, [0, 23, 1.5], 0, 0, 0);
          pen.part(neck, 'rbox', [0, 1.6, 0], [15, 6, 14], SKIN);
          pen.part(head, 'rhead', [0, 0, 0], [48, 42, 43], SKIN);
          for (s = -1; s <= 1; s += 2) { pen.part(head, 'rbox', [s * 24, -2, -1], [6, 11, 9], SKIN); pen.part(head, 'sph', [s * 15.6, -7.4, 19.2], [9, 6.4, 4], '#ffc4b4'); }
          pen.part(head, 'hemi', [0, 11.4, -3.6], [49, 23, 42], '#c98544');
          pen.part(child(head, [0, 21, 4], 0.5 + Math.sin(t * 2.1) * 0.1, 0, 0.1), 'torus', [0, 5.4, 0], [9, 9, 9], '#c98544', { rz: Math.PI / 2 });
          pen.part(head, 'rbox', [-5.4, 14.4, 17.4], [13, 9, 8], '#c98544', { rz: 0.5 }); pen.part(head, 'rbox', [6.6, 15.4, 16.8], [13, 9, 8], '#d99a58', { rz: -0.4 });
          var su = Math.sin(suck * 5.2) * 0.5 * (Math.sin(suck * 0.7) > -0.2 ? 1 : 0);
          pen.part(head, 'rbox', [0, -10.6, 21.8 + su * 0.6], [15, 10.4, 2.6], '#7ad8ea'); pen.part(head, 'sph', [0, -10.6, 23.8 + su], [6, 6, 4], YELLOW);
          pen.part(child(head, [0, -13.4, 24.6 + su], 0.5 + su * 0.2, 0, 0), 'torus', [0, -3.4, 0], [8.6, 9, 8.6], YELLOW, { rx: Math.PI / 2 });
          // arms: striped sleeves, a frill, a hand with four fingers and a thumb
          for (i = 0; i < 2; i++) {
            var sd = i ? 1 : -1, S = point(body, [-sd * 25, 31, 0]), H = hands[i];
            if (!H) continue;
            var front = W[2] - 134, deep = H[2] < front + 6, E, d = dist(S, H);
            if (deep) E = [mix(W[0], H[0], 0.92), H[1] + 1.6, front + 26];
            else {
              var L = Math.max(37, d * 0.53), h = Math.sqrt(Math.max(0, L * L - d * d / 4)), m = mix3(S, H, 0.5);
              E = [m[0] + sd * h * 0.62, m[1] - h * 0.7, m[2] + h * 0.1];
            }
            elbows[i] = elbows[i] ? mix3(elbows[i], E, 0.35) : E;
            E = elbows[i];
            var cuff = mix3(H, E, 0.16), bits = 5;
            for (var j = 0; j < bits; j++) pen.rod(mix3(S, E, j / bits), mix3(S, E, (j + 1) / bits), 14.4 - j * 0.5, STRIPES[j % 2], null, j ? 'cyl' : 'rbox');
            pen.part(frame(E, 0, 1), 'sph', [0, 0, 0], [12.6, 12.6, 12.6], STRIPES[1]);
            for (j = 0; j < bits; j++) pen.rod(mix3(E, cuff, j / bits), mix3(E, cuff, (j + 1) / bits), 12 - j * 0.4, STRIPES[(j + 1) % 2]);
            pen.rod(mix3(cuff, E, 0.04), mix3(cuff, H, 0.18), 12.6, WHITE); pen.rod(cuff, H, 7.4, SKIN);
            paw(pen, H, Math.atan2(H[0] - E[0], H[2] - E[2]), deep ? 0 : clamp((H[1] - E[1]) / 40, -0.5, 0.5), open[i], sd, HAND.go && HAND.side === sd);
            if (phase(ctx) === 'idle' && t - wasAt > 3.6) {
              if (sd < 0) plane(pen, H, t); else rattle(pen, H, t);
            }
          }
          // ten toes, where the soles leave off
          for (s = 0; s < 2; s++) {
            for (i = 0; i < 5; i++) {
              var x = (s ? 1 : -1) * (41 - 6.6 + i * 3.4), wig = Math.sin(t * 13 + i * 0.9) * 0.4 * tick[s] + Math.sin(t * 0.8 + i) * 0.04;
              var toe = child(frame([W[0] + x, 27, W[2] - 81.6], 0, 1), [0, 0, 0], wig, 0, 0), big = 1 - i * 0.12;
              pen.part(toe, 'rbox', [0, 1.6 * big, 0], [i ? 3.1 * big + 0.4 : 4.4, i ? 4.6 * big : 5.6, 5], SKIN);
              if (pen.near) pen.part(toe, 'rbox', [0, 2.6 * big, 2.2], [i ? 1.8 * big : 2.6, 1.8 * big, 0.9], '#ffc4b4');
            }
          }
        }
      };
    });
    /* A hand, palm down: ``yaw`` the way the arm comes, ``open`` 1 spread, 0 shut. */
    var paw = function (pen, H, yaw, tilt, op, sd, busy) {
      var f = child(frame(H, yaw, 1), [0, 0, 0], -tilt * 0.6, 0, 0), curl = (1 - clamp(op, 0, 1.2)) * 1.5 + 0.12;
      pen.part(f, 'rbox', [0, 0.6, 2.4], [14.6, 5.6, 13.4], SKIN);
      for (var i = 0; i < 4; i++) {
        var spread = (i - 1.5) * 0.13 * clamp(op, 0, 1), k = child(f, [(i - 1.5) * 3.7, 1.2, 8.4], curl * 0.8, spread, 0), long = [6.4, 7.6, 7.4, 6][i];
        pen.part(k, 'rbox', [0, 0, long / 2], [3.5, 3.7, long + 1], SKIN);
        var n = child(k, [0, 0, long], curl * 1.1, 0, 0);
        pen.part(n, 'rbox', [0, 0, 2.6], [3.3, 3.5, 6], SKIN);
        if (pen.near !== false) pen.part(n, 'rbox', [0, 1.7, 4.2], [2, 0.5, 2.2], '#ffd2c4');
        pen.part(k, 'sph', [0, 1.6, 0.4], [2.2, 0.8, 2.2], '#ffc4b4');
      }
      var th = child(f, [sd * 6.6, -0.6, 1], curl * 0.5, -sd * (0.9 - curl * 0.4), 0);
      pen.part(th, 'rbox', [0, 0, 3], [4.4, 4.4, 7.4], SKIN);
      pen.part(child(th, [0, 0, 6], curl * 0.5, sd * curl * 0.5, 0), 'rbox', [0, 0, 2.2], [3.9, 3.9, 5.4], SKIN);
    };
    var plane = function (pen, H, t) {                              // "brrrrrrm"
      var a = t * 0.9, f = child(frame([H[0], H[1] - 5.6, H[2]], Math.atan2(Math.cos(a), -Math.sin(a) * 0.9), 1), [0, 0, 0], -Math.cos(a * 2) * 0.35, 0, Math.sin(a) * 0.5);
      pen.part(f, 'rbox', [0, 0, 0], [4.4, 4.4, 19], RED); pen.part(f, 'box', [0, 2.6, 2.4], [27, 0.8, 6], YELLOW); pen.part(f, 'box', [0, -2.4, 2.4], [24, 0.8, 5.4], YELLOW);
      [-9, 9].forEach(function (x) { pen.part(f, 'box', [x, 0.1, 2.4], [0.6, 5, 0.6], WHITE); });
      pen.part(f, 'box', [0, 1, -8.6], [11, 0.7, 3.6], YELLOW); pen.part(f, 'box', [0, 3.4, -8.6], [0.7, 5, 3.6], RED); pen.part(f, 'cyl', [0, 0, 10], [3.6, 1.6, 3.6], GOLD, { rx: Math.PI / 2, m: 'metal' });
      pen.part(child(f, [0, 0, 11.2], 0, 0, t * 17), 'box', [0, 0, 0], [12.6, 1.1, 0.5], WHITE); pen.part(f, 'sph', [0, 3.4, -0.6], [3, 3, 3], INK);
    };
    var rattle = function (pen, H, t) {
      var f = child(frame(H, 0.4, 1), [0, 0, 0], 0.4 + Math.sin(t * 13) * 0.1, 0, 0.3);
      pen.part(f, 'cyl', [0, 3, 0], [2.4, 14, 2.4], WHITE); pen.part(f, 'sph', [0, 13.6, 0], [11, 11, 11], '#7ad8ea'); pen.part(f, 'torus', [0, 13.6, 0], [13, 8, 13], YELLOW); pen.part(f, 'sph', [0, -5, 0], [4.4, 4.4, 4.4], PINK);
    };

    // ------------------------------------------------ the cat behind the house
    /* Along the skirting and back, a tail like a question mark over the roof;
       now and then it stops, turns its head, and there is an eye at the
       window.  The pupil is a slit until somebody comes near. */
    var FUR = '#f2a04c', FUR_DARK = '#d98432', BIB = '#fff6e6';
    Rigs.register('dh_cat', function (spec, ctx) {
      var wins = spec.wins_path || [], V = 15, LOOK = 8.5, EDGE = 205, turn = 0, low = 0, wide = 0.3, aim = [0, 0], purred = -99;
      function plan(n) {                                             // the walk number ``n``: where to, by way of which windows
        var dir = n % 2 ? -1 : 1, a = wins[Math.floor(hash(n * 3.1) * wins.length)], b = wins[Math.floor(hash(n * 5.7 + 2) * wins.length)];
        var xs = [spec.p[0] - dir * EDGE], stops = [];
        [a, b].sort(function (p, q) { return (p[0] - q[0]) * dir; }).forEach(function (w, i, l) { if (w && !(i && l[0] === w)) { stops.push(w); xs.push(w[0] - 5.4 - dir * 30); } });
        xs.push(spec.p[0] + dir * EDGE);
        return { dir: dir, xs: xs, stops: stops };
      }
      return {
        radius: 330, blocks: true,
        draw: function (pen, t, c) {
          var C = 2 * EDGE / V + 2 * LOOK + 14, n = Math.floor(t / C), u = t - n * C, P = plan(n), x = P.xs[0], at = null, went = 0, i;
          for (i = 0; i + 1 < P.xs.length; i++) {
            var leg = Math.abs(P.xs[i + 1] - P.xs[i]) / V;
            if (u < leg) { x = P.xs[i] + P.dir * V * u; went += V * u; u = -1; break; }
            u -= leg; went += leg * V; x = P.xs[i + 1];
            if (i < P.stops.length) { if (u < LOOK) { at = P.stops[i]; break; } u -= LOOK; }
          }
          if (u >= 0 && !at) return;                                 // off round the corner for a bit
          var yaw = P.dir > 0 ? Math.PI / 2 : -Math.PI / 2, f = frame([x, 0, spec.p[2]], yaw, 1), walking = !at, s = went / 11;
          turn = approach(turn, at ? 1 : 0, 2.6, 1 / 60); low = approach(low, at ? 1 : 0, 2.6, 1 / 60);
          var bob = walking ? Math.abs(Math.sin(s * 2)) * 0.9 : Math.sin(t * 1.6) * 0.3, tab = { dec: 'dh_tabby', dw: 1 };
          pen.part(f, 'box', [0, 38 + bob, 0], [21, 23, 48], FUR, tab); pen.part(f, 'box', [0, 38.6 + bob, -23], [22.4, 24, 14], FUR, tab); pen.part(f, 'box', [0, 38 + bob, 23], [20, 22, 10], FUR, tab);
          pen.part(f, 'box', [0, 27.4 + bob, 4], [14, 3, 40], BIB);
          [[-6.6, 20, 0], [6.6, 20, 0.5], [-6.6, -22, 0.5], [6.6, -22, 0]].forEach(function (l, k) {
            var sw = walking ? Math.sin((s / (Math.PI) + l[2]) * Math.PI * 2 * 0.32) * 0.42 : 0, g = child(f, [l[0], 30 + bob * 0.4, l[1]], sw, 0, 0), up = walking ? Math.max(0, Math.cos((s / Math.PI + l[2]) * Math.PI * 2 * 0.32)) * 0.3 : 0;
            pen.part(g, 'box', [0, -7, 0], [7.4, 18, k > 1 ? 10 : 8], FUR, tab); var q = child(g, [0, -15, 0], -sw * 0.7 + up, 0, 0);
            pen.part(q, 'box', [0, -5.6, 0], [6.4, 13, 7], FUR); pen.part(q, 'box', [0, -13, 2], [8, 4.4, 10.4], BIB);
          });
          var q = child(f, [0, 46 + bob, -29], 0.5, 0, 0);
          for (i = 0; i < 7; i++) {
            pen.part(q, 'box', [0, 0, -5], [5.4 - i * 0.3, 5.4 - i * 0.3, 11], i === 6 ? BIB : (i % 2 ? FUR_DARK : FUR));
            q = child(q, [0, 0, -10], i < 3 ? 0.42 : -0.36 - Math.sin(t * 1.3 - i * 0.5) * 0.14, Math.sin(t * 1.1 - i * 0.6) * 0.18, 0);
          }
          // the head: along the way it goes, or round to the window
          var head = child(f, [0, 46 + bob - low * 9.2, 30], 0, -P.dir * turn * Math.PI / 2, 0), hd = child(head, [0, 1 - low * 0.2, 11], walking ? Math.sin(t * 0.8) * 0.08 : 0, 0, walking ? 0 : Math.sin(t * 0.5) * 0.05);
          pen.part(head, 'box', [0, -2, 3], [15, 16, 12], FUR, tab); pen.part(hd, 'box', [0, 0, 0], [21.4, 18, 17], FUR, tab);
          pen.part(hd, 'box', [0, -4.4, 9.4], [11, 7.6, 4.4], BIB); pen.part(hd, 'box', [0, -1.4, 11.8], [3.2, 2.2, 0.8], '#f08a9c'); pen.part(hd, 'box', [0, 9.1, 2], [7, 0.4, 12], FUR_DARK);
          [-1, 1].forEach(function (sd) {
            pen.part(hd, 'box', [sd * 7, 11.6, -1], [6.4, 7, 3.4], FUR); pen.part(hd, 'box', [sd * 7, 15.6, -1], [3.6, 3, 2.8], FUR); pen.part(hd, 'box', [sd * 7, 11.2, 0.9], [3.6, 5, 0.5], PINK);
            for (var w = 0; w < 3; w++) pen.part(child(hd, [sd * 5, -3.6 - w * 1.4, 10], 0, sd * 0.3, sd * (0.14 - w * 0.14)), 'box', [sd * 7, 0, 0], [13, 0.24, 0.24], '#ffffff');
            var shut = Math.max(0, Math.sin(t * 0.7 + 1) - 0.985) * 66, lid = Math.min(1, shut + (at ? 0 : 0.25));
            pen.part(hd, 'box', [sd * 5.4, 2, 8.6], [6, 6, 0.6], '#ffd84a'); pen.part(hd, 'box', [sd * 5.4 + aim[0], 2 + aim[1], 9], [wide * 3.6, 5.2, 0.5], INK);
            pen.part(hd, 'box', [sd * 5.4 + aim[0] - 0.7, 3.4 + aim[1], 9.3], [0.9, 1.2, 0.2], '#ffffff'); if (lid > 0.02) pen.part(hd, 'box', [sd * 5.4, 5.2 - lid * 3, 9.1], [6.3, lid * 6, 0.7], FUR);
          });
          if (at) {
            var q2 = nearest(c || ctx, at, 40, 9);
            wide = approach(wide, q2 ? clamp(1.15 - q2.d / 40, 0.16, 1) : 0.16, 4, 1 / 60);
            aim[0] = approach(aim[0], q2 ? clamp((q2.p[0] - at[0]) / 14, -1.3, 1.3) : Math.sin(t) * 0.8, 6, 1 / 60); aim[1] = approach(aim[1], q2 ? clamp((q2.p[1] + 3 - at[1]) / 9, -0.7, 0.4) : 0, 6, 1 / 60);
            if (q2 && q2.d < 30 && t - purred > 4) { purred = t; sound(c || ctx, 'pp_dh_purr', at, 0.9, 60); }
          }
        }
      };
    });
    // the other cat, who is on the wrong side of the door
    Rigs.register('dh_paw', function (spec) {
      return {
        radius: 60, blocks: true,
        draw: function (pen, t) {
          var c = t % 17, k = c < 9 ? smooth(c / 1.2) * (1 - smooth((c - 7.6) / 1.2)) : 0;
          if (k < 0.01) return;
          var sweep = Math.sin(t * 1.3) * 0.5, pat = c > 2 && c < 7 ? Math.max(0, Math.sin(t * 6)) * 0.34 : 0;
          var f = child(frame([spec.p[0] + 3, 3.4, spec.p[2]], -Math.PI / 2, 1), [0, 0, 0], -pat, sweep, 0), G = '#8a8698';
          pen.part(f, 'box', [0, 0, 11 * k - 6], [6.4, 5.6, 22 * k + 2], G); var p = child(f, [0, 0, 22 * k - 4], pat * 1.4, 0, 0);
          pen.part(p, 'box', [0, -0.2, 2], [9, 5, 8], '#f4f0f8');
          for (var i = 0; i < 4; i++) { pen.part(p, 'box', [-3.4 + i * 2.27, -0.6, 7], [2, 3.8, 3.4], '#f4f0f8'); pen.part(p, 'box', [-3.4 + i * 2.27, -1, 9.2 + pat * 3], [0.5, 0.6, 1.8], INK); }
        }
      };
    });

    // ------------------------------------------------ the train, round and round
    Rigs.register('dh_train', function (spec, ctx) {
      var r = spec.loop_rect, X0 = r[0], X1 = r[1], Z0 = r[2], Z1 = r[3], R = 13, V = 27, y = spec.p[1], q = Math.PI * R / 2;
      var W = X1 - X0 - 2 * R, H = Z1 - Z0 - 2 * R, L = 2 * (W + H) + 4 * q, DWELL = 6.5, tooted = -99;
      var legs = [[W, X0 + R, Z0, 1, 0], [H, X1, Z0 + R, 0, 1], [W, X1 - R, Z1, -1, 0], [H, X0, Z1 - R, 0, -1]];
      function at(s) {
        s = ((s % L) + L) % L;
        for (var i = 0; i < 4; i++) {
          var g = legs[i];
          if (s < g[0]) return { p: [g[1] + g[3] * s, y, g[2] + g[4] * s], yaw: Math.atan2(g[3], g[4]) };
          s -= g[0];
          if (s < q) {                                               // the corner after it, turning right
            var a = s / R, ux = g[3], uz = g[4], nx = -uz, nz = ux, ex = g[1] + ux * g[0], ez = g[2] + uz * g[0];
            return { p: [ex + ux * Math.sin(a) * R + nx * (1 - Math.cos(a)) * R, y, ez + uz * Math.sin(a) * R + nz * (1 - Math.cos(a)) * R], yaw: Math.atan2(ux * Math.cos(a) + nx * Math.sin(a), uz * Math.cos(a) + nz * Math.sin(a)) };
          }
          s -= q;
        }
        return { p: [X0 + R, y, Z0], yaw: Math.PI / 2 };
      }
      var stop = W + q + H + q + (X1 - R - (spec.p[0] - 22)), lap = L / V + DWELL + 2;
      function covered(t) {
        var u = t % lap, T = stop / V, n = Math.floor(t / lap) * L, k;
        if (u < T - 1) return n + V * u;
        if (u < T + 1) { k = (u - T + 1) / 2; return n + stop - V + V * (2 * k - k * k); }
        if (u < T + 1 + DWELL) return n + stop;
        if (u < T + 3 + DWELL) { k = (u - T - 1 - DWELL) / 2; return n + stop + V * k * k; }
        return n + stop + V * (u - T - 2 - DWELL);
      }
      function wheels(pen, f, list, s) { list.forEach(function (w) { [-3.2, 3.2].forEach(function (x) { pen.part(child(f, [x, w[1] / 2, w[0]], s / (w[1] / 2), 0, 0), 'cyl', [0, 0, 0], [w[1], 0.9, w[1]], YELLOW, { rz: Math.PI / 2 }); pen.part(child(f, [x * 1.14, w[1] / 2, w[0]], s / (w[1] / 2), 0, 0), 'box', [0, 0, 0], [0.3, w[1] * 0.8, 0.6], RED); }); }); }
      return {
        radius: 420,
        draw: function (pen, t, c) {
          var s = covered(t), eng = at(s), f = frame(eng.p, eng.yaw, 1), i;
          pen.part(f, 'box', [0, 2, 0], [5.4, 1, 14], INK); pen.part(f, 'cyl', [0, 5.2, 2], [5.6, 10.4, 5.6], GREEN, { rx: Math.PI / 2 }); pen.part(f, 'cyl', [0, 5.2, 7.4], [5.9, 0.9, 5.9], GOLD, { rx: Math.PI / 2, m: 'metal' });
          pen.part(f, 'cyl', [0, 9, 5.2], [2.2, 3.4, 2.2], INK); pen.part(f, 'cone', [0, 10.4, 5.2], [3.4, 2.4, 3.4], RED, { rx: Math.PI }); pen.part(f, 'sph', [0, 8.4, 0.6], [2.6, 2.4, 2.6], GOLD, { m: 'metal' });
          pen.part(f, 'box', [0, 6, -5], [6.4, 6.6, 5], RED); pen.part(f, 'box', [0, 9.6, -5], [7.6, 0.8, 6.4], YELLOW); pen.part(f, 'box', [0, 7.2, -5], [6.6, 2.4, 2.8], '#bfe8fa'); pen.part(f, 'sph', [0, 5.2, 8.2], [2, 2, 1], '#fff6c0', { m: 'neon' });
          pen.part(f, 'wedge', [0, 1.6, 8.4], [6, 2.4, 2.6], RED); wheels(pen, f, [[4.2, 3], [0.4, 3], [-4.6, 4]], s);
          for (i = 0; i < 5; i++) {                                  // wagons: a tender, blocks, marbles, a bear seeing the world, the guard
            var w = at(s - 14.6 - i * 13), g = frame(w.p, w.yaw, 1), col = [INK, BLUE, ORANGE, PURPLE, RED][i];
            pen.part(g, 'box', [0, 2, 0], [5, 0.9, 11.4], INK); pen.part(g, 'box', [0, 2.2, 6.6], [0.8, 0.5, 2.4], GOLD, { m: 'metal' }); wheels(pen, g, [[3.4, 2.8], [-3.4, 2.8]], s);
            if (i === 4) { pen.part(g, 'box', [0, 5.4, 0], [6, 6, 10], RED); pen.part(g, 'box', [0, 8.8, 0], [7, 0.8, 11.4], WHITE); pen.part(g, 'box', [0, 6, 0], [6.2, 2.4, 2.6], '#fff2b8', { m: 'neon' }); pen.part(g, 'sph', [0, 5, -5.4], [1.4, 1.4, 0.8], RED, { m: 'neon' }); }
            else {
              pen.part(g, 'box', [0, 3, 0], [6, 1.2, 11], col); pen.part(g, 'box', [-2.8, 4.6, 0], [0.5, 2.6, 11], col); pen.part(g, 'box', [2.8, 4.6, 0], [0.5, 2.6, 11], col); pen.part(g, 'box', [0, 4.6, 5.3], [6, 2.6, 0.5], col); pen.part(g, 'box', [0, 4.6, -5.3], [6, 2.6, 0.5], col);
              if (i === 0) pen.part(g, 'sph', [0, 5.4, 0], [5, 3, 9], '#4a4450');
              if (i === 1) [[-1, 6, 2.6, RED], [0.9, 6, -0.4, YELLOW], [-0.7, 6, -3.2, GREEN], [0.2, 8.6, -0.6, PURPLE]].forEach(function (b) { pen.part(child(g, [b[0], b[1], b[2]], 0, b[2], 0), 'box', [0, 0, 0], [2.6, 2.6, 2.6], b[3]); });
              if (i === 2) for (var m = 0; m < 6; m++) pen.part(g, 'sph', [(m % 2 ? 1.2 : -1.2), 5.4 + (m > 3 ? 1.6 : 0), -3.2 + (m % 3) * 3.1], [2.6, 2.6, 2.6], ['#7ad0ff', '#ff9a5a', '#9af0a0'][m % 3], { m: 'metal' });
              if (i === 3) { var h = child(g, [0, 4.4, 0], 0, Math.sin(t * 0.6) * 0.6, 0); pen.part(h, 'box', [0, 1.4, 0], [3.4, 4, 3], '#c88a4a'); pen.part(h, 'box', [0, 5, 0], [3.2, 3, 2.8], '#c88a4a'); pen.part(h, 'box', [0, 4.6, 1.6], [1.6, 1.2, 0.6], '#ecc48c'); [-1, 1].forEach(function (e) { pen.part(h, 'box', [e * 1.3, 6.8, 0], [1.2, 1.2, 0.8], '#b87a3c'); pen.part(h, 'box', [e * 0.8, 5.5, 1.44], [0.5, 0.5, 0.1], INK); }); pen.part(child(h, [2, 3, 0.4], 0, 0, 0.5 + Math.sin(t * 7) * 0.5), 'box', [0.8, 1, 0], [1.2, 3, 1.2], '#b87a3c'); }
            }
          }
          if (PP.puff) for (i = 0; i < 5; i++) { var k = (t * 0.7 + i / 5) % 1, b = at(s + 5 - k * 1.4 * V * ((t % lap) > stop / V - 1 && (t % lap) < stop / V + 1 + DWELL ? 0.05 : 1)); PP.puff(pen, [b.p[0], b.p[1] + 12 + k * 9, b.p[2]], k, 4.4, '#ffffff', 0.7); }
          if (t - tooted > 9 && heard(c || ctx, eng.p, 90)) { tooted = t; sound(c || ctx, 'pp_dh_whistle', eng.p, 0.8, 100); }
        }
      };
    });

    // ------------------------------------------------ the window, and the day outside
    Rigs.register('dh_window', function (spec) {
      var w = spec.w, h = spec.h, x = spec.p[0], y0 = spec.p[1] - h / 2, z0 = spec.p[2] - w / 2;
      return {
        radius: 420,
        draw: function (pen, t, c) {
          var day = t % 110, wet = smooth((day - 58) / 6) * (1 - smooth((day - 80) / 6)), bow = smooth((day - 80) / 5) * (1 - smooth((day - 102) / 7)), sun = (1 - wet) * (phase(c) === 'on' ? 0.35 : 1), i;
          // curtains, gingham, either side, breathing
          for (var s = 0; s < 2; s++) for (i = 0; i < 5; i++) {
            var z = s ? z0 + w + 9 - i * 5.4 : z0 - 9 + i * 5.4, blow = Math.sin(t * 0.9 + i * 0.7 + s * 2) * (1.2 + i * 0.9) + 1.4 * i;
            pen.part(child(frame([x + 5, y0 + h + 6, z], 0, 1), [0, 0, 0], 0, 0, blow * 0.012), 'box', [0, -h / 2 - 8, 0], [2.4, h + 16, 5.3], i % 2 ? '#ffd23a' : '#fff0b0', { dec: 'xm_gingham', dw: 1 });
          }
          pen.part(frame([x + 6, y0 + h + 7, spec.p[2]], 0, 1), 'cyl', [0, 0, 0], [2.4, w + 44, 2.4], '#e6bd80', { rx: Math.PI / 2 });
          for (i = 0; i < 12; i++) pen.part(frame([x + 6, y0 + h + 7, z0 - 14 + i * (w + 28) / 11], 0, 1), 'torus', [0, 0, 0], [4, 4, 4], GOLD, { rx: Math.PI / 2 });
          // the sun comes in, in two long slices (towards where the palace is)
          [[-22, 1], [22, 0.8]].forEach(function (b) {
            var a = 0.055 * b[1] * sun * (1 + 0.15 * Math.sin(t * 0.4 + b[0])); if (a < 0.004) return;
            pen.rod([x + 2, spec.p[1] + 20, spec.p[2] + b[0]], [x + 98, 0, spec.p[2] + b[0] - 120], 34, '#fff2b0', { a: a, m: 'neon' }, 'box');
          });
          // clouds going by; a shower; and then, if you look up, the rainbow
          for (i = 0; i < 4; i++) { var u = ((t * 2.2 + i * 90) % 360) - 180, g = frame([x - 150, 168 + (i % 3) * 16, spec.p[2] + u], 0, 1), col = wet > 0.4 ? '#c4ccd8' : '#ffffff'; pen.part(g, 'sph', [0, 0, 0], [20, 20, 44], col); pen.part(g, 'sph', [0, 7, 9], [18, 22, 26], col); pen.part(g, 'sph', [0, 4, -12], [18, 18, 26], col); }
          if (wet > 0.05) for (i = 0; i < 40; i++) { var k = (t * 1.3 + hash(i)) % 1; pen.part(frame([x - 8 - hash(i * 3) * 30, y0 + h * (1 - k), z0 + hash(i * 7) * w], 0, 1), 'box', [0, 0, 0], [0.4, 7, 0.4], '#a8c8e8', { a: 0.6 * wet }); }
          if (bow > 0.02) ['#ff5a5a', '#ff9a3a', '#ffe04a', '#5ad06a', '#4a9af0', '#8a5ad8'].forEach(function (col, n) {
            for (var j = 0; j < 9; j++) { var a0 = j / 9 * Math.PI, a1 = (j + 1) / 9 * Math.PI, rr = 92 - n * 5; pen.rod([x - 190, 62 + Math.sin(a0) * rr, spec.p[2] + Math.cos(a0) * rr], [x - 190, 62 + Math.sin(a1) * rr, spec.p[2] + Math.cos(a1) * rr], 5.4, col, { a: 0.8 * bow, m: 'neon' }, 'box'); }
          });
        }
      };
    });
    // planets on threads, turning over the garden
    Rigs.register('dh_mobile', function (spec) {
      var bits = [['sph', 17, '#ffb06a'], ['star', 15, YELLOW], ['sph', 12, '#7ad0ff'], ['crescent', 17, '#fff3b0'], ['rocket', 20, RED], ['sph', 14, '#c8a0ff'], ['skycloud', 19, '#ffffff'], ['star', 12, PINK]];
      return {
        radius: 160,
        draw: function (pen, t) {
          var top = frame(spec.p, 0, 1); pen.part(top, 'cyl', [0, -2, 0], [16, 4, 16], WHITE); pen.part(top, 'cyl', [0, -16, 0], [0.8, 32, 0.8], '#8a8494');
          var f = child(top, [0, -32, 0], Math.sin(t * 0.31) * 0.03, t * 0.16, 0); pen.part(f, 'torus', [0, 0, 0], [66, 8, 66], '#e6bd80'); pen.part(f, 'box', [0, 0, 0], [62, 1.4, 1.4], '#e6bd80'); pen.part(f, 'box', [0, 0, 0], [1.4, 1.4, 62], '#e6bd80');
          bits.forEach(function (b, i) {
            var a = i / bits.length * TAU, len = 20 + (i * 13) % 22, g = child(f, [Math.sin(a) * 31, 0, Math.cos(a) * 31], Math.sin(t * 0.7 + i) * 0.06, t * (i % 2 ? 0.5 : -0.4), Math.cos(t * 0.6 + i) * 0.06);
            pen.part(g, 'cyl', [0, -len / 2, 0], [0.4, len, 0.4], '#ffffff'); pen.part(g, b[0], [0, -len - b[1] / 2, 0], b[0] === 'rocket' ? [7, b[1], 7] : (b[0] === 'sph' ? [b[1], b[1], b[1]] : [b[1], b[1] * 0.9, 3]), b[2]);
            if (i === 2) pen.part(g, 'torus', [0, -len - 6, 0], [21, 4, 21], GOLD, { rx: 0.4 });
          });
        }
      };
    });
    // the bubble machine: round things that catch the light and wander off
    Rigs.register('dh_bubbles', function (spec) {
      var N = 30, LIFE = 19, src = spec.from_p;
      return {
        radius: 320,
        draw: function (pen, t) {
          var f = frame(src, 0, 1); pen.part(f, 'cyl', [0, -2.2, 0], [6, 5, 6], BLUE); pen.part(f, 'cyl', [0, 0.8, 0], [4, 1.2, 4], YELLOW); pen.part(child(f, [0, 3.6, 0], 0, 0, t * 3), 'torus', [0, 0, 0], [5, 5, 5], PINK, { rx: Math.PI / 2 });
          for (var i = 0; i < N; i++) {
            var n = Math.floor(t / LIFE + i / N), k = t / LIFE + i / N - n, s = (1.6 + hash(n * 7 + i * 3.3) * 4.4) * smooth(k * 9), a = hash(n * 3.7 + i) * TAU * 0.8 - 2.6, r = k * (90 + hash(n + i * 9) * 130);
            var p = [src[0] + Math.cos(a) * r + Math.sin(t * 0.5 + i) * 5, src[1] + 4 + k * (34 + hash(i * 5 + n) * 70) + Math.sin(t * 0.8 + i * 2) * 3, src[2] + Math.sin(a) * r + Math.cos(t * 0.4 + i) * 5];
            if (k > 0.985) { if (PP.twinkle) PP.twinkle(pen, p, t, i, '#ffffff', 1.4); continue; }
            var g = frame(p, 0, 1); pen.part(g, 'sph', [0, 0, 0], [s, s * (1 + Math.sin(t * 5 + i) * 0.04), s], ['#bfe8ff', '#ffd0ec', '#d8ffe0', '#fff6c0'][i % 4], { m: 'glass', a: 0.26 }); pen.part(g, 'sph', [s * 0.2, s * 0.24, s * 0.28], [s * 0.2, s * 0.2, s * 0.14], '#ffffff', { m: 'neon', a: 0.9 });
          }
        }
      };
    });

    // ------------------------------------------------ who lives in the house
    function person(pen, f, o) { return PP.person ? PP.person(pen, f, o) : null; }
    function MQ() { return global.Mannequin; }
    Rigs.register('dh_waltz', function (spec, ctx) {
      var played = -99;
      return {
        radius: 50,
        draw: function (pen, t, c) {
          var M = MQ(); if (!M || !PP.seated) return;
          var spin = t * 1.25, f = frame(spec.p, spin, 1), sway = Math.sin(t * 2.5) * 0.09, bob = Math.abs(Math.sin(t * 2.5)) * 0.24; pen.part(f, 'cyl', [0, 0.1, 0], [5.6, 0.2, 5.6], '#f490b4');
          [0, Math.PI].forEach(function (a, i) {
            var g = child(f, [Math.sin(a) * 1.15, 0.2, Math.cos(a) * 1.15], 0, a + Math.PI, 0);
            person(pen, g, { t: t, bob: bob, sway: sway * (i ? -1 : 1), ll: Math.sin(t * 2.5 + a) * 0.24, rl: -Math.sin(t * 2.5 + a) * 0.24, aimL: i ? [0.9, 1.7, 1.6] : [1.9, 2.1, 0.9], aimR: i ? [-1.9, 2.1, 0.9] : [-0.8, 1.2, 1.7], hat: i ? 'tiara' : 'topper', kit: i ? [{ k: 'scarf', c: PINK }] : ['tie'] });
            if (i) pen.part(g, 'cone', [0, 1.5, 0], [3.4, 3, 3.4], '#f07aa8', { a: 1 });
          });
          // the key in the side of the box
          var k = child(frame(spec.p, 0.7, 1), [0, -1, 8], 0, 0, t * 1.1); pen.part(k, 'cyl', [0, 0, -0.4], [0.5, 1.4, 0.5], GOLD, { rx: Math.PI / 2, m: 'metal' }); pen.part(k, 'box', [-0.9, 0, 0.5], [1.5, 1.2, 0.3], GOLD, { m: 'metal' }); pen.part(k, 'box', [0.9, 0, 0.5], [1.5, 1.2, 0.3], GOLD, { m: 'metal' });
          if (t - played > 9 && nearest(c || ctx, spec.p, 26, 8)) { played = t; sound(c || ctx, 'pp_dh_waltz', spec.p, 0.7, 45); }
        }
      };
    });
    /* The doll who is always in another chair: they only move when you are not
       looking.  (Your own screen decides: they are only ever somewhere else.) */
    Rigs.register('dh_doll', function (spec, ctx) {
      var chairs = spec.chairs_path || [], turns = spec.turns || [], n = 0, seen = false, unseen = 0;
      return {
        radius: 900,
        update: function (dt, t, c) {
          var v = (c || ctx || {}).viewer ? (c || ctx).viewer() : null; if (!v || !v.eye || !chairs.length) return;
          var p = chairs[n], dx = p[0] - v.eye[0], dy = p[1] + 2 - v.eye[1], dz = p[2] - v.eye[2], d = Math.hypot(dx, dy, dz) || 1, dir = v.dir || [0, 0, 1];
          var inView = (dx * dir[0] + dy * dir[1] + dz * dir[2]) / d > 0.5 && d < 46;
          if (inView) { seen = true; unseen = 0; } else if (seen) { unseen += dt; if (unseen > 2.5) { n = (n + 1 + Math.floor(hash(Math.floor(t)) * (chairs.length - 1))) % chairs.length; seen = false; unseen = 0; } }
        },
        draw: function (pen, t) {
          if (!PP.seated || !chairs.length || !pen.near) return;
          var p = chairs[n]; if (pen.away(p) > 70) return;
          var f = child(frame(p, (turns[n] || 0) * Math.PI / 2, 1), [0, 0, 0.1], 0, 0, 0);
          person(pen, f, PP.seated(1.75, { t: t, scale: 0.86, hat: 'bonnet', hatColour: '#ffe3ec', band: RED, ll: 0.06, rl: -0.06, aimL: [0.7, 0.5, 1.5], aimR: [-0.7, 0.5, 1.5], tilt: 0.16, kit: [{ k: 'apron', c: '#ffffff' }] }));
        }
      };
    });
    // the doll's house in the doll's house is being searched as well
    Rigs.register('dh_tinies', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!pen.near || !PP.tour || pen.away(spec.p) > 60) return;
          [[0.8, -5, 5, 0], [4.7, -5.4, 1, 9], [8.3, -2.4, 5.4, 4]].forEach(function (q, i) {
            var at = PP.tour([{ p: [q[1], 0, 1.2], dwell: 2.4, face: i === 2 ? -2.6 : 0.4 }, { p: [q[2], 0, 0.6], dwell: 3, face: -0.5 }], t + q[3], 1.1), M = MQ(); if (!M) return;
            var o = at.moving ? PP.stride(at.s * 2, 0.4) : M.idle(t, i); o = M.merge(o, { t: t, scale: 0.5, hat: 'bobby', aimR: [-0.9, 1.5, 1.7], hold: function (pn, h) { pn.part(h, 'box', [0, 0, 0.7], [0.5, 0.6, 1.6], '#3a8ad8'); pn.part(h, 'cyl', [0, 0, 1.7], [0.4, 0.5, 0.4], YELLOW, { rx: Math.PI / 2 }); } });
            person(pen, frame([spec.p[0] + at.p[0], spec.p[1] + q[0], spec.p[2] + at.p[2]], at.yaw, 1), o);
          });
        }
      };
    });
    Rigs.register('dh_nurse', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var M = MQ(); if (!pen.near || !M || !PP.tour) return;
          var pull = Math.max(0, Math.sin(t * 1.4)), f = frame(spec.p, 0, 1);                       // stitching somebody up on the table
          person(pen, f, { t: t, hat: 'waitress', band: RED, kit: [{ k: 'apron', c: '#ffffff' }], lean: 0.18, nod: 0.4, aimL: [0.6, 0.9, 1.7], aimR: [-0.5 - pull * 0.9, 1 + pull * 1.5, 1.5] });
          var hand = Rigs.point(f, [0.5 + pull * 0.9, 3.1 + pull * 1.5, 1.7]), seam = [spec.p[0] + 0.3, spec.p[1] + 3.6, spec.p[2] + 3]; pen.rod(seam, hand, 0.08, RED);
          var b = frame([spec.p[0], spec.p[1] + 3.2, spec.p[2] + 6.6], 0, 1); pen.part(b, 'box', [0, 0.6, 0], [2, 1.2, 3], '#c88a4a'); pen.part(b, 'box', [0, 0.7, -2.4], [1.8, 1.4, 1.6], '#c88a4a'); pen.part(b, 'box', [0, 0.5, 2.6], [1.7, 0.8, 1.8], '#b87a3c'); pen.part(b, 'box', [-0.5, 1.5, -2.4], [0.4, 0.1, 0.4], INK); pen.part(b, 'box', [0.5, 1.5, -2.4], [0.4, 0.1, 0.4], INK);
          var at = PP.tour([0, 1, 2, 3].map(function (i) { return { p: [spec.p[0] - 28 + i * 10 + 4.8, 0, spec.p[2] - 16.6], dwell: 4, face: Math.PI }; }), t, 4), o = at.moving ? PP.stride(at.s, 0.45) : M.idle(t, 5);   // and the doctor on his rounds
          person(pen, frame([at.p[0], spec.p[1], at.p[2]], at.yaw, 1), M.merge(o, { t: t, hat: 'topper', holdL: 'clipboard', aimL: [0.7, 1.3, 1.5], aimR: at.moving ? undefined : [-0.3, 1.4 + Math.sin(t * 9) * 0.06, 1.6], kit: [{ k: 'tie', c: '#3a8a6a' }] }));
        }
      };
    });
    Rigs.register('dh_band', function (spec, ctx) {
      var jobs = ['drum', 'horn', 'cymbals', 'baton'], played = -99;
      var busby = function (pn, top) { pn.part(top, 'rbox', [0, 0.9, 0], [1.9, 2.6, 1.8], '#2a2434'); pn.part(top, 'box', [0, -0.2, 0.95], [0.5, 0.4, 0.06], GOLD, { m: 'metal' }); };
      return {
        radius: 50,
        draw: function (pen, t, c) {
          var M = MQ(); if (!M) return; var beat = Math.sin(t * 7.4);
          jobs.forEach(function (j, i) {
            var a = i * TAU / 4 + 0.4, p = [spec.p[0] + Math.sin(a) * 5.4, spec.p[1], spec.p[2] + Math.cos(a) * 5.4], o = { t: t, hat: busby, scale: 0.9, ll: beat * 0.35, rl: -beat * 0.35, bob: -Math.abs(beat) * 0.06, kit: [{ k: 'vest', c: RED }] };
            if (j === 'drum') { o.aimL = [0.7, 0.9 + Math.max(0, beat) * 0.6, 1.7]; o.aimR = [-0.7, 0.9 + Math.max(0, -beat) * 0.6, 1.7]; }
            if (j === 'horn') { o.aimL = [0.3, 2.4, 1.6]; o.aimR = [-0.2, 2.5, 1.9]; } if (j === 'cymbals') { var w = Math.abs(Math.sin(t * 3.7)); o.aimL = [0.3 + w, 1.6, 1.7]; o.aimR = [-0.3 - w, 1.6, 1.7]; }
            if (j === 'baton') { o.aimR = [-1.1, 3.2 + beat * 0.7, 1.3]; o.hold = 'baton'; }
            var f = frame(p, a + Math.PI + (j === 'baton' ? 0 : 0), 1); person(pen, f, o);
            if (j === 'drum') { pen.part(f, 'cyl', [0, 2.3, 1.9], [2.2, 1.5, 2.2], BLUE); pen.part(f, 'cyl', [0, 3.06, 1.9], [2.3, 0.12, 2.3], WHITE); }
            if (j === 'horn') { pen.part(f, 'cyl', [0, 4, 2.6], [0.3, 3, 0.3], GOLD, { rx: Math.PI / 2 + 0.16, m: 'metal' }); pen.part(f, 'cone', [0, 4.3, 4.3], [1.4, 1.2, 1.4], GOLD, { rx: -Math.PI / 2 + 0.16, m: 'metal' }); }
            if (j === 'cymbals') [-1, 1].forEach(function (s) { pen.part(f, 'cyl', [s * (0.24 + Math.abs(Math.sin(t * 3.7)) * 0.9), 3.3, 1.9], [1.9, 0.14, 1.9], GOLD, { rz: Math.PI / 2, m: 'metal' }); });
          });
          if (t - played > 11 && nearest(c || ctx, spec.p, 28, 8)) { played = t; sound(c || ctx, 'pp_dh_band', spec.p, 0.6, 50); }
        }
      };
    });

    // ------------------------------------------------ toys that go by themselves
    Rigs.register('dh_top', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var run = 24, u = t % run, v = smooth(u / 1.4) * (1 - smooth((u - 17) / 5)), spin = t * 15 * v + Math.floor(t / run), tip = 0.05 + (1 - v) * 0.42, pr = t * (1.2 + v * 1.4);
          var f = child(frame(spec.p, 0, 1), [Math.sin(t * 0.7) * 1.4 * v, 0, Math.cos(t * 0.6) * 1.4 * v], Math.cos(pr) * tip, 0, Math.sin(pr) * tip), g = child(f, [0, 0, 0], 0, spin, 0);
          [[0.5, 0.6, 0.6, '#c4cad2'], [1.5, 3, 1.4, BLUE], [2.9, 6, 1.4, YELLOW], [4.3, 8.4, 1.4, RED], [5.7, 6.4, 1.4, YELLOW], [7.1, 3.4, 1.4, BLUE], [9, 0.8, 3, '#c4cad2']].forEach(function (q) { pen.part(g, 'cyl', [0, q[0], 0], [q[1], q[2], q[1]], q[3], { m: 'metal' }); });
          pen.part(g, 'sph', [0, 10.8, 0], [2, 2, 2], RED); for (var i = 0; i < 6; i++) pen.part(g, 'box', [Math.sin(i * TAU / 6) * 4.1, 4.3, Math.cos(i * TAU / 6) * 4.1], [0.9, 1, 0.9], WHITE);
        }
      };
    });
    Rigs.register('dh_mouse', function (spec) {
      return {
        radius: 40, blocks: true,
        draw: function (pen, t) {
          var pts = spec.route_path, loop = pts.concat([pts[0]]), all = 0, i; for (i = 0; i + 1 < loop.length; i++) all += dist(loop[i], loop[i + 1]);
          var run = t % 15, k = Math.floor(t / 15) * 0.55 + smooth(run / 11) * 0.55, p = along(loop, k % 1), q = along(loop, (k + 0.012) % 1), f = frame(p, Math.atan2(q[0] - p[0], q[2] - p[2]), 1.5), go = run < 11, c = '#a8a4c8';
          f = child(f, [0, go ? Math.abs(Math.sin(t * 24)) * 0.06 : 0, 0], 0, go ? Math.sin(t * 9) * 0.1 : 0, 0);
          pen.part(f, 'box', [0, 0.9, 0], [1.7, 1.4, 2.5], c); pen.part(f, 'box', [0, 1.7, -0.1], [1.2, 0.3, 1.7], '#b8b4d4'); pen.part(f, 'box', [0, 0.8, 1.5], [1.1, 0.9, 0.7], '#b8b4d4'); pen.part(f, 'box', [0, 0.9, 1.95], [0.34, 0.34, 0.3], '#e8779c');
          [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 0.7, 1.9, 0.8], [0.7, 0.8, 0.2], PINK); pen.part(f, 'box', [s * 0.36, 1.2, 1.86], [0.2, 0.26, 0.06], INK); });
          var tail = child(f, [0, 0.6, -1.2], 0, Math.sin(t * 8) * 0.5, 0); pen.part(tail, 'box', [0, 0, -0.9], [0.18, 0.18, 1.9], PINK);
          var key = child(f, [0, 1.9, -0.5], 0, go ? -t * 7 : t * 1.4, 0); pen.part(key, 'box', [0, 0.3, 0], [0.16, 0.7, 0.16], GOLD); pen.part(key, 'box', [0, 0.9, 0], [1.3, 0.6, 0.16], GOLD);
        }
      };
    });
    Rigs.register('dh_plush', function (spec) {
      var who = spec.who, C = { bear: ['#c98f56', '#f0cfa0', '#7a4e2c'], elephant: ['#a8b4dc', '#dfe6fa', '#f0a8c0'], rabbit: ['#f6b6cc', '#fff0f4', '#e8779c'] }[who], off = { bear: 0, elephant: 5, rabbit: 9 }[who], coat = { dec: 'dh_plush', dw: 1 };
      return {
        radius: 70, blocks: true,
        draw: function (pen, t) {
          // going, going... and up with a start
          var u = (t + off) % 15, droop = u < 10.5 ? smooth(u / 10.5) * 0.62 + Math.sin(t * 1.1) * 0.03 : 0.62 * Math.pow(1 - clamp((u - 10.5) / 0.35, 0, 1), 2) - Math.sin(clamp((u - 10.5) / 2, 0, 1) * Math.PI) * 0.16;
          var f = child(frame(spec.p, spec.yaw, 1), [0, 21.6, 0], droop, Math.sin(t * 0.4 + off) * 0.1 * (1 - droop), Math.sin(t * 0.7 + off) * 0.04), awake = u > 10.5 && u < 13.4, i;
          pen.part(f, 'box', [0, 8, 1], [19, 16, 15], C[0], coat);
          if (who === 'elephant') {
            var tr = child(f, [0, 5, 8.4], 0.1, 0, 0); for (i = 0; i < 4; i++) { pen.part(tr, 'box', [0, -2, 0], [5.4 - i * 0.6, 5, 5 - i * 0.5], C[0]); tr = child(tr, [0, -4.4, 0], -0.18 - Math.sin(t * 1.6 + i) * 0.14, 0, 0); }
            [-1, 1].forEach(function (s) { var e = child(f, [s * 9.4, 10, 0], 0, s * (0.5 + Math.sin(t * 1.9 + off) * 0.16), 0); pen.part(e, 'box', [s * 6, -2, 0], [12, 15, 1.8], C[0], coat); pen.part(e, 'box', [s * 6, -2, 1], [8.4, 11, 0.6], C[2]); });
          } else {
            pen.part(f, 'box', [0, 4.4, 9], [9, 6.6, 3.4], C[1]); pen.part(f, 'box', [0, 6.8, 10.9], [3, 2.2, 0.8], C[2]);
            [-1, 1].forEach(function (s) {
              if (who === 'bear') { pen.part(f, 'box', [s * 7, 17.4, 0], [6, 6, 4], C[0]); pen.part(f, 'box', [s * 7, 17.2, 2.1], [3.4, 3.4, 0.5], C[1]); }
              else { var e = child(f, [s * 5, 15.6, 0], droop * 1.1, 0, s > 0 ? 0.1 : -0.1); pen.part(e, 'box', [0, 7, 0], [5, 14, 2.6], C[0], coat); pen.part(e, 'box', [0, 7, 1.4], [2.8, 11, 0.4], C[2]); var tip = child(e, [0, 14, 0], s > 0 ? droop * 1.6 + 0.5 : 0, 0, 0); pen.part(tip, 'box', [0, 3, 0], [4.8, 6.4, 2.5], C[0]); }
            });
          }
          [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 4.8, 10.4, 8.7], awake ? [2.6, 2.8, 0.5] : [3, 0.7, 0.5], INK); if (awake) pen.part(f, 'box', [s * 4.8 - 0.5, 11.1, 9], [0.8, 0.8, 0.2], '#ffffff'); });
          [[-4, 2], [0, 3.4], [4, 2]].forEach(function (p) { pen.part(f, 'box', [p[0], 16.9 + p[1] / 2, 4], [3.6, p[1] + 1.6, 1], GOLD); }); pen.part(f, 'box', [0, 16.6, 1], [13, 1.6, 8], GOLD);        // a paper crown, for the party
          if (u > 3 && u < 10) for (i = 0; i < 3; i++) {                                                                         // z, z, z
            var k = (t * 0.28 + i / 3) % 1, g = child(frame(Rigs.point(f, [9 + k * 7, 17 + k * 12, 6]), spec.yaw, 0.6 + k * 1.3), [0, 0, 0], 0, 0, Math.sin(t * 2 + i) * 0.2), o = { a: 1 - k, m: 'neon' };
            pen.part(g, 'box', [0, 1, 0], [2.2, 0.5, 0.5], '#8a7ac8', o); pen.part(g, 'box', [0, -1, 0], [2.2, 0.5, 0.5], '#8a7ac8', o); pen.part(child(g, [0, 0, 0], 0, 0, 0.78), 'box', [0, 0, 0], [2.3, 0.5, 0.5], '#8a7ac8', o);
          }
        }
      };
    });
    Rigs.register('dh_marbles', function (spec, ctx) {
      var pts = spec.chute_path || [], all = 0, N = 11, V = 19, i, clack = 0; for (i = 0; i + 1 < pts.length; i++) all += dist(pts[i], pts[i + 1]);
      return {
        radius: 70,
        draw: function (pen, t, c) {
          var f = frame([spec.p[0], 1.6, spec.p[2]], t * 2.2, 1); for (i = 0; i < 9; i++) pen.part(f, 'spiral', [0, 2.4 + i * 4.7, 0], [3.6, 4.7, 3.6], '#e6bd80');      // the screw
          for (i = 0; i < N; i++) {
            var s = (t * V + i * all / N) % all, p = along(pts, s / all), g = child(frame([p[0], p[1] + 1.2, p[2]], i, 1), [0, 0, 0], t * 9 + i, 0, 0);
            pen.part(g, 'sph', [0, 0, 0], [2.4, 2.4, 2.4], ['#7ad0ff', '#ff9a5a', '#9af0a0', '#f07ab0', '#ffe06a', '#c8a0ff'][i % 6], { m: 'metal' }); pen.part(g, 'sph', [0, 0.1, 0.4], [1, 1.9, 1.9], TOYS[(i * 5) % 6]);
          }
          if (Math.floor(t * 2) !== clack) { clack = Math.floor(t * 2); if (clack % 3 === 0) sound(c || ctx, 'pp_dh_marble', spec.p, 0.6, 40); }
        }
      };
    });
    // a hundred and... well, forty-six dominoes, stood along the books; down they go; and up
    Rigs.register('dh_dominoes', function (spec) {
      var n = 46, x0 = spec.x0, x1 = spec.x1;
      return {
        radius: 130,
        draw: function (pen, t) {
          var u = t % 26, wave = u < 7 ? u / 7 : (u < 13 ? 1.2 : (u < 21 ? 1.2 - (u - 13) / 8 * 1.25 : -0.1));
          for (var i = 0; i < n; i++) {
            var k = i / n, d = clamp((wave - k) * 14, 0, 1), a = (u < 13 ? d * d : smooth(d)) * 1.08, x = x0 + (x1 - x0) * k, f = child(frame([x, spec.p[1] + 0.02, spec.p[2]], 0, 1), [0.35, 0, 0], 0, 0, -a);
            pen.part(f, 'box', [-0.35, 1.9, 0], [0.7, 3.8, 2], i % 9 === 4 ? RED : '#2e2840'); if (pen.near) { pen.part(f, 'box', [-0.35, 1.9, 0.02], [0.74, 0.16, 1.7], GOLD); pen.part(f, 'box', [-0.35, 2.9, 1.01], [0.4, 0.4, 0.04], WHITE); }
          }
        }
      };
    });

    // ------------------------------------------------ small things, in corners
    Rigs.register('dh_dust', function (spec, ctx) {
      var all = []; for (var i = 0; i < 6; i++) all.push({ h: [spec.p[0] + (hash(i * 3) - 0.5) * 40, 0, spec.p[2] + (hash(i * 7) - 0.5) * 70], p: null, hop: hash(i), yaw: hash(i * 5) * TAU, s: 0.7 + hash(i * 11) * 0.7 });
      return {
        radius: 70, blocks: true,
        update: function (dt, t, c) {
          all.forEach(function (b, i) {
            if (!b.p) b.p = b.h.slice(); var q = nearest(c || ctx, b.p, 13, 8), tx = b.h[0] + Math.sin(t * 0.13 + i * 2) * 9, tz = b.h[2] + Math.cos(t * 0.11 + i * 3) * 9;
            if (q) { tx = b.p[0] + (b.p[0] - q.p[0]) * 3; tz = b.p[2] + (b.p[2] - q.p[2]) * 3; } tx = clamp(tx, spec.p[0] - 25, spec.p[0] + 25); tz = clamp(tz, spec.p[2] - 48, spec.p[2] + 46);
            var dx = tx - b.p[0], dz = tz - b.p[2], d = Math.hypot(dx, dz); if (d > 0.6) { var v = Math.min(d, (q ? 13 : 3.4) * dt); b.p[0] += dx / d * v; b.p[2] += dz / d * v; b.yaw = Rigs.approachAngle(b.yaw, Math.atan2(dx, dz), 8, dt); b.hop += dt * (q ? 4.4 : 1.9); }
          });
        },
        draw: function (pen, t) {
          all.forEach(function (b, i) {
            if (!b.p) return; var up = Math.abs(Math.sin(b.hop * Math.PI)) * 1.5, f = frame([b.p[0], up * b.s, b.p[2]], b.yaw, b.s), g = '#c0bac8';
            pen.part(f, 'box', [0, 1, 0], [2.2, 1.7, 2.6], g); pen.part(f, 'box', [0, 1.9, -0.2], [1.6, 0.5, 1.8], '#d0cad6'); pen.part(f, 'box', [0, 1.4, 1.5], [1.4, 1.2, 0.7], '#d0cad6'); pen.part(f, 'box', [0, 1, -1.5], [0.9, 0.9, 0.5], WHITE);
            [-1, 1].forEach(function (s) { pen.part(child(f, [s * 0.5, 2, 1], -0.2 - up * 0.3, 0, s * 0.12), 'box', [0, 0.8, 0], [0.4, 1.7, 0.3], '#a8a2b2'); pen.part(f, 'box', [s * 0.4, 1.6, 1.88], [0.22, 0.26, 0.05], INK); pen.part(f, 'box', [s * 1.14, 0.9 + Math.sin(t + i) * 0.1, 0.2], [0.24, 0.9, 1.4], '#b4aebe'); });
          });
        }
      };
    });
    // something lives in the slipper.  it is more frightened of you
    Rigs.register('dh_eyes', function (spec, ctx) {
      var shy = 0;
      return {
        radius: 30, blocks: true,
        update: function (dt, t, c) { shy = approach(shy, nearest(c || ctx, spec.p, 13, 8) ? 1 : 0, 5, dt); },
        draw: function (pen, t) {
          var f = frame([spec.p[0] + Math.sin(t * 0.5) * 1.2, spec.p[1] - shy * 3.4, spec.p[2]], 0, 1), blink = Math.sin(t * 1.3) > 0.97 ? 0.1 : 1; if (shy > 0.95) return;
          pen.part(f, 'box', [0, -1.6, -1.4], [5.4, 4.6, 2.4], '#5a4a8a'); pen.part(f, 'box', [-1.8, 1.4, -1.4], [1, 1.8, 0.8], '#5a4a8a'); pen.part(f, 'box', [1.8, 1.4, -1.4], [1, 1.8, 0.8], '#5a4a8a');
          [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 1.2, -0.6, -0.1], [1.9, 1.9 * blink, 0.3], '#f6ffb0', { m: 'neon' }); if (blink > 0.5) pen.part(f, 'box', [s * 1.2 + Math.sin(t * 0.5) * 0.3, -0.7, 0.1], [0.7, 1, 0.1], INK); });
        }
      };
    });
    Rigs.register('dh_ducks', function (spec) {
      return {
        radius: 40, blocks: true,
        draw: function (pen, t) {
          for (var i = 0; i < 4; i++) {
            var a = t * 0.22 + i * 0.62, p = [spec.p[0] + Math.cos(a) * 9, spec.p[1], spec.p[2] + Math.sin(a) * 5.2], f = frame(p, Math.atan2(-Math.sin(a) * 9, Math.cos(a) * 5.2), i ? 0.66 : 1.1), nod = child(f, [0, 1.5, 1], Math.max(0, Math.sin(t * 2 + i)) * 0.3, 0, 0);
            pen.part(f, 'box', [0, 0.8, 0], [1.6, 1.3, 2.6], YELLOW); pen.part(f, 'box', [0, 1.3, -1.5], [1, 0.6, 0.6], YELLOW); pen.part(f, 'box', [-0.9, 1, -0.1], [0.2, 0.8, 1.5], '#ffe07a'); pen.part(f, 'box', [0.9, 1, -0.1], [0.2, 0.8, 1.5], '#ffe07a');
            pen.part(nod, 'box', [0, 0.7, 0], [1.1, 1.2, 1.1], YELLOW); pen.part(nod, 'box', [0, 0.6, 0.8], [0.7, 0.3, 0.6], ORANGE); pen.part(nod, 'box', [-0.56, 0.9, 0.2], [0.06, 0.24, 0.24], INK); pen.part(nod, 'box', [0.56, 0.9, 0.2], [0.06, 0.24, 0.24], INK);
            var k = (t * 0.6 + i / 4) % 1; pen.part(f, 'box', [0, 0.02, -2 - k * 2], [1.6 + k * 2, 0.04, 0.2], '#ffffff', { a: 0.6 * (1 - k) });
          }
        }
      };
    });
    function hands(pen, x, y, z, yaw, r, h, m, s) {
      var f = frame([x, y, z], yaw, 1);
      [[h, 0.52, 0.16, INK], [m, 0.8, 0.11, INK], [s, 0.86, 0.05, RED]].forEach(function (q, i) { if (q[0] === null) return; pen.part(child(f, [0, 0, 0.1 * r + i * 0.04 * r], 0, 0, -q[0] * TAU), 'box', [0, r * q[1] / 2 - r * 0.06, 0], [r * q[2], r * q[1], 0.04 * r], q[3]); });
      pen.part(f, 'cyl', [0, 0, 0.14 * r], [r * 0.16, 0.06 * r, r * 0.16], GOLD, { rx: Math.PI / 2, m: 'metal' });
    }
    Rigs.register('dh_clocks', function (spec) {                       // every watch is sure, and no two agree
      return { radius: 900, draw: function (pen, t) { (spec.faces || []).forEach(function (c, i) { if (pen.away(c) > 110) return; var m = t / 60 * (1 + i * 0.7) + hash(i * 9) * 720; hands(pen, c[0], c[1], c[2], c[3], c[4], (m / 720) % 1, (m / 60) % 1, Math.floor(t) % 60 / 60); }); } };
    });
    Rigs.register('dh_wallclock', function (spec) {                    // five to seven.  it is always five to seven
      return {
        radius: 90,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1); pen.part(f, 'cyl', [0, 0, 0.6], [45, 3, 45], RED, { rx: Math.PI / 2 }); pen.part(f, 'disc', [0, 0, 2.4], [39, 39, 1], WHITE, { dec: 'dh_watch' });
          var tick = Math.floor(t) % 2, slip = (t % 1) < 0.1 ? 0.004 : 0; hands(pen, spec.p[0], spec.p[1], spec.p[2] + 2.4, 0, 19, 6.92 / 12, 55 / 60 + slip, (54 + tick * 0.5) / 60); var p = child(f, [0, -20, 0.8], 0, 0, Math.sin(t * Math.PI) * 0.3); pen.part(p, 'box', [0, -9, 0], [1.4, 18, 0.6], GOLD); pen.part(p, 'heart', [0, -19, 0], [10, 10, 1.6], '#e8779c');
          [-1, 1].forEach(function (s) { pen.part(f, 'sph', [s * 15, 23, 0.6], [15, 12, 5], GOLD, { m: 'metal' }); });
        }
      };
    });
    Rigs.register('dh_bowl', function (spec) {                         // somebody else who cannot believe the size of things
      return {
        radius: 60, blocks: true,
        draw: function (pen, t) {
          var a = t * 0.5, look = smooth(Math.sin(t * 0.23) * 3 - 1.4), p = [spec.p[0] + Math.cos(a) * 7 * (1 - look) - 5 * look, spec.p[1] + Math.sin(t * 0.7) * 2.4, spec.p[2] + Math.sin(a) * 7 * (1 - look)], f = frame(p, mix(Math.atan2(-Math.sin(a), Math.cos(a)), -Math.PI / 2, look), 1), wag = Math.sin(t * 6) * 0.4;
          pen.part(f, 'box', [0, 0, 0], [4.4, 6, 8.4], ORANGE); pen.part(f, 'box', [0, 0, 4.8], [3.4, 4.2, 2], '#ffb05a'); pen.part(f, 'box', [0, 3.8, -0.6], [0.6, 2.4, 4.4], RED); [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 2.2, 1, 3.4], [0.5, 1.9, 1.9], WHITE); pen.part(f, 'box', [s * 2.5, 1, 3.6], [0.3, 1, 1], INK); pen.part(child(f, [s * 2.2, -1, 0.6], 0, 0, s * (0.6 + wag * 0.5)), 'box', [s * 1.2, 0, 0], [2.4, 0.5, 2], '#ffb05a'); });
          var tail = child(f, [0, 0, -4], 0, wag, 0); pen.part(tail, 'box', [0, 1.6, -2.4], [0.7, 3.6, 4.6], RED); pen.part(tail, 'box', [0, -1.4, -2], [0.7, 2.8, 3.8], ORANGE);
          for (var i = 0; i < 4; i++) { var k = (t * 0.4 + i / 4) % 1; pen.part(frame([p[0] + Math.sin(i * 5) * 1.5, p[1] + 3 + k * 8, p[2] + 4], 0, 1), 'box', [0, 0, 0], [0.8, 0.8, 0.8], '#ffffff', { a: 0.6 * (1 - k) }); }
        }
      };
    });
    Rigs.register('dh_drip', function (spec, ctx) {
      var fell = 0;
      return {
        radius: 30,
        draw: function (pen, t, c) {
          var u = (t * 0.45) % 1, y = u < 0.55 ? 0 : -Math.pow((u - 0.55) / 0.45, 2) * 7.8, n = Math.floor(t * 0.45), s = u < 0.55 ? 0.24 + u * 0.7 : 0.6;
          pen.part(frame([spec.p[0], spec.p[1] - 0.6 + y, spec.p[2]], 0, 1), 'sph', [0, 0, 0], [s, s * 1.4, s], '#8ad4f4', { m: 'glass', a: 0.9 }); pen.part(frame([spec.p[0], spec.p[1] - 8.14, spec.p[2]], 0, 1), 'cyl', [0, 0, 0], [5 + u * 1.4, 0.05, 4 + u], '#8ad4f4', { m: 'glass', a: 0.5 });
          if (n !== fell) { fell = n; sound(c || ctx, 'pp_dh_drip', spec.p, 0.7, 34); }
        }
      };
    });
    Rigs.register('dh_jack', function (spec, ctx) {
      var out = 0, v = 0, popped = -99;
      return {
        radius: 40,
        update: function (dt, t, c) {
          var q = nearest(c || ctx, spec.p, 11, 8), want = q || t - popped < 3 ? 1 : 0; if (q && t - popped > 9) { popped = t; v = 9; sound(c || ctx, 'pp_dh_pop', spec.p, 1, 60); }
          v += ((want - out) * 60 - v * 5) * dt; out = Math.max(0, out + v * dt);
        },
        draw: function (pen, t) {
          var f = frame([spec.p[0], spec.p[1] + 6, spec.p[2]], 0, 1); pen.part(child(f, [0, 0, -3], -Math.min(1, out) * 1.9, 0, 0), 'box', [0, 0.25, 3], [6.2, 0.5, 6.2], PURPLE); if (out < 0.03) return;
          var h = out * 8, sway = Math.sin(t * 5) * 0.16 * out, g = child(f, [0, 0, 0], 0, 0, sway); for (var i = 0; i < 6; i++) pen.part(g, 'torus', [0, h * (i + 0.5) / 6, 0], [3.2, 2.6, 3.2], '#c4cad2', { m: 'metal' });
          var hd = child(g, [0, h, 0], 0, Math.sin(t * 2) * 0.4, -sway); pen.part(hd, 'cyl', [0, 0.4, 0], [5, 0.9, 5], WHITE); pen.part(hd, 'rhead', [0, 2.8, 0], [4, 3.9, 3.8], SKIN); pen.part(hd, 'sph', [0, 2.6, 2], [0.9, 0.9, 0.9], RED); pen.part(hd, 'cone', [0, 6, 0], [3.4, 3.4, 3.4], BLUE); pen.part(hd, 'sph', [0, 7.8, 0], [1, 1, 1], YELLOW);
          [-1, 1].forEach(function (s) { pen.part(hd, 'sph', [s * 2.3, 3.8, 0], [1.8, 1.8, 1.8], ORANGE); pen.part(child(g, [s * 1.4, h - 1, 0], 0, 0, s * (1.1 + Math.sin(t * 9) * 0.5)), 'box', [0, -1.6, 0], [0.8, 3.2, 0.8], PURPLE); });
        }
      };
    });
    Rigs.register('dh_flags', function (spec) {
      return { radius: 900, draw: function (pen, t) { (spec.poles_path || []).forEach(function (p, n) { if (pen.away(p) > 260) return; var f = frame(p, 0.3, 1); pen.part(f, 'cyl', [0, 3, 0], [0.4, 7, 0.4], WHITE); for (var i = 0; i < 5; i++) pen.part(f, 'box', [0.8 + i * 1.1, 5 + Math.sin(t * 5 - i) * 0.14 * i, Math.cos(t * 4 - i) * 0.16 * i], [1.1, 2.6 - i * 0.44, 0.12], [RED, YELLOW, BLUE][n % 3]); }); } };
    });
    Rigs.register('dh_lights', function (spec) {                       // fairy lights across the attic
      return { radius: 90, draw: function (pen, t) { (spec.from_path || []).forEach(function (a, n) { var b = spec.to_path[n], m = Math.round(dist(a, b) / 2.6), last = a; for (var i = 1; i <= m; i++) { var p = mix3(a, b, i / m); p[1] -= Math.sin(i / m * Math.PI * 4) * Math.sin(i / m * Math.PI * 4) * 1.5; pen.rod(last, p, 0.1, '#3a6a4a', null, 'box'); last = p; if (i < m) pen.part(frame(p, 0, 1), 'sph', [0, -0.4, 0], [0.6, 0.8, 0.6], TOYS[i % 6], { m: 'neon', a: 0.55 + 0.45 * Math.sin(t * 3 + i * 1.7) }); } }); } };
    });
  }

  // ================================================== the twist's client half
  /* The rules say once where a go starts, where it ends and when (``reach``);
     the hand, what is in it and who is in it all follow from that. */
  HAND.now = function () { return (global.performance || Date).now() / 1000; };
  var IN_PALM = [[-2.4, 0.8], [2.4, 0.6], [0, -2.2]];
  /* Seconds since the hand closed, or -1: it has not, or has let go. */
  function riding(g) { var r = g && !g.let ? HAND.now() - g.t0 - g.show : -1; return r >= 0 && r < g.carry ? r : -1; }
  if (global.PPTwists) {
    global.PPTwists.register('hand', {
      reset: function () { HAND.go = null; },
      warn: function () {
        var self = this, p = this.extra().little || this.eye();
        this.banner('PLAYTIME!', 'The Little One is leaning in...', 'area', 2800);
        this.play('pp_dh_giggle', p, 2); this.sound2d('pp_dh_giggle', 0.5);
        global.setTimeout(function () { if (self.phase() === 'warn') self.sound2d('pp_dh_clap', 0.6); }, 1100);
      },
      off: function () { this.sound2d('pp_dh_lullaby', 0.7); },
      messages: {
        reach: function (m) {
          var l = this.extra().little || m.a;
          HAND.go = { t0: HAND.now() - (m.late || 0), show: m.show, carry: m.carry, a: m.a, b: m.b, via: m.via, r: m.r, n: m.n,
                      side: (m.a[0] + m.b[0]) / 2 >= l[0] ? 1 : -1, who: [], what: [] };
          this.play('pp_dh_whoosh', m.a, 1.2);
        },
        grab: function (m) {
          var g = HAND.go, live = this.live(), self = this;
          if (!g) return;
          g.who = m.who || [];
          g.what = (m.what || []).map(function (q) {
            var from = null;
            live.forEach(function (d) { if (d.i === q[0]) from = d.p; });
            return { k: q[1], q: q[2], from: from || g.a };
          });
          this.play('pp_dh_grab', g.a, 1.3);
          this.burst([g.a[0], g.a[1] + 2, g.a[2]], '#fff0b0', 12);
          if (g.who.some(function (id) { return self.isMe(id); })) this.banner('WHEEEE!', 'Hold on, or press E to wriggle free', 'good', 2200);
        },
        drop: function (m) {
          if (HAND.go) { HAND.go.who = []; HAND.go.what = []; }
          this.play('pp_dh_plop', m.p, 1.3);
          if (m.some) this.burst([m.p[0], m.p[1] + 1.5, m.p[2]], '#ffd75a', 16);
        },
        tickled: function (m) {
          var g = HAND.go;
          this.play('pp_dh_giggle', m.p, m.over ? 1.6 : 0.8);
          this.burst(m.p, '#ff8ab4', 10);
          if (m.over && g) { g.let = HAND.now(); g.letAt = m.p; g.who = []; g.what = []; }
        },
        wriggle: function (m) {
          if (HAND.go) HAND.go.who = HAND.go.who.filter(function (id) { return String(id) !== String(m.id); });
          this.play('pp_dh_plop', m.p, 0.9);
        },
        flicked: function () { this.flash('#ffe0d0', 220); this.say('FLICKED! Keep out of the ring.', 'bad'); this.sound2d('pp_dh_grab', 1); }
      },
      hud: function (st) {
        var phase = this.phase(), me = this.me();
        if (phase === 'idle') return 'playtime comes round: mind the giant hand';
        if (phase === 'warn') return '<b>PLAYTIME</b> in ' + Math.ceil(this.left()) + 's &bull; they are leaning in';
        if (me.ride) return '<b>UP, UP AND AWAY</b> &bull; E: wriggle free';
        if (me.ring) return this.amHider() ? '<b>YOU ARE IN THE RING</b> &bull; run, or sit tight and ride' : '<b>YOU ARE IN THE RING</b> &bull; get out, or be flicked';
        if (!st || !st.n) return '<b>PLAYTIME</b>';
        return '<b>PLAYTIME ' + st.n + '/' + st.of + '</b> &bull; ' + (st.to ? 'things went to <b>' + this.esc(st.to) + '</b>' :
          'the hand is at <b>' + this.esc(st.room) + '</b>' + (this.amHider() ? '' : ' (3 pops tickle it)'));
      },
      /* A rider is in the palm, whatever path their feet are said to take. */
      pose: function (id, parts, pos) {
        var g = HAND.go, r = riding(g), n = -1;
        if (r < 0 || !HAND.palm) return parts;
        g.who.forEach(function (w, i) { if (String(w) === String(id)) n = i; });
        if (n < 0) return parts;
        var k = smooth(r / 0.4) * (1 - smooth((r - g.carry + 0.35) / 0.35)), off = IN_PALM[n] || IN_PALM[2];
        var dx = (HAND.palm[0] + off[0] - pos[0]) * k, dy = (HAND.palm[1] - 4.6 - pos[1]) * k, dz = (HAND.palm[2] + off[1] - pos[2]) * k;
        return parts.map(function (q) {
          var c = {};
          for (var f in q) c[f] = q[f];
          c.p = [q.p[0] + dx, q.p[1] + dy, q.p[2] + dz];
          return c;
        });
      },
      /* A popper's tracer ends at the hand. */
      ray: function (origin, dir, far) {
        var at = HAND.palm, d = at && HAND.go ? this.rayAt(origin, dir, [at[0], at[1] - 5.5, at[2]], [16, 11, 17]) : null;
        return d !== null && d < far ? d : far;
      },
      sky: function () { return this.phase() === 'idle' ? null : { top: '#ffdcc4', horizon: '#ffc8dc', tint: '#ffe6cc' }; },
      veil: function () {
        var me = this.me();
        if (me.ride) return { bg: 'radial-gradient(ellipse at 50% 46%, rgba(255,214,190,0) 54%, rgba(244,178,150,0.9) 100%)', a: 0.85 };
        if (me.ring && HAND.go) return { bg: 'radial-gradient(ellipse at 50% 50%, rgba(40,20,60,0) 30%, rgba(40,20,60,0.85) 100%)', a: smooth((HAND.now() - HAND.go.t0) / HAND.go.show) * 0.9 };
        return null;
      },
      draw: function (renderer, dt, time) {
        var g = HAND.go, self = this, i;
        if (!g || !Rigs) return;
        var T = HAND.now() - g.t0, r = riding(g);
        if (T < g.show && !g.let) {
          // the ring: dashes going round on the floor, a fence of light, and the shadow of what is coming
          var pen = this.pen(renderer), k = clamp(T / g.show, 0, 1), y = g.a[1] + 0.14, f = frame([g.a[0], y, g.a[2]], time * 0.9, 1), N = 26, beat = 0.6 + 0.4 * Math.sin(T * (6 + k * 16));
          pen.part(f, 'cyl', [0, 0.02, 0], [5 + k * 11, 0.05, 5 + k * 11], '#2a1838', { a: 0.2 + k * 0.36 });
          for (i = 0; i < N; i++) {
            var a = i / N * TAU, d = child(f, [Math.sin(a) * g.r, 0.06, Math.cos(a) * g.r], 0, a + Math.PI / 2, 0), c = i % 2 ? '#ffe04a' : '#ff5a9a';
            pen.part(d, 'box', [0, 0.06, 0], [0.9, 0.16, 1.5], c, { m: 'neon' });
            pen.part(d, 'box', [0, 2.4, 0], [0.12, 4.6, 1.5], c, { m: 'neon', a: 0.1 + 0.16 * beat * k });
          }
          for (i = 0; i < 4; i++) {                                   // and four arrows, in and down
            var b = i / 4 * TAU, e = child(frame([g.a[0], y, g.a[2]], 0, 1), [Math.sin(b) * (g.r + 2.4 - beat * 1.4), 0.1, Math.cos(b) * (g.r + 2.4 - beat * 1.4)], 0, b + Math.PI, 0);
            pen.part(e, 'wedge', [0, 0.1, 0.4], [2.2, 0.24, 1.8], '#ffffff', { m: 'neon' }); pen.part(e, 'box', [0, 0.12, -1], [0.9, 0.2, 1.4], '#ffffff', { m: 'neon' });
          }
        }
        if (r >= 0 && HAND.palm) {
          g.what.forEach(function (w, n) {
            var off = IN_PALM[g.who.length + n] || IN_PALM[2], to = [HAND.palm[0] + off[0], HAND.palm[1] - 4.8, HAND.palm[2] + off[1]];
            self.drawKind(renderer, w.k, w.q, mix3(w.from, to, smooth(r / 0.4)), { yaw: 0.3 + n * 1.4 + Math.sin(time * 2 + n) * 0.2, lean: Math.sin(time * 3 + n * 2) * 0.16, roll: Math.cos(time * 2.6 + n) * 0.16 });
          });
        }
      }
    });
  }

  // ==== arrival and picture ====
  // (short stand-ins: the arrival scene and the world-page picture)
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, seg = K.seg;
    Intro.register('pp_dollhouse', {
      name: NAME, tagline: 'Somebody wants to play. With you.', accent: ACCENT,
      cues: [[3.3, 'slam', 0.3]], shakes: [[3.3, 3, 0.25]], tagY: 660, tagAt: 3.9,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        ctx.fillStyle = '#bfe5f4'; ctx.fillRect(0, 0, VW, VH);
        ctx.fillStyle = '#dca866'; ctx.fillRect(0, 700, VW, VH - 700);
        ctx.fillStyle = '#f8a8c2'; ctx.fillRect(400, 220, 800, 500);
        ['#a6e8cc', '#fff0a4', '#2f8c8c', '#d6c4f6', '#fbf0d6', '#ffd3de', '#aadcf6', '#fff0a4', '#ffd4b0'].forEach(function (c, i) {
          if (t < 0.5 + i * 0.25) return;
          ctx.fillStyle = c; ctx.fillRect(424 + (i % 3) * 256, 560 - Math.floor(i / 3) * 160, 240, 144);
        });
        ctx.fillStyle = '#8a96e6'; ctx.beginPath(); ctx.moveTo(360, 224); ctx.lineTo(800, 60); ctx.lineTo(1240, 224); ctx.closePath(); ctx.fill();
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase(), k = K.outBack(seg(t, 3.1, 3.6), 1.6);
        if (k <= 0) return;
        ctx.save(); ctx.translate(800, 420); ctx.scale(k, k);
        var size = K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 92, 1150, 0.05);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = ACCENT; ctx.fillRect(-640, -size * 0.8, 1280, size * 1.6);
        ctx.fillStyle = '#ffffff'; ctx.fillText(name, 0, 4);
        ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pp_dollhouse', {
      sky: { top: '#8fd0f8', horizon: '#fdf1dc', sun: [-0.42, 0.62, 0.66], clouds: 0.3, tint: '#fff0d0' },
      camera: [[8, 11, 26], [0, 6, 0], 46],
      build: function (parts, k) {
        k.box([0, -0.25, 0], [90, 0.5, 70], '#5fc25c');
        k.box([0, 7, -4.4], [22, 14, 0.6], '#f8a8c2'); k.box([-11, 7, -1], [0.6, 14, 7], '#f8a8c2'); k.box([11, 7, -1], [0.6, 14, 7], '#f8a8c2');
        ['#a6e8cc', '#fff0a4', '#2f8c8c', '#d6c4f6', '#fbf0d6', '#ffd3de', '#aadcf6', '#fff0a4', '#ffd4b0'].forEach(function (c, i) {
          k.box([-7.2 + (i % 3) * 7.2, 2.4 + Math.floor(i / 3) * 4.6, -4], [7, 4.4, 0.4], c);
        });
        for (var f = 1; f < 4; f++) k.box([0, f * 4.6, -1], [21.6, 0.3, 6.8], '#fdfaf2');
        k.box([0, 15, -2], [23, 1.4, 6], '#8a96e6'); k.box([0, 16.4, -2.6], [23, 1.4, 3.6], '#7482d8');
      }
    });
  }
})(window);
