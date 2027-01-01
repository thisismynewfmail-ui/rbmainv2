/* The Constellation Walk (app/game/maps/events/sky_sprint/constellations.py):
   a path between the stars, wound like the arm of a galaxy round a needle of
   light.  This script carries the course's own machines' browser half (the
   rules' is app/game/worlds/area_rules/sky_sprint/constellations.py), how all
   its machines look, and its moving scenery:

     cn_sky        the night itself: stars, milky way, nebulae, falling stars
     cn_galaxy     the galaxy that turns under it all, and the hole in its middle
     cn_needle     the needle of light that stands out of the hole
     cn_lit        the blocks of the place that shine by themselves
     cn_runner     your own constellation, up ahead: a star for each checkpoint
     cn_aurora     the northern lights, behind the Bear
     cn_carrier    the Water-carrier, dozing, and the jar left running: a river of
                   stars that falls all the way down to the galaxy
     cn_zodiac     constellations that draw themselves and go for a walk
     cn_wanderers  far planets in procession, a comet, a lost satellite
     cn_armillary  the great armillary sphere in the garden, its rings turning
     cn_gazers     stargazers on the terraces, each at a telescope
     cn_orrery     the Observatory's orrery: planets on brass arms, its floor
     cn_scholars   astronomers at their books
     cn_telescope  the great telescope, the observer at it and the cat on it
     cn_chimes     star chimes over a dark path, stirring
     cn_lighter    a lamplighter lighting a star with a long pole
     cn_bearlife   the Great Bear's ears and eyes, its snores going up
     cn_dreams     what it is dreaming of, adrift in bubbles round its heart
     cn_camper     somebody camping on its head
     cn_tail       the line its tail is drawn by, a glint running along it
     cn_waiting    somebody waiting for a swan
     cn_maiden     the Maiden, taller than a tower, holding out the Scales
     cn_saturn     Saturn, its bands, its rings of ice and its moons
     cn_gnome      a garden gnome a long way from home
     cn_parked     a parked comet, clamped, and the warden writing the ticket
     cn_beach      a deckchair by the black hole
     cn_moon       the ball of the moon, half of it done
     cn_moonlife   the crew glazing the moon, its halo
     cn_shopsign   the crescent hung out over the bakery's door
     cn_oven       a baker's oven, its fire
     cn_bakers     the bakers of the Moon Bakery
     cn_mobile     crescents hung up to cool
     cn_archer     the Archer, half horse, drawing his bow
     cn_sweeper    somebody sweeping stardust off the edge
     cn_fisher     the sleeper on the crescent, fishing
     cn_laundry    a washing line between two rocks
     cn_polestar   the Pole Star: it flares for whoever gets there
     cn_keepers    the two who look after it
     cn_trails     the whole sky's stars, trailing round it */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, HALF = Math.PI / 2;
  var GOLD = '#ffd86a', WHITE = '#fffdf2', PINK = '#ff5ac8', TEAL = '#38f0dc', VIOLET = '#8a5aff', BLUE = '#5a8aff';
  var INK = '#0b0d30', NIGHT = '#1c2270', ICE = '#bfe8ff', AMBER = '#ffb84a', BRASS = '#c8963a', BRASS_D = '#8a6424';
  var BEAR = '#4256dc', BEAR_L = '#6a80ff', BEAR_D = '#2a369e', IVORY = '#fff2cc', ROSE = '#ff8ab0';

  // ============================================================= painters
  /* Everything soft in the sky -- the galaxy, the milky way, the nebulae --
     is a sticker (a part with a negative alpha: only its picture is drawn,
     at the picture's own opacity), so each is painted once, small, with a
     clear edge all round. */
  var T = global.Textures;
  function scatter(seed) {
    var s = seed * 9973 + 17;
    return function () { s = (s * 16807 + 11) % 2147483647; return (s & 0xffffff) / 0x1000000; };
  }
  function blob(ctx, x, y, r, rgb, a) {
    var g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, 'rgba(' + rgb + ',' + a + ')');
    g.addColorStop(0.45, 'rgba(' + rgb + ',' + (a * 0.42) + ')');
    g.addColorStop(1, 'rgba(' + rgb + ',0)');
    ctx.fillStyle = g;
    ctx.fillRect(x - r, y - r, r * 2, r * 2);
  }
  /* Whatever has been painted, faded out to nothing at the cell's rim. */
  function feather(ctx, inner) {
    ctx.globalCompositeOperation = 'destination-in';
    var g = ctx.createRadialGradient(64, 64, inner, 64, 64, 62);
    g.addColorStop(0, 'rgba(0,0,0,1)');
    g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
    ctx.globalCompositeOperation = 'source-over';
  }
  function spark(ctx, x, y, r, c) {
    ctx.fillStyle = c;
    ctx.beginPath();
    for (var i = 0; i < 8; i++) {
      var a = i * Math.PI / 4, q = i % 2 ? r * 0.26 : r;
      ctx[i ? 'lineTo' : 'moveTo'](x + Math.sin(a) * q, y - Math.cos(a) * q);
    }
    ctx.closePath(); ctx.fill();
  }
  function words(ctx, text, x, y, size, c, align, face) {
    ctx.font = (face || 'bold') + ' ' + size + 'px Verdana, sans-serif';
    ctx.textAlign = align || 'center'; ctx.textBaseline = 'middle';
    ctx.fillStyle = c; ctx.fillText(text, x, y);
  }
  function figure(ctx, pts, lines, c, r, w) {
    // a constellation, painted: its lines, then its stars
    ctx.strokeStyle = c; ctx.lineWidth = w || 1.4; ctx.beginPath();
    lines.forEach(function (l) { ctx.moveTo(pts[l[0]][0], pts[l[0]][1]); ctx.lineTo(pts[l[1]][0], pts[l[1]][1]); });
    ctx.stroke();
    pts.forEach(function (q, i) { spark(ctx, q[0], q[1], r * (i % 3 ? 0.8 : 1.2), c); });
  }
  var DIPPER = [[[10, 26], [30, 18], [44, 26], [60, 34], [58, 56], [88, 60], [94, 36]],
                [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 3]]];
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    // a puff of glowing dust, in the sky's colours
    var PUFFS = { pink: ['255,90,200', '255,190,240'], teal: ['40,220,220', '190,255,250'], violet: ['130,80,255', '210,180,255'],
                  gold: ['255,190,90', '255,244,210'], blue: ['70,120,255', '190,215,255'] };
    Object.keys(PUFFS).forEach(function (name, i) {
      paint('cn_puff_' + name, function (ctx) {
        var r = scatter(i + 3), c = PUFFS[name];
        blob(ctx, 64, 64, 62, c[0], 0.55);
        for (var k = 0; k < 26; k++) {
          var a = r() * TAU, d = r() * 40;
          blob(ctx, 64 + Math.cos(a) * d, 64 + Math.sin(a) * d, 8 + r() * 16, k % 3 ? c[0] : c[1], 0.22 + r() * 0.2);
        }
        feather(ctx, 26);
      });
    });
    // a fold of the northern lights: bright along its hem, rays going up out of
    // it, and clear at both sides, so that the next fold laid over half of it
    // makes one curtain of them
    [['60,255,190', '90,130,255'], ['255,110,210', '150,90,255']].forEach(function (c, i) {
      paint('cn_aurora_' + i, function (ctx) {
        var r = scatter(i + 41);
        for (var x = 0; x < 128; x += 2) {
          var side = 0.5 - 0.5 * Math.cos(x / 128 * TAU), up = 46 + r() * 62, hem = 116 + Math.sin(x * 0.14) * 4, a = side * (0.42 + 0.34 * r());
          var g = ctx.createLinearGradient(0, hem + 8, 0, hem - up);
          g.addColorStop(0, 'rgba(' + c[0] + ',0)'); g.addColorStop(0.1, 'rgba(' + c[0] + ',' + a + ')');
          g.addColorStop(0.42, 'rgba(' + c[1] + ',' + a * 0.5 + ')'); g.addColorStop(1, 'rgba(' + c[1] + ',0)');
          ctx.fillStyle = g; ctx.fillRect(x, 0, 2, 128);
        }
      });
    });
    paint('cn_halo', function (ctx) { blob(ctx, 64, 64, 62, '255,246,214', 0.62); feather(ctx, 10); });
    // nebulae: billows of two colours, a lit rim, dark lanes, a few new stars
    var NEB = [['255,70,190', '120,60,255', '255,220,250'], ['40,210,220', '60,90,255', '220,255,250'],
               ['255,140,90', '255,60,170', '255,240,210'], ['120,90,255', '40,200,230', '235,225,255']];
    NEB.forEach(function (c, i) {
      paint('cn_nebula_' + i, function (ctx) {
        var r = scatter(31 + i * 7), k, x, y, a;
        for (k = 0; k < 60; k++) {
          a = r() * TAU; var d = Math.pow(r(), 0.7) * 46;
          blob(ctx, 64 + Math.cos(a) * d * 1.1, 64 + Math.sin(a) * d * 0.8, 10 + r() * 18, k % 2 ? c[0] : c[1], 0.16 + r() * 0.16);
        }
        x = 30; y = 40 + r() * 30; a = r() * 0.6;
        for (k = 0; k < 40; k++) {                    // the lit rim, wandering through
          blob(ctx, x, y, 4 + r() * 6, c[2], 0.32);
          a += (r() - 0.5) * 0.9; x += Math.cos(a) * 2.6; y += Math.sin(a) * 2.6;
        }
        ctx.globalCompositeOperation = 'destination-out';
        for (k = 0; k < 16; k++) blob(ctx, 24 + r() * 80, 24 + r() * 80, 5 + r() * 12, '0,0,0', 0.5);
        ctx.globalCompositeOperation = 'source-over';
        for (k = 0; k < 7; k++) blob(ctx, 24 + r() * 80, 24 + r() * 80, 1.6 + r() * 1.2, '255,255,255', 0.95);
        feather(ctx, 30);
      });
    });
    // the milky way: a length of the band, rifted down its middle
    [0, 1, 2].forEach(function (i) {
      paint('cn_milky_' + i, function (ctx) {
        var r = scatter(77 + i * 13), k;
        for (k = 0; k < 90; k++) {
          var x = 14 + r() * 100, y = 64 + (r() + r() + r() - 1.5) * 34;
          blob(ctx, x, y, 8 + r() * 14, k % 5 === 0 ? '255,214,170' : (k % 3 === 0 ? '214,170,255' : '170,196,255'), 0.13 + r() * 0.1);
        }
        for (k = 0; k < 26; k++) blob(ctx, 12 + r() * 104, 64 + (r() - 0.5) * 20, 5 + r() * 8, '255,244,226', 0.26);
        ctx.globalCompositeOperation = 'destination-out';
        var yy = 58 + r() * 12;
        for (k = 0; k < 34; k++) { yy += (r() - 0.5) * 6; blob(ctx, 6 + k * 3.5, yy, 4 + r() * 7, '0,0,0', 0.55); }
        ctx.globalCompositeOperation = 'source-over';
        for (k = 0; k < 170; k++) {
          ctx.fillStyle = 'rgba(255,255,255,' + (0.2 + r() * 0.6) + ')';
          ctx.fillRect(6 + r() * 116, 64 + (r() + r() - 1) * 50, 0.8, 0.8);
        }
        // clear at every edge: the lengths of it are laid half over each other
        ctx.globalCompositeOperation = 'destination-in';
        var g = ctx.createLinearGradient(2, 0, 126, 0);
        g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, 'rgba(0,0,0,1)'); g.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
        g = ctx.createLinearGradient(0, 2, 0, 126);
        g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.3, 'rgba(0,0,0,1)'); g.addColorStop(0.7, 'rgba(0,0,0,1)'); g.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
        ctx.globalCompositeOperation = 'source-over';
      });
    });
    // the finest stars, too many to count
    [0, 1].forEach(function (i) {
      paint('cn_stars_' + i, function (ctx) {
        var r = scatter(140 + i * 5), tint = ['255,255,255', '200,220,255', '255,232,200', '255,214,240'];
        for (var k = 0; k < 130; k++) {
          ctx.fillStyle = 'rgba(' + tint[Math.floor(r() * 4)] + ',' + (0.15 + r() * 0.4) + ')';
          var s = 0.6 + r() * 0.4;
          ctx.fillRect(4 + r() * 120, 4 + r() * 120, s, s);
        }
      });
    });
    // what the animals are cut out of: a coat of small stars
    paint('cn_skin', function (ctx) {
      var r = scatter(51), k;
      for (k = 0; k < 9; k++) blob(ctx, r() * 128, r() * 128, 16 + r() * 20, k % 2 ? '150,120,255' : '90,190,255', 0.16);
      for (k = 0; k < 90; k++) {
        ctx.fillStyle = 'rgba(255,255,255,' + (0.25 + r() * 0.6) + ')';
        var s = 0.8 + r() * 1.1;
        ctx.fillRect(r() * 126, r() * 126, s, s);
      }
      for (k = 0; k < 9; k++) spark(ctx, 6 + r() * 116, 6 + r() * 116, 2.6 + r() * 2.4, k % 3 ? '#ffffff' : '#ffe8a0');
    });
    // the inside of the dome: the sky as somebody painted it, in gold
    paint('cn_painted', function (ctx) {
      var r = scatter(9), k;
      figure(ctx, [[20, 30], [44, 20], [70, 34], [60, 60], [96, 70], [108, 44]], [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 2]], '#ffd86a', 4.4);
      figure(ctx, [[18, 96], [40, 84], [54, 104], [80, 98], [104, 112]], [[0, 1], [1, 2], [2, 3], [3, 4]], '#ffd86a', 3.6);
      for (k = 0; k < 40; k++) { ctx.fillStyle = 'rgba(255,232,170,' + (0.4 + r() * 0.5) + ')'; ctx.fillRect(r() * 126, r() * 126, 1.5, 1.5); }
    });
    // shelves: books, and jars of light
    paint('cn_books', function (ctx) {
      var r = scatter(23), cs = ['#c8402a', '#3a6ac8', '#e8b83a', '#3aa87a', '#8a4ac8', '#e8e0d0', '#2a3a6a', '#d87a3a'];
      ctx.fillStyle = '#2a1608'; ctx.fillRect(0, 0, 128, 128);
      for (var row = 0; row < 5; row++) {
        var y = row * 25.6 + 3, x = 3;
        while (x < 122) {
          var w = 4 + r() * 6, h = 15 + r() * 6, lean = r() < 0.08;
          ctx.save(); ctx.translate(x, y + 21); if (lean) ctx.rotate(0.22);
          ctx.fillStyle = cs[Math.floor(r() * cs.length)]; ctx.fillRect(0, -h, w - 0.8, h);
          ctx.fillStyle = 'rgba(255,232,160,0.85)'; ctx.fillRect(0.8, -h + 3, w - 2.4, 1.4); ctx.fillRect(0.8, -5, w - 2.4, 1);
          ctx.restore(); x += w + (lean ? 4 : 0);
        }
        ctx.fillStyle = '#6a4020'; ctx.fillRect(0, y + 21, 128, 3.4);
      }
    });
    paint('cn_jars', function (ctx) {
      var r = scatter(29), cs = ['255,216,106', '255,120,200', '80,240,220', '150,170,255', '255,255,255'];
      ctx.fillStyle = '#2a1608'; ctx.fillRect(0, 0, 128, 128);
      for (var row = 0; row < 4; row++) {
        var y = row * 32 + 28;
        for (var k = 0; k < 6; k++) {
          var x = 12 + k * 20.6, c = cs[Math.floor(r() * 5)];
          ctx.fillStyle = 'rgba(210,230,255,0.28)'; ctx.fillRect(x - 6.5, y - 18, 13, 18);
          blob(ctx, x, y - 9, 13, c, 0.95); spark(ctx, x, y - 9, 5.4, '#ffffff');
          ctx.fillStyle = '#c8963a'; ctx.fillRect(x - 5, y - 21.4, 10, 3.4);
        }
        ctx.fillStyle = '#6a4020'; ctx.fillRect(0, y, 128, 4);
      }
    });
    paint('cn_slate', function (ctx) {
      ctx.fillStyle = '#16202c'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = 'rgba(240,246,255,0.85)'; ctx.lineWidth = 1.2;
      [12, 20, 28].forEach(function (q, i) { ctx.beginPath(); ctx.ellipse(34, 40, q, q * 0.5, 0.3, 0, TAU); ctx.stroke(); ctx.fillStyle = ['#ffd86a', '#8ad8ff', '#ff9ab0'][i]; ctx.beginPath(); ctx.arc(34 + q * Math.cos(i * 2), 40 + q * 0.5 * Math.sin(i * 2), 2.6, 0, TAU); ctx.fill(); });
      words(ctx, 'STARS', 94, 18, 12, '#f4f8ff'); words(ctx, 'COUNTED:', 94, 32, 12, '#f4f8ff');
      words(ctx, '4012', 94, 50, 18, '#ffd86a');
      ctx.strokeStyle = '#ff8a8a'; ctx.lineWidth = 2.4; ctx.beginPath(); ctx.moveTo(72, 55); ctx.lineTo(117, 45); ctx.stroke();
      words(ctx, 'LOST COUNT.', 64, 84, 14, '#f4f8ff'); words(ctx, 'START AGAIN', 64, 104, 14, '#ff9ab0');
    });
    paint('cn_chart', function (ctx) {
      ctx.fillStyle = '#16246a'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = 'rgba(160,200,255,0.55)'; ctx.lineWidth = 1;
      [54, 38, 22].forEach(function (q) { ctx.beginPath(); ctx.arc(64, 64, q, 0, TAU); ctx.stroke(); });
      for (var k = 0; k < 12; k++) { ctx.beginPath(); ctx.moveTo(64, 64); ctx.lineTo(64 + Math.cos(k * TAU / 12) * 54, 64 + Math.sin(k * TAU / 12) * 54); ctx.stroke(); }
      ctx.save(); ctx.translate(14, 34); ctx.scale(0.86, 0.86); figure(ctx, DIPPER[0], DIPPER[1], '#ffffff', 5); ctx.restore();
      ctx.fillStyle = '#ff4a4a'; ctx.beginPath(); ctx.arc(78, 98, 4, 0, TAU); ctx.fill();
      words(ctx, 'YOU ARE HERE', 66, 112, 11, '#ffd86a');
    });
    // the orrery's floor: the wheel of the year, a figure in every house
    paint('cn_zodiac', function (ctx) {
      ctx.fillStyle = '#1a246e'; ctx.beginPath(); ctx.arc(64, 64, 63, 0, TAU); ctx.fill();
      ctx.lineWidth = 2.4; ctx.strokeStyle = '#ffd86a';
      [61.5, 40, 20].forEach(function (q) { ctx.beginPath(); ctx.arc(64, 64, q, 0, TAU); ctx.stroke(); });
      var r = scatter(3), k;
      for (k = 0; k < 12; k++) {
        var a = k * TAU / 12;
        ctx.strokeStyle = '#c8963a'; ctx.lineWidth = 1.6; ctx.beginPath();
        ctx.moveTo(64 + Math.cos(a) * 40, 64 + Math.sin(a) * 40); ctx.lineTo(64 + Math.cos(a) * 61, 64 + Math.sin(a) * 61); ctx.stroke();
        ctx.save(); ctx.translate(64 + Math.cos(a + 0.26) * 51, 64 + Math.sin(a + 0.26) * 51); ctx.rotate(a + 0.26 + HALF);
        var pts = [], ln = [];
        for (var j = 0; j < 4 + k % 2; j++) { pts.push([-8 + j * 4.4 + r() * 2, (r() - 0.5) * 12]); if (j) ln.push([j - 1, j]); }
        figure(ctx, pts, ln, '#fff4d0', 2.6, 1); ctx.restore();
      }
      for (k = 0; k < 16; k++) {
        var b = k * TAU / 16, l = k % 2 ? 30 : 37;
        ctx.fillStyle = k % 2 ? '#ff9a3a' : '#ffd86a'; ctx.beginPath();
        ctx.moveTo(64 + Math.cos(b - 0.17) * 19, 64 + Math.sin(b - 0.17) * 19); ctx.lineTo(64 + Math.cos(b) * l, 64 + Math.sin(b) * l);
        ctx.lineTo(64 + Math.cos(b + 0.17) * 19, 64 + Math.sin(b + 0.17) * 19); ctx.fill();
      }
      ctx.fillStyle = '#ffd86a'; ctx.beginPath(); ctx.arc(64, 64, 18, 0, TAU); ctx.fill();
    });
    paint('cn_menu', function (ctx) {
      ctx.fillStyle = '#141a3a'; ctx.fillRect(0, 0, 128, 128);
      words(ctx, 'TONIGHT', 64, 14, 15, '#ffd86a');
      [['NEW MOON', '0.00'], ['CRESCENT', '1.50'], ['HALF', '2.00'], ['GIBBOUS', '3.20'], ['FULL', '4.00']].forEach(function (q, i) {
        words(ctx, q[0], 8, 36 + i * 15, 10.5, '#fffaf0', 'left'); words(ctx, q[1], 120, 36 + i * 15, 10.5, '#8ad8ff', 'right');
      });
      words(ctx, 'ECLIPSE: SOLD OUT', 64, 115, 10, '#ff8ab0');
    });
    paint('cn_phasechart', function (ctx) {
      ctx.fillStyle = '#fff0c8'; ctx.fillRect(0, 0, 128, 128);
      words(ctx, 'BAKE UNTIL', 64, 14, 13, '#7a2a1a'); words(ctx, 'ROUND', 64, 118, 13, '#7a2a1a');
      for (var k = 0; k < 8; k++) {
        var a = k * TAU / 8 - HALF, x = 64 + Math.cos(a) * 36, y = 65 + Math.sin(a) * 34, f = k / 8;
        ctx.fillStyle = '#3a3660'; ctx.beginPath(); ctx.arc(x, y, 10, 0, TAU); ctx.fill();
        ctx.fillStyle = '#ffd86a'; ctx.beginPath();
        var lit = f <= 0.5 ? f * 2 : (1 - f) * 2, side = f <= 0.5 ? 1 : -1;
        ctx.arc(x, y, 10, -HALF, HALF, side < 0); ctx.ellipse(x, y, Math.abs(1 - lit * 2) * 10, 10, 0, HALF, -HALF, lit * 2 > 1 ? side < 0 : side > 0);
        if (lit > 0.02) ctx.fill();
      }
    });
    // a planet's bands, printed right round it
    paint('cn_bands', function (ctx) {
      var cs = ['#e8c07a', '#f4dca0', '#d89a5a', '#f8e8bc', '#e0a868', '#c8844a', '#f0d090', '#e8b878'], y = 0, r = scatter(12);
      while (y < 128) { var h = 4 + r() * 13; ctx.fillStyle = cs[Math.floor(r() * 8)]; ctx.fillRect(0, y, 128, h + 1); y += h; }
      ctx.fillStyle = 'rgba(200,110,60,0.8)'; ctx.beginPath(); ctx.ellipse(40, 80, 11, 5, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = 'rgba(255,244,214,0.7)'; ctx.beginPath(); ctx.ellipse(41, 79, 6, 2.4, 0, 0, TAU); ctx.fill();
    });
    paint('cn_ticket', function (ctx) {
      ctx.fillStyle = '#ffe83a'; ctx.fillRect(0, 0, 128, 128); ctx.fillStyle = '#1a1a1e'; ctx.fillRect(0, 0, 128, 30);
      words(ctx, 'FINE', 64, 16, 24, '#ffe83a'); words(ctx, '76 YEARS', 64, 56, 18, '#1a1a1e'); words(ctx, 'OVERDUE', 64, 80, 18, '#1a1a1e');
      ctx.fillRect(16, 98, 96, 5); ctx.fillRect(16, 110, 70, 5);
    });
  }
  /* A picture's cell, a hair inside its edges: cards as big as these would
     show a line of whatever is painted in the next cell along. */
  var slots = {};
  function slot(name) {
    var s = T && T.decal ? T.decal(name) : null;
    if (!s) return null;
    var mine = slots[name];
    if (!mine || mine.of !== s) {
      var e = 1.2 / ((T.GRID || 16) * (T.CELL || 128));
      mine = slots[name] = { of: s, u: s.u + e, v: s.v + e, s: s.s - 2 * e };
    }
    return mine;
  }

  // ================================================================= rigs
  var Rigs = global.Rigs, SM = global.SkyMachines, Folk = global.SkySprintFolk;
  if (Rigs) {
    // --------------------------------------------- what a frame is spared
    /* There is more up here than anybody can see at once: whatever is behind
       the eye, smaller than a pixel or two, or shut in a room a long way off
       is left out. */
    var REACH = { cn_bakers: 120, cn_oven: 120, cn_mobile: 120, cn_dreams: 110, cn_scholars: 120, cn_orrery: 200, cn_waiting: 190, cn_camper: 190,
                  cn_gnome: 190, cn_beach: 190, cn_sweeper: 190, cn_keepers: 190, cn_lighter: 190, cn_shopsign: 190, cn_armillary: 300 };
    var unseen = function (pen, p, r) {
      var e = pen.eye, w = pen.r.forward;
      if (!e || !w) return false;
      var dx = p[0] - e[0], dy = p[1] - e[1], dz = p[2] - e[2], d = Math.sqrt(dx * dx + dy * dy + dz * dz);
      return d > r && dx * w[0] + dy * w[1] + dz * w[2] < 0.3 * d - 1.15 * r;
    };
    /* ... of the sky, which is all one distance off: ``way`` a direction, ``a``
       how far across it is. */
    var behind = function (pen, x, y, z, a) { var w = pen.r.forward; return !!w && x * w[0] + y * w[1] + z * w[2] < 0.3 - a; };
    var WHOLE = Rigs.Pen.prototype.part;
    var leanPart = function (f, kind, at, size, colour, o) {
      var e = this.eye;
      if (e) {
        var p = f.p, dx = p[0] - e[0], dy = p[1] - e[1], dz = p[2] - e[2], d = Math.sqrt(dx * dx + dy * dy + dz * dz);
        var m = Math.max(size[0], size[1], size[2]) * f.s, off = (Math.abs(at[0]) + Math.abs(at[1]) + Math.abs(at[2])) * f.s, w = this.r.forward;
        if (m < (d - off) * 0.0034) return;
        if (w && d > m + off && dx * w[0] + dy * w[1] + dz * w[2] < 0.3 * d - 1.15 * (off + m)) return;
      }
      WHOLE.call(this, f, kind, at, size, colour, o);
    };
    var sparing = function (pen, fn) {
      pen.part = leanPart;
      try { fn(); } finally { delete pen.part; }
    };
    Rigs = Object.create(Rigs);
    Rigs.register = function (kind, make) {
      global.Rigs.register(kind, function (spec, ctx) {
        var rig = make(spec, ctx), draw = rig.draw, reach = REACH[kind] || 0;
        rig.draw = function (pen, t, c) {
          var at = rig.at || spec.p;
          if (reach && pen.away(at) > reach || rig.radius < 1000 && unseen(pen, at, rig.radius)) return;
          sparing(pen, function () { draw.call(rig, pen, t, c); });
        };
        return rig;
      });
    };
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, point = Rigs.point, rgb = Rigs.rgb;
    var WHITE_RGB = [1, 1, 1];
    var clamp = Rigs.clamp;
    var smooth = function (k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
    var person = function (pen, f, o) { return Folk ? Folk.person(pen, f, o) : null; };
    var pose = function () { return global.Mannequin ? global.Mannequin.merge.apply(null, arguments) : {}; };
    var Man = function () { return global.Mannequin; };
    var near = function (ctx, at, radius) {
      var best = null, bd = radius, list = ctx && ctx.players ? ctx.players() : [];
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos;
        if (!q || Math.abs(q[1] - at[1]) > radius) continue;
        var d = Math.hypot(q[0] - at[0], q[2] - at[2]);
        if (d < bd) { bd = d; best = q; }
      }
      return best;
    };

    // ------------------------------------------------- light, and lines of it
    /* A four-pointed star that turns its face to you, twinkling. */
    var twinkle = function (pen, p, s, colour, tw) {
      var e = pen.eye || [0, 0, 0], dx = e[0] - p[0], dy = e[1] - p[1], dz = e[2] - p[2], d = Math.hypot(dx, dy, dz) || 1;
      s *= 0.8 + 0.3 * tw;
      pen.r.pushRaw('sparkle', p[0], p[1], p[2], -Math.asin(clamp(dy / d, -1, 1)), Math.atan2(dx, dz), 0, s, s, s * 0.14, rgb(colour || WHITE), 1, 0, 2, 0.6, null);
      pen.count++;
    };
    /* A soft light: a card of it, facing you. */
    var glow = function (pen, p, s, name) {
      var e = pen.eye || [0, 0, 0], dx = e[0] - p[0], dy = e[1] - p[1], dz = e[2] - p[2], d = Math.hypot(dx, dy, dz) || 1;
      pen.r.pushRaw('box', p[0], p[1], p[2], -Math.asin(clamp(dy / d, -1, 1)), Math.atan2(dx, dz), 0, s, s, 0.05, WHITE_RGB, -1, 0, 0, 1, slot(name));
      pen.count++;
    };
    /* A line of light between two of a frame's points. */
    var line = function (pen, f, a, b, w, colour, al) {
      pen.rod(point(f, a), point(f, b), w * f.s, colour || GOLD, al === undefined ? { m: 'neon' } : { m: 'neon', a: al }, 'box');
    };
    /* A picture wrapped right round something (a planet's bands), with no line
       showing where its two ends meet. */
    var wrapped = function (pen, f, kind, at, size, colour, name) {
      var e = Rigs.euler(f.r), p = point(f, at);
      pen.r.pushRaw(kind, p[0], p[1], p[2], e[0], e[1], e[2], size[0] * f.s, size[1] * f.s, size[2] * f.s, rgb(colour), 1, 0, 0, 0, slot(name), true);
      pen.count++;
    };
    /* Everything drawn inside ``fn`` shines by itself as well, ``k`` of the way:
       nothing up here is only lit from outside. */
    var lit = function (pen, k, fn) {
      var real = pen.r;
      pen.r = { far: real.far, forward: real.forward, pushRaw: function (kind, x, y, z, rx, ry, rz, sx, sy, sz, c, a, st, mat, em, dec, wrap) {
        real.pushRaw(kind, x, y, z, rx, ry, rz, sx, sy, sz, c, a, st, mat, mat === 2 ? em : (em || k), dec, wrap);
      } };
      try { fn(); } finally { pen.r = real; }
    };
    /* ... for a rig whose whole draw does. */
    var shining = function (k, rig) {
      var draw = rig.draw;
      rig.draw = function (pen, t, ctx) { lit(pen, k, function () { draw.call(rig, pen, t, ctx); }); };
      return rig;
    };
    /* A block of an animal of the night: its coat is stars. */
    var hide = function (pen, f, at, size, colour, o) {
      o = o || {};
      o.dec = 'cn_skin'; o.dw = 1;
      pen.part(f, 'box', at, size, colour, o);
    };
    /* ... edged with light along the long way of it (x, y or z). */
    var edge = function (pen, f, at, size, axis, w, colour) {
      var a = axis, b = (axis + 1) % 3, c = (axis + 2) % 3;
      for (var i = 0; i < 4; i++) {
        var q = at.slice(), s = [w, w, w];
        q[b] += (i & 1 ? 1 : -1) * size[b] / 2;
        q[c] += (i & 2 ? 1 : -1) * size[c] / 2;
        s[a] = size[a] + w;
        pen.part(f, 'box', q, s, colour || GOLD, { m: 'neon' });
      }
    };

    /* What the place has that shines: every block of its ``bits`` -- where, how
       big, what colour, how much by itself, how it is turned, what shape, and
       whether it has studs. */
    Rigs.register('cn_lit', function (spec) {
      var bits = (spec.bits || []).map(function (q) {
        var c = q.slice();
        c[0] += spec.p[0]; c[2] += spec.p[2]; c[6] = rgb(q[6]); c[13] = Math.max(q[3], q[4], q[5]);
        return c;
      });
      return {
        radius: 4000,
        draw: function (pen) {
          for (var i = 0; i < bits.length; i++) {
            var q = bits[i], d = pen.away(q);
            if (d > 460 || q[13] < d * 0.0034 || unseen(pen, q, q[13])) continue;
            pen.r.pushRaw(q[11] || 'box', q[0], q[1], q[2], q[8] || 0, q[9] || 0, q[10] || 0, q[3], q[4], q[5], q[6], 1, q[12] || 0, 0, q[7], null);
          }
        }
      };
    });

    // ================================================================ the sky
    /* How far off the sky hangs: past everything on the course, and near
       enough that the far plane never cuts it nor the haze swallows it. */
    var farOf = function (pen) { return (pen.r && pen.r.far) || 900; };

    /* A picture on the sky: at ``p``, facing the eye in the middle of it. */
    var hang = function (pen, eye, c, sn, yaw, s, R) {
      // s = [direction x, y, z, width, height, roll, picture] (sizes for a sky of radius 1)
      var dx = s[0] * c + s[2] * sn, dz = -s[0] * sn + s[2] * c, dy = s[1];
      if (behind(pen, dx, dy, dz, 0.75 * Math.max(s[3], s[4]))) return;
      pen.r.pushRaw('box', eye[0] + dx * R, eye[1] + dy * R, eye[2] + dz * R, Math.asin(dy), Math.atan2(-dx, -dz), s[5] || 0,
                    s[3] * R, s[4] * R, 0.05, WHITE_RGB, -1, 0, 0, 1, slot(s[6]));
    };

    /* The night itself, hung round whoever is looking: the finest stars, the
       milky way and the nebulae as pictures, the others one by one, the bright
       ones twinkling, and now and then one that falls -- a great many, while
       the shower is on.  The whole of it turns, very slowly, about the Pole. */
    Rigs.register('cn_sky', function (spec, ctx) {
      var fields = [], band = [], nebs = [], small = [], stars = [], i;
      var N = 40;
      for (i = 0; i < N; i++) {
        var y = 1 - (i + 0.5) / N * 1.6, r = Math.sqrt(Math.max(0, 1 - y * y)), a = i * 2.39996;
        fields.push([Math.cos(a) * r, y, Math.sin(a) * r, 0.7, 0.7, hash(i) * TAU, 'cn_stars_' + (i % 2)]);
      }
      // the milky way: a great circle, leaning over
      var tilt = 1.02, turn = 0.5, M = 26;
      for (i = 0; i < M; i++) {
        var u = i / M * TAU, cx = Math.cos(u), cz = Math.sin(u);
        var px = cx, py = cz * Math.sin(tilt), pz = cz * Math.cos(tilt);
        var tx = -Math.sin(u), ty = Math.cos(u) * Math.sin(tilt), tz = Math.cos(u) * Math.cos(tilt);
        var ct = Math.cos(turn), st = Math.sin(turn);
        var d = [px * ct + pz * st, py, -px * st + pz * ct], tg = [tx * ct + tz * st, ty, -tx * st + tz * ct];
        // the roll that lays the picture's x along the band
        var ry = Math.atan2(-d[0], -d[2]), rx = Math.asin(d[1]);
        var right = [Math.cos(ry), 0, -Math.sin(ry)];
        var up = [Math.sin(ry) * Math.sin(rx), Math.cos(rx), Math.cos(ry) * Math.sin(rx)];
        var roll = Math.atan2(tg[0] * up[0] + tg[1] * up[1] + tg[2] * up[2], tg[0] * right[0] + tg[2] * right[2]);
        band.push([d[0], d[1], d[2], 0.52, 0.56 + 0.12 * Math.sin(u * 2 + 1), roll, 'cn_milky_' + (i % 3)]);
      }
      var NEBS = [[0.9, 0.34, 0.86, 0], [2.5, 0.2, 0.7, 1], [3.7, 0.5, 0.8, 3], [5.2, 0.16, 0.9, 2], [0.1, 0.72, 0.56, 1],
                  [4.4, -0.12, 0.76, 0], [1.7, -0.2, 0.84, 3], [5.9, 0.5, 0.5, 0], [3.1, -0.3, 0.92, 1]];
      NEBS.forEach(function (n, k) {
        var ce = Math.cos(n[1]);
        nebs.push([Math.cos(n[0]) * ce, Math.sin(n[1]), Math.sin(n[0]) * ce, n[2], n[2] * 0.8, k * 1.3, 'cn_nebula_' + n[3]]);
      });
      var tint = ['#ffffff', '#dfe8ff', '#ffe8c8', '#c8dcff', '#ffd8ec'].map(rgb);
      for (i = 0; i < 300; i++) {
        var yy = -0.5 + hash(i * 3.3 + 0.7) * 1.48, rr = Math.sqrt(Math.max(0, 1 - yy * yy)), aa = hash(i * 7.1 + 0.3) * TAU;
        small.push([Math.cos(aa) * rr, yy, Math.sin(aa) * rr, 0.0011 + Math.pow(hash(i * 1.9), 4) * 0.0026, tint[i % 5]]);
      }
      for (i = 0; i < 46; i++) {
        yy = -0.3 + hash(i * 5.3) * 1.25; rr = Math.sqrt(Math.max(0, 1 - yy * yy)); aa = hash(i * 9.1) * TAU;
        stars.push([Math.cos(aa) * rr, yy, Math.sin(aa) * rr, 0.009 + Math.pow(hash(i * 1.9), 3) * 0.02, hash(i) * TAU,
                    i % 7 === 0 ? '#ffd8a0' : (i % 5 === 0 ? '#a8c8ff' : '#ffffff')]);
      }
      return {
        radius: 4000,
        draw: function (pen, t) {
          var eye = pen.eye || spec.p, R = farOf(pen) * 0.62, yaw = t * 0.004, k, s;
          var c = Math.cos(yaw), sn = Math.sin(yaw);
          for (k = 0; k < nebs.length; k++) hang(pen, eye, c, sn, yaw, nebs[k], R);
          for (k = 0; k < fields.length; k++) hang(pen, eye, c, sn, yaw, fields[k], R);
          for (k = 0; k < band.length; k++) hang(pen, eye, c, sn, yaw, band[k], R * 0.99);
          for (k = 0; k < small.length; k++) {
            s = small[k];
            var w0 = s[3] * R, x0 = s[0] * c + s[2] * sn, z0 = -s[0] * sn + s[2] * c;
            if (behind(pen, x0, s[1], z0, 0)) continue;
            pen.r.pushRaw('box', eye[0] + x0 * R * 0.98, eye[1] + s[1] * R * 0.98, eye[2] + z0 * R * 0.98,
                          0.6, k, 0.5, w0, w0, w0, s[4], 1, 0, 0, 1, null);
          }
          for (k = 0; k < stars.length; k++) {
            s = stars[k];
            if (behind(pen, s[0] * c + s[2] * sn, s[1], -s[0] * sn + s[2] * c, 0.04)) continue;
            var tw = 0.62 + 0.38 * Math.sin(t * (1.2 + (k % 7) * 0.4) + s[4] * 5);
            twinkle(pen, [eye[0] + (s[0] * c + s[2] * sn) * R * 0.97, eye[1] + s[1] * R * 0.97, eye[2] + (-s[0] * sn + s[2] * c) * R * 0.97],
                    s[3] * R * 2, s[5], tw);
          }
          // the falling ones: a lane at a time, each gone in a breath
          var tws = ctx && ctx.twist ? ctx.twist() : null, storm = !!(tws && tws.on), lanes = storm ? 22 : 4;
          for (k = 0; k < lanes; k++) {
            var per = storm ? 1.7 + (k % 5) * 0.4 : 5.3 + k * 2.1, n = Math.floor(t / per + k * 0.37), f = (t / per + k * 0.37) % 1;
            var gone = storm ? 0.5 : 0.16;
            if (f > gone) continue;
            var q0 = f / gone, h0 = hash(n * 3.1 + k) * TAU, el = 0.3 + hash(n * 5.7 + k) * 0.75, dir = storm ? 1 : (hash(n + k) > 0.5 ? 1 : -1);
            for (var j = 0; j < 9; j++) {
              var v = q0 - j * 0.028;
              if (v < 0) continue;
              var az = h0 + dir * v * 0.55, e2 = el - v * 0.4, ce = Math.cos(e2), sz = R * (storm ? 0.0085 : 0.006) * (1 - j / 10);
              pen.r.pushRaw('box', eye[0] + Math.cos(az) * ce * R * 0.95, eye[1] + Math.sin(e2) * R * 0.95, eye[2] + Math.sin(az) * ce * R * 0.95,
                            0.6, az, 0.6, sz, sz, sz, j < 2 ? WHITE_RGB : rgb(storm ? '#ffd86a' : '#bfe8ff'),
                            (1 - j / 9) * Math.sin(Math.min(1, q0 * 1.1) * Math.PI), 0, 0, 1, null);
            }
          }
        }
      };
    });

    /* The galaxy under the course, wheeling round the hole at its middle:
       four arms of dust and stars wound out of the bright ring, everything
       at the same slow turn but the ring, which races.  Out of the hole
       stands the needle of light the Pole Star sits on. */
    Rigs.register('cn_galaxy', function (spec) {
      var R = spec.r || 460, puffs = [], specks = [], i, k;
      var tints = ['gold', 'pink', 'violet', 'blue', 'teal', 'violet', 'blue', 'teal'];
      for (var arm = 0; arm < 4; arm++) {
        var major = arm % 2 === 0;
        for (i = 0; i < (major ? 19 : 14); i++) {
          var f = i / 19, rr = 52 + (R - 60) * Math.pow(f, 1.12), a = arm / 4 * TAU + f * 5.0;
          var sz = (62 + rr * 0.42) * (major ? 1 : 0.74);
          puffs.push([Math.cos(a) * rr + (hash(i * 3 + arm) - 0.5) * 26, (hash(i * 7 + arm) - 0.5) * 16, Math.sin(a) * rr + (hash(i * 5 + arm) - 0.5) * 26,
                      sz * 1.25, sz, -a, 'cn_puff_' + tints[Math.min(7, Math.floor(f * 6.4) + (arm % 3 === 0 ? 1 : 0))]]);
          for (k = 0; k < 4; k++) {
            var ra = a + (hash(i * 11 + k * 3 + arm) - 0.5) * 0.5, r2 = rr + (hash(i * 13 + k * 7 + arm) - 0.5) * 50;
            specks.push([Math.cos(ra) * r2, (hash(i + k * 17) - 0.3) * 22, Math.sin(ra) * r2, 0.9 + hash(k * 9 + i) * 1.8, rgb(k % 3 ? '#ffffff' : (k % 2 ? '#ffd8a8' : '#a8d8ff'))]);
          }
        }
      }
      return {
        radius: R + 2000,
        draw: function (pen, t) {
          var o = spec.p, yaw = t * 0.022, c = Math.cos(yaw), s = Math.sin(yaw), p, x, z;
          for (i = 0; i < puffs.length; i++) {
            p = puffs[i]; x = p[0] * c + p[2] * s; z = -p[0] * s + p[2] * c;
            if (unseen(pen, [o[0] + x, o[1] + p[1], o[2] + z], p[3] * 0.72)) continue;
            pen.r.pushRaw('box', o[0] + x, o[1] + p[1], o[2] + z, -HALF, yaw + p[5], 0, p[3], p[4], 0.05, WHITE_RGB, -1, 0, 0, 1, slot(p[6]));
          }
          for (i = 0; i < specks.length; i++) {
            p = specks[i]; x = p[0] * c + p[2] * s; z = -p[0] * s + p[2] * c;
            if (unseen(pen, [o[0] + x, o[1] + p[1], o[2] + z], 3)) continue;
            var tw = 0.6 + 0.4 * Math.sin(t * 1.7 + i);
            pen.r.pushRaw('box', o[0] + x, o[1] + p[1] + 4, o[2] + z, 0.8, i, 0.6, p[3] * tw, p[3] * tw, p[3] * tw, p[4], 1, 0, 0, 1, null);
          }
          // the hole, the ring round it, dust pouring in
          var f = frame(o, t * 0.5, 1);
          for (i = 0; i < 3; i++) {
            pen.r.pushRaw('box', o[0], o[1] + 5 + i * 1.5, o[2], -HALF, t * 0.5 + i * 1.1, 0, 150 - i * 24, 150 - i * 24, 0.05, WHITE_RGB, -1, 0, 0, 1,
                          slot(i === 1 ? 'cn_puff_pink' : 'cn_puff_gold'));
          }
          pen.part(f, 'sph', [0, 8, 0], [44, 44, 44], '#04020c');
          for (i = 0; i < 26; i++) {
            var ph = (t * 0.16 + hash(i * 3.7)) % 1, ra2 = i * 2.4 + ph * 5.5, rd = 92 - ph * 68, sz2 = 2.6 * (1 - ph * 0.5);
            pen.part(f, 'box', [Math.cos(ra2) * rd, 7 + ph * 2, Math.sin(ra2) * rd], [sz2 * 3.4, sz2 * 0.5, sz2], i % 3 ? '#ffd8a0' : '#ff9ad8',
                     { m: 'neon', ry: -ra2 - HALF, a: 0.9 * Math.sin(ph * Math.PI) });
          }
          for (i = 0; i < 34; i++) {
            var ar = i / 34 * TAU;
            pen.part(f, 'box', [Math.cos(ar) * 25, 8, Math.sin(ar) * 25], [1.8, 1.4, 5.4], i % 2 ? '#fff4d8' : '#ffcf7a', { m: 'neon', ry: -ar });
          }
        }
      };
    });

    /* The needle of light: a thread of white in a sheath of blue, sparks
       climbing it, all the way up to the Star. */
    Rigs.register('cn_needle', function (spec) {
      var top = spec.top || 120, h = top - spec.p[1];
      return {
        radius: h + 400,
        at: [spec.p[0], (top + spec.p[1]) / 2, spec.p[2]],
        draw: function (pen, t) {
          var f = frame(spec.p, t * 0.4, 1), br = 1 + 0.12 * Math.sin(t * 2.2);
          pen.part(f, 'cyl', [0, h / 2, 0], [0.9 * br, h, 0.9 * br], '#ffffff', { m: 'neon' });
          pen.part(f, 'cyl', [0, h / 2, 0], [2.6 * br, h, 2.6 * br], '#9ad8ff', { m: 'neon', a: 0.3 });
          pen.part(f, 'cyl', [0, h / 2, 0], [6.4 * br, h, 6.4 * br], '#5a8aff', { m: 'neon', a: 0.1 });
          for (var i = 0; i < 46; i++) {
            var u = (t * (0.05 + hash(i) * 0.05) + hash(i * 3.3)) % 1, a = u * 26 + i * 2.4, r = 2.4 + hash(i * 7) * 3.4;
            pen.part(f, 'box', [Math.cos(a) * r, u * h, Math.sin(a) * r], [0.5, 1.4, 0.5], i % 3 ? '#e8f4ff' : GOLD, { m: 'neon', a: Math.sin(u * Math.PI) });
          }
          // a ring of light goes up it now and then
          for (var k = 0; k < 3; k++) {
            var v = (t * 0.09 + k / 3) % 1, w = 9 + Math.sin(v * Math.PI) * 5;
            pen.part(f, 'torus', [0, v * h, 0], [w, 1.4, w], ICE, { m: 'neon', a: 0.55 * Math.sin(v * Math.PI) });
          }
        }
      };
    });

    // ========================================================= who is up there
    /* A four-legged figure, side on (x the way it walks, y up), as points and
       lines, its legs at ``u`` of their stride. */
    var walker = function (o, u) {
      var pts = [], lines = [], L = o.L, H = o.H;
      var put = function (x, y) { pts.push([x, y]); return pts.length - 1; };
      var chain = function (from, steps) {
        steps.forEach(function (q) { var at = put(pts[from][0] + q[0], pts[from][1] + q[1]); lines.push([from, at]); from = at; });
        return from;
      };
      var bob = Math.abs(Math.sin(u)) * 0.05 * H, hip = put(-L / 2, bob), sh = put(L / 2, (o.rise || 0) + bob);
      lines.push([hip, sh]);
      var nod = Math.sin(u) * 0.06;
      var neck = chain(sh, [[o.neck[0], o.neck[1] + nod]]), head = chain(neck, [[o.head[0], o.head[1] + nod]]);
      (o.horns || []).forEach(function (h) { chain(neck, h); });
      chain(hip, o.tail.map(function (q, i) { return [q[0], q[1] + Math.sin(u * 0.5 + i) * 0.12]; }));
      if (o.mane) {
        var first = null, last = null;
        for (var k = 0; k < o.mane; k++) {
          var a = k / o.mane * TAU + 0.3, at = put(pts[neck][0] + Math.cos(a) * 0.62, pts[neck][1] + Math.sin(a) * 0.62);
          if (last !== null) lines.push([last, at]); else first = at;
          last = at;
        }
        lines.push([last, first]);
      }
      if (o.wing) {
        var flap = Math.sin(u * 0.7) * 0.5 + 0.5, root = put(L * 0.12, bob + 0.05);
        var w = chain(root, [[-0.35, 0.7 + flap * 0.5], [-0.9, 0.3 + flap * 0.4]]);
        chain(root, [[-0.9, 0.35 + flap * 0.3]]);
        lines.push([w, pts.length - 1]);
      }
      [[hip, 0], [hip, Math.PI], [sh, 0.6], [sh, Math.PI + 0.6]].forEach(function (leg) {
        var s = Math.sin(u + leg[1]) * 0.5, lift = Math.max(0, Math.cos(u + leg[1])) * 0.5;
        chain(leg[0], [[Math.sin(s) * H * 0.5, -Math.cos(s) * H * 0.5], [Math.sin(s - lift) * H * 0.5, -Math.cos(s - lift) * H * 0.5]]);
      });
      return { pts: pts, lines: lines, head: head };
    };
    var still = function (pts, lines) { return { pts: pts, lines: lines }; };
    /* The figures: what each is at ``t`` (its own clock). */
    var FIGURES = [
      function lion(t) { return walker({ L: 2.4, H: 1.5, neck: [0.6, 0.45], head: [0.5, -0.05], mane: 6, tail: [[-0.6, 0.2], [-0.4, 0.5], [0.1, 0.3]] }, t * 2.2); },
      function pegasus(t) { return walker({ L: 2.2, H: 1.8, neck: [0.55, 0.9], head: [0.55, -0.3], wing: true, tail: [[-0.5, -0.1], [-0.3, -0.6]] }, t * 3.4); },
      function bull(t) { return walker({ L: 2.5, H: 1.4, neck: [0.6, 0.1], head: [0.45, -0.4], horns: [[[0.2, 0.5], [0.45, 0.25]], [[-0.15, 0.5], [0.3, 0.4]]], tail: [[-0.35, -0.2], [-0.1, -0.7]] }, t * 1.9); },
      function person(t) {
        // the shape of whoever is looking: blocks for a head, a body, arms and legs -- and it waves back
        var w = -0.5 + Math.sin(t * 5) * 0.4;
        return still([[-0.5, 0], [0.5, 0], [0.5, 1.2], [-0.5, 1.2], [-0.32, 1.35], [0.32, 1.35], [0.32, 2.0], [-0.32, 2.0],
                      [-1.0, 1.2], [-1.0, 0.0], [1.0 , 1.2], [1.0 + Math.sin(w) * 1.2, 1.2 + Math.cos(w) * 1.2],
                      [-0.5, -1.2], [-0.02, -1.2], [0.02, -1.2], [0.5, -1.2], [0, 0]],
                     [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [3, 8], [8, 9], [2, 10], [10, 11],
                      [0, 12], [12, 13], [13, 16], [16, 14], [14, 15], [15, 1]]);
      },
      function ram(t) { return walker({ L: 2.0, H: 1.3, neck: [0.5, 0.5], head: [0.45, -0.25], horns: [[[-0.1, 0.45], [-0.45, 0.0], [-0.1, -0.4], [0.3, 0.05]]], tail: [[-0.3, 0.1]] }, t * 2.6); },
      function teapot(t) {
        var tip = Math.sin(t * 0.8) > 0.4 ? 0.3 : 0, c = Math.cos(tip), s = Math.sin(tip);
        var q = [[-0.9, -0.8], [0.9, -0.8], [1.2, 0.2], [0.6, 0.9], [-0.6, 0.9], [-1.2, 0.2], [0, 1.3], [1.7, 0.1], [2.2, 0.9], [-1.8, 0.6], [-1.8, -0.2]]
          .map(function (p) { return [p[0] * c + p[1] * s, -p[0] * s + p[1] * c]; });
        var L = [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 0], [4, 6], [6, 3], [2, 7], [7, 8], [8, 2], [5, 9], [9, 10], [10, 0]];
        if (tip) {
          for (var i = 0; i < 3; i++) { q.push([q[8][0] + 0.12 * i + 0.1, q[8][1] - 0.4 - 0.7 * ((t * 1.5 + i / 3) % 1) - i * 0.6]); }
        }
        return still(q, L);
      },
      function stag(t) { return walker({ L: 2.0, H: 1.8, neck: [0.4, 0.85], head: [0.5, -0.1], horns: [[[-0.1, 0.5], [-0.35, 0.4]], [[0.15, 0.5], [0.35, 0.35]], [[0.1, 0.9]]], tail: [[-0.25, 0.15]] }, t * 3.0); },
      function scorpion(t) {
        var s = Math.sin(t * 1.4) * 0.15, c = Math.sin(t * 2.3) * 0.12;
        return still([[0, 0], [-0.7, 0.05], [-1.4, 0.3], [-1.9, 0.9 + s], [-1.7, 1.6 + s], [-1.1, 2.0 + s], [-0.5, 1.8 + s], [0.7, 0], [1.3, 0.5], [2.0, 0.6 + c], [2.0, 0.2 - c], [1.3, -0.5], [2.0, -0.3 + c], [2.0, -0.8 - c],
                      [-0.3, -0.8], [0.3, -0.8], [0.8, -0.7]],
                     [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [0, 7], [7, 8], [8, 9], [8, 10], [7, 11], [11, 12], [11, 13], [1, 14], [0, 15], [7, 16]]);
      },
      function fishes(t) {
        var a = Math.sin(t * 2) * 0.16, b = Math.sin(t * 2 + 1.7) * 0.16;
        return still([[2.2, 0.8], [1.6, 1.15], [1.0, 0.8 + a], [1.6, 0.45], [0.5, 1.1 + a * 2], [0.5, 0.5 + a * 2], [0.2, 0.1], [-0.6, -0.4], [-1.2, -1.0 + b * 2], [-1.2, -0.4 + b * 2],
                      [-1.8, -0.7 + b], [-2.4, -0.4], [-3.0, -0.7], [-2.4, -1.05]],
                     [[0, 1], [1, 2], [2, 3], [3, 0], [2, 4], [4, 5], [5, 2], [5, 6], [6, 7], [7, 9], [8, 9], [8, 10], [9, 10], [10, 11], [11, 12], [12, 13], [13, 10]]);
      },
      function hound(t) { return walker({ L: 1.5, H: 1.0, neck: [0.35, 0.45], head: [0.45, 0], horns: [[[-0.15, 0.3]]], tail: [[-0.4, 0.5]] }, t * 5.0); }
    ];
    var FIGURE_COLOURS = [GOLD, ICE, '#ffb0d8', WHITE, GOLD, '#b0ffe8', ICE, '#ffb8a0', '#a8c8ff', GOLD];

    /* Constellations: each draws itself, line by line, goes for a walk along
       the horizon and goes out again, star by star; then another somewhere
       else.  Two of them are in no book. */
    Rigs.register('cn_zodiac', function (spec) {
      var R = spec.r || 330, LIFE = 64;
      return {
        radius: R + 600,
        draw: function (pen, t) {
          for (var k = 0; k < FIGURES.length; k++) {
            var at = t / LIFE + k * 0.61803, n = Math.floor(at), u = (at - n) * LIFE;
            var dir = hash(n * 1.7 + k) > 0.5 ? 1 : -1, stroll = k === 3 || k === 5 ? 0.0 : 3.2 / R;
            var A = (k + 0.35 * hash(n * 3.1 + k)) / FIGURES.length * TAU + dir * stroll * u, y = 40 + hash(n * 5.3 + k) * 120, S = 22 + hash(k * 2.3) * 13;
            var ca = Math.cos(A), sa = Math.sin(A), o = [spec.p[0] + ca * R, spec.p[1] + y, spec.p[2] + sa * R];
            if (unseen(pen, [o[0], o[1] + S * 0.4, o[2]], S * 3.6)) continue;
            var tx = -sa * dir, tz = ca * dir, g = FIGURES[k](t), colour = FIGURE_COLOURS[k];
            var seen = u < 7 ? u / 6 : (u > LIFE - 6 ? (LIFE - u) / 5 : 1);
            var P = function (q) { return [o[0] + tx * q[0] * S, o[1] + q[1] * S, o[2] + tz * q[0] * S]; };
            var total = g.lines.length, shown = seen * total, i;
            for (i = 0; i < total; i++) {
              var part = clamp(shown - i, 0, 1);
              if (part <= 0) break;
              var a = P(g.pts[g.lines[i][0]]), b = P(g.pts[g.lines[i][1]]);
              pen.rod(a, [a[0] + (b[0] - a[0]) * part, a[1] + (b[1] - a[1]) * part, a[2] + (b[2] - a[2]) * part], 0.62, colour, { m: 'neon', a: 0.62 }, 'box');
            }
            for (i = 0; i < g.pts.length; i++) {
              var on = clamp(seen * g.pts.length * 1.15 - i, 0, 1);
              if (on > 0) twinkle(pen, P(g.pts[i]), (i % 3 ? 5.0 : 7.4) * on, WHITE, 0.6 + 0.4 * Math.sin(t * 2.3 + i * 1.9 + k));
            }
          }
        }
      };
    });

    /* And one for whoever is looking: a runner, up ahead of them over the next
       checkpoint, going their way.  It is given another star at each they
       reach; the eighth, the one it holds up, is the Pole Star. */
    Rigs.register('cn_runner', function (spec, ctx) {
      var have = 0, since = -99, now = 0, yaw = null, el = 0.4, side = 1, marks = spec.marks || [];
      return {
        radius: 4000,
        event: function (kind, msg) {
          if (kind === 'go') { have = 0; since = -99; return; }
          if (kind !== 'cp' || !msg || !ctx || !ctx.myId || msg.id !== ctx.myId()) return;
          have = msg.finish ? 8 : Math.min(7, msg.i || 1); since = now;
          if (ctx.sound2d) ctx.sound2d('cn_star' + Math.min(6, have - 1), 0.5);
        },
        draw: function (pen, t) {
          var eye = pen.eye, dt = clamp(t - now, 0, 0.2);
          now = t;
          if (!eye || !marks.length) return;
          var to = marks[Math.min(have, marks.length - 1)], dx = to[0] - eye[0], dz = to[2] - eye[2], d = Math.hypot(dx, dz);
          if (d > 16 || yaw === null) {
            var want = Math.atan2(dx, dz), up = clamp(Math.atan2(to[1] - eye[1], d) + 0.3, 0.3, 0.8);
            yaw = yaw === null ? want : Rigs.approachAngle(yaw, want, 1.1, dt);
            el = Rigs.approach(el, up, 1.1, dt);
            var then = marks[Math.min(have + 1, marks.length - 1)], turn = -(then[0] - to[0]) * Math.cos(yaw) + (then[2] - to[2]) * Math.sin(yaw);
            side = Rigs.approach(side, turn < -4 ? -1 : 1, 2.2, dt);
          }
          var R = farOf(pen) * 0.55, S = R * 0.034, ce = Math.cos(el), se = Math.sin(el), sy = Math.sin(yaw), cy = Math.cos(yaw);
          if (behind(pen, sy * ce, se, cy * ce, 0.16)) return;
          var P = function (q) {
            return [eye[0] + sy * ce * R - cy * q[0] * S * side - sy * se * q[1] * S, eye[1] + se * R + ce * q[1] * S, eye[2] + cy * ce * R + sy * q[0] * S * side - cy * se * q[1] * S];
          };
          // the run: a stride, the free arm against the legs, the other holding up what it has come for
          var u = t * (have >= 8 ? 9 : 6.4), bob = Math.abs(Math.cos(u)) * 0.16, hip = [0, bob], neck = [0.42, 1.3 + bob], head = [0.6, 2.05 + bob];
          var leg = function (a) { var th = Math.sin(a) * 0.95, bend = th - 0.35 - 0.9 * Math.max(0, Math.cos(a)), knee = [hip[0] + Math.sin(th) * 0.95, hip[1] - Math.cos(th) * 0.95]; return [hip, knee, [knee[0] + Math.sin(bend) * 0.95, knee[1] - Math.cos(bend) * 0.95]]; };
          var sw = Math.sin(u) * 0.9, el1 = [neck[0] + Math.sin(sw) * 0.62, neck[1] - Math.cos(sw) * 0.62], el2 = [neck[0] + 0.62, neck[1] + 0.05], hand = [el2[0] + 0.24, el2[1] + 0.68];
          var limbs = [[head], [neck, head], [hip, neck], [neck, el1, [el1[0] + Math.sin(sw + 1.1) * 0.56, el1[1] - Math.cos(sw + 1.1) * 0.56]], leg(u), leg(u + Math.PI), [neck, el2, hand], [hand, [hand[0] + 0.12, hand[1] + 0.95]]];
          var age = t - since, colour = have >= 8 ? GOLD : '#cfe4ff', w = R * 0.0021;
          limbs.forEach(function (way, i) {
            var end = P(way[way.length - 1]), got = i < have, fresh = i === have - 1 && age < 2.4;
            if (!got) { pen.r.pushRaw('sph', end[0], end[1], end[2], 0, 0, 0, w * 1.7, w * 1.7, w * 1.7, rgb('#9ab0f0'), 0.5, 0, 0, 1, null); pen.count++; return; }
            for (var j = 1; j < way.length; j++) {
              var k = fresh ? clamp(age * 2 - j + 1, 0, 1) : 1, a = P(way[j - 1]), b = P(way[j]);
              if (k > 0.02) pen.rod(a, [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k], w, colour, { m: 'neon', a: 0.7 }, 'box');
            }
            var pop = fresh ? 1 + 2.4 * Math.exp(-age * 2.2) * (0.6 + 0.4 * Math.sin(t * 14)) : 1;
            twinkle(pen, end, R * (i === 7 ? 0.046 : 0.021) * pop, i === 7 || fresh ? GOLD : WHITE, 0.75 + 0.25 * Math.sin(t * 2.6 + i * 1.7));
          });
          // what it leaves behind it
          for (var k2 = 0; k2 < (have >= 8 ? 14 : 6); k2++) { var v = (t * 0.5 + k2 / (have >= 8 ? 14 : 6)) % 1, q = P([-0.5 - v * 3.4, 0.5 + Math.sin(k2 * 2.4) * 0.9 - v * 0.3]), z = w * 1.5 * (1 - v); if (have) { pen.r.pushRaw('box', q[0], q[1], q[2], t, k2, 0, z, z, z, rgb(k2 % 2 ? GOLD : WHITE), 1 - v, 0, 2, 0, null); pen.count++; } }
        }
      };
    });

    /* The northern lights, two curtains of them one behind the other, hung
       along ``way_path`` and always stirring. */
    Rigs.register('cn_aurora', function (spec) {
      var way = spec.way_path, cum = [0], i;
      for (i = 1; i < way.length; i++) cum.push(cum[i - 1] + Math.hypot(way[i][0] - way[i - 1][0], way[i][2] - way[i - 1][2]));
      var whole = cum[cum.length - 1], folds = [];
      [[0, 27, 74, 30], [1, 23, 96, 44]].forEach(function (c, row) {
        for (var k = 0; k < c[1]; k++) {
          var s = k / (c[1] - 1) * whole, j = 1;
          while (j < way.length - 1 && cum[j] < s) j++;
          var f = (s - cum[j - 1]) / (cum[j] - cum[j - 1]), a = way[j - 1], b = way[j], ux = (b[0] - a[0]) / (cum[j] - cum[j - 1]), uz = (b[2] - a[2]) / (cum[j] - cum[j - 1]);
          // (out from the course: to the left of the way it runs)
          folds.push([a[0] + (b[0] - a[0]) * f - uz * row * 46, a[1] + (b[1] - a[1]) * f + row * 16, a[2] + (b[2] - a[2]) * f + ux * row * 46, ux, uz, whole / (c[1] - 1) * 2, c[2], c[0], k + row * 50]);
        }
      });
      return {
        radius: 4000,
        draw: function (pen, t) {
          for (var i = 0; i < folds.length; i++) {
            var q = folds[i], k = q[8], sway = Math.sin(k * 0.55 + t * 0.31) * 7 + Math.sin(k * 0.21 - t * 0.17) * 13, tall = q[6] * (1 + 0.3 * Math.sin(k * 0.8 + t * 0.7) * Math.sin(k * 0.13 + t * 0.23));
            var p = [q[0] - q[4] * sway, q[1] + tall / 2 + Math.sin(k * 0.4 + t * 0.2) * 5, q[2] + q[3] * sway];
            if (unseen(pen, p, tall)) continue;
            pen.r.pushRaw('box', p[0], p[1], p[2], 0, Math.atan2(q[4], -q[3]) + Math.cos(k * 0.55 + t * 0.31) * 0.22, 0, q[5] * 1.06, tall, 0.05, WHITE_RGB, -1, 0, 0, 1, slot('cn_aurora_' + q[7]));
            pen.count++;
          }
        }
      };
    });

    /* The Water-carrier has sat down for a minute, and nodded off with the jar
       still running.  What runs out of it is stars, and they fall all the way
       to the galaxy.  (Now and then they wake with a start, and look at it.) */
    Rigs.register('cn_carrier', function (spec) {
      var S = spec.s || 10, o = spec.p;
      return {
        radius: 400,
        at: [o[0], o[1] - 90, o[2]],
        draw: function (pen, t) {
          var u = (t % 23) / 23, doze = smooth(u / 0.66) * (1 - smooth((u - 0.7) / 0.03)), start = u > 0.7 && u < 0.86 ? Math.sin((u - 0.7) / 0.16 * Math.PI) : 0;
          var br = Math.sin(t * 0.9) * 0.05, P = function (q) { return [o[0] + q[0] * S, o[1] + q[1] * S, o[2] + (q[2] || 0) * S]; }, i;
          var neck = [-0.25 - doze * 0.25, 2.2 - doze * 0.16 + br], head = [neck[0] - 0.12 - doze * 0.34 - start * 0.15, neck[1] + 0.78 - doze * 0.3], ring = [];
          for (i = 0; i < 6; i++) { var a = i / 6 * TAU + doze * 0.5; ring.push([head[0] + Math.cos(a) * 0.5, head[1] + Math.sin(a) * 0.54]); }
          var hand = [head[0] - 0.1, head[1] - 0.6], lap = [-2.05, 1.35 + start * 0.3];
          var ways = [[[0, 0], neck], [[0, 0], [-1.5, 0.36, 0.25], [-1.62, -1.5, 0.25]], [[0, 0], [-1.25, 0.12, -0.3], [-1.0, -1.62, -0.3]],
                      [neck, [-0.95 - doze * 0.1, 1.2, 0.35], hand], [neck, [-1.15, 1.45, -0.35], lap], [neck, [0.5, 1.5], [0.42, 0.2], [0, 0]], ring.concat([ring[0]])];
          ways.forEach(function (w, n) {
            for (var j = 1; j < w.length; j++) pen.rod(P(w[j - 1]), P(w[j]), 0.5, n === 5 ? '#9ad8ff' : GOLD, { m: 'neon', a: n === 5 ? 0.5 : 0.85 }, 'box');
            w.forEach(function (q, j) { if (n !== 6 || j < 6) twinkle(pen, P(q), (n === 6 ? 3.0 : 4.6), n === 5 ? ICE : WHITE, 0.6 + 0.4 * Math.sin(t * 2.1 + j * 1.9 + n)); });
          });
          // the stars it all rests on
          [[0.1, -0.35, 24], [-2.9, 0.0, 20]].forEach(function (q, n) { pen.part(frame(P(q), 0, 1), 'star', [0, 0, 0], [q[2], q[2], 2.2], n ? '#ffe9a8' : GOLD, { rx: -HALF, rz: 0.2 + n, m: 'neon' }); });
          // the jar, over on its side: rings of gold and blue, two handles
          var tip = 1.96 + doze * 0.14 - start * 0.24, c = P([-2.9, 0.98]), j0 = child(frame(c, 0, 1), [0, 0, 0], 0, 0, tip);
          lit(pen, 0.45, function () {
            [[-8.2, 5.6, 1.6, '#8a6424'], [-6.4, 9.6, 2.4, '#ffcf5a'], [-3.6, 12.6, 3.4, '#3a5ae8'], [-0.4, 13.2, 3.2, '#ffcf5a'], [2.6, 11.4, 3.0, '#3a5ae8'], [5.2, 8.0, 2.4, '#ffcf5a'], [7.4, 5.6, 2.2, '#c8963a'], [9.0, 8.2, 1.2, '#ffcf5a']].forEach(function (r) {
              pen.part(j0, 'cyl', [0, r[0], 0], [r[1], r[2], r[1]], r[3], r[3] === '#3a5ae8' ? { dec: 'cn_skin', dw: 1 } : { m: 'metal' });
            });
            [-1, 1].forEach(function (s) { pen.part(j0, 'box', [0, 6.6, s * 5.2], [1.1, 1.1, 4.4], '#c8963a', { m: 'metal' }); pen.part(j0, 'box', [0, 3.9, s * 7.0], [1.1, 6.0, 1.1], '#c8963a', { m: 'metal' }); });
          });
          // the river: down along its own fall, wider as it goes
          var m = point(j0, [0, 10, 0]), LONG = 6.9, more = 1 + doze * 0.3 - start * 0.45;
          var at = function (s) { return [m[0] - 5.6 * s + Math.sin(s * 1.5 - t * 1.1) * 0.55 * s, m[1] - 3.2 * s - 6 * s * s, m[2] + Math.cos(s * 1.2 - t * 0.9) * 0.5 * s]; }, last = at(0);
          for (i = 1; i <= 15; i++) {
            var s1 = LONG * Math.pow(i / 15, 0.72), next = at(s1), wide = (3.0 + s1 * 1.25) * more;
            if (!unseen(pen, next, 40)) {
              pen.rod(last, next, wide, i % 2 ? '#6ac8ff' : '#7ab4ff', { m: 'neon', a: 0.24 }, 'box');
              pen.rod(last, next, wide * 0.42, '#e8f6ff', { m: 'neon', a: 0.4 }, 'box');
            }
            last = next;
          }
          for (i = 0; i < 46; i++) {
            var v = (t * (0.075 + hash(i) * 0.03) + hash(i * 3.7)) % 1, s2 = LONG * Math.pow(v, 0.62), q = at(s2), r0 = (1.2 + s2 * 0.75) * more;
            q[0] += (hash(i * 5.1) - 0.5) * 2 * r0; q[2] += (hash(i * 7.9) - 0.5) * 2 * r0;
            if (unseen(pen, q, 3)) continue;
            if (i % 4 === 0) { twinkle(pen, q, 3.4 + hash(i) * 2.6, i % 8 ? WHITE : GOLD, 0.6 + 0.4 * Math.sin(t * 5 + i)); continue; }
            var z = 0.8 + hash(i * 2.2) * 1.3;
            pen.r.pushRaw('box', q[0], q[1], q[2], t * 2 + i, i, 0, z, z * 1.8, z, rgb(i % 3 ? '#dff4ff' : (i % 2 ? TEAL : GOLD)), 1, 0, 2, 0, null); pen.count++;
          }
          glow(pen, last, 120, 'cn_puff_teal'); glow(pen, [last[0], last[1] + 8, last[2]], 70 + Math.sin(t * 2) * 6, 'cn_puff_blue'); glow(pen, m, 22, 'cn_puff_blue');
        }
      };
    });

    /* Everything else that is out: three planets in procession, a comet going
       round on its long way, and a satellite nobody has come back for. */
    Rigs.register('cn_wanderers', function (spec) {
      return shining(0.4, {
        radius: 4000,
        draw: function (pen, t) {
          var o = spec.p;
          [[640, 0.3, 90, 74, '#ff9a6a', 0.011, 1], [700, 2.6, 190, 46, '#6ad0ff', 0.016, 0], [600, 4.4, 30, 30, '#c88aff', 0.024, 0]].forEach(function (q, k) {
            var a = q[1] + t * q[5] * 0.4, p = [o[0] + Math.cos(a) * q[0], q[2], o[2] + Math.sin(a) * q[0]], f = frame(p, t * 0.05, 1);
            wrapped(pen, f, 'sph', [0, 0, 0], [q[3], q[3], q[3]], q[4], 'cn_bands');
            glow(pen, p, q[3] * 1.9, k === 1 ? 'cn_puff_blue' : (k === 2 ? 'cn_puff_violet' : 'cn_puff_gold'));
            if (q[6]) pen.part(child(f, [0, 0, 0], 0.4, 0, 0.3), 'ring', [0, 0, 0], [q[3] * 2.2, 1.2, q[3] * 2.2], '#ffe0b0', { a: 0.6 });
            pen.part(frame(p, t * (0.5 + k * 0.2), 1), 'sph', [q[3] * 0.95, 4, 0], [q[3] * 0.16, q[3] * 0.16, q[3] * 0.16], '#e8e4f4');
          });
          // the comet: round once a minute, its tail always away from the needle
          var w = t * TAU / 74, c = [o[0] + Math.cos(w) * 270, 96 + Math.sin(w * 2 + 0.6) * 50, o[2] + Math.sin(w) * 210];
          var dx = c[0] - o[0], dz = c[2] - o[2], d = Math.hypot(dx, dz), g = frame(c, Math.atan2(dx, dz), 1);
          pen.part(g, 'box', [0, 0, 0], [6, 6, 6], ICE, { m: 'neon', rx: t, ry: t * 0.7 });
          glow(pen, c, 44, 'cn_puff_blue');
          for (var i = 0; i < 34; i++) {
            var u = (hash(i * 1.3) + t * 0.5) % 1, s = 3.6 * (1 - u) + 0.5;
            pen.part(g, 'box', [(hash(i) - 0.5) * u * 30, (hash(i * 7) - 0.5) * u * 18 - u * 6, 5 + u * 88], [s * 0.6, s * 0.6, s * 3], i % 3 ? '#9ad8ff' : WHITE, { m: 'neon', a: 0.75 * (1 - u) });
          }
          // the satellite
          var v = t * TAU / 130 + 2, q2 = [o[0] + Math.cos(v) * 215, 118 + Math.sin(v * 3) * 12, o[2] + Math.sin(v) * 190], h = child(frame(q2, -v, 1), [0, 0, 0], Math.sin(t * 0.3) * 0.3, 0, 0.35);
          pen.part(h, 'box', [0, 0, 0], [5, 6, 5], '#e8e0c8', { m: 'metal' });
          [-1, 1].forEach(function (e) {
            pen.part(h, 'box', [e * 4.4, 0, 0], [4, 0.4, 0.4], '#8a8e9a');
            for (var k = 0; k < 3; k++) pen.part(h, 'box', [e * (8.4 + k * 4.4), 0, 0], [4.0, 7, 0.4], k % 2 ? '#2a4ab8' : '#3a62d8', { m: 'metal' });
          });
          pen.part(h, 'cone', [0, 4.6, 0], [5, 2.4, 5], WHITE, { rx: Math.PI });
          pen.part(h, 'box', [0, 6.6, 0], [0.3, 3, 0.3], '#8a8e9a');
          pen.part(h, 'box', [0, 8.2, 0], [0.8, 0.8, 0.8], '#ff3a3a', { m: t % 1.6 < 0.2 ? 'neon' : undefined });
          pen.part(h, 'box', [0, -0.4, 2.7], [4.4, 2.6, 0.2], '#d8b078', { dec: 't~HAS ANYBODY SEEN EARTH?~#d8b078~#3a2a1a~1.69' });
        }
      });
    });

    /* The crescent somebody has moored over the asteroids, and the sleeper on
       it, fishing.  Something keeps taking the bait. */
    Rigs.register('cn_fisher', function (spec) {
      var S = spec.s || 34;
      return {
        radius: 90,
        draw: function (pen, t) {
          var f = child(frame([spec.p[0], spec.p[1] + Math.sin(t * 0.5) * 0.8, spec.p[2]], spec.yaw, 1), [0, 0, 0], 0, 0, 0.35 + Math.sin(t * 0.37) * 0.03);
          pen.part(f, 'crescent', [0, 0, 0], [S * 0.62, S, 5], '#ffe9a8', { m: 'neon' });
          pen.part(f, 'crescent', [0.35, 0, 0], [S * 0.6, S * 0.96, 5.6], '#fff4cc', { a: 0.5 });
          glow(pen, f.p, S * 2.4, 'cn_halo');
          for (var i = 0; i < 5; i++) {
            pen.part(f, 'cyl', [-S * (0.2 + 0.07 * (i % 2)), S * (0.24 - i * 0.12), 2.55], [1.8 - (i % 3) * 0.4, 0.4, 1.8 - (i % 3) * 0.4], '#e8c870', { rx: HALF });
          }
          // the sleeper, sat in the curve of it, nodding
          var nod = Math.max(0, Math.sin(t * 0.7)) * 0.5, jerk = (t % 9) < 0.5 ? Math.sin((t % 9) * TAU * 4) * 0.3 : 0;
          var seat = child(f, [-S * 0.05, -S * 0.335, 0], 0, HALF, 0);
          seat.r = Rigs.rot(0, spec.yaw + HALF, 0);
          var fr = person(pen, seat, { sit: 'chair', seat: 0.0, lean: 0.12 + nod * 0.2, nod: 0.2 + nod, ra: -1.15 + jerk, la: -1.0 + jerk, lk: 0.4, rk: 1.0 + Math.sin(t * 0.9) * 0.3, hat: Folk && Folk.HATS.nightcap, hatColour: '#5a6ae0', t: t });
          if (fr) {
            var h = fr.hand.r.p, fwd = Rigs.rot(0, spec.yaw + HALF, 0), dir = [fwd[2], 0, fwd[8]];
            var tip = [h[0] + dir[0] * 9, h[1] + 5 + jerk * 3, h[2] + dir[2] * 9], drop = spec.drop || 34, bait = [tip[0], tip[1] - drop + jerk * 4, tip[2]];
            pen.rod(h, tip, 0.22, '#8a5a34');
            pen.rod(tip, bait, 0.1, WHITE, { m: 'neon', a: 0.8 }, 'box');
            twinkle(pen, bait, 3.0, GOLD, 0.7 + 0.3 * Math.sin(t * 5));
            // a fish of light, going round it, thinking about it
            var a = t * 0.9, near_ = 5 - Math.max(0, Math.sin(t * 0.7)) * 3.4, p = [bait[0] + Math.cos(a) * near_, bait[1] + Math.sin(t * 1.7) * 0.8, bait[2] + Math.sin(a) * near_];
            var g = frame(p, -a, 1), wag = Math.sin(t * 7) * 0.4;
            hide(pen, g, [0, 0, 0], [0.9, 1.7, 3.0], '#4a7aff');
            hide(pen, g, [0, 0.1, 1.9], [0.7, 1.1, 1.0], '#6a9aff');
            pen.part(g, 'box', [0.38, 0.3, 2.1], [0.1, 0.3, 0.3], WHITE, { m: 'neon' });
            pen.part(g, 'box', [-0.38, 0.3, 2.1], [0.1, 0.3, 0.3], WHITE, { m: 'neon' });
            pen.part(child(g, [0, 0, -1.6], 0, wag, 0), 'box', [0, 0, -0.8], [0.2, 2.0, 1.5], GOLD, { m: 'neon' });
            pen.part(g, 'box', [0, 1.1, -0.1], [0.2, 0.8, 1.2], GOLD, { m: 'neon' });
          }
        }
      };
    });

    /* Somebody's washing, on a line between two rocks. */
    Rigs.register('cn_laundry', function (spec) {
      var things = ['shirt', 'sock', 'sock', 'cape', 'shirt', 'sock', 'pants'], cs = ['#e8503a', '#ffd86a', '#5ad0a0', '#8a5aff', '#4a8af0', '#ff8ab0', '#fffdf2'];
      return {
        radius: 60,
        draw: function (pen, t) {
          var a = spec.p, b = spec.to_p;
          [a, b].forEach(function (p, k) {
            var f = frame([p[0], p[1], p[2]], 0.4 + k, 1);
            pen.part(f, 'box', [0, -4.4, 0], [7 - k, 4, 6], '#5a5488');
            pen.part(f, 'box', [0.8, -7.2, 0.4], [4.6, 2.6, 4], '#403a68');
            pen.part(f, 'box', [0, -1.2, 0], [0.5, 6.6, 0.5], '#8a5a34');
          });
          var P = function (u) { return [a[0] + (b[0] - a[0]) * u, a[1] + 1.6 + (b[1] - a[1]) * u - Math.sin(u * Math.PI) * 1.4, a[2] + (b[2] - a[2]) * u]; };
          for (var i = 0; i < 10; i++) pen.rod(P(i / 10), P((i + 1) / 10), 0.12, WHITE);
          var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + HALF;
          things.forEach(function (what, k) {
            var p = P((k + 0.8) / (things.length + 0.6)), sw = Math.sin(t * 1.5 + k * 1.1) * 0.35, g = child(frame(p, yaw, 1), [0, 0, 0], sw, 0, 0), c = cs[k];
            pen.part(g, 'box', [-0.5, 0, 0], [0.2, 0.6, 0.3], '#e8c890');
            pen.part(g, 'box', [0.5, 0, 0], [0.2, 0.6, 0.3], '#e8c890');
            if (what === 'shirt') {
              pen.part(g, 'box', [0, -1.6, 0], [2.2, 2.8, 0.2], c); pen.part(g, 'box', [-1.5, -0.8, 0], [1.0, 1.2, 0.2], c); pen.part(g, 'box', [1.5, -0.8, 0], [1.0, 1.2, 0.2], c);
              pen.part(g, 'star', [0, -1.4, 0.16], [1.0, 1.0, 0.1], GOLD);
            } else if (what === 'sock') {
              pen.part(g, 'box', [0, -1.1, 0], [0.8, 2.0, 0.3], c); pen.part(g, 'box', [0.4, -2.1, 0], [1.6, 0.8, 0.3], c); pen.part(g, 'box', [0, -0.5, 0.02], [0.84, 0.3, 0.32], WHITE);
            } else if (what === 'cape') {
              for (var j = 0; j < 4; j++) pen.part(child(g, [0, -0.6 - j * 1.0, 0], sw * j * 0.4, 0, 0), 'box', [0, 0, 0], [2.2 + j * 0.4, 1.06, 0.16], c, { dec: 'cn_skin', dw: 1 });
            } else {
              pen.part(g, 'box', [0, -0.7, 0], [1.9, 1.2, 0.2], c); pen.part(g, 'box', [-0.55, -1.7, 0], [0.8, 1.2, 0.2], c); pen.part(g, 'box', [0.55, -1.7, 0], [0.8, 1.2, 0.2], c);
              pen.part(g, 'star', [0.3, -0.7, 0.14], [0.6, 0.6, 0.1], '#e8503a'); pen.part(g, 'star', [-0.4, -1.5, 0.14], [0.6, 0.6, 0.1], '#e8503a');
            }
          });
        }
      };
    });

    // ======================================================== the Observatory
    /* The armillary sphere: the heavens as brass hoops, each at its own turn. */
    Rigs.register('cn_armillary', function (spec) {
      var r = spec.r || 7;
      return {
        radius: r + 10,
        draw: function (pen, t) {
          var f = frame(spec.p, 0.4, 1), hoop = function (g, q, w, c, o) { pen.part(g, 'torus', [0, 0, 0], [q * 2, w, q * 2], c, o || { m: 'metal' }); };
          hoop(child(f, [0, 0, 0], 0, 0, HALF), r, 2.4, BRASS);
          hoop(f, r * 1.02, 2.0, BRASS_D);
          var a = child(f, [0, 0, 0], 0.41, t * 0.12, 0);
          hoop(a, r * 0.9, 1.6, BRASS);
          hoop(child(a, [0, 0, 0], HALF, 0, 0), r * 0.88, 1.6, GOLD, { m: 'neon' });
          hoop(child(a, [0, 0, 0], HALF, 0, HALF), r * 0.86, 1.4, BRASS);
          var b = child(f, [0, 0, 0], 0.9, -t * 0.3, 0.3);
          hoop(b, r * 0.7, 1.2, '#e8d8a8');
          pen.part(b, 'sph', [r * 0.7, 0, 0], [1.6, 1.6, 1.6], '#fff4c8', { m: 'neon' });
          var c = child(f, [0, 0, 0], -0.5, t * 0.55, 0);
          hoop(c, r * 0.46, 1.0, BRASS);
          pen.part(c, 'sph', [0, 0, r * 0.46], [1.1, 1.1, 1.1], '#ff8a5a');
          pen.part(child(f, [0, 0, 0], 0.41, 0, 0), 'cyl', [0, 0, 0], [0.4, r * 2.5, 0.4], BRASS, { m: 'metal' });
          var w = child(f, [0, 0, 0], 0.41, t * 0.8, 0);
          pen.part(w, 'sph', [0, 0, 0], [3.2, 3.2, 3.2], '#3a8af0');
          [[1.1, 0.5, 0.6], [-0.9, -0.3, 0.9], [0.1, 0.9, -1.0]].forEach(function (q) { pen.part(w, 'box', q, [1.3, 1.1, 1.0], '#4ac87a'); });
          for (var k = 0; k < 8; k++) {
            var u = k / 8 * TAU + t * 0.2;
            twinkle(pen, point(a, [Math.cos(u) * r * 0.9, 0, Math.sin(u) * r * 0.9]), 1.3, k % 2 ? GOLD : WHITE, 0.6 + 0.4 * Math.sin(t * 3 + k));
          }
          pen.part(f, 'cyl', [0, -r - 0.9, 0], [1.0, 2.4, 1.0], BRASS, { m: 'metal' });
        }
      };
    });

    /* A telescope on its three legs, nose up, at the feet of ``f``. */
    var scope = function (pen, f, up, colour) {
      for (var k = 0; k < 3; k++) {
        var a = k * TAU / 3 + 0.5;
        pen.rod(point(f, [0, 3.5, 0]), point(f, [Math.cos(a) * 1.3, 0, Math.sin(a) * 1.3]), 0.2, '#6a4326');
      }
      var g = child(f, [0, 3.8, 0], -up, 0, 0);
      pen.part(g, 'cyl', [0, 0, 0.7], [0.95, 3.0, 0.95], colour || BRASS, { rx: HALF, m: 'metal' });
      pen.part(g, 'cyl', [0, 0, 2.4], [1.25, 0.6, 1.25], BRASS_D, { rx: HALF, m: 'metal' });
      pen.part(g, 'cyl', [0, 0, -1.2], [0.6, 1.2, 0.6], BRASS_D, { rx: HALF, m: 'metal' });
      pen.part(g, 'cyl', [0, 0, 2.72], [1.0, 0.08, 1.0], ICE, { rx: HALF, m: 'neon' });
      return g;
    };

    /* The stargazers: at their telescopes, pointing things out, or sat on a
       stool with a mug of something hot. */
    Rigs.register('cn_gazers', function (spec) {
      return {
        radius: 90,
        draw: function (pen, t, ctx) {
          spec.at_path.forEach(function (p, k) {
            if (pen.away(p) > 210 || unseen(pen, p, 7)) return;
            var f = frame(p, spec.yaws[k], 1), who = near(ctx, p, 13), role = k % 3;
            if (who) {
              // somebody close by: a wave
              person(pen, frame(p, Math.atan2(who[0] - p[0], who[2] - p[2]), 1), pose(Man() && Man().wave(t + k, 1), { hat: k % 2 ? 'beret' : 'beanie', hatColour: ['#5a4ad0', '#c8506a', '#3a8a7a'][k % 3], kit: ['scarf'], t: t }));
              scope(pen, child(f, [0, 0, 2.6], 0, 0, 0), 0.6 + 0.1 * Math.sin(t * 0.2 + k), k % 2 ? BRASS : '#c8ccd8');
              return;
            }
            if (role === 0) {
              scope(pen, child(f, [0, 0, 2.6], 0, 0, 0), 0.62 + 0.1 * Math.sin(t * 0.2 + k), BRASS);
              person(pen, f, { lean: 0.5, nod: 0.25, aimL: [0.5, 1.2, 1.9], aimR: [-0.4, 1.3, 1.8], ll: -0.22, rl: 0.2, bob: -0.08, hat: 'beret', hatColour: '#5a4ad0', kit: ['scarf'], twist: Math.sin(t * 0.4 + k) * 0.05, t: t });
            } else if (role === 1) {
              scope(pen, child(f, [2.6, 0, 1.6], 0, 0.3, 0), 0.8, '#c8ccd8');
              person(pen, f, pose(Man() && Man().idle(t, k), { la: -2.3 + Math.sin(t * 0.8 + k) * 0.12, lx: 0.25, nod: -0.35, ra: -0.7, rx: 0.1, hat: 'beanie', hatColour: '#c8506a', kit: ['backpack'], t: t }));
            } else {
              pen.part(f, 'box', [0, 0.9, -0.1], [1.9, 0.3, 1.6], '#3a5ac8');
              [-0.7, 0.7].forEach(function (x) { pen.rod(point(f, [x, 0, -0.7]), point(f, [x, 0.9, 0.5]), 0.16, '#8a8e9a'); pen.rod(point(f, [x, 0, 0.6]), point(f, [x, 0.9, -0.7]), 0.16, '#8a8e9a'); });
              person(pen, f, pose({ sit: 'chair', seat: 1.05, nod: -0.25, kit: ['scarf'], hat: 'beanie', hatColour: '#3a8a7a', hold: 'mug', t: t }, Man() && Man().sip(t, k)));
              scope(pen, child(f, [-2.4, 0, 2.0], 0, -0.3, 0), 0.7, BRASS);
              for (var j = 0; j < 3; j++) { var u = (t * 0.5 + j / 3) % 1; pen.part(f, 'box', [-1.2 + Math.sin(t + j * 2) * 0.2, 2.8 + u * 1.6, 1.2], [0.24, 0.24, 0.24], WHITE, { a: 0.4 * (1 - u) }); }
            }
          });
        }
      };
    });

    /* The orrery over the hall's floor: the sun on a brass column, seven
       planets on their arms at their own heights and paces, the gears that
       drive them, and the wheel of the year painted on the turning floor. */
    Rigs.register('cn_orrery', function (spec) {
      var h = spec.h || 14, PL = [[3.4, 2.0, 0.9, '#c8b8a0', 0], [4.6, 1.2, 1.2, '#ffc87a', 0], [6.0, 0.8, 1.35, '#3a8af0', 1], [7.2, 0.6, 1.1, '#ff6a4a', 0], [8.8, 0.34, 2.4, '#e8b878', 2], [10.2, 0.24, 2.0, '#f0d890', 3], [11.2, 0.17, 1.5, '#7ad8e8', 0]];
      return {
        radius: 40,
        draw: function (pen, t, ctx) {
          var c = ctx && ctx.clocks ? ctx.clocks().hc : t, f = frame(spec.p, 0, 1);
          pen.part(frame([spec.p[0], spec.p[1] + 0.2, spec.p[2]], -0.55 * c, 1), 'disc', [0, 0, 0], [16, 16, 0.06], '#1a246e', { rx: -HALF, dec: 'cn_zodiac' });
          pen.part(f, 'cyl', [0, 3.6 + h * 0.4, 0], [0.9, h * 0.8, 0.9], BRASS, { m: 'metal' });
          [[0, 4.4, 5.2, 0.5], [2.9, 4.6, 2.6, -1.0], [-2.5, 4.3, 2.2, -1.18]].forEach(function (g, k) {
            var q = child(f, [g[0], g[1], k ? 0.9 : 0], 0, t * g[3] * 0.5, 0);
            pen.part(q, 'cog', [0, 0, 0], [g[2], g[2], 0.4], k ? '#e8c070' : BRASS_D, { rx: HALF, m: 'metal' });
          });
          var sun = 1 + 0.05 * Math.sin(t * 3);
          pen.part(f, 'sph', [0, h, 0], [3.6 * sun, 3.6 * sun, 3.6 * sun], '#ffd23a', { m: 'neon' });
          glow(pen, point(f, [0, h, 0]), 12, 'cn_puff_gold');
          for (var k = 0; k < 10; k++) pen.part(child(f, [0, h, 0], 0, 0, k / 10 * TAU + t * 0.4), 'box', [0, 2.7, 0], [0.34, 1.2, 0.34], GOLD, { m: 'neon' });
          PL.forEach(function (q, i) {
            var a = t * q[1] * 0.6 + i * 1.9, y = 5.6 + i * 1.25, g = child(f, [0, y, 0], 0, a, 0);
            pen.part(g, 'box', [0, 0, q[0] / 2], [0.22, 0.22, q[0]], BRASS, { m: 'metal' });
            pen.part(g, 'cyl', [0, 0, 0], [1.4, 0.4, 1.4], BRASS_D, { m: 'metal' });
            pen.part(g, 'box', [0, 0.7, q[0]], [0.14, 1.4, 0.14], BRASS, { m: 'metal' });
            var p = child(g, [0, 1.4 + q[2] / 2, q[0]], 0.2, t * 1.3 + i, 0);
            if (q[4] >= 2) wrapped(pen, p, 'sph', [0, 0, 0], [q[2], q[2], q[2]], q[3], 'cn_bands');
            else pen.part(p, 'sph', [0, 0, 0], [q[2], q[2], q[2]], q[3]);
            if (q[4] === 1) pen.part(child(p, [0, 0, 0], 0, t * 2, 0), 'sph', [1.4, 0.2, 0], [0.4, 0.4, 0.4], '#f0ecd8');
            if (q[4] === 3) pen.part(child(p, [0, 0, 0], 0.35, 0, 0), 'ring', [0, 0, 0], [4.6, 0.16, 4.6], '#e8d0a0');
          });
        }
      };
    });

    /* The astronomers indoors: one at the ledger, one lost in a book, one
       dusting the shelves. */
    Rigs.register('cn_scholars', function (spec) {
      return {
        radius: 50,
        draw: function (pen, t) {
          spec.at_path.forEach(function (p, k) {
            var f = frame(p, spec.yaws[k], 1);
            if (k === 0) {
              pen.part(f, 'box', [0, 0.8, -0.2], [1.8, 0.3, 1.7], '#8a5a34');
              pen.part(f, 'box', [0, 0.35, -0.2], [0.5, 0.7, 0.5], '#5e3a20');
              person(pen, f, { sit: 'chair', seat: 0.95, lean: 0.3, nod: 0.35, aimR: [-0.5 + Math.sin(t * 6) * 0.16, 0.8, 1.6 + Math.sin(t * 1.1) * 0.12], aimL: [0.7, 0.8, 1.5], hat: 'visor', hatColour: '#3a8a7a', kit: ['tie'], t: t });
            } else if (k === 1) {
              var turn = (t * 0.25) % 1;
              var fr = person(pen, f, pose(Man() && Man().idle(t, k), { aimL: [0.5, 1.2, 1.5], aimR: [-0.5, 1.2, 1.5], nod: 0.4, kit: ['lanyard'], hat: 'beret', hatColour: '#8a4ac8', t: t }));
              if (fr) {
                var b = child(fr.trunk, [0, 1.35, 1.75], -0.5, 0, 0);
                pen.part(b, 'box', [-0.62, 0, 0], [1.2, 1.5, 0.14], '#c8402a', { ry: 0.2 }); pen.part(b, 'box', [0.62, 0, 0], [1.2, 1.5, 0.14], '#c8402a', { ry: -0.2 });
                pen.part(child(b, [0, 0, -0.1], 0, -1.4 + turn * 2.8, 0), 'box', [0.55, 0, 0], [1.06, 1.3, 0.04], WHITE);
              }
            } else {
              person(pen, f, pose({ ra: -2.0 + Math.sin(t * 4) * 0.35, rx: 0.2, la: -0.2, nod: -0.2, twist: Math.sin(t * 2) * 0.1, kit: ['apron'], hat: 'headband', hold: function (pn, hand) {
                pn.part(hand, 'cyl', [0, 0.5, 0], [0.14, 1.6, 0.14], '#8a5a34');
                for (var j = 0; j < 5; j++) pn.part(hand, 'box', [(j - 2) * 0.22, 1.6, 0], [0.24, 0.9, 0.5], '#ffb0d0', { rz: (j - 2) * -0.25 });
              }, t: t }));
              for (var i = 0; i < 6; i++) { var u = (t * 0.4 + i / 6) % 1; pen.part(f, 'box', [-1 + Math.sin(i * 3 + t) * 0.8, 4.6 - u * 2.4, 1.6], [0.12, 0.12, 0.12], GOLD, { m: 'neon', a: 1 - u }); }
            }
          });
        }
      };
    });

    /* A cat, all boxes, asleep in a loaf; its tail and one ear are awake. */
    var cat = function (pen, f, t, c, d) {
      var br = 1 + Math.sin(t * 1.4) * 0.03;
      pen.part(f, 'box', [0, 0.62 * br, 0], [1.3, 1.24 * br, 2.3], c);
      pen.part(f, 'box', [0, 0.3, 1.0], [1.36, 0.6, 0.7], d);
      var h = child(f, [0, 1.05, 1.35], 0.12 + Math.sin(t * 0.31) * 0.05, Math.sin(t * 0.17) * 0.3, 0);
      pen.part(h, 'box', [0, 0.2, 0.2], [1.12, 0.94, 0.92], c);
      pen.part(h, 'box', [0, 0.04, 0.72], [0.5, 0.36, 0.2], d);
      pen.part(h, 'box', [0, 0.14, 0.84], [0.16, 0.12, 0.08], '#ff9ab0');
      [-1, 1].forEach(function (s) {
        pen.part(child(h, [s * 0.36, 0.72, 0.1], 0, 0, s < 0 && (t % 5) < 0.3 ? 0.5 : 0), 'box', [0, 0.12, 0], [0.32, 0.42, 0.18], c);
        pen.part(h, 'box', [s * 0.28, 0.28, 0.68], [0.26, 0.05, 0.05], INK);
      });
      var g = child(f, [0, 0.4, -1.1], -0.4, 0, 0);
      for (var k = 0; k < 5; k++) { g = child(g, [0, 0, -0.42], 0.22 + Math.sin(t * 1.9 + k * 0.6) * 0.16, Math.sin(t * 1.1 + k * 0.7) * 0.3, 0); pen.part(g, 'box', [0, 0, 0], [0.3, 0.3, 0.5], k > 3 ? d : c); }
    };

    /* The great telescope in the dome, tracking something slowly, somebody in
       the observer's chair at the end of it -- and what they have taken for a
       new nebula since Tuesday, asleep on the barrel. */
    Rigs.register('cn_telescope', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw + Math.sin(t * 0.07) * 0.07, 1), up = (spec.up || 0.6) + Math.sin(t * 0.11) * 0.05;
          [-1, 1].forEach(function (s) {
            pen.part(f, 'box', [s * 4.0, 2.4, 0], [1.2, 7.4, 3.4], BRASS_D, { m: 'metal' });
            pen.part(f, 'cyl', [s * 4.8, 5.2, 0], [4.2, 0.6, 4.2], BRASS, { rz: HALF, m: 'metal' });
            pen.part(child(f, [s * 5.2, 5.2, 0], up, 0, 0), 'cog', [0, 0, 0], [3.4, 3.4, 0.5], '#e8c070', { ry: HALF, m: 'metal' });
          });
          var g = child(f, [0, 5.2, 0], -up, 0, 0), tube = function (z, d, l, c, o) { o = o || { m: 'metal' }; o.rx = HALF; pen.part(g, 'cyl', [0, 0, z], [d, l, d], c, o); };
          tube(6, 5.4, 18, BRASS); tube(-4.6, 4.2, 4, BRASS_D); tube(-8.0, 2.4, 3.4, BRASS); tube(-10.6, 1.4, 2.2, BRASS_D);
          tube(16.2, 6.4, 2.8, BRASS_D); tube(17.7, 5.4, 0.2, ICE, { m: 'neon' });
          [-1, 4.4, 9.8].forEach(function (z) { tube(z, 5.9, 0.7, '#e8c070'); });
          pen.part(g, 'box', [0, 3.3, 4], [0.9, 1.0, 9], '#5a3a20');
          glow(pen, point(g, [0, 0, 18.4]), 9, 'cn_puff_blue');
          cat(pen, child(g, [0, 2.8, 12.2], 0, 0.3, 0), t, '#f0a040', '#fff0d8');
          // the observer, in a chair hung from the ring
          var e = point(g, [0, 0, -12.4]), s = frame([e[0], e[1] - 4.0, e[2]], spec.yaw, 1);
          pen.part(s, 'box', [0, 0.7, -0.3], [2.4, 0.4, 2.2], '#8a2a3a'); pen.part(s, 'box', [0, 2.2, -1.4], [2.4, 3.0, 0.4], '#8a2a3a');
          pen.rod(point(s, [-1.3, 0.7, -1.3]), [s.p[0], spec.p[1] - 0.2, s.p[2]], 0.3, BRASS);
          pen.rod(point(s, [1.3, 0.7, -1.3]), [s.p[0], spec.p[1] - 0.2, s.p[2]], 0.3, BRASS);
          person(pen, s, { sit: 'chair', seat: 0.9, lean: 0.12, nod: 0.05, aimL: [0.7, 1.9, 1.2], aimR: [-0.6, 0.9, 1.3], hat: 'nightcap' in (Folk ? Folk.HATS : {}) ? Folk.HATS.nightcap : 'beanie', hatColour: '#c8506a', kit: ['scarf'], t: t });
        }
      };
    });

    // =================================================== over the dark paths
    /* Chimes hung on a line of stars down either side of a dark path: they
       stir as it lights, and ring if you are quick. */
    Rigs.register('cn_chimes', function (spec) {
      var w = spec.w || 30, d = spec.d || 20, n = Math.max(5, Math.round(w / 5)), rung = {};
      return {
        radius: w + 8,
        draw: function (pen, t, ctx) {
          var f = frame(spec.p, 0, 1), who = ctx && ctx.players ? ctx.players() : [];
          [-1, 1].forEach(function (s) {
            var P = function (k) { return [-w / 2 + k / (n - 1) * w, 9.6 + Math.sin(k * 1.9 + s) * 1.5 + Math.sin(t * 0.6 + k) * 0.2, s * (d / 2 + 0.6 + Math.sin(k * 2.7) * 0.9)]; };
            for (var k = 0; k < n; k++) {
              var p = P(k);
              if (k) line(pen, f, P(k - 1), p, 0.14, GOLD, 0.7);
              twinkle(pen, point(f, p), k % 2 ? 1.5 : 2.2, k % 3 ? WHITE : GOLD, 0.6 + 0.4 * Math.sin(t * 2.1 + k * 1.7 + s));
              // (somebody going by sets it ringing)
              var key = k + s * 100, struck = t - (rung[key] === undefined ? -99 : rung[key]), px = spec.p[0] + p[0], pz = spec.p[2] + p[2];
              if (struck > 1.6) for (var i = 0; i < who.length; i++) {
                var q = who[i].pos;
                if (q && Math.abs(q[0] - px) < 2.4 && Math.abs(q[2] - pz) < 8 && Math.abs(q[1] - spec.p[1]) < 9) { rung[key] = t; struck = 0; if (ctx.sound) ctx.sound('cn_chime' + (k * 3 + (s > 0 ? 1 : 0)) % 7, [px, spec.p[1] + 6, pz], 0.5); break; }
              }
              var wild = Math.exp(-struck * 1.3) * Math.sin(struck * 9) * 0.5;
              var l = 2.2 + ((k * 5) % 7) * 0.5, g = child(f, p, Math.sin(t * 1.3 + k * 0.8) * 0.12 + wild * s, 0, Math.sin(t * 1.1 + k) * 0.1 + wild * 0.3);
              pen.part(g, 'box', [0, -0.8, 0], [0.06, 1.6, 0.06], WHITE);
              pen.part(g, 'cyl', [0, -1.6 - l / 2, 0], [0.44, l, 0.44], k % 2 ? '#e8c870' : '#d8e4ff', { m: 'metal' });
              pen.part(g, 'cyl', [0, -1.7 - l, 0], [0.5, 0.12, 0.5], struck < 1 ? GOLD : ICE, { m: 'neon' });
            }
          });
        }
      };
    });

    /* The lamplighter: a long pole, a flame at the end of it, and one star
       after another to see to. */
    Rigs.register('cn_lighter', function (spec) {
      return {
        radius: 24,
        draw: function (pen, t) {
          var cyc = 7, u = (t % cyc) / cyc, k = Math.floor(t / cyc) % 3, side = (k - 1) * 0.5, reach = u < 0.35 ? smooth(u / 0.35) : (u > 0.8 ? 1 - smooth((u - 0.8) / 0.2) : 1);
          var f = frame(spec.p, spec.yaw + side * 0.7, 1);
          var stars = [0, 1, 2].map(function (i) { var a = spec.yaw + (i - 1) * 0.35; return [spec.p[0] + Math.sin(a) * 4.6, spec.p[1] + 11.2 + (i % 2) * 0.9, spec.p[2] + Math.cos(a) * 4.6]; });
          stars.forEach(function (p, i) {
            var lit = i === k ? (u > 0.4 ? 1 : 0.1) : (i === (k + 2) % 3 ? 1 : 0.35 + 0.2 * Math.sin(t * 9));
            twinkle(pen, p, 1.4 + lit * 1.8, lit > 0.5 ? GOLD : '#8a90c8', 0.6 + 0.4 * Math.sin(t * 3 + i));
            if (lit > 0.5) glow(pen, p, 5, 'cn_puff_gold');
          });
          var fr = person(pen, f, { aimR: [-0.3, 2.4 + reach * 0.4, 1.3], aimL: [0.5, 1.5, 1.3], nod: -0.35 * reach, lean: -0.05, ll: -0.12, rl: 0.14, hat: 'tophat', hatColour: '#2a2a5a', band: GOLD, kit: ['scarf'], t: t });
          if (fr) {
            var h = fr.hand.r.p, to = stars[k], tip = [h[0] + (to[0] - h[0]) * (0.55 + 0.4 * reach), h[1] + (to[1] - h[1]) * (0.55 + 0.4 * reach), h[2] + (to[2] - h[2]) * (0.55 + 0.4 * reach)];
            pen.rod(fr.hand.l.p, tip, 0.18, '#8a5a34');
            pen.part(frame(tip, t * 3, 1), 'box', [0, 0.3, 0], [0.4, 0.7 + Math.sin(t * 20) * 0.15, 0.4], '#ff9a3a', { m: 'neon' });
          }
        }
      };
    });

    // ========================================================= the Great Bear
    var hammerAt = function (ctx, t) { return ctx && ctx.clocks ? ctx.clocks().hc : t; };
    /* How far open the Bear's mouth is (the same sum as cn_jaws). */
    var gape = function (hc) {
      var x = ((hc % 5.4) + 5.4) % 5.4 / 5.4;
      return x < 0.62 ? 1 : (x < 0.74 ? 1 - smooth((x - 0.62) / 0.12) : (x < 0.9 ? 0 : smooth((x - 0.9) / 0.1)));
    };
    /* What moves on the Bear besides its jaw: its ears, its sleepy eyes, the
       snores that go up from it, and the stars it is drawn by. */
    Rigs.register('cn_bearlife', function (spec) {
      return shining(0.3, {
        radius: 120,
        draw: function (pen, t, ctx) {
          var o = spec.p, open = gape(hammerAt(ctx, t)), P = function (x, y, z) { return [x + o[0] + 20, y, z + o[2] - 110]; };
          [-1, 1].forEach(function (s) {
            var flick = Math.max(0, Math.sin(t * 0.9 + s) - 0.92) * 6 * Math.sin(t * 30);
            var e = child(frame(P(-22, 55, 110 + s * 7.6), 0, 1), [0, 0, 0], s * 0.16 + flick * 0.1, 0, 0.12);
            hide(pen, e, [0, 3.0, 0], [4.2, 6.4, 6.4], BEAR_L);
            edge(pen, e, [0, 3.0, 0], [4.2, 6.4, 6.4], 1, 0.3); edge(pen, e, [0, 3.0, 0], [4.2, 6.4, 6.4], 2, 0.3);
            pen.part(e, 'box', [-2.2, 2.8, 0], [0.3, 3.8, 3.6], ROSE);
            // an eye: a star, its lid coming down as it yawns
            var q = P(-35.0, 51.4, 110 + s * 6.4), lid = 0.35 + 0.65 * open, f = frame(q, -HALF, 1);
            pen.part(f, 'star', [0, 0, 0.1], [4.4, 4.4 * (1.15 - lid * 0.75), 0.8], WHITE, { m: 'neon' });
            pen.part(f, 'box', [0, 2.6 - lid * 1.5, 0.35], [5.4, 0.7 + lid * 2.4, 0.9], BEAR);
            pen.part(f, 'box', [0, 1.3 - lid * 2.6, 0.5], [5.4, 0.35, 1.0], GOLD, { m: 'neon' });
          });
          // the snores
          for (var k = 0; k < 4; k++) {
            var u = (t * 0.16 + k / 4) % 1, s2 = 1.1 + u * 2.6, z = child(frame(P(-52 - u * 9 + Math.sin(u * 9 + k) * 2, 44 + u * 22, 110 + Math.sin(u * 7 + k * 2) * 4), -HALF, 1), [0, 0, 0], 0, 0, Math.sin(t + k) * 0.25, s2);
            var a = Math.sin(u * Math.PI);
            if (a < 0.06) continue;
            pen.part(z, 'box', [0, 0.8, 0], [1.6, 0.34, 0.3], ICE, { m: 'neon', a: a }); pen.part(z, 'box', [0, -0.8, 0], [1.6, 0.34, 0.3], ICE, { m: 'neon', a: a });
            pen.part(z, 'box', [0, 0, 0], [0.34, 1.9, 0.3], ICE, { m: 'neon', a: a, rz: -0.72 });
          }
          // the paws' stars, turning slowly under them
          [[-12, 95.5], [-3, 124.5], [47, 95.5], [39, 124.5]].forEach(function (q, i) {
            glow(pen, P(q[0], 0.6, q[1]), 40, i % 2 ? 'cn_puff_gold' : 'cn_puff_blue');
          });
          [[-30, 47], [-20, 44], [-8, 47], [30, 47.4], [56, 46.4], [33, 30.6], [54, 29], [-4, 31.5]].forEach(function (q, i) {
            if (i < 2) return;
            twinkle(pen, P(q[0], q[1], 95.8), 4.4, WHITE, 0.6 + 0.4 * Math.sin(t * 2 + i * 1.7));
            twinkle(pen, P(q[0], q[1], 124.2), 4.4, WHITE, 0.6 + 0.4 * Math.sin(t * 2 + i * 2.3));
          });
          // breath: stardust drawn in as it opens, and blown out as it shuts
          for (k = 0; k < 14; k++) {
            var v = (t * 0.7 + k / 14) % 1, x = open > 0.5 ? -86 + v * 34 : -56 - v * 30, w = open > 0.5 ? 9 * (1 - v) : 9 * v;
            pen.part(frame(P(x, 36 + (hash(k * 3) - 0.5) * w, 110 + (hash(k * 7) - 0.5) * w * 1.6), t * 2 + k, 1), 'box', [0, 0, 0], [0.4, 0.4, 0.4], k % 3 ? WHITE : GOLD, { m: 'neon', a: 0.7 * Math.sin(v * Math.PI) });
          }
        }
      });
    });

    /* What the Bear is dreaming: bubbles adrift under its ribs, a fish in one,
       a pot of honey in another, a bear the size of a cub in a third. */
    Rigs.register('cn_dreams', function (spec) {
      var w = spec.w || 30, d = spec.d || 12;
      return {
        radius: 30,
        draw: function (pen, t) {
          for (var k = 0; k < 7; k++) {
            var side = k % 2 ? 1 : -1, p = [spec.p[0] + Math.sin(t * 0.13 + k * 1.9) * w * 0.44, spec.p[1] + 0.6 + Math.sin(t * 0.6 + k * 1.3) * 1.3, spec.p[2] + side * (d * 0.36 + Math.sin(t * 0.3 + k) * 0.7)];
            var f = child(frame(p, t * 0.4 + k, 1), [0, 0, 0], Math.sin(t * 0.7 + k) * 0.2, 0, 0), r = 2.1 + (k % 3) * 0.35, what = k % 4;
            if (what === 0) {
              hide(pen, f, [0, 0, 0], [0.7, 1.2, 2.0], '#ff8a5a'); pen.part(child(f, [0, 0, -1.0], 0, Math.sin(t * 8 + k) * 0.5, 0), 'box', [0, 0, -0.45], [0.16, 1.3, 0.9], GOLD, { m: 'neon' });
              pen.part(f, 'box', [0.37, 0.2, 0.6], [0.08, 0.24, 0.24], INK); pen.part(f, 'box', [-0.37, 0.2, 0.6], [0.08, 0.24, 0.24], INK);
            } else if (what === 1) {
              pen.part(f, 'box', [0, -0.2, 0], [1.6, 1.5, 1.6], '#c8783a'); pen.part(f, 'box', [0, 0.75, 0], [1.9, 0.5, 1.9], '#e09a4a'); pen.part(f, 'box', [0, 1.02, 0], [1.4, 0.14, 1.4], '#ffc83a', { m: 'neon' });
              pen.part(f, 'box', [0.5, 0.2, 0.83], [0.4, 1.2, 0.1], '#ffc83a', { m: 'neon' });
            } else if (what === 2) {
              hide(pen, f, [0, -0.1, -0.1], [1.2, 1.1, 1.8], BEAR_L); hide(pen, f, [0, 0.5, 1.1], [1.0, 0.9, 0.9], BEAR_L); pen.part(f, 'box', [0, 0.35, 1.62], [0.5, 0.4, 0.3], IVORY);
              [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 0.4, 1.06, 1.0], [0.3, 0.34, 0.2], ROSE); pen.part(f, 'box', [s * 0.4, -0.86 + Math.sin(t * 6 + s) * 0.1, 0.5], [0.36, 0.6, 0.4], BEAR); pen.part(f, 'box', [s * 0.4, -0.86 - Math.sin(t * 6 + s) * 0.1, -0.7], [0.36, 0.6, 0.4], BEAR); });
            } else {
              for (var j = 0; j < 5; j++) pen.part(f, 'box', [(j - 2) * 0.5, (j % 2) * 0.5 - 0.2, (j % 3 - 1) * 0.5], [0.62, 0.62, 0.62], j % 2 ? '#ff4a6a' : '#a84ae0'); pen.part(f, 'box', [0, 0.9, 0], [1.2, 0.16, 0.6], '#5ac87a', { rz: 0.3 });
            }
            pen.part(f, 'sph', [0, 0, 0], [r * 2, r * 2, r * 2], '#d8ecff', { m: 'glass', a: 0.16 });
            twinkle(pen, [p[0] - r * 0.5, p[1] + r * 0.6, p[2] + side * -0.4], 0.9, WHITE, 0.8);
          }
        }
      };
    });

    /* Whoever has pitched a tent on the Bear's head: toasting something. */
    Rigs.register('cn_camper', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t, ctx) {
          var f = frame(spec.p, spec.yaw, 1), who = near(ctx, spec.p, 11);
          pen.part(f, 'cyl', [0, 0.12, 2.6], [2.6, 0.24, 2.6], '#8d88b8');
          [0.4, 1.5, 2.7].forEach(function (a) { pen.part(f, 'box', [0, 0.4, 2.6], [0.4, 0.4, 2.0], '#5e3a20', { ry: a }); });
          for (var k = 0; k < 5; k++) { var fl = 0.8 + 0.4 * Math.sin(t * (9 + k) + k * 2); pen.part(f, 'box', [(k - 2) * 0.24, 0.6 + fl * 0.6, 2.6 + (k % 2) * 0.3], [0.4, 1.4 * fl, 0.4], k % 2 ? '#ffd23a' : '#ff7a2a', { m: 'neon' }); }
          pen.part(f, 'box', [0, 0.45, -0.4], [2.6, 0.9, 1.0], '#5e3a20');
          var fr = person(pen, f, pose({ sit: 'chair', seat: 0.95, lk: 1.2, rk: 1.2, aimR: [-0.3, 1.0, 1.8], hat: 'beanie', hatColour: '#ff7a4a', kit: ['scarf'], t: t }, who ? { la: -2.6, lx: 0.3 + Math.sin(t * 7) * 0.35 } : { la: -0.5, nod: 0.15 + Math.sin(t * 0.7) * 0.06 }));
          if (fr) {
            var tip = point(f, [0.1, 1.9 + Math.sin(t * 0.8) * 0.1, 2.5]);
            pen.rod(fr.hand.r.p, tip, 0.12, '#8a5a34'); pen.part(frame(tip, 0, 1), 'box', [0, 0, 0], [0.5, 0.5, 0.5], '#fff6e8');
          }
        }
      };
    });

    /* The handle of the Dipper: the line from star to star under the steps,
       a glint running along it to show the way. */
    Rigs.register('cn_tail', function (spec) {
      var pts = spec.stars_path;
      return {
        radius: 70,
        draw: function (pen, t) {
          for (var i = 1; i < pts.length; i++) pen.rod(pts[i - 1], pts[i], 0.4, GOLD, { m: 'neon' }, 'box');
          pts.forEach(function (p, i) { twinkle(pen, p, 3.4, WHITE, 0.6 + 0.4 * Math.sin(t * 2.4 + i)); });
          for (var k = 0; k < 3; k++) {
            var u = ((t * 0.32 + k / 3) % 1) * (pts.length - 1), j = Math.min(pts.length - 2, Math.floor(u)), v = u - j, a = pts[j], b = pts[j + 1];
            twinkle(pen, [a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v, a[2] + (b[2] - a[2]) * v], 2.6, GOLD, 1);
          }
        }
      };
    });

    // ================================================= the swans, the Scales
    /* Somebody waiting for a swan, with a suitcase, sure it was due. */
    Rigs.register('cn_waiting', function (spec) {
      return {
        radius: 12,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw, 1), u = (t % 9) / 9, look = u < 0.3 ? smooth(u / 0.08) * smooth((0.3 - u) / 0.06) : 0, lean = u > 0.45 && u < 0.8 ? smooth((u - 0.45) / 0.08) * smooth((0.8 - u) / 0.08) : 0;
          person(pen, f, { aimL: look > 0.1 ? [0.35, 2.0, 1.0] : undefined, la: 0.05, nod: look * 0.4, lean: lean * 0.2, turn: lean * 0.9, twist: lean * 0.3, ra: 0, rx: 0.1, hat: 'bowler', kit: ['tie', 'scarf'], hold: function (pn, h) {
            pn.part(h, 'box', [0, -1.0, 0], [0.7, 1.5, 2.4], '#8a4a2a'); pn.part(h, 'box', [0, -0.2, 0], [0.2, 0.3, 0.8], '#5e3a20');
            pn.part(h, 'box', [0.38, -0.9, 0.4], [0.06, 0.6, 0.6], GOLD); pn.part(h, 'box', [0.38, -1.2, -0.5], [0.06, 0.4, 0.7], '#5ad0ff');
          }, t: t });
          for (var k = 0; k < 2; k++) pen.part(f, 'box', [2.4 + k * 0.2, 0.5 + k * 0.95, 0.4], [1.8 - k * 0.4, 0.95, 1.2], k ? '#3a8a7a' : '#a83a4a');
        }
      };
    });

    /* The Maiden: taller than a tower, cut out of the night like the Bear and
       as faceless as everybody, her gown stirring, her hair on some wind of
       its own; the Scales hang from the hand she holds out, and in the other
       she has an ear of wheat with a star in it. */
    Rigs.register('cn_maiden', function (spec) {
      return shining(0.42, {
        radius: 130,
        at: [spec.p[0], spec.p[1] + 50, spec.p[2]],
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw, 1), sway = Math.sin(t * 0.4) * 0.02, k;
          // the gown, in seven tiers, each a little behind the one over it
          for (k = 0; k < 7; k++) {
            var w = 32 - k * 2.9, d = 24 - k * 2.2, y = 4 + k * 9, lag = Math.sin(t * 0.7 - (6 - k) * 0.45) * (6 - k) * 0.32;
            hide(pen, f, [lag, y, Math.cos(t * 0.5 + k) * (6 - k) * 0.12], [w, 9.4, d], k % 2 ? '#5a3ac8' : '#4a2fae');
            if (pen.near !== false) edge(pen, f, [lag, y, 0], [w + 0.2, 8.8, d + 0.2], 0, 0.5, k % 2 ? GOLD : '#ff9ad8');
          }
          var b = child(f, [0, 66, 0], 0.02, 0, sway);
          hide(pen, b, [0, 9, 0], [13, 20, 9], '#6a4ae0');
          pen.part(b, 'box', [0, 0.6, 0], [14, 2.4, 10], GOLD, { m: 'neon' });
          edge(pen, b, [0, 9, 0], [13.1, 20, 9.1], 1, 0.5);
          hide(pen, b, [0, 20.4, 0], [17, 5, 9], '#7a5af0');
          pen.part(b, 'box', [0, 24, 0], [4.4, 4, 4.4], '#8a90ff', { dec: 'cn_skin', dw: 1 });
          // her head turns to follow the swans
          var h = child(b, [0, 26, 0], 0.16 + Math.sin(t * 0.3) * 0.05, Math.sin(t * 0.29) * 0.5, sway * 2);
          hide(pen, h, [0, 5, 0], [9.6, 10.4, 9.4], '#8a90ff');
          edge(pen, h, [0, 5, 0], [9.7, 10.5, 9.5], 1, 0.4);
          pen.part(h, 'box', [0, 9.6, 0], [10.6, 2.6, 10.4], '#3a2a9a', { dec: 'cn_skin', dw: 1 });
          pen.part(h, 'box', [0, 11.4, 0.4], [11.2, 1.0, 11.2], GOLD, { m: 'neon' });
          for (k = 0; k < 5; k++) twinkle(pen, point(h, [(k - 2) * 2.4, 13.2 + (k === 2 ? 1.6 : 0), 5.4]), k === 2 ? 5.0 : 3.0, k % 2 ? WHITE : GOLD, 0.6 + 0.4 * Math.sin(t * 2 + k));
          [-1, 0, 1].forEach(function (s) {
            var g = child(h, [s * 4.6, 8.4, -4.9], 0.1, 0, 0);
            for (var j = 0; j < 7; j++) {
              g = child(g, [0, j ? -5.2 : -1, 0], (j ? 0.01 : 0.08) + Math.sin(t * 0.8 - j * 0.6 + s) * 0.045, 0, Math.sin(t * 0.6 - j * 0.5 + s * 2) * 0.045);
              hide(pen, g, [0, -2.6, 0], [4.8 - j * 0.35, 5.8, 3.2 - j * 0.2], j % 2 ? '#4a36c0' : '#5a44dc');
            }
          });
          // the arm held out: shoulder, elbow, wrist, and a hand with a finger out
          var to = spec.hand_p, sh = point(b, [-9.4, 20.4, 0]), limb = function (p, q, w1, c) { pen.rod(p, q, w1, c, { dec: 'cn_skin', dw: 1 }, 'box'); };
          var el = [(sh[0] + to[0]) / 2, (sh[1] + to[1]) / 2 - 3.5, (sh[2] + to[2]) / 2 - 3];
          var hand = [to[0] + (el[0] - to[0]) * 0.14, to[1] + 1.4, to[2] + (el[2] - to[2]) * 0.14];
          limb(sh, el, 5.4, '#7a5af0'); limb(el, hand, 4.4, '#8a90ff');
          pen.rod(sh, el, 0.6, GOLD, { m: 'neon' }, 'box');
          pen.part(frame(el, spec.yaw, 1), 'box', [0, 0, 0], [6, 6, 6], '#7a5af0', { dec: 'cn_skin', dw: 1 });
          pen.part(frame(hand, spec.yaw, 1), 'box', [0, 0, 0], [4.6, 3.6, 6.4], '#8a90ff', { dec: 'cn_skin', dw: 1 });
          pen.rod(hand, [to[0], to[1] + 0.6, to[2]], 1.7, '#8a90ff', null, 'box');
          [sh, el, hand].forEach(function (p, i) { twinkle(pen, [p[0], p[1] + (i ? 3.4 : 3), p[2]], 5, i ? WHITE : GOLD, 0.7 + 0.3 * Math.sin(t * 1.7 + i)); });
          // the other, down at her side, with the wheat and its star
          var s2 = point(b, [9.4, 20.4, 0]), e2 = point(f, [14 + Math.sin(t * 0.4), 72, 4]), h2 = point(f, [12, 56 + Math.sin(t * 0.4), 12]);
          limb(s2, e2, 5.2, '#7a5af0'); limb(e2, h2, 4.2, '#8a90ff');
          pen.part(frame(h2, spec.yaw, 1), 'box', [0, 0, 0], [4.4, 4.4, 4.4], '#8a90ff', { dec: 'cn_skin', dw: 1 });
          var w2 = child(frame(h2, spec.yaw, 1), [0, 0, 0], 0.5, 0, Math.sin(t * 0.8) * 0.06);
          pen.part(w2, 'box', [0, 8, 0], [0.9, 22, 0.9], '#e8c870');
          for (k = 0; k < 6; k++) [-1, 1].forEach(function (s) { pen.part(w2, 'box', [s * 1.5, 12 + k * 2.1, 0], [1.3, 2.4, 1.3], GOLD, { rz: -s * 0.5 }); });
          twinkle(pen, point(w2, [0, 26, 0]), 12, '#cfe8ff', 0.75 + 0.25 * Math.sin(t * 2.6)); glow(pen, point(w2, [0, 26, 0]), 26, 'cn_puff_blue');
        }
      });
    });

    // ================================================================= Saturn
    /* Saturn: its bands turning, and round it, on the same slant as the ice you
       ride, the finer stuff of the ring and three small moons. */
    Rigs.register('cn_saturn', function (spec) {
      var R = spec.r || 18, ring = spec.ring || 34, lean = Math.atan2(spec.tilt || 9, ring), bits = [];
      for (var i = 0; i < 190; i++) {
        // (the outer band hangs lower: it goes by under the landings, not over them)
        var inner = i % 5 < 2, q = inner ? ring - 12.6 + hash(i * 1.7) * 6.6 : ring + 6.4 + hash(i * 2.3) * 13;
        bits.push([q, hash(i * 3.1) * TAU, (hash(i * 5.3) - 0.5) * 0.9 - (inner ? 0.8 : 8.4), 0.5 + Math.pow(hash(i * 7.7), 3) * 2.2, i % 4 === 0 ? '#ffffff' : (i % 3 ? '#ffe2a8' : '#dcc0ff'), 12.5 * Math.sqrt(ring / q) / q]);
      }
      return shining(0.58, {
        radius: 90,
        draw: function (pen, t, ctx) {
          var o = spec.p, hc = hammerAt(ctx, t), f = frame(o, 0, 1), p = child(f, [0, 0, 0], 0.18, t * 0.1, 0.1);
          wrapped(pen, p, 'sph', [0, 0, 0], [R * 2, R * 1.88, R * 2], '#ffe0a0', 'cn_bands');
          glow(pen, o, R * 4.2, 'cn_puff_gold');
          var g = child(frame(o, Math.atan2(Math.cos(spec.low), Math.sin(spec.low)), 1), [0, 0, 0], lean, 0, 0);
          pen.part(g, 'ring', [0, -2.4, 0], [(ring - 5.4) * 2, 0.3, (ring - 5.4) * 2], '#f8dca0', { a: 0.4 });
          pen.part(g, 'ring', [0, -9.4, 0], [(ring + 20) * 2, 0.3, (ring + 20) * 2], '#dcc0ff', { a: 0.34 });
          pen.part(g, 'ring', [0, -2.9, 0], [(ring + 3.6) * 2, 0.3, (ring + 3.6) * 2], '#ffeab8', { a: 0.4 });
          for (var i = 0; i < bits.length; i++) {
            var b = bits[i], a = b[1] - hc * b[5], s = b[3];
            pen.part(g, 'box', [Math.cos(a) * b[0], b[2] - 1.4, Math.sin(a) * b[0]], [s * 1.4, s * 0.7, s], b[4], { ry: a + t * (b[5] + 0.2) });
          }
          [[ring + 24, 5.4, 0.12, '#d8d4e8'], [ring + 30, 3.4, 0.09, '#ffb890'], [ring + 14, 2.2, 0.2, '#a8e0ff']].forEach(function (m, k) {
            var a = t * m[2] + k * 2, q = point(g, [Math.cos(a) * m[0], 3 + k * 2, Math.sin(a) * m[0]]);
            pen.part(frame(q, a, 1), 'sph', [0, 0, 0], [m[1], m[1], m[1]], m[3]);
            for (var c = 0; c < 3; c++) pen.part(child(frame(q, a, 1), [0, 0, 0], c * 1.3, c * 2, 0), 'cyl', [0, m[1] * 0.47, 0], [m[1] * 0.3, m[1] * 0.1, m[1] * 0.3], '#8a84a8');
          });
        }
      });
    });

    // ========================================================== the asteroids
    /* A garden gnome, a long way from the garden, watering. */
    Rigs.register('cn_gnome', function (spec) {
      return {
        radius: 10,
        draw: function (pen, t, ctx) {
          var f = frame(spec.p, spec.yaw, 1), tip = 0.5 + 0.3 * Math.sin(t * 1.3), who = near(ctx, spec.p, 9);
          var fr = person(pen, f, pose({ scale: 0.72, ra: -1.15, rx: 0.05, la: 0.1, nod: 0.2, kit: ['apron'], t: t, hat: function (pn, top) {
            for (var k = 0; k < 5; k++) pn.part(top, 'box', [0, 0.2 + k * 0.52, -k * k * 0.03], [1.9 - k * 0.36, 0.56, 1.8 - k * 0.34], '#e8303a');
            pn.part(top, 'box', [0, -1.35, 0.66], [1.5, 1.5, 0.6], WHITE); pn.part(top, 'box', [0, -2.2, 0.62], [1.0, 0.8, 0.5], WHITE);
          } }, who ? { la: -2.5, lx: 0.3 + Math.sin(t * 8) * 0.3 } : null));
          if (!fr) return;
          var h = child(fr.hand.r, [0, -0.3, 0.6], tip, 0, 0);
          pen.part(h, 'box', [0, 0, 0], [1.1, 1.1, 1.4], '#5ad0ff'); pen.part(h, 'box', [0, 0.3, 1.3], [0.24, 0.24, 1.6], '#5ad0ff', { rx: -0.5 }); pen.part(h, 'box', [0, 0.8, -0.2], [0.2, 0.2, 1.2], '#3a8ac8');
          var n = point(h, [0, 0.7, 2.0]);
          for (var k = 0; k < 9; k++) { var u = (t * 1.7 + k / 9) % 1; pen.part(frame([n[0] + Math.sin(spec.yaw) * u * 0.8 + (hash(k) - 0.5) * 0.7, n[1] - u * u * 2.6, n[2] + Math.cos(spec.yaw) * u * 0.8 + (hash(k * 3) - 0.5) * 0.7], 0, 1), 'box', [0, 0, 0], [0.16, 0.3, 0.16], k % 3 ? ICE : GOLD, { m: 'neon', a: 1 - u * 0.6 }); }
        }
      };
    });

    /* A comet in the car park, revving, a yellow clamp on it; and the warden,
       writing. */
    Rigs.register('cn_parked', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var shake = Math.max(0, Math.sin(t * 0.9)) * Math.sin(t * 40) * 0.12, f = frame([spec.p[0] + shake, spec.p[1] + 0.2 + Math.sin(t * 1.4) * 0.15, spec.p[2]], spec.yaw, 1), k;
          [[0, 2.6, 0, 5.4, 4.6, 5.4, '#9ae0ff'], [0.4, 3.4, 0.6, 4.4, 4.4, 4.2, '#c8f0ff'], [-1.8, 1.8, 1.4, 2.6, 2.6, 2.6, '#7ac8f0'], [1.9, 2.0, -1.2, 2.4, 2.8, 2.8, '#b0e8ff'], [0.2, 5.2, -0.4, 2.4, 1.6, 2.6, '#e8faff']].forEach(function (q) { pen.part(f, 'box', [q[0], q[1], q[2]], [q[3], q[4], q[5]], q[6], { m: 'glass', a: 0.92, ry: q[0] * 0.2 }); });
          glow(pen, point(f, [0, 3, 0]), 22, 'cn_puff_blue');
          // two headlamps (it is that sort of comet), the ticket under a wiper, the clamp
          [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 1.5, 3.0, -2.8], [1.1, 1.1, 0.4], '#fff6c0', { m: t % 1.4 < 0.7 ? 'neon' : undefined }); });
          pen.part(f, 'box', [0.2, 5.0, -1.9], [2.6, 0.16, 0.16], INK, { rz: 0.4 });
          pen.part(f, 'box', [0.5, 4.5, -2.76], [1.5, 1.7, 0.06], '#ffe83a', { ry: Math.PI, rz: 0.12, dec: 'cn_ticket' });
          pen.part(f, 'box', [-2.9, 1.2, -0.6], [0.7, 2.6, 2.8], '#ffd21a'); pen.part(f, 'box', [-2.5, 0.4, -0.6], [2.4, 0.6, 1.0], '#ffd21a'); pen.part(f, 'cyl', [-3.4, 1.3, -0.6], [1.5, 0.3, 1.5], '#1a1a1e', { rz: HALF });
          for (k = 0; k < 44; k++) {
            var u = (hash(k * 1.7) + t * 0.55) % 1, w = 2.4 + u * 7, s2 = 2.4 * (1 - u) + 0.3;
            pen.part(f, 'box', [(hash(k) - 0.5) * w, 2.8 + (hash(k * 5) - 0.4) * w * 0.8 + u * 3, 2.4 + u * 27], [s2 * 0.6, s2 * 0.6, s2 * 2.2], k % 4 ? (k % 2 ? '#7ac8ff' : '#b8a0ff') : WHITE, { m: 'neon', a: 0.7 * (1 - u) });
          }
          // the warden
          var g = frame([spec.p[0] - 5.4, spec.p[1], spec.p[2] - 6.0], spec.yaw + 0.9 + Math.PI * 0.12, 1);
          person(pen, g, { aimL: [0.45, 1.2, 1.4], aimR: [-0.1 + Math.sin(t * 8) * 0.12, 1.4, 1.5], nod: 0.35, ll: 0.06, rl: -0.06 + Math.max(0, Math.sin(t * 5)) * 0.1, hat: 'peaked', hatColour: '#1a2a5a', kit: ['vest', 'tie'], holdL: function (pn, h) { pn.part(h, 'box', [-0.2, 0.3, 0.2], [1.0, 0.1, 1.3], WHITE, { rx: -0.5 }); }, t: t });
        }
      };
    });

    /* A deckchair, a parasol, a wireless playing, and somebody getting whatever
       it is you get from a black hole instead of a tan. */
    Rigs.register('cn_beach', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw, 1), k;
          [-1, 1].forEach(function (s) { pen.rod(point(f, [s * 1.4, 0, -1.8]), point(f, [s * 1.4, 1.7, 1.6]), 0.24, '#e8c890'); pen.rod(point(f, [s * 1.4, 0, 1.4]), point(f, [s * 1.4, 3.4, -2.0]), 0.24, '#e8c890'); });
          for (k = 0; k < 6; k++) pen.part(f, 'box', [(k - 2.5) * 0.44, 1.05, 0.5], [0.44, 0.14, 2.6], k % 2 ? '#fffdf2' : '#ff5a6a');
          for (k = 0; k < 6; k++) pen.part(f, 'box', [(k - 2.5) * 0.44, 2.2, -1.3], [0.44, 2.9, 0.14], k % 2 ? '#fffdf2' : '#ff5a6a', { rx: -0.5 });
          person(pen, child(f, [0, 0.1, -0.1], 0, 0, 0), { sit: 'ground', seat: 0.95, lean: -0.62, nod: 0.1, aimL: [0.6, 2.5, -1.0], aimR: [-0.6, 2.5, -1.0], ll: -1.5, rl: -1.5 + 0.06 * Math.sin(t * 2.4), hat: 'sunhat', kit: ['sunnies'], t: t });
          var p = child(f, [2.8, 0, -1.4], 0, 0, -0.08);
          pen.part(p, 'box', [0, 3.6, 0], [0.24, 7.2, 0.24], '#e8e4f4');
          for (k = 0; k < 8; k++) pen.part(child(p, [0, 6.9 + Math.sin(t * 0.8) * 0.05, 0], 0, k / 8 * TAU, 0), 'box', [0, -0.3, 1.5], [2.3, 0.14, 3.0], k % 2 ? '#ffd23a' : '#3a8af0', { rx: 0.26 });
          pen.part(p, 'box', [0, 7.4, 0], [0.4, 0.6, 0.4], '#ff5a6a');
          // the wireless, and what it is playing
          pen.part(f, 'box', [-2.7, 0.6, 0.6], [1.6, 1.2, 0.7], '#c83a4a'); pen.part(f, 'box', [-2.7, 0.6, 0.98], [1.0, 0.7, 0.08], '#e8c890'); pen.rod(point(f, [-3.2, 1.2, 0.5]), point(f, [-3.8, 3.0, 0.4]), 0.08, '#c8ccd8');
          for (k = 0; k < 3; k++) { var u = (t * 0.4 + k / 3) % 1, g = child(f, [-2.7 + Math.sin(t * 2 + k * 2) * 0.6, 1.8 + u * 3, 0.6], 0, 0, Math.sin(t * 3 + k) * 0.3); pen.part(g, 'box', [0, 0, 0], [0.5, 0.36, 0.16], k % 2 ? PINK : GOLD, { m: 'neon', a: 1 - u }); pen.part(g, 'box', [0.2, 0.6, 0], [0.12, 1.2, 0.14], k % 2 ? PINK : GOLD, { m: 'neon', a: 1 - u }); }
          // a bucket, and a castle of moon dust
          pen.part(f, 'cyl', [-1.9, 0.5, 3.0], [1.0, 1.0, 1.0], '#3a8af0'); [[0, 0.6, 3.8, 2.4, 1.2], [-0.8, 1.5, 3.8, 0.7, 0.9], [0.8, 1.5, 3.8, 0.7, 0.9], [0, 1.6, 3.8, 0.8, 1.2]].forEach(function (q) { pen.part(f, 'box', [q[0], q[1], q[2]], [q[3], q[4], q[3]], '#f0dca0', { st: 1 }); });
          pen.part(f, 'box', [0, 2.7, 3.8], [0.08, 1.2, 0.08], WHITE); pen.part(f, 'box', [0.35, 3.0, 3.8], [0.7, 0.5, 0.06], '#e8303a', { ry: Math.sin(t * 5) * 0.2 });
        }
      };
    });

    // =================================================== the moon, the bakery
    /* The ball of the moon: rings of moon rock laid one on another like
       everything in this sky, hollow where the bakery is, craters all over it.
       The side the crew have done is white; the rest is still to do. */
    Rigs.register('cn_moon', function (spec) {
      var R = spec.r || 34, step = 4.25, bits = [], k, j;
      for (k = 0; k < 16; k++) {
        var y0 = -R + k * step, mid = y0 + step / 2, rr = Math.sqrt(Math.max(4, R * R - mid * mid));
        if (y0 + step <= -3 || y0 >= 14.6) {
          if (k < 4 || k > 12) { bits.push(['cyl', [0, mid, 0], [rr * 2, step, rr * 2], k % 2 ? '#fff0b8' : '#ffe49a', 0, 0]); continue; }
        }
        var n = 24;
        for (j = 0; j < n; j++) {
          var a = (j + 0.5) / n * TAU, x = Math.cos(a) * (rr - 1.4), z = Math.sin(a) * (rr - 1.4);
          if (Math.abs(x) < 8.2 && Math.abs(z) > 20 && y0 + step > -1 && y0 < 14.6) continue;   // (the tunnels)
          var done = Math.cos(a + 1.5) > -0.1 && a > 3.4;
          bits.push(['box', [x, mid, z], [2 * rr * Math.tan(Math.PI / n) + 0.3, step, 2.8], done ? (k % 2 ? '#ffffff' : '#fbf8f0') : (k % 2 ? '#fff0b8' : '#ffe49a'), 0, Math.atan2(Math.cos(a), Math.sin(a))]);
        }
      }
      for (k = 0; k < 34; k++) {
        var e = Math.asin(1 - 2 * (k + 0.5) / 34), b = k * 2.39996, s = 2.6 + hash(k * 3.3) * 5.4;
        if (Math.abs(Math.cos(b) * Math.cos(e)) * R < 9 && Math.abs(Math.sin(e)) < 0.42) continue;
        var d = [Math.cos(b) * Math.cos(e), Math.sin(e), Math.sin(b) * Math.cos(e)], yaw = Math.atan2(d[0], d[2]), pitch = Math.acos(d[1]);
        bits.push(['cyl', [d[0] * (R - 0.5), d[1] * (R - 0.5), d[2] * (R - 0.5)], [s, 1.8, s], '#f0d488', pitch, yaw]);
        bits.push(['cyl', [d[0] * R, d[1] * R, d[2] * R], [s * 0.72, 1.0, s * 0.72], '#d8b464', pitch, yaw]);
      }
      return {
        radius: 90,
        draw: function (pen, t) {
          var o = spec.p;
          for (var i = 0; i < bits.length; i++) {
            var q = bits[i], p = q[1], z = q[2];
            pen.r.pushRaw(q[0], o[0] + p[0], o[1] + p[1], o[2] + p[2], q[4], q[5], 0, z[0], z[1], z[2], rgb(q[3]), 1, 0, 0, 0.78, null);
          }
          pen.count += bits.length;
        }
      };
    });

    /* The moon's halo, and the night's work on the outside of it: a cradle
       let down its side with two of the crew in it, rolling on the glaze. */
    Rigs.register('cn_moonlife', function (spec) {
      var R = spec.r || 34;
      return {
        radius: 160,
        draw: function (pen, t) {
          var o = spec.p, k;
          glow(pen, o, R * 4.4, 'cn_halo');
          var a = -0.55 + Math.sin(t * 0.05) * 0.12, y = 14 + Math.sin(t * 0.13) * 9, rr = Math.sqrt(R * R - y * y) + 3.0;
          var p = [o[0] + Math.cos(a) * rr, o[1] + y, o[2] + Math.sin(a) * rr], f = frame(p, Math.atan2(-Math.cos(a), -Math.sin(a)), 1), swing = child(f, [0, 0, 0], 0, 0, Math.sin(t * 0.9) * 0.03);
          var top = [o[0] + Math.cos(a) * 6, o[1] + R + 3, o[2] + Math.sin(a) * 6];
          pen.part(swing, 'box', [0, -0.3, 0], [11, 0.5, 3.0], '#8a5a34', { st: 1 });
          [-1, 1].forEach(function (s) { pen.part(swing, 'box', [s * 5.2, 1.6, 0], [0.3, 3.6, 3.0], BRASS); pen.rod(point(swing, [s * 5.2, 3.4, 0]), top, 0.18, '#e8dcc0'); });
          pen.part(swing, 'box', [0, 3.0, -1.4], [10.6, 0.3, 0.3], BRASS); pen.part(swing, 'box', [0, 1.6, -1.4], [10.6, 0.3, 0.3], BRASS);
          pen.part(frame(top, a, 1), 'box', [0, 0, 0], [2.4, 2.0, 2.4], '#5a5e6a');
          [-1, 1].forEach(function (s) {
            var u = Math.sin(t * 2.2 + s), fr = person(pen, child(swing, [s * 2.7, 0, 0.1], 0, 0, 0), { ra: -1.7 - u * 0.45, rx: 0.05, la: s > 0 ? 0.1 : -0.4, lean: 0.06 + u * 0.05, nod: -0.1 - u * 0.1, hat: 'hardhat', hatColour: '#ffd23a', kit: ['apron'], t: t + s });
            if (fr) { var h = fr.hand.r; pen.part(h, 'box', [0, 0.2, 0.7], [0.18, 0.18, 1.6], '#8a5a34'); pen.part(h, 'cyl', [0, 0.2, 1.6], [0.7, 2.0, 0.7], '#fffaf0', { rz: HALF }); }
            pen.part(swing, 'cyl', [s * 0.8, 0.5, 0.6], [1.0, 1.1, 1.0], '#9aa0ac', { m: 'metal' }); pen.part(swing, 'cyl', [s * 0.8, 1.02, 0.6], [0.84, 0.1, 0.84], '#fffaf0', { m: 'neon' });
          });
          // the wet part of the glaze, running
          for (k = 0; k < 9; k++) { var v = (t * 0.09 + k / 9) % 1, z = (k - 4) * 1.2, e = y - 1.5 - v * 7, q = Math.sqrt(Math.max(1, R * R - e * e)) + 0.5, b = a + z / 34; pen.part(frame([o[0] + Math.cos(b) * q, o[1] + e, o[2] + Math.sin(b) * q], Math.atan2(Math.cos(b), Math.sin(b)), 1), 'box', [0, 0, 0], [0.7, 1.9 * (1 - v) + 0.3, 0.4], '#ffffff', { m: 'neon', a: 0.8 * (1 - v) }); }
          // chimney smoke off the top, in rings
          for (k = 0; k < 6; k++) { var w = (t * 0.1 + k / 6) % 1, s3 = 2.4 + w * 6; pen.part(frame([o[0] + 10 + Math.sin(w * 5 + k) * 3 + w * 10, o[1] + R + 2 + w * 26, o[2] + 4], w * 3, 1), 'torus', [0, 0, 0], [s3, 1.6, s3], '#fff0d8', { a: 0.5 * (1 - w) }); }
        }
      };
    });

    /* The crescent hung out over the shop door, swinging on its chains, and a
       smell of baking you can see. */
    Rigs.register('cn_shopsign', function (spec) {
      return {
        radius: 26,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), g = child(f, [0, 0, -3], 0, 0, 0), s = child(g, [0, -0.3, 0], 0, 0, Math.sin(t * 1.1) * 0.12);
          pen.part(f, 'box', [0, 0, -1.6], [0.4, 0.4, 4.6], BRASS, { m: 'metal' }); pen.part(f, 'box', [0, -1.0, -0.6], [0.3, 0.3, 2.4], BRASS, { m: 'metal', rx: 0.8 });
          [-0.9, 0.9].forEach(function (x) { pen.part(s, 'box', [x, -0.7, 0], [0.1, 1.4, 0.1], BRASS, { m: 'metal' }); });
          pen.part(s, 'crescent', [0, -3.4, 0], [3.0, 4.6, 0.9], '#ffc86a', { m: 'neon' });
          [-1, 0, 1].forEach(function (i) { pen.part(s, 'box', [-0.9 + Math.abs(i) * 0.5, -3.4 + i * 1.3, 0], [0.24, 0.9, 1.0], '#e0863a', { rz: i * 0.5 }); });
          for (var k = 0; k < 7; k++) {
            var u = (t * 0.16 + k / 7) % 1, a = Math.sin(u * Math.PI) * 0.5;
            if (a > 0.04) pen.part(child(f, [-10 + Math.sin(u * 7 + k) * 1.4, -4 + u * 9, -4 - u * 9], 0, t * 0.5 + k, 0), 'torus', [0, 0, 0], [1.2 + u * 2.4, 1.2, 1.2 + u * 2.4], '#ffe6c0', { a: a });
          }
        }
      };
    });

    /* The fire in an oven's mouth, and a tray going in and out of it. */
    Rigs.register('cn_oven', function (spec) {
      var w = spec.w || 5, h = spec.h || 4, seed = spec.seed || 0;
      return {
        radius: 12,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw, 1), k;
          pen.part(f, 'box', [0, h / 2, 0.02], [w - 0.2, h - 0.2, 0.06], '#5a1a0a', { m: 'neon' });
          for (k = 0; k < 11; k++) {
            var x = (k / 10 - 0.5) * (w - 0.8), fl = 0.55 + 0.45 * Math.sin(t * (5 + k % 4) + k * 2.1 + seed);
            pen.part(f, 'box', [x, 0.3 + h * 0.36 * fl, 0.1 + (k % 3) * 0.04], [0.6, h * 0.72 * fl, 0.1], k % 3 === 0 ? '#ffe06a' : (k % 3 === 1 ? '#ffa02a' : '#ff5a1a'), { m: 'neon' });
          }
          glow(pen, point(f, [0, h / 2, 0.8]), 11, 'cn_puff_gold');
          var u = (t * 0.13 + seed / 3) % 1, out = u < 0.4 ? 0 : (u < 0.55 ? smooth((u - 0.4) / 0.15) : (u < 0.85 ? 1 : 1 - smooth((u - 0.85) / 0.15)));
          if (out > 0.02) {
            pen.part(f, 'box', [0, 0.35, -1.4 + out * 2.6], [w * 0.7, 0.2, 2.4], '#5a5e6a', { m: 'metal' });
            for (k = 0; k < 3; k++) pen.part(f, 'crescent', [(k - 1) * 1.2, 0.7, -1.4 + out * 2.6], [0.8, 1.4, 0.5], '#e09a4a', { rx: -HALF, ry: 0, rz: 0.4 });
            for (k = 0; k < 4; k++) { var v = (t * 0.8 + k / 4) % 1; pen.part(f, 'box', [(k - 1.5) * 0.9 + Math.sin(t * 2 + k) * 0.2, 1.0 + v * 2.6, 1.2], [0.3, 0.3, 0.3], '#fff0d8', { a: 0.45 * (1 - v) * out }); }
          }
        }
      };
    });

    /* The bakers: two kneading, two at the ovens with a peel, one doing the
       tasting. */
    Rigs.register('cn_bakers', function (spec) {
      return {
        radius: 50,
        draw: function (pen, t, ctx) {
          spec.at_path.forEach(function (p, k) {
            var f = frame(p, spec.yaws[k], 1), s = Math.sin(t * 3 + k), fr, i;
            var base = { hat: 'chef', kit: ['apron', { k: 'neckerchief', c: ['#e8503a', '#3a8af0', '#ffb84a', '#5ac87a', '#c88aff'][k % 5] }], t: t };
            if (k < 2) {
              // up to the elbows in it
              person(pen, f, pose(base, { lean: 0.32 + s * 0.08, nod: 0.3, aimL: [0.5, 0.9 - s * 0.15, 1.9 + s * 0.25], aimR: [-0.5, 0.9 + s * 0.15, 1.9 - s * 0.25] }));
              pen.part(f, 'box', [0, 3.55 - s * 0.05, 2.9], [2.4 + s * 0.3, 0.7, 1.7 - s * 0.2], '#f4d8a0');
              if (k === 1) { pen.part(f, 'cyl', [0, 4.1, 2.6 + s * 0.8], [0.6, 2.8, 0.6], '#c89058', { rz: HALF }); }
              for (i = 0; i < 5; i++) { var u = (t * 0.7 + i / 5) % 1; pen.part(f, 'box', [(hash(i + k) - 0.5) * 3, 3.7 + u * 1.6, 2.8 + (hash(i * 3) - 0.5)], [0.14, 0.14, 0.14], WHITE, { a: 0.6 * (1 - u) }); }
            } else if (k < 4) {
              var push = 0.5 + 0.5 * Math.sin(t * 0.8 + k * 1.7);
              fr = person(pen, f, pose(base, { aimR: [-0.3, 1.0, 1.0 + push * 0.8], aimL: [0.4, 1.1, 1.4 + push * 0.6], lean: 0.1 + push * 0.12, ll: -0.2 * push, rl: 0.16 }));
              if (fr) { var g = child(f, [0, 3.2, 1.2 + push * 1.2], 0.05, 0, 0); pen.part(g, 'box', [0, 0, 0.4], [0.24, 0.24, 5.2], '#c89058'); pen.part(g, 'box', [0, 0, 3.4], [1.9, 0.16, 1.9], '#c89058'); pen.part(g, 'crescent', [0, 0.36, 3.4], [0.9, 1.5, 0.5], '#e09a4a', { rx: -HALF }); }
            } else {
              var bite = (t * 0.22) % 1, up = bite < 0.4 ? smooth(bite / 0.12) * smooth((0.4 - bite) / 0.1) : 0, who = near(ctx, p, 9);
              fr = person(pen, f, pose(base, { aimR: [-0.3 - (1 - up) * 0.8, 0.5 + up * 2.1, 1.2], la: who ? -2.6 : 0.1, lx: who ? 0.3 + Math.sin(t * 8) * 0.3 : 0.1, nod: -0.2 * up, twist: Math.sin(t * 1.2) * 0.06 }));
              if (fr) pen.part(fr.hand.r, 'crescent', [0, 0.3, 0.3], [0.7, 1.2, 0.4], '#e09a4a');
            }
          });
        }
      };
    });

    /* Tonight's crescents, hung from the beams to cool, turning. */
    Rigs.register('cn_mobile', function (spec) {
      var w = spec.w || 20, d = spec.d || 30;
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          for (var k = 0; k < 14; k++) {
            var side = k % 2 ? 1 : -1, x = side * (w * 0.26 + (k % 3) * 1.4), z = (k / 13 - 0.5) * d, l = 1.6 + ((k * 7) % 5) * 0.34, g = child(f, [x, 0, z], Math.sin(t * 0.9 + k) * 0.06, 0, Math.sin(t * 0.7 + k * 2) * 0.05);
            pen.part(g, 'box', [0, -l / 2, 0], [0.08, l, 0.08], '#e8dcc0');
            var m = child(g, [0, -l - 1.2, 0], 0, t * (0.4 + (k % 4) * 0.12) + k, 0), c = k % 5 === 0 ? WHITE : (k % 2 ? '#ffd88a' : '#ffe9b8');
            if (k % 4 === 3) { pen.part(m, 'cyl', [0, 0, 0], [2.2, 0.5, 2.2], c, { rx: HALF, m: 'neon' }); } else pen.part(m, 'crescent', [0, 0, 0], [1.5, 2.6, 0.6], c, { m: 'neon' });
          }
        }
      };
    });

    // ============================================================= the Archer
    /* The Archer: half horse, all boxes, cut out of the night; his left hand
       has the bow, laid flat so that you can step onto the arrow, and his right
       draws the string (the bow and the arrows are cn_arrow's to draw). */
    Rigs.register('cn_archer', function (spec) {
      return shining(0.42, {
        radius: 90,
        at: [spec.p[0], spec.p[1] + 24, spec.p[2]],
        draw: function (pen, t, ctx) {
          var f = frame(spec.p, spec.yaw, 1), hc = hammerAt(ctx, t), u = ((hc % 4.1) + 4.1) % 4.1, draw = u < 2.7 ? smooth((u - 0.945) / 1.08) : 0, kick = u >= 2.7 && u < 3.2 ? Math.sin((u - 2.7) * 24) * (3.2 - u) : 0;
          var c1 = '#5a3ad0', c2 = '#7a56f0', c3 = '#43309c', b = child(f, [0, 15 + Math.sin(t * 1.1) * 0.2, 0], kick * 0.05, 0, 0), k;
          // the horse of him: barrel, chest, rump, a tail that swishes
          hide(pen, b, [0, 0, -13], [9.4, 9.6, 19], c1); edge(pen, b, [0, 0, -13], [9.5, 9.7, 19.1], 2, 0.45);
          hide(pen, b, [0, 0.6, -1.6], [10, 11.4, 8], c2); hide(pen, b, [0, 0.4, -23.6], [10.4, 11, 7.6], c2);
          var g = child(b, [0, 4, -27], 0.7, 0, 0);
          for (k = 0; k < 6; k++) { g = child(g, [0, 0, -2.6], 0.16 + Math.sin(t * 1.3 - k * 0.5) * 0.09, Math.sin(t * 0.9 - k * 0.5) * 0.14, 0); hide(pen, g, [0, 0, 0], [3.0 - k * 0.24, 3.0 - k * 0.24, 3.2], k % 2 ? c3 : '#8a5aff'); }
          [[-3.4, 0.4, 0], [3.4, 0.4, 2.1], [-3.4, -23, 1.2], [3.4, -23, 3.3]].forEach(function (q, i) {
            var paw = i === 1 ? Math.max(0, Math.sin(t * 1.5)) * 0.5 : Math.sin(t * 0.6 + q[2]) * 0.04;
            var l = child(b, [q[0], -4, q[1]], -paw, 0, 0), n = child(l, [0, -7, 0], paw * 1.7, 0, 0);
            hide(pen, l, [0, -3.2, 0], [3.4, 8, 3.8], c2); hide(pen, n, [0, -3.6, 0], [2.4, 7.6, 2.8], c1);
            pen.part(n, 'box', [0, -8, 0.3], [3.2, 2.0, 3.8], GOLD, { m: 'metal' });
            twinkle(pen, point(n, [0, 0.4, 1.8]), 2.2, WHITE, 0.6 + 0.4 * Math.sin(t * 2 + i));
          });
          // and the rest: chest, a sash, the head -- faceless, like everybody's -- looking down the arrow
          var m = child(b, [0, 6, 0.6], -0.04 + draw * 0.05, 0.34 - draw * 0.22, 0);
          hide(pen, m, [0, 7, 0], [10.4, 14, 6.8], '#8a90ff'); edge(pen, m, [0, 7, 0], [10.5, 14, 6.9], 1, 0.4);
          pen.part(m, 'box', [0, 6.6, 0], [2.0, 15.4, 7.2], '#ff5ac8', { m: 'neon', rz: 0.62, a: 0.95 });
          hide(pen, m, [0, 14.6, 0], [14, 3.4, 7.2], '#9aa0ff');
          var h = child(m, [0, 17.4, 0.2], 0.12, 0.2 - draw * 0.1, 0);
          hide(pen, h, [0, 3.6, 0], [6.6, 7.0, 6.4], '#8a90ff'); hide(pen, h, [0, 6.8, -0.6], [7.4, 2.4, 7.4], c3); hide(pen, h, [0, 3.2, -3.4], [6.8, 6.4, 1.6], c3);
          pen.part(h, 'box', [0, 5.4, 0], [7.0, 0.9, 6.8], GOLD, { m: 'neon' });
          twinkle(pen, point(h, [0, 9.6, 0]), 4.4, GOLD, 0.7 + 0.3 * Math.sin(t * 2.2));
          // the quiver on his back
          pen.part(m, 'box', [2.6, 10, -4.8], [3.0, 12, 3.0], '#8a4a2a', { rz: -0.35 });
          for (k = 0; k < 4; k++) pen.part(child(m, [5.0 + (k % 2) * 0.9, 17 + (k > 1 ? 0.8 : 0), -4.8 + (k > 1 ? 0.8 : -0.2)], 0, 0, -0.35), 'box', [0, 0, 0], [0.8, 2.6, 0.2], k % 2 ? '#ff5a6a' : WHITE);
          // his arms: out along the bow, and back with the string
          var bow = spec.bow_p, limb = function (p, q, w, c) { pen.rod(p, q, w, c, { dec: 'cn_skin', dw: 1 }, 'box'); };
          var grip = [bow[0] + 0.6, bow[1] - 1.8, bow[2] + 1.6], hold = [bow[0] - 14.4 - draw * 2.6, bow[1] - 0.6, bow[2] + 2.8];
          var sl = point(m, [-7.6, 14.4, 0.4]), sr = point(m, [7.6, 14.4, 0.4]);
          var s1 = point(m, [-6.6, 14.2, 0.6]), e1 = [(s1[0] + grip[0]) / 2 + 2, (s1[1] + grip[1]) / 2 - 3.4, (s1[2] + grip[2]) / 2];
          limb(sr, [(sr[0] + grip[0]) / 2 + 1, (sr[1] + grip[1]) / 2 - 2.6, (sr[2] + grip[2]) / 2 + 1], 3.0, '#8a90ff'); limb([(sr[0] + grip[0]) / 2 + 1, (sr[1] + grip[1]) / 2 - 2.6, (sr[2] + grip[2]) / 2 + 1], grip, 2.6, '#9aa0ff');
          var e2 = [(sl[0] + hold[0]) / 2 - 2.4, (sl[1] + hold[1]) / 2 + 2.2, (sl[2] + hold[2]) / 2 + 1.4];
          limb(sl, e2, 3.0, '#8a90ff'); limb(e2, hold, 2.6, '#9aa0ff');
          pen.part(frame(grip, spec.yaw, 1), 'box', [0, 0, 0], [3.2, 2.6, 3.2], '#9aa0ff', { dec: 'cn_skin', dw: 1 });
          pen.part(frame(hold, spec.yaw, 1), 'box', [0, 0, 0], [2.4, 2.4, 2.4], '#9aa0ff', { dec: 'cn_skin', dw: 1 });
          [sl, sr, e2, point(b, [0, 6.4, -13]), point(b, [0, 6.4, -24])].forEach(function (p, i) { twinkle(pen, p, 3.6, i % 2 ? WHITE : GOLD, 0.65 + 0.35 * Math.sin(t * 1.9 + i * 2)); });
        }
      });
    });

    /* Somebody keeping the end of the dark path tidy: stardust, over the side. */
    Rigs.register('cn_sweeper', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          var u = (t % 8) / 8, there = u < 0.5 ? smooth(u / 0.5) : 1 - smooth((u - 0.5) / 0.5), f = frame([spec.p[0] + (there - 0.5) * 3.4, spec.p[1], spec.p[2]], Math.PI + 0.3, 1), s = Math.sin(t * 4.2);
          var fr = person(pen, f, { aimR: [-0.3 + s * 0.35, 1.0, 1.2], aimL: [0.4 + s * 0.3, 1.8, 1.1], lean: 0.18, twist: s * 0.16, ll: -0.14, rl: 0.14, nod: 0.25, hat: 'cap', hatColour: '#3a5ac8', kit: ['apron'], t: t });
          if (fr) {
            var a = fr.hand.l.p, tip = point(f, [-0.4 + s * 0.9, 0.35, 2.4]);
            pen.rod(a, tip, 0.18, '#8a5a34');
            var g = frame(tip, f.r ? Math.PI + 0.3 : 0, 1);
            for (var j = 0; j < 5; j++) pen.part(g, 'box', [(j - 2) * 0.32, -0.05, 0.1 + s * 0.1], [0.34, 0.7, 0.4], j % 2 ? '#e8c060' : '#d8a840');
          }
          for (var k = 0; k < 16; k++) {
            var v = (t * 0.6 + hash(k)) % 1, p = point(f, [(hash(k * 3) - 0.5) * 3, 0.3 + v * 0.8 - v * v * 3.4, 2.6 + v * 5]);
            pen.part(frame(p, k + t * 3, 1), 'box', [0, 0, 0], [0.26, 0.26, 0.26], k % 3 ? GOLD : WHITE, { m: 'neon', a: 1 - v });
          }
        }
      };
    });

    // ========================================================== the Pole Star
    /* The Pole Star: eight points of light, two of them long, a halo that
       breathes, and little stars about it like birds. */
    Rigs.register('cn_polestar', function (spec, ctx) {
      var R = spec.r || 9, flare = -99, last = 0;
      return {
        radius: 300,
        event: function (kind, msg) {
          if (kind === 'cp' && msg && msg.finish) { flare = last; if (ctx && ctx.sound) ctx.sound('cn_chord', spec.p, 0.8); }
        },
        draw: function (pen, t) {
          last = t;
          var since = t - flare, hot = since >= 0 && since < 3 ? Math.exp(-since * 1.2) : 0;
          var o = spec.p, b = 1 + 0.06 * Math.sin(t * 1.7) + hot * 0.5, f = frame(o, t * 0.12, 1), k;
          glow(pen, o, R * 11 * b, 'cn_halo'); glow(pen, o, R * 6, 'cn_puff_blue');
          pen.part(f, 'sph', [0, 0, 0], [R * 0.7 * b, R * 0.7 * b, R * 0.7 * b], '#ffffff', { m: 'neon' });
          for (k = 0; k < 4; k++) {
            var g = child(f, [0, 0, 0], 0, k * Math.PI / 4, 0);
            pen.part(g, 'sparkle', [0, 0, 0], [R * 3.6 * b * (k % 2 ? 0.62 : 1), R * 4.4 * b * (k % 2 ? 0.55 : 1), R * 0.7], k % 2 ? '#ffe9a8' : '#ffffff', { m: 'neon' });
          }
          for (k = 0; k < 12; k++) {
            var a = t * (0.3 + (k % 3) * 0.12) + k * 0.7, r = R * (1.7 + (k % 4) * 0.35 + hot * 2);
            twinkle(pen, [o[0] + Math.cos(a) * r, o[1] + Math.sin(a * 1.7 + k) * R * 0.8, o[2] + Math.sin(a) * r], 1.8, k % 3 ? WHITE : GOLD, 0.6 + 0.4 * Math.sin(t * 4 + k));
          }
          // somebody is home: a ring of light goes out over the whole sky
          if (hot > 0.03) for (k = 0; k < 40; k++) { var q = k / 40 * TAU, d = 10 + since * 46; pen.part(frame([o[0] + Math.cos(q) * d, o[1] - 20 + since * 6, o[2] + Math.sin(q) * d], t * 3 + k, 1), 'box', [0, 0, 0], [1.2, 1.2, 1.2], k % 2 ? GOLD : WHITE, { m: 'neon', a: hot }); }
          // its light, down to the floor under it
          pen.part(frame(o, 0, 1), 'cyl', [0, -R * 2.3, 0], [2.0 * b, R * 1.5, 2.0 * b], '#dff0ff', { m: 'neon', a: 0.24 });
        }
      };
    });

    /* The two who look after it: one with a cloth on a long pole, one with a
       flag for whoever comes in. */
    Rigs.register('cn_keepers', function (spec) {
      return {
        radius: 20,
        draw: function (pen, t, ctx) {
          var who = near(ctx, [0, 0, 0].map(function (_, i) { return spec.p[i]; }), 16);
          spec.at_path.forEach(function (p, k) {
            var f = frame(p, spec.yaws[k], 1);
            if (k === 0) {
              var w = Math.sin(t * 3) * 0.3, fr = person(pen, f, { aimR: [-0.3, 2.6, 0.9], aimL: [0.5, 1.9, 1.0], nod: -0.4, lean: -0.06, hat: 'cap', hatColour: '#3a5ac8', kit: ['apron'], t: t });
              if (fr) { var tip = point(f, [0.4 + w * 1.6, 11.6, 1.4]); pen.rod(fr.hand.l.p, tip, 0.16, '#8a5a34'); pen.part(frame(tip, spec.yaws[k] + w, 1), 'box', [0, 0.1, 0], [1.5, 1.1, 0.5], '#ffffff'); twinkle(pen, [tip[0], tip[1] + 1.2, tip[2]], 1.4 + Math.abs(w) * 2, GOLD, 1); }
            } else {
              person(pen, f, pose(who && Man() ? Man().cheer(t, 2) : (Man() ? Man().idle(t, 3) : {}), { hat: 'tophat', hatColour: '#2a2a5a', band: GOLD, kit: ['scarf', 'tie'], hold: 'flag', holdColour: GOLD, t: t }));
            }
          });
        }
      };
    });

    /* The trails: every star of the sky drawn out into an arc round the Pole,
       as if the night had been left open too long -- a dome of them, turning. */
    Rigs.register('cn_trails', function (spec) {
      var arcs = [], cs = ['#ffffff', '#bfe0ff', '#ffe0a0', '#ffc0e4', '#c8b8ff', '#b8fff0'].map(rgb), n = 0;
      for (var j = 0; j < 17; j++) {
        var r = 15 + j * 7.6 + hash(j) * 2, k, count = 3 + (j % 3);
        for (k = 0; k < count; k++) {
          var a0 = hash(j * 7 + k * 3) * TAU, len = 0.45 + hash(j * 5 + k) * 1.15, seg = Math.max(3, Math.ceil(len * r / 12));
          for (var i = 0; i < seg; i++) arcs.push([r, a0 + len * (i + 0.5) / seg, len / seg * r * 1.04, cs[(j * 2 + k) % 6], 0.34 + 0.5 * i / seg, i === seg - 1, n++]);
        }
      }
      return {
        radius: 400,
        draw: function (pen, t) {
          var o = spec.p, spin = t * 0.055;
          for (var i = 0; i < arcs.length; i++) {
            var q = arcs[i], a = q[1] + spin, r = q[0], y = 44 - r * r / 330 + Math.sin(t * 0.5 + r * 0.1) * 0.6, ca = Math.cos(a), sa = Math.sin(a), at = [o[0] + ca * r, o[1] + y, o[2] + sa * r];
            if (unseen(pen, at, q[2] * 0.6 + 3)) continue;
            pen.r.pushRaw('box', at[0], at[1], at[2], 0, -a, 0, 0.3 + r * 0.003, 0.3 + r * 0.003, q[2], q[3], q[4], 0, 2, 0, null);
            if (q[5]) twinkle(pen, [o[0] + Math.cos(a + q[2] / r * 0.55) * r, o[1] + y, o[2] + Math.sin(a + q[2] / r * 0.55) * r], 1.8 + r * 0.012, WHITE, 0.8);
          }
        }
      };
    });
  }

  // ============================================================== machines
  /* The browser's half of the course's own machines -- the same sums as
     app/game/worlds/area_rules/sky_sprint/constellations.py -- and how they
     and the stock ones it uses look. */
  if (SM && Rigs) {
    var phase = SM.phase, keyed = SM.keyed, mod = SM.mod, of = SM.of;
    var play = function (ctx, name, at, vol) { if (ctx && ctx.sound) ctx.sound(name, at, vol); };
    var where = function (ctx, msg) { return ctx && ctx.playerPos ? ctx.playerPos(msg.id) : null; };
    var part = function (pen, f, kind, at, size, colour, o) { pen.part(f, kind, at, size, colour, o); };
    /* How something looks that shines by itself, ``k`` of the way. */
    var glowing = function (k, draw) { return function (pen, m, t, ctx) { lit(pen, k, function () { draw(pen, m, t, ctx); }); }; };
    /* ... and every look is as sparing as the rigs are. */
    var look = function (name, how) {
      if (typeof how === 'function') how = { draw: how };
      var draw = how.draw;
      how.draw = function (pen, m, t, ctx) { sparing(pen, function () { draw.call(how, pen, m, t, ctx); }); };
      SM.look(name, how);
    };

    // -------------------------------------------------------------- the yawn
    var YAWN = [[0, 1], [0.62, 1], [0.74, 0], [0.9, 0], [1, 1]];
    SM.register('cn_jaws', {
      clock: 'hammer',
      init: function (m) { m.bodies = 1; },
      gape: function (m, t) { return keyed(YAWN, phase(t, m.s.period, m.s.ph)); },
      pose: function (m, k, t) {
        var s = m.s, low = s.down + (s.up - s.down) * this.gape(m, t);
        return low > s.down + 0.6 ? null : [s.p[0], s.p[1] + low, s.p[2], 0];
      },
      shapes: function (m) { return [[0, 0, m.s.w, m.s.d, 0, m.s.th]]; },
      touch: function (m, body, t) {
        var s = m.s, pos = body.pos, mem = of(body, m), x = s.p[0], y = s.p[1], z = s.p[2];
        var inside = Math.abs(pos[0] - x) < s.w / 2 + 0.6 && Math.abs(pos[2] - z) < s.d / 2 + 0.6 && -1 < pos[1] - y && pos[1] - y < 9;
        if (!inside) { mem.in = false; return null; }
        var u = phase(t, s.period, s.ph);
        if (u >= 0.62 && u < 0.9) {
          var way = pos[0] < x + 1.5 ? -1 : 1, fx = { fling: [way * 27, 9, 0, 0.42], legs: 0 };
          if ((mem.spat === undefined ? -99 : mem.spat) < t - 2) fx.e = 'spat';
          mem.spat = t;
          return fx;
        }
        if (!mem.in) { mem.in = true; return { tally: 'm_cn_yawned' }; }
        return null;
      },
      heard: function (m, e, msg, ctx) {
        if (e !== 'spat') return;
        play(ctx, 'cn_chomp', where(ctx, msg), 0.9);
        if (msg.me && ctx.toast) ctx.toast('The Bear shut its mouth on you! Wait for the yawn', 'bad');
      }
    });
    look('cn_jaws', { draw: glowing(0.3, function (pen, m, t, ctx) {
      // the snout: hinged deep in the head, so it lifts as well as tips
      var s = m.s, open = SM.KINDS.cn_jaws.gape(m, t), f = frame([s.p[0] + 33, s.p[1] + 10, s.p[2]], 0, 1), g = child(f, [0, 0, 0], 0, 0, -0.41 * open), k;
      hide(pen, g, [-32.4, -3.5, 0], [19.4, 9, 16], BEAR_L);
      edge(pen, g, [-32.4, -3.5, 0], [19.4, 9, 16.1], 0, 0.4); edge(pen, g, [-32.4, -3.5, 0], [19.4, 9, 16.1], 2, 0.4); edge(pen, g, [-32.4, -3.5, 0], [19.4, 9, 16.1], 1, 0.4);
      hide(pen, g, [-29, 2.2, 0], [12, 2.6, 9], '#7a90ff');
      part(pen, g, 'box', [-42.6, 0.4, 0], [3.4, 4.2, 6.4], INK); part(pen, g, 'box', [-43.6, 2.0, 0], [1.6, 0.8, 4.4], '#5a5e9a');
      [-1, 1].forEach(function (q) { part(pen, g, 'box', [-44.4, 0.2, q * 1.6], [0.3, 1.2, 1.2], ROSE, { m: 'neon' }); });
      part(pen, g, 'box', [-32.6, -8.1, 0], [18, 0.5, 14.6], ROSE);
      [-1, 1].forEach(function (q) {
        part(pen, g, 'box', [-40.6, -9.4, q * 6.7], [1.5, 2.8, 1.5], IVORY);
        for (k = 0; k < 3; k++) part(pen, g, 'box', [-36.6 + k * 4.2, -8.9, q * 6.9], [1.7, 1.6, 1.2], IVORY);
        part(pen, g, 'box', [-41.4, -8.7, q * 2.2], [0.8, 1.0, 1.8], IVORY);
      });
      // how much longer it will hold: a row of stars along its lip going out
      var x = phase(t, s.period, s.ph), left = x < 0.62 ? 1 - x / 0.62 : 0;
      for (k = 0; k < 7; k++) part(pen, g, 'star', [-42.3, -6.4, (k - 3) * 1.9], [1.3, 1.3, 0.4], k / 7 < left ? GOLD : '#4a3a7a', { ry: -HALF, m: k / 7 < left ? 'neon' : undefined });
      var beat = Math.floor(t / s.period + 0.38);
      if (m.st.shut !== beat) { if (m.st.shut !== undefined) play(ctx, 'cn_yawn', s.p, 0.6); m.st.shut = beat; }
    }) });

    // --------------------------------------------------------- the heartbeat
    SM.register('cn_pulse', {
      clock: 'beat',
      rings: function (m, t) {
        var s = m.s, u = phase(t, s.period, s.ph) * s.period;
        return [0, s.gap].map(function (wait) { var r = s.v * (u - wait); return r >= s.r0 && r <= s.r1 ? r : -1; });
      },
      touch: function (m, body, t) {
        var s = m.s, pos = body.pos, mem = of(body, m), dx = pos[0] - s.p[0], dz = pos[2] - s.p[2], d = Math.hypot(dx, dz), R = this.rings(m, t);
        for (var i = 0; i < 2; i++) {
          if (R[i] < 0 || Math.abs(d - R[i]) > 1) { if (mem.over === i) mem.over = null; continue; }
          if (pos[1] - s.p[1] < 1.3) {
            if (d < 1e-3) { dx = 1; dz = 0; d = 1; }
            return { knock: [dx / d, dz / d, 27, 13], e: 'beat' };
          }
          if (mem.over !== i) { mem.over = i; return { tally: 'm_cn_skipped' }; }
        }
        return null;
      },
      heard: function (m, e, msg, ctx) { if (e === 'beat') play(ctx, 'cn_lub', where(ctx, msg), 1.0); }
    });
    look('cn_pulse', { draw: function (pen, m, t, ctx) {
      var s = m.s, u = phase(t, s.period, s.ph) * s.period, h = [s.p[0], s.p[1] + 10, s.p[2]], k;
      var soon = clamp((u - s.period + 0.5) / 0.5, 0, 1), b = 1 + 0.26 * Math.exp(-u * 8) + (u > s.gap ? 0.2 * Math.exp(-(u - s.gap) * 8) : 0) - 0.1 * soon;
      var f = frame(h, t * 0.35, 1);
      glow(pen, h, 24 * b, 'cn_puff_pink');
      for (k = 0; k < 2; k++) part(pen, child(f, [0, 0, 0], 0, k * HALF, 0), 'heart', [0, 0.2, 0], [7.6 * b, 7.4 * b, 3.0 * b], k ? '#ff5a7a' : '#ff3a62', { m: 'neon' });
      for (k = 0; k < 2; k++) part(pen, child(f, [0, 0.4, 0], 0, k * HALF, 0), 'star', [0, 0, 0], [4.6 * b, 4.6 * b, 3.5 * b], '#ffe0b0', { m: 'neon' });
      // what it hangs by: gold threads to the ribs, each beat running out along them
      [[-8, 3.4, -7], [-8, 3.4, 7], [8, 3.4, -7], [8, 3.4, 7], [0, 4, 0]].forEach(function (q, i) {
        var to = [h[0] + q[0], h[1] + q[1], h[2] + q[2]], v = clamp(u * 1.6, 0, 1);
        pen.rod(h, to, 0.3, '#ff9a8a', { m: 'neon' }, 'box');
        if (v < 1) part(pen, frame([h[0] + q[0] * v, h[1] + q[1] * v, h[2] + q[2] * v], i, 1), 'box', [0, 0, 0], [0.9, 0.9, 0.9], '#fff0d0', { m: 'neon' });
      });
      // the floor lights as they go by, tile by tile
      var y = s.p[1], R = SM.KINDS.cn_pulse.rings(m, t), i, j;
      for (i = 0; i < 9; i++) for (j = 0; j < 4; j++) {
        var tx = s.rect[0] + 2 + i * 4, tz = s.rect[2] + 2 + j * 4, d = Math.hypot(tx - s.p[0], tz - s.p[2]), al = 0;
        for (k = 0; k < 2; k++) if (R[k] >= 0) al = Math.max(al, Math.exp(-(d - R[k]) * (d - R[k]) / 7) * (k ? 0.45 : 0.62));
        if (al > 0.05) pen.r.pushRaw('box', tx, y + 0.1, tz, 0, 0, 0, 3.7, 0.05, 3.7, rgb((i + j) % 2 ? '#ff6ab0' : '#ffa0d0'), al, 0, 2, 0, null);
      }
      // the rings themselves, as far as the walls let them
      R.forEach(function (r, i) {
        if (r < 0) return;
        var n = Math.max(12, Math.round(r * 2.6));
        for (k = 0; k < n; k++) {
          var a = k / n * TAU, x = s.p[0] + Math.cos(a) * r, z = s.p[2] + Math.sin(a) * r;
          if (x < s.rect[0] + 0.4 || x > s.rect[1] - 0.4 || z < s.rect[2] + 0.4 || z > s.rect[3] - 0.4) continue;
          pen.r.pushRaw('box', x, y + 0.6, z, 0, -a, 0, 0.7, 1.2, TAU * r / n * 1.05, rgb(i ? '#ff9ac0' : '#ff4a78'), 1, 0, 2, 0, null);
          pen.r.pushRaw('box', x, y + 0.09, z, 0, -a, 0, 2.6, 0.06, TAU * r / n * 1.05, rgb('#ff8ab0'), 0.4, 0, 2, 0, null);
        }
      });
      if (soon > 0 || u < 0.2) part(pen, frame([s.p[0], y + 0.12, s.p[2]], 0, 1), 'torus', [0, 0, 0], [s.r0 * 2, 0.8, s.r0 * 2], '#ffd86a', { m: 'neon', a: 0.4 + 0.5 * soon });
      part(pen, frame([s.p[0], y + 0.1, s.p[2]], 0, 1), 'cyl', [0, 0, 0], [s.r0 * 2 - 0.6, 0.06, s.r0 * 2 - 0.6], '#ff5a8a', { m: 'neon', a: 0.22 });
      var beat = Math.floor((t + (s.ph || 0)) / s.period);
      if (m.st.lub !== beat) { m.st.lub = beat; m.st.dub = false; play(ctx, 'cn_lub', h, 0.55); }
      if (!m.st.dub && u > s.gap) { m.st.dub = true; play(ctx, 'cn_dub', h, 0.45); }
    } });

    // ------------------------------------------------------------- the swans
    SM.register('cn_swan', SM.KINDS.mover);
    look('cn_swan', { draw: glowing(0.55, function (pen, m, t, ctx) {
      var mover = SM.KINDS.mover, k;
      for (k = 0; k < m.bodies; k++) {
        var at = SM.pose(m, k, t);
        if (!at || unseen(pen, at, 26)) continue;
        var fine = pen.away(at) < 130;
        var here = mover.place(m, k, t), v = mod(mover.place(m, k, t + 0.1) - here, m.len) * 10, off = 99, f = frame([at[0], at[1], at[2]], at[3], 1), i;
        // (its wings are in before it is alongside, and out again once it is clear)
        m.s.plan.forEach(function (r) { if (r[2] === r[3]) { var d = Math.abs(here - r[2]); off = Math.min(off, d, m.len - d); } });
        var fly = SM.smooth((off - 9) / 15);
        var beat = Math.sin(t * 4.0 + k * 1.7), C1 = '#dfe8ff', C2 = '#b8c8ff', C3 = '#8ea2f4';
        // the back you stand on
        [[-5.4, 5.6], [0, 7], [5, 5.6]].forEach(function (q, j) { part(pen, f, 'box', [0, -0.7, q[0]], [q[1], 1.4, q[1]], j === 1 ? '#f2f6ff' : C1, { st: 1 }); });
        part(pen, f, 'star', [0, 0.05, 0], [4.6, 4.6, 0.1], GOLD, { rx: -HALF, m: 'neon' });
        // the body under it, breast and tail
        hide(pen, f, [0, -3.1, 0], [6.6, 3.6, 15.4], C2); hide(pen, f, [0, -5.5, 0.6], [4.6, 1.6, 11.6], C3);
        hide(pen, f, [0, -2.4, 8.2], [5.0, 3.4, 2.4], C1);
        for (i = 0; i < 3; i++) hide(pen, child(f, [0, -1.0 - i * 0.7, -8.0 - i * 1.3], 0.34 + i * 0.1, 0, 0), [0, 0, 0], [5.0 - i * 1.2, 0.8, 4.0], i % 2 ? C2 : C1);
        // the neck: up, over and forward, never quite still
        var n = child(f, [0, -1.6, 8.6], -0.95 + 0.1 * fly, 0, 0), bend = [0.0, -0.24, -0.2, -0.05, 0.16, 0.44, 0.62], line0 = [point(f, [0, -1.6, -8.6]), point(f, [0, 0.6, 0]), point(n, [0, 0, 0])];
        for (i = 0; i < 7; i++) {
          n = child(n, [0, 0, i ? 1.9 : 0.4], bend[i] * (1 - 0.25 * fly) + Math.sin(t * 1.3 + i * 0.5 + k) * 0.03, Math.sin(t * 0.7 + i * 0.4 + k) * 0.05, 0);
          if (fine || i % 2 === 0) hide(pen, n, [0, 0, 0.9], [2.0 - i * 0.1, 2.0 - i * 0.1, fine ? 2.3 : 4.2], i % 2 ? C1 : '#f2f6ff');
          if (fine && i % 3 === 2) line0.push(point(n, [0, 1.2, 0.9]));
        }
        var h = child(n, [0, 0, 2.2], 0.42, Math.sin(t * 0.5 + k * 2) * 0.35, 0);
        part(pen, h, 'box', [0, 0.1, 0.6], [1.9, 1.8, 2.4], '#ffffff'); part(pen, h, 'box', [0, -0.25, 2.5], [1.1, 0.8, 1.9], '#ffb020', { m: 'neon' });
        part(pen, h, 'box', [0, 0.3, 1.85], [1.2, 0.9, 0.5], INK);
        [-1, 1].forEach(function (s) { part(pen, h, 'box', [s * 0.97, 0.35, 0.9], [0.08, 0.4, 0.4], INK); });
        line0.push(point(h, [0, 1.3, 0.6]));
        // the wings: out and beating on the way, let down against its sides at a stop
        [-1, 1].forEach(function (s) {
          var fold = 1 - fly, a = (0.16 + beat * 0.5) * fly - 0.3 * fold, w = child(f, [s * (3.2 + fold * 0.3), -1.7, 0.6 + fold * 3.4], 0, s * 1.36 * fold, s * a);
          hide(pen, w, [s * 3.7, 0, 0], [7.6, 0.8, 8.4], C1); part(pen, w, 'box', [s * 3.7, 0.1, 4.3], [7.7, 0.4, 0.4], GOLD, { m: 'neon' });
          var o = child(w, [s * (7.4 - fold * 1.2), fold * 0.9, -0.5], 0, -s * 2.5 * fold, s * ((Math.sin(t * 4.0 + k * 1.7 - 0.9) * 0.44 - 0.1) * fly + 0.1 * fold));
          hide(pen, o, [s * 3.2, 0, 0], [6.6, 0.6, 6.8], C2); part(pen, o, 'box', [s * 3.2, 0.1, 3.5], [6.7, 0.36, 0.36], GOLD, { m: 'neon' });
          if (!fine) return;
          for (var j = 0; j < 4; j++) part(pen, o, 'box', [s * (6.6 - j * 0.3), -0.04 * j, 2.4 - j * 1.7], [3.4 - j * 0.3, 0.34, 1.5], j % 2 ? C1 : '#ffffff', { ry: s * (0.12 + j * 0.13) });
          for (j = 0; j < 4; j++) part(pen, w, 'box', [s * (1.2 + j * 1.8), -0.1, -4.9], [1.6, 0.4, 2.4], j % 2 ? C2 : '#ffffff');
          twinkle(pen, point(o, [s * 7.4, 0.6, 1.4]), 2.8, WHITE, 0.7 + 0.3 * Math.sin(t * 3 + s)); twinkle(pen, point(w, [s * 6.8, 0.8, 1.6]), 1.8, GOLD, 0.7 + 0.3 * Math.sin(t * 2.6 + s));
        });
        if (fine) for (i = 1; i < line0.length; i++) pen.rod(line0[i - 1], line0[i], 0.2, GOLD, { m: 'neon' }, 'box');
        line0.forEach(function (p, j) { if (j !== 1) twinkle(pen, p, 1.9, WHITE, 0.6 + 0.4 * Math.sin(t * 2.2 + j + k)); });
        // stardust in its wake, and a lamp that says when it is down
        for (i = 0; i < (fine ? 12 : 5) * fly; i++) { var u = (t * 0.8 + i / 12) % 1; part(pen, f, 'box', [(hash(i + k * 7) - 0.5) * 9, -2 + (hash(i * 3) - 0.5) * 3, -9 - u * 16], [0.4, 0.4, 0.4], i % 3 ? WHITE : GOLD, { m: 'neon', a: (1 - u) * 0.9 }); }
        var down = v < 0.2;
        part(pen, f, 'box', [0, 0.14, 5.9], [2.2, 0.12, 0.7], down ? '#5aff9a' : '#ff7a5a', { m: 'neon' });
        if (m.st['d' + k] !== down) { if (down && m.st['d' + k] !== undefined) play(ctx, 'cn_swan', f.p, 0.5); m.st['d' + k] = down; }
      }
    }), heard: function (m, e, msg, ctx) { if (e === 'ride' && msg.me) { play(ctx, 'cn_swan', where(ctx, msg), 0.7); return true; } return false; } });

    // ------------------------------------------------------------ the Scales
    SM.register('cn_scales', {
      clock: 'hammer',
      init: function (m) { m.bodies = 2; m.st.tilt = 0; m.st.load = [0, 0]; m.st.at = null; },
      /* Between two words from the server it goes on settling by itself. */
      tilt: function (m, t) {
        if (m.st.at === null) return 0;
        var a = m.st.load[0], b = m.st.load[1], want = a || b ? clamp(a - b, -1, 1) : 0, step = m.s.rate * (a || b ? 1 : 0.3) * clamp(t - m.st.at, 0, 1.5);
        return m.st.tilt + clamp(want - m.st.tilt, -step, step);
      },
      pose: function (m, k, t) {
        var s = m.s;
        return [s.p[0], s.y + s.swing * (k === 0 ? -1 : 1) * this.tilt(m, t), s.p[2] + s.arm * (k === 0 ? 1 : -1), 0];
      },
      shapes: function (m) {
        var r = m.s.r;
        return [[0, 0, r * 2, r * 1.1, -0.9, 0], [0, 0, r * 1.1, r * 2, -0.9, 0], [0, 0, r * 1.62, r * 1.62, -0.9, 0]];
      },
      snap: function (m, data) {
        if (!data) return;
        m.st.tilt = data[0]; m.st.load = [data[1], data[2]]; m.st.at = m.course.T[m.clock];
      },
      heard: function (m, e, msg, ctx) { if (e === 'ride') play(ctx, 'cn_pan', where(ctx, msg), msg.me ? 0.9 : 0.5); }
    });
    look('cn_scales', { draw: glowing(0.55, function (pen, m, t) {
      var s = m.s, kind = SM.KINDS.cn_scales, tilt = kind.tilt(m, t), top = s.p[1], f = frame([s.p[0], top, s.p[2]], 0, 1), k;
      var ang = Math.asin(clamp(s.swing * tilt / s.arm, -1, 1)), beam = child(f, [0, 0, 0], ang, 0, 0);
      // the ring it hangs by, the pointer, the beam with a star at each end
      part(pen, f, 'torus', [0, 2.0, 0], [3.2, 2.4, 3.2], GOLD, { rx: HALF, m: 'metal' });
      part(pen, f, 'box', [0, -1.6, 0], [1.6, 4.6, 1.0], BRASS, { m: 'metal' });
      part(pen, beam, 'box', [0, 0, 0], [1.3, 1.5, s.arm * 2], '#ffcf5a', { m: 'metal' });
      part(pen, beam, 'box', [0, 0.9, 0], [0.5, 0.4, s.arm * 1.9], GOLD, { m: 'neon' });
      part(pen, beam, 'box', [0, 0, 0], [2.6, 2.6, 2.6], BRASS, { m: 'metal', rx: 0.785 });
      part(pen, beam, 'box', [1.0, -3.4, 0], [0.3, 6.0, 0.5], '#ff5a5a', { m: 'neon' });
      for (k = -3; k <= 3; k++) part(pen, child(f, [0.9, 0, 0], k * 0.13, 0, 0), 'box', [0, -6.6, 0], [0.24, k ? 0.8 : 1.5, 0.24], k ? WHITE : GOLD, { m: 'neon' });
      [0, 1].forEach(function (i) {
        var at = SM.pose(m, i, t), g = frame([at[0], at[1], at[2]], 0, 1), end = point(beam, [0, 0, (i ? -1 : 1) * s.arm]), heavy = m.st.load && m.st.load[i] > 0;
        part(pen, frame(end, t, 1), 'star', [0, 0, 0], [2.6, 2.6, 0.9], WHITE, { m: 'neon' });
        // the chains, link by link
        for (var c = 0; c < 4; c++) {
          var a = c * HALF + Math.PI / 4, rim = point(g, [Math.cos(a) * s.r * 0.96, 0.4, Math.sin(a) * s.r * 0.96]);
          pen.rod(rim, end, 0.16, '#e8c870', { m: 'metal' });
          for (var q = 1; q < 7; q++) part(pen, frame([rim[0] + (end[0] - rim[0]) * q / 7, rim[1] + (end[1] - rim[1]) * q / 7, rim[2] + (end[2] - rim[2]) * q / 7], q, 1), 'box', [0, 0, 0], [0.44, 0.44, 0.44], GOLD, { m: 'metal' });
        }
        // the pan: a gold dish, a star in it, a lamp round the rim for who is winning
        part(pen, g, 'cyl', [0, -0.45, 0], [s.r * 2, 0.9, s.r * 2], '#ffcf5a', { m: 'metal' });
        part(pen, g, 'cyl', [0, 0.04, 0], [s.r * 1.8, 0.08, s.r * 1.8], '#fff0c0');
        part(pen, g, 'star', [0, 0.12, 0], [s.r * 1.2, s.r * 1.2, 0.1], i ? '#5a8aff' : '#ff6a8a', { rx: -HALF, m: 'neon' });
        part(pen, g, 'torus', [0, 0.02, 0], [s.r * 2.06, 1.2, s.r * 2.06], heavy ? '#ff7a5a' : '#8affc0', { m: 'neon' });
        part(pen, g, 'cyl', [0, -1.3, 0], [s.r * 1.6, 0.9, s.r * 1.6], BRASS, { m: 'metal' }); part(pen, g, 'cyl', [0, -2.1, 0], [s.r * 1.0, 0.9, s.r * 1.0], BRASS_D, { m: 'metal' });
        part(pen, g, 'gem', [0, -3.6, 0], [1.6, 2.4, 1.6], i ? '#5ad0ff' : '#ff8ab0', { rx: Math.PI, m: 'neon' });
      });
    }) });

    // ------------------------------------------------------- the moon's phases
    var WAX = [[0, 0], [0.05, 0], [0.3, 1], [1, 1]], WANE = [[0, 0], [0.66, 0], [0.92, 1], [1, 1]], BANDS = 7;
    SM.register('cn_phase', {
      clock: 'hammer',
      init: function (m) { m.bodies = m.s.moons.length; },
      lit: function (m, k, t) {
        var x = phase(t, m.s.period, (m.s.ph || 0) - k * m.s.lag);
        return [1 - 2 * keyed(WAX, x), 1 - 2 * keyed(WANE, x)];
      },
      pose: function (m, k, t) {
        var l = this.lit(m, k, t), q = m.s.moons[k];
        return l[1] - l[0] < 0.02 ? null : [q[0], q[1], q[2], 0];
      },
      shapes: function (m, k, t) {
        var r = m.s.r, l = this.lit(m, k, t), deep = 2 * r / BANDS, out = [];
        for (var i = 0; i < BANDS; i++) {
          var u = -1 + (2 * i + 1) / BANDS;
          if (l[0] - 1e-9 <= u && u <= l[1] + 1e-9) out.push([0, u * r, 2 * r * Math.sqrt(1 - u * u * 0.9), deep, -m.s.h, 0]);
        }
        return out;
      },
      heard: function (m, e, msg, ctx) { if (e === 'ride') play(ctx, 'cn_moon', where(ctx, msg), msg.me ? 0.8 : 0.4); }
    });
    look('cn_phase', { draw: glowing(0.62, function (pen, m, t) {
      var s = m.s, r = s.r, kind = SM.KINDS.cn_phase, deep = 2 * r / BANDS;
      s.moons.forEach(function (q, k) {
        var f = frame(q, 0, 1), l = kind.lit(m, k, t), full = clamp((l[1] - l[0]) / 2, 0, 1), i;
        glow(pen, [q[0], q[1] - 1, q[2]], r * (3.2 + 2.6 * full), 'cn_halo');
        // the dark of it: only a ghost, with the edge drawn in
        part(pen, f, 'cyl', [0, -s.h / 2, 0], [r * 2, s.h * 0.8, r * 2], '#2a2f78', { a: 0.35 });
        part(pen, f, 'torus', [0, -s.h / 2, 0], [r * 2.1, 0.7, r * 2.1], '#8a94f0', { m: 'neon', a: 0.55 });
        for (i = 0; i < BANDS; i++) {
          var u = -1 + (2 * i + 1) / BANDS;
          if (u < l[0] - 1e-9 || u > l[1] + 1e-9) continue;
          var w = 2 * r * Math.sqrt(1 - u * u * 0.9);
          part(pen, f, 'box', [0, -s.h / 2, u * r], [w, s.h, deep + 0.02], i % 2 ? '#fff6d8' : '#f6e8bc', { st: 1 });
          part(pen, f, 'box', [0, -s.h - 0.3, u * r], [w * 0.8, 0.6, deep + 0.02], '#d8c898');
          [[-0.45, 0.24, 1.5], [0.3, -0.5, 1.1], [0.4, 0.5, 1.3], [-0.3, -0.36, 0.9]].forEach(function (c) {
            if (Math.abs(c[1] - u) < 1 / BANDS) part(pen, f, 'cyl', [c[0] * r, 0.04, c[1] * r], [c[2], 0.1, c[2]], '#d8c898');
          });
        }
        // the line between night and day, bright, so that you can see it coming
        if (full > 0.02 && full < 0.98) {
          var x = l[0] > -0.98 ? l[0] : l[1], z = clamp(x, -0.99, 0.99) * r;
          part(pen, f, 'box', [0, 0.12, z], [2 * r * Math.sqrt(1 - x * x * 0.9), 0.24, 0.3], l[0] > -0.98 ? '#8affc0' : '#ff8a6a', { m: 'neon' });
        }
        for (i = 0; i < 4; i++) { var a = t * 0.5 + i * HALF + k; twinkle(pen, point(f, [Math.cos(a) * r * 1.25, -0.6, Math.sin(a) * r * 1.25]), 1.0, WHITE, 0.5 + 0.5 * Math.sin(t * 3 + i)); }
      });
    }) });

    // -------------------------------------------------------------- the arrow
    SM.register('cn_arrow', {
      clock: 'hammer',
      init: function (m) {
        var a = m.s.a, b = m.s.b, d = Math.hypot(b[0] - a[0], b[2] - a[2]);
        m.bodies = m.s.n; m.ux = (b[0] - a[0]) / d; m.uz = (b[2] - a[2]) / d;
      },
      since: function (m, k, t) { return mod(t + (m.s.ph || 0) + k * m.s.period / m.bodies, m.s.period); },
      back: function (m, u) { return m.s.back * SM.smooth((u - m.s.hold * 0.35) / (m.s.hold * 0.4)); },
      pose: function (m, k, t) {
        var s = m.s, a = s.a, b = s.b, u = this.since(m, k, t);
        if (u < s.hold) { var q = this.back(m, u); return [a[0] - m.ux * q, a[1], a[2] - m.uz * q, 0]; }
        u -= s.hold;
        if (u < s.fly) {
          var f = u / s.fly, x0 = a[0] - m.ux * s.back, z0 = a[2] - m.uz * s.back;
          return [x0 + (b[0] - x0) * f, a[1] + (b[1] - a[1]) * f + 4 * s.arc * f * (1 - f), z0 + (b[2] - z0) * f, 0];
        }
        return u < s.fly + s.stick ? [b[0], b[1], b[2], 0] : null;
      },
      heard: function (m, e, msg, ctx) { if (e === 'ride' && msg.me) play(ctx, 'sm_board', where(ctx, msg), 0.6); }
    });
    look('cn_arrow', { draw: glowing(0.35, function (pen, m, t, ctx) {
      var s = m.s, kind = SM.KINDS.cn_arrow, L = s.size[0], W = s.size[2], drawn = 0, loosed = 9, k, i;
      for (k = 0; k < m.bodies; k++) {
        var at = SM.pose(m, k, t), u = kind.since(m, k, t);
        if (u < s.hold) drawn = kind.back(m, u) / s.back;
        loosed = Math.min(loosed, u >= s.hold ? u - s.hold : 9);
        if (!at) continue;
        var flying = u >= s.hold && u < s.hold + s.fly, v = u - s.hold, tip = flying ? Math.atan2((s.b[1] - s.a[1]) / s.fly + 4 * s.arc * (1 - 2 * v / s.fly) / s.fly, (s.b[0] - s.a[0]) / s.fly) : 0;
        var quiver = u > s.hold + s.fly ? Math.sin((u - s.hold - s.fly) * 46) * 0.05 * Math.exp(-(u - s.hold - s.fly) * 3.4) : 0;
        var f = child(frame([at[0], at[1], at[2]], 0, 1), [0, 0, 0], 0, 0, tip * 0.35 + quiver);
        // the shaft, planked so that there is room to stand on it
        part(pen, f, 'box', [0, -0.5, 0], [L - 1.6, 1.0, W], '#c88a4a', { st: 1 });
        for (i = -1; i <= 1; i += 2) part(pen, f, 'box', [0, -0.4, i * (W / 2 + 0.1)], [L - 1.4, 0.5, 0.24], GOLD, { m: 'neon' });
        part(pen, f, 'box', [0, -1.4, 0], [L + 1.0, 0.9, 1.1], '#8a5a34');
        [-4.4, 0, 4.4].forEach(function (x) { part(pen, f, 'box', [x, -0.9, 0], [0.7, 1.4, W + 0.4], BRASS, { m: 'metal' }); });
        // the head: steps of bright steel to a point; the fletching at the other end
        for (i = 0; i < 4; i++) part(pen, f, 'box', [L / 2 - 0.4 + i * 0.9, -0.7, 0], [0.95, 1.5 - i * 0.24, 5.0 - i * 1.4], i % 2 ? '#ffffff' : '#cfe0ff', { m: 'metal' });
        [-1, 1].forEach(function (q) { for (i = 0; i < 4; i++) part(pen, f, 'box', [-L / 2 + 0.6 + i * 0.9, -0.2, q * (W / 2 + 1.2 - i * 0.22)], [0.86, 0.3, 2.4 - i * 0.4], i % 2 ? '#fffdf2' : '#ff4a6a'); });
        for (i = 0; i < 4; i++) part(pen, f, 'box', [-L / 2 + 0.6 + i * 0.9, -2.4 + i * 0.16, 0], [0.86, 2.2 - i * 0.4, 0.3], i % 2 ? '#fffdf2' : '#ff4a6a');
        if (flying) for (i = 0; i < 26; i++) {
          var p = (hash(i) + t * 1.6) % 1;
          part(pen, f, 'box', [-L / 2 - p * 22, -0.6 + (hash(i * 3) - 0.5) * 3, (hash(i * 7) - 0.5) * 5], [2.6 * (1 - p) + 0.3, 0.24, 0.24], i % 3 ? GOLD : WHITE, { m: 'neon', a: 1 - p });
        }
      }
      // the bow, laid flat: two limbs that bend as it is drawn, the string to the nock
      var g = frame([s.a[0] + 6.6, s.a[1] - 2.0, s.a[2]], 0, 1), snap = loosed < 0.7 ? Math.sin(loosed * 40) * Math.exp(-loosed * 6) * 0.7 : 0, nock = [s.a[0] - L / 2 + 0.6 - drawn * s.back + snap, s.a[1] - 0.8, s.a[2]];
      part(pen, g, 'box', [0, 0, 0], [2.0, 1.6, 6.4], '#8a4ae0', { dec: 'cn_skin', dw: 1 }); part(pen, g, 'box', [0.2, 0, 0], [2.4, 1.0, 2.6], GOLD, { m: 'metal' });
      [-1, 1].forEach(function (q) {
        var l = child(g, [0, 0, q * 3], 0, 0, 0), bend = 0.13 + drawn * 0.055;
        for (i = 0; i < 6; i++) {
          l = child(l, [0, 0, i ? q * 2.7 : 0], 0, -q * (i === 5 ? -0.5 : bend), 0);
          hide(pen, l, [0, 0, q * 1.35], [1.7 - i * 0.16, 1.4 - i * 0.12, 2.9], i % 2 ? '#a86aff' : '#7a4ae0');
          part(pen, l, 'box', [0.9 - i * 0.08, 0, q * 1.35], [0.2, 0.5, 2.8], GOLD, { m: 'neon' });
        }
        var end = point(l, [0, 0, q * 2.6]);
        twinkle(pen, end, 3.0, GOLD, 0.7 + 0.3 * Math.sin(t * 3 + q));
        pen.rod(end, loosed < 0.7 || drawn > 0.01 || SM.pose(m, 0, t) ? nock : nock, 0.16, '#fff6d8', { m: 'neon' }, 'box');
      });
      if (m.st.loosed !== undefined && loosed < m.st.loosed && loosed < 0.5) play(ctx, 'cn_twang', s.a, 0.9);
      if (m.st.loosed !== undefined && m.st.loosed < s.fly && loosed >= s.fly) play(ctx, 'cn_thunk', s.b, 0.9);
      m.st.loosed = loosed;
    }) });

    // ------------------------------------------------------------ the meteors
    var HITS = 0.16;
    SM.register('cn_meteors', {
      clock: 'hazard',
      age: function (m, i, t) { return mod(t + (m.s.ph || 0) + SM.hashed(m.s.seed || 1, i, 97) / 97 * m.s.period, m.s.period); },
      touch: function (m, body, t, dt) {
        var s = m.s, pos = body.pos, mem = of(body, m), fast = mem.held === undefined ? null : mem.held;
        if (fast !== null) { fast -= dt; fast = fast > 0 ? fast : null; mem.held = fast; }
        var push = fast !== null && body.speed > 2 ? [body.wish[0] * s.fast, body.wish[1] * s.fast] : null;
        for (var i = 0; i < s.spots.length; i++) {
          var q = s.spots[i];
          if (Math.abs(pos[1] - q[1]) > 6) continue;
          var dx = pos[0] - q[0], dz = pos[2] - q[2], d = Math.hypot(dx, dz);
          if (d > s.r + 1) { if (mem.at === i) mem.at = null; continue; }
          var u = this.age(m, i, t);
          if (s.warn <= u && u < s.warn + HITS && pos[1] - q[1] < 5) {
            if (d < 1e-3) { dx = 1; dz = 0; d = 1; }
            return { knock: [dx / d, dz / d, 33, 15], e: 'struck', n: i };
          }
          if (u < s.warn && mem.at !== i) { mem.at = i; return push ? { tally: 'm_cn_missed', push: push } : { tally: 'm_cn_missed' }; }
          if (u > s.warn + HITS && d < s.dust && pos[1] - q[1] < 2) {
            var fresh = fast === null || fast < s.last - 0.8;
            mem.held = s.last;
            push = body.speed > 2 ? [body.wish[0] * s.fast, body.wish[1] * s.fast] : null;
            if (!fresh) return push ? { push: push } : null;
            return push ? { e: 'stardust', n: i, push: push } : { e: 'stardust', n: i };
          }
        }
        return push ? { push: push } : null;
      },
      heard: function (m, e, msg, ctx) {
        if (e === 'struck') play(ctx, 'cn_boom', where(ctx, msg), 0.9);
        else if (e === 'stardust') {
          (m.st.fast = m.st.fast || {})[msg.id] = msg.t;
          play(ctx, 'cn_dust', where(ctx, msg), msg.me ? 0.9 : 0.4);
          if (msg.me && ctx.toast) ctx.toast('Stardust! You are fast', 'good');
        }
      }
    });
    look('cn_meteors', { draw: function (pen, m, t, ctx) {
      var s = m.s, kind = SM.KINDS.cn_meteors;
      if (!SM.live(m)) return;
      s.spots.forEach(function (q, i) {
        var u = kind.age(m, i, t), f = frame([q[0], q[1], q[2]], 0, 1), k;
        if (u < s.warn) {
          // the ring, and another closing on it; then the star itself, coming down along its own light
          var v = u / s.warn, hot = v > 0.6 && Math.sin(t * 26) > 0;
          part(pen, f, 'cyl', [0, 0.1, 0], [s.r * 2, 0.08, s.r * 2], '#ff5a3a', { m: 'neon', a: 0.16 + 0.24 * v });
          part(pen, f, 'torus', [0, 0.2, 0], [s.r * 2, 1.4, s.r * 2], hot ? '#ffffff' : '#ff7a3a', { m: 'neon' });
          part(pen, f, 'torus', [0, 0.24, 0], [s.r * 2 * (2.1 - 1.1 * v), 1.0, s.r * 2 * (2.1 - 1.1 * v)], GOLD, { m: 'neon', a: 0.8 });
          var w = clamp((u - s.warn + 0.95) / 0.95, 0, 1);
          if (w > 0) for (k = 0; k < 12; k++) {
            var z = clamp(w - k * 0.028, 0, 1), sz = (3.4 - k * 0.24) * (0.5 + 0.5 * w);
            part(pen, f, 'box', [-46 * (1 - z), 1.6 + 104 * (1 - z), -30 * (1 - z)], [sz, sz, sz], k < 2 ? '#ffffff' : (k % 2 ? '#ffd86a' : '#ff9a4a'), { m: 'neon', a: 1 - k / 12, rx: t * 9 + k, ry: k });
          }
          if (w > 0.2 && !(m.st['f' + i] > t - 1)) { m.st['f' + i] = t; play(ctx, 'cn_meteor', q, 0.8); }
          return;
        }
        var a = u - s.warn;
        if (a < 0.7) {
          var e = a / 0.7;
          part(pen, f, 'torus', [0, 0.4 + e, 0], [s.r * 2 * (0.6 + e * 1.5), 2.2 * (1 - e) + 0.2, s.r * 2 * (0.6 + e * 1.5)], '#fff0c0', { m: 'neon', a: 1 - e });
          for (k = 0; k < 14; k++) { var b = k * 2.4; part(pen, f, 'box', [Math.cos(b) * e * 9, 1 + e * 9 * (0.6 + hash(k)) - e * e * 9, Math.sin(b) * e * 9], [0.8 * (1 - e) + 0.1, 0.8 * (1 - e) + 0.1, 0.8 * (1 - e) + 0.1], k % 2 ? GOLD : WHITE, { m: 'neon', rx: t * 9 }); }
          if (!(m.st['b' + i] > t - 1)) { m.st['b' + i] = t; play(ctx, 'cn_boom', q, 0.7); }
        }
        // the drift it leaves
        var left = clamp((s.period - u) / 0.8, 0, 1) * clamp(a / 0.3, 0, 1);
        part(pen, f, 'cyl', [0, 0.1, 0], [s.dust * 2, 0.1, s.dust * 2], TEAL, { m: 'neon', a: 0.3 * left });
        part(pen, f, 'star', [0, 0.18, 0], [s.dust * 1.5, s.dust * 1.5, 0.1], GOLD, { rx: -HALF, rz: t, m: 'neon', a: 0.8 * left });
        for (k = 0; k < 12; k++) { var c = k * 2.4 + t * 0.9, r = s.dust * Math.sqrt(hash(k * 3 + i)), y = 0.4 + ((t * 0.7 + hash(k)) % 1) * 2.8; part(pen, f, 'box', [Math.cos(c) * r, y, Math.sin(c) * r], [0.3, 0.3, 0.3], k % 3 ? TEAL : WHITE, { m: 'neon', rx: t * 3 + k, a: left }); }
      });
      // whoever has run through it trails it
      Object.keys(m.st.fast || {}).forEach(function (id) {
        var since = m.course.T.hazard - m.st.fast[id], p = ctx && ctx.playerPos ? ctx.playerPos(isNaN(id) ? id : +id) : null;
        if (since > s.last || since < 0 || !p) { if (since > 9) delete m.st.fast[id]; return; }
        for (var k = 0; k < 12; k++) { var v = (t * 2 + k / 12) % 1; part(pen, frame([p[0] + (hash(k) - 0.5) * 3 * (0.6 + v), p[1] + 0.6 + hash(k * 3) * 4 + v, p[2] + (hash(k * 7) - 0.5) * 3 * (0.6 + v)], k + t * 4, 1), 'box', [0, 0, 0], [0.34 * (1 - v) + 0.08, 0.34 * (1 - v) + 0.08, 0.34 * (1 - v) + 0.08], k % 2 ? TEAL : GOLD, { m: 'neon', a: 1 - v }); }
      });
    } });
    SM.register('cn_keeper', { clock: 'hazard' });         // (it only counts, and the server does that)

    // ========================================================= stock ones, ours
    /* A field of dark stars.  The true path lights as a constellation, star by
       star and line by line, to a tune; a true star you stand on glows for as
       long as you do; and whoever has gone wrong twice is let see it faintly. */
    look('cn_dark', { draw: function (pen, m, t, ctx) {
      var s = m.s, path = SM.KINDS.memory.path(m), shown = phase(t, s.period, s.ph) * s.period / s.step, n = path.length, i, gone = m.st.gone = m.st.gone || {};
      Object.keys(m.st.creak || {}).forEach(function (k) { if (gone[k] === undefined || m.st.creak[k] > gone[k]) gone[k] = m.st.creak[k]; });
      var out = function (k) { return gone[k] !== undefined && t - gone[k] > 0.24 && t - gone[k] < 0.24 + s.back; };
      s.tiles.forEach(function (q, k) {
        if (unseen(pen, [q[1], s.y, q[2]], 5)) return;
        if (out(k)) {
          // gone: turning over as it goes
          var e = t - gone[k] - 0.24;
          if (e < 1.5) {
            var g = child(frame([q[1], s.y - 31 * e * e, q[2]], e * 1.3 * (k % 2 ? 1 : -1), 1), [0, 0, 0], e * 2.1, 0, e * 1.4);
            part(pen, g, 'box', [0, -0.6, 0], [q[3], 1.2, q[4]], '#5a2a6a', { a: 1 - e / 1.5 }); part(pen, g, 'star', [0, 0.1, 0], [3, 3, 0.1], '#ff4a5a', { rx: -HALF, m: 'neon', a: 1 - e / 1.5 });
          }
          return;
        }
        var tw = 0.5 + 0.5 * Math.sin(t * 1.1 + k * 2.3);
        pen.r.pushRaw('star', q[1], s.y + 0.08, q[2], -HALF, k * 1.3, 0, 2.6, 2.6, 0.08, rgb('#7a86ff'), 0.34 + 0.2 * tw, 0, 2, 0, null);
        if (pen.away([q[1], s.y, q[2]]) > 150) return;
        pen.r.pushRaw('box', q[1], s.y - 0.5, q[2] + q[4] / 2 + 0.06, 0, 0, 0, q[3], 0.3, 0.12, rgb('#5a66e8'), 0.7, 0, 2, 0, null);
        pen.r.pushRaw('box', q[1], s.y - 0.5, q[2] - q[4] / 2 - 0.06, 0, 0, 0, q[3], 0.3, 0.12, rgb('#5a66e8'), 0.7, 0, 2, 0, null);
        pen.r.pushRaw('box', q[1] + q[3] / 2 + 0.06, s.y - 0.5, q[2], 0, 0, 0, 0.12, 0.3, q[4], rgb('#5a66e8'), 0.7, 0, 2, 0, null);
        pen.r.pushRaw('box', q[1] - q[3] / 2 - 0.06, s.y - 0.5, q[2], 0, 0, 0, 0.12, 0.3, q[4], rgb('#5a66e8'), 0.7, 0, 2, 0, null);
      });
      var all = shown > n + 0.3 && shown < n + 1.7, P = function (k) { var q = s.tiles[path[k]]; return [q[1], s.y + 0.5, q[2]]; };
      for (i = 0; i < n; i++) {
        var age = shown - i, lit = age >= 0 && age < 2.8 ? 1 - age / 2.8 : 0;
        if (all) lit = Math.max(lit, 0.9);
        if (lit <= 0) continue;
        var q = s.tiles[path[i]], f = frame([q[1], s.y, q[2]], 0, 1), pop = age >= 0 && age < 0.6 ? Math.sin(age / 0.6 * Math.PI) : 0;
        part(pen, f, 'box', [0, 0.12, 0], [q[3] - 0.3, 0.12, q[4] - 0.3], '#ffca4a', { m: 'neon', a: 0.75 * lit });
        part(pen, f, 'star', [0, 0.3 + pop * 1.6, 0], [4.0 + pop * 1.4, 4.0 + pop * 1.4, 0.3], WHITE, { rx: -HALF, rz: i + pop * 2, m: 'neon', a: Math.min(1, lit * 1.3) });
        part(pen, f, 'box', [0, 3.4, 0], [q[3] - 1.6, 6.6, q[4] - 1.6], GOLD, { m: 'neon', a: 0.14 * lit });
        twinkle(pen, [q[1], s.y + 2.6 + pop * 1.5, q[2]], 2.6 * lit + pop * 2, GOLD, 1);
        if (i && (age < 2.8 || all)) {
          var a = P(i - 1), b = P(i), g2 = clamp(age * 2, 0, 1);
          pen.rod(a, all ? b : [a[0] + (b[0] - a[0]) * g2, a[1], a[2] + (b[2] - a[2]) * g2], 0.34, GOLD, { m: 'neon', a: lit }, 'box');
        }
        if (age >= 0 && age < 1 && m.st.note !== i && shown < n) { m.st.note = i; play(ctx, 'cn_note' + Math.min(11, i), [q[1], s.y, q[2]], 0.8); }
      }
      if (all && !m.st.chord) { m.st.chord = true; play(ctx, 'cn_chord', P(Math.floor(n / 2)), 0.6); }
      if (shown > n + 1.7) { m.st.note = -1; m.st.chord = false; }
      // the third try: the way shows faintly, for whoever has twice gone wrong
      if ((m.st.wrong || 0) >= 2) for (i = 0; i < n; i++) {
        var h = s.tiles[path[i]];
        pen.r.pushRaw('star', h[1], s.y + 0.16, h[2], -HALF, 0, 0, 3.4, 3.4, 0.08, rgb('#8affe0'), 0.3 + 0.16 * Math.sin(t * 2.4 - i * 0.7), 0, 2, 0, null);
      }
      // a star answers whoever is on it
      (ctx && ctx.players ? ctx.players() : []).forEach(function (who) {
        var p = who.pos;
        if (!p || Math.abs(p[1] - s.y) > 0.8) return;
        for (var k = 0; k < s.tiles.length; k++) {
          var z = s.tiles[k];
          if (Math.abs(p[0] - z[1]) > z[3] / 2 || Math.abs(p[2] - z[2]) > z[4] / 2) continue;
          var ok = path.indexOf(k) >= 0;
          part(pen, frame([z[1], s.y, z[2]], 0, 1), 'box', [0, 0.14, 0], [z[3] - 0.4, 0.1, z[4] - 0.4], ok ? TEAL : '#ff4a5a', { m: 'neon', a: 0.5 });
          break;
        }
      });
    }, heard: function (m, e, msg, ctx) {
      if (e !== 'creak') return false;
      (m.st.creak = m.st.creak || {})[msg.n] = msg.t;
      if (msg.me) {
        m.st.wrong = (m.st.wrong || 0) + 1;
        if (m.st.wrong === 2 && ctx && ctx.toast) ctx.toast('The stars take pity: look closely, the path shows faintly now', 'good');
      }
      var q = m.s.tiles[msg.n];
      if (q) play(ctx, 'cn_crack', [q[1], m.s.y, q[2]], 0.9);
      return true;
    } });

    /* Saturn's ice: the cakes of the ring you ride. */
    look('cn_ice', glowing(0.45, function (pen, m, t) {
      for (var k = 0; k < m.bodies; k++) {
        var at = SM.pose(m, k, t);
        if (unseen(pen, at, 9)) continue;
        var fine = pen.away(at) < 130, w = m.s.size[0], h = m.s.size[1], f = frame([at[0], at[1], at[2]], 0, 1), c = ['#dff4ff', '#cfe4ff', '#f0ecff', '#d8fff6'][k % 4], j;
        part(pen, f, 'box', [0, -h / 2, 0], [w, h, w], c, { st: 1 });
        part(pen, f, 'box', [0.5, -h - 1.1, -0.4], [w * 0.8, 2.4, w * 0.74], '#a8c8f0'); part(pen, f, 'box', [-0.6, -h - 2.9, 0.5], [w * 0.5, 1.8, w * 0.46], '#8aa8e0');
        if (fine) for (j = 0; j < 4; j++) { var a = j * HALF + k, r = w * 0.5; part(pen, f, 'box', [Math.cos(a) * r * 0.86, -h + 0.1, Math.sin(a) * r * 0.86], [2.4, 1.8 + (j % 2), 2.4], j % 2 ? '#bcd8ff' : '#e8f8ff', { ry: a }); }
        if (fine) part(pen, f, 'box', [0, 0.05, 0], [w - 1.0, 0.08, 0.24], '#ffffff', { m: 'neon', ry: 0.7 + k, a: 0.7 }); if (fine) part(pen, f, 'box', [1.2, 0.06, -1], [w * 0.5, 0.08, 0.2], '#ffffff', { m: 'neon', ry: -0.5 + k * 0.7, a: 0.7 });
        for (j = 0; j < 4; j++) { part(pen, f, 'box', [(j < 2 ? (j ? 1 : -1) : 0) * w / 2, -0.12, (j > 1 ? (j > 2 ? 1 : -1) : 0) * w / 2], j < 2 ? [0.26, 0.3, w + 0.26] : [w + 0.26, 0.3, 0.26], GOLD, { m: 'neon' }); }
        twinkle(pen, point(f, [w * 0.36, 0.7, -w * 0.36]), 1.4, WHITE, 0.5 + 0.5 * Math.sin(t * 3 + k * 2));
      }
    }));

    /* The cutter: tonight's crescents are stamped out of the sheet with it, one
       after another, whoever happens to be on the belt. */
    look('cn_cutter', { draw: glowing(0.25, function (pen, m, t, ctx) {
      var s = m.s, h = SM.KINDS.stamp.head(m, 0, t), x = h[4], f = frame([h[0], s.y + h[1], h[2]], 0, 1), roof = s.y + 12.0, k;
      // the block, the crescent edge under it, the piston up to its rail
      part(pen, f, 'box', [0, 1.5, 0], [s.w, 1.8, s.d], '#c8ccd8', { m: 'metal' }); part(pen, f, 'box', [0, 1.5, 0], [s.w + 0.3, 0.6, s.d + 0.3], '#ff8a4a');
      part(pen, f, 'crescent', [0.5, 0.35, 0], [4.4, 4.2, 0.7], '#fff0c0', { rx: -HALF, m: 'neon' });
      part(pen, f, 'cyl', [0, 2.4 + (roof - f.p[1] - 2.4) / 2, 0], [1.5, roof - f.p[1] - 2.4, 1.5], '#9aa0ac', { m: 'metal' });
      for (k = 0; k < 5; k++) part(pen, f, 'torus', [0, 2.9 + k * Math.max(0.25, (roof - f.p[1] - 3) / 5), 0], [2.4, 1.0, 2.4], BRASS, { m: 'metal' });
      part(pen, frame([s.spots[0][0], roof, (s.spots[0][1] + s.spots[s.spots.length - 1][1]) / 2], 0, 1), 'box', [0, 0.2, 0], [1.8, 0.8, 20], '#5a5e6a', { m: 'metal' });
      part(pen, frame([h[0], roof, h[2]], 0, 1), 'box', [0, -0.1, 0], [3.4, 1.4, 3.0], '#ff8a4a');
      // where it is coming down
      if (x > 0.52) {
        var q = s.spots[h[3]], v = (x - 0.52) / 0.48, g = frame([q[0], s.y, q[1]], 0, 1);
        part(pen, g, 'box', [0, 0.1, 0], [s.w * (1.4 - 0.4 * v), 0.06, s.d * (1.4 - 0.4 * v)], '#3a1a0a', { a: 0.2 + 0.4 * v });
        part(pen, g, 'crescent', [0.5, 0.18, 0], [4.4, 4.2, 0.1], v > 0.6 && Math.sin(t * 26) > 0 ? '#ffffff' : '#ff5a3a', { rx: -HALF, m: 'neon', a: 0.35 + 0.6 * v });
      }
      // what it has cut, riding away on the belt
      for (k = 0; k < 5; k++) {
        var n = h[5] - k, since = (t + (s.ph || 0)) - n * s.period - (x < 0.06 && k === 0 ? 0 : 0.05), spot = s.spots[m.seq[mod(n, m.seq.length)]], z = spot[1] - since * 6;
        if (since < 0 || z < s.spots[0][1] - 5.6) continue;
        part(pen, frame([spot[0] + 0.4, s.y + 0.3, z], 0, 1), 'crescent', [0, 0, 0], [3.6, 3.4, 0.7], k % 2 ? '#ffe2a0' : '#fff0c8', { rx: -HALF });
      }
      if (x < 0.16) for (k = 0; k < 10; k++) { var a = k * 0.63, e = x / 0.16; part(pen, frame([h[0], s.y, h[2]], 0, 1), 'box', [Math.cos(a) * (3 + e * 3.4), 0.3 + e * 1.4, Math.sin(a) * (2.4 + e * 3)], [0.6, 0.6, 0.6], '#fffaf0', { a: 0.8 * (1 - e) }); }
      if (m.st.cut !== h[5]) { m.st.cut = h[5]; if (x < 0.2) play(ctx, 'cn_cut', [h[0], s.y, h[2]], 0.8); }
    }), heard: function (m, e, msg, ctx) {
      if (e !== 'stamped') return false;
      play(ctx, 'sm_splat', where(ctx, msg), 0.9);
      if (msg.me && ctx.toast) ctx.toast('You have been cut into a crescent! Back to your checkpoint', 'bad');
      return true;
    } });

    /* The last constellation: seven stars round the needle.  Leap for the
       first and each throws you to the next, and the line goes with you. */
    look('cn_orbs', { draw: glowing(0.5, function (pen, m, t, ctx) {
      var s = m.s, kind = SM.KINDS.orbs, hit = m.st.hit = m.st.hit || {}, now = t, i, k;
      s.pts.forEach(function (q, j) {
        var to = kind.after(m, j), end = [to[0], to[1] + (j < s.pts.length - 1 ? 2.7 : 0.6), to[2]], age = now - (hit[j] === undefined ? -99 : hit[j]), lit = age < 14 ? 1 - Math.max(0, age - 9) / 5 : 0, pop = age < 0.5 ? 1 - age * 2 : 0;
        var D = s.r * (2.1 + 0.12 * Math.sin(t * 2.4 + j) + pop * 1.4), f = frame(q, t * 0.7 + j, 1);
        glow(pen, q, D * (2.6 + lit), lit > 0 ? 'cn_puff_gold' : 'cn_puff_blue');
        for (k = 0; k < 2; k++) part(pen, child(f, [0, 0, 0], 0, k * HALF, 0), 'star', [0, 0, 0], [D, D, 1.1], lit > 0 ? GOLD : '#e8f0ff', { m: 'neon' });
        part(pen, child(f, [0, 0, 0], 1.2, t, 0), 'torus', [0, 0, 0], [D * 1.5, 0.7, D * 1.5], lit > 0 ? '#ffb84a' : '#8ab0ff', { m: 'neon', a: 0.7 });
        // the way it throws: motes; once it has, the line itself
        var hop = s.hops[j], P = function (u) { return [q[0] + (end[0] - q[0]) * u, q[1] + (end[1] - q[1]) * u + 31 * hop[1] * hop[0] * hop[0] * u * (1 - u), q[2] + (end[2] - q[2]) * u]; };
        for (k = 0; k < 5; k++) { var u = (t * 0.6 + k / 5) % 1; part(pen, frame(P(u), t, 1), 'box', [0, 0, 0], [0.36, 0.36, 0.36], lit > 0 ? GOLD : WHITE, { m: 'neon', a: 0.8 * Math.sin(u * Math.PI) }); }
        if (lit > 0) {
          var g = clamp(age / hop[0], 0, 1), n = 9;
          for (k = 0; k < n * g; k++) pen.rod(P(k / n), P(Math.min(g, (k + 1) / n)), 0.42, GOLD, { m: 'neon', a: lit }, 'box');
        }
      });
      // when somebody has just drawn all of it: a crown of light
      var last = now - (hit[s.pts.length - 1] === undefined ? -99 : hit[s.pts.length - 1]);
      if (last < 2.4) for (i = 0; i < 36; i++) { var a = i / 36 * TAU + t * 0.4, r = 12 + last * 14; part(pen, frame([s.land[0] + 8, s.land[1] + 14 + Math.sin(i * 2) * 3 + last * 5, s.land[2] + 4], 0, 1), 'box', [Math.cos(a) * r, 0, Math.sin(a) * r], [0.7, 0.7, 0.7], i % 2 ? GOLD : WHITE, { m: 'neon', a: 1 - last / 2.4, rx: t * 4 }); }
    }), heard: function (m, e, msg, ctx) {
      if (e !== 'orb') return false;
      (m.st.hit = m.st.hit || {})[msg.n || 0] = msg.t;
      play(ctx, 'cn_star' + Math.min(6, msg.n || 0), m.s.pts[msg.n || 0], msg.me ? 1.0 : 0.5);
      return true;
    } });
  }

  // ================================================================= sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    // a music box: the path's tune climbs as it lights
    [392, 440, 523, 587, 659, 784, 880, 1047, 1175, 1319, 1568, 1760].forEach(function (f, i) {
      GA.register('cn_note' + i, function (vol) {
        this.tone({ type: 'sine', freq: f, dur: 0.7, gain: 0.13 * vol }); this.tone({ type: 'triangle', freq: f * 3, dur: 0.22, gain: 0.035 * vol });
      });
    });
    GA.register('cn_chord', function (vol) { [523, 659, 784, 1047].forEach(function (f, i) { this.later(i * 60, function () { this.tone({ type: 'sine', freq: f, dur: 1.1, gain: 0.07 * vol }); }); }, this); });
    [659, 784, 880, 1047, 1175, 1319, 1568].forEach(function (f, i) {
      GA.register('cn_star' + i, function (vol) {
        this.tone({ type: 'triangle', freq: f, dur: 0.5, gain: 0.12 * vol });
        this.later(70, function () { this.tone({ type: 'sine', freq: f * 1.5, dur: 0.6, gain: 0.08 * vol }); });
        this.noise({ filter: 'bandpass', freq: 1200, freqEnd: 4200, dur: 0.35, gain: 0.08 * vol });
      });
    });
    // ... and the chimes either side of it, higher and softer
    [1047, 1175, 1319, 1568, 1760, 2093, 2349].forEach(function (f, i) {
      GA.register('cn_chime' + i, function (vol) { this.tone({ type: 'sine', freq: f, dur: 1.6, gain: 0.06 * vol }); this.tone({ type: 'sine', freq: f * 2.76, dur: 0.5, gain: 0.018 * vol }); });
    });
    GA.register('cn_crack', function (vol) {
      this.noise({ filter: 'highpass', freq: 1800, dur: 0.09, gain: 0.3 * vol });
      this.tone({ type: 'triangle', freq: 392, freqEnd: 110, dur: 0.55, gain: 0.13 * vol });
      this.later(90, function () { this.noise({ filter: 'bandpass', freq: 900, freqEnd: 300, dur: 0.24, gain: 0.2 * vol }); });
    });
    GA.register('cn_yawn', function (vol) {
      this.tone({ type: 'sawtooth', freq: 92, freqEnd: 190, dur: 0.8, gain: 0.05 * vol });
      this.later(700, function () { this.tone({ type: 'sawtooth', freq: 186, freqEnd: 70, dur: 1.4, gain: 0.05 * vol }); });
      this.noise({ filter: 'lowpass', freq: 300, freqEnd: 900, dur: 1.6, gain: 0.08 * vol });
    });
    GA.register('cn_chomp', function (vol) {
      this.noise({ filter: 'lowpass', freq: 700, dur: 0.12, gain: 0.4 * vol }); this.tone({ type: 'square', freq: 120, freqEnd: 50, dur: 0.16, gain: 0.14 * vol });
      this.later(160, function () { this.noise({ filter: 'bandpass', freq: 500, freqEnd: 1600, dur: 0.4, gain: 0.22 * vol }); });
    });
    GA.register('cn_lub', function (vol) { this.tone({ type: 'sine', freq: 78, freqEnd: 42, dur: 0.24, gain: 0.42 * vol }); });
    GA.register('cn_dub', function (vol) { this.tone({ type: 'sine', freq: 98, freqEnd: 52, dur: 0.18, gain: 0.32 * vol }); });
    GA.register('cn_swan', function (vol) {
      this.tone({ type: 'triangle', freq: 330, freqEnd: 440, dur: 0.24, gain: 0.08 * vol }); this.later(230, function () { this.tone({ type: 'triangle', freq: 440, freqEnd: 392, dur: 0.4, gain: 0.08 * vol }); });
      this.noise({ filter: 'lowpass', freq: 380, freqEnd: 160, dur: 0.6, gain: 0.16 * vol });
    });
    GA.register('cn_pan', function (vol) { [523, 1046, 1570].forEach(function (f, i) { this.tone({ type: 'sine', freq: f, dur: 1.2 - i * 0.3, gain: 0.07 / (i + 1) * vol }); }, this); this.noise({ filter: 'bandpass', freq: 2400, dur: 0.05, gain: 0.16 * vol }); });
    GA.register('cn_moon', function (vol) { this.tone({ type: 'sine', freq: 294, freqEnd: 392, dur: 0.3, gain: 0.12 * vol }); this.noise({ filter: 'lowpass', freq: 600, dur: 0.1, gain: 0.14 * vol }); });
    GA.register('cn_twang', function (vol) {
      this.tone({ type: 'sawtooth', freq: 220, freqEnd: 90, dur: 0.5, gain: 0.1 * vol }); this.tone({ type: 'triangle', freq: 440, freqEnd: 180, dur: 0.35, gain: 0.12 * vol });
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 3200, dur: 0.6, gain: 0.2 * vol });
    });
    GA.register('cn_thunk', function (vol) {
      this.tone({ type: 'sine', freq: 150, freqEnd: 60, dur: 0.18, gain: 0.34 * vol }); this.noise({ filter: 'lowpass', freq: 900, dur: 0.08, gain: 0.3 * vol });
      this.later(60, function () { this.tone({ type: 'sawtooth', freq: 74, dur: 0.5, gain: 0.05 * vol }); });
    });
    GA.register('cn_meteor', function (vol) { this.noise({ filter: 'bandpass', freq: 3600, freqEnd: 500, dur: 0.9, gain: 0.2 * vol }); this.tone({ type: 'sine', freq: 1400, freqEnd: 260, dur: 0.9, gain: 0.05 * vol }); });
    GA.register('cn_boom', function (vol) { this.tone({ type: 'sine', freq: 110, freqEnd: 34, dur: 0.5, gain: 0.4 * vol }); this.noise({ filter: 'lowpass', freq: 1200, freqEnd: 160, dur: 0.5, gain: 0.34 * vol }); });
    GA.register('cn_dust', function (vol) { [1047, 1319, 1568, 2093].forEach(function (f, i) { this.later(i * 45, function () { this.tone({ type: 'sine', freq: f, dur: 0.3, gain: 0.08 * vol }); }); }, this); });
    GA.register('cn_cut', function (vol) { this.tone({ type: 'sine', freq: 130, freqEnd: 60, dur: 0.14, gain: 0.3 * vol }); this.noise({ filter: 'highpass', freq: 2600, dur: 0.05, gain: 0.14 * vol }); });
    GA.register('ss_twist_meteors', function (vol) {
      [1568, 1319, 1047, 784].forEach(function (f, i) { this.later(i * 110, function () { this.tone({ type: 'sine', freq: f, freqEnd: f * 0.8, dur: 0.5, gain: 0.1 * vol }); }); }, this);
      this.noise({ filter: 'bandpass', freq: 3000, freqEnd: 400, dur: 1.4, gain: 0.2 * vol });
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    Intro.register('ss_constellations', {
      name: 'The Constellation Walk',
      tagline: 'There is a path between the stars, if you can remember it.',
      accent: '#ffd86a', cues: [[0.4, 'cn_note2', 0.7], [1.0, 'cn_note4', 0.7], [1.6, 'cn_note6', 0.7], [2.2, 'cn_chord', 0.7]], shakes: [], tagY: 640, tagAt: 2.6,
      setup: function (r) { var d = []; for (var i = 0; i < 160; i++) d.push([Intro.kit.between(r, 0, Intro.kit.VW), Intro.kit.between(r, 0, Intro.kit.VH), Intro.kit.between(r, 1, 4)]); return { stars: d }; },
      draw: function (ctx, t, d) {
        var W = Intro.kit.VW, H = Intro.kit.VH, g = ctx.createLinearGradient(0, 0, 0, H);
        g.addColorStop(0, '#050720'); g.addColorStop(1, '#2a1a6e'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
        d.stars.forEach(function (s, i) { ctx.fillStyle = 'rgba(255,255,255,' + (0.4 + 0.5 * Math.sin(t * 2 + i)) + ')'; ctx.fillRect(s[0], s[1], s[2], s[2]); });
      },
      title: function (ctx, t, d, run) {
        ctx.save(); ctx.globalAlpha = run.alpha; ctx.font = 'bold 84px ' + Intro.kit.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#ffd86a'; ctx.fillText((run.info.name || 'The Constellation Walk').toUpperCase(), Intro.kit.VW / 2, 320); ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('ss_constellations', {
      sky: { top: '#050720', horizon: '#2a1a6e', sun: [-0.42, 0.62, 0.38], clouds: 0, tint: '#dfe6ff' },
      camera: [[26, 18, 34], [0, 4, 0], 52],
      build: function (parts, k) {
        for (var i = 0; i < 5; i++) k.box([(i - 2) * 6, i * 1.6, -(i % 2) * 5], [5, 1.2, 5], i % 2 ? '#3a4ec8' : '#5a74f0', { st: 1 });
        k.shape('star', [0, 18, -14], [14, 14, 3], '#ffd86a', { m: 'neon' });
        k.player(0, 0, 0.6, { y: 3.8, anim: 'run', time: 0.3 });
      }
    });
  }
})(window);
