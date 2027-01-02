/* Rail Rivals -- Wraithwood Halt (app/game/maps/events/rail_rivals/ghosttrain.py).

   One script for the line, loaded with the game after the world's own and
   on the world page for its picture:

   * its sounds: the toll, the ghost train's whistle and the rush of it, the
     hex and the thaw, the seance bell, ravens, bats, an owl, the wood
     groaning, giggling pumpkins, a waltz, a piano playing itself, the
     cauldron, the cat, headstones shuffling, letters, the last stop's
     announcer;
   * its painted faces (decals): dressed stone, slates, timber frames, lit
     windows and whoever is behind them, the rose windows, the tiles and the
     ghosts' advertisements in The Last Stop, epitaphs, luggage labels;
   * its twist as the Game View draws it (RailTwists.ghosttrain, for the
     plugin in rail_rivals.js): the countdown and the next shelter, the
     ghost line lighting up, the train itself -- engine, coaches full of
     waving passengers, the headless conductor -- over the viaduct and in
     the water under it, carts hexed white, the seance bell;
   * its moving scenery (rigs);
   * its arrival scene and its world-page picture. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function h1(n) { var s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function seeded(n) {
    var x = (n * 2654435761) % 4294967296;
    return function () { x = (x * 1664525 + 1013904223) % 4294967296; return x / 4294967296; };
  }
  var SPECTRE = '#7dffc4', SPECTRE_BLUE = '#7ac8ff', LAMPLIGHT = '#ffb84a', BONE = '#f2ead2';

  // ============================================================= decals
  /* The line's painted faces, drawn once into the atlas the first time
     anything asks for them (a map part names them in its "dec").  Most of
     the walls' are only shading -- joints, courses, grain -- so one of them
     serves stone, slate or wood of any colour. */
  var T = global.Textures;
  var S = (T && T.CELL) || 128;
  function painter(name, fn) { if (T && T.registerPainter) T.registerPainter('gt_' + name, fn); }
  function shadeOf(rnd, dark, light) {
    var v = rnd();
    return v < 0.5 ? 'rgba(10,6,40,' + (dark * rnd()).toFixed(3) + ')' : 'rgba(255,250,255,' + (light * rnd()).toFixed(3) + ')';
  }

  // courses of dressed stone
  function ashlar(rows, wide) {
    return function (c) {
      var rnd = seeded(5), rh = S / rows;
      for (var r = 0; r < rows; r++) {
        var x = r % 2 ? -14 * wide : 0;
        while (x < S) {
          var w = (20 + rnd() * 16) * wide;
          c.fillStyle = shadeOf(rnd, 0.24, 0.16); c.fillRect(x, r * rh, w, rh);
          c.fillStyle = 'rgba(12,8,44,0.42)'; c.fillRect(x, r * rh, 1.6 * wide, rh);
          c.fillStyle = 'rgba(255,255,255,0.12)'; c.fillRect(x + 1.6 * wide, r * rh + 1.6, w - 2 * wide, 1.4);
          x += w;
        }
        c.fillStyle = 'rgba(12,8,44,0.42)'; c.fillRect(0, r * rh, S, 11 / rows);
      }
      c.fillStyle = 'rgba(60,170,120,0.16)';
      for (var m = 0; m < 9; m++) c.fillRect(rnd() * S, rnd() * S, 5 + rnd() * 12, 3 + rnd() * 5);
    };
  }
  painter('ashlar', ashlar(7, 1));
  painter('ashlarn', ashlar(9, 2.6));
  painter('ashlarw', ashlar(2, 0.7));

  // slates, in scalloped rows
  painter('shingle', function (c) {
    var rnd = seeded(11), rows = 8, cols = 8, w = S / cols, h = S / rows;
    for (var r = rows - 1; r >= -1; r--) {
      for (var q = -1; q <= cols; q++) {
        var x = q * w + (r % 2 ? w / 2 : 0), y = r * h;
        c.beginPath(); c.moveTo(x, y); c.lineTo(x + w, y); c.lineTo(x + w, y + h * 0.9);
        c.quadraticCurveTo(x + w / 2, y + h * 1.7, x, y + h * 0.9); c.closePath();
        c.fillStyle = 'rgba(16,12,52,0.16)'; c.fill();
        c.fillStyle = shadeOf(rnd, 0.22, 0.20); c.fill();
        c.strokeStyle = 'rgba(8,6,36,0.5)'; c.lineWidth = 1.4; c.stroke();
      }
    }
  });

  // boards standing up, and lying down
  function boards(across) {
    return function (c) {
      var rnd = seeded(across ? 17 : 23), n = 8, w = S / n;
      for (var k = 0; k < n; k++) {
        c.fillStyle = shadeOf(rnd, 0.26, 0.14);
        if (across) c.fillRect(0, k * w, S, w); else c.fillRect(k * w, 0, w, S);
        c.fillStyle = 'rgba(14,6,20,0.5)';
        if (across) c.fillRect(0, k * w, S, 1.6); else c.fillRect(k * w, 0, 1.6, S);
        c.strokeStyle = 'rgba(14,6,20,0.16)'; c.lineWidth = 1;
        for (var g = 0; g < 2; g++) {
          var o = k * w + 3 + rnd() * (w - 6);
          c.beginPath();
          if (across) { c.moveTo(0, o); c.bezierCurveTo(40, o + 2, 80, o - 2, S, o); } else { c.moveTo(o, 0); c.bezierCurveTo(o + 2, 40, o - 2, 80, o, S); }
          c.stroke();
        }
        c.fillStyle = 'rgba(14,6,20,0.45)';
        for (var nl = 0; nl < 2; nl++) {
          if (across) c.fillRect(5 + nl * (S - 13), k * w + w / 2, 2, 2); else c.fillRect(k * w + w / 2, 5 + nl * (S - 13), 2, 2);
        }
      }
    };
  }
  painter('planks', boards(false));
  painter('boards', boards(true));

  // bark: long ridges that split and wander
  painter('bark', function (c) {
    var rnd = seeded(31);
    for (var k = 0; k < 15; k++) {
      var x = k * 8.7 + rnd() * 4;
      c.strokeStyle = k % 2 ? 'rgba(12,4,24,0.40)' : 'rgba(255,230,250,0.16)'; c.lineWidth = 2 + rnd() * 3;
      c.beginPath(); c.moveTo(x, -4);
      for (var y = 0; y <= S; y += 16) c.lineTo(x + Math.sin(y * 0.06 + k * 1.7) * 5, y);
      c.stroke();
    }
    c.strokeStyle = 'rgba(12,4,24,0.45)'; c.lineWidth = 2;
    [[34, 40, 9], [92, 86, 11]].forEach(function (o) {
      for (var r = o[2]; r > 2; r -= 3) { c.beginPath(); c.ellipse(o[0], o[1], r * 0.6, r, 0.1, 0, TAU); c.stroke(); }
    });
  });

  // leaves, thousands of them
  painter('leaf', function (c) {
    var rnd = seeded(37);
    for (var k = 0; k < 260; k++) {
      var x = rnd() * S, y = rnd() * S, w = 4 + rnd() * 6;
      c.save(); c.translate(x, y); c.rotate(rnd() * TAU);
      c.fillStyle = shadeOf(rnd, 0.42, 0.34); c.beginPath(); c.moveTo(0, -w); c.lineTo(w * 0.5, 0); c.lineTo(0, w); c.lineTo(-w * 0.5, 0); c.closePath(); c.fill();
      c.restore();
    }
  });

  // the viaducts' pierced parapet: four openings to a length
  painter('quatrefoil', function (c) {
    for (var k = 0; k < 4; k++) {
      var cx = 16 + k * 32, cy = 62;
      c.fillStyle = 'rgba(255,255,255,0.22)'; c.fillRect(k * 32 + 1, 4, 30, 118);
      c.fillStyle = 'rgba(8,6,36,0.86)';
      [[-4.4, 0], [4.4, 0], [0, -22], [0, 22]].forEach(function (o) {
        c.beginPath(); c.ellipse(cx + o[0], cy + o[1], 4.8, 24, 0, 0, TAU); c.fill();
      });
    }
  });

  // iron railings (a pane with nothing between the bars)
  painter('railing', function (c) {
    for (var k = 0; k < 8; k++) {
      var x = 8 + k * 16;
      c.fillStyle = '#34344e'; c.fillRect(x - 2.4, 18, 4.8, 110);
      c.fillStyle = '#6a6c98'; c.fillRect(x - 2.4, 18, 1.4, 110);
      c.fillStyle = '#34344e';
      c.beginPath(); c.moveTo(x, 0); c.lineTo(x + 5, 13); c.lineTo(x, 22); c.lineTo(x - 5, 13); c.closePath(); c.fill();
      c.fillStyle = '#6a6c98'; c.beginPath(); c.moveTo(x, 0); c.lineTo(x - 5, 13); c.lineTo(x, 14); c.closePath(); c.fill();
      if (k % 2) { c.strokeStyle = '#34344e'; c.lineWidth = 2.6; c.beginPath(); c.arc(x + 8, 62, 7, 0, TAU); c.stroke(); }
    }
  });

  // pointed boards along a canopy's edge
  painter('valance', function (c) {
    for (var k = 0; k < 16; k++) {
      c.fillStyle = k % 2 ? '#e8dcc8' : '#c42c46';
      c.beginPath(); c.moveTo(k * 8, 0); c.lineTo(k * 8 + 7.6, 0); c.lineTo(k * 8 + 7.6, 74); c.lineTo(k * 8 + 3.8, 126); c.lineTo(k * 8, 74); c.fill();
      c.fillStyle = 'rgba(20,10,40,0.75)'; c.beginPath(); c.ellipse(k * 8 + 3.8, 62, 1.7, 12, 0, 0, TAU); c.fill();
    }
    c.fillStyle = '#4a2c44'; c.fillRect(0, 0, S, 22);
  });
  function bricks(rows, bw) {
    return function (c) {
      var rnd = seeded(13), rh = S / rows, px = bw / 16, py = rh / 7;
      for (var r = 0; r < rows; r++) for (var k = -1; k < S / bw + 1; k++) {
        var x = k * bw + (r % 2 ? bw / 2 : 0);
        c.fillStyle = shadeOf(rnd, 0.30, 0.16); c.fillRect(x, r * rh, bw, rh);
        c.fillStyle = 'rgba(220,210,240,0.20)'; c.fillRect(x, r * rh, bw, py); c.fillRect(x, r * rh, px, rh);
      }
    };
  }
  painter('brick', bricks(12, 25.6));
  // (the same bricks for a tall thin piece of wall, and for a long low one)
  painter('brickn', bricks(14, 64));
  painter('brickw', bricks(4, 21.4));
  painter('cracks', function (c) {
    c.strokeStyle = '#a8ffdc'; c.lineCap = 'round';
    var rnd = seeded(19);
    for (var k = 0; k < 7; k++) {
      var x = 20 + rnd() * 88, y = 16 + rnd() * 30; c.lineWidth = 1 + rnd() * 2.6; c.beginPath(); c.moveTo(x, y);
      for (var j = 0; j < 6; j++) { x += (rnd() - 0.5) * 26; y += 6 + rnd() * 12; c.lineTo(clamp(x, 8, 120), y); }
      c.stroke();
    }
  });

  // timber frames, over plaster of whatever colour the wall is
  function timber(kind) {
    return function (c) {
      var rnd = seeded(41 + kind);
      c.fillStyle = 'rgba(80,60,120,0.10)'; for (var s = 0; s < 14; s++) c.fillRect(rnd() * S, rnd() * S, 8 + rnd() * 20, 4 + rnd() * 9);
      c.strokeStyle = '#4a2c34'; c.lineCap = 'butt';
      function beam(x0, y0, x1, y1, w) { c.lineWidth = w; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); }
      beam(0, 5, S, 5, 10); beam(0, S - 5, S, S - 5, 10); beam(5, 0, 5, S, 9); beam(S - 5, 0, S - 5, S, 9);
      if (kind === 1) { beam(0, 64, S, 62, 7); beam(43, 0, 43, S, 7); beam(86, 0, 86, S, 7); beam(8, 60, 40, 10, 6); beam(120, 60, 88, 10, 6); beam(8, 118, 40, 68, 6); beam(120, 118, 88, 68, 6); }
      if (kind === 2) { beam(64, 0, 64, S, 8); beam(8, 120, 60, 8, 7); beam(120, 120, 68, 8, 7); beam(0, 84, S, 84, 6); }
      if (kind === 3) { for (var k = 1; k < 5; k++) beam(k * 25.6, 0, k * 25.6 + 2, S, 6); beam(0, 44, S, 46, 6); }
      c.fillStyle = 'rgba(255,220,180,0.13)'; c.fillRect(0, 1, S, 2); c.fillRect(1, 0, 2, S);
    };
  }
  painter('timber1', timber(1));
  painter('timber2', timber(2));
  painter('timber3', timber(3));

  // lit windows: leaded panes, a curtain, and whoever is in
  function pane(kind) {
    return function (c) {
      var g = c.createLinearGradient(0, 0, 0, S);
      g.addColorStop(0, kind === 5 ? '#b8ffe0' : '#ffe9a8'); g.addColorStop(1, kind === 5 ? '#4adfa8' : '#ffa93a');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      c.fillStyle = 'rgba(180,60,40,0.55)';
      if (kind !== 5) { c.beginPath(); c.moveTo(0, 0); c.lineTo(46, 0); c.quadraticCurveTo(30, 60, 0, 92); c.fill(); c.beginPath(); c.moveTo(S, 0); c.lineTo(82, 0); c.quadraticCurveTo(98, 60, S, 92); c.fill(); }
      c.fillStyle = '#2a1430';
      if (kind === 1) {                                     // a cat on the sill
        c.beginPath(); c.ellipse(66, 104, 17, 24, 0, 0, TAU); c.fill();
        c.beginPath(); c.arc(66, 74, 12, 0, TAU); c.fill();
        c.beginPath(); c.moveTo(55, 70); c.lineTo(57, 54); c.lineTo(66, 64); c.lineTo(75, 54); c.lineTo(77, 70); c.fill();
        c.lineWidth = 5; c.strokeStyle = '#2a1430'; c.beginPath(); c.moveTo(80, 116); c.quadraticCurveTo(104, 110, 98, 88); c.stroke();
      } else if (kind === 2) {                              // a candle
        c.fillStyle = '#fff6da'; c.fillRect(58, 78, 13, 40); c.fillStyle = '#ffffff';
        c.beginPath(); c.ellipse(64, 66, 6, 13, 0, 0, TAU); c.fill(); c.fillStyle = '#5a2a40'; c.fillRect(46, 114, 36, 8);
      } else if (kind === 3) {                              // a pointed hat, thinking
        c.beginPath(); c.moveTo(30, 70); c.lineTo(66, 8); c.lineTo(72, 30); c.lineTo(94, 70); c.fill();
        c.beginPath(); c.arc(62, 82, 17, 0, TAU); c.fill(); c.fillRect(36, 96, 54, 32);
      } else if (kind === 5) {                              // nobody, holding a lamp
        c.fillStyle = 'rgba(10,70,60,0.8)'; c.beginPath(); c.arc(64, 60, 18, 0, TAU); c.fill(); c.fillRect(44, 74, 40, 54);
        c.fillStyle = '#eafff6'; c.fillRect(56, 55, 5, 7); c.fillRect(68, 55, 5, 7);
      }
      c.strokeStyle = '#3a2030'; c.lineWidth = 7; c.strokeRect(3, 3, S - 6, S - 6);
      c.lineWidth = 4; c.beginPath(); c.moveTo(64, 0); c.lineTo(64, S); c.moveTo(0, 58); c.lineTo(S, 58); c.stroke();
    };
  }
  painter('win1', pane(1)); painter('win2', pane(2)); painter('win3', pane(3)); painter('win4', pane(4)); painter('win5', pane(5));

  // an old door: boards, long hinges, a knocker with a face
  painter('door', function (c) {
    boards(false)(c);
    c.fillStyle = '#26223a';
    [26, 92].forEach(function (y) { c.fillRect(0, y, 92, 9); c.beginPath(); c.arc(94, y + 4.5, 8, 0, TAU); c.fill(); });
    c.fillStyle = '#e8b23a'; c.beginPath(); c.arc(100, 64, 8, 0, TAU); c.fill();
    c.fillStyle = '#26223a'; c.fillRect(96, 60, 3, 3); c.fillRect(102, 60, 3, 3);
    c.strokeStyle = '#e8b23a'; c.lineWidth = 3; c.beginPath(); c.arc(100, 72, 7, 0, Math.PI); c.stroke();
    c.strokeStyle = 'rgba(14,6,20,0.7)'; c.lineWidth = 6; c.strokeRect(2, 2, S - 4, S - 4);
  });

  // a tall pointed window of coloured glass (nothing outside the arch)
  function lancet(a, bb, d) {
    return function (c) {
      function arch(inset) {
        c.beginPath(); c.moveTo(inset, S); c.lineTo(inset, 52);
        c.quadraticCurveTo(inset + 4, 18, 64, inset * 0.8); c.quadraticCurveTo(S - inset - 4, 18, S - inset, 52); c.lineTo(S - inset, S); c.closePath();
      }
      c.fillStyle = '#1c1838'; arch(4); c.fill();
      c.save(); arch(13); c.clip();
      var rnd = seeded(53 + a.length), cols = [a, bb, d, '#ffffff'];
      for (var y = -1; y < 9; y++) for (var x = -1; x < 6; x++) {
        var cx = x * 26 + (y % 2 ? 13 : 0), cy = y * 17;
        c.fillStyle = cols[Math.floor(rnd() * 3.25)];
        c.beginPath(); c.moveTo(cx, cy - 17); c.lineTo(cx + 13, cy); c.lineTo(cx, cy + 17); c.lineTo(cx - 13, cy); c.closePath(); c.fill();
        c.strokeStyle = '#1c1838'; c.lineWidth = 2.4; c.stroke();
      }
      c.restore();
      c.fillStyle = '#1c1838'; c.fillRect(61, 20, 6, S);
    };
  }
  painter('lancet1', lancet('#5ad0ff', '#7dffc4', '#5a6cff'));
  painter('lancet2', lancet('#ffb23a', '#ff5a5a', '#ff7ad8'));

  // the rose windows: twelve petals round a heart, two hundred panes
  function rose(set, heart) {
    return function (c) {
      c.save(); c.translate(64, 64);
      c.fillStyle = '#1c1838'; c.beginPath(); c.arc(0, 0, 63.5, 0, TAU); c.fill();
      for (var k = 0; k < 12; k++) {
        c.save(); c.rotate(k * TAU / 12);
        c.fillStyle = set[k % set.length]; c.beginPath(); c.moveTo(0, -18); c.bezierCurveTo(12, -26, 11, -40, 0, -46); c.bezierCurveTo(-11, -40, -12, -26, 0, -18); c.fill();
        c.fillStyle = 'rgba(255,255,255,0.45)'; c.beginPath(); c.ellipse(0, -34, 2.4, 7, 0, 0, TAU); c.fill();
        c.rotate(TAU / 24);
        c.fillStyle = set[(k + 1) % set.length]; c.beginPath(); c.arc(0, -52, 6.6, 0, TAU); c.fill();
        c.fillStyle = set[(k + 2) % set.length]; c.beginPath(); c.moveTo(-3, -22); c.lineTo(3, -22); c.lineTo(5.6, -41); c.lineTo(-5.6, -41); c.fill();
        c.restore();
      }
      c.fillStyle = heart; c.beginPath(); c.arc(0, 0, 14, 0, TAU); c.fill();
      c.fillStyle = '#1c1838'; c.beginPath(); c.arc(-4.6, -2, 2.4, 0, TAU); c.arc(4.6, -2, 2.4, 0, TAU); c.fill();
      c.strokeStyle = '#1c1838'; c.lineWidth = 2; c.beginPath(); c.arc(0, 1, 7, 0.35, Math.PI - 0.35); c.stroke();
      c.lineWidth = 3; c.beginPath(); c.arc(0, 0, 16, 0, TAU); c.stroke(); c.beginPath(); c.arc(0, 0, 61, 0, TAU); c.stroke();
      c.restore();
    };
  }
  painter('rose1', rose(['#5ad0ff', '#7dffc4', '#8a7aff'], '#eafff6'));
  painter('rose2', rose(['#ff8a3a', '#ff4a6a', '#ffd23a'], '#fff2c0'));

  // the Last Stop's tiles, and the band along them
  painter('tile', function (c) {
    var rnd = seeded(61);
    for (var y = 0; y < 8; y++) for (var x = 0; x < 8; x++) {
      c.fillStyle = shadeOf(rnd, 0.14, 0.30); c.fillRect(x * 16, y * 16, 16, 16);
      c.fillStyle = 'rgba(255,255,255,0.34)'; c.fillRect(x * 16 + 2, y * 16 + 2, 9, 1.8);
      c.fillStyle = 'rgba(10,40,60,0.40)'; c.fillRect(x * 16, y * 16, 16, 1.4); c.fillRect(x * 16, y * 16, 1.4, 16);
    }
  });

  // a clock's face, every numeral on it a three
  painter('dial', function (c) {
    c.fillStyle = '#2a2444'; c.beginPath(); c.arc(64, 64, 64, 0, TAU); c.fill();
    c.fillStyle = '#e8b23a'; c.beginPath(); c.arc(64, 64, 61, 0, TAU); c.fill();
    c.fillStyle = '#fbf3da'; c.beginPath(); c.arc(64, 64, 55, 0, TAU); c.fill();
    c.fillStyle = '#2a1c3a'; c.font = 'bold 15px Georgia, serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
    for (var k = 0; k < 12; k++) {
      c.save(); c.translate(64, 64); c.rotate(k * TAU / 12); c.fillText('III', 0, -42); c.fillRect(-1.2, -54, 2.4, 5); c.restore();
    }
    c.strokeStyle = '#c42c46'; c.lineWidth = 2.4; c.beginPath(); c.arc(64, 64, 52, 6.48, 6.62); c.stroke();
    c.font = 'italic 9px Georgia, serif'; c.fillText('Wraithwood', 64, 84);
  });
  painter('three', function (c) {
    c.fillStyle = 'rgba(28,20,64,0.72)';
    [[18, 26], [50, 28], [82, 26]].forEach(function (b) { c.fillRect(b[0], 18, b[1], 92); });
    c.fillRect(8, 8, 112, 13); c.fillRect(8, 107, 112, 13);
  });

  // the advertisements in The Last Stop
  function poster(bg, ink, big, lines, art) {
    return function (c) {
      c.fillStyle = bg; c.fillRect(0, 0, S, S);
      if (art) art(c);
      c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = ink;
      var size = 25; c.font = 'bold ' + size + 'px Georgia, serif';
      while (c.measureText(big).width > 116 && size > 10) { size--; c.font = 'bold ' + size + 'px Georgia, serif'; }
      c.fillText(big, 64, 20);
      c.font = 'bold 11px Verdana, sans-serif';
      lines.forEach(function (l, i) { c.fillText(l, 64, 118 - (lines.length - 1 - i) * 13); });
      c.strokeStyle = ink; c.lineWidth = 3; c.strokeRect(3, 3, S - 6, S - 6);
    };
  }
  painter('ad1', poster('#0f3a4a', '#eafff6', 'SHEETS!', ['NEW WHITE ONES', 'only 2 holes each'], function (c) {
    c.fillStyle = '#eafff6'; c.beginPath(); c.arc(64, 58, 24, Math.PI, 0); c.lineTo(88, 92); c.lineTo(78, 84); c.lineTo(70, 92); c.lineTo(60, 84); c.lineTo(50, 92); c.lineTo(40, 86); c.closePath(); c.fill();
    c.fillStyle = '#0f3a4a'; c.beginPath(); c.arc(56, 56, 4, 0, TAU); c.arc(72, 56, 4, 0, TAU); c.fill();
  }));
  painter('ad2', poster('#f2c43a', '#3a1c40', 'BOO JUICE', ['It goes', 'right through you'], function (c) {
    c.fillStyle = '#3a1c40'; c.fillRect(54, 36, 20, 54); c.fillRect(59, 28, 10, 10); c.fillStyle = '#7dffc4'; c.fillRect(57, 52, 14, 34);
  }));
  painter('ad3', poster('#7a2a5a', '#ffe6c8', 'HEADS FOUND', ['Lost Property,', 'Wraithwood Halt'], function (c) {
    c.fillStyle = '#e8d9b8'; [[34, 58], [64, 52], [94, 58]].forEach(function (p) { c.beginPath(); c.arc(p[0], p[1], 13, 0, TAU); c.fill(); });
    c.fillStyle = '#2a1430'; c.fillRect(20, 42, 28, 5); c.fillRect(26, 30, 16, 13); c.fillStyle = '#c42c46'; c.beginPath(); c.moveTo(80, 50); c.lineTo(94, 28); c.lineTo(108, 50); c.fill();
  }));
  painter('ad4', poster('#1c2a6a', '#cfe0ff', 'THE 3:33', ['Running late', 'since 1926'], function (c) {
    c.fillStyle = '#7dffc4'; c.fillRect(24, 56, 66, 22); c.fillRect(74, 40, 22, 38); c.fillRect(30, 40, 9, 18); c.beginPath(); c.arc(40, 80, 9, 0, TAU); c.arc(64, 80, 9, 0, TAU); c.arc(88, 80, 9, 0, TAU); c.fill();
    c.fillStyle = 'rgba(207,224,255,0.6)'; c.beginPath(); c.arc(28, 34, 7, 0, TAU); c.arc(16, 30, 9, 0, TAU); c.fill();
  }));
  painter('ad5', poster('#2a7a5a', '#fff6da', 'MIND THE GAP', ['it minds you'], function (c) {
    c.fillStyle = '#08201c'; c.fillRect(12, 50, 104, 34); c.fillStyle = '#ffd23a'; c.beginPath(); c.arc(46, 66, 6, 0, TAU); c.arc(82, 66, 6, 0, TAU); c.fill(); c.fillStyle = '#08201c'; c.fillRect(45, 62, 2.4, 9); c.fillRect(81, 62, 2.4, 9);
  }));
  painter('ad6', poster('#e8dcc0', '#2a1430', 'SEE THE TARN', ['Come for the day', 'Stay for ever'], function (c) {
    c.fillStyle = '#16275c'; c.fillRect(8, 32, 112, 62); c.fillStyle = '#fff0c8'; c.beginPath(); c.arc(92, 48, 9, 0, TAU); c.fill();
    c.fillStyle = '#9a98c4'; for (var k = 0; k < 5; k++) { c.fillRect(12 + k * 24, 56, 5, 16); } c.fillRect(8, 52, 112, 6); c.fillStyle = 'rgba(154,152,196,0.4)'; for (k = 0; k < 5; k++) c.fillRect(12 + k * 24, 74, 5, 14);
  }));
  painter('board', function (c) {
    c.fillStyle = '#12101e'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#ffd23a'; c.font = 'bold 12px Verdana, sans-serif'; c.textAlign = 'left'; c.textBaseline = 'middle';
    c.fillText('ARRIVALS', 6, 12);
    [['3:33', 'NOWHERE'], ['3:33', 'YONDER'], ['3:33', 'HEREAFTER'], ['3:33', 'BACK AGAIN']].forEach(function (r, i) {
      var y = 32 + i * 20; c.fillStyle = '#26223a'; c.fillRect(4, y - 8, 120, 16);
      c.fillStyle = '#f6ecd2'; c.font = 'bold 9px Verdana, sans-serif'; c.fillText(r[0], 7, y); c.fillText(r[1], 36, y);
      c.fillStyle = '#ff7a5a'; c.fillText('LATE', 98, y);
    });
    c.fillStyle = '#7dffc4'; c.font = 'bold 10px Verdana, sans-serif'; c.textAlign = 'center'; c.fillText('DELAYS: 100 YEARS', 64, 116);
  });

  // headstones
  function tomb(lines, art) {
    return function (c) {
      c.fillStyle = 'rgba(20,14,52,0.16)'; c.fillRect(0, 0, S, S);
      c.fillStyle = 'rgba(24,16,56,0.9)'; c.textAlign = 'center'; c.textBaseline = 'middle';
      var size = lines.length > 4 ? 14 : 16, y0 = 72 - (lines.length - 1) * size * 0.56;
      lines.forEach(function (l, i) {
        var s2 = size; c.font = 'bold ' + s2 + 'px Georgia, serif';
        while (c.measureText(l).width > 112 && s2 > 8) { s2--; c.font = 'bold ' + s2 + 'px Georgia, serif'; }
        c.fillText(l, 64, y0 + i * size * 1.16);
      });
      if (art === 'wings') { c.beginPath(); c.arc(64, 18, 8, 0, TAU); c.fill(); c.beginPath(); c.moveTo(54, 18); c.quadraticCurveTo(30, 6, 18, 20); c.quadraticCurveTo(36, 22, 54, 26); c.moveTo(74, 18); c.quadraticCurveTo(98, 6, 110, 20); c.quadraticCurveTo(92, 22, 74, 26); c.fill(); }
      if (art === 'wheel') { c.strokeStyle = 'rgba(24,16,56,0.9)'; c.lineWidth = 3; c.beginPath(); c.arc(64, 20, 13, 0, TAU); c.moveTo(51, 20); c.lineTo(77, 20); c.moveTo(64, 7); c.lineTo(64, 33); c.stroke(); }
      c.strokeStyle = 'rgba(255,255,255,0.22)'; c.lineWidth = 2; c.beginPath(); c.moveTo(90, S); c.lineTo(98, 104); c.lineTo(92, 92); c.stroke();
    };
  }
  painter('rip1', tomb(['HERE LIES', 'THE GUARD', 'OF THE 3:33', '', 'All change'], 'wheel'));
  painter('rip2', tomb(['BACK', 'IN 5', 'MINUTES', '1926 -'], 'wings'));
  painter('rip3', tomb(['I SAID', 'LEFT', '', '(a driver)'], 'wheel'));
  painter('rip4', tomb(['RESPAWNING', 'IN 5... 4...', '3... 2...'], 'wings'));
  painter('rip5', tomb(['AT LAST', 'A SEAT TO', 'HERSELF'], 'wings'));
  painter('rip6', tomb(['HE HAD A', 'VALID', 'TICKET'], 'wheel'));

  // luggage: hide with its stitching, and the labels stuck on it
  painter('hide', function (c) {
    var rnd = seeded(71);
    for (var k = 0; k < 130; k++) { c.fillStyle = shadeOf(rnd, 0.16, 0.10); c.beginPath(); c.arc(rnd() * S, rnd() * S, 2 + rnd() * 7, 0, TAU); c.fill(); }
    c.strokeStyle = 'rgba(255,236,190,0.55)'; c.lineWidth = 1.6; c.setLineDash([6, 4]); c.strokeRect(6, 6, S - 12, S - 12); c.setLineDash([]);
    c.strokeStyle = 'rgba(12,4,20,0.5)'; c.lineWidth = 5; c.strokeRect(1.5, 1.5, S - 3, S - 3);
  });
  function label(bg, ink, big, small, round) {
    return function (c) {
      c.save(); c.translate(64, 64); c.rotate(-0.08);
      c.fillStyle = bg;
      if (round) { c.beginPath(); c.arc(0, 0, 56, 0, TAU); c.fill(); c.strokeStyle = ink; c.lineWidth = 4; c.beginPath(); c.arc(0, 0, 49, 0, TAU); c.stroke(); }
      else { c.fillRect(-58, -40, 116, 80); c.strokeStyle = ink; c.lineWidth = 4; c.strokeRect(-53, -35, 106, 70); }
      c.fillStyle = ink; c.textAlign = 'center'; c.textBaseline = 'middle';
      var s2 = 26; c.font = 'bold ' + s2 + 'px Georgia, serif';
      while (c.measureText(big).width > (round ? 84 : 98) && s2 > 9) { s2--; c.font = 'bold ' + s2 + 'px Georgia, serif'; }
      c.fillText(big, 0, -8); c.font = 'bold 11px Verdana, sans-serif'; c.fillText(small, 0, 16);
      c.restore();
    };
  }
  painter('label1', label('#f6ecd2', '#c42c46', 'NOT WANTED', 'ON VOYAGE', false));
  painter('label2', label('#3448a8', '#f6ecd2', 'YONDER', 'via the tarn', true));
  painter('label3', label('#7dffc4', '#143a3a', 'THIS SIDE UP', '(we think)', false));
  painter('label4', label('#ff8a22', '#2a1430', 'HAUNTED', 'handle with care', true));

  // jack-o'-lanterns: only the holes, glowing
  function jack(kind) {
    return function (c) {
      function cut(fn) { c.fillStyle = '#ffd23a'; c.beginPath(); fn(); c.closePath(); c.fill(); c.strokeStyle = '#8a2a0a'; c.lineWidth = 4; c.stroke(); }
      if (kind === 1) {
        cut(function () { c.moveTo(18, 54); c.lineTo(38, 24); c.lineTo(54, 54); }); cut(function () { c.moveTo(74, 54); c.lineTo(90, 24); c.lineTo(110, 54); });
        cut(function () { c.moveTo(58, 66); c.lineTo(64, 56); c.lineTo(70, 66); });
        cut(function () { c.moveTo(14, 76); c.lineTo(34, 84); c.lineTo(42, 76); c.lineTo(52, 88); c.lineTo(64, 78); c.lineTo(76, 88); c.lineTo(86, 76); c.lineTo(94, 84); c.lineTo(114, 76); c.quadraticCurveTo(98, 118, 64, 118); c.quadraticCurveTo(30, 118, 14, 76); });
      } else if (kind === 2) {
        cut(function () { c.arc(38, 44, 15, 0, TAU); }); cut(function () { c.arc(92, 44, 11, 0, TAU); });
        cut(function () { c.ellipse(64, 94, 17, 22, 0, 0, TAU); }); c.fillStyle = '#e0661a'; c.fillRect(56, 71, 11, 12);
      } else {
        cut(function () { c.moveTo(14, 34); c.lineTo(52, 50); c.lineTo(22, 58); }); cut(function () { c.moveTo(114, 34); c.lineTo(76, 50); c.lineTo(106, 58); });
        cut(function () { c.moveTo(20, 82); c.lineTo(108, 74); c.lineTo(98, 100); c.lineTo(84, 90); c.lineTo(72, 104); c.lineTo(58, 92); c.lineTo(44, 106); c.lineTo(32, 94); });
      }
    };
  }
  painter('jack1', jack(1)); painter('jack2', jack(2)); painter('jack3', jack(3));

  painter('web', function (c) {
    c.strokeStyle = 'rgba(235,240,255,0.75)'; c.lineWidth = 1.5;
    for (var k = 0; k <= 5; k++) { var a = k / 5 * Math.PI / 2; c.beginPath(); c.moveTo(0, 0); c.lineTo(Math.cos(a) * 124, Math.sin(a) * 124); c.stroke(); }
    for (var r = 18; r < 124; r += 17) {
      c.beginPath();
      for (k = 0; k <= 5; k++) { var b = k / 5 * Math.PI / 2, m = b - Math.PI / 20; if (!k) c.moveTo(r, 0); else c.quadraticCurveTo(Math.cos(m) * r * 0.86, Math.sin(m) * r * 0.86, Math.cos(b) * r, Math.sin(b) * r); }
      c.stroke();
    }
  });
  painter('ivy', function (c) {
    var rnd = seeded(83);
    for (var k = 0; k < 90; k++) {
      var y = Math.pow(rnd(), 1.4) * 120, x = rnd() * S * (1 - y / 260) + y * 0.2;
      c.fillStyle = ['#2a7a5a', '#3a9a68', '#1f5f58'][k % 3]; c.beginPath(); c.moveTo(x, y); c.lineTo(x + 7, y + 4); c.lineTo(x + 4, y + 11); c.lineTo(x - 4, y + 10); c.lineTo(x - 6, y + 3); c.fill();
    }
  });
  painter('books', function (c) {
    var rnd = seeded(91); c.fillStyle = '#2e1c28'; c.fillRect(0, 0, S, S);
    for (var r = 0; r < 4; r++) {
      var x = 4;
      while (x < 120) { var w = 5 + rnd() * 7, h = 18 + rnd() * 9; c.fillStyle = ['#a03a4a', '#3a6a9a', '#d8a83a', '#4a8a6a', '#8a5ab0', '#e8dcc0'][Math.floor(rnd() * 6)]; c.fillRect(x, 4 + r * 31 + 28 - h, w, h); c.fillStyle = 'rgba(255,240,200,0.5)'; c.fillRect(x + 1, 4 + r * 31 + 33 - h, w - 2, 2); x += w + 1; }
      c.fillStyle = '#6e4636'; c.fillRect(0, r * 31 + 32, S, 4);
    }
  });
  painter('holes', function (c) {
    // pigeonholes, stuffed with letters nobody ever came for
    var rnd = seeded(97); c.fillStyle = '#6e4636'; c.fillRect(0, 0, S, S);
    for (var y = 0; y < 5; y++) for (var x = 0; x < 6; x++) {
      var px = 3 + x * 21, py = 3 + y * 25; c.fillStyle = '#241624'; c.fillRect(px, py, 18, 21);
      for (var k = 0; k < 4; k++) if (rnd() < 0.8) { c.fillStyle = ['#f6ecd2', '#e8d8b0', '#cfe0ff', '#f0c8c0'][Math.floor(rnd() * 4)]; c.fillRect(px + 2 + k * 4, py + 5 + rnd() * 6, 3, 15); }
    }
  });
  painter('paper', function (c) {
    c.fillStyle = '#efe6cc'; c.fillRect(0, 0, S, S); c.fillStyle = '#1a1630'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.font = 'bold 15px Georgia, serif'; c.fillText('THE DAILY WAIL', 64, 13); c.fillRect(6, 23, 116, 2);
    c.font = 'bold 17px Georgia, serif'; c.fillText('3:33 LOST', 64, 38); c.font = 'bold 12px Georgia, serif'; c.fillText('Passengers cross', 64, 54);
    c.fillStyle = 'rgba(26,22,48,0.55)'; for (var k = 0; k < 9; k++) { c.fillRect(8, 66 + k * 6.6, 50, 2.4); c.fillRect(70, 66 + k * 6.6, k < 5 ? 0 : 50, 2.4); }
    c.fillStyle = '#8a86a0'; c.fillRect(70, 65, 50, 30); c.fillStyle = '#1a1630'; c.fillRect(76, 80, 26, 8); c.fillRect(96, 72, 8, 16);
  });
  painter('ouija', function (c) {
    c.fillStyle = '#7a4a34'; c.fillRect(0, 0, S, S); c.fillStyle = '#2a1430'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.font = 'bold 13px Georgia, serif'; c.fillText('ANY TRAIN?', 64, 14); c.font = 'bold 15px Georgia, serif'; c.fillText('YES', 22, 36); c.fillText('LATE', 100, 36);
    var abc = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'; c.font = 'bold 11px Georgia, serif';
    for (var k = 0; k < 26; k++) { var row = k < 13 ? 0 : 1, i = k % 13, a = -Math.PI / 2 + (i - 6) * 0.17; c.fillText(abc.charAt(k), 64 + Math.cos(a) * 74, 128 + row * 20 + Math.sin(a) * 74); }
    c.font = 'bold 14px Georgia, serif'; c.fillText('3 : 3 3', 64, 108); c.strokeStyle = '#2a1430'; c.lineWidth = 3; c.strokeRect(3, 3, S - 6, S - 6);
  });
  painter('spell', function (c) {
    // the ring of marks round the seance, and at the ends of every shelter
    c.strokeStyle = '#eafff6'; c.lineWidth = 3; c.beginPath(); c.arc(64, 64, 58, 0, TAU); c.stroke(); c.beginPath(); c.arc(64, 64, 44, 0, TAU); c.stroke();
    c.lineWidth = 2.4;
    for (var k = 0; k < 16; k++) {
      c.save(); c.translate(64, 64); c.rotate(k * TAU / 16); c.beginPath();
      if (k % 4 === 0) { c.arc(0, -51, 4, 0, TAU); } else if (k % 4 === 1) { c.moveTo(-4, -47); c.lineTo(0, -56); c.lineTo(4, -47); } else if (k % 4 === 2) { c.moveTo(-3, -56); c.lineTo(3, -46); c.moveTo(3, -56); c.lineTo(-3, -46); } else { c.moveTo(0, -56); c.lineTo(0, -46); c.moveTo(-4, -51); c.lineTo(4, -51); }
      c.stroke(); c.restore();
    }
    c.beginPath(); for (k = 0; k <= 5; k++) { var a = -Math.PI / 2 + k * TAU * 2 / 5; if (!k) c.moveTo(64 + Math.cos(a) * 43, 64 + Math.sin(a) * 43); else c.lineTo(64 + Math.cos(a) * 43, 64 + Math.sin(a) * 43); } c.stroke();
  });
  painter('map', function (c) {
    c.fillStyle = '#f6ecd2'; c.fillRect(0, 0, S, S); c.lineWidth = 5; c.lineCap = 'round'; c.lineJoin = 'round';
    c.strokeStyle = '#c42c46'; c.beginPath(); c.moveTo(10, 30); c.lineTo(40, 44); c.lineTo(64, 64); c.lineTo(90, 90); c.lineTo(118, 98); c.stroke();
    c.strokeStyle = '#3448a8'; c.beginPath(); c.moveTo(10, 98); c.lineTo(40, 84); c.lineTo(64, 64); c.lineTo(90, 38); c.lineTo(118, 30); c.stroke();
    c.strokeStyle = '#2aa87a'; c.setLineDash([3, 7]); c.beginPath(); c.arc(64, 64, 46, 0, TAU); c.stroke(); c.setLineDash([]);
    c.fillStyle = '#fff'; c.strokeStyle = '#1a1630'; c.lineWidth = 2.4; [[10, 30], [40, 44], [64, 64], [90, 90], [118, 98], [10, 98], [40, 84], [90, 38], [118, 30]].forEach(function (p) { c.beginPath(); c.arc(p[0], p[1], 4.4, 0, TAU); c.fill(); c.stroke(); });
    c.fillStyle = '#1a1630'; c.font = 'bold 9px Verdana, sans-serif'; c.textAlign = 'center'; c.fillText('YOU WERE HERE', 64, 122);
  });
  painter('carpet', function (c) {
    c.fillStyle = '#8a2a4a'; c.fillRect(0, 0, S, S); c.strokeStyle = '#ffc85a'; c.lineWidth = 3; c.strokeRect(7, 7, S - 14, S - 14); c.strokeRect(15, 15, S - 30, S - 30);
    for (var y = 0; y < 3; y++) for (var x = 0; x < 3; x++) { var px = 34 + x * 30, py = 34 + y * 30; c.fillStyle = (x + y) % 2 ? '#ffc85a' : '#7ac8ff'; c.beginPath(); c.moveTo(px, py - 11); c.lineTo(px + 11, py); c.lineTo(px, py + 11); c.lineTo(px - 11, py); c.fill(); }
  });


  // ---- light and weather: pictures that are nothing but a soft edge
  function glow(rgb, peak, power) {
    return function (c) {
      var g = c.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
      for (var i = 0; i <= 10; i++) {
        var k = i / 10;
        g.addColorStop(k, 'rgba(' + rgb + ',' + (peak * Math.pow(1 - k, power)).toFixed(4) + ')');
      }
      c.fillStyle = g; c.fillRect(0, 0, S, S);
    };
  }
  painter('halo', glow('255,178,84', 0.62, 2.2));
  painter('haloc', glow('96,220,255', 0.66, 2.0));
  painter('halog', glow('110,255,190', 0.60, 2.0));
  painter('mist', function (c) {
    var rnd = seeded(91);
    for (var i = 0; i < 9; i++) {
      var x = S / 2 + (rnd() - 0.5) * S * 0.5, y = S / 2 + (rnd() - 0.5) * S * 0.34, r = S * (0.16 + rnd() * 0.16);
      var g = c.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, 'rgba(150,190,255,0.20)'); g.addColorStop(0.5, 'rgba(150,190,255,0.10)'); g.addColorStop(1, 'rgba(150,190,255,0)');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
    }
  });
  // a moon as round as a cheese, and a few seas on it that look like somebody
  painter('moon', function (c) {
    var rnd = seeded(33);
    c.beginPath(); c.arc(S / 2, S / 2, S * 0.48, 0, TAU); c.clip();
    c.fillStyle = '#fff1c2'; c.fillRect(0, 0, S, S);
    [[0.34, 0.36, 0.13], [0.63, 0.33, 0.11], [0.50, 0.60, 0.17], [0.24, 0.62, 0.08], [0.76, 0.58, 0.09], [0.46, 0.18, 0.06]].forEach(function (p) {
      c.fillStyle = 'rgba(206,172,104,0.55)'; c.beginPath(); c.arc(p[0] * S, p[1] * S, p[2] * S, 0, TAU); c.fill();
      c.fillStyle = 'rgba(230,200,132,0.55)'; c.beginPath(); c.arc(p[0] * S + 2, p[1] * S + 2, p[2] * S * 0.78, 0, TAU); c.fill();
    });
    for (var i = 0; i < 26; i++) {
      var x = rnd() * S, y = rnd() * S, r = 1 + rnd() * 3.4;
      c.fillStyle = 'rgba(190,156,92,0.5)'; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill();
      c.fillStyle = 'rgba(255,250,220,0.7)'; c.beginPath(); c.arc(x + 0.8, y + 0.8, r * 0.6, 0, TAU); c.fill();
    }
    var g = c.createRadialGradient(S * 0.42, S * 0.40, S * 0.2, S / 2, S / 2, S * 0.5);
    g.addColorStop(0, 'rgba(255,255,255,0.18)'); g.addColorStop(0.7, 'rgba(255,240,190,0)'); g.addColorStop(1, 'rgba(222,160,90,0.55)');
    c.fillStyle = g; c.fillRect(0, 0, S, S);
  });
  painter('moonglow', glow('196,214,255', 0.46, 2.4));
  painter('glint', function (c) {
    var g = c.createRadialGradient(0, 0, 0, 0, 0, 1);
    g.addColorStop(0, 'rgba(255,244,206,0.95)'); g.addColorStop(0.45, 'rgba(255,232,170,0.5)'); g.addColorStop(1, 'rgba(255,226,150,0)');
    c.save(); c.translate(S / 2, S / 2); c.scale(S * 0.5, S * 0.34); c.fillStyle = g; c.fillRect(-1, -1, 2, 2); c.restore();
  });
  // the draught of it: streaks
  painter('streak', function (c) {
    var rnd = seeded(12);
    for (var i = 0; i < 22; i++) {
      var y = rnd() * S, x = rnd() * S * 0.5, w = S * (0.3 + rnd() * 0.5), g = c.createLinearGradient(x, 0, x + w, 0);
      g.addColorStop(0, 'rgba(190,255,230,0)'); g.addColorStop(0.5, 'rgba(190,255,230,' + (0.2 + rnd() * 0.5).toFixed(2) + ')'); g.addColorStop(1, 'rgba(190,255,230,0)');
      c.fillStyle = g; c.fillRect(x, y, w, 1 + rnd() * 2.4);
    }
  });
  // the inside of a coach at night, and everybody in it
  painter('coach', function (c) {
    var g = c.createLinearGradient(0, 0, 0, S);
    g.addColorStop(0, '#d8fff0'); g.addColorStop(0.6, '#8affd4'); g.addColorStop(1, '#3ad8a8');
    c.fillStyle = g; c.fillRect(0, 0, S, S);
    c.fillStyle = 'rgba(8,60,64,0.78)';
    [[0.24, 0.50, 0], [0.50, 0.44, 1], [0.77, 0.53, 2]].forEach(function (p) {
      var x = p[0] * S, y = p[1] * S;
      c.beginPath(); c.arc(x, y, S * 0.085, 0, TAU); c.fill();
      c.fillRect(x - S * 0.10, y + S * 0.09, S * 0.20, S * 0.5);
      if (p[2] === 0) { c.fillRect(x - S * 0.09, y - S * 0.24, S * 0.18, S * 0.17); c.fillRect(x - S * 0.13, y - S * 0.09, S * 0.26, S * 0.025); }
      if (p[2] === 1) { c.beginPath(); c.ellipse(x, y - S * 0.06, S * 0.15, S * 0.05, 0, 0, TAU); c.fill(); }
      if (p[2] === 2) { c.fillRect(x - S * 0.02, y - S * 0.17, S * 0.04, S * 0.10); c.beginPath(); c.arc(x, y - S * 0.05, S * 0.09, Math.PI, 0); c.fill(); }
    });
    c.fillStyle = 'rgba(6,44,52,0.9)'; c.fillRect(0, 0, S, 5); c.fillRect(0, S - 7, S, 7); c.fillRect(0, 0, 5, S); c.fillRect(S - 5, 0, 5, S);
  });
  // the face on the front of it
  painter('grin', function (c) {
    c.fillStyle = '#0a3a40'; c.fillRect(0, 0, S, S);
    var g = c.createRadialGradient(S / 2, S / 2, 6, S / 2, S / 2, S * 0.56);
    g.addColorStop(0, '#2aa890'); g.addColorStop(1, '#0c4a50');
    c.fillStyle = g; c.beginPath(); c.arc(S / 2, S / 2, S * 0.48, 0, TAU); c.fill();
    c.strokeStyle = '#8affd4'; c.lineWidth = 4; c.stroke();
    c.fillStyle = '#f4fff0';
    c.beginPath(); c.moveTo(26, 40); c.lineTo(56, 52); c.lineTo(32, 62); c.closePath(); c.fill();
    c.beginPath(); c.moveTo(102, 40); c.lineTo(72, 52); c.lineTo(96, 62); c.closePath(); c.fill();
    c.beginPath(); c.moveTo(18, 74); c.quadraticCurveTo(64, 100, 110, 74); c.quadraticCurveTo(64, 128, 18, 74); c.closePath(); c.fill();
    c.fillStyle = '#0a3a40';
    for (var k = 0; k < 7; k++) c.fillRect(30 + k * 10.5, 74, 3.4, 40);
  });
  // the inn's sign: who sits on a railway bogie all night, and why it is called that
  painter('bogie', function (c) {
    c.fillStyle = '#3a2468'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#ffe9a0'; c.beginPath(); c.arc(94, 30, 15, 0, TAU); c.fill();
    c.fillStyle = '#120c2c';
    c.beginPath(); c.moveTo(26, 86); c.quadraticCurveTo(28, 34, 62, 30); c.quadraticCurveTo(98, 34, 102, 86); c.closePath(); c.fill();
    c.beginPath(); c.moveTo(38, 46); c.lineTo(30, 18); c.lineTo(54, 34); c.closePath(); c.fill();
    c.beginPath(); c.moveTo(86, 46); c.lineTo(94, 18); c.lineTo(70, 34); c.closePath(); c.fill();
    c.fillStyle = '#ffd86a'; c.beginPath(); c.ellipse(50, 56, 9, 11, 0, 0, TAU); c.ellipse(78, 56, 9, 11, 0, 0, TAU); c.fill();
    c.fillStyle = '#120c2c'; c.beginPath(); c.arc(52, 58, 4, 0, TAU); c.arc(80, 58, 4, 0, TAU); c.fill();
    c.strokeStyle = '#ffd86a'; c.lineWidth = 3; c.beginPath(); c.moveTo(48, 74); c.lineTo(54, 79); c.lineTo(60, 74); c.lineTo(66, 79); c.lineTo(72, 74); c.lineTo(78, 79); c.stroke();
    c.fillStyle = '#8a8aa8'; c.fillRect(14, 86, 100, 7);
    [34, 94].forEach(function (x) { c.fillStyle = '#8a8aa8'; c.beginPath(); c.arc(x, 99, 12, 0, TAU); c.fill(); c.fillStyle = '#3a2468'; c.beginPath(); c.arc(x, 99, 5, 0, TAU); c.fill(); });
    c.fillStyle = '#f6ecd2'; c.textAlign = 'center'; c.font = 'bold 13px Georgia, serif'; c.fillText('THE BOGIE MAN', 64, 122);
  });
  // what the conductor gives you
  painter('single', function (c) {
    c.fillStyle = '#f0e0b0'; c.fillRect(0, 22, S, 84);
    c.fillStyle = 'rgba(160,110,50,0.25)'; c.fillRect(0, 22, S, 6); c.fillRect(0, 100, S, 6);
    c.fillStyle = '#7a2a2a'; c.textAlign = 'center';
    c.font = 'bold 13px Georgia, serif'; c.fillText('WRAITHWOOD', S / 2, 44); c.fillText('SINGLE', S / 2, 60);
    c.font = 'bold 26px Georgia, serif'; c.fillText('3:33', S / 2, 84);
    c.font = '9px Georgia, serif'; c.fillText('NO RETURN', S / 2, 97);
    c.globalCompositeOperation = 'destination-out'; c.beginPath(); c.arc(106, 78, 8, 0, TAU); c.fill(); c.globalCompositeOperation = 'source-over';
  });

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    var snd = function (name, fn) { GA.register('rr_gt_' + name, fn); };
    // a bell as heavy as a cart, and all the partials that go with it
    snd('toll', function (vol) {
      var f = 98;
      [[1, 3.6, 0.13], [2.0, 2.8, 0.07], [2.4, 2.2, 0.05], [3.0, 1.6, 0.035], [4.5, 0.9, 0.022]].forEach(function (p) {
        this.tone({ type: 'sine', freq: f * p[0], freqEnd: f * p[0] * 0.994, dur: p[1], gain: p[2] * vol });
      }, this);
      this.noise({ filter: 'bandpass', freq: 900, dur: 0.08, gain: 0.08 * vol });
    });
    // struck by hand: smaller, sweeter, a semitone sour
    snd('seance', function (vol) {
      [[392, 2.6, 0.08], [830, 2.0, 0.05], [1244, 1.2, 0.03]].forEach(function (p) {
        this.tone({ type: 'sine', freq: p[0], freqEnd: p[0] * 0.985, dur: p[1], gain: p[2] * vol });
      }, this);
      this.later(700, function () { this.tone({ type: 'sine', freq: 196, freqEnd: 185, dur: 2.2, gain: 0.05 * vol }); });
    });
    // two reeds that never quite agreed, sliding off the note
    snd('whistle', function (vol) {
      [[466, 392], [554, 466], [698, 587]].forEach(function (p) {
        this.tone({ type: 'triangle', freq: p[0], freqEnd: p[1], dur: 2.4, gain: 0.055 * vol });
        this.tone({ type: 'sawtooth', freq: p[0] * 1.006, freqEnd: p[1] * 1.01, dur: 2.2, gain: 0.012 * vol });
      }, this);
      this.noise({ filter: 'bandpass', freq: 1500, dur: 2.0, gain: 0.03 * vol });
    });
    snd('rush', function (vol) {
      this.noise({ filter: 'lowpass', freq: 520, dur: 1.5, gain: 0.17 * vol });
      this.noise({ filter: 'bandpass', freq: 1300, dur: 1.1, gain: 0.05 * vol });
      this.tone({ type: 'sine', freq: 62, freqEnd: 44, dur: 1.4, gain: 0.13 * vol });
    });
    snd('joint', function (vol) {
      this.noise({ filter: 'lowpass', freq: 700, dur: 0.07, gain: 0.10 * vol });
      this.later(110, function () { this.noise({ filter: 'lowpass', freq: 620, dur: 0.07, gain: 0.08 * vol }); });
    });
    // going through something: all the air in, then glass
    snd('hex', function (vol) {
      this.tone({ type: 'sine', freq: 1400, freqEnd: 120, dur: 0.9, gain: 0.10 * vol });
      this.noise({ filter: 'highpass', freq: 3200, dur: 0.7, gain: 0.07 * vol });
      [1568, 2093, 2637, 3136].forEach(function (f, i) {
        this.later(160 + i * 90, function () { this.tone({ type: 'sine', freq: f, freqEnd: f * 0.99, dur: 0.5, gain: 0.035 * vol }); });
      }, this);
    });
    snd('thaw', function (vol) {
      for (var i = 0; i < 5; i++) {
        this.later(i * 70, function () { this.noise({ filter: 'highpass', freq: 2600, dur: 0.06, gain: 0.05 * vol }); });
      }
      this.tone({ type: 'triangle', freq: 330, freqEnd: 494, dur: 0.6, gain: 0.05 * vol });
    });
    // all aboard: a ticket punched, a giggle
    snd('ticket', function (vol) {
      this.noise({ filter: 'bandpass', freq: 2400, dur: 0.05, gain: 0.12 * vol });
      this.tone({ type: 'square', freq: 1900, freqEnd: 900, dur: 0.05, gain: 0.04 * vol });
      [0, 1, 2, 3].forEach(function (i) {
        this.later(260 + i * 120, function () { this.tone({ type: 'triangle', freq: 740 - i * 40, freqEnd: 620 - i * 40, dur: 0.1, gain: 0.04 * vol }); });
      }, this);
    });
    snd('tick', function (vol) { this.tone({ type: 'square', freq: 1500, freqEnd: 1100, dur: 0.03, gain: 0.05 * vol }); });
    snd('owl', function (vol) {
      [[0, 0.16], [260, 0.16], [560, 0.7]].forEach(function (p) {
        this.later(p[0], function () { this.tone({ type: 'sine', freq: 392, freqEnd: 330, dur: p[1], gain: 0.07 * vol }); });
      }, this);
    });
    snd('caw', function (vol) {
      [0, 330].forEach(function (d) {
        this.later(d, function () {
          this.tone({ type: 'sawtooth', freq: 620, freqEnd: 430, dur: 0.2, gain: 0.045 * vol });
          this.noise({ filter: 'bandpass', freq: 1500, dur: 0.18, gain: 0.05 * vol });
        });
      }, this);
    });
    snd('bats', function (vol) {
      for (var i = 0; i < 5; i++) {
        (function (k) {
          this.later(k * 90, function () { this.tone({ type: 'sine', freq: 3400 + k * 180, freqEnd: 2600, dur: 0.05, gain: 0.02 * vol }); });
        }).call(this, i);
      }
    });
    snd('groan', function (vol) {
      this.tone({ type: 'sawtooth', freq: 74, freqEnd: 52, dur: 1.7, gain: 0.06 * vol });
      this.tone({ type: 'triangle', freq: 148, freqEnd: 96, dur: 1.5, gain: 0.05 * vol });
      this.noise({ filter: 'lowpass', freq: 300, dur: 1.2, gain: 0.04 * vol });
    });
    snd('giggle', function (vol) {
      for (var i = 0; i < 6; i++) {
        (function (k) {
          this.later(k * 85, function () { this.tone({ type: 'triangle', freq: 1046 - k * 60 + (k % 2) * 130, freqEnd: 880, dur: 0.07, gain: 0.035 * vol }); });
        }).call(this, i);
      }
    });
    // three-four time, with the lights off
    snd('waltz', function (vol) {
      var tune = [[0, 659], [2, 622], [3, 659], [5, 494], [6, 587], [7, 523], [8, 440], [10, 523], [11, 659], [12, 880], [15, 831], [18, 659]];
      var bass = [[0, 220], [3, 220], [6, 175], [9, 220], [12, 165], [15, 165], [18, 220]];
      tune.forEach(function (n) {
        this.later(n[0] * 300, function () { this.tone({ type: 'triangle', freq: n[1], freqEnd: n[1] * 0.995, dur: 0.5, gain: 0.034 * vol }); });
      }, this);
      bass.forEach(function (n) {
        this.later(n[0] * 300, function () { this.tone({ type: 'sine', freq: n[1] / 2, freqEnd: n[1] / 2, dur: 0.4, gain: 0.05 * vol }); });
        for (var k = 1; k < 3; k++) {
          this.later((n[0] + k) * 300, function () {
            this.tone({ type: 'triangle', freq: n[1] * 1.5, freqEnd: n[1] * 1.5, dur: 0.16, gain: 0.015 * vol });
          });
        }
      }, this);
    });
    snd('piano', function (vol) {
      [523, 622, 784, 740, 622, 523, 466, 523, 392, 415, 523, 622].forEach(function (f, i) {
        this.later(i * 170, function () {
          this.tone({ type: 'triangle', freq: f, freqEnd: f * 0.998, dur: 0.3, gain: 0.035 * vol });
          if (i % 3 === 0) this.tone({ type: 'sine', freq: f / 4, freqEnd: f / 4, dur: 0.35, gain: 0.04 * vol });
        });
      }, this);
    });
    snd('choir', function (vol) {
      [[220, 262, 330], [208, 247, 330], [196, 247, 294], [220, 262, 349]].forEach(function (chord, i) {
        this.later(i * 1100, function () {
          chord.forEach(function (f) { this.tone({ type: 'sine', freq: f, freqEnd: f * 1.003, dur: 1.3, gain: 0.032 * vol }); }, this);
        });
      }, this);
    });
    snd('bubble', function (vol) {
      for (var i = 0; i < 4; i++) {
        (function (k) {
          this.later(k * 140 + (k % 2) * 40, function () { this.tone({ type: 'sine', freq: 210 + k * 60, freqEnd: 420 + k * 70, dur: 0.09, gain: 0.05 * vol }); });
        }).call(this, i);
      }
    });
    snd('cat', function (vol) {
      this.tone({ type: 'sawtooth', freq: 520, freqEnd: 760, dur: 0.22, gain: 0.03 * vol });
      this.later(220, function () { this.tone({ type: 'sawtooth', freq: 760, freqEnd: 430, dur: 0.4, gain: 0.03 * vol }); });
    });
    snd('stone', function (vol) {
      this.noise({ filter: 'lowpass', freq: 360, dur: 0.7, gain: 0.11 * vol });
      this.tone({ type: 'sawtooth', freq: 60, freqEnd: 48, dur: 0.6, gain: 0.03 * vol });
    });
    snd('chime', function (vol) {
      [1175, 1397, 1760].forEach(function (f, i) {
        this.later(i * 110, function () { this.tone({ type: 'sine', freq: f, freqEnd: f, dur: 0.5, gain: 0.025 * vol }); });
      }, this);
    });
    // the next train does not stop here, or anywhere
    snd('mind', function (vol) {
      [440, 554, 659].forEach(function (f, i) {
        this.later(i * 240, function () { this.tone({ type: 'sine', freq: f, freqEnd: f, dur: 0.5, gain: 0.04 * vol }); });
      }, this);
      [150, 170, 130, 160, 120, 140, 110].forEach(function (f, i) {
        this.later(1000 + i * 170, function () {
          this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 0.9, dur: 0.14, gain: 0.03 * vol });
          this.noise({ filter: 'bandpass', freq: 700 + (i % 3) * 400, dur: 0.1, gain: 0.025 * vol });
        });
      }, this);
    });
    snd('hut', function (vol) {
      this.tone({ type: 'sawtooth', freq: 340, freqEnd: 520, dur: 0.12, gain: 0.04 * vol });
      this.later(150, function () { this.tone({ type: 'sawtooth', freq: 520, freqEnd: 300, dur: 0.3, gain: 0.045 * vol }); });
      this.noise({ filter: 'lowpass', freq: 500, dur: 0.25, gain: 0.05 * vol });
    });
    snd('maw', function (vol) {
      this.tone({ type: 'sawtooth', freq: 58, freqEnd: 40, dur: 1.8, gain: 0.07 * vol });
      this.noise({ filter: 'lowpass', freq: 240, dur: 2.0, gain: 0.12 * vol });
    });
    snd('snap', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1100, dur: 0.06, gain: 0.10 * vol });
      this.tone({ type: 'square', freq: 260, freqEnd: 140, dur: 0.07, gain: 0.05 * vol });
    });
    snd('quack', function (vol) {
      [0, 170].forEach(function (d) {
        this.later(d, function () { this.tone({ type: 'sawtooth', freq: 330, freqEnd: 250, dur: 0.11, gain: 0.04 * vol }); });
      }, this);
    });
  }

  // =============================================================== the hour
  /* What the night is doing, for everything that minds: kept by the twist
     (RailTwists.ghosttrain), read by the rigs.  ``tolled`` and ``gone`` are
     when the bells last began and the train was last by, on the clock the
     rigs are drawn from. */
  var NIGHT = { phase: 'idle', lane: 'a', tolled: -1e9, gone: -1e9, sets: 0, n: 0 };

  function clock() { return global.Rigs && global.Rigs.clock ? global.Rigs.clock() : Date.now() / 1000; }
  /* 0 on an ordinary night, 1 while the bells toll and the train runs: it
     sweeps in from the east, where the train comes from, lamp after lamp. */
  function haunted(x, t) {
    var far = (420 - x + HOME[0]) / 300;
    if (NIGHT.tolled > NIGHT.gone) return smooth((t - NIGHT.tolled - far) / 0.35);
    return 1 - smooth((t - NIGHT.gone - far) / 0.6);
  }

  // ================================================================== rigs
  var Rg = global.Rigs;
  var HOME = [0, 0, 0];                 // where the line's own (0, 0, 0) is in the world
  function kind(name, fn) {
    if (Rg) Rg.register('gt_' + name, function (spec, ctx) { if (name === 'sky') HOME = spec.p.slice(); return fn(spec, ctx); });
  }
  /* Is whoever is looking down on The Last Stop's platforms?  Nothing that
     moves up in the abbey need be drawn then; nor what moves down there, for
     anybody who is nowhere near a way down. */
  function below(pen) {
    var e = pen.eye;
    return !!e && e[1] < 25.9 && Math.abs(e[0] - HOME[0]) < 110 && Math.abs(e[2] - HOME[2]) < 27;
  }
  function above(pen) {
    var e = pen.eye;
    return !e || e[1] > 42 || Math.abs(e[0] - HOME[0]) > 190 || Math.abs(e[2] - HOME[2]) > 84;
  }
  var WARM = '#ffc25a', COLD = '#8fe8ff';
  var mixes = {};
  function hexOf(c) { return [parseInt(c.substr(1, 2), 16), parseInt(c.substr(3, 2), 16), parseInt(c.substr(5, 2), 16)]; }
  /* A colour some of the way from one to another, in sixteen steps. */
  function blend(a, b, k) {
    var n = Math.round(clamp(k, 0, 1) * 16), key = a + b + n;
    if (mixes[key]) return mixes[key];
    var p = hexOf(a), q = hexOf(b), out = '#';
    for (var i = 0; i < 3; i++) out += ('0' + Math.round(p[i] + (q[i] - p[i]) * n / 16).toString(16)).slice(-2);
    return (mixes[key] = out);
  }
  /* A picture with a soft edge that always faces whoever is looking. */
  var facing = { p: [0, 0, 0], r: null, s: 1 };
  function halo(pen, p, size, dec, lift) {
    var e = pen.eye;
    if (!e) return;
    var dx = e[0] - p[0], dy = e[1] - p[1], dz = e[2] - p[2], d = Math.hypot(dx, dy, dz) || 1;
    var k = (lift || 0) / d;
    facing.p[0] = p[0] + dx * k; facing.p[1] = p[1] + dy * k; facing.p[2] = p[2] + dz * k;
    facing.r = Rg.rot(Math.asin(clamp(-dy / d, -1, 1)), Math.atan2(dx, dz), 0);
    pen.part(facing, 'box', [0, 0, 0], [size, size, 0.02], '#ffffff', { a: -1, dec: 'gt_' + dec, m: 'neon' });
  }
  /* ... or stands upright and only turns to face them. */
  function banner(pen, p, w, h, dec) {
    var e = pen.eye;
    if (!e) return;
    facing.p[0] = p[0]; facing.p[1] = p[1]; facing.p[2] = p[2];
    facing.r = Rg.rot(0, Math.atan2(e[0] - p[0], e[2] - p[2]), 0);
    pen.part(facing, 'box', [0, 0, 0], [w, h, 0.02], '#ffffff', { a: -1, dec: 'gt_' + dec, m: 'neon' });
  }
  function nearest(ctx, p) {
    var best = null, d = 1e9, list = ctx && ctx.players ? ctx.players() : [];
    for (var i = 0; i < list.length; i++) {
      var q = list[i].pos, k = Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2]);
      if (k < d) { d = k; best = list[i]; }
    }
    return { d: d, p: best };
  }
  function ears(ctx, p) {
    var v = ctx && ctx.viewer ? ctx.viewer() : null;
    return v && v.eye ? Math.hypot(v.eye[0] - p[0], v.eye[1] - p[1], v.eye[2] - p[2]) : 1e9;
  }
  function play(ctx, name, p, vol) { if (ctx && ctx.sound) ctx.sound('rr_gt_' + name, p, vol); }
  function bearing(a, b) { return Math.atan2(b[0] - a[0], b[2] - a[2]); }
  function turned(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }

  // ---------------------------------------------------------- the departed
  var tints = {};
  var TONES = { green: ['#0a5a58', '#e2fff4'], blue: ['#1c3f9a', '#e6f2ff'], rose: ['#7a2a7a', '#ffe6fb'], gold: ['#7a4a12', '#fff4d0'] };
  function tint(c, tone) {
    var key = tone + c;
    if (tints[key]) return tints[key];
    var v = hexOf(c), lum = (v[0] * 0.3 + v[1] * 0.59 + v[2] * 0.11) / 255;
    return (tints[key] = blend(TONES[tone][0], TONES[tone][1], 0.12 + lum * 0.95));
  }
  /* A pen that draws whatever it is given as a ghost of it: in one light,
     see-through, and hardly there at all at the feet. */
  function spirit(pen, base, tone, alpha) {
    var g = Object.create(pen), part = Rg.Pen.prototype.part;
    g.part = function (f, k, off, size, c, o) {
      var y = Rg.point(f, off)[1] - base, a = alpha * clamp(0.12 + y * 0.30, 0.10, 1);
      var oo = { a: a, m: 'neon' };
      if (o) { oo.rx = o.rx; oo.ry = o.ry; oo.rz = o.rz; if (o.a !== undefined && o.a > 0) oo.a = a * o.a; }
      part.call(pen, f, k, off, size, tint(c, tone), oo);
    };
    return g;
  }
  function person(pen, f, o) { return global.Mannequin ? global.Mannequin.draw(pen, f, o) : null; }
  function pose() { return global.Mannequin.merge.apply(null, arguments); }
  /* Somebody dead, doing something. */
  function ghost(pen, f, o, tone, alpha) { return person(spirit(pen, f.p[1], tone || 'green', alpha || 0.62), f, o); }

  // what they wear that the living do not
  function bonnet(pen, top, o) {
    var c = o.hatColour || '#b8a8d8';
    pen.part(top, 'rbox', [0, -0.3, -0.15], [1.7, 1.0, 1.5], c);
    pen.part(top, 'box', [0, 0.02, 0.72], [2.0, 0.2, 0.5], c, { rx: -0.5 });
    pen.part(top, 'box', [0, 0.3, 0.1], [0.5, 0.4, 0.5], '#e8d8f0');
  }
  function hood(pen, top, o) {
    var c = o.hatColour || '#8a90c8';
    pen.part(top, 'rbox', [0, -0.5, -0.18], [1.84, 1.6, 1.6], c);
    pen.part(top, 'box', [0, 0.42, -0.3], [1.0, 0.5, 0.9], c);
  }
  function helmet(pen, top, o) {
    pen.part(top, 'cyl', [0, 0.1, 0], [1.6, 0.9, 1.6], o.hatColour || '#28304a');
    pen.part(top, 'cyl', [0, -0.32, 0], [2.1, 0.14, 2.1], o.hatColour || '#28304a');
    pen.part(top, 'box', [0, 0.1, 0.82], [0.5, 0.6, 0.1], '#e8b23a');
  }
  function lantern(colour) {
    return function (pen, h) {
      pen.part(h, 'box', [0, -0.2, 0.2], [0.08, 0.5, 0.08], '#33334c');
      pen.part(h, 'box', [0, -0.5, 0.2], [0.72, 0.12, 0.72], '#33334c');
      pen.part(h, 'box', [0, -0.95, 0.2], [0.5, 0.78, 0.5], colour, { m: 'neon' });
      pen.part(h, 'box', [0, -1.4, 0.2], [0.72, 0.12, 0.72], '#33334c');
    };
  }
  function newspaper(pen, h, o, side) {
    pen.part(h, 'box', [side * 0.95, 0.5, 0.25], [2.0, 2.3, 0.06], '#ffffff', { dec: 'gt_paper', dw: 1 });
  }

  // ------------------------------------------------------------- the lights
  var FLAT = Rg ? Rg.rot(-Math.PI / 2, 0, 0) : null;
  // every lantern on a post or a bracket: a flame, and the soft round of it
  kind('lamps', function (spec) {
    var pts = spec.pts || [];
    return {
      radius: 3000,
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], d = pen.away(p), s = p[3] || 1;
          if (d > 460) continue;
          var k = haunted(p[0], t), cold = k > 0.5;
          var fl = 1 + Math.sin(t * 9.3 + i * 1.7) * 0.06 + Math.sin(t * 15.1 + i * 2.9) * 0.05 + (cold ? Math.sin(t * 31 + i) * 0.14 : 0);
          var dip = 1 - 0.85 * (1 - Math.abs(k * 2 - 1));         // (it gutters as it turns)
          halo(pen, p, (d < 200 ? 7.4 : 9.5) * s * fl * dip, cold ? 'haloc' : 'halo', 1.3 * s);
          if (p[4] && d < 300) {
            var pool = { p: [p[0], p[1] - p[4] + 0.12, p[2]], r: FLAT, s: 1 };
            pen.part(pool, 'box', [0, 0, 0], [25 * fl, 25 * fl, 0.02], '#ffffff', { a: -1, dec: cold ? 'gt_haloc' : 'gt_halo', m: 'neon' });
          }
          if (d > 240) continue;
          var f = Rg.frame(p, i * 0.7);
          pen.part(f, 'box', [0, -0.25 * s, 0], [0.5 * s, 0.95 * s * fl * dip, 0.5 * s], cold ? COLD : WARM, { m: 'neon' });
          if (d < 90) pen.part(f, 'box', [0, 0.2 * s * fl, 0], [0.26 * s, 0.7 * s * fl * dip, 0.26 * s], cold ? '#e8fbff' : '#fff2c0', { m: 'neon', ry: 0.78 });
        }
      }
    };
  });

  // what hangs on a rope and swings: a lantern, a pumpkin, a bottle, a cage
  kind('hung', function (spec) {
    var pts = spec.pts || [];
    return {
      radius: 3000,
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], d = pen.away(p), drop = p[3], what = p[4];
          if (d > 260) continue;
          var k = haunted(p[0], t), cold = k > 0.5, wind = 0.05 + 0.12 * k;
          var sway = Math.sin(t * 1.1 + i * 1.9) * wind, sway2 = Math.sin(t * 0.83 + i * 2.7) * wind;
          var f = Rg.child(Rg.frame(p, i * 1.3), [0, 0, 0], sway, 0, sway2);
          pen.part(f, 'box', [0, -drop / 2, 0], [0.12, drop, 0.12], '#2a2440');
          var g = Rg.child(f, [0, -drop, 0], 0, Math.sin(t * 0.4 + i) * 0.6, 0);
          var c = cold ? COLD : WARM, fl = 1 + Math.sin(t * 9 + i * 2.1) * 0.07;
          if (d > 130) {
            if (what === 1) pen.part(g, 'box', [0, -1.0, 0], [2.2, 1.9, 2.2], '#ff8a22');
            else if (what !== 3) pen.part(g, 'box', [0, -1.0, 0], [0.8, 1.3, 0.8], what === 2 ? '#9ad8ff' : c, { m: 'neon' });
          } else if (what === 1) {
            pen.part(g, 'box', [0, -1.0, 0], [2.3, 1.9, 2.0], '#ff8a22', { dec: 'gt_jack' + (1 + i % 3), dw: 0 });
            pen.part(g, 'box', [0, -1.0, 0], [2.0, 1.8, 2.3], '#e0661a');
            pen.part(g, 'box', [0, 0.1, 0], [0.4, 0.5, 0.4], '#4f9f42');
          } else if (what === 2) {
            pen.part(g, 'box', [0, -0.3, 0], [0.34, 0.6, 0.34], '#6a90c8', { a: 0.7 });
            pen.part(g, 'box', [0, -1.15, 0], [0.9, 1.3, 0.9], '#9ad8ff', { a: 0.35, m: 'glass' });
            c = ['#ff7ad8', '#7dffc4', '#ffd86a', '#7ac8ff'][i % 4];
            pen.part(g, 'box', [Math.sin(t * 1.7 + i) * 0.15, -1.2 + Math.sin(t * 2.3 + i) * 0.25, Math.cos(t * 1.4 + i) * 0.15], [0.36, 0.36, 0.36], c, { m: 'neon' });
          } else if (what === 3) {
            pen.part(g, 'box', [0, -0.1, 0], [1.5, 0.16, 1.5], '#e8b23a', { m: 'metal' });
            pen.part(g, 'box', [0, -2.1, 0], [1.5, 0.16, 1.5], '#e8b23a', { m: 'metal' });
            for (var q = 0; q < 8; q++) {
              var a = q * TAU / 8;
              pen.part(g, 'box', [Math.cos(a) * 0.68, -1.1, Math.sin(a) * 0.68], [0.08, 2.0, 0.08], '#e8b23a', { m: 'metal' });
            }
            pen.part(g, 'box', [0, -1.5, 0], [0.9, 0.08, 0.08], '#6e4636');
          } else {
            pen.part(g, 'box', [0, -0.15, 0], [1.5, 0.3, 1.5], '#33334c', { m: 'metal' });
            pen.part(g, 'box', [0, -0.95, 0], [0.62, 1.1 * fl, 0.62], c, { m: 'neon' });
            pen.part(g, 'box', [0, -1.75, 0], [1.3, 0.24, 1.3], '#33334c', { m: 'metal' });
            for (var sx = -1; sx <= 1; sx += 2) for (var sz = -1; sz <= 1; sz += 2) pen.part(g, 'box', [sx * 0.55, -0.95, sz * 0.55], [0.12, 1.5, 0.12], '#33334c', { m: 'metal' });
          }
          if (what !== 3) halo(pen, Rg.point(g, [0, -1, 0]), (what === 2 ? 3.6 : 6.4) * fl, what === 2 ? 'halog' : cold ? 'haloc' : 'halo', 1.4);
        }
      }
    };
  });

  // candles: a few together, never the same height
  kind('candles', function (spec) {
    var pts = spec.pts || [];
    return {
      radius: 3000,
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], d = pen.away(p), n = p[3] || 1;
          if (d > 190) continue;
          var k = haunted(p[0], t), cold = k > 0.5;
          for (var q = 0; q < n; q++) {
            var a = q * 2.1 + i, r = n > 1 ? 0.42 : 0, h = 0.5 + 0.28 * ((q * 5 + i) % 3);
            var b = [p[0] + Math.cos(a) * r, p[1], p[2] + Math.sin(a) * r], f = Rg.frame(b, a);
            pen.part(f, 'box', [0, h / 2, 0], [0.26, h, 0.26], '#f6ecd2');
            var fl = 1 + Math.sin(t * 11 + i * 3 + q * 2) * 0.16;
            pen.part(f, 'box', [Math.sin(t * 7 + q) * 0.02, h + 0.18 * fl, 0], [0.14, 0.34 * fl, 0.14], cold ? COLD : WARM, { m: 'neon' });
          }
          if (d < 120) halo(pen, [p[0], p[1] + 0.9, p[2]], 2.6 + n * 0.4, cold ? 'haloc' : 'halo', 0.5);
        }
      }
    };
  });

  // fires: in the grates, in a brazier
  kind('flames', function (spec) {
    var pts = spec.pts || [];
    return {
      radius: 3000,
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], d = pen.away(p), s = p[3] || 1;
          if (d > 260) continue;
          var k = haunted(p[0], t), f = Rg.frame(p, 0), tongues = d < 90 ? 7 : 3;
          for (var q = 0; q < tongues; q++) {
            var u = ((t * (0.9 + 0.13 * q) + q * 0.37) % 1), a = q * 2.4 + i, r = 0.55 * s * (1 - u * 0.6);
            var c = k > 0.5 ? (u < 0.4 ? '#e8fbff' : '#5ac8ff') : (u < 0.35 ? '#fff0a8' : (u < 0.7 ? '#ffae3a' : '#ff6a2a'));
            pen.part(f, 'box', [Math.cos(a) * r, 0.3 * s + u * 2.0 * s, Math.sin(a) * r * 0.5], [0.8 * s * (1 - u * 0.75), 0.9 * s * (1 - u * 0.5), 0.5 * s * (1 - u * 0.7)], c,
                     { m: 'neon', ry: a + u, rz: 0.3 * Math.sin(t * 3 + q) });
          }
          if (d < 90) for (var l = -1; l <= 1; l++) pen.part(f, 'box', [l * 0.45 * s, 0.14 * s, 0], [0.4 * s, 0.3 * s, 1.1 * s], '#4a2a24', { ry: l * 0.5 });
          halo(pen, [p[0], p[1] + 1.1 * s, p[2]], 8.5 * s * (1 + Math.sin(t * 8 + i) * 0.06), k > 0.5 ? 'haloc' : 'halo', 1.2 * s);
        }
      }
    };
  });

  // chimneys.  What comes out of one of them is not altogether smoke.
  kind('smoke', function (spec) {
    var pts = spec.pts || [];
    return {
      radius: 3000,
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], d = pen.away(p), what = p[3] || 0, rnd = h1(i + 7);
          if (d > 420) continue;
          var n = d < 200 ? 6 : 4, c = what === 1 ? '#8affd4' : '#aab4e4';
          for (var q = 0; q < n; q++) {
            var u = (t * 0.11 + q / n + rnd) % 1, drift = u * u * 9;
            var x = p[0] - drift + Math.sin(t * 0.8 + q * 2 + i) * u * 1.4, y = p[1] + u * 13, z = p[2] + Math.sin(t * 0.6 + q + i) * u * 2.2;
            var w = 1.0 + u * 3.6, f = { p: [x, y, z], r: Rg.rot(0, q * 1.3 + t * 0.15, u * 0.8), s: 1 };
            pen.part(f, 'box', [0, 0, 0], [w, w * 0.8, w], c, { a: 0.42 * (1 - u) * Math.min(1, u * 8) });
            if (what === 1 && q === 0 && u > 0.3 && u < 0.9) {        // (it has eyes)
              for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * w * 0.2, w * 0.1, w * 0.52], [w * 0.14, w * 0.2, 0.1], '#0a3a40', { a: 0.9 * (1 - u) + 0.1 });
            }
          }
        }
      }
    };
  });

  // it is always very nearly 3:33: the minute hand gets there when it tolls
  kind('clocks', function (spec, ctx) {
    var pts = spec.pts || [], ticked = 0;
    return {
      radius: 3000,
      update: function (dt, t) {
        var s = Math.floor(t);
        if (s === ticked) return;
        ticked = s;
        if (NIGHT.phase !== 'toll') return;
        for (var i = 0; i < pts.length; i++) if (ears(ctx, pts[i]) < 34) { play(ctx, 'tick', pts[i], 0.9); break; }
      },
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], d = pen.away(p), r = p[3];
          if (d > 90 + r * 70) continue;
          var k = haunted(p[0], t), f = Rg.frame(p, p[4]);
          // the second hand sticks, trembles, tries again
          var beat = t % 1, sec = Math.floor(t) % 2 ? 0.0 : 0.1;
          var min = 32 + 1 * k + (k < 0.5 ? (beat < 0.08 ? 0.35 * (1 - beat / 0.08) : 0) : 0);
          var am = -min * TAU / 60, ah = -(3 + min / 60) * TAU / 12, as = -(58 + sec * 10 + (k > 0.5 ? t * 60 : 0)) * TAU / 60;
          var big = r > 3, c = big ? '#1a1630' : '#1a1630';
          if (big || p[5] === 1) pen.part(f, 'cyl', [0, 0, -0.06], [r * 1.86, 0.06, r * 1.86], k > 0.5 ? '#8fe8ff' : '#ffe9b0', { rx: Math.PI / 2, m: 'neon', a: 0.34 });
          hand(pen, f, ah, r * 0.52, r * 0.13, 0.10, c);
          hand(pen, f, am, r * 0.80, r * 0.09, 0.16, c);
          if (d < 130) hand(pen, f, as, r * 0.84, r * 0.035, 0.22, '#c42c46');
          pen.part(f, 'cyl', [0, 0, 0.2], [r * 0.2, 0.2, r * 0.2], '#e8b23a', { rx: Math.PI / 2, m: 'metal' });
        }
      }
    };
  });
  function hand(pen, f, a, len, w, out, c) {
    pen.part(f, 'box', [-Math.sin(a) * len * 0.42, Math.cos(a) * len * 0.42, out], [w, len * 1.16, 0.07], c, { rz: a });
  }

  // the gantries' arms: at danger when it is that line's turn
  kind('signals', function (spec) {
    var pts = spec.pts || [], at = [];
    return {
      radius: 3000,
      update: function (dt, t) {
        for (var i = 0; i < pts.length; i++) {
          var lane = pts[i][2] - (spec.p ? spec.p[2] : 0) < 0 ? 'a' : 'b';
          var want = NIGHT.phase !== 'idle' && lane === NIGHT.lane ? 1 : 0;
          at[i] = at[i] === undefined ? want : Rg.approach(at[i], want, 5, dt);
        }
      },
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], k = at[i] || 0;
          if (pen.away(p) > 360) continue;
          var f = Rg.child(Rg.frame(p, p[3]), [0, 0, 0], 0, 0, (1 - k) * 0.62 + Math.sin(t * 20) * 0.02 * k);
          pen.part(f, 'box', [2.6, 0, 0], [5.4, 1.0, 0.24], '#d8342a');
          pen.part(f, 'box', [4.3, 0, 0.02], [0.5, 1.02, 0.26], '#f6ecd2');
          pen.part(f, 'box', [-0.6, 0, 0], [1.3, 1.5, 0.3], '#33334c', { m: 'metal' });
          var c = k > 0.5 ? '#ff4a3a' : '#7dffc4';
          pen.part(f, 'box', [-0.6, 0, 0.2], [0.7, 0.8, 0.1], c, { m: 'neon' });
          pen.part(f, 'box', [-0.6, 0, -0.2], [0.7, 0.8, 0.1], c, { m: 'neon' });
        }
      }
    };
  });

  // inn signs and shop signs, creaking on their irons
  kind('signs', function (spec) {
    var pts = spec.pts || [];
    return {
      radius: 3000,
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], text = String(p[4] || '');
          if (pen.away(p) > 260) continue;
          var f = Rg.child(Rg.frame(p, p[3] + Math.PI / 2), [0, 0, 0], 0, 0, 0);
          var g = Rg.child(f, [0, 0, 0], Math.sin(t * 1.3 + i * 1.7) * (0.10 + 0.25 * haunted(p[0], t)), 0, 0);
          for (var s = -1; s <= 1; s += 2) pen.part(g, 'box', [s * 1.1, -0.3, 0], [0.1, 0.7, 0.1], '#33334c', { m: 'metal' });
          pen.part(g, 'box', [0, -1.9, 0], [3.5, 2.7, 0.3], '#4a3030');
          var dec = text === 'BOGIE' ? 'gt_bogie' : 't~' + text + '~f6ecd2~1a1630~1.3';
          pen.part(g, 'box', [0, -1.9, 0.18], [3.1, 2.3, 0.06], '#f6ecd2', { dec: dec });
          pen.part(g, 'box', [0, -1.9, -0.18], [3.1, 2.3, 0.06], '#f6ecd2', { dec: dec, ry: Math.PI });
        }
      }
    };
  });

  // the light in a pumpkin: it breathes, and now and then one laughs
  kind('jacks', function (spec, ctx) {
    var pts = spec.pts || [], next = 6, who = -1, since = 9;
    return {
      radius: 3000,
      update: function (dt, t) {
        since += dt; next -= dt;
        if (next < 0) {
          next = 7 + h1(Math.floor(t)) * 9; who = -1;
          for (var i = 0; i < pts.length; i++) {
            var q = (i + Math.floor(t)) % pts.length;
            if (ears(ctx, pts[q]) < 46) { who = q; break; }
          }
          if (who >= 0) { since = 0; play(ctx, 'giggle', pts[who], 0.8); }
        }
      },
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], d = pen.away(p), w = p[3];
          if (d > 320) continue;
          var hop = i === who && since < 0.8 ? 1 + Math.abs(Math.sin(since * 24)) * 0.35 : 1;
          halo(pen, p, w * 1.5 * hop * (1 + 0.08 * Math.sin(t * 7 + i * 2.3)), haunted(p[0], t) > 0.5 ? 'halog' : 'halo', w * 0.62);
        }
      }
    };
  });

  // weathervanes: a cockerel, or a witch on a broom; neither of them agree
  kind('vanes', function (spec) {
    var pts = spec.pts || [];
    return {
      radius: 3000,
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i];
          if (pen.away(p) > 420) continue;
          var k = haunted(p[0], t), f = Rg.frame(p, Math.sin(t * 0.23 + i * 2.1) * 1.4 + i + k * t * 9);
          pen.part(f, 'box', [0, -0.6, 0], [0.24, 1.6, 0.24], '#e8b23a', { m: 'metal' });
          pen.part(f, 'box', [0, 0.1, 0], [0.16, 0.16, 5.0], '#e8b23a', { m: 'metal' });
          pen.part(f, 'box', [0, 0.1, 2.6], [0.2, 0.8, 0.8], '#e8b23a', { m: 'metal', rx: 0.785 });
          if (p[3]) {
            pen.part(f, 'box', [0, 0.8, -0.2], [0.2, 1.2, 0.9], '#1a1630');
            pen.part(f, 'box', [0, 1.6, -0.1], [0.2, 0.6, 0.6], '#1a1630');
            pen.part(f, 'box', [0, 2.0, -0.1], [0.2, 0.14, 1.3], '#1a1630');
            pen.part(f, 'box', [0, 2.4, -0.2], [0.2, 0.7, 0.5], '#1a1630', { rx: -0.2 });
            pen.part(f, 'box', [0, 0.5, -1.7], [0.24, 0.7, 1.1], '#e8b23a', { m: 'metal' });
            pen.part(f, 'box', [0, 1.0, -1.0], [0.16, 0.8, 1.0], '#1a1630', { rx: 0.6 });
          } else {
            pen.part(f, 'box', [0, 0.9, 0], [0.2, 1.1, 1.3], '#e8b23a', { m: 'metal' });
            pen.part(f, 'box', [0, 1.7, 0.6], [0.2, 0.9, 0.5], '#e8b23a', { m: 'metal' });
            pen.part(f, 'box', [0, 2.3, 0.6], [0.2, 0.4, 0.5], '#d8342a');
            pen.part(f, 'box', [0, 1.5, -0.9], [0.2, 1.5, 0.5], '#e8b23a', { m: 'metal', rx: -0.5 });
          }
        }
      }
    };
  });

  // what toadstools breathe out
  kind('spores', function (spec) {
    var pts = spec.pts || [], C = ['#ff7ad8', '#7dffc4', '#ffd86a', '#7ac8ff'];
    return {
      radius: 3000,
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], d = pen.away(p), w = p[3];
          if (d > 190) continue;
          for (var q = 0; q < 5; q++) {
            var u = (t * (0.07 + 0.02 * (q % 3)) + h1(i * 7 + q)) % 1, a = q * 2.5 + i + u * 2;
            var f = { p: [p[0] + Math.cos(a) * w * (0.3 + 0.35 * u), p[1] - 0.6 + Math.sin(u * 3) * 7, p[2] + Math.sin(a) * w * (0.3 + 0.35 * u)], r: Rg.rot(t + q, t * 0.7 + q, 0), s: 1 };
            var s = 0.30 * Math.sin(u * Math.PI);
            pen.part(f, 'box', [0, 0, 0], [s, s, s], C[(i + q) % 4], { m: 'neon' });
          }
        }
      }
    };
  });

  // the candles in the crossing tower, a wheel of them, turning
  kind('chandelier', function (spec) {
    var r = spec.a[0];
    return {
      radius: 60,
      draw: function (pen, t) {
        if (below(pen)) return;
        var p = spec.p, k = haunted(p[0], t), f = Rg.child(Rg.frame(p, t * 0.12 + k * Math.sin(t * 2.0) * 0.3), [0, 0, 0], Math.sin(t * 0.7) * 0.03 * (1 + 4 * k), 0, Math.cos(t * 0.6) * 0.03 * (1 + 4 * k));
        for (var q = 0; q < 12; q++) {
          var a = q * TAU / 12;
          pen.part(f, 'box', [Math.sin(a) * r, 0, Math.cos(a) * r], [r * 0.54, 0.5, 0.6], '#33334c', { m: 'metal', ry: a });
          var at = [Math.sin(a) * r, 0.7, Math.cos(a) * r];
          pen.part(f, 'box', at, [0.4, 1.0, 0.4], '#f6ecd2');
          pen.part(f, 'box', [at[0], 1.5 + Math.sin(t * 10 + q * 2) * 0.06, at[2]], [0.24, 0.66, 0.24], k > 0.5 ? COLD : WARM, { m: 'neon' });
          if (q % 2 === 0) halo(pen, Rg.point(f, [at[0], 1.5, at[2]]), 4.6, k > 0.5 ? 'haloc' : 'halo', 0.5);
        }
        for (var s = 0; s < 4; s++) {
          var b = s * TAU / 4 + 0.4;
          pen.rod(Rg.point(f, [Math.sin(b) * r, 0.2, Math.cos(b) * r]), [p[0], p[1] + 15, p[2]], 0.16, '#33334c', { m: 'metal' }, 'box');
          pen.part(f, 'box', [0, 0, 0], [r * 1.9, 0.3, 0.3], '#33334c', { m: 'metal', ry: b });
        }
        pen.part(f, 'box', [0, 0, 0], [1.4, 1.0, 1.4], '#e8b23a', { m: 'metal' });
      }
    };
  });

  // strings of little lights over the ballroom
  kind('string', function (spec) {
    var a = spec.p, b = spec.q, C = ['#ff7ad8', '#7dffc4', '#ffd86a', '#7ac8ff'], n = 9;
    return {
      radius: 60,
      draw: function (pen, t) {
        var last = a;
        for (var i = 1; i <= n; i++) {
          var k = i / n, sag = Math.sin(k * Math.PI) * 3.2, w = Math.sin(t * 1.1 + i * 0.5) * 0.25 * Math.sin(k * Math.PI);
          var q = [lerp(a[0], b[0], k) + w, lerp(a[1], b[1], k) - sag, lerp(a[2], b[2], k)];
          pen.rod(last, q, 0.08, '#2a2440', null, 'box');
          if (i < n) {
            var f = Rg.frame(q, i), on = 0.75 + 0.25 * Math.sin(t * 3 + i * 1.3);
            pen.part(f, 'box', [0, -0.35, 0], [0.5 * on, 0.6 * on, 0.5 * on], C[(i + spec.a[0]) % 4], { m: 'neon' });
          }
          last = q;
        }
      }
    };
  });

  // the moon's own clock: the hour stone lit, and the shadow that goes round
  kind('moondial', function (spec) {
    var r = spec.a[0];
    return {
      radius: 30,
      draw: function (pen, t) {
        var f = Rg.frame(spec.p, 0), k = haunted(spec.p[0], t);
        var at = k > 0.5 ? 3.55 : 3.53 + Math.sin(t * 0.3) * 0.012, a = at * TAU / 12;
        pen.part(f, 'box', [Math.sin(a) * r * 0.55, 0.02, -Math.cos(a) * r * 0.55], [0.9, 0.06, r * 1.05], '#33406a', { ry: -a });
        for (var q = 0; q < 12; q++) {
          var b = q * TAU / 12, on = q === 3 ? 1 : 0.3 + 0.2 * Math.sin(t * 1.5 + q);
          pen.part(f, 'box', [Math.sin(b) * r, 0.05, -Math.cos(b) * r], [1.3, 0.1, 0.5], q === 3 ? '#ffe9a0' : '#9ac0ff', { m: 'neon', ry: -b, a: on });
        }
      }
    };
  });

  /* The sky: a moon as big as a house, stars, one of them falling now and
     then, something with a lamp at the front of it crossing the moon -- and
     the moon again, in pieces, on the tarn. */
  kind('sky', function (spec) {
    var M = spec.moon, l = Math.hypot(M[0], M[1], M[2]), D = [M[0] / l, M[1] / l, M[2] / l], FAR = 372, SIZE = 62;
    var right = [-D[2], 0, D[0]], rl = Math.hypot(right[0], right[2]); right = [right[0] / rl, 0, right[2] / rl];
    var up = [-D[1] * right[2], D[0] * right[2] - D[2] * right[0] < 0 ? -(D[0] * right[2] - D[2] * right[0]) : D[0] * right[2] - D[2] * right[0], D[1] * right[0]];
    var stars = [], i;
    for (i = 0; i < 90; i++) {
      var a = h1(i) * TAU, e = 0.16 + Math.pow(h1(i + 300), 1.4) * 1.3;
      var d = [Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)];
      if (d[0] * D[0] + d[1] * D[1] + d[2] * D[2] < 0.965) stars.push({ d: d, s: 0.5 + h1(i + 60) * 1.0, c: ['#ffffff', '#cfe0ff', '#fff0c8'][i % 3], w: 1 + h1(i + 90) * 3 });
    }
    var tarn = spec.tarn, WY = spec.water;
    function at(e, d, k, u, v) {
      return [e[0] + d[0] * k + right[0] * u + up[0] * v, e[1] + d[1] * k + right[1] * u + up[1] * v, e[2] + d[2] * k + right[2] * u + up[2] * v];
    }
    return {
      radius: 1e6,
      // (the hour, for the rigs, where there is no twist to keep it)
      event: function (k, msg) {
        if (k !== 'ghost' || !msg) return;
        if (msg.on === 'toll' && NIGHT.tolled <= NIGHT.gone) { NIGHT.tolled = clock(); NIGHT.phase = 'toll'; NIGHT.lane = msg.lane || NIGHT.lane; }
        if (msg.on === 'run') NIGHT.phase = 'run';
        if (msg.on === 'gone' && NIGHT.tolled > NIGHT.gone) { NIGHT.gone = clock(); NIGHT.phase = 'idle'; }
      },
      draw: function (pen, t) {
        var e = pen.eye;
        if (!e) return;
        var i, f;
        for (i = 0; i < stars.length; i++) {
          var st = stars[i], tw = st.s * (0.8 + 0.5 * Math.sin(t * st.w + i * 2.7));
          f = { p: [e[0] + st.d[0] * 390, e[1] + st.d[1] * 390, e[2] + st.d[2] * 390], r: Rg.rot(0, i, 0.78), s: 1 };
          pen.part(f, 'box', [0, 0, 0], [tw, tw, tw], st.c, { m: 'neon' });
        }
        var fall = t % 17;
        if (fall < 0.9) {
          var n = Math.floor(t / 17), a0 = h1(n) * TAU, u = fall / 0.9;
          for (i = 0; i < 6; i++) {
            var k = u - i * 0.05;
            if (k < 0) continue;
            var el = 1.0 - k * 0.5, az = a0 + k * 0.5;
            f = { p: [e[0] + Math.cos(az) * Math.cos(el) * 380, e[1] + Math.sin(el) * 380, e[2] + Math.sin(az) * Math.cos(el) * 380], r: Rg.rot(0, 0, 0.78), s: 1 };
            pen.part(f, 'box', [0, 0, 0], [2.2 - i * 0.34, 2.2 - i * 0.34, 2.2 - i * 0.34], '#ffffff', { m: 'neon', a: (1 - u) * (1 - i * 0.14) });
          }
        }
        var m = at(e, D, FAR, 0, 0);
        halo(pen, m, 210, 'moonglow', 0);
        halo(pen, m, SIZE, 'moon', 2);
        // the night mail, going over
        var go = (t % 52) / 13;
        if (go < 1) {
          var x = (go - 0.5) * 92, yaw = Math.atan2(right[0], right[2]);
          for (i = 0; i < 5; i++) {
            var cx = x - i * 6.6, cy = 3 + Math.sin(cx * 0.10) * 3.4;
            if (Math.hypot(cx, cy) > 40) continue;
            f = { p: at(e, D, FAR - 12, cx, cy), r: Rg.rot(-Math.cos(cx * 0.10) * 0.32, yaw, 0), s: 1 };
            pen.part(f, 'box', [0, 0, 0], [1.6, i ? 2.4 : 2.0, i ? 5.6 : 6.2], '#1a1e48');
            if (i) for (var w = -1; w <= 1; w++) pen.part(f, 'box', [0, 0.2, w * 1.6], [1.8, 0.8, 0.8], '#ffd86a', { m: 'neon' });
            else { pen.part(f, 'box', [0, 1.6, 1.8], [0.9, 1.8, 0.9], '#1a1e48'); pen.part(f, 'box', [0, 1.4, -1.9], [1.6, 2.0, 2.0], '#1a1e48'); pen.part(f, 'box', [0, 0.1, 3.2], [1.0, 1.0, 0.6], '#fff2c0', { m: 'neon' }); }
          }
        }
        // the moon in the water: where a mirror would show it, in strips
        if (!tarn || e[1] <= WY + 0.5) return;
        var run = (e[1] - WY) / D[1], hx = D[0], hz = D[2], hl = Math.hypot(hx, hz);
        hx /= hl; hz /= hl;
        var back = run * hl, mx = e[0] + hx * back, mz = e[2] + hz * back, R0 = run * Math.tan(SIZE / 2 / FAR);
        var az2 = Math.atan2(hx, hz);
        for (i = -9; i <= 9; i++) {
          var v = i / 9, along = v * R0 * 2.15 + (Math.abs(v) > 0.72 ? Math.sin(t * 0.7 + i) * R0 * 0.5 : 0), wide = Math.sqrt(Math.max(0.05, 1 - v * v)) * R0 * 2.0;
          var wob = Math.sin(t * 1.6 + i * 1.9) * R0 * 0.13, px = mx + hx * along + hz * wob, pz = mz + hz * along - hx * wob;
          if (px < tarn[0] + 4 || px > tarn[1] - 4 || pz < tarn[2] + 4 || pz > tarn[3] - 4) continue;
          f = { p: [px, WY + 0.05, pz], r: Rg.rot(-Math.PI / 2, az2, 0), s: 1 };
          pen.part(f, 'box', [0, 0, 0], [wide * (1.2 + 0.2 * Math.sin(t * 2.1 + i)), R0 * 0.42, 0.02], '#ffffff', { a: -1, dec: 'gt_glint', m: 'neon' });
        }
      }
    };
  });

  // mist: banks of it, rolling about where the ground is low
  kind('mist', function (spec) {
    var banks = spec.banks || [];
    return {
      radius: 3000,
      draw: function (pen, t) {
        for (var i = 0; i < banks.length; i++) {
          var b = banks[i], d = pen.away(b), s = b[3];
          if (d > 420) continue;
          var k = haunted(b[0], t);
          for (var q = 0; q < 4; q++) {
            var a = q * 1.9 + i + t * 0.03 * (q % 2 ? 1 : -1), r = s * (0.25 + 0.3 * (q % 3)), y = b[1] + 0.5 + q * 0.7 + k * 1.2;
            var p = [b[0] + Math.cos(a) * r + Math.sin(t * 0.09 + q + i) * 6, y, b[2] + Math.sin(a) * r + Math.cos(t * 0.07 + q) * 5];
            if (q < 2) {
              var f = { p: p, r: Rg.rot(-Math.PI / 2, a + t * 0.02, 0), s: 1 };
              pen.part(f, 'box', [0, 0, 0], [s * 1.9, s * 1.7, 0.02], '#ffffff', { a: -1, dec: 'gt_mist', m: 'neon' });
            } else if (d > 26) {
              banner(pen, [p[0], y + s * 0.12, p[2]], s * 1.6, s * (0.42 + 0.2 * k), 'mist');
            }
          }
        }
      }
    };
  });

  // leaves coming down through the wood, and the odd moth
  kind('leaves', function (spec) {
    var C = ['#ff8a2e', '#e0385a', '#ffc83a', '#a04ac0', '#c46a34'], N = 46, BOX = 74;
    return {
      radius: 1e6,
      draw: function (pen, t) {
        var e = pen.eye;
        if (!e) return;
        var x0 = spec.p[0], blow = 1 + 3 * haunted(e[0], t);
        for (var i = 0; i < N; i++) {
          var fall = 2.2 + h1(i) * 2.0, h = 34, y = h - ((t * fall + h1(i + 50) * h) % h);
          var wx = h1(i + 100) * BOX - t * 1.3 * blow, wz = h1(i + 200) * BOX;
          var x = e[0] - BOX / 2 + ((wx - e[0]) % BOX + BOX) % BOX + Math.sin(t * 1.3 + i) * 1.6, z = e[2] - BOX / 2 + ((wz - e[2]) % BOX + BOX) % BOX + Math.cos(t * 1.1 + i) * 1.6;
          var mx = x - x0;
          if (mx > 138 && mx < 244) continue;                         // (none over the tarn)
          var f = { p: [x, e[1] - 9 + y, z], r: Rg.rot(t * (1 + h1(i)) + i, t * 0.9 + i, Math.sin(t * 2 + i)), s: 1 };
          pen.part(f, 'box', [0, 0, 0], [0.62, 0.05, 0.44], C[i % 5]);
        }
      }
    };
  });

  // will-o'-the-wisps: they lead on, they wait, and they are not there
  kind('wisp', function (spec, ctx) {
    var s = spec.seed || 0, pos = spec.p.slice(), shy = 0;
    return {
      radius: 50, at: pos,
      update: function (dt, t) {
        var n = nearest(ctx, pos);
        shy = Rg.approach(shy, n.d < 7 ? 1 : 0, n.d < 7 ? 6 : 0.5, dt);
        pos[0] = spec.p[0] + Rg.wander(t * 0.5, s) * 9 + 14 * Math.sin(t * 0.11 + s);
        pos[1] = spec.p[1] + Rg.wander(t * 0.8, s + 20) * 1.6;
        pos[2] = spec.p[2] + Rg.wander(t * 0.45, s + 40) * 6;
      },
      draw: function (pen, t) {
        var k = 1 - shy;
        if (k < 0.04 || pen.away(pos) > 320) return;
        var c = ['#7dffc4', '#8fe8ff', '#b8ffb0'][s % 3];
        halo(pen, pos, 6.5 * k * (1 + 0.1 * Math.sin(t * 6 + s)), s % 3 === 1 ? 'haloc' : 'halog', 0.4);
        for (var q = 0; q < 5; q++) {
          var tt = t - q * 0.16, p = [spec.p[0] + Rg.wander(tt * 0.5, s) * 9 + 14 * Math.sin(tt * 0.11 + s), spec.p[1] + Rg.wander(tt * 0.8, s + 20) * 1.6 + q * 0.14, spec.p[2] + Rg.wander(tt * 0.45, s + 40) * 6];
          var w = (0.85 - q * 0.14) * k;
          pen.part(Rg.frame(p, t * 2 + q), 'box', [0, 0, 0], [w, w * 1.25, w], q ? c : '#f4fff8', { m: 'neon', a: 1 - q * 0.17 });
        }
      }
    };
  });

  // ------------------------------------------------------------ the departed
  var HATTED = ['tophat', 'bowler', bonnet, 'boater', 'peaked', helmet, 'beret', hood];
  /* Which way a head turns to follow whoever is nearest, eased. */
  function heed(store, i, ctx, p, yaw, reach, dt) {
    var n = nearest(ctx, p), want = 0;
    if (n.p && n.d < reach) want = clamp(turned(bearing(p, n.p.pos) - yaw), -1.25, 1.25);
    store[i] = Rg.approach(store[i] || 0, want, 4, dt);
    return n.d;
  }
  function seated(high) { return { sit: 'chair', seat: high === undefined ? 1.2 : high, la: -0.62, ra: -0.62, lx: 0.06, rx: 0.06 }; }
  /* A paper held open in front of somebody: what is in it is the point. */
  function reading(pen, q, dec, w, h, tilt) {
    var f = Rg.child(q.trunk, [0, 1.62, 1.55], tilt || -0.25, Math.PI, 0);
    pen.part(f, 'box', [0, 0, 0], [w || 2.5, h || 1.9, 0.06], '#f0e8d4', { dec: 'gt_' + (dec || 'paper'), dw: 1 });
  }
  var HOLDING = { aimL: [0.95, 1.35, 1.35], aimR: [-0.95, 1.35, 1.35], nod: 0.16 };

  // the waiting room: a hundred years, and very good about it
  kind('waiting', function (spec, ctx) {
    var pts = spec.pts, look = [], all = 0;
    return {
      radius: 3000,
      update: function (dt) {
        var near = false;
        for (var i = 0; i < pts.length; i++) if (heed(look, i, ctx, pts[i], pts[i][3], 13, dt) < 13) near = true;
        all = Rg.approach(all, near ? 1 : 0, 3, dt);
      },
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], k = p[4], d = pen.away(p);
          if (d > 130) continue;
          var f = Rg.frame([p[0], p[1] - 1.2, p[2]], p[3]), o = pose(seated(1.2), { hat: HATTED[k % 8], turn: look[i], t: t });
          if (k === 0) o = pose(o, HOLDING, { turn: 0 });
          if (k === 1) o = pose(o, { aimL: [0.5, 1.7, 1.25], nod: 0.35 * (1 - all), lx: 0.3 });            // a watch that stopped
          if (k === 2) o = pose(o, { nod: 0.55 * (1 - all) + Math.sin(t * 1.1) * 0.05, tilt: 0.25 * (1 - all) });
          if (k === 3) o = pose(o, { aimL: [0.5, 0.95, 1.5], aimR: [-0.5, 0.95, 1.5] });
          if (k === 4) o = pose(o, global.Mannequin.talk(t, 2, 1), { turn: look[i] });
          if (k === 5) o = pose(o, { aimL: [0.35 + Math.sin(t * 7) * 0.12, 1.2, 1.3], aimR: [-0.35 - Math.cos(t * 7) * 0.12, 1.25, 1.3], nod: 0.2 * (1 - all) });
          var q = ghost(pen, f, o, ['green', 'blue', 'green', 'gold', 'rose', 'blue', 'green'][k % 7], 0.66);
          if (!q) continue;
          if (k === 0) reading(pen, q, 'paper');
          if (k === 3) pen.part(q.trunk, 'box', [0, 0.72, 1.5], [1.9, 1.3, 0.9], '#8a4a3a', { dec: 'gt_label1' });
          if (k === 5) { pen.part(q.trunk, 'box', [0, 0.75 - 0.2, 1.4], [0.9, 1.2, 0.14], '#c42c46'); pen.part(Rg.child(q.trunk, [0.2, 1.3, 1.4], 0, 0, 0.9 + Math.sin(t * 7) * 0.2), 'box', [0, 0, 0], [0.06, 1.1, 0.06], '#f6ecd2'); }
          if (k === 1) pen.part(Rg.child(q.trunk, [0.5, 1.6, 1.5], -0.9, 0, 0), 'box', [0, 0, 0], [0.5, 0.5, 0.1], '#e8b23a', { m: 'metal' });
        }
      }
    };
  });

  // The Last Stop's passengers, minding the gap
  kind('commuters', function (spec, ctx) {
    var pts = spec.pts, look = [], word = 12;
    return {
      radius: 3000,
      update: function (dt) {
        for (var i = 0; i < pts.length; i++) heed(look, i, ctx, pts[i], pts[i][3], 10, dt);
        word -= dt;
        if (word < 0) { word = 26; var n = nearest(ctx, [spec.p[0], 12, spec.p[2]]); if (ears(ctx, [spec.p[0], 14, spec.p[2]]) < 60) play(ctx, 'mind', [spec.p[0], 16, spec.p[2]], 0.7); }
      },
      draw: function (pen, t) {
        if (above(pen)) return;
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], k = p[4], sit = k % 5 < 2;
          if (pen.away(p) > 150) continue;
          var f = Rg.frame([p[0], p[1] + (sit ? 0 : 0.25 + Math.sin(t * 1.2 + i) * 0.14), p[2]], p[3]);
          var o = sit ? pose(seated(1.2), { turn: look[i] }) : pose(global.Mannequin.idle(t, i), { turn: look[i] });
          o.hat = HATTED[(k * 3 + 1) % 8]; o.t = t;
          if (k === 1 || k === 7 || k === 5) o = pose(o, HOLDING, { turn: 0 });
          if (k === 3) o = pose(o, { ra: -1.9, rx: -0.3, nod: -0.2 });                       // shading their eyes up the line
          if (k === 8) o = pose(o, { hold: 'bag', la: -1.3, lx: 0.1 });
          if (k === 4) o = pose(o, global.Mannequin.wave(t, -1), { turn: look[i] });
          var q = ghost(pen, f, o, ['green', 'blue', 'rose', 'green', 'gold'][k % 5], 0.66);
          if (q && (k === 1 || k === 7 || k === 5)) reading(pen, q, k === 7 ? 'map' : 'paper');
          if (q && k === 2) pen.part(q.hand.l, 'box', [0, -1.0, 0.2], [0.7, 1.5, 2.2], '#6a4a9a', { dec: 'gt_label2' });
          if (q && k === 9) {                                     // an umbrella, for the drips
            pen.part(q.hand.r, 'box', [0, 1.6, 0], [0.12, 3.4, 0.12], '#2a2440');
            for (var s = 0; s < 4; s++) pen.part(Rg.child(q.hand.r, [0, 3.2, 0], 0, s * TAU / 4, 0), 'box', [0, -0.2, 0.95], [2.0, 0.12, 2.0], s % 2 ? '#3448a8' : '#f6ecd2', { rx: 0.3 });
          }
        }
      }
    };
  });

  // the inn: a table of three, a table of two and a mug that drinks itself
  kind('drinkers', function (spec, ctx) {
    var pts = spec.pts, look = [];
    return {
      radius: 3000,
      update: function (dt) { for (var i = 0; i < pts.length * 3; i++) { var p = pts[Math.floor(i / 3)], a = [0.4, 2.5, 4.6][i % 3] + p[3]; heed(look, i, ctx, p, Math.atan2(-Math.cos(a), -Math.sin(a)), 9, dt); } },
      draw: function (pen, t) {
        for (var i = 0; i < pts.length * 3; i++) {
          var p = pts[Math.floor(i / 3)], a = [0.4, 2.5, 4.6][i % 3] + p[3];
          if (pen.away(p) > 90) continue;
          var x = p[0] + Math.cos(a) * 3.1, z = p[2] + Math.sin(a) * 3.1, f = Rg.frame([x, p[1], z], Math.atan2(-Math.cos(a), -Math.sin(a)));
          if (i === 7) {                                         // (nobody at all)
            var u = (t * 0.16) % 1, up = u < 0.3 ? smooth(u / 0.1) * (1 - smooth((u - 0.2) / 0.1)) : 0;
            var g = Rg.child(f, [-0.3, 2.9 + up * 1.7, 1.2 - up * 0.5], -up * 0.9, 0, 0);
            pen.part(g, 'box', [0, 0, 0], [0.6, 0.8, 0.6], '#e8b23a', { m: 'metal' }); pen.part(g, 'box', [0, 0.44, 0], [0.66, 0.2, 0.66], '#fff6e0');
            continue;
          }
          var o = pose(seated(1.4), i % 3 === 1 ? global.Mannequin.talk(t, i, 1) : global.Mannequin.sip(t, i, -1), { hat: HATTED[(i * 5 + 1) % 8], hold: 'mug', turn: look[i], t: t });
          ghost(pen, f, o, ['green', 'blue', 'gold', 'rose'][i % 4], 0.66);
        }
      }
    };
  });

  kind('barkeep', function (spec, ctx) {
    var look = [], yaw = spec.a[0];
    return {
      radius: 20, update: function (dt) { heed(look, 0, ctx, spec.p, yaw, 14, dt); },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 90) return;
        var go = Math.sin(t * 0.21) * 4.6, rub = t * 5, f = Rg.frame([spec.p[0], spec.p[1] + 0.5, spec.p[2] + go], yaw);
        var q = ghost(pen, f, { aimL: [0.35, 1.25, 1.35], aimR: [-0.2 + Math.cos(rub) * 0.18, 1.35 + Math.sin(rub) * 0.18, 1.35], turn: look[0], hat: 'boater', kit: ['apron'], t: t }, 'green', 0.7);
        if (q) { pen.part(q.trunk, 'cyl', [0.3, 1.5, 1.55], [0.55, 0.9, 0.55], '#bfe8ff', { a: 0.55, m: 'glass' }); pen.part(q.trunk, 'box', [-0.15, 1.45, 1.6], [0.6, 0.5, 0.12], '#f6ecd2', { rz: rub }); }
      }
    };
  });

  // the dining car: the soup has been going round since 1926
  kind('diners', function (spec, ctx) {
    var pts = spec.pts, look = [];
    return {
      radius: 3000,
      update: function (dt) { for (var i = 0; i < pts.length * 2; i++) heed(look, i, ctx, pts[i >> 1], i % 2 ? -Math.PI / 2 : Math.PI / 2, 9, dt); },
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], d = pen.away(p);
          if (d > 120) continue;
          for (var s = -1; s <= 1; s += 2) {
            var x = p[0] + s * 2.9, f = Rg.frame([x, p[1], p[2]], -s * Math.PI / 2), n = i * 2 + (s > 0 ? 1 : 0);
            pen.part(f, 'box', [0, 1.0, -0.1], [1.5, 0.3, 1.5], '#a83a5a'); pen.part(f, 'box', [0, 2.2, -0.8], [1.5, 2.2, 0.25], '#a83a5a'); pen.part(f, 'box', [0, 0.45, -0.1], [0.5, 0.9, 0.5], '#33334c');
            ghost(pen, f, pose(seated(1.15), n % 3 === 0 ? global.Mannequin.sip(t, n, -1) : global.Mannequin.talk(t, n, n % 2 ? 1 : -1), { hat: HATTED[(n * 3) % 8], hold: n % 3 === 0 ? 'mug' : undefined, turn: look[n], t: t }), n % 2 ? 'gold' : 'green', 0.66);
          }
          var u = (t * 0.13 + i * 0.27) % 1, lift = u < 0.4 ? Math.sin(u / 0.4 * Math.PI) : 0, top = Rg.frame([p[0], p[1] + 1.8, p[2] - 0.5], 0);
          pen.part(top, 'box', [0, -0.1, 0], [1.9, 0.1, 1.5], '#e8ecff', { m: 'metal' });
          pen.part(top, 'box', [0, 0.1, 0], [0.9, 0.4, 0.8], '#ff7ad8', { m: 'neon' });
          pen.part(top, 'box', [0, 0.35 + lift * 2.2, 0], [1.5, 0.9, 1.3], '#dfe6ff', { m: 'metal', rz: lift * 0.3 }); pen.part(top, 'box', [0, 0.9 + lift * 2.2, 0], [0.3, 0.3, 0.3], '#e8b23a', { m: 'metal', rz: lift * 0.3 });
        }
      }
    };
  });

  // the Dead Letter Office: one clerk, one stamp: RETURN TO SENDER
  kind('clerk', function (spec, ctx) {
    var look = [], yaw = spec.a[0], last = 0;
    return {
      radius: 20,
      update: function (dt, t) { heed(look, 0, ctx, spec.p, yaw, 14, dt); var n = Math.floor(t / 1.6); if (n !== last) { last = n; if (ears(ctx, spec.p) < 26) play(ctx, 'snap', spec.p, 0.35); } },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 90) return;
        var u = (t / 1.6) % 1, up = u < 0.2 ? 1 - u / 0.2 : smooth((u - 0.35) / 0.5), f = Rg.frame([spec.p[0], spec.p[1] + 0.9, spec.p[2]], yaw);
        var q = ghost(pen, f, { aimR: [-0.5, 1.15 + up * 1.2, 1.5], aimL: [0.9, 1.1, 1.5], nod: 0.22, turn: look[0] * 0.8, hat: 'visor', kit: ['tie'], t: t }, 'green', 0.7);
        if (q) { var h = q.hand.r; pen.part(h, 'box', [0, -0.25, 0.1], [0.5, 0.4, 0.5], '#c42c46'); pen.part(h, 'box', [0, 0.15, 0.1], [0.25, 0.6, 0.25], '#6e4636'); pen.part(f, 'box', [0.2, 3.44, 1.9], [1.7, 0.08, 1.1], '#f6ecd2'); }
      }
    };
  });

  // letters that will not stay in their pigeonholes
  kind('letters', function (spec) {
    var r = spec.a[0];
    return {
      radius: 24,
      draw: function (pen, t) {
        if (pen.away(spec.p) > 110) return;
        for (var i = 0; i < 22; i++) {
          var u = t * 0.35 + i * TAU / 22 * 3, rr = r * (0.35 + 0.65 * h1(i)), y = spec.p[1] + Math.sin(t * 0.6 + i * 1.7) * 2.1 + (h1(i + 9) - 0.5) * 2.6;
          var f = { p: [spec.p[0] + Math.cos(u) * rr, y, spec.p[2] + Math.sin(u) * rr * 0.8], r: Rg.rot(Math.sin(t * 2 + i) * 0.5, -u, Math.sin(t * 1.4 + i * 2) * 0.6), s: 1 };
          pen.part(f, 'box', [0, 0, 0], [1.1, 0.05, 0.75], i % 5 ? '#f6ecd2' : '#ffb8d8');
          var flap = Math.sin(t * 9 + i * 2) * 0.5;
          if (i % 3 === 0) for (var s = -1; s <= 1; s += 2) pen.part(Rg.child(f, [s * 0.5, 0, 0], 0, 0, s * (0.3 + flap)), 'box', [s * 0.35, 0, 0], [0.7, 0.04, 0.6], '#fff8e4');
          pen.part(f, 'box', [0.3, 0.04, -0.16], [0.24, 0.03, 0.24], '#c42c46');
        }
      }
    };
  });

  // the market: whoever is behind the counter has had no customers since
  kind('traders', function (spec, ctx) {
    var pts = spec.pts, look = [];
    return {
      radius: 3000,
      update: function (dt) { for (var i = 0; i < pts.length; i++) heed(look, i, ctx, pts[i], pts[i][3], 20, dt); },
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], k = p[4], n = Math.abs(look[i] || 0) > 0.02;
          if (pen.away(p) > 170) continue;
          var f = Rg.frame([p[0], p[1] + 0.7 + Math.sin(t * 1.4 + i) * 0.15, p[2] - 1.0], p[3]);
          ghost(pen, f, pose(global.Mannequin.idle(t, i), n ? global.Mannequin.wave(t + i, -1) : global.Mannequin.talk(t, i, 1), { turn: look[i], hat: k ? 'tophat' : hood, kit: ['scarf'], t: t }), k ? 'rose' : 'green', 0.7);
          if (k) for (var q = 0; q < 3; q++) {                // shrouds, on a rail, trying themselves on
            var g = Rg.child(Rg.frame([p[0] - 3 + q * 2.6, p[1] + 6.6, p[2] + 0.2], p[3]), [0, 0, 0], Math.sin(t * 1.5 + q) * 0.14, Math.sin(t * 0.7 + q) * 0.3, 0);
            pen.part(g, 'box', [0, -1.5, 0], [1.6, 3.0, 0.3], ['#e6e8ff', '#c8f4e0', '#f4dcff'][q], { a: 0.8 });
            pen.part(g, 'box', [0, 0.3, 0], [0.9, 0.9, 0.5], ['#e6e8ff', '#c8f4e0', '#f4dcff'][q], { a: 0.8 });
            for (var s = -1; s <= 1; s += 2) pen.part(g, 'box', [s * 0.2, 0.34, 0.27], [0.18, 0.28, 0.04], '#1a1630');
          }
        }
      }
    };
  });

  // evensong: four of them either side of the altar, and somebody's conducting
  kind('choir', function (spec, ctx) {
    var yaw = spec.a[0], sing = 5, on = 0;
    return {
      radius: 30,
      update: function (dt) {
        sing -= dt; on = Math.max(0, on - dt);
        if (sing < 0) { sing = 14; if (ears(ctx, spec.p) < 46) { on = 4.6; play(ctx, 'choir', spec.p, 0.8); } }
      },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 120) return;
        var f = Rg.frame(spec.p, yaw), i, g;
        for (i = 0; i < 4; i++) {
          var x = [-5.0, -3.6, 3.6, 5.0][i], up = on > 0 ? 0.3 + 0.2 * Math.sin(t * 2.6 + i) : 0.1;
          g = Rg.child(f, [x, up, i % 3 ? 0.7 : -0.8], 0, -x * 0.06, 0);
          var q = ghost(pen, g, { aimL: [0.5, 1.1, 1.3], aimR: [-0.5, 1.1, 1.3], nod: on > 0 ? -0.25 : 0.1, sway: Math.sin(t * 1.3 + i) * 0.05, hat: hood, t: t }, 'gold', 0.72);
          if (q) { pen.part(Rg.child(q.trunk, [0, 1.2, 1.5], -0.9, 0, 0), 'box', [0, 0, 0], [1.3, 1.0, 0.1], '#c42c46'); pen.part(g, 'box', [0, 1.9, 0], [2.0, 2.6, 1.5], '#fff0c8', { a: 0.30, m: 'neon' }); }
        }
        g = Rg.child(f, [0, 0.2, 5.4], 0, Math.PI, 0);
        var b = on > 0 ? Math.sin(t * 5.2) : Math.sin(t * 0.8) * 0.2;
        ghost(pen, g, { la: -1.5 - b * 0.5, ra: -1.5 + b * 0.5, lx: 0.4 + b * 0.2, rx: 0.4 - b * 0.2, hat: 'tophat', t: t }, 'green', 0.7);
      }
    };
  });

  // the ticket window: one clerk, in two pieces
  kind('headless', function (spec, ctx) {
    var look = [], yaw = spec.a[0];
    return {
      radius: 20, update: function (dt) { heed(look, 0, ctx, spec.p, yaw, 16, dt); },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 110) return;
        var f = Rg.frame([spec.p[0], spec.p[1] + 1.9, spec.p[2] + 0.2], yaw), P = Rg.Pen.prototype.part, sp = spirit(pen, spec.p[1] + 1.9, 'green', 0.72), inner = sp.part;
        sp.part = function (g, k, off, size, c, o) { if (k === 'rhead' || (size[1] < 0.35 && size[0] < 0.9)) return; inner.call(sp, g, k, off, size, c, o); };
        person(sp, f, { aimL: [1.0, 0.9, 1.5], aimR: [-0.6, 0.95 + Math.sin(t * 2.2) * 0.12, 1.6], kit: ['tie', 'vest'], t: t });
        var h = Rg.frame([spec.p[0] - 1.7, spec.p[1] + 5.5 + Math.abs(Math.sin(t * 3)) * 0.05, spec.p[2] - 2.2], yaw + (look[0] || 0)), g = spirit(pen, spec.p[1] + 2.5, 'green', 0.9);
        g.part(h, 'rhead', [0, 0, 0], [1.46, 1.28, 1.40], '#e8d9b8');
        var M = global.Mannequin, top = Rg.child(h, [0, 0.64, 0], 0.08, 0, 0.12);
        if (M && M.HATS && M.HATS.peaked) M.HATS.peaked(g, top, { t: t });
      }
    };
  });

  // the toll keeper, counting; the signalman, writing it down again
  kind('keeper', function (spec, ctx) {
    var look = [], yaw = spec.a[0];
    return {
      radius: 20, update: function (dt) { heed(look, 0, ctx, spec.p, yaw, 14, dt); },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 100) return;
        var u = (t * 0.5) % 1, k = smooth(u), f = Rg.frame([spec.p[0], spec.p[1] + 0.8, spec.p[2]], yaw);
        var q = ghost(pen, f, { aimR: [-0.9 + k * 1.5, 1.0 + Math.sin(k * Math.PI) * 0.8, 1.5], aimL: [0.9, 1.0, 1.4], nod: 0.2, turn: look[0], hat: 'tophat', kit: ['neckerchief'], t: t }, 'gold', 0.72);
        if (q) pen.part(q.hand.r, 'cyl', [0, -0.1, 0.2], [0.5, 0.1, 0.5], '#ffd86a', { m: 'metal' });
      }
    };
  });
  kind('signalman', function (spec, ctx) {
    var look = [], yaw = spec.a[0];
    return {
      radius: 20, update: function (dt) { heed(look, 0, ctx, spec.p, yaw, 14, dt); },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 200) return;
        var busy = haunted(spec.p[0], t) > 0.5, f = Rg.frame([spec.p[0] - 1.6, spec.p[1] + 0.3, spec.p[2] - 0.9], yaw);
        var o = busy ? pose(global.Mannequin.wave(t * 1.4, -1), { la: -0.3 }) : { aimR: [-0.35 + Math.sin(t * 8) * 0.10, 1.05, 1.5], aimL: [0.8, 1.0, 1.4], nod: 0.34, turn: look[0] };
        var q = ghost(pen, f, pose(o, { hat: 'peaked', hatColour: '#3448a8', kit: ['vest'], t: t }), 'blue', 0.74);
        if (!q) return;
        if (busy) { lantern('#ff4a3a')(pen, q.hand.r); halo(pen, Rg.point(q.hand.r, [0, -0.9, 0.2]), 5, 'halo', 0.5); } else pen.part(q.hand.r, 'box', [0, 0.2, 0.25], [0.08, 0.9, 0.08], '#ffffff', { rx: 0.5 });
      }
    };
  });

  // the abbey's nave: candles that hold themselves up, and the brothers going round
  kind('floaters', function (spec) {
    var pts = spec.pts;
    return {
      radius: 3000,
      draw: function (pen, t) {
        if (below(pen)) return;
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], d = pen.away(p), q;
          if (d > 200) continue;
          var k = haunted(p[0], t);
          for (q = 0; q < 5; q++) {
            var x = p[0] + (q - 2) * 2.5 + Math.sin(t * 0.4 + q * 2 + i) * 0.7, y = p[1] + Math.sin(t * 0.9 + q * 1.7 + i) * 0.9 + (q % 2) * 1.6, z = p[2] + ((q * 7 + i * 3) % 5 - 2) * 3.6;
            var f = Rg.frame([x, y, z], q);
            pen.part(f, 'box', [0, 0, 0], [0.3, 1.1, 0.3], '#f6ecd2');
            pen.part(f, 'box', [0, 0.78 + Math.sin(t * 10 + q + i) * 0.04, 0], [0.18, 0.46, 0.18], k > 0.5 ? COLD : WARM, { m: 'neon' });
            if (d < 110) halo(pen, [x, y + 0.8, z], 3.4, k > 0.5 ? 'haloc' : 'halo', 0.4);
          }
          // a hooded brother, on his rounds of this stretch of it
          var u = (t * 0.045 + i * 0.25) % 1, side = u < 0.5 ? 1 : -1, v = (u < 0.5 ? u : u - 0.5) * 2, mx = p[0] + (v - 0.5) * 11 * side, mz = p[2] + side * 7.6;
          var near = Math.min(v, 1 - v) * 6, a = clamp(near, 0, 1) * 0.72;
          if (a < 0.05) continue;
          var g = Rg.frame([mx, p[1] - 9 + 0.5 + Math.sin(t * 1.3 + i) * 0.2, mz], side * Math.PI / 2);
          var w = ghost(pen, g, { aimL: [0.3, 1.5, 1.35], aimR: [-0.3, 1.5, 1.35], nod: 0.28, hat: hood, t: t }, 'blue', a);
          pen.part(g, 'box', [0, 2.0, -0.05], [2.3, 3.2, 1.7], '#5a78d8', { a: a * 0.5, m: 'neon' });
          if (w) { pen.part(w.trunk, 'box', [0, 2.1, 1.5], [0.24, 1.0, 0.24], '#f6ecd2'); pen.part(w.trunk, 'box', [0, 2.8, 1.5], [0.16, 0.4, 0.16], k > 0.5 ? COLD : WARM, { m: 'neon' }); halo(pen, Rg.point(w.trunk, [0, 2.8, 1.5]), 3.6, k > 0.5 ? 'haloc' : 'halo', 0.4); }
        }
      }
    };
  });

  // the ghosts' ball: one night only, and it is always that night
  kind('ball', function (spec, ctx) {
    var r = spec.a[0], tune = 2;
    return {
      radius: 40,
      update: function (dt) { tune -= dt; if (tune < 0) { tune = 6.6; if (ears(ctx, spec.p) < 90) play(ctx, 'waltz', spec.p, 0.75); } },
      draw: function (pen, t) {
        if (below(pen)) return;
        var d = pen.away(spec.p);
        if (d > 300) return;
        for (var i = 0; i < 6; i++) {
          var a = t * 0.34 + i * TAU / 6, rr = r * (0.56 + 0.22 * Math.sin(t * 0.5 + i * 2.1)), turn = t * 1.5 + i, lift = 0.35 + Math.abs(Math.sin(t * 2.6 + i)) * 0.28;
          var c = Rg.frame([spec.p[0] + Math.cos(a) * rr, spec.p[1] + lift, spec.p[2] + Math.sin(a) * rr], turn);
          var tone = ['green', 'rose', 'blue', 'gold', 'green', 'blue'][i];
          var A = Rg.child(c, [0, 0, -0.95], 0, 0, 0), B = Rg.child(c, [0, 0, 0.95], 0, Math.PI, 0), step = Math.sin(t * 5.2 + i) * 0.3;
          ghost(pen, A, { aimL: [1.4, 1.9, 1.0], aimR: [-0.7, 1.3, 1.5], ll: step, rl: -step, hat: i % 2 ? 'tophat' : 'bowler', t: t }, tone, 0.66);
          ghost(pen, B, { aimR: [-1.4, 1.9, 1.0], aimL: [0.7, 1.7, 1.4], ll: -step, rl: step, hat: bonnet, t: t }, tone, 0.66);
          // the skirt, flung out as they turn
          for (var q = 0; q < 3; q++) pen.part(B, 'box', [0, 1.5 - q * 0.5, 0], [2.0 + q * 0.7, 0.62, 1.7 + q * 0.7], tint(['#e8d8ff', '#c8b0f0', '#a890e0'][q], tone), { a: 0.46, m: 'neon', ry: t * 0.6 + q * 0.3 });
        }
      }
    };
  });
  kind('band', function (spec) {
    return {
      radius: 30,
      draw: function (pen, t) {
        if (below(pen)) return;
        if (pen.away(spec.p) > 240) return;
        var f = Rg.frame(spec.p, spec.a[0]), bow = Math.sin(t * 4.2), q, g;
        // the fiddle
        g = Rg.child(f, [-3.4, 0, 0.6], 0, 0.3, 0);
        q = ghost(pen, g, { aimL: [0.9, 2.2, 1.3], aimR: [-0.6 + bow * 0.5, 1.9, 1.3], tilt: 0.3, hat: 'tophat', sway: bow * 0.05, t: t }, 'gold', 0.72);
        if (q) { var v = Rg.child(q.trunk, [0.6, 2.3, 0.9], 0, 0, 0.5); pen.part(v, 'box', [0, 0, 0], [1.3, 0.24, 0.7], '#a8542a'); pen.part(v, 'box', [1.1, 0, 0], [1.2, 0.14, 0.2], '#4a2a24'); pen.part(Rg.child(q.trunk, [-0.1 + bow * 0.5, 2.42, 1.0], 0, 1.2, 0.1), 'box', [0, 0, 0], [2.4, 0.07, 0.07], '#f6ecd2'); }
        // the cello
        g = Rg.child(f, [3.4, 0, 0.6], 0, -0.3, 0);
        pen.part(g, 'box', [0, 0.6, -0.5], [1.6, 1.2, 1.4], '#6e4636');
        q = ghost(pen, g, pose(seated(1.2), { aimL: [0.5, 2.3, 1.2], aimR: [-0.9 + bow * 0.4, 0.8, 1.6], nod: 0.2, hat: bonnet, t: t }), 'rose', 0.72);
        pen.part(g, 'box', [0, 2.0, 1.5], [1.7, 2.4, 0.5], '#b8623a', { rx: -0.18 }); pen.part(g, 'box', [0, 4.1, 1.15], [0.3, 2.2, 0.3], '#4a2a24', { rx: -0.18 });
        pen.part(g, 'box', [-0.4 + bow * 0.5, 1.9, 1.95], [2.6, 0.08, 0.08], '#f6ecd2', { rz: 0.1 });
        // the squeezebox
        g = Rg.child(f, [0, 0, -1.4], 0, 0, 0);
        var sq = 0.9 + 0.4 * Math.sin(t * 2.1);
        q = ghost(pen, g, { aimL: [sq, 1.3, 1.2], aimR: [-sq, 1.3, 1.2], sway: Math.sin(t * 2.1) * 0.07, hat: 'bowler', t: t }, 'green', 0.72);
        if (q) for (var b = 0; b < 7; b++) pen.part(q.trunk, 'box', [(b - 3) / 3 * (sq - 0.2), 1.35, 1.3], [0.2 + sq * 0.08, b === 0 || b === 6 ? 1.5 : 1.2, 0.9], b === 0 || b === 6 ? '#c42c46' : (b % 2 ? '#2a2440' : '#f6ecd2'));
        // and the biggest horn in the wood, grown where it stands
        var h = Rg.child(f, [5.6, 0, -1.6], 0, -0.5, 0);
        for (b = 0; b < 6; b++) pen.part(h, 'box', [0, 3.0 + b * 0.55, 0.2 + b * 0.55], [0.7 + b * 0.5 * (1 + 0.06 * Math.sin(t * 4.2)), 0.7 + b * 0.5, 0.7], b % 2 ? '#ffc83a' : '#e8a02a', { m: 'metal', rx: -0.7 });
        pen.part(h, 'box', [0, 1.4, 0], [0.6, 3.0, 0.6], '#e8b23a', { m: 'metal' });
      }
    };
  });

  // lost property: whoever finds them.  They all look round together.
  kind('heads', function (spec, ctx) {
    var pts = spec.pts, look = [], mid = [0, 0, 0], wake = 0;
    pts.forEach(function (p) { mid[0] += p[0] / pts.length; mid[1] += p[1] / pts.length; mid[2] += p[2] / pts.length; });
    return {
      radius: 60, at: mid,
      update: function (dt, t) {
        var n = nearest(ctx, mid), on = n.d < 24;
        wake = Rg.approach(wake, on ? 1 : 0, 2, dt);
        for (var i = 0; i < pts.length; i++) {
          var rest = Math.sin(t * 0.17 + i * 1.9) * 0.4, home = pts[i][2] < mid[2] ? 0 : Math.PI;
          var want = on && n.p ? bearing(pts[i], n.p.pos) : home + rest;
          look[i] = look[i] === undefined ? want : Rg.approachAngle(look[i], want, on ? 3 + (i % 4) : 1, dt);
        }
      },
      draw: function (pen, t) {
        if (pen.away(mid) > 75) return;
        var M = global.Mannequin;
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], f = Rg.frame([p[0], p[1] + 0.16, p[2]], look[i] || 0, 0.92);
          pen.part(f, 'rhead', [0, 0.64, 0], [1.46, 1.28, 1.40], '#e8d9b8');
          pen.part(f, 'rbox', [0, -0.04, 0], [0.7, 0.24, 0.66], '#e8d9b8');
          var hat = HATTED[p[3] % 8], top = Rg.child(f, [0, 1.28 + wake * 0.1 * Math.max(0, Math.sin(t * 5 + i)), 0], 0, 0, 0);
          if (typeof hat === 'function') hat(pen, top, { t: t }); else if (M && M.HATS && M.HATS[hat]) M.HATS[hat](pen, top, { t: t, hatColour: ['#6a4ab0', '#c42c46', undefined, '#2f7a6a'][i % 4] });
        }
      }
    };
  });

  // the old stone boxes on the platform: someone is always just getting up
  kind('lids', function (spec) {
    var pts = spec.pts;
    return {
      radius: 3000,
      draw: function (pen, t) {
        if (above(pen)) return;
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i];
          if (pen.away(p) > 120) continue;
          var f = Rg.frame(p, p[3]), u = (t * 0.10 + i * 0.27) % 1, up = u < 0.45 ? smooth(Math.sin(u / 0.45 * Math.PI) * 1.4) : 0;
          pen.part(f, 'box', [0, 0.02, 1.2], [7.0, 0.14, 1.4], '#7dffc4', { m: 'neon', a: 0.8 });
          if (up < 0.02) continue;
          var h = Rg.child(f, [-2.2, -1.9 + up * 1.9, 1.7], 0.15, 0, Math.sin(t * 6) * 0.25 * up);
          pen.part(h, 'box', [0, 0.8, 0], [0.7, 2.0, 0.6], '#c8f4e0', { m: 'neon', a: 0.85 });
          for (var k = -1; k <= 1; k++) pen.part(h, 'box', [k * 0.24, 2.1, 0], [0.18, 0.7, 0.2], '#c8f4e0', { m: 'neon', a: 0.85, rz: -k * 0.2 });
          pen.part(h, 'box', [0.46, 1.6, 0], [0.5, 0.18, 0.2], '#c8f4e0', { m: 'neon', a: 0.85, rz: 0.5 });
        }
      }
    };
  });

  // out on the tarn, somebody is still waiting for a train that went in it
  kind('patient', function (spec, ctx) {
    var look = [], yaw = spec.a[0], down = 0;
    return {
      radius: 20, update: function (dt) { down = Rg.approach(down, heed(look, 0, ctx, spec.p, yaw, 13, dt) < 13 ? 1 : 0, 4, dt); },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 190) return;
        var f = Rg.frame(spec.p, yaw);
        var q = ghost(pen, f, pose(seated(1.2), { aimL: [0.95, 1.35 - down * 0.5, 1.35], aimR: [-0.95, 1.35 - down * 0.5, 1.35], nod: 0.16 * (1 - down), turn: (look[0] || 0) * down, hat: 'bowler', t: t }), 'green', 0.74);
        if (q) pen.part(Rg.child(q.trunk, [0, 1.62 - down * 0.85, 1.6], -0.25 - down * 0.9, Math.PI, 0), 'box', [0, 0, 0], [2.6, 2.0, 0.06], '#f0e8d4', { dec: 'gt_paper', dw: 1 });
      }
    };
  });

  // ----------------------------------------------------- beasts (boxes only)
  // bats: a round of them over a tower, all of them going the same way, nearly
  kind('bats', function (spec, ctx) {
    var R0 = spec.a[0], call = 4 + h1(spec.p[0]) * 9;
    return {
      radius: R0 + 20, blocks: true,
      update: function (dt) { call -= dt; if (call < 0) { call = 9 + h1(Math.floor(clock())) * 8; if (ears(ctx, spec.p) < 70) play(ctx, 'bats', spec.p, 0.7); } },
      draw: function (pen, t) {
        var d = pen.away(spec.p);
        if (d > 460) return;
        var wild = haunted(spec.p[0], t);
        for (var i = 0; i < 8; i++) {
          var sp = (0.5 + 0.18 * h1(i)) * (1 + wild), a = t * sp + i * TAU / 8 + Math.sin(t * 0.7 + i) * 0.5, r = R0 * (0.62 + 0.38 * Math.sin(t * 0.43 + i * 1.9));
          var f = { p: [spec.p[0] + Math.cos(a) * r, spec.p[1] + Math.sin(t * 1.1 + i * 2.3) * 4 + h1(i + 5) * 6, spec.p[2] + Math.sin(a) * r], r: Rg.rot(0, -a, Math.sin(t * 2 + i) * 0.2), s: 1.15 };
          var flap = Math.sin(t * 13 + i * 1.7);
          if (d > 130) {
            pen.part(f, 'box', [0, 0.1, 0.2], [0.7, 0.8, 1.6], '#3a2a5a');
            for (var q = -1; q <= 1; q += 2) pen.part(Rg.child(f, [q * 0.35, 0.1, 0], 0, 0, q * flap * 0.8), 'box', [q * 1.2, 0, 0], [2.4, 0.1, 1.1], '#5a4088');
            continue;
          }
          pen.part(f, 'box', [0, 0, 0], [0.7, 0.7, 1.1], '#3a2a5a');
          pen.part(f, 'box', [0, 0.35, 0.7], [0.6, 0.6, 0.6], '#4a3670');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 0.2, 0.8, 0.7], [0.2, 0.4, 0.14], '#4a3670');
            pen.part(f, 'box', [s * 0.15, 0.42, 1.02], [0.14, 0.14, 0.05], '#ffd86a', { m: 'neon' });
            var w = Rg.child(f, [s * 0.35, 0.1, 0], 0, 0, s * flap * 0.7);
            pen.part(w, 'box', [s * 0.75, 0, 0], [1.5, 0.08, 1.2], '#5a4088');
            var w2 = Rg.child(w, [s * 1.5, 0, 0], 0, 0, s * flap * 0.5 - s * 0.2);
            pen.part(w2, 'box', [s * 0.6, 0, -0.1], [1.2, 0.07, 0.9], '#6a4c9c');
          }
        }
      }
    };
  });

  // ravens: they know something
  kind('raven', function (spec, ctx) {
    var home = spec.p, face = spec.a[0], up = 0, scared = 0, pos = home.slice(), yaw = face, caw = 5 + h1(home[0]) * 20;
    return {
      radius: 30, at: pos, blocks: true,
      update: function (dt, t) {
        var n = nearest(ctx, home);
        if (n.d < 9) scared = 4.5;
        scared = Math.max(0, scared - dt);
        var want = scared > 0 ? 1 : 0;
        up = Rg.approach(up, want, want ? 1.8 : 0.8, dt);
        var a = t * 1.5 + home[0], R = 9 * up;
        var x = home[0] + Math.cos(a) * R, y = home[1] + up * 9 + Math.sin(t * 2) * up, z = home[2] + Math.sin(a) * R;
        if (up > 0.03) yaw = Math.atan2(x - pos[0], z - pos[2] || 1e-6); else yaw = Rg.approachAngle(yaw, face + Math.round(Math.sin(t * 0.3 + home[2])) * 0.8, 4, dt);
        pos[0] = x; pos[1] = y; pos[2] = z;
        caw -= dt;
        if (caw < 0) { caw = 16 + h1(t) * 22; if (ears(ctx, pos) < 60) play(ctx, 'caw', pos, 0.7); }
      },
      draw: function (pen, t) {
        if (pen.away(pos) > 260) return;
        var f = Rg.frame(pos, yaw, 1.25), fly = up > 0.05, peck = !fly && Math.sin(t * 0.9 + home[0]) > 0.86 ? 0.7 : 0, flap = fly ? Math.sin(t * 11) : 0;
        pen.part(f, 'box', [0, 0.95, 0], [0.8, 0.8, 1.5], '#1c1a3a', { rx: fly ? 0 : 0.35 });
        pen.part(f, 'box', [0, 0.6, -1.0], [0.6, 0.16, 0.9], '#14122c', { rx: 0.3 });
        var h = Rg.child(f, [0, 1.5, 0.75], peck, Math.sin(t * 1.1 + home[2]) * 0.6, 0);
        pen.part(h, 'box', [0, 0.1, 0.05], [0.62, 0.62, 0.66], '#26244c');
        pen.part(h, 'box', [0, 0.02, 0.62], [0.2, 0.22, 0.7], '#4a4a6a');
        for (var s = -1; s <= 1; s += 2) {
          pen.part(h, 'box', [s * 0.32, 0.18, 0.18], [0.04, 0.16, 0.16], '#8fe8ff', { m: 'neon' });
          if (fly) pen.part(Rg.child(f, [s * 0.4, 1.2, 0], 0, 0, s * flap * 0.8), 'box', [s * 1.0, 0, 0], [2.0, 0.1, 1.1], '#1c1a3a');
          else { pen.part(f, 'box', [s * 0.44, 0.95, -0.15], [0.14, 0.7, 1.4], '#14122c', { rx: 0.35 }); pen.part(f, 'box', [s * 0.2, 0.25, 0.1], [0.1, 0.5, 0.1], '#4a4a6a'); pen.part(f, 'box', [s * 0.2, 0.04, 0.22], [0.26, 0.08, 0.4], '#4a4a6a'); }
        }
      }
    };
  });

  // an owl, which can look all the way round, and does
  kind('owl', function (spec, ctx) {
    var turn = 0, hoot = 8, blink = 0;
    return {
      radius: 20, blocks: true,
      update: function (dt, t) {
        var n = nearest(ctx, spec.p), want = n.p && n.d < 60 ? bearing(spec.p, n.p.pos) - spec.a[0] : Math.sin(t * 0.3) * 2.6;
        turn = Rg.approach(turn, want, 2.2, dt);
        hoot -= dt;
        if (hoot < 0) { hoot = 15 + h1(t) * 15; if (ears(ctx, spec.p) < 90) play(ctx, 'owl', spec.p, 0.8); }
      },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 200) return;
        var f = Rg.frame(spec.p, spec.a[0], 1.2), shut = (t * 0.27) % 1 > 0.94;
        pen.part(f, 'box', [0, 1.0, 0], [1.3, 1.9, 1.2], '#a8845a');
        pen.part(f, 'box', [0, 0.95, 0.5], [0.95, 1.5, 0.3], '#f0dcb4');
        for (var k = 0; k < 6; k++) pen.part(f, 'box', [((k % 3) - 1) * 0.28, 1.4 - Math.floor(k / 3) * 0.5, 0.67], [0.14, 0.2, 0.04], '#8a643a');
        for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.72, 1.0, -0.05], [0.18, 1.5, 1.0], '#7a5a3a'); pen.part(f, 'box', [s * 0.3, 0.06, 0.4], [0.34, 0.14, 0.5], '#ffae3a'); }
        var h = Rg.child(f, [0, 2.0, 0], 0, turn, 0.14 * Math.sin(t * 0.7));
        pen.part(h, 'box', [0, 0.5, 0], [1.5, 1.1, 1.2], '#a8845a');
        for (s = -1; s <= 1; s += 2) {
          pen.part(h, 'box', [s * 0.36, 0.52, 0.6], [0.62, 0.62, 0.1], '#f0dcb4');
          pen.part(h, 'box', [s * 0.36, 0.52, 0.67], [0.42, shut ? 0.06 : 0.42, 0.06], shut ? '#7a5a3a' : '#ffc83a', shut ? null : { m: 'neon' });
          if (!shut) pen.part(h, 'box', [s * 0.36, 0.52, 0.72], [0.18, 0.18, 0.04], '#1a1630');
          pen.part(h, 'box', [s * 0.55, 1.15, 0.1], [0.3, 0.5, 0.3], '#7a5a3a', { rz: -s * 0.3 });
        }
        pen.part(h, 'box', [0, 0.28, 0.72], [0.2, 0.3, 0.24], '#ffae3a');
      }
    };
  });

  // the inn's cat: along the wall, and back, by way of wherever it likes
  kind('cat', function (spec, ctx) {
    var a = spec.p, b = spec.walk_p || a, pos = a.slice(), yaw = 0, mew = 12;
    function at(t) {
      var T = 46, u = (t % T) / T, go = u < 0.38 ? u / 0.38 : (u < 0.5 ? 1 : (u < 0.88 ? 1 - (u - 0.5) / 0.38 : 0));
      return { k: go, walking: u < 0.38 || (u > 0.5 && u < 0.88), back: u >= 0.5 };
    }
    return {
      radius: 40, at: pos, blocks: true,
      update: function (dt, t) {
        var s = at(t); for (var i = 0; i < 3; i++) pos[i] = lerp(a[i], b[i], s.k);
        yaw = Rg.approachAngle(yaw, bearing(a, b) + (s.back ? Math.PI : 0) + (s.walking ? 0 : 1.2), 3, dt);
        mew -= dt; if (mew < 0) { mew = 20 + h1(t) * 18; if (ears(ctx, pos) < 30) play(ctx, 'cat', pos, 0.7); }
      },
      draw: function (pen, t) {
        if (pen.away(pos) > 150) return;
        var s = at(t), f = Rg.frame(pos, yaw, 0.95), w = s.walking ? t * 7 : 0, c = '#1e1a34', i;
        var sit = s.walking ? 0 : 1, body = Rg.child(f, [0, 1.15, 0], sit * -0.55, 0, 0);
        pen.part(body, 'box', [0, 0, 0], [0.8, 0.8, 1.9], c); pen.part(body, 'box', [0, -0.1, 0.5], [0.5, 0.64, 0.95], '#2c2648');
        for (i = 0; i < 4; i++) {
          var lx = i % 2 ? 0.26 : -0.26, lz = i < 2 ? 0.7 : -0.7, sw = s.walking ? Math.sin(w + (i === 0 || i === 3 ? 0 : Math.PI)) * 0.5 : 0;
          var l = Rg.child(f, [lx, sit && lz < 0 ? 0.5 : 0.85, lz - (sit ? 0.1 : 0)], sw, 0, 0); pen.part(l, 'box', [0, -0.4, 0], [0.24, sit && lz < 0 ? 0.36 : 0.9, 0.26], c);
        }
        var h = Rg.child(f, [0, 1.75 + sit * 0.5, 1.15 - sit * 0.3], 0.05, Math.sin(t * 0.8) * 0.5, 0);
        pen.part(h, 'box', [0, 0, 0], [0.86, 0.76, 0.7], c); pen.part(h, 'box', [0, -0.14, 0.4], [0.4, 0.3, 0.2], '#2c2648');
        for (i = -1; i <= 1; i += 2) { pen.part(h, 'box', [i * 0.28, 0.5, 0], [0.24, 0.36, 0.16], c, { rz: -i * 0.15 }); pen.part(h, 'box', [i * 0.2, 0.08, 0.36], [0.18, (t * 0.31) % 1 > 0.95 ? 0.03 : 0.16, 0.04], '#8aff5a', { m: 'neon' }); }
        var tail = Rg.child(f, [0, 1.35 - sit * 0.6, -0.95], 0, 0, 0);
        for (i = 0; i < 5; i++) { pen.part(tail, 'box', [0, 0.2, 0], [0.2, 0.5, 0.2], c); tail = Rg.child(tail, [0, 0.42, -0.04], -0.18 + 0.1 * Math.sin(t * 2), 0, Math.sin(t * 2.2 - i * 0.7) * 0.34); }
      }
    };
  });

  // spiders, on their own ropes, letting themselves down to have a look
  kind('spider', function (spec, ctx) {
    var out = 0.3;
    return {
      radius: 20, blocks: true,
      update: function (dt, t) { var n = nearest(ctx, [spec.p[0], spec.p[1] - spec.drop, spec.p[2]]); out = Rg.approach(out, n.d < 7 ? 0.08 : 0.55 + 0.4 * Math.sin(t * 0.33 + spec.p[0]), n.d < 7 ? 5 : 0.9, dt); },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 90) return;
        var y = spec.p[1] - spec.drop * out, f = Rg.child(Rg.frame([spec.p[0], y, spec.p[2]], t * 0.5), [0, 0, 0], 0, 0, Math.sin(t * 1.3) * 0.1);
        pen.part(Rg.frame([spec.p[0], (spec.p[1] + y) / 2, spec.p[2]], 0), 'box', [0, 0.3, 0], [0.05, spec.p[1] - y, 0.05], '#dfe6ff', { a: 0.6 });
        pen.part(f, 'box', [0, 0, -0.35], [1.0, 0.9, 1.0], '#3a2a5a'); pen.part(f, 'box', [0, 0.04, -0.35], [0.4, 0.94, 0.4], '#ff7ad8', { m: 'neon' });
        pen.part(f, 'box', [0, -0.05, 0.4], [0.64, 0.56, 0.56], '#4a3670');
        for (var s = -1; s <= 1; s += 2) {
          pen.part(f, 'box', [s * 0.16, 0.06, 0.7], [0.14, 0.14, 0.05], '#ffd86a', { m: 'neon' }); pen.part(f, 'box', [s * 0.07, 0.22, 0.7], [0.08, 0.08, 0.05], '#ffd86a', { m: 'neon' });
          for (var k = 0; k < 4; k++) {
            var l = Rg.child(f, [s * 0.34, 0, 0.35 - k * 0.24], 0, s * (k - 1.5) * 0.32, s * (0.55 + 0.14 * Math.sin(t * 5 + k * 1.7 + s)));
            pen.part(l, 'box', [s * 0.45, 0, 0], [0.9, 0.11, 0.11], '#3a2a5a');
            pen.part(Rg.child(l, [s * 0.9, 0, 0], 0, 0, -s * 1.5), 'box', [s * 0.4, 0, 0], [0.8, 0.09, 0.09], '#3a2a5a');
          }
        }
      }
    };
  });

  // the green's ducks: they have been dead for years and have not been told
  kind('ducks', function (spec, ctx) {
    var R0 = spec.a[0], quack = 7;
    return {
      radius: 20, blocks: true,
      update: function (dt) { quack -= dt; if (quack < 0) { quack = 11 + h1(clock()) * 9; if (ears(ctx, spec.p) < 34) play(ctx, 'quack', spec.p, 0.6); } },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 190) return;
        for (var i = 0; i < 5; i++) {
          var lag = t * 0.28 - i * 0.34, x = Math.cos(lag) * R0 * 1.05, z = Math.sin(lag) * R0 * 0.62, s = i ? 0.62 : 1.0;
          var f = Rg.frame([spec.p[0] + x, spec.p[1] + 0.05 + Math.sin(t * 2 + i) * 0.04, spec.p[2] + z], Math.atan2(-Math.sin(lag) * 1.05, Math.cos(lag) * 0.62), s), c = '#c8ffe8', g = { m: 'neon', a: 0.72 };
          pen.part(f, 'box', [0, 0.4, 0], [1.0, 0.8, 1.7], c, g); pen.part(f, 'box', [0, 0.75, -0.95], [0.6, 0.4, 0.5], c, g);
          for (var k = -1; k <= 1; k += 2) pen.part(f, 'box', [k * 0.55, 0.5, -0.05], [0.14, 0.5, 1.1], '#8fe8d0', g);
          var h = Rg.child(f, [0, 1.25, 0.6], Math.sin(t * 1.3 + i) > 0.92 ? 1.1 : 0, Math.sin(t * 0.7 + i) * 0.3, 0);
          pen.part(h, 'box', [0, -0.15, 0], [0.34, 0.7, 0.34], c, g); pen.part(h, 'box', [0, 0.35, 0.1], [0.62, 0.56, 0.7], c, g); pen.part(h, 'box', [0, 0.24, 0.6], [0.4, 0.16, 0.44], '#ffae3a', g);
          for (k = -1; k <= 1; k += 2) pen.part(h, 'box', [k * 0.32, 0.44, 0.2], [0.05, 0.16, 0.16], '#0a3a40');
        }
      }
    };
  });

  // what is in the birdcage at the left luggage: nobody signed for it
  kind('canary', function (spec, ctx) {
    var look = 0;
    return {
      radius: 20, blocks: true,
      update: function (dt) { var n = nearest(ctx, spec.p); look = Rg.approachAngle(look, n.p && n.d < 40 ? bearing(spec.p, n.p.pos) : clock() * 0.2, 3, dt); },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 130) return;
        var p = [spec.p[0], spec.p[1] + Math.abs(Math.sin(t * 1.9)) * 0.12, spec.p[2]], f = Rg.frame(p, look), i;
        pen.part(Rg.frame(spec.p, 0), 'box', [0, -0.5, 0], [5.0, 0.24, 0.24], '#6e4636');
        pen.part(f, 'box', [0, 0.6, -0.2], [1.5, 1.4, 1.9], '#4a9a5a'); pen.part(f, 'box', [0, 0.55, 0.5], [1.1, 1.2, 0.7], '#ffe06a');
        var h = Rg.child(f, [0, 1.7, 0.9], Math.sin(t * 0.9) * 0.15, 0, 0);
        pen.part(h, 'box', [0, 0, 0], [1.2, 1.0, 1.2], '#5ab86a'); pen.part(h, 'box', [0, -0.16, 0.85], [0.9, 0.6, 0.7], '#5ab86a');
        for (i = -1; i <= 1; i += 2) {
          pen.part(h, 'box', [i * 0.38, 0.2, 0.62], [0.28, 0.3, 0.06], '#fff6c8', { m: 'neon' }); pen.part(h, 'box', [i * 0.38, 0.2, 0.66], [0.1, 0.26, 0.05], '#1a1630');
          pen.part(h, 'box', [i * 0.4, 0.75, -0.3], [0.24, 0.7, 0.24], '#f6ecd2', { rx: 0.4 }); pen.part(h, 'box', [i * 0.22, 0.06, 1.22], [0.14, 0.12, 0.05], '#1a1630');
          pen.part(Rg.child(f, [i * 0.7, 1.1, -0.4], 0, 0, i * (0.5 + 0.35 * Math.sin(t * 2.2))), 'box', [i * 0.7, 0.2, 0], [1.5, 0.1, 1.3], '#c42c46');
        }
        var puff = (t * 0.22) % 1;
        if (puff < 0.3) for (i = 0; i < 4; i++) { var u = puff / 0.3 * (1 - i * 0.18); pen.part(h, 'box', [0, -0.2 + u * 0.3, 1.3 + u * 2.0], [0.3 + u * 0.6, 0.3 + u * 0.6, 0.3 + u * 0.6], ['#fff0a8', '#ffae3a', '#ff6a2a', '#8a8ab0'][i], { m: i < 3 ? 'neon' : undefined, a: 1 - u }); }
        var tail = Rg.child(f, [0, 0.2, -1.1], 0.5, 0, 0);
        for (i = 0; i < 4; i++) { pen.part(tail, 'box', [0, 0, -0.3], [0.5 - i * 0.09, 0.5 - i * 0.09, 0.8], i % 2 ? '#5ab86a' : '#4a9a5a'); tail = Rg.child(tail, [0, 0, -0.65], -0.24, Math.sin(t * 1.7 - i) * 0.4, 0); }
      }
    };
  });

  // snapdragons.  They do.
  kind('snappers', function (spec, ctx) {
    var pts = spec.pts, st = [];
    return {
      radius: 3000, blocks: true,
      update: function (dt, t) {
        for (var i = 0; i < pts.length; i++) {
          var s = st[i] || (st[i] = { yaw: 0, lean: 0, bite: 0, wait: i }), n = nearest(ctx, pts[i]);
          s.yaw = Rg.approachAngle(s.yaw, n.p && n.d < 22 ? bearing(pts[i], n.p.pos) : Math.sin(t * 0.4 + i * 2) * 1.6, 3, dt);
          s.lean = Rg.approach(s.lean, n.d < 9 ? 1 : 0, 5, dt); s.wait -= dt; s.bite = Math.max(0, s.bite - dt * 3);
          if (s.wait < 0) { s.wait = n.d < 9 ? 0.5 : 2.4 + h1(t + i) * 3; s.bite = 1; if (n.d < 26) play(ctx, 'snap', pts[i], 0.5); }
        }
      },
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], s = st[i], k, C = ['#ff5a8a', '#ffae3a', '#b86ae8'][i % 3];
          if (!s || pen.away(p) > 180) continue;
          var f = Rg.frame(p, s.yaw);
          for (k = 0; k < 5; k++) { pen.part(f, 'box', [0, 0.55, 0], [0.44, 1.2, 0.44], k % 2 ? '#4f9f42' : '#5fb04c'); if (k === 1 || k === 2) pen.part(f, 'box', [k === 1 ? 0.8 : -0.8, 0.3, 0], [1.5, 0.14, 0.7], '#5fb04c', { rz: k === 1 ? 0.4 : -0.4 }); f = Rg.child(f, [0, 1.05, 0], (k < 3 ? -0.14 : 0.46) + s.lean * 0.24, 0, Math.sin(t * 1.3 + k * 0.6 + i) * 0.09); }
          var gape = 0.16 + 0.42 * Math.abs(Math.sin(t * 1.4 + i)) * (1 - s.bite) + s.lean * 0.3 * (1 - s.bite);
          var h = Rg.child(f, [0, 0.3, 0.3], 0.35, 0, 0), up = Rg.child(h, [0, 0.1, -0.2], -gape, 0, 0), lo = Rg.child(h, [0, -0.1, -0.2], gape, 0, 0);
          pen.part(h, 'box', [0, 0, -0.5], [1.3, 1.2, 0.9], '#4f9f42');
          pen.part(up, 'box', [0, 0.4, 0.9], [1.8, 0.8, 2.0], C); pen.part(lo, 'box', [0, -0.34, 0.8], [1.6, 0.64, 1.8], C); pen.part(lo, 'box', [0, 0.0, 0.8], [1.2, 0.1, 1.5], '#8a1a4a');
          for (k = 0; k < 4; k++) { pen.part(up, 'box', [-0.66 + k * 0.44, -0.08, 1.78], [0.24, 0.34, 0.2], '#f6ecd2'); pen.part(lo, 'box', [-0.5 + k * 0.34, 0.06, 1.58], [0.2, 0.3, 0.18], '#f6ecd2'); }
          for (k = -1; k <= 1; k += 2) { pen.part(up, 'box', [k * 0.6, 0.9, 0.5], [0.44, 0.34, 0.5], '#fff6e0'); pen.part(up, 'box', [k * 0.6, 0.92, 0.78], [0.2, 0.22, 0.04], '#1a1630'); pen.part(up, 'box', [k * 1.0, 0.5, 0.1], [0.3, 1.2, 1.1], C, { rz: k * 0.5 }); }
        }
      }
    };
  });

  // -------------------------------------------------------- things with lives
  /* An eye that follows whoever looks at it: the white, the lit iris, the
     lid when it blinks.  ``f`` faces out of it; ``w`` is how wide it is. */
  function eyeball(pen, f, ctx, w, h, colour, t, seed, lid, glow) {
    var v = ctx && ctx.viewer ? ctx.viewer() : null, e = v && v.eye ? v.eye : pen.eye, lx = 0, ly = 0;
    if (e) { var l = Rg.local(f, [e[0] - f.p[0], e[1] - f.p[1], e[2] - f.p[2]]), d = Math.hypot(l[0], l[1], l[2]) || 1; lx = clamp(l[0] / d * 1.4, -1, 1); ly = clamp(l[1] / d * 1.4, -1, 1); }
    var shut = ((t * 0.19 + seed * 0.37) % 1) > 0.965 ? 1 : 0, open = (1 - shut) * (1 - (lid || 0) * 0.6);
    pen.part(f, 'box', [0, 0, 0], [w, Math.max(0.1, h * open), 0.3], glow ? '#bff6ff' : '#fff2c0', { m: 'neon' });
    if (open < 0.2) return;
    pen.part(f, 'box', [lx * w * 0.24, ly * h * 0.18 * open, 0.18], [w * 0.46, h * 0.72 * open, 0.2], colour, { m: 'neon' });
    pen.part(f, 'box', [lx * w * 0.29, ly * h * 0.22 * open, 0.32], [w * 0.20, h * 0.50 * open, 0.16], '#14102a');
  }

  kind('maw', function (spec, ctx) {
    return {
      radius: 30,
      draw: function (pen, t) {
        if (pen.away(spec.p) > 420) return;
        var k = haunted(spec.p[0], t), f = Rg.child(Rg.frame(spec.p, spec.yaw), [0, 0, 0], 0, 0, spec.side * 0.22);
        eyeball(pen, f, ctx, 8.6, 6.0 + k * 1.6, k > 0.5 ? '#3ad0ff' : '#ff9a2e', t, 3, k > 0.5 ? 0 : 0.35 + 0.1 * Math.sin(t * 0.4), k > 0.5);
        halo(pen, Rg.point(f, [0, 0, 1.0]), 16 + k * 8, k > 0.5 ? 'haloc' : 'halo', 1.5);
      }
    };
  });
  // ... and it breathes
  kind('breath', function (spec, ctx) {
    var sigh = 6;
    return {
      radius: 30,
      update: function (dt) { sigh -= dt; if (sigh < 0) { sigh = 12; if (ears(ctx, spec.p) < 60) play(ctx, 'maw', spec.p, 0.8); } },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 260) return;
        var f = Rg.frame(spec.p, spec.a[0]), u = (t / 12) % 1;
        for (var i = 0; i < 7; i++) {
          var k = (u * 1.3 - i * 0.05); if (k < 0 || k > 1) continue;
          var p = Rg.point(f, [Math.sin(i * 2.4) * (2 + k * 7), -1 + Math.cos(i * 1.7) * 2.4 + k * 3, 1 + k * 24]);
          banner(pen, p, 6 + k * 16, 5 + k * 10, 'mist');
        }
      }
    };
  });

  // the owl's windows look at you; that is what they are for
  kind('eyes', function (spec, ctx) {
    var pts = spec.pts;
    return {
      radius: 3000,
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], r = p[3];
          if (pen.away(p) > 420) continue;
          var f = Rg.frame(p, p[4]), e = pen.eye, l = e ? Rg.local(f, [e[0] - p[0], e[1] - p[1], e[2] - p[2]]) : [0, 0, 1], d = Math.hypot(l[0], l[1], l[2]) || 1;
          var shut = ((t * 0.11) % 1) > 0.97 || (i === 0 && ((t * 0.07) % 1) > 0.985);
          if (shut) { pen.part(f, 'box', [0, 0, 0.1], [r * 2.0, r * 2.0, 0.5], '#8a78c0'); pen.part(f, 'box', [0, -r * 0.2, 0.4], [r * 1.8, 0.5, 0.2], '#544684'); continue; }
          pen.part(f, 'cyl', [clamp(l[0] / d, -1, 1) * r * 0.42, clamp(l[1] / d, -1, 1) * r * 0.42, 0.06], [r * 0.95, 0.3, r * 0.95], '#1a1630', { rx: Math.PI / 2 });
          pen.part(f, 'box', [clamp(l[0] / d, -1, 1) * r * 0.42 + r * 0.2, clamp(l[1] / d, -1, 1) * r * 0.42 + r * 0.22, 0.26], [r * 0.24, r * 0.24, 0.1], '#ffffff', { m: 'neon' });
          for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [0, 0, 0.0], [s > 0 ? 0.24 : r * 2.0, s > 0 ? r * 2.0 : 0.24, 0.12], '#544684');
          halo(pen, p, r * 4.2, 'halo', 2.5);
        }
      }
    };
  });

  /* The wood's faces: cut in the bark, lit from inside.  Each of them can
     come round its trunk to keep an eye on whoever is nearest. */
  kind('face', function (spec, ctx) {
    var at = spec.face || 0, seed = spec.seed || 0, groan = 6 + seed * 3, talk = 0, r = spec.r;
    return {
      radius: 40,
      update: function (dt, t) {
        var n = nearest(ctx, spec.p), want = n.p && n.d < 70 ? bearing(spec.p, n.p.pos) : spec.face + Math.sin(t * 0.1 + seed) * 0.8;
        at = Rg.approachAngle(at, want, 0.7, dt);
        groan -= dt; talk = Math.max(0, talk - dt);
        if (groan < 0) { groan = 15 + h1(t + seed) * 20; if (ears(ctx, spec.p) < 46) { talk = 1.7; play(ctx, 'groan', spec.p, 0.8); } }
      },
      draw: function (pen, t) {
        var d = pen.away(spec.p);
        if (d > 300) return;
        var k = haunted(spec.p[0], t), f = Rg.child(Rg.frame(spec.p, at), [0, 0, r + 0.1], 0, 0, Math.sin(t * 0.5 + seed) * 0.03), s = r / 6.2;
        var lit = k > 0.5 ? '#6ae0ff' : ['#ffb84a', '#ffd05a', '#ff9a4a', '#a8ff8a'][seed % 4], hot = k > 0.5 ? '#e0fbff' : '#fff6cc', brow = talk > 0 ? 0.18 : 0;
        if (d > 150) {                                            // (from across the wood: two eyes and a grin)
          for (var z = -1; z <= 1; z += 2) pen.part(f, 'box', [z * 2.1 * s, 2.0 * s, 0.3], [2.7 * s, 1.9 * s, 0.4], lit, { m: 'neon', rz: z * 0.24 });
          for (z = -1; z <= 1; z++) pen.part(f, 'box', [z * 2.2 * s, (-2.4 + (seed % 2 ? -0.6 : 0.6) * Math.abs(z)) * s, 0.3], [2.3 * s, 1.5 * s, 0.4], lit, { m: 'neon' });
          halo(pen, Rg.point(f, [0, 0.6, 1.4]), 15 * s, k > 0.5 ? 'haloc' : seed % 4 === 3 ? 'halog' : 'halo', 0.5);
          return;
        }
        pen.part(f, 'box', [0, 0.6 * s, -0.5], [8.0 * s, 9.6 * s, 1.2], '#5c3e56'); pen.part(f, 'box', [0, 3.6 * s, -0.3], [8.8 * s, 2.2 * s, 1.5], '#7c5874');
        for (var q = -1; q <= 1; q += 2) {
          var blink = ((t * 0.16 + seed * 0.23) % 1) > 0.96 ? 0.15 : 1, e = Rg.child(f, [q * 2.1 * s, 2.0 * s, 0.14], 0, 0, q * (0.22 + 0.06 * (seed % 3)));
          pen.part(e, 'box', [0, 0, 0], [2.7 * s, 1.9 * s * blink, 0.3], lit, { m: 'neon' });
          if (blink === 1) { pen.part(e, 'box', [0, 0, 0.1], [1.9 * s, 1.2 * s, 0.3], hot, { m: 'neon' }); pen.part(e, 'box', [Math.sin(t * 0.6 + seed) * 0.4 * s, -0.1 * s, 0.24], [0.7 * s, 0.9 * s, 0.16], '#2a1430'); }
          pen.part(Rg.child(f, [q * 2.2 * s, (3.5 + brow) * s, 0.5], 0, 0, q * 0.34), 'box', [0, 0, 0], [3.6 * s, 0.9 * s, 1.3], '#8c6880');
          pen.part(f, 'box', [q * 3.6 * s, -0.6 * s, 0.2], [1.5 * s, 2.6 * s, 1.0], '#7c5874', { rz: -q * 0.14 });
        }
        pen.part(f, 'box', [0, 0.5 * s, 0.7], [1.3 * s, 2.4 * s, 1.7], '#8c6880', { rx: -0.14 });
        var gape = (talk > 0 ? 0.6 + 0.9 * Math.abs(Math.sin(t * 7)) : 0.55) * s, w = 1.35 * s, teeth = [0.1, 0.5, 0.2, 0.6, 0.2, 0.45];
        for (q = 0; q < 6; q++) {
          var x = (q - 2.5) * w * 0.82, bow = (Math.abs(q - 2.5) / 2.5), y = -2.4 * s + (seed % 2 ? -1 : 1) * bow * bow * 1.0 * s;
          pen.part(f, 'box', [x, y, 0.14], [w, 1.1 * s + gape * (1 - bow * 0.5), 0.3], lit, { m: 'neon' });
          pen.part(f, 'box', [x, y + (q % 2 ? 0.45 : -0.45) * (1.1 * s + gape), 0.24], [w * 0.46, teeth[q] * 1.3 * s, 0.3], '#5c3e56');
        }
        halo(pen, Rg.point(f, [0, 0.6, 1.4]), 15 * s * (1 + 0.06 * Math.sin(t * 5 + seed)), k > 0.5 ? 'haloc' : seed % 4 === 3 ? 'halog' : 'halo', 0.5);
      }
    };
  });

  // shy headstones: down they go when anybody comes to read them
  kind('shy', function (spec, ctx) {
    var pts = spec.pts, up = [], said = [];
    return {
      radius: 3000,
      update: function (dt, t) {
        for (var i = 0; i < pts.length; i++) {
          var n = nearest(ctx, pts[i]), want = n.d < 9 ? 0 : 1;
          if (up[i] === undefined) up[i] = want;
          if (want !== said[i]) { if (said[i] !== undefined && n.d < 40) play(ctx, 'stone', pts[i], 0.7); said[i] = want; }
          up[i] = Rg.approach(up[i], want, want ? 1.1 : 5, dt);
        }
      },
      draw: function (pen, t) {
        for (var i = 0; i < pts.length; i++) {
          var p = pts[i], k = up[i] === undefined ? 1 : up[i];
          if (pen.away(p) > 220) continue;
          var shake = k > 0.03 && k < 0.97 ? Math.sin(t * 40) * 0.05 : 0, f = Rg.child(Rg.frame([p[0] + shake, p[1] - 4.9 * (1 - k), p[2]], 0), [0, 0, 0], 0.02, 0, 0.05 * Math.sin(i * 2.3));
          pen.part(f, 'box', [0, 2.2, 0], [3.0, 4.4, 0.8], i % 2 ? '#c6c4e6' : '#9a98c4', { dec: 'gt_rip' + (1 + p[3] % 6) });
          pen.part(f, 'box', [0, 4.6, 0], [2.0, 0.7, 0.8], i % 2 ? '#c6c4e6' : '#9a98c4');
          pen.part(Rg.frame(p, 0), 'box', [0, 0.16, 0], [4.0, 0.34, 1.9], '#74729c');
          if (k > 0.1 && k < 0.5) for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.6, 4.35, 0.44], [0.4, 0.4, 0.08], '#ffe06a', { m: 'neon' });
        }
      }
    };
  });

  // the telescope: on the moon, until the bells go; then it swings round to see what is coming
  kind('telescope', function (spec) {
    return {
      radius: 20,
      draw: function (pen, t) {
        if (pen.away(spec.p) > 110) return;
        var k = haunted(spec.p[0], t), yaw = lerp(1.25, Math.PI / 2, k) + Math.sin(t * 0.2) * 0.06, f = Rg.frame(spec.p, yaw);
        for (var i = 0; i < 3; i++) { var a = i * TAU / 3; pen.rod(Rg.point(f, [0, 3.2, 0]), Rg.point(f, [Math.sin(a) * 1.3, 0, Math.cos(a) * 1.3]), 0.2, '#6e4636', null, 'box'); }
        var g = Rg.child(f, [0, 3.5, 0], lerp(-0.5, -0.02, k), 0, 0);
        pen.part(g, 'box', [0, 0, 0.3], [0.9, 0.9, 3.0], '#e8b23a', { m: 'metal' }); pen.part(g, 'box', [0, 0, 2.2], [1.2, 1.2, 1.2], '#c8923a', { m: 'metal' });
        pen.part(g, 'box', [0, 0, 2.84], [0.9, 0.9, 0.1], '#bfe8ff', { m: 'neon' }); pen.part(g, 'box', [0, 0, -1.5], [0.5, 0.5, 0.9], '#1a1630');
      }
    };
  });

  // the rocking chair, which has not stopped.  Sometimes you can see why.
  kind('rocker', function (spec, ctx) {
    var seen = 0;
    return {
      radius: 20, update: function (dt, t) { seen = Rg.approach(seen, Math.sin(t * 0.13) > 0.2 || haunted(spec.p[0], t) > 0.5 ? 1 : 0, 0.8, dt); },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 140) return;
        var r = Math.sin(t * 1.9) * 0.17, f = Rg.child(Rg.frame(spec.p, spec.a[0]), [0, 0.1 + Math.abs(r) * 0.4, r * 1.2], r, 0, 0), c = '#8a5a46';
        for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.9, 0.12, 0], [0.22, 0.24, 3.4], c); pen.part(f, 'box', [s * 0.9, 0.24, 1.7], [0.22, 0.24, 0.7], c, { rx: -0.5 }); pen.part(f, 'box', [s * 0.9, 0.24, -1.7], [0.22, 0.24, 0.7], c, { rx: 0.5 }); pen.part(f, 'box', [s * 0.9, 0.9, 0.7], [0.2, 1.4, 0.2], c); pen.part(f, 'box', [s * 0.9, 0.9, -0.7], [0.2, 1.4, 0.2], c); pen.part(f, 'box', [s * 1.0, 2.3, 0.1], [0.24, 0.2, 1.9], c); pen.part(f, 'box', [s * 1.0, 1.95, 0.8], [0.18, 0.7, 0.18], c); }
        pen.part(f, 'box', [0, 1.55, 0], [2.0, 0.24, 1.8], '#a8745a');
        var b = Rg.child(f, [0, 1.6, -0.85], -0.22, 0, 0);
        for (s = -2; s <= 2; s++) pen.part(b, 'box', [s * 0.42, 1.4, 0], [0.2, 2.8, 0.16], c);
        pen.part(b, 'box', [0, 2.9, 0], [2.2, 0.5, 0.24], c);
        if (seen > 0.04) {
          var g = Rg.child(f, [0, 0.1, -0.1], -0.12, 0, 0);
          var q = person(spirit(pen, spec.p[1], 'rose', 0.7 * seen), g, pose(seated(1.6), { aimL: [0.4, 1.0, 1.3], aimR: [-0.4, 1.0, 1.3], nod: 0.3 + r, hat: bonnet, kit: ['scarf'], t: t }));
          if (q) pen.part(q.trunk, 'box', [0, 0.6, 1.3], [1.4, 0.9, 1.0], '#3a2a5a', { a: seen });            // the cat's other place
        }
      }
    };
  });

  // the piano plays when there is somebody to hear it
  kind('piano', function (spec, ctx) {
    var on = 0, next = 2;
    return {
      radius: 20,
      update: function (dt) { on = Math.max(0, on - dt); next -= dt; if (next < 0) { next = 5; if (ears(ctx, spec.p) < 34) { on = 2.4; play(ctx, 'piano', spec.p, 0.7); } } },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 70) return;
        var f = Rg.frame(spec.p, spec.a[0]);
        for (var i = 0; i < 14; i++) { var down = on > 0 && Math.sin(t * 11 + i * 2.6) > 0.72 ? 0.1 : 0; pen.part(f, 'box', [-1.95 + i * 0.3, 0.05 - down, 0.2], [0.27, 0.16, 0.9], '#ffffff'); if (i % 7 !== 2 && i % 7 !== 6) pen.part(f, 'box', [-1.8 + i * 0.3, 0.17 - down * 0.7, -0.02], [0.16, 0.16, 0.5], '#1a1630'); }
        for (i = 0; i < 2; i++) { var s = i ? 1 : -1, x = s * (0.9 + 0.5 * Math.sin(t * 1.7 + i * 2)), h = Rg.frame(Rg.point(f, [x, 0.5 + (on > 0 ? Math.abs(Math.sin(t * 8 + i)) * 0.22 : 0.5), 0.5]), 0); pen.part(h, 'box', [0, 0, 0], [0.75, 0.3, 0.7], '#c8ffe8', { m: 'neon', a: 0.7 }); for (var k = -1; k <= 1; k++) pen.part(h, 'box', [k * 0.24, -0.05, -0.45], [0.16, 0.2, 0.44], '#c8ffe8', { m: 'neon', a: 0.7 }); }
        pen.part(f, 'box', [0, 2.3, -1.15], [2.6, 1.5, 0.1], '#f6ecd2', { rx: -0.2 });
      }
    };
  });

  /* A bell on its headstock; ``s`` is how wide its lip is. */
  function bell(pen, f, s, colour) {
    pen.part(f, 'box', [0, -s * 0.06, 0], [s * 0.5, s * 0.22, s * 0.22], '#4a3030');
    pen.part(f, 'cyl', [0, -s * 0.24, 0], [s * 0.42, s * 0.2, s * 0.42], colour, { m: 'metal' }); pen.part(f, 'cyl', [0, -s * 0.46, 0], [s * 0.60, s * 0.3, s * 0.60], colour, { m: 'metal' });
    pen.part(f, 'cyl', [0, -s * 0.70, 0], [s * 0.74, s * 0.24, s * 0.74], colour, { m: 'metal' }); pen.part(f, 'cyl', [0, -s * 0.88, 0], [s * 1.0, s * 0.16, s * 1.0], colour, { m: 'metal' });
    pen.part(f, 'cyl', [0, -s * 0.62, 0], [s * 0.78, s * 0.06, s * 0.78], '#fff0b0', { m: 'metal' });
  }
  /* How far over a tolling bell is swung. */
  function tolling(t) {
    var u = t - NIGHT.tolled;
    if (NIGHT.tolled < NIGHT.gone || u < 0 || u > 13) return 0;
    return Math.sin(u / 1.25 * Math.PI) * 0.62 * Math.min(1, u) * clamp((13 - u) / 3, 0, 1);
  }
  kind('bell', function (spec) {
    return { radius: 30, draw: function (pen, t) { if (pen.away(spec.p) > 420) return; bell(pen, Rg.child(Rg.frame(spec.p, 0), [0, 0, 0], 0, 0, tolling(t + 0.4) || Math.sin(t * 0.9) * 0.05), spec.a[0], '#c8923a'); } };
  });
  kind('greatbell', function (spec, ctx) {
    var rung = 0;
    return {
      radius: 60,
      update: function (dt, t) { var u = t - NIGHT.tolled, n = Math.floor(u / 1.25); if (NIGHT.tolled > NIGHT.gone && u >= 0 && u < 11 && n !== rung) { rung = n; if (ctx && ctx.sound2d) ctx.sound2d('rr_gt_toll', clamp(1.1 - ears(ctx, spec.p) / 900, 0.35, 1)); } },
      draw: function (pen, t) {
        var a = tolling(t) || Math.sin(t * 0.7) * 0.02, s = spec.a[0], f = Rg.child(Rg.frame(spec.p, 0), [0, 0, 0], a, 0, 0);
        bell(pen, f, s, '#e8b23a');
        var c = Rg.child(Rg.frame(spec.p, 0), [0, 0, 0], a * 0.55, 0, 0); pen.part(c, 'box', [0, -s * 0.5, 0], [0.5, s * 0.8, 0.5], '#33334c', { m: 'metal' }); pen.part(c, 'box', [0, -s * 0.96, 0], [1.7, 1.5, 1.7], '#33334c', { m: 'metal' });
        // the wheel, and the rope nobody is holding
        pen.part(f, 'box', [s * 0.62, 0, 0], [0.4, s * 0.9, 0.5], '#6e4636'); pen.part(f, 'box', [s * 0.62, 0, 0], [0.4, 0.5, s * 0.9], '#6e4636');
        var top = Rg.point(f, [s * 0.62, 0, s * 0.45]); pen.rod(top, [top[0], spec.p[1] - 18 - a * 3, spec.p[2] + 2], 0.2, '#d8c8a0', null, 'box');
        pen.part(Rg.frame([top[0], spec.p[1] - 17 - a * 3, spec.p[2] + 2], 0), 'box', [0, 0, 0], [0.5, 2.0, 0.5], '#c42c46');
        if (Math.abs(a) > 0.1) { var u = ((t - NIGHT.tolled) / 1.25) % 1; halo(pen, [spec.p[0], spec.p[1] - 6, spec.p[2]], 14 + u * 60, 'haloc', 8); }
      }
    };
  });

  /* The seance: the table raps, the chairs are off the floor, the planchette
     spells -- and over it the bell, which swings when it is struck. */
  kind('seance', function (spec, ctx) {
    var hit = 1e9, was = 0, by = spec.a[0] - spec.p[1];
    return {
      radius: 30,
      event: function (k, msg) { if (k === 'ghost' && msg && msg.on === 'bell') hit = 0; },
      update: function (dt) { hit += dt; },
      draw: function (pen, t) {
        if (below(pen)) return;
        if (pen.away(spec.p) > 280) return;
        var p = spec.p, k = haunted(p[0], t), ring = Math.max(0, 1 - hit / 4), i, f;
        for (i = 0; i < 5; i++) {
          var a = i * TAU / 5 + 0.3 + ring * t * 1.5, lift = 1.0 + Math.sin(t * 1.1 + i * 1.9) * 0.45 + ring * 2.4 + k * 1.2;
          f = Rg.child(Rg.frame([p[0] + Math.cos(a) * 5.0, p[1] + lift, p[2] + Math.sin(a) * 5.0], Math.atan2(-Math.cos(a), -Math.sin(a))), [0, 0, 0], Math.sin(t * 0.9 + i) * 0.14, Math.sin(t * 0.5 + i) * 0.2, Math.cos(t * 0.8 + i) * 0.14);
          pen.part(f, 'box', [0, 1.2, 0], [1.5, 0.26, 1.5], '#a83a5a'); pen.part(f, 'box', [0, 2.5, -0.66], [1.5, 2.4, 0.2], '#6e4636');
          for (var s = 0; s < 4; s++) pen.part(f, 'box', [s % 2 ? 0.6 : -0.6, 0.55, s < 2 ? 0.6 : -0.6], [0.2, 1.1, 0.2], '#6e4636');
        }
        // the letters it goes to, one after another: 3, 3, 3
        var u = (t * 0.4) % 1, n = Math.floor(t * 0.4), A = [h1(n) - 0.5, h1(n + 9) - 0.5], B = [h1(n + 1) - 0.5, h1(n + 10) - 0.5], m = smooth(u * 1.6);
        f = Rg.frame([p[0] + lerp(A[0], B[0], m) * 2.2, p[1] + 3.02, p[2] + lerp(A[1], B[1], m) * 2.0], t * 0.3);
        pen.part(f, 'box', [0, 0, 0], [0.7, 0.12, 0.7], '#f6ecd2'); pen.part(f, 'box', [0, 0.02, 0.5], [0.4, 0.12, 0.5], '#f6ecd2', { ry: 0.785 }); pen.part(f, 'box', [0, 0.06, 0], [0.34, 0.08, 0.34], '#7dffc4', { m: 'neon' });
        // the ball in the middle
        f = Rg.frame([p[0], p[1] + 3.9, p[2] - 1.7], t * 0.4);
        pen.part(f, 'sph', [0, 0, 0], [1.5, 1.5, 1.5], '#bfe8ff', { a: 0.5, m: 'glass' }); pen.part(f, 'box', [0, 0, 0], [0.5, 0.5, 0.5], k > 0.5 ? '#8fe8ff' : '#b88aff', { m: 'neon', rx: t, ry: t * 0.7 }); pen.part(f, 'box', [0, -0.8, 0], [0.9, 0.3, 0.9], '#e8b23a', { m: 'metal' });
        halo(pen, [p[0], p[1] + 3.9, p[2] - 1.7], 4.6, k > 0.5 ? 'haloc' : 'halog', 0.8);
        // the bell
        var sw = ring > 0 ? Math.sin(hit * 6.2) * 0.7 * ring : tolling(t) * 0.5 || Math.sin(t * 0.8) * 0.04;
        bell(pen, Rg.child(Rg.frame([p[0], p[1] + by, p[2]], 0.6), [0, 0, 0], sw, 0, 0), 4.4, '#d8d8f4');
        if (ring > 0) { halo(pen, [p[0], p[1] + by - 2.4, p[2]], 10 + hit * 34, 'halog', 1); halo(pen, [p[0], p[1] + by - 2.4, p[2]], 10 + hit * 17, 'haloc', 1); }
        else if (NIGHT.ready) halo(pen, [p[0], p[1] + by - 2.4, p[2]], 9 + Math.sin(t * 3) * 1.4, 'halog', 1);
      }
    };
  });

  // the roundhouse turntable: half an engine, being turned to face the night
  kind('turntable', function (spec) {
    var r = spec.a[0];
    return {
      radius: 30,
      draw: function (pen, t) {
        if (below(pen)) return;
        var d = pen.away(spec.p);
        if (d > 360) return;
        var f = Rg.frame(spec.p, t * 0.16), k = haunted(spec.p[0], t), g = { m: 'neon', a: 0.46 + 0.2 * k }, s, i;
        pen.part(f, 'box', [0, 0.35, 0], [5.6, 0.6, r * 2.06], '#4a4468'); for (s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 1.9, 0.75, 0], [0.4, 0.3, r * 2.04], '#a4a8c8', { m: 'metal' }); pen.part(f, 'box', [s * 3.0, 1.9, 0], [0.16, 0.2, r * 1.9], '#e8b23a', { m: 'metal' }); for (i = -2; i <= 2; i++) pen.part(f, 'box', [s * 3.0, 1.2, i * r * 0.44], [0.16, 1.5, 0.16], '#e8b23a', { m: 'metal' }); }
        var e = Rg.child(f, [0, 0.9, 0], 0, 0, 0);
        phantom(pen, e, 0.70, t, g.a);
      }
    };
  });
  /* A small engine, all of it ghost: the turntable's, and (at its own size)
     what the real one is built up from.  Its front is at +z. */
  function phantom(pen, f, s, t, a) {
    var e = Rg.child(f, [0, 0, 0], 0, 0, 0, s), g = function (x) { return { m: 'neon', a: a * (x || 1) }; }, i, q;
    pen.part(e, 'box', [0, 2.2, -0.6], [4.4, 1.0, 21], '#2aa890', g()); pen.part(e, 'cyl', [0, 5.6, 2.2], [4.9, 13.4, 4.9], '#5ae8bc', { rx: Math.PI / 2, m: 'neon', a: a });
    for (i = 0; i < 4; i++) pen.part(e, 'cyl', [0, 5.6, -2.8 + i * 3.6], [5.1, 0.36, 5.1], '#d8fff0', { rx: Math.PI / 2, m: 'neon', a: a });
    pen.part(e, 'cyl', [0, 5.6, 9.6], [5.4, 1.6, 5.4], '#3ac8a0', { rx: Math.PI / 2, m: 'neon', a: a }); pen.part(e, 'box', [0, 5.6, 10.46], [4.6, 4.6, 0.1], '#ffffff', { a: -1, dec: 'gt_grin', m: 'neon' });
    pen.part(e, 'cyl', [0, 9.6, 8.4], [1.7, 3.6, 1.7], '#3ac8a0', g()); pen.part(e, 'cyl', [0, 11.6, 8.4], [2.9, 0.8, 2.9], '#d8fff0', g()); pen.part(e, 'cyl', [0, 8.6, 3.4], [2.0, 1.4, 2.0], '#d8fff0', g());
    pen.part(e, 'box', [0, 6.0, -7.6], [6.0, 7.0, 5.6], '#3ac8a0', g()); pen.part(e, 'box', [0, 9.9, -7.6], [6.8, 0.7, 7.0], '#d8fff0', g());
    for (q = -1; q <= 1; q += 2) { pen.part(e, 'box', [q * 3.06, 7.2, -7.4], [0.1, 2.4, 2.8], '#f6fff8', { m: 'neon', a: Math.min(1, a * 1.5) }); for (i = 0; i < 4; i++) { var w = Rg.child(e, [q * 2.3, 2.1, -6.4 + i * 3.7], t * 1.2, 0, 0); pen.part(w, 'cyl', [0, 0, 0], [4.0, 0.5, 4.0], '#1f8f86', { rz: Math.PI / 2, m: 'neon', a: a }); pen.part(w, 'box', [q * 0.3, 0, 0], [0.16, 3.4, 0.4], '#d8fff0', g()); pen.part(w, 'box', [q * 0.3, 0, 0], [0.16, 0.4, 3.4], '#d8fff0', g()); } }
    for (i = -2; i <= 2; i++) pen.part(e, 'box', [i * 1.0, 1.3, 11.2 - Math.abs(i) * 0.5], [0.5, 2.4, 1.8], '#d8fff0', { rx: 0.5, m: 'neon', a: a });
  }

  /* The Last Stop's own train: a tube car with its lights on and standing
     room only, every half minute, out of one tunnel and into the other. */
  kind('tube', function (spec, ctx) {
    var far = spec.a[0], T = 34, called = -1;
    function where(t) {
      var u = t % T;
      if (u < 7) return { x: -far + (far + 0) * smooth(u / 7), v: 1 - u / 7, stop: 0 };
      if (u < 15) return { x: 0, v: 0, stop: Math.min(1, Math.min(u - 7, 15 - u)) };
      if (u < 22) { var k = (u - 15) / 7; return { x: far * k * k, v: k, stop: 0 }; }
      return null;
    }
    return {
      radius: far + 20,
      update: function (dt, t) { var n = Math.floor(t / T); if (n !== called) { called = n; if (ears(ctx, spec.p) < 90) play(ctx, 'rush', spec.p, 0.5); } },
      draw: function (pen, t) {
        if (above(pen)) return;
        var w = where(t);
        if (!w || pen.away([spec.p[0] + w.x, spec.p[1], spec.p[2]]) > 200) return;
        for (var c = -1; c <= 1; c++) {
          var x = w.x + c * 25.6;
          if (Math.abs(x) > far - 11) continue;
          var f = Rg.frame([spec.p[0] + x, spec.p[1], spec.p[2]], Math.PI / 2), a = 0.42, s, i, L = 24.4, g = { m: 'neon', a: a };
          pen.part(f, 'box', [0, 1.7, 0], [6.4, 1.2, L], '#1f8f86', g); pen.part(f, 'box', [0, 8.8, 0], [6.0, 1.0, L], '#2aa890', g); pen.part(f, 'box', [0, 9.5, 0], [4.4, 0.6, L], '#1f8f86', g);
          for (s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 3.1, 3.2, 0], [0.3, 2.0, L], '#3ac8a0', g); pen.part(f, 'box', [s * 3.1, 8.0, 0], [0.3, 0.8, L], '#3ac8a0', g); pen.part(f, 'box', [s * 3.28, 4.3, 0], [0.06, 0.3, L], '#f6fff8', { m: 'neon', a: 0.9 });
            for (i = -2; i <= 2; i++) pen.part(f, 'box', [s * 3.1, 5.9, i * 4.9 + (i === 0 ? 0 : 0)], [0.3, 3.4, 1.0], '#3ac8a0', g);
            for (i = -1; i <= 1; i += 2) { var slide = w.stop * 1.5; pen.part(f, 'box', [s * 3.16, 5.0, i * 7.35 - 0.9 - slide], [0.2, 5.4, 1.7], '#8affd4', g); pen.part(f, 'box', [s * 3.16, 5.0, i * 7.35 + 0.9 + slide], [0.2, 5.4, 1.7], '#8affd4', g); }
            for (i = -2; i <= 2; i++) pen.part(f, 'cyl', [s * 2.0, 1.0, i * 4.4], [1.9, 0.4, 1.9], '#1f8f86', { rz: Math.PI / 2, m: 'neon', a: a });
          }
          pen.part(f, 'box', [0, 8.1, 0], [0.5, 0.2, L - 1], '#f6fff8', { m: 'neon', a: 0.9 });
          for (i = 0; i < 5; i++) {
            var gh = Rg.frame(Rg.point(f, [(i % 2 ? 1.2 : -1.2), 2.3, -9 + i * 4.5]), Math.PI / 2 + (i % 2 ? Math.PI / 2 : -Math.PI / 2) + Math.sin(t * 0.5 + i) * 0.4);
            if (pen.away(gh.p) < 90) ghost(pen, gh, pose(global.Mannequin.idle(t, i + c * 5), { ra: -2.9, rx: 0.1, sway: Math.sin(t * 3 + i) * 0.05 * (w.v ? 1 : 0), hat: HATTED[(i * 3 + c + 8) % 8], t: t }), ['green', 'blue', 'rose', 'gold', 'green'][i], 0.55);
          }
          if (c === 1) for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.8, 3.0, L / 2 + 0.1], [0.9, 0.7, 0.2], '#fff6cc', { m: 'neon' });
          if (c === -1) for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.8, 3.0, -L / 2 - 0.1], [0.9, 0.7, 0.2], '#ff5a4a', { m: 'neon' });
          if (c !== 0) pen.part(f, 'box', [0, 7.2, c * (L / 2 + 0.16)], [4.4, 1.0, 0.1], '#0a3a40', { dec: 't~NOT IN SERVICE SINCE 1926~0a3a40~ffd86a~4.4', ry: c > 0 ? 0 : Math.PI });
        }
      }
    };
  });

  // somebody's globe: no country on it is a real one
  kind('globe', function (spec) {
    var s = spec.a[0];
    return {
      radius: 20,
      draw: function (pen, t) {
        if (pen.away(spec.p) > 200) return;
        var f = Rg.child(Rg.frame(spec.p, 0), [0, 0, 0], 0, 0, 0.41), g = Rg.child(f, [0, 0, 0], 0, t * 0.3, 0), i;
        pen.part(g, 'sph', [0, 0, 0], [s, s, s], '#3a7ad8');
        for (i = 0; i < 9; i++) { var a = i * 2.4, e = Math.sin(i * 1.7) * 0.8, h = Rg.child(g, [0, 0, 0], e, a, 0); pen.part(h, 'box', [0, 0, s * 0.455], [s * (0.24 + 0.12 * (i % 3)), s * (0.2 + 0.08 * (i % 4)), s * 0.1], ['#5ab85a', '#e8c45a', '#8ac86a'][i % 3]); if (i % 3 === 0) pen.part(h, 'box', [s * 0.05, s * 0.04, s * 0.515], [0.24, 0.24, 0.12], '#ffe06a', { m: 'neon' }); }
        for (i = 0; i < 12; i++) { var b = i * TAU / 24 - Math.PI / 2 * 0.95; pen.part(f, 'box', [Math.cos(b) * s * 0.57, Math.sin(b) * s * 0.57, 0], [0.34, s * 0.17, 0.5], '#e8b23a', { m: 'metal', rz: b }); }
        pen.part(f, 'box', [0, s * 0.58, 0], [0.5, 0.5, 0.5], '#e8b23a', { m: 'metal' }); pen.part(f, 'box', [0, -s * 0.58, 0], [0.5, 0.5, 0.5], '#e8b23a', { m: 'metal' });
      }
    };
  });

  // in the gap between two cases, up near the top: three pairs of eyes
  kind('peepers', function (spec) {
    return {
      radius: 20,
      draw: function (pen, t) {
        var e = pen.eye; if (!e || pen.away(spec.p) > 140) return;
        var near = clamp((pen.away(spec.p) - 14) / 10, 0, 1);
        for (var i = 0; i < 3; i++) {
          if (((t * 0.15 + i * 0.3) % 1) > 0.8) continue;
          var p = [spec.p[0] + i * 1.5 - 1.5, spec.p[1] + 0.9 + (i % 2) * 0.5, spec.p[2]], f = Rg.frame(p, Math.atan2(e[0] - p[0], e[2] - p[2]));
          for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.3, 0, 0], [0.34, ((t * 0.4 + i * 0.21) % 1) > 0.93 ? 0.05 : 0.42 * near + 0.02, 0.1], ['#ffe06a', '#8aff5a', '#ff8ad8'][i], { m: 'neon' });
        }
      }
    };
  });

  // the toll: up it goes for anybody who looks as if they might pay
  kind('tollgate', function (spec, ctx) {
    var up = 0, L = spec.a[0];
    return {
      radius: 20,
      update: function (dt) { var n = nearest(ctx, [spec.p[0], spec.p[1], spec.p[2] + L / 2]); up = Rg.approach(up, n.d < 17 ? 1 : 0, 2.6, dt); },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 220) return;
        var f = Rg.child(Rg.frame(spec.p, 0), [0, 0, 0], -up * 1.35 - 0.01, 0, 0);
        for (var i = 0; i < 6; i++) pen.part(f, 'box', [0, 0, (i + 0.5) * L / 6], [0.5, 0.5, L / 6], i % 2 ? '#f6ecd2' : '#c42c46');
        pen.part(f, 'box', [0, -0.1, -1.2], [1.4, 1.4, 1.4], '#33334c', { m: 'metal' }); pen.part(f, 'box', [0, -0.6, L * 0.6], [0.14, 0.9, 0.14], '#33334c'); pen.part(f, 'box', [0, -1.2, L * 0.6], [0.6, 0.7, 0.6], up > 0.5 ? '#7dffc4' : '#ff5a4a', { m: 'neon' });
      }
    };
  });

  // a frame of levers, pulled and put back by nobody
  kind('levers', function (spec, ctx) {
    var w = spec.a[0], clunk = 0;
    return {
      radius: 20,
      update: function (dt, t) { var n = Math.floor(t / 2.3); if (n !== clunk) { clunk = n; if (ears(ctx, spec.p) < 30) play(ctx, 'snap', spec.p, 0.4); } },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 150) return;
        var f = Rg.frame(spec.p, 0), n = 9, k = haunted(spec.p[0], t), turn = Math.floor(t / 2.3) % n, u = (t / 2.3) % 1;
        for (var i = 0; i < n; i++) {
          var over = (Math.floor((Math.floor(t / 2.3) - i + n * 40) / n) % 2) ? 1 : 0; if (i === turn) over = over ? smooth(u * 3) : 1 - smooth(u * 3);
          if (k > 0.5) over = 0.5 + 0.5 * Math.sin(t * 9 + i);
          var g = Rg.child(f, [(i - (n - 1) / 2) * (w - 1.6) / (n - 1), 0, 0], -0.35 + over * 0.7, 0, 0);
          pen.part(g, 'box', [0, 1.7, 0], [0.22, 3.4, 0.3], '#a4a8c8', { m: 'metal' }); pen.part(g, 'box', [0, 3.6, 0], [0.34, 0.9, 0.36], ['#c42c46', '#3448a8', '#e8b23a', '#f6ecd2'][i % 4]);
        }
      }
    };
  });

  // the cauldron: never let it boil, and never let it not
  kind('cauldron', function (spec, ctx) {
    var r = spec.a[0], pop = 2;
    return {
      radius: 20,
      update: function (dt) { pop -= dt; if (pop < 0) { pop = 2.6 + h1(clock()) * 2; if (ears(ctx, spec.p) < 32) play(ctx, 'bubble', spec.p, 0.7); } },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 220) return;
        var f = Rg.frame(spec.p, 0), i, u;
        for (i = 0; i < 8; i++) { u = (t * (0.5 + 0.1 * (i % 4)) + i * 0.13) % 1; var a = i * 2.4 + Math.floor(t * 0.5 + i), s = 0.3 + u * 0.9; pen.part(f, 'box', [Math.cos(a) * r * 0.66, 0.1 + u * 0.3, Math.sin(a) * r * 0.66], [s, s, s], '#b8ff8a', { m: 'neon', a: u > 0.85 ? 0.3 : 0.95 }); }
        for (i = 0; i < 6; i++) { u = (t * 0.22 + i / 6) % 1; pen.part(f, 'box', [Math.sin(i * 2 + t * 0.5) * (1 + u * 2.4), u * 9, Math.cos(i * 2.3 + t * 0.4) * (1 + u * 2.4)], [1 + u * 2.4, 1 + u * 2, 1 + u * 2.4], i % 2 ? '#8affb0' : '#c88aff', { a: 0.34 * (1 - u), ry: u * 3 + i }); }
        var st = t * 1.3, sp = Rg.child(f, [Math.cos(st) * r * 0.5, 0, Math.sin(st) * r * 0.5], Math.sin(st) * 0.3, 0, -Math.cos(st) * 0.3);
        pen.part(sp, 'box', [0, 2.2, 0], [0.34, 6.0, 0.34], '#8a5a46'); pen.part(sp, 'box', [0, 5.4, 0], [0.6, 0.5, 0.6], '#6e4636');
        halo(pen, [spec.p[0], spec.p[1] + 1.4, spec.p[2]], 13 + Math.sin(t * 2), 'halog', 2);
        for (i = 0; i < 6; i++) { u = (t * 1.1 + i * 0.17) % 1; pen.part(f, 'box', [Math.cos(i * 1.05) * 2.6, -5.8 + u * 1.8, Math.sin(i * 1.05) * 2.6], [0.9 * (1 - u), 1.2 * (1 - u * 0.5), 0.9 * (1 - u)], u < 0.4 ? '#ffe08a' : '#ff8a3a', { m: 'neon', ry: u * 2 }); }
      }
    };
  });

  /* The witch's house, on the legs it hatched with: it shuffles round on the
     spot, scratches, and sits down with a bump. */
  kind('hut', function (spec, ctx) {
    var cluck = 9;
    return {
      radius: 40,
      update: function (dt, t) { cluck -= dt; if (cluck < 0) { cluck = 13 + h1(t) * 9; if (ears(ctx, spec.p) < 52) play(ctx, 'hut', spec.p, 0.8); } },
      draw: function (pen, t) {
        if (pen.away(spec.p) > 360) return;
        var u = (t * 0.05) % 1, sit = u > 0.62 && u < 0.9 ? smooth(Math.min((u - 0.62) / 0.03, (0.9 - u) / 0.05)) : 0, go = u < 0.5 ? 1 : 0;
        var yaw = Math.PI + Math.sin(t * 0.16) * 0.7, step = go ? t * 3.4 : 0, hi = 7.0 - sit * 4.2 + (go ? Math.abs(Math.sin(step)) * 0.35 : 0), f = Rg.frame(spec.p, yaw), s, k;
        for (s = -1; s <= 1; s += 2) {
          var lift = go ? Math.max(0, Math.sin(step + (s > 0 ? Math.PI : 0))) : 0, foot = [s * 2.3, 0.25 + lift * 1.6, 0.4 + lift * 0.9], knee = [s * 2.7, (hi + foot[1]) * 0.5 + 0.3, -1.5 - sit * 1.6], hip = [s * 1.9, hi + 0.2, 0.2];
          pen.rod(Rg.point(f, hip), Rg.point(f, knee), 0.95, '#e8c45a', null, 'box'); pen.rod(Rg.point(f, knee), Rg.point(f, foot), 0.6, '#ffae3a', null, 'box');
          for (k = -1; k <= 1; k++) pen.part(f, 'box', [foot[0] + k * 0.7, foot[1] - 0.05, foot[2] + 1.0], [0.44, 0.4, 2.0], '#ffae3a', { ry: k * 0.4 }); pen.part(f, 'box', [foot[0], foot[1] - 0.05, foot[2] - 0.8], [0.4, 0.4, 1.2], '#ffae3a');
        }
        var h = Rg.child(f, [0, hi, 0], Math.sin(step * 0.5) * 0.03 * go, 0, Math.sin(step) * 0.06 * go + Math.sin(t * 0.7) * 0.015);
        pen.part(h, 'box', [0, 0.5, 0], [9.6, 1.0, 9.0], '#4a3030'); pen.part(h, 'box', [0, 4.2, 0], [8.4, 6.6, 7.8], '#a8745a', { dec: 'gt_planks', dw: 1 });
        for (s = -1; s <= 1; s += 2) { pen.part(h, 'box', [s * 4.1, 4.2, 3.9], [0.8, 6.8, 0.8], '#4a3030'); pen.part(h, 'box', [s * 4.1, 4.2, -3.9], [0.8, 6.8, 0.8], '#4a3030'); pen.part(h, 'box', [s * 4.26, 4.6, 0], [0.2, 2.8, 2.8], '#ffcf6a', { dec: 'gt_win' + (s > 0 ? 1 : 3), m: 'neon', ry: s * Math.PI / 2 - (s > 0 ? 0 : 0) }); }
        pen.part(h, 'box', [-1.4, 3.1, 3.96], [2.8, 4.8, 0.3], '#6e4636', { dec: 'gt_door' }); pen.part(h, 'box', [2.0, 4.6, 3.98], [2.6, 2.6, 0.3], '#ffcf6a', { dec: 'gt_win2', m: 'neon' }); pen.part(h, 'box', [-1.4, 1.2, 5.0], [3.4, 0.4, 2.0], '#8a5a46');
        // the roof, thatched by somebody in a hurry
        for (k = 0; k < 4; k++) { var y = 7.9 + k * 1.9, w = 10.6 - k * 2.6; for (s = -1; s <= 1; s += 2) pen.part(h, 'box', [s * (w / 2 - 0.6), y, 0], [3.2, 0.9, 9.8 - k * 0.3], k % 2 ? '#6a4a9a' : '#7e5ab4', { rz: -s * 0.66, dec: 'gt_shingle', dw: 1 }); pen.part(h, 'box', [0, y - 0.1, 0], [w - 2.2, 1.9, 8.0], '#a8745a'); }
        pen.part(h, 'box', [0, 15.4, 0], [1.2, 0.8, 10.2], '#4a3030');
        pen.part(h, 'box', [2.6, 13.4, -1.6], [1.5, 5.0, 1.5], '#a05666', { dec: 'gt_brick', dw: 1, rz: -0.1 });
        pen.part(h, 'box', [0, 10.2, 4.05], [1.8, 1.8, 0.2], '#ffcf6a', { dec: 'gt_win4', m: 'neon' });
        for (k = 0; k < 4; k++) { var v = (t * 0.2 + k / 4) % 1, sm = Rg.point(h, [2.9 - v * 2, 16.4 + v * 6, -1.6 + Math.sin(t + k) * v]); pen.part(Rg.frame(sm, v * 2 + k), 'box', [0, 0, 0], [1 + v * 2, 1 + v * 1.6, 1 + v * 2], '#c8a0ff', { a: 0.5 * (1 - v) }); }
        // tail feathers, and what it thinks of you
        for (k = -1; k <= 1; k++) pen.part(Rg.child(h, [k * 1.1, 1.6, -4.4], -0.7 + Math.sin(t * 2.3 + k) * 0.1, k * 0.3, 0), 'box', [0, 1.3, -0.3], [1.0, 3.2, 0.3], k ? '#e0385a' : '#ffae3a');
      }
    };
  });

  // the broom, seeing to the path
  kind('broom', function (spec) {
    var r = spec.a[0];
    return {
      radius: 20,
      draw: function (pen, t) {
        if (pen.away(spec.p) > 150) return;
        var x = Math.sin(t * 0.3) * r, sw = Math.sin(t * 3.4), f = Rg.child(Rg.frame([spec.p[0] + x, spec.p[1], spec.p[2]], Math.cos(t * 0.3) > 0 ? Math.PI / 2 : -Math.PI / 2), [0, 0.1, 0], 0.15, sw * 0.5, sw * 0.42);
        pen.part(f, 'box', [0, 3.6, 0], [0.28, 5.4, 0.28], '#8a5a46'); pen.part(f, 'box', [0, 1.1, 0], [0.9, 0.4, 0.7], '#c42c46');
        for (var k = 0; k < 7; k++) pen.part(f, 'box', [(k - 3) * 0.17, 0.5, (k % 2) * 0.2 - 0.1], [0.18, 1.1, 0.24], k % 2 ? '#e8c45a' : '#c8a03a', { rz: (k - 3) * -0.10 });
        for (k = 0; k < 4; k++) { var u = (t * 1.2 + k * 0.25) % 1; pen.part(Rg.frame([spec.p[0] + x + sw * 1.4 + k * 0.3, spec.p[1] + 0.2 + u, spec.p[2] + k * 0.4 - 0.8], k), 'box', [0, 0, 0], [0.5, 0.06, 0.34], ['#ff8a2e', '#ffc83a', '#c46a34', '#e0385a'][k], { a: 1 - u, rx: u * 3 }); }
      }
    };
  });

  // the ferry: one passenger at a time, and never the same one back
  kind('ferry', function (spec) {
    var R0 = spec.r, pos = spec.p.slice();
    return {
      radius: 60, at: pos,
      draw: function (pen, t) {
        var a = t * 0.07, x = spec.p[0] + Math.cos(a) * R0[0], z = spec.p[2] + Math.sin(a) * R0[1];
        pos[0] = x; pos[2] = z;
        if (pen.away(pos) > 300) return;
        var f = Rg.child(Rg.frame([x, spec.p[1] + 0.15 + Math.sin(t * 1.1) * 0.08, z], Math.atan2(-Math.sin(a) * R0[0], Math.cos(a) * R0[1])), [0, 0, 0], Math.sin(t * 0.9) * 0.02, 0, Math.sin(t * 1.3) * 0.03), c = '#4a3458', s, k;
        pen.part(f, 'box', [0, 0.2, 0], [2.6, 0.5, 8.4], c); for (s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 1.5, 0.8, 0], [0.34, 1.3, 8.6], '#5e4470'); pen.part(f, 'box', [s * 0.8, 0.9, s * 0 + 4.8], [1.9, 1.3, 0.34], '#5e4470', { ry: s * 0.6 }); pen.part(f, 'box', [s * 0.8, 0.9, -4.8], [1.9, 1.3, 0.34], '#5e4470', { ry: -s * 0.6 }); }
        pen.part(f, 'box', [0, 2.6, 5.5], [0.4, 4.0, 0.4], c, { rx: -0.2 }); lantern('#8affd4')(pen, Rg.child(f, [0, 4.6, 5.9], 0, 0, 0)); halo(pen, Rg.point(f, [0, 3.7, 6.1]), 7, 'halog', 0.6);
        var pole = Math.sin(t * 0.9), q = ghost(pen, Rg.child(f, [0, 0.5, -3.2], 0, 0, 0), { aimR: [-0.9, 2.3 + pole * 0.3, 1.0], aimL: [-0.5, 1.2 + pole * 0.3, 1.3], lean: 0.1 + pole * 0.08, hat: hood, t: t }, 'blue', 0.85);
        pen.part(f, 'box', [0, 2.6, -3.3], [2.4, 3.4, 1.8], '#3a4a9a', { a: 0.8 });
        if (q) pen.rod(Rg.point(q.trunk, [-0.8, 4.6, 0.8]), Rg.point(f, [-1.9, -3.0, -3.6 - pole * 1.4]), 0.22, '#8a6a9a', null, 'box');
        pen.part(f, 'box', [0, 1.2, 1.0], [2.8, 0.3, 1.2], '#8a5a46');
        ghost(pen, Rg.child(f, [0, 0.3, 1.0], 0, 0, 0), pose(seated(1.1), { hold: 'bag', turn: Math.sin(t * 0.4) * 0.8, hat: 'bowler', t: t }), 'green', 0.66);
        for (k = 0; k < 3; k++) for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * (1.9 + k * 0.7), -0.08, -2 - k * 2.4], [0.3, 0.04, 3.4], '#9ac8ff', { a: 0.5 - k * 0.13, m: 'neon', ry: -s * 0.3 });
      }
    };
  });

  // the wreck, which still has steam up
  kind('wreck', function (spec) {
    return {
      radius: 40,
      draw: function (pen, t) {
        if (pen.away(spec.p) > 260) return;
        var s0 = spec.p[0];
        for (var i = 0; i < 9; i++) {
          var u = (t * (0.13 + 0.02 * (i % 3)) + h1(i + s0)) % 1, y = spec.p[1] - 1 + u * 8.0, top = HOME[1] + 8.06;
          if (y > top) continue;
          var w = 0.3 + 0.5 * h1(i * 3 + s0);
          pen.part(Rg.frame([spec.p[0] + Math.sin(i * 2.1) * 4 + Math.sin(t * 2 + i) * 0.3, y, spec.p[2] + Math.cos(i * 1.7) * 7], i), 'box', [0, 0, 0], [w, w, w], '#b8ffe4', { m: 'neon', a: 0.8 });
        }
        for (i = 0; i < 3; i++) { var g = { p: [spec.p[0] + i * 3 - 3, HOME[1] + 8.07 + i * 0.01, spec.p[2] + i * 5 - 5], r: Rg.rot(-Math.PI / 2, i, 0), s: 1 }, z = 22 + Math.sin(t * 0.9 + i * 2) * 4; pen.part(g, 'box', [0, 0, 0], [z, z, 0.02], '#ffffff', { a: -1, dec: 'gt_halog', m: 'neon' }); }
      }
    };
  });

  /* On the broken viaduct there is nothing.  In the water under it there is
     the whole of it, and the 3:33 going over, every half a minute or so. */
  kind('mirrortrain', function (spec) {
    var T = 27;
    return {
      radius: 90,
      draw: function (pen, t) {
        if (pen.away(spec.p) > 330) return;
        var u = (t % T) / 7.5;
        if (u > 1) return;
        var span = spec.x1 - spec.x0, head = spec.x0 + (span + 74) * u, y = spec.p[1], z = spec.p[2];
        for (var i = 0; i < 5; i++) {
          var x = head - i * 15.4, L = i ? 14 : 13;
          if (x < spec.x0 + 5 || x > spec.x1 - 5) continue;
          var g = { m: 'neon', a: 0.9 }, f = Rg.frame([x, y, z], 0);
          if (!i) { pen.part(f, 'box', [0, -3.4, 0], [L, 3.4, 3.4], '#5ae8bc', g); pen.part(f, 'box', [-4, -5.8, 0], [4.4, 3.0, 4.4], '#3ac8a0', g); pen.part(f, 'box', [4.4, -6.4, 0], [1.2, 2.8, 1.2], '#3ac8a0', g); pen.part(f, 'box', [6.7, -3.4, 0], [0.4, 2.2, 2.2], '#fff6cc', g); }
          else { pen.part(f, 'box', [0, -3.8, 0], [L, 4.6, 4.4], '#2aa890', g); for (var w = -2; w <= 2; w++) pen.part(f, 'box', [w * 2.7, -4.2, 0], [1.6, 1.6, 4.6], '#f2fff8', g); pen.part(f, 'box', [0, -6.3, 0], [L + 0.4, 0.5, 4.8], '#1f8f86', g); }
        }
      }
    };
  });

  // ================================================================ the 3:33
  /* The twist's client half (its rules are area_rules/rail_rivals/
     ghosttrain.py): the train is drawn along the ghost line from where the
     server says its smokebox has got to. */
  var Twists = global.RailTwists || (global.RailTwists = {});
  var GAP = 1.2;
  var CONSIST = [{ t: 'engine', len: 24 }, { t: 'tender', len: 10 }, { t: 'coach', len: 16.5, n: 1 }, { t: 'coach', len: 16.5, n: 2 },
                 { t: 'coach', len: 16.5, n: 3 }, { t: 'coach', len: 16.5, n: 4 }, { t: 'coach', len: 16.5, n: 5 }, { t: 'coach', len: 16.5, n: 6 }, { t: 'van', len: 14 }];
  (function () { var u = 0; CONSIST.forEach(function (c) { c.back = u + c.len / 2; u += c.len + GAP; }); })();

  /* One coach of it, its floor at 2.2 over the rails, its front at +z.
     ``near``: close enough to see who is in it. */
  function coach(pen, f, len, t, a, seed, near) {
    var g = function (x) { return { m: 'neon', a: a * (x || 1) }; }, s, i, L = len - 0.4, n = 4, w = L / n;
    pen.part(f, 'box', [0, 2.0, 0], [5.6, 0.8, L], '#1f8f86', g(1.2)); pen.part(f, 'box', [0, 8.7, 0], [6.6, 0.5, L + 0.4], '#3ac8a0', g(1.2)); pen.part(f, 'box', [0, 9.3, 0], [4.6, 0.8, L - 0.6], '#2aa890', g());
    for (s = -1; s <= 1; s += 2) {
      pen.part(f, 'box', [s * 3.05, 3.5, 0], [0.3, 2.3, L], '#2aa890', g()); pen.part(f, 'box', [s * 3.05, 8.1, 0], [0.3, 0.8, L], '#2aa890', g()); pen.part(f, 'box', [s * 3.26, 4.66, 0], [0.1, 0.22, L], '#e8fff6', g(1.5));
      for (i = 0; i < n; i++) pen.part(f, 'box', [s * 3.06, 6.2, (i + 0.5) * w - L / 2], [w - 0.7, 3.0, 0.24], '#8affd4', { m: 'neon', a: Math.min(1, a * 1.7), dec: 'gt_coach', ry: s * Math.PI / 2 });
      for (i = 0; i <= n; i++) pen.part(f, 'box', [s * 3.05, 6.2, i * w - L / 2 + (i === 0 ? 0.2 : i === n ? -0.2 : 0)], [0.34, 3.2, 0.6], '#3ac8a0', g());
      for (i = -1; i <= 1; i += 2) for (var q = -1; q <= 1; q += 2) { var wh = Rg.child(f, [s * 2.3, 1.1, i * (L / 2 - 3.0) + q * 1.3], t * 9, 0, 0); pen.part(wh, 'cyl', [0, 0, 0], [2.1, 0.4, 2.1], '#1f8f86', { rz: Math.PI / 2, m: 'neon', a: a }); if (near) pen.part(wh, 'box', [s * 0.24, 0, 0], [0.1, 1.9, 0.3], '#d8fff0', g()); }
    }
    for (i = -1; i <= 1; i += 2) pen.part(f, 'box', [0, 5.4, i * L / 2], [6.0, 6.2, 0.24], '#1f8f86', g());
    if (!near || !global.Mannequin) return;
    // leaning out, and waving for all they are worth
    for (i = 0; i < 2; i++) {
      s = (seed + i) % 2 ? 1 : -1;
      var k = (i + 0.5) * 2 + (seed % 2) - 0.0, p = Rg.child(f, [s * 2.9, 2.5, (k + 0.0) * w - L / 2], 0, s * Math.PI / 2, 0);
      ghost(pen, p, pose(global.Mannequin.wave(t * 1.2 + seed + i * 2, i ? 1 : -1), { lean: 0.5, nod: -0.3, hat: HATTED[(seed * 3 + i) % 8], sway: Math.sin(t * 3 + seed) * 0.1, t: t }), ['gold', 'green', 'rose', 'blue'][(seed + i) % 4], 0.85);
    }
  }

  function tender(pen, f, a) {
    pen.part(f, 'box', [0, 2.0, 0], [5.4, 0.8, 9.6], '#1f8f86', { m: 'neon', a: a }); pen.part(f, 'box', [0, 4.8, 0], [5.8, 4.8, 9.2], '#3ac8a0', { m: 'neon', a: a }); pen.part(f, 'box', [0, 7.5, 0.6], [4.6, 0.8, 7.0], '#0f5a58', { m: 'neon', a: a });
    for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 2.96, 4.9, 0], [0.1, 1.6, 7.0], '#f2fff8', { m: 'neon', a: 0.9, dec: 't~3 : 3 3~0c4a50~e8fff6~4.4', ry: s * Math.PI / 2 }); for (var i = -1; i <= 1; i++) pen.part(f, 'cyl', [s * 2.3, 1.1, i * 3.0], [2.1, 0.4, 2.1], '#1f8f86', { rz: Math.PI / 2, m: 'neon', a: a }); }
  }

  /* The guard's van, and on its veranda the conductor, who is not all
     there: one hand for the lantern, one for the head. */
  function van(pen, f, t, a, near) {
    pen.part(f, 'box', [0, 2.0, 0], [5.6, 0.8, 13.4], '#1f8f86', { m: 'neon', a: a }); pen.part(f, 'box', [0, 5.6, 1.8], [6.0, 6.4, 9.4], '#2aa890', { m: 'neon', a: a }); pen.part(f, 'box', [0, 9.1, 0], [6.8, 0.6, 13.8], '#3ac8a0', { m: 'neon', a: a }); pen.part(f, 'box', [0, 10.4, 2.0], [3.6, 2.0, 3.6], '#2aa890', { m: 'neon', a: a });
    for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 3.06, 6.2, 1.8], [2.6, 2.6, 0.2], '#8affd4', { m: 'neon', a: 0.9, dec: 'gt_coach', ry: s * Math.PI / 2 }); pen.part(f, 'box', [s * 2.8, 5.6, -6.4], [0.3, 6.6, 0.3], '#d8fff0', { m: 'neon', a: a }); pen.part(f, 'box', [s * 2.4, 7.8, -6.9], [0.8, 0.9, 0.3], '#ff5a4a', { m: 'neon' }); }
    pen.part(f, 'box', [0, 4.0, -6.6], [5.6, 0.3, 0.3], '#d8fff0', { m: 'neon', a: a });
    if (!near) return;
    var p = Rg.child(f, [0, 2.5, -4.9], 0, Math.PI, 0), sp = spirit(pen, p.p[1] - 1, 'blue', 0.9), inner = sp.part;
    sp.part = function (g, k, off, size, c, o) { if (k === 'rhead') return; inner.call(sp, g, k, off, size, c, o); };
    var q = person(sp, p, { ra: -2.3 + Math.sin(t * 3.2) * 0.5, rx: 0.5, aimL: [1.3, 0.9, 0.9], kit: ['vest', 'tie'], lean: 0.1, t: t });
    if (!q) return;
    lantern('#ffd86a')(pen, q.hand.r); halo(pen, Rg.point(q.hand.r, [0, -0.9, 0.2]), 6, 'halo', 0.6);
    var h = Rg.child(q.hand.l, [0, 0.5, 0.2], 0, Math.sin(t) * 0.3, 0), M = global.Mannequin;
    spirit(pen, p.p[1] - 1, 'blue', 0.95).part(h, 'rhead', [0, 0, 0], [1.46, 1.28, 1.40], '#e8d9b8');
    if (M.HATS && M.HATS.peaked) M.HATS.peaked(spirit(pen, p.p[1] - 1, 'blue', 0.95), Rg.child(h, [0, 0.64, 0], 0, 0, 0), { t: t });
  }

  /* One of its vehicles, in ``f`` (on the rails, nose toward +z). */
  function vehicle(pen, c, f, t, near) {
    var a = 0.52 + 0.05 * Math.sin(t * 5 + c.back);
    if (c.t === 'engine') phantom(pen, Rg.child(f, [0, 0, 0.6], 0, 0, 0), 1.0, t * 6, a + 0.06);
    else if (c.t === 'tender') tender(pen, f, a);
    else if (c.t === 'coach') coach(pen, f, c.len, t, a * 0.86, c.n, near);
    else van(pen, f, t, a, near);
  }

  Twists.ghosttrain = function (ctx) {
    var BELL_R = 8.0;
    var paths = {}, gates = {}, bell = null, water = 8, tarn = [0, 0], toLane = {};
    var st = { phase: 'idle', lane: 'a', due: 40, bell: 0 }, stAt = 0;
    var puffs = [], puffAt = 0, rushed = false, whistled = false, joint = 0, ticket = 0, flash = 0, popped = [], frozen = {};

    function now() { return performance.now() / 1000; }
    function load(map) {
      var extra = ((map && map.markers) || {}).extra || {}, g = extra.ghost || {};
      paths = {}; toLane = {};
      Object.keys(g.path || {}).forEach(function (k) { paths[k] = new ctx.Lane(g.path[k]); });
      gates = g.shelters || {}; bell = g.bell || null; water = g.water || 8; tarn = g.tarn || [0, 0];
      st = { phase: 'idle', lane: 'a', due: 40, bell: 0 }; stAt = now(); puffs = []; popped = [];
      NIGHT.phase = 'idle'; NIGHT.tolled = -1e9; NIGHT.gone = -1e9;
    }
    function apply(tw) {
      if (!tw.ghost) return;
      var was = st.phase;
      st = tw.ghost; stAt = now();
      hour(was);
    }
    /* Set the night by what the train is doing (also for somebody who joins
       with the bells already going). */
    function hour(was) {
      var t = clock();
      NIGHT.lane = st.lane; NIGHT.phase = st.phase; NIGHT.n = st.n || 0;
      if (st.phase !== 'idle' && NIGHT.tolled <= NIGHT.gone) NIGHT.tolled = st.phase === 'toll' ? t - Math.max(0, 10 - (st.due || 0)) : t - 11;
      if (st.phase === 'idle' && NIGHT.tolled > NIGHT.gone) NIGHT.gone = t;
      if (st.phase === 'run' && was !== 'run') { rushed = false; whistled = false; }
    }
    function head() { return st.phase === 'run' ? (st.head || 0) + (now() - stAt) * (st.speed || 66) : -1e9; }
    function due() { return st.phase === 'run' ? 0 : Math.max(0, (st.due || 0) - (now() - stAt)); }
    function ready() { return st.phase === 'idle' && st.lane === ctx.myLane() && Math.max(0, (st.bell || 0) - (now() - stAt)) <= 0 && due() > 11.5; }
    function frost(team) { return Math.max(0, ((st.hex || {})[team] || 0) - (now() - stAt)); }

    /* Where a vehicle whose middle is ``u`` down the train's own road is:
       carried on two bogies, so it swings as a coach does. */
    function place(path, u, len) {
      var s = path.length - u, a = path.at(s - len * 0.34), b = path.at(s + len * 0.34);
      var dx = a[0] - b[0], dz = a[1] - b[1], dy = a[3] - b[3];
      return { p: [(a[0] + b[0]) / 2, (a[3] + b[3]) / 2 + 0.3, (a[1] + b[1]) / 2], r: Rg.rot(-Math.atan2(dy, Math.hypot(dx, dz)), Math.atan2(dx, dz), 0), s: 1, in: s > -len / 2 && s < path.length + len / 2 };
    }

    // ------------------------------------------------------- the gates
    function gateOf(lane, d) {
      var list = gates[lane] || [];
      for (var i = 0; i < list.length; i++) if (Math.abs(d - list[i].d) <= list[i].half + 1) return list[i];
      return null;
    }
    function gateAhead(lane, d) {
      var list = gates[lane] || [];
      for (var i = 0; i < list.length; i++) if (d <= list[i].d + list[i].half - 1) return list[i];
      return null;
    }

    // ------------------------------------------------------------- draw
    function drawTrain(renderer, time, eye) {
      var path = paths[st.lane], h = head(), pen = new Rg.Pen(renderer), t = clock(), i;
      if (!path) return;
      pen.eye = eye; pen.near = true;
      var mirror = { pushRaw: function (k, x, y, z, rx, ry, rz, sx, sy, sz, c, a, sd, m, e, dec, dw) { renderer.pushRaw(k, x, 2 * water - y, z, -rx, ry, -rz, sx, sy, sz, c, a, sd, m, e, dec, dw); } };
      var deep = new Rg.Pen(mirror); deep.near = false;
      for (i = 0; i < CONSIST.length; i++) {
        var c = CONSIST[i], u = h - c.back;
        if (u < -c.len || u > path.length + c.len) continue;
        var f = place(path, u, c.len * 1);
        var d = Math.hypot(f.p[0] - eye[0], f.p[1] - eye[1], f.p[2] - eye[2]);
        if (d > 760) continue;
        vehicle(pen, c, f, t, d < 110);
        if (f.p[0] > tarn[0] && f.p[0] < tarn[1]) { deep.eye = null; vehicle(deep, c, f, t, false); }
        // its light goes along with it
        halo(pen, [f.p[0], f.p[1] + 5, f.p[2]], c.t === 'engine' ? 34 : 24, 'halog', -3);
        if (c.t === 'engine') {
          var lamp = Rg.point(f, [0, 9.0, 11.6]); halo(pen, lamp, 17 + Math.sin(t * 13) * 1.5, 'haloc', 1.0);
          for (var b = 0; b < 3; b++) pen.part(f, 'cone', [0, 7.6 - b * 0.6, 12 + 26 + b * 4], [13 + b * 9, 52 + b * 8, 9 + b * 5], '#d8fff0', { rx: -Math.PI / 2, a: 0.10 - b * 0.02, m: 'neon' });
          if (time > puffAt) { puffAt = time + 0.045; var top = Rg.point(f, [0, 12.4, 8.4]); puffs.push({ p: top, at: time, n: puffs.length % 7, s: h1(time) }); if (puffs.length > 54) puffs.shift(); }
          hearing(f.p, d, time);
        } else {
          for (var q = -1; q <= 1; q += 2) { var sl = (t * 3.1 + i * 0.37 + q * 0.2) % 1; pen.part(f, 'box', [q * 3.9, 3.4 + 2.4 * h1(i + q), (0.5 - sl) * 8], [15, 5.5, 0.02], '#ffffff', { a: -1, dec: 'gt_streak', m: 'neon', ry: q * Math.PI / 2 }); }
        }
      }
    }
    function hearing(p, d, time) {
      var A = ctx.client.audio; if (!A) return;
      if (!whistled) { whistled = true; A.play('rr_gt_whistle', { volume: 0.85 }); }
      if (!rushed && d < 62) { rushed = true; A.play('rr_gt_rush', { volume: 1 }); if (ctx.client.shake) ctx.client.shake(0.6); }
      if (time > joint && d < 210) { joint = time + 0.27; A.play('rr_gt_joint', { volume: clamp(1 - d / 230, 0.1, 0.8) }); }
    }
    function drawPuffs(renderer, time, eye) {
      if (!puffs.length) return;
      var pen = new Rg.Pen(renderer); pen.eye = eye;
      puffs = puffs.filter(function (p) { return time - p.at < 3.2; });
      puffs.forEach(function (p) {
        var k = (time - p.at) / 3.2, w = 2.0 + k * 9, f = { p: [p.p[0] + Math.sin(p.s * 40) * k * 5, p.p[1] + k * 9, p.p[2] + Math.cos(p.s * 40) * k * 5], r: Rg.rot(0, p.s * 6 + k, k), s: 1 };
        pen.part(f, 'box', [0, 0, 0], [w, w * 0.8, w], k < 0.3 ? '#d8fff0' : '#8affd4', { a: 0.34 * (1 - k), m: 'neon' });
        if (p.n === 3 && k > 0.12 && k < 0.8) {                       // (one in seven has a face)
          var g = { p: f.p, r: Rg.rot(0, Math.atan2(eye[0] - f.p[0], eye[2] - f.p[2]), 0), s: 1 };
          for (var s = -1; s <= 1; s += 2) pen.part(g, 'box', [s * w * 0.18, w * 0.1, w * 0.72], [w * 0.14, w * 0.24, 0.1], '#0a3a40', { a: 0.8 * (1 - k) });
          pen.part(g, 'box', [0, -w * 0.18, w * 0.72], [w * 0.26, w * 0.16, 0.1], '#0a3a40', { a: 0.8 * (1 - k) });
        }
      });
    }
    /* The line it is coming down lights up, a pulse at a time, toward you. */
    function drawLine(renderer, eye) {
      var path = paths[st.lane]; if (!path || st.phase === 'idle') return;
      var pen = new Rg.Pen(renderer), t = clock(), h = st.phase === 'run' ? head() : 0, step = 7, k = st.phase === 'toll' ? clamp((10 - due()) / 2, 0, 1) : 1;
      pen.eye = eye;
      for (var s = step; s < path.length - 30; s += step) {
        var u = path.length - s; if (st.phase === 'run' && u < h - 150) continue;
        var a = path.at(s), dx = a[0] - eye[0], dz = a[1] - eye[2]; if (dx * dx + dz * dz > 240 * 240) continue;
        var pulse = Math.max(0, Math.sin(u * 0.045 - t * 5.5)), f = { p: [a[0], a[3] + 0.42, a[1]], r: Rg.rot(-a[4], a[2], 0), s: 1 }, on = k * (0.35 + 0.65 * pulse * pulse);
        for (var q = -1; q <= 1; q += 2) pen.part(f, 'box', [q * 1.9, 0.2, 0], [0.24 + 0.3 * pulse, 0.10, step * 0.8], pulse > 0.8 ? '#ffffff' : '#7dffe0', { m: 'neon', a: on });
      }
      // ... and where it does not go: a light standing over every gate on it
      (gates[st.lane] || []).forEach(function (g, i) {
        var lane = ctx.lanes()[st.lane]; if (!lane) return;
        var a = lane.at(g.d), d = Math.hypot(a[0] - eye[0], a[1] - eye[2]); if (d > 420) return;
        var f = { p: [a[0], a[3], a[1]], r: Rg.rot(0, a[2], 0), s: 1 }, b = 0.5 + 0.5 * Math.sin(t * 4 + i);
        pen.part(f, 'box', [0, 46, 0], [3.0 + b, 52, 3.0 + b], '#b8ffb0', { m: 'neon', a: 0.13 * k }); pen.part(f, 'box', [0, 46, 0], [1.2, 52, 1.2], '#e8ffe0', { m: 'neon', a: 0.22 * k });
        for (var q = -1; q <= 1; q += 2) pen.part(f, 'box', [0, 0.5, q * (g.half + 1)], [8.0, 0.14, 0.5], '#b8ffb0', { m: 'neon', a: 0.9 * k });
      });
    }
    /* A cart it has been through: white, in a block of its own cold. */
    function drawFrost(renderer, team, eye, time) {
      var left = frost(team), at = left > 0 ? ctx.cartPos(team) : null; if (!at) return;
      var pen = new Rg.Pen(renderer), t = clock(), k = clamp(left / 1.2, 0, 1), f = { p: [at[0], at[3], at[1]], r: Rg.rot(-at[4], at[2], 0), s: 1 }, i; pen.eye = eye;
      pen.part(f, 'box', [0, 3.6, 0], [6.4, 6.6, 9.4], '#e6fbff', { a: 0.30 * k, m: 'glass' }); pen.part(f, 'box', [0, 3.2, 0], [5.6, 5.2, 8.4], '#bff0ff', { a: 0.34 * k, m: 'neon' });
      for (i = 0; i < 12; i++) { var a = i * TAU / 12, h = (1.6 + 2.6 * h1(i)) * k; pen.part(f, 'box', [Math.sin(a) * 3.5, h / 2, Math.cos(a) * 5.0], [0.9, h, 0.9], i % 2 ? '#ffffff' : '#bff0ff', { rz: -Math.sin(a) * 0.35, rx: Math.cos(a) * 0.35, m: 'neon', a: 0.85 }); }
      for (i = 0; i < 16; i++) { var u = (t * 0.5 + h1(i)) % 1, b = i * 2.4 + t * 0.6; pen.part(Rg.frame([at[0] + Math.cos(b) * (4 + 2 * h1(i + 3)), at[3] + 8 - u * 8, at[1] + Math.sin(b) * (4 + 2 * h1(i + 5))], b), 'box', [0, 0, 0], [0.3, 0.3, 0.3], '#ffffff', { m: 'neon', rx: t + i, a: k }); }
      halo(pen, [at[0], at[3] + 4, at[1]], 20 * k, 'haloc', 4);
    }
    function drawPops(renderer, eye, time) {
      if (!popped.length) return;
      var pen = new Rg.Pen(renderer); pen.eye = eye;
      popped = popped.filter(function (p) { return time - p.at < 1.5; });
      popped.forEach(function (p) {
        var k = (time - p.at) / 1.5; halo(pen, [p.p[0], p.p[1] + 3 + k * 6, p.p[2]], 9 + k * 16, 'halog', 0);
        for (var i = 0; i < 9; i++) { var a = i * 0.7 + k * 4; pen.part(Rg.frame([p.p[0] + Math.cos(a) * (1 + k * 6), p.p[1] + 2 + k * 9 + Math.sin(i * 2) * 2, p.p[2] + Math.sin(a) * (1 + k * 6)], a), 'box', [0, 0, 0], [0.9 * (1 - k), 0.5 * (1 - k), 0.06], '#f0e0b0', { rx: k * 9 + i }); }
      });
    }

    return {
      load: load, apply: apply,
      labels: { seance: 'Striking the seance bell' },
      held: function (why) { return why === 'shelter' ? 'UNDER THE GATE' : why === 'hexed' ? 'FROZEN WHITE' : String(why).toUpperCase(); },
      message: function (msg) {
        if (msg.k !== 'ghost') return false;
        var me = ctx.client.myTeam, mine = msg.team === me, was = st.phase, A = ctx.client.audio;
        if (msg.on === 'toll') {
          st = { phase: 'toll', lane: msg.lane, due: msg['in'] || 10, bell: 99, speed: st.speed, hex: st.hex, n: st.n }; stAt = now(); hour(was);
          var cart = (ctx.carts() || {})[me], safe = cart && gateOf(cart.lane, cart.d || 0);
          if (mine) ctx.say('ghost', safe ? 'THE 3:33! STAY UNDER THE GATE' : 'THE 3:33 IS COMING DOWN YOUR LINE', safe ? 'go' : 'bad', '', safe ? '' : 'get the cart under a lych-gate, and get off the rails');
          else ctx.say('ghost', 'THE 3:33 IS COMING FOR THEM', 'go', '', 'keep off their rails');
        } else if (msg.on === 'run') {
          st = { phase: 'run', lane: msg.lane, head: 0, speed: st.speed || 66, bell: 99, n: msg.n, hex: st.hex }; stAt = now(); hour(was);
        } else if (msg.on === 'gone') {
          if (A) A.play('rr_gt_chime', { volume: 0.5 });
        } else if (msg.on === 'bell') {
          if (A) A.play('rr_gt_seance', { volume: 0.8 });
          ctx.say('ghost', mine ? 'THE NEXT 3:33 IS YOURS NOW' : 'THE NEXT 3:33 IS THEIRS', mine ? 'bad' : 'go', '', ctx.esc(msg.by || '') + ' struck the seance bell');
          st = { phase: 'idle', lane: msg.lane, due: due(), bell: 13, speed: st.speed, n: st.n, hex: st.hex }; stAt = now(); hour(was);
        } else if (msg.on === 'hit') {
          var hex = {}; Object.keys(st.hex || {}).forEach(function (k) { hex[k] = frost(k); }); hex[msg.team] = msg['for'] || 7;
          st = { phase: st.phase, lane: st.lane, head: head(), due: due(), speed: st.speed, len: st.len, bell: st.bell, n: st.n, hex: hex }; stAt = now();
          if (A) A.play('rr_gt_hex', { volume: 0.9 });
          ctx.say('ghosthit', mine ? 'IT WENT STRAIGHT THROUGH YOUR CART' : 'IT WENT STRAIGHT THROUGH THEIR CART', mine ? 'bad' : 'go', '', mine ? 'thrown back, and frozen white' : 'they are frozen: push');
          var at = ctx.cartPos(msg.team); if (at) popped.push({ p: [at[0], at[3], at[1]], at: performance.now() / 1000 });
        } else if (msg.on === 'past') {
          if (mine) ctx.say('ghosthit', 'IT WENT BY. PUSH!', 'go', 'rr_gt_thaw', 'the draught of it has your cart moving');
        } else if (msg.on === 'ride') {
          popped.push({ p: msg.from, at: performance.now() / 1000 });
          if (String(msg.pid) === String(ctx.client.myId)) { ticket = 5.2; flash = 1; if (A) A.play('rr_gt_ticket', { volume: 1 }); ctx.say('ride', 'THE LAST STOP. ALL CHANGE', '', '', 'you were on the rails. the stairs go up to the abbey'); }
        }
        return true;
      },
      draw: function (renderer, time, dt) {
        if (!Rg) return;
        var eye = ctx.eye();
        NIGHT.ready = ready();
        drawLine(renderer, eye);
        if (st.phase === 'run') drawTrain(renderer, time, eye);
        drawPuffs(renderer, time, eye);
        drawPops(renderer, eye, time);
        ['red', 'blue'].forEach(function (team) {
          var f = frost(team) > 0;
          if (frozen[team] && !f && ctx.client.audio) ctx.client.audio.play('rr_gt_thaw', { volume: 0.6 });
          frozen[team] = f; drawFrost(renderer, team, eye, time);
        });
        // the conductor's ticket, held up in front of whoever has just been for a ride
        flash = Math.max(0, flash - dt * 1.6);
        if (ticket > 0) {
          ticket -= dt;
          var v = ctx.client.local, yaw = v.yaw || 0, pitch = v.pitch || 0, cp = Math.cos(pitch), k = clamp(Math.min(ticket, 5.2 - ticket) * 2.4, 0, 1);
          var d = [Math.sin(yaw) * cp, Math.sin(pitch), Math.cos(yaw) * cp], r = [-Math.cos(yaw), 0, Math.sin(yaw)], pen = new Rg.Pen(renderer);
          var p = [eye[0] + d[0] * 3 + r[0] * 1.05, eye[1] + d[1] * 3 - 1.15 + k * 0.45, eye[2] + d[2] * 3 + r[2] * 1.05];
          var f = { p: p, r: Rg.rot(pitch, yaw + Math.PI, Math.sin(time * 2) * 0.05 - 0.1), s: 1 };
          pen.part(f, 'box', [0, 0, 0], [0.95, 0.95, 0.02], '#ffffff', { a: -1, dec: 'gt_single', m: 'neon' });
        }
      },
      here: function (p) {
        if (!bell || Math.hypot(bell[0] - p[0], bell[2] - p[2]) > BELL_R || Math.abs(bell[1] - p[1]) > 5) return null;
        if (ready()) return { k: 'seance', text: 'Hold <b>E</b> to strike the seance bell &bull; the next 3:33 goes down their line' };
        if (st.phase !== 'idle') return { k: 'hush', text: 'The bell will not ring while the 3:33 is running' };
        if (st.lane !== ctx.myLane()) return { k: 'hush', text: 'The next 3:33 is already going down their line' };
        return { k: 'hush', text: 'The bell is still humming' };
      },
      hud: function () {
        var mine = st.lane === ctx.myLane(), cart = (ctx.carts() || {})[ctx.client.myTeam], who = mine ? 'YOUR line' : 'their line', out;
        if (st.phase === 'run') out = '<b>THE 3:33 IS RUNNING</b> down ' + who;
        else if (st.phase === 'toll') out = '<b>THE BELLS ARE TOLLING</b> &bull; the 3:33 down ' + who + ' in ' + Math.ceil(due()) + 's';
        else out = 'The 3:33: ' + (mine ? '<b>' + who + '</b>' : who) + ' in ' + Math.ceil(due()) + 's';
        if (cart && cart.lane) {
          var under = gateOf(cart.lane, cart.d || 0), ahead = under ? null : gateAhead(cart.lane, cart.d || 0);
          if (under) out += ' &bull; your cart is under ' + ctx.esc(under.name);
          else if (ahead) out += ' &bull; ' + ctx.esc(ahead.name) + ' in ' + Math.max(1, Math.round(ahead.d - ahead.half - (cart.d || 0))) + ' units';
          else out += ' &bull; no more gates: run for it';
        }
        return out;
      }
    };
  };

  // ==== arrival and picture ====
  /* Plain ones, to stand in until the real ones are made: a clock that gets
     to 3:33 and the name under it; a gate, a track and a lamp. */
  var Intro = global.AreaIntro;
  if (Intro && Intro.register) {
    var K = Intro.kit;
    Intro.register('rr_ghosttrain', {
      tagline: 'Mind the 3:33', tagAt: 5.1, tagY: 760, accent: SPECTRE,
      setup: function (rng) { return { stars: K.makeStars ? K.makeStars(rng, 90) : [] }; },
      draw: function (ctx, t) {
        var g = ctx.createLinearGradient(0, 0, 0, K.VH);
        g.addColorStop(0, '#0f1648'); g.addColorStop(1, '#3c66b8');
        ctx.fillStyle = g; ctx.fillRect(0, 0, K.VW, K.VH);
        ctx.save(); ctx.translate(800, 380);
        ctx.fillStyle = '#e8b23a'; ctx.beginPath(); ctx.arc(0, 0, 214, 0, TAU); ctx.fill();
        ctx.fillStyle = '#f6ecd2'; ctx.beginPath(); ctx.arc(0, 0, 196, 0, TAU); ctx.fill();
        ctx.fillStyle = '#1a1630'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.font = 'bold 38px Georgia, serif';
        for (var i = 0; i < 12; i++) ctx.fillText('III', Math.sin(i * TAU / 12) * 158, -Math.cos(i * TAU / 12) * 158);
        var m = (t < 3 ? 32 : 33) * TAU / 60, h = (3 + 33 / 60) * TAU / 12;
        ctx.strokeStyle = '#1a1630'; ctx.lineCap = 'round';
        ctx.lineWidth = 16; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.sin(h) * 96, -Math.cos(h) * 96); ctx.stroke();
        ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.sin(m) * 146, -Math.cos(m) * 146); ctx.stroke();
        ctx.restore();
      },
      title: function (ctx, t, d, run) {
        var k = K.seg(t, 3.2, 4.0); if (k <= 0) return;
        ctx.save(); ctx.globalAlpha = k; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        var name = ((run && run.info && run.info.name) || 'Wraithwood Halt').toUpperCase(), size = K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 96, 1200, 0.06);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 14; ctx.fillStyle = '#d8fff0'; ctx.fillText(name, 800, 672);
        ctx.restore();
      },
      cues: [[0.5, 'rr_gt_tick', 0.8], [1.5, 'rr_gt_tick', 0.8], [3.0, 'rr_gt_toll', 0.8], [4.2, 'rr_gt_whistle', 0.7]]
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('rr_ghosttrain', {
      sky: { top: '#0f1648', horizon: '#3c66b8', sun: [0.84, 0.46, 0.28], clouds: 0.4, tint: '#7484cc' },
      camera: [[-15, 9, 22], [3, 5, -6], 50],
      build: function (parts, k) {
        k.box([0, -0.4, -20], [240, 0.8, 200], '#3fa886', { st: 1 });
        k.box([0, 0.1, -20], [7, 0.3, 200], '#5a547e');
        for (var i = 0; i < 24; i++) k.box([0, 0.35, 24 - i * 4], [6, 0.3, 1.2], '#5a3c48');
        k.box([-1.9, 0.7, -20], [0.4, 0.4, 200], '#a4a8c8', { m: 'metal' }); k.box([1.9, 0.7, -20], [0.4, 0.4, 200], '#a4a8c8', { m: 'metal' });
        for (var s = -1; s <= 1; s += 2) for (var q = 0; q < 2; q++) k.box([s * 6.4, 6, -6 - q * 12], [1.4, 12, 1.4], '#4a3030');
        for (s = -1; s <= 1; s += 2) k.box([s * 4.4, 15, -12], [12, 1, 17], '#46508e', { r: [0, 0, -s * 0.72] });
        k.box([0, 11.6, -3.4], [11, 2.2, 0.5], '#f6ecd2');
        k.box([-11, 5, 2], [0.7, 10, 0.7], '#33334c', { m: 'metal' }); k.box([-11, 10.8, 2], [1.4, 1.8, 1.4], '#ffc25a', { m: 'neon' });
        k.shape('sph', [60, 52, -130], [40, 40, 6], '#fff1c2', { m: 'neon' });
      }
    });
  }
})(window);
