/* Rail Rivals -- Big Top Junction (app/game/maps/events/rail_rivals/circus.py).

   One script for the line, loaded with the game after the world's own and
   on the world page for its picture:

   * its sounds: the band, a drum roll, the cannon, the star traps going up,
     Marguerite trumpeting, peanuts rattling, a clockwork mouse, hooves on
     sawdust, the high striker's bell, squeaky shoes;
   * its painted faces (decals): canvas in stripes and scallops, posters,
     the wagons' wheels and gilt panels, the sideshow's banners, the shops'
     windows, coats for the zebras, the star traps' lids;
   * its twist as the Game View draws it (RailTwists.elephant, for the
     plugin in rail_rivals.js): Marguerite herself, wherever the server says
     she has got to, the peanuts by the barrel, a sack on whoever carries
     one, the clockwork mice on their stands and off after her, the springs
     and the cannons going off;
   * its moving scenery (rigs): the crowd, the trapeze, the great wheel, the
     gallopers, the swing chairs, animals out for a stroll, the band, swan
     boats, horses round a ring, clowns, balloons, bulbs, bunting and flags;
   * its arrival scene and its world-page picture. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, PI = Math.PI;

  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function h1(n) { var s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
  function seeded(n) {
    var x = (n * 2654435761) % 4294967296;
    return function () { x = (x * 1664525 + 1013904223) % 4294967296; return x / 4294967296; };
  }

  // the palette the place is painted in (circus.py's)
  var RED = '#e03426', RED_DARK = '#a82018', CREAM = '#fff0cf', TEAL = '#17a59c', TEAL_DARK = '#0e6f6c';
  var GOLD = '#f7b92c', GOLD_DARK = '#c98a1a', PLUM = '#6b2a62', LILAC = '#a98ae0', PINK = '#ff8fb4';
  var NAVY = '#2b3a86', INK = '#2c1826', SKYBLUE = '#58b8f0', WHITE = '#fffaf0', BULB = '#ffe9a0';
  var CARNIVAL = [RED, GOLD, TEAL, PINK, SKYBLUE, LILAC, CREAM];

  // ============================================================= decals
  /* The circus's painted faces, drawn once into the atlas the first time
     anything asks for them (a map part names them in its "dec"). */
  var T = global.Textures;
  var S = (T && T.CELL) || 128;
  function painter(name, fn) { if (T && T.registerPainter) T.registerPainter(name, fn); }

  function star(c, x, y, r, inner, points, turn, fill, line, lw) {
    c.beginPath();
    for (var k = 0; k < points * 2; k++) {
      var a = turn + k * PI / points, rr = k % 2 ? inner : r;
      if (k) c.lineTo(x + Math.sin(a) * rr, y - Math.cos(a) * rr); else c.moveTo(x + Math.sin(a) * rr, y - Math.cos(a) * rr);
    }
    c.closePath();
    if (fill) { c.fillStyle = fill; c.fill(); }
    if (line) { c.strokeStyle = line; c.lineWidth = lw || 3; c.stroke(); }
  }
  function disc(c, x, y, r, fill, line, lw) {
    c.beginPath(); c.arc(x, y, r, 0, TAU);
    if (fill) { c.fillStyle = fill; c.fill(); }
    if (line) { c.strokeStyle = line; c.lineWidth = lw || 3; c.stroke(); }
  }
  function words(c, text, x, y, size, fill, wide, face) {
    c.save();
    c.fillStyle = fill; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.font = 'bold ' + size + 'px ' + (face || "Georgia, 'Times New Roman', serif");
    var w = c.measureText(text).width, room = wide || S - 10;
    c.translate(x, y);
    if (w > room) c.scale(room / w, 1);
    c.fillText(text, 0, 0);
    c.restore();
  }
  function heart(c, x, y, r, fill) {
    c.fillStyle = fill;
    c.beginPath();
    c.moveTo(x, y + r);
    c.bezierCurveTo(x - r * 1.7, y - r * 0.2, x - r * 0.9, y - r * 1.4, x, y - r * 0.45);
    c.bezierCurveTo(x + r * 0.9, y - r * 1.4, x + r * 1.7, y - r * 0.2, x, y + r);
    c.fill();
  }

  // ---- canvas
  // round a pole: a slanting stripe that joins up with itself
  painter('ct_barber', function (c) {
    c.fillStyle = CREAM; c.fillRect(0, 0, S, S);
    c.fillStyle = RED;
    for (var k = -2; k < 4; k++) {
      c.beginPath();
      c.moveTo(k * S / 2, S); c.lineTo(k * S / 2 + S / 4, S); c.lineTo(k * S / 2 + S / 4 + S / 2, 0); c.lineTo(k * S / 2 + S / 2, 0);
      c.fill();
    }
    c.fillStyle = GOLD; c.fillRect(0, 0, S, 5); c.fillRect(0, S - 5, S, 5);
  });
  function gores(n, a, b) {
    return function (c) {
      for (var k = 0; k < n; k++) { c.fillStyle = k % 2 ? a : b; c.fillRect(k * S / n, 0, S / n + 1, S); }
      c.fillStyle = 'rgba(60,20,20,0.18)';
      for (k = 0; k < n; k++) c.fillRect(k * S / n, 0, 1.5, S);
    };
  }
  painter('ct_gores', gores(16, RED, CREAM));
  painter('ct_gores2', gores(12, TEAL, CREAM));
  painter('ct_gores3', gores(12, GOLD, PLUM));
  painter('ct_gores4', gores(12, PINK, WHITE));
  painter('ct_balloon', function (c) {
    var cols = [RED, GOLD, TEAL, CREAM, PINK, SKYBLUE, GOLD, LILAC];
    for (var k = 0; k < 16; k++) { c.fillStyle = cols[k % 8]; c.fillRect(k * S / 16, 0, S / 16 + 1, S); }
    c.fillStyle = NAVY; c.fillRect(0, 54, S, 20);
    for (k = 0; k < 8; k++) star(c, 8 + k * 16, 64, 7, 3, 5, 0, GOLD);
  });
  function valance(a, b, bead) {
    return function (c) {
      c.clearRect(0, 0, S, S);
      var n = 4, w = S / n;
      for (var k = 0; k < n; k++) {
        c.fillStyle = k % 2 ? a : b;
        c.beginPath(); c.moveTo(k * w, 0); c.lineTo(k * w + w, 0); c.lineTo(k * w + w, 62);
        c.arc(k * w + w / 2, 62, w / 2, 0, PI); c.closePath(); c.fill();
        c.strokeStyle = bead; c.lineWidth = 6;
        c.beginPath(); c.arc(k * w + w / 2, 62, w / 2 - 3, 0, PI); c.stroke();
        disc(c, k * w + w / 2, 100, 6, bead);
      }
      c.fillStyle = bead; c.fillRect(0, 0, S, 12);
    };
  }
  painter('ct_valance1', valance(RED, CREAM, GOLD));
  painter('ct_valance2', valance(TEAL, CREAM, GOLD));
  painter('ct_curtain', function (c) {
    var g;
    for (var k = 0; k < 8; k++) {
      g = c.createLinearGradient(k * 16, 0, k * 16 + 16, 0);
      g.addColorStop(0, '#8a1512'); g.addColorStop(0.45, '#e03426'); g.addColorStop(1, '#9a1a14');
      c.fillStyle = g; c.fillRect(k * 16, 0, 16.5, S);
    }
    c.fillStyle = GOLD; c.fillRect(0, S - 14, S, 8);
    for (k = 0; k < 16; k++) c.fillRect(k * 8 + 2, S - 8, 4, 8);
  });
  painter('ct_net', function (c) {
    c.clearRect(0, 0, S, S);
    c.strokeStyle = 'rgba(255,248,226,0.85)'; c.lineWidth = 1.6;
    c.beginPath();
    for (var k = 0; k <= 24; k++) { c.moveTo(k * S / 24, 0); c.lineTo(k * S / 24, S); }
    for (k = 0; k <= 10; k++) { c.moveTo(0, k * S / 10); c.lineTo(S, k * S / 10); }
    c.stroke();
    c.strokeStyle = 'rgba(224,52,38,0.9)'; c.lineWidth = 5; c.strokeRect(2, 2, S - 4, S - 4);
    star(c, 64, 64, 34, 15, 5, 0, 'rgba(247,185,44,0.85)');
  });

  // ---- stars and signs
  painter('ct_startrap', function (c) {
    c.fillStyle = RED; c.fillRect(0, 0, S, S);
    c.strokeStyle = GOLD; c.lineWidth = 8; c.strokeRect(4, 4, S - 8, S - 8);
    disc(c, 64, 64, 50, NAVY, GOLD, 4);
    star(c, 64, 64, 46, 19, 8, 0, GOLD, '#fff2c0', 2);
    c.strokeStyle = INK; c.lineWidth = 2;
    for (var k = 0; k < 8; k++) {
      var a = k * PI / 4 + PI / 8;
      c.beginPath(); c.moveTo(64, 64); c.lineTo(64 + Math.sin(a) * 50, 64 - Math.cos(a) * 50); c.stroke();
    }
    disc(c, 64, 64, 6, INK);
  });
  painter('ct_ringstar', function (c) {
    c.clearRect(0, 0, S, S);
    disc(c, 64, 64, 60, 'rgba(224,52,38,0.9)', GOLD, 5);
    star(c, 64, 64, 54, 24, 12, 0, CREAM);
    disc(c, 64, 64, 26, NAVY, GOLD, 4);
    star(c, 64, 64, 20, 8, 5, 0, GOLD);
  });
  painter('ct_heart', function (c) {
    c.clearRect(0, 0, S, S);
    heart(c, 64, 66, 46, '#ff3a78'); heart(c, 64, 64, 36, '#ff8fb4'); heart(c, 58, 58, 14, '#ffe0ec');
  });
  painter('ct_target', function (c) {
    c.clearRect(0, 0, S, S);
    [60, 48, 36, 24, 12].forEach(function (r, i) { disc(c, 64, 64, r, i % 2 ? CREAM : RED); });
    disc(c, 64, 64, 5, GOLD);
  });
  painter('ct_clock', function (c) {
    c.clearRect(0, 0, S, S);
    disc(c, 64, 64, 60, GOLD); disc(c, 64, 64, 53, CREAM, INK, 2);
    c.fillStyle = INK;
    for (var k = 0; k < 12; k++) {
      c.save(); c.translate(64, 64); c.rotate(k * PI / 6); c.fillRect(-2.5, -50, 5, k % 3 ? 8 : 14); c.restore();
    }
    disc(c, 64, 64, 5, INK);
  });
  painter('ct_check', function (c) {
    for (var x = 0; x < 8; x++) for (var y = 0; y < 8; y++) {
      c.fillStyle = (x + y) % 2 ? '#fffaf0' : '#e8584a'; c.fillRect(x * 16, y * 16, 16, 16);
    }
  });

  // ---- wagons
  painter('ct_wheel', function (c) {
    c.clearRect(0, 0, S, S);
    disc(c, 64, 64, 62, '#8a2a1c'); disc(c, 64, 64, 52, GOLD);
    for (var k = 0; k < 12; k++) {
      c.save(); c.translate(64, 64); c.rotate(k * PI / 6);
      c.fillStyle = k % 2 ? RED : CREAM;
      c.beginPath(); c.moveTo(0, 0); c.lineTo(-11, -50); c.lineTo(11, -50); c.closePath(); c.fill();
      c.restore();
    }
    disc(c, 64, 64, 52, null, INK, 2);
    disc(c, 64, 64, 15, RED_DARK, GOLD, 4); star(c, 64, 64, 10, 4, 5, 0, GOLD);
  });
  painter('ct_gilt', function (c) {
    c.fillStyle = GOLD_DARK; c.fillRect(0, 0, S, S);
    c.fillStyle = GOLD; c.fillRect(4, 4, S - 8, S - 8);
    var g = c.createLinearGradient(0, 20, 0, 108);
    g.addColorStop(0, '#6a7ae0'); g.addColorStop(1, '#ffc0d2');
    c.fillStyle = g;
    c.beginPath(); c.ellipse(64, 64, 48, 42, 0, 0, TAU); c.fill();
    c.strokeStyle = RED_DARK; c.lineWidth = 4; c.stroke();
    // a prancing horse with a plume
    c.fillStyle = WHITE;
    c.beginPath(); c.ellipse(60, 70, 22, 11, -0.25, 0, TAU); c.fill();
    c.beginPath(); c.moveTo(74, 66); c.lineTo(84, 38); c.lineTo(98, 46); c.lineTo(90, 54); c.lineTo(82, 74); c.fill();
    c.strokeStyle = WHITE; c.lineWidth = 5;
    c.beginPath(); c.moveTo(74, 74); c.lineTo(90, 84); c.lineTo(84, 94); c.moveTo(48, 76); c.lineTo(40, 98); c.moveTo(56, 80); c.lineTo(56, 100); c.stroke();
    c.strokeStyle = PINK; c.lineWidth = 4; c.beginPath(); c.moveTo(86, 38); c.quadraticCurveTo(80, 22, 92, 22); c.stroke();
    [[14, 14], [114, 14], [14, 114], [114, 114]].forEach(function (p) {
      disc(c, p[0], p[1], 11, RED, CREAM, 3); disc(c, p[0], p[1], 4, GOLD);
    });
  });

  // ---- posters: what the billposter has been round with
  function poster(bg, frame, fn) {
    return function (c) {
      c.fillStyle = frame; c.fillRect(0, 0, S, S);
      c.fillStyle = bg; c.fillRect(5, 5, S - 10, S - 10);
      fn(c);
      c.fillStyle = 'rgba(90,50,20,0.10)'; c.fillRect(0, 62, S, 2); c.fillRect(62, 0, 2, S);
    };
  }
  function elephantFace(c, x, y, s, skin) {
    c.fillStyle = skin;
    c.beginPath(); c.ellipse(x - 26 * s, y, 18 * s, 22 * s, 0.2, 0, TAU); c.ellipse(x + 26 * s, y, 18 * s, 22 * s, -0.2, 0, TAU); c.fill();
    c.fillStyle = '#f2a8b8';
    c.beginPath(); c.ellipse(x - 27 * s, y, 11 * s, 15 * s, 0.2, 0, TAU); c.ellipse(x + 27 * s, y, 11 * s, 15 * s, -0.2, 0, TAU); c.fill();
    c.fillStyle = skin;
    c.fillRect(x - 17 * s, y - 20 * s, 34 * s, 36 * s);
    c.fillRect(x - 6 * s, y + 10 * s, 12 * s, 30 * s); c.fillRect(x - 6 * s, y + 32 * s, 24 * s, 9 * s);
    c.fillStyle = INK; c.fillRect(x - 12 * s, y - 6 * s, 5 * s, 6 * s); c.fillRect(x + 7 * s, y - 6 * s, 5 * s, 6 * s);
    c.fillStyle = WHITE; c.fillRect(x - 15 * s, y + 14 * s, 5 * s, 12 * s); c.fillRect(x + 10 * s, y + 14 * s, 5 * s, 12 * s);
    c.fillStyle = GOLD; c.fillRect(x - 17 * s, y - 24 * s, 34 * s, 6 * s);
    star(c, x, y - 24 * s, 8 * s, 3.5 * s, 5, 0, RED);
  }
  painter('ct_poster1', poster('#ffd86a', RED, function (c) {
    words(c, 'MARGUERITE', 64, 17, 19, RED_DARK, 112);
    elephantFace(c, 64, 58, 0.95, '#8d93a6');
    words(c, 'PUSHES ANYTHING', 64, 104, 13, INK, 108);
    words(c, 'FOR PEANUTS', 64, 117, 12, RED_DARK, 100);
  }));
  painter('ct_poster2', poster(CREAM, INK, function (c) {
    words(c, 'LOST', 64, 19, 25, RED, 100);
    // the ringmaster's moustache, and nothing else
    c.fillStyle = INK;
    c.beginPath(); c.moveTo(64, 56);
    c.bezierCurveTo(50, 40, 30, 48, 14, 72); c.bezierCurveTo(30, 74, 52, 78, 64, 64);
    c.bezierCurveTo(76, 78, 98, 74, 114, 72); c.bezierCurveTo(98, 48, 78, 40, 64, 56); c.fill();
    words(c, 'ONE MOUSTACHE', 64, 90, 13, INK, 106);
    words(c, 'ANSWERS TO "GERALD"', 64, 104, 11, INK, 108);
    words(c, 'REWARD: 1 PIE', 64, 117, 11, RED_DARK, 100);
  }));
  painter('ct_poster3', poster('#8a4ab0', GOLD, function (c) {
    words(c, 'THE FLYING', 64, 16, 14, CREAM, 100); words(c, 'FANDANGOS', 64, 31, 18, GOLD, 110);
    c.strokeStyle = CREAM; c.lineWidth = 2;
    c.beginPath(); c.moveTo(30, 40); c.lineTo(46, 66); c.moveTo(98, 40); c.lineTo(84, 60); c.stroke();
    c.strokeStyle = PINK; c.lineWidth = 9; c.lineCap = 'round';
    c.beginPath(); c.moveTo(48, 70); c.lineTo(62, 84); c.lineTo(58, 100); c.moveTo(62, 84); c.lineTo(74, 98); c.stroke();
    disc(c, 44, 66, 7, CREAM); c.strokeStyle = SKYBLUE; c.beginPath(); c.moveTo(82, 64); c.lineTo(94, 76); c.lineTo(108, 70); c.stroke();
    disc(c, 80, 60, 7, CREAM);
    words(c, 'NO NET! (one net)', 64, 116, 12, CREAM, 106);
  }));
  painter('ct_poster4', poster('#ff7a4a', NAVY, function (c) {
    words(c, 'CANNONBALL', 64, 17, 18, NAVY, 112); words(c, 'CORA', 64, 34, 20, CREAM, 100);
    c.save(); c.translate(34, 98); c.rotate(-0.7); c.fillStyle = RED_DARK; c.fillRect(-8, -13, 48, 26); c.fillStyle = GOLD; c.fillRect(34, -15, 7, 30); c.restore();
    disc(c, 30, 104, 13, GOLD, INK, 3);
    star(c, 72, 66, 16, 7, 8, 0, '#ffe08a');
    c.fillStyle = CREAM; c.beginPath(); c.ellipse(96, 50, 15, 6, -0.7, 0, TAU); c.fill(); disc(c, 108, 41, 6, RED);
    words(c, 'COMES DOWN DAILY', 74, 117, 11, NAVY, 92);
  }));
  painter('ct_poster5', poster('#2a9a72', CREAM, function (c) {
    words(c, 'THE LAZIEST LIONS', 64, 17, 14, CREAM, 112);
    disc(c, 64, 62, 34, '#a8582a'); disc(c, 64, 62, 24, '#f0b050');
    c.strokeStyle = INK; c.lineWidth = 3; c.beginPath(); c.moveTo(48, 58); c.lineTo(58, 58); c.moveTo(70, 58); c.lineTo(80, 58); c.stroke();
    c.fillStyle = INK; c.fillRect(60, 64, 8, 5); c.beginPath(); c.ellipse(64, 78, 7, 8, 0, 0, TAU); c.fill();
    words(c, 'IN THE WORLD', 64, 107, 13, CREAM, 100); words(c, 'please do not wake', 64, 119, 10, '#bff0d8', 96);
  }));
  painter('ct_poster6', poster('#f7b92c', PLUM, function (c) {
    words(c, 'TONIGHT', 64, 20, 24, RED_DARK, 110); words(c, 'ONLY!', 64, 42, 22, RED_DARK, 100);
    c.fillStyle = PLUM; c.fillRect(12, 56, 104, 3);
    words(c, '(and tomorrow)', 64, 70, 13, PLUM, 104); words(c, '(and Thursday,', 64, 85, 13, PLUM, 104);
    words(c, 'if it stays dry)', 64, 100, 13, PLUM, 104);
    star(c, 24, 116, 7, 3, 5, 0, RED); star(c, 64, 116, 7, 3, 5, 0, RED); star(c, 104, 116, 7, 3, 5, 0, RED);
  }));

  // ---- the sideshow's banner line
  function banner(top, bottom, fn) {
    return function (c) {
      var g = c.createLinearGradient(0, 0, 0, S);
      g.addColorStop(0, top); g.addColorStop(1, bottom);
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      c.strokeStyle = GOLD; c.lineWidth = 6; c.strokeRect(3, 3, S - 6, S - 6);
      c.strokeStyle = RED_DARK; c.lineWidth = 2; c.strokeRect(9, 9, S - 18, S - 18);
      fn(c);
    };
  }
  painter('ct_banner1', banner('#58b8f0', '#fff0cf', function (c) {
    // an empty armchair, a hat over it and a newspaper in front of it
    c.fillStyle = '#c84a5a'; c.fillRect(38, 58, 52, 40); c.fillRect(30, 68, 12, 34); c.fillRect(86, 68, 12, 34); c.fillRect(38, 40, 52, 22);
    c.fillStyle = INK; c.fillRect(48, 28, 32, 5); c.fillRect(54, 14, 20, 15);
    c.fillStyle = WHITE; c.save(); c.translate(64, 70); c.rotate(-0.08); c.fillRect(-24, -11, 48, 24);
    c.fillStyle = '#888'; for (var k = 0; k < 4; k++) { c.fillRect(-20, -6 + k * 5, 17, 2); c.fillRect(3, -6 + k * 5, 17, 2); }
    c.restore();
    words(c, 'THE INVISIBLE MAN', 64, 112, 13, RED_DARK, 106);
  }));
  painter('ct_banner2', banner('#f7b92c', '#ff8fb4', function (c) {
    c.fillStyle = INK; c.fillRect(20, 44, 88, 5); c.fillRect(18, 30, 9, 33); c.fillRect(101, 30, 9, 33);
    c.fillStyle = '#3a2a2a'; disc(c, 64, 60, 3, '#3a2a2a');
    c.strokeStyle = '#3a2a2a'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(64, 58); c.lineTo(58, 49); c.moveTo(64, 58); c.lineTo(70, 49); c.stroke();
    c.strokeStyle = RED_DARK; c.lineWidth = 2; c.beginPath(); c.moveTo(90, 86); c.lineTo(68, 64); c.stroke();
    words(c, '(him)', 98, 88, 11, RED_DARK, 40);
    words(c, 'THE STRONGEST', 64, 20, 13, RED_DARK, 104); words(c, 'FLEA ALIVE', 64, 110, 17, RED_DARK, 104);
  }));
  painter('ct_banner3', banner('#17a59c', '#a8ecc8', function (c) {
    // a room the wrong way up
    c.fillStyle = '#8a5a3a'; c.fillRect(34, 22, 60, 5); c.fillRect(40, 27, 5, 20); c.fillRect(83, 27, 5, 20);
    c.fillStyle = WHITE; c.fillRect(56, 27, 10, 9); c.fillStyle = PINK; c.fillRect(70, 27, 8, 14);
    c.save(); c.translate(64, 78); c.rotate(PI); c.fillStyle = '#6a5a48'; c.fillRect(-9, -16, 18, 22); disc(c, 0, -24, 9, '#e8d9b8'); c.fillStyle = INK; c.fillRect(-9, 6, 7, 12); c.fillRect(2, 6, 7, 12); c.restore();
    words(c, 'THE UPSIDE-DOWN', 64, 103, 12, RED_DARK, 104); words(c, 'ROOM', 64, 116, 13, RED_DARK, 60);
  }));
  painter('ct_banner4', banner('#6b2a62', '#2c1826', function (c) {
    words(c, 'THIS WAY TO', 64, 24, 14, CREAM, 100);
    words(c, 'THE GREAT', 64, 44, 18, GOLD, 104);
    words(c, 'EGRESS', 64, 70, 30, '#ffe08a', 110);
    c.strokeStyle = GOLD; c.lineWidth = 6; c.beginPath(); c.moveTo(28, 98); c.lineTo(92, 98); c.moveTo(80, 86); c.lineTo(94, 98); c.lineTo(80, 110); c.stroke();
  }));
  painter('ct_clownface', function (c) {
    c.clearRect(0, 0, S, S);
    disc(c, 22, 46, 20, '#ff7a2a'); disc(c, 106, 46, 20, '#ff7a2a'); disc(c, 34, 22, 16, '#ff7a2a'); disc(c, 94, 22, 16, '#ff7a2a');
    disc(c, 64, 66, 50, '#fffaf0', '#e8d8c0', 2);
    c.fillStyle = SKYBLUE; c.beginPath(); c.moveTo(44, 24); c.lineTo(54, 56); c.lineTo(34, 56); c.fill(); c.beginPath(); c.moveTo(84, 24); c.lineTo(94, 56); c.lineTo(74, 56); c.fill();
    disc(c, 44, 52, 7, INK); disc(c, 84, 52, 7, INK); disc(c, 46, 50, 2.5, WHITE); disc(c, 86, 50, 2.5, WHITE);
    disc(c, 64, 70, 12, RED); disc(c, 60, 66, 4, '#ff8a7a');
    c.strokeStyle = RED; c.lineWidth = 7; c.beginPath(); c.arc(64, 74, 32, 0.25, PI - 0.25); c.stroke();
    disc(c, 32, 78, 8, 'rgba(255,143,180,0.8)'); disc(c, 96, 78, 8, 'rgba(255,143,180,0.8)');
  });

  // ---- the town
  function sash(wall, glass, blind, box) {
    return function (c) {
      c.fillStyle = wall; c.fillRect(0, 0, S, S);
      c.fillStyle = 'rgba(0,0,0,0.07)'; for (var k = 0; k < 11; k++) c.fillRect(0, k * 12, S, 2);
      [[14, 14], [72, 14]].forEach(function (p) {
        c.fillStyle = WHITE; c.fillRect(p[0] - 5, p[1] - 5, 52, 88);
        c.fillStyle = glass; c.fillRect(p[0], p[1], 42, 76);
        c.fillStyle = blind; c.fillRect(p[0], p[1], 42, 18);
        c.fillStyle = 'rgba(255,255,255,0.65)'; c.beginPath(); c.moveTo(p[0], p[1] + 18); c.quadraticCurveTo(p[0] + 14, p[1] + 40, p[0], p[1] + 62); c.fill();
        c.beginPath(); c.moveTo(p[0] + 42, p[1] + 18); c.quadraticCurveTo(p[0] + 28, p[1] + 40, p[0] + 42, p[1] + 62); c.fill();
        c.fillStyle = WHITE; c.fillRect(p[0] + 19, p[1], 4, 76); c.fillRect(p[0], p[1] + 36, 42, 4);
        c.fillStyle = box; c.fillRect(p[0] - 6, p[1] + 80, 54, 12);
        for (k = 0; k < 6; k++) { disc(c, p[0] + k * 8.5, p[1] + 78, 5, k % 2 ? RED : PINK); disc(c, p[0] + 4 + k * 8, p[1] + 81, 3, '#5cae4a'); }
      });
    };
  }
  painter('ct_sash1', sash('#f4c24a', '#ffe9b0', TEAL, '#8a5a3a'));
  painter('ct_sash2', sash('#58b8c8', '#ffe2a0', RED, '#6a4a3a'));
  painter('ct_sash3', sash('#f08a9a', '#fff0c0', NAVY, '#7a4a3a'));
  painter('ct_sash4', sash('#a98ae0', '#ffe8b0', GOLD, '#6a4a3a'));
  painter('ct_sash5', sash('#e8674a', '#ffe9b0', CREAM, '#5a3a2a'));
  painter('ct_shelf', function (c) {
    var rnd = seeded(7), cols = [RED, GOLD, TEAL, PINK, SKYBLUE, LILAC, CREAM, '#5cae4a'];
    c.fillStyle = '#6a4430'; c.fillRect(0, 0, S, S);
    for (var r = 0; r < 4; r++) {
      c.fillStyle = '#4a2e20'; c.fillRect(4, 4 + r * 31, S - 8, 25);
      for (var x = 8; x < S - 12;) {
        var w = 6 + rnd() * 9, h = 12 + rnd() * 11;
        c.fillStyle = cols[Math.floor(rnd() * cols.length)];
        if (rnd() < 0.3) disc(c, x + w / 2, 29 + r * 31 - w / 2, w / 2, c.fillStyle); else c.fillRect(x, 29 + r * 31 - h, w, h);
        x += w + 2;
      }
      c.fillStyle = '#c89a5a'; c.fillRect(0, 29 + r * 31, S, 5);
    }
  });
  painter('ct_menu', function (c) {
    c.fillStyle = '#8a5a3a'; c.fillRect(0, 0, S, S); c.fillStyle = '#22382e'; c.fillRect(6, 6, S - 12, S - 12);
    words(c, 'COOKHOUSE', 64, 20, 15, '#fff0cf', 104);
    ['pancakes .... 1p', 'more pancakes 1p', 'all of them .. 3p', 'pie (eating) . 2p', 'pie (throwing) 1p', 'hay ..... ask M.'].forEach(function (t, i) {
      words(c, t, 64, 40 + i * 14, 11, i === 5 ? '#ffe08a' : '#e8f4ea', 104, 'Courier New, monospace');
    });
  });

  // ---- coats for the menagerie, printed all the way round (dw)
  painter('ct_zebra', function (c) {
    c.fillStyle = '#fbf6ec'; c.fillRect(0, 0, S, S);
    c.strokeStyle = '#22191c'; c.lineWidth = 7;
    for (var k = 0; k < 8; k++) {
      c.beginPath();
      for (var y = -4; y <= S + 4; y += 8) {
        var x = k * 16 + 8 + Math.sin(y * 0.075 + k * 0.9) * 5;
        if (y < 0) c.moveTo(x, y); else c.lineTo(x, y);
      }
      c.stroke();
    }
  });
  painter('ct_harlequin', function (c) {
    var cols = [RED, GOLD, TEAL, CREAM];
    for (var x = -1; x < 5; x++) for (var y = -1; y < 5; y++) {
      c.fillStyle = cols[((x + y * 2) % 4 + 4) % 4];
      c.beginPath(); c.moveTo(x * 32 + 16, y * 32 - 0); c.lineTo(x * 32 + 32, y * 32 + 16); c.lineTo(x * 32 + 16, y * 32 + 32); c.lineTo(x * 32, y * 32 + 16); c.fill();
      c.fillStyle = cols[((x + y * 2 + 1) % 4 + 4) % 4];
      c.beginPath(); c.moveTo(x * 32 + 32, y * 32 + 16); c.lineTo(x * 32 + 48, y * 32 + 32); c.lineTo(x * 32 + 32, y * 32 + 48); c.lineTo(x * 32 + 16, y * 32 + 32); c.fill();
    }
  });
  painter('ct_blanket', function (c) {
    c.fillStyle = RED; c.fillRect(0, 0, S, S);
    c.strokeStyle = GOLD; c.lineWidth = 9; c.strokeRect(7, 7, S - 14, S - 14);
    c.strokeStyle = CREAM; c.lineWidth = 2; c.strokeRect(17, 17, S - 34, S - 34);
    disc(c, 64, 64, 34, TEAL, GOLD, 5); star(c, 64, 64, 28, 12, 8, 0, CREAM); words(c, 'M', 64, 66, 26, RED_DARK, 40);
    [[26, 26], [102, 26], [26, 102], [102, 102]].forEach(function (p) { star(c, p[0], p[1], 9, 4, 5, 0, GOLD); });
  });

  // ============================================================= sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    // four bars of a gallop, on whatever the band has
    GA.register('rr_circus_band', function (vol) {
      var tune = [784, 740, 784, 740, 698, 659, 622, 587, 523, 587, 659, 698, 784, 880, 784, 0, 784, 740, 784, 740, 698, 659, 622, 587,
                  523, 659, 587, 494, 523, 0, 523, 0];
      tune.forEach(function (f, i) {
        if (f) this.later(i * 118, function () { this.tone({ type: 'square', freq: f, dur: 0.1, gain: 0.018 * vol }); });
        if (i % 2 === 0) this.later(i * 118, function () { this.tone({ type: 'triangle', freq: i % 4 ? 196 : 131, dur: 0.1, gain: 0.05 * vol }); });
        if (i % 4 === 2) this.later(i * 118, function () { this.noise({ filter: 'highpass', freq: 5000, dur: 0.05, gain: 0.03 * vol }); });
      }, this);
    });
    GA.register('rr_circus_organ', function (vol) {
      [523, 659, 784, 659, 523, 659, 784, 1047, 988, 784, 659, 784, 698, 587, 494, 587].forEach(function (f, i) {
        this.later(i * 190, function () {
          this.tone({ type: 'square', freq: f, dur: 0.17, gain: 0.016 * vol }); this.tone({ type: 'sine', freq: f * 2, dur: 0.17, gain: 0.02 * vol });
          if (i % 2 === 0) this.tone({ type: 'triangle', freq: f / 4, dur: 0.16, gain: 0.05 * vol });
        });
      }, this);
    });
    GA.register('rr_circus_roll', function (vol) {
      for (var i = 0; i < 22; i++) {
        (function (k) { this.later(k * 42, function () { this.noise({ filter: 'bandpass', freq: 900, dur: 0.05, gain: (0.02 + k * 0.004) * vol }); }); }).call(this, i);
      }
      this.later(960, function () { this.noise({ filter: 'highpass', freq: 3600, dur: 0.7, gain: 0.12 * vol }); this.tone({ type: 'sine', freq: 90, freqEnd: 45, dur: 0.3, gain: 0.2 * vol }); });
    });
    GA.register('rr_circus_cannon', function (vol) {
      this.tone({ type: 'sine', freq: 120, freqEnd: 30, dur: 0.7, gain: 0.4 * vol });
      this.noise({ filter: 'lowpass', freq: 1400, freqEnd: 120, dur: 0.6, gain: 0.35 * vol });
      this.later(180, function () { this.tone({ type: 'sine', freq: 420, freqEnd: 1500, dur: 1.1, gain: 0.04 * vol }); });
    });
    GA.register('rr_circus_fuse', function (vol) { this.noise({ filter: 'highpass', freq: 4500, dur: 0.8, gain: 0.07 * vol }); });
    GA.register('rr_circus_boing', function (vol) {
      this.tone({ type: 'sine', freq: 150, freqEnd: 620, dur: 0.22, gain: 0.16 * vol });
      this.later(200, function () { this.tone({ type: 'sine', freq: 520, freqEnd: 300, dur: 0.16, gain: 0.07 * vol }); });
    });
    GA.register('rr_circus_trap', function (vol) {
      this.noise({ filter: 'bandpass', freq: 500, dur: 0.12, gain: 0.2 * vol });
      this.tone({ type: 'triangle', freq: 220, freqEnd: 880, dur: 0.26, gain: 0.1 * vol });
      this.later(90, function () { this.noise({ filter: 'highpass', freq: 2600, dur: 0.18, gain: 0.08 * vol }); });
    });
    GA.register('rr_circus_peanuts', function (vol) {
      for (var i = 0; i < 9; i++) this.later(i * 34, function () { this.noise({ filter: 'bandpass', freq: 1700 + Math.random() * 900, dur: 0.03, gain: 0.08 * vol }); });
    });
    GA.register('rr_circus_munch', function (vol) {
      [0, 210, 420].forEach(function (ms) { this.later(ms, function () { this.noise({ filter: 'lowpass', freq: 700, dur: 0.12, gain: 0.14 * vol }); }); }, this);
    });
    GA.register('rr_circus_wind', function (vol) {
      for (var i = 0; i < 10; i++) this.later(i * 90, function () { this.tone({ type: 'square', freq: 1900, dur: 0.015, gain: 0.03 * vol }); this.noise({ filter: 'highpass', freq: 3000, dur: 0.02, gain: 0.03 * vol }); });
    });
    GA.register('rr_circus_squeak', function (vol) {
      for (var i = 0; i < 7; i++) (function (k) { this.later(k * 110, function () { this.tone({ type: 'sine', freq: 2300 + (k % 2) * 500, freqEnd: 2700, dur: 0.05, gain: 0.05 * vol }); }); }).call(this, i);
    });
    GA.register('rr_circus_stomp', function (vol) { this.tone({ type: 'sine', freq: 62, freqEnd: 34, dur: 0.2, gain: 0.26 * vol }); this.noise({ filter: 'lowpass', freq: 240, dur: 0.12, gain: 0.12 * vol }); });
    GA.register('rr_circus_ding', function (vol) { this.tone({ type: 'sine', freq: 1568, dur: 1.2, gain: 0.12 * vol }); this.tone({ type: 'sine', freq: 3136, dur: 0.7, gain: 0.05 * vol }); });
    GA.register('rr_circus_honk', function (vol) {
      this.tone({ type: 'sawtooth', freq: 330, freqEnd: 290, dur: 0.14, gain: 0.08 * vol });
      this.later(170, function () { this.tone({ type: 'sawtooth', freq: 250, freqEnd: 220, dur: 0.2, gain: 0.08 * vol }); });
    });
    GA.register('rr_circus_splat', function (vol) { this.noise({ filter: 'lowpass', freq: 900, freqEnd: 200, dur: 0.18, gain: 0.2 * vol }); });
    GA.register('rr_circus_cheer', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1100, freqEnd: 1500, dur: 1.6, gain: 0.09 * vol });
      this.later(200, function () { this.noise({ filter: 'bandpass', freq: 1900, dur: 1.2, gain: 0.05 * vol }); });
    });
    GA.register('rr_circus_gasp', function (vol) { this.noise({ filter: 'bandpass', freq: 700, freqEnd: 1500, dur: 0.5, gain: 0.08 * vol }); });
    GA.register('rr_circus_splash', function (vol) { this.noise({ filter: 'lowpass', freq: 1600, freqEnd: 300, dur: 0.6, gain: 0.18 * vol }); });
    GA.register('rr_circus_arf', function (vol) {
      [0, 190].forEach(function (ms) { this.later(ms, function () { this.tone({ type: 'sawtooth', freq: 420, freqEnd: 250, dur: 0.12, gain: 0.07 * vol }); }); }, this);
    });
  }

  // =========================================================== helpers
  var Rigs = global.Rigs;
  if (!Rigs) return;
  var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, hash = Rigs.hash, wander = Rigs.wander;
  var F = global.Fauna;

  function mix(a, b, k) { return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; }
  function bell(k) { return Math.sin(clamp(k, 0, 1) * PI); }
  function seg(t, a, b) { return clamp((t - a) / (b - a), 0, 1); }
  function facing(a, b) { return Math.atan2(b[0] - a[0], b[2] - a[2]); }
  function wrap(a) { while (a > PI) a -= TAU; while (a < -PI) a += TAU; return a; }
  function away(pen, p) { return pen.eye ? Math.hypot(p[0] - pen.eye[0], (p[1] - pen.eye[1]) * 0.7, p[2] - pen.eye[2]) : 0; }
  function heard(pen, p) { return pen.eye ? Math.hypot(p[0] - pen.eye[0], p[1] - pen.eye[1], p[2] - pen.eye[2]) : 1e9; }
  function rgbOf(hex) { return Rigs.rgb(hex); }
  function players(ctx) { return ctx && ctx.players ? ctx.players() : []; }
  function nearest(ctx, at) {
    var best = null, bd = 1e9;
    players(ctx).forEach(function (pl) {
      var d = Math.hypot(pl.pos[0] - at[0], pl.pos[1] - at[1], pl.pos[2] - at[2]);
      if (d < bd) { bd = d; best = pl; }
    });
    return { p: best, d: bd };
  }
  function twistOf(ctx) { var tw = ctx && ctx.twist ? ctx.twist() : null; return (tw && tw.el) || null; }
  /* Where a point goes along a polyline [[x, y, z]...] closed on itself,
     ``d`` along it: {p, yaw}. */
  function looper(path) {
    var cum = [0], n = path.length;
    for (var i = 0; i < n; i++) {
      var a = path[i], b = path[(i + 1) % n];
      cum.push(cum[i] + Math.hypot(b[0] - a[0], b[2] - a[2]));
    }
    return { length: cum[n], at: function (d) {
      d = ((d % cum[n]) + cum[n]) % cum[n];
      var k = 0;
      while (k < n - 1 && cum[k + 1] <= d) k++;
      var a = path[k], b = path[(k + 1) % n], f = (d - cum[k]) / Math.max(1e-6, cum[k + 1] - cum[k]);
      return { p: mix(a, b, f), yaw: Math.atan2(b[0] - a[0], b[2] - a[2]) };
    } };
  }

  // ------------------------------------------------- people: hats and kit
  /* Everybody here is one of the maps' mannequins (static/js/game/
     mannequin.js): who somebody is, is a hat, a little kit and what they
     are up to. */
  var M = function () { return global.Mannequin; };
  function person(pen, f, o) { var m = M(); return m && o ? m.draw(pen, f, o) : null; }
  function wig(pen, top, o) {
    var c = o.wig || '#ff7a2a';
    pen.part(top, 'sph', [0.86, -0.5, -0.05], [1.0, 1.1, 1.0], c); pen.part(top, 'sph', [-0.86, -0.5, -0.05], [1.0, 1.1, 1.0], c);
    pen.part(top, 'sph', [0, -0.35, -0.55], [1.3, 1.0, 0.8], c);
    if (o.cone) { pen.part(top, 'cone', [0, 0.6, 0], [1.0, 1.5, 1.0], o.cone, { dec: 'ct_gores2', dw: 1 }); pen.part(top, 'sph', [0, 1.4, 0], [0.4, 0.4, 0.4], RED); }
    else { pen.part(top, 'cyl', [0.3, 0.2, 0], [1.1, 0.12, 1.1], INK, { rz: -0.25 }); pen.part(top, 'cyl', [0.4, 0.5, 0], [0.7, 0.6, 0.7], INK, { rz: -0.25 }); }
  }
  function plume(pen, top, o) {
    var t = o.t || 0, c = o.hatColour || PINK;
    pen.part(top, 'rbox', [0, -0.24, 0], [1.6, 0.34, 1.54], GOLD, { m: 'metal' });
    for (var k = -1; k <= 1; k++) {
      var g = child(top, [k * 0.3, 0, 0.45], -0.35 + Math.sin(t * 2 + k) * 0.08, 0, -k * 0.35);
      pen.part(g, 'box', [0, 0.9, 0], [0.4, 1.7, 0.16], c); pen.part(g, 'box', [0, 1.8, -0.16], [0.52, 0.5, 0.2], WHITE, { rx: -0.6 });
    }
  }
  function pillbox(pen, top, o) {
    var c = o.hatColour || RED;
    pen.part(top, 'cyl', [0, 0.12, 0], [1.5, 0.7, 1.46], c); pen.part(top, 'cyl', [0, -0.16, 0], [1.6, 0.16, 1.56], GOLD);
    pen.part(top, 'box', [0.72, -0.5, 0.3], [0.08, 0.7, 0.08], GOLD);
  }
  var KIT = {
    nose: function (pen, B, fr) { pen.part(fr.head, 'sph', [0, B.head.y - 0.06, B.head.size[2] / 2 + 0.14], [0.44, 0.44, 0.44], RED); },
    ruff: function (pen, B, fr, o) {
      for (var k = 0; k < 2; k++) pen.part(fr.trunk, 'cyl', [0, B.neck.y - 0.12 + k * 0.16, 0], [2.1 - k * 0.5, 0.14, 1.9 - k * 0.45], k ? WHITE : (o.ruff || GOLD));
    },
    shoes: function (pen, B, fr, o) {
      ['l', 'r'].forEach(function (s) { pen.part(fr.foot[s], 'rbox', [0, -0.02, 0.62], [1.1, 0.42, 1.9], o.shoes || RED); });
    },
    buttons: function (pen, B, fr) {
      for (var k = 0; k < 2; k++) pen.part(fr.trunk, 'sph', [0, 0.8 + k * 0.7, B.torso[0].size[2] / 2 + 0.08], [0.42, 0.42, 0.3], k ? GOLD : TEAL);
    },
    sash: function (pen, B, fr, o) { pen.part(fr.trunk, 'box', [0, 1.1, 0], [0.4, 2.3, B.torso[0].size[2] + 0.1], o.sash || RED, { rz: 0.62 }); },
    cape: function (pen, B, fr, o) {
      var g = child(fr.trunk, [0, 1.9, -B.torso[0].size[2] / 2 - 0.05], 0.12 + Math.abs(Math.sin((o.t || 0) * 2)) * 0.1, 0, 0);
      pen.part(g, 'box', [0, -1.4, 0], [2.2, 2.9, 0.08], o.cape || RED);
    },
    tail: function (pen, B, fr, o) { pen.part(fr.trunk, 'box', [0, -0.5, -B.torso[0].size[2] / 2 - 0.05], [1.7, 1.6, 0.08], o.coat || RED); }
  };
  var CLOWN = [KIT.nose, KIT.ruff, KIT.shoes, KIT.buttons];
  var HELD = {
    popcorn: function (pen, h) {
      pen.part(h, 'box', [0, 0.05, 0.35], [0.6, 0.7, 0.5], CREAM, { dec: 'ct_gores' });
      for (var k = 0; k < 4; k++) pen.part(h, 'box', [-0.2 + (k % 2) * 0.36, 0.45, 0.24 + Math.floor(k / 2) * 0.24], [0.26, 0.24, 0.26], '#fff2b8');
    },
    floss: function (pen, h, o) { pen.part(h, 'cyl', [0, 0.1, 0.3], [0.1, 1.0, 0.1], CREAM); pen.part(h, 'sph', [0, 0.9, 0.3], [1.1, 1.2, 1.1], o.propColour || PINK); },
    lolly: function (pen, h) { pen.part(h, 'cyl', [0, 0.2, 0.3], [0.08, 1.1, 0.08], WHITE); pen.part(h, 'box', [0, 1.0, 0.3], [0.9, 0.9, 0.16], WHITE, { dec: 'ct_target' }); },
    ticket: function (pen, h) { pen.part(h, 'box', [0, 0.12, 0.3], [0.6, 0.3, 0.04], '#ffe08a'); },
    broom: function (pen, h) { pen.part(h, 'cyl', [0, -0.3, 0.3], [0.12, 4.4, 0.12], '#c89a5a', { rx: 0.35 }); pen.part(h, 'box', [0, -2.45, 1.05], [1.4, 0.5, 0.4], '#e8c05a'); },
    papers: function (pen, h) { for (var k = 0; k < 3; k++) pen.part(h, 'box', [0, 0.1 + k * 0.12, 0.3], [1.1, 0.1, 0.8], k % 2 ? '#e8e0d0' : WHITE); },
    paper: function (pen, h) { pen.part(h, 'box', [0, 0.4, 0.4], [0.9, 1.1, 0.06], WHITE, { rx: -0.2 }); },
    scissors: function (pen, h, o) { var k = Math.abs(Math.sin((o.t || 0) * 8)) * 0.4; pen.part(h, 'box', [0, 0.1, 0.5], [0.08, 0.08, 0.9], '#d8dce4', { m: 'metal', ry: k }); pen.part(h, 'box', [0, 0.1, 0.5], [0.08, 0.08, 0.9], '#d8dce4', { m: 'metal', ry: -k }); },
    pie: function (pen, h) { pen.part(h, 'cyl', [0, 0.2, 0.4], [1.2, 0.24, 1.2], '#e8b860'); pen.part(h, 'sph', [0, 0.42, 0.4], [1.0, 0.6, 1.0], WHITE); },
    dog: function (pen, h) { pen.part(h, 'box', [0, 0.2, 0.4], [0.34, 0.3, 1.0], '#e8b860'); pen.part(h, 'box', [0, 0.34, 0.4], [0.2, 0.2, 1.2], '#c8482a'); },
    megaphone: function (pen, h) { pen.part(h, 'cone', [0, 0.3, 0.7], [0.9, 1.5, 0.9], GOLD, { rx: -PI / 2 }); },
    cane: function (pen, h, o) { pen.part(h, 'cyl', [0, 0.2, 0.9], [0.12, 2.6, 0.12], INK, { rx: PI / 2 - 0.5 }); },
    fork: function (pen, h) { pen.part(h, 'cyl', [0, 0.2, 0.4], [0.12, 4.6, 0.12], '#c89a5a', { rx: 0.3 }); pen.part(h, 'box', [0, -2.0, 1.1], [0.9, 0.16, 0.5], '#8a9098', { m: 'metal' }); },
    bucket: function (pen, h, o) { pen.part(h, 'cyl', [0, -0.7, 0.1], [0.9, 0.9, 0.9], o.propColour || '#c8ccd6', { m: 'metal' }); },
    trunk: function (pen, h) { pen.part(h, 'box', [0.9, 0.3, 0.7], [2.8, 1.5, 1.4], NAVY); pen.part(h, 'box', [0.9, 0.3, 0.7], [0.3, 1.56, 1.46], GOLD); },
    mat: function (pen, h) { pen.part(h, 'cyl', [0, -0.1, 0.3], [0.8, 2.2, 0.8], '#b8703a', { rz: PI / 2 }); },
    parasol: function (pen, h, o) {
      pen.part(h, 'cyl', [0, 1.3, 0.2], [0.08, 2.8, 0.08], GOLD);
      pen.part(h, 'cone', [0, 2.9, 0.2], [3.4, 1.0, 3.4], o.propColour || PINK, { dec: 'ct_gores4', dw: 1, ry: (o.t || 0) * 1.5 });
    },
    handbell: function (pen, h, o) { var r = Math.sin((o.t || 0) * 14) * 0.5; pen.part(child(h, [0, 0, 0.2], r, 0, 0), 'cone', [0, 0.6, 0], [0.8, 0.9, 0.8], GOLD, { m: 'metal' }); },
    rope: function (pen, h) { pen.part(h, 'cyl', [0, 0, 0.1], [0.2, 0.9, 0.2], '#c8a878'); }
  };

  /* What each of them is doing: role -> the pose and the kit at ``t`` for
     somebody with the seed ``s``. */
  var HATS = ['cap', 'boater', 'sunhat', 'beanie', 'bowler', 'bucket', null, 'beret', 'cap', 'sunhat'];
  var BRIGHT = [RED, TEAL, GOLD, PINK, SKYBLUE, NAVY, PLUM, '#5cae4a'];
  function hatFor(s) { return { hat: HATS[Math.floor(hash(s * 1.7) * HATS.length)], hatColour: BRIGHT[Math.floor(hash(s * 2.9) * BRIGHT.length)], band: CREAM }; }
  var ROLES = {
    shopper: function (t, s) { var m = M(); return m.merge(m.idle(t, s), hatFor(s), { holdL: 'bag', la: -0.1, nod: 0.05 }); },
    talk: function (t, s) { var m = M(); return m.merge(m.idle(t, s), m.talk(t, s, 1), hatFor(s)); },
    talk2: function (t, s) { var m = M(); return m.merge(m.idle(t, s), m.talk(t + 1.6, s, -1), hatFor(s + 5)); },
    sweeper: function (t, s) { var m = M(), k = Math.sin(t * 2.4); return m.merge(m.idle(t, s), { hat: 'cap', hatColour: TEAL, hold: HELD.broom, aimR: [-0.4 + k * 0.5, 0.7, 1.7], aimL: [0.5 + k * 0.5, 1.3, 1.5], twist: k * 0.2, kit: [{ k: 'apron', c: CREAM }] }); },
    newsboy: function (t, s) { var m = M(); return m.merge(m.idle(t, s), m.wave(t * 0.6, -1), { hat: 'cap', hatColour: '#8a5a3a', scale: 0.84, holdL: HELD.papers, la: -1.1, hold: HELD.paper }); },
    clerk: function (t, s) { var m = M(); return m.merge(m.idle(t, s), { hat: pillbox, hatColour: RED, la: -0.5, ra: -0.5, kit: ['tie'] }); },
    keeper: function (t, s) { var m = M(); return m.merge(m.idle(t, s), { hat: s % 2 ? 'boater' : null, kit: [{ k: 'apron', c: s % 3 ? CREAM : TEAL }], la: -0.45, ra: -0.45, lx: 0.2, rx: 0.2 }); },
    barber: function (t, s) { var m = M(); return m.merge(m.idle(t, s), { kit: ['apron'], hold: HELD.scissors, aimR: [-0.6, 1.9 + Math.sin(t * 2) * 0.1, 1.7], la: -0.9 }); },
    baker: function (t, s) { var m = M(); return m.merge(m.idle(t, s), { hat: 'chef', kit: ['apron'], hold: HELD.pie, holdL: HELD.pie, ra: -1.4, la: -1.4, rx: 0.15, lx: 0.15 }); },
    porter: function (t, s) { var m = M(); return m.merge(m.idle(t, s), { hat: 'peaked', hatColour: NAVY, hold: 'flag', holdColour: GOLD, ra: -0.6 }); },
    traveller: function (t, s) { var m = M(); return m.merge(m.idle(t, s), { hat: 'bowler', holdL: HELD.trunk, la: -0.2, kit: [{ k: 'scarf', c: RED }] }); },
    balloons: function (t, s) { var m = M(); return m.merge(m.idle(t, s), { hat: 'boater', band: RED, kit: [{ k: 'apron', c: PINK }], ra: -2.4, rx: 0.1 }); },
    child: function (t, s) { var m = M(), j = Math.max(0, Math.sin(t * 5 + s)); return m.merge(m.idle(t, s), hatFor(s + 3), { scale: 0.74, bob: j * j * 0.45, hold: s % 2 ? HELD.lolly : HELD.floss, ra: -1.3, la: -0.4 - j }); },
    family: function (t, s) { var m = M(); return m.merge(m.idle(t, s), hatFor(s), { hold: HELD.popcorn, ra: -0.9, la: -0.25, lx: 0.25 }); },
    photo: function (t, s) { var m = M(); return m.merge(m.idle(t, s), hatFor(s + 1), { hold: 'camera', aimR: [-0.35, 2.5, 1.5], aimL: [0.35, 2.4, 1.5], kit: ['sunnies'] }); },
    queue: function (t, s) { var m = M(), tap = Math.max(0, Math.sin(t * 4 + s)); return m.merge(m.idle(t, s), hatFor(s), { hold: HELD.ticket, ra: -0.8, turn: Math.sin(t * 0.4 + s) * 0.6, bob: tap * 0.04 }); },
    vendor: function (t, s) { var m = M(); return m.merge(m.idle(t, s), { hat: 'boater', band: RED, kit: [{ k: 'apron', c: CREAM }], hold: s % 2 ? HELD.popcorn : HELD.floss, ra: -1.5 + Math.sin(t * 1.6) * 0.3, la: -0.5 }); },
    gunner: function (t, s) { var m = M(); return m.merge(m.idle(t, s), m.wave(t * 0.7, 1), { hat: 'peaked', hatColour: RED, band: GOLD, kit: [KIT.sash], sash: GOLD, ra: -0.5 }); },
    hayer: function (t, s) { var m = M(), k = Math.sin(t * 1.8); return m.merge(m.idle(t, s), { hat: 'sunhat', hold: HELD.fork, aimR: [-0.3, 0.6 + k * 0.5, 1.7], aimL: [0.4, 1.4 + k * 0.7, 1.5], lean: 0.2 - k * 0.15 }); },
    shouter: function (t, s) { var m = M(); return m.merge(m.idle(t, s), { hat: 'bowler', aimL: [0.4, 2.7, 1.2], ra: -1.4 + Math.sin(t * 5) * 0.5, rx: 0.3, nod: -0.12 }); },
    keeper2: function (t, s) { var m = M(); return m.merge(m.idle(t, s), { hat: 'peaked', hatColour: TEAL_DARK, hold: HELD.bucket, holdColour: GOLD, la: -0.6, ra: -0.15 }); },
    pointer: function (t, s) { var m = M(); return m.merge(m.idle(t, s), hatFor(s), { ra: -2.2 + Math.sin(t) * 0.1, rx: 0.1, nod: -0.5, la: -0.2 }); },
    holder: function (t, s) { var m = M(), k = Math.sin(t * 0.8) * 0.12; return m.merge(m.idle(t, s), { hat: 'cap', hatColour: NAVY, aimL: [0.4, 2.6 + k, 1.2], aimR: [-0.4, 2.3 + k, 1.2], lean: -0.16 - k, hold: HELD.rope, holdL: HELD.rope, spread: 0.2 }); },
    clownq: function (t, s, sp) {
      var m = M(), n = sp.n || 0, pass = Math.sin(t * 2 - n * 1.05);
      return m.merge(m.idle(t, n), { hat: wig, wig: [RED, '#ff7a2a', '#5cc850', SKYBLUE, PINK, GOLD][n % 6], cone: n % 2 ? CREAM : null, kit: CLOWN, ruff: BRIGHT[n % 8], shoes: BRIGHT[(n + 3) % 8],
                                     twist: pass * 0.7, aimL: [0.5, 0.9, 1.5], aimR: [-0.5, 0.9, 1.5], hold: HELD.bucket, holdColour: [RED, TEAL, GOLD][n % 3], bob: Math.abs(pass) * 0.1, t: t });
    },
    stallholder: function (t, s) { var m = M(); return m.merge(m.idle(t, s), m.talk(t, s, s % 2 ? 1 : -1), { hat: 'boater', band: BRIGHT[s % 8], kit: [{ k: 'apron', c: CREAM }] }); },
    eater: function (t, s) { var m = M(); return m.merge(m.idle(t, s), m.sip(t, s, -1), hatFor(s), { hold: s % 2 ? HELD.dog : HELD.floss, tip: 0 }); },
    thrower: function (t, s) { var m = M(), u = (t * 0.45 + s * 0.3) % 1, k = u < 0.6 ? smooth(u / 0.6) : 1 - smooth((u - 0.6) / 0.12); return m.merge(m.idle(t, s), hatFor(s), { ra: -1.2 - k * 1.7, twist: -0.5 * k, lean: -0.1 * k + (u > 0.6 ? 0.25 * (1 - (u - 0.6) / 0.4) : 0), hold: u < 0.66 ? HELD.pie : null }); },
    barker: function (t, s) { var m = M(); return m.merge(m.idle(t, s), { hat: 'boater', band: RED, kit: [{ k: 'tie', c: RED }], hold: HELD.cane, ra: -1.5 + Math.sin(t * 2.4 + s) * 0.5, rx: 0.3, la: -2.2 + Math.sin(t * 1.7 + s) * 0.4, lx: 0.5, turn: Math.sin(t * 0.7 + s) * 0.5 }); },
    laugh: function (t, s) { var m = M(), k = Math.abs(Math.sin(t * 9 + s)); return m.merge(m.idle(t, s), hatFor(s), { lean: 0.35 + k * 0.12, nod: 0.2 - k * 0.3, aimL: [0.4, 0.7, 1.0], aimR: [-0.4, 0.6, 1.0], bob: k * 0.08 }); },
    diner: function (t, s) { var m = M(); return m.merge(m.sip(t, s, -1), hatFor(s), { sit: 'chair', seat: 1.4, hold: 'mug', la: -0.9 }); },
    bellringer: function (t, s) { var m = M(); return m.merge(m.idle(t, s), { hat: 'chef', kit: ['apron'], hold: HELD.handbell, ra: -2.4, la: -0.4, t: t }); },
    guitar: function (t, s) { return { sit: 'chair', seat: 1.6, play: 'guitar', t: t, seed: s, hat: 'bandana', hatColour: RED }; },
    camper: function (t, s) { var m = M(); return m.merge(m.sip(t, s, -1), { sit: 'chair', seat: 1.6, hat: ['tophat', 'bowler', 'beanie', 'sunhat'][s % 4], hatColour: BRIGHT[s % 8], hold: 'mug', la: -0.6, bob: Math.abs(Math.sin(t * 2.2 + s)) * 0.05, tilt: Math.sin(t * 1.1 + s) * 0.12 }); },
    shiver: function (t, s) { var m = M(), k = Math.sin(t * 30) * 0.04; return m.merge(m.idle(t, s), { hat: 'beanie', hatColour: RED, kit: [{ k: 'scarf', c: TEAL }], aimL: [-0.2, 1.4, 1.0], aimR: [0.2, 1.1, 1.0], sway: k, twist: k }); },
    carrymat: function (t, s) { var m = M(); return m.merge(m.idle(t, s), hatFor(s), { hold: HELD.mat, holdL: null, ra: -0.9, la: -0.9 }); },
    carry: function (t, s) { var m = M(); return { hat: 'cap', hatColour: RED, hold: HELD.trunk, aimR: [-0.6, 0.9, 1.6], aimL: [0.6, 0.9, 1.6] }; }
  };

  // ============================================================== lights
  /* Strings of bulbs, chasing, slung from lamp to lamp.  (Rows of [from,
     to, how many, sag].) */
  Rigs.register('ct_bulbs', function (spec) {
    var rows = spec.rows || [], reach = 0;
    rows.forEach(function (r) { reach = Math.max(reach, flat(spec.p, r[0]), flat(spec.p, r[1])); });
    return { radius: reach + 10, draw: function (pen, t) {
      var step = Math.floor(t * 4);
      for (var q = 0; q < rows.length; q++) {
        var a = rows[q][0], b = rows[q][1], n = rows[q][2], sag = rows[q][3], d = away(pen, mix(a, b, 0.5));
        if (d > 230) continue;
        var prev = a, wires = d < 90, skip = d > 140 ? 2 : 1;
        for (var i = 1; i <= n; i++) {
          var u = i / (n + 1), p = mix(a, b, u);
          p[1] -= Math.sin(u * PI) * sag; p[2] += Math.sin(t * 0.9 + q) * 0.12 * Math.sin(u * PI);
          if (wires) pen.rod(prev, p, 0.07, INK);
          prev = p;
          if (i % skip) continue;
          var on = (i + step) % 3 !== 0;
          pen.part(frame([p[0], p[1] - 0.3, p[2]], 0), wires ? 'sph' : 'box', [0, 0, 0], [0.52, 0.62, 0.52], on ? (i % 4 ? BULB : (i % 8 ? PINK : '#8fe8ff')) : '#c8a060', on ? { m: 'neon' } : null);
        }
        if (wires) pen.rod(prev, b, 0.07, INK);
      }
    } };
  });
  Rigs.register('ct_bunting', function (spec) {
    var rows = spec.rows || [], reach = 0;
    rows.forEach(function (r) { reach = Math.max(reach, flat(spec.p, r[0]), flat(spec.p, r[1])); });
    return { radius: reach + 10, draw: function (pen, t) {
      for (var q = 0; q < rows.length; q++) {
        var a = rows[q][0], b = rows[q][1], n = rows[q][2], sag = rows[q][3], size = rows[q][4] || 1.2;
        if (away(pen, mix(a, b, 0.5)) > 260) continue;
        var prev = a, yaw = facing(a, b) + PI / 2;
        for (var i = 1; i <= n + 1; i++) {
          var u = i / (n + 1), p = mix(a, b, u);
          p[1] -= Math.sin(u * PI) * sag;
          pen.rod(prev, p, 0.08, CREAM);
          prev = p;
          if (i > n) continue;
          var f = child(frame(p, yaw), [0, 0, 0], Math.sin(t * 3.1 + i * 0.8 + q) * 0.35, 0, 0);
          pen.part(f, 'tri', [0, -size * 0.72, 0], [size, size * 1.4, 0.08], CARNIVAL[(i + q) % 7], { rz: PI });
        }
      }
    } };
  });
  Rigs.register('ct_flags', function (spec) {
    var rows = spec.rows || [], reach = 0;
    var LOOK = [[RED, CREAM], [TEAL, GOLD], [GOLD, RED], [SKYBLUE, WHITE], [PLUM, GOLD]];
    rows.forEach(function (r) { reach = Math.max(reach, flat(spec.p, r)); });
    return { radius: reach + 10, draw: function (pen, t) {
      for (var q = 0; q < rows.length; q++) {
        var r = rows[q], s = r[4] || 1, c = LOOK[r[3] % LOOK.length], d = away(pen, r);
        if (d > 700) continue;
        var f = frame([r[0], r[1], r[2]], 0.5, s);
        pen.part(f, 'cyl', [0, 1.5, 0], [0.16, 3.2, 0.16], GOLD, { m: 'metal' });
        var n = d > 260 ? 1 : 4, w = 2.8 / n, g = child(f, [0, 2.4, 0], 0, 0, 0);
        for (var k = 0; k < n; k++) {
          g = child(g, [0, 0, 0], 0, Math.sin(t * 5.2 - k * 0.9 + q * 1.7) * (0.12 + k * 0.14), 0);
          pen.part(g, 'box', [w / 2, 0, 0], [w + 0.04, 1.3 - k * 0.2, 0.06], k === 1 ? c[1] : c[0]);
          g = child(g, [w, 0, 0], 0, 0, 0);
        }
      }
    } };
  });

  // =========================================================== the crowd
  /* The house: row on row of them on their benches, hats and popcorn, a
     wave going round every so often and everybody up for a depot or an
     elephant.  Simple figures, but the maps' own: tailor's beige and brown. */
  Rigs.register('ct_crowd', function (spec) {
    var seats = [];
    (spec.rows || []).forEach(function (r, q) {
      var across = r[6], lo = across ? r[2] : r[0], hi = across ? r[3] : r[3], n = Math.floor((hi - lo) / 2.7);
      for (var i = 0; i <= n; i++) {
        var s = q * 71.3 + i * 3.7;
        if (hash(s) > 0.66) continue;
        var u = lo + (i + 0.5 * hash(s + 9)) * 2.7;
        if (u > hi) continue;
        seats.push({ p: across ? [r[0], r[1], u] : [u, r[1], r[2]], yaw: r[4], s: s, a: 0,
                     hat: hash(s + 1) < 0.62 ? BRIGHT[Math.floor(hash(s + 2) * 8)] : null, tall: hash(s + 3) < 0.3, prop: Math.floor(hash(s + 4) * 6) });
      }
    });
    var C = spec.p, cheer = -100, wave = 0, roar = 0;
    return {
      radius: 130, at: C,
      event: function (kind, msg) {
        if (kind === 'depot' || kind === 'stoke') cheer = Rigs.clock();
        if (kind === 'el' && (msg.s === 'fed' || msg.s === 'lured' || msg.s === 'trumpet')) cheer = Rigs.clock();
        if (kind === 'cannon' || kind === 'spring') cheer = Rigs.clock() - 1.2;
      },
      draw: function (pen, t, ctx) {
        var e = pen.eye || C, inside = Math.abs(e[0] - C[0]) < 104 && Math.abs(e[2] - C[2]) < 76 && e[1] > 15;
        var far = away(pen, C) > 210;
        if (cheer > roar && ctx.sound && away(pen, C) < 150) { roar = t; ctx.sound('rr_circus_cheer', C, 0.9); }
        var up = clamp(1 - (t - cheer - 1.6) / 1.4, 0, 1) * (t >= cheer ? 1 : 0);
        for (var i = 0; i < seats.length; i++) {
          var q = seats[i];
          if (!inside && (i % (far ? 5 : 2))) continue;
          var ang = Math.atan2(q.p[0] - C[0], q.p[2] - C[2]);
          var w = Math.max(0, Math.sin(ang - t * 0.9) - 0.86) / 0.14;            // the wave, once round every seven seconds
          var j = Math.max(w, up * (0.55 + 0.45 * Math.sin(t * 9 + q.s)));
          var f = frame([q.p[0], q.p[1] + j * 0.9, q.p[2]], q.yaw + Math.sin(t * 0.3 + q.s) * 0.15);
          pen.part(f, 'box', [0, 1.75, 0], [1.75, 1.9, 1.0], '#6a5a48');
          pen.part(f, 'box', [0, 3.35, 0.02], [1.2, 1.15, 1.15], '#e8d9b8');
          if (!inside) continue;
          if (j < 0.3) pen.part(f, 'box', [0, 0.65, 0.75], [1.7, 0.7, 1.7], '#3a3d42');
          else pen.part(f, 'box', [0, 0.4, 0.1], [1.6, 1.0 + j * 0.6, 1.0], '#3a3d42');
          if (q.hat) {
            pen.part(f, 'box', [0, 3.98, 0], [q.tall ? 1.05 : 1.3, q.tall ? 0.95 : 0.42, q.tall ? 1.05 : 1.3], q.hat);
            pen.part(f, 'box', [0, 3.86, 0.1], [1.6, 0.1, 1.7], q.hat);
          }
          for (var s2 = -1; s2 <= 1; s2 += 2) {
            var A = child(f, [s2 * 1.12, 2.5, 0], -0.5 - j * 2.3 + (s2 > 0 ? 0.1 : -0.1), 0, s2 * 0.12);
            pen.part(A, 'box', [0, -0.8, 0], [0.6, 1.7, 0.66], '#e8d9b8');
            if (s2 > 0 && q.prop < 2 && j < 0.5) pen.part(A, 'box', [0, -1.8, 0.1], [0.7, 0.8, 0.6], CREAM, { dec: 'ct_gores', rx: 0.6 });
            if (s2 < 0 && q.prop === 2) pen.part(A, 'box', [0, -2.4, 0], [0.06, 1.6, 1.0], CARNIVAL[i % 7]);
          }
        }
      }
    };
  });

  // ============================================================== beasts
  /* Animals out for a stroll: the four-legged from Fauna, made over into
     what the menagerie has (a zebra is a small horse in a printed coat). */
  function poodle(pen, f, t, go, c, s) {
    // clipped: a mop of a head and chest, bare legs with a pom at each foot
    var st = Math.sin(go) * 0.5, m = shadeOf(c, -0.12);
    pen.part(f, 'box', [0, 1.55, -0.2], [0.8, 0.8, 1.7], m);
    pen.part(f, 'box', [0, 1.75, 0.55], [1.25, 1.25, 1.1], c, { dec: 'fa_wool', dw: 1 });
    for (var k = 0; k < 4; k++) {
      var sx = k % 2 ? 1 : -1, z = k < 2 ? 0.6 : -0.85, L = child(f, [sx * 0.34, 1.3, z], (k === 0 || k === 3 ? st : -st), 0, 0);
      pen.part(L, 'box', [0, -0.5, 0], [0.24, 1.0, 0.24], m); pen.part(L, 'box', [0, -0.98, 0], [0.5, 0.44, 0.5], c, { dec: 'fa_wool', dw: 1 });
    }
    var H = child(f, [0, 2.4, 1.0], Math.sin(t * 1.3 + s) * 0.15, Math.sin(t * 0.7 + s) * 0.4, 0);
    pen.part(H, 'box', [0, 0.3, 0.1], [0.62, 0.62, 0.7], m); pen.part(H, 'box', [0, 0.18, 0.62], [0.36, 0.32, 0.6], m); pen.part(H, 'box', [0, 0.26, 0.94], [0.2, 0.16, 0.12], INK);
    pen.part(H, 'box', [0, 0.86, 0], [1.0, 0.8, 0.95], c, { dec: 'fa_wool', dw: 1 });
    for (var e = -1; e <= 1; e += 2) { pen.part(H, 'box', [e * 0.5, 0.16, -0.02], [0.3, 0.8, 0.5], c, { rz: e * 0.15, dec: 'fa_wool', dw: 1 }); pen.part(H, 'box', [e * 0.18, 0.42, 0.46], [0.12, 0.14, 0.06], INK); }
    pen.part(H, 'box', [0, 1.32, 0], [0.7, 0.24, 0.2], RED);
    var T2 = child(f, [0, 1.8, -1.05], -0.5, Math.sin(t * 9 + s) * 0.5, 0);
    pen.part(T2, 'box', [0, 0.35, 0], [0.16, 0.8, 0.16], m); pen.part(T2, 'box', [0, 0.85, 0], [0.56, 0.56, 0.56], c, { dec: 'fa_wool', dw: 1 });
  }
  function shadeOf(c, k) { return F && F.shade ? F.shade(c, k) : c; }
  function zebraOf(A) {
    A.coat = '#fbf6ec'; A.legs = '#fbf6ec'; A.face = '#fbf6ec'; A.dec = 'ct_zebra'; A.mane = '#22191c'; A.muzzle = '#2a2024'; A.points = false; A.socks = null;
    A.blaze = false; A.hoofColour = '#22191c';
    return A;
  }
  Rigs.register('ct_beasts', function (spec, ctx) {
    var kind = spec.beast, p = spec.p, w = (spec.w || 20) / 2, d = (spec.d || 20) / 2;
    if (kind === 'poodle') {
      var n = spec.n || 3, R = spec.r || 5;
      return { radius: R + 10, blocks: true, draw: function (pen, t) {
        if (away(pen, p) > 130) return;
        for (var i = 0; i < n; i++) {
          // round and round, one after another, a jump now and then
          var a = t * 0.8 + i * TAU / n, wob = R * (0.8 + 0.12 * Math.sin(t * 0.6 + i)), hop = Math.max(0, Math.sin(t * 1.6 + i * 1.9) - 0.7) * 3;
          var f = frame([p[0] + Math.sin(a) * wob, p[1] + hop, p[2] + Math.cos(a) * wob], a + PI / 2);
          poodle(pen, f, t, t * 9 + i, [WHITE, '#ffb8d0', '#d8c8ff', '#ffe0a0'][i % 4], i * 3.1);
        }
      } };
    }
    if (!F) return null;
    if (kind === 'pigeon') {
      return F.Flock(spec, ctx, { kind: 'pigeon', n: spec.n || 3, mode: 'perch', perches: [0, 1, 2].map(function (k) { return [p[0], p[1], p[2] + (k - 1) * 2.4]; }), alt: 4, r: 3 });
    }
    var herd = F.Herd(spec, ctx, { kind: kind === 'zebra' ? 'horse' : kind, n: spec.n || 3, area: [p[0] - w, p[0] + w, p[2] - d, p[2] + d], avoid: spec.avoid || [],
                                   look: function () { return kind === 'zebra' ? { scale: 0.8 } : null; } });
    if (kind === 'zebra') herd.members.forEach(function (m) { zebraOf(m.A); });
    herd.blocks = true;
    return herd;
  });

  // ============================================================ balloons
  Rigs.register('ct_balloons', function (spec) {
    var p = spec.p, n = spec.n || 9, seed = spec.seed || 0;
    return { radius: 40, draw: function (pen, t) {
      if (away(pen, p) > 260) return;
      var hand = [p[0] - 0.6, p[1] + 5.6, p[2] + 0.4];
      for (var i = 0; i < n; i++) {
        var a = i * 2.4, r = 0.9 + (i % 3) * 0.75, y = 5.2 + (i % 4) * 1.1;
        var q = [hand[0] + Math.cos(a) * r + Math.sin(t * 0.9 + i) * 0.3, hand[1] + y + Math.sin(t * 1.3 + i) * 0.15, hand[2] + Math.sin(a) * r + Math.cos(t * 0.7 + i) * 0.3];
        pen.rod(hand, [q[0], q[1] - 0.9, q[2]], 0.05, CREAM);
        pen.part(frame(q, 0), 'sph', [0, 0, 0], [1.7, 2.0, 1.7], CARNIVAL[(i + seed) % 7]);
      }
      // one gets away, every so often
      var u = ((t + seed * 7) % 26) / 26;
      if (u < 0.75) {
        var f = frame([hand[0] + u * 26 + Math.sin(u * 30) * 1.4, hand[1] + 6 + u * u * 150, hand[2] - u * 12], 0);
        pen.part(f, 'sph', [0, 0, 0], [1.7, 2.0, 1.7], RED); pen.rod(point(f, [0, -1, 0]), point(f, [Math.sin(t * 3) * 0.4, -4, 0]), 0.05, CREAM);
      }
    } };
  });

  // ============================================================== people
  Rigs.register('ct_folk', function (spec) {
    var role = ROLES[spec.role] || ROLES.shopper, p = spec.p, q = spec.q || null, s = spec.n || 0;
    var len = q ? Math.hypot(q[0] - p[0], q[2] - p[2]) : 0;
    return { radius: 20 + len, draw: function (pen, t) {
      if (!M()) return;
      var at = p, yaw = spec.yaw || 0, o = role(t, s, spec) || {};
      if (q) {
        // there with it, back without
        var lap = len / 5.5 + 3, u = (t + s * 3.3) % (lap * 2), out = u < lap, k = clamp((out ? u : u - lap) * 5.5 / len, 0, 1);
        at = mix(out ? p : q, out ? q : p, k); yaw = out ? facing(p, q) : facing(q, p);
        o = M().merge(k < 1 ? M().walk(k * len / 1.15, 0.5) : M().idle(t, s), o);
        if (!out) { o.hold = null; o.aimL = o.aimR = undefined; }
      }
      var d = away(pen, at);
      if (d > 190) return;
      var was = pen.near;
      pen.near = d < 80;
      o.t = t;
      if (spec.seat) o.seat = spec.seat;
      person(pen, frame(at, yaw), o);
      pen.near = was;
    } };
  });

  // ======================================================== under the canvas
  /* The Flying Fandangos.  One swings out on the left-hand trapeze, lets go
     at the top of it, turns over three times and is caught by a partner
     hanging by the knees from the right-hand one; two swings later they are
     thrown back.  Ten seconds, for ever. */
  Rigs.register('ct_trapeze', function (spec, ctx) {
    var C = spec.p, half = spec.half || 17, L = 15, TH = 0.78, last = -1;
    function key(t, ks) {
      for (var i = 0; i < ks.length - 1; i++) {
        if (t <= ks[i + 1][0]) { var k = (t - ks[i][0]) / (ks[i + 1][0] - ks[i][0]); return ks[i][1] + (ks[i + 1][1] - ks[i][1]) * (0.5 - 0.5 * Math.cos(k * PI)); }
      }
      return ks[ks.length - 1][1];
    }
    // (+1: swung in over the ring, -1: out toward its own pole)
    function left(t) { return key(t, [[0, -1], [2, 1], [5, -0.75], [8, 1], [10, -1]]) * TH; }
    function right(t) { return key(t, [[0, -1], [3, 1], [5, -1], [7, 1], [10, -1]]) * TH; }
    function bar(side, a) { return child(frame([C[0] + side * half, C[1], C[2]], side < 0 ? PI / 2 : -PI / 2), [0, 0, 0], -a, 0, 0); }
    return { radius: 90, draw: function (pen, t, ctx2) {
      if (away(pen, C) > 210 || !M()) return;
      pen.near = away(pen, C) < 110;
      var u = t % 10, fL = bar(-1, left(u)), fR = bar(1, right(u)), REACH = 5.75;
      [fL, fR].forEach(function (f, i) {
        for (var z = -1; z <= 1; z += 2) pen.rod(point(f, [z * 1.5, 0, 0]), point(f, [z * 1.5, -L, 0]), 0.12, CREAM);
        pen.part(f, 'cyl', [0, -L, 0], [0.3, 3.8, 0.3], i ? TEAL : RED, { rz: PI / 2 });
      });
      // the catcher, head down, knees over the bar
      var up = child(fR, [0, -L + 0.2, 0], PI, 0, 0);
      var K = child(up, [0, -2.0 + 0.9, 0], 0, 0, 0);
      var hang = { la: -2.95, ra: -2.95, lx: 0.12, rx: 0.12, ll: -0.35, rl: -0.35, lk: 1.9, rk: 1.9, hat: 'headband', hatColour: TEAL, kit: [KIT.sash], sash: GOLD, t: t };
      var c = person(pen, child(K, [0, 0, 0], 0, PI, 0), hang);
      function catchPoint(at) { var f2 = child(bar(1, right(at)), [0, -L - 5.6, 0], 0, 0, 0); return f2.p; }
      function barPoint(at) { return point(bar(-1, left(at)), [0, -L, 0]); }
      var o = { la: -PI, ra: -PI, lx: 0.08, rx: 0.08, hat: 'headband', hatColour: PINK, kit: [KIT.sash], sash: PINK, t: t }, f;
      if (u < 2 || u >= 8) {
        f = child(fL, [0, -L - REACH, 0], 0, 0, 0); o.ll = 0.25 * Math.sin(u * 3); o.rl = o.ll;
      } else if (u >= 3 && u < 7) {
        f = child(fR, [0, -L - 5.6 - REACH + 0.3, 0], 0, PI, 0); o.ll = 0.2 * Math.sin(u * 3); o.rl = o.ll;
      } else {
        // in the air
        var go = u < 3, k = go ? u - 2 : u - 7, a = go ? barPoint(2) : catchPoint(7), b = go ? catchPoint(3) : barPoint(8);
        var q = mix(a, b, k); q[1] += 4.2 * Math.sin(k * PI) - 2.4;
        var turn = smooth(k) * TAU * (go ? 3 : 2), tuck = bell(k);
        f = child(frame(q, go ? PI / 2 : -PI / 2), [0, 0, 0], turn, 0, 0); f = child(f, [0, -2.6, 0], 0, 0, 0);
        o.la = o.ra = -PI + tuck * 2.0; o.ll = o.rl = -1.7 * tuck; o.lk = o.rk = 2.0 * tuck;
      }
      person(pen, f, o);
      var beat = u < 2 ? 0 : (u < 3 ? 1 : (u < 7 ? 2 : 3));
      if (beat !== last) { if ((beat === 1 || beat === 3) && ctx2.sound && heard(pen, C) < 90) ctx2.sound(beat === 1 ? 'rr_circus_gasp' : 'rr_circus_cheer', C, 0.5); last = beat; }
    } };
  });

  /* The follow spots, up on the catwalk: two of them on Marguerite when she
     is in the ring, the rest looking for something to look at. */
  Rigs.register('ct_spots', function (spec) {
    var C = spec.p, floor = spec.floor || 16, at = [[C[0] - 40, C[2] - 32], [C[0] + 40, C[2] - 32], [C[0] - 40, C[2] + 32], [C[0] + 40, C[2] + 32]];
    var aim = at.map(function () { return [C[0], C[2]]; }), COL = ['#fff2b8', '#ffc0d8', '#b8f0ff', '#fff2b8'];
    return { radius: 110, update: function (dt, t, ctx) {
      var el = twistOf(ctx), R = (spec.ring || 27) - 3;
      for (var i = 0; i < 4; i++) {
        var want = [C[0] + wander(t * 0.45, i * 3.1) * R, C[2] + wander(t * 0.4, i * 5.7 + 2) * R * 0.9];
        if (el && el.p && i % 3 === 0 && flat(el.p, C) < 34) want = [el.p[0], el.p[2]];
        aim[i][0] = Rigs.approach(aim[i][0], want[0], 1.8, dt); aim[i][1] = Rigs.approach(aim[i][1], want[1], 1.8, dt);
      }
    }, draw: function (pen, t) {
      if (away(pen, C) > 190) return;
      for (var i = 0; i < 4; i++) {
        var a = [at[i][0], C[1] + 3.4, at[i][1]], b = [aim[i][0], floor + 0.1, aim[i][1]];
        var d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(d[0], d[1], d[2]), yaw = Math.atan2(d[0], d[2]), pit = Math.atan2(-d[1], Math.hypot(d[0], d[2]));
        var f = child(frame(a, yaw), [0, 0, 0], pit, 0, 0);
        pen.part(f, 'cyl', [0, 0, 0.4], [1.8, 2.6, 1.8], INK, { rx: PI / 2 }); pen.part(f, 'cyl', [0, 0, 1.72], [1.6, 0.1, 1.6], COL[i], { rx: PI / 2, m: 'neon' });
        pen.part(frame([a[0], a[1] - 1.8, a[2]], 0), 'box', [0, 0, 0], [0.4, 3.2, 0.4], INK);
        // (a cone's point is up its own y: laid along the beam, wide end on the sawdust)
        pen.part(f, 'cone', [0, 0, l / 2 + 1], [7.5, l, 7.5], COL[i], { rx: -PI / 2, a: 0.10, m: 'neon' });
        pen.part(frame(b, 0), 'cyl', [0, 0.02, 0], [8.2, 0.05, 8.2], COL[i], { a: 0.34, m: 'neon' });
      }
    } };
  });

  /* The band, on their stand over the curtain, and the ringmaster out in
     front of them with a hand over his lip (see the posters). */
  Rigs.register('ct_band', function (spec, ctx) {
    var C = spec.p, yaw = spec.yaw || 0, heardAt = -20;
    function brass(pen, h, kind, k) {
      if (kind === 'trombone') { pen.part(h, 'box', [0.1, 0.2, 1.4 + k * 0.9], [0.14, 0.14, 2.8], GOLD, { m: 'metal' }); pen.part(h, 'box', [-0.2, 0.2, 1.2], [0.14, 0.14, 2.6], GOLD, { m: 'metal' }); pen.part(h, 'cone', [-0.2, 0.2, 2.8], [1.1, 1.0, 1.1], GOLD, { m: 'metal', rx: -PI / 2 }); }
      else if (kind === 'trumpet') { pen.part(h, 'box', [0, 0.2, 0.9], [0.16, 0.16, 1.7], GOLD, { m: 'metal' }); pen.part(h, 'cone', [0, 0.2, 2.0], [0.9, 0.8, 0.9], GOLD, { m: 'metal', rx: -PI / 2 }); }
      else if (kind === 'tuba') { pen.part(h, 'cyl', [0.5, 0.3, 0.5], [1.3, 2.4, 1.3], GOLD, { m: 'metal' }); pen.part(h, 'cone', [0.5, 2.4, 0.5], [2.4, 1.8, 2.4], GOLD, { m: 'metal', rx: PI }); }
    }
    return { radius: 60, draw: function (pen, t) {
      var d = away(pen, C);
      if (d > 170 || !M()) return;
      pen.near = d < 80;
      var base = frame(C, yaw), m = M(), beat = t * 4.2 * 2;
      [['trumpet', -11, 2], ['trombone', -7, 0], ['tuba', -3, 2.4], ['trumpet', 3, 2.4], ['trombone', 7, 0], ['trumpet', 11, 2]].forEach(function (b, i) {
        var slide = Math.abs(Math.sin(beat / 2 + i)), k = Math.abs(Math.sin(beat / 2 + i * 0.4));
        person(pen, child(base, [b[1], 0, -b[2]], 0, 0, 0), { hat: 'peaked', hatColour: RED, band: GOLD, kit: [KIT.sash], sash: GOLD, t: t, bob: k * 0.12, sway: Math.sin(beat / 4) * 0.05,
          aimR: [-0.35, 2.0, 1.5], aimL: [0.35, 1.9, b[0] === 'trombone' ? 1.2 + slide * 0.8 : 1.5], hold: function (pn, h) { brass(pn, h, b[0], slide); }, nod: -0.05 });
      });
      // the big drum, and whoever is behind it
      var D = child(base, [0, 2.6, 0.6], 0, 0, 0), hit = Math.max(0, Math.sin(beat / 2));
      pen.part(D, 'cyl', [0, 0, 0], [4.6 + hit * 0.1, 2.0, 4.6 + hit * 0.1], RED, { rx: PI / 2 }); pen.part(D, 'cyl', [0, 0, 1.03], [4.3, 0.06, 4.3], CREAM, { rx: PI / 2 });
      pen.part(D, 'box', [0, 0, 1.08], [3.0, 3.0, 0.04], CREAM, { dec: 'ct_ringstar' });
      person(pen, child(base, [0, 0, -1.5], 0, 0, 0), { hat: 'peaked', hatColour: RED, band: GOLD, t: t, aimR: [-1.9, 1.7 + hit * 0.6, 1.2], aimL: [1.9, 1.7, 1.2], bob: hit * 0.1 });
      // the ringmaster
      var g = Math.sin(t * 0.8), R = child(base, [g * 4, 0, 5.4], 0, 0, 0);
      person(pen, R, { hat: 'tophat', hatColour: INK, band: RED, kit: [KIT.tail, KIT.sash], coat: RED, sash: RED, t: t, aimL: [0.12, 2.42, 0.95], ra: -2.2 + Math.sin(t * 1.6) * 0.5, rx: 0.4, turn: g * 0.4, nod: 0.05, hold: HELD.cane,
                         ll: Math.cos(t * 0.8) * 0.25, rl: -Math.cos(t * 0.8) * 0.25 });
      if (t - heardAt > 9 && ctx.sound && heard(pen, C) < 95) { heardAt = t; ctx.sound('rr_circus_band', C, 0.55); }
    } };
  });

  /* Paper falling in the ring: always a little, and a great deal when
     something has gone right for somebody. */
  Rigs.register('ct_confetti', function (spec) {
    var C = spec.p, H = spec.h || 50, R = spec.r || 24, burst = -100;
    return { radius: 70, event: function (kind, msg) { if (kind === 'depot' || (kind === 'el' && (msg.s === 'fed' || msg.s === 'lured')) || kind === 'cannon') burst = Rigs.clock(); },
      draw: function (pen, t) {
        if (away(pen, C) > 130) return;
        var lots = t - burst < 9 ? 130 : 26;
        for (var i = 0; i < lots; i++) {
          var sp = 3.2 + hash(i) * 2.2, u = ((t * sp / H) + hash(i + 40)) % 1, a = hash(i + 7) * TAU, r = Math.sqrt(hash(i + 13)) * R;
          var f = frame([C[0] + Math.cos(a) * r + Math.sin(t * 1.3 + i) * 0.9, C[1] + H * (1 - u), C[2] + Math.sin(a) * r + Math.cos(t * 1.1 + i) * 0.9], t * 2 + i);
          pen.part(f, 'box', [0, 0, 0], [0.42, 0.04, 0.3], CARNIVAL[i % 7], { rx: t * 3 + i, rz: t * 2.3 });
        }
      } };
  });

  // ============================================================= the fronts
  Rigs.register('ct_facadebulbs', function (spec) {
    var p = spec.p, side = spec.side;
    return { radius: 40, draw: function (pen, t) {
      if (away(pen, p) > 260) return;
      var step = Math.floor(t * 7), i, a, near = away(pen, p) < 120;
      for (i = 0; i < (near ? 26 : 13); i++) {
        a = PI * (i + 0.5) / (near ? 26 : 13);
        var on = (i - step) % 4 !== 0;
        pen.part(frame([p[0] - side * 0.4, p[1] + Math.sin(a) * 12.8, p[2] - Math.cos(a) * 12.8], 0), near ? 'sph' : 'box', [0, 0, 0], [0.8, 0.8, 0.8], on ? BULB : '#a8823a', on ? { m: 'neon' } : null);
      }
      for (i = 0; i < 20; i++) {
        on = (i + step) % 4 !== 0;
        pen.part(frame([p[0], p[1] + (i % 2 ? 0.3 : 4.9), p[2] - 11.4 + i * 1.2], 0), 'box', [0, 0, 0], [0.44, 0.44, 0.44], on ? '#fff2c0' : '#a8823a', on ? { m: 'neon' } : null);
      }
    } };
  });
  Rigs.register('ct_heartsign', function (spec) {
    var p = spec.p, side = spec.side, yaw = side < 0 ? -PI / 2 : PI / 2;
    return { radius: 30, draw: function (pen, t) {
      if (away(pen, p) > 220) return;
      var f = frame(p, yaw), k = 1 + 0.12 * Math.max(0, Math.sin(t * 5)) + 0.06 * Math.max(0, Math.sin(t * 5 - 0.9));
      pen.part(f, 'box', [0, 0.9, 0.1], [3.8 * k, 3.8 * k, 0.12], '#ffffff', { dec: 'ct_heart', a: -1 });
      for (var i = -1; i <= 1; i += 2) for (var j = 0; j < 3; j++) {
        var on = (j + Math.floor(t * 3)) % 3 === 0, s = 1.5 - j * 0.3;
        pen.part(f, 'box', [i * (3.0 + j * 1.9), 0.1 - j * 0.12, 0.1], [s, s, 0.1], '#ffffff', { dec: 'ct_heart', a: -1 });
        if (on) pen.part(f, 'box', [i * (3.0 + j * 1.9), 0.1 - j * 0.12, 0.06], [s * 1.2, s * 1.2, 0.06], '#ff8fb4', { m: 'neon', a: 0.35 });
      }
    } };
  });
  Rigs.register('ct_archbulbs', function (spec) {
    var p = spec.p, h = spec.half || 18, dy = spec.h || 3;
    return { radius: 40, draw: function (pen, t) {
      if (away(pen, p) > 260) return;
      var step = Math.floor(t * 8);
      for (var i = 0; i < 26; i++) for (var j = -1; j <= 1; j += 2) {
        var on = (i * j + step) % 4 !== 0;
        pen.part(frame([p[0], p[1] + j * dy, p[2] - h + (i + 0.5) * h / 13], 0), 'box', [0, 0, 0], [1.9, 0.5, 0.5], on ? BULB : '#a8823a', on ? { m: 'neon' } : null);
      }
    } };
  });
  Rigs.register('ct_fountain', function (spec) {
    var p = spec.p;
    return { radius: 40, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 220) return;
      var i, k, u, a, n = d < 110 ? 7 : 4, tip = [p[0] - 5.2, p[1] + 10.9, p[2]];
      // out of the trunk, and in from the four corners
      for (i = 0; i < 16; i++) {
        u = (t * 0.7 + i / 16) % 1; a = i * 2.4;
        pen.part(frame([tip[0] + Math.cos(a) * u * 3.4, tip[1] + 6.5 * u - 15.5 * u * u, tip[2] + Math.sin(a) * u * 3.4], a), 'box', [0, 0, 0], [0.5, 0.7, 0.5], '#dff6ff', { a: 0.85 });
      }
      for (k = 0; k < 4; k++) {
        var cx = k % 2 ? 1 : -1, cz = k < 2 ? 1 : -1, pulse = 0.75 + 0.25 * Math.sin(t * 2 + k * PI / 2);
        for (i = 0; i < n; i++) {
          u = (t * 0.9 + i / n) % 1;
          pen.part(frame([p[0] + cx * (7.2 - u * 4.6), p[1] + 2.4 + (13 * u - 14.5 * u * u) * pulse, p[2] + cz * (7.2 - u * 4.6)], 0.8), 'box', [0, 0, 0], [0.42, 0.7, 0.42], '#c8f0ff', { a: 0.8 });
        }
      }
      for (i = 0; i < 6; i++) { u = (t * 0.8 + i / 6) % 1; a = i * 1.7; pen.part(frame([p[0] + Math.cos(a) * 4.8, p[1] + 0.3, p[2] + Math.sin(a) * 4.8], 0), 'cyl', [0, 0, 0], [1 + u * 2.4, 0.05, 1 + u * 2.4], WHITE, { a: 0.5 * (1 - u) }); }
    } };
  });

  // ============================================================== the rides
  /* The big wheel: two rims, spokes, a carriage hanging at the end of each,
     somebody in most of them, bulbs round the rim. */
  Rigs.register('ct_bigwheel', function (spec) {
    var p = spec.p, R = spec.r || 28, n = spec.n || 12;
    return { radius: R + 20, draw: function (pen, t) {
      var d = away(pen, p), near = d < 150, f = child(frame(p, 0), [0, 0, 0], 0, 0, -t * 0.16), i, a, z, step = Math.floor(t * 5);
      var chord = 2 * R * Math.sin(PI / n) * 1.02;
      pen.part(f, 'cyl', [0, 0, 0], [5.0, 8.6, 5.0], GOLD, { rx: PI / 2 });
      for (z = -1; z <= 1; z += 2) {
        for (i = 0; i < n; i++) {
          a = i * TAU / n;
          var s = Math.sin(a), c = Math.cos(a), b = a + PI / n;
          pen.part(f, 'box', [s * R / 2, c * R / 2, z * 3.4], [0.5, R, 0.4], i % 2 ? CREAM : RED, { rz: -a });
          pen.part(f, 'box', [Math.sin(b) * R * Math.cos(PI / n), Math.cos(b) * R * Math.cos(PI / n), z * 3.4], [chord, 0.8, 0.5], i % 2 ? TEAL : GOLD, { rz: -b });
          pen.part(f, 'box', [Math.sin(b) * R * 0.55 * Math.cos(PI / n), Math.cos(b) * R * 0.55 * Math.cos(PI / n), z * 3.4], [chord * 0.55, 0.4, 0.36], CREAM, { rz: -b });
          for (var k = 0; k < (near ? 3 : 1); k++) {
            var ba = a + (k + 0.5) * TAU / n / (near ? 3 : 1), on = (i * 3 + k + step) % 4 !== 0;
            pen.part(f, 'box', [Math.sin(ba) * (R + 0.7), Math.cos(ba) * (R + 0.7), z * 3.5], [0.7, 0.7, 0.5], on ? [BULB, PINK, '#8fe8ff'][(i + k) % 3] : '#a8823a', on ? { m: 'neon' } : null);
          }
        }
      }
      for (i = 0; i < n; i++) {
        a = i * TAU / n;
        var hub = point(f, [Math.sin(a) * R, Math.cos(a) * R, 0]), sw = Math.sin(t * 1.3 + i * 2.1) * 0.08;
        var g = child(frame(hub, 0), [0, 0, 0], 0, 0, sw), c1 = CARNIVAL[i % 6], j;
        pen.part(g, 'cyl', [0, 0, 0], [0.5, 7.4, 0.5], INK, { rx: PI / 2 });
        pen.part(g, 'cone', [0, 0.2, 0], [5.6, 1.8, 5.6], CREAM, { dec: i % 2 ? 'ct_gores' : 'ct_gores2', dw: 1 });
        if (near) for (j = 0; j < 4; j++) pen.part(g, 'box', [(j % 2 ? 1 : -1) * 2.1, -2.4, (j < 2 ? 1 : -1) * 1.5], [0.18, 4.4, 0.18], GOLD);
        else pen.part(g, 'box', [0, -2.4, 0], [0.4, 4.4, 0.4], GOLD);
        pen.part(g, 'box', [0, -5.2, 0], [4.9, 2.0, 3.9], c1); pen.part(g, 'box', [0, -4.1, 0], [5.2, 0.3, 4.2], CREAM); pen.part(g, 'box', [0, -6.3, 0], [3.8, 0.4, 3.0], INK);
        if (near && i % 3 !== 2 && M()) {
          pen.near = d < 70;
          person(pen, child(g, [-1.1, -6.2, 0], 0, PI / 2 * (i % 2 ? 1 : -1), 0), M().merge(M().idle(t, i), i % 2 ? M().wave(t, -1) : null, hatFor(i + 3), { sit: 'chair', seat: 1.2, t: t }));
        }
      }
    } };
  });

  /* A gallopers' horse: gilded, teeth bared, going up and down its pole. */
  function galloper(pen, f, c, k, near) {
    var mane = [GOLD, WHITE, PINK, NAVY][k % 4], tack = [RED, TEAL, GOLD, PLUM][k % 4];
    pen.part(f, 'box', [0, 0, 0], [1.6, 1.8, 4.0], c); pen.part(f, 'box', [0, 0.15, 1.5], [1.7, 1.9, 1.2], c); pen.part(f, 'box', [0, 0.1, -1.5], [1.72, 1.9, 1.2], c);
    var N = child(f, [0, 0.7, 1.9], 0.45, 0, 0);
    pen.part(N, 'box', [0, 1.0, 0], [0.9, 2.4, 1.1], c); pen.part(N, 'box', [0, 1.2, -0.6], [0.3, 2.4, 0.5], mane);
    var H = child(N, [0, 2.1, 0.1], 0.75, 0, 0);
    pen.part(H, 'box', [0, 0, 0.5], [0.85, 0.9, 1.7], c); pen.part(H, 'box', [0, -0.14, 1.45], [0.66, 0.66, 0.5], shadeOf(c, -0.15));
    for (var e = -1; e <= 1; e += 2) { pen.part(H, 'box', [e * 0.28, 0.6, -0.1], [0.2, 0.5, 0.2], c); if (near) { pen.part(H, 'box', [e * 0.44, 0.16, 0.5], [0.06, 0.2, 0.24], INK); } }
    pen.part(H, 'box', [0, 0.02, 1.0], [0.92, 0.96, 0.16], tack); pen.part(H, 'box', [0, 0.95, 0.1], [0.3, 0.9, 0.3], tack);
    // legs flung out
    [[-0.5, 1.7, -0.9, 1.1], [0.5, 1.7, -1.4, 1.4], [-0.5, -1.7, 0.7, 0.5], [0.5, -1.7, 1.1, 0.3]].forEach(function (l) {
      var A = child(f, [l[0], -0.7, l[1]], l[2], 0, 0);
      pen.part(A, 'box', [0, -0.7, 0], [0.44, 1.5, 0.5], c); var B = child(A, [0, -1.4, 0], l[3], 0, 0);
      pen.part(B, 'box', [0, -0.6, 0], [0.34, 1.3, 0.38], c); pen.part(B, 'box', [0, -1.3, 0.04], [0.42, 0.34, 0.5], INK);
    });
    var Tl = child(f, [0, 0.6, -2.1], 0.7, 0, 0); pen.part(Tl, 'box', [0, -0.9, 0], [0.4, 2.0, 0.36], mane);
    pen.part(f, 'box', [0, 0.95, 0], [1.76, 0.3, 1.7], tack); pen.part(f, 'box', [0, 1.2, 0], [1.1, 0.36, 1.3], '#8a4a2a'); pen.part(f, 'box', [0, 0.1, 0.05], [1.74, 1.5, 0.24], tack);
  }
  Rigs.register('ct_gallopers', function (spec, ctx) {
    var p = spec.p, R = spec.r || 16.6, H = spec.roof || 13, heardAt = -30, COATS = [WHITE, '#e8c8a0', '#c8885a', '#f0e0ea', '#a8b8d8'];
    return { radius: 50, draw: function (pen, t, ctx2) {
      var d = away(pen, p);
      if (d > 330) return;
      var near = d < 130, spin = t * 0.42, i, j, f = frame(p, spin);
      // the rounding boards, and their lights running
      for (i = 0; i < 20; i++) {
        var a = i * TAU / 20, g = child(f, [Math.sin(a) * 20.3, H - 0.2, Math.cos(a) * 20.3], 0, a, 0);
        pen.part(g, 'box', [0, 0, 0], [6.5, 2.4, 0.4], i % 2 ? RED : CREAM); pen.part(g, 'box', [0, 1.4, 0], [6.6, 0.5, 0.7], GOLD);
        if (near) { pen.part(g, 'box', [0, 0, 0.24], [2.0, 2.0, 0.06], '#ffffff', { dec: 'ct_ringstar', a: -1 }); }
        for (j = 0; j < 2; j++) { var on = (i * 2 + j + Math.floor(t * 6)) % 3 !== 0; pen.part(g, 'box', [j * 3.2 - 1.6, -1.35, 0], [0.5, 0.5, 0.5], on ? BULB : '#a8823a', on ? { m: 'neon' } : null); }
      }
      for (i = 0; i < 16; i++) {
        var ring = i % 2, r = ring ? 15.6 : 10.4, b = (i + ring * 0.5) * TAU / 16, up = Math.sin(t * 2.6 + i * 1.7) * 1.1;
        var h = child(f, [Math.sin(b) * r, 0, Math.cos(b) * r], 0, b + PI / 2, 0);
        pen.part(h, 'cyl', [0, H / 2 - 0.4, 0], [0.26, H - 1.2, 0.26], GOLD, { m: 'metal' });
        if (d > 210 && ring === 0) continue;
        galloper(pen, child(h, [0, 3.7 + up, 0], Math.cos(t * 2.6 + i * 1.7) * 0.08, 0, 0), COATS[i % 5], i, near);
        if (near && i % 5 !== 3 && M()) {
          pen.near = d < 60;
          person(pen, child(h, [0, 5.0 + up, -0.1], 0, 0, 0), M().merge(hatFor(i + 11), i % 3 ? { la: -0.9, ra: -0.9 } : M().wave(t + i, 1), { sit: 'astride', scale: i % 4 === 1 ? 0.8 : 1, t: t }));
        }
      }
      if (t - heardAt > 11 && ctx2.sound && heard(pen, p) < 70) { heardAt = t; ctx2.sound('rr_circus_organ', p, 0.5); }
    } };
  });

  Rigs.register('ct_chairs', function (spec) {
    var p = spec.p, R = spec.r || 9, L = spec.drop || 15, n = spec.n || 14;
    return { radius: 60, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 340) return;
      // winds up, flies round, runs down
      var u = (t % 44) / 44, go = smooth(u / 0.22) * (1 - smooth((u - 0.74) / 0.2)), i, j;
      var C2 = Math.floor(t / 44) * 60, turn = C2 + integral(u) * 44 * 1.15, out = go * 0.86, f = child(frame(p, turn), [0, go * 3 - 2, 0], Math.sin(t * 0.7) * 0.05 * go, 0, Math.cos(t * 0.7) * 0.05 * go);
      pen.part(f, 'cone', [0, 2.6, 0], [23, 5, 23], CREAM, { dec: 'ct_gores3', dw: 1 }); pen.part(f, 'cyl', [0, -0.2, 0], [23.4, 1.6, 23.4], GOLD); pen.part(f, 'sph', [0, 5.6, 0], [2, 2, 2], GOLD, { m: 'metal' });
      pen.part(f, 'cyl', [0, -2.4, 0], [6, 3.6, 6], RED);
      for (i = 0; i < 18; i++) { var ba = i * TAU / 18, on = (i + Math.floor(t * 6)) % 3 !== 0; pen.part(f, 'box', [Math.sin(ba) * 11.9, -0.2, Math.cos(ba) * 11.9], [0.6, 0.6, 0.6], on ? BULB : '#a8823a', on ? { m: 'neon' } : null); }
      for (i = 0; i < n; i++) {
        var a = i * TAU / n, g = child(f, [Math.sin(a) * (R + 1), -0.9, Math.cos(a) * (R + 1)], 0, a, 0), h = child(g, [0, 0, 0], -out - Math.sin(t * 1.7 + i) * 0.03 * go, 0, 0);
        for (j = -1; j <= 1; j += 2) pen.rod(point(h, [j * 0.9, 0, 0]), point(h, [j * 0.9, -L, 0]), 0.09, INK);
        var c = child(h, [0, -L, 0], out * 0.2, -PI / 2, 0);
        pen.part(c, 'box', [0, -0.3, 0], [1.7, 0.3, 2.0], CARNIVAL[i % 6]); pen.part(c, 'box', [0, 0.6, -0.95], [1.7, 1.9, 0.2], CARNIVAL[i % 6]);
        if (i % 4 !== 3 && M() && d < 170) { pen.near = d < 60; person(pen, child(c, [0, -1.55, -0.1], 0, 0, 0), M().merge(hatFor(i + 20), i % 2 ? M().cheer(t, i) : { la: -0.6, ra: -0.6, lx: 0.25, rx: 0.25 }, { sit: 'chair', seat: 1.4, bob: 0, scale: i % 3 ? 1 : 0.8, t: t })); }
      }
    } };
    // how far round it has gone by ``u`` of its run (what ``go`` adds up to)
    function integral(u) {
      function S(k) { k = clamp(k, 0, 1); return k * k * k - k * k * k * k / 2; }
      return 0.22 * S(u / 0.22) + Math.max(0, Math.min(u, 0.74) - 0.22) + (u > 0.74 ? Math.min(u - 0.74, 0.2) - 0.2 * S((u - 0.74) / 0.2) : 0);
    }
  });

  /* Down the helter-skelter on their mats, one after another. */
  Rigs.register('ct_sliders', function (spec) {
    var p = spec.p, h = spec.half || 9.7, rise = spec.rise || 5, turns = spec.turns || 7;
    var CORNERS = [[-1, 1], [1, 1], [1, -1], [-1, -1]];
    return { radius: 60, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 230 || !M()) return;
      for (var i = 0; i < 3; i++) {
        var T = 13, u = ((t + i * T / 3) % T) / T, s = turns * (1 - Math.pow(clamp(u / 0.86, 0, 1), 1.15));
        if (u > 0.9) continue;
        var k = Math.min(turns - 1, Math.floor(s)), fr = s - k, a = CORNERS[k % 4], b = CORNERS[(k + 1) % 4];
        var at = [p[0] + (a[0] + (b[0] - a[0]) * fr) * h, p[1] + rise * s + 0.5, p[2] + (a[1] + (b[1] - a[1]) * fr) * h];
        var yaw = Math.atan2(a[0] - b[0], a[1] - b[1]);
        // (round the corners it leans rather than snaps)
        var ease = fr < 0.12 && k > 0 ? (0.5 - fr / 0.24) : (fr > 0.88 && k < turns - 1 ? -(fr - 0.88) / 0.24 : 0);
        var f = child(frame(at, yaw - ease * PI / 2), [0, 0, 0], 0.26, 0, 0);
        pen.part(f, 'box', [0, 0.1, 0.6], [1.7, 0.16, 3.6], '#b8703a');
        pen.near = d < 80;
        person(pen, child(f, [0, 0.16, 0], 0, 0, 0), M().merge(hatFor(i + 30), M().cheer(t, i), { sit: 'ground', bob: 0, scale: i === 1 ? 0.8 : 1, t: t }));
      }
    } };
  });

  // =============================================================== springs
  /* The star traps' machinery, under the ring: counterweights on their
     ropes, a wheel over each, and the board that throws you. */
  Rigs.register('ct_trapgear', function (spec, ctx) {
    var p = spec.p, H = spec.top || 12, went = -100, seed = spec.seed || 0;
    return { radius: 30, event: function (kind, msg) { if (kind === 'spring' && msg.lid === 'trap' + seed) went = Rigs.clock(); }, draw: function (pen, t) {
      if (away(pen, p) > 110) return;
      var k = t - went, up = k < 0.35 ? smooth(k / 0.35) : (k < 2.2 ? 1 - smooth((k - 0.9) / 1.3) : 0);
      for (var s = -1; s <= 1; s += 2) {
        var x = p[0] + s * 4.3;
        pen.part(frame([x, p[1] + H - 1.4, p[2]], 0), 'cyl', [0, 0, 0], [2.0, 0.5, 2.0], GOLD, { rx: PI / 2, m: 'metal' });
        pen.part(child(frame([x, p[1] + H - 1.4, p[2] + 0.3], 0), [0, 0, 0], 0, 0, up * 9 * s), 'box', [0, 0, 0], [1.7, 0.24, 0.1], INK);
        var y = p[1] + H - 3 - up * (H - 5.4) * 0.9;
        pen.rod([x + s * 0.9, p[1] + H - 1.4, p[2]], [x + s * 0.9, y + 1.2, p[2]], 0.1, '#c8a878');
        pen.part(frame([x + s * 0.9, y, p[2]], 0), 'box', [0, 0, 0], [1.3, 2.4, 1.3], INK); pen.part(frame([x + s * 0.9, y, p[2]], 0), 'box', [0, 0, 0], [1.36, 0.4, 1.36], RED);
      }
      if (up > 0.02) { pen.part(frame([p[0], p[1] + 1.3 + up * (H - 2.6), p[2]], 0), 'box', [0, 0, 0], [6.2, 0.36, 6.2], GOLD); pen.part(frame([p[0], p[1] + 1.3 + up * (H - 2.6) / 2, p[2]], 0), 'box', [0, 0, 0], [0.8, up * (H - 2.6), 0.8], INK); }
      var glow = 0.35 + 0.25 * Math.sin(t * 4 + seed);
      pen.part(frame([p[0], p[1] + 1.5, p[2]], 0), 'cyl', [0, 0, 0], [6.4, 0.06, 6.4], BULB, { a: glow * 0.5, m: 'neon' });
      for (var j = 0; j < 3; j++) { var u = (t * 0.6 + j / 3) % 1; pen.part(frame([p[0], p[1] + 2 + u * 8, p[2]], t + j), 'box', [0, 0, 0], [1.1 - u * 0.6, 0.08, 1.1 - u * 0.6], GOLD, { m: 'neon', a: 0.8 * (1 - u), ry: PI / 4 }); }
    } };
  });
  /* Any other spring: the sheet the clowns hold, the drum, the teeterboard. */
  Rigs.register('ct_sheet', function (spec) {
    var p = spec.p, i = spec.i, went = -100;
    return { radius: 30, event: function (kind, msg) { if (kind === 'spring' && msg.i === i) went = Rigs.clock(); }, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 170 || !M()) return;
      var k = t - went, dip = k < 1.2 ? Math.cos(k * 16) * Math.exp(-k * 3.4) : Math.sin(t * 2) * 0.05;
      pen.part(frame([p[0], p[1] + 0.1 + dip * 0.25, p[2]], 0), 'cyl', [0, 0, 0], [7.4, 0.08, 7.4], WHITE, { a: 0.5 });
      if (spec.drum) return;
      pen.near = d < 70;
      for (var c = 0; c < 6; c++) {
        var a = (c + 0.5) * TAU / 6, f = frame([p[0] + Math.sin(a) * 6.6, p[1] - 1.32, p[2] + Math.cos(a) * 6.6], a + PI);
        person(pen, f, M().merge(M().idle(t, c), { hat: wig, wig: [RED, '#5cc850', SKYBLUE, PINK, GOLD, '#ff7a2a'][c], cone: c % 2 ? CREAM : null, kit: CLOWN, ruff: BRIGHT[c], shoes: BRIGHT[(c + 2) % 8], lean: 0.12 - dip * 0.2,
          aimL: [0.6, 0.3 + dip * 0.5, 1.8], aimR: [-0.6, 0.3 + dip * 0.5, 1.8], nod: -0.35 + dip * 0.2, bob: -Math.abs(dip) * 0.12, t: t }));
      }
    } };
  });
  Rigs.register('ct_board', function (spec) {
    var p = spec.p, i = spec.i, went = -100;
    return { radius: 30, event: function (kind, msg) { if (kind === 'spring' && msg.i === i) went = Rigs.clock(); }, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 190 || !M()) return;
      var k = t - went, tip = k < 0.12 ? k / 0.12 : (k < 1.8 ? 1 - smooth((k - 1.1) / 0.7) : 0);
      // (pivot: the block; the low end is the thrown one's, toward -x)
      var f = child(frame(p, 0), [0, 0, 0], 0, 0, 0.3 - tip * 0.6);
      pen.part(f, 'box', [0, 0.1, 0], [14.6, 0.36, 2.4], GOLD); pen.part(f, 'box', [6.6, 0.4, 0], [1.6, 0.3, 2.4], RED); pen.part(f, 'box', [-6.6, 0.4, 0], [1.6, 0.3, 2.4], RED);
      // the strongman who lands on the other end: up on his drum, and down
      var J = k < 0.12 ? 0 : (k < 1.8 ? 0 : 1), hop = k < 1.8 ? 0 : Math.abs(Math.sin(t * 2.2)) * 0.5;
      pen.near = d < 70;
      var at = J ? [p[0] + 11.6, p[1] - 0.6 + hop, p[2]] : point(f, [6.6, 0.55, 0]);
      if (J) pen.part(frame([p[0] + 11.6, p[1] - 1.55, p[2]], 0), 'cyl', [0, 0, 0], [3.6, 1.9, 3.6], RED, { dec: 'ct_gores', dw: 1 });
      person(pen, frame(at, -PI / 2), M().merge(M().idle(t, 1), { scale: 1.16, kit: [KIT.sash], sash: '#c8a050', hat: 'headband', hatColour: RED, la: -2.6 + hop, ra: -2.6 + hop, lx: 0.5, rx: 0.5, t: t }));
    } };
  });

  // ========================================================== about the town
  function clownAt(pen, f, t, k, o) {
    return person(pen, f, M().merge({ hat: wig, wig: [RED, '#ff7a2a', '#5cc850', SKYBLUE, PINK, GOLD][k % 6], cone: k % 2 ? CREAM : null, kit: CLOWN, ruff: BRIGHT[k % 8], shoes: BRIGHT[(k + 3) % 8], t: t }, o));
  }
  /* The clowns' car: too small for the one clown in it, never mind the
     other eleven.  Up Main Street and back, and now and then a stop while
     it shakes itself and lets a few out. */
  function tinyCar(pen, f, t, c, shake) {
    var j = shake ? Math.sin(t * 40) * 0.08 : Math.sin(t * 17) * 0.03;
    var g = child(f, [0, 0.9 + j, 0], 0, 0, j * 0.6);
    pen.part(g, 'box', [0, 0.5, 0], [2.6, 1.3, 4.6], c); pen.part(g, 'box', [0, 1.5, -0.7], [2.3, 1.0, 1.9], CREAM); pen.part(g, 'box', [0, 2.1, -0.7], [2.5, 0.24, 2.1], RED);
    pen.part(g, 'box', [0, 1.1, 1.7], [1.5, 0.4, 1.0], shadeOf(c, -0.15)); pen.part(g, 'box', [0, 0.4, 2.36], [1.7, 0.8, 0.1], GOLD, { m: 'metal' });
    for (var e = -1; e <= 1; e += 2) {
      pen.part(g, 'sph', [e * 1.0, 0.95, 2.2], [0.8, 0.8, 0.6], '#fff2c0', { m: 'neon' });
      for (var z = -1; z <= 1; z += 2) { pen.part(f, 'cyl', [e * 1.45, 0.75, z * 1.5], [1.5, 0.45, 1.5], INK, { rz: PI / 2 }); pen.part(f, 'box', [e * 1.7, 0.75, z * 1.5], [0.06, 1.0, 1.0], '#ffffff', { dec: 'ct_wheel', a: -1, ry: e * PI / 2, rx: t * 7 }); }
    }
  }
  Rigs.register('ct_clowncar', function (spec, ctx) {
    var way = looper(spec.path), T = way.length / 13 + 9, heardAt = -20, LANE = way.length * 0.24;
    return { radius: 130, at: spec.path[0], draw: function (pen, t, ctx2) {
      var u = t % T, stop = 5, halt = LANE / 13, d = u < halt ? u * 13 : (u < halt + stop ? LANE : Math.min(way.length, LANE + (u - halt - stop) * 13)), here = way.at(d), dist = away(pen, here.p);
      if (dist > 230 || !M()) return;
      var parked = u > halt && u < halt + stop, f = frame(here.p, here.yaw);
      tinyCar(pen, f, t, GOLD, parked);
      pen.near = dist < 90;
      clownAt(pen, child(f, [0, 1.2, -0.9], 0, 0, 0), t, 0, { sit: 'chair', seat: 0.5, la: -1.3, ra: -1.3 + (parked ? Math.sin(t * 9) * 0.6 : 0), nod: Math.sin(t * 3) * 0.1 });
      if (parked) {
        // out they come, one after another, round the car and back in the other side
        for (var k = 0; k < 9; k++) {
          var v = (u - halt - 0.3 - k * 0.28) / 1.9;
          if (v < 0 || v > 1) continue;
          var a = v * PI, r = 3.6 + Math.sin(a) * 2.4;
          var q = point(f, [Math.sin(a + 0.1) * r, Math.abs(Math.sin(v * 14)) * 0.5, -Math.cos(a) * 2.6]);
          clownAt(pen, frame(q, here.yaw + PI / 2 - a + PI / 2), t, k + 1, M().merge(M().run(v * 22, 0.8), { la: -2.4, ra: -2.4 }));
        }
        if (t - heardAt > 6 && ctx2.sound && dist < 80) { heardAt = t; ctx2.sound('rr_circus_honk', here.p, 0.8); }
      }
    } };
  });
  Rigs.register('ct_washing', function (spec) {
    var p = spec.p, w = spec.w || 16, sd = spec.seed || 0;
    return { radius: w, draw: function (pen, t) {
      if (away(pen, p) > 150) return;
      pen.rod([p[0] - w / 2, p[1], p[2]], [p[0] + w / 2, p[1], p[2]], 0.08, CREAM);
      var n = Math.floor(w / 2.3);
      for (var i = 0; i < n; i++) {
        var x = -w / 2 + (i + 0.5) * w / n, k = (i + sd) % 4, c = CARNIVAL[(i * 3 + sd) % 7], f = child(frame([p[0] + x, p[1] - 0.05, p[2]], 0), [0, 0, 0], Math.sin(t * 2.3 + i * 1.1) * 0.22, 0, 0);
        if (k === 0) { pen.part(f, 'box', [0, -1.1, 0], [1.5, 1.9, 0.08], c, { dec: 'ct_harlequin' }); pen.part(f, 'box', [-0.95, -0.6, 0], [0.6, 1.0, 0.08], c); pen.part(f, 'box', [0.95, -0.6, 0], [0.6, 1.0, 0.08], c); }
        else if (k === 1) { pen.part(f, 'box', [-0.4, -1.3, 0], [0.6, 2.4, 0.08], c); pen.part(f, 'box', [0.4, -1.3, 0], [0.6, 2.4, 0.08], c); pen.part(f, 'box', [0, -0.4, 0], [1.5, 0.7, 0.1], c); }
        else if (k === 2) { pen.part(f, 'box', [-0.3, -0.9, 0], [0.4, 1.6, 0.08], RED); pen.part(f, 'box', [-0.1, -1.7, 0], [0.9, 0.4, 0.1], RED); }
        else { pen.part(f, 'box', [0, -0.9, 0], [1.7, 1.6, 0.06], CREAM, { dec: 'ct_gores' }); }
      }
    } };
  });
  Rigs.register('ct_clockhands', function (spec) {
    var p = spec.p, yaw = spec.yaw || 0;
    return { radius: 10, draw: function (pen, t) {
      if (away(pen, p) > 360) return;
      var f = frame(p, yaw), m = (t / 60) % 60, h = (t / 3600) % 12;
      pen.part(child(f, [0, 0, 0.12], 0, 0, -h / 12 * TAU), 'box', [0, 0.9, 0], [0.36, 2.0, 0.08], INK);
      pen.part(child(f, [0, 0, 0.2], 0, 0, -m / 60 * TAU), 'box', [0, 1.5, 0], [0.24, 3.1, 0.08], INK);
      pen.part(f, 'cyl', [0, 0, 0.2], [0.6, 0.2, 0.6], GOLD, { rx: PI / 2 });
    } };
  });
  Rigs.register('ct_popcorn', function (spec) {
    var p = spec.p, floss = spec.floss;
    return { radius: 12, draw: function (pen, t) {
      if (away(pen, p) > 130) return;
      var i, u, a;
      if (floss) {
        pen.part(frame([p[0], p[1] + 0.3, p[2]], t * 6), 'cyl', [0, 0, 0], [3.0, 0.5, 3.0], '#d8dce4', { m: 'metal' });
        for (i = 0; i < 10; i++) { a = t * 6 + i * 0.63; pen.part(frame([p[0] + Math.cos(a) * 1.2, p[1] + 0.8 + (i % 3) * 0.3, p[2] + Math.sin(a) * 0.9], a), 'box', [0, 0, 0], [0.9, 0.24, 0.3], i % 2 ? PINK : '#ffc8dc', { a: 0.85 }); }
        for (i = 0; i < 3; i++) pen.part(frame([p[0] - 2 + i * 2, p[1] + 1.9, p[2]], 0), 'sph', [0, 0, 0], [1.1, 1.2, 1.1], [PINK, SKYBLUE, '#ffe0a0'][i]);
        return;
      }
      for (i = 0; i < 16; i++) { u = (t * 1.6 + i * 0.37) % 1; a = i * 2.1; pen.part(frame([p[0] + Math.cos(a) * u * 1.9, p[1] + 0.2 + 7 * u * (1 - u) + 0.3, p[2] + Math.sin(a) * u * 1.1], i + t), 'box', [0, 0, 0], [0.34, 0.32, 0.34], i % 4 ? '#fff6d0' : GOLD); }
      pen.part(frame([p[0], p[1] + 0.3, p[2]], 0), 'box', [0, 0, 0], [5.0, 0.7, 3.0], '#fff2c0');
    } };
  });

  // ============================================================= the cannon
  Rigs.register('ct_cannon', function (spec, ctx) {
    var p = spec.p, yaw = spec.yaw || 0, i = spec.i, went = -100, puffs = [];
    return { radius: 40, event: function (kind, msg) { if (kind === 'cannon' && msg.i === i && msg.s === 'fire') went = Rigs.clock(); }, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 320) return;
      var k = t - went, kick = k < 0.9 ? Math.exp(-k * 5) * Math.cos(k * 9) : 0;
      // the barrel: lathe-turned, gold bands, a star on the breech, its mouth wide open
      var f = child(frame(p, yaw), [0, 0, 0], -0.92, 0, 0), B = child(f, [0, 0, -kick * 2.6], 0, 0, 0);
      pen.part(B, 'cyl', [0, 0, 2.0], [5.0, 13.0, 5.0], RED, { rx: PI / 2 });
      [[-3.8, 5.4], [0.6, 5.3], [5.0, 5.3], [8.4, 5.9]].forEach(function (b) { pen.part(B, 'cyl', [0, 0, b[0]], [b[1], 0.8, b[1]], GOLD, { rx: PI / 2, m: 'metal' }); });
      pen.part(B, 'cyl', [0, 0, 8.86], [4.2, 0.08, 4.2], INK, { rx: PI / 2 }); pen.part(B, 'sph', [0, 0, -4.4], [4.6, 4.6, 3.4], RED_DARK); pen.part(B, 'sph', [0, 0, -6.2], [1.5, 1.5, 1.5], GOLD, { m: 'metal' });
      for (var s = -1; s <= 1; s += 2) pen.part(B, 'box', [s * 2.56, 0, 2.6], [0.06, 3.4, 3.4], '#ffffff', { dec: 'ct_ringstar', a: -1, ry: s * PI / 2 });
      // the fuse, spitting before it goes
      var lit = spec.lit || 0;
      if (k < 1.6 && k >= 0) for (var j = 0; j < 9; j++) { var v = k * (0.7 + hash(j) * 0.5), q = point(f, [(hash(j + 5) - 0.5) * 5, (hash(j + 9) - 0.5) * 5, 10 + v * 16]); pen.part(frame(q, j), 'sph', [0, 0, 0], [3 + v * 6, 3 + v * 6, 3 + v * 6], '#f4e8f0', { a: clamp(0.8 - v * 0.55, 0, 1) }); }
      if (k < 0.14 && k >= 0) pen.part(f, 'cone', [0, 0, 13], [7, 9, 7], '#ffd060', { rx: PI / 2, m: 'neon', a: 0.9 });
      if (lit) pen.part(B, 'box', [0, 2.6, -4], [0.3, 0.3, 0.3], '#fff2a0', { m: 'neon' });
    } };
  });

  // ========================================================== the menagerie
  Rigs.register('ct_shower', function (spec) {
    var p = spec.p, floor = spec.floor || 0;
    return { radius: 20, draw: function (pen, t) {
      if (away(pen, p) > 130) return;
      pen.rod([p[0], p[1] + 2, p[2] - 3.4], [p[0], p[1] - 1, p[2]], 0.5, TEAL_DARK); pen.part(frame([p[0], p[1] - 1.3, p[2]], 0), 'cone', [0, 0, 0], [2.2, 1.0, 2.2], GOLD, { m: 'metal' });
      var H = p[1] - 2 - floor;
      for (var i = 0; i < 22; i++) { var u = (t * 1.1 + hash(i)) % 1, a = i * 2.4, r = 0.3 + hash(i + 3) * 1.6 * (0.4 + u); pen.part(frame([p[0] + Math.cos(a) * r, floor + H * (1 - u * u), p[2] + Math.sin(a) * r], 0), 'box', [0, 0, 0], [0.12, 0.8, 0.12], '#bff0ff', { a: 0.8 }); }
      for (i = 0; i < 3; i++) { u = (t * 0.9 + i / 3) % 1; pen.part(frame([p[0], floor + 0.06, p[2]], 0), 'cyl', [0, 0, 0], [1.5 + u * 3.6, 0.06, 1.5 + u * 3.6], WHITE, { a: 0.4 * (1 - u) }); }
    } };
  });
  /* The laziest lions in the world: one along each sofa, a third on the rug
     getting up, turning round and lying down again. */
  Rigs.register('ct_lions', function (spec, ctx) {
    if (!F) return null;
    var p = spec.p, cats = (spec.sofa || []).concat([[p[0] + 12, p[1], p[2] + 2]]).map(function (at, i) {
      var A = F.quad('lion', 40 + i, { mane: i !== 1, scale: 0.92 });
      return { A: A, S: F.state(at, i < 2 ? PI / 2 : 0.3, 50 + i), at: at, yaw: i < 2 ? (i ? -PI / 2 : PI / 2) : 0.3 };
    }), yawnAt = -20;
    return { radius: 40, blocks: true, update: function (dt, t, ctx2) {
      cats.forEach(function (c, i) {
        var who = nearest(ctx2, c.at), at = c.at, lie = 1;
        if (i === 2) { var u = (t * 0.05) % 1; lie = u > 0.25 ? 1 : 0; at = [c.at[0] + Math.sin(u * 4 * TAU) * (u < 0.25 ? 2.4 : 0), c.at[1], c.at[2] + Math.cos(u * 4 * TAU) * (u < 0.25 ? 1.6 : 1.6 / 1.6)]; }
        F.drive(c.A, c.S, at, dt, t, { lie: lie, look: who.d < 26 ? who.p.pos : null, alert: who.d < 9 ? 0.5 : 0, face: c.yaw });
        if (who.d < 12 && t - yawnAt > 9 && ctx2.sound) { yawnAt = t; ctx2.sound('fa_roar', c.at, 0.35); }
      });
    }, draw: function (pen, t) {
      if (away(pen, p) > 220) return;
      cats.forEach(function (c, i) {
        F.draw(pen, c.A, c.S, t, F.lod(pen, c.at));
        // a yawn: the jaw right down, one after another
        var y = bell(((t * 0.16 + i * 0.33) % 1 - 0.1) / 0.16);
        if (y > 0.02) { var hd = child(frame([c.S.pos[0], c.S.pos[1], c.S.pos[2]], c.S.yaw, c.A.k), [0, 1.9, 4.0], 0, c.S.lookYaw || 0, 0); pen.part(hd, 'box', [0, -0.1 - y * 0.3, 0.3], [0.5, 0.7 * y, 0.2], '#8a2a30'); }
      });
    } };
  });
  Rigs.register('ct_lionrun', function (spec, ctx) {
    if (!F) return null;
    var p = spec.p, cats = [0, 1, 2].map(function (i) { return { A: F.quad('lion', 60 + i, { mane: i === 0 }), S: F.state([p[0] + i * 9 - 9, p[1], p[2] - 4], PI / 2, 70 + i) }; });
    return { radius: 40, blocks: true, update: function (dt, t) {
      cats.forEach(function (c, i) {
        var L = 17, u = ((t * 2.3 + i * 23) % (4 * L)) / (4 * L), x = u < 0.5 ? -L + u * 4 * L : L - (u - 0.5) * 4 * L;
        F.drive(c.A, c.S, [p[0] + x, p[1], p[2] - 5.4 + (u < 0.5 ? 1.3 : -1.3) + (i - 1) * 0.3], dt, t, {});
      });
    }, draw: function (pen, t) { if (away(pen, p) < 130) cats.forEach(function (c) { F.draw(pen, c.A, c.S, t, F.lod(pen, c.S.pos)); }); } };
  });

  /* Seals: up on their tubs with a ball each, and a fourth doing lengths. */
  function seal(pen, f, t, k, o) {
    var c = ['#4a5068', '#5a6078', '#3e4458'][k % 3], b = child(f, [0, 0.9, 0], o.flat ? 0 : -0.5, 0, 0);
    pen.part(b, 'box', [0, 0, 0], [1.5, 1.4, 3.0], c); pen.part(b, 'box', [0, -0.05, -1.9], [1.05, 0.95, 1.3], c);
    for (var s = -1; s <= 1; s += 2) {
      pen.part(child(b, [s * 0.75, -0.3, 0.9], 0, s * 0.5, -s * (0.5 + 0.35 * Math.abs(Math.sin(t * (o.clap ? 9 : 2) + k)))), 'box', [s * 0.6, 0, 0], [1.3, 0.22, 0.8], shadeOf(c, -0.15));
      pen.part(child(b, [s * 0.3, 0, -2.6], Math.sin(t * 5 + k) * 0.3, s * 0.3, 0), 'box', [0, 0, -0.4], [0.5, 0.16, 1.0], shadeOf(c, -0.15));
    }
    var n = child(b, [0, 0.5, 1.5], o.flat ? -0.2 : 0.1, 0, 0); pen.part(n, 'box', [0, 0.5, 0], [1.1, 1.5, 1.1], c);
    var h = child(n, [0, 1.3, 0.1], o.flat ? 0.2 : -0.35, Math.sin(t * 1.2 + k) * 0.15, 0);
    pen.part(h, 'box', [0, 0.2, 0.2], [1.0, 0.95, 1.2], c); pen.part(h, 'box', [0, 0.05, 0.95], [0.6, 0.55, 0.5], shadeOf(c, 0.2)); pen.part(h, 'box', [0, 0.24, 1.22], [0.28, 0.2, 0.1], INK);
    for (s = -1; s <= 1; s += 2) { pen.part(h, 'box', [s * 0.42, 0.4, 0.7], [0.16, 0.2, 0.16], INK); pen.part(h, 'box', [s * 0.55, 0.0, 0.95], [0.6, 0.04, 0.04], CREAM, { rz: s * 0.2 }); }
    return point(h, [0, 0.35, 1.3]);
  }
  Rigs.register('ct_seals', function (spec, ctx) {
    var tubs = spec.tubs || [], box = spec.pool, w = spec.water || 2, barked = -10;
    return { radius: 60, blocks: false, draw: function (pen, t, ctx2) {
      var d = away(pen, spec.p);
      if (d > 220) return;
      var was = pen.blocks, balls = [];
      pen.blocks = true;
      tubs.forEach(function (q, k) {
        var nose = seal(pen, frame(q, 0.3 - k * 0.3), t, k, { clap: k === 1 });
        balls.push([nose[0] + Math.sin(t * 2.1 + k) * 0.12, nose[1] + 1.0 + (k === 1 ? Math.abs(Math.sin(t * 2.4)) * 3.2 : 0), nose[2] + 0.15]);
      });
      // lengths, under and over
      var u = t * 0.16, x = box[0] + (box[1] - box[0]) * (0.5 + 0.5 * Math.sin(u * TAU * 0.5)), z = box[2] + (box[3] - box[2]) * (0.5 + 0.5 * Math.sin(u * TAU * 0.31 + 1)), leap = Math.max(0, Math.sin(t * 1.5) - 0.55) * 7;
      var yaw = Math.atan2((box[1] - box[0]) * Math.cos(u * TAU * 0.5), (box[3] - box[2]) * 0.62 * Math.cos(u * TAU * 0.31 + 1));
      seal(pen, child(frame([x, w - 1.0 + leap, z], yaw), [0, 0, 0], leap > 0 ? -Math.cos(t * 1.5) * 0.7 : 0, 0, 0), t, 3, { flat: true });
      pen.blocks = was;
      balls.forEach(function (b, k) { pen.part(frame(b, t * 2), 'sph', [0, 0, 0], [1.9, 1.9, 1.9], CREAM, { dec: ['ct_gores', 'ct_gores2', 'ct_gores3'][k], dw: 1 }); });
      for (var i = 0; i < 4; i++) { var v = (t * 0.5 + i / 4) % 1; pen.part(frame([x - Math.sin(yaw) * v * 5, w + 0.05, z - Math.cos(yaw) * v * 5], yaw), 'box', [0, 0, 0], [1.5 + v * 2, 0.05, 0.4], WHITE, { a: 0.5 * (1 - v) }); }
      if (t - barked > 7 && ctx2.sound && d < 60) { barked = t; ctx2.sound('rr_circus_arf', spec.p, 0.7); }
    } };
  });
  /* High diving into a barrel: up the ladder, a long look down, a somersault
     and a half, a splash as high as the tower; then he climbs out and goes
     and does it again. */
  Rigs.register('ct_diver', function (spec, ctx) {
    var top = spec.p, to = spec.to, foot = spec.foot, last = 0;
    return { radius: 70, draw: function (pen, t, ctx2) {
      var d = Math.min(away(pen, to), away(pen, top));
      if (d > 250 || !M()) return;
      pen.near = d < 90;
      var u = t % 24, m = M(), dress = { hat: 'headband', hatColour: RED, kit: [KIT.sash, KIT.cape], sash: GOLD, cape: TEAL, t: t }, ladder = [foot[0] + 3.4, foot[1], foot[2] - 1.6], board = [top[0] - 1.6, top[1], top[2]];
      if (u < 11) person(pen, frame([ladder[0], ladder[1] + (top[1] - ladder[1]) * u / 11, ladder[2]], PI), m.merge({ la: -2.5 + Math.sin(t * 5) * 0.4, ra: -2.5 - Math.sin(t * 5) * 0.4, ll: -0.6 - Math.sin(t * 5) * 0.4, rl: -0.6 + Math.sin(t * 5) * 0.4, lk: 0.8, rk: 0.8 }, dress));
      else if (u < 13) person(pen, frame(mix([ladder[0], top[1], top[2]], board, (u - 11) / 2), -PI / 2), m.merge(m.walk(t * 6, 0.4), dress));
      else if (u < 16.4) person(pen, frame(board, -PI / 2), m.merge(m.idle(t, 3), u < 14.6 ? m.wave(t, -1) : { la: -3.0, ra: -3.0, nod: 0.5 }, dress));
      else if (u < 18) {
        var k = (u - 16.4) / 1.6, q = mix(board, to, Math.min(1, k * 1.05)); q[1] = board[1] + 5 * k - (board[1] + 5 - to[1]) * k * k;
        person(pen, child(child(frame(q, -PI / 2), [0, 2.6, 0], k * PI * 3, 0, 0), [0, -2.6, 0], 0, 0, 0), m.merge({ la: -3.0, ra: -3.0, ll: -0.1, rl: -0.1 }, dress));
      } else if (u > 20) {
        person(pen, frame([to[0], to[1] - 3.4 + Math.min(1, (u - 20) / 0.8) * 1.6, to[2]], 0.4), m.merge(m.cheer(t, 2), dress));
      }
      var s = u - 18;
      if (s > 0 && s < 2.4) for (var i = 0; i < 26; i++) { var a = hash(i) * TAU, v = 5 + hash(i + 3) * 6, r = v * s * 0.35, y = (24 + hash(i + 8) * 14) * s - 31 * s * s; if (y > -3) pen.part(frame([to[0] + Math.cos(a) * r, to[1] + y, to[2] + Math.sin(a) * r], a), 'box', [0, 0, 0], [0.7, 0.9, 0.7], '#c8f4ff', { a: 0.85 }); }
      if (last < 18 && u >= 18 && ctx2.sound) { ctx2.sound('rr_circus_splash', to, 0.9); ctx2.sound('rr_circus_cheer', to, 0.5); }
      if (last < 14.6 && u >= 14.6 && ctx2.sound) ctx2.sound('rr_circus_roll', to, 0.6);
      last = u;
    } };
  });

  Rigs.register('ct_balloon', function (spec) {
    var p = spec.p, H = spec.h || 30;
    return { radius: 90, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 620) return;
      var bob = Math.sin(t * 0.5) * 1.5 + (0.5 + 0.5 * Math.sin(t * 0.09)) * 9, dx = Math.sin(t * 0.23) * 3.4, dz = Math.cos(t * 0.19) * 2.8;
      var f = child(frame([p[0] + dx, p[1] + H + bob, p[2] + dz], t * 0.05), [0, 0, 0], dz * 0.015, 0, -dx * 0.015);
      pen.part(f, 'sph', [0, 0, 0], [27, 29, 27], RED, { dec: 'ct_balloon', dw: 1 }); pen.part(f, 'cone', [0, -14.4, 0], [14, 9, 14], GOLD, { rx: PI }); pen.part(f, 'cyl', [0, -18.6, 0], [4.6, 1.0, 4.6], RED_DARK);
      for (var i = 0; i < 4; i++) { var sx = i % 2 ? 1 : -1, sz = i < 2 ? 1 : -1; pen.rod(point(f, [sx * 2, -18.8, sz * 2]), point(f, [sx * 1.9, -22.6, sz * 1.9]), 0.1, CREAM); pen.rod(point(f, [sx * 2.2, -25, sz * 2.2]), [p[0] + sx * 6.4, p[1] + 3.2, p[2] + sz * 6.4], 0.14, '#c8a878'); }
      pen.part(f, 'box', [0, -24, 0], [4.6, 2.9, 4.6], '#c89a5a', { dec: 'ct_check' }); pen.part(f, 'box', [0, -22.5, 0], [5.0, 0.4, 5.0], RED);
      for (i = 0; i < 4; i++) pen.part(f, 'box', [(i % 2 ? 1 : -1) * 2.6, -24.4, (i < 2 ? 1 : -1) * 1.2], [0.7, 1.3, 1.0], '#d8b888');
      if (d < 190 && M()) { pen.near = d < 80; person(pen, child(f, [-0.9, -25.3, 0], 0, 0.6, 0), M().merge(M().wave(t, -1), { hat: 'tophat', hatColour: PLUM, kit: ['sunnies'], t: t })); person(pen, child(f, [1.1, -25.3, 0.3], 0, -1.0, 0), M().merge(M().idle(t, 2), { hat: 'sunhat', hold: 'binoculars', aimR: [-0.3, 2.5, 1.4], aimL: [0.3, 2.4, 1.4], t: t })); }
      if (Math.sin(t * 0.7) > 0.7) pen.part(f, 'cone', [0, -19.6, 0], [1.1, 2.6, 1.1], '#ffb040', { m: 'neon', a: 0.9 });
    } };
  });

  // ==================================================== the clowns' brigade
  Rigs.register('ct_firebell', function (spec, ctx) {
    var p = spec.p, rang = -20;
    return { radius: 20, draw: function (pen, t, ctx2) {
      if (away(pen, p) > 220) return;
      var u = (t % 34) / 34, going = u < 0.14, a = going ? Math.sin(t * 9) * 0.6 : Math.sin(t) * 0.03, f = child(frame(p, 0), [0, 0, 0], 0, 0, a);
      pen.part(f, 'cone', [0, -1.0, 0], [2.6, 2.4, 2.6], GOLD, { m: 'metal' }); pen.part(f, 'cyl', [0, -2.1, 0], [2.9, 0.4, 2.9], GOLD, { m: 'metal' }); pen.part(f, 'sph', [0, -2.5, 0], [0.7, 0.7, 0.7], INK);
      if (going && t - rang > 1 && ctx2.sound && heard(pen, p) < 90) { rang = t; ctx2.sound('rr_circus_ding', p, 0.5); }
    } };
  });
  /* The fire engine: out of its door on a shout, round the yard in reverse,
     squirting everything but the fire, and home. */
  Rigs.register('ct_fireengine', function (spec) {
    var a = spec.p, b = spec.out;
    return { radius: 60, draw: function (pen, t) {
      var d = away(pen, a);
      if (d > 230 || !M()) return;
      var u = (t % 34) / 34, k = u < 0.16 ? 0 : (u < 0.26 ? smooth((u - 0.16) / 0.1) : (u < 0.84 ? 1 : 1 - smooth((u - 0.84) / 0.1)));
      var out = u > 0.26 && u < 0.84, w = (u - 0.26) / 0.58, yaw = out ? Math.sin(w * TAU * 2) * 1.0 : 0;
      var at = mix(a, b, k); if (out) { at[0] += Math.sin(w * TAU * 2) * 3.4; at[2] += Math.sin(w * TAU * 4) * 1.2; }
      var f = frame(at, yaw);
      tinyCar(pen, f, t, RED, out);
      pen.part(f, 'box', [0, 3.2, -0.4], [1.0, 0.24, 5.4], CREAM); for (var i = 0; i < 6; i++) pen.part(f, 'box', [0, 3.3, -2.6 + i * 0.9], [1.2, 0.16, 0.2], GOLD);
      pen.part(f, 'box', [0, 3.0, 0.9], [0.9, 0.5, 0.5], Math.sin(t * 12) > 0 ? '#ff4a3a' : '#5ab8ff', { m: 'neon' });
      pen.near = d < 80;
      clownAt(pen, child(f, [0, 1.2, -0.9], 0, 0, 0), t, 2, { sit: 'chair', seat: 0.5, la: -1.3, ra: -2.4 + Math.sin(t * 7) * 0.4 });
      clownAt(pen, child(f, [0, 1.0, -2.9], 0, PI, 0), t, 5, { la: -1.2, ra: -1.2, bob: Math.abs(Math.sin(t * 8)) * 0.3 });
      if (out) for (i = 0; i < 12; i++) { var v = (t * 1.2 + i / 12) % 1, q = point(f, [Math.sin(t * 2) * v * 3, 2.4 + 7 * v - 9 * v * v, -3.4 - v * 10]); pen.part(frame(q, 0), 'box', [0, 0, 0], [0.5, 0.5, 0.7], '#c8f0ff', { a: 0.8 }); }
    } };
  });

  // ============================================================== the midway
  Rigs.register('ct_ducks', function (spec) {
    var p = spec.p, w = spec.w || 11, yaw = spec.yaw || 0;
    return { radius: 16, blocks: true, draw: function (pen, t) {
      if (away(pen, p) > 140) return;
      var f = frame(p, yaw);
      for (var r = 0; r < 2; r++) for (var i = 0; i < 6; i++) {
        var u = ((t * (r ? 0.05 : 0.07) * (r ? -1 : 1) + i / 6) % 1 + 1) % 1, hit = Math.floor(t * 0.4 + r) % 6 === i, k = hit ? smooth(((t * 0.4 + r) % 1) * 4) : 0;
        var g = child(f, [-w / 2 + u * w, r ? 2.1 : 0.4, r ? -1.0 : 0.2], -k * 1.5, r ? -PI / 2 : PI / 2, 0), c = (i + r) % 3 ? GOLD : WHITE;
        pen.part(g, 'box', [0, 0.45, 0], [0.5, 0.8, 1.3], c); pen.part(g, 'box', [0, 1.1, 0.5], [0.46, 0.6, 0.6], c); pen.part(g, 'box', [0, 1.05, 0.95], [0.36, 0.2, 0.4], '#ff8a2a'); pen.part(g, 'box', [0, 0.75, -0.7], [0.4, 0.4, 0.3], c);
      }
      for (i = 0; i < 5; i++) pen.part(child(f, [-w / 2 + (i + 0.5) * w / 5, 0.05 + Math.sin(t * 2 + i) * 0.12, 0.7], 0, 0, 0), 'box', [0, 0, 0], [w / 5 + 0.05, 0.7, 0.1], i % 2 ? SKYBLUE : '#3a8ae0');
    } };
  });
  Rigs.register('ct_steam', function (spec) {
    var p = spec.p, sd = spec.seed || 0;
    return { radius: 20, draw: function (pen, t) {
      if (away(pen, p) > 130) return;
      for (var i = 0; i < 5; i++) { var u = (t * 0.5 + i / 5 + sd * 0.17) % 1; pen.part(frame([p[0] + Math.sin(i * 2.3 + t * 0.6) * 0.5 + u, p[1] + u * 4.6, p[2] + Math.cos(i * 1.7) * 0.5], 0), 'sph', [0, 0, 0], [0.7 + u * 1.8, 0.6 + u * 1.6, 0.7 + u * 1.8], WHITE, { a: 0.45 * (1 - u) }); }
    } };
  });
  /* The high striker: a great swing of the mallet, the puck up the tower --
     most goes nearly make it; one in four rings the bell. */
  Rigs.register('ct_striker', function (spec, ctx) {
    var p = spec.p, H = spec.h || 25, last = -1;
    return { radius: 40, draw: function (pen, t, ctx2) {
      var d = away(pen, p);
      if (d > 260 || !M()) return;
      var n = Math.floor(t / 5.4), u = (t % 5.4) / 5.4, win = n % 4 === 3, reach = win ? 1 : 0.5 + hash(n) * 0.42, hit = 0.42, k = (u - hit) / 0.34;
      var y = k > 0 && k < 1 ? H * reach * (1 - Math.pow(2 * k - 1, 2)) * (k < 0.5 ? 1 : 1) : 0;
      pen.part(frame([p[0], p[1] + 1 + y, p[2] + 0.6], 0), 'box', [0, 0, 0], [1.6, 0.9, 0.5], RED); pen.part(frame([p[0], p[1] + 1 + y, p[2] + 0.34], 0), 'box', [0, 0, 0], [0.9, 0.5, 0.1], GOLD, { m: 'neon' });
      for (var i = 0; i < 9; i++) pen.part(frame([p[0] + 1.5, p[1] + 2.5 + i * 2.7, p[2] + 1.2], 0), 'box', [0, 0, 0], [0.5, 0.5, 0.5], y > 1.5 + i * 2.7 ? [BULB, GOLD, PINK][i % 3] : '#a8823a', y > 1.5 + i * 2.7 ? { m: 'neon' } : null);
      if (win && k > 0.5 && k < 1.6) for (i = 0; i < 8; i++) { var a = i * TAU / 8, r = (k - 0.5) * 7; pen.part(frame([p[0] + Math.cos(a) * r, p[1] + H + 3.4 + Math.sin(a) * r, p[2]], 0), 'box', [0, 0, 0], [0.7, 0.7, 0.3], i % 2 ? GOLD : WHITE, { m: 'neon', a: clamp(1.6 - k, 0, 1), rz: a }); }
      var sw = u < 0.3 ? smooth(u / 0.3) : (u < hit ? 1 - smooth((u - 0.3) / (hit - 0.3)) * 1.35 : (u < 0.6 ? -0.35 : -0.35 + smooth((u - 0.6) / 0.4) * 0.35));
      pen.near = d < 80;
      var f = frame([p[0], p[1] - 1.2, p[2] - 6.4], 0), fr = person(pen, f, M().merge({ scale: 1.12, hat: 'headband', hatColour: GOLD, kit: [KIT.sash], sash: '#c8a050', lean: 0.45 - sw * 0.7, la: -1.1 - sw * 1.8, ra: -1.1 - sw * 1.8, lx: -0.1, rx: -0.1, spread: 0.24, t: t }, null));
      if (fr) { var g = child(fr.hand.r, [0.4, 0, 0], -1.2 + (1 - sw) * 1.5, 0, 0); pen.part(g, 'cyl', [0, 1.9, 0.2], [0.24, 4.4, 0.24], '#c89a5a'); pen.part(g, 'cyl', [0, 4.0, 0.2], [1.5, 2.6, 1.5], WOODS, { rx: PI / 2 }); }
      if (last >= 0 && last < hit && u >= hit && ctx2.sound && d < 90) ctx2.sound('rr_circus_stomp', p, 0.7);
      if (win && last < hit + 0.17 && u >= hit + 0.17 && ctx2.sound && d < 110) ctx2.sound('rr_circus_ding', p, 0.9);
      last = u;
    } };
  });
  var WOODS = '#a8683a';
  Rigs.register('ct_organ', function (spec, ctx) {
    var p = spec.p, heardAt = -30, tune = [0, 2, 4, 2, 0, 2, 4, 7, 6, 4, 2, 4, 3, 1, 5, 1];
    return { radius: 30, draw: function (pen, t, ctx2) {
      var d = away(pen, p);
      if (d > 220 || !M()) return;
      var f = frame(p, -PI / 2), step = Math.floor(t / 0.19);
      for (var i = 0; i < 13; i++) {
        var h = 7.2 - Math.abs(i - 6) * 0.62, on = tune[step % 16] * 2 % 13 === i || (tune[(step + 5) % 16] * 2 + 1) % 13 === i, x = (i - 6) * 1.1;
        pen.part(f, 'cyl', [x, h / 2 - 0.8, 0.3], [0.84, h, 0.84], i % 2 ? GOLD : CREAM, { m: 'metal' }); pen.part(f, 'box', [x, 0.4, 0.74], [0.5, 0.36, 0.1], INK);
        if (on) for (var k = 0; k < 3; k++) { var u = ((t * 1.7 + k / 3) % 1); pen.part(child(f, [x, h - 0.6 + u * 3.4, 0.3], 0, 0, 0), 'sph', [0, 0, 0], [0.6 + u * 1.5, 0.6 + u * 1.3, 0.6 + u * 1.5], WHITE, { a: 0.7 * (1 - u) }); }
      }
      // two little figures either end, turning and beating time
      for (var e = -1; e <= 1; e += 2) { pen.near = d < 60; person(pen, child(f, [e * 6.6, -1.6, 1.6], 0, Math.sin(t * 2 + e) * 0.5, 0), { scale: 0.56, hat: pillbox, hatColour: e > 0 ? RED : TEAL, ra: -1.4 + Math.sin(t * 10.4) * 0.5, la: -1.4 - Math.sin(t * 10.4) * 0.5, hold: HELD.handbell, t: t }); }
      if (t - heardAt > 9 && ctx2.sound && heard(pen, p) < 75) { heardAt = t; ctx2.sound('rr_circus_organ', p, 0.55); }
    } };
  });

  // ============================================================ the sideshow
  Rigs.register('ct_invisible', function (spec, ctx) {
    var p = spec.p, yaw = spec.yaw || 0;
    return { radius: 14, draw: function (pen, t, ctx2) {
      if (away(pen, p) > 90) return;
      var near = nearest(ctx2, p), shy = near.d < 9 ? 1 : 0, f = frame(p, yaw), nod = Math.sin(t * 0.9) * 0.08;
      // his hat, his spectacles, his gloves, his slippers and the evening paper
      var h = child(f, [0, 4.3 + Math.sin(t * 1.3) * 0.04, 0.1], nod, shy ? Math.sin(t * 2) * 0.2 : 0, 0);
      pen.part(h, 'cyl', [0, 0.3, 0], [2.4, 0.14, 2.4], INK); pen.part(h, 'sph', [0, 0.66, 0], [1.6, 1.3, 1.6], INK); pen.part(h, 'cyl', [0, 0.44, 0], [1.66, 0.24, 1.66], RED);
      for (var e = -1; e <= 1; e += 2) { pen.part(h, 'torus', [e * 0.38, -0.3, 0.9], [0.66, 0.12, 0.66], GOLD, { rx: PI / 2 }); pen.part(f, 'box', [e * 0.55, 0.3, 2.3 + Math.sin(t * 1.5 + e) * 0.08], [0.7, 0.5, 1.3], PLUM); }
      var turn = (t * 0.12) % 1, n = child(f, [0, 2.1 + nod, 2.0 + shy * 0.2], -0.35, 0, 0);
      for (e = -1; e <= 1; e += 2) { pen.part(child(n, [e * 0.05, 0, 0], 0, e * 0.22, 0), 'box', [e * 0.85, 0, 0], [1.6, 2.1, 0.06], WHITE); for (var l = 0; l < 5; l++) pen.part(child(n, [e * 0.05, 0, 0], 0, e * 0.22, 0), 'box', [e * 0.85, 0.7 - l * 0.36, 0.05], [1.2, 0.1, 0.02], '#8a8a8a'); pen.part(n, 'box', [e * 1.6, -0.5, -0.05], [0.44, 0.6, 0.4], WHITE); }
      if (turn < 0.14) pen.part(child(n, [0, 0, 0.05], 0, PI * (0.5 - turn / 0.14) * -1 + PI, 0), 'box', [0.85, 0, 0], [1.6, 2.1, 0.03], '#f4f0e4');
      // a cup of tea that helps itself
      var s = bell(((t * 0.11 + 0.4) % 1) / 0.2), c = child(f, [1.9 - s * 1.1, 1.6 + s * 1.6, 1.0], -s * 0.5, 0, 0);
      pen.part(c, 'cyl', [0, 0, 0], [0.9, 0.7, 0.9], WHITE); pen.part(c, 'cyl', [0, 0.3, 0], [0.74, 0.1, 0.74], '#8a5a3a');
    } };
  });
  Rigs.register('ct_flea', function (spec) {
    var p = spec.p;
    return { radius: 10, draw: function (pen, t) {
      if (away(pen, p) > 60) return;
      var u = (t * 0.3) % 1, up = u < 0.35 ? smooth(u / 0.35) : (u < 0.7 ? 1 : 1 - smooth((u - 0.7) / 0.12)), f = frame(p, PI / 2), shake = up > 0.9 ? Math.sin(t * 30) * 0.03 : 0;
      pen.part(f, 'box', [0, 0.1, 0], [2.6, 0.2, 1.9], RED); pen.part(f, 'sph', [0, 0.26 + up * 0.03, 0], [0.1, 0.12, 0.1], INK);
      var b = child(f, [0, 0.34 + up * 0.9, 0], 0, 0, shake); pen.part(b, 'cyl', [0, 0, 0], [0.12, 3.0, 0.12], '#d8dce4', { rz: PI / 2, m: 'metal' });
      for (var e = -1; e <= 1; e += 2) { pen.part(b, 'cyl', [e * 1.3, 0, 0], [1.3, 0.3, 1.3], INK, { rz: PI / 2 }); pen.part(b, 'cyl', [e * 1.5, 0, 0], [0.5, 0.12, 0.5], GOLD, { rz: PI / 2 }); }
      // the glass you look at him through
      var g = child(f, [0, 1.9, 1.6], 0.2, 0, 0); pen.part(g, 'torus', [0, 0, 0], [2.3, 0.3, 2.3], GOLD, { rx: PI / 2, m: 'metal' }); pen.part(g, 'cyl', [0, 0, 0], [1.9, 0.08, 1.9], '#c8f0ff', { rx: PI / 2, a: 0.25 }); pen.rod(point(g, [0, -1.1, 0]), [p[0] + 2.2, p[1], p[2]], 0.16, GOLD);
    } };
  });
  /* Everything in the upside-down room is the right way up for the two at
     tea on its ceiling; only their tea is in any doubt. */
  Rigs.register('ct_upsidedown', function (spec) {
    var p = spec.p;
    return { radius: 16, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 110 || !M()) return;
      var f = child(frame([p[0], p[1] - 0.12, p[2]], 0), [0, 0, 0], 0, 0, PI);
      pen.part(f, 'box', [0, 2.3, 0], [4.6, 0.3, 3.2], WHITE); pen.part(f, 'box', [0, 2.48, 0], [4.7, 0.06, 3.3], '#ffffff', { dec: 'ct_check', rx: -PI / 2, a: -1 });
      for (var i = 0; i < 4; i++) pen.part(f, 'box', [(i % 2 ? 1 : -1) * 1.9, 1.1, (i < 2 ? 1 : -1) * 1.2], [0.26, 2.2, 0.26], WOODS);
      pen.part(f, 'cyl', [0, 2.9, 0], [1.2, 0.9, 1.2], TEAL); pen.part(f, 'sph', [0, 3.4, 0], [0.9, 0.4, 0.9], TEAL); pen.part(f, 'box', [0.9, 3.0, 0], [0.9, 0.2, 0.2], TEAL, { rz: 0.4 });
      for (var e = -1; e <= 1; e += 2) {
        pen.part(f, 'box', [e * 4.0, 0.7, 0], [1.8, 1.4, 1.8], RED); pen.part(f, 'box', [e * 4.9, 2.4, 0], [0.3, 3.0, 1.8], RED); pen.near = d < 50;
        person(pen, child(f, [e * 4.0, 0, 0], 0, -e * PI / 2, 0), M().merge(M().sip(t, e + 3, -1), M().talk(t, e, 1), { sit: 'chair', seat: 1.4, hat: e > 0 ? 'bowler' : 'sunhat', hatColour: e > 0 ? INK : PINK, hold: 'mug', t: t }));
        pen.part(f, 'cyl', [e * 1.2, 2.66, 0.4], [0.7, 0.3, 0.7], WHITE);
      }
      for (i = 0; i < 4; i++) { var u = (t * 0.8 + i / 4) % 1; pen.part(f, 'box', [-1.2, 2.9 + u * 7.6, 0.4], [0.16, 0.34, 0.16], '#8a5a3a', { a: 1 - u * 0.5 }); }
    } };
  });

  /* The Hall of Mirrors really does: whoever stands in front of a pane is
     in it, too tall, too wide, wobbling or standing on their head. */
  Rigs.register('ct_mirrors', function (spec, ctx) {
    var panes = spec.panes || [], OUT = { 'z+': [0, 1, 0], 'z-': [0, -1, PI], 'x+': [1, 0, PI / 2], 'x-': [-1, 0, -PI / 2] };
    return { radius: 50, draw: function (pen, t, ctx2) {
      if (away(pen, spec.p) > 80) return;
      var who = players(ctx2), TEAMC = { red: '#c4281c', blue: '#2f6aa8' };
      for (var i = 0; i < panes.length; i++) {
        var c = panes[i][0], o = OUT[panes[i][1]], w = panes[i][2], along = o[0] ? 2 : 0;
        // a sheen sliding over the glass
        var sh = ((t * 0.17 + i * 0.37) % 1) * w - w / 2, sp = [c[0] + o[0] * 0.27, c[1] + 5.4, c[2] + o[1] * 0.27]; sp[along] += sh;
        pen.part(frame(sp, o[2]), 'box', [0, 0, 0], [0.7, 9.6, 0.02], WHITE, { a: 0.28, rz: 0.12 });
        for (var k = 0; k < who.length; k++) {
          var q = who[k].pos, front = (q[0] - c[0]) * o[0] + (q[2] - c[2]) * o[1], side = along ? q[2] - c[2] : q[0] - c[0];
          if (front < 0.3 || front > 13 || Math.abs(side) > w / 2 + 0.6 || Math.abs(q[1] - c[1]) > 5) continue;
          var mode = i % 4, small = 1 - front * 0.028, sx = (mode === 0 ? 0.62 : mode === 1 ? 1.7 : 1) * small, sy = (mode === 0 ? 1.45 : mode === 1 ? 0.66 : 1) * small;
          var at = [c[0] + o[0] * 0.3, c[1] + 0.5 + (q[1] - c[1]) * 0.6, c[2] + o[1] * 0.3]; at[along] += clamp(side, -w / 2 + 1, w / 2 - 1);
          var f = frame(at, o[2]), flip = mode === 3, wave = mode === 2 ? 0.5 : 0, col = TEAMC[who[k].team] || PLUM;
          [[0, 1.0, 1.9, 2.0, LEG], [0, 3.1, 2.0, 2.2, col], [1.35, 3.0, 0.75, 2.0, SKINNY], [-1.35, 3.0, 0.75, 2.0, SKINNY], [0, 4.8, 1.4, 1.3, SKINNY]].forEach(function (b) {
            var y = flip ? 9.4 - b[1] * sy : b[1] * sy, x = b[0] * sx + Math.sin(t * 2 + y * 0.9) * wave;
            pen.part(f, 'box', [x, y, 0], [b[2] * sx, b[3] * sy, 0.05], b[4]);
          });
          var ey = flip ? 9.4 - 4.95 * sy : 4.95 * sy; for (var e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * 0.3 * sx + Math.sin(t * 2 + ey * 0.9) * wave, ey, 0.03], [0.16 * sx, 0.3 * sy, 0.05], INK);
        }
      }
    } };
  });
  var LEG = '#3a3d42', SKINNY = '#e8d9b8';

  // =========================================================== the back yard
  Rigs.register('ct_flapjack', function (spec) {
    var p = spec.p, yaw = spec.yaw || 0;
    return { radius: 14, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 100 || !M()) return;
      pen.near = d < 60;
      var u = (t * 0.42) % 1, k = u < 0.5 ? bell(u / 0.5) : 0, f = frame(p, yaw);
      var fr = person(pen, f, M().merge(M().idle(t, 1), { hat: 'chef', kit: ['apron'], ra: -1.3 - (u < 0.12 ? bell(u / 0.12) * 0.7 : 0), la: -0.7, nod: -k * 0.5, t: t, hold: function (pn, h) { pn.part(h, 'cyl', [0, 0.1, 1.2], [1.7, 0.2, 1.7], INK, { m: 'metal' }); pn.part(h, 'box', [0, 0.1, 0.3], [0.16, 0.16, 1.0], INK); } }));
      if (fr) { var h = point(fr.hand.r, [0, 0.3, 1.2]); pen.part(frame([h[0], h[1] + k * 5.4, h[2]], 0), 'cyl', [0, 0, 0], [1.4, 0.16, 1.4], '#e8b060', { rx: k > 0.02 ? u * 26 : 0 }); }
    } };
  });
  Rigs.register('ct_fire', function (spec) {
    var p = spec.p;
    return { radius: 20, draw: function (pen, t) {
      if (away(pen, p) > 200) return;
      for (var i = 0; i < 6; i++) { var a = i * 1.05, k = 0.7 + 0.3 * Math.sin(t * 9 + i * 2.3); pen.part(frame([p[0] + Math.cos(a) * 0.6, p[1] + 0.9 * k, p[2] + Math.sin(a) * 0.6], a + t), 'cone', [0, 0, 0], [1.1, 2.4 * k, 1.1], i % 2 ? '#ff8a2a' : '#ffd24a', { m: 'neon', a: 0.9 }); }
      for (i = 0; i < 9; i++) { var u = (t * 0.5 + i / 9) % 1; pen.part(frame([p[0] + Math.sin(i * 2 + t) * (0.5 + u), p[1] + 1 + u * 7, p[2] + Math.cos(i * 3 + t) * (0.5 + u)], 0), 'box', [0, 0, 0], [0.14, 0.14, 0.14], '#ffb040', { m: 'neon', a: 1 - u }); }
    } };
  });
  Rigs.register('ct_strongman', function (spec) {
    var p = spec.p, yaw = spec.yaw || 0;
    return { radius: 16, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 170 || !M()) return;
      pen.near = d < 80;
      // up it goes, he holds it... and it is a balloon: it lifts him
      var u = (t % 12) / 12, up = u < 0.2 ? smooth(u / 0.2) : (u < 0.86 ? 1 : 1 - smooth((u - 0.86) / 0.1)), fly = u > 0.42 && u < 0.84 ? bell((u - 0.42) / 0.42) * 3.4 : 0;
      var f = frame([p[0], p[1] + fly, p[2]], yaw), fr = person(pen, f, M().merge(M().idle(t, 1), { scale: 1.15, hat: 'headband', hatColour: RED, kit: [KIT.sash], sash: '#c8a050', la: -0.5 - up * 2.4, ra: -0.5 - up * 2.4, lx: 0.55, rx: 0.55, spread: 0.2, ll: fly > 0.1 ? Math.sin(t * 9) * 0.5 : 0, rl: fly > 0.1 ? -Math.sin(t * 9) * 0.5 : 0, t: t }));
      if (!fr) return;
      var h = mix(fr.hand.l.p, fr.hand.r.p, 0.5), g = frame(h, yaw);
      pen.part(g, 'cyl', [0, 0.1, 0.1], [0.26, 9.0, 0.26], '#8a9098', { rz: PI / 2, m: 'metal' });
      for (var e = -1; e <= 1; e += 2) { pen.part(g, 'sph', [e * 4.6, 0.1, 0.1], [3.4, 3.4, 3.4], INK); pen.part(g, 'box', [e * 4.6, 0.1, 1.82], [2.2, 1.0, 0.05], INK, { dec: 't~200~#2c1826~#fff0cf~2.20' }); }
    } };
  });
  /* Clown Alley's pie war.  It has been going on since a Tuesday. */
  Rigs.register('ct_piefight', function (spec, ctx) {
    var p = spec.p, A = spec.a, B = spec.b, splatAt = -10;
    return { radius: 60, draw: function (pen, t, ctx2) {
      var d = away(pen, p);
      if (d > 210 || !M()) return;
      pen.near = d < 80;
      for (var s = 0; s < 2; s++) for (var i = 0; i < 3; i++) {
        var me = (s ? B : A)[i], foe = (s ? A : B)[(i + Math.floor(t / 2.6 + s)) % 3], u = (t / 2.6 + i * 0.37 + s * 0.5) % 1, yaw = Math.atan2(foe[0] - me[0], foe[1] - me[1]);
        var k = u < 0.4 ? smooth(u / 0.4) : 1 - smooth((u - 0.4) / 0.14), duck = u > 0.66 ? bell((u - 0.66) / 0.34) : 0, ya = s ? p[1] : p[1];
        clownAt(pen, frame([p[0] + me[0], ya, p[2] + me[1]], yaw), t, i + s * 3, { ra: -1.0 - k * 1.9, la: -0.9, twist: -0.5 * k, ll: -duck * 0.9, rl: -duck * 0.9, lk: duck * 1.8, rk: duck * 1.8, bob: -duck * 0.75, hold: u < 0.44 ? HELD.pie : null });
        var v = (u - 0.44) / 0.42;
        if (v > 0 && v < 1) { var q = [p[0] + me[0] + (foe[0] - me[0]) * v * 1.1, p[1] + 4.6 + 9 * v * (1 - v) - v * 1.2, p[2] + me[1] + (foe[1] - me[1]) * v * 1.1]; var g = child(frame(q, yaw), [0, 0, 0], t * 9, 0, 0); pen.part(g, 'cyl', [0, 0, 0], [1.2, 0.24, 1.2], '#e8b860'); pen.part(g, 'sph', [0, 0.24, 0], [1.0, 0.6, 1.0], WHITE); }
        else if (v >= 1 && v < 1.5 && u > 0.86) for (var j = 0; j < 5; j++) { var w = (v - 1) * 2.2; pen.part(frame([p[0] + foe[0] + (hash(j + i) - 0.5) * 3 * (1 + w), p[1] + 2.6 - w * 2 + hash(j + 4) * 1.6, p[2] + foe[1] + (s ? 1.0 : -1.0)], 0), 'sph', [0, 0, 0], [0.9, 0.7, 0.5], WHITE, { a: clamp(1 - w, 0, 1) }); }
      }
      if (t - splatAt > 2.6 && ctx2.sound && heard(pen, p) < 60) { splatAt = t; ctx2.sound('rr_circus_splat', p, 0.6); }
    } };
  });
  Rigs.register('ct_bubbles', function (spec) {
    var p = spec.p, sd = spec.seed || 0;
    return { radius: 40, draw: function (pen, t) {
      if (away(pen, p) > 210) return;
      for (var i = 0; i < 7; i++) { var u = (t * 0.13 + i / 7 + sd * 0.13) % 1, r = 0.5 + hash(i + sd) * 1.1; pen.part(frame([p[0] + Math.sin(t * 0.8 + i * 2) * (0.6 + u * 2) + u * 5, p[1] + u * 15, p[2] + Math.cos(t * 0.6 + i) * (0.6 + u * 2)], 0), 'sph', [0, 0, 0], [r, r, r], ['#c8f4ff', '#ffd0ec', '#e0d0ff'][i % 3], { a: 0.5 * (1 - u * u), m: 'glass' }); }
    } };
  });
  // ---- the performers' field
  Rigs.register('ct_tumblers', function (spec) {
    var p = spec.p, i = spec.i, went = -100;
    return { radius: 30, event: function (kind, msg) { if (kind === 'spring' && msg.i === i) went = Rigs.clock(); }, draw: function (pen, t, ctx2) {
      var d = away(pen, p);
      if (d > 190 || !M()) return;
      pen.near = d < 80;
      var shy = nearest(ctx2, p).d < 7 || t - went < 2, u = (t % 1.9) / 1.9, n = Math.floor(t / 1.9) % 3, h = 11 * 4 * u * (1 - u);
      if (!shy) { var spin = n === 0 ? 0 : (n === 1 ? u * TAU : -u * TAU * 2), f = child(frame([p[0], p[1] + h + 2.7, p[2]], t * 0.3), [0, 0, 0], spin, n ? 0 : u * TAU, 0), tk = n ? bell(u) : 0;
        person(pen, child(f, [0, -2.7, 0], 0, 0, 0), { la: -2.9 + tk * 1.9, ra: -2.9 + tk * 1.9, lx: 0.4, rx: 0.4, ll: -tk * 1.5, rl: -tk * 1.5, lk: tk * 1.9, rk: tk * 1.9, spread: n ? 0 : bell(u) * 0.9, hat: 'headband', hatColour: PINK, kit: [KIT.sash], sash: TEAL, t: t }); }
      for (var k = 0; k < 2; k++) person(pen, frame([p[0] + (k ? 9 : -9), p[1] - 1.8, p[2] + 2], k ? -PI / 2 : PI / 2), M().merge(M().clap(t, k), { hat: 'headband', hatColour: k ? TEAL : GOLD, nod: -0.25 - h * 0.03, t: t }));
    } };
  });
  Rigs.register('ct_jugglers', function (spec) {
    var p = spec.p;
    return { radius: 20, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 170 || !M()) return;
      pen.near = d < 80;
      for (var s = -1; s <= 1; s += 2) person(pen, frame([p[0] + s * 5, p[1], p[2]], -s * PI / 2), M().merge(M().idle(t, s), { hat: s > 0 ? pillbox : 'bowler', hatColour: s > 0 ? TEAL : RED, aimL: [0.5, 1.3 + Math.sin(t * 6) * 0.35, 1.5], aimR: [-0.5, 1.3 - Math.sin(t * 6) * 0.35, 1.5], nod: -0.3, t: t }));
      // six clubs passed across, two apiece kept in the air
      for (var i = 0; i < 6; i++) { var u = (t * 0.75 + i / 6) % 1, dir = i % 2 ? 1 : -1, g = child(frame([p[0] + dir * (-3.6 + 7.2 * u), p[1] + 3.4 + 15 * u * (1 - u) * 1.1, p[2] + dir * 0.7], dir * PI / 2), [0, 0, 0], u * TAU * 2, 0, 0); pen.part(g, 'cyl', [0, 0.3, 0], [0.5, 1.1, 0.5], [RED, TEAL, GOLD][i % 3]); pen.part(g, 'cyl', [0, -0.5, 0], [0.2, 0.8, 0.2], WHITE); }
      for (i = 0; i < 6; i++) { u = (t * 1.1 + i / 3) % 1; var who = i < 3 ? -1 : 1, x = (u - 0.5) * 2.2; pen.part(frame([p[0] + who * 4.0, p[1] + 3.4 + 9 * u * (1 - u), p[2] + x], 0), 'sph', [0, 0, 0], [0.56, 0.56, 0.56], CARNIVAL[i]); }
    } };
  });
  Rigs.register('ct_stilts', function (spec) {
    var a = spec.p, b = spec.q, len = Math.hypot(b[0] - a[0], b[2] - a[2]);
    return { radius: 50, draw: function (pen, t) {
      for (var i = 0; i < 2; i++) {
        var u = (t * 2.4 / len + i * 0.5) % 2, go = u < 1, k = go ? u : 2 - u, at = mix(a, b, k), yaw = go ? facing(a, b) : facing(b, a), d = away(pen, at);
        if (d > 210 || !M()) continue;
        pen.near = d < 80;
        at = [at[0] + i * 3, at[1], at[2] + i * 5];
        var ph = t * 2.6 + i * 2, H = 6.4, f = frame(at, yaw), sw = Math.sin(ph) * 0.24;
        for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.55, H + 1.2, 0], s * sw, 0, 0), 'box', [0, -(H + 1.2) / 2, 0], [0.9, H + 1.2, 1.0], s > 0 ? RED : CREAM, { dec: 'ct_gores', dw: 1 });
        person(pen, child(f, [0, H - 1.0, 0], 0, 0, 0), M().merge({ hat: 'tophat', hatColour: i ? PLUM : RED, kit: [KIT.tail], coat: i ? PLUM : RED, la: -0.5 + sw, ra: -0.5 - sw, lx: 0.6, rx: 0.6, ll: -sw, rl: sw, hold: HELD.parasol, t: t }, null));
      }
    } };
  });

  // ---- the smallest tent in the world, and what it costs to get in
  Rigs.register('ct_tinytent', function (spec) {
    var p = spec.p;
    return { radius: 12, draw: function (pen, t) {
      if (away(pen, p) > 90) return;
      // its own little flags and bulbs, and its audience going in by the flap
      for (var i = 0; i < 8; i++) { var a = i * TAU / 8, on = (i + Math.floor(t * 4)) % 2; pen.part(frame([p[0] + Math.cos(a) * 1.36, p[1] + 1.66, p[2] + Math.sin(a) * 1.36], 0), 'box', [0, 0, 0], [0.12, 0.12, 0.12], on ? BULB : '#a8823a', on ? { m: 'neon' } : null); }
      for (i = 0; i < 9; i++) { var u = (t * 0.11 + i / 9) % 1, f = frame([p[0] + 5.2 - u * 4.0, p[1] + 0.14 + Math.abs(Math.sin(t * 9 + i)) * 0.05, p[2] + Math.sin(u * 7) * 0.4], -PI / 2); pen.part(f, 'box', [0, 0.07, 0], [0.14, 0.2, 0.12], BRIGHT[i % 8]); pen.part(f, 'box', [0, 0.23, 0], [0.11, 0.11, 0.11], '#e8d9b8'); if (i % 3 === 0) pen.part(f, 'box', [0, 0.34, 0], [0.1, 0.12, 0.1], INK); }
      pen.part(frame([p[0] + 1.24, p[1] + 0.5, p[2]], 0), 'box', [0, 0, 0], [0.08, 0.5, 0.4], INK);
    } };
  });
  Rigs.register('ct_ringhorses', function (spec, ctx) {
    if (!F) return null;
    var p = spec.p, R = spec.r || 10.6, n = spec.n || 3, COAT = ['#f2eee6', '#d8d2c8', '#f2eee6'], out = [];
    for (var i = 0; i < n; i++) { var A = F.quad('horse', 21 + i * 7, { coat: COAT[i % 3], scale: 0.96 }); A.dec = i === 1 ? 'fa_dapple' : 'fa_hair'; A.mane = '#ffffff'; A.points = false; A.socks = null; out.push({ A: A, S: F.state([p[0] + R, p[1], p[2]], 0, 21 + i) }); }
    return { radius: 30, blocks: true, update: function (dt, t) {
      out.forEach(function (h, i) { var a = t * 0.86 + i * TAU / n; F.drive(h.A, h.S, [p[0] + Math.cos(a) * R, p[1], p[2] - Math.sin(a) * R], dt, t, {}); });
    }, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 230) return;
      out.forEach(function (h, i) {
        var S = h.S, D = h.A.D; F.draw(pen, h.A, S, t, F.lod(pen, S.pos));
        // plumes, a saddlecloth; and standing on the first of them, a rider
        var B = child(frame([S.pos[0], S.pos[1], S.pos[2]], S.yaw, h.A.k), [0, D.bodyY + S.bob, 0], S.pitch, 0, S.roll);
        pen.part(B, 'box', [0, 1.12, -0.1], [2.5, 0.3, 2.6], [RED, TEAL, PLUM][i]); pen.part(B, 'box', [1.22, 0.4, -0.1], [0.1, 1.4, 2.4], GOLD); pen.part(B, 'box', [-1.22, 0.4, -0.1], [0.1, 1.4, 2.4], GOLD);
        var hd = child(B, [0, 2.9, 3.7], 0.3 + Math.sin(t * 7 + i) * 0.1, 0, 0); pen.part(hd, 'box', [0, 0.9, -0.3], [0.4, 1.5, 0.5], [PINK, GOLD, SKYBLUE][i]); pen.part(hd, 'box', [0, 1.7, -0.6], [0.5, 0.5, 0.8], [PINK, GOLD, SKYBLUE][i]);
        if (i || !M()) return;
        var was = pen.blocks; pen.blocks = false; pen.near = d < 80;
        var k = (t * 0.11) % 1, one = k > 0.5 ? 1 : 0;
        person(pen, child(frame(point(B, [0, 1.3, -0.3]), S.yaw), [0, Math.abs(Math.sin(S.phase * TAU)) * 0.14, 0], -0.1, 0, 0), M().merge({ hat: plume, hatColour: PINK, kit: [KIT.sash, KIT.cape], sash: GOLD, cape: PINK, la: -1.5, ra: -1.5, lx: 1.15, rx: 1.15, lean: one * 0.9, ll: one * 1.3, rl: 0, nod: -one * 0.7, t: t }, null));
        pen.blocks = was;
      });
      if (M()) { pen.near = d < 80; var g = -t * 0.86 - PI / 2; pen.blocks = false; person(pen, frame([p[0], p[1] + 1.8, p[2]], t * 0.86 + PI / 2), M().merge(M().idle(t, 4), { hat: 'tophat', hatColour: INK, kit: [KIT.tail], coat: RED, ra: -1.5 + Math.sin(t * 2) * 0.3, hold: HELD.cane, la: -0.4, t: t })); pen.blocks = true; }
    } };
  });
  /* Out along the high wire with a pole, and a poodle behind who does not
     need one. */
  Rigs.register('ct_wirewalker', function (spec) {
    var p = spec.p, H = spec.half || 33;
    return { radius: H + 10, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 260 || !M()) return;
      pen.near = d < 90;
      var T = 46, u = (t % T) / T, go = u < 0.5, k = go ? u * 2 : 2 - u * 2, z = -H + 2 * H * k, yaw = go ? 0 : PI, wob = Math.sin(t * 1.7) * 0.14 + Math.sin(t * 0.9) * 0.1, near = bell((k - 0.35) / 0.2);
      var f = child(frame([p[0], p[1] + 0.02, p[2] + z], yaw), [0, 0, 0], 0, 0, wob * (1 + near));
      var fr = person(pen, f, M().merge(M().walk(t * 2.2, 0.28), { hat: 'bowler', hatColour: INK, kit: [KIT.sash], sash: RED, aimL: [1.1, 0.7, 1.4], aimR: [-1.1, 0.7, 1.4], lx: 0, rx: 0, t: t }));
      if (fr) { var c = mix(fr.hand.l.p, fr.hand.r.p, 0.5), g = child(frame(c, yaw), [0, 0, 0.1], 0, 0, -wob * 2.2); pen.part(g, 'cyl', [0, 0, 0], [0.18, 15, 0.18], CREAM, { rz: PI / 2 }); pen.part(g, 'cyl', [7.4, 0, 0], [0.3, 0.9, 0.3], RED, { rz: PI / 2 }); pen.part(g, 'cyl', [-7.4, 0, 0], [0.3, 0.9, 0.3], RED, { rz: PI / 2 }); }
      poodle(pen, frame([p[0], p[1] + 0.02, p[2] + z - (go ? 6 : -6)], yaw), t, t * 7, WHITE, 2);
    } };
  });
  Rigs.register('ct_unicycles', function (spec) {
    var p = spec.p, W = (spec.w || 20) / 2, D = (spec.d || 7);
    return { radius: 30, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 190 || !M()) return;
      pen.near = d < 80;
      for (var i = 0; i < 3; i++) {
        var a = t * 0.62 + i * TAU / 3, x = Math.sin(a) * W, z = Math.sin(a * 2) * D, yaw = Math.atan2(Math.cos(a) * W, Math.cos(a * 2) * 2 * D), f = child(frame([p[0] + x, p[1], p[2] + z], yaw), [0, 0, 0], 0.07, 0, -Math.cos(a * 2) * 0.12);
        pen.part(f, 'cyl', [0, 1.5, 0], [3.0, 0.3, 3.0], INK, { rz: PI / 2 }); for (var e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * 0.17, 1.5, 0], [0.05, 2.7, 2.7], '#ffffff', { dec: 'ct_wheel', a: -1, ry: e * PI / 2 });
        pen.part(f, 'box', [0, 3.1, 0], [0.3, 1.9, 0.3], GOLD); pen.part(f, 'box', [0, 4.1, -0.1], [0.9, 0.3, 1.3], RED);
        var ped = t * 5.4 + i;
        clownAt(pen, child(f, [0, 2.9, 0], 0, 0, 0), t, i + 1, { sit: 'astride', seat: 1.0, la: -1.3 + Math.sin(t * 3) * 0.3, ra: -1.3 - Math.sin(t * 3) * 0.3, lx: 1.1, rx: 1.1, ll: 0.5 + Math.sin(ped) * 0.35, rl: 0.5 - Math.sin(ped) * 0.35, lk: -0.3, rk: -0.3 });
      }
    } };
  });
  /* Every so often the whole company practises its parade: out of the barn,
     across the yard and in at the performers' door. */
  Rigs.register('ct_parade', function (spec, ctx) {
    var p = spec.p, camel = null;
    return { radius: 110, draw: function (pen, t) {
      var d = away(pen, p), T = 70, u = (t % T) / T;
      if (d > 260 || u > 0.62 || !M()) return;
      var head = 74 - u / 0.62 * 200;
      function at(back, off) { return [p[0] + head + back, p[1], p[2] - 11 + (off || 0)]; }
      function on(q) { return q[0] < p[0] + 72 && q[0] > p[0] - 108; }
      function ground(q) { var x = q[0] - p[0]; return [q[0], p[1] + clamp((x + 20) / 60, -1, 0) * 1.4 + clamp(x / 60, 0, 1) * 0.6, q[2]]; }
      pen.near = d < 90;
      var q = ground(at(0)), i;
      if (on(q)) person(pen, frame(q, -PI / 2), M().merge(M().walk(t * 5, 0.5), { hat: plume, hatColour: RED, kit: [KIT.sash], sash: GOLD, ra: -2.6 + Math.sin(t * 5) * 0.4, hold: HELD.cane, t: t }));
      for (i = 0; i < 6; i++) { q = ground(at(7 + Math.floor(i / 2) * 4.6, (i % 2) * 4.4 - 2.2)); if (on(q)) person(pen, frame(q, -PI / 2), M().merge(M().walk(t * 5 + i, 0.5), { hat: 'peaked', hatColour: TEAL, band: GOLD, kit: [KIT.sash], sash: RED, aimL: [0.4, 1.9, 1.4], aimR: [-0.4, 2.0, 1.4], hold: function (pn, h) { pn.part(h, 'cone', [0.3, 0.3, 1.2], [1.0, 1.1, 1.0], GOLD, { m: 'metal', rx: -PI / 2 }); }, t: t })); }
      for (i = 0; i < 3; i++) { q = ground(at(24 + i * 5, Math.sin(t * 2 + i) * 1.4)); if (on(q)) clownAt(pen, child(frame(q, -PI / 2), [0, Math.abs(Math.sin(t * 6 + i)) * 0.9, 0], 0, 0, (i === 1 ? t * 3 : 0)), t, i, M().merge(M().run(t * 6 + i, 0.6), { la: -2.4, ra: -2.4 })); }
      for (i = 0; i < 3; i++) { q = ground(at(42 + i * 4.4, (i % 2) * 2)); if (on(q)) poodle(pen, frame(q, -PI / 2), t, t * 8 + i, [WHITE, '#ffb8d0', '#d8c8ff'][i], i); }
      q = ground(at(60));
      if (on(q)) { var f = frame(q, -PI / 2); pen.part(f, 'box', [0, 2.4, 0], [4.2, 2.6, 8.0], GOLD, { dec: 'ct_gilt' }); pen.part(f, 'box', [0, 4.0, 0], [4.6, 0.5, 8.4], RED); for (i = 0; i < 4; i++) pen.part(f, 'cyl', [(i % 2 ? 1 : -1) * 2.3, 1.1, (i < 2 ? 1 : -1) * 2.6], [2.2, 0.4, 2.2], RED_DARK, { rz: PI / 2 }); pen.part(f, 'cyl', [0, 5.6, 0], [3.0, 2.8, 3.0], CREAM, { dec: 'ct_gores', dw: 1 }); person(pen, child(f, [0, 7.0, 0], 0, 0, 0), M().merge(M().wave(t, -1), { hat: 'tophat', hatColour: RED, kit: [KIT.cape], cape: PLUM, t: t })); }
    } };
  });

  // ================================================================ the barn
  Rigs.register('ct_blizzard', function (spec) {
    var p = spec.p, hx = spec.half[0], hz = spec.half[1], H = spec.h || 18;
    return { radius: 50, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 120) return;
      var n = d < 60 ? 150 : 70;
      for (var i = 0; i < n; i++) { var sp = 2.0 + hash(i) * 1.6, u = (t * sp / H + hash(i + 50)) % 1, x = ((hash(i + 20) * 2 - 1) * hx + Math.sin(t * 0.7 + i) * 1.6), z = ((hash(i + 30) * 2 - 1) * hz + Math.cos(t * 0.5 + i * 2) * 1.6); pen.part(frame([p[0] + clamp(x, -hx, hx), p[1] + H * (1 - u), p[2] + clamp(z, -hz, hz)], i + t), 'box', [0, 0, 0], [0.26, 0.26, 0.26], WHITE, { m: 'neon', a: 0.95 }); }
      // the machine that makes it, up in the beams, and who is turning the handle
      var q = [p[0] + 12, p[1] + H - 2.6, p[2]], f = frame(q, 0); pen.part(f, 'box', [0, 0, 0], [5, 3.2, 4], TEAL); pen.part(f, 'cone', [-3.2, 0, 0], [3, 2.6, 3], GOLD, { rz: -PI / 2 }); pen.part(child(f, [0, 0, 2.2], 0, 0, t * 3), 'box', [0, 0.7, 0], [0.24, 1.6, 0.24], INK);
      for (i = -1; i <= 1; i += 2) pen.rod(point(f, [i * 2, 1.5, 0]), point(f, [i * 2, 3.4, 0]), 0.16, INK);
    } };
  });
  Rigs.register('ct_skaters', function (spec) {
    var p = spec.p, A = spec.a || 9, B = spec.b || 4.6;
    return { radius: 20, draw: function (pen, t) {
      var d = away(pen, p);
      if (d > 120 || !M()) return;
      pen.near = d < 70;
      for (var i = 0; i < 4; i++) { var a = t * 0.8 + i * TAU / 4, x = Math.cos(a) * A, z = Math.sin(a) * B, yaw = Math.atan2(-Math.sin(a) * A, Math.cos(a) * B), ph = t * 2.6 + i; person(pen, child(frame([p[0] + x, p[1], p[2] + z], yaw), [0, 0, 0], 0.1, 0, -0.16), { hat: 'beanie', hatColour: BRIGHT[i * 2], kit: [{ k: 'scarf', c: BRIGHT[i * 2 + 1] }], ll: Math.max(0, Math.sin(ph)) * 0.7, rl: Math.max(0, -Math.sin(ph)) * 0.7, lx: 0.5, rx: 0.5, la: 0.4, ra: 0.4, lean: 0.2, scale: i === 2 ? 0.78 : 1, t: t }); }
    } };
  });

  // ============================================================= under the ring
  Rigs.register('ct_understage', function (spec) {
    var C = spec.p, top = spec.ceil || 13.5;
    function gear(pen, p, r, a, c, yaw) {
      var f = child(frame(p, yaw || 0), [0, 0, 0], 0, 0, a), n = Math.round(r * 3.2);
      pen.part(f, 'cyl', [0, 0, 0], [r * 1.9, 0.7, r * 1.9], c, { rx: PI / 2 }); pen.part(f, 'cyl', [0, 0, 0.1], [r * 0.6, 0.9, r * 0.6], GOLD, { rx: PI / 2, m: 'metal' });
      for (var i = 0; i < n; i++) { var b = i * TAU / n; pen.part(f, 'box', [Math.cos(b) * r, Math.sin(b) * r, 0], [0.7, 0.55, 0.66], c, { rz: b }); }
      for (i = 0; i < 4; i++) pen.part(f, 'box', [0, 0, 0.2], [r * 1.7, 0.4, 0.5], shadeOf(c, -0.2), { rz: i * PI / 4 });
    }
    return { radius: 130, draw: function (pen, t) {
      var e = pen.eye || C;
      if (e[1] > top + 1 || Math.abs(e[0] - C[0]) > 150 || Math.abs(e[2] - C[2]) > 90) return;
      var y = C[1], i;
      // the stage machinery between the traps
      var w = t * 0.5; gear(pen, [C[0] - 3.4, y + 5.4, C[2] - 12.6], 3.4, w, '#a8683a'); gear(pen, [C[0] + 2.9, y + 7.6, C[2] - 12.6], 2.7, -w * 3.4 / 2.7 + 0.2, TEAL_DARK); gear(pen, [C[0] + 2.2, y + 2.7, C[2] - 12.6], 2.1, -w * 3.4 / 2.1, RED_DARK);
      var D = frame([C[0], y, C[2]], t * 0.35); pen.part(D, 'cyl', [0, 1.9, 0], [2.6, 3.8, 2.6], '#8a5a3a'); pen.part(D, 'cyl', [0, 4.0, 0], [3.4, 0.6, 3.4], GOLD);
      for (i = 0; i < 4; i++) pen.part(child(D, [0, 2.9, 0], 0, i * PI / 2, 0), 'box', [0, 0, 3.0], [0.4, 0.4, 5.2], '#c89a5a');
      pen.rod([C[0], y + 4.2, C[2]], [C[0], top, C[2]], 0.3, '#c8a878');
      if (M()) { pen.near = true; for (i = 0; i < 2; i++) { var a = t * 0.35 + i * PI, q = [C[0] + Math.sin(a) * 4.6, y, C[2] + Math.cos(a) * 4.6]; person(pen, frame(q, a + PI / 2), M().merge(M().walk(t * 1.6 + i, 0.4), { hat: 'cap', hatColour: i ? RED : TEAL, aimL: [0.5, 0.9, 1.6], aimR: [-0.5, 0.9, 1.6], lean: 0.3, t: t })); } }
      // the Tunnel of Love: paper hearts and stars on their threads over the water, a moon that winks
      for (i = 0; i < 26; i++) {
        var x = C[0] - 100 + i * 8, z = C[2] + 17.4 + (i * 5 % 11), drop = 2.0 + (i % 3) * 1.3, sw = Math.sin(t * 0.9 + i) * 0.18;
        if (Math.abs(x - e[0]) > 90) continue;
        var f = child(frame([x, top, z], 0), [0, 0, 0], 0, 0, sw); pen.part(f, 'box', [0, -drop / 2, 0], [0.05, drop, 0.05], CREAM);
        for (var s = 0; s < 2; s++) pen.part(child(f, [0, -drop - 0.8, 0], 0, t * 0.7 + i + s * PI, 0), 'box', [0, 0, 0.03], [1.7, 1.7, 0.03], '#ffffff', { dec: i % 3 ? 'ct_heart' : 'ct_ringstar', a: -1 });
      }
      var mw = Math.sin(t * 0.6) > 0.8, mx = C[0] - 78, mf = frame([mx, y + 7.6, C[2] + 43.3], PI);
      pen.part(mf, 'cyl', [0, 0, 0], [6.4, 0.5, 6.4], '#ffe9a0', { rx: PI / 2, m: 'neon' }); pen.part(mf, 'box', [-1.2, 0.8, 0.3], [0.8, mw ? 0.2 : 1.0, 0.1], INK); pen.part(mf, 'box', [1.2, 0.8, 0.3], [0.8, 1.0, 0.1], INK); pen.part(mf, 'box', [0, -1.3, 0.3], [2.4, 0.4, 0.1], RED, { rz: mw ? 0.14 : 0 }); pen.part(mf, 'sph', [0, -0.1, 0.5], [0.9, 0.9, 0.7], '#ffd46a');
      for (i = 0; i < 9; i++) pen.part(frame([mx - 11 + i * 2.8, y + 5 + hash(i) * 6, C[2] + 43.4], t * 0.5 + i), 'box', [0, 0, 0], [0.5, 0.5, 0.1], i % 2 ? WHITE : GOLD, { m: 'neon', rz: PI / 4 });
      // Cupid, on a wire, missing
      var cx = C[0] - 24 + Math.sin(t * 0.4) * 9, cf = child(frame([cx, y + 7.6 + Math.sin(t * 1.4) * 0.4, C[2] + 39], PI * 0.86), [0, 0, 0], 0.25, 0, Math.sin(t) * 0.1);
      pen.part(cf, 'box', [0, 0, 0], [1.3, 1.7, 1.0], '#f0b8a0'); pen.part(cf, 'box', [0, 1.6, 0.1], [1.4, 1.3, 1.3], '#f0b8a0'); pen.part(cf, 'box', [0, 2.3, -0.1], [1.5, 0.5, 1.4], GOLD); pen.part(cf, 'box', [0, -0.9, 0], [1.4, 0.7, 1.1], WHITE); pen.part(cf, 'box', [-0.4, -1.6, 0.2], [0.5, 1.0, 0.5], '#f0b8a0', { rx: -0.5 }); pen.part(cf, 'box', [0.4, -1.6, -0.1], [0.5, 1.0, 0.5], '#f0b8a0', { rx: 0.3 });
      for (s = -1; s <= 1; s += 2) pen.part(child(cf, [s * 0.5, 0.6, -0.6], 0, s * (0.5 + Math.sin(t * 9) * 0.5), 0), 'box', [s * 0.9, 0.3, 0], [1.8, 1.3, 0.12], WHITE);
      pen.part(cf, 'torus', [0.2, 0.6, 1.5], [2.6, 0.2, 2.6], GOLD, { rz: PI / 2 }); pen.part(cf, 'box', [0.2, 0.6, 1.2 + bell((t * 0.5) % 1) * 0.9], [0.1, 0.1, 2.0], RED);
      var ar = (t * 0.5) % 1; if (ar > 0.55) { var av = (ar - 0.55) / 0.45, aq = point(cf, [0.2, 0.6, 2 + av * 20]); pen.part(frame([aq[0], aq[1] - av * av * 5, aq[2]], cf ? PI * 0.86 : 0), 'box', [0, 0, 0], [0.16, 0.16, 1.6], RED); pen.part(frame([aq[0], aq[1] - av * av * 5, aq[2]], t * 6), 'box', [0, 0, 0], [1.0, 1.0, 0.05], '#ffffff', { dec: 'ct_heart', a: -1 }); }
    } };
  });
  /* The swan boats: in at one court and out at the other, right through the
     hill, a couple in most of them, one clown alone. */
  Rigs.register('ct_swans', function (spec) {
    var C = spec.p, H = (spec.half || 131) - 5, r = 3.7, L = 4 * H + TAU * r, n = 8;
    function where(d) {
      d = ((d % L) + L) % L;
      if (d < 2 * H) return [C[0] - H + d, C[2] + r, PI / 2];
      d -= 2 * H;
      if (d < PI * r) { var a = d / r; return [C[0] + H + Math.sin(a) * r, C[2] + Math.cos(a) * r, PI / 2 + a]; }
      d -= PI * r;
      if (d < 2 * H) return [C[0] + H - d, C[2] - r, -PI / 2];
      a = (d - 2 * H) / r; return [C[0] - H - Math.sin(a) * r, C[2] - Math.cos(a) * r, -PI / 2 + a];
    }
    return { radius: H + 30, draw: function (pen, t) {
      for (var i = 0; i < n; i++) {
        var w = where(t * 4.4 + i * L / n), p = [w[0], C[1] + Math.sin(t * 1.6 + i) * 0.06, w[1]], d = away(pen, p);
        if (d > 150) continue;
        var f = child(frame(p, w[2]), [0, 0, 0], 0, 0, Math.sin(t * 1.2 + i) * 0.03), c = i % 4 === 3 ? '#ffd0e0' : WHITE, s;
        pen.part(f, 'box', [0, 0.5, 0], [3.6, 1.0, 6.4], c); pen.part(f, 'box', [0, 0.4, 3.6], [2.4, 0.9, 1.2], c); pen.part(f, 'box', [0, 1.1, -3.4], [2.4, 1.6, 0.9], c, { rx: -0.3 });
        for (s = -1; s <= 1; s += 2) { pen.part(child(f, [s * 1.9, 1.0, -0.4], 0, 0, -s * (0.12 + 0.05 * Math.sin(t * 2 + i))), 'box', [0, 0.5, 0], [0.34, 1.9, 4.4], c); pen.part(f, 'box', [s * 2.06, 1.0, -1.9], [0.3, 1.1, 2.0], shadeOf(c, -0.06)); }
        pen.part(child(f, [0, 0.9, 3.5], 0.35, 0, 0), 'box', [0, 1.5, 0], [0.9, 3.2, 0.9], c); var hd = child(f, [0, 4.1, 3.9], Math.sin(t * 0.8 + i) * 0.1, 0, 0);
        pen.part(hd, 'box', [0, 0, 0.2], [1.0, 1.0, 1.5], c); pen.part(hd, 'box', [0, -0.1, 1.2], [0.6, 0.4, 0.8], '#ff9a3a'); for (s = -1; s <= 1; s += 2) pen.part(hd, 'box', [s * 0.52, 0.16, 0.4], [0.05, 0.24, 0.24], INK); pen.part(hd, 'box', [0, 0.62, 0], [0.9, 0.3, 0.9], GOLD, { m: 'metal' });
        pen.part(f, 'box', [0, 1.1, -0.7], [3.2, 0.4, 1.5], RED); pen.part(f, 'box', [0, 2.0, -1.6], [3.2, 1.7, 0.4], RED);
        if (M() && d < 110) {
          pen.near = d < 55;
          if (i === 2) clownAt(pen, child(f, [0, 0.5, -0.6], 0, 0, 0), t, 3, { sit: 'chair', seat: 0.9, aimL: [0.3, 2.4, 1.0], aimR: [-0.3, 2.4, 1.0], nod: 0.2, hold: HELD.floss });
          else for (s = -1; s <= 1; s += 2) person(pen, child(f, [s * 0.95, 0.5, -0.6], 0, -s * 0.25, 0), M().merge(M().idle(t, i * 2 + s), hatFor(i * 2 + s + 9), { sit: 'chair', seat: 0.9, bob: 0, tilt: s * 0.2, la: s > 0 ? -0.5 : -1.1, ra: s > 0 ? -1.1 : -0.5, scale: 0.9, t: t }));
        }
        for (s = 0; s < 3; s++) { var u = (t * 0.7 + s / 3) % 1; pen.part(f, 'box', [0, -0.02, -3.6 - u * 4.6], [2.2 + u * 2.6, 0.05, 0.5], WHITE, { a: 0.5 * (1 - u) }); }
      }
    } };
  });

  // ============================================================ beyond it all
  /* The long train, always just leaving: over the viaduct with the other
     half of the circus aboard. */
  Rigs.register('ct_longtrain', function (spec) {
    var p = spec.p, H = spec.half || 640;
    return { radius: 1200, draw: function (pen, t) {
      var n = 17, GAP = 24, run = 2 * H + n * GAP, x0 = p[0] - H + ((t * 21) % (run * 1.25));
      for (var i = 0; i < n; i++) {
        var x = x0 - i * GAP;
        if (x < p[0] - H || x > p[0] + H) continue;
        var f = frame([x, p[1], p[2]], PI / 2);
        if (i === 0) {
          pen.part(f, 'cyl', [0, 6.0, 2], [7, 14, 7], TEAL_DARK, { rx: PI / 2 }); pen.part(f, 'box', [0, 7.4, -7], [8, 10, 7], RED); pen.part(f, 'box', [0, 13, -7], [9, 1.2, 8], INK); pen.part(f, 'cyl', [0, 12, 6], [2.4, 6, 2.4], GOLD); pen.part(f, 'box', [0, 2, 9], [7, 2, 3], GOLD);
          for (var k = 0; k < 9; k++) { var u = (t * 0.32 + k / 9) % 1; pen.part(frame([x - u * 70, p[1] + 16 + u * 22, p[2] + Math.sin(k * 3) * 3], 0), 'sph', [0, 0, 0], [6 + u * 22, 5 + u * 16, 6 + u * 22], '#ffe4f0', { a: 0.6 * (1 - u) }); }
        } else {
          var c = CARNIVAL[i % 6]; pen.part(f, 'box', [0, 6, 0], [8, 9, 21], c); pen.part(f, 'box', [0, 11, 0], [8.8, 1.2, 22], CREAM); pen.part(f, 'box', [0, 6.6, 0], [8.3, 3, 15], '#ffe9a0', { m: 'neon' });
          if (i % 5 === 3) { pen.part(f, 'box', [0, 18, 2], [1.6, 13, 1.6], '#e8c088'); pen.part(f, 'box', [0, 25, 3.4], [2, 2, 4], '#e8c088'); }
        }
        pen.part(f, 'box', [0, 1, 0], [6, 2, 19], INK);
      }
    } };
  });
  Rigs.register('ct_doves', function (spec, ctx) {
    return F ? F.Flock(spec, ctx, { kind: 'pigeon', mode: 'soar', n: spec.n || 9, centre: spec.p, r: spec.r || 100, alt: 10 }) : null;
  });

  // ============================================================ Marguerite
  /* The elephant, as the Game View draws her (RailTwists.elephant: the rules
     are app/game/worlds/area_rules/rail_rivals/circus.py).  The server says
     what she is up to and where she was a moment ago -- on the ring's circle
     or so far along a line, and how fast -- and she walks on from there by
     herself; at a cart she goes by the cart as it is drawn.  She is Fauna's
     elephant in her circus things: a velvet cloth with a gold edge (plum
     when she is nobody's, a company's colour while she works for it), a
     jewelled cap with a plume, and a collar to pull by. */
  function costume(pen, A, S, t, cloth, trim, near) {
    var D = A.D, B = child(frame([S.pos[0], S.pos[1] + (S.hop || 0), S.pos[2]], S.yaw, A.k), [0, D.bodyY + S.bob, 0], S.pitch, 0, S.roll), e;
    function b(f, at, size, c, o) { pen.part(f, 'box', at, size, c, o); }
    b(B, [0, 2.36, -0.3], [4.9, 0.34, 4.8], cloth); b(B, [0, 2.52, -0.3], [3.2, 0.24, 3.4], trim);
    for (e = -1; e <= 1; e += 2) {
      var sway = Math.sin(S.phase * TAU * 2 + e) * 0.04 * Math.min(1, S.speed);
      var H = child(B, [e * 2.44, 2.4, -0.3], 0, 0, e * (0.03 + Math.abs(sway)));
      b(H, [0, -1.7, 0], [0.16, 3.4, 4.8], cloth); b(H, [0, -3.4, 0], [0.2, 0.36, 5.0], trim);
      if (near) { b(H, [e * 0.1, -1.6, 0], [2.6, 2.6, 0.04], '#ffffff', { dec: 'ct_ringstar', a: -1, ry: e * PI / 2 }); for (var k = 0; k < 6; k++) b(H, [0, -3.75, -2.1 + k * 0.84], [0.16, 0.4, 0.3], trim); }
    }
    b(B, [0, -0.1, 2.72], [4.9, 0.9, 0.3], '#8a3a24'); b(B, [0, -0.1, 2.9], [1.1, 1.1, 0.12], trim, { m: 'metal' });
    // the cap: on her head, wherever that is
    var g = S.graze, tilt = D.neck.tilt + g * 0.95 - S.alert * 0.45 + (S.gait === 'walk' ? Math.cos(S.phase * 4 * PI) * 0.05 * clamp(S.speed, 0, 1) : 0) - S.lookPitch * 0.4;
    var N = child(B, D.neck.at, tilt, S.lookYaw * 0.55, 0), down = g * 0.95 + 0.25 - S.alert * 0.15 - S.lookPitch * 0.5, H2 = child(N, [0, D.neck.len, 0], down - tilt, S.lookYaw * 0.45, 0);
    b(H2, [0, 1.84, 0.1], [2.5, 0.26, 2.3], cloth); b(H2, [0, 1.16, 1.34], [2.3, 1.3, 0.16], cloth); b(H2, [0, 0.46, 1.36], [2.5, 0.2, 0.18], trim); b(H2, [0, 1.86, 1.32], [2.6, 0.24, 0.24], trim);
    b(H2, [0, 1.16, 1.45], [0.6, 0.6, 0.12], PINK, { m: 'neon', rz: PI / 4 });
    if (near) for (e = -1; e <= 1; e += 2) b(H2, [e * 0.75, 1.1, 1.44], [0.3, 0.3, 0.1], '#8fe8ff', { m: 'neon', rz: PI / 4 });
    for (e = -1; e <= 1; e++) { var P = child(H2, [e * 0.42, 1.95, 0.5], -0.3 - Math.min(0.9, S.speed * 0.035) + Math.sin(t * 2.3 + e) * 0.08, 0, -e * 0.3); b(P, [0, 0.9, 0], [0.5, 1.8, 0.2], e ? PINK : WHITE); b(P, [0, 1.8, -0.2], [0.62, 0.5, 0.5], e ? WHITE : PINK, { rx: -0.5 }); }
    return { body: B, head: H2 };
  }
  /* A clockwork mouse: tin, two round ears cut square, a pink nose, a tail
     and a big key going round in its back. */
  function tinMouse(pen, f, t, wound) {
    function b(at, size, c, o) { pen.part(f, 'box', at, size, c, o); }
    b([0, 0.55, 0], [1.1, 0.8, 1.9], '#8fa8c8', { m: 'metal' }); b([0, 0.95, -0.25], [0.86, 0.3, 1.1], '#a8c0dc', { m: 'metal' }); b([0, 0.5, 1.15], [0.7, 0.56, 0.6], '#8fa8c8', { m: 'metal' }); b([0, 0.5, 1.5], [0.26, 0.26, 0.2], PINK);
    for (var e = -1; e <= 1; e += 2) {
      b([e * 0.36, 1.15, 0.7], [0.5, 0.56, 0.12], '#a8c0dc', { m: 'metal' }); b([e * 0.36, 1.15, 0.77], [0.3, 0.34, 0.04], PINK); b([e * 0.24, 0.72, 1.42], [0.14, 0.16, 0.1], INK);
      b([e * 0.6, 0.24, 0.6], [0.14, 0.48, 0.48], INK, { rx: t * 9 * wound }); b([e * 0.6, 0.24, -0.6], [0.14, 0.48, 0.48], INK, { rx: t * 9 * wound });
    }
    var T2 = child(f, [0, 0.5, -0.95], 0.5, Math.sin(t * 8) * 0.4 * wound, 0); pen.part(T2, 'box', [0, 0, -0.6], [0.1, 0.1, 1.3], INK);
    var K = child(f, [0, 1.1, -0.3], 0, t * 5 * wound, 0); pen.part(K, 'box', [0, 0.35, 0], [0.14, 0.7, 0.14], GOLD, { m: 'metal' }); pen.part(K, 'box', [0.3, 0.9, 0], [0.5, 0.5, 0.14], GOLD, { m: 'metal' }); pen.part(K, 'box', [-0.3, 0.9, 0], [0.5, 0.5, 0.14], GOLD, { m: 'metal' });
  }
  function nutSack(pen, f, o) {
    pen.part(f, 'box', [0, 0, 0], [1.9, 2.1, 1.3], CREAM, { dec: 'ct_gores' }); pen.part(f, 'box', [0, 1.2, 0], [1.4, 0.4, 0.9], '#c89a5a');
    for (var k = 0; k < 4; k++) pen.part(f, 'box', [(k % 2 ? 1 : -1) * 0.34, 1.46 + (k > 1 ? 0.1 : 0), (k < 2 ? 1 : -1) * 0.2], [0.5, 0.3, 0.3], '#d8a860', { ry: k });
  }

  var Twists = global.RailTwists || (global.RailTwists = {});
  Twists.elephant = function (ctx) {
    var BARREL_R = 5.0, FEED_R = 9.5, MOUSE_R = 5.0, GUN_R = 4.6, RING = 13.5, PUSH_AT = 8.8, PULL_AT = 12.5;
    var barrels = [], mice = [], guns = [], springs = [], centre = [0, 0, 0], half = {};
    var el = null, heard0 = 0, rest = { mice: [], guns: [] };
    var A = null, S = null, raise = 0, rear = 0, tooted = -100, fedAt = -100, mouseAt = -100, mouse = null, stompAt = 0, nextToot = 0;
    var bursts = [], flyers = [], dust = [];

    function now() { return performance.now() / 1000; }
    function since() { return Math.min(3, now() - heard0); }
    function busy() { return !!(el && (el.m === 'going' || el.m === 'work')); }
    function mine() { return ctx.client.myTeam; }
    function ours() { return busy() && el.team === mine(); }
    function theirs() { return busy() && el.team !== mine(); }
    function left() { return busy() ? Math.max(0, el.left - (el.m === 'work' ? since() : 0)) : 0; }

    function load(map) {
      var mk = (map && map.markers) || {}, extra = mk.extra || {}, pts = mk.points || {}, lanes = ctx.lanes();
      barrels = (pts.peanuts || []).map(function (m) { return m.p; });
      mice = (pts.mouse || []).map(function (m) { return m.p; });
      guns = extra.cannons || []; springs = extra.springs || [];
      half = {};
      Object.keys(lanes).forEach(function (k) { half[k] = lanes[k].length / 2; });
      if (lanes.a) { var c = lanes.a.at(half.a); centre = [c[0], c[3], c[1]]; }
      el = null; S = null; bursts = []; flyers = []; dust = []; mouse = null;
      if (F) { A = F.quad('elephant', 12, { scale: 1.02, coat: '#9a96a4' }); A.muzzle = '#a8a2b0'; }
    }

    function apply(tw) {
      if (!tw || !tw.el) return;
      el = tw.el; heard0 = now();
      rest = { mice: tw.mice || [], guns: tw.guns || [], at: heard0 };
    }
    function resting(list, i) { return Math.max(0, ((rest[list] || [])[i] || 0) - (now() - (rest.at || 0))); }

    /* Where she ought to be this frame: {p, face, slope}. */
    function where() {
      if (!el) return null;
      var dt = since(), lanes = ctx.lanes(), v = el.v || 0, lane = lanes[el.on];
      if (!lane) {
        var a = el.a + v / RING * dt;
        return { p: [centre[0] + Math.sin(a) * RING, centre[1], centre[2] + Math.cos(a) * RING], face: a + (v < 0 ? -PI / 2 : PI / 2), slope: 0 };
      }
      var d = el.d + v * dt, c = el.team ? ctx.shown(el.team) : undefined, h = half[el.on];
      if (el.m === 'work' && c !== undefined) d = c + (el.how === 'push' ? -PUSH_AT : PULL_AT);
      else if (el.m === 'going' && c !== undefined && ((ctx.carts()[el.team] || {}).lane === el.on)) d = v < 0 ? Math.max(d, c + PULL_AT) : Math.min(d, c - PUSH_AT);
      else d = el.d < h ? Math.min(d, h - RING) : Math.max(d, h + RING);
      var at = lane.at(d), back = v < 0 && el.m !== 'work';
      return { p: [at[0], at[3] + 0.25, at[1]], face: at[2] + (back ? PI : 0), slope: back ? -at[4] : at[4] };
    }

    function sound(name, p, vol) {
      var c = ctx.client;
      if (c.audio && p) c.audio.play(name, { volume: (vol || 1) * (c.volumeAt ? c.volumeAt(p) : 1) });
    }
    function burst(p, kind) { bursts.push({ p: p, t: 0, kind: kind }); }

    function drawHer(pen, r, t, dt) {
      var w = where();
      if (!w || !A || !F) return;
      if (!S) { S = F.state(w.p, w.face, 12); S.at = w.p.slice(); }
      // (the server speaks once a second or so: she is eased on to where it says)
      var far = flat(S.at, w.p), k = far > 45 ? 1 : 1 - Math.exp(-dt * (el.m === 'work' ? 9 : 5));
      S.at = mix(S.at, w.p, k);
      var d = away(pen, S.at);
      if (d > 620) { S.pos = S.at.slice(); return; }
      var trick = (el.trick || 0) - since() > 0 && el.m === 'ring', spooked = el.m === 'spook', bolt = el.m === 'bolt', toot = t - tooted < 1.3;
      var feast = t - fedAt < 2.2;
      raise += ((trick || toot || bolt || spooked ? 1 : 0) - raise) * Math.min(1, dt * 5);
      rear += ((trick ? smooth((Math.sin(t * 1.1) + 0.4) / 0.8) : 0) - rear) * Math.min(1, dt * 4);
      S.extraPitch = -rear * 0.62 - w.slope * 0.9;
      F.drive(A, S, S.at, dt, t, { face: w.face, alert: bolt || spooked ? 1 : 0, graze: feast ? 0.8 : 0, look: null });
      S.trumpet = raise; S.rear = rear; S.hop = rear * 1.5 + (spooked ? Math.abs(Math.sin(t * 24)) * 0.12 : 0);
      if (el.m === 'work') { S.lookYaw *= 0.5; S.lookPitch = el.how === 'push' ? -0.3 : 0.1; }
      var lod = d < 90 ? 2 : (d < 260 ? 1 : 0);
      F.draw(pen, A, S, t, lod);
      var team = busy() ? el.team : '', cloth = team ? ctx.TEAM[team] : PLUM, parts = null;
      if (lod) parts = costume(pen, A, S, t, cloth, GOLD, lod === 2);
      // in front of a cart: the ropes from her collar back to it
      if (el.m === 'work' && el.how === 'pull' && parts) {
        var c = ctx.cartPos(team);
        if (c) for (var e = -1; e <= 1; e += 2) {
          var from = point(parts.body, [e * 2.5, -0.1, 2.2]), to = [c[0] + Math.sin(c[2]) * 4.0 + Math.cos(c[2]) * e * 1.3, c[3] + 2.2, c[1] + Math.cos(c[2]) * 4.0 - Math.sin(c[2]) * e * 1.3];
          pen.rod(from, point(parts.body, [e * 2.6, -0.5, -3.3]), 0.24, '#c8a878'); pen.rod(point(parts.body, [e * 2.6, -0.5, -3.3]), to, 0.24, '#c8a878');
        }
      }
      // the ground shakes a little when she hurries
      if (S.speed > 5 && t - stompAt > (bolt ? 0.26 : 0.42)) {
        stompAt = t;
        if (d < 120) sound('rr_circus_stomp', S.at, bolt ? 0.9 : 0.5);
        for (var i = 0; i < 2; i++) dust.push({ p: [S.at[0] + (Math.random() - 0.5) * 4, S.at[1] + 0.5, S.at[2] + (Math.random() - 0.5) * 4], t: 0, c: '#e8c8a0' });
      }
      if (el.m === 'work' && t > nextToot) { nextToot = t + 7 + Math.random() * 5; tooted = t; sound('fa_trumpet', S.at, 0.45); }
      if (trick && t > nextToot) { nextToot = t + 6; sound('fa_trumpet', S.at, 0.5); }
      // what somebody with a sack is looking for, and whose she is
      var top = S.at[1] + 15.5 + Math.sin(t * 2.4) * 0.5;
      if (ctx.me().carry === 'peanuts' && !bolt && !spooked) {
        var g = frame([S.at[0], top + 2, S.at[2]], t * 1.4);
        pen.part(g, 'cone', [0, -1.4, 0], [2.6, 2.6, 2.6], GOLD, { rx: PI, m: 'neon' }); nutSack(pen, child(g, [0, 1.4, 0], 0, 0, 0));
        pen.part(frame([S.at[0], S.at[1] + 0.2, S.at[2]], 0), 'cyl', [0, 0, 0], [FEED_R * 2, 0.08, FEED_R * 2], GOLD, { a: 0.2 + 0.12 * Math.sin(t * 4), m: 'neon' });
      }
      if (feast) for (i = 0; i < 4; i++) { var u = ((t - fedAt) * 0.8 + i * 0.25) % 1; pen.part(frame([S.at[0] + Math.sin(i * 2 + t) * 2, S.at[1] + 11 + u * 6, S.at[2] + Math.cos(i * 2 + t) * 2], t * 2 + i), 'box', [0, 0, 0], [1.5, 1.5, 0.05], '#ffffff', { dec: 'ct_heart', a: -1 }); }
      if (bolt || spooked) for (i = 0; i < 4; i++) { u = (t * 1.6 + i / 4) % 1; pen.part(frame([S.at[0] + Math.sin(i * 1.6) * (2 + u * 3), S.at[1] + 11 + u * 4 - u * u * 5, S.at[2] + Math.cos(i * 1.6) * (2 + u * 3)], i), 'box', [0, 0, 0], [0.5, 0.8, 0.5], '#a8e4ff', { a: 1 - u }); }
      if (ctx.client.settings.showNames && r.queueTag) {
        var status = el.m === 'ring' ? 'free: bring her peanuts' : el.m === 'home' ? 'strolling home: bring her peanuts' : bolt ? 'EEK! A MOUSE!' : spooked ? 'calming down' :
          (el.m === 'going' ? 'on her way to ' : el.how === 'push' ? 'pushing for ' : 'pulling for ') + ctx.arena.teamName(el.team) + (el.m === 'work' ? ' (' + Math.ceil(left()) + 's)' : '');
        r.queueTag('ctmarguerite', 'Marguerite', team ? ctx.TEAM_LIGHT[team] : '#ffd27a', status, [S.at[0], S.at[1] + 14.4, S.at[2]], 1.7);
      }
    }

    /* The mouse after her, until it runs down. */
    function drawMouse(pen, t) {
      if (!mouse || !S) return;
      var age = t - mouseAt, wound = age < 7 ? 1 : clamp(1 - (age - 7) / 2.5, 0, 1), behind = 8.5 + Math.sin(t * 3) * 1.2;
      if (age > 12) { mouse = null; return; }
      if (age < 7) { var to = [S.at[0] - Math.sin(S.yaw) * behind, S.at[1] + 0.1, S.at[2] - Math.cos(S.yaw) * behind]; mouse.yaw = facing(mouse.p, S.at); mouse.p = mix(mouse.p, to, 0.14); }
      if (away(pen, mouse.p) < 200) tinMouse(pen, frame([mouse.p[0], mouse.p[1] + Math.abs(Math.sin(t * 20)) * 0.12 * wound, mouse.p[2]], mouse.yaw + Math.sin(t * 9) * 0.3 * wound, 1.25), t, wound);
      if (age < 7 && t - mouse.said > 0.9) { mouse.said = t; sound('rr_circus_squeak', mouse.p, 0.6); }
    }

    function draw(renderer, time, dt) {
      if (!global.Rigs || !global.Rigs.Pen) return;
      var pen = new global.Rigs.Pen(renderer), me = ctx.client.local.pos, i, t = now();
      pen.eye = ctx.eye ? ctx.eye() : me;
      drawHer(pen, renderer, t, dt); drawMouse(pen, t);
      var carrying = ctx.me().carry;
      // the barrels: nuts heaped in them, a sack turning over the ones in reach
      barrels.forEach(function (p, k) {
        var d = away(pen, p);
        if (d > 150) return;
        for (var n = 0; n < (d < 60 ? 9 : 4); n++) pen.part(frame([p[0] + Math.cos(n * 2.4) * 0.9 * (n % 3) * 0.6, p[1] + 1.95 + (n % 3 === 0 ? 0.3 : 0.1), p[2] + Math.sin(n * 2.4) * 0.9 * (n % 3) * 0.6], n), 'box', [0, 0, 0], [0.9, 0.44, 0.44], n % 2 ? '#d8a860' : '#c89048');
        if (carrying || ctx.me().coal) return;
        nutSack(pen, frame([p[0], p[1] + 5.0 + Math.sin(t * 2 + k) * 0.35, p[2]], t * 0.9 + k, 0.9));
        if (d < 70) pen.part(frame([p[0], p[1] - 1.9, p[2]], 0), 'cyl', [0, 0, 0], [BARREL_R * 2, 0.06, BARREL_R * 2], GOLD, { a: 0.16 + 0.1 * Math.sin(t * 4), m: 'neon' });
      });
      // the mice on their stands, wound and waiting
      mice.forEach(function (p, k) {
        var d = away(pen, p), off = resting('mice', k);
        if (d > 130) return;
        var f = frame([p[0], p[1] + 0.9, p[2]], t * 0.5, 1.15);
        if (off <= 0) tinMouse(pen, f, t, theirs() ? 1 : 0.25);
        else pen.part(f, 'box', [0, 0.04, 0], [1.9 * (1 - off / 35), 0.08, 0.5], GOLD, { m: 'neon' });
        if (off <= 0 && theirs()) {
          pen.part(frame([p[0], p[1] - 2.05, p[2]], 0), 'cyl', [0, 0, 0], [MOUSE_R * 2, 0.06, MOUSE_R * 2], PINK, { a: 0.24 + 0.16 * Math.sin(t * 6), m: 'neon' });
          pen.part(frame([p[0], p[1] + 6 + Math.sin(t * 3) * 0.6, p[2]], t), 'cone', [0, 0, 0], [1.7, 1.9, 1.7], PINK, { rx: PI, m: 'neon' });
        }
      });
      // the cannons: where to climb in
      guns.forEach(function (g, k) {
        if (away(pen, g.p) > 70 || resting('guns', k) > 0) return;
        pen.part(frame([g.p[0], g.p[1] - 1.2, g.p[2]], 0), 'cyl', [0, 0, 0], [GUN_R * 2, 0.06, GUN_R * 2], '#ffc85a', { a: 0.18 + 0.1 * Math.sin(t * 4), m: 'neon' });
      });
      // somebody in the air: stars off their heels
      flyers = flyers.filter(function (fl) {
        var q = fl.id === ctx.client.myId ? ctx.client.local.pos : (ctx.client.players[fl.id] || {}).pos;
        if (!q || t - fl.at > 3.6) return false;
        if (t - fl.last > 0.04) { fl.last = t; bursts.push({ p: [q[0], q[1] + 1.5, q[2]], t: 0, kind: 'star', s: Math.random() }); }
        return true;
      });
      bursts = bursts.filter(function (b) {
        b.t += dt;
        var n, u, a2;
        if (b.kind === 'star') {
          if (b.t > 1.3) return false;
          pen.part(frame([b.p[0] + (b.s - 0.5) * 2, b.p[1] - b.t * 3, b.p[2]], b.t * 5 + b.s * 9), 'box', [0, 0, 0], [0.8 * (1.3 - b.t), 0.8 * (1.3 - b.t), 0.2], CARNIVAL[Math.floor(b.s * 7)], { m: 'neon', rz: b.t * 6 });
          return true;
        }
        u = b.t / 0.9;
        if (u >= 1) return false;
        for (n = 0; n < 12; n++) { a2 = n * TAU / 12; pen.part(frame([b.p[0] + Math.cos(a2) * (1.5 + u * 6), b.p[1] + 0.6 + u * 5 * (1 - u) * 2, b.p[2] + Math.sin(a2) * (1.5 + u * 6)], a2), 'box', [0, 0, 0], [0.7 * (1 - u) + 0.1, 0.7 * (1 - u) + 0.1, 0.2], n % 2 ? GOLD : (b.kind === 'net' ? WHITE : PINK), { m: 'neon', rz: u * 5 }); }
        pen.part(frame([b.p[0], b.p[1] + 0.2, b.p[2]], 0), 'cyl', [0, 0, 0], [3 + u * 10, 0.08, 3 + u * 10], WHITE, { a: 0.5 * (1 - u) });
        return true;
      });
      dust = dust.filter(function (q) { q.t += dt; if (q.t > 1.1) return false; var k2 = q.t / 1.1; pen.part(frame([q.p[0], q.p[1] + k2 * 2, q.p[2]], 0), 'sph', [0, 0, 0], [1 + k2 * 3, 0.8 + k2 * 2, 1 + k2 * 3], q.c, { a: 0.4 * (1 - k2) }); return true; });
    }

    function here(p) {
      var i, carrying = ctx.me().carry;
      if (carrying === 'peanuts') {
        if (S && el && flat(p, S.at) <= FEED_R && Math.abs(p[1] - S.at[1]) < 7) {
          if (el.m === 'bolt' || el.m === 'spook') return { k: 'x', text: 'She will not look at a peanut until she has calmed down' };
          if (ours() && left() > 28) return { k: 'x', text: 'Her trunk is full: she is working for you' };
          return { k: 'feed', text: theirs() ? 'Hold <b>E</b> to lure Marguerite away with your peanuts' : 'Hold <b>E</b> to give Marguerite the peanuts' };
        }
      } else if (!ctx.me().coal) {
        for (i = 0; i < barrels.length; i++) if (flat(p, barrels[i]) <= BARREL_R && Math.abs(p[1] - barrels[i][1]) < 4) return { k: 'peanuts', text: 'Hold <b>E</b> for a sack of peanuts' };
      }
      for (i = 0; i < mice.length; i++) {
        if (flat(p, mice[i]) > MOUSE_R || Math.abs(p[1] - mice[i][1]) > 4) continue;
        var off = resting('mice', i);
        if (off > 0) return { k: 'x', text: 'The mouse has run down (' + Math.ceil(off) + 's)' };
        return theirs() ? { k: 'mouse', text: 'Hold <b>E</b> to wind up the clockwork mouse' } : { k: 'x', text: 'A clockwork mouse: let it go while Marguerite is working for <b>them</b>' };
      }
      for (i = 0; i < guns.length; i++) {
        if (flat(p, guns[i].p) > GUN_R || Math.abs(p[1] - guns[i].p[1]) > 3.5) continue;
        var cool = resting('guns', i);
        return cool > 0 ? { k: 'x', text: 'The cannon is being loaded (' + Math.ceil(cool) + 's)' } : { k: 'cannon', text: 'Hold <b>E</b> to be shot out of the cannon, over the Big Top and into the ring' };
      }
      return null;
    }

    function hud() {
      if (!el) return '';
      var who = '<b>Marguerite</b> ', team = el.team ? ctx.esc(ctx.arena.teamName(el.team)) : '';
      if (el.m === 'going') return who + 'is on her way to ' + (ours() ? 'your cart' : 'their cart') + (ours() ? '' : ' &bull; lure her, or wind up a mouse');
      if (el.m === 'work') return who + (el.how === 'push' ? 'is pushing ' : 'is pulling ') + (ours() ? 'your cart' : 'their cart') + ' (' + Math.ceil(left()) + 's)' + (ours() ? '' : ' &bull; lure her, or wind up a mouse');
      if (el.m === 'bolt') return who + 'has seen a mouse!';
      if (el.m === 'spook') return who + 'is calming down (' + Math.ceil(Math.max(0, (el.spook || 0) - since())) + 's)';
      if (ctx.me().carry === 'peanuts') return who + (el.m === 'home' ? 'is strolling home' : 'is in the ring') + ' &bull; take her your peanuts';
      return who + 'is ' + (el.m === 'home' ? 'strolling home' : 'in the ring') + ', working for nobody &bull; a sack of peanuts hires her';
    }

    function message(msg) {
      var us = msg.team === mine(), by = ctx.esc(msg.by || 'somebody'), t = now(), q = ctx.client.local.pos;
      if (msg.k === 'peanuts') { ctx.client.audio.play('rr_circus_peanuts', { volume: 0.7 }); return true; }
      if (msg.k === 'el') {
        if (msg.s === 'fed' || msg.s === 'lured' || msg.s === 'more') {
          fedAt = t; tooted = t + 0.9; nextToot = t + 6;
          if (S) sound('rr_circus_munch', S.at, 0.8);
          ctx.client.audio.later(900, function () { this.play('fa_trumpet', { volume: us ? 0.7 : 0.45 }); });
          if (msg.s === 'fed') ctx.say('el', us ? 'MARGUERITE IS WITH YOU' : 'THEY HAVE THE ELEPHANT', us ? 'go' : 'bad', null, us ? by + ' fed her a sack of peanuts' : 'Lure her with peanuts, or wind up a clockwork mouse');
          else if (msg.s === 'lured') ctx.say('el', us ? 'LURED HER AWAY!' : 'THEY LURED MARGUERITE AWAY', us ? 'go' : 'bad', null, by + ' had better peanuts');
          else if (us) ctx.say('el', 'A SECOND HELPING', 'go', null, by + ' topped Marguerite up');
        } else if (msg.s === 'work') {
          tooted = t; nextToot = t + 7;
          if (S) sound('fa_trumpet', S.at, 0.8);
          if (us) ctx.say('elw', msg.how === 'pull' ? 'SHE TAKES THE ROPE' : 'SHE PUTS HER HEAD TO IT', 'go');
        } else if (msg.s === 'trumpet') {
          tooted = t; nextToot = t + 7;
          sound('fa_trumpet', msg.p, 1); burst(msg.p, 'toot');
        } else if (msg.s === 'mouse') {
          mouseAt = t; if (S) mouse = { p: [S.at[0] + Math.sin(S.yaw) * 7, S.at[1] + 0.1, S.at[2] + Math.cos(S.yaw) * 7], yaw: S.yaw + PI, said: 0 };
          ctx.client.audio.play('rr_circus_squeak', { volume: 0.6 });
          ctx.client.audio.later(350, function () { this.play('fa_trumpet', { volume: 0.8 }); });
          ctx.say('el', us ? 'A MOUSE! MARGUERITE HAS BOLTED' : 'SQUEAK! MARGUERITE HAS BOLTED', us ? 'bad' : 'go', null, by + ' wound up a clockwork mouse');
          if (mice[msg.i]) sound('rr_circus_wind', mice[msg.i], 0.9);
        } else if (msg.s === 'done' && us) ctx.say('el', 'MARGUERITE IS OFF HOME', '', null, 'The peanuts have run out');
        return true;
      }
      if (msg.k === 'spring') {
        burst(msg.p, msg.kind);
        sound(msg.kind === 'trap' ? 'rr_circus_trap' : 'rr_circus_boing', msg.p, 1);
        if (msg.id === ctx.client.myId && msg.kind === 'trap') ctx.say('trap', 'STAR TRAP!', 'go');
        return true;
      }
      if (msg.k === 'cannon') {
        var g = guns[msg.i];
        if (!g) return true;
        if (msg.s === 'lit') { sound('rr_circus_fuse', g.p, 1); if (flat(q, g.p) < 90) sound('rr_circus_roll', g.p, 0.8); return true; }
        sound('rr_circus_cannon', g.p, 1.2); rest.guns[msg.i] = 5 + (now() - (rest.at || 0));
        if (msg.id) flyers.push({ id: msg.id, at: t, last: 0 });
        if (msg.id === ctx.client.myId) { ctx.say('gun', 'HUMAN CANNONBALL!', 'go'); if (ctx.arena.flashScreen) ctx.arena.flashScreen('rgba(255,220,150,0.5)', 300); }
        return true;
      }
      return false;
    }

    return {
      load: load, apply: apply, draw: draw, here: here, hud: hud, message: message,
      held: function () { return ''; },
      labels: { peanuts: 'Filling a sack with peanuts', feed: 'Feeding Marguerite', mouse: 'Winding up the mouse', cannon: 'Climbing into the cannon' },
      carryName: function (kind) { return kind === 'peanuts' ? 'a sack of peanuts' : kind; },
      avatar: function (player, parts, kind) {
        if (kind !== 'peanuts') return parts;
        var yaw = player.yaw || 0, p = player.pos, bx = -Math.sin(yaw) * 1.3, bz = -Math.cos(yaw) * 1.3;
        parts.push({ t: 'box', p: [p[0] + bx, p[1] + 3.8, p[2] + bz], s: [2.0, 2.2, 1.3], c: CREAM, r: [0, yaw, 0] });
        parts.push({ t: 'box', p: [p[0] + bx, p[1] + 3.8, p[2] + bz], s: [0.5, 2.24, 1.34], c: RED, r: [0, yaw, 0] });
        parts.push({ t: 'box', p: [p[0] + bx, p[1] + 5.1, p[2] + bz], s: [1.5, 0.5, 1.0], c: '#d8a860', r: [0, yaw + 0.3, 0] });
        return parts;
      }
    };
  };

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro && Intro.register) {
    Intro.register('rr_circus', {
      name: 'Big Top Junction', tagline: 'Peanuts for the elephant: whoever feeds her, she pushes for.', accent: GOLD,
      cues: [[0.3, 'rr_circus_roll', 0.7], [1.5, 'rr_circus_band', 0.8], [4.6, 'fa_trumpet', 0.7]],
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var K = Intro.kit, W = K.VW, H = K.VH, sky = ctx.createLinearGradient(0, 0, 0, H * 0.8), i, w = W * 0.05;
        sky.addColorStop(0, '#5a4aa0'); sky.addColorStop(0.55, '#f08ab0'); sky.addColorStop(1, '#ffd08a');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, W, H);
        ctx.fillStyle = '#4a2a5a'; ctx.fillRect(0, H * 0.78, W, H * 0.22);
        for (i = 0; i < 12; i++) {
          var x = W * 0.2 + i * w;
          ctx.fillStyle = i % 2 ? CREAM : RED;
          ctx.beginPath(); ctx.moveTo(W * 0.5, H * 0.2); ctx.lineTo(x, H * 0.52); ctx.lineTo(x + w, H * 0.52); ctx.fill();
          ctx.fillRect(x, H * 0.52, w, H * 0.26);
        }
        for (i = 0; i < 30; i++) { ctx.fillStyle = (i + Math.floor(t * 6)) % 3 ? '#ffe9a8' : '#c08a3a'; ctx.beginPath(); ctx.arc(W * 0.2 + i * W * 0.0207, H * 0.53, 7, 0, TAU); ctx.fill(); }
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('rr_circus', {
      sky: { top: '#5a4aa0', horizon: '#ffb0a0', sun: [-0.5, 0.4, 0.4], clouds: 0.5, tint: '#ffd8d0' },
      camera: [[-4, 12, 44], [2, 12, -10], 58],
      build: function (parts, k) {
        k.box([0, -0.3, 0], [240, 0.6, 220], '#f0d098');
        for (var i = 0; i < 12; i++) { var a = i * TAU / 12; k.box([Math.cos(a) * 24, 8, -24 + Math.sin(a) * 24], [12.6, 16, 0.6], i % 2 ? CREAM : RED, { r: [0, PI / 2 - a, 0] }); }
        k.shape('cone', [0, 25, -24], [52, 18, 52], RED);
        k.player(-9, 14, 2.4, { anim: 'run', time: 0.3 });
        k.player(8, 16, 2.9, { anim: 'run', time: 0.5 });
      }
    });
  }
})(window);
