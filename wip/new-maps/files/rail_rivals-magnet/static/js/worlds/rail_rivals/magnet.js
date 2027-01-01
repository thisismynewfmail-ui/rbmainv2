/* Rail Rivals -- Magnet Yard (app/game/maps/events/rail_rivals/magnet.py).

   One script for the line, loaded with the game after the world's own and
   on the world page for its picture:

   * its painted faces (decals): crushed cars, riveted sheet, white goods,
     buses, the cathedral's tail-light glass, robots, murals, puddles;
   * its sounds: the crane's klaxon and hum, the magnet's clang, the chain,
     the organ that only knows one tune, dogs, the crusher, the cube that is
     still honking;
   * its twist as the Game View draws it (RailTwists.magnet, for the plugin
     in rail_rivals.js): the ring closing on a cart, the cart carried off
     through the air, what E does in a cab and at the chain, the panel;
   * its moving scenery (rigs): the great crane first of all -- the jib that
     swings over both lines, the trolley, the magnet and what sticks to it --
     then everything under it, from the whale of shopping trolleys that swims
     the nave to the people in the bus queue;
   * its arrival scene and its world-page picture. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function h1(n) { var s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
  function seeded(n) {
    var x = (n * 2654435761) % 4294967296;
    return function () { x = (x * 1664525 + 1013904223) % 4294967296; return x / 4294967296; };
  }
  // ============================================================= decals
  /* The yard's painted faces, drawn once into the atlas the first time
     anything asks for them (a map part names them in its "dec").  Most of
     them are drawn over nothing -- dents, seams, rivets, shadow -- so one
     crushed car serves every colour of car there is. */
  var T = global.Textures;
  var S = (T && T.CELL) || 128;
  function painter(name, fn) { if (T && T.registerPainter) T.registerPainter(name, fn); }
  function clear(c) { c.clearRect(0, 0, S, S); }
  function fill(c, colour, x, y, w, h) { c.fillStyle = colour; c.fillRect(x, y, w, h); }
  function disc(c, colour, x, y, r) { c.fillStyle = colour; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); }
  function ring(c, colour, x, y, r, w) { c.strokeStyle = colour; c.lineWidth = w; c.beginPath(); c.arc(x, y, r, 0, TAU); c.stroke(); }
  function line(c, colour, w, pts) {
    c.strokeStyle = colour; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round';
    c.beginPath(); c.moveTo(pts[0], pts[1]);
    for (var i = 2; i < pts.length; i += 2) c.lineTo(pts[i], pts[i + 1]);
    c.stroke();
  }
  function poly(c, colour, pts) {
    c.fillStyle = colour; c.beginPath(); c.moveTo(pts[0], pts[1]);
    for (var i = 2; i < pts.length; i += 2) c.lineTo(pts[i], pts[i + 1]);
    c.closePath(); c.fill();
  }
  function word(c, text, x, y, size, colour, face) {
    c.fillStyle = colour; c.font = 'bold ' + size + 'px ' + (face || 'Verdana, sans-serif');
    c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, x, y);
  }

  /* A crushed car: bands of folded steel, a crease of shadow under each,
     what is left of a wheel, a lamp, a number plate. */
  function cube(seed) {
    return function (c) {
      var r = seeded(seed * 977 + 13), y = 0, k = 0;
      clear(c);
      while (y < S) {
        var h = 11 + r() * 13, up = 1.5 + r() * 3;
        c.fillStyle = 'rgba(255,255,255,' + (0.10 + 0.16 * r()) + ')';
        c.beginPath(); c.moveTo(0, y);
        for (var x = 0; x <= S; x += 16) c.lineTo(x, y + Math.sin(x * 0.07 + k * 2 + seed) * up);
        c.lineTo(S, y + h * 0.42); c.lineTo(0, y + h * 0.42); c.fill();
        c.fillStyle = 'rgba(20,8,20,' + (0.2 + 0.2 * r()) + ')';
        c.beginPath(); c.moveTo(0, y + h * 0.7);
        for (x = 0; x <= S; x += 16) c.lineTo(x, y + h * 0.7 + Math.sin(x * 0.09 + k * 1.3 + seed) * up);
        c.lineTo(S, y + h); c.lineTo(0, y + h); c.fill();
        line(c, 'rgba(10,4,14,0.55)', 2, [0, y + h, S * 0.3, y + h + (r() - 0.5) * 5, S * 0.65, y + h + (r() - 0.5) * 5, S, y + h]);
        y += h; k++;
      }
      for (k = 0; k < 5; k++) {
        var cx = r() * S, cy = r() * S;
        line(c, 'rgba(10,4,14,0.4)', 2, [cx, cy, cx + (r() - 0.5) * 34, cy + 12 + r() * 16, cx + (r() - 0.5) * 30, cy + 30 + r() * 18]);
        line(c, 'rgba(255,255,255,0.3)', 1.5, [cx + 2, cy, cx + 2 + (r() - 0.5) * 34, cy + 12 + r() * 16]);
      }
      var wx = 24 + r() * 80, wy = 30 + r() * 64;
      c.save(); c.translate(wx, wy); c.rotate(r() * 2); c.scale(1, 0.55 + 0.3 * r());
      disc(c, '#1c1a22', 0, 0, 19); disc(c, '#c8ccd4', 0, 0, 10); disc(c, '#6a6e78', 0, 0, 4);
      c.restore();
      if (seed % 2) { fill(c, '#e8e4d8', 74, 14 + seed * 9, 34, 11); word(c, ['MG 1', 'OLD 4', 'R1P', 'SO LD'][seed % 4], 91, 20 + seed * 9, 8, '#2a2430'); }
      disc(c, '#ffe9b0', 14 + r() * 24, 98 + r() * 16, 6); ring(c, '#d8dce4', 14 + r() * 10, 98, 7, 2);
      fill(c, '#e8382a', 108, 92 + r() * 14, 12, 8);
      line(c, 'rgba(10,4,14,0.7)', 5, [0, 0, S, 0, S, S, 0, S, 0, 0]);
    };
  }
  for (var q = 1; q <= 4; q++) painter('mg_cube' + q, cube(q));

  /* Bales seen from a way off: fifteen crushed cars to a face, all of much
     the same colour (somebody has been sorting them). */
  painter('mg_bales', function (c) {
    var r = seeded(4242);
    clear(c);
    for (var y = 0; y < 5; y++) {
      for (var x = 0; x < 3; x++) {
        var ox = x * 43, oy = y * 25.6, v = r();
        fill(c, v < 0.5 ? 'rgba(20,6,20,' + (0.30 - v * 0.5) + ')' : 'rgba(255,255,255,' + (v - 0.5) * 0.5 + ')', ox, oy, 43, 25.6);
        fill(c, 'rgba(255,255,255,0.24)', ox + 2, oy + 2, 39, 4);
        fill(c, 'rgba(20,8,20,0.28)', ox + 2, oy + 11, 39, 3); fill(c, 'rgba(20,8,20,0.34)', ox + 2, oy + 19, 39, 5);
        if (r() < 0.6) { var wx = ox + 8 + r() * 26; disc(c, 'rgba(24,22,30,0.85)', wx, oy + 13, 5); disc(c, 'rgba(220,224,230,0.8)', wx, oy + 13, 2); }
        c.strokeStyle = 'rgba(10,4,14,0.75)'; c.lineWidth = 2.5; c.strokeRect(ox, oy, 43, 25.6);
      }
    }
  });

  /* Riveted sheet: seams, rivets, runs of rust, a patch. */
  function sheet(seed) {
    return function (c) {
      var r = seeded(seed * 331 + 5), i;
      clear(c);
      var g = c.createLinearGradient(0, 0, 0, S);
      g.addColorStop(0, 'rgba(255,255,255,0.16)'); g.addColorStop(0.5, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(20,6,10,0.24)');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      for (i = 0; i < 7; i++) {
        var x = r() * S, h = 20 + r() * 60, w = 3 + r() * 7;
        var gg = c.createLinearGradient(0, 0, 0, h);
        gg.addColorStop(0, 'rgba(120,50,20,0.5)'); gg.addColorStop(1, 'rgba(120,50,20,0)');
        c.save(); c.translate(x, seed === 2 ? S / 2 : 6); c.fillStyle = gg; c.fillRect(0, 0, w, h); c.restore();
      }
      for (i = 0; i < 9; i++) line(c, r() < 0.5 ? 'rgba(255,255,255,0.22)' : 'rgba(20,8,14,0.22)', 1, [r() * S, r() * S, r() * S, r() * S]);
      if (seed === 2) { line(c, 'rgba(15,6,14,0.5)', 3, [0, S / 2, S, S / 2]); }
      if (seed === 3) { line(c, 'rgba(15,6,14,0.45)', 3, [S / 2, 0, S / 2, S]); fill(c, 'rgba(255,255,255,0.14)', 70, 66, 44, 40); }
      var pos = seed === 2 ? [6, S / 2 - 8, S / 2 + 8, S - 6] : [6, S - 6];
      pos.forEach(function (py) {
        for (var k = 0; k < 10; k++) { disc(c, 'rgba(15,6,14,0.55)', 8 + k * 12.5, py + 1, 2.8); disc(c, 'rgba(255,255,255,0.5)', 7.4 + k * 12.5, py - 0.4, 1.9); }
      });
      if (seed === 3) for (i = 0; i < 9; i++) { disc(c, 'rgba(15,6,14,0.55)', 57, 8 + i * 14, 2.6); disc(c, 'rgba(15,6,14,0.55)', 71, 8 + i * 14, 2.6); }
      c.strokeStyle = 'rgba(15,6,14,0.7)'; c.lineWidth = 3; c.strokeRect(1, 1, S - 2, S - 2);
    };
  }
  for (q = 1; q <= 3; q++) painter('mg_sheet' + q, sheet(q));

  painter('mg_corr', function (c) {
    clear(c);
    for (var x = 0; x < S; x += 8) {
      fill(c, 'rgba(255,255,255,0.18)', x, 0, 2.5, S); fill(c, 'rgba(10,6,20,0.26)', x + 5, 0, 3, S);
    }
    fill(c, 'rgba(10,6,20,0.35)', 0, 0, S, 5); fill(c, 'rgba(10,6,20,0.35)', 0, S - 5, S, 5);
    fill(c, 'rgba(130,60,24,0.35)', 0, S - 16, S, 11);
  });

  /* A heap close to: ends of pipe, springs, plates, a cog. */
  function scrap(seed) {
    return function (c) {
      var r = seeded(seed * 71), cols = ['#d8322a', '#f0a01e', '#2ab8e0', '#8a939a', '#5cbf3a', '#f4ead4', '#8248d4', '#c8642a'];
      clear(c);
      fill(c, 'rgba(24,12,20,0.35)', 0, 0, S, S);
      for (var i = 0; i < 64; i++) {
        var x = r() * S, y = r() * S, w = 8 + r() * 24, h = 5 + r() * 12, col = cols[Math.floor(r() * cols.length)];
        c.save(); c.translate(x, y); c.rotate(r() * 3);
        fill(c, 'rgba(14,6,16,0.6)', -w / 2 + 2, -h / 2 + 2, w, h);
        c.globalAlpha = 0.9; fill(c, col, -w / 2, -h / 2, w, h); c.globalAlpha = 1;
        fill(c, 'rgba(255,255,255,0.3)', -w / 2, -h / 2, w, 1.8);
        c.restore();
      }
      for (i = 0; i < 6; i++) { var gx = r() * S, gy = r() * S, gr = 6 + r() * 7; ring(c, '#2a2430', gx, gy, gr, 5); ring(c, '#b8c0c8', gx, gy, gr, 2.4); }
      for (i = 0; i < 4; i++) { var sx = r() * S, sy = r() * S; for (var k = 0; k < 5; k++) ring(c, '#d8dce4', sx + k * 4, sy + k * 1.6, 5, 1.6); }
    };
  }
  painter('mg_scrap1', scrap(1)); painter('mg_scrap2', scrap(2));
  painter('mg_chips', function (c) {
    var r = seeded(909); clear(c);
    for (var i = 0; i < 240; i++) { c.save(); c.translate(r() * S, r() * S); c.rotate(r() * 3); fill(c, r() < 0.5 ? 'rgba(255,255,255,0.34)' : 'rgba(10,4,14,0.34)', -3, -2, 4 + r() * 6, 3 + r() * 3); c.restore(); }
  });
  /* What is in the lost property: gloves, keys, specs, one shoe, tickets. */
  function lost(seed) {
    return function (c) {
      var r = seeded(seed * 53 + 1), cols = ['#d8322a', '#f6c21e', '#2ab8e0', '#5cbf3a', '#f0609c', '#f4ead4', '#8248d4', '#1a1a22'];
      clear(c); fill(c, 'rgba(30,18,26,0.3)', 0, 0, S, S);
      for (var i = 0; i < 34; i++) {
        var x = r() * S, y = r() * S, col = cols[Math.floor(r() * cols.length)], kind = Math.floor(r() * 5);
        c.save(); c.translate(x, y); c.rotate(r() * 6);
        if (kind === 0) { fill(c, col, -5, -8, 10, 12); for (var f = 0; f < 4; f++) fill(c, col, -5 + f * 2.7, -15, 2, 8); fill(c, col, 5, -6, 4, 3); }
        else if (kind === 1) { ring(c, '#e8c25a', 0, 0, 4, 2.4); fill(c, '#e8c25a', 3, -1, 13, 2.4); fill(c, '#e8c25a', 11, 0, 2, 5); }
        else if (kind === 2) { ring(c, '#1a1a22', -6, 0, 5, 2); ring(c, '#1a1a22', 6, 0, 5, 2); fill(c, '#1a1a22', -1, -1, 2, 2); }
        else if (kind === 3) { fill(c, col, -10, -3, 20, 7); fill(c, col, -10, -9, 9, 8); fill(c, '#1a1a22', -11, 4, 22, 3); }
        else { fill(c, '#f4ead4', -8, -5, 16, 10); fill(c, '#b8a888', -5, -2, 10, 1.6); fill(c, '#b8a888', -5, 1, 8, 1.6); }
        c.restore();
      }
    };
  }
  painter('mg_lost1', lost(1)); painter('mg_lost2', lost(2));

  painter('mg_tread', function (c) {
    clear(c);
    for (var y = -16; y < S; y += 16) {
      for (var k = 0; k < 2; k++) {
        var x0 = k ? S : 0, d = k ? -1 : 1;
        poly(c, 'rgba(255,255,255,0.12)', [x0, y, x0 + d * 58, y + 14, x0 + d * 58, y + 22, x0, y + 8]);
        poly(c, 'rgba(0,0,0,0.42)', [x0, y + 8, x0 + d * 58, y + 22, x0 + d * 58, y + 26, x0, y + 12]);
      }
    }
    fill(c, 'rgba(0,0,0,0.5)', S / 2 - 3, 0, 6, S); fill(c, 'rgba(255,255,255,0.1)', S / 2 + 3, 0, 1.5, S);
  });
  function bottles(seed) {
    return function (c) {
      var r = seeded(seed * 19 + 3); clear(c);
      for (var y = 0; y < 5; y++) for (var x = 0; x < 6; x++) {
        var px = x * 21.4 + 10 + (y % 2) * 8, py = y * 25.6 + 12, a = r() * TAU;
        c.save(); c.translate(px, py); c.rotate(a);
        c.fillStyle = ['rgba(40,150,80,0.75)', 'rgba(60,170,220,0.7)', 'rgba(210,130,40,0.75)', 'rgba(235,250,245,0.6)', 'rgba(150,210,120,0.7)'][Math.floor(r() * 5)];
        c.fillRect(-10, -5, 14, 10); c.fillRect(4, -2.4, 9, 4.8);
        fill(c, 'rgba(255,255,255,0.65)', -8, -3.4, 10, 1.8); fill(c, 'rgba(10,30,30,0.35)', -10, 3.4, 14, 1.8);
        fill(c, r() < 0.4 ? '#f4ead4' : 'rgba(255,255,255,0.15)', -6, -2.6, 5, 5.4);
        c.restore();
      }
    };
  }
  painter('mg_bottles1', bottles(1)); painter('mg_bottles2', bottles(2));

  /* White goods. */
  function washer(seed) {
    return function (c) {
      var g = ['#3aa0d8', '#d8609c', '#e8a03a'][seed - 1], h = ['#8ad8f8', '#f8b0d0', '#ffe08a'][seed - 1];
      fill(c, '#eef2f4', 0, 0, S, S); fill(c, '#d4dce2', 0, 0, S, 24); fill(c, '#f8fafb', 0, 24, S, 3);
      disc(c, '#5a6470', 18, 12, 7); disc(c, '#c8d0d8', 18, 12, 5); fill(c, '#5a6470', 17, 6, 2, 6);
      fill(c, '#1e2a34', 42, 5, 40, 14); word(c, ['0:07', 'SPIN', '40C'][seed - 1], 62, 12, 11, '#8fff9a');
      disc(c, '#e8483a', 98, 12, 4); disc(c, '#4ac86a', 112, 12, 4);
      disc(c, '#aab4bc', 64, 74, 43); disc(c, '#e4eaee', 64, 74, 40); disc(c, '#22303c', 64, 74, 32); disc(c, g, 64, 74, 28);
      disc(c, h, 58, 84, 15); disc(c, '#ffffff', 74, 88, 8); disc(c, '#f6f2ea', 48, 80, 7);
      c.fillStyle = 'rgba(255,255,255,0.35)'; c.beginPath(); c.arc(64, 74, 28, -2.6, -1.3); c.arc(64, 74, 20, -1.3, -2.6, true); c.fill();
      fill(c, '#98a2ac', 104, 66, 8, 18); c.strokeStyle = 'rgba(60,70,80,0.65)'; c.lineWidth = 3; c.strokeRect(1.5, 1.5, S - 3, S - 3);
    };
  }
  for (q = 1; q <= 3; q++) painter('mg_washer' + q, washer(q));
  painter('mg_washwall', function (c) {
    fill(c, '#dfe6ea', 0, 0, S, S);
    [['#3aa0d8', 0], ['#e8a03a', 64]].forEach(function (p) {
      fill(c, '#c4ced6', p[1], 0, 64, 20); fill(c, '#1e2a34', p[1] + 20, 5, 22, 10); disc(c, '#e8483a', p[1] + 52, 10, 3.4);
      disc(c, '#9aa6b0', p[1] + 32, 72, 27); disc(c, '#22303c', p[1] + 32, 72, 21); disc(c, p[0], p[1] + 32, 74, 17); disc(c, '#ffffff', p[1] + 27, 80, 6);
      c.strokeStyle = 'rgba(50,60,70,0.7)'; c.lineWidth = 3; c.strokeRect(p[1] + 1, 1, 62, S - 2);
    });
  });
  function fridge(seed) {
    return function (c) {
      fill(c, ['#f2f6f8', '#e8f0e4', '#f4ecd8'][seed - 1], 0, 0, S, S);
      fill(c, 'rgba(40,60,80,0.55)', 0, 40, S, 3); fill(c, 'rgba(255,255,255,0.8)', 0, 43, S, 2);
      fill(c, '#98a4ae', 104, 12, 7, 24); fill(c, '#98a4ae', 104, 50, 7, 42); fill(c, '#d8e0e6', 104, 12, 2.4, 24); fill(c, '#d8e0e6', 104, 50, 2.4, 42);
      var r = seeded(seed * 29), cols = ['#d8322a', '#f6c21e', '#2ab8e0', '#5cbf3a', '#f0609c', '#8248d4'];
      for (var i = 0; i < 9; i++) { var x = 10 + r() * 80, y = 50 + r() * 56, k = cols[i % 6]; if (i % 3) disc(c, k, x, y, 4); else fill(c, k, x - 4, y - 4, 9, 8); }
      if (seed === 1) { fill(c, '#fff8d8', 22, 60, 34, 26); word(c, 'MILK', 39, 68, 9, '#3a3040'); word(c, 'EGGS', 39, 79, 9, '#3a3040'); }
      if (seed === 2) { word(c, 'C', 24, 66, 18, '#d8322a'); word(c, 'O', 42, 70, 18, '#2ab8e0'); word(c, 'L', 58, 64, 18, '#5cbf3a'); word(c, 'D', 74, 70, 18, '#f6c21e'); }
      if (seed === 3) { fill(c, '#bfe4ee', 20, 58, 40, 30); poly(c, '#5cbf3a', [20, 88, 34, 70, 46, 82, 60, 88]); disc(c, '#f6c21e', 50, 66, 5); }
      c.strokeStyle = 'rgba(60,80,100,0.6)'; c.lineWidth = 3; c.strokeRect(1.5, 1.5, S - 3, S - 3);
    };
  }
  for (q = 1; q <= 3; q++) painter('mg_fridge' + q, fridge(q));
  /* The tiny picture on the magnet: somebody stood in front of a crane. */
  painter('mg_snap', function (c) {
    fill(c, '#fbf8f0', 0, 0, S, S); fill(c, '#7ac0e8', 12, 10, 104, 84); fill(c, '#c07c4c', 12, 72, 104, 22);
    fill(c, '#f6c21e', 84, 20, 5, 54); fill(c, '#f6c21e', 48, 22, 58, 5); fill(c, '#e0281e', 50, 32, 14, 8); fill(c, '#3a3040', 56, 27, 2, 6);
    fill(c, '#3a3d42', 40, 74, 7, 16); fill(c, '#3a3d42', 50, 74, 7, 16); fill(c, '#6a5a48', 38, 54, 21, 21); fill(c, '#e8d9b8', 41, 40, 15, 13);
    fill(c, '#e8d9b8', 32, 42, 6, 16); fill(c, '#e8d9b8', 59, 56, 6, 16); word(c, 'me + mum', 64, 110, 15, '#5a4a6a', 'cursive');
  });

  /* Ice, and what it has got hold of. */
  painter('mg_ice1', function (c) {
    var r = seeded(88); clear(c);
    for (var i = 0; i < 14; i++) { var x = r() * S, y = r() * S; line(c, i % 2 ? 'rgba(255,255,255,0.75)' : 'rgba(90,170,210,0.45)', 1 + r() * 2, [x, y, x + (r() - 0.5) * 50, y + 14 + r() * 24, x + (r() - 0.5) * 60, y + 36 + r() * 30]); }
    fill(c, 'rgba(120,200,235,0.22)', 0, 84, S, 44); fill(c, 'rgba(255,255,255,0.55)', 0, 0, S, 7);
    for (i = 0; i < 9; i++) poly(c, 'rgba(255,255,255,0.6)', [i * 15, 6, i * 15 + 9, 6, i * 15 + 4.5, 14 + r() * 16]);
  });
  painter('mg_ice2', function (c) {
    var r = seeded(93); clear(c); fill(c, 'rgba(110,190,230,0.26)', 0, 0, S, S);
    c.globalAlpha = 0.6; fill(c, '#d8322a', 30, 54, 40, 14); fill(c, '#d8322a', 38, 44, 22, 11); disc(c, '#2a2430', 38, 69, 6); disc(c, '#2a2430', 62, 69, 6);
    disc(c, '#5cbf3a', 96, 92, 9); fill(c, '#f6c21e', 84, 22, 8, 22); disc(c, '#f6c21e', 88, 20, 7); c.globalAlpha = 1;
    for (var i = 0; i < 10; i++) { var x = r() * S, y = r() * S; line(c, 'rgba(255,255,255,0.7)', 1 + r() * 2, [x, y, x + (r() - 0.5) * 60, y + 30 + r() * 40]); }
    fill(c, 'rgba(255,255,255,0.55)', 0, 0, S, 6);
  });
  painter('mg_panel', function (c) {
    clear(c); fill(c, 'rgba(120,90,150,0.10)', 0, 96, S, 32); c.strokeStyle = 'rgba(90,60,120,0.35)'; c.lineWidth = 2; c.strokeRect(1, 1, S - 2, S - 2);
    fill(c, 'rgba(255,95,162,0.7)', 0, 118, S, 3);
  });
  /* The nave's ceiling: the heavens, as seen from a scrapyard. */
  painter('mg_heaven', function (c) {
    var g = c.createLinearGradient(0, 0, S, S); g.addColorStop(0, '#1c2a6a'); g.addColorStop(1, '#4a2a7a'); c.fillStyle = g; c.fillRect(0, 0, S, S);
    var r = seeded(12); for (var i = 0; i < 46; i++) disc(c, i % 5 ? '#fff2c8' : '#8ad8ff', r() * S, r() * S, 0.8 + r() * 1.6);
    var plough = [18, 30, 38, 24, 56, 34, 74, 44, 80, 70, 108, 74, 110, 48, 74, 44];
    line(c, 'rgba(255,210,90,0.75)', 1.8, plough); for (i = 0; i < plough.length; i += 2) disc(c, '#ffe27a', plough[i], plough[i + 1], 3.4);
    ring(c, 'rgba(255,210,90,0.75)', 36, 94, 14, 2); for (i = 0; i < 8; i++) disc(c, '#ffe27a', 36 + Math.cos(i * TAU / 8) * 14, 94 + Math.sin(i * TAU / 8) * 14, 2.6);
    c.strokeStyle = '#d8a83a'; c.lineWidth = 5; c.strokeRect(2, 2, S - 4, S - 4);
  });

  /* Lattice: see-through, a cross in a frame. */
  painter('mg_lattice', function (c) {
    clear(c);
    line(c, '#f0b81e', 9, [3, 3, S - 3, S - 3]); line(c, '#f0b81e', 9, [S - 3, 3, 3, S - 3]);
    line(c, '#a87a10', 3, [6, 10, S - 10, S - 6]); line(c, '#ffe27a', 2, [S - 8, 4, 4, S - 8]);
    fill(c, '#f0b81e', 0, 0, S, 6); fill(c, '#a87a10', 0, 6, S, 2); disc(c, '#8a6410', 64, 64, 9); disc(c, '#ffe27a', 63, 62, 5);
  });
  function belt(turn) {
    return function (c) {
      clear(c); fill(c, 'rgba(255,255,255,0.05)', 0, 0, S, S);
      if (turn) { c.translate(S / 2, S / 2); c.rotate(Math.PI / 2); c.translate(-S / 2, -S / 2); }
      for (var x = -32; x < S; x += 32) {
        poly(c, 'rgba(255,255,255,0.13)', [x, 0, x + 12, 0, x + 40, 64, x + 12, S, x, S, x + 28, 64]);
        poly(c, 'rgba(0,0,0,0.3)', [x + 12, 0, x + 17, 0, x + 45, 64, x + 17, S, x + 12, S, x + 40, 64]);
      }
    };
  }
  painter('mg_belt', belt(false)); painter('mg_beltz', belt(true));
  painter('mg_door', function (c) {
    clear(c);
    fill(c, 'rgba(255,255,255,0.18)', 0, 62, S, 5); fill(c, 'rgba(10,6,20,0.3)', 0, 67, S, 4);
    poly(c, '#223444', [18, 50, 30, 10, 112, 10, 112, 50]); poly(c, 'rgba(190,230,250,0.75)', [28, 46, 36, 16, 70, 16, 58, 46]);
    fill(c, '#d8dce4', 86, 72, 26, 6); fill(c, '#5a6470', 86, 78, 26, 2.4); fill(c, 'rgba(10,6,20,0.28)', 8, 104, 112, 5);
    c.strokeStyle = 'rgba(10,6,20,0.7)'; c.lineWidth = 4; c.strokeRect(3, 3, S - 6, S - 6);
  });
  painter('mg_bonnet', function (c) {
    clear(c); fill(c, 'rgba(255,255,255,0.22)', 30, 0, 6, S); fill(c, 'rgba(255,255,255,0.22)', 92, 0, 6, S);
    fill(c, 'rgba(10,6,20,0.3)', 36, 0, 3, S); fill(c, 'rgba(10,6,20,0.3)', 98, 0, 3, S);
    c.strokeStyle = 'rgba(10,6,20,0.6)'; c.lineWidth = 4; c.strokeRect(2, 2, S - 4, S - 4);
  });
  painter('mg_safe', function (c) {
    clear(c); c.strokeStyle = '#8a9a8e'; c.lineWidth = 5; c.strokeRect(10, 10, 108, 108);
    disc(c, '#c8ccc0', 78, 60, 20); ring(c, '#2a3430', 78, 60, 14, 3); fill(c, '#c8ccc0', 26, 44, 8, 38); word(c, 'IOU', 78, 61, 13, '#2a3430');
  });
  painter('mg_brick', function (c) {
    clear(c);
    for (var y = 0; y < 8; y++) for (var x = -1; x < 5; x++) {
      fill(c, ['rgba(255,190,140,0.16)', 'rgba(20,4,8,0.16)', 'rgba(255,120,60,0.14)'][(x + y * 2 + 9) % 3], x * 32 + (y % 2) * 16 + 1, y * 16 + 1, 30, 14);
      fill(c, 'rgba(20,6,10,0.5)', x * 32 + (y % 2) * 16 - 1, y * 16, 2.4, 16);
    }
    for (y = 0; y < 8; y++) fill(c, 'rgba(20,6,10,0.5)', 0, y * 16 - 1, S, 2.4);
  });

  /* Buses. */
  painter('mg_buswin', function (c) {
    clear(c);
    for (var k = 0; k < 6; k++) {
      var x = k * 21.3 + 2;
      fill(c, '#1e2c3a', x, 8, 18, 112); fill(c, ['#ffdc94', '#7ab8d8', '#ffdc94', '#a8d4e8', '#f8b0c8', '#ffdc94'][k], x + 2, 12, 14, 104);
      if (k % 2 === 0) { fill(c, ['#d8322a', '#5cbf3a', '#8248d4'][k / 2], x + 2, 12, 5, 104); fill(c, ['#d8322a', '#5cbf3a', '#8248d4'][k / 2], x + 12, 12, 4, 104); }
      else { fill(c, '#5a3a24', x + 5, 90, 8, 26); disc(c, '#5cbf3a', x + 9, 78, 7); }
      fill(c, 'rgba(255,255,255,0.35)', x + 3, 12, 3, 104);
    }
  });
  painter('mg_busface', function (c) {
    clear(c); fill(c, '#1e2c3a', 10, 8, 108, 54); fill(c, '#a8dcee', 14, 12, 48, 46); fill(c, '#a8dcee', 66, 12, 48, 46);
    poly(c, 'rgba(255,255,255,0.5)', [18, 58, 40, 12, 50, 12, 28, 58]);
    fill(c, '#2a2430', 34, 76, 60, 22); for (var k = 0; k < 7; k++) fill(c, '#d8dce4', 37 + k * 8, 79, 3, 16);
    disc(c, '#e8ecf0', 18, 86, 12); disc(c, '#fff0b8', 18, 86, 9); disc(c, '#e8ecf0', 110, 86, 12); disc(c, '#fff0b8', 110, 86, 9);
    fill(c, '#d8dce4', 2, 108, 124, 14); fill(c, '#f6f2e0', 44, 109, 40, 12); word(c, 'B1G B05', 64, 115.5, 8, '#1e1a24');
  });
  painter('mg_busback', function (c) {
    clear(c); fill(c, '#1e2c3a', 16, 10, 96, 40); fill(c, '#7ab0c8', 20, 14, 88, 32);
    fill(c, '#e8382a', 8, 78, 14, 22); fill(c, '#e8382a', 106, 78, 14, 22); fill(c, '#f0a01e', 8, 66, 14, 9); fill(c, '#f0a01e', 106, 66, 14, 9);
    fill(c, '#f6f2e0', 34, 62, 60, 34); word(c, 'HOW IS MY', 64, 72, 9, '#1e1a24'); word(c, 'PARKING?', 64, 85, 9, '#1e1a24'); fill(c, '#d8dce4', 2, 108, 124, 14);
  });
  painter('mg_menu', function (c) {
    fill(c, '#1e2a26', 0, 0, S, S); word(c, 'ALL DAY', 64, 14, 15, '#ffe27a'); word(c, 'BREAKFAST', 64, 30, 15, '#ffe27a');
    ['EGG ........ 1', 'BACON ...... 1', 'BOTH ....... 3', 'TYRE ....... 9', 'TOAST ... SOON', 'TEA: YES'].forEach(function (s, i) { word(c, s, 64, 50 + i * 13, 10, i === 3 ? '#ff8a5a' : '#f4f0e4', 'monospace'); });
    c.strokeStyle = '#a8784a'; c.lineWidth = 6; c.strokeRect(3, 3, S - 6, S - 6);
  });

  /* The cathedral's glass: tail lights, indicators, lamps, leaded in. */
  function rose(a, b2, d) {
    return function (c) {
      clear(c);
      disc(c, '#1c1220', 64, 64, 63);
      for (var ringk = 0; ringk < 4; ringk++) {
        var n = [6, 10, 16, 22][ringk], rr = [15, 27, 41, 55][ringk], s = [6.4, 6.6, 6.6, 6.2][ringk];
        for (var k = 0; k < n; k++) {
          var t = k * TAU / n + ringk * 0.3, x = 64 + Math.cos(t) * rr, y = 64 + Math.sin(t) * rr, col = [a, b2, d][(k + ringk) % 3];
          disc(c, '#0e0a14', x, y, s + 1); disc(c, col, x, y, s); disc(c, 'rgba(255,255,255,0.45)', x - s * 0.3, y - s * 0.3, s * 0.4);
        }
      }
      disc(c, '#0e0a14', 64, 64, 10); disc(c, '#fff2c8', 64, 64, 8.4); ring(c, '#0e0a14', 64, 64, 62, 3);
    };
  }
  painter('mg_rose1', rose('#ff3a2a', '#ff9a2a', '#ffd84a')); painter('mg_rose2', rose('#3ab8ff', '#a86aff', '#5affc0'));
  function lancet(pal, seed) {
    return function (c) {
      var r = seeded(seed * 17 + 9);
      clear(c);
      c.save(); c.beginPath(); c.moveTo(8, S); c.lineTo(8, 50); c.quadraticCurveTo(12, 14, 64, 3); c.quadraticCurveTo(116, 14, 120, 50); c.lineTo(120, S); c.closePath(); c.clip();
      for (var y = 0; y < 8; y++) for (var x = 0; x < 6; x++) {
        var col = pal[Math.floor(r() * pal.length)];
        fill(c, '#1c1422', 8 + x * 18.8, y * 16, 18.8, 16); fill(c, col, 8 + x * 18.8, y * 16, 17, 14.4); fill(c, 'rgba(255,255,255,0.3)', 10 + x * 18.8, y * 16 + 2, 6, 3);
      }
      c.globalAlpha = 0.95;
      if (seed === 1) { disc(c, '#fff2c8', 64, 62, 21); disc(c, pal[0], 64, 62, 14); for (var k = 0; k < 8; k++) { var t = k * TAU / 8; disc(c, '#fff2c8', 64 + Math.cos(t) * 27, 62 + Math.sin(t) * 27, 4); } }
      if (seed === 2) { poly(c, '#fff2c8', [40, 40, 54, 40, 54, 76, 74, 76, 74, 40, 88, 40, 88, 78, 76, 94, 52, 94, 40, 78]); fill(c, '#ff3a2a', 40, 40, 14, 12); fill(c, '#ff3a2a', 74, 40, 14, 12); }
      if (seed === 3) { for (k = 0; k < 10; k++) { t = k * TAU / 10; poly(c, '#fff2c8', [64, 64, 64 + Math.cos(t) * 32, 64 + Math.sin(t) * 32, 64 + Math.cos(t + 0.28) * 32, 64 + Math.sin(t + 0.28) * 32]); } disc(c, pal[1], 64, 64, 12); }
      if (seed === 4) { fill(c, '#fff2c8', 36, 58, 56, 18); poly(c, '#fff2c8', [46, 58, 54, 42, 78, 42, 86, 58]); disc(c, '#1c1422', 48, 78, 8); disc(c, '#1c1422', 80, 78, 8); disc(c, '#fff2c8', 48, 78, 4); disc(c, '#fff2c8', 80, 78, 4); }
      c.restore();
      c.strokeStyle = '#0e0a14'; c.lineWidth = 5; c.beginPath(); c.moveTo(8, S); c.lineTo(8, 50); c.quadraticCurveTo(12, 14, 64, 3); c.quadraticCurveTo(116, 14, 120, 50); c.lineTo(120, S); c.stroke();
    };
  }
  painter('mg_lancet1', lancet(['#ff3a2a', '#ff7a2a', '#ffb83a', '#c8203a'], 1));
  painter('mg_lancet2', lancet(['#ff3a2a', '#c8203a', '#ff8a5a', '#ffd84a'], 2));
  painter('mg_lancet3', lancet(['#2ab8ff', '#3a6aff', '#5affd8', '#a86aff'], 3));
  painter('mg_lancet4', lancet(['#5ae06a', '#1fa396', '#e6ee3a', '#ff9a2a'], 4));

  painter('mg_clock', function (c) {
    clear(c); disc(c, '#1c1a22', 64, 64, 62); disc(c, '#c8ccd4', 64, 64, 50); disc(c, '#f6f0e0', 64, 64, 44);
    for (var k = 0; k < 12; k++) { var t = k * TAU / 12; c.save(); c.translate(64 + Math.sin(t) * 37, 64 - Math.cos(t) * 37); c.rotate(t); fill(c, '#2a2430', -2, -5, 4, k % 3 ? 7 : 12); c.restore(); }
    for (k = 0; k < 20; k++) { t = k * TAU / 20; c.save(); c.translate(64 + Math.sin(t) * 57, 64 - Math.cos(t) * 57); c.rotate(t); fill(c, '#4a4854', -3, -4, 6, 8); c.restore(); }
  });
  painter('mg_dial', function (c) {
    fill(c, '#f6f0e0', 0, 0, S, S); ring(c, '#2a2430', 64, 68, 54, 3);
    for (var k = 0; k <= 20; k++) { var t = -2.2 + k * 4.4 / 20; c.save(); c.translate(64 + Math.sin(t) * 48, 68 - Math.cos(t) * 48); c.rotate(t); fill(c, k > 15 ? '#d8322a' : '#2a2430', -1, -5, 2, k % 5 ? 6 : 11); c.restore(); }
    word(c, '0', 30, 92, 11, '#2a2430'); word(c, 'A LOT', 97, 92, 9, '#d8322a'); word(c, 'TONS', 64, 46, 12, '#2a2430'); word(c, 'NOBODY IS JUDGING', 64, 116, 8, '#6a5a6a');
  });
  painter('mg_gauges', function (c) {
    fill(c, '#2a3a42', 0, 0, S, S);
    for (var k = 0; k < 6; k++) {
      var x = 22 + (k % 3) * 42, y = 28 + Math.floor(k / 3) * 44; disc(c, '#c8b05a', x, y, 18); disc(c, '#f6f0e0', x, y, 15);
      line(c, '#d8322a', 2.4, [x, y, x + Math.cos(k * 1.3 - 2) * 11, y + Math.sin(k * 1.3 - 2) * 11]); disc(c, '#2a2430', x, y, 2.6);
    }
    for (k = 0; k < 10; k++) { disc(c, ['#ff4a3a', '#5aff7a', '#ffd23a'][k % 3], 10 + k * 12, 102, 3.4); fill(c, '#8a939a', 8 + k * 12, 110, 4, 12); }
    c.strokeStyle = '#10181e'; c.lineWidth = 4; c.strokeRect(2, 2, S - 4, S - 4);
  });
  painter('mg_circuit', function (c) {
    fill(c, '#0e2a2a', 0, 0, S, S); var r = seeded(61);
    for (var k = 0; k < 16; k++) { var y = 6 + k * 7.6, x = r() * 60; line(c, k % 3 ? '#2ae0b0' : '#b06aff', 1.8, [0, y, x, y, x + 10, y + (r() < 0.5 ? 7 : -7), S, y + (r() < 0.5 ? 7 : -7)]); disc(c, '#ffe27a', x + 10, y, 2.6); }
    fill(c, '#1a1424', 40, 44, 48, 40); word(c, 'AA x 9M', 64, 64, 11, '#b06aff');
  });
  painter('mg_telly', function (c) {
    clear(c); fill(c, '#14141c', 8, 12, 84, 86); fill(c, '#22303a', 12, 16, 76, 78); fill(c, 'rgba(255,255,255,0.12)', 16, 20, 20, 8);
    disc(c, '#d8c8a8', 108, 30, 8); fill(c, '#3a3040', 107, 22, 2.4, 8); disc(c, '#d8c8a8', 108, 54, 8); for (var k = 0; k < 6; k++) fill(c, 'rgba(10,6,14,0.55)', 98, 72 + k * 6, 20, 2.6);
    c.strokeStyle = 'rgba(10,6,14,0.6)'; c.lineWidth = 3; c.strokeRect(2, 2, S - 4, S - 4);
  });
  painter('mg_plan', function (c) {
    fill(c, '#1e4a7a', 0, 0, S, S); for (var k = 0; k < 9; k++) { fill(c, 'rgba(255,255,255,0.12)', k * 16, 0, 1, S); fill(c, 'rgba(255,255,255,0.12)', 0, k * 16, S, 1); }
    line(c, '#ffb07a', 3, [4, 40, 34, 40, 50, 64, 78, 64, 94, 88, 124, 88]); line(c, '#e8f0f8', 3, [4, 88, 34, 88, 50, 64, 78, 64, 94, 40, 124, 40]);
    c.strokeStyle = '#e8f0f8'; c.lineWidth = 2; c.strokeRect(50, 50, 28, 28); fill(c, 'rgba(120,220,255,0.5)', 88, 0, 7, S);
    word(c, 'YOU WERE HERE', 64, 114, 11, '#ffe27a'); line(c, '#ff5a4a', 3, [14, 60, 22, 68]); line(c, '#ff5a4a', 3, [22, 60, 14, 68]);
  });

  /* Robots. */
  function botface(k) {
    return function (c) {
      clear(c); fill(c, 'rgba(10,8,20,0.75)', 14, 30, 100, 40);
      var e = ['#7af0ff', '#ffe27a', '#ff7a5a'][k - 1];
      if (k === 1) { disc(c, e, 42, 50, 12); disc(c, e, 86, 50, 12); disc(c, '#10202a', 42, 50, 5); disc(c, '#10202a', 86, 50, 5); }
      if (k === 2) { fill(c, e, 26, 44, 30, 12); fill(c, e, 72, 44, 30, 12); }
      if (k === 3) { line(c, e, 6, [30, 40, 54, 60]); line(c, e, 6, [54, 40, 30, 60]); line(c, e, 6, [74, 40, 98, 60]); line(c, e, 6, [98, 40, 74, 60]); }
      fill(c, 'rgba(10,8,20,0.75)', 34, 84, 60, 20); for (var i = 0; i < 6; i++) fill(c, '#d8dce4', 37 + i * 9.6, 87, 6, 14);
      [[8, 8], [120, 8], [8, 120], [120, 120]].forEach(function (p) { disc(c, 'rgba(10,8,20,0.6)', p[0], p[1], 4); });
    };
  }
  for (q = 1; q <= 3; q++) painter('mg_botface' + q, botface(q));
  painter('mg_botchest', function (c) {
    clear(c); fill(c, 'rgba(10,8,20,0.5)', 20, 18, 88, 56); disc(c, '#f6f0e0', 46, 46, 18); line(c, '#d8322a', 3, [46, 46, 56, 34]);
    fill(c, '#ff4a3a', 74, 28, 10, 10); fill(c, '#ffd23a', 88, 28, 10, 10); fill(c, '#5aff7a', 74, 44, 10, 10); fill(c, '#2a2430', 74, 60, 26, 6);
    fill(c, 'rgba(10,8,20,0.4)', 30, 88, 68, 24); word(c, 'NO USER PARTS', 64, 100, 8, '#f6f0e0');
  });

  /* Murals, posters, puddles, the river's mouth. */
  function mural(k) {
    return function (c) {
      var g = c.createLinearGradient(0, 0, S, S), p = [['#ff5fa2', '#5a2ad8'], ['#1fd0c0', '#1a4ad8'], ['#ffd23a', '#ff4a3a'], ['#8fff6a', '#1a9a9a']][k - 1];
      g.addColorStop(0, p[0]); g.addColorStop(1, p[1]); c.fillStyle = g; c.fillRect(0, 0, S, S);
      if (k === 1) { poly(c, '#e0281e', [30, 30, 48, 30, 48, 78, 80, 78, 80, 30, 98, 30, 98, 84, 82, 104, 46, 104, 30, 84]); fill(c, '#f6f6f6', 30, 30, 18, 16); fill(c, '#f6f6f6', 80, 30, 18, 16); for (var i = 0; i < 5; i++) line(c, '#ffe27a', 4, [38 + i * 13, 22 - (i % 2) * 8, 34 + i * 15, 8]); word(c, 'ATTRACTIVE', 64, 116, 14, '#ffffff'); }
      if (k === 2) { for (i = 0; i < 4; i++) ring(c, ['#ffffff', '#ffe27a', '#ff5fa2', '#ffffff'][i], 64, 56, 14 + i * 11, 6); word(c, 'GO ROUND AGAIN', 64, 114, 12, '#ffffff'); }
      if (k === 3) { fill(c, '#2a2430', 26, 54, 76, 26); poly(c, '#2a2430', [40, 54, 52, 34, 84, 34, 94, 54]); disc(c, '#f6f6f6', 44, 82, 12); disc(c, '#f6f6f6', 86, 82, 12); line(c, '#ffffff', 5, [20, 20, 108, 100]); word(c, 'BEFORE', 64, 112, 13, '#2a2430'); }
      if (k === 4) { fill(c, '#2a2430', 42, 34, 46, 46); line(c, '#ffffff', 4, [42, 50, 88, 46]); line(c, '#ffffff', 4, [42, 66, 88, 62]); disc(c, '#ffe27a', 52, 72, 6); word(c, 'AFTER', 64, 104, 15, '#2a2430'); }
      for (i = 0; i < 40; i++) fill(c, 'rgba(255,255,255,0.12)', (i * 37) % S, (i * 53) % S, 5, 5);
    };
  }
  for (q = 1; q <= 4; q++) painter('mg_mural' + q, mural(q));
  painter('mg_poster1', function (c) { fill(c, '#f6e9cf', 0, 0, S, S); fill(c, '#d8322a', 0, 0, S, 26); word(c, 'WANTED', 64, 14, 19, '#ffffff'); disc(c, '#5a4a6a', 64, 62, 24); disc(c, '#f6e9cf', 64, 62, 14); word(c, 'MY OTHER SOCK', 64, 100, 12, '#2a2430'); word(c, 'NO QUESTIONS', 64, 116, 11, '#d8322a'); });
  painter('mg_poster2', function (c) { fill(c, '#8ad0d8', 0, 0, S, S); word(c, 'LOST IN THE WASH', 64, 14, 11, '#1a3a4a'); for (var k = 0; k < 7; k++) { c.save(); c.translate(20 + (k % 4) * 29, 44 + Math.floor(k / 4) * 40); c.rotate(k * 0.4 - 0.6); fill(c, ['#d8322a', '#f6c21e', '#5cbf3a', '#8248d4', '#f0609c', '#2a5fd0', '#f4ead4'][k], -5, -13, 10, 22); fill(c, ['#d8322a', '#f6c21e', '#5cbf3a', '#8248d4', '#f0609c', '#2a5fd0', '#f4ead4'][k], -5, 5, 18, 9); c.restore(); } word(c, 'ONE OF EACH', 64, 118, 12, '#1a3a4a'); });
  function puddle(k) {
    return function (c) {
      var r = seeded(k * 41); clear(c);
      c.beginPath();
      for (var i = 0; i <= 28; i++) { var t = i * TAU / 28, rr = 49 + 9 * Math.sin(t * 3 + k) + 5 * Math.sin(t * 5 + k * 2), x = 64 + Math.cos(t) * rr, y = 64 + Math.sin(t) * rr * 0.96; if (i) c.lineTo(x, y); else c.moveTo(x, y); }
      c.closePath(); c.save(); c.clip();
      var g = c.createLinearGradient(0, 0, S, S); g.addColorStop(0, 'rgba(255,206,150,0.86)'); g.addColorStop(0.5, 'rgba(150,200,232,0.86)'); g.addColorStop(1, 'rgba(90,140,200,0.86)');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      if (k !== 2) ['rgba(255,90,170,0.4)', 'rgba(255,220,70,0.4)', 'rgba(90,240,170,0.4)', 'rgba(80,170,255,0.42)', 'rgba(170,100,255,0.42)'].forEach(function (col, j) { c.strokeStyle = col; c.lineWidth = 6; c.beginPath(); c.ellipse(52 + k * 6, 68, 12 + j * 6, 7 + j * 5, 0.5, 0, TAU); c.stroke(); });
      for (i = 0; i < 5; i++) fill(c, 'rgba(255,255,255,0.55)', 14 + r() * 80, 14 + r() * 96, 10 + r() * 22, 2.4);
      c.restore(); c.strokeStyle = 'rgba(40,20,30,0.35)'; c.lineWidth = 3; c.stroke();
    };
  }
  for (q = 1; q <= 3; q++) painter('mg_puddle' + q, puddle(q));
  painter('mg_culvert', function (c) {
    fill(c, '#8a8f9a', 0, 0, S, S); for (var y = 0; y < 8; y++) for (var x = -1; x < 6; x++) { c.strokeStyle = 'rgba(30,24,40,0.4)'; c.lineWidth = 2; c.strokeRect(x * 24 + (y % 2) * 12, y * 16, 24, 16); }
    c.fillStyle = '#100c18'; c.beginPath(); c.moveTo(16, S); c.lineTo(16, 64); c.arc(64, 64, 48, Math.PI, 0); c.lineTo(112, S); c.fill();
    var g = c.createLinearGradient(0, 40, 0, S); g.addColorStop(0, 'rgba(40,120,110,0)'); g.addColorStop(1, 'rgba(70,220,180,0.7)'); c.fillStyle = g; c.fillRect(22, 60, 84, 68);
  });
  /* The side of a shopping trolley: wire, and daylight through it. */
  painter('mg_trolley', function (c) {
    clear(c);
    for (var k = 0; k <= 9; k++) { fill(c, '#dfe7ee', k * 14, 0, 3.4, S); fill(c, '#8a98a6', k * 14 + 3.4, 0, 1.4, S); }
    for (k = 0; k <= 5; k++) { fill(c, '#dfe7ee', 0, k * 25, S, 3.6); fill(c, '#8a98a6', 0, k * 25 + 3.6, S, 1.4); }
  });

  // ============================================================= sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('rr_mg_klaxon', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 420, function () {
          this.tone({ type: 'sawtooth', freq: 196, freqEnd: 262, dur: 0.3, gain: 0.07 * vol });
          this.tone({ type: 'square', freq: 98, freqEnd: 131, dur: 0.3, gain: 0.05 * vol });
        });
      }
    });
    GA.register('rr_mg_hum', function (vol) {
      this.tone({ type: 'sawtooth', freq: 55, freqEnd: 62, dur: 1.3, gain: 0.06 * vol });
      this.tone({ type: 'sine', freq: 110, freqEnd: 124, dur: 1.3, gain: 0.07 * vol });
      this.tone({ type: 'sine', freq: 440, freqEnd: 494, dur: 1.2, gain: 0.015 * vol });
    });
    GA.register('rr_mg_tick', function (vol) {
      this.tone({ type: 'square', freq: 990, dur: 0.05, gain: 0.05 * vol });
      this.tone({ type: 'sine', freq: 330, dur: 0.09, gain: 0.05 * vol });
    });
    GA.register('rr_mg_fire', function (vol) {
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 520, dur: 0.42, gain: 0.12 * vol });
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 3600, dur: 0.5, gain: 0.12 * vol });
      this.later(380, function () {
        this.tone({ type: 'square', freq: 150, freqEnd: 52, dur: 0.5, gain: 0.2 * vol });
        this.noise({ filter: 'bandpass', freq: 2600, freqEnd: 700, dur: 0.5, gain: 0.2 * vol });
        this.tone({ type: 'triangle', freq: 1240, freqEnd: 1180, dur: 1.1, gain: 0.05 * vol });
      });
    });
    GA.register('rr_mg_winch', function (vol) {
      for (var i = 0; i < 5; i++) {
        this.later(i * 120, function () { this.tone({ type: 'square', freq: 140 + Math.random() * 20, freqEnd: 100, dur: 0.05, gain: 0.05 * vol }); });
      }
      this.tone({ type: 'sawtooth', freq: 88, freqEnd: 104, dur: 0.7, gain: 0.03 * vol });
    });
    GA.register('rr_mg_land', function (vol) {
      this.tone({ type: 'square', freq: 110, freqEnd: 40, dur: 0.35, gain: 0.22 * vol });
      this.noise({ filter: 'lowpass', freq: 1400, freqEnd: 200, dur: 0.6, gain: 0.2 * vol });
      this.later(160, function () { this.noise({ filter: 'bandpass', freq: 3000, freqEnd: 1800, dur: 0.3, gain: 0.08 * vol }); });
    });
    GA.register('rr_mg_chain', function (vol) {
      for (var i = 0; i < 6; i++) {
        this.later(i * 60, function () { this.noise({ filter: 'bandpass', freq: 3400 - Math.random() * 900, dur: 0.05, gain: 0.14 * vol }); });
      }
      this.later(380, function () { this.tone({ type: 'sine', freq: 1200, freqEnd: 160, dur: 0.7, gain: 0.08 * vol }); });
    });
    GA.register('rr_mg_crunch', function (vol) {
      this.noise({ filter: 'lowpass', freq: 2200, freqEnd: 160, dur: 0.55, gain: 0.24 * vol });
      for (var i = 0; i < 4; i++) {
        this.later(60 + i * 70, function () { this.noise({ filter: 'bandpass', freq: 2400, dur: 0.05, gain: 0.12 * vol }); });
      }
    });
    GA.register('rr_mg_lever', function (vol) {
      this.tone({ type: 'square', freq: 240, freqEnd: 120, dur: 0.08, gain: 0.12 * vol });
      this.later(110, function () { this.tone({ type: 'square', freq: 180, freqEnd: 90, dur: 0.1, gain: 0.12 * vol }); });
    });
    GA.register('rr_mg_bark', function (vol) {
      [0, 190].forEach(function (ms, i) {
        this.later(ms, function () {
          this.tone({ type: 'sawtooth', freq: 360 - i * 30, freqEnd: 170, dur: 0.1, gain: 0.09 * vol });
          this.noise({ filter: 'bandpass', freq: 900, dur: 0.08, gain: 0.08 * vol });
        });
      }, this);
    });
    GA.register('rr_mg_honk', function (vol) {
      this.tone({ type: 'sawtooth', freq: 392, freqEnd: 380, dur: 0.16, gain: 0.05 * vol });
      this.tone({ type: 'square', freq: 311, freqEnd: 300, dur: 0.16, gain: 0.04 * vol });
      this.later(230, function () { this.tone({ type: 'sawtooth', freq: 392, freqEnd: 330, dur: 0.5, gain: 0.05 * vol }); this.tone({ type: 'square', freq: 311, freqEnd: 250, dur: 0.5, gain: 0.04 * vol }); });
    });
    GA.register('rr_mg_organ', function (vol) {
      // the only tune it knows, on whatever exhausts are in tune today
      [[262, 0], [330, 260], [392, 520], [523, 780], [494, 1180], [392, 1440], [440, 1700], [349, 2100], [392, 2500]].forEach(function (n) {
        this.later(n[1], function () {
          this.tone({ type: 'square', freq: n[0] / 2, dur: 0.34, gain: 0.022 * vol });
          this.tone({ type: 'sawtooth', freq: n[0], freqEnd: n[0] * 1.004, dur: 0.3, gain: 0.02 * vol });
          this.noise({ filter: 'bandpass', freq: n[0] * 2, dur: 0.1, gain: 0.014 * vol });
        });
      }, this);
    });
    GA.register('rr_mg_band', function (vol) {
      [0, 240, 480, 720, 960, 1200].forEach(function (ms, i) {
        this.later(ms, function () {
          if (i % 2 === 0) this.tone({ type: 'sine', freq: 110, freqEnd: 50, dur: 0.16, gain: 0.13 * vol });
          else this.noise({ filter: 'highpass', freq: 3600, dur: 0.07, gain: 0.07 * vol });
          this.tone({ type: 'square', freq: [196, 196, 247, 294, 247, 220][i], dur: 0.16, gain: 0.02 * vol });
        });
      }, this);
    });
    GA.register('rr_mg_whale', function (vol) {
      this.tone({ type: 'sine', freq: 180, freqEnd: 330, dur: 1.5, gain: 0.05 * vol });
      this.later(1300, function () { this.tone({ type: 'sine', freq: 320, freqEnd: 120, dur: 1.9, gain: 0.05 * vol }); this.noise({ filter: 'bandpass', freq: 5200, dur: 0.4, gain: 0.012 * vol }); });
    });
    GA.register('rr_mg_shred', function (vol) {
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 500, dur: 1.1, gain: 0.1 * vol });
      for (var i = 0; i < 6; i++) this.later(i * 150, function () { this.noise({ filter: 'bandpass', freq: 1500 + Math.random() * 1400, dur: 0.06, gain: 0.12 * vol }); });
    });
    GA.register('rr_mg_pour', function (vol) {
      this.noise({ filter: 'lowpass', freq: 600, freqEnd: 260, dur: 2.2, gain: 0.12 * vol });
      this.noise({ filter: 'highpass', freq: 5200, dur: 2.0, gain: 0.03 * vol });
    });
    GA.register('rr_mg_buzz', function (vol) {
      this.tone({ type: 'sawtooth', freq: 100, dur: 0.14, gain: 0.03 * vol });
      this.noise({ filter: 'highpass', freq: 4800, dur: 0.06, gain: 0.05 * vol });
    });
    GA.register('rr_mg_robot', function (vol) {
      [0, 130, 300].forEach(function (ms, i) { this.later(ms, function () { this.tone({ type: 'square', freq: [220, 330, 277][i], freqEnd: [260, 300, 200][i], dur: 0.13, gain: 0.04 * vol }); }); }, this);
      this.noise({ filter: 'bandpass', freq: 400, dur: 0.5, gain: 0.05 * vol });
    });
    GA.register('rr_mg_snap', function (vol) {
      this.noise({ filter: 'highpass', freq: 5000, dur: 0.04, gain: 0.12 * vol });
      this.later(60, function () { this.noise({ filter: 'highpass', freq: 3000, dur: 0.07, gain: 0.08 * vol }); });
    });
    GA.register('rr_mg_bubbles', function (vol) {
      for (var i = 0; i < 6; i++) this.later(i * 90 + Math.random() * 40, function () { this.tone({ type: 'sine', freq: 500 + Math.random() * 500, freqEnd: 900 + Math.random() * 600, dur: 0.06, gain: 0.03 * vol }); });
    });
  }

  // ========================================================= the twist
  /* What the crane is up to, as the last message from the server had it,
     with this screen's own clock run on from there.  The Game View's half
     of the twist fills it in; the crane (a rig, further down) is drawn from
     it -- and stands idling, swinging slowly, where there is no race (the
     world page, a picture). */
  var LIFT_UP = 1.5, LIFT_CARRY = 2.4, LIFT_DOWN = 1.5, LIFT_T = LIFT_UP + LIFT_CARRY + LIFT_DOWN, LIFT_H = 27;
  var crane = { phase: 'idle', aim: '', left: 0, next: 0, at: 0, flight: null, target: null, seen: false, firedAt: -99,
                fooledAt: -99, fooledP: null, hide: 0 };
  function clock() { return performance.now() / 1000; }
  function powerLeft() { return crane.phase === 'power' ? Math.max(0, crane.left - (clock() - crane.at)) : 0; }
  function flightT() { return crane.flight ? crane.flight.t + (clock() - crane.at) : 0; }
  /* How high off its rails a carried cart is, ``t`` seconds into the lift. */
  function liftHeight(t) {
    if (t <= 0 || t >= LIFT_T) return 0;
    if (t < LIFT_UP) return LIFT_H * smooth(t / LIFT_UP);
    if (t < LIFT_UP + LIFT_CARRY) return LIFT_H + Math.sin((t - LIFT_UP) * 2.4) * 0.8;
    return LIFT_H * (1 - smooth((t - LIFT_UP - LIFT_CARRY) / LIFT_DOWN));
  }

  var Twists = global.RailTwists || (global.RailTwists = {});
  Twists.magnet = function (ctx) {
    var CAB_R = 5.4, CHAIN_R = 9.0, MAG_POWER = 9.0;
    var cabs = [], covers = {}, hub = [0, 0, 0], nearR = 74, farR = 264, chain = {}, rest = 0, team = '', wait = 0;
    var tickAt = 0, humAt = 0, winchAt = 0, sparks = [], cubes = [], chainRing = {};

    function load(map) {
      var mk = (map && map.markers) || {}, spec = (mk.extra || {}).magnet || {};
      cabs = ((mk.points || {}).cab || []).map(function (m) { return { p: m.p, name: m.name, side: m.side }; });
      covers = spec.covers || {}; hub = spec.crane || [0, 0, 0]; nearR = spec.near || 74; farR = spec.far || 264;
      crane.phase = 'idle'; crane.flight = null; crane.target = null; crane.aim = ''; crane.seen = true; sparks = []; cubes = [];
      // A cart the magnet has is drawn where the magnet has it: the one
      // place along its line that is the cart's own (ctx.shown) is lifted
      // and turned a little; anywhere else along the line is where it was.
      var lanes = ctx.lanes();
      Object.keys(lanes).forEach(function (k) {
        var path = lanes[k], plain = path.at;
        path.at = function (d) {
          var a = plain.call(path, d);
          if (crane.flight && crane.flight.lane === k && d === ctx.shown(ctx.teamOfLane(k))) {
            var t = flightT(), h = liftHeight(t);
            a[3] += h;
            a[2] += Math.sin(t * 2.1) * 0.16 * Math.min(1, h / 8);
            a[4] = Math.sin(t * 2.7 + 1) * 0.1 * Math.min(1, h / 8);
          }
          return a;
        };
      });
    }

    function apply(tw) {
      var m = tw.magnet;
      if (!m) return;
      crane.phase = m.phase; crane.aim = m.aim || ''; crane.left = m.left || 0; crane.next = m.next || 0; crane.at = clock();
      crane.flight = m.phase === 'lift' ? m.flight || crane.flight : null;
      chain = m.chain || {}; rest = m.rest || 0; team = m.team || ''; wait = m.wait || 0;
    }
    function since() { return clock() - crane.at; }
    function chainOn(t) { var c = chain[t]; return c ? Math.max(0, c[0] - since()) : 0; }
    function chainCool(t) { var c = chain[t]; return c ? Math.max(0, c[1] - since()) : 0; }
    function open(lane, d, at) {
      var rows = covers[lane] || [];
      for (var i = 0; i < rows.length; i++) if (d >= rows[i][0] && d <= rows[i][1]) return false;
      var r = Math.hypot(at[0] - hub[0], at[1] - hub[2]);
      return r > nearR && r < farR;
    }
    function name(t) { return ctx.esc(ctx.arena.teamName(t)); }
    function rivalLane() { return ctx.myLane() === 'a' ? 'b' : 'a'; }

    function draw(renderer, time, dt) {
      var me = ctx.client.local.pos, mine = ctx.myLane(), lane = crane.aim, t = clock(), i;
      var tm = lane ? ctx.teamOfLane(lane) : '', at = tm ? ctx.cartPos(tm) : null, d = tm ? ctx.shown(tm) : 0;
      crane.target = at ? [at[0], at[3], at[1], at[2]] : null;
      crane.hide = at && !open(lane, d, at) ? 1 : 0;
      var left = powerLeft();
      if (crane.phase === 'power' && at) {
        // the ring: violet, closing, a beam down the middle of it
        var k = clamp(1 - left / MAG_POWER, 0, 1), R = 26 - 19 * smooth(k), near = flat(me, [at[0], 0, at[1]]);
        var beat = 0.5 + 0.5 * Math.sin(time * (5 + k * 14)), hid = crane.hide, y = at[3] + 0.5, n = 20;
        for (i = 0; i < n; i++) {
          var a = i * TAU / n + time * (0.5 + k * 1.6), x = at[0] + Math.sin(a) * R, z = at[1] + Math.cos(a) * R;
          renderer.pushRaw('box', x, y + 0.2, z, 0, a, 0, R * 0.2, 0.5, 1.0, hid ? [0.55, 0.52, 0.62] : [0.66, 0.34 + 0.2 * beat, 1], hid ? 0.5 : 0.95, 0, 2, 0.9, null);
          if (i % 2 && !hid) {
            var v = (time * 0.9 + i * 0.37) % 1;
            renderer.pushRaw('box', x, y + v * 16, z, v * 5, a, v * 3, 0.5, 0.5, 0.5, [0.8, 0.6, 1], 1 - v, 0, 2, 0.9, null);
          }
        }
        renderer.pushRaw('cyl', at[0], y - 0.1, at[1], 0, 0, 0, R * 2, 0.08, R * 2, [0.62, 0.32, 1], hid ? 0.05 : 0.10 + 0.12 * beat, 0, 2, 0.6, null);
        if (!hid) {
          renderer.pushRaw('cyl', at[0], at[3] + 26, at[1], 0, 0, 0, R * 0.55, 52, R * 0.55, [0.7, 0.45, 1], 0.05 + 0.07 * k * beat, 0, 2, 0.8, null);
          renderer.pushRaw('cyl', at[0], at[3] + 26, at[1], 0, 0, 0, R * 0.2, 52, R * 0.2, [0.9, 0.8, 1], 0.06 + 0.12 * k * beat, 0, 2, 0.9, null);
        }
        if (t - humAt > 1.15) { humAt = t; ctx.client.audio.play('rr_mg_hum', { volume: clamp(1.1 - near / 150, 0.12, 0.8) }); }
        if (left < 4.6 && t - tickAt > Math.max(0.16, left * 0.16)) { tickAt = t; ctx.client.audio.play('rr_mg_tick', { volume: lane === mine ? 0.7 : 0.3 }); }
      }
      if (crane.phase === 'lift' && at) {
        for (i = 0; i < 9; i++) {
          // what is not bolted down goes up after it
          var u = (time * 0.8 + i / 9) % 1, b = i * 2.4 + time * 2;
          renderer.pushRaw(i % 3 ? 'box' : 'cyl', at[0] + Math.sin(b) * (7 - u * 5), at[3] - liftHeight(flightT()) + 1 + u * (liftHeight(flightT()) + 3), at[1] + Math.cos(b) * (7 - u * 5),
                           u * 9 + i, b, u * 6, 0.9, 0.5, 0.9, [[0.9, 0.9, 0.95], [0.9, 0.5, 0.2], [0.3, 0.8, 0.8]][i % 3], 1, 0, 1, 0, null);
        }
        if (t - winchAt > 0.72) { winchAt = t; ctx.client.audio.play('rr_mg_winch', { volume: clamp(0.9 - flat(me, [at[0], 0, at[1]]) / 190, 0.08, 0.6) }); }
      }
      // the chain on each cart: a red handle on a length of it, swinging;
      // a shell of light round a cart that has just been degaussed
      ['red', 'blue'].forEach(function (tt) {
        var c = ctx.cartPos(tt);
        if (!c) return;
        var s = Math.sin(c[2]), co = Math.cos(c[2]), on = chainOn(tt), sw = Math.sin(time * 2.6 + c[0]) * 0.18;
        for (var sd = -1; sd <= 1; sd += 2) {
          var hx = c[0] + co * 2.75 * sd - s * 1.6, hz = c[1] - s * 2.75 * sd - co * 1.6;
          for (var q = 0; q < 4; q++) renderer.pushRaw('box', hx + sw * q * 0.14, c[3] + 4.9 - q * 0.52, hz, 0, c[2] + (q % 2) * 1.57, 0, 0.22, 0.5, 0.1, [0.78, 0.8, 0.84], 1, 0, 1, 0, null);
          renderer.pushRaw('box', hx + sw * 0.6, c[3] + 2.75, hz, 0, c[2], sw, 0.26, 0.42, 1.0, on > 0 ? [0.4, 1, 0.9] : [0.95, 0.2, 0.16], 1, 0, on > 0 ? 2 : 0, 0, null);
        }
        if (on > 0) {
          var pu = 1 + 0.05 * Math.sin(time * 16);
          renderer.pushRaw('sph', c[0], c[3] + 3.6, c[1], 0, time, 0, 12 * pu, 10 * pu, 12 * pu, [0.45, 1, 0.92], 0.14 + 0.08 * Math.sin(time * 9), 0, 2, 0.8, null);
          for (q = 0; q < 5; q++) { var w = time * 5 + q * 1.26; renderer.pushRaw('box', c[0] + Math.sin(w) * 5.4, c[3] + 2 + (q % 3) * 2, c[1] + Math.cos(w) * 5.4, w, w, 0, 0.3, 0.3, 1.5, [0.7, 1, 0.95], 0.9, 0, 2, 1, null); }
        }
        // ours, and the ring is on it: where to stand
        if (crane.phase === 'power' && ctx.teamOfLane(crane.aim) === tt && ctx.laneOf()[tt] === mine && chainCool(tt) <= 0) {
          var bob = Math.sin(time * 5) * 0.5, go = left < 5.6;
          renderer.pushRaw('cone', c[0], c[3] + 13.4 + bob, c[1], Math.PI, 0, 0, 2.2, 2.6, 2.2, go ? [0.4, 1, 0.85] : [1, 0.8, 0.3], 0.95, 0, 2, 0.8, null);
          renderer.pushRaw('cyl', c[0], c[3] + 0.6, c[1], 0, 0, 0, CHAIN_R * 2, 0.08, CHAIN_R * 2, go ? [0.4, 1, 0.85] : [1, 0.8, 0.3], 0.16 + 0.1 * Math.sin(time * 8), 0, 2, 0.5, null);
        }
      });
      // the cabs: a ring where the levers are, a marker over one worth running for
      cabs.forEach(function (cab) {
        var use = crane.phase !== 'lift' && crane.aim !== rivalLane(), dist = flat(me, cab.p), pz = 0.5 + 0.5 * Math.sin(time * 4);
        if (dist < 90) renderer.pushRaw('cyl', cab.p[0], cab.p[1] - 0.42, cab.p[2], 0, 0, 0, CAB_R * 2, 0.08, CAB_R * 2, use ? [0.7, 0.45, 1] : [0.45, 0.45, 0.5], 0.14 + 0.14 * pz, 0, 2, 0.5, null);
        if (use && crane.phase === 'power') {
          var bb = Math.sin(time * 3) * 0.7;
          renderer.pushRaw('cone', cab.p[0], cab.p[1] + 19 + bb, cab.p[2], Math.PI, 0, 0, 3, 3.4, 3, [0.72, 0.45, 1], 0.95, 0, 2, 0.8, null);
          renderer.pushRaw('cyl', cab.p[0], cab.p[1] + 40, cab.p[2], 0, 0, 0, 1.0, 38, 1.0, [0.72, 0.45, 1], 0.24, 0, 2, 0.6, null);
        }
      });
      // the cars it got instead
      cubes = cubes.filter(function (c) {
        c.t += dt;
        if (c.t > 9) return false;
        var fall = c.t < 0.75 ? 34 * (1 - (c.t / 0.75) * (c.t / 0.75)) : Math.max(0, Math.sin((c.t - 0.75) * 9) * 1.4 * Math.exp(-(c.t - 0.75) * 5));
        var fade = c.t > 7 ? 1 - (c.t - 7) / 2 : 1, sz = 5.2;
        if (c.t >= 0.75 && !c.hit) { c.hit = true; ctx.client.audio.play('rr_mg_crunch', { volume: clamp(1.1 - flat(me, c.p) / 130, 0.1, 0.9) }); burst(c.p, 14, [0.8, 0.7, 0.62]); }
        var dec = global.Textures ? global.Textures.decal('mg_cube' + c.k) : null;
        renderer.pushRaw('box', c.p[0], c.p[1] + sz * 0.45 + fall, c.p[2], c.t < 0.75 ? c.t * 2 : 1.5, c.k, 0.08, sz, sz * 0.9 * fade, sz, c.c, 1, 0, 0, 0, dec, true);
        return true;
      });
      sparks = sparks.filter(function (p) {
        p.t += dt;
        if (p.t > p.l) return false;
        var v = p.t / p.l;
        p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.vy -= 26 * dt;
        renderer.pushRaw('box', p.x, p.y, p.z, v * 7, v * 5, 0, 0.5 * (1 - v) + 0.1, 0.5 * (1 - v) + 0.1, 0.5 * (1 - v) + 0.1, p.c, 1 - v * 0.6, 0, 2, 0.8, null);
        return true;
      });
      if (sparks.length > 150) sparks.splice(0, sparks.length - 150);
    }
    function burst(p, n, c) {
      for (var i = 0; i < n; i++) {
        var a = Math.random() * TAU, s = 5 + Math.random() * 12;
        sparks.push({ x: p[0], y: p[1] + 2, z: p[2], vx: Math.cos(a) * s, vy: 6 + Math.random() * 14, vz: Math.sin(a) * s, t: 0, l: 0.5 + Math.random() * 0.6, c: c });
      }
    }

    function here(p) {
      var me = ctx.client.myTeam, i;
      for (i = 0; i < cabs.length; i++) {
        if (flat(p, cabs[i].p) > CAB_R || Math.abs(p[1] - cabs[i].p[1]) > 4) continue;
        if (crane.phase === 'lift') return { k: 'x', text: 'The magnet has its hands full' };
        if (crane.aim === rivalLane()) return { k: 'x', text: 'The crane is aimed at THEIR cart &bull; hold the cab' };
        if (rest - since() > 0) return { k: 'x', text: 'The levers are settling...' };
        return { k: 'crane', text: crane.phase === 'power' ? 'Hold <b>E</b> to swing the magnet onto THEIR cart!' : 'Hold <b>E</b> to aim the great crane at their cart' };
      }
      var at = ctx.cartPos(me);
      if (crane.phase === 'power' && crane.aim === ctx.myLane() && at && Math.hypot(at[0] - p[0], at[1] - p[2]) <= CHAIN_R) {
        var cool = chainCool(me), on = chainOn(me);
        if (on > 0) return { k: 'x', text: 'Degaussed for ' + Math.ceil(on) + 's' };
        if (cool > 0) return { k: 'x', text: 'The degauss chain is winding back (' + Math.ceil(cool) + 's)' };
        return { k: 'chain', text: powerLeft() > 5.8 ? 'Wait for it... hold <b>E</b> to pull the degauss chain as the ring closes' : 'NOW! Hold <b>E</b> to pull the degauss chain' };
      }
      return null;
    }

    function hud() {
      var who = crane.aim ? name(ctx.teamOfLane(crane.aim)) : '';
      if (crane.phase === 'power') {
        return '<b>MAGNET</b> &bull; the ring is closing on ' + who + ' &bull; <b>' + Math.ceil(powerLeft()) + 's</b>' + (crane.hide ? ' (under cover)' : '');
      }
      if (crane.phase === 'lift') return 'The magnet has ' + who + "'s cart <b>in the air</b>";
      if (wait) return 'The crane is waiting for ' + who + ' to come out from under the roof';
      var nx = Math.max(0, crane.next - since());
      return (crane.aim && team ? 'The crane is aimed at <b>' + who + '</b>' : 'Nobody has the crane') + (nx > 0 && nx < 90 ? ' &bull; it powers up in ' + Math.ceil(nx) + 's' : '');
    }

    function message(msg) {
      if (msg.k !== 'magnet') return false;
      var me = ctx.client.myTeam, mine = ctx.myLane(), ours = msg.lane === mine, by = ctx.esc(msg.by || '');
      if (msg.state === 'power') {
        ctx.say('mag', ours ? 'THE MAGNET IS ON US!' : 'THE MAGNET IS ON THEM', ours ? 'bad' : 'go', 'rr_mg_klaxon',
                ours ? 'Get under a roof, take a cab, or pull the chain as it fires' : 'Hold the cabs &bull; do not let them swing it back');
      } else if (msg.state === 'aim') {
        ctx.client.audio.play('rr_mg_lever', { volume: 0.6 });
        if (msg.on) ctx.say('mag', ours ? 'THEY SWUNG IT AT US!' : 'SWUNG IT AT THEM!', ours ? 'bad' : 'go', null, by + (msg.team === me ? ' has the crane' : ' took the crane'));
        else if (msg.team === me) ctx.say('mag', 'CRANE AIMED AT THEM', 'go', null, by + ' took a cab');
        else ctx.say('mag', 'THEY AIMED THE CRANE AT US', 'bad', null, 'Take a control cab to aim it back');
      } else if (msg.state === 'grab') {
        crane.firedAt = clock();
        ctx.client.audio.play('rr_mg_fire', { volume: 0.8 });
        ctx.say('mag', ours ? 'IT HAS OUR CART!' : 'GOT THEIR CART!', ours ? 'bad' : 'go', null, ours ? 'It is carrying it back up the line' : (by ? by + ' aimed it &bull; now push!' : 'Now push!'));
        if (ctx.arena.flashScreen) ctx.arena.flashScreen('rgba(170,90,255,0.28)', 300);
      } else if (msg.state === 'down') {
        var c = ctx.cartPos(msg.team);
        if (c) { ctx.client.audio.play('rr_mg_land', { volume: clamp(1.1 - flat(ctx.client.local.pos, [c[0], 0, c[1]]) / 150, 0.1, 0.9) }); burst([c[0], c[3], c[1]], 12, [1, 0.8, 0.5]); }
        if (ours) ctx.say('mag', 'CART DOWN', 'go', null, 'Get back to it and push');
      } else if (msg.state === 'chain') {
        ctx.client.audio.play('rr_mg_chain', { volume: msg.team === me ? 0.8 : 0.35 });
        if (msg.team === me) ctx.say('mag', msg.early ? 'DEGAUSSED... TOO EARLY?' : 'DEGAUSSED!', msg.early ? 'bad' : 'go', null, by + ' pulled the chain');
      } else if (msg.state === 'fooled') {
        crane.firedAt = crane.fooledAt = clock(); crane.fooledP = msg.p;
        ctx.client.audio.play('rr_mg_fire', { volume: 0.6 });
        var cols = [[0.85, 0.2, 0.17], [0.95, 0.44, 0.12], [0.16, 0.72, 0.88], [0.36, 0.75, 0.23]], k = 1 + Math.floor((Math.abs(msg.p[0]) * 7) % 4);
        cubes.push({ p: msg.p, t: -0.5, k: k, c: cols[k - 1] });
        ctx.say('mag', ours ? 'IT GOT A HATCHBACK!' : 'THEY FOOLED IT', ours ? 'go' : 'bad', null, ours ? by + ' pulled the chain in time' : 'Chain pulled &bull; it dropped a crushed car');
      } else if (msg.state === 'covered') {
        crane.firedAt = clock();
        ctx.client.audio.play('rr_mg_fire', { volume: 0.3 });
        ctx.say('mag', ours ? 'SAFE UNDER COVER' : 'IT COULD NOT SEE THEM', ours ? 'go' : 'bad', null, ours ? 'The roof took it' : 'They were under a roof');
      }
      return true;
    }

    return {
      load: load, apply: apply, draw: draw, here: here, hud: hud, message: message,
      held: function (reason) { return reason === 'magnet' ? 'IN THE AIR' : ''; },
      labels: { crane: 'Swinging the great crane', chain: 'Pulling the degauss chain' },
      carryName: function (kind) { return kind; }
    };
  };

  /* Somebody in the pen's frame: one of the map's mannequins
     (static/js/game/mannequin.js), in whatever hat and kit ``o`` says and
     doing whatever its pose says.  Without that module there is nobody to
     draw, rather than somebody drawn wrong. */
  function person(pen, f, o) {
    var M = global.Mannequin;
    return M && o ? M.draw(pen, f, o) : null;
  }
  function merge() {
    var out = {};
    for (var i = 0; i < arguments.length; i++) for (var k in (arguments[i] || {})) out[k] = arguments[i][k];
    return out;
  }

  // ============================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash;
    var NEON = { m: 'neon' }, METAL = { m: 'metal' };
    var CARS = ['#d8322a', '#f0701e', '#f6c21e', '#5cbf3a', '#17a598', '#2ab8e0', '#2a5fd0', '#8248d4', '#f0609c', '#f4ead4'];
    var YAW = { 'z+': 0, 'z-': Math.PI, 'x+': Math.PI / 2, 'x-': -Math.PI / 2 };

    function players(ctx) { return ctx && ctx.players ? ctx.players() : []; }
    function nearest(ctx, at) {
      var best = null, bd = 1e9;
      players(ctx).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - at[0], pl.pos[2] - at[2]);
        if (d < bd) { bd = d; best = pl; }
      });
      return { p: best, d: bd };
    }
    /* A sound now and then, only for somebody near enough to care. */
    function every(ctx, st, t, at, r, gap, name, vol) {
      if (!ctx || !ctx.sound || t < (st.next || 0)) return;
      if (nearest(ctx, at).d > r) { st.next = t + 1; return; }
      st.next = t + gap * (0.8 + 0.5 * h1(Math.floor(t)));
      ctx.sound(name, at, vol);
    }
    function wrap(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }
    function ease(v, want, rate, dt) { return v + (want - v) * (1 - Math.exp(-rate * dt)); }
    function mixc(a, b, k) { return a + (b - a) * k; }
    function hex(r, g, b) { function q(v) { v = Math.round(clamp(v, 0, 1) * 255); return (v < 16 ? '0' : '') + v.toString(16); } return '#' + q(r) + q(g) + q(b); }

    // ---------------------------------------------------- the great crane
    /* The jib, the counter-jib and everything they carry, turning on the
       cathedral's tower.  Where there is a race it goes where the twist says
       (``crane``, above): over the cart it is aimed at, down as the ring
       closes, and up and away with it.  Otherwise it takes a slow look round
       the whole yard. */
    Rigs.register('mg_crane', function (spec) {
      var P = spec.p, JIB = 272, yaw = 0.9, rad = 150, hgt = 88, glow = 0.25, lastYaw = yaw, sway = 0, swayV = 0, drum = 0, wake = null;
      var stuck = [];
      for (var i = 0; i < 13; i++) {
        var a = h1(i + 3) * TAU, r = Math.sqrt(h1(i + 31)) * 7.4;
        stuck.push({ x: Math.cos(a) * r, z: Math.sin(a) * r, s: 0.8 + h1(i + 7) * 1.8, c: CARS[i % 10], r: h1(i + 11) * 3, k: i % 4 });
      }
      return {
        radius: 420,
        update: function (dt, t) {
          dt = Math.min(dt, 0.1);
          var tg = crane.seen && crane.aim ? crane.target : null, wantY, wantR, wantH, sp = 0.5, ph = crane.phase;
          if (tg) {
            var dx = tg[0] - P[0], dz = tg[2] - P[2];
            wantY = Math.atan2(dx, dz); wantR = clamp(Math.hypot(dx, dz), 70, 262);
            if (ph === 'lift') { wantH = tg[1] + 9.8; sp = 6; }
            else if (ph === 'power') { wantH = lerp(tg[1] + 52, tg[1] + (crane.hide ? 46 : 19), smooth(1 - powerLeft() / 9)); sp = 1.1; }
            else { wantH = 82; sp = 0.42; }
          } else {
            wantY = t * 0.05; wantR = 168 + 62 * Math.sin(t * 0.041); wantH = 86 + 6 * Math.sin(t * 0.13); sp = 0.3;
          }
          if (!wake) { wake = 1; yaw = wantY; rad = wantR; hgt = wantH; }
          var turn = wrap(wantY - yaw), lim = (ph === 'lift' ? 9 : ph === 'power' ? 1.0 : 0.34) * dt;
          yaw += clamp(turn * Math.min(1, dt * (ph === 'lift' ? 14 : 2.2)), -lim, lim);
          rad = ph === 'lift' ? wantR : rad + clamp(wantR - rad, -46 * dt, 46 * dt);
          hgt = ease(hgt, wantH, ph === 'lift' ? 16 : sp * 2.4, dt);
          drum += dt * (Math.abs(wantH - hgt) > 0.5 ? 3 : 0.2);
          var om = wrap(yaw - lastYaw) / Math.max(dt, 1e-3); lastYaw = yaw;
          swayV += (-sway * 1.6 - swayV * 0.5 - om * 2.4) * dt; sway = clamp(sway + swayV * dt, -0.22, 0.22);
          glow = ease(glow, ph === 'power' ? 0.55 + 0.45 * (1 - powerLeft() / 9) : ph === 'lift' ? 1 : 0.22, 4, dt);
        },
        draw: function (pen, t) {
          var f = frame(P, yaw), k, z;
          // the deck it turns on, the winch house, and for a counterweight
          // the week's cars
          pen.part(f, 'box', [0, 1.0, -4], [15, 2, 30], '#474e5c', { st: 1 });
          pen.part(f, 'box', [0, 6.4, -14], [12, 9, 12], '#e07a3a', { dec: 'mg_sheet1', dw: 1 });
          pen.part(f, 'box', [0, 11.3, -14], [13, 0.9, 13], '#3a3040');
          var dr = child(f, [0, 5.0, -5.0], drum, 0, 0);
          pen.part(dr, 'cyl', [0, 0, 0], [5.4, 8, 5.4], '#8a939a', { rz: Math.PI / 2, m: 'metal' });
          for (k = 0; k < 4; k++) pen.part(dr, 'box', [0, Math.cos(k * 1.57) * 2.7, Math.sin(k * 1.57) * 2.7], [8.4, 0.5, 0.5], '#d8322a');
          // the driver's box, out on the corner (nobody is in it)
          pen.part(f, 'box', [9.6, 4.2, 5], [6, 7.4, 8], '#f6c21e');
          pen.part(f, 'box', [9.6, 5.0, 9.06], [5, 4, 0.14], '#a8f0ff', NEON);
          pen.part(f, 'box', [12.66, 5.0, 5], [0.14, 4, 6.4], '#a8f0ff', NEON);
          pen.part(f, 'box', [9.6, 8.2, 5], [6.8, 0.7, 9], '#3a3040');
          // the head frame, and the pendants off it
          for (var s = -1; s <= 1; s += 2) {
            pen.rod(Rigs.point(f, [s * 6, 2, 6]), Rigs.point(f, [0, 38, 0]), 1.3, '#f0b81e', null, 'box');
            pen.rod(Rigs.point(f, [s * 6, 2, -10]), Rigs.point(f, [0, 38, 0]), 1.3, '#f0b81e', null, 'box');
          }
          pen.part(f, 'box', [0, 38.4, 0], [3, 2.6, 3], '#d8322a');
          [[0, 14, 96], [0, 14, 196], [0, 14, 262], [0, 12, -62]].forEach(function (q) { pen.rod(Rigs.point(f, [0, 38, 0]), Rigs.point(f, q), 0.34, '#3a3040'); });
          // the jib: three chords and the lattice between them, lamps along it
          var n = 14, len = JIB / n;
          for (k = 0; k < n; k++) {
            z = 8 + k * len + len / 2;
            pen.part(f, 'box', [0, 8.8, z], [8.4, 8.4, len], '#f0b81e', { a: -1, dec: 'mg_lattice', dw: 1 });
            if (k % 2 === 1) pen.part(f, 'box', [0, 4.1, z], [1.2, 0.5, 2.2], '#fff0c0', NEON);
          }
          [[-4, 4.8], [4, 4.8], [0, 13.2]].forEach(function (q) { pen.part(f, 'box', [q[0], q[1], 8 + JIB / 2], [1.0, 1.0, JIB], '#f0b81e'); });
          pen.part(f, 'box', [0, 8.8, 8 + JIB], [9, 9, 1.4], '#d8322a', { dec: 'hazard' });
          // the counter-jib and its load
          for (k = 0; k < 3; k++) pen.part(f, 'box', [0, 7.6, -30 - k * 15], [8, 6.4, 15], '#f0b81e', { a: -1, dec: 'mg_lattice', dw: 1 });
          [[-3.8, 4.6], [3.8, 4.6], [-3.8, 10.6], [3.8, 10.6]].forEach(function (q) { pen.part(f, 'box', [q[0], q[1], -44], [0.8, 0.8, 46], '#f0b81e'); });
          for (k = 0; k < 6; k++) pen.part(f, 'box', [(k % 2 - 0.5) * 7.4, 0.6 - Math.floor(k / 2) * 5.0 + 4, -60], [7.2, 4.9, 9], CARS[(k * 3) % 10], { dec: 'mg_cube' + (1 + k % 4), dw: 1 });
          // the lamps that say how tall it is
          var on = Math.sin(t * 3) > 0.2;
          pen.part(f, 'box', [0, 40.6, 0], [1.6, 1.6, 1.6], on ? '#ff3a2a' : '#5a1a14', on ? NEON : null);
          pen.part(f, 'box', [0, 14.4, 8 + JIB], [1.6, 1.6, 1.6], on ? '#5a1a14' : '#ff3a2a', on ? null : NEON);
          // the trolley, the ropes, the hook
          pen.part(f, 'box', [0, 3.4, rad], [9, 1.8, 8], '#474e5c');
          for (s = -1; s <= 1; s += 2) pen.part(f, 'cyl', [s * 3.6, 2.6, rad], [2.2, 0.8, 2.2], '#d8322a', { rz: Math.PI / 2 });
          var top = Rigs.point(f, [0, 2.6, rad]), drop = Math.max(6, top[1] - hgt), c = frame(top, yaw);
          c = child(c, [0, 0, 0], sway * 0.5, 0, sway);
          for (s = -1; s <= 1; s += 2) pen.part(c, 'box', [s * 1.6, -drop / 2, 0], [0.34, drop, 0.34], '#2a2430');
          var g = child(c, [0, -drop, 0], 0, 0, 0), v = glow * (0.9 + 0.1 * Math.sin(t * 24));
          pen.part(g, 'box', [0, 2.4, 0], [4.4, 3.4, 3.0], '#f6c21e', { dec: 'hazard' });
          for (k = 0; k < 4; k++) { var an = k * Math.PI / 2 + 0.785; pen.rod(Rigs.point(g, [0, 1.4, 0]), Rigs.point(g, [Math.cos(an) * 7.2, -2.6, Math.sin(an) * 7.2]), 0.4, '#8a939a'); }
          // the magnet: a steel drum the size of a cottage
          pen.part(g, 'cyl', [0, -4.4, 0], [19, 3.6, 19], '#3a3f4c', METAL);
          pen.part(g, 'cyl', [0, -2.3, 0], [12, 1.2, 12], '#e0281e');
          pen.part(g, 'cyl', [0, -5.9, 0], [19.8, 1.0, 19.8], '#f6c21e');
          pen.part(g, 'cyl', [0, -6.5, 0], [17, 0.3, 17], hex(0.3 + 0.55 * v, 0.14 + 0.4 * v, 0.4 + 0.6 * v), NEON);
          for (k = 0; k < 3; k++) {
            var rr = ((t * (0.5 + glow) + k / 3) % 1);
            pen.part(g, 'torus', [0, -7 - rr * 7, 0], [17 * (1 - rr * 0.3), 1.4, 17 * (1 - rr * 0.3)], '#b47aff', { m: 'neon', a: 0.5 * glow * (1 - rr) });
          }
          if (glow > 0.3) pen.part(g, 'sph', [0, -6.4, 0], [30, 12, 30], '#a05cff', { m: 'neon', a: 0.13 * glow });
          // what has stuck to it over the years
          if (crane.phase !== 'lift') stuck.forEach(function (q) {
            var w = q.s * (1 + 0.04 * Math.sin(t * 30 + q.x) * glow);
            if (q.k === 0) pen.part(g, 'box', [q.x, -6.7 - w * 0.4, q.z], [w, w * 0.8, w * 1.4], q.c, { ry: q.r, dec: 'mg_cube2', dw: 1 });
            else if (q.k === 1) pen.part(g, 'cyl', [q.x, -6.8, q.z], [w * 1.3, 0.3, w * 1.3], '#d8dce2', { m: 'metal', rx: 0.2 });
            else if (q.k === 2) pen.part(g, 'box', [q.x, -6.7 - w * 0.8, q.z], [0.3, w * 1.8, 0.5], '#8a939a', { rz: q.r * 0.2, m: 'metal' });
            else pen.part(g, 'box', [q.x, -7.0, q.z], [w * 1.6, 0.4, 0.5], '#d87a3a', { ry: q.r });
          });
          // the floodlight under the jib, pointing where the magnet is
          if (crane.phase === 'idle') pen.part(g, 'cyl', [0, -30, 0], [22, 46, 22], '#fff0c8', { m: 'neon', a: 0.035 });
        }
      };
    });

    /* Loose metal beside the lines: it lies there, shivers as the magnet
       comes over, and when the magnet fires it goes up -- and comes down
       again. */
    Rigs.register('mg_loose', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 420,
        draw: function (pen, t) {
          var tg = crane.target, ph = crane.phase, age = clock() - crane.firedAt;
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i];
            if (pen.away(p) > 190) continue;
            var d = tg ? Math.hypot(p[0] - tg[0], p[2] - tg[2]) : 1e9, sh = ph === 'power' && d < 46 ? (1 - d / 46) * (1.4 - powerLeft() / 9) : 0, up = 0, mx = 0, mz = 0;
            if (age < 2.6 && d < 52) {
              var u = age < 0.9 ? smooth(age / 0.9) : Math.max(0, 1 - Math.pow((age - 0.9) / 1.3, 2));
              up = u * (20 + 8 * h1(i)); mx = (tg[0] - p[0]) * 0.55 * u; mz = (tg[2] - p[2]) * 0.55 * u;
            }
            var j = sh * 0.16, f = frame([p[0] + mx + Math.sin(t * 47 + i) * j, p[1] + up + Math.abs(Math.sin(t * 39 + i * 2)) * sh * 0.5, p[2] + mz + Math.cos(t * 43 + i) * j], i * 1.7 + up * 0.4);
            var tip = up ? up * 0.5 : Math.sin(t * 33 + i) * sh * 0.3;
            if (p[3] === 0) { pen.part(f, 'cyl', [0, 0.16, 0], [1.9, 0.2, 1.9], '#d8dce2', { m: 'metal', rx: tip }); pen.part(f, 'cyl', [0, 0.28, 0], [0.7, 0.14, 0.7], CARS[i % 10], { rx: tip }); }
            else if (p[3] === 1) { pen.part(f, 'box', [0, 0.16, 0], [0.28, 0.2, 2.2], '#8a939a', { m: 'metal', rx: tip }); pen.part(f, 'box', [0, 0.18, 1.0], [0.8, 0.24, 0.5], '#8a939a', { m: 'metal', rx: tip }); }
            else if (p[3] === 2) pen.part(f, 'box', [0, 0.5, 0], [1.1, 1.0, 1.5], CARS[(i * 3) % 10], { rx: tip, dec: 'mg_cube1', dw: 1 });
            else if (p[3] === 3) { for (var k = 0; k < 3; k++) pen.part(f, 'torus', [0, 0.22 + k * 0.24, 0], [1.1, 0.5, 1.1], '#c8d0d8', { m: 'metal', rx: tip }); }
            else pen.part(f, 'box', [0, 0.14, 0], [1.5, 0.12, 0.5], '#d87a3a', { ry: tip, rz: tip, m: 'metal' });
          }
        }
      };
    });

    // -------------------------------------------- by the dozen, as points
    function points(kind, far, fn) {
      Rigs.register('mg_' + kind, function (spec, ctx) {
        var pts = spec.pts || [], st = {};
        return {
          radius: 420,
          draw: function (pen, t, c2) {
            for (var i = 0; i < pts.length; i++) {
              if (pen.away(pts[i]) > far) continue;
              fn(pen, t, pts[i], i, c2 || ctx, st);
            }
          }
        };
      });
    }
    // the washing going round, behind every other door
    points('drums', 105, function (pen, t, p, i) {
      var f = frame(p, YAW[p[3]] || 0), s = (p[4] || 6) / 6, sp = t * (i % 3 === 0 ? 5.5 : 1.7) + i, g = child(f, [0, 0, 0.02], 0, 0, sp);
      pen.part(f, 'cyl', [0, 0, 0], [2.9 * s, 0.12, 2.9 * s], ['#3aa0d8', '#d8609c', '#e8a03a', '#5ac88a'][i % 4], { rx: Math.PI / 2 });
      pen.part(g, 'box', [0.5 * s, 0.35 * s, 0.1], [1.1 * s, 0.8 * s, 0.1], CARS[i % 10], { rz: 0.6 });
      pen.part(g, 'box', [-0.55 * s, 0.1 * s, 0.12], [0.8 * s, 1.1 * s, 0.1], CARS[(i * 3 + 2) % 10], { rz: -0.3 });
      pen.part(g, 'box', [0.1 * s, -0.7 * s, 0.14], [1.2 * s, 0.6 * s, 0.1], '#f6f2ea', { rz: 0.2 });
      if (pen.away(p) < 40) pen.part(f, 'box', [-0.7 * s, 0.75 * s, 0.26], [0.7 * s, 0.24 * s, 0.05], '#ffffff', { rz: 0.7, a: 0.6 });
    });
    points('candles', 90, function (pen, t, p, i) {
      var f = frame(p), k = 0.75 + 0.25 * Math.sin(t * (5 + h1(i) * 6) + i * 2);
      pen.part(f, 'cyl', [0, 0, 0], [0.9, 0.7, 0.9], '#d8dce2', METAL);
      pen.part(f, 'cyl', [0, 0.38, 0], [0.7, 0.1, 0.7], hex(1, 0.75 + 0.2 * k, 0.45 * k + 0.2), NEON);
      if (pen.near) pen.part(f, 'sph', [0, 0.9, 0], [1.7 * k, 2.0 * k, 1.7 * k], '#ffdc8a', { m: 'neon', a: 0.13 });
    });
    points('pipes', 130, function (pen, t, p, i, ctx, st) {
      // a note, and its smoke ring; the tune when somebody is there to hear it
      var beat = 0.42, n = Math.floor(t / beat), on = Math.floor(h1(n * 3 + 1) * 13) === p[3] || Math.floor(h1(n * 7 + 5) * 13) === p[3], v = (t / beat) % 1;
      var f = frame(p);
      if (on) { pen.part(f, 'cyl', [0, -0.5, 0], [1.5, 1.4, 1.5], '#ffe9a8', { m: 'neon', a: 0.8 * (1 - v) }); }
      var u = ((t * 0.5 + h1(p[3]) * 3) % 3) / 3;
      if (h1(Math.floor(t * 0.5 / 3 + h1(p[3]) * 3) + p[3]) < 0.6) pen.part(f, 'torus', [0, 0.6 + u * 7, 0.4], [1 + u * 2.4, 0.8, 1 + u * 2.4], '#f4e8dc', { a: 0.5 * (1 - u) });
      if (p[3] === 0) every(ctx, st, t, p, 46, 5.4, 'rr_mg_organ', 0.7);
    });
    points('tellies', 110, function (pen, t, p, i) {
      var f = frame(p, Math.PI), n = Math.floor(t * 0.4 + h1(i) * 5), k = Math.floor(h1(n * 5 + i) * 6), w = 2.7, h = 2.5;
      if (k < 2) {                                  // snow
        pen.part(f, 'box', [0, 0, 0], [w, h, 0.05], '#9aa4ac', NEON);
        for (var q = 0; q < 6; q++) pen.part(f, 'box', [(h1(q + Math.floor(t * 14) + i) - 0.5) * w * 0.9, (h1(q * 3 + Math.floor(t * 14)) - 0.5) * h * 0.9, 0.04], [0.5, 0.16, 0.03], q % 2 ? '#ffffff' : '#2a2a32', NEON);
      } else if (k === 2) {                         // the test card
        ['#f4ead4', '#f6c21e', '#2ab8e0', '#5cbf3a', '#f0609c', '#d8322a', '#2a5fd0'].forEach(function (c, j) { pen.part(f, 'box', [-w / 2 + (j + 0.5) * w / 7, 0, 0], [w / 7, h, 0.05], c, NEON); });
      } else if (k === 3) {                         // an eye, and it is on you
        pen.part(f, 'box', [0, 0, 0], [w, h, 0.05], '#1a2a4a', NEON); pen.part(f, 'sph', [0, 0, 0.02], [1.9, 1.2, 0.1], '#f6f2ea', NEON);
        pen.part(f, 'cyl', [Math.sin(t * 0.7 + i) * 0.4, 0, 0.08], [0.7, 0.05, 0.7], '#1a1a22', { rx: Math.PI / 2 });
      } else if (k === 4) {                         // the crane, live
        pen.part(f, 'box', [0, 0, 0], [w, h, 0.05], '#ffb87a', NEON); pen.part(f, 'box', [-0.5, -0.2, 0.04], [0.16, 2.0, 0.03], '#3a2430'); pen.part(f, 'box', [0.1, 0.7, 0.04], [1.9, 0.14, 0.03], '#3a2430'); pen.part(f, 'box', [0.4 + Math.sin(t) * 0.4, 0.1, 0.04], [0.5, 0.16, 0.03], '#a05cff', NEON);
      } else {                                      // a ball, bouncing, for ever
        pen.part(f, 'box', [0, 0, 0], [w, h, 0.05], '#16241c', NEON); pen.part(f, 'box', [Math.sin(t * 1.3 + i) * 1.1, Math.sin(t * 1.9) * 0.9, 0.04], [0.3, 0.3, 0.03], '#8fff9a', NEON);
      }
    });
    points('signals', 150, function (pen, t, p, i) {
      var f = frame(p), on = Math.floor(t * 0.7 + h1(i) * 9) % 4, col = ['#ff3a2a', '#ffb52e', '#4aff6a', '#ffb52e'][on], y = [0.95, 0, -0.95, 0][on];
      for (var s = 0; s < 4; s++) { var g = child(f, [0, 0, 0], 0, s * Math.PI / 2, 0); pen.part(g, 'box', [0, y, 0.63], [0.84, 0.84, 0.08], col, NEON); }
    });
    points('blinkers', 120, function (pen, t, p, i) {
      if (Math.sin(t * 6 + i * 1.9) < 0) return;
      pen.part(frame(p), 'box', [0, 0, 0], [1.1, 0.8, 1.1], i % 2 ? '#ff9a2a' : '#ff4a2a', NEON);
      if (pen.near) pen.part(frame(p), 'sph', [0, 0, 0], [4, 3.4, 4], '#ff9a3a', { m: 'neon', a: 0.12 });
    });
    points('clocks', 420, function (pen, t, p, i) {
      // every one of them right twice a day
      var f = frame(p, YAW[p[3]] || 0), m = -(t / 20 + i * 1.1) * 0.9, h = -(t / 240 + i * 2.3);
      pen.part(child(f, [0, 0, 0], 0, 0, m), 'box', [0, 2.2, 0.1], [0.5, 5, 0.1], '#2a2430');
      pen.part(child(f, [0, 0, 0], 0, 0, h), 'box', [0, 1.5, 0.16], [0.7, 3.6, 0.1], '#d8322a');
      pen.part(f, 'cyl', [0, 0, 0.2], [1.2, 0.3, 1.2], '#e8b23a', { rx: Math.PI / 2, m: 'metal' });
    });
    points('cells', 110, function (pen, t, p, i) {
      // how much charge: a stack of bars, drained as the crane pulls on it
      var f = frame(p, h1(i) < 2 ? 0 : 0), full = 5, load = crane.phase === 'power' ? 0.3 : crane.phase === 'lift' ? 0.15 : 1, n = Math.max(1, Math.round((0.55 + 0.45 * Math.sin(t * 0.4 + p[3])) * full * load + 0.4));
      for (var k = 0; k < full; k++) pen.part(f, 'box', [0, -1.5 + k * 0.8, 0], [1.3, 0.55, 0.12], k < n ? (n < 2 ? '#ff4a3a' : n < 4 ? '#ffd23a' : '#5aff7a') : '#20242c', k < n ? NEON : null);
    });
    points('spouts', 100, function (pen, t, p, i) {
      // a bonnet with its mouth open, and last night's rain
      var s = p[3], f = frame(p, s > 0 ? 0 : Math.PI);
      pen.part(f, 'box', [0, 0, 0.6], [3.2, 0.9, 2.6], CARS[(i * 3) % 10], { rx: 0.25 });
      pen.part(f, 'box', [0, -0.9, 0.3], [2.8, 0.7, 2.0], '#8a939a');
      for (var q = -1; q <= 1; q += 2) pen.part(f, 'box', [q * 1.0, 0.3, 1.95], [0.7, 0.5, 0.1], '#fff2c0', NEON);
      for (q = 0; q < 4; q++) { var u = (t * 0.9 + q / 4 + h1(i)) % 1; pen.part(f, 'box', [0, -1.0 - u * u * 18, 1.9 + u * 0.8], [0.22, 0.9 + u, 0.22], '#a8e4f8', { a: 0.75 }); }
    });
    points('conduits', 190, function (pen, t, p, i) {
      var H = (p[3] || 78) - 2, pw = crane.phase === 'power' ? 1.6 : 0.5, f = frame(p);
      for (var k = 0; k < 3; k++) { var u = (t * pw + k / 3 + i * 0.1) % 1; pen.part(f, 'box', [0, u * H, 0], [1.5, 3.4, 1.5], '#e0c0ff', { m: 'neon', a: 0.9 }); pen.part(f, 'sph', [0, u * H, 0], [5, 7, 5], '#a05cff', { m: 'neon', a: 0.12 }); }
    });
    points('gauges', 70, function (pen, t, p, i) {
      var f = frame(p, YAW[p[3]] || 0);
      for (var k = 0; k < 3; k++) { pen.part(f, 'box', [-2.4 + k * 2.4, 0.9, 0.1], [0.5, 0.5, 0.1], Math.sin(t * (3 + k) + i) > 0 ? ['#ff4a3a', '#ffd23a', '#5aff7a'][k] : '#20242c', NEON); }
      pen.part(child(f, [0, -0.6, 0.12], 0, 0, Math.sin(t * 1.7 + i) * 0.9), 'box', [0, 0.5, 0], [0.12, 1.1, 0.06], '#d8322a');
    });
    points('ripples', 110, function (pen, t, p, i) {
      // the last of the rain off something
      var u = (t * 0.45 + h1(i)) % 1, r = (p[3] || 2) * u;
      pen.part(frame(p), 'torus', [0, 0.02, 0], [r * 2 + 0.2, 0.12, r * 2 + 0.2], '#ffffff', { a: 0.5 * (1 - u) });
      if (u < 0.12) pen.part(frame(p), 'box', [0, 0.5, 0], [0.1, 0.8, 0.1], '#ffffff', { a: 0.7 });
    });
    points('eyes', 420, function (pen, t, p, i) {
      // the four on the mountain: they blink; one of them winks; the lamps
      // dip when the magnet goes by
      var k = p[3], s = p[4], r = p[5], cyc = (t * 0.23 + k * 0.37) % 1, shut = cyc > 0.965 && !(k === 2 && s > 0), f = frame(p, Math.PI);
      if (shut) pen.part(f, 'box', [0, 0, 0.1], [r * 2.3, r * 2.1, 0.3], ['#d8322a', '#2ab8e0', '#f6c21e', '#5cbf3a'][k]);
      else {
        var lx = Math.sin(t * 0.31 + k) * r * 0.34, ly = Math.sin(t * 0.23 + k * 2) * r * 0.16 - r * 0.1;
        pen.part(f, 'cyl', [-lx, ly, 0.2], [r * 0.72, 0.2, r * 0.72], '#2a2430', { rx: Math.PI / 2 });
        pen.part(f, 'box', [-lx - r * 0.14, ly + r * 0.16, 0.36], [r * 0.2, r * 0.2, 0.06], '#ffffff', NEON);
        pen.part(f, 'cyl', [0, -r * 1.2, 24], [r * 3.4, 52, r * 3.4], '#fff0c0', { m: 'neon', a: 0.028, rx: Math.PI / 2 - 0.06 });
      }
    });
    points('boteyes', 130, function (pen, t, p, i, ctx) {
      var n = nearest(ctx, p).d, s = p[4], f = frame(p, YAW[p[3]] || 0), on = n < 26 ? 1 : (Math.sin(t * 0.6 + i * 2) > 0.86 ? 0.5 : 0);
      if (!on) return;
      var j = Math.sin(t * 23 + i) > -0.7 || on === 1 ? 1 : 0;
      if (j) for (var q = -1; q <= 1; q += 2) pen.part(f, 'box', [q * s * 0.17, s * 0.02, 0.1], [s * 0.2, s * 0.11, 0.1], on === 1 ? '#8affc0' : '#ff8a5a', NEON);
    });
    points('farlights', 2000, function (pen, t, p, i) {
      if (Math.sin(t * 1.6 + i * 1.3) > 0) pen.part(frame(p), 'box', [0, 0, 0], [5, 5, 5], '#ff4a3a', NEON);
    });
    points('sunflowers', 130, function (pen, t, p, i) {
      for (var k = 0; k < 3; k++) {
        var f = frame([p[0] - k * 1.3, p[1], p[2]], 2.2 + Math.sin(t * 0.2 + k) * 0.3), h = 3.2 + k * 0.7, g = child(f, [0, 0, 0], Math.sin(t * 1.1 + k + i) * 0.06, 0, Math.cos(t * 0.9 + k) * 0.06);
        pen.part(g, 'box', [0, h / 2, 0], [0.24, h, 0.24], '#4a8a3a');
        for (var q = 0; q < 6; q++) pen.part(child(g, [0, h, 0.2], 0, 0, q * 1.047), 'box', [0, 0.85, 0], [0.5, 0.9, 0.12], '#ffc82a');
        pen.part(g, 'cyl', [0, h, 0.28], [1.1, 0.2, 1.1], '#6a3a1a', { rx: Math.PI / 2 });
      }
    });
    points('vacuums', 130, function (pen, t, p, i, ctx) {
      // robot vacuum cleaners, still at it: along, bump, turn, along
      var u = t * 0.16 + i * 0.7, leg = Math.floor(u), v = u - leg, a0 = h1(leg * 3 + i) * TAU, a1 = h1((leg + 1) * 3 + i) * TAU;
      var R = p[3] || 5;
      function at(n) { return [Math.sin(n * 2.4 + i) * R, Math.cos(n * 1.7 + i * 2) * R * 0.8]; }
      var A = at(leg), B = at(leg + 1), k = smooth(clamp(v * 1.25, 0, 1)), x = p[0] + lerp(A[0], B[0], k), z = p[2] + lerp(A[1], B[1], k);
      var yaw = Math.atan2(B[0] - A[0], B[1] - A[1]) + (v > 0.8 ? (v - 0.8) * 9 : 0);
      var f = frame([x, p[1] + 0.1, z], yaw);
      pen.part(f, 'cyl', [0, 0.36, 0], [2.3, 0.6, 2.3], '#3a3f4c'); pen.part(f, 'cyl', [0, 0.7, 0], [1.9, 0.1, 1.9], CARS[i % 10]);
      pen.part(f, 'box', [0, 0.8, 0.5], [0.5, 0.14, 0.2], '#8affc0', NEON); pen.part(f, 'box', [0, 0.3, 1.1], [1.7, 0.3, 0.3], '#1a1a22');
      if (a0 > a1 && v > 0.8) pen.part(f, 'box', [0, 2.0, 0], [0.24, 0.9, 0.24], '#ffd23a', NEON);
    });

    // ------------------------------------------------------- the machines
    /* The pit's crusher: a car goes in one shape and comes out another. */
    Rigs.register('mg_crusher', function (spec, ctx) {
      var st = {};
      return { radius: 30, draw: function (pen, t, c2) {
        var f = frame(spec.p), T = 9, n = Math.floor(t / T), u = t - n * T, col = CARS[(n * 7) % 10], k = smooth((u - 2.2) / 1.5), open = smooth((u - 6.4) / 1.2);
        var h = lerp(5.6, 2.2, k), w = lerp(1, 0.72, k), gone = u > 8.2 ? smooth((u - 8.2) / 0.8) : 0, come = 1 - smooth(u / 0.9), y = come * 7;
        if (gone < 1) {
          var g = child(f, [0, y, gone * 9], 0, 0, 0);
          pen.part(g, 'box', [0, h * 0.36, 0], [10.5 * w, h * 0.72, 5.4 * w], col, k > 0.5 ? { dec: 'mg_cube' + (1 + n % 4), dw: 1 } : null);
          if (k < 0.55) { pen.part(g, 'box', [-0.4, h * 0.86, 0], [5.4, h * 0.3, 4.6], '#2a4a62', { m: 'glass' }); for (var s = -1; s <= 1; s += 2) for (var e = -1; e <= 1; e += 2) pen.part(g, 'cyl', [e * 3.4, 0.7, s * 2.6], [1.9, 0.6, 1.9], '#1a1a22', { rx: Math.PI / 2 }); }
        }
        var py = h * 0.72 + y * 0.2 + 1.2 + (1 - k) * 2.6 + open * 4.4;
        py = Math.min(py, 9.6);
        pen.part(f, 'box', [0, py, 0], [11.4, 1.8, 7.4], '#e07a3a', { dec: 'hazard' });
        for (var q = -1; q <= 1; q += 2) pen.part(f, 'cyl', [q * 3.4, (py + 11.2) / 2, 0], [1.1, Math.max(0.4, 10.4 - py), 1.1], '#d8dce2', METAL);
        if (k > 0.05 && k < 0.95) for (q = 0; q < 5; q++) { var v = (t * 3 + q / 5) % 1; pen.part(f, 'box', [(h1(q) - 0.5) * 11, 2 + v * 2, 3.4 + v * 3], [0.3, 0.3, 0.3], '#ffd98a', { m: 'neon', a: 1 - v }); }
        if (u > 2.3 && u < 2.3 + 0.3 && st.n !== n) { st.n = n; if (c2 && c2.sound && nearest(c2, spec.p).d < 60) c2.sound('rr_mg_crunch', spec.p, 0.55); }
      } };
    });

    /* The grab over the pit's heap: it never can get hold of the one it wants. */
    Rigs.register('mg_grab', function (spec) {
      return { radius: 46, draw: function (pen, t) {
        var P = spec.p, T = 11, n = Math.floor(t / T), u = t - n * T, side = n % 2 ? 1 : -1, x0 = -7 * side, x1 = 7 * side;
        var x = lerp(x0, x1, smooth((u - 3.6) / 3)), low = P[1] - 29, hi = P[1] - 8, y, grip;
        y = u < 1.6 ? lerp(hi, low, smooth(u / 1.6)) : u < 3.4 ? lerp(low, hi, smooth((u - 2.1) / 1.3)) : u < 7.2 ? hi : u < 8.6 ? lerp(hi, low + 2, smooth((u - 7.2) / 1.4)) : lerp(low + 2, hi, smooth((u - 9) / 1.6));
        grip = u > 1.7 && u < 8.6 ? 1 : 0;
        // the gantry it runs on
        for (var s = -1; s <= 1; s += 2) pen.part(frame(P), 'box', [s * 13, -10, 0], [1.2, 22, 1.2], '#f0b81e');
        pen.part(frame(P), 'box', [0, 1, 0], [28, 1.6, 1.6], '#f0b81e', { dec: 'hazard' });
        pen.part(frame(P), 'box', [x, 0.0, 0], [3.4, 1.6, 3.2], '#d8322a');
        var g = frame([P[0] + x, y, P[2]], t * 0.1);
        pen.rod([P[0] + x, P[1] - 0.6, P[2]], [P[0] + x, y + 1, P[2]], 0.36, '#2a2430');
        pen.part(g, 'cyl', [0, 0.8, 0], [2.6, 1.6, 2.6], '#474e5c', METAL);
        for (var k = 0; k < 4; k++) {
          var c = child(g, [0, 0.2, 0], 0, k * Math.PI / 2, 0), a = child(c, [0, 0, 0.9], grip ? -0.25 : -0.85, 0, 0);
          pen.part(a, 'box', [0, -1.6, 0.4], [1.0, 3.2, 0.5], '#8a939a', METAL);
          pen.part(child(a, [0, -3.1, 0.4], grip ? 0.95 : 0.7, 0, 0), 'box', [0, -1.0, 0], [0.8, 2.2, 0.4], '#8a939a', METAL);
        }
        if (grip) pen.part(g, 'box', [0, -3.8, 0], [3.6, 2.6, 3.4], CARS[(n * 3) % 10], { dec: 'mg_cube' + (1 + n % 4), dw: 1, ry: 0.4 });
      } };
    });

    /* The coil in the cellar that feeds the magnet: quiet, until it is not. */
    Rigs.register('mg_coil', function (spec, ctx) {
      var st = {}, pw = 0.2;
      return { radius: 30, update: function (dt) { pw = ease(pw, crane.phase === 'power' ? 1 : crane.phase === 'lift' ? 1.2 : 0.2, 3, Math.min(dt, 0.1)); }, draw: function (pen, t, c2) {
        var f = frame(spec.p), k;
        for (k = 0; k < 7; k++) { var u = (k / 7 + t * (0.08 + pw * 0.5)) % 1; pen.part(f, 'torus', [0, -4.2 + u * 8.4, 0], [7.6, 1.5, 7.6], hex(0.6 + 0.3 * pw, 0.4 + 0.2 * pw, 1), NEON); }
        pen.part(f, 'sph', [0, 0, 0], [13, 13, 13], '#a05cff', { m: 'neon', a: 0.07 + 0.12 * pw });
        pen.part(f, 'cyl', [0, 8, 0], [7, 8, 7], '#c89aff', { m: 'neon', a: 0.05 + 0.2 * pw });
        var n = pw > 0.5 ? 6 : 2;
        for (k = 0; k < n; k++) {
          var q = Math.floor(t * 9) + k * 13, a = h1(q) * TAU, p0 = [Math.cos(a) * 3.3, (h1(q + 1) - 0.5) * 8, Math.sin(a) * 3.3], r = 5 + h1(q + 2) * 4, p1 = [Math.cos(a + 0.3) * r, p0[1] + (h1(q + 3) - 0.5) * 5, Math.sin(a + 0.3) * r], m = [(p0[0] + p1[0]) / 2 + h1(q + 4) - 0.5, (p0[1] + p1[1]) / 2 + 0.9, (p0[2] + p1[2]) / 2];
          pen.rod(Rigs.point(f, p0), Rigs.point(f, m), 0.2, '#f0e0ff', NEON, 'box'); pen.rod(Rigs.point(f, m), Rigs.point(f, p1), 0.16, '#e0c8ff', NEON, 'box');
        }
        every(c2, st, t, spec.p, 40, pw > 0.5 ? 1.2 : 5, 'rr_mg_hum', pw > 0.5 ? 0.6 : 0.25);
      } };
    });
    /* A spark jumping the gap between the tips of the great horseshoe. */
    Rigs.register('mg_arcs', function (spec, ctx) {
      var st = {};
      return { radius: 60, draw: function (pen, t, c2) {
        var cyc = t % 5.2; if (cyc > 0.9) return;
        var H = spec.half || 19, P = spec.p, n = 9, q = Math.floor(t * 22), last = [P[0] + 7, P[1] - 6, P[2] - H];
        for (var k = 1; k <= n; k++) { var u = k / n, nx = [P[0] + 7 + (h1(q + k * 3) - 0.5) * 3, P[1] - 6 + Math.sin(u * Math.PI) * 5 + (h1(q + k) - 0.5) * 3.4, P[2] - H + 2 * H * u]; if (k === n) nx = [P[0] + 7, P[1] - 6, P[2] + H]; pen.rod(last, nx, 0.34, '#e8d8ff', NEON, 'box'); pen.rod(last, nx, 1.3, '#a05cff', { m: 'neon', a: 0.25 }, 'box'); last = nx; }
        if (st.n !== Math.floor(t / 5.2)) { st.n = Math.floor(t / 5.2); if (c2 && c2.sound && nearest(c2, P).d < 90) c2.sound('rr_mg_buzz', P, 0.7); }
      } };
    });

    // ----------------------------------------------- what hangs in the nave
    /* The lamp in the crossing: three wheels off a tractor, a bike, all the
       bulbs there were.  It swings when the crane does. */
    Rigs.register('mg_chandelier', function (spec) {
      var sw = 0, sv = 0;
      return { radius: 70, update: function (dt) { dt = Math.min(dt, 0.1); var kick = crane.phase === 'lift' ? 1 : crane.phase === 'power' ? 0.35 : 0.06; sv += (-sw * 3 - sv * 0.35 + (h1(Math.floor(clock() * 3)) - 0.5) * kick * 1.6) * dt; sw = clamp(sw + sv * dt, -0.16, 0.16); }, draw: function (pen, t) {
        var D = spec.drop || 46, c = child(frame(spec.p), [0, 0, 0], sw, 0, sw * 0.6), g, k;
        for (k = 0; k < 7; k++) pen.part(c, 'box', [0, -D * (k + 0.5) / 7 * 0.72, 0], [0.5, D * 0.1, 0.24], '#8a939a', { m: 'metal', ry: k * 1.57 });
        [[11, 0], [16.5, -7], [9, -13]].forEach(function (q, j) {
          g = child(c, [0, -D * 0.72 + q[1], 0], 0, t * (j % 2 ? -0.09 : 0.12), 0);
          pen.part(g, 'torus', [0, 0, 0], [q[0] * 2, 5, q[0] * 2], '#e8b23a', METAL);
          for (k = 0; k < 4; k++) pen.part(g, 'box', [0, 0, 0], [q[0] * 1.9, 0.3, 0.3], '#8a939a', { ry: k * 0.785 });
          var n = [8, 12, 6][j];
          for (k = 0; k < n; k++) { var a = k * TAU / n, x = Math.cos(a) * q[0] * 0.94, z = Math.sin(a) * q[0] * 0.94, lit = 0.8 + 0.2 * Math.sin(t * 3 + k * 2 + j); pen.part(g, 'box', [x, 0.9, z], [1.2, 1.5, 1.2], hex(1, 0.86 * lit, 0.5 * lit), NEON); pen.part(g, 'sph', [x, 0.9, z], [3.6, 3.6, 3.6], '#ffd88a', { m: 'neon', a: 0.12 }); }
        });
        pen.part(c, 'sph', [0, -D * 0.72 - 6, 0], [34, 26, 34], '#ffd88a', { m: 'neon', a: 0.035 });
      } };
    });
    /* The whale: shopping trolleys, a lot of them, riveted nose to tail, and
       it swims.  Nobody hung it there on purpose. */
    Rigs.register('mg_whale', function (spec, ctx) {
      var st = {};
      return { radius: 60, blocks: true, draw: function (pen, t, c2) {
        // round the nave, high up, in and out of the light
        var a = t * 0.07, P = spec.p, x = P[0] + 20 + Math.sin(a) * 40, z = Math.sin(a * 2) * 13, y = P[1] + Math.sin(t * 0.31) * 2.2;
        var dx = Math.cos(a) * 40, dz = Math.cos(a * 2) * 26, yaw = Math.atan2(dx, dz), f = frame([x, y, P[2] + z], yaw), n = 9, prev = 0, i, g = child(f, [0, 0, 10], Math.sin(t * 0.5) * 0.05, 0, Math.sin(t * 0.37) * 0.07);
        var steel = '#c8d0d8', dark = '#8a98a6';
        for (i = 0; i < n; i++) {
          var u = i / (n - 1), w = [5.4, 7.4, 8.2, 8.0, 7.0, 5.6, 4.2, 2.9, 1.8][i], h = w * 0.82, bend = Math.sin(t * 1.15 - i * 0.55) * 0.075 * (0.3 + u * 1.5), L = 3.9;
          g = child(g, [0, 0, -L * (i ? 1 : 0)], bend, 0, 0);
          // a trolley: the wire basket, its frame, the handle
          pen.part(g, 'box', [0, 0, 0], [w, h, L + 0.2], i < 2 ? '#b8c4d0' : steel, { a: -1, dec: 'mg_trolley', dw: 1 });
          pen.part(g, 'box', [0, h * 0.5, 0], [w + 0.3, 0.4, L + 0.3], dark, METAL);
          pen.part(g, 'box', [0, -h * 0.5, 0], [w * 0.8, 0.4, L + 0.3], '#f0f4f8', METAL);
          pen.part(g, 'box', [0, h * 0.5 + 0.3, -L * 0.4], [w * 0.9, 0.5, 0.5], ['#d8322a', '#2a5fd0', '#5cbf3a'][i % 3]);
          if (i === 0) {
            // the head: a bread-van's bumper for a jaw, two headlamps
            pen.part(g, 'box', [0, 0.2, 3.2], [5.0, 4.4, 3.4], '#9aa8b6', { dec: 'mg_sheet1', dw: 1 });
            pen.part(g, 'box', [0, -1.7 - 0.3 * Math.sin(t * 0.7), 3.6], [5.6, 0.8, 5.0], '#dfe5ea', METAL);
            for (var s = -1; s <= 1; s += 2) { pen.part(g, 'box', [s * 2.6, 0.5, 3.6], [0.4, 1.1, 1.1], '#1a1a22'); pen.part(g, 'box', [s * 2.84, 0.6, 3.7], [0.1, 0.5, 0.5], '#fff2c0', NEON); }
          }
          if (i === 2) for (s = -1; s <= 1; s += 2) {
            // flippers off a car's doors
            var fl = child(g, [s * w * 0.5, -1.4, 0], 0, 0, s * (-0.5 + 0.34 * Math.sin(t * 0.9 + 0.5)));
            pen.part(fl, 'box', [s * 3.0, 0, -0.6], [6.2, 0.4, 2.8], '#2ab8e0', { ry: s * 0.3, dec: 'mg_door', dw: 1 });
          }
          if (i === 4) pen.part(g, 'box', [0, h * 0.5 + 1.2, -0.4], [0.5, 2.0, 2.4], dark, { rx: 0.4 });
          prev = h;
        }
        var tail = child(g, [0, 0, -2.2], Math.sin(t * 1.15 - n * 0.55) * 0.34, 0, 0);
        for (s = -1; s <= 1; s += 2) pen.part(tail, 'box', [s * 2.6, 0, -1.6], [5.4, 0.45, 2.6], '#2ab8e0', { ry: s * 0.5, dec: 'mg_door', dw: 1 });
        // a breath now and then: sparks, for want of water
        var b = t % 9;
        if (b < 1.3) for (i = 0; i < 9; i++) { var v = clamp(b / 1.3 - i * 0.05, 0, 1), an = i * 0.7; pen.part(child(f, [0, 4, 11], 0, 0, 0), 'box', [Math.cos(an) * v * 2.4, v * 6 - v * v * 3, Math.sin(an) * v * 2.4], [0.3, 0.3, 0.3], '#ffe08a', { m: 'neon', a: 1 - v }); }
        every(c2, st, t, spec.p, 70, 13, 'rr_mg_whale', 0.5);
      } };
    });

    // ------------------------------------------------ round Washer Heights
    Rigs.register('mg_foam', function (spec, ctx) {
      var st = {}, cols = ['#ffffff', '#e8f6ff', '#ffe8f4', '#f0fff4'];
      return { radius: 50, draw: function (pen, t, c2) {
        var f = frame(spec.p), k, u;
        // the head on it, heaving; runs down every side and off the step
        for (k = 0; k < 12; k++) { var a = k * 0.9, r = 0.8 + (k % 4) * 0.85; pen.part(f, 'sph', [Math.cos(a) * r, 0.3 + Math.sin(t * 1.2 + k) * 0.3, Math.sin(a) * r], [2.8 + (k % 3) * 0.5, 2.2 + 0.4 * Math.sin(t * 1.7 + k * 2), 2.8], cols[k % 4]); }
        for (k = 0; k < 20; k++) {
          u = (t * 0.16 + h1(k)) % 1; a = k * 0.314 * 1.0 + 0.16; var side = Math.max(Math.abs(Math.cos(a * 2)), Math.abs(Math.sin(a * 2))), R = 3.9 / side, d = u * 13, y, out;
          if (d < 6.8) { y = -d; out = R; } else { y = -6.9 - (d > 9 ? 1.2 : 0); out = R + (d - 6.8) * 0.9; }
          var s = 1.5 * (1 - u * 0.5); pen.part(f, 'sph', [Math.cos(a * 2) * out, y, Math.sin(a * 2) * out], [s * 1.6, s, s * 1.6], cols[k % 4], { a: 1 - Math.max(0, u - 0.8) * 4 });
        }
        for (k = 0; k < 16; k++) { u = (t * 0.07 + h1(k * 7)) % 1; var w = 0.5 + h1(k * 3) * 1.3; pen.part(f, 'sph', [Math.sin(k * 2.1 + u * 5) * (3 + u * 15), u * 26, Math.cos(k * 1.7 + u * 4) * (3 + u * 13)], [w, w, w], ['#a8f0ff', '#ffc8f0', '#fff4b0'][k % 3], { a: 0.42 * (1 - u), m: 'glass' }); }
        every(c2, st, t, spec.p, 34, 4, 'rr_mg_bubbles', 0.4);
      } };
    });
    /* A washing line -- or, in the lost property, every odd sock there is. */
    Rigs.register('mg_washing', function (spec) {
      var A = spec.p, B = spec.q, n = spec.n || 8, mid = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2, (A[2] + B[2]) / 2], len = Math.hypot(B[0] - A[0], B[2] - A[2]), yaw = Math.atan2(B[0] - A[0], B[2] - A[2]);
      function at(u) { return [lerp(A[0], B[0], u), lerp(A[1], B[1], u) - Math.sin(u * Math.PI) * len * 0.045, lerp(A[2], B[2], u)]; }
      return { at: mid, radius: len / 2 + 6, draw: function (pen, t) {
        var last = A, k, N = 8;
        for (k = 1; k <= N; k++) { var q = at(k / N); pen.rod(last, q, 0.1, '#3a3040', null, 'box'); last = q; }
        if (pen.away(mid) > 260) return;
        for (k = 0; k < n; k++) {
          var u = (k + 0.7) / (n + 0.4), p = at(u), sw = Math.sin(t * 2.1 + k * 0.9 + A[0]) * 0.22 + 0.16, g = child(frame(p, yaw), [0, 0, 0], 0, 0, sw), kind = spec.socks ? 9 : Math.floor(h1(k * 3 + Math.round(A[2])) * 4), c = CARS[(k * 3 + Math.round(Math.abs(A[0]))) % 10], c2 = CARS[(k * 7 + 4) % 10];
          if (kind === 9) { pen.part(g, 'box', [0, -1.0, 0], [0.16, 1.9, 0.8], c); pen.part(g, 'box', [0, -1.9, 0.5], [0.18, 0.7, 1.5], c); pen.part(g, 'box', [0, -0.5, 0], [0.19, 0.24, 0.84], c2); }
          else if (kind === 0) { pen.part(g, 'box', [0, -1.5, 0], [0.14, 2.8, 2.2], c); pen.part(g, 'box', [0, -0.6, 1.5], [0.14, 0.9, 1.0], c); pen.part(g, 'box', [0, -0.6, -1.5], [0.14, 0.9, 1.0], c); }
          else if (kind === 1) { pen.part(g, 'box', [0, -1.0, 0.5], [0.14, 2.0, 0.9], c); pen.part(g, 'box', [0, -1.0, -0.5], [0.14, 2.0, 0.9], c); pen.part(g, 'box', [0, -0.2, 0], [0.15, 0.5, 2.0], c2); }
          else if (kind === 2) { pen.part(g, 'box', [0, -1.9, 0], [0.12, 3.6, 3.4], c, { dec: k % 2 ? 'hazard' : 'mg_corr', dw: 1 }); }
          else { pen.part(g, 'box', [0, -0.9, 0], [0.14, 1.7, 1.3], '#f6f2ea'); pen.part(g, 'box', [0, -0.5, 0], [0.16, 0.3, 1.34], c); }
        }
      } };
    });
    /* A lorry in at the gate with the day's cubes, and out again empty. */
    Rigs.register('mg_lorry', function (spec, ctx) {
      var path = spec.path || [], n = path.length, st = {}, at = (path[n - 1] || spec.p).slice();
      var L = 0; for (var i = 1; i < n; i++) L += Math.hypot(path[i][0] - path[i - 1][0], path[i][2] - path[i - 1][2]);
      function along(d) { var u = clamp(d / L, 0, 1) * (n - 1), k = Math.min(n - 2, Math.floor(u)), v = u - k, a = path[k], b = path[k + 1]; return [lerp(a[0], b[0], v), lerp(a[1], b[1], v), lerp(a[2], b[2], v), Math.atan2(b[0] - a[0], b[2] - a[2]), Math.atan2(b[1] - a[1], Math.hypot(b[0] - a[0], b[2] - a[2]))]; }
      return { at: at, radius: 130, draw: function (pen, t, c2) {
        var T = 44, c = Math.floor(t / T), u = t - c * T, d, back = false, load = 1, rev = 0;
        if (u < 13) d = L * smooth(u / 13); else if (u < 22) { d = L; load = u < 18 ? 1 : 0; } else if (u < 35) { d = L * (1 - smooth((u - 22) / 13)); back = true; load = 0; rev = 1; } else return;
        var p = along(d), f = child(frame([p[0], p[1] + 0.1, p[2]], p[3]), [0, 0, 0], -p[4], 0, 0), col = CARS[(c * 3) % 10], tip = u > 17 && u < 21 ? smooth(Math.min(u - 17, 21 - u) / 1.2) * 0.5 : 0, k, s;
        pen.part(f, 'box', [0, 1.9, 0], [5.0, 0.8, 19], '#2a2430');
        pen.part(f, 'box', [0, 5.0, 6.8], [5.6, 5.6, 5.2], col); pen.part(f, 'box', [0, 6.0, 9.44], [4.8, 2.4, 0.1], '#a8e4f8', NEON); pen.part(f, 'box', [0, 3.2, 9.6], [5.8, 0.9, 0.4], '#dfe5ea', METAL);
        for (s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 2, 4.1, 9.5], [0.9, 0.7, 0.1], '#fff2c0', NEON); pen.part(f, 'cyl', [s * 2.5, 8.6, 4.4], [0.5, 4, 0.5], '#d8dce2', METAL); }
        var bed = child(f, [0, 2.6, -8.6], -tip, 0, 0);
        pen.part(bed, 'box', [0, 0.3, 6.2], [5.8, 0.6, 12.6], '#8a5a3a'); for (s = -1; s <= 1; s += 2) pen.part(bed, 'box', [s * 2.8, 1.5, 6.2], [0.3, 2.2, 12.6], col);
        if (load) for (k = 0; k < 3; k++) pen.part(bed, 'box', [0, 2.6 + (k === 1 ? 0.4 : 0), 2 + k * 4.1 - tip * 3], [4.6, 4 + (k === 1 ? 0.8 : 0), 3.8], CARS[(c * 5 + k * 3) % 10], { dec: 'mg_cube' + (1 + (k + c) % 4), dw: 1 });
        [[7.2], [-1.5], [-4.6], [-7.6]].forEach(function (q) { for (s = -1; s <= 1; s += 2) { pen.part(child(f, [s * 2.5, 1.25, q[0]], d * 0.8 * (back ? 1 : 1), 0, 0), 'cyl', [0, 0, 0], [2.5, 0.9, 2.5], '#1a1a22', { rz: Math.PI / 2 }); pen.part(f, 'cyl', [s * 2.96, 1.25, q[0]], [1.1, 0.1, 1.1], '#dfe5ea', { rz: Math.PI / 2 }); } });
        if (rev && Math.sin(t * 7) > 0) for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 2.3, 2.0, -9.6], [0.8, 0.6, 0.1], '#ff4a2a', NEON);
        for (k = 0; k < 4; k++) { var v = (t * 1.3 + k / 4) % 1; pen.part(f, 'sph', [2.5, 11 + v * 5, 4.4 - v * 3], [0.8 + v * 2, 0.8 + v * 2, 0.8 + v * 2], '#8a7a74', { a: 0.34 * (1 - v) }); }
      } };
    });
    Rigs.register('mg_scale', function (spec) {
      // it weighs everybody on the platform at once, and is tactful about it
      var v = 0;
      return { radius: 24, draw: function (pen, t, ctx) {
        var n = 0; players(ctx).forEach(function (p) { if (Math.abs(p.pos[0] - spec.p[0]) < 30 && Math.abs(p.pos[2] - spec.p[2] - 17) < 9) n++; });
        v = ease(v, clamp(n / 8, 0, 1), 1.6, 0.016); var a = 2.2 - v * 4.4 + Math.sin(t * 7) * 0.02 + Math.sin(t * 0.9) * 0.05, f = frame(spec.p);
        pen.part(child(f, [0, -0.5, 0], 0, 0, a), 'box', [0, 2.9, 0], [0.5, 6.4, 0.16], '#d8322a'); pen.part(f, 'cyl', [0, -0.5, 0.1], [1.6, 0.3, 1.6], '#2a2430', { rx: Math.PI / 2 });
      } };
    });
    Rigs.register('mg_tipper', function (spec, ctx) {
      var st = {};
      return { radius: 30, draw: function (pen, t, c2) {
        var f = frame(spec.p, Math.PI / 2), T = 12, n = Math.floor(t / T), u = t - n * T, k = u < 4 ? smooth(u / 4) : u < 7 ? 1 : 1 - smooth((u - 7) / 3), i, s;
        pen.part(f, 'box', [0, 2.0, 0], [5.0, 0.9, 16], '#2a2430'); pen.part(f, 'box', [0, 5.2, 5.6], [5.8, 5.8, 4.6], '#2a5fd0'); pen.part(f, 'box', [0, 6.2, 7.94], [5, 2.4, 0.1], '#a8e4f8', NEON);
        for (s = -1; s <= 1; s += 2) [5.6, -2.5, -5.6].forEach(function (z) { pen.part(f, 'cyl', [s * 2.6, 1.3, z], [2.6, 1, 2.6], '#1a1a22', { rz: Math.PI / 2 }); });
        var b = child(f, [0, 2.8, -7.4], -k * 0.92, 0, 0);
        pen.part(b, 'box', [0, 0.3, 5.2], [6, 0.6, 10.8], '#e07a3a'); for (s = -1; s <= 1; s += 2) pen.part(b, 'box', [s * 2.9, 2.0, 5.2], [0.4, 3.4, 10.8], '#e07a3a', { dec: 'mg_sheet1', dw: 1 }); pen.part(b, 'box', [0, 2.0, 10.5], [6, 3.4, 0.4], '#e07a3a');
        pen.rod(Rigs.point(f, [0, 2.4, 1]), Rigs.point(b, [0, 0, 8]), 0.9, '#dfe5ea', METAL);
        if (k > 0.35 && u < 7) for (i = 0; i < 12; i++) { var v = (t * 0.9 + i / 12) % 1, q = Rigs.point(b, [(h1(i) - 0.5) * 4, 1, (1 - v * 1.3) * 8]); if (v > 0.6) { var w = (v - 0.6) / 0.4; q = Rigs.point(f, [(h1(i) - 0.5) * 5, 2.6 - w * 2.4, -7.8 - w * 2.4]); } pen.part(frame(q, i), 'box', [0, 0, 0], [1.3, 1.0, 1.6], CARS[(i + n) % 10], { rx: t * 3 + i }); }
        if (u > 1.6 && st.n !== n) { st.n = n; if (c2 && c2.sound && nearest(c2, spec.p).d < 60) c2.sound('rr_mg_shred', spec.p, 0.4); }
      } };
    });

    // --------------------------------------------------------- the boat
    Rigs.register('mg_periscope', function (spec) {
      var a = 0;
      return { radius: 20, draw: function (pen, t, ctx) {
        var n = nearest(ctx, spec.p), w = n.p && n.d < 70 && n.d > 7 ? Math.atan2(n.p.pos[0] - spec.p[0], n.p.pos[2] - spec.p[2]) : t * 0.35; a += wrap(w - a) * 0.04;
        var up = 5.5 + Math.sin(t * 0.3) * 1.5, f = frame(spec.p, a);
        pen.part(f, 'cyl', [0, up / 2, 0], [1.2, up, 1.2], '#8a939a', METAL); pen.part(f, 'box', [0, up + 0.5, 0.5], [1.5, 1.6, 2.4], '#1f7a78'); pen.part(f, 'cyl', [0, up + 0.5, 1.76], [1.1, 0.16, 1.1], '#a8f0ff', { rx: Math.PI / 2, m: 'neon' });
      } };
    });
    Rigs.register('mg_screw', function (spec) {
      return { radius: 14, draw: function (pen, t) {
        var f = child(frame(spec.p, 0.6), [0, 0, 1], 0, 0, t * 0.8);
        pen.part(f, 'cyl', [0, 0, 0], [2.4, 2.4, 2.4], '#e0a03a', { rx: Math.PI / 2, m: 'metal' }); pen.part(f, 'cone', [0, 0, 1.9], [2.2, 1.8, 2.2], '#e0a03a', { rx: Math.PI / 2, m: 'metal' });
        for (var k = 0; k < 5; k++) { var g = child(f, [0, 0, 0], 0, 0, k * TAU / 5); pen.part(child(g, [0, 3.4, 0], 0, 0.6, 0), 'box', [0, 0, 0], [3.0, 5.4, 0.4], k % 2 ? '#d8942e' : '#e8b04a', METAL); }
      } };
    });
    Rigs.register('mg_drips', function (spec) {
      var A = spec.area || [0, 1, 0, 1], F = spec.floor || 0;
      return { radius: 50, draw: function (pen, t) {
        for (var k = 0; k < 14; k++) { var T = 1.7 + h1(k) * 2, n = Math.floor(t / T + h1(k * 3)), u = (t / T + h1(k * 3)) - n, x = lerp(A[0], A[1], h1(n * 7 + k)), z = lerp(A[2], A[3], h1(n * 5 + k * 3)), y = spec.p[1] - u * u * (spec.p[1] - F); if (u < 0.94) pen.part(frame([x, y, z]), 'box', [0, 0, 0], [0.12, 0.6, 0.12], '#bfeaff', { a: 0.85 }); else pen.part(frame([x, F + 0.1, z]), 'torus', [0, 0, 0], [1.6, 0.1, 1.6], '#ffffff', { a: 0.6 }); }
      } };
    });
    Rigs.register('mg_honker', function (spec, ctx) {
      // one cube in the cliff that has not been told
      var st = {}, honk = 0;
      return { radius: 20, update: function (dt, t, c2) { if (!c2 || !c2.sound) return; var d = nearest(c2, spec.p).d; if (d < 22 && t > (st.next || 0)) { st.next = t + 3.4 + h1(Math.floor(t)) * 3; st.at = t; c2.sound('rr_mg_honk', spec.p, 0.8); } }, draw: function (pen, t) {
        var k = st.at && t - st.at < 0.9 ? 1 : 0, j = k * Math.sin(t * 60) * 0.08, f = frame([spec.p[0] + j, spec.p[1] + j, spec.p[2]], 0);
        pen.part(f, 'box', [0, 0, -0.4], [6.6, 4.6, 1.4], '#f0609c', { dec: 'mg_cube2', dw: 1 });
        for (var s = -1; s <= 1; s += 2) { pen.part(f, 'cyl', [s * 1.9, 0.3, 0.4], [1.5, 0.3, 1.5], '#dfe5ea', { rx: Math.PI / 2, m: 'metal' }); pen.part(f, 'cyl', [s * 1.9, 0.3, 0.58], [1.2, 0.1, 1.2], k || Math.sin(t * 5) > 0 ? '#fff2a0' : '#8a7a4a', { rx: Math.PI / 2, m: k ? 'neon' : 'plastic' }); if (k) pen.part(f, 'cyl', [s * 1.9, 0.3, 5], [3, 9, 3], '#fff2a0', { m: 'neon', a: 0.12, rx: Math.PI / 2 }); }
        pen.part(f, 'box', [0, -1.2, 0.36], [2.6, 0.9, 0.16], '#f6f2e0'); if (k) pen.part(f, 'torus', [0, 2.8, 1.2], [1.6 + (t - st.at) * 3, 0.6, 1.6 + (t - st.at) * 3], '#ffe27a', { m: 'neon', a: 0.5 });
      } };
    });
    Rigs.register('mg_magnetfridge', function (spec) {
      return { radius: 12, draw: function (pen, t) { var f = frame(spec.p), k; for (k = 0; k < 2; k++) { var u = (t * 0.5 + k / 2) % 1; for (var s = -1; s <= 1; s += 2) pen.part(f, 'torus', [s * 2.4, -5.4 - u * 1.2, 0], [2.4 + u * 1.6, 0.4, 2.4 + u * 1.6], '#b47aff', { m: 'neon', a: 0.4 * (1 - u) }); } } };
    });

    // ------------------------------------------------------ about the town
    Rigs.register('mg_vanes', function (spec) {
      // the weather vane: a goose who was a shopping trolley
      return { radius: 30, blocks: true, draw: function (pen, t) {
        var f = frame(spec.p, Math.sin(t * 0.23 + (spec.seed || 0)) * 0.7 + 0.9 + Math.sin(t * 1.1) * 0.08);
        pen.part(f, 'box', [0, 1.6, 0], [0.4, 3.4, 0.4], '#3a3040'); pen.part(f, 'box', [0, 3.0, 0], [0.3, 0.3, 7], '#e8b23a', METAL);
        pen.part(f, 'box', [0, 4.6, -0.4], [2.2, 2.0, 4.2], '#dfe5ea', { a: -1, dec: 'mg_trolley', dw: 1 }); pen.part(f, 'box', [0, 3.6, -0.4], [1.8, 0.3, 4.0], '#f0f4f8');
        pen.part(f, 'box', [0, 6.6, 2.0], [0.7, 3.4, 0.7], '#f4f8fa'); pen.part(f, 'box', [0, 8.2, 2.5], [1.0, 1.0, 1.7], '#f4f8fa'); pen.part(f, 'box', [0, 8.0, 3.7], [0.7, 0.4, 1.0], '#f0701e');
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.3, 5.0, -1.2], [0.2, 1.4, 3.2], '#c8d4de', { rz: s * 0.2 + Math.sin(t * 2.2) * 0.05 });
      } };
    });
    Rigs.register('mg_cablevers', function (spec) {
      var v = [0, 0, 0];
      return { radius: 12, draw: function (pen, t) {
        var f = frame(spec.p, spec.side > 0 ? 0 : Math.PI), busy = crane.phase !== 'idle';
        for (var k = 0; k < 3; k++) { v[k] = lerp(v[k], busy ? Math.sin(t * (1.4 + k * 0.7) + k) * 0.6 : 0.2 * Math.sin(t * 0.4 + k * 2), 0.08); var g = child(f, [-1.9 + k * 1.9, 0, -0.5], v[k], 0, 0); pen.part(g, 'box', [0, 0.9, 0], [0.2, 1.8, 0.2], '#c8d0d8', METAL); pen.part(g, 'sph', [0, 1.9, 0], [0.7, 0.7, 0.7], ['#d8322a', '#f6c21e', '#5cbf3a'][k]); }
        // the screen over the desk: the yard from above, where the jib is
        pen.part(f, 'box', [0, 3.6, 0.9], [4.6, 2.8, 0.2], '#1a1424'); pen.part(f, 'box', [0, 3.6, 0.78], [4.2, 2.4, 0.06], '#2a1a44', NEON);
        pen.part(f, 'box', [0, 3.6, 0.74], [0.3, 0.3, 0.04], '#ffd23a', NEON); var a = t * 0.05; if (crane.target) a = Math.atan2(crane.target[0], crane.target[2]);
        pen.part(child(f, [0, 3.6, 0.72], 0, 0, a), 'box', [0, 0.6, 0], [0.08, 1.1, 0.04], crane.phase === 'idle' ? '#8affc0' : '#ff5a8a', NEON);
      } };
    });
    Rigs.register('mg_baths', function (spec) {
      return { radius: 20, draw: function (pen, t) {
        var f = frame(spec.p), H = Math.min(spec.h || 4, 3.2) + 0.6, k;
        for (k = 0; k < 6; k++) { var u = (t * 1.1 + k / 6) % 1; pen.part(f, 'box', [0.3 + u * 0.7, -u * u * H, Math.sin(k * 2) * 0.5], [0.4, 0.7, 0.8], '#8ae4ff', { a: 0.75 }); }
        u = (t * 0.8) % 1; pen.part(f, 'torus', [-3.0, 0.02, 0], [0.6 + u * 2, 0.1, 0.6 + u * 2], '#ffffff', { a: 0.5 * (1 - u) }); pen.part(f, 'box', [-6.3, 1.0, 0], [0.16, 0.8, 0.16], '#8ae4ff', { a: 0.8 });
      } };
    });
    Rigs.register('mg_steam', function (spec) {
      return { radius: 14, draw: function (pen, t) { var f = frame(spec.p); for (var k = 0; k < 5; k++) { var u = (t * 0.45 + k / 5) % 1; pen.part(f, 'sph', [Math.sin(t + k * 2) * 0.4 * u, u * 3.2, 0], [0.4 + u * 1.2, 0.4 + u, 0.4 + u * 1.2], '#ffffff', { a: 0.4 * (1 - u) }); } } };
    });
    Rigs.register('mg_breakfast', function (spec) {
      // the sign: the full works, on a plate, going round
      return { radius: 40, draw: function (pen, t) {
        var f = frame(spec.p, t * 0.5), b = 0.5 + 0.5 * Math.sin(t * 4), k;
        pen.part(f, 'box', [0, 2, 0], [0.9, 4, 0.9], '#474e5c'); var g = child(f, [0, 8.4, 0], Math.PI / 2 - 0.25, 0, 0);
        pen.part(g, 'cyl', [0, 0, 0], [13, 0.9, 13], '#f4f8fa'); pen.part(g, 'cyl', [0, 0.1, 0], [11, 0.9, 11], '#dfe9ee');
        pen.part(g, 'sph', [-2.2, 0.7, -1.6], [5.6, 1.0, 4.8], '#ffffff', NEON); pen.part(g, 'sph', [-2.0, 1.2, -1.6], [2.4, 1.5, 2.4], b > 0.2 ? '#ffc21e' : '#f0a01e', NEON);
        pen.part(g, 'sph', [2.4, 0.7, -2.4], [4.4, 1.0, 3.8], '#ffffff', NEON); pen.part(g, 'sph', [2.5, 1.2, -2.4], [2.0, 1.4, 2.0], '#ffc21e', NEON);
        for (k = 0; k < 2; k++) pen.part(g, 'box', [-2 + k * 1.5, 0.9, 2.6 + k * 0.4], [1.1, 0.5, 4.2], k ? '#d8644a' : '#e88a6a', { ry: 0.3, dec: 'mg_corr', dw: 1 });
        pen.part(g, 'cyl', [2.6, 1.0, 2.0], [1.3, 3.8, 1.3], '#a8542a', { rx: Math.PI / 2, ry: 0.5 }); pen.part(g, 'cyl', [1.0, 0.8, 3.6], [1.3, 3.2, 1.3], '#b8623a', { rx: Math.PI / 2, ry: 1.2 });
        for (k = 0; k < 8; k++) pen.part(g, 'sph', [-4 + (k % 3) * 0.9, 0.8, 1 + Math.floor(k / 3) * 0.8], [0.8, 0.6, 0.6], '#f0701e');
        [[-8.2, '#c8d0d8', 1.4], [8.2, '#c8d0d8', 0.9]].forEach(function (q, i) { pen.part(g, 'box', [q[0], 0, 1.5], [0.7, 0.5, 8], q[1], METAL); pen.part(g, 'box', [q[0], 0, -3.6], [q[2] + (i ? 0 : 0.8), 0.5, 3.4], q[1], METAL); });
      } };
    });
    Rigs.register('mg_propeller', function (spec) {
      return { radius: 30, draw: function (pen, t) {
        var f = frame(spec.p), g = child(f, [0, 0, 0], 0, 0, t * 1.4);
        pen.part(f, 'cone', [0, 0, 1.0], [3.4, 2.6, 3.4], '#d8322a', { rx: Math.PI / 2 });
        for (var k = 0; k < 3; k++) { var b = child(g, [0, 0, 0], 0, 0, k * TAU / 3); pen.part(child(b, [0, 9.2, 0], 0, 0.35, 0), 'box', [0, 0, 0], [3.0, 17, 0.5], '#474e5c'); pen.part(child(b, [0, 16.8, 0], 0, 0.35, 0), 'box', [0, 0, 0], [2.9, 1.9, 0.56], '#f6c21e'); }
      } };
    });
    Rigs.register('mg_tyreswing', function (spec) {
      return { radius: 20, draw: function (pen, t) {
        var a = Math.sin(t * 1.25) * 0.55, L = 10.4, c = child(frame(spec.p), [0, 0, 0], a, 0, 0);
        pen.part(c, 'box', [0, -L / 2 + 0.6, 0], [0.24, L - 1.4, 0.24], '#a8824a'); var g = child(c, [0, -L, 0], 0, 0, 0);
        pen.part(g, 'torus', [0, 0, 0], [4.4, 5, 4.4], '#26262c', { rx: Math.PI / 2, ry: 0 });
        person(pen, child(g, [0, -1.15, 0.1], -a * 0.3, 0, 0), merge({ sit: 'chair', seat: 0.1, la: -2.3, ra: -2.3, lean: -a * 0.5, ll: -0.2 - a * 0.6, rl: -0.2 - a * 0.6, scale: 0.8, hat: 'cap', hatColour: '#f6c21e' }));
      } };
    });
    // --------------------------------------------------------- the regret
    var DIP = [[38, 60], [66, 32], [76, 27.2], [86, 27], [96, 31], [118, 49]];
    Rigs.register('mg_coaster', function (spec, ctx) {
      /* One train, in the dip since the day it shut: up one side, not quite
         far enough, back, up the other.  Its passengers have stopped
         screaming and taken up waving. */
      var ox = spec.p[0] - 81, st = {}, base = spec.p[1] - 27;
      function y(x) { for (var i = 0; i < DIP.length - 1; i++) { var a = DIP[i], b = DIP[i + 1]; if (x <= b[0]) { var k = clamp((x - a[0]) / (b[0] - a[0]), 0, 1); return lerp(a[1], b[1], Math.abs(b[1] - a[1]) > 20 ? smooth(k) : k); } } return 49; }
      return { radius: 60, draw: function (pen, t, c2) {
        var w = t * 0.62, c = 81 + Math.sin(w) * 24, v = Math.cos(w);
        for (var k = 0; k < 3; k++) {
          var x = c + (k - 1) * 6.6, yy = y(x), sl = Math.atan2(y(x + 1.5) - y(x - 1.5), 3), f = child(frame([ox + x, base + yy + 0.5, spec.p[2]], Math.PI / 2), [0, 0, 0], -sl, 0, 0), s;
          pen.part(f, 'box', [0, 0.9, 0], [3.8, 1.0, 5.6], ['#2a5fd0', '#f6c21e', '#2a5fd0'][k]); pen.part(f, 'box', [0, 1.9, 2.5], [3.8, 1.4, 0.5], ['#2a5fd0', '#f6c21e', '#2a5fd0'][k]);
          for (s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 1.8, 1.7, 0], [0.3, 1.0, 5.4], '#f6f2ea'); pen.part(f, 'cyl', [s * 1.7, 0.1, 1.7], [0.9, 0.4, 0.9], '#2a2430', { rz: Math.PI / 2 }); pen.part(f, 'cyl', [s * 1.7, 0.1, -1.7], [0.9, 0.4, 0.9], '#2a2430', { rz: Math.PI / 2 }); }
          if (k === 2) pen.part(f, 'box', [0, 1.6, 2.9], [1.6, 0.5, 0.3], '#fff2c0', NEON);
          [[-0.95, 0.9], [0.95, 0.9], [-0.95, -1.4], [0.95, -1.4]].forEach(function (q, j) {
            if ((k * 4 + j) % 5 === 3) return;
            var up = Math.abs(v) > 0.55 ? 1 : 0, sd = k * 4 + j, M = global.Mannequin;
            person(pen, child(f, [q[0], 1.2, q[1]], 0, 0, 0), merge({ sit: 'chair', seat: 0.3, lean: -v * 0.12 }, up ? { la: -2.8 + Math.sin(t * 5 + sd) * 0.15, ra: -2.8 - Math.sin(t * 5 + sd) * 0.15, lx: 0.2, rx: 0.2 } : (sd % 2 && M ? M.wave(t + sd, -1) : { la: -0.9, ra: -0.9 }), { hat: [null, 'cap', 'sunhat', 'beanie'][sd % 4], hatColour: CARS[(sd * 3) % 10] }));
          });
        }
        every(c2, st, t, spec.p, 60, 5, 'rr_rumble', 0.25);
      } };
    });
    Rigs.register('mg_bulbs', function (spec) {
      var w = (spec.w || 30) / 2, h = (spec.h || 6) / 2, pts = [], k;
      for (k = 0; k < 15; k++) { pts.push([-w + k * w / 7, h]); pts.push([w - k * w / 7, -h]); }
      for (k = 1; k < 3; k++) { pts.push([-w, -h + k * h / 1.5]); pts.push([w, h - k * h / 1.5]); }
      return { radius: 40, draw: function (pen, t) { var f = frame(spec.p, Math.PI), n = Math.floor(t * 5); pts.forEach(function (p, i) { var dead = h1(i * 5) < 0.14, on = !dead && (i + n) % 3 !== 0; pen.part(f, 'sph', [p[0], p[1], 0], [0.7, 0.7, 0.7], on ? '#ffe27a' : '#6a5a3a', on ? NEON : null); }); } };
    });
    Rigs.register('mg_lostbits', function (spec, ctx) {
      // a few of them have not given up: the remote crawls, a key turns
      // over, a compass hunts about
      return { radius: 40, draw: function (pen, t, c2) {
        var P = spec.p, f = frame(P), u = (t * 0.05) % 1, a = u * TAU;
        var g = child(f, [Math.cos(a) * 16.5, 7.2, Math.sin(a) * 12.4], 0, -a, 0); pen.part(g, 'box', [0, 0.3, 0], [0.7, 0.4, 2.0], '#1a1a22'); for (var k = 0; k < 4; k++) pen.part(g, 'box', [0, 0.54, -0.6 + k * 0.36], [0.4, 0.08, 0.2], ['#ff4a3a', '#f4ead4', '#f4ead4', '#5aff7a'][k], NEON);
        for (k = 0; k < 6; k++) pen.part(g, 'box', [(k % 2 ? 1 : -1) * 0.5, 0.14, -0.6 + Math.floor(k / 2) * 0.6], [0.5, 0.1, 0.1], '#1a1a22', { ry: Math.sin(t * 12 + k * 2) * 0.5 });
        var n = nearest(c2, [P[0] + 22, 0, P[2] - 13]), b = n.p ? Math.atan2(n.p.pos[0] - P[0] - 22, n.p.pos[2] - P[2] + 13) + Math.PI : t; // it points at anybody else's way
        g = child(f, [22, 3.7, -13], 0, 0, 0); pen.part(g, 'cyl', [0, 0.4, 0], [4.4, 0.8, 4.4], '#e8b23a', METAL); pen.part(g, 'cyl', [0, 0.84, 0], [3.8, 0.1, 3.8], '#f6f0e0'); pen.part(child(g, [0, 1.0, 0], 0, b + Math.sin(t * 5) * 0.3, 0), 'box', [0, 0, 0.8], [0.4, 0.14, 1.7], '#d8322a'); pen.part(child(g, [0, 1.0, 0], 0, b + Math.sin(t * 5) * 0.3, 0), 'box', [0, 0, -0.8], [0.4, 0.14, 1.7], '#2a2430');
      } };
    });

    // --------------------------------------------------------- the robots
    /* The Sleeper's head.  It nods; it is nearly off; then the crane goes
       over, or you come up its legs, and the eyes come on. */
    Rigs.register('mg_sleeperhead', function (spec, ctx) {
      var wake = 0, yaw = -Math.PI / 2, st = {};
      return { radius: 60, update: function (dt, t, c2) {
        dt = Math.min(dt, 0.1); var n = nearest(c2, [spec.p[0] - 30, 0, spec.p[2]]), w = n.d < 52 || crane.phase !== 'idle' ? 1 : (Math.sin(t * 0.19) > 0.72 ? 0.7 : 0); if (w > 0.8 && wake < 0.3 && c2 && c2.sound && t > (st.s || 0)) { st.s = t + 14; c2.sound('rr_mg_robot', spec.p, 0.8); }
        wake = ease(wake, w, 1.6, dt); var to = n.d < 52 && n.p ? Math.atan2(n.p.pos[0] - spec.p[0], n.p.pos[2] - spec.p[2]) : crane.target && crane.phase !== 'idle' ? Math.atan2(crane.target[0] - spec.p[0], crane.target[2] - spec.p[2]) : -Math.PI / 2;
        var off = clamp(wrap(to + Math.PI / 2), -0.9, 0.9); yaw += wrap(-Math.PI / 2 + off * wake - yaw) * (1 - Math.exp(-1.4 * dt));
      }, draw: function (pen, t) {
        var c = '#e8b03a', d = '#b8842a', j = '#6a727c', nod = 0.3 * (1 - wake) + Math.sin(t * 0.8) * 0.03, f = child(frame(spec.p, yaw), [0, 1, 0], nod, 0, 0.08 * (1 - wake)), s;
        pen.part(f, 'box', [0, 0.6, 0], [9, 4, 9], j); pen.part(f, 'box', [0, 11, 0.6], [22, 18, 18], c, { dec: 'mg_sheet2', dw: 1 });
        pen.part(f, 'box', [0, 20.6, 0.2], [18, 1.6, 15], d); pen.part(f, 'box', [0, 13, 9.7], [18, 6.6, 0.6], '#1c1a24');
        for (s = -1; s <= 1; s += 2) {
          var lid = 1 - smooth(wake) * 0.92, bl = (t * 0.27) % 1 > 0.97 ? 1 : 0; lid = Math.max(lid, bl);
          pen.part(f, 'box', [s * 4.6, 13, 10.1], [5.4, 5.0, 0.3], hex(0.25 + 0.3 * wake, 0.5 + 0.5 * wake, 0.5 + 0.4 * wake), wake > 0.1 ? NEON : null);
          pen.part(f, 'box', [s * 4.6, 12.8, 10.35], [1.9, 2.2, 0.2], '#10202a'); pen.part(f, 'box', [s * 4.6, 15.6 - lid * 2.5, 10.5], [5.9, 0.5 + lid * 5, 0.5], d);
          if (wake > 0.3) pen.part(f, 'box', [s * 4.6, 13, 30], [7, 7, 40], '#8affe0', { m: 'neon', a: 0.045 * wake });
          pen.part(f, 'box', [s * 11.8, 11, 0], [2.4, 7, 7], j); pen.part(f, 'cyl', [s * 13.3, 11, 0], [4.2, 1, 4.2], '#d8322a', { rz: Math.PI / 2 });
        }
        for (s = 0; s < 6; s++) pen.part(f, 'box', [-5 + s * 2, 5.4, 9.8], [1.3, 2.6, 0.5], Math.sin(t * 9 + s * 2) > 0.2 && wake > 0.6 ? '#ffe27a' : '#3a3440', wake > 0.6 ? NEON : null);
        pen.rod(Rigs.point(f, [5, 21, 0]), Rigs.point(f, [6.5, 31, -1]), 0.5, j); pen.part(f, 'sph', [6.6, 31.6, -1], [1.9, 1.9, 1.9], Math.sin(t * 2) > 0 ? '#ff4a3a' : '#5a1a14', Math.sin(t * 2) > 0 ? NEON : null);
        if (wake < 0.4) for (s = 0; s < 3; s++) { var u = (t * 0.22 + s / 3) % 1; pen.part(child(f, [9 + u * 9, 22 + u * 14, 2], 0, 0, 0.2), 'box', [0, 0, 0], [1.2 + u * 2, 0.4, 0.3], '#ffffff', { a: 0.7 * (1 - u) }); pen.part(child(f, [9 + u * 9, 22 + u * 14 - 1 - u, 2], 0, 0, 0.9), 'box', [0, 0, 0], [1.4 + u * 2, 0.4, 0.3], '#ffffff', { a: 0.7 * (1 - u) }); pen.part(child(f, [9 + u * 9, 22 + u * 14 - 2 - u * 2, 2], 0, 0, 0.2), 'box', [0, 0, 0], [1.2 + u * 2, 0.4, 0.3], '#ffffff', { a: 0.7 * (1 - u) }); }
      } };
    });
    /* ... and the arm it waves: once in a while, slowly, at nobody. */
    Rigs.register('mg_sleeperarm', function (spec) {
      return { radius: 60, draw: function (pen, t) {
        var T = 21, u = t % T, k = u < 3 ? smooth(u / 3) : u < 11 ? 1 : u < 14 ? 1 - smooth((u - 11) / 3) : 0, wv = k > 0.95 ? Math.sin((u - 3) * 2.2) * 0.42 : 0, c = '#e8b03a', d = '#b8842a', j = '#6a727c';
        // down by its side, or up in the air: out (to +z), then the forearm
        var f = frame(spec.p), a = child(f, [0, 0, 2], lerp(Math.PI / 2 - 0.12, -0.62, k), 0, 0);
        pen.part(f, 'cyl', [0, 0, 1.4], [12, 6, 12], j, { rx: Math.PI / 2 }); pen.part(a, 'box', [0, 0, 10], [9, 9, 17], c, { dec: 'mg_sheet1', dw: 1 });
        var e = child(a, [0, 0, 20], lerp(0.1, -0.5, k) + wv * 0.5, 0, 0); pen.part(e, 'cyl', [0, 0, 0], [9.4, 9.8, 9.4], j, { rz: Math.PI / 2 }); pen.part(e, 'box', [0, 0, 10], [8, 8, 15], c, { dec: 'mg_sheet1', dw: 1 }); pen.part(e, 'box', [0, 0, 14], [8.6, 8.6, 1.6], '#1fa396');
        var h = child(e, [0, 0, 19], wv, 0, 0); pen.part(h, 'box', [0, 0, 3], [9, 4, 7], d); for (var q = 0; q < 4; q++) pen.part(child(h, [-3.3 + q * 2.2, 0, 6.5], Math.sin(t * 2 + q) * 0.08 - (1 - k) * 0.5, 0, 0), 'box', [0, 0, 3], [1.7, 1.9, 6.2], j); pen.part(child(h, [5, 0, 1.6], 0, 0.7, 0), 'box', [0, 0, 2.4], [1.9, 1.9, 5], j);
      } };
    });
    Rigs.register('mg_heart', function (spec, ctx) {
      var st = {};
      return { radius: 26, draw: function (pen, t, c2) {
        var f = frame(spec.p), b = Math.pow(Math.max(0, Math.sin(t * 2.4)), 6) + 0.6 * Math.pow(Math.max(0, Math.sin(t * 2.4 - 0.7)), 6), k;
        pen.part(f, 'box', [0, -4.4, 0], [1.6, 3.6, 1.6], '#8a939a', METAL); pen.part(f, 'box', [0, 7, 0], [1.2, 10, 1.2], '#8a939a', METAL);
        for (k = 0; k < 4; k++) { var g = child(f, [0, 0, 0], k * 0.8, t * (k % 2 ? 0.5 : -0.4), k * 0.5); pen.part(g, 'torus', [0, 0, 0], [7.4 - k * 0.8, 3, 7.4 - k * 0.8], k % 2 ? '#e8b23a' : '#c8d0d8', METAL); }
        pen.part(f, 'box', [0, 0, 0], [3.0 + b * 0.8, 3.0 + b * 0.8, 3.0 + b * 0.8], hex(1, 0.35 + 0.3 * b, 0.45), { m: 'neon', ry: t * 0.6, rx: 0.6 }); pen.part(f, 'sph', [0, 0, 0], [11 + b * 5, 11 + b * 5, 11 + b * 5], '#ff6a8a', { m: 'neon', a: 0.1 + 0.1 * b });
        for (k = 0; k < 6; k++) { var a = k * 1.047; pen.rod(Rigs.point(f, [Math.cos(a) * 2, -1, Math.sin(a) * 2]), Rigs.point(f, [Math.cos(a) * 4, -6, Math.sin(a) * 4]), 0.5, ['#d8322a', '#2a5fd0', '#f6c21e'][k % 3]); }
        if (b > 0.9 && t > (st.n || 0)) { st.n = t + 1; if (c2 && c2.sound && nearest(c2, spec.p).d < 26) c2.sound('rr_mg_tick', spec.p, 0.5); }
      } };
    });
    Rigs.register('mg_weldarm', function (spec) {
      var S = spec.p, Q = spec.q || [S[0] + 6, S[1], S[2]], sd = spec.seed || 0;
      return { radius: 20, draw: function (pen, t) {
        var T = 5 + sd, n = Math.floor(t / T + sd), u = (t / T + sd) % 1, a = [Q[0] + (h1(n) - 0.5) * 6, Q[1] + h1(n + 3) * 1.4, Q[2] + (h1(n + 5) - 0.5) * 2], b = [Q[0] + (h1(n + 1) - 0.5) * 6, Q[1] + h1(n + 4) * 1.4, Q[2] + (h1(n + 6) - 0.5) * 2], k = smooth(u * 4), tip = [lerp(a[0], b[0], k), lerp(a[1], b[1], k) + Math.sin(k * Math.PI) * 2, lerp(a[2], b[2], k)], on = u > 0.34 && u < 0.92;
        var el = [(S[0] + tip[0]) / 2 - (tip[2] - S[2]) * 0.1, S[1] + 7.4 + Math.sin(t + sd) * 0.2, (S[2] + tip[2]) / 2];
        pen.part(frame(S, Math.atan2(tip[0] - S[0], tip[2] - S[2])), 'cyl', [0, 0.8, 0], [2.8, 1.6, 2.8], '#474e5c'); pen.rod([S[0], S[1] + 1.4, S[2]], el, 1.3, '#f0701e', null, 'box'); pen.part(frame(el), 'sph', [0, 0, 0], [1.9, 1.9, 1.9], '#474e5c'); pen.rod(el, tip, 0.9, '#f0701e', null, 'box');
        if (on) { pen.part(frame(tip), 'sph', [0, 0, 0], [0.9, 0.9, 0.9], '#e8ffff', NEON); pen.part(frame(tip), 'sph', [0, 0, 0], [5 + Math.sin(t * 50), 5, 5], '#a8f0ff', { m: 'neon', a: 0.24 }); for (var q = 0; q < 8; q++) { var v = (t * 2.2 + q / 8) % 1, an = h1(q + Math.floor(t * 2.2 + q / 8) * 3) * TAU; pen.part(frame([tip[0] + Math.cos(an) * v * 3.4, tip[1] + v * 1.8 - v * v * 5.4, tip[2] + Math.sin(an) * v * 3.4]), 'box', [0, 0, 0], [0.22, 0.22, 0.22], '#ffe08a', { m: 'neon', a: 1 - v }); } }
      } };
    });

    // -------------------------------------------------- hall, hill, tunnel
    Rigs.register('mg_rollers', function (spec, ctx) {
      var W = spec.w || 20, st = {};
      return { radius: 30, draw: function (pen, t, c2) {
        for (var s = -1; s <= 1; s += 2) {
          var g = child(frame(spec.p), [0, 0, s * 2.5], -s * t * 0.9, 0, 0); pen.part(g, 'cyl', [0, 0, 0], [3.4, W, 3.4], '#5a6470', { rz: Math.PI / 2, m: 'metal' });
          for (var k = 0; k < 9; k++) for (var q = 0; q < 4; q++) { var h = child(g, [-W / 2 + (k + 0.5) * W / 9, 0, 0], q * Math.PI / 2 + (k % 2) * 0.78, 0, 0); pen.part(h, 'box', [0, 2.1, 0], [1.1, 1.5, 0.8], k % 2 ? '#d8dce2' : '#f0b81e', METAL); }
        }
        for (k = 0; k < 14; k++) { var v = (t * 0.8 + k / 14) % 1; pen.part(frame([spec.p[0] + (h1(k) - 0.5) * W * 0.8, spec.p[1] - 2 - v * v * 6, spec.p[2] + (h1(k * 3) - 0.5) * 2]), 'box', [0, 0, 0], [0.7, 0.4, 0.7], CARS[k % 10], { rx: t * 5 + k, ry: k }); }
        every(c2, st, t, spec.p, 46, 1.6, 'rr_mg_shred', 0.4);
      } };
    });
    Rigs.register('mg_hopper', function (spec) {
      var A = spec.p, B = spec.q;
      return { radius: 30, draw: function (pen, t) {
        // along the belt under the roof, off the end of it, into the teeth
        for (var k = 0; k < 2; k++) {
          var T = 10, n = Math.floor(t / T + k / 2), u = (t / T + k / 2) % 1, c = CARS[(n * 3 + k * 5) % 10], x = A[0], y, z, rx = 0, s = 1;
          if (u < 0.62) { z = lerp(A[2], B[2] + 7, u / 0.62); y = A[1] + 1.2; } else if (u < 0.72) { var v = (u - 0.62) / 0.1; z = lerp(B[2] + 7, B[2] + 0.5, v); y = lerp(A[1] + 1.2, B[1] + 5, v * v); rx = -v * 1.2; } else { v = (u - 0.72) / 0.28; z = B[2] + 0.5; y = lerp(B[1] + 5, B[1] - 1, v) + Math.sin(t * 30) * 0.1; rx = -1.2; s = 1 - v * 0.7; if (v > 0.96) continue; }
          var f = child(frame([x, y, z], Math.PI), [0, 0, 0], rx, 0, 0);
          pen.part(f, 'box', [0, 0, 0], [4.6, 2.0, 9 * s], c, { dec: 'mg_sheet1', dw: 1 }); if (s > 0.6) { pen.part(f, 'box', [0, 1.6, -0.6], [4.0, 1.5, 4.6], '#2a4a62', { m: 'glass' }); pen.part(f, 'box', [0, 2.4, -0.6], [3.8, 0.3, 4.4], c); }
        }
      } };
    });
    Rigs.register('mg_buzz', function (spec, ctx) {
      var st = {};
      return { radius: 20, draw: function (pen, t, c2) {
        // one letter or another is always on the way out
        var n = Math.floor(t * 0.7), bad = Math.floor(h1(n) * 7) === (spec.seed || 0), f = frame(spec.p); if (!bad) return; var fl = h1(Math.floor(t * 17)) > 0.45;
        if (!fl) pen.part(f, 'box', [0, 0, 0.1], [8.6, 10.4, 0.2], '#1a141c', { a: 0.72 }); else for (var q = 0; q < 4; q++) { var v = (t * 2 + q / 4) % 1; pen.part(f, 'box', [(h1(q + n) - 0.5) * 6, -4 - v * v * 9, 0.6 + v], [0.24, 0.24, 0.24], '#fff0a0', { m: 'neon', a: 1 - v }); }
        if (st.n !== n) { st.n = n; if (c2 && c2.sound && nearest(c2, spec.p).d < 40) c2.sound('rr_mg_buzz', spec.p, 0.5); }
      } };
    });
    Rigs.register('mg_neons', function (spec) {
      return { radius: 30, draw: function (pen, t) {
        var f = frame(spec.p, 0), k, on;
        if (spec.seed) { for (k = 0; k < 6; k++) { on = Math.floor(t * 5) % 6 === k; pen.part(f, 'box', [-7 + k * 2, 3, 0], [1.6, 1.6, 0.6], on ? '#ffffff' : '#ffd23a', NEON); } for (k = 0; k < 4; k++) { pen.part(f, 'box', [5 + k * 0.9, 3 + (3 - k) * 1.2, 0], [1.2, 1.6, 0.6], '#ffd23a', NEON); pen.part(f, 'box', [5 + k * 0.9, 3 - (3 - k) * 1.2, 0], [1.2, 1.6, 0.6], '#ffd23a', NEON); } return; }
        for (k = 0; k < 6; k++) { var w = 9 - k * 1.5; pen.part(f, 'box', [-w / 2, 9 - k * 1.4, 0], [0.9, 1.4, 0.6], '#3ae0f0', NEON); pen.part(f, 'box', [w / 2, 9 - k * 1.4, 0], [0.9, 1.4, 0.6], '#3ae0f0', NEON); }
        pen.part(f, 'box', [0, 9.8, 0], [10, 0.6, 0.6], '#3ae0f0', NEON); pen.part(f, 'box', [0, 0.6, 0], [0.7, 2.6, 0.6], '#3ae0f0', NEON); pen.part(f, 'box', [0, -0.6, 0], [5, 0.6, 0.6], '#3ae0f0', NEON); var fill = (Math.sin(t * 0.8) + 1) / 2; for (k = 0; k < 4; k++) if (k / 4 <= fill) pen.part(f, 'box', [0, 4 + k * 1.2, 0], [2.6 + k * 1.3, 0.9, 0.4], '#ff5fa2', NEON); pen.part(f, 'sph', [2.6, 10.6, 0], [1.9, 1.9, 1.0], '#8fd63a', NEON);
      } };
    });
    Rigs.register('mg_roller', function (spec, ctx) {
      // down the big dune inside a tractor tyre, then the long walk back up
      var path = spec.path, n = path.length;
      return { radius: 60, draw: function (pen, t) {
        var T = 19, u = t % T, dn = u < 5.2, k = dn ? Math.pow(u / 5.2, 1.5) : u < 7 ? 1 : 1 - (u - 7) / 11.4; k = clamp(k, 0, 1); var q = k * (n - 1), i = Math.min(n - 2, Math.floor(q)), v = q - i, a = path[i], b = path[i + 1], p = [lerp(a[0], b[0], v), lerp(a[1], b[1], v), lerp(a[2], b[2], v)], yaw = Math.atan2(path[n - 1][0] - path[0][0], path[n - 1][2] - path[0][2]);
        if (dn) { var g = child(frame([p[0], p[1] + 3.4 + Math.abs(Math.sin(u * 7)) * 0.7, p[2]], yaw), [0, 0, 0], k * 22, 0, 0); pen.part(g, 'torus', [0, 0, 0], [7.4, 10, 7.4], '#26262c', { rz: Math.PI / 2 }); person(pen, child(g, [0, -2.7, 0], 0, 0, 0), { la: -2.7, ra: -2.7, lx: 0.5, rx: 0.5, spread: 0.45, scale: 0.86, hat: 'hardhat' }); }
        else { var M = global.Mannequin; g = frame([p[0], p[1], p[2]], yaw + Math.PI); if (u < 7) { person(pen, g, merge(M && M.cheer(t, 2), { hat: 'hardhat' })); pen.part(g, 'torus', [3.6, 1.2, 1], [7.4, 8, 7.4], '#26262c'); } else { var h = child(g, [0, 3.7, 3.3], -(u - 7) * 1.5, 0, 0); pen.part(h, 'torus', [0, 0, 0], [7.4, 8, 7.4], '#26262c', { rz: Math.PI / 2 }); person(pen, g, merge(M && M.walk(u * 6, 0.5), { la: -1.3, ra: -1.3, lean: 0.25, hat: 'hardhat' })); } }
      } };
    });
    Rigs.register('mg_sledge', function (spec) {
      // three on a fridge door
      var path = spec.path, n = path.length;
      return { radius: 60, draw: function (pen, t) {
        var T = 12, u = t % T, k = u < 4 ? Math.pow(u / 4, 1.4) : u < 5.5 ? 1 : 1 - (u - 5.5) / 6.5, q = clamp(k, 0, 0.9999) * (n - 1), i = Math.floor(q), v = q - i, a = path[i], b = path[Math.min(n - 1, i + 1)], yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), pit = Math.atan2(a[1] - b[1], Math.hypot(b[0] - a[0], b[2] - a[2])), up = u > 5.5, j, M = global.Mannequin;
        var f = child(frame([lerp(a[0], b[0], v), lerp(a[1], b[1], v) + 0.5 + (up ? 0 : Math.abs(Math.sin(u * 5)) * 0.4), lerp(a[2], b[2], v)], yaw), [0, 0, 0], pit, 0, 0);
        if (!up) { pen.part(f, 'box', [0, 0, 0], [3.6, 0.5, 9], '#f8c8d4', { dec: 'mg_fridge1' }); for (j = 0; j < 3; j++) person(pen, child(f, [0, 0.25, 2.6 - j * 2.5], 0, 0, 0), { sit: 'ground', la: -2.6 + Math.sin(t * 6 + j) * 0.3, ra: -2.6 - Math.sin(t * 6 + j) * 0.3, lean: -0.2, scale: 0.8, hat: 'beanie', hatColour: CARS[j * 3], kit: ['scarf'] }); for (j = 0; j < 6; j++) { var w = (t * 2 + j / 6) % 1; pen.part(f, 'sph', [(j % 2 ? 1 : -1) * (1.8 + w * 2), 0.4 + w * 1.6, -4 - w * 2], [0.8, 0.6, 0.8], '#ffffff', { a: 0.7 * (1 - w) }); } }
        else { for (j = 0; j < 3; j++) person(pen, child(frame([lerp(a[0], b[0], v) + j * 1.0 - 1, lerp(a[1], b[1], v), lerp(a[2], b[2], v) - j * 2.4], yaw + Math.PI), [0, 0, 0], 0, 0, 0), merge(M && M.walk(t * 6 + j, 0.5), { ra: -3.0, la: -3.0, scale: 0.8, hat: 'beanie', hatColour: CARS[j * 3], kit: ['scarf'] })); pen.part(child(frame([lerp(a[0], b[0], v), lerp(a[1], b[1], v) + 4.9, lerp(a[2], b[2], v) - 2.4], yaw), [0, 0, 0], -pit, 0, 0), 'box', [0, 0, 0], [3.6, 0.5, 9], '#f8c8d4', { dec: 'mg_fridge1' }); }
      } };
    });

    // ------------------------------------------------------- the two ends
    Rigs.register('mg_ladle', function (spec, ctx) {
      var F = spec.floor || spec.p[1] - 24, st = {};
      return { radius: 50, draw: function (pen, t, c2) {
        var P = spec.p, T = 14, n = Math.floor(t / T), u = t - n * T, mould = [343.6, 350.6, 357.6, 364.6, 371.6, 378.6], i = n % 6, j = (n + 1) % 6, ox = P[0] - 362, x = ox + lerp(mould[i], mould[j], smooth((u - 10.5) / 3)), tip = u < 2 ? 0 : u < 4 ? smooth((u - 2) / 2) : u < 8.6 ? 1 : 1 - smooth((u - 8.6) / 1.6), y = F + 12;
        pen.part(frame([P[0], P[1], P[2]]), 'box', [0, 0, 0], [44, 1.4, 1.6], '#f0b81e', { dec: 'hazard' }); pen.part(frame([x, P[1] - 1, P[2]]), 'box', [0, 0, 0], [4, 1.4, 4], '#474e5c'); pen.rod([x - 2.6, P[1] - 1, P[2]], [x - 2.6, y + 1.6, P[2]], 0.4, '#2a2430'); pen.rod([x + 2.6, P[1] - 1, P[2]], [x + 2.6, y + 1.6, P[2]], 0.4, '#2a2430');
        var g = child(frame([x, y, P[2]]), [0, 0, 0], tip * 1.05, 0, 0); pen.part(g, 'cyl', [0, -0.6, 0], [6.2, 6.4, 6.2], '#3a3440'); pen.part(g, 'cyl', [0, 2.4, 0], [6.8, 0.8, 6.8], '#5a5060'); pen.part(g, 'cyl', [0, 2.64, 0], [5.4, 0.4, 5.4], '#ffb43a', NEON); pen.part(g, 'box', [0, 2.3, 3.5], [1.8, 0.9, 1.6], '#3a3440');
        if (tip > 0.85) { for (var k = 0; k < 7; k++) { var v = (t * 1.8 + k / 7) % 1; pen.part(frame([x + Math.sin(k) * 0.16, y - 1.5 - v * (y - F - 2), P[2] + 3.0 - v * 1.0]), 'box', [0, 0, 0], [0.9, 2.2, 0.9], k % 2 ? '#ffe27a' : '#ff9a2a', NEON); } pen.part(frame([x, F + 0.6, P[2] + 1]), 'sph', [0, 0, 0], [7, 4, 6], '#ffb43a', { m: 'neon', a: 0.3 }); for (k = 0; k < 10; k++) { v = (t * 1.5 + k / 10) % 1; var a = k * 2.4; pen.part(frame([x + Math.cos(a) * v * 4, F + 0.6 + v * 4 - v * v * 5, P[2] + 1 + Math.sin(a) * v * 4]), 'box', [0, 0, 0], [0.24, 0.24, 0.24], '#fff0a0', { m: 'neon', a: 1 - v }); } if (st.n !== n) { st.n = n; if (c2 && c2.sound && nearest(c2, P).d < 70) c2.sound('rr_mg_pour', P, 0.6); } }
      } };
    });
    Rigs.register('mg_fires', function (spec) {
      return { radius: 30, draw: function (pen, t) { for (var k = 0; k < 13; k++) { var u = (t * (0.8 + h1(k) * 0.5) + h1(k * 3)) % 1, z = (h1(k * 5) - 0.5) * 11, w = 2.6 * (1 - u); pen.part(frame([spec.p[0] - u * 1.6, spec.p[1] + 1 + u * 8, spec.p[2] + z]), 'box', [0, 0, 0], [0.5, w * 1.7, w], ['#ffe27a', '#ffa82a', '#ff6a1a'][k % 3], { m: 'neon', a: 0.85 * (1 - u), rx: u * 2 + k }); } pen.part(frame(spec.p), 'sph', [-6, 4, 0], [22, 18, 26], '#ff9a2a', { m: 'neon', a: 0.07 + 0.02 * Math.sin(t * 9) }); } };
    });
    Rigs.register('mg_exhibits', function (spec) {
      var k = spec.seed || 0;
      return { radius: 20, draw: function (pen, t) {
        var f = frame(spec.p, t * 0.35 + k), c = ['#d8322a', '#3a7ae0', '#f4ead4', '#f0609c', '#2ab8e0'][k % 5], b = Math.sin(t * 1.1 + k) * 0.25;
        var g = child(f, [0, 3.1 + b, 0], k * 0.3, 0, [0.2, 0, 0.5, 0.15, 0][k % 5]);
        if (k === 3) { pen.part(g, 'box', [-1.1, 0, 0], [2.0, 3.6, 3.0], '#f0609c', { dec: 'mg_cube1', dw: 1, rz: 0.24 }); pen.part(g, 'box', [1.1, 0, 0], [2.0, 3.6, 3.0], '#d8322a', { dec: 'mg_cube3', dw: 1, rz: -0.24 }); }
        else pen.part(g, 'box', [0, 0, 0], [3.7, 3.5, 3.7], c, { dec: 'mg_cube' + (1 + k % 4), dw: 1 });
        if (k === 4) for (var q = 0; q < 4; q++) { var u = (t * 0.4 + q / 4) % 1; pen.part(g, 'box', [1.2 * (q % 2 ? 1 : -1), -1.8 - u * 1.6, (q > 1 ? 1 : -1)], [0.22, 0.5 + u, 0.22], c, { a: 1 - u }); }
        pen.part(f, 'cone', [0, 12.5, 0], [8, 19, 8], '#fff0fa', { m: 'neon', a: 0.045 });
      } };
    });

    // --------------------------------------------------- the house band
    /* Kinetic: a drummer made of drums, a tuba of exhaust, a bass that is a
       plank and a washtub, and a singer who is mostly a horn. */
    Rigs.register('mg_band', function (spec, ctx) {
      var st = {};
      return { radius: 50, draw: function (pen, t, c2) {
        var b = t * 4.17, hit = Math.pow(Math.max(0, Math.cos(b * Math.PI)), 8), hit2 = Math.pow(Math.max(0, Math.cos(b * Math.PI + Math.PI)), 8), f = frame(spec.p, -Math.PI / 2), g, k, s;
        // drums
        g = child(f, [-10, 0, -2], 0, 0.3, 0); pen.part(g, 'cyl', [0, 2.8, 1.6], [5.4, 2.4, 5.4], '#d8322a', { rx: Math.PI / 2 }); pen.part(g, 'cyl', [0, 2.8, 2.86], [4.8, 0.12, 4.8], '#f6f0e0', { rx: Math.PI / 2 }); for (s = -1; s <= 1; s += 2) { pen.part(g, 'cyl', [s * 3.4, 3.2, 0.6], [2.8, 2, 2.8], '#2ab8e0'); pen.part(g, 'cyl', [s * 4.6, 5.8 - 0.3 * (s > 0 ? hit : hit2), 0], [3.2, 0.14, 3.2], '#e8b23a', { m: 'metal', rz: s * 0.2 + 0.1 * hit }); pen.part(g, 'cyl', [s * 4.6, 2.8, 0], [0.2, 5.6, 0.2], '#8a939a'); }
        pen.part(g, 'cyl', [0, 5.2, -1.6], [3.2, 4.4, 3.2], '#5cbf3a'); pen.part(g, 'box', [0, 8.5, -1.6], [2.6, 2.2, 2.4], '#c8d0d8', { dec: 'mg_botface2' }); for (s = -1; s <= 1; s += 2) { var h = child(g, [s * 1.9, 6.8, -1.2], -1.0 + 0.9 * (s > 0 ? hit : hit2), 0, 0); pen.part(h, 'box', [0, 0, 1.4], [0.6, 0.6, 3.0], '#8a939a'); pen.part(h, 'box', [0, 0, 3.6], [0.24, 0.24, 2.2], '#c8a060'); }
        // tuba
        g = child(f, [-2.6, 0, -4], 0, 0.1, 0); var bl = Math.max(0, Math.sin(b * Math.PI / 2)); pen.part(g, 'box', [0, 2.6, 0], [2.6, 5.2, 2.2], '#8248d4', { dec: 'mg_botchest' }); pen.part(g, 'box', [0, 6.4, 0], [2.4, 2.0, 2.2], '#c8d0d8', { dec: 'mg_botface1' }); pen.part(g, 'torus', [2.6, 4.4, 0.6], [5, 4, 5], '#e8b23a', { rx: Math.PI / 2, m: 'metal' }); pen.part(g, 'cyl', [3.2, 8.4, 0.6], [1.0, 5, 1.0], '#e8b23a', METAL); pen.part(g, 'cone', [3.2, 11.6, 0.6], [5 + bl, 3.4, 5 + bl], '#e8b23a', { m: 'metal', rx: Math.PI }); pen.part(g, 'torus', [3.2, 13.6 + bl * 3, 0.6], [3 + bl * 4, 0.9, 3 + bl * 4], '#fff0c0', { a: 0.5 * (1 - bl) });
        // bass
        g = child(f, [5, 0, -3.4], 0, -0.2, 0); pen.part(g, 'cyl', [1.8, 1.4, 1.4], [4.4, 2.8, 4.4], '#8a939a', METAL); pen.part(g, 'box', [1.8, 6.4, 1.2], [0.5, 8.6, 0.5], '#8a5a3a', { rz: 0.1 * Math.sin(b * Math.PI / 2) }); pen.part(g, 'box', [-1, 3, 0], [2.6, 6, 2.2], '#f0701e', { dec: 'mg_botchest' }); pen.part(g, 'box', [-1, 7.3, 0], [2.4, 2.0, 2.2], '#c8d0d8', { dec: 'mg_botface3', rz: 0.16 * Math.sin(b * Math.PI / 2) }); h = child(g, [0.4, 5.2, 0.8], -1.2 + 0.3 * hit2, 0.3, 0); pen.part(h, 'box', [0, 0, 1.3], [0.6, 0.6, 2.8], '#8a939a');
        // the singer, out in front, turning to whoever is listening
        var n = nearest(c2, spec.p), a = n.p && n.d < 60 ? Math.atan2(n.p.pos[0] - spec.p[0] + 6, n.p.pos[2] - spec.p[2]) + Math.PI / 2 : Math.sin(t * 0.5) * 0.5; a = clamp(wrap(a), -0.9, 0.9);
        g = child(f, [0, Math.abs(Math.sin(b * Math.PI / 2)) * 0.5, 4.4], 0, a, 0); pen.part(g, 'cyl', [0, 1.0, 0], [2.6, 2, 2.6], '#1a1a22'); pen.part(g, 'box', [0, 3.8, 0], [2.8, 4, 2.2], '#f0609c', { dec: 'mg_botchest' }); var sing = 0.5 + 0.5 * Math.sin(t * 7) * Math.sin(t * 1.3); pen.part(g, 'cone', [0, 7.4, 1.0], [3.2 + sing, 4.4, 3.2 + sing], '#f6c21e', { rx: -Math.PI / 2 - 0.2 }); pen.part(g, 'box', [0, 7.4, -0.6], [1.8, 1.8, 1.4], '#c8d0d8'); for (s = -1; s <= 1; s += 2) { h = child(g, [s * 1.8, 5.2, 0], -1.4 - 0.5 * Math.sin(t * 2.1 + s), s * 0.4, s * 0.3); pen.part(h, 'box', [0, 0, 1.4], [0.6, 0.6, 3.0], '#8a939a'); pen.part(h, 'box', [0, 0, 3.1], [1.2, 0.5, 1.0], '#f6f2ea'); }
        for (k = 0; k < 5; k++) { var u = (t * 0.28 + k / 5) % 1, q = child(f, [-4 + k * 2.4 + Math.sin(u * 7 + k) * 1.6, 9 + u * 13, 5 + u * 5], 0, 0, Math.sin(t * 2 + k) * 0.3); pen.part(q, 'box', [0, 0, 0], [0.9, 0.7, 0.2], CARS[k * 2], { m: 'neon', a: 1 - u }); pen.part(q, 'box', [0.36, 1.0, 0], [0.18, 2, 0.2], CARS[k * 2], { m: 'neon', a: 1 - u }); }
        every(c2, st, t, spec.p, 62, 1.5, 'rr_mg_band', 0.5);
      } };
    });
    Rigs.register('mg_mirrorball', function (spec) {
      var A = spec.p, B = spec.q, mid = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2 - 6, (A[2] + B[2]) / 2];
      return { at: mid, radius: 60, draw: function (pen, t) {
        var last = A, k, q; for (k = 1; k <= 8; k++) { var u = k / 8; q = [lerp(A[0], B[0], u), lerp(A[1], B[1], u) - Math.sin(u * Math.PI) * 4, lerp(A[2], B[2], u)]; pen.rod(last, q, 0.16, '#2a2430', null, 'box'); if (k < 8) { pen.part(frame(q), 'box', [0, -0.6, 0], [0.8, 1.0, 0.8], CARS[(k * 3) % 10], NEON); } last = q; }
        var f = frame([mid[0], mid[1], mid[2]], t * 0.6); pen.part(f, 'box', [0, 3.0, 0], [0.16, 3, 0.16], '#2a2430'); pen.part(f, 'sph', [0, 0, 0], [5, 5, 5], '#e8f4ff', METAL);
        for (k = 0; k < 22; k++) { var a = k * 2.4, h = -0.85 + 1.7 * (k + 0.5) / 22, r = Math.sqrt(1 - h * h), on = Math.sin(t * 3 + k * 1.7) > 0.2; if (on) pen.part(f, 'box', [Math.cos(a) * r * 2.5, h * 2.5, Math.sin(a) * r * 2.5], [0.66, 0.66, 0.66], ['#ffffff', '#ff9ad0', '#9af0ff', '#ffe89a'][k % 4], NEON); }
        for (k = 0; k < 7; k++) { a = t * 0.6 + k * 0.9; var R = 9 + (k % 3) * 8; pen.part(frame([mid[0] + Math.cos(a) * R, mid[1] - 20 + 0.0, mid[2] + Math.sin(a) * R]), 'sph', [0, 0, 0], [3, 3, 3], ['#ff9ad0', '#9af0ff', '#ffe89a'][k % 3], { m: 'neon', a: 0.16 }); }
      } };
    });

    // ---------------------------------------------------------- the people
    /* Everybody in the yard, by what they are up to.  A role is a list of
       places (in the spec's own frame: x, z, which way they face) and what
       somebody in one of them does. */
    var HATS = ['cap', 'hardhat', 'beanie', 'bowler', 'sunhat', 'bandana', 'bucket', 'beret', 'boater', 'visor'];
    function around(n, r, off) { var out = []; for (var k = 0; k < n; k++) { var a = k * TAU / n + (off || 0); out.push([Math.sin(a) * r, Math.cos(a) * r, a + Math.PI]); } return out; }
    var ROLES = {
      clerk: { at: [[0, 0, 0]], pose: function (M, t, s, k) { return merge(M.idle(t, s), M.talk(t, s, 1), { hat: 'visor', hatColour: '#3a8a5a', kit: ['lanyard'], hold: 'mug' }); } },
      clerk2: { at: [[0, 0, Math.PI]], pose: function (M, t, s) { var stamp = Math.sin(t * 2.2) > 0.6; return merge(M.idle(t, s), { hat: 'peaked', hatColour: '#8248d4', ra: stamp ? -0.6 : -1.4, la: -0.9, nod: 0.2 }); } },
      barkeep: { at: [[0, 0, 0]], pose: function (M, t, s) { return merge(M.idle(t, s), { aimL: [0.5, 0.9 + Math.sin(t * 5) * 0.1, 1.3], aimR: [-0.2 + Math.sin(t * 5) * 0.2, 0.9, 1.4], kit: [{ k: 'apron', c: '#3a5a4a' }, 'tie'], holdL: 'beer' }); } },
      cook: { at: [[0, 0, Math.PI / 2]], pose: function (M, t, s) { var flip = Math.pow(Math.max(0, Math.sin(t * 1.3)), 10); return merge(M.idle(t, s), { ra: -1.3 - flip * 0.7, la: -0.9, hat: 'chef', kit: ['apron'], hold: function (pen, h) { pen.part(h, 'cyl', [0, 0.1, 0.9], [1.5, 0.2, 1.5], '#2a2430', METAL); pen.part(h, 'sph', [0, 0.3 + flip * 2.6, 0.9], [0.9, 0.16, 0.9], '#ffffff', { rx: flip * 6 }); pen.part(h, 'sph', [0, 0.4 + flip * 2.6, 0.9], [0.34, 0.2, 0.34], '#ffc21e'); } }); } },
      organist: { at: [[0, 0, Math.PI]], seat: 1.2, pose: function (M, t, s) { return { sit: 'chair', seat: 1.2, aimL: [0.6 + Math.sin(t * 2.4) * 0.5, 0.7 + Math.abs(Math.sin(t * 7)) * 0.3, 1.7], aimR: [-0.6 + Math.sin(t * 1.9) * 0.5, 0.7 + Math.abs(Math.cos(t * 7)) * 0.3, 1.7], lean: 0.16 + Math.sin(t * 1.2) * 0.1, sway: Math.sin(t * 1.2) * 0.12, nod: Math.sin(t * 2.4) * 0.2, hat: 'tophat', kit: ['scarf'] }; } },
      drinkers: { at: around(3, 3.3, 0.4), pose: function (M, t, s, k) { return merge(M.idle(t, s), k === 1 ? M.talk(t, s, 1) : null, M.sip(t, s, -1), { hold: k % 2 ? 'mug' : 'beer', holdColour: CARS[(s * 3) % 10], hat: HATS[(s * 3 + k) % 10], hatColour: CARS[(s + k * 3) % 10] }); } },
      breakfasters: { at: around(3, 3.1, 0.2), pose: function (M, t, s, k) { return merge(M.idle(t, s), M.sip(t * 1.3, s, -1), { la: -1.0, nod: 0.12, hold: 'mug', holdColour: CARS[(s * 7) % 10], hat: HATS[(s * 7 + k) % 10], hatColour: CARS[(s * 3 + k) % 10], kit: k ? [{ k: 'scarf', c: CARS[(s * 5) % 10] }] : ['vest'] }); }, extra: function (pen, f) { pen.part(f, 'cyl', [0, 2.9, 0], [1.9, 0.14, 1.9], '#ffffff'); pen.part(f, 'sph', [0.2, 3.0, 0.1], [1.0, 0.16, 0.9], '#ffffff'); pen.part(f, 'sph', [0.2, 3.1, 0.1], [0.42, 0.24, 0.42], '#ffc21e'); } },
      traders: { at: [[0, 0, 0]], pose: function (M, t, s) { return merge(M.idle(t, s), M.talk(t, s, s % 2 ? 1 : -1), { hat: HATS[(s * 3) % 10], hatColour: CARS[(s * 3) % 10], kit: [{ k: 'apron', c: CARS[(s * 7) % 10] }] }); } },
      neighbours: { at: [[-2.2, 0, 0.6], [2.4, 0.4, -0.7]], pose: function (M, t, s, k) { return merge(M.idle(t, s + k), k ? M.talk(t, s, 1) : M.sip(t, s, -1), { hold: k ? null : 'mug', hat: HATS[(s + k * 5) % 10], hatColour: CARS[(s * 3 + k) % 10] }); } },
      queue: { n: 1, at: null, pose: function (M, t, s, k) { var q = Math.sin(t * 0.5 + k) > 0.8; return merge(M.idle(t, s + k), k % 3 === 0 ? { ra: -1.6, nod: 0.35, hold: 'phone' } : k % 3 === 1 ? { hold: 'bag' } : { la: q ? -1.9 : 0, nod: q ? 0.3 : 0 }, { hat: HATS[(s * 3 + k * 7) % 10], hatColour: CARS[(s + k * 3) % 10], kit: k % 2 ? ['backpack'] : ['satchel'] }); } },
      chess: { at: [[-12.5, 0, Math.PI / 2], [12.5, 1, -Math.PI / 2]], pose: function (M, t, s, k) { var my = Math.floor(t / 9) % 2 === k; return merge(M.idle(t, s + k), my ? { ra: -2.1, rx: 0.1, nod: 0.3 } : { la: -1.0, lx: -0.4, nod: 0.25 }, { hat: k ? 'bowler' : 'beret', hatColour: k ? '#b8322a' : '#f4ead4', kit: ['scarf'] }); } },
      tourists: { at: [[-20, 0, 0], [-16, 0.6, 0.2], [0, 0, -0.1], [5, 0.5, 0.1], [20, 0, -0.2]], pose: function (M, t, s, k) { var snap = (t + k * 1.7) % 6 < 2.4; return merge(M.idle(t, s + k), snap ? { aimR: [-0.3, 2.5, 1.5], aimL: [0.3, 2.5, 1.5], nod: -0.25, hold: k % 2 ? 'camera' : 'phone' } : (k === 2 ? M.wave(t, 1) : M.talk(t, k, 1)), { hat: ['sunhat', 'cap', 'bucket', 'sunhat', 'visor'][k], hatColour: CARS[(k * 3) % 10], kit: ['sunnies', k % 2 ? 'backpack' : 'satchel'] }); } },
      critics: { at: [[-12, 1, 2.6], [-9, -0.6, 3.0], [8, -3, 2.2], [20, 2, 3.4], [23, 1, 3.0]], pose: function (M, t, s, k) { return merge(M.idle(t, s + k), k % 2 ? { aimR: [0.1, 2.0, 1.1], la: -0.6, lx: -0.3, nod: 0.15, tilt: 0.2 } : merge(M.talk(t, k, 1), M.sip(t, k, -1)), { hold: k % 2 ? null : 'beer', hat: ['beret', null, 'beret', 'tophat', 'beret'][k], hatColour: k === 3 ? '#16171b' : '#1a1a2a', kit: ['scarf', k === 1 ? 'sunnies' : 'lanyard'] }); } },
      stokers: { at: [[-9, 0, 2.9], [6, 1, 3.3]], pose: function (M, t, s, k) { var d = Math.sin(t * 1.7 + k * 2); return { ll: -0.35, rl: 0.3, lean: 0.35 + d * 0.22, aimR: [-0.4, 0.5 + d * 0.5, 1.7], aimL: [0.5, 0.9 + d * 0.3, 1.5], hat: 'hardhat', kit: ['vest', 'neckerchief'], hold: function (pen, h) { pen.part(h, 'box', [0.3, -0.1, 0.8], [0.16, 0.16, 3.8], '#8a5a3a', { rx: 0.5 }); pen.part(h, 'box', [0.3, -1.2, 2.6], [1.3, 0.14, 1.5], '#8a939a', { rx: 0.5, m: 'metal' }); } }; } },
      audience: { at: [[0, 0, 0]], pose: function (M, t, s) { var up = Math.sin(t * 0.21 + s) > 0.3; return up ? merge(M.cheer(t, s), { bob: 0, hat: HATS[s % 10], hatColour: CARS[(s * 3) % 10] }) : merge({ sit: 'chair', seat: 0 }, M.clap(t, s), { hat: HATS[s % 10], hatColour: CARS[(s * 3) % 10] }); } },
      icecream: { at: [[0, 0, 0]], pose: function (M, t, s) { return merge(M.idle(t, s), { ra: -1.5 + Math.sin(t * 2) * 0.2, hat: 'boater', kit: [{ k: 'apron', c: '#f8c8d4' }], hold: function (pen, h) { pen.part(h, 'cone', [0, 0.1, 0.4], [0.7, 1.1, 0.7], '#e0a860', { rx: Math.PI }); pen.part(h, 'sph', [0, 0.9, 0.4], [0.9, 0.9, 0.9], '#f8c8d4'); pen.part(h, 'sph', [0, 1.5, 0.4], [0.8, 0.8, 0.8], '#8fd63a'); } }); } },
      icefisher: { at: [[0, 0, Math.PI / 2]], pose: function (M, t, s) { var bite = (t % 11) > 9.6 ? Math.sin(t * 30) * 0.12 : 0; return { sit: 'chair', seat: 1.5, ra: -1.35 + bite, la: -0.7, lean: 0.12, hat: 'beanie', hatColour: '#d8322a', kit: ['scarf'], hold: function (pen, h) { pen.part(h, 'box', [0, 0.9, 2.4], [0.12, 0.12, 5.4], '#8a5a3a', { rx: -0.42 }); pen.part(h, 'box', [0, 0.3, 4.9], [0.05, 3.4, 0.05], '#ffffff'); pen.part(h, 'sph', [0, -1.4, 4.9], [0.4, 0.4, 0.4], '#ff4a3a'); } }; }, extra: function (pen, f) { pen.part(f, 'box', [0, 0.75, 0], [1.8, 1.5, 1.8], '#f6c21e', { dec: 'mg_corr', dw: 1 }); } }
    };
    Rigs.register('mg_folk', function (spec) {
      var R = ROLES[spec.role], args = spec.args || [], s = spec.seed || 0, at = R && R.at, yaw0 = 0, i;
      if (!R) return null;
      if (spec.role === 'queue') { at = []; for (i = 0; i < (args[0] || 4); i++) at.push([-i * 3.0, 0.3 * Math.sin(i * 2), Math.PI / 2 + (i % 3 === 2 ? 0.5 : 0)]); }
      if (spec.role === 'barkeep' || spec.role === 'traders' || spec.role === 'audience') yaw0 = args[0] || 0;
      return { radius: spec.role === 'critics' || spec.role === 'tourists' ? 30 : 18, draw: function (pen, t) {
        var M = global.Mannequin; if (!M || pen.away(spec.p) > 230) return;
        var f = frame(spec.p, yaw0);
        if (R.extra && pen.near) R.extra(pen, f);
        at.forEach(function (q, k) { person(pen, child(f, [q[0], 0, q[1]], 0, q[2], 0), merge(R.pose(M, t + s * 1.7, s * 5 + k, k), { t: t, seed: s + k })); });
      } };
    });

    // --------------------------------------------------------- the animals
    /* A yard dog, out of boxes: a barrel, a neck that looks about, ears, a
       tail with opinions, four legs of two lengths each. */
    function dog(pen, f, o) {
      var c = o.c, d = o.d, t = o.t, ph = o.ph || 0, run = o.run || 0, sit = o.sit || 0, s, k;
      var b = child(f, [0, 2.3 - sit * 0.55 + Math.abs(Math.sin(ph * 2)) * 0.16 * run, 0], sit * -0.5, 0, 0);
      pen.part(b, 'box', [0, 0, 0], [1.5, 1.5, 3.3], c, { dec: o.dec, dw: 1 }); pen.part(b, 'box', [0, 0.1, 1.3], [1.7, 1.7, 1.2], c); pen.part(b, 'box', [0, -0.1, 1.95], [1.1, 1.1, 0.3], d);
      var n = child(b, [0, 0.7, 1.7], sit * 0.5 - 0.5 + (o.nod || 0), o.look || 0, 0), h = child(n, [0, 1.1, 0.3], 0.5 - (o.bark || 0) * 0.35, 0, 0);
      pen.part(n, 'box', [0, 0.5, 0.05], [0.9, 1.3, 0.9], c); pen.part(n, 'box', [0, 0.25, 0.05], [1.02, 0.26, 1.02], o.collar); pen.part(h, 'box', [0, 0.2, 0.2], [1.3, 1.2, 1.3], c); pen.part(h, 'box', [0, 0.0, 1.2], [0.8, 0.5, 1.0], d); pen.part(h, 'box', [0, -0.34 - (o.bark || 0) * 0.3, 1.1], [0.7, 0.24, 0.9], d); pen.part(h, 'box', [0, 0.2, 1.74], [0.4, 0.3, 0.16], '#1a1418');
      if (o.pant) pen.part(h, 'box', [0.1, -0.5, 1.5], [0.34, 0.12, 0.6], '#f0608c', { rx: 0.5 });
      for (s = -1; s <= 1; s += 2) { pen.part(h, 'box', [s * 0.34, 0.36, 0.87], [0.2, 0.24, 0.06], '#1a1418'); pen.part(child(h, [s * 0.5, 0.8, -0.1], (o.ears || 0), 0, s * (o.flop ? 1.0 : 0.15)), 'box', [0, 0.3, 0], [0.4, 0.8, 0.2], d); }
      var tl = child(b, [0, 0.5, -1.6], -0.7 - sit * 0.5, Math.sin(t * 13 + o.seed) * (o.wag || 0.1), 0); pen.part(tl, 'box', [0, 0.7, -0.2], [0.34, 1.6, 0.34], c); pen.part(tl, 'box', [0, 1.6, -0.2], [0.3, 0.4, 0.3], d);
      for (s = -1; s <= 1; s += 2) for (k = 0; k < 2; k++) {
        var hind = k === 1, off = (s > 0) === hind ? 0 : Math.PI, sw = Math.sin(ph + off) * (0.5 + 0.35 * run) * (o.walk || 0), hip = child(b, [s * 0.55, -0.5, hind ? -1.25 : 1.2], sw + (hind ? sit * -1.0 : sit * 0.5), 0, 0), kn;
        pen.part(hip, 'box', [0, -0.45, 0], [0.5, 1.0, 0.62], c); kn = child(hip, [0, -0.95, 0], (hind ? 0.35 : -0.15) + Math.max(0, Math.cos(ph + off)) * -0.7 * (o.walk || 0) * (hind ? -1 : 1) + (hind ? sit * 1.3 : 0), 0, 0); pen.part(kn, 'box', [0, -0.45, 0], [0.38, 0.95, 0.42], d); pen.part(kn, 'box', [0, -0.88, 0.14], [0.46, 0.2, 0.7], d);
      }
    }
    Rigs.register('mg_dogs', function (spec, ctx) {
      var A = spec.area, mut = [{ c: '#8a5a34', d: '#3a2a22', collar: '#d8322a', dec: 'fa_brindle' }, { c: '#e8ddc8', d: '#5a4636', collar: '#2a5fd0', dec: 'fa_patch1', flop: 1 }, { c: '#3a3640', d: '#c8a078', collar: '#5cbf3a', dec: 'fa_hair' }], S = [];
      for (var i = 0; i < 3; i++) S.push({ x: lerp(A[0], A[1], 0.25 + i * 0.25), z: lerp(A[2], A[3], 0.5), yaw: i, v: 0, ph: 0, mode: 'idle', until: 0, tx: 0, tz: 0, bark: 0 });
      var st = {};
      return { radius: 46, blocks: true, update: function (dt, t, c2) {
        dt = Math.min(dt, 0.1);
        var n = nearest(c2, [(A[0] + A[1]) / 2, 0, (A[2] + A[3]) / 2]), inside = n.p && n.p.pos[0] > A[0] - 2 && n.p.pos[0] < A[1] + 2 && n.p.pos[2] > A[2] - 2 && n.p.pos[2] < A[3] + 2;
        S.forEach(function (s, i) {
          var near = n.p ? Math.hypot(n.p.pos[0] - s.x, n.p.pos[2] - s.z) : 1e9;
          if (inside && near < 30) { s.mode = near > 6 ? 'greet' : 'sit'; s.tx = n.p.pos[0] + Math.sin(i * 2.1) * 4; s.tz = n.p.pos[2] + Math.cos(i * 2.1) * 4; }
          else if (t > s.until) { var r = h1(Math.floor(t) + i * 7); s.mode = r < 0.4 ? 'run' : r < 0.75 ? 'walk' : 'sit'; s.until = t + 2.5 + r * 5; s.tx = lerp(A[0], A[1], h1(t + i)); s.tz = lerp(A[2], A[3], h1(t * 3 + i)); }
          var dx = clamp(s.tx, A[0], A[1]) - s.x, dz = clamp(s.tz, A[2], A[3]) - s.z, d = Math.hypot(dx, dz), want = s.mode === 'sit' ? 0 : s.mode === 'walk' ? 4 : 13; if (d < 2.4) { want = 0; if (s.mode !== 'sit') s.mode = inside ? 'sit' : 'idle'; }
          s.v = ease(s.v, want, 5, dt); if (want > 0) s.yaw += clamp(wrap(Math.atan2(dx, dz) - s.yaw), -5 * dt, 5 * dt); else if (n.p && near < 40) s.yaw += clamp(wrap(Math.atan2(n.p.pos[0] - s.x, n.p.pos[2] - s.z) - s.yaw), -2.4 * dt, 2.4 * dt);
          s.x += Math.sin(s.yaw) * s.v * dt; s.z += Math.cos(s.yaw) * s.v * dt; s.ph += s.v * dt * 1.25; s.bark = Math.max(0, s.bark - dt * 4); s.near = near;
          if (near < 42 && t > (s.nb || 0) && (near < 24 || crane.phase === 'power')) { s.nb = t + 2.6 + h1(t + i) * 5; s.bark = 1; if (c2 && c2.sound) c2.sound('rr_mg_bark', [s.x, spec.p[1], s.z], 0.6); }
        });
      }, draw: function (pen, t) {
        S.forEach(function (s, i) { dog(pen, frame([s.x, spec.p[1], s.z], s.yaw), merge(mut[i], { t: t, seed: i, ph: s.ph, walk: Math.min(1, s.v / 3), run: Math.min(1, s.v / 12), sit: s.v < 0.5 && s.mode === 'sit' ? 1 : 0, bark: Math.sin(s.bark * Math.PI), wag: s.near < 30 ? 0.8 : 0.25, pant: s.v < 1, ears: s.v > 8 ? -0.9 : Math.sin(t * 0.9 + i) * 0.1, look: Math.sin(t * 0.7 + i * 2) * 0.35 })); });
      } };
    });
    Rigs.register('mg_pigeons', function (spec, ctx) {
      var F = global.Fauna; if (!F || !F.Flock) return null;
      return F.Flock(spec, ctx, { kind: 'pigeon', perches: spec.perches || spec.spots, n: (spec.perches || spec.spots || []).length || 5, r: 14, alt: 12, shy: 12 });
    });
    Rigs.register('mg_gulls', function (spec, ctx) {
      var F = global.Fauna; if (!F || !F.Flock) return null;
      return F.Flock(spec, ctx, { kind: 'gull', mode: 'soar', n: spec.n || 5, r: spec.r || 50 });
    });

    // ------------------------------------------------ the river, the air
    /* Bottles: bobbing down it by the dozen, one of them with a letter in;
       and somebody in a bath, fishing for the ones with something left in. */
    Rigs.register('mg_river', function (spec) {
      var x0 = spec.p[0], y = spec.p[1], W = spec.w || 11, A = spec.z0, B = spec.z1, L = B - A, cols = ['#2f9a5a', '#3aa8d8', '#c8842a', '#e8f4ee', '#8fd63a'];
      return { radius: 420, draw: function (pen, t) {
        var k, u, z, x, f, i;
        for (k = 0; k < 46; k++) {
          u = (h1(k) + t * (0.008 + 0.005 * h1(k * 3))) % 1; z = A + u * L; x = x0 + Math.sin(k * 7.3) * W + Math.sin(t * 0.4 + k) * 0.8; if (pen.away([x, y, z]) > 130) continue;
          f = child(frame([x, y + 0.5 + Math.sin(t * 1.6 + k) * 0.25, z], k * 2.1 + t * 0.15), [0, 0, 0], 1.2 + Math.sin(t * 1.3 + k) * 0.25, 0, 0);
          pen.part(f, 'cyl', [0, 0, 0], [1.1, 2.4, 1.1], cols[k % 5], { m: 'glass', a: 0.85 }); pen.part(f, 'cyl', [0, 1.7, 0], [0.44, 1.2, 0.44], cols[k % 5], { m: 'glass', a: 0.85 });
          if (k === 7) { pen.part(f, 'box', [0, 0.1, 0], [0.5, 1.6, 0.5], '#fff8e0'); pen.part(f, 'cyl', [0, 2.3, 0], [0.5, 0.5, 0.5], '#8a5a34'); } else pen.part(f, 'cyl', [0, -0.1, 0], [1.14, 1.0, 1.14], k % 3 ? '#f4ead4' : CARS[k % 10]);
        }
        for (k = 0; k < 26; k++) { u = (h1(k * 9) + t * 0.03) % 1; z = A + u * L; x = x0 + Math.sin(k * 3.7) * W; if (pen.away([x, y, z]) < 170 && Math.sin(t * 2 + k * 1.9) > 0.2) pen.part(frame([x, y + 0.66, z], 0.4), 'box', [0, 0, 0], [1.8, 0.06, 0.3], '#ffffff', { m: 'neon', a: 0.8 }); }
        // the bath, its skipper, the net
        z = A + (0.15 + 0.7 * (0.5 + 0.5 * Math.sin(t * 0.035))) * L; x = x0 + Math.sin(t * 0.11) * 5; f = child(frame([x, y + 0.7 + Math.sin(t * 1.2) * 0.14, z], Math.cos(t * 0.035) > 0 ? 0 : Math.PI), [0, 0, 0], Math.sin(t * 1.2) * 0.04, 0, Math.sin(t * 0.9) * 0.05);
        pen.part(f, 'box', [0, 0.9, 0], [3.6, 1.9, 7], '#ffffff'); pen.part(f, 'box', [0, 1.95, 0], [4.0, 0.3, 7.4], '#f4f8fa'); pen.part(f, 'box', [0, 2.0, 0], [2.8, 0.24, 6.2], '#5a4636'); for (i = 0; i < 5; i++) pen.part(f, 'cyl', [(i % 2 - 0.5) * 1.4, 2.6, -2.6 + Math.floor(i / 2) * 0.9], [0.7, 1.4, 0.7], cols[i], { m: 'glass', a: 0.9 });
        var M = global.Mannequin, dip = Math.max(0, Math.sin(t * 0.8)); if (M) person(pen, child(f, [0, 0.9, 0.6], 0, 0.5, 0), merge(M.idle(t, 4), { sit: 'chair', seat: 0.9, ra: -1.2 + dip * 0.5, la: -0.9, hat: 'peaked', hatColour: '#f4f8fa', kit: ['scarf'], hold: function (p2, h) { p2.part(h, 'box', [0, 0, 2.2], [0.14, 0.14, 4.4], '#8a5a34', { rx: 0.2 }); p2.part(h, 'torus', [0, -0.5, 4.8], [1.9, 0.5, 1.9], '#c8d0d8'); p2.part(h, 'cone', [0, -1.1, 4.8], [1.7, 1.2, 1.7], '#f4f8fa', { rx: Math.PI, a: 0.6 }); } }));
        pen.part(f, 'box', [0, 5.0, -2.8], [0.16, 6, 0.16], '#8a5a34'); pen.part(child(f, [0, 7.3, -2.8], 0, Math.sin(t * 3) * 0.3, 0), 'box', [0, 0, -0.9], [0.06, 1.2, 1.8], '#d8322a');
      } };
    });
    /* The air after the rain: drips off everything, motes of gold in the low
       sun, a drift of scrap sparkle toward the crane, a rainbow over the far
       end made of whatever colours were left. */
    Rigs.register('mg_weather', function (spec) {
      return { at: spec.p, radius: 2000, draw: function (pen, t) {
        var e = pen.eye || spec.p, k, u, x, y, z;
        for (k = 0; k < 34; k++) { x = e[0] + ((h1(k) * 90 + t * (1.2 + h1(k * 3))) % 90) - 45; z = e[2] + ((h1(k * 7) * 90 - t * 0.7 + 9000) % 90) - 45; y = e[1] + 14 - ((h1(k * 5) * 26 + t * (0.5 + h1(k) * 0.5)) % 26); var tw = 0.5 + 0.5 * Math.sin(t * 3 + k * 2.3); pen.part(frame([x, y, z], t + k), 'box', [0, 0, 0], [0.13, 0.13, 0.13], k % 4 ? '#ffe2a0' : '#d8b0ff', { m: 'neon', a: 0.25 + 0.6 * tw }); }
        for (k = 0; k < 16; k++) { u = (t * 1.5 + h1(k * 3)) % 1; var n = Math.floor(t * 1.5 + h1(k * 3)); x = e[0] + (h1(n * 3 + k) - 0.5) * 70; z = e[2] + (h1(n * 5 + k * 7) - 0.5) * 70; pen.part(frame([x, e[1] + 16 - u * 26, z]), 'box', [0, 0, 0], [0.07, 1.5, 0.07], '#e8f6ff', { a: 0.5 }); }
        // the rainbow, east, where the sun is not
        var C = ['#ff5a5a', '#ffa04a', '#ffe45a', '#6ae07a', '#5ab8ff', '#a87aff'];
        for (k = 0; k < 6; k++) { var R = 330 - k * 13; for (var j = 1; j < 22; j++) { var a = Math.PI * j / 22; pen.part(frame([spec.p[0] + 640, -30, spec.p[2] - 60], Math.PI / 2), 'box', [Math.cos(a) * R, Math.sin(a) * R, 0], [14, R * Math.PI / 21, 3], C[k], { m: 'neon', a: 0.13, rz: a }); } }
      } };
    });
    Rigs.register('mg_smoke', function () { return null; });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    Intro.register('rr_magnet', {
      name: 'Magnet Yard',
      tagline: 'The great crane sees iron. Your cart is iron.',
      accent: '#a05cff',
      cues: [[0.3, 'rr_mg_klaxon', 0.6], [2.2, 'rr_mg_fire', 0.7]],
      draw: function (ctx, t) {
        var W = Intro.kit.VW, H = Intro.kit.VH, sky = ctx.createLinearGradient(0, 0, 0, H), k = smooth(t / 2.2);
        sky.addColorStop(0, '#3f8ed0'); sky.addColorStop(1, '#ffc38a'); ctx.fillStyle = sky; ctx.fillRect(0, 0, W, H);
        for (var i = 0; i < 20; i++) { ctx.fillStyle = ['#c8503a', '#e0902a', '#2a9a90', '#3a6ac8'][i % 4]; ctx.fillRect(i * 80, H * (0.74 - 0.12 * h1(i)), 78, H); }
        ctx.fillStyle = '#2a2430'; ctx.fillRect(W / 2 - 6, 0, 12, 90 + 160 * k); ctx.fillRect(W / 2 - 220, 90 + 160 * k, 440, 54);
        ctx.fillStyle = '#a05cff'; ctx.fillRect(W / 2 - 210, 144 + 160 * k, 420, 12);
      }
    });
  }
  if (global.Thumbs) {
    global.Thumbs.registerWorld('rr_magnet', {
      sky: { top: '#3f8ed0', horizon: '#ffc38a', sun: [-0.7, 0.5, 0.38], clouds: 0.6, tint: '#ffe6c4' },
      camera: [[-30, 20, 40], [0, 12, 0], 50],
      build: function (parts, k) {
        k.box([0, -0.3, 0], [160, 0.6, 120], '#c07c4c', { st: 1 });
        k.box([0, 9, -14], [26, 18, 20], '#b0603a');
        k.box([0, 28, -14], [4, 20, 4], '#f0b81e');
        k.box([14, 38, -6], [60, 2, 2], '#f0b81e', { r: [0, -0.4, 0] });
        k.shape('cyl', [22, 22, 0], [10, 2.4, 10], '#3a3f4c');
      }
    });
  }
})(window);
