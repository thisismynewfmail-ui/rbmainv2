/* Little Green Days -- Last Light's UFO festival: its painted signs, its
   sounds, its moving scenery and what its infected wear
   (app/game/maps/lastlight/ufo.py builds the place and names the rigs).

   The sky is the show.  Six hundred stars go round with the viewer, with a
   galaxy, a comet, a moon and a meteor every few seconds; and somewhere over
   the crater a piece of it is missing.  The hole drifts.  Play the five notes
   on the contact stage and it lights up from the rim in, answers in the same
   five notes an octave and a half down, and puts its beam on the crater.

   What moves besides: every lamp's bloom; the landing strip's lights chasing
   up Main Street; the arrivals board clattering through its flights; the
   wall of lights and its keyboard; the Abductor, which lifts a ring of
   passengers up a green beam and thinks better of it; the saucer swing; the
   cow-rousel, whose cows are held up by nothing; the bumper saucers; tin
   martians marching along the shooting gallery; tube men with too many arms;
   the big claw; a theremin player with an audience of tumbleweed; the
   dishes on the mesa turning together, and all at once towards the ship;
   the observatory's dome and its telescope; the glyph lighting up in the
   corn; cows going up and cows coming down; a weather balloon that is a
   weather balloon and one that is not; the washing machine all the socks go
   into; the printing press; the specimens in their tanks; the dust sheet in
   the hangar, breathing; searchlights, a neon rocket that takes off every
   nine seconds, traffic on the far highway that never gets here. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, PI = Math.PI;
  var GA = global.GameAudio, T = global.Textures;

  // the town's colours, the ones that glow first
  var N = { green: '#5cff72', lime: '#b8ff4a', pink: '#ff44c4', cyan: '#46f0ff', amber: '#ffc64a', red: '#ff4a4a',
            white: '#f4f8ff', violet: '#a06aff' };
  var GLOWS = ['green', 'lime', 'pink', 'cyan', 'amber', 'red', 'white', 'violet'];
  var INK = '#14182c', CHROME = '#c3d0e4', CHROME_DARK = '#8391ac', HULL = '#39435e', WHITE = '#eef2fa';
  var ALIEN = '#58c24a', ALIEN_DARK = '#3a9338', EYE = '#0b0d16';
  // the five notes, a colour to each (the ship plays them back a good way down)
  var NOTES = [392.0, 523.25, 466.16, 698.46, 587.33];
  var KEYS = [N.pink, N.amber, N.cyan, N.green, N.violet];
  var BEAT = 0.46, REPLY = 3.4, BEAM = 6.1, LURE = 16.0;

  // ============================================================== decals
  /* Everything printed on a part here is painted once, the first time
     somebody looks at it, on a square of 128. */
  function paint(name, fn) { if (T && T.registerPainter) T.registerPainter('ufo_' + name, fn); }
  function rgba(hex, a) {
    var n = parseInt(hex.slice(1), 16);
    return 'rgba(' + ((n >> 16) & 255) + ',' + ((n >> 8) & 255) + ',' + (n & 255) + ',' + a + ')';
  }
  function dice(seed) {
    var s = seed % 2147483647;
    return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
  }
  function fill(c, colour) { c.fillStyle = colour; c.fillRect(0, 0, 128, 128); }
  function words(c, text, x, y, size, colour, font) {
    c.fillStyle = colour; c.font = (font || 'bold') + ' ' + size + 'px Verdana, sans-serif';
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText(text, x, y);
  }
  function oval(c, x, y, rx, ry, colour, turn) {
    c.fillStyle = colour; c.beginPath(); c.ellipse(x, y, rx, ry, turn || 0, 0, TAU); c.fill();
  }
  function shape(c, pts, colour) {
    c.fillStyle = colour; c.beginPath();
    pts.forEach(function (p, i) { if (i) c.lineTo(p[0], p[1]); else c.moveTo(p[0], p[1]); });
    c.closePath(); c.fill();
  }
  /* The little green man, head and shoulders, ``s`` tall, his chin at (x, y). */
  function alien(c, x, y, s, colour, eyes) {
    colour = colour || ALIEN;
    c.fillStyle = colour;
    c.beginPath();
    c.moveTo(x, y);
    c.bezierCurveTo(x - s * 0.22, y - s * 0.08, x - s * 0.52, y - s * 0.5, x - s * 0.42, y - s * 0.76);
    c.bezierCurveTo(x - s * 0.3, y - s * 1.06, x + s * 0.3, y - s * 1.06, x + s * 0.42, y - s * 0.76);
    c.bezierCurveTo(x + s * 0.52, y - s * 0.5, x + s * 0.22, y - s * 0.08, x, y);
    c.fill();
    oval(c, x - s * 0.18, y - s * 0.46, s * 0.17, s * 0.1, eyes || EYE, 0.62);
    oval(c, x + s * 0.18, y - s * 0.46, s * 0.17, s * 0.1, eyes || EYE, -0.62);
  }
  function saucer(c, x, y, w, colour, dome) {
    oval(c, x, y - w * 0.12, w * 0.24, w * 0.2, dome || '#9affc0');
    oval(c, x, y, w * 0.5, w * 0.14, colour || CHROME);
    c.fillStyle = N.amber;
    for (var k = -2; k <= 2; k++) { c.beginPath(); c.arc(x + k * w * 0.17, y + w * 0.03, w * 0.03, 0, TAU); c.fill(); }
  }

  // ---- light: soft-edged, for the ground under a lamp and the air round it
  GLOWS.forEach(function (name) {
    paint('glow_' + name, function (c) {
      var g = c.createRadialGradient(64, 64, 0, 64, 64, 63);
      g.addColorStop(0, rgba(N[name], 0.62)); g.addColorStop(0.18, rgba(N[name], 0.42));
      g.addColorStop(0.45, rgba(N[name], 0.17)); g.addColorStop(0.75, rgba(N[name], 0.045)); g.addColorStop(1, rgba(N[name], 0));
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
    });
  });
  // ---- the sky's own: the galaxy in two halves, the comet, the moon (each
  // printed on a disc, so nothing may reach the corners)
  function puff(c, x, y, r, rgb, a) {
    var d = Math.hypot(x - 64, y - 64) / 60;
    a *= Math.max(0, 1 - d * d * d);
    r = Math.min(r, Math.max(2, 63 - d * 60));
    var g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, 'rgba(' + rgb + ',' + a.toFixed(3) + ')'); g.addColorStop(1, 'rgba(' + rgb + ',0)');
    c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2);
  }
  [3, 11].forEach(function (seed, half) {
    paint('galaxy' + half, function (c) {
      var r = dice(seed * 977 + 5), k;
      for (k = 0; k < 150; k++) {
        var x = 6 + r() * 116, off = (r() + r() + r() - 1.5) * 30;
        puff(c, x, 64 + off + Math.sin(x * 0.05 + half) * 5, 9 + r() * 22,
             ['110,90,220', '70,130,220', '190,120,220', '80,190,200', '230,200,235'][Math.floor(r() * 5)],
                 0.15 * (1 - Math.abs(off) / 60));
      }
      // the rift down the middle, and dust of stars either side
      for (k = 0; k < 24; k++) {
        var dx = 12 + r() * 104;
        puff(c, dx, 64 + Math.sin(dx * 0.05 + half) * 5 + (r() - 0.5) * 9, 5 + r() * 9, '8,10,34', 0.36);
      }
      for (k = 0; k < 170; k++) {
        var sx = 4 + r() * 120, sy = 64 + (r() + r() - 1) * 40, fade = 1 - Math.pow(Math.hypot(sx - 64, sy - 64) / 60, 3);
        if (fade <= 0.05) continue;
        c.fillStyle = 'rgba(255,255,255,' + ((0.25 + r() * 0.6) * fade).toFixed(2) + ')';
        c.fillRect(sx, sy, 1, 1);
      }
    });
  });
  paint('comet', function (c) {
    // the head at the left, two tails: the dust's, broad, white and bent, and the ion's, thin, blue and straight
    var k, u, w;
    for (k = 0; k < 70; k++) {
      u = k / 70; w = 4 + u * 17;
      c.fillStyle = 'rgba(214,240,255,' + (0.3 * Math.pow(1 - u, 1.5)).toFixed(3) + ')';
      c.beginPath(); c.arc(24 + u * 92, 78 - u * 22 - Math.sin(u * 1.6) * 8, w * 0.5, 0, TAU); c.fill();
    }
    for (k = 0; k < 70; k++) {
      u = k / 70;
      c.fillStyle = 'rgba(110,180,255,' + (0.4 * (1 - u)).toFixed(3) + ')';
      c.beginPath(); c.arc(24 + u * 78, 78 - u * 50, 2.8 * (1 - u * 0.5), 0, TAU); c.fill();
    }
    var g = c.createRadialGradient(24, 78, 0, 24, 78, 15);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.3, 'rgba(214,246,255,0.75)');
    g.addColorStop(1, 'rgba(170,220,255,0)');
    c.fillStyle = g; c.fillRect(8, 62, 32, 32);
  });
  paint('moon', function (c) {
    oval(c, 64, 64, 60, 60, '#e4e6f4');
    var g = c.createRadialGradient(44, 44, 10, 64, 64, 62);
    g.addColorStop(0, 'rgba(255,255,255,0.55)'); g.addColorStop(0.7, 'rgba(190,196,226,0.12)');
    g.addColorStop(1, 'rgba(120,126,176,0.55)');
    c.fillStyle = g; c.beginPath(); c.arc(64, 64, 60, 0, TAU); c.fill();
    var r = dice(4711);
    for (var k = 0; k < 26; k++) {
      var a = r() * TAU, d = Math.sqrt(r()) * 50, s = 2 + r() * 7;
      oval(c, 64 + Math.cos(a) * d, 64 + Math.sin(a) * d, s, s, 'rgba(150,156,196,0.42)');
      oval(c, 65 + Math.cos(a) * d, 65 + Math.sin(a) * d, s * 0.8, s * 0.8, 'rgba(236,238,250,0.5)');
    }
    // two seas and a smaller one: from here they look like somebody looking back
    oval(c, 46, 56, 13, 7, 'rgba(128,134,184,0.6)', 0.6); oval(c, 82, 56, 13, 7, 'rgba(128,134,184,0.6)', -0.6);
    oval(c, 64, 88, 6, 2.4, 'rgba(128,134,184,0.5)');
  });

  // ---- floors
  paint('pad', function (c) {
    // where everybody beams in: a ring, chevrons round it, somebody's face in the middle
    fill(c, '#3a4468');
    c.strokeStyle = N.green; c.lineWidth = 5; c.beginPath(); c.arc(64, 64, 55, 0, TAU); c.stroke();
    c.strokeStyle = 'rgba(92,255,114,0.45)'; c.lineWidth = 2; c.beginPath(); c.arc(64, 64, 45, 0, TAU); c.stroke();
    for (var k = 0; k < 8; k++) {
      c.save(); c.translate(64, 64); c.rotate(k * PI / 4);
      shape(c, [[-6, -41], [0, -34], [6, -41], [6, -36], [0, -29], [-6, -36]], k % 2 ? N.green : N.lime);
      c.restore();
    }
    alien(c, 64, 84, 38, N.green, '#223050');
  });
  paint('tiles', function (c) {
    fill(c, '#cfd9ea');
    for (var y = 0; y < 8; y++) for (var x = 0; x < 8; x++) {
      c.fillStyle = (x + y) % 2 ? '#e8eef8' : '#a9dfe2';
      c.fillRect(x * 16 + 1, y * 16 + 1, 14, 14);
      if ((x * 3 + y * 5) % 11 === 0) { c.fillStyle = '#f0609e'; c.fillRect(x * 16 + 4, y * 16 + 4, 8, 8); }
    }
  });
  paint('boomerang', function (c) {
    // the pattern of 1953
    fill(c, '#d9c4e6');
    var r = dice(531), cols = ['#f0609e', '#34c8c0', '#f6d84a', '#7a48c8', '#f27a5e'];
    for (var k = 0; k < 26; k++) {
      var x = 8 + (k % 6) * 22 + r() * 8, y = 8 + Math.floor(k / 6) * 25 + r() * 10, a = r() * TAU, s = 9 + r() * 4;
      c.save(); c.translate(x, y); c.rotate(a);
      c.fillStyle = cols[k % 5];
      c.beginPath(); c.moveTo(-s, s * 0.4); c.quadraticCurveTo(0, -s * 1.1, s, s * 0.4);
      c.quadraticCurveTo(0, -s * 0.3, -s, s * 0.4); c.fill();
      c.fillStyle = '#4a3a66'; c.fillRect(-1, s * 0.6, 2, 2);
      c.restore();
    }
  });
  paint('marble', function (c) {
    var r = dice(88);
    for (var y = 0; y < 4; y++) for (var x = 0; x < 4; x++) {
      c.fillStyle = (x + y) % 2 ? '#c4cdea' : '#8d99c8'; c.fillRect(x * 32, y * 32, 32, 32);
      c.strokeStyle = 'rgba(230,236,255,0.28)'; c.lineWidth = 1;
      for (var k = 0; k < 3; k++) {
        c.beginPath(); c.moveTo(x * 32 + r() * 32, y * 32);
        c.lineTo(x * 32 + r() * 32, y * 32 + 16); c.lineTo(x * 32 + r() * 32, y * 32 + 32); c.stroke();
      }
      c.fillStyle = '#e8c86a'; c.fillRect(x * 32 - 2, y * 32 - 2, 4, 4);
    }
  });
  paint('rug', function (c) {
    // a round rug, woven by somebody who has been and come back
    c.clearRect(0, 0, 128, 128); fill(c, '#b98a5a');
    [['#8a3a4a', 62], ['#e8c86a', 55], ['#2a6a7a', 50], ['#f2e4c6', 40], ['#8a3a4a', 36],
          ['#2a3a6a', 24]].forEach(function (q) { oval(c, 64, 64, q[1], q[1], q[0]); });
    for (var k = 0; k < 12; k++) {
      c.save(); c.translate(64, 64); c.rotate(k * TAU / 12);
      shape(c, [[-6, -49], [0, -41], [6, -49]], '#f2e4c6'); c.restore();
    }
    saucer(c, 64, 62, 34, '#c3d0e4');
    shape(c, [[58, 68], [70, 68], [76, 84], [52, 84]], 'rgba(184,255,74,0.65)');
  });

  // ---- things
  paint('washer', function (c) {
    fill(c, '#eef2fa');
    c.fillStyle = '#c3cde0'; c.fillRect(0, 0, 128, 26);
    c.fillStyle = '#39435e'; c.fillRect(8, 6, 44, 14);
    words(c, 'SPIN', 30, 13, 11, N.cyan);
    for (var k = 0; k < 3; k++) oval(c, 72 + k * 18, 13, 6, 6, ['#f0609e', '#f6d84a', '#34c8c0'][k]);
    oval(c, 64, 78, 42, 42, '#8391ac'); oval(c, 64, 78, 35, 35, '#16305a');
    oval(c, 64, 84, 32, 26, '#46b8e0'); oval(c, 52, 78, 13, 7, '#f0609e', 0.6); oval(c, 76, 88, 14, 6, '#f6d84a', -0.4);
    oval(c, 66, 70, 10, 5, '#ffffff', 0.2);
    c.strokeStyle = 'rgba(255,255,255,0.6)'; c.lineWidth = 4; c.beginPath(); c.arc(64, 78, 29, 3.5, 4.6); c.stroke();
  });
  paint('socks', function (c) {
    fill(c, '#eef2fa');
    var cols = ['#f0609e', '#34c8c0', '#f6d84a', '#7a48c8', '#f27a5e', '#58c24a', '#1a2a5a'];
    for (var k = 0; k < 7; k++) {
      var x = 10 + k * 17, y = 20 + (k * 29) % 50;
      c.fillStyle = cols[k]; c.fillRect(x, y, 9, 30); c.fillRect(x, y + 24, 16, 9);
      c.fillStyle = 'rgba(255,255,255,0.75)'; c.fillRect(x, y + 5, 9, 3); c.fillRect(x, y + 11, 9, 3);
    }
    words(c, 'LEFT ONES ONLY', 64, 116, 12, '#39435e');
  });
  paint('note_socks', function (c) {
    fill(c, '#fff6c8');
    words(c, 'DRYER 3', 64, 22, 20, '#d8323f'); words(c, 'IS NOT BROKEN.', 64, 44, 13, '#1b2a35');
    words(c, 'WHATEVER GOES IN', 64, 66, 11, '#1b2a35'); words(c, 'COMES OUT', 64, 82, 11, '#1b2a35');
    words(c, 'SOMEWHERE.', 64, 102, 15, '#7a48c8');
  });
  paint('vending', function (c) {
    fill(c, '#1a2340');
    c.fillStyle = '#d8323f'; c.fillRect(0, 0, 128, 20); words(c, 'SNACKS FOR HUMANS', 64, 11, 11, '#fff');
    var cols = ['#f6d84a', '#58c24a', '#f0609e', '#46f0ff', '#f28a2e'];
    for (var y = 0; y < 5; y++) for (var x = 0; x < 4; x++) {
      c.fillStyle = cols[(x * 2 + y * 3) % 5]; c.fillRect(10 + x * 28, 26 + y * 18, 20, 12);
      c.fillStyle = 'rgba(255,255,255,0.6)'; c.fillRect(13 + x * 28, 30 + y * 18, 10, 2);
      c.fillStyle = '#8391ac'; c.fillRect(6, 39 + y * 18, 116, 2);
    }
    c.fillStyle = '#0a0e20'; c.fillRect(20, 117, 88, 9);
  });
  paint('foil', function (c) {
    fill(c, '#c9d3e6');
    var r = dice(2024);
    for (var k = 0; k < 90; k++) {
      var x = r() * 128, y = r() * 128, s = 8 + r() * 18, v = Math.floor(130 + r() * 125);
      shape(c, [[x, y], [x + s * (r() - 0.2), y + s * r()], [x + s * (r() - 0.8), y + s * r()]],
            'rgba(' + v + ',' + (v + 6) + ',' + Math.min(255, v + 22) + ',0.6)');
    }
    c.strokeStyle = 'rgba(255,255,255,0.55)'; c.lineWidth = 1;
    for (k = 0; k < 24; k++) { c.beginPath(); c.moveTo(r() * 128, r() * 128); c.lineTo(r() * 128, r() * 128); c.stroke(); }
  });
  paint('crate', function (c) {
    fill(c, '#b8925a');
    c.strokeStyle = '#7a5a32'; c.lineWidth = 8; c.strokeRect(4, 4, 120, 120);
    c.lineWidth = 3; for (var k = 1; k < 5; k++) { c.beginPath(); c.moveTo(4, k * 25.6); c.lineTo(124, k * 25.6); c.stroke(); }
    c.save(); c.translate(64, 64); c.rotate(-0.16);
    c.strokeStyle = '#8a1a1a'; c.lineWidth = 4; c.strokeRect(-52, -24, 104, 48);
    words(c, 'DEFINITELY', 0, -10, 15, '#8a1a1a'); words(c, 'NOT EVIDENCE', 0, 10, 12, '#8a1a1a'); c.restore();
  });

  // ---- papers and advertisements
  paint('paper', function (c) {
    fill(c, '#ece8d8');
    words(c, 'THE GAZETTE', 64, 13, 15, '#1b1b1b', '900'); c.fillStyle = '#1b1b1b'; c.fillRect(6, 23, 116, 2);
    words(c, 'STILL NOTHING', 64, 36, 13, '#1b1b1b'); c.fillStyle = '#8a8a8a'; c.fillRect(8, 46, 52, 38);
    saucer(c, 34, 62, 34, '#d8d8d8', '#bbb');
    for (var k = 0; k < 11; k++) { c.fillStyle = 'rgba(40,40,40,0.55)'; c.fillRect(66, 47 + k * 7, 54 - (k * 13) % 17, 3);
      if (k > 5) c.fillRect(8, 50 + k * 7, 50 - (k * 7) % 13, 3); }
  });
  paint('frontpage', function (c) {
    fill(c, '#f2eee0');
    words(c, 'THE DRY HARROW', 64, 11, 10, '#1b1b1b'); words(c, 'GAZETTE', 64, 26, 20, '#1b1b1b', '900');
    c.fillStyle = '#1b1b1b'; c.fillRect(6, 38, 116, 2);
    words(c, 'THEY CAME BACK', 64, 52, 14, '#d8323f'); words(c, 'FOR THE PIE', 64, 68, 16, '#d8323f');
    c.fillStyle = '#30364e'; c.fillRect(24, 80, 80, 42); saucer(c, 64, 98, 48);
    shape(c, [[56, 104], [72, 104], [82, 122], [46, 122]], 'rgba(184,255,74,0.6)');
  });
  paint('ad_hats', function (c) {
    fill(c, '#3a2a6a');
    words(c, 'THEY CAN HEAR', 64, 14, 12, '#f6d84a'); words(c, 'YOU THINKING', 64, 30, 14, '#ffffff');
    oval(c, 64, 92, 24, 26, '#e8d9b8'); shape(c, [[34, 82], [64, 38], [94, 82]], '#d8e2f4');
    shape(c, [[50, 74], [64, 38], [70, 78]], '#9fb0cc'); c.fillStyle = '#c3d0e4'; c.fillRect(30, 80, 68, 6);
    words(c, 'NOT ANY MORE', 64, 121, 12, N.lime);
  });
  paint('ad_suits', function (c) {
    fill(c, '#f2e4c6');
    words(c, 'FITS ALL', 38, 18, 13, '#1b2a35'); words(c, 'SPECIES', 38, 34, 14, '#d8323f');
    c.fillStyle = ALIEN; c.fillRect(74, 52, 34, 46); c.fillRect(64, 54, 9, 36); c.fillRect(109, 54, 9, 36);
    c.fillRect(76, 98, 13, 26); c.fillRect(93, 98, 13, 26);
    alien(c, 91, 56, 48); c.fillStyle = '#1b2a35'; c.fillRect(88, 58, 6, 20);
    words(c, '2 LEGS  $20', 38, 74, 11, '#1b2a35'); words(c, '3 LEGS  $28', 38, 90, 11, '#1b2a35');
    words(c, '4+  ASK', 38, 106, 11, '#1b2a35');
  });
  paint('banner_aa', function (c) {
    fill(c, '#1f5a6a');
    c.save(); c.scale(0.36, 1); words(c, 'IT IS NOT YOUR FAULT', 178, 40, 27, '#ffffff');
    words(c, 'TUESDAYS AT 7   HOME BY 9 (WE THINK)', 178, 84, 16, '#ffc64a'); c.restore();
    c.fillStyle = '#ffc64a'; c.fillRect(0, 0, 128, 6); c.fillRect(0, 122, 128, 6);
  });
  paint('lost_time', function (c) {
    fill(c, '#fff6e0');
    words(c, 'LOST', 64, 22, 26, '#d8323f'); words(c, 'four hours', 64, 48, 16, '#1b2a35');
    words(c, 'near the reservoir', 64, 66, 12, '#1b2a35');
    words(c, 'if found', 64, 88, 12, '#1b2a35'); words(c, 'KEEP THEM', 64, 106, 16, '#1f8a7a');
  });
  paint('rates', function (c) {
    fill(c, '#14182c');
    words(c, "TODAY'S RATES", 64, 16, 14, N.lime);
    [['1 EARTH DOLLAR', '0.0004 ZORB'], ['1 COW', '12 ZORB'], ['1 SLICE OF PIE', '900 ZORB']].forEach(function (r, i) {
      words(c, r[0], 64, 42 + i * 30, 11, '#eef2fa'); words(c, r[1], 64, 55 + i * 30, 12, N.amber);
    });
  });

  // ---- the museum: what it has to show, all of it out of focus
  function blurry(c, sky, ground, fn) {
    var g = c.createLinearGradient(0, 0, 0, 128);
    g.addColorStop(0, sky[0]); g.addColorStop(1, sky[1]); c.fillStyle = g; c.fillRect(0, 0, 128, 128);
    if (ground) { c.fillStyle = ground; c.fillRect(0, 92, 128, 36); }
    // out of focus: the same thing drawn a dozen times, a little off
    for (var k = 0; k < 12; k++) {
      var a = k * 2.4, d = 1 + k * 0.42;
      c.save(); c.globalAlpha = 0.17; c.translate(Math.cos(a) * d, Math.sin(a) * d * 0.7); fn(c); c.restore();
    }
    c.globalAlpha = 1;
    c.strokeStyle = '#f6f4ec'; c.lineWidth = 9; c.strokeRect(4, 4, 120, 120);
    c.fillStyle = '#f6f4ec'; c.fillRect(0, 110, 128, 18);
  }
  paint('photo0', function (c) {
    blurry(c, ['#8fb0c8', '#d8d2b8'], '#7a8a5a', function (c) { saucer(c, 66, 50, 62, '#5a6478', '#7a8a98'); });
    words(c, 'EXHIBIT A: HUBCAP?', 64, 118, 10, '#30344a');
  });
  paint('photo1', function (c) {
    blurry(c, ['#5a7a5a', '#9ab088'], '#4a5a38', function (c) {
      c.fillStyle = '#4a3222'; c.fillRect(52, 40, 24, 40); c.fillRect(56, 24, 16, 18); c.fillRect(42, 44, 10, 32);
      c.fillRect(76, 42, 10, 30);
      c.fillRect(48, 78, 12, 26); c.fillRect(68, 78, 14, 24);
    });
    words(c, 'WRONG FESTIVAL', 64, 118, 11, '#30344a');
  });
  paint('photo2', function (c) {
    blurry(c, ['#101a44', '#3a5a7a'], '#26402a', function (c) {
      c.fillStyle = 'rgba(184,255,74,0.8)'; c.beginPath(); c.moveTo(54, 8); c.lineTo(74, 8); c.lineTo(100, 100); c.lineTo(28, 100);
      c.fill();
      c.fillStyle = '#f4efe6'; c.fillRect(48, 52, 30, 16); c.fillRect(76, 46, 12, 12); c.fillStyle = '#1e1a18';
      c.fillRect(54, 52, 9, 9); c.fillRect(68, 58, 8, 10);
      c.fillRect(50, 68, 4, 12); c.fillRect(58, 68, 4, 12); c.fillRect(68, 68, 4, 12); c.fillRect(74, 68, 4, 12);
    });
    words(c, 'SHE CAME BACK TALLER', 64, 118, 9, '#30344a');
  });
  paint('photo3', function (c) {
    blurry(c, ['#a8b8c8', '#c8d0d8'], '#6a90a8', function (c) {
      c.strokeStyle = '#2a3a34'; c.lineWidth = 9;
      c.beginPath(); c.arc(40, 96, 13, PI, 0); c.stroke(); c.beginPath(); c.arc(68, 96, 10, PI, 0); c.stroke();
      c.beginPath(); c.moveTo(94, 98); c.lineTo(94, 58); c.lineTo(108, 54); c.stroke();
    });
    words(c, 'ALSO NOT A LOG', 64, 118, 11, '#30344a');
  });
  paint('photo4', function (c) {
    blurry(c, ['#c8a878', '#e0c8a0'], '#8a6a4a',
          function (c) { alien(c, 64, 88, 62, '#6a9a5a', '#20302a'); c.fillStyle = '#6a9a5a'; c.fillRect(48, 84, 32, 30); });
    words(c, 'MY UNCLE, 1953', 64, 118, 11, '#30344a');
  });
  [['WHY HERE?', 'WHY PIE?'], ['ASK THE', 'COW AGAIN'], ['ALL OF IT', 'CONNECTS']].forEach(function (t, k) {
    paint('note' + k, function (c) {
      fill(c, ['#f6e27a', '#a8ecc0', '#f6b0cc'][k]);
      words(c, t[0], 64, 44, 24, '#1b2a55'); words(c, t[1], 64, 78, 22, '#d8323f');
      c.strokeStyle = '#d8323f'; c.lineWidth = 4; c.beginPath(); c.ellipse(64, 78, 58, 18, -0.05, 0, TAU); c.stroke();
    });
  });
  paint('footprint', function (c) {
    fill(c, '#7a5a42');
    oval(c, 70, 64, 46, 27, '#4a3426'); oval(c, 74, 64, 40, 21, '#3a281c');
    for (var k = 0; k < 3; k++) { oval(c, 18 + k * 2, 36 + k * 28, 17, 11, '#4a3426');
      oval(c, 19 + k * 2, 36 + k * 28, 13, 8, '#3a281c'); }
    words(c, 'LEFT', 76, 64, 13, '#8a6a4e');
  });
  paint('tickets', function (c) {
    fill(c, '#14182c'); words(c, 'ADULTS  $6', 64, 24, 15, N.amber); words(c, 'BELIEVERS  $4', 64, 48, 14, N.green);
    words(c, 'SCEPTICS  $12', 64, 72, 14, N.pink); words(c, 'VISITORS FREE', 64, 96, 13, N.cyan);
    words(c, '(show ID or glow)', 64, 114, 9, '#eef2fa');
  });
  paint('giftshop', function (c) { fill(c, '#3a1a5a'); c.save(); c.scale(0.5, 1); words(c, 'EXIT THROUGH THE', 128, 40, 25, N.lime);
      words(c, 'GIFT SHOP   (SO IS THE ENTRANCE)', 128, 86, 13, '#fff'); c.restore(); });
  paint('donate', function (c) { fill(c, '#d8b24a'); words(c, 'DONATIONS', 64, 40, 18, '#1b2a35');
      words(c, 'any planet', 64, 78, 15, '#1b2a35'); });
  paint('showtimes', function (c) {
    fill(c, '#5a1a3a'); c.save(); c.scale(0.4, 1); words(c, 'THE AUTOPSY', 160, 30, 34, '#fff');
    words(c, '11   1   3   AND ALL NIGHT', 160, 70, 20, N.amber); words(c, 'HE IS FINE.  HE LIKES IT.', 160, 104, 18, N.green);
    c.restore();
  });

  // ---- area whatever
  paint('seal', function (c) {
    fill(c, '#dfe6f2'); oval(c, 64, 64, 60, 60, '#1a2a5a'); oval(c, 64, 64, 54, 54, '#d8b24a'); oval(c, 64, 64, 51, 51, '#1a2a5a');
    alien(c, 64, 92, 46, '#8ad2a0', '#0b0d16');
    c.fillStyle = '#d8323f'; c.fillRect(30, 60, 68, 10); words(c, 'NO COMMENT', 64, 65.5, 9, '#fff');
    c.save(); c.translate(64, 64);
    'AREA WHATEVER * EST. NEVER *'.split('').forEach(function (ch, i) { c.save(); c.rotate(-1.35 + i * TAU / 28);
        words(c, ch, 0, -43, 9, '#f2e4c6'); c.restore(); });
    c.restore();
  });
  paint('map', function (c) {
    fill(c, '#0e2a3a'); c.strokeStyle = 'rgba(70,240,255,0.22)'; c.lineWidth = 1;
    for (var k = 0; k < 9; k++) { c.beginPath(); c.moveTo(k * 16, 0); c.lineTo(k * 16, 128); c.moveTo(0, k * 16);
      c.lineTo(128, k * 16); c.stroke(); }
    c.strokeStyle = N.cyan; c.lineWidth = 3; c.strokeRect(10, 66, 34, 34); c.strokeRect(14, 24, 14, 42);
    c.strokeRect(30, 26, 26, 36); c.strokeRect(62, 24, 56, 72);
    c.fillStyle = '#7a8aa0'; c.fillRect(66, 40, 48, 36); words(c, '[ BOAT ]', 90, 58, 11, '#0e2a3a');
    oval(c, 27, 83, 5, 5, N.red); words(c, 'YOU ARE NOT HERE', 64, 113, 12, N.red); words(c, 'AREA WHATEVER', 64, 12, 12, N.cyan);
  });
  paint('socks_found', function (c) {
    fill(c, '#fff6c8'); words(c, 'RECOVERED SOCKS', 64, 30, 13, '#d8323f'); words(c, '1953 - NOW', 64, 56, 16, '#1b2a35');
    words(c, 'ALL LEFT', 64, 84, 20, '#7a48c8'); words(c, 'do not try them on', 64, 108, 10, '#1b2a35');
  });
  ['GARY', 'LINDA', 'GARY AGAIN', 'A LAMP', 'GARY'].forEach(function (who, k) {
    paint('human' + k, function (c) {
      fill(c, ['#a8d8e0', '#f2c8b0', '#d8c0ec', '#f2e4a8', '#b8e0b0'][k]);
      if (k === 3) { shape(c, [[44, 30], [84, 30], [96, 62], [32, 62]], '#f6d84a'); c.fillStyle = '#7a5335';
        c.fillRect(60, 62, 8, 30); c.fillRect(46, 90, 36, 7); }
      else {
        c.fillStyle = '#6a5a48'; c.fillRect(34, 72, 60, 30); c.fillStyle = '#e8d9b8'; c.fillRect(46, 28, 36, 40);
        c.fillRect(56, 66, 16, 8);
        if (k === 1) { c.fillStyle = '#8a4a24'; c.fillRect(40, 20, 48, 14); c.fillRect(38, 26, 9, 40); c.fillRect(81, 26, 9, 40); }
        if (k === 2) { shape(c, [[40, 34], [64, 6], [88, 34]], '#c3d0e4'); }
        if (k === 4) { c.fillStyle = '#d8323f'; c.fillRect(44, 20, 40, 12); c.fillRect(44, 30, 54, 5); }
      }
      c.fillStyle = '#1b2a35'; c.fillRect(0, 102, 128, 26); words(c, who, 64, 115, 15, N.amber);
    });
  });

  // ---- the corn, a stand of it, over a colour of its own
  paint('corn', function (c) {
    var r = dice(1953), k;
    fill(c, 'rgba(22,48,22,0.55)');
    for (k = 0; k < 15; k++) {
      var x = 4 + k * 8.6 + r() * 3, col = ['#7cc25a', '#5fa548', '#8fd268', '#4c8c3c'][k % 4];
      c.fillStyle = col; c.fillRect(x, 0, 3.2, 128);
      for (var j = 0; j < 5; j++) {                       // leaves, folded over
        var y = 8 + j * 25 + r() * 10, d = r() < 0.5 ? -1 : 1, l = 12 + r() * 9;
        c.strokeStyle = j % 2 ? '#a4e07c' : '#6cb04e'; c.lineWidth = 3;
        c.beginPath(); c.moveTo(x + 1.5, y); c.quadraticCurveTo(x + d * l * 0.6, y - 12, x + d * l, y + 9); c.stroke();
      }
      if (k % 3 === 0) { oval(c, x + 4, 46 + r() * 26, 4, 10, '#f2d25a'); oval(c, x + 6, 52 + r() * 20, 3, 9, '#5fa548'); }
    }
  });

  // ---- the midway
  paint('rink', function (c) {
    fill(c, '#2a2458');
    var r = dice(66);
    for (var k = 0; k < 70; k++) { c.fillStyle = 'rgba(255,255,255,' + (0.3 + r() * 0.6).toFixed(2) + ')';
      var q = r() < 0.12 ? 3 : 1; c.fillRect(r() * 128, r() * 128, q, q); }
    oval(c, 28, 36, 15, 15, '#f27a5e'); c.strokeStyle = '#f6d84a'; c.lineWidth = 4; c.beginPath();
    c.ellipse(28, 36, 25, 7, -0.4, 0, TAU); c.stroke();
    oval(c, 98, 90, 19, 19, '#34c8c0'); oval(c, 92, 84, 5, 5, '#1f8f8a'); oval(c, 104, 96, 7, 6, '#1f8f8a');
    oval(c, 92, 26, 7, 7, '#f0609e'); oval(c, 38, 98, 9, 9, '#f6d84a');
  });
  paint('plush', function (c) {
    fill(c, 'rgba(255,255,255,0.12)');
    oval(c, 42, 60, 20, 13, EYE, 0.55); oval(c, 86, 60, 20, 13, EYE, -0.55); oval(c, 36, 54, 4, 3, '#fff');
    oval(c, 80, 54, 4, 3, '#fff');
    c.strokeStyle = EYE; c.lineWidth = 4; c.beginPath(); c.arc(64, 84, 10, 0.3, PI - 0.3); c.stroke();
  });
  paint('contest', function (c) {
    fill(c, '#3a1a6a');
    for (var k = 0; k < 16; k++) { c.save(); c.translate(64, 70); c.rotate(k * TAU / 16);
      shape(c, [[0, 0], [-10, -120], [10, -120]], k % 2 ? '#5a2a9a' : '#3a1a6a'); c.restore(); }
    c.save(); c.scale(0.46, 1); words(c, 'BEST ALIEN COSTUME', 139, 24, 21, N.lime);
    words(c, 'FIRST PRIZE: A RIDE HOME', 139, 46, 13, '#fff'); c.restore();
    alien(c, 64, 116, 58); alien(c, 28, 122, 34, '#f0609e'); alien(c, 100, 122, 34, '#34c8c0');
  });
  paint('tshirt', function (c) {
    c.clearRect(0, 0, 128, 128);
    words(c, 'I', 26, 40, 30, '#1b2a35', '900');
    shape(c, [[64, 66], [40, 40], [44, 24], [56, 22], [64, 32], [72, 22], [84, 24], [88, 40]], '#d8323f');
    words(c, 'EARTH', 64, 92, 29, '#1b2a35', '900');
  });
  // tin martians, two steps to each of three kinds, in squares
  [[['..1..1..', '...11...', '.111111.', '11.11.11', '11111111', '1.1111.1', '1.1..1.1', '...11...'],
          ['..1..1..', '1..11..1', '1111111.', '11.11.11', '11111111', '.111111.', '..1..1..', '.1....1.']],
   [['...11...', '..1111..', '.111111.', '11.11.11', '11111111', '..1..1..', '.1.11.1.', '1.1..1.1'],
         ['...11...', '..1111..', '.111111.', '11.11.11', '11111111', '.1.11.1.', '1......1', '.1....1.']],
   [['..1111..', '.111111.', '11111111', '1..11..1', '11111111', '...11...', '..1111..', '11....11'],
         ['..1111..', '.111111.', '11111111', '1..11..1', '11111111', '..1111..', '.11..11.', '..1..1..']]].forEach(function (pair,
       kind) {
    pair.forEach(function (rows, step) {
      paint('martian' + (kind * 2 + step), function (c) {
        c.clearRect(0, 0, 128, 128);
        c.fillStyle = [N.green, N.pink, N.amber][kind];
        rows.forEach(function (row, y) { row.split('').forEach(function (b, x) {
                if (b === '1') c.fillRect(4 + x * 15, 4 + y * 15, 14, 14); }); });
      });
    });
  });
  // boards with a hole for your face: a family of them, and a strong one
  paint('faces0', function (c) {
    fill(c, '#7a48c8'); for (var k = 0; k < 20; k++) { c.fillStyle = 'rgba(255,255,255,0.7)';
      c.fillRect((k * 37) % 128, (k * 53) % 70, 2, 2); }
    [[30, 62, 1.0], [68, 46, 1.35], [102, 70, 0.8]].forEach(function (p, i) {
      var s = p[2]; c.fillStyle = [N.lime, ALIEN, '#34c8c0'][i]; c.fillRect(p[0] - 13 * s, p[1] + 12 * s, 26 * s, 60);
      c.fillRect(p[0] - 22 * s, p[1] + 14 * s, 8 * s, 30 * s); c.fillRect(p[0] + 14 * s, p[1] + 14 * s, 8 * s, 30 * s);
      oval(c, p[0], p[1], 19 * s, 21 * s, [N.lime, ALIEN, '#34c8c0'][i]); oval(c, p[0], p[1] + 1, 11 * s, 13 * s, '#140c24');
    });
    words(c, 'BE ONE OF US', 64, 118, 14, '#fff');
  });
  paint('faces1', function (c) {
    fill(c, '#f27a5e'); saucer(c, 64, 30, 70); shape(c, [[50, 38], [78, 38], [104, 118], [24, 118]], 'rgba(184,255,74,0.6)');
    c.fillStyle = '#f4efe6'; c.fillRect(40, 66, 48, 26); c.fillStyle = '#1e1a18'; c.fillRect(48, 68, 13, 12);
    c.fillRect(70, 76, 12, 12); for (var k = 0; k < 4; k++) { c.fillStyle = '#f4efe6'; c.fillRect([42, 52, 72, 82][k], 90, 5, 14); }
    oval(c, 96, 62, 15, 16, '#f4efe6'); oval(c, 96, 62, 10, 11, '#140c24'); words(c, 'BE THE COW', 64, 121, 13, '#1b2a35');
  });

  // ---- the sign-writer's alphabet: a dark plate with the letter cut out of it, so that
  // whatever colour is behind shines through -- one plate a letter for every sign in town
  'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'.split('').forEach(function (ch) {
    paint('l_' + ch, function (c) {
      fill(c, INK);
      c.strokeStyle = 'rgba(120,136,190,0.28)'; c.lineWidth = 3; c.strokeRect(3, 3, 122, 122);
      c.save(); c.globalCompositeOperation = 'destination-out';
      c.font = '900 104px Verdana, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
      var w = c.measureText(ch).width, k = Math.min(1.2, 104 / w);
      c.translate(64, 70); c.scale(k, 1); c.fillStyle = '#fff'; c.fillText(ch, 0, 0);
      c.restore();
    });
  });

  // ---- the south side
  paint('visitor', function (c) {
    fill(c, '#5a5a78'); c.strokeStyle = N.green; c.lineWidth = 5; c.strokeRect(6, 6, 116, 116);
    alien(c, 64, 92, 62, N.green, '#5a5a78'); words(c, 'REAL ONES ONLY', 64, 110, 11, '#eef2fa');
  });
  paint('ad_air', function (c) {
    fill(c, '#14406a'); words(c, 'AIR  $2', 64, 26, 24, N.amber); words(c, 'you will want some', 64, 48, 11, '#fff');
    words(c, 'NEXT AIR:', 64, 78, 14, N.cyan); words(c, '4 LIGHT YEARS', 64, 100, 14, N.cyan);
  });
  paint('keys', function (c) {
    fill(c, '#7a5335');
    for (var y = 0; y < 3; y++) for (var x = 0; x < 6; x++) { c.fillStyle = '#d8b24a'; c.fillRect(13 + x * 18, 14 + y * 36, 5, 5);
      if ((x * 3 + y) % 5) { c.fillRect(14 + x * 18, 20 + y * 36, 3, 14); c.fillStyle = [N.pink, N.cyan, N.lime][y];
      c.fillRect(10 + x * 18, 30 + y * 36, 11, 9); } }
    words(c, 'CHECK OUT BY 11 AM OR DAWN', 64, 122, 7, '#fff');
  });
  paint('tv', function (c) {
    fill(c, '#0c1a30'); var r = dice(77);
    for (var k = 0; k < 420; k++) { var v = Math.floor(r() * 200); c.fillStyle = 'rgba(' + v + ',' + v + ',' + (v + 30) + ',0.8)';
      c.fillRect(r() * 128, r() * 128, 4, 2); }
    alien(c, 64, 102, 74, 'rgba(120,255,160,0.62)', '#0c1a30');
  });
  [['WELCOME TO', 'DRY HARROW', 'POP. 1953'], ['WE HAVE', 'NOTHING', 'TO HIDE']].forEach(function (t, k) {
    paint('welcome' + k, function (c) {
      var g = c.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, '#1a2a6a'); g.addColorStop(1, '#f28a5e'); c.fillStyle = g;
      c.fillRect(0, 0, 128, 128);
      shape(c, [[0, 128], [0, 102], [30, 90], [60, 104], [96, 86], [128, 100], [128, 128]], '#6a2a4a');
      words(c, t[0], 64, 22, 14, '#fff'); words(c, t[1], 64, 46, 17, k ? N.pink : N.lime, '900');
      words(c, t[2], 64, 70, 13, k ? N.pink : '#fff');
      if (k) alien(c, 98, 122, 38); else saucer(c, 34, 92, 36);
    });
  });
  paint('ticket', function (c) { fill(c, '#f6e27a'); words(c, 'BIGFOOT', 64, 40, 24, '#1b2a35');
      words(c, 'DAYS', 64, 66, 22, '#1b2a35'); words(c, 'NEXT SAT', 64, 98, 20, '#d8323f'); });
  paint('fine', function (c) { fill(c, '#f6e27a'); words(c, 'PARKING', 64, 30, 22, '#1b2a35');
      words(c, 'VIOLATION', 64, 54, 18, '#1b2a35'); words(c, '$40', 64, 84, 28, '#d8323f');
  words(c, 'EARTH', 64, 110, 16, '#1b2a35'); });

  // ---- the north-east, the mesa
  paint('scope', function (c) {
    fill(c, '#06180e'); c.strokeStyle = 'rgba(92,255,114,0.25)'; c.lineWidth = 1;
    for (var k = 1; k < 8; k++) { c.beginPath(); c.moveTo(k * 16, 0); c.lineTo(k * 16, 128); c.moveTo(0, k * 16);
      c.lineTo(128, k * 16); c.stroke(); }
    c.strokeStyle = N.green; c.lineWidth = 4; c.beginPath();
    for (var x = 0; x <= 128; x += 2) {
      var y = 64 + Math.sin(x * 0.18) * 14 * Math.exp(-Math.pow((x - 64) / 34, 2)) * 2.6 + Math.sin(x * 0.7) * 2;
    if (x) c.lineTo(x, y); else c.moveTo(x, y); } c.stroke();
  });
  paint('heard', function (c) {
    fill(c, '#eef2fa'); c.save(); c.scale(0.36, 1); words(c, 'THINGS WE HAVE HEARD: WIND', 178, 34, 22, '#1b2a35');
    words(c, 'A TAXI FIRM, THE FRIDGE, WIND', 178, 66, 20, '#1b2a35');
    words(c, 'FIVE NOTES (WHO KEEPS DOING THAT)', 178, 98, 17, '#d8323f'); c.restore();
  });
  paint('landing', function (c) {
    fill(c, '#5a5a78'); c.strokeStyle = '#eef2fa'; c.lineWidth = 6; c.beginPath(); c.arc(64, 64, 56, 0, TAU); c.stroke();
    c.strokeStyle = N.lime; c.lineWidth = 3; c.setLineDash([9, 7]); c.beginPath(); c.arc(64, 64, 45, 0, TAU); c.stroke();
    c.setLineDash([]);
    words(c, 'U', 64, 66, 66, '#eef2fa', '900'); words(c, 'EITHER WAY UP', 64, 104, 8, N.lime);
  });
  paint('forecast', function (c) {
    fill(c, '#2a5ab0'); c.save(); c.scale(0.3, 1);
    ['MON', 'TUE', 'WED', 'THU'].forEach(function (d, i) { words(c, d, 54 + i * 106, 18, 20, '#fff'); });
    c.restore();
    oval(c, 16, 58, 9, 9, '#f6d84a'); oval(c, 48, 58, 9, 9, '#f6d84a'); saucer(c, 80, 58, 24); oval(c, 112, 58, 9, 9, '#f6d84a');
    c.save(); c.scale(0.34, 1); words(c, 'DRY', 47, 92, 20, '#fff'); words(c, 'DRY', 141, 92, 20, '#fff');
    words(c, 'SWAMP GAS', 235, 92, 17, N.lime); words(c, 'DRY', 329, 92, 20, '#fff'); c.restore();
  });
  paint('notufo', function (c) { c.clearRect(0, 0, 128, 128); words(c, 'NOT A', 64, 34, 34, '#d8323f', '900');
      words(c, 'UFO', 64, 86, 54, '#d8323f', '900'); });
  paint('cloth', function (c) {
    fill(c, '#d6cfc0'); var r = dice(19);
    for (var k = 0; k < 22; k++) { c.strokeStyle = k % 2 ? 'rgba(120,110,90,0.35)' : 'rgba(255,255,255,0.45)';
      c.lineWidth = 2 + r() * 5; var x = r() * 128; c.beginPath(); c.moveTo(x, 0);
    c.quadraticCurveTo(x + (r() - 0.5) * 40, 64, x + (r() - 0.5) * 30, 128); c.stroke(); }
    c.strokeStyle = 'rgba(90,80,60,0.5)'; c.lineWidth = 1;
    for (k = 0; k < 4; k++) { c.beginPath(); c.moveTo(0, 16 + k * 32); c.lineTo(128, 16 + k * 32); c.stroke(); }
  });
  // ---- what the infected wear: the suit's zip, the badge, the hide, the shirt
  paint('suitfront', function (c) {
    c.clearRect(0, 0, 128, 128); c.fillStyle = '#1b2a35'; c.fillRect(60, 0, 8, 128); c.fillStyle = '#c3d0e4';
    c.fillRect(63, 0, 2, 128); c.fillRect(58, 22, 12, 8);
    c.strokeStyle = 'rgba(20,60,20,0.6)'; c.lineWidth = 3;
    for (var k = 0; k < 4; k++) { c.beginPath(); c.arc(64, 34 + k * 26, 34, 0.35, PI - 0.35); c.stroke(); }
  });
  paint('truth', function (c) { c.clearRect(0, 0, 128, 128); saucer(c, 64, 34, 70, '#eef2fa');
      words(c, 'I WANT', 64, 74, 26, '#eef2fa', '900'); words(c, 'A NAP', 64, 104, 28, '#eef2fa', '900'); });
  paint('cowhide', function (c) {
    fill(c, '#f4efe6'); var r = dice(404);
    for (var k = 0; k < 9; k++) { var x = r() * 128, y = r() * 128, s = 9 + r() * 15; oval(c, x, y, s, s * 0.7, '#1e1a18', r() * 3);
      oval(c, x + s * 0.6, y + 4, s * 0.6, s * 0.5, '#1e1a18', r() * 3); }
  });
  // ---- notices
  paint('lostcow', function (c) {
    fill(c, '#fff6e0'); words(c, 'LOST', 64, 18, 26, '#d8323f', '900');
    c.fillStyle = '#f4efe6'; c.fillRect(36, 46, 50, 24); c.fillRect(80, 38, 18, 16); c.fillStyle = '#1e1a18';
    c.fillRect(44, 46, 14, 12); c.fillRect(66, 54, 14, 12); c.fillRect(82, 42, 4, 4);
    for (var k = 0; k < 4; k++) { c.fillStyle = '#f4efe6'; c.fillRect([38, 48, 70, 80][k], 68, 5, 12); }
    c.strokeStyle = '#1b2a35'; c.lineWidth = 2; c.strokeRect(20, 32, 88, 54);
    words(c, 'LAST SEEN: UP', 64, 99, 13, '#1b2a35'); words(c, 'ask for PRUITT', 64, 116, 11, '#1b2a35');
  });
  paint('fest', function (c) {
    var g = c.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, '#141a4a'); g.addColorStop(1, '#7a2a7a'); c.fillStyle = g;
    c.fillRect(0, 0, 128, 128);
    for (var k = 0; k < 24; k++) { c.fillStyle = 'rgba(255,255,255,0.8)'; c.fillRect((k * 41) % 128, (k * 67) % 60, 2, 2); }
    saucer(c, 64, 42, 74); shape(c, [[50, 50], [78, 50], [108, 128], [20, 128]], 'rgba(184,255,74,0.5)');
    words(c, 'SAUCER DAYS', 64, 84, 15, '#fff', '900'); words(c, 'COME AS YOU ARE', 64, 102, 10, '#1b2a35');
    words(c, '(OR AS THEM)', 64, 116, 10, '#1b2a35');
  });
  // ---- two murals, a wall each, two prints to a wall (they face south: the left half is the one further east)
  function dusk(c) {
    ['#2a1a5a', '#5a2a7a', '#a83a7a', '#f0609e', '#f28a5e',
          '#f6c84a'].forEach(function (col, i) { c.fillStyle = col; c.fillRect(0, i * 15, 128, 16); });
    c.fillStyle = '#7a3a5a'; c.fillRect(0, 88, 128, 40);
  }
  function big(c, text, x, y, size, squeeze, colour) { c.save(); c.translate(x, y); c.scale(squeeze, 1); c.fillStyle = '#1a1030';
    c.font = '900 ' + size + 'px Verdana, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, 3, 4);
  c.fillStyle = colour; c.fillText(text, 0, 0); c.restore(); }
  paint('mural0', function (c) {
    dusk(c); oval(c, 96, 66, 26, 26, '#fff0c0'); shape(c, [[0, 92], [0, 62], [14, 56], [30, 60], [40, 92]], '#5a2a4a');
    shape(c, [[46, 92], [50, 74], [74, 72], [80, 92]], '#6a304e');
    big(c, 'GREETINGS', 66, 24, 24, 0.72, '#ffffff'); big(c, 'DRY', 62, 104, 46, 0.95, N.lime);
  });
  paint('mural1', function (c) {
    dusk(c); saucer(c, 70, 62, 70); shape(c, [[56, 70], [84, 70], [104, 100], [36, 100]], 'rgba(184,255,74,0.55)');
    shape(c, [[104, 92], [108, 50], [120, 48], [128, 60], [128, 92]], '#5a2a4a');
    big(c, 'FROM', 62, 24, 24, 0.8, '#ffffff'); big(c, 'HARROW', 62, 106, 38, 0.66, N.lime);
  });
  function wash(c, flip) {
    fill(c, '#1f7f88'); var r = dice(flip ? 31 : 17), cols = ['#f0609e', '#f6d84a', '#eef2fa', '#7a48c8', '#f27a5e', '#58c24a'];
    for (var k = 0; k < 16; k++) { oval(c, r() * 128, r() * 128, 2 + r() * 6, 2 + r() * 6, 'rgba(255,255,255,0.35)'); }
    for (k = 0; k < 5; k++) { c.save(); c.translate(14 + k * 25, 84 + Math.sin(k * 1.4 + flip) * 18); c.rotate((r() - 0.5) * 1.2);
      c.fillStyle = cols[(k + flip * 3) % 6]; c.fillRect(-6, -18, 12, 26); c.fillRect(-6, 4, 20, 11); c.fillStyle = '#ffffff';
    c.fillRect(-6, -14, 12, 4); c.fillRect(-6, -7, 12, 4); c.restore(); }
  }
  paint('mural2', function (c) { wash(c, 0); big(c, 'NOTHING IS', 64, 28, 27, 0.72, '#ffffff'); });
  paint('mural3', function (c) { wash(c, 1); big(c, 'EVER LOST', 64, 28, 27, 0.74, '#ffffff'); saucer(c, 64, 62, 44); });
  paint('coils', function (c) {
    fill(c, '#3a3f58'); c.strokeStyle = '#12141f'; c.lineWidth = 4;
    for (var k = 0; k < 9; k++) { c.beginPath(); c.moveTo(12, 14 + k * 11); c.lineTo(116, 14 + k * 11); c.stroke(); }
    c.lineWidth = 6; c.strokeRect(9, 9, 110, 96); c.fillStyle = '#12141f'; c.fillRect(38, 108, 52, 16);
    words(c, 'THIS SIDE IN', 64, 116, 7, '#aab4cc');
  });
  // a footprint: three toes, and it glows a little.  (Its way is up)
  paint('track', function (c) {
    c.clearRect(0, 0, 128, 128);
    c.fillStyle = 'rgba(92,255,114,0.16)'; c.beginPath(); c.ellipse(64, 68, 46, 50, 0, 0, TAU); c.fill();
    oval(c, 64, 84, 15, 22, 'rgba(120,255,140,0.85)');
    for (var k = -1; k <= 1; k++) { oval(c, 64 + k * 21, 44 - (k ? 0 : 9), 8, 17, 'rgba(120,255,140,0.85)', k * 0.5);
      oval(c, 64 + k * 30, 24 - (k ? 0 : 11) + Math.abs(k) * 4, 5, 5, 'rgba(184,255,74,0.9)'); }
  });

  // ============================================================== sounds
  if (GA) {
    /* The contact signal: the five notes on the keyboard, a breath, and the
       five notes back again from a very large thing a long way up; then what
       it does next. */
    GA.register('ll_ufo_contact', function (vol) {
      NOTES.forEach(function (f, i) {
        this.later(i * BEAT * 1000, function () {
          this.tone({ type: 'triangle', freq: f, dur: BEAT * 1.05, gain: 0.13 * vol });
          this.tone({ type: 'sine', freq: f * 2, dur: BEAT * 0.8, gain: 0.05 * vol });
          this.tone({ type: 'square', freq: f / 2, dur: BEAT * 0.6, gain: 0.02 * vol });
        });
        this.later((REPLY + i * BEAT) * 1000, function () {
          var d = i === 4 ? 1.5 : BEAT * 1.15;
          this.tone({ type: 'sawtooth', freq: f / 6, dur: d, gain: 0.17 * vol });
          this.tone({ type: 'square', freq: f / 3, dur: d, gain: 0.05 * vol });
          this.tone({ type: 'sine', freq: f / 12, dur: d * 1.2, gain: 0.24 * vol });
          this.noise({ filter: 'lowpass', freq: 260, dur: d * 0.7, gain: 0.05 * vol });
        });
      }, this);
      this.later((BEAM - 0.5) * 1000, function () {
        this.tone({ type: 'sine', freq: 60, freqEnd: 520, dur: 1.5, gain: 0.13 * vol });
        this.noise({ filter: 'bandpass', freq: 300, freqEnd: 2600, dur: 1.4, gain: 0.08 * vol });
      });
      this.later((BEAM + 1) * 1000, function () {
        for (var k = 0; k < 7; k++) {
          this.later(k * 1050, function () {
            this.tone({ type: 'sine', freq: 392, freqEnd: 415, dur: 1.2, gain: 0.035 * vol });
            this.tone({ type: 'sine', freq: 523, freqEnd: 494, dur: 1.2, gain: 0.03 * vol });
          });
        }
      });
    });
    GA.register('ll_ufo_theremin', function (vol) {
      // a tune of its own, sliding from each note to the next and shivering on it
      var tune = [[440, 0.7], [523, 0.5], [494, 0.4], [659, 1.0], [587, 0.5], [392, 0.6], [440, 1.4]], at = 0, was = 392;
      tune.forEach(function (n) {
        var from = was;
        this.later(at * 1000, function () {
          this.tone({ type: 'sine', freq: from, freqEnd: n[0], dur: 0.22, gain: 0.05 * vol });
          for (var k = 0; k < Math.floor(n[1] / 0.12); k++) {
            this.later(180 + k * 120, function () {
                this.tone({ type: 'sine', freq: n[0] * 1.012, freqEnd: n[0] * 0.988, dur: 0.14, gain: 0.05 * vol }); });
          }
        });
        was = n[0]; at += n[1] + 0.12;
      }, this);
    });
    GA.register('ll_ufo_drop', function (vol) {
      this.tone({ type: 'sine', freq: 900, freqEnd: 120, dur: 1.7, gain: 0.08 * vol });
      this.noise({ filter: 'bandpass', freq: 1800, freqEnd: 300, dur: 1.7, gain: 0.08 * vol });
      this.later(1700, function () { this.noise({ filter: 'highpass', freq: 2200, dur: 0.7, gain: 0.07 * vol }); });
    });
    GA.register('ll_ufo_thud', function (vol) {
      this.tone({ type: 'sine', freq: 120, freqEnd: 50, dur: 0.2, gain: 0.16 * vol });
      [300, 360, 430].forEach(function (f, i) {
          this.later(80 + i * 90, function () { this.tone({ type: 'square', freq: f, dur: 0.08, gain: 0.02 * vol }); }); }, this);
    });
    GA.register('ll_ufo_ring', function (vol) {
      for (var i = 0; i < 9; i++) this.later(i * 60,
            function () { this.tone({ type: 'square', freq: 300 + Math.random() * 40, dur: 0.05, gain: 0.02 * vol }); });
      this.later(560, function () {
        [1568, 2093, 2637].forEach(function (f) { this.tone({ type: 'triangle', freq: f, dur: 1.6, gain: 0.05 * vol }); }, this);
        this.tone({ type: 'sine', freq: 200, freqEnd: 3200, dur: 1.4, gain: 0.04 * vol });
      });
    });
    GA.register('ll_ufo_flaps', function (vol) {
      for (var i = 0; i < 26; i++) this.later(i * 52 + (i % 3) * 14,
            function () { this.noise({ filter: 'bandpass', freq: 2400, dur: 0.02, gain: 0.09 * vol }); });
    });
    GA.register('ll_ufo_zorb', function (vol) {
      // "ALL ARMS, TWENTY DOLLAR", more or less
      [620, 880, 540, 980, 760].forEach(function (f, i) {
        this.later(i * 105, function () { this.tone({ type: 'square', freq: f, freqEnd: f * (i % 2 ? 1.3 : 0.75), dur: 0.09,
                    gain: 0.03 * vol }); this.tone({ type: 'sine', freq: f / 2, dur: 0.1, gain: 0.03 * vol }); });
      }, this);
    });
    GA.register('ll_ufo_wake', function (vol) {
      this.tone({ type: 'sawtooth', freq: 38, freqEnd: 92, dur: 3.2, gain: 0.14 * vol });
      this.tone({ type: 'sine', freq: 76, freqEnd: 184, dur: 3.2, gain: 0.1 * vol });
      this.later(700, function () { this.noise({ filter: 'lowpass', freq: 500, dur: 1.6, gain: 0.06 * vol }); });
    });
    GA.register('ll_ufo_servo', function (vol) {
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 96, dur: 1.0, gain: 0.035 * vol });
      this.later(1000, function () { this.tone({ type: 'sawtooth', freq: 96, freqEnd: 58, dur: 1.4, gain: 0.03 * vol }); });
      this.later(2500, function () { this.tone({ type: 'sine', freq: 90, freqEnd: 44, dur: 0.25, gain: 0.1 * vol }); });
    });
    GA.register('ll_ufo_ding', function (vol) {
      for (var i = 0; i < 3; i++) this.later(i * 420,
            function () { this.tone({ type: 'triangle', freq: 1976, dur: 0.35, gain: 0.05 * vol }); });
    });
    [261.6, 329.6, 392.0].forEach(function (f, k) {
      GA.register('ll_ufo_bowl' + k, function (vol) {
        this.tone({ type: 'sine', freq: f, dur: 2.6, gain: 0.06 * vol });
        this.tone({ type: 'sine', freq: f * 2.71, dur: 1.4, gain: 0.02 * vol });
        this.tone({ type: 'sine', freq: f * 1.004, dur: 2.6, gain: 0.04 * vol });
      });
    });
    GA.register('ll_ufo_flyby', function (vol) {
      [0, 1, 2].forEach(function (k) {
        this.later(1200 + k * 420, function () {
          this.tone({ type: 'sine', freq: 340 + k * 90, freqEnd: 1100 + k * 160, dur: 1.5, gain: 0.05 * vol });
          this.later(1500, function () { this.tone({ type: 'sine', freq: 1100 + k * 160, freqEnd: 220, dur: 1.9,
                      gain: 0.05 * vol }); });
        });
      }, this);
      this.later(900, function () { this.noise({ filter: 'bandpass', freq: 500, freqEnd: 1800, dur: 3.4, gain: 0.04 * vol }); });
    });
    GA.register('ll_ufo_juke', function (vol) {
      // eight bars of something the box made up: a walking bass, a bit of a tune over it
      var bass = [131, 165, 196, 220, 233, 220, 196, 165],
          top = [523, 0, 659, 587, 0, 523, 440, 392, 440, 0, 523, 587, 659, 0, 523, 0];
      bass.concat(bass.map(function (f) { return f * 1.333; })).forEach(function (f, b) {
        this.later(b * 190, function () { this.tone({ type: 'triangle', freq: f / 2, dur: 0.17, gain: 0.07 * vol }); });
      }, this);
      top.forEach(function (f, i) { if (f) this.later(i * 190 + (i % 2 ? 40 : 0),
                function () { this.tone({ type: 'square', freq: f, dur: 0.13, gain: 0.018 * vol });
        this.tone({ type: 'sine', freq: f, dur: 0.18, gain: 0.03 * vol }); }); }, this);
    });
  }

  // ================================================================ rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var hash = Rigs.hash, wander = Rigs.wander, clamp = Rigs.clamp, approach = Rigs.approach;

    function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
    function lerp(a, b, k) { return a + (b - a) * k; }
    function frac(x) { return x - Math.floor(x); }
    function near(ctx, p, d) {
      var v = ctx && ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[2] - p[2]) < d);
    }
    function people(ctx) { return ctx && ctx.players ? ctx.players() : []; }
    function nearest(ctx, p, d) {
      var best = null;
      people(ctx).forEach(function (q) {
        var e = q.pos ? Math.hypot(q.pos[0] - p[0], q.pos[2] - p[2]) : 1e9;
        if (e < d) { d = e; best = q; }
      });
      return best;
    }
    /* A colour part of the way from one to another, in twenty steps. */
    var mixed = {};
    function mix(a, b, k) {
      var q = Math.round(clamp(k, 0, 1) * 20), key = a + b + q;
      if (mixed[key]) return mixed[key];
      var x = parseInt(a.slice(1), 16), y = parseInt(b.slice(1), 16), out = 0;
      for (var s = 16; s >= 0; s -= 8) {
        out = out * 256 + Math.round(((x >> s) & 255) + (((y >> s) & 255) - ((x >> s) & 255)) * q / 20);
      }
      mixed[key] = '#' + (0x1000000 + out).toString(16).slice(1);
      return mixed[key];
    }
    var LIT = { m: 'neon' };
    function lit(a) { return { m: 'neon', a: a }; }
    var glowNames = GLOWS.map(function (n) { return 'ufo_glow_' + n; });
    /* A soft light in the air: a print that turns to face the eye. */
    function bloom(pen, p, r, which, dy) {
      var e = pen.eye;
      if (!e) return;
      var dx = e[0] - p[0], ddy = e[1] - p[1], dz = e[2] - p[2], d = Math.sqrt(dx * dx + ddy * ddy + dz * dz) || 1;
      if (d < 2) return;
      // a hand's breadth towards the eye, so it is in front of what it comes from;
      // the print is on the end of a cylinder (its rim never touches the print's edge)
      var k = Math.min(1.2, d * 0.2) / d;
      pen.r.pushRaw('cyl', p[0] + dx * k, p[1] + ddy * k, p[2] + dz * k, Math.acos(clamp(ddy / d, -1, 1)), Math.atan2(dx, dz), 0,
                    r * 2, 0.002, (dy || r) * 2, WHITE3, -1, 0, 2, 0, T ? T.decal(glowNames[which]) : null, true);
    }
    var WHITE3 = [1, 1, 1];
    /* The same lying on the ground. */
    function bloomFlat(pen, p, r, which) {
      pen.r.pushRaw('cyl', p[0], p[1], p[2], 0, 0, 0, r * 2, 0.004, r * 2, WHITE3, -1, 0, 2, 0,
            T ? T.decal(glowNames[which]) : null, true);
    }

    // ------------------------------------------------------- the lamps' bloom
    Rigs.register('ufo_halos', function (spec) {
      var pts = spec.points || [], size = spec.size || [], floor = spec.floor_path || [], floors = spec.floors || [],
          st = { roar: -1000 };
      return {
        radius: 900,
        event: function (kind) { if (kind === 'roar') st.roar = Rigs.clock(); },
        draw: function (pen, t) {
          var shaken = t - st.roar;                          // a Tank roars, and the whole town's lights think about it
          // pools of light that lie across a kerb
          for (var j = 0; j < floor.length; j++) if (pen.away(floor[j]) < 300) bloomFlat(pen, floor[j], floors[j][0], floors[j][1]);
          for (var i = 0; i < pts.length; i++) {
            var d = pen.away(pts[i]);
            if (d > 420) continue;
            // further off it swells a little, as a light in the desert does
            if (shaken >= 0 && shaken < 2.2 && hash(Math.floor(t * 17) + i * 3.3) < 0.75 - shaken * 0.3) continue;
            var r = size[i][0] * (1 + d * 0.0016) * (1 + 0.05 * Math.sin(t * 7.3 + i * 2.1));
            bloom(pen, pts[i], r, size[i][1]);
          }
        }
      };
    });

    // ------------------------------------------------------------ the sky
    /* Stars, a galaxy, a comet and a moon on a dome that goes about with the
       viewer (so walking never brings them nearer), as far off as this
       screen draws; the ship over the crater really is in front of them. */
    Rigs.register('ufo_sky', function (spec) {
      var stars = [], tilt = 0.62, k;
      var nx = Math.sin(1.9) * Math.sin(tilt), ny = Math.cos(tilt), nz = Math.cos(1.9) * Math.sin(tilt);   // the galaxy's pole
      var tints = ['#ffffff', '#ffffff', '#cfe2ff', '#bcd4ff', '#ffe9c8', '#ffd0b0', '#b8ffd0'];
      for (k = 0; k < 760; k++) {
        var a = hash(k * 1.37 + 3) * TAU, y = 0.04 + 0.96 * Math.pow(hash(k * 2.11 + 9), 0.9), m = Math.sqrt(1 - y * y);
        var d = [Math.cos(a) * m, y, Math.sin(a) * m];
        if (k % 5 < 2) {                       // two in five huddle along the galaxy
          var q = (d[0] * nx + d[1] * ny + d[2] * nz) * 0.82;
          d = [d[0] - nx * q, d[1] - ny * q, d[2] - nz * q];
          var l = Math.hypot(d[0], d[1], d[2]) || 1;
          d = [d[0] / l, d[1] / l, d[2] / l];
          if (d[1] < 0.05) continue;
        }
        var big = Math.pow(hash(k * 3.7 + 1), 7);
        stars.push({ d: d, s: 1.05 + hash(k * 5.3) * 0.9 + big * 3.4, c: Rigs.rgb(tints[k % 7]), w: 1.2 + hash(k * 7.9) * 3.5,
                     p: hash(k * 11.3) * TAU, yaw: a, big: big > 0.35 });
      }
      function unit(v) { var l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l]; }
      /* A print hung in the sky at ``d``, facing back down at us: the turn
         that does it, rolled by ``roll``, worked out once. */
      function hung(d, roll, name, far, w, h) {
        var r = Rigs.mul(Rigs.rot(Math.acos(clamp(-d[1], -1, 1)), Math.atan2(-d[0], -d[2]), 0), Rigs.rot(0, roll, 0));
        return { d: d, e: Rigs.euler(r), n: name, far: far, w: w, h: h };
      }
      function card(pen, e, R, c, k) {
        pen.r.pushRaw('cyl', e[0] + c.d[0] * R * c.far, e[1] + c.d[1] * R * c.far, e[2] + c.d[2] * R * c.far, c.e[0], c.e[1],
              c.e[2],
                      c.w * k, 0.01, c.h * k, WHITE3, -1, 0, 2, 0, T ? T.decal(c.n) : null, true);
      }
      var cards = [];
      // the galaxy's cards, laid along its circle; its roll at each is the lie of the band there
      for (k = -3; k <= 3; k++) {
        var u = unit([Math.cos(1.9), 0, -Math.sin(1.9)]);
        var v = [ny * u[2] - nz * u[1], nz * u[0] - nx * u[2], nx * u[1] - ny * u[0]];
        if (v[1] < 0) v = [-v[0], -v[1], -v[2]];
        var ang = PI / 2 + k * 0.42;
        var at = unit([u[0] * Math.cos(ang) + v[0] * Math.sin(ang), u[1] * Math.cos(ang) + v[1] * Math.sin(ang),
                       u[2] * Math.cos(ang) + v[2] * Math.sin(ang)]);
        if (at[1] < 0.12) continue;
        // which way the band runs, on the card (its right is x, its up is z)
        var R3 = Rigs.rot(Math.acos(clamp(-at[1], -1, 1)), Math.atan2(-at[0], -at[2]), 0);
        var run = [-u[0] * Math.sin(ang) + v[0] * Math.cos(ang), -u[1] * Math.sin(ang) + v[1] * Math.cos(ang),
                   -u[2] * Math.sin(ang) + v[2] * Math.cos(ang)];
        var rx = R3[0] * run[0] + R3[3] * run[1] + R3[6] * run[2], rz = R3[2] * run[0] + R3[5] * run[1] + R3[8] * run[2];
        cards.push(hung(at, -Math.atan2(rz, rx), 'ufo_galaxy' + ((k + 4) % 2), 0.985, 430, 330));
      }
      var moon = unit([-0.52, 0.44, -0.62]), comet = unit([0.62, 0.40, 0.72]);
      cards.push(hung(moon, 0, 'ufo_glow_white', 0.982, 210, 210));
      cards.push(hung(moon, PI, 'ufo_moon', 0.98, 74, 74));
      cards.push(hung(comet, PI + 0.5, 'ufo_comet', 0.978, 250, 250));
      return {
        radius: 5000,
        draw: function (pen, t) {
          var e = pen.eye || [0, 20, 0], r = pen.r;
          var R = clamp((r.far || 900) * 0.93, 240, 1250), g = R / 800, i;
          for (i = 0; i < stars.length; i++) {
            var s = stars[i], z = s.s * g * (0.8 + 0.28 * Math.sin(t * s.w + s.p));
            r.pushRaw('box', e[0] + s.d[0] * R, e[1] + s.d[1] * R, e[2] + s.d[2] * R, 0, s.yaw, 0, z, z, z, s.c, 1, 0, 2, 0, null,
                  false);
            if (s.big) {
              if (!s.glow) s.glow = hung(s.d, 0, 'ufo_glow_white', 0.995, s.s * 5.5, s.s * 5.5);
              card(pen, e, R, s.glow, g * (0.8 + 0.28 * Math.sin(t * s.w + s.p)));
            }
          }
          for (i = 0; i < cards.length; i++) card(pen, e, R, cards[i], g);
          // a meteor every five seconds or so, two at once now and then
          for (var m = 0; m < 2; m++) {
            var every = m ? 13.7 : 5.3, n = Math.floor(t / every), w = (t - n * every) / 0.8;
            if (w > 1 || (m && hash(n * 3.1) < 0.4)) continue;
            var a0 = hash(n * 1.9 + m) * TAU, h0 = 0.5 + hash(n * 2.7 + m) * 0.4, sl = 0.3 + hash(n * 4.1) * 0.3;
            var dir = hash(n * 5.7) < 0.5 ? 1 : -1;
            for (var q = 0; q < 5; q++) {
              var b = Math.max(0, w - q * 0.05), aa = a0 + dir * b * 0.45, hh = h0 - b * sl;
              if (hh < 0.06) continue;
              var c = Math.sqrt(Math.max(0, 1 - hh * hh)), z2 = (3.4 - q * 0.55) * g;
              pen.part(frame([e[0] + Math.cos(aa) * c * R * 0.97, e[1] + hh * R * 0.97, e[2] + Math.sin(aa) * c * R * 0.97], -aa),
                       'box', [0, 0, 0], [z2, z2, z2 * 3], '#e8fbff', lit((1 - w) * (1 - q * 0.17)));
            }
          }
        }
      };
    });

    // ------------------------------------------------------ the mothership
    /* Two hundred and thirty-six across, over the crater, and painted the
       exact colour of the night: until somebody plays the five notes all
       there is of it is the stars that are not there, a lamp or two left on
       and, every half a minute, a thread of light feeling its way round the
       rim.  Then it answers. */
    Rigs.register('ufo_mothership', function (spec, ctx) {
      var at = spec.p, R = spec.r || 118, floor = spec.floor || 0;
      var NIGHT = '#05081e', STEEL = '#1c2440', RIB = '#2c3860';
      var st = { t0: -1000, wave: -1000, gone: -1000, moo: -1 };
      var rings = [[0.985, 64, 5.4], [0.80, 48, 4.4], [0.60, 36, 3.8], [0.385, 22, 3.2]];
      var R1 = R * 0.87, R2 = R * 0.47;
      function under(q) {                      // how far below the rim the hull is, q from the middle
        var y = 2.5;
        if (q < R1) y = Math.max(y, 2.5 + 20 * Math.sqrt(1 - q * q / (R1 * R1)));
        if (q < R2) y = Math.max(y, 19 + 15 * Math.sqrt(1 - q * q / (R2 * R2)));
        return y;
      }
      function noteAt(u) {                     // which of the five is sounding, and how bright still
        var k = Math.floor(u / BEAT);
        return k >= 0 && k < 5 ? [k, 1 - (u - k * BEAT) / BEAT * 0.55] : null;
      }
      return {
        radius: 1200,
        event: function (kind) {
          var t = Rigs.clock();
          if (kind === 'lure') { st.t0 = t; st.moo = -1; }
          else if (kind === 'wave') st.wave = t;
          else if (kind === 'wipe') st.gone = t + 2;
        },
        update: function (dt, t, ctx) {
          var u = t - st.t0;
          if (u > BEAM + 2.4 && u < BEAM + 3 && st.moo !== st.t0) {
            st.moo = st.t0;
            if (ctx && ctx.sound) ctx.sound('fa_moo', [at[0], 20, at[2]], 1.0);
          }
        },
        draw: function (pen, t) {
          var u = t - st.t0, on = u >= 0 && u < LURE + 1.5;
          var power = on ? smooth((u - 2.4) / 1.4) * (1 - smooth((u - LURE + 0.6) / 1.8)) : 0;
          // it drifts about over the town, and comes to the middle when it is called
          var idle = on ? 1 - smooth(u / 3.2) * (1 - smooth((u - LURE) / 1.5)) : 1;
          var gone = t - st.gone, up = gone > 0 && gone < 16 ? Math.pow(gone < 2.2 ? gone / 2.2 : Math.max(0, 1 - (gone - 11) / 5),
                3) : 0;
          var c = [at[0] + Math.sin(t * 0.023) * 34 * idle, at[1] + Math.sin(t * 0.05) * 7 * idle + up * 900,
                   at[2] + Math.cos(t * 0.019) * 26 * idle];
          var f = child(frame(c, t * 0.02), [0, 0, 0], Math.sin(t * 0.04) * 0.03 * idle, 0, Math.cos(t * 0.031) * 0.03 * idle);
          var hull = mix(NIGHT, STEEL, power), rib = mix(NIGHT, RIB, power), k, a, q, r0;
          pen.part(f, 'cyl', [0, 0, 0], [R * 2, 5, R * 2], hull, LIT);
          pen.part(f, 'hemi', [0, -12.5, 0], [R1 * 2, 20, R1 * 2], hull, { m: 'neon', rx: PI });
          pen.part(f, 'hemi', [0, -26.5, 0], [R2 * 2, 15, R2 * 2], mix(NIGHT, '#24305a', power), { m: 'neon', rx: PI });
          pen.part(f, 'hemi', [0, 12.5, 0], [R * 1.5, 20, R * 1.5], mix(NIGHT, '#141a32', power), LIT);
          pen.part(f, 'hemi', [0, 28.5, 0], [R * 0.62, 24, R * 0.62], mix(NIGHT, '#1e6a4a', power), LIT);
          // the lamps they forgot to turn off, and the thread of light round the rim
          for (k = 0; k < 7; k++) {
            if (Math.sin(t * 0.31 + k * 2.3) < 0.1) continue;
            a = k * 2.399; q = R * (0.35 + 0.08 * (k % 5));
            pen.part(f, 'box', [Math.cos(a) * q, -under(q) - 0.4, Math.sin(a) * q], [1.7, 0.6, 1.7], '#6a5a30', LIT);
          }
          var feel = frac(t / 31) * 31;
          if (feel < 7 && power < 0.05) {
            for (k = 0; k < 8; k++) {
              a = feel / 7 * TAU - k * 0.045;
              pen.part(child(f, [Math.cos(a) * R, 0, Math.sin(a) * R], 0, -a, 0), 'box', [0.2, 0, 0], [0.6, 1.4, 5.2],
                       mix(NIGHT, N.cyan, 0.75 - k * 0.09), LIT);
            }
          }
          // a wave coming: three red looks at the town, one after another
          var w = t - st.wave;
          if (w >= 0 && w < 3 && power < 0.05 && frac(w) < 0.5) {
            for (k = 0; k < 12; k++) {
              a = k / 12 * TAU;
              pen.part(f, 'box', [Math.cos(a) * R * 0.6, -under(R * 0.6) - 0.4, Math.sin(a) * R * 0.6], [4, 0.8, 4], '#c02a3a',
                    LIT);
            }
          }
          if (power <= 0.01) return;
          // ---- lit: ribs, then rings of lamps playing the notes back
          for (k = 0; k < 24; k++) {
            a = k / 24 * TAU;
            var g = child(f, [0, 0, 0], 0, -a, 0);
            pen.part(g, 'box', [R * 0.93, -2.9, 0], [R * 0.13, 1.6, 2.6], rib, LIT);
            pen.part(child(g, [R * 0.68, -17.4, 0], 0, 0, 0.36), 'box', [0, 0, 0], [R * 0.32, 1.4, 1.8], rib, LIT);
          }
          pen.part(f, 'torus', [0, -4, 0], [R * 1.79, 9, R * 1.79], rib, LIT);
          pen.part(f, 'torus', [0, -20.5, 0], [R * 0.98, 9, R * 0.98], rib, LIT);
          var ru = u - REPLY, note = noteAt(ru);
          for (r0 = 0; r0 < rings.length; r0++) {
            var ring = rings[r0], n = ring[1], big = ring[2];
            q = R * ring[0];
            for (k = 0; k < n; k++) {
              a = k / n * TAU;
              var sector = Math.floor(k / n * 5), colour, bright;
              if (note) {
                bright = sector === note[0] || (r0 === 3) ? note[1] : 0.12;
                colour = KEYS[r0 === 3 ? note[0] : sector];
              } else if (ru < 0) {
                bright = hash(k * 3.1 + r0 * 17 + Math.floor(t * 9)) < power * 0.5 ? 0.6 : 0.05; colour = N.white;
              } else {
                var run2 = frac(k / n * 3 - t * (r0 % 2 ? -0.7 : 0.7));
                bright = 0.25 + 0.75 * Math.pow(run2, 2); colour = r0 === 3 ? N.white : KEYS[(sector + Math.floor(t * 1.4)) % 5];
              }
              bright *= power;
              if (bright < 0.03) continue;
              pen.part(child(f, [Math.cos(a) * q, r0 ? -under(q) - 0.5 : 0, Math.sin(a) * q], 0, -a, 0), 'box', [0, 0, 0],
                       [big * 0.8, r0 ? 1.4 : 3.6, big], mix(hull, colour, bright), LIT);
            }
          }
          // ---- the iris, and the beam out of it
          var open = smooth((u - BEAM + 0.7) / 0.7) * (1 - smooth((u - LURE + 0.9) / 0.8));
          if (open <= 0.01) return;
          var top = c[1] - 34, mouth = R * 0.2 * open;
          pen.part(f, 'cyl', [0, -34.4, 0], [mouth * 2, 1.4, mouth * 2], '#d8ffe0', LIT);
          bloom(pen, [c[0], top - 2, c[2]], 74 * open, 0);
          bloom(pen, [c[0], top - 2, c[2]], 40 * open, 6);
          var down = smooth((u - BEAM) / 0.8) * (1 - smooth((u - LURE + 0.7) / 0.6));
          if (down <= 0.01) return;
          var foot = lerp(top, floor, down), H = top - foot, wide = lerp(mouth, 36, down);
          var B = frame([at[0], (top + foot) / 2, at[2]], 0), flick = 0.9 + 0.1 * Math.sin(t * 31);
          pen.part(B, 'cone', [0, H * 0.18, 0], [wide * 2, H * 1.36, wide * 2], N.green, lit(0.10 * flick));
          pen.part(B, 'cone', [0, H * 0.18, 0], [wide * 1.3, H * 1.36, wide * 1.3], N.lime, lit(0.11 * flick));
          pen.part(B, 'cyl', [0, 0, 0], [mouth * 1.1, H, mouth * 1.1], '#e8ffe8', lit(0.13 * flick));
          for (k = 0; k < 7; k++) {
            var fall = frac(k / 7 + t * 0.32), ry = lerp(top, foot, fall), rr = lerp(mouth, wide, fall) * 0.98;
            pen.part(frame([at[0], ry, at[2]], 0), 'torus', [0, 0, 0], [rr * 2, 5, rr * 2], N.green,
                  lit(0.42 * (1 - Math.abs(fall - 0.5))));
          }
          // whatever was lying about in the crater, going up
          for (k = 0; k < 34; k++) {
            var lift = frac(hash(k * 2.7) + t * (0.05 + 0.05 * hash(k * 5.1))), y2 = floor + lift * 120,
                sp = t * (0.6 + hash(k)) + k;
            var rd = (6 + 26 * hash(k * 9.7)) * (1 - lift * 0.55);
            pen.part(child(frame([at[0] + Math.cos(sp) * rd, y2, at[2] + Math.sin(sp) * rd], sp), [0, 0, 0], sp * 1.7, 0, sp),
                  'box', [0, 0, 0],
                     [0.6 + hash(k * 3) * 1.8, 0.5 + hash(k * 4) * 1.2, 0.6 + hash(k * 6) * 1.4], k % 3 ? '#8a80a8' : CHROME);
          }
          // and, for reasons of its own, a cow
          var cu = u - BEAM - 1.6;
          if (cu > 0) {
            st.cow = st.cow || floatingCow(7);
            var cy = floor + 6 + cu * 13;
            if (cy < top - 6) st.cow(pen, [at[0] + Math.sin(t * 0.8) * 9, cy, at[2] - 14 + Math.cos(t * 0.7) * 7], t * 0.9, t,
                  0.35);
          }
        }
      };
    });

    /* A cow in the air: one of Fauna's, not walking anywhere, its legs still
       trying.  Returns a function that draws it at ``p``. */
    function floatingCow(seed, hat, scale) {
      var F = global.Fauna;
      if (!F) return function () {};
      var A = F.quad('cow', seed, scale ? { scale: scale } : null), S = F.state([0, 0, 0], 0, seed), last = 0;
      return function (pen, p, yaw, t, tip, paddle) {
        var dt = clamp(t - last, 0.001, 0.1);
        last = t;
        F.drive(A, S, S.pos, dt, t, { alert: 1, look: null });
        S.pos = p.slice(); S.yaw = yaw; S.vx = S.vz = 0;
        S.roll = Math.sin(t * 0.7 + seed) * (tip || 0); S.pitch = Math.cos(t * 0.53 + seed) * (tip || 0);
        if (paddle !== 0) { S.phase = frac(t * 0.8 + seed); S.stride = 1.5; }
        F.drawQuad(pen, A, S, t, Math.max(0, F.lod(pen, p)));
        if (hat && F.lod(pen, p) > 0) hat(pen, A, S, t);
      };
    }

    // -------------------------------------------------------- the festival's folk
    /* Everybody at the festival is dressed as an alien, so a hat is all it
       takes: antennae on a band, a cone of foil, or the mask pushed up on the
       top of the head. */
    var FEST = {
      antennae: function (pen, f, o) {
        var c = o.hatColour || N.lime, t = o.t || 0;
        pen.part(f, 'rbox', [0, -0.3, 0], [1.56, 0.24, 1.5], c, LIT);
        for (var s = -1; s <= 1; s += 2) {
          var h = child(f, [s * 0.42, -0.1, 0], Math.sin(t * 5 + s) * 0.12, 0, -s * (0.25 + Math.sin(t * 4.3 + s * 2) * 0.12));
          pen.part(h, 'box', [0, 0.6, 0], [0.07, 1.2, 0.07], '#2a2a2e');
          pen.part(h, 'sph', [0, 1.3, 0], [0.42, 0.42, 0.42], c, LIT);
        }
      },
      foil: function (pen, f) {
        pen.part(f, 'cone', [0, 0.72, 0], [1.75, 2.0, 1.7], '#c3d0e4', { m: 'metal', dec: 'ufo_foil', dw: 1 });
        pen.part(f, 'cyl', [0, -0.2, 0], [2.3, 0.14, 2.2], '#c3d0e4', { m: 'metal' });
      },
      mask: function (pen, f) {
        var g = child(f, [0, 0.55, -0.15], -0.55, 0, 0);
        pen.part(g, 'egg', [0, 0, 0], [1.9, 2.1, 1.7], '#6ad25a', { rx: PI });
        for (var s = -1; s <= 1; s += 2) pen.part(g, 'sph', [s * 0.42, 0.12, 0.66], [0.6, 0.86, 0.36], EYE, { rz: s * 0.42 });
      }
    };
    var FESTIVE = [FEST.antennae, FEST.foil, FEST.mask];
    function person(pen, f, o) {
      var F = global.LastLightFolk;
      return F ? F.person(pen, f, o) : null;
    }
    function M() { return global.Mannequin; }
    function told(ctx, name, p, d, vol) { if (ctx && ctx.sound && near(ctx, p, d)) ctx.sound(name, p, vol || 0.7); }

    // ------------------------------------------------------------- the tube men
    /* Inflatable, on a fan each, with more arms than you order them with. */
    Rigs.register('ufo_tubemen', function (spec) {
      var at = spec.at || [[0, 0, 0]], COLS = [N.green, N.pink, N.lime];
      return {
        radius: 200,
        draw: function (pen, t) {
          for (var m = 0; m < at.length; m++) {
            var p = [spec.p[0] + at[m][0], spec.p[1] + at[m][1], spec.p[2] + at[m][2]];
            if (pen.away(p) > 420) continue;
            var c = COLS[m % 3], f = frame(p, m * 1.7 + Math.sin(t * 0.4 + m) * 0.5);
            pen.part(f, 'box', [0, 0.9, 0], [3.4, 1.8, 3.4], '#2b2f45');
            pen.part(f, 'cyl', [0, 1.9, 0], [2.8, 0.3, 2.8], CHROME_DARK, { m: 'metal' });
            // now and then the fan coughs, and he goes over and comes back up
            var gasp = Math.pow(Math.max(0, Math.sin(t * 0.37 + m * 2.1)), 14);
            var g = child(f, [0, 2.0, 0], 0, 0, 0), arms = [];
            for (var i = 0; i < 9; i++) {
              var w = (0.12 + i * 0.03) * (1 + gasp * 2.2);
              pen.part(g, 'rbox', [0, 1.05, 0], [2.3 - i * 0.06, 2.35, 2.1 - i * 0.06], i % 2 ? c : mix(c, '#ffffff', 0.22));
              if (i === 5 || i === 6) arms.push(child(g, [0, 1.1, 0], 0, 0, 0));
              g = child(g, [0, 2.1, 0], Math.sin(t * 3.2 - i * 0.7 + m) * w + gasp * 0.22, 0,
                    Math.cos(t * 2.7 - i * 0.62 + m * 3) * w);
            }
            // the head: eyes, and a mouth surprised to be up here
            pen.part(g, 'rbox', [0, 1.1, 0], [2.9, 2.6, 2.4], c);
            for (var s = -1; s <= 1; s += 2) pen.part(g, 'sph', [s * 0.72, 1.35, 1.05], [0.9, 1.3, 0.5], EYE, { rz: s * 0.4 });
            pen.part(g, 'sph', [0, 0.35, 1.15], [0.6, 0.5, 0.3], '#3a1020');
            for (var q = 0; q < 6; q++) pen.part(g, 'box', [Math.cos(q) * 0.9, 2.8 + Math.sin(t * 14 + q) * 0.2, Math.sin(q) * 0.7],
                  [0.14, 1.3, 0.14], '#ffffff', { rz: Math.sin(t * 9 + q) * 0.6 });
            arms.forEach(function (a, k) {
              for (var s2 = -1; s2 <= 1; s2 += 2) {
                var h = child(a, [s2 * 1.0, 0, 0], 0, 0, s2 * (0.9 + Math.sin(t * 5.1 + k * 2 + s2 + m) * 0.7));
                for (var j = 0; j < 3; j++) {
                  pen.part(h, 'rbox', [s2 * 1.0, 0, 0], [2.1, 0.95, 0.95], j % 2 ? c : mix(c, '#ffffff', 0.22));
                  h = child(h, [s2 * 1.9, 0, 0], 0, 0, s2 * Math.sin(t * 6.3 - j + k + m) * 0.75);
                }
                for (j = 0; j < 3; j++) pen.part(h, 'box', [s2 * 0.5, (j - 1) * 0.35, 0], [1.1, 0.14, 0.14], '#ffffff',
                      { rz: Math.sin(t * 11 + j) * 0.4 });
              }
            });
          }
        }
      };
    });

    // ------------------------------------------------------------- the Abductor
    /* Up a green beam, slowly, eight at a time; a think at the top; back. */
    Rigs.register('ufo_abductor', function (spec) {
      var CYC = 24, H = spec.h || 70, r = spec.r || 8, st = { fell: -1 };
      function height(u) {
        if (u < 4) return 0;
        if (u < 13) return H * smooth((u - 4) / 9);
        if (u < 16) return H + Math.sin(u * 23) * 0.25;
        var k = u - 16;
        if (k < 1.7) return Math.max(6, H - 0.5 * 48 * k * k);
        return 6 * (1 - smooth((k - 1.7) / 2.2));
      }
      return {
        radius: 120,
        update: function (dt, t, ctx) {
          var n = Math.floor(t / CYC), u = t - n * CYC;
          if (u > 16 && u < 16.3 && st.fell !== n) { st.fell = n;
            told(ctx, 'll_ufo_drop', [spec.p[0], spec.p[1] + 40, spec.p[2]], 170, 0.8); }
        },
        draw: function (pen, t) {
          var u = t % CYC, y = height(u), falling = u > 16 && u < 17.7, rising = u > 4 && u < 16, k, a;
          var f = frame([spec.p[0], spec.p[1] + y + 1.2, spec.p[2]], t * 0.12);
          pen.part(f, 'torus', [0, 0.4, 0], [r * 2, 3.4, r * 2], CHROME, { m: 'metal' });
          pen.part(f, 'cyl', [0, 0.4, 0], [6.6, 1.6, 6.6], HULL, { m: 'metal' });
          for (k = 0; k < 4; k++) pen.part(child(f, [0, 0.4, 0], 0, k * PI / 4, 0), 'box', [0, 0, 0], [r * 1.9, 0.5, 0.7],
                CHROME_DARK, { m: 'metal' });
          for (k = 0; k < 16; k++) {
            a = k / 16 * TAU;
            pen.part(f, 'box', [Math.sin(a) * r, 0.9, Math.cos(a) * r], [0.7, 0.7, 0.7],
                  (k + Math.floor(t * 8)) % 4 ? '#1e4a30' : N.green, LIT);
          }
          var many = pen.near ? 8 : 4;
          for (k = 0; k < many; k++) {
            a = k / many * TAU;
            var s = child(f, [Math.sin(a) * (r + 1.3), -0.9, Math.cos(a) * (r + 1.3)], 0, a, 0);
            pen.part(s, 'rbox', [0, 0.55, -0.1], [2.5, 0.5, 2.0], k % 2 ? '#f0609e' : '#34c8c0');
            pen.part(s, 'rbox', [0, 2.0, -1.0], [2.5, 3.2, 0.5], k % 2 ? '#f0609e' : '#34c8c0');
            var up = falling ? 1 : 0;
            person(pen, child(s, [0, 0, 0], 0, 0, 0), { sit: 'chair', seat: 0.8, t: t, hat: FESTIVE[k % 3], hatColour: KEYS[k % 5],
              la: up ? -2.8 + Math.sin(t * 9 + k) * 0.2 : -0.6 + Math.sin(t + k) * 0.05,
                  ra: up ? -2.7 + Math.cos(t * 8 + k) * 0.2 : -0.6,
              lx: up ? 0.35 : 0.1, rx: up ? 0.35 : 0.1, nod: rising ? -0.35 : (up ? 0.3 : 0),
                  turn: Math.sin(t * 0.5 + k * 2) * 0.4 });
          }
          // what is doing the lifting
          if (rising) {
            var top = spec.p[1] + H + 4.5, foot = spec.p[1] + 0.2, L = top - foot;
            var B = frame([spec.p[0], (top + foot) / 2, spec.p[2]], 0), fl = 0.85 + 0.15 * Math.sin(t * 27);
            pen.part(B, 'cone', [0, L * 0.09, 0], [27, L * 1.18, 27], N.green, lit(0.11 * fl));
            pen.part(B, 'cyl', [0, 0, 0], [15, L, 15], N.lime, lit(0.07 * fl));
            for (k = 0; k < 5; k++) {
              var ry = foot + frac(k / 5 - t * 0.35) * L;
              pen.part(frame([spec.p[0], ry, spec.p[2]], 0), 'torus', [0, 0, 0], [20, 2.4, 20], N.green, lit(0.3));
            }
          }
          // the ring of lamps round the saucer on top
          var topf = frame([spec.p[0], spec.p[1] + 76, spec.p[2]], -t * 0.4);
          for (k = 0; k < 18; k++) {
            a = k / 18 * TAU;
            pen.part(topf, 'box', [Math.sin(a) * 14.6, 0.6, Math.cos(a) * 14.6], [1.5, 1.0, 1.5], KEYS[(k + Math.floor(t * 5)) % 5],
                  LIT);
          }
        }
      };
    });

    // --------------------------------------------------------- the saucer swing
    Rigs.register('ufo_swing', function (spec) {
      var n = spec.n || 10, r = spec.r || 9, L = spec.drop || 11, st = { a: null, last: 0 };
      return {
        radius: 60,
        draw: function (pen, t) {
          var cyc = t % 46, go = smooth(cyc / 7) * (1 - smooth((cyc - 34) / 8));
          var dt = clamp(t - st.last, 0, 0.1);
          if (st.a === null) st.a = t * 0.8;
          st.a += dt * (0.12 + go * 1.25);
          st.last = t;
          var f = frame(spec.p, st.a), k, a;
          pen.part(f, 'hemi', [0, 2.2, 0], [r * 2.5, 4.0, r * 2.5], CHROME, { m: 'metal' });
          pen.part(f, 'hemi', [0, -0.6, 0], [r * 2.5, 1.6, r * 2.5], CHROME_DARK, { m: 'metal', rx: PI });
          pen.part(f, 'hemi', [0, 5.6, 0], [8, 3.6, 8], N.pink, lit(0.85));
          for (k = 0; k < 20; k++) {
            a = k / 20 * TAU;
            pen.part(f, 'box', [Math.sin(a) * r * 1.24, 0.3, Math.cos(a) * r * 1.24], [1.1, 0.9, 1.1],
                  (k + Math.floor(t * 6)) % 2 ? N.pink : N.cyan, LIT);
          }
          var out = 0.12 + go * 0.95, tilt = Math.sin(t * 0.9) * 0.1 * go;
          for (k = 0; k < n; k++) {
            a = k / n * TAU;
            var arm = child(f, [Math.sin(a) * r, -0.6 + tilt * Math.sin(a) * 6, Math.cos(a) * r], 0, a, 0);
            var h = child(arm, [0, 0, 0], -out, 0, 0);
            pen.part(h, 'box', [-0.8, -L / 2, 0], [0.12, L, 0.12], '#c8d0e0');
            pen.part(h, 'box', [0.8, -L / 2, 0], [0.12, L, 0.12], '#c8d0e0');
            var c = child(h, [0, -L, 0], out * 0.4, 0, 0), col = ['#f0609e', '#34c8c0', '#f6d84a', '#7a48c8', '#f27a5e'][k % 5];
            pen.part(c, 'hemi', [0, 0.1, 0], [5.0, 1.1, 5.0], col, { m: 'metal' });
            pen.part(c, 'hemi', [0, -0.7, 0], [5.0, 0.8, 5.0], CHROME_DARK, { m: 'metal', rx: PI });
            if (pen.near) {
              person(pen, child(c, [0, -0.4, 0], 0, 0, 0),
                    { sit: 'chair', seat: 0.3, sitK: 1, t: t, hat: FESTIVE[(k * 2) % 3], hatColour: KEYS[k % 5], scale: 0.8,
                la: -2.6 * go - 0.3 + Math.sin(t * 5 + k) * 0.3, ra: -2.5 * go - 0.3 + Math.cos(t * 4.6 + k) * 0.3, lx: 0.4,
                    rx: 0.4 });
            }
            pen.part(c, 'hemi', [0, 1.9, 0], [3.3, 2.7, 3.3], '#c8fff0', { m: 'glass', a: 0.3 });
          }
        }
      };
    });

    // ----------------------------------------------------------- the cow-rousel
    /* Seven cows, held up by nothing, going round and up and down. */
    Rigs.register('ufo_cowrousel', function (spec) {
      var n = spec.n || 7, r = spec.r || 10, H = spec.h || 13, cows = null, st = { t0: -1000, more: 0 };
      return {
        radius: 40,
        event: function (kind) { if (kind === 'lure') st.t0 = Rigs.clock(); },
        // they like the tune
        update: function (dt, t) { var u = t - st.t0;
          if (u > REPLY && u < LURE) st.more += dt * 1.5 * smooth((u - REPLY) / 2) * smooth((LURE - u) / 2); },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 330) return;
          if (!cows) { cows = []; for (var q = 0; q < n; q++) cows.push(floatingCow(100 + q * 7, foilCow, 0.66)); }
          var turn = t * 0.34 + st.more, k;
          for (k = 0; k < n; k++) {
            var a = turn + k / n * TAU, y = spec.p[1] + 3.0 + Math.sin(t * 1.3 + k * 2.2) * 1.7;
            var x = spec.p[0] + Math.sin(a) * r, z = spec.p[2] + Math.cos(a) * r;
            cows[k](pen, [x, y, z], a + PI / 2, t, 0.1);
            var top = spec.p[1] + H, L = top - y - 1;
            pen.part(frame([x, y + 1 + L / 2, z], 0), 'cone', [0, 0, 0], [6.4, L + 2, 6.4], [N.green, N.pink, N.cyan][k % 3],
                  lit(0.13));
            pen.part(frame([x, top - 0.3, z], 0), 'cyl', [0, 0, 0], [2.2, 0.5, 2.2], [N.green, N.pink, N.cyan][k % 3], LIT);
          }
          var f = frame([spec.p[0], spec.p[1] + H + 1.0, spec.p[2]], turn);
          for (k = 0; k < 24; k++) {
            a = k / 24 * TAU;
            pen.part(f, 'box', [Math.sin(a) * 16.9, 0, Math.cos(a) * 16.9], [0.9, 0.9, 0.9],
                  (k + Math.floor(t * 5)) % 3 ? N.amber : N.white, LIT);
          }
        }
      };
    });
    /* A cow's own foil hat, folded to fit (drawn on the frame of its head). */
    function foilCow(pen, A, S) {
      var k = A.k, D = A.D, f = child(frame(S.pos, S.yaw), [0, 0, 0], S.pitch, 0, S.roll, k);
      var lx = Math.sin(S.lookYaw) * 1.6;
      pen.part(f, 'cone', [lx, D.bodyY + 2.55, 3.7], [1.0, 1.3, 1.0], CHROME, { m: 'metal', dec: 'ufo_foil', dw: 1 });
      pen.part(f, 'cyl', [lx, D.bodyY + 1.95, 3.7], [1.35, 0.1, 1.35], CHROME, { m: 'metal' });
    }

    // ------------------------------------------------------- the bumper saucers
    Rigs.register('ufo_bumpers', function (spec) {
      var n = spec.n || 6, W = (spec.w || 36) / 2 - 3, D = (spec.d || 21) / 2 - 3, st = { yaw: [] };
      function where(k, t) {
        var s = 0.32 + hash(k * 3.3) * 0.16;
        return [Math.sin(t * s + k * 2.4) * W * (0.55 + 0.45 * Math.sin(k * 1.9 + t * 0.07)),
                Math.sin(t * s * 1.37 + k * 1.7) * D * (0.6 + 0.4 * Math.cos(k + t * 0.05))];
      }
      return {
        radius: 50,
        draw: function (pen, t) {
          var pos = [], k, j;
          for (k = 0; k < n; k++) pos.push(where(k, t));
          // two that are nearly touching bounce: pushed apart by as much as they overlap
          for (k = 0; k < n; k++) for (j = k + 1; j < n; j++) {
            var dx = pos[k][0] - pos[j][0], dz = pos[k][1] - pos[j][1], d = Math.hypot(dx, dz) || 1, over = 5.6 - d;
            if (over > 0) { pos[k][0] += dx / d * over / 2; pos[k][1] += dz / d * over / 2; pos[j][0] -= dx / d * over / 2;
              pos[j][1] -= dz / d * over / 2; }
          }
          for (k = 0; k < n; k++) {
            var q = where(k, t + 0.1), yaw = Math.atan2(q[0] - pos[k][0], q[1] - pos[k][1]);
            st.yaw[k] = st.yaw[k] === undefined ? yaw : Rigs.approachAngle(st.yaw[k], yaw, 3, 0.016);
            var c = ['#f0609e', '#34c8c0', '#f6d84a', '#7a48c8', '#58c24a', '#f27a5e'][k % 6];
            var f = frame([spec.p[0] + clamp(pos[k][0], -W, W), spec.p[1], spec.p[2] + clamp(pos[k][1], -D, D)], st.yaw[k]);
            pen.part(f, 'torus', [0, 0.95, 0], [5.4, 4.4, 5.4], '#1b1d2e');
            pen.part(f, 'hemi', [0, 1.75, 0], [4.8, 1.3, 4.8], c, { m: 'metal' });
            pen.part(f, 'cyl', [0, 0.5, 0], [4.0, 0.8, 4.0], INK);
            for (j = 0; j < 8; j++) pen.part(f, 'box', [Math.sin(j * PI / 4) * 2.72, 0.95, Math.cos(j * PI / 4) * 2.72],
                  [0.4, 0.4, 0.4], (j + Math.floor(t * 7)) % 2 ? N.white : c, LIT);
            person(pen, child(f, [0, 0.5, -0.3], 0, 0, 0),
                  { sit: 'chair', seat: 1.0, t: t, scale: 0.86, hat: FESTIVE[(k + 1) % 3], hatColour: KEYS[k % 5],
              aimL: [0.4, 1.1, 1.6], aimR: [-0.4, 1.1, 1.6], turn: Math.sin(t * 0.9 + k * 2) * 0.6, lean: 0.1 });
            pen.part(f, 'box', [0, 7.6, -2.0], [0.16, 13.4, 0.16], CHROME, { m: 'metal' });
            if (hash(Math.floor(t * 9) + k * 13) < 0.18) {
              pen.part(f, 'box', [0, 14.6, -2.0], [0.7, 0.5, 0.7], '#d8f4ff', LIT);
              bloom(pen, point(f, [0, 14.4, -2.0]), 2.6, 3);
            }
          }
        }
      };
    });

    // --------------------------------------------------------------- the pies
    Rigs.register('ufo_pies', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 150) return;
          for (var k = 0; k < 5; k++) {
            var a = t * 0.8 + k * TAU / 5, r = (spec.r || 9) * (0.75 + 0.25 * Math.sin(t * 0.5 + k));
            var f = frame([spec.p[0] + Math.cos(a) * r * 1.2, spec.p[1] + Math.sin(t * 1.7 + k * 1.9) * 0.7,
                    spec.p[2] + Math.sin(a) * r], t * 5 + k);
            var g = child(f, [0, 0, 0], 0.16, 0, 0);
            pen.part(g, 'cyl', [0, 0, 0], [2.4, 0.5, 2.4], '#d89a4a');
            pen.part(g, 'cyl', [0, 0.32, 0], [2.0, 0.2, 2.0], ['#f0609e', '#7a48c8', '#f6d84a'][k % 3]);
            pen.part(g, 'hemi', [0, 0.7, 0], [1.0, 0.7, 1.0], '#fff6e8');
            for (var j = 0; j < 4; j++) pen.part(g, 'box', [Math.sin(j * PI / 2) * 1.2, -0.05, Math.cos(j * PI / 2) * 1.2],
                  [0.3, 0.3, 0.3], N.green, LIT);
          }
        }
      };
    });

    // --------------------------------------------------------- the martian march
    /* Tin ones on three rails, a step every half second, all going left.  A
       shot anywhere near knocks one flat; it is back by the next step but six. */
    Rigs.register('ufo_gallery', function (spec) {
      var W = spec.w || 34, rows = [[3.4, 0, 6, 0], [6.6, -0.5, 5, 1], [9.6, -1.0, 6, 2]], hit = {};
      return {
        radius: 30,
        event: function (kind) {
          if (kind !== 'shot' && kind !== 'kill' && kind !== 'blast') return;
          var t = Rigs.clock(), r = Math.floor(hash(t * 3.7) * 3);
          hit[r + ',' + Math.floor(hash(t * 9.1) * rows[r][2])] = t;
        },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 260) return;
          var step = Math.floor(t * 2), ease = smooth(frac(t * 2) * 3);
          for (var r = 0; r < 3; r++) {
            var row = rows[r], n = row[2], gap = W / n;
            pen.part(frame(spec.p, 0), 'box', [0, row[0] - 1.6, row[1]], [W + 2, 0.4, 0.6], CHROME_DARK, { m: 'metal' });
            for (var k = 0; k < n; k++) {
              var u = frac((k * gap + (step + ease) * 1.1 * (r % 2 ? 1 : -1)) / W), x = (u - 0.5) * W;
              var down = hit[r + ',' + k] ? t - hit[r + ',' + k] : 99,
                  flat = down < 0.15 ? down / 0.15 : (down < 3 ? 1 : Math.max(0, 1 - (down - 3) * 4));
              var f = child(frame([spec.p[0] + x, spec.p[1] + row[0] - 1.4, spec.p[2] + row[1]], 0), [0, 0, 0], -flat * 1.5, 0, 0);
              pen.part(f, 'box', [0, 1.3 + (step + k) % 2 * 0.16, 0], [2.7, 2.6, 0.2], WHITE,
                    { a: -1, m: 'neon', dec: 'ufo_martian' + (r * 2 + (step + k) % 2) });
              pen.part(f, 'box', [0, 0.1, -0.12], [0.3, 0.9, 0.2], CHROME_DARK, { m: 'metal' });
            }
          }
          // somebody's score, which only ever goes up
          pen.part(frame(spec.p, 0), 'box', [0, 12.0, 0.4], [10, 1.4, 0.2], '#0a0e20', LIT);
          for (k = 0; k < 6; k++) if (hash(Math.floor(t * 3) + k) > 0.3) pen.part(frame(spec.p, 0), 'box',
                [-3.6 + k * 1.44, 12.0, 0.56], [0.9, 0.9, 0.1], N.red, LIT);
        }
      };
    });

    // --------------------------------------------------------------- the big claw
    Rigs.register('ufo_claw', function (spec) {
      var CYC = 13, R = spec.r || 5, drop = spec.drop || 11, COLS = ['#58c24a', '#f0609e', '#f6d84a', '#34c8c0', '#7a48c8'];
      return {
        radius: 24,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 260) return;
          var n = Math.floor(t / CYC), u = t - n * CYC;
          function spot(k) { return [(hash(k * 3.1) - 0.5) * 2 * R, (hash(k * 5.7) - 0.5) * 2 * R]; }
          var a = spot(n - 1), b = spot(n), k = smooth(u / 4), x = lerp(a[0], b[0], k), z = lerp(a[1], b[1], k);
          var down = u < 4.4 ? 0 : (u < 6.4 ? smooth((u - 4.4) / 2) : (u < 7.2 ? 1 : 1 - smooth((u - 7.2) / 2.4)));
          var shut = u < 6.4 ? 0 : (u < 11 ? smooth((u - 6.4) / 0.6) : 1 - smooth((u - 11) / 0.4));
          var L = 1.6 + down * drop, f = frame([spec.p[0] + x, spec.p[1], spec.p[2] + z], 0);
          pen.part(frame(spec.p, 0), 'box', [0, 0.1, z], [15, 0.5, 0.7], CHROME, { m: 'metal' });
          pen.part(f, 'box', [0, 0, 0], [2.0, 0.9, 1.6], '#d8323f');
          pen.part(f, 'box', [0, -L / 2, 0], [0.2, L, 0.2], INK);
          var g = child(f, [0, -L, 0], 0, u * 0.4, Math.sin(u * 5) * 0.06 * (1 - down));
          pen.part(g, 'hemi', [0, 0, 0], [3.0, 1.3, 3.0], CHROME, { m: 'metal' });
          pen.part(g, 'cyl', [0, -0.75, 0], [1.6, 0.3, 1.6], N.green, LIT);
          for (var j = 0; j < 3; j++) {
            var h = child(child(g, [0, -0.5, 0], 0, j * TAU / 3, 0), [0, 0, 1.2], -0.75 + shut * 0.75, 0, 0);
            pen.part(h, 'box', [0, -0.9, 0], [0.4, 2.0, 0.4], CHROME, { m: 'metal' });
            pen.part(child(h, [0, -1.8, 0], 0.9, 0, 0), 'box', [0, -0.6, 0], [0.36, 1.4, 0.36], CHROME, { m: 'metal' });
          }
          // it has one!  It has -- no
          var got = u > 6.6 && u < 10.2, lost = u - 10.2, c = COLS[n % 5 < 0 ? 0 : n % 5];
          if (got || (lost > 0 && lost < 1.4)) {
            var fall = got ? 0 : Math.min(drop - 1.2, 31 * lost * lost);
            pen.part(child(g, [0, -2.7 - fall, 0], lost > 0 ? lost * 3 : 0.2, n, 0.3), 'box', [0, 0, 0], [2.3, 2.3, 2.3], c,
                  { dec: 'ufo_plush' });
          }
          pen.part(frame(spec.p, 0), 'box', [0, -0.55, 7.0], [14, 0.4, 0.4], Math.floor(t * 4) % 2 ? N.amber : N.pink, LIT);
          pen.part(frame(spec.p, 0), 'box', [0, -0.55, -7.0], [14, 0.4, 0.4], Math.floor(t * 4) % 2 ? N.pink : N.amber, LIT);
        }
      };
    });

    // ------------------------------------------------- the theremin, and friends
    Rigs.register('ufo_theremin', function (spec) {
      var st = { at: -20 };
      return {
        radius: 24,
        update: function (dt, t, ctx) {
          if (t - st.at > 13) { st.at = t; told(ctx, 'll_ufo_theremin', spec.p, 70, 0.8); }
        },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 200) return;
          var f = frame(spec.p, spec.yaw || 0), u = t - st.at, hi = Math.sin(t * 1.1) * 0.5 + Math.sin(t * 0.43) * 0.4;
          pen.part(f, 'box', [0, 1.6, 2.2], [0.3, 3.2, 0.3], CHROME, { m: 'metal' });
          pen.part(f, 'rbox', [0, 3.5, 2.2], [2.8, 1.1, 1.3], '#7a5335');
          pen.part(f, 'box', [-1.2, 5.0, 2.2], [0.14, 2.4, 0.14], '#e8c86a', { m: 'metal' });
          pen.part(f, 'torus', [2.0, 3.6, 2.2], [1.5, 0.8, 1.5], '#e8c86a', { m: 'metal' });
          pen.part(f, 'box', [0, 3.5, 2.88], [1.8, 0.4, 0.06], N.cyan, LIT);
          person(pen, f, { t: t, hat: FEST.foil, kit: ['tie'], aimR: [-1.0, 2.1 + hi * 0.4, 1.5 + hi * 0.4],
                  aimL: [1.5, 1.8 + Math.sin(t * 2.1) * 0.25, 1.6],
                           nod: -0.15 + Math.sin(t * 1.1) * 0.12, sway: Math.sin(t * 0.9) * 0.08, tilt: Math.sin(t * 0.7) * 0.15 });
          for (var k = 0; k < 6; k++) {
            var q = frac(t * 0.22 + k / 6), a = k * 2.4 + t * 0.4;
            if (u > 7) continue;
            var g = frame(point(f, [Math.sin(a) * (1 + q * 3) - 1, 5 + q * 8, 2.2 + Math.cos(a) * q * 2]), t + k);
            pen.part(g, 'sph', [0, 0, 0], [0.7, 0.55, 0.5], KEYS[k % 5], lit(1 - q));
            pen.part(g, 'box', [0.3, 0.7, 0], [0.12, 1.5, 0.12], KEYS[k % 5], lit(1 - q));
          }
        }
      };
    });
    Rigs.register('ufo_backing', function (spec) {
      return {
        radius: 20,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 170) return;
          for (var k = 0; k < 3; k++) {
            var f = child(frame(spec.p, spec.yaw || 0), [(k - 1) * 4.2, 0, k === 1 ? 1.4 : 0], 0, 0, 0), b = t * 2.1;
            person(pen, f, { t: t, hat: FEST.mask, la: -1.3 + Math.sin(b) * 0.9, ra: -1.3 - Math.sin(b) * 0.9, lx: 0.5, rx: 0.5,
                             bob: -Math.abs(Math.sin(b)) * 0.12, sway: Math.sin(b) * 0.16, ll: Math.sin(b) * 0.16,
                                 rl: -Math.sin(b) * 0.16,
                             twist: Math.sin(b * 0.5) * 0.3 });
          }
        }
      };
    });

    // ----------------------------------------------------- the one that rings space
    Rigs.register('ufo_striker', function (spec) {
      var CYC = 8.5, H = spec.h || 28, st = { rang: -1 };
      function score(n) { return hash(n * 7.7) < 0.2 ? 1 : 0.25 + hash(n * 3.9) * 0.6; }
      return {
        radius: 50,
        update: function (dt, t, ctx) {
          var n = Math.floor(t / CYC), u = t - n * CYC;
          if (u > 3.0 && u < 3.3 && st.rang !== n) { st.rang = n;
            told(ctx, score(n) >= 1 ? 'll_ufo_ring' : 'll_ufo_thud', spec.p, 80, 0.7); }
        },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 300) return;
          var n = Math.floor(t / CYC), u = t - n * CYC, s = score(n), f = frame(spec.p, spec.yaw || 0);
          var v = u < 2.6 ? 0 : (u < 3.1 ? smooth((u - 2.6) / 0.5) * s : (u < 5 ? s : Math.max(0, s - (u - 5) * 0.6)));
          for (var k = 0; k < 14; k++) {
            var lvl = (k + 0.5) / 14, on = lvl < v;
            pen.part(f, 'box', [0, 1.2 + lvl * H, 0.2], [2.0, 1.5, 0.3], on ? KEYS[Math.min(4, Math.floor(lvl * 5))] : '#2a2f52',
                  LIT);
          }
          var swing = u < 2.2 ? 0 : (u < 2.45 ? (u - 2.2) / 0.25 : (u < 2.7 ? 1 - (u - 2.45) / 0.25 * 1.0 : 0)),
              lift = u > 1.2 && u < 2.2 ? smooth(u - 1.2) : 0;
          var g = child(f, [0, -0.4, 4.4], 0, PI, 0), arm = -0.6 - (lift + swing) * 2.1;
          person(pen, g, { t: t, hat: FEST.antennae, la: arm, ra: arm, lx: -0.05, rx: -0.05,
                  lean: 0.1 + (u > 2.45 && u < 3.2 ? 0.45 : 0),
                           hold: function (p2, h) {
                             var m = child(h, [0, 0, 0], arm + 1.4, 0, 0);
                             p2.part(m, 'box', [0, 1.4, 0], [0.2, 3.2, 0.2], '#7a5335');
                             p2.part(m, 'cyl', [0, 3.0, 0], [1.1, 1.8, 1.1], '#d8323f', { rx: PI / 2 });
                           } });
          if (s >= 1 && u > 3.0 && u < 6) {                    // it rang.  Somebody looks down
            var top = point(f, [0, H + 4.5, 0.2]), q = u - 3.0;
            pen.part(frame([top[0], top[1] + 60, top[2]], 0), 'cyl', [0, 0, 0], [1.4, 120, 1.4], N.amber, lit(0.5 * (1 - q / 3)));
            bloom(pen, top, 9 + Math.sin(q * 20) * 2, 4);
          }
        }
      };
    });

    // ----------------------------------------------------------- strings of lights
    Rigs.register('ufo_strings', function (spec) {
      var pts = spec.lines_path || [], bulbs = [], wires = [], k;
      for (k = 0; k + 1 < pts.length; k += 2) {
        var a = pts[k], b = pts[k + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), n = Math.max(3, Math.round(L / 3.6)),
            prev = a;
        for (var i = 1; i <= n; i++) {
          var u = i / n, p = [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - Math.sin(u * PI) * L * 0.07, lerp(a[2], b[2], u)];
          wires.push([prev, p]);
          if (i < n) bulbs.push(p);
          prev = p;
        }
      }
      return {
        radius: 160,
        draw: function (pen, t) {
          for (var q = 0; q < wires.length; q++) if (pen.away(wires[q][0]) < 170) pen.rod(wires[q][0], wires[q][1], 0.09, INK, null,
                'box');
          for (q = 0; q < bulbs.length; q++) {
            if (pen.away(bulbs[q]) > 260) continue;
            var on = (q + Math.floor(t * 2.4)) % 3, c = KEYS[q % 5];
            pen.part(frame([bulbs[q][0], bulbs[q][1] - 0.45, bulbs[q][2]], 0), 'sph', [0, 0, 0], [0.7, 0.8, 0.7],
                  on ? c : mix(c, INK, 0.55), LIT);
          }
        }
      };
    });

    // ------------------------------------------------------------ a real one
    /* Everybody else is in costume.  He has a stall, a till, three fingers on
       each hand and no idea why nobody has said anything. */
    Rigs.register('ufo_vendor', function (spec) {
      var st = { look: 0, wave: 0, said: -30 };
      return {
        radius: 20,
        update: function (dt, t, ctx) {
          var who = nearest(ctx, spec.p, 26);
          var want = who ? Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) - (spec.yaw || 0) : Math.sin(t * 0.4) * 0.6;
          st.look = Rigs.approachAngle(st.look, clamp(want, -1.4, 1.4), 4, dt);
          st.wave = approach(st.wave, who ? 1 : 0, 4, dt);
          if (who && t - st.said > 18) { st.said = t; told(ctx, 'll_ufo_zorb', spec.p, 40, 0.8); }
        },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 170) return;
          var f = frame(spec.p, spec.yaw || 0), SK = '#9fd6a8', DK = '#6fae86', br = Math.sin(t * 1.4) * 0.04, k, s;
          // the shirts: every one with the same number of arms, which is his only mistake
          for (k = 0; k < 4; k++) {
            var h = child(f, [-3.6 + k * 2.4, 7.6, -2.3], 0, 0, Math.sin(t * 0.9 + k) * 0.05),
                c = ['#f0609e', '#f6d84a', '#34c8c0', '#eef2fa'][k];
            pen.part(h, 'box', [0, -1.6, 0], [1.7, 2.2, 0.2], c, { dec: 'ufo_tshirt' });
            for (s = 0; s < 4; s++) pen.part(h, 'box', [(s % 2 ? 1 : -1) * 1.15, -0.95 - Math.floor(s / 2) * 0.9, 0],
                  [0.8, 0.6, 0.2], c, { rz: (s % 2 ? -1 : 1) * 0.5 });
          }
          pen.part(f, 'box', [0, 7.8, -2.3], [9.4, 0.16, 0.16], CHROME, { m: 'metal' });
          // him
          for (s = -1; s <= 1; s += 2) pen.part(f, 'rlimb', [s * 0.42, 0.95, 0], [0.5, 1.9, 0.5], SK);
          pen.part(f, 'rbox', [0, 2.7 + br, 0], [1.6, 1.9, 1.0], '#eef2fa', { dec: 'ufo_tshirt' });
          pen.part(f, 'cyl', [0, 3.9 + br, 0], [0.42, 0.7, 0.42], SK);
          var H = child(f, [0, 4.2 + br, 0], Math.sin(t * 0.8) * 0.05, st.look, Math.sin(t * 0.6) * 0.12);
          pen.part(H, 'egg', [0, 1.25, 0.05], [2.5, 2.9, 2.2], SK, { rx: PI });
          var blink = frac(t / 5.3) < 0.03 ? 0.1 : 1;
          for (s = -1; s <= 1; s += 2) {
            pen.part(H, 'sph', [s * 0.62, 1.25, 0.82], [0.86, 1.25 * blink, 0.5], '#07070d', { rz: s * 0.5, m: 'metal' });
            pen.part(H, 'sph', [s * 0.62 - 0.12, 1.52, 1.06], [0.16, 0.2, 0.08], '#ffffff', LIT);
          }
          pen.part(H, 'box', [0, 0.36, 0.86], [0.34, 0.07, 0.06], DK);
          for (s = -1; s <= 1; s += 2) {
            var up = s > 0 ? st.wave : 0;
            var a = child(f, [s * 0.95, 3.45 + br, 0], -0.75 - up * 1.9, 0, s * (0.15 + up * 0.5 + Math.sin(t * 9) * 0.25 * up));
            pen.part(a, 'rlimb', [0, -1.1, 0], [0.36, 2.3, 0.36], SK);
            for (k = -1; k <= 1; k++) pen.part(child(a, [0, -2.2, 0], 0, 0, k * 0.35), 'rlimb', [0, -0.35, 0], [0.15, 0.8, 0.15],
                  SK);
          }
          pen.part(f, 'rbox', [2.6, 4.2, 3.4], [1.5, 1.0, 1.2], '#8391ac', { m: 'metal' });
          pen.part(f, 'box', [2.6, 5.0, 3.6], [1.1, 0.5, 0.1], frac(t * 0.5) < 0.5 ? N.green : '#1e4a30', LIT);
        }
      };
    });

    // ------------------------------------------------------- the stage's lights
    /* The wall behind the keyboard, twelve by five, and the five big keys.
       Left to itself it hums to itself in colours, and now and then it asks. */
    var ASK = ['.1..1.', '.1..1.', '.1111.', '.1..1.', '.1..1.'];
    Rigs.register('ufo_wall', function (spec) {
      var st = { t0: -1000, clear: -1000 };
      return {
        radius: 60,
        event: function (kind) { if (kind === 'lure') st.t0 = Rigs.clock(); else if (kind === 'cleared') st.clear = Rigs.clock(); },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 620) return;
          var u = t - st.t0, note = u >= 0 && u < 5 * BEAT ? Math.floor(u / BEAT) : -1;
          var ru = u - REPLY, back = ru >= 0 && ru < 5 * BEAT ? Math.floor(ru / BEAT) : -1;
          var f = frame(spec.p, PI), i, j, c, b;
          for (j = 0; j < 5; j++) for (i = 0; i < 12; i++) {
            var x = -(i - 5.5) * 5.2, y = (j - 2) * 3.4;
            if (note >= 0) {                                  // each note owns a slab of the wall
              var d = Math.abs(i - (1 + note * 2.5)), on = d + Math.abs(j - 2) * 0.6 < 2.3 + frac(u / BEAT) * 1.4;
              c = KEYS[note]; b = on ? 1 - frac(u / BEAT) * 0.4 : 0.06;
            } else if (back >= 0) {                           // and when it comes back, all of it
              c = KEYS[back]; b = 0.25 + 0.75 * Math.pow(1 - frac(ru / BEAT), 0.7) * (((i + j) % 2) ? 0.7 : 1);
            } else if (u >= 0 && u < LURE) {
              var r = Math.hypot(i - 5.5, (j - 2) * 1.3); c = KEYS[Math.floor(frac(r * 0.09 - t * 0.55) * 5)];
              b = 0.55 + 0.45 * Math.sin(r * 1.4 - t * 7);
            } else if (t - st.clear < 9) {
              c = (i + j + Math.floor(t * 5)) % 2 ? N.green : N.white; b = 0.8;
            } else {
              var talk = t % 24;
              if (talk < 4) {                                 // HELLO, a letter of it
                b = ASK[4 - j].charAt(Math.floor(i / 2)) === '1' ? 1 : 0.05; c = N.lime;
              } else {
                b = 0.12 + 0.6 * Math.pow(Math.max(0, Math.sin(i * 0.55 + t * 0.9) * Math.cos(j * 0.8 - t * 0.6)), 2);
                c = KEYS[(Math.floor(i / 3 + t * 0.12) + j) % 5];
              }
            }
            pen.part(f, 'box', [x, y, 0], [4.4, 2.7, 0.2], mix('#1a2042', c, clamp(b, 0, 1)), LIT);
          }
          // the keys: five wide ones and whoever is on them
          var K = frame([spec.p[0], spec.p[1] - 5.2, spec.p[2] - 17.5], PI);
          for (i = 0; i < 5; i++) {
            var hit = note === i || (u > LURE && Math.sin(t * 2 + i * 1.3) > 0.94);
            pen.part(K, 'box', [-(i - 2) * 4.4, hit ? -0.1 : 0.08, 0], [4.0, 0.36, 2.6], mix('#c8d0e8', KEYS[i], hit ? 1 : 0.45),
                  LIT);
            if (hit) bloom(pen, point(K, [-(i - 2) * 4.4, 0.6, 0]), 5, [2, 4, 3, 0, 7][i]);
          }
        }
      };
    });

    // ----------------------------------------------------------- the landing strip
    /* Two rows of lights down Main Street, running to the crater. */
    Rigs.register('ufo_runway', function (spec) {
      var L = spec.length || 60, W = spec.w || 13, n = spec.n || 14;
      return {
        radius: 80,
        draw: function (pen, t) {
          for (var k = 0; k < n; k++) {
            var u = k / (n - 1), z = spec.p[2] + (u - 0.5) * L, run = frac(t * 0.9 - u * 1.6), b = Math.pow(1 - run, 3);
            for (var s = -1; s <= 1; s += 2) {
              var p = [spec.p[0] + s * W, spec.p[1] + 0.3, z];
              if (s < 0 && spec.gap && z > spec.gap[0] && z < spec.gap[1]) continue;
              pen.part(frame(p, 0), 'box', [0, 0, 0], [0.9, 0.5, 0.9], mix('#3a4a30', k % 3 ? N.lime : N.white, 0.25 + 0.75 * b),
                    LIT);
              if (b > 0.25) bloom(pen, p, 1.2 + b * 2.4, k % 3 ? 1 : 6);
            }
          }
          // and down the middle, arrows for anybody lost
          for (k = 0; k < 4; k++) {
            var on = Math.floor(t * 3) % 4 === k;
            var f = frame([spec.p[0], spec.p[1] + 0.1, spec.p[2] - L * 0.32 + k * 5.4], 0);
            for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.1, 0, 0], [0.5, 0.08, 3.2], on ? N.lime : '#3a4a30',
                  { m: 'neon', ry: -s * 0.75 });
          }
        }
      };
    });

    // --------------------------------------------------------------- arrivals
    /* A board of flaps, twenty-two to a line, five lines, every letter turning
       over on its own till it comes to the right one. */
    var FLIGHTS = ['2203 VENUS     LATE   ', '2207 MARS      LANDED ', '2211 THE MOON  FULL   ', '2218 ZETA 9    SECRET ',
                   '2226 PLUTO     DEMOTED', '2231 SATURN    CIRCLING', '2240 A FIELD   CORN   ', '2251 NOWHERE   EARLY  ',
                   '2259 PRUITTS   ONE COW', '2306 ORION     GATE 1 ', '2314 DUST      SETTLED', '2329 HOME      ASK MUM',
                   '1953 HERE      LANDED ', '2347 THE SUN   TOO HOT', '0000 YOU       IGNORED'];
    Rigs.register('ufo_arrivals', function (spec) {
      var W = spec.w || 48, H = spec.h || 13, cols = 22, rows = 5, PER = 11, cw = W / cols, rh = H / rows,
          st = { heard: -1, lure: -1000, wave: -1000 };
      var ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
      function line(n) { return FLIGHTS[((n % FLIGHTS.length) + FLIGHTS.length) % FLIGHTS.length]; }
      return {
        radius: 60,
        event: function (kind) { if (kind === 'lure') st.lure = Rigs.clock(); else if (kind === 'wave') st.wave = Rigs.clock(); },
        update: function (dt, t, ctx) {
          var n = Math.floor(t / PER);
          if (n !== st.heard) { if (st.heard >= 0) told(ctx, 'll_ufo_flaps', spec.p, 90, 0.6); st.heard = n; }
        },
        draw: function (pen, t) {
          var far = pen.away(spec.p);
          if (far > 420) return;
          var n = Math.floor(t / PER), u = t - n * PER, f = frame(spec.p, spec.yaw || 0), here = t - st.lure < 20,
              due0 = t - st.wave < 14;
          for (var r = 0; r < rows; r++) {
            var now = here && r === 0 ? '0000 EVERYONE  LOOK UP' : (due0 && r === 0 ? 'NOW  VISITORS  LANDING' : line(n + r)),
                was = line(n - 1 + r);
            for (var c = 0; c < cols; c++) {
              var a = now.charAt(c), b = was.charAt(c), due = 0.25 + c * 0.055 + r * 0.14, turning = u < due && a !== b;
              var ch = turning ? ABC.charAt(Math.floor(hash(Math.floor(t * 16) + c * 7 + r * 31) * 36)) : a;
              if (ch === ' ') { if (far < 140) pen.part(f, 'box', [(c - 10.5) * -cw * -1, (2 - r) * rh, 0.08],
                      [cw * 0.9, rh * 0.84, 0.1], '#10142a'); continue; }
              var tip = turning ? Math.sin(t * 50 + c) * 0.5 : 0, late = c > 14;
              pen.part(f, 'box', [(c - 10.5) * cw, (2 - r) * rh, 0.12], [cw * 0.9, rh * 0.84, 0.12],
                       r === 0 && here ? N.green : (r === 0 && due0 ? (Math.floor(t * 3) % 2 ? N.red : '#6a1a24') : (late ? N.amber : N.white)), { m: 'neon', dec: 'ufo_l_' + ch, rx: tip });
            }
          }
        }
      };
    });

    // --------------------------------------------------------------- the laundry
    Rigs.register('ufo_dryers', function (spec) {
      var n = spec.n || 4, gap = spec.gap || 4.6, SOCK = ['#f0609e', '#34c8c0', '#f6d84a', '#7a48c8', '#f27a5e', '#eef2fa'];
      return {
        radius: 16,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          var f = frame(spec.p, spec.yaw || 0);
          for (var k = 0; k < n; k++) for (var lvl = 0; lvl < 2; lvl++) {
            var c = child(f, [(k - (n - 1) / 2) * gap, 2.6 + lvl * 4.7, 2.66], 0, 0, 0), door3 = k === 2 && lvl === 0;
            pen.part(c, 'torus', [0, 0, 0], [3.9, 1.6, 3.9], door3 ? N.green : CHROME, { m: door3 ? 'neon' : 'metal', rx: PI / 2 });
            pen.part(c, 'cyl', [0, 0, -0.1], [3.1, 0.2, 3.1], door3 ? '#0c2a1c' : '#1a2036', { rx: PI / 2 });
            if (door3) {                                      // where they go
              for (var s = 0; s < 4; s++) {
                var q = frac(t * 0.5 + s / 4), rr = 2.7 * (1 - q);
                pen.part(c, 'torus', [0, 0, 0.12], [rr, 1.2, rr], mix(N.green, '#ffffff', q),
                      { m: 'neon', rx: PI / 2, a: 0.3 + 0.7 * q });
              }
              for (s = 0; s < 3; s++) {
                var p = frac(t * 0.32 + s / 3), a = p * 9 + s * 2, d = 1.4 * (1 - p);
                pen.part(child(c, [Math.cos(a) * d, Math.sin(a) * d, 0.4 - p * 0.3], 0, 0, a), 'box', [0, 0, 0],
                      [0.9 * (1 - p * 0.8), 0.4 * (1 - p * 0.8), 0.2], SOCK[(s + Math.floor(t * 0.32 + s / 3)) % 6]);
              }
              bloom(pen, point(c, [0, 0, 0.8]), 5.4, 0);
            } else if ((k + lvl) % 3 !== 2) {
              for (s = 0; s < 4; s++) {
                a = -t * 5.2 + s * 1.7 + k; d = 0.9 + 0.3 * Math.sin(t * 7 + s * 2);
                pen.part(child(c, [Math.cos(a) * d, Math.sin(a) * d, 0.1], 0, 0, a * 1.3), 'box', [0, 0, 0], [1.0, 0.5, 0.2],
                      SOCK[(s + k * 2 + lvl) % 6]);
              }
            }
            pen.part(c, 'box', [1.5, 2.05, 0.1], [0.5, 0.3, 0.12], Math.sin(t * 3 + k * 2 + lvl) > 0 ? N.red : '#4a1a1a', LIT);
          }
        }
      };
    });

    // ------------------------------------------------------------- the press
    Rigs.register('ufo_press', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          var f = frame(spec.p, 0), k;
          for (k = 0; k < 3; k++) {
            var g = child(f, [0, 3.6 + k * 1.5, -2.0 - (k % 2) * 0.9], (k % 2 ? 1 : -1) * t * 6, 0, 0);
            pen.part(g, 'cyl', [0, 0, 0], [1.3, 8.2, 1.3], k === 1 ? '#eef2fa' : INK, { rz: PI / 2 });
            pen.part(g, 'box', [0, 0.62, 0], [8.0, 0.12, 0.3], '#d8323f');
          }
          // the edition, sheet after sheet, off the top and down on to the pile
          for (k = 0; k < 5; k++) {
            var q = frac(t * 0.55 + k / 5), z = -3 + q * 6.4, y = 7.4 + Math.sin(q * PI) * 1.4 - q * q * 5.8;
            pen.part(child(f, [0, y, z], -PI / 2 + 0.2 + q * 0.4, 0, Math.sin(t * 3 + k) * 0.05), 'box', [0, 0, 0],
                  [3.4, 2.6, 0.06], '#ece8d8', { dec: 'ufo_paper' });
          }
          for (k = 0; k < 4; k++) pen.part(f, 'box', [0, 0.2 + k * 0.4, 3.4], [3.5, 0.38, 2.7], k % 2 ? '#ece8d8' : '#dcd8c6');
        }
      };
    });

    // ------------------------------------------------- the dummies in the outfitter's
    /* In the stock, so that you can see how it hangs.  One of them -- not
       always the same one -- would like to see how you hang. */
    Rigs.register('ufo_dummies', function (spec) {
      var at = spec.at || [], look = [];
      return {
        radius: 20,
        draw: function (pen, t, ctx) {
          if (pen.away(spec.p) > 80) return;
          var alive = Math.floor(hash(Math.floor(t / 40)) * at.length), who = nearest(ctx, spec.p, 30);
          for (var k = 0; k < at.length; k++) {
            var p = [spec.p[0] + at[k][0], spec.p[1], spec.p[2] + at[k][1]], f = frame(p, at[k][2] || 0),
                c = [ALIEN, '#8a93b0', '#6ad25a'][k % 3];
            pen.part(f, 'cyl', [0, 0.15, 0], [2.2, 0.3, 2.2], CHROME, { m: 'metal' });
            pen.part(f, 'box', [0, 1.0, 0], [0.3, 1.6, 0.3], CHROME, { m: 'metal' });
            pen.part(f, 'rbox', [0, 2.3, 0], [1.9, 1.3, 1.1], c); pen.part(f, 'rbox', [0, 3.6, 0], [2.0, 1.6, 1.1], c);
            for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 1.3, 4.2, 0], 0, 0, s * 0.12), 'rlimb', [0, -0.95, 0],
                  [0.7, 2.0, 0.8], c);
            pen.part(f, 'box', [0, 3.6, 0.57], [0.16, 1.5, 0.04], INK);
            var want = 0;
            if (k === alive && who) want = clamp(Math.atan2(who.pos[0] - p[0], who.pos[2] - p[2]) - (at[k][2] || 0), -1.5, 1.5);
            look[k] = Rigs.approachAngle(look[k] || 0, want, 1.2, 0.016);
            var h = child(f, [0, 4.5, 0], 0, look[k], 0);
            pen.part(h, 'egg', [0, 0.95, 0], [1.9, 2.2, 1.7], c === '#8a93b0' ? '#c3cde0' : c, { rx: PI });
            for (s = -1; s <= 1; s += 2) pen.part(h, 'sph', [s * 0.42, 1.0, 0.66], [0.6, 0.86, 0.34], EYE, { rz: s * 0.45 });
          }
        }
      };
    });

    // ------------------------------------------------------------- the museum
    Rigs.register('ufo_mobile', function (spec) {
      var top = spec.top || 27, r = spec.r || 11;
      return {
        radius: 30,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 120) return;
          var f = frame(spec.p, t * 0.16), k, L = top - spec.p[1];
          var g = child(f, [0, Math.sin(t * 0.7) * 0.3, 0], 0.1 + Math.sin(t * 0.5) * 0.04, 0, 0.05);
          pen.part(g, 'hemi', [0, 0.9, 0], [r * 1.7, 1.8, r * 1.7], CHROME, { m: 'metal' });
          pen.part(g, 'hemi', [0, -0.8, 0], [r * 1.7, 1.6, r * 1.7], CHROME_DARK, { m: 'metal', rx: PI });
          pen.part(g, 'hemi', [0, 2.7, 0], [r * 0.66, 3.0, r * 0.66], '#8affc4', { m: 'neon', a: 0.7 });
          for (k = 0; k < 14; k++) {
            var a = k / 14 * TAU;
            pen.part(g, 'box', [Math.sin(a) * r * 0.76, -0.4, Math.cos(a) * r * 0.76], [0.9, 0.7, 0.9],
                  (k + Math.floor(t * 4)) % 2 ? N.amber : '#6a4a1a', LIT);
          }
          for (k = 0; k < 3; k++) { a = k / 3 * TAU;
            pen.rod(point(g, [Math.sin(a) * 5, 1.5, Math.cos(a) * 5]), [spec.p[0], top, spec.p[2]], 0.08, '#c8d0e0', null, 'box'); }
          // a few planets to scale, or so it says
          [[15, -2.5, 3.0, '#f27a5e', 0.22], [19, 1.0, 1.8, '#34c8c0', -0.3],
                [12, 2.5, 1.2, '#f6d84a', 0.5]].forEach(function (p, i) {
            var q = [spec.p[0] + Math.sin(t * p[4] + i * 2) * p[0] * 0.8, spec.p[1] + p[1],
                  spec.p[2] + Math.cos(t * p[4] + i * 2) * p[0] * 0.8];
            pen.part(frame(q, 0), 'sph', [0, 0, 0], [p[2], p[2], p[2]], p[3]);
            if (!i) pen.part(frame(q, 0), 'torus', [0, 0, 0], [p[2] * 2, 0.4, p[2] * 2], '#f6d84a', { rx: 0.4 });
            pen.rod([q[0], q[1] + p[2] / 2, q[2]], [q[0], top, q[2]], 0.05, '#c8d0e0', null, 'box');
          });
        }
      };
    });

    /* The Abduction Experience: a barrel of stars turning about a floor that
       is not.  It gets everybody. */
    Rigs.register('ufo_vortex', function (spec) {
      var r = (spec.r || 6) * 0.94, L = spec.length || 21;
      return {
        radius: 24,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 110) return;
          var rings = 9, n = 12;
          for (var j = 0; j < rings; j++) {
            var z = spec.p[2] + ((j + 0.5) / rings - 0.5) * L,
                f = child(frame([spec.p[0], spec.p[1], z], 0), [0, 0, 0], 0, 0, t * 0.9 + j * 0.23);
            for (var k = 0; k < n; k++) {
              var a = k / n * TAU, p = [Math.cos(a) * r, Math.sin(a) * r, 0], w = point(f, p);
              if (w[1] < spec.p[1] - 5.2) continue;            // (under the floor)
              var big = (k + j) % 3 === 0;
              pen.part(child(f, p, 0, 0, a), 'box', [0, 0, 0], [0.16, big ? 1.5 : 0.7, big ? 1.5 : 0.7],
                    big ? KEYS[(k + j) % 5] : (k % 2 ? N.violet : N.cyan), LIT);
            }
          }
          for (k = 0; k < 6; k++) {                            // and six long arms of light, the whole length of it
            a = k / 6 * TAU + t * 0.9;
            for (j = 0; j < 6; j++) {
              var b = a + j * 0.36, y = Math.sin(b) * r * 1.02;
              if (y < -5.0) continue;
              pen.part(child(frame([spec.p[0] + Math.cos(b) * r * 1.02, spec.p[1] + y, spec.p[2] + ((j + 0.5) / 6 - 0.5) * L], 0),
                      [0, 0, 0], 0, 0, b), 'box', [0, 0, 0], [0.1, 0.4, L / 6.4], k % 2 ? '#7a48ff' : '#ff44c4', LIT);
            }
          }
        }
      };
    });

    // the patient, who is papier mache and enjoys his work; and the surgeon, who does not
    Rigs.register('ufo_patient', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          var f = frame(spec.p, 0), up = smooth(Math.sin(t * 0.31) * 6 - 4.8), c = '#8ad26a', s;
          pen.part(f, 'rbox', [2.4, 0.5, 0], [3.4, 0.7, 1.7], c);
          for (s = -1; s <= 1; s += 2) pen.part(f, 'rlimb', [2.8, 0.45, s * 0.5], [0.6, 3.2, 0.6], c, { rz: PI / 2 });
          var b = child(f, [0.8, 0.5, 0], 0, 0, -up * 1.2);
          pen.part(b, 'rbox', [-1.3, 0.1, 0], [2.6, 1.0, 1.9], c);
          var h = child(b, [-2.6, 0.2, 0], 0, 0, up * 0.7);
          pen.part(h, 'egg', [-1.1, 0.1, 0], [2.0, 2.5, 2.1], c, { rz: PI / 2 });
          for (s = -1; s <= 1; s += 2) pen.part(h, 'sph', [-1.3, 0.95, s * 0.55], [0.9, 0.35, 0.6], EYE, { ry: s * 0.4 });
          var w = child(b, [-0.8, 0.3, 1.1], 0, 0, up * (1.4 + Math.sin(t * 8) * 0.3));
          pen.part(w, 'rlimb', [0.9, 0, 0], [0.5, 2.0, 0.5], c, { rz: PI / 2 });
          for (k = -1; k <= 1; k++) pen.part(w, 'rlimb', [2.2, k * 0.25, 0], [0.16, 0.7, 0.16], c, { rz: PI / 2 + k * 0.4 });
          var k, d = child(f, [0.4, -3.4, -4.2], 0, 0, 0);
          person(pen, d, { t: t, hat: FEST.foil, kit: ['apron'], aimR: [-0.6, 1.6 + Math.sin(t * 1.3) * 0.2, 1.8],
                  aimL: [0.7, 1.4, 1.7], nod: 0.2 - up * 0.5,
                           lean: 0.1 - up * 0.25, hold: function (p2, hh) {
                             p2.part(hh, 'box', [0, 0.3, 0.5], [0.12, 0.12, 1.6], '#c8d0e0', { m: 'metal' });
                           p2.part(hh, 'sph', [0, 0.3, 1.3], [0.5, 0.14, 0.7], '#c8d0e0', { m: 'metal' }); } });
        }
      };
    });

    // ---------------------------------------------------------- area whatever
    Rigs.register('ufo_mister', function (spec) {
      var H = spec.p[1] - spec.floor;
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          for (var j = 0; j < 4; j++) {
            pen.part(frame([spec.p[0], spec.p[1] - 0.5, spec.p[2] - 4.5 + j * 3], 0), 'box', [0, 0, 0], [11, 0.5, 0.5], CHROME,
                  { m: 'metal' });
            for (var k = 0; k < 6; k++) {
              var q = frac(t * 0.42 + hash(j * 7 + k * 3)), s = 1.2 + q * 3.4;
              pen.part(frame([spec.p[0] - 4.6 + k * 1.85 + Math.sin(t + k * 2 + j) * 0.3, spec.p[1] - 1 - q * (H - 2),
                        spec.p[2] - 4.5 + j * 3], 0),
                       'sph', [0, 0, 0], [s, s * 0.8, s], '#dff6ff', { a: 0.16 * (1 - q) + 0.02 });
            }
          }
        }
      };
    });

    /* What is in the tanks.  All of it is rubber.  Nearly all of it. */
    Rigs.register('ufo_specimens', function (spec) {
      var at = spec.at || [];
      var WHAT = [
        function (pen, f) {                                     // a rubber chicken
          pen.part(f, 'rbox', [0, 0, 0], [1.3, 1.9, 1.1], '#f6d84a'); pen.part(f, 'rlimb', [0, 1.5, 0], [0.5, 1.8, 0.5], '#f6d84a');
          pen.part(f, 'rbox', [0, 2.6, 0.1], [0.8, 0.8, 0.9], '#f6d84a');
          pen.part(f, 'box', [0, 3.1, 0], [0.2, 0.5, 0.7], '#d8323f');
          pen.part(f, 'box', [0, 2.5, 0.7], [0.4, 0.3, 0.5], '#f28a2e');
          for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.4, -1.6, 0], [0.2, 1.4, 0.2], '#f28a2e', { rz: s * 0.2 });
        },
        function (pen, f, t) {                                  // a green hand, waving
          pen.part(f, 'rbox', [0, 0, 0], [1.5, 1.7, 0.6], ALIEN);
          for (var k = -1; k <= 1; k++) pen.part(child(f, [k * 0.5, 0.8, 0], 0, 0, -k * 0.25 - Math.sin(t * 2 + k) * 0.15), 'rlimb',
                [0, 0.8, 0], [0.36, 1.7, 0.36], ALIEN);
          pen.part(f, 'cyl', [0, -1.2, 0], [1.1, 0.9, 1.1], ALIEN_DARK);
        },
        function (pen, f) {                                     // a duck, twice
          pen.part(f, 'rbox', [0, 0, 0], [1.6, 1.3, 2.0], '#f6d84a');
          for (var s = -1; s <= 1; s += 2) { pen.part(f, 'rbox', [s * 0.55, 1.2, 0.5], [0.85, 0.9, 0.85], '#f6d84a');
            pen.part(f, 'box', [s * 0.6, 1.1, 1.15], [0.5, 0.2, 0.5], '#f28a2e'); }
        },
        function (pen, f, t) {                                  // an eye.  Do not tap
          pen.part(f, 'sph', [0, 0, 0], [3.0, 3.0, 3.0], '#eef2fa');
          var g = child(f, [0, 0, 0], Math.sin(t * 0.9) * 0.3, Math.sin(t * 0.6) * 0.7, 0);
          pen.part(g, 'sph', [0, 0, 1.0], [1.7, 1.7, 1.3], '#34c8c0'); pen.part(g, 'sph', [0, 0, 1.4], [0.8, 0.8, 0.8], EYE);
        },
        function (pen, f) { pen.part(f, 'rbox', [0, 0.4, -0.4], [1.2, 2.4, 1.3], '#7a4a2a');
          pen.part(f, 'rbox', [0, -0.9, 0.4], [1.2, 0.9, 2.8], '#7a4a2a'); pen.part(f, 'box', [0, -1.4, 0.4], [1.3, 0.2, 2.9], INK);
        },
        function (pen, f) { pen.part(f, 'rbox', [0, 0.5, 0], [1.0, 2.2, 0.8], '#f0609e');
          pen.part(f, 'rbox', [0, -0.7, 0.6], [1.0, 0.9, 1.9], '#f0609e');
        pen.part(f, 'box', [0, 1.2, 0], [1.04, 0.3, 0.84], '#eef2fa');
        pen.part(f, 'box', [0, 0.6, 0], [1.04, 0.3, 0.84], '#eef2fa'); },
        function (pen, f) {                                     // the gnome, from the garden
          pen.part(f, 'rbox', [0, -0.5, 0], [1.5, 1.6, 1.2], '#3a6ad8');
          pen.part(f, 'rbox', [0, 0.7, 0], [1.0, 0.9, 0.9], '#f0c8a0');
          pen.part(f, 'box', [0, 0.1, 0.55], [1.1, 1.1, 0.3], '#ffffff');
          pen.part(f, 'cone', [0, 1.9, 0], [1.3, 1.8, 1.3], '#d8323f'); pen.part(f, 'box', [0, -1.6, 0], [1.4, 0.6, 1.3], INK);
        },
        function (pen, f) { pen.part(f, 'cone', [0, 1.0, 0], [2.6, 0.8, 2.6], '#f27a5e');
          pen.part(f, 'box', [0, -0.3, 0], [0.12, 2.4, 0.12], '#eef2fa'); }
      ];
      return {
        radius: 40,
        draw: function (pen, t) {
          for (var k = 0; k < at.length; k++) {
            var p = [spec.p[0] + at[k][0], spec.p[1] + Math.sin(t * 0.8 + k * 1.7) * 0.6, spec.p[2] + at[k][1]];
            if (pen.away(p) > 110) continue;
            WHAT[k % 8](pen, child(frame(p, t * 0.35 + k), [0, 0, 0], Math.sin(t * 0.6 + k) * 0.18, 0,
                    Math.cos(t * 0.5 + k) * 0.18), t);
            for (var j = 0; j < 5; j++) {
              var q = frac(t * 0.24 + hash(k * 9 + j)), a = j * 2.1 + t * 0.3, s = 0.2 + hash(k + j * 3) * 0.35;
              pen.part(frame([spec.p[0] + at[k][0] + Math.cos(a) * 2.2, spec.p[1] - 4 + q * 8.2,
                        spec.p[2] + at[k][1] + Math.sin(a) * 2.2], 0), 'sph', [0, 0, 0], [s, s, s], '#d8ffe4',
                { a: 0.6, m: 'neon' });
            }
          }
        }
      };
    });

    /* The sheet in the hangar.  It breathes.  Play the signal and whatever is
       under it tries to get up. */
    Rigs.register('ufo_sheet', function (spec) {
      var r = spec.r || 18, st = { t0: -1000 }, CLOTH = '#d6cfc0', FOLD = '#bfb7a6';
      return {
        radius: 40,
        event: function (kind) { if (kind === 'lure') st.t0 = Rigs.clock(); },
        update: function (dt, t, ctx) {
          var u = t - st.t0;
          if (u > REPLY && u < REPLY + 0.3 && st.said !== st.t0) { st.said = st.t0; told(ctx, 'll_ufo_wake', spec.p, 90, 0.9); }
        },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 150) return;
          var u = t - st.t0, up = u > REPLY && u < LURE ? smooth((u - REPLY) / 2) * (1 - smooth((u - LURE + 2) / 2)) : 0;
          var breath = Math.sin(t * 0.9) * 0.25, y = up * (2.6 + Math.sin(t * 5) * 0.4), k, a;
          var f = child(frame([spec.p[0], spec.p[1] + y, spec.p[2]], 0), [0, 0, 0], Math.sin(t * 3.1) * 0.03 * up, 0,
                Math.cos(t * 2.7) * 0.03 * up);
          pen.part(f, 'hemi', [0, 1.6 + breath * 0.5, 0], [r * 2, 3.4 + breath, r * 2], CLOTH, { dec: 'ufo_cloth', dw: 1 });
          pen.part(f, 'hemi', [0, 5.0 + breath, 0], [r * 1.05, 5.4, r * 1.05], CLOTH, { dec: 'ufo_cloth', dw: 1 });
          for (k = 0; k < 34; k++) {                             // the hang of it, fold by fold
            a = k / 34 * TAU;
            var h = child(child(f, [0, 0, 0], 0, a, 0), [0, 0.2, r * 0.985],
                  0.12 + Math.sin(t * 1.7 + k * 0.9) * (0.05 + up * 0.16), 0, 0), len = 3.6 + (k % 3) * 0.55;
            pen.part(h, 'box', [0, -len / 2, 0], [r * TAU / 34 * 1.12, len, 0.24], k % 2 ? CLOTH : FOLD);
          }
          for (k = 0; k < 5; k++) {                              // ropes, not that it would help
            a = k / 5 * TAU + 0.3;
            pen.rod(point(f, [Math.sin(a) * r * 0.5, 4.6, Math.cos(a) * r * 0.5]),
                  [spec.p[0] + Math.sin(a) * (r + 4), spec.floor, spec.p[2] + Math.cos(a) * (r + 4)], 0.16, '#8a6a3a', null, 'box');
          }
          // what gets out from under the edge of it
          var glow = 0.25 + 0.2 * Math.sin(t * 1.3) + up;
          for (k = 0; k < 12; k++) {
            a = k / 12 * TAU + t * (0.2 + up);
            pen.part(frame([spec.p[0] + Math.sin(a) * r * 0.8, spec.p[1] - 2.0 + y, spec.p[2] + Math.cos(a) * r * 0.8], a), 'box',
                  [0, 0, 0], [2.2, 0.5, 0.9], mix('#1e5a34', up > 0.3 ? KEYS[Math.floor(t * 4 + k) % 5] : N.green,
                  clamp(glow, 0, 1)), LIT);
          }
          if (up > 0.05) bloom(pen, [spec.p[0], spec.p[1] - 3, spec.p[2]], 30 * up, 0, 12);
        }
      };
    });

    // ------------------------------------------------------------- the diner
    /* A chandelier like a satellite up in the dome; the pies going round in
       their tower; the cook, who has not looked up yet; the jukebox. */
    Rigs.register('ufo_diner', function (spec) {
      var PIES = ['#d8323f', '#7a48c8', '#f6d84a', '#58c24a', '#f0609e'], st = { juke: -40 };
      return {
        radius: 46,
        update: function (dt, t, ctx) { if (t - st.juke > 47) { st.juke = t;
            told(ctx, 'll_ufo_juke', [spec.p[0] - 17, spec.p[1] + 3, spec.p[2] + 23], 34, 0.6); } },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 260) return;
          var P = spec.p, k, a, q, f = frame([P[0], P[1] + spec.top, P[2]], t * 0.22);
          // the chandelier
          pen.rod([P[0], P[1] + spec.top + 1.6, P[2]], [P[0], P[1] + spec.top + 6.0, P[2]], 0.3, CHROME, { m: 'metal' });
          pen.part(f, 'sph', [0, 0, 0], [3.4, 3.4, 3.4], '#e8c86a', { m: 'metal' });
          for (k = 0; k < 18; k++) {
            var y = 1 - 2 * (k + 0.5) / 18, r = Math.sqrt(1 - y * y), d = [Math.cos(k * 2.4) * r, y, Math.sin(k * 2.4) * r],
                L = 4.4 + (k % 3) * 1.5;
            var e = point(f, [d[0] * L, d[1] * L, d[2] * L]), c = KEYS[(k + Math.floor(t * 1.5)) % 5];
            pen.rod(point(f, [0, 0, 0]), e, 0.14, '#e8c86a', { m: 'metal' }, 'box');
            pen.part(frame(e, 0), 'sph', [0, 0, 0], [0.9, 0.9, 0.9], c, LIT);
            if (pen.near && k % 2) bloom(pen, e, 2.6, [2, 4, 3, 0, 7][(k + Math.floor(t * 1.5)) % 5]);
          }
          // the pies
          for (k = 0; k < 3; k++) {
            var g = frame([P[0], P[1] + 4.2 + k * 1.6, P[2]], t * (k % 2 ? -0.5 : 0.5)), R = 2.9 - k * 0.75;
            pen.part(g, 'cyl', [0, 0, 0], [R * 2, 0.16, R * 2], CHROME, { m: 'metal' });
            for (q = 0; q < 5 - k; q++) { a = q / (5 - k) * TAU;
              pen.part(g, 'cyl', [Math.sin(a) * R * 0.64, 0.32, Math.cos(a) * R * 0.64], [1.5 - k * 0.2, 0.44, 1.5 - k * 0.2],
                  '#d89a4a'); pen.part(g, 'cyl', [Math.sin(a) * R * 0.64, 0.58, Math.cos(a) * R * 0.64],
                [1.2 - k * 0.2, 0.14, 1.2 - k * 0.2], PIES[(q + k) % 5]); }
          }
          pen.part(frame([P[0], P[1] + 6.2, P[2]], 0), 'cyl', [0, 0, 0], [6.2, 5.0, 6.2], '#d8f4ff', { m: 'glass', a: 0.14 });
          pen.part(frame([P[0], P[1] + 9.0, P[2]], t), 'star', [0, 0, 0], [1.6, 1.6, 0.4], N.amber, LIT);
          // the cook, going from ring to ring, and a pancake that never quite lands
          var s = Math.floor(t / 7), mv = smooth(frac(t / 7) * 5), a0 = lerp(hash(s) * 4 - 2, hash(s + 1) * 4 - 2, mv),
              cp = [P[0] + Math.sin(a0) * 6.8, P[1], P[2] + Math.cos(a0) * 6.8];
          var flip = frac(t / 1.9), hi = Math.sin(flip * PI), cook = frame(cp, a0);
          person(pen, cook, { t: t, hat: function (p2, top, o) { (M().HATS.chef)(p2, top, o);
                FEST.antennae(p2, child(top, [0, 0.9, 0], 0, 0, 0), { t: t, hatColour: N.pink }); },
            kit: ['apron'], aimR: [-0.6, 1.25 + Math.max(0, 0.4 - flip) * 0.8, 1.8], aimL: [1.3, 1.0, 1.1], nod: 0.12 - hi * 0.4,
            hold: function (p2, h) { p2.part(h, 'cyl', [0, 0.1, 1.0], [1.6, 0.2, 1.6], INK, { m: 'metal' });
              p2.part(h, 'box', [0, 0.1, 0.1], [0.2, 0.16, 1.1], INK); } });
          pen.part(child(cook, [-0.6, 3.5 + hi * 4.2, 2.7], flip * TAU * 1.5, 0, 0), 'cyl', [0, 0, 0], [1.3, 0.18, 1.3], '#e0a050');
          // the jukebox: an arch that runs, bubbles up its tubes
          var J = frame([P[0] - 17, P[1], P[2] + 23.4 - 1.5], PI);
          for (k = 0; k < 13; k++) { a = k / 12 * PI;
            pen.part(J, 'box', [Math.cos(a) * 2.2, 4.1 + Math.sin(a) * 1.9, 0.1], [0.6, 0.5, 0.2],
                KEYS[(k + Math.floor(t * 5)) % 5], { m: 'neon', rz: a }); }
          for (k = 0; k < 8; k++) { q = frac(t * 0.4 + k / 8);
            pen.part(J, 'sph', [(k % 2 ? 1 : -1) * 2.2, 0.6 + q * 3.4, 0.24], [0.3, 0.3, 0.3], '#ffffff', lit(0.9)); }
          bloom(pen, point(J, [0, 3.4, 0.8]), 5.5, [2, 4, 3, 0, 7][Math.floor(t * 0.8) % 5]);
        }
      };
    });

    // ------------------------------------------------------------ the crop glyph
    /* Every edge where standing corn meets flat, lit in turn from the middle
       out, as if something were reading it. */
    Rigs.register('ufo_glyph', function (spec) {
      var E = spec.edges || [], P = spec.p, st = { t0: -1000 };
      E.forEach(function (e) { e.push(Math.hypot(e[0], e[2]), Math.atan2(e[0], e[2])); });
      return {
        radius: 150,
        event: function (kind) { if (kind === 'lure') st.t0 = Rigs.clock(); },
        draw: function (pen, t) {
          var u = t - st.t0, mad = u >= REPLY && u < LURE, wave = (t * (mad ? 46 : 17)) % 150, spin = t * (mad ? 1.9 : 0.35);
          for (var k = 0; k < E.length; k++) {
            var e = E[k], d = Math.abs(e[4] - wave), b = d < 13 ? 1 - d / 13 : 0;
            var arm = 1 - Math.abs(frac((e[5] - spin) / TAU * 3) - 0.5) * 2;
            b = Math.max(b, Math.pow(arm, 5) * 0.75, 0.12);
            var p = [P[0] + e[0], e[1] + 0.4, P[2] + e[2]], far = pen.away(p);
            if (far > 520 || (far > 160 && b < 0.2)) continue;
            pen.part(frame(p, 0), 'box', [0, 0, 0], e[3] ? [4.6, 0.55, 0.3] : [0.3, 0.55, 4.6],
                  mix('#27502a', mad ? KEYS[Math.floor(e[4] * 0.05 + t * 3) % 5] : N.green, b), LIT);
          }
        }
      };
    });

    // ------------------------------------------------------------------ cows
    function crown(A, S, t) {                          // the frame of the top of a cow's head
      var D = A.D, B = child(frame(S.pos, S.yaw, A.k), [0, D.bodyY + S.bob, 0], S.pitch, 0, S.roll);
      var tilt = D.neck.tilt + smooth(S.graze) * 0.95 - S.alert * 0.45 - S.lookPitch * 0.4;
      var f = child(B, D.neck.at, tilt, S.lookYaw * 0.55 + Math.sin(t * 0.7 + S.seed) * 0.25 * smooth(S.graze), 0);
      var down = smooth(S.graze) * 0.95 + 0.25 - S.alert * 0.15 + S.lookPitch * -0.5;
      return child(child(f, [0, D.neck.len, 0], down - tilt, S.lookYaw * 0.45, 0), [0, D.head.h * 0.5, 0], 0, 0, 0);
    }
    function foiled(pen, A, S, t) {
      var f = crown(A, S, t);
      pen.part(f, 'cone', [0, 0.6, 0], [1.0, 1.3, 1.0], CHROME, { m: 'metal', dec: 'ufo_foil', dw: 1 });
      pen.part(f, 'cyl', [0, 0.02, 0], [1.4, 0.1, 1.4], CHROME, { m: 'metal' });
    }
    /* Pruitt's herd: in foil hats, chewing, and all of them looking up. */
    Rigs.register('ufo_cows', function (spec, ctx) {
      var F = global.Fauna, a = spec.area, n = spec.n || 5, cows = [], st = { moo: 8 };
      if (!F) return null;
      for (var k = 0; k < n; k++) {
        var p = [lerp(a[0] + 3, a[1] - 3, hash(k * 3.7 + 1)), spec.p[1], lerp(a[2], a[3], (k + 0.5) / n)];
        cows.push({ A: F.quad('cow', 40 + k * 3), S: F.state(p, hash(k * 7.1) * TAU, 40 + k), p: p });
      }
      return {
        radius: 60,
        update: function (dt, t, ctx) {
          st.moo -= dt;
          if (st.moo < 0) { st.moo = 14 + hash(t) * 14; told(ctx, 'fa_moo', spec.p, 90, 0.6); }
          for (var k = 0; k < n; k++) {
            var c = cows[k], up = Math.sin(t * 0.13 + k * 1.9) > -0.35;
            F.drive(c.A, c.S, c.p, dt, t, { alert: up ? 1 : 0,
                    look: up ? [c.p[0] + Math.sin(c.S.yaw + Math.sin(t * 0.2 + k) * 0.5) * 20, 40,
                  c.p[2] + Math.cos(c.S.yaw + Math.sin(t * 0.2 + k) * 0.5) * 20] : null, graze: up ? 0 : 1 });
          }
        },
        draw: function (pen, t) {
          for (var k = 0; k < n; k++) {
            var lod = F.lod(pen, cows[k].p);
            if (lod < 0) continue;
            F.drawQuad(pen, cows[k].A, cows[k].S, t, lod);
            if (lod > 0) foiled(pen, cows[k].A, cows[k].S, t);
          }
        }
      };
    });

    /* A small saucer (nine across) with its lamps going round. */
    function little(pen, p, yaw, t, s, c, bank) {
      var f = child(frame(p, yaw, s || 1), [0, 0, 0], (bank || 0) + Math.sin(t * 2.1) * 0.05, 0, Math.cos(t * 1.7) * 0.05);
      pen.part(f, 'hemi', [0, 0.7, 0], [9, 1.5, 9], CHROME, { m: 'metal' });
      pen.part(f, 'hemi', [0, -0.6, 0], [9, 1.2, 9], '#56627e', { m: 'metal', rx: PI });
      pen.part(f, 'hemi', [0, 2.0, 0], [3.8, 2.4, 3.8], c || N.green, { m: 'neon', a: 0.8 });
      for (var k = 0; k < 8; k++) {
        var a = k / 8 * TAU + t * 2;
        pen.part(f, 'box', [Math.cos(a) * 3.9, -0.05, Math.sin(a) * 3.9], [0.7, 0.5, 0.7],
              (k + Math.floor(t * 6)) % 2 ? N.amber : N.white, LIT);
      }
      return f;
    }
    /* Out in the pasture.  Up goes a cow; it has a look; it is put back.  They
       have done every one of them twice. */
    Rigs.register('ufo_lifts', function (spec) {
      var spots = spec.spots || [], CYC = 19, cows = null, F = global.Fauna;
      function lift(u) { return u < 4 ? 0 : (u < 9 ? smooth((u - 4) / 5) : (u < 12 ? 1 : 1 - smooth((u - 12) / 4.5))); }
      return {
        radius: 500,
        draw: function (pen, t) {
          if (!cows) cows = spots.map(function (s, k) { return floatingCow(300 + k * 11, null, 1.25); });
          for (var j = 0; j < 2; j++) {
            var T0 = t + j * CYC * 0.55, n = Math.floor(T0 / CYC), u = T0 - n * CYC, m = spots.length;
            var a = spots[(n + j * 2) % m], b = spots[(n + 1 + j * 2) % m], go = smooth((u - 16.4) / 2.6);
            var k = (n + j * 2) % m, y = lift(u), base = [spec.p[0] + a[0], a[1], spec.p[2] + a[2]];
            var ship = [lerp(base[0], spec.p[0] + b[0], go), lerp(a[1], b[1], go) + 34 + Math.sin(go * PI) * 16,
                  lerp(base[2], spec.p[2] + b[2], go)];
            little(pen, ship, t * 0.4, t, 2.2, j ? N.pink : N.green, Math.sin(go * PI) * 0.35);
            if (u > 2.8 && u < 16.2) {
              var L = 33 * Math.min(1, (u - 2.8) * 2.5), B = frame([ship[0], ship[1] - L / 2 - 1, ship[2]], 0);
              pen.part(B, 'cone', [0, L * 0.15, 0], [19, L * 1.3, 19], j ? N.pink : N.green, lit(0.17));
              pen.part(B, 'cone', [0, L * 0.15, 0], [10, L * 1.3, 10], N.white, lit(0.1));
              bloom(pen, [base[0], base[1] + 1, base[2]], 13, j ? 2 : 0, 6);
            }
            cows[k](pen, [base[0], base[1] + y * 22, base[2]], y * t * 0.6 + k, t, y * 0.5, y > 0.02 ? 1 : 0);
          }
          // the ones waiting their turn
          for (k = 0; k < m; k++) {
            if (k === (Math.floor(t / CYC)) % m || k === (Math.floor((t + CYC * 0.55) / CYC) + 2) % m) continue;
            cows[k](pen, [spec.p[0] + spots[k][0], spots[k][1], spec.p[2] + spots[k][2]], k * 2.1, t, 0, 0);
          }
        }
      };
    });

    // --------------------------------------------------------- the water tower
    /* The town's face.  It blinks.  It looks at whoever is looking. */
    Rigs.register('ufo_head', function (spec, ctx) {
      var W = spec.w || 36, H = spec.h || 39, D = spec.d || 32, YAW = 2.45, st = { x: 0, y: 0, lure: -1000, wave: -1000 };
      return {
        radius: 60,
        event: function (kind) { if (kind === 'lure') st.lure = Rigs.clock(); else if (kind === 'wave') st.wave = Rigs.clock(); },
        update: function (dt, t, ctx) {
          var v = ctx && ctx.viewer ? ctx.viewer() : null, tx = Math.sin(t * 0.3) * 0.5, ty = Math.sin(t * 0.21) * 0.3;
          if (v && v.eye) {
            var dx = v.eye[0] - spec.p[0], dz = v.eye[2] - spec.p[2], a = Math.atan2(dx, dz) - YAW;
            while (a > PI) a -= TAU; while (a < -PI) a += TAU;
            if (Math.abs(a) < 1.7) { tx = clamp(a / 1.2, -1, 1); ty = clamp((v.eye[1] - spec.p[1]) / Math.hypot(dx, dz), -1, 1); }
          }
          st.x = approach(st.x, tx, 2.5, dt); st.y = approach(st.y, ty, 2.5, dt);
        },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 800) return;
          var f = frame(spec.p, YAW), u = t - st.lure, called = u >= 0 && u < LURE, cross = t - st.wave < 5;
          var blink = frac(t / 7.7) < 0.022 || (frac(t / 7.7) > 0.05 && frac(t / 7.7) < 0.066) ? 0.08 : 1;
          if (called) blink = 1;
          for (var s = -1; s <= 1; s += 2) {
            var e = child(f, [s * W * 0.215, H * 0.09, D * 0.375], 0.05, s * 0.42, s * (cross ? 0.85 : 0.5));
            pen.part(e, 'sph', [0, 0, 0], [W * 0.27, H * 0.33 * blink + 0.4, D * 0.22], called ? '#0c3a1c' : EYE, { m: 'metal' });
            if (blink > 0.5) {
              var c = called ? KEYS[Math.floor(t * 2.2) % 5] : (cross ? N.red : N.lime);
              var q = child(f, [s * W * 0.215 + st.x * 1.9, H * 0.09 + st.y * 2.6, D * 0.375], 0, s * 0.42, 0);
              pen.part(q, 'sph', [0, 0, D * 0.112], [called ? 5.6 : 2.6, called ? 5.6 : 2.6, 1.4], c, LIT);
              bloom(pen, point(q, [0, 0, D * 0.13]), called ? 13 : 6, called ? 0 : (cross ? 5 : 1));
              pen.part(q, 'sph', [-s * 1.2 - 1, 3.0, D * 0.105], [1.5, 1.9, 0.8], '#ffffff', LIT);
            }
          }
          pen.part(f, 'sph', [-0.9, -H * 0.13, D * 0.452], [0.7, 1.2, 0.6], ALIEN_DARK);
          pen.part(f, 'sph', [0.9, -H * 0.13, D * 0.452], [0.7, 1.2, 0.6], ALIEN_DARK);
          var o = called ? 3.4 : 0.7;
          pen.part(f, 'sph', [0, -H * 0.25, D * 0.40], [5.4, o, 1.6], '#1c4a1e');
        }
      };
    });

    // ------------------------------------------------------------------- dishes
    Rigs.register('ufo_dishes', function (spec) {
      var pts = spec.points || [], r = spec.r || 13, aim = spec.aim_p, st = { t0: -1000, k: 0, heard: -1 };
      return {
        radius: 80,
        event: function (kind) { if (kind === 'lure') st.t0 = Rigs.clock(); },
        update: function (dt, t, ctx) {
          var u = t - st.t0;
          st.k = approach(st.k, u >= 0 && u < LURE ? 1 : 0, 0.9, dt);
          var n = Math.floor(t / 17);
          if (n !== st.heard) { st.heard = n; told(ctx, 'll_ufo_servo', spec.p, 90, 0.4); }
        },
        draw: function (pen, t) {
          // all together, in short moves, the way big things turn
          var step = Math.floor(t / 17), k0 = smooth(frac(t / 17) * 4), az0 = lerp(hash(step) * 5.2, hash(step + 1) * 5.2, k0),
              el0 = lerp(0.6 + hash(step * 3) * 0.6, 0.6 + hash(step * 3 + 3) * 0.6, k0);
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], az = az0, el = el0;
            if (aim && st.k > 0.002) {
              var dx = aim[0] - p[0], dy = aim[1] - p[1], dz = aim[2] - p[2], a = Math.atan2(dx, dz), d = a - az;
              while (d > PI) d -= TAU; while (d < -PI) d += TAU;
              az += d * st.k; el = lerp(el, Math.atan2(dy, Math.hypot(dx, dz)), st.k);
            }
            var base = frame([p[0], p[1] - 1.6, p[2]], az);
            pen.part(base, 'rbox', [0, 0, 0], [7.4, 2.6, 6.0], '#aab4cc');
            for (var s = -1; s <= 1; s += 2) pen.part(base, 'rbox', [s * 4.2, 1.6, 0], [1.2, 5.6, 3.6], WHITE);
            // the dish: its bowl's mouth is up its own y, so lay it over to the sky
            var f = child(base, [0, 2.6, 0], PI / 2 - el, 0, 0);
            pen.part(f, 'bowl', [0, 1.6, 0], [r * 2, 6.4, r * 2], WHITE);
            pen.part(f, 'torus', [0, 4.7, 0], [r * 2.04, 3.0, r * 2.04], st.k > 0.4 ? KEYS[Math.floor(t * 3 + i) % 5] : '#f27a5e',
                  st.k > 0.4 ? LIT : null);
            pen.part(f, 'cyl', [0, -1.6, 0], [4.6, 2.6, 4.6], CHROME_DARK, { m: 'metal' });
            var tip = point(f, [0, 12.5, 0]);
            for (var q = 0; q < 3; q++) { var b = q / 3 * TAU;
              pen.rod(point(f, [Math.sin(b) * r * 0.86, 4.6, Math.cos(b) * r * 0.86]), tip, 0.4, CHROME_DARK, null, 'box'); }
            pen.part(f, 'cyl', [0, 12.6, 0], [2.4, 2.2, 2.4], '#f27a5e');
            var ping = Math.sin(t * 3.1 + i * 1.4) > 0.6;
            pen.part(f, 'sph', [0, 14.2, 0], [0.9, 0.9, 0.9], ping ? N.red : '#5a1a1a', LIT);
            if (ping) bloom(pen, point(f, [0, 14.2, 0]), 4, 5);
          }
        }
      };
    });

    // --------------------------------------------------------- ordinary weather
    Rigs.register('ufo_balloon', function (spec) {
      var H = spec.h || 46, EVERY = 34;
      function bag(pen, p, r, t, words) {
        var f = child(frame(p, Math.sin(t * 0.2) * 0.6 + PI), [0, 0, 0], Math.sin(t * 0.8) * 0.06, 0, Math.cos(t * 0.63) * 0.06);
        pen.part(f, 'egg', [0, 0, 0], [r * 2, r * 2.3, r * 2], '#f2f4fb', { rx: PI });
        pen.part(f, 'cone', [0, -r * 1.24, 0], [r * 0.5, r * 0.4, r * 0.5], '#d8dcea');
        if (words) for (var s = 0; s < 4; s++) pen.part(child(f, [0, 0, 0], 0, s * PI / 2, 0), 'box', [0, 0.2 * r, r * 0.985],
              [r * 1.25, r * 0.62, 0.1], '#ffffff', { a: -1, dec: 'ufo_notufo' });
        return f;
      }
      return {
        radius: 300,
        draw: function (pen, t) {
          var sway = [Math.sin(t * 0.37) * 5, Math.sin(t * 0.61) * 1.6, Math.cos(t * 0.29) * 5],
              p = [spec.p[0] + sway[0], spec.p[1] + H + sway[1], spec.p[2] + sway[2]];
          bag(pen, p, 8.5, t, true);
          pen.rod([spec.p[0], spec.p[1], spec.p[2]], [p[0], p[1] - 10.8, p[2]], 0.22, '#c8a878', null, 'box');
          // one let go now and then.  One in three is not a balloon
          for (var k = 0; k < 3; k++) {
            var T0 = t + k * EVERY / 3 * 1.0, n = Math.floor(T0 / EVERY), u = T0 - n * EVERY, y = u * 6.5;
            var q = [spec.p[0] - 14 + Math.sin(u * 0.3 + n) * (2 + u * 0.5), spec.p[1] + 4 + y,
                  spec.p[2] - 8 + Math.cos(u * 0.23 + n) * (2 + u * 0.4)];
            var odd = (n + k) % 3 === 0 && u > 17;
            if (odd) { var z = u - 17, dir = hash(n) * TAU; if (z > 2.2) continue; q[0] += Math.cos(dir) * z * z * z * 60;
              q[2] += Math.sin(dir) * z * z * z * 60; q[1] += z * z * 10; }
            bag(pen, q, 2.2, t + k, false);
            if (odd) bloom(pen, q, 8, 0);
            pen.part(frame([q[0], q[1] - 4.4, q[2]], u), 'box', [0, 0, 0], [0.9, 0.7, 0.9], odd ? N.green : '#d8323f',
                  odd ? LIT : null);
          }
        }
      };
    });
    Rigs.register('ufo_anemometer', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 260) return;
          var f = frame(spec.p, 0), g = child(f, [0, 9, 0], 0, t * 4 + Math.sin(t * 0.7) * 2, 0), k;
          pen.part(f, 'box', [0, 4.5, 0], [0.4, 9, 0.4], WHITE);
          for (k = 0; k < 3; k++) { var h = child(g, [0, 0, 0], 0, k * TAU / 3, 0);
            pen.part(h, 'box', [0, 0, 1.2], [0.14, 0.14, 2.4], INK);
          pen.part(h, 'hemi', [0, 0, 2.6], [1.3, 0.8, 1.3], '#d8323f', { rz: PI / 2 }); }
          var v = child(f, [0, 7.0, 0], 0, Math.sin(t * 0.33) * 1.2 + 0.8, 0);
          pen.part(v, 'box', [0, 0, 0], [0.16, 0.16, 5.4], INK);
          pen.part(v, 'cone', [0, 0, 3.0], [0.9, 1.2, 0.9], '#d8323f', { rx: PI / 2 });
          pen.part(v, 'box', [0, 0, -2.6], [0.1, 1.6, 1.4], '#d8323f');
        }
      };
    });

    // -------------------------------------------------- lights that look for things
    Rigs.register('ufo_searchlight', function (spec) {
      return {
        radius: 200,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 480) return;
          var yaw = -PI / 2 + Math.sin(t * 0.33) * 1.15, d = 46 + Math.sin(t * 0.21) * 26, h = spec.p[1] + 2.4;
          var foot = [spec.p[0] + Math.sin(yaw) * d, 0.4, spec.p[2] + Math.cos(yaw) * d], L = Math.hypot(d, h),
              pitch = Math.atan2(h, d);
          var f = child(frame([spec.p[0], h, spec.p[2]], yaw), [0, 0, 0], pitch, 0, 0);
          pen.part(frame([spec.p[0], spec.p[1] + 0.9, spec.p[2]], yaw), 'box', [0, 0, 0], [0.8, 1.8, 0.8], INK);
          pen.part(f, 'cyl', [0, 0, 0.4], [2.8, 2.6, 2.8], HULL, { m: 'metal', rx: PI / 2 });
          pen.part(f, 'cyl', [0, 0, 1.76], [2.4, 0.2, 2.4], '#fff8d8', { m: 'neon', rx: PI / 2 });
          pen.part(f, 'cone', [0, 0, L / 2 + 1.7], [13, L, 13], '#fff4c8', { m: 'neon', rx: -PI / 2, a: 0.075 });
          bloom(pen, point(f, [0, 0, 2.2]), 5, 6);
          bloomFlat(pen, foot, 10, 6);
        }
      };
    });
    /* Four beams off the festival, feeling about the sky for it.  They stop,
       all at once, when they find it. */
    Rigs.register('ufo_beams', function (spec) {
      var at = spec.at || [], st = { t0: -1000, k: 0 };
      return {
        radius: 900,
        event: function (kind) { if (kind === 'lure') st.t0 = Rigs.clock(); },
        update: function (dt, t) { var u = t - st.t0; st.k = approach(st.k, u > 1 && u < LURE ? 1 : 0, 1.6, dt); },
        draw: function (pen, t) {
          for (var i = 0; i < at.length; i++) {
            var a = at[i], p = [spec.p[0] + a[0], a[1], spec.p[2] + a[2]];
            var yaw = t * (0.17 + i * 0.03) * (i % 2 ? 1 : -1) + i * 1.7, lean = 0.42 + Math.sin(t * 0.23 + i * 2) * 0.24;
            var dir = [Math.sin(yaw) * Math.sin(lean), Math.cos(lean), Math.cos(yaw) * Math.sin(lean)];
            var to = [spec.p[0] - p[0], 200 - p[1], spec.p[2] - p[2]], l = Math.hypot(to[0], to[1], to[2]);
            for (var q = 0; q < 3; q++) dir[q] = lerp(dir[q], to[q] / l, st.k);
            l = Math.hypot(dir[0], dir[1], dir[2]);
            var L = 330 - st.k * 120, end = [p[0] + dir[0] / l * L, p[1] + dir[1] / l * L, p[2] + dir[2] / l * L];
            var c = [N.green, N.pink, N.cyan, N.amber][i % 4];
            var f = { p: [(p[0] + end[0]) / 2, (p[1] + end[1]) / 2, (p[2] + end[2]) / 2],
                  r: Rigs.rot(Math.acos(clamp(dir[1] / l, -1, 1)) + PI, Math.atan2(dir[0], dir[2]), 0), s: 1 };
            pen.part(f, 'cone', [0, 0, 0], [34, L, 34], c, lit(0.055));
            pen.part(f, 'cone', [0, 0, 0], [17, L, 17], c, lit(0.06));
            pen.part(frame(p, yaw), 'cyl', [0, 0, 0], [3.4, 2.4, 3.4], INK, { m: 'metal' });
            bloom(pen, [p[0], p[1] + 1.8, p[2]], 6, [0, 2, 3, 4][i % 4]);
          }
        }
      };
    });

    // ---------------------------------------------------------- signs that move
    Rigs.register('ufo_spinner', function (spec) {
      return { radius: 20, draw: function (pen, t) {
          if (pen.away(spec.p) < 700) little(pen, [spec.p[0], spec.p[1] + Math.sin(t) * 0.2, spec.p[2]], t * 1.1, t, 1.5, N.red);
      } };
    });
    /* The motel's rocket: lit in seven places, one after another, up. */
    Rigs.register('ufo_neon_rocket', function (spec) {
      var H = spec.h || 30, CYC = 9;
      return {
        radius: 60,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 700) return;
          var u = t % CYC, n = 7;
          for (var k = 0; k < n; k++) {
            var on = u > 1.5 + k * 0.42 && u < 1.5 + (k + 1) * 0.42 || (k === 0 && u < 1.5) || (k === n - 1 && u > 1.5 + n * 0.42 && u < 8), wait = k === 0 && u < 1.5;
            var y = -8 + k / (n - 1) * (H + 8), x = Math.pow(k / (n - 1), 2) * 7,
                f = child(frame([spec.p[0] + x, spec.p[1] + y, spec.p[2]], 0), [0, 0, 0], 0, 0, -k / (n - 1) * 0.3);
            var c = on ? N.pink : '#3a2440', w = on ? N.cyan : '#24344a';
            for (var s = -1; s <= 1; s += 2) {
              pen.part(f, 'box', [s * 1.5, 0, 0], [0.4, 5.2, 0.4], c, LIT);
              pen.part(f, 'box', [s * 0.78, 3.7, 0], [0.4, 2.8, 0.4], c, { m: 'neon', rz: s * 0.56 });
              pen.part(f, 'box', [s * 2.3, -2.3, 0], [0.4, 2.4, 0.4], w, { m: 'neon', rz: s * 0.5 });
            }
            pen.part(f, 'box', [0, -2.6, 0], [3.0, 0.4, 0.4], c, LIT);
            pen.part(f, 'torus', [0, 1.2, 0], [1.7, 1.2, 1.7], w, { m: 'neon', rx: PI / 2 });
            if (on && !wait) {
              for (s = -1; s <= 1; s++) pen.part(f, 'box', [s * 0.8, -4.2 - Math.abs(Math.sin(t * 30 + s)) * 0.8, 0],
                    [0.4, 2.6 - Math.abs(s), 0.4], s ? N.amber : N.white, LIT);
            }
            if (on) bloom(pen, f.p, 9, 2);
          }
          var last = u > 1.5 + n * 0.42 ? (u - 1.5 - n * 0.42) : -1;
          if (last >= 0 && last < 2.4) for (k = 0; k < 9; k++) {          // gone: a burst of stars where it went
            var a = k / 9 * TAU, d = 2 + last * 5;
            pen.part(frame([spec.p[0] + 7 + Math.cos(a) * d, spec.p[1] + H + 4 + Math.sin(a) * d, spec.p[2]], 0), 'box', [0, 0, 0],
                  [0.9, 0.9, 0.4], k % 2 ? N.amber : N.white, { m: 'neon', rz: a, a: 1 - last / 2.4 });
          }
        }
      };
    });

    // ------------------------------------------------------- the henge, the party
    Rigs.register('ufo_microwave', function (spec) {
      var st = { n: -1 };
      return {
        radius: 10,
        update: function (dt, t, ctx) { var n = Math.floor(t / 26);
          if (n !== st.n) { if (st.n >= 0) told(ctx, 'll_ufo_ding', spec.p, 60, 0.7); st.n = n; } },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 160) return;
          var f = frame(spec.p, 0), left = 26 - (t % 26);
          pen.part(child(f, [-0.5, -0.3, -1.56], 0, t * 1.4, 0), 'box', [0, 0, 0], [1.1, 0.4, 0.06], '#7a4a1a');
          pen.part(f, 'box', [1.35, 0.55, -1.44], [0.9, 0.5, 0.1], left < 1 ? N.white : N.green, LIT);
          for (var k = 0; k < 5; k++) {                         // the offerings, going round it
            var a = t * 0.3 + k * TAU / 5, p = [spec.p[0] + Math.cos(a) * 4.6, spec.p[1] + 3.6 + Math.sin(t * 1.2 + k * 1.3) * 0.5,
                  spec.p[2] + Math.sin(a) * 4.6];
            pen.part(frame(p, t + k), 'box', [0, 0, 0], [1.0, 1.3, 0.8],
                  ['#f0609e', '#34c8c0', '#f6d84a', '#f27a5e', '#eef2fa'][k]);
          }
        }
      };
    });
    /* Eight feet of him, brown, with a ticket for next weekend.  Boxes. */
    Rigs.register('ufo_bigfoot', function (spec) {
      var FUR = '#6a4a32', DK = '#4f3624', st = { look: 0 };
      return {
        radius: 14, blocks: true,
        update: function (dt, t, ctx) {
          var who = nearest(ctx, spec.p, 34),
              a = who ? Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) - (spec.yaw || 0) : Math.sin(t * 0.3) * 0.8;
          st.look = Rigs.approachAngle(st.look, clamp(a, -1.3, 1.3), 2, dt);
        },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 220) return;
          var f = frame(spec.p, spec.yaw || 0), O = { dec: 'fa_hair', dw: 1 }, s, sc = smooth(Math.sin(t * 0.4) * 4 - 2.6);
          for (s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 0.95, 1.9, 0], [1.5, 3.4, 1.6], FUR, O);
            pen.part(f, 'box', [s * 0.95, 0.3, 0.6], [1.7, 0.6, 3.0], DK);
          }
          var b = child(f, [0, 3.4, 0], 0.08 + Math.sin(t * 1.1) * 0.01, 0, 0);
          pen.part(b, 'box', [0, 0.7, 0], [3.5, 1.6, 2.2], FUR, O); pen.part(b, 'box', [0, 2.6, 0], [4.1, 2.6, 2.4], FUR, O);
          pen.part(b, 'box', [0, 2.4, 1.22], [2.6, 2.2, 0.1], '#8a6a4a');
          var h = child(b, [0, 3.9, 0.35], sc * 0.2, st.look, sc * 0.2);
          pen.part(h, 'box', [0, 0.85, 0], [2.0, 2.2, 2.0], FUR, O);
          pen.part(h, 'box', [0, 0.65, 1.04], [1.5, 1.3, 0.12], '#a07a58');
          pen.part(h, 'box', [0, 2.05, -0.1], [1.4, 0.5, 1.4], DK); pen.part(h, 'box', [0, 1.35, 1.1], [1.7, 0.34, 0.24], DK);
          var bl = frac(t / 4.7) < 0.03 ? 0.05 : 0.3;
          for (s = -1; s <= 1; s += 2) pen.part(h, 'box', [s * 0.4, 1.0, 1.13], [0.3, bl, 0.06], EYE);
          pen.part(h, 'box', [0, 0.65, 1.2], [0.5, 0.36, 0.2], DK); pen.part(h, 'box', [0, 0.2, 1.12], [0.8, 0.12, 0.06], EYE);
          // one hand scratches his head about it, the other has the ticket
          var r = child(b, [-2.3, 3.5, 0], -0.2 - sc * 2.5, 0, -0.12 - sc * 0.45), l = child(b, [2.3, 3.5, 0], -1.15, 0, 0.1);
          pen.part(r, 'box', [0, -1.9, 0], [1.2, 4.2, 1.3], FUR, O);
          pen.part(r, 'box', [0, -4.2 + Math.sin(t * 9) * 0.12 * sc, 0], [1.3, 0.9, 1.4], DK);
          pen.part(l, 'box', [0, -1.7, 0], [1.2, 3.8, 1.3], FUR, O); pen.part(l, 'box', [0, -3.8, 0], [1.3, 0.9, 1.4], DK);
          pen.part(child(l, [0, -4.4, 0.6], 1.3, 0, 0), 'box', [0, 0, 0], [1.7, 1.0, 0.08], '#f6e27a', { dec: 'ufo_ticket' });
        }
      };
    });

    // ------------------------------------------------- the car park, the highway
    Rigs.register('ufo_parked', function (spec) {
      return {
        radius: 12,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 220) return;
          var f = frame(spec.p, 0.3), k;
          for (k = 0; k < 3; k++) { var a = k / 3 * TAU + 0.5;
            pen.part(f, 'box', [Math.sin(a) * 1.9, 0.6, Math.cos(a) * 1.9], [0.24, 1.3, 0.24], CHROME, { m: 'metal' });
          pen.part(f, 'cyl', [Math.sin(a) * 2.1, 0.08, Math.cos(a) * 2.1], [1.0, 0.16, 1.0], CHROME_DARK, { m: 'metal' }); }
          pen.part(f, 'hemi', [0, 1.85, 0], [6.6, 1.1, 6.6], CHROME, { m: 'metal' });
          pen.part(f, 'hemi', [0, 1.0, 0], [6.6, 0.8, 6.6], CHROME_DARK, { m: 'metal', rx: PI });
          pen.part(f, 'hemi', [0, 3.0, 0], [3.0, 1.9, 3.0], '#8affc4', { m: 'glass', a: 0.45 });
          for (k = 0; k < 10; k++) { a = k / 10 * TAU;
            pen.part(f, 'box', [Math.sin(a) * 2.9, 1.5, Math.cos(a) * 2.9], [0.4, 0.3, 0.4],
                Math.floor(t * 1.5) % 2 === k % 2 ? N.amber : '#6a4a1a', LIT); }
          // the ticket, under the wiper it does not have
          pen.part(child(f, [0.9, 2.95, 1.25], -0.75, 0.5, 0), 'box', [0, 0, 0], [1.3, 0.9, 0.05], '#f6e27a', { dec: 'ufo_fine' });
          // the meter, which has views
          var m = frame([spec.p[0] - 6.4, spec.p[1], spec.p[2] + 2.8], -PI / 2);
          pen.part(m, 'box', [0, 1.9, 0], [0.3, 3.8, 0.3], CHROME_DARK, { m: 'metal' });
          pen.part(m, 'rbox', [0, 4.4, 0], [1.4, 1.8, 0.9], HULL);
          pen.part(m, 'box', [0, 4.6, 0.47], [1.0, 0.7, 0.06], Math.floor(t * 2) % 2 ? N.red : '#4a1218', LIT);
        }
      };
    });
    /* The carhop, on skates, round and round the canopy with somebody's shake. */
    Rigs.register('ufo_carhop', function (spec) {
      var rx = spec.rx || 9, rz = spec.rz || 28;
      return {
        radius: 40,
        draw: function (pen, t) {
          var a = t * 0.42, p = [spec.p[0] + Math.sin(a) * rx, spec.p[1], spec.p[2] + Math.cos(a) * rz],
              q = [Math.cos(a) * rx, -Math.sin(a) * rz];
          if (pen.away(p) > 200) return;
          var f = frame([p[0], p[1] + 0.35, p[2]], Math.atan2(q[0], q[1])), push = Math.sin(t * 3.2);
          person(pen, f, { t: t, hat: FEST.antennae, hatColour: N.pink, kit: ['apron'], lean: 0.16, ll: push * 0.5, rl: -push * 0.4,
                  lx: 0.5, la: push * 0.4, spread: 0.08, sway: push * 0.05,
            aimR: [-1.1, 2.6, 0.9], hold: function (p2, h) {
              p2.part(h, 'cyl', [0, 0.35, 0.2], [2.0, 0.12, 2.0], CHROME, { m: 'metal' });
              p2.part(h, 'cyl', [0.3, 0.95, 0.1], [0.55, 1.1, 0.55], '#f0b8d0');
              p2.part(h, 'sph', [0.3, 1.6, 0.1], [0.6, 0.45, 0.6], '#ffffff');
              p2.part(h, 'sph', [0.3, 1.86, 0.1], [0.2, 0.2, 0.2], '#d8323f');
              p2.part(h, 'cyl', [-0.4, 0.55, 0.4], [0.9, 0.3, 0.9], '#d89a4a');
            } });
          for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.52, -0.18, 0.1 + s * push * 0.6], [0.4, 0.34, 1.5], '#f0609e');
        }
      };
    });
    Rigs.register('ufo_mib', function (spec) {
      function shades(pen, fr) { pen.part(fr.head, 'rbox', [0, 0.5, 0.74], [1.3, 0.36, 0.08], '#0a0a10', { m: 'glass' }); }
      var suit = [{ k: 'tie', c: '#0a0a10' }, function (pen, B, fr) {
        pen.part(fr.trunk, 'rbox', [0, B.torso[0].y, 0], [2.12, 1.45, 1.16], '#12131c');
        pen.part(fr.trunk, 'rbox', [0, B.torso[1].y, 0], [2.06, 1.0, 1.12], '#12131c');
        pen.part(fr.trunk, 'box', [0, 1.55, 0.6], [0.5, 1.1, 0.03], '#eef2fa'); shades(pen, fr);
      }];
      return {
        radius: 24,
        draw: function (pen, t, ctx) {
          if (pen.away(spec.p) > 260) return;
          var f = frame(spec.p, 0), who = nearest(ctx, spec.p, 50), k, u;
          pen.part(f, 'box', [0, 1.9, 0], [16.4, 2.2, 6.2], '#0c0d14', { m: 'metal' });
          pen.part(f, 'box', [-0.6, 3.9, 0], [7.4, 1.9, 5.6], '#1a1c28', { m: 'glass' });
          pen.part(f, 'box', [-0.6, 4.95, 0], [6.8, 0.4, 5.3], '#0c0d14', { m: 'metal' });
          for (k = 0; k < 4; k++) pen.part(f, 'cyl', [k < 2 ? -5.2 : 5.2, 1.1, k % 2 ? 3.0 : -3.0], [2.2, 0.8, 2.2], '#08080c',
                { rx: PI / 2 });
          for (k = -1; k <= 1; k += 2) { pen.part(f, 'box', [8.24, 2.1, k * 2.2], [0.12, 0.8, 1.1], '#fff3c4', LIT);
            bloom(pen, point(f, [8.6, 2.1, k * 2.2]), 4, 6); }
          var red = Math.floor(t * 3) % 2; pen.part(f, 'sph', [-0.6, 5.5, 0], [1.2, 1.0, 1.2], red ? N.red : '#4a1218', LIT);
          if (red) bloom(pen, point(f, [-0.6, 5.7, 0]), 7, 5);
          for (k = 0; k < 2; k++) {
            var p = [spec.p[0] - 3 + k * 6, spec.p[1], spec.p[2] + 5.2 + k * 0.6],
                y = who ? Math.atan2(who.pos[0] - p[0], who.pos[2] - p[2]) : 0.4 - k * 0.8;
            // they were not looking at you.  They have never been looking at you
            u = who ? PI * smooth(Math.sin(t * 0.7 + k * 0.4) * 2) : 0;
            person(pen, frame(p, y + u), Object.assign(M() ? M().idle(t, k + 3) : {},
                    { t: t, hat: 'bowler', hatColour: '#0c0d14', kit: suit,
              aimR: k ? [-0.35, 2.35, 0.95] : null, aimL: k ? null : [0.5, 1.3, 1.4],
                  holdL: k ? null : function (p2, h) { p2.part(h, 'box', [0, 0.1, 0.3], [1.2, 1.5, 0.12], '#f2e4c6', { rx: -0.5 });
                } }));
          }
        }
      };
    });

    // -------------------------------------------------------------- the motel's pool
    Rigs.register('ufo_pool', function (spec) {
      var r = spec.r || 16;
      return {
        radius: 30,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 420) return;
          // a planet full of water: courses of it, five deep, as the ground round it is cut
          for (var k = -3; k <= 3; k++) {
            var z = k * 5, half = Math.floor(Math.sqrt(Math.max(0, r * r - z * z)) / 5 + 0.5) * 5;
            if (half < 5) continue;
            pen.part(frame([spec.p[0], spec.p[1] + 0.05 * Math.sin(t * 1.3 + k), spec.p[2] + z], 0), 'box', [0, 0, 0],
                  [half * 2, 0.5, 5], k % 2 ? '#2ad8f0' : '#46e6f6', { m: 'glass', a: 0.55 });
          }
          bloomFlat(pen, [spec.p[0], spec.p[1] + 0.35, spec.p[2]], 23, 3);
          for (k = 0; k < 12; k++) {                            // light, moving on it
            var a = k * 2.4 + t * 0.22, d = 3 + (k * 7 % 11), w = 1.4 + Math.sin(t * 1.7 + k) * 0.7;
            pen.part(frame([spec.p[0] + Math.cos(a) * d, spec.p[1] + 0.34, spec.p[2] + Math.sin(a) * d], a), 'box', [0, 0, 0],
                  [w * 2, 0.03, 0.22], '#e8ffff', lit(0.5));
          }
          var f = child(frame([spec.p[0] + Math.sin(t * 0.17) * 8, spec.p[1] + 0.55 + Math.sin(t * 1.4) * 0.1,
                    spec.p[2] - 8 + Math.cos(t * 0.13) * 2.4], t * 0.2), [0, 0, 0], Math.sin(t * 1.1) * 0.05, 0,
            Math.cos(t) * 0.05);
          pen.part(f, 'torus', [0, 0.2, 0], [5.4, 4.2, 5.4], '#f0609e');
          pen.part(f, 'torus', [0, 0.45, 0], [4.4, 2.4, 4.4], '#eef2fa');
          person(pen, child(f, [0, -0.1, 0.4], 0, 0, 0),
                { sit: 'ground', seat: 0.2, t: t, hat: FEST.foil, kit: ['sunnies'], la: -0.5, ra: -0.5, lx: 1.2, rx: 1.2,
                lean: -0.5, nod: 0.3 });
        }
      };
    });

    // ---------------------------------------------------------------- the contactees
    Rigs.register('ufo_flamingos', function (spec) {
      var at = spec.at || [];
      return {
        radius: 60, blocks: true,
        draw: function (pen, t) {
          for (var k = 0; k < at.length; k++) {
            var p = [spec.p[0] + at[k][0], spec.p[1] + 0.1, spec.p[2] + at[k][1]];
            if (pen.away(p) > 140) continue;
            // plastic, on wires; the antennae are the owners' own work.  They all face the same way.  It changes
            var f = frame(p, Math.floor(t / 9) * 1.3 + smooth(frac(t / 9) * 12) * 1.3), c = k % 3 ? '#f58ab8' : '#f0609e',
                b = child(f, [0, 2.9, 0], Math.sin(t * 1.2 + k) * 0.05, 0, 0);
            pen.part(f, 'box', [-0.3, 1.2, 0], [0.12, 2.4, 0.12], INK); pen.part(f, 'box', [0.3, 1.2, 0], [0.12, 2.4, 0.12], INK);
            pen.part(b, 'box', [0, 0, 0], [1.1, 1.2, 2.0], c); pen.part(b, 'box', [0, 0.2, -1.2], [0.8, 0.7, 0.8], c);
            pen.part(b, 'box', [0, 0.9, 0.95], [0.4, 1.8, 0.4], c); pen.part(b, 'box', [0, 1.9, 1.2], [0.5, 0.6, 0.9], c);
            pen.part(b, 'box', [0, 1.75, 1.8], [0.34, 0.3, 0.5], '#eef2fa');
            pen.part(b, 'box', [0, 1.6, 2.05], [0.3, 0.4, 0.24], INK);
            for (var s = -1; s <= 1; s += 2) { pen.part(b, 'box', [s * 0.2, 2.6, 1.1], [0.05, 0.9, 0.05], INK, { rz: -s * 0.3 });
              pen.part(b, 'box', [s * 0.36, 3.1, 1.1], [0.26, 0.26, 0.26], (Math.floor(t * 2) + k) % 2 ? N.lime : '#4a6a20', LIT); }
          }
        }
      };
    });
    /* Seven bowls of glass, rung in turn by nobody, and three people humming. */
    Rigs.register('ufo_bowls', function (spec) {
      var n = spec.n || 7, r = spec.r || 9, st = { n: -1 }, CO = [N.pink, N.amber, N.lime, N.green, N.cyan, '#6a8aff', N.violet];
      return {
        radius: 24,
        update: function (dt, t, ctx) { var k = Math.floor(t / 1.9);
          if (k !== st.n) { st.n = k; told(ctx, 'll_ufo_bowl' + (k % 3), spec.p, 30, 0.5); } },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 130) return;
          var cur = Math.floor(t / 1.9), v = frac(t / 1.9);
          for (var k = 0; k < n; k++) {
            var a = k / n * TAU + 0.45, s = 2.0 + (k % 3) * 0.5,
                p = [spec.p[0] + Math.sin(a) * r * 0.62, spec.p[1], spec.p[2] + Math.cos(a) * r * 0.62],
                hit = cur % n === k ? 1 - v : 0;
            pen.part(frame(p, 0), 'cyl', [0, 0.25, 0], [s * 0.9, 0.5, s * 0.9], '#7a48c8');
            pen.part(frame(p, 0), 'bowl', [0, 0.5 + s * 0.4, 0], [s * (1 + hit * 0.04 * Math.sin(t * 60)), s * 0.8, s],
                  mix('#dfe8ff', CO[k % 7], 0.35 + hit * 0.65), { m: 'neon', a: 0.62 });
            if (hit > 0.03) { pen.part(frame([p[0], p[1] + 1.6, p[2]], 0), 'torus', [0, 0, 0], [s + v * 13, 0.8, s + v * 13],
                    CO[k % 7], lit(hit * 0.4)); bloom(pen, [p[0], p[1] + 1.4, p[2]], 4 + hit * 3, [2, 4, 1, 0, 3, 3, 7][k % 7]); }
          }
          for (k = 0; k < 3; k++) {
            a = k / 3 * TAU + 1.0; p = [spec.p[0] + Math.sin(a) * r * 1.16, spec.p[1], spec.p[2] + Math.cos(a) * r * 1.16];
            person(pen, frame(p, a + PI), { sit: 'ground', t: t, hat: FESTIVE[k], hatColour: KEYS[k], la: -0.85, ra: -0.85, lx: 0.3,
                    rx: 0.3, sway: Math.sin(t * 0.8 + k) * 0.1, nod: -0.12 });
          }
        }
      };
    });
    Rigs.register('ufo_padlights', function (spec) {
      var n = spec.n || 20, r = spec.r || 12;
      return {
        radius: 20,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 420) return;
          for (var k = 0; k < n; k++) {
            var a = k / n * TAU, b = Math.pow(1 - frac(t * 0.8 - k / n * 2), 2),
                p = [spec.p[0] + Math.sin(a) * r, spec.p[1] + 0.25, spec.p[2] + Math.cos(a) * r];
            pen.part(frame(p, a), 'box', [0, 0, 0], [0.8, 0.5, 0.8], mix('#5a1f2a', k % 2 ? N.green : N.red, 0.2 + b * 0.8), LIT);
            if (b > 0.4) bloom(pen, p, 2.8 * b, k % 2 ? 0 : 5);
          }
          // a windsock, so they will know
          var f = frame([spec.p[0] + 14.5, spec.p[1] - 0.8, spec.p[2] - 11], 0.6 + Math.sin(t * 0.4) * 0.4),
              g = child(f, [0, 10, 0], 0, 0, 0);
          pen.part(f, 'box', [0, 5, 0], [0.3, 10, 0.3], WHITE);
          for (k = 0; k < 5; k++) { g = child(g, [0, 0, k ? 1.5 : 0.2], 0.12 + Math.sin(t * 3 - k * 0.8) * 0.12,
                  Math.sin(t * 2.3 - k * 0.7) * 0.14, 0);
        pen.part(g, 'box', [0, 0, 0.75], [1.7 - k * 0.2, 1.7 - k * 0.2, 1.5], k % 2 ? '#eef2fa' : '#f27a5e'); }
        }
      };
    });

    // -------------------------------------------------------------- the observatory
    Rigs.register('ufo_dome', function (spec) {
      var st = { t0: -1000, k: 0 };
      return {
        radius: 40,
        event: function (kind) { if (kind === 'lure') st.t0 = Rigs.clock(); },
        update: function (dt, t) { var u = t - st.t0; st.k = approach(st.k, u > 0 && u < LURE ? 1 : 0, 1.0, dt); },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 700) return;
          // it follows the comet, usually
          var yaw = lerp(0.71 + Math.sin(t * 0.07) * 0.9, spec.aim || PI, st.k),
              el = lerp(0.6 + Math.sin(t * 0.11) * 0.2, 1.0, st.k), f = frame(spec.p, yaw), R = 24.2, H = 22.2;
          for (var k = 0; k < 9; k++) {                          // the slit, a slat at a time, up over the top
            var a = 0.10 + k * 0.185, y = Math.sin(a) * H, z = Math.cos(a) * R;
            pen.part(child(f, [0, y, z], -Math.atan2(Math.sin(a) * H, Math.cos(a) * R), 0, 0), 'box', [0, 0, 0], [8.4, 4.6, 0.6],
                  '#0c1330');
            for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 4.6, y, z], -Math.atan2(Math.sin(a) * H, Math.cos(a) * R), 0,
                    0), 'box', [0, 0, 0.2], [0.9, 4.6, 1.0], CHROME, { m: 'metal' });
          }
          var g = child(f, [0, 2.0, 0], -el, 0, 0);
          pen.part(g, 'cyl', [0, 0, 15.5], [5.0, 27, 5.0], '#f27a5e', { rx: PI / 2 });
          pen.part(g, 'cyl', [0, 0, 27.0], [6.0, 5.0, 6.0], WHITE, { rx: PI / 2 });
          pen.part(g, 'cyl', [0, 0, 29.6], [5.2, 0.3, 5.2], st.k > 0.4 ? N.green : '#8ad8ff', { m: 'neon', rx: PI / 2 });
          pen.part(g, 'cyl', [0, 0, 0.6], [6.2, 4.0, 6.2], CHROME, { m: 'metal', rx: PI / 2 });
        }
      };
    });

    // ------------------------------------------------------------- the far country
    /* Beacons on the buttes, headlights on a road that never gets here, a
       satellite, and the weather this town has: tumbleweed. */
    Rigs.register('ufo_far', function (spec) {
      var masts = spec.masts || [];
      return {
        radius: 2000,
        draw: function (pen, t) {
          var P = spec.p, k;
          for (k = 0; k < masts.length; k++) {
            var m = masts[k], on = Math.sin(t * 1.9 + k * 2.1) > 0.1, p = [P[0] + m[0], m[1], P[2] + m[2]];
            pen.part(frame(p, 0), 'box', [0, -m[3] / 2, 0], [1.6, m[3], 1.6], '#2a2448');
            for (var j = 0; j < 2; j++) pen.part(frame(p, 0), 'box', [0, -j * m[3] * 0.45, 0], [3.0, 3.0, 3.0],
                  on === !j ? N.red : '#5a1a24', LIT);
            if (on) bloom(pen, p, 24, 5);
          }
          for (k = 0; k < 9; k++) {                              // the highway, a long way south
            var u = frac(hash(k * 3.3) + t * (0.011 + hash(k) * 0.006) * (k % 2 ? 1 : -1)), x = (u - 0.5) * 900,
                z = -430 - Math.sin(u * PI) * 60;
            var q = [P[0] + x, 12, P[2] + z];
            for (var s = -1; s <= 1; s += 2) pen.part(frame(q, 0), 'box', [s * 1.6, 0, 0], [1.4, 1.4, 1.4],
                  k % 2 ? '#fff3c4' : N.red, LIT);
            bloom(pen, q, k % 2 ? 11 : 7, k % 2 ? 6 : 5);
          }
          // somebody's town, forty miles off and none of its business
          for (k = 0; k < 26; k++) {
            var a = 2.05 + k * 0.012 + hash(k) * 0.006;
            pen.part(frame([P[0] + Math.sin(a) * 640, 17 + hash(k * 2.2) * 9, P[2] + Math.cos(a) * 640], 0), 'box', [0, 0, 0],
                  [2.2, 2.2, 2.2], hash(k * 5) > 0.5 ? '#ffd890' : '#ffb060', LIT);
          }
        }
      };
    });
    Rigs.register('ufo_tumbleweed', function (spec) {
      return {
        radius: 200,
        draw: function (pen, t) {
          for (var k = 0; k < 5; k++) {
            var lane = spec.lanes[k % spec.lanes.length], v = 7 + hash(k * 3.9) * 5, L = Math.abs(lane[1] - lane[0]),
                u = frac(hash(k * 7.7) + t * v / L);
            var x = lerp(lane[0], lane[1], u) + spec.p[0], z = lane[2] + spec.p[2] + Math.sin(t * 0.7 + k * 2) * 2,
                s = 2.0 + hash(k) * 1.2;
            var hop = Math.abs(Math.sin(t * v * 0.32 + k)) * 1.3, p = [x, lane[3] + s * 0.5 + hop, z];
            if (pen.away(p) > 200) continue;
            var f = child(frame(p, PI / 2), [0, 0, 0], (lane[1] > lane[0] ? 1 : -1) * t * v / s * 1.6, 0, 0);
            for (var j = 0; j < 6; j++) pen.part(child(f, [0, 0, 0], j * 0.9, j * 1.7, j * 0.6), 'torus', [0, 0, 0],
                  [s, s * 0.5, s], j % 2 ? '#a88a5a' : '#8a6e46');
          }
        }
      };
    });
    /* When a wave has been seen off, three of the little ones come over in
       formation to see how it went.  One of them can't resist a loop. */
    Rigs.register('ufo_flypast', function (spec) {
      var st = { t0: -1000 };
      return {
        radius: 2000,
        event: function (kind, msg, ctx) { if (kind === 'cleared') { st.t0 = Rigs.clock();
            if (ctx && ctx.sound) ctx.sound('ll_ufo_flyby', [spec.p[0], 60, spec.p[2]], 1.0); } },
        draw: function (pen, t) {
          var u = t - st.t0, solo = u < 0 || u > 9;
          if (solo) { u = (t % 74) - 8; if (u < 0 || u > 9) return; }
          for (var k = solo ? 2 : 0; k < 3; k++) {
            var d = (u - 4.2) * 95 - (k ? 20 : 0), side = (k - 1) * 0 + (k === 1 ? -18 : (k === 2 ? 18 : 0)),
                y = 84 + Math.pow((u - 4.2) / 4.2, 2) * 60, bank = 0;
            if (k === 2) { var q = clamp((u - 3.0) / 2.6, 0, 1), a = q * TAU; y += (1 - Math.cos(a)) * 26; d -= Math.sin(a) * 26;
              bank = -a; }
            var p = [spec.p[0] - 0.55 * side + 0.83 * d, y, spec.p[2] + 0.83 * side + 0.55 * d];
            little(pen, p, 0.98, t, 1.9, [N.green, N.pink, N.cyan][k], bank);
            bloom(pen, [p[0], p[1] - 2, p[2]], 17, [0, 2, 3][k]);
            for (var j = 1; j < 6; j++) pen.part(frame([p[0] - 0.83 * j * 7, y - (k === 2 ? 0 : j * 0.4), p[2] - 0.55 * j * 7],
                    0.98), 'box', [0, 0, 0], [2.4, 0.5, 6], [N.green, N.pink, N.cyan][k], lit(0.3 - j * 0.05));
          }
        }
      };
    });
    /* Something has been leaking out of a pipe under the museum. */
    Rigs.register('ufo_ooze', function (spec) {
      var pts = spec.run_path || [];
      return {
        radius: 90,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 260) return;
          for (var k = 0; k + 1 < pts.length; k++) {
            var a = pts[k], b = pts[k + 1], L = Math.hypot(b[0] - a[0], b[2] - a[2]), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]),
                mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.09, (a[2] + b[2]) / 2];
            pen.part(frame(mid, yaw), 'box', [0, 0, 0], [2.6 + Math.sin(t * 0.8 + k) * 0.4, 0.12, L + 1.4], '#2fbf5a', lit(0.85));
            pen.part(frame(mid, yaw), 'box', [0, 0.05, 0], [1.2 + Math.sin(t * 1.1 + k * 2) * 0.3, 0.12, L + 1.0], '#9affa8',
                  lit(0.8));
            bloomFlat(pen, [mid[0], mid[1] + 0.12, mid[2]], 6.5, 0);
            for (var j = 0; j < 2; j++) {
              var q = frac(t * 0.35 + hash(k * 5 + j * 3)), s = 0.3 + q * 1.1,
                  w = hash(k * 7 + j + Math.floor(t * 0.35 + hash(k * 5 + j * 3)));
              if (q < 0.94) pen.part(frame([lerp(a[0], b[0], w), mid[1] + 0.1 + q * 0.4, lerp(a[2], b[2], w)], 0), 'sph', [0, 0, 0],
                    [s, s, s], '#c8ffd0', lit(0.7));
            }
          }
        }
      };
    });
  }

  // ======================================================== what they wear
  /* Everybody was dressed for it already.  (Looks 1, 4 and 7 are worn by women.) */
  var Z = global.Zombies;
  if (Z && Z.wardrobe) {
    var D = Z.dress, CLASSIC = D.CLASSIC, shirt = D.shirt, pants = D.pants, hat = D.hat;
    var antennae = [{ t: 'cyl', p: [0, -0.24, 0], s: [1.7, 0.2, 1.66], c: '#b8ff4a', m: 'neon' },
                    { t: 'box', p: [0.46, 0.34, 0], s: [0.08, 1.1, 0.08], c: '#2a2a2e', r: [0, 0, -0.32] },
                    { t: 'box', p: [-0.46, 0.34, 0], s: [0.08, 1.1, 0.08], c: '#2a2a2e', r: [0, 0, 0.32] },
                    { t: 'sph', p: [0.64, 0.92, 0], s: [0.42, 0.42, 0.42], c: '#b8ff4a', m: 'neon' },
                    { t: 'sph', p: [-0.64, 0.92, 0], s: [0.42, 0.42, 0.42], c: '#b8ff4a', m: 'neon' }];
    Zombies.wardrobe('ufo', [
      CLASSIC,
      // a little green woman: the suit off the rail at Little Green Menswear, the band with the bobbles
      { shirt: shirt('#58c24a', '#58c24a', { decal: 'ufo_suitfront' }), pants: pants('#58c24a', { cuff: '#2a6a2a' }),
            hat: hat(antennae) },
      // the silver suit, its collar and what is left of its helmet
      { shirt: shirt('#c3cde0', '#c3cde0', { stripe: '#46f0ff', weave: 'rivets' }),
            pants: pants('#c3cde0', { stripe: '#46f0ff', cuff: '#8391ac' }),
        hat: hat([{ t: 'cyl', p: [0, -1.42, 0], s: [2.0, 0.3, 1.96], c: '#8391ac', m: 'metal' },
                  { t: 'sph', p: [0, -0.56, 0], s: [2.2, 2.2, 2.2], c: '#cfe6ff', a: 0.3, m: 'glass' },
                  { t: 'cyl', p: [0, 0.94, 0], s: [0.12, 1.0, 0.12], c: '#8391ac', m: 'metal' },
                  { t: 'sph', p: [0, 1.5, 0], s: [0.4, 0.4, 0.4], c: '#ff4a4a', m: 'neon' }]) },
      // a man in black.  You did not see this one
      { shirt: shirt('#14151e', '#14151e', { decal: 'tux' }), pants: pants('#14151e', { cuff: '#0a0a10' }),
        hat: hat([{ t: 'cyl', p: [0, -0.02, 0], s: [2.3, 0.12, 2.3], c: '#0c0d14' },
                  { t: 'cyl', p: [0, 0.42, 0], s: [1.6, 0.8, 1.6], c: '#0c0d14' },
                  { t: 'cyl', p: [0, 0.12, 0], s: [1.64, 0.18, 1.64], c: '#3a3a4a' },
                  { t: 'box', p: [0, -0.46, 0.74], s: [1.3, 0.34, 0.1], c: '#050508' }]) },
      // from the diner: the pinafore, the paper cap, a slice still on the tray for all anybody knows
      { shirt: shirt('#f0609e', '#f2f2ee', { sleeves: 0.3, stripe: '#f2f2ee' }),
            pants: pants('#f0609e', { length: 0.4, cuff: '#34c8c0' }),
        hat: hat([{ t: 'box', p: [0, 0.14, 0.1], s: [1.4, 0.42, 0.9], c: '#f2f2ee' },
                  { t: 'box', p: [0, 0.16, 0.57], s: [0.9, 0.2, 0.04], c: '#5cff72', m: 'neon' },
                  { t: 'box', p: [0, -2.5, 0.6], s: [1.2, 1.3, 0.08], c: '#f2f2ee' }]) },
      // he told them.  He told all of them.  The foil did not help
      { shirt: shirt('#3a3f6a', '#3a3f6a', { decal: 'ufo_truth', sleeves: 0.4 }), pants: pants('#5a6a9a', { weave: 'denim' }),
        hat: hat([{ t: 'cone', p: [0, 0.7, 0], s: [1.7, 1.9, 1.7], c: '#d8e2f4', m: 'metal' },
                  { t: 'cyl', p: [0, -0.16, 0], s: [2.2, 0.12, 2.2], c: '#c3d0e4', m: 'metal' },
                  { t: 'box', p: [0, -2.3, 0.62], s: [0.6, 0.9, 0.1], c: '#14151e' },
                  { t: 'box', p: [0, -2.3, 0.68], s: [0.5, 0.74, 0.04], c: '#ff4a4a', m: 'neon' }]) },
      // both ends of the cow, reconciled
      { shirt: shirt('#f4efe6', '#f4efe6', { weave: 'ufo_cowhide' }),
            pants: pants('#f4efe6', { weave: 'ufo_cowhide', cuff: '#2a2420' }),
        hat: hat([{ t: 'box', p: [0, 0.02, -0.1], s: [1.7, 0.6, 1.6], c: '#f4efe6', decal: 'ufo_cowhide' },
                  { t: 'box', p: [1.05, 0.1, 0], s: [0.7, 0.36, 0.2], c: '#1e1a18', r: [0, 0, -0.3] },
                  { t: 'box', p: [-1.05, 0.1, 0], s: [0.7, 0.36, 0.2], c: '#f4efe6', r: [0, 0, 0.3] },
                  { t: 'box', p: [0.5, 0.56, 0], s: [0.22, 0.6, 0.22], c: '#e8dcc0', r: [0, 0, -0.35] },
                  { t: 'box', p: [-0.5, 0.56, 0], s: [0.22, 0.6, 0.22], c: '#e8dcc0', r: [0, 0, 0.35] },
                  { t: 'box', p: [0, -1.6, 0.66], s: [0.5, 0.5, 0.4], c: '#d8b24a', m: 'metal' }]) },
      // a day tripper: the shirt from the stall (four arms, two in use), the mask pushed up
      { shirt: shirt('#eef2fa', '#eef2fa', { decal: 'ufo_tshirt', sleeves: 0.3 }), pants: pants('#34c8c0', { length: 0.5 }),
        hat: hat([{ t: 'egg', p: [0, 0.5, -0.2], s: [1.8, 2.0, 1.6], c: '#6ad25a', r: [2.6, 0, 0] },
                  { t: 'sph', p: [0.42, 0.86, 0.42], s: [0.6, 0.44, 0.7], c: '#0b0d16' },
                  { t: 'sph', p: [-0.42, 0.86, 0.42], s: [0.6, 0.44, 0.7], c: '#0b0d16' }]) }
    ]);
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro && Intro.register) {
    /* Short and plain for now: stars, a hole in them, the hole lights up. */
    Intro.register('ufo', {
      tagline: 'Everybody dressed for it. Something answered.',
      accent: N.green,
      cues: [[0.3, 'll_ufo_ding', 0.7], [1.6, 'll_ufo_wake', 1.0]],
      tagY: 836, tagAt: 2.6,
      setup: function (r) {
        var d = { stars: [] };
        for (var i = 0; i < 260; i++) d.stars.push([r() * 1600, r() * 760, 1 + r() * 2.4]);
        return d;
      },
      draw: function (ctx, t, d) {
        var g = ctx.createLinearGradient(0, 0, 0, 900), on = Math.max(0, Math.min(1, (t - 1.5) / 0.9));
        g.addColorStop(0, '#070a26'); g.addColorStop(0.8, '#17465c'); g.addColorStop(1, '#3a2a5a');
        ctx.fillStyle = g; ctx.fillRect(0, 0, 1600, 900);
        ctx.fillStyle = '#f4f8ff';
        d.stars.forEach(function (s) { if (Math.pow((s[0] - 800) / 420, 2) + Math.pow((s[1] - 380) / 110, 2) > 1) ctx.fillRect(s[0],
                  s[1], s[2], s[2]); });
        for (var k = 0; k < 24; k++) {
          var a = k / 24 * TAU;
          ctx.globalAlpha = on * (0.5 + 0.5 * Math.sin(t * 9 + k));
          ctx.fillStyle = KEYS[k % 5]; ctx.beginPath();
          ctx.ellipse(800 + Math.cos(a) * 400, 380 + Math.sin(a) * 100, 13, 7, 0, 0, TAU); ctx.fill();
        }
        ctx.globalAlpha = on * 0.28; ctx.fillStyle = N.green;
        ctx.beginPath(); ctx.moveTo(740, 430); ctx.lineTo(860, 430); ctx.lineTo(1080, 900); ctx.lineTo(520, 900); ctx.closePath();
        ctx.fill();
        ctx.globalAlpha = 1;
      },
      title: function (ctx, t, d, run) {
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.font = '900 92px Verdana, sans-serif';
        ctx.fillStyle = '#eef2fa'; ctx.fillText((run.info.name || 'Little Green Days').toUpperCase(), 800, 690);
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    /* The same: the saucer on its plinth, the horde, the night. */
    Thumbs.registerWorld('ll_ufo', {
      camera: [[30, 18, 52], [0, 10, -30], 60],
      sky: { top: '#070a26', horizon: '#17465c', sun: [-0.52, 0.44, -0.62], clouds: 0.16, tint: '#a9b4ff' },
      build: function (parts, k) {
        k.box([0, -0.5, -40], [360, 1, 320], '#9289be', { st: 1 });
        k.shape('cyl', [0, 3, -34], [30, 6, 30], '#a7a3c4');
        k.shape('hemi', [0, 9, -34], [52, 7, 52], CHROME, { m: 'metal' });
        k.shape('hemi', [0, 14, -34], [20, 8, 20], N.green, { m: 'neon' });
        k.horde(10, -24, -18, 30, 0, 0.1, 'ufo', 12);
        k.survivor(20, 26, PI, 0, 0);
      }
    });
  }
})(window);
