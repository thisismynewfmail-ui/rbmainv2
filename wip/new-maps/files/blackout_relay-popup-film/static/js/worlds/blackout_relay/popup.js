/* The Pop-Up Kingdom -- the die-cut shapes, prints, sounds, moving scenery,
   arrival scene and world-page picture of the Blackout Relay's storybook map
   (app/game/maps/relay/popup.py).

   Everything on this map is cut out of card, so the script brings shapes of
   its own: an outline is stamped out, its face carries the print and its
   edge and a narrow border round the print stay the card's own white (see
   ``cut`` below).  A map part or a rig asks for one by name, 'pk_flame' the
   way it would ask for 'box'.

   The rig kinds:
     popup_reader     whoever is reading the book, in bed, by lamplight: they
                      follow the words -- or whoever is carrying a flag --
                      with a finger, nod off, and cheer a capture
     popup_lamp       the reading lamp over the page, and the moth round it
     popup_wheel      the sky wheel (a volvelle) behind the head of the page:
                      day over one kingdom, night over the other; a capture
                      gives it a spin
     popup_cranes     folded cranes in flocks
     popup_dragon     the ember kingdom's dragon on its lair, on puppet
                      sticks: its head follows a carrier
     popup_owl        the frost kingdom's owl on its lair, likewise
     popup_quill      the quill in the margin, writing the match as it goes
     popup_pinwheel   the mill's pinwheel
     popup_gears      its card cogs, and the confetti they grind
     popup_press      the printing press at work, the posters drying
     popup_theatre    the picture stage: a play in three scenes, for ever
     popup_carousel   the carousel book's horses
     popup_boats      paper boats on the ink
     popup_waves      the violet pool's rows of card waves
     popup_worm       the bookworm, reading by the light of its own glow
     popup_marks      punctuation that floats about the burrow, glowing
     popup_comb       honeycomb-paper lanterns, opening and shutting
     popup_sprouts    grass and flowers that fold flat and spring up again
     popup_clock      the keep's clock (the time left in the round), its bell
     popup_strings    stars, clouds and a moon hung on strings
     popup_dolls      a chain of paper dolls, dancing
     popup_plane      a paper aeroplane, its pilot, and what it is towing
     popup_bunting    paper chains and pennants strung across
     popup_tabs       the pull tabs, being pulled
     popup_editor     the proof-reader scratching at a typing mistake (egg)
     popup_glint      light on the ink, and drips
     popup_turn       a chapter won: the ghost of a page goes right over
     popup_flurry     embers on one page, cut-paper snow on the other
     popup_deer       card deer that fall flat when somebody comes near
     popup_flutter    butterflies in the pressed garden
     popup_silverfish silverfish in the burrow and the tear
     popup_fish       blotting-paper fish, jumping
     popup_backbed    the bed beyond the book: toes under the quilt, a bear
                      with one button eye, a mug of cocoa, an alarm clock   */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, PI = Math.PI;
  var EDGE = '#fffaf0', CREAM = '#f8ecd0', GOLD = '#f2bc3a', INKY = '#33262a';
  var VIOLET = '#6a3fb0';
  var TEAM = { red: '#d8402a', blue: '#2468d0' };
  var NEON = { red: '#ff8a3a', blue: '#6ad0ff' };
  var INK = { red: '#c0202a', blue: '#1c3fb4' };

  function seeded(seed) {
    var s = seed % 2147483647;
    if (s <= 0) s += 2147483646;
    return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
  }

  // =========================================================== the shapes
  /* cut(name, outline, margin): a card with this outline ([x, y] pairs, any
     units, either way round).  The face inside ``margin`` takes a decal over
     its whole bounds; the margin and the card's edge read the one white spot
     every print of this map leaves in the corner of its cell.  An instance is
     sized by the outline's bounds, its thickness along z. */
  var SPOT = [3.2 / 128, 1 - 3.2 / 128];
  var S = global.Shapes, G = global.Geometry;

  function keep(name, b) {
    var done = S.finish(b);
    S.native[name] = done.size;
    S.centre[name] = done.centre;
    G.register(name, done.mesh);
  }

  function cut(name, outline, margin) {
    var b = S.extrude(outline, { depth: margin * 4, bevel: margin, smooth: 0.45 });
    var n = outline.length, count = b.p.length / 3;
    for (var k = 0; k < count; k++) {
      b.p[k * 3 + 2] = b.p[k * 3 + 2] > 0 ? 0.5 : -0.5;
      if (k < n * 2) continue;
      b.u[k * 2] = SPOT[0];
      b.u[k * 2 + 1] = SPOT[1];
      // four of a wall, then a border strip front and back, which lie flat
      var at = (k - n * 2) % 12;
      if (at > 3) {
        b.n[k * 3] = 0; b.n[k * 3 + 1] = 0; b.n[k * 3 + 2] = at < 8 ? 1 : -1;
      }
    }
    keep(name, b);
  }

  /* The outside of a heap of circles ([x, y, r]), as one outline: clouds,
     bushy trees.  ``floor`` cuts it off flat. */
  function heap(circles, floor) {
    var cx = 0, cy = 0, out = [];
    circles.forEach(function (c) { cx += c[0] / circles.length; cy += c[1] / circles.length; });
    circles.forEach(function (c, i) {
      for (var k = 0; k < 40; k++) {
        var a = k * TAU / 40, x = c[0] + Math.cos(a) * c[2], y = c[1] + Math.sin(a) * c[2];
        if (floor !== undefined && y < floor) continue;
        var hidden = circles.some(function (d, j) {
          return j !== i && Math.hypot(x - d[0], y - d[1]) < d[2] - 1e-6;
        });
        if (!hidden) out.push([x, y, Math.atan2(y - cy, x - cx)]);
      }
      if (floor !== undefined && c[1] - c[2] < floor) {
        var w = Math.sqrt(Math.max(0, c[2] * c[2] - (floor - c[1]) * (floor - c[1])));
        [c[0] - w, c[0] + w].forEach(function (x) {
          if (!circles.some(function (d, j) { return j !== i && Math.hypot(x - d[0], floor - d[1]) < d[2] - 1e-6; })) {
            out.push([x, floor, Math.atan2(floor - cy, x - cx)]);
          }
        });
      }
    });
    out.sort(function (p, q) { return p[2] - q[2]; });
    return out.map(function (p) { return [p[0], p[1]]; });
  }

  /* From p to q with two pulls (a cubic), ``n`` points without the last. */
  function bend(out, p, a, b, q, n) {
    for (var k = 0; k < n; k++) {
      var t = k / n, u = 1 - t;
      out.push([u * u * u * p[0] + 3 * u * u * t * a[0] + 3 * u * t * t * b[0] + t * t * t * q[0],
                u * u * u * p[1] + 3 * u * u * t * a[1] + 3 * u * t * t * b[1] + t * t * t * q[1]]);
    }
  }

  var FLAMES = [[0, 4, 8.6, 0.5], [4, 8, 11.0, -0.5], [8, 12, 8.8, 0.7], [12, 16, 12.0, -0.4], [16, 20, 8.0, 0.4]];
  var ICE = [[0, 3.4, 6.4, 0.4], [3.4, 7.8, 11.4, -0.4], [7.8, 11.2, 7.4, 0.5], [11.2, 16, 12.0, 0.2], [16, 20, 7.8, -0.5]];

  if (S && S.extrude && G && G.register) {
    /* A rubber stamp: nothing but one printed face (+z), read a hair inside
       its cell so that the next cell's ink never shows along the edge. */
    (function () {
      var e = 1.6 / 128, h = 0.5;
      G.register('pk_stamp', { positions: new Float32Array([-h, -h, h, h, -h, h, h, h, h, -h, h, h]),
                               normals: new Float32Array([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1]),
                               uvs: new Float32Array([e, e, 1 - e, e, 1 - e, 1 - e, e, 1 - e]), indices: new Uint16Array([0, 1, 2, 0, 2, 3]) });
    })();
    // a row of flames, five tongues to the strip, flat along the foot
    (function () {
      var out = [];
      FLAMES.forEach(function (f, i) {
        var x0 = f[0], x1 = f[1], w = x1 - x0, tip = [(x0 + x1) / 2 + f[3] * 2.0, f[2]];
        var v0 = i ? 3.4 : 2.6, v1 = i < 4 ? 3.4 : 2.6;
        bend(out, [x0, v0], [x0 + w * 0.02, f[2] * 0.62], [tip[0] - w * 0.42, f[2] * 0.66], tip, 6);
        bend(out, tip, [tip[0] + w * 0.12, f[2] * 0.72], [x1 - w * 0.05, f[2] * 0.6], [x1, v1], 6);
      });
      out.push([20, 2.6]); out.push([20, 0]); out.push([0, 0]);
      cut('pk_flame', out, 0.36);
    })();
    // a row of ice, straight edges only
    (function () {
      var out = [];
      ICE.forEach(function (f, i) {
        var x0 = f[0], w = f[1] - f[0], h = f[2], l = f[3];
        out.push([x0 + (i ? 0.1 : 0), 2.2]);
        out.push([x0 + w * 0.10, h * 0.70]);
        out.push([x0 + w * (0.5 + l * 0.4), h]);
        out.push([x0 + w * 0.90, h * 0.60]);
      });
      out.push([20, 2.2]); out.push([20, 0]); out.push([0, 0]);
      cut('pk_ice', out, 0.36);
    })();
    // three waves that curl over to the right
    (function () {
      var out = [];
      for (var i = 0; i < 3; i++) {
        var x = i * 8;
        bend(out, [x, 3.0], [x + 2.2, 3.2], [x + 3.2, 8.6], [x + 6.0, 8.6], 8);
        bend(out, [x + 6.0, 8.6], [x + 8.4, 8.6], [x + 9.0, 6.0], [x + 7.4, 5.4], 6);
        bend(out, [x + 7.4, 5.4], [x + 7.9, 6.6], [x + 6.4, 7.2], [x + 5.7, 6.2], 5);
        bend(out, [x + 5.7, 6.2], [x + 5.1, 4.6], [x + 6.4, 3.0], [x + 8, 3.0], 5);
      }
      out.push([24, 3.0]); out.push([24, 0]); out.push([0, 0]);
      cut('pk_wave', out, 0.3);
    })();
    cut('pk_cloud', heap([[3.6, 3.0, 3.4], [8.4, 5.4, 4.4], [13.4, 4.8, 3.9], [17.0, 2.9, 3.0], [10.5, 2.4, 3.6]], 0), 0.42);
    cut('pk_bush', heap([[3.4, 4.0, 3.4], [6.8, 7.6, 4.0], [10.6, 4.2, 3.5], [7.0, 3.0, 3.2], [3.6, 7.4, 2.7],
                         [10.4, 7.6, 2.8]]), 0.36);
    cut('pk_peaks', [[0, 0], [40, 0], [40, 5], [36, 10.4], [34, 9.2], [29.6, 16.4], [27, 14.4], [21, 22], [17.4, 15.6],
                     [15, 17], [9, 9.6], [6.6, 11.4], [0, 4]], 0.5);
    (function () {
      var out = [[40, 0]];
      for (var k = 0; k <= 40; k++) {
        var x = 40 - k;
        out.push([x, 4.4 + 3.1 * Math.sin(x * 0.27 + 0.6) + 1.7 * Math.sin(x * 0.61 + 2.0)]);
      }
      out.push([0, 0]);
      cut('pk_hills', out, 0.45);
    })();
    // a fir in four tiers
    (function () {
      var side = [[6.2, 0], [3.3, 5.0], [5.2, 4.7], [2.6, 10.0], [4.1, 9.7], [1.8, 14.6], [2.9, 14.4], [0, 20]];
      var out = side.slice();
      for (var k = side.length - 2; k >= 0; k--) out.push([-side[k][0], side[k][1]]);
      cut('pk_fir', out, 0.36);
    })();
    // the roofs of a town
    cut('pk_town', [[0, 0], [40, 0], [40, 6.4], [38, 9], [36, 6.4], [35, 6.4], [35, 10.4], [34.4, 10.4], [32, 14.8],
                    [29.6, 10.4], [29, 10.4], [29, 7], [26.6, 7], [26.6, 8.8], [25.4, 8.8], [25.4, 7], [22, 7],
                    [22, 12], [23, 12], [19.4, 20], [15.8, 12], [16.8, 12], [16.8, 8.2], [14, 11.4], [11.2, 8.2],
                    [10.4, 8.2], [10.4, 12.6], [8, 16.6], [5.6, 12.6], [5.6, 6], [4, 6], [2, 8.4], [0, 6]], 0.36);
    (function () {
      var burst = [], rays = [], k, a;
      for (k = 0; k < 32; k++) {
        a = k * TAU / 32;
        var r = k % 2 ? 0.74 : 1 - 0.10 * ((k * 7) % 3);
        burst.push([Math.cos(a) * 10 * r, Math.sin(a) * 7 * r]);
        r = k % 2 ? 7.2 : 10;
        rays.push([Math.cos(a) * r, Math.sin(a) * r]);
      }
      cut('pk_burst', burst, 0.32);
      cut('pk_sun', rays, 0.32);
    })();
    // a moon, a night or two off new
    (function () {
      var out = [], k, a;
      for (k = 0; k <= 26; k++) {
        a = PI * 0.36 + k * (PI * 1.28) / 26;
        out.push([Math.cos(a) * 10, Math.sin(a) * 10]);
      }
      for (k = 1; k < 20; k++) {
        a = PI * 1.4065 - k * (PI * 0.813) / 20;
        out.push([7.0 + Math.cos(a) * 9.456, Math.sin(a) * 9.456]);
      }
      cut('pk_moon', out, 0.36);
    })();
    // what somebody says, and the tail that says who
    (function () {
      var out = [], k, a;
      for (k = 0; k <= 36; k++) {
        a = -PI * 0.55 + k * (PI * 1.91) / 36;
        out.push([10 + Math.sign(Math.cos(a)) * Math.pow(Math.abs(Math.cos(a)), 0.7) * 10,
                  9 + Math.sign(Math.sin(a)) * Math.pow(Math.abs(Math.sin(a)), 0.8) * 5]);
      }
      out.push([6.0, 0]);
      cut('pk_bubble', out, 0.34);
    })();
    // a scalloped edge, straight along the top: lace, awnings, a valance
    (function () {
      var out = [[20, 3], [0, 3]], k, j;
      for (k = 0; k < 8; k++) {
        for (j = 0; j < 7; j++) {
          var a = PI + j * PI / 6;
          out.push([k * 2.5 + 1.25 + Math.cos(a) * 1.25, 1.35 + Math.sin(a) * 1.3]);
        }
      }
      cut('pk_scallop', out, 0.16);
    })();
    // one side of a pair of curtains, drawn back
    (function () {
      var out = [[0, 20], [0, 0], [3.6, 0]];
      bend(out, [3.6, 0], [3.8, 3.6], [2.4, 5.4], [2.8, 7.6], 6);
      bend(out, [2.8, 7.6], [4.6, 11.4], [10.4, 13.4], [12, 20], 10);
      out.push([12, 20]);
      cut('pk_curtain', out, 0.24);
    })();
    // a tuft of grass
    (function () {
      var out = [[14, 0]], blades = [[13.4, 3.2, 1.2], [11.6, 5.6, 0.8], [9.8, 4.2, 0.5], [8.4, 7.4, 0.3], [6.6, 5.0, -0.2],
                                     [5.0, 8.0, -0.5], [3.4, 4.6, -0.8], [1.8, 5.4, -1.2], [0.6, 2.8, -1.2]];
      blades.forEach(function (bl) {
        out.push([bl[0] + bl[2], bl[1]]);
        out.push([Math.max(0.4, bl[0] - 0.9), 1.3]);
      });
      out.push([0, 0]);
      cut('pk_grass', out, 0.16);
    })();
    // a boat folded out of a page
    cut('pk_boat', [[4.4, 0], [15.6, 0], [20, 5.0], [13.6, 5.0], [10, 10.4], [6.4, 5.0], [0, 5.0]], 0.2);
    // a gothic arch out of a square card: windows, cloisters
    (function () {
      var out = [[0, 0], [0, 12], [12, 12], [12, 0], [10, 0], [10, 5]];
      bend(out, [10, 5], [10, 7.8], [8.0, 9.6], [6, 10.6], 7);
      bend(out, [6, 10.6], [4.0, 9.6], [2, 7.8], [2, 5], 7);
      out.push([2, 5]); out.push([2, 0]);
      cut('pk_arch', out, 0.22);
    })();
    // a swallow-tailed pennant, its hoist on the left
    cut('pk_flag', [[0, 0], [10, 0.7], [7.6, 3.0], [10, 5.3], [0, 6]], 0.18);
    // paper torn across: straight on one side, a ragged fringe on the other
    (function () {
      var out = [[0, 0], [20, 0]], rnd = seeded(77);
      for (var k = 0; k <= 26; k++) out.push([20 - k * 20 / 26, 1.0 + rnd() * 1.4 + (k % 2) * 0.35]);
      cut('pk_torn', out, 0.05);
    })();
    // one of a chain of paper dolls: hands at the very edge, to hold
    (function () {
      var half = [[0, 10.0], [0.8, 9.8], [1.3, 9.0], [1.3, 8.2], [0.8, 7.5], [0.6, 7.2], [2.0, 6.8], [4.0, 6.5], [4.0, 5.3],
                  [1.6, 5.4], [2.5, 2.6], [1.5, 2.6], [1.5, 0], [0.5, 0], [0.45, 2.6]];
      var out = half.slice();
      for (var k = half.length - 1; k > 0; k--) out.push([-half[k][0], half[k][1]]);
      cut('pk_doll', out, 0.2);
    })();
    // half a wheel
    (function () {
      var out = [];
      for (var k = 0; k <= 40; k++) out.push([Math.cos(k * PI / 40) * 20, Math.sin(k * PI / 40) * 20]);
      cut('pk_half', out, 0.3);
    })();
    // one patch of a quilt, stuffed
    (function () {
      keep('pk_quilt', S.sheet(function (u, v) {
        var x = u * 2 - 1, z = v * 2 - 1;
        var up = Math.pow(1 - Math.pow(Math.abs(x), 5), 0.7) * Math.pow(1 - Math.pow(Math.abs(z), 5), 0.7);
        return [x, 0.34 * up, z];
      }, 8, 8, 0.02, true));
    })();
  }

  // =========================================================== the prints
  var T = global.Textures;
  if (T && T.registerPainter) {
    /* A print: what ``fn`` draws on a cell, and the white spot in its corner
       that the die-cut shapes read their edges from. */
    var print = function (name, fn) {
      T.registerPainter('popup_' + name, function (ctx) {
        ctx.lineJoin = 'round'; ctx.lineCap = 'round';
        fn(ctx);
        ctx.fillStyle = EDGE;
        ctx.fillRect(0, 0, 7, 7);
      });
    };
    /* The atlas only holds so many cells, and this map brings a typeface:
       when the server moves on, hand them back as the signs are. */
    if (T.dropSigns && !T.dropSigns.popup) {
      var drop = T.dropSigns;
      T.dropSigns = function () {
        drop.apply(T, arguments);
        Object.keys(T.slots).forEach(function (key) {
          if (key.indexOf('decal:popup_') !== 0) return;
          T.freeCells.push(T.slots[key].index);
          delete T.slots[key];
        });
      };
      T.dropSigns.popup = true;
    }

    // the grain of a sheet of card, a little shade where it leaves the page
    var grain = function (ctx, seed, foot) {
      var rnd = seeded(seed);
      for (var i = 0; i < 46; i++) {
        ctx.fillStyle = i % 2 ? 'rgba(255,255,255,0.10)' : 'rgba(70,30,30,0.07)';
        ctx.fillRect(rnd() * 124, rnd() * 124, 2 + rnd() * 5, 1);
      }
      if (foot) {
        var g = ctx.createLinearGradient(0, 128, 0, 76);
        g.addColorStop(0, 'rgba(50,20,40,0.30)'); g.addColorStop(1, 'rgba(50,20,40,0)');
        ctx.fillStyle = g; ctx.fillRect(0, 76, 128, 52);
      }
    };
    print('card', function (ctx) { grain(ctx, 11, true); });

    // the storybook's typeface, each letter filling its cell from side to side
    'abcdefghijklmnopqrstuvwxyz'.split('').concat([['stop', '.'], ['comma', ','], ['bang', '!'], ['tick', '\u2019'],
                                                    ['ask', '?'], ['dash', '-']]).forEach(function (l) {
      var name = l.length === 2 && l[0].length > 1 ? l[0] : l, ch = name === l ? l : l[1];
      T.registerPainter('popup_' + name, function (ctx) {
        ctx.font = 'bold 100px Georgia, "Times New Roman", "DejaVu Serif", serif';
        ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
        var w = ctx.measureText(ch).width || 60;
        ctx.fillStyle = INKY;
        ctx.save();
        ctx.scale(126 / w, 1);
        ctx.fillText(ch, 1, 91);
        ctx.restore();
      });
    });
    // the same letters cut in card, for the printer's blocks (white on the block)
    // the edges of a thousand pages, squeezed shut
    T.registerPainter('popup_edges', function (ctx) {
      var rnd = seeded(41);
      ctx.fillStyle = '#ffeec6'; ctx.fillRect(0, 0, 128, 128);
      for (var y = 0; y < 128; y += 3) {
        var k = rnd();
        ctx.fillStyle = k < 0.42 ? 'rgba(178,120,60,0.40)' : (k < 0.68 ? 'rgba(140,90,50,0.22)' : (k < 0.90 ? 'rgba(255,253,244,0.9)' :
          // a plate bound in here and there, its colour showing at the edge
          ['rgba(224,86,48,0.55)', 'rgba(48,112,210,0.45)', 'rgba(242,184,40,0.75)'][Math.floor(rnd() * 3)]));
        ctx.fillRect(0, y, 128, 1.4 + rnd() * 0.8);
      }
      for (var i = 0; i < 26; i++) {
        ctx.fillStyle = 'rgba(90,55,30,0.16)';
        ctx.fillRect(rnd() * 128, rnd() * 128, 14 + rnd() * 30, 1.2);
      }
    });
    // a page of somebody else's story, too small to read
    T.registerPainter('popup_lines', function (ctx) {
      var rnd = seeded(23);
      ctx.fillStyle = '#f8ecd0'; ctx.fillRect(0, 0, 128, 128);
      for (var y = 7; y < 124; y += 9) {
        var x = y % 27 === 7 ? 16 : 7, end = rnd() < 0.2 ? 70 : 121;
        while (x < end - 6) {
          var w = 5 + rnd() * 15;
          ctx.fillStyle = 'rgba(60,44,48,0.62)';
          ctx.fillRect(x, y, Math.min(w, end - x), 3.4);
          x += w + 3.6;
        }
      }
    });

    // ------------------------------------------------- on the cut shapes
    print('flame', function (ctx) {
      // each tongue again, smaller and hotter, twice
      [['rgba(255,214,96,0.75)', 0.72, 0.62], ['rgba(255,247,206,0.85)', 0.40, 0.36]].forEach(function (p) {
        ctx.fillStyle = p[0];
        FLAMES.forEach(function (f) {
          var u = 128 / 20, v = 128 / 12, xc = (f[0] + f[1]) / 2, w = (f[1] - f[0]) / 2 * p[1], h = f[2] * p[2];
          ctx.beginPath(); ctx.moveTo((xc - w) * u, 128);
          ctx.bezierCurveTo((xc - w) * u, 128 - h * 0.6 * v, (xc + f[3]) * u, 128 - h * 0.7 * v, (xc + f[3] * 1.6) * u, 128 - h * v);
          ctx.bezierCurveTo((xc + w * 0.4 + f[3]) * u, 128 - h * 0.66 * v, (xc + w) * u, 128 - h * 0.5 * v, (xc + w) * u, 128);
          ctx.fill();
        });
      });
    });
    print('ice', function (ctx) {
      ICE.forEach(function (f, i) {
        var u = 128 / 20, v = 128 / 12, x0 = f[0], w = f[1] - f[0], h = f[2];
        var tip = [(x0 + w * (0.5 + f[3] * 0.4)) * u, 128 - h * v];
        ctx.fillStyle = 'rgba(255,255,255,0.55)';
        ctx.beginPath(); ctx.moveTo(tip[0], tip[1] + 4); ctx.lineTo((x0 + w * 0.16) * u, 128 - h * 0.66 * v);
        ctx.lineTo((x0 + w * 0.42) * u, 128); ctx.lineTo((x0 + w * 0.52) * u, 128); ctx.fill();
        ctx.strokeStyle = 'rgba(255,255,255,0.75)'; ctx.lineWidth = 1.6;
        ctx.beginPath(); ctx.moveTo((x0 + w * 0.80) * u, 128 - h * 0.52 * v); ctx.lineTo((x0 + w * 0.66) * u, 128 - h * 0.1 * v); ctx.stroke();
        ctx.fillStyle = 'rgba(20,50,110,0.12)';
        ctx.beginPath(); ctx.moveTo(tip[0], tip[1] + 4); ctx.lineTo((x0 + w * 0.88) * u, 128 - h * 0.58 * v);
        ctx.lineTo((x0 + w * 0.94) * u, 128); ctx.lineTo((x0 + w * 0.62) * u, 128); ctx.fill();
      });
    });
    print('wave', function (ctx) {
      var u = 128 / 24.6, v = 128 / 8.6;
      ctx.lineWidth = 2.6;
      for (var i = 0; i < 3; i++) {
        for (var k = 0; k < 3; k++) {
          ctx.strokeStyle = ['rgba(255,255,255,0.85)', 'rgba(255,255,255,0.5)', 'rgba(255,255,255,0.28)'][k];
          var x = i * 8 + 0.6 + k * 0.4, d = 0.9 + k * 1.5;
          ctx.beginPath(); ctx.moveTo((x + 0.4) * u, 128 - (3.0 - d * 0.5) * v);
          ctx.bezierCurveTo((x + 2.6) * u, 128 - (3.4 - d * 0.6) * v, (x + 3.4) * u, 128 - (8.6 - d) * v, (x + 5.2) * u, 128 - (8.6 - d) * v);
          ctx.stroke();
        }
      }
      var g = ctx.createLinearGradient(0, 128, 0, 84);
      g.addColorStop(0, 'rgba(20,10,50,0.35)'); g.addColorStop(1, 'rgba(20,10,50,0)');
      ctx.fillStyle = g; ctx.fillRect(0, 84, 128, 44);
    });
    print('cloud', function (ctx) {
      ctx.strokeStyle = 'rgba(120,130,190,0.45)'; ctx.lineWidth = 3;
      [[30, 92, 15, 3.4, 5.4], [56, 70, 19, 3.3, 5.2], [88, 74, 17, 4.2, 6.1], [70, 104, 13, 3.4, 5.3], [104, 98, 11, 4.4, 6.2]]
        .forEach(function (c) { ctx.beginPath(); ctx.arc(c[0], c[1], c[2], c[3], c[4]); ctx.stroke(); });
      var g = ctx.createLinearGradient(0, 128, 0, 60);
      g.addColorStop(0, 'rgba(110,110,190,0.30)'); g.addColorStop(1, 'rgba(110,110,190,0)');
      ctx.fillStyle = g; ctx.fillRect(0, 60, 128, 68);
    });
    // needles, in little strokes that hang the way the boughs do
    print('fir', function (ctx) {
      var rnd = seeded(91);
      for (var i = 0; i < 90; i++) {
        var y = 14 + rnd() * 110, w = (y / 128) * 52, x = 64 + (rnd() * 2 - 1) * w, side = x < 64 ? -1 : 1;
        ctx.strokeStyle = i % 3 ? 'rgba(255,255,255,0.34)' : 'rgba(40,20,40,0.26)'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + side * 5, y + 6); ctx.stroke();
      }
    });
    // leaves, a pen stroke each
    print('leaves', function (ctx) {
      var rnd = seeded(67);
      for (var i = 0; i < 70; i++) {
        var x = 8 + rnd() * 112, y = 8 + rnd() * 112, a = rnd() * TAU;
        ctx.strokeStyle = i % 3 ? 'rgba(255,255,255,0.42)' : 'rgba(40,20,40,0.24)'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.arc(x, y, 4.4, a, a + 2.4); ctx.stroke();
      }
    });
    print('peaks', function (ctx) {
      // the snow on each top and the side the lamp does not reach
      var pt = function (x, y) { return [x * 3.2, 128 - y * 128 / 22]; };
      [[36, 10.4, 3], [29.6, 16.4, 4.4], [21, 22, 6.4], [15, 17, 3.2], [6.6, 11.4, 3.2]].forEach(function (p, i) {
        var a = pt(p[0], p[1]), h = p[2] * 5.4;
        ctx.fillStyle = 'rgba(40,20,70,0.16)';
        ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(a[0] + 22, 128); ctx.lineTo(a[0] - 4, 128); ctx.fill();
        ctx.fillStyle = 'rgba(255,253,246,0.95)';
        ctx.beginPath(); ctx.moveTo(a[0], a[1] - 2); ctx.lineTo(a[0] + h * 0.62, a[1] + h);
        ctx.lineTo(a[0] + h * 0.30, a[1] + h * 0.76); ctx.lineTo(a[0] + h * 0.06, a[1] + h * 1.12);
        ctx.lineTo(a[0] - h * 0.24, a[1] + h * 0.76); ctx.lineTo(a[0] - h * 0.60, a[1] + h * 0.98); ctx.fill();
      });
    });
    // lit windows and doors, for the roofs of a town
    print('town', function (ctx) {
      var win = function (x, y, w, h, c) {
        ctx.fillStyle = 'rgba(40,16,40,0.55)'; ctx.fillRect(x - 1.4, y - 1.4, w + 2.8, h + 2.8);
        ctx.fillStyle = c || '#ffe08a'; ctx.fillRect(x, y, w, h);
        ctx.fillStyle = 'rgba(40,16,40,0.55)'; ctx.fillRect(x + w / 2 - 0.6, y, 1.2, h);
      };
      [[100, 74], [100, 92], [22, 62], [30, 62], [22, 80], [60, 62], [68, 62], [56, 80], [70, 80], [62, 96], [44, 84], [44, 100],
       [118, 98], [80, 96], [88, 96], [4, 104], [10, 104]].forEach(function (w, i) {
        win(w[0], w[1], 5, 8, i % 4 === 3 ? '#fff6d8' : '');
      });
      win(24, 104, 9, 24, '#6a3a2a'); win(102, 108, 9, 20, '#6a3a2a');
      ctx.strokeStyle = 'rgba(40,16,40,0.30)'; ctx.lineWidth = 1.4;
      for (var y = 68; y < 128; y += 8) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(128, y); ctx.stroke(); }
    });
    // a sun with its eyes shut, a moon with one open
    var cheek = function (ctx, x, y) { ctx.fillStyle = 'rgba(255,110,90,0.45)'; ctx.beginPath(); ctx.arc(x, y, 8, 0, TAU); ctx.fill(); };
    print('sun', function (ctx) {
      ctx.strokeStyle = 'rgba(200,90,20,0.55)'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.arc(64, 64, 38, 0, TAU); ctx.stroke();
      cheek(ctx, 42, 76); cheek(ctx, 86, 76);
      ctx.strokeStyle = '#7a3a1a'; ctx.lineWidth = 3.6;
      ctx.beginPath(); ctx.arc(50, 58, 7, 0.2, PI - 0.2); ctx.stroke();
      ctx.beginPath(); ctx.arc(78, 58, 7, 0.2, PI - 0.2); ctx.stroke();
      ctx.beginPath(); ctx.arc(64, 72, 12, 0.35, PI - 0.35); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(64, 60); ctx.lineTo(61, 69); ctx.lineTo(66, 69); ctx.stroke();
    });
    print('moon', function (ctx) {
      ctx.fillStyle = 'rgba(110,130,200,0.30)';
      [[30, 36, 7], [22, 70, 9], [36, 100, 6], [52, 22, 4]].forEach(function (c) { ctx.beginPath(); ctx.arc(c[0], c[1], c[2], 0, TAU); ctx.fill(); });
      ctx.strokeStyle = '#3a3a7a'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.arc(50, 52, 6, 0.2, PI - 0.2); ctx.stroke();
      ctx.beginPath(); ctx.arc(52, 74, 10, 0.2, 1.9); ctx.stroke();
    });

    // ------------------------------------------- the castle's own prints
    print('window', function (ctx) {
      var g = ctx.createLinearGradient(0, 128, 0, 0);
      g.addColorStop(0, '#ffd070'); g.addColorStop(1, '#fff2c8');
      ctx.fillStyle = '#fff6e4'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#3a2a5a';
      ctx.beginPath(); ctx.moveTo(14, 122); ctx.lineTo(14, 58); ctx.quadraticCurveTo(14, 18, 64, 6);
      ctx.quadraticCurveTo(114, 18, 114, 58); ctx.lineTo(114, 122); ctx.fill();
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.moveTo(24, 114); ctx.lineTo(24, 60); ctx.quadraticCurveTo(24, 28, 64, 18);
      ctx.quadraticCurveTo(104, 28, 104, 60); ctx.lineTo(104, 114); ctx.fill();
      ctx.strokeStyle = '#3a2a5a'; ctx.lineWidth = 6;
      ctx.beginPath(); ctx.moveTo(64, 14); ctx.lineTo(64, 116); ctx.moveTo(22, 66); ctx.lineTo(106, 66); ctx.stroke();
      ctx.lineWidth = 3;
      for (var k = 0; k < 4; k++) { ctx.beginPath(); ctx.moveTo(24, 76 + k * 22); ctx.lineTo(104, 40 + k * 22); ctx.stroke(); }
    });
    print('clock', function (ctx) {
      ctx.fillStyle = '#fff8e6'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#c98f22'; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(64, 64, 58, 0, TAU); ctx.stroke();
      ctx.lineWidth = 1.6; ctx.beginPath(); ctx.arc(64, 64, 40, 0, TAU); ctx.stroke();
      ctx.fillStyle = '#3a2a5a'; ctx.font = 'bold 17px Georgia, serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'].forEach(function (n, i) {
        var a = i * TAU / 12 - PI / 2;
        ctx.save(); ctx.translate(64 + Math.cos(a) * 49, 64 + Math.sin(a) * 49); ctx.rotate(a + PI / 2);
        ctx.scale(0.72, 1); ctx.fillText(n, 0, 1); ctx.restore();
      });
      ctx.fillStyle = '#f2bc3a';
      for (var s = 0; s < 8; s++) {
        var b = s * TAU / 8;
        ctx.beginPath(); ctx.moveTo(64 + Math.cos(b) * 34, 64 + Math.sin(b) * 34);
        ctx.lineTo(64 + Math.cos(b + 0.24) * 14, 64 + Math.sin(b + 0.24) * 14);
        ctx.lineTo(64 + Math.cos(b - 0.24) * 14, 64 + Math.sin(b - 0.24) * 14); ctx.fill();
      }
    });
    // gold vines, the way a monk would have filled the corner of a page
    print('vine', function (ctx) {
      ctx.strokeStyle = '#f2bc3a'; ctx.lineWidth = 3.4;
      ctx.beginPath(); ctx.moveTo(6, 116); ctx.bezierCurveTo(40, 120, 20, 60, 60, 64); ctx.bezierCurveTo(100, 68, 82, 14, 122, 12); ctx.stroke();
      [[34, 92, 13, 0], [82, 62, 14, 2.4], [58, 40, 12, 3.6], [104, 40, 10, 1.0], [20, 56, 11, 4.4], [96, 96, 14, 5.2]].forEach(function (c) {
        ctx.beginPath();
        for (var k = 0; k < 24; k++) {
          var a = c[3] + k * 0.32, r = c[2] * (1 - k / 25);
          ctx[k ? 'lineTo' : 'moveTo'](c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r);
        }
        ctx.stroke();
      });
      ctx.fillStyle = '#fff2c0';
      [[14, 90], [48, 108], [72, 88], [112, 60], [40, 36], [86, 22], [70, 116], [116, 84], [10, 30]].forEach(function (p) {
        ctx.beginPath(); ctx.ellipse(p[0], p[1], 5.4, 3, p[0] * 0.3, 0, TAU); ctx.fill();
      });
    });
    // the two houses' beasts, on their shields
    print('ember', function (ctx) {
      ctx.fillStyle = 'rgba(120,20,20,0.35)'; ctx.beginPath(); ctx.arc(64, 64, 62, 0, TAU); ctx.fill();
      ctx.fillStyle = '#ffd25a';
      // a dragon, sitting up: tail, body, wing, neck, head and what it breathes
      ctx.beginPath(); ctx.moveTo(30, 104); ctx.quadraticCurveTo(8, 96, 16, 76); ctx.lineTo(24, 82); ctx.quadraticCurveTo(22, 94, 40, 96);
      ctx.lineTo(46, 72); ctx.quadraticCurveTo(48, 52, 62, 46); ctx.lineTo(60, 32); ctx.lineTo(70, 24); ctx.lineTo(72, 14); ctx.lineTo(78, 24);
      ctx.lineTo(98, 34); ctx.lineTo(96, 42); ctx.lineTo(78, 42); ctx.quadraticCurveTo(82, 60, 78, 76); ctx.lineTo(84, 104); ctx.lineTo(72, 104);
      ctx.lineTo(68, 88); ctx.lineTo(58, 104); ctx.fill();
      ctx.fillStyle = '#fff2c0';
      ctx.beginPath(); ctx.moveTo(56, 62); ctx.lineTo(24, 28); ctx.lineTo(26, 46); ctx.lineTo(14, 44); ctx.lineTo(24, 60); ctx.lineTo(16, 66);
      ctx.lineTo(52, 78); ctx.fill();
      ctx.fillStyle = '#ff8a2a';
      ctx.beginPath(); ctx.moveTo(100, 36); ctx.lineTo(118, 28); ctx.lineTo(112, 38); ctx.lineTo(122, 42); ctx.lineTo(108, 46); ctx.lineTo(112, 54); ctx.lineTo(98, 43); ctx.fill();
      ctx.fillStyle = '#7a1020'; ctx.beginPath(); ctx.arc(76, 31, 2.6, 0, TAU); ctx.fill();
    });
    print('frost', function (ctx) {
      ctx.fillStyle = 'rgba(16,30,100,0.35)'; ctx.beginPath(); ctx.arc(64, 64, 62, 0, TAU); ctx.fill();
      ctx.fillStyle = '#eaf6ff';
      ctx.beginPath(); ctx.moveTo(34, 36); ctx.lineTo(34, 14); ctx.lineTo(50, 26); ctx.lineTo(78, 26); ctx.lineTo(94, 14); ctx.lineTo(94, 36);
      ctx.quadraticCurveTo(102, 60, 96, 86); ctx.quadraticCurveTo(86, 110, 64, 112); ctx.quadraticCurveTo(42, 110, 32, 86);
      ctx.quadraticCurveTo(26, 60, 34, 36); ctx.fill();
      ctx.fillStyle = '#8ac4f0';
      [[24, 1], [104, -1]].forEach(function (w) {
        ctx.beginPath(); ctx.moveTo(w[0] + w[1] * 8, 54); ctx.quadraticCurveTo(w[0] - w[1] * 14, 78, w[0] + w[1] * 10, 106);
        ctx.quadraticCurveTo(w[0] + w[1] * 22, 86, w[0] + w[1] * 20, 60); ctx.fill();
      });
      ctx.fillStyle = '#2458b8';
      for (var r = 0; r < 3; r++) for (var c = 0; c < 4 - r % 2; c++) {
        ctx.beginPath(); ctx.arc(49 + c * 10 + (r % 2) * 5, 74 + r * 10, 4, 0, PI); ctx.fill();
      }
      [48, 80].forEach(function (x) {
        ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(x, 44, 13, 0, TAU); ctx.fill();
        ctx.fillStyle = '#ffb82a'; ctx.beginPath(); ctx.arc(x, 44, 9.4, 0, TAU); ctx.fill();
        ctx.fillStyle = '#16224e'; ctx.beginPath(); ctx.arc(x, 44, 5, 0, TAU); ctx.fill();
      });
      ctx.fillStyle = '#ff9a2a'; ctx.beginPath(); ctx.moveTo(58, 52); ctx.lineTo(70, 52); ctx.lineTo(64, 64); ctx.fill();
    });
    // a hem stitched all round, a little ornament down the middle
    print('stitch', function (ctx) {
      ctx.strokeStyle = 'rgba(255,244,214,0.9)'; ctx.lineWidth = 3; ctx.setLineDash([9, 6]);
      ctx.strokeRect(8, 6, 112, 116); ctx.setLineDash([]);
      ctx.fillStyle = 'rgba(255,214,110,0.85)';
      for (var y = 78; y < 116; y += 14) {
        ctx.beginPath(); ctx.moveTo(64, y - 6); ctx.lineTo(76, y); ctx.lineTo(64, y + 6); ctx.lineTo(52, y); ctx.fill();
      }
    });
    // honeycomb tissue, opened out
    print('comb', function (ctx) {
      ctx.strokeStyle = 'rgba(255,255,255,0.55)'; ctx.lineWidth = 2;
      for (var row = -1; row < 12; row++) for (var x = -1; x < 10; x++) {
        var px = x * 16 + (row % 2 ? 8 : 0), py = row * 12;
        ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px + 8, py + 6); ctx.lineTo(px + 8, py + 12); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(px + 8, py + 6); ctx.lineTo(px + 16, py); ctx.stroke();
      }
      ctx.fillStyle = 'rgba(0,0,0,0.07)';
      for (x = 0; x < 128; x += 16) ctx.fillRect(x, 0, 6, 128);
    });
    // where the glue goes
    print('tab', function (ctx) {
      ctx.fillStyle = '#fffaf0'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = 'rgba(120,130,150,0.55)'; ctx.lineWidth = 3;
      for (var k = -128; k < 128; k += 18) { ctx.beginPath(); ctx.moveTo(k, 128); ctx.lineTo(k + 128, 0); ctx.stroke(); }
      ctx.strokeStyle = 'rgba(90,100,120,0.8)'; ctx.setLineDash([10, 7]); ctx.strokeRect(5, 5, 118, 118); ctx.setLineDash([]);
    });
    // courses of brick, drawn with a ruler and an unsteady hand
    print('brick', function (ctx) {
      var rnd = seeded(13);
      ctx.strokeStyle = 'rgba(150,120,90,0.45)'; ctx.lineWidth = 2;
      for (var r = 0; r < 8; r++) {
        var y = r * 16 + 2;
        ctx.beginPath(); ctx.moveTo(0, y + rnd()); ctx.lineTo(128, y + rnd()); ctx.stroke();
        for (var x = r % 2 ? 0 : 16; x < 130; x += 32) { ctx.beginPath(); ctx.moveTo(x + rnd() * 2, y); ctx.lineTo(x + rnd() * 2, y + 16); ctx.stroke(); }
      }
      for (var k = 0; k < 9; k++) {
        ctx.fillStyle = 'rgba(214,176,130,0.30)';
        var br = Math.floor(rnd() * 8);
        ctx.fillRect(Math.floor(rnd() * 4) * 32 + (br % 2 ? 1 : 17), br * 16 + 3, 30, 14);
      }
    });
    // a doily: paper lace, holes and all
    print('lace', function (ctx) {
      ctx.fillStyle = 'rgba(255,253,246,0.96)'; ctx.fillRect(0, 0, 128, 128);
      ctx.globalCompositeOperation = 'destination-out';
      var hole = function (x, y, r, e) { ctx.beginPath(); ctx.ellipse(x, y, r, r * (e || 1), 0, 0, TAU); ctx.fill(); };
      for (var x = 0; x < 128; x += 32) {
        hole(x + 16, 40, 9, 1.3); hole(x, 78, 6); hole(x + 32, 78, 6); hole(x + 16, 80, 4); hole(x + 8, 16, 3); hole(x + 24, 16, 3);
        hole(x + 16, 104, 6); hole(x + 5, 104, 3); hole(x + 27, 104, 3);
      }
      ctx.globalCompositeOperation = 'source-over';
    });

    // ------------------------------------------------ shade and ornament
    // a soft shadow, darkest in the middle
    T.registerPainter('popup_shade', function (ctx) {
      for (var y = 0; y < 128; y += 2) for (var x = 0; x < 128; x += 2) {
        var dx = Math.max(0, Math.abs(x - 63) - 34) / 30, dy = Math.max(0, Math.abs(y - 63) - 34) / 30;
        var a = Math.max(0, 1 - Math.sqrt(dx * dx + dy * dy));
        a = a * a * (3 - 2 * a) * 0.36;
        if (a > 0.004) { ctx.fillStyle = 'rgba(52,24,58,' + a.toFixed(3) + ')'; ctx.fillRect(x, y, 2, 2); }
      }
    });
    // the gutter, where the two pages go down into the binding
    T.registerPainter('popup_gutter', function (ctx) {
      for (var x = 0; x < 128; x++) {
        var a = Math.pow(1 - Math.abs(x - 63.5) / 63.5, 2.2) * 0.5;
        ctx.fillStyle = 'rgba(60,28,62,' + a.toFixed(3) + ')'; ctx.fillRect(x, 0, 1, 128);
      }
    });
    // the border printed round a page
    T.registerPainter('popup_border', function (ctx) {
      ctx.fillStyle = '#f2bc3a'; ctx.fillRect(0, 10, 128, 7); ctx.fillRect(0, 111, 128, 7);
      ctx.strokeStyle = '#f2bc3a'; ctx.lineWidth = 7;
      ctx.beginPath();
      for (var x = -2; x <= 130; x += 2) ctx[x > -2 ? 'lineTo' : 'moveTo'](x, 64 + Math.sin(x * TAU / 64) * 26);
      ctx.stroke();
      ctx.fillStyle = '#fff2c0';
      [[16, 40], [48, 88], [80, 40], [112, 88]].forEach(function (p) {
        ctx.beginPath(); ctx.arc(p[0], p[1], 9, 0, TAU); ctx.fill();
        for (var k = 0; k < 5; k++) {
          var a = k * TAU / 5; ctx.beginPath(); ctx.arc(p[0] + Math.cos(a) * 9, p[1] + Math.sin(a) * 9, 5, 0, TAU); ctx.fill();
        }
      });
    });

    // ------------------------------------------------- the eggs and bits
    // a ruler: tenths, halves and wholes
    T.registerPainter('popup_ruler', function (ctx) {
      ctx.fillStyle = 'rgba(70,36,16,0.85)';
      for (var k = 0; k <= 10; k++) ctx.fillRect(k * 12.8 - 1, 0, 2.4, k % 10 === 0 ? 62 : (k === 5 ? 46 : 28));
      ctx.fillStyle = 'rgba(120,70,30,0.22)';
      for (k = 0; k < 7; k++) ctx.fillRect(0, 70 + k * 8, 128, 1.6);
    });
    // a doodle of a map that is not this one: a garden, a gnome, a cat
    T.registerPainter('popup_doodle', function (ctx) {
      ctx.strokeStyle = 'rgba(70,90,190,0.85)'; ctx.lineWidth = 2.4;
      ctx.strokeRect(6, 6, 116, 116);
      ctx.beginPath(); ctx.moveTo(10, 60); ctx.bezierCurveTo(40, 50, 60, 84, 118, 66); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(10, 66); ctx.bezierCurveTo(40, 56, 60, 90, 118, 72); ctx.stroke();
      ctx.beginPath(); ctx.ellipse(34, 30, 15, 9, 0, 0, TAU); ctx.stroke();
      ctx.beginPath(); ctx.arc(92, 34, 9, 0, TAU); ctx.moveTo(84, 28); ctx.lineTo(84, 18); ctx.lineTo(90, 25); ctx.moveTo(100, 28);
      ctx.lineTo(100, 18); ctx.lineTo(94, 25); ctx.stroke();
      for (var k = 0; k < 6; k++) { ctx.beginPath(); ctx.arc(20 + k * 7, 98 + (k % 2) * 4, 3.4, 0, TAU); ctx.moveTo(20 + k * 7, 101); ctx.lineTo(20 + k * 7, 112); ctx.stroke(); }
      ctx.beginPath(); ctx.moveTo(84, 112); ctx.lineTo(84, 98); ctx.lineTo(94, 88); ctx.lineTo(104, 98); ctx.lineTo(104, 112); ctx.closePath(); ctx.stroke();
      ctx.strokeStyle = 'rgba(210,50,60,0.95)'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(56, 26); ctx.lineTo(68, 40); ctx.moveTo(68, 26); ctx.lineTo(56, 40); ctx.stroke();
      ctx.lineWidth = 2; ctx.setLineDash([5, 5]); ctx.beginPath(); ctx.moveTo(62, 42); ctx.quadraticCurveTo(66, 76, 90, 86); ctx.stroke(); ctx.setLineDash([]);
    });
    // an old postage stamp: a flag, a price, half a postmark
    T.registerPainter('popup_stamp', function (ctx) {
      ctx.fillStyle = '#fffaf0'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#4a2a86';
      ctx.globalCompositeOperation = 'destination-out';
      for (var k = 0; k <= 128; k += 16) { [[k, 0], [k, 128], [0, k], [128, k]].forEach(function (p) { ctx.beginPath(); ctx.arc(p[0], p[1], 5, 0, TAU); ctx.fill(); }); }
      ctx.globalCompositeOperation = 'source-over';
      ctx.fillStyle = '#6a3fb0'; ctx.fillRect(13, 13, 102, 102);
      ctx.fillStyle = '#ffe6a8'; ctx.beginPath(); ctx.moveTo(36, 100); ctx.lineTo(36, 62); ctx.lineTo(44, 62); ctx.lineTo(44, 70); ctx.lineTo(54, 70);
      ctx.lineTo(54, 46); ctx.lineTo(64, 28); ctx.lineTo(74, 46); ctx.lineTo(74, 70); ctx.lineTo(84, 70); ctx.lineTo(84, 62); ctx.lineTo(92, 62); ctx.lineTo(92, 100); ctx.fill();
      ctx.fillStyle = '#6a3fb0'; ctx.fillRect(58, 84, 12, 16);
      ctx.fillStyle = '#fffaf0'; ctx.font = 'bold 17px Georgia, serif'; ctx.fillText('3d', 18, 32);
      ctx.strokeStyle = 'rgba(20,16,30,0.6)'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.arc(104, 100, 26, 0, TAU); ctx.stroke(); ctx.beginPath(); ctx.arc(104, 100, 18, 0, TAU); ctx.stroke();
    });
    // other people's stories, on a shelf
    T.registerPainter('popup_shelf', function (ctx) {
      var rnd = seeded(19), cols = ['#b5362c', '#2f6fb8', '#3c8a5a', '#e0a02e', '#7a4aa8', '#1f7f86', '#c85a86', '#f0e2c0', '#5a4a3e'];
      ctx.fillStyle = '#3a2418'; ctx.fillRect(0, 0, 128, 128);
      for (var row = 0; row < 2; row++) {
        var x = 2, foot = row * 64 + 60;
        while (x < 122) {
          var w = 7 + Math.floor(rnd() * 9), h = 38 + rnd() * 16;
          ctx.fillStyle = cols[Math.floor(rnd() * cols.length)]; ctx.fillRect(x, foot - h, w - 1, h);
          ctx.fillStyle = 'rgba(255,236,180,0.8)'; ctx.fillRect(x + 1.5, foot - h + 7, w - 4, 2.4); ctx.fillRect(x + 1.5, foot - 13, w - 4, 2.4);
          x += w;
        }
        ctx.fillStyle = '#8a5a34'; ctx.fillRect(0, foot, 128, 4);
      }
    });
    // a printer's type case: little drawers, each with its letter
    T.registerPainter('popup_case', function (ctx) {
      ctx.fillStyle = '#6e4526'; ctx.fillRect(0, 0, 128, 128);
      ctx.font = 'bold 15px Georgia, serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      var ch = 'etaoinshrdlucmfw';
      for (var i = 0; i < 16; i++) {
        var x = (i % 4) * 32, y = Math.floor(i / 4) * 32;
        ctx.fillStyle = '#a8713c'; ctx.fillRect(x + 2, y + 2, 28, 28);
        ctx.fillStyle = '#c08a50'; ctx.fillRect(x + 2, y + 2, 28, 4);
        ctx.fillStyle = '#fff2d4'; ctx.fillRect(x + 7, y + 8, 18, 14);
        ctx.fillStyle = '#33262a'; ctx.fillText(ch[i], x + 16, y + 15);
        ctx.fillStyle = '#f2bc3a'; ctx.fillRect(x + 12, y + 25, 8, 3);
      }
    });
    // what the press is printing: WANTED
    T.registerPainter('popup_poster', function (ctx) {
      ctx.fillStyle = '#f8ecd0'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#33262a'; ctx.textAlign = 'center';
      ctx.font = 'bold 25px Georgia, serif'; ctx.save(); ctx.translate(64, 27); ctx.scale(0.86, 1); ctx.fillText('WANTED', 0, 0); ctx.restore();
      ctx.fillRect(10, 33, 108, 2.4);
      // the flag, run off with
      ctx.fillStyle = '#6a3fb0'; ctx.beginPath(); ctx.moveTo(48, 40); ctx.lineTo(96, 52); ctx.lineTo(48, 68); ctx.fill();
      ctx.fillStyle = '#33262a'; ctx.fillRect(43, 38, 5, 54);
      ctx.font = 'bold 13px Georgia, serif'; ctx.fillText('ONE FLAG', 64, 107); ctx.font = '10px Georgia, serif'; ctx.fillText('answers to "ours"', 64, 120);
    });
    // the patches of a quilt: spots, stars, checks and sprigs
    var patch = function (name, fn) { T.registerPainter('popup_quilt_' + name, function (ctx) {
      fn(ctx);
      ctx.strokeStyle = 'rgba(255,250,235,0.75)'; ctx.lineWidth = 2; ctx.setLineDash([7, 5]); ctx.strokeRect(6, 6, 116, 116); ctx.setLineDash([]);
    }); };
    patch('spots', function (ctx) {
      ctx.fillStyle = 'rgba(255,250,235,0.85)';
      for (var y = 0; y < 5; y++) for (var x = 0; x < 5; x++) { ctx.beginPath(); ctx.arc(16 + x * 24 + (y % 2) * 12 - 6, 16 + y * 24, 5, 0, TAU); ctx.fill(); }
    });
    patch('stars', function (ctx) {
      ctx.fillStyle = 'rgba(255,226,140,0.9)';
      [[32, 34], [92, 30], [62, 66], [28, 98], [98, 96]].forEach(function (p) {
        ctx.beginPath();
        for (var k = 0; k < 10; k++) {
          var a = k * PI / 5 - PI / 2, r = k % 2 ? 5 : 12;
          ctx[k ? 'lineTo' : 'moveTo'](p[0] + Math.cos(a) * r, p[1] + Math.sin(a) * r);
        }
        ctx.fill();
      });
    });
    patch('check', function (ctx) {
      ctx.fillStyle = 'rgba(255,250,235,0.32)';
      for (var k = 0; k < 4; k++) { ctx.fillRect(k * 32 + 8, 0, 16, 128); ctx.fillRect(0, k * 32 + 8, 128, 16); }
    });

    // plush: a seam round every piece, and the nap of it
    T.registerPainter('popup_plush', function (ctx) {
      var rnd = seeded(53);
      for (var i = 0; i < 260; i++) {
        ctx.fillStyle = i % 2 ? 'rgba(255,240,210,0.10)' : 'rgba(70,40,10,0.08)';
        ctx.fillRect(rnd() * 126, rnd() * 124, 1.6, 3.2);
      }
      ctx.strokeStyle = 'rgba(80,46,18,0.40)'; ctx.lineWidth = 2; ctx.setLineDash([6, 4]); ctx.strokeRect(3, 3, 122, 122); ctx.setLineDash([]);
    });

    // -------------------------------------------------------- the beasts
    // paper scales, overlapping
    T.registerPainter('popup_scales', function (ctx) {
      for (var row = 8; row >= 0; row--) for (var x = -1; x < 9; x++) {
        var px = x * 16 + (row % 2 ? 8 : 0), py = row * 16;
        ctx.fillStyle = (row + x) % 3 === 0 ? 'rgba(255,210,90,0.45)' : 'rgba(255,255,255,0.10)';
        ctx.strokeStyle = 'rgba(80,10,20,0.55)'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.arc(px + 8, py, 9, 0, PI); ctx.fill(); ctx.stroke();
      }
    });
    T.registerPainter('popup_feathers', function (ctx) {
      for (var row = 8; row >= 0; row--) for (var x = -1; x < 7; x++) {
        var px = x * 22 + (row % 2 ? 11 : 0), py = row * 16;
        ctx.fillStyle = (row * 2 + x) % 3 === 0 ? 'rgba(60,120,210,0.40)' : 'rgba(255,255,255,0.35)';
        ctx.strokeStyle = 'rgba(40,80,160,0.50)'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(px, py); ctx.quadraticCurveTo(px + 2, py + 18, px + 11, py + 22); ctx.quadraticCurveTo(px + 20, py + 18, px + 22, py); ctx.fill(); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(px + 11, py + 2); ctx.lineTo(px + 11, py + 18); ctx.stroke();
      }
    });
    // a wing as it is drawn on the sheet, ribs and all: only the wing is ink
    T.registerPainter('popup_wing', function (ctx) {
      ctx.fillStyle = '#fffaf0';
      var wing = function (g) {
        ctx.beginPath(); ctx.moveTo(4 + g, 30 + g); ctx.quadraticCurveTo(40, 2 + g, 122 - g, 8 + g); ctx.quadraticCurveTo(108, 44, 124 - g * 2, 78 - g);
        ctx.quadraticCurveTo(98, 70, 88, 104 - g); ctx.quadraticCurveTo(70, 80, 52, 110 - g); ctx.quadraticCurveTo(40, 76, 18 + g, 92 - g);
        ctx.quadraticCurveTo(20, 58, 4 + g, 30 + g); ctx.fill();
      };
      wing(0);
      ctx.fillStyle = '#e8562a'; wing(5);
      ctx.strokeStyle = '#ffd25a'; ctx.lineWidth = 4;
      [[122, 78], [88, 100], [52, 106], [20, 88]].forEach(function (p) { ctx.beginPath(); ctx.moveTo(10, 32); ctx.quadraticCurveTo(p[0] * 0.6, 22, p[0], p[1]); ctx.stroke(); });
    });
    T.registerPainter('popup_owlwing', function (ctx) {
      for (var k = 6; k >= 0; k--) {
        ctx.fillStyle = '#fffaf0';
        ctx.save(); ctx.translate(18, 16); ctx.rotate(0.10 + k * 0.21);
        ctx.beginPath(); ctx.ellipse(52, 0, 56 - k * 2, 12, 0, 0, TAU); ctx.fill();
        ctx.fillStyle = k % 2 ? '#8ac4f0' : '#c8e6f8';
        ctx.beginPath(); ctx.ellipse(52, 0, 52 - k * 2, 8.6, 0, 0, TAU); ctx.fill();
        ctx.strokeStyle = 'rgba(40,80,160,0.6)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(6, 0); ctx.lineTo(100 - k * 3, 0); ctx.stroke();
        ctx.restore();
      }
    });
  }

  // =========================================================== the sounds
  var GA = global.GameAudio;
  if (GA) {
    // paper: a page turned, a card springing up, a rustle
    GA.register('br_popup_page', function (vol) {
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 3200, dur: 0.5, gain: 0.10 * vol });
      this.later(320, function () { this.noise({ filter: 'bandpass', freq: 2600, freqEnd: 700, dur: 0.35, gain: 0.08 * vol }); });
      this.later(620, function () { this.noise({ filter: 'lowpass', freq: 300, freqEnd: 90, dur: 0.18, gain: 0.10 * vol }); });
    });
    GA.register('br_popup_spring', function (vol) {
      this.noise({ filter: 'highpass', freq: 2400, dur: 0.07, gain: 0.05 * vol });
      this.tone({ type: 'triangle', freq: 260, freqEnd: 620, dur: 0.16, gain: 0.06 * vol });
      this.later(90, function () { this.tone({ type: 'triangle', freq: 620, freqEnd: 480, dur: 0.14, gain: 0.03 * vol }); });
    });
    GA.register('br_popup_rustle', function (vol) {
      for (var i = 0; i < 4; i++) {
        this.later(i * 90, function () { this.noise({ filter: 'highpass', freq: 3000, freqEnd: 2000, dur: 0.09, gain: 0.03 * vol }); });
      }
    });
    // a nib at work: short strokes, a longer one now and then
    GA.register('br_popup_scratch', function (vol) {
      for (var i = 0; i < 5; i++) {
        this.later(i * 120, function () { this.noise({ filter: 'bandpass', freq: 4200, freqEnd: 3000, dur: 0.07, gain: 0.03 * vol }); });
      }
    });
    // the reader: a tap with a finger, a yawn, a gasp
    GA.register('br_popup_tap', function (vol) {
      this.noise({ filter: 'lowpass', freq: 260, freqEnd: 70, dur: 0.16, gain: 0.22 * vol });
      this.tone({ type: 'sine', freq: 92, freqEnd: 54, dur: 0.16, gain: 0.12 * vol });
    });
    GA.register('br_popup_yawn', function (vol) {
      this.tone({ type: 'sine', freq: 150, freqEnd: 210, dur: 0.8, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 420, freqEnd: 700, dur: 0.9, gain: 0.05 * vol });
      this.later(760, function () {
        this.tone({ type: 'sine', freq: 200, freqEnd: 96, dur: 1.1, gain: 0.05 * vol });
        this.noise({ filter: 'bandpass', freq: 600, freqEnd: 260, dur: 1.1, gain: 0.05 * vol });
      });
    });
    GA.register('br_popup_gasp', function (vol) {
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 1700, dur: 0.38, gain: 0.10 * vol });
    });
    // the two beasts
    GA.register('br_popup_hoot', function (vol) {
      this.tone({ type: 'sine', freq: 392, freqEnd: 370, dur: 0.22, gain: 0.10 * vol });
      this.later(330, function () { this.tone({ type: 'sine', freq: 330, freqEnd: 300, dur: 0.55, gain: 0.12 * vol }); });
    });
    GA.register('br_popup_roar', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 180, dur: 0.9, gain: 0.16 * vol });
      this.tone({ type: 'sawtooth', freq: 130, freqEnd: 62, dur: 0.8, gain: 0.06 * vol });
      this.later(180, function () { this.noise({ filter: 'highpass', freq: 2600, dur: 0.5, gain: 0.05 * vol }); });
    });
    // the wheel let go: a ratchet running down
    GA.register('br_popup_wheel', function (vol) {
      var at = 0;
      for (var i = 0; i < 22; i++) {
        at += 40 + i * i * 0.55;
        this.later(at, function () { this.tone({ type: 'square', freq: 1500, dur: 0.02, gain: 0.03 * vol }); });
      }
    });
    GA.register('br_popup_bell', function (vol) {
      this.tone({ type: 'sine', freq: 659, dur: 1.4, gain: 0.08 * vol });
      this.tone({ type: 'sine', freq: 1318, dur: 0.8, gain: 0.03 * vol });
      this.tone({ type: 'triangle', freq: 1976, dur: 0.3, gain: 0.02 * vol });
    });
    GA.register('br_popup_press', function (vol) {
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 120, dur: 0.14, gain: 0.12 * vol });
      this.later(380, function () { this.tone({ type: 'square', freq: 180, freqEnd: 120, dur: 0.07, gain: 0.05 * vol }); });
    });
    GA.register('br_popup_drip', function (vol) {
      this.tone({ type: 'sine', freq: 420, freqEnd: 900, dur: 0.09, gain: 0.05 * vol });
      this.later(70, function () { this.tone({ type: 'sine', freq: 300, freqEnd: 620, dur: 0.08, gain: 0.03 * vol }); });
    });
    GA.register('br_popup_munch', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 170, function () { this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 800, dur: 0.08, gain: 0.05 * vol }); });
      }
    });
    // a phrase on a paper-roll music box, for the theatre and a chapter won
    GA.register('br_popup_tune', function (vol) {
      [784, 988, 880, 659, 784, 1175, 988].forEach(function (f, i) {
        this.later(i * 170, function () { this.tone({ type: 'triangle', freq: f, dur: 0.5, gain: 0.04 * vol }); });
      }, this);
    });
  }

  // ============================================================= the rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var child = Rigs.child, point = Rigs.point, hash = Rigs.hash, approach = Rigs.approach, clamp = Rigs.clamp;
    var dist = function (a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); };
    var smooth = function (x) { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
    var lerp = function (a, b, k) { return a + (b - a) * k; };
    var frac = function (x) { return x - Math.floor(x); };
    // springs up a little too far, and settles
    var spring = function (x) { x = clamp(x, 0, 1); return 1 + 2.7 * Math.pow(x - 1, 3) + 1.7 * Math.pow(x - 1, 2); };
    var near = function (ctx, p, r) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return v && v.eye && dist(v.eye, p) < r;
    };
    var say = function (ctx, name, at, vol) { if (ctx.sound) ctx.sound('br_popup_' + name, at, vol || 1); };
    var nearest = function (ctx, p, range) {
      var list = ctx.players ? ctx.players() : [], best = null, bd = range;
      for (var i = 0; i < list.length; i++) {
        if (!list[i].pos) continue;
        var d = dist(list[i].pos, p);
        if (d < bd) { bd = d; best = list[i]; }
      }
      return best;
    };
    /* Where a flag is being run off with: ``team``'s, or anybody's. */
    var runaway = function (ctx, team) {
      var spots = ctx.flagSpots ? ctx.flagSpots() : [];
      for (var i = 0; i < spots.length; i++) {
        if (spots[i].state === 'carried' && spots[i].pos && (!team || spots[i].team === team)) return spots[i];
      }
      return null;
    };
    var other = function (team) { return team === 'red' ? 'blue' : 'red'; };
    // a card with an outline, its foot at ``at``
    var CARD = { dec: 'popup_card', dw: 1 };
    var card = function (pen, f, kind, at, w, h, colour, dec, o) {
      var q = { dec: 'popup_' + (dec || 'card'), dw: 1 };
      if (o) { q.rx = o.rx; q.ry = o.ry; q.rz = o.rz; }
      pen.part(f, 'pk_' + kind, [at[0], at[1] + h / 2, at[2]], [w, h, (o && o.d) || 0.5], colour, q);
    };
    /* The people are the shared mannequins (static/js/game/mannequin.js,
       through RelayFolk in blackout_relay_rigs.js). */
    var folk = function () { return global.Mannequin && global.RelayFolk ? global.RelayFolk : null; };
    var person = function (pen, f, o, fine) { var F = folk(); return F ? F.person(pen, f, o, fine) : null; };

    // the book's own type, laid on the page or stood on a wall
    var EMS = { a: 0.60, b: 0.65, c: 0.55, d: 0.66, e: 0.57, f: 0.40, g: 0.58, h: 0.68, i: 0.36, j: 0.36, k: 0.65, l: 0.35,
                m: 1.02, n: 0.69, o: 0.64, p: 0.66, q: 0.65, r: 0.53, s: 0.50, t: 0.41, u: 0.68, v: 0.57, w: 0.86, x: 0.57,
                y: 0.56, z: 0.52, ' ': 0.30, '.': 0.33, ',': 0.33, '!': 0.40, '\'': 0.27, '?': 0.52, '-': 0.40 };
    var MARKS = { '.': 'stop', ',': 'comma', '!': 'bang', '\'': 'tick', '?': 'ask', '-': 'dash' };
    var measure = function (text) {
      var w = 0;
      for (var i = 0; i < text.length; i++) w += EMS[text[i]] || 0.3;
      return w;
    };
    /* ``shown`` letters of ``text`` along x from ``x0`` in f; ``flat`` lays
       them on the ground. Returns where the next one would go. */
    var write = function (pen, f, text, x0, y, z, size, shown, flat, a) {
      var em = size / 1.28, x = x0;
      for (var i = 0; i < text.length && i < shown; i++) {
        var ch = text[i], w = (EMS[ch] || 0.3) * em;
        if (ch !== ' ') {
          var dec = 'popup_' + (MARKS[ch] || ch);
          pen.part(f, 'pk_stamp', [x + w / 2, y, z], [w * 0.97, size, 0.04], INKY, { a: -1, dec: dec, rx: flat ? -PI / 2 : 0 });
        }
        x += w;
      }
      return x;
    };

    /* A printed sheet lying in f's x-z plane, the same picture on top and
       underneath, whatever is not picture cut away; ``flip`` turns it over
       left for right. */
    var sheetOf = function (pen, f, at, w, d, dec, flip) {
      for (var k = -1; k <= 1; k += 2) {
        var g = child(f, at, k * PI / 2, 0, 0);
        pen.part(child(g, [0, 0, 0], 0, flip ? PI : 0, 0), 'pk_stamp', [0, 0, 0], [w, d, 0.02], EDGE, { a: -1, dec: dec });
      }
    };

    // ------------------------------------------------------- the reader
    /* Whoever it is, they are far too big to see all of: a mannequin sat up
       against the pillows, a hundred times life, in reading glasses and a
       nightcap.  One finger goes along under the words; when somebody is
       running with a flag it is under them. */
    Rigs.register('popup_reader', function (spec, ctx) {
      var S1 = 88, oz = spec.p[2] - 500;
      var me = { radius: 700, at: spec.p, x: -200, tip: 0, nod: 0, cheer: -100, gasp: -100, since: 0, chased: false, tapped: 0,
                 lean: 0.44, slept: -1, side: -1, swap: 0 };
      me.event = function (kind) {
        var t = Rigs.clock();
        if (kind === 'flag_capture') { me.cheer = t; say(ctx, 'page', [0, 20, oz + 150], 1); }
        if (kind === 'flag_take') { me.gasp = t; say(ctx, 'gasp', [0, 60, oz + 260], 1.2); }
      };
      me.update = function (dt, t) {
        var run = runaway(ctx), want, line = 15;
        me.chased = !!run;
        if (run) {
          want = clamp(run.pos[0], -268, 268);
          me.since = t;
        } else {
          // along the line, back, down to the next
          var k = frac(t / line);
          want = k < 0.86 ? lerp(-262, 262, k / 0.86) : lerp(262, -262, smooth((k - 0.86) / 0.14));
        }
        me.x = approach(me.x, want, run ? 3.2 : 2.4, dt);
        me.side = me.x < 0 ? -1 : 1;
        // a tap under every word (or under whoever has the flag, harder)
        var beat = run ? 0.9 : 1.25, n = Math.floor(t / beat);
        me.tip = Math.max(0, Math.sin(frac(t / beat) * PI)) * (run ? 13 : 5);
        if (n !== me.tapped) {
          me.tapped = n;
          if (near(ctx, [me.x, 4, oz + 222], 90)) say(ctx, 'tap', [me.x, 4, oz + 222], run ? 0.9 : 0.4);
        }
        // nobody doing anything: the eyes close
        var quiet = t - me.since > 25 && t - me.cheer > 12, z = frac(t / 74);
        var drop = quiet && z > 0.72 && z < 0.94 ? smooth((z - 0.72) / 0.16) : 0;
        if (drop > 0.5 && me.slept < Math.floor(t / 74)) { me.slept = Math.floor(t / 74); say(ctx, 'yawn', [0, 120, oz + 330], 1.6); }
        me.nod = approach(me.nod, drop, drop ? 2.0 : 9.0, dt);
      };
      me.draw = function (pen, t) {
        var M = global.Mannequin, F = folk();
        if (!M || !F) return;
        var f = Rigs.frame([spec.p[0], -98, spec.p[2]], PI, S1);
        var joy = smooth(1 - (t - me.cheer - 2.6) / 1.2) * smooth((t - me.cheer) / 0.4), gasp = smooth(1 - (t - me.gasp) / 1.4);
        var pose = { sit: 'ground', lean: me.lean + me.nod * 0.13 - joy * 0.36 - gasp * 0.10, t: t, bob: Math.sin(t * 0.9) * 0.012,
                     nod: 0.24 + me.nod * 0.55 - gasp * 0.24 - joy * 0.3, turn: -me.x / 268 * 0.5 * (1 - me.nod),
                     tilt: Math.sin(t * 0.4) * 0.05 + me.nod * 0.16, twist: -me.x / 268 * 0.12, hatColour: VIOLET };
        // each hand looks after its own page: one holds it, one reads it
        var foot = oz + 224;
        var hands = { l: [-226, 12, foot + 14], r: [226, 12, foot + 14] };
        var reading = me.side < 0 ? 'l' : 'r';
        hands[reading] = [me.x, 34 + me.tip, foot + 26];
        ['l', 'r'].forEach(function (s) {
          var w = hands[s], at = [lerp(w[0], w[0] * 0.8, joy), lerp(w[1], 330, joy), lerp(w[2], spec.p[2] - 40, joy)];
          pose[s === 'l' ? 'aimL' : 'aimR'] = F.trunk(F.inFrame(f, at), pose);
        });
        var close = pen.near;
        pen.near = true;
        pose.kit = [function (p2, B, fr) {
          // reading glasses, half way down where a nose would be
          var H = fr.head, y = B.head.y - 0.10, z = B.head.size[2] / 2 + 0.09;
          for (var e = -1; e <= 1; e += 2) {
            for (var q = 0; q < 14; q++) {
              var g = q * TAU / 14;
              p2.part(H, 'box', [e * 0.36 + Math.cos(g) * 0.29, y + Math.sin(g) * 0.29, z], [0.07, 0.15, 0.08], '#2f6a5a', { rz: g });
            }
            p2.part(H, 'disc', [e * 0.36, y, z], [0.52, 0.52, 0.03], '#fff2c8', { a: 0.42, m: 'glass' });
            p2.part(H, 'box', [e * 0.36 - 0.08, y + 0.08, z + 0.02], [0.05, 0.26, 0.02], '#ffffff', { rz: -0.5, a: 0.8 });
            p2.part(H, 'box', [e * 0.74, y + 0.05, 0.1], [0.05, 0.07, 1.3], '#2f6a5a');
          }
          p2.part(H, 'box', [0, y + 0.04, z], [0.12, 0.07, 0.05], '#2f6a5a');
        }];
        pose.hat = function (p2, top) {
          // a nightcap, and the bobble that is always in the way
          var sw = Math.sin(t * 0.9) * 0.10 + me.nod * 0.3;
          p2.part(top, 'cyl', [0, -0.14, 0], [1.72, 0.36, 1.66], EDGE);
          p2.part(top, 'cone', [0.06, 0.42, -0.02], [1.6, 0.94, 1.54], VIOLET, { dec: 'popup_quilt_stars', dw: 1 });
          var a = child(top, [0.16, 0.72, 0], 0, 0, -0.9 - sw);
          p2.part(a, 'cone', [0, 0.42, 0], [0.86, 1.1, 0.84], VIOLET, { dec: 'popup_quilt_stars', dw: 1 });
          var b = child(a, [0, 0.86, 0], 0, 0, -1.1 - sw);
          p2.part(b, 'cone', [0, 0.30, 0], [0.42, 0.8, 0.42], VIOLET);
          p2.part(b, 'sph', [0, 0.78, 0], [0.46, 0.46, 0.46], EDGE);
        };
        var fr = person(pen, f, pose, true);
        pen.near = close;
        if (!fr) return;
        // the quilt, pulled up over their lap
        [['#7a52c0', 'stars'], ['#f2a03c', 'check'], ['#3f86d8', 'spots']].forEach(function (q, i) {
          var puff = Math.sin(t * 0.9 + i) * 1.6;
          pen.part(Rigs.frame([spec.p[0] + (i - 1) * 152, 8 + (i % 2) * 12 + puff, spec.p[2] - 140], 0, 1), 'pk_quilt', [0, 0, 0], [176, 84, 186], q[0],
                   { dec: 'popup_quilt_' + q[1], dw: 1, rx: 0.20 });
        });
        // the finger that points, the thumb that holds
        ['l', 'r'].forEach(function (s) {
          var hand = fr.hand[s].p, pointing = s === reading && joy < 0.4;
          var rise = Math.max(0, Math.abs(me.x) - 240) * 0.24;       // (the page's corners are turned up)
          var to = pointing ? [me.x, 2.5 + rise + me.tip, foot] : [hands[s][0], 5, foot + 2];
          if (joy > 0.4) to = [hand[0], hand[1] + 50, hand[2]];
          var d = dist(hand, to), k = Math.min(1, 74 / Math.max(1, d));
          var tip = [lerp(hand[0], to[0], k), lerp(hand[1], to[1], k), lerp(hand[2], to[2], k)];
          var mid = [lerp(hand[0], tip[0], 0.5), lerp(hand[1], tip[1], 0.5) + 5, lerp(hand[2], tip[2], 0.5)];
          pen.rod(hand, mid, 21, '#e8d9b8', null, 'rbox');
          pen.rod(mid, tip, 17, '#e8d9b8', null, 'rbox');
          pen.part(Rigs.frame(mid, 0, 1), 'rbox', [0, 0, 0], [20, 19, 20], '#e8d9b8');
          if (pointing) {
            // a sticking plaster, and the shadow under the tip
            pen.rod([lerp(mid[0], tip[0], 0.25), lerp(mid[1], tip[1], 0.25), lerp(mid[2], tip[2], 0.25)],
                    [lerp(mid[0], tip[0], 0.6), lerp(mid[1], tip[1], 0.6), lerp(mid[2], tip[2], 0.6)], 17.8, '#ff9a8a', null, 'rbox');
            pen.part(Rigs.frame([me.x, 0.3 + rise, foot + 4], 0, 1), 'pk_stamp', [0, 0, 0], [40, 40, 0.06], INKY, { a: -1, dec: 'popup_shade', rx: -PI / 2 });
          }
        });
        // asleep: it is written in the air above them, as in any book
        if (me.nod > 0.35) {
          for (var z = 0; z < 3; z++) {
            var u = frac(t * 0.28 + z / 3), at = point(fr.top, [-0.9 - u * 0.8, 0.8 + u * 2.2, 0.4]);
            var zf = Rigs.frame(at, PI, 1), sz = 26 + u * 40;
            if (u > 0.04) pen.part(zf, 'pk_stamp', [0, 0, 0], [sz * 0.5, sz, 0.4], INKY, { a: -1, dec: 'popup_z' });
          }
        }
      };
      return me;
    });

    // --------------------------------------------------------- the lamp
    Rigs.register('popup_lamp', function (spec, ctx) {
      var head = spec.head_p, base = spec.p;
      var me = { radius: 700, at: spec.p, dip: -100 };
      me.event = function (kind) { if (kind === 'flag_capture') me.dip = Rigs.clock(); };
      me.draw = function (pen, t) {
        var k = t - me.dip, on = k > 0.9 || (k > 0.12 && k < 0.3) || (k > 0.5 && k < 0.6);
        var elbow = [base[0] + 60, 250, base[2] + 30];
        var red = '#c8452c', dark = '#8c1f22';
        pen.part(Rigs.frame(base, 0, 1), 'cyl', [0, 10, 0], [130, 20, 130], dark);
        pen.part(Rigs.frame(base, 0, 1), 'cyl', [0, 24, 0], [60, 12, 60], red);
        pen.rod([base[0], 24, base[2]], elbow, 11, red);
        pen.rod([base[0] - 14, 40, base[2]], [elbow[0] - 14, elbow[1] - 20, elbow[2]], 5, STEELY, { m: 'metal' });
        pen.part(Rigs.frame(elbow, 0, 1), 'sph', [0, 0, 0], [30, 30, 30], GOLD, { m: 'metal' });
        // the shade, turned down on the page
        var dir = [-head[0] * 0.5, -head[1], (spec.p[2] - 560) - head[2]];
        var yaw = Math.atan2(-dir[0], -dir[2]), pitch = Math.atan2(Math.hypot(dir[0], dir[2]), -dir[1]);
        var h = { p: head, r: Rigs.rot(pitch, yaw, 0), s: 1 };
        pen.rod(elbow, point(h, [0, 66, 0]), 11, red);
        pen.part(h, 'cyl', [0, 62, 0], [46, 34, 46], dark);
        pen.part(h, 'flare', [0, 20, 0], [168, 74, 168], red, { rx: PI });
        pen.part(h, 'cyl', [0, -17, 0], [172, 5, 172], EDGE);
        pen.part(h, 'cyl', [0, -18, 0], [150, 5, 150], on ? '#fff2c0' : '#7a5a50', on ? { m: 'neon' } : null);
        pen.part(h, 'sph', [0, -22, 0], [70, 40, 70], on ? '#fffbe8' : '#8a6a60', on ? { m: 'neon' } : null);
        if (on) {
          pen.part(h, 'sph', [0, -30, 0], [280, 90, 280], '#ffe0a0', { a: 0.10, m: 'neon' });
          pen.part(h, 'sph', [0, -26, 0], [200, 70, 200], '#ffe8b8', { a: 0.12, m: 'neon' });
        }
        // the moth: boxes, and besotted
        var a = t * 0.8, m = Rigs.frame(point(h, [Math.cos(a) * 92, -34 + Math.sin(a * 2.3) * 12, Math.sin(a) * 92]), -a, 1);
        var flap = Math.sin(t * 17) * 0.9;
        pen.part(m, 'box', [0, 0, 0], [3, 3, 11], '#8a6a4a');
        pen.part(m, 'box', [0, 0.6, 6.4], [3.4, 3.4, 3], '#6e4e34');
        for (var s = -1; s <= 1; s += 2) {
          var w = child(m, [s * 1.4, 1.2, 0], 0, 0, s * flap);
          pen.part(w, 'box', [s * 6, 0, 0.6], [12, 0.5, 9], '#d8c09a', { dec: 'popup_feathers', dw: 1 });
          pen.part(w, 'box', [s * 4, -0.2, -6], [8, 0.5, 6], '#c0a07a');
          pen.part(m, 'box', [s * 1.4, 3.4, 8.6], [0.5, 3.6, 0.5], '#6e4e34', { rx: 0.5 });
        }
      };
      return me;
    });
    var STEELY = '#c9d2de';

    // -------------------------------------------------------- the wheel
    /* A volvelle: a card disc pinned through its middle behind the head of
       the page, day on one half and night on the other. */
    Rigs.register('popup_wheel', function (spec, ctx) {
      var R0 = spec.r || 138;
      var me = { radius: 400, at: spec.p, spin: 0, speed: 0, flash: -100, team: 'red' };
      me.event = function (kind, msg) {
        if (kind !== 'flag_capture') return;
        me.speed = 3.2; me.flash = Rigs.clock(); me.team = (msg && msg.team) || 'red';
        say(ctx, 'wheel', [0, 60, spec.p[2]], 2.0); say(ctx, 'tune', [0, 30, spec.p[2] + 120], 1.4);
      };
      me.update = function (dt) { me.speed = Math.max(0, me.speed - dt * (0.35 + me.speed * 0.28)); me.spin += me.speed * dt; };
      var SKY = [   // what is stuck on it: [kind, print, turn (of a circle), out, w, h, colour]
        ['pk_sun', 'sun', 0.25, 0.56, 62, 62, '#ffd24a'], ['pk_cloud', 'cloud', 0.10, 0.66, 52, 26, EDGE], ['pk_cloud', 'cloud', 0.38, 0.74, 44, 22, EDGE],
        ['balloon', null, 0.02, 0.60, 22, 28, '#e8562a'], ['balloon', null, 0.445, 0.50, 18, 23, '#3f9ad8'], ['pk_cloud', 'cloud', 0.20, 0.86, 34, 17, '#fff0d8'],
        ['pk_moon', 'moon', 0.75, 0.56, 42, 60, '#eef0ff'], ['star', null, 0.62, 0.72, 20, 20, GOLD], ['star', null, 0.68, 0.38, 13, 13, '#fff2c0'],
        ['star', null, 0.86, 0.76, 22, 22, GOLD], ['star', null, 0.92, 0.46, 14, 14, '#fff2c0'], ['star', null, 0.80, 0.84, 12, 12, '#fff2c0'],
        ['star', null, 0.56, 0.52, 14, 14, '#fff2c0'], ['rocket', null, 0.955, 0.70, 14, 30, '#e8562a'], ['star', null, 0.71, 0.88, 14, 14, GOLD]];
      me.draw = function (pen, t) {
        var a = t * TAU / 260 + me.spin;
        var f = child(Rigs.frame(spec.p, 0, 1), [0, 0, 0], 0, 0, a);
        card(pen, f, 'half', [0, 0, 0], R0 * 2, R0, '#ffb45a', 'card', { d: 3 });
        card(pen, child(f, [0, 0, 0], 0, 0, PI), 'half', [0, 0, 0], R0 * 2, R0, '#3a35a0', 'card', { d: 3 });
        // rings of colour, a cut sheet each
        card(pen, f, 'half', [0, 0, 1.8], R0 * 1.52, R0 * 0.76, '#ff9a4a', 'card', { d: 1.4 });
        card(pen, f, 'half', [0, 0, 2.6], R0 * 0.94, R0 * 0.47, '#ff7a4a', 'card', { d: 1.4 });
        var n = child(f, [0, 0, 0], 0, 0, PI);
        card(pen, n, 'half', [0, 0, 1.8], R0 * 1.52, R0 * 0.76, '#4b48b8', 'card', { d: 1.4 });
        card(pen, n, 'half', [0, 0, 2.6], R0 * 0.94, R0 * 0.47, '#6a62d0', 'card', { d: 1.4 });
        for (var i = 0; i < SKY.length; i++) {
          var s = SKY[i], b = s[2] * TAU, r = s[3] * R0;
          var g = child(f, [Math.cos(b) * r, Math.sin(b) * r, 4.6 + (i % 3) * 0.7], 0, 0, b - PI / 2 + Math.sin(t * 0.8 + i) * 0.05);
          pen.part(g, s[0], [0, 0, 0], [s[4], s[5], 2.4], s[6], s[1] ? { dec: 'popup_' + s[1], dw: 1 } : (s[0] === 'star' && s[5] < 16 ? { m: 'neon' } : null));
        }
        // the rim: thumb notches in gold, and the pin
        var lit = t - me.flash < 7, c = lit ? NEON[me.team] : GOLD;
        for (i = 0; i < 40; i++) {
          var e = i * TAU / 40;
          pen.part(f, 'box', [Math.cos(e) * (R0 - 5), Math.sin(e) * (R0 - 5), 2.4], [6, 3.4, 1.4], c,
                   { rz: e, m: lit && (i + Math.floor(t * 9)) % 3 === 0 ? 'neon' : '' });
        }
        pen.part(f, 'disc', [0, 0, 6], [26, 26, 7], GOLD, { m: 'metal' });
        pen.part(f, 'box', [0, 0, 9.6], [18, 2.2, 1.2], '#c98f22', { m: 'metal' });
      };
      return me;
    });

    // ------------------------------------------------------ the cranes
    /* Folded cranes, some of them out of pages: every wing a sheet of paper
       cut corner to corner. */
    var crane = function (pen, f, c, flap, print) {
      var o = print ? { dec: 'popup_lines', dw: 1 } : null;
      pen.part(f, 'wedge', [0, 0.2, -0.2], [0.9, 1.6, 3.4], c, o);
      pen.part(f, 'wedge', [0, -0.5, 0.2], [0.7, 1.2, 3.0], Rigs.shade ? c : c, { rz: PI });
      var neck = child(f, [0, 0.4, 1.4], 0.62, 0, 0);
      pen.part(neck, 'box', [0, 1.3, 0], [0.34, 2.8, 0.5], c, o);
      pen.part(neck, 'box', [0, 2.7, 0.7], [0.36, 0.5, 1.5], c, { rx: 0.5 });
      pen.part(f, 'box', [0, 1.4, -2.4], [0.3, 0.7, 3.4], c, { rx: 0.62 });
      for (var s = -1; s <= 1; s += 2) {
        var w = child(f, [s * 0.35, 0.5, 0], 0, 0, s * flap);
        pen.part(w, 'wedge', [s * 2.6, 0, 0], [0.12, 5.2, 3.6], c, { rz: -s * PI / 2, dec: o ? o.dec : null, dw: o ? 1 : 0 });
        pen.part(w, 'box', [s * 2.0, 0.09, -0.9], [3.2, 0.06, 0.16], EDGE);
      }
    };
    var CRANES = ['#fffaf0', '#e8562a', '#f2bc3a', '#3f86d8', '#fffaf0', '#7a52c0', '#e87aa8', '#58a86a'];
    Rigs.register('popup_cranes', function (spec, ctx) {
      var n = spec.n || 7, R0 = spec.r || 80, me = { radius: R0 + 60, at: spec.p, heard: 0 };
      me.update = function (dt, t) {
        if (t - me.heard > 9 && near(ctx, spec.p, R0 * 0.7)) { me.heard = t + hash(t) * 6; say(ctx, 'rustle', spec.p, 0.5); }
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var h = hash(i * 7.3 + spec.seed), w = 0.13 + h * 0.03, a = -t * w + i * 0.36 + spec.seed * 2, r = R0 * (0.72 + 0.28 * hash(i + spec.seed * 3));
          var ex = 1.25 + 0.2 * Math.sin(spec.seed), y = spec.p[1] + Math.sin(t * 0.5 + i * 1.3) * 5 + i * 1.6;
          var p = [spec.p[0] + Math.cos(a) * r * ex, y, spec.p[2] + Math.sin(a) * r];
          var yaw = Math.atan2(Math.sin(a) * ex, -Math.cos(a));
          var f = child(Rigs.frame(p, yaw, 1.5), [0, 0, 0], 0, 0, 0.26);
          var beat = t * 5.2 + i * 1.7, glide = Math.sin(t * 0.37 + i * 2.1) > 0.45;
          crane(pen, f, CRANES[(i + Math.floor(spec.seed * 3)) % 8], glide ? 0.22 : 0.15 + Math.sin(beat) * 0.62, i % 4 === 0);
        }
      };
      return me;
    });

    // ------------------------------------------------------ the dragon
    /* The ember kingdom's dragon: seven folds of a concertina between a tail
       and a neck, on puppet sticks that go down through the lid of its lair.
       Boxes, every bit of it. */
    var stick = function (pen, a, b) { pen.rod(a, b, 0.7, '#e0b67a', null, 'box'); };
    var beast = function (spec, ctx, me) {
      me.yaw = 0; me.pitch = 0; me.cross = -100; me.glad = -100; me.heard = 0;
      me.event = function (kind, msg) {
        var t = Rigs.clock(), team = msg && msg.team;
        if (kind === 'flag_take' && team === spec.team) { me.cross = t; say(ctx, spec.team === 'red' ? 'roar' : 'hoot', spec.p, 1.8); }
        if (kind === 'flag_capture' && team === spec.team) me.glad = t;
        if (kind === 'flag_return' && team === spec.team) me.glad = t - 2;
      };
      /* Who to look at: whoever has its flag, else whoever comes near. */
      me.mind = function (dt, t, eye) {
        var run = runaway(ctx, spec.team), who = run ? run.pos : null;
        if (!who) { var p = nearest(ctx, [eye[0], 8, eye[2]], 90); who = p ? p.pos : null; }
        var yaw = Math.sin(t * 0.37) * 0.5, pitch = 0.05 + Math.sin(t * 0.5) * 0.08;
        if (who) {
          var v = Rigs.local(Rigs.frame(spec.p, spec.yaw, 1), [who[0] - eye[0], who[1] + 3 - eye[1], who[2] - eye[2]]);
          yaw = Math.atan2(v[0], v[2]);
          pitch = Math.atan2(-v[1], Math.hypot(v[0], v[2]));
        }
        me.alarm = !!run;
        me.yaw = Rigs.approachAngle(me.yaw, yaw, run ? 5 : 2.2, dt);
        me.pitch = approach(me.pitch, clamp(pitch, -0.5, 0.9), 3, dt);
      };
      return me;
    };
    Rigs.register('popup_dragon', function (spec, ctx) {
      var me = beast(spec, ctx, { radius: 90, at: spec.p });
      var eye0 = point(Rigs.frame(spec.p, spec.yaw, 1), [0, 20, 22]);
      me.update = function (dt, t) { me.mind(dt, t, eye0); };
      me.draw = function (pen, t) {
        var Z = 1.35, f = Rigs.frame(spec.p, spec.yaw, Z), RED = '#d8402a', DARK = '#a52a34', AMB = '#ffb43c';
        var glad = smooth(1 - (t - me.glad) / 5), cross = smooth(1 - (t - me.cross) / 4), lively = 1 + glad * 1.6 + (me.alarm ? 0.5 : 0);
        var scale = { dec: 'popup_scales', dw: 1 };
        var bob = function (k) { return Math.sin(t * 1.7 * lively - k * 0.75) * (0.7 + glad * 1.3); };
        // the folds, back to front, each pushed up as the wave goes through
        var prev = null, k, x, y, z;
        for (k = 0; k < 8; k++) {
          var w = [4.0, 5.4, 6.8, 8.0, 8.8, 9.0, 8.4, 7.4][k], hh = [3.6, 5.0, 6.4, 7.6, 8.4, 8.6, 8.0, 7.0][k];
          x = Math.sin(t * 0.9 * lively - k * 0.55) * (2.4 - k * 0.22); y = 5.4 + bob(k) + hh * 0.18; z = -20 + k * 4.5;
          var seg = child(f, [x, y, z], bob(k + 0.6) * 0.10, Math.cos(t * 0.9 * lively - k * 0.55) * 0.12, 0);
          pen.part(seg, 'box', [0, 0, 0], [w, hh, 2.7], k % 2 ? RED : DARK, scale);
          pen.part(seg, 'box', [0, 0, 2.2], [w * 0.86, hh * 0.86, 1.9], AMB);
          pen.part(seg, 'box', [0, hh / 2 + 0.9, 0], [0.5, 2.2, 2.0], GOLD);
          pen.part(seg, 'box', [0, -hh / 2 + 0.3, 0.2], [w * 0.7, 1.0, 3.2], '#ffe0a0');
          if (k === 2 || k === 5) stick(pen, point(seg, [0, -hh / 2, 0]), point(f, [x, -1.0, z]));
          if (k === 5) prev = seg;
        }
        // the tail: a fan of flame
        var tail = child(f, [Math.sin(t * 0.9 * lively + 0.6) * 2.6, 6.2 + bob(-1), -23.4], 0.3 + bob(-1) * 0.08, Math.sin(t * 0.9 * lively + 0.9) * 0.4, 0);
        for (k = 0; k < 3; k++) pen.part(tail, 'box', [0, 1.6 + k * 0.5, -2.4 - k * 3.0], [2.4 - k * 0.6, 2.6 - k * 0.5, 3.4], k % 2 ? AMB : RED, k % 2 ? null : scale);
        card(pen, tail, 'flame', [0, 1.4, -12.6], 10, 7.6, '#ff8a3a', 'flame', { ry: PI / 2, rx: 0, d: 0.5 });
        // four feet that go up and down as if they were walking it
        for (k = 0; k < 4; k++) {
          var s = k % 2 ? 1 : -1, lift = Math.max(0, Math.sin(t * 2.2 * lively + k * PI / 2 * 3)) * 1.2, fz = k < 2 ? 5 : -8;
          pen.part(f, 'box', [s * 5.0, 2.6 + lift, fz], [2.2, 5.2, 2.6], DARK, scale);
          pen.part(f, 'box', [s * 5.0, 0.5 + lift, fz + 1.0], [3.0, 1.0, 4.4], RED);
          for (var c = -1; c <= 1; c++) pen.part(f, 'box', [s * 5.0 + c * 0.9, 0.3 + lift, fz + 3.5], [0.5, 0.6, 1.0], '#fff2c8');
        }
        // the wings, printed on both sides of a sheet
        var beat = Math.sin(t * 1.5 * lively) * (0.20 + glad * 0.3 + cross * 0.3) + 0.62 + cross * 0.3;
        for (s = -1; s <= 1; s += 2) {
          var wing = child(child(prev, [s * 3.6, 3.2, 0], -0.75, 0, 0), [0, 0, 0], 0, 0, s * beat);
          sheetOf(pen, wing, [s * 12, 0, -3], 24, 20, 'popup_wing', s < 0);
          pen.rod(point(wing, [0, 0, 1.6]), point(wing, [s * 23, 0.1, 5.6]), 0.7, GOLD, null, 'box');
        }
        // the neck, bending towards whatever it is looking at
        var n = child(f, [Math.sin(t * 0.9 * lively - 3.9) * 0.8, 8.6 + bob(8), 14.4], -0.62, me.yaw * 0.16, 0);
        for (k = 0; k < 6; k++) {
          pen.part(n, 'box', [0, 1.5, 0], [6.0 - k * 0.44, 2.4, 6.0 - k * 0.4], k % 2 ? DARK : RED, scale);
          pen.part(n, 'box', [0, 2.9, 0], [5.0 - k * 0.4, 0.9, 5.0 - k * 0.36], AMB);
          pen.part(n, 'box', [0, 1.7, -3.2 + k * 0.2], [0.5, 2.0, 1.6], GOLD);
          n = child(n, [0, 3.1, 0], 0.17 + Math.sin(t * 1.1 - k * 0.6) * 0.04, clamp(me.yaw, -1.7, 1.7) * 0.13, 0);
        }
        // the head, level however the neck goes: it looks where it is looking
        var h = { p: point(n, [0, 1.2, 0]), r: Rigs.rot(me.pitch, spec.yaw + clamp(me.yaw, -2.0, 2.0), Math.sin(t * 0.7) * 0.06), s: Z };
        var jaw = 0.10 + 0.08 * Math.max(0, Math.sin(t * 0.8)) + cross * 0.55 + glad * 0.2 * (0.5 + 0.5 * Math.sin(t * 9));
        pen.part(h, 'box', [0, 1.4, 0.6], [6.8, 5.0, 7.0], RED, scale);
        pen.part(h, 'box', [0, 0.9, 6.4], [5.4, 2.8, 6.0], RED, scale);
        pen.part(h, 'box', [0, 2.6, 8.6], [4.4, 1.0, 1.8], AMB);
        var j = child(h, [0, -0.7, 2.6], jaw, 0, 0);
        pen.part(j, 'box', [0, -0.7, 3.2], [4.8, 1.3, 6.8], DARK);
        pen.part(j, 'box', [0, 0.1, 3.0], [2.2, 0.3, 5.6], '#ff8fa8');
        for (s = -1; s <= 1; s += 2) {
          for (k = 0; k < 3; k++) {
            pen.part(h, 'box', [s * 2.3, -0.9, 4.6 + k * 1.9], [0.6, 1.1, 0.7], '#fff8e8');
            pen.part(j, 'box', [s * 2.0, 0.4, 2.4 + k * 1.9], [0.5, 0.9, 0.6], '#fff8e8');
          }
          pen.part(h, 'box', [s * 1.2, 2.3, 9.3], [0.8, 0.6, 0.5], '#5a1020');
          // the eye: a square of gold, a slot, and a lid
          pen.part(h, 'box', [s * 3.0, 3.6, 2.6], [1.4, 2.4, 2.6], '#fff2c0');
          pen.part(h, 'box', [s * 3.5, 3.6, 2.8], [0.7, 2.0, 2.0], me.alarm ? '#ff5a2a' : '#ffc21a', { m: 'neon' });
          pen.part(h, 'box', [s * 3.9, 3.6, 2.9], [0.24, 2.0, 0.7], '#2a0a10');
          var lid = frac(t * 0.21 + s * 0.004) < 0.035 ? 1 : (cross > 0.2 ? 0.35 : 0.12);
          pen.part(h, 'box', [s * 3.55, 4.7 - lid * 1.0, 2.8], [1.0, 0.4 + lid * 2.0, 2.3], DARK, { rz: 0 });
          // horns, ears, the whiskers of a dragon in a parade
          pen.part(h, 'box', [s * 2.2, 5.6, -1.6], [1.2, 3.6, 1.2], GOLD, { rx: -0.7, rz: -s * 0.2 });
          pen.part(h, 'box', [s * 2.7, 7.6, -4.0], [0.8, 2.6, 0.8], GOLD, { rx: -0.35, rz: -s * 0.3 });
          pen.part(h, 'box', [s * 4.4, 2.8, -1.8], [2.6, 1.6, 0.4], AMB, { rz: s * (0.5 + Math.sin(t * 3 + s) * 0.12) });
          var wk = child(h, [s * 2.6, 0.6, 8.6], 0, 0, s * (-0.4 + Math.sin(t * 2.1 + s) * 0.2));
          pen.part(wk, 'box', [s * 2.6, 0, 0], [5.2, 0.24, 0.24], GOLD);
        }
        for (k = 0; k < 4; k++) pen.part(h, 'box', [0, 4.4 - k * 0.3, -0.6 - k * 1.7], [0.5, 2.4 - k * 0.3, 1.5], GOLD);
        // what it breathes: tongues of paper on a wire, and only paper
        var breath = Math.max(cross, frac(t / 17) < 0.10 ? Math.sin(frac(t / 17) * 10 * PI) : 0);
        if (breath > 0.05) {
          for (k = 0; k < 5; k++) {
            var u = (k + 0.4 + frac(t * 3) * 0.6) / 5, sz = 3 + u * 9;
            var g = child(h, [Math.sin(t * 11 + k) * u * 1.4, -0.4 + Math.sin(t * 13 + k * 2) * u, 10 + u * 20 * breath], PI / 2, t * 2.2 + k * 1.2, 0);
            card(pen, g, 'flame', [0, -sz * 0.4, 0], sz * 1.2, sz * breath, ['#fff0a0', '#ffd24a', '#ff9a3a', '#ff6a2a', '#e8402a'][k], 'flame', { d: 0.3 });
          }
        }
      };
      return me;
    });

    /* The frost kingdom's owl: square eyes, a head that goes nearly all the
       way round, feathers cut a row at a time. */
    Rigs.register('popup_owl', function (spec, ctx) {
      var me = beast(spec, ctx, { radius: 90, at: spec.p });
      var eye0 = point(Rigs.frame(spec.p, spec.yaw, 1), [0, 24, 4]);
      me.update = function (dt, t) {
        me.mind(dt, t, eye0);
        if (t - me.heard > 21) { me.heard = t + 6 * hash(Math.floor(t)); if (near(ctx, spec.p, 110)) say(ctx, 'hoot', spec.p, 0.8); }
      };
      me.draw = function (pen, t) {
        var Z = 1.3, f = Rigs.frame(spec.p, spec.yaw, Z), PALE = '#eef7ff', ICE = '#a8d4f6', BLUE = '#3f86d8', DEEP = '#24489c';
        var glad = smooth(1 - (t - me.glad) / 5), cross = smooth(1 - (t - me.cross) / 4), up = Math.max(cross, glad * (0.6 + 0.4 * Math.sin(t * 8)));
        var breathe = Math.sin(t * 1.4) * 0.25, hop = glad * Math.abs(Math.sin(t * 6)) * 2.4, fe = { dec: 'popup_feathers', dw: 1 };
        var b = child(f, [0, hop, 0], 0.04, 0, Math.sin(t * 0.6) * 0.03);
        stick(pen, point(f, [-3, -1, -4]), point(b, [-3, 6, -4])); stick(pen, point(f, [3, -1, -4]), point(b, [3, 6, -4]));
        // feet, tail, the body in three tiers, a bib cut in scallops
        for (var s = -1; s <= 1; s += 2) {
          pen.part(b, 'box', [s * 4, 0.6, 5.0], [4.0, 1.2, 5.0], '#ffb43c');
          for (var c = -1; c <= 1; c++) pen.part(b, 'box', [s * 4 + c * 1.3, 0.4, 8.0], [0.8, 0.8, 1.8], '#ff9a2a');
        }
        var tail = child(b, [0, 4, -7], -0.6 - up * 0.4, 0, 0);
        for (var k = -1; k <= 1; k++) pen.part(tail, 'box', [k * 3.2, 0, -5], [3.4, 0.8, 10], k ? ICE : PALE, { ry: k * 0.16, dec: 'popup_feathers', dw: 1 });
        pen.part(b, 'box', [0, 5.6 + breathe * 0.3, 0], [15, 9, 12.5], ICE, fe);
        pen.part(b, 'box', [0, 11.8 + breathe * 0.5, -0.2], [16.4 + breathe, 7, 13 + breathe], PALE, fe);
        pen.part(b, 'box', [0, 16.4 + breathe * 0.7, -0.2], [13.6, 4, 11], ICE, fe);
        for (k = 0; k < 4; k++) for (c = 0; c < 4 - k % 2; c++) {
          pen.part(b, 'box', [(c - (3 - k % 2) / 2) * 2.9, 13.6 - k * 2.9, 6.8 + (k < 2 ? 0 : -0.3)], [2.5, 2.7, 0.5], (k + c) % 2 ? BLUE : EDGE, { rx: -0.16 });
        }
        // wings: folded at the sides, or thrown up in outrage
        for (s = -1; s <= 1; s += 2) {
          var w = child(b, [s * 7.8, 16.4, -0.6], 0, 0, s * (0.10 + up * 2.0 + Math.sin(t * 16) * up * 0.22));
          pen.part(w, 'box', [s * 1.0, -7.0, 0], [1.6, 15, 10], BLUE, fe);
          pen.part(w, 'box', [s * 1.7, -5.4, 0.4], [0.8, 10, 8.6], DEEP, fe);
          pen.part(w, 'box', [s * 1.0, -15.4, -1.2], [1.2, 3.4, 7.0], ICE, fe);
          if (up > 0.15) sheetOf(pen, child(w, [s * 1.0, -12, -1], 0, 0, PI / 2), [0, 0, 0], 26 * up, 20 * up, 'popup_owlwing', s > 0);
        }
        // the head, right round if it has to
        var h = { p: point(b, [0, 18.6 + breathe, 0]), r: Rigs.rot(clamp(me.pitch, -0.3, 0.7), spec.yaw + clamp(me.yaw, -2.7, 2.7), Math.sin(t * 0.31) * 0.12 + cross * 0.3 * Math.sin(t * 2)), s: Z };
        pen.part(h, 'box', [0, 4.8, 0], [15, 10, 11.4], PALE, fe);
        pen.part(h, 'box', [0, 9.9, -0.6], [12, 1.4, 9.4], ICE, fe);
        pen.part(h, 'box', [0, 5.0, 5.9], [13.6, 8.4, 0.8], EDGE);
        for (s = -1; s <= 1; s += 2) {
          pen.part(h, 'box', [s * 3.5, 5.4, 6.4], [6.0, 6.0, 0.8], BLUE);
          pen.part(h, 'box', [s * 3.5, 5.4, 6.9], [4.8, 4.8, 0.6], me.alarm ? '#ff9a2a' : '#ffc83a', { m: 'neon' });
          pen.part(h, 'box', [s * 3.5 + clamp(me.yaw * 0.2, -0.6, 0.6), 5.4 - me.pitch * 0.6, 7.25], [2.4 - (me.alarm ? 0.9 : 0), 2.4 - (me.alarm ? 0.9 : 0), 0.4], '#101a3a');
          pen.part(h, 'box', [s * 3.5 - 0.7, 6.4, 7.5], [0.8, 0.8, 0.2], '#ffffff', { m: 'neon' });
          var blink = frac(t * 0.17) < 0.03 || (frac(t * 0.17 + 0.5) < 0.05 && s > 0) ? 1 : 0.14 + cross * 0.3;
          pen.part(h, 'box', [s * 3.5, 8.2 - blink * 2.4, 7.4], [5.2, 0.6 + blink * 4.6, 0.5], ICE);
          pen.part(h, 'wedge', [s * 5.6, 12.0, 0.6], [2.6, 4.8, 3.0], BLUE, { rz: -s * 0.3 });
          pen.part(h, 'box', [s * 4.0, 9.4, 6.3], [5.6, 1.0, 1.4], DEEP, { rz: s * (0.26 + cross * 0.2) });
        }
        pen.part(h, 'wedge', [0, 3.4, 7.6], [2.2, 3.2, 2.2], '#ff9a2a');
        pen.part(h, 'box', [0, 1.9, 6.6], [1.4, 1.0 + cross * 1.6, 0.8], '#e07a1a');
        // the hoot, in type
        var ho = t - Math.max(me.cross, me.heard - 0.4);
        if (ho > 0 && ho < 2.6) {
          for (k = 0; k < 3; k++) {
            var u = clamp(ho / 2.6 - k * 0.10, 0, 1);
            if (u <= 0) continue;
            var g = child(h, [k * 5.4 - 5.4, 13 + u * 12, 8 + u * 6], 0, 0, Math.sin(t * 5 + k) * 0.2), sz = 5.4 + u * 3;
            pen.part(g, 'pk_stamp', [0, 0, 0], [sz * 0.52, sz, 0.1], INKY, { a: -1, dec: 'popup_' + 'hoo'[k] });
          }
        }
      };
      return me;
    });
  }

  if (Rigs) {
    // ------------------------------------------------------- the quill
    /* It writes the match into the margin as the match happens, and while
       nothing does it makes something up. */
    Rigs.register('popup_quill', function (spec, ctx) {
      var W = spec.w || 104, SPEED = 9;
      var IDLE = ['once upon a time there was a war', 'over who should have the last word.', 'nobody could remember the first one.',
                  'the reader ought to be asleep.', 'meanwhile, in the margin, nothing.', 'chapter two, in which it gets worse',
                  'the worm says he has read this one.', 'who left a clover in the garden?', 'somebody, please, turn the page.'];
      var me = { radius: 90, at: spec.p, line: IDLE[0], last: '', began: 0, k: 0, heard: 0 };
      var put = function (text, t) { me.last = me.line; me.line = text; me.began = t; };
      me.event = function (kind, msg) {
        var t = Rigs.clock(), team = (msg && msg.team) || 'red';
        if (kind === 'flag_take') put(other(team) + ' ran off with ' + team + '\'s flag!', t);
        else if (kind === 'flag_capture') put('and so the chapter went to ' + team + '.', t);
        else if (kind === 'flag_return') put(team + '\'s flag came home, unread.', t);
        else if (kind === 'flag_drop') put('and dropped it. oh, well done.', t);
        else if (kind === 'overtime') put('it was long past bedtime.', t);
        else if (kind === 'sudden_death') put('next one wins. nobody blink.', t);
        else return;
        me.k = 0;
      };
      me.update = function (dt, t) {
        if (!me.began) me.began = t;
        var done = me.line.length / SPEED;
        if (t - me.began > done + 14) { me.k = (me.k + 1) % IDLE.length; put(IDLE[me.k], t); }
        if (t - me.began < done && t - me.heard > 0.62) { me.heard = t; if (near(ctx, spec.p, 70)) say(ctx, 'scratch', spec.p, 0.8); }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1), y = 0.09;
        var fit = function (text) { return Math.min(7.0, W * 1.28 / Math.max(1, measure(text))); };
        var s1 = fit(me.line), w1 = measure(me.line) * s1 / 1.28;
        var shown = (t - me.began) * SPEED, x = write(pen, f, me.line, -w1 / 2, y, 0, s1, shown, true);
        if (me.last) {
          var s2 = fit(me.last);
          write(pen, f, me.last, -measure(me.last) * s2 / 2.56, y, -7.4, s2, 99, true);
        }
        // the feather: along the line as it writes, then back to wait
        var writing = shown < me.line.length, idle = smooth((shown - me.line.length) / 12);
        var px = writing ? x : lerp(x, -W / 2 - 7, idle), jog = writing ? Math.sin(t * 23) * 0.5 : 0;
        var at = [px + jog, 0.3 + (writing ? Math.abs(Math.sin(t * 17)) * 0.35 : 2.6 * Math.sin(idle * PI) + Math.sin(t) * 0.2), 0.8 + (writing ? Math.cos(t * 19) * 0.8 : 0)];
        var q = child(f, at, 0.42 + Math.sin(t * 2.1) * 0.03, 0.5, -0.46 + (writing ? Math.sin(t * 11) * 0.05 : 0));
        pen.part(q, 'cone', [0, 1.5, 0], [0.9, 3.2, 0.5], GOLD, { rx: PI, m: 'metal' });
        pen.part(q, 'cyl', [0, 9, 0], [0.62, 13, 0.62], EDGE);
        pen.part(q, 'feather', [0.2, 20.5, 0], [8.4, 27, 0.9], VIOLET);
        pen.part(q, 'feather', [0.5, 21.6, 0.3], [5.4, 21, 0.9], '#a583e0');
        pen.part(q, 'cyl', [0, 19, 0.45], [0.4, 22, 0.4], EDGE);
        // its own small pot
        pen.part(f, 'cask', [-W / 2 - 11, 2.4, 0], [6.4, 4.8, 6.4], '#4a2a86', { m: 'glass', a: 0.9 });
        pen.part(f, 'cyl', [-W / 2 - 11, 5.2, 0], [3.4, 1.2, 3.4], GOLD, { m: 'metal' });
      };
      return me;
    });

    // ----------------------------------------------- the mill and the shop
    Rigs.register('popup_pinwheel', function (spec, ctx) {
      var R0 = spec.r || 17, me = { radius: 60, at: spec.p, a: 0, v: 0.7, gust: -100 };
      me.event = function (kind) { if (kind === 'flag_capture' || kind === 'flag_take') me.gust = Rigs.clock(); };
      me.update = function (dt, t) {
        me.v = approach(me.v, 0.7 + 0.35 * Math.sin(t * 0.31) + (t - me.gust < 5 ? 5 : 0), 1.2, dt);
        me.a += me.v * dt;
      };
      me.draw = function (pen) {
        var red = spec.team === 'red', f = child(Rigs.frame(spec.p, 0, 1), [0, 0, 0], 0, 0, -me.a);
        pen.part(f, 'pinwheel', [0, 0, 1.2], [R0 * 2, R0 * 2, 5], red ? '#d8402a' : '#2468d0');
        pen.part(f, 'pinwheel', [0, 0, 0], [R0 * 1.9, R0 * 1.9, 4], red ? '#ffcf5a' : '#c4e6f8', { rz: PI / 4 });
        for (var k = 0; k < 4; k++) {
          var a = k * PI / 2;
          pen.part(f, 'disc', [Math.cos(a) * 3.6, Math.sin(a) * 3.6, 4.0], [1.8, 1.8, 0.5], EDGE);
        }
        pen.part(f, 'disc', [0, 0, 4.4], [5.4, 5.4, 1.6], GOLD, { m: 'metal' });
        pen.part(f, 'cyl', [0, 0, -1.6], [1.4, 4.4, 1.4], STEEL, { rx: PI / 2, m: 'metal' });
      };
      return me;
    });
    var STEEL = '#c9d2de';
    var BITS = ['#ff5aa8', '#ffd23a', '#3fb8d8', '#ff8a2a', '#8a6aff', '#58c86a', '#fffaf0'];

    Rigs.register('popup_gears', function (spec, ctx) {
      var chute = spec.chute_p, me = { radius: 40, at: spec.p, heard: 0 };
      me.update = function (dt, t) {
        if (t - me.heard > 2.4 && near(ctx, spec.p, 26)) { me.heard = t; say(ctx, 'munch', spec.p, 0.5); }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, PI, 1), red = spec.team === 'red';
        // on the south wall, over the door: three cogs of card, in mesh
        var a = t * 0.7;
        [[0, 15.4, 0.7, 7.6, a, red ? '#f47a2c' : '#4c94e0'], [6.1, 13.0, 0.7, 5.2, -a * 7.6 / 5.2 + 0.2, GOLD],
         [-6.6, 13.6, 0.7, 5.8, -a * 7.6 / 5.8 + 0.1, VIOLET]].forEach(function (g) {
          pen.part(f, 'cog', [g[0], g[1], g[2]], [g[3] + 0.7, g[3] + 0.7, 0.5], EDGE, { rz: g[4] });
          pen.part(f, 'cog', [g[0], g[1], g[2] + 0.25], [g[3], g[3], 0.6], g[5], { rz: g[4] });
          pen.part(f, 'disc', [g[0], g[1], g[2] + 0.7], [1.4, 1.4, 0.4], STEEL, { m: 'metal' });
        });
        if (!pen.near) return;
        // letters going in at the top, confetti coming out
        for (var i = 0; i < 22; i++) {
          var u = frac(t * 0.9 + i / 22), h = hash(i * 3.7);
          var y = chute[1] - (chute[1] - spec.p[1] - 2.4) * u * u;
          pen.part(Rigs.frame([chute[0] + (h - 0.5) * (1.2 + u * 3.4), y, chute[2] + (hash(i * 5.1) - 0.5) * (1.2 + u * 3.4)], t * 4 + i, 1), 'box',
                   [0, 0, 0], [0.5, 0.08, 0.5], BITS[i % 7], { rx: t * 5 + i });
        }
      };
      return me;
    });

    Rigs.register('popup_press', function (spec, ctx) {
      var a = spec.line_p, b = spec.q, me = { radius: 40, at: spec.p, struck: -1 };
      me.update = function (dt, t) {
        var n = Math.floor(t / 3.6 + 0.5);
        if (n !== me.struck) { me.struck = n; if (near(ctx, spec.p, 34)) say(ctx, 'press', spec.p, 0.8); }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1), k = frac(t / 3.6), down = Math.pow(Math.abs(Math.sin(k * PI)), 6);
        // the platen, its screw, the arm somebody ought to be pulling
        var y = 4.4 - down * 3.4;
        pen.part(f, 'box', [0, y + 0.6, 0], [6.6, 1.2, 4.8], '#5a5a68', { m: 'metal' });
        pen.part(f, 'cyl', [0, y + 2.8, 0], [1.4, 4.0, 1.4], STEEL, { m: 'metal' });
        var arm = child(f, [0, y + 3.4, 1.0], 0, down * 1.3 - 0.3, 0);
        pen.part(arm, 'box', [0, 0, 2.6], [0.6, 0.6, 5.2], GOLD, { m: 'metal' });
        pen.part(arm, 'sph', [0, 0, 5.4], [1.2, 1.2, 1.2], VIOLET);
        // the sheet it has just done, sliding out as the platen lifts
        var out = clamp((k - 0.56) / 0.36, 0, 1);
        pen.part(f, 'box', [0, 0.12 + (k < 0.5 ? 0 : Math.sin(out * PI) * 1.2), 0.2 + (k > 0.5 ? smooth(out) * 4.2 : 0)], [4.2, 0.08, 5.0], EDGE,
                 { rx: k > 0.5 ? out * 0.3 : 0 });
        pen.part(f, 'box', [0, 0.19 + (k < 0.5 ? 0 : Math.sin(out * PI) * 1.2), 0.2 + (k > 0.5 ? smooth(out) * 4.2 : 0)], [4.0, 0.03, 4.8], '#f8ecd0',
                 { rx: k > 0.5 ? out * 0.3 : 0, ry: 0, dec: 'popup_poster', dw: 1 });
        // the ones hung up to dry
        var n = 4, dx = b[0] - a[0], dz = b[2] - a[2], len = Math.hypot(dx, dz), yaw = Math.atan2(-dz, dx);
        pen.rod(a, b, 0.14, EDGE, null, 'box');
        for (var i = 0; i < n; i++) {
          var u = (i + 0.5) / n, g = child(Rigs.frame([a[0] + dx * u, a[1], a[2] + dz * u], yaw, 1), [0, 0, 0], Math.sin(t * 1.3 + i * 1.1) * 0.09, 0, Math.sin(t * 0.9 + i) * 0.03);
          pen.part(g, 'box', [0, -1.9, 0], [Math.min(3.0, len / n - 0.5), 3.7, 0.07], '#f8ecd0', { dec: 'popup_poster', dw: 1 });
          pen.part(g, 'box', [-0.8, 0.1, 0], [0.3, 0.7, 0.3], '#d8402a'); pen.part(g, 'box', [0.8, 0.1, 0], [0.3, 0.7, 0.3], '#2468d0');
        }
      };
      return me;
    });

    // -------------------------------------------------- the picture stage
    /* A play in three scenes.  Each comes up out of the slots in the floor,
       does what it does, and folds away again. */
    Rigs.register('popup_theatre', function (spec, ctx) {
      var W = spec.w || 62, LONG = 19, me = { radius: 90, at: spec.p, act: -1 };
      me.update = function (dt, t) {
        var n = Math.floor(t / LONG);
        if (n !== me.act) { me.act = n; if (near(ctx, spec.p, 70)) { say(ctx, 'spring', spec.p, 1.2); say(ctx, 'tune', spec.p, 0.7); } }
      };
      me.draw = function (pen, t) {
        var act = Math.floor(t / LONG), k = t - act * LONG, scene = ((act % 3) + 3) % 3;
        var up = spring(k / 0.9) * (1 - smooth((k - LONG + 0.8) / 0.7));
        var f = Rigs.frame(spec.p, 0, 1);
        // every flat hinges at its foot: down is flat on its back
        var flat = function (x, z, delay) { return child(f, [x, 0.05, z], -(1 - clamp(up * 1.15 - delay, 0, 1.12)) * PI / 2, 0, 0); };
        var i, g;
        if (scene === 0) {
          // the sea: three rows of waves against each other, and a ship on them
          g = flat(17, -0.6, 0.02); card(pen, g, 'moon', [0, 13 + Math.sin(k * 0.2) * 2, 0], 7, 10, '#eef0ff', 'moon');
          for (i = 0; i < 3; i++) {
            var sl = Math.sin(t * 0.9 + i * 2.1) * 3.4, bob = Math.sin(t * 1.7 + i * 1.7) * 0.6;
            g = flat(sl, 0.4 + i * 2.6, 0.04 + i * 0.05);
            for (var j = -1; j <= 1; j++) card(pen, g, 'wave', [j * 20, bob + 1.2 - i * 1.6, 0], 21, 8.6 - i * 0.4, ['#2f6fb8', '#3f9ad8', '#6ac0e8'][i], 'wave');
            if (i === 1) {
              var ship = child(flat(-24 + (k / LONG) * 46, 1.8, 0.06), [0, 5.4 + bob, 0], 0, 0, Math.sin(t * 1.5) * 0.09);
              card(pen, ship, 'boat', [0, 0, 0], 15, 8, EDGE);
              pen.part(ship, 'box', [0, 12.6, 0], [0.4, 9.4, 0.4], '#8a5a34');
              card(pen, ship, 'flag', [2.6, 13.4, 0], 5, 3, VIOLET);
            }
          }
        } else if (scene === 1) {
          // the wood, and somebody going home through it with a lantern
          for (i = 0; i < 9; i++) {
            g = flat(-27 + i * 6.8, (i % 3) * 2.2, 0.02 + (i % 3) * 0.06);
            card(pen, child(g, [0, 0, 0], 0, 0, Math.sin(t * 0.8 + i) * 0.025), 'fir', [0, 0, 0], 9.6, 16 + (i * 5) % 6, ['#2f7a48', '#3c9a5a', '#58b86a'][i % 3], 'fir');
          }
          g = flat(22, -0.8, 0.02); card(pen, g, 'sun', [0, 9 - k * 0.4, -0.4], 11, 11, '#ff9a4a', 'sun');
          var wx = 27 - (k / LONG) * 52, step = Math.sin(t * 5);
          g = child(flat(wx, 3.0, 0.1), [0, Math.abs(step) * 0.3, 0], 0, -PI / 2, 0);
          if (global.Mannequin && up > 0.9) person(pen, g, global.Mannequin.merge(global.Mannequin.walk(t * 5, 0.7), { hat: 'beanie', hatColour: '#d8402a', scale: 1.1, t: t }), true);
          pen.part(g, 'box', [-1.3, 2.6, 1.2], [0.9, 1.3, 0.9], '#ffe08a', { m: 'neon' });
        } else {
          // the town, its windows, and a parade of clouds that will not stop
          for (i = 0; i < 3; i++) {
            g = flat(Math.sin(t * 0.3 + i) * 2, 0.2 + i * 2.4, 0.04 + i * 0.06);
            card(pen, g, 'town', [-14 + i * 14, 0, 0], 32, 17 - i * 3.2, ['#7a52c0', '#c85a86', '#e8702c'][i], 'town');
          }
          for (i = 0; i < 4; i++) {
            var cx = ((i * 18 + t * 2.2) % 72) - 36;
            g = flat(clamp(cx, -30, 30), -0.7 + i * 0.3, 0.05);
            card(pen, g, 'cloud', [0, 15.6 + (i % 2) * 2.6, 0], 9 * (1 - smooth((Math.abs(cx) - 26) / 8)) + 0.2, 4.6, EDGE, 'cloud');
          }
        }
      };
      return me;
    });

    // -------------------------------------------------- the carousel book
    Rigs.register('popup_carousel', function (spec, ctx) {
      var R0 = spec.r || 20, me = { radius: 70, at: spec.p, blocks: true, heard: 0 };
      me.update = function (dt, t) {
        if (t - me.heard > 16 && near(ctx, spec.p, 55)) { me.heard = t; say(ctx, 'tune', spec.p, 0.6); }
      };
      var COATS = ['#fffaf0', '#c85a3a', '#3a3440', '#e8b05a', '#8ab4e8', '#fffaf0', '#7a52c0', '#c89a72'];
      me.draw = function (pen, t) {
        for (var i = 0; i < 8; i++) {
          var a = -t * 0.32 + i * TAU / 8, up = Math.sin(t * 1.6 + i * PI / 2), c = COATS[i], tack = i % 2 ? '#d8402a' : '#2468d0';
          var g = Rigs.frame([spec.p[0] + Math.cos(a) * R0, spec.p[1] + 3.4 + up * 1.5, spec.p[2] + Math.sin(a) * R0], Math.atan2(Math.sin(a), -Math.cos(a)), 1);
          var o = { dec: 'popup_card', dw: 1 };
          // the pole, up into the roof
          pen.part(g, 'box', [0, 4.6 - up * 0.75, 0], [0.4, 13.0 - up * 1.5, 0.4], GOLD, { m: 'metal' });
          pen.part(g, 'box', [0, 0, 0], [2.0, 2.4, 5.0], c, o);
          pen.part(g, 'box', [0, 0.2, 2.1], [2.2, 2.7, 1.6], c, o);
          var n = child(g, [0, 1.0, 2.7], 0.62, 0, 0);
          pen.part(n, 'box', [0, 1.4, 0], [1.2, 3.4, 1.5], c, o);
          pen.part(n, 'box', [0, 1.7, -0.95], [0.5, 3.4, 0.7], tack);
          var h = child(n, [0, 3.0, 0.3], 0.55 + Math.sin(t * 1.6 + i) * 0.08, 0, 0);
          pen.part(h, 'box', [0, 0.2, 0.8], [1.2, 1.3, 2.8], c, o);
          pen.part(h, 'box', [0.62, 0.45, 0.4], [0.1, 0.4, 0.4], '#2a2020'); pen.part(h, 'box', [-0.62, 0.45, 0.4], [0.1, 0.4, 0.4], '#2a2020');
          pen.part(h, 'box', [0.35, 1.1, -0.4], [0.3, 0.8, 0.3], c); pen.part(h, 'box', [-0.35, 1.1, -0.4], [0.3, 0.8, 0.3], c);
          pen.part(h, 'box', [0, 0.1, 1.5], [1.35, 0.3, 0.3], tack);
          // the saddle, the tail, four legs at a gallop that never lands
          pen.part(g, 'box', [0, 1.35, -0.2], [2.2, 0.5, 2.2], tack); pen.part(g, 'box', [0, 0.2, -0.2], [2.12, 2.5, 0.5], tack);
          pen.part(child(g, [0, 0.9, -2.5], 0.5 + up * 0.2, 0, 0), 'box', [0, -1.0, -0.4], [0.7, 3.0, 0.7], tack);
          for (var s = -1; s <= 1; s += 2) for (var e = -1; e <= 1; e += 2) {
            var leg = child(g, [s * 0.65, -1.0, e * 1.9], (e > 0 ? -0.8 : 0.7) + s * 0.25 + up * 0.2 * e, 0, 0);
            pen.part(leg, 'box', [0, -1.0, 0], [0.62, 2.2, 0.7], c, o);
            var shin = child(leg, [0, -2.0, 0], e > 0 ? 1.1 : -0.9, 0, 0);
            pen.part(shin, 'box', [0, -0.8, 0], [0.5, 1.8, 0.55], c, o); pen.part(shin, 'box', [0, -1.8, 0.1], [0.7, 0.4, 0.8], '#2a2020');
          }
        }
      };
      return me;
    });

    // ------------------------------------------------------ on the ink
    /* Boats folded out of the margins, one after another down the river:
       each launches at the inkwell and unfolds back into paper in the pool. */
    var along = function (path, u) {
      var n = path.length - 1, x = clamp(u, 0, 1) * n, i = Math.min(n - 1, Math.floor(x)), k = x - i, a = path[i], b = path[i + 1];
      return { p: [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)], yaw: Math.atan2(b[0] - a[0], b[2] - a[2]) };
    };
    Rigs.register('popup_boats', function (spec) {
      var path = spec.run_path, me = { radius: 150, at: spec.p };
      me.draw = function (pen, t) {
        for (var i = 0; i < 5; i++) {
          var u = frac(t / 64 + i / 5), q = along(path, u), bob = Math.sin(t * 1.6 + i * 2) * 0.16;
          var size = smooth(u / 0.05) * (1 - smooth((u - 0.94) / 0.06));
          if (size < 0.03) continue;
          var side = Math.sin(i * 2.4) * 4.0, f = child(Rigs.frame([q.p[0], q.p[1] + bob, q.p[2] + side], q.yaw - PI / 2 + Math.sin(t * 0.5 + i) * 0.2, 1),
                                                       [0, 0, 0], 0, 0, Math.sin(t * 1.3 + i) * 0.07, size);
          var c = [EDGE, '#ffd9a0', '#d6ecfa', '#ffb3c4', '#fff2a8'][i], o = i % 2 ? 'lines' : 'card';
          for (var s = -1; s <= 1; s += 2) card(pen, child(f, [0, -0.2, s * 0.62], s * 0.20, 0, 0), 'boat', [0, 0, 0], 8.4, 4.4, c, o === 'lines' ? 'card' : o, { d: 0.2 });
          pen.part(f, 'box', [0, 0.5, 0], [4.6, 0.3, 1.2], c);
          if (i % 2 === 0) {
            pen.part(f, 'box', [0, 5.2, 0], [0.18, 3.6, 0.18], '#8a5a34');
            card(pen, f, 'flag', [1.3, 5.4, 0], 2.5, 1.5, INK[spec.team], 'card', { d: 0.1 });
          }
          // the ring it leaves
          pen.part(f, 'cyl', [0, 0.02, 0], [10 + Math.sin(t * 2 + i) * 0.8, 0.03, 4.6], '#ffffff', { a: 0.14 });
        }
      };
      return me;
    });

    Rigs.register('popup_waves', function (spec) {
      var W = spec.w || 54, me = { radius: 60, at: spec.p };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1), C = ['#4a2a86', '#6a3fb0', '#8a5ad0', '#a583e0', '#6a3fb0'];
        for (var i = 0; i < 5; i++) {
          var z = -15 + i * 8, wide = W * Math.sqrt(Math.max(0.1, 1 - Math.pow(z / 23, 2))) * 0.94, n = Math.max(1, Math.round(wide / 13));
          var sl = Math.sin(t * 0.8 + i * 1.9) * 2.4, bob = Math.sin(t * 1.5 + i * 1.3) * 0.28;
          for (var k = 0; k < n; k++) {
            card(pen, f, 'wave', [(k - (n - 1) / 2) * (wide / n) * 0.9 + sl, -0.7 + bob, z], wide / n, 2.9, C[i], 'wave', { d: 0.3, ry: i % 2 ? PI : 0 });
          }
        }
        // a swan, of course: folded, so it need not be good at swimming
        var a = t * 0.16, g = Rigs.frame([spec.p[0] + Math.cos(a) * 17, spec.p[1] + 0.5 + Math.sin(t * 1.5) * 0.2, spec.p[2] + Math.sin(a) * 9], Math.atan2(-Math.sin(a) * 17, Math.cos(a) * 9), 1);
        pen.part(g, 'wedge', [0, 1.2, -0.4], [2.6, 2.4, 6.4], EDGE); pen.part(g, 'box', [0, 0.3, 0.4], [2.8, 1.0, 5.0], EDGE);
        var nk = child(g, [0, 1.0, 2.6], 0.2 + Math.sin(t * 0.9) * 0.08, 0, 0);
        pen.part(nk, 'box', [0, 1.8, 0], [0.7, 3.8, 0.8], EDGE); pen.part(nk, 'box', [0, 3.8, 0.7], [0.8, 0.9, 1.9], EDGE);
        pen.part(nk, 'box', [0, 3.7, 1.9], [0.6, 0.5, 0.9], '#ff9a2a'); pen.part(nk, 'box', [0, 3.95, 1.2], [0.9, 0.3, 0.3], '#2a2020');
        for (var s = -1; s <= 1; s += 2) pen.part(g, 'wedge', [s * 1.5, 2.2, -0.8], [0.2, 2.8, 5.0], '#e8e0f8', { rz: -s * 0.35 });
      };
      return me;
    });

    /* The light on the ink: glints that slide down it, and what is still
       coming out of the bottle. */
    Rigs.register('popup_glint', function (spec, ctx) {
      var path = spec.run_path, neck = spec.neck_p, me = { radius: 150, at: spec.p, heard: 0 };
      me.update = function (dt, t) {
        if (t - me.heard > 3.1 && near(ctx, neck, 30)) { me.heard = t; say(ctx, 'drip', neck, 0.8); }
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < 30; i++) {
          var u = 1 - frac(t / 90 + hash(i * 2.3)), q = along(path, u), w = Math.sin(frac(t * 0.24 + hash(i)) * PI);
          var p = [q.p[0], q.p[1], q.p[2] + (hash(i * 5.9) - 0.5) * 19];
          if (pen.away(p) > 260) continue;
          pen.part(Rigs.frame(p, q.yaw, 1), 'box', [0, 0, 0], [0.34 + hash(i * 7) * 0.4, 0.03, 4 + hash(i * 3) * 5], '#ffffff', { a: 0.30 * w });
        }
        for (i = 0; i < 4; i++) {
          var k = frac(t * 0.42 + i / 4), y = neck[1] + 4.4 - k * k * 9.6;
          pen.part(Rigs.frame([neck[0], y, neck[2] - 4 + i * 2.7], 0, 1), 'teardrop', [0, 0, 0], [0.7, 1.2 + k, 0.7], INK[spec.team]);
        }
      };
      return me;
    });

    // ---------------------------------------------------- in the burrow
    /* The bookworm: a page at a time, by the light of himself.  He looks up
       when somebody comes in, pushes his glasses back, and goes on. */
    Rigs.register('popup_worm', function (spec, ctx) {
      var me = { radius: 50, at: spec.p, blocks: true, look: 0, up: 0, leaf: -1 };
      me.update = function (dt, t) {
        var who = nearest(ctx, spec.p, 30), want = 0;
        if (who) {
          var v = Rigs.local(Rigs.frame(spec.p, spec.yaw, 1), [who.pos[0] - spec.p[0], 0, who.pos[2] - spec.p[2]]);
          want = clamp(Math.atan2(v[0], v[2]), -1.5, 1.5);
        }
        var glance = who && frac(t / 7) < 0.42;
        me.look = approach(me.look, glance ? want : 0, 4, dt); me.up = approach(me.up, glance ? 1 : 0, 4, dt);
        var n = Math.floor(t / 9);
        if (n !== me.leaf) { me.leaf = n; if (near(ctx, spec.p, 34)) say(ctx, n % 3 ? 'page' : 'munch', spec.p, 0.7); }
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 130) return;
        var f = Rigs.frame(spec.p, spec.yaw, 1), LIME = '#c4e04a', PALE = '#eef8a0', DARK = '#7a9a2a';
        // coiled on the pincushion, then up
        var n = child(f, [0, 0.9, -1.4], 0, 0, 0), k;
        for (k = 0; k < 7; k++) {
          var a = 2.6 + k * 0.92, r = 3.0 - k * 0.12;
          pen.part(f, 'box', [Math.cos(a) * r, 0.95 + Math.sin(t * 1.1 + k) * 0.08, Math.sin(a) * r - 0.4], [1.9, 1.8, 2.3], k % 2 ? LIME : DARK, { ry: -a });
          pen.part(f, 'box', [Math.cos(a) * r, 0.95, Math.sin(a) * r - 0.4], [2.0, 0.5, 2.36], PALE, { ry: -a, m: 'neon' });
        }
        for (k = 0; k < 4; k++) {
          n = child(n, [0, k ? 1.5 : 0.6, 0], (k < 2 ? -0.16 : 0.13) + Math.sin(t * 0.9 - k * 0.7) * 0.04, me.look * 0.16, 0);
          pen.part(n, 'box', [0, 0.8, 0], [2.3 - k * 0.1, 1.6, 2.1 - k * 0.1], k % 2 ? DARK : LIME);
          pen.part(n, 'box', [0, 0.2, 0], [2.36 - k * 0.1, 0.36, 2.16 - k * 0.1], PALE, { m: 'neon' });
        }
        var h = child(n, [0, 1.6, 0], 0.42 - me.up * 0.5 + Math.sin(t * 0.7) * 0.03, me.look * 0.5 + (1 - me.up) * Math.sin(t * 0.9) * 0.2, 0);
        pen.part(h, 'box', [0, 1.4, 0.3], [2.9, 2.7, 2.7], LIME); pen.part(h, 'box', [0, 0.5, 1.75], [1.5, 0.3, 0.3], DARK);
        for (var s = -1; s <= 1; s += 2) {
          // glasses with square frames, eyes behind them, feelers
          pen.part(h, 'box', [s * 0.75, 1.75, 1.75], [1.25, 1.2, 0.2], '#6a3fb0'); pen.part(h, 'box', [s * 0.75, 1.75, 1.88], [0.95, 0.9, 0.12], '#ffffff', { m: 'neon' });
          var bl = frac(t * 0.23) < 0.03 ? 0.12 : 0.5;
          pen.part(h, 'box', [s * 0.75 + Math.sin(t * 0.9) * 0.12 * (1 - me.up), 1.7 - (1 - me.up) * 0.2, 1.97], [0.42, bl, 0.1], '#1a1a22');
          var fe = child(h, [s * 0.8, 2.7, 0], -0.2, 0, -s * (0.3 + Math.sin(t * 2.3 + s) * 0.12));
          pen.part(fe, 'box', [0, 0.8, 0], [0.18, 1.6, 0.18], DARK); pen.part(fe, 'box', [0, 1.7, 0], [0.5, 0.5, 0.5], '#ffe08a', { m: 'neon' });
          pen.part(h, 'box', [s * 1.5, 1.8, 0.7], [0.12, 0.16, 2.0], '#6a3fb0');
        }
        // the book, and the page going over
        var b = child(f, [0, 3.0 + Math.sin(t * 0.8) * 0.1, 4.0], 0.85, 0, 0);
        for (s = -1; s <= 1; s += 2) {
          var half = child(b, [0, 0, 0], 0, 0, s * 0.16);
          pen.part(half, 'box', [s * 1.7, 0, 0], [3.4, 0.24, 4.4], '#d8402a'); pen.part(half, 'box', [s * 1.6, 0.2, 0], [3.1, 0.2, 4.1], '#f8ecd0', { dec: 'popup_lines', dw: 1 });
        }
        var turn = clamp(frac(t / 9) * 9 / 1.1, 0, 1), leaf = child(b, [0, 0.36, 0], 0, 0, 0.16 + smooth(turn) * (PI - 0.32));
        if (turn < 1) pen.part(leaf, 'box', [1.55, 0, 0], [3.0, 0.05, 4.0], '#fffaf0', { dec: 'popup_lines', dw: 1 });
        for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 2.6, 2.7, 3.6], [0.8, 0.8, 1.8], DARK, { ry: s * 0.4 });
      };
      return me;
    });

    /* Punctuation nobody is using, adrift in the burrow and glowing. */
    Rigs.register('popup_marks', function (spec) {
      var W = spec.w, D = spec.d, me = { radius: Math.max(W, D) / 2 + 20, at: spec.p }, n = Math.round(4 + (W + D) / 10);
      me.draw = function (pen, t) {
        if (pen.eye && Math.hypot(pen.eye[0] - spec.p[0], pen.eye[2] - spec.p[2]) > me.radius + 30) return;    // (nobody can see in from there)
        for (var i = 0; i < n; i++) {
          var h = hash(i * 3.1 + spec.seed), k = hash(i * 7.7 + spec.seed * 2);
          var p = [spec.p[0] + Math.sin(t * (0.05 + h * 0.05) + h * 40) * W * 0.46, spec.p[1] + 1.2 + Math.sin(t * 0.6 + i) * 0.9 + k * 1.4, spec.p[2] + Math.cos(t * (0.06 + k * 0.05) + k * 30) * D * 0.46];
          var f = child(Rigs.frame(p, t * 0.3 + i, 1), [0, 0, 0], 0, 0, Math.sin(t * 0.8 + i * 2) * 0.3), c = [NEON[spec.team], '#ffe08a', '#c8a0ff'][i % 3], o = { m: 'neon' };
          if (i % 4 === 0) { pen.part(f, 'box', [0, 0.55, 0], [0.34, 1.1, 0.34], c, o); pen.part(f, 'box', [0, -0.4, 0], [0.4, 0.4, 0.4], c, o); }
          else if (i % 4 === 1) { pen.part(f, 'box', [0, 0, 0], [0.5, 0.5, 0.5], c, o); pen.part(f, 'box', [-0.1, -0.5, 0], [0.26, 0.6, 0.3], c, { m: 'neon', rz: -0.4 }); }
          else if (i % 4 === 2) { pen.part(f, 'box', [0, 0.4, 0], [0.42, 0.42, 0.42], c, o); pen.part(f, 'box', [0, -0.4, 0], [0.42, 0.42, 0.42], c, o); }
          else for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.3, 0, 0], [0.24, 0.8, 0.24], c, { m: 'neon', rz: 0.3 });
        }
      };
      return me;
    });

    // ------------------------------------------------- lanterns, chains
    Rigs.register('popup_comb', function (spec) {
      var s = spec.s || 1, me = { radius: 30, at: spec.p };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 150) return;
        // opening out and folding flat again, the way they come in the packet
        var k = 0.5 + 0.5 * Math.sin(t * 0.42 + spec.seed * 1.9), open = clamp(k * 1.7 - 0.25, 0.06, 1), sw = Math.sin(t * 0.8 + spec.seed) * 0.05;
        var f = child(Rigs.frame(spec.p, spec.seed + t * 0.12, s), [0, 0, 0], sw, 0, sw * 0.7), red = spec.team === 'red';
        var c = [red ? '#ff7a3a' : '#5ab0f0', GOLD, '#a583e0'][Math.round(spec.seed) % 3], o = { dec: 'popup_comb', dw: 1 };
        pen.part(f, 'box', [0, -0.9, 0], [0.12, 1.8, 0.12], EDGE);
        pen.part(f, 'sph', [0, -4.1, 0], [5.6, 4.9, 5.6 * open], c, o);
        pen.part(f, 'cyl', [0, -1.8, 0], [1.5, 0.3, 1.5 * Math.max(0.3, open)], GOLD); pen.part(f, 'cyl', [0, -6.4, 0], [1.5, 0.3, 1.5 * Math.max(0.3, open)], GOLD);
        for (var i = 0; i < 5; i++) pen.part(f, 'box', [(i - 2) * 0.26, -7.6 - (i % 2) * 0.3, 0], [0.12, 2.0, 0.12], c, { rx: Math.sin(t * 1.4 + i) * 0.12 });
      };
      return me;
    });

    Rigs.register('popup_bunting', function (spec) {
      var a = spec.p, b = spec.q, sag = spec.sag || 2, len = Math.hypot(b[0] - a[0], b[2] - a[2]), n = Math.max(3, Math.round(len / (spec.chain ? 1.5 : 2.6)));
      var me = { radius: len / 2 + 30, at: [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2] }, red = spec.team === 'red';
      var C = red ? ['#d8402a', '#ffcf5a', '#ff8a3a', '#fffaf0'] : ['#2468d0', '#c4e6f8', '#6ab8ec', '#fffaf0'], yaw = Math.atan2(-(b[2] - a[2]), b[0] - a[0]);
      me.draw = function (pen, t) {
        var at = function (u) { return [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - Math.sin(u * PI) * sag * (1 + 0.06 * Math.sin(t * 0.9 + spec.seed)), lerp(a[2], b[2], u)]; };
        var last = a;
        for (var i = 1; i <= n; i++) {
          var p = at(i / n);
          if (!spec.chain) pen.rod(last, p, 0.12, EDGE, null, 'box');
          last = p;
        }
        for (i = 0; i < n; i++) {
          var u = (i + 0.5) / n, f = Rigs.frame(at(u), yaw, 1);
          if (spec.chain) pen.part(f, 'torus', [0, -0.2, 0], [2.0, 2.2, 1.5], C[i % 4], { rx: i % 2 ? PI / 2 : 0, rz: Math.sin(t + i) * 0.06 });
          else pen.part(child(f, [0, -0.1, 0], Math.sin(t * 2.4 + i * 0.9 + spec.seed) * 0.28, 0, 0), 'tri', [0, -1.0, 0], [1.9, 2.0, 0.1], C[i % 4], { rz: PI });
        }
      };
      return me;
    });

    // --------------------------------------------- what folds and springs
    /* Grass and flowers cut out of the page.  They fold flat, lie there a
       while and spring up again, each in its own time; but anybody running by
       has them up in front of their feet, and a capture has them all up. */
    Rigs.register('popup_sprouts', function (spec, ctx) {
      var spots = spec.spots_path, red = spec.team === 'red', me = { radius: 60, at: spec.p, all: -100, heard: 0 };
      var C = red ? ['#f2a02e', '#e8682a', '#f6c23e', '#c83a26'] : ['#6ab8ec', '#eef8fe', '#3f8cd8', '#bfe4f8'];
      var met = spots.map(function () { return [-100, -100]; });       // [when somebody came by, when they were last there]
      me.event = function (kind) { if (kind === 'flag_capture') me.all = Rigs.clock() + 0.3 + hash(spec.seed) * 0.8; };
      me.update = function (dt, t) {
        if (t - me.heard < 0.12) return;
        me.heard = t;
        var list = ctx.players ? ctx.players() : [], any = false;
        for (var j = 0; j < list.length; j++) any = any || (list[j].pos && Math.hypot(list[j].pos[0] - spec.p[0], list[j].pos[2] - spec.p[2]) < 44);
        if (!any) return;
        for (var i = 0; i < spots.length; i++) for (j = 0; j < list.length; j++) {
          var q = list[j].pos;
          if (!q || Math.hypot(q[0] - spots[i][0], q[2] - spots[i][2]) > 13 || Math.abs(q[1] - spots[i][1]) > 8) continue;
          if (t - met[i][1] > 5) { met[i][0] = t; if (i % 3 === 0 && near(ctx, spots[i], 26)) say(ctx, 'spring', spots[i], 0.5); }
          met[i][1] = t;
        }
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < spots.length; i++) {
          if (pen.away(spots[i]) > 170) continue;
          var h = hash(i * 5.3 + spec.seed * 1.7), k = frac(t / (17 + h * 9) + h * 3), since = t - me.all;
          var up = k < 0.04 ? spring(k / 0.04) : (k < 0.46 ? 1 : 1 - smooth((k - 0.46) / 0.04));
          var came = t - met[i][0], left = t - met[i][1];
          if (left < 5) up = Math.max(up, left < 4 ? spring(came / 0.35) : 1 - smooth((left - 4) / 0.9));
          if (since > 0 && since < 7) up = since < 0.5 ? 1 - smooth(since / 0.5) : spring((since - 0.6 - h * 0.7) / 0.5);
          var f = Rigs.frame(spots[i], h * 6.28, 1), lie = (1 - up) * PI / 2, s = 0.8 + h * 0.5, c = C[i % 4];
          if (i % 3 === 0) {
            for (var q = 0; q < 2; q++) card(pen, child(f, [0, 0.06, 0], lie, q * PI / 2, 0), 'grass', [0, 0, 0], 6.4 * s, 4.6 * s, c, 'card', { d: 0.24 });
          } else {
            var g = child(f, [0, 0.06, 0], lie, 0, Math.sin(t * 1.1 + i) * 0.05 * up);
            pen.part(g, 'box', [0, 2.4 * s, 0], [0.34, 4.8 * s, 0.24], red ? '#7a4630' : '#66789a');
            pen.part(g, 'leaf', [0.9, 1.6 * s, 0], [1.0, 2.2, 0.2], C[(i + 1) % 4], { rz: -0.9 });
            pen.part(g, 'flower', [0, 5.3 * s, 0.1], [4.0 * s, 4.0 * s, 0.3], EDGE); pen.part(g, 'flower', [0, 5.3 * s, 0.26], [3.4 * s, 3.4 * s, 0.3], c);
            pen.part(g, 'disc', [0, 5.3 * s, 0.5], [1.2 * s, 1.2 * s, 0.3], GOLD);
          }
          if (pen.near) pen.part(f, 'box', [0, 0.04, -1.2], [2.6, 0.04, 2.0], EDGE, { dec: 'popup_tab', dw: 1 });
        }
      };
      return me;
    });

    /* Pull tabs: an arrow, a slot, and whatever is on the other end -- which
       is for whoever stands on one to find out. */
    Rigs.register('popup_tabs', function (spec, ctx) {
      var me = { radius: 30, at: spec.p, pulled: -100, on: false }, c = TEAM[spec.team], SAYS = ['boo!', 'ow!', 'psst'];
      me.update = function (dt, t) {
        var who = nearest(ctx, spec.p, 5.5), on = !!who;
        if (on && !me.on && t - me.pulled > 5) { me.pulled = t; say(ctx, 'spring', spec.p, 1.4); }
        me.on = on;
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 200) return;
        var since = t - me.pulled, held = since < 4.2, k = frac(t / 8 + spec.seed * 0.31);
        var out = held ? spring(since / 0.3) : (k < 0.25 ? spring(k / 0.25) : (k < 0.6 ? 1 : 1 - smooth((k - 0.6) / 0.2))) * 0.6;
        var f = Rigs.frame(spec.p, spec.yaw, 1);
        pen.part(f, 'box', [0, 0.10, -0.4], [6.4, 0.10, 0.6], '#5a4048');
        var g = child(f, [0, 0.12, out * 4.2], 0, 0, 0);
        pen.part(g, 'box', [0, 0, 1.4], [5.0, 0.08, 6.0], EDGE); pen.part(g, 'arrow', [0, 0.09, 3.0], [2.6, 3.0, 0.08], c, { rx: PI / 2 });
        write(pen, child(g, [0, 0.05, 1.0], 0, 0, 0), 'pull', -1.75, 0.02, 0, 1.9, 9, true);
        if (!held) return;
        var up = since < 3.8 ? spring((since - 0.12) / 0.34) : 1 - smooth((since - 3.8) / 0.4);
        var p = child(f, [0, 0.1, -3.2], -(1 - up) * PI / 2, 0, Math.sin(t * 7) * 0.06), word = SAYS[Math.round(spec.seed) % 3];
        pen.part(p, 'box', [0, 2.2, -0.3], [0.9, 4.4, 0.3], EDGE);
        card(pen, p, 'burst', [0, 3.2, 0], 11.0, 8.0, GOLD, 'card', { d: 0.5 });
        write(pen, child(p, [0, 7.2, 0.3], 0, 0, 0), word, -measure(word) * 4.2 / 2.56, 0, 0, 4.2, 9, false);
      };
      return me;
    });

    // --------------------------------------------------- the castle's clock
    /* The long hand goes round once in a round, so it is the round's time
       that the reader can tell; the bell rings a capture. */
    Rigs.register('popup_clock', function (spec, ctx) {
      var me = { radius: 160, at: spec.p, ring: -100 };
      me.event = function (kind) { if (kind === 'flag_capture') { me.ring = Rigs.clock(); for (var i = 0; i < 3; i++) say(ctx, 'bell', [spec.p[0], spec.bell_y, spec.p[2]], i ? 0 : 2.4); } };
      me.draw = function (pen, t) {
        var r = ctx.round ? ctx.round() : null, k = r && r.time_left !== undefined && r.length ? 1 - r.time_left / r.length : frac(t / 900);
        var R0 = spec.r || 9.6;
        for (var i = 0; i < 4; i++) {
          var f = child(Rigs.frame(spec.p, i * PI / 2, 1), [0, 0, R0], 0, 0, 0);
          var m = child(f, [0, 0, 0.1], 0, 0, -k * TAU), h = child(f, [0, 0, 0], 0, 0, -(8 + k) * TAU / 12);
          pen.part(m, 'arrow', [0, 2.1, 0], [1.3, 4.6, 0.16], '#3a2a5a'); pen.part(h, 'arrow', [0, 1.4, 0], [1.7, 3.2, 0.16], '#d8402a');
          pen.part(f, 'disc', [0, 0, 0.2], [1.2, 1.2, 0.3], GOLD, { m: 'metal' });
        }
        var since = t - me.ring, sw = since < 9 ? Math.sin(since * 5.2) * 0.75 * Math.exp(-since * 0.26) : Math.sin(t * 0.7) * 0.03;
        var b = child(Rigs.frame([spec.p[0], spec.bell_y + 4.4, spec.p[2]], 0, 1), [0, 0, 0], 0, 0, sw);
        pen.part(b, 'bell', [0, -3.0, 0], [7.0, 6.2, 7.0], GOLD, { m: 'metal' }); pen.part(b, 'sph', [0, -6.0, 0], [1.5, 1.5, 1.5], '#c98f22', { m: 'metal' });
        pen.part(b, 'box', [0, 0.2, 0], [9.6, 0.7, 0.7], '#7d5230');
        // a pennant on every tower
        [[0, 46.0, 0, 9], [-52, 17.4, -39, 6.4], [52, 17.4, -39, 6.4], [-52, 17.4, 39, 6.4], [52, 17.4, 39, 6.4]].forEach(function (q, i) {
          var at = [spec.p[0] + q[0], spec.p[1] + q[1], spec.p[2] + q[2]], w = q[3], c = i === 0 ? VIOLET : (q[0] < 0 ? TEAM.red : TEAM.blue);
          pen.part(Rigs.frame(at, 0, 1), 'box', [0, w * 0.45, 0], [0.3, w * 0.9, 0.3], GOLD, { m: 'metal' });
          var yaw = 0.5 + Math.sin(t * 0.31 + i) * 0.5;
          for (var k = 0; k < 2; k++) {
            var g = child(Rigs.frame(at, yaw + Math.sin(t * 2.3 + i - k) * 0.16 * (k + 1), 1), [k ? Math.cos(0.1) * w * 0.5 : 0, w * 0.62, 0], 0, 0, 0);
            pen.part(g, 'box', [w * 0.25, 0, 0], [w * 0.5 + 0.1, w * 0.42 * (1 - k * 0.3), 0.12], k ? EDGE : c);
          }
        });
      };
      return me;
    });

    // ------------------------------------------------------- overhead
    /* What hangs over a paper landscape: stars, clouds and a moon, on
       threads that go up into the dark. */
    Rigs.register('popup_strings', function (spec) {
      var P = spec.p, HUNG = [[-118, 74, -96, 'cloud', 34], [112, 82, -120, 'cloud', 42], [-196, 88, 92, 'cloud', 38], [204, 78, 104, 'cloud', 34],
                              [-52, 96, -166, 'cloud', 30], [64, 104, 178, 'cloud', 36], [-262, 78, -40, 'cloud', 28], [266, 90, -52, 'cloud', 32]];
      var me = { radius: 700, at: P };
      me.draw = function (pen, t) {
        var i, p, f, sw;
        for (i = 0; i < HUNG.length; i++) {
          var h = HUNG[i];
          sw = Math.sin(t * 0.24 + i * 1.7);
          p = [P[0] + h[0] + sw * 5, P[1] + h[1] + Math.sin(t * 0.4 + i) * 1.4, P[2] + h[2]];
          f = Rigs.frame(p, Math.sin(t * 0.17 + i * 2.2) * 0.55, 1);
          card(pen, f, 'cloud', [0, 0, 0], h[4], h[4] * 0.5, EDGE, 'cloud', { d: 1.2 });
          card(pen, f, 'cloud', [h[4] * 0.16, -h[4] * 0.05, 1.6], h[4] * 0.62, h[4] * 0.31, i % 2 ? '#f0dcff' : '#ffe6d0', 'cloud', { d: 1.0 });
          for (var s = -1; s <= 1; s += 2) pen.rod(point(f, [s * h[4] * 0.2, h[4] * 0.36, 0]), [P[0] + h[0] + s * h[4] * 0.2, P[1] + 330, P[2] + h[2]], 0.18, '#d8c8e8', null, 'box');
        }
        for (i = 0; i < 26; i++) {
          var x = (hash(i * 3.3) - 0.5) * 560, z = (hash(i * 8.1) - 0.5) * 400, y = 62 + hash(i * 5.7) * 66, r = 4.4 + hash(i * 2.9) * 5.4;
          p = [P[0] + x + Math.sin(t * 0.3 + i) * 2.2, P[1] + y, P[2] + z];
          f = Rigs.frame(p, t * (0.2 + hash(i) * 0.3) + i, 1);
          pen.part(f, 'star', [0, 0, 0], [r * 1.24, r * 1.24, 0.6], EDGE); pen.part(f, 'star', [0, 0, 0], [r, r, 1.0], i % 3 ? GOLD : '#ffe8a0', i % 3 ? null : { m: 'neon' });
          pen.rod([p[0], p[1] + r * 0.6, p[2]], [P[0] + x, P[1] + 330, P[2] + z], 0.12, '#d8c8e8', null, 'box');
        }
      };
      return me;
    });

    /* A page folded into a dart, somebody on it, and the only thing they
       have to say on a ribbon behind them. */
    Rigs.register('popup_plane', function (spec, ctx) {
      var R0 = spec.r || 150, SAYS = ['mind the gutter', 'are we there yet', 'read me again'], me = { radius: R0 + 160, at: spec.p, heard: 0 };
      var spot = function (t) {
        var a = t * 0.11;
        return [spec.p[0] + Math.sin(a) * R0 * 1.55, spec.p[1] + Math.sin(a * 2.3) * 9, spec.p[2] + Math.sin(a * 2) * R0 * 0.62];
      };
      me.update = function (dt, t) {
        var p = spot(t);
        if (t - me.heard > 7 && near(ctx, p, 60)) { me.heard = t; say(ctx, 'rustle', p, 1); }
      };
      me.draw = function (pen, t) {
        var p = spot(t), q = spot(t + 0.3), yaw = Math.atan2(q[0] - p[0], q[2] - p[2]), r0 = spot(t - 0.3);
        var bank = clamp(Rigs.approachAngle(0, yaw - Math.atan2(p[0] - r0[0], p[2] - r0[2]), 9, 1) * 7, -0.7, 0.7);
        var f = child(Rigs.frame(p, yaw, 1.7), [0, 0, 0], -(q[1] - p[1]) * 0.05, 0, -bank);
        for (var s = -1; s <= 1; s += 2) {
          pen.part(child(f, [s * 0.1, 0, 0], 0, 0, s * 0.24), 'wedge', [s * 2.0, 0, -0.5], [0.12, 4.0, 11], EDGE, { rz: -s * PI / 2, dec: 'popup_card', dw: 1 });
          pen.part(child(f, [0, 0, 0], 0, 0, s * 0.10), 'wedge', [0, -0.8, -0.5], [0.12, 1.8, 10.6], '#e8dcc0', { rx: 0, rz: PI });
          pen.part(child(f, [s * 0.1, 0.12, 0], 0, 0, s * 0.24), 'box', [s * 1.6, 0, -4.4], [2.6, 0.05, 0.9], s < 0 ? '#d8402a' : '#2468d0');
        }
        var M = global.Mannequin;
        if (M && pen.away(p) < 280) person(pen, child(f, [0, 0.1, -1.4], 0, 0, 0, 0.62), M.merge(M.wave(t, Math.sin(t * 0.2) > 0 ? 1 : -1), { sit: 'ground', seat: 0.1, hat: 'visor', hatColour: '#7a52c0', kit: ['scarf'], t: t }), true);
        // the ribbon behind them, printed on both sides
        var text = SAYS[Math.floor(t / 57) % SAYS.length], size = 6.0, em = size / 1.28, L = measure(text) * em + 5, back = 13;
        var way = [Math.sin(yaw), Math.cos(yaw)];
        var behind = function (d) {
          return [p[0] - way[0] * (back + d), p[1] - 0.4 + Math.sin(t * 2.6 - d * 0.16) * (0.3 + d * 0.012), p[2] - way[1] * (back + d)];
        };
        pen.rod(point(f, [0, -0.2, -5.8]), behind(0), 0.14, '#c8b8d8', null, 'box');
        var n = Math.ceil(L / 3.4), half = L / n;
        for (var i = 0; i < n; i++) pen.part(Rigs.frame(behind((i + 0.5) * half), yaw + PI / 2, 1), 'box', [0, 0, 0], [half + 0.1, size * 1.05, 0.12], i % 2 ? EDGE : '#fff3dc');
        for (var side = 0; side < 2; side++) {
          var d = 2.5;
          for (i = 0; i < text.length; i++) {
            var w = (EMS[text[i]] || 0.3) * em;
            if (text[i] !== ' ') {
              pen.part(Rigs.frame(behind(side ? L - d - w / 2 : d + w / 2), yaw + (side ? -PI / 2 : PI / 2), 1), 'pk_stamp', [0, 0, 0.10], [w * 0.97, size, 0.04], INKY,
                       { a: -1, dec: 'popup_' + (MARKS[text[i]] || text[i]) });
            }
            d += w;
          }
        }
      };
      return me;
    });

    // ------------------------------------------------------ in the lane
    /* Paper dolls: one folded sheet, one snip, five friends. */
    Rigs.register('popup_dolls', function (spec) {
      var red = spec.team === 'red', C = red ? ['#d8402a', '#ff9a4a', '#ffcf5a', '#ff9a4a', '#d8402a'] : ['#2468d0', '#7cc4f8', '#c4e6f8', '#7cc4f8', '#2468d0'];
      var me = { radius: 40, at: spec.p, glad: -100 };
      me.event = function (kind, msg) { if (kind === 'flag_capture' && msg && msg.team === spec.team) me.glad = Rigs.clock(); };
      me.draw = function (pen, t) {
        var glad = smooth(1 - (t - me.glad) / 7), beat = t * (2.2 + glad * 1.6), pleat = 0.55 + 0.38 * Math.sin(beat * 0.5), w = 4.0;
        var step = Math.cos(pleat) * w * 1.02, f = child(Rigs.frame(spec.p, spec.yaw, 1), [0, 0, Math.sin(beat * 0.25) * 2.0], 0, 0, 0);
        for (var i = 0; i < 5; i++) {
          var a = (i % 2 ? 1 : -1) * pleat, hop = Math.abs(Math.sin(beat + i * 0.5)) * (0.5 + glad * 1.2);
          var g = child(f, [(i - 2) * step, hop + 0.05, 0], 0, a, Math.sin(beat + i) * 0.07);
          card(pen, g, 'doll', [0, 0, 0], w, 5.4, C[i], 'card', { d: 0.22 });
          pen.part(g, 'box', [0, 2.3, 0.14], [1.7, 0.3, 0.05], EDGE); pen.part(g, 'box', [0, 2.3, -0.14], [1.7, 0.3, 0.05], EDGE);
        }
      };
      return me;
    });

    /* The proof-reader.  The last word of the last line has been set wrong,
       and they are going to get it off if it takes all night. */
    Rigs.register('popup_editor', function (spec, ctx) {
      var at = spec.at_p, me = { radius: 40, at: at, heard: 0 };
      me.update = function (dt, t) { if (t - me.heard > 1.3 && near(ctx, at, 24)) { me.heard = t; say(ctx, 'scratch', at, 1); } };
      me.draw = function (pen, t) {
        var M = global.Mannequin, F = folk(), f = Rigs.frame([at[0] + 3.2, at[1] + 0.05, at[2] + 2.0], PI, 1), red = '#e03038';
        // the mark that means "these two are the wrong way round"
        var P = [[-0.6, -5.2], [2.8, -5.8], [4.2, -3.0], [4.4, 1.6], [6.2, 4.8], [9.4, 4.4]];
        for (var i = 0; i < P.length - 1; i++) pen.rod([at[0] + P[i][0], at[1] + 0.16, at[2] + P[i][1]], [at[0] + P[i + 1][0], at[1] + 0.16, at[2] + P[i + 1][1]], 0.34, red, null, 'box');
        write(pen, Rigs.frame([at[0] + 12.4, at[1] + 0.1, at[2] - 6.4], 0, 1), 'tr.', 0, 0, 0, 3.0, 9, true);
        if (!M || !F || pen.away(at) > 220) return;
        var rub = Math.sin(t * 9) * (frac(t / 6) < 0.8 ? 1 : 0), stop = frac(t / 6) > 0.84;
        var pose = F.kneel({ lean: stop ? 0.15 : 0.7, nod: stop ? -0.3 : 0.35, t: t, hat: 'visor', hatColour: '#3c9a5a', kit: ['vest'] });
        pose.aimR = F.trunk([-0.5 + rub * 0.5, 0.3, 2.3], pose);
        pose.aimL = stop ? F.trunk([1.2, 5.6, 0.5], pose) : F.trunk([0.8, 0.15, 1.8], pose);
        pose.hold = function (p2, h) { p2.part(h, 'box', [0, 0, 0.5], [0.24, 0.24, 1.5], '#c9d2de', { m: 'metal', rx: 0.5 }); p2.part(h, 'box', [0, 0.1, -0.3], [0.34, 0.34, 0.8], '#8a5a34', { rx: 0.5 }); };
        person(pen, f, pose, true);
        // what comes off
        for (i = 0; i < 6; i++) {
          var u = frac(t * 1.4 + i / 6);
          if (!stop) pen.part(Rigs.frame([at[0] + 3.6 + (hash(i) - 0.5) * 4 * u, at[1] + 0.3 + Math.sin(u * PI) * 1.6, at[2] - 0.6 - u * 1.6], i, 1), 'box', [0, 0, 0], [0.24, 0.05, 0.16], i % 2 ? INKY : EDGE, { rx: t * 6 + i });
        }
        // and the ladder they came up by, leant on the full stop
        pen.part(Rigs.frame([at[0] + 15, at[1] + 1.4, at[2] + 3], 0, 1), 'box', [0, 0, 0], [2.6, 2.6, 2.6], EDGE, { dec: 'popup_edges', dw: 1 });
      };
      return me;
    });

    // ---------------------------------------------------- the bed itself
    Rigs.register('popup_backbed', function (spec, ctx) {
      var ox = spec.p[0], oz = spec.p[2] + 560, me = { radius: 1200, at: [ox, 0, oz], wag: 0 };
      me.draw = function (pen, t) {
        // toes under the quilt, that will not keep still
        var i, s, f;
        for (s = -1; s <= 1; s += 2) {
          var tw = Math.sin(t * 0.8 + s) * 0.10 + (frac(t / 13 + s * 0.1) < 0.12 ? Math.sin(t * 9) * 0.13 : 0);
          f = child(Rigs.frame([ox + s * 150, 44, oz - 556], 0, 1), [0, 0, 0], tw, 0, s * 0.12 + tw * 0.4);
          pen.part(f, 'pk_quilt', [0, 26, 0], [104, 54, 74], s < 0 ? '#e87aa8' : '#58a86a', { dec: 'popup_quilt_' + (s < 0 ? 'stars' : 'check'), dw: 1 });
        }
        // a bear, that has heard this one before
        var nod = Math.sin(t * 0.5) * 0.04, BEAR = '#b8824a', DARK = '#8a5a30', PAW = '#e8c890';
        f = child(Rigs.frame([ox - 560, -8, oz + 190], 1.15, 1.0), [0, 0, 0], -0.10, 0, 0.06);
        var o = { dec: 'popup_plush', dw: 1 };
        pen.part(f, 'box', [0, 58, 0], [96, 112, 76], BEAR, o); pen.part(f, 'box', [0, 52, 39], [62, 74, 6], PAW, o);
        var h = child(f, [0, 118, 4], 0.10 + nod, Math.sin(t * 0.23) * 0.25, nod);
        pen.part(h, 'box', [0, 38, 0], [92, 76, 72], BEAR, o); pen.part(h, 'box', [0, 26, 42], [44, 32, 18], PAW, o); pen.part(h, 'box', [0, 36, 52], [16, 10, 6], '#3a2418');
        for (s = -1; s <= 1; s += 2) {
          pen.part(h, 'box', [s * 40, 80, -4], [30, 30, 14], DARK, o); pen.part(h, 'box', [s * 40, 80, 4], [18, 18, 4], PAW, o);
          var arm = child(f, [s * 50, 96, 8], -0.5 + Math.sin(t * 0.5 + s) * 0.03, 0, s * 0.35);
          pen.part(arm, 'box', [0, -34, 0], [30, 72, 32], DARK, o); pen.part(f, 'box', [s * 34, 12, 62], [36, 34, 66], DARK, o); pen.part(f, 'box', [s * 34, 14, 96], [26, 24, 4], PAW, o);
        }
        // one eye, and one button
        pen.part(h, 'box', [-20, 48, 37], [10, 12, 4], '#1a1a1e'); pen.part(h, 'box', [20, 48, 37], [14, 14, 3], '#d8402a'); pen.part(h, 'box', [20, 48, 39], [3, 3, 2], EDGE, { rz: 0.8 });
        pen.part(f, 'box', [0, 110, 34], [54, 10, 16], VIOLET); pen.part(f, 'box', [-22, 108, 44], [24, 20, 6], VIOLET, { rz: 0.3 }); pen.part(f, 'box', [22, 108, 44], [24, 20, 6], VIOLET, { rz: -0.3 });
        // cocoa, going cold
        f = Rigs.frame([ox + 520, -6, oz + 250], 0.6, 1);
        pen.part(f, 'box', [0, -4, 0], [250, 8, 190], '#8a5a34'); pen.part(f, 'cyl', [0, 40, 0], [84, 80, 84], '#e8562a'); pen.part(f, 'cyl', [0, 78, 0], [76, 6, 76], '#5a2e18');
        pen.part(f, 'torus', [50, 42, 0], [54, 60, 54], '#e8562a', { rx: PI / 2 });
        card(pen, f, 'cloud', [0, 24, 42.6], 50, 25, EDGE, 'cloud', { d: 0.6 });
        for (i = 0; i < 3; i++) pen.part(f, 'box', [-16 + i * 15, 83 + Math.sin(t + i) * 0.8, (i % 2) * 14 - 6], [13, 9, 13], '#fff4ee', { ry: i });
        for (i = 0; i < 6; i++) {
          var u = frac(t * 0.10 + i / 6), a = Math.sin(u * PI) * 0.20;
          pen.part(Rigs.frame([f.p[0] + Math.sin(t * 0.5 + i * 2) * 14 * u, 84 + u * 120, f.p[2] + Math.cos(i * 3) * 12], 0, 1), 'sph', [0, 0, 0], [26 + u * 40, 40 + u * 30, 26 + u * 40], '#f4e8ff', { a: a });
        }
        // the alarm clock: it is the round's time on it, and it knows
        var r = ctx.round ? ctx.round() : null, left = r && r.time_left !== undefined ? r.time_left : 900 - (t % 900), late = left < 60;
        var g = child(Rigs.frame([ox + 560, 30, oz - 60], -PI / 2, 1), [0, 0, 0], 0, 0, late ? Math.sin(t * 40) * 0.04 : 0);
        pen.part(g, 'cyl', [0, 40, 0], [96, 34, 96], '#d8402a', { rx: PI / 2 }); pen.part(g, 'cyl', [0, 40, 17.4], [84, 2, 84], EDGE, { rx: PI / 2 });
        for (i = 0; i < 12; i++) { var n = i * TAU / 12; pen.part(g, 'box', [Math.sin(n) * 35, 40 + Math.cos(n) * 35, 19], [3.6, i % 3 ? 6 : 11, 1], INKY, { rz: -n }); }
        var k = left / ((r && r.length) || 900);
        pen.part(child(g, [0, 40, 20], 0, 0, -(1 - k) * TAU), 'box', [0, 14, 0], [4, 30, 1.4], INKY); pen.part(child(g, [0, 40, 21], 0, 0, -frac(t / 60) * TAU), 'box', [0, 12, 0], [1.4, 38, 1], '#d8402a');
        for (s = -1; s <= 1; s += 2) { pen.part(g, 'hemi', [s * 28, 92, 0], [40, 26, 40], GOLD, { rz: -s * 0.4, m: 'metal' }); pen.part(g, 'box', [s * 26, -8, 0], [9, 22, 12], '#8c1f22', { rz: s * 0.4 }); }
        pen.part(g, 'box', [late ? Math.sin(t * 40) * 9 : 0, 96, 0], [6, 22, 6], STEEL, { m: 'metal' });
      };
      return me;
    });
  }

  if (Rigs) {
    // ------------------------------------------------- the page goes over
    /* A chapter won: the ghost of a page lifts off the losers' half, goes
       right over everybody's heads and comes down on the winners'. */
    Rigs.register('popup_turn', function (spec) {
      var me = { radius: 900, at: spec.p, began: -100, way: 1 }, LONG = 318, WIDE = 426, N = 14, LAST = 2.9;
      me.event = function (kind, msg) { if (kind === 'flag_capture') { me.began = Rigs.clock(); me.way = msg && msg.team === 'red' ? -1 : 1; } };
      me.draw = function (pen, t) {
        var k = (t - me.began) / LAST;
        if (k < 0 || k > 1) return;
        var a = smooth(k) * PI, seg = LONG / N, fade = Math.min(1, k * 7, (1 - k) * 7), x = 0, y = 2, bend = Math.sin(k * PI) * 0.95;
        for (var i = 0; i < N; i++) {
          // the free edge lags behind the bound one, as paper does
          var b = clamp(a - bend * Math.pow((i + 0.5) / N, 1.4), 0.02, PI - 0.02), dx = -me.way * Math.cos(b) * seg, dy = Math.sin(b) * seg;
          pen.part(Rigs.frame([spec.p[0] + x + dx / 2, y + dy / 2, spec.p[2]], 0, 1), 'box', [0, 0, 0], [seg + 0.4, 0.5, WIDE], i === N - 1 ? GOLD : '#fff6e0',
                   { rz: Math.atan2(dy, dx), a: 0.30 * fade, dec: i < N - 1 ? 'popup_lines' : null, dw: 1 });
          x += dx; y += dy;
        }
      };
      return me;
    });

    // ---------------------------------------------------- the weather
    /* Each kingdom's own, on top of the confetti that falls on both: embers
       going up on one page, cut-paper snow coming down on the other. */
    Rigs.register('popup_flurry', function (spec) {
      var me = { radius: 900, at: spec.p }, roofs = spec.roofs || [], ox = spec.p[0], oz = spec.p[2], L = 84, H = 40;
      var wrap = function (v, l) { return v - Math.floor(v / l) * l; };
      me.draw = function (pen, t) {
        var e = pen.eye;
        if (!e || e[1] < -1) return;
        for (var i = 0; i < 46; i++) {
          var h = hash(i * 1.7), k = hash(i * 4.9), m = hash(i * 9.1);
          var x = e[0] - L / 2 + wrap(h * L + Math.sin(t * 0.5 + i) * 3 - e[0] + L / 2, L), z = e[2] - L / 2 + wrap(k * L + Math.cos(t * 0.4 + i * 2) * 3 - e[2] + L / 2, L);
          var u = x - ox, red = u < 0;
          if (Math.abs(u) < 22) continue;
          var y = e[1] - 12 + wrap(m * H + (red ? t * (3.2 + h * 2) : -t * (2.6 + h * 1.4)) - e[1] + 12, H);
          var hid = false;
          for (var r = 0; r < roofs.length && !hid; r++) {
            var q = roofs[r];
            hid = Math.abs(u) > q[0] && Math.abs(u) < q[1] && z - oz > q[2] && z - oz < q[3] && y < q[4];
          }
          if (hid || y < 0.4) continue;
          var f = Rigs.frame([x, y, z], t * (0.6 + h) + i, 1);
          if (red) pen.part(f, 'flame', [0, 0, 0], [0.42 + k * 0.3, 0.7 + k * 0.5, 0.12], i % 3 ? '#ffb43c' : '#ff6a2a', { m: 'neon', rz: Math.sin(t * 2 + i) * 0.4 });
          else pen.part(f, 'snowflake', [0, 0, 0], [0.9 + k * 0.7, 0.9 + k * 0.7, 0.08], i % 3 ? '#ffffff' : '#bfe4ff', { rx: 0.5 + h, rz: t * 0.5 + i });
        }
      };
      return me;
    });

    // ------------------------------------------------- what lives here
    /* Cut-out deer: card, like everything; when somebody comes too near they
       do what card does, and fall flat on the page until it is over. */
    Rigs.register('popup_deer', function (spec, ctx) {
      var me = { radius: 30, at: spec.p, blocks: true, flat: 0, scared: -100, v: 0 };
      me.update = function (dt, t) {
        var was = t - me.scared < 4.5;
        if (nearest(ctx, spec.p, 17)) me.scared = t;
        if (!was && t - me.scared < 0.1 && near(ctx, spec.p, 50)) say(ctx, 'spring', spec.p, 0.8);
        // down with a slap, up again with a wobble
        var want = t - me.scared < 4.5 ? 1 : 0;
        me.v += ((want - me.flat) * (want ? 90 : 26) - me.v * (want ? 15 : 5.2)) * Math.min(dt, 0.05);
        me.flat = clamp(me.flat + me.v * Math.min(dt, 0.05), -0.16, 1);
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 190) return;
        var red = spec.team === 'red', C = red ? '#c8622a' : '#8ab4dc', P = red ? '#ffd9a0' : '#eef7ff', D = red ? '#7a3a1a' : '#4a6a9a';
        var f = child(Rigs.frame(spec.p, spec.yaw, spec.s || 1), [0, 0.1, 0], 0, 0, me.flat * (PI / 2 - 0.04)), o = { dec: 'popup_card', dw: 1 };
        var graze = smooth(Math.sin(t * 0.33 + spec.seed * 2) * 2 - 0.6) * (1 - me.flat), x = 0;
        // (all of it in one thickness, edge on from the front)
        pen.part(f, 'box', [x, 5.0, 0], [0.7, 2.8, 6.4], C, o); pen.part(f, 'box', [x, 5.0, 0], [0.5, 3.3, 6.9], EDGE);
        pen.part(f, 'box', [x, 3.9, 0.2], [0.76, 0.7, 4.6], P);
        for (var i = 0; i < 4; i++) {
          var z = [-2.6, -1.9, 2.0, 2.7][i], st = i % 2 ? 0.06 : -0.06;
          pen.part(f, 'box', [x, 1.9, z], [0.6, 3.8, 0.66], i % 2 ? C : D, { rx: st }); pen.part(f, 'box', [x, 0.3, z], [0.7, 0.6, 0.9], D);
        }
        pen.part(f, 'box', [x, 6.5, -3.4], [0.6, 1.2, 0.9], P, { rx: -0.4 + Math.sin(t * 6) * (frac(t * 0.2 + spec.seed) < 0.1 ? 0.4 : 0) });
        var n = child(f, [x, 5.8, 2.8], 0.45 + graze * 1.35, 0, 0);
        pen.part(n, 'box', [0, 1.6, 0], [0.7, 3.8, 1.5], C, o); pen.part(n, 'box', [0, 1.6, 0.75], [0.74, 3.0, 0.3], P);
        var h = child(n, [0, 3.4, 0.2], 0.55 - graze * 0.35, 0, 0);
        pen.part(h, 'box', [0, 0.3, 0.9], [0.8, 1.5, 2.9], C, o); pen.part(h, 'box', [0, 0.05, 2.4], [0.84, 0.8, 0.6], D);
        pen.part(h, 'box', [0.42, 0.6, 0.9], [0.06, 0.4, 0.4], '#1a1a22'); pen.part(h, 'box', [-0.42, 0.6, 0.9], [0.06, 0.4, 0.4], '#1a1a22');
        pen.part(h, 'box', [0, 1.3, -0.7], [0.5, 0.5, 1.3], C, { rx: 0.6 });
        if (!spec.small) for (i = 0; i < 2; i++) {
          var a = child(h, [0, 0.9, -0.1 + i * 0.4], -0.5 + i * 0.62, 0, 0);
          pen.part(a, 'box', [0, 1.5, 0], [0.36, 3.0, 0.36], GOLD); pen.part(a, 'box', [0, 1.5, 0.5], [0.3, 0.32, 1.1], GOLD, { rx: -0.6 }); pen.part(a, 'box', [0, 2.4, 0.5], [0.3, 0.3, 1.0], GOLD, { rx: -0.6 });
        }
      };
      return me;
    });

    /* Butterflies in the pressed garden, which have got away with it. */
    Rigs.register('popup_flutter', function (spec) {
      var me = { radius: 50, at: spec.p, blocks: true }, n = spec.n || 7;
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var h = hash(i * 3.7 + spec.seed), a = t * (0.35 + h * 0.2) + i * 2.1, R0 = 8 + h * 16;
          var p = [spec.p[0] + Math.cos(a) * R0 + Math.sin(t * 1.3 + i) * 2, spec.p[1] + 6 + Math.sin(t * 0.9 + i * 1.7) * 2.6 + h * 5, spec.p[2] + Math.sin(a * 1.3) * R0];
          if (pen.away(p) > 130) continue;
          var f = Rigs.frame(p, -a + Math.sin(t + i), 1), flap = Math.sin(t * 11 + i * 2) * 1.05, c = ['#ff5aa8', '#ffd23a', '#3fb8d8', '#8a6aff', '#ff8a2a'][i % 5];
          pen.part(f, 'box', [0, 0, 0], [0.24, 0.24, 1.3], INKY);
          for (var s = -1; s <= 1; s += 2) {
            var w = child(f, [s * 0.1, 0, 0], 0, 0, s * flap);
            pen.part(w, 'box', [s * 0.85, 0, 0.35], [1.6, 0.06, 1.3], c, { dec: 'popup_quilt_spots', dw: 1 }); pen.part(w, 'box', [s * 0.65, -0.03, -0.6], [1.2, 0.06, 0.9], EDGE);
          }
        }
      };
      return me;
    });

    /* Silverfish: every old book has them.  They go along the foot of the
       wall in a hurry and stop dead for no reason. */
    Rigs.register('popup_silverfish', function (spec, ctx) {
      var path = spec.run_path, me = { radius: 60, at: spec.p, blocks: true }, n = spec.n || 4;
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var h = hash(i * 2.9 + spec.seed), s = t * (0.06 + h * 0.03) + h * 9, step = Math.floor(s * 6), k = smooth((s * 6 - step) * 2.2);
          var u = frac((step + k) / 6 / 1.7), back = Math.floor((step + k) / 6 / 1.7) % 2, q = along(path, back ? 1 - u : u);
          if (pen.away(q.p) > 90) continue;
          var moving = k < 1, f = child(Rigs.frame(q.p, q.yaw + (back ? PI : 0), 1), [(i - n / 2) * 0.5, 0.35, 0], 0, 0, 0);
          for (var j = 0; j < 5; j++) {
            pen.part(f, 'box', [Math.sin(t * (moving ? 16 : 1.4) - j * 0.9) * 0.12 * j, 0, 0.9 - j * 0.62], [0.95 - j * 0.15, 0.5 - j * 0.06, 0.66], j % 2 ? '#dfe6ee' : '#aeb9c6', { m: 'metal' });
          }
          for (j = -1; j <= 1; j++) {
            pen.part(f, 'box', [j * 0.3, 0, -2.6], [0.1, 0.1, 1.5], '#dfe6ee', { ry: j * 0.35 });
            if (j) { pen.part(f, 'box', [j * 0.4, 0.1, 1.9], [0.1, 0.1, 1.6], '#dfe6ee', { ry: j * 0.35 + Math.sin(t * 5 + i) * 0.1 }); pen.part(f, 'box', [j * 0.3, 0.2, 1.16], [0.16, 0.16, 0.16], INKY); }
          }
        }
      };
      return me;
    });

    /* Fish folded out of blotting paper, jumping for it. */
    Rigs.register('popup_fish', function (spec, ctx) {
      var path = spec.run_path, me = { radius: 150, at: spec.p, blocks: true };
      me.draw = function (pen, t) {
        for (var i = 0; i < 5; i++) {
          var P0 = 5.5 + i * 1.3, n = Math.floor(t / P0 + i * 0.37), k = frac(t / P0 + i * 0.37) * P0 / 1.25;
          if (k > 1) continue;
          var q = along(path, hash(n * 3.3 + i * 7.1)), dir = hash(n * 5.1 + i) * TAU, far = (k - 0.5) * 7;
          var p = [q.p[0] + Math.sin(dir) * far, q.p[1] - 0.6 + Math.sin(k * PI) * 5.4, q.p[2] + Math.cos(dir) * far];
          if (pen.away(p) > 220) continue;
          var f = child(Rigs.frame(p, dir, 1), [0, 0, 0], (k - 0.5) * 2.4, 0, 0), c = ['#ffb3c4', '#a8d8a0', '#fff2a8', '#fffaf0', '#c8a0ff'][i];
          pen.part(f, 'box', [0, 0, 0.3], [0.5, 1.7, 2.6], c, { dec: 'popup_card', dw: 1 }); pen.part(f, 'box', [0, 0, 1.9], [0.5, 1.1, 0.9], c);
          var tail = child(f, [0, 0, -1.1], 0, Math.sin(t * 20) * 0.5, 0);
          pen.part(tail, 'box', [0, 0.5, -0.7], [0.2, 1.1, 1.2], c, { rx: 0.5 }); pen.part(tail, 'box', [0, -0.5, -0.7], [0.2, 1.1, 1.2], c, { rx: -0.5 });
          pen.part(f, 'box', [0.28, 0.3, 1.6], [0.06, 0.34, 0.34], '#1a1a22'); pen.part(f, 'box', [-0.28, 0.3, 1.6], [0.06, 0.34, 0.34], '#1a1a22');
          if (k > 0.86 || k < 0.14) for (var d = 0; d < 4; d++) pen.part(Rigs.frame([p[0] + Math.sin(d * 1.6) * 1.2, q.p[1] + 0.5 + (d % 2) * 0.5, p[2] + Math.cos(d * 1.6) * 1.2], d, 1), 'box', [0, 0, 0], [0.3, 0.5, 0.3], INK[spec.team]);
        }
      };
      return me;
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    Intro.register('br_popup', {
      tagline: 'Too hot to hoot.',
      accent: '#f2bc3a',
      cues: [[0.3, 'br_popup_page', 0.8], [2.0, 'br_popup_spring', 0.8], [2.6, 'br_popup_tap', 0.6]],
      tagY: 820, tagAt: 3.6,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var K = Intro.kit, open = K.outCubic(K.seg(t, 0.3, 1.9)), up = K.outBack(K.seg(t, 2.0, 2.7), 1.4);
        ctx.fillStyle = '#38205f'; ctx.fillRect(0, 0, K.VW, K.VH);
        K.additive(ctx, function () { K.dot(ctx, '#ffb070', 800, 40, 900, 0.5); });
        ctx.fillStyle = '#8c1f22'; ctx.fillRect(800 - 660 * open, 210, 660 * open + 660, 530);
        ctx.fillStyle = '#fbdca6'; ctx.fillRect(800 - 640 * open, 226, 640 * open, 498);
        ctx.fillStyle = '#d2e7f6'; ctx.fillRect(800, 226, 640, 498);
        if (up <= 0) return;
        ctx.save(); ctx.translate(800, 560); ctx.scale(1, up);
        ctx.fillStyle = '#fff4dc'; ctx.fillRect(-150, -150, 300, 150); ctx.fillRect(-190, -210, 70, 210); ctx.fillRect(120, -210, 70, 210); ctx.fillRect(-45, -270, 90, 270);
        ctx.fillStyle = '#6a3fb0';
        [[-155, -210, 50], [155, -210, 50], [0, -270, 62]].forEach(function (r) {
          ctx.beginPath(); ctx.moveTo(r[0] - r[2], r[1]); ctx.lineTo(r[0], r[1] - r[2] * 2); ctx.lineTo(r[0] + r[2], r[1]); ctx.fill();
        });
        ctx.restore();
      },
      title: function (ctx, t, d, run) {
        var K = Intro.kit, k = K.seg(t, 3.0, 3.5);
        if (k <= 0) return;
        ctx.globalAlpha = k;
        ctx.fillStyle = '#33262a'; ctx.font = 'bold 84px Georgia, serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText((run.info.name || 'The Pop-Up Kingdom').toLowerCase(), 800, 650);
        ctx.globalAlpha = 1;
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('br_popup', {
      camera: [[0, 40, 70], [0, 8, 0], 46],
      sky: { top: '#dc9cc2', horizon: '#38205f', sun: [0.1, 0.78, 0.56], clouds: 0, tint: '#ffd49a' },
      build: function (parts, k) {
        k.box([-34, -1, 0], [68, 2, 70], '#fbdca6', { st: 1 });
        k.box([34, -1, 0], [68, 2, 70], '#d2e7f6', { st: 1 });
        k.box([0, 8, -8], [26, 16, 16], '#fff4dc');
        [[-13, 0], [13, 0]].forEach(function (p) {
          k.box([p[0], 11, p[1]], [7, 22, 7], '#fff4dc');
          k.shape('cone', [p[0], 27, p[1]], [10, 11, 10], '#6a3fb0');
        });
        k.shape('cone', [0, 26, -8], [16, 18, 16], '#6a3fb0');
      }
    });
  }
})(window);
