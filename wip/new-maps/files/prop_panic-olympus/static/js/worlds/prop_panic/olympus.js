/* The Olympus Storeroom (Prop Panic) -- where the gods keep the stuff: its
   own shapes and painted stonework, its moving scenery, Medusa and her gaze
   (the twist's client half), its arrival scene and its world-page picture.
   app/game/maps/events/prop_panic/olympus.py builds the place and
   app/game/worlds/area_rules/prop_panic/olympus.py has the rules.

   Shapes (Geometry.register, drawn like any other part)
     ol_shaft ol_base ol_doric ol_ionic   a fluted column, piece by piece
     ol_arch ol_archring ol_gable         an arch's spandrel, its ring, a gable
     ol_rail ol_curtain ol_garland        a balustrade, a hanging, a festoon
     ol_scallop ol_wavelet                Aphrodite's shell, a curl of foam
     ol_amphora ol_ears ol_pithos ol_krater ol_hydria ol_kylix   the pots
     ol_lyre ol_harp ol_plenty ol_wheel ol_crest ol_horn ol_antler ol_conch   things on the shelves
     ol_acro                              the palm leaf on a temple's corners
     ol_puff1..3 ol_crown ol_cypress      a cloud, an olive's crown, a cypress
     ol_goddess ol_hero ol_caryatid ol_seated ol_bust ol_foot    the statues
     ol_g_A ... ol_g_Z ol_g_and           the raised letters

   Rigs (all drawn, none solid)
     olympus_atlas       kneeling beyond the north bank with the sky turning on his back
     olympus_sisyphus    up the west hill with his boulder; down again; after it
     olympus_icarus      somebody falls past now and then, feathers after them
     olympus_chariot     Helios, low across the south, once in a minute and a half
     olympus_storm       the cloud over the Bolt Rack, and where it strikes
     olympus_drift       small clouds on their way across
     olympus_fountain    nectar (and, on the terrace, wine) in arcs
     olympus_stowaway    three knocks in the Trojan horse, and a helmet out of its back
     olympus_sword       over the manager's chair, on a hair
     olympus_narcissus   by the pool, not to be disturbed
     olympus_strings     lyres and harps that play themselves
     olympus_loom        the Fates at work
     olympus_sheep _zzz  over the fence at Hypnos's; what it does to people
     olympus_owls        on Athena's scroll cases, and one on its way between them
     olympus_crane       a god let down on a cloud; olympus_players below
     olympus_belt _sandals _caduceus    Hermes': parcels, sandals trying themselves out, the sign
     olympus_serving     NOW SERVING, and the souls in the queue; olympus_charon on the Styx
     olympus_cerberus    at home; olympus_minotaur, in the armchair with the paper
     olympus_forge       the smith, the bellows, the giant's arm on its chain, the lava
     olympus_sail _sea   the Argo's sail; dolphins over the crest, spray off the lip
     olympus_pandora     what is still coming out of the crate
     olympus_peacock _foals _press _springs    the gardens, the paddock, the vat, the hot springs
     olympus_air         what hangs in the air, by where you are */
(function (global) {
  'use strict';
  var NAME = 'The Olympus Storeroom', ACCENT = '#f2b92a';
  var TAU = Math.PI * 2;
  var GOLD = '#f2b92a', MARBLE = '#fcf8ee', AEGEAN = '#1c72d2', TERRA = '#de6b3a', GAZE = '#5dff6a';

  // =============================================================== shapes
  (function () {
    var S = global.Shapes, G = global.Geometry;
    if (!S || !S.finish || !G || !G.register) return;

    function fresh() { return { p: [], n: [], u: [], i: [] }; }
    function add(name, b) { G.register(name, S.finish(b).mesh); }
    function rotated(v, r) {
      // R = Ry Rx Rz, the renderer's own order
      var c = Math.cos(r[2]), s = Math.sin(r[2]), x = v[0] * c - v[1] * s, y = v[0] * s + v[1] * c, z = v[2], q;
      c = Math.cos(r[0]); s = Math.sin(r[0]); q = y * c - z * s; z = y * s + z * c; y = q;
      c = Math.cos(r[1]); s = Math.sin(r[1]);
      return [x * c + z * s, y, -x * s + z * c];
    }
    /* Another shape added to ``into``: moved to ``at``, ``size`` times its
       own size, turned.  Takes what Shapes makes or a finished mesh. */
    function put(into, b, at, size, turn) {
      var p = b.p || b.positions, n = b.n || b.normals, u = b.u || b.uvs, idx = b.i || b.indices;
      var s = typeof size === 'number' ? [size, size, size] : (size || [1, 1, 1]), base = into.p.length / 3, k;
      for (k = 0; k < p.length; k += 3) {
        var v = [p[k] * s[0], p[k + 1] * s[1], p[k + 2] * s[2]], m = [n[k] / s[0], n[k + 1] / s[1], n[k + 2] / s[2]];
        if (turn) { v = rotated(v, turn); m = rotated(m, turn); }
        var l = Math.hypot(m[0], m[1], m[2]) || 1;
        into.p.push(v[0] + at[0], v[1] + at[1], v[2] + at[2]);
        into.n.push(m[0] / l, m[1] / l, m[2] / l);
      }
      for (k = 0; k < u.length; k++) into.u.push(u[k]);
      for (k = 0; k < idx.length; k++) into.i.push(idx[k] + base);
      return into;
    }
    var BOX = G.box(), ROUND = G.roundedBox(0.16, 1), SOFT = G.roundedBox(0.3, 2), BALL = G.sphere(7, 10), CYL = G.cylinder(10);
    function rnd(seed) { var x = Math.sin(seed * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }

    /* A shaft with hollow flutes and sharp edges between them, a shade
       fatter below the middle than above it. */
    (function () {
      var flutes = 14, per = 4, N = flutes * per, b = fresh();
      var rows = [[0, 1], [0.3, 0.985], [0.62, 0.92], [1, 0.82]];
      function flute(th) { return 1 - 0.075 * Math.abs(Math.sin(th * flutes / 2)); }
      rows.forEach(function (row, r) {
        for (var s = 0; s <= N; s++) {
          var th = s / N * TAU, f = flute(th), h = 0.012, slope = (flute(th + h) - flute(th - h)) / (2 * h) / f;
          var c = Math.cos(th), q = Math.sin(th), x = c + q * slope, z = q - c * slope, l = Math.hypot(x, z);
          b.p.push(c * f * row[1] * 0.5, row[0], q * f * row[1] * 0.5);
          b.n.push(x / l, 0.02, z / l);
          b.u.push(s / N * 4, row[0]);
          if (r && s) {
            var a = (r - 1) * (N + 1) + s - 1, d = r * (N + 1) + s - 1;
            b.i.push(a, a + 1, d + 1, a, d + 1, d);
          }
        }
      });
      add('ol_shaft', b);
    })();
    add('ol_base', S.lathe([[0.46, 0, 1], [0.5, 0.1], [0.5, 0.3], [0.45, 0.42, 1], [0.41, 0.48], [0.41, 0.6], [0.45, 0.68, 1],
                            [0.47, 0.76], [0.46, 0.9], [0.42, 1, 1]], { segs: 20 }));
    add('ol_doric', S.lathe([[0.38, 0, 1], [0.4, 0.12, 1], [0.38, 0.16, 1], [0.41, 0.24], [0.47, 0.62], [0.5, 0.9], [0.49, 1, 1]], { segs: 22 }));
    // the Ionic capital: two scrolls rolled up either side of a cushion
    (function () {
      var b = fresh(), spiral = S.tube(function (t) {
        var a = t * TAU * 2.1, r = 0.19 * (1 - t * 0.86);
        return [Math.cos(a) * r, Math.sin(a) * r, 0];
      }, function (t) { return 0.032 * (1 - t * 0.5); }, 26, 4);
      put(b, S.lathe([[0.34, 0, 1], [0.38, 0.2], [0.36, 0.34, 1]], { segs: 16 }), [0, 0, 0], 1);
      [-1, 1].forEach(function (s) {
        put(b, CYL, [s * 0.36, 0.42, 0], [0.4, 0.9, 0.4], [Math.PI / 2, 0, 0]);
        [-1, 1].forEach(function (f) { put(b, spiral, [s * 0.36, 0.42, f * 0.46], [s, 1, 1]); });
      });
      put(b, BOX, [0, 0.52, 0], [0.74, 0.18, 0.88]);
      put(b, ROUND, [0, 0.7, 0], [1.08, 0.14, 1.04]);
      add('ol_ionic', b);
    })();

    // -------------------------------------------------- arches and gables
    function arc(r, from, to, n, cx, cy) {
      var out = [];
      for (var k = 0; k <= n; k++) { var a = from + (to - from) * k / n; out.push([(cx || 0) + Math.cos(a) * r, (cy || 0) + Math.sin(a) * r]); }
      return out;
    }
    add('ol_arch', S.extrude(arc(0.5, Math.PI, 0, 18).concat([[0.5, 0.58], [-0.5, 0.58]]), { depth: 1, bevel: 0 }));
    add('ol_archring', S.extrude(arc(0.6, 0, Math.PI, 18).concat(arc(0.495, Math.PI, 0, 18)), { depth: 1, bevel: 0.02 }));
    add('ol_gable', S.extrude([[-0.5, 0], [0.5, 0], [0, 1]], { depth: 1, bevel: 0.002, smooth: 0.1 }));

    // lengths of balustrade, three high: one part to draw, whatever its length
    [[4, 'ol_rail'], [8, 'ol_rail8'], [12, 'ol_rail12']].forEach(function (one) {
      var b = fresh(), long = one[0], post = S.lathe([[0.13, 0, 1], [0.13, 0.2, 1], [0.09, 0.26], [0.23, 0.8], [0.2, 1.1], [0.09, 1.55], [0.09, 1.7], [0.14, 1.82, 1],
                                                     [0.14, 2.04, 1]], { segs: 7 });
      put(b, BOX, [0, 0.2, 0], [long, 0.4, 0.78]);
      put(b, ROUND, [0, 2.72, 0], [long, 0.56, 0.96]);
      for (var k = 0; k < long; k++) put(b, post, [0.5 - long / 2 + k, 0.4, 0], [1.25, 1, 1.25]);
      add(one[1], b);
    });
    add('ol_curtain', S.sheet(function (u, v) {
      return [u - 0.5, v - 0.5, Math.sin(u * TAU * 5) * 0.06 * (1.3 - v * 0.5) + Math.sin(u * TAU * 2 + 1) * 0.03];
    }, 40, 3, 0.02));
    // a garland hung from two nails, fat in the middle
    (function () {
      var b = fresh();
      for (var k = 0; k <= 12; k++) {
        var t = k / 12, fat = 0.05 + 0.055 * Math.sin(t * Math.PI);
        put(b, k % 2 ? SOFT : BALL, [t - 0.5, -0.24 * Math.sin(t * Math.PI), 0], [0.12, fat * 2.4, fat * 2.4], [k * 1.3, k * 0.7, k]);
      }
      add('ol_garland', b);
    })();

    // ------------------------------------------------------- shell and foam
    add('ol_scallop', S.sheet(function (u, v) {
      var a = (u - 0.5) * 2.75, ribs = Math.cos(u * TAU * 11);
      var r = (0.07 + 0.93 * v) * (1 + 0.035 * ribs * v) * (1 - 0.1 * Math.pow(Math.abs(u - 0.5) * 2, 3));
      return [Math.sin(a) * r, Math.cos(a) * r, 0.3 * v * v + 0.035 * ribs * v];
    }, 132, 9, 0.035));
    add('ol_wavelet', S.extrude(S.spline([[-0.5, 0], [-0.1, 0.1], [0.16, 0.42], [0.06, 0.62], [-0.16, 0.6], [-0.2, 0.48], [-0.32, 0.6],
                                          [-0.16, 0.86], [0.2, 0.86], [0.44, 0.56], [0.5, 0]], 5), { depth: 0.5, bevel: 0.06, smooth: 1 }));

    // ------------------------------------------------------------- the pots
    var POTS = {
      ol_amphora: [[0.13, 0, 1], [0.17, 0.02], [0.17, 0.05, 1], [0.1, 0.08], [0.24, 0.2], [0.44, 0.45], [0.5, 0.6], [0.44, 0.72], [0.24, 0.8, 1],
                   [0.17, 0.84], [0.17, 0.95], [0.25, 0.97, 1], [0.25, 1, 1], [0.17, 1, 1], [0.15, 0.9]],
      ol_pithos: [[0.2, 0, 1], [0.22, 0.02], [0.44, 0.3], [0.5, 0.55], [0.46, 0.76], [0.34, 0.88, 1], [0.32, 0.92], [0.4, 0.95, 1], [0.4, 1, 1],
                  [0.3, 1, 1], [0.27, 0.85]],
      ol_krater: [[0.22, 0, 1], [0.24, 0.06, 1], [0.12, 0.12], [0.14, 0.2], [0.34, 0.34], [0.4, 0.52], [0.38, 0.74], [0.42, 0.9], [0.5, 0.97, 1],
                  [0.5, 1, 1], [0.42, 1, 1], [0.34, 0.8]],
      ol_hydria: [[0.18, 0, 1], [0.2, 0.04, 1], [0.12, 0.08], [0.36, 0.34], [0.5, 0.58], [0.42, 0.7], [0.18, 0.78], [0.15, 0.9], [0.24, 0.98, 1],
                  [0.24, 1, 1], [0.14, 1, 1], [0.12, 0.85]],
      ol_kylix: [[0.24, 0, 1], [0.24, 0.08, 1], [0.06, 0.16], [0.06, 0.45], [0.2, 0.56], [0.42, 0.74], [0.5, 0.95, 1], [0.48, 1, 1], [0.38, 0.78], [0, 0.62]]
    };
    Object.keys(POTS).forEach(function (name) { add(name, S.lathe(POTS[name], { segs: 22, capTop: false })); });
    // a pair of handles, ear to ear
    (function () {
      var b = fresh(), ear = S.tube(function (t) {
        var a = -0.5 + t * 3.5;
        return [0.34 + Math.sin(a) * 0.16, 0.5 - Math.cos(a) * 0.5 * (1 - 0.2 * t), 0];
      }, function () { return 0.045; }, 12, 5);
      put(b, ear, [0, 0, 0], 1);
      put(b, ear, [0, 0, 0], 1, [0, Math.PI, 0]);
      add('ol_ears', b);
    })();

    // -------------------------------------------------- odds and ends
    (function () {
      var b = fresh(), arm = S.tube(function (t) {
        return [0.16 + 0.3 * Math.sin(t * Math.PI * 0.86) + t * 0.1, 0.24 + t * 0.7, Math.sin(t * Math.PI) * 0.05];
      }, function (t) { return 0.055 - t * 0.02; }, 14, 6);
      put(b, arm, [0, 0, 0], 1);
      put(b, arm, [0, 0, 0], [-1, 1, 1]);
      put(b, SOFT, [0, 0.2, 0], [0.62, 0.42, 0.26]);
      put(b, CYL, [0, 0.86, 0], [0.07, 0.9, 0.07], [0, 0, Math.PI / 2]);
      put(b, BOX, [0, 0.27, 0.14], [0.3, 0.05, 0.06]);
      add('ol_lyre', b);
    })();
    // a helmet's horsehair brush, front to back over the crown
    (function () {
      var b = fresh();
      for (var k = 0; k <= 12; k++) {
        var a = -0.5 + k / 12 * 3.4;
        put(b, BOX, [0, Math.sin(a) * 0.42, Math.cos(a) * 0.42], [0.13, 0.17, 0.3], [-a, 0, 0]);
      }
      add('ol_crest', b);
    })();
    add('ol_horn', S.tube(function (t) {
      var a = t * 2.3;
      return [0.5 - Math.cos(a) * 0.5, Math.sin(a) * 0.62 + t * 0.25, 0];
    }, function (t) { return 0.16 * (1 - t) + 0.004; }, 16, 8));
    (function () {
      var b = fresh();
      function tine(from, to, w) {
        put(b, S.tube(function (t) {
          return [from[0] + (to[0] - from[0]) * t, from[1] + (to[1] - from[1]) * t + Math.sin(t * Math.PI) * 0.03, from[2] + (to[2] - from[2]) * t];
        }, function (t) { return w * (1 - t * 0.75); }, 5, 5), [0, 0, 0], 1);
      }
      [-1, 1].forEach(function (s) {
        tine([s * 0.05, 0, 0], [s * 0.36, 0.42, -0.06], 0.045);
        tine([s * 0.34, 0.38, -0.05], [s * 0.42, 0.98, 0.02], 0.038);
        tine([s * 0.2, 0.2, -0.02], [s * 0.16, 0.5, 0.16], 0.03);
        tine([s * 0.36, 0.42, -0.06], [s * 0.6, 0.72, 0.06], 0.03);
        tine([s * 0.38, 0.66, -0.02], [s * 0.2, 0.92, 0.1], 0.026);
      });
      add('ol_antler', b);
    })();

    // the horn of plenty, lying on its side with its mouth to the front
    add('ol_plenty', S.tube(function (t) {
      return [Math.sin(t * 2.4) * 0.34, 0.12 + (1 - t) * 0.62 * Math.pow(1 - t, 0.6) + t * 0.2, -0.6 + t * 1.15];
    }, function (t) { return 0.05 + 0.36 * Math.pow(t, 1.3); }, 18, 14));
    // a wheel on its axle: rim, hub and eight spokes
    (function () {
      var b = fresh(), tyre = S.tube(function (t) { return [Math.cos(t * TAU) * 0.45, Math.sin(t * TAU) * 0.45, 0]; }, function () { return 0.055; }, 28, 6);
      put(b, tyre, [0, 0, 0], 1);
      put(b, CYL, [0, 0, 0], [0.24, 0.3, 0.24], [Math.PI / 2, 0, 0]);
      for (var k = 0; k < 4; k++) put(b, BOX, [0, 0, 0], [0.86, 0.06, 0.06], [0, 0, k * Math.PI / 4]);
      add('ol_wheel', b);
    })();
    // a harp's frame: the box, the neck's double curve, the pillar
    (function () {
      var b = fresh();
      put(b, S.tube(function (t) { return [-0.42 + t * 0.12, 0.04 + t * 0.92, 0]; }, function () { return 0.05; }, 4, 8), [0, 0, 0], 1);
      put(b, S.tube(function (t) { return [-0.3 + t * 0.78, 0.94 - 0.16 * Math.sin(t * Math.PI * 1.5) - t * 0.1, 0]; }, function (t) { return 0.05 - t * 0.012; }, 12, 6), [0, 0, 0], 1);
      put(b, S.tube(function (t) { return [0.48 - t * 0.86, 0.84 - t * 0.78, 0]; }, function (t) { return 0.05 + t * 0.06; }, 6, 8), [0, 0, 0], 1);
      put(b, SOFT, [-0.36, 0.05, 0], [0.36, 0.1, 0.3]);
      add('ol_harp', b);
    })();
    // the palm leaf that stands on a temple's corners
    (function () {
      var b = fresh();
      for (var k = -3; k <= 3; k++) {
        var a = k * 0.42, l = 0.42 - Math.abs(k) * 0.035;
        put(b, SOFT, [-Math.sin(-a) * l, 0.2 + Math.cos(a) * l, 0], [0.13, l * 1.7, 0.12], [0, 0, -a]);
      }
      put(b, ROUND, [0, 0.09, 0], [0.86, 0.18, 0.24]);
      add('ol_acro', b);
    })();
    // a sea snail's shell, on its side: a stepped spire and a wide lip
    (function () {
      var b = fresh(), spire = S.lathe([[0.12, 0], [0.4, 0.1], [0.5, 0.26], [0.44, 0.4], [0.37, 0.42, 1], [0.4, 0.48], [0.33, 0.58], [0.27, 0.6, 1], [0.29, 0.65], [0.23, 0.74], [0.17, 0.76, 1],
                                       [0.19, 0.8], [0.13, 0.88], [0.08, 0.9, 1], [0, 1.06]], { segs: 20 });
      put(b, spire, [-0.24, 0.36, 0], [0.8, 1.15, 0.8], [0, 0, -1.22]);
      put(b, S.lathe([[0.3, 0, 1], [0.34, 0.2], [0.5, 0.42], [0.44, 0.44, 1], [0.24, 0.22], [0, 0.16]], { segs: 18, capTop: false }), [-0.24, 0.3, 0.12], [0.86, 0.9, 0.7], [1.15, 0, 0.3]);
      add('ol_conch', b);
    })();

    // ----------------------------------------------------- cloud and leaf
    [1, 2, 3].forEach(function (which) {
      var b = fresh(), n = 6 + which;
      for (var k = 0; k < n; k++) {
        var u = n > 1 ? k / (n - 1) : 0.5, big = 0.2 + 0.26 * Math.sin(u * Math.PI) + 0.07 * rnd(k * 3.1 + which * 7);
        put(b, BALL, [u - 0.5, big * 0.62 + 0.04 * rnd(k + which), (rnd(k * 5.7 + which) - 0.5) * 0.34], [big * 1.15, big * 1.3, big * 1.2]);
      }
      put(b, SOFT, [0, 0.09, 0], [0.86, 0.18, 0.46]);
      add('ol_puff' + which, b);
    });
    (function () {
      var b = fresh(), at = [[0, 0.52, 0, 0.7], [-0.32, 0.34, 0.06, 0.5], [0.33, 0.38, -0.08, 0.52], [0.06, 0.34, 0.34, 0.48],
                             [-0.08, 0.36, -0.34, 0.5], [0.12, 0.82, 0.05, 0.44], [-0.2, 0.7, -0.1, 0.42]];
      at.forEach(function (q, k) { put(b, SOFT, [q[0], q[1], q[2]], [q[3], q[3] * 0.72, q[3]], [0.1 * k, k * 0.9, 0.08 * k]); });
      add('ol_crown', b);
    })();
    add('ol_cypress', S.lathe([[0.1, 0, 1], [0.34, 0.05], [0.48, 0.2], [0.5, 0.36], [0.42, 0.6], [0.25, 0.83], [0.08, 0.96], [0, 1]],
                              { segs: 28, ribs: 7, ribDepth: 0.16 }));

    // ---------------------------------------------------------- statues
    /* Marble people, in the build everybody here has (a mannequin's: a head,
       a trunk, blocky arms), in a robe that falls to the feet: feet at 0,
       facing +z, about five and a half tall. */
    var HEAD = G.roundedBox([0.2, 0.21, 0.2], 2);
    function robe(b, wide, high, lean) {
      put(b, ROUND, [0, high / 2, 0], [wide, high, wide * 0.72]);
      for (var k = -2; k <= 2; k++) {                       // the folds
        put(b, ROUND, [k * wide * 0.2, high * 0.46, wide * 0.36], [wide * 0.11, high * 0.9, 0.2], [0, 0, (lean || 0) * (1 - Math.abs(k) * 0.2)]);
      }
    }
    function bodice(b, y) {
      put(b, ROUND, [0, y, 0], [1.9, 1.5, 1.06]);
      put(b, ROUND, [0, y - 0.72, 0], [1.98, 0.22, 1.14]);
      put(b, ROUND, [0.1, y + 0.1, 0.52], [0.42, 1.5, 0.16], [0, 0, 0.62]);
    }
    function head(b, y, turn, hair) {
      put(b, CYL, [0, y - 0.72, 0], [0.62, 0.5, 0.6]);
      put(b, HEAD, [0, y, 0], [1.3, 1.24, 1.26], [0, turn, 0]);
      if (hair) {
        put(b, SOFT, [-Math.sin(turn) * 0.24, y + 0.3, -Math.cos(turn) * 0.24], [1.5, 0.96, 1.36], [0, turn, 0]);
        put(b, SOFT, [-Math.sin(turn) * 0.92, y + 0.24, -Math.cos(turn) * 0.92], [0.66, 0.62, 0.6]);
      }
      put(b, ROUND, [0, y + 0.3, 0], [1.46, 0.15, 1.42], [0.12, turn, 0]);
    }
    function limb(b, at, len, w, turn) {                    // hung from ``at``
      var v = rotated([0, -len / 2, 0], turn);
      put(b, ROUND, [at[0] + v[0], at[1] + v[1], at[2] + v[2]], [w, len, w * 1.08], turn);
      return [at[0] + v[0] * 2, at[1] + v[1] * 2, at[2] + v[2] * 2];
    }
    (function () {                                          // an arm up with a bowl
      var b = fresh();
      put(b, ROUND, [0, 0.12, 0], [2.3, 0.24, 1.9]);
      robe(b, 1.9, 2.7, 0.06);
      bodice(b, 3.2);
      head(b, 4.72, 0.35, true);
      limb(b, [-1.3, 3.86, 0], 1.95, 0.72, [0.12, 0, -0.16]);
      var hand = limb(b, [1.26, 3.9, 0], 1.95, 0.72, [0.3, 0, 2.7]);
      put(b, S.lathe(POTS.ol_kylix, { segs: 14, capTop: false }), [hand[0], hand[1] - 0.1, hand[2]], [1.5, 0.8, 1.5]);
      add('ol_goddess', b);
    })();
    (function () {                                          // bare legs, a cloak, a spear and a shield
      var b = fresh();
      put(b, ROUND, [0, 0.12, 0], [2.4, 0.24, 2.0]);
      put(b, ROUND, [-0.5, 1.1, 0.1], [0.86, 2.0, 0.9]);
      put(b, ROUND, [0.52, 1.1, -0.14], [0.86, 2.0, 0.9], [0.16, 0, 0.05]);
      put(b, ROUND, [0, 2.24, 0], [2.0, 0.9, 1.14]);
      for (var k = -2; k <= 2; k++) put(b, ROUND, [k * 0.4, 1.96, 0.5], [0.3, 0.9, 0.14]);
      bodice(b, 3.2);
      put(b, ROUND, [0, 2.3, -0.66], [2.3, 3.6, 0.22], [0.1, 0, 0]);
      head(b, 4.72, -0.4, false);
      put(b, SOFT, [0, 5.1, 0], [1.44, 0.7, 1.4]);
      limb(b, [-1.3, 3.9, 0], 1.95, 0.76, [-1.15, 0, -0.3]);
      put(b, CYL, [-1.72, 3.1, 1.72], [0.14, 6.2, 0.14]);
      limb(b, [1.3, 3.9, 0], 1.7, 0.76, [-0.5, 0, 0.3]);
      put(b, G.cylinder(18), [1.9, 2.3, 0.9], [2.5, 0.22, 2.5], [Math.PI / 2, 0.5, 0]);
      add('ol_hero', b);
    })();
    (function () {                                          // holds a roof up on their head
      var b = fresh();
      put(b, ROUND, [0, 0.16, 0], [2.2, 0.32, 2.0]);
      robe(b, 1.8, 2.9, 0);
      bodice(b, 3.3);
      head(b, 4.8, 0, true);
      limb(b, [-1.26, 3.96, 0], 2.0, 0.66, [0.05, 0, -0.06]);
      limb(b, [1.26, 3.96, 0], 2.0, 0.66, [0.05, 0, 0.06]);
      put(b, S.lathe([[0.4, 0, 1], [0.56, 0.3], [0.72, 0.62, 1]], { segs: 14 }), [0, 5.3, 0], 1);
      put(b, BOX, [0, 6.06, 0], [1.7, 0.28, 1.6]);
      add('ol_caryatid', b);
    })();
    (function () {                                          // sat, chin on a hand
      var b = fresh();
      put(b, ROUND, [0, 0.8, -0.3], [2.4, 1.6, 2.2]);
      put(b, ROUND, [-0.5, 1.86, 0.55], [0.9, 0.92, 2.1]);
      put(b, ROUND, [0.5, 1.86, 0.55], [0.9, 0.92, 2.1]);
      put(b, ROUND, [-0.5, 0.9, 1.4], [0.84, 1.9, 0.84]);
      put(b, ROUND, [0.5, 0.9, 1.4], [0.84, 1.9, 0.84]);
      put(b, ROUND, [0, 3.0, 0.06], [1.9, 1.9, 1.06], [0.28, 0, 0]);
      put(b, HEAD, [0, 4.42, 0.62], [1.3, 1.24, 1.26], [0.34, 0.2, 0]);
      put(b, ROUND, [0.9, 2.7, 1.0], [0.68, 1.5, 0.7], [-0.7, 0, -0.1]);
      put(b, ROUND, [0.62, 3.0, 1.4], [0.6, 1.5, 0.6], [0.4, 0, 0.35]);
      put(b, ROUND, [-1.1, 2.8, 0.8], [0.68, 1.9, 0.7], [-0.75, 0, 0.12]);
      add('ol_seated', b);
    })();
    (function () {
      var b = fresh();
      put(b, S.lathe([[0.5, 0, 1], [0.5, 0.1, 1], [0.34, 0.18], [0.3, 0.4], [0.42, 0.52, 1]], { segs: 14 }), [0, 0, 0], [1.5, 1, 1.3]);
      put(b, ROUND, [0, 0.98, 0], [1.6, 0.96, 0.98]);
      put(b, ROUND, [0.1, 1.0, 0.46], [0.34, 1.1, 0.16], [0, 0, 0.7]);
      head(b, 2.18, 0.2, true);
      add('ol_bust', b);
    })();
    (function () {                                          // a colossus's foot in its sandal
      var b = fresh();
      put(b, ROUND, [0, 0.12, 0], [1.3, 0.24, 2.9]);
      put(b, SOFT, [0, 0.62, 0.2], [1.16, 0.86, 2.3]);
      put(b, SOFT, [0, 0.9, -0.66], [1.1, 1.5, 1.2]);
      put(b, G.cylinder(14), [0, 1.8, -0.76], [1.0, 1.3, 1.0]);
      for (var k = 0; k < 5; k++) put(b, SOFT, [-0.46 + k * 0.23, 0.42 - k * 0.02, 1.36 - k * k * 0.03], [k ? 0.24 : 0.34, 0.36, 0.5]);
      put(b, ROUND, [0, 0.9, 0.5], [1.24, 0.2, 0.3], [-0.5, 0, 0]);
      put(b, ROUND, [0, 1.16, -0.1], [1.2, 0.2, 0.3], [-0.5, 0, 0]);
      add('ol_foot', b);
    })();
  })();

  // ============================================================== letters
  /* The place's capitals, cut from straight strokes the way a mason would:
     each is a shape (ol_g_A ...), so a name over a door is raised, sharp from
     any distance, and costs no room in the decal atlas.  On a grid fourteen
     high; the numbers are the middle of a stroke 2.2 wide.  How wide each one
     comes out is in GLYPHS in olympus.py. */
  (function () {
    var S = global.Shapes, G = global.Geometry;
    if (!S || !S.finish || !G || !G.register) return;
    var T = 12.9, B = 1.1, L = 1.1, H = 1.1, box = G.box();
    var O = [[3.6, T], [7, T], [9.5, 10.2], [9.5, 3.8], [7, B], [3.6, B], [L, 3.8], [L, 10.2], [3.6, T]];
    var FONT = {
      A: [[[L, B], [5.5, T], [9.9, B]], [[2.8, 4.6], [8.2, 4.6]]],
      B: [[[L, B], [L, T], [6, T], [7.8, 11.4], [7.8, 8.8], [6.2, 7.2], [L, 7.2]], [[6.2, 7.2], [8.3, 5.4], [8.3, 2.8], [6.4, B], [L, B]]],
      C: [[[9, 10.4], [7, T], [3.6, T], [L, 10.2], [L, 3.8], [3.6, B], [7, B], [9, 3.6]]],
      D: [[[L, B], [L, T], [5.8, T], [8.9, 10], [8.9, 4], [5.8, B], [L, B]]],
      E: [[[7.5, T], [L, T], [L, B], [7.5, B]], [[L, 7.2], [6.6, 7.2]]],
      F: [[[7.4, T], [L, T], [L, B]], [[L, 7], [6.4, 7]]],
      G: [[[9, 10.4], [7, T], [3.6, T], [L, 10.2], [L, 3.8], [3.6, B], [7, B], [9.1, 3.4], [9.1, 6.8], [5.8, 6.8]]],
      H: [[[L, B], [L, T]], [[8.7, B], [8.7, T]], [[L, 7], [8.7, 7]]],
      I: [[[L, B], [L, T]]],
      J: [[[6.3, T], [6.3, 3.6], [4.7, B], [2.7, B], [L, 3.2]]],
      K: [[[L, B], [L, T]], [[8.4, T], [1.8, 6.2]], [[3.8, 8], [8.8, B]]],
      L: [[[L, T], [L, B], [7.2, B]]],
      M: [[[L, B], [L, T], [6, 4.6], [10.9, T], [10.9, B]]],
      N: [[[L, B], [L, T], [8.9, B], [8.9, T]]],
      O: [O],
      P: [[[L, B], [L, T], [6.2, T], [8.1, 11], [8.1, 8.2], [6.2, 6.2], [L, 6.2]]],
      Q: [O, [[6, 4.2], [9.4, B]]],
      R: [[[L, B], [L, T], [6.2, T], [8.1, 11], [8.1, 8.4], [6.2, 6.6], [L, 6.6]], [[4.8, 6.6], [8.5, B]]],
      S: [[[8.3, 10.6], [6.5, T], [3, T], [1.2, 11.2], [1.2, 9], [3, 7.5], [6.4, 6.5], [8.3, 5], [8.3, 2.8], [6.5, B], [2.8, B], [L, 3.4]]],
      T: [[[L, T], [8.3, T]], [[4.7, T], [4.7, B]]],
      U: [[[L, T], [L, 3.8], [3.3, B], [6.5, B], [8.7, 3.8], [8.7, T]]],
      V: [[[L, T], [5.3, B], [9.5, T]]],
      W: [[[L, T], [3.9, B], [6.7, 9.6], [9.5, B], [12.3, T]]],
      X: [[[L, B], [8.9, T]], [[L, T], [8.9, B]]],
      Y: [[[L, T], [5, 6.8], [8.9, T]], [[5, 6.8], [5, B]]],
      Z: [[[L, T], [8.3, T], [L, B], [8.3, B]]],
      and: [[[9.4, B], [2.6, 9.6], [2.8, 11.6], [4.2, T], [5.8, T], [7, 11.6], [6.8, 9.6], [L, 4.6], [L, 2.8], [2.8, B], [5.8, B], [9, 5.6]]]
    };
    Object.keys(FONT).forEach(function (key) {
      var out = { p: [], n: [], u: [], i: [] };
      FONT[key].forEach(function (line) {
        for (var k = 1; k < line.length; k++) {
          var a = line[k - 1], c = line[k], dx = c[0] - a[0], dy = c[1] - a[1], way = Math.atan2(dy, dx), long = Math.hypot(dx, dy);
          // how far each end runs on: to the outside of the bend, or half a stroke
          var ends = [line[k - 2], line[k + 1]].map(function (o, side) {
            if (!o) return H;
            var other = side ? Math.atan2(o[1] - c[1], o[0] - c[0]) : Math.atan2(a[1] - o[1], a[0] - o[0]), bend = Math.abs(other - way);
            if (bend > Math.PI) bend = TAU - bend;
            return Math.min(H, H * Math.tan(bend / 2));
          });
          var mid = (ends[1] - ends[0]) / 2, half = (long + ends[0] + ends[1]) / 2, cs = Math.cos(way), sn = Math.sin(way), base = out.p.length / 3;
          var x0 = (a[0] + c[0]) / 2 + cs * mid, y0 = (a[1] + c[1]) / 2 + sn * mid, q;
          for (q = 0; q < box.positions.length; q += 3) {
            var x = box.positions[q] * half * 2, y = box.positions[q + 1] * H * 2;
            out.p.push(x0 + x * cs - y * sn, y0 + x * sn + y * cs, box.positions[q + 2]);
            out.n.push(box.normals[q] * cs - box.normals[q + 1] * sn, box.normals[q] * sn + box.normals[q + 1] * cs, box.normals[q + 2]);
          }
          for (q = 0; q < box.uvs.length; q++) out.u.push(0.5);
          for (q = 0; q < box.indices.length; q++) out.i.push(box.indices[q] + base);
        }
      });
      G.register('ol_g_' + key, S.finish(out).mesh);
    });
  })();

  // ========================================================= painted stone
  /* Every painter has a 128 by 128 cell; a frieze is drawn four squares to
     the cell, side by side, for a face four times as long as it is high. */
  var T = global.Textures;
  if (T && T.registerPainter) (function () {
    var S = 128;
    function P(name, fn) {
      T.registerPainter(name, function (c) { c.clearRect(0, 0, S, S); c.lineCap = 'butt'; c.lineJoin = 'miter'; fn(c); });
    }
    function rnd(seed) { var s = seed; return function () { s = (s * 16807) % 2147483647; return s / 2147483647; }; }
    function fill(c, col, x, y, w, h) { c.fillStyle = col; c.fillRect(x === undefined ? 0 : x, y || 0, w === undefined ? S : w, h === undefined ? S : h); }
    function path(c, pts, col, close, line) {
      c.beginPath();
      pts.forEach(function (q, k) { c[k ? 'lineTo' : 'moveTo'](q[0], q[1]); });
      if (close !== false) c.closePath();
      if (line) { c.strokeStyle = col; c.lineWidth = line; c.stroke(); } else { c.fillStyle = col; c.fill(); }
    }
    function dot(c, x, y, r, col, ry) { c.fillStyle = col; c.beginPath(); c.ellipse(x, y, r, ry || r, 0, 0, TAU); c.fill(); }
    function ring(c, x, y, r, col, w) { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.arc(x, y, r, 0, TAU); c.stroke(); }
    function text(c, s, x, y, size, col, font) {
      c.fillStyle = col; c.font = 'bold ' + size + 'px ' + (font || 'Verdana, sans-serif'); c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(s, x, y);
    }
    /* Draw ``n`` squares side by side, each in its own 128 by 128 space. */
    function strip(c, n, fn) {
      for (var k = 0; k < n; k++) { c.save(); c.translate(k * S / n, 0); c.scale(1 / n, 1); fn(k); c.restore(); }
    }

    // ------------------------------------------------------------- stone
    function veins(c, seed, col, n) {
      var r = rnd(seed);
      for (var k = 0; k < n; k++) {
        var x = r() * S, y = r() * S, a = 0.5 + r() * 0.9;
        c.strokeStyle = col; c.lineWidth = 0.6 + r() * 1.6; c.beginPath(); c.moveTo(x, y);
        for (var j = 0; j < 9; j++) { a += (r() - 0.5) * 0.9; x += Math.cos(a) * 11; y += Math.sin(a) * 11; c.lineTo(x, y); }
        c.stroke();
      }
    }
    // a marble slab: its veins and the joint round it
    P('ol_marble', function (c) {
      veins(c, 71, 'rgba(120,134,160,0.20)', 9);
      veins(c, 213, 'rgba(196,160,96,0.16)', 4);
      fill(c, 'rgba(255,255,255,0.45)', 0, 0, S, 3); fill(c, 'rgba(255,255,255,0.45)', 0, 0, 3, S);
      fill(c, 'rgba(90,104,140,0.30)', 0, 125, S, 3); fill(c, 'rgba(90,104,140,0.30)', 125, 0, 3, S);
    });
    // big blocks, laid like a wall's
    P('ol_ashlar', function (c) {
      veins(c, 37, 'rgba(120,134,160,0.14)', 8);
      for (var y = 0; y < 4; y++) {
        fill(c, 'rgba(90,100,130,0.26)', 0, y * 32 + 30, S, 2); fill(c, 'rgba(255,255,255,0.4)', 0, y * 32, S, 1.5);
        for (var x = 0; x < 2; x++) fill(c, 'rgba(90,100,130,0.22)', x * 64 + (y % 2) * 32 + 30, y * 32, 2, 31);
      }
    });
    // a pavement of eight-sided stones with little squares let in between
    P('ol_octagon', function (c) {
      fill(c, 'rgba(28,114,210,0.62)');
      for (var x = 0; x < 2; x++) for (var y = 0; y < 2; y++) {
        var X = x * 64, Y = y * 64, k = 17;
        path(c, [[X + k, Y + 2], [X + 64 - k, Y + 2], [X + 62, Y + k], [X + 62, Y + 64 - k], [X + 64 - k, Y + 62], [X + k, Y + 62], [X + 2, Y + 64 - k], [X + 2, Y + k]],
             (x + y) % 2 ? 'rgba(244,238,226,1)' : 'rgba(255,252,246,1)');
      }
      veins(c, 91, 'rgba(120,134,160,0.22)', 7);
    });
    // a chequer of white and one other stone (the part's own colour)
    P('ol_check', function (c) {
      fill(c, 'rgba(255,253,248,0.94)', 0, 0, 64, 64); fill(c, 'rgba(255,253,248,0.94)', 64, 64, 64, 64);
      veins(c, 57, 'rgba(110,120,150,0.20)', 8);
      fill(c, 'rgba(60,70,100,0.18)', 63, 0, 2, S); fill(c, 'rgba(60,70,100,0.18)', 0, 63, S, 2);
    });
    // little cubes of stone with a fleck of gold here and there
    P('ol_tessera', function (c) {
      var r = rnd(4711);
      for (var x = 0; x < 16; x++) for (var y = 0; y < 16; y++) {
        var k = r();
        fill(c, k < 0.05 ? 'rgba(242,185,42,0.9)' : (k < 0.5 ? 'rgba(255,255,255,' + (0.10 + k * 0.4) + ')' : 'rgba(20,30,60,' + (k - 0.5) * 0.34 + ')'), x * 8 + 0.6, y * 8 + 0.6, 6.8, 6.8);
      }
    });
    P('ol_coins', function (c) {
      var r = rnd(1066);
      for (var k = 0; k < 150; k++) {
        var x = r() * S, y = r() * S, q = 7 + r() * 3;
        dot(c, x + 1, y + 2, q, 'rgba(90,50,0,0.45)', q * 0.8); dot(c, x, y, q, '#c8871a', q * 0.8); dot(c, x, y - 1, q - 1, r() < 0.12 ? '#f4f0e8' : '#ffd24a', q * 0.8 - 1); dot(c, x, y - 1, q * 0.5, 'rgba(200,130,20,0.7)', q * 0.36);
      }
    });
    P('ol_pool', function (c) {
      for (var x = 0; x < 4; x++) for (var y = 0; y < 4; y++) {
        fill(c, (x + y) % 2 ? 'rgba(255,255,255,0.16)' : 'rgba(0,60,110,0.10)', x * 32, y * 32, 32, 32);
        fill(c, 'rgba(255,255,255,0.34)', x * 32 + 3, y * 32 + 3, 12, 3);
      }
      c.strokeStyle = 'rgba(255,255,255,0.72)'; c.lineWidth = 2;
      for (var k = 0; k <= 4; k++) { c.beginPath(); c.moveTo(k * 32, 0); c.lineTo(k * 32, S); c.moveTo(0, k * 32); c.lineTo(S, k * 32); c.stroke(); }
    });
    P('ol_scale', function (c) {
      for (var y = 0; y < 9; y++) for (var x = -1; x < 5; x++) {
        var X = x * 32 + (y % 2) * 16 + 16, Y = 128 - y * 16;
        c.fillStyle = y % 2 ? 'rgba(255,255,255,0.14)' : 'rgba(0,40,90,0.12)';
        c.beginPath(); c.arc(X, Y, 17, Math.PI, 0); c.fill();
        c.strokeStyle = 'rgba(255,255,255,0.55)'; c.lineWidth = 2; c.stroke();
      }
    });
    // basalt: cracked columns, the fire showing between them
    function cracked(name, glow) {
      P(name, function (c) {
        var r = rnd(97);
        for (var x = 0; x < 4; x++) for (var y = 0; y < 4; y++) {
          fill(c, 'rgba(' + (r() < 0.5 ? '255,255,255,' : '0,0,0,') + (0.03 + r() * 0.09) + ')', x * 32 + 1, y * 32 + (x % 2) * 16 - 16, 30, 30);
        }
        [glow ? 5 : 3, glow ? 2 : 1].forEach(function (w, pass) {
          c.strokeStyle = glow ? (pass ? '#ffe27a' : 'rgba(255,110,20,0.9)') : (pass ? 'rgba(255,255,255,0.10)' : 'rgba(10,6,16,0.45)'); c.lineWidth = w;
          var q = rnd(311);
          for (var k = 0; k < (glow ? 5 : 9); k++) {
            var X = q() * S, Y = q() * S; c.beginPath(); c.moveTo(X, Y);
            for (var j = 0; j < 6; j++) { X += (q() - 0.5) * 44; Y += (q() - 0.4) * 34; c.lineTo(X, Y); }
            c.stroke();
          }
        });
      });
    }
    cracked('ol_basalt', false); cracked('ol_ember', true);

    // the top of a cloud: soft swells, blue in the hollows and pink where the sun is
    P('ol_cloud', function (c) {
      var r = rnd(640);
      for (var k = 0; k < 26; k++) {
        var x = r() * S, y = r() * S, w = 12 + r() * 20, blue = r() < 0.55;
        for (var ox = -S; ox <= S; ox += S) for (var oy = -S; oy <= S; oy += S) {
          var g = c.createRadialGradient(x + ox, y + oy, 1, x + ox, y + oy, w);
          g.addColorStop(0, blue ? 'rgba(150,190,240,0.30)' : 'rgba(255,196,206,0.26)'); g.addColorStop(1, 'rgba(255,255,255,0)');
          c.fillStyle = g; c.fillRect(x + ox - w, y + oy - w, w * 2, w * 2);
        }
      }
      c.lineCap = 'round';
      for (k = 0; k < 9; k++) {
        x = r() * S; y = r() * S; w = 7 + r() * 8;
        for (ox = -S; ox <= S; ox += S) for (oy = -S; oy <= S; oy += S) {
          c.strokeStyle = 'rgba(120,160,220,0.34)'; c.lineWidth = 2; c.beginPath(); c.arc(x + ox, y + oy, w, Math.PI * 1.05, Math.PI * 1.75); c.stroke();
          c.beginPath(); c.arc(x + ox + w * 1.1, y + oy + 2, w * 0.7, Math.PI * 1.1, Math.PI * 1.9); c.stroke();
        }
      }
    });
    // a ceiling's coffer: a gold star at the bottom of a blue well
    function coffer(name, deep, field, star) {
      P(name, function (c) {
        fill(c, '#fbf6ea'); fill(c, 'rgba(90,100,130,0.35)', 12, 12, 104, 104); fill(c, '#f2b92a', 16, 16, 96, 96); fill(c, deep, 22, 22, 84, 84); fill(c, field, 28, 28, 78, 78);
        for (var k = 0; k < 8; k++) { var a = k / 8 * TAU; path(c, [[64 + Math.cos(a - 0.4) * 11, 64 + Math.sin(a - 0.4) * 11], [64 + Math.cos(a) * 30, 64 + Math.sin(a) * 30], [64 + Math.cos(a + 0.4) * 11, 64 + Math.sin(a + 0.4) * 11]], star); }
        dot(c, 64, 64, 12, star);
      });
    }
    coffer('ol_coffer', '#134f9c', '#1c72d2', '#ffe27a'); coffer('ol_coffer_red', '#7a1a14', '#d8452e', '#ffe27a'); coffer('ol_coffer_rose', '#b8447a', '#f07aa8', '#fff4f8');

    // ----------------------------------------------------------- friezes
    function key(name, col, back) {
      P(name, function (c) {
        if (back) fill(c, back);
        strip(c, 4, function () {
          c.strokeStyle = col; c.lineWidth = 11; c.beginPath();
          c.moveTo(-2, 104); c.lineTo(110, 104); c.lineTo(110, 24); c.lineTo(34, 24); c.lineTo(34, 74); c.lineTo(76, 74); c.lineTo(76, 50); c.lineTo(58, 50); c.stroke();
          fill(c, col, 104, 98, 26, 11);
        });
        fill(c, col, 0, 0, S, 7); fill(c, col, 0, 121, S, 7);
      });
    }
    key('ol_key_gold', '#f2b92a'); key('ol_key_white', '#fffaf0'); key('ol_key_blue', '#1c72d2'); key('ol_key_ink', '#241a1c'); key('ol_key_red', '#c8382c');
    // the gods' own hazard tape
    key('ol_key_hazard', '#1c1a18', '#ffc81e');
    function dogs(name, col, back) {
      P(name, function (c) {
        if (back) fill(c, back);
        strip(c, 4, function () {
          c.fillStyle = col; c.beginPath(); c.moveTo(0, 128); c.lineTo(0, 100); c.quadraticCurveTo(26, 98, 40, 60); c.quadraticCurveTo(58, 10, 100, 24);
          c.quadraticCurveTo(126, 40, 112, 68); c.quadraticCurveTo(100, 82, 84, 70); c.quadraticCurveTo(98, 62, 92, 50); c.quadraticCurveTo(76, 44, 74, 74);
          c.quadraticCurveTo(78, 100, 128, 100); c.lineTo(128, 128); c.closePath(); c.fill();
        });
      });
    }
    dogs('ol_dog_white', '#fffaf0'); dogs('ol_dog_blue', '#1c72d2', '#fbf6ea');
    // three grooves, then a square with a gold shield in it
    P('ol_trig', function (c) {
      fill(c, '#d5432f');
      strip(c, 2, function (k) {
        fill(c, '#1c62c0', 0, 0, 56, 128);
        for (var j = 0; j < 3; j++) { fill(c, '#123f86', 5 + j * 18, 10, 6, 118); fill(c, '#5aa4f0', 12 + j * 18, 10, 4, 118); }
        dot(c, 92, 66, 27, '#8a5a10', 44); dot(c, 92, 62, 26, '#f2b92a', 42); dot(c, 92, 62, 15, k ? '#fff2b8' : '#c8871a', 25); dot(c, 92, 62, 6, '#a86a10', 10);
      });
      fill(c, '#fbf6ea', 0, 0, S, 9);
    });
    // palm leaves and lotus buds, turn about
    P('ol_palm', function (c) {
      strip(c, 4, function (k) {
        var col = k % 2 ? '#f2b92a' : '#fffaf0';
        for (var j = -3; j <= 3; j++) {
          c.save(); c.translate(64, 112); c.rotate(j * 0.38); c.fillStyle = col; c.beginPath(); c.ellipse(0, -56 + Math.abs(j) * 6, 8, 34 - Math.abs(j) * 3, 0, 0, TAU); c.fill(); c.restore();
        }
        c.strokeStyle = col; c.lineWidth = 6; c.beginPath(); c.arc(64, 118, 52, Math.PI * 1.12, Math.PI * 1.88, true); c.stroke(); dot(c, 64, 112, 12, col);
      });
      fill(c, '#f2b92a', 0, 0, S, 5);
    });
    P('ol_ivy', function (c) {
      c.strokeStyle = '#2c7a34'; c.lineWidth = 6; c.beginPath();
      for (var x = 0; x <= S; x += 4) c[x ? 'lineTo' : 'moveTo'](x, 64 + Math.sin(x / S * TAU * 2) * 26);
      c.stroke();
      for (var k = 0; k < 8; k++) {
        var X = 8 + k * 16, Y = 64 + Math.sin(X / S * TAU * 2) * 26 + (k % 2 ? 26 : -26);
        path(c, [[X, Y - 22], [X + 7, Y - 4], [X + 6, Y + 18], [X, Y + 8], [X - 6, Y + 18], [X - 7, Y - 4]], k % 3 ? '#3f9c42' : '#6cc24a');
      }
    });

    /* Painted people, as the potters drew them: a head, a trunk, limbs,
       all one colour, running to the right. */
    function runner(c, x, y, k, col, what, step) {
      c.save(); c.translate(x, y); c.scale(k, 1.0); c.strokeStyle = col; c.lineCap = 'round'; c.lineJoin = 'round';
      function limb(w, pts) { c.lineWidth = w; c.beginPath(); pts.forEach(function (q, j) { c[j ? 'lineTo' : 'moveTo'](q[0], q[1]); }); c.stroke(); }
      var s = step ? -1 : 1;
      dot(c, 6, -86, 9, col); path(c, [[10, -92], [20, -84], [10, -79]], col);
      path(c, [[-12, -74], [14, -72], [8, -40], [-8, -40]], col);
      limb(8, [[-2, -42], [18, -30 + s * 6], [12, -4]]); limb(8, [[-4, -42], [-14, -22], [-34, -16 - s * 6]]);
      limb(6, [[10, -70], [28, -56], [40, -66]]); limb(6, [[-10, -70], [-26, -54], [-18, -42]]);
      if (what === 'spear') limb(3, [[-20, -30], [56, -88]]);
      if (what === 'jar') { dot(c, 6, -108, 10, col, 12); }
      if (what === 'shield') { dot(c, 22, -58, 21, col); ring(c, 22, -58, 14, '#f2b92a', 3); }
      if (what === 'lyre') { limb(4, [[30, -56], [26, -84]]); limb(4, [[44, -56], [48, -84]]); limb(4, [[24, -82], [50, -82]]); }
      c.restore();
    }
    P('ol_run', function (c) {
      fill(c, '#de6b3a'); fill(c, '#241a1c', 0, 0, S, 9); fill(c, '#241a1c', 0, 119, S, 9);
      ['spear', 'jar', 'shield', 'lyre'].forEach(function (w, k) { runner(c, 14 + k * 32, 118, 0.27, '#241a1c', w, k % 2); });
    });
    P('ol_run_blue', function (c) {
      fill(c, '#1c62c0'); fill(c, '#f2b92a', 0, 0, S, 7); fill(c, '#f2b92a', 0, 121, S, 7);
      ['shield', 'lyre', 'spear', 'jar'].forEach(function (w, k) { runner(c, 14 + k * 32, 119, 0.27, '#fffaf0', w, k % 2); });
    });
    function fish(c, x, y, k, col) {
      c.save(); c.translate(x, y); c.scale(k, 1); c.fillStyle = col; c.beginPath(); c.moveTo(-40, 6); c.quadraticCurveTo(-6, -42, 36, 2);
      c.quadraticCurveTo(44, 8, 52, 10); c.quadraticCurveTo(20, 24, -8, 14); c.quadraticCurveTo(-26, 12, -40, 6); c.closePath(); c.fill();
      path(c, [[-36, 6], [-62, -14], [-54, 8], [-62, 28]], col); path(c, [[-4, -18], [-14, -40], [12, -16]], col); dot(c, 28, -2, 3, '#0d3a6a'); c.restore();
    }
    P('ol_sea', function (c) {
      fill(c, '#17a3b8');
      for (var k = 0; k < 4; k++) fish(c, 16 + k * 32, 58 + (k % 2) * 16, 0.25, k % 2 ? '#f2fcff' : '#ffd24a');
      c.save(); strip(c, 8, function () { c.fillStyle = '#0d6f9a'; c.beginPath(); c.moveTo(0, 128); c.lineTo(0, 112); c.quadraticCurveTo(64, 84, 128, 112); c.lineTo(128, 128); c.fill(); }); c.restore();
      fill(c, '#f2fcff', 0, 0, S, 7);
    });

    /* Round a pot: rays at the foot, a band of figures, a key, palms at the
       neck.  ``u`` goes once round, so three figures are seen at a time. */
    function pot(name, clay, ink, what) {
      P(name, function (c) {
        fill(c, clay);
        for (var k = 0; k < 16; k++) path(c, [[k * 8, 128], [k * 8 + 8, 128], [k * 8 + 4, 100]], ink);
        fill(c, ink, 0, 94, S, 3); fill(c, ink, 0, 34, S, 3); fill(c, ink, 0, 0, S, 14);
        c.save(); c.translate(0, 20); c.scale(1, 0.1);
        for (k = 0; k < 4; k++) { c.save(); c.translate(k * 32, 0); c.scale(0.25, 1); c.strokeStyle = ink; c.lineWidth = 14; c.beginPath(); c.moveTo(0, 104); c.lineTo(110, 104); c.lineTo(110, 24); c.lineTo(34, 24); c.lineTo(34, 74); c.lineTo(76, 74); c.stroke(); c.restore(); }
        c.restore();
        for (k = 0; k < 6; k++) {
          if (what === 'sea') { c.save(); c.translate(10 + k * 21.3, 66); c.scale(0.6, 0.6); fish(c, 0, k % 2 ? 8 : -8, 0.42, ink); c.restore(); }
          else { c.save(); c.translate(0, 94); c.scale(1, 0.5); runner(c, 10 + k * 21.3, 0, 0.3, ink, ['spear', 'shield', 'jar', 'lyre'][(k + (what || 0)) % 4], k % 2); c.restore(); }
        }
      });
    }
    pot('ol_pot_red', '#de6b3a', '#241a1c', 0); pot('ol_pot_black', '#2a1e20', '#e8824a', 2); pot('ol_pot_sea', '#f4ead2', '#1c62c0', 'sea');
    pot('ol_pot_white', '#fbf4e2', '#b34d26', 1);

    // ----------------------------------------------------------- mosaics
    function mosaic(name, ground, fn) {
      P(name, function (c) {
        fill(c, ground); fn(c);
        // the joints, and every little stone a shade its own
        var r = rnd(name.length * 7919 + 13);
        for (var x = 0; x < 32; x++) for (var y = 0; y < 32; y++) fill(c, r() < 0.5 ? 'rgba(255,255,255,' + r() * 0.13 + ')' : 'rgba(0,0,0,' + r() * 0.12 + ')', x * 4, y * 4, 4, 4);
        c.strokeStyle = 'rgba(40,30,40,0.13)'; c.lineWidth = 0.7;
        for (x = 0; x <= 32; x++) { c.beginPath(); c.moveTo(x * 4, 0); c.lineTo(x * 4, S); c.moveTo(0, x * 4); c.lineTo(S, x * 4); c.stroke(); }
      });
    }
    function rim(c, col, col2) { c.strokeStyle = col; c.lineWidth = 5; c.strokeRect(4, 4, 120, 120); c.strokeStyle = col2; c.lineWidth = 2; c.strokeRect(9, 9, 110, 110); }
    mosaic('ol_mos_sun', '#1c62c0', function (c) {
      for (var k = 0; k < 16; k++) {
        var a = k / 16 * TAU, r = k % 2 ? 44 : 58;
        path(c, [[64 + Math.cos(a - 0.16) * 26, 64 + Math.sin(a - 0.16) * 26], [64 + Math.cos(a) * r, 64 + Math.sin(a) * r], [64 + Math.cos(a + 0.16) * 26, 64 + Math.sin(a + 0.16) * 26]], k % 2 ? '#ff9a2a' : '#ffd24a');
      }
      dot(c, 64, 64, 27, '#f2b92a'); dot(c, 64, 64, 22, '#ffe27a'); dot(c, 56, 60, 3, '#7a4a10'); dot(c, 72, 60, 3, '#7a4a10');
      c.strokeStyle = '#7a4a10'; c.lineWidth = 2.6; c.beginPath(); c.arc(64, 65, 10, 0.4, Math.PI - 0.4); c.stroke(); rim(c, '#fffaf0', '#f2b92a');
    });
    mosaic('ol_mos_owl', '#f4e8cc', function (c) {
      dot(c, 64, 76, 30, '#8a5a34', 38); dot(c, 64, 84, 19, '#d8b07a', 26); dot(c, 64, 40, 27, '#8a5a34', 23);
      path(c, [[40, 28], [44, 10], [56, 24]], '#6a4224'); path(c, [[88, 28], [84, 10], [72, 24]], '#6a4224');
      [52, 76].forEach(function (x) { dot(c, x, 40, 12, '#fffaf0'); dot(c, x, 40, 7, '#f2b92a'); dot(c, x, 40, 4, '#241a1c'); });
      path(c, [[59, 46], [69, 46], [64, 58]], '#de6b3a');
      for (var y = 0; y < 4; y++) for (var x = 0; x < 3; x++) path(c, [[52 + x * 10, 70 + y * 9], [60 + x * 10, 70 + y * 9], [56 + x * 10, 76 + y * 9]], '#6a4224');
      c.strokeStyle = '#5a7a34'; c.lineWidth = 4; c.beginPath(); c.moveTo(16, 116); c.quadraticCurveTo(64, 104, 112, 116); c.stroke();
      for (var k = 0; k < 6; k++) dot(c, 22 + k * 17, 106 + (k % 2) * 4, 6, '#7a9a48', 3); rim(c, '#1c62c0', '#de6b3a');
    });
    mosaic('ol_mos_octopus', '#0f7f9c', function (c) {
      for (var k = 0; k < 8; k++) {
        var a = k / 8 * TAU + 0.2, s = k % 2 ? 1 : -1; c.strokeStyle = k % 2 ? '#ff7a5a' : '#e85a48'; c.lineWidth = 8; c.lineCap = 'round'; c.beginPath();
        for (var j = 0; j <= 10; j++) { var t = j / 10, r = 14 + t * 42, b = a + s * t * t * 1.5; c[j ? 'lineTo' : 'moveTo'](64 + Math.cos(b) * r, 64 + Math.sin(b) * r); }
        c.stroke();
        for (j = 3; j < 10; j += 2) { t = j / 10; r = 14 + t * 42; b = a + s * t * t * 1.5; dot(c, 64 + Math.cos(b) * r, 64 + Math.sin(b) * r, 2, '#ffe0c8'); }
      }
      dot(c, 64, 60, 21, '#ff7a5a', 24); [56, 72].forEach(function (x) { dot(c, x, 62, 6, '#fffaf0'); dot(c, x, 63, 3, '#241a1c'); }); rim(c, '#f2fcff', '#ffd24a');
    });
    mosaic('ol_mos_gorgon', '#2c7a5a', function (c) {
      for (var k = 0; k < 14; k++) {
        var a = Math.PI * (0.92 + k / 13 * 1.16); c.strokeStyle = k % 2 ? '#8ae05a' : '#4ab85a'; c.lineWidth = 6; c.lineCap = 'round'; c.beginPath();
        for (var j = 0; j <= 8; j++) { var t = j / 8, r = 22 + t * 32, b = a + Math.sin(t * 7 + k) * 0.14; c[j ? 'lineTo' : 'moveTo'](64 + Math.cos(b) * r, 66 + Math.sin(b) * r); }
        c.stroke(); dot(c, 64 + Math.cos(b) * r, 66 + Math.sin(b) * r, 4.6, '#c8f07a');
      }
      dot(c, 64, 70, 30, '#f4e0b8', 33); [52, 76].forEach(function (x) { dot(c, x, 64, 9, '#fffaf0', 7); dot(c, x, 64, 4, '#d8382c'); });
      path(c, [[60, 66], [68, 66], [71, 80], [57, 80]], '#d8b888'); fill(c, '#a02a24', 47, 86, 34, 9); path(c, [[49, 86], [55, 86], [52, 93]], '#ffffff'); path(c, [[73, 86], [79, 86], [76, 93]], '#ffffff');
      fill(c, '#d8382c', 60, 93, 8, 12); rim(c, '#f2b92a', '#fffaf0');
    });
    mosaic('ol_mos_horse', '#74bdf4', function (c) {
      path(c, [[24, 84], [30, 66], [56, 62], [78, 60], [88, 40], [98, 30], [110, 38], [112, 46], [100, 50], [94, 66], [88, 80], [60, 84], [40, 82]], '#fffaf0');
      [[34, 80, 20, 112], [48, 82, 58, 114], [76, 80, 92, 108], [86, 76, 108, 88]].forEach(function (q) { c.strokeStyle = '#fffaf0'; c.lineWidth = 7; c.beginPath(); c.moveTo(q[0], q[1]); c.lineTo(q[2], q[3]); c.stroke(); });
      path(c, [[88, 40], [80, 34], [96, 24], [100, 32]], '#f2b92a'); path(c, [[24, 82], [8, 92], [12, 70], [28, 68]], '#f2b92a');
      for (var k = 0; k < 5; k++) path(c, [[70 - k * 3, 62], [62 - k * 13, 20 + k * 6], [52 - k * 10, 34 + k * 6], [58, 66]], k % 2 ? '#fffaf0' : '#f2b92a');
      dot(c, 102, 39, 2.2, '#241a1c'); rim(c, '#fffaf0', '#1c62c0');
    });
    mosaic('ol_mos_maze', '#e8d4a0', function (c) {
      c.strokeStyle = '#1c5a4a'; c.lineWidth = 5;
      for (var k = 0; k < 6; k++) { var r = 11 + k * 8.6, g = k * 2.3 + 0.4; c.beginPath(); c.arc(64, 64, r, g + 0.55, g + TAU - 0.02); c.stroke(); c.beginPath(); c.moveTo(64 + Math.cos(g) * r, 64 + Math.sin(g) * r); c.lineTo(64 + Math.cos(g) * (r + 8.6), 64 + Math.sin(g) * (r + 8.6)); c.stroke(); }
      dot(c, 64, 65, 7, '#8a3a24'); path(c, [[56, 60], [50, 50], [60, 57]], '#8a3a24'); path(c, [[72, 60], [78, 50], [68, 57]], '#8a3a24'); rim(c, '#1c5a4a', '#de6b3a');
    });
    mosaic('ol_mos_peacock', '#f7d4dc', function (c) {
      for (var ring_ = 2; ring_ >= 0; ring_--) for (var k = 0; k <= 10; k++) {
        var a = Math.PI + k / 10 * Math.PI, r = 24 + ring_ * 14, x = 64 + Math.cos(a) * r, y = 96 + Math.sin(a) * r * 1.2;
        dot(c, x, y, 7.4, '#2f9a5a'); dot(c, x, y, 5, '#17a3b8'); dot(c, x, y, 2.6, '#1c2a8a');
      }
      dot(c, 64, 96, 13, '#1c62c0', 18); path(c, [[58, 84], [60, 58], [68, 58], [70, 84]], '#1c62c0'); dot(c, 64, 54, 7, '#1c62c0'); path(c, [[69, 52], [78, 55], [69, 58]], '#f2b92a'); dot(c, 66, 53, 1.6, '#fffaf0');
      [58, 64, 70].forEach(function (x) { c.strokeStyle = '#f2b92a'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(64, 48); c.lineTo(x, 38); c.stroke(); dot(c, x, 37, 2.4, '#f2b92a'); }); rim(c, '#d9588c', '#f2b92a');
    });
    mosaic('ol_mos_ship', '#1c72d2', function (c) {
      path(c, [[20, 78], [108, 78], [116, 58], [110, 96], [36, 96]], '#8a4a24'); path(c, [[20, 78], [10, 60], [16, 58], [28, 78]], '#f2b92a'); fill(c, '#6a4224', 62, 26, 4, 54);
      path(c, [[36, 32], [92, 32], [88, 68], [40, 68]], '#fffaf0'); fill(c, '#d8382c', 37, 42, 54, 6); fill(c, '#d8382c', 39, 56, 50, 6); dot(c, 32, 86, 5, '#fffaf0'); dot(c, 32, 86, 2.4, '#241a1c');
      for (var k = 0; k < 7; k++) { c.strokeStyle = '#c89458'; c.lineWidth = 2.4; c.beginPath(); c.moveTo(44 + k * 9, 88); c.lineTo(38 + k * 9, 110); c.stroke(); }
      for (k = 0; k < 8; k++) { c.strokeStyle = '#74bdf4'; c.lineWidth = 3; c.beginPath(); c.arc(8 + k * 16, 112, 8, Math.PI, 0); c.stroke(); } rim(c, '#fffaf0', '#74bdf4');
    });
    mosaic('ol_mos_compass', '#fbf4e2', function (c) {
      ring(c, 64, 64, 52, '#1c62c0', 5); ring(c, 64, 64, 34, '#de6b3a', 2.5);
      for (var k = 0; k < 8; k++) {
        var a = k / 8 * TAU - Math.PI / 2, r = k % 2 ? 33 : 50, s = 9;
        path(c, [[64, 64], [64 + Math.cos(a + 0.4) * s * 1.3, 64 + Math.sin(a + 0.4) * s * 1.3], [64 + Math.cos(a) * r, 64 + Math.sin(a) * r]], k % 2 ? '#74bdf4' : '#1c62c0');
        path(c, [[64, 64], [64 + Math.cos(a - 0.4) * s * 1.3, 64 + Math.sin(a - 0.4) * s * 1.3], [64 + Math.cos(a) * r, 64 + Math.sin(a) * r]], k % 2 ? '#fffaf0' : '#f2b92a');
      }
    });

    // ------------------------------------------------- leaves, cloth, wood
    P('ol_hedge', function (c) {
      var r = rnd(1913);
      for (var k = 0; k < 330; k++) { var x = r() * S, y = r() * S, q = r(); dot(c, x, y, 3 + r() * 3.4, q < 0.36 ? 'rgba(10,50,16,0.34)' : (q < 0.8 ? 'rgba(130,220,96,0.26)' : 'rgba(226,255,170,0.32)'), 2 + r() * 2.4); }
      for (k = 0; k < 9; k++) dot(c, r() * S, r() * S, 2.6, 'rgba(255,255,255,0.85)');
    });
    P('ol_boug', function (c) {
      var r = rnd(77);
      for (var k = 0; k < 90; k++) dot(c, r() * S, r() * S, 6 + r() * 4, 'rgba(34,110,44,0.5)', 4 + r() * 3);
      for (k = 0; k < 120; k++) { var x = r() * S, y = r() * S; dot(c, x, y, 4.6, ['#f0268c', '#ff5aa8', '#d81a7a', '#ff8ac8'][Math.floor(r() * 4)], 3.8); if (r() < 0.4) dot(c, x, y, 1.2, '#fff6c8'); }
    });
    P('ol_vine', function (c) {
      var r = rnd(5);
      for (var k = 0; k < 44; k++) {
        var x = r() * S, y = r() * S, col = ['#3f9c42', '#5cbc4c', '#2c7a34'][k % 3];
        path(c, [[x, y - 11], [x + 5, y - 5], [x + 12, y - 4], [x + 7, y + 3], [x + 8, y + 11], [x, y + 6], [x - 8, y + 11], [x - 7, y + 3], [x - 12, y - 4], [x - 5, y - 5]], col);
      }
      for (k = 0; k < 8; k++) { var X = 10 + r() * 108, Y = 10 + r() * 90; for (var j = 0; j < 9; j++) dot(c, X + (j % 3 - 1) * 5, Y + Math.floor(j / 3) * 6, 3.4, j % 2 ? '#8a45b8' : '#6a2a96'); }
    });
    P('ol_roof', function (c) {
      for (var y = 0; y < 4; y++) for (var x = 0; x < 6; x++) {
        var X = x * 21.33, Y = y * 32, g = c.createLinearGradient(X, 0, X + 21.33, 0);
        g.addColorStop(0, 'rgba(110,34,10,0.5)'); g.addColorStop(0.4, 'rgba(255,200,150,0.5)'); g.addColorStop(1, 'rgba(110,34,10,0.45)'); c.fillStyle = g; c.fillRect(X, Y, 21.33, 32);
        dot(c, X + 10.6, Y + 31, 9, 'rgba(90,26,8,0.55)', 4);
      }
    });
    function stripes(name, a, b2) { P(name, function (c) { for (var k = 0; k < 8; k++) fill(c, k % 2 ? a : b2, k * 16, 0, 16, S); }); }
    stripes('ol_stripe_blue', '#1c72d2', '#fffaf0'); stripes('ol_stripe_red', '#d8382c', '#fffaf0'); stripes('ol_stripe_rose', '#f58fb6', '#fffaf0');
    stripes('ol_stripe_wine', '#7c2b60', '#f2b92a'); stripes('ol_stripe_gold', '#f2b92a', '#fffaf0');
    // a roller shutter: its slats, a handle and a padlock
    P('ol_shutter', function (c) {
      for (var y = 0; y < 14; y++) { fill(c, 'rgba(0,0,0,0.24)', 0, y * 9.15 + 7, S, 2.2); fill(c, 'rgba(255,255,255,0.30)', 0, y * 9.15, S, 2.2); }
      fill(c, 'rgba(0,0,0,0.35)', 0, 0, 4, S); fill(c, 'rgba(0,0,0,0.35)', 124, 0, 4, S); fill(c, '#3a3a40', 50, 110, 28, 5); fill(c, '#f2b92a', 58, 114, 12, 11); ring(c, 64, 113, 4, '#8a8a92', 2.4);
    });
    // pigeonholes stuffed with scrolls
    P('ol_scrolls', function (c) {
      var r = rnd(404);
      fill(c, '#5a3a20');
      for (var x = 0; x < 6; x++) for (var y = 0; y < 5; y++) {
        var X = x * 21.3 + 2, Y = y * 25.6 + 2; fill(c, '#2a1a10', X, Y, 17.6, 21.6);
        for (var k = 0; k < 4; k++) { if (r() < 0.16) continue; var px = X + 5 + (k % 2) * 8, py = Y + 7 + Math.floor(k / 2) * 9; dot(c, px, py, 4.3, ['#f4ead2', '#e8d4a0', '#fbf4e2'][Math.floor(r() * 3)]); ring(c, px, py, 2, 'rgba(110,70,30,0.7)', 1); if (r() < 0.3) dot(c, px, py + 3, 1.7, ['#d8382c', '#1c72d2', '#f2b92a'][Math.floor(r() * 3)]); }
      }
    });
    P('ol_fleece', function (c) {
      var r = rnd(99);
      for (var k = 0; k < 190; k++) { var x = r() * S, y = r() * S, q = 4 + r() * 4; dot(c, x + 1.4, y + 2, q, 'rgba(140,84,10,0.32)'); dot(c, x, y, q * 0.8, 'rgba(255,240,160,0.5)'); }
    });
    P('ol_net', function (c) { c.strokeStyle = 'rgba(90,64,36,0.9)'; c.lineWidth = 2.4; for (var k = -8; k < 16; k++) { c.beginPath(); c.moveTo(k * 16, 0); c.lineTo(k * 16 + 64, 128); c.moveTo(k * 16 + 64, 0); c.lineTo(k * 16, 128); c.stroke(); } });
    P('ol_feathers', function (c) {
      for (var y = 0; y < 7; y++) for (var x = -1; x < 7; x++) { var X = x * 21 + (y % 2) * 10.5 + 10, Y = 128 - y * 19; c.fillStyle = 'rgba(255,255,255,' + (0.16 + (y % 3) * 0.1) + ')'; c.beginPath(); c.ellipse(X, Y, 10, 20, 0, 0, TAU); c.fill(); c.strokeStyle = 'rgba(90,100,130,0.3)'; c.lineWidth = 1.4; c.stroke(); c.beginPath(); c.moveTo(X, Y - 16); c.lineTo(X, Y + 16); c.stroke(); }
    });

    // ------------------------------------------------- the sky, and signs
    P('ol_stars', function (c) {
      var r = rnd(2026);
      for (var k = 0; k < 46; k++) dot(c, r() * S, r() * S, 0.6 + r() * 1.1, 'rgba(255,255,255,' + (0.4 + r() * 0.6) + ')');
      [[[18, 30], [34, 22], [50, 30], [62, 46], [80, 44], [88, 60], [68, 64], [62, 46]], [[20, 90], [36, 104], [52, 92], [70, 108]], [[92, 88], [104, 74], [114, 92], [100, 104], [92, 88]]].forEach(function (line) {
        path(c, line, 'rgba(255,226,122,0.75)', false, 1.2); line.forEach(function (q) { dot(c, q[0], q[1], 2.6, '#ffe27a'); });
      });
    });
    // the firm's mark: a temple that is a padlock
    P('ol_logo', function (c) {
      fill(c, '#1c62c0'); ring(c, 64, 46, 25, '#ffd24a', 8); fill(c, '#1c62c0', 30, 50, 68, 30);
      path(c, [[22, 62], [64, 38], [106, 62]], '#fffaf0'); fill(c, '#fffaf0', 26, 64, 76, 7); for (var k = 0; k < 5; k++) fill(c, '#fffaf0', 30 + k * 15, 72, 8, 30); fill(c, '#fffaf0', 24, 103, 80, 7);
      dot(c, 64, 84, 7, '#1c62c0'); fill(c, '#1c62c0', 61, 86, 6, 14); c.strokeStyle = '#f2b92a'; c.lineWidth = 4; c.strokeRect(5, 5, 118, 118);
    });
    // a shipping label: bars, an arrow, a wine glass; and the tag on the horse
    P('ol_label', function (c) {
      fill(c, '#fbf4e2'); c.strokeStyle = '#241a1c'; c.lineWidth = 3; c.strokeRect(4, 4, 120, 120); var r = rnd(8);
      for (var x = 12; x < 116; x += 0) { var w = 1 + Math.floor(r() * 4); fill(c, '#241a1c', x, 12, w, 34); x += w + 1 + Math.floor(r() * 4); }
      text(c, 'OLYMPUS', 64, 58, 15, '#d8382c'); text(c, 'THIS WAY UP', 64, 74, 10, '#241a1c');
      [28, 50].forEach(function (X) { path(c, [[X - 9, 98], [X, 84], [X + 9, 98]], '#d8382c'); fill(c, '#d8382c', X - 3, 98, 6, 18); }); path(c, [[80, 84], [106, 84], [96, 100], [90, 100]], '#1c62c0'); fill(c, '#1c62c0', 91, 100, 4, 12); fill(c, '#1c62c0', 84, 112, 18, 4);
    });
    // the instructions for a temple, in pictures
    P('ol_manual', function (c) {
      fill(c, '#fbfaf6'); c.strokeStyle = '#241a1c'; c.lineWidth = 2.4;
      function temple(x, y, k, posts, roof) { c.save(); c.translate(x, y); c.scale(k, k); if (roof) { c.beginPath(); c.moveTo(-22, 0); c.lineTo(0, -14); c.lineTo(22, 0); c.closePath(); c.stroke(); } for (var j = 0; j < posts; j++) c.strokeRect(-20 + j * 10, 2, 5, 20); c.strokeRect(-24, 23, 48, 5); c.restore(); }
      text(c, 'TEMPL\u00cb', 64, 14, 17, '#1c62c0'); text(c, '1', 12, 34, 11, '#241a1c'); text(c, '2', 72, 34, 11, '#241a1c'); text(c, '3', 12, 84, 11, '#241a1c'); temple(36, 38, 0.8, 0, false); temple(94, 38, 0.8, 3, false); temple(40, 90, 0.95, 5, true);
      // one column left over, and somebody scratching their head
      c.strokeRect(92, 96, 6, 22); ring(c, 110, 90, 6, '#241a1c', 2.4); path(c, [[110, 96], [110, 112], [104, 122], [110, 112], [116, 122]], '#241a1c', false, 2.4); path(c, [[110, 100], [118, 94], [114, 86]], '#241a1c', false, 2.4); text(c, '?', 84, 92, 16, '#d8382c');
    });
    P('ol_eyechart', function (c) {
      fill(c, '#ffffff'); c.strokeStyle = '#1c62c0'; c.lineWidth = 4; c.strokeRect(3, 3, 122, 122); dot(c, 64, 42, 34, '#241a1c', 20); dot(c, 64, 42, 29, '#ffffff', 16); dot(c, 64, 42, 14, '#1c62c0'); dot(c, 64, 42, 6, '#241a1c');
      text(c, 'O', 64, 80, 22, '#241a1c'); text(c, 'O O', 64, 99, 13, '#241a1c'); text(c, 'O O O O', 64, 114, 7, '#241a1c');
    });
    P('ol_argus', function (c) {
      fill(c, '#241a3c'); var r = rnd(31);
      for (var y = 0; y < 5; y++) for (var x = 0; x < 5; x++) { var X = 13 + x * 25.5, Y = 13 + y * 25.5; dot(c, X, Y, 10.5, '#fffaf0', 6.6); dot(c, X + (r() - 0.5) * 6, Y, 5, ['#17a3b8', '#3f9c42', '#8a45b8'][Math.floor(r() * 3)]); dot(c, X, Y, 2.2, '#241a1c'); }
    });
    P('ol_map', function (c) {
      fill(c, '#f4e4bc'); c.strokeStyle = '#8a5a34'; c.lineWidth = 3; c.strokeRect(4, 4, 120, 120);
      fill(c, '#f2b92a', 46, 34, 36, 40); fill(c, '#de6b3a', 14, 14, 26, 28); fill(c, '#7c2b60', 46, 12, 36, 16); fill(c, '#4a434f', 88, 14, 26, 26); fill(c, '#f58fb6', 12, 48, 24, 24); fill(c, '#17a3b8', 90, 46, 26, 26); fill(c, '#3f9c42', 12, 80, 26, 28);
      fill(c, '#ffc81e', 90, 80, 26, 28); fill(c, '#fffaf0', 46, 78, 36, 20); fill(c, '#1c72d2', 48, 102, 32, 12); dot(c, 64, 88, 4.4, '#d8382c'); ring(c, 64, 88, 8, '#d8382c', 2); text(c, 'YOU ARE HERE', 64, 121, 7, '#241a1c');
    });
    // the sweetest thing on the rack, and the one you must not
    P('ol_nope', function (c) {
      fill(c, '#ffc81e'); path(c, [[64, 10], [120, 112], [8, 112]], '#241a1c'); path(c, [[64, 26], [106, 104], [22, 104]], '#ffc81e');
      dot(c, 64, 78, 15, '#241a1c', 18); fill(c, '#241a1c', 56, 52, 16, 10); fill(c, '#241a1c', 52, 48, 24, 5); ring(c, 64, 76, 27, '#d8382c', 6); path(c, [[46, 58], [82, 96]], '#d8382c', false, 6);
    });
    P('ol_scroll', function (c) {
      fill(c, '#f7ecd0'); fill(c, '#d8b87a', 0, 0, S, 10); fill(c, '#d8b87a', 0, 118, S, 10); c.fillStyle = 'rgba(60,36,20,0.75)'; var r = rnd(17);
      for (var y = 22; y < 112; y += 9) { var x = 12; while (x < 108) { var w = 4 + r() * 14; c.fillRect(x, y, w, 3); x += w + 4; } }
      path(c, [[92, 96], [104, 90], [112, 100], [104, 110], [94, 106]], '#d8382c');
    });
    // comedy and tragedy
    P('ol_masks', function (c) {
      fill(c, '#7c2b60'); [[38, 58, 1], [90, 70, -1]].forEach(function (q) {
        dot(c, q[0], q[1], 27, '#f2b92a', 33); dot(c, q[0], q[1], 24, '#ffe27a', 30);
        [-10, 10].forEach(function (d) { dot(c, q[0] + d, q[1] - 7, 5.4, '#241a1c', q[2] > 0 ? 3.4 : 6); }); c.strokeStyle = '#241a1c'; c.lineWidth = 6; c.beginPath();
        if (q[2] > 0) c.arc(q[0], q[1] + 5, 12, 0.25, Math.PI - 0.25); else c.arc(q[0], q[1] + 24, 12, Math.PI + 0.35, -0.35); c.stroke();
      });
    });
    P('ol_wood', function (c) {
      for (var k = 0; k < 4; k++) { fill(c, k % 2 ? 'rgba(0,0,0,0.05)' : 'rgba(255,255,255,0.07)', 0, k * 32, S, 32); fill(c, 'rgba(40,20,8,0.42)', 0, k * 32 + 30, S, 2.4); var r = rnd(k * 11 + 3); c.strokeStyle = 'rgba(60,30,10,0.2)'; c.lineWidth = 1.2; for (var j = 0; j < 4; j++) { var y = k * 32 + 4 + r() * 22; c.beginPath(); c.moveTo(0, y); c.bezierCurveTo(40, y + 5, 80, y - 5, S, y + 2); c.stroke(); } dot(c, 6, k * 32 + 15, 1.8, 'rgba(30,16,8,0.7)'); dot(c, 122, k * 32 + 15, 1.8, 'rgba(30,16,8,0.7)'); }
    });
    // a crate's stencil, printed on the planks
    function stencil(name, fn) { P(name, function (c) { for (var k = 0; k < 5; k++) { fill(c, 'rgba(50,26,8,0.34)', 0, k * 25.6 + 23.6, S, 2.2); } c.globalAlpha = 0.86; fn(c); c.globalAlpha = 1; }); }
    stencil('ol_crate_bolt', function (c) { path(c, [[70, 14], [38, 70], [60, 70], [50, 114], [92, 52], [68, 52], [82, 14]], '#241a1c'); });
    stencil('ol_crate_eye', function (c) { dot(c, 64, 64, 44, '#241a1c', 26); dot(c, 64, 64, 36, '#c89458', 19); dot(c, 64, 64, 15, '#241a1c'); });
    stencil('ol_crate_omega', function (c) { text(c, '\u03a9', 64, 68, 96, '#241a1c', 'Georgia, serif'); });
    stencil('ol_crate_horse', function (c) { path(c, [[30, 112], [34, 62], [48, 40], [66, 26], [70, 14], [78, 26], [98, 44], [104, 58], [92, 66], [78, 58], [72, 72], [84, 112]], '#241a1c'); });
  })();

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    // a nest of snakes
    GA.register('pp_ol_hiss', function (vol) {
      this.noise({ filter: 'highpass', freq: 4200, freqEnd: 7200, dur: 0.9, gain: 0.09 * vol });
      this.later(160, function () { this.noise({ filter: 'bandpass', freq: 5200, freqEnd: 3600, dur: 0.6, gain: 0.07 * vol }); });
    });
    // her look: a cold glassy ring that swells
    GA.register('pp_ol_look', function (vol) {
      this.tone({ type: 'sawtooth', freq: 180, freqEnd: 420, dur: 0.5, gain: 0.05 * vol });
      this.tone({ type: 'sine', freq: 1480, freqEnd: 1510, dur: 1.2, gain: 0.05 * vol });
      this.tone({ type: 'sine', freq: 1975, freqEnd: 1960, dur: 1.2, gain: 0.035 * vol });
    });
    GA.register('pp_ol_crate', function (vol) {
      this.noise({ filter: 'lowpass', freq: 700, freqEnd: 160, dur: 0.35, gain: 0.2 * vol });
      this.tone({ type: 'sawtooth', freq: 130, freqEnd: 62, dur: 1.1, gain: 0.06 * vol });
      this.later(260, function () { this.noise({ filter: 'highpass', freq: 3800, freqEnd: 6400, dur: 1.2, gain: 0.07 * vol }); });
    });
    GA.register('pp_ol_mirror', function (vol) {
      var notes = [1319, 1760, 2217, 2637];
      for (var i = 0; i < notes.length; i++) {
        (function (f, k) { this.later(k * 70, function () { this.tone({ type: 'triangle', freq: f, dur: 0.7, gain: 0.06 * vol }); }); }).call(this, notes[i], i);
      }
      this.later(300, function () { this.noise({ filter: 'lowpass', freq: 380, freqEnd: 90, dur: 0.7, gain: 0.16 * vol }); });
    });
    GA.register('pp_ol_shield', function (vol) {
      this.tone({ type: 'triangle', freq: 620, freqEnd: 590, dur: 0.9, gain: 0.09 * vol });
      this.tone({ type: 'sine', freq: 1240, freqEnd: 1190, dur: 0.6, gain: 0.04 * vol });
    });
    GA.register('pp_ol_thunder', function (vol) {
      this.noise({ filter: 'highpass', freq: 2400, freqEnd: 500, dur: 0.16, gain: 0.12 * vol });
      this.later(90, function () { this.noise({ filter: 'lowpass', freq: 260, freqEnd: 60, dur: 2.0, gain: 0.2 * vol }); });
    });
    GA.register('pp_ol_clang', function (vol) {
      this.tone({ type: 'square', freq: 740, freqEnd: 700, dur: 0.28, gain: 0.04 * vol });
      this.tone({ type: 'triangle', freq: 1865, freqEnd: 1800, dur: 0.5, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 3600, dur: 0.05, gain: 0.1 * vol });
    });
    // the Lydian mode, a note or two at a time
    [[392, 587], [440, 659], [494, 740], [554, 831]].forEach(function (pair, n) {
      GA.register('pp_ol_lyre' + n, function (vol) {
        this.tone({ type: 'triangle', freq: pair[0], dur: 1.1, gain: 0.06 * vol });
        this.later(170, function () { this.tone({ type: 'triangle', freq: pair[1], dur: 1.0, gain: 0.05 * vol }); });
      });
    });
    GA.register('pp_ol_knock', function (vol) {
      for (var i = 0; i < 3; i++) this.later(i * 190, function () { this.noise({ filter: 'lowpass', freq: 420, freqEnd: 150, dur: 0.09, gain: 0.34 * vol }); });
    });
    GA.register('pp_ol_splash', function (vol) {
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 2600, dur: 0.5, gain: 0.1 * vol });
    });
    GA.register('pp_ol_ting', function (vol) { this.tone({ type: 'sine', freq: 1568, dur: 0.8, gain: 0.07 * vol }); });
    GA.register('pp_ol_rumble', function (vol) { this.noise({ filter: 'lowpass', freq: 130, freqEnd: 70, dur: 1.8, gain: 0.2 * vol }); });
    GA.register('pp_ol_bleat', function (vol) {
      for (var i = 0; i < 5; i++) this.later(i * 55, function () { this.tone({ type: 'sawtooth', freq: 410, freqEnd: 370, dur: 0.05, gain: 0.035 * vol }); });
    });
  }

  // ======================================================= moving scenery
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, hash = Rigs.hash, wander = Rigs.wander;
    var clamp = Rigs.clamp, approach = Rigs.approach;
    var PP = global.PPRigs || {};
    /* Somebody in a scene: one of the map's mannequins. */
    function person(pen, f, o) { return PP.person ? PP.person(pen, f, o) : null; }
    function MQ() { return global.Mannequin; }
    function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
    function seg(t, a, b) { return clamp((t - a) / (b - a), 0, 1); }
    function lerp(a, b, k) { return a + (b - a) * k; }
    function mix(a, b, k) { return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; }
    function heard(ctx, p, far) {
      var v = ctx && ctx.viewer ? ctx.viewer() : null, e = v && v.eye;
      return !!(e && Math.hypot(e[0] - p[0], e[1] - p[1], e[2] - p[2]) < far);
    }
    function sound(ctx, name, p, vol, far) { if (ctx && ctx.sound && heard(ctx, p, far || 70)) ctx.sound(name, p, vol || 1); }
    /* Calls ``fn`` once each time the count ``n`` of something goes up. */
    function beat(held, n, fn) { if (held.n !== undefined && n !== held.n) fn(n); held.n = n; }
    function glowing(c, a) { return { m: 'neon', a: a === undefined ? 1 : a }; }
    /* A laurel wreath, for a mannequin's head. */
    function laurel(pen, top) {
      for (var k = 0; k < 10; k++) {
        var a = k / 10 * TAU;
        pen.part(top, 'box', [Math.sin(a) * 0.9, -0.34, Math.cos(a) * 0.9], [0.5, 0.26, 0.16], k % 2 ? '#3f9c42' : GOLD, { ry: a + Math.PI / 2, rz: 0.4 });
      }
    }
    function crested(pen, top) {
      pen.part(top, 'rbox', [0, -0.5, -0.05], [1.66, 1.1, 1.6], GOLD, { m: 'metal' });
      pen.part(top, 'box', [0, -0.72, 0.78], [0.3, 0.8, 0.14], GOLD, { m: 'metal' });
      pen.part(top, 'ol_crest', [0, 0.5, -0.1], [0.4, 1.5, 2.0], '#d8382c');
    }

    // ------------------------------------------------ Atlas, and the sky he has
    /* Waist deep in cloud beyond the north bank, the heavens on his back:
       a globe of night with the constellations pricked out on it, turning. */
    Rigs.register('olympus_atlas', function (spec) {
      var stars = [], lines = [], k, j;
      for (k = 0; k < 9; k++) {                          // nine figures of five or six stars
        var lon = k / 9 * TAU + hash(k) * 0.3, lat = (hash(k + 20) - 0.5) * 1.7, was = null;
        for (j = 0; j < 6; j++) {
          var a = lon + (hash(k * 7 + j) - 0.5) * 0.62, b = lat + (hash(k * 11 + j + 3) - 0.5) * 0.62;
          var p = [Math.cos(b) * Math.sin(a), Math.sin(b), Math.cos(b) * Math.cos(a)];
          stars.push([p, 1.1 + hash(k * 3 + j) * 1.5]);
          if (was) lines.push([was, p]);
          was = p;
        }
      }
      for (k = 0; k < 60; k++) {
        var z = hash(k + 300) * 2 - 1, th = hash(k + 400) * TAU, q = Math.sqrt(1 - z * z);
        stars.push([[q * Math.cos(th), z, q * Math.sin(th)], 0.7]);
      }
      var STONE = '#efe2c6', DARK = '#d9c49c';
      return {
        radius: 220,
        draw: function (pen, t) {
          var breath = Math.sin(t * 0.55) * 1.6, f = child(frame(spec.p, 0, 1), [0, breath, 0]);
          // the man: hips in the cloud, a broad back bent under it, both arms up
          var trunk = child(f, [0, 0, 0], 0.34, 0, 0);
          pen.part(trunk, 'rbox', [0, 14, 0], [52, 34, 30], DARK);
          pen.part(trunk, 'rbox', [0, 44, 2], [66, 40, 34], STONE);
          [-1, 1].forEach(function (s) {
            pen.part(trunk, 'rbox', [s * 15, 49, 18], [27, 20, 8], '#f8edd6');
            pen.part(trunk, 'rbox', [s * 8.4, 28, 17], [14, 8, 5], '#f8edd6');
            pen.part(trunk, 'rbox', [s * 8.4, 18, 16.4], [14, 8, 5], '#f8edd6');
          });
          pen.part(trunk, 'box', [0, 2, 0], [55, 7, 33], GOLD, { m: 'metal' });
          pen.part(trunk, 'disc', [0, 2, 17], [10, 10, 2], GOLD, { m: 'metal' });
          var head = child(trunk, [0, 66, 12], 0.1, Math.sin(t * 0.13) * 0.3, 0);
          pen.part(head, 'rbox', [0, 8, 2], [21, 22, 20], STONE);
          for (var c = 0; c < 9; c++) pen.part(head, 'rbox', [(c % 5 - 2) * 4.9, 19 - (c > 4 ? 4 : 0), c > 4 ? -6 : 2], [7.4, 7, 9], c % 2 ? '#c9973a' : '#dcae50');
          for (c = 0; c < 5; c++) pen.part(head, 'rbox', [(c - 2) * 4.3, -4 - (2 - Math.abs(c - 2)) * 2.4, 9], [5, 11, 8], c % 2 ? '#c9973a' : '#dcae50');
          pen.part(head, 'box', [0, 11, 12.2], [15, 2.4, 1.6], '#c9973a');
          var ball = point(f, [0, 124, 8]), R = 50;
          [-1, 1].forEach(function (s) {
            var sh = point(trunk, [s * 32, 56, 0]), hand = [ball[0] + s * 41, ball[1] - 20, ball[2] + 12], elbow = [ball[0] + s * 62, lerp(sh[1], hand[1], 0.35), ball[2] + 14];
            pen.part(frame(sh, 0, 1), 'sph', [0, 0, 0], [24, 24, 24], GOLD, { m: 'metal' });
            pen.rod(sh, elbow, 17, STONE, null, 'rbox');
            pen.rod(elbow, hand, 14, STONE, null, 'rbox');
            pen.part(frame(elbow, 0, 1), 'sph', [0, 0, 0], [18, 18, 18], STONE);
            pen.part(frame(hand, 0, 1), 'rbox', [-s * 2, 3, 0], [12, 16, 18], '#f8edd6');
            pen.rod([lerp(elbow[0], hand[0], 0.5), lerp(elbow[1], hand[1], 0.5) - 3, elbow[2]], [lerp(elbow[0], hand[0], 0.7), lerp(elbow[1], hand[1], 0.7), elbow[2]], 16.4, GOLD, { m: 'metal' }, 'rbox');
          });
          // the sky
          var sky = child(frame(ball, t * 0.06, 1), [0, 0, 0], 0.41, 0, 0);
          pen.part(sky, 'sph', [0, 0, 0], [R * 2, R * 2, R * 2], '#16306e');
          for (k = 0; k < stars.length; k++) {
            var s = stars[k], w = s[1] * (0.8 + 0.3 * Math.sin(t * 1.7 + k * 2.1)) * 1.7;
            pen.part(sky, 'box', [s[0][0] * R * 1.005, s[0][1] * R * 1.005, s[0][2] * R * 1.005], [w, w, w], k < 54 ? '#fff0b0' : '#cfe0ff', { m: 'neon', rx: 0.7, rz: 0.7 });
          }
          for (k = 0; k < lines.length; k++) {
            var A = point(sky, [lines[k][0][0] * R * 1.01, lines[k][0][1] * R * 1.01, lines[k][0][2] * R * 1.01]), B = point(sky, [lines[k][1][0] * R * 1.01, lines[k][1][1] * R * 1.01, lines[k][1][2] * R * 1.01]);
            pen.rod(A, B, 0.55, '#8ac8ff', { m: 'neon' }, 'box');
          }
          pen.part(sky, 'torus', [0, 0, 0], [R * 2.34, 14, R * 2.34], GOLD, { m: 'metal' });
          pen.part(frame(ball, 0, 1), 'torus', [0, 0, 0], [R * 2.5, 14, R * 2.5], '#d99f20', { m: 'metal', rx: Math.PI / 2, rz: 0.4 });
        }
      };
    });

    // -------------------------------------------------------------- Sisyphus
    /* Up the hill, one shoulder to it; nearly there; down it goes; and after
       it he walks.  ``a_p`` the foot of the path, ``c_p`` the top. */
    Rigs.register('olympus_sisyphus', function (spec) {
      var a = spec.a_p, c = spec.c_p, UP = 62, ROLL = 7, DOWN = 30, ALL = UP + ROLL + DOWN + 3, S = 3.6, R = 10.5;
      var run = Math.hypot(c[0] - a[0], c[2] - a[2]), long = Math.hypot(run, c[1] - a[1]), yaw = Math.atan2(c[0] - a[0], c[2] - a[2]), tilt = Math.atan2(c[1] - a[1], run);
      return {
        radius: 160,
        draw: function (pen, t) {
          var k = t % ALL, M = MQ();
          if (!M) return;
          var up, ball, him, pushing = k < UP;
          if (pushing) { up = k / UP; up = up - 0.012 * Math.max(0, Math.sin(k * 1.1)); ball = him = up; }
          else {
            var r = smooth(seg(k, UP + 1.2, UP + 1.2 + ROLL));
            ball = 1 - r * r * 1.0;
            him = 1 - seg(k, UP + 4, UP + 4 + DOWN) * 1.0;
          }
          var at = mix(a, c, Math.max(0, ball)), g = frame([at[0], at[1] + R, at[2]], yaw, 1);
          var b = child(g, [0, 0, 0], ball * long / R * (1), 0, 0);
          pen.part(b, 'sph', [0, 0, 0], [R * 2, R * 2, R * 2], '#a89a8c');
          [[0.7, 0.5, 0.4], [-0.6, 0.6, -0.3], [0.2, -0.8, 0.5], [-0.4, -0.3, 0.8], [0.3, 0.1, -0.9], [-0.9, -0.2, -0.2]].forEach(function (q, i) {
            pen.part(b, 'rbox', [q[0] * R * 0.86, q[1] * R * 0.86, q[2] * R * 0.86], [7, 5, 6], i % 2 ? '#8f8276' : '#bdb0a0', { rx: i, ry: i * 2 });
          });
          var behind = pushing ? (R + 2.6 * S * 0.52) / long : 0, hp = mix(a, c, Math.max(0, him - behind));
          var body = frame(hp, pushing ? yaw : (k < UP + 4 ? yaw : yaw + Math.PI), S), pose;
          if (pushing) pose = M.merge(M.walk(him * long / S, 0.42), { lean: 0.62 + tilt * 0.3, aimL: [1.0, 2.7, 1.4], aimR: [-1.0, 2.7, 1.4], nod: 0.35 });
          else if (k < UP + 4) pose = M.merge(M.idle(t, 3), { la: -2.6, ra: -2.6, lx: 0.5, rx: 0.5, nod: -0.2, hipTurn: 0 });
          else pose = M.merge(M.walk((1 - him) * long / S, 0.5), { nod: 0.45, lean: 0.12 });
          pose.hat = laurel;
          person(pen, body, pose);
        }
      };
    });

    // ------------------------------------------------- people up in the air
    /* Now and then somebody falls past, feathers after them. */
    Rigs.register('olympus_icarus', function (spec) {
      var EVERY = 46, FALL = 8.5;
      return {
        at: spec.p, radius: 420,
        draw: function (pen, t) {
          var n = Math.floor(t / EVERY), k = t - n * EVERY, M = MQ();
          if (k > FALL + 5 || !M) return;
          var turnAt = hash(n) * TAU, r = 215 + hash(n + 9) * 60, x = spec.p[0] + Math.sin(turnAt) * r, z = spec.p[2] + Math.cos(turnAt) * r;
          var u = k / FALL, y = spec.p[1] + 190 - 300 * u * (0.45 + 0.55 * u), drift = 46 * u;
          var px = x + Math.cos(turnAt) * drift, pz = z - Math.sin(turnAt) * drift;
          for (var i = 0; i < 16; i++) {                            // the feathers take their time
            var born = i * 0.42, age = k - born;
            if (age < 0) continue;
            var bu = born / FALL, by = spec.p[1] + 190 - 300 * bu * (0.45 + 0.55 * bu);
            var fx = x + Math.cos(turnAt) * 46 * bu + Math.sin(age * 2 + i) * 5, fz = z - Math.sin(turnAt) * 46 * bu + Math.cos(age * 1.7 + i) * 4;
            pen.part(frame([fx, by - age * 7, fz], age * 2 + i, 1), 'box', [0, 0, 0], [1.1, 0.16, 3.4], '#ffffff', { rx: Math.sin(age * 3) * 0.7, a: clamp(1.4 - age / 9, 0, 1) });
          }
          if (u > 1) return;
          var f = child(frame([px, y, pz], turnAt + t * 1.1, 2.6), [0, 0, 0], 2.5 + Math.sin(t * 2) * 0.4, 0, Math.sin(t * 1.6) * 0.6);
          person(pen, f, { la: -2.4 + Math.sin(t * 9) * 0.5, ra: -2.4 - Math.sin(t * 9) * 0.5, lx: 0.7, rx: 0.7, ll: Math.sin(t * 8) * 0.6, rl: -Math.sin(t * 8) * 0.6, lk: 0.5, rk: 0.5 });
          [-1, 1].forEach(function (s) {
            var w = child(f, [s * 1.6, 3.9, -0.7], 0, 0, s * (0.5 + Math.sin(t * 11) * 0.5));
            for (var j = 0; j < 4; j++) pen.part(w, 'box', [s * (1.0 + j * 0.9), -0.5 - j * 0.35, 0], [0.8, 2.6 - j * 0.35, 0.16], j % 2 ? '#ffffff' : '#f4e6c8');
          });
        }
      };
    });

    /* Helios on his rounds: the sun itself, behind four horses, low across the
       south; then a minute's peace while he goes round the back. */
    Rigs.register('olympus_chariot', function (spec) {
      var LAP = 96, OVER = 62;
      function horse(pen, f, t, n) {
        var run = t * 9 + n * 1.3, c = '#fff6dc', rock = Math.sin(run) * 0.12;
        var b = child(f, [0, Math.abs(Math.sin(run)) * 0.5, 0], rock, 0, 0);
        pen.part(b, 'box', [0, 3.2, 0], [1.5, 1.7, 4.2], c);
        pen.part(b, 'box', [0, 4.6, 2.2], [0.9, 2.4, 1.2], c, { rx: 0.6 });
        pen.part(b, 'box', [0, 5.6, 3.3], [0.9, 0.9, 1.9], c, { rx: 0.25 });
        pen.part(b, 'box', [0, 5.1, 1.5], [0.3, 2.4, 0.9], '#ffb43a', { rx: 0.6, m: 'neon' });
        pen.part(b, 'box', [0, 3.4, -2.8], [0.5, 0.6, 2.0], '#ffb43a', { rx: 0.5, m: 'neon' });
        [[-0.5, 1.6, 0], [0.5, 1.6, 0.5], [-0.5, -1.6, Math.PI], [0.5, -1.6, Math.PI + 0.5]].forEach(function (l) {
          var q = child(b, [l[0], 2.6, l[1]], Math.sin(run + l[2]) * 0.9, 0, 0);
          pen.part(q, 'box', [0, -1.2, 0], [0.5, 2.6, 0.6], c);
        });
      }
      return {
        at: spec.p, radius: 560,
        draw: function (pen, t) {
          var k = (t % LAP) / OVER, M = MQ();
          if (k > 1) return;
          var a = lerp(1.25, -1.25, k), r = 470, x = spec.p[0] + Math.sin(a) * r, z = spec.p[2] + Math.cos(a) * r, y = spec.p[1] + 64 + Math.sin(k * Math.PI) * 120;
          var climb = Math.cos(k * Math.PI) * 0.35, f = child(frame([x, y, z], a - Math.PI / 2, 4.4), [0, 0, 0], -climb, 0, 0);
          pen.part(frame([x, y + 15, z], a, 1), 'sph', [0, 0, 0], [30, 30, 30], '#ffe9a0', { m: 'neon' });
          pen.part(frame([x, y + 15, z], a, 1), 'sph', [0, 0, 0], [42, 42, 42], '#ffd060', { m: 'neon', a: 0.25 });
          for (var i = 0; i < 12; i++) {
            var q = child(frame([x, y + 15, z], a, 1), [0, 0, 0], 0, 0, i / 12 * TAU + t * 0.2);
            pen.part(q, 'box', [0, 28 + 2 * Math.sin(t * 3 + i), 0], [2.2, 9, 1], '#ffc23a', { m: 'neon', a: 0.8 });
          }
          for (i = 0; i < 4; i++) horse(pen, child(f, [(i - 1.5) * 2.4, 0, 9 + (i % 2)]), t, i);
          pen.part(f, 'box', [0, 1.6, 0], [4.4, 0.5, 4.4], GOLD, { m: 'metal' });
          pen.part(f, 'box', [0, 3.0, 2.0], [4.4, 2.8, 0.5], '#e0402e');
          [-1, 1].forEach(function (s) {
            pen.part(f, 'box', [s * 2.1, 2.6, 0.2], [0.4, 2.0, 3.6], '#e0402e');
            pen.part(child(f, [s * 2.7, 1.5, -0.4], t * 8, 0, 0), 'ol_wheel', [0, 0, 0], [3.4, 3.4, 0.5], GOLD, { ry: Math.PI / 2, m: 'metal' });
            pen.rod(point(f, [s * 0.9, 4.6, 1.2]), point(f, [s * 3.0, 4.6, 9]), 0.5, GOLD);
          });
          if (M) person(pen, child(f, [0, 1.9, -0.4]), { aimL: [0.7, 1.9, 1.7], aimR: [-0.7, 1.9, 1.7], lean: 0.18, hat: laurel, t: t });
        }
      };
    });

    // ------------------------------------------------- a storm of one's own
    Rigs.register('olympus_storm', function (spec, ctx) {
      var top = spec.h || 30, held = {}, puffs = [];
      for (var k = 0; k < 9; k++) puffs.push([Math.sin(k * 2.4) * (4 + k * 2.3), hash(k) * 5, Math.cos(k * 2.4) * (3 + k * 2.0), 16 + hash(k + 5) * 12]);
      return {
        radius: 90,
        draw: function (pen, t) {
          var n = Math.floor(t / 4.7), k = (t / 4.7 - n) * 4.7, strike = k < 0.34, flash = strike && (k < 0.1 || k > 0.17);
          var f = frame([spec.p[0], spec.p[1] + top, spec.p[2]], t * 0.05, 1);
          for (var i = 0; i < puffs.length; i++) {
            var p = puffs[i], w = p[3];
            pen.part(f, 'ol_puff' + (1 + i % 3), [p[0], p[1] + Math.sin(t * 0.5 + i) * 0.8, p[2]], [w * 1.5, w * 0.6, w], flash ? '#eef2ff' : (i % 3 ? '#6a74a0' : '#4f5a88'), flash ? { m: 'neon' } : { ry: i });
          }
          if (strike) {                                 // to one of the temple's four corners, or the chair
            var to = [[-22, 13], [22, 13], [22, -13], [-22, -13], [0, 0]][Math.floor(hash(n) * 5)], x = spec.p[0], y = spec.p[1] + top, z = spec.p[2];
            var ex = spec.p[0] + to[0], ey = spec.p[1] + (to[0] ? 2 : -12), ez = spec.p[2] + to[1] * 1.6, was = [x, y, z];
            for (i = 1; i <= 8; i++) {
              var u = i / 8, j = i < 8 ? 3.4 : 0, at = [lerp(x, ex, u) + (hash(n * 9 + i) - 0.5) * j * 2, lerp(y, ey, u), lerp(z, ez, u) + (hash(n * 13 + i) - 0.5) * j * 2];
              pen.rod(was, at, 0.9, '#fff6c0', { m: 'neon' }, 'box');
              pen.rod(was, at, 2.0, '#ffe14a', { m: 'neon', a: 0.35 }, 'box');
              was = at;
            }
            pen.part(frame(was, 0, 1), 'sph', [0, 0, 0], [6, 6, 6], '#fff6c0', { m: 'neon', a: 0.5 });
          }
          beat(held, n, function () { sound(ctx, 'pp_ol_thunder', spec.p, 0.8, 120); });
          // the arcs between the two pairs of coils
          (spec.arc_path || []).forEach(function (a, q, all) {
            if (q % 2 || pen.away(a) > 130) return;
            var b = all[q + 1], tick = Math.floor(t * 14) + q * 31, was = a;
            if (hash(Math.floor(t * 1.4) + q * 5) < 0.45) return;
            for (var i = 1; i <= 7; i++) {
              var u = i / 7, j = i < 7 ? 1.5 : 0, at = [lerp(a[0], b[0], u), lerp(a[1], b[1], u) + Math.sin(u * Math.PI) * 1.4 + (hash(tick + i) - 0.5) * j, lerp(a[2], b[2], u) + (hash(tick * 3 + i) - 0.5) * j];
              pen.rod(was, at, 0.2, '#c8f4ff', { m: 'neon' }, 'box');
              was = at;
            }
          });
        }
      };
    });

    /* Small clouds on their way across, through arches and over bridges. */
    Rigs.register('olympus_drift', function (spec) {
      var n = spec.n || 9, W = spec.w || 210, D = spec.d || 150;
      return {
        radius: 1e6,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var v = 1.6 + hash(i) * 1.8, u = (hash(i + 7) + t * v / (W * 2)) % 1, x = spec.p[0] - W + u * W * 2, z = spec.p[2] + (hash(i + 13) - 0.5) * 2 * D + Math.sin(t * 0.05 + i) * 9;
            var y = spec.p[1] + 24 + hash(i + 21) * 46, p = [x, y, z], w = 15 + hash(i + 3) * 16, fade = Math.min(1, Math.min(u, 1 - u) * 12);
            if (pen.away(p) < 16) continue;
            pen.part(frame(p, i * 1.3, 1), 'ol_puff' + (1 + i % 3), [0, 0, 0], [w * 1.5, w * 0.46, w * 0.8], i % 3 ? '#ffffff' : '#ffeef4', { a: 0.62 * fade });
          }
        }
      };
    });

    // ========================================================= on the Agora
    /* Nectar out of the goddess's bowl, in eight arcs, over and over. */
    Rigs.register('olympus_fountain', function (spec) {
      var c = spec.colour || '#ffc94a', r0 = spec.r0 || 4.6, r1 = spec.r1 || 7.6, drop = spec.drop || 5.4, arcs = spec.arcs || 8;
      return {
        radius: 30,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 190) return;
          var n = pen.away(spec.p) < 70 ? 7 : 4;
          for (var a = 0; a < arcs; a++) {
            var th = a / arcs * TAU + 0.2, s = Math.sin(th), q = Math.cos(th);
            for (var i = 0; i < n; i++) {
              var u = (t * 0.9 + i / n + a * 0.07) % 1, r = lerp(r0, r1, u), y = 1.5 * u - (drop + 1.5) * u * u, w = 0.62 - 0.2 * u;
              pen.part(frame([spec.p[0] + s * r, spec.p[1] + y, spec.p[2] + q * r], th, 1), 'box', [0, 0, 0], [w, w * 1.7, w], i % 3 ? c : '#fff0b8', { m: 'glass' });
            }
            var k = (t * 0.9 + a * 0.13) % 1;
            pen.part(frame([spec.p[0] + s * r1, spec.p[1] - drop + 0.1, spec.p[2] + q * r1], 0, 1), 'torus', [0, 0, 0], [0.6 + k * 2.4, 0.3, 0.6 + k * 2.4], '#fff6d8', { a: 0.7 * (1 - k) });
          }
        }
      };
    });

    /* The Trojan horse: somebody knocks, three times; then a hatch on its back
       lifts a hand's breadth and a helmet looks about. */
    Rigs.register('olympus_stowaway', function (spec, ctx) {
      var held = {}, ALL = 17;
      return {
        radius: 24,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 200) return;
          var n = Math.floor(t / ALL), k = t - n * ALL, up = smooth(seg(k, 4, 4.7)) * (1 - smooth(seg(k, 9.4, 9.7))), jolt = k < 0.7 ? Math.sin(k * 33) * 0.16 * (1 - k / 0.7) : 0;
          beat(held, n, function () { sound(ctx, 'pp_ol_knock', spec.p, 1, 60); });
          var f = frame([spec.p[0], spec.p[1] + jolt, spec.p[2]], spec.yaw || 0, 1);
          for (var i = 0; i < 4; i++) {
            if (k < 1.1) pen.part(f, 'box', [(i - 1.5) * 2.0, 1.2 + k * 3, 0], [0.22, 1.1, 0.22], '#fff6c8', { m: 'neon', a: 1 - k / 1.1, rz: -(i - 1.5) * 0.3 });
          }
          pen.part(child(f, [0, 0.1, -1.9], -up * 0.95, 0, 0), 'box', [0, 0.15, 1.9], [4.2, 0.3, 3.8], '#6a4224');
          pen.part(f, 'box', [0, 0.04, 0], [3.8, 0.08, 3.4], '#241a1c');
          if (up > 0.02) {
            var look = Math.sin(seg(k, 5, 9.2) * TAU * 1.5) * 1.1, top = child(f, [0, -2.3 + up * 2.6, 0.2], 0, look, 0);
            pen.part(top, 'rbox', [0, 0, 0], [1.46, 1.28, 1.4], '#e8d9b8');
            crested(pen, child(top, [0, 0.66, 0]));
            pen.rod(point(f, [1.3, -1.6, 0]), point(f, [1.3, -1.6 + up * 5, 0]), 0.16, '#9a6538');
            pen.part(f, 'cone', [1.3, -1.2 + up * 5, 0], [0.4, 1.1, 0.4], '#aab2bd', { m: 'metal' });
          }
        }
      };
    });

    /* The sword over the manager's chair, on its hair. */
    Rigs.register('olympus_sword', function (spec) {
      return {
        radius: 10,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 120) return;
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], Math.sin(t * 1.1) * 0.05, t * 0.5, Math.cos(t * 0.9) * 0.06);
          pen.part(f, 'cyl', [0, -1.0, 0], [0.05, 2.0, 0.05], '#fff6e2');
          pen.part(f, 'sph', [0, -2.1, 0], [0.42, 0.42, 0.42], '#d8382c');
          pen.part(f, 'cyl', [0, -2.7, 0], [0.26, 0.9, 0.26], '#6a4224');
          pen.part(f, 'box', [0, -3.2, 0], [1.5, 0.24, 0.36], GOLD, { m: 'metal' });
          pen.part(f, 'box', [0, -5.0, 0], [0.5, 3.4, 0.12], '#dfe8f0', { m: 'metal' });
          pen.part(f, 'box', [0, -6.9, 0], [0.35, 0.5, 0.11], '#dfe8f0', { m: 'metal', rz: Math.PI / 4 });
          if (PP.twinkle) PP.twinkle(pen, point(f, [0.1, -4.2 - (t % 3), 0.1]), t, 2, '#ffffff', 0.35);
        }
      };
    });

    /* Narcissus, not to be disturbed. */
    Rigs.register('olympus_narcissus', function (spec) {
      return {
        radius: 10,
        draw: function (pen, t) {
          var M = MQ();
          if (!M || pen.away(spec.p) > 120) return;
          var f = frame(spec.p, spec.yaw || 0, 1), lean = 0.72 + Math.sin(t * 0.5) * 0.08;
          person(pen, f, { sit: 'ground', lean: lean, aimL: [0.8, 2.3, 1.3], aimR: [-0.9, 0.3, 1.5], nod: 0.5 + Math.sin(t * 0.4) * 0.05, tilt: Math.sin(t * 0.3) * 0.18, hat: laurel, t: t });
          for (var i = 0; i < 4; i++) {
            var k = (t * 0.22 + i / 4) % 1;
            pen.part(child(f, [Math.sin(i * 2 + t * 0.6) * 0.7, 4.0 + k * 3.4, 2.3 + Math.cos(i) * 0.5], 0, Math.sin(t + i) * 0.5, 0), 'heart', [0, 0, 0], [0.62, 0.62, 0.2], '#f58fb6', { m: 'neon', a: 1 - k });
          }
        }
      };
    });

    // ========================================================== in the Heap
    /* Lyres and harps nobody is playing: the strings shiver, the notes get up
       and go.  ``at_path`` [x, y, z] of each. */
    Rigs.register('olympus_strings', function (spec, ctx) {
      var at = spec.at_path || [], held = at.map(function () { return {}; }), CO = ['#ffe27a', '#8ae8ff', '#f58fb6', '#b27aff'];
      return {
        radius: 1e5,
        draw: function (pen, t) {
          at.forEach(function (p, q) {
            if (pen.away(p) > 90) return;
            var n = Math.floor((t + q * 1.9) / 2.3);
            beat(held[q], n, function () { if (hash(n + q * 3) < 0.55) sound(ctx, 'pp_ol_lyre' + Math.floor(hash(n * 3 + q) * 4), p, 0.5, 46); });
            for (var i = 0; i < 3; i++) {
              var k = ((t + q * 1.9) / 4.6 + i / 3) % 1, a = i * 2.1 + q + Math.floor((t + q * 1.9) / 4.6 + i / 3);
              var f = child(frame([p[0] + Math.sin(a + k * 2) * (0.5 + k * 1.6), p[1] + k * 5.4, p[2] + Math.cos(a + k * 2) * (0.5 + k * 1.6)], Math.sin(t + i) * 0.7, 1), [0, 0, 0], 0, 0, Math.sin(t * 2 + i) * 0.2), c = CO[(i + q) % 4], o = { m: 'neon', a: 1 - k * k };
              pen.part(f, 'box', [-0.16, 0, 0], [0.42, 0.3, 0.14], c, { m: 'neon', a: o.a, rz: 0.35 });
              pen.part(f, 'box', [0.05, 0.5, 0], [0.09, 1.1, 0.1], c, o);
              pen.part(f, 'box', [0.24, 0.92, 0], [0.44, 0.22, 0.1], c, { m: 'neon', a: o.a, rz: -0.5 });
            }
          });
        }
      };
    });

    /* The Fates' loom at work: the heddles up and down, the shuttle across, a
       weaver treading; and her sister, with the scissors, deciding. */
    Rigs.register('olympus_loom', function (spec) {
      return {
        radius: 24,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 110) return;
          var f = frame(spec.p, spec.yaw || 0, 1), k = (t * 0.55) % 1, way = Math.floor(t * 0.55) % 2, M = MQ();
          for (var i = 0; i < 13; i++) {
            var x = -6.6 + i * 1.1, lift = (i % 2 ? 1 : -1) * (way ? 1 : -1) * 0.22;
            pen.part(f, 'box', [x, 8.5, lift], [0.08, 4.0, 0.08], i % 3 ? '#fbf4e2' : GOLD);
          }
          pen.part(f, 'box', [0, 9.2 + (way ? 0.5 : -0.1), 0.3], [14.6, 0.34, 0.3], '#9a6538');
          pen.part(f, 'box', [0, 7.0 + 0.5 * Math.abs(Math.sin(t * 1.73)), 0.4], [14.4, 0.5, 0.24], '#c89458');
          var sx = lerp(-7.4, 7.4, way ? 1 - smooth(k) : smooth(k));
          pen.part(f, 'rbox', [sx, 7.9, 0.1], [1.7, 0.36, 0.44], '#d8382c');
          pen.rod(point(f, [sx, 7.9, 0.1]), point(f, [way ? 7.4 : -7.4, 7.4, 0]), 0.07, '#d8382c');
          if (!M) return;
          var w = child(f, [0, 0, 3.4], 0, Math.PI, 0);
          person(pen, w, M.merge(M.idle(t, 1), { aimL: [1.1, 2.7 + Math.sin(t * 1.73) * 0.25, 1.6], aimR: [-1.1, 2.7 - Math.sin(t * 1.73) * 0.25, 1.6], ll: -0.12 + 0.12 * Math.sin(t * 3.4), hat: 'tiara' }));
          var s = frame(point(f, [7.2, 0, 13.4]), (spec.yaw || 0) + Math.PI / 2, 1), snip = Math.max(0, Math.sin(t * 2.2)) * 0.35;
          person(pen, s, M.merge(M.idle(t, 4), { aimR: [-0.7, 2.3, 1.7], aimL: [0.9, 2.6, 1.4], nod: 0.2, hat: 'tiara', hold: function (pn, h) {
            [-1, 1].forEach(function (e) { pn.part(child(h, [0, 0.1, 0.3], 0, 0, e * (0.12 + snip)), 'box', [0, 0.9, 0], [0.16, 1.9, 0.08], '#cfd6de', { m: 'metal' }); });
          } }));
        }
      };
    });

    /* Hypnos's sheep, over the fence, one after another; and what they do to you. */
    Rigs.register('olympus_sheep', function (spec, ctx) {
      var F = global.Fauna, held = {}, flock = [];
      return {
        radius: 30, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 100) return;
          if (F) {
            for (var i = 0; i < 3; i++) {
              var k = ((t / 7.2) + i / 3) % 1, x = lerp(-7.6, 7.6, k), j = seg(k, 0.37, 0.63), y = Math.sin(j * Math.PI) * 4.3 + 0.7 * (1 - Math.abs(j * 2 - 1)) * 0;
              var fade = Math.min(1, k * 9, (1 - k) * 9), p = [spec.p[0] + x, spec.p[1] + 0.75 + y, spec.p[2] + Math.sin(i * 2.1) * 0.5];
              var s = flock[i] || (flock[i] = { A: F.quad('sheep', i + 2, { scale: 0.62 }), S: F.state(p, Math.PI / 2, i), t: t });
              if (fade < 0.2) { s.S = F.state(p, Math.PI / 2, i); s.t = t; continue; }
              F.drive(s.A, s.S, p, Math.min(0.1, Math.max(0.001, t - s.t)), t);
              s.t = t;
              F.draw(pen, s.A, s.S, t, F.lod(pen, p));
            }
            beat(held, Math.floor(t / 2.4), function (n) { if (n % 3 === 0) sound(ctx, 'pp_ol_bleat', spec.p, 0.5, 34); });
          }
        }
      };
    });
    Rigs.register('olympus_zzz', function (spec) {
      var at = spec.at_path || [];
      return {
        radius: 1e5,
        draw: function (pen, t) {
          at.forEach(function (p, q) {
            if (pen.away(p) > 90) return;
            for (var i = 0; i < 3; i++) {
              var k = (t * 0.2 + i / 3 + q * 0.17) % 1, s = 0.7 + k * 1.3;
              pen.part(child(frame([p[0] + Math.sin(k * 5 + q) * 0.7 + k, p[1] + k * 4.6, p[2]], Math.sin(t * 0.6 + q) * 0.6, 1), [0, 0, 0], 0, 0, Math.sin(k * 7) * 0.25), 'ol_g_Z', [0, 0, 0], [s * 0.8, s, 0.2], '#b8a8ff', { m: 'neon', a: Math.min(1, k * 6) * (1 - k) });
            }
          });
        }
      };
    });

    /* Owls on the scroll cases: a head all the way round, a blink; and one
       that goes from case to case. */
    Rigs.register('olympus_owls', function (spec) {
      var at = spec.at_path || [];
      function owl(pen, f, t, seed, flap) {
        var c = seed % 2 ? '#8a6a4a' : '#b89468', turn = Math.round(wander(t * 0.35, seed * 5)) * 1.1 + wander(t * 0.9, seed) * 0.25, blink = (t + seed * 1.7) % 4.3 < 0.16 ? 0.15 : 1;
        pen.part(f, 'box', [0, 1.1, 0], [1.3, 1.9, 1.1], c);
        pen.part(f, 'box', [0, 1.05, 0.5], [0.95, 1.5, 0.2], '#f0e0c0');
        var h = child(f, [0, 2.3, 0], 0, turn, 0);
        pen.part(h, 'box', [0, 0.1, 0], [1.4, 1.0, 1.1], c);
        [-1, 1].forEach(function (s) {
          pen.part(h, 'box', [s * 0.34, 0.12, 0.56], [0.54, 0.54 * blink, 0.1], '#ffe27a', { m: 'neon' });
          pen.part(h, 'box', [s * 0.34, 0.12, 0.62], [0.2, 0.3 * blink, 0.08], '#241a1c');
          pen.part(h, 'box', [s * 0.5, 0.74, 0], [0.24, 0.4, 0.3], c, { rz: -s * 0.3 });
          if (flap === undefined) pen.part(f, 'box', [s * 0.72, 1.1, -0.1], [0.2, 1.6, 0.9], '#6a5038');
          else pen.part(child(f, [s * 0.6, 1.6, 0], 0, 0, s * Math.sin(flap) * 0.8), 'box', [s * 1.3, 0, 0], [2.6, 0.16, 1.3], '#6a5038');
          pen.part(f, 'box', [s * 0.3, 0.08, 0.3], [0.34, 0.16, 0.5], '#e8a83a');
        });
        pen.part(h, 'box', [0, -0.1, 0.62], [0.2, 0.3, 0.2], '#e8a83a');
      }
      return {
        radius: 1e5, blocks: true,
        draw: function (pen, t) {
          if (!at.length || pen.away(at[0]) > 110) return;
          for (var i = 0; i + 1 < at.length; i++) owl(pen, frame(at[i], spec.yaw || 0, 1), t, i);
          // the one that moves: a stop, a flight, a stop
          var n = at.length, LEG = 9, k = t / LEG, j = Math.floor(k), u = seg(k - j, 0.66, 1), a = at[(j * 2) % n], b = at[(j * 2 + 2) % n];
          var e = smooth(u), p = mix(a, b, e);
          p = [p[0], p[1] + Math.sin(e * Math.PI) * 3.2 + 0.02, p[2] + (u > 0 ? 0 : 1.5)];
          owl(pen, frame(p, u > 0 ? Math.atan2(b[0] - a[0], b[2] - a[2]) : 0.4, 1), t, 7, u > 0 && u < 1 ? t * 15 : undefined);
        }
      };
    });

    // ========================================================== the theatre
    /* A god, let down at the end of the play on a cloud, and up again. */
    Rigs.register('olympus_crane', function (spec) {
      var ALL = 26;
      return {
        radius: 40,
        draw: function (pen, t) {
          var M = MQ(), k = (t % ALL) / ALL, d = spec.drop || 25, y = k < 0.3 ? smooth(k / 0.3) : (k < 0.62 ? 1 : 1 - smooth((k - 0.62) / 0.3));
          y = lerp(4, d, clamp(y, 0, 1));
          var swing = Math.sin(t * 1.3) * 0.04, f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, 0], 0, 0, swing), c = child(f, [0, -y, 0]);
          pen.rod(spec.p, c.p, 0.18, '#d8b070');
          [-1, 1].forEach(function (s) { pen.rod(c.p, point(c, [s * 2.6, -5.6, 0]), 0.14, '#d8b070'); });
          pen.part(c, 'box', [0, -5.7, 0], [6.4, 0.3, 3.0], '#9a6538');
          pen.part(c, 'ol_puff1', [0, -5.9, 0.4], [8.4, 2.6, 4.6], '#ffffff', { m: 'glass' });
          pen.part(c, 'ol_puff2', [-2.4, -6.6, 0.2], [5.0, 2.0, 3.8], '#f4f8ff', { m: 'glass' });
          for (var i = 0; i < 9; i++) {
            var q = child(c, [0, -1.0, -1.2], 0, 0, i / 9 * TAU + t * 0.3);
            pen.part(q, 'box', [0, 2.6 + 0.2 * Math.sin(t * 4 + i), 0], [0.5, 1.5, 0.12], GOLD, { m: 'neon' });
          }
          if (M) person(pen, child(c, [0, -5.5, 0]), M.merge(M.wave(t, k > 0.3 && k < 0.62 ? 1 : -1), { hat: 'crown', wear: [{ k: 'cape', c: '#8a45b8' }], t: t }));
        }
      };
    });

    /* Two who have been rehearsing since it opened. */
    Rigs.register('olympus_players', function (spec) {
      return {
        radius: 16,
        draw: function (pen, t) {
          var M = MQ();
          if (!M || pen.away(spec.p) > 130) return;
          var k = (t % 12) / 12, turn = k < 0.5;
          var a = frame([spec.p[0], spec.p[1], spec.p[2] - 6], (spec.yaw || 0) + 0.5, 1), b = frame([spec.p[0], spec.p[1], spec.p[2] + 6], (spec.yaw || 0) - 0.5, 1);
          person(pen, a, M.merge(turn ? M.talk(t, 2, 1) : M.idle(t, 2), { ra: turn ? -2.0 + Math.sin(t * 1.6) * 0.5 : 0, hat: 'crown', wear: [{ k: 'cape', c: '#1c62c0' }] }));
          person(pen, b, M.merge(turn ? M.idle(t, 5) : M.talk(t, 5, -1), { la: turn ? 0 : -2.2 + Math.sin(t * 1.9) * 0.4, lean: turn ? 0 : 0.25, hat: crested }));
        }
      };
    });

    // ================================================= Hermes', and the Agora's sky
    /* Parcels along the belt, through the flap in the wall. */
    Rigs.register('olympus_belt', function (spec) {
      var C = ['#74bdf4', GOLD, '#f58fb6', '#9ae0a8'];
      return {
        radius: 24,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 110) return;
          var L = spec.long || 14.6, n = 5;
          for (var i = 0; i < n; i++) {
            var k = ((t * 0.07) + i / n) % 1, z = L / 2 - k * L, drop = k > 0.97 ? (k - 0.97) * 40 : 0, f = frame([spec.p[0], spec.p[1] - drop, spec.p[2] + z], (hash(i) - 0.5) * 0.4, 1), c = C[i % 4];
            pen.part(f, 'box', [0, 0.55, 0], [1.9, 1.1, 1.5], c);
            pen.part(f, 'box', [0, 1.14, 0], [2.0, 0.26, 1.6], '#ffffff');
            pen.part(child(f, [1.0, 0.9, 0], 0, 0, -0.5 + Math.sin(t * 9 + i) * 0.4), 'box', [0.5, 0.2, 0], [1.1, 0.1, 0.6], '#ffffff');
            pen.part(child(f, [-1.0, 0.9, 0], 0, 0, 0.5 - Math.sin(t * 9 + i) * 0.4), 'box', [-0.5, 0.2, 0], [1.1, 0.1, 0.6], '#ffffff');
          }
          for (i = 0; i < 7; i++) pen.part(frame([spec.p[0], spec.p[1] - 0.12, spec.p[2] + L / 2 - ((t * 0.07 * L + i * L / 7) % L)], 0, 1), 'box', [0, 0.16, 0], [2.7, 0.06, 0.2], '#4c4f58');
        }
      };
    });

    /* Sandals trying themselves out round the shop. */
    Rigs.register('olympus_sandals', function (spec) {
      var n = spec.n || 4, w = spec.w || 14, d = spec.d || 7;
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 120) return;
          for (var i = 0; i < n; i++) {
            var s = t * (0.35 + i * 0.05) + i * 1.9, x = Math.sin(s) * w, z = Math.sin(s * 1.7 + i) * d, y = Math.sin(s * 2.3 + i) * 1.6 + i * 0.7, dx = Math.cos(s) * w, dz = Math.cos(s * 1.7 + i) * 1.7 * d;
            var f = child(frame([spec.p[0] + x, spec.p[1] + y, spec.p[2] + z], Math.atan2(dx, dz), 1), [0, 0, 0], Math.sin(t * 3 + i) * 0.2, 0, 0);
            for (var q = -1; q <= 1; q += 2) {
              var g = child(f, [q * 0.5, 0, q * 0.3]);
              pen.part(g, 'box', [0, 0, 0], [0.62, 0.18, 1.7], '#9a6538');
              pen.part(g, 'box', [0, 0.34, 0.3], [0.72, 0.16, 0.24], GOLD);
              pen.part(g, 'box', [0, 0.34, -0.3], [0.72, 0.16, 0.24], GOLD);
              pen.part(child(g, [q * 0.36, 0.3, -0.6], 0, 0, q * (0.5 + Math.sin(t * 17 + i) * 0.7)), 'box', [q * 0.5, 0, 0], [1.0, 0.1, 0.6], '#ffffff');
            }
          }
        }
      };
    });

    /* Hermes' sign: a staff, two snakes going round it, a pair of wings. */
    Rigs.register('olympus_caduceus', function (spec) {
      return {
        radius: 24,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'cyl', [0, 6.5, 0], [0.8, 13, 0.8], GOLD, { m: 'metal' });
          pen.part(f, 'sph', [0, 13.6, 0], [2.2, 2.2, 2.2], GOLD, { m: 'metal' });
          for (var s = 0; s < 2; s++) {
            for (var i = 0; i < 20; i++) {
              var u = i / 19, a = u * TAU * 2 + s * Math.PI + t * 0.9, r = 2.5 * (1 - u * 0.55), w = 0.95 - 0.3 * Math.abs(u - 0.5);
              pen.part(f, 'sph', [Math.sin(a) * r, 1.6 + u * 9.6, Math.cos(a) * r], [w, w * 1.1, w], (i % 2 ? ['#2f9a4a', '#1c72d2'] : ['#5cbc4c', '#74bdf4'])[s]);
            }
            var b = TAU * 2 + s * Math.PI + t * 0.9, h = child(f, [Math.sin(b) * 1.5, 11.7, Math.cos(b) * 1.5], 0, b + 1.2, 0);
            pen.part(h, 'rbox', [0, 0, 0.3], [0.9, 0.7, 1.5], ['#2f9a4a', '#1c72d2'][s]);
            pen.part(h, 'box', [0, -0.1, 1.3], [0.1, 0.06, 0.8 * (Math.sin(t * 5 + s) > 0.2 ? 1 : 0.05)], '#d8382c');
          }
          [-1, 1].forEach(function (q) {
            var wing = child(f, [q * 0.6, 12.6, 0], 0, 0, q * (0.25 + Math.sin(t * 2.2) * 0.28));
            for (var j = 0; j < 5; j++) pen.part(wing, 'rbox', [q * (1.0 + j * 0.95), 0.2 - j * 0.28 + 0.3, 0], [1.1, 3.3 - j * 0.45, 0.5], j % 2 ? '#ffffff' : '#fff0c8');
          });
        }
      };
    });

    // =========================================================== the cellar
    /* NOW SERVING: a number that is a long way off yours.  And the queue. */
    var DIGIT = ['abcdef', 'bc', 'abged', 'abgcd', 'fgbc', 'afgcd', 'afgedc', 'abc', 'abcdefg', 'abcdfg'];
    var BAR = { a: [0, 1, 1], g: [0, 0, 1], d: [0, -1, 1], f: [-0.5, 0.5, 0], b: [0.5, 0.5, 0], e: [-0.5, -0.5, 0], c: [0.5, -0.5, 0] };
    Rigs.register('olympus_serving', function (spec, ctx) {
      var held = {};
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 120) return;
          var n = Math.floor(t / 7), s = String(((n % 9000) + 41)), f = frame(spec.p, spec.yaw || 0, 1), fresh = t / 7 - n < 0.1;
          beat(held, n, function () { sound(ctx, 'pp_ol_ting', spec.p, 0.7, 40); });
          while (s.length < 4) s = '0' + s;
          for (var i = 0; i < 4; i++) {
            DIGIT[+s[i]].split('').forEach(function (bar) {
              var b = BAR[bar];
              pen.part(f, 'box', [-1.35 + i * 0.9 + b[0] * 0.6, b[1] * 0.62, 0], b[2] ? [0.5, 0.15, 0.1] : [0.15, 0.5, 0.1], fresh ? '#ffffff' : '#ff5a3a', { m: 'neon' });
            });
          }
          // the souls: each with a ticket, shuffling along when the bell goes
          var line = spec.q_path || [];
          if (line.length < 2) return;
          for (i = 0; i < 9; i++) {
            var u = (i + smooth(seg(t / 7 - n, 0.02, 0.16))) / 9 * (line.length - 1), a = Math.min(line.length - 2, Math.floor(u)), p = mix(line[a], line[a + 1], u - a), nx = line[a + 1];
            var fade = Math.min(1, (i + 1) / 2, (9 - i) / 1.2), g = child(frame([p[0], p[1] + 0.5 + Math.sin(t * 1.3 + i * 1.7) * 0.25, p[2]], Math.atan2(nx[0] - line[a][0], nx[2] - line[a][2]) + Math.sin(t * 0.7 + i) * 0.25, 0.9), [0, 0, 0], 0, 0, Math.sin(t * 0.9 + i) * 0.05), c = i % 3 ? '#a8f4e4' : '#d8c8ff';
            pen.part(g, 'cone', [0, 1.9, 0], [2.7, 4.0, 2.2], c, { a: 0.42 * fade });
            pen.part(g, 'rbox', [0, 4.2, 0], [1.4, 1.5, 1.3], c, { a: 0.6 * fade });
            [-1, 1].forEach(function (q) { pen.part(g, 'box', [q * 0.3, 4.3, 0.66], [0.2, 0.34, 0.06], '#2c2454', { a: fade }); });
            pen.part(g, 'box', [0.9, 2.7, 0.9], [0.5, 0.7, 0.06], '#fbf4e2', { a: fade });
          }
        }
      };
    });

    /* Charon: one obol, no cards.  ``way_path``, and back again. */
    Rigs.register('olympus_charon', function (spec) {
      var stops = (spec.way_path || []).map(function (p) { return { p: p, dwell: 4 }; });
      return {
        radius: 60,
        draw: function (pen, t) {
          var M = MQ();
          if (stops.length < 2 || !PP.tour || pen.away(spec.p) > 170) return;
          var w = PP.tour(stops, t, 2.6), bob = Math.sin(t * 1.1) * 0.12, f = child(frame([w.p[0], w.p[1] + bob, w.p[2]], w.yaw, 1), [0, 0, 0], Math.sin(t * 0.8) * 0.02, 0, Math.sin(t * 1.2) * 0.03);
          pen.part(f, 'box', [0, 0.2, 0], [4.2, 0.5, 11], '#3a2a4a');
          [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 2.1, 0.9, 0], [0.4, 1.2, 11], '#4a3f86'); pen.part(f, 'box', [s * 1.1, 1.3, 5.9], [2.3, 0.9, 0.4], '#4a3f86', { ry: s * 0.5 }); });
          pen.part(f, 'box', [0, 0.9, -5.4], [4.2, 1.2, 0.4], '#4a3f86');
          pen.part(f, 'ol_horn', [0, 3.2, 6.6], [2.4, 3.6, 0.7], GOLD, { ry: -Math.PI / 2, m: 'metal' });
          pen.part(f, 'gem', [0, 3.2, 5.4], [0.9, 1.2, 0.9], '#66ffd0', { m: 'neon' });
          [-2.6, 0.2].forEach(function (z) { pen.part(f, 'box', [0, 1.0, z], [4.0, 0.25, 1.1], '#6a4ac8'); });
          if (!M) return;
          var push = Math.sin(t * 1.5), c = child(f, [0, 0.45, -3.9]);
          person(pen, c, { aimL: [0.9, 2.2 + push * 0.5, 1.3], aimR: [1.1, 1.0 + push * 0.5, 1.5], lean: 0.12 + push * 0.1, nod: 0.3, wear: [{ k: 'cape', c: '#2c2454' }], hat: function (pn, top) {
            pn.part(top, 'cone', [0, 0.5, -0.2], [2.3, 2.6, 2.3], '#2c2454');
            pn.part(top, 'rbox', [0, -0.6, -0.35], [1.9, 1.5, 1.5], '#2c2454');
          } });
          pen.rod(point(c, [2.2, -2.0, 2.2 - push * 1.2]), point(c, [1.3, 9.0, 0.6 + push * 0.8]), 0.24, '#c89458');
          for (var i = 0; i < 4; i++) pen.part(frame([w.p[0], w.p[1] - 0.12, w.p[2]], w.yaw, 1), 'box', [0, 0, (w.moving ? -6.5 - i * 1.6 : -5.5)], [4.4 + i * 1.1, 0.06, 0.3], '#a8ffe8', { m: 'neon', a: 0.4 - i * 0.09 });
        }
      };
    });

    /* Cerberus, at home: three heads, three collars, one tail. */
    Rigs.register('olympus_cerberus', function (spec) {
      var C = '#3a3040', D = '#2a2230', T = '#8a5a3a', COLLAR = ['#d8382c', '#1c72d2', GOLD];
      return {
        radius: 14, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 120) return;
          var f = frame(spec.p, spec.yaw || 0, 1.05), br = Math.sin(t * 1.4) * 0.1;
          pen.part(f, 'box', [0, 1.5, -2.2], [3.4, 2.7 + br, 5.0], C);
          pen.part(f, 'box', [0, 1.8, 0.9], [4.4, 3.0 + br, 2.6], C);
          pen.part(f, 'box', [0, 1.1, 1.9], [3.0, 1.6, 0.9], T);
          [-1, 1].forEach(function (s) {
            pen.part(f, 'box', [s * 1.7, 0.5, 3.1], [1.0, 1.0, 4.0], C);
            pen.part(f, 'box', [s * 1.7, 0.42, 5.2], [1.3, 0.84, 1.0], T);
            pen.part(f, 'box', [s * 2.0, 1.0, -3.4], [1.2, 2.0, 2.8], D);
            pen.part(f, 'box', [s * 2.2, 0.4, -1.8], [1.0, 0.8, 1.8], T);
          });
          var wag = Math.sin(t * 9) * (0.2 + 0.5 * Math.max(0, Math.sin(t * 0.37))), tail = child(f, [0, 2.6, -4.3], 1.25, wag * 0.3, wag);
          pen.part(tail, 'box', [0, 0, -1.3], [0.6, 0.6, 2.8], D);
          pen.part(child(tail, [0, 0, -2.6], 0.5, wag, 0), 'box', [0, 0, -0.9], [0.5, 0.5, 2.0], C);
          for (var k = 0; k < 3; k++) {
            var s = k - 1, mood = (t * 0.13 + k / 3) % 1, asleep = mood < 0.38 ? 1 : 0, yawn = mood > 0.42 && mood < 0.5 ? Math.sin((mood - 0.42) / 0.08 * Math.PI) : 0;
            var down = lerp(0, 1, smooth(asleep ? Math.min(1, mood * 12, (0.38 - mood) * 12) : 0)), neck = child(f, [s * 1.35, 3.0, 1.8], 0.5 + down * 0.55 - yawn * 0.5, s * 0.42 + wander(t * 0.5, k * 4) * 0.5 * (1 - down), 0);
            pen.part(neck, 'box', [0, 0.1, 1.0], [1.3, 1.5, 2.2], C);
            pen.part(neck, 'box', [0, 0.1, 1.5], [1.5, 1.7, 0.5], COLLAR[k]);
            pen.part(neck, 'box', [0, -0.9, 1.5], [0.5, 0.5, 0.2], GOLD, { m: 'metal' });
            var h = child(neck, [0, 0.3, 2.3], -0.5 - down * 0.5 - yawn * 0.3, 0, Math.sin(t * 0.8 + k) * 0.12);
            pen.part(h, 'box', [0, 0.3, 0.3], [1.9, 1.7, 1.7], C);
            pen.part(h, 'box', [0, 0.05, 1.7], [1.1, 0.8, 1.6], T);
            pen.part(h, 'box', [0, 0.35, 2.5], [0.6, 0.45, 0.3], '#14101a');
            pen.part(child(h, [0, -0.35, 1.0], 0.12 + yawn * 0.7, 0, 0), 'box', [0, -0.15, 0.7], [1.0, 0.3, 1.5], D);
            if (yawn > 0.3 || (!asleep && Math.sin(t * 5 + k) > 0)) pen.part(child(h, [0, -0.35, 1.0], 0.25 + yawn * 0.6, 0, 0), 'box', [0, 0.05, 1.3], [0.55, 0.12, 1.3], '#f58fb6');
            [-1, 1].forEach(function (e) {
              pen.part(h, 'box', [e * 0.5, 0.65, 1.18], [0.36, asleep ? 0.07 : 0.4, 0.08], asleep ? '#14101a' : '#ffb43a', asleep ? null : { m: 'neon' });
              pen.part(child(h, [e * 0.85, 1.1, 0], 0, 0, -e * (0.5 + down * 0.5)), 'box', [0, 0.3, -0.1], [0.3, 1.1, 0.8], D);
            });
          }
        }
      };
    });

    // ============================================================= the den
    /* The Minotaur, off duty, with the paper. */
    Rigs.register('olympus_minotaur', function (spec) {
      function bull(pen, top) {
        pen.part(top, 'rbox', [0, -0.5, 0], [2.0, 1.9, 1.8], '#7a4a2a');
        pen.part(top, 'rbox', [0, -0.9, 1.3], [1.3, 1.1, 1.2], '#b0825a');
        pen.part(top, 'box', [0, -1.15, 1.95], [0.9, 0.34, 0.1], '#4a2a1a');
        pen.part(top, 'torus', [0, -1.45, 1.98], [0.7, 0.3, 0.7], GOLD, { rx: Math.PI / 2, m: 'metal' });
        pen.part(top, 'box', [0, 0.5, 0.3], [1.2, 0.5, 1.2], '#3a2414');
        [-1, 1].forEach(function (s) {
          pen.part(top, 'box', [s * 0.5, -0.3, 0.92], [0.34, 0.3, 0.08], '#241a1c');
          pen.part(top, 'box', [s * 1.35, -0.2, 0], [0.9, 0.4, 0.5], '#5a341c', { rz: -s * 0.3 });
          pen.part(top, 'ol_horn', [s * 1.6, 0.7, 0], [1.7, 1.9, 0.5], '#fbeed6', { ry: s > 0 ? 0 : Math.PI });
        });
      }
      return {
        radius: 12,
        draw: function (pen, t) {
          var M = MQ();
          if (!M || pen.away(spec.p) > 110) return;
          var k = t % 16, low = smooth(seg(k, 11, 11.6)) * (1 - smooth(seg(k, 15.2, 15.8))), f = frame(spec.p, spec.yaw || 0, 1.16);
          var pose = { sit: 'chair', seat: spec.seat || 2.4, lean: -0.08, nod: 0.22 - low * 0.25, turn: low * Math.sin(k * 2.2) * 0.4, t: t, hat: bull, kit: [{ k: 'scarf', c: '#d8382c' }], lk: 0.0, rk: Math.max(0, Math.sin(t * 7)) * 0.12 };
          pose.aimL = [1.0, lerp(1.9, 0.9, low), 1.7]; pose.aimR = [-1.0, lerp(1.9, 0.9, low), 1.7];
          var fr = person(pen, f, pose);
          if (!fr) return;
          var sheet = child(fr.trunk, [0, lerp(2.1, 1.1, low), 1.95], 0.35 + low * 0.5, 0, 0), turn = Math.max(0, Math.sin(t * 0.45 - 1.4) - 0.9) * 10;
          [-1, 1].forEach(function (s) { pen.part(child(sheet, [0, 0, 0], 0, s * 0.3, 0), 'box', [s * 0.9, 0, 0], [1.8, 2.3, 0.05], '#fbf4e2'); });
          pen.part(child(sheet, [0, 0, 0.06], 0, 0.3 - turn * 0.6, 0), 'box', [0.9, 0, 0], [1.7, 2.2, 0.03], '#f4ead2');
          for (var i = 0; i < 4; i++) pen.part(child(sheet, [0, 0, 0], 0, -0.3, 0), 'box', [-0.9, 0.6 - i * 0.4, 0.05], [1.3, 0.12, 0.02], i ? '#8a8078' : '#241a1c');
        }
      };
    });

    // =========================================================== the forge
    /* Hephaestus at the anvil, the bellows, the giant's arm on its chain, the
       furnace breathing, and what comes off all of it. */
    Rigs.register('olympus_forge', function (spec, ctx) {
      var held = {};
      return {
        radius: 70,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 190) return;
          var M = MQ(), y = spec.p[1], i, k;
          // the smith
          var beatNow = t / 1.15, n = Math.floor(beatNow), u = beatNow - n, hit = u < 0.5 ? 1 - Math.pow(1 - u * 2, 2) : 1 - Math.pow((u - 0.5) * 2, 3);
          beat(held, n, function () { sound(ctx, 'pp_ol_clang', spec.anvil_p, 0.6, 60); });
          if (M) {
            var f = frame(spec.anvil_p, spec.anvil || 0, 1.12);
            person(pen, f, M.merge(M.idle(t, 2), { ra: lerp(-1.1, -2.9, hit), aimL: [0.7, 1.2, 1.8], lean: lerp(0.35, 0.05, hit), kit: [{ k: 'apron', c: '#6a4224' }], hat: 'flatcap', hold: function (pn, h) {
              pn.part(h, 'cyl', [0, 0.7, 0], [0.22, 2.2, 0.22], '#9a6538');
              pn.part(h, 'box', [0, 1.8, 0], [0.8, 0.8, 1.7], '#4c4f58', { m: 'metal' });
            } }));
            var an = point(f, [0, 2.9, 2.7]);
            for (i = 0; i < 9; i++) {
              if (u > 0.5) break;
              var a = hash(n * 9 + i) * TAU, v = 2 + hash(n * 7 + i) * 4, h = u * 2;
              pen.part(frame([an[0] + Math.sin(a) * v * h, an[1] + 2.6 * h - 5.5 * h * h, an[2] + Math.cos(a) * v * h], 0, 1), 'box', [0, 0, 0], [0.16, 0.16, 0.16], i % 2 ? '#ffe27a' : '#ff8a2a', { m: 'neon', a: 1 - h });
            }
          }
          // the bellows, and the furnace answering
          var b = Math.sin(t * 1.5) * 0.5 + 0.5, bl = frame(spec.bellows_p, spec.bellows || 0, 1);
          pen.part(bl, 'box', [0, 0.5, 0], [3.4, 1.0, 5.0], '#6a4224');
          for (i = 0; i < 4; i++) pen.part(bl, 'box', [0, 1.1 + i * (0.35 + b * 0.5), 0], [3.0 - (i % 2) * 0.4, 0.3 + b * 0.5, 4.4 - (i % 2) * 0.4], i % 2 ? '#a8522a' : '#8a3a1c');
          pen.part(bl, 'box', [0, 1.3 + 4 * (0.35 + b * 0.5), 0], [3.6, 0.4, 5.0], '#9a6538');
          pen.part(bl, 'cone', [0, 0.9, 3.4], [1.1, 2.6, 1.1], '#4c4f58', { rx: Math.PI / 2, m: 'metal' });
          var g = frame(spec.fire_p, spec.fire || 0, 1);
          for (i = 0; i < 6; i++) pen.part(g, 'cone', [-3.6 + i * 1.45, 1.2 + (1 - b) * 0.9 + Math.sin(t * 11 + i * 2) * 0.3, 0.3], [1.7, 3.2 + (1 - b) * 2.0 + Math.sin(t * 13 + i) * 0.5, 0.9], i % 2 ? '#ffd24a' : '#ff8a2a', { m: 'neon', a: 0.85 });
          for (i = 0; i < 16; i++) {
            k = (t * 0.33 + hash(i)) % 1;
            pen.part(frame(point(g, [(hash(i + 9) - 0.5) * 8 + Math.sin(t + i) * 1.4, 1 + k * 16, 1 + k * 7]), 0, 1), 'box', [0, 0, 0], [0.18, 0.18, 0.18], '#ffb43a', { m: 'neon', a: 1 - k });
          }
          // the lava: bubbles that swell and go
          var r = spec.lava_rect;
          if (r) {
            for (i = 0; i < 12; i++) {
              var life = 2.2 + hash(i) * 2, c = Math.floor(t / life + hash(i + 3)), q = (t / life + hash(i + 3)) - c, bx = lerp(r[0] + 1, r[1] - 1, hash(c * 7 + i)), half = (r[3] - r[2]) / 2 - 1, gap = spec.gap || 0, side = hash(c * 17 + i) - 0.5, bz = (r[2] + r[3]) / 2 + (side < 0 ? -1 : 1) * (gap + Math.abs(side) * 2 * (half - gap)), w = q < 0.9 ? 0.5 + q * 1.5 : 1.9 * (1 - (q - 0.9) * 10);
              pen.part(frame([bx, y - 0.3 + w * 0.2, bz], 0, 1), 'sph', [0, 0, 0], [w, w * 0.8, w], q > 0.7 ? '#ffe27a' : '#ff9a3a', { m: 'neon' });
            }
          }
          // the arm, going up, and up a bit, and back down
          var sw = Math.sin(t * 0.8) * 0.06, lift = Math.sin(t * 0.21) * 2.2, hook = spec.hoist_p, arm = child(frame(hook, 0.6 + Math.sin(t * 0.3) * 0.5, 1), [0, 0, 0], sw, 0, sw * 0.7), dn = -9 + lift;
          pen.rod(hook, point(arm, [0, dn, 0]), 0.5, '#8a8f98', { m: 'metal' });
          pen.part(arm, 'box', [0, -0.3, 0], [3.0, 1.0, 3.0], '#4c4f58', { m: 'metal' });
          pen.part(arm, 'torus', [0, dn - 0.5, 0], [1.8, 0.8, 1.8], '#ffc81e', { rx: Math.PI / 2, m: 'metal' });
          pen.part(arm, 'sph', [0, dn - 2.4, 0], [4.2, 4.0, 4.2], GOLD, { m: 'metal' });
          pen.part(arm, 'rbox', [0, dn - 6.0, 0], [3.2, 5.4, 3.4], '#d68f3e', { m: 'metal' });
          pen.part(arm, 'rbox', [0, dn - 6.0, 1.7], [2.2, 3.6, 0.6], '#f2b968', { m: 'metal' });
          pen.part(arm, 'rbox', [0, dn - 9.6, 0.4], [3.0, 2.4, 3.6], '#d68f3e', { m: 'metal' });
          for (i = 0; i < 4; i++) pen.part(child(arm, [-1.1 + i * 0.75, dn - 10.6, 1.6], Math.max(0, Math.sin(t * 2.4 - i * 0.5)) * 0.9, 0, 0), 'rbox', [0, -0.8, 0], [0.62, 1.8, 0.7], '#f2b968', { m: 'metal' });
          // cogs on the wall
          (spec.cog_path || []).forEach(function (p, j) { pen.part(child(frame(p, spec.cogs || 0, 1), [0, 0, 0], 0, 0, t * (j % 2 ? -0.9 : 0.9) * 0.6 + j * 0.13), 'cog', [0, 0, 0], [6 - j, 6 - j, 0.9], j % 2 ? GOLD : '#8a8f98', { m: 'metal' }); });
          // steam off the quench
          for (i = 0; i < 7; i++) { k = (t * 0.16 + i / 7) % 1; if (PP.puff) PP.puff(pen, [spec.quench_p[0] + Math.sin(i * 2.3) * 2.4, spec.quench_p[1] + k * 12, spec.quench_p[2] + Math.cos(i * 1.9) * 1.6], k, 3.2, '#e8f4ff', 0.3); }
        }
      };
    });

    // ============================================================ the wave
    /* The Argo's sail, full of a wind nobody else has. */
    Rigs.register('olympus_sail', function (spec) {
      var W = spec.w || 22, H = spec.h || 16, NX = 8, NY = 6;
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), lit = pen.away(spec.p) < 240;
          function bulge(u, v) { return Math.sin(u * Math.PI) * (0.35 + Math.sin(v * Math.PI * 0.8) * 0.9) * (4.0 + Math.sin(t * 1.3) * 0.5) + Math.sin(t * 3 + u * 7 + v * 4) * 0.16; }
          var nx = lit ? NX : 4, ny = lit ? NY : 3;
          for (var i = 0; i < nx; i++) {
            for (var j = 0; j < ny; j++) {
              var u = (i + 0.5) / nx, v = (j + 0.5) / ny, z = bulge(u, v), ry = Math.atan2(bulge(u + 0.5 / nx, v) - bulge(u - 0.5 / nx, v), W / nx), rx = Math.atan2(bulge(u, v + 0.5 / ny) - bulge(u, v - 0.5 / ny), H / ny);
              pen.part(child(f, [(u - 0.5) * W, -v * H, z], rx, -ry, 0), 'box', [0, 0, 0], [W / nx / Math.cos(ry) + 0.1, H / ny / Math.cos(rx) + 0.1, 0.16], i % 2 ? '#fff6e2' : '#e0402c');
            }
          }
          pen.part(child(f, [0, -H * 0.5, bulge(0.5, 0.5) + 0.3]), 'disc', [0, 0, 0], [8.4, 8.4, 0.3], GOLD, { dec: 'ol_mos_sun' });
          [-1, 1].forEach(function (s) { pen.rod(point(f, [s * W / 2, -H, 0.2]), point(f, [s * 6.5, -H - 5.4, -6]), 0.16, '#d8b070'); });
          for (i = 0; i < 6; i++) pen.part(f, 'box', [0.6 + i * 0.95, 6.0 + Math.sin(t * 6 - i * 0.9) * 0.22 * i, Math.sin(t * 5 - i) * 0.1 * i], [1.0, 1.6 - i * 0.2, 0.1], i % 2 ? '#e0402c' : GOLD);
        }
      };
    });

    /* The sea that thinks it is somewhere else: dolphins over the crest, spray
       off the lip, light running about under it. */
    Rigs.register('olympus_sea', function (spec) {
      function dolphin(pen, f, t, s) {
        var k = s || 1, wag = Math.sin(t * 9) * 0.25;
        pen.part(f, 'box', [0, 0, 0], [1.5 * k, 1.6 * k, 4.2 * k], '#3a6a9a');
        pen.part(f, 'box', [0, -0.5 * k, 0.2 * k], [1.3 * k, 0.9 * k, 3.6 * k], '#dff0fa');
        pen.part(f, 'box', [0, 0.05 * k, 2.5 * k], [1.15 * k, 1.15 * k, 1.3 * k], '#3a6a9a');
        pen.part(f, 'box', [0, -0.2 * k, 3.5 * k], [0.5 * k, 0.4 * k, 1.1 * k], '#3a6a9a');
        pen.part(f, 'box', [0, 1.2 * k, -0.3 * k], [0.24 * k, 1.2 * k, 1.0 * k], '#2c5480', { rx: -0.5 });
        [-1, 1].forEach(function (q) { pen.part(f, 'box', [q * 1.1 * k, -0.5 * k, 0.9 * k], [1.4 * k, 0.2 * k, 0.7 * k], '#2c5480', { rz: -q * 0.5 }); pen.part(f, 'box', [q * 0.6 * k, 0.2 * k, 2.9 * k], [0.08, 0.26 * k, 0.26 * k], '#14202c'); });
        var tail = child(f, [0, 0, -2.1 * k], wag, 0, 0);
        pen.part(tail, 'box', [0, 0, -0.7 * k], [0.8 * k, 0.8 * k, 1.6 * k], '#3a6a9a');
        pen.part(child(tail, [0, 0, -1.5 * k], wag, 0, 0), 'box', [0, 0, -0.4 * k], [2.8 * k, 0.24 * k, 1.0 * k], '#2c5480');
      }
      return {
        radius: 80, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 330) return;
          var i, k;
          for (i = 0; i < 4; i++) {                       // ``leap_path``: where one comes out
            var c = (t / 5.2 + i * 0.27), n = Math.floor(c), u = (c - n) * 2.4, at = (spec.leap_path || [])[i % (spec.leap_path || [1]).length];
            if (u > 1 || !at) continue;
            var way = i % 2 ? 1 : -1, x = at[0] + (hash(n + i) - 0.5) * 8, z = at[2] + way * lerp(-9, 9, u), y = at[1] - 2 + Math.sin(u * Math.PI) * 11;
            dolphin(pen, child(frame([x, y, z], way > 0 ? 0 : Math.PI, 1), [0, 0, 0], -Math.cos(u * Math.PI) * 1.0, 0, 0), t + i, 1.35);
            for (var j = 0; j < 7; j++) {
              var e = u < 0.5 ? u * 2.4 : (u - 0.78) * 3.4, zz = at[2] + way * (u < 0.5 ? -9 : 9);
              if (e < 0 || e > 1) continue;
              pen.part(frame([x + Math.sin(j * 1.7) * 3.4 * e, at[1] + 4.6 * e - 6 * e * e, zz + Math.cos(j * 1.7) * 3.4 * e], j, 1), 'box', [0, 0, 0], [0.6, 0.6, 0.6], '#ffffff', { a: 1 - e });
            }
          }
          if (pen.away(spec.p) > 190) return;
          var r = spec.lip_rect;                          // spray off the lip, falling into the hall
          for (i = 0; i < 34; i++) {
            k = (t * (0.42 + hash(i) * 0.2) + hash(i + 50)) % 1;
            var w = 0.7 * (1 - k * 0.6);
            pen.part(frame([r[0] - 2 - k * 3.4 + Math.sin(i) * 1.2, spec.lip + 1.5 - k * k * 15, lerp(r[2], r[3], hash(i + 20))], i + t, 1), 'box', [0, 0, 0], [w, w, w], '#ffffff', { a: 0.9 * (1 - k) });
          }
          for (i = 0; i < 22; i++) {                      // light under it
            var z2 = lerp(r[2], r[3], (hash(i) + t * 0.012) % 1), s = Math.sin(t * 1.9 + i * 2.3);
            if (s < 0.1) continue;
            pen.part(frame([r[0] + 4 + hash(i + 7) * 11, spec.p[1] + 0.06, z2], i, 1), 'box', [0, 0, 0], [2.6 * s, 0.05, 0.3], '#c8f6ff', { m: 'neon', a: 0.5 * s });
          }
        }
      };
    });

    // ========================================================= Pandora's aisle
    /* What is still coming out of the crate. */
    Rigs.register('olympus_pandora', function (spec) {
      var C = ['#5dff6a', '#b27aff', '#ff5a8a', '#8ae8ff', '#ffe27a'];
      return {
        radius: 40,
        draw: function (pen, t, ctx) {
          if (pen.away(spec.p) > 130) return;
          var tw = ctx && ctx.twist ? ctx.twist() : null, out = tw && tw.phase === 'on' ? 1.6 : 1, f = frame(spec.p, 0, 1), i;
          for (i = 0; i < 9; i++) {
            var k = (t * 0.11 + i / 9) % 1, a = i * 0.7 + t * 0.9 + k * 7, r = 1.2 + k * 5.2, p = [spec.p[0] + Math.sin(a) * r, spec.p[1] + 0.8 + k * 13, spec.p[2] + Math.cos(a) * r], c = C[i % 5], o = Math.min(1, k * 8) * (1 - k) * out;
            var g = frame(p, a + Math.PI / 2, 0.8 + k * 0.5);
            pen.part(g, 'sph', [0, 0, 0], [1.1, 1.1, 1.1], c, { m: 'neon', a: 0.75 * o });
            pen.part(g, 'cone', [0, -0.2, -0.9], [0.9, 1.8, 0.9], c, { m: 'neon', a: 0.4 * o, rx: -Math.PI / 2 });
            [-1, 1].forEach(function (s) { pen.part(g, 'box', [s * 0.24, 0.1, 0.5], [0.18, 0.3, 0.1], '#241a1c', { a: o }); });
          }
          for (i = 0; i < 4; i++) { var q = (t * 0.5 + i / 4) % 1; pen.part(f, 'torus', [0, 0.5 + q * 3.4, 0], [5.4 - q * 2, 0.5, 4.8 - q * 2], GAZE, { m: 'neon', a: 0.5 * (1 - q) }); }
        }
      };
    });

    // =========================================================== the gardens
    /* A peacock on his rounds.  He stops, he shakes, he opens, and every eye in
       it is somebody's.  (Boxes, like every animal here.) */
    Rigs.register('olympus_peacock', function (spec) {
      var stops = (spec.way_path || []).map(function (p, i) { return { p: p, dwell: i % 2 ? 9 : 2.5 }; });
      return {
        radius: 50, blocks: true,
        draw: function (pen, t) {
          if (!PP.tour || stops.length < 2 || pen.away(spec.p) > 190) return;
          var w = PP.tour(stops, t, 3.0), f = frame(w.p, w.yaw, 1.1), step = w.s * 2.1, open = w.moving ? 0 : smooth(Math.min(1, w.wait - 0.6, w.left)) * (w.at && w.at.dwell > 5 ? 1 : 0), bob = w.moving ? Math.sin(step * 2) * 0.1 : 0;
          [-1, 1].forEach(function (s) { var l = child(f, [s * 0.35, 1.3, 0], w.moving ? Math.sin(step) * s * 0.6 : 0, 0, 0); pen.part(l, 'box', [0, -0.62, 0], [0.16, 1.3, 0.16], '#8a8f98'); pen.part(l, 'box', [0, -1.24, 0.2], [0.4, 0.12, 0.6], '#8a8f98'); });
          pen.part(f, 'box', [0, 1.9 + bob, 0], [1.3, 1.2, 2.1], '#1c62c0');
          pen.part(f, 'box', [0, 2.3 + bob, 0.9], [0.9, 1.0, 0.7], '#1c8ad2');
          var n = child(f, [0, 2.5 + bob, 1.0], -0.15, w.moving ? 0 : Math.sin(t * 0.8) * 0.6, 0);
          pen.part(n, 'box', [0, 0.9, 0], [0.5, 1.9, 0.5], '#1c62c0');
          pen.part(n, 'box', [0, 1.95, 0.15], [0.62, 0.6, 0.8], '#1c62c0');
          pen.part(n, 'box', [0, 1.9, 0.72], [0.22, 0.2, 0.5], '#e8d9b8');
          [-1, 0, 1].forEach(function (s) { pen.part(n, 'box', [s * 0.18, 2.55, 0], [0.08, 0.7, 0.08], '#17a3b8', { rz: -s * 0.35 }); pen.part(n, 'box', [s * 0.4, 2.9, 0], [0.2, 0.2, 0.1], GOLD); });
          [-1, 1].forEach(function (s) { pen.part(n, 'box', [s * 0.32, 2.05, 0.3], [0.06, 0.18, 0.18], '#ffffff'); });
          var N = 13, shiver = open > 0.9 ? Math.sin(t * 34) * 0.02 : 0;
          for (var i = 0; i < N; i++) {
            var u = (i / (N - 1) - 0.5) * 2, a = u * lerp(0.1, 1.45, open) + shiver, L = lerp(4.2, 5.4, 1 - Math.abs(u) * 0.3), g = child(child(f, [0, 2.0 + bob, -0.9], lerp(-1.75, -0.12, open), 0, 0), [0, 0, 0], 0, 0, a);
            pen.part(g, 'box', [0, L * 0.5, -0.02 * i], [0.5, L, 0.08], i % 2 ? '#2f9a4a' : '#17a07a');
            pen.part(g, 'box', [0, L, 0.06 - 0.02 * i], [0.95, 1.0, 0.08], GOLD);
            pen.part(g, 'box', [0, L, 0.1 - 0.02 * i], [0.62, 0.66, 0.08], '#1c72d2');
            pen.part(g, 'box', [0, L - 0.05, 0.14 - 0.02 * i], [0.28, 0.32, 0.08], '#241a4a');
          }
        }
      };
    });

    /* Pegasus's foals, at their lessons. */
    Rigs.register('olympus_foals', function (spec) {
      var F = global.Fauna, foals = [], r = spec.in_rect, n = spec.n || 3;
      return {
        radius: 70, blocks: true,
        draw: function (pen, t) {
          if (!F || !r || pen.away(spec.p) > 220) return;
          for (var i = 0; i < n; i++) {
            var W = (r[1] - r[0]) / 2 - 3, v = 0.16 + i * 0.03, s = t * v + i * 2.2, x = (r[0] + r[1]) / 2 + Math.sin(s) * W, z = lerp(r[2] + 1.8, r[3] - 1.8, 0.5 + 0.5 * Math.sin(s * 2 + i)), lesson = (t * 0.11 + i / n) % 1, up = lesson < 0.34 ? Math.sin(lesson / 0.34 * Math.PI) : 0;
            var p = [x, spec.p[1] + up * 7.5 + (up ? Math.sin(t * 6) * 0.25 * up : 0), z], dx = Math.cos(s) * W * v, dz = Math.cos(s * 2 + i) * (r[3] - r[2] - 3.6) * v, yaw = Math.atan2(dx, dz);
            var c = foals[i] || (foals[i] = { A: F.quad('horse', i * 3 + 4, { scale: 0.56, coat: ['#ffffff', '#fbeee0', '#f4f0ff'][i % 3] }), S: F.state(p, yaw, i), t: t });
            F.drive(c.A, c.S, p, Math.min(0.1, Math.max(0.001, t - c.t)), t);
            c.t = t;
            F.draw(pen, c.A, c.S, t, F.lod(pen, p));
            var h = frame([p[0], p[1] + 2.6, p[2]], c.S.yaw === undefined ? yaw : c.S.yaw, 1), flap = up > 0.02 ? Math.sin(t * 13 + i) * 0.9 : 1.15 + Math.sin(t * 0.9 + i) * 0.08;
            [-1, 1].forEach(function (q) {
              var w = child(h, [q * 0.55, 0.1, 0.35], 0, 0, q * flap * (up > 0.02 ? 1 : 1));
              for (var j = 0; j < 4; j++) pen.part(w, 'box', [q * (0.5 + j * 0.62), 0, -0.1 - j * 0.16], [0.7, 0.12, 1.5 - j * 0.24], ['#ffffff', '#ffe9f0', '#ffffff', '#fbd0e0'][j]);
            });
          }
        }
      };
    });

    /* Two treading grapes, and the vat to show for it. */
    Rigs.register('olympus_press', function (spec) {
      return {
        radius: 16,
        draw: function (pen, t) {
          var M = MQ();
          if (!M || pen.away(spec.p) > 130) return;
          for (var i = 0; i < 2; i++) {
            var a = t * 0.5 + i * Math.PI, f = frame([spec.p[0] + Math.sin(a) * 2.9, spec.p[1] - 0.7, spec.p[2] + Math.cos(a) * 2.9], a + Math.PI / 2, 1), st = Math.sin(t * 6 + i * 2);
            person(pen, f, { ll: Math.max(0, st) * -0.9, rl: Math.max(0, -st) * -0.9, lk: Math.max(0, st) * 1.3, rk: Math.max(0, -st) * 1.3, la: -2.7 + Math.sin(t * 3) * 0.3, ra: -2.7 - Math.sin(t * 3) * 0.3, lx: 0.35, rx: 0.35, sway: Math.sin(t * 3 + i) * 0.1, bob: Math.abs(st) * 0.15, hat: laurel });
          }
          for (i = 0; i < 12; i++) {
            var k = (t * 1.1 + hash(i)) % 1, b = hash(i + 4) * TAU, r = 1.5 + hash(i + 8) * 3.4;
            pen.part(frame([spec.p[0] + Math.sin(b) * r, spec.p[1] + 2.4 * k - 3.4 * k * k, spec.p[2] + Math.cos(b) * r], 0, 1), 'sph', [0, 0, 0], [0.34, 0.34, 0.34], i % 2 ? '#8a45b8' : '#b02a6a', { a: 1 - k * k });
          }
        }
      };
    });

    /* Where the wave and the forge meet: water that cannot make up its mind. */
    Rigs.register('olympus_springs', function (spec, ctx) {
      var at = spec.at_path || [], held = at.map(function () { return {}; });
      return {
        radius: 1e5,
        draw: function (pen, t) {
          at.forEach(function (p, q) {
            if (pen.away(p) > 150) return;
            var ALL = 13 + q * 2, n = Math.floor((t + q * 4) / ALL), k = (t + q * 4) - n * ALL, i, u;
            for (i = 0; i < 5; i++) {
              u = (t * 0.7 + hash(i + q * 5)) % 1;
              pen.part(frame([p[0] + Math.sin(i * 2.2) * 2.0, p[1] + 0.05, p[2] + Math.cos(i * 2.2) * 2.0], 0, 1), 'sph', [0, 0, 0], [u * 1.2, u * 0.7, u * 1.2], '#c8fff8', { a: 1 - u });
              if (PP.puff) { u = (t * 0.13 + i / 5) % 1; PP.puff(pen, [p[0] + Math.sin(i * 1.3 + t * 0.2) * 1.4, p[1] + u * 9, p[2] + Math.cos(i) * 1.2], u, 3.4, '#ffffff', 0.34); }
            }
            beat(held[q], n, function () { sound(ctx, 'pp_ol_splash', p, 0.8, 60); });
            if (k < 2.6) {
              var h = Math.sin(k / 2.6 * Math.PI) * 15;
              if (h > 0.1) pen.part(frame([p[0], p[1] + h / 2, p[2]], 0, 1), 'cyl', [0, 0, 0], [1.5, h, 1.5], '#dffcff', { a: 0.7 });
              for (i = 0; i < 10; i++) { u = (t * 1.4 + i / 10) % 1; pen.part(frame([p[0] + Math.sin(i * 2.4) * (1 + u * 3.4), p[1] + h + 2 * u - 7 * u * u, p[2] + Math.cos(i * 2.4) * (1 + u * 3.4)], i, 1), 'box', [0, 0, 0], [0.55, 0.55, 0.55], '#ffffff', { a: 1 - u }); }
            }
          });
        }
      };
    });

    // ============================================================== the air
    /* What hangs in the air depends on where you are: petals over the gardens,
       embers in the forge, spray by the wave, stars in the bedding department,
       mist and soul-lights in the cellar, rain on the summit.  ``zones_rect``
       would not do for heights, so: [x0, x1, y0, y1, z0, z1, kind], the first
       that the eye is in (relative to the rig's own place). */
    var AIR = {
      petals: { n: 60, v: [1.6, -1.3, 0.7], s: [0.5, 0.06, 0.36], c: ['#fbc7d8', '#ffffff', '#f58fb6'], sway: 1.6, tumble: 1 },
      embers: { n: 60, v: [0.3, 3.4, 0.2], s: [0.17, 0.17, 0.17], c: ['#ffb43a', '#ff7a1e', '#ffe27a'], sway: 1.1, m: 'neon' },
      motes: { n: 56, v: [0.25, -0.2, 0.15], s: [0.12, 0.12, 0.12], c: ['#fff0b8', '#ffe27a', '#ffffff'], sway: 0.8, m: 'neon' },
      spray: { n: 56, v: [-0.8, -2.2, 0.3], s: [0.16, 0.3, 0.16], c: ['#ffffff', '#c8f6ff', '#8adcf0'], sway: 0.5 },
      stars: { n: 54, v: [0.1, -0.5, 0.1], s: [0.24, 0.24, 0.24], c: ['#ffe27a', '#b8a8ff', '#ffffff'], sway: 0.9, m: 'neon', tumble: 1 },
      souls: { n: 44, v: [0.2, 0.7, 0.1], s: [0.26, 0.26, 0.26], c: ['#66ffd0', '#b27aff', '#66ffd0'], sway: 1.9, m: 'neon' },
      rain: { n: 130, v: [3.0, -46, 2.0], s: [0.07, 2.0, 0.07], c: ['#c8dcf4', '#e8f2ff', '#a8c4e8'], sway: 0 }
    };
    Rigs.register('olympus_air', function (spec) {
      var S = 44, was = '', since = 0;
      return {
        radius: 1e6,
        draw: function (pen, t) {
          var e = pen.eye, zones = spec.zones || [], kind = spec.kind_else || 'petals', i;
          if (!e) return;
          for (i = 0; i < zones.length; i++) {
            var z = zones[i], x = e[0] - spec.p[0], y = e[1] - spec.p[1], q = e[2] - spec.p[2];
            if (x > z[0] && x < z[1] && y > z[2] && y < z[3] && q > z[4] && q < z[5]) { kind = z[6]; break; }
          }
          if (kind !== was) { was = kind; since = t; }
          var A = AIR[kind], k = Math.min(1, (t - since) * 1.2 + 0.05), h = kind === 'rain' ? 40 : 26;
          if (!A) return;
          function held(v, c, span) { return c + ((((v - c) % span) + span * 1.5) % span) - span / 2; }
          for (i = 0; i < A.n; i++) {
            var a = hash(i) * 200, b = hash(i + 60) * 200, c = hash(i + 120) * 200, s = 0.7 + hash(i + 9) * 0.6;
            var px = held(a + t * A.v[0] * s + Math.sin(t * 0.8 + i) * A.sway, e[0], S), py = held(b + t * A.v[1] * s, e[1] + 2, h), pz = held(c + t * A.v[2] * s + Math.cos(t * 0.7 + i * 1.3) * A.sway, e[2], S);
            var d = Math.hypot(px - e[0], py - e[1], pz - e[2]);
            if (d < 2.5) continue;
            pen.part(frame([px, py, pz], A.tumble ? t * 1.3 + i : 0, 1), 'box', [0, 0, 0], A.s, A.c[i % 3], { m: A.m, a: k * clamp((S * 0.55 - d) / 8, 0, 1) * (kind === 'rain' ? 0.45 : 0.9), rx: A.tumble ? Math.sin(t * 2 + i) : 0 });
          }
        }
      };
    });
  }

  // ================================================== the twist's client half
  /* Medusa: a mannequin from the waist up, a serpent from there down, with a
     head of snakes that all turn to look when she does.  The fan of her look is
     drawn as far as it really reaches -- a ray at a time, each stopped by what
     it meets -- so a column's shadow in it is a safe place to stand. */
  if (global.PPTwists && global.Rigs) {
    var GR = global.Rigs, REACH = 42, WIDE = 34 * Math.PI / 180, RAYS = 23, WIND = 0.95;
    var her = new global.PPTwists.Movers({ rate: 11, jump: 30 }), trail = [], fan = [], fanAt = 0, headNow = 0, grown = 0, state = {};
    var SKIN = '#e8d9b8', SCALES = '#3f9a4e', BELLY = '#c8dc8a', DARKER = '#2c7a3c', CLOTH = '#fbf4e2', GREY = '#b9b3a8';

    function shortest(a, b) { return ((b - a + Math.PI * 3) % TAU) - Math.PI; }

    /* How far each of the fan's rays gets, from her eyes. */
    function measure(api, p, head) {
      var phys = api.client && api.client.physics, out = [];
      for (var i = 0; i < RAYS; i++) {
        var a = head + (i / (RAYS - 1) - 0.5) * 2 * WIDE;
        out.push(phys && phys.rayDistance ? phys.rayDistance([p[0], p[1] + 5.05, p[2]], [Math.sin(a), 0, Math.cos(a)], REACH) : REACH);
      }
      return out;
    }

    function drawFan(pen, p, head, k, looking) {
      var step = 2 * WIDE / (RAYS - 1), a0 = looking ? 0.34 : 0.13;
      for (var i = 0; i < RAYS; i++) {
        var a = head + (i / (RAYS - 1) - 0.5) * 2 * WIDE, d = fan[i] * k, edge = i === 0 || i === RAYS - 1;
        if (d < 2) continue;
        for (var s = 0; s < 4; s++) {
          var r0 = 1.6 + (d - 1.6) * s / 4, r1 = 1.6 + (d - 1.6) * (s + 1) / 4, m = (r0 + r1) / 2, w = 2 * m * Math.tan(step / 2) * 1.02;
          var f = GR.frame([p[0] + Math.sin(a) * m, p[1] + 0.2, p[2] + Math.cos(a) * m], a, 1);
          pen.part(f, 'box', [0, 0, 0], [edge ? w * 0.6 : w, 0.05, r1 - r0], GAZE, { m: 'neon', a: edge ? a0 + 0.4 : a0 * (1 - s * 0.13) });
          if (looking && i % 2 === 0) pen.part(f, 'box', [0, 4.7 - s * 0.5, 0], [w * 1.7, 0.05, r1 - r0], GAZE, { m: 'neon', a: 0.13 });
        }
        if (looking && fan[i] < REACH - 0.5) {            // where it lands on something
          pen.part(GR.frame([p[0] + Math.sin(a) * (d - 0.25), p[1] + 3.4, p[2] + Math.cos(a) * (d - 0.25)], a, 1), 'box', [0, 0, 0], [2 * d * Math.tan(step / 2), 5.4, 0.1], GAZE, { m: 'neon', a: 0.2 });
        }
      }
    }

    function drawHer(pen, m, t, stage, head, rise) {
      var stone = stage === 3, c = function (v) { return stone ? GREY : v; }, neon = function (a) { return stone ? null : { m: 'neon', a: a === undefined ? 1 : a }; }, tt = stone ? 0 : t;
      var p = m.p, yaw = m.yaw, sway = Math.sin(tt * 3.1) * 0.12;
      // the serpent: laid along the way she came
      var back = function (d) {
        var left = d;
        for (var i = trail.length - 1; i > 0; i--) {
          var A = trail[i], B = trail[i - 1], L = Math.hypot(A[0] - B[0], A[2] - B[2]);
          if (left <= L) { var k = L ? left / L : 0; return [A[0] + (B[0] - A[0]) * k, A[1] + (B[1] - A[1]) * k, A[2] + (B[2] - A[2]) * k]; }
          left -= L;
        }
        return trail[0] || p;
      };
      var was = [p[0], p[1] + 2.5 * rise, p[2]], n = 17;
      for (var i = 0; i < n; i++) {
        var u = i / (n - 1), q = back(0.5 + i * 0.92), side = Math.sin(i * 0.72 - m.went * 0.9 - (stone ? 0 : t * 0.6)) * (0.3 + u * 0.95), w = 1.95 * (1 - u * 0.78), h = i === 0 ? 1.5 : (i === 1 ? 0.95 : w * 0.42);
        var along = back(0.5 + i * 0.92 + 0.5), dir = Math.atan2(q[0] - along[0], q[2] - along[2]);
        var at = [q[0] + Math.cos(dir) * side, q[1] + h * rise, q[2] - Math.sin(dir) * side];
        pen.rod(was, at, w, c(i % 2 ? SCALES : DARKER), stone ? null : { dec: 'ol_scale', dw: 1 }, 'box');
        was = at;
      }
      pen.part(GR.frame(was, tt * 2, 1), 'box', [0, 0.3, 0], [0.36, 0.9, 0.36], c(GOLD));
      // from the waist up
      var body = GR.child(GR.frame([p[0], p[1] + 2.35 * rise + 0.05, p[2]], yaw, 1.12), [0, 0, 0], stage === 1 ? -0.1 : 0.06, sway, 0);
      pen.part(body, 'rbox', [0, 0.1, 0], [2.0, 1.1, 1.2], c(SCALES), stone ? null : { dec: 'ol_scale', dw: 1 });
      pen.part(body, 'rbox', [0, 0.95, 0], [1.94, 0.95, 1.02], c(CLOTH));
      pen.part(body, 'rbox', [0, 1.85, 0], [2.0, 1.3, 1.06], c(CLOTH));
      pen.part(body, 'box', [0, 0.6, 0], [2.1, 0.26, 1.16], c(GOLD), { m: 'metal' });
      pen.part(body, 'box', [0, 1.9, 0], [0.34, 2.0, 1.12], c(GOLD), { rz: 0.72 });
      pen.part(body, 'rbox', [0, 2.68, 0], [0.7, 0.4, 0.66], c(SKIN));
      var spread = stage === 2 ? 1 : (stage === 1 ? 0.6 : 0);
      [-1, 1].forEach(function (s) {
        var sw = stage === 0 ? Math.sin(m.went * 0.7) * s * 0.35 : 0;
        var arm = GR.child(body, [s * 1.36, 2.3, 0], -0.25 + sw - spread * 1.1, 0, s * (0.16 + spread * 0.75));
        pen.part(arm, 'rbox', [0, -0.92, 0], [0.74, 1.95, 0.84], c(SKIN));
        pen.part(arm, 'box', [0, -1.35, 0], [0.84, 0.24, 0.94], c(GOLD), { m: 'metal' });
        pen.part(arm, 'box', [0, -0.3, 0], [0.84, 0.16, 0.94], c(GOLD), { m: 'metal' });
      });
      // the head, which goes its own way, and everything on it
      var h0 = GR.child(body, [0, 2.9, 0], 0, clampA(shortest(yaw + sway, head), 1.5), 0);
      pen.part(h0, 'rbox', [0, 0.66, 0], [1.5, 1.34, 1.42], c(SKIN));
      pen.part(h0, 'box', [0, 1.1, 0.02], [1.58, 0.22, 1.5], c(GOLD), { m: 'metal' });
      var glow = stone ? 0 : (stage === 2 ? 1 : (stage === 1 ? 0.5 + 0.5 * Math.sin(t * 22) : 0.25));
      [-1, 1].forEach(function (s) {
        pen.part(h0, 'box', [s * 0.36, 0.72, 0.72], [0.46, 0.1 + 0.3 * glow, 0.08], c(GAZE), neon());
        if (glow > 0.6) pen.part(h0, 'box', [s * 0.36, 0.72, 0.82], [0.95, 0.78, 0.06], GAZE, { m: 'neon', a: 0.4 });
      });
      for (i = 0; i < 13; i++) {
        var ring = i < 8 ? 0 : 1, a = ring ? (i - 8) / 5 * TAU + 0.3 : i / 8 * TAU, up = stage === 1 || stage === 2 ? 1 : 0, root = GR.child(h0, [Math.sin(a) * (ring ? 0.34 : 0.66), 1.2 + ring * 0.16, Math.cos(a) * (ring ? 0.3 : 0.6) - 0.1], 0, a, 0);
        var g = GR.child(root, [0, 0, 0], 1.0 - ring * 0.6 - up * 0.45 + Math.sin(tt * 2.3 + i * 1.9) * 0.2, 0, Math.sin(tt * 1.9 + i) * 0.25), col = [SCALES, '#62c95a', DARKER][i % 3];
        for (var j = 0; j < 4; j++) {
          pen.part(g, 'box', [0, 0.28, 0], [0.34 - j * 0.045, 0.62, 0.34 - j * 0.045], c(j % 2 ? BELLY : col));
          g = GR.child(g, [0, 0.54, 0], Math.sin(tt * 3.3 + i * 1.3 - j) * 0.45 + 0.16 - up * 0.1, 0, Math.cos(tt * 2.7 + i - j) * 0.35);
        }
        pen.part(g, 'box', [0, 0.2, 0.06], [0.4, 0.36, 0.5], c(col));
        pen.part(g, 'box', [0, 0.28, 0.34], [0.3, 0.08, 0.06], c(stage === 2 ? GAZE : '#ffe27a'), neon());
        if (!stone && Math.sin(t * 7 + i * 2.6) > 0.72) pen.part(g, 'box', [0, 0.14, 0.5], [0.06, 0.04, 0.5], '#d8382c');
      }
    }
    function clampA(a, by) { return a < -by ? -by : (a > by ? by : a); }

    function stoneLook(api, id, parts) { return api.frozen(id) === 'marble' ? api.tinted(parts, '#f7f3ea', 0.93) : parts; }

    global.PPTwists.register('gaze', {
      reset: function () { her.clear(); trail = []; fan = []; state = {}; },
      warn: function (msg) {
        this.play('pp_ol_crate', msg.p, 1);
        this.sound2d('pp_ol_hiss', 0.5);
        this.banner('A CRATE IS HISSING', 'Medusa is about to step out near ' + (msg.at || 'here'), 'bad', 3200);
      },
      on: function (msg) { trail = []; headNow = 0; grown = 0; this.burst(msg.p, GAZE, 26); this.play('pp_ol_crate', msg.p, 1); },
      off: function () { her.clear(); trail = []; },
      snapshot: function (data) { her.set(data && data.m ? [[1].concat(data.m)] : []); },
      messages: {
        hiss: function (msg) { this.play('pp_ol_hiss', msg.p, 1); },
        stoned: function (msg) {
          this.burst(msg.p, '#ffffff', 14);
          if (this.isMe(msg.id)) this.banner('STONE!', this.amHider() ? 'White as marble, and matching nothing' : 'Medusa looked straight at you', 'bad', 1800);
        },
        mirrored: function (msg) { this.play('pp_ol_mirror', msg.p, 1); this.burst(msg.p, '#ffffff', 40); this.burst(msg.p, GOLD, 24); },
        took: function (msg) { this.play('pp_ol_shield', msg.p, 1); if (this.isMe(msg.id)) this.say('Mirror shield: face Medusa with it while she looks', 'good'); },
        hung: function () {}
      },
      hud: function (st) {
        var mine = this.me(), phase = this.phase(), s = (st && st.s) || [], free = s.filter(function (x) { return x; }).length;
        if (mine.mirror) return phase === 'on' && !(st && st.stun) ? '<b>FACE HER</b> while she looks: the mirror does the rest' : 'you have a <b>mirror shield</b>: face Medusa with it when she looks';
        if (phase === 'warn') return '<b>A crate is hissing.</b> Know what you would hide behind';
        if (phase === 'on') {
          if (st && st.stun) return 'Medusa is <b>stone</b>, for now';
          return mine.fan ? '<b>SHE IS LOOKING AT YOU: get behind something!</b>' : '<b>Medusa</b> is near ' + ((st && st.at) || 'you') + ': stay out of the green';
        }
        return this.amHider() ? 'Medusa turns whoever she sees to stone; ' + free + ' mirror shield' + (free === 1 ? '' : 's') + ' on the stands'
          : 'anything <b>marble white</b> was a hider a moment ago; ' + free + ' mirror shield' + (free === 1 ? '' : 's') + ' on the stands';
      },
      prompt: function () { return ''; },
      pose: function (id, parts) { return stoneLook(this, id, parts); },
      held: { mirror: [
        { t: 'disc', p: [0, 0.1, 0.5], s: [3.3, 3.3, 0.3], c: GOLD, m: 'metal' }, { t: 'disc', p: [0, 0.1, 0.62], s: [2.7, 2.7, 0.26], c: '#cfefff', m: 'glass' },
        { t: 'box', p: [0.25, 0.25, 0.8], s: [0.34, 2.2, 0.06], c: '#ffffff', r: [0, 0, 0.6], m: 'neon' }, { t: 'disc', p: [0, 0.1, 0.78], s: [0.7, 0.7, 0.2], c: GOLD, m: 'metal' }] },
      sky: function (tw) {
        if (tw && tw.phase === 'on') return { top: '#3f8f78', horizon: '#dcefae', tint: '#dcffd2', clouds: 0.85 };
        return tw && tw.phase === 'warn' ? { top: '#5aa89a', horizon: '#eef0c0', tint: '#ecffdf', clouds: 0.7 } : null;
      },
      ambient: function (tw) { return tw && tw.phase === 'on' ? '#dcf6d4' : null; },
      veil: function () {
        var mine = this.me();
        return mine.fan ? { bg: 'radial-gradient(ellipse at center, rgba(93,255,106,0) 45%, rgba(40,190,60,0.85) 100%)', a: 0.75, html: '' } : null;
      },
      draw: function (renderer, dt, time) {
        var pen = this.pen(renderer), self = this, data = (this.extra() || {}).gaze || {}, st = this.state() || {}, tw = this.tw() || {};
        // the shields on their stands
        (data.shields || []).forEach(function (s, i) {
          if (!self.near(s, 140) || (st.s && !st.s[i])) return;
          var f = GR.child(GR.frame([s[0], s[1] + 4.2 + Math.sin(time * 1.6 + i) * 0.12, s[2]], s[3] * Math.PI / 2 + Math.sin(time * 0.7 + i) * 0.5, 1), [0, 0, 0], -0.12, 0, 0);
          pen.part(f, 'disc', [0, 0, 0], [3.4, 3.4, 0.34], GOLD, { m: 'metal' });
          pen.part(f, 'disc', [0, 0, 0.12], [2.8, 2.8, 0.3], '#cfefff', { m: 'glass' });
          pen.part(f, 'box', [0.3, 0.1, 0.32], [0.3, 2.2, 0.05], '#ffffff', { m: 'neon', rz: 0.6, a: 0.5 + 0.5 * Math.sin(time * 2 + i) });
          pen.part(f, 'disc', [0, 0, 0.3], [0.7, 0.7, 0.24], GOLD, { m: 'metal' });
          for (var k = 0; k < 8; k++) pen.part(f, 'sph', [Math.sin(k * TAU / 8) * 1.52, Math.cos(k * TAU / 8) * 1.52, 0.16], [0.24, 0.24, 0.2], '#c48c1e');
        });
        // the crate she is about to come out of
        if (this.phase() === 'warn' && tw.msg && tw.msg.p && this.near(tw.msg.p, 190)) {
          var c = tw.msg.p, beat = 0.5 + 0.5 * Math.sin(time * 9), f = GR.frame(c, 0, 1);
          pen.part(f, 'sph', [0, 3.4, 0], [9 + beat * 2, 8 + beat, 9 + beat * 2], GAZE, { m: 'neon', a: 0.16 + 0.1 * beat });
          pen.part(f, 'cyl', [0, 30, 0], [2.2 + beat, 60, 2.2 + beat], GAZE, { m: 'neon', a: 0.16 });
          for (var i = 0; i < 7; i++) {
            var k2 = (time * 0.9 + i / 7) % 1, a = i * 2.4;
            pen.part(GR.frame([c[0] + Math.sin(a + k2 * 3) * (1 + k2 * 3.4), c[1] + 1 + k2 * 9, c[2] + Math.cos(a + k2 * 3) * (1 + k2 * 3.4)], a, 1), 'box', [0, 0, 0], [0.5, 0.5, 0.5], GAZE, { m: 'neon', a: 1 - k2 });
          }
        }
        her.step(dt).forEach(function (m) {
          var stage = m.more[1] || 0, left = m.more[2] || 0;
          headNow = m.age < 0.05 ? m.more[0] : headNow + shortest(headNow, m.more[0]) * Math.min(1, dt * 9);
          grown = Math.min(1, m.age / 0.8);
          if (!trail.length) for (var i = 40; i > 0; i--) trail.push([m.p[0] - Math.sin(m.yaw) * i * 0.45, m.p[1], m.p[2] - Math.cos(m.yaw) * i * 0.45]);
          var tip = trail[trail.length - 1];
          if (Math.hypot(tip[0] - m.p[0], tip[2] - m.p[2]) > 0.3) { trail.push(m.p.slice()); if (trail.length > 90) trail.shift(); }
          if (self.near(m.p, 260)) drawHer(pen, m, time, stage, headNow, grown);
          if (stage === 1 || stage === 2) {
            if (time - fanAt > 0.12 || !fan.length) { fan = measure(self, m.p, m.more[0]); fanAt = time; }
            if (self.near(m.p, 220)) drawFan(pen, m.p, m.more[0], stage === 2 ? 1 : 1 - Math.pow(Math.min(1, left / WIND), 1.6) * 0.75, stage === 2);
            if (stage === 2 && state.look !== 1) { state.look = 1; self.play('pp_ol_look', m.p, 1); }
          } else state.look = 0;
        });
      }
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, at = K.seg;
    Intro.register('pp_olympus', {
      name: NAME, tagline: 'Do not look at the crate. Do not look at what was in the crate.', accent: ACCENT,
      cues: [[0.5, 'pp_ol_lyre1', 0.8], [1.8, 'pp_ol_lyre3', 0.8], [3.2, 'pp_ol_hiss', 0.7]], shakes: [[3.2, 3, 0.25]], tagY: 660, tagAt: 3.9,
      setup: function (r) {
        var d = { puffs: [] };
        for (var i = 0; i < 26; i++) d.puffs.push({ x: r() * VW, y: K.between(r, 520, 880), w: K.between(r, 120, 320), v: K.between(r, 8, 30) });
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH), i;
        sky.addColorStop(0, '#4a9ae8'); sky.addColorStop(1, '#ffe6d2');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        var rise = (1 - K.outCubic(at(t, 0.1, 2.6))) * 300;
        ctx.fillStyle = '#fff6e2';
        ctx.fillRect(360, 420 + rise, 880, 60); ctx.fillRect(330, 720 + rise, 940, 50);
        for (i = 0; i < 7; i++) ctx.fillRect(400 + i * 125, 480 + rise, 54, 240);
        ctx.beginPath(); ctx.moveTo(330, 420 + rise); ctx.lineTo(800, 290 + rise); ctx.lineTo(1270, 420 + rise); ctx.closePath(); ctx.fill();
        ctx.fillStyle = ACCENT; ctx.fillRect(360, 440 + rise, 880, 14);
        ctx.fillStyle = 'rgba(255,255,255,0.9)';
        d.puffs.forEach(function (p) { ctx.beginPath(); ctx.ellipse((p.x + t * p.v) % (VW + 300) - 150, p.y + 40, p.w, p.w * 0.36, 0, 0, TAU); ctx.fill(); });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase(), k = K.outBack(at(t, 3.1, 3.6), 1.6);
        if (k <= 0) return;
        ctx.save(); ctx.translate(800, 250); ctx.scale(k, k);
        var size = K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 92, 1150, 0.05);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = AEGEAN; ctx.fillRect(-640, -size * 0.8, 1280, size * 1.6);
        ctx.fillStyle = '#ffffff'; ctx.fillText(name, 0, 4);
        ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pp_olympus', {
      sky: { top: '#6cb4fa', horizon: '#ffe6d2', sun: [0.36, 0.7, 0.62], clouds: 0.5, tint: '#fff6ea' },
      camera: [[9, 6.5, 15], [0, 4.0, -2], 46],
      build: function (parts, k) {
        k.box([0, -0.25, 0], [90, 0.5, 70], '#fff6ea');
        k.box([0, 0.5, -9], [24, 1, 12], '#f6e9d0'); k.box([0, 9.6, -9], [22, 1.6, 10], '#fff6e2'); k.box([0, 10.8, -9], [23, 0.8, 11], ACCENT);
        for (var i = 0; i < 6; i++) k.shape('cyl', [-9 + i * 3.6, 5, -4.6], [1.5, 8, 1.5], '#fff6e2');
        k.attach(-4, 0, 2, 0.3, [{ t: 'cyl', p: [0, 1.3, 0], s: [2.0, 2.6, 2.0], c: TERRA }, { t: 'cyl', p: [0, 2.9, 0], s: [1.2, 0.6, 1.2], c: TERRA }]);
        k.attach(4, 0, 1, -0.3, [{ t: 'box', p: [0, 1.5, 0], s: [3, 3, 3], c: '#c89458' }, { t: 'box', p: [0, 1.6, 1.55], s: [1.6, 0.7, 0.1], c: GAZE, m: 'neon' }]);
      }
    });
  }
})(window);
