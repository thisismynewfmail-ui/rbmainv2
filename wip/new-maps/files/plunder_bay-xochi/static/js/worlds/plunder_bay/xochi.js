/* Plunder Bay -- Xochi Gardens (app/game/maps/events/plunder_bay/xochi.py):
   its painted surfaces, its moving life, the drift as the browser has it, its
   sounds, its arrival scene and its picture.

   Where the five gardens are is known to everything here through ``PBDrift``
   ({gardens: [{x, z, v, ...}], st: 'moored' / 'warned' / 'loose' / 'mooring',
   t0}): the twist below keeps it in step with the server, and what lives on
   a garden -- its butterflies, its bees, its ribbons -- rides along with it.

     xo_picado      cut paper on a line, fluttering
     xo_banner      a woven banner on its pole
     xo_fall, xo_spout, xo_channel, xo_drips   water falling, spouting, running
     xo_wheel       the great waterwheels, pot after pot
     xo_gills       the gates' axolotls: gills waving, a blink now and then
     xo_feathers    the plumes on the altar's canopy
     xo_boats       painted boats poled round the canals, waiting for a garden
                    to go by, the poler ducking under every bridge
     xo_axolotls    axolotls in the canals, up for a gulp of air
     xo_oldone, xo_dreams   the Old One asleep, its dreams going up in bubbles
     xo_garden      what lives on a garden, and the ropes it is moored by
     xo_butterflies, xo_hummers, xo_bees, xo_frogs, xo_heron, xo_ducks,
     xo_dog, xo_cat, xo_crow, xo_egrets   the animals
     xo_dancers, xo_marimba, xo_band, xo_ballgame, xo_kites   feast and play
     xo_weaver, xo_knapper, xo_grinder, xo_potter, xo_kiln, xo_painter,
     xo_carver, xo_cutter, xo_garlander, xo_seller, xo_griddle   the trades
     xo_mirror, xo_yearwheel, xo_conch, xo_gnome, xo_scarecrow   and the rest
     xo_petals, xo_glitter, xo_plume, xo_sunbeam, xo_vines, xo_moss,
     xo_swing, xo_steam, xo_pinata   the air */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }

  var MARI = '#ff9a14', SUN = '#ffc928', MAG = '#e32a82', PINK = '#ff74b0', TURQ = '#17bfae', TURQD = '#0f8f8c',
      CORAL = '#f2603c', LIME = '#ffebc2', VIOLET = '#8a3fd6', INK = '#2a1626', LEAF = '#2f8f34', GOLD = '#f0bd2c', SANDSTONE = '#efcf96',
      AXO = '#ffb0cb', AXOD = '#f27aa6', AXOI = '#e24c86', GILL = '#f0357c', GLOW = '#2ff3e2';
  var PAPER = [MAG, SUN, TURQ, '#ff5a2a', VIOLET, '#3ac85a', PINK, '#2a8ae8'];

  // ============================================================ painters
  /* Everything painted on the island: flower beds seen from above, tiles,
     friezes, murals, cloth, paper.  A cell is 128 across; a pattern that is
     laid in rows is drawn to meet itself at the edges. */
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter, S = 128;
    var fill = function (c, col, x, y, w, h) { c.fillStyle = col; c.fillRect(x, y, w, h); };
    var disc = function (c, col, x, y, r) { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
    var oval = function (c, col, x, y, a, b2, t) { c.fillStyle = col; c.beginPath(); c.ellipse(x, y, a, b2, t || 0, 0, TAU); c.fill(); };
    var poly = function (c, col, pts) {
      c.fillStyle = col; c.beginPath();
      pts.forEach(function (p, i) { if (i) c.lineTo(p[0], p[1]); else c.moveTo(p[0], p[1]); });
      c.closePath(); c.fill();
    };
    var line = function (c, col, w, pts) {
      c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath();
      pts.forEach(function (p, i) { if (i) c.lineTo(p[0], p[1]); else c.moveTo(p[0], p[1]); });
      c.stroke();
    };
    /* A flower seen from above: rings of petals, each ring turned a little. */
    var bloom = function (c, x, y, r, cols, n, eye, turn) {
      for (var ring = 0; ring < cols.length; ring++) {
        var rr = r * (1 - ring / (cols.length + 0.4)), m = Math.max(5, n - ring * 2);
        c.fillStyle = cols[ring];
        for (var k = 0; k < m; k++) {
          var a = k * TAU / m + ring * 0.35 + (turn || 0);
          c.beginPath(); c.ellipse(x + Math.cos(a) * rr * 0.62, y + Math.sin(a) * rr * 0.62, rr * 0.42, rr * 0.3, a, 0, TAU); c.fill();
        }
      }
      if (eye) disc(c, eye, x, y, r * 0.2);
    };
    /* The same drawn again over every edge it crosses, so beds join up. */
    var wrapAt = function (x, y, r, fn) {
      for (var dx = -S; dx <= S; dx += S) for (var dy = -S; dy <= S; dy += S) {
        if (x + dx + r > 0 && x + dx - r < S && y + dy + r > 0 && y + dy - r < S) fn(x + dx, y + dy);
      }
    };
    var leaves = function (c, seed, n, cols) {
      for (var i = 0; i < n; i++) (function (k) {
        wrapAt(hash(k * 3.1 + seed) * S, hash(k * 7.3 + seed) * S, 12, function (x, y) {
          oval(c, cols[k % cols.length], x, y, 10, 4, hash(k) * TAU);
        });
      })(i);
    };
    var bedOf = function (name, ground, green, spots, draw) {
      paint(name, function (c) {
        fill(c, ground, 0, 0, S, S);
        leaves(c, name.length, 34, green);
        spots.forEach(function (p, i) { wrapAt(p[0], p[1], p[2] * 1.2, function (x, y) { draw(c, x, y, p[2], i); }); });
      });
    };
    bedOf('xo_marigold', '#4d8a22', ['#3f7a1e', '#5f9c2a', '#2f6a1a'],
      [[20, 22, 21], [62, 16, 19], [104, 26, 21], [40, 58, 22], [84, 62, 23], [124, 72, 19], [14, 92, 21], [58, 98, 22], [100, 104, 22]],
      function (c, x, y, r, i) {
        bloom(c, x, y, r, i % 2 ? ['#e86a08', '#ff8a10', '#ffa524', '#ffc244'] : ['#f08a0a', '#ffa81e', '#ffc83c', '#ffdf6a'], 13, null, i);
      });
    bedOf('xo_dahlia', '#3f7f2a', ['#2f6f24', '#4f9434'],
      [[26, 26, 26], [88, 20, 24], [58, 66, 28], [116, 74, 24], [20, 100, 24], [84, 112, 25]],
      function (c, x, y, r, i) {
        var set = [['#b5207a', '#e83f9c', '#ff7fc0', '#ffc0e0'], ['#f0e0f0', '#ffffff', '#ffd6ea', '#ff9cc8'], ['#7a2ab8', '#a04ae0', '#c884ff', '#ecc8ff']][i % 3];
        bloom(c, x, y, r, set, 16, SUN, i * 0.7);
      });
    bedOf('xo_coxcomb', '#6a1f3a', ['#3f7f2a', '#5a9a34'],
      [[24, 20, 22], [76, 26, 24], [122, 46, 20], [44, 66, 24], [98, 82, 23], [20, 106, 22], [66, 114, 21]],
      function (c, x, y, r, i) {
        // a cockscomb's crest: velvet folds
        for (var k = 0; k < 7; k++) {
          var a = k * 0.9 + i;
          oval(c, ['#a50f50', '#d61a6c', '#f03a8c'][k % 3], x + Math.cos(a) * r * 0.42, y + Math.sin(a) * r * 0.34, r * 0.5, r * 0.3, a);
        }
        c.strokeStyle = '#ff86b8'; c.lineWidth = 2.4; c.beginPath();
        for (var q = 0; q <= 14; q++) { var u = q / 14; c.lineTo(x - r * 0.8 + u * r * 1.6, y + Math.sin(u * 16 + i) * r * 0.24); }
        c.stroke();
      });
    bedOf('xo_chilli', '#3a7a24', ['#2f6a1f', '#4f9a30', '#64ae3c'],
      [[20, 22, 12], [52, 14, 12], [88, 28, 12], [116, 12, 11], [34, 52, 12], [72, 58, 12], [110, 60, 12], [16, 84, 12], [54, 92, 12], [92, 94, 12], [122, 104, 11], [34, 118, 12], [74, 122, 11]],
      function (c, x, y, r, i) {
        var a = hash(i * 5) * TAU;
        c.save(); c.translate(x, y); c.rotate(a);
        c.fillStyle = ['#e5281c', '#ff4a24', '#c81a12', '#ffb020'][i % 4];
        c.beginPath(); c.moveTo(-r, -4); c.quadraticCurveTo(r * 0.6, -7, r * 1.3, 4); c.quadraticCurveTo(r * 0.3, 5, -r, 4); c.fill();
        fill(c, '#7ac83c', -r - 5, -2, 6, 4);
        c.restore();
      });
    bedOf('xo_maize', '#7a4a26', ['#4c9a2c', '#74b832', '#3a7f22', '#8fce3e'],
      [[32, 32, 26], [96, 32, 26], [32, 96, 26], [96, 96, 26]],
      function (c, x, y, r, i) {
        for (var k = 0; k < 7; k++) {
          var a = k * TAU / 7 + i;
          oval(c, ['#5aa82e', '#83c63c', '#3f8a26'][k % 3], x + Math.cos(a) * r * 0.55, y + Math.sin(a) * r * 0.55, r * 0.62, r * 0.14, a);
        }
        disc(c, '#ffd84a', x, y, 6); disc(c, '#fff0a0', x - 1, y - 1, 3);
      });
    bedOf('xo_mixed', '#3f8a2c', ['#2f7a24', '#57a03a', '#72b84a'],
      [[18, 20, 15], [54, 14, 13], [92, 24, 16], [122, 52, 13], [36, 50, 16], [74, 58, 15], [14, 82, 14], [52, 90, 16], [96, 92, 16], [28, 118, 14], [72, 122, 14]],
      function (c, x, y, r, i) {
        var sets = [[MAG, PINK, '#ffd0e4'], ['#f08a0a', SUN, '#ffe88a'], [VIOLET, '#b478f0', '#e8d0ff'], ['#e8f0ff', '#ffffff', '#ffe88a'], ['#d83a1a', '#ff6a3a', '#ffb08a']];
        bloom(c, x, y, r, sets[i % sets.length], 9, i % 3 ? SUN : INK, i);
      });

    // petals scattered on a floor
    paint('xo_petals', function (c) {
      fill(c, '#e87a10', 0, 0, S, S);
      for (var i = 0; i < 90; i++) (function (k) {
        wrapAt(hash(k * 2.3) * S, hash(k * 5.9) * S, 10, function (x, y) {
          oval(c, ['#ffb020', '#ff8a14', '#ffd050', '#f06a08', '#ffe08a'][k % 5], x, y, 8, 4.4, hash(k * 1.7) * TAU);
        });
      })(i);
    });
    // glazed tiles: a turquoise star in each, a flower where four meet
    paint('xo_tile', function (c) {
      fill(c, LIME, 0, 0, S, S);
      for (var i = 0; i < 2; i++) for (var j = 0; j < 2; j++) {
        var x = i * 64 + 32, y = j * 64 + 32;
        c.strokeStyle = '#d8b878'; c.lineWidth = 2; c.strokeRect(i * 64 + 1, j * 64 + 1, 62, 62);
        var pts = [];
        for (var k = 0; k < 16; k++) { var a = k * TAU / 16, r = k % 2 ? 12 : 27; pts.push([x + Math.cos(a) * r, y + Math.sin(a) * r]); }
        poly(c, (i + j) % 2 ? '#1f7fd0' : TURQ, pts);
        disc(c, SUN, x, y, 8); disc(c, CORAL, x, y, 4);
      }
      [[0, 0], [64, 0], [128, 0], [0, 64], [64, 64], [128, 64], [0, 128], [64, 128], [128, 128]].forEach(function (p) {
        for (var q = 0; q < 4; q++) oval(c, MAG, p[0] + Math.cos(q * Math.PI / 2 + 0.785) * 7, p[1] + Math.sin(q * Math.PI / 2 + 0.785) * 7, 7, 3.6, q * Math.PI / 2 + 0.785);
        disc(c, SUN, p[0], p[1], 3);
      });
    });
    // fired clay pavers, laid in a basket weave
    paint('xo_clay', function (c) {
      fill(c, '#a8482a', 0, 0, S, S);
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        for (var k = 0; k < 2; k++) {
          c.fillStyle = ['#e07a4a', '#d06a3e', '#ec8a56', '#d8744a'][(i * 3 + j + k * 2) % 4];
          if ((i + j) % 2) c.fillRect(i * 32 + 1.5, j * 32 + k * 16 + 1.5, 29, 13); else c.fillRect(i * 32 + k * 16 + 1.5, j * 32 + 1.5, 13, 29);
        }
      }
    });
    // a step fret and a wave, the way the old walls were cut
    paint('xo_frieze', function (c) {
      fill(c, TURQD, 0, 0, S, S);
      fill(c, GOLD, 0, 0, S, 9); fill(c, GOLD, 0, 119, S, 9);
      fill(c, CORAL, 0, 9, S, 5); fill(c, CORAL, 0, 114, S, 5);
      for (var i = 0; i < 2; i++) {
        var x = i * 64;
        c.fillStyle = LIME;
        // the stair
        c.fillRect(x + 2, 94, 60, 12); c.fillRect(x + 2, 78, 40, 17); c.fillRect(x + 2, 62, 24, 17); c.fillRect(x + 2, 46, 10, 17);
        // the hook of the wave
        c.fillRect(x + 30, 24, 30, 9); c.fillRect(x + 51, 24, 9, 36); c.fillRect(x + 33, 51, 26, 9); c.fillRect(x + 33, 40, 9, 20);
        disc(c, SUN, x + 14, 30, 8); disc(c, MAG, x + 14, 30, 4);
      }
    });
    // a sun that is a flower
    paint('xo_sun', function (c) {
      fill(c, CORAL, 0, 0, S, S);
      c.strokeStyle = GOLD; c.lineWidth = 6; c.strokeRect(5, 5, 118, 118);
      for (var k = 0; k < 16; k++) {
        var a = k * TAU / 16;
        poly(c, k % 2 ? SUN : '#fff0b0', [[64 + Math.cos(a - 0.13) * 32, 64 + Math.sin(a - 0.13) * 32], [64 + Math.cos(a) * (k % 2 ? 50 : 56), 64 + Math.sin(a) * (k % 2 ? 50 : 56)],
          [64 + Math.cos(a + 0.13) * 32, 64 + Math.sin(a + 0.13) * 32]]);
      }
      bloom(c, 64, 64, 34, [MAG, PINK, SUN], 12, null, 0);
      disc(c, LIME, 64, 64, 15); disc(c, INK, 58, 61, 2.4); disc(c, INK, 70, 61, 2.4);
      c.strokeStyle = INK; c.lineWidth = 2.4; c.beginPath(); c.arc(64, 63, 7, 0.35, Math.PI - 0.35); c.stroke();
    });
    // the island's own signs, in four squares: a flower, a frog, a boat, a wave
    paint('xo_glyphs', function (c) {
      fill(c, '#a3155c', 0, 0, S, S);
      for (var i = 0; i < 4; i++) {
        var x = i * 32 + 16;
        fill(c, i % 2 ? SUN : LIME, i * 32 + 3, 14, 26, 100);
        c.save(); c.translate(x, 64); c.scale(1, 3.2);
        if (i === 0) bloom(c, 0, 0, 11, [MAG, PINK], 8, SUN, 0);
        else if (i === 1) { oval(c, LEAF, 0, 2, 9, 7); disc(c, LEAF, -6, -5, 3.4); disc(c, LEAF, 6, -5, 3.4); disc(c, INK, -6, -5, 1.4); disc(c, INK, 6, -5, 1.4); }
        else if (i === 2) { poly(c, TURQD, [[-11, 2], [11, 2], [7, 8], [-7, 8]]); c.strokeStyle = CORAL; c.lineWidth = 2.4; c.beginPath(); c.arc(0, 2, 8, Math.PI, 0); c.stroke(); }
        else { c.strokeStyle = '#1f7fd0'; c.lineWidth = 3; for (var q = -1; q <= 1; q++) { c.beginPath(); for (var u = -10; u <= 10; u += 2) c.lineTo(u, q * 6 + Math.sin(u * 0.6) * 2.4); c.stroke(); } }
        c.restore();
      }
    });
    // a ceiling of stars, each a white flower on the night
    paint('xo_stars', function (c) {
      fill(c, '#12405e', 0, 0, S, S);
      c.strokeStyle = GOLD; c.lineWidth = 3; c.strokeRect(1.5, 1.5, 125, 125);
      [[32, 32, 15], [96, 30, 10], [66, 66, 20], [28, 98, 11], [98, 98, 15]].forEach(function (p, i) {
        for (var k = 0; k < 8; k++) oval(c, i % 2 ? '#ffe9a0' : '#ffffff', p[0] + Math.cos(k * TAU / 8) * p[2] * 0.55, p[1] + Math.sin(k * TAU / 8) * p[2] * 0.55, p[2] * 0.45, p[2] * 0.16, k * TAU / 8);
        disc(c, SUN, p[0], p[1], p[2] * 0.22);
      });
      for (var s = 0; s < 14; s++) disc(c, '#9fe8ff', hash(s * 3) * S, hash(s * 7) * S, 1.6);
    });
    // axolotl skin: pink, freckled
    paint('xo_axo', function (c) {
      fill(c, AXO, 0, 0, S, S);
      for (var i = 0; i < 30; i++) (function (k) {
        var r = 2 + hash(k * 3.7) * 5;
        wrapAt(hash(k * 9.1) * S, hash(k * 4.3) * S, r, function (x, y) { disc(c, k % 4 ? 'rgba(242,122,166,0.6)' : 'rgba(255,214,228,0.9)', x, y, r); });
      })(i);
    });
    // the murals: the lake, the drift, the maize, the flyers of kites
    var hills = function (c, y) {
      poly(c, '#6b6fa8', [[8, y], [40, y - 40], [70, y]]); poly(c, '#ffffff', [[31, y - 29], [40, y - 40], [48, y - 29]]);
      poly(c, '#7a7db4', [[56, y], [92, y - 34], [124, y]]); poly(c, '#ffffff', [[84, y - 26], [92, y - 34], [100, y - 26]]);
    };
    var frame4 = function (c, col) { c.strokeStyle = col; c.lineWidth = 7; c.strokeRect(3.5, 3.5, 121, 121); };
    paint('xo_mural0', function (c) {
      fill(c, '#8fdcf0', 0, 0, S, S); disc(c, SUN, 100, 26, 13); hills(c, 66);
      fill(c, TURQ, 0, 64, S, 64);
      c.strokeStyle = '#8ff0e4'; c.lineWidth = 2.4; for (var i = 0; i < 5; i++) { c.beginPath(); for (var x = 0; x <= S; x += 8) c.lineTo(x, 74 + i * 11 + Math.sin(x * 0.18 + i) * 2.4); c.stroke(); }
      poly(c, '#c43f2c', [[24, 92], [104, 92], [92, 108], [36, 108]]); c.strokeStyle = MARI; c.lineWidth = 6; c.beginPath(); c.arc(64, 92, 27, Math.PI, 0); c.stroke();
      for (var k = 0; k < 7; k++) disc(c, [MAG, SUN][k % 2], 64 + Math.cos(Math.PI + k * Math.PI / 6) * 27, 92 + Math.sin(Math.PI + k * Math.PI / 6) * 27, 5);
      line(c, INK, 3, [[98, 54], [88, 104]]); disc(c, INK, 92, 64, 4.5); fill(c, INK, 89, 68, 7, 22);
      frame4(c, GOLD);
    });
    paint('xo_mural1', function (c) {
      // the Old One under the lake, the gardens over it
      fill(c, '#8fdcf0', 0, 0, S, 44); fill(c, '#0f8f9c', 0, 44, S, 84);
      for (var g = 0; g < 3; g++) { fill(c, '#7a4a26', 10 + g * 40, 38, 30, 8); for (var q = 0; q < 5; q++) disc(c, [MARI, MAG, SUN][g], 13 + g * 40 + q * 6, 35, 4); }
      oval(c, AXO, 60, 94, 44, 18); disc(c, AXO, 30, 86, 20); poly(c, AXO, [[96, 86], [124, 76], [122, 108], [96, 104]]);
      disc(c, INK, 22, 82, 3); disc(c, INK, 40, 82, 3); c.strokeStyle = AXOI; c.lineWidth = 3; c.beginPath(); c.arc(31, 86, 9, 0.3, Math.PI - 0.3); c.stroke();
      [-1, 1].forEach(function (s) { for (var k = 0; k < 3; k++) line(c, GILL, 4, [[30 + s * 17, 78 + k * 5], [30 + s * 29, 66 + k * 9]]); });
      frame4(c, GOLD);
    });
    paint('xo_mural2', function (c) {
      fill(c, '#ffd98a', 0, 0, S, S); disc(c, '#ff7a2a', 64, 34, 20);
      for (var i = 0; i < 6; i++) {
        var x = 16 + i * 19;
        line(c, '#3f8a26', 4, [[x, 118], [x, 46 + (i % 2) * 10]]);
        for (var k = 0; k < 3; k++) { oval(c, '#5aa82e', x + 8, 70 + k * 16, 11, 3, -0.5); oval(c, '#83c63c', x - 8, 78 + k * 16, 11, 3, 0.5); }
        oval(c, SUN, x + 3, 62 + (i % 2) * 8, 4, 9, 0.2);
      }
      fill(c, '#9a5a30', 0, 114, S, 14); frame4(c, TURQ);
    });
    paint('xo_mural3', function (c) {
      fill(c, '#ffc0d8', 0, 0, S, S);
      // a hummingbird at a dahlia
      bloom(c, 88, 44, 28, [MAG, PINK, '#ffe0f0'], 12, SUN, 0); line(c, LEAF, 5, [[88, 70], [80, 122]]); oval(c, LEAF, 70, 96, 14, 5, 0.6);
      oval(c, TURQD, 34, 62, 17, 9, 0.35); disc(c, '#1f9f5a', 48, 52, 8); line(c, INK, 2.4, [[55, 51], [72, 47]]); disc(c, INK, 50, 50, 1.6);
      poly(c, TURQ, [[32, 58], [6, 34], [22, 60]]); poly(c, '#7be6d6', [[34, 60], [22, 26], [42, 56]]); poly(c, TURQD, [[20, 68], [2, 84], [24, 76]]); disc(c, MAG, 44, 60, 5);
      frame4(c, VIOLET);
    });

    // a quarter of the calendar of flowers: the middle of the wheel is the
    // top left corner; four of these, each turned, make it whole
    paint('xo_calendar', function (c) {
      fill(c, SANDSTONE, 0, 0, S, S);
      var ring = function (r, col) { disc(c, col, 0, 0, r); };
      ring(127, INK); ring(124, GOLD); ring(117, CORAL);
      var k, a;
      for (k = 0; k < 9; k++) { a = (k + 0.5) / 9 * Math.PI / 2; poly(c, k % 2 ? LIME : SUN, [[Math.cos(a - 0.07) * 100, Math.sin(a - 0.07) * 100], [Math.cos(a) * 115, Math.sin(a) * 115], [Math.cos(a + 0.07) * 100, Math.sin(a + 0.07) * 100]]); }
      ring(98, INK); ring(96, TURQD);
      // the signs of five days: a frog, a flower, maize, a boat, an axolotl
      for (k = 0; k < 5; k++) {
        a = (k + 0.5) / 5 * Math.PI / 2;
        c.save(); c.translate(Math.cos(a) * 81, Math.sin(a) * 81); c.rotate(a + Math.PI / 2);
        fill(c, LIME, -11, -12, 22, 24);
        if (k === 0) { oval(c, LEAF, 0, 2, 8, 6); disc(c, LEAF, -5, -5, 3); disc(c, LEAF, 5, -5, 3); disc(c, INK, -5, -5, 1.2); disc(c, INK, 5, -5, 1.2); }
        else if (k === 1) bloom(c, 0, 0, 10, [MAG, PINK], 8, SUN, 0);
        else if (k === 2) { oval(c, SUN, 0, -1, 4, 9); oval(c, LEAF, -4, 4, 3, 8, 0.5); oval(c, LEAF, 4, 4, 3, 8, -0.5); }
        else if (k === 3) { poly(c, CORAL, [[-9, 2], [9, 2], [6, 8], [-6, 8]]); c.strokeStyle = MAG; c.lineWidth = 2.4; c.beginPath(); c.arc(0, 2, 7, Math.PI, 0); c.stroke(); }
        else { oval(c, AXO, 0, 1, 8, 6.4); disc(c, INK, -4, 0, 1.4); disc(c, INK, 4, 0, 1.4); line(c, GILL, 2, [[-7, -3], [-11, -8]]); line(c, GILL, 2, [[7, -3], [11, -8]]); }
        c.restore();
      }
      ring(64, INK); ring(62, MAG);
      for (k = 0; k < 7; k++) { a = (k + 0.5) / 7 * Math.PI / 2; oval(c, k % 2 ? PINK : SUN, Math.cos(a) * 52, Math.sin(a) * 52, 9, 5, a); }
      ring(41, INK); ring(39, SUN);
      for (k = 0; k < 4; k++) { a = (k + 0.5) / 4 * Math.PI / 2; oval(c, '#ff7a14', Math.cos(a) * 27, Math.sin(a) * 27, 13, 7, a); }
      ring(15, LIME); disc(c, INK, 7, 2, 2);
    });
    // black glass underfoot, swept but never quite clean
    paint('xo_shards', function (c) {
      fill(c, '#5d5870', 0, 0, S, S);
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) fill(c, ['#6a6480', '#575268', '#625c76'][(i * 2 + j) % 3], i * 32 + 1, j * 32 + 1, 30, 30);
      for (var k = 0; k < 26; k++) {
        var x = hash(k * 3) * S, y = hash(k * 5) * S, r = 3 + hash(k) * 5, a = hash(k * 9) * TAU;
        poly(c, k % 3 ? '#14121e' : '#3f8f86', [[x + Math.cos(a) * r, y + Math.sin(a) * r], [x + Math.cos(a + 2.2) * r * 0.8, y + Math.sin(a + 2.2) * r * 0.8], [x + Math.cos(a + 4) * r * 0.6, y + Math.sin(a + 4) * r * 0.6]]);
      }
    });
    // blades in their rack
    paint('xo_blades', function (c) {
      fill(c, '#8a5a34', 0, 0, S, S); fill(c, '#6e4224', 0, 0, S, 8); fill(c, '#6e4224', 0, 60, S, 8); fill(c, '#6e4224', 0, 120, S, 8);
      for (var r = 0; r < 2; r++) for (var k = 0; k < 5; k++) {
        var x = 14 + k * 25, y = 12 + r * 60, h = 38 + (k * 7 + r * 5) % 9;
        poly(c, '#0f0d18', [[x, y], [x + 8, y + h * 0.45], [x + 5, y + h], [x - 5, y + h], [x - 8, y + h * 0.45]]);
        poly(c, '#4a4670', [[x, y + 3], [x + 2, y + h * 0.45], [x, y + h * 0.8], [x - 4, y + h * 0.45]]);
        line(c, '#b8f0e8', 1.6, [[x - 1, y + 7], [x - 4, y + h * 0.42]]);
        fill(c, [CORAL, SUN, TURQ, MAG][(k + r) % 4], x - 5, y + h - 3, 10, 6);
      }
    });
    // a door, planks and studs, a knocker
    paint('xo_door', function (c) {
      fill(c, '#7a3f22', 0, 0, S, S);
      for (var i = 0; i < 4; i++) { fill(c, ['#a85a30', '#b8663a', '#9c522c'][i % 3], i * 31 + 4, 6, 27, 118); }
      for (var r = 0; r < 4; r++) for (var k = 0; k < 8; k++) disc(c, GOLD, 10 + k * 15.4, 18 + r * 31, 2.6);
      fill(c, '#5a2c16', 60, 4, 6, 120); disc(c, GOLD, 50, 66, 6); disc(c, '#7a3f22', 50, 66, 3);
      bloom(c, 63, 34, 17, [MAG, PINK, SUN], 10, LIME, 0);
    });
    // a shuttered window, a cat on the sill inside
    paint('xo_window', function (c) {
      fill(c, '#ffe7a0', 0, 0, S, S); fill(c, '#7ad0f0', 40, 8, 48, 112);
      fill(c, TURQD, 0, 0, 42, S); fill(c, TURQD, 86, 0, 42, S);
      for (var k = 0; k < 9; k++) { fill(c, TURQ, 5, 6 + k * 13.6, 32, 9); fill(c, TURQ, 91, 6 + k * 13.6, 32, 9); }
      fill(c, '#fff0c8', 40, 8, 48, 26); oval(c, INK, 64, 104, 13, 16); disc(c, INK, 64, 82, 10); poly(c, INK, [[55, 78], [57, 66], [63, 74]]); poly(c, INK, [[73, 78], [71, 66], [65, 74]]);
      disc(c, SUN, 60, 82, 2); disc(c, SUN, 68, 82, 2);
    });
    // masks on a wall: a jaguar, an owl, a sun, a frog
    paint('xo_masks', function (c) {
      fill(c, '#5a2050', 0, 0, S, S);
      var eye = function (x, y, r) { disc(c, '#ffffff', x, y, r); disc(c, INK, x, y, r * 0.5); };
      oval(c, '#ff9a1c', 34, 34, 24, 26); poly(c, '#ff9a1c', [[14, 20], [12, 2], [28, 12]]); poly(c, '#ff9a1c', [[54, 20], [56, 2], [40, 12]]);
      for (var k = 0; k < 9; k++) disc(c, INK, 34 + Math.cos(k * 0.7) * 18, 34 + Math.sin(k * 0.7) * 19, 2.6); eye(26, 30, 5); eye(42, 30, 5); oval(c, INK, 34, 42, 5, 3); line(c, '#ffffff', 2, [[26, 48], [34, 52], [42, 48]]);
      oval(c, VIOLET, 94, 34, 24, 26); disc(c, SUN, 84, 28, 11); disc(c, SUN, 104, 28, 11); eye(84, 28, 7); eye(104, 28, 7); poly(c, '#ff9a1c', [[89, 38], [99, 38], [94, 50]]);
      for (k = 0; k < 12; k++) poly(c, k % 2 ? CORAL : SUN, [[34 + Math.cos(k * TAU / 12 - 0.2) * 20, 94 + Math.sin(k * TAU / 12 - 0.2) * 20], [34 + Math.cos(k * TAU / 12) * 31, 94 + Math.sin(k * TAU / 12) * 31], [34 + Math.cos(k * TAU / 12 + 0.2) * 20, 94 + Math.sin(k * TAU / 12 + 0.2) * 20]]);
      disc(c, SUN, 34, 94, 21); eye(27, 90, 4); eye(41, 90, 4); c.strokeStyle = '#c8301c'; c.lineWidth = 3; c.beginPath(); c.arc(34, 95, 10, 0.3, Math.PI - 0.3); c.stroke();
      oval(c, '#3ac85a', 94, 98, 27, 20); disc(c, '#3ac85a', 80, 80, 9); disc(c, '#3ac85a', 108, 80, 9); eye(80, 79, 6); eye(108, 79, 6); c.strokeStyle = '#14602a'; c.lineWidth = 3; c.beginPath(); c.moveTo(74, 100); c.quadraticCurveTo(94, 114, 114, 100); c.stroke();
    });
    // painted beasts' coats: dots on zigzags, stars on scales
    paint('xo_dream0', function (c) {
      fill(c, '#ff7a1c', 0, 0, S, S);
      for (var j = 0; j < 4; j++) {
        var pts = []; for (var i = 0; i <= 8; i++) pts.push([i * 16, j * 32 + 10 + (i % 2) * 12]);
        line(c, ['#e32a82', '#ffe14a', '#1fbfd0', '#8a3fd6'][j], 7, pts);
        for (i = 0; i < 8; i++) { disc(c, '#fff6d8', i * 16 + 8, j * 32 + 4 + (i % 2) * 3, 2.6); disc(c, INK, i * 16, j * 32 + 28, 2.2); }
      }
    });
    paint('xo_dream1', function (c) {
      fill(c, '#18a8c0', 0, 0, S, S);
      for (var j = 0; j < 5; j++) for (var i = 0; i < 5; i++) {
        var x = i * 32 + (j % 2) * 16, y = j * 26 + 10;
        c.fillStyle = [MAG, '#ffd23a', '#ff7a2a'][(i + j) % 3]; c.beginPath(); c.arc(x, y, 14, 0, Math.PI); c.fill();
        c.fillStyle = '#0d6f86'; c.beginPath(); c.arc(x, y, 8, 0, Math.PI); c.fill(); disc(c, '#fff6d8', x, y + 3, 2.6);
      }
    });
    // the gardens' basket work
    paint('xo_wattle', function (c) {
      fill(c, '#6b4526', 0, 0, S, S);
      for (var j = 0; j < 8; j++) for (var i = 0; i < 4; i++) {
        var over = (i + j) % 2;
        fill(c, over ? '#b88a52' : '#94683a', i * 32, j * 16 + 1, 32, 13); fill(c, over ? '#d0a468' : '#a87848', i * 32, j * 16 + 2, 32, 4);
      }
      for (i = 0; i < 4; i++) { fill(c, '#5a3a1e', i * 32 + 13, 0, 6, S); fill(c, '#7a5230', i * 32 + 14, 0, 2, S); }
    });
    // shelves of pots
    paint('xo_pots', function (c) {
      fill(c, '#5a3520', 0, 0, S, S);
      for (var r = 0; r < 3; r++) {
        fill(c, '#8a5a34', 0, r * 42 + 38, S, 5);
        for (var k = 0; k < 4; k++) {
          var x = 16 + k * 32, y = r * 42 + 38, col = [CORAL, TURQ, SUN, MAG, '#f4ead0'][(r * 3 + k) % 5];
          oval(c, col, x, y - 13, 12, 13); fill(c, col, x - 5, y - 32, 10, 8); fill(c, INK, x - 12, y - 16, 24, 2); fill(c, LIME, x - 12, y - 13, 24, 3);
          for (var q = -1; q <= 1; q++) disc(c, INK, x + q * 6, y - 8, 1.6);
        }
      }
    });
    // cloth: three weaves
    var weave = function (name, cols, step) {
      paint(name, function (c) {
        for (var i = 0; i < 16; i++) fill(c, cols[(i * step) % cols.length], 0, i * 8, S, 8);
        for (var r = 0; r < 3; r++) {
          var y = 18 + r * 42;
          fill(c, INK, 0, y, S, 14);
          for (var k = 0; k < 8; k++) { var x = k * 16 + 8; poly(c, cols[(k + r) % cols.length], [[x, y + 1], [x + 7, y + 7], [x, y + 13], [x - 7, y + 7]]); poly(c, LIME, [[x, y + 4], [x + 3, y + 7], [x, y + 10], [x - 3, y + 7]]); }
        }
      });
    };
    weave('xo_cloth0', [MAG, '#ff8a1c', SUN, '#2ab8c8', VIOLET, PINK], 1);
    weave('xo_cloth1', [TURQ, LIME, '#2a8ae8', '#3ac85a', SUN], 2);
    weave('xo_cloth2', [CORAL, SUN, '#b3155c', '#ff8a1c', LIME], 3);
    // the island, as the loom in the weavers' hall has it: a corner still bare
    paint('xo_map', function (c) {
      fill(c, '#18b0b0', 0, 0, S, S);
      var y = [14, 38, 64, 90, 114];
      fill(c, '#54b440', 18, 4, 92, 120);
      y.forEach(function (v, i) { fill(c, '#18b0b0', 10, v - 4, 108, 8); fill(c, [SUN, PINK, MARI, MAG, '#f0361e'][i], [34, 82, 58, 34, 82][i], v - 3, 13, 6); });
      fill(c, '#18b0b0', 43, 0, 5, S); fill(c, '#18b0b0', 80, 0, 5, S);
      fill(c, CORAL, 52, 50, 24, 28); fill(c, LIME, 56, 54, 16, 20); fill(c, MAG, 60, 58, 8, 12); fill(c, AXO, 48, 58, 5, 12); fill(c, AXO, 75, 58, 5, 12);
      fill(c, '#c8302a', 4, 56, 7, 18); fill(c, '#2a6ab8', 117, 56, 7, 18);
      disc(c, '#2f8f34', 30, 7, 7); disc(c, '#2f8f34', 98, 7, 7); fill(c, TURQD, 58, 96, 12, 7);
      for (var i = 0; i < 32; i++) { fill(c, 'rgba(0,0,0,0.08)', 0, i * 4, S, 1); fill(c, 'rgba(255,255,255,0.07)', i * 4, 0, 1, S); }
      poly(c, '#f4ead0', [[S, S], [S, 92], [104, S]]); for (i = 0; i < 5; i++) line(c, '#d8b878', 1.4, [[108 + i * 5, S], [S, 108 - i * 0 + i * 5 - 14]]);
    });
    // cut paper, framed: an axolotl among flowers
    paint('xo_paper0', function (c) {
      fill(c, '#fff4de', 0, 0, S, S); fill(c, MAG, 8, 8, 112, 112);
      c.fillStyle = '#fff4de';
      c.beginPath(); c.ellipse(64, 70, 26, 18, 0, 0, TAU); c.fill();
      [-1, 1].forEach(function (s2) { for (var k = 0; k < 3; k++) line(c, '#fff4de', 5, [[64 + s2 * 24, 62 + k * 6], [64 + s2 * 42, 48 + k * 11]]); });
      disc(c, MAG, 52, 66, 4); disc(c, MAG, 76, 66, 4); c.strokeStyle = MAG; c.lineWidth = 3; c.beginPath(); c.arc(64, 70, 10, 0.3, Math.PI - 0.3); c.stroke();
      for (var k = 0; k < 12; k++) { var a = k * TAU / 12; bloom(c, 64 + Math.cos(a) * 48, 64 + Math.sin(a) * 48, 8, ['#fff4de'], 6, MAG, a); }
    });
    // papel picado: a sheet of tissue, cut; four designs, one to a colour
    var picado = function (name, col, cut) {
      paint(name, function (c) {
        fill(c, col, 0, 0, S, 112);
        c.fillStyle = col; for (var k = 0; k < 8; k++) { c.beginPath(); c.arc(k * 16 + 8, 112, 8, 0, Math.PI); c.fill(); }
        c.save(); c.globalCompositeOperation = 'destination-out'; c.fillStyle = '#000'; c.strokeStyle = '#000';
        for (k = 0; k < 8; k++) { c.beginPath(); c.arc(k * 16 + 8, 110, 3.4, 0, TAU); c.fill(); c.fillRect(k * 16 + 3, 6, 10, 4); }
        for (k = 0; k < 6; k++) { c.beginPath(); c.arc(7, 24 + k * 15, 3, 0, TAU); c.arc(121, 24 + k * 15, 3, 0, TAU); c.fill(); }
        cut(c); c.restore();
      });
    };
    var hole = function (c, x, y, a, b2, t) { c.beginPath(); c.ellipse(x, y, a, b2, t || 0, 0, TAU); c.fill(); };
    picado('xo_pic0', MAG, function (c) { for (var k = 0; k < 10; k++) { var a = k * TAU / 10; hole(c, 64 + Math.cos(a) * 24, 56 + Math.sin(a) * 24, 12, 5, a); } hole(c, 64, 56, 7, 7); [[26, 28], [102, 28], [26, 86], [102, 86]].forEach(function (p) { for (var q = 0; q < 5; q++) hole(c, p[0] + Math.cos(q * 1.257) * 7, p[1] + Math.sin(q * 1.257) * 7, 5, 2.4, q * 1.257); }); });
    picado('xo_pic1', SUN, function (c) { hole(c, 64, 60, 20, 14); [-1, 1].forEach(function (s2) { for (var k = 0; k < 3; k++) { c.lineWidth = 5; c.beginPath(); c.moveTo(64 + s2 * 22, 54 + k * 5); c.lineTo(64 + s2 * 38, 38 + k * 13); c.stroke(); } }); c.globalCompositeOperation = 'source-over'; c.fillStyle = SUN; hole(c, 56, 57, 3, 3); hole(c, 72, 57, 3, 3); c.strokeStyle = SUN; c.lineWidth = 2.6; c.beginPath(); c.arc(64, 60, 8, 0.3, Math.PI - 0.3); c.stroke(); });
    picado('xo_pic2', TURQ, function (c) { hole(c, 52, 58, 18, 10, 0.4); hole(c, 68, 48, 8, 8); c.lineWidth = 3; c.beginPath(); c.moveTo(74, 46); c.lineTo(94, 38); c.stroke(); hole(c, 40, 36, 7, 18, -0.6); hole(c, 32, 74, 14, 5, -0.5); for (var k = 0; k < 6; k++) { var a = k * TAU / 6; hole(c, 100 + Math.cos(a) * 8, 36 + Math.sin(a) * 8, 6, 3, a); } hole(c, 92, 80, 4, 16, 0.3); });
    picado('xo_pic3', '#ff5a2a', function (c) { for (var k = 0; k < 12; k++) { var a = k * TAU / 12; c.beginPath(); c.moveTo(64 + Math.cos(a - 0.12) * 20, 58 + Math.sin(a - 0.12) * 20); c.lineTo(64 + Math.cos(a) * 36, 58 + Math.sin(a) * 36); c.lineTo(64 + Math.cos(a + 0.12) * 20, 58 + Math.sin(a + 0.12) * 20); c.fill(); } hole(c, 64, 58, 14, 14); });
    // the names over the painted boats' bows (four times as wide as high)
    ['ROSITA', 'COLIBRI', 'LUNA', 'EL SAPO'].forEach(function (word, k) {
      paint('xo_name' + k, function (c) {
        fill(c, '#fff4d8', 0, 0, S, S); fill(c, [MAG, TURQD, VIOLET, '#2a6ab8'][k], 0, 0, S, 14); fill(c, [MAG, TURQD, VIOLET, '#2a6ab8'][k], 0, 114, S, 14);
        c.save(); c.translate(64, 66); c.scale(0.25, 1); c.fillStyle = '#b3155c'; c.font = '900 92px Arial, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
        var w = c.measureText(word).width; if (w > 470) c.scale(470 / w, 1); c.fillText(word, 0, 0); c.restore();
      });
    });
    // a butterfly's two wings; a hummingbird's
    paint('xo_wings', function (c) {
      oval(c, '#ff8a14', 40, 44, 34, 34, 0.5); oval(c, '#ff8a14', 88, 44, 34, 34, -0.5); oval(c, '#ffb020', 44, 92, 24, 26, -0.4); oval(c, '#ffb020', 84, 92, 24, 26, 0.4);
      c.strokeStyle = INK; c.lineWidth = 5;
      [[64, 60, 14, 24], [64, 60, 114, 24], [64, 60, 12, 56], [64, 60, 116, 56], [64, 66, 32, 108], [64, 66, 96, 108]].forEach(function (l) { c.beginPath(); c.moveTo(l[0], l[1]); c.lineTo(l[2], l[3]); c.stroke(); });
      for (var k = 0; k < 9; k++) { disc(c, '#fff', 12 + (k * 13) % 30, 18 + k * 4, 2.2); disc(c, '#fff', 116 - (k * 13) % 30, 18 + k * 4, 2.2); }
    });
  }

  // ============================================================= the drift
  /* Where the gardens are, for everything that lives on one or keeps out of
     the way of one.  Before the twist has said anything (or in a picture)
     they are where the map moored them. */
  var DRIFT = global.PBDrift = global.PBDrift || { gardens: [], st: 'moored', t0: 0, lanes: null };
  var LANES = [[-88, -100], [-44, -52], [0, 0], [44, 52], [88, 100]], FLAT = 16, BEND = 44, DECK = 0.4, WATER = -1.0;
  function laneZ(i, x) {
    var L = LANES[i] || LANES[2];
    return L[0] + (L[1] - L[0]) * smooth((BEND - Math.abs(x)) / (BEND - FLAT));
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var person = function (pen, f, o) { var M = global.Mannequin; return M && o ? M.draw(pen, f, o) : null; };
    var folk = function () { return global.PBFolk; };
    var players = function (ctx) { return ctx && ctx.players ? ctx.players() : []; };
    var far = function (pen, p) { var e = pen.eye; return e ? Math.hypot(p[0] - e[0], p[1] - e[1], p[2] - e[2]) : 0; };
    var near = function (ctx, p, r) {
      var v = ctx && ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[1] - p[1], v.eye[2] - p[2]) < r);
    };
    var nearest = function (ctx, p, r) {
      var best = null, bd = r;
      players(ctx).forEach(function (pl) { var d = Math.hypot(pl.pos[0] - p[0], pl.pos[1] - p[1], pl.pos[2] - p[2]); if (d < bd) { bd = d; best = pl; } });
      return best;
    };
    var wrapA = function (a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; };
    var facing = function (a, b) { return Math.atan2(b[0] - a[0], b[2] - a[2]); };
    var ease = function (v, want, rate, dt) { return v + (want - v) * (1 - Math.exp(-rate * dt)); };
    var mod = function (a, n) { return ((a % n) + n) % n; };
    var aimAt = function (f, o, q) { var F = folk(); return F ? F.toTrunk(F.trunk(f, o), q) : [0, 0, 1]; };
    var merge = function () { var M = global.Mannequin; return M ? M.merge.apply(null, arguments) : {}; };
    var idle = function (t, k) { var M = global.Mannequin; return M ? M.idle(t, k) : {}; };
    var reg = function (kind, fn) { Rigs.register(kind, fn); };
    /* A rig that only needs drawing. */
    var still = function (kind, radius, draw) {
      reg(kind, function (spec, ctx) { var st = {}; return { radius: radius, draw: function (pen, t) { draw(pen, t, spec, ctx, st); } }; });
    };
    var PICS = ['xo_pic0', 'xo_pic1', 'xo_pic2', 'xo_pic3'];
    /* A rig's own points come as steps from its place. */
    var pointsOf = function (spec) {
      return (spec.points || [[0, 0, 0]]).map(function (q) { return [spec.p[0] + q[0], spec.p[1] + q[1], spec.p[2] + q[2]]; });
    };
    var STICK = function (dec, o) { o = o || {}; o.dec = dec; o.dw = 1; o.a = -1; return o; };

    /* A hat of feathers, a dancer's or a drummer's: a band and a fan of plumes. */
    var plumes = function (cols, n, r) {
      return function (pen, f, o) {
        pen.part(f, 'cyl', [0, -0.2, 0], [1.9, 0.34, 1.84], cols[2] || GOLD);
        for (var k = 0; k < n; k++) {
          var a = (k / (n - 1) - 0.5) * 2.5, sw = Math.sin((o.t || 0) * 3 + k) * 0.05;
          pen.part(f, 'box', [Math.sin(a) * r * 0.62, 0.1 + Math.cos(a) * r * 0.62, -0.35], [0.34, r, 0.08], cols[k % 2], { rz: -a + sw, rx: -0.18 });
          if (pen.near !== false) pen.part(f, 'box', [Math.sin(a) * r * 1.05, 0.1 + Math.cos(a) * r * 1.05, -0.42], [0.42, 0.42, 0.1], cols[2] || GOLD, { rz: -a + sw + 0.78, rx: -0.18 });
        }
      };
    };
    /* A hat that is an axolotl's head: the band's. */
    var axoHat = function (pen, f, o) {
      pen.part(f, 'box', [0, 0.25, 0.05], [2.0, 1.0, 1.9], AXO);
      for (var s = -1; s <= 1; s += 2) {
        pen.part(f, 'box', [s * 0.62, 0.42, 1.02], [0.22, 0.26, 0.06], INK);
        for (var k = 0; k < 3; k++) pen.part(f, 'box', [s * 1.35, 0.15 + k * 0.4, -0.2], [0.9, 0.18, 0.18], GILL, { rz: s * (0.2 + k * 0.25 + Math.sin((o.t || 0) * 4 + k) * 0.12) });
      }
      pen.part(f, 'box', [0, 0.05, 1.02], [0.7, 0.08, 0.05], AXOI);
    };

    // -------------------------------------------------------- cloth and paper
    /* Papel picado on a line from one post to the next: a sheet of cut
       tissue every few feet, each its own design, stirring. */
    reg('xo_picado', function (spec) {
      var a = spec.p, b = spec.q || [spec.p[0] + 10, spec.p[1], spec.p[2]], seed = spec.seed || 0;
      var span = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), n = Math.max(2, Math.round(span / 3.1));
      var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
      return {
        radius: span / 2 + 10, at: mid,
        draw: function (pen, t) {
          if (far(pen, mid) > 190 + span / 2) return;
          var sag = 0.35 + span * 0.045, prev = null;
          for (var i = 0; i <= n; i++) {
            var u = i / n, pt = [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - Math.sin(u * Math.PI) * sag, lerp(a[2], b[2], u)];
            if (prev) {
              pen.rod(prev, pt, 0.07, '#f4ead0');
              var m = [(prev[0] + pt[0]) / 2, (prev[1] + pt[1]) / 2, (prev[2] + pt[2]) / 2];
              var f = child(frame(m, yaw - Math.PI / 2, 1), [0, 0, 0], Math.sin(t * 2.6 + i * 0.9 + seed) * 0.28 + Math.sin(t * 5.3 + i + seed * 2) * 0.08, 0, 0);
              pen.part(f, 'box', [0, -1.12, 0], [span / n * 0.86, 2.2, 0.03], '#ffffff', STICK(PICS[(i + seed) % 4]));
            }
            prev = pt;
          }
        }
      };
    });
    still('xo_banner', 12, function (pen, t, spec) {
      if (far(pen, spec.p) > 220) return;
      var n = 6, H = spec.h || 4, f = frame(spec.p, 0.4, 1);
      pen.part(f, 'box', [1.3, 0, 0], [2.8, 0.16, 0.16], '#6e4224');
      for (var i = 0; i < n; i++) {
        var u = (i + 0.5) / n, w = Math.sin(t * 3 - u * 4 + (spec.seed || 0)) * 0.3 * u;
        pen.part(f, 'box', [1.35, -u * H, w], [2.2, H / n + 0.04, 0.07], i % 2 ? spec.colour || MAG : (i === 2 ? SUN : LIME), { rx: Math.cos(t * 3 - u * 4) * 0.12 });
      }
    });
    /* The plumes standing up round the altar's canopy, and the gold disc. */
    still('xo_feathers', 30, function (pen, t, spec) {
      var f = frame(spec.p, 0, 1), cols = ['#14a06a', '#1fc48a', TURQ, '#0f8f8c'];
      for (var side = -1; side <= 1; side += 2) {
        for (var k = 0; k < 13; k++) {
          var a = (k / 12 - 0.5) * 2.5, L = 6.4 + (k % 2) * 1.4, sw = Math.sin(t * 1.7 + k * 0.5) * 0.05;
          pen.part(f, 'box', [Math.sin(a + sw) * L * 0.62, 0.6 + Math.cos(a + sw) * L * 0.62, side * 1.4], [0.9, L, 0.18], cols[k % 4], { rz: -(a + sw) });
          pen.part(f, 'box', [Math.sin(a + sw) * L * 1.08, 0.6 + Math.cos(a + sw) * L * 1.08, side * 1.4], [1.1, 1.1, 0.2], k % 2 ? SUN : MAG, { rz: -(a + sw) + 0.785 });
        }
        pen.part(f, 'cyl', [0, 1.2, side * 1.62], [4.4, 0.3, 4.4], GOLD, { rx: Math.PI / 2, m: 'metal' });
        pen.part(child(f, [0, 1.2, side * 1.8], 0, 0, t * 0.12 * side), 'box', [0, 0, 0], [2.5, 2.5, 0.12], CORAL);
        pen.part(child(f, [0, 1.2, side * 1.84], 0, 0, t * 0.12 * side + 0.785), 'box', [0, 0, 0], [2.5, 2.5, 0.12], SUN);
      }
    });

    // ----------------------------------------------------------------- water
    /* Water off a ledge: sheets of it sliding down, a boil where it lands. */
    still('xo_fall', 26, function (pen, t, spec) {
      if (far(pen, spec.p) > 230) return;
      var h = spec.h || 10, w = spec.w || 1.2, f = frame(spec.p, spec.yaw || 0, 1), n = Math.max(3, Math.round(h / 2.4)), seed = spec.seed || 0;
      pen.part(f, 'box', [0, -h / 2, 0], [w * 0.86, h, 0.22], '#8ff4ea', { a: 0.42, m: 'glass' });
      for (var k = 0; k < n; k++) {
        var u = mod(t * 0.8 + k / n + seed * 0.13, 1), y = -h * u * u;
        pen.part(f, 'box', [Math.sin(k * 2.1 + seed) * w * 0.26, y, 0.12], [w * 0.3, 1.5 + u * 1.6, 0.12], '#ffffff', { a: 0.62 * (1 - u * 0.5) });
      }
      for (k = 0; k < (spec.thin ? 3 : 6); k++) {
        var q = mod(t * 1.1 + k / 6, 1), a = k * 2.4 + seed;
        pen.part(f, 'sph', [Math.cos(a) * (0.4 + q * 1.4), -h + 0.2 + q * 0.7, Math.sin(a) * (0.4 + q * 1.4)], [0.7 + q * 1.3, 0.5 + q * 0.7, 0.7 + q * 1.3], '#ffffff', { a: 0.5 * (1 - q) });
      }
    });
    still('xo_spout', 8, function (pen, t, spec) {
      if (far(pen, spec.p) > 110) return;
      var f = frame(spec.p, spec.yaw || 0, 1), h = spec.h || 1.4;
      for (var k = 0; k < 6; k++) {
        var u = mod(t * 1.6 + k / 6, 1);
        pen.part(f, 'sph', [0, 0.35 * Math.sin(u * Math.PI) - h * u * u, u * 1.5], [0.24, 0.24, 0.34], '#e8fffb', { a: 0.85 });
      }
    });
    /* The light that slides along the aqueduct's water. */
    still('xo_channel', 120, function (pen, t, spec) {
      if (pen.near === false) return;
      var side = spec.side || 1, L = spec.to || 98, br = spec.branch || 15, end = spec.end || -20, y = spec.p[1], z = spec.p[2], ox = spec.p[0];
      for (var k = 0; k < 14; k++) {
        var s = L - mod(t * 5 + k * L / 14, L);
        pen.part(frame([ox + side * s, y + 0.03, z + Math.sin(k * 2 + t) * 1.1], 0, 1), 'box', [0, 0, 0], [2.6, 0.03, 0.16], '#ffffff', { a: 0.55 });
        if (s < br + 6 && s > br - 6) continue;
      }
      var run = Math.abs((z + 2) - (oz(spec) + end));
      for (k = 0; k < 5; k++) {
        var q = mod(t * 5 + k * run / 5, run);
        pen.part(frame([ox + side * br + Math.sin(k * 3 + t) * 1.0, y + 0.03, z + 3 + q], 0, 1), 'box', [0, 0, 0], [0.16, 0.03, 2.4], '#ffffff', { a: 0.55 });
      }
    });
    function oz(spec) { return spec.p[2] + 66; }          // the area's own middle, from the aqueduct's line
    /* Drops off the roof of the halls, a ring where each lands. */
    still('xo_drips', 60, function (pen, t, spec) {
      if (far(pen, spec.p) > 90) return;
      var hx = spec.hx || 18, hz = spec.hz || 20, top = spec.top || -5, y = spec.p[1];
      for (var k = 0; k < 9; k++) {
        var T0 = 2.4 + hash(k) * 2.2, n = Math.floor(t / T0 + k * 0.37), u = mod(t / T0 + k * 0.37, 1);
        var x = spec.p[0] + (hash(n * 3 + k * 7) - 0.5) * 2 * hx, z = spec.p[2] + (hash(n * 5 + k * 11) - 0.5) * 2 * hz;
        if (u < 0.3) { var q = u / 0.3; pen.part(frame([x, lerp(top - 1, y, q * q), z], 0, 1), 'box', [0, 0, 0], [0.12, 0.7, 0.12], '#d8fffb', { a: 0.9 }); }
        else { var r = (u - 0.3) / 0.7; pen.part(frame([x, y + 0.05, z], 0, 1), 'torus', [0, 0, 0], [0.6 + r * 5, 0.2, 0.6 + r * 5], '#eafffc', { a: 0.6 * (1 - r) }); }
      }
    });
    /* One of the great waterwheels: a double rim, spokes, a pot at every
       paddle that dips, fills, and pours out at the top. */
    reg('xo_wheel', function (spec, ctx) {
      var R = spec.r || 11, side = spec.side || 1, creak = 0;
      return {
        radius: R + 14,
        update: function (dt, t) { if (t - creak > 3.7 && near(ctx, spec.p, 46) && ctx.sound) { creak = t; ctx.sound('pb_xochi_creak', spec.p, 0.35); } },
        draw: function (pen, t) {
          var d = far(pen, spec.p); if (d > 420) return;
          var a0 = t * 0.24 * side, n = 16, f = child(frame(spec.p, 0, 1), [0, 0, 0], 0, 0, -a0), close = d < 130;
          for (var k = 0; k < n; k++) {
            var a = k * TAU / n, c = Math.cos(a), sn = Math.sin(a);
            for (var e = -1; e <= 1; e += 2) {
              pen.part(f, 'box', [c * (R - 0.4), sn * (R - 0.4), e * 1.0], [0.5, TAU * R / n + 0.1, 0.34], k % 2 ? '#a0683a' : '#c9834a', { rz: a });
              if (k % 2 === 0 && close) pen.part(f, 'box', [c * R * 0.5, sn * R * 0.5, e * 1.0], [R * 0.94, 0.34, 0.3], '#8a5530', { rz: a });
              else if (k % 4 === 0) pen.part(f, 'box', [c * R * 0.5, sn * R * 0.5, e * 1.0], [R * 0.94, 0.4, 0.3], '#8a5530', { rz: a });
            }
            pen.part(f, 'box', [c * (R - 0.9), sn * (R - 0.9), 0], [1.7, 0.18, 2.2], k % 4 ? '#cf9a5e' : MAG, { rz: a });
            if (close && k % 2) {
              // a pot, always the right way up until it is over the chute
              var p = point(f, [c * (R + 0.1), sn * (R + 0.1), 0]), up = Math.sin(a - a0), tip = up > 0.9 ? (up - 0.9) * 12 : 0;
              var pf = child(frame(p, 0, 1), [0, 0, 0], tip, 0, 0);
              pen.part(pf, 'cyl', [0, 0, 1.6], [1.0, 1.3, 1.0], CORAL); pen.part(pf, 'cyl', [0, 0.6, 1.6], [1.15, 0.2, 1.15], LIME);
              if (tip > 0.1) pen.part(frame(p, 0, 1), 'box', [0, -1.1, -1.4], [0.6, 2.2, 0.5], '#c8fbf4', { a: 0.6 });
            }
          }
          pen.part(f, 'cyl', [0, 0, 0], [2.6, 3.0, 2.6], '#6e4224', { rx: Math.PI / 2 });
          for (k = 0; k < 8; k++) pen.part(f, 'box', [Math.cos(k * TAU / 8) * 1.7, Math.sin(k * TAU / 8) * 1.7, 1.55], [1.3, 0.7, 0.12], k % 2 ? SUN : PINK, { rz: k * TAU / 8 });
          pen.part(f, 'cyl', [0, 0, 1.6], [1.4, 0.2, 1.4], GOLD, { rx: Math.PI / 2 });
          // the race: white water where the paddles go in
          for (k = 0; k < 5; k++) {
            var u = mod(t * 0.9 + k / 5, 1);
            pen.part(frame([spec.p[0] + side * (R * 0.35 + u * 7), WATER + 0.1 + (1 - u) * 0.3, spec.p[2] + Math.sin(k * 2.6 + t) * 1.6], 0, 1), 'sph', [0, 0, 0], [1.6 + u, 0.5 * (1 - u) + 0.1, 1.2], '#ffffff', { a: 0.6 * (1 - u) });
          }
        }
      };
    });

    // --------------------------------------------------------------- the gates
    /* The stone axolotls' heads: fronds along the stems of their gills,
       waving; a slow blink; eyes that light up while the gardens are loose. */
    still('xo_gills', 60, function (pen, t, spec) {
      if (far(pen, spec.p) > 330) return;
      var side = spec.side || 1, x = spec.p[0], z0 = spec.p[2], loose = DRIFT.st === 'loose' || DRIFT.st === 'warned';
      var STEMS = [[19.4, 27.0, 27.5], [16.6, 29.0, 20.5], [13.8, 27.5, 13.0]];
      for (var e = -1; e <= 1; e += 2) {
        STEMS.forEach(function (st, k) {
          var a = [x, st[0], z0 + e * 15.6], b = [x + side * 1.2, st[2], z0 + e * st[1]];
          for (var q = 0; q < 7; q++) {
            var u = 0.3 + q * 0.115, w = Math.sin(t * (loose ? 4.2 : 1.6) + q * 0.7 + k * 1.3) * (loose ? 0.5 : 0.24);
            var p = [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
            var f = child(frame(p, 0, 1), [0, 0, 0], e * (0.5 + w), 0, 0);
            pen.part(f, 'box', [0, 1.0, 0], [0.5, 2.3 - q * 0.12, 0.7], q % 2 ? GILL : '#ff5a98');
            pen.part(child(f, [0, 0, 0], Math.PI - e * 0.9, 0, 0), 'box', [0, 0.9, 0], [0.5, 1.9 - q * 0.1, 0.6], q % 2 ? '#d81f68' : GILL);
          }
        });
        // the lids
        var bl = mod(t + spec.p[0] * 0.01, 6.8), shut = bl < 0.34 ? Math.sin(bl / 0.34 * Math.PI) : 0;
        if (shut > 0.05) pen.part(frame([spec.p[0] + side * 3.3, 16.9 + 1.7 - 1.7 * shut, z0 + e * 11.8], 0, 1), 'box', [0, 0, 0], [0.8, 3.4 * shut, 3.5], AXOD);
        if (loose) pen.part(frame([spec.p[0] + side * 3.35, 16.9, z0 + e * 11.8], 0, 1), 'sph', [0, 0, 0], [0.8, 3.3, 3.3], GLOW, { a: 0.35 + 0.2 * Math.sin(t * 6), m: 'neon' });
      }
    });

    // ------------------------------------------------------------- the animals
    /* An axolotl of blocks, any size: broad head, small eyes, three gills a
       side, four short legs, a finned tail that swims.  ``o``: open (its
       mouth), hat, asleep. */
    var axolotl = function (pen, f, t, s, col, o) {
      o = o || {};
      var g = child(f, [0, 0, 0], 0, 0, 0, s), sw = o.swim === undefined ? 1 : o.swim, c = col || AXO, d = '#f58ab4';
      var bend = Math.sin(t * 3.2 * (0.6 + sw)) * 0.22 * sw;
      var H = child(g, [0, 0, 1.7], 0, -bend * 0.7, 0);
      pen.part(H, 'box', [0, 0.1, 0.9], [2.5, 1.25, 1.9], c, { dec: 'xo_axo', dw: 1 });
      pen.part(H, 'box', [0, -0.15, 2.0], [2.0, 0.8, 0.5], c);
      pen.part(H, 'box', [0, -0.2, 2.27], [1.5, 0.12 + (o.open || 0) * 0.5, 0.05], AXOI);
      for (var e = -1; e <= 1; e += 2) {
        if (o.asleep) pen.part(H, 'box', [e * 0.95, 0.28, 1.87], [0.5, 0.08, 0.05], INK);
        else { pen.part(H, 'box', [e * 0.95, 0.35, 1.8], [0.42, 0.42, 0.2], INK); pen.part(H, 'box', [e * 0.95 - 0.08, 0.45, 1.91], [0.14, 0.14, 0.04], '#ffffff'); }
        for (var k = 0; k < 3; k++) {
          var a = 0.75 - k * 0.55 + Math.sin(t * 2.4 + k + e) * 0.16;
          pen.part(child(H, [e * 1.2, 0.35 - k * 0.24, 0.2], 0, e * 0.45, e * a), 'box', [e * 0.75, 0, 0], [1.5, 0.22, 0.24], GILL);
          pen.part(child(H, [e * 1.2, 0.35 - k * 0.24, 0.2], 0, e * 0.45, e * a), 'box', [e * 0.95, 0.2, 0], [0.9, 0.3, 0.12], '#ff7fae');
        }
        var st = Math.sin(t * 3 + (e > 0 ? 0 : 1.6)) * 0.4 * sw;
        pen.part(child(g, [e * 1.05, -0.3, 1.0], st, 0, -e * 0.9), 'box', [e * 0.1, -0.5, 0], [0.34, 1.1, 0.4], d);
        pen.part(child(g, [e * 0.95, -0.3, -1.5], -st, 0, -e * 0.9), 'box', [e * 0.1, -0.5, 0], [0.34, 1.1, 0.4], d);
      }
      pen.part(g, 'box', [0, 0, 0.7], [2.0, 1.2, 2.2], c, { dec: 'xo_axo', dw: 1 });
      pen.part(child(g, [0, 0, -0.4], 0, bend * 0.4, 0), 'box', [0, -0.05, -0.8], [1.8, 1.1, 2.0], c);
      var T1 = child(g, [0, 0, -2.0], 0, bend, 0);
      pen.part(T1, 'box', [0, 0, -0.8], [1.2, 0.95, 2.0], c); pen.part(T1, 'box', [0, 0.62, -0.6], [0.16, 0.7, 2.6], d);
      var T2 = child(T1, [0, 0, -1.6], 0, bend * 1.3, 0);
      pen.part(T2, 'box', [0, 0, -0.9], [0.7, 0.8, 2.0], c); pen.part(T2, 'box', [0, 0.1, -1.1], [0.14, 1.7, 2.8], d);
      if (o.hat) { pen.part(H, 'cyl', [0, 0.82, 0.8], [3.4, 0.14, 3.4], '#5cb03c'); pen.part(H, 'cyl', [0.2, 1.05, 0.6], [1.2, 0.5, 1.2], PINK); }
      return H;
    };
    /* A few of them about in a stretch of water (``r`` round p): gliding
       just under, coming up for a gulp and a look at you. */
    reg('xo_axolotls', function (spec, ctx) {
      var n = spec.n || 2, R = spec.r || 8, seed = spec.seed || 0, plop = 0;
      return {
        radius: R + 20, blocks: true,
        draw: function (pen, t) {
          if (far(pen, spec.p) > 170) return;
          for (var i = 0; i < n; i++) {
            var w = 0.16 + 0.05 * hash(i + seed), a = t * w + i * TAU / n + seed, ex = spec.rx || R, ez = spec.rz || R * 0.5;
            var x = spec.p[0] + Math.sin(a) * ex, z = spec.p[2] + Math.cos(a) * ez;
            var yaw = Math.atan2(Math.cos(a) * ex, -Math.sin(a) * ez);
            var c = mod(t * 0.09 + i * 0.37 + seed * 0.2, 1), up = c > 0.7 && c < 0.86 ? Math.sin((c - 0.7) / 0.16 * Math.PI) : 0;
            var s = (spec.s || 0.8) * (0.85 + 0.3 * hash(i * 3 + seed));
            var f = child(frame([x, spec.p[1] - 0.55 * s + up * 0.75 * s, z], yaw, 1), [0, 0, 0], -up * 0.35, 0, 0);
            axolotl(pen, f, t + i, s, i % 3 === 2 ? '#ffd9b0' : (i % 3 === 1 ? '#f4c6ff' : AXO), { open: up > 0.6 ? 1 : 0, hat: spec.hat && i === 0 });
            if (up > 0.02) pen.part(frame([x, WATER + 0.06, z], 0, 1), 'torus', [0, 0, 0], [(2 + (1 - up) * 6) * s, 0.2, (2 + (1 - up) * 6) * s], '#eafffc', { a: 0.5 * up });
            if (up > 0.9 && t - plop > 1.2 && near(ctx, spec.p, 40) && ctx.sound) { plop = t; ctx.sound('pb_xochi_gulp', [x, WATER, z], 0.5); }
          }
        }
      };
    });
    /* Butterflies: wings printed on a slip that opens and shuts.  A river of
       them goes from the one old tree to the other and back. */
    reg('xo_butterflies', function (spec) {
      var n = spec.n || 26, a = spec.p, b = spec.q || spec.p, R = spec.r || 4, seed = spec.seed || 0;
      var mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], span = Math.hypot(b[0] - a[0], b[2] - a[2]);
      return {
        radius: span / 2 + R + 10, at: mid,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var h1 = hash(i * 3 + seed), h2 = hash(i * 7 + seed), h3 = hash(i * 13 + seed);
            var u = mod(t * (0.012 + h1 * 0.006) + h2, 2), k = u < 1 ? u : 2 - u;
            var x = lerp(a[0], b[0], k) + Math.sin(t * 0.9 + i * 2.3) * R * (0.4 + h3), y = lerp(a[1], b[1], k) + Math.sin(k * Math.PI) * (spec.arc || 0) + Math.sin(t * 1.7 + i) * 1.3 + (h1 - 0.5) * R;
            var z = lerp(a[2], b[2], k) + Math.cos(t * 0.8 + i * 1.7) * R * (0.4 + h2);
            if (far(pen, [x, y, z]) > 130) continue;
            var fl = Math.abs(Math.cos(t * (9 + h2 * 4) + i)), s = 0.9 + h3 * 0.5, yaw = (span > 1 ? Math.atan2(b[0] - a[0], b[2] - a[2]) + (u < 1 ? 0 : Math.PI) : t * 0.7 + i) + Math.sin(t + i) * 0.8;
            pen.part(child(frame([x, y, z], yaw + Math.PI, 1), [0, 0, 0], -0.4, 0, 0), 'box', [0, 0, 0], [s * (0.18 + fl), 0.02, s], '#ffffff', STICK('xo_wings'));
          }
        }
      };
    });
    /* A hummingbird: a jewel of blocks, its wings a blur, holding still at
       one flower and gone to the next. */
    var hummer = function (pen, p, yaw, t, c) {
      var f = child(frame(p, yaw, 1), [0, 0, 0], -0.5, 0, 0);
      pen.part(f, 'box', [0, 0, 0], [0.42, 0.4, 0.8], c[0]); pen.part(f, 'box', [0, 0.2, 0.52], [0.36, 0.36, 0.38], c[1]); pen.part(f, 'box', [0, 0.02, 0.4], [0.3, 0.2, 0.3], MAG);
      pen.part(f, 'box', [0, 0.2, 1.0], [0.06, 0.06, 0.7], INK); pen.part(f, 'box', [0, -0.05, -0.6], [0.3, 0.08, 0.6], c[0], { rx: 0.5 });
      var w = Math.sin(t * 60) * 0.9;
      pen.part(child(f, [0.2, 0.15, 0], 0, 0, w), 'box', [0.55, 0, 0], [1.0, 0.04, 0.42], '#d8fff4', { a: 0.6 }); pen.part(child(f, [-0.2, 0.15, 0], 0, 0, -w), 'box', [-0.55, 0, 0], [1.0, 0.04, 0.42], '#d8fff4', { a: 0.6 });
    };
    reg('xo_hummers', function (spec) {
      var spots = pointsOf(spec), n = spec.n || 2;
      return {
        radius: 40, blocks: true,
        draw: function (pen, t) {
          if (far(pen, spec.p) > 100) return;
          for (var i = 0; i < n; i++) {
            var T0 = 2.6, k = Math.floor(t / T0 + i * 0.6), u = mod(t / T0 + i * 0.6, 1), A = spots[mod(k * 5 + i * 3, spots.length)], B = spots[mod((k + 1) * 5 + i * 3, spots.length)];
            var g = smooth((u - 0.72) / 0.28), p = [lerp(A[0], B[0], g), lerp(A[1], B[1], g) + Math.sin(g * Math.PI) * 1.4 + Math.sin(t * 5 + i) * 0.12, lerp(A[2], B[2], g)];
            hummer(pen, p, g > 0 && g < 1 ? facing(A, B) : i * 2.1 + k, t, [['#12a878', '#1fd0a0'], ['#1f7fd0', '#5ab8ff'], [VIOLET, '#c884ff']][i % 3]);
          }
        }
      };
    });
    var bee = function (pen, p, yaw, t) {
      var f = frame(p, yaw, 1);
      pen.part(f, 'box', [0, 0, 0], [0.32, 0.3, 0.46], '#ffc928'); pen.part(f, 'box', [0, 0, -0.06], [0.34, 0.32, 0.12], INK); pen.part(f, 'box', [0, 0, 0.3], [0.24, 0.24, 0.14], INK);
      pen.part(f, 'box', [0, 0.22, 0], [0.8, 0.03, 0.24], '#ffffff', { a: 0.6, rz: Math.sin(t * 50) * 0.5 });
    };
    var swarm = function (pen, c, r, n, t, seed) {
      for (var i = 0; i < n; i++) {
        var a = t * (1.1 + hash(i + seed)) + i * 2.4, b = t * 0.8 + i * 1.3;
        var p = [c[0] + Math.sin(a) * r * (0.3 + 0.7 * hash(i * 3 + seed)), c[1] + Math.sin(b * 1.7) * r * 0.3, c[2] + Math.cos(a * 0.8) * r * (0.3 + 0.7 * hash(i * 5 + seed))];
        bee(pen, p, a + Math.PI / 2, t);
      }
    };
    still('xo_bees', 20, function (pen, t, spec) { if (far(pen, spec.p) < 80) swarm(pen, spec.p, spec.r || 3, spec.n || 8, t, spec.seed || 0); });
    /* Frogs on the pads: sit, blow up their throats, and hop to the next. */
    reg('xo_frogs', function (spec, ctx) {
      var pads = pointsOf(spec), n = Math.min(spec.n || 5, pads.length), croak = 0;
      return {
        radius: 45, blocks: true,
        draw: function (pen, t) {
          if (far(pen, spec.p) > 120 || !pads.length) return;
          for (var i = 0; i < n; i++) {
            var T0 = 3.4 + hash(i) * 2.4, k = Math.floor(t / T0 + i * 0.3), u = mod(t / T0 + i * 0.3, 1);
            var A = pads[mod(i * 3 + k, pads.length)], B = pads[mod(i * 3 + k + 1, pads.length)], d = Math.hypot(A[0] - B[0], A[2] - B[2]);
            var g = d < 14 ? clamp((u - 0.86) / 0.14, 0, 1) : 0;
            if (d >= 14 && u > 0.5) B = A;
            var p = [lerp(A[0], B[0], g), lerp(A[1], B[1], g) + Math.sin(g * Math.PI) * 2.6, lerp(A[2], B[2], g)], f = frame(p, g > 0 ? facing(A, B) : i * 1.9 + k, 1), c = ['#3fbf3a', '#58d048', '#2fa86a'][i % 3];
            pen.part(f, 'box', [0, 0.45, 0], [1.1, 0.7, 1.3], c, { rx: -0.25 }); pen.part(f, 'box', [0, 0.8, 0.6], [1.0, 0.5, 0.7], c);
            var puff = g === 0 ? Math.max(0, Math.sin(t * 5 + i * 2)) * (Math.sin(t * 0.6 + i) > 0.4 ? 1 : 0) : 0;
            pen.part(f, 'box', [0, 0.5, 0.8], [0.8 + puff * 0.4, 0.4 + puff * 0.35, 0.4 + puff * 0.4], '#f4f0a0');
            for (var e = -1; e <= 1; e += 2) {
              pen.part(f, 'box', [e * 0.36, 1.12, 0.7], [0.34, 0.34, 0.34], c); pen.part(f, 'box', [e * 0.36, 1.14, 0.88], [0.2, 0.2, 0.06], INK);
              pen.part(f, 'box', [e * 0.68, 0.3 - g * 0.1, -0.35 - Math.sin(g * Math.PI) * 0.7], [0.3, 0.5, 0.9 + Math.sin(g * Math.PI)], c); pen.part(f, 'box', [e * 0.5, 0.2, 0.55], [0.22, 0.44, 0.3], c);
            }
            if (puff > 0.9 && t - croak > 2.2 && near(ctx, spec.p, 40) && ctx.sound) { croak = t; ctx.sound('pb_xochi_croak', p, 0.4); }
          }
        }
      };
    });
    /* The birds, from the shared fauna: a heron stalking the marsh, ducks
       in line, egrets over the lake. */
    var FA = global.Fauna;
    reg('xo_heron', function (spec) {
      if (!FA || !FA.bird || !FA.BIRD.heron) return null;
      var A = FA.bird('heron', 3), S = FA.state(spec.p, 0, 3), st = 0;
      return { radius: 20, blocks: true, draw: function (pen, t) {
        if (far(pen, spec.p) > 130) return;
        var c = mod(t, 16), k = c < 5 ? c / 5 : (c < 8 ? 1 : (c < 13 ? 1 - (c - 8) / 5 : 0)), x = spec.p[0] + (k - 0.5) * (spec.r || 6);
        FA.place(A, S, [x, spec.p[1], spec.p[2] + Math.sin(k * 3) * 0.8], t, 'stand', { peck: c > 6.4 && c < 7.0 ? 1 : 0, look: Math.sin(t * 0.5) * 0.7, oneLeg: c > 13 });
        FA.draw(pen, A, S, t, FA.lod(pen, spec.p)); st = k;
      } };
    });
    reg('xo_ducks', function (spec) {
      if (!FA || !FA.bird || !FA.BIRD.duck) return null;
      var n = spec.n || 5, D = [];
      for (var i = 0; i < n; i++) D.push([FA.bird('duck', i + (spec.seed || 0)), FA.state(spec.p, 0, i)]);
      return { radius: 40, blocks: true, draw: function (pen, t) {
        if (far(pen, spec.p) > 130) return;
        D.forEach(function (d, i) {
          var a = t * 0.13 + (spec.seed || 0) - i * 0.17, rx = spec.rx || 10, rz = spec.rz || 5;
          FA.place(d[0], d[1], [spec.p[0] + Math.sin(a) * rx, spec.p[1] - 0.15, spec.p[2] + Math.sin(a * 2) * rz], t, 'swim', { tailUp: Math.sin(t * 0.4 + i) > 0.96 ? 1 : 0 });
          FA.draw(pen, d[0], d[1], t, FA.lod(pen, spec.p));
        });
      } };
    });
    reg('xo_egrets', function (spec) {
      if (!FA || !FA.bird) return null;
      var kind = FA.BIRD.egret ? 'egret' : (FA.BIRD.heron ? 'heron' : 'gull'), n = spec.n || 6, D = [];
      for (var i = 0; i < n; i++) D.push([FA.bird(kind, i + 9), FA.state(spec.p, 0, i)]);
      return { radius: (spec.r || 120) + 40, blocks: true, draw: function (pen, t) {
        D.forEach(function (d, i) {
          var a = t * 0.05 + (spec.seed || 0) - i * 0.055 * (i % 2 ? 1 : 0.9), r = (spec.r || 120) + (i % 2 ? 7 : -7) * Math.ceil(i / 2);
          var p = [spec.p[0] + Math.sin(a) * r, spec.p[1] + Math.sin(a * 3) * 5, spec.p[2] + Math.cos(a) * r * 0.7];
          FA.place(d[0], d[1], p, t, 'fly', {}); FA.draw(pen, d[0], d[1], t, FA.lod(pen, p));
        });
      } };
    });
    /* A dog with no hair and a great deal of dignity, going its rounds:
       trot, stop, look at you, trot on. */
    reg('xo_dog', function (spec) {
      var pts = pointsOf(spec), L = [0], tot = 0, last = null, w = 0, yaw = 0, here = null;
      for (var i = 0; i < pts.length; i++) { var a = pts[i], b = pts[(i + 1) % pts.length]; tot += Math.hypot(b[0] - a[0], b[2] - a[2]); L.push(tot); }
      return { radius: 60, blocks: true, draw: function (pen, t, ctx) {
        if (far(pen, spec.p) > 150) return;
        var dt = last === null ? 0 : clamp(t - last, 0, 0.1); last = t;
        var who = nearest(ctx, here || spec.p, 9), stop = who || mod(t, 17) < 4;
        if (!stop) w += dt * 4.6;
        var s = mod(w + (spec.seed || 0) * 20, tot), k = 0; while (k < pts.length - 1 && L[k + 1] < s) k++;
        var A = pts[k], B = pts[(k + 1) % pts.length], u = (s - L[k]) / Math.max(0.01, L[k + 1] - L[k]);
        var p = [lerp(A[0], B[0], u), lerp(A[1], B[1], u), lerp(A[2], B[2], u)]; here = p;
        yaw += wrapA(facing(A, B) - yaw) * Math.min(1, dt * 5);
        var f = frame(p, yaw, 1), c = '#4a4450', step = w * 2.2, look = who ? clamp(wrapA(facing(p, who.pos) - yaw), -1.2, 1.2) : Math.sin(t * 0.7) * 0.4;
        pen.part(f, 'box', [0, 1.55, 0], [0.75, 0.85, 2.0], c); pen.part(f, 'box', [0, 1.75, 0.75], [0.8, 0.95, 0.7], '#554e5c');
        var h = child(f, [0, 2.2, 1.0], -0.1, look, 0);
        pen.part(h, 'box', [0, 0.35, 0.15], [0.42, 1.0, 0.42], c, { rx: 0.4 }); pen.part(h, 'box', [0, 0.95, 0.5], [0.58, 0.56, 0.75], c); pen.part(h, 'box', [0, 0.84, 1.05], [0.32, 0.3, 0.6], '#554e5c'); pen.part(h, 'box', [0, 0.92, 1.36], [0.2, 0.16, 0.08], INK);
        for (var e = -1; e <= 1; e += 2) {
          pen.part(h, 'box', [e * 0.24, 1.55, 0.36], [0.16, 0.8, 0.34], c, { rz: -e * 0.2 }); pen.part(h, 'box', [e * 0.2, 1.05, 0.89], [0.12, 0.12, 0.04], SUN);
          for (var q = -1; q <= 1; q += 2) { var a2 = stop ? 0 : Math.sin(step + (e * q > 0 ? 0 : Math.PI)) * 0.5; pen.part(child(f, [e * 0.26, 1.25, q * 0.75], a2, 0, 0), 'box', [0, -0.62, 0], [0.22, 1.26, 0.26], c); }
        }
        pen.part(f, 'box', [0, 2.0, 0.95], [0.84, 0.22, 0.5], CORAL); pen.part(f, 'box', [0, 1.8, 1.24], [0.2, 0.24, 0.1], GOLD);
        pen.part(child(f, [0, 1.8, -0.95], 0.9 + Math.sin(t * (who ? 14 : 5)) * 0.2, Math.sin(t * (who ? 14 : 5)) * 0.4, 0), 'box', [0, 0, -0.55], [0.12, 0.12, 1.1], c);
      } };
    });
    /* A cat on a roof: washes, stretches, watches the birds. */
    still('xo_cat', 10, function (pen, t, spec, ctx) {
      if (far(pen, spec.p) > 100) return;
      var f = frame(spec.p, (spec.yaw || 0) + Math.sin(t * 0.2) * 0.4, 1), c = spec.colour || '#f4a030', who = nearest(ctx, spec.p, 26), wash = !who && mod(t, 12) < 5;
      pen.part(f, 'box', [0, 0.55, 0], [0.7, 0.9, 1.1], c); pen.part(f, 'box', [0, 0.5, 0.45], [0.5, 0.7, 0.3], '#fff2dc');
      var h = child(f, [0, 1.15, 0.4], wash ? 0.4 + Math.sin(t * 7) * 0.15 : 0, who ? clamp(wrapA(facing(spec.p, who.pos) - (spec.yaw || 0)), -1.3, 1.3) : 0, 0);
      pen.part(h, 'box', [0, 0.25, 0.05], [0.72, 0.6, 0.62], c);
      for (var e = -1; e <= 1; e += 2) { pen.part(h, 'box', [e * 0.24, 0.65, 0], [0.18, 0.26, 0.12], c); pen.part(h, 'box', [e * 0.18, 0.3, 0.38], [0.12, 0.14, 0.03], '#2a8a4a'); pen.part(f, 'box', [e * 0.2, wash && e > 0 ? 0.9 + Math.sin(t * 7) * 0.12 : 0.18, 0.62], [0.2, 0.36, 0.24], c); }
      pen.part(child(f, [0, 0.3, -0.5], 0, Math.sin(t * 1.3) * 0.8, 0), 'box', [0, 0, -0.6], [0.16, 0.16, 1.2], c);
    });
    // -------------------------------------------------------------- the people
    /* A feast hat of straw: a wide brim turned up at its edge, a tall crown,
       a band. */
    var sombrero = function (c, band) {
      return function (pen, f) {
        pen.part(f, 'cyl', [0, -0.14, 0], [3.3, 0.12, 3.3], c);
        if (pen.near !== false) pen.part(f, 'torus', [0, -0.06, 0], [3.5, 0.9, 3.5], band);
        pen.part(f, 'cyl', [0, 0.06, 0], [1.66, 0.4, 1.6], band);
        pen.part(f, 'cone', [0, 0.7, 0], [1.6, 1.6, 1.54], c);
      };
    };
    var HATLIST = [sombrero('#f0d890', '#e32a82'), 'sunhat', sombrero('#e8c878', '#17bfae'), 'bandana', sombrero('#f4e2ac', '#ff7a1c'), 'headband', sombrero('#dcb866', '#8a3fd6')];
    var KITS = [['apron'], [{ k: 'scarf', c: MAG }], [{ k: 'neckerchief', c: '#e0261c' }], [{ k: 'apron', c: TURQ }], [{ k: 'scarf', c: SUN }], [{ k: 'neckerchief', c: TURQ }]];
    var look = function (k) { return { hat: HATLIST[mod(k, HATLIST.length)], kit: KITS[mod(k * 5 + 1, KITS.length)], hatColour: [CORAL, SUN, TURQ, MAG][mod(k, 4)] }; };
    /* Turning to whoever comes close: how far round, from ``yaw``. */
    var greet = function (ctx, p, yaw, r) {
      var w = nearest(ctx, p, r || 9);
      return w ? clamp(wrapA(facing(p, w.pos) - yaw), -1.25, 1.25) : null;
    };

    /* The ball game: three a side, no hands -- the ball goes from hip to hip
       on the beat, and one shot in nine is a try at the ring. */
    var BEAT = 1.35;
    var gameHit = function (n, W) {
      var side = mod(n, 2) ? 1 : -1, who = Math.floor(hash(mod(n, 9973)) * 3);
      return { side: side, who: who, x: side * (3.6 + who * 5.2 + hash(mod(n * 3, 7919)) * 1.6), z: (hash(mod(n * 7, 6451)) - 0.5) * 2 * W * 0.8, ring: mod(n, 9) === 8 };
    };
    reg('xo_ballgame', function (spec, ctx) {
      var W = spec.wide || 4, ring = spec.ring || 6.6, beat = 0, burst = -99;
      return {
        radius: 34,
        update: function (dt, t) {
          var n = Math.floor(t / BEAT);
          if (n === beat) return;
          beat = n;
          var h = gameHit(n, W);
          if (gameHit(n - 1, W).ring) burst = t;
          if (!near(ctx, spec.p, 58) || !ctx.sound) return;
          ctx.sound('pb_xochi_ball', [spec.p[0] + h.x, spec.p[1] + 2, spec.p[2] + h.z], 0.5);
          if (burst === t) ctx.sound('pb_xochi_ole', spec.p, 0.55);
        },
        draw: function (pen, t) {
          if (far(pen, spec.p) > 210) return;
          var n = Math.floor(t / BEAT), u = t / BEAT - n, A = gameHit(n, W), B = gameHit(n + 1, W);
          var a = [spec.p[0] + A.x, spec.p[1] + 2.5, spec.p[2] + A.z], b = [spec.p[0] + B.x, spec.p[1] + 2.5, spec.p[2] + B.z], ball;
          if (A.ring) {
            // up through the ring on one bank, and down to the other side
            var rz = spec.p[2] + (mod(n, 18) === 8 ? 3.8 : -3.8), R = [spec.p[0], spec.p[1] + ring - 0.4, rz], q = u < 0.55 ? u / 0.55 : (u - 0.55) / 0.45;
            ball = u < 0.55 ? [lerp(a[0], R[0], q), lerp(a[1], R[1], q) + Math.sin(q * Math.PI) * 1.4, lerp(a[2], R[2], smooth(q * 1.25))]
                            : [lerp(R[0], b[0], q), lerp(R[1], b[1], q * q), lerp(R[2], b[2], q)];
          } else ball = [lerp(a[0], b[0], u), lerp(a[1], b[1], u) + Math.sin(u * Math.PI) * 3.4, lerp(a[2], b[2], u)];
          var bf = child(frame(ball, t * 3, 1), [0, 0, 0], t * 6, 0, 0);
          pen.part(bf, 'sph', [0, 0, 0], [1.3, 1.3, 1.3], '#35262a'); pen.part(bf, 'cyl', [0, 0, 0], [1.33, 0.2, 1.33], SUN);
          for (var s = -1; s <= 1; s += 2) for (var k = 0; k < 3; k++) {
            var home = [s * (4.6 + k * 5.2), (k % 2 ? 1 : -1) * W * 0.35 * s], w0 = A.side === s && A.who === k ? 1 - smooth(u * 1.5) : 0, w1 = B.side === s && B.who === k ? smooth((u - 0.1) / 0.75) : 0;
            var x = home[0] * (1 - w0 - w1) + A.x * w0 + B.x * w1 + s * 0.8 * (w0 + w1), z = home[1] * (1 - w0 - w1) + A.z * w0 + B.z * w1;
            var hit = Math.max(w0 > 0 ? 1 - u / 0.2 : 0, w1 > 0 ? 1 - (1 - u) / 0.16 : 0, 0), run = (w0 > 0.02 && w0 < 0.98) || (w1 > 0.02 && w1 < 0.98);
            var M = global.Mannequin; if (!M) return;
            var o = merge(run ? M.run(t * 11 + k, 0.5) : M.idle(t, k + s), { t: t, lean: 0.24, lk: 0.3, rk: 0.3, ll: -0.25, rl: -0.25, bob: -0.12 + hit * 0.7, twist: -hit * 0.9 * s, sway: hit * 0.3, lx: 0.5, rx: 0.5 },
                          { hat: plumes(s > 0 ? [TURQ, '#2a8ae8', GOLD] : [CORAL, MAG, GOLD], 5, 1.5), kit: [function (pen2, Bd, fr) { pen2.part(fr.pelvis, 'rbox', [0, 0.12, 0], [2.5, 0.75, 1.6], s > 0 ? '#1f7fd0' : '#c8302a'); }] });
            person(pen, frame([spec.p[0] + x, spec.p[1], spec.p[2] + z], Math.atan2(ball[0] - spec.p[0] - x, ball[2] - spec.p[2] - z), 1), o);
          }
          var e = t - burst;
          if (e >= 0 && e < 3) for (k = 0; k < 26; k++) {
            var ang = k * 2.4, d = 1 + e * (1.4 + hash(k) * 2);
            pen.part(child(frame([spec.p[0] + Math.cos(ang) * d, spec.p[1] + ring + 2 + e * 1.2 - e * e * 1.5 + hash(k * 3) * 2, spec.p[2] + Math.sin(ang) * d], t * 3 + k, 1), [0, 0, 0], t * 4 + k, 0, 0), 'box', [0, 0, 0], [0.4, 0.05, 0.3], [MARI, SUN, MAG][k % 3]);
          }
        }
      };
    });
    /* Whoever is watching from the steps: sat down, and up on their feet when
       the ball goes through the ring. */
    still('xo_fans', 40, function (pen, t, spec, ctx, st) {
      if (far(pen, spec.p) > 130) return;
      var M = global.Mannequin; if (!M) return;
      st.pts = st.pts || pointsOf(spec);
      var n = Math.floor(t / BEAT), since = 99;
      for (var b = 0; b < 4; b++) if (gameHit(n - b - 1, 4).ring) { since = t - (n - b) * BEAT; break; }
      st.pts.forEach(function (p, i) {
        var up = since < 4 ? Math.min(1, since * 4) * Math.min(1, (4 - since) * 2) : 0, face = p[2] > spec.p[2] ? Math.PI : 0;
        var o = merge(up > 0.4 ? M.cheer(t, i) : (i % 3 === 1 ? M.clap(t, i) : M.idle(t, i)), look(i + (spec.seed || 0)), { t: t, sit: 'chair', seat: 1.4, sitK: 1 - up });
        if (up <= 0.4) { o.turn = Math.sin(t * 0.5 + i) * 0.5; if (i % 4 === 2) { o.aimR = [-0.7, 1.7, 1.3]; o.hold = function (p2, h) { p2.part(h, 'cone', [0, 0.5, 0], [0.5, 0.9, 0.5], '#fff2d8', { rx: Math.PI }); p2.part(h, 'sph', [0, 1.05, 0], [0.7, 0.6, 0.7], [PINK, TURQ, SUN][i % 3]); }; } }
        person(pen, frame(p, face, 1), o);
      });
    });

    /* The feather dancers: a ring of eight round a drummer, stamping it out;
       every so often they all turn on the spot, plumes flying. */
    reg('xo_dancers', function (spec, ctx) {
      var R = spec.r || 7.4, beat = 0, cols = [[MAG, SUN, GOLD], [TURQ, '#2a8ae8', GOLD], [CORAL, SUN, GOLD], ['#3ac85a', TURQ, GOLD]];
      return {
        radius: 24,
        update: function (dt, t) {
          var n = Math.floor(t * 2.4);
          if (n === beat) return; beat = n;
          if (near(ctx, spec.p, 62) && ctx.sound) ctx.sound(n % 4 === 0 ? 'pb_xochi_drum' : (n % 4 === 2 ? 'pb_xochi_drum2' : 'pb_xochi_rattle'), spec.p, 0.55);
        },
        draw: function (pen, t) {
          var d = far(pen, spec.p); if (d > 230) return;
          var M = global.Mannequin; if (!M) return;
          var n = d < 90 ? 8 : 5, c = mod(t, 16), spin = c > 12.4 && c < 15.6 ? smooth((c - 12.4) / 3.2) * TAU * 2 : 0, w = t * 0.28;
          for (var i = 0; i < n; i++) {
            var a = w + i * TAU / n, inn = Math.sin(t * 1.2) * 0.9, x = spec.p[0] + Math.sin(a) * (R + inn), z = spec.p[2] + Math.cos(a) * (R + inn), st = t * 2.4 * Math.PI + i;
            var o = merge(M.walk(st, 0.42), { t: t, bob: Math.abs(Math.sin(st)) * 0.4, la: -1.3 - Math.sin(t * 2.4 + i) * 0.7, lx: 0.55, ra: -1.9 + Math.sin(t * 2.4 + i) * 0.5, rx: 0.5, nod: -0.08,
                          hat: plumes(cols[i % 4], 7, 2.4), kit: d < 70 ? [{ k: 'armband', c: GOLD }, { k: 'neckerchief', c: cols[i % 4][0] }] : [],
                          hold: function (p2, h) { p2.part(h, 'cyl', [0, 0.35, 0], [0.12, 0.9, 0.12], WOODC); p2.part(h, 'sph', [0, 0.95, 0], [0.62, 0.72, 0.62], CORAL); } });
            person(pen, frame([x, spec.p[1], z], a + Math.PI / 2 + spin, 1), o);
          }
          // the drummer and the tall drum
          var f = frame(spec.p, t * 0.1, 1), hitL = Math.max(0, Math.sin(t * 2.4 * Math.PI)), hitR = Math.max(0, -Math.sin(t * 2.4 * Math.PI));
          pen.part(f, 'cyl', [0, 1.5, 1.7], [1.7, 3.0, 1.7], '#8a4a24'); pen.part(f, 'cyl', [0, 3.04, 1.7], [1.9, 0.18, 1.9], '#f4e2ac');
          pen.part(f, 'cyl', [0, 1.6, 1.7], [1.76, 0.4, 1.76], SUN); pen.part(f, 'cyl', [0, 0.8, 1.7], [1.76, 0.3, 1.76], MAG); pen.part(f, 'cyl', [0, 2.4, 1.7], [1.76, 0.3, 1.76], TURQ);
          person(pen, f, merge(M.idle(t, 1), { t: t, aimL: [0.55, 1.2 + hitL * 0.9, 1.6], aimR: [-0.55, 1.2 + hitR * 0.9, 1.6], nod: 0.15 + 0.1 * hitL, hat: plumes([SUN, CORAL, GOLD], 7, 2.0), kit: [{ k: 'neckerchief', c: MAG }] }));
        }
      };
    });
    /* The ribbon dance: eight round a pole, each with the end of a ribbon,
       half of them going one way and half the other, in and out, so the
       ribbons plait down the pole -- and back again.  A marimba plays. */
    reg('xo_marimba', function (spec, ctx) {
      var R = spec.r || 7.4, beat = 0, RIB = [MAG, SUN, TURQ, CORAL, VIOLET, '#3ac85a', PINK, '#2a8ae8'], TOP = 11.5;
      return {
        radius: 26,
        update: function (dt, t) {
          var n = Math.floor(t / 3.2);
          if (n === beat) return; beat = n;
          if (near(ctx, spec.p, 62) && ctx.sound) ctx.sound('pb_xochi_marimba' + mod(n, 2), spec.p, 0.6);
        },
        draw: function (pen, t) {
          var d = far(pen, spec.p); if (d > 230) return;
          var M = global.Mannequin; if (!M) return;
          var T0 = 56, c = mod(t, T0) / T0, back = c > 0.5, k = back ? 1 - (c - 0.5) * 2 : c * 2, w = k * 2.6 * TAU, plait = k * 5.0;
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'cyl', [0, TOP / 2, 0], [0.5, TOP, 0.5], '#fff2d8'); pen.part(f, 'cyl', [0, 0.4, 0], [2.4, 0.8, 2.4], CORAL);
          pen.part(f, 'sph', [0, TOP + 0.5, 0], [1.5, 1.2, 1.5], MARI); pen.part(f, 'sph', [0, TOP + 1.1, 0], [0.9, 0.7, 0.9], MAG);
          var rows = Math.floor(plait / 0.5);
          for (var q = 0; q < rows; q++) pen.part(child(f, [0, TOP - 0.3 - q * 0.5, 0], 0, q * 0.78, 0), 'cyl', [0, 0, 0], [0.74, 0.44, 0.74], RIB[q % 8]);
          var y = spec.p[1] + TOP - 0.2 - plait;
          for (var i = 0; i < 8; i++) {
            var dir = i % 2 ? 1 : -1, a = i * TAU / 8 + dir * w, r = R - 0.6 + Math.sin(w * 4 + (i % 2) * Math.PI) * 1.0;
            var p = [spec.p[0] + Math.sin(a) * r, spec.p[1], spec.p[2] + Math.cos(a) * r], yaw = a + (dir * (back ? -1 : 1)) * Math.PI / 2;
            var fr = person(pen, frame(p, yaw, 1), merge(M.walk(t * 7 + i, 0.4), look(i + 1), { t: t, bob: Math.abs(Math.sin(t * 7 + i)) * 0.25, ra: -2.4, rx: 0.2, la: -2.2, lx: 0.3, nod: -0.2 }));
            if (!fr) continue;
            var h = point(fr.hand.r, [0, 0.1, 0]), e = [spec.p[0] + Math.sin(a) * 0.3, y, spec.p[2] + Math.cos(a) * 0.3], m = [(h[0] + e[0]) / 2, (h[1] + e[1]) / 2 - 0.45 + Math.sin(t * 2 + i) * 0.12, (h[2] + e[2]) / 2];
            pen.rod(h, m, 0.24, RIB[i], null, 'box'); pen.rod(m, e, 0.24, RIB[i], null, 'box');
          }
          // the marimba, its two players going at it
          var mf = frame([spec.p[0], spec.p[1], spec.p[2] + R + 2.0], Math.PI, 1);
          for (i = 0; i < 11; i++) { pen.part(mf, 'box', [-2.7 + i * 0.54, 2.45, 0.1], [0.46, 0.12, 1.7 - i * 0.07], i % 2 ? '#c8703a' : '#e8a05a'); if (d < 60) pen.part(mf, 'cyl', [-2.7 + i * 0.54, 1.75 + i * 0.04, 0.1], [0.36, 1.2 - i * 0.08, 0.36], GOLD); }
          for (var s = -1; s <= 1; s += 2) { pen.part(mf, 'box', [s * 3.0, 1.2, 0.1], [0.2, 2.4, 1.6], WOODC); }
          for (s = -1; s <= 1; s += 2) {
            var hL = Math.max(0, Math.sin(t * 9 + s)), hR = Math.max(0, -Math.sin(t * 9 + s));
            person(pen, child(mf, [s * 1.4, 0, -1.7], 0, 0, 0), merge(M.idle(t, s + 3), { t: t, aimL: [0.5 + Math.sin(t * 1.7) * 0.3, 0.75 + hL * 0.5, 1.7], aimR: [-0.5 + Math.sin(t * 1.3) * 0.3, 0.75 + hR * 0.5, 1.7], nod: 0.2, sway: Math.sin(t * 2.2) * 0.06,
                           hat: s > 0 ? sombrero('#f0d890', TURQ) : sombrero('#e8c878', MAG),
                           hold: MALLET, holdL: MALLET }));
          }
        }
      };
    });
    var WOODC = '#8a5530';
    var MALLET = function (pen, h) { pen.part(h, 'cyl', [0, 0.1, 0.6], [0.09, 1.2, 0.09], '#f4e2ac', { rx: Math.PI / 2 }); pen.part(h, 'sph', [0, 0.1, 1.2], [0.3, 0.3, 0.3], CORAL); };

    /* The band on the landing's stage, the Smiling Axolotls: a trumpet, a
       guitar, a great fat bass, maracas -- and the hats. */
    reg('xo_band', function (spec, ctx) {
      var beat = 0;
      return {
        radius: 24,
        update: function (dt, t) {
          var n = Math.floor(t / 3.6);
          if (n === beat) return; beat = n;
          if (near(ctx, spec.p, 74) && ctx.sound) ctx.sound('pb_xochi_band' + mod(n, 3), spec.p, 0.7);
        },
        draw: function (pen, t) {
          if (far(pen, spec.p) > 200) return;
          var M = global.Mannequin; if (!M) return;
          var F = frame(spec.p, spec.yaw || 0, 1), hop = Math.abs(Math.sin(t * 4.36)) * 0.16;
          var who = [[-4.6, 0.4, 'guitar', '#c8703a'], [-1.6, 1.4, 'trumpet'], [1.6, 1.4, 'maracas'], [4.6, 0.4, 'guitar', '#7a3f1c']];
          who.forEach(function (w, i) {
            var f = child(F, [w[0], 0, w[1]], 0, -w[0] * 0.06, 0), o = merge(M.idle(t, i), { t: t, seed: i, hat: axoHat, bob: hop, sway: Math.sin(t * 2.18 + i) * 0.07, kit: [{ k: 'scarf', c: [MAG, TURQ, SUN, CORAL][i] }] });
            if (w[2] === 'guitar') { o.play = 'guitar'; o.playColour = w[3]; }
            else if (w[2] === 'trumpet') {
              o.aimR = [-0.2, 2.5, 1.7]; o.aimL = [0.25, 2.5, 1.7]; o.nod = -0.25 - hop;
              o.hold = function (p2, h) { p2.part(h, 'cyl', [0.2, 0.05, 0.4], [0.16, 2.4, 0.16], GOLD, { rx: Math.PI / 2, m: 'metal' }); p2.part(h, 'cone', [0.2, 0.05, 1.7], [0.95, 0.8, 0.95], GOLD, { rx: -Math.PI / 2, m: 'metal' }); for (var q = 0; q < 3; q++) p2.part(h, 'cyl', [0.2, 0.28, 0.1 + q * 0.24], [0.13, 0.4, 0.13], '#fff2d8'); };
            } else {
              var a = Math.sin(t * 17.4) * 0.3; o.la = -1.5 + a; o.ra = -1.5 - a; o.lx = 0.3; o.rx = 0.3;
              var mar = function (p2, h, oo, sd) { p2.part(h, 'cyl', [0, 0.35, 0.1], [0.12, 0.9, 0.12], WOODC); p2.part(h, 'sph', [0, 0.95, 0.15], [0.66, 0.8, 0.66], sd > 0 ? MAG : SUN); };
              o.hold = mar; o.holdL = mar;
            }
            person(pen, f, o);
          });
          // notes going up
          for (var k = 0; k < 5; k++) {
            var u = mod(t * 0.22 + k / 5, 1), p = point(F, [Math.sin(k * 2.2) * 4.5 + Math.sin(t + k) * 0.6, 6 + u * 9, 1.4 + Math.cos(k) * 1.5]), nf = child(frame(p, (spec.yaw || 0) + Math.sin(t + k) * 0.4, 1), [0, 0, 0], 0, 0, Math.sin(t * 2 + k) * 0.2), c = [MAG, SUN, TURQ, CORAL, VIOLET][k];
            if (u > 0.92) continue;
            pen.part(nf, 'sph', [0, 0, 0], [0.6, 0.45, 0.3], c); pen.part(nf, 'box', [0.26, 0.6, 0], [0.1, 1.2, 0.1], c); pen.part(nf, 'box', [0.45, 1.1, 0], [0.42, 0.2, 0.1], c);
          }
        }
      };
    });

    // -------------------------------------------------------------- the trades
    /* Chips, sparks, scraps: small things flying off somebody's work. */
    var chips = function (pen, p, t, rate, n, cols, o) {
      o = o || {};
      var k0 = Math.floor(t * rate), u0 = t * rate - k0;
      for (var i = 0; i < n; i++) {
        var s = mod(k0, 4096) * 17 + i, a = hash(s) * TAU, v = 0.8 + hash(s + 0.5) * 1.6, T = u0 / rate;
        pen.part(child(frame([p[0] + Math.cos(a) * v * T, p[1] + (1.6 + hash(s + 0.7)) * T * (o.up || 1) - 4.5 * T * T, p[2] + Math.sin(a) * v * T], a, 1), [0, 0, 0], T * 8, 0, T * 5), 'box', [0, 0, 0], o.size || [0.16, 0.05, 0.12], cols[i % cols.length], { m: o.m });
      }
    };
    still('xo_knapper', 14, function (pen, t, spec, ctx) {
      if (far(pen, spec.p) > 80) return;
      var f = frame(spec.p, spec.yaw || 0, 1), b = (spec.bench || 2.1) + 0.02, k = Math.pow(Math.max(0, Math.sin(t * 4.4)), 0.7), g = greet(ctx, spec.p, spec.yaw || 0, 7);
      person(pen, f, merge(idle(t, 4), { t: t, lean: 0.22, nod: 0.3, turn: g || 0, aimL: [0.45, 0.55, 1.7], aimR: [-0.35, 0.75 + k * 1.5, 1.6], hat: 'bandana', hatColour: TURQ, kit: [{ k: 'apron', c: '#6e4224' }],
        hold: function (p2, h) { p2.part(h, 'sph', [0, 0, 0.3], [0.66, 0.5, 0.66], '#a89c94'); } }));
      pen.part(f, 'gem', [0.35, b + 0.5, 1.9], [0.8, 1.2, 0.8], '#1b1824', { m: 'metal', rz: 0.4 });
      chips(pen, point(f, [0.2, b + 0.7, 1.9]), t, 0.7, 6, ['#1b1824', '#4a4670', '#7fe6dc'], { size: [0.2, 0.06, 0.12], m: 'metal' });
    });
    still('xo_grinder', 14, function (pen, t, spec, ctx) {
      if (far(pen, spec.p) > 80) return;
      var r = spec.r || 1.6, f = frame(spec.p, 0, 1), w = child(f, [0, 0, 0], -t * 6, 0, 0);
      pen.part(w, 'cyl', [0, 0, 0], [r * 2, 0.7, r * 2], '#a89c94', { rz: Math.PI / 2 }); pen.part(w, 'cyl', [0, 0, 0], [r * 1.2, 0.76, r * 1.2], '#c8beb4', { rz: Math.PI / 2 });
      pen.part(w, 'box', [0, r * 0.7, 0], [0.8, 0.5, 0.2], CORAL); pen.part(f, 'cyl', [0, 0, 0], [0.34, 2.3, 0.34], '#5d5862', { rz: Math.PI / 2 });
      var pf = child(f, [0, -2.7, 3.2], 0, Math.PI, 0), press = Math.sin(t * 0.9) > -0.5;
      person(pen, pf, merge(idle(t, 7), { t: t, lean: 0.12, nod: 0.25, aimL: [0.35, 0.95, press ? 1.75 : 1.2], aimR: [-0.35, 0.95, press ? 1.75 : 1.2], rl: -0.25 - Math.max(0, Math.sin(t * 3)) * 0.2, rk: 0.4, hat: 'headband', hatColour: MAG, kit: ['apron'],
        hold: function (p2, h) { p2.part(h, 'box', [0.3, 0.05, 0.5], [0.42, 0.1, 1.5], '#1b1824', { m: 'metal' }); } }));
      if (press) chips(pen, [spec.p[0], spec.p[1] + 0.1, spec.p[2] + r], t, 3.1, 9, ['#ffe27a', '#ffb030', '#ffffff'], { size: [0.07, 0.07, 0.26], m: 'neon', up: 1.6 });
    });
    /* The smoking mirror.  Smoke goes round in it; look long enough and
       something in there looks back -- and smiles. */
    reg('xo_mirror', function (spec, ctx) {
      var r = spec.r || 2.7, long = 0;
      return {
        radius: 12,
        update: function (dt) {
          var v = ctx.viewer ? ctx.viewer() : null, on = false;
          if (v && v.eye) { var d = [spec.p[0] - v.eye[0], spec.p[1] - v.eye[1], spec.p[2] - v.eye[2]], L = Math.hypot(d[0], d[1], d[2]) || 1; on = L < 13 && (!v.dir || (d[0] * v.dir[0] + d[1] * v.dir[1] + d[2] * v.dir[2]) / L > 0.86); }
          long = clamp(long + (on ? dt : -dt * 1.5), 0, 6);
        },
        draw: function (pen, t) {
          if (far(pen, spec.p) > 70) return;
          var f = frame(spec.p, spec.yaw || 0, 1);
          for (var k = 0; k < 7; k++) {
            var a = t * (0.2 + 0.04 * k) * (k % 2 ? -1 : 1) + k * 0.9, q = r * (0.25 + 0.09 * k);
            pen.part(child(f, [Math.cos(a) * q, Math.sin(a) * q, 0.06 + k * 0.012], 0, 0, a), 'cyl', [0, 0, 0], [r * 0.62, 0.02, r * 0.3], ['#6a5a9a', '#3f8f9a', '#8a6ab0'][k % 3], { rx: Math.PI / 2, a: 0.26 });
          }
          var e = smooth((long - 2.6) / 1.6);
          if (e > 0.02) {
            for (var s = -1; s <= 1; s += 2) {
              pen.part(f, 'sph', [s * 0.95, 0.35, 0.16], [0.5, 0.5 * e, 0.1], GLOW, { m: 'neon', a: 0.95 * e });
              pen.part(f, 'box', [s * 0.62, -0.62, 0.16], [0.5, 0.1, 0.05], PINK, { m: 'neon', a: e, rz: s * 0.5 });
              for (k = 0; k < 3; k++) pen.part(f, 'box', [s * (1.75 + 0.1 * k), 0.7 - k * 0.42, 0.15], [0.7, 0.12, 0.05], GILL, { m: 'neon', a: 0.8 * e, rz: s * (0.5 - k * 0.4 + Math.sin(t * 2 + k) * 0.1) });
            }
            pen.part(f, 'box', [0, -0.74, 0.16], [0.9, 0.1, 0.05], PINK, { m: 'neon', a: e });
          }
        }
      };
    });
    still('xo_weaver', 14, function (pen, t, spec, ctx) {
      if (far(pen, spec.p) > 80) return;
      var f = frame(spec.p, spec.yaw || 0, 1), w = Math.sin(t * 2.2 + (spec.seed || 0)), side = w > 0 ? 1 : -1, g = greet(ctx, spec.p, spec.yaw || 0, 6);
      person(pen, f, merge(idle(t, spec.seed + 2), { t: t, lean: 0.1, nod: 0.08, turn: g || w * 0.2, twist: w * 0.12, aimL: [0.75 + w * 0.5, 1.9, 1.75], aimR: [-0.75 + w * 0.5, 1.5 + 0.35 * Math.cos(t * 4.4), 1.75], hat: 'headband', hatColour: spec.seed ? SUN : MAG, kit: [{ k: 'scarf', c: spec.seed ? TURQ : CORAL }] }));
      pen.part(f, 'box', [w * 2.0, 3.6, 2.06], [0.9, 0.24, 0.24], GOLD); pen.part(f, 'box', [0, 4.3 + 0.35 * Math.cos(t * 4.4), 2.02], [5.0, 0.2, 0.2], WOODC);
      void side;
    });
    still('xo_steam', 10, function (pen, t, spec) {
      if (far(pen, spec.p) > 90) return;
      for (var k = 0; k < 6; k++) {
        var u = mod(t * 0.26 + k / 6 + (spec.seed || 0) * 0.1, 1), s = 0.8 + u * 2.0;
        pen.part(frame([spec.p[0] + Math.sin(k * 2 + t * 0.6) * (0.4 + u), spec.p[1] + u * 5, spec.p[2] + Math.cos(k * 1.7 + t * 0.5) * (0.4 + u)], 0, 1), 'sph', [0, 0, 0], [s, s * 0.8, s], u < 0.25 ? spec.colour || '#ffffff' : '#ffffff', { a: 0.34 * (1 - u) });
      }
    });
    still('xo_kiln', 14, function (pen, t, spec) {
      if (far(pen, spec.p) > 90) return;
      var side = spec.side || 1, f = frame(spec.p, side * Math.PI / 2, 1);
      for (var k = 0; k < 6; k++) {
        var h = 0.7 + 0.5 * Math.abs(Math.sin(t * (6 + k) + k * 2));
        pen.part(f, 'cone', [-0.7 + k * 0.28, -0.75 + h / 2, 0.08 + (k % 2) * 0.1], [0.42, h, 0.2], ['#ff7a1c', '#ffd23a', '#ff4a1c'][k % 3], { m: 'neon' });
      }
      for (k = 0; k < 6; k++) { var u = mod(t * 0.5 + k / 6, 1); pen.part(f, 'box', [Math.sin(k * 3 + t) * 0.5, u * 4.4, 0.4 + u * 1.4], [0.09, 0.09, 0.09], '#ffb040', { m: 'neon', a: 1 - u }); }
    });
    /* A pot coming up on the wheel: bowl, vase, jar, and round again. */
    still('xo_potter', 14, function (pen, t, spec, ctx) {
      if (far(pen, spec.p) > 80) return;
      var f = frame(spec.p, spec.yaw || 0, 1), T0 = 16, u = mod(t / T0 + (spec.seed || 0) * 0.4, 1), up = smooth(u / 0.7), done = u > 0.92 ? (u - 0.92) / 0.08 : 0, kind = mod(Math.floor(t / T0 + (spec.seed || 0) * 0.4), 3);
      pen.part(f, 'cyl', [0, 0.6, -0.1], [1.5, 1.2, 1.5], WOODC); pen.part(f, 'cyl', [0, 0.75, 2.1], [0.4, 1.5, 0.4], '#5d5862');
      pen.part(child(f, [0, 1.55, 2.1], 0, t * 9, 0), 'cyl', [0, 0, 0], [2.0, 0.18, 2.0], '#a89c94'); pen.part(child(f, [0, 0.24, 2.1], 0, t * 9, 0), 'cyl', [0, 0, 0], [2.4, 0.3, 2.4], '#8a7f78');
      var H = (0.7 + 1.5 * up) * (1 - done), rad = [[0.7, 1.0, 1.25, 1.35, 1.4], [0.7, 1.15, 1.2, 0.75, 0.95], [0.8, 1.35, 1.45, 1.1, 0.6]][kind];
      for (var k = 0; k < 5; k++) { var r = lerp(0.95 - k * 0.1, rad[k], up); pen.part(f, 'cyl', [Math.sin(t * 9) * 0.02, 1.64 + H * (k + 0.5) / 5, 2.1], [r, H / 5 + 0.01, r], '#c8703a'); }
      var g = greet(ctx, spec.p, spec.yaw || 0, 6);
      person(pen, f, merge({ t: t, sit: 'chair', seat: 1.2, lean: 0.25, nod: 0.3, turn: g || 0, aimL: [0.6 * (0.7 + 0.3 * up), -0.35 + H * 0.6, 1.9], aimR: [-0.6 * (0.7 + 0.3 * up), -0.35 + H * 0.4, 1.9], ll: 0.1, rl: 0.1, spread: 0.3 }, { hat: spec.seed ? 'bandana' : sombrero('#f0d890', CORAL), hatColour: SUN, kit: ['apron'] }));
    });
    still('xo_cutter', 14, function (pen, t, spec, ctx) {
      if (far(pen, spec.p) > 80) return;
      var f = frame(spec.p, spec.yaw || 0, 1), k = Math.max(0, Math.sin(t * 7 + (spec.seed || 0))), g = greet(ctx, spec.p, spec.yaw || 0, 6);
      person(pen, f, merge(idle(t, 9 + (spec.seed || 0)), { t: t, lean: 0.24, nod: 0.3, turn: g || 0, aimL: [0.3 + Math.sin(t * 0.4) * 0.4, 0.75, 1.7], aimR: [-0.2 + Math.sin(t * 0.4) * 0.4, 1.05 + 0.6 * k, 1.6], hat: spec.seed ? 'sunhat' : 'headband', hatColour: VIOLET, kit: [{ k: 'apron', c: MAG }],
        hold: function (p2, h) { p2.part(h, 'cyl', [0, 0.1, 0.35], [0.14, 0.9, 0.14], WOODC, { rx: Math.PI / 2 }); p2.part(h, 'cyl', [0, 0.1, 0.8], [0.44, 0.5, 0.44], '#a89c94'); } }));
      for (var i = 0; i < 8; i++) { var u = mod(t * 0.4 + i / 8, 1); pen.part(child(f, [Math.sin(i * 3) * (0.6 + u), 2.3 - u * 2.2, 1.6 + Math.cos(i * 5) * (0.5 + u * 0.8)], t * 3 + i, i, 0), 'box', [0, 0, 0], [0.18, 0.02, 0.18], [MAG, SUN, TURQ, VIOLET][i % 4]); }
    });
    still('xo_carver', 14, function (pen, t, spec, ctx) {
      if (far(pen, spec.p) > 80) return;
      var f = frame(spec.p, spec.yaw || 0, 1), k = Math.max(0, Math.sin(t * 5)), b = spec.bench || 2, g = greet(ctx, spec.p, spec.yaw || 0, 6);
      // the mask on the bench, half of it done
      var m = child(f, [0, b + 0.1, 1.9], -1.25, 0, 0);
      pen.part(m, 'box', [0, 0, 0.2], [1.5, 1.7, 0.5], '#e8a05a'); pen.part(m, 'box', [0.36, 0.1, 0.45], [0.7, 1.4, 0.06], '#ff8a1c');
      for (var s = -1; s <= 1; s += 2) { pen.part(m, 'box', [s * 0.36, 0.3, 0.5], [0.34, 0.34, 0.08], s > 0 ? '#ffffff' : '#b8743a'); pen.part(m, 'box', [s * 0.6, 1.0, 0.2], [0.4, 0.5, 0.4], '#e8a05a'); }
      pen.part(m, 'box', [0.36, 0.3, 0.55], [0.16, 0.16, 0.06], INK); pen.part(m, 'box', [0, -0.45, 0.5], [0.8, 0.2, 0.08], '#8a3a24');
      person(pen, f, merge(idle(t, 5), { t: t, lean: 0.25, nod: 0.32, turn: g || 0, aimL: [0.2, 0.85, 1.6], aimR: [-0.35, 1.1 + 0.7 * k, 1.5], hat: sombrero('#dcb866', VIOLET), kit: [{ k: 'apron', c: '#6e4224' }], hold: function (p2, h) { p2.part(h, 'cyl', [0, 0, 0.5], [0.42, 0.7, 0.42], '#c8a070', { rx: Math.PI / 2 }); }, holdL: function (p2, h) { p2.part(h, 'cyl', [0, -0.1, 0.1], [0.12, 1.0, 0.12], '#c9ccd2', { m: 'metal' }); } }));
      chips(pen, point(f, [0, b + 0.5, 1.8]), t, 0.8, 5, ['#f0c890', '#d8a060'], { size: [0.22, 0.04, 0.1] });
    });
    still('xo_garlander', 14, function (pen, t, spec, ctx) {
      if (far(pen, spec.p) > 80) return;
      var f = frame(spec.p, spec.yaw || 0, 1), s = spec.seed || 0, u = mod(t * 0.35 + s * 0.3, 1), pull = u < 0.5 ? smooth(u * 2) : 1 - smooth((u - 0.5) * 2), g = greet(ctx, spec.p, spec.yaw || 0, 7);
      var fr = person(pen, f, merge(idle(t, s + 1), { t: t, lean: 0.12, nod: 0.2, turn: g || 0, aimL: [0.55, 1.1, 1.6], aimR: [-0.6 - pull * 0.7, 1.1 + pull * 0.5, 1.6 - pull * 0.3] }, look(s)));
      if (!fr) return;
      var a = point(fr.hand.l, [0, 0, 0.1]), b = point(fr.hand.r, [0, 0, 0.1]);
      pen.rod(a, b, 0.05, '#f4ead0');
      // the garland so far, hanging from the left hand down to the basket
      for (var k = 0; k < 9; k++) { var v = k / 8; pen.part(frame([lerp(a[0], point(f, [1.5, 0.4, 1.4])[0], v), a[1] - v * 1.9 - Math.sin(v * Math.PI) * 0.5, lerp(a[2], point(f, [1.5, 0.4, 1.4])[2], v)], k, 1), 'sph', [0, 0, 0], [0.56, 0.46, 0.56], [MARI, SUN, '#ff6a14'][k % 3]); }
      pen.part(f, 'cyl', [1.6, 0.35, 1.5], [1.7, 0.7, 1.7], '#b88a52'); for (k = 0; k < 6; k++) pen.part(f, 'sph', [1.6 + Math.cos(k) * 0.45, 0.8, 1.5 + Math.sin(k) * 0.45], [0.6, 0.45, 0.6], [MARI, SUN, MAG][k % 3]);
    });
    still('xo_painter', 14, function (pen, t, spec, ctx) {
      if (far(pen, spec.p) > 90) return;
      var f = frame(spec.p, spec.yaw || 0, 1), s = Math.sin(t * 1.6), dip = mod(t, 9) > 7.6, g = greet(ctx, spec.p, spec.yaw || 0, 7), c = [MAG, SUN, TURQ][mod(Math.floor(t / 9), 3)];
      var fr = person(pen, f, merge(idle(t, 6), { t: t, nod: 0.1, turn: g || s * 0.2, twist: s * 0.1, aimR: dip ? [-1.3, -0.4, 0.9] : [-0.4 + s * 0.8, 1.3, 1.7], hat: sombrero('#f4e2ac', TURQ), kit: ['apron'],
        hold: function (p2, h) { p2.part(h, 'cyl', [0, 0.05, 0.6], [0.12, 1.3, 0.12], WOODC, { rx: Math.PI / 2 }); p2.part(h, 'box', [0, 0.05, 1.35], [0.3, 0.16, 0.4], c); } }));
      void fr;
    });
    /* The comal: tortillas patted out, laid on, flipped, stacked. */
    still('xo_griddle', 16, function (pen, t, spec, ctx) {
      if (far(pen, spec.p) > 90) return;
      var f = frame(spec.p, spec.yaw || 0, 1), y = spec.top || 2.42, D = spec.out || 3, T0 = 3.2, u = mod(t / T0, 1), n = Math.floor(t / T0), g = greet(ctx, spec.p, spec.yaw || 0, 7);
      for (var k = 0; k < 5; k++) {
        var a = k * TAU / 5 + 0.4, x = Math.cos(a) * 0.95, z = D + Math.sin(a) * 0.95, fl = mod(n, 5) === k && u < 0.4 ? u / 0.4 : 0;
        pen.part(child(f, [x, y + 0.06 + Math.sin(fl * Math.PI) * 2.4, z], fl * TAU, 0, 0), 'cyl', [0, 0, 0], [0.85, 0.07, 0.85], (k + n) % 3 ? '#fff0c0' : '#ffd27a');
      }
      for (k = 0; k < 6; k++) pen.part(f, 'cyl', [2.6, y - 0.5 + k * 0.1, 1.6], [1.0, 0.08, 1.0], k % 2 ? '#fff0c0' : '#f4dca0');
      pen.part(f, 'cyl', [2.6, (y - 0.6) / 2, 1.6], [1.3, y - 0.6, 1.3], '#b88a52');
      person(pen, f, merge(idle(t, 3), { t: t, nod: 0.18, turn: g || 0, aimL: [0.42 + 0.12 * Math.sin(t * 9), 1.15, 1.5], aimR: u < 0.4 ? [-0.5, 1.0 + u, 1.9] : [-0.42 - 0.12 * Math.sin(t * 9), 1.15, 1.5], hat: 'bandana', hatColour: MAG, kit: [{ k: 'apron', c: '#fff2d8' }] }));
      for (k = 0; k < 4; k++) { var v = mod(t * 0.3 + k / 4, 1); pen.part(child(f, [Math.sin(k * 2 + t * 0.5) * 0.7, y + 0.3 + v * 4, D], 0, 0, 0), 'sph', [0, 0, 0], [0.7 + v * 1.3, 0.6 + v, 0.7 + v * 1.3], '#ffffff', { a: 0.25 * (1 - v) }); }
    });
    /* The sellers, each with a way of their own of passing a quiet morning. */
    reg('xo_seller', function (spec, ctx) {
      var s = spec.seed || 0, called = 0;
      return {
        radius: 12,
        update: function (dt, t) { if (t - called > 9 + (s % 5) * 2 && ctx.sound && nearest(ctx, spec.p, 10)) { called = t; ctx.sound('pb_xochi_call' + (s % 3), spec.p, 0.45); } },
        draw: function (pen, t) {
          if (far(pen, spec.p) > 80) return;
          var M = global.Mannequin; if (!M) return;
          var yaw = spec.yaw || 0, f = frame(spec.p, yaw, 1), g = greet(ctx, spec.p, yaw, 11), way = s % 7, o = merge(M.idle(t, s), look(s * 3 + 1), { t: t });
          if (g !== null) o = merge(o, M.wave(t, g > 0 ? 1 : -1), { turn: g, twist: g * 0.3 });
          else if (way === 0) o = merge(o, M.talk(t, s, 1), { la: -2.0 + Math.sin(t * 5) * 0.2, lx: 0.5 });
          else if (way === 1) { o.aimL = [0.75, 1.0 + Math.sin(t * 1.4) * 0.15, 1.5]; o.aimR = [-0.75, 1.0 - Math.sin(t * 1.4) * 0.15, 1.5]; o.nod = 0.2; }
          else if (way === 2) {
            // three oranges in the air
            var jl = Math.max(0, Math.sin(t * 7)), jr = Math.max(0, -Math.sin(t * 7)); o.aimL = [0.8, 1.0 + jl * 0.5, 1.2]; o.aimR = [-0.8, 1.0 + jr * 0.5, 1.2]; o.nod = -0.2;
            for (var k = 0; k < 3; k++) { var u = mod(t * 1.1 + k / 3, 1), d = (mod(Math.floor(t * 1.1 + k / 3) + k, 2) ? 1 : -1); pen.part(f, 'sph', [d * (0.8 - u * 1.6), 3.3 + Math.sin(u * Math.PI) * 2.6, 1.3], [0.5, 0.5, 0.5], '#ff8a14'); }
          } else if (way === 3) { o.aimR = [-0.4, 1.9, 0.9 + Math.sin(t * 6) * 0.15]; o.hold = function (p2, h) { p2.part(h, 'cyl', [0, 0.7, 0.1], [1.5, 0.08, 1.5], MAG, { rx: Math.PI / 2 + Math.sin(t * 6) * 0.4 }); }; o.nod = -0.1; }
          else if (way === 4) { o.nod = 0.42 + Math.sin(t * 1.2) * 0.05; o.lean = 0.12; o.aimL = [0.3, 0.9, 1.1]; o.aimR = [-0.3, 0.9, 1.1]; }      // dozing on their feet
          else if (way === 5) { o.aimL = [0.9, 1.3, 1.6]; o.holdL = function (p2, h) { p2.part(h, 'box', [0, 0.5, 0], [0.1, 1.2, 0.1], '#2f8f34'); p2.part(h, 'sph', [0, 1.2, 0], [0.9, 0.6, 0.9], PINK); p2.part(h, 'sph', [0, 1.3, 0], [0.4, 0.4, 0.4], SUN); }; }
          else { o.aimR = [-0.6 + Math.sin(t * 0.8) * 0.5, 0.4, 1.7]; o.nod = 0.25; o.lean = 0.14; }
          person(pen, f, o);
        }
      };
    });

    // ------------------------------------------------------- on every rope
    /* A star of seven points on a rope: it swings, and swings harder when
       somebody is under it. */
    reg('xo_pinata', function (spec, ctx) {
      var L = spec.drop || 3, s = spec.seed || 0, kick = 0, ph = s, last = 0;
      return {
        radius: 12,
        update: function (dt, t) {
          var q = nearest(ctx, [spec.p[0], spec.p[1] - L - 3, spec.p[2]], 5.5); kick = ease(kick, q ? 1 : 0, q ? 2 : 0.5, dt); ph += dt * (1.6 + kick * 2);
          if (kick > 0.6 && t - last > 1.4 && ctx.sound) { last = t; ctx.sound('pb_xochi_rattle', spec.p, 0.4); }
        },
        draw: function (pen, t) {
          if (far(pen, spec.p) > 90) return;
          var f = child(frame(spec.p, s * 1.3, 1), [0, 0, 0], Math.sin(ph) * (0.07 + kick * 0.4), 0, Math.cos(ph * 0.7) * (0.05 + kick * 0.2));
          pen.part(f, 'cyl', [0, -L / 2, 0], [0.08, L, 0.08], '#f4ead0');
          var g = child(f, [0, -L - 1.0, 0], 0, t * (0.3 + kick * 2), 0), cols = [[MAG, SUN], [TURQ, CORAL], [VIOLET, '#3ac85a'], [CORAL, TURQ]][s % 4];
          pen.part(g, 'sph', [0, 0, 0], [1.7, 1.7, 1.7], cols[0]); pen.part(g, 'cyl', [0, 0, 0], [1.76, 0.22, 1.76], cols[1]);
          var pts = [[0, 1, 0], [0.95, 0.3, 0], [0.3, 0.3, 0.9], [-0.77, 0.3, 0.56], [-0.77, 0.3, -0.56], [0.3, 0.3, -0.9], [0, -1, 0]];
          for (var k = 0; k < 7; k++) {
            var d = pts[k], n = Math.hypot(d[0], d[1], d[2]), yaw = Math.atan2(d[0], d[2]), pitch = Math.acos(clamp(d[1] / n, -1, 1)), c = child(g, [d[0] / n * 0.75, d[1] / n * 0.75, d[2] / n * 0.75], pitch, yaw, 0);
            if (Math.abs(d[1]) === 1) c = child(g, [0, d[1] * 0.75, 0], d[1] > 0 ? 0 : Math.PI, 0, 0);
            pen.part(c, 'cone', [0, 0.55, 0], [0.85, 1.3, 0.85], cols[k % 2]);
            if (pen.near) for (var q = -1; q <= 1; q += 2) pen.part(c, 'box', [q * 0.1, 1.15, 0], [0.07, 0.7, 0.07], [SUN, PINK, TURQ][(k + q + 1) % 3], { rz: q * 0.4 + Math.sin(t * 3 + k) * 0.2 });
          }
        }
      };
    });
    /* Moss hanging out of the old trees. */
    still('xo_moss', 24, function (pen, t, spec) {
      if (far(pen, spec.p) > 230) return;
      var n = spec.n || 20, R = spec.r || 12, s = spec.seed || 0;
      for (var k = 0; k < n; k++) {
        var a = k * 2.4 + s, r = R * (0.42 + 0.58 * hash(k + s)), L = 3 + hash(k * 3 + s) * 6, x = spec.p[0] + Math.sin(a) * r, z = spec.p[2] + Math.cos(a) * r, sw = Math.sin(t * 0.8 + k) * 0.08;
        var f = child(frame([x, spec.p[1] + hash(k * 5) * 2, z], a, 1), [0, 0, 0], sw, 0, sw * 0.6);
        pen.part(f, 'box', [0, -L * 0.28, 0], [0.5, L * 0.56, 0.16], '#7ab04a');
        pen.part(child(f, [0, -L * 0.55, 0], sw * 1.4, 0, 0), 'box', [0, -L * 0.24, 0], [0.3, L * 0.5, 0.12], '#93c45c');
      }
    });
    /* The swing on its long ropes, somebody small going up over the hill. */
    still('xo_swing', 34, function (pen, t, spec) {
      if (far(pen, spec.p) > 200) return;
      var L = spec.drop || 18, w = Math.sqrt(32 / L), a = Math.sin(t * w + (spec.seed || 0)) * 0.52, f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, 0], a, 0, 0);
      for (var s = -1; s <= 1; s += 2) pen.part(f, 'cyl', [s * 1.0, -L / 2, 0], [0.12, L, 0.12], '#e6cf9c');
      pen.part(f, 'box', [0, -L, 0], [2.4, 0.2, 0.9], CORAL);
      var v = Math.cos(t * w + (spec.seed || 0));
      person(pen, child(f, [0, -L + 0.1, 0], 0, 0, 0, 0.8), { t: t, sit: 'chair', seat: 0.05, lean: -0.16 * v, ll: -0.3 * v, rl: -0.3 * v, lk: -0.7 * Math.max(0, v), rk: -0.7 * Math.max(0, v), la: -2.5, ra: -2.5, lx: 0.1, rx: 0.1, nod: 0.15 * v, hat: spec.seed % 2 ? 'sunhat' : 'headband', hatColour: spec.seed % 2 ? PINK : TURQ, kit: [{ k: 'scarf', c: SUN }] });
    });
    /* The scarecrow on the maize terrace.  It has never been seen to move. */
    reg('xo_scarecrow', function (spec, ctx) {
      var yaw = (spec.yaw || 0), first = true;
      return {
        radius: 14,
        update: function () {
          var v = ctx.viewer ? ctx.viewer() : null; if (!v || !v.eye) return;
          var d = [spec.p[0] - v.eye[0], spec.p[1] + 3 - v.eye[1], spec.p[2] - v.eye[2]], L = Math.hypot(d[0], d[1], d[2]) || 1;
          var seen = !v.dir || (d[0] * v.dir[0] + d[1] * v.dir[1] + d[2] * v.dir[2]) / L > 0.42;
          if (!seen && L < 70 && !first) yaw = Math.atan2(-d[0], -d[2]); first = false;
        },
        draw: function (pen, t) {
          if (far(pen, spec.p) > 150) return;
          var f = frame(spec.p, yaw, 1), sw = Math.sin(t * 1.2) * 0.03;
          pen.part(f, 'box', [0, 2.6, 0], [0.34, 5.2, 0.34], WOODC); pen.part(f, 'box', [0, 3.9, 0], [5.0, 0.28, 0.28], WOODC);
          pen.part(f, 'box', [0, 3.2, 0.05], [1.9, 2.0, 1.0], '#c8302a', { dec: 'xo_cloth2', dw: 1 });
          for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 1.6, 3.85, 0], [1.5, 0.8, 0.7], '#c8302a', { dec: 'xo_cloth2', dw: 1, rz: s * sw }); for (var q = 0; q < 4; q++) pen.part(f, 'box', [s * 2.6, 3.9 + (q - 1.5) * 0.12, (q % 2) * 0.16 - 0.08], [0.8, 0.07, 0.07], '#f0d070', { rz: (q - 1.5) * 0.2 }); }
          var h = child(f, [0, 4.3, 0], 0.05, 0, sw * 2);
          pen.part(h, 'sph', [0, 0.75, 0], [1.6, 1.6, 1.6], '#ff9a2a'); for (q = 0; q < 6; q++) pen.part(child(h, [0, 0.75, 0], 0, q * TAU / 6, 0), 'box', [0, 0, 0.72], [0.12, 1.2, 0.2], '#e07a14');
          for (s = -1; s <= 1; s += 2) pen.part(h, 'cone', [s * 0.32, 0.95, 0.72], [0.34, 0.36, 0.2], INK);
          pen.part(h, 'box', [0, 0.45, 0.76], [0.8, 0.14, 0.1], INK); pen.part(h, 'box', [-0.42, 0.55, 0.72], [0.14, 0.24, 0.1], INK); pen.part(h, 'box', [0.42, 0.55, 0.72], [0.14, 0.24, 0.1], INK);
          sombrero('#e6c56a', MAG)(pen, child(h, [0, 1.42, 0], 0, 0, 0.06));
        }
      };
    });
    /* Two crows who are not in the least afraid of it. */
    reg('xo_crow', function (spec) {
      if (!FA || !FA.bird) return null;
      var A = FA.bird(FA.BIRD.crow ? 'crow' : 'gull', spec.seed || 0), S = FA.state(spec.p, 0, spec.seed || 0);
      return { radius: 12, blocks: true, draw: function (pen, t, ctx) {
        if (far(pen, spec.p) > 110) return;
        var w = nearest(ctx, spec.p, 6), up = w ? 1 : 0;
        FA.place(A, S, [spec.p[0], spec.p[1] + up * 3, spec.p[2]], t, up ? 'fly' : 'stand', { look: Math.sin(t * 1.3 + (spec.seed || 0)) * 0.9, peck: mod(t + (spec.seed || 0) * 2, 7) < 0.5 ? 1 : 0 });
        FA.draw(pen, A, S, t, FA.lod(pen, spec.p));
      } };
    });
    /* Green things hanging down the Eye. */
    still('xo_vines', 26, function (pen, t, spec) {
      if (far(pen, spec.p) > 110) return;
      var hx = spec.hx || 9, hz = spec.hz || 5, s = spec.seed || 0;
      for (var k = 0; k < 18; k++) {
        var along = (k * 0.618) % 1, side = k % 4, x = side < 2 ? (along - 0.5) * 2 * hx : (side === 2 ? hx : -hx), z = side < 2 ? (side ? hz : -hz) : (along - 0.5) * 2 * hz, L = 3 + hash(k + s) * 6;
        var f = frame([spec.p[0] + x, spec.p[1], spec.p[2] + z], k, 1), seg = 4;
        for (var q = 0; q < seg; q++) {
          var w = Math.sin(t * 0.9 + k + q * 0.6) * 0.05 * (q + 1); f = child(f, [0, q ? -L / seg : 0, 0], w, 0, w * 0.7);
          pen.part(f, 'box', [0, -L / seg / 2, 0], [0.14, L / seg + 0.05, 0.14], '#3a8a3a'); pen.part(f, 'box', [0.24 * (q % 2 ? 1 : -1), -L / seg / 2, 0], [0.5, 0.36, 0.1], q % 2 ? '#5fc04a' : '#48a83e', { rz: 0.4 * (q % 2 ? 1 : -1) });
        }
        if (k % 3 === 0) pen.part(f, 'sph', [0, -L / seg, 0], [0.6, 0.5, 0.6], [PINK, '#ffffff', MAG][k % 9 / 3 | 0]);
      }
    });
    /* The daylight coming down the Eye, dust turning in it. */
    still('xo_sunbeam', 40, function (pen, t, spec) {
      if (far(pen, spec.p) > 130) return;
      var top = spec.top || 6, hx = spec.hx || 10, hz = spec.hz || 6, H = top - spec.p[1];
      for (var k = 0; k < 5; k++) {
        var x = (k - 2) * hx * 0.36 + Math.sin(t * 0.13 + k * 1.4) * 0.9, w = 1.5 + 0.8 * Math.sin(t * 0.21 + k * 2.2);
        pen.part(child(frame([spec.p[0] + x, spec.p[1] + H / 2 - 1.4, spec.p[2] + (k % 2 ? 1 : -1) * hz * 0.25], 0, 1), [0, 0, 0], 0.09, 0, 0.12), 'box', [0, 0, 0], [w, H - 1, w * 1.3], '#fff2b8', { m: 'neon', a: 0.075 });
      }
      if (far(pen, spec.p) < 70) for (k = 0; k < 26; k++) {
        var u = mod(t * 0.03 + hash(k), 1);
        pen.part(frame([spec.p[0] + (hash(k * 3) - 0.5) * 1.6 * hx + Math.sin(t * 0.4 + k) * 0.8, spec.p[1] + u * H * 0.9, spec.p[2] + (hash(k * 7) - 0.5) * 1.6 * hz], t + k, 1), 'box', [0, 0, 0], [0.09, 0.09, 0.09], '#fff8d8', { m: 'neon', a: 0.8 });
      }
    });

    // ------------------------------------------------------------- the beasts
    /* The heads of the two painted beasts on the plazas.  They watch. */
    reg('xo_beast', function (spec, ctx) {
      var turn = 0, nod = 0;
      return {
        radius: 14,
        update: function (dt, t) {
          var w = nearest(ctx, spec.p, 26), y = w ? clamp(wrapA(facing(spec.p, w.pos) - (spec.yaw || 0)), -1.3, 1.3) : Math.sin(t * 0.3) * 0.5;
          turn = ease(turn, y, 2.4, dt); nod = ease(nod, w && Math.hypot(w.pos[0] - spec.p[0], w.pos[2] - spec.p[2]) < 9 ? 0.3 : Math.sin(t * 0.8) * 0.06, 3, dt);
        },
        draw: function (pen, t) {
          if (far(pen, spec.p) > 170) return;
          var f = child(frame(spec.p, (spec.yaw || 0) + turn, 1), [0, 0, 0], nod, 0, 0), bl = mod(t, 5.3) < 0.16;
          var paint = { dec: spec.beast ? 'xo_dream0' : 'xo_dream1', dw: 1 }, c = spec.beast ? '#ff7a1c' : '#18b8c8', d = spec.beast ? VIOLET : MAG;
          pen.part(f, 'box', [0, 0.2, 0.2], [1.5, 1.6, 1.6], c, paint);
          var H = child(f, [0, 0.9, 1.3], 0, 0, 0);
          pen.part(H, 'box', [0, 0, 0.5], [2.6, 2.2, 2.0], c, paint); pen.part(H, 'box', [0, -0.45, 1.8], [1.7, 1.1, 0.9], d);
          pen.part(H, 'box', [0, 0.02, 2.27], [0.6, 0.4, 0.12], INK); pen.part(H, 'box', [0, -0.72, 2.27], [1.3, 0.14, 0.08], INK);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(H, 'box', [s * 0.72, 0.45, 1.52], [0.85, bl ? 0.12 : 0.85, 0.1], SUN); if (!bl) { pen.part(H, 'box', [s * 0.72, 0.45, 1.6], [0.5, 0.5, 0.08], '#ffffff'); pen.part(H, 'box', [s * 0.72 + turn * 0.08, 0.45, 1.66], [0.24, 0.32, 0.06], INK); }
            if (spec.beast) {
              pen.part(H, 'box', [s * 0.95, 1.35, 0.1], [0.75, 0.8, 0.4], c, paint); pen.part(H, 'box', [s * 0.95, 1.35, 0.32], [0.4, 0.45, 0.06], PINK);
              pen.part(H, 'box', [s * 0.45, -1.0, 2.1], [0.2, 0.46, 0.2], '#fffbe8');
              var an = child(H, [s * 0.4, 1.1, 0.9], 0.5 + Math.sin(t * 2 + s) * 0.1, 0, -s * 0.35); pen.part(an, 'box', [0, 0.9, 0], [0.14, 1.8, 0.14], INK); pen.part(an, 'box', [0, 1.9, 0], [0.4, 0.4, 0.4], TURQ);
            } else {
              var er = child(H, [s * 0.75, 1.05, 0.2], -0.15, 0, -s * (0.18 + 0.06 * Math.sin(t * 1.4 + s)));
              pen.part(er, 'box', [0, 1.4, 0], [0.75, 2.8, 0.35], d, paint); pen.part(er, 'box', [0, 1.5, 0.19], [0.35, 2.2, 0.05], PINK);
              if (mod(t + s * 1.7, 8) < 0.5) pen.part(child(er, [0, 2.8, 0], 0, 0, s * 0.8), 'box', [0, 0.3, 0], [0.7, 0.9, 0.34], d, paint);
            }
          }
          if (spec.beast) { var tw = child(f, [0, 0, -5.0], 0, 0, 0); void tw; }
        }
      };
    });

    // ------------------------------------------------------------ the Old One
    /* Its face, its gills, its breath: asleep, and it talks in its sleep.
       While the gardens are loose its eyes are open, and it looks at you. */
    reg('xo_oldone', function (spec, ctx) {
      var open = 0, gx = 0, gy = 0, snore = 0;
      return {
        radius: 60,
        update: function (dt, t) {
          var up = DRIFT.st === 'loose' || DRIFT.st === 'warned'; open = ease(open, up ? 1 : 0, up ? 1.4 : 0.7, dt);
          var v = ctx.viewer ? ctx.viewer() : null;
          if (v && v.eye) { gx = ease(gx, clamp((v.eye[0] - spec.p[0]) / 26, -1, 1), 3, dt); gy = ease(gy, clamp((v.eye[1] - spec.p[1] - 4) / 14, -1, 1), 3, dt); }
          if (!up && t - snore > 5.6 && near(ctx, spec.p, 46) && ctx.sound) { snore = t; ctx.sound('pb_xochi_snore', spec.p, 0.55); }
        },
        draw: function (pen, t) {
          if (far(pen, spec.p) > 150) return;
          var x0 = spec.p[0], y0 = spec.p[1], z0 = spec.p[2], f = frame([x0, y0, z0], Math.PI, 1), breath = Math.sin(t * 1.1);
          // (in f: x to its right as you face it, z out of its nose towards you)
          for (var s = -1; s <= 1; s += 2) {
            // the eyes: two sleepy curves, or wide open
            var E = child(f, [s * 6.1, 5.75, -0.75], 0, 0, 0);
            if (open < 0.12) for (var k = -2; k <= 2; k++) pen.part(E, 'box', [k * 0.62, -0.42 + Math.abs(k) * Math.abs(k) * 0.14, 0.04], [0.68, 0.24, 0.12], INK, { rz: k * 0.26 });
            else {
              pen.part(E, 'cyl', [0, 0, 0.0], [3.3, 0.2, 3.3 * open], '#ffe9a8', { rx: Math.PI / 2, m: 'neon' }); pen.part(E, 'cyl', [0, 0, 0.08], [2.7, 0.2, 2.7 * open], INK, { rx: Math.PI / 2 });
              pen.part(E, 'cyl', [-gx * 0.5, gy * 0.4 * open, 0.16], [1.5, 0.16, 1.7 * open], GLOW, { rx: Math.PI / 2, m: 'neon' }); pen.part(E, 'box', [0.6 - gx * 0.4, 0.6 * open, 0.26], [0.5, 0.5 * open, 0.06], '#ffffff');
            }
            pen.part(f, 'box', [s * 6.6, 3.2, 0.46], [2.4, 1.3, 0.1], '#ff7fa8');             // a blush
            pen.part(f, 'box', [s * 1.3, 4.0, 0.46], [0.6, 0.4, 0.1], AXOI);                  // the nostrils
            // the smile, turned up at its corners
            pen.part(f, 'box', [s * 3.2, 2.05, 0.47], [6.5, 0.3, 0.12], AXOI); pen.part(f, 'box', [s * 7.0, 2.4, 0.47], [1.4, 0.3, 0.12], AXOI, { rz: s * 0.55 });
            // the gills: three a side, a fan of fronds on each, breathing
            for (k = 0; k < 3; k++) {
              var a = [0.95, 0.42, -0.02][k] + breath * 0.05 + Math.sin(t * 0.8 + k) * 0.05, L = [9.0, 10.0, 8.0][k], S = child(f, [s * 8.6, 4.6 - k * 1.7, -9.0 - k * 0.8], 0, s * (0.5 + 0.1 * k), s * a);
              pen.part(S, 'box', [s * L / 2, 0, 0], [L, 1.3 - 0.1 * k, 1.3 - 0.1 * k], AXOI);
              for (var q = 0; q < 8; q++) {
                var u = 0.22 + q * 0.105, w = Math.sin(t * (1.3 + open * 2) + q * 0.6 + k) * 0.2;
                for (var e = -1; e <= 1; e += 2) pen.part(child(S, [s * L * u, 0, 0], e * (0.25 + w), 0, 0), 'box', [0, e * 1.5, 0], [0.72, 2.6 - q * 0.16, 0.4], q % 2 ? GILL : '#ff5a98');
              }
            }
          }
          // bubbles from its nose, and what it says when it snores
          for (k = 0; k < 6; k++) { var v = mod(t * 0.35 + k / 6, 1); pen.part(frame([x0 + (k % 2 ? 1.3 : -1.3) + Math.sin(t * 2 + k) * 0.3, y0 + 0.3 + v * 3.6, z0 - 0.9 - v * 0.6], 0, 1), 'sph', [0, 0, 0], [0.3 + v * 0.4, 0.3 + v * 0.4, 0.3 + v * 0.4], '#e8fffb', { a: 0.6 * (1 - v) }); }
          if (open < 0.3) for (k = 0; k < 3; k++) {
            var z = mod(t * 0.1 + k / 3, 1), zs = (0.7 + z * 1.5) * (z > 0.93 ? (1 - z) / 0.07 : 1), zf = child(frame([x0 + 4 + Math.sin(z * 9 + k) * 1.8, y0 + 7.4 + z * 19, z0 + 6.5], Math.PI, zs), [0, 0, 0], 0, 0, Math.sin(t + k) * 0.25);
            pen.part(zf, 'box', [0, 0.7, 0], [1.4, 0.3, 0.2], '#ffffff', { m: 'neon' }); pen.part(zf, 'box', [0, -0.7, 0], [1.4, 0.3, 0.2], '#ffffff', { m: 'neon' }); pen.part(zf, 'box', [0, 0, 0], [0.3, 1.7, 0.2], '#ffffff', { m: 'neon', rz: -0.8 });
          }
          // the last of the tail, going slowly from side to side
          var T = child(frame([x0, y0 + 0.6, z0 + 38.4], 0, 1), [0, 0, 0], 0, Math.sin(t * 0.45) * 0.25, 0);
          for (k = 0; k < 4; k++) {
            T = child(T, [0, 0, k ? 1.7 : 0], 0, Math.sin(t * 0.45 - k * 0.5) * 0.22 + 0.2, 0);
            pen.part(T, 'box', [0, 0, 0.9], [5.4 - k * 1.2, 2.6 - k * 0.5, 2.0], AXO, { dec: 'xo_axo', dw: 1 }); pen.part(T, 'box', [0, 1.6 - k * 0.2, 0.9], [0.5, 2.0, 2.0], AXOD);
          }
        }
      };
    });
    /* What it dreams: bubbles that come up out of the grotto's crystals with
       something inside, over its back, and away up the Eye. */
    still('xo_dreams', 110, function (pen, t, spec) {
      if (far(pen, spec.p) > 190) return;
      var P = [[0, 0, 0], [0, 3.6, -8], [0, 4.2, -26], [0, 5.0, -38], [0, 13, -42.4], [0, 30, -42.4], [3, 52, -40]];
      for (var k = 0; k < 7; k++) {
        var u = mod(t * 0.019 + k / 7, 1) * (P.length - 1), i = Math.floor(u), q = u - i, a = P[i], b = P[Math.min(P.length - 1, i + 1)], grow = Math.min(1, u * 1.6) * (u > 5.8 ? (6 - u) / 0.2 : 1);
        if (grow <= 0) continue;
        var p = [spec.p[0] + lerp(a[0], b[0], q) + Math.sin(t * 0.5 + k * 2) * 1.6, spec.p[1] + lerp(a[1], b[1], q) + Math.sin(t * 0.9 + k) * 0.4, spec.p[2] + lerp(a[2], b[2], q)];
        var f = frame(p, t * 0.5 + k, 0.95 * grow), kind = k % 7;
        pen.part(f, 'sph', [0, 0, 0], [3.3, 3.3, 3.3], ['#c8f8ff', '#ffd8f0', '#fff0c0'][k % 3], { a: 0.3, m: 'glass' }); pen.part(f, 'sph', [-0.7, 0.9, 0.7], [0.5, 0.4, 0.4], '#ffffff', { a: 0.85 });
        if (kind === 0) { pen.part(f, 'box', [0, -0.3, 0], [1.7, 0.4, 0.7], CORAL); pen.part(f, 'box', [0.3, 0.3, 0], [0.14, 0.9, 0.7], MAG); pen.part(f, 'box', [0.3, 0.8, 0], [0.4, 0.3, 0.9], SUN); }
        else if (kind === 1) { for (var w = 0; w < 6; w++) pen.part(child(f, [0, 0, 0], 0, 0, w * TAU / 6), 'box', [0, 0.6, 0], [0.5, 0.8, 0.2], PINK); pen.part(f, 'sph', [0, 0, 0], [0.7, 0.7, 0.5], SUN); }
        else if (kind === 2) { pen.part(f, 'sph', [0, 0, 0], [1.2, 1.2, 1.2], SUN, { m: 'neon' }); for (w = 0; w < 8; w++) pen.part(child(f, [0, 0, 0], 0, 0, w * TAU / 8 + t * 0.4), 'box', [0, 1.0, 0], [0.2, 0.45, 0.2], '#ff8a14', { m: 'neon' }); }
        else if (kind === 3) axolotl(pen, child(f, [0, 0, 0], 0, 0, 0, 0.36), t, 1, AXO, {});
        else if (kind === 4) { pen.part(f, 'box', [0, 0, 0], [0.55, 1.6, 0.55], '#ffd23a'); for (w = -1; w <= 1; w += 2) pen.part(f, 'box', [w * 0.36, -0.25, 0], [0.2, 1.4, 0.5], '#4c9a2c', { rz: -w * 0.25 }); }
        else if (kind === 5) { pen.part(f, 'box', [0, -0.5, 0], [1.6, 0.4, 1.2], TEZ); pen.part(f, 'box', [0, -0.1, 0], [1.1, 0.4, 0.9], '#ffebc2'); pen.part(f, 'box', [0, 0.3, 0], [0.7, 0.4, 0.6], TEZ); }
        else { pen.part(f, 'box', [0, 0.2, 0], [0.8, 0.9, 0.7], '#ffe27a'); pen.part(f, 'box', [0, -0.4, 0], [1.0, 0.3, 0.9], GOLD); }         // the idol: it knows
      }
    });
    var TEZ = '#b4503a';
    /* The wheel of the year in the Hall of Petals: twelve flowers and a hand
       that points at this month's.  It runs away while the gardens do. */
    reg('xo_yearwheel', function (spec, ctx) {
      var a = 0, v = 0;
      return {
        radius: 12,
        update: function (dt) { v = ease(v, DRIFT.st === 'loose' ? 2.6 : 0, 0.8, dt); a += v * dt; if (v < 0.02) a = ease(a, Math.round(a / TAU) * TAU, 1.5, dt); },
        draw: function (pen, t) {
          if (far(pen, spec.p) > 60) return;
          var R = spec.r || 3.4, f = frame(spec.p, spec.yaw || 0, 1), month = new Date().getMonth(), g = child(f, [0, 0, 0.16], 0, 0, a + month * TAU / 12), cols = ['#ffffff', PINK, VIOLET, MAG, CORAL, SUN, '#e0261c', TURQ, '#2a8ae8', '#ffd23a', MARI, '#3ac85a'];
          pen.part(f, 'cyl', [0, 0, 0], [R * 2, 0.3, R * 2], GOLD, { rx: Math.PI / 2 }); pen.part(f, 'cyl', [0, 0, 0.06], [R * 1.86, 0.3, R * 1.86], TURQD, { rx: Math.PI / 2 });
          pen.part(f, 'cyl', [0, 0, 0.1], [R * 1.1, 0.3, R * 1.1], MAG, { rx: Math.PI / 2 }); pen.part(f, 'box', [0, 0, 0.26], [R * 0.78, R * 0.78, 0.04], SUN, { dec: 'xo_sun' });
          for (var k = 0; k < 12; k++) {
            var h = child(g, [0, 0, 0], 0, 0, -k * TAU / 12), on = k === month && v < 0.1, s = on ? 1.25 + Math.sin(t * 3) * 0.1 : 1;
            pen.part(h, 'cyl', [0, R * 0.74, 0.08], [0.95 * s, 0.14, 0.95 * s], cols[k], { rx: Math.PI / 2 }); pen.part(h, 'cyl', [0, R * 0.74, 0.17], [0.4 * s, 0.1, 0.4 * s], k % 2 ? SUN : CORAL, { rx: Math.PI / 2 });
          }
          pen.part(f, 'cone', [0, R + 0.35, 0.3], [0.8, 0.9, 0.3], '#fff2d8', { rx: Math.PI });
        }
      };
    });
    /* The one on the gate's brow with the great shell: a look out over the
       water, and when the gardens stir, the conch. */
    still('xo_conch', 30, function (pen, t, spec, ctx) {
      if (far(pen, spec.p) > 220) return;
      var blow = DRIFT.st === 'warned' || (DRIFT.st === 'loose' && mod(t, 6) < 2.4), yaw = (spec.yaw || 0) + Math.sin(t * 0.25) * 0.5, f = frame(spec.p, yaw, 1);
      var o = merge(idle(t, spec.seed || 0), { t: t, hat: plumes([TURQ, SUN, GOLD], 9, 2.6), kit: [{ k: 'scarf', c: CORAL }, { k: 'armband', c: GOLD }] });
      if (blow) { o.aimR = [-0.3, 2.6, 1.5]; o.aimL = [0.4, 2.5, 1.6]; o.lean = -0.18; o.nod = -0.3; } else { o.aimR = [-0.9, 0.7, 1.2]; }
      o.hold = function (p2, h) { p2.part(h, 'cone', [0.15, 0.05, 0.7], [0.95, 1.7, 0.85], '#ffd8c0', { rx: -Math.PI / 2 }); p2.part(h, 'sph', [0.15, 0.05, 1.3], [1.1, 0.9, 0.9], '#ffb898'); p2.part(h, 'cone', [0.15, 0.05, -0.2], [0.3, 0.6, 0.3], GOLD, { rx: -Math.PI / 2 }); };
      person(pen, f, o);
      if (blow) for (var k = 0; k < 3; k++) { var u = mod(t * 0.8 + k / 3, 1), q = point(f, [0, 5 + u * 2, 3 + u * 9]); pen.part(child(frame(q, yaw, 1), [0, 0, 0], Math.PI / 2 - 0.2, 0, 0), 'torus', [0, 0, 0], [1.4 + u * 7, 0.3, 1.4 + u * 7], '#fff2b8', { a: 0.6 * (1 - u) }); }
    });
    /* A small person of clay with a tall hat, fishing.  It is never in the
       same place twice running, and nobody has ever seen it go. */
    still('xo_gnome', 90, function (pen, t, spec, ctx, st) {
      st.pts = st.pts || pointsOf(spec);
      var n = st.pts.length, k = mod(Math.floor(t / 61) * 5, n), p = st.pts[k];
      if (far(pen, p) > 90) return;
      var f = frame(p, (spec.yaws || [])[k] || 0, 0.42), w = Math.sin(t * 1.4) * 0.06;
      pen.part(f, 'cyl', [0, 0.5, 0], [2.2, 1.0, 2.0], TURQD); pen.part(f, 'cyl', [0, 1.9, 0], [2.0, 2.2, 1.7], CORAL); pen.part(f, 'cyl', [0, 1.6, 0], [2.1, 0.4, 1.8], INK); pen.part(f, 'sph', [0, 3.5, 0], [1.6, 1.5, 1.5], '#e8d9b8');
      pen.part(f, 'cone', [0, 5.4, -0.1], [1.9, 3.2, 1.9], MAG, { rx: -0.08 }); pen.part(f, 'cone', [0, 2.6, 0.62], [1.2, 1.7, 0.7], '#ffffff', { rx: Math.PI });
      pen.part(f, 'cyl', [1.1, 2.2, 0.8], [0.5, 1.4, 0.5], CORAL, { rx: -1.1 });
      var tip = point(f, [1.2, 5.0 + w * 6, 6.2]), base = point(f, [1.1, 2.3, 1.4]); pen.rod(base, tip, 0.07, WOODC); pen.rod(tip, [tip[0], tip[1] - 2.6, tip[2]], 0.03, '#ffffff'); pen.part(frame([tip[0], tip[1] - 2.7, tip[2]], 0, 1), 'sph', [0, 0, 0], [0.28, 0.28, 0.28], '#e0261c');
    });

    // ------------------------------------------------------- boats and gardens
    /* The painted boats: poled round by the canals and the open lake, one
       behind the other.  Each holds back from a lane while a garden is in the
       way, or while any garden is loose; whoever has the pole ducks under
       the bridges. */
    var NAMES = ['xo_name0', 'xo_name1', 'xo_name2', 'xo_name3'];
    reg('xo_boats', function (spec, ctx) {
      var X = spec.x || 42, N = spec.north || -141, S = spec.south || 152, ox = spec.p[0], oz0 = spec.p[2], sides = LANES.map(function (l) { return l[0]; });
      var A = S - N, B = 2 * X, LOOP = 2 * (A + B), n = spec.n || 4, boats = [], seen = null;
      for (var i = 0; i < n; i++) boats.push({ s: LOOP * i / n + 20, v: 3.4, duck: 0, look: i });
      // where on the loop: down the west canal, over in the south, up the east one, back in the north; round the corners in arcs
      var at = function (s) {
        s = mod(s, LOOP);
        var c = 9, leg = [[-X, N, 0, 1, A], [-X, S, 1, 0, B], [X, S, 0, -1, A], [X, N, -1, 0, B]];
        for (var q = 0; q < 4; q++) {
          var L = leg[q];
          if (s <= L[4]) {
            var x = L[0] + L[2] * s, z = L[1] + L[3] * s, yaw = Math.atan2(L[2], L[3]), nx = leg[(q + 1) % 4], pv = leg[(q + 3) % 4];
            if (s > L[4] - c) { var k = (s - L[4] + c) / c * 0.5, w = k * k * 2 * c * 0.5; x += nx[2] * w - L[2] * w * 0.4; z += nx[3] * w - L[3] * w * 0.4; yaw += wrapA(Math.atan2(nx[2], nx[3]) - yaw) * smooth(k); }
            else if (s < c) { k = 0.5 + s / c * 0.5; w = (1 - k) * (1 - k) * 2 * c * 0.5; x -= pv[2] * w - L[2] * w * 0.4; z -= pv[3] * w - L[3] * w * 0.4; var py = Math.atan2(pv[2], pv[3]); yaw = py + wrapA(yaw - py) * smooth(k); }
            return [ox + x, oz0 + z, yaw, q];
          }
          s -= L[4];
        }
        return [ox - X, oz0 + N, 0, 0];
      };
      return {
        radius: 420, at: spec.p,
        update: function (dt, t) {
          if (dt > 0.2) dt = 0.2;
          if (seen === null) { seen = 1; boats.forEach(function (b, k) { b.s = mod(t * 3.4 + LOOP * k / n, LOOP); }); }
          boats.forEach(function (b, k) {
            var go = 3.4, p = at(b.s), z = p[1] - oz0, dir = p[3] === 0 ? 1 : (p[3] === 2 ? -1 : 0);
            if (dir) {
              var cx = p[0] - ox, bow = z + dir * 6.4, stern = z - dir * 6.4;
              for (var q = 0; q < 5; q++) {
                var near0 = sides[q] - dir * 9.4, G = DRIFT.gardens[q], busy = DRIFT.st === 'loose' || DRIFT.st === 'warned' || (G && Math.abs(G.x - cx) < 24);
                var ahead = (near0 - bow) * dir;                     // how far to the edge of the lane
                if (busy && ahead > -0.6 && ahead < 5) go = Math.min(go, Math.max(0, ahead - 0.4) * 1.2);
                else if (busy && (stern - (sides[q] + dir * 9.4)) * dir < 0 && ahead < 0) go = 6.5;       // out of the way
              }
              // under a bridge: down
              var under = false; [-114, -66, -22, 22, 66, 114].forEach(function (bz) { if (Math.abs(z - dir * 4.6 - bz) < 5.6) under = true; });
              b.duck = ease(b.duck, under ? 1 : 0, 4, dt);
            } else b.duck = ease(b.duck, 0, 4, dt);
            boats.forEach(function (o, m) { if (m !== k) { var gap = mod(o.s - b.s, LOOP); if (gap < 17) go = Math.min(go, Math.max(0, gap - 14)); } });
            b.v = ease(b.v, go, 1.6, dt); b.s = mod(b.s + b.v * dt, LOOP); b.pole = (b.pole || k) + dt * b.v * 0.42;
          });
        },
        draw: function (pen, t) {
          boats.forEach(function (b, k) {
            var p = at(b.s), y = WATER - 0.35 + Math.sin(t * 1.1 + k) * 0.05, P = [p[0], y, p[1]], d = far(pen, P); if (d > 300) return;
            var f = child(frame(P, p[2], 1), [0, 0, 0], Math.sin(t * 0.9 + k) * 0.012, 0, Math.sin(t * 1.3 + k * 2) * 0.02), c = [[CORAL, SUN, MAG], [TURQ, MAG, SUN], [VIOLET, SUN, CORAL], ['#2a8ae8', '#ffe27a', PINK]][k % 4];
            pen.part(f, 'box', [0, 0.2, 0], [3.0, 0.4, 10.4], '#a0683a');
            for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 1.62, 0.75, 0], [0.32, 1.2, 10.6], c[0]); pen.part(f, 'box', [s * 1.62, 1.42, 0], [0.46, 0.22, 10.8], c[1]); pen.part(f, 'box', [0, 0.9, s * 5.7], [3.2, 0.9, 1.2], c[1], { rx: -s * 0.3 }); }
            if (d > 170) return;
            // benches, a table with a cloth and flowers on it
            for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.1, 0.95, 0.2], [0.6, 0.2, 5.2], '#cf9a5e');
            pen.part(f, 'box', [0, 1.45, 0.2], [0.9, 0.12, 3.6], '#ffffff', { dec: 'xo_cloth' + (k % 3), dw: 1 }); pen.part(f, 'sph', [0, 1.75, 0.2], [0.7, 0.5, 0.7], c[2]);
            // the arch at the bow: low, for the bridges
            for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.5, 2.6, 3.9], [0.26, 2.4, 0.3], c[1]);
            pen.part(f, 'box', [0, 3.75, 3.9], [3.4, 0.8, 0.26], '#fff4d8', { dec: NAMES[k % 4] }); pen.part(child(f, [0, 3.75, 3.76], 0, Math.PI, 0), 'box', [0, 0, 0], [3.4, 0.8, 0.02], '#fff4d8', { dec: NAMES[k % 4] });
            for (s = 0; s < 7; s++) { var a = s / 6 * Math.PI; pen.part(f, 'sph', [-Math.cos(a) * 1.6, 4.1 + Math.sin(a) * 0.45, 3.9], [0.66, 0.56, 0.66], [MARI, c[2], SUN][s % 3]); }
            var M = global.Mannequin; if (!M || d > 130) return;
            // whoever is out for the day
            for (s = -1; s <= 1; s += 2) person(pen, child(f, [s * 1.1, 1.05, 0.9 - s * 1.1], 0, -s * 1.35, 0), merge(s > 0 ? M.sip(t, k * 3) : M.talk(t, k + 2, 1), look(k * 2 + s + 1), { t: t, sit: 'chair', seat: 0.06, hold: s > 0 ? 'mug' : null }));
            // the poler in the stern: push, walk the pole up, push
            var u = mod(b.pole || 0, 1), push = Math.sin(u * TAU), stand = child(f, [0.4, 0.5, -4.6], 0, 0, 0);
            person(pen, stand, merge(M.idle(t, k), { t: t, bob: -b.duck * 1.15, lk: b.duck * 1.5, rk: b.duck * 1.5, ll: -b.duck * 0.75, rl: -b.duck * 0.75, lean: 0.15 + push * 0.16 + b.duck * 0.75, nod: b.duck * 0.3, aimR: [-0.9, 1.7 + push * 0.4 - b.duck, 1.0], aimL: [-0.5, 0.9 + push * 0.4 - b.duck * 0.5, 1.2], hat: sombrero('#f0d890', c[0]), kit: [{ k: 'neckerchief', c: c[2] }] }));
            var hi = point(stand, [-1.2, 5.6 - b.duck * 4.4, 0.6 + push * 0.6 + b.duck * 4]), lo = point(stand, [-1.7, -2.6, -1.6 - push * 0.9]); pen.rod(hi, lo, 0.16, '#cf9a5e');
            // the wake
            if (b.v > 0.6) for (s = 0; s < 4; s++) { var w = mod(t * 0.5 + s / 4, 1); pen.part(child(f, [0, 0.36, -5.8 - w * 5], 0, 0, 0), 'torus', [0, 0, 0], [2.4 + w * 3.4, 0.16, 1.6 + w * 2], '#eafffc', { a: 0.4 * (1 - w) }); }
          });
        }
      };
    });
    /* What lives on a garden, and what holds it.  It draws where the garden
       is, not where the map moored it. */
    reg('xo_garden', function (spec, ctx) {
      var i = spec.i || 0, crop = spec.crop, colour = spec.colour || MARI, slack = 0;
      return {
        radius: 150,
        draw: function (pen, t) {
          var G = DRIFT.gardens[i] || { dx: 0, dz: 0, v: 0 }, p = [spec.p[0] + (G.dx || 0), spec.p[1], spec.p[2] + (G.dz || 0)], d = far(pen, p);
          if (d > 260) return;
          var f = frame(p, 0, 1), M = global.Mannequin, moving = Math.abs(G.v || 0) > 0.3;
          slack = ease(slack, DRIFT.st === 'moored' ? 1 : 0, 3, 0.03);
          // the ribbons on its poles
          for (var s = -1; s <= 1; s += 2) {
            var pf = child(f, [s * 9.7, 9.1, -s * 5.3], 0, moving ? (G.v > 0 ? -Math.PI / 2 : Math.PI / 2) : t * 0.3, 0);
            for (var k = 0; k < 4; k++) { pen.part(pf, 'box', [0, -0.1 * k + Math.sin(t * 4 + k) * 0.15, 0.45 + k * 0.8], [0.06, 0.6, 0.86], [colour, SUN, MAG, TURQ][(k + i) % 4], { rx: Math.cos(t * 4 + k) * 0.2 }); }
          }
          // the ropes it is moored by
          if (slack > 0.3) [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (c) {
            var a = point(f, [c[0] * 11.2, 0.8, c[1] * 7.2]), b = point(f, [c[0] * 9.0, -0.1, c[1] * 9.1]); pen.rod(a, b, 0.14, '#e6cf9c');
          });
          else if (moving) for (k = 0; k < 8; k++) {
            // white water along the end it is going towards, petals off the other
            var u = mod(t * 0.9 + k / 8, 1), dir = G.v > 0 ? 1 : -1;
            pen.part(child(f, [dir * (12.4 + u * 1.6), -1.3, -7.5 + k * 2.1 + Math.sin(k + t) * 0.6], 0, 0, 0), 'sph', [0, 0, 0], [1.4 + u, 0.7 * (1 - u) + 0.1, 1.8], '#ffffff', { a: 0.65 * (1 - u) });
            pen.part(child(f, [-dir * (10 + u * 16), 1.4 + Math.sin(k * 3 + t * 2) * 1.0 - u, -7 + k * 2], t * 3 + k, t * 2, 0), 'box', [0, 0, 0], [0.34, 0.04, 0.26], [colour, SUN, MAG][k % 3]);
          }
          if (d > 110) return;
          // butterflies over the beds, bees among them, a hummingbird
          for (k = 0; k < 5; k++) {
            var bp = point(f, [Math.sin(t * 0.5 + k * 2.1 + i) * 8, 3.4 + Math.sin(t * 1.4 + k * 1.7) * 1.4, Math.cos(t * 0.43 + k * 1.3 + i) * 6]), fl = Math.abs(Math.cos(t * (9 + k) + k));
            pen.part(child(frame(bp, t * 0.6 + k * 1.3, 1), [0, 0, 0], -0.4, 0, 0), 'box', [0, 0, 0], [1.1 * (0.18 + fl), 0.02, 1.1], '#ffffff', STICK('xo_wings'));
          }
          if (d < 60) swarm(pen, point(f, [crop === 'coxcomb' ? 6 : -4, crop === 'coxcomb' ? 3.4 : 2.6, crop === 'coxcomb' ? 2.4 : 5]), 2.6, crop === 'coxcomb' ? 12 : 5, t, i);
          if (crop === 'chilli' || crop === 'dahlia') hummer(pen, point(f, [Math.sin(Math.floor(t / 2.2) * 2.4) * 5.5, 3.8 + Math.sin(t * 5) * 0.12, 5.4 * (mod(Math.floor(t / 2.2), 2) ? 1 : -1)]), t * 0.4, t, ['#12a878', '#1fd0a0']);
          if (!M) return;
          if (crop === 'maize') {
            // Grandmother, asleep in her rocking chair, who will not wake for this either
            var R = child(f, [-4.6, 0, 1.9], Math.sin(t * 1.1) * 0.09, 2.6, 0);
            pen.part(R, 'box', [0, 1.25, 0], [1.9, 0.2, 1.7], WOODC); pen.part(R, 'box', [0, 2.6, -0.85], [1.9, 2.8, 0.2], WOODC, { rx: -0.12 });
            for (s = -1; s <= 1; s += 2) { pen.part(R, 'box', [s * 0.85, 0.65, 0.6], [0.18, 1.2, 0.18], WOODC); pen.part(R, 'box', [s * 0.85, 0.65, -0.6], [0.18, 1.2, 0.18], WOODC); pen.part(R, 'box', [s * 0.85, 0.12, 0], [0.2, 0.2, 3.0], '#6e4224'); }
            person(pen, child(R, [0, 0.1, 0], 0, 0, 0), { t: t, sit: 'chair', seat: 1.25, lean: -0.1, nod: 0.4 + Math.sin(t * 1.1) * 0.05, aimL: [0.35, 0.5, 1.0], aimR: [-0.35, 0.5, 1.0], hat: sombrero('#f0d890', MAG), kit: [{ k: 'scarf', c: VIOLET }] });
          }
        }
      };
    });

    // ------------------------------------------------------------------ the air
    /* Petals coming down off the temple, round and round it. */
    still('xo_petals', 70, function (pen, t, spec) {
      if (far(pen, spec.p) > 200) return;
      for (var k = 0; k < 54; k++) {
        var u = mod(t * (0.03 + 0.02 * hash(k)) + hash(k * 3), 1), r = 14 + u * 34 + hash(k * 7) * 8, a = hash(k * 11) * TAU + t * 0.09 + u * 2.2, y = 34 - u * 33 + Math.sin(t + k) * 0.8;
        if (y < 7 && r < 34) r = 34 + hash(k) * 8;
        pen.part(child(frame([spec.p[0] + Math.sin(a) * r, spec.p[1] + y, spec.p[2] + Math.cos(a) * r], t * 1.4 + k, 1), [0, 0, 0], t * 1.9 + k, 0, Math.sin(t * 2 + k)), 'box', [0, 0, 0], [0.42, 0.04, 0.3], [MARI, SUN, MAG, '#ff7d10'][k % 4]);
      }
    });
    /* The sun on the water, wherever you are looking at it from. */
    still('xo_glitter', 400, function (pen, t, spec) {
      var e = pen.eye; if (!e || e[1] < WATER - 1) return;
      var C = 9, i0 = Math.floor(e[0] / C), j0 = Math.floor(e[2] / C);
      for (var i = -8; i <= 8; i++) for (var j = -8; j <= 8; j++) {
        var h = hash((i0 + i) * 13.7 + (j0 + j) * 7.3), tw = Math.sin(t * (1.6 + h * 2) + h * 40); if (tw < 0.72) continue;
        var x = (i0 + i + hash(h * 91)) * C, z = (j0 + j + hash(h * 57)) * C, lx = x - spec.p[0], lz = z - spec.p[2];
        if (Math.abs(lx) < 10.4 && lz > 67.6 && lz < 80.4 || Math.abs(Math.abs(lx) - 70) < 8.4 && lz > 61.6 && lz < 70.4 || Math.abs(lx) < 4.4 && lz > 11 && lz < 41) continue;
        pen.part(frame([x, WATER + 0.04, z], h * 3, 1), 'box', [0, 0, 0], [0.9 * tw, 0.02, 0.18], '#ffffff', { m: 'neon', a: 0.75 * (tw - 0.72) / 0.28 });
      }
    });
    /* The Smoker, smoking: more of it while the ground is uneasy. */
    reg('xo_plume', function (spec) {
      var big = 0;
      return { radius: 340, draw: function (pen, t) {
        big = ease(big, DRIFT.st === 'moored' ? 0 : 1, 0.5, 0.03);
        for (var k = 0; k < 14; k++) {
          var u = mod(t * 0.016 + k / 14, 1), s = 16 + u * (74 + big * 40);
          pen.part(frame([spec.p[0] + u * 150 + Math.sin(k * 2.3 + t * 0.05) * 12, spec.p[1] + 6 + Math.pow(u, 0.7) * (80 + big * 50), spec.p[2] + Math.cos(k * 1.7) * 10], 0, 1), 'sph', [0, 0, 0], [s * 1.3, s * 0.8, s], u < 0.12 ? '#ffd8b8' : (k % 2 ? '#ffffff' : '#f0ecf4'), { a: 0.72 * (1 - u) });
        }
      } };
    });
    /* Kites over the hills: great paper wheels, tails of knotted rag. */
    still('xo_kites', 120, function (pen, t, spec, ctx) {
      var s = spec.seed || 0, up = spec.up || 34, p = spec.p, k3 = [p[0] + (spec.side || 1) * (14 + Math.sin(t * 0.31 + s) * 9), p[1] + up + Math.sin(t * 0.5 + s * 2) * 4, p[2] + 10 + Math.cos(t * 0.27 + s) * 6];
      if (far(pen, k3) > 420) return;
      var f = child(frame(k3, Math.PI + Math.sin(t * 0.4 + s) * 0.4, 1), [0, 0, 0], 0.5 + Math.sin(t * 0.9 + s) * 0.12, 0, Math.sin(t * 0.7 + s) * 0.22), R = 7.4, c = [[MAG, SUN, TURQ], [TURQ, CORAL, SUN], [SUN, VIOLET, MAG]][s % 3];
      pen.part(f, 'box', [0, 0, 0], [R, R, 0.1], c[0]); pen.part(f, 'box', [0, 0, 0.01], [R, R, 0.1], c[1], { rz: Math.PI / 4 }); pen.part(f, 'box', [0, 0, 0.03], [R * 0.72, R * 0.72, 0.1], c[2], { rz: Math.PI / 8 });
      pen.part(f, 'box', [0, 0, 0.1], [R * 0.52, R * 0.52, 0.04], SUN, { dec: 'xo_sun' }); pen.part(child(f, [0, 0, -0.1], 0, Math.PI, 0), 'box', [0, 0, 0], [R * 0.52, R * 0.52, 0.04], SUN, { dec: 'xo_sun' });
      var a = point(f, [0, -R * 0.62, 0]);
      for (var k = 0; k < 8; k++) { var b = [a[0] + Math.sin(t * 2.2 - k * 0.6 + s) * 0.8, a[1] - 1.5, a[2] - 0.5]; pen.rod(a, b, 0.12, '#fff2d8', null, 'box'); pen.part(frame(b, k, 1), 'box', [0, 0, 0], [1.3, 0.3, 0.2], c[k % 3]); a = b; }
      if (far(pen, p) > 160) return;
      var M = global.Mannequin; if (!M) return;
      var yaw = facing(p, k3), fr = person(pen, frame(p, yaw, spec.scale || 0.8), merge(M.idle(t, s), look(s + 2), { t: t, nod: -0.45, aimL: [0.4, 1.9 + Math.sin(t * 2 + s) * 0.3, 1.4], aimR: [-0.4, 1.3 + Math.cos(t * 2 + s) * 0.3, 1.4] }));
      if (fr) pen.rod(point(fr.hand.l, [0, 0, 0]), k3, 0.05, '#ffffff');
    });
  }

  // ============================================= the drift, as you see it
  /* The rules (app/game/worlds/area_rules/plunder_bay/xochi.py) send where
     each garden is along its lane and how fast it goes; here it is drawn
     there, is solid there, and carries you and the treasure on it.  A garden
     is shown a little behind the server's, as far behind as everybody else
     is drawn, so whoever rides one stands still on its deck. */
  var EXT = global.PBTwists, GA = global.GameAudio;
  if (EXT && EXT.register) (function () {
    var STATES = ['moored', 'warned', 'loose', 'mooring'], LAG = 0.0875, TALL = 12.5, BODY = { w: 1.2, d: 0.9, h: 5.4 };
    var gardens = [], half = [12, 8], poles = [], ox = 0, oz = 0, solid = [], stamp = null, riding = -1, last = null, stepped = false, was = 'moored';
    var bursts = [], board = null;

    var place = function (g, x) {
      g.x = x; g.z = laneZ(g.i, x); g.dx = g.x - g.at; g.dz = g.z - g.zAt;
      for (var k = 0; k < g.solid.length; k++) {
        var b = g.solid[k], a = g.boxes[k];
        b.minX = a[0][0] + g.dx; b.maxX = a[1][0] + g.dx; b.minZ = a[0][2] + g.dz; b.maxZ = a[1][2] + g.dz;
      }
    };
    var onDeck = function (g, p, pad) {
      return Math.abs(p[0] - ox - g.x) <= half[0] + pad && Math.abs(p[2] - oz - g.z) <= half[1] + pad && p[1] >= DECK - 0.35 && p[1] <= DECK + TALL;
    };
    var loosed = function (api, g) { var on = api.arena.dynOn || {}; return on[g.key] === false; };
    /* One moment on: every garden along its lane, towards where the last
       word from the server puts it. */
    var sail = function (api, dt) {
      var tw = (api.ax() || {}).tw, t = api.now();
      if (tw && tw !== last) {
        last = tw; DRIFT.st = STATES[tw[0]] || 'moored';
        gardens.forEach(function (g) { var e = tw[g.i + 1]; if (!e) return; g.sx = e[0]; g.sv = e[1] || 0; g.seen = t; g.hands = [e[2] || 0, e[3] || 0]; });
      }
      gardens.forEach(function (g) {
        if (!loosed(api, g)) { if (g.x !== g.at) place(g, g.at); g.v = 0; g.sx = g.at; g.sv = 0; return; }
        var age = Math.min(0.3, t - g.seen), want = clamp(g.sx + g.sv * (age - LAG), -62, 62), x = g.x + g.sv * dt;
        if (Math.abs(want - x) > 7) x = want;
        x += (want - x) * Math.min(1, dt * 7);
        if (Math.abs(x - want) < 0.004 && !g.sv) x = want;
        g.v = g.sv; if (x !== g.x) place(g, clamp(x, -62, 62));
      });
    };
    /* The blocks of whichever gardens are loose from the map, among what is
       solid to this browser. */
    var settle = function (api) {
      var ph = api.physics(); if (!ph) return;
      var mine = gardens.filter(function (g) { return loosed(api, g); });
      if (ph.dynamic && ph.dynamic === stamp && solid.length === mine.length) return;
      var base = (ph.dynamic || []).filter(function (b) { return !b.xo; }); solid = mine;
      stamp = ph.dynamic = mine.reduce(function (all, g) { return all.concat(g.solid); }, base);
    };
    /* You, in the way of a garden: aside if it only brushed you, or up onto
       it -- the same as the rules do it for the bots. */
    var makeRoom = function (api, local, g) {
      var p = local.pos, gx = ox + g.x, gz = oz + g.z, ph = api.physics();
      if (!ph || Math.abs(p[0] - gx) > half[0] + 2 || Math.abs(p[2] - gz) > half[1] + 2 || p[1] > DECK + TALL || p[1] < DECK - 5) return;
      var tops = [], hit = false;
      g.solid.forEach(function (b) {
        if (b.maxX > p[0] - BODY.w && b.minX < p[0] + BODY.w && b.maxY > p[1] + 0.05 && b.minY < p[1] + BODY.h && b.maxZ > p[2] - BODY.d && b.minZ < p[2] + BODY.d) {
          hit = true; if (b.maxY > p[1] && b.maxY <= p[1] + 4) tops.push(b.maxY);
        }
      });
      if (!hit) return;
      var spots = [], ahead = p[0] > gx ? 1 : -1;
      if (Math.abs(p[2] - gz) > half[1] - 0.3) spots.push([p[0], p[1], gz + (p[2] > gz ? 1 : -1) * (half[1] + BODY.d + 0.02)]);
      tops.sort(function (a, b) { return a - b; }).forEach(function (y) { spots.push([p[0], y + 0.02, p[2]]); });
      spots.push([gx + ahead * (half[0] - 1.9), DECK + 0.02, clamp(p[2], gz - 3.2, gz + 3.2)]); spots.push([gx + ahead * (half[0] + BODY.w + 0.05), p[1], p[2]]);
      for (var k = 0; k < spots.length; k++) if (!ph.blocked(spots[k][0], spots[k][1], spots[k][2])) {
        if (spots[k][1] > p[1] + 0.5) { api.toast('The garden scoops you up onto its deck'); api.playAt('pb_xochi_gulp', p, 0.7); local.vel[1] = Math.max(0, local.vel[1]); }
        p[0] = spots[k][0]; p[1] = spots[k][1]; p[2] = spots[k][2]; return;
      }
    };
    var poleNear = function (api) {
      if (riding < 0) return -1;
      var g = gardens[riding], p = api.myPos();
      for (var k = 0; k < poles.length; k++) if (Math.abs(p[1] - DECK) < 2.4 && Math.hypot(p[0] - ox - g.x - poles[k][0], p[2] - oz - g.z - poles[k][1]) <= 3.4) return k;
      return -1;
    };
    /* Treasure and the X on a garden go with it. */
    var cargo = function (api) {
      var all = api.items() || {};
      Object.keys(all).forEach(function (id) {
        var it = all[id]; if (!it || !it.p) return;
        if (it.xo === undefined) {
          it.xo = -1;
          gardens.forEach(function (g) {
            if (!loosed(api, g)) return;
            var dx = it.p[0] - ox - g.sx, dz = it.p[2] - oz - laneZ(g.i, g.sx);
            if (Math.abs(dx) <= half[0] + 0.5 && Math.abs(dz) <= half[1] + 0.5 && it.p[1] >= DECK - 0.35 && it.p[1] < DECK + TALL) {
              var k = g.cargo[id]; it.xo = g.i; it.at = k && Math.hypot(k[0] - dx, k[1] - dz) < 1.6 ? k : [dx, dz]; g.cargo[id] = it.at;
            }
          });
        }
        if (it.xo >= 0) { var g = gardens[it.xo]; it.p = [ox + g.x + it.at[0], it.p[1], oz + g.z + it.at[1]]; }
      });
      gardens.forEach(function (g) { g.digs.forEach(function (d) { d.m.p = [d.p[0] + g.dx, d.p[1], d.p[2] + g.dz]; }); });
    };
    /* The board at the top: five lanes, the Corsairs' shore to the left, the
       Buccaneers' to the right, and a flower where each garden is. */
    var boardNode = function () {
      if (board || !global.document || !global.document.body) return board;
      board = global.document.createElement('div');
      board.style.cssText = 'position:fixed;left:50%;top:84px;width:196px;margin-left:-98px;pointer-events:none;z-index:5;opacity:0;transition:opacity 0.4s;' +
        'border-radius:10px;background:rgba(16,52,58,0.62);padding:7px 14px 5px;box-sizing:border-box;font:bold 11px sans-serif;color:#fff2d0;';
      board.innerHTML = gardens.map(function (g) {
        return '<div style="position:relative;height:13px"><div style="position:absolute;left:0;right:0;top:5px;height:3px;border-radius:2px;background:linear-gradient(90deg,#d8402e,#2aa8a0 30%,#2aa8a0 70%,#3a82e0)"></div>' +
          '<div class="xo" style="position:absolute;top:0;width:17px;height:13px;margin-left:-8px;border-radius:7px;text-align:center;line-height:13px;font-size:10px;color:#3a1020;background:' + g.colour + '"></div></div>';
      }).join('');
      global.document.body.appendChild(board);
      return board;
    };
    var setBoard = function (show) {
      var node = show ? boardNode() : board; if (!node) return;
      node.style.opacity = show ? '1' : '0';
      if (!show) return;
      var dots = node.querySelectorAll('.xo');
      gardens.forEach(function (g, i) {
        if (!dots[i]) return;
        var over = g.hands[1] - g.hands[0];
        dots[i].style.left = ((g.x + 62) / 124 * 100).toFixed(1) + '%'; dots[i].textContent = DRIFT.st !== 'loose' || !over ? '' : (over > 0 ? '›' : '‹');
        dots[i].style.outline = riding === i ? '2px solid #ffffff' : 'none';
      });
    };

    EXT.register('drift', {
      text: { warn: 'THE CONCH IS SOUNDING', warnSub: 'Down in its pool the Old One turns over -- get aboard a garden!', on: 'THE GARDENS ARE ADRIFT',
              onSub: 'The crew with more hands aboard pushes it home. Hold E at a striped pole to push three times as hard',
              off: 'The water is still again -- the gardens come in to their docks', colour: '#ff9a14', chip: 'ADRIFT' },
      startShake: true,
      map: function (api) {
        var d = (api.ex() || {}).drift, c = api.centre(), dyn = api.arena.dynamic || {}, digs = ((((api.client.map || {}).markers || {}).points || {}).dig) || [];
        gardens = []; DRIFT.gardens = gardens; DRIFT.st = 'moored'; riding = -1; last = null; stamp = null; bursts = []; ox = c[0]; oz = c[2];
        if (board && board.parentNode) board.parentNode.removeChild(board);
        board = null;
        if (!d) return;
        half = d.half; poles = d.poles;
        d.gardens.forEach(function (e, i) {
          var D = dyn[e.key] || { parts: [], boxes: [] };
          var g = { i: i, key: e.key, at: e.at, zAt: laneZ(i, e.at), x: e.at, z: laneZ(i, e.at), dx: 0, dz: 0, v: 0, sx: e.at, sv: 0, seen: 0, hands: [0, 0], colour: e.colour, said: e.said, name: e.name,
                    parts: D.parts || [], boxes: D.boxes || [], cargo: {}, digs: [] };
          g.solid = g.boxes.map(function (b) { return { minX: b[0][0], minY: b[0][1], minZ: b[0][2], maxX: b[1][0], maxY: b[1][1], maxZ: b[1][2], xo: 1 }; });
          digs.forEach(function (m) { if (e.digs.indexOf(m.i) >= 0) { if (!m.home) m.home = m.p.slice(); g.digs.push({ m: m, p: m.home }); } });
          gardens.push(g);
        });
      },
      reset: function () { riding = -1; last = null; bursts = []; DRIFT.st = 'moored'; was = 'moored'; gardens.forEach(function (g) { g.cargo = {}; g.hands = [0, 0]; g.v = 0; }); setBoard(false); },
      message: function (msg, api) {
        if (msg.k === 'tw_home') {
          var g = gardens[msg.i]; if (!g) return;
          var ours = msg.team === api.myTeam(), me = (msg.by || []).indexOf(api.client.myId) >= 0;
          if (me) api.banner(g.name + ' IS HOME!', 'You brought ' + g.said + ' in -- grab the harvest', 'good', 2600);
          else api.toast((ours ? 'Your crew' : 'The other crew') + ' brought ' + g.said + ' home', ours ? 'good' : 'bad');
          api.playAt('pb_xochi_home', msg.p, 1); bursts.push({ g: msg.i, t: api.now() });
        } else if (msg.k === 'tw_pole' && msg.i >= 0 && gardens[msg.i]) api.playAt('pb_xochi_push', [ox + gardens[msg.i].x, DECK, oz + gardens[msg.i].z], 0.6);
      },
      /* After each step of your own body: the gardens move, and you with the
         one you stand on. */
      afterStep: function (local, result, dt, api) {
        if (!gardens.length) return;
        stepped = true;
        var p = local.pos, from = gardens.map(function (g) { return [g.x, g.z]; }), held = riding;
        if (result.grounded || riding >= 0) {
          riding = -1;
          for (var i = 0; i < gardens.length; i++) if (loosed(api, gardens[i]) && onDeck(gardens[i], p, 1.1) && (result.grounded || held === i)) { riding = i; break; }
        }
        sail(api, dt);
        if (riding >= 0) { p[0] += gardens[riding].x - from[riding][0]; p[2] += gardens[riding].z - from[riding][1]; }
        settle(api);
        gardens.forEach(function (g, k) { if (loosed(api, g) && (g.x !== from[k][0] || g.sv)) makeRoom(api, local, g); });
      },
      draw: function (r, dt, time, api) {
        if (!gardens.length) return;
        if (!stepped) { sail(api, Math.min(dt, 0.1)); settle(api); }
        stepped = false;
        cargo(api);
        var t = api.now(), eye = api.eye(), me = api.myPos(), st = DRIFT.st;
        if (st !== was) { if (st === 'warned' && api.client.audio) api.client.audio.play('pb_xochi_conch', { volume: 0.55 }); was = st; }
        gardens.forEach(function (g) {
          if (loosed(api, g)) { var off = [g.dx, 0, g.dz]; for (var k = 0; k < g.parts.length; k++) r.push(g.parts[k], off); }
          if (st !== 'loose') return;
          var d = Math.hypot(ox + g.x - eye[0], oz + g.z - eye[2]), red = g.hands[0], blue = g.hands[1];
          if (d > 130 || !(red + blue)) return;
          r.queueTag('xo' + g.i, red === blue ? 'LEVEL ' + red + ' - ' + blue : (red > blue ? '◄ ' + red + ' - ' + blue : red + ' - ' + blue + ' ►'), red === blue ? '#ffe7a0' : (red > blue ? '#ff7a66' : '#7ab8ff'), g.name, [ox + g.x, DECK + 12.6, oz + g.z], 1.5);
        });
        // a harvest: petals, high and wide
        bursts = bursts.filter(function (b) { return t - b.t < 3.2; });
        bursts.forEach(function (b) {
          var g = gardens[b.g], e = t - b.t;
          for (var k = 0; k < 46; k++) {
            var a = k * 2.4, v = 3 + hash(k) * 6, y = DECK + 2 + (9 + hash(k * 3) * 7) * e - 5.2 * e * e; if (y < DECK) continue;
            api.put(r, 'box', ox + g.x + Math.cos(a) * v * e, y, oz + g.z + Math.sin(a) * v * e, e * 4 + k, a, e * 5, 0.5, 0.06, 0.36, [g.colour, SUN, MAG, PINK][k % 4], 1, 0, 0);
          }
        });
        setBoard(st !== 'moored' && api.arena.phase === 'active');
        void me;
      },
      prompt: function (api) {
        if (riding < 0) return '';
        var k = poleNear(api);
        if (DRIFT.st === 'loose') return k >= 0 ? 'Hold E at the pole: push ' + gardens[riding].said + ' towards your ship' : 'You are pushing ' + gardens[riding].said + ' home -- the striped poles push harder';
        if (DRIFT.st === 'warned') return k >= 0 ? 'Stand by the pole -- hold E as soon as she is loose' : 'She is coming loose -- get to a striped pole';
        return '';
      },
      use: function (api) { return DRIFT.st === 'loose' && poleNear(api) >= 0; }
    });
  })();

  // =========================================================== the sounds
  if (GA && GA.register) {
    var conch = function (vol, f, gap) {
      this.tone({ type: 'sawtooth', freq: f * 0.94, freqEnd: f, dur: gap * 1.15, gain: 0.05 * vol }); this.tone({ type: 'sine', freq: f * 0.94, freqEnd: f, dur: gap * 1.2, gain: 0.16 * vol }); this.tone({ type: 'sine', freq: f * 1.5, freqEnd: f * 1.5, dur: gap, gain: 0.04 * vol });
    };
    GA.register('pb_xochi_conch', function (vol) { conch.call(this, vol, 174, 1.1); this.later(1150, function () { conch.call(this, vol, 196, 1.9); }); });
    GA.register('pb_twist_drift', function (vol) {
      conch.call(this, vol, 147, 0.9); this.later(900, function () { conch.call(this, vol, 220, 2.2); });
      this.noise({ filter: 'lowpass', freq: 160, freqEnd: 50, dur: 2.4, gain: 0.3 * vol }); this.later(500, function () { this.noise({ filter: 'bandpass', freq: 900, freqEnd: 300, dur: 1.8, gain: 0.1 * vol }); });
    });
    var run = function (notes, step, type, dur, gain) {
      return function (vol) {
        notes.forEach(function (n, k) { if (n) this.later(k * step, function () { this.tone({ type: type, freq: n, freqEnd: n * 0.995, dur: dur, gain: gain * vol }); }); }, this);
      };
    };
    GA.register('pb_xochi_home', run([523, 659, 784, 1047, 784, 1047, 1319], 105, 'triangle', 0.42, 0.1));
    GA.register('pb_xochi_marimba0', run([523, 659, 784, 659, 880, 784, 659, 523, 587, 698, 880, 698, 784, 0, 784, 0], 200, 'sine', 0.3, 0.09));
    GA.register('pb_xochi_marimba1', run([587, 698, 880, 698, 988, 880, 698, 587, 523, 659, 784, 1047, 784, 659, 523, 0], 200, 'sine', 0.3, 0.09));
    var band = function (tune, bass) {
      return function (vol) {
        tune.forEach(function (n, k) { if (n) this.later(k * 225, function () { this.tone({ type: 'sawtooth', freq: n, freqEnd: n, dur: 0.24, gain: 0.028 * vol }); this.tone({ type: 'square', freq: n * 1.25, freqEnd: n * 1.25, dur: 0.22, gain: 0.014 * vol }); }); }, this);
        bass.forEach(function (n, k) { this.later(k * 450, function () { this.tone({ type: 'triangle', freq: n, freqEnd: n * 0.98, dur: 0.3, gain: 0.11 * vol }); }); this.later(k * 450 + 225, function () { this.noise({ filter: 'highpass', freq: 5200, freqEnd: 4200, dur: 0.06, gain: 0.1 * vol }); }); }, this);
      };
    };
    GA.register('pb_xochi_band0', band([392, 0, 494, 587, 0, 587, 659, 587, 494, 0, 392, 440, 494, 0, 0, 0], [98, 147, 98, 147, 110, 147, 98, 147]));
    GA.register('pb_xochi_band1', band([440, 0, 523, 659, 0, 659, 740, 659, 587, 0, 440, 494, 587, 0, 0, 0], [110, 147, 110, 147, 98, 147, 110, 147]));
    GA.register('pb_xochi_band2', band([587, 659, 587, 494, 0, 494, 392, 0, 440, 494, 440, 370, 392, 0, 0, 0], [98, 147, 98, 123, 110, 147, 98, 98]));
    GA.register('pb_xochi_drum', function (vol) { this.tone({ type: 'sine', freq: 92, freqEnd: 52, dur: 0.34, gain: 0.34 * vol }); this.noise({ filter: 'lowpass', freq: 500, freqEnd: 120, dur: 0.1, gain: 0.2 * vol }); });
    GA.register('pb_xochi_drum2', function (vol) { this.tone({ type: 'sine', freq: 150, freqEnd: 96, dur: 0.22, gain: 0.2 * vol }); });
    GA.register('pb_xochi_rattle', function (vol) { for (var k = 0; k < 4; k++) this.later(k * 32, function () { this.noise({ filter: 'highpass', freq: 5600, freqEnd: 4200, dur: 0.045, gain: 0.13 * vol }); }); });
    GA.register('pb_xochi_ball', function (vol) { this.tone({ type: 'sine', freq: 200, freqEnd: 92, dur: 0.16, gain: 0.26 * vol }); this.noise({ filter: 'lowpass', freq: 800, freqEnd: 200, dur: 0.06, gain: 0.14 * vol }); });
    GA.register('pb_xochi_ole', function (vol) { for (var k = 0; k < 5; k++) this.tone({ type: 'sawtooth', freq: 230 + k * 41, freqEnd: 330 + k * 47, dur: 0.9, gain: 0.014 * vol }); this.noise({ filter: 'bandpass', freq: 1100, freqEnd: 1700, dur: 1.3, gain: 0.12 * vol }); });
    GA.register('pb_xochi_creak', function (vol) { this.tone({ type: 'sawtooth', freq: 128, freqEnd: 96, dur: 0.5, gain: 0.02 * vol }); this.later(260, function () { this.tone({ type: 'sawtooth', freq: 104, freqEnd: 142, dur: 0.42, gain: 0.018 * vol }); }); this.noise({ filter: 'bandpass', freq: 700, freqEnd: 500, dur: 0.9, gain: 0.06 * vol }); });
    GA.register('pb_xochi_gulp', function (vol) { this.tone({ type: 'sine', freq: 260, freqEnd: 620, dur: 0.11, gain: 0.16 * vol }); this.later(120, function () { this.tone({ type: 'sine', freq: 420, freqEnd: 780, dur: 0.08, gain: 0.1 * vol }); }); });
    GA.register('pb_xochi_croak', function (vol) { for (var k = 0; k < 5; k++) this.later(k * 46, function () { this.tone({ type: 'square', freq: 172, freqEnd: 128, dur: 0.036, gain: 0.05 * vol }); }); });
    GA.register('pb_xochi_snore', function (vol) { this.noise({ filter: 'lowpass', freq: 120, freqEnd: 300, dur: 1.9, gain: 0.36 * vol }); this.tone({ type: 'sawtooth', freq: 44, freqEnd: 60, dur: 1.7, gain: 0.07 * vol }); this.later(2300, function () { this.noise({ filter: 'bandpass', freq: 520, freqEnd: 190, dur: 1.5, gain: 0.1 * vol }); }); });
    GA.register('pb_xochi_push', function (vol) { this.noise({ filter: 'lowpass', freq: 700, freqEnd: 220, dur: 0.5, gain: 0.22 * vol }); this.tone({ type: 'sine', freq: 130, freqEnd: 92, dur: 0.3, gain: 0.1 * vol }); });
    [[294, 392, 330], [349, 294, 440], [262, 330, 392]].forEach(function (f, k) {
      GA.register('pb_xochi_call' + k, function (vol) { f.forEach(function (n, i) { this.later(i * 170, function () { this.tone({ type: 'triangle', freq: n, freqEnd: n * (i === 2 ? 1.14 : 0.97), dur: i === 2 ? 0.42 : 0.16, gain: 0.07 * vol }); }); }, this); });
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro && Intro.register) {
    Intro.register('pb_xochi', {
      name: 'Xochi Gardens',
      tagline: 'Flower gardens afloat on a volcano lake. When the conch sounds they come loose: push one home.',
      accent: '#ff9a14',
      cues: [[0.3, 'pb_xochi_conch', 0.7]],
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var K = Intro.kit, W = K.VW, H = K.VH, g = ctx.createLinearGradient(0, 0, 0, H), i;
        g.addColorStop(0, '#3f9df6'); g.addColorStop(0.6, '#fdeed4'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
        ctx.fillStyle = '#7277ae'; ctx.beginPath(); ctx.moveTo(W * 0.1, H * 0.6); ctx.lineTo(W * 0.3, H * 0.2); ctx.lineTo(W * 0.5, H * 0.6); ctx.fill();
        ctx.fillStyle = '#12b6b3'; ctx.fillRect(0, H * 0.6, W, H * 0.4);
        for (i = 0; i < 5; i++) {
          var x = ((i * 0.23 + t * 0.03) % 1.2 - 0.1) * W, y = H * (0.66 + i * 0.06);
          ctx.fillStyle = '#8f6238'; ctx.fillRect(x - 110, y, 220, 18); ctx.fillStyle = [MARI, MAG, SUN, PINK, '#f0361e'][i]; ctx.fillRect(x - 104, y - 16, 208, 16);
        }
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pb_xochi', {
      sky: { top: '#3f9df6', horizon: '#fdeed4', sun: [0.3, 0.66, 0.68], clouds: 0.36, tint: '#fff3d6' },
      camera: [[-34, 20, 52], [0, 8, 0], 50],
      build: function (parts, k) {
        k.box([0, -1.4, 0], [900, 0.8, 900], '#12b6b3');
        [[24, 6, CORAL], [19, 12, '#ffebc2'], [14, 18, CORAL], [9, 24, '#ffebc2']].forEach(function (t) { k.box([0, t[1] - 3, -14], [t[0] * 2, 6, t[0] * 2], t[2]); k.box([0, t[1] + 0.3, -14], [t[0] * 2, 0.6, t[0] * 2], MARI); });
        [[-26, 16, MAG], [4, 22, MARI], [30, 14, SUN]].forEach(function (g) { k.box([g[0], 0, g[1]], [20, 2, 12], '#8f6238'); k.box([g[0], 1.4, g[1]], [18, 1, 10], g[2]); });
      }
    });
  }
})(window);
