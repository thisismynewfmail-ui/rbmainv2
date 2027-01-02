/* The Dead Letter Office (Prop Panic) -- the place's own client script: the
   prints on its walls, its sounds, its moving scenery and its twist's client
   half (app/game/maps/events/prop_panic/postoffice.py builds the palace,
   app/game/worlds/area_rules/prop_panic/postoffice.py runs the deliveries). */
(function (global) {
  'use strict';
  var NAME = 'The Dead Letter Office', ACCENT = '#d8281f';
  var TAU = Math.PI * 2;
  var RED = '#d8281f', RED_DK = '#9c1a18', BRASS = '#dca437', BRASS_DK = '#a87a24', GOLD = '#f2c84a', INK = '#20232c';
  var CREAM = '#fff0d2', TILE = '#fff9ec', TEAL = '#17808a', NAVY = '#1f3266', PAPER = '#c9985c', STRING = '#f6ead0';
  var WARM = '#ffd27a', LAMP = '#ffe6ac', SNOW = '#f4f8ff', SLATE = '#3b4252', IRON = '#4a5160', OAK = '#a4703c', WALNUT = '#6a3f24';

  // =============================================================== prints
  var T = global.Textures;
  if (T && T.registerPainter) {
    var S = 128;
    var seeded = function (seed) {
      var s = seed;
      return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
    };
    var text = function (c, str, x, y, font, colour, align) {
      c.font = font; c.fillStyle = colour; c.textAlign = align || 'center'; c.textBaseline = 'middle'; c.fillText(str, x, y);
    };
    var pic = T.registerPainter;

    // the light a lamp lays on a floor, and the fan a sconce throws up a wall
    pic('po_pool', function (c) {
      var g = c.createRadialGradient(64, 64, 2, 64, 64, 62);
      g.addColorStop(0, 'rgba(255,214,140,0.50)'); g.addColorStop(0.45, 'rgba(255,200,116,0.24)'); g.addColorStop(1, 'rgba(255,190,100,0)');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
    });
    pic('po_cool', function (c) {
      var g = c.createRadialGradient(64, 64, 2, 64, 64, 62);
      g.addColorStop(0, 'rgba(170,214,255,0.42)'); g.addColorStop(0.5, 'rgba(140,190,255,0.18)'); g.addColorStop(1, 'rgba(120,170,255,0)');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
    });
    pic('po_fan', function (c) {
      for (var i = -3; i <= 3; i++) {
        var a = i * 0.27, w = 0.115;
        var g = c.createRadialGradient(64, 126, 4, 64, 126, 122);
        g.addColorStop(0, 'rgba(255,226,160,0.62)'); g.addColorStop(0.5, 'rgba(255,206,124,0.26)'); g.addColorStop(1, 'rgba(255,196,110,0)');
        c.fillStyle = g; c.beginPath(); c.moveTo(64, 126);
        c.lineTo(64 + Math.sin(a - w) * 124, 126 - Math.cos(a - w) * 124); c.lineTo(64 + Math.sin(a + w) * 124, 126 - Math.cos(a + w) * 124);
        c.closePath(); c.fill();
      }
    });
    // a lit window as the street sees it
    pic('po_window', function (c) {
      var g = c.createLinearGradient(0, 0, 0, S);
      g.addColorStop(0, 'rgba(255,196,96,0.94)'); g.addColorStop(0.55, 'rgba(255,220,140,0.90)'); g.addColorStop(1, 'rgba(255,178,84,0.94)');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      c.fillStyle = 'rgba(150,80,30,0.45)';
      c.fillRect(10, 78, 22, 50); c.fillRect(36, 92, 16, 36); c.fillRect(88, 70, 28, 58); c.beginPath(); c.arc(70, 88, 9, 0, TAU); c.fill(); c.fillRect(60, 96, 20, 32);
      c.fillStyle = 'rgba(120,64,22,0.95)';
      c.fillRect(61, 0, 6, S); c.fillRect(0, 40, S, 5); c.fillRect(29, 0, 4, 42); c.fillRect(95, 0, 4, 42);
      c.fillStyle = 'rgba(255,255,255,0.75)'; c.fillRect(0, 122, S, 6); c.beginPath(); c.moveTo(0, 128); c.lineTo(0, 104); c.quadraticCurveTo(14, 122, 40, 128); c.fill();
    });
    // ------------------------------------------------ on the parcels
    pic('po_label', function (c) {
      c.fillStyle = TILE; c.fillRect(0, 0, S, S); c.strokeStyle = RED; c.lineWidth = 7; c.strokeRect(5, 5, 118, 118);
      c.fillStyle = '#2f55c8'; c.fillRect(82, 16, 28, 34); c.fillStyle = TILE; c.fillRect(87, 21, 18, 24); c.fillStyle = RED; c.fillRect(90, 25, 12, 16);
      c.strokeStyle = '#33407a'; c.lineWidth = 5; for (var i = 0; i < 3; i++) { c.beginPath(); c.moveTo(18, 62 + i * 20); c.lineTo(96 - i * 16, 62 + i * 20 + (i % 2) * 3); c.stroke(); }
      c.beginPath(); c.arc(70, 38, 14, 0, TAU); c.stroke();
    });
    pic('po_thisway', function (c) {
      c.fillStyle = TILE; c.fillRect(0, 0, S, S); c.fillStyle = RED;
      [34, 94].forEach(function (x) { c.fillRect(x - 7, 8, 14, 46); c.beginPath(); c.moveTo(x - 22, 50); c.lineTo(x + 22, 50); c.lineTo(x, 78); c.closePath(); c.fill(); });
      text(c, 'THIS WAY', 64, 93, 'bold 21px Verdana, sans-serif', RED); text(c, 'UP', 64, 114, 'bold 21px Verdana, sans-serif', RED);
    });
    pic('po_sheets', function (c) {
      var r = seeded(77);
      for (var y = 0; y < S; y += 5) {
        c.fillStyle = 'rgba(110,90,60,' + (0.16 + r() * 0.24).toFixed(2) + ')'; c.fillRect(0, y, S, 1.6);
        if (r() > 0.72) { c.fillStyle = ['rgba(216,40,31,0.6)', 'rgba(47,85,200,0.55)', 'rgba(23,128,138,0.5)'][Math.floor(r() * 3)]; c.fillRect(r() * 90, y + 1.6, 20 + r() * 24, 3.2); }
      }
    });
    pic('po_sack', function (c) {
      c.fillStyle = 'rgba(80,60,30,0.12)'; for (var i = 0; i < S; i += 6) { c.fillRect(i, 0, 1.4, S); c.fillRect(0, i, S, 1.4); }
      c.fillStyle = RED; c.fillRect(0, 16, S, 8); c.fillRect(0, 106, S, 8);
      text(c, 'POST', 64, 52, 'bold 34px Verdana, sans-serif', INK); text(c, 'NOWHERE', 64, 84, 'bold 19px Verdana, sans-serif', INK);
    });
    pic('po_santa', function (c) {
      c.fillStyle = '#fff8ea'; c.fillRect(0, 0, S, S); c.strokeStyle = 'rgba(200,170,120,0.8)'; c.lineWidth = 3; c.beginPath(); c.moveTo(0, 0); c.lineTo(64, 58); c.lineTo(128, 0); c.stroke();
      c.font = 'bold 24px "Comic Sans MS", cursive'; c.fillStyle = '#2f55c8'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.save(); c.translate(56, 74); c.rotate(-0.08); c.fillText('SANTA', 0, 0); c.font = 'bold 17px "Comic Sans MS", cursive'; c.fillText('N. Pole (top)', 6, 26); c.restore();
      c.fillStyle = RED; c.fillRect(96, 8, 24, 30); c.fillStyle = '#fff8ea'; c.beginPath(); c.arc(108, 22, 7, 0, TAU); c.fill();
    });
    pic('po_plate', function (c) {
      c.fillStyle = TILE; c.fillRect(0, 0, S, S); c.strokeStyle = INK; c.lineWidth = 5; c.strokeRect(4, 4, 120, 120);
      text(c, 'NEXT', 64, 28, 'bold 22px Verdana, sans-serif', INK); text(c, 'COLLECTION', 64, 50, 'bold 17px Verdana, sans-serif', INK);
      c.fillStyle = RED; c.fillRect(16, 66, 96, 30); text(c, 'NEVER', 64, 82, 'bold 24px Verdana, sans-serif', TILE); text(c, '(or Tuesday)', 64, 111, 'bold 14px Verdana, sans-serif', INK);
    });
    pic('po_shreds', function (c) {
      var r = seeded(31); c.fillStyle = '#e8dcc0'; c.fillRect(0, 0, S, S);
      for (var i = 0; i < 90; i++) {
        c.save(); c.translate(r() * S, r() * S); c.rotate(r() * TAU); c.fillStyle = ['#ffffff', '#fff2d0', '#f0b8b0', '#c8dcf4'][i % 4]; c.fillRect(-16, -2, 32, 4);
        c.fillStyle = 'rgba(40,40,60,0.5)'; c.fillRect(-12, -1, 14, 1.4); c.restore();
      }
    });
    pic('po_wanted', function (c) {
      c.fillStyle = '#f6e2b0'; c.fillRect(0, 0, S, S); c.strokeStyle = '#7a4a24'; c.lineWidth = 4; c.strokeRect(5, 5, 118, 118);
      text(c, 'WANTED', 64, 20, 'bold 25px Georgia, serif', '#7a1220');
      c.fillStyle = '#c9985c'; c.beginPath(); c.moveTo(48, 36); c.lineTo(80, 36); c.lineTo(90, 62); c.lineTo(38, 62); c.closePath(); c.fill(); c.fillRect(60, 62, 8, 24); c.fillRect(46, 86, 36, 5);
      c.fillStyle = '#ffffff'; c.beginPath(); c.arc(56, 50, 6, 0, TAU); c.arc(72, 50, 6, 0, TAU); c.fill(); c.fillStyle = INK; c.beginPath(); c.arc(58, 51, 3, 0, TAU); c.arc(74, 51, 3, 0, TAU); c.fill();
      text(c, 'ONE LAMP. MOVES.', 64, 102, 'bold 12px Georgia, serif', INK); text(c, 'Reward: a stamp', 64, 115, 'italic bold 11px Georgia, serif', INK);
    });
    // ------------------------------------------------ on the walls
    pic('po_holes', function (c) {
      var r = seeded(19); c.fillStyle = '#8a5a30'; c.fillRect(0, 0, S, S);
      for (var j = 0; j < 4; j++) {
        for (var i = 0; i < 5; i++) {
          var x = i * 25.6, y = j * 32; c.fillStyle = '#3a2210'; c.fillRect(x + 2.5, y + 2.5, 20.6, 23);
          var n = Math.floor(r() * 5);
          for (var k = 0; k < n; k++) { c.save(); c.translate(x + 5 + k * 3.8, y + 25); c.rotate((r() - 0.4) * 0.3); c.fillStyle = ['#fff9ec', '#ffe9b8', '#f4c4bc', '#c4dcf6', '#ffffff'][Math.floor(r() * 5)]; c.fillRect(0, -13 - r() * 7, 3, 20); c.restore(); }
          c.fillStyle = BRASS; c.fillRect(x + 6, y + 27, 13.6, 3.4);
        }
      }
      c.fillStyle = 'rgba(255,220,150,0.25)'; c.fillRect(0, 0, S, 1.5);
    });
    pic('po_tilewall', function (c) {
      c.fillStyle = 'rgba(60,80,110,0.28)';
      for (var y = 0; y < 8; y++) { c.fillRect(0, y * 16, S, 1.6); for (var x = 0; x < 5; x++) c.fillRect((x * 32 + (y % 2) * 16) % 128, y * 16, 1.6, 16); }
      c.fillStyle = 'rgba(255,255,255,0.35)'; for (y = 0; y < 8; y++) c.fillRect(0, y * 16 + 2, S, 1.6);
    });
    pic('po_crest', function (c) {
      c.fillStyle = 'rgba(242,200,74,0.98)';
      for (var s = -1; s <= 1; s += 2) for (var k = 0; k < 5; k++) { c.beginPath(); c.moveTo(64 + s * 16, 74 - k * 3); c.quadraticCurveTo(64 + s * (38 + k * 3), 60 - k * 9, 64 + s * (58 - k * 5), 34 + k * 5); c.lineTo(64 + s * (50 - k * 5), 46 + k * 6); c.closePath(); c.fill(); }
      c.strokeStyle = 'rgba(242,200,74,1)'; c.lineWidth = 9; c.beginPath(); c.arc(64, 76, 17, 0, TAU); c.stroke();
      c.beginPath(); c.moveTo(40, 100); c.lineTo(96, 100); c.stroke(); c.beginPath(); c.moveTo(92, 92); c.lineTo(110, 84); c.lineTo(110, 116); c.lineTo(92, 108); c.fill();
      c.fillRect(56, 10, 16, 8); for (k = 0; k < 3; k++) { c.beginPath(); c.arc(56 + k * 8, 10, 4, 0, TAU); c.fill(); }
    });
    pic('po_menu', function (c) {
      c.fillStyle = '#1c3a34'; c.fillRect(0, 0, S, S); c.strokeStyle = OAK; c.lineWidth = 7; c.strokeRect(3, 3, 122, 122);
      text(c, 'TODAY', 64, 20, 'bold 17px "Comic Sans MS", cursive', '#ffe27a'); text(c, 'Soup', 64, 38, 'bold 19px "Comic Sans MS", cursive', '#ffffff');
      text(c, 'TOMORROW', 64, 58, 'bold 15px "Comic Sans MS", cursive', '#ffe27a'); text(c, 'Yesterday\'s soup', 64, 75, 'bold 14px "Comic Sans MS", cursive', '#ffffff');
      text(c, 'SECOND POST', 64, 94, 'bold 14px "Comic Sans MS", cursive', '#ffe27a'); text(c, 'Alphabet soup', 64, 111, 'bold 14px "Comic Sans MS", cursive', '#ffffff');
    });
    pic('po_portrait', function (c) {
      c.fillStyle = '#4a2a1a'; c.fillRect(0, 0, S, S); var g = c.createRadialGradient(64, 50, 8, 64, 60, 72); g.addColorStop(0, '#8a5a34'); g.addColorStop(1, '#3a1e10'); c.fillStyle = g; c.fillRect(0, 0, S, S);
      c.fillStyle = NAVY; c.beginPath(); c.moveTo(14, 128); c.lineTo(28, 88); c.lineTo(100, 88); c.lineTo(114, 128); c.closePath(); c.fill(); c.fillStyle = TILE; c.fillRect(56, 88, 16, 26); c.fillStyle = RED; c.fillRect(61, 92, 6, 30);
      c.fillStyle = '#e8d9b8'; c.fillRect(40, 36, 48, 52); c.fillStyle = NAVY; c.fillRect(34, 20, 60, 18); c.fillStyle = RED; c.fillRect(34, 34, 60, 5); c.fillStyle = INK; c.fillRect(38, 39, 52, 5); c.fillStyle = BRASS; c.fillRect(57, 22, 14, 12);
      c.fillStyle = '#f4f0e8'; c.beginPath(); c.ellipse(52, 74, 16, 6, -0.25, 0, TAU); c.ellipse(76, 74, 16, 6, 0.25, 0, TAU); c.fill();
      c.fillStyle = BRASS; for (var i = 0; i < 4; i++) c.fillRect(24, 96 + i * 8, 14, 4);
    });
    [['po_poster1', RED, TILE, ['LICK', 'RESPONSIBLY'], 'One stamp at a time'], ['po_poster2', '#1f3266', '#ffe27a', ['LOOSE', 'STRING', 'TRIPS'], 'Tie it. Twice.'],
     ['po_poster3', TEAL, TILE, ['IS IT', 'A PARCEL?'], 'Or is it Kevin?']].forEach(function (p) {
      pic(p[0], function (c) {
        c.fillStyle = p[1]; c.fillRect(0, 0, S, S); c.fillStyle = p[2]; c.globalAlpha = 0.22;
        for (var i = 0; i < 9; i++) { c.beginPath(); c.moveTo(64, 74); var a = i / 9 * TAU; c.lineTo(64 + Math.cos(a) * 110, 74 + Math.sin(a) * 110); c.lineTo(64 + Math.cos(a + 0.35) * 110, 74 + Math.sin(a + 0.35) * 110); c.fill(); }
        c.globalAlpha = 1; c.fillStyle = '#c9985c'; c.fillRect(42, 62, 44, 34); c.fillStyle = STRING; c.fillRect(61, 62, 6, 34); c.fillRect(42, 76, 44, 6);
        c.fillStyle = '#fff'; c.beginPath(); c.arc(54, 72, 5, 0, TAU); c.arc(75, 72, 5, 0, TAU); c.fill(); c.fillStyle = INK; c.beginPath(); c.arc(55, 73, 2.4, 0, TAU); c.arc(76, 73, 2.4, 0, TAU); c.fill();
        var n = p[3].length, sz = n > 2 ? 17 : 20; p[3].forEach(function (l, k) { text(c, l, 64, 15 + k * (sz + 1), 'bold ' + (l.length > 9 ? 16 : sz) + 'px Verdana, sans-serif', p[2]); });
        c.fillStyle = p[2]; c.fillRect(0, 106, S, 22); text(c, p[4], 64, 117, 'bold 11px Verdana, sans-serif', p[1]);
      });
    });
    // ------------------------------------------------ the sea of letters
    function envelope(c, paper, line) {
      c.fillStyle = paper; c.fillRect(0, 0, S, S); c.strokeStyle = 'rgba(110,90,70,0.55)'; c.lineWidth = 3; c.strokeRect(1.5, 1.5, 125, 125);
      if (line === 'flap') { c.lineWidth = 4; c.beginPath(); c.moveTo(0, 0); c.lineTo(64, 72); c.lineTo(128, 0); c.stroke(); c.lineWidth = 2.5; c.beginPath(); c.moveTo(0, 128); c.lineTo(48, 58); c.moveTo(128, 128); c.lineTo(80, 58); c.stroke(); }
    }
    pic('po_env1', function (c) {
      envelope(c, '#fff6e2'); c.fillStyle = RED; c.fillRect(98, 10, 20, 26); c.fillStyle = '#fff6e2'; c.fillRect(102, 14, 12, 18);
      c.strokeStyle = '#4a5488'; c.lineWidth = 4; [[36, 62, 92], [36, 78, 100], [36, 94, 74]].forEach(function (l) { c.beginPath(); c.moveTo(l[0], l[1]); c.lineTo(l[2], l[1]); c.stroke(); });
      c.lineWidth = 2.5; c.beginPath(); c.arc(88, 26, 12, 0, TAU); c.stroke(); for (var i = 0; i < 3; i++) { c.beginPath(); c.moveTo(56, 20 + i * 6); c.lineTo(76, 20 + i * 6); c.stroke(); }
    });
    pic('po_env2', function (c) {
      envelope(c, '#f6faff'); for (var i = 0; i < 16; i++) { c.fillStyle = i % 2 ? RED : '#2f55c8'; [[i * 8, 0, 6, 7], [i * 8, 121, 6, 7], [0, i * 8, 7, 6], [121, i * 8, 7, 6]].forEach(function (q) { c.fillRect(q[0], q[1], q[2], q[3]); }); }
      text(c, 'PAR AVION', 40, 24, 'bold 11px Georgia, serif', '#2f55c8'); c.fillStyle = TEAL; c.fillRect(92, 14, 20, 26);
      c.strokeStyle = '#4a5488'; c.lineWidth = 4; [[34, 66, 96], [34, 82, 86]].forEach(function (l) { c.beginPath(); c.moveTo(l[0], l[1]); c.lineTo(l[2], l[1]); c.stroke(); });
    });
    pic('po_env3', function (c) { envelope(c, '#ffe6dc', 'flap'); c.fillStyle = '#b01c28'; c.beginPath(); c.arc(64, 70, 13, 0, TAU); c.fill(); c.fillStyle = '#d8404a'; c.beginPath(); c.arc(62, 68, 8, 0, TAU); c.fill(); });
    pic('po_env4', function (c) { envelope(c, '#e6f0ff', 'flap'); c.fillStyle = '#2f55c8'; c.beginPath(); c.arc(64, 70, 12, 0, TAU); c.fill(); });
    // ------------------------------------------------ the stamps
    function stamp(name, bg, fg, value, title, draw) {
      pic(name, function (c) {
        c.fillStyle = bg; c.fillRect(0, 0, S, S); c.strokeStyle = fg; c.lineWidth = 4; c.strokeRect(6, 6, 116, 116);
        c.save(); draw(c); c.restore();
        text(c, value, 22, 22, 'bold 20px Georgia, serif', fg); text(c, title, 64, 112, 'bold 12px Georgia, serif', fg);
      });
    }
    var pigeon = function (c, body, wing, flip) {
      c.save(); c.translate(64, 62); if (flip) c.scale(1, -1);
      c.fillStyle = body; c.fillRect(-20, -8, 38, 24); c.fillRect(12, -28, 18, 24); c.fillRect(-36, -4, 18, 10); c.fillStyle = wing; c.fillRect(-14, -4, 24, 14); c.fillStyle = '#ffb03a'; c.fillRect(30, -20, 9, 6); c.fillRect(-6, 16, 4, 10); c.fillRect(6, 16, 4, 10);
      c.fillStyle = INK; c.fillRect(21, -22, 4, 4); c.fillStyle = TILE; c.fillRect(-10, 18, 26, 18); c.strokeStyle = RED; c.lineWidth = 2; c.beginPath(); c.moveTo(-10, 18); c.lineTo(3, 28); c.lineTo(16, 18); c.stroke(); c.restore();
    };
    stamp('po_stamp_front', RED, '#fff2c8', '0', 'NOWHERE POST', function (c) {
      pigeon(c, '#fff2c8', '#f0c060'); c.fillStyle = GOLD; c.fillRect(76, 22, 18, 6); [76, 83, 90].forEach(function (x) { c.fillRect(x, 16, 4, 8); });
    });
    stamp('po_stamp1', '#2f55c8', TILE, '2', 'THE INVERTED PIGEON', function (c) { pigeon(c, TILE, '#c8d8f8', true); });
    stamp('po_stamp2', '#17808a', '#ffe27a', '5', 'MOON (LOCAL RATE)', function (c) { c.fillStyle = '#ffe27a'; c.beginPath(); c.arc(66, 60, 28, 0, TAU); c.fill(); c.fillStyle = '#17808a'; c.beginPath(); c.arc(78, 52, 24, 0, TAU); c.fill(); c.fillStyle = RED; c.fillRect(44, 62, 12, 20); });
    stamp('po_stamp3', '#f2c84a', '#7a1220', '1', 'TREASURY OF SOCKS', function (c) { c.fillStyle = '#7a1220'; c.fillRect(44, 32, 20, 40); c.fillRect(44, 58, 36, 18); c.fillStyle = TILE; c.fillRect(44, 38, 20, 6); c.fillRect(44, 50, 20, 6); });
    stamp('po_stamp4', '#7a1220', '#ffd8b0', '9', 'ATLANTIS (WET)', function (c) { c.fillStyle = '#ffd8b0'; [40, 56, 72].forEach(function (x) { c.fillRect(x, 42, 8, 34); }); c.fillRect(34, 76, 56, 6); c.beginPath(); c.moveTo(32, 42); c.lineTo(62, 26); c.lineTo(92, 42); c.fill(); c.strokeStyle = '#9ad8ff'; c.lineWidth = 5; c.beginPath(); for (var i = 0; i <= 12; i++) c.lineTo(14 + i * 8.4, 60 + (i % 2) * 6); c.stroke(); });
    stamp('po_stamp5', '#2a8a4a', '#fff2c8', '3', 'GRANDMA, MOVED', function (c) { c.fillStyle = '#fff2c8'; c.fillRect(40, 48, 48, 34); c.beginPath(); c.moveTo(32, 50); c.lineTo(64, 24); c.lineTo(96, 50); c.fill(); c.fillStyle = '#2a8a4a'; c.fillRect(58, 60, 14, 22); c.fillStyle = INK; c.beginPath(); c.arc(48, 88, 6, 0, TAU); c.arc(80, 88, 6, 0, TAU); c.fill(); });
    stamp('po_stamp6', '#5a2450', '#ffd36a', '7', 'YESTERDAY AIRMAIL', function (c) { c.strokeStyle = '#ffd36a'; c.lineWidth = 6; c.beginPath(); c.arc(64, 58, 28, 0, TAU); c.stroke(); c.lineWidth = 5; c.beginPath(); c.moveTo(64, 38); c.lineTo(64, 58); c.lineTo(48, 66); c.stroke(); });
    // ------------------------------------------------ cloth, timber, odds and ends
    pic('po_gores', function (c) { c.fillStyle = 'rgba(255,255,255,0.85)'; for (var i = 0; i < 8; i += 2) c.fillRect(i * 16, 0, 16, S); });
    pic('po_quilt', function (c) {
      var cs = ['#d8281f', '#ffd36a', '#17808a', '#fff0d2', '#2f55c8', '#ff9a5a'], r = seeded(8);
      for (var j = 0; j < 6; j++) for (var i = 0; i < 6; i++) { c.fillStyle = cs[Math.floor(r() * 6)]; c.fillRect(i * 21.4, j * 21.4, 21.4, 21.4); c.strokeStyle = 'rgba(255,255,255,0.5)'; c.lineWidth = 1.5; c.strokeRect(i * 21.4 + 3, j * 21.4 + 3, 15, 15); }
    });
    pic('po_form', function (c) {
      c.fillStyle = TILE; c.fillRect(0, 0, S, S); text(c, 'FORM 1', 64, 16, 'bold 18px Verdana, sans-serif', INK); text(c, 'REQUEST FOR A FORM', 64, 33, 'bold 10px Verdana, sans-serif', INK);
      c.strokeStyle = 'rgba(40,40,70,0.7)'; c.lineWidth = 2; for (var i = 0; i < 6; i++) { c.strokeRect(12, 44 + i * 13, 10, 8); c.beginPath(); c.moveTo(30, 51 + i * 13); c.lineTo(110 - (i % 3) * 14, 51 + i * 13); c.stroke(); }
      c.save(); c.translate(88, 98); c.rotate(-0.3); c.strokeStyle = RED; c.lineWidth = 3; c.strokeRect(-30, -11, 60, 22); text(c, 'DENIED', 0, 1, 'bold 14px Verdana, sans-serif', RED); c.restore();
    });
    pic('po_cabinet', function (c) {
      for (var i = 0; i < 4; i++) { c.fillStyle = 'rgba(0,0,0,0.28)'; c.fillRect(0, i * 32, S, 3); c.fillStyle = 'rgba(255,255,255,0.22)'; c.fillRect(4, i * 32 + 4, 120, 2); c.fillStyle = TILE; c.fillRect(44, i * 32 + 9, 40, 9); c.fillStyle = BRASS; c.fillRect(50, i * 32 + 21, 28, 5); }
    });
    pic('po_locker', function (c) {
      c.fillStyle = 'rgba(0,0,0,0.3)'; c.fillRect(0, 0, 4, S); c.fillRect(124, 0, 4, S); c.fillRect(62, 0, 4, S); for (var s = 0; s < 2; s++) for (var i = 0; i < 5; i++) c.fillRect(s * 64 + 18, 14 + i * 7, 28, 3);
      c.fillStyle = BRASS; c.fillRect(50, 62, 6, 14); c.fillRect(114, 62, 6, 14); c.fillStyle = TILE; c.fillRect(20, 50, 24, 10); c.fillRect(84, 50, 24, 10);
    });
    pic('po_bricks', function (c) {
      c.fillStyle = 'rgba(60,24,14,0.5)'; for (var y = 0; y < 8; y++) { c.fillRect(0, y * 16, S, 2.4); for (var x = 0; x < 4; x++) c.fillRect((x * 32 + (y % 2) * 16) % 128, y * 16, 2.4, 16); }
      var r = seeded(5); for (var k = 0; k < 9; k++) { c.fillStyle = r() > 0.5 ? 'rgba(255,190,150,0.18)' : 'rgba(40,10,0,0.18)'; var j = Math.floor(r() * 8); c.fillRect((Math.floor(r() * 4) * 32 + (j % 2) * 16) % 128 + 3, j * 16 + 3, 26, 12); }
    });
    pic('po_boards', function (c) {
      for (var i = 0; i < 6; i++) { c.fillStyle = i % 2 ? 'rgba(60,30,8,0.16)' : 'rgba(255,230,180,0.10)'; c.fillRect(0, i * 21.4, S, 21.4); c.fillStyle = 'rgba(50,24,6,0.45)'; c.fillRect(0, i * 21.4, S, 2); c.fillRect((i * 47) % 128, i * 21.4, 2, 21.4); }
    });
    pic('po_night', function (c) {
      var r = seeded(12), g = c.createLinearGradient(0, 0, 0, S); g.addColorStop(0, '#0e1540'); g.addColorStop(1, '#2a3a8a'); c.fillStyle = g; c.fillRect(0, 0, S, S);
      for (var i = 0; i < 44; i++) { c.fillStyle = 'rgba(255,248,214,' + (0.4 + r() * 0.6).toFixed(2) + ')'; var z = 1 + r() * 2.2; c.fillRect(r() * S, r() * S, z, z); }
    });
  }

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    // the great stamp: a groan of springs, then the blow
    GA.register('pp_po_stamp', function (vol) {
      this.noise({ filter: 'lowpass', freq: 420, freqEnd: 60, dur: 0.5, gain: 0.34 * vol });
      this.tone({ type: 'sine', freq: 92, freqEnd: 34, dur: 0.5, gain: 0.34 * vol });
      this.later(60, function () { this.noise({ filter: 'bandpass', freq: 1500, dur: 0.07, gain: 0.16 * vol }); });
    });
    GA.register('pp_po_wind', function (vol) {
      for (var i = 0; i < 9; i++) this.later(i * 120, function () { this.noise({ filter: 'bandpass', freq: 1900, dur: 0.03, gain: 0.08 * vol }); this.tone({ type: 'triangle', freq: 180, freqEnd: 240, dur: 0.09, gain: 0.03 * vol }); });
    });
    // the counter bell, and the small brass fanfare of something delivered
    GA.register('pp_po_ding', function (vol) {
      this.tone({ type: 'sine', freq: 2093, dur: 0.9, gain: 0.08 * vol }); this.tone({ type: 'sine', freq: 3140, dur: 0.5, gain: 0.03 * vol });
    });
    GA.register('pp_po_horn', function (vol) {
      [[392, 0, 0.14], [523, 150, 0.14], [659, 300, 0.14], [784, 450, 0.4]].forEach(function (n) {
        var self = this; this.later(n[1], function () { self.tone({ type: 'sawtooth', freq: n[0], dur: n[2], gain: 0.05 * vol }); self.tone({ type: 'square', freq: n[0], dur: n[2], gain: 0.02 * vol }); });
      }, this);
    });
    GA.register('pp_po_late', function (vol) {
      [[392, 0], [370, 190], [349, 380], [262, 570]].forEach(function (n) { var self = this; this.later(n[1], function () { self.tone({ type: 'sawtooth', freq: n[0], freqEnd: n[0] * 0.97, dur: 0.24, gain: 0.06 * vol }); }); }, this);
    });
    GA.register('pp_po_tube', function (vol) {
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 2600, dur: 0.5, gain: 0.07 * vol });
      this.later(480, function () { this.tone({ type: 'sine', freq: 190, freqEnd: 110, dur: 0.12, gain: 0.12 * vol }); });
    });
    GA.register('pp_po_flap', function (vol) {
      for (var i = 0; i < 12; i++) this.later(i * 46 + (i % 3) * 9, function () { this.noise({ filter: 'bandpass', freq: 2600, dur: 0.018, gain: 0.07 * vol }); });
    });
    GA.register('pp_po_paper', function (vol) {
      for (var i = 0; i < 6; i++) this.later(i * 90, function () { this.noise({ filter: 'highpass', freq: 3400, dur: 0.05, gain: 0.03 * vol }); });
    });
    GA.register('pp_po_morse', function (vol) {
      // L O V E
      var at = 0, self = this; '.-.. --- ...- .'.split('').forEach(function (ch) {
        if (ch === ' ') { at += 150; return; }
        var d = ch === '-' ? 0.15 : 0.05; (function (when, len) { self.later(when, function () { self.tone({ type: 'square', freq: 720, dur: len, gain: 0.02 * vol }); }); })(at, d); at += d * 1000 + 50;
      });
    });
    GA.register('pp_po_woof', function (vol) {
      for (var i = 0; i < 2; i++) this.later(i * 240, function () { this.tone({ type: 'sawtooth', freq: 300, freqEnd: 150, dur: 0.13, gain: 0.11 * vol }); this.noise({ filter: 'bandpass', freq: 700, dur: 0.1, gain: 0.1 * vol }); });
    });
    GA.register('pp_po_whistle', function (vol) {
      this.tone({ type: 'triangle', freq: 740, freqEnd: 700, dur: 1.1, gain: 0.05 * vol }); this.tone({ type: 'triangle', freq: 880, freqEnd: 830, dur: 1.1, gain: 0.04 * vol }); this.noise({ filter: 'bandpass', freq: 1400, dur: 1.0, gain: 0.03 * vol });
    });
    GA.register('pp_po_growl', function (vol) {
      this.tone({ type: 'sawtooth', freq: 78, freqEnd: 62, dur: 0.8, gain: 0.10 * vol }); this.noise({ filter: 'lowpass', freq: 260, dur: 0.8, gain: 0.10 * vol });
    });
    GA.register('pp_po_bell', function (vol) {
      [523, 660, 440].forEach(function (f, i) { var self = this; this.later(i * 520, function () { self.tone({ type: 'sine', freq: f, dur: 1.5, gain: 0.10 * vol }); self.tone({ type: 'sine', freq: f * 2.76, dur: 0.7, gain: 0.03 * vol }); }); }, this);
    });
  }

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, hash = Rigs.hash, approach = Rigs.approach, clamp = Rigs.clamp;
    var PP = global.PPRigs || {};
    var MQ = function () { return global.Mannequin; };
    var smooth = function (k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
    var phase = function (ctx) { var w = ctx && ctx.twist ? ctx.twist() : null; return w ? w.phase || 'idle' : 'idle'; };
    var tell = function (ctx) { return ctx && ctx.twist ? ctx.twist() || {} : {}; };
    var eyeOf = function (ctx) { var v = ctx && ctx.viewer ? ctx.viewer() : null; return v && v.eye; };
    var heard = function (ctx, name, p, vol, far) {
      var e = eyeOf(ctx);
      if (ctx && ctx.sound && e && Math.hypot(e[0] - p[0], e[1] - p[1], e[2] - p[2]) < (far || 70)) ctx.sound(name, p, vol || 1);
    };
    var nearest = function (ctx, p, far, dy) {
      var list = ctx && ctx.players ? ctx.players() || [] : [], best = null, bd = far || 1e9;
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos; if (!q) continue;
        var d = Math.hypot(q[0] - p[0], q[2] - p[2]);
        if (d < bd && Math.abs(q[1] - p[1]) < (dy || 8)) { bd = d; best = q; }
      }
      return best ? { p: best, d: bd } : null;
    };
    var person = function (pen, f, o) { return PP.person ? PP.person(pen, f, o) : null; };
    var tileDec = function (ch) { return 't~' + ch + '~rgba(0,0,0,0)~#18204a~0.72'; };
    /* Letter tiles in a row, centred on frame ``f``, its +z the way they face. */
    var spell = function (pen, f, text, h, colour, o) {
      var step = h * 0.78, wide = 0, i;
      for (i = 0; i < text.length; i++) wide += text[i] === ' ' ? step * 0.5 : step;
      var at = -wide / 2;
      for (i = 0; i < text.length; i++) {
        var w = text[i] === ' ' ? step * 0.5 : step;
        if (text[i] !== ' ') pen.part(f, 'box', [at + w / 2, 0, 0], [h * 0.72, h, 0.1], colour, { dec: tileDec(text[i]), m: o && o.m });
        at += w;
      }
      return wide;
    };
    /* A path of points walked by length: {p, yaw, pitch}. */
    var route = function (pts, closed) {
      var legs = [], all = 0, n = pts.length, i;
      for (i = 0; i < (closed ? n : n - 1); i++) {
        var a = pts[i], b = pts[(i + 1) % n], dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (L < 1e-6) continue;
        legs.push({ a: a, d: [dx / L, dy / L, dz / L], L: L, s: all, yaw: Math.atan2(dx, dz), pitch: -Math.atan2(dy, Math.hypot(dx, dz)) }); all += L;
      }
      return { all: all, at: function (s) {
        if (closed) s = ((s % all) + all) % all; else s = clamp(s, 0, all - 1e-4);
        var lo = 0, hi = legs.length - 1;
        while (lo < hi) { var m = (lo + hi + 1) >> 1; if (legs[m].s <= s) lo = m; else hi = m - 1; }
        var g = legs[lo], u = s - g.s;
        return { p: [g.a[0] + g.d[0] * u, g.a[1] + g.d[1] * u, g.a[2] + g.d[2] * u], yaw: g.yaw, pitch: g.pitch };
      } };
    };
    /* A parcel standing on frame ``f``: one of seven, by its number. */
    var TINT = ['#c9985c', '#dcb478', '#a87a44', '#e8d098', '#c9985c', '#d8281f', '#17808a'];
    var parcel = function (pen, f, n, fine) {
      var k = Math.floor(hash(n * 3.1) * 7), c = TINT[Math.floor(hash(n * 7.7) * 7)], s = 0.85 + hash(n * 1.9) * 0.35, str = c === '#d8281f' || c === '#17808a' ? '#ffd36a' : '#f6ead0';
      if (k === 4) { pen.part(f, 'sph', [0, 0.85 * s, 0], [1.7 * s, 1.7 * s, 1.7 * s], c); pen.part(f, 'cyl', [0, 0.85 * s, 0], [1.76 * s, 0.14, 1.76 * s], str); return 1.7 * s; }
      var w = (k === 1 ? 2.3 : 1.6) * s, h = (k === 2 ? 2.4 : 1.15) * s, d = (k === 3 ? 2.2 : 1.45) * s;
      pen.part(f, 'box', [0, h / 2, 0], [w, h, d], c);
      pen.part(f, 'box', [0, h / 2, 0], [0.16, h + 0.06, d + 0.06], str);
      if (fine !== false) { pen.part(f, 'box', [0, h / 2, 0], [w + 0.06, h + 0.04, 0.16], str); pen.part(f, 'box', [w * 0.24, h * 0.55, d / 2 + 0.03], [0.6, 0.42, 0.04], TILE, { dec: 'po_label' }); }
      return h;
    };
    var steam = function (pen, p, t, seed, size, colour, rise, n, a) {
      if (!PP.puff) return;
      for (var i = 0; i < (n || 4); i++) {
        var k = ((t * 0.35 + seed * 0.37 + i / (n || 4)) % 1), w = Math.sin(t * 0.9 + i * 2 + seed) * 0.5 * k;
        PP.puff(pen, [p[0] + w, p[1] + k * (rise || 4), p[2] + Math.cos(t * 0.7 + i) * 0.4 * k], k, size || 1.6, colour || '#eef4ff', a || 0.4);
      }
    };

    // ------------------------------------------------ the flock of letters
    /* They would still like to be delivered.  They wheel round the tower under
       the glass, and now and then they try to say so. */
    var SHAPES = (function () {
      var rows = {
        heart: ['.##...##.', '####.####', '#########', '#########', '.#######.', '..#####..', '...###...', '....#....'],
        letter: ['#############', '##.........##', '#.##.....##.#', '#...##.##...#', '#.....#.....#', '#...........#', '#...........#', '#############'],
        arrow: ['......#......', '......##.....', '#########....', '###########..', '#############', '###########..', '#########....', '......##.....', '......#......'],
        face: ['...#####...', '..#.....#..', '.#.#...#.#.', '.#.......#.', '.#.#...#.#.', '.#..###..#.', '..#.....#..', '...#####...'],
        what: ['..####..', '.#....#.', '......#.', '....##..', '...#....', '...#....', '........', '...#....'],
        you: ['#...#.####.#...#', '.#.#..#..#.#...#', '..#...#..#.#...#', '..#...#..#.#...#', '..#...####.#####']
      }, out = {};
      Object.keys(rows).forEach(function (k) {
        var r = rows[k], pts = [];
        r.forEach(function (row, y) { for (var x = 0; x < row.length; x++) if (row[x] === '#') pts.push([(x - (row.length - 1) / 2) * 1.35, ((r.length - 1) / 2 - y) * 1.35]); });
        out[k] = pts;
      });
      return out;
    })();
    var ORDER = ['letter', 'heart', 'what', 'arrow', 'face', 'you'];
    var PAPERS = ['#fff9ec', '#ffe6dc', '#e6f0ff', '#fff2c0', '#ffffff'];
    Rigs.register('postoffice_flock', function (spec, ctx) {
      var n = spec.n || 120, C = spec.p, S0 = spec.shape_p || C, rx = spec.rx || 26, rz = spec.rz || 28, rush = 0;
      function where(i, t) {
        var a = hash(i * 1.3), b = hash(i * 2.9 + 4), c = hash(i * 5.1 + 9), w = 0.16 + 0.05 * b, th = t * w + a * 0.9 + Math.floor(a * 3) * 2.09 + Math.sin(t * 0.31 + i) * 0.1;
        var r = 0.78 + 0.26 * c + 0.06 * Math.sin(t * 0.7 + i * 1.7), y = Math.sin(th * 2 + Math.floor(a * 3)) * 2.6 + (b - 0.5) * 5 + Math.sin(t * 1.1 + i * 2.1) * 0.5;
        return [C[0] + Math.sin(th) * rx * r, C[1] + y, C[2] + Math.cos(th) * rz * r];
      }
      return {
        radius: 80,
        update: function (dt) { rush = approach(rush, phase(ctx) === 'idle' ? 0 : 1, 1.2, dt); },
        draw: function (pen, t) {
          var cyc = 34, turn = Math.floor(t / cyc), u = t - turn * cyc, call = phase(ctx) !== 'idle';
          var shape = SHAPES[call ? 'arrow' : ORDER[turn % ORDER.length]], k = call ? 0 : smooth((u - 15) / 4) * (1 - smooth((u - 26) / 3.4));
          for (var i = 0; i < n; i++) {
            var p = where(i, t), q = where(i, t + 0.07), m = 0;
            if (k > 0 && i < shape.length) {
              m = smooth(k * 1.5 - 0.5 * hash(i * 9.3));
              var g = [S0[0] + shape[i][0] + Math.sin(t * 2.2 + i) * 0.12, S0[1] + shape[i][1] + Math.sin(t * 2.9 + i * 1.3) * 0.16, S0[2] + Math.sin(t * 1.7 + i) * 0.2];
              p = [p[0] + (g[0] - p[0]) * m, p[1] + (g[1] - p[1]) * m, p[2] + (g[2] - p[2]) * m];
              q = [q[0] + (g[0] - q[0]) * m, q[1] + (g[1] - q[1]) * m, q[2] + (g[2] - q[2]) * m];
            }
            var dx = q[0] - p[0], dy = q[1] - p[1], dz = q[2] - p[2], h = Math.hypot(dx, dz);
            var f = frame(p, m > 0.6 ? 0 : Math.atan2(dx, dz), 1);
            var body = child(f, [0, 0, 0], m > 0.6 ? -1.2 : -Math.atan2(dy, h || 1e-3) * 0.7, 0, 0);
            var flap = (0.45 + 0.55 * Math.sin(t * (9 + rush * 4) + i * 2.3)) * (m > 0.6 ? 0.35 : 0.9), c = PAPERS[i % 5];
            pen.part(child(body, [0, 0, 0], 0, 0, flap), 'box', [0.42, 0, 0], [0.84, 0.05, 0.9], c);
            pen.part(child(body, [0, 0, 0], 0, 0, -flap), 'box', [-0.42, 0, 0], [0.84, 0.05, 0.9], c);
            if (i % 3 === 0) pen.part(body, 'box', [0, 0.05, 0.1], [0.22, 0.05, 0.22], RED);
          }
        }
      };
    });

    // ------------------------------------------------ belts
    Rigs.register('postoffice_belt', function (spec) {
      var R = route(spec.run_path || [], !!spec.loop), gap = spec.gap || 5.5, v = spec.speed || 3, n = Math.floor(R.all / gap), seed = spec.seed || 1;
      gap = R.all / Math.max(1, n);
      return {
        radius: spec.reach || 60,
        draw: function (pen, t) {
          var run = t * v, first = Math.floor(run / gap);
          for (var i = 0; i < n; i++) {
            var s = spec.loop ? (run + i * gap) % R.all : (run % gap) + i * gap, id = spec.loop ? i : first - i;
            var at = R.at(s), f = child(frame(at.p, at.yaw, 1), [0, 0, 0], at.pitch, 0, 0), away = pen.away(at.p);
            if (away > 130) continue;
            var k = spec.loop ? 1 : smooth(s / 1.6) * smooth((R.all - s) / 1.6);      // (they come out of a hopper and go into one)
            if (k > 0.05) parcel(pen, child(f, [0, 0, 0], 0, (hash(id * 4.3 + seed) - 0.5) * 0.8, 0, k), Math.abs(id) % 97 + seed * 100, away < 50);
          }
        }
      };
    });

    // ------------------------------------------------ the mail lift in its shaft, the wheelhouse over it
    Rigs.register('postoffice_lift', function (spec) {
      var fl = spec.floors || [0, 10], top = spec.top || 40;
      function high(t) {
        var ride = 5.5, stop = 3.5, each = ride + stop, n = fl.length, seq = []; for (var i = 0; i < n; i++) seq.push(fl[i]); for (i = n - 2; i > 0; i--) seq.push(fl[i]);
        var k = Math.floor(t / each) % seq.length, u = t % each;
        return seq[k] + (seq[(k + 1) % seq.length] - seq[k]) * smooth((u - stop) / ride);
      }
      return {
        radius: 60,
        draw: function (pen, t) {
          var y = high(t), y2 = top - 3 - (y - fl[0]) * (top - 6 - fl[0]) / (fl[fl.length - 1] - fl[0]);
          var f = frame([spec.p[0], y, spec.p[2]], 0, 1);
          pen.part(f, 'box', [0, 0.15, 0], [8.6, 0.5, 8.6], INK);
          pen.part(f, 'box', [0, 0.45, 0], [8.0, 0.12, 8.0], RED);
          for (var i = 0; i < 4; i++) { var sx = i & 1 ? 1 : -1, sz = i & 2 ? 1 : -1; pen.part(f, 'box', [sx * 4.0, 3.4, sz * 4.0], [0.3, 6.4, 0.3], BRASS, { m: 'metal' }); }
          pen.part(f, 'box', [0, 6.7, 0], [8.6, 0.4, 8.6], BRASS, { m: 'metal' });
          pen.part(f, 'cyl', [0, 7.2, 0], [1.6, 0.8, 1.6], BRASS, { m: 'metal' });
          var trip = Math.floor(t / 54);
          for (i = 0; i < 6; i++) parcel(pen, child(f, [-2.3 + (i % 3) * 2.3, 0.5, i < 3 ? -1.8 : 1.6], 0, hash(i + trip) * 1.2, 0), i + trip * 7);
          pen.rod([spec.p[0] + 0.3, y + 7.4, spec.p[2]], [spec.p[0] + 0.3, top, spec.p[2]], 0.16, IRON); pen.rod([spec.p[0] - 0.3, y + 7.4, spec.p[2]], [spec.p[0] - 0.3, top, spec.p[2]], 0.16, IRON);
          pen.part(frame([spec.p[0], y2, spec.p[2] + 4.9], 0, 1), 'box', [0, 0, 0], [2.6, 4.0, 0.7], RED_DK);
          pen.rod([spec.p[0], y2 + 2, spec.p[2] + 4.9], [spec.p[0], top, spec.p[2] + 4.9], 0.14, IRON);
          // the sheave, and the collar of cogs round the drum
          pen.part(child(frame([spec.p[0], top + 0.2, spec.p[2]], 0, 1), [0, 0, 0], (y - fl[0]) * 0.6, 0, 0), 'cyl', [0, 0, 0], [0.5, 2.4, 2.4], BRASS, { rz: Math.PI / 2, m: 'metal' });
          var g = frame([spec.p[0], top + 4.2, spec.p[2]], t * 0.4, 1);
          for (i = 0; i < 12; i++) { var a = i / 12 * TAU; pen.part(g, 'box', [Math.sin(a) * 5.7, 0, Math.cos(a) * 5.7], [1.1, 0.9, 1.1], i % 2 ? BRASS : GOLD, { m: 'metal', ry: a }); }
          for (i = 0; i < 8; i++) { a = i / 8 * TAU; pen.part(frame([spec.p[0] + Math.sin(a) * 5.5, top + 6.2, spec.p[2] + Math.cos(a) * 5.5], a, 1), 'box', [0, 0, 0], [0.7, 0.5, 0.2], (Math.floor(t * 3) + i) % 8 < 2 ? '#fff2c0' : '#8a5a20', { m: 'neon' }); }
        }
      };
    });

    // ------------------------------------------------ canisters in the pneumatic tubes
    Rigs.register('postoffice_tubes', function (spec, ctx) {
      var ends = spec.ends_path || [], last = [], C = spec.p;
      return {
        radius: 70,
        draw: function (pen, t) {
          for (var i = 0; i < ends.length; i++) {
            var every = 7 + (i * 3) % 5, u = (t + i * 2.3) % every, run = Math.floor((t + i * 2.3) / every), E = ends[i];
            if (u > 2.2) continue;
            var out = (run + i) % 2 === 0, k = clamp(u / 1.5, 0, 1), d = u > 1.5 ? (u - 1.5) / 0.7 : 0;
            if (!out) { k = 1 - clamp((u - 0.7) / 1.5, 0, 1); d = u < 0.7 ? 1 - u / 0.7 : 0; }
            var dx = E[0] - C[0], dz = E[2] - C[2], L = Math.hypot(dx, dz), a = 5 + (L - 5) * k;
            var p = d > 0 ? [E[0], E[1] - d * 9, E[2]] : [C[0] + dx / L * a, E[1], C[2] + dz / L * a];
            var f = child(frame(p, Math.atan2(dx, dz), 1), [0, 0, 0], d > 0 ? 0 : Math.PI / 2, 0, 0);
            pen.part(f, 'capsule', [0, 0, 0], [0.9, 2.4, 0.9], GOLD, { m: 'metal' }); pen.part(f, 'cyl', [0, 0, 0], [0.96, 1.0, 0.96], '#fff6d8', { m: 'neon' });
            if (!out && u < 0.2 && last[i] !== run) { last[i] = run; heard(ctx, 'pp_po_tube', [E[0], E[1] - 9, E[2]], 0.5, 40); }
          }
        }
      };
    });

    // ------------------------------------------------ the flap board
    /* Five rows of flaps.  Mostly it gives the times of things that will not
       be coming; while a parcel is out it says where to. */
    var LINES = [['ATLANTIS', 'WET'], ['THE MOON', 'NO ANSWER'], ['YESTERDAY', 'DEPARTED'], ['CAMELOT', 'DRAWBRIDGE UP'], ['UNDER THE BED', 'OCCUPIED'], ['TOMORROW', 'ON TIME'], ['SANTA', 'TRY CHIMNEY'],
                 ['THE SEA', 'RETURNED DAMP'], ['GRANDMA', 'MOVED'], ['NOWHERE', 'ARRIVING'], ['MARS', 'TOO RED'], ['EL DORADO', 'MISLAID'], ['THE DOG', 'ATE IT'], ['SOCKS', 'ONE FOUND'], ['1923', 'GONE'], ['A FRIEND', 'WAITING']];
    Rigs.register('postoffice_board', function (spec, ctx) {
      var rows = 5, cols = 24, w = spec.w || 20, h = spec.h || 6, now = [], was = [], at = [], clicked = 0;
      for (var i = 0; i < rows; i++) { now.push(''); was.push(''); at.push(-9); }
      function fit(a, b) { var s = a; while (s.length + b.length < cols) s += ' '; return (s + b).slice(0, cols); }
      return {
        radius: 50,
        draw: function (pen, t) {
          var T = tell(ctx), on = phase(ctx) === 'on' && T.to, want = [], k;
          if (on) {
            var left = Math.max(0, Math.ceil(T.left || 0)), blink = Math.floor(t * 2) % 2;
            want = [blink ? fit('OUT FOR DELIVERY', '') : fit('', ''), fit(String(T.to).toUpperCase(), ''), fit('DUE IN', (left < 10 ? '0' : '') + left), fit('SENDER', 'UNKNOWN'), fit('CONTENTS', 'MOVING')];
          } else {
            var page = Math.floor(t / 9); want = [fit('TO', 'STATUS')];
            for (k = 1; k < rows; k++) { var L = LINES[(page * 3 + k * 5) % LINES.length]; want.push(fit(L[0], L[1])); }
          }
          var f = frame(spec.p, spec.yaw || 0, 1), cw = w / cols, rh = h / rows, far = pen.away(spec.p) > 75;
          for (var r = 0; r < rows; r++) {
            if (want[r] !== now[r]) { was[r] = now[r]; now[r] = want[r]; at[r] = t + r * 0.12; if (t - clicked > 1.5) { clicked = t; heard(ctx, 'pp_po_flap', spec.p, 0.35, 45); } }
            var y = h / 2 - rh * (r + 0.5);
            for (var c = 0; c < cols; c++) {
              var u = (t - at[r] - c * 0.02) / 0.5, ch = u < 0.5 ? was[r][c] : now[r][c], sq = u > 0 && u < 1 ? Math.abs(Math.cos(u * Math.PI * 3)) : 1;
              if (!ch || ch === ' ') { if (!far) pen.part(f, 'box', [-w / 2 + cw * (c + 0.5), y, 0.02], [cw * 0.9, rh * 0.84, 0.05], '#2c3140'); continue; }
              pen.part(f, 'box', [-w / 2 + cw * (c + 0.5), y, 0.06], [cw * 0.9, rh * 0.84 * Math.max(0.12, sq), 0.08], r === 0 ? '#ffb03a' : (on && r === 1 ? '#ff8a6a' : '#ffe9b0'), { dec: tileDec(ch) });
            }
          }
        }
      };
    });

    // ------------------------------------------------ sacks going round on the overhead rail
    Rigs.register('postoffice_bags', function (spec) {
      var R = route(spec.loop_path || [], true), n = Math.floor(R.all / 9.5), pts = spec.loop_path || [], up = spec.up || 18;
      return {
        radius: 60,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var a = pts[i], b = pts[(i + 1) % pts.length], m = [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2], L = Math.hypot(b[0] - a[0], b[2] - a[2]);
            pen.part(frame(m, Math.atan2(b[0] - a[0], b[2] - a[2]), 1), 'box', [0, 0, 0], [0.34, 0.5, L + 0.34], BRASS, { m: 'metal' });
            pen.rod(a, [a[0], a[1] + up, a[2]], 0.16, IRON); pen.rod(m, [m[0], m[1] + up, m[2]], 0.16, IRON);
          }
          for (i = 0; i < n; i++) {
            var at = R.at(t * 2.6 + i * R.all / n), sw = Math.sin(t * 1.9 + i * 1.3) * 0.1;
            var f = child(frame([at.p[0], at.p[1] - 0.3, at.p[2]], at.yaw, 1), [0, 0, 0], sw + 0.05, 0, Math.cos(t * 1.4 + i) * 0.05);
            pen.part(f, 'box', [0, -0.3, 0], [0.16, 0.7, 0.16], IRON);
            if (i % 11 === 5) {       // (somebody fell asleep on the sacks again)
              var M = MQ(), g = child(f, [0, -3.4, 0], 0, 0, 0); pen.part(g, 'rbox', [0, 0.5, 0], [2.4, 1.0, 1.8], '#cbb98e');
              pen.rod(point(f, [-0.9, -0.6, 0]), point(g, [-1.0, 0.7, 0]), 0.08, '#8a6a40'); pen.rod(point(f, [0.9, -0.6, 0]), point(g, [1.0, 0.7, 0]), 0.08, '#8a6a40'); pen.part(f, 'box', [0, -0.6, 0], [2.0, 0.14, 0.14], IRON);
              if (M) person(pen, child(g, [0, 1.0, -0.3], 0, 0, 0, 0.62), M.merge({ sit: 'ground', t: t, hat: 'peaked', hatColour: NAVY, nod: 0.5 + Math.sin(t) * 0.05, tilt: 0.25, la: -0.2, ra: -0.2 }));
              continue;
            }
            pen.part(f, 'cyl', [0, -0.8, 0], [0.5, 0.3, 0.5], RED); pen.part(f, 'rbox', [0, -1.95, 0], [1.7, 2.1, 1.4], i % 4 === 1 ? '#b8a676' : '#cbb98e', { dec: 'po_sack' }); pen.part(f, 'sph', [0, -1.2, 0], [1.3, 1.1, 1.1], '#c2b084');
          }
        }
      };
    });

    // ------------------------------------------------ the Sorter
    Rigs.register('postoffice_sorter', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var P = spec.p, i;
          for (var s = -1; s <= 1; s += 2) {
            for (i = 0; i < 3; i++) {
              var g = child(frame([P[0] - 6 + i * 6, P[1] + 2.6, P[2] + s * 2.98], 0, 1), [0, 0, 0], 0, 0, t * (i % 2 ? -0.9 : 0.9) * s);
              pen.part(g, 'cog', [0, 0, 0], [2.6, 2.6, 0.3], i % 2 ? BRASS : '#c8d0dc', { m: 'metal' }); pen.part(g, 'cyl', [0, 0, 0], [0.7, 0.5, 0.7], INK, { rx: Math.PI / 2 });
            }
            // the arms that put things in the wrong holes
            for (i = 0; i < 4; i++) {
              var k = Math.sin(t * 2.3 + i * 1.9 + s), base = [P[0] - 7.5 + i * 5, P[1] + 5.1, P[2] + s * 2.6], a = child(frame(base, s > 0 ? 0 : Math.PI, 1), [0, 0, 0], -0.5 + k * 0.45, Math.sin(t * 1.1 + i * 2) * 0.5, 0);
              pen.part(a, 'box', [0, 1.1, 0], [0.34, 2.2, 0.34], BRASS, { m: 'metal' }); var b = child(a, [0, 2.2, 0], 1.0 - k * 0.5, 0, 0);
              pen.part(b, 'box', [0, 0.8, 0], [0.26, 1.6, 0.26], BRASS, { m: 'metal' }); pen.part(b, 'box', [0, 1.7, 0], [0.9, 0.2, 0.5], INK);
              if (k > -0.3) pen.part(b, 'box', [0, 1.95, 0.1], [0.9, 0.6, 0.06], PAPERS[(i + Math.floor(t)) % 5]);
            }
          }
          for (i = 0; i < 10; i++) { var on = Math.floor(t * 4 + i * 1.7) % 5 === 0; pen.part(frame([P[0] - 9 + i * 2, P[1] + 4.66, P[2] + 3.05], 0, 1), 'box', [0, 0, 0], [0.5, 0.36, 0.1], on ? ['#ff6a5a', '#ffe04a', '#6af0b0'][i % 3] : '#5a2420', on ? { m: 'neon' } : null); }
          // letters hopping out of the top and back in
          for (i = 0; i < 9; i++) {
            var u = (t * 0.55 + i / 9) % 1, side = i % 2 ? 1 : -1, f = child(frame([P[0] - 8 + i * 2 + Math.sin(i) * 0.4, P[1] + 9.9 + Math.sin(u * Math.PI) * 3.6, P[2] + side * (1.9 - u * 3.8)], 0, 1), [0, 0, 0], t * 5 + i, i, 0);
            pen.part(f, 'box', [0, 0, 0], [1.2, 0.05, 0.8], PAPERS[i % 5]);
          }
          steam(pen, [P[0] - 12.6, P[1] + 9.4, P[2]], t, 1, 1.4); steam(pen, [P[0] + 12.6, P[1] + 9.4, P[2]], t, 4, 1.4);
        }
      };
    });

    // ------------------------------------------------ the night shift
    /* The ones at the frames: a letter from the bench, a look, into a hole.
       They have never once looked up. */
    Rigs.register('postoffice_clerks', function (spec) {
      var who = spec.people_xz || [];
      return {
        radius: 70,
        draw: function (pen, t) {
          var M = MQ(); if (!M) return;
          for (var i = 0; i < who.length; i++) {
            var W = who[i], p = [W[0], W[3], W[1]], job = W[4] || 'sort';
            if (pen.away(p) > 75) continue;
            var f = frame(p, W[2], 1), u = (t * 0.5 + hash(i * 3.3)) % 1, hole = Math.floor(t * 0.5 + hash(i * 3.3)) + i * 7, o;
            if (job === 'sort') {
              var hx = -1.1 + hash(hole) * 0.9, hy = 1.9 + hash(hole * 1.7) * 1.1, k = smooth(u / 0.45) * (1 - smooth((u - 0.62) / 0.3));
              o = M.merge(M.idle(t, i), { t: t, hat: i % 2 ? 'visor' : 'peaked', hatColour: i % 2 ? '#2f9a5a' : NAVY, band: i % 2 ? '#1f6a3a' : RED, kit: [{ k: 'apron', c: i % 3 ? '#8a5a34' : '#2c3f8a' }],
                aimL: PP.handAt(1, 0.55, 1.2), holdL: function (pn, h) { pn.part(h, 'box', [0, 0.1, 0.3], [0.7, 0.6, 1.0], TILE, { dec: 'po_sheets', dw: 1 }); },
                aimR: [-0.9 + (hx + 0.9) * k, 1.15 + (hy - 1.15) * k, 1.5 + 0.2 * k], nod: 0.32 - 0.2 * k, turn: 0.15 * (1 - k) });
              if (u < 0.55) o.hold = function (pn, h) { pn.part(h, 'box', [0, 0.1, 0.4], [0.8, 0.06, 0.56], PAPERS[hole % 5]); };
            } else if (job === 'ladder') {
              o = M.merge(M.idle(t, i), { t: t, hat: 'peaked', hatColour: NAVY, band: RED, kit: ['satchel'], aimL: [0.5, 2.3, 1.4], aimR: [-0.5 - 0.5 * Math.sin(t * 0.8), 2.9 + 0.4 * Math.sin(t * 1.1), 1.2], ll: -0.35, lk: 0.6, nod: -0.2 });
            } else if (job === 'clerk') {
              var stamp = Math.pow(Math.max(0, Math.sin(t * 2.4 + i * 2)), 6);
              o = M.merge(M.idle(t, i), { t: t, hat: 'visor', hatColour: '#2f9a5a', wear: ['specs', 'bowtie'], aimL: PP.handAt(1, 0.5, 1.25), aimR: [-0.6, 1.75 - stamp * 0.5, 1.45], nod: 0.28,
                hold: function (pn, h) { pn.part(h, 'cyl', [0, 0.1, 0.25], [0.24, 0.7, 0.24], WALNUT); pn.part(h, 'box', [0, -0.3, 0.25], [0.6, 0.24, 0.5], RED); } });
            } else if (job === 'read') {
              o = M.merge(M.idle(t, i), { t: t, wear: ['specs'], kit: [{ k: 'lanyard', c: RED }], aimL: [0.5, 1.9, 1.5], aimR: [-0.45, 2.1 + Math.sin(t * 0.7 + i) * 0.1, 1.3], hold: 'loupe', nod: 0.25, tilt: Math.sin(t * 0.4 + i) * 0.12,
                holdL: function (pn, h) { pn.part(h, 'box', [-0.3, 0.3, 0.2], [1.1, 0.8, 0.05], TILE, { dec: 'po_env1' }); } });
            } else if (job === 'office') {
              o = M.merge(M.idle(t, i), { t: t, hat: 'bowler', wear: ['specs'], kit: [{ k: 'tie', c: '#6a2a2a' }], aimL: PP.handAt(1, 0.4, 1.4), holdL: 'clipboard', aimR: [-0.3 + Math.sin(t * 5) * 0.1, 1.6, 1.45], nod: 0.35 });
            } else if (job === 'guard') {
              o = M.merge(M.idle(t, i), { t: t, hat: 'bobby', wear: ['badge'], la: 0.25, ra: 0.25, lx: 0.02, rx: 0.02, nod: -0.05, turn: Math.sin(t * 0.3 + i) * 0.6 });
            } else {                 // somebody waiting
              o = M.merge(M.idle(t, i * 3 + 2), { t: t, hat: ['flatcap', 'bowler', 'bonnet', 'beanie', 'tophat'][i % 5], hatColour: ['#6a6050', '#2a2420', '#e8d0b0', '#c8382e', '#22222a'][i % 5], kit: [{ k: 'scarf', c: [RED, TEAL, '#ffb03a', '#2f55c8', '#8a3f86'][i % 5] }] });
              if (i % 3 === 0) { o.aimL = PP.handAt(1, 0.45, 1.3); o.aimR = PP.handAt(-1, -0.45, 1.3); o.holdL = function (pn, h) { parcel(pn, child(h, [-0.5, -0.1, 0.4], 0, 0, 0, 0.8), 11 + i, true); }; } else if (i % 3 === 1) { o.turn = Math.sin(t * 0.5 + i) * 0.5; o.ra = -0.9; o.rx = 0.1; }
            }
            person(pen, f, o);
          }
        }
      };
    });

    // ------------------------------------------------ porters on their rounds
    Rigs.register('postoffice_porter', function (spec) {
      var pts = spec.round_path || [], load = spec.load || 'sack', v = spec.speed || 3.2;
      var stops = pts.map(function (p, i) { return { p: p, dwell: i === 0 || i === pts.length - 1 ? 2.5 : 0, face: null }; });
      return {
        radius: 80,
        draw: function (pen, t) {
          var M = MQ(); if (!M || !PP.tour || stops.length < 2) return;
          var at = PP.tour(stops, t + (spec.seed || 0) * 9.7, v, !!spec.loop);
          if (pen.away(at.p) > 90) return;
          var f = frame(at.p, at.yaw, 1), o = M.merge(at.moving ? PP.stride(at.s, 0.48) : M.idle(t, spec.seed || 1), { t: t, hat: 'peaked', hatColour: NAVY, band: RED, kit: load === 'bag' ? ['satchel', { k: 'scarf', c: RED }] : [{ k: 'vest', c: '#c8382e' }] });
          if (load === 'parcel') { o.aimL = PP.handAt(1, 0.8, 1.6); o.aimR = PP.handAt(-1, -0.8, 1.6); }
          else if (load === 'trolley') { o.aimL = [1.0, 1.1, 1.6]; o.aimR = [-1.0, 1.1, 1.6]; o.lean = 0.12; }
          else if (load === 'sack') { o.aimR = [-0.9, 2.9, 0.2]; o.lean = 0.14; }
          person(pen, f, o);
          if (load === 'parcel') parcel(pen, child(f, [0, 3.0, 1.9], 0, 0, 0), 31 + (spec.seed || 0));
          else if (load === 'sack') { pen.part(f, 'rbox', [-0.9, 4.2, -1.1], [1.7, 2.3, 1.5], '#cbb98e', { rz: 0.25 }); pen.part(f, 'cyl', [-1.1, 5.4, -0.6], [0.5, 0.3, 0.5], RED); }
          else if (load === 'trolley') {
            var g = child(f, [0, 0, 3.4], 0, 0, 0); pen.part(g, 'box', [0, 0.9, 0], [2.4, 0.24, 3.6], INK); pen.part(g, 'box', [0, 2.2, -1.9], [2.2, 2.6, 0.14], BRASS, { m: 'metal' });
            for (var i = 0; i < 4; i++) pen.part(child(g, [i & 1 ? 1.0 : -1.0, 0.45, i & 2 ? 1.3 : -1.3], at.moving ? at.s * 2.2 : 0, 0, 0), 'cyl', [0, 0, 0], [0.9, 0.2, 0.9], '#3a3f4a', { rz: Math.PI / 2 });
            for (i = 0; i < 4; i++) parcel(pen, child(g, [i % 2 ? 0.55 : -0.55, 1.0 + (i > 1 ? 1.2 : 0), i % 2 ? -0.6 : 0.7], 0, i, 0, 0.85), 61 + i + (spec.seed || 0) * 5);
          }
        }
      };
    });

    Rigs.register('postoffice_banner', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), w = spec.w || 4.4, h = spec.h || 10, n = 5;
          pen.part(f, 'cyl', [0, 0, 0], [0.24, w + 1.0, 0.24], BRASS, { rz: Math.PI / 2, m: 'metal' });
          var g = child(f, [0, 0, 0], Math.sin(t * 0.8 + spec.p[0]) * 0.02, 0, 0);
          for (var i = 0; i < n; i++) {
            pen.part(g, 'box', [0, -h / n / 2, 0], [w, h / n + 0.06, 0.1], i === n - 1 ? RED_DK : RED, i === 1 ? { dec: 'po_crest' } : null);
            pen.part(g, 'box', [-w / 2 + 0.2, -h / n / 2, 0.06], [0.2, h / n + 0.04, 0.04], GOLD); pen.part(g, 'box', [w / 2 - 0.2, -h / n / 2, 0.06], [0.2, h / n + 0.04, 0.04], GOLD);
            g = child(g, [0, -h / n, 0], Math.sin(t * 1.3 + i * 0.8 + spec.p[2]) * 0.04, 0, 0);
          }
          for (i = 0; i < 3; i++) pen.part(g, 'cone', [(i - 1) * w / 3, -0.5, 0], [w / 3, 1.0, 0.14], GOLD, { rx: Math.PI });
        }
      };
    });

    // ------------------------------------------------ the great stamp
    /* It hangs in its gantry and grumbles.  When the rules are about to send
       somebody out it winds itself up; when they do, it comes down. */
    Rigs.register('postoffice_press', function (spec, ctx) {
      var was = 'idle', hit = -99, wound = -99;
      return {
        radius: 130,
        update: function (dt, t) {
          var ph = phase(ctx);
          if (ph === 'warn' && was !== 'warn') { wound = t; heard(ctx, 'pp_po_wind', spec.p, 1, 120); }
          if (ph === 'on' && was !== 'on') hit = t;
          was = ph;
        },
        draw: function (pen, t) {
          var P = spec.p, rest = spec.lift || 3.3, y, k = t - hit, w = t - wound, slow = t % 21;
          if (k >= 0 && k < 4) y = k < 0.16 ? rest * (1 - smooth(k / 0.16)) : (k < 1.1 ? 0 : rest * smooth((k - 1.1) / 2.6));
          else if (w >= 0 && w < 9 && was === 'warn') y = rest + 1.7 * smooth(w / 4) + Math.sin(t * 38) * 0.07;
          else y = rest + Math.sin(t * 0.6) * 0.3 - (slow < 1.4 ? rest * 0.7 * Math.sin(slow / 1.4 * Math.PI) : 0);
          var f = frame([P[0], P[1] + y, P[2]], 0, 1);
          pen.part(f, 'box', [0, 0.5, 0], [9.4, 1.0, 8.8], '#7a1220'); pen.part(f, 'box', [0, 1.7, 0], [9.0, 1.4, 8.4], BRASS, { m: 'metal' }); pen.part(f, 'box', [0, 2.6, 0], [6.4, 0.5, 6.0], BRASS_DK, { m: 'metal' });
          spell(pen, child(f, [0, 1.7, 4.26], 0, 0, 0), 'DELIVER', 1.1, '#fff0d2'); spell(pen, child(f, [0, 1.7, -4.26], 0, Math.PI, 0), 'DELIVER', 1.1, '#fff0d2');
          pen.part(f, 'sp_taper', [0, 4.6, 0], [3.4, 3.8, 3.4], WALNUT); pen.part(f, 'sph', [0, 7.0, 0], [5.0, 3.6, 5.0], RED, { m: 'metal' }); pen.part(f, 'cyl', [0, 6.0, 0], [3.9, 0.4, 3.9], GOLD, { m: 'metal' });
          pen.part(frame([P[0], (P[1] + y + 8.4 + spec.top) / 2, P[2]], 0, 1), 'cyl', [0, 0, 0], [1.5, Math.max(0.2, spec.top - P[1] - y - 8.4), 1.5], '#c8d0dc', { m: 'metal' });
          for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 5.5, 1.7, 0], [1.9, 0.8, 1.2], IRON); pen.part(frame([P[0] + s * 6.8, P[1] + y + 1.7, P[2]], 0, 1), 'box', [0, 0, 0], [1.1, 1.8, 14.4], IRON); }
          if (k >= 0 && k < 1.2) {     // dust and the shock of it
            for (var i = 0; i < 18; i++) { var a = i / 18 * TAU, r = 5 + k * 13; PP.puff && PP.puff(pen, [P[0] + Math.sin(a) * r, P[1] + 0.6 + k, P[2] + Math.cos(a) * r], k / 1.2, 3.2, '#f4e4c0', 0.6); }
            pen.part(frame([P[0], P[1] + 0.3, P[2]], 0, 1), 'torus', [0, 0, 0], [12 + k * 24, 0.5, 12 + k * 24], '#ffe0a0', { m: 'neon', a: 0.5 * (1 - k / 1.2) });
          }
          if (was === 'warn') for (i = 0; i < 2; i++) steam(pen, [P[0] + (i ? 6.8 : -6.8), P[1] + 16, P[2]], t * 2, i * 3, 2.2, '#ffffff', 5, 4, 0.6);
        }
      };
    });

    Rigs.register('postoffice_stampers', function (spec) {
      var at = spec.at_xz || [];
      return {
        radius: 30,
        draw: function (pen, t) {
          for (var i = 0; i < at.length; i++) {
            var k = Math.pow(Math.max(0, Math.sin(t * 2.1 - i * 0.9)), 8), f = frame([at[i][0], spec.p[1] - k * 2.9, at[i][1]], 0, 1);
            pen.part(f, 'cyl', [0, 1.7 + k * 1.4, 0], [0.5, 3.0 + k * 2.8, 0.5], '#c8d0dc', { m: 'metal' }); pen.part(f, 'box', [0, 0, 0], [1.5, 0.5, 1.3], BRASS, { m: 'metal' }); pen.part(f, 'box', [0, -0.34, 0], [1.3, 0.2, 1.1], ['#b01c28', '#2f55c8', '#17808a'][i]);
          }
        }
      };
    });

    // ------------------------------------------------ the telegraph office
    Rigs.register('postoffice_keys', function (spec, ctx) {
      var who = spec.people_xz || [], said = 0;
      return {
        radius: 40,
        draw: function (pen, t) {
          var M = MQ(), y = spec.p[1]; if (pen.away(spec.p) > 75) return;
          for (var i = 0; i < who.length; i++) {
            var W = who[i], f = frame([W[0], y, W[1]], W[2], 1), tap = Math.sin(t * 17 + i * 3) * Math.sin(t * 2.3 + i) > 0.3 ? 1 : 0;
            if (M) person(pen, f, PP.seated(1.9, { t: t, ll: 0, rl: 0, hat: i % 2 ? 'visor' : 'headset', hatColour: i % 2 ? '#2f9a5a' : INK, kit: [{ k: 'vest', c: NAVY }], nod: 0.22 + tap * 0.04, turn: Math.sin(t * 0.4 + i) * 0.15, aimL: PP.handAt(1, 0.6, 1.25), aimR: PP.handAt(-1, -0.35, 1.28 - tap * 0.12) }));
            // the tape, and where it has got to
            var g = child(f, [0.95, 3.0, 2.7], 0, 0, 0); pen.part(g, 'cyl', [0, 0.7, 0], [1.0, 0.16, 1.0], TILE, { rx: Math.PI / 2 }); pen.part(child(g, [0, 0.7, 0], 0, 0, t * 2), 'box', [0.28, 0, 0.1], [0.3, 0.1, 0.05], RED);
            for (var k = 0; k < 7; k++) pen.part(g, 'box', [0.5 + k * 0.16, -0.1 - k * 0.42 + Math.sin(k * 1.4 + t * 1.6) * 0.06, 0.3 + Math.sin(k * 0.9 + t * 1.3) * 0.16], [0.12, 0.46, 0.26], TILE);
          }
          var m = spec.map_p;
          if (m) for (i = 0; i < 16; i++) {
            var on = (Math.sin(t * (2 + i % 5) + i * 1.9) > 0.2), dz = (hash(i * 3) - 0.5) * 12, dy = (hash(i * 7 + 1) - 0.5) * 5.4;
            pen.part(frame([m[0] - 0.22, m[1] + dy, m[2] + dz], 0, 1), 'box', [0, 0, 0], [0.08, 0.28, 0.28], on ? ['#ffe04a', '#ff6a5a', '#ffffff'][i % 3] : '#3a4a6a', on ? { m: 'neon' } : null);
            if (i % 4 === 0) { var u = (t * 0.5 + i * 0.13) % 1, j = (i + 4) % 16, ez = (hash(j * 3) - 0.5) * 12, ey = (hash(j * 7 + 1) - 0.5) * 5.4; pen.part(frame([m[0] - 0.24, m[1] + dy + (ey - dy) * u + Math.sin(u * Math.PI), m[2] + dz + (ez - dz) * u], 0, 1), 'box', [0, 0, 0], [0.08, 0.16, 0.5], '#ffffff', { m: 'neon' }); }
          }
          if (t - said > 26) { said = t; heard(ctx, 'pp_po_morse', spec.p, 0.7, 34); }
        }
      };
    });

    Rigs.register('postoffice_soup', function (spec) {
      var eat = spec.people_xz || [];
      return {
        radius: 36,
        draw: function (pen, t) {
          var M = MQ(), y = spec.p[1]; if (!M || pen.away(spec.p) > 75) return;
          var stir = t * 2.4;
          person(pen, frame(spec.cook_p, 0, 1), M.merge(M.idle(t, 1), { t: t, hat: 'chef', kit: [{ k: 'apron', c: '#ffffff' }], aimR: [-0.7 + Math.cos(stir) * 0.2, 1.75, 1.5 + Math.sin(stir) * 0.15], hold: 'spoon', aimL: PP.handAt(1, 0.8, 1.2), nod: 0.3, turn: Math.sin(t * 0.3) * 0.5 }));
          eat.forEach(function (e, i) {
            var f = frame([e[0], y, e[1]], e[2], 1), sp = M.sip(t, i + 3, -1);
            if (i === 2) person(pen, f, PP.seated(1.8, { t: t, ll: 0, rl: 0, lean: 0.55 + Math.sin(t * 1.1) * 0.02, nod: 0.5, tilt: 0.3, hat: 'peaked', hatColour: NAVY, band: RED, aimL: [0.5, 1.2, 1.4], aimR: [-0.5, 1.2, 1.4] }));
            else person(pen, f, PP.seated(1.8, { t: t, ll: 0, rl: 0, nod: sp.nod + 0.1, hat: i % 2 ? 'beanie' : 'peaked', hatColour: NAVY, band: RED, aimR: sp.aimR, hold: 'mug', holdColour: RED, aimL: PP.handAt(1, 0.6, 1.2), turn: Math.sin(t * 0.5 + i) * 0.4 }));
          });
          (spec.hot_path || []).forEach(function (h, i) { steam(pen, h, t, i * 2.3, 1.0, '#ffffff', 2.6, 3, 0.34); });
        }
      };
    });

    Rigs.register('postoffice_lens', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 80) return;
          var x = Math.sin(t * 0.33) * 3.2, P = spec.p, a = [P[0] + x, P[1], P[2]], low = spec.table + 2.4 + Math.sin(t * 0.5) * 0.4;
          pen.rod(a, [a[0], low + 0.3, a[2]], 0.22, BRASS, { m: 'metal' });
          var f = child(frame([a[0], low, a[2]], t * 0.2, 1), [0, 0, 0], 0.5 + Math.sin(t * 0.7) * 0.25, 0, 0);
          pen.part(f, 'torus', [0, 0, 0], [5.0, 0.9, 5.0], BRASS, { m: 'metal' }); pen.part(f, 'cyl', [0, 0, 0], [4.5, 0.16, 4.5], '#d8f0ff', { m: 'glass', a: 0.32 });
          // what it is looking at: an eye that is looking back
          var e = frame([P[0] + x * 0.9, spec.table + 0.1, P[2]], 0, 1), look = Math.sin(t * 0.9) * 0.5;
          pen.part(e, 'box', [0, 0, 0], [3.6, 0.08, 2.4], TILE, { dec: 'po_env3', dw: 1 }); if (Math.sin(t * 0.33) > 0.2) { pen.part(e, 'cyl', [0, 0.1, 0], [1.3, 0.1, 0.8], '#ffffff'); pen.part(e, 'cyl', [look, 0.16, 0], [0.5, 0.1, 0.5], INK); }
        }
      };
    });

    // ------------------------------------------------ the Postmaster General's office
    var RATE = [1, 1, -0.4, 6, -1, 0.1], SHIFT = [0, 5, 3, 0, 8, 2];
    Rigs.register('postoffice_office', function (spec, ctx) {
      var faces = spec.clocks_path || [];
      function hands(pen, p, h, m, r) {
        var f = frame(p, 0, 1);
        pen.part(child(f, [0, 0, 0], 0, 0, -h), 'box', [0, r * 0.26, 0.04], [r * 0.12, r * 0.56, 0.05], INK); pen.part(child(f, [0, 0, 0], 0, 0, -m), 'box', [0, r * 0.38, 0.1], [r * 0.08, r * 0.8, 0.05], RED);
      }
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 80) return;
          var d = new Date(t * 1000), mins = d.getHours() * 60 + d.getMinutes() + d.getSeconds() / 60, i;
          for (i = 0; i < faces.length; i++) { var m = (RATE[i] === 6 ? t * 3 : mins * RATE[i]) + SHIFT[i] * 60 + (i === 5 ? Math.sin(t * 9) * 0.6 : 0); hands(pen, faces[i], m / 720 * TAU, m / 60 * TAU, 1.0); }
          var G = spec.globe_p;
          if (G) {
            var g = child(frame(G, 0, 1), [0, 3.4, 0], 0.35, t * 0.35, 0);
            pen.part(g, 'sph', [0, 0, 0], [5.0, 5.0, 5.0], '#2f7ad0'); pen.part(child(frame(G, 0, 1), [0, 3.4, 0], 0.35, 0, 0), 'torus', [0, 0, 0], [6.0, 0.3, 6.0], BRASS, { rx: Math.PI / 2, m: 'metal' });
            [[0.5, 0.4, 1.6], [0.7, -0.5, 1.2], [2.6, 0.5, 1.9], [3.3, -0.3, 1.3], [4.6, 0.2, 1.5], [5.4, -0.7, 1.0]].forEach(function (L) { var cl = Math.cos(L[1]), q = [Math.sin(L[0]) * cl * 2.2, Math.sin(L[1]) * 2.2, Math.cos(L[0]) * cl * 2.2]; pen.part(g, 'sph', q, [L[2], L[2] * 0.8, L[2]], '#4ab060'); });
            for (i = 0; i < 3; i++) { var a = t * 0.9 + i * 2.1; pen.part(child(frame(G, 0, 1), [Math.sin(a) * 3.3, 3.4 + Math.sin(a * 2 + i) * 1.3, Math.cos(a) * 3.3], 0, a + Math.PI / 2, 0), 'box', [0, 0, 0], [0.1, 0.34, 0.5], '#ffffff'); }
          }
          if (spec.fire_p && PP.flame) { PP.flame(pen, [spec.fire_p[0] - 0.9, spec.fire_p[1], spec.fire_p[2]], t, 1.5, 1); PP.flame(pen, [spec.fire_p[0] + 0.9, spec.fire_p[1], spec.fire_p[2]], t, 1.3, 4); }
          if (spec.eyes_p) {           // his eyes follow you; they are allowed to
            var e = eyeOf(ctx), dx = e ? clamp((e[0] - spec.eyes_p[0]) / 16, -1, 1) : Math.sin(t * 0.4);
            for (var s = -1; s <= 1; s += 2) { var q = frame([spec.eyes_p[0] + s * 0.36, spec.eyes_p[1], spec.eyes_p[2]], 0, 1); pen.part(q, 'box', [0, 0, 0], [0.4, 0.2, 0.06], '#ffffff'); pen.part(q, 'box', [dx * 0.1, 0, 0.05], [0.16, 0.18, 0.06], INK); }
          }
          if (spec.chief_p) { var M = MQ(); if (M) person(pen, frame(spec.chief_p, Math.PI, 1), M.merge(M.idle(t, 7), PP.seated(1.9, { t: t, ll: 0, rl: 0, hat: 'peaked', hatColour: NAVY, band: GOLD, wear: [{ k: 'sash', c: RED }], aimL: PP.handAt(1, 0.5, 1.3), aimR: [-0.5, 1.4 + Math.abs(Math.sin(t * 3)) * 0.2, 1.5], hold: function (pn, h) { pn.part(h, 'feather', [0, 0.7, 0.2], [0.5, 1.6, 0.06], '#ffffff', { rz: 0.3 }); }, nod: 0.25 }))); }
        }
      };
    });

    Rigs.register('postoffice_sleepers', function (spec) {
      var beds = spec.beds_xz || [];
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 80) return;
          beds.forEach(function (b, i) {
            var f = frame([b[0], spec.p[1] + b[3], b[1]], b[2], 1), br = 1 + Math.sin(t * 1.5 + i * 1.7) * 0.07;
            pen.part(f, 'rhead', [0, 0.95, -3.1], [1.5, 1.2, 1.4], '#e8d9b8'); pen.part(f, 'rbox', [0, 0.55 * br, 0.6], [2.6, 1.3 * br, 5.6], i % 2 ? '#d8281f' : '#2f55c8', { dec: 'po_quilt', dw: 1 });
            if (i % 2 === 0) { pen.part(f, 'cone', [0.1, 1.7, -3.3], [1.3, 1.5, 1.3], RED, { rx: -0.9 }); pen.part(f, 'sph', [0.1, 2.0, -4.0], [0.5, 0.5, 0.5], TILE); }
            for (var k = 0; k < 3; k++) { var u = (t * 0.25 + i * 0.37 + k / 3) % 1, h = 0.5 + u * 0.7; spell(pen, child(frame([point(f, [0, 0, -3.2])[0] + 1.2 + u * 1.4, point(f, [0, 0, 0])[1] + 1.8 + u * 2.6, point(f, [0, 0, -3.2])[2]], b[2] + Math.PI, 1), [0, 0, 0], 0, 0, 0.3), 'Z', h * (u > 0.9 ? (1 - u) * 10 : 1), '#dfe8ff'); }
          });
          if (spec.stove_p) { PP.flame && PP.flame(pen, spec.stove_p, t, 1.0, 2); }
        }
      };
    });

    // ------------------------------------------------ the clock
    Rigs.register('postoffice_hands', function (spec) {
      return {
        radius: 260,
        draw: function (pen, t) {
          var d = new Date(t * 1000), m = d.getMinutes() + d.getSeconds() / 60, h = (d.getHours() % 12) + m / 60, f = frame(spec.p, 0, 1), r = spec.r || 5.6;
          var H = child(f, [0, 0, 0], 0, 0, -h / 12 * TAU), N = child(f, [0, 0, 0.3], 0, 0, -m / 60 * TAU);
          pen.part(H, 'box', [0, r * 0.27, 0], [0.62, r * 0.66, 0.2], '#18204a'); pen.part(H, 'box', [0, r * 0.6, 0], [1.1, 0.5, 0.2], '#18204a', { rz: Math.PI / 4 });
          pen.part(N, 'box', [0, r * 0.4, 0], [0.4, r * 0.98, 0.16], RED); pen.part(f, 'cyl', [0, 0, 0.3], [1.1, 0.6, 1.1], GOLD, { rx: Math.PI / 2, m: 'metal' });
          var s = child(f, [0, 0, 0.5], 0, 0, -(Math.floor(t) + smooth((t % 1) * 4)) / 60 * TAU); pen.part(s, 'box', [0, r * 0.36, 0], [0.12, r * 1.1, 0.06], '#2f55c8');
        }
      };
    });
    Rigs.register('postoffice_works', function (spec, ctx) {
      var rung = -1;
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          var P = spec.p, tick = Math.floor(t) + smooth((t % 1) * 5), i;
          [[0, 6.0, 0, 6.6, 0.12, BRASS], [3.3, 3.9, 0.7, 3.4, -0.24, '#c8d0dc'], [-3.2, 4.2, 0.7, 3.8, -0.2, GOLD], [-2.0, 8.0, -0.7, 2.4, 0.4, '#c8d0dc'], [2.6, 7.9, -0.7, 2.8, 0.36, BRASS], [0.6, 9.4, 0.7, 1.8, -0.6, GOLD]].forEach(function (g) {
            for (var z = -1; z <= 1; z += 2) { var f = child(frame([P[0] + g[0], P[1] + g[1], P[2] + g[2] + z * 1.7], 0, 1), [0, 0, 0], 0, 0, tick * g[4]); pen.part(f, 'cog', [0, 0, 0], [g[3], g[3], 0.5], g[5], { m: 'metal' }); pen.part(f, 'box', [0, 0, 0.3], [g[3] * 0.8, 0.3, 0.1], INK); pen.part(f, 'box', [0, 0, 0.3], [0.3, g[3] * 0.8, 0.1], INK); }
            pen.part(frame([P[0] + g[0], P[1] + g[1], P[2] + g[2]], 0, 1), 'cyl', [0, 0, 0], [0.4, 6.4, 0.4], BRASS, { rx: Math.PI / 2, m: 'metal' });
          });
          var sw = Math.sin(t * Math.PI) * 0.34, q = child(frame([P[0] + 9.6, P[1] + 14.8, P[2] - 1], 0, 1), [0, 0, 0], 0, 0, sw);
          pen.part(q, 'box', [0, -5.2, 0], [0.24, 10.4, 0.24], BRASS, { m: 'metal' }); pen.part(q, 'cyl', [0, -10.4, 0], [3.4, 0.5, 3.4], GOLD, { rx: Math.PI / 2, m: 'metal' }); pen.part(q, 'box', [0, -10.4, 0.34], [1.8, 1.2, 0.06], TILE, { dec: 'po_env3' });
          for (i = 0; i < 2; i++) { var y = P[1] + 5 + 4 * Math.sin(t * 0.05 + i * Math.PI); pen.part(frame([P[0] - 8.4 + i * 1.8, y, P[2] + 2], 0, 1), 'cyl', [0, 0, 0], [1.4, 3.2, 1.4], RED, { m: 'metal' }); pen.rod([P[0] - 8.4 + i * 1.8, y + 1.6, P[2] + 2], [P[0] - 8.4 + i * 1.8, P[1] + 14.9, P[2] + 2], 0.1, IRON); }
          var m = Math.floor(t / 60); if (m !== rung && rung >= 0) heard(ctx, 'pp_po_bell', P, 0.7, 70); rung = m;
        }
      };
    });

    // ------------------------------------------------ the pigeon post
    /* All boxes.  Some walk about the loft; the others go out by the window,
       round the letter, and come home, each with its satchel. */
    Rigs.register('postoffice_pigeons', function (spec, ctx) {
      var F = global.Fauna, birds = [], R = route(spec.out_path || [[0, 0, 0], [1, 0, 0]], true), box = spec.in_rect || [0, 1, 0, 1], n = spec.n || 7, out = spec.out || 4, scare = 0;
      return {
        radius: 120, blocks: true,
        draw: function (pen, t) {
          if (!F || !F.bird) return;
          var q = nearest(ctx, spec.p, 11, 6); scare = approach(scare, q && q.d < 5 ? 1 : 0, 1.5, 0.05);
          for (var i = 0; i < n; i++) {
            var away = i < out, p, yaw, mode, o;
            if (away) { var s = t * 11 + i * R.all / out, at = R.at(s), bob = Math.sin(t * 1.3 + i * 2) * 1.1; p = [at.p[0] + Math.sin(i * 2.2) * 1.4, at.p[1] + bob * 0.5, at.p[2] + Math.cos(i * 1.7) * 1.4]; yaw = at.yaw; mode = 'fly'; }
            else {
              var u = t * 0.16 + i * 1.9, k = Math.floor(u), w = smooth((u - k) * 2.2), a = [box[0] + (box[1] - box[0]) * hash(i * 31 + k), box[2] + (box[3] - box[2]) * hash(i * 17 + k * 3)], b = [box[0] + (box[1] - box[0]) * hash(i * 31 + k + 1), box[2] + (box[3] - box[2]) * hash(i * 17 + k * 3 + 3)];
              p = [a[0] + (b[0] - a[0]) * w, spec.p[1], a[1] + (b[1] - a[1]) * w]; yaw = Math.atan2(b[0] - a[0], b[1] - a[1]); mode = 'stand'; o = { yaw: yaw, peck: w >= 1 ? Math.max(0, Math.sin(t * 3 + i)) * 0.5 : 0 };
            }
            if (pen.away(p) > 150) continue;
            var B = birds[i] || (birds[i] = { A: F.bird('pigeon', 40 + i), S: F.state(p, yaw, 40 + i) });
            F.place(B.A, B.S, p, t, mode, o || { yaw: yaw }); F.draw(pen, B.A, B.S, t, F.lod(pen, p));
            var g = frame([p[0], p[1], p[2]], yaw, 1);
            pen.part(g, 'box', [0.34, mode === 'fly' ? -0.1 : 0.55, 0], [0.16, 0.34, 0.44], RED_DK); pen.part(g, 'box', [0.43, mode === 'fly' ? -0.02 : 0.62, 0], [0.04, 0.14, 0.2], GOLD, { m: 'metal' });
          }
        }
      };
    });

    // ------------------------------------------------ the basement
    Rigs.register('postoffice_boiler', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 80) return;
          var D = spec.door_p, i, M = MQ();
          if (PP.flame) for (i = 0; i < 3; i++) PP.flame(pen, [D[0] + 0.2, D[1], D[2] - 1 + i], t, 1.1, i * 2);
          pen.part(frame([D[0] + 2.4, spec.p[1] + 0.3, D[2]], 0, 1), 'cyl', [0, 0, 0], [6.5, 0.05, 6.5], '#ff8a2a', { m: 'neon', a: 0.14 + 0.05 * Math.sin(t * 11) });
          var g = spec.gauge_p, n = child(frame(g, Math.PI / 2, 1), [0, 0, 0], 0, 0, -0.6 + Math.sin(t * 0.7) * 0.7 + Math.sin(t * 13) * 0.04); pen.part(n, 'box', [0, 0.3, 0.03], [0.08, 0.7, 0.04], RED);
          for (i = 0; i < 2; i++) { var k = Math.sin(t * 3.2 + i * Math.PI), f = frame([D[0] - 3 - i * 5.6, spec.p[1] + 9.0 + k * 0.7, D[2] + 3.9], 0, 1); pen.part(f, 'cyl', [0, 0, 0], [0.8, 2.6, 0.8], '#c8d0dc', { m: 'metal' }); pen.part(f, 'box', [0, -1.4, 0], [1.3, 0.4, 1.3], BRASS, { m: 'metal' }); }
          steam(pen, [D[0] - 2.4, spec.p[1] + 10.2, D[2]], t, 2, 1.8); steam(pen, [D[0] - 9, spec.p[1] + 10.2, D[2]], t, 5, 1.6);
          if (M) {                     // the stoker: dig, turn, throw
            var u = (t * 0.42) % 1, dig = u < 0.35 ? smooth(u / 0.35) : 1 - smooth((u - 0.35) / 0.2), fling = u > 0.6 ? Math.sin((u - 0.6) / 0.4 * Math.PI) : 0, S = spec.stoker_p;
            person(pen, frame(S, u > 0.48 && u < 0.95 ? (spec.throw || -1.57) : (spec.dig || 0.6), 1), M.merge(M.idle(t, 3), { t: t, hat: 'flatcap', hatColour: '#3a3634', kit: [{ k: 'neckerchief', c: RED }], wear: ['braces'], lean: 0.25 * dig + 0.1, aimR: [-0.5, 1.2 - dig * 0.5 + fling * 0.8, 1.4], aimL: [0.5, 1.5 - dig * 0.3 + fling * 0.7, 1.4],
              hold: function (pn, h) { var b = child(h, [0, 0, 0], 0.5 + dig * 0.3 - fling * 0.7, 0.3, 0); pn.part(b, 'box', [0, 0, 1.1], [0.14, 0.14, 2.8], OAK); pn.part(b, 'box', [0, -0.05, 2.7], [0.9, 0.16, 1.0], IRON, { m: 'metal' }); if (u > 0.3 && u < 0.72) pn.part(b, 'rbox', [0, 0.2, 2.7], [0.7, 0.4, 0.8], '#1c1a1a'); } }));
          }
        }
      };
    });

    Rigs.register('postoffice_bombs', function (spec) {
      return {
        radius: 36,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 80) return;
          var M = MQ(), i, P = spec.probe_p;
          (spec.tick_path || []).forEach(function (p, k) { var on = Math.floor(t * (k ? 1.4 : 2)) % 2; pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [0.5, 0.4, 0.5], on ? '#ff4a3a' : '#5a1410', on ? { m: 'neon' } : null); pen.part(child(frame([p[0], p[1] - 0.7, p[2]], 0, 1), [0, 0, 0], 0, 0, -Math.floor(t * 2) * 0.5), 'box', [0, 0.3, 0.1], [0.08, 0.6, 0.06], RED); });
          if (M && P) {                // the expert, at the far end of a long stick
            var poke = Math.sin(t * 1.3), f = frame(P, spec.yaw || 0, 1);
            person(pen, f, M.merge(M.idle(t, 5), { t: t, hat: 'bubble', band: '#5a6a30', kit: [{ k: 'vest', c: '#5a6a30' }], wear: [{ k: 'mitts', c: '#4a5628' }], lean: 0.1 + poke * 0.05, aimR: [-0.5, 1.5, 1.5], aimL: [0.5, 1.6, 1.5], ll: -0.3, rl: 0.3, bob: -0.1,
              hold: function (pn, h) { pn.part(h, 'box', [0.3, 0.05 + poke * 0.1, 3.0 + poke * 0.5], [0.12, 0.12, 6.4], OAK); pn.part(h, 'sph', [0.3, 0.05 + poke * 0.16, 6.3 + poke * 0.5], [0.4, 0.4, 0.4], RED); } }));
          }
          var b = spec.box_p; if (b) { var sh = Math.sin(t * 0.8) > 0.86 ? Math.sin(t * 50) * 0.06 : 0; parcel(pen, frame([b[0] + sh, b[1], b[2]], 0.4, 1.3), 3); }
        }
      };
    });

    Rigs.register('postoffice_train', function (spec, ctx) {
      var hooted = -1;
      return {
        radius: 90,
        draw: function (pen, t) {
          var cyc = 30, run = Math.floor(t / cyc), u = t - run * cyc, dir = run % 2 ? -1 : 1, x;
          if (u < 6) x = -110 + 110 * (1 - Math.pow(1 - u / 6, 2)); else if (u < 15) x = 0; else if (u < 22) x = Math.pow((u - 15) / 7, 2) * 130; else return;
          if (run !== hooted && u < 1) { hooted = run; heard(ctx, 'pp_po_whistle', spec.p, 0.6, 80); }
          for (var c = 0; c < 4; c++) {
            var cx = spec.p[0] + dir * (x - c * 9.4 + 12), f = frame([cx, spec.p[1] + Math.sin(t * 9 + c) * 0.03, spec.p[2]], dir > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
            if (Math.abs(cx - spec.p[0]) > 62) continue;
            pen.part(f, 'box', [0, 0.9, 0], [3.4, 0.6, 8.6], INK);
            for (var w = 0; w < 4; w++) pen.part(child(f, [w & 1 ? 1.5 : -1.5, 0.55, w & 2 ? 2.6 : -2.6], dir * x * 1.8, 0, 0), 'cyl', [0, 0, 0], [1.1, 0.3, 1.1], '#c8d0dc', { rz: Math.PI / 2, m: 'metal' });
            if (c === 0) {
              pen.part(f, 'rbox', [0, 2.7, 0.2], [3.5, 3.0, 8.0], RED); pen.part(f, 'box', [0, 2.3, 0.2], [3.56, 0.3, 8.04], GOLD); pen.part(f, 'box', [0, 4.3, -1.4], [3.0, 0.5, 4.0], CREAM);
              pen.part(f, 'sph', [0, 2.6, 4.2], [1.3, 1.3, 0.6], '#fff6d0', { m: 'neon' }); pen.part(f, 'cone', [0, 2.6, 11], [5.4, 13, 5.4], '#fff2c0', { rx: -Math.PI / 2, m: 'neon', a: 0.10 }); spell(pen, child(f, [1.8, 3.3, 0], 0, Math.PI / 2, 0), 'NO. 0', 0.9, GOLD); spell(pen, child(f, [-1.8, 3.3, 0], 0, -Math.PI / 2, 0), 'NO. 0', 0.9, GOLD);
            } else {
              pen.part(f, 'box', [0, 2.0, 0], [3.5, 1.7, 8.2], c % 2 ? TEAL : NAVY); pen.part(f, 'box', [0, 2.9, 0], [3.7, 0.2, 8.4], BRASS, { m: 'metal' });
              for (var i = 0; i < 4; i++) { if ((i + c) % 3) pen.part(f, 'rbox', [(i % 2 ? 0.8 : -0.8), 3.4, -2.8 + i * 1.9], [1.5, 1.7, 1.7], i % 2 ? '#cbb98e' : '#c2b084'); else parcel(pen, child(f, [i % 2 ? 0.7 : -0.7, 2.7, -2.8 + i * 1.9], 0, i, 0), 70 + i + c * 5, true); }
            }
          }
        }
      };
    });

    // ------------------------------------------------ the sea of letters
    Rigs.register('postoffice_sea', function (spec, ctx) {
      return {
        radius: 80,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 110) return;
          var L = spec.light_p, a = t * 0.7, i, s;
          // the lamp goes round: two long soft blades of light
          for (s = 0; s < 2; s++) { var f = frame(L, a + s * Math.PI, 1); pen.part(child(f, [0, 0, 0], 0.05, 0, 0), 'cone', [0, 0, 15], [5, 30, 3.0], '#fff2c0', { rx: -Math.PI / 2, m: 'neon', a: 0.11 }); pen.part(f, 'box', [0, 0, 1.4], [1.4, 1.5, 0.2], '#ffffff', { m: 'neon' }); }
          // letters to Santa, on their way up
          var H = spec.hearth_p;
          for (i = 0; i < 8; i++) { var u = (t * 0.22 + i / 8) % 1, q = child(frame([H[0] + 0.6 * (1 - u) * 4 * Math.pow(1 - u, 2), H[1] + 0.6 + u * 7.0, H[2] + Math.sin(t * 2 + i * 2) * 0.9], t * 1.3 + i, 1), [0, 0, 0], Math.sin(t * 3 + i) * 0.5, 0, 0.3); pen.part(q, 'box', [0, 0, 0], [1.3, 0.05, 0.9], PAPERS[i % 5], { dec: 'po_env1', dw: 1 }); }
          if (PP.flame) for (i = 0; i < 3; i++) PP.flame(pen, [H[0], H[1], H[2] - 1.4 + i * 1.4], t, 1.5, i * 3, ['#4ab8ff', '#a0e0ff', '#ffffff']);
          // what comes in by the pillar box
          var D = spec.drop_p;
          for (i = 0; i < 9; i++) { u = (t * 0.16 + i / 9) % 1; var w = Math.sin(u * 14 + i) * 1.6; q = child(frame([D[0] + w, D[1] + (spec.fall || 20) * (1 - u), D[2] + Math.cos(u * 11 + i * 2) * 1.6], u * 9 + i, 1), [0, 0, 0], Math.sin(u * 20 + i) * 0.6, 0, Math.cos(u * 17) * 0.5); pen.part(q, 'box', [0, 0, 0], [1.4, 0.05, 1.0], PAPERS[i % 5], { dec: 'po_env' + (1 + i % 4), dw: 1 }); }
          // paper cranes, and the top of the swell stirring
          for (i = 0; i < 5; i++) { var th = t * 0.22 + i * 1.3, c = [spec.p[0] + Math.sin(th) * (26 + i * 2), spec.p[1] + 7.4 + Math.sin(t * 0.7 + i * 2) * 0.9 - (Math.cos(th) > 0 ? 1.4 : 0), spec.p[2] + Math.cos(th) * 12], g = frame(c, th + Math.PI / 2, 1.2), fl = Math.sin(t * 5 + i) * 0.6; pen.part(g, 'box', [0, 0, 0], [0.34, 0.3, 1.3], PAPERS[i]); pen.part(child(g, [0.1, 0.1, 0], 0, 0, fl), 'box', [0.8, 0, 0], [1.6, 0.05, 0.8], PAPERS[i]); pen.part(child(g, [-0.1, 0.1, 0], 0, 0, -fl), 'box', [-0.8, 0, 0], [1.6, 0.05, 0.8], PAPERS[i]); pen.part(g, 'box', [0, 0.4, 0.8], [0.16, 0.7, 0.2], PAPERS[i], { rx: 0.5 }); }
          for (i = 0; i < 14; i++) { var k = Math.sin(t * 0.8 + i * 1.9); q = child(frame([spec.p[0] - 36 + (i * 29) % 72, spec.p[1] + 3.9 + k * 0.5, spec.p[2] - 16 + (i * 13) % 36], i, 1), [0, 0, 0], k * 0.25, 0, Math.cos(t * 0.7 + i) * 0.3); if (k > 0) pen.part(q, 'box', [0, 0, 0], [1.3, 0.05, 0.9], PAPERS[i % 5]); }
          // the one with your name on it
          var E = spec.desk_p, me = global.BH && global.BH.user && global.BH.user.name ? String(global.BH.user.name).toUpperCase().replace(/[^A-Z0-9 ]/g, '').slice(0, 14) : 'YOU', near = pen.away(E) < 30;
          q = child(frame(E, 0, 1), [0, 0.1 + Math.sin(t) * 0.04, 0], -0.5, 0, 0); pen.part(q, 'box', [0, 0, 0], [2.6, 1.7, 0.08], TILE); pen.part(q, 'box', [0.95, 0.5, 0.06], [0.4, 0.5, 0.04], RED);
          if (near) { spell(pen, child(q, [0, 0.1, 0.06], 0, 0, 0), me || 'YOU', Math.min(0.4, 2.9 / (me.length || 3)), TILE); }
        }
      };
    });

    // ------------------------------------------------ out in the snow
    /* The drivers round their brazier, and the vans ticking over: wipers,
       exhaust, a hazard light somebody has forgotten. */
    Rigs.register('postoffice_yard', function (spec) {
      var vans = spec.vans_xz || [], men = spec.men_xz || [];
      return {
        radius: 90,
        draw: function (pen, t) {
          var i, M = MQ(), B = spec.fire_p;
          for (i = 0; i < vans.length; i++) {
            var x = vans[i][0], z = vans[i][1];
            for (var s = -1; s <= 1; s += 2) {
              var w = child(frame([x + s * 1.5 - 0.9, 6.5, z - 0.16], 0, 1), [0, 0, 0], 0, 0, -0.1 - (0.5 + 0.5 * Math.sin(t * 2.6 + i)) * 1.1);
              pen.part(w, 'box', [0, 1.1, 0], [0.12, 2.2, 0.08], '#20232c');
              if (Math.floor(t * 1.4 + i * 0.5) % 2) pen.part(frame([x + s * 3.3, 5.6, z - 4.5], 0, 1), 'box', [0, 0, 0], [0.5, 0.36, 0.16], '#ffb03a', { m: 'neon' });
            }
            steam(pen, [x + 3.4, 1.4, z + 2.6], t * 1.4, i * 2.1, 1.3, '#dfe6f4', 1.6, 3, 0.35);
          }
          if (B && PP.flame) {
            for (i = 0; i < 4; i++) PP.flame(pen, [B[0] + Math.sin(i * 1.7) * 0.6, B[1], B[2] + Math.cos(i * 1.7) * 0.6], t, 1.3 - i * 0.12, i * 3);
            for (i = 0; i < 6; i++) { var u = (t * 0.5 + i / 6) % 1; pen.part(frame([B[0] + Math.sin(i * 9 + t) * 0.8 * u, B[1] + 1 + u * 6, B[2] + Math.cos(i * 5 + t) * 0.8 * u], t + i, 1), 'box', [0, 0, 0], [0.12, 0.12, 0.12], '#ffb03a', { m: 'neon', a: 1 - u }); }
          }
          if (M && pen.away(spec.p) < 85) men.forEach(function (m, k) {
            var o = M.merge(M.idle(t, k * 3 + 1), { t: t, hat: k ? 'flatcap' : 'peaked', hatColour: k ? '#5a5046' : NAVY, band: RED, kit: [{ k: 'scarf', c: [RED, '#ffb03a', TEAL][k % 3] }] });
            if (k === 1) { var sp = M.sip(t, 3, -1); o.aimR = sp.aimR; o.nod = sp.nod; o.hold = 'mug'; o.holdColour = RED; } else { o.aimL = [0.5, 1.7 + Math.sin(t * 9) * 0.05, 1.5]; o.aimR = [-0.5, 1.7 + Math.cos(t * 9) * 0.05, 1.5]; o.bob = -Math.abs(Math.sin(t * 2.4 + k)) * 0.06; }
            person(pen, frame([m[0], m[3] || 0, m[1]], m[2], 1), o);
          });
        }
      };
    });

    // somebody doing the last collection by way of the pond
    Rigs.register('postoffice_skater', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var M = MQ(), w = 0.62, a = t * w, A = spec.a || 4.8, B = spec.b || 4.2, P = spec.p; if (!M || pen.away(P) > 110) return;
          var at = function (k) { return [P[0] + Math.sin(k) * A, P[1], P[2] + Math.sin(2 * k) * B]; }, p = at(a), q = at(a + 0.02), yaw = Math.atan2(q[0] - p[0], q[2] - p[2]), side = Math.sin(2 * a) > 0 ? 1 : -1, glide = Math.sin(t * 2.2);
          person(pen, frame(p, yaw, 1), M.merge(M.idle(t, 2), { t: t, hat: 'peaked', hatColour: NAVY, band: RED, kit: ['satchel', { k: 'scarf', c: '#ffb03a' }], lean: 0.22, sway: 0.16 * side, aimL: [1.9, 1.7 + glide * 0.3, 0.9], aimR: [-1.9, 1.7 - glide * 0.3, 0.9], ll: glide > 0 ? 0.65 * glide : -0.1, rl: glide > 0 ? -0.1 : -0.65 * glide,
            hold: function (pn, h) { pn.part(h, 'box', [0, 0.1, 0.5], [0.9, 0.06, 0.6], PAPERS[1]); } }));
          for (var i = 1; i < 9; i++) { var c = at(a - i * 0.09), d = at(a - i * 0.09 + 0.02); pen.part(frame([c[0], P[1] + 0.02, c[2]], Math.atan2(d[0] - c[0], d[2] - c[2]), 1), 'box', [0, 0, 0], [0.1, 0.03, 0.9], '#ffffff', { a: 1 - i / 9 }); }
        }
      };
    });

    /* KEVIN.  A kennel as big as a shed, a growl as big as the kennel, two
       eyes at the back of it -- and, when you come close enough, Kevin. */
    Rigs.register('postoffice_dog', function (spec, ctx) {
      var out = 0, said = -9, woke = 0;
      return {
        radius: 60, blocks: true,
        draw: function (pen, t) {
          var q = nearest(ctx, spec.p, 17, 6), P = spec.p, want = q ? 1 : 0, i;
          out = approach(out, want, want ? 2.2 : 0.8, 0.016); woke = approach(woke, q ? 1 : 0, 3, 0.016);
          if (q && t - said > 4.6) { said = t; heard(ctx, q.d < 9 ? 'pp_po_woof' : 'pp_po_growl', P, 1, 40); }
          // the eyes, which are not his
          var blink = (t % 5.3) < 0.16 ? 0.1 : 1, look = q ? clamp((q.p[2] - P[2]) * 0.08, -0.3, 0.3) : Math.sin(t * 0.5) * 0.2, e = frame([P[0] + 2.4, P[1] + 2.9, P[2] + look], -Math.PI / 2, 1);
          for (i = -1; i <= 1; i += 2) pen.part(e, 'box', [i * 0.7, 0, 0], [0.5, 0.42 * blink, 0.1], '#ffe04a', { m: 'neon' });
          // Kevin, who is about as long as a loaf
          var hop = Math.abs(Math.sin(t * 11)) * 0.22 * out, d = 0.4 + out * 3.6, yaw = q ? Math.atan2(q.p[0] - (P[0] - d), q.p[2] - P[2]) : -Math.PI / 2, f = frame([P[0] - d, P[1] + hop, P[2]], yaw, 0.9);
          if (out > 0.04) {
            var C = '#8a4a24', D = '#5a2c14', wag = Math.sin(t * 22) * 0.7;
            pen.part(f, 'box', [0, 0.62, 0], [0.7, 0.62, 2.1], C); pen.part(f, 'box', [0, 0.6, 0.1], [0.74, 0.3, 0.9], RED);
            for (i = 0; i < 4; i++) pen.part(child(f, [i & 1 ? 0.24 : -0.24, 0.36, i & 2 ? 0.8 : -0.8], Math.sin(t * 22 + i * 1.6) * 0.5 * out, 0, 0), 'box', [0, -0.18, 0], [0.2, 0.36, 0.22], D);
            var h = child(f, [0, 1.05, 1.15], -0.1 + Math.sin(t * 3) * 0.08, 0, Math.sin(t * 2.1) * 0.2);
            pen.part(h, 'box', [0, 0.1, 0], [0.66, 0.62, 0.66], C); pen.part(h, 'box', [0, -0.04, 0.5], [0.4, 0.34, 0.5], '#a8683a'); pen.part(h, 'box', [0, 0.08, 0.78], [0.2, 0.16, 0.1], INK);
            for (i = -1; i <= 1; i += 2) { pen.part(child(h, [i * 0.36, 0.28, -0.05], 0, 0, i * (0.25 + hop)), 'box', [0, -0.28, 0], [0.12, 0.62, 0.4], D); pen.part(h, 'box', [i * 0.18, 0.2, 0.34], [0.12, 0.14, 0.04], '#ffffff'); pen.part(h, 'box', [i * 0.18, 0.2, 0.37], [0.07, 0.1, 0.04], INK); }
            pen.part(child(f, [0, 0.85, -1.05], -0.8, wag, 0), 'box', [0, 0.3, 0], [0.14, 0.7, 0.14], D);
            pen.part(h, 'box', [0, -0.2, 0.72], [1.0, 0.5, 0.08], NAVY); pen.part(h, 'box', [0.3, -0.42, 0.72], [0.3, 0.3, 0.08], NAVY);      // (a postman's trouser leg, some of it)
          }
          // the chain, far too thick for him
          for (i = 0; i < 8; i++) { var u = i / 7, cx = P[0] + 0.6 - u * (d + 0.4), cy = P[1] + 0.2 + Math.sin(u * Math.PI) * 0.2 * (1 - out) + u * 0.5 * out; pen.part(frame([cx, cy, P[2] + 0.1], 0, 1), 'box', [0, 0, 0], [0.5, i % 2 ? 0.16 : 0.4, i % 2 ? 0.4 : 0.16], '#8a94a4', { m: 'metal' }); }
        }
      };
    });

    /* Something in the dark that looks back.  ``eyes_xz``: [x, z, yaw, y,
       size]; where there is a ``paw_p`` a paw comes out for a biscuit. */
    Rigs.register('postoffice_eyes', function (spec, ctx) {
      var said = -20;
      return {
        radius: 60, blocks: true,
        draw: function (pen, t) {
          (spec.eyes_xz || []).forEach(function (E, k) {
            var p = [E[0], E[3], E[1]], s = E[4] || 1, V = eyeOf(ctx), f = frame(p, E[2], s), dx = 0, dy = 0;
            if (pen.away(p) > 70) return;
            if (V) { var l = Math.hypot(V[0] - p[0], V[2] - p[2]) || 1, a = Math.atan2(V[0] - p[0], V[2] - p[2]) - E[2]; dx = clamp(Math.sin(a), -1, 1) * 0.13; dy = clamp((V[1] - p[1]) / l, -1, 1) * 0.1; }
            var shut = ((t + k * 1.7) % 4.1) < 0.14 ? 0.12 : 1;
            for (var i = -1; i <= 1; i += 2) { pen.part(f, 'box', [i * 0.42, 0, 0], [0.5, 0.5 * shut, 0.06], '#fff6c8', { m: 'neon' }); pen.part(f, 'box', [i * 0.42 + dx, dy * shut, 0.05], [0.2, 0.28 * shut, 0.06], '#14161c'); }
          });
          var P = spec.paw_p;
          if (P) {
            var u = (t % 9) / 9, o = u < 0.25 ? smooth(u / 0.25) : (u < 0.6 ? 1 : 1 - smooth((u - 0.6) / 0.15)), pat = o > 0.9 ? Math.abs(Math.sin(t * 6)) * 0.5 : 0, f = child(frame(P, spec.yaw || 0, 1), [0, 0, 0], 0.5 - pat * 0.5, Math.sin(t * 1.1) * 0.5, 0);
            if (o > 0.02) { pen.part(f, 'box', [0, 0, 1.3 * o - 0.4], [0.9, 0.8, 2.6 * o], '#7a5ad8'); pen.part(f, 'box', [0, -0.1, 2.6 * o - 0.3], [1.2, 0.7, 0.9], '#8a6ae8'); for (var i = -1; i <= 1; i++) pen.part(f, 'box', [i * 0.4, -0.2, 2.6 * o + 0.26], [0.2, 0.24, 0.4], '#fff6e0'); }
            var b = nearest(ctx, P, 9, 5); if (b && t - said > 9) { said = t; heard(ctx, 'pp_po_growl', P, 0.8, 30); }
          }
        }
      };
    });

    /* What lives in the giant pigeonholes, waiting for a postman. */
    Rigs.register('postoffice_holes', function (spec) {
      return {
        radius: 70,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 110) return;
          var i, a, f, m = spec.moon_p, s = spec.santa_p, w = spec.sea_p, k = spec.socks_p, c = spec.camelot_p, r = spec.mars_p;
          if (m) {                     // THE MOON: a small one, and something in orbit
            f = frame([m[0], m[1] + Math.sin(t * 0.8) * 0.3, m[2]], 0, 1); pen.part(f, 'sph', [0, 0, 0], [3.0, 3.0, 3.0], '#fff2b8', { m: 'neon' }); pen.part(f, 'sph', [0.9, 0.5, 0.7], [1.0, 1.0, 1.0], '#e8d890', { m: 'neon' }); pen.part(f, 'sph', [1.0, -0.6, -0.5], [0.7, 0.7, 0.7], '#e8d890', { m: 'neon' });
            a = t * 1.1; pen.part(child(f, [Math.cos(a) * 2.3, Math.sin(a * 2) * 0.5, Math.sin(a) * 2.3], 0, -a, 0.3), 'box', [0, 0, 0], [0.9, 0.06, 0.6], '#ffffff', { dec: 'po_env1', dw: 1 });
          }
          if (s) {                     // SANTA: stuck, by the look of it
            for (i = -1; i <= 1; i += 2) { f = child(frame([s[0], s[1], s[2] + i * 0.75], Math.PI / 2, 1), [0, 0, 0], Math.sin(t * 6 + i) * 0.5, 0, 0); pen.part(f, 'rlimb', [0, -1.0, 0], [1.0, 2.0, 1.0], RED); pen.part(f, 'cyl', [0, -2.0, 0], [1.2, 0.5, 1.2], '#ffffff'); pen.part(f, 'rbox', [0, -2.6, 0.24], [1.0, 0.9, 1.5], INK); }
            pen.part(frame([s[0], s[1] + 0.3, s[2]], 0, 1), 'sph', [0, 0, 0], [2.6, 1.6, 3.2], RED); if (PP.puff) for (i = 0; i < 3; i++) { a = (t * 0.5 + i / 3) % 1; PP.puff(pen, [s[0] + Math.sin(i * 4) * 0.8, s[1] - 1 - a * 5, s[2] + Math.cos(i * 4)], a, 0.9, '#3a3634', 0.5); }
          }
          if (w) {                     // THE SEA: some of it
            for (i = 0; i < 5; i++) pen.part(frame([w[0], w[1] + 1.2 + Math.sin(t * 1.6 + i * 1.3) * 0.22, w[2] - 2.6 + i * 1.3], 0, 1), 'box', [0, -0.6, 0], [4.4, 1.3, 1.26], i % 2 ? '#3aa0e0' : '#2f88d0', { a: 0.85 });
            a = (t * 0.5) % 1; f = child(frame([w[0] + 0.6, w[1] + 1.4 + Math.sin(a * Math.PI) * 2.6, w[2] - 1.6 + a * 3.2], 0, 1), [0, 0, 0], (a - 0.5) * 2.4, 0, 0); if (a < 0.96) { pen.part(f, 'sph', [0, 0, 0], [0.5, 0.8, 1.6], '#ff8a3a'); pen.part(f, 'cone', [0, 0, -1.0], [0.2, 0.8, 0.9], '#ff8a3a', { rx: Math.PI / 2 }); }
          }
          if (k) for (i = 0; i < 9; i++) {   // SOCKS: one of each
            f = child(frame([k[0] + (i % 3) * 0.9 - 0.8, k[1] + 0.5 + Math.floor(i / 3) * 0.7, k[2] + ((i * 7) % 5) * 0.9 - 1.9], i * 1.3, 1), [0, 0, 0], 0, 0, Math.sin(t * 1.4 + i) * 0.16); pen.part(f, 'rbox', [0, 0.3, 0], [0.5, 1.0, 0.5], ['#ff8ac0', RED, '#2f55c8', '#ffe04a', TEAL][i % 5]); pen.part(f, 'rbox', [0, -0.1, 0.35], [0.5, 0.4, 1.0], ['#ffe04a', TILE, RED, '#2f55c8', '#ff8ac0'][i % 5]); }
          if (c) {                     // CAMELOT: a small castle with its flag up
            f = frame(c, Math.PI / 2, 1); for (i = 0; i < 4; i++) { var ox = i & 1 ? 1.5 : -1.5, oz = i & 2 ? 1.0 : -1.0; pen.part(f, 'cyl', [ox, 1.5, oz], [1.1, 3.0, 1.1], '#c8cede'); pen.part(f, 'cone', [ox, 3.7, oz], [1.4, 1.5, 1.4], RED); }
            pen.part(f, 'box', [0, 1.0, 0], [3.0, 2.0, 2.0], '#d8deec'); pen.part(f, 'box', [0, 0.7, 1.06], [0.9, 1.4, 0.1], WALNUT); for (i = 0; i < 4; i++) pen.part(f, 'box', [1.5 + 0.3 + i * 0.36, 4.9 + Math.sin(t * 6 - i) * 0.08 * i, 1.0], [0.38, 0.5, 0.06], '#ffe04a');
          }
          if (r) {                     // MARS, and who came to collect
            f = frame([r[0], r[1] + 2.6 + Math.sin(t * 1.2) * 0.3, r[2]], t * 0.9, 1); pen.part(f, 'sph', [0, 0, 0], [3.8, 0.9, 3.8], '#c8d0dc', { m: 'metal' }); pen.part(f, 'sph', [0, 0.5, 0], [1.9, 1.5, 1.9], '#9af0b0', { m: 'glass', a: 0.6 }); pen.part(f, 'sph', [0, 0.5, 0], [0.8, 0.9, 0.8], '#4ac060');
            for (i = 0; i < 6; i++) { a = i / 6 * TAU; pen.part(f, 'sph', [Math.sin(a) * 1.6, -0.1, Math.cos(a) * 1.6], [0.34, 0.34, 0.34], (Math.floor(t * 5) + i) % 3 ? '#8a5a20' : '#ffe04a', { m: 'neon' }); } pen.part(frame([r[0], r[1] + 1.2, r[2]], 0, 1), 'cone', [0, 0, 0], [3.0, 2.4, 3.0], '#b0ffc8', { m: 'neon', a: 0.16 });
          }
        }
      };
    });

    Rigs.register('postoffice_baker', function (spec) {
      var stops = (spec.round_path || []).map(function (p, i) { return { p: p, face: i === 2 ? -Math.PI / 2 : Math.PI / 2, dwell: i ? 3 : 4 }; });
      return {
        radius: 34,
        draw: function (pen, t) {
          var M = MQ(); if (!M || !PP.tour || stops.length < 2 || pen.away(spec.p) > 80) return;
          var at = PP.tour(stops, t, 3.0), o = M.merge(at.moving ? PP.stride(at.s, 0.44) : M.idle(t, 9), { t: t, hat: 'toque', kit: [{ k: 'apron', c: '#ffffff' }, { k: 'neckerchief', c: RED }], aimL: PP.handAt(1, 0.55, 1.3), aimR: PP.handAt(-1, -0.55, 1.2), nod: 0.12 });
          o.hold = function (pn, h) { pn.part(h, 'box', [0.55, 0.1, 1.2], [0.14, 0.14, 4.4], OAK); pn.part(h, 'box', [0.55, 0.14, 3.9], [1.5, 0.12, 1.7], HONEY); pn.part(h, 'rbox', [0.55, 0.55, 3.9], [0.9, 0.7, 1.3], '#d8913f'); pn.part(h, 'box', [0.55, 0.9, 3.9], [0.7, 0.06, 0.1], '#f2c878'); };
          person(pen, frame(at.p, at.yaw, 1), o);
          (spec.ovens_path || []).forEach(function (p, i) { if (PP.flame) PP.flame(pen, [p[0] + 0.5, p[1], p[2]], t, 0.9, i * 4); steam(pen, [p[0] - 0.4, p[1] + 2.0, p[2]], t, i * 3, 0.9, '#ffffff', 2, 3, 0.3); });
        }
      };
    });

    // the carol singers, who were going to post something and got talking
    Rigs.register('postoffice_singers', function (spec) {
      var who = spec.people_xz || [];
      return {
        radius: 40,
        draw: function (pen, t) {
          var M = MQ(); if (!M || pen.away(spec.p) > 95) return;
          who.forEach(function (W, i) {
            var sw = Math.sin(t * 1.9 + i * 0.2), o = M.merge(M.idle(t, i), { t: t, hat: ['tophat', 'bonnet', 'beanie', 'flatcap'][i % 4], hatColour: ['#22222a', '#a82a3a', '#2f8a5a', '#6a5a4a'][i % 4], kit: [{ k: 'scarf', c: [RED, '#ffe04a', '#2f55c8', '#3aa858'][i % 4] }], sway: sw * 0.07, tilt: sw * 0.12, nod: -0.12 + Math.abs(Math.sin(t * 3.8 + i)) * 0.08, scale: i === 2 ? 0.74 : 1, aimL: [0.45, 1.6, 1.6], aimR: [-0.45, 1.6, 1.6] });
            if (i === 3) { o.aimR = [-1.2, 1.9, 1.3]; o.hold = 'lantern'; } else o.holdL = function (pn, h) { pn.part(h, 'box', [-0.45, 0.35, 0.1], [1.5, 0.05, 1.1], TILE, { rx: 0.7, dec: 'po_sheets' }); };
            person(pen, frame([W[0], W[3] || 0, W[1]], W[2], 1), o);
            for (var k = 0; k < 2; k++) { var u = (t * 0.3 + i * 0.27 + k * 0.5) % 1, f = frame([W[0] + Math.sin(t + i * 2 + k) * 0.5 + u, 5.2 + u * 3.4, W[1] + 0.8 + u], 0, 1 - u * 0.4); pen.part(f, 'sph', [0, 0, 0], [0.5, 0.36, 0.2], '#ffe04a', { m: 'neon', a: 1 - u }); pen.part(f, 'box', [0.2, 0.5, 0], [0.08, 1.0, 0.08], '#ffe04a', { m: 'neon', a: 1 - u }); pen.part(f, 'box', [0.38, 0.9, 0], [0.4, 0.16, 0.08], '#ffe04a', { m: 'neon', a: 1 - u }); }
          });
        }
      };
    });

    // ------------------------------------------------ the night mail
    /* Over the roofs, along the viaduct: every window lit, and it is late. */
    Rigs.register('postoffice_nightmail', function (spec, ctx) {
      var hooted = -1, span = spec.span || 230;
      return {
        radius: 420,
        draw: function (pen, t) {
          var cyc = 46, run = Math.floor(t / cyc), u = (t - run * cyc) * 24 - span - 20, dir = run % 2 ? -1 : 1, n = 7;
          if (u > span + n * 15 + 30) return;
          if (run !== hooted && u > -40) { hooted = run; if (ctx && ctx.sound2d) ctx.sound2d('pp_po_whistle', 0.35); }
          for (var c = 0; c < n; c++) {
            var x = u - c * 14.6; if (x < -span || x > span) continue;
            var f = frame([spec.p[0] + dir * x, spec.p[1], spec.p[2]], dir > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
            if (c === 0) {
              pen.part(f, 'box', [0, 1.3, 0], [4.4, 1.2, 13], '#20232c'); pen.part(f, 'cyl', [0, 4.0, 1.8], [4.4, 9.0, 4.4], '#1f5a48', { rx: Math.PI / 2 }); pen.part(f, 'box', [0, 4.6, -4.4], [4.8, 5.8, 4.2], '#1f5a48'); pen.part(f, 'box', [0, 7.7, -4.4], [5.4, 0.5, 5.0], '#20232c');
              pen.part(f, 'cyl', [0, 7.0, 4.6], [1.5, 2.4, 1.5], '#20232c'); pen.part(f, 'sph', [0, 6.5, 1.4], [1.7, 1.5, 1.7], GOLD); pen.part(f, 'cyl', [0, 4.0, 6.5], [3.6, 0.5, 3.6], '#20232c', { rx: Math.PI / 2 }); pen.part(f, 'sph', [0, 5.8, 6.9], [1.3, 1.3, 0.8], '#fff6d0', { m: 'neon' });
              pen.part(f, 'cone', [0, 4.4, 19], [9, 24, 9], '#fff2c0', { rx: -Math.PI / 2, m: 'neon', a: 0.09 }); pen.part(f, 'box', [0, 4.4, -6.4], [3.0, 2.4, 0.2], '#ff9a3a', { m: 'neon' });
              for (var w = 0; w < 6; w++) pen.part(child(f, [w & 1 ? 2.2 : -2.2, 1.1, -3.4 + (w >> 1) * 3.2], u * 0.9, 0, 0), 'cyl', [0, 0, 0], [2.2, 0.3, 2.2], RED, { rz: Math.PI / 2 });
              if (PP.puff) for (w = 0; w < 14; w++) { var k = ((t * 0.5 + w / 14) % 1); PP.puff(pen, [spec.p[0] + dir * (x + 4.6 - k * 46), spec.p[1] + 9 + k * 12 + Math.sin(w * 3) * 1.4, spec.p[2] + Math.sin(w * 7) * 2 * k], k, 5.5, '#e8eefc', 0.6); }
            } else {
              pen.part(f, 'box', [0, 1.2, 0], [4.2, 1.0, 13.6], '#20232c'); pen.part(f, 'box', [0, 4.2, 0], [4.8, 5.0, 13.4], RED_DK); pen.part(f, 'box', [0, 6.9, 0], [5.2, 0.7, 13.8], '#dfe8fa'); pen.part(f, 'box', [0, 2.6, 0], [4.9, 0.3, 13.44], GOLD);
              for (w = 0; w < 4; w++) for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 2.42, 4.9, -4.8 + w * 3.2], [0.1, 1.8, 2.0], '#ffe0a0', { m: 'neon' });
            }
          }
        }
      };
    });
  }

  // ================================================== the twist's client half
  if (global.PPTwists) {
    var R = global.Rigs, out = [], mark = {}, trail = [], stampedAt = -99, done = [], lost = -99;
    var upper = function (x) { return String(x || '').toUpperCase(); };
    var plain = function (x) { return String(x || '').replace(/^the /i, ''); };
    /* Which way to an address, in an arrow and a word. */
    var bearing = function (api, p) {
      var me = api.client.local; if (!p || !me || !me.pos) return '';
      var dx = p[0] - me.pos[0], dz = p[2] - me.pos[2], dy = p[1] - me.pos[1], a = Math.atan2(dx, dz) - (me.yaw || 0), far = Math.round(Math.hypot(dx, dz));
      var k = ((Math.round(-a / (Math.PI / 4)) % 8) + 8) % 8, floors = Math.round(dy / 12);
      return ['\u2191', '\u2197', '\u2192', '\u2198', '\u2193', '\u2199', '\u2190', '\u2196'][k] + ' ' + far + (Math.abs(dy) > 5 ? ', ' + (floors > 1 || floors < -1 ? Math.abs(floors) + ' floors ' : '') + (dy > 0 ? 'up' : 'down') : '');
    };
    global.PPTwists.register('deliver', {
      reset: function () { out = []; mark = {}; trail = []; stampedAt = -99; done = []; lost = -99; },
      warn: function () {
        this.sound2d('pp_po_wind', 0.7);
        this.banner('THE GREAT STAMP IS WINDING UP', this.amHider() ? 'One of you is about to be posted.' : 'One of them is about to be posted.', 'area', 2600);
      },
      on: function (msg) {
        out = msg.out || []; stampedAt = this.now();
        this.sound2d('pp_po_stamp', 0.75);
        var mine = this.me(), names = out.map(function (o) { return upper(o[0]); }).join(' AND ');
        if (!mine.to) this.banner('OUT FOR DELIVERY', 'TO: ' + names, this.amHider() ? 'area' : 'good', 3600);
      },
      off: function () { trail = []; },
      messages: {
        stamped: function (msg) {
          trail = msg.path || []; stampedAt = this.now();
          this.flash('#d8281f', 260);
          this.banner('DELIVER YOURSELF TO', upper(msg.to) + (msg.from ? ' (handed on by ' + msg.from + ')' : ''), 'bad', 4200);
          this.sound2d('pp_po_flap', 0.8);
        },
        delivered: function (msg) {
          done.push({ p: msg.p, at: this.now() });
          this.play('pp_po_horn', msg.p, 1); this.burst([msg.p[0], msg.p[1] + 2.5, msg.p[2]], '#f2c84a', 26); this.notes([msg.p[0], msg.p[1] + 4, msg.p[2]], '#f2c84a');
          if (this.isMe(msg.id)) { trail = []; this.banner('SIGNED FOR', 'Delivered to ' + msg.to + ': +' + msg.n + ', and a decoy for your trouble.', 'good', 3200); this.sound2d('pp_po_ding', 1); }
          else this.toast((this.amHider() ? '<b>Delivered!</b> ' : '<b>You missed it:</b> ') + 'the parcel for ' + this.esc(msg.to) + ' has been signed for.', this.amHider() ? 'good' : 'bad');
        },
        returned: function (msg) {
          lost = this.now(); this.play('pp_po_late', msg.p, 1); this.sound2d('pp_po_late', 0.35); this.burst([msg.p[0], msg.p[1] + 3, msg.p[2]], '#d8281f', 18);
          if (!this.isMe(msg.id)) this.banner('RETURNED TO SENDER', this.amHider() ? 'One of yours ran out of time.' : 'Late, and lit up: near ' + msg.at + '.', this.amHider() ? 'bad' : 'good', 2800); else trail = [];
        },
        handed: function (msg) { if (this.isMe(msg.id)) { trail = []; this.toast('You have handed the parcel on. Look innocent.', 'good'); } }
      },
      hud: function (st) {
        var mine = this.me(), left = Math.ceil(this.left()), esc = this.esc, self = this;
        if (this.phase() === 'warn') return '<b>The great stamp is winding up</b>' + (this.amHider() ? ' -- who is it going to be?' : ' -- watch for somebody moving');
        if (this.phase() === 'on') {
          if (mine.to) return '<b style="color:#ff6a5a">DELIVER YOURSELF TO ' + esc(upper(mine.to)) + '</b> in ' + left + 's &nbsp;' + bearing(this, mine.p);
          var list = (st.out || []).filter(function (o) { return !o[2]; });
          if (!list.length) return 'Everything has been delivered. For once.';
          return '<b>OUT FOR DELIVERY</b> (' + left + 's): ' + list.map(function (o) { return esc(upper(o[0])) + ' ' + bearing(self, o[1]); }).join(' and ');
        }
        return this.amHider() ? 'when the great stamp falls on you, reach the room on your label in time' : 'when the great stamp falls, be at the address before the parcel is';
      },
      reveal: '<b>RETURNED TO SENDER</b> -- too late, and everybody can see you!',
      // a rubber stamp as tall as a door, over whoever was late
      mark: function (renderer, pos, size, top, time, id) {
        var pen = this.pen(renderer); if (!pen || !R) return;
        var e = this.eye(), y = pos[1] + size.h + 3.4 + Math.sin(time * 4) * 0.25, f = R.child(R.frame([pos[0], y, pos[2]], Math.atan2(e[0] - pos[0], e[2] - pos[2]), 1), [0, 0, 0], 0, 0, 0.22 + Math.sin(time * 9) * 0.02);
        pen.part(f, 'torus', [0, 0, 0], [5.4, 1.2, 5.4], '#ff3a2a', { rx: Math.PI / 2, m: 'neon' }); pen.part(f, 'box', [0, 0, 0], [7.4, 1.5, 0.2], '#fff6e0', { m: 'neon' }); pen.part(f, 'box', [0, 0, -0.06], [7.8, 1.9, 0.2], '#ff3a2a', { m: 'neon' });
        var w = 'RETURNED'; for (var i = 0; i < w.length; i++) pen.part(f, 'box', [(i - 3.5) * 0.86, 0, 0.13], [0.8, 1.15, 0.06], '#fff6e0', { dec: 't~' + w[i] + '~rgba(0,0,0,0)~#18204a~0.72' });
        pen.part(f, 'cone', [0, -3.2, 0], [1.3, 1.6, 1.3], '#ff3a2a', { rx: Math.PI, m: 'neon' });
      },
      tag: function (player, tag) {
        var mine = this.me();
        return mine.mate && String(mine.mate) === String(player.id) ? { sub: 'out for delivery: ' + plain(mine.for_), colour: '#ff6a5a' } : tag;
      },
      prompt: function () { return ''; },
      use: function () { return {}; },
      // the label tied to you, and the airmail border of being post
      veil: function () {
        var mine = this.me(); if (this.phase() !== 'on' || !mine.to) return null;
        var left = Math.ceil(this.left()), k = Math.min(1, (this.now() - stampedAt) / 0.35), hot = left <= 6;
        return { bg: 'none', a: 1, html: '<div style="position:absolute;left:0;top:0;right:0;bottom:0;border:12px solid;border-image:repeating-linear-gradient(135deg,#d8281f 0 22px,#fffaf0 22px 44px,#2f55c8 44px 66px,#fffaf0 66px 88px) 12;opacity:.85"></div>' +
          '<div style="position:absolute;right:34px;top:36%;width:236px;padding:14px 16px 12px 34px;background:#e8cf9a;color:#20232c;text-shadow:none;text-align:left;border-radius:22px 6px 6px 22px;box-shadow:0 6px 18px rgba(0,0,0,.45);transform:rotate(' + (-4 + (1 - k) * 30) + 'deg) scale(' + (1 + (1 - k) * 0.8) + ')">' +
          '<div style="position:absolute;left:11px;top:50%;width:13px;height:13px;margin-top:-7px;border-radius:50%;background:#7a5a34"></div><div style="font:bold 11px monospace;letter-spacing:3px;color:#a02018">DELIVER TO</div>' +
          '<div style="font:bold 21px Georgia,serif;line-height:1.1;margin:4px 0 6px">' + this.esc(upper(mine.to)) + '</div><div style="font:bold 30px monospace;color:' + (hot ? '#d8281f' : '#20232c') + '">' + left + 's <span style="font-size:15px">' + bearing(this, mine.p) + '</span></div></div>' };
      },
      draw: function (renderer, dt, time) {
        var pen = this.pen(renderer), self = this, on = this.phase() === 'on', mine = this.me(), i, f, u; if (!pen || !R) return;
        var put = function (p, k, c, y) {                     // an address: a ring on the floor, light, a great envelope turning over it
          if (!self.near(p, 190)) return;
          f = R.frame([p[0], p[1] + 0.3, p[2]], 0, 1);
          pen.part(f, 'torus', [0, 0, 0], [7 + Math.sin(time * 4) * 0.5, 0.5, 7 + Math.sin(time * 4) * 0.5], c, { m: 'neon' }); u = (time * 0.8) % 1; pen.part(f, 'torus', [0, 0.05, 0], [7 + u * 7, 0.3, 7 + u * 7], c, { m: 'neon', a: 1 - u }); pen.part(f, 'cyl', [0, 3.6, 0], [6.4, 7.2, 6.4], c, { m: 'neon', a: 0.10 });
          var g = R.child(f, [0, 5.0 + Math.sin(time * 2) * 0.3, 0], 0, time * 1.4, 0, k); pen.part(g, 'box', [0, 0, 0], [3.4, 2.2, 0.3], '#fffaf0', { dec: 'po_env1' }); pen.part(g, 'box', [0, 0, -0.02], [3.6, 2.4, 0.24], c); pen.part(g, 'cyl', [0, 0, -0.2], [0.8, 0.2, 0.8], '#d8281f', { rx: Math.PI / 2 });
        };
        if (on) (this.state().out || out).forEach(function (o) { if (!o[2]) put(o[1], 1, mine.to && mine.to === o[0] ? '#ff5a3a' : '#ffb03a'); });
        for (i = done.length - 1; i >= 0; i--) { u = (this.now() - done[i].at) / 1.6; if (u > 1) { done.splice(i, 1); continue; } f = R.frame([done[i].p[0], done[i].p[1] + 0.4 + u * 9, done[i].p[2]], time * 9, 1); pen.part(f, 'box', [0, 0, 0], [3.0 * (1 - u), 2.0 * (1 - u), 0.3], '#fffaf0', { dec: 'po_env1' }); pen.part(f, 'torus', [0, -u * 8, 0], [5 + u * 16, 0.4, 5 + u * 16], '#f2c84a', { m: 'neon', a: 1 - u }); }
        if (on && mine.to && trail.length > 1) {               // the paper trail: letters that know the way
          var me = this.posOf(this.myId()), best = 0, bd = 1e9; if (!me) return;
          for (i = 0; i < trail.length; i++) { var d = Math.hypot(trail[i][0] - me[0], (trail[i][1] - me[1]) * 2, trail[i][2] - me[2]); if (d < bd) { bd = d; best = i; } }
          for (i = best + 1; i < trail.length; i++) {
            var a = trail[i], b = trail[Math.min(trail.length - 1, i + 1)], prev = trail[i - 1], from = i === trail.length - 1 ? prev : a, to = i === trail.length - 1 ? a : b, w = Math.max(0, Math.sin(time * 7 - i * 0.9)); if (!this.near(a, 75)) continue;
            f = R.child(R.frame([a[0], a[1] + 1.1 + w * 0.7, a[2]], Math.atan2(to[0] - from[0], to[2] - from[2]), 1), [0, 0, 0], -0.25, 0, 0);
            pen.part(f, 'box', [0, 0, 0], [1.3, 0.08, 0.9], '#fffaf0', { dec: 'po_env1', dw: 1 }); pen.part(f, 'box', [0.32, 0.04, 0.62], [0.24, 0.1, 1.0], w > 0.5 ? '#ff5a3a' : '#d8281f', { ry: -0.7, m: 'neon' }); pen.part(f, 'box', [-0.32, 0.04, 0.62], [0.24, 0.1, 1.0], w > 0.5 ? '#ff5a3a' : '#d8281f', { ry: 0.7, m: 'neon' });
          }
        }
        // a tag on a string over the one who has been posted (its own side sees it)
        var who = mine.to ? null : mine.mate, at = who ? this.posOf(who) : null;
        if (on && at && this.near(at, 160)) { var s = this.sizeOf(who); f = R.child(R.frame([at[0], at[1] + s.h + 2.2, at[2]], time * 0.9, 1), [0, 0, 0], 0, 0, Math.sin(time * 3) * 0.2); pen.part(f, 'box', [0, -0.4, 0], [1.8, 1.1, 0.16], '#e8cf9a'); pen.part(f, 'box', [0, -0.4, 0.05], [1.2, 0.5, 0.16], '#d8281f'); pen.part(f, 'box', [0, 0.5, 0], [0.08, 0.9, 0.08], '#c8281e'); }
      }
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var IK = Intro.kit, VW = IK.VW, VH = IK.VH;
    Intro.register('pp_postoffice', {
      name: NAME, tagline: 'Return to sender. Or try to.', accent: ACCENT, cues: [[2.6, 'pp_po_stamp', 0.8]], shakes: [[2.6, 8, 0.35]], tagY: 690, tagAt: 3.4,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        ctx.fillStyle = '#18204a'; ctx.fillRect(0, 0, VW, VH); ctx.fillStyle = '#fffaf0'; ctx.fillRect(250, 170, 1100, 560);
        for (var i = 0; i < 44; i++) { ctx.fillStyle = ['#d8281f', '#fffaf0', '#2f55c8', '#fffaf0'][i % 4]; ctx.fillRect(250 + i * 25, 170, 25, 26); ctx.fillRect(250 + i * 25, 704, 25, 26); }
      },
      title: function (ctx, t, d, run) {
        var name = ((run.info && run.info.name) || NAME).toUpperCase(), k = IK.seg(t, 2.4, 2.6); if (k <= 0) return;
        ctx.save(); ctx.translate(800, 450); ctx.rotate(-0.08); ctx.scale(2.2 - 1.2 * k, 2.2 - 1.2 * k); ctx.globalAlpha = k;
        var size = IK.fitSize(ctx, name, 'bold #px ' + IK.HEAVY, 88, 900, 0.05); ctx.font = 'bold ' + size + 'px ' + IK.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.strokeStyle = ctx.fillStyle = '#d8281f'; ctx.lineWidth = 10; ctx.strokeRect(-500, -90, 1000, 180); ctx.fillText(name, 0, 4); ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pp_postoffice', {
      sky: { top: '#141f58', horizon: '#6d82cc', sun: [0.36, 0.78, 0.52], clouds: 0.3, tint: '#aebcf0' }, camera: [[10, 6, 17], [0, 4.4, 0], 46],
      build: function (parts, k) {
        k.box([0, -0.25, 0], [90, 0.5, 70], '#e6eefb'); k.box([0, 4.5, -3], [15, 9, 1.2], '#fffaf0');
        for (var i = 0; i < 20; i++) { k.box([-7.1 + i * 0.75, 8.8, -2.3], [0.75, 0.5, 0.2], ['#d8281f', '#fffaf0', '#2f55c8', '#fffaf0'][i % 4]); k.box([-7.1 + i * 0.75, 0.3, -2.3], [0.75, 0.5, 0.2], ['#d8281f', '#fffaf0', '#2f55c8', '#fffaf0'][i % 4]); }
        k.box([5, 6.4, -2.3], [2.6, 3.2, 0.2], '#d8281f'); k.box([-1, 2.6, -2.3], [6, 2.2, 0.2], '#ffd27a', { m: 'neon' });
        k.attach(4.6, 0, 3, 0, [{ t: 'cyl', p: [0, 1.9, 0], s: [2, 3.8, 2], c: '#d8281f', m: 'metal' }, { t: 'cyl', p: [0, 4, 0], s: [2.3, 0.5, 2.3], c: '#9c1a18', m: 'metal' }, { t: 'box', p: [0, 3.1, 1], s: [1.2, 0.2, 0.3], c: '#20232c' }]);
        k.attach(-3.4, 0, 3, 0.3, [{ t: 'box', p: [0, 1, 0], s: [2.6, 2, 2], c: '#c9985c' }, { t: 'box', p: [0, 1, 0], s: [0.24, 2.06, 2.06], c: '#f6ead0' }, { t: 'box', p: [0, 1, 0], s: [2.66, 2.03, 0.24], c: '#f6ead0' }]);
      }
    });
  }
})(window);
