/* Jellyfish Drift (app/game/maps/events/sky_sprint/jellydrift.py): a reef in
   pieces between two seas, at night, round one enormous jellyfish.  This
   script is everything on it that moves, glows or makes a noise:

     the sky     jd_moon (it has tentacles) and jd_glade, its light on the
                 water; jd_sea, jd_lanterns (small moons coming up out of it by
                 the hundred), jd_stars (starfish), jd_surface, jd_keel,
                 jd_shafts (the other sea, from underneath), jd_wash
     the jellies jd_great (the great one), jd_court (round her crown),
                 jd_drifters, jd_porter (they carry things), jd_lamp, jd_bag (a
                 plastic bag, being comforted)
     who else    jd_whaleshark, jd_mantas, jd_shoal, jd_minnows, jd_seahorses,
                 jd_nautilus, jd_turtle, jd_puffer, jd_koi, jd_lanternfish,
                 jd_eel, jd_angler, jd_octopus, jd_audience, jd_accountant,
                 jd_landlord, jd_shrimp, jd_crab, jd_nudi, jd_tub, jd_goldfish,
                 jd_school (small clams, learning to snap)
     what grows  jd_kelp, jd_anemone, jd_crown, jd_polyps, jd_plankton,
                 jd_glowworms
     and things  jd_diver, jd_captain, jd_scope, jd_piston, jd_prop, jd_wheel,
                 jd_flag, jd_washing, jd_lights, jd_cable, jd_bubbles,
                 jd_fireflies, jd_pearls, jd_buoy, jd_chain, jd_glint, jd_notes,
                 jd_fireworks, jd_ripples

   then how its machines look (moons, bells, streams, clams...), the browser's
   half of its own two (the Trench and the anemones: app/game/worlds/area_rules/
   sky_sprint/jellydrift.py), its sounds, its arrival scene and its picture.

   Everything alive here is made of boxes. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, PI = Math.PI;
  // the drift's colours (the .py's palette, for what is drawn here)
  var VIOLET = '#b06aff', INDIGO = '#7a5aff', PINK = '#ff6ac8', HOT = '#ff4f94', CYAN = '#6af0ff', PEARL = '#f6f0ff', MINT = '#8affe0',
      GOLD = '#ffe08a', SUN = '#ffd24a', ORANGE = '#ff8a48', INK = '#241a44', CREAM = '#fff4e4', BRASS = '#e8b84a', STEEL = '#aab4c8',
      KELP = '#1f9a68', LEAF = '#3cc87c', HULL = '#e0503e';
  // a jelly's four colours: its glass, the glass above that, its lights, its hem
  var JELLIES = [
    { c: VIOLET, c2: INDIGO, core: PINK, rim: CYAN },
    { c: PINK, c2: '#c85aff', core: GOLD, rim: '#ffb8e8' },
    { c: '#4ac8ff', c2: '#5a7aff', core: PEARL, rim: MINT },
    { c: '#f0e8ff', c2: '#c8d8ff', core: '#ff8ab8', rim: '#ffffff' },
    { c: MINT, c2: '#3ac8c8', core: '#fff4a8', rim: '#c8fff0' }
  ];
  // what everything washes through while the bloom is on
  var WASH = ['#ff6ac8', '#c86aff', '#7a7aff', '#4ac8ff', '#5affd8', '#b8ff8a', '#ffe08a', '#ff9a7a'];

  var BODY = 1.1;             // how far out from its middle a body reaches (as the rules have it)

  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function sm(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function mixn(a, b, k) { return a + (b - a) * k; }
  function frac(x) { return x - Math.floor(x); }
  /* A bell's squeeze through its beat: a quick clench, a long letting go. */
  function squeeze(ph) { ph = frac(ph); return ph < 0.26 ? sm(ph / 0.26) : 1 - sm((ph - 0.26) / 0.74); }
  /* ``a`` toward ``b`` by k, in sixteen steps (each shade is worked out once). */
  var shades = {};
  function blend(a, b, k) {
    var q = Math.round(clamp(k, 0, 1) * 16);
    if (q <= 0) return a;
    if (q >= 16) return b;
    var key = a + b + q;
    if (shades[key]) return shades[key];
    var x = parseInt(a.slice(1), 16), y = parseInt(b.slice(1), 16), f = q / 16;
    var r = Math.round(mixn(x >> 16, y >> 16, f)), g = Math.round(mixn((x >> 8) & 255, (y >> 8) & 255, f)),
        c = Math.round(mixn(x & 255, y & 255, f));
    return (shades[key] = '#' + ((1 << 24) | (r << 16) | (g << 8) | c).toString(16).slice(1));
  }
  function wash(i, t) {
    var u = frac(i * 0.137 + t * 0.35) * WASH.length, k = Math.floor(u);
    return blend(WASH[k], WASH[(k + 1) % WASH.length], u - k);
  }

  // =============================================================== painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    var text = function (c, s, x, y, size, colour, font, align) {
      c.fillStyle = colour; c.font = 'bold ' + size + 'px ' + (font || 'Verdana, sans-serif');
      c.textAlign = align || 'center'; c.textBaseline = 'alphabetic'; c.fillText(s, x, y);
    };
    var fill = function (c, colour, x, y, w, h) { c.fillStyle = colour; c.fillRect(x, y, w, h); };
    var dot = function (c, colour, x, y, r) { c.fillStyle = colour; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
    var dice = function (seed) { var s = seed; return function () { s = (s * 16807) % 2147483647; return s / 2147483647; }; };

    /* Brain coral: quarter turns in a grid, which always come out a maze. */
    paint('jd_maze', function (c) {
      var r = dice(77), S = 16;
      c.lineWidth = 5; c.lineCap = 'round';
      for (var p = 0; p < 2; p++) {
        c.strokeStyle = p ? 'rgba(255,255,255,0.28)' : 'rgba(40,10,70,0.42)';
        r = dice(77);
        for (var y = 0; y < 8; y++) for (var x = 0; x < 8; x++) {
          var ox = x * S + (p ? -1.5 : 1), oy = y * S + (p ? -1.5 : 1), f = r() < 0.5;
          c.lineWidth = p ? 2 : 5;
          c.beginPath(); c.arc(ox + (f ? 0 : S), oy, S / 2, f ? 0 : PI / 2, f ? PI / 2 : PI); c.stroke();
          c.beginPath(); c.arc(ox + (f ? S : 0), oy + S, S / 2, f ? PI : -PI / 2, f ? PI * 1.5 : 0); c.stroke();
        }
      }
    });

    /* A sea fan: it forks, and forks, and is tied across. */
    var fan = function (main, light) {
      return function (c) {
        c.lineCap = 'round';
        var tips = [];
        var grow = function (x, y, a, len, w, n) {
          var ex = x + Math.sin(a) * len, ey = y - Math.cos(a) * len;
          c.strokeStyle = n % 2 ? main : light; c.lineWidth = w;
          c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo((x + ex) / 2 + Math.cos(a) * 3, (y + ey) / 2, ex, ey); c.stroke();
          if (n <= 0) { tips.push([ex, ey]); return; }
          grow(ex, ey, a - 0.32 - n * 0.02, len * 0.82, w * 0.72, n - 1);
          grow(ex, ey, a + 0.30 + n * 0.02, len * 0.82, w * 0.72, n - 1);
          if (n === 4) grow(ex, ey, a, len * 0.86, w * 0.7, n - 1);
        };
        grow(64, 126, 0, 26, 8, 5); grow(64, 122, -0.55, 25, 6, 4); grow(64, 122, 0.55, 25, 6, 4);
        c.strokeStyle = light; c.lineWidth = 1.4;
        for (var k = 1; k < 7; k++) { c.beginPath(); c.arc(64, 124, 26 + k * 14, PI * 1.14, PI * 1.86); c.stroke(); }
        tips.forEach(function (p) { dot(c, '#fff4ff', p[0], p[1], 2.2); });
      };
    };
    paint('jd_fan', fan('#ff4f94', '#ff9ac8'));
    paint('jd_fan2', fan('#ffb020', '#ffe08a'));

    paint('jd_times', function (c) {
      fill(c, '#241a44', 0, 0, 128, 128); fill(c, '#ffd24a', 0, 0, 128, 26);
      text(c, 'DEPARTURES', 64, 19, 15, '#241a44');
      [['ROOF', 'now'], ['ROOF', 'now'], ['ROOF', 'also now'], ['SEA', 'if you miss']].forEach(function (q, k) {
        text(c, q[0], 8, 48 + k * 21, 12, '#9af8ff', null, 'left'); text(c, q[1], 122, 48 + k * 21, 12, '#fff4e4', null, 'right');
      });
      text(c, 'all currents stop everywhere', 64, 123, 7, '#c4a4ff');
    });

    // ------------------------------------------ the flats: who is at home
    var flat = function (wall, draw) {
      return function (c) {
        var g = c.createLinearGradient(0, 0, 0, 128);
        g.addColorStop(0, wall[0]); g.addColorStop(1, wall[1]);
        c.fillStyle = g; c.fillRect(0, 0, 128, 128);
        draw(c);
        fill(c, 'rgba(255,244,228,0.9)', 61, 0, 6, 128); fill(c, 'rgba(255,244,228,0.9)', 0, 40, 128, 5);
      };
    };
    var D = '#3a1e4a';
    // a crab at the stove, stirring with one and salting with the other
    paint('jd_flat1', flat(['#ffe8a0', '#ffb45a'], function (c) {
      fill(c, D, 0, 96, 128, 32); fill(c, '#7a3a5a', 78, 74, 34, 24); fill(c, D, 72, 72, 46, 5);
      c.strokeStyle = 'rgba(255,255,255,0.7)'; c.lineWidth = 3;
      for (var k = 0; k < 3; k++) { c.beginPath(); c.moveTo(84 + k * 11, 66); c.quadraticCurveTo(78 + k * 11, 58, 86 + k * 11, 50); c.stroke(); }
      fill(c, '#d8343a', 22, 66, 34, 22); fill(c, '#d8343a', 14, 52, 12, 12); fill(c, '#d8343a', 58, 58, 16, 9); fill(c, D, 72, 56, 4, 20);
      fill(c, '#d8343a', 28, 56, 4, 11); fill(c, '#d8343a', 44, 56, 4, 11); fill(c, '#ffffff', 25, 50, 9, 8); fill(c, '#ffffff', 41, 50, 9, 8);
      fill(c, '#111111', 29, 52, 4, 4); fill(c, '#111111', 45, 52, 4, 4); fill(c, '#ffffff', 24, 30, 30, 12); fill(c, '#ffffff', 28, 38, 22, 10);
    }));
    // a fish in an armchair, the light of the set on it
    paint('jd_flat2', flat(['#5a4ac8', '#2a2a7a'], function (c) {
      fill(c, '#1a1444', 0, 104, 128, 24); fill(c, '#241a44', 78, 58, 40, 32); fill(c, '#9af8ff', 82, 62, 32, 24); fill(c, '#241a44', 94, 90, 8, 14);
      c.fillStyle = 'rgba(154,248,255,0.25)'; c.beginPath(); c.moveTo(82, 62); c.lineTo(20, 40); c.lineTo(20, 110); c.lineTo(82, 86); c.fill();
      fill(c, '#a83a6a', 10, 62, 12, 44); fill(c, '#a83a6a', 10, 88, 42, 18);
      fill(c, '#ffb03a', 24, 66, 24, 20); fill(c, '#ffb03a', 14, 70, 10, 12); fill(c, '#ffffff', 40, 70, 6, 6); fill(c, '#111111', 43, 72, 3, 3);
      dot(c, '#ff6a9a', 92, 72, 4); dot(c, '#ffd24a', 102, 76, 5);
    }));
    // a party: the ball, the bunting, three shrimps who came for the music
    paint('jd_flat3', flat(['#ff7ac0', '#8a3aff'], function (c) {
      dot(c, '#e8f4ff', 40, 26, 12); fill(c, '#ffffff', 34, 20, 5, 5); fill(c, '#8ac8ff', 42, 26, 5, 5);
      for (var k = 0; k < 9; k++) { c.save(); c.translate(40, 26); c.rotate(k * TAU / 9 + 0.2); fill(c, 'rgba(255,255,255,0.22)', 14, -3, 80, 6); c.restore(); }
      for (k = 0; k < 7; k++) { c.fillStyle = WASH[k]; c.beginPath(); c.moveTo(k * 19, 4 + (k % 2) * 4); c.lineTo(k * 19 + 14, 4 + (k % 2) * 4); c.lineTo(k * 19 + 7, 18); c.fill(); }
      [[24, 92], [56, 84], [96, 90]].forEach(function (p) {
        fill(c, D, p[0] - 7, p[1] - 14, 14, 30); fill(c, D, p[0] - 12, p[1] - 26, 5, 16); fill(c, D, p[0] + 7, p[1] - 30, 5, 20);
        fill(c, D, p[0] - 8, p[1] - 26, 16, 12); c.strokeStyle = D; c.lineWidth = 2; c.beginPath(); c.moveTo(p[0], p[1] - 26); c.quadraticCurveTo(p[0] + 14, p[1] - 44, p[0] + 22, p[1] - 30); c.stroke();
      });
      fill(c, '#4a1a7a', 0, 106, 128, 22);
    }));
    // curtains, half drawn, a catfish on the sill between them
    paint('jd_flat4', flat(['#fff0b0', '#ffc870'], function (c) {
      fill(c, '#c84a7a', 0, 0, 30, 118); fill(c, '#c84a7a', 98, 0, 30, 118);
      for (var k = 0; k < 4; k++) { fill(c, '#8a2a5a', 5 + k * 7, 0, 2, 118); fill(c, '#8a2a5a', 101 + k * 7, 0, 2, 118); }
      fill(c, D, 0, 112, 128, 16); fill(c, '#5a4a6a', 44, 84, 40, 28); fill(c, '#5a4a6a', 34, 92, 12, 18);
      fill(c, '#5a4a6a', 46, 74, 10, 12); fill(c, '#5a4a6a', 72, 74, 10, 12); fill(c, '#d8ff8a', 52, 92, 6, 8); fill(c, '#d8ff8a', 70, 92, 6, 8);
      c.strokeStyle = '#f4f0ff'; c.lineWidth = 2;
      [[-1, 0], [-1, 6], [1, 0], [1, 6]].forEach(function (q) { c.beginPath(); c.moveTo(64 + q[0] * 8, 102 + q[1] / 2); c.lineTo(64 + q[0] * 34, 98 + q[1] * 1.6); c.stroke(); });
    }));
    // an octopus knitting four pairs of socks at once
    paint('jd_flat5', flat(['#b8ffd8', '#4ac8a8'], function (c) {
      fill(c, '#1a4a5a', 0, 110, 128, 18); fill(c, '#ff8a5a', 40, 34, 48, 40); fill(c, '#ff8a5a', 46, 26, 36, 10);
      fill(c, '#ffffff', 48, 50, 12, 12); fill(c, '#ffffff', 68, 50, 12, 12); fill(c, '#111111', 53, 54, 5, 6); fill(c, '#111111', 71, 54, 5, 6);
      c.strokeStyle = '#ff8a5a'; c.lineWidth = 8;
      [-1, 1].forEach(function (s) { for (var k = 0; k < 4; k++) { c.beginPath(); c.moveTo(64 + s * 14, 72); c.quadraticCurveTo(64 + s * (26 + k * 12), 74 + k * 6, 64 + s * (20 + k * 11), 98 - (k % 2) * 12); c.stroke(); } });
      ['#ff4f94', '#ffd24a', '#7a7aff', '#ffffff'].forEach(function (q, k) { fill(c, q, 14 + k * 28, 92, 10, 18); fill(c, q, 14 + k * 28, 104, 17, 7); });
    }));
    // shelves to the ceiling, a lamp, a snail with its feet up
    paint('jd_flat6', flat(['#ffd8a0', '#e88a5a'], function (c) {
      fill(c, '#7a3a2a', 0, 8, 128, 4); fill(c, '#7a3a2a', 0, 34, 128, 4); fill(c, '#7a3a2a', 0, 60, 70, 4);
      var r = dice(5);
      for (var y = 0; y < 3; y++) for (var x = 2; x < (y === 2 ? 62 : 122);) { var w = 4 + r() * 6, h = 14 + r() * 7; fill(c, WASH[Math.floor(r() * 8)], x, 8 + y * 26 + 26 - h, w - 1, h); x += w; }
      fill(c, '#fff4c0', 88, 54, 28, 14); fill(c, D, 100, 68, 4, 44); fill(c, D, 0, 112, 128, 16);
      fill(c, '#8a5aa8', 18, 82, 40, 28); fill(c, '#b88ad0', 24, 88, 22, 16); fill(c, '#ffe0a0', 46, 96, 32, 14); fill(c, '#ffe0a0', 68, 82, 10, 18);
      fill(c, '#ffe0a0', 69, 72, 3, 11); fill(c, '#ffe0a0', 75, 72, 3, 11); fill(c, '#ffffff', 80, 88, 14, 12); fill(c, '#3a1e4a', 86, 88, 2, 12);
    }));
    paint('jd_door', function (c) {
      fill(c, '#2a6a8a', 0, 0, 128, 128); c.strokeStyle = '#fff4e4'; c.lineWidth = 6; c.strokeRect(8, 6, 112, 126);
      dot(c, '#e8b84a', 64, 40, 24); dot(c, '#ffe8a0', 64, 40, 18); fill(c, '#e8b84a', 62, 20, 4, 40); fill(c, '#e8b84a', 44, 38, 40, 4);
      fill(c, '#e8b84a', 44, 78, 40, 8); dot(c, '#e8b84a', 104, 72, 6); text(c, 'No. 8', 64, 108, 17, '#fff4e4');
    });
    /* A porthole's ring, bolts and all: only the ring (the glass is real). */
    paint('jd_port', function (c) {
      c.strokeStyle = '#a87820'; c.lineWidth = 17; c.beginPath(); c.arc(64, 64, 53, 0, TAU); c.stroke();
      c.strokeStyle = '#ffd870'; c.lineWidth = 11; c.beginPath(); c.arc(64, 63, 53, 0, TAU); c.stroke();
      for (var k = 0; k < 10; k++) { var a = k * TAU / 10; dot(c, '#8a5a18', 64 + Math.cos(a) * 53, 64 + Math.sin(a) * 53, 4.4); dot(c, '#fff0b8', 63 + Math.cos(a) * 53, 63 + Math.sin(a) * 53, 2); }
    });

    // --------------------------------------------------------- the wreck's
    paint('jd_poster', function (c) {
      fill(c, '#fff4e4', 0, 0, 128, 128); fill(c, '#e0503e', 5, 5, 118, 118); fill(c, '#fff4e4', 10, 10, 108, 108);
      fill(c, '#7a88a4', 34, 36, 60, 24); fill(c, '#7a88a4', 52, 24, 22, 14); fill(c, '#5a6884', 94, 42, 10, 12); dot(c, '#9af8ff', 48, 48, 6); dot(c, '#9af8ff', 66, 48, 6); dot(c, '#9af8ff', 84, 48, 6);
      fill(c, '#4ac8ff', 10, 64, 108, 10); text(c, 'KEEP THE HATCH', 64, 90, 11, '#241a44'); text(c, 'SHUT', 64, 107, 16, '#e0503e'); text(c, '(this means you, Gerald)', 64, 116, 7, '#241a44');
    });
    paint('jd_chart', function (c) {
      fill(c, '#e8f4e0', 0, 0, 128, 128); c.strokeStyle = 'rgba(60,120,160,0.35)'; c.lineWidth = 1;
      for (var k = 0; k < 9; k++) { c.beginPath(); c.moveTo(k * 16, 0); c.lineTo(k * 16, 128); c.moveTo(0, k * 16); c.lineTo(128, k * 16); c.stroke(); }
      c.fillStyle = '#e8c88a'; c.beginPath(); c.moveTo(0, 90); c.lineTo(30, 96); c.lineTo(44, 112); c.lineTo(70, 116); c.lineTo(76, 128); c.lineTo(0, 128); c.fill();
      c.strokeStyle = '#e0503e'; c.lineWidth = 3; c.setLineDash([6, 5]); c.beginPath(); c.moveTo(36, 100); c.quadraticCurveTo(70, 90, 74, 60); c.quadraticCurveTo(78, 30, 78, 12); c.stroke(); c.setLineDash([]);
      text(c, '?', 90, 22, 22, '#e0503e'); text(c, 'harbour', 22, 118, 8, '#7a5a3a'); text(c, 'here we went up', 92, 74, 7, '#241a44'); text(c, 'HERE BE US', 88, 42, 9, '#241a44');
      c.strokeStyle = '#3a6a8a'; c.lineWidth = 2; c.beginPath(); c.arc(28, 34, 15, 0, TAU); c.moveTo(28, 14); c.lineTo(28, 54); c.moveTo(8, 34); c.lineTo(48, 34); c.stroke(); text(c, 'UP', 28, 11, 8, '#3a6a8a');
    });
    paint('jd_dials', function (c) {
      fill(c, '#7a88a4', 0, 0, 128, 128); fill(c, '#8a98b4', 4, 4, 120, 120);
      [['DEPTH', 2.6], ['HEIGHT', 5.4], ['TEA', 0.4], ['HOPE', 3.6], ['SQUID', 1.2], ['LUCK', 4.4]].forEach(function (q, k) {
        var x = 23 + (k % 3) * 41, y = 32 + Math.floor(k / 3) * 60;
        dot(c, '#8a5a18', x, y, 19); dot(c, '#e8b84a', x, y, 17); dot(c, '#fffaf0', x, y, 14);
        for (var j = 0; j < 9; j++) { var a = -2.4 + j * 0.6; fill(c, j > 6 ? '#e0503e' : '#241a44', x + Math.sin(a) * 11 - 1, y - Math.cos(a) * 11 - 1, 2.4, 2.4); }
        c.strokeStyle = '#e0503e'; c.lineWidth = 2.4; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(q[1] - 2.8) * 11, y - Math.cos(q[1] - 2.8) * 11); c.stroke(); dot(c, '#241a44', x, y, 2.4);
        text(c, q[0], x, y + 29, 8, '#fff4e4');
      });
    });
    var clock = function (c, x, y, r, h, m) {
      dot(c, '#8a5a18', x, y, r + 3); dot(c, '#e8b84a', x, y, r + 1.4); dot(c, '#fffaf0', x, y, r - 1);
      for (var j = 0; j < 12; j++) fill(c, '#241a44', x + Math.sin(j * PI / 6) * r * 0.8 - 1, y - Math.cos(j * PI / 6) * r * 0.8 - 1, 2, 2);
      c.strokeStyle = '#241a44'; c.lineWidth = 3; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(h * PI / 6) * r * 0.45, y - Math.cos(h * PI / 6) * r * 0.45); c.stroke();
      c.lineWidth = 2; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(m * TAU / 60) * r * 0.72, y - Math.cos(m * TAU / 60) * r * 0.72); c.stroke();
    };
    paint('jd_clocks', function (c) {
      fill(c, '#8a5a3a', 0, 0, 128, 128); for (var k = 0; k < 6; k++) fill(c, '#7a4a2e', 0, k * 22, 128, 2);
      clock(c, 32, 34, 22, 3, 40); clock(c, 96, 34, 22, 9, 5); clock(c, 32, 92, 22, 12, 0); clock(c, 96, 92, 22, 6, 25);
      ['HERE', 'THERE', 'ELSEWHERE', 'TEA'].forEach(function (s, i) { text(c, s, i % 2 ? 96 : 32, i < 2 ? 67 : 125, 8, '#ffe8a0'); });
    });
    paint('jd_clockface', function (c) {
      dot(c, '#e8b84a', 64, 64, 62); dot(c, '#fffaf0', 64, 64, 54);
      for (var j = 0; j < 12; j++) { var a = j * PI / 6; fill(c, '#241a44', 64 + Math.sin(a) * 46 - (j % 3 ? 2 : 3.5), 64 - Math.cos(a) * 46 - (j % 3 ? 2 : 3.5), j % 3 ? 4 : 7, j % 3 ? 4 : 7); }
    });
    paint('jd_radio', function (c) {
      fill(c, '#3a4a5a', 0, 0, 128, 128); fill(c, '#1a2430', 8, 8, 72, 40); fill(c, '#5affb0', 12, 26, 64, 3);
      for (var k = 0; k < 11; k++) fill(c, '#9af8ff', 14 + k * 6, 14, 1.6, k % 5 ? 6 : 10);
      fill(c, '#ff4f94', 47, 12, 3, 32);
      for (var y = 0; y < 5; y++) for (var x = 0; x < 9; x++) dot(c, '#1a2430', 14 + x * 8, 62 + y * 8, 2.6);
      [[102, 22], [102, 52]].forEach(function (p) { dot(c, '#1a2430', p[0], p[1], 13); dot(c, '#e8b84a', p[0], p[1], 10); fill(c, '#1a2430', p[0] - 1, p[1] - 9, 3, 9); });
      c.save(); c.translate(100, 92); c.rotate(-0.08); fill(c, '#ffe87a', -24, -20, 48, 42); text(c, 'DO NOT', 0, -8, 8, '#241a44'); text(c, 'ANSWER', 0, 3, 8, '#241a44'); text(c, 'THE SQUID', 0, 14, 8, '#e0503e'); c.restore();
      fill(c, '#1a2430', 8, 104, 72, 14); for (k = 0; k < 6; k++) fill(c, WASH[k], 12 + k * 11, 107, 8, 8);
    });
    paint('jd_order', function (c) {
      fill(c, '#8a5a3a', 0, 0, 128, 128); fill(c, '#fffaf0', 7, 7, 114, 114); text(c, 'ORDERS OF THE DAY', 64, 25, 10, '#e0503e'); fill(c, '#e0503e', 14, 30, 100, 2);
      [['1. Do not sink.', 1], ['2. Do not float off.', 1], ['3. Do not panic.', 0], ['4. Feed the fish.', 0]].forEach(function (q, k) {
        text(c, q[0], 14, 50 + k * 19, 10, '#241a44', 'Georgia, serif', 'left'); if (q[1]) fill(c, '#e0503e', 12, 45 + k * 19, 98, 2.6);
      });
    });
    paint('jd_roger', function (c) {
      fill(c, '#241a44', 0, 0, 128, 128); c.strokeStyle = '#f6f0ff'; c.lineWidth = 9; c.lineCap = 'round';
      c.beginPath(); c.moveTo(24, 58); c.lineTo(104, 112); c.moveTo(104, 58); c.lineTo(24, 112); c.stroke();
      c.fillStyle = '#ff6ac8'; c.beginPath(); c.arc(64, 52, 32, PI, 0); c.lineTo(96, 62); c.lineTo(32, 62); c.fill();
      for (var k = 0; k < 5; k++) { fill(c, k % 2 ? '#ffb8e8' : '#6af0ff', 35 + k * 12.6, 60, 8, 14 + (k % 2) * 12); }
      dot(c, '#241a44', 53, 46, 6); dot(c, '#241a44', 75, 46, 6);
    });
    paint('jd_drawers', function (c) {
      fill(c, '#a87a5a', 0, 0, 128, 128);
      for (var y = 0; y < 5; y++) for (var x = 0; x < 3; x++) { fill(c, '#7a4a30', 3 + x * 42, 3 + y * 25, 39, 22); fill(c, '#d8b088', 5 + x * 42, 5 + y * 25, 35, 18); fill(c, '#fff4e4', 12 + x * 42, 7 + y * 25, 21, 8); dot(c, '#e8b84a', 22 + x * 42, 19 + y * 25, 2.4);
        text(c, ['ROUND', 'ROUNDER', 'ODD', 'SMALL', 'LOST', 'FOUND', 'PINK', 'MINE', 'NOT', 'A-C', 'BIG', 'TEA', 'X', 'IOU', 'SAND'][y * 3 + x], 22.5 + x * 42, 13.6 + y * 25, 5, '#241a44'); }
    });
    paint('jd_score', function (c) {
      fill(c, '#fffaf0', 0, 0, 128, 128); c.strokeStyle = '#241a44'; c.lineWidth = 1.2;
      for (var s = 0; s < 3; s++) { for (var k = 0; k < 5; k++) { c.beginPath(); c.moveTo(6, 26 + s * 36 + k * 5); c.lineTo(122, 26 + s * 36 + k * 5); c.stroke(); }
        for (var n = 0; n < 6; n++) { var x = 20 + n * 18, y = 26 + s * 36 + ((n * 7 + s * 3) % 9) * 2.5; c.fillStyle = WASH[(n + s * 2) % 8]; c.beginPath(); c.ellipse(x, y, 6, 4, 0, 0, TAU); c.fill(); c.beginPath(); c.moveTo(x - 5, y); c.lineTo(x - 11, y - 4); c.lineTo(x - 11, y + 4); c.fill(); fill(c, '#241a44', x + 4.6, y - 15, 1.6, 15); } }
      text(c, 'Tentacle Rag', 64, 15, 11, '#e0503e', 'Georgia, serif');
    });

    // --------------------------------------------------------------- skins
    /* A whale shark's back: rows of pale spots between pale lines. */
    paint('jd_spots', function (c) {
      var r = dice(9);
      c.strokeStyle = 'rgba(200,240,255,0.34)'; c.lineWidth = 2;
      for (var k = 0; k < 5; k++) { c.beginPath(); c.moveTo(0, 12 + k * 26); c.lineTo(128, 12 + k * 26); c.moveTo(12 + k * 26, 0); c.lineTo(12 + k * 26, 128); c.stroke(); }
      for (var y = 0; y < 5; y++) for (var x = 0; x < 10; x++) dot(c, 'rgba(230,250,255,0.92)', x * 13 + 6 + r() * 3, y * 26 + 25 + (r() - 0.5) * 8, 1.8 + r() * 2.4);
    });
    paint('jd_scales', function (c) {
      c.strokeStyle = 'rgba(20,10,60,0.28)'; c.lineWidth = 2.4;
      for (var y = 0; y < 10; y++) for (var x = -1; x < 9; x++) { c.beginPath(); c.arc(x * 16 + (y % 2) * 8 + 8, y * 14, 9, 0, PI); c.stroke(); }
      for (y = 0; y < 10; y++) for (x = -1; x < 9; x++) fill(c, 'rgba(255,255,255,0.22)', x * 16 + (y % 2) * 8 + 5, y * 14 + 2, 6, 2);
    });
    paint('jd_suckers', function (c) {
      for (var y = 0; y < 5; y++) for (var x = 0; x < 2; x++) { dot(c, 'rgba(255,220,236,0.95)', 38 + x * 52, 14 + y * 25, 11); dot(c, 'rgba(190,60,110,0.7)', 38 + x * 52, 14 + y * 25, 5); }
    });
    paint('jd_octohide', function (c) {
      var r = dice(31);
      for (var k = 0; k < 34; k++) dot(c, k % 3 ? 'rgba(255,220,120,0.34)' : 'rgba(150,20,90,0.30)', r() * 128, r() * 128, 3 + r() * 7);
    });
    paint('jd_ridges', function (c) {
      for (var y = 0; y < 8; y++) { fill(c, 'rgba(60,10,80,0.30)', 0, y * 16, 128, 5); fill(c, 'rgba(255,255,255,0.30)', 0, y * 16 + 6, 128, 3); }
      for (var x = 0; x < 4; x++) fill(c, 'rgba(60,10,80,0.16)', 14 + x * 32, 0, 4, 128);
    });
    paint('jd_bagprint', function (c) {
      fill(c, 'rgba(240,250,255,0.35)', 0, 0, 128, 128);
      text(c, 'THANK', 64, 46, 24, 'rgba(224,60,60,0.95)'); text(c, 'YOU', 64, 70, 24, 'rgba(224,60,60,0.95)'); text(c, 'come again', 64, 92, 14, 'rgba(224,60,60,0.95)');
      c.strokeStyle = 'rgba(224,60,60,0.95)'; c.lineWidth = 3; c.beginPath(); c.arc(64, 100, 11, 0.2, PI - 0.2); c.stroke();
    });
    /* The lesson: a board, and what there is to know. */
    paint('jd_lesson', function (c) {
      fill(c, '#1f5a50', 0, 0, 128, 128); c.fillStyle = 'rgba(255,255,255,0.05)'; c.fillRect(8, 30, 90, 14); c.fillRect(30, 76, 80, 12);
      text(c, 'SNAPPING', 64, 24, 18, '#fff4e4', 'Georgia, serif'); fill(c, '#ffd24a', 22, 29, 84, 2);
      [['1.', 'open'], ['2.', 'wait for it'], ['3.', 'wait for it'], ['4.', 'SNAP']].forEach(function (q, k) {
        text(c, q[0], 14, 49 + k * 18, 12, '#9af8ff', 'Georgia, serif', 'left'); text(c, q[1], 32, 49 + k * 18, k === 3 ? 15 : 12, k === 3 ? '#ff8ab8' : '#fff4e4', 'Georgia, serif', 'left');
      });
      text(c, '(mind the customers)', 64, 120, 8.5, '#a8e0d0', 'Georgia, serif');
    });
    paint('jd_label', function (c) {
      fill(c, '#ffd24a', 0, 0, 128, 128); fill(c, '#e0503e', 0, 0, 128, 20); fill(c, '#e0503e', 0, 108, 128, 20); text(c, 'SARDINE', 64, 58, 22, '#241a44'); text(c, 'was here', 64, 84, 18, '#241a44');
    });
  }
  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, point = Rigs.point, approach = Rigs.approach, approachAngle = Rigs.approachAngle;
    var T8 = Math.tan(PI / 8);
    var clocks = function (ctx) {
      return (ctx && ctx.clocks ? ctx.clocks() : null) || { ht: Rigs.clock(), hc: Rigs.clock(), lc: Rigs.clock(), bt: Rigs.clock() };
    };
    var players = function (ctx) { return ctx && ctx.players ? ctx.players() : []; };
    var twistOn = function (ctx) { var tw = ctx && ctx.twist ? ctx.twist() : null; return !!(tw && tw.on); };
    /* The nearest racer to a spot within ``radius`` (and ``dy`` up or down). */
    var near = function (ctx, at, radius, dy) {
      var best = null, bd = radius, list = players(ctx);
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos;
        if (!q) continue;
        var d = Math.hypot(q[0] - at[0], q[2] - at[2]);
        if (d < bd && Math.abs(q[1] - at[1]) < (dy || 10)) { bd = d; best = list[i]; }
      }
      return best;
    };
    /* How far the bloom has come on, 0 to 1: one number for the whole sky. */
    var bloomK = 0, bloomAt = 0;
    var bloom = function (ctx) {
      var now = Rigs.clock();              // (its own time: the machines are drawn on the race's)
      if (now !== bloomAt) {
        bloomK = approach(bloomK, twistOn(ctx) ? 1 : 0, 2.6, clamp(now - bloomAt, 0, 0.1));
        if (bloomK < 0.004) bloomK = 0;
        bloomAt = now;
      }
      return bloomK;
    };
    /* A jelly's squeeze: on its own time, or all together on the beat while
       the bloom is on. */
    var beatOf = function (ctx, t, own, k) {
      var a = squeeze(own);
      return k ? mixn(a, squeeze(clocks(ctx).bt * 0.8), k) : a;
    };
    /* A chain of boxes through points (a tentacle, an arm, a rope). */
    var strand = function (pen, pts, w0, w1, colour, o) {
      for (var i = 1; i < pts.length; i++) pen.rod(pts[i - 1], pts[i], mixn(w0, w1, i / (pts.length - 1)), typeof colour === 'string' ? colour : colour[i % colour.length], o, 'box');
    };
    /* A point on a smooth line through ``pts`` (closed, or not), u 0 to 1. */
    var along = function (pts, u, closed) {
      var n = pts.length, m = closed ? n : n - 1, x = (closed ? frac(u) : clamp(u, 0, 0.99999)) * m, i = Math.floor(x), f = x - i;
      var at = function (k) { return pts[closed ? ((k % n) + n) % n : clamp(k, 0, n - 1)]; };
      var a = at(i - 1), b = at(i), c = at(i + 1), d = at(i + 2), out = [0, 0, 0];
      for (var q = 0; q < 3; q++) {
        out[q] = 0.5 * (2 * b[q] + (c[q] - a[q]) * f + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * f * f + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * f * f * f);
      }
      return out;
    };
    var facing = function (a, b) { return Math.atan2(b[0] - a[0], b[2] - a[2]); };
    /* A frame at p looking from a toward b, nose up or down with it. */
    var heading = function (p, a, b, s) {
      var dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
      return { p: p, r: Rigs.rot(-Math.atan2(dy, Math.hypot(dx, dz)), Math.atan2(dx, dz), 0), s: s || 1 };
    };

    // ------------------------------------------------------------ a jelly
    /* A jellyfish, all of boxes: a bell of glass slabs stacked to a dome,
       each tier four of them crossed so that it comes out eight-sided; four
       lit horseshoes inside; a hem of lappets that beats a moment behind the
       bell; ribbons down the middle and tentacles trailing from the hem.

       o: r, h (the bell's radius and height), pal (one of JELLIES), t, sq (its
       squeeze, 0 to 1), lag (the hem's), seed, q (0 far off, 1, 2 close up),
       a (its glass's alpha), arms, len, tent, tl, wash (0 to 1, the bloom). */
    var DOME = [[1.0, 0.0, 0.16], [0.97, 0.16, 0.34], [0.88, 0.34, 0.54], [0.74, 0.54, 0.72], [0.54, 0.72, 0.87], [0.28, 0.87, 1.0]];
    var DOME3 = [[1.0, 0.0, 0.34], [0.84, 0.34, 0.7], [0.5, 0.7, 1.0]];
    var jelly = function (pen, f, o) {
      var t = o.t, sq = o.sq || 0, R = o.r * (1 - 0.2 * sq), H = (o.h || o.r * 0.85) * (1 + 0.18 * sq);
      var a = o.a === undefined ? 0.3 : o.a, q = o.q === undefined ? 2 : o.q, seed = o.seed || 0, pal = o.pal || JELLIES[0];
      var w1 = o.wash || 0, c = pal.c, c2 = pal.c2, core = pal.core, rim = pal.rim, i, k;
      if (w1 > 0.02) {
        c = blend(c, wash(seed, t), w1); c2 = blend(c2, wash(seed + 2, t), w1);
        rim = blend(rim, wash(seed + 4, t), w1); core = blend(core, '#ffffff', w1 * 0.6);
      }
      if (q <= 0) {
        // far off: a cross of glass, its light, three threads
        pen.part(f, 'box', [0, H * 0.4, 0], [R * 1.7, H * 0.8, R * 1.2], c, { a: Math.min(1, a * 2.0) });
        pen.part(f, 'box', [0, H * 0.4, 0], [R * 1.2, H * 0.8, R * 1.7], c2, { a: Math.min(1, a * 2.0) });
        pen.part(f, 'box', [0, H * 0.42, 0], [R * 0.8, H * 0.3, R * 0.8], core, { m: 'neon', a: Math.min(1, a * 3.4) });
        pen.part(f, 'box', [0, 0, 0], [R * 1.75, H * 0.12, R * 1.75], rim, { m: 'neon', a: Math.min(1, a * 2.2) });
        for (k = 0; k < 3; k++) {
          var fa = k * TAU / 3 + seed, fl = R * (1.6 + hash(seed + k) * 1.2);
          pen.part(f, 'box', [Math.cos(fa) * R * 0.55 + Math.sin(t + k + seed) * R * 0.2, -fl / 2, Math.sin(fa) * R * 0.55],
                   [R * 0.1, fl, R * 0.1], rim, { m: 'neon', a: Math.min(1, a * 1.8) });
        }
        return;
      }
      var tiers = q >= 2 ? DOME : DOME3;
      for (i = 0; i < tiers.length; i++) {
        var tr = tiers[i], w = 2 * R * tr[0], h = H * (tr[2] - tr[1]), y = H * (tr[1] + tr[2]) / 2;
        var col = i === 0 ? rim : (i % 2 ? c : c2);
        if (q >= 2) {
          for (k = 0; k < 4; k++) pen.part(f, 'box', [0, y, 0], [w, h, w * T8], col, { ry: k * PI / 4, a: a, m: 'glass' });
        } else {
          pen.part(f, 'box', [0, y, 0], [w * 0.8, h, w * 0.8], col, { a: a * 1.5, m: 'glass' });
          pen.part(f, 'box', [0, y, 0], [w * 0.8, h, w * 0.8], col, { ry: PI / 4, a: a * 1.5, m: 'glass' });
        }
      }
      // the four horseshoes
      for (i = 0; i < 4; i++) {
        var ga = i * PI / 2 + PI / 4, gx = Math.cos(ga) * R * 0.36, gz = Math.sin(ga) * R * 0.36;
        pen.part(f, 'box', [gx, H * 0.5, gz], [R * 0.34, H * 0.12, R * 0.34], core, { ry: -ga, m: 'neon', a: 0.95 });
        if (q >= 2) pen.part(f, 'box', [gx, H * 0.5, gz], [R * 0.16, H * 0.14, R * 0.16], c, { ry: -ga, m: 'neon', a: 0.95 });
      }
      // the hem
      var nl = q >= 2 ? 16 : 8, wide = TAU * R / nl, lag = o.lag === undefined ? sq : o.lag;
      for (i = 0; i < nl; i++) {
        var la = i / nl * TAU, flap = 0.25 + 0.5 * lag + 0.12 * Math.sin(t * 3 + i * 1.7 + seed);
        var L = child(f, [Math.cos(la) * R * 0.98, 0, Math.sin(la) * R * 0.98], 0, PI / 2 - la, 0);
        pen.part(child(L, [0, 0, 0], -flap, 0, 0), 'box', [0, -R * 0.09, 0], [wide * 0.72, R * 0.2, R * 0.05],
                 i % 2 ? rim : core, { m: 'neon', a: 0.85 });
      }
      // the ribbons
      var arms = o.arms === undefined ? 4 : o.arms, len = o.len || R * 2.4, segs = q >= 2 ? 7 : 4, s, u, p, prev;
      for (i = 0; i < arms; i++) {
        var ra = i / arms * TAU + 0.4;
        prev = null;
        for (s = 0; s <= segs; s++) {
          u = s / segs;
          var amp = R * 0.26 * u;
          p = point(f, [Math.cos(ra) * R * 0.16 + Math.sin(t * 1.3 - u * 4 + i * 1.9 + seed) * amp, -u * len * (1 - 0.08 * sq),
                        Math.sin(ra) * R * 0.16 + Math.cos(t * 1.1 - u * 3.6 + i * 2.3 + seed) * amp]);
          if (prev) pen.rod(prev, p, R * 0.2 * (1 - u * 0.7) * f.s, s % 2 ? core : c2, { a: 0.72, m: 'glass' }, 'box');
          prev = p;
        }
      }
      // the tentacles
      var nt = o.tent === undefined ? (q >= 2 ? 8 : 5) : o.tent, tl = o.tl || len * 1.35, ts = q >= 2 ? 5 : 3;
      for (i = 0; i < nt; i++) {
        var ta = i / nt * TAU + 0.2, own = 0.8 + 0.2 * hash(i + seed);
        prev = null;
        for (s = 0; s <= ts; s++) {
          u = s / ts;
          var am = R * 0.3 * u;
          p = point(f, [Math.cos(ta) * R * (0.92 - 0.3 * u) + Math.sin(t * 1.2 - u * 5 + i * 1.3 + seed) * am, -u * tl * own,
                        Math.sin(ta) * R * (0.92 - 0.3 * u) + Math.cos(t * 1.0 - u * 4.4 + i * 2.1 + seed) * am]);
          if (prev) pen.rod(prev, p, Math.max(0.08, R * 0.035) * f.s, rim, { a: 0.6, m: 'neon' }, 'box');
          prev = p;
        }
      }
    };
    /* How much of a jelly to draw at this distance for its size. */
    var detail = function (away, r) { return away < 16 + r * 7 ? 2 : (away < 60 + r * 14 ? 1 : 0); };

    // ------------------------------------------------------ the sky and sea
    // where the moon stands (the .py's SKY["sun"]): far enough off to go with you
    var MOON = [-0.220, 0.499, 0.838];
    /* The moon.  It has tentacles.  It hangs where the light comes from,
       pearl white, and every so often it squeezes. */
    Rigs.register('jd_moon', function (spec) {
      var R = spec.r || 60;
      return {
        radius: 4000,
        draw: function (pen, t, c) {
          var e = pen.eye || spec.p, k = bloom(c), sq = beatOf(c, t, t / 7.5, k);
          var f = frame([e[0] + MOON[0] * 600, e[1] + MOON[1] * 600 + sq * 6, e[2] + MOON[2] * 600], 0.4 + t * 0.01, 1);
          for (var g = 0; g < 4; g++) {
            pen.part(f, 'sph', [0, R * 0.3, 0], [R * (2.8 + g * 1.3), R * (2.5 + g * 1.2), R * (2.8 + g * 1.3)], '#dcd0ff', { m: 'neon', a: 0.06 + 0.02 * sq });
          }
          jelly(pen, f, { r: R, h: R * 0.95, t: t * 0.5, sq: sq, lag: squeeze(t / 7.5 - 0.07), pal: JELLIES[3], a: 0.55, q: 2, len: R * 2.6, tl: R * 4.0,
                          tent: 10, wash: k * 0.5 });
        }
      };
    });

    /* Its light on the water: a path of broken glints that always lies
       between you and the moon, the way a moon's does. */
    Rigs.register('jd_glade', function (spec) {
      var y = spec.p[1], yaw = Math.atan2(MOON[0], MOON[2]), ux = Math.sin(yaw), uz = Math.cos(yaw), tilt = Math.asin(MOON[1]);
      return {
        radius: 4000,
        draw: function (pen, t, c) {
          var e = pen.eye || spec.p, up = Math.max(6, e[1] - y), mid = up / Math.tan(tilt), k = bloom(c), STEP = 9;
          var base = e[0] * ux + e[2] * uz, first = Math.ceil((base + mid * 0.42) / STEP);
          for (var i = 0; i < 74; i++) {
            var cell = first + i, s = cell * STEP - base;
            if (s > 820) break;
            var wide = 12 + Math.max(0, s - mid) * 0.10 + up * 0.10 * Math.exp(-Math.pow((s - mid) / (mid * 0.6), 2));
            for (var j = 0; j < 2; j++) {
              var h1 = hash(cell * 1.7 + j * 31.3), h2 = hash(cell * 3.1 + j * 17.9), tw = Math.sin(t * (1.3 + h2 * 2.2) + h1 * 40);
              if (tw < -0.25) continue;
              var off = (h1 - 0.5) * 2 * wide * (0.55 + 0.45 * h2) + Math.sin(t * 0.7 + cell) * 1.6;
              var w = (3.2 + h2 * 9 + s * 0.014) * (0.6 + 0.4 * tw);
              pen.part({ p: [e[0] + ux * s + uz * off, y + 0.3 + j * 0.05, e[2] + uz * s - ux * off], r: Rigs.rot(0, yaw, 0), s: 1 }, 'box', [0, 0, 0],
                       [w, 0.1, 0.7 + s * 0.006], k > 0.02 ? blend('#efe6ff', wash(i, t), k * 0.7) : '#efe6ff', { m: 'neon', a: 0.22 + 0.5 * Math.max(0, tw) });
            }
          }
        }
      };
    });

    /* The sea under everything: sparks of light coming and going on it, small
       crests running before the wind, and the glow of very big, very slow
       things a long way down. */
    Rigs.register('jd_sea', function (spec) {
      var y = spec.p[1], R = spec.r || 420, n = spec.n || 150;
      return {
        radius: 900,
        draw: function (pen, t, c) {
          var k = bloom(c), f = frame(spec.p, 0, 1), i, a, d;
          for (i = 0; i < n; i++) {
            a = hash(i * 1.7) * TAU; d = Math.sqrt(hash(i * 3.3)) * R;
            var tw = Math.sin(t * (0.7 + hash(i) * 1.4) + i * 2.1);
            if (tw < 0.1) continue;
            pen.part(f, 'box', [Math.cos(a) * d, 0.3, Math.sin(a) * d], [1.6 + tw * 3.4, 0.1, 0.5 + tw * 0.4], i % 4 ? CYAN : PEARL, { ry: 0.3 * Math.sin(i), m: 'neon', a: 0.6 * tw });
          }
          for (i = 0; i < 90; i++) {
            var u = frac(t * 0.008 + hash(i * 2.3)), e = Math.sin(u * PI) * (0.6 + 0.4 * Math.sin(t * 0.8 + i));
            pen.part(f, 'box', [(u - 0.5) * 2.2 * R, 0.14 + (i % 5) * 0.02, (hash(i * 5.9) - 0.5) * 2.2 * R], [0.8, 0.1, 7 + hash(i * 7.1) * 13], '#58d8dc', { ry: 0.22 * Math.sin(i * 1.3), a: 0.5 * e });
          }
          for (i = 0; i < 7; i++) {
            var ga = i * 1.9 + t * 0.012 * (i % 2 ? 1 : -1), gd = 70 + i * 48, sq = beatOf(c, t, t / (6 + i) + i * 0.3, k), gr = (22 + i * 5) * (1 - 0.18 * sq);
            var g = child(f, [Math.cos(ga) * gd, 0.18 + i * 0.012, Math.sin(ga) * gd], 0, i + t * 0.02, 0), pal = JELLIES[i % 3];
            for (var q = 0; q < 4; q++) pen.part(g, 'box', [0, 0, 0], [gr * 2, 0.05, gr * 2 * T8], blend(pal.c, '#9ae8ff', 0.4), { ry: q * PI / 4, m: 'neon', a: 0.07 + 0.05 * k });
            for (q = 0; q < 4; q++) {
              var oa = q * PI / 2 + PI / 4;
              pen.part(g, 'box', [Math.cos(oa) * gr * 0.36, 0.06, Math.sin(oa) * gr * 0.36], [gr * 0.3, 0.05, gr * 0.3], pal.core, { ry: -oa, m: 'neon', a: 0.22 });
            }
          }
        }
      };
    });

    /* Moons by the hundred: little jellies coming up out of the sea all
       round the course and away overhead, like lanterns let go at a
       festival.  When the bloom is on there are twice as many. */
    Rigs.register('jd_lanterns', function (spec) {
      var n = spec.n || 90, r0 = spec.r0 || 180, r1 = spec.r1 || 330, y0 = spec.p[1], y1 = spec.top || 230, seed = spec.seed || 0;
      return {
        radius: r1 + 700,
        draw: function (pen, t, c) {
          var k = bloom(c), m = Math.round(n * (1 + k));
          for (var i = 0; i < m; i++) {
            var h1 = hash(i * 1.31 + seed), h2 = hash(i * 2.77 + seed), h3 = hash(i * 4.19 + seed);
            var u = frac(t * (0.006 + 0.007 * h2) + h3), own = t * (0.3 + h1 * 0.25) + i * 0.31;
            var sq = beatOf(c, t, own, k), a = h1 * TAU + t * 0.004 * (h2 - 0.5), d = r0 + (r1 - r0) * h2;
            var r = 1.2 + h3 * h3 * 4.4, fade = Math.min(1, u * 9) * Math.min(1, (1 - u) * 7) * (i < n ? 1 : k);
            if (fade < 0.03) continue;
            var x = spec.p[0] + Math.cos(a) * d + Math.sin(t * 0.11 + i) * 7, z = spec.p[2] + Math.sin(a) * d + Math.cos(t * 0.09 + i * 1.7) * 7;
            var y = y0 + (y1 - y0) * u + sq * r * 0.5, away = pen.away([x, y, z]);
            jelly(pen, frame([x, y, z], i, 1), { r: r, t: t, sq: sq, lag: squeeze(own - 0.08), pal: JELLIES[i % 5], seed: i, q: away < 74 ? 1 : 0, a: 0.32 * fade, wash: k });
          }
        }
      };
    });

    /* The stars down here (up here) are starfish, turning over slowly, five
       arms each; now and then one lets go and falls. */
    Rigs.register('jd_stars', function (spec) {
      var n = spec.n || 60, R = spec.r || 520;
      return {
        radius: 4000,
        draw: function (pen, t, c) {
          var k = bloom(c), e = pen.eye || spec.p;
          for (var i = 0; i < n; i++) {
            var a = hash(i * 9.1) * TAU, up = 0.24 + hash(i * 5.3) * 1.15, cu = Math.cos(up);
            var p = [e[0] + Math.cos(a) * cu * R, e[1] + Math.sin(up) * R, e[2] + Math.sin(a) * cu * R];
            var tw = 0.55 + 0.45 * Math.sin(t * (0.6 + hash(i) * 1.6) + i * 2.3), s = 1.4 + hash(i * 2.9) * 3.0;
            var f = { p: p, r: Rigs.rot(-up, Math.atan2(e[0] - p[0], e[2] - p[2]), t * 0.1 * (i % 2 ? 1 : -1) + i), s: 1 };
            var col = ['#ffffff', '#ffd8f0', '#c8f4ff', '#fff0b8'][i % 4];
            if (k > 0.02) col = blend(col, wash(i, t), k * 0.6);
            if (s > 2.3) {
              for (var q = 0; q < 5; q++) {
                var b = q * TAU / 5;
                pen.part(f, 'box', [-Math.sin(b) * s * 0.75, Math.cos(b) * s * 0.75, 0], [s * 0.5, s * 1.5, 0.2], col, { rz: b, m: 'neon', a: 0.35 + 0.6 * tw });
              }
            } else {
              pen.part(f, 'box', [0, 0, 0], [s, s, 0.2], col, { m: 'neon', a: 0.3 + 0.65 * tw });
              pen.part(f, 'box', [0, 0, 0], [s, s, 0.2], col, { rz: PI / 4, m: 'neon', a: 0.3 + 0.65 * tw });
            }
          }
          // one lets go
          var u = frac(t / 11), cy = Math.floor(t / 11), sa = hash(cy * 3.7) * TAU, w = u / 0.16;
          if (w < 1) {
            var hx = e[0] + Math.cos(sa) * 330 + w * 120, hy = e[1] + 330 - w * 190, hz = e[2] + Math.sin(sa) * 330 - w * 60;
            for (var j = 0; j < 9; j++) {
              pen.part(frame([hx - j * 5, hy + j * 8, hz + j * 2.6], 0, 1), 'box', [0, 0, 0], [3 - j * 0.3, 3 - j * 0.3, 0.6], j ? '#ffd8f0' : '#ffffff', { rz: t * 5, rx: 0.6, m: 'neon', a: (1 - j / 9) * Math.sin(w * PI) });
            }
          }
        }
      };
    });

    /* The other sea, from underneath: a net of light that never lies still. */
    Rigs.register('jd_surface', function (spec) {
      var R = spec.r || 320, y = spec.p[1];
      return {
        radius: 900,
        draw: function (pen, t, c) {
          var k = bloom(c), N = 9, M = 12, i, j;
          var knot = function (a, b, way) {
            var u = (a / M - 0.5) * 2 * R, v = ((b + 0.5) / N - 0.5) * 2 * R;
            var s = Math.sin(t * 0.35 + a * 0.9 + b * 1.7 + way) * 17 + Math.sin(t * 0.22 - a * 1.6 + b * 0.8) * 13;
            return way ? [spec.p[0] + v + s, y, spec.p[2] + u] : [spec.p[0] + u, y, spec.p[2] + v + s];
          };
          for (var way = 0; way < 2; way++) for (j = 0; j < N; j++) for (i = 0; i < M; i++) {
            var p = knot(i, j, way), q = knot(i + 1, j, way), mx = (p[0] + q[0]) / 2 - spec.p[0], mz = (p[2] + q[2]) / 2 - spec.p[2], d = Math.hypot(mx, mz) / R;
            var lit = 0.5 + 0.5 * Math.sin(t * 0.9 + i * 2.3 + j * 3.1 + way * 2);
            if (d > 1.05) continue;
            var mid = [(p[0] + q[0]) / 2, y, (p[2] + q[2]) / 2], bow = Math.sin(t * 0.5 + i * 1.9 + j * 2.7) * 7, a = (0.035 + 0.15 * lit) * (1 - d * d * 0.8), w = 0.8 + lit * 2.0;
            mid[way ? 0 : 2] += bow;
            var col = k > 0.02 ? blend('#a8f4ff', wash(i + j, t), k) : '#a8f4ff';
            pen.rod(p, mid, w, col, { m: 'neon', a: a * (1 + k) }, 'box'); pen.rod(mid, q, w * 0.86, col, { m: 'neon', a: a * (1 + k) }, 'box');
          }
        }
      };
    });

    /* A boat on it, seen from below: a clinker hull, its keel and rudder, the
       lamp on its stern lighting the water round it.  One of them (``line``)
       has a line down, with a cake on the hook. */
    Rigs.register('jd_keel', function (spec) {
      var s = spec.s || 1.5, seed = spec.seed || 0;
      return {
        radius: 260,
        draw: function (pen, t, c) {
          var f = child(frame([spec.p[0], spec.p[1] - 0.6, spec.p[2]], spec.yaw + Math.sin(t * 0.13 + seed) * 0.16, s), [0, Math.sin(t * 0.7 + seed) * 0.5, 0], Math.sin(t * 0.6 + seed) * 0.05, 0, Math.sin(t * 0.8 + seed) * 0.09);
          var rows = [[5.6, 16, 0], [5.0, 14.6, -1.0], [3.8, 12.6, -1.9], [2.2, 10, -2.7]], colours = [['#c8503a', '#f6e8d0'], ['#2f7ab8', '#f6e8d0'], ['#3a9a6a', '#ffe08a'], ['#8a4ab8', '#ffd0e8']][Math.floor(seed) % 4];
          for (var i = 0; i < 4; i++) {
            pen.part(f, 'box', [0, rows[i][2], 0], [rows[i][0], 1.0, rows[i][1]], colours[i % 2]);
            pen.part(f, 'box', [0, rows[i][2], rows[i][1] / 2 + 0.9], [rows[i][0] * 0.55, 1.0, 1.8], colours[i % 2]);
          }
          pen.part(f, 'box', [0, -3.6, -0.6], [0.6, 1.4, 11], '#5a3a2a');
          pen.part(f, 'box', [0, -2.4, -8.6], [0.4, 3.6, 1.6], '#5a3a2a', { ry: Math.sin(t * 0.5 + seed) * 0.4 });
          pen.part(f, 'box', [0, 1.6, -7], [1.2, 1.2, 1.2], '#ffd87a', { m: 'neon' });
          for (i = 0; i < 3; i++) pen.part(f, 'box', [0, 0.7 + i * 0.05, 0], [16 + i * 9, 0.2, 24 + i * 9], '#ffe8b0', { m: 'neon', a: 0.10 - i * 0.025, ry: i * 0.4 });
          if (!spec.line) return;
          // the line, the cake, and whoever is thinking about it
          var tug = Math.sin(t * 0.5) > 0.93 ? Math.sin(t * 14) * 0.6 : 0, long = 74 + Math.sin(t * 0.33) * 3 + tug, top = point(f, [2.6, 0, 2]);
          var x = top[0] + Math.sin(t * 0.4) * 2.4, y = top[1] - long, z = top[2] + Math.cos(t * 0.3) * 2;
          pen.rod(top, [x, y, z], 0.14, '#fff4e4', { a: 0.8 }, 'box');
          var g = frame([x, y, z], t * 0.4, 1);
          pen.part(g, 'box', [0, -0.4, 0], [0.24, 1.6, 0.24], STEEL, { m: 'metal' });
          pen.part(g, 'box', [0.4, -1.3, 0], [1.0, 0.24, 0.24], STEEL, { m: 'metal' });
          pen.part(g, 'box', [0, -1.7, 0], [2.0, 1.2, 2.0], '#d8a878'); pen.part(g, 'box', [0, -0.9, 0], [2.2, 0.6, 2.2], '#ff8ac8'); pen.part(g, 'box', [0, -0.4, 0], [0.6, 0.6, 0.6], '#e0303a');
          var a = t * 0.5, fp = [x + Math.cos(a) * 5, y - 1 + Math.sin(t) * 0.7, z + Math.sin(a) * 5];
          fishy(pen, frame(fp, Math.atan2(-Math.sin(a), Math.cos(a)), 1.7), t, ORANGE, '#ffffff', 2.0);
        }
      };
    });

    /* A small fish in frame f, facing +z: two boxes, a tail, an eye. */
    var fishy = function (pen, f, t, c, c2, beat, dec) {
      var w = Math.sin(t * (beat || 6)) * 0.35;
      pen.part(f, 'box', [0, 0, 0.1], [0.34, 0.8, 1.3], c, dec ? { dec: dec, dw: 1 } : undefined);
      pen.part(f, 'box', [0, 0, 0.35], [0.37, 0.84, 0.26], c2);
      pen.part(f, 'box', [0, 0.52, 0], [0.12, 0.34, 0.7], c2);
      var tl = child(f, [0, 0, -0.55], 0, w, 0);
      pen.part(tl, 'box', [0, 0, -0.35], [0.14, 0.9, 0.5], c2);
      pen.part(f, 'box', [0.19, 0.12, 0.55], [0.06, 0.2, 0.2], INK); pen.part(f, 'box', [-0.19, 0.12, 0.55], [0.06, 0.2, 0.2], INK);
    };

    /* Moonlight coming down through it, in slanting shafts. */
    Rigs.register('jd_shafts', function (spec) {
      var spots = spec.spots || [];
      return {
        radius: 900,
        draw: function (pen, t, c) {
          var k = bloom(c), y1 = spec.p[1], tilt = 0.5;
          for (var i = 0; i < spots.length; i++) {
            for (var j = 0; j < 3; j++) {
              var s = spots[i], on = 0.5 + 0.5 * Math.sin(t * (0.21 + j * 0.07) + i * 2.1 + j * 1.9), long = 190, r = s[2] * (0.3 + 0.16 * j);
              var x = s[0] + Math.sin(t * 0.09 + i + j * 2) * s[2] * 0.5, z = s[1] + Math.cos(t * 0.07 + i * 1.3 + j) * s[2] * 0.5;
              var a = [x + MOON[0] * long * tilt, y1, z + MOON[2] * long * tilt], b = [x - MOON[0] * 10, y1 - long, z - MOON[2] * 10];
              pen.rod(a, b, r, k > 0.02 ? blend('#c8d8ff', wash(i + j, t), k * 0.7) : '#c8d8ff', { m: 'neon', a: (0.028 + 0.036 * on) * (1 + k * 0.6) }, 'box');
            }
          }
        }
      };
    });

    /* The bloom itself: rings of light going out from the great jelly over the
       whole sky on every beat, and petals coming down. */
    Rigs.register('jd_wash', function (spec) {
      var hub = [spec.p[0], 112, spec.p[2]];
      return {
        radius: 4000,
        draw: function (pen, t, c) {
          var k = bloom(c);
          if (k < 0.02) return;
          var b = clocks(c).bt * 0.8, i, j;
          for (j = 0; j < 3; j++) {
            var u = frac(b / 3 + j / 3), r = 46 + u * 300, n = 40;
            for (i = 0; i < n; i++) {
              var a = i / n * TAU + j;
              pen.part(frame([hub[0] + Math.cos(a) * r, hub[1] - u * 46 + Math.sin(a * 5 + t * 2) * 3, hub[2] + Math.sin(a) * r], -a, 1), 'box', [0, 0, 0],
                       [1.4 + 3 * (1 - u), 2.4 * (1 - u) + 0.3, TAU * r / n * 0.8], wash(i * 0.4 + j * 2, t), { m: 'neon', a: 0.55 * k * (1 - u) });
            }
          }
          var e = pen.eye || hub;
          for (i = 0; i < 70; i++) {
            var h = hash(i * 3.7), v = frac(t * (0.05 + h * 0.05) + hash(i * 1.9)), x = (hash(i * 7.3) - 0.5) * 120, z = (hash(i * 5.1) - 0.5) * 120;
            pen.part(frame([e[0] + x + Math.sin(t + i) * 3, e[1] + 34 - v * 60, e[2] + z + Math.cos(t * 0.8 + i) * 3], t + i, 1), 'box', [0, 0, 0], [0.9, 0.12, 0.6], WASH[i % 8],
                     { rx: t * 1.3 + i, rz: i, m: 'neon', a: 0.8 * k * Math.sin(v * PI) });
          }
        }
      };
    });

    // ========================================================= the great one
    /* What moves of the great jelly: her hem beating, twenty-four tentacles
       down past everything, four frilled arms down from her mouth, lights
       running up her ribs, a glow round her that comes and goes.  (Her glass
       and what you stand on are the map's.) */
    Rigs.register('jd_great', function (spec) {
      var R = spec.r, seen = [];
      return {
        radius: 400,
        event: function (kind, msg) { if (kind === 'cp' && msg && msg.finish) seen.push(Rigs.clock()); },
        draw: function (pen, t, c) {
          var k = bloom(c), own = t / 5.2, sq = beatOf(c, t, own, k), lag = k ? sq : squeeze(own - 0.09), f = frame(spec.p, 0, 1), i, s, u, p, prev;
          var tint = function (a, n) { return k > 0.02 ? blend(a, wash(n, t), k) : a; };
          // the glow, breathing
          for (i = 0; i < 3; i++) pen.part(f, 'sph', [0, 4, 0], [R * (2.12 + i * 0.36), 74 + i * 15, R * (2.12 + i * 0.36)], tint(i ? VIOLET : PINK, i), { m: 'neon', a: (0.075 - i * 0.02) * (1 + 0.7 * sq + 0.9 * k) });
          // the hem: thirty-two lappets, long and short
          var n = 32, wide = TAU * R / n;
          for (i = 0; i < n; i++) {
            var a = (i + 0.5) / n * TAU, flap = 0.12 + 0.55 * lag + 0.08 * Math.sin(t * 1.6 + i * 1.7), long = i % 2 ? 6.4 : 8.8;
            var L = child(f, [Math.sin(a) * R, 0.4, Math.cos(a) * R], 0, a, 0), M1 = child(L, [0, 0, 0], -flap, 0, 0);
            pen.part(M1, 'box', [0, -long * 0.3, 0], [wide * 0.86, long * 0.6, 0.7], tint(i % 2 ? CYAN : PINK, i), { m: 'neon', a: 0.72 });
            var M2 = child(M1, [0, -long * 0.6, 0], -flap * 0.8, 0, 0);
            pen.part(M2, 'box', [0, -long * 0.2, 0], [wide * 0.56, long * 0.4, 0.6], tint(i % 2 ? PEARL : GOLD, i), { m: 'neon', a: 0.8 });
          }
          // the tentacles, a light running down each
          for (i = 0; i < 24; i++) {
            var ta = (i + 0.5) / 24 * TAU + 0.06, tl = 96 + hash(i * 3.1) * 34, segs = 11;
            prev = null;
            for (s = 0; s <= segs; s++) {
              u = s / segs;
              var am = 8 * u, rr = R * (0.97 - 0.24 * u);
              p = [spec.p[0] + Math.sin(ta) * rr + Math.sin(t * 0.55 - u * 5 + i * 1.3) * am, spec.p[1] - 2 - u * tl * (1 - 0.05 * sq), spec.p[2] + Math.cos(ta) * rr + Math.cos(t * 0.48 - u * 4.4 + i * 2.1) * am];
              if (prev) {
                var hot = Math.max(0, 1 - Math.abs(frac(t * 0.16 + i * 0.29) * 1.3 - 0.15 - u) * 7);
                pen.rod(prev, p, mixn(1.0, 0.34, u) * (1 + hot * 0.9), hot > 0.3 ? '#ffffff' : tint(i % 3 ? CYAN : '#c8a8ff', i), { m: 'neon', a: 0.5 + 0.45 * hot }, 'box');
              }
              prev = p;
            }
            if (i % 2 === 0) pen.part(frame(prev, t + i, 1), 'box', [0, 0, 0], [1.6, 1.6, 1.6], GOLD, { m: 'neon', a: 0.9 });
          }
          // the four arms of her mouth: ribbons, frilled both sides
          for (i = 0; i < 4; i++) {
            var ra = i * PI / 2 + PI / 4;
            prev = null;
            for (s = 0; s <= 13; s++) {
              u = s / 13;
              var sway = 7 * u;
              p = [spec.p[0] - 14 + Math.cos(ra) * 6.4 + Math.sin(t * 0.6 - u * 5 + i * 1.6) * sway, spec.p[1] - 22 - u * 88, spec.p[2] + Math.sin(ra) * 6.4 + Math.cos(t * 0.52 - u * 4.4 + i * 2.2) * sway];
              if (prev) {
                var tw = ra + u * 3.4 + Math.sin(t * 0.4 + i) * 0.5, w = mixn(6.6, 1.6, u), g = heading([(p[0] + prev[0]) / 2, (p[1] + prev[1]) / 2, (p[2] + prev[2]) / 2], prev, p, 1), len = Math.hypot(p[0] - prev[0], p[1] - prev[1], p[2] - prev[2]);
                g = child(g, [0, 0, 0], 0, 0, tw);
                pen.part(g, 'box', [0, 0, 0], [w, 0.5, len * 1.04], tint(s % 2 ? '#ff8ad8' : '#d86aff', i + s), { m: 'glass', a: 0.62 });
                for (var e = -1; e <= 1; e += 2) pen.part(g, 'box', [e * w * 0.5, Math.sin(s * 2 + t * 2 + e) * 0.5, 0], [0.9, 1.5, len * 0.72], tint(s % 2 ? GOLD : '#ffd0f0', i), { m: 'neon', a: 0.85, rx: e * 0.3 });
              }
              prev = p;
            }
          }
          // a light up each rib in turn
          for (i = 0; i < 16; i++) {
            var up = frac(t * 0.22 + i / 16), th = up * 1.32, br = R * Math.cos(th), by = 34 * Math.sin(th) / Math.sin(1.32), ba = i * TAU / 16;
            pen.part(f, 'box', [Math.sin(ba) * (br + 1.2), by, Math.cos(ba) * (br + 1.2)], [2.2, 2.2, 2.2], tint(GOLD, i), { m: 'neon', a: Math.sin(up * PI) });
          }
          // somebody is home: a ring of light off the crown for each
          for (i = seen.length - 1; i >= 0; i--) {
            var age = t - seen[i];
            if (age > 2.4) { seen.splice(i, 1); continue; }
            for (s = 0; s < 24; s++) pen.part(f, 'box', [Math.sin(s / 24 * TAU) * (14 + age * 40), 36 - age * 9, Math.cos(s / 24 * TAU) * (14 + age * 40)], [4 + age * 4, 1.4, 1.4], WASH[s % 8], { ry: s / 24 * TAU, m: 'neon', a: 1 - age / 2.4 });
          }
        }
      };
    });

    /* Her court: small ones in a ring about the crown, rising and dipping one
       after another, and all turning to whoever gets there. */
    Rigs.register('jd_court', function (spec) {
      var n = spec.n || 9, R = spec.r || 24;
      return {
        radius: R + 20,
        draw: function (pen, t, c) {
          var k = bloom(c);
          for (var i = 0; i < n; i++) {
            var a = i * TAU / n + t * 0.13, own = t * 0.3 + i / n, sq = beatOf(c, t, own, k), p = [spec.p[0] + Math.cos(a) * R, spec.p[1] + Math.sin(t * 0.5 + i * TAU / n * 2) * 4 + sq * 1.4, spec.p[2] + Math.sin(a) * R];
            jelly(pen, child(frame(p, -a, 1), [0, 0, 0], 0, 0, 0.22), { r: 2.6, t: t, sq: sq, lag: k ? sq : squeeze(own - 0.09), pal: JELLIES[i % 5], seed: i * 2, q: Math.min(1, detail(pen.away(p), 2.6)), len: 6, tent: 4, a: 0.4, wash: k });
          }
        }
      };
    });

    /* Jellies about the place, minding their own business. */
    Rigs.register('jd_drifters', function (spec) {
      var spots = spec.spots || [];
      return {
        radius: 900,
        draw: function (pen, t, c) {
          var k = bloom(c);
          for (var i = 0; i < spots.length; i++) {
            var q = spots[i], own = t * (0.16 + 0.05 * hash(i)) + i * 0.41, sq = beatOf(c, t, own, k);
            var p = [q[0] + Math.sin(t * 0.07 + i * 2) * 9, q[1] + Math.sin(t * 0.11 + i) * 6 + sq * q[3] * 0.35, q[2] + Math.cos(t * 0.06 + i * 1.4) * 9];
            jelly(pen, frame(p, i, 1), { r: q[3], t: t * 0.8, sq: sq, lag: k ? sq : squeeze(own - 0.09), pal: JELLIES[q[4] % 5], seed: i * 3, q: detail(pen.away(p), q[3]), wash: k });
          }
        }
      };
    });

    /* One that carries something: ties down to its corners.  The ones that
       hold the wreck up (``strain``) are finding it heavy. */
    Rigs.register('jd_porter', function (spec) {
      var R = spec.r || 9, ties = spec.ties || [], seed = hash(spec.p[0] * 0.13 + spec.p[2] * 0.29) * 9;
      return {
        radius: 80,
        draw: function (pen, t, c) {
          var k = bloom(c), hard = spec.strain ? 1 : 0, own = t * (hard ? 0.42 : 0.24) + seed, sq = beatOf(c, t, own, k);
          var shake = hard ? Math.sin(t * 17 + seed) * 0.10 * sq : 0;
          var p = [spec.p[0] + Math.sin(t * 0.3 + seed) * 0.8 + shake, spec.p[1] + sq * R * 0.22, spec.p[2] + Math.cos(t * 0.26 + seed) * 0.8], f = frame(p, seed, 1), q = detail(pen.away(p), R);
          jelly(pen, f, { r: R, h: R * 0.95, t: t, sq: sq, lag: squeeze(own - 0.08), pal: JELLIES[spec.pal || 0], seed: seed, q: q, arms: 0, tent: q ? 6 : 0, len: R * 1.1, wash: k });
          for (var i = 0; i < ties.length; i++) {
            var a = Math.atan2(ties[i][0] - p[0], ties[i][2] - p[2]), from = [p[0] + Math.sin(a) * R * 0.72, p[1], p[2] + Math.cos(a) * R * 0.72], prev = from;
            for (var s = 1; s <= 4; s++) {
              var u = s / 4, sag = Math.sin(u * PI) * 0.8 * Math.sin(t * 1.3 + i * 2 + seed);
              var to = [mixn(from[0], ties[i][0], u) + sag, mixn(from[1], ties[i][1], u), mixn(from[2], ties[i][2], u) + sag * 0.6];
              pen.rod(prev, to, 0.7 - 0.08 * s, s % 2 ? JELLIES[spec.pal || 0].rim : JELLIES[spec.pal || 0].core, { m: 'neon', a: 0.8 }, 'box');
              prev = to;
            }
          }
          if (hard && q) for (i = 0; i < 3; i++) {
            var v = frac(t * 0.7 + i / 3 + seed), da = i * 2.3 + seed;
            pen.part(f, 'box', [Math.cos(da) * R * (1 + v * 0.5), R * 0.5 + v * 3 - v * v * 9, Math.sin(da) * R * (1 + v * 0.5)], [0.4, 0.7, 0.4], '#c8f4ff', { m: 'neon', a: 1 - v });
          }
        }
      };
    });

    /* The lamps' own: small enough to work indoors. */
    Rigs.register('jd_lamp', function (spec) {
      var R = spec.r || 1, seed = spec.seed || 0, pal = JELLIES[Math.floor(seed * 1.7) % 5];
      return {
        radius: 30,
        draw: function (pen, t, c) {
          if (pen.away(spec.p) > 170) return;
          var k = bloom(c), own = t * 0.5 + seed, sq = beatOf(c, t, own, k), f = frame([spec.p[0], spec.p[1] + sq * 0.5, spec.p[2]], seed, 1);
          jelly(pen, f, { r: R, t: t, sq: sq, lag: squeeze(own - 0.08), pal: pal, seed: seed, q: 1, arms: 0, len: 1.4, tent: 4, a: 0.42, wash: k });
          for (var i = 0; i < 2; i++) pen.part(f, 'sph', [0, 0, 0], [3.8 + i * 3, 3.4 + i * 3, 3.8 + i * 3], pal.rim, { m: 'neon', a: 0.09 - i * 0.045 });
        }
      };
    });

    /* A plastic bag that thought it was a jellyfish, or hoped so; two who are
       being nice about it. */
    Rigs.register('jd_bag', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t, c) {
          if (pen.away(spec.p) > 150) return;
          var k = bloom(c), sq = beatOf(c, t, t * 0.22, k), y = Math.sin(t * 0.4) * 1.2, f = child(frame([spec.p[0], spec.p[1] + y, spec.p[2]], 0.5 + Math.sin(t * 0.2) * 0.4, 1), [0, 0, 0], 0.12 * Math.sin(t * 0.5), 0, 0.16 * Math.sin(t * 0.37));
          var puff = 1 + 0.08 * Math.sin(t * 1.1);
          pen.part(f, 'box', [0, 0, 0], [4.4 * puff, 5.0, 2.6 * puff], '#f4faff', { a: 0.5, m: 'glass' });
          pen.part(f, 'box', [0, -0.2, 1.36 * puff], [4.0, 4.4, 0.08], '#f4faff', { a: 0.75, dec: 'jd_bagprint' });
          pen.part(f, 'box', [0, 2.8, 0], [3.4, 0.7, 2.0], '#f4faff', { a: 0.55, m: 'glass' });
          for (var s = -1; s <= 1; s += 2) {
            var h = child(f, [s * 1.2, -2.5, 0], 0.2 * Math.sin(t + s), 0, s * 0.15);
            pen.part(h, 'box', [-0.5, -1.0, 0], [0.3, 2.0, 0.5], '#f4faff', { a: 0.6 }); pen.part(h, 'box', [0.5, -1.0, 0], [0.3, 2.0, 0.5], '#f4faff', { a: 0.6 }); pen.part(h, 'box', [0, -2.1, 0], [1.3, 0.4, 0.5], '#f4faff', { a: 0.6 });
            // there, there
            var j = [spec.p[0] + s * 6.2, spec.p[1] + 0.6 + Math.sin(t * 0.5 + s) * 0.7, spec.p[2] + 0.6], pat = 0.5 + 0.5 * Math.sin(t * 2.4 + s);
            jelly(pen, frame(j, s, 1), { r: 2.0, t: t, sq: sq, pal: JELLIES[s > 0 ? 1 : 0], seed: s * 4, q: pen.away(j) < 50 ? 2 : 1, wash: k, tent: 4 });
            var m = [j[0] - s * 2.2, j[1] + 1.0 + pat * 1.2, j[2] + 0.8], e = point(f, [s * 1.6, 1.7 + pat * 0.7, 1.3]);
            pen.rod([j[0] - s * 1.2, j[1], j[2]], m, 0.3, JELLIES[1].rim, { m: 'neon' }, 'box'); pen.rod(m, e, 0.26, JELLIES[1].rim, { m: 'neon' }, 'box');
          }
        }
      };
    });

    // ============================================================= the big ones
    /* Old Dapple, the whale shark: seventy years going round, the sky's own
       stars down its back, its mouth open for the plankton, two or three
       hangers-on under it. */
    Rigs.register('jd_whaleshark', function (spec) {
      var R = spec.r || 67, BACK = '#2f5aa8', BELLY = '#e8f0ff', LIP = '#1c3a78';
      var parts = [[14.0, 5.6, 9.0, 0], [14.4, 8.0, 9.6, 9.2], [13.2, 8.8, 9.6, 18.6], [10.4, 7.8, 8.8, 27.6], [7.0, 6.0, 8.0, 35.8], [3.8, 4.4, 7.0, 43.0]];
      return {
        radius: R + 60, blocks: true,
        draw: function (pen, t, c) {
          var k = bloom(c), speed = 0.052, a0 = -t * speed, y0 = spec.p[1] + Math.sin(t * 0.13) * 7;
          var at = function (back) {
            var a = a0 + back / R, wag = Math.sin(t * 1.0 - back * 0.085) * (0.4 + back * 0.075);
            return [spec.p[0] + Math.cos(a) * (R + wag), y0 + Math.sin(t * 0.5 - back * 0.03) * 1.0, spec.p[2] + Math.sin(a) * (R + wag)];
          };
          var dapple = function (g, w, h, d, n, seed) {
            for (var q = 0; q < n; q++) {
              var on = 0.5 + 0.5 * Math.sin(t * (0.9 + hash(q + seed) * 1.5) + q * 2);
              pen.part(g, 'box', [(hash(q * 1.9 + seed) - 0.5) * w * 0.84, h / 2 + 0.06, (hash(q * 3.7 + seed) - 0.5) * d * 0.9], [0.5 + on * 0.4, 0.14, 0.5 + on * 0.4], k ? blend('#f4fbff', wash(q, t), k) : '#f4fbff', { m: 'neon', a: 0.55 + 0.45 * on });
            }
          };
          for (var i = 0; i < parts.length; i++) {
            var q = parts[i], g = frame(at(q[3]), facing(at(q[3] + 2), at(q[3] - 2)), 1);
            pen.part(g, 'box', [0, 0.6, 0], [q[0], q[1] * 0.72, q[2] + 0.6], BACK, { dec: 'jd_spots', dw: 1 });
            pen.part(g, 'box', [0, -q[1] * 0.34, 0], [q[0] * 0.86, q[1] * 0.4, q[2] + 0.4], BELLY);
            dapple(g, q[0], q[1] * 0.72 + 1.2, q[2], i < 4 ? 9 : 5, i * 11);
            if (i === 0) {
              // the mouth, as wide as it is; the eyes, a long way apart
              var gape = 0.5 + 0.5 * Math.sin(t * 0.4);
              pen.part(g, 'box', [0, 0.9, q[2] / 2 + 1.0], [13.2, 2.4, 2.2], BACK, { dec: 'jd_spots', dw: 1 });
              pen.part(g, 'box', [0, -0.7 - gape * 0.3, q[2] / 2 + 0.7], [12.2, 1.0 + gape * 1.0, 1.6], LIP);
              pen.part(g, 'box', [0, -1.7 - gape * 1.1, q[2] / 2 + 0.7], [12.6, 0.8, 2.0], BELLY);
              for (var s = -1; s <= 1; s += 2) {
                pen.part(g, 'box', [s * 7.1, 0.4, 2.6], [0.3, 1.2, 1.2], '#ffffff'); pen.part(g, 'box', [s * 7.22, 0.4, 2.8], [0.3, 0.7, 0.7], INK);
                for (var e = 0; e < 5; e++) pen.part(g, 'box', [s * 7.08, -0.2, -0.6 - e * 0.9], [0.2, 3.0, 0.3], LIP);
              }
            }
            if (i === 1) for (s = -1; s <= 1; s += 2) {
              var fin = child(g, [s * 6.8, -1.8, 1], 0.1, s * 0.5, -s * (0.35 + 0.12 * Math.sin(t * 0.7)));
              pen.part(fin, 'box', [s * 4.6, 0, 0], [9.4, 0.8, 4.4], BACK, { dec: 'jd_spots', dw: 1 }); pen.part(fin, 'box', [s * 10.2, 0, -0.9], [2.6, 0.7, 2.6], BACK);
            }
            if (i === 3) { pen.part(child(g, [0, 3.4, 0], -0.45, 0, 0), 'box', [0, 2.6, 0], [0.9, 5.6, 3.6], BACK, { dec: 'jd_spots', dw: 1 }); }
            if (i === 4) for (s = -1; s <= 1; s += 2) pen.part(child(g, [s * 3.2, -1.2, 0], 0, s * 0.4, -s * 0.4), 'box', [s * 1.8, 0, 0], [3.8, 0.6, 2.2], BACK);
            if (i === 5) {
              var tail = child(g, [0, 0.4, -4.4], 0, Math.sin(t * 1.0 - 4.4) * 0.34, 0);
              pen.part(child(tail, [0, 0, 0], -0.62, 0, 0), 'box', [0, 5.2, 0], [0.9, 11.6, 3.2], BACK, { dec: 'jd_spots', dw: 1 });
              pen.part(child(tail, [0, 0, 0], 0.7 + PI, 0, 0), 'box', [0, 3.4, 0], [0.9, 7.6, 2.8], BACK);
            }
          }
          for (i = 0; i < 5; i++) {
            var rp = at(8 + i * 5.5), rb = at(6 + i * 5.5);
            fishy(pen, frame([rp[0] + Math.sin(t + i) * 0.6, rp[1] - 6.4 - (i % 2) * 1.6, rp[2]], facing(rp, rb), 1.5), t + i, i % 2 ? CYAN : SUN, INK, 7);
          }
        }
      };
    });

    /* Mantas over everything, five in a V, taking their time. */
    Rigs.register('jd_mantas', function (spec) {
      var R = spec.r || 150, n = spec.n || 5;
      return {
        radius: R + 60, blocks: true,
        draw: function (pen, t, c) {
          var k = bloom(c);
          for (var i = 0; i < n; i++) {
            var row = Math.ceil(i / 2), side = i % 2 ? -1 : 1, a = t * 0.04 + 1.3 - row * 0.11, r = R + side * row * 13;
            var p = [spec.p[0] + Math.cos(a) * r, spec.p[1] + Math.sin(t * 0.3 + i) * 3 - row * 2, spec.p[2] + Math.sin(a) * r];
            var f = child(frame(p, -a, 1.25), [0, 0, 0], 0, 0, 0.14), beat = Math.sin(t * 1.3 - i * 0.7);
            pen.part(f, 'box', [0, 0, 0], [5.4, 1.5, 8.4], '#241f5a'); pen.part(f, 'box', [0, -0.7, 0.2], [4.6, 0.6, 7.4], '#e8f0ff');
            for (var s = -1; s <= 1; s += 2) {
              var w1 = child(f, [s * 2.6, 0, 0.2], 0, 0, s * (beat * 0.17 + 0.05)), w2 = child(w1, [s * 4.2, 0, 0], 0, 0, s * (Math.sin(t * 1.3 - i * 0.7 - 0.6) * 0.22 + 0.04)), w3 = child(w2, [s * 3.8, 0, 0], 0, 0, s * Math.sin(t * 1.3 - i * 0.7 - 1.2) * 0.26);
              pen.part(w1, 'box', [s * 2.1, 0, 0], [4.4, 1.0, 7.0], '#241f5a'); pen.part(w1, 'box', [s * 2.0, 0.54, 1.2], [2.6, 0.1, 2.0], '#c8e0ff');
              pen.part(w2, 'box', [s * 1.9, 0, -0.5], [4.0, 0.7, 5.0], '#2c266c'); pen.part(w3, 'box', [s * 1.4, 0, -1.2], [3.0, 0.4, 2.8], '#342c80');
              pen.part(w1, 'box', [s * 2.1, -0.56, 0], [4.0, 0.1, 6.2], '#d8e4ff'); pen.part(w2, 'box', [s * 1.9, -0.4, -0.4], [3.6, 0.1, 4.2], '#c0d0f8');
              pen.part(child(f, [s * 1.7, -0.1, 4.2], 0.3, s * -0.2, 0), 'box', [0, 0, 0.8], [0.7, 0.4, 2.2], '#241f5a');
              pen.part(f, 'box', [s * 2.74, 0.2, 3.2], [0.12, 0.6, 0.6], '#ffffff');
            }
            pen.part(child(f, [0, 0, -4.2], 0, Math.sin(t + i) * 0.14, 0), 'box', [0, 0, -4.4], [0.3, 0.3, 9.0], '#241f5a');
          }
        }
      };
    });

    /* A shoal: one long ribbon of silver that goes all round the course and
       in and out of it. */
    Rigs.register('jd_shoal', function (spec) {
      var pts = spec.line || [], n = spec.n || 60;
      return {
        radius: 400, blocks: true,
        draw: function (pen, t, c) {
          if (pts.length < 3) return;
          var k = bloom(c), u0 = t * 0.017;
          for (var i = 0; i < n; i++) {
            var u = u0 - i * 0.0011 - hash(i) * 0.012, p = along(pts, u, true), q = along(pts, u + 0.004, true), h1 = hash(i * 2.3), h2 = hash(i * 4.7);
            var turn = t * 0.9 + i * 0.6, r = 1.2 + 3.4 * h1 + 1.4 * Math.sin(t * 0.6 + i * 0.1);
            p = [p[0] + Math.cos(turn) * r, p[1] + Math.sin(turn) * r * 0.7 + (h2 - 0.5) * 3, p[2] + Math.sin(turn) * r * 0.8];
            var f = heading(p, along(pts, u, true), q, 1), glint = Math.max(0, Math.sin(turn * 1.7 + 0.6));
            pen.part(f, 'box', [0, 0, 0], [0.4, 0.95, 2.1], blend(k ? blend('#6a9ae8', wash(i * 0.3, t), k) : '#6a9ae8', '#ffffff', glint), { m: glint > 0.7 ? 'neon' : 'metal' });
            pen.part(child(f, [0, 0, -1.05], 0, Math.sin(t * 9 + i) * 0.4, 0), 'box', [0, 0, -0.4], [0.16, 0.9, 0.7], '#c8e8ff');
          }
        }
      };
    });

    /* A few small ones going round and round in a room. */
    Rigs.register('jd_minnows', function (spec) {
      var R = spec.r || 6, n = spec.n || 14, seed = spec.seed || 0;
      return {
        radius: 40, blocks: true,
        draw: function (pen, t, c) {
          if (pen.away(spec.p) > 110) return;
          var who = near(c, spec.p, 7, 9), away = who ? 1 : 0;
          for (var i = 0; i < n; i++) {
            var a = t * (0.5 + hash(i + seed) * 0.3) + i * TAU / n, r = R * (0.45 + 0.5 * hash(i * 3 + seed)) + away * 1.6, y = Math.sin(t * 0.7 + i * 1.3) * 1.1 + (hash(i * 7) - 0.5) * 1.6;
            var f = frame([spec.p[0] + Math.cos(a) * r, spec.p[1] + y, spec.p[2] + Math.sin(a) * r], -a, 0.62);
            fishy(pen, f, t + i, [SUN, HOT, CYAN][i % 3], i % 2 ? '#ffffff' : INK, 9);
          }
        }
      };
    });

    // ============================================================ the small ones
    /* Two eyes on a face: whites, and pupils that look at whoever is by. */
    var eyes = function (pen, f, gap, y, z, s, look, lid) {
      for (var e = -1; e <= 1; e += 2) {
        pen.part(f, 'box', [e * gap, y, z], [s, s * (1 - 0.86 * (lid || 0)), s * 0.4], '#ffffff');
        if ((lid || 0) < 0.8) pen.part(f, 'box', [e * gap + (look || 0) * s * 0.2, y, z + s * 0.2], [s * 0.5, s * 0.5 * (1 - (lid || 0)), s * 0.12], INK);
      }
    };
    var blink = function (t, seed) { return frac(t * 0.21 + hash(seed)) < 0.035 ? 1 : 0; };
    /* The way to turn to look at somebody (or home). */
    var toward = function (who, p, home) { return who ? Math.atan2(who.pos[0] - p[0], who.pos[2] - p[2]) : home; };

    /* The seahorse convoy: six of them up the kelp beside the lift, panniers,
       lanterns, a flag on the first. */
    Rigs.register('jd_seahorses', function (spec) {
      var pts = spec.line || [], n = spec.n || 6;
      return {
        radius: 240, blocks: true,
        draw: function (pen, t, c) {
          for (var i = 0; i < n; i++) {
            var u = frac(t * 0.019 + i * 0.085), fade = Math.min(1, u * 16) * Math.min(1, (1 - u) * 12), s = 1.5 * fade;
            if (s < 0.1) continue;
            var p = along(pts, u), q = along(pts, Math.min(0.999, u + 0.02)), bob = Math.sin(t * 2.1 + i) * 0.5;
            var f = child(frame([p[0], p[1] + bob, p[2]], facing(p, q), s), [0, 0, 0], -0.12 + 0.06 * Math.sin(t * 2.1 + i), 0, 0), col = [SUN, HOT, ORANGE, '#c88aff', MINT, '#ff9ac8'][i % 6], o = { dec: 'jd_ridges', dw: 1 };
            pen.part(f, 'box', [0, 0, 0], [1.5, 2.2, 1.8], col, o); pen.part(f, 'box', [0, 1.6, 0.3], [1.1, 1.6, 1.2], col, o); pen.part(f, 'box', [0, 2.8, 0.7], [1.2, 1.3, 1.6], col);
            pen.part(f, 'box', [0, 2.6, 1.9], [0.5, 0.5, 1.4], col); pen.part(f, 'box', [0, 2.6, 2.7], [0.7, 0.7, 0.3], col);
            pen.part(f, 'box', [0, 3.7, 0.4], [0.3, 0.7, 0.9], SUN, { m: 'neon' });
            eyes(pen, child(f, [0, 0, 0], 0, 0, 0), 0.62, 3.0, 0.9, 0.5, 0, blink(t, i));
            pen.part(f, 'box', [0, -1.6, -0.2], [1.1, 1.4, 1.3], col, o);
            var g = child(f, [0, -2.2, -0.2], 0, 0, 0);
            for (var k = 0; k < 4; k++) { pen.part(g, 'box', [0, -0.5, 0], [0.9 - k * 0.16, 1.1, 0.9 - k * 0.16], col, o); g = child(g, [0, -0.95, 0], 0.62 + 0.1 * Math.sin(t * 1.4 + i), 0, 0); }
            pen.part(child(f, [0, 0.4, -0.9], 0, Math.sin(t * 22 + i) * 0.5, 0), 'box', [0, 0, -0.5], [0.12, 1.3, 1.0], '#fff4c8', { a: 0.75 });
            for (k = -1; k <= 1; k += 2) { pen.part(f, 'box', [k * 1.15, -0.2, -0.1], [0.8, 1.2, 1.4], '#a87a5a'); pen.part(f, 'box', [k * 1.15, 0.5, -0.1], [0.9, 0.3, 1.5], '#8a5a3a'); }
            if (i === 0) { pen.rod(point(f, [0, 0.8, -1.2]), point(f, [0, 5.2, -1.8]), 0.2 * s, CREAM, null, 'box'); for (k = 0; k < 3; k++) pen.part(f, 'box', [Math.sin(t * 5 - k) * 0.2, 4.6, -2.5 - k * 0.9], [0.1, 1.5, 0.9], k % 2 ? CREAM : HOT); }
            else { var lp = point(f, [0, 3.4, 2.4]); pen.rod(point(f, [0, 3.6, 0.8]), lp, 0.1 * s, CREAM, null, 'box'); pen.part(frame(lp, t * 0.4, s), 'box', [0, -0.5, 0], [0.7, 0.9, 0.7], GOLD, { m: 'neon' }); }
          }
        }
      };
    });

    /* A nautilus with a clock for a side (they keep very old time), going
       about backwards, as they do. */
    Rigs.register('jd_nautilus', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 60, blocks: true,
        draw: function (pen, t, c) {
          var a = t * 0.06 + seed, puff = Math.pow(frac(t * 0.4 + seed), 0.5), p = [spec.p[0] + Math.cos(a) * 14, spec.p[1] + Math.sin(t * 0.5 + seed) * 2, spec.p[2] + Math.sin(a) * 14];
          var f = child(frame(p, Math.PI - a, 1.7), [0, 0, 0], 0, 0, 0.1 * Math.sin(t * 0.7 + seed));
          // the shell: a wheel of rows, stripes across the back of it, the clock let into each side
          var rows = [[-2.7, 0.7, 1.5, 1.8], [-1.8, 1.1, 2.5, 2.3], [0, 2.5, 3.0, 2.6], [1.8, 1.1, 2.5, 2.3], [2.7, 0.7, 1.5, 1.8]], i, s;
          for (i = 0; i < 5; i++) pen.part(f, 'box', [0, rows[i][0], 0], [rows[i][3], rows[i][1], rows[i][2] * 2], CREAM);
          for (i = 0; i < 6; i++) pen.part(child(f, [0, 0, 0], PI * 0.42 + i * 0.44, 0, 0), 'box', [0, 0, -2.35], [2.66 - (i % 2) * 0.1, 0.62, 1.5], '#d8603a');
          pen.part(f, 'box', [0, 0.2, 2.9], [2.4, 2.8, 0.8], '#d8603a');
          for (s = -1; s <= 1; s += 2) {
            var side = child(f, [s * 1.36, 0, -0.1], 0, s * PI / 2, 0);
            pen.part(side, 'box', [0, 0, 0], [3.9, 3.9, 0.1], CREAM, { dec: 'jd_clockface', a: -1 });
            pen.part(child(side, [0, 0, 0.12], 0, 0, -t * 0.6), 'box', [0, 0.6, 0], [0.18, 1.4, 0.06], INK); pen.part(child(side, [0, 0, 0.18], 0, 0, -t * 0.05), 'box', [0, 0.42, 0], [0.26, 1.0, 0.06], '#e0503e');
          }
          var h = child(f, [0, -1.0, 3.2], 0, 0, 0);
          pen.part(h, 'box', [0, 0.2, 0.2], [2.4, 2.2, 1.6], '#ffb88a'); pen.part(h, 'box', [0, 1.5, 0.1], [2.7, 0.8, 2.2], '#d8603a'); eyes(pen, h, 1.0, 0.5, 1.0, 0.9, 0, blink(t, seed + 3));
          for (i = 0; i < 9; i++) { var w = Math.sin(t * 2.2 + i * 1.1) * 0.35; pen.part(child(h, [(i % 5 - 2) * 0.46, -0.5 - Math.floor(i / 5) * 0.4, 1.0], w, 0, (i % 5 - 2) * 0.1), 'box', [0, 0, 0.9], [0.24, 0.24, 1.9], '#ffd0b0'); }
          pen.part(h, 'box', [0, -1.2, 1.0 + puff * 5], [0.5 + puff * 1.4, 0.5 + puff * 1.4, 0.5 + puff * 1.4], '#c8f4ff', { a: 0.5 * (1 - puff), m: 'glass' });
        }
      };
    });

    /* A turtle with somebody's garden on its back, going round and round over
       the anemones, and its small one after it. */
    Rigs.register('jd_turtle', function (spec) {
      var R = spec.r || 26;
      return {
        radius: R + 30, blocks: true,
        draw: function (pen, t) {
          for (var i = 0; i < 2; i++) {
            var a = -t * 0.11 + i * 0.36, s = i ? 0.55 : 1.3, p = [spec.p[0] + Math.cos(a) * (R + i * 2), spec.p[1] + Math.sin(t * 0.4 + i) * 2 - i * 1.5, spec.p[2] + Math.sin(a) * (R + i * 2)];
            var f = child(frame(p, PI - a, s), [0, 0, 0], 0.06 * Math.sin(t * 0.8 + i), 0, -0.14), k, st = Math.sin(t * (i ? 2.6 : 1.4) + i);
            pen.part(f, 'box', [0, 0, 0], [7.0, 1.0, 8.4], '#ffe08a'); pen.part(f, 'box', [0, 1.0, 0], [7.4, 1.2, 8.6], '#2f8a6a', { dec: 'jd_scales', dw: 1 });
            pen.part(f, 'box', [0, 2.0, 0], [5.6, 0.9, 6.8], '#3aa87c', { dec: 'jd_scales', dw: 1 }); pen.part(f, 'box', [0, 2.7, 0], [3.4, 0.6, 4.4], '#46c890');
            var h = child(f, [0, 0.7, 4.6], 0.1 * Math.sin(t * 0.9), 0.25 * Math.sin(t * 0.5 + i), 0);
            pen.part(h, 'box', [0, 0, 0.6], [1.3, 1.3, 2.0], '#8ad8a0'); pen.part(h, 'box', [0, 0.3, 2.2], [1.9, 1.8, 2.0], '#8ad8a0'); eyes(pen, h, 0.8, 0.6, 2.7, 0.55, 0, blink(t, i));
            for (var sd = -1; sd <= 1; sd += 2) {
              pen.part(child(f, [sd * 3.3, 0, 2.4], 0, sd * -0.35, sd * (0.2 + st * 0.5)), 'box', [sd * 2.8, 0, 0], [5.8, 0.5, 2.2], '#8ad8a0', { dec: 'jd_scales', dw: 1 });
              pen.part(child(f, [sd * 2.8, 0, -3.4], 0, sd * 0.5, sd * (0.1 - st * 0.3)), 'box', [sd * 1.3, 0, -0.5], [2.8, 0.4, 1.6], '#8ad8a0');
            }
            if (!i) {
              // the garden: a shed, two corals, washing
              pen.part(f, 'box', [-1.1, 3.7, 0.8], [1.6, 1.4, 1.6], HULL); pen.part(f, 'wedge', [-1.1, 4.8, 0.8], [2.0, 0.8, 2.0], CREAM); pen.part(f, 'box', [-1.1, 3.6, 1.64], [0.6, 0.9, 0.08], GOLD, { m: 'neon' });
              for (k = 0; k < 3; k++) { pen.part(f, 'box', [1.2, 3.4 + k * 0.5, -1 + k * 0.7], [0.4, 1.2 + k * 0.5, 0.4], [HOT, ORANGE, MINT][k]); pen.part(f, 'box', [1.2, 4.2 + k * 0.75, -1 + k * 0.7], [0.3, 0.3, 0.3], PEARL, { m: 'neon' }); }
            }
          }
        }
      };
    });

    /* A puffer, which would rather you did not: it goes up like a balloon when
       somebody comes near, and is some time going down. */
    Rigs.register('jd_puffer', function (spec) {
      var up = 0, seed = spec.seed || 0;
      return {
        radius: 30, blocks: true,
        update: function (dt, t, c) { up = approach(up, near(c, spec.p, 22, 16) ? 1 : (frac(t / 17 + seed) < 0.16 ? 1 : 0), up > 0.5 ? 1.2 : 5, dt); },
        draw: function (pen, t) {
          var s = 1 + up * 1.5, p = [spec.p[0] + Math.sin(t * 0.3) * 4, spec.p[1] + Math.sin(t * 0.7) * 1.4 + up * 2, spec.p[2] + Math.cos(t * 0.23) * 3], f = frame(p, t * 0.2 + up * t * 0.4, 1.3);
          pen.part(f, 'box', [0, 0, 0], [1.8 * s, 1.7 * s, 2.4 * s], SUN); pen.part(f, 'box', [0, -0.5 * s, 0], [1.6 * s, 0.8 * s, 2.2 * s], CREAM);
          for (var i = 0; i < 26; i++) { var a = i * 2.4, v = (i / 26 - 0.5) * 1.7, r = Math.sqrt(1 - v * v * 0.9); pen.part(child(f, [Math.sin(a) * r * 0.95 * s, v * 0.95 * s, Math.cos(a) * r * 1.2 * s], -v, a, 0), 'box', [0, 0, 0.1], [0.12, 0.12, 0.2 + up * 0.9], ORANGE); }
          eyes(pen, child(f, [0, 0, 1.22 * s], 0, 0, 0), 0.55 * s, 0.35 * s, 0, 0.6 + up * 0.3, 0, 0); pen.part(f, 'box', [0, -0.2 * s, 1.24 * s], [0.4, 0.3 + up * 0.3, 0.2], '#e0705a');
          for (i = -1; i <= 1; i += 2) pen.part(child(f, [i * 0.95 * s, 0, 0], 0, 0, i * Math.sin(t * 16) * 0.5), 'box', [i * 0.4, 0, 0], [0.8, 0.1, 0.6], ORANGE);
          pen.part(child(f, [0, 0, -1.2 * s], 0, Math.sin(t * 8) * 0.5, 0), 'box', [0, 0, -0.4], [0.14, 0.9, 0.8], ORANGE);
        }
      };
    });

    /* The fish in the tide pools, slow, in company colours. */
    Rigs.register('jd_koi', function (spec) {
      var n = spec.n || 5, W = spec.w || 20, D = spec.d || 8, seed = spec.seed || 0;
      return {
        radius: 30, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 130) return;
          for (var i = 0; i < n; i++) {
            var a = t * (0.16 + 0.05 * hash(i + seed)) + i * TAU / n, x = Math.cos(a) * W * 0.42, z = Math.sin(a * 2) * D * 0.34, a2 = a + 0.05;
            var f = frame([spec.p[0] + x, spec.p[1] - 0.16, spec.p[2] + z], Math.atan2(Math.cos(a2) * W * 0.42 - x, Math.sin(a2 * 2) * D * 0.34 - z), 1.35);
            fishy(pen, f, t + i, [CREAM, ORANGE, HOT, SUN, PEARL][i % 5], [HOT, CREAM, SUN, ORANGE, CYAN][i % 5], 3);
          }
        }
      };
    });

    /* Lantern fish going up and down the Trench, each with its own light. */
    Rigs.register('jd_lanternfish', function (spec) {
      var n = spec.n || 14, R = spec.r || 9, y0 = spec.y0 || 0, y1 = spec.y1 || 80;
      return {
        radius: 120, blocks: true,
        draw: function (pen, t) {
          if (Math.hypot((pen.eye || spec.p)[0] - spec.p[0], (pen.eye || spec.p)[2] - spec.p[2]) > 90) return;
          for (var i = 0; i < n; i++) {
            var way = i % 2 ? 1 : -1, u = frac(t * 0.012 * way + hash(i * 3.3)), a = t * 0.22 * way + i * 2.4, r = R * (0.8 + 0.2 * hash(i)), p = [spec.p[0] + Math.cos(a) * r, y0 + (y1 - y0) * u, spec.p[2] + Math.sin(a) * r];
            var f = frame(p, way > 0 ? -a : PI - a, 1.2), col = [GOLD, CYAN, PINK, MINT][i % 4];
            pen.part(f, 'box', [0, 0, 0], [0.7, 1.1, 1.9], '#3a3a9a'); pen.part(f, 'box', [0, 0, -1.2], [0.16, 1.0, 0.8], col, { m: 'neon' }); pen.part(f, 'box', [0, 0.1, 0.98], [0.5, 0.6, 0.1], '#ffffff');
            pen.part(f, 'box', [0, 1.1, 1.0], [0.12, 1.1, 0.12], '#5a5ab8', { rx: 0.7 }); pen.part(f, 'box', [0, 1.6, 1.6], [0.55, 0.55, 0.55], col, { m: 'neon' });
            pen.part(f, 'box', [0, 1.6, 1.6], [2.0, 2.0, 2.0], col, { m: 'neon', a: 0.16 }); for (var k = 0; k < 4; k++) pen.part(f, 'box', [0.38 * (k % 2 ? 1 : -1), -0.3, -0.6 + Math.floor(k / 2) * 0.8], [0.06, 0.24, 0.24], col, { m: 'neon' });
          }
        }
      };
    });

    /* A moray at its front door, out to see who that was, and in again. */
    Rigs.register('jd_eel', function (spec) {
      var out = 0, seed = spec.seed || 0, col = spec.c || SUN;
      return {
        radius: 20, blocks: true,
        update: function (dt, t, c) { out = approach(out, near(c, spec.p, 26, 26) ? 1 : (0.35 + 0.35 * Math.sin(t * 0.5 + seed)), 3, dt); },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 150) return;
          var f = frame(spec.p, spec.yaw, 1), g = child(f, [0, 0, -1.4 + out * 1.5], 0, 0, 0);
          for (var i = 0; i < 4; i++) {
            pen.part(g, 'box', [0, 0, 0.6], [1.5 - i * 0.05, 1.6 - i * 0.05, 1.5], col, { dec: 'jd_scales', dw: 1 }); pen.part(g, 'box', [0, 0.95, 0.6], [0.2, 0.5, 1.4], CREAM);
            g = child(g, [0, 0, 1.2], Math.sin(t * 1.1 + i + seed) * 0.16, Math.sin(t * 0.8 + i * 0.9 + seed) * 0.26, 0);
          }
          var jaw = 0.12 + 0.3 * Math.max(0, Math.sin(t * 1.7 + seed)) * out;
          pen.part(child(g, [0, 0.2, 0.2], -jaw * 0.6, 0, 0), 'box', [0, 0.2, 0.9], [1.5, 0.8, 2.0], col); pen.part(child(g, [0, -0.2, 0.2], jaw, 0, 0), 'box', [0, -0.25, 0.8], [1.3, 0.5, 1.8], col);
          eyes(pen, child(g, [0, 0, 0], 0, 0, 0), 0.6, 0.66, 1.1, 0.5, 0, blink(t, seed));
        }
      };
    });

    /* The anglerfish at the Grotto's door.  It will not go first. */
    Rigs.register('jd_angler', function (spec) {
      var look = spec.yaw, polite = 0;
      return {
        radius: 40, blocks: true,
        update: function (dt, t, c) { var who = near(c, spec.p, 34, 20); look = approachAngle(look, toward(who, spec.p, spec.yaw), 2, dt); polite = approach(polite, who ? 1 : 0, 3, dt); },
        draw: function (pen, t) {
          var f = child(frame([spec.p[0], spec.p[1] + Math.sin(t * 0.8) * 0.6, spec.p[2]], look, 1.5), [0, 0, 0], 0.14 * polite + 0.05 * Math.sin(t * 0.6), 0, 0), o = { dec: 'jd_scales', dw: 1 }, s, i;
          pen.part(f, 'box', [0, 0, 0], [5.0, 4.6, 4.6], '#a070f0', o); pen.part(f, 'box', [0, 0.2, -2.8], [3.6, 3.4, 2.2], '#8a5ae0', o); pen.part(f, 'box', [0, 0.2, -4.4], [2.0, 2.0, 1.6], '#8a5ae0');
          for (s = -1; s <= 1; s += 2) for (i = 0; i < 5; i++) pen.part(f, 'box', [s * (i > 2 ? 1.83 : 2.53), 0.7 - (i % 2) * 1.1, 1.2 - i * 1.1], [0.1, 0.42, 0.42], i % 2 ? CYAN : MINT, { m: 'neon', a: 0.6 + 0.4 * Math.sin(t * 2.4 - i) });
          pen.part(child(f, [0, 0.2, -5.0], 0, Math.sin(t * 2.6) * 0.4, 0), 'box', [0, 0, -1.1], [0.4, 3.4, 2.2], HOT);
          pen.part(f, 'box', [0, 1.4, 2.6], [5.2, 1.8, 1.2], '#b488ff'); pen.part(child(f, [0, -1.0, 1.8], 0.16 + 0.10 * Math.sin(t * 1.3), 0, 0), 'box', [0, -0.6, 0.9], [5.4, 1.0, 2.6], '#b488ff'); pen.part(f, 'box', [0, 0, 2.2], [4.6, 1.6, 0.6], '#2a1444');
          for (i = 0; i < 7; i++) { pen.part(f, 'box', [-2.1 + i * 0.7, 0.35, 2.95], [0.3, 0.9 - (i % 2) * 0.3, 0.24], CREAM); pen.part(f, 'box', [-2.1 + i * 0.7, -0.85, 3.3], [0.3, 0.8 - (i % 2) * 0.3, 0.24], CREAM); }
          eyes(pen, f, 1.6, 1.6, 3.2, 1.1, 0, Math.max(blink(t, 5), 0.3 * polite));
          for (s = -1; s <= 1; s += 2) pen.part(child(f, [s * 2.5, -0.6, -0.4], 0, 0, s * (0.3 + 0.3 * Math.sin(t * 3))), 'box', [s * 1.0, 0, 0], [2.0, 0.3, 1.8], HOT);
          // the lure, the light by which it all goes on
          var a = point(f, [0, 2.4, 1.4]), b = point(f, [0, 5.0, 3.0]), l = point(f, [Math.sin(t * 1.1) * 0.5, 4.2 + Math.sin(t * 1.7) * 0.3, 5.4]), glow = 0.8 + 0.2 * Math.sin(t * 2.2);
          pen.rod(a, b, 0.36, '#6a48b0', null, 'box'); pen.rod(b, l, 0.26, '#6a48b0', null, 'box');
          var g = frame(l, t, 1); pen.part(g, 'box', [0, 0, 0], [1.5, 1.5, 1.5], '#fff4b0', { m: 'neon' }); pen.part(g, 'box', [0, 0, 0], [4 * glow, 4 * glow, 4 * glow], GOLD, { m: 'neon', a: 0.2 }); pen.part(g, 'box', [0, 0, 0], [9 * glow, 9 * glow, 9 * glow], GOLD, { m: 'neon', a: 0.07, ry: 0.7 });
          // the sign, in its other fin
          var h = child(f, [3.7, -0.4, 2.2], 0, -0.2, 0.06 * Math.sin(t * 1.4));
          pen.part(h, 'box', [0, -0.6, 0], [0.24, 4.4, 0.24], '#a87a5a'); pen.part(h, 'box', [0, 2.2, 0.1], [4.4, 2.0, 0.24], CREAM, { dec: frac(t / 7) < 0.6 ? 't~AFTER YOU~#fff4e4~#241a44~2.2' : 't~NO, I INSIST~#fff4e4~#e0503e~2.2' });
        }
      };
    });

    /* The octopus.  It plays the xylophone with two arms (the ones that come
       down on the bars: the machine says where), holds the score with one,
       conducts with one, keeps the cymbal, the triangle and the horn going, and
       has a cup of tea on the go. */
    Rigs.register('jd_octopus', function (spec) {
      var bars = spec.bars || [], SKIN = '#ff7a4a', SKIN2 = '#d8486a', slap = null, looked = false, HIT = [-9, -9, -9, -9, -9, -9, -9, -9];
      var arm = function (pen, f, from, mid, to, w, n) {
        var prev = from;
        for (var s = 1; s <= n; s++) {
          var u = s / n, v = 1 - u, p = [0, 1, 2].map(function (q) { return v * v * from[q] + 2 * v * u * mid[q] + u * u * to[q]; });
          pen.rod(prev, p, w * (1.05 - u * 0.62), s % 2 ? SKIN : '#ff8e5e', s > n / 2 ? { dec: 'jd_suckers', dw: 1 } : null, 'box');
          prev = p;
        }
      };
      return {
        radius: 70, blocks: true,
        draw: function (pen, t, c) {
          if (!looked) { looked = true; var ex = c && c.extra ? c.extra() : null; ((ex && ex.machines) || []).forEach(function (m) { if (m.look === 'jd_slap') slap = m; }); }
          var bt = clocks(c).bt, beat = slap ? bt / slap.period : t / 0.95, b = frac(beat), nod = squeeze(b), k = bloom(c), i, s;
          var f = child(frame(spec.p, spec.yaw, 1), [0, 5.4 + nod * 0.5, 0], 0.05 * Math.sin(beat * PI), 0.16 * Math.sin(t * 0.4), 0.08 * Math.sin(beat * PI));
          var skin = k ? blend(SKIN, wash(2, t), k * 0.8) : SKIN, o = { dec: 'jd_octohide', dw: 1 };
          pen.part(f, 'box', [0, 0, 0], [9.6, 5.0, 8.6], skin, o); pen.part(f, 'box', [0, 4.6, -0.8], [11.2, 5.4, 10.0], skin, o); pen.part(f, 'box', [0, 8.6 + nod * 0.3, -1.6], [9.4, 3.4, 8.6], skin, o); pen.part(f, 'box', [0, 10.9 + nod * 0.4, -2.2], [6.0, 1.8, 5.6], skin, o);
          // a bow tie, a brow to frown with, two very attentive eyes
          for (s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 1.5, -1.0, 4.5], [2.2, 1.8, 0.7], INK, { rz: s * 0.25 }); pen.part(f, 'box', [s * 2.7, 3.4, 4.2], [3.4, 3.4, 1.6], '#ffb08a');
            var lid = Math.max(blink(t, 8), 0.32 - nod * 0.2);
            pen.part(f, 'box', [s * 2.7, 3.4, 5.0], [2.7, 2.7 * (1 - lid * 0.8), 0.5], '#fff8e0'); pen.part(f, 'box', [s * 2.7 + 0.3 * Math.sin(t * 0.8), 3.3, 5.26], [1.9, 0.7, 0.2], INK);
            pen.part(f, 'box', [s * 2.7, 5.5 + nod * 0.3, 4.7], [3.4, 0.6, 0.8], SKIN2, { rz: s * (0.18 - 0.3 * nod) });
          }
          pen.part(f, 'box', [0, -1.0, 4.6], [0.9, 1.0, 0.8], HOT);
          // the two that play
          for (i = 0; i < 2; i++) {
            var root = point(f, [i ? 4.4 : 2.6, -1.6, 3.4]), to = null;
            if (slap) {
              var m = slap, seq = m.seq || bars.map(function (_, q) { return q; }), u = (bt + (m.ph || 0)) / m.period, cy = Math.floor(u), x = u - cy, st = cy + i * Math.floor(seq.length / (m.n || 1));
              var A = m.spots[seq[((st % seq.length) + seq.length) % seq.length]], B = m.spots[seq[(((st + 1) % seq.length) + seq.length) % seq.length]], hy;
              if (x < 0.1) { hy = 0; to = A; } else if (x < 0.26) { hy = m.up * sm((x - 0.1) / 0.16); to = A; } else if (x < 0.52) { var g = sm((x - 0.26) / 0.26); hy = m.up; to = [mixn(A[0], B[0], g), mixn(A[1], B[1], g)]; } else if (x < 0.9) { hy = m.up; to = B; } else { var q1 = (x - 0.9) / 0.1; hy = m.up * (1 - q1 * q1); to = B; }
              to = [to[0], m.y + hy + 1.2, to[1]];
            } else { var bar = bars[(Math.floor(beat) * 3 + i * 4) % 8] || spec.p; to = [bar[0], bar[1] + 1.2 + (1 - squeeze(b)) * 12, bar[2]]; }
            var mid = [mixn(root[0], to[0], 0.5), Math.max(root[1], to[1]) + 9, mixn(root[2], to[2], 0.5)];
            arm(pen, f, root, mid, to, 3.4, 11);
            pen.part(frame(to, spec.yaw, 1), 'box', [0, 0.4, 0], [4.6, 2.2, 3.4], SKIN2, { dec: 'jd_suckers', dw: 1 });
          }
          // the baton, the score, the cymbals, the horn, the tea
          var R0 = [[-4.4, -1.4, 3.0], [-4.6, -1.8, 0], [4.8, -1.8, 0], [-3.4, -2.0, -3.6], [3.4, -2.0, -3.6], [-4.4, -1.8, 1.6]];
          var wave = Math.sin(beat * PI), T0 = [[-9.0 + wave * 2.4, 9.5 + Math.abs(wave) * 2.2, 7.5], [-10.5, 4.5, 6.5], [10.5, 11.0, -1.5], [-9.5, 10.5, -5.5], [8.6, 12.5 + nod, -6.0], [-12.0, 0.4, 2.4]];
          for (i = 0; i < 6; i++) { var a = point(f, R0[i]), z = point(f, T0[i]); arm(pen, f, a, [mixn(a[0], z[0], 0.6), mixn(a[1], z[1], 0.2) - 2.0, mixn(a[2], z[2], 0.6)], z, 2.6, 7); }
          var h = child(f, T0[0], 0.3, 0, -0.4 - wave * 0.7); pen.part(h, 'box', [0, 2.4, 0], [0.3, 5.4, 0.3], CREAM); pen.part(h, 'box', [0, -0.2, 0], [0.8, 0.9, 0.8], BRASS);
          h = child(f, [T0[1][0], T0[1][1] + 1.6, T0[1][2]], -0.4, 0.5, 0); pen.part(h, 'box', [0, 0, 0], [4.4, 3.4, 0.2], CREAM, { dec: 'jd_score' });
          var clap = Math.floor(beat) % 4 === 3 ? squeeze(b) : 0;
          for (s = -1; s <= 1; s += 2) pen.part(child(f, [T0[2][0] + s * (0.4 + (1 - clap) * 1.5), T0[2][1] + 1.2, T0[2][2]], 0, 0, s * 0.2), 'box', [0, 0, 0], [0.24, 4.0, 4.0], SUN, { m: 'metal' });
          h = child(f, T0[3], 0.4, 0, 0); pen.part(h, 'box', [0, 1.0, 0], [0.5, 3.0, 0.5], BRASS, { m: 'metal' }); pen.part(h, 'box', [0, 2.9, 0.4], [1.6, 1.2, 1.6], BRASS, { m: 'metal' }); pen.part(h, 'box', [0, 3.8, 0.6], [2.8, 0.7, 2.8], BRASS, { m: 'metal' });
          h = child(f, T0[4], 0, 0, Math.sin(t * 3) * 0.1); for (i = 0; i < 3; i++) pen.part(child(h, [0, 1.4, 0], 0, 0, i * TAU / 3), 'box', [0, -1.0, 0], [3.4, 0.3, 0.3], STEEL, { m: 'metal' });
          h = child(f, T0[5], 0, 0, 0); pen.part(h, 'box', [0, 1.4, 0], [1.8, 1.6, 1.8], '#ffffff'); pen.part(h, 'box', [0, 2.24, 0], [1.4, 0.1, 1.4], '#a8683a'); pen.part(h, 'box', [1.2, 1.4, 0], [0.7, 0.9, 0.3], '#ffffff'); pen.part(h, 'box', [0, 0.5, 0], [2.8, 0.2, 2.8], '#ffffff');
          for (i = 0; i < 3; i++) { var v = frac(t * 0.4 + i / 3); pen.part(h, 'box', [Math.sin(t + i * 2) * 0.4, 2.6 + v * 2.6, 0], [0.4 + v * 0.5, 0.5, 0.3], '#ffffff', { a: 0.4 * (1 - v) }); }
          // a bar that has been struck shines for a moment, and there is a note in it
          if (slap) for (i = 0; i < 2; i++) {
            var uu = (bt + (slap.ph || 0)) / slap.period, cc = Math.floor(uu), xx = uu - cc, sq = slap.seq || [0, 1, 2, 3, 4, 5, 6, 7], bar2 = sq[(((cc + i * Math.floor(sq.length / (slap.n || 1))) % sq.length) + sq.length) % sq.length], bp = bars[bar2];
            if (!bp) continue;
            pen.part(frame(bp, 0, 1), 'box', [0, 0.06, 0], [9.0 - bar2 * 0.22, 0.12, 4.0], '#ffffff', { m: 'neon', a: 0.7 * Math.max(0, 1 - xx * 1.8) });
            var nt = frame([bp[0] + Math.sin(xx * 5 + i) * 1.4, bp[1] + 2 + xx * 11, bp[2]], t, 1); pen.part(nt, 'box', [0, 0, 0], [1.4, 1.0, 0.5], WASH[bar2], { m: 'neon', a: 1 - xx }); pen.part(nt, 'box', [0.6, 1.5, 0], [0.24, 2.8, 0.24], WASH[bar2], { m: 'neon', a: 1 - xx }); pen.part(nt, 'box', [1.1, 2.7, 0], [1.0, 0.5, 0.24], WASH[bar2], { m: 'neon', a: 1 - xx });
          }
        }
      };
    });

    /* The front row: they clap when it is over, which it never is, so they
       clap anyway. */
    Rigs.register('jd_audience', function (spec) {
      var n = spec.n || 4, gap = spec.gap || 3.4;
      return {
        radius: 30, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 170) return;
          for (var i = 0; i < n; i++) {
            var f = child(frame([spec.p[0] + (i - (n - 1) / 2) * gap, spec.p[1], spec.p[2]], PI, 1), [0, 0, 0], 0, 0, 0.1 * Math.sin(t * 1.9 + i)), col = [CYAN, ORANGE, MINT, '#c88aff'][i % 4], up = frac(t / 9 + i * 0.05) < 0.4 ? 1 : 0, cl = up * (0.5 + 0.5 * Math.sin(t * 13 + i * 2));
            pen.part(f, 'box', [0, 1.3, 0], [1.9, 2.4, 1.5], col, { dec: 'jd_scales', dw: 1 }); pen.part(f, 'box', [0, 2.9, 0.2], [2.1, 1.3, 1.8], col); pen.part(f, 'box', [0, 3.9, -0.1], [0.3, 0.9, 1.4], CREAM);
            eyes(pen, f, 0.6, 3.1, 1.1, 0.6, Math.sin(t * 0.7 + i), blink(t, i * 3)); pen.part(f, 'box', [0, 2.5, 1.14], [0.8, 0.24, 0.2], INK);
            for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.95, 1.9, 0.4], -1.2 * up, s * -0.9 * cl * up, 0), 'box', [s * 0.2, -0.7 * (1 - up), 0.7 * up], [0.3, 1.0, 1.0], CREAM);
            if (i === 2) { pen.part(f, 'box', [0, 3.75, 0.4], [2.6, 0.2, 2.2], INK); pen.part(f, 'box', [0, 4.4, 0.4], [1.6, 1.3, 1.4], INK); }
          }
        }
      };
    });

    /* The accountant: an urchin with a green eyeshade, an abacus, two piles of
       ledgers and a very good memory for pearls. */
    Rigs.register('jd_accountant', function (spec) {
      var look = 0;
      return {
        radius: 24, blocks: true,
        update: function (dt, t, c) { var who = near(c, spec.p, 26, 16); look = approach(look, who ? 1 : 0, 4, dt); },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 100) return;
          var f = frame(spec.p, spec.yaw, 1), g = child(f, [0, 2.8, 0], 0.16 * (1 - look), 0.12 * Math.sin(t * 0.7), 0), i;
          pen.part(f, 'box', [0, 0.7, 0], [2.4, 1.4, 2.4], '#a87a5a'); pen.part(g, 'box', [0, 0, 0], [3.0, 2.6, 2.8], '#3a2a6a');
          for (i = 0; i < 34; i++) { var a = i * 2.4, v = (i / 34) * 1.7 - 0.7, r = Math.sqrt(Math.max(0.05, 1 - v * v * 0.8)); if (Math.cos(a) > 0.3 && v < 0.5) continue; pen.part(child(g, [Math.sin(a) * r * 1.3, v * 1.2, Math.cos(a) * r * 1.2], -v * 1.1, a, 0), 'box', [0, 0, 0.9], [0.18, 0.18, 1.9 + 0.2 * Math.sin(t * 2 + i)], i % 3 ? '#5a44a0' : '#8a6ae0'); }
          eyes(pen, g, 0.62, 0.3, 1.5, 0.8, look ? 0 : Math.sin(t * 2.4) * 0.8, blink(t, 2)); pen.part(g, 'box', [0, 0.3, 1.66], [2.6, 0.12, 0.1], BRASS); pen.part(g, 'box', [0, 1.15, 1.7], [2.8, 0.2, 1.4], '#3ae08a', { a: 0.8 }); pen.part(g, 'box', [0, 1.3, 0.6], [3.1, 0.4, 2.0], INK);
          // the abacus and the hands that go at it
          var d = child(f, [0, 2.35, 3.0], -0.5, 0, 0); pen.part(d, 'box', [0, 0, 0], [3.8, 0.2, 2.2], '#8a5a3a');
          for (var row = 0; row < 3; row++) for (i = 0; i < 6; i++) { var on = Math.sin(t * (2 + row) + i * 1.3 + row) > 0 ? 0.35 : -0.35; pen.part(d, 'box', [-1.4 + i * 0.56 + on * 0.5, 0.26, -0.7 + row * 0.7], [0.3, 0.4, 0.42], [HOT, SUN, CYAN][row]); }
          for (var s = -1; s <= 1; s += 2) pen.rod(point(g, [s * 1.4, -0.4, 1.0]), point(d, [s * 1.0 + Math.sin(t * 7 + s) * 0.5, 0.6, Math.sin(t * 5 + s) * 0.6]), 0.26, '#8a6ae0', null, 'box');
          for (i = 0; i < 5; i++) { pen.part(f, 'box', [3.4 + (i % 2) * 0.2, 0.3 + i * 0.5, 1.2], [1.8, 0.46, 2.4], [HULL, CYAN, SUN, MINT, HOT][i]); if (i < 3) pen.part(f, 'box', [-3.4, 0.3 + i * 0.5, 0.8], [1.8, 0.46, 2.4], [MINT, HOT, SUN][i]); }
          for (i = 0; i < 6; i++) pen.part(f, 'sph', [-3.4 + (i % 3) * 0.6 - 0.5, 1.9 + Math.floor(i / 3) * 0.5, 0.6 + (i % 2) * 0.7], [0.62, 0.62, 0.62], PEARL, { m: 'metal' });
        }
      };
    });

    // mother of pearl, from the hinge out to the lip
    var NACRE = ['#e8c890', '#f0a8c0', '#d892e0', '#9a94f0', '#62c0ea'];
    /* One small clam in frame f, open by ``o`` (0 to 1), its face to +z. */
    var small = function (pen, f, c, o, shut) {
      var lid = child(f, [0, 0.5, -0.7], -1.05 * o, 0, 0), i;
      pen.part(f, 'box', [0, 0.25, 0], [1.7, 0.5, 1.5], c); pen.part(f, 'box', [0, 0.52, 0], [1.5, 0.1, 1.3], '#ffc0dc');
      pen.part(lid, 'box', [0, 0.25, 0.7], [1.7, 0.5, 1.5], c); pen.part(lid, 'box', [0, -0.02, 0.7], [1.5, 0.1, 1.3], '#d892e0', { m: 'neon' });
      for (i = -1; i <= 1; i++) { pen.part(f, 'box', [i * 0.56, 0.2, 0.1], [0.3, 0.44, 1.6], '#ffffff'); pen.part(lid, 'box', [i * 0.56, 0.36, 0.72], [0.3, 0.5, 1.64], '#ffffff'); pen.part(lid, 'box', [i * 0.56, 0.06, 1.5], [0.4, 0.24, 0.2], CYAN, { m: 'neon' }); }
      for (i = -1; i <= 1; i += 2) { pen.part(lid, 'box', [i * 0.42, 0.82, 1.2], [0.44, shut ? 0.16 : 0.5, 0.4], '#ffffff'); if (!shut) pen.part(lid, 'box', [i * 0.42, 0.82, 1.42], [0.22, 0.26, 0.06], INK); }
    };
    /* The school in the south lake: an old clam in spectacles with a stick, and
       a class of six learning to shut together.  One is always late; one is
       far too keen. */
    Rigs.register('jd_school', function (spec) {
      var COL = ['#ff9ac8', '#9ad8ff', '#ffd88a', '#b8f0c8', '#d0b0ff', '#ffb48a'];
      return {
        radius: 30, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          var f = frame(spec.p, spec.yaw || 0, 1), BEAT = 2.4, i;
          var open = function (u) { u = frac(u); return u < 0.07 ? 1 - u / 0.07 : (u < 0.2 ? 0 : (u < 0.55 ? sm((u - 0.2) / 0.35) : 1)); };
          for (i = 0; i < 6; i++) {
            var late = i === 4 ? 0.24 : (i === 1 ? -0.16 : 0.012 * i), u = frac(t / BEAT - late), o = open(u);
            if (i === 1) o = Math.min(o, open(u * 2));
            var hop = u < 0.16 ? Math.sin(u / 0.16 * PI) * 0.35 : 0, row = i > 2 ? 1 : 0;
            if (!row) pen.part(f, 'box', [(i - 1) * 2.5 + 0.6, 0.45, -0.4], [2.3, 0.9, 1.9], '#8a5a3a');
            small(pen, child(f, [(i % 3 - 1) * 2.5 + (row ? -0.7 : 0.6), (row ? 0 : 0.9) + hop, row ? 1.7 : -0.4], 0, 0.14 * Math.sin(i * 2), 0), COL[i], o * 0.9, o < 0.2);
          }
          // the teacher
          var say = frac(t / BEAT) < 0.5 ? 0.25 + 0.2 * Math.sin(t * 16) : 0.12, g = child(f, [-4.9, 0, 0.5], 0, 0.5, 0, 1.6), line = Math.floor(t / BEAT) % 4;
          small(pen, g, '#8a6ad0', say, false);
          var top = child(g, [0, 0.5, -0.7], -1.05 * say, 0, 0);
          for (i = -1; i <= 1; i += 2) pen.part(top, 'box', [i * 0.42, 0.82, 1.46], [0.66, 0.66, 0.05], GOLD, { a: 0.55, m: 'glass' });
          pen.part(top, 'box', [0, 0.84, 1.5], [0.3, 0.1, 0.08], BRASS); pen.part(top, 'box', [0, 1.28, 0.7], [1.5, 0.12, 1.4], INK); pen.part(top, 'box', [0, 1.0, 0.7], [0.9, 0.5, 0.9], INK);
          pen.rod(point(g, [0.6, 0.5, 1.0]), point(f, [-2.4 + Math.sin(t * 2) * 0.2, 3.9 - line * 0.62 + Math.abs(Math.sin(t * 5)) * 0.12, -1.9]), 0.16, CREAM, null, 'box');
        }
      };
    });

    /* The landlord, on the fourth floor, counting keys; it waves the hands it
       is not using. */
    Rigs.register('jd_landlord', function (spec) {
      return {
        radius: 20, blocks: true,
        draw: function (pen, t, c) {
          if (pen.away(spec.p) > 130) return;
          var who = near(c, spec.p, 30, 20), f = child(frame(spec.p, spec.yaw, 0.8), [0, 1.2, 1.2], 0, 0, 0.08 * Math.sin(t)), i;
          pen.part(f, 'box', [0, 0.6, 0], [2.4, 1.6, 2.0], '#a86ae0'); pen.part(f, 'box', [0, 2.2, -0.1], [2.9, 2.0, 2.5], '#a86ae0', { dec: 'jd_octohide', dw: 1 }); eyes(pen, f, 0.7, 1.6, 1.2, 0.8, Math.sin(t * 0.6), blink(t, 6)); pen.part(f, 'box', [0, 0.6, 1.1], [1.4, 0.3, 0.3], '#6a3aa0');
          pen.part(f, 'box', [0, 3.4, -0.1], [3.4, 0.24, 3.0], '#4a3a2a'); pen.part(f, 'box', [0, 3.9, -0.1], [2.2, 0.9, 1.9], '#4a3a2a');
          for (i = 0; i < 6; i++) { var s = i % 2 ? 1 : -1, w = who && i < 2 ? -2.4 + Math.sin(t * 9) * 0.4 : -0.3 + Math.sin(t * 1.4 + i) * 0.3; var g = child(f, [s * (0.8 + 0.2 * Math.floor(i / 2)), 0.1, 0.6 - Math.floor(i / 2) * 0.5], w, s * 0.4, s * 0.5); pen.part(g, 'box', [0, -0.8, 0], [0.5, 1.7, 0.5], '#b87af0'); if (i === 3) for (var q = 0; q < 3; q++) pen.part(g, 'box', [q * 0.3 - 0.3, -2.0 - Math.abs(Math.sin(t * 6 + q)) * 0.1, 0], [0.14, 0.8, 0.14], BRASS, { m: 'metal' }); }
        }
      };
    });

    /* Somebody waiting for the current with the paper. */
    Rigs.register('jd_shrimp', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 14, blocks: true,
        draw: function (pen, t, c) {
          if (pen.away(spec.p) > 110) return;
          var f = frame(spec.p, spec.yaw, 0.85), col = seed > 2 ? '#ff9a7a' : '#ff7aa8', who = near(c, spec.p, 12, 8), g = child(f, [0, 0.4, 0], 0, 0, 0), i;
          for (i = 0; i < 4; i++) { pen.part(g, 'box', [0, 0.5, 0], [1.3 - i * 0.1, 0.9, 1.2 - i * 0.08], i % 2 ? '#ffc8b0' : col); g = child(g, [0, 0.8, 0.02], 0.12 + 0.02 * Math.sin(t + i), 0, 0); }
          pen.part(g, 'box', [0, 0.5, 0.1], [1.2, 1.0, 1.4], col); eyes(pen, g, 0.5, 0.8, 0.8, 0.5, 0, blink(t, seed)); for (i = -1; i <= 1; i += 2) pen.part(child(g, [i * 0.3, 1.0, 0.6], -0.6 + 0.2 * Math.sin(t * 2 + i + seed), i * 0.3, 0), 'box', [0, 1.0, 0], [0.08, 2.2, 0.08], '#ffc8b0');
          pen.part(f, 'box', [0, 0.2, 1.1], [1.1, 0.5, 1.6], col); var up = who ? 0.4 : 1;
          pen.part(child(f, [0, 1.6 + up * 0.7, 1.5], -0.3, 0, 0), 'box', [0, 0, 0], [2.2, 1.7, 0.1], '#f4f0e0', { dec: seed > 2 ? 't~THE DAILY TIDE~#f4f0e0~#241a44~1.3' : 't~IT IS WET~#f4f0e0~#241a44~1.3' });
        }
      };
    });

    /* A hermit crab between here and there, in what it could find: a teapot, a
       house, a sardine tin, a can.  It ducks when you come near. */
    Rigs.register('jd_crab', function (spec) {
      var a = spec.a_p || spec.p, b = spec.b_p || spec.p, hide = 0, u = 0, walked = 0, way = 1, last = null;
      return {
        radius: 40, blocks: true,
        update: function (dt, t, c) {
          var at = [mixn(a[0], b[0], u), a[1], mixn(a[2], b[2], u)];
          hide = approach(hide, near(c, at, 7, 7) ? 1 : 0, 9, dt);
          var v = hide > 0.2 || Math.sin(t * 0.4 + a[0]) > 0.75 ? 0 : 1.6 * dt, len = Math.max(0.1, Math.hypot(b[0] - a[0], b[2] - a[2]));
          u += way * v / len; walked += v; if (u > 1) { u = 1; way = -1; } if (u < 0) { u = 0; way = 1; } last = at;
        },
        draw: function (pen, t) {
          if (!last || pen.away(last) > 130) return;
          // (it goes sideways, of course)
          var f = child(frame(last, facing(a, b) + PI / 2, 1), [0, 0.7 - hide * 0.5, 0], 0, 0, Math.sin(walked * 5) * 0.05), i, s, col = '#ff6a4a';
          pen.part(f, 'box', [0, 0.1, 0.5], [1.7, 0.8, 1.3], col);
          if (hide < 0.7) { for (s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.4, 0.8, 1.0], [0.14, 0.8, 0.14], col); pen.part(f, 'box', [s * 0.4, 1.25, 1.0], [0.4, 0.4, 0.4], '#ffffff'); pen.part(f, 'box', [s * 0.4, 1.25, 1.2], [0.2, 0.2, 0.1], INK); } }
          for (s = -1; s <= 1; s += 2) {
            for (i = 0; i < 3; i++) { var st = Math.sin(walked * 5 + i * 2.1 + (s > 0 ? PI : 0)) * 0.3; pen.part(child(f, [s * 0.8, 0, 0.7 - i * 0.4], st, 0, s * 0.8), 'box', [s * 0.5, -0.2, 0], [1.1, 0.24, 0.24], col); }
            var cl = child(f, [s * 1.0, 0.1, 1.2], -0.3, s * -0.3, 0); pen.part(cl, 'box', [0, 0.2, 0.5], [0.6, 0.7, 0.9], col); pen.part(child(cl, [0, 0.4, 0.9], -0.3 - 0.2 * Math.sin(t * 3 + s), 0, 0), 'box', [0, 0.1, 0.3], [0.5, 0.24, 0.7], '#ff8a6a');
          }
          var h = child(f, [0, 0.5, -0.6], 0, 0, 0);
          if (spec.shell === 'teapot') { pen.part(h, 'box', [0, 0.9, 0], [2.4, 1.9, 2.2], CYAN); pen.part(h, 'box', [0, 2.0, 0], [1.5, 0.3, 1.4], CREAM); pen.part(h, 'box', [0, 2.35, 0], [0.4, 0.4, 0.4], HOT); pen.part(h, 'box', [1.6, 1.1, 0], [1.2, 0.5, 0.5], CYAN, { rz: 0.6 }); pen.part(h, 'box', [-1.7, 1.4, 0], [0.9, 0.24, 0.3], CYAN); pen.part(h, 'box', [-2.05, 0.9, 0], [0.24, 1.1, 0.3], CYAN); pen.part(h, 'box', [0, 0.9, 1.13], [1.2, 0.5, 0.06], CREAM); }
          else if (spec.shell === 'house') { pen.part(h, 'box', [0, 0.9, 0], [2.4, 1.8, 2.2], CREAM); pen.part(h, 'wedge', [0, 2.3, 0.6], [2.8, 1.0, 1.4], HULL); pen.part(h, 'wedge', [0, 2.3, -0.7], [2.8, 1.0, 1.4], HULL, { ry: PI }); pen.part(h, 'box', [0.8, 2.6, -0.5], [0.5, 1.2, 0.5], '#8a5a4a'); pen.part(h, 'box', [-0.5, 1.0, 1.13], [0.7, 0.7, 0.06], GOLD, { m: 'neon' }); pen.part(h, 'box', [0.6, 0.6, 1.13], [0.6, 1.1, 0.06], '#2a6a8a'); }
          else if (spec.shell === 'tin') { pen.part(h, 'box', [0, 0.6, 0], [2.6, 1.0, 1.9], STEEL, { m: 'metal' }); pen.part(h, 'box', [0, 0.6, 0.97], [2.2, 0.8, 0.06], SUN, { dec: 'jd_label' }); pen.part(h, 'box', [0, 1.6, -0.9], [2.4, 1.6, 0.14], STEEL, { m: 'metal', rx: -0.4 }); }
          else { pen.part(h, 'box', [0, 1.1, 0], [1.7, 2.3, 1.7], HULL); pen.part(h, 'box', [0, 1.1, 0], [1.76, 1.1, 1.76], CREAM, { dec: 'jd_label' }); pen.part(h, 'box', [0, 2.3, 0], [1.5, 0.14, 1.5], STEEL, { m: 'metal' }); }
        }
      };
    });

    /* A sea slug in its best frills, once round the terrace a week. */
    Rigs.register('jd_nudi', function (spec) {
      var R = spec.r || 12, seed = spec.seed || 0;
      return {
        radius: R + 10, blocks: true,
        draw: function (pen, t) {
          for (var i = 0; i < 7; i++) {
            var a = t * 0.035 + seed - i * 0.055, hump = Math.max(0, Math.sin(t * 1.6 - i * 0.9)) * 0.24, f = frame([spec.p[0] + Math.cos(a) * R, spec.p[1] + 0.45 + hump, spec.p[2] + Math.sin(a) * R], -a, 1), w = 1.5 - Math.abs(i - 2.5) * 0.24;
            pen.part(f, 'box', [0, 0, 0], [w, 0.8, 0.86], i % 2 ? '#4a6aff' : '#5a4ae8'); pen.part(f, 'box', [0, -0.2, 0], [w + 0.8, 0.2, 0.8], '#ffffff', { rz: 0.1 * Math.sin(t * 3 - i) }); pen.part(f, 'box', [0, 0.44, 0], [0.3, 0.12, 0.88], SUN);
            for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * w * 0.4, 0.4, 0], 0, 0, -s * (0.4 + 0.2 * Math.sin(t * 2 + i))), 'box', [0, 0.35, 0], [0.2, 0.7, 0.4], HOT, { m: 'neon' });
            if (!i) for (s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.4, 0.4, 0.3], 0.3, 0, -s * 0.3), 'box', [0, 0.6, 0], [0.24, 1.2, 0.24], SUN);
          }
        }
      };
    });

    /* The regulars in the hot tub. */
    Rigs.register('jd_tub', function (spec) {
      return {
        radius: 16,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 130) return;
          var f = frame(spec.p, 0, 1), i;
          [[-1.7, '#ff6a4a'], [0.1, SUN], [1.8, '#ff6a4a']].forEach(function (q, n) {
            var g = child(f, [q[0], 0.3 + Math.sin(t * 0.9 + n) * 0.12, -0.3], 0, 0.2 * (n - 1), 0);
            pen.part(g, 'box', [0, 0.2, 0], [1.3, 1.0, 1.0], q[1]); pen.part(g, 'box', [0, 0.86, 0], [1.4, 0.4, 1.1], n === 1 ? '#ffffff' : [CYAN, 0, HOT][n]); eyes(pen, g, 0.34, 0.4, 0.5, 0.36, 0, 0.7 + 0.3 * blink(t, n)); if (n === 2) pen.part(g, 'box', [0.9, 0.3, 0.5], [0.5, 0.8, 0.5], '#ff9ac8', { a: 0.85 });
          });
          for (i = 0; i < 12; i++) { var u = frac(t * (0.6 + hash(i) * 0.5) + hash(i * 3)), x = (hash(i * 1.7) - 0.5) * 5, z = (hash(i * 5.3) - 0.5) * 3.2; pen.part(f, 'sph', [x, u * 1.3, z], [0.2 + u * 0.4, 0.2 + u * 0.4, 0.2 + u * 0.4], '#ffffff', { a: 0.8 * (1 - u), m: 'glass' }); }
          for (i = 0; i < 4; i++) { u = frac(t * 0.16 + i / 4); pen.part(f, 'sph', [Math.sin(t * 0.4 + i * 2) * 2, 1 + u * 7, Math.cos(i * 3) * 1.4], [1.4 + u * 2, 1.2 + u * 1.6, 1.4 + u * 2], '#f4faff', { a: 0.16 * (1 - u) * Math.min(1, u * 5), m: 'glass' }); }
        }
      };
    });

    /* The goldfish in an astronaut's helmet: full of water, looking out at all
       the air there is not. */
    Rigs.register('jd_goldfish', function (spec) {
      return {
        radius: 16,
        draw: function (pen, t, c) {
          if (pen.away(spec.p) > 90) return;
          var f = child(frame(spec.p, spec.yaw, 1), [0, Math.sin(t * 0.7) * 0.1, 0], 0, 0.3 * Math.sin(t * 0.3), 0), a = t * 0.9, who = near(c, spec.p, 8, 8);
          pen.part(f, 'cyl', [0, -1.35, 0], [2.4, 0.5, 2.4], '#f4f4f8'); pen.part(f, 'cyl', [0, -1.2, 0], [2.6, 0.24, 2.6], ORANGE);
          for (var s = -1; s <= 1; s += 2) pen.part(f, 'cyl', [s * 1.6, -0.1, 0], [0.9, 0.5, 0.9], '#f4f4f8', { rz: PI / 2 });
          pen.part(f, 'box', [0, 0, -1.3], [2.2, 2.4, 0.7], '#f4f4f8'); pen.part(f, 'box', [0.9, 1.5, -1.0], [0.1, 1.4, 0.1], STEEL); pen.part(f, 'box', [0.9, 2.2, -1.0], [0.3, 0.3, 0.3], HOT, { m: 'neon', a: Math.sin(t * 4) > 0 ? 1 : 0.4 });
          var g = child(f, who ? [Math.sin(t * 2) * 0.1, 0.1, 0.3] : [Math.cos(a) * 0.45, 0.1 * Math.sin(t * 2), Math.sin(a) * 0.45], 0, who ? 0 : -a, 0, 0.95); pen.blocks = true; fishy(pen, g, t, ORANGE, '#ffd8a0', 8); pen.blocks = false;
          pen.part(f, 'sph', [0, 0.05, 0], [3.0, 2.9, 3.0], '#8ad8ff', { a: 0.28, m: 'glass' }); pen.part(f, 'box', [-0.7, 0.8, 1.06], [0.5, 0.24, 0.1], '#ffffff', { a: 0.8, rz: 0.6 });
          for (var i = 0; i < 3; i++) { var u = frac(t * 0.6 + i / 3); pen.part(f, 'sph', [0.4 - i * 0.3, -0.6 + u * 1.7, 0.3], [0.16, 0.16, 0.16], '#ffffff', { a: 0.8 * (1 - u) }); }
        }
      };
    });

    // ============================================================ what grows
    /* What lights the Grotto's roof: glow-worms on threads, by the dozen, that
       go up a little as you pass. */
    Rigs.register('jd_glowworms', function (spec) {
      var n = spec.n || 80, W = spec.w || 60, D = spec.d || 28;
      return {
        radius: 60,
        draw: function (pen, t, c) {
          if (pen.away(spec.p) > 84) return;
          var k = bloom(c), e = pen.eye || spec.p;
          for (var i = 0; i < n; i++) {
            var x = spec.p[0] + (hash(i * 3.7) - 0.5) * W, z = spec.p[2] + (hash(i * 5.3) - 0.5) * D, shy = clamp(1 - Math.hypot(x - e[0], z - e[2]) / 12, 0, 1);
            var L = (0.7 + 2.5 * hash(i * 1.9)) * (1 - 0.5 * shy), tw = 0.55 + 0.45 * Math.sin(t * (0.8 + hash(i)) + i * 2.1), sway = Math.sin(t * 0.7 + i) * 0.08, f = child(frame([x, spec.p[1], z], 0, 1), [0, 0, 0], sway, 0, sway * 0.7), col = k > 0.02 ? wash(i, t) : ['#9af8ff', '#8affe0', '#c8f0ff', '#e0ffb8'][i % 4];
            pen.part(f, 'box', [0, -L / 2, 0], [0.07, L, 0.07], col, { m: 'neon', a: 0.3 + 0.25 * tw });
            pen.part(f, 'box', [0, -L, 0], [0.24, 0.34, 0.24], col, { m: 'neon', a: 0.45 + 0.55 * tw });
            if (i % 2) pen.part(f, 'box', [0, -L * 0.55, 0], [0.16, 0.16, 0.16], col, { m: 'neon', a: 0.3 + 0.5 * tw });
          }
        }
      };
    });

    /* Light off the lakes: a net of it on the water, and the same net, wider and
       fainter, on the roof. */
    Rigs.register('jd_ripples', function (spec) {
      var rects = spec.rects || [], top = spec.top;
      return {
        radius: 50,
        draw: function (pen, t, c) {
          if (pen.away(spec.p) > 96) return;
          var k = bloom(c), COLS = 9;
          for (var q = 0; q < rects.length; q++) {
            var R = rects[q], W = (R[1] - R[0]) / COLS, rows = Math.max(3, Math.round((R[3] - R[2]) / 2.8)), D = (R[3] - R[2]) / rows;
            var knot = function (i, j) { return [R[0] + clamp(i + 0.5 * (j % 2) + 0.42 * Math.sin(t * 0.7 + i * 1.9 + j * 2.7), 0, COLS) * W, R[2] + clamp(j + 0.5 + 0.38 * Math.cos(t * 0.6 + i * 2.3 + j * 1.3), 0.06, rows - 0.06) * D]; };
            for (var j = 0; j < rows; j++) for (var i = 0; i < COLS; i++) {
              var a = knot(i, j), b = knot(i + 1, j), lit = 0.5 + 0.5 * Math.sin(t * 1.3 + i * 2.1 + j * 1.7), col = k > 0.02 ? blend('#d8fff8', wash(i + j, t), k) : '#d8fff8';
              pen.rod([a[0], spec.p[1], a[1]], [b[0], spec.p[1], b[1]], 0.16 + 0.2 * lit, col, { m: 'neon', a: 0.24 + 0.5 * lit }, 'box');
              if (j + 1 < rows && (i + j) % 2) { var d = knot(i, j + 1); pen.rod([a[0], spec.p[1] + 0.02, a[1]], [d[0], spec.p[1] + 0.02, d[1]], 0.14 + 0.14 * lit, col, { m: 'neon', a: 0.2 + 0.4 * lit }, 'box'); }
              if (top) pen.rod([a[0], top - 0.05, a[1]], [b[0], top - 0.05, b[1]], 0.5 + 0.5 * lit, '#7af0f0', { m: 'neon', a: 0.06 + 0.17 * lit }, 'box');
            }
          }
        }
      };
    });

    /* Kelp: strands from the dark to the light, all leaning the same way at
       the same time, one after another. */
    Rigs.register('jd_kelp', function (spec) {
      var strands = spec.strands || [];
      return {
        radius: 240,
        draw: function (pen, t, c) {
          var k = bloom(c);
          for (var i = 0; i < strands.length; i++) {
            var s = strands[i], y0 = s[1], y1 = s[3], seed = s[4], n = Math.round((y1 - y0) / 11.5), prev = null, far = pen.away([s[0], (y0 + y1) / 2, s[2]]) > 150;
            for (var j = 0; j <= n; j++) {
              var u = j / n, lean = u * u * 9;
              var p = [s[0] + Math.sin(t * 0.42 + seed * 0.2 - u * 2.6) * lean + Math.sin(u * 7 + seed) * 1.6, y0 + (y1 - y0) * u, s[2] + Math.cos(t * 0.35 + seed * 0.2 - u * 2.2) * lean * 0.7 + Math.cos(u * 6 + seed) * 1.6];
              if (prev) {
                pen.rod(prev, p, 1.1 - 0.5 * u, j % 2 ? KELP : '#27ae74', null, 'box');
                var side = j % 2 ? 1 : -1, f = frame([(p[0] + prev[0]) / 2, (p[1] + prev[1]) / 2, (p[2] + prev[2]) / 2], seed + j * 1.3, 1);
                pen.part(child(f, [side * 0.4, 0, 0], 0, 0, side * (0.7 + 0.22 * Math.sin(t * 0.9 + j + seed))), 'box', [side * 0.4, 3.9, 0], [2.1, 8.4, 0.24], j % 3 ? LEAF : KELP);
                if (!far) pen.part(child(f, [-side * 0.4, 2, 0], 0, 0, -side * (0.9 + 0.2 * Math.sin(t * 0.8 + j * 1.4))), 'box', [-side * 0.3, 3.0, 0], [1.7, 6.2, 0.24], j % 3 ? KELP : LEAF);
                if (j % 2 === 0) pen.part(f, 'box', [side * 1.1, 1.4, 0], [1.0, 1.2, 1.0], k > 0.02 ? blend(GOLD, wash(j, t), k) : GOLD, { m: 'neon' });
              }
              prev = p;
            }
          }
        }
      };
    });

    /* An anemone the size of a bush: it leans away from you as you go by. */
    Rigs.register('jd_anemone', function (spec) {
      var S = spec.s || 1, col = spec.c || HOT, seed = spec.seed || 0, shy = 0, from = 0, tip = blend(col, '#ffffff', 0.6);
      return {
        radius: 16,
        update: function (dt, t, c) { var who = near(c, spec.p, 5 + S * 2, 7); shy = approach(shy, who ? 1 : 0, 5, dt); if (who) from = Math.atan2(spec.p[0] - who.pos[0], spec.p[2] - who.pos[2]); },
        draw: function (pen, t, c) {
          var away = pen.away(spec.p);
          if (away > 190) return;
          var f = frame([spec.p[0], spec.p[1] + 1.0 * S, spec.p[2]], 0, S), n = away < 45 ? 12 : (away < 100 ? 7 : 5), k = bloom(c);
          for (var i = 0; i < n; i++) {
            var a = i * 2.4 + seed, r = 0.72 * Math.sqrt((i + 0.6) / n), lean = 0.25 + r * 0.9 + 0.22 * Math.sin(t * 1.3 + a * 2 + seed), g = child(f, [Math.sin(a) * r, 0, Math.cos(a) * r], 0, a, 0);
            g = child(g, [0, 0, 0], lean * (1 - shy * 0.4), 0, 0.12 * Math.sin(t * 1.7 + i));
            if (shy > 0.05) g = { p: g.p, r: Rigs.mul(Rigs.mul(Rigs.rot(0, from, 0), Rigs.mul(Rigs.rot(shy * 0.8, 0, 0), Rigs.rot(0, -from, 0))), g.r), s: g.s };
            pen.part(g, 'box', [0, 0.7, 0], [0.34, 1.5, 0.34], col);
            if (away < 45) { g = child(g, [0, 1.4, 0], 0.3 + 0.3 * Math.sin(t * 1.1 + a), 0, 0); pen.part(g, 'box', [0, 0.45, 0], [0.28, 1.0, 0.28], col); pen.part(g, 'box', [0, 1.05, 0], [0.42, 0.4, 0.42], k > 0.02 ? blend(tip, wash(i, t), k) : tip, { m: 'neon' }); }
            else pen.part(g, 'box', [0, 1.6, 0], [0.42, 0.5, 0.42], tip, { m: 'neon' });
          }
        }
      };
    });

    /* The crown of one of the Garden's two: a great soft head of tentacles,
       and the family of clownfish that will not have a word said against it. */
    Rigs.register('jd_crown', function (spec) {
      var L = spec.look ? 1 : 0, A = L ? '#c86aff' : '#ff6a8a', B = L ? '#ffb0e8' : '#ffc04a';
      return {
        radius: 30,
        draw: function (pen, t, c) {
          var k = bloom(c), f = frame(spec.p, t * (L ? -0.05 : 0.06), 1), i, off = pen.away(spec.p) > 110, n = off ? 18 : 26;
          pen.part(f, 'box', [0, 0.3, 0], [5.0, 1.0, 5.0], A); pen.part(f, 'box', [0, 0.9, 0], [2.0, 0.5, 2.0], B, { m: 'neon' });
          for (i = 0; i < n; i++) {
            var a = i * 2.4, r = 2.6 * Math.sqrt((i + 1) / n), g = child(child(f, [Math.sin(a) * r, 0.5, Math.cos(a) * r], 0, a, 0), [0, 0, 0], 0.15 + r * 0.34 + 0.16 * Math.sin(t * 1.2 + a), 0, 0), col = k > 0.02 ? blend(A, wash(i, t), k * 0.7) : A;
            pen.part(g, 'box', [0, 1.1, 0], [0.62, 2.3, 0.62], col);
            if (off) continue;
            g = child(g, [0, 2.2, 0], 0.22 + 0.24 * Math.sin(t * 1.0 + a * 1.7), 0, 0); pen.part(g, 'box', [0, 0.8, 0], [0.5, 1.7, 0.5], col); pen.part(g, 'box', [0, 1.8, 0], [0.76, 0.7, 0.76], B, { m: 'neon' });
          }
          pen.blocks = true;
          for (i = 0; i < 3; i++) {
            var b = t * (0.8 + i * 0.13) * (i % 2 ? -1 : 1) + i * 2, q = [spec.p[0] + Math.cos(b) * (3.4 + i * 0.7), spec.p[1] + 3.0 + Math.sin(t * 1.7 + i) * 1.3, spec.p[2] + Math.sin(b) * (3.4 + i * 0.7)], s = i === 2 ? 1.0 : 1.7;
            var h = frame(q, i % 2 ? PI - b : -b, s), w = Math.sin(t * 9 + i) * 0.4;
            pen.part(h, 'box', [0, 0, 0], [0.5, 1.0, 1.7], ORANGE); for (var m = -1; m <= 1; m++) pen.part(h, 'box', [0, 0, m * 0.55 + 0.1], [0.54, 1.04, 0.2], '#ffffff'); pen.part(child(h, [0, 0, -0.85], 0, w, 0), 'box', [0, 0, -0.3], [0.16, 0.9, 0.6], ORANGE); eyes(pen, h, 0.24, 0.2, 0.7, 0.2, 0, 0); pen.part(h, 'box', [0, 0.66, 0], [0.12, 0.4, 0.9], INK);
          }
          pen.blocks = false;
        }
      };
    });

    /* Polyps on their rock: open like daisies until somebody is close, then
       shut, one after another. */
    Rigs.register('jd_polyps', function (spec) {
      var shut = [0, 0, 0], seed = spec.seed || 0, col = spec.c || HOT;
      return {
        radius: 14,
        update: function (dt, t, c) { var who = near(c, spec.p, 8, 8) ? 1 : 0; for (var i = 0; i < 3; i++) shut[i] = approach(shut[i], who, who ? 9 - i * 2.4 : 1.2 + i * 0.3, dt); },
        draw: function (pen, t, c) {
          if (pen.away(spec.p) > 130) return;
          var k = bloom(c);
          for (var i = 0; i < 3; i++) {
            var x = (i - 1) * 1.05, f = child(frame(spec.p, spec.yaw || 0, 1), [x, 0.7, Math.sin(i * 2 + seed) * 0.3], 0, 0, 0), h = 0.9 + 0.5 * hash(i + seed * 3), open = (1 - shut[i]) * (0.85 + 0.15 * Math.sin(t * 1.1 + i * 2 + seed));
            pen.part(f, 'box', [0, h / 2, 0], [0.6, h, 0.6], blend(col, '#ffffff', 0.45)); pen.part(f, 'box', [0, h + 0.1, 0], [0.7, 0.3, 0.7], GOLD, { m: 'neon' });
            for (var j = 0; j < 7; j++) pen.part(child(child(f, [0, h, 0], 0, j * TAU / 7, 0), [0, 0, 0.28], open * 1.25, 0, 0), 'box', [0, 0.45, 0], [0.42, 0.95, 0.12], k > 0.02 ? blend(col, wash(j, t), k) : col, j % 2 ? { m: 'neon' } : null);
          }
        }
      };
    });

    /* Plankton: a glitter in the air wherever you look from close to, and a
       swirl of it behind anybody running. */
    Rigs.register('jd_plankton', function (spec) {
      var n = spec.n || 90, trails = {}, last = 0;
      return {
        radius: 4000,
        update: function (dt, t, c) {
          if (t - last < 0.07) return;
          last = t;
          var list = players(c), seen = {};
          for (var i = 0; i < list.length; i++) {
            var q = list[i], id = String(q.id === undefined ? i : q.id); seen[id] = 1;
            if (!q.pos) continue;
            var tr = trails[id] || (trails[id] = []), top = tr[0];
            if (!top || Math.hypot(q.pos[0] - top[0], q.pos[1] - top[1], q.pos[2] - top[2]) > 0.5) tr.unshift([q.pos[0], q.pos[1], q.pos[2], t]);
            while (tr.length > 14 || (tr.length && t - tr[tr.length - 1][3] > 1.1)) tr.pop();
          }
          for (var key in trails) if (!seen[key]) delete trails[key];
        },
        draw: function (pen, t, c) {
          var e = pen.eye || spec.p, k = bloom(c), i, W = 46;
          for (i = 0; i < n; i++) {
            // a box of specks that wraps round the eye
            var x = frac(hash(i * 1.3) + (Math.sin(t * 0.05 + i) * 3 - e[0]) / W) * W - W / 2, y = frac(hash(i * 2.9) + (t * (0.3 + hash(i) * 0.5) - e[1]) / W) * W - W / 2, z = frac(hash(i * 4.1) + (Math.cos(t * 0.06 + i) * 3 - e[2]) / W) * W - W / 2, d = Math.hypot(x, y, z);
            if (d < 4 || d > W / 2) continue;
            var on = Math.max(0, Math.sin(t * (0.8 + hash(i * 6.1)) + i * 2.6)) * Math.min(1, (d - 4) / 5) * Math.min(1, (W / 2 - d) / 6), s = 0.10 + hash(i * 8.3) * 0.12;
            if (on > 0.04) pen.part(frame([e[0] + x, e[1] + y, e[2] + z], i, 1), 'box', [0, 0, 0], [s, s, s], k > 0.02 ? WASH[i % 8] : [CYAN, PEARL, MINT, '#ffc8f0'][i % 4], { m: 'neon', a: 0.85 * on });
          }
          for (var key in trails) {
            var tr = trails[key];
            for (i = 0; i < tr.length; i++) {
              var q = tr[i], age = t - q[3];
              if (age > 1.1 || pen.away(q) > 120) continue;
              for (var j = 0; j < 2; j++) { var a = i * 1.1 + j * PI + t * 2.4, r = 0.5 + age * 1.3; pen.part(frame([q[0] + Math.cos(a) * r, q[1] + 1.0 + j * 1.6 + Math.sin(a * 1.3) * 0.7 + age, q[2] + Math.sin(a) * r], a, 1), 'box', [0, 0, 0], [0.24, 0.24, 0.24], WASH[(i + j * 3) % 8], { m: 'neon', a: 0.9 * (1 - age / 1.1) }); }
            }
          }
        }
      };
    });

    // ================================================================= people
    var Folk = function () { return global.SkySprintFolk; };
    /* A diver's helmet, the old brass sort. */
    var helmet = function (pen, f) {
      pen.part(f, 'sph', [0, -0.62, 0], [2.5, 2.5, 2.5], '#d8a040', { m: 'metal' }); pen.part(f, 'cyl', [0, -1.7, 0], [2.7, 0.4, 2.6], '#b8802a', { m: 'metal' });
      pen.part(f, 'cyl', [0, -0.56, 1.0], [1.5, 0.6, 1.5], '#f0c060', { rx: PI / 2, m: 'metal' }); pen.part(f, 'cyl', [0, -0.56, 1.1], [1.15, 0.6, 1.15], '#1a2a4a', { rx: PI / 2 }); pen.part(f, 'box', [-0.2, -0.36, 1.42], [0.34, 0.14, 0.04], '#c8f4ff', { m: 'neon', rz: 0.6 });
      for (var s = -1; s <= 1; s += 2) pen.part(f, 'cyl', [s * 1.06, -0.56, 0.1], [0.9, 0.5, 0.9], '#f0c060', { rz: PI / 2, m: 'metal' });
      pen.part(f, 'cyl', [0, 0.72, -0.2], [0.5, 0.5, 0.5], '#b8802a', { m: 'metal' });
    };
    /* A diver about the place: waving the race off, or asleep in a deckchair
       in a helmet. */
    Rigs.register('jd_diver', function (spec) {
      var yaw = spec.yaw || 0, hi = 0;
      return {
        radius: 24,
        update: function (dt, t, c) { if (spec.job !== 'wave') return; var who = near(c, spec.p, 26, 10); hi = approach(hi, who ? 1 : 0.25, 3, dt); yaw = approachAngle(yaw, toward(who, spec.p, spec.yaw), 3, dt); },
        draw: function (pen, t) {
          var F = Folk(), M = global.Mannequin;
          if (!F || !M || pen.away(spec.p) > 170) return;
          var o, f = frame(spec.p, yaw, 1);
          if (spec.job === 'wave') { o = M.merge(M.idle(t, 2), M.wave(t, 1), { t: t, hat: helmet, kit: [{ k: 'backpack', c: '#e0503e' }] }); }
          else { o = { t: t, hat: helmet, sit: 'ground', lean: -0.62 + 0.03 * Math.sin(t * 0.9), nod: 0.35, la: -0.3, ra: -0.3, lx: 0.5, rx: 0.5 }; }
          F.person(pen, f, o);
          // bubbles, though there is no water
          for (var i = 0; i < 4; i++) { var u = frac(t * 0.5 + i / 4), p = point(f, [0.3 * Math.sin(i * 3 + t), (spec.job === 'wave' ? 5.8 : 4.2) + u * 5, -0.4 - (spec.job === 'wave' ? 0 : 1.4)]); pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [0.24 + u * 0.4, 0.24 + u * 0.4, 0.24 + u * 0.4], '#c8f4ff', { a: 0.7 * (1 - u), m: 'glass' }); }
        }
      };
    });

    /* The captain, going round and round with the periscope. */
    Rigs.register('jd_captain', function (spec) {
      return {
        radius: 20,
        draw: function (pen, t) {
          var F = Folk(), M = global.Mannequin;
          if (pen.away(spec.p) > 120) return;
          var a = Math.sin(t * 0.32) * 1.9 + PI, f = frame(spec.p, a, 1);
          pen.part(f, 'box', [0, 5.0, 0], [1.2, 1.0, 1.4], BRASS, { m: 'metal' }); pen.part(f, 'box', [0, 5.0, -0.9], [0.8, 0.7, 0.5], INK);
          for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.6, 4.4, 0], 0, 0, s * -0.5), 'box', [s * 0.8, 0, 0], [1.7, 0.28, 0.28], INK);
          if (!F || !M) return;
          var g = child(f, [0, 0, -2.0], 0, 0, 0), step = Math.cos(t * 0.32) * 0.35;
          F.person(pen, g, M.merge(M.walk(t * 2.2, Math.abs(step)), { t: t, hat: F.HATS.sailor, lean: 0.12, aimL: [1.1, 2.3, 1.9], aimR: [-1.1, 2.3, 1.9], kit: [{ k: 'neckerchief', c: '#e0503e' }] }));
        }
      };
    });

    // ================================================================= things
    /* The periscope's other end, looking about for the sea. */
    Rigs.register('jd_scope', function (spec) {
      return { radius: 20, draw: function (pen, t) {
        var f = frame(spec.p, Math.sin(t * 0.32) * 1.9, 1); pen.part(f, 'box', [0, 0.4, 0.3], [1.2, 1.3, 1.9], STEEL, { m: 'metal' }); pen.part(f, 'box', [0, 0.4, 1.3], [0.9, 0.9, 0.2], CYAN, { m: 'neon' }); pen.part(f, 'box', [0, 0.4, 5.0], [1.6, 1.6, 7.0], CYAN, { m: 'neon', a: 0.07 });
      } };
    });

    /* A piston: up, and a breath of steam, and down. */
    Rigs.register('jd_piston', function (spec) {
      return { radius: 14, draw: function (pen, t, c) {
        if (pen.away(spec.p) > 110) return;
        var u = t * 0.8 + (spec.seed || 0), y = 1.6 + 1.5 * Math.sin(u * TAU), f = frame(spec.p, 0, 1);
        pen.part(f, 'cyl', [0, y / 2 + 0.6, 0], [0.9, y + 1.2, 0.9], STEEL, { m: 'metal' }); pen.part(f, 'cyl', [0, y + 1.5, 0], [2.5, 0.9, 2.5], BRASS, { m: 'metal' }); pen.part(f, 'cyl', [0, y + 2.1, 0], [1.7, 0.4, 1.7], HULL);
        for (var i = 0; i < 2; i++) { var v = frac(u + i * 0.5); pen.part(f, 'sph', [(i ? 1 : -1) * (1.1 + v), 1.0 + v * 2.4, 0], [0.5 + v * 1.4, 0.5 + v * 1.4, 0.5 + v * 1.4], '#f4faff', { a: 0.34 * (1 - v), m: 'glass' }); }
      } };
    });

    /* Her screw, still turning over, on nothing. */
    Rigs.register('jd_prop', function (spec) {
      var R = spec.r || 6;
      return { radius: 20, draw: function (pen, t) {
        var f = frame(spec.p, 0, 1), i; pen.part(f, 'cyl', [0, 0, 0.6], [2.4, 2.0, 2.4], BRASS, { rx: PI / 2, m: 'metal' }); pen.part(f, 'cone', [0, 0, 2.2], [2.0, 1.6, 2.0], BRASS, { rx: PI / 2, m: 'metal' });
        for (i = 0; i < 4; i++) { var g = child(f, [0, 0, 0.6], 0, 0, t * 0.9 + i * PI / 2); pen.part(g, 'box', [0, R * 0.36, 0], [1.6, R * 0.5, 0.4], BRASS, { ry: 0.6, m: 'metal' }); pen.part(g, 'box', [0, R * 0.74, 0], [3.0, R * 0.52, 0.36], '#d89a38', { ry: 0.6, m: 'metal' }); }
      } };
    });

    /* A valve or a helm, being minded by nobody. */
    Rigs.register('jd_wheel', function (spec) {
      var R = spec.r || 1.5;
      return { radius: 10, draw: function (pen, t) {
        if (pen.away(spec.p) > 100) return;
        var f = child(frame(spec.p, spec.yaw, 1), [0, 0, 0], 0, 0, Math.sin(t * 0.5 + (spec.seed || 0)) * 1.4);
        for (var i = 0; i < 8; i++) { var a = i * TAU / 8; pen.part(f, 'box', [Math.cos(a) * R, Math.sin(a) * R, 0], [0.3, R * 0.84, 0.3], HULL, { rz: a }); if (i < 4) pen.part(f, 'box', [0, 0, 0], [0.2, R * 2.5, 0.2], BRASS, { rz: i * PI / 4, m: 'metal' }); }
        pen.part(f, 'box', [0, 0, 0.1], [0.6, 0.6, 0.4], BRASS, { m: 'metal' });
      } };
    });

    /* The jelly roger. */
    Rigs.register('jd_flag', function (spec) {
      var W = spec.w || 5, H = spec.h || 3;
      return { radius: 12, draw: function (pen, t) {
        var f = frame(spec.p, spec.yaw || 0.4, 1), n = 5, g = f;
        for (var i = 0; i < n; i++) { var w = Math.sin(t * 4 - i * 0.9) * 0.26; g = child(g, [i ? W / n : 0, 0, 0], 0, w, 0); pen.part(g, 'box', [W / n / 2, 0, 0], [W / n + 0.05, H, 0.1], INK); }
        pen.part(child(f, [W * 0.44, 0, 0.32 + Math.sin(t * 4 - 2) * 0.2], 0, Math.sin(t * 4 - 1.6) * 0.2, 0), 'box', [0, 0, 0], [H * 0.9, H * 0.9, 0.06], INK, { dec: 'jd_roger' });
      } };
    });

    /* Washing.  An octopus has eight sleeves to a jumper. */
    Rigs.register('jd_washing', function (spec) {
      var a = spec.p, b = spec.q, legs = spec.legs || 6;
      return { radius: 24, draw: function (pen, t) {
        if (pen.away(a) > 170) return;
        var yaw = facing(a, b), L = Math.hypot(b[0] - a[0], b[2] - a[2]), at = function (u) { return [mixn(a[0], b[0], u), mixn(a[1], b[1], u) - Math.sin(u * PI) * 0.7, mixn(a[2], b[2], u)]; }, i, prev = a;
        for (i = 1; i <= 6; i++) { var p = at(i / 6); pen.rod(prev, p, 0.12, CREAM, null, 'box'); prev = p; }
        for (i = 0; i < legs; i++) {
          var q = at((i + 0.7) / (legs + 0.4)), f = child(frame(q, yaw + PI / 2, 1), [0, 0, 0], Math.sin(t * 1.6 + i * 0.8) * 0.28, 0, 0), col = [HOT, CYAN, SUN, MINT, ORANGE, '#c88aff', CREAM, HULL][i % 8];
          if (spec.johns && i === 2) { pen.part(f, 'box', [0, -1.4, 0], [2.2, 2.6, 0.2], HULL); for (var s = 0; s < 4; s++) pen.part(f, 'box', [-0.9 + s * 0.6, -3.6, 0], [0.42, 2.2, 0.2], HULL); for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.5, -0.9, 0], [1.2, 0.5, 0.2], HULL, { rz: s * 0.5 }); continue; }
          pen.part(f, 'box', [0, -0.9, 0], [0.7, 1.6, 0.2], col); pen.part(f, 'box', [0.24, -1.9, 0], [1.1, 0.6, 0.2], col); pen.part(f, 'box', [0, -0.3, 0], [0.76, 0.3, 0.24], CREAM); pen.part(f, 'box', [0, 0.05, 0], [0.16, 0.4, 0.26], '#a87a5a');
        }
        void L;
      } };
    });

    /* A string of bulbs, in the drift's colours. */
    Rigs.register('jd_lights', function (spec) {
      var a = spec.p, b = spec.q, n = spec.n || 12;
      return { radius: 30, draw: function (pen, t, c) {
        if (pen.away(a) > 190) return;
        var prev = a, k = bloom(c);
        for (var i = 1; i <= n; i++) { var u = i / n, p = [mixn(a[0], b[0], u), mixn(a[1], b[1], u) - Math.sin(u * PI) * 2.0, mixn(a[2], b[2], u) + Math.sin(t * 0.8 + u * 3) * 0.2 * Math.sin(u * PI)]; pen.rod(prev, p, 0.1, INK, null, 'box'); if (i < n) pen.part(frame(p, 0, 1), 'box', [0, -0.4, 0], [0.5, 0.6, 0.5], WASH[i % 8], { m: 'neon', a: k || Math.sin(t * 2 + i * 1.7) > -0.5 ? 0.999 : 0.5 }); prev = p; }
      } };
    });

    /* Cables out of her torn end, spitting now and then. */
    Rigs.register('jd_cable', function (spec) {
      var L = spec.l || 5, seed = spec.seed || 0;
      return { radius: 14, draw: function (pen, t) {
        if (pen.away(spec.p) > 120) return;
        for (var j = 0; j < 2; j++) {
          var prev = [spec.p[0] + j * 0.8, spec.p[1], spec.p[2] + j * 0.5], long = L * (1 - j * 0.35);
          for (var i = 1; i <= 4; i++) { var u = i / 4, p = [spec.p[0] + j * 0.8 + Math.sin(t * 0.9 + seed + j * 2 + u) * u * 0.9, spec.p[1] - u * long, spec.p[2] + j * 0.5 + Math.cos(t * 0.7 + seed + j) * u * 0.6]; pen.rod(prev, p, 0.24, [INK, HULL][j], null, 'box'); prev = p; }
          if (hash(Math.floor(t * 7) + seed * 3 + j * 9) > 0.72) for (i = 0; i < 4; i++) { var a = hash(i + Math.floor(t * 30)) * TAU; pen.part(frame(prev, a, 1), 'box', [0, -0.3, 0.5], [0.12, 0.12, 0.9], GOLD, { m: 'neon', rx: a }); }
        }
      } };
    });

    /* Bubbles going up in a column. */
    Rigs.register('jd_bubbles', function (spec) {
      var n = spec.n || 10, H = spec.h || 30, W = spec.w || 1;
      return { radius: H, draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var u = frac(t * (6 + 3 * hash(i)) / H + hash(i * 3.1)), y = u * H, s = (0.4 + hash(i * 7) * 0.8) * (0.6 + u * 0.8) * Math.min(1, (1 - u) * 8), p = [spec.p[0] + Math.sin(t * 1.4 + i * 2 + y * 0.2) * W, spec.p[1] + y, spec.p[2] + Math.cos(t * 1.1 + i * 3 + y * 0.17) * W];
          if (pen.away(p) > 190) continue;
          pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [s, s, s], '#c8f6ff', { a: 0.55, m: 'glass' }); if (pen.away(p) < 60) pen.part(frame(p, 0, 1), 'box', [-s * 0.2, s * 0.24, s * 0.3], [s * 0.2, s * 0.14, 0.05], '#ffffff', { m: 'neon', a: 0.9 });
        }
      } };
    });

    /* The Grotto's own stars: they drift, and make way. */
    Rigs.register('jd_fireflies', function (spec) {
      var n = spec.n || 40, W = spec.w || 60, H = spec.h || 10, D = spec.d || 24;
      return { radius: 60, draw: function (pen, t, c) {
        if (pen.away(spec.p) > 170) return;
        var k = bloom(c);
        for (var i = 0; i < n; i++) {
          var on = 0.5 + 0.5 * Math.sin(t * (0.7 + hash(i)) + i * 2.2), p = [spec.p[0] + (hash(i * 1.1) - 0.5) * W + Math.sin(t * 0.3 + i) * 3, spec.p[1] + (hash(i * 2.7) - 0.5) * H + Math.sin(t * 0.5 + i * 2) * 1.2, spec.p[2] + (hash(i * 3.9) - 0.5) * D + Math.cos(t * 0.27 + i) * 3], f = frame(p, i, 1), col = k ? WASH[i % 8] : [CYAN, MINT, GOLD, '#ffb8f0'][i % 4];
          pen.part(f, 'box', [0, 0, 0], [0.24, 0.24, 0.24], col, { m: 'neon' }); pen.part(f, 'box', [0, 0, 0], [0.9 * on + 0.3, 0.9 * on + 0.3, 0.9 * on + 0.3], col, { m: 'neon', a: 0.24 * on });
        }
      } };
    });

    /* Pearls down the chute to the desk, plink, plink. */
    Rigs.register('jd_pearls', function (spec) {
      var a = spec.p, b = spec.q, n = spec.n || 8;
      return { radius: 30, draw: function (pen, t) {
        if (pen.away(a) > 150) return;
        for (var i = 0; i < n; i++) { var u = frac(t * 0.16 + i / n), v = u * u * 0.4 + u * 0.6, drop = u > 0.93 ? (u - 0.93) * 40 : 0, s = 0.8 + 0.35 * hash(i); pen.part(frame([mixn(a[0], b[0], v), mixn(a[1], b[1], v) + Math.abs(Math.sin(u * 22)) * 0.24 - drop, mixn(a[2], b[2], v)], u * 20, 1), 'sph', [0, 0, 0], [s, s, s], [PEARL, '#ffd8f0', '#d8f4ff'][i % 3], { m: 'metal' }); }
      } };
    });

    /* The channel buoy, off the raft: its light, its bell. */
    Rigs.register('jd_buoy', function (spec) {
      return { radius: 30, draw: function (pen, t) {
        var f = child(frame(spec.p, 0, 1), [0, Math.sin(t * 0.9) * 0.5, 0], Math.sin(t * 0.8) * 0.10, t * 0.05, Math.sin(t * 0.63) * 0.12), on = frac(t / 2.4) < 0.3, i;
        pen.part(f, 'cyl', [0, -0.6, 0], [5.6, 1.8, 5.6], HULL); for (i = 0; i < 4; i++) pen.part(f, 'cyl', [0, 1.4 + i * 1.7, 0], [3.6 - i * 0.7, 1.7, 3.6 - i * 0.7], i % 2 ? HULL : CREAM);
        pen.part(f, 'box', [0, 8.6, 0], [1.4, 1.4, 1.4], on ? '#fff0a0' : '#c89a3a', on ? { m: 'neon' } : null); if (on) { pen.part(f, 'box', [0, 8.6, 0], [4, 4, 4], GOLD, { m: 'neon', a: 0.2 }); pen.part(f, 'box', [0, 8.6, 0], [9, 9, 9], GOLD, { m: 'neon', a: 0.07, ry: 0.6 }); }
        pen.part(f, 'box', [0, 9.6, 0], [2.0, 0.4, 2.0], INK); pen.part(child(f, [1.9, 6.4, 0], 0, 0, Math.sin(t * 1.6) * 0.4), 'cone', [0, -0.5, 0], [1.1, 1.2, 1.1], BRASS, { m: 'metal' });
      } };
    });

    /* The raft's chain, up to the boat overhead. */
    Rigs.register('jd_chain', function (spec) {
      var a = spec.p, b = spec.q, n = spec.n || 50;
      return { radius: 220, draw: function (pen, t) {
        var prev = a;
        for (var i = 1; i <= n; i++) {
          var u = i / n, sag = Math.sin(u * PI) * 11, p = [mixn(a[0], b[0], u) + Math.sin(t * 0.4 + u * 5) * u * 1.4, mixn(a[1], b[1], u) - sag * 0.6, mixn(a[2], b[2], u) + sag + Math.cos(t * 0.33 + u * 4) * u * 1.4], g = heading([(p[0] + prev[0]) / 2, (p[1] + prev[1]) / 2, (p[2] + prev[2]) / 2], prev, p, 1), L = Math.hypot(p[0] - prev[0], p[1] - prev[1], p[2] - prev[2]);
          g = child(g, [0, 0, 0], 0, 0, i % 2 ? PI / 2 : 0); pen.part(g, 'box', [0.42, 0, 0], [0.3, 0.34, L * 1.1], STEEL, { m: 'metal' }); pen.part(g, 'box', [-0.42, 0, 0], [0.3, 0.34, L * 1.1], STEEL, { m: 'metal' });
          if (i % 7 === 3) pen.part(g, 'box', [0, 0, 0], [1.6, 0.9, 0.7], [HOT, SUN, MINT][i % 3]);
          prev = p;
        }
      } };
    });

    /* What a pearl does with the light. */
    Rigs.register('jd_glint', function (spec) {
      var S = spec.s || 5;
      return { radius: 20, draw: function (pen, t, c) {
        var k = bloom(c), f = frame(spec.p, 0, 1), i;
        for (i = 0; i < 2; i++) pen.part(f, 'sph', [0, 0, 0], [S * (1.24 + i * 0.3 + 0.06 * Math.sin(t * 1.4)), S * (1.24 + i * 0.3 + 0.06 * Math.sin(t * 1.4)), S * (1.24 + i * 0.3 + 0.06 * Math.sin(t * 1.4))], k ? wash(i, t) : ['#ffd8f4', '#c8e8ff'][i], { m: 'neon', a: 0.10 });
        for (i = 0; i < 3; i++) { var u = frac(t * 0.4 + i / 3), a = i * 2.3 + Math.floor(t * 0.4 + i / 3), p = [Math.sin(a) * S * 0.5, S * (0.1 + 0.36 * Math.sin(a * 2)), Math.cos(a) * S * 0.5], g = child(f, p, 0, a, u * 2), s = Math.sin(u * PI) * S * 0.24; pen.part(g, 'box', [0, 0, 0.1], [s, s * 0.14, 0.06], '#ffffff', { m: 'neon' }); pen.part(g, 'box', [0, 0, 0.1], [s * 0.14, s, 0.06], '#ffffff', { m: 'neon' }); }
      } };
    });

    /* Notes coming up off the bells as they breathe. */
    Rigs.register('jd_notes', function (spec) {
      var seed = spec.seed || 0;
      return { radius: 30, draw: function (pen, t) {
        if (pen.away(spec.p) > 170) return;
        for (var i = 0; i < 3; i++) { var u = frac(t * 0.2 + i / 3 + seed * 0.13), f = child(frame([spec.p[0] + Math.sin(t * 0.7 + i * 2 + seed) * 4, spec.p[1] + 1 + u * 12, spec.p[2] + Math.cos(t * 0.5 + i * 3) * 4], t * 0.6 + i, 0.8), [0, 0, 0], 0, 0, 0.2 * Math.sin(t * 2 + i)), col = WASH[Math.floor(seed + i * 3) % 8], a = Math.sin(u * PI); pen.part(f, 'box', [0, 0, 0], [1.3, 0.9, 0.5], col, { m: 'neon', a: a }); pen.part(f, 'box', [0.55, 1.5, 0], [0.22, 3.0, 0.22], col, { m: 'neon', a: a }); pen.part(f, 'box', [1.0, 2.8, 0], [1.0, 0.5, 0.22], col, { m: 'neon', a: a }); }
      } };
    });

    /* Fireworks over the crown: each one opens as a jellyfish, and sinks. */
    Rigs.register('jd_fireworks', function (spec) {
      var shots = [];
      return {
        radius: 160,
        event: function (kind, msg) { if (kind === 'cp' && msg && msg.finish) { var t = Rigs.clock(); for (var i = 0; i < 4; i++) shots.push([t + i * 0.45, shots.length * 1.7 + i * 2.1, i]); } },
        draw: function (pen, t) {
          for (var i = shots.length - 1; i >= 0; i--) {
            var q = shots[i], age = t - q[0];
            if (age < 0) continue;
            if (age > 3.4) { shots.splice(i, 1); continue; }
            var top = [spec.p[0] + Math.cos(q[1]) * 26, spec.p[1] + 30 + (q[2] % 2) * 9, spec.p[2] + Math.sin(q[1]) * 26];
            if (age < 0.7) { var u = age / 0.7; pen.part(frame([mixn(spec.p[0], top[0], u), mixn(spec.p[1], top[1], 1 - (1 - u) * (1 - u)), mixn(spec.p[2], top[2], u)], 0, 1), 'box', [0, 0, 0], [0.6, 3, 0.6], GOLD, { m: 'neon' }); continue; }
            var v = age - 0.7, fade = 1 - v / 2.7, r = 11 * (1 - Math.exp(-v * 4)), sq = squeeze(v * 0.9);
            jelly(pen, frame([top[0], top[1] - v * v * 1.4, top[2]], q[1], 1), { r: r, t: t, sq: sq * 0.7, pal: JELLIES[q[2] % 5], seed: q[1], q: 1, a: 0.34 * fade, len: r * 1.5, tent: 9 });
          }
        }
      };
    });

    // =============================================================== machines
    var SM = global.SkyMachines;
    if (SM && SM.look) {
      var sound = function (ctx, name, at, vol) { if (ctx && ctx.sound) ctx.sound(name, at, vol === undefined ? 1 : vol); };
      var spot = function (ctx, msg, or) { return (ctx && ctx.playerPos ? ctx.playerPos(msg.id) : null) || or; };
      /* Where a flight from ``q`` to ``to`` is, u of the way (as the rules throw it). */
      var flight = function (q, to, hop, u) {
        var lift = 0.5 * SM.GRAVITY * hop[1] * hop[0] * hop[0] * u * (1 - u);
        return [mixn(q[0], to[0], u), mixn(q[1], to[1] + SM.MIDDLE, u) + lift, mixn(q[2], to[2], u)];
      };

      // ------------------------------------------------- the moons that fling
      /* A moon jelly hanging in the air, leaning the way it will throw you,
         and the way there in chevrons of light. */
      var moons = function (gold) {
        return {
          draw: function (pen, m, t, ctx) {
            var s = m.s, k = bloom(ctx), n = s.pts.length;
            for (var i = 0; i < n; i++) {
              var q = s.pts[i], nx = s.pts[i + 1], to = nx ? [nx[0], nx[1] - SM.MIDDLE, nx[2]] : s.land, hop = s.hops[i], hit = m.st.hit && m.st.hit[i] ? t - m.st.hit[i] : 9;
              var away = pen.away(q), own = t * 0.5 + i * 0.37 + m.id, sq = hit < 0.8 ? squeeze(hit * 1.2) * 1.4 : beatOf(ctx, t, own, k), aim = facing(q, to), kick = hit < 0.5 ? Math.sin(hit * TAU) * 0.9 : 0;
              var r = s.r * (gold ? 1.45 : 1.25), pal = gold ? { c: '#ffc83a', c2: '#ffe08a', core: '#ffffff', rim: '#fff4b0' } : JELLIES[((s.pal || 0) + i) % 5];
              var f = child(frame([q[0], q[1] - r * 0.35 + 0.5 * Math.sin(t * 1.1 + i * 2), q[2]], aim, 1), [0, 0, 0], 0.42 + 0.06 * Math.sin(t + i), 0, 0);
              jelly(pen, child(f, [0, 0, -kick], 0, i, 0), { r: r, h: r * 1.0, t: t, sq: sq, lag: hit < 0.8 ? sq : squeeze(own - 0.08), pal: pal, seed: i * 2.3, q: detail(away, r), a: 0.42, len: r * 1.9, wash: gold ? 0 : k });
              // a halo to find it by
              for (var g = 0; g < 2; g++) pen.part(frame(q, 0, 1), 'sph', [0, 0, 0], [r * (3.2 + g * 1.6), r * (3.2 + g * 1.6), r * (3.2 + g * 1.6)], pal.rim, { m: 'neon', a: (0.12 - g * 0.06) * (1 + 0.4 * Math.sin(t * 2 + i)) });
              if (hit < 0.6) for (g = 0; g < 10; g++) { var ga = g * TAU / 10, gr = 1 + hit * 11; pen.part(frame([q[0] + Math.cos(ga) * gr, q[1] + Math.sin(ga * 2) * hit * 3, q[2] + Math.sin(ga) * gr], ga, 1), 'box', [0, 0, 0], [0.5, 0.5, 0.9], pal.core, { m: 'neon', a: 1 - hit / 0.6 }); }
              // the way on
              if (away > 260) continue;
              var c1 = gold ? SUN : (k > 0.02 ? wash(i, t) : pal.rim), steps = away > 120 ? 4 : (nx ? 7 : 5);
              for (var j = 0; j < steps; j++) {
                var u = frac((j + t * 0.8 * (1 + 0.25 * k)) / steps) * 0.86 + 0.10, a = flight(q, to, hop, u), b = flight(q, to, hop, u + 0.03), h = heading(a, a, b, 1), glow = Math.sin(u * PI);
                for (var e = -1; e <= 1; e += 2) pen.part(h, 'box', [e * 0.42, 0, -0.2], [0.26, 0.26, 1.25], c1, { ry: -e * 0.72, m: 'neon', a: 0.85 * glow });
              }
            }
          },
          heard: function (m, e, msg, ctx) {
            if (e !== 'orb') return;
            var i = msg.n || 0; (m.st.hit = m.st.hit || {})[i] = msg.t === undefined ? Rigs.clock() : msg.t;
            sound(ctx, gold ? 'jd_golden' : 'jd_moon' + Math.min(4, i), m.s.pts[i], msg.me ? 0.95 : 0.5);
            return true;
          }
        };
      };
      SM.look('jd_moon', moons(false));
      SM.look('jd_golden', moons(true));

      // --------------------------------------------------- the bells you bounce
      /* A bell as wide as a room, its top flattened by everybody who has ever
         used it: the skin gives as you land, and gives you back. */
      SM.look('jd_bell', {
        draw: function (pen, m, t, ctx) {
          var s = m.s, at = SM.pose(m, 0, t);
          if (!at) return;
          var k = bloom(ctx), note = s.note || 0, pal = JELLIES[[1, 0, 4, 2, 3][note % 5]], hit = m.st.hit === undefined ? 9 : t - m.st.hit, away = pen.away(at);
          var dip = hit < 0.9 ? Math.exp(-hit * 4.5) * Math.cos(hit * 19) : 0, own = t * 0.26 + note * 0.21, sq = beatOf(ctx, t, own, k) * 0.35 + Math.max(0, dip) * 0.7, f = frame(at, note + 0.2, 1);
          var wide = 1 + 0.05 * Math.sin(t * 1.7 + note) + dip * 0.14, c = pal.c, c2 = pal.c2, rim = pal.rim, core = pal.core, i, j;
          if (k > 0.02) { c = blend(c, wash(note, t), k); c2 = blend(c2, wash(note + 2, t), k); rim = blend(rim, wash(note + 4, t), k); }
          var tiers = [[5.5, -1.1, 0], [6.7, -2.7, -1.1], [7.3, -4.5, -2.7], [7.0, -5.9, -4.5]];
          for (i = 0; i < 4; i++) {
            var r = tiers[i][0] * wide * (1 - (i > 1 ? 0.10 * sq : 0)), y0 = tiers[i][1] - dip * 0.7, y1 = tiers[i][2] - dip * (i ? 0.7 : 1.0);
            for (j = 0; j < (away < 150 ? 4 : 2); j++) pen.part(f, 'box', [0, (y0 + y1) / 2, 0], [r * 2, y1 - y0, r * 2 * T8 * (away < 150 ? 1 : 1.5)], i === 3 ? rim : (i % 2 ? c2 : c), { ry: j * PI / (away < 150 ? 4 : 2), a: 0.44, m: 'glass' });
          }
          // the skin on top: rings that go out from where somebody landed
          pen.part(f, 'box', [0, 0.05 - dip, 0], [8.2 * wide, 0.1, 8.2 * wide], rim, { m: 'neon', a: 0.34, ry: PI / 4 }); pen.part(f, 'box', [0, 0.08 - dip, 0], [8.2 * wide, 0.1, 8.2 * wide], rim, { m: 'neon', a: 0.34 });
          for (i = 0; i < 4; i++) { var a = i * PI / 2 + PI / 4; pen.part(f, 'box', [Math.cos(a) * 2.5, -1.4 - dip, Math.sin(a) * 2.5], [2.3, 0.9, 2.3], core, { ry: -a, m: 'neon', a: 0.95 }); pen.part(f, 'box', [Math.cos(a) * 2.5, -1.4 - dip, Math.sin(a) * 2.5], [1.1, 1.0, 1.1], c, { ry: -a, m: 'neon', a: 0.95 }); }
          if (hit < 0.9) for (i = 0; i < 8; i++) { a = i * PI / 4; pen.part(f, 'box', [Math.cos(a) * (1 + hit * 9), 0.2 - dip, Math.sin(a) * (1 + hit * 9)], [0.5, 0.2, 1.2 + hit * 7], '#ffffff', { ry: -a, m: 'neon', a: 0.9 * (1 - hit / 0.9) }); }
          // hem, ribbons, tentacles
          var n = away < 150 ? 14 : 8;
          for (i = 0; i < n; i++) { a = i / n * TAU; var L = child(child(f, [Math.cos(a) * 6.9 * wide, -5.7, Math.sin(a) * 6.9 * wide], 0, PI / 2 - a, 0), [0, 0, 0], -0.2 - 0.5 * sq - 0.14 * Math.sin(t * 2.4 + i * 1.7), 0, 0); pen.part(L, 'box', [0, -0.8, 0], [TAU * 7 / n * 0.72, 1.7 + (i % 2) * 0.7, 0.4], i % 2 ? rim : core, { m: 'neon', a: 0.85 }); }
          var trail = function (count, r0, long, w, col, col2, sway, seed) {
            for (i = 0; i < count; i++) {
              var b = i / count * TAU + seed, prev = null;
              for (var q = 0; q <= 4; q++) { var u = q / 4, p = [at[0] + Math.cos(b) * r0 * (1 - 0.3 * u) + Math.sin(t * 1.1 - u * 4 + i * 1.7 + note) * sway * u, at[1] - 5.6 - u * long * (0.8 + 0.2 * hash(i + note)), at[2] + Math.sin(b) * r0 * (1 - 0.3 * u) + Math.cos(t * 0.9 - u * 3.6 + i * 2.1) * sway * u]; if (prev) pen.rod(prev, p, w * (1 - u * 0.55), q % 2 ? col : col2, { m: 'neon', a: 0.72 }, 'box'); prev = p; }
            }
          };
          trail(4, 1.6, 13, 1.5, core, c2, 1.8, 0.4);
          if (away < 230) trail(7, 6.4, 19, 0.34, rim, rim, 2.4, 0.1);
        },
        heard: function (m, e, msg, ctx) {
          if (e !== 'bounce') return;
          m.st.hit = msg.t === undefined ? Rigs.clock() : msg.t; sound(ctx, 'jd_bell' + (m.s.note || 0), spot(ctx, msg, m.s.pts[0]), msg.me ? 1 : 0.55); return true;
        }
      });

      // ------------------------------------------------------------ the streams
      /* A stream in the air: three ribbons of light wound round each other and
         a great many bubbles, all going your way; a whirl where you get in. */
      SM.look('jd_stream', {
        draw: function (pen, m, t, ctx) {
          var s = m.s, L = s.cum[s.cum.length - 1], v = SM.p(m, 'v'), k = bloom(ctx), r = s.r, i, j, q, far = pen.away(s.pts[Math.floor(s.pts.length / 2)]) > 150, STEP = far ? 9 : 5.5, n = Math.floor(L / STEP), cols = [CYAN, '#c8f6ff', PINK];
          var ring = function (at, w) { var a = SM.along(s.pts, s.cum, clamp(at - 0.8, 0, L)), b = SM.along(s.pts, s.cum, clamp(at + 0.8, 0, L)); return heading(SM.along(s.pts, s.cum, clamp(at, 0, L)), a, b, w || 1); };
          var run = t * v * 0.5;
          for (j = 0; j < 3; j++) {
            var prev = null;
            for (i = 0; i <= n; i++) {
              q = Math.min(L, i * STEP);
              var f = ring(q), a = q * 0.16 + j * TAU / 3 - t * 2.2, open = 0.72 + 0.12 * Math.sin(q * 0.2 - t * 3), p = point(f, [Math.cos(a) * r * open, Math.sin(a) * r * open, 0]);
              if (prev) { var hot = 0.5 + 0.5 * Math.sin((q - run) * 0.32 + j); pen.rod(prev, p, 0.30 + 0.34 * hot, k > 0.02 ? blend(cols[j], wash(i + j, t), k) : cols[j], { m: 'neon', a: 0.24 + 0.5 * hot }, 'box'); }
              prev = p;
            }
          }
          var count = far ? 26 : Math.min(84, Math.round(L * 0.6));
          for (i = 0; i < count; i++) {
            q = SM.mod(t * v * (0.75 + 0.4 * hash(i)) + hash(i * 3.3) * L, L);
            var g = ring(q), b = hash(i * 5.7) * TAU + t * 1.6, rr = r * Math.sqrt(hash(i * 2.1)) * 0.92, z = 0.3 + hash(i * 7.9) * 0.75;
            pen.part(g, 'sph', [Math.cos(b) * rr, Math.sin(b) * rr, 0], [z, z, z * 1.4], i % 3 ? '#c8f6ff' : '#ffffff', { m: 'glass', a: 0.62 });
          }
          // arrowheads down the middle, a ring now and then
          for (i = 0; i < (far ? 0 : L / 14); i++) {
            var h = ring(SM.mod(i * 14 + run * 1.6, L)); for (var e = -1; e <= 1; e += 2) pen.part(h, 'box', [e * 0.7, 0, -0.3], [0.34, 0.34, 2.0], '#ffffff', { ry: -e * 0.72, m: 'neon', a: 0.55 });
          }
          var f0 = ring(0.5); for (j = 0; j < 2; j++) for (i = 0; i < 10; i++) { var c = i * TAU / 10 - t * (3 + j) , w = r * (1.15 + j * 0.5 + 0.08 * Math.sin(t * 4)); pen.part(child(f0, [Math.cos(c) * w, Math.sin(c) * w, -j * 1.2], 0, 0, c), 'box', [0, 0, 0], [0.4, w * 0.5, 0.4], j ? CYAN : '#ffffff', { m: 'neon', a: 0.75 - j * 0.35 }); }
        },
        heard: function (m, e, msg, ctx) { if (e === 'swept') sound(ctx, 'jd_stream', spot(ctx, msg, m.s.pts[0]), msg.me ? 1 : 0.5); return true; }
      });

      // -------------------------------------------------- the burst pipe, the heart
      SM.look('jd_burst', {
        draw: function (pen, m, t, ctx) {
          var s = m.s, f = frame(s.p, 0, 1), r = s.r, x = SM.phase(t, s.period, s.ph), on = SM.p(m, 'on_for'), rise = SM.p(m, 'rise'), i, k = bloom(ctx);
          for (i = 0; i < 8; i++) { var a = i * PI / 4; pen.part(f, 'box', [Math.cos(a) * r * 0.86, 0.3, Math.sin(a) * r * 0.86], [r * 0.72, 0.6, 0.7], i % 2 ? '#c87a3a' : '#a85a2a', { ry: PI / 2 - a, m: 'metal' }); pen.part(f, 'box', [Math.cos(a) * r * 1.02, 0.66, Math.sin(a) * r * 1.02], [0.4, 0.24, 0.4], BRASS, { m: 'metal' }); }
          if (x < on) {
            var up = Math.min(1, x / on * 7) * (x > on * 0.86 ? (on - x) / (on * 0.14) : 1), h = Math.max(0.6, rise * up);
            for (i = 0; i < 4; i++) pen.part(f, 'box', [0, h / 2, 0], [r * 1.5, h, r * 0.62], i % 2 ? '#8ae8ff' : '#c8f8ff', { ry: i * PI / 4 + t * 2, m: 'glass', a: 0.36 });
            pen.part(f, 'box', [0, h / 2, 0], [r * 0.6, h, r * 0.6], '#ffffff', { ry: -t * 3, m: 'neon', a: 0.5 });
            for (i = 0; i < 26; i++) { var u = frac(t * 1.5 + i / 26), b = i * 2.4 + Math.floor(t * 1.5 + i / 26), o = r * (0.5 + u * 2.4), low = i % 3 === 0; pen.part(f, 'box', [Math.cos(b) * o, low ? u * h : h + 1.5 + u * 3 - u * u * 13, Math.sin(b) * o], [0.45, 0.45, 0.45], k > 0.02 ? WASH[i % 8] : (i % 2 ? '#ffffff' : CYAN), { m: 'neon', a: 1 - u }); }
          } else {
            var soon = clamp(1 - (1 - x) * s.period / 1.1, 0, 1), shake = soon * Math.sin(t * 46) * 0.12;
            for (i = 0; i < 10; i++) { var v = frac(t * (0.7 + soon * 2.4) + i / 10), q = i * 2.51; pen.part(f, 'sph', [Math.cos(q) * r * 0.62 + shake, 0.3 + v * (1 + soon * 3.4), Math.sin(q) * r * 0.62], [0.4 + soon * 0.6, 0.4 + soon * 0.6, 0.4 + soon * 0.6], '#e8fbff', { m: 'glass', a: (1 - v) * (0.5 + soon * 0.5) }); }
            pen.part(f, 'box', [0, 0.12, 0], [r * 1.5, 0.1, r * 1.5], '#e8fbff', { m: 'neon', a: 0.25 + 0.6 * soon });
          }
          var blow = Math.floor((t + (s.ph || 0)) / s.period); if (x < on && m.st.blow !== blow) { m.st.blow = blow; sound(ctx, 'sm_spout', s.p, 0.6); }
        }
      });

      /* Her heart: two beats, and the second throws you.  Light goes up from it
         to the way out. */
      SM.look('jd_heart', {
        draw: function (pen, m, t, ctx) {
          var s = m.s, x = SM.phase(t, s.period, s.ph), on = SM.p(m, 'on_for'), rise = SM.p(m, 'rise'), k = bloom(ctx), i, f = frame(s.p, PI / 2, 1);
          // lub (just before), DUB (the throw)
          var before = (1 - x) * s.period, lub = before < 0.62 ? squeeze((0.62 - before) / 0.44) * (before > 0.18 ? 1 : before / 0.18) : 0, dub = x * s.period < 0.7 ? 1 - x * s.period / 0.7 : 0, S = 1 + 0.10 * lub + 0.26 * dub, hot = k > 0.02 ? blend(HOT, wash(1, t), k) : HOT;
          var g = child(f, [0, 0.24, -0.5], 0, PI / 4, 0, S);
          pen.part(g, 'box', [0, 0, 0], [3.9, 0.5, 3.9], hot, { m: 'neon' }); pen.part(g, 'box', [-2.9, 0, 0.0], [2.2, 0.5, 3.9], hot, { m: 'neon' }); pen.part(g, 'box', [0, 0, 2.9], [3.9, 0.5, 2.2], hot, { m: 'neon' });
          pen.part(g, 'box', [-4.2, 0, 0], [0.6, 0.5, 2.5], hot, { m: 'neon' }); pen.part(g, 'box', [0, 0, 4.2], [2.5, 0.5, 0.6], hot, { m: 'neon' });
          pen.part(g, 'box', [-2.4, 0.3, -0.6], [1.6, 0.14, 0.8], '#ffd0e8', { m: 'neon' }); pen.part(g, 'box', [-0.2, 0.3, 0.2], [2.4, 0.12, 2.4], PINK, { m: 'neon' });
          for (i = 0; i < 3; i++) pen.part(g, 'box', [-0.6, -0.1 - i * 0.02, 0.6], [6 + i * 2.6, 0.12, 6 + i * 2.6], hot, { m: 'neon', a: (0.2 - i * 0.05) * (0.5 + lub + dub) });
          if (x < on) {
            var u = x / on, h = rise * Math.min(1, u * 6);
            for (i = 0; i < 4; i++) pen.part(f, 'box', [0, h / 2, 0], [s.r * 1.7, h, s.r * 0.7], i % 2 ? PINK : '#ffd0f0', { ry: i * PI / 4 + t, m: 'neon', a: 0.16 * (1 - u * u) });
            for (i = 0; i < 9; i++) { var v = frac(t * 1.4 + i / 9), y = v * rise; if (y > h) continue; for (var j = 0; j < 8; j++) { var a = j * PI / 4 + i; pen.part(f, 'box', [Math.cos(a) * s.r * 1.05, y, Math.sin(a) * s.r * 1.05], [0.4, 0.4, 2.2], WASH[(i + j) % 8], { ry: -a, m: 'neon', a: 0.8 * (1 - v) }); } }
          } else for (i = 0; i < 6; i++) { v = frac(t * 0.35 + i / 6); a = i * 2.4 + t * 0.5; pen.part(f, 'box', [Math.cos(a) * 2.6, 0.6 + v * 6, Math.sin(a) * 2.6], [0.34, 0.34, 0.34], '#ffd0f0', { m: 'neon', a: 1 - v }); }
          // and out along her canals, to the glass, a moment after each
          var out = 6 + x * s.period * 24;
          if (out < 29) for (i = 0; i < 8; i++) { a = i * PI / 4 + PI / 8; for (j = 0; j < 3; j++) { var d = out - j * 1.7; if (d > 5 && !(Math.cos(a) * d < -5 && Math.abs(Math.sin(a) * d) < 6.6)) pen.part(frame(s.p, 0, 1), 'box', [Math.cos(a) * d, 0.16, Math.sin(a) * d], [1.5 - j * 0.3, 0.14, 1.5 - j * 0.3], j ? (k > 0.02 ? wash(i, t) : PINK) : '#ffffff', { ry: -a, m: 'neon', a: 0.95 - j * 0.25 }); } }
          var blow = Math.floor((t + 0.62 + (s.ph || 0)) / s.period); if (m.st.beat !== blow) { m.st.beat = blow; sound(ctx, 'jd_heart', s.p, 0.8); }
        }
      });

      // ------------------------------------------------------------- her ribbon
      SM.look('jd_ribbon', {
        draw: function (pen, m, t, ctx) {
          var s = m.s, h = s.y1 - s.p[1], f = frame([s.p[0] + s.n[0] * 0.1, s.p[1], s.p[2] + s.n[1] * 0.1], Math.atan2(s.n[0], s.n[1]), 1), k = bloom(ctx), n = 11, i, e;
          for (i = 0; i < n; i++) {
            var y = (i + 0.5) * h / n, w = Math.sin(t * 2 - i * 0.8) * 0.1;
            pen.part(f, 'box', [0, y, w * 0.5], [s.w, h / n + 0.02, 0.24], k > 0.02 ? blend(i % 2 ? '#ff8ad8' : '#e06ae8', wash(i, t), k * 0.8) : (i % 2 ? '#ff8ad8' : '#e06ae8'));
            for (e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * (s.w / 2 + 0.3), y + Math.sin(t * 2 - i * 0.8 + e) * 0.3, 0.2 + w], [0.8, h / n * 0.8, 0.6], i % 2 ? GOLD : '#ffd0f0', { m: 'neon', ry: e * 0.4 });
          }
          for (i = 0; i < 8; i++) { var u = SM.mod(i * h / 8 + t * SM.p(m, 'v') * 0.6, h - 1.2) + 0.5; for (e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * s.w * 0.16, u, 0.3], [s.w * 0.4, 0.5, 0.14], '#ffffff', { rz: -e * 0.62, m: 'neon', a: 0.9 }); }
        }
      });

      // -------------------------------------------------------------- the clams
      /* A giant clam lying open across the causeway: five fluted ribs to a
         shell, mother of pearl inside, a mantle round the lip that is blue until
         it means it.  The lid comes over from the hinge.  It is only doing its job. */
      SM.look('jd_clam', {
        draw: function (pen, m, t, ctx) {
          var s = m.s, q = s.spots[0], side = s.side || 1, u = SM.phase(t, s.period, s.ph), up = SM.p(m, 'up'), foot = m.def.head(m, 0, t)[1] / up, i, j, e, W = s.w, D = s.d;
          var soon = u > 0.62 ? (u - 0.62) / 0.38 : 0, f = frame([q[0], s.y, q[1]], side > 0 ? 0 : PI, 1), quiver = soon > 0.3 ? Math.sin(t * 34) * 0.03 * soon : 0, k = bloom(ctx);
          var cross = soon > 0.3 ? 0.5 + 0.5 * Math.sin(t * 22) : 0, out = ['#b48cf0', '#ead8ff'], LIP = [blend(k > 0.02 ? wash(2, t) : '#2f6aff', '#ff3a4a', cross), blend(k > 0.02 ? wash(5, t) : '#3af0e0', '#ff8a5a', cross)], w = W * 0.2;
          // the half you run over: pearl in bands, and its own lip curling up out of the water beyond
          for (i = 0; i < 5; i++) pen.part(f, 'box', [0, 0.12, (2 - i) * (D + 1.4) / 5], [W, 0.1, (D + 1.4) / 5], NACRE[i]);
          for (i = -2; i <= 2; i++) {
            var odd = i % 2 ? 0 : 1, wave = Math.sin(t * 2.2 + i * 1.3) * 0.12;
            pen.part(f, 'box', [i * w, -0.9 + odd * 0.2, -(D / 2 + 2.3)], [w, 1.6, 3.4], out[(i + 2) % 2], { rx: 0.5 });
            pen.part(f, 'box', [i * w, 0.75 + odd * 0.24 + wave, -(D / 2 + 3.5)], [w * 0.92, 0.7, 1.2], LIP[(i + 2) % 2], { m: 'neon', ry: PI / 4 });
            pen.part(f, 'box', [i * w, 1.14 + odd * 0.24 + wave, -(D / 2 + 3.5)], [0.36, 0.14, 0.36], GOLD, { m: 'neon', ry: PI / 4 });
          }
          // the hinge, and the lid on it: each rib a curve of four, its inside a shade further out each time
          for (i = 0; i < 3; i++) pen.part(f, 'box', [0, 0.5 + i * 0.5, D / 2 + 3.1 + i * 0.1], [W * (0.96 - i * 0.2), 1.0, 1.7 - i * 0.3], i % 2 ? '#8a68c8' : '#6a4aa8');
          var lid = child(f, [0, 1.0, D / 2 + 2.8], (0.06 + foot * 1.22) + quiver + 0.015 * Math.sin(t * 1.3), 0, 0), L = D + 3.4, CURVE = [0.1, 1.5, 2.15, 1.75, 0.35];
          for (i = -2; i <= 2; i++) {
            odd = i % 2 ? 0 : 0.42;
            var rib = child(lid, [i * w * 0.94, odd, 0], 0, -i * 0.05, 0);
            for (j = 0; j < 4; j++) {
              var z0 = L * j / 4, z1 = L * (j + 1) / 4, rise = CURVE[j + 1] - CURVE[j], lean = Math.atan2(rise, z1 - z0), long = Math.hypot(rise, z1 - z0) + 0.12, mid = (CURVE[j] + CURVE[j + 1]) / 2, zc = -(z0 + z1) / 2, wide = w * (0.98 + j * 0.05);
              pen.part(rib, 'box', [0, mid, zc], [wide, 0.9, long], j === 2 ? '#d0b0f8' : out[(i + 2) % 2], { rx: lean });
              pen.part(rib, 'box', [0, mid - 0.52, zc], [wide * 0.96, 0.16, long], k > 0.02 ? blend(NACRE[j], wash(i + j, t), k) : NACRE[(j + (odd ? 1 : 0)) % 5], { rx: lean, m: 'neon' });
            }
            wave = Math.sin(t * 2.6 + i * 1.7) * 0.14;
            pen.part(rib, 'box', [0, 0.1, -L - 0.1], [w * 0.98, 0.8, w * 0.98], LIP[(i + 2) % 2], { m: 'neon', ry: PI / 4 }); pen.part(rib, 'box', [0, -0.34 + wave * 0.3, -L - 0.1], [0.4, 0.12, 0.4], GOLD, { m: 'neon', ry: PI / 4 });
            pen.part(rib, 'box', [0, -0.5 + wave, -L * 0.9], [w * 0.8, 0.34, 1.5], LIP[(i + 3) % 2], { m: 'neon' });
            for (e = -1; e <= 1; e += 2) pen.part(rib, 'box', [e * w * 0.22, -0.72 + wave, -L * 0.9 + e * 0.3], [0.26, 0.1, 0.26], GOLD, { m: 'neon' });
          }
          // what it makes of you
          for (e = -1; e <= 1; e += 2) { pen.part(lid, 'box', [e * W * 0.24, 3.1, -D * 0.74], [1.6, 1.5, 1.4], '#ffffff'); pen.part(lid, 'box', [e * W * 0.24, 3.1, -D * 0.74 - 0.74], [0.8, soon > 0.3 ? 0.9 : 0.4, 0.1], INK); pen.part(lid, 'box', [e * W * 0.24, 3.9, -D * 0.74 - 0.1], [1.8, 0.3, 1.7], '#8a68c8', { rz: e * (soon > 0.3 ? -0.4 : 0.1) }); }
          // the pearl, in the crook of it; it is what the works are for
          if (foot > 0.12) { var g = child(f, [0, 1.9, D / 2 + 1.5], 0, 0, 0); pen.part(g, 'sph', [0, 0, 0], [2.3, 2.3, 2.3], PEARL, { m: 'metal' }); for (i = 0; i < 2; i++) pen.part(g, 'sph', [0, 0, 0], [3.4 + i * 1.6, 3.4 + i * 1.6, 3.4 + i * 1.6], '#ffd8f4', { m: 'neon', a: 0.15 - i * 0.07 + 0.04 * Math.sin(t * 3) }); }
          // where it will shut
          if (soon) pen.part(f, 'box', [0, 0.3, 0], [W * (0.3 + 0.7 * soon), 0.05, D * (0.3 + 0.7 * soon)], '#ff3a4a', { m: 'neon', a: 0.3 + 0.35 * soon * (0.5 + 0.5 * Math.sin(t * 22)) });
          if (u < 0.22) for (i = 0; i < 10; i++) { var v = u / 0.22; pen.part(f, 'sph', [(hash(i) - 0.5) * W * 1.3, 0.6 + v * 6 * hash(i * 3), (hash(i * 5) - 0.5) * D * 1.5], [0.8 * (1 - v) + 0.1, 0.8 * (1 - v) + 0.1, 0.8 * (1 - v) + 0.1], '#e8fbff', { m: 'glass', a: 0.8 * (1 - v) }); }
          var cy = Math.floor((t + (s.ph || 0)) / s.period); if (m.st.shut !== cy) { m.st.shut = cy; if (u < 0.2) sound(ctx, 'jd_clam', [q[0], s.y, q[1]], 0.8); }
        },
        heard: function (m, e, msg, ctx) {
          if (e !== 'stamped') return; sound(ctx, 'jd_gulp', spot(ctx, msg, [m.s.spots[0][0], m.s.y, m.s.spots[0][1]]), 0.9);
          if (msg.me && ctx && ctx.toast) ctx.toast('The clam did not care for you. Back to your checkpoint', 'bad'); return true;
        }
      });

      // ----------------------------------------------------------- the xylophone
      /* The octopus' two playing arms are drawn with the rest of it; here is
         where they will land next. */
      SM.look('jd_slap', {
        draw: function (pen, m, t, ctx) {
          var s = m.s;
          for (var j = 0; j < m.heads; j++) {
            var h = m.def.head(m, j, t), x = h[4], q = s.spots[h[3]];
            if (x > 0.4) { var k = (x - 0.4) / 0.6; pen.part(frame([q[0], s.y, q[1]], 0, 1), 'box', [0, 0.10, 0], [s.w * (1.35 - 0.35 * k), 0.08, s.d * (1.2 - 0.2 * k)], '#2a1444', { a: 0.2 + 0.4 * k }); if (x > 0.6) pen.part(frame([q[0], s.y, q[1]], 0, 1), 'box', [0, 0.16, 0], [s.w, 0.06, s.d * 0.94], '#ffffff', { m: 'neon', a: 0.25 + 0.35 * Math.sin(t * 26) }); }
            if ((m.st.down = m.st.down || {})[j] !== h[5]) { m.st.down[j] = h[5]; if (x < 0.2) sound(ctx, 'jd_bar' + h[3], [h[0], s.y, h[2]], 0.9); }
          }
        },
        heard: function (m, e, msg, ctx) { if (e === 'stamped') { sound(ctx, 'jd_slap', spot(ctx, msg, [m.s.spots[0][0], m.s.y, m.s.spots[0][1]]), 1); if (msg.me && ctx && ctx.toast) ctx.toast('Right on the beat', ''); } return true; }
      });

      // ============================================== the two that are its own
      // (the same sums as Dive and Fronds in app/game/worlds/area_rules/sky_sprint/
      // jellydrift.py: keep the two in step)
      SM.register('jd_dive', {
        clock: 'beat',
        sting: function (m, i, t) {
          var q = m.s.stings[i], a = TAU * SM.phase(t, q[6], q[7]);
          return [q[0] + q[4] * Math.sin(a), q[1] + 0.8 * Math.sin(2 * a), q[2] + q[5] * Math.sin(a)];
        },
        touch: function (m, body, t, dt) {
          var s = m.s, mem = SM.of(body, m), pos = body.pos, fx = {}, any = false, i, q;
          if (!body.airborne) { mem.was = null; return null; }
          var mid = pos[1] + SM.MIDDLE, was = mem.was;
          mem.was = mid;
          if (was === undefined || was === null) {
            mem.dart = mem.cool = 0;
            if (pos[1] > s.y0 + 12) { fx.e = 'dive'; any = true; }
          } else {
            for (i = 0; i < s.rings.length; i++) {
              q = s.rings[i];
              if (was > q[1] && q[1] >= mid && Math.hypot(pos[0] - q[0], pos[2] - q[2]) < q[3]) { mem.dart = s.dash; fx.e = 'ring'; fx.n = i; any = true; }
            }
          }
          mem.dart = Math.max(0, mem.dart - dt);
          mem.cool = Math.max(0, mem.cool - dt);
          if (mem.cool <= 0) {
            for (i = 0; i < s.stings.length; i++) {
              q = s.stings[i];
              var at = this.sting(m, i, t), dx = pos[0] - at[0], dz = pos[2] - at[2], d = Math.hypot(dx, dz);
              if (d < q[3] + BODY && Math.abs(mid - at[1]) < q[3] + 2) {
                d = d || 1; mem.cool = 1.2; mem.dart = 0;
                return { fling: [dx / d * 15, 11, dz / d * 15, 0.4], legs: 0.3, g: 0.6, e: 'sting', n: i };
              }
            }
          }
          var v = SM.p(m, 'v');
          if (mem.dart > 0) { fx.vy = -v * s.dart; fx.g = 0; any = true; }
          else if (body.vy < -v) { fx.vy = -v; fx.g = 0; any = true; }
          return any ? fx : null;
        },
        draw: function (pen, m, t, ctx) {
          var s = m.s, k = bloom(ctx), i, j, a, x0 = s.rect[0], x1 = s.rect[1], z0 = s.rect[2], z1 = s.rect[3], y1 = s.y1 - 8;
          var e = pen.eye || [x0, y1, z0], off = Math.hypot(e[0] - (x0 + x1) / 2, e[2] - (z0 + z1) / 2);
          if (off > 190) return;
          // the rings: bubbles of light, each turning, the next one down brighter
          for (i = 0; i < s.rings.length; i++) {
            var q = s.rings[i], hit = m.st.hit && m.st.hit[i] ? t - m.st.hit[i] : 9, w = q[3] * (1 + 0.05 * Math.sin(t * 2.4 + i) + (hit < 0.6 ? hit * 1.4 : 0)), f = frame([q[0], q[1], q[2]], t * (i % 2 ? 0.7 : -0.7) + i, 1), col = k > 0.02 ? wash(i, t) : [CYAN, MINT, GOLD, '#ffb0e0'][i % 4], al = hit < 0.6 ? 1 - hit / 0.6 : 0.92;
            for (j = 0; j < 12; j++) { a = j * TAU / 12; pen.part(f, 'box', [Math.cos(a) * w, 0.22 * Math.sin(t * 5 + j), Math.sin(a) * w], [0.62, 0.62, TAU * w / 12 * 0.9], j % 3 ? col : '#ffffff', { ry: -a, m: 'neon', a: al }); }
            for (j = 0; j < 4; j++) { a = j * PI / 2 + PI / 4; pen.part(f, 'box', [Math.cos(a) * w * 1.22, 0, Math.sin(a) * w * 1.22], [1.0, 0.3, 1.0], '#ffffff', { ry: PI / 4 - a, m: 'neon', a: al * 0.7 }); }
            // which way it is to the next
            if (i + 1 < s.rings.length) { var nx = s.rings[i + 1], u = frac(t * 0.8 + i * 0.3), p = [mixn(q[0], nx[0], u), mixn(q[1], nx[1], u), mixn(q[2], nx[2], u)]; pen.part(frame(p, t * 3, 1), 'box', [0, 0, 0], [0.4, 1.2, 0.4], col, { m: 'neon', a: Math.sin(u * PI) }); }
          }
          // the small red ones
          for (i = 0; i < s.stings.length; i++) {
            var at = this.sting(m, i, t), r = s.stings[i][3], cross = m.st.stung && m.st.stung[i] ? t - m.st.stung[i] : 9;
            jelly(pen, frame([at[0], at[1] - 0.2, at[2]], t * 0.4 + i, 1), { r: r * 1.25 * (cross < 0.5 ? 1.3 : 1), h: r * 1.2, t: t * 1.6, sq: squeeze(t * 0.8 + i * 0.4), pal: { c: '#ff3a4a', c2: '#ff7a3a', core: '#fff0a0', rim: '#ff5a6a' }, seed: i, q: off < 60 ? 1 : 0, a: 0.5, len: 3.4, tent: 6 });
            pen.part(frame(at, 0, 1), 'sph', [0, 0, 0], [r * 4, r * 3.6, r * 4], '#ff3a4a', { m: 'neon', a: 0.13 + 0.06 * Math.sin(t * 6) });
          }
          // the water of it: threads of light going up past you
          for (i = 0; i < (off < 60 ? 40 : 0); i++) { var h = hash(i * 1.7), v = frac(t * (0.10 + h * 0.10) + hash(i * 3.1)); a = hash(i * 5.3) * TAU; pen.part(frame([(x0 + x1) / 2 + Math.cos(a) * 10.4, s.y0 + 2 + v * (y1 - s.y0), (z0 + z1) / 2 + Math.sin(a) * 11.4], 0, 1), 'box', [0, 0, 0], [0.14, 3.4 + h * 4, 0.14], i % 3 ? '#8ad8ff' : '#ffffff', { m: 'neon', a: 0.4 * Math.sin(v * PI) }); }
          for (i = 0; i < 3; i++) pen.part(frame([(x0 + x1) / 2, y1 - i * 0.7, (z0 + z1) / 2], 0, 1), 'box', [Math.sin(t + i) * 0.4, Math.sin(t * 1.3 + i * 2) * 0.24, 0], [x1 - x0 - 0.4, 0.1, z1 - z0 - 0.4], ['#8af0ff', '#6ad0ff', '#ffffff'][i], { m: 'glass', a: 0.13 });
        },
        heard: function (m, e, msg, ctx) {
          var now = msg.t === undefined ? Rigs.clock() : msg.t, at = spot(ctx, msg, m.s.rings[0]);
          if (e === 'ring') { (m.st.hit = m.st.hit || {})[msg.n || 0] = now; sound(ctx, 'jd_ring' + Math.min(7, msg.n || 0), at, msg.me ? 0.9 : 0.3); }
          else if (e === 'sting') { (m.st.stung = m.st.stung || {})[msg.n || 0] = now; sound(ctx, 'jd_sting', at, msg.me ? 0.95 : 0.4); }
          else if (e === 'dive') sound(ctx, 'jd_plunge', at, msg.me ? 0.9 : 0.4);
          else if (e === 'clean' && msg.me) { if (ctx && ctx.toast) ctx.toast('A clean dive: every ring!', 'good'); sound(ctx, 'jd_clean', at, 1); }
        }
      });

      SM.register('jd_fronds', {
        clock: 'hammer',
        turn: function (m, t) { var s = m.s; return (s.ph || 0) + s.w * t + s.sway * Math.sin(TAU * t / s.every); },
        lead: function (m, pos, t) {
          var s = m.s, dx = pos[0] - s.p[0], dz = pos[2] - s.p[2], d = Math.hypot(dx, dz), step = TAU / s.n, gap = SM.mod((Math.atan2(dz, dx) - this.turn(m, t)) * (s.w < 0 ? -1 : 1), step);
          return [((step - gap) * d < 1.4 ? gap - step : gap) * d, d];
        },
        touch: function (m, body, t) {
          var s = m.s, pos = body.pos, mem = SM.of(body, m), q = this.lead(m, pos, t), lead = q[0], d = q[1], low = pos[1] - s.p[1], half = s.th / 2 + BODY;
          if (!(s.r0 < d && d < s.r + 0.6 && -0.8 < low && -half * 0.6 < lead && lead < half)) { mem.by = false; return null; }
          var fresh = !mem.by; mem.by = true;
          if (low > s.h + s.th / 2 - 0.2) return null;                     // (the server counts the hops)
          var way = s.w < 0 ? -1 : 1, ux = (pos[0] - s.p[0]) / d, uz = (pos[2] - s.p[2]) / d, push = (Math.abs(s.w) * d + 5) * way, fx = { push: [ux * 2 - uz * push, uz * 2 + ux * push] };
          if (fresh) fx.e = 'shove';
          return fx;
        },
        draw: function (pen, m, t, ctx) {
          var s = m.s, f = frame(s.p, 0, 1), k = bloom(ctx), cols = s.hue ? ['#d88aff', '#a85aff', '#ffc0f4'] : ['#ff9a5a', '#ff5a7a', '#fff0a0'], i, j, n = pen.away(s.p) < 170 ? 11 : 5, way = s.w < 0 ? -1 : 1;
          for (i = 0; i < s.n; i++) {
            var a = this.turn(m, t) + i * TAU / s.n, prev = null;
            for (j = 0; j <= n; j++) {
              var u = j / n, d = mixn(1.8, s.r, u), bend = a - way * u * u * 0.05, y = mixn(3.2, s.h, Math.min(1, u * 3.2)) + Math.sin(t * 4 - u * 7 + i) * 0.16 * u, p = point(f, [Math.cos(bend) * d, y, Math.sin(bend) * d]);
              if (prev) pen.rod(prev, p, s.th * (1.25 - 0.6 * u), k > 0.02 ? blend(cols[j % 2], wash(i + j, t), k * 0.7) : cols[j % 2], null, 'box');
              prev = p;
            }
            pen.part(frame(prev, -a, 1), 'box', [0, 0, 0], [1.5, 1.5, 1.5], cols[2], { m: 'neon' }); pen.part(frame(prev, -a, 1), 'box', [0, 0, 0], [2.6, 2.6, 2.6], cols[2], { m: 'neon', a: 0.16 });
            // the shadow it pushes along in front of it
            var mid = (s.r0 + s.r) / 2; pen.part(frame(point(f, [Math.cos(a + way * 0.10) * mid, 0.09, Math.sin(a + way * 0.10) * mid]), -a, 1), 'box', [0, 0, 0], [s.r - s.r0, 0.05, s.th * 1.7], '#3a1a5a', { a: 0.34 });
          }
        },
        heard: function (m, e, msg, ctx) { if (e === 'shove') sound(ctx, 'jd_shove', spot(ctx, msg, m.s.p), msg.me ? 0.9 : 0.4); }
      });
    }
  }

  // ================================================================= sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    // everything here is in one key (a pentatonic on D), so that a race down
    // the bells, or a dive through the rings, comes out as a tune
    var NOTE = [293.7, 329.6, 370.0, 440.0, 493.9, 587.3, 659.3, 740.0];
    // the moons, one after another up the scale: a wet pluck and its echo
    [0, 2, 4, 5, 7].forEach(function (n, i) {
      GA.register('jd_moon' + i, function (vol) {
        var f = NOTE[n] * 2;
        this.tone({ type: 'sine', freq: f * 0.5, freqEnd: f, dur: 0.12, gain: 0.13 * vol }); this.tone({ type: 'triangle', freq: f, dur: 0.42, gain: 0.10 * vol });
        this.noise({ filter: 'bandpass', freq: 700, freqEnd: 2400, dur: 0.3, gain: 0.08 * vol });
        this.later(170, function () { this.tone({ type: 'sine', freq: f * 1.5, dur: 0.3, gain: 0.05 * vol }); }); this.later(340, function () { this.tone({ type: 'sine', freq: f * 2, dur: 0.26, gain: 0.025 * vol }); });
      });
    });
    GA.register('jd_golden', function (vol) {
      [0, 2, 4, 7].forEach(function (n, i) { this.later(i * 70, function () { this.tone({ type: 'triangle', freq: NOTE[n] * 2, dur: 0.4, gain: 0.09 * vol }); this.tone({ type: 'sine', freq: NOTE[n] * 4, dur: 0.3, gain: 0.04 * vol }); }); }, this);
    });
    // the bells: struck low, each its own note, with a boing on the end of it
    [0, 1, 2, 3, 4].forEach(function (n) {
      GA.register('jd_bell' + n, function (vol) {
        var f = NOTE[[0, 2, 3, 4, 5][n]];
        this.tone({ type: 'sine', freq: f * 0.5, dur: 0.7, gain: 0.17 * vol }); this.tone({ type: 'sine', freq: f, dur: 0.9, gain: 0.12 * vol }); this.tone({ type: 'sine', freq: f * 2.76, dur: 0.5, gain: 0.035 * vol }); this.tone({ type: 'sine', freq: f * 5.4, dur: 0.22, gain: 0.02 * vol });
        this.tone({ type: 'triangle', freq: 130, freqEnd: 420, dur: 0.22, gain: 0.09 * vol });
      });
    });
    // the bars of the xylophone
    NOTE.forEach(function (f, i) {
      GA.register('jd_bar' + i, function (vol) { this.tone({ type: 'triangle', freq: f * 2, dur: 0.24, gain: 0.13 * vol }); this.tone({ type: 'sine', freq: f * 6, dur: 0.08, gain: 0.05 * vol }); this.noise({ filter: 'bandpass', freq: 900, dur: 0.04, gain: 0.16 * vol }); });
      // the rings of the Trench, down the scale instead of up
      GA.register('jd_ring' + i, function (vol) { var g = NOTE[7 - i] * 2; this.tone({ type: 'sine', freq: g, freqEnd: g * 1.02, dur: 0.34, gain: 0.10 * vol }); this.tone({ type: 'sine', freq: g * 2, dur: 0.18, gain: 0.05 * vol }); this.noise({ filter: 'bandpass', freq: 500, freqEnd: 1500, dur: 0.22, gain: 0.10 * vol }); });
    });
    GA.register('jd_clean', function (vol) { [7, 5, 4, 2, 0, 4, 7].forEach(function (n, i) { this.later(i * 75, function () { this.tone({ type: 'triangle', freq: NOTE[n] * 2, dur: 0.3, gain: 0.09 * vol }); }); }, this); });
    GA.register('jd_stream', function (vol) {
      this.noise({ filter: 'bandpass', freq: 320, freqEnd: 1300, dur: 1.3, gain: 0.16 * vol });
      for (var i = 0; i < 7; i++) this.later(i * 130, function () { var f = 420 + Math.random() * 700; this.tone({ type: 'sine', freq: f, freqEnd: f * 1.7, dur: 0.07, gain: 0.05 * vol }); });
    });
    GA.register('jd_plunge', function (vol) { this.noise({ filter: 'lowpass', freq: 1800, freqEnd: 240, dur: 0.9, gain: 0.30 * vol }); this.tone({ type: 'sine', freq: 260, freqEnd: 70, dur: 0.8, gain: 0.12 * vol }); });
    GA.register('jd_sting', function (vol) { this.tone({ type: 'sawtooth', freq: 1500, freqEnd: 240, dur: 0.16, gain: 0.07 * vol }); this.noise({ filter: 'highpass', freq: 3200, dur: 0.12, gain: 0.16 * vol }); this.later(90, function () { this.tone({ type: 'sawtooth', freq: 1100, freqEnd: 200, dur: 0.14, gain: 0.05 * vol }); }); });
    GA.register('jd_shove', function (vol) { this.noise({ filter: 'lowpass', freq: 640, freqEnd: 240, dur: 0.3, gain: 0.26 * vol }); this.tone({ type: 'sine', freq: 180, freqEnd: 260, dur: 0.24, gain: 0.08 * vol }); });
    GA.register('jd_clam', function (vol) { this.tone({ type: 'sine', freq: 130, freqEnd: 46, dur: 0.24, gain: 0.32 * vol }); this.noise({ filter: 'bandpass', freq: 1300, freqEnd: 500, dur: 0.07, gain: 0.34 * vol }); this.later(110, function () { this.noise({ filter: 'lowpass', freq: 500, dur: 0.18, gain: 0.12 * vol }); }); });
    GA.register('jd_gulp', function (vol) { this.tone({ type: 'sine', freq: 340, freqEnd: 90, dur: 0.18, gain: 0.22 * vol }); this.later(190, function () { this.tone({ type: 'sine', freq: 120, freqEnd: 320, dur: 0.16, gain: 0.20 * vol }); }); });
    GA.register('jd_slap', function (vol) { this.noise({ filter: 'bandpass', freq: 1100, freqEnd: 300, dur: 0.16, gain: 0.42 * vol }); this.tone({ type: 'sine', freq: 200, freqEnd: 70, dur: 0.2, gain: 0.2 * vol }); });
    // lub ... DUB
    GA.register('jd_heart', function (vol) { this.tone({ type: 'sine', freq: 78, freqEnd: 44, dur: 0.24, gain: 0.34 * vol }); this.later(560, function () { this.tone({ type: 'sine', freq: 96, freqEnd: 40, dur: 0.34, gain: 0.44 * vol }); this.noise({ filter: 'lowpass', freq: 300, dur: 0.2, gain: 0.14 * vol }); }); });
    // the bloom: a great breath in, and every bell there is
    GA.register('ss_twist_bloom', function (vol) {
      this.noise({ filter: 'bandpass', freq: 240, freqEnd: 3000, dur: 1.1, gain: 0.24 * vol });
      [0, 2, 3, 4, 5, 7].forEach(function (n, i) { this.later(500 + i * 90, function () { this.tone({ type: 'sine', freq: NOTE[n], dur: 1.6, gain: 0.08 * vol }); this.tone({ type: 'triangle', freq: NOTE[n] * 2, dur: 1.0, gain: 0.05 * vol }); this.tone({ type: 'sine', freq: NOTE[n] * 4, dur: 0.5, gain: 0.02 * vol }); }); }, this);
    });
  }

  // ==== arrival and picture ====
  // (plain for now: a moon over the water that turns out to have tentacles)
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH;
    var titleText = (global.SkySprintScenes || {}).titleText;
    Intro.register('ss_jellydrift', {
      name: 'Jellyfish Drift',
      tagline: 'Leap from moon to moon, dive the Trench, and climb the great one to her crown.',
      accent: '#9af8ff',
      cues: [[0.3, 'jd_stream', 0.5], [2.4, 'jd_moon2', 0.8], [4.6, 'jd_golden', 0.6]],
      tagY: 812, tagAt: 3.4,
      setup: function (r) {
        var d = { small: [] };
        for (var i = 0; i < 26; i++) d.small.push([K.between(r, 0, VW), K.between(r, 0, 1), K.between(r, 10, 34), Math.floor(r() * 5)]);
        return d;
      },
      draw: function (ctx, t, d) {
        var g = ctx.createLinearGradient(0, 0, 0, VH), sea = VH * 0.68, i;
        g.addColorStop(0, '#25145e'); g.addColorStop(0.68, '#22a4b4'); g.addColorStop(0.681, '#135c84'); g.addColorStop(1, '#0b2f58');
        ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
        var moon = function (x, y, r, colour, hem) {
          ctx.strokeStyle = hem; ctx.lineWidth = Math.max(2, r * 0.07);
          for (var k = -3; k <= 3; k++) { ctx.beginPath(); ctx.moveTo(x + k * r * 0.27, y); ctx.quadraticCurveTo(x + k * r * 0.27 + Math.sin(t * 2 + k) * r * 0.5, y + r * 1.5, x + k * r * 0.24, y + r * 2.6); ctx.stroke(); }
          ctx.fillStyle = colour; ctx.beginPath(); ctx.arc(x, y, r, PI, 0); ctx.lineTo(x + r, y + r * 0.2); ctx.lineTo(x - r, y + r * 0.2); ctx.fill();
        };
        ctx.save(); ctx.beginPath(); ctx.rect(0, 0, VW, sea); ctx.clip();
        d.small.forEach(function (q) { var u = clamp((t - 1.6 - q[1] * 3) / 5, 0, 1); if (u > 0) moon(q[0], sea + 60 - u * (sea + 260), q[2], JELLIES[q[3]].c, JELLIES[q[3]].rim); });
        moon(VW / 2, sea + 130 - sm(t / 5) * 430, 118, '#f6f0ff', '#dcd0ff');
        ctx.restore();
        ctx.fillStyle = 'rgba(246,240,255,0.5)';
        for (i = 0; i < 14; i++) { var w = (40 + i * 16) * (0.6 + 0.4 * Math.sin(t * 3 + i * 2)); ctx.fillRect(VW / 2 - w, sea + 12 + i * 18, w * 2, 5); }
      },
      title: function (ctx, t, d, run) {
        ctx.save(); ctx.globalAlpha = run.alpha * sm((t - 1.8) / 0.9);
        if (titleText) titleText(ctx, (run.info.name || 'Jellyfish Drift').toUpperCase(), VW / 2, 700, 1300, 120, '#f6f0ff', '#25145e', 14);
        ctx.restore();
      }
    });
  }

  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('ss_jellydrift', {
      sky: { top: '#1c0f52', horizon: '#1f9fb0', sun: [-0.45, 0.45, 0.62], clouds: 0.1, tint: '#b8a8ff' },
      camera: [[26, 16, 40], [0, 9, 0], 50],
      build: function (parts, k) {
        k.box([0, -1, 10], [22, 2, 16], '#f2dcea', { st: 1 }); k.box([0, -4, 10], [16, 4, 11], '#6a50bc');
        for (var i = 0; i < 5; i++) for (var q = 0; q < 4; q++) k.box([0, 15 + i * 2.6, -8], [24 - i * i * 1.2, 2.6, (24 - i * i * 1.2) * 0.42], i ? '#b06aff' : '#6af0ff', { r: [0, q * PI / 4, 0], a: 0.5, m: 'glass' });
        for (i = 0; i < 9; i++) k.box([Math.cos(i * 0.7) * 9, 6, -8 + Math.sin(i * 0.7) * 9], [0.5, 16, 0.5], i % 2 ? '#6af0ff' : '#ff6ac8', { m: 'neon' });
        k.player(-3, 12, 0.6, { y: 0, anim: 'run', time: 0.3 }); k.player(4, 9, 2.8, { y: 5, anim: 'jump', time: 0.5 });
      }
    });
  }
})(window);
