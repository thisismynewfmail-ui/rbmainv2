/* Prize Studio 5 (Prop Panic): everything about the place that is drawn, moves
   or makes a noise (app/game/maps/events/prop_panic/gameshow.py builds it,
   app/game/worlds/area_rules/prop_panic/gameshow.py spins the Wheel).

     1. the Wheel's slices: what each is called, its colour and its picture --
        one list for the wheel, the screens and the panel in the corner
     2. the painters: wallpaper, carpets, posters, the programmes on the
        monitors
     3. the sounds
     4. the moving scenery (gs_...)
     5. the twist's client half (the Wheel)
     6. the arrival and the picture */
(function (global) {
  'use strict';
  var NAME = 'Prize Studio 5', ACCENT = '#f27a1a', TAU = Math.PI * 2;
  var ORANGE = '#f27a1a', TANGERINE = '#ff9c30', GOLD = '#f4bc30', YELLOW = '#ffd84a', BROWN = '#6c3a1c', CREAM = '#fbeccc',
      TEAL = '#14a498', AQUA = '#46d4ca', PURPLE = '#7a3ac4', PLUM = '#4a2078', MAGENTA = '#de3a94', PINK = '#f88cbc',
      LIME = '#a8cc30', RED = '#e2362a', WHITE = '#fdfaf2', BLACK = '#1c1a20', CHROME = '#dfe4ea', SKYBLUE = '#5ac0f0';

  // ============================================================ the slices
  function disc(c, x, y, r) { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); }
  function arrow(c, x0, y0, x1, y1, w) {
    var a = Math.atan2(y1 - y0, x1 - x0), L = Math.hypot(x1 - x0, y1 - y0), h = w * 1.7;
    c.save(); c.translate(x0, y0); c.rotate(a);
    c.beginPath(); c.moveTo(0, -w / 2); c.lineTo(L - h, -w / 2); c.lineTo(L - h, -w * 1.15); c.lineTo(L, 0);
    c.lineTo(L - h, w * 1.15); c.lineTo(L - h, w / 2); c.lineTo(0, w / 2); c.closePath(); c.fill();
    c.restore();
  }
  function word(c, text, x, y, size, max) {
    var s = size;
    do { c.font = '900 ' + s + 'px Verdana, sans-serif'; s -= 1; } while (max && s > 6 && c.measureText(text).width > max);
    c.fillText(text, x, y);
  }
  /* Each slice of the Wheel: its picture is drawn in a 128-pixel square. */
  var SLICES = {
    grow: { name: 'GROW', colour: LIME, line: 'Every hider is half as big again!', seek: 'Every hider is far too big for its spot!',
      icon: function (c) { c.fillStyle = WHITE; arrow(c, 64, 92, 64, 14, 24); c.fillStyle = '#2a5a10'; c.fillRect(26, 98, 76, 14); } },
    shrink: { name: 'SHRINK', colour: AQUA, line: 'You are tiny: slip away!', seek: 'The hiders are tiny. Look low.',
      icon: function (c) { c.fillStyle = WHITE; arrow(c, 64, 18, 64, 82, 24); c.fillStyle = '#0a5a58'; c.fillRect(50, 90, 28, 20); } },
    swap: { name: 'SWAP', colour: MAGENTA, line: 'Hiders trade places, two by two!', seek: 'The hiders are trading places: listen for the pops!',
      icon: function (c) { c.fillStyle = WHITE; arrow(c, 18, 44, 110, 44, 18); arrow(c, 110, 84, 18, 84, 18); } },
    double: { name: 'DOUBLE OR NOTHING', short: 'DOUBLE', colour: GOLD, line: 'Taunts pay double -- and squeak twice as loud.', seek: 'Taunts are twice as loud: follow the squeaks!',
      icon: function (c) { c.fillStyle = '#5a2a08'; c.textAlign = 'center'; c.textBaseline = 'middle'; word(c, 'x2', 64, 66, 74, 116); } },
    freeze: { name: 'FREEZE FRAME', short: 'FREEZE', colour: '#8fd8ff', line: 'When the camera clicks, do not move!', seek: 'When the camera clicks: freeze, and watch what moves!',
      icon: function (c) {
        c.fillStyle = '#1a3a5a'; c.fillRect(16, 38, 96, 62); c.fillRect(42, 26, 34, 16); c.fillStyle = WHITE; disc(c, 64, 69, 25);
        c.fillStyle = '#1a3a5a'; disc(c, 64, 69, 16); c.fillStyle = YELLOW; c.fillRect(88, 44, 14, 10); } },
    chairs: { name: 'MUSICAL CHAIRS', short: 'CHAIRS', colour: ORANGE, line: 'Be in a lit room when the music stops!', seek: 'Every hider is running for a lit room!',
      icon: function (c) {
        c.fillStyle = WHITE; c.fillRect(38, 14, 12, 98); c.fillRect(38, 62, 56, 13); c.fillRect(82, 62, 12, 50); c.fillRect(38, 14, 34, 34);
        c.fillStyle = '#6a2a04'; c.font = '900 40px Verdana'; c.textAlign = 'center'; c.fillText('\u266B', 98, 46); } },
    dip: { name: 'LUCKY DIP', short: 'LUCKY DIP', colour: PURPLE, line: 'You are a random prize now. Make it look right!', seek: 'Every hider is something else now, and in the wrong place!',
      icon: function (c) { c.fillStyle = YELLOW; c.textAlign = 'center'; c.textBaseline = 'middle'; word(c, '?', 64, 68, 104, 120); } },
    lights: { name: 'LIGHTS!', short: 'LIGHTS', colour: YELLOW, line: 'Do not move while a spotlight is on you!', seek: 'Watch what moves in the spotlights!',
      icon: function (c) {
        c.fillStyle = 'rgba(255,255,255,0.85)'; c.beginPath(); c.moveTo(56, 36); c.lineTo(112, 116); c.lineTo(20, 116); c.closePath(); c.fill();
        c.fillStyle = '#4a2612'; c.save(); c.translate(52, 28); c.rotate(-0.35); c.fillRect(-20, -14, 42, 30); c.restore(); } },
    car: { name: 'A NEW CAR!', short: 'NEW CAR', colour: RED, line: '(toy)', seek: '(toy)',
      icon: function (c) {
        c.fillStyle = WHITE; c.fillRect(14, 58, 100, 26); c.fillRect(38, 36, 50, 26); c.fillStyle = BLACK; disc(c, 38, 88, 14); disc(c, 92, 88, 14);
        c.fillStyle = SKYBLUE; c.fillRect(46, 42, 34, 16); } }
  };
  // round the wheel, twice over; the ninth is a sliver between two of them
  var ROUND = ['grow', 'freeze', 'swap', 'dip', 'shrink', 'lights', 'chairs', 'double'];

  // ============================================================== painters
  var T = global.Textures;
  function painter(name, fn) { if (T && T.registerPainter) T.registerPainter('gs_' + name, fn); }
  function fill(c, colour) { c.fillStyle = colour; c.fillRect(0, 0, 128, 128); }
  function star(c, x, y, r, n, inner, rot) {
    c.beginPath();
    for (var i = 0; i < n * 2; i++) {
      var a = (rot || 0) - Math.PI / 2 + i * Math.PI / n, k = i % 2 ? r * inner : r;
      c.lineTo(x + Math.cos(a) * k, y + Math.sin(a) * k);
    }
    c.closePath(); c.fill();
  }
  function rays(c, x, y, n, colour, rot, r) {
    c.fillStyle = colour;
    for (var i = 0; i < n; i++) {
      var a = (rot || 0) + i * TAU / n;
      c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * (r || 190), y + Math.sin(a) * (r || 190));
      c.lineTo(x + Math.cos(a + Math.PI / n) * (r || 190), y + Math.sin(a + Math.PI / n) * (r || 190)); c.closePath(); c.fill();
    }
  }
  function seeded(n) { var x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); }
  /* A person as the painters draw them: a head and shoulders, no face. */
  function bust(c, x, y, s, top) {
    c.fillStyle = top || '#6a5a48'; c.beginPath(); c.moveTo(x - 24 * s, y + 46 * s); c.quadraticCurveTo(x - 24 * s, y + 18 * s, x, y + 17 * s);
    c.quadraticCurveTo(x + 24 * s, y + 18 * s, x + 24 * s, y + 46 * s); c.closePath(); c.fill();
    c.fillStyle = '#e8d9b8'; c.fillRect(x - 13 * s, y - 14 * s, 26 * s, 28 * s); c.fillRect(x - 6 * s, y + 12 * s, 12 * s, 8 * s);
  }
  function grin(c, x, y, w, h) {
    c.fillStyle = '#7a1020'; c.beginPath(); c.moveTo(x - w / 2, y - h * 0.3); c.quadraticCurveTo(x, y + h * 1.3, x + w / 2, y - h * 0.3);
    c.quadraticCurveTo(x, y + h * 0.2, x - w / 2, y - h * 0.3); c.closePath(); c.fill();
    c.fillStyle = '#ffffff'; c.beginPath(); c.moveTo(x - w * 0.44, y - h * 0.2); c.quadraticCurveTo(x, y + h * 0.95, x + w * 0.44, y - h * 0.2);
    c.quadraticCurveTo(x, y + h * 0.3, x - w * 0.44, y - h * 0.2); c.closePath(); c.fill();
  }

  Object.keys(SLICES).forEach(function (id) {
    painter('sl_' + id, function (c) { fill(c, SLICES[id].colour); SLICES[id].icon(c); });
  });

  // ---- wallpaper, carpet, cloth: most of them see-through, so one pattern
  // dresses a wall of any colour
  painter('shag', function (c) {
    for (var i = 0; i < 620; i++) {
      var x = seeded(i) * 128, y = seeded(i + 900) * 128, a = seeded(i + 40) * TAU, l = 3 + seeded(i + 7) * 5;
      c.strokeStyle = i % 2 ? 'rgba(255,255,255,0.20)' : 'rgba(0,0,0,0.20)'; c.lineWidth = 1.6;
      c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke();
    }
  });
  painter('circles', function (c) {
    var cols = ['#f27a1a', '#fbeccc', '#8a4a20', '#ffc23a'];
    fill(c, '#a85a22');
    [[32, 32, 0], [96, 32, 1], [32, 96, 1], [96, 96, 0]].forEach(function (p) {
      for (var k = 0; k < 4; k++) { c.fillStyle = cols[(k + p[2] * 2) % 4]; disc(c, p[0], p[1], 30 - k * 7.4); }
    });
  });
  painter('waves', function (c) {
    var cols = ['#5a2a10', '#c8541a', '#f27a1a', '#ffb43a', '#fbeccc', '#ffb43a', '#f27a1a', '#c8541a'];
    for (var k = 0; k < 8; k++) {
      c.fillStyle = cols[k]; c.beginPath(); c.moveTo(0, k * 16);
      for (var x = 0; x <= 128; x += 4) c.lineTo(x, k * 16 + Math.sin(x / 128 * TAU) * 14);
      c.lineTo(128, 150); c.lineTo(0, 150); c.closePath(); c.fill();
    }
    c.fillStyle = cols[7]; c.beginPath(); c.moveTo(0, 0); for (var q = 0; q <= 128; q += 4) c.lineTo(q, Math.sin(q / 128 * TAU) * 14); c.lineTo(128, 0); c.closePath(); c.fill();
  });
  painter('hex', function (c) {                       // the corridors' carpet: rounded squares in rounded squares
    fill(c, '#7a1e4e');
    [[0, 0], [64, 64], [128, 0], [0, 128], [128, 128]].forEach(function (p) {
      [['#f27a1a', 58], ['#7a1e4e', 44], ['#ffc23a', 32], ['#4a2078', 20], ['#f88cbc', 8]].forEach(function (q) {
        c.fillStyle = q[0]; c.save(); c.translate(p[0], p[1]); c.rotate(Math.PI / 4); c.fillRect(-q[1] / 1.42, -q[1] / 1.42, q[1] * 1.41, q[1] * 1.41); c.restore();
      });
    });
  });
  painter('daisies', function (c) {
    fill(c, CREAM);
    [[34, 40, 24, ORANGE], [94, 88, 26, '#c84a1a'], [98, 26, 15, GOLD], [30, 102, 16, GOLD]].forEach(function (d) {
      c.fillStyle = d[3];
      for (var k = 0; k < 7; k++) disc(c, d[0] + Math.cos(k * TAU / 7) * d[2] * 0.6, d[1] + Math.sin(k * TAU / 7) * d[2] * 0.6, d[2] * 0.42);
      c.fillStyle = '#6a2a10'; disc(c, d[0], d[1], d[2] * 0.36);
    });
  });
  painter('burst', function (c) { fill(c, GOLD); rays(c, 64, 64, 12, ORANGE, 0.13); c.fillStyle = CREAM; disc(c, 64, 64, 18); });
  painter('foam', function (c) {                      // the sound-proofing: rows of soft pyramids
    for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
      var x = i * 32, y = j * 32;
      [['rgba(255,255,255,0.22)', [0, 0, 32, 0, 16, 16]], ['rgba(0,0,0,0.12)', [32, 0, 32, 32, 16, 16]],
       ['rgba(0,0,0,0.34)', [0, 32, 32, 32, 16, 16]], ['rgba(255,255,255,0.08)', [0, 0, 0, 32, 16, 16]]].forEach(function (t) {
        c.fillStyle = t[0]; c.beginPath(); c.moveTo(x + t[1][0], y + t[1][1]); c.lineTo(x + t[1][2], y + t[1][3]); c.lineTo(x + t[1][4], y + t[1][5]); c.closePath(); c.fill();
      });
    }
  });
  painter('ply', function (c) {
    c.strokeStyle = 'rgba(120,70,20,0.28)'; c.lineWidth = 2;
    for (var k = 0; k < 9; k++) { c.beginPath(); for (var x = 0; x <= 128; x += 8) c.lineTo(x, 8 + k * 14 + Math.sin(x / 26 + k * 1.9) * 5); c.stroke(); }
    c.fillStyle = 'rgba(90,50,20,0.55)'; c.textAlign = 'center'; c.save(); c.translate(64, 66); c.rotate(-0.12); c.font = '900 17px Verdana';
    c.fillText('THIS SIDE', 0, -6); c.fillText('NOT ON TV', 0, 14); c.restore();
  });
  painter('card', function (c) {                      // corrugated cardboard, taped
    for (var x = 0; x < 128; x += 8) { c.fillStyle = 'rgba(90,50,10,0.16)'; c.fillRect(x, 0, 3, 128); }
    c.fillStyle = 'rgba(255,240,200,0.5)'; c.fillRect(0, 54, 128, 18); c.fillStyle = 'rgba(90,50,10,0.55)'; c.textAlign = 'center';
    c.font = '900 15px Verdana'; c.fillText('\u2191 BUDGET \u2191', 64, 104);
  });
  painter('stone', function (c) {                     // stone, painted on canvas, with a crease in it
    for (var j = 0; j < 4; j++) for (var i = -1; i < 3; i++) {
      var x = i * 48 + (j % 2) * 24;
      c.fillStyle = ['rgba(255,255,255,0.18)', 'rgba(0,0,0,0.10)', 'rgba(255,255,255,0.05)', 'rgba(0,0,0,0.18)'][(i + j * 3 + 4) % 4]; c.fillRect(x + 2, j * 32 + 2, 44, 28);
      c.strokeStyle = 'rgba(40,30,50,0.5)'; c.lineWidth = 3; c.strokeRect(x + 1, j * 32 + 1, 46, 30);
    }
  });
  painter('leaves', function (c) {
    for (var i = 0; i < 34; i++) {
      var x = seeded(i) * 128, y = seeded(i + 60) * 128, a = seeded(i + 20) * TAU;
      c.fillStyle = ['#1f7a34', '#3fae44', '#86cc3a', '#14603a'][i % 4]; c.save(); c.translate(x, y); c.rotate(a);
      c.beginPath(); c.ellipse(0, 0, 22, 8, 0, 0, TAU); c.fill(); c.strokeStyle = 'rgba(255,255,255,0.3)'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(-20, 0); c.lineTo(20, 0); c.stroke(); c.restore();
    }
  });
  painter('drape', function (c) {                     // a curtain's folds
    for (var x = 0; x < 128; x++) { var k = Math.sin(x / 128 * TAU * 5); c.fillStyle = k > 0 ? 'rgba(255,255,255,' + (k * 0.24) + ')' : 'rgba(0,0,0,' + (-k * 0.34) + ')'; c.fillRect(x, 0, 1, 128); }
  });
  painter('glitter', function (c) {
    for (var i = 0; i < 420; i++) { c.fillStyle = ['rgba(255,255,255,0.75)', 'rgba(255,255,255,0.3)', 'rgba(0,0,0,0.25)'][i % 3]; var s = 2 + seeded(i + 5) * 3; c.fillRect(seeded(i) * 128, seeded(i + 777) * 128, s, s); }
  });
  painter('windows', function (c) {                   // a tower block by night, very small
    fill(c, '#3a4668');
    for (var j = 0; j < 8; j++) for (var i = 0; i < 6; i++) { c.fillStyle = seeded(i * 7 + j * 13) > 0.42 ? ['#ffe08a', '#ffc24a', '#cfe8ff'][(i + j) % 3] : '#222a44'; c.fillRect(6 + i * 20, 6 + j * 15, 13, 9); }
  });
  painter('brickets', function (c) {
    fill(c, '#c85a3a'); c.fillStyle = '#e8a080';
    for (var j = 0; j < 8; j++) { c.fillRect(0, j * 16, 128, 2); for (var i = 0; i < 5; i++) c.fillRect(i * 32 + (j % 2) * 16, j * 16, 2, 16); }
    c.fillStyle = '#ffe08a'; c.fillRect(20, 36, 22, 24); c.fillRect(84, 36, 22, 24); c.fillStyle = '#4a2a1a'; c.fillRect(50, 80, 26, 48);
  });
  painter('dials', function (c) {
    fill(c, '#c8d0d8');
    for (var j = 0; j < 4; j++) for (var i = 0; i < 6; i++) { c.fillStyle = ['#ff4a3a', '#ffd23a', '#3ad06a', '#2a3a4a', '#3a9aff'][(i * 3 + j * 5) % 5]; if (j % 2) c.fillRect(8 + i * 20, 10 + j * 30, 12, 16); else disc(c, 14 + i * 20, 18 + j * 30, 7); }
    c.fillStyle = '#2a3a4a'; for (var k = 0; k < 16; k++) c.fillRect(6 + k * 7.4, 122, 4, 4);
  });
  painter('tape', function (c) {                      // a tape unit's front, between its reels
    fill(c, '#e8ecf0'); c.fillStyle = '#20303e'; c.fillRect(8, 8, 112, 74); c.fillStyle = '#14a498'; c.fillRect(8, 90, 112, 10);
    for (var i = 0; i < 10; i++) { c.fillStyle = i % 3 ? '#3a4a5a' : '#ff9c30'; c.fillRect(12 + i * 11, 108, 7, 10); }
  });
  painter('map', function (c) {                       // the weather map of Blockshire, all square corners
    fill(c, '#3a9ad8'); c.fillStyle = '#58b845';
    [[34, 8, 34, 26], [26, 30, 54, 24], [40, 50, 48, 22], [30, 68, 62, 26], [48, 90, 34, 24], [96, 40, 18, 30]].forEach(function (r) { c.fillRect(r[0], r[1], r[2], r[3]); });
    c.fillStyle = '#2e8a34'; [[44, 16, 12, 10], [56, 58, 16, 8], [40, 76, 14, 10]].forEach(function (r) { c.fillRect(r[0], r[1], r[2], r[3]); });
    c.fillStyle = WHITE; c.font = '900 9px Verdana'; c.textAlign = 'left'; c.fillText('BLOCKSHIRE', 6, 122); disc(c, 60, 42, 2.5); disc(c, 72, 80, 2.5);
  });
  painter('five', function (c) { fill(c, CREAM); c.fillStyle = ORANGE; disc(c, 64, 64, 58); c.fillStyle = GOLD; disc(c, 64, 64, 48); c.fillStyle = BROWN; c.textAlign = 'center'; c.textBaseline = 'middle'; word(c, '5', 64, 68, 84); });
  painter('spots', function (c) { c.fillStyle = 'rgba(255,255,255,0.85)'; for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) disc(c, 16 + i * 32 + (j % 2) * 16, 16 + j * 32, 8); });
  painter('diamonds', function (c) { c.strokeStyle = 'rgba(110,60,0,0.6)'; c.lineWidth = 4; for (var i = -128; i < 256; i += 26) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i + 64, 128); c.moveTo(i + 64, 0); c.lineTo(i, 128); c.stroke(); } });
  painter('mirrors', function (c) { for (var i = 0; i < 16; i++) for (var j = 0; j < 12; j++) { var k = seeded(i * 31 + j * 17); c.fillStyle = k > 0.84 ? '#ffffff' : 'rgb(' + [120 + k * 110, 140 + k * 100, 170 + k * 85].map(Math.round).join(',') + ')'; c.fillRect(i * 8 + 0.5, j * 10.7 + 0.5, 7, 9.6); } });

  // ---- boards, cards, things written on
  painter('question', function (c) { fill(c, YELLOW); rays(c, 64, 64, 10, TANGERINE, 0.2); c.fillStyle = PURPLE; c.textAlign = 'center'; c.textBaseline = 'middle'; word(c, '?', 64, 68, 104); });
  painter('applause', function (c) { fill(c, '#ffdc6a'); c.strokeStyle = '#c8281e'; c.lineWidth = 6; c.strokeRect(5, 5, 118, 118); c.fillStyle = '#c8281e'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.save(); c.translate(64, 66); c.scale(1, 2.1); word(c, 'APPLAUSE', 0, 0, 24, 108); c.restore(); });
  painter('score', function (c) { fill(c, '#2a1408'); c.fillStyle = '#ffb43a'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.save(); c.translate(64, 68); c.scale(1, 1.5); c.font = '900 50px Courier New'; c.fillText('005', 0, 0); c.restore(); });
  painter('slate', function (c) { fill(c, '#2a2a30'); c.strokeStyle = WHITE; c.lineWidth = 3; c.strokeRect(5, 5, 118, 118); c.beginPath(); c.moveTo(5, 66); c.lineTo(123, 66); c.moveTo(64, 66); c.lineTo(64, 123); c.stroke(); c.fillStyle = WHITE; c.textAlign = 'center'; word(c, 'HIDE OR SEEK', 64, 32, 15, 108); word(c, 'EPISODE 1974', 64, 54, 13, 108); word(c, 'TAKE', 34, 86, 14); word(c, '99', 34, 112, 24); word(c, 'SET', 94, 86, 14); word(c, '5', 94, 112, 24); });
  painter('clapper', function (c) { fill(c, WHITE); c.fillStyle = BLACK; for (var i = -1; i < 5; i++) { c.beginPath(); c.moveTo(i * 36, 0); c.lineTo(i * 36 + 18, 0); c.lineTo(i * 36 + 38, 128); c.lineTo(i * 36 + 20, 128); c.closePath(); c.fill(); } });
  painter('cue', function (c) { fill(c, WHITE); c.fillStyle = '#c8281e'; c.textAlign = 'center'; word(c, 'SMILE!', 64, 46, 34, 112); c.fillStyle = BLACK; word(c, '(more)', 64, 78, 24, 112); word(c, 'NO, LESS', 64, 110, 20, 112); });
  painter('director', function (c) { c.fillStyle = WHITE; c.textAlign = 'center'; c.textBaseline = 'middle'; c.save(); c.translate(64, 66); c.scale(1, 1.6); word(c, 'DIRECTOR', 0, 0, 24, 112); c.restore(); });
  painter('cutout', function (c) {
    fill(c, '#ffb43a'); rays(c, 64, 50, 9, '#ffc86a', 0.1); c.fillStyle = '#3a3d42'; c.fillRect(40, 92, 20, 36); c.fillRect(68, 92, 20, 36);
    c.fillStyle = MAGENTA; c.fillRect(36, 52, 56, 44); c.fillStyle = '#e8d9b8'; c.fillRect(18, 28, 16, 34); c.fillRect(94, 28, 16, 34); c.fillRect(46, 16, 36, 34);
    c.fillStyle = WHITE; c.fillRect(46, 62, 36, 18); c.fillStyle = BLACK; c.textAlign = 'center'; word(c, 'BOB', 64, 76, 14); grin(c, 64, 38, 24, 9);
  });
  painter('cheque', function (c) {
    fill(c, '#e4f4e0'); c.strokeStyle = '#5a9a7a'; c.lineWidth = 4; c.strokeRect(4, 4, 120, 120); c.fillStyle = '#1a4a3a'; c.textAlign = 'left';
    c.save(); c.scale(1, 1.5); word(c, 'BANK OF STUDIO 5', 10, 16, 10, 108); c.font = 'italic 700 13px Georgia'; c.fillText('Pay  the bearer', 10, 36); c.fillText('One toaster only', 10, 52); c.fillStyle = '#c8281e'; c.textAlign = 'right'; word(c, '1,000,000*', 120, 70, 12); c.fillStyle = '#5a7a6a'; c.font = '700 6px Verdana'; c.fillText('*not really', 120, 79); c.restore();
  });
  painter('hopper', function (c) { c.fillStyle = BLACK; disc(c, 40, 42, 9); disc(c, 88, 42, 9); c.strokeStyle = BLACK; c.lineWidth = 6; c.beginPath(); c.arc(64, 58, 34, 0.25, Math.PI - 0.25); c.stroke(); });
  painter('smile', function (c) { fill(c, '#ffd23a'); c.fillStyle = '#8a4a00'; disc(c, 44, 50, 8); disc(c, 84, 50, 8); c.strokeStyle = '#8a4a00'; c.lineWidth = 7; c.beginPath(); c.arc(64, 60, 32, 0.3, Math.PI - 0.3); c.stroke(); });

  painter('oldwheel', function (c) {
    fill(c, '#8a7a6a');
    ROUND.forEach(function (id, i) { c.fillStyle = SLICES[id].colour; c.beginPath(); c.moveTo(64, 64); c.arc(64, 64, 60, i * TAU / 8, (i + 1) * TAU / 8); c.closePath(); c.fill(); });
    c.fillStyle = 'rgba(70,50,40,0.42)'; disc(c, 64, 64, 62); c.strokeStyle = '#4a3a2a'; c.lineWidth = 4; c.beginPath(); c.arc(64, 64, 60, 0, TAU); c.stroke();
    c.strokeStyle = 'rgba(30,20,20,0.7)'; c.lineWidth = 2; c.beginPath(); c.moveTo(70, 8); c.lineTo(62, 34); c.lineTo(74, 50); c.lineTo(66, 64); c.stroke();
    c.fillStyle = CREAM; c.textAlign = 'center'; c.textBaseline = 'middle'; word(c, '1969', 64, 98, 20);
  });

  // ---- what is on: a frame of every programme the monitors show
  painter('show_card', function (c) {
    fill(c, '#8a92a0'); c.strokeStyle = '#ffffff'; c.lineWidth = 1.5; for (var g = 0; g <= 128; g += 16) { c.beginPath(); c.moveTo(g, 0); c.lineTo(g, 128); c.moveTo(0, g); c.lineTo(128, g); c.stroke(); }
    c.save(); c.beginPath(); c.arc(64, 64, 52, 0, TAU); c.clip(); ['#ffffff', '#f2e030', '#30d8e0', '#38c840', '#d838c8', '#e03828', '#2838d0', '#101010'].forEach(function (q, i) { c.fillStyle = q; c.fillRect(12 + i * 13, 12, 13.4, 60); });
    c.fillStyle = '#101010'; c.fillRect(0, 72, 128, 18); c.fillStyle = ORANGE; c.fillRect(0, 90, 128, 40); c.restore(); c.fillStyle = WHITE; c.textAlign = 'center'; word(c, 'STUDIO 5', 64, 86, 13, 90); word(c, 'BACK SOON', 64, 106, 11, 80);
  });
  painter('show_news', function (c) { fill(c, '#2a4a9a'); c.fillStyle = '#4a7ad8'; c.fillRect(66, 10, 54, 44); c.fillStyle = WHITE; c.textAlign = 'center'; word(c, 'TOASTER', 93, 28, 10, 50); word(c, 'MISSING', 93, 44, 10, 50); bust(c, 40, 50, 1.1, '#3a2a5a'); c.fillStyle = '#c8281e'; c.fillRect(0, 96, 128, 32); c.fillStyle = WHITE; word(c, 'THE NEWS', 64, 119, 19, 112); });
  painter('show_cook', function (c) { fill(c, '#3ac8b8'); c.fillStyle = CREAM; for (var i = 0; i < 8; i++) for (var j = 0; j < 4; j++) if ((i + j) % 2) c.fillRect(i * 16, j * 16, 16, 16); bust(c, 44, 60, 1.1, WHITE); c.fillStyle = WHITE; c.fillRect(30, 22, 30, 24); disc(c, 45, 22, 18); c.fillStyle = '#2a2a2e'; disc(c, 96, 86, 20); c.fillRect(60, 82, 24, 7); c.fillStyle = '#ffd23a'; disc(c, 96, 86, 13); c.fillStyle = BROWN; c.fillRect(0, 108, 128, 20); });
  painter('show_west', function (c) { ['#7a2a5a', '#c8441e', '#f27a1a', '#ffb43a'].forEach(function (q, i) { c.fillStyle = q; c.fillRect(0, i * 24, 128, 24); }); c.fillStyle = '#ffe08a'; disc(c, 84, 74, 22); c.fillStyle = '#4a1e10'; c.fillRect(0, 96, 128, 32); c.fillRect(20, 40, 12, 60); c.fillRect(8, 56, 14, 9); c.fillRect(8, 46, 8, 16); c.fillRect(30, 62, 14, 9); c.fillRect(37, 48, 8, 20); c.fillRect(82, 66, 16, 34); c.fillRect(78, 58, 24, 5); c.fillRect(83, 48, 14, 12); });
  painter('show_race', function (c) { fill(c, '#8ad8f8'); c.fillStyle = '#58b845'; c.fillRect(0, 50, 128, 78); c.fillStyle = WHITE; for (var i = 0; i < 9; i++) c.fillRect(i * 16, 44, 4, 14); c.fillRect(0, 48, 128, 3); [[14, 68, '#8a6a4a', RED], [48, 86, '#6a6a74', YELLOW], [78, 64, '#4a3626', SKYBLUE]].forEach(function (h) { c.fillStyle = h[2]; c.fillRect(h[0], h[1], 32, 14); c.fillRect(h[0] + 28, h[1] - 12, 10, 18); c.fillRect(h[0] + 3, h[1] + 14, 5, 12); c.fillRect(h[0] + 24, h[1] + 14, 5, 12); c.fillStyle = h[3]; c.fillRect(h[0] + 8, h[1] - 12, 12, 13); }); });
  painter('show_soap', function (c) { fill(c, '#d88ab0'); c.fillStyle = '#b85a8a'; for (var i = 0; i < 128; i += 16) c.fillRect(i, 0, 8, 90); bust(c, 36, 50, 1.15, '#2a5a8a'); bust(c, 90, 52, 1.1, '#c8281e'); c.fillStyle = '#5a1a3a'; c.fillRect(0, 100, 128, 28); c.fillStyle = WHITE; c.textAlign = 'center'; c.font = 'italic 900 17px Georgia'; c.fillText('Heartache Mews', 64, 120); });
  painter('show_quiz', function (c) { fill(c, PURPLE); rays(c, 64, 60, 12, '#9a5ae0', 0); c.fillStyle = '#e8d9b8'; c.fillRect(34, 20, 60, 66); grin(c, 64, 58, 50, 22); c.fillStyle = ORANGE; c.fillRect(0, 100, 128, 28); c.fillStyle = WHITE; c.textAlign = 'center'; word(c, 'HIDE OR SEEK!', 64, 120, 17, 118); });
  painter('show_cat', function (c) { fill(c, '#ffe08a'); c.fillStyle = '#f4a83a'; c.fillRect(0, 92, 128, 36); c.fillStyle = '#5a6a9a'; c.fillRect(12, 52, 44, 30); c.fillRect(44, 34, 26, 26); c.fillRect(46, 26, 7, 9); c.fillRect(61, 26, 7, 9); c.fillRect(4, 38, 8, 30); c.fillRect(16, 82, 9, 12); c.fillRect(44, 82, 9, 12); c.fillStyle = WHITE; c.fillRect(56, 42, 8, 8); c.fillStyle = BLACK; c.fillRect(60, 44, 4, 5); c.fillStyle = '#b0a0a8'; c.fillRect(94, 74, 20, 12); c.fillRect(110, 68, 8, 8); c.fillStyle = '#c84a6a'; c.fillRect(84, 80, 11, 3); });

  // ---- posters for the shows made here
  function poster(name, bg, ink, lines, art) {
    painter(name, function (c) {
      fill(c, bg); art(c); c.fillStyle = ink; c.textAlign = 'center'; c.textBaseline = 'alphabetic';
      lines.forEach(function (l) { word(c, l[0], 64, l[1], l[2], 114); });
      c.strokeStyle = ink; c.lineWidth = 3; c.strokeRect(3, 3, 122, 122);
    });
  }
  poster('post_wheel', '#4a2078', YELLOW, [['HIDE OR SEEK!', 104, 20], ['EVERY SATURDAY', 119, 10]], function (c) { ROUND.forEach(function (id, i) { c.fillStyle = SLICES[id].colour; c.beginPath(); c.moveTo(64, 48); c.arc(64, 48, 40, i * TAU / 8, (i + 1) * TAU / 8); c.closePath(); c.fill(); }); c.fillStyle = WHITE; disc(c, 64, 48, 10); });
  poster('post_bake', '#16b0a4', WHITE, [['BAKE OR BREAK!', 100, 18], ['BRING YOUR OWN PLATES', 116, 9]], function (c) { c.fillStyle = PINK; c.fillRect(34, 40, 60, 40); c.fillStyle = WHITE; c.fillRect(34, 36, 60, 12); c.fillStyle = RED; disc(c, 64, 26, 9); c.fillStyle = '#8a5228'; c.fillRect(34, 60, 60, 6); });
  poster('post_shoe', '#58b845', '#4a1e10', [["IT'S A SHOE-IN!", 104, 17], ['KNEE PADS ADVISED', 118, 9]], function (c) { c.fillStyle = MAGENTA; c.fillRect(42, 14, 30, 56); c.fillRect(42, 48, 58, 26); c.fillStyle = GOLD; c.fillRect(38, 72, 64, 14); });
  poster('post_toaster', '#1a1430', '#ff6a3a', [['THE TOASTER', 92, 16], ['FROM OUTER SPACE', 108, 13], ['(IN COLOUR)', 120, 8]], function (c) { c.fillStyle = '#5aff8a'; c.beginPath(); c.moveTo(50, 40); c.lineTo(78, 40); c.lineTo(104, 80); c.lineTo(24, 80); c.closePath(); c.fill(); c.fillStyle = CHROME; c.fillRect(38, 14, 52, 28); c.fillStyle = '#c88a3e'; c.fillRect(46, 6, 14, 10); c.fillRect(68, 6, 14, 10); c.fillStyle = RED; disc(c, 64, 28, 6); });
  poster('post_badset', '#8a86b8', '#2a1a3a', [['CASTLE BADSET', 100, 17], ['PLEASE DO NOT LEAN', 116, 9]], function (c) { c.fillStyle = '#5a5488'; c.fillRect(24, 34, 80, 46); c.fillRect(20, 18, 18, 62); c.fillRect(90, 18, 18, 62); c.fillStyle = '#f27a1a'; c.beginPath(); c.arc(64, 80, 15, Math.PI, 0); c.fill(); });
  poster('post_moon', '#0c1030', '#cfd8ff', [['MOONSHOT', 98, 21], ['FILMED ON LOCATION*', 112, 9], ['*DOCK TWO', 121, 7]], function (c) { c.fillStyle = '#c8c6d8'; disc(c, 64, 46, 32); c.fillStyle = '#9a98b0'; disc(c, 52, 38, 7); disc(c, 76, 54, 9); disc(c, 70, 28, 4); });
  poster('post_puppet', '#ffd84a', '#c8281e', [['MISTER CORNERS', 100, 16], ['& FRIENDS', 117, 13]], function (c) { c.fillStyle = '#8a5a34'; c.fillRect(42, 22, 44, 44); c.fillRect(34, 26, 10, 26); c.fillRect(84, 26, 10, 26); c.fillStyle = BLACK; c.fillRect(52, 36, 7, 8); c.fillRect(69, 36, 7, 8); c.fillRect(58, 50, 12, 8); });
  poster('post_you', '#de3a94', WHITE, [['THIS COULD', 92, 16], ['BE YOU*', 108, 16], ['*IT WILL NOT BE', 120, 8]], function (c) { c.fillStyle = YELLOW; rays(c, 64, 44, 10, '#f88cbc', 0); bust(c, 64, 36, 1.0, '#6a5a48'); c.fillStyle = GOLD; star(c, 64, 12, 9, 5, 0.45); });

  painter('teeth', function (c) {                     // the host's smile: all there is to see of a face
    c.clearRect(0, 0, 128, 128); c.fillStyle = '#ffffff'; c.beginPath(); c.moveTo(8, 34); c.quadraticCurveTo(64, 60, 120, 34); c.quadraticCurveTo(108, 112, 64, 114);
    c.quadraticCurveTo(20, 112, 8, 34); c.closePath(); c.fill(); c.strokeStyle = 'rgba(90,110,140,0.7)'; c.lineWidth = 3;
    for (var k = 0; k < 6; k++) { c.beginPath(); c.moveTo(27 + k * 15, 44); c.lineTo(30 + k * 13.6, 108); c.stroke(); }
    c.beginPath(); c.moveTo(16, 70); c.quadraticCurveTo(64, 88, 112, 70); c.stroke();
  });
  painter('miniwheel', function (c) {                 // the Wheel as the screens show it
    ROUND.concat(ROUND).forEach(function (id, i) { c.fillStyle = SLICES[id].colour; c.beginPath(); c.moveTo(64, 64); c.arc(64, 64, 62, i * TAU / 16 - 1.77, (i + 1) * TAU / 16 - 1.77); c.closePath(); c.fill(); });
    c.strokeStyle = GOLD; c.lineWidth = 5; c.beginPath(); c.arc(64, 64, 61, 0, TAU); c.stroke(); c.fillStyle = CREAM; disc(c, 64, 64, 15); c.fillStyle = '#c8281e'; c.textAlign = 'center'; c.textBaseline = 'middle'; word(c, '5', 64, 66, 24);
  });

  // =============================================================== sounds
  var GA = global.GameAudio;
  function sound(name, fn) { if (GA && GA.register) GA.register('gs_' + name, fn); }
  sound('fanfare', function (v) {
    [[0, 392], [140, 523], [280, 659], [420, 784], [700, 659], [840, 1047]].forEach(function (n) {
      this.later(n[0], function () { this.tone({ type: 'sawtooth', freq: n[1], freqEnd: n[1] * 1.004, dur: 0.26, gain: 0.055 * v }); this.tone({ type: 'square', freq: n[1] / 2, dur: 0.2, gain: 0.025 * v }); });
    }, this);
  });
  sound('tick', function (v) { this.tone({ type: 'square', freq: 1500, freqEnd: 700, dur: 0.03, gain: 0.05 * v }); this.noise({ filter: 'highpass', freq: 3000, dur: 0.02, gain: 0.05 * v }); });
  sound('land', function (v) {
    this.noise({ filter: 'bandpass', freq: 5200, freqEnd: 7800, dur: 0.9, gain: 0.09 * v });
    [523, 659, 784, 1047].forEach(function (f, i) { this.later(i * 45, function () { this.tone({ type: 'triangle', freq: f, dur: 0.55, gain: 0.07 * v }); }); }, this);
  });
  sound('clap', function (v) {                        // an audience, for a second or so
    for (var i = 0; i < 14; i++) this.later(i * 62 + (i * 37 % 29), function () { this.noise({ filter: 'bandpass', freq: 1100 + (arguments.length || 1) * 260, dur: 0.05, gain: 0.05 * v }); });
    this.noise({ filter: 'bandpass', freq: 900, freqEnd: 1300, dur: 1.0, gain: 0.03 * v });
  });
  sound('pose', function (v) { this.tone({ type: 'sine', freq: 990, dur: 0.1, gain: 0.07 * v }); this.later(420, function () { this.tone({ type: 'sine', freq: 990, dur: 0.1, gain: 0.07 * v }); }); this.later(840, function () { this.tone({ type: 'sine', freq: 1320, dur: 0.22, gain: 0.08 * v }); }); });
  sound('click', function (v) { this.noise({ filter: 'highpass', freq: 2500, dur: 0.04, gain: 0.22 * v }); this.later(70, function () { this.noise({ filter: 'bandpass', freq: 1400, dur: 0.06, gain: 0.16 * v }); this.tone({ type: 'sine', freq: 2600, freqEnd: 5200, dur: 0.7, gain: 0.02 * v }); }); });
  sound('pop', function (v) { this.tone({ type: 'sine', freq: 320, freqEnd: 1300, dur: 0.09, gain: 0.16 * v }); this.later(60, function () { this.noise({ filter: 'lowpass', freq: 2400, freqEnd: 300, dur: 0.12, gain: 0.12 * v }); }); });
  sound('squeal', function (v) { this.tone({ type: 'square', freq: 700, freqEnd: 1900, dur: 0.16, gain: 0.07 * v }); this.later(150, function () { this.tone({ type: 'square', freq: 1900, freqEnd: 900, dur: 0.22, gain: 0.07 * v }); }); });
  sound('honk', function (v) { [0, 190].forEach(function (d) { this.later(d, function () { this.tone({ type: 'sawtooth', freq: 440, freqEnd: 430, dur: 0.13, gain: 0.08 * v }); this.tone({ type: 'sawtooth', freq: 554, freqEnd: 545, dur: 0.13, gain: 0.06 * v }); }); }, this); });
  sound('tune', function (v) {                        // one bar of musical chairs
    [[0, 523], [150, 659], [300, 784], [450, 659], [600, 698], [750, 587], [900, 523], [1050, 392]].forEach(function (n) { this.later(n[0], function () { this.tone({ type: 'triangle', freq: n[1], dur: 0.14, gain: 0.06 * v }); this.tone({ type: 'square', freq: n[1] / 4, dur: 0.07, gain: 0.02 * v }); }); }, this);
  });
  sound('stop', function (v) { this.tone({ type: 'sawtooth', freq: 620, freqEnd: 60, dur: 0.7, gain: 0.09 * v }); });
  sound('bray', function (v) { this.tone({ type: 'sawtooth', freq: 760, freqEnd: 480, dur: 0.3, gain: 0.05 * v }); this.later(330, function () { this.tone({ type: 'sawtooth', freq: 300, freqEnd: 190, dur: 0.42, gain: 0.06 * v }); }); });
  sound('baa', function (v) { for (var i = 0; i < 5; i++) this.later(i * 70, function () { this.tone({ type: 'sawtooth', freq: 430, freqEnd: 370, dur: 0.07, gain: 0.045 * v }); }); });
  sound('splat', function (v) { this.noise({ filter: 'lowpass', freq: 1500, freqEnd: 140, dur: 0.28, gain: 0.2 * v }); });
  sound('thunder', function (v) { this.noise({ filter: 'lowpass', freq: 420, freqEnd: 60, dur: 1.5, gain: 0.22 * v }); });
  sound('drum', function (v) { for (var i = 0; i < 26; i++) this.later(i * 46, function () { this.noise({ filter: 'bandpass', freq: 420, dur: 0.04, gain: 0.06 * v }); }); });
  sound('vamp', function (v) {                        // the Half-Hour Orchestra, two bars, from across a big room
    [[0, 196], [300, 294], [600, 247], [900, 294], [1200, 175], [1500, 262], [1800, 220], [2100, 262]].forEach(function (n) { this.later(n[0], function () { this.tone({ type: 'triangle', freq: n[1] / 2, dur: 0.22, gain: 0.05 * v }); }); }, this);
    [[150, 494], [450, 587], [1050, 494], [1350, 440], [1650, 523], [2250, 440]].forEach(function (n) { this.later(n[0], function () { this.tone({ type: 'square', freq: n[1], dur: 0.09, gain: 0.014 * v }); this.tone({ type: 'square', freq: n[1] * 1.25, dur: 0.09, gain: 0.011 * v }); }); }, this);
    for (var i = 0; i < 16; i++) this.later(i * 150, function () { this.noise({ filter: 'highpass', freq: 7000, dur: 0.03, gain: 0.014 * v }); });
  });
  // ================================================================= rigs
  var R = global.Rigs;
  if (R) {
  var PP = global.PPRigs || null, F = global.Fauna || null, Q = global.Mannequin || null;
  var frame = R.frame, child = R.child, hash = R.hash, clamp = R.clamp;
  function reg(name, make) {
    R.register('gs_' + name, function (spec, ctx) {
      var rig = make(spec, ctx || {});
      if (rig && !rig.radius) rig.radius = spec.radius || 34;
      return rig;
    });
  }
  function smooth(k) { k = k < 0 ? 0 : (k > 1 ? 1 : k); return k * k * (3 - 2 * k); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function frac(x) { return x - Math.floor(x); }
  function cyc(t, every, seed) { return frac(t / every + (seed || 0)); }
  function away(pen, p) { var e = pen.eye; return e ? Math.hypot(p[0] - e[0], p[1] - e[1], p[2] - e[2]) : 0; }
  /* What the Wheel is doing: {phase, slice, slot} or null where there is no round. */
  function wheelOf(ctx) { var s = ctx && ctx.twist ? ctx.twist() : null; return s && s.kind === 'wheel' ? s : null; }
  var N = { m: 'neon' }, MT = { m: 'metal' };
  function neon(a) { return { m: 'neon', a: a }; }
  /* One of the map's people: Prop Panic's mannequin with a pose made of
     several (later ones win). */
  function man(pen, p, yaw) {
    if (!PP || !Q) return null;
    var pose = {};
    for (var i = 3; i < arguments.length; i++) { var o = arguments[i]; if (o) for (var k in o) pose[k] = o[k]; }
    var near = pen.near;
    if (away(pen, p) > 90) pen.near = false;
    var fr = PP.person(pen, frame(p, yaw, 1), pose);
    pen.near = near;
    return fr;
  }
  function idle(t, s) { return Q ? Q.idle(t, s) : {}; }
  function talk(t, s, side) { return Q ? Q.talk(t, s, side) : {}; }
  function clap(t, s) { return Q ? Q.clap(t, s) : {}; }
  function cheer(t, s) { return Q ? Q.cheer(t, s) : {}; }
  function wave(t, side) { return Q ? Q.wave(t, side) : {}; }
  function sit(seat, o) { return PP ? PP.seated(seat, o) : {}; }

  /* Four-legged things of boxes: a body on a frame at its feet, legs going
     with ``step``, a head up on a neck.  The donkey and the goats' star. */
  function beast(pen, f, step, o) {
    var c = o.c, d = o.d, L = o.leg || 1.6, sw = o.swing === undefined ? 0.5 : o.swing;
    [[-0.42, 0.95, 0], [0.42, 0.95, Math.PI], [-0.42, -0.95, Math.PI], [0.42, -0.95, 0]].forEach(function (g) {
      var a = Math.sin(step + g[2]) * sw, hip = child(f, [g[0], L, g[1]], a, 0, 0);
      pen.part(hip, 'box', [0, -L * 0.28, 0], [0.42, L * 0.56, 0.46], c);
      var knee = child(hip, [0, -L * 0.52, 0], Math.max(0, -Math.cos(step + g[2])) * sw * 1.1, 0, 0);
      pen.part(knee, 'box', [0, -L * 0.24, 0], [0.34, L * 0.5, 0.36], c);
      pen.part(knee, 'box', [0, -L * 0.45, 0.03], [0.4, 0.2, 0.46], d);
    });
    var bob = Math.abs(Math.sin(step)) * 0.06 * (sw ? 1 : 0);
    pen.part(f, 'box', [0, L + 0.56 + bob, 0], [1.3, 1.2, 2.6], c, o.coat ? { dec: o.coat, dw: 1 } : null);
    pen.part(f, 'box', [0, L + 0.1 + bob, 0], [1.1, 0.4, 2.2], o.belly || c);
    var neck = child(f, [0, L + 0.9 + bob, 1.2], (o.neck || 0) + Math.sin(step) * 0.05 * (sw ? 1 : 0), o.look || 0, 0);
    pen.part(neck, 'box', [0, 0.5, 0.16], [0.7, 1.3, 0.74], c);
    var head = child(neck, [0, 1.1, 0.3], o.nod || 0, 0, 0);
    pen.part(head, 'box', [0, 0.16, 0.3], [0.8, 0.78, 0.9], c);
    pen.part(head, 'box', [0, 0.0, 0.9], [0.62, 0.52, 0.5], o.nose || '#e8e0d8');
    [-1, 1].forEach(function (s) {
      pen.part(child(head, [s * 0.3, 0.52, 0.02], -0.1, 0, -s * (o.earOut || 0.25)), 'box', [0, (o.ear || 0.9) / 2, 0], [0.22, o.ear || 0.9, 0.14], d);
      pen.part(head, 'box', [s * 0.41, 0.3, 0.42], [0.04, 0.2, 0.2], '#1c1a20');
      if (o.horn) pen.part(child(head, [s * 0.2, 0.54, 0.16], -0.7, 0, 0), 'box', [0, 0.36, 0], [0.16, 0.8, 0.16], o.horn);
    });
    var tail = child(f, [0, L + 1.0 + bob, -1.3], 0.5 + Math.sin(step * 0.7) * 0.2, 0, Math.sin(step * 0.9) * 0.3);
    pen.part(tail, 'box', [0, -0.45, 0], [0.16, 0.9, 0.16], d);
    return { head: head, back: child(f, [0, L + 1.16 + bob, 0], 0, 0, 0) };
  }

  // ------------------------------------------------------------- the Wheel
  /* It turns by the angle the round's rules stopped it at: slot 0 to 15
     round from the top the way a clock goes, 16 the sliver.  Between spins
     it idles, as fast as a donkey walks. */
  var SLOT = TAU / 16;
  function slotAngle(slot) { return slot === 16 ? -SLOT / 2 : slot * SLOT; }
  reg('wheel', function (spec, ctx) {
    var RR = spec.r || 13, theta = 0, spin = null, held = false, lastPeg = 0, tickAt = 0, flash = 0;
    var ids = ROUND.concat(ROUND), rgbs = ids.map(function (id) { return SLICES[id].colour; });
    function start(slot, turns, secs) {
      var d = (turns || 5) * TAU + ((theta - slotAngle(slot)) % TAU + TAU) % TAU;
      spin = { from: theta, d: d, u: 0, secs: Math.max(1, secs) };
      held = false;
    }
    return {
      radius: 60,
      event: function (kind, msg) {
        if (kind === 'phase') { spin = null; held = false; return; }
        if (kind !== 'pp_tw' || msg.kind !== 'wheel') return;
        if (msg.phase === 'warn') start(msg.slot || 0, msg.turns, (msg['in'] || 6.5) - 1.1);
        else if (msg.phase === 'on') { theta = slotAngle(msg.slot || 0); spin = null; held = true; flash = 1; }
        else held = false;
      },
      update: function (dt, t) {
        var s = wheelOf(ctx);
        flash = Math.max(0, flash - dt * 0.6);
        if (spin) {
          spin.u = Math.min(1, spin.u + dt / spin.secs);
          theta = spin.from - spin.d * (1 - Math.pow(1 - spin.u, 3));
          var peg = Math.floor(theta / SLOT);
          if (peg !== lastPeg && t - tickAt > 0.05) { lastPeg = peg; tickAt = t; if (ctx.sound) ctx.sound('gs_tick', spec.p, 0.9); }
          if (spin.u >= 1) { spin = null; held = true; flash = 1; }
        } else if (!held) {
          if (s && s.phase === 'on' && s.slot !== undefined) { theta = slotAngle(s.slot); held = true; }
          else theta -= dt * 0.16;
        } else if (s && s.phase === 'idle') held = false;
      },
      draw: function (pen, t) {
        var f = frame(spec.p, 0, 1), w = child(f, [0, 0, 0], 0, 0, theta), i, a, g;
        var base = 2 * RR * Math.tan(SLOT / 2);
        for (i = 0; i < 16; i++) {
          a = -i * SLOT; g = child(w, [0, 0, 0], 0, 0, a);
          pen.part(g, 'tri', [0, RR / 2, (i % 2) * 0.02], [base, RR, 0.7], rgbs[i], { rz: Math.PI });
          pen.part(g, 'box', [0, RR * 0.72, 0.44], [2.9, 2.9, 0.12], '#ffffff', { dec: 'gs_sl_' + ids[i] });
          pen.part(g, 'box', [0, RR * 1.0, 0.1], [base + 0.5, 0.9, 1.3], GOLD, MT);
          g = child(w, [0, 0, 0], 0, 0, a - SLOT / 2);
          pen.part(g, 'cyl', [0, RR * 1.0, 0.95], [0.4, 0.8, 0.4], '#ffffff', { rx: Math.PI / 2 });
          var on = flash > 0 ? Math.sin(t * 24) > 0 : (Math.floor(t * (spin ? 12 : 4)) + i) % 3 === 0;
          pen.part(g, 'sph', [0, RR * 0.93, 0.6], [0.7, 0.7, 0.5], on ? '#fff6c8' : '#a8702a', on ? N : null);
        }
        g = child(w, [0, 0, 0], 0, 0, SLOT / 2);               // a new car (toy): the thinnest slice there is
        pen.part(g, 'tri', [0, RR / 2, 0.32], [0.9, RR, 0.3], RED, { rz: Math.PI });
        pen.part(g, 'box', [0, RR * 0.86, 0.52], [1.2, 1.2, 0.1], '#ffffff', { dec: 'gs_sl_car' });
        pen.part(f, 'disc', [0, 0, 0.7], [5.6, 5.6, 0.9], GOLD, MT);
        pen.part(w, 'star', [0, 0, 1.2], [4.4, 4.4, 0.5], '#fff0b0', MT);
        pen.part(w, 'disc', [0, 0, 1.5], [1.9, 1.9, 0.4], RED, { dec: 'gs_five' });
        // the pointer, clicking over the pegs
        var speed = spin ? (1 - spin.u) : 0, flap = speed > 0.02 ? Math.abs(Math.sin(theta * 8)) * 0.45 : 0;
        g = child(f, [0, RR + 2.0, 1.3], 0, 0, flap);
        pen.part(g, 'tri', [0, -1.1, 0], [2.0, 3.0, 0.7], '#ffffff', { rz: Math.PI });
        pen.part(g, 'tri', [0, -1.0, 0.3], [1.4, 2.2, 0.5], RED, { rz: Math.PI });
        pen.part(f, 'box', [0, RR + 2.2, 0.7], [2.2, 1.0, 2.0], BROWN);
      }
    };
  });

  // ------------------------------------------------------- bulbs and screens
  /* Every chasing bulb in the place, run by run: [from, to, apart, colour]. */
  reg('bulbs', function (spec, ctx) {
    var runs = (spec.runs || []).map(function (q, k) {
      var a = q[0], b = q[1], L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), n = Math.max(1, Math.round(L / q[2])), pts = [];
      for (var i = 0; i < n; i++) { var u = (i + 0.5) / n; pts.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]); }
      return { pts: pts, at: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], half: L / 2, lit: R.rgb(q[3] || '#fff2b8'), off: k % 3 };
    });
    var dim = R.rgb('#9a5a1e');
    return {
      radius: 1e6,
      draw: function (pen, t) {
        var s = wheelOf(ctx), fast = s && s.phase === 'warn', step = Math.floor(t * (fast ? 14 : 5)), r = pen.r;
        for (var k = 0; k < runs.length; k++) {
          var q = runs[k], d = away(pen, q.at) - q.half;
          if (d > 170) continue;
          var skip = d > 100 ? 2 : 1;
          for (var i = 0; i < q.pts.length; i += skip) {
            var p = q.pts[i], on = (i + q.off - step) % 3 === 0;
            r.pushRaw(d < 40 ? 'sph' : 'box', p[0], p[1], p[2], 0, 0, 0, 0.56 * skip, 0.56, 0.56, on ? q.lit : dim, 1, 0, on ? 2 : 0, 0, null);
          }
        }
      }
    };
  });

  var SHOWS = ['gs_show_quiz', 'gs_show_cook', 'gs_show_news', 'gs_show_west', 'gs_show_card', 'gs_show_race', 'gs_show_soap', 'gs_show_cat'];
  /* Every monitor: [x, y, z, yaw, w, h].  Eight programmes between them; when
     the Wheel spins they all go over to it, and then to what it landed on. */
  reg('screens', function (spec, ctx) {
    var list = spec.list || [];
    return {
      radius: 1e6,
      draw: function (pen, t) {
        var s = wheelOf(ctx), warn = s && s.phase === 'warn', on = s && s.phase === 'on' && SLICES[s.slice];
        for (var i = 0; i < list.length; i++) {
          var q = list[i], p = [q[0], q[1], q[2]];
          if (away(pen, p) > 150) continue;
          var f = frame(p, q[3], 1), w = q[4], h = q[5];
          if (warn) {
            pen.part(f, 'box', [0, 0, 0], [w, h, 0.05], PLUM, N);
            pen.part(f, 'disc', [0, 0, 0.06], [h * 0.94, h * 0.94, 0.06], '#ffffff', { m: 'neon', dec: 'gs_miniwheel', rz: -t * 9 });
            continue;
          }
          if (on && Math.floor(t * 0.5 + i * 0.37) % 3) {
            pen.part(f, 'box', [0, 0, 0], [w, h, 0.05], on.colour, N);
            pen.part(f, 'box', [0, 0, 0.05], [h * 0.92, h * 0.92, 0.04], '#ffffff', { m: 'neon', dec: 'gs_sl_' + s.slice });
            continue;
          }
          var u = t / 9 + hash(i * 3.7) * 8, k = Math.floor(u), change = frac(u) < 0.03;
          pen.part(f, 'box', [0, 0, 0], [w, h, 0.05], change ? (Math.floor(t * 20) % 2 ? '#c8d0d8' : '#7a828a') : '#ffffff', change ? N : { m: 'neon', dec: SHOWS[(k + i) % 8] });
          if (!change && pen.near !== false) {                        // the picture is alive: a line rolls up it
            var v = frac(t * 0.23 + i * 0.3) - 0.5;
            pen.part(f, 'box', [0, v * h * 0.94, 0.04], [w, h * 0.05, 0.02], '#ffffff', neon(0.16));
          }
        }
      }
    };
  });

  // ------------------------------------------------------------- the lights
  /* Beams from the grid, wandering over the stage and the house; they all
     swing to the Wheel when it is spun. */
  reg('beams', function (spec, ctx) {
    var cols = ['#ffd84a', '#ff7ac0', '#7ae0ff', '#ffb04a', '#c88aff', '#8affb0'], c = spec.p;
    return {
      radius: 80,
      draw: function (pen, t) {
        var s = wheelOf(ctx), hot = s && s.phase === 'warn';
        for (var i = 0; i < 6; i++) {
          var from = [c[0] - 45 + i * 18, c[1], c[2] + (i % 2 ? -11 : -26)];
          var x = c[0] + Math.sin(t * 0.43 + i * 2.1) * 42, z = c[2] - 16 + Math.cos(t * 0.31 + i * 1.7) * 26, y = z < c[2] - 18 ? 3.3 : 0.4;
          if (hot) { x = c[0] + Math.sin(t * 2 + i) * 5; z = c[2] - 44; y = 20.8 + Math.cos(t * 2 + i) * 5; }
          pen.rod([x, y, z], from, 7.6, cols[i], neon(0.085), 'cone');
          pen.rod([x, y, z], from, 4.2, '#ffffff', neon(0.05), 'cone');
          if (!hot) pen.r.pushRaw('cyl', x, y + 0.05, z, 0, 0, 0, 8.2, 0.05, 8.2, R.rgb(cols[i]), 0.24, 0, 2, 0, null);
        }
      }
    };
  });
  reg('mirrorball', function (spec) {
    var c = spec.p, box = spec.box, flecks = [];
    for (var i = 0; i < 46; i++) flecks.push({ a: hash(i) * TAU, e: (hash(i + 50) - 0.42) * 1.5, c: ['#fff6c8', '#ffd0e8', '#d0f0ff'][i % 3] });
    return {
      radius: 70,
      draw: function (pen, t) {
        var f = frame(c, t * 0.5, 1);
        pen.part(f, 'sph', [0, 0, 0], [5.2, 5.2, 5.2], '#e8f0ff', { m: 'metal', dec: 'gs_mirrors', dw: 1 });
        pen.part(f, 'cyl', [0, 3.2, 0], [0.24, 1.6, 0.24], CHROME, MT);
        // what it throws round the walls: each fleck where its own ray meets the room
        for (var i = 0; i < flecks.length; i++) {
          var q = flecks[i], a = q.a + t * 0.5, ce = Math.cos(q.e), d = [Math.sin(a) * ce, Math.sin(q.e), Math.cos(a) * ce], far = 1e9, ax = 0;
          for (var k = 0; k < 3; k++) { if (Math.abs(d[k]) < 1e-4) continue; var wall = d[k] > 0 ? box[k * 2 + 1] : box[k * 2], u = (wall - c[k]) / d[k]; if (u > 0 && u < far) { far = u; ax = k; } }
          var p = [c[0] + d[0] * far * 0.995, c[1] + d[1] * far * 0.995, c[2] + d[2] * far * 0.995], s = [0.9, 0.9, 0.9]; s[ax] = 0.05;
          if (away(pen, p) < 120) pen.r.pushRaw('box', p[0], p[1], p[2], 0, 0, 0, s[0], s[1], s[2], R.rgb(q.c), 0.85, 0, 2, 0, null);
        }
      }
    };
  });
  /* The dance floor: squares of light, a new pattern every few bars. */
  reg('dancefloor', function (spec, ctx) {
    var a = spec.area_rect, nx = 13, nz = 6, w = (a[1] - a[0]) / nx, d = (a[3] - a[2]) / nz;
    var cols = ['#ff4a9a', '#ff9a2a', '#ffe04a', '#4ae0c8', '#8a5aff', '#ff5a3a'].map(R.rgb), y = spec.p[1];
    return {
      radius: 60,
      draw: function (pen, t) {
        var s = wheelOf(ctx), beat = Math.floor(t * 2), pat = s && s.phase === 'warn' ? 3 : Math.floor(t / 11) % 3;
        for (var i = 0; i < nx; i++) for (var j = 0; j < nz; j++) {
          var k, dx = i - 6, dz = j - 2.5;
          if (pat === 0) k = i + j + beat; else if (pat === 1) k = Math.floor(Math.hypot(dx, dz * 1.4)) + 600 - beat % 600;
          else if (pat === 2) k = ((i >> 1) + (j >> 1)) * 2 + beat; else k = Math.floor((Math.atan2(dz, dx) / TAU + 1) * 12 + t * 5);
          var on = pat === 2 ? (i + j + beat) % 2 === 0 : (k % 6) < 5;
          pen.r.pushRaw('box', a[0] + (i + 0.5) * w, y, a[2] + (j + 0.5) * d, 0, 0, 0, w - 0.36, 0.06, d - 0.36, cols[((k % 6) + 6) % 6], 1, 0, on ? 2 : 0, 0, null);
        }
      }
    };
  });
  reg('glitter', function (spec) {
    var n = 13, w = spec.w || 8, h = spec.h || 11, cols = spec.colours;
    return { draw: function (pen, t) {
      var f = frame(spec.p, 0, 1);
      for (var i = 0; i < n; i++) {
        var x = (i - (n - 1) / 2) * w / n, prev = child(f, [x, 0, 0], 0, 0, 0);
        for (var k = 0; k < 3; k++) {
          prev = child(prev, [0, k ? -h / 3 : 0, 0], Math.sin(t * 1.7 + i * 0.8 - k * 0.7) * 0.05, 0, Math.sin(t * 1.3 + i * 1.3 - k) * 0.02);
          pen.part(prev, 'box', [0, -h / 6, 0], [w / n - 0.08, h / 3 + 0.05, 0.08], cols[(i + k) % cols.length], { m: 'metal', dec: 'gs_glitter' });
        }
      }
    } };
  });
  reg('confetti', function (spec, ctx) {
    var bits = [], since = 99, cols = ['#ff4a9a', '#ffe04a', '#4ae0c8', '#ff9a2a', '#8a5aff', '#ffffff'];
    for (var i = 0; i < 130; i++) bits.push([hash(i) - 0.5, hash(i + 200), hash(i + 400) - 0.5, hash(i + 600)]);
    return {
      radius: 70,
      event: function (kind, msg) { if (kind === 'pp_tw' && msg.phase === 'on') since = 0; },
      update: function (dt) { since += dt; },
      draw: function (pen, t) {
        var age = since < 9 ? since : cyc(t, 47) * 47;                // (and a little of it every so often, for the camera)
        if (age > 9) return;
        for (var i = 0; i < bits.length; i++) {
          var b = bits[i], fall = (age - b[1] * 2.6) * (4.6 + b[3] * 2.4);
          if (fall < 0) continue;
          var y = spec.p[1] - fall, z = spec.p[2] + b[2] * 44, floor = z < spec.p[2] - 0 ? 3.3 : 0.45;
          if (y < floor) { if (age > 7.4) continue; y = floor; }
          var lie = y === floor;
          pen.r.pushRaw('box', spec.p[0] + b[0] * 96 + Math.sin(t * 2 + i) * (lie ? 0 : 0.7), y, z, lie ? 0 : t * 3 + i, i, lie ? 0 : t * 2.2 + i, 0.6, 0.05, 0.36, R.rgb(cols[i % 6]), 1, 0, 0, 0, null);
        }
      }
    };
  });

  // ------------------------------------------------------------- the people
  /* The house: about ninety of them.  They sit and nod, clap when the sign
     says so, send a wave along the rows, and are on their feet for the Wheel. */
  reg('audience', function (spec, ctx) {
    var seats = [], blocks = function (k) { return k < 6 ? [[-54.6, -39.6], [-29.4, -21.4], [-15.2, -5.6], [5.6, 15.2], [21.4, 29.4], [39.6, 54.6]] : [[-48.6, -21.4], [-15.2, 15.2], [21.4, 48.6]]; };
    for (var k = 0; k < 9; k++) blocks(k).forEach(function (q, bi) {
      var n = Math.floor((q[1] - q[0]) / 2.45);
      for (var i = 0; i < n; i++) {
        var s = k * 40 + bi * 13 + i;
        if (hash(s * 1.7) < 0.44) seats.push({ p: [spec.p[0] + (q[0] + q[1]) / 2 + (i - (n - 1) / 2) * 2.45, spec.p[1] + 1.6 * (k + 1), spec.p[2] + 4 * k + 2.2], s: s, hat: hash(s * 3.1) });
      }
    });
    var SK = Q ? Q.SKIN : '#e8d9b8', TP = Q ? Q.TOP : '#6a5a48', LG = Q ? Q.LEGS : '#3a3d42';
    var HATS = ['bowler', 'sunhat', 'cap', 'beret', 'boater'];
    return {
      radius: 70,
      draw: function (pen, t) {
        var w = wheelOf(ctx), wild = w && (w.phase === 'warn' || (w.phase === 'on' && (w.left || 0) > 18)), sign = cyc(t, 17) < 0.3;
        for (var i = 0; i < seats.length; i++) {
          var q = seats[i], d = away(pen, q.p), s = q.s;
          if (d > 130) continue;
          var ripple = Math.max(0, 1 - Math.abs(frac(t / 21) * 3.2 * 110 - 60 - (q.p[0] - spec.p[0])) / 9), up = wild ? 0.6 + 0.4 * Math.sin(t * 7 + s) : ripple, stand = wild && hash(s) < 0.5;
          if (d < 34 && PP) {
            var pose = up > 0.3 ? { la: -2.7 * up, ra: -2.7 * up, lx: 0.25, rx: 0.25 } : (sign ? clap(t, s) : { nod: Math.sin(t * 0.9 + s) * 0.08, turn: Math.sin(t * 0.3 + s) * 0.3 });
            man(pen, q.p, Math.PI, stand ? { bob: Math.max(0, Math.sin(t * 6 + s)) * 0.3 } : sit(1.2), pose, { t: t, hat: q.hat < 0.16 ? HATS[s % 5] : null });
            continue;
          }
          var y = stand ? 0.9 + Math.max(0, Math.sin(t * 6 + s)) * 0.35 : 0, f = frame([q.p[0], q.p[1] + y, q.p[2]], Math.PI, 1);
          pen.part(f, 'box', [0, 2.2, 0], [1.9, 2.0, 1.0], TP);
          pen.part(f, 'box', [0, 3.9, Math.sin(t + s) * 0.04], [1.3, 1.2, 1.2], SK);
          pen.part(f, 'box', [0, 1.2, 0.8], [1.8, 0.8, 1.6], LG);
          var a = up > 0.2 ? -2.6 * up : (sign ? -1.2 + Math.sin(t * 13 + s) * 0.14 : -0.35);
          [-1, 1].forEach(function (e) { pen.part(child(f, [e * 1.3, 3.0, 0], a, 0, sign && up <= 0.2 ? -e * 0.5 : 0), 'box', [0, -0.8, 0], [0.66, 1.8, 0.7], SK); });
        }
      }
    };
  });
  reg('applause', function (spec, ctx) {
    return { radius: 40, draw: function (pen, t) {
      var w = wheelOf(ctx), on = (w && w.phase === 'warn') || cyc(t, 17) < 0.3, f = frame(spec.p, spec.yaw || 0, 1);
      pen.part(f, 'box', [0, 0, 0], [spec.w, spec.h, 0.5], BROWN);
      pen.part(f, 'box', [0, 0, 0.28], [spec.w - 0.6, spec.h - 0.5, 0.08], on && Math.floor(t * 4) % 2 === 0 ? '#ffffff' : '#c8a878', on ? { m: 'neon', dec: 'gs_applause' } : { dec: 'gs_applause' });
    } };
  });
  /* The Half-Hour Orchestra. */
  reg('band', function (spec, ctx) {
    var y = spec.p[1], X = spec.p[0], Z = spec.p[2], bar = -1;
    return { radius: 40, draw: function (pen, t) {
      var beat = t * 4.4, k0 = Math.floor(t / 9);
      if (k0 !== bar) { if (bar >= 0 && pen.near && ctx.sound) ctx.sound('gs_vamp', [X - 44, y + 3, Z + 4], 0.7); bar = k0; }
      // the organ and the drums, sitting
      man(pen, [X - 50.4, y + 1.4, Z + 1.0], -Math.PI / 2, sit(1.6), { aimL: [0.5 + Math.sin(beat) * 0.5, 0.9, 1.6], aimR: [-0.5 + Math.sin(beat * 1.3) * 0.5, 0.9, 1.6], nod: 0.1 + Math.sin(beat) * 0.06 });
      pen.part(frame([X - 50.4, y + 1.4, Z + 1.0], 0, 1), 'box', [0, 0.8, 0], [1.6, 1.6, 2.4], BROWN);
      man(pen, [X - 53.4, y + 1.4, Z + 8.2], Math.PI / 2, sit(1.5), { la: -1.1 + Math.sin(beat * 2) * 0.45, ra: -1.1 + Math.sin(beat * 2 + 2) * 0.45, lx: -0.2, rx: -0.2, nod: Math.sin(beat) * 0.12 });
      pen.part(frame([X - 53.4, y + 1.4, Z + 8.2], 0, 1), 'box', [0, 0.75, 0], [1.6, 1.5, 1.6], BROWN);
      // brass, along the front, swinging together
      for (var i = 0; i < 3; i++) {
        var p = [X - 40.6, y, Z + 0.2 + i * 4.4], sway = Math.sin(beat / 2) * 0.22, fr = man(pen, p, Math.PI / 2, { sway: sway * 0.4, twist: sway, aimL: [0.4, 2.0, 1.5], aimR: [-0.4, 2.0, 1.4], nod: -0.15 - Math.abs(Math.sin(beat / 4 + i)) * 0.2, hat: 'boater', band: PURPLE, t: t });
        if (!fr) continue;
        var h = child(fr.head, [0, 0.45, 0.8], 0.1, 0, 0), slide = i === 1 ? 0.5 + 0.5 * Math.sin(beat * 0.7) : 0;
        pen.part(h, 'cyl', [0, 0, 0.9], [0.16, 2.2, 0.16], GOLD, { m: 'metal', rx: Math.PI / 2 });
        pen.part(h, 'trumpet', [0, 0, 2.0 + slide], [1.2, 1.5, 1.2], GOLD, { m: 'metal', rx: Math.PI / 2 });
        if (i === 1) pen.part(h, 'cyl', [0, -0.3, 1.4 + slide], [0.12, 2.0, 0.12], GOLD, { m: 'metal', rx: Math.PI / 2 });
      }
      // the conductor, who is not needed
      man(pen, [X - 33.0, y - 1.4, Z + 5.0], -Math.PI / 2, idle(t, 3), { la: -1.6 + Math.sin(beat) * 0.5, ra: -1.7 + Math.sin(beat + 0.5) * 0.7, hold: 'baton', wear: ['bowtie'] });
      if (PP && pen.near !== false) for (var n = 0; n < 5; n++) {        // notes going up from it
        var u = frac(t / 5 + n / 5), g = frame([X - 44 + Math.sin(u * 9 + n) * 2, y + 6 + u * 14, Z + n * 2.2], t + n, 1);
        pen.part(g, 'sph', [0, 0, 0], [0.7, 0.5, 0.5], [YELLOW, PINK, AQUA][n % 3], neon(1 - u)); pen.part(g, 'box', [0.28, 0.7, 0], [0.1, 1.4, 0.1], [YELLOW, PINK, AQUA][n % 3], neon(1 - u));
      }
    } };
  });
  /* The host: a suit of sequins and a great many teeth.  The three who came
     on down stand at their podiums. */
  reg('host', function (spec, ctx) {
    var X = spec.p[0], y = spec.p[1], Z = spec.p[2];
    return { radius: 40, draw: function (pen, t) {
      var w = wheelOf(ctx), spin = w && w.phase === 'warn', T = PP ? PP.tour([{ p: [X + 14, y, Z - 1], face: 0, dwell: 9 }, { p: [X + 6, y, Z + 1], face: -0.5, dwell: 6 }, { p: [X + 21, y, Z + 1], face: 0.2, dwell: 5 }], t, 4) : { p: spec.p, yaw: 0 };
      var pose = T.moving ? PP.stride(T.s, 0.45) : talk(t, 1, 1);
      var fr = man(pen, T.p, spin ? Math.PI * 0.8 : T.yaw, pose, spin ? { la: -2.3, lx: 0.5 } : null, { ra: undefined, aimR: [-0.35, 2.05, 0.95], wear: [{ k: 'bowtie', c: MAGENTA }] });
      if (fr) {
        var B = Q.body(), tk = fr.trunk;
        pen.part(tk, 'rbox', [0, B.torso[0].y, 0], [B.torso[0].size[0] + 0.12, B.torso[0].size[1] + 0.04, B.torso[0].size[2] + 0.12], GOLD, { m: 'metal', dec: 'gs_glitter', dw: 1 });
        pen.part(fr.head, 'box', [0, B.head.y - 0.12, B.head.size[2] / 2 + 0.03], [1.16, 0.72, 0.04], '#ffffff', { dec: 'gs_teeth', a: -1 });
        pen.part(fr.hand.r, 'cyl', [0, 0.3, 0.1], [0.18, 0.8, 0.18], BLACK); pen.part(fr.hand.r, 'sph', [0, 0.8, 0.1], [0.4, 0.4, 0.4], CHROME, MT);
        pen.part(fr.top, 'sph', [0, 0.0, -0.1], [1.8, 0.9, 1.7], '#7a3a14');
        if (Math.sin(t * 1.9) > 0.9 && PP) PP.twinkle(pen, R.point(fr.head, [0.36, B.head.y - 0.06, 0.86]), t * 6, 1, '#ffffff', 0.5);
      }
      for (var i = 0; i < 3; i++) {
        var hop = cyc(t, 11, i * 0.37) < 0.16;
        man(pen, [X - 14 + i * 6, y, Z - 4.4], 0, spin || hop ? cheer(t, i) : { aimL: [0.5, 1.2, 1.5], aimR: [-0.4, 1.3 + Math.max(0, Math.sin(t * 5 + i)) * 0.2, 1.5], nod: Math.sin(t + i) * 0.1 }, { hat: ['sunhat', null, 'cap'][i], t: t });
      }
    } };
  });
  reg('kickline', function (spec) {
    return { radius: 50, draw: function (pen, t) {
      if (cyc(t, 34) > 0.6) return;                      // (they have a number, then they have a sit down)
      var b = t * 3.4, n = 7, into = smooth(Math.min(cyc(t, 34) / 0.06, (0.6 - cyc(t, 34)) / 0.06));
      for (var i = 0; i < n; i++) {
        var side = Math.floor(b) % 2 ? 1 : -1, k = Math.max(0, Math.sin(frac(b) * Math.PI)), x = spec.p[0] + (i - (n - 1) / 2) * 3.3 - (1 - into) * 70;
        man(pen, [x, spec.p[1], spec.p[2] + Math.sin(b * 0.5) * 0.4], 0, side > 0 ? { ll: -1.75 * k, lean: -0.08 } : { rl: -1.75 * k, lean: -0.08 },
            { la: -0.2, ra: -0.2, lx: 1.45, rx: 1.45, bob: Math.abs(Math.sin(b * Math.PI)) * 0.12, hat: 'tophat', hatColour: '#f8f4ff', band: MAGENTA, wear: [{ k: 'bowtie', c: MAGENTA }] });
      }
    } };
  });
  /* Two cameras that glide about the floor on their own business, and the
     crane that swings over everybody's heads. */
  function camera(pen, f, tilt, c) {
    pen.part(f, 'cyl', [0, 0.4, 0], [3.0, 0.8, 3.0], '#5a6a7a'); pen.part(f, 'cyl', [0, 2.0, 0], [0.8, 2.6, 0.8], CHROME, MT);
    var g = child(f, [0, 3.9, 0], tilt, 0, 0);
    pen.part(g, 'box', [0, 0.4, 0], [1.6, 1.8, 3.0], c); pen.part(g, 'box', [0, 0.4, 1.6], [1.3, 1.3, 0.4], BLACK); pen.part(g, 'cyl', [0, 0.4, 2.0], [0.7, 0.8, 0.7], '#2a3a5a', { rx: Math.PI / 2, m: 'glass' });
    pen.part(g, 'box', [0, 1.45, 0.8], [0.4, 0.3, 0.4], '#ff3a2a', N); pen.part(g, 'box', [0.82, 0.4, -0.2], [0.05, 1.0, 1.0], '#ffffff', { dec: 'gs_five', ry: Math.PI / 2 });
  }
  reg('showcams', function (spec) {
    var y = spec.p[1], X = spec.p[0], Z = spec.p[2];
    return { radius: 60, draw: function (pen, t) {
      [[-24, 1, 0, WHITE], [22, -1, 3.1, CREAM]].forEach(function (q, i) {
        var a = Math.sin(t * 0.11 * q[1] + q[2]), x = X + q[0] + a * 7, z = Z + 7.4 + Math.cos(t * 0.09 + q[2]) * 2.4, yaw = Math.atan2(X + a * 18 - x, Z - 32 - z), f = frame([x, y, z], yaw, 1);
        camera(pen, f, -0.08, q[3]);
        man(pen, R.point(f, [0, 0, -2.6]), yaw, idle(t, i), { aimL: [0.8, 1.9, 1.5], aimR: [-0.8, 1.9, 1.5], hat: 'headset', lean: 0.1 });
      });
    } };
  });
  reg('crane', function (spec) {
    return { radius: 60, draw: function (pen, t) {
      var yaw = -1.9 + Math.sin(t * 0.17) * 0.75, lift = 0.34 + Math.sin(t * 0.23) * 0.22, f = child(frame(spec.p, yaw, 1), [0, 0, 0], -lift, 0, 0);
      pen.part(f, 'box', [0, 0, 9.0], [0.9, 0.9, 30], TEAL); pen.part(f, 'box', [0, 0.7, 8.0], [0.3, 0.3, 26], CREAM); pen.part(f, 'box', [0, 0, -7.4], [2.6, 2.4, 3.0], '#5a6470');
      for (var i = 0; i < 7; i++) pen.part(f, 'box', [0, 0.36, -3 + i * 3.8], [0.2, 0.7, 0.2], CREAM);
      var tip = R.point(f, [0, 0, 24]), g = frame(tip, yaw + Math.sin(t * 0.3) * 0.3, 1);
      pen.part(g, 'box', [0, -0.8, 0], [3.0, 0.3, 4.0], BROWN);
      var p = R.point(g, [0, -0.65, -0.9]);
      man(pen, p, yaw, sit(1.0), { aimL: [0.7, 1.7, 1.5], aimR: [-0.7, 1.7, 1.5], hat: 'headset' });
      pen.part(g, 'box', [0, -0.2, -0.9], [1.6, 1.0, 1.4], BROWN);
      pen.part(g, 'box', [0, 2.0, 1.4], [1.3, 1.4, 2.2], WHITE); pen.part(g, 'cyl', [0, 2.0, 2.8], [0.7, 0.8, 0.7], '#2a3a5a', { rx: Math.PI / 2, m: 'glass' }); pen.part(g, 'box', [0, 2.9, 1.8], [0.4, 0.3, 0.4], '#ff3a2a', N);
    } };
  });
  /* Curtains on the three prizes: each opens in turn, longest on number
     three, because of who is behind it. */
  reg('door', function (spec) {
    var w = spec.w, h = spec.h, n = 6, c = spec.colour;
    return { radius: 26, draw: function (pen, t) {
      var u = frac(t / 24 - spec.n / 3), open = smooth(Math.min(u / 0.08, (0.62 - u) / 0.08)), f = frame(spec.p, 0, 1), half = w / 2, i, s;
      var each = (half - 0.1) / n, k = lerp(1, 0.26, open);
      for (s = -1; s <= 1; s += 2) for (i = 0; i < n; i++) {
        var x = s * (half - (i + 0.5) * each * k), fold = Math.sin(i * 2.6 + t * 1.2) * 0.1 * (1 + open);
        pen.part(f, 'box', [x, h / 2, 0.34 + fold + (i % 2) * 0.12], [each * k + 0.04, h - 0.1, 0.14], c, { dec: 'gs_drape' });
        pen.part(f, 'box', [x, 0.34, 0.42 + fold + (i % 2) * 0.12], [each * k + 0.05, 0.6, 0.16], GOLD, MT);
      }
      pen.part(f, 'box', [0, h - 0.3, 0.6], [w, 0.8, 0.24], GOLD, { m: 'metal', dec: 'gs_glitter' });
    } };
  });
  reg('goat', function (spec, ctx) {
    var said = -1;
    return { radius: 16, blocks: true, draw: function (pen, t) {
      var chew = Math.sin(t * 7) * 0.07, looks = Math.sin(t * 0.4) * 0.7, down = cyc(t, 19) < 0.35 ? 0.9 : 0.05;
      var f = frame(spec.p, (spec.yaw || 0) + Math.sin(t * 0.13) * 0.2, 1.15);
      var b = beast(pen, f, 0, { c: '#f4f0e6', d: '#c8b8a0', leg: 1.4, swing: 0, horn: '#a08a60', ear: 0.6, earOut: 1.2, neck: down, nod: chew + 0.1, look: looks, coat: 'fa_hair', nose: '#e8c8b8' });
      pen.part(b.head, 'box', [0, -0.42, 0.86], [0.3, 0.5, 0.24], '#e8e0d0');                               // the beard
      pen.part(b.head, 'box', [0.24, -0.1 + chew, 1.2], [0.7, 0.06, 0.3], '#e4f4e0', { dec: 'gs_cheque' });   // what is left of a cheque
      pen.part(child(b.back, [0, 0.62, 1.15], 0.2, 0, 0), 'box', [0, 0, 0], [1.1, 0.3, 0.9], MAGENTA);
      if (spec.star) { pen.part(b.head, 'box', [0, 0.74, 0.2], [0.9, 0.24, 0.9], GOLD, MT); [-0.3, 0, 0.3].forEach(function (x) { pen.part(b.head, 'box', [x, 0.98, 0.2], [0.18, 0.3, 0.7], GOLD, MT); }); }
      var beat = Math.floor(t / 13 + hash(spec.p[0]));
      if (beat !== said) { if (said >= 0 && ctx.sound) ctx.sound('gs_baa', spec.p, 0.5); said = beat; }
    } };
  });
  function carBody(pen, f, c) {
    pen.part(f, 'box', [0, 1.6, 0], [5.4, 1.7, 13.0], c, MT); pen.part(f, 'box', [0, 2.7, 1.9], [5.0, 0.5, 5.0], c, MT); pen.part(f, 'box', [0, 3.3, -1.6], [4.8, 1.5, 0.3], '#bfe8ff', { m: 'glass', a: 0.6, rx: -0.4 });
    pen.part(f, 'box', [0, 2.7, -3.4], [4.6, 0.9, 1.4], CREAM); pen.part(f, 'box', [0, 3.3, -4.0], [4.6, 1.4, 0.4], CREAM); pen.part(f, 'box', [0, 2.7, -5.4], [4.8, 0.6, 1.6], CREAM);
    [-1, 1].forEach(function (s) {
      pen.part(f, 'box', [s * 2.74, 1.9, 0], [0.08, 0.3, 12.4], CHROME, MT);
      [-1, 1].forEach(function (e) { pen.part(f, 'cyl', [s * 2.5, 1.0, e * 4.1], [2.1, 0.7, 2.1], BLACK, { rz: Math.PI / 2 }); pen.part(f, 'cyl', [s * 2.9, 1.0, e * 4.1], [1.1, 0.1, 1.1], CHROME, { rz: Math.PI / 2, m: 'metal' }); });
      pen.part(f, 'cyl', [s * 1.8, 1.8, 6.5], [1.1, 0.3, 1.1], '#fff4c8', { rx: Math.PI / 2, m: 'neon' }); pen.part(f, 'box', [s * 2.3, 2.6, -6.2], [0.5, 1.6, 1.4], c, MT);
    });
    pen.part(f, 'box', [0, 1.0, 6.6], [5.6, 0.5, 0.4], CHROME, MT);
  }
  reg('car', function (spec) {
    return { radius: 24, draw: function (pen, t) {
      var f = frame(spec.p, t * 0.35, 1);
      carBody(pen, f, spec.colour || RED);
      if (spec.bow) { pen.part(f, 'box', [0, 3.0, 2.0], [5.1, 0.1, 0.9], GOLD); [-1, 1].forEach(function (s) { pen.part(f, 'bowloop', [s * 1.0, 3.6, 2.0], [2.2, 1.4, 1.0], GOLD, { ry: s > 0 ? 0 : Math.PI }); }); }
      for (var i = 0; i < 7 && PP; i++) PP.twinkle(pen, R.point(f, [Math.sin(i * 2.3) * 2.8, 1.6 + (i % 3) * 0.8, Math.cos(i * 1.7) * 6]), t, i, '#ffffff', 0.4);
    } };
  });
  reg('onair', function (spec) {
    return { radius: 16, draw: function (pen, t) { [-1, 1].forEach(function (s) { pen.part(child(frame(spec.p, spec.yaw || 0, 1), [s * 7.4 + 8, 0, 0.2], 0, t * 5, 0), 'box', [0, 0, 0], [0.9, 1.0, 0.3], '#ff4a3a', N); }); } };
  });
  // ================================================== the rooms downstairs
  reg('staff', function (spec) {
    return { draw: function (pen, t) { (spec.at_xz || []).forEach(function (q, i) { man(pen, [q[0], spec.p[1], q[1]], q[2], idle(t, i), talk(t, i * 3, i % 2 ? 1 : -1), { hat: 'peaked', hatColour: MAGENTA, t: t }); }); } };
  });
  /* The great mobile over the foyer: hoops, 5s and toasters turning about
     each other, the way the 1970s thought everything should. */
  reg('mobile', function (spec) {
    var arms = [[0, 6.4, 1, ORANGE], [2.1, 5.0, -1.3, GOLD], [4.2, 6.0, 0.8, MAGENTA], [1.0, 3.4, -1.8, TEAL]];
    return { radius: 26, draw: function (pen, t) {
      var p = spec.p, f = frame(p, t * 0.16, 1);
      pen.rod([p[0], spec.top, p[2]], [p[0], p[1] - 4, p[2]], 0.2, CHROME, MT);
      [7.2, 5.6, 4.0].forEach(function (r, i) {
        var g = child(f, [0, 2.6 - i * 2.4, 0], Math.sin(t * 0.3 + i) * 0.3, t * (i % 2 ? -0.3 : 0.24), Math.cos(t * 0.23 + i) * 0.3);
        for (var k = 0; k < 14; k++) pen.part(child(g, [0, 0, 0], 0, k * TAU / 14, 0), 'box', [0, 0, r], [r * 0.46, 0.5, 0.24], [ORANGE, GOLD, CREAM][i]);
      });
      arms.forEach(function (a, i) {
        var g = child(f, [0, 1.6 - i * 1.7, 0], 0, a[0] + t * 0.22 * a[2], 0), h = child(g, [0, -1.6, a[1]], 0, t * a[2], 0);
        pen.part(g, 'box', [0, 0, a[1] / 2], [0.14, 0.14, a[1]], CHROME, MT); pen.part(g, 'box', [0, -0.8, a[1]], [0.08, 1.6, 0.08], CHROME, MT);
        if (i === 1) { pen.part(h, 'rbox', [0, -0.5, 0], [2.0, 1.3, 1.2], CHROME, MT); pen.part(h, 'box', [0, 0.3, 0.2], [1.2, 0.7, 0.16], '#c88a3e'); }
        else if (i === 2) pen.part(h, 'star', [0, -0.7, 0], [2.4, 2.4, 0.5], YELLOW, MT);
        else { pen.part(h, 'disc', [0, -0.8, 0], [2.6, 2.6, 0.5], a[3], { dec: 'gs_five' }); }
      });
    } };
  });
  reg('cake', function (spec) {
    return { radius: 20, draw: function (pen, t) {
      var u = cyc(t, 13), up = smooth(Math.min(u / 0.05, (0.42 - u) / 0.06)), p = spec.p, f = frame(p, 0, 1);
      pen.part(child(f, [0, 0.1, -2.0], -1.9 * up, 0, 0), 'cyl', [0, 0.12, 2.0], [4.4, 0.24, 4.4], '#f8a0c8');
      if (up > 0.02) man(pen, [p[0], p[1] - 5.4 + up * 3.4, p[2]], -Math.PI / 2, cheer(t, 2), { hat: 'paper', t: t });
      for (var i = 0; i < 6 && up > 0.5 && PP; i++) PP.twinkle(pen, [p[0] + Math.sin(i * 2 + t) * 2.6, p[1] + 2.4 + (i % 3), p[2] + Math.cos(i * 2 + t) * 2.6], t * 2, i, [PINK, YELLOW, AQUA][i % 3], 0.6);
    } };
  });
  reg('cooks', function (spec) {
    return { draw: function (pen, t) { (spec.at_xz || []).forEach(function (q, i) {
      var whisk = t * (i ? 9 : 6);
      var fr = man(pen, [q[0], spec.p[1], q[1]], q[2], { aimR: [-0.3 + Math.sin(whisk) * 0.18, 1.2, 1.5 + Math.cos(whisk) * 0.18], aimL: [0.5, 1.0, 1.5], nod: 0.25, hat: 'chef', hold: 'spoon', kit: ['apron'] });
      if (fr) pen.part(fr.trunk, 'hemi', [0, 0.95, 1.7], [1.5, 0.9, 1.5], CREAM, { rx: Math.PI });
    }); } };
  });
  /* Bake or break: they break.  Plates off the end of a shelf, one by one. */
  reg('plates', function (spec, ctx) {
    var last = -1;
    return { radius: 16, draw: function (pen, t) {
      var p = spec.p, k = Math.floor(t / 1.6), u = frac(t / 1.6);
      pen.part(frame(p, 0, 1), 'box', [0, 6.0, 0], [2.4, 0.3, 6.0], BROWN); pen.part(frame(p, 0, 1), 'box', [0, 3.0, 2.6], [0.4, 6.0, 0.4], BROWN); pen.part(frame(p, 0, 1), 'box', [0, 3.0, -2.6], [0.4, 6.0, 0.4], BROWN);
      for (var i = 0; i < 5; i++) pen.part(child(frame(p, 0, 1), [0, 6.2, -2.2 + i * 1.1 + Math.min(1, u * 2) * 1.1], 0, 0, 0), 'cyl', [0, 0.85, 0], [1.6, 0.12, 1.6], WHITE, { rx: Math.PI / 2 });
      var fall = u * 1.6, y = 6.8 - 12 * fall * fall;
      if (y > 0.2) pen.part(frame([p[0], p[1] + y, p[2] + 3.6 + fall], t * 5, 1), 'cyl', [0, 0, 0], [1.6, 0.12, 1.6], WHITE, { rx: 1 });
      else { if (last !== k) { last = k; if (ctx.sound) ctx.sound('gs_tick', p, 0.5); } for (var s = 0; s < 5; s++) pen.part(frame([p[0] + Math.sin(s * 2 + k) * fall * 1.6, p[1] + 0.2 + Math.max(0, Math.sin(fall * 6)) * 0.7, p[2] + 4 + Math.cos(s * 2 + k) * fall], s + t * 4, 1), 'box', [0, 0, 0], [0.5, 0.1, 0.4], WHITE); }
    } };
  });
  /* The weather over the tray does what the forecaster points at: sun, rain,
     snow and thunder, turn about. */
  var FORECAST = ['sun', 'rain', 'snow', 'storm'];
  function forecast(t) { return { now: FORECAST[Math.floor(t / 12) % 4], u: frac(t / 12) }; }
  reg('weather', function (spec, ctx) {
    var a = spec.zone_rect, top = spec.top, y = spec.p[1], boom = 0;
    return { radius: 30, draw: function (pen, t) {
      var w = forecast(t), W = a[1] - a[0], D = a[3] - a[2], fade = Math.min(1, Math.min(w.u, 1 - w.u) * 8), i;
      if (w.now === 'sun') {
        var s = frame([(a[0] + a[1]) / 2, top - 2.6, (a[2] + a[3]) / 2], t * 0.5, 1);
        pen.part(s, 'sph', [0, 0, 0], [3.6, 3.6, 3.6], '#ffe04a', N); for (i = 0; i < 10; i++) pen.part(child(s, [0, 0, 0], 0, i * TAU / 10, 0), 'box', [0, 0, 3.0 + Math.sin(t * 3 + i) * 0.2], [0.5, 0.5, 1.6], '#ff9a2a', N);
        pen.part(s, 'cone', [0, -5.0, 0], [13, 9, 13], '#ffe88a', neon(0.10 * fade));
        return;
      }
      for (i = 0; i < 5; i++) pen.part(frame([a[0] + W * (0.14 + 0.18 * i) + Math.sin(t * 0.3 + i) * 0.8, top - 1.2, a[2] + D * (0.2 + 0.62 * hash(i * 3))], 0, 1), 'sph', [0, 0, 0], [6.4, 2.6, 7.4], w.now === 'snow' ? '#f4f8ff' : (w.now === 'rain' ? '#c8d0e0' : '#6a6480'), { a: 0.92 });
      var n = w.now === 'snow' ? 90 : 110, cs = R.rgb(w.now === 'snow' ? '#ffffff' : '#bfe4ff'), wet = w.now !== 'snow';
      for (i = 0; i < n; i++) {
        var u = frac(hash(i * 7.3) + t * (wet ? 1.5 : 0.24) * (0.8 + hash(i) * 0.4)), x = a[0] + W * hash(i * 1.9) + (wet ? 0 : Math.sin(t + i) * 0.7), z = a[2] + D * hash(i * 4.1), py = top - 2 - u * (top - 2 - y);
        pen.r.pushRaw('box', x, py, z, wet ? 0 : t + i, 0, 0, wet ? 0.07 : 0.34, wet ? 1.7 : 0.34, wet ? 0.07 : 0.34, cs, wet ? 0.6 : 1, 0, 0, 0, null);
      }
      if (w.now === 'storm') {
        var beat = Math.floor(t / 2.7), flash = frac(t / 2.7);
        if (flash < 0.13) { var bx = a[0] + W * hash(beat), bz = a[2] + D * hash(beat + 9); pen.part(frame([bx, (top + y) / 2 - 1, bz], 0, 1), 'bolt', [0, 0, 0], [4.6, top - y - 2, 0.6], '#fff6b0', N); }
        if (beat !== boom) { boom = beat; if (ctx.sound) ctx.sound('gs_thunder', spec.p, 0.6); }
      }
    } };
  });
  reg('forecaster', function (spec) {
    return { draw: function (pen, t) {
      var w = forecast(t), wet = w.now === 'rain' || w.now === 'storm';
      man(pen, spec.p, -Math.PI / 2, idle(t, 4), talk(t, 2, 1), { ra: undefined, aimR: [-1.9, 1.9 + Math.sin(t * 0.8) * 0.6, 0.2], hat: w.now === 'sun' ? 'sunhat' : (w.now === 'snow' ? 'beanie' : null), kit: w.now === 'snow' ? ['scarf'] : [{ k: 'tie', c: ORANGE }], t: t });
      if (wet) { var f = frame(spec.p, 0, 1); pen.part(f, 'cone', [0, 8.4, 0], [6.4, 1.8, 6.4], RED); pen.part(f, 'cyl', [0.9, 5.6, 0.9], [0.14, 4.6, 0.14], '#4a2612'); }
    } };
  });
  reg('fan', function (spec) {
    var r = spec.r || 2.4;
    return { draw: function (pen, t) {
      var f = frame(spec.p, spec.yaw || 0, 1), g = child(f, [0, 0, 0.2], 0, 0, t * (spec.grille ? 5 : 11));
      for (var i = 0; i < 5; i++) pen.part(child(g, [0, 0, 0], 0, 0, i * TAU / 5), 'box', [0, r * 0.52, 0], [r * 0.5, r * 0.94, 0.12], '#c8d0dc', { ry: 0.5 });
      pen.part(f, 'cyl', [0, 0, 0.2], [r * 0.4, 0.5, r * 0.4], '#5a6470', { rx: Math.PI / 2 });
      if (spec.grille) for (i = 0; i < 12; i++) pen.part(child(f, [0, 0, 0.1], 0, 0, i * TAU / 12), 'box', [0, r * 1.02, 0], [r * 0.56, 0.36, 0.7], ORANGE);
    } };
  });
  reg('slam', function (spec, ctx) {
    var was = 0;
    return { draw: function (pen, t) {
      var u = cyc(t, 7), a = u < 0.55 ? 0 : (u < 0.8 ? smooth((u - 0.55) / 0.2) * 1.5 : Math.max(0, 1.5 - Math.pow((u - 0.8) / 0.07, 2) * 1.5));
      if (was > 0.1 && a <= 0.02 && ctx.sound) ctx.sound('gs_drum', spec.p, 0.4);
      was = a;
      var f = child(frame(spec.p, spec.yaw || 0, 1), [-spec.w / 2, 0, 0], 0, a, 0);
      pen.part(f, 'box', [spec.w / 2, spec.h / 2, 0], [spec.w - 0.1, spec.h - 0.1, 0.4], '#c8501e'); pen.part(f, 'box', [spec.w / 2, spec.h * 0.72, 0.22], [spec.w - 1.4, spec.h * 0.36, 0.06], ORANGE); pen.part(f, 'box', [spec.w / 2, spec.h * 0.26, 0.22], [spec.w - 1.4, spec.h * 0.36, 0.06], ORANGE);
      pen.part(f, 'sph', [spec.w - 0.6, spec.h * 0.48, 0.36], [0.5, 0.5, 0.5], GOLD, MT);
    } };
  });
  reg('reels', function (spec) {
    var s = spec.seed || 0;
    return { radius: 14, draw: function (pen, t) {
      var f = frame(spec.p, spec.yaw || 0, 1), go = Math.floor(t / 3 + s * 0.7) % 3 ? 3.4 : -7;
      [-1, 1].forEach(function (e) {
        var g = child(f, [e * spec.w / 2, 0, 0.1], 0, 0, t * go * (e > 0 ? 1.15 : 1));
        pen.part(g, 'cyl', [0, 0, 0], [spec.r * 2, 0.14, spec.r * 2], '#3a2a20', { rx: Math.PI / 2 });
        for (var k = 0; k < 3; k++) pen.part(child(g, [0, 0, 0.1], 0, 0, k * TAU / 3), 'box', [0, spec.r * 0.5, 0], [spec.r * 0.4, spec.r * 0.94, 0.08], CHROME, MT);
      });
    } };
  });
  /* Somebody walking on the spot in a tray of gravel, somebody making rain. */
  reg('foley', function (spec) {
    return { draw: function (pen, t) {
      var tr = spec.trays_xz, k = Math.floor(t / 9) % 3, q = tr[k];
      man(pen, [q[0], spec.y0, q[1]], Math.PI / 2, Q ? Q.walk(t * (3 + k * 2.4), 0.5) : {}, { hat: 'headset', bob: 0 });
      man(pen, [tr[0][0] + 9.6, spec.p[1], tr[2][1] + 3.0], Math.PI, { aimL: [0.5 + Math.sin(t * 12) * 0.16, 1.5, 1.5], aimR: [-0.5 - Math.sin(t * 12) * 0.16, 1.5, 1.5], nod: 0.1 }, { hat: 'headset' });
      [-1, 1].forEach(function (e) { pen.part(frame([tr[0][0] + 9.6 + e * (0.5 + Math.sin(t * 12) * 0.16), spec.p[1] + 3.6, tr[2][1] + 1.4], 0, 1), 'hemi', [0, 0, 0], [0.9, 0.6, 0.9], '#7a4a24', { rz: e * Math.PI / 2 }); });
    } };
  });
  reg('windmill', function (spec) {
    return { draw: function (pen, t) {
      var f = frame([spec.p[0] - 1.6, spec.p[1] + 3.2, spec.p[2]], 0, 1), g = child(f, [0, 0, 0], t * 3 * (0.6 + 0.4 * Math.sin(t * 0.7)), 0, 0);
      for (var i = 0; i < 10; i++) pen.part(child(g, [0, 0, 0], i * TAU / 10, 0, 0), 'box', [0, 1.5, 0], [3.0, 0.3, 0.7], '#c89a5a');
      pen.part(g, 'cyl', [0, 0, 0], [0.4, 4.4, 0.4], BROWN, { rz: Math.PI / 2 });
      man(pen, [spec.p[0] + 2.6, spec.p[1], spec.p[2]], -Math.PI / 2, { ra: -1.3 + Math.sin(t * 3) * 0.4, rx: 0.1, lean: 0.12 });
    } };
  });
  /* The canteen's best customers, in whatever they had on. */
  reg('diners', function (spec) {
    var HAT = ['eva', 'crown', 'horns', null, 'wizard', 'cowboy', 'fire', null, 'tiara', 'witch', 'bobby', 'eva', null, 'tophat', 'crown', 'cowboy', 'horns', 'chef'];
    return { radius: 40, draw: function (pen, t) {
      (spec.seats_xz || []).forEach(function (q, i) {
        if (hash(i * 2.7) < 0.24) return;
        var u = cyc(t, 3.4, hash(i)), lift = smooth(u < 0.5 ? u * 3 : (1 - u) * 3), o = i % 5 === 3;
        var fr = man(pen, [q[0], spec.p[1], q[1]], q[2], sit(1.9), o ? talk(t, i, 1) : { aimR: [-0.35, lerp(0.7, 2.3, lift), lerp(1.7, 1.0, lift)], aimL: [0.6, 0.7, 1.6], nod: lift * 0.2 }, { hat: HAT[i % HAT.length], hold: o ? null : 'fork', t: t, wear: i % 6 === 1 ? [{ k: 'cape', c: RED }] : null });
        if (fr && i % HAT.length === 7) gorilla(pen, fr);                 // (one of them has kept the feet on)
      });
    } };
  });
  function gorilla(pen, fr) {
    var B = Q.body();
    pen.part(fr.trunk, 'box', [0, B.torso[0].y - 0.2, 0], [2.5, 2.1, 1.5], '#4a3a4a', { dec: 'fur', dw: 1 });
    pen.part(fr.trunk, 'box', [0, B.torso[0].y - 0.2, 0.78], [1.5, 1.4, 0.06], '#8a7a8a');
    for (var s in fr.arm) pen.part(fr.arm[s], 'box', [0, -0.9, 0], [1.1, 1.7, 1.2], '#4a3a4a', { dec: 'fur', dw: 1 });
  }
  reg('trays', function (spec) {
    return { radius: 20, draw: function (pen, t) {
      for (var i = 0; i < 8; i++) {
        var u = frac(t / 26 + i / 8), z = spec.p[2] - spec.w / 2 + u * spec.w, f = frame([spec.p[0], spec.p[1], z], Math.PI / 2, 1), e = Math.min(u, 1 - u) * 20;
        if (e < 0.3) continue;
        pen.part(f, 'box', [0, 0.06, 0], [2.0, 0.12, 1.5], [ORANGE, TEAL, MAGENTA][i % 3]); pen.part(f, 'cyl', [-0.35, 0.2, 0], [1.0, 0.14, 1.0], WHITE); pen.part(f, 'cyl', [-0.35, 0.3, 0], [0.7, 0.1, 0.7], '#d8641e');
        pen.part(f, 'cyl', [0.6, 0.36, 0.2], [0.44, 0.5, 0.44], i % 2 ? '#8a5228' : '#ffb43a');
      }
    } };
  });
  reg('clock', function (spec) {
    return { radius: 14, draw: function (pen, t) {
      var f = frame(spec.p, spec.yaw || 0, 1), r = spec.r;
      for (var i = 0; i < 12; i++) pen.part(child(f, [0, 0, 0.05], 0, 0, i * TAU / 12), 'box', [0, r * 0.84, 0], [0.12, 0.3, 0.04], BLACK);
      // (it is always one o'clock here; the second hand has not been told)
      pen.part(child(f, [0, 0, 0.1], 0, 0, -TAU / 12), 'box', [0, r * 0.26, 0], [0.2, r * 0.6, 0.05], BLACK); pen.part(child(f, [0, 0, 0.14], 0, 0, 0), 'box', [0, r * 0.38, 0], [0.14, r * 0.84, 0.05], BLACK);
      pen.part(child(f, [0, 0, 0.2], 0, 0, -Math.floor(t) * TAU / 60), 'box', [0, r * 0.36, 0], [0.07, r, 0.04], RED);
    } };
  });
  reg('beans', function (spec) {
    var r = spec.r;
    return { radius: 16, draw: function (pen, t) {
      var p = spec.p, f = frame(p, t * 0.7, 1), i;
      for (i = 0; i < 14; i++) { var a = i * 2.4, d = r * 0.86 * Math.sqrt(hash(i)), b = Math.sin(t * 2.4 + i * 1.7); pen.part(f, 'sph', [Math.sin(a) * d, b * 0.12, Math.cos(a) * d], [0.8, 0.5, 0.6], i % 2 ? '#e8802a' : '#c85a1a'); }
      for (i = 0; i < 4; i++) { var u = cyc(t, 1.7, i * 0.27), s = u * 0.9; pen.part(frame([p[0] + Math.sin(i * 3 + Math.floor(t / 1.7 + i * 0.27)) * r * 0.6, p[1] + 0.1, p[2] + Math.cos(i * 5 + Math.floor(t / 1.7 + i * 0.27)) * r * 0.6], 0, 1), 'hemi', [0, 0.1, 0], [s, s, s], '#f0943a'); }
      var A = t * 0.7, tip = [p[0] + Math.sin(A) * 2.0, p[1] - 0.4, p[2] + Math.cos(A) * 2.0];
      pen.rod(tip, [p[0] - 5.4, p[1] + 4.4, p[2]], 0.34, '#8a5a30');
      man(pen, [p[0] - 5.8, p[1] - 3.9, p[2]], Math.PI / 2, { aimL: [0.5 + Math.sin(A) * 0.3, 1.9, 1.5], aimR: [-0.5 + Math.sin(A) * 0.3, 1.9, 1.5], lean: 0.1, hat: 'toque', kit: ['apron'] });
      for (i = 0; i < 5 && PP; i++) PP.puff(pen, [p[0] + Math.sin(i * 2) * 2, p[1] + 0.6 + frac(t / 4 + i / 5) * 5, p[2] + Math.cos(i * 3) * 2], frac(t / 4 + i / 5), 2.6, '#ffffff', 0.3);
    } };
  });
  /* The very small city: its traffic, its train, and what has come for it. */
  reg('city', function (spec) {
    var L4 = spec.lanes_xz, lanes = [[L4[0][0], L4[0][1], L4[1][0], L4[1][1]], [L4[2][0], L4[2][1], L4[3][0], L4[3][1]]], loop = spec.loop_xz, cc = [RED, YELLOW, '#58a8e8', WHITE, LIME, ORANGE, PINK];
    return { radius: 60, draw: function (pen, t) {
      lanes.forEach(function (q, li) {
        for (var i = 0; i < 9; i++) {
          var u = frac(t * 0.028 + i / 9 + li * 0.05), x = lerp(q[0], q[2], u), y = spec.p[1] + 0.05, f;
          f = frame([x, y, q[1]], q[2] > q[0] ? Math.PI / 2 : -Math.PI / 2, i % 4 === 3 ? 1.5 : 1.15);
          pen.part(f, 'box', [0, 0.42, 0], [0.8, 0.44, 1.7], cc[(i + li * 3) % 7]); pen.part(f, 'box', [0, 0.78, -0.1], [0.7, 0.36, i % 4 === 3 ? 1.5 : 0.9], i % 4 === 3 ? cc[(i + li * 3) % 7] : '#2a3444');
          pen.part(f, 'box', [0, 0.42, 0.87], [0.7, 0.16, 0.04], '#fff4c8', N); pen.part(f, 'box', [0, 0.42, -0.87], [0.7, 0.14, 0.04], '#ff4a3a', N);
        }
      });
      // the train, round its block
      var L = [], tot = 0, i, k;
      for (i = 0; i < loop.length; i++) { var a = loop[i], b = loop[(i + 1) % loop.length], d = Math.hypot(b[0] - a[0], b[1] - a[1]); L.push([a, b, d]); tot += d; }
      for (k = 0; k < 6; k++) {
        var s = (t * 5 + 300 - k * 2.3) % tot, g = 0; while (s > L[g][2]) { s -= L[g][2]; g++; }
        var A = L[g][0], B = L[g][1], v = s / L[g][2], ff = frame([lerp(A[0], B[0], v), spec.p[1] + 0.3, lerp(A[1], B[1], v)], Math.atan2(B[0] - A[0], B[1] - A[1]), 1);
        pen.part(ff, 'box', [0, 0.7, 0], [0.9, 1.0, 2.0], k ? CREAM : RED); pen.part(ff, 'box', [0, 0.84, 0], [0.94, 0.3, 1.5], '#ffe08a', N); pen.part(ff, 'box', [0, 0.16, 0], [0.8, 0.24, 1.8], BLACK);
      }
    } };
  });
  reg('monster', function (spec, ctx) {
    var a = spec.rail_xz[0], b = spec.rail_xz[1], zap = 0;
    return { radius: 50, draw: function (pen, t) {
      var u = 0.5 + 0.5 * Math.sin(t * 0.13), x = lerp(a[0], b[0], u), y = spec.p[1] + Math.sin(t * 0.9) * 0.6, z = a[1] + Math.sin(t * 0.37) * 1.4, f = child(frame([x, y + 2.0, z], Math.sin(t * 0.21) * 0.5 - 1.2, 1), [0, 0, 0], Math.sin(t * 0.8) * 0.07, 0, Math.sin(t * 0.6) * 0.09), i;
      pen.part(f, 'rbox', [0, 0, 0], [7.4, 4.0, 4.0], '#e8eef4', MT); pen.part(f, 'box', [0, -2.1, 0], [7.0, 0.5, 3.6], BLACK); pen.part(f, 'box', [0, 2.0, -0.8], [5.0, 0.2, 0.7], BLACK); pen.part(f, 'box', [0, 2.0, 0.8], [5.0, 0.2, 0.7], BLACK);
      var pop = Math.max(0, Math.sin(t * 1.1)) * 1.6;
      pen.part(f, 'box', [0, 2.0 + pop, -0.8], [4.2, 2.2, 0.5], '#c88a3e'); pen.part(f, 'box', [0, 1.8 + Math.max(0, Math.sin(t * 1.1 + 2)) * 1.6, 0.8], [4.2, 2.2, 0.5], '#d89c50');
      [-1.5, 1.5].forEach(function (e) { pen.part(f, 'cyl', [e, 0.5, 2.02], [1.5, 0.2, 1.5], '#1a1a20', { rx: Math.PI / 2 }); pen.part(f, 'cyl', [e + Math.sin(t) * 0.2, 0.5, 2.14], [0.8, 0.14, 0.8], '#ff3a2a', { rx: Math.PI / 2, m: 'neon' }); });
      for (i = 0; i < 7; i++) pen.part(f, 'cone', [-1.8 + i * 0.6, -0.9, 2.06], [0.5, 0.7, 0.2], WHITE, { rx: Math.PI });
      for (i = 0; i < 6; i++) pen.part(f, 'sph', [-3 + i * 1.2, -2.2, 1.9], [0.5, 0.4, 0.4], Math.floor(t * 6 + i) % 3 ? '#4affb0' : '#ffe04a', N);
      [[-3, -1.4], [3, -1.4], [-3, 1.4], [3, 1.4]].forEach(function (q) { var p = R.point(f, [q[0], 2.0, q[1]]); pen.rod(p, [p[0] + (x - p[0]) * 0.3, spec.top - 0.6, p[2]], 0.05, '#c8ccd4'); });
      if (cyc(t, 6) < 0.34) {                                   // the ray: a torch with a green sweet wrapper on it
        var hit = [x + Math.sin(t * 1.3) * 7, spec.p[1] - 9.2, z + Math.cos(t * 1.7) * 8], eye = R.point(f, [0, 0.4, 2.2]);
        pen.rod(hit, eye, 3.6, '#5aff8a', neon(0.3), 'cone'); pen.r.pushRaw('cyl', hit[0], hit[1] + 0.1, hit[2], 0, 0, 0, 3.8, 0.06, 3.8, R.rgb('#8affb0'), 0.5, 0, 2, 0, null);
        var k = Math.floor(t / 6); if (k !== zap) { zap = k; if (ctx.sound) ctx.sound('gs_pop', spec.p, 0.4); }
      }
      man(pen, [a[0] - 34, spec.p[1] - 9.4, a[1] + 7], 1.3, idle(t, 5), { ra: -2.5 + Math.sin(t * 3) * 0.2, rx: 0.3, hat: 'beret', holdL: 'clipboard', aimL: [0.6, 1.4, 1.4] });
    } };
  });
  reg('answers', function (spec) {
    return { radius: 26, draw: function (pen, t) {
      var f = frame(spec.p, spec.yaw || 0, 1), nx = 26, ny = 5, mode = Math.floor(t / 5) % 4, words = ['MAYBE', 'ASK 9', 'YES?', 'NO.'];
      if (pen.near === false) return;
      for (var i = 0; i < nx; i++) for (var j = 0; j < ny; j++) {
        var on = mode === 3 ? (i + Math.floor(t * 9)) % 7 < 2 : hash(Math.floor(t * 3 + i * 0.13) * 7 + i * 3.1 + j * 17) > 0.6;
        if (on) pen.part(f, 'box', [(i - (nx - 1) / 2) * spec.w / nx, (j - 2) * spec.h / ny, 0.02], [0.62, 0.62, 0.06], ['#ff9a2a', '#ffe04a', '#ff5a3a', '#4ae0c8'][(i * 3 + j + mode) % 4], N);
      }
      pen.part(f, 'box', [0, -spec.h * 0.78, 0.1], [7.6, 1.4, 0.1], '#ffe8b0', { m: 'neon', dec: 't~' + words[mode] + '~#2a1408~#ffb43a~5.4' });
    } };
  });
  reg('operator', function (spec) { return { draw: function (pen, t) { man(pen, spec.p, 0, idle(t, 8), { aimL: [0.5 + Math.sin(t * 3) * 0.3, 1.2, 1.5], aimR: [-0.6 + Math.cos(t * 2.3) * 0.3, 1.2 + Math.max(0, Math.sin(t * 5)) * 0.2, 1.5], nod: 0.15, wear: ['specs'], kit: [{ k: 'tie', c: TEAL }] }); } }; });
  reg('cards', function (spec) {
    return { radius: 16, draw: function (pen, t) { for (var i = 0; i < 12; i++) { var u = frac(t / 3 + i / 12), d = 0.6 + u * 5, y = Math.sin(u * Math.PI) * 1.6 - u * 1.8; pen.part(frame([spec.p[0] + d, spec.p[1] + y, spec.p[2] + Math.sin(i * 4) * u * 2.4], i + t * 3, 1), 'box', [0, 0, 0], [0.9, 0.04, 0.5], i % 3 ? '#f8ecc8' : '#ffd0a0', { rx: u * 5 }); } } };
  });
  reg('puppets', function (spec) {
    return { radius: 20, draw: function (pen, t) {
      var f = frame(spec.p, spec.yaw || 0, 1), up = function (k) { return smooth(Math.min(1, 2.4 * Math.max(0, Math.sin(t * 0.5 + k)))); };
      var talkA = Math.sin(t * 0.5) > 0 ? Math.abs(Math.sin(t * 7)) * 0.4 : 0, talkB = Math.sin(t * 0.5 + 2) > 0 ? Math.abs(Math.sin(t * 8)) * 0.5 : 0;
      var g = child(f, [-2.2, -3.4 + up(0) * 3.4, 0], 0, 0.3 + Math.sin(t * 1.3) * 0.3, Math.sin(t * 5) * 0.08);          // Mister Corners: a dog, all corners
      pen.part(g, 'box', [0, 0.4, 0], [1.7, 1.8, 1.1], '#8a5a34', { dec: 'fur', dw: 1 }); pen.part(g, 'box', [0, 2.0, 0.1], [1.8, 1.5, 1.4], '#a06a3e', { dec: 'fur', dw: 1 }); pen.part(g, 'box', [0, 1.8, 1.0], [1.0, 0.6, 0.7], '#c89a6a');
      pen.part(g, 'box', [0, 1.4 - talkA * 0.6, 0.95], [0.9, 0.24, 0.6], '#8a4a2a'); pen.part(g, 'box', [0, 2.1, 1.38], [0.4, 0.3, 0.14], BLACK); [-1, 1].forEach(function (s) { pen.part(g, 'box', [s * 1.05, 1.9, 0], [0.36, 1.3, 0.8], '#6a3e20'); pen.part(g, 'box', [s * 0.45, 2.45, 0.82], [0.26, 0.3, 0.06], BLACK); });
      pen.part(g, 'box', [0, 1.2, 0.1], [1.5, 0.3, 1.2], RED);
      g = child(f, [2.4, -3.4 + up(2) * 3.4, 0], 0, -0.4 + Math.sin(t * 1.1) * 0.3, 0);                                     // and Snap, who is not to be trusted with sausages
      pen.part(g, 'box', [0, 0.4, 0], [1.4, 1.8, 1.0], '#4aa83c'); pen.part(g, 'box', [0, 1.8, 0], [1.4, 1.0, 1.2], '#58be44');
      pen.part(child(g, [0, 2.0, 0.4], -talkB, 0, 0), 'box', [0, 0.1, 1.0], [1.2, 0.4, 2.0], '#58be44'); pen.part(g, 'box', [0, 1.6, 1.3], [1.2, 0.34, 2.0], '#3a8a30');
      for (var i = 0; i < 5; i++) pen.part(g, 'box', [0, 1.84, 0.7 + i * 0.36], [1.0, 0.14, 0.12], WHITE); [-1, 1].forEach(function (s) { pen.part(g, 'box', [s * 0.4, 2.5, 0.2], [0.4, 0.44, 0.4], '#ffe04a'); pen.part(g, 'box', [s * 0.4, 2.5, 0.42], [0.14, 0.3, 0.06], BLACK); });
    } };
  });
  // ======================================== the dock, the Works, the warehouse
  /* What turns the Wheel: a donkey after a carrot, a belt, five cogs, an
     axle through the wall.  When the Wheel is spun, the donkey runs. */
  reg('works', function (spec, ctx) {
    var hub = spec.hub_p, dp = spec.donkey_p, step = 0, pace = 0.5, brayed = false;
    return {
      radius: 50,
      event: function (kind, msg) { if (kind === 'pp_tw' && msg.phase === 'warn' && ctx.sound) ctx.sound('gs_bray', dp, 1); },
      update: function (dt) { var w = wheelOf(ctx), want = w && w.phase === 'warn' ? 3.4 : 0.55; pace += (want - pace) * Math.min(1, dt * 2.5); step += dt * pace * 4.2; },
      draw: function (pen, t) {
        var f = frame(dp, Math.PI / 2, 1.12), run = pace > 1.5, i;
        var b = beast(pen, f, step, { c: '#8a8498', d: '#4a4458', belly: '#e0dcd8', ear: 1.3, earOut: run ? 0.9 : 0.25, neck: run ? 0.5 : 0.25, nod: Math.sin(step) * 0.05, swing: run ? 0.95 : 0.5, coat: 'fur' });
        pen.part(b.back, 'box', [0, 0.02, -0.1], [1.4, 0.16, 1.3], RED); pen.part(b.back, 'box', [0, 0.12, -0.1], [1.5, 0.06, 0.4], GOLD);
        // the carrot on its stick, always the same way off
        var top = [dp[0] + 5.2, dp[1] + 5.2 + Math.sin(step * 0.5) * 0.12, dp[2]];
        pen.rod([dp[0] - 0.4, dp[1] + 5.6, dp[2] - 0.0], top, 0.14, '#c89a5a'); pen.rod(top, [top[0], top[1] - 1.5, top[2]], 0.05, WHITE);
        pen.part(frame([top[0], top[1] - 2.0, top[2]], t, 1), 'cone', [0, 0, 0], [0.5, 1.2, 0.5], '#ff8a2a', { rx: Math.PI }); pen.part(frame([top[0], top[1] - 1.3, top[2]], t, 1), 'box', [0, 0, 0], [0.3, 0.5, 0.3], '#58b845');
        // slats of the treadmill going by
        for (i = 0; i < 9; i++) { var u = frac(-step * 0.09 + i / 9); pen.part(frame([dp[0] - 4.6 + u * 9.2, dp[1] - 0.02, dp[2]], 0, 1), 'box', [0, 0, 0], [0.5, 0.06, 3.3], '#6a5a70'); }
        // the cogs, each meshed with the next, up to the axle
        var g = [[7.2, dp[1] + 1.2, 2.2, ORANGE], [7.2, dp[1] + 5.6, 2.4, GOLD], [7.2, dp[1] + 10.4, 2.6, TEAL], [7.2, dp[1] + 15.4, 2.6, MAGENTA], [2.6, 20.8 + 0.2, 3.0, GOLD]], a = step * 0.28, z = hub[2] - 0.7, X = hub[0];
        g.forEach(function (q, k) {
          var c = child(frame([X + q[0], q[1], z - (k % 2) * 0.25], Math.PI, 1), [0, 0, 0], 0, 0, a * (k % 2 ? -1 : 1) * 2.2 / q[2]);
          pen.part(c, 'cog', [0, 0, 0], [q[2] * 2.3, q[2] * 2.3, 0.8], q[3], MT); pen.part(c, 'cyl', [0, 0, 0.4], [q[2] * 0.7, 0.5, q[2] * 0.7], BROWN, { rx: Math.PI / 2 });
          for (var s = 0; s < 4; s++) pen.part(child(c, [0, 0, 0.44], 0, 0, s * TAU / 4), 'cyl', [0, q[2] * 0.66, 0], [q[2] * 0.4, 0.14, q[2] * 0.4], '#2a2030', { rx: Math.PI / 2 });
        });
        var w = child(frame([X, hub[1], z + 0.1], Math.PI, 1), [0, 0, 0], 0, 0, -a * 0.5);
        pen.part(w, 'cog', [0, 0, 0], [11.4, 11.4, 1.0], '#d8481c', MT); pen.part(w, 'star', [0, 0, 0.7], [6.4, 6.4, 0.4], YELLOW); pen.part(w, 'cyl', [0, 0, 0.9], [2.0, 0.8, 2.0], CHROME, { rx: Math.PI / 2, m: 'metal' });
        // the belt from the treadmill to the first cog
        for (i = -1; i <= 1; i += 2) pen.rod([X - 1.6, dp[1] - 0.4 + i * 0.7, dp[2] + 2.2], [X + 7.2, dp[1] + 1.2 + i * 1.7, z], 0.24, '#4a2a1a');
        if (run && PP) for (i = 0; i < 5; i++) PP.puff(pen, [dp[0] - 2 - i * 0.5, dp[1] + 0.3 + frac(t * 2 + i / 5) * 1.2, dp[2] + Math.sin(i * 3)], frac(t * 2 + i / 5), 1.6, '#e8dcc8', 0.6);
      }
    };
  });
  reg('earth', function (spec) {
    var land = [];
    for (var i = 0; i < 16; i++) { var a = hash(i) * TAU, e = (hash(i + 30) - 0.5) * 2.2; land.push([Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e), 0.6 + hash(i + 60)]); }
    return { radius: 20, draw: function (pen, t) {
      var p = spec.p, f = frame([p[0], p[1] + Math.sin(t * 0.7) * 0.3, p[2]], t * 0.14, 1), r = 3.9;
      pen.part(f, 'sph', [0, 0, 0], [8, 8, 8], '#2a7ad8', N);
      land.forEach(function (q, i) { pen.part(f, 'sph', [q[0] * r, q[1] * r, q[2] * r], [2.6 * q[3], 2.2 * q[3], 2.6 * q[3]], i % 5 === 4 ? '#ffffff' : '#4ac84a', N); });
      pen.rod([p[0], p[1] + 4, p[2]], [p[0], spec.top, p[2]], 0.1, '#c8ccd4');
    } };
  });
  /* Two men on the moon, on wires; and somebody sweeping it. */
  reg('moonmen', function (spec) {
    return { radius: 40, draw: function (pen, t) {
      (spec.hop_xz || []).forEach(function (q, i) {
        var u = cyc(t, 3.6, i * 0.5), h = Math.sin(u * Math.PI) * 3.0, dx = Math.sin(t * 0.21 + i * 2) * 4, p = [q[0] + dx, spec.p[1] + h, q[1] + Math.cos(t * 0.17 + i) * 2];
        var fr = man(pen, p, Math.cos(t * 0.21 + i * 2) > 0 ? 1.57 : -1.57, { la: -1.0 - h * 0.2, ra: -0.8 - h * 0.25, ll: -0.5 * h / 3, rl: 0.4 * h / 3, lk: 0.6 * h / 3, rk: 0.5, hat: 'eva', wear: [{ k: 'airtank', c: WHITE }], lean: 0.12 });
        if (fr) { var B = Q.body(); pen.part(fr.trunk, 'rbox', [0, B.torso[0].y - 0.3, 0], [2.24, 2.2, 1.34], '#f2f2ee'); }
        pen.rod([p[0], p[1] + 5.6, p[2]], [p[0], 38, p[2]], 0.05, '#c8ccd4');
      });
      var s = spec.sweeper_p, w = Math.sin(t * 2.6);
      man(pen, [s[0] + Math.sin(t * 0.2) * 1.6, s[1], s[2]], -0.6, { aimL: [0.3 + w * 0.3, 1.4, 1.5], aimR: [-0.3 + w * 0.3, 0.8, 1.6], lean: 0.18, hat: 'flatcap' });
      pen.rod([s[0] - 1.6 + w * 0.9 + Math.sin(t * 0.2) * 1.6, s[1] + 0.2, s[2] + 2.4], [s[0] - 0.4 + Math.sin(t * 0.2) * 1.6, s[1] + 4.2, s[2] + 0.8], 0.16, '#c89a5a');
      pen.part(frame([s[0] - 1.6 + w * 0.9 + Math.sin(t * 0.2) * 1.6, s[1] + 0.3, s[2] + 2.4], 0.5, 1), 'box', [0, 0, 0], [1.6, 0.6, 0.5], '#e8c84a', { dec: 'straw' });
    } };
  });
  reg('ripples', function (spec) {
    var a = spec.area_rect, nx = Math.max(3, Math.round((a[1] - a[0]) / 3.4)), nz = Math.max(2, Math.round((a[3] - a[2]) / 3.4)), c = R.rgb(spec.colour);
    return { radius: 40, draw: function (pen, t) {
      if (!pen.near) return;
      var w = (a[1] - a[0]) / nx, d = (a[3] - a[2]) / nz, y = spec.p[1];
      for (var i = 0; i < nx; i++) for (var j = 0; j < nz; j++) {
        var h = Math.sin(t * 1.6 + i * 0.9 + j * 1.4) * (spec.soft ? 0.03 : 0.09);
        pen.r.pushRaw('box', a[0] + (i + 0.5) * w, y + h, a[2] + (j + 0.5) * d, 0, 0, 0, w - 0.02, 0.05, d - 0.02, c, spec.soft ? 0.4 : 0.72, 0, 3, 0, null);
        if ((i * 7 + j * 3) % 5 === 0) pen.r.pushRaw('box', a[0] + (i + 0.5) * w + Math.sin(t + i) * 0.6, y + h + 0.05, a[2] + (j + 0.5) * d, 0, 0, 0, w * 0.5, 0.03, 0.16, [1, 1, 1], 0.7, 0, 0, 0, null);
      }
    } };
  });
  reg('portcullis', function (spec) {
    return { radius: 20, draw: function (pen, t) {
      var u = cyc(t, 26), down = u < 0.6 ? 0 : (u < 0.68 ? smooth((u - 0.6) / 0.08) * 0.42 : (u < 0.74 ? 0.42 - (u - 0.68) * 1.2 : 0.35 * (1 - smooth((u - 0.74) / 0.2)))), y = spec.h - down * spec.h, f = frame([spec.p[0], spec.p[1] + y, spec.p[2] - 0.4], 0, 1);
      for (var i = 0; i < 5; i++) { pen.part(f, 'box', [(i - 2) * spec.w / 5.2, spec.h * 0.28, 0], [0.4, spec.h * 0.6, 0.4], '#5a4a6a'); pen.part(f, 'cone', [(i - 2) * spec.w / 5.2, -0.4, 0], [0.5, 0.9, 0.5], '#8a7a9a', { rx: Math.PI }); }
      for (i = 0; i < 3; i++) pen.part(f, 'box', [0, 0.6 + i * 2.0, 0], [spec.w - 0.2, 0.36, 0.5], '#5a4a6a');
    } };
  });
  /* The dragon of Castle Badset: canvas, two pairs of feet, a smoke pot. */
  reg('dragon', function (spec) {
    return { radius: 24, draw: function (pen, t) {
      var sway = Math.sin(t * 0.8) * 0.12, f = frame([spec.p[0] + Math.sin(t * 0.4) * 1.6, spec.p[1], spec.p[2]], spec.yaw + sway, 1), g = '#4ab858', d = '#2e8a48', i;
      [2.6, -2.6].forEach(function (z, k) {                              // the front and the back, not quite in step
        [-0.55, 0.55].forEach(function (x, s) { var a = Math.sin(t * 2.4 + s * Math.PI + k * 0.7) * 0.4, l = child(f, [x, 2.0, z], a, 0, 0); pen.part(l, 'box', [0, -0.95, 0], [0.9, 1.9, 0.9], '#3a3d42'); pen.part(l, 'box', [0, -1.86, 0.14], [1.0, 0.26, 1.3], '#3a3d42'); });
      });
      for (i = 0; i < 5; i++) { var y = 3.4 + Math.sin(t * 2.4 + i) * 0.1; pen.part(f, 'box', [0, y, 3.4 - i * 1.7], [3.0 - Math.abs(i - 2) * 0.24, 2.6 - Math.abs(i - 2) * 0.2, 1.8], i % 2 ? g : '#5ac868', { dec: 'sp_scales', dw: 1 }); pen.part(f, 'wedge', [0, y + 1.7, 3.4 - i * 1.7], [0.3, 1.0, 1.2], ORANGE); }
      var nk = child(f, [0, 4.4, 4.2], -0.5 + Math.sin(t * 0.9) * 0.14, Math.sin(t * 0.6) * 0.35, 0); pen.part(nk, 'box', [0, 1.0, 0.2], [1.4, 2.6, 1.4], g);
      var h = child(nk, [0, 2.3, 0.4], 0.6, 0, 0), jaw = Math.max(0, Math.sin(t * 1.3)) * 0.4;
      pen.part(h, 'box', [0, 0.4, 0.8], [2.0, 1.2, 2.6], g); pen.part(child(h, [0, -0.2, -0.2], jaw, 0, 0), 'box', [0, -0.2, 1.1], [1.8, 0.5, 2.4], d);
      [-0.5, 0.5].forEach(function (x) { pen.part(h, 'box', [x, 1.1, 0.4], [0.5, 0.6, 0.5], YELLOW); pen.part(h, 'box', [x, 1.1, 0.68], [0.16, 0.4, 0.06], BLACK); pen.part(h, 'cone', [x * 1.5, 1.4, -0.4], [0.4, 1.3, 0.4], CREAM); pen.part(h, 'box', [x, 0.7, 2.14], [0.24, 0.2, 0.06], BLACK); });
      for (i = 0; i < 6; i++) pen.part(h, 'cone', [-0.7 + (i % 3) * 0.7, -0.2, 1.0 + Math.floor(i / 3) * 0.7], [0.26, 0.4, 0.26], WHITE, { rx: Math.PI });
      var prev = child(f, [0, 3.0, -4.4], 0, 0, 0); for (i = 0; i < 5; i++) { prev = child(prev, [0, i ? 0 : 0, i ? -1.3 : 0], 0.06, Math.sin(t * 1.2 - i * 0.6) * 0.3, 0); pen.part(prev, 'box', [0, 0, -0.6], [1.5 - i * 0.26, 1.3 - i * 0.22, 1.4], i % 2 ? g : '#5ac868'); } pen.part(prev, 'tri', [0, 0, -1.8], [1.4, 1.4, 0.3], ORANGE, { rx: -Math.PI / 2 });
      if (jaw > 0.1 && PP) for (i = 0; i < 6; i++) { var u = frac(t * 0.8 + i / 6), m = R.point(h, [0, -0.1, 2.4 + u * 5]); PP.puff(pen, m, u, 2.4, i % 3 ? '#f0f0f0' : '#ffb45a', 0.55); }
    } };
  });
  reg('torch', function (spec) { return { radius: 10, draw: function (pen, t) { if (PP) PP.flame(pen, spec.p, t, 1.3, spec.p[0]); } }; });
  /* A waterfall out of a hose: sheets of water, foam, and the noise of it. */
  reg('falls', function (spec) {
    var w = spec.w, d = spec.drop;
    return { radius: 30, draw: function (pen, t) {
      var f = frame(spec.p, 0, 1), i;
      for (i = 0; i < 7; i++) { var x = (i - 3) * w / 7; pen.part(f, 'box', [x, -d / 2, 0.16 + Math.sin(t * 3 + i) * 0.06], [w / 7 - 0.04, d, 0.12], i % 2 ? '#7ae0f4' : '#4ac8ec', { m: 'glass', a: 0.62 }); }
      for (i = 0; i < 26; i++) { var u = frac(t * 0.95 + hash(i)), y = -u * u * d; pen.r.pushRaw('box', spec.p[0] + (hash(i * 3) - 0.5) * w, spec.p[1] + y, spec.p[2] + 0.3, 0, 0, 0, 0.24, 1.3, 0.1, [1, 1, 1], 0.75, 0, 0, 0, null); }
      for (i = 0; i < 7 && PP; i++) { var k = frac(t * 0.8 + i / 7); PP.puff(pen, [spec.p[0] + (hash(i * 9) - 0.5) * w * 1.2, spec.p[1] - d + 0.4 + k * 1.4, spec.p[2] + 0.8 + k * 1.4], k, 2.4, '#ffffff', 0.55); }
      pen.part(f, 'cyl', [0, 0.5, -1.0], [0.9, 3.0, 0.9], '#e8702a', { rx: Math.PI / 2 });
    } };
  });
  reg('volcano', function (spec) {
    return { radius: 26, draw: function (pen, t) {
      var p = spec.p, i, big = cyc(t, 18) < 0.22, a = 0.7 + 0.3 * Math.sin(t * 5);
      pen.part(frame(p, 0, 1), 'cyl', [0, 0.1, 0], [3.2, 0.3, 3.2], a > 0.6 ? '#ff7a2a' : '#ffb43a', N);
      for (i = 0; i < 4; i++) { var u = frac(t * 0.11 + i / 4); pen.part(frame([p[0] - 2.4 - u * 0.6, p[1] - u * 11, p[2] + 2.3 + u * 0.5], 0, 1), 'box', [0, 0, 0], [0.9, 2.6, 0.5], i % 2 ? '#ff7a2a' : '#ffc23a', N); }
      if (PP) for (i = 0; i < 9; i++) { var k = frac(t / 5 + i / 9); PP.puff(pen, [p[0] + Math.sin(i * 2 + t * 0.3) * k * 2, p[1] + 1 + k * 11, p[2] + Math.cos(i * 3) * k * 2], k, big ? 5 : 3, big ? '#ffb48a' : '#e8dce8', 0.55); }
      if (big) for (i = 0; i < 12; i++) { var v = frac(t * 1.1 + i / 12), an = i * 2.4; pen.part(frame([p[0] + Math.sin(an) * v * 5, p[1] + 1 + v * 9 - v * v * 10, p[2] + Math.cos(an) * v * 5], t * 4 + i, 1), 'box', [0, 0, 0], [0.7, 0.7, 0.7], '#ff9a3a', N); }
    } };
  });
  reg('gorilla', function (spec) {
    return { radius: 16, draw: function (pen, t) {
      var fr = man(pen, spec.p, spec.yaw, sit(1.8), Q ? Q.sip(t, 5) : null, { hold: 'mug', propColour: WHITE, t: t });
      pen.part(frame(spec.p, spec.yaw, 1), 'box', [0, 0.9, -0.2], [2.4, 1.8, 2.0], '#c89a5a');
      if (fr) gorilla(pen, fr);
      var h = child(frame([spec.p[0] - 1.9, spec.p[1], spec.p[2] - 1.6], spec.yaw + 0.5, 1), [0, 0.95, 0], 0, 0, 0);          // the head, having a rest of its own
      pen.part(h, 'box', [0, 0, 0], [1.9, 1.9, 1.7], '#4a3a4a', { dec: 'fur', dw: 1 }); pen.part(h, 'box', [0, -0.3, 0.9], [1.3, 0.9, 0.4], '#8a7a8a'); pen.part(h, 'box', [0, 0.36, 0.9], [1.4, 0.3, 0.2], '#3a2a3a'); [-0.35, 0.35].forEach(function (x) { pen.part(h, 'box', [x, 0.12, 0.88], [0.24, 0.24, 0.1], '#ffe04a'); pen.part(h, 'box', [x, -0.2, 1.12], [0.2, 0.16, 0.05], BLACK); });
      if (PP) for (var i = 0; i < 3; i++) PP.puff(pen, [spec.p[0] - 3.4, spec.p[1] + 3.9 + frac(t / 3 + i / 3) * 1.6, spec.p[2] - 3.2], frac(t / 3 + i / 3), 0.9, WHITE, 0.4);
    } };
  });
  reg('parrots', function (spec) {
    if (!F) return null;
    var birds = [0, 1, 2].map(function (i) { return { A: F.bird('parrot', i + 4), S: F.state(spec.p, 0, i), i: i }; });
    return { radius: 30, blocks: true, draw: function (pen, t) {
      birds.forEach(function (b) {
        var a = t * 0.5 + b.i * 2.1, r = spec.r * (0.7 + 0.2 * Math.sin(t * 0.3 + b.i)), p = [spec.p[0] + Math.sin(a) * r, spec.p[1] + Math.sin(t * 0.7 + b.i * 2) * 2.4, spec.p[2] + Math.cos(a) * r * 0.8];
        F.place(b.A, b.S, p, t, 'fly', { yaw: a + Math.PI / 2 }); F.draw(pen, b.A, b.S, t, F.lod(pen, p));
      });
    } };
  });
  reg('croc', function (spec) {
    var a = spec.area_rect;
    return { radius: 24, blocks: true, draw: function (pen, t) {
      var u = Math.sin(t * 0.14), x = (a[0] + a[1]) / 2 + u * (a[1] - a[0]) * 0.24, z = (a[2] + a[3]) / 2 - 1.4 + Math.sin(t * 0.21) * 2, yaw = Math.cos(t * 0.14) > 0 ? 1.4 : -1.4, f = frame([x, spec.p[1], z], yaw, 1), snap = cyc(t, 9) < 0.08 ? 0.7 : 0.06, i;
      pen.part(f, 'box', [0, 0.0, 0], [1.9, 0.7, 4.6], '#3a8a3c', { dec: 'sp_scales', dw: 1 }); for (i = 0; i < 5; i++) pen.part(f, 'box', [0, 0.45, -2 + i * 0.9], [0.4, 0.3, 0.4], '#2a6a30');
      pen.part(child(f, [0, 0.1, 2.3], -snap, 0, 0), 'box', [0, 0.14, 1.3], [1.3, 0.4, 2.7], '#4a9a48'); pen.part(f, 'box', [0, -0.1, 3.6], [1.2, 0.3, 2.6], '#2e7a34'); for (i = 0; i < 6; i++) pen.part(f, 'box', [(i % 2 ? 0.5 : -0.5), 0.12, 2.8 + (i >> 1) * 0.8], [0.14, 0.24, 0.14], WHITE);
      [-0.45, 0.45].forEach(function (e) { pen.part(f, 'box', [e, 0.62, 2.1], [0.4, 0.5, 0.5], '#4a9a48'); pen.part(f, 'box', [e, 0.68, 2.37], [0.26, 0.26, 0.06], '#ffe04a'); pen.part(f, 'box', [e, 0.68, 2.41], [0.08, 0.24, 0.04], BLACK); });
      var prev = child(f, [0, 0, -2.2], 0, 0, 0); for (i = 0; i < 4; i++) { prev = child(prev, [0, 0, i ? -1.1 : 0], 0, Math.sin(t * 1.6 - i * 0.8) * 0.26, 0); pen.part(prev, 'box', [0, 0, -0.6], [1.4 - i * 0.3, 0.5, 1.2], '#3a8a3c'); }
    } };
  });
  reg('belt', function (spec) {
    var cols = [RED, TEAL, GOLD, PURPLE, PINK, LIME];
    return { radius: 26, draw: function (pen, t) { for (var i = 0; i < 9; i++) { var u = frac(t / 22 + i / 9), e = Math.min(u, 1 - u) * spec.w; if (e < 1.0) continue; var s = 1.3 + hash(i * 3) * 1.1, f = frame([spec.p[0] - spec.w / 2 + u * spec.w, spec.p[1], spec.p[2]], 0, 1); pen.part(f, 'box', [0, s / 2, 0], [s, s, s], cols[i % 6]); pen.part(f, 'box', [0, s / 2, 0], [0.3, s + 0.04, s + 0.04], WHITE); pen.part(f, 'box', [0, s + 0.16, 0], [0.8, 0.3, 0.4], WHITE); } } };
  });
  reg('piano', function (spec) {
    var a = spec.span_xz[0], b = spec.span_xz[1];
    return { radius: 34, draw: function (pen, t) {
      var u = 0.5 + 0.5 * Math.sin(t * 0.1), x = lerp(a[0], b[0], u), sw = Math.sin(t * 1.1) * 0.06, y = spec.p[1], f = child(frame([x, y, a[1]], 0, 1), [0, 0, 0], 0, 0, sw - Math.cos(t * 0.1) * 0.05), g = child(f, [0, -spec.drop, 0], 0, t * 0.12, 0);
      pen.part(frame([x, y + 0.6, a[1]], 0, 1), 'box', [0, 0, 0], [3.0, 1.2, 2.4], YELLOW);
      [[-2.4, -1.6], [2.4, -1.6], [-2.4, 1.8], [2.4, 1.8]].forEach(function (q) { pen.rod([x, y, a[1]], R.point(g, [q[0], 0, q[1]]), 0.12, '#c8ccd4'); });
      pen.part(g, 'box', [0, -0.7, 0], [6.4, 1.4, 5.4], '#22182c'); pen.part(g, 'box', [0, -0.8, 3.2], [6.2, 0.4, 1.2], '#22182c'); pen.part(g, 'box', [0, -0.55, 3.2], [5.6, 0.1, 1.0], WHITE); for (var i = 0; i < 10; i++) pen.part(g, 'box', [-2.4 + i * 0.54, -0.46, 3.0], [0.2, 0.14, 0.6], BLACK);
      [[-2.6, 2.2], [2.6, 2.2], [0, -2.2]].forEach(function (q) { pen.part(g, 'box', [q[0], -2.2, q[1]], [0.5, 1.8, 0.5], '#22182c'); }); pen.part(child(g, [-3.2, 0, 0], 0, 0, 0.6), 'box', [3.0, 0.1, 0], [6.0, 0.2, 5.2], '#3a2a48'); pen.part(g, 'box', [0, -1.0, 2.76], [5.0, 0.3, 0.06], GOLD, MT);
    } };
  });
  reg('forklift', function (spec) {
    var a = spec.route_path[0], b = spec.route_path[1];
    return { radius: 40, draw: function (pen, t) {
      var L = Math.abs(b[2] - a[2]), T = PP ? PP.tour([{ p: a, face: 0, dwell: 4 }, { p: b, face: Math.PI, dwell: 4 }], t, 6) : { p: a, yaw: 0, s: 0 }, f = frame(T.p, T.yaw, 1), up = T.moving ? 0.5 : 0.5 + 3 * smooth(Math.min(T.wait, T.left) / 1.6), i;
      pen.part(f, 'box', [0, 1.5, -0.6], [3.4, 1.9, 4.6], ORANGE); pen.part(f, 'box', [0, 2.8, -2.2], [3.4, 0.9, 1.4], ORANGE); [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 1.4, 4.6, -1.8], [0.24, 4.6, 0.24], BLACK); pen.part(f, 'box', [s * 1.4, 4.6, 1.2], [0.24, 4.6, 0.24], BLACK); pen.part(f, 'box', [s * 0.9, 4.0, 2.0], [0.3, 7.4, 0.3], '#5a6470'); pen.part(f, 'box', [s * 0.9, up, 3.6], [0.4, 0.2, 3.4], '#5a6470'); [-1.8, 1.0].forEach(function (z) { pen.part(child(f, [s * 1.6, 0.7, z], (T.s || 0) / 0.7, 0, 0), 'cyl', [0, 0, 0], [1.4, 0.6, 1.4], BLACK, { rz: Math.PI / 2 }); }); });
      pen.part(f, 'box', [0, 6.9, -0.3], [3.4, 0.24, 3.6], BLACK); pen.part(f, 'box', [0, 7.2, -1.4], [0.6, 0.5, 0.6], Math.floor(t * 3) % 2 ? '#ffb43a' : '#a8601a', N);
      man(pen, R.point(f, [0, 0.9, -0.8]), T.yaw, sit(1.4), { aimL: [0.4, 1.3, 1.5], aimR: [-0.4, 1.3, 1.5], hat: 'hardhat', kit: ['vest'] });
      pen.part(f, 'box', [0, up + 1.5, 3.9], [2.8, 2.8, 2.8], PURPLE, { dec: 'gs_question' }); pen.part(f, 'box', [0, up + 1.5, 3.9], [0.5, 2.86, 2.86], GOLD);
    } };
  });

  // =========================================================== upstairs
  reg('toast', function (spec) { return { radius: 20, draw: function (pen, t) { var u = cyc(t, 9), y = u < 0.12 ? Math.sin(u / 0.12 * Math.PI) * 2.0 : -0.4, f = frame(spec.p, 0, 1); [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 1.6, y + 0.2, 0], [2.4, 1.7, 0.5], s > 0 ? '#d89c50' : '#c88a3e'); }); } }; });
  reg('drinkers', function (spec) {
    var HAT = ['sunhat', 'bowler', null, 'beret', 'boater', null];
    return { radius: 60, draw: function (pen, t) {
      (spec.seats_xz || []).forEach(function (q, i) { man(pen, [q[0], spec.p[1], q[1]], q[2], sit(1.9), i % 3 === 1 ? talk(t, i, 1) : (Q ? Q.sip(t, i) : null), { hold: i % 3 === 1 ? null : ['flute', 'wine', 'cocktail'][i % 3], hat: HAT[i % 6], t: t }); });
      var b = spec.barman_p, w = t * 9; man(pen, [b[0] + Math.sin(t * 0.3) * 3, b[1], b[2]], 0, { aimR: [-0.6, 2.3 + Math.sin(w) * 0.3, 1.2], aimL: [0.3, 2.2 + Math.sin(w) * 0.3, 1.3], hold: 'shaker', wear: [{ k: 'bowtie', c: RED }, 'waistapron'] });
    } };
  });
  reg('fish', function (spec) {
    return { radius: 16, blocks: true, draw: function (pen, t) { var f = frame(spec.p, spec.yaw, 1); for (var i = 0; i < 9; i++) { var a = t * (0.4 + hash(i) * 0.4) + i * 2, x = Math.sin(a) * spec.w * 0.42, y = (hash(i * 5) - 0.5) * spec.h * 0.8 + Math.sin(t + i) * 0.14, z = (hash(i * 9) - 0.5) * 1.5, g = child(f, [x, y, z], 0, Math.cos(a) > 0 ? Math.PI / 2 : -Math.PI / 2, 0); pen.part(g, 'box', [0, 0, 0], [0.24, 0.5, 0.9], ['#4ae06a', '#c8ff5a', '#1f9a4a'][i % 3]); pen.part(child(g, [0, 0, -0.5], 0, Math.sin(t * 9 + i) * 0.5, 0), 'box', [0, 0, -0.2], [0.08, 0.44, 0.44], '#8af07a'); } for (i = 0; i < 6; i++) { var u = frac(t / 3 + i / 6); pen.part(f, 'sph', [-3 + i * 1.1, (u - 0.5) * spec.h, 0.7], [0.16, 0.16, 0.16], '#e8fff0', { a: 0.7 }); } } };
  });
  reg('guests', function (spec) { return { radius: 30, draw: function (pen, t) { (spec.seats_xz || []).forEach(function (q, i) { man(pen, [q[0], spec.p[1], q[1]], q[2], sit(1.5), i ? { nod: 0.4 + Math.sin(t * 0.8) * 0.1, tilt: 0.2 } : { aimR: [-0.4, 1.4, 1.4], aimL: [0.5, 1.4, 1.4], nod: 0.2 }, { hold: i ? null : 'newspaper', hat: i ? 'tiara' : 'cowboy' }); }); man(pen, spec.stand_p, Math.PI * 0.8, idle(t, 6), Q ? Q.sip(t, 2) : null, { hold: 'cocktail', propColour: '#8aff5a', hat: 'bubble', t: t }); } }; });
  /* The rail that brings you somebody else's costume. */
  reg('rails', function (spec) {
    var q = spec.loop_xz, legs = [], tot = 0, cc = [RED, TEAL, GOLD, MAGENTA, LIME, '#5ab4f0', ORANGE, WHITE, '#2a3a6a'];
    q.forEach(function (a, i) { var b = q[(i + 1) % q.length], d = Math.hypot(b[0] - a[0], b[1] - a[1]); legs.push([a, b, d]); tot += d; });
    return { radius: 40, draw: function (pen, t) { var n = 26; for (var i = 0; i < n; i++) { var s = (t * 2.2 + i * tot / n) % tot, g = 0; while (s > legs[g][2]) { s -= legs[g][2]; g++; } var A = legs[g][0], B = legs[g][1], v = s / legs[g][2], f = child(frame([lerp(A[0], B[0], v), spec.p[1] + spec.h, lerp(A[1], B[1], v)], Math.atan2(B[0] - A[0], B[1] - A[1]), 1), [0, 0, 0], Math.sin(t * 2.4 + i) * 0.06, 0, Math.sin(t * 1.9 + i * 2) * 0.05), h = 3.0 + hash(i * 3) * 1.8; pen.part(f, 'box', [0, -0.2, 0], [0.1, 0.6, 0.1], CHROME, MT); pen.part(f, 'box', [0, -0.5, 0], [2.0, 0.14, 0.14], BROWN); pen.part(f, 'box', [0, -0.6 - h / 2, 0], [2.1, h, 0.5], cc[i % 9], { dec: i % 4 === 2 ? 'gs_glitter' : 'gs_drape' }); if (i % 5 === 3) pen.part(f, 'star', [0, -1.6, 0.3], [1.0, 1.0, 0.1], YELLOW); } } };
  });
  reg('fitting', function (spec) { return { radius: 16, draw: function (pen, t) { var fr = man(pen, spec.p, Math.sin(t * 0.3) * 1.2, { lx: 1.4, rx: 1.4, la: 0, ra: 0, turn: Math.sin(t * 0.5) * 0.4 }, { hat: 'crown', wear: [{ k: 'cape', c: MAGENTA }], t: t }); man(pen, [spec.p[0] + 3.4, spec.p[1] - 1.0, spec.p[2] - 1.0], -1.4, { sit: 'ground', aimR: [-0.4 + Math.sin(t * 4) * 0.2, 1.8, 1.6], wear: ['specs'] }); return fr; } }; });
  /* Five, six, seven and one who has just started. */
  reg('dancers', function (spec) {
    var a = spec.line_xz[0], b = spec.line_xz[1];
    return { radius: 44, draw: function (pen, t) {
      var n = spec.n, beat = t * 2.4;
      for (var i = 0; i < n; i++) {
        var late = i === n - 1 ? 0.55 : 0, k = beat - late, move = Math.floor(k / 8) % 4, u = frac(k), s = Math.floor(k) % 2 ? 1 : -1, pose;
        if (move === 0) pose = { la: -2.8, ra: -2.8, lx: 0.5, rx: 0.5, sway: Math.sin(k * Math.PI) * 0.14 }; else if (move === 1) pose = s > 0 ? { ll: -1.3 * Math.sin(u * Math.PI), la: -1.4, ra: 0.6 } : { rl: -1.3 * Math.sin(u * Math.PI), ra: -1.4, la: 0.6 };
        else if (move === 2) pose = { lx: 1.5, rx: 1.5, twist: Math.sin(k * Math.PI) * 0.5, bob: Math.abs(Math.sin(k * Math.PI)) * 0.3 }; else pose = { la: -1.5, ra: -1.5, lx: 0.2, rx: 0.2, spread: 0.24, lean: 0.14 * Math.sin(k * Math.PI) };
        man(pen, [lerp(a[0], b[0], i / (n - 1)), spec.p[1], lerp(a[1], b[1], i / (n - 1))], spec.yaw + (move === 3 ? k * Math.PI / 4 : 0), pose, { hat: 'headband', hatColour: [MAGENTA, ORANGE, TEAL][i % 3], wear: [{ k: 'wristbands', c: [MAGENTA, ORANGE, TEAL][i % 3] }], bob: (pose.bob || 0) });
      }
      var p = spec.pianist_p; man(pen, p, -Math.PI / 2, sit(1.6), { aimL: [0.6 + Math.sin(beat * 2) * 0.4, 1.0, 1.6], aimR: [-0.6 + Math.sin(beat * 3) * 0.4, 1.0, 1.6], nod: Math.sin(beat * Math.PI) * 0.14 }, { hat: 'bowler' }); pen.part(frame(p, 0, 1), 'box', [0, 0.8, 0], [1.6, 1.6, 2.6], '#7a1e4e');
    } };
  });
  reg('crew', function (spec, ctx) {
    return { radius: 40, draw: function (pen, t) {
      (spec.seats_xz || []).forEach(function (q, i) { man(pen, [q[0], spec.p[1], q[1]], q[2], sit(1.9), { aimL: [0.5 + Math.sin(t * 2 + i) * 0.4, 1.3, 1.5], aimR: [-0.5 + Math.sin(t * 2.7 + i) * 0.4, 1.3, 1.5], turn: Math.sin(t * 0.5 + i) * 0.4, hat: 'headset' }); });
      (spec.up_xz || []).forEach(function (q) { man(pen, [q[0], spec.p[1] + spec.up, q[1]], q[2], sit(1.9), { aimL: [0.5, 1.3 + Math.sin(t * 3) * 0.1, 1.5], aimR: [-0.5 + Math.sin(t) * 0.5, 1.3, 1.5], hat: 'headset' }); });
      var w = wheelOf(ctx), mad = w && w.phase !== 'idle', d = spec.director_p;       // the director, who has a cold and a megaphone
      man(pen, [d[0], d[1], d[2] + Math.sin(t * 0.5) * 2], -Math.PI / 2, mad ? cheer(t, 1) : talk(t * 1.4, 1, 1), { hat: 'beret', hatColour: RED, wear: ['specs'], kit: [{ k: 'scarf', c: ORANGE }] });
    } };
  });
  reg('makeup', function (spec) {
    return { radius: 34, draw: function (pen, t) { (spec.seats_xz || []).forEach(function (q, i) {
      man(pen, [q[0], spec.p[1], q[1]], q[2], sit(1.9), { nod: -0.1, la: -0.4, ra: -0.4 }, { hat: ['wizard', null, 'horns'][i] });
      var pat = Math.sin(t * 6 + i), s = man(pen, [q[0] + 0.2, spec.p[1], q[1] + 2.9], Math.PI + 0.2, { aimR: [-0.3 + pat * 0.12, 1.9, 1.5], la: -0.3 }, { kit: [{ k: 'apron', c: PINK }], hat: i === 1 ? 'waitress' : null });
      if (s) pen.part(s.hand.r, 'sph', [0, 0.1, 0.3], [0.8, 0.7, 0.8], '#ffd8e0'); if (PP) for (var k = 0; k < 4; k++) PP.puff(pen, [q[0] - 0.2, spec.p[1] + 4.4 + frac(t * 0.6 + k / 4) * 1.2, q[1] + 0.9], frac(t * 0.6 + k / 4), 1.5, '#ffe8ec', 0.5);
    }); } };
  });
  reg('chandelier', function (spec) { return { radius: 20, draw: function (pen, t) { var f = child(frame(spec.p, t * 0.12, 1), [0, 0, 0], Math.sin(t * 0.7) * 0.03, 0, 0); pen.part(f, 'cyl', [0, -1.4, 0], [0.2, 2.8, 0.2], GOLD, MT); [[3.4, -3.0, 12], [2.0, -4.2, 8]].forEach(function (q) { for (var i = 0; i < q[2]; i++) { var g = child(f, [0, q[1], 0], 0, i * TAU / q[2], 0); pen.part(g, 'box', [0, 0, q[0]], [q[0] * 0.6, 0.24, 0.24], GOLD, MT); pen.part(g, 'box', [0, 0.5, q[0]], [0.24, 0.7, 0.24], '#fff2b8', N); pen.part(g, 'gem', [0, -0.6, q[0]], [0.36, 0.7, 0.36], '#d8f0ff', { m: 'glass' }); } pen.part(f, 'box', [0, q[1], 0], [q[0] * 2, 0.16, 0.16], GOLD, MT); pen.part(f, 'box', [0, q[1], 0], [0.16, 0.16, q[0] * 2], GOLD, MT); }); } }; });
  /* The Twins: whatever one does the other does, the other way round. */
  reg('twins', function (spec) {
    return { radius: 34, draw: function (pen, t) {
      var T = PP ? PP.tour([{ p: [4.0, 0, -7.6], face: Math.PI, dwell: 5 }, { p: [9.0, 0, 2.0], face: -Math.PI / 2, dwell: 4 }, { p: [3.6, 0, 6.0], face: -Math.PI / 2, dwell: 5 }], t, 4) : null; if (!T) return;
      [1, -1].forEach(function (s) { var look = T.moving ? PP.stride(T.s, 0.5) : (T.at && T.at.p[2] > 5 ? wave(t, -s) : talk(t, 2, s)); man(pen, [spec.p[0] + s * T.p[0], spec.p[1], spec.p[2] + T.p[2]], s > 0 ? T.yaw : -T.yaw, look, { hat: 'bowler', hatColour: s > 0 ? '#3a8ae8' : '#f060a8', wear: [{ k: 'bowtie', c: s > 0 ? '#3a8ae8' : '#f060a8' }] }); });
    } };
  });
  reg('drip', function (spec, ctx) { var last = -1; return { radius: 16, draw: function (pen, t) { var k = Math.floor(t / 1.9), u = frac(t / 1.9), y = lerp(spec.p[1] - 0.1, spec.floor, Math.max(0, (u - 0.4) / 0.4) * Math.max(0, (u - 0.4) / 0.4)); if (u < 0.8) pen.part(frame([spec.p[0], y, spec.p[2]], 0, 1), 'sph', [0, 0, 0], [0.3, u < 0.4 ? u : 0.44, 0.3], '#8ad8ff', { a: 0.85 }); else { var r = (u - 0.8) * 9; pen.part(frame([spec.p[0], spec.floor - 0.4, spec.p[2]], 0, 1), 'torus', [0, 0, 0], [r, 0.3, r], '#d8f4ff', { a: 0.7 }); if (last !== k) { last = k; if (ctx.sound) ctx.sound('gs_pop', spec.p, 0.14); } } pen.part(frame([spec.p[0], spec.p[1] - 0.04, spec.p[2]], 0, 1), 'cyl', [0, 0, 0], [3.0, 0.06, 3.0], '#a89878'); } }; });
  reg('bulb', function (spec) { return { radius: 14, draw: function (pen, t) { var f = child(frame(spec.p, 0, 1), [0, 0, 0], Math.sin(t * 1.1) * 0.12, 0, Math.cos(t * 0.9) * 0.1), on = hash(Math.floor(t * 9)) > 0.07 || Math.sin(t * 0.5) > 0; pen.part(f, 'cyl', [0, -2.4, 0], [0.08, 4.8, 0.08], BLACK); pen.part(f, 'sph', [0, -5.1, 0], [0.9, 1.1, 0.9], on ? '#fff0b0' : '#8a7a4a', on ? N : null); } }; });
  reg('hopeful', function (spec) { return { radius: 14, draw: function (pen, t) { var u = cyc(t, 16); man(pen, spec.p, spec.yaw, u < 0.5 ? talk(t, 4, 1) : (u < 0.8 ? { la: -2.4, lx: 0.4, ra: -0.4, lean: -0.1 } : { lean: 0.9, la: 0.3, ra: 0.3, nod: 0.3 }), { hat: 'paper', wear: ['bowtie'], holdL: u < 0.5 ? 'papers' : null, t: t }); } }; });
  reg('bathers', function (spec) {
    return { radius: 50, draw: function (pen, t) {
      (spec.lounge_xz || []).forEach(function (q, i) { man(pen, [q[0] - 0.4, spec.p[1] + 1.3, q[1]], Math.PI / 2, { sit: 'ground', lean: -0.7, la: 0.2, ra: i ? -0.3 : 0.2, nod: 0.1 }, { hat: i ? null : 'sunhat', kit: ['sunnies'], t: t }); });
      var f = spec.float_p, a = t * 0.12, p = [f[0] + Math.sin(a) * 5, f[1] + Math.sin(t * 1.4) * 0.08, f[2] + Math.cos(a) * 2], g = frame(p, a * 2, 1); pen.part(g, 'torus', [0, 0.1, 0], [4.2, 3.4, 4.2], PINK); man(pen, [p[0], p[1] - 0.5, p[2]], a * 2, { sit: 'ground', lean: -0.5, la: -0.6, ra: -0.6, lx: 0.9, rx: 0.9 }, { hat: 'swimcap', kit: ['sunnies'] });
      var b = spec.bar_p; man(pen, b, 0, idle(t, 2), { aimR: [-0.5, 1.6, 1.4], hold: 'cocktail', propColour: ORANGE, hat: 'boater', band: MAGENTA });
    } };
  });
  // ============================================================ the ducts
  reg('pulses', function (spec) {
    return { radius: 1e6, draw: function (pen, t) { (spec.runs || []).forEach(function (q, k) { var a = q[0], b = q[1], L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), n = Math.max(2, Math.round(L / 26)), alongZ = Math.abs(b[2] - a[2]) > Math.abs(b[0] - a[0]); for (var i = 0; i < n; i++) { var u = frac(t * 24 / L + i / n + k * 0.13), p = [lerp(a[0], b[0], u), a[1], lerp(a[2], b[2], u)]; if (away(pen, p) > 110) continue; pen.r.pushRaw('box', p[0], p[1], p[2], 0, 0, 0, alongZ ? 0.5 : 3.0, 0.5, alongZ ? 3.0 : 0.5, R.rgb(q[2]), 1, 0, 2, 0, null); } }); } };
  });
  reg('ram', function (spec) {
    return { radius: 20, draw: function (pen, t) { var u = cyc(t, 15), up = smooth(Math.min(u / 0.2, (0.8 - u) / 0.2)), h = 0.8 + up * (spec.top - spec.p[1] - 1.4), p = spec.p, f = frame(p, 0, 1); [[1.6, 1], [1.1, 0.98]].forEach(function (q, i) { pen.part(f, 'cyl', [0, h * q[1] / 2, 0], [q[0], h * q[1], q[0]], i ? CHROME : '#5a6470', MT); }); pen.part(f, 'cyl', [0, h, 0], [6.4, 0.5, 6.4], ORANGE); pen.part(f, 'cyl', [0, h + 0.27, 0], [5.6, 0.06, 5.6], BROWN); if (up > 0.02) man(pen, [p[0], p[1] + h + 0.3, p[2]], 0, up > 0.95 ? { la: -2.7, ra: -2.7, lx: 0.5, rx: 0.5 } : idle(t, 3), { hat: 'horns', wear: [{ k: 'cape', c: RED }], t: t }); if (PP) for (var i = 0; i < 4; i++) PP.puff(pen, [p[0] + Math.sin(i * 2) * 2.6, p[1] + frac(t / 2 + i / 4) * 2, p[2] + Math.cos(i * 2) * 2.6], frac(t / 2 + i / 4), 2.0, WHITE, u < 0.24 ? 0.5 : 0.14); } };
  });
  reg('winch', function (spec) { return { radius: 14, draw: function (pen, t) { var p = spec.p, a = t * 1.4 * (Math.sin(t * 0.2 + (spec.seed || 0)) > 0 ? 1 : -1), f = child(frame(p, 0, 1), [0, 0, 0], a, 0, 0); pen.part(f, 'cyl', [0, 0, 0], [1.6, spec.w, 1.6], '#8a6a44', { rz: Math.PI / 2 }); for (var i = 0; i < 6; i++) pen.part(f, 'cyl', [-1.2 + i * 0.48, 0, 0], [1.9, 0.3, 1.9], CREAM, { rz: Math.PI / 2 }); pen.part(child(f, [spec.w / 2 + 0.3, 0, 0], 0, 0, 0), 'box', [0, 0.8, 0], [0.2, 1.8, 0.24], RED); pen.rod([p[0] + Math.sin(t * 0.7) * 1.0, p[1] + 0.8, p[2] + 0.9], [p[0] + Math.sin(t * 0.7) * 1.0, spec.top, p[2] + 0.9], 0.14, CREAM); } }; });
  /* One of the old Wheels still turns now and then, on its own.  Nobody
     talks about the Wheel of 1969. */
  reg('restless', function (spec, ctx) { var was = 0; return { radius: 16, draw: function (pen, t) { var u = cyc(t, 23), a = u < 0.2 ? smooth(u / 0.2) * TAU : 0, f = child(frame(spec.p, Math.PI, 1), [0, 0, 0.5], 0, 0, -a); if (u < 0.2) { pen.part(f, 'disc', [0, 0, 0], [spec.r * 2, spec.r * 2, 0.4], '#ffffff', { dec: 'gs_oldwheel' }); var k = Math.floor(a * 3); if (k !== was) { was = k; if (ctx.sound) ctx.sound('gs_tick', spec.p, 0.5); } } } }; });
  reg('lasting', function (spec) { return { radius: 14, draw: function (pen, t) { var u = cyc(t, 21), fr = man(pen, spec.p, spec.yaw, u < 0.8 ? { aimR: [-0.3, 2.35, 0.9], la: -0.2, nod: 0.18 + Math.sin(t * 0.4) * 0.05, tilt: 0.1 } : { ra: -2.6, rx: 0.2, nod: -0.1 }, { hat: 'headset', wear: ['specs'] }); if (fr && PP && u < 0.8) for (var i = 0; i < 3; i++) pen.part(frame(R.point(fr.head, [0.5 + i * 0.3, 1.4 + i * 0.4, 0.2]), 0, 1), 'sph', [0, 0, 0], [0.24 + i * 0.12, 0.24 + i * 0.12, 0.2], WHITE); if (fr && u >= 0.8 && u < 0.86) pen.part(frame(R.point(fr.head, [0, 1.8, 0.4]), Math.PI, 1), 'bolt', [0, 0, 0], [0.9, 1.4, 0.2], YELLOW, N); [-1, 1].forEach(function (s) { pen.part(frame([spec.p[0] + s * 3.7, spec.p[1] + 8.4, spec.p[2] + 2.6], 0, 1), 'box', [0, 0, 0], [1.4, 0.05, 1.6], '#e8e8f0', { a: 0.4, dec: 'cobweb' }); }); } }; });
  // ========================================================== outside
  /* The sky over the backlot is paint, and somebody is still at it. */
  reg('skypainter', function (spec) {
    return { radius: 50, draw: function (pen, t) {
      var p = spec.p, x = p[0] - 2.0, i, up = 11 + Math.sin(t * 0.08) * 6, z = p[2] + Math.sin(t * 0.13) * 3, f = frame([x, p[1], z], 0, 1);
      for (i = -1; i <= 1; i += 2) { pen.rod([x, p[1] + spec.top + 10, z + i * 2.6], [x, p[1] + up + 2.6, z + i * 2.6], 0.14, CREAM); pen.part(f, 'box', [0, up + 1.3, i * 2.7], [2.6, 2.6, 0.16], '#c89a5a'); }
      pen.part(f, 'box', [0, up, 0], [2.6, 0.3, 5.6], '#c89a5a'); pen.part(f, 'box', [1.3, up + 1.9, 0], [0.16, 0.2, 5.6], '#c89a5a'); pen.part(f, 'cyl', [0.3, up + 0.7, 1.8], [1.0, 1.1, 1.0], '#62bef6'); pen.part(f, 'cyl', [0.3, up + 0.7, 0.4], [1.0, 1.1, 1.0], WHITE);
      var sw = t * 1.8, fr = man(pen, [x + 0.2, p[1] + up + 0.15, z - 0.9], -Math.PI / 2, { aimR: [-0.5 + Math.sin(sw) * 0.8, 2.3 + Math.cos(sw) * 0.5, 1.2], la: 0.1 }, { hat: 'beret', kit: ['apron'], hold: 'brush', propColour: '#8ad2fc' });
      for (i = 0; i < 4; i++) pen.part(frame([p[0] - 4.86, p[1] + up + 3.4 + Math.cos(sw - i * 0.3) * 1.1, z - 0.9 + Math.sin(sw - i * 0.3) * 1.6], 0, 1), 'box', [0, 0, 0], [0.06, 1.0, 1.4], '#8ad2fc');
      return fr;
    } };
  });
  reg('ring', function (spec, ctx) {
    var n = spec.n, c = [R.rgb('#fff2b8'), R.rgb('#a8601e')];
    return { radius: 200, draw: function (pen, t) { var w = wheelOf(ctx), st = Math.floor(t * (w && w.phase === 'warn' ? 16 : 6)), p = spec.p; for (var i = 0; i < n; i++) { var a = i * TAU / n, on = (i + st) % 4 < 2; pen.r.pushRaw('box', p[0] + Math.sin(a) * spec.r, p[1] + Math.cos(a) * spec.r, p[2], 0, 0, 0, 0.9, 0.9, 0.5, c[on ? 0 : 1], 1, 0, on ? 2 : 0, 0, null); } } };
  });
  /* The plaza's fountain: jets that dance, and a 5 as big as a bus. */
  reg('fountain', function (spec) {
    return { radius: 50, draw: function (pen, t) {
      var p = spec.p, f = frame([p[0], p[1] + 5.2 + Math.sin(t * 0.8) * 0.3, p[2]], t * 0.5, 1), i, k, W = R.rgb('#d8f8ff'), pat = Math.floor(t / 8) % 3;
      [[0, 3.6, 5.4, 1.5], [-1.95, 2.0, 1.5, 3.4], [0, 0.6, 5.4, 1.5], [1.95, -1.5, 1.5, 3.6], [0, -3.4, 5.4, 1.5], [-2.0, -2.5, 1.4, 1.2]].forEach(function (q) { pen.part(f, 'box', [q[0], q[1], 0], [q[2], q[3], 1.7], GOLD, MT); pen.part(f, 'box', [q[0], q[1], 0], [q[2] - 0.5, q[3] - 0.5, 1.9], '#ff8a2a', N); });
      for (i = 0; i < 12; i++) {
        var a = i * TAU / 12, h = 4.2 + 3.0 * (pat === 0 ? Math.sin(t * 2 + i * 0.52) : (pat === 1 ? Math.sin(t * 3 + (i % 2) * Math.PI) : Math.sin(t * 2.4))), T = 1.5;
        for (k = 0; k < 9; k++) { var u = frac(t * 0.62 + k / 9 + i * 0.03), y = 4 * h * u * (1 - u), r = spec.r * (1 - u * 0.72); pen.r.pushRaw('box', p[0] + Math.sin(a) * r, spec.base + y, p[2] + Math.cos(a) * r, 0, a, 0, 0.3, 0.55, 0.3, W, 0.75, 0, 0, 0, null); }
        if (T && i % 3 === 0 && PP) PP.puff(pen, [p[0] + Math.sin(a) * spec.r * 0.3, spec.base + 0.4, p[2] + Math.cos(a) * spec.r * 0.3], frac(t + i * 0.1), 2.2, WHITE, 0.5);
      }
    } };
  });
  /* Saturday's queue, the ropes it is kept behind, and who is on the door. */
  reg('queue', function (spec) {
    var HAT = ['bowler', null, 'sunhat', 'cap', 'beret', null, 'boater', 'bucket', 'beanie'];
    return { radius: 50, draw: function (pen, t) {
      (spec.ropes || []).forEach(function (r) { var a = r[0], b = r[1], n = 9; for (var i = 0; i < n; i++) { var u = i / n, v = (i + 1) / n, sag = function (k) { var j = frac(k * 3 - 1e-6); return 2.9 - 4 * j * (1 - j) * 0.8; }; pen.rod([lerp(a[0], b[0], u), a[1] + sag(u), lerp(a[2], b[2], u)], [lerp(a[0], b[0], v), a[1] + sag(v), lerp(a[2], b[2], v)], 0.24, RED); } });
      (spec.spots_xz || []).forEach(function (q, i) { var hop = cyc(t, 9, hash(i)) < 0.1; man(pen, [q[0], spec.p[1], q[1]], q[2], hop ? cheer(t, i) : idle(t, i), i % 4 === 1 ? { aimL: [0.5, 1.5, 1.4], aimR: [-0.5, 1.5, 1.4], holdL: 'newspaper' } : (i % 4 === 2 ? talk(t, i, 1) : null), { hat: HAT[i % 9], t: t, scale: i === 4 ? 0.78 : 1 }); });
      var d = spec.door_p; man(pen, d, 0, idle(t, 9), cyc(t, 12) < 0.3 ? { ra: -2.4, rx: 0.3 } : { la: 0.1, ra: 0.1 }, { hat: 'tophat', hatColour: PURPLE, band: GOLD, wear: [{ k: 'cape', c: PURPLE }, 'mitts'], t: t });
    } };
  });
  reg('dish', function (spec) { return { radius: 30, draw: function (pen, t) { var f = child(frame(spec.p, t * 0.3, 1), [0, 1.0, 0], -0.7, 0, 0); pen.part(frame(spec.p, t * 0.3, 1), 'cyl', [0, 0.6, 0], [1.2, 1.2, 1.2], CHROME, MT); pen.part(f, 'bowl', [0, 1.6, 0.6], [6.4, 2.0, 6.4], WHITE, { rx: Math.PI / 2 }); pen.part(f, 'box', [0, 1.6, 2.2], [0.2, 0.2, 2.6], CHROME, MT); pen.part(f, 'box', [0, 1.6, 3.5], [0.6, 0.6, 0.6], Math.floor(t * 2) % 2 ? '#ff3a2a' : '#7a1a10', N); } }; });
  /* The mast: a lamp that winks, and rings going out from it. */
  reg('mast', function (spec) {
    return { radius: 400, draw: function (pen, t) { var p = spec.p, on = frac(t * 0.6) < 0.5; pen.part(frame(p, 0, 1), 'sph', [0, 0.6, 0], [2.0, 2.0, 2.0], on ? '#ff4a3a' : '#7a1a10', N); if (on) pen.part(frame(p, 0, 1), 'sph', [0, 0.6, 0], [5, 5, 5], '#ff6a4a', neon(0.2)); for (var i = 0; i < 3; i++) { var u = frac(t / 4 + i / 3), r = 6 + u * 46; pen.part(frame([p[0], p[1] - 3, p[2]], 0, 1), 'torus', [0, 0, 0], [r, 1.2, r], [ORANGE, GOLD, MAGENTA][i], neon(0.34 * (1 - u))); } } };
  });
  reg('flock', function (spec, ctx) { if (!F) return null; var h = F.Herd(spec, ctx, { kind: spec.breed || 'goat', n: spec.n || 4, area: spec.area_rect }); h.blocks = true; return h; });
  /* Custard: it is never quite still, and it is never quite safe. */
  reg('custard', function (spec, ctx) {
    var a = spec.area_rect, A = spec.from_p, B = spec.to_p, nx = 10, nz = 7, c1 = R.rgb('#ffd83a'), c2 = R.rgb('#ffe884'), last = -1;
    return { radius: 60, draw: function (pen, t) {
      var w = (a[1] - a[0]) / nx, d = (a[3] - a[2]) / nz, i, j;
      for (i = 0; i < nx; i++) for (j = 0; j < nz; j++) pen.r.pushRaw('box', a[0] + (i + 0.5) * w, spec.p[1] + Math.sin(t * 0.9 + i * 0.8 + j * 1.1) * 0.14, a[2] + (j + 0.5) * d, 0, 0, 0, w - 0.02, 0.1, d - 0.02, (i + j) % 2 ? c1 : c2, 1, 0, 0, 0, null);
      for (i = 0; i < 9; i++) { var k = Math.floor(t / 2.2 + i * 0.31), u = frac(t / 2.2 + i * 0.31), s = u < 0.86 ? 0.4 + u * 2 : 0; if (s) pen.part(frame([a[0] + (a[1] - a[0]) * hash(k * 3 + i), spec.p[1], a[2] + (a[3] - a[2]) * hash(k * 7 + i * 2)], 0, 1), 'hemi', [0, 0.1, 0], [s, s * 0.8, s], '#ffe884'); }
      // the pie thrower, and the gentleman it is thrown at
      var q = t / 5.5, n = Math.floor(q), v = frac(q), y0 = A[1] + 1;
      var g = child(frame([A[0], A[1] - 1.2, A[2]], -Math.PI / 2, 1), [0, 0, 0], v < 0.06 ? -1.5 + v * 20 : -1.5 + Math.max(0, 1.2 - (v - 0.06) * 3), 0, 0); pen.part(g, 'box', [0, 2.4, 0], [0.7, 5.0, 0.7], ORANGE); pen.part(g, 'cyl', [0, 5.0, 0], [2.4, 0.5, 2.4], RED);
      if (v > 0.06 && v < 0.42) { var f = (v - 0.06) / 0.36; pen.part(frame([lerp(A[0], B[0], f), y0 + 4 + 46 * f * (1 - f), lerp(A[2], B[2], f)], t * 6, 1), 'cyl', [0, 0, 0], [2.4, 0.8, 2.4], CREAM, { rx: t * 7 }); }
      if (v >= 0.42 && v < 0.5) { if (last !== n) { last = n; if (ctx.sound) ctx.sound('gs_splat', B, 0.7); } for (i = 0; i < 10; i++) { var s2 = (v - 0.42) * 50; pen.part(frame([B[0] + Math.sin(i * 2.4) * s2, B[1] + Math.cos(i * 1.7) * s2 * 0.6, B[2] + Math.cos(i * 2.4) * s2], i, 1), 'sph', [0, 0, 0], [0.8, 0.8, 0.8], '#fff2c8'); } }
      var hit = v >= 0.42 && v < 0.8, fr = man(pen, [B[0] + 1, B[1] - 4.8, B[2]], Math.PI / 2, hit ? { la: -0.5, ra: -0.5, lx: 1.1, rx: 1.1, nod: -0.2 } : { la: 0.1, ra: 0.1, nod: Math.sin(t * 2) * 0.1 }, { hat: 'bowler', wear: ['bowtie'] });
      if (hit && fr) pen.part(fr.head, 'cyl', [0, 0.6, 0.8], [1.5, 0.4, 1.5], CREAM, { rx: Math.PI / 2 });
    } };
  });
  /* The far sky: a sun in stripes going down behind the city, searchlights,
     and the balloon, which is a television. */
  reg('sunset', function (spec, ctx) {
    return { radius: 1e6, draw: function (pen, t) {
      var c = spec.p, i, S = [c[0] - 560, 74, c[2] + 250], yaw = Math.atan2(c[0] - S[0], c[2] - S[2]), f = frame(S, yaw, 1), rr = 86;
      for (i = 0; i < 9; i++) { var y = -rr + (i + 0.5) * rr * 2 / 9, half = Math.sqrt(rr * rr - y * y), th = rr * 2 / 9 * (0.42 + i * 0.07); pen.part(f, 'box', [0, y + 20, 0], [half * 2, Math.min(th, rr * 2 / 9 - 0.2), 2], ['#ff5a6a', '#ff6a5a', '#ff7a4a', '#ff8c42', '#ffa040', '#ffb444', '#ffc650', '#ffd862', '#ffe67a'][i], N); }
      for (i = 0; i < 2; i++) { var b = [c[0] + (i ? 66 : -66), 1, c[2] + 88], a = Math.sin(t * 0.21 + i * 2) * 0.6, q = [b[0] + Math.sin(a) * 120, 190, b[2] + Math.cos(t * 0.17 + i) * 60]; pen.rod(b, q, 26, '#ffe8c0', neon(0.05), 'cone'); pen.part(frame(b, t, 1), 'cyl', [0, 1.2, 0], [3.4, 2.6, 3.4], '#5a6470'); pen.part(frame(b, t, 1), 'cyl', [0, 2.6, 0], [3.0, 0.3, 3.0], '#fff6d8', N); }
      var A = t * 0.045, p = [c[0] + Math.sin(A) * 150, 82 + Math.sin(t * 0.3) * 4, c[2] + 20 + Math.cos(A) * 120], g = frame(p, A + Math.PI / 2 + Math.sin(t * 0.2) * 0.3, 1.5), w = wheelOf(ctx);
      pen.part(g, 'rbox', [0, 0, 0], [22, 17, 15], '#c8642a'); [-1, 1].forEach(function (s) { var h = child(g, [0, 0, 0], 0, s > 0 ? 0 : Math.PI, 0); pen.part(h, 'rbox', [-2.4, 0.4, 7.2], [15, 13, 1.4], '#1c1a20'); pen.part(h, 'box', [-2.4, 0.4, 7.98], [13, 11, 0.1], WHITE, { m: 'neon', dec: w && w.phase === 'on' && SLICES[w.slice] ? 'gs_sl_' + w.slice : (w && w.phase === 'warn' ? 'gs_miniwheel' : SHOWS[Math.floor(t / 6) % 8]) }); pen.part(h, 'cyl', [7.8, 3.6, 7.5], [2.6, 1, 2.6], GOLD, { rx: Math.PI / 2 }); pen.part(h, 'cyl', [7.8, -0.6, 7.5], [2.6, 1, 2.6], GOLD, { rx: Math.PI / 2 }); pen.part(child(g, [s * 1.4, 8.4, 0], 0, 0, -s * 0.5), 'box', [0, 5, 0], [0.5, 10, 0.5], CHROME, MT); });
      [[-4, -3], [4, -3], [-4, 3], [4, 3]].forEach(function (k) { pen.rod(R.point(g, [k[0], -8.4, k[1]]), R.point(g, [k[0] * 0.5, -13.6, k[1] * 0.6]), 0.24, CREAM); }); pen.part(g, 'box', [0, -15, 0], [5, 3.2, 4.4], '#c89a5a', { dec: 'wicker', dw: 1 }); pen.part(g, 'box', [0, -13.3, 0], [5.4, 0.5, 4.8], BROWN);
      if (away(pen, p) < 200) man(pen, R.point(g, [0, -16.4, 0]), A + Math.PI / 2, wave(t, 1), { hat: 'tophat' });
    } };
  });
  }

  // ================================================== the twist's client half
  /* The Wheel in the corner of every screen: it spins as the real one does
     and, once it has stopped, is a card that says what has happened and for
     how long.  A canvas of its own over the HUD; it goes away by itself when
     nobody has drawn it for a moment (another place, another round). */
  var card = null, CARD = 232;
  function theCard() {
    if (card) return card;
    if (!global.document || !document.createElement) return null;
    var el = document.createElement('canvas'), host = document.querySelector('#game-root .hud') || document.body;
    el.width = CARD; el.height = CARD + 74; el.id = 'gs-wheel';
    el.style.cssText = 'position:absolute;right:18px;top:50%;margin-top:-178px;width:' + CARD + 'px;pointer-events:none;opacity:0;transition:opacity .25s;z-index:2';
    host.appendChild(el);
    card = { el: el, c: el.getContext('2d'), seen: 0, timer: null };
    return card;
  }
  function showCard(on) {
    var k = theCard();
    if (!k) return null;
    k.el.style.opacity = on ? '1' : '0';
    if (k.timer) global.clearTimeout(k.timer);
    k.timer = on ? global.setTimeout(function () { k.el.style.opacity = '0'; }, 700) : null;
    return on ? k.c : null;
  }
  function paintWheel(c, angle, r) {
    var x = CARD / 2, y = CARD / 2 + 8, i;
    c.save(); c.translate(x, y);
    c.fillStyle = 'rgba(30,12,50,0.72)'; c.beginPath(); c.arc(0, 0, r + 11, 0, TAU); c.fill();
    c.save(); c.rotate(-angle);                                   // (round the other way: a canvas counts down the page)
    for (i = 0; i < 16; i++) {
      var id = ROUND[i % 8]; c.save(); c.rotate(i * TAU / 16);
      c.fillStyle = SLICES[id].colour; c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, r, -Math.PI / 2 - TAU / 32, -Math.PI / 2 + TAU / 32); c.closePath(); c.fill();
      c.translate(-14, -r + 8); c.scale(28 / 128, 28 / 128); SLICES[id].icon(c); c.restore();
    }
    c.save(); c.rotate(-TAU / 32); c.fillStyle = RED; c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, r, -Math.PI / 2 - 0.035, -Math.PI / 2 + 0.035); c.closePath(); c.fill(); c.restore();
    c.restore();
    for (i = 0; i < 24; i++) { c.fillStyle = (i + Math.floor(global.performance.now() / 90)) % 3 ? '#a8601e' : '#fff6c8'; disc(c, Math.sin(i * TAU / 24) * (r + 5), Math.cos(i * TAU / 24) * (r + 5), 3); }
    c.fillStyle = CREAM; disc(c, 0, 0, r * 0.2); c.fillStyle = '#c8281e'; c.textAlign = 'center'; c.textBaseline = 'middle'; word(c, '5', 0, 1, r * 0.3);
    c.fillStyle = '#ffffff'; c.beginPath(); c.moveTo(-12, -r - 16); c.lineTo(12, -r - 16); c.lineTo(0, -r + 10); c.closePath(); c.fill(); c.fillStyle = RED; c.beginPath(); c.moveTo(-8, -r - 13); c.lineTo(8, -r - 13); c.lineTo(0, -r + 4); c.closePath(); c.fill();
    c.restore();
  }
  function plate(c, x, y, w, h, bg) { c.fillStyle = bg; c.beginPath(); if (c.roundRect) c.roundRect(x, y, w, h, 12); else c.rect(x, y, w, h); c.fill(); }

  if (global.PPTwists) {
    var spotsM = new global.PPTwists.Movers({ rate: 7, jump: 40 }), carM = new global.PPTwists.Movers({ rate: 8, jump: 50 });
    var spun = null, rooms = [], clicks = 0, posing = 0, open = 0, done = {};
    var slotTo = function (slot) { return slot === 16 ? -TAU / 32 : slot * TAU / 16; };
    var sliceOf = function (api) { var s = api.state() || {}; return SLICES[s.slice] ? s.slice : ''; };
    /* The rooms the music will stop in, out of the news (or the state, for
       somebody who has just come in). */
    var light = function (msg) { rooms = (msg && msg.rooms || []).map(function (n, i) { return { name: n, at: msg.at[i] }; }); };
    var nearestRoom = function (api) {
      var me = api.posOf(api.myId()), best = null, far = 1e9;
      if (!me) return null;
      rooms.forEach(function (r) { var d = Math.hypot(r.at[6] - me[0], (r.at[7] - me[1]) * 2, r.at[8] - me[2]); if (d < far) { far = d; best = r; } });
      return best ? { room: best, far: far, way: Math.atan2(best.at[6] - me[0], best.at[8] - me[2]) } : null;
    };
    global.PPTwists.register('wheel', {
      reset: function () { spotsM.clear(); carM.clear(); spun = null; rooms = []; posing = open = 0; done = {}; showCard(false); },
      warn: function (msg) {
        spun = { at: this.now(), secs: Math.max(1, (msg['in'] || 6.5) - 1.1), slot: msg.slot || 0, from: (this.now() * 0.7) % TAU, d: 0 };
        spun.d = (msg.turns || 5) * TAU + ((spun.from - slotTo(spun.slot)) % TAU + TAU) % TAU;
        rooms = []; done = {};
        this.sound2d('gs_fanfare', 0.9);
        this.banner('SPIN THE WHEEL!', 'Whatever it lands on happens to every hider', 'area', 2400);
      },
      on: function (msg) {
        var s = SLICES[msg.slice];
        if (!s) return;
        light(msg);
        this.sound2d('gs_land', 1); this.sound2d('gs_clap', 0.7);
        this.flash(s.colour === WHITE ? '#ffffff' : 'rgba(255,240,190,0.5)', 260);
        this.banner(s.name, this.amHider() ? s.line : s.seek, this.amHider() && msg.slice !== 'double' ? 'bad' : 'area', 3400);
      },
      off: function () { rooms = []; spotsM.clear(); carM.clear(); open = posing = 0; },
      messages: {
        swapped: function (msg) {
          var self = this;
          (msg.p || []).forEach(function (p) { self.burst([p[0], p[1] + 1, p[2]], MAGENTA, 18); self.play('gs_pop', p, 1); });
          if ((msg.ids || []).some(function (id) { return self.isMe(id); })) { this.flash('rgba(222,58,148,0.4)', 300); this.say('SWAP! You are somebody else, somewhere else', 'bad'); }
        },
        squeal: function (msg) { this.play('gs_squeal', msg.p, 1.5); this.notes(msg.p, GOLD); this.burst([msg.p[0], msg.p[1] + 2, msg.p[2]], GOLD, 10); if (this.isMe(msg.id)) this.say('Double! ' + msg.n + ' points', 'good'); },
        pose: function (msg) { posing = this.now() + (msg.s || 1.5); this.sound2d('gs_pose', 0.8); },
        click: function () { clicks++; open = this.now() + 1.35; posing = 0; this.sound2d('gs_click', 1); this.flash('#ffffff', 180); },
        snapped: function (msg) {
          this.burst([msg.p[0], msg.p[1] + 2, msg.p[2]], ['#ff4a9a', '#ffe04a', '#4ae0c8'][clicks % 3], 26);
          if (this.isMe(msg.id)) this.say(this.amHider() ? 'You moved! You are in the picture' : 'You moved! Hold that pose', 'bad');
        },
        music: function (msg) { this.sound2d('gs_stop', 0.8); var self = this; if ((msg.ids || []).some(function (id) { return self.isMe(id); })) this.say('The music stopped and you were standing', 'bad'); },
        dipped: function (msg) { this.burst([msg.p[0], msg.p[1] + 1, msg.p[2]], PURPLE, 16); this.play('gs_pop', msg.p, 0.8); if (this.isMe(msg.id)) this.say('Lucky dip! You are now: ' + this.kindName(msg.what)); },
        spotted: function (msg) { this.play('pp_alarm', msg.p, 0.6); this.burst([msg.p[0], msg.p[1] + 2, msg.p[2]], YELLOW, 16); },
        honk: function (msg) { this.play('gs_honk', msg.p, 1.2); this.burst([msg.p[0], msg.p[1] + 2, msg.p[2]], RED, 8); }
      },
      snapshot: function (data) {
        spotsM.set(data && data.l ? data.l.map(function (q) { return [q[0], q[1], q[2], q[3], 0]; }) : []);
        carM.set(data && data.c ? [[1, data.c[0], data.c[1], data.c[2], data.c[3]]] : []);
      },
      hud: function (st) {
        var ph = this.phase(), s = SLICES[st.slice], left = Math.ceil(this.left()), hid = this.amHider(), mine = this.me();
        if (ph === 'idle' || !s) return 'the Wheel is spun every so often: it happens to ' + (hid ? 'you' : 'every hider');
        if (ph === 'warn') return this.left() > 1.1 ? '<b>THE WHEEL IS SPINNING</b>' : '<b>' + s.name + '!</b>';
        var text = '<b>' + s.name + '</b> ' + left + 's';
        if (st.slice === 'chairs') {
          var n = nearestRoom(this);
          if (hid) return text + ' &bull; ' + (mine.sat ? '<b style="color:#a8ff8a">you are in a lit room: stay in it</b>' : 'get to <b>' + (n ? this.esc(n.room.name) : 'a lit room') + '</b>' + (n ? ' (' + Math.round(n.far) + ')' : ''));
          return text + ' &bull; lit: ' + this.esc(rooms.map(function (r) { return r.name; }).join(', '));
        }
        if (st.slice === 'freeze' && (posing > this.now() || open > this.now())) return text + ' &bull; <b>' + (open > this.now() ? 'DO NOT MOVE' : 'hold it...') + '</b>';
        if (st.slice === 'lights' && mine.lit) return text + ' &bull; <b>you are in a spotlight: do not move</b>';
        return text + ' &bull; ' + (hid ? s.line : s.seek);
      },
      reveal: 'The Wheel has given you away!',
      /* Over somebody it gave away: the slice, turning, and an arrow. */
      mark: function (renderer, pos, size, top, time, id) {
        var pen = this.pen(renderer), s = sliceOf(this) || 'lights', f;
        if (!pen) return;
        f = global.Rigs.frame([pos[0], top + 2.3, pos[2]], time * 2.4, 1);
        pen.part(f, 'box', [0, 0, 0], [2.2, 2.2, 0.16], '#ffffff', { m: 'neon', dec: 'gs_sl_' + s, dw: 1 });
        pen.part(global.Rigs.frame([pos[0], top + 0.5, pos[2]], time * 2.4, 1), 'cone', [0, Math.sin(time * 6) * 0.2, 0], [1.1, 1.3, 1.1], RED, { m: 'neon', rx: Math.PI });
      },
      draw: function (renderer, dt, time) {
        var pen = this.pen(renderer), self = this, Rg = global.Rigs, ph = this.phase(), id = sliceOf(this), now = this.now(), c, u, a;
        if (!pen) return;
        if (ph === 'on' && id === 'chairs' && !rooms.length) light(this.tw().msg);
        // ---- in the place: the spotlights, the toy car, the lit rooms
        spotsM.step(dt).forEach(function (m) {
          if (!self.near(m.p, 220)) return;
          var p = m.p, k = 0.85 + 0.15 * Math.sin(time * 5 + m.id);
          pen.rod([p[0], p[1], p[2]], [p[0] + Math.sin(m.id * 2) * 3, p[1] + 13.6, p[2] + Math.cos(m.id * 2) * 3], 17, '#fff0b0', { m: 'neon', a: 0.13 * k }, 'cone');
          pen.part(Rg.frame(p, 0, 1), 'cyl', [0, 0.16, 0], [17, 0.1, 17], '#fff6c8', { m: 'neon', a: 0.34 * k });
          pen.part(Rg.frame(p, time * 0.6, 1), 'torus', [0, 0.24, 0], [17.4, 1.6, 17.4], YELLOW, { m: 'neon', a: 0.8 });
        });
        carM.step(dt).forEach(function (m) {
          var f = Rg.frame(m.p, m.yaw, 1.15), b = Math.abs(Math.sin(m.went * 2)) * 0.1;
          pen.part(f, 'rbox', [0, 1.0 + b, 0], [1.9, 1.0, 3.2], RED); pen.part(f, 'box', [0, 1.7 + b, -0.3], [1.5, 0.7, 1.4], '#bfe8ff', { m: 'glass', a: 0.7 }); pen.part(f, 'box', [0, 2.1 + b, -0.3], [1.6, 0.16, 1.6], RED);
          [[-0.95, 1.0], [0.95, 1.0], [-0.95, -1.0], [0.95, -1.0]].forEach(function (q) { pen.part(Rg.child(f, [q[0], 0.5, q[1]], m.went * 2, 0, 0), 'cyl', [0, 0, 0], [1.0, 0.4, 1.0], BLACK, { rz: Math.PI / 2 }); });
          [-0.5, 0.5].forEach(function (x) { pen.part(f, 'sph', [x, 1.1 + b, 1.62], [0.4, 0.4, 0.2], '#fff6c8', { m: 'neon' }); }); pen.part(f, 'box', [0.8, 3.0 + b, -1.3], [0.08, 2.4, 0.08], CHROME); pen.part(f, 'box', [0.8, 4.0 + b, -1.7], [0.06, 0.5, 0.8], YELLOW);
          [-1, 1].forEach(function (s) { pen.part(f, 'bowloop', [s * 0.5, 2.5 + b, -0.3], [1.0, 0.7, 0.6], GOLD, { ry: s > 0 ? 0 : Math.PI }); });
        });
        if (ph === 'on' && rooms.length) rooms.forEach(function (r, i) {
          var q = r.at, y = q[4] + 0.5, cx = (q[0] + q[1]) / 2, cz = (q[2] + q[3]) / 2, k = 0.5 + 0.5 * Math.sin(time * 5 - i), g;
          if (!self.near([cx, q[7], cz], 260)) return;
          y = q[7];
          [[cx, q[2] + 0.8, q[1] - q[0] - 1, 0.7], [cx, q[3] - 0.8, q[1] - q[0] - 1, 0.7], [q[0] + 0.8, cz, 0.7, q[3] - q[2] - 1], [q[1] - 0.8, cz, 0.7, q[3] - q[2] - 1]].forEach(function (e) { renderer.pushRaw('box', e[0], y + 0.14, e[1], 0, 0, 0, e[2], 0.16, e[3], self.rgb(YELLOW), 0.55 + 0.45 * k, 0, 2, 0, null); });
          g = Rg.frame([q[6], y + 7.4 + Math.sin(time * 3) * 0.5, q[8]], time * 1.6, 1);
          pen.part(g, 'box', [0, 0, 0], [3.6, 3.6, 0.3], '#ffffff', { m: 'neon', dec: 'gs_sl_chairs', dw: 1 }); pen.part(Rg.frame([q[6], y + 4.2 + Math.sin(time * 3) * 0.5, q[8]], time * 1.6, 1), 'cone', [0, 0, 0], [1.8, 2.0, 1.8], YELLOW, { m: 'neon', rx: Math.PI });
        });
        if (ph === 'on' && id === 'chairs' && Math.floor(time / 1.25) !== done.tune) { done.tune = Math.floor(time / 1.25); this.sound2d('gs_tune', 0.5); }
        // ---- on the screen: the wheel, then the card
        if (ph === 'idle' || !id) return;
        c = showCard(true);
        if (!c) return;
        c.clearRect(0, 0, CARD, CARD + 74);
        var left = this.left(), s = SLICES[id];
        if (ph === 'warn' && spun) {
          u = Math.min(1, (now - spun.at) / spun.secs); a = spun.from - spun.d * (1 - Math.pow(1 - u, 3));
          var peg = Math.floor(a / (TAU / 16)); if (peg !== spun.peg && u < 1 && now - (spun.ticked || 0) > 0.05) { spun.peg = peg; spun.ticked = now; this.sound2d('gs_tick', 0.35); }
          paintWheel(c, a, 96);
          if (u >= 1) { plate(c, 8, CARD + 6, CARD - 16, 44, s.colour); c.fillStyle = BLACK; c.textAlign = 'center'; c.textBaseline = 'middle'; word(c, s.name + '!', CARD / 2, CARD + 29, 26, CARD - 34); }
          return;
        }
        var total = Math.max(1, (this.tw().msg || {})['for'] || 24), frac1 = Math.max(0, Math.min(1, left / total));
        plate(c, 22, 50, CARD - 44, 210, 'rgba(30,12,50,0.78)');
        c.save(); c.translate(CARD / 2 - 56, 62); c.beginPath(); if (c.roundRect) c.roundRect(0, 0, 112, 112, 14); else c.rect(0, 0, 112, 112); c.clip(); c.scale(112 / 128, 112 / 128); c.fillStyle = s.colour; c.fillRect(0, 0, 128, 128); s.icon(c); c.restore();
        c.fillStyle = s.colour; c.textAlign = 'center'; c.textBaseline = 'middle'; word(c, s.short || s.name, CARD / 2, 194, 24, CARD - 64);
        c.fillStyle = 'rgba(255,255,255,0.22)'; c.fillRect(38, 214, CARD - 76, 9); c.fillStyle = s.colour; c.fillRect(38, 214, (CARD - 76) * frac1, 9);
        c.fillStyle = WHITE; c.font = '900 15px Verdana'; c.fillText(Math.ceil(left) + 's', CARD / 2, 241);
        if (id === 'chairs' && this.amHider() && !this.me().sat) {           // which way to the nearest chair
          var n = nearestRoom(this), look = this.client && this.client.local ? this.client.local.yaw : 0;
          if (n) { c.save(); c.translate(CARD / 2, 278); c.rotate(look - n.way); c.fillStyle = YELLOW; arrow(c, 0, 18, 0, -20, 13); c.restore(); }
        }
        if (id === 'freeze' && (open > now || posing > now)) {                // the viewfinder
          c.strokeStyle = open > now ? '#ff3a2a' : WHITE; c.lineWidth = 6; c.strokeRect(6, 6, CARD - 12, 34); c.fillStyle = open > now ? '#ff3a2a' : WHITE; word(c, open > now ? 'FREEZE!' : 'SMILE...', CARD / 2, 24, 20, CARD - 40);
        }
      },
      /* The house lights go down for the spin, and for the spotlights. */
      sky: function (tw) {
        if (tw.phase === 'warn') return { top: '#7a50b4', horizon: '#ff9a6a', tint: '#ffc0a0' };
        if (tw.phase === 'on' && (tw.msg || {}).slice === 'lights') return { top: '#2e2460', horizon: '#7a3a78', tint: '#c090d0' };
        if (tw.phase === 'on' && (tw.msg || {}).slice === 'chairs') return { top: '#7a5ab8', horizon: '#ffa05a', tint: '#ffd0a0' };
        return null;
      },
      locked: 'Hold that pose!'
    });
  }

  // ==== arrival and picture ====
  /* (Placeholders, short and plain: the film-maker's part begins here.) */
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, seg = K.seg;
    Intro.register('pp_gameshow', {
      name: NAME, tagline: 'Hide or seek! Live from Studio 5.', accent: ACCENT,
      cues: [[0.3, 'gs_fanfare', 0.7], [3.4, 'gs_land', 0.6]], shakes: [[3.4, 3, 0.25]], tagY: 690, tagAt: 3.9,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        ctx.fillStyle = PLUM; ctx.fillRect(0, 0, VW, VH);
        ctx.save(); ctx.translate(VW / 2, VH / 2); ctx.rotate(t * 0.4);
        for (var i = 0; i < 16; i++) { ctx.fillStyle = SLICES[ROUND[i % 8]].colour; ctx.globalAlpha = i % 2 ? 0.55 : 0.8; ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, 1100, i * TAU / 16, (i + 1) * TAU / 16); ctx.closePath(); ctx.fill(); }
        ctx.restore();
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase(), k = K.outBack(seg(t, 3.2, 3.7), 1.6);
        if (k <= 0) return;
        ctx.save(); ctx.translate(800, 420); ctx.scale(k, k);
        var size = K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 110, 1150, 0.05);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = BROWN; ctx.fillRect(-660, -size * 0.85, 1320, size * 1.7); ctx.fillStyle = YELLOW; ctx.fillText(name, 0, 4); ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pp_gameshow', {
      sky: { top: '#b480dc', horizon: '#ffc27a', sun: [-0.55, 0.62, 0.5], clouds: 0.4, tint: '#ffdcb0' },
      camera: [[8, 7, 17], [0, 5, -4], 46],
      build: function (parts, k) {
        k.box([0, -0.25, 0], [80, 0.5, 60], ORANGE); k.box([0, 9, -13], [60, 20, 1], '#a81e6e'); k.box([0, 0.6, -8], [30, 1.2, 9], GOLD);
        for (var i = 0; i < 8; i++) k.shape('tri', [Math.sin(i * TAU / 8) * 3, 8 + Math.cos(i * TAU / 8) * 3, -11.6], [5, 6, 0.6], SLICES[ROUND[i]].colour, { r: [0, 0, Math.PI - i * TAU / 8] });
        k.attach(5, 1.2, -5, -0.3, [{ t: 'box', p: [0, 1.6, 0], s: [2.6, 3.2, 1.6], c: BROWN }, { t: 'sph', p: [0, 3.4, 0], s: [1, 0.8, 1], c: RED }]);
      }
    });
  }
})(window);
