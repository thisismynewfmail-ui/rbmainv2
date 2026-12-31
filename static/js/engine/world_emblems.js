/* The event worlds' badge emblems (and any decal their maps paint).

   Loaded straight after textures.js on every page that draws badges -- the
   site's pages and the Game View -- because a badge can turn up anywhere
   (a profile, a toast, somebody's chest in another world).  Every emblem
   is a 128 x 128 sticker drawn with the same inked/stroked helpers as the
   originals in textures.js: keep the picture inside a circle of about 50
   round (64, 64), cream (CREAM) plus one or two strong colours.

   One section per world, in the order the worlds were added.

   A map that brings its own files (app/models/areas/) paints its badges'
   emblems in a slot of its own near the end of this file, and touches
   nothing outside it, so maps built side by side never edit the same lines:

     // ---- <world>: <id>

     emblem('em_rr_...', function (ctx) {
       // what the picture is, in a few words
       inked(ctx, circlePath(64, 64, 40), RR_GOLD);
     });

     // ---- end <id>

   Names start with the world's prefix: em_rr_, em_pp_, em_wd_, em_ss_ or
   em_pb_.  The helpers and every world's colours (RR_GOLD, pbSkull...) are
   there to be used.  But all of this is one function, and an emblem is not
   painted until its badge is first drawn: a colour or a helper of a slot's
   own belongs inside its painter, or is named after its map -- of two slots
   with a "var GOLD" each, both would be painted in the second one's.  (A
   decal the map wants for its walls goes in the map's own script, with
   Textures.registerPainter.) */
(function (global) {
  'use strict';
  var T = global.Textures;
  if (!T || !T.registerEmblem) return;
  var I = T.ink;
  var inked = I.inked, stroked = I.stroked, poly = I.poly, circlePath = I.circlePath;
  var CREAM = I.CREAM, INK = I.INK;
  var emblem = T.registerEmblem, painter = T.registerPainter;

  // ------------------------------------------------------------ Rail Rivals
  var RR_GOLD = '#ffc83a', RR_RED = '#e0402e', RR_BLUE = '#4a9ae8', RR_IRON = '#8a8f96';

  emblem('em_rr_nugget', function (ctx) {
    // a gold nugget on a heap of ore
    inked(ctx, poly([[20, 104], [40, 82], [64, 90], [90, 78], [110, 104]]), '#7a5a3a', 6);
    inked(ctx, poly([[34, 70], [48, 40], [76, 30], [98, 48], [94, 78], [64, 92], [42, 86]]), RR_GOLD);
    inked(ctx, poly([[52, 50], [70, 42], [64, 60]]), '#fff1a8', 3);
    inked(ctx, poly([[78, 60], [88, 56], [86, 70]]), '#fff1a8', 3);
  });

  emblem('em_rr_cart', function (ctx) {
    // an ore cart on its rails, heaped with gold
    stroked(ctx, function (g) { g.moveTo(10, 104); g.lineTo(118, 104); }, RR_IRON, 5);
    inked(ctx, poly([[26, 52], [102, 52], [94, 88], [34, 88]]), RR_RED);
    inked(ctx, poly([[34, 52], [48, 32], [62, 42], [76, 26], [94, 52]]), RR_GOLD, 6);
    inked(ctx, circlePath(44, 94, 10), '#3a3a3a', 6);
    inked(ctx, circlePath(84, 94, 10), '#3a3a3a', 6);
    stroked(ctx, function (g) { g.moveTo(30, 66); g.lineTo(98, 66); }, '#ffd8c8', 3);
  });

  emblem('em_rr_lever', function (ctx) {
    // a brake lever thrown back, its handle red
    inked(ctx, function (g) { g.rect(36, 88, 56, 20); }, RR_IRON);
    stroked(ctx, function (g) { g.moveTo(64, 92); g.lineTo(34, 30); }, '#cfd4da', 9);
    inked(ctx, circlePath(32, 26, 12), RR_RED, 6);
    stroked(ctx, function (g) { g.arc(64, 92, 34, -2.6, -1.4); }, RR_GOLD, 4);
    inked(ctx, poly([[92, 58], [104, 60], [96, 70]]), RR_GOLD, 4);
  });

  emblem('em_rr_brake', function (ctx) {
    // a spanner across a brake shoe, freed
    inked(ctx, function (g) { g.arc(64, 64, 38, 0.2 * Math.PI, 1.8 * Math.PI); g.lineTo(64, 64);
      g.closePath(); }, RR_IRON);
    inked(ctx, circlePath(64, 64, 14), '#3a3a3a', 6);
    stroked(ctx, function (g) { g.moveTo(26, 104); g.lineTo(98, 32); }, CREAM, 10);
    inked(ctx, function (g) { g.arc(102, 28, 13, 0.75 * Math.PI, 2.6 * Math.PI); g.closePath(); }, CREAM, 6);
    inked(ctx, poly([[88, 86], [110, 86], [99, 106]]), '#5ad06a', 5);
  });

  emblem('em_rr_shovel', function (ctx) {
    // a coal shovel over a fire
    inked(ctx, poly([[26, 112], [44, 76], [64, 96], [84, 70], [102, 112]]), '#ff8a2a', 6);
    inked(ctx, poly([[40, 112], [54, 92], [66, 106], [80, 90], [90, 112]]), RR_GOLD, 4);
    stroked(ctx, function (g) { g.moveTo(92, 18); g.lineTo(52, 74); }, '#c89a6a', 8);
    inked(ctx, poly([[38, 64], [62, 70], [52, 96], [28, 90]]), RR_IRON, 6);
    inked(ctx, function (g) { g.rect(84, 12, 20, 8); }, '#c89a6a', 5);
  });

  emblem('em_rr_star', function (ctx) {
    // a lawman's star
    var pts = [];
    for (var i = 0; i < 12; i++) {
      var a = -Math.PI / 2 + i * Math.PI / 6;
      var r = i % 2 ? 22 : 46;
      pts.push([64 + Math.cos(a) * r, 64 + Math.sin(a) * r]);
    }
    inked(ctx, poly(pts), RR_GOLD);
    for (var k = 0; k < 6; k++) {
      var b = -Math.PI / 2 + k * Math.PI / 3;
      inked(ctx, circlePath(64 + Math.cos(b) * 46, 64 + Math.sin(b) * 46, 6), RR_GOLD, 4);
    }
    inked(ctx, circlePath(64, 64, 13), CREAM, 5);
  });

  emblem('em_rr_camera', function (ctx) {
    // an old box camera, flash going off
    inked(ctx, function (g) { g.rect(24, 50, 80, 54); }, '#5a4030');
    inked(ctx, circlePath(64, 78, 18), RR_IRON, 6);
    inked(ctx, circlePath(64, 78, 8), '#2a2a3a', 4);
    inked(ctx, function (g) { g.rect(32, 40, 22, 12); }, '#5a4030', 5);
    inked(ctx, poly([[84, 12], [92, 32], [112, 30], [96, 42], [104, 60], [86, 48], [72, 58],
                     [76, 38], [62, 28], [80, 30]]), '#fff6c0', 4);
  });

  emblem('em_rr_signal', function (ctx) {
    // a semaphore signal, arm raised to danger
    inked(ctx, function (g) { g.rect(58, 26, 12, 86); }, RR_IRON);
    inked(ctx, function (g) { g.rect(44, 104, 40, 10); }, RR_IRON, 5);
    inked(ctx, poly([[66, 36], [112, 26], [114, 40], [68, 50]]), RR_RED);
    stroked(ctx, function (g) { g.moveTo(90, 30); g.lineTo(92, 44); }, CREAM, 4);
    inked(ctx, circlePath(46, 44, 12), '#ff4a3a', 5);
    inked(ctx, circlePath(46, 72, 12), '#5ae06a', 5);
  });

  emblem('em_rr_drift', function (ctx) {
    // a snowdrift with a shovel stuck in it
    inked(ctx, function (g) { g.moveTo(10, 108); g.bezierCurveTo(30, 56, 70, 52, 82, 74);
      g.bezierCurveTo(94, 62, 118, 80, 118, 108); g.closePath(); }, '#eef6ff');
    stroked(ctx, function (g) { g.moveTo(60, 72); g.lineTo(86, 16); }, '#c89a6a', 7);
    inked(ctx, poly([[46, 70], [70, 80], [62, 100], [40, 92]]), RR_IRON, 6);
    [[28, 30], [100, 36], [46, 18]].forEach(function (f) {
      stroked(ctx, function (g) {
        for (var k = 0; k < 3; k++) {
          var a = k * Math.PI / 3;
          g.moveTo(f[0] - Math.cos(a) * 9, f[1] - Math.sin(a) * 9);
          g.lineTo(f[0] + Math.cos(a) * 9, f[1] + Math.sin(a) * 9);
        }
      }, '#bfe4ff', 3);
    });
  });

  emblem('em_rr_bridge', function (ctx) {
    // a lift bridge: two towers, the span raised between them
    inked(ctx, function (g) { g.rect(18, 22, 16, 90); }, '#b8503a');
    inked(ctx, function (g) { g.rect(94, 22, 16, 90); }, '#b8503a');
    inked(ctx, function (g) { g.rect(12, 14, 104, 12); }, '#b8503a', 6);
    inked(ctx, function (g) { g.rect(34, 40, 60, 14); }, RR_IRON);
    stroked(ctx, function (g) { g.moveTo(44, 26); g.lineTo(44, 40); g.moveTo(84, 26);
      g.lineTo(84, 40); }, CREAM, 3);
    inked(ctx, function (g) { g.moveTo(34, 112); g.bezierCurveTo(54, 96, 74, 120, 94, 104);
      g.lineTo(94, 116); g.lineTo(34, 116); g.closePath(); }, '#4a9ae8', 5);
  });

  emblem('em_rr_canary', function (ctx) {
    // the miner's canary on its perch, a lamp beside it
    stroked(ctx, function (g) { g.moveTo(22, 96); g.lineTo(84, 96); }, '#c89a6a', 6);
    inked(ctx, function (g) { g.ellipse(52, 70, 22, 17, -0.2, 0, Math.PI * 2); }, '#ffe14a');
    inked(ctx, circlePath(66, 50, 12), '#ffe14a');
    inked(ctx, poly([[76, 48], [88, 52], [76, 56]]), '#ff9a2a', 3);
    inked(ctx, poly([[30, 72], [16, 82], [32, 84]]), '#ffe14a', 5);
    inked(ctx, circlePath(68, 47, 2.5), '#2a2a2a', 2);
    inked(ctx, function (g) { g.rect(92, 52, 22, 32); }, '#ffb347', 6);
    inked(ctx, function (g) { g.rect(90, 44, 26, 8); }, RR_IRON, 5);
  });

  emblem('em_rr_map', function (ctx) {
    // a folded railroad map, four lines crossing it
    inked(ctx, poly([[14, 30], [44, 20], [84, 30], [114, 20], [114, 98], [84, 108], [44, 98],
                     [14, 108]]), '#f2e2b8');
    stroked(ctx, function (g) { g.moveTo(44, 20); g.lineTo(44, 98); g.moveTo(84, 30);
      g.lineTo(84, 108); }, '#c8b088', 3);
    stroked(ctx, function (g) { g.moveTo(22, 88); g.bezierCurveTo(50, 80, 60, 40, 104, 36); }, RR_RED, 5);
    stroked(ctx, function (g) { g.moveTo(22, 40); g.bezierCurveTo(50, 50, 70, 90, 104, 90); }, RR_BLUE, 5);
    inked(ctx, circlePath(63, 64, 7), RR_GOLD, 4);
  });

  // the newer lines' twists
  emblem('em_rr_spike', function (ctx) {
    // the golden spike driven into a tie, a maul resting on it
    inked(ctx, function (g) { g.rect(14, 82, 100, 20); }, '#8a6040');
    stroked(ctx, function (g) { g.moveTo(14, 78); g.lineTo(114, 78); }, RR_IRON, 6);
    inked(ctx, poly([[56, 22], [72, 22], [70, 76], [64, 88], [58, 76]]), RR_GOLD);
    inked(ctx, function (g) { g.rect(50, 16, 28, 10); }, RR_GOLD, 5);
    stroked(ctx, function (g) { g.moveTo(84, 30); g.lineTo(112, 62); }, '#c89a6a', 6);
    inked(ctx, poly([[74, 20], [94, 14], [100, 32], [80, 38]]), RR_IRON, 5);
  });

  emblem('em_rr_claim', function (ctx) {
    // a rail carried off over a shoulder, a crowbar crossed behind it
    stroked(ctx, function (g) { g.moveTo(22, 102); g.lineTo(104, 24); }, '#5a5048', 7);
    inked(ctx, poly([[14, 78], [100, 30], [108, 42], [22, 90]]), RR_IRON);
    stroked(ctx, function (g) { g.moveTo(26, 82); g.lineTo(100, 40); }, '#d8dce2', 3);
    inked(ctx, poly([[96, 92], [112, 84], [118, 96], [102, 106]]), RR_RED, 5);
    stroked(ctx, function (g) { g.moveTo(40, 26); g.lineTo(52, 40); g.moveTo(52, 26); g.lineTo(40, 40); }, RR_RED, 5);
  });

  emblem('em_rr_freight', function (ctx) {
    // a through freight head on: the smokebox, the headlamp blazing, the
    // pilot, and a telegraph key's spark beside it
    stroked(ctx, function (g) {
      g.moveTo(64, 24); g.lineTo(64, 8); g.moveTo(44, 30); g.lineTo(32, 18); g.moveTo(84, 30); g.lineTo(96, 18);
    }, RR_GOLD, 5);
    inked(ctx, circlePath(64, 66, 32), '#2a2a2e');
    inked(ctx, circlePath(64, 66, 16), '#4a4a50', 4);
    inked(ctx, circlePath(64, 34, 11), RR_GOLD, 5);
    inked(ctx, poly([[30, 96], [98, 96], [84, 116], [44, 116]]), RR_RED, 5);
    stroked(ctx, function (g) {
      g.moveTo(52, 98); g.lineTo(56, 114); g.moveTo(64, 98); g.lineTo(64, 114); g.moveTo(76, 98); g.lineTo(72, 114);
    }, INK, 3);
    inked(ctx, poly([[104, 44], [116, 44], [108, 60], [118, 60], [100, 84], [106, 64], [98, 64]]), RR_GOLD, 4);
  });

  emblem('em_rr_bells', function (ctx) {
    // a crossing signal: the crossbuck, the two lamps, the bell on top
    inked(ctx, function (g) { g.rect(60, 30, 8, 86); }, CREAM, 5);
    inked(ctx, poly([[22, 34], [30, 26], [106, 82], [98, 90]]), CREAM, 5);
    inked(ctx, poly([[98, 26], [106, 34], [30, 90], [22, 82]]), CREAM, 5);
    inked(ctx, circlePath(64, 18, 9), RR_GOLD, 4);
    inked(ctx, circlePath(40, 100, 11), RR_RED, 4);
    inked(ctx, circlePath(88, 100, 11), '#5a1a14', 4);
    stroked(ctx, function (g) { g.moveTo(14, 100); g.lineTo(24, 100); g.moveTo(16, 88); g.lineTo(24, 92); g.moveTo(16, 112); g.lineTo(24, 108); }, RR_RED, 4);
  });

  emblem('em_rr_longhorn', function (ctx) {
    // a longhorn's head, horns spread wide, dust kicking up under it
    stroked(ctx, function (g) {
      g.moveTo(56, 44); g.quadraticCurveTo(30, 40, 10, 22); g.moveTo(72, 44); g.quadraticCurveTo(98, 40, 118, 22);
    }, '#f2e6c8', 8);
    stroked(ctx, function (g) { g.moveTo(16, 26); g.lineTo(8, 18); g.moveTo(112, 26); g.lineTo(120, 18); }, INK, 5);
    inked(ctx, poly([[46, 40], [82, 40], [86, 62], [76, 100], [64, 110], [52, 100], [42, 62]]), '#8a5a3a', 5);
    inked(ctx, poly([[56, 84], [72, 84], [70, 104], [58, 104]]), '#c8906a', 3);
    inked(ctx, circlePath(54, 60, 5), INK, 2);
    inked(ctx, circlePath(74, 60, 5), INK, 2);
    inked(ctx, poly([[46, 40], [64, 34], [82, 40], [64, 52]]), '#f2f2ee', 3);
    stroked(ctx, function (g) {
      g.moveTo(20, 118); g.quadraticCurveTo(34, 106, 44, 118); g.moveTo(84, 118); g.quadraticCurveTo(96, 106, 110, 118);
    }, '#c8a070', 5);
  });

  emblem('em_rr_hoof', function (ctx) {
    // a horseshoe, nails and all, with speed lines off it
    stroked(ctx, function (g) {
      g.moveTo(38, 108); g.lineTo(34, 64); g.quadraticCurveTo(34, 22, 72, 22);
      g.quadraticCurveTo(110, 22, 110, 64); g.lineTo(106, 108);
    }, '#8a8a92', 16);
    stroked(ctx, function (g) {
      g.moveTo(38, 108); g.lineTo(34, 64); g.quadraticCurveTo(34, 22, 72, 22);
      g.quadraticCurveTo(110, 22, 110, 64); g.lineTo(106, 108);
    }, '#c8c8d0', 8);
    [[40, 90], [38, 66], [50, 38], [94, 38], [106, 66], [104, 90]].forEach(function (n) {
      inked(ctx, circlePath(n[0], n[1], 3), INK, 1);
    });
    stroked(ctx, function (g) {
      g.moveTo(4, 50); g.lineTo(20, 50); g.moveTo(2, 70); g.lineTo(18, 70); g.moveTo(6, 90); g.lineTo(22, 90);
    }, RR_GOLD, 5);
  });

  emblem('em_rr_gusher', function (ctx) {
    // a derrick with its well come in: the black plume, fire at its foot
    stroked(ctx, function (g) {
      g.moveTo(40, 116); g.lineTo(58, 30); g.lineTo(70, 30); g.lineTo(88, 116);
      g.moveTo(46, 90); g.lineTo(82, 90); g.moveTo(51, 64); g.lineTo(77, 64); g.moveTo(55, 44); g.lineTo(73, 44);
    }, '#8a6040', 6);
    inked(ctx, function (g) {
      g.moveTo(58, 30); g.quadraticCurveTo(40, 8, 26, 20); g.quadraticCurveTo(44, 2, 64, 6);
      g.quadraticCurveTo(86, 0, 102, 18); g.quadraticCurveTo(86, 10, 70, 30); g.closePath();
    }, '#1a1614');
    inked(ctx, poly([[30, 116], [40, 96], [48, 108], [60, 88], [70, 106], [80, 92], [92, 116]]), '#ff8a2a', 4);
    inked(ctx, poly([[46, 116], [54, 104], [62, 112], [72, 102], [78, 116]]), '#ffd84a', 3);
  });

  emblem('em_rr_valve', function (ctx) {
    // a wellhead's valve wheel, spun shut
    inked(ctx, function (g) { g.rect(56, 70, 16, 46); }, '#5a5a62', 5);
    inked(ctx, circlePath(64, 50, 34), RR_RED, 6);
    inked(ctx, circlePath(64, 50, 22), '#2a2a2e', 4);
    stroked(ctx, function (g) {
      g.moveTo(64, 18); g.lineTo(64, 82); g.moveTo(32, 50); g.lineTo(96, 50);
      g.moveTo(41, 27); g.lineTo(87, 73); g.moveTo(87, 27); g.lineTo(41, 73);
    }, RR_RED, 6);
    inked(ctx, circlePath(64, 50, 8), RR_GOLD, 3);
  });

  emblem('em_rr_points', function (ctx) {
    // a zig-zag's points: the line splitting in two, the ground-frame lever
    // thrown over, a prayer flag fluttering off its handle
    stroked(ctx, function (g) {
      g.moveTo(12, 108); g.lineTo(58, 74); g.lineTo(116, 74);
      g.moveTo(58, 74); g.lineTo(108, 108);
    }, RR_IRON, 7);
    inked(ctx, function (g) { g.rect(54, 92, 30, 16); }, '#5a4a3e', 5);
    stroked(ctx, function (g) { g.moveTo(69, 94); g.lineTo(42, 30); }, '#cfd4da', 8);
    inked(ctx, circlePath(40, 26, 11), RR_RED, 5);
    inked(ctx, poly([[46, 34], [74, 28], [70, 44], [50, 46]]), '#2f6ad8', 4);
    inked(ctx, poly([[74, 28], [98, 24], [92, 40], [70, 44]]), '#f2c42a', 4);
  });

  emblem('em_rr_wrongroad', function (ctx) {
    // a buffer stop at the end of a headshunt, an arrow bent back on itself
    stroked(ctx, function (g) { g.moveTo(10, 100); g.lineTo(100, 100); }, RR_IRON, 6);
    inked(ctx, function (g) { g.rect(92, 70, 20, 34); }, '#6a4a30', 5);
    inked(ctx, function (g) { g.rect(86, 66, 32, 10); }, RR_RED, 4);
    inked(ctx, circlePath(102, 56, 7), '#ff5a3a', 4);
    stroked(ctx, function (g) {
      g.moveTo(18, 82); g.lineTo(62, 82); g.quadraticCurveTo(84, 82, 84, 60);
      g.quadraticCurveTo(84, 40, 62, 40); g.lineTo(30, 40);
    }, RR_GOLD, 8);
    inked(ctx, poly([[16, 40], [36, 26], [36, 54]]), RR_GOLD, 4);
  });

  emblem('em_rr_firebreak', function (ctx) {
    // a corrugated firebreak tank on its stand, the hose throwing an arc of
    // water down onto the line, flames dying in front of it
    inked(ctx, function (g) { g.rect(14, 30, 34, 38); }, '#aab0b2', 5);
    stroked(ctx, function (g) {
      for (var y = 40; y < 68; y += 9) { g.moveTo(16, y); g.lineTo(46, y); }
    }, '#80878a', 3);
    stroked(ctx, function (g) { g.moveTo(20, 68); g.lineTo(18, 100); g.moveTo(42, 68); g.lineTo(44, 100); },
            '#543923', 6);
    stroked(ctx, function (g) { g.moveTo(48, 52); g.quadraticCurveTo(86, 26, 104, 76); }, '#5ab4f0', 8);
    stroked(ctx, function (g) { g.moveTo(10, 104); g.lineTo(118, 104); }, RR_IRON, 6);
    inked(ctx, poly([[92, 102], [98, 84], [104, 96], [110, 80], [116, 102]]), '#ff8a2a', 4);
    inked(ctx, circlePath(100, 88, 5), '#cfe8ff', 3);
  });

  emblem('em_rr_backburn', function (ctx) {
    // a drip torch tipped over the spinifex, a line of fire running off
    stroked(ctx, function (g) { g.moveTo(26, 30); g.lineTo(58, 62); }, '#7a7a7a', 6);
    inked(ctx, function (g) { g.moveTo(14, 18); g.lineTo(40, 10); g.lineTo(48, 34); g.lineTo(22, 42); g.closePath(); },
          RR_RED, 5);
    inked(ctx, circlePath(62, 66, 7), '#ffd23a', 4);
    [[54, 104], [76, 104], [98, 104]].forEach(function (p, i) {
      var h = 30 - i * 6;
      inked(ctx, poly([[p[0] - 10, p[1]], [p[0] - 4, p[1] - h * 0.6], [p[0], p[1] - h], [p[0] + 5, p[1] - h * 0.5],
                       [p[0] + 10, p[1]]]), i === 0 ? '#ff5a1e' : '#ff9a2a', 4);
    });
    stroked(ctx, function (g) { g.moveTo(10, 108); g.lineTo(118, 108); }, '#c8b04a', 6);
  });

  emblem('em_rr_ferry', function (ctx) {
    // a chain ferry on dark water, the cart on its deck, the chain running
    // bank to bank
    inked(ctx, function (g) { g.rect(8, 86, 112, 30); }, '#2e5a5e', 4);
    stroked(ctx, function (g) { g.moveTo(6, 78); g.quadraticCurveTo(64, 96, 122, 78); }, '#2a2a2a', 4);
    inked(ctx, poly([[22, 76], [106, 76], [98, 94], [30, 94]]), '#5a4a3a', 5);
    inked(ctx, function (g) { g.rect(46, 44, 36, 26); }, RR_RED, 5);
    inked(ctx, function (g) { g.rect(52, 34, 24, 10); }, RR_GOLD, 4);
    inked(ctx, circlePath(52, 72, 5), RR_IRON, 3);
    inked(ctx, circlePath(76, 72, 5), RR_IRON, 3);
  });

  emblem('em_rr_castoff', function (ctx) {
    // a winch's capstan with its bars, the chain paying out, an arrow off
    // across the water
    inked(ctx, circlePath(40, 64, 20), '#6a5038', 5);
    stroked(ctx, function (g) {
      g.moveTo(14, 64); g.lineTo(66, 64); g.moveTo(40, 38); g.lineTo(40, 90);
    }, '#c8a070', 6);
    inked(ctx, function (g) { g.rect(10, 96, 108, 18); }, '#2e5a5e', 4);
    stroked(ctx, function (g) { g.moveTo(58, 72); g.quadraticCurveTo(80, 92, 104, 72); }, '#2a2a2a', 4);
    inked(ctx, poly([[92, 50], [118, 62], [92, 74]]), RR_GOLD, 4);
    stroked(ctx, function (g) { g.moveTo(70, 62); g.lineTo(96, 62); }, RR_GOLD, 7);
  });

  emblem('em_rr_lava', function (ctx) {
    // a volcano pouring a river of lava across a line of rails
    inked(ctx, poly([[16, 84], [50, 22], [78, 22], [112, 84]]), '#4a4440', 5);
    inked(ctx, poly([[52, 22], [58, 12], [70, 12], [76, 22]]), '#ff6a1a', 4);
    stroked(ctx, function (g) { g.moveTo(64, 24); g.quadraticCurveTo(54, 60, 74, 108); }, '#ff7a1a', 12);
    stroked(ctx, function (g) { g.moveTo(64, 24); g.quadraticCurveTo(54, 60, 74, 108); }, '#ffd24a', 4);
    stroked(ctx, function (g) { g.moveTo(8, 96); g.lineTo(120, 96); g.moveTo(8, 106); g.lineTo(120, 106); }, RR_IRON, 4);
  });

  emblem('em_rr_diverter', function (ctx) {
    // the diverter's fork, its gate swung, the big wheel beside it
    stroked(ctx, function (g) { g.moveTo(64, 10); g.lineTo(64, 48); g.lineTo(24, 96); g.moveTo(64, 48); g.lineTo(104, 96); },
            '#ff7a1a', 10);
    inked(ctx, poly([[60, 50], [68, 50], [92, 82], [84, 88]]), '#5a5a5a', 4);
    inked(ctx, circlePath(28, 40, 16), '#6a5038', 5);
    stroked(ctx, function (g) { g.moveTo(12, 40); g.lineTo(44, 40); g.moveTo(28, 24); g.lineTo(28, 56); }, '#c8a070', 5);
  });

  emblem('em_rr_dragon', function (ctx) {
    // the dance dragon's head, horns back, jaws open, a gold pearl before it
    inked(ctx, poly([[30, 92], [26, 56], [44, 34], [78, 30], [104, 48], [108, 66], [88, 72], [96, 90], [62, 100]]),
          '#d8282a', 5);
    inked(ctx, poly([[44, 36], [30, 14], [56, 30]]), '#f2c42a', 4);
    inked(ctx, poly([[66, 30], [62, 8], [80, 30]]), '#f2c42a', 4);
    inked(ctx, circlePath(70, 52, 8), '#ffffff', 3);
    inked(ctx, circlePath(72, 52, 3.5), INK, 2);
    stroked(ctx, function (g) { g.moveTo(88, 72); g.quadraticCurveTo(110, 84, 118, 104); }, '#f2c42a', 4);
    inked(ctx, circlePath(108, 22, 10), '#ffd24a', 4);
  });

  emblem('em_rr_firecracker', function (ctx) {
    // a string of firecrackers popping, a cart wheel racing ahead of the smoke
    stroked(ctx, function (g) { g.moveTo(20, 10); g.quadraticCurveTo(36, 50, 22, 98); }, '#8a6a3a', 4);
    for (var i = 0; i < 5; i++) {
      inked(ctx, poly([[26 + (i % 2) * 6, 22 + i * 16], [44 + (i % 2) * 6, 18 + i * 16], [46 + (i % 2) * 6, 28 + i * 16],
                       [28 + (i % 2) * 6, 32 + i * 16]]), '#d8282a', 3);
    }
    inked(ctx, poly([[64, 60], [74, 44], [78, 62], [96, 54], [84, 70], [100, 82], [80, 80], [76, 100], [68, 80], [52, 86],
                     [62, 70]]), '#ffd24a', 4);
    inked(ctx, circlePath(96, 100, 14), '#6a5038', 5);
    stroked(ctx, function (g) { g.moveTo(82, 100); g.lineTo(110, 100); g.moveTo(96, 86); g.lineTo(96, 114); }, '#c8a070', 4);
  });

  emblem('em_rr_coo', function (ctx) {
    // a Highland coo's shaggy ginger head, long horns swept up, fringe over its eyes
    stroked(ctx, function (g) { g.moveTo(44, 46); g.quadraticCurveTo(14, 46, 10, 18); }, '#f2e6c8', 7);
    stroked(ctx, function (g) { g.moveTo(84, 46); g.quadraticCurveTo(114, 46, 118, 18); }, '#f2e6c8', 7);
    inked(ctx, poly([[40, 40], [88, 40], [96, 62], [86, 96], [74, 112], [54, 112], [42, 96], [32, 62]]), '#c8642a', 5);
    inked(ctx, poly([[38, 42], [64, 36], [90, 42], [88, 62], [78, 56], [70, 66], [62, 56], [52, 66], [46, 56], [40, 62]]),
          '#e08a3e', 4);
    inked(ctx, poly([[52, 98], [76, 98], [80, 112], [48, 112]]), '#8a4a2a', 4);
    inked(ctx, circlePath(58, 106, 2.5), INK, 2);
    inked(ctx, circlePath(70, 106, 2.5), INK, 2);
  });

  // ------------------------------------------------------------- Prop Panic
  var PP_PINK = '#f06a8a', PP_GOLD = '#ffc83a', PP_BLUE = '#5aa0f0', PP_GREEN = '#6ac860';

  function ppEyes(ctx, x, y, gap, r) {
    // a pair of googly eyes: the thing is not what it seems
    [x - gap, x + gap].forEach(function (cx) {
      inked(ctx, circlePath(cx, y, r), '#ffffff', 4);
      inked(ctx, circlePath(cx + r * 0.25, y + r * 0.2, r * 0.45), INK, 2);
    });
  }

  emblem('em_pp_house', function (ctx) {
    // a cottage with a lit window
    inked(ctx, poly([[24, 60], [64, 24], [104, 60]]), '#c0563a');
    inked(ctx, poly([[32, 58], [96, 58], [96, 106], [32, 106]]), CREAM);
    inked(ctx, poly([[56, 78], [72, 78], [72, 106], [56, 106]]), '#7a4a2a', 5);
    inked(ctx, poly([[38, 66], [50, 66], [50, 78], [38, 78]]), PP_GOLD, 4);
    inked(ctx, poly([[78, 66], [90, 66], [90, 78], [78, 78]]), PP_GOLD, 4);
  });

  emblem('em_pp_still', function (ctx) {
    // a teapot keeping very still, eyes open
    inked(ctx, function (g) { g.ellipse(60, 74, 34, 26, 0, 0, Math.PI * 2); }, CREAM);
    inked(ctx, poly([[92, 70], [112, 52], [116, 58], [98, 80]]), CREAM, 6);
    stroked(ctx, function (g) { g.arc(28, 74, 12, Math.PI * 0.5, Math.PI * 1.5); }, CREAM, 6);
    inked(ctx, poly([[46, 46], [74, 46], [74, 52], [46, 52]]), PP_PINK, 5);
    inked(ctx, circlePath(60, 40, 6), PP_PINK, 4);
    ppEyes(ctx, 60, 72, 11, 8);
  });

  emblem('em_pp_eye', function (ctx) {
    // a watching eye under a magnifier's rim
    inked(ctx, function (g) {
      g.moveTo(16, 64); g.quadraticCurveTo(64, 20, 112, 64); g.quadraticCurveTo(64, 108, 16, 64);
    }, CREAM);
    inked(ctx, circlePath(64, 64, 20), PP_BLUE, 5);
    inked(ctx, circlePath(64, 64, 9), INK, 2);
    inked(ctx, circlePath(58, 58, 4), '#ffffff', 1);
  });

  emblem('em_pp_horn', function (ctx) {
    // a party horn blowing notes
    inked(ctx, poly([[20, 84], [72, 52], [80, 64], [24, 96]]), PP_GOLD);
    inked(ctx, poly([[72, 44], [92, 34], [96, 82], [80, 72]]), PP_PINK);
    stroked(ctx, function (g) { g.moveTo(100, 36); g.lineTo(108, 28); }, CREAM, 4);
    inked(ctx, circlePath(104, 54, 6), CREAM, 4);
    inked(ctx, circlePath(108, 76, 5), CREAM, 4);
  });

  emblem('em_pp_dare', function (ctx) {
    // a lamp sticking its tongue out at a looming shadow
    inked(ctx, poly([[40, 34], [88, 34], [98, 62], [30, 62]]), PP_GOLD);
    stroked(ctx, function (g) { g.moveTo(64, 62); g.lineTo(64, 104); }, '#a8a8a8', 6);
    inked(ctx, poly([[46, 104], [82, 104], [80, 112], [48, 112]]), '#7a7a7a', 4);
    ppEyes(ctx, 64, 46, 10, 6);
    inked(ctx, function (g) { g.ellipse(64, 58, 6, 8, 0, 0, Math.PI); }, PP_PINK, 3);
  });

  emblem('em_pp_duck', function (ctx) {
    // a rubber duck and its double
    [[44, 0.85, '#d8b020'], [70, 1, PP_GOLD]].forEach(function (d) {
      var x = d[0], k = d[1];
      inked(ctx, function (g) { g.ellipse(x, 84, 26 * k, 18 * k, 0, 0, Math.PI * 2); }, d[2]);
      inked(ctx, circlePath(x + 12 * k, 60, 14 * k), d[2]);
      inked(ctx, poly([[x + 24 * k, 60], [x + 38 * k, 64], [x + 24 * k, 68]]), '#f08a2a', 4);
      inked(ctx, circlePath(x + 15 * k, 56, 3), INK, 1);
    });
  });

  emblem('em_pp_last', function (ctx) {
    // the last one standing, under a spotlight
    inked(ctx, poly([[50, 14], [78, 14], [104, 110], [24, 110]]), 'rgba(255,240,180,0.55)', 3);
    inked(ctx, function (g) { g.ellipse(64, 104, 34, 8, 0, 0, Math.PI * 2); }, '#fff0b0', 4);
    inked(ctx, poly([[52, 64], [76, 64], [80, 102], [48, 102]]), PP_PINK);
    inked(ctx, circlePath(64, 54, 12), PP_PINK);
    ppEyes(ctx, 64, 78, 7, 5);
  });

  emblem('em_pp_broom', function (ctx) {
    // a broom sweeping up dust bunnies
    stroked(ctx, function (g) { g.moveTo(96, 16); g.lineTo(58, 76); }, '#a07a52', 7);
    inked(ctx, poly([[50, 70], [70, 82], [62, 112], [24, 98]]), PP_GOLD);
    stroked(ctx, function (g) { g.moveTo(40, 94); g.lineTo(56, 104); g.moveTo(48, 84); g.lineTo(62, 92); },
            '#c89a20', 3);
    inked(ctx, circlePath(96, 100, 9), '#c8c0b8', 4);
    inked(ctx, circlePath(108, 90, 6), '#c8c0b8', 4);
  });

  emblem('em_pp_mask', function (ctx) {
    // a masquerade mask
    inked(ctx, function (g) {
      g.moveTo(16, 56); g.quadraticCurveTo(40, 34, 64, 50); g.quadraticCurveTo(88, 34, 112, 56);
      g.quadraticCurveTo(108, 86, 82, 84); g.quadraticCurveTo(64, 78, 46, 84);
      g.quadraticCurveTo(20, 86, 16, 56);
    }, PP_PINK);
    inked(ctx, function (g) { g.ellipse(42, 62, 10, 7, 0, 0, Math.PI * 2); }, INK, 2);
    inked(ctx, function (g) { g.ellipse(86, 62, 10, 7, 0, 0, Math.PI * 2); }, INK, 2);
    inked(ctx, poly([[100, 44], [118, 20], [110, 48]]), PP_GOLD, 4);
  });

  emblem('em_pp_cat', function (ctx) {
    // Mittens, staring
    inked(ctx, poly([[30, 40], [40, 14], [56, 34]]), '#e88a3a');
    inked(ctx, poly([[72, 34], [88, 14], [98, 40]]), '#e88a3a');
    inked(ctx, circlePath(64, 66, 38), '#e88a3a');
    [[48, 62], [80, 62]].forEach(function (e) {
      inked(ctx, function (g) { g.ellipse(e[0], e[1], 9, 11, 0, 0, Math.PI * 2); }, '#c8ff6a', 4);
      inked(ctx, function (g) { g.ellipse(e[0], e[1], 2, 8, 0, 0, Math.PI * 2); }, INK, 1);
    });
    inked(ctx, poly([[58, 80], [70, 80], [64, 86]]), PP_PINK, 3);
  });

  emblem('em_pp_owl', function (ctx) {
    // an owl with a torch beam
    inked(ctx, poly([[64, 64], [118, 40], [118, 88]]), 'rgba(255,240,170,0.7)', 3);
    inked(ctx, function (g) { g.ellipse(48, 72, 30, 36, 0, 0, Math.PI * 2); }, '#8a6a4a');
    inked(ctx, poly([[24, 44], [32, 26], [42, 40]]), '#8a6a4a', 5);
    inked(ctx, poly([[54, 40], [64, 26], [72, 44]]), '#8a6a4a', 5);
    inked(ctx, circlePath(38, 62, 9), PP_GOLD, 4);
    inked(ctx, circlePath(60, 62, 9), PP_GOLD, 4);
    inked(ctx, poly([[46, 72], [52, 72], [49, 80]]), '#f08a2a', 3);
  });

  emblem('em_pp_tag', function (ctx) {
    // a price tag on its string
    inked(ctx, poly([[30, 50], [54, 26], [104, 26], [104, 102], [54, 102], [30, 78]]), PP_GOLD);
    inked(ctx, circlePath(48, 64, 6), CREAM, 4);
    stroked(ctx, function (g) { g.moveTo(66, 50); g.lineTo(92, 50); g.moveTo(66, 66); g.lineTo(88, 66); },
            '#c83a2a', 5);
    stroked(ctx, function (g) { g.moveTo(42, 64); g.quadraticCurveTo(24, 40, 14, 22); }, CREAM, 3);
  });

  emblem('em_pp_alarm', function (ctx) {
    // a ringing alarm bell
    inked(ctx, function (g) {
      g.moveTo(36, 88); g.quadraticCurveTo(36, 30, 64, 30); g.quadraticCurveTo(92, 30, 92, 88);
      g.lineTo(100, 96); g.lineTo(28, 96); g.closePath();
    }, '#e8402e');
    inked(ctx, circlePath(64, 102, 8), PP_GOLD, 4);
    stroked(ctx, function (g) { g.moveTo(18, 52); g.lineTo(10, 46); g.moveTo(110, 52); g.lineTo(118, 46); },
            PP_GOLD, 4);
    stroked(ctx, function (g) { g.moveTo(16, 70); g.lineTo(6, 70); g.moveTo(112, 70); g.lineTo(122, 70); },
            PP_GOLD, 4);
  });

  emblem('em_pp_map', function (ctx) {
    // four rooms on a floor plan, each with a tick
    inked(ctx, poly([[18, 22], [110, 22], [110, 106], [18, 106]]), CREAM);
    stroked(ctx, function (g) { g.moveTo(64, 22); g.lineTo(64, 106); g.moveTo(18, 64); g.lineTo(110, 64); },
            '#8a7a6a', 4);
    [[40, 44, PP_PINK], [88, 44, PP_GOLD], [40, 86, PP_BLUE], [88, 86, PP_GREEN]].forEach(function (c) {
      stroked(ctx, function (g) { g.moveTo(c[0] - 10, c[1]); g.lineTo(c[0] - 2, c[1] + 8); g.lineTo(c[0] + 12, c[1] - 8); },
              c[2], 5);
    });
  });

  // (the newer places' twists, one emblem each)
  emblem('em_pp_wand', function (ctx) {
    // a wand with a star at its tip and a teapot-shaped puff of magic
    stroked(ctx, function (g) { g.moveTo(22, 108); g.lineTo(78, 52); }, '#5a3a24', 9);
    stroked(ctx, function (g) { g.moveTo(66, 64); g.lineTo(78, 52); }, CREAM, 9);
    inked(ctx, poly([[88, 14], [95, 32], [114, 33], [99, 45], [104, 64], [88, 53], [72, 64], [77, 45],
                     [62, 33], [81, 32]]), PP_GOLD, 4);
    inked(ctx, circlePath(40, 44, 9), '#b48aff', 4);
    inked(ctx, circlePath(28, 66, 6), '#b48aff', 3);
    inked(ctx, circlePath(108, 88, 7), '#b48aff', 3);
  });

  emblem('em_pp_clipboard', function (ctx) {
    // the inspector's clipboard, a red cross on the list, a chef's hat behind
    inked(ctx, function (g) { g.ellipse(84, 30, 22, 16, 0, 0, Math.PI * 2); }, CREAM, 5);
    inked(ctx, poly([[70, 36], [98, 36], [96, 52], [72, 52]]), CREAM, 5);
    inked(ctx, poly([[28, 28], [86, 28], [86, 112], [28, 112]]), '#a07a52');
    inked(ctx, poly([[36, 38], [78, 38], [78, 104], [36, 104]]), CREAM, 3);
    inked(ctx, poly([[46, 20], [68, 20], [68, 32], [46, 32]]), '#8a8f96', 4);
    stroked(ctx, function (g) { g.moveTo(44, 54); g.lineTo(70, 54); g.moveTo(44, 70); g.lineTo(70, 70); },
            '#8a7a6a', 3);
    stroked(ctx, function (g) { g.moveTo(46, 80); g.lineTo(66, 100); g.moveTo(66, 80); g.lineTo(46, 100); },
            '#d8402a', 6);
  });

  emblem('em_pp_tornado', function (ctx) {
    // a twister over a red barn
    inked(ctx, function (g) { g.moveTo(22, 108); g.lineTo(22, 84); g.lineTo(44, 70); g.lineTo(66, 84); g.lineTo(66, 108); g.closePath(); }, '#c8343a', 4);
    stroked(ctx, function (g) { g.moveTo(32, 108); g.lineTo(32, 92); g.lineTo(56, 92); g.lineTo(56, 108); }, '#f4f0e8', 3);
    inked(ctx, function (g) { g.moveTo(70, 18); g.lineTo(118, 18); g.lineTo(104, 44); g.lineTo(96, 70); g.lineTo(90, 100); g.lineTo(84, 70); g.lineTo(76, 44); g.closePath(); }, '#8a8a92', 4);
    stroked(ctx, function (g) { g.moveTo(74, 28); g.lineTo(114, 28); g.moveTo(80, 44); g.lineTo(104, 44); g.moveTo(84, 60); g.lineTo(98, 60); }, '#5a5a62', 3);
    inked(ctx, circlePath(104, 84, 5), '#c8a048', 2);
  });

  emblem('em_pp_masks', function (ctx) {
    // comedy and tragedy, gilt ribbons
    inked(ctx, function (g) { g.ellipse(48, 56, 26, 32, -0.2, 0, Math.PI * 2); }, '#f4ecd8', 4);
    inked(ctx, function (g) { g.ellipse(84, 70, 24, 30, 0.25, 0, Math.PI * 2); }, '#c8243a', 4);
    stroked(ctx, function (g) { g.moveTo(34, 66); g.quadraticCurveTo(48, 80, 62, 64); }, '#1a1a1a', 4);
    inked(ctx, circlePath(38, 48, 4), '#1a1a1a', 2);
    inked(ctx, circlePath(58, 46, 4), '#1a1a1a', 2);
    stroked(ctx, function (g) { g.moveTo(72, 86); g.quadraticCurveTo(84, 74, 96, 86); }, '#1a1a1a', 4);
    inked(ctx, circlePath(76, 62, 4), '#1a1a1a', 2);
    inked(ctx, circlePath(94, 66, 4), '#1a1a1a', 2);
    stroked(ctx, function (g) { g.moveTo(20, 100); g.quadraticCurveTo(64, 116, 108, 100); }, '#e0b040', 5);
  });

  emblem('em_pp_cuckoo', function (ctx) {
    // a cuckoo clock, its little door open and the bird out, pointing
    inked(ctx, poly([[64, 12], [108, 46], [96, 46], [96, 104], [32, 104], [32, 46], [20, 46]]), '#7a4a2a', 4);
    inked(ctx, circlePath(64, 66, 18), '#f4ecd8', 3);
    stroked(ctx, function (g) { g.moveTo(64, 66); g.lineTo(64, 54); g.moveTo(64, 66); g.lineTo(72, 70); }, '#2a1a0a', 3);
    inked(ctx, poly([[56, 26], [72, 26], [72, 40], [56, 40]]), '#2a1a0a', 2);
    inked(ctx, function (g) { g.ellipse(70, 33, 10, 6, 0, 0, Math.PI * 2); }, '#f2c230', 2);
    inked(ctx, poly([[80, 31], [92, 33], [80, 36]]), '#f08a2a', 2);
    stroked(ctx, function (g) { g.moveTo(52, 104); g.lineTo(52, 120); g.moveTo(76, 104); g.lineTo(76, 116); }, '#c8a040', 3);
    inked(ctx, circlePath(52, 121, 4), '#c8a040', 2);
  });

  emblem('em_pp_bowling', function (ctx) {
    // a bowling ball and a pin under the blacklight, a glowing footprint
    inked(ctx, function (g) { g.moveTo(84, 18); g.quadraticCurveTo(96, 18, 94, 40); g.quadraticCurveTo(90, 52, 96, 70);
                              g.quadraticCurveTo(104, 96, 96, 110); g.lineTo(72, 110); g.quadraticCurveTo(64, 96, 72, 70);
                              g.quadraticCurveTo(78, 52, 74, 40); g.quadraticCurveTo(72, 18, 84, 18); }, '#f4f4f8', 4);
    stroked(ctx, function (g) { g.moveTo(76, 50); g.lineTo(92, 50); g.moveTo(75, 56); g.lineTo(93, 56); }, '#ff3a8a', 4);
    inked(ctx, circlePath(48, 78, 30), '#6a2ad8');
    inked(ctx, circlePath(40, 68, 4), '#1a0a3a', 2);
    inked(ctx, circlePath(52, 64, 4), '#1a0a3a', 2);
    inked(ctx, circlePath(48, 78, 4), '#1a0a3a', 2);
    inked(ctx, function (g) { g.ellipse(22, 30, 7, 11, -0.3, 0, Math.PI * 2); }, '#7aff4a', 2);
    inked(ctx, function (g) { g.ellipse(36, 20, 6, 9, -0.3, 0, Math.PI * 2); }, '#7aff4a', 2);
  });

  emblem('em_pp_astronaut', function (ctx) {
    // a space helmet, its gold visor catching a star, floating free
    inked(ctx, circlePath(64, 60, 40), '#eef0f2');
    inked(ctx, function (g) { g.ellipse(64, 64, 28, 22, 0, 0, Math.PI * 2); }, '#c89a2a', 4);
    stroked(ctx, function (g) { g.moveTo(48, 54); g.quadraticCurveTo(56, 46, 66, 48); }, '#fff4c8', 4);
    inked(ctx, poly([[40, 96], [88, 96], [92, 108], [36, 108]]), '#a8acb2', 4);
    inked(ctx, circlePath(98, 26, 6), '#f08a2a', 3);
    stroked(ctx, function (g) { g.moveTo(18, 30); g.lineTo(26, 30); g.moveTo(22, 26); g.lineTo(22, 34);
                                g.moveTo(104, 100); g.lineTo(112, 100); g.moveTo(108, 96); g.lineTo(108, 104); }, '#fff4c8', 3);
  });

  emblem('em_pp_helmet', function (ctx) {
    // a fireman's helmet, its long back brim and the brass shield with a 9
    inked(ctx, function (g) {
      g.moveTo(14, 84); g.quadraticCurveTo(40, 92, 64, 88); g.quadraticCurveTo(96, 84, 116, 96);
      g.quadraticCurveTo(100, 104, 64, 100); g.quadraticCurveTo(30, 100, 14, 84); g.closePath();
    }, '#1a1a1a');
    inked(ctx, function (g) {
      g.moveTo(26, 86); g.quadraticCurveTo(28, 34, 64, 30); g.quadraticCurveTo(98, 34, 100, 88); g.closePath();
    }, '#c8241e');
    stroked(ctx, function (g) { g.moveTo(64, 32); g.lineTo(64, 86); g.moveTo(46, 38); g.lineTo(42, 86);
                                g.moveTo(82, 38); g.lineTo(86, 86); }, '#8a1410', 3);
    inked(ctx, poly([[22, 50], [44, 46], [48, 80], [26, 84]]), '#d8b048', 4);
    inked(ctx, circlePath(35, 65, 8), '#f4ecd8', 3);
    stroked(ctx, function (g) { g.arc(35, 62, 3, 0, Math.PI * 2); g.moveTo(38, 62); g.lineTo(36, 71); },
            '#1a1a1a', 2);
  });

  // --------------------------------------------------------- Calamity Coast
  var CC_RED = '#e8502a', CC_BLUE = '#2a8ad8', CC_GOLD = '#f2c230', CC_SEA = '#3a8ac8', CC_ICE = '#bfe6ff';

  emblem('em_cc_siren', function (ctx) {
    // a warning siren on its post, sounding
    inked(ctx, function (g) { g.rect(58, 70, 12, 40); }, '#8a8f96', 5);
    inked(ctx, function (g) {
      g.moveTo(34, 72); g.lineTo(38, 40); g.quadraticCurveTo(64, 20, 90, 40); g.lineTo(94, 72); g.closePath();
    }, CC_RED);
    inked(ctx, function (g) { g.rect(30, 68, 68, 8); }, CC_GOLD, 4);
    inked(ctx, circlePath(64, 44, 8), '#ffe8a0', 3);
    stroked(ctx, function (g) {
      g.arc(64, 50, 46, -2.6, -2.1); g.moveTo(64 + Math.cos(-1.0) * 46, 50 + Math.sin(-1.0) * 46);
      g.arc(64, 50, 46, -1.0, -0.5);
    }, CREAM, 4);
  });

  emblem('em_cc_stand', function (ctx) {
    // a figure on its feet on a rock, the sea round it
    inked(ctx, function (g) { g.moveTo(10, 98); g.quadraticCurveTo(64, 86, 118, 98); g.lineTo(118, 118); g.lineTo(10, 118); g.closePath(); }, CC_SEA, 5);
    inked(ctx, poly([[34, 98], [48, 76], [82, 74], [96, 98]]), '#8a7a6a');
    inked(ctx, function (g) { g.rect(56, 40, 16, 22); }, '#c4281c', 4);
    inked(ctx, function (g) { g.rect(56, 60, 7, 16); g.rect(65, 60, 7, 16); }, '#0d69ac', 4);
    inked(ctx, function (g) { g.rect(57, 22, 14, 14); }, '#f5cd30', 4);
    stroked(ctx, function (g) { g.moveTo(56, 44); g.lineTo(42, 26); g.moveTo(72, 44); g.lineTo(86, 26); }, '#f5cd30', 5);
  });

  emblem('em_cc_wave', function (ctx) {
    // a great wave curling over
    inked(ctx, function (g) {
      g.moveTo(10, 108); g.quadraticCurveTo(20, 40, 72, 30); g.quadraticCurveTo(110, 26, 112, 58);
      g.quadraticCurveTo(96, 44, 80, 56); g.quadraticCurveTo(70, 70, 86, 82); g.quadraticCurveTo(100, 96, 118, 108);
      g.closePath();
    }, CC_SEA);
    stroked(ctx, function (g) { g.moveTo(40, 52); g.quadraticCurveTo(62, 36, 92, 38); }, CREAM, 4);
    inked(ctx, circlePath(104, 60, 6), CREAM, 3);
    inked(ctx, circlePath(92, 52, 5), CREAM, 3);
  });

  emblem('em_cc_twister', function (ctx) {
    // a tornado funnel with a plank caught in it
    [[16, 96, 24], [28, 80, 40], [40, 64, 52], [52, 48, 64], [64, 32, 80]].forEach(function (b, i) {
      inked(ctx, function (g) { g.ellipse(64 + (i % 2 ? 4 : -4), b[1] - 8, b[2] * 0.6 + 6, 9, 0, 0, Math.PI * 2); },
            i % 2 ? '#9a9488' : '#b8b0a2', 4);
    });
    inked(ctx, function (g) { g.ellipse(60, 104, 10, 6, 0, 0, Math.PI * 2); }, '#9a9488', 4);
    inked(ctx, poly([[90, 52], [112, 44], [114, 50], [92, 58]]), '#a07a52', 3);
  });

  emblem('em_cc_snow', function (ctx) {
    // a snowflake over a drift
    inked(ctx, function (g) { g.moveTo(10, 112); g.quadraticCurveTo(64, 80, 118, 112); g.closePath(); }, '#f4f8ff', 5);
    for (var i = 0; i < 3; i++) {
      var a = i * Math.PI / 3;
      stroked(ctx, (function (a) {
        return function (g) {
          g.moveTo(64 - Math.cos(a) * 34, 54 - Math.sin(a) * 34); g.lineTo(64 + Math.cos(a) * 34, 54 + Math.sin(a) * 34);
        };
      })(a), CC_ICE, 6);
    }
    inked(ctx, circlePath(64, 54, 8), '#ffffff', 3);
  });

  emblem('em_cc_quake', function (ctx) {
    // the ground split by a crack, with a jolt line
    inked(ctx, poly([[10, 70], [60, 64], [52, 82], [72, 88], [60, 118], [10, 118]]), '#a08868');
    inked(ctx, poly([[118, 70], [70, 66], [62, 80], [82, 90], [72, 118], [118, 118]]), '#b09878');
    stroked(ctx, function (g) { g.moveTo(14, 40); g.lineTo(36, 40); g.lineTo(46, 22); g.lineTo(58, 56); g.lineTo(70, 18);
      g.lineTo(80, 48); g.lineTo(90, 40); g.lineTo(114, 40); }, CC_RED, 5);
  });

  emblem('em_cc_flame', function (ctx) {
    // a flame on a timbered gable
    inked(ctx, poly([[24, 112], [24, 70], [64, 44], [104, 70], [104, 112]]), '#e8dcc0');
    stroked(ctx, function (g) { g.moveTo(24, 70); g.lineTo(104, 112); g.moveTo(104, 70); g.lineTo(24, 112); }, '#5a3a24', 3);
    inked(ctx, function (g) {
      g.moveTo(64, 10); g.quadraticCurveTo(98, 46, 86, 76); g.quadraticCurveTo(64, 94, 42, 76);
      g.quadraticCurveTo(30, 48, 64, 10);
    }, '#ff7a1a');
    inked(ctx, function (g) {
      g.moveTo(64, 40); g.quadraticCurveTo(80, 60, 74, 74); g.quadraticCurveTo(64, 82, 54, 74);
      g.quadraticCurveTo(48, 60, 64, 40);
    }, CC_GOLD, 4);
  });

  emblem('em_cc_shield', function (ctx) {
    // a shield without a mark on it, gleaming
    inked(ctx, function (g) {
      g.moveTo(64, 14); g.lineTo(104, 28); g.quadraticCurveTo(104, 88, 64, 114); g.quadraticCurveTo(24, 88, 24, 28);
      g.closePath();
    }, CC_BLUE);
    inked(ctx, function (g) { g.moveTo(64, 26); g.lineTo(92, 36); g.quadraticCurveTo(92, 80, 64, 100); g.closePath(); },
          '#5aa8f0', 3);
    stroked(ctx, function (g) { g.moveTo(44, 62); g.lineTo(58, 76); g.lineTo(86, 46); }, CREAM, 6);
  });

  emblem('em_cc_last', function (ctx) {
    // one flag left standing on a hilltop
    inked(ctx, function (g) { g.moveTo(10, 116); g.quadraticCurveTo(64, 64, 118, 116); g.closePath(); }, '#5a8a4a');
    stroked(ctx, function (g) { g.moveTo(64, 86); g.lineTo(64, 20); }, CREAM, 5);
    inked(ctx, poly([[66, 22], [104, 32], [66, 44]]), CC_RED, 4);
    inked(ctx, circlePath(64, 18, 5), CC_GOLD, 3);
  });

  emblem('em_cc_bolt', function (ctx) {
    // a lightning bolt striking a hard hat
    inked(ctx, function (g) {
      g.moveTo(22, 96); g.quadraticCurveTo(24, 62, 64, 60); g.quadraticCurveTo(104, 62, 106, 96); g.closePath();
    }, CC_GOLD);
    inked(ctx, function (g) { g.rect(14, 94, 100, 10); }, '#d8a820', 4);
    inked(ctx, poly([[70, 8], [46, 44], [62, 44], [50, 72], [84, 34], [66, 34], [80, 8]]), '#eaf2ff', 4);
  });

  emblem('em_cc_buoy', function (ctx) {
    // a life ring with its rope
    inked(ctx, circlePath(64, 64, 44), CREAM);
    for (var q = 0; q < 4; q++) {
      inked(ctx, (function (q) {
        return function (g) {
          g.arc(64, 64, 44, q * Math.PI / 2 + 0.3, q * Math.PI / 2 + 1.27);
          g.arc(64, 64, 22, q * Math.PI / 2 + 1.27, q * Math.PI / 2 + 0.3, true); g.closePath();
        };
      })(q), CC_RED, 3);
    }
    inked(ctx, circlePath(64, 64, 22), '#2a3a4a', 5);
    stroked(ctx, function (g) { g.arc(64, 64, 33, 0, Math.PI * 2); }, '#d8c8a0', 2);
  });

  emblem('em_cc_medal', function (ctx) {
    // a hero's medal on a striped ribbon
    inked(ctx, poly([[40, 10], [60, 10], [72, 54], [52, 54]]), CC_RED, 5);
    inked(ctx, poly([[68, 10], [88, 10], [76, 54], [56, 54]]), CC_BLUE, 5);
    inked(ctx, circlePath(64, 80, 30), CC_GOLD);
    inked(ctx, function (g) {
      for (var i = 0; i < 10; i++) {
        var r = i % 2 ? 7 : 17, a = i * Math.PI / 5 - Math.PI / 2;
        g[i ? 'lineTo' : 'moveTo'](64 + Math.cos(a) * r, 80 + Math.sin(a) * r);
      }
      g.closePath();
    }, '#fff1a8', 3);
  });

  emblem('em_cc_crate', function (ctx) {
    // a supply crate floating down on its parachute
    inked(ctx, function (g) { g.moveTo(14, 46); g.quadraticCurveTo(64, -6, 114, 46); g.quadraticCurveTo(64, 34, 14, 46); },
          CC_RED);
    stroked(ctx, function (g) { g.moveTo(18, 46); g.lineTo(44, 74); g.moveTo(110, 46); g.lineTo(84, 74);
      g.moveTo(64, 38); g.lineTo(64, 74); }, CREAM, 2);
    inked(ctx, function (g) { g.rect(40, 72, 48, 42); }, '#a87a3a');
    stroked(ctx, function (g) { g.moveTo(40, 93); g.lineTo(88, 93); g.moveTo(64, 72); g.lineTo(64, 114); }, '#5a3a1a', 4);
  });

  emblem('em_cc_map', function (ctx) {
    // four towns on a stretch of coast, each with a tick
    inked(ctx, function (g) {
      g.moveTo(14, 22); g.lineTo(114, 22); g.lineTo(114, 106); g.lineTo(14, 106); g.closePath();
    }, CC_SEA);
    inked(ctx, function (g) {
      g.moveTo(14, 22); g.lineTo(84, 22); g.quadraticCurveTo(70, 50, 90, 70); g.quadraticCurveTo(64, 90, 74, 106);
      g.lineTo(14, 106); g.closePath();
    }, '#d8c890', 4);
    [[34, 40, CC_RED], [62, 46, CC_GOLD], [34, 84, CC_BLUE], [58, 92, '#5ad06a']].forEach(function (c) {
      stroked(ctx, function (g) { g.moveTo(c[0] - 9, c[1]); g.lineTo(c[0] - 2, c[1] + 7); g.lineTo(c[0] + 10, c[1] - 7); },
              c[2], 5);
    });
  });

  // --------------------------------------------------------------- Whodunit
  var WD_RED = '#c83a3a', WD_BLUE = '#3a7ac8', WD_GOLD = '#e8c860', WD_STEEL = '#d8dce4',
      WD_WOOD = '#6a4428';

  emblem('em_wd_glass', function (ctx) {
    // a magnifying glass over a footprint
    inked(ctx, function (g) { g.ellipse(50, 58, 13, 20, -0.2, 0, Math.PI * 2); }, '#8a7a6a', 4);
    inked(ctx, circlePath(36, 34, 6), '#8a7a6a', 3);
    stroked(ctx, function (g) { g.moveTo(80, 80); g.lineTo(108, 108); }, WD_WOOD, 12);
    inked(ctx, circlePath(60, 58, 30), 'rgba(190,220,255,0.55)', 7);
    stroked(ctx, function (g) { g.arc(60, 58, 30, 0, Math.PI * 2); }, WD_GOLD, 6);
    stroked(ctx, function (g) { g.arc(60, 58, 20, -2.6, -1.8); }, CREAM, 4);
  });

  emblem('em_wd_knife', function (ctx) {
    // a dagger point down, a drop on its tip
    inked(ctx, poly([[56, 20], [72, 20], [74, 84], [64, 104], [54, 84]]), WD_STEEL);
    stroked(ctx, function (g) { g.moveTo(64, 26); g.lineTo(64, 90); }, '#a8b0bc', 3);
    inked(ctx, function (g) { g.rect(38, 14, 52, 10); }, WD_GOLD, 5);
    inked(ctx, function (g) { g.rect(58, 2, 12, 14); }, WD_WOOD, 4);
    inked(ctx, function (g) {
      g.moveTo(64, 108); g.quadraticCurveTo(72, 118, 64, 124); g.quadraticCurveTo(56, 118, 64, 108);
    }, WD_RED, 3);
  });

  emblem('em_wd_shadow', function (ctx) {
    // a figure in a hat against a moonlit window, one eye catching the light
    inked(ctx, circlePath(64, 64, 46), '#c8d4ec');
    inked(ctx, function (g) { g.moveTo(64, 18); g.arc(64, 64, 46, -Math.PI / 2, Math.PI / 2); g.closePath(); },
          '#9aa8c8', 1);
    inked(ctx, function (g) { g.rect(34, 40, 60, 10); g.rect(46, 18, 36, 24); }, '#1a1a24', 4);
    inked(ctx, function (g) { g.ellipse(64, 80, 26, 30, 0, Math.PI, 0); g.closePath(); }, '#1a1a24', 4);
    inked(ctx, function (g) { g.ellipse(74, 64, 7, 4, 0, 0, Math.PI * 2); }, WD_GOLD, 2);
  });

  emblem('em_wd_throw', function (ctx) {
    // a knife in flight, its speed lines behind it
    stroked(ctx, function (g) {
      g.moveTo(14, 54); g.lineTo(44, 54); g.moveTo(8, 68); g.lineTo(40, 68); g.moveTo(16, 82); g.lineTo(42, 82);
    }, CREAM, 4);
    inked(ctx, poly([[56, 60], [100, 54], [118, 68], [100, 82], [56, 76]]), WD_STEEL);
    inked(ctx, function (g) { g.rect(48, 52, 8, 32); }, WD_GOLD, 4);
    inked(ctx, function (g) { g.rect(28, 62, 20, 12); }, WD_WOOD, 4);
  });

  emblem('em_wd_spotless', function (ctx) {
    // a white glove, not a mark on it, a sparkle off one finger
    inked(ctx, function (g) {
      g.moveTo(40, 112); g.lineTo(40, 66); g.lineTo(28, 50); g.quadraticCurveTo(28, 40, 38, 44);
      g.lineTo(46, 54); g.lineTo(46, 26); g.quadraticCurveTo(52, 18, 58, 26); g.lineTo(58, 52);
      g.lineTo(60, 18); g.quadraticCurveTo(67, 12, 72, 20); g.lineTo(72, 52); g.lineTo(76, 24);
      g.quadraticCurveTo(83, 18, 88, 26); g.lineTo(86, 58); g.lineTo(92, 40);
      g.quadraticCurveTo(100, 36, 100, 46); g.lineTo(92, 80); g.lineTo(90, 112); g.closePath();
    }, '#f8f6f0');
    stroked(ctx, function (g) { g.moveTo(40, 100); g.lineTo(90, 100); }, '#c8c0b0', 3);
    inked(ctx, poly([[104, 10], [108, 22], [120, 26], [108, 30], [104, 42], [100, 30], [88, 26], [100, 22]]),
          WD_GOLD, 3);
  });

  emblem('em_wd_revolver', function (ctx) {
    // the detective's revolver, smoke curling from the barrel
    inked(ctx, function (g) { g.rect(40, 50, 66, 14); }, '#5a5e66');
    inked(ctx, function (g) { g.ellipse(48, 64, 16, 14, 0, 0, Math.PI * 2); }, '#7a7e88');
    inked(ctx, poly([[30, 58], [44, 62], [50, 104], [30, 108], [22, 76]]), WD_WOOD);
    stroked(ctx, function (g) { g.arc(54, 84, 10, 0.2, 2.2); }, '#5a5e66', 4);
    stroked(ctx, function (g) {
      g.moveTo(110, 48); g.quadraticCurveTo(100, 38, 110, 30); g.quadraticCurveTo(120, 22, 110, 12);
    }, CREAM, 4);
  });

  emblem('em_wd_hero', function (ctx) {
    // the revolver picked up from the floor, a star behind it
    inked(ctx, function (g) {
      for (var i = 0; i < 10; i++) {
        var r = i % 2 ? 20 : 46, a = i * Math.PI / 5 - Math.PI / 2;
        g[i ? 'lineTo' : 'moveTo'](64 + Math.cos(a) * r, 62 + Math.sin(a) * r);
      }
      g.closePath();
    }, WD_GOLD);
    inked(ctx, function (g) { g.rect(46, 56, 50, 10); }, '#5a5e66', 4);
    inked(ctx, poly([[40, 58], [54, 62], [58, 94], [42, 96], [34, 74]]), WD_WOOD, 4);
  });

  emblem('em_wd_clock', function (ctx) {
    // a pocket watch a minute from twelve
    stroked(ctx, function (g) { g.arc(64, 14, 8, 0, Math.PI * 2); }, WD_GOLD, 5);
    inked(ctx, circlePath(64, 68, 44), WD_GOLD);
    inked(ctx, circlePath(64, 68, 34), CREAM, 4);
    for (var h = 0; h < 12; h++) {
      stroked(ctx, (function (a) {
        return function (g) { g.moveTo(64 + Math.sin(a) * 28, 68 - Math.cos(a) * 28);
          g.lineTo(64 + Math.sin(a) * 33, 68 - Math.cos(a) * 33); };
      })(h * Math.PI / 6), INK, 3);
    }
    stroked(ctx, function (g) { g.moveTo(64, 68); g.lineTo(64, 44); g.moveTo(64, 68); g.lineTo(62, 38); }, WD_RED, 4);
    inked(ctx, circlePath(64, 68, 4), INK, 2);
  });

  emblem('em_wd_oops', function (ctx) {
    // the detective's deerstalker knocked off, a red cross over it
    inked(ctx, function (g) { g.ellipse(64, 76, 46, 14, 0, 0, Math.PI * 2); }, '#8a6a48');
    inked(ctx, function (g) { g.moveTo(28, 76); g.quadraticCurveTo(28, 30, 64, 28); g.quadraticCurveTo(100, 30, 100, 76);
      g.closePath(); }, '#c8a070');
    stroked(ctx, function (g) { g.moveTo(64, 30); g.lineTo(64, 74); g.moveTo(40, 44); g.lineTo(88, 44); }, '#8a6a48', 3);
    inked(ctx, circlePath(64, 26, 5), '#8a6a48', 3);
    stroked(ctx, function (g) { g.moveTo(26, 26); g.lineTo(102, 102); g.moveTo(102, 26); g.lineTo(26, 102); }, WD_RED, 9);
  });

  emblem('em_wd_clue', function (ctx) {
    // a sealed letter, the red wax pressed with an eye
    inked(ctx, poly([[16, 34], [112, 34], [112, 98], [16, 98]]), '#f2ead8');
    stroked(ctx, function (g) { g.moveTo(16, 34); g.lineTo(64, 72); g.lineTo(112, 34); }, '#b8a888', 4);
    inked(ctx, circlePath(64, 72, 16), WD_RED, 4);
    inked(ctx, function (g) { g.ellipse(64, 72, 9, 5, 0, 0, Math.PI * 2); }, '#f2ead8', 2);
    inked(ctx, circlePath(64, 72, 3), INK, 1);
  });

  emblem('em_wd_candle', function (ctx) {
    // a candle in its holder, still burning
    inked(ctx, function (g) { g.ellipse(64, 104, 34, 10, 0, 0, Math.PI * 2); }, WD_GOLD);
    stroked(ctx, function (g) { g.arc(100, 96, 10, -1.2, 1.6); }, WD_GOLD, 5);
    inked(ctx, function (g) { g.rect(50, 50, 28, 52); }, '#f8f4e8');
    inked(ctx, function (g) { g.moveTo(52, 50); g.quadraticCurveTo(54, 62, 58, 56); g.lineTo(58, 50); g.closePath(); },
          '#e8e0cc', 2);
    inked(ctx, function (g) {
      g.moveTo(64, 10); g.quadraticCurveTo(80, 32, 72, 44); g.quadraticCurveTo(64, 50, 56, 44);
      g.quadraticCurveTo(48, 32, 64, 10);
    }, '#ffb84a', 4);
    inked(ctx, function (g) { g.ellipse(64, 38, 4, 7, 0, 0, Math.PI * 2); }, '#fff1a8', 2);
  });

  emblem('em_wd_curtain', function (ctx) {
    // the curtain drawn back from a stage, a spotlight's circle on the boards
    inked(ctx, poly([[14, 112], [114, 112], [104, 92], [24, 92]]), '#8a5a2a', 4);
    inked(ctx, function (g) { g.ellipse(64, 98, 22, 7, 0, 0, Math.PI * 2); }, '#fff1a8', 2);
    inked(ctx, poly([[56, 16], [72, 16], [86, 96], [42, 96]]), 'rgba(255,241,168,0.45)', 1);
    inked(ctx, function (g) {
      g.moveTo(8, 10); g.lineTo(50, 10); g.quadraticCurveTo(40, 50, 20, 70);
      g.quadraticCurveTo(30, 86, 28, 104); g.lineTo(8, 104); g.closePath();
    }, WD_RED);
    inked(ctx, function (g) {
      g.moveTo(120, 10); g.lineTo(78, 10); g.quadraticCurveTo(88, 50, 108, 70);
      g.quadraticCurveTo(98, 86, 100, 104); g.lineTo(120, 104); g.closePath();
    }, WD_RED);
    inked(ctx, function (g) { g.rect(6, 4, 116, 10); }, WD_GOLD, 4);
  });

  emblem('em_wd_steady', function (ctx) {
    // an airship heeling in rough air, the revolver held level beneath it
    inked(ctx, function (g) {
      g.save(); g.translate(64, 40); g.rotate(-0.2);
      g.ellipse(0, 0, 50, 17, 0, 0, Math.PI * 2);
      g.restore();
    }, '#c8ccd4');
    inked(ctx, poly([[98, 22], [118, 10], [116, 30]]), '#a8acb4', 3);
    inked(ctx, poly([[50, 58], [74, 53], [76, 62], [52, 67]]), '#8a5a2a', 3);
    stroked(ctx, function (g) {
      g.moveTo(10, 84); g.quadraticCurveTo(26, 76, 40, 84); g.quadraticCurveTo(54, 92, 68, 84);
    }, '#9fd8ff', 4);
    inked(ctx, poly([[36, 100], [92, 100], [92, 110], [56, 110], [50, 122], [38, 122], [42, 108],
                     [36, 108]]), '#3a3a40', 4);
    inked(ctx, function (g) { g.rect(92, 102, 16, 5); }, WD_GOLD, 2);
  });

  emblem('em_wd_raid', function (ctx) {
    // a copper's flashlight beam across a fedora and a pair of cuffs
    inked(ctx, poly([[14, 30], [44, 18], [118, 84], [92, 112]]), 'rgba(255,241,168,0.55)', 1);
    inked(ctx, function (g) { g.rect(6, 22, 18, 12); }, '#2a2a30', 3);
    inked(ctx, function (g) { g.ellipse(64, 88, 34, 9, 0, 0, Math.PI * 2); }, '#3a3a44', 3);
    inked(ctx, poly([[40, 88], [44, 60], [84, 60], [88, 88]]), '#4a4a54', 3);
    inked(ctx, function (g) { g.rect(42, 70, 44, 7); }, WD_RED, 2);
    stroked(ctx, function (g) { g.arc(30, 110, 10, 0, Math.PI * 2); }, '#c8ccd4', 5);
    stroked(ctx, function (g) { g.arc(56, 110, 10, 0, Math.PI * 2); }, '#c8ccd4', 5);
  });

  emblem('em_wd_statues', function (ctx) {
    // a marble bust under a tolling bell, a revolver laid before it
    inked(ctx, poly([[50, 6], [78, 6], [92, 34], [36, 34]]), '#c89a3a', 3);
    inked(ctx, function (g) { g.arc(64, 38, 6, 0, Math.PI * 2); }, '#8a6a24', 2);
    stroked(ctx, function (g) { g.moveTo(24, 22); g.lineTo(14, 18); g.moveTo(104, 22); g.lineTo(114, 18); }, '#c89a3a', 4);
    inked(ctx, poly([[40, 112], [44, 92], [52, 84], [76, 84], [84, 92], [88, 112]]), '#e8e4dc', 3);
    inked(ctx, function (g) { g.ellipse(64, 66, 14, 18, 0, 0, Math.PI * 2); }, '#f2efe8', 3);
    inked(ctx, function (g) { g.rect(30, 112, 68, 10); }, '#b8b4ac', 3);
    inked(ctx, poly([[84, 104], [118, 104], [118, 110], [98, 110], [96, 120], [88, 120]]), '#5a5e66', 2);
  });

  emblem('em_wd_quake', function (ctx) {
    // a diving helmet over a seismograph's jagged line
    stroked(ctx, function (g) {
      [[6, 100], [24, 100], [32, 80], [42, 118], [54, 88], [62, 104], [122, 104]].forEach(function (q, i) {
        if (i) g.lineTo(q[0], q[1]); else g.moveTo(q[0], q[1]);
      });
    }, '#6ad8ff', 5);
    inked(ctx, function (g) { g.arc(64, 50, 34, 0, Math.PI * 2); }, '#c89a3a', 4);
    inked(ctx, function (g) { g.arc(64, 50, 16, 0, Math.PI * 2); }, '#1e4a6a', 3);
    inked(ctx, function (g) { g.rect(34, 80, 60, 12); }, '#8a6a2a', 3);
    stroked(ctx, function (g) { g.moveTo(52, 50); g.lineTo(76, 50); g.moveTo(64, 38); g.lineTo(64, 62); }, '#c89a3a', 3);
  });

  emblem('em_wd_sandstorm', function (ctx) {
    // a pierced brass lantern in the teeth of the wind, dunes, a crescent moon
    inked(ctx, function (g) { g.arc(96, 26, 14, 0, Math.PI * 2); }, '#f2e8c8', 2);
    inked(ctx, function (g) { g.arc(102, 22, 12, 0, Math.PI * 2); }, '#1e2a4a', 0);
    inked(ctx, poly([[6, 116], [34, 96], [62, 112], [92, 92], [122, 110], [122, 122], [6, 122]]), '#d8a868', 3);
    stroked(ctx, function (g) {
      [[10, 40], [8, 60], [14, 78]].forEach(function (q, i) {
        g.moveTo(q[0], q[1]); g.quadraticCurveTo(q[0] + 24, q[1] - 10 + i * 3, q[0] + 48 + i * 6, q[1] + 2);
      });
    }, '#e8b870', 4);
    inked(ctx, poly([[56, 30], [80, 30], [86, 44], [86, 76], [78, 86], [58, 86], [50, 76], [50, 44]]), '#c89a3a', 3);
    inked(ctx, function (g) { g.rect(60, 46, 16, 26); }, '#ffd27a', 2);
    stroked(ctx, function (g) { g.moveTo(68, 16); g.lineTo(68, 30); }, '#8a6a24', 3);
  });

  emblem('em_wd_map', function (ctx) {
    // four case files stacked, each stamped
    [[22, 24, WD_RED], [58, 30, WD_BLUE], [22, 68, WD_GOLD], [58, 74, '#5ad06a']].forEach(function (f) {
      inked(ctx, poly([[f[0], f[1] + 6], [f[0] + 14, f[1] + 6], [f[0] + 18, f[1]], [f[0] + 48, f[1]],
                       [f[0] + 48, f[1] + 34], [f[0], f[1] + 34]]), '#d8b880', 4);
      stroked(ctx, (function (x, y, c) {
        return function (g) { g.moveTo(x + 14, y + 20); g.lineTo(x + 21, y + 27); g.lineTo(x + 34, y + 12); };
      })(f[0], f[1], f[2]), f[2], 5);
    });
  });

  // ------------------------------------------------------------- Sky Sprint
  var SS_SKY = '#5ab8f0', SS_RED = '#e8463a', SS_BLUE = '#3a8ae8', SS_GOLD = '#ffd23a',
      SS_GREEN = '#7ad85a', SS_PINK = '#ff7ac8';

  function ssCloud(ctx, x, y, s, colour) {
    inked(ctx, function (g) {
      g.moveTo(x - 30 * s, y + 10 * s);
      g.arc(x - 18 * s, y + 2 * s, 12 * s, Math.PI * 0.6, Math.PI * 1.5);
      g.arc(x, y - 6 * s, 16 * s, Math.PI * 1.1, Math.PI * 1.95);
      g.arc(x + 20 * s, y + 2 * s, 12 * s, Math.PI * 1.45, Math.PI * 0.4);
      g.closePath();
    }, colour || CREAM, 4);
  }

  emblem('em_ss_trophy', function (ctx) {
    // a winner's cup on a cloud
    ssCloud(ctx, 64, 104, 1.5, '#ffffff');
    inked(ctx, function (g) {
      g.moveTo(34, 20); g.lineTo(94, 20); g.quadraticCurveTo(94, 66, 64, 70); g.quadraticCurveTo(34, 66, 34, 20);
      g.closePath();
    }, SS_GOLD);
    stroked(ctx, function (g) { g.arc(30, 36, 12, Math.PI * 0.5, Math.PI * 1.5); g.moveTo(98, 24); g.arc(98, 36, 12, -Math.PI * 0.5, Math.PI * 0.5); },
            SS_GOLD, 6);
    inked(ctx, function (g) { g.rect(58, 68, 12, 14); g.rect(44, 80, 40, 10); }, SS_GOLD, 4);
    inked(ctx, poly([[64, 28], [68, 38], [78, 38], [70, 45], [73, 55], [64, 49], [55, 55], [58, 45], [50, 38], [60, 38]]),
          '#fff6c8', 2);
  });

  emblem('em_ss_flag', function (ctx) {
    // a chequered flag waving over the line
    stroked(ctx, function (g) { g.moveTo(30, 16); g.lineTo(30, 116); }, '#5a5e66', 7);
    inked(ctx, function (g) {
      g.moveTo(32, 18); g.quadraticCurveTo(64, 6, 78, 20); g.quadraticCurveTo(92, 32, 112, 22);
      g.lineTo(112, 72); g.quadraticCurveTo(92, 82, 78, 70); g.quadraticCurveTo(64, 56, 32, 68); g.closePath();
    }, CREAM);
    for (var r = 0; r < 3; r++) {
      for (var c = 0; c < 5; c++) {
        if ((r + c) % 2) continue;
        var x = 34 + c * 16, y = 22 + r * 16 + Math.sin(c * 1.3) * 4;
        inked(ctx, function (g) { g.rect(x, y, 15, 15); }, INK, 1);
      }
    }
  });

  emblem('em_ss_first', function (ctx) {
    // a gold medal with a big 1, its ribbon in both teams' colours
    inked(ctx, poly([[40, 10], [58, 10], [70, 54], [52, 54]]), SS_RED, 4);
    inked(ctx, poly([[88, 10], [70, 10], [58, 54], [76, 54]]), SS_BLUE, 4);
    inked(ctx, circlePath(64, 80, 34), SS_GOLD);
    inked(ctx, circlePath(64, 80, 24), '#ffe88a', 3);
    inked(ctx, poly([[58, 66], [70, 60], [70, 98], [60, 98], [60, 72], [54, 74]]), '#c88a1a', 3);
  });

  emblem('em_ss_podium', function (ctx) {
    // the three steps, a star over the top one
    inked(ctx, function (g) { g.rect(46, 52, 36, 62); }, SS_GOLD);
    inked(ctx, function (g) { g.rect(14, 72, 32, 42); }, '#c8ccd4');
    inked(ctx, function (g) { g.rect(82, 84, 32, 30); }, '#d89a5a');
    inked(ctx, poly([[64, 12], [70, 26], [85, 27], [73, 36], [77, 50], [64, 42], [51, 50], [55, 36], [43, 27], [58, 26]]),
          '#fff6c8', 3);
    inked(ctx, poly([[60, 66], [68, 62], [68, 92], [60, 92]]), '#c88a1a', 2);
  });

  emblem('em_ss_arch', function (ctx) {
    // a checkpoint arch, its banner up, a glow on the line under it
    inked(ctx, function (g) { g.ellipse(64, 106, 46, 9, 0, 0, Math.PI * 2); }, SS_SKY, 3);
    inked(ctx, function (g) { g.rect(20, 34, 14, 72); g.rect(94, 34, 14, 72); }, SS_BLUE);
    inked(ctx, function (g) { g.rect(14, 24, 100, 22); }, SS_BLUE);
    inked(ctx, circlePath(27, 18, 8), SS_GOLD, 3);
    inked(ctx, circlePath(101, 18, 8), SS_GOLD, 3);
    inked(ctx, function (g) { g.rect(34, 30, 60, 10); }, CREAM, 2);
  });

  emblem('em_ss_boot', function (ctx) {
    // a running shoe, out in front, speed lines behind it
    stroked(ctx, function (g) {
      g.moveTo(8, 50); g.lineTo(34, 50); g.moveTo(4, 66); g.lineTo(30, 66); g.moveTo(10, 82); g.lineTo(34, 82);
    }, CREAM, 5);
    inked(ctx, function (g) {
      g.moveTo(40, 30); g.lineTo(66, 30); g.lineTo(72, 56); g.quadraticCurveTo(100, 60, 116, 78);
      g.lineTo(116, 92); g.lineTo(40, 92); g.closePath();
    }, SS_RED);
    inked(ctx, function (g) { g.rect(38, 92, 80, 12); }, CREAM, 4);
    stroked(ctx, function (g) { g.moveTo(54, 50); g.lineTo(66, 46); g.moveTo(56, 62); g.lineTo(70, 58); }, CREAM, 4);
  });

  emblem('em_ss_feather', function (ctx) {
    // a feather drifting down, not a mark on the course under it
    inked(ctx, function (g) {
      g.moveTo(96, 14); g.quadraticCurveTo(110, 50, 70, 86); g.quadraticCurveTo(46, 100, 34, 98);
      g.quadraticCurveTo(40, 70, 64, 44); g.quadraticCurveTo(80, 26, 96, 14); g.closePath();
    }, '#f4f0ff');
    stroked(ctx, function (g) { g.moveTo(96, 16); g.quadraticCurveTo(70, 60, 26, 112); }, '#8a8ab8', 4);
    stroked(ctx, function (g) { g.moveTo(72, 46); g.lineTo(88, 50); g.moveTo(60, 62); g.lineTo(78, 68); g.moveTo(50, 78); g.lineTo(64, 84); },
            '#c8c8e8', 3);
    inked(ctx, poly([[22, 22], [26, 32], [36, 36], [26, 40], [22, 50], [18, 40], [8, 36], [18, 32]]), SS_GOLD, 3);
  });

  emblem('em_ss_glove', function (ctx) {
    // the bonk glove, mid-punch, a star where it lands
    inked(ctx, poly([[96, 34], [104, 50], [122, 52], [108, 62], [112, 80], [96, 70], [82, 80], [86, 62], [72, 52], [90, 50]]),
          SS_GOLD, 3);
    inked(ctx, function (g) { g.rect(10, 54, 24, 30); }, CREAM);
    // the cuff's blue rolled rim, and the band where it meets the glove
    inked(ctx, function (g) { g.rect(8, 52, 7, 34); }, '#2a6fd6', 3);
    inked(ctx, function (g) { g.rect(25, 54, 5, 30); }, '#2a6fd6', 3);
    inked(ctx, function (g) {
      g.moveTo(32, 46); g.quadraticCurveTo(48, 30, 72, 38); g.quadraticCurveTo(90, 46, 86, 70);
      g.quadraticCurveTo(82, 94, 58, 94); g.quadraticCurveTo(38, 94, 32, 84); g.closePath();
    }, '#e83a3a');
    inked(ctx, function (g) { g.ellipse(52, 40, 12, 9, -0.4, 0, Math.PI * 2); }, '#e83a3a', 4);
    stroked(ctx, function (g) { g.moveTo(46, 54); g.quadraticCurveTo(60, 50, 72, 56); }, '#ff8a8a', 4);
  });

  emblem('em_ss_ringout', function (ctx) {
    // a racer tumbling off the edge of a platform into the clouds
    ssCloud(ctx, 76, 108, 1.3, '#ffffff');
    inked(ctx, function (g) { g.rect(10, 34, 52, 14); }, SS_GREEN);
    stroked(ctx, function (g) { g.moveTo(66, 20); g.quadraticCurveTo(84, 22, 90, 40); }, CREAM, 4);
    inked(ctx, function (g) { g.rect(80, 56, 20, 22); }, '#c4281c', 4);
    inked(ctx, function (g) { g.rect(78, 40, 18, 16); }, '#f5cd30', 4);
    inked(ctx, function (g) { g.rect(84, 78, 8, 16); g.rect(96, 74, 8, 16); }, '#0d69ac', 3);
  });

  emblem('em_ss_power', function (ctx) {
    // a power-up box, the lightning bolt on it glowing
    inked(ctx, circlePath(64, 64, 46), SS_PINK);
    inked(ctx, function (g) { g.rect(34, 34, 60, 60); }, '#5a3aa8');
    inked(ctx, poly([[70, 30], [44, 70], [62, 70], [54, 100], [86, 56], [66, 56], [76, 30]]), SS_GOLD, 4);
  });

  emblem('em_ss_rocket', function (ctx) {
    // a rocket blasting upwards on a tail of flame
    inked(ctx, function (g) {
      g.moveTo(64, 108); g.quadraticCurveTo(48, 92, 56, 80); g.lineTo(72, 80); g.quadraticCurveTo(80, 92, 64, 108);
    }, '#ff8a2a', 3);
    inked(ctx, function (g) { g.moveTo(64, 102); g.quadraticCurveTo(58, 92, 60, 84); g.lineTo(68, 84); g.quadraticCurveTo(70, 92, 64, 102); },
          '#ffe88a', 2);
    inked(ctx, poly([[44, 84], [52, 62], [52, 82]]), SS_BLUE, 4);
    inked(ctx, poly([[84, 84], [76, 62], [76, 82]]), SS_BLUE, 4);
    inked(ctx, function (g) {
      g.moveTo(64, 10); g.quadraticCurveTo(82, 30, 78, 82); g.lineTo(50, 82); g.quadraticCurveTo(46, 30, 64, 10);
    }, CREAM);
    inked(ctx, circlePath(64, 44, 9), SS_SKY, 4);
    inked(ctx, function (g) { g.moveTo(64, 10); g.quadraticCurveTo(74, 18, 77, 28); g.lineTo(51, 28); g.quadraticCurveTo(54, 18, 64, 10); },
          SS_RED, 3);
  });

  emblem('em_ss_map', function (ctx) {
    // the four courses: a gear, a lollipop, a neon square, a pagoda roof
    inked(ctx, circlePath(36, 36, 20), '#8a8e96', 4);
    inked(ctx, circlePath(36, 36, 7), '#e8b830', 3);
    stroked(ctx, function (g) { g.moveTo(92, 50); g.lineTo(92, 60); }, CREAM, 4);
    inked(ctx, circlePath(92, 34, 18), SS_PINK, 4);
    stroked(ctx, function (g) { g.arc(92, 34, 10, 0, Math.PI * 1.5); }, CREAM, 4);
    inked(ctx, function (g) { g.rect(18, 74, 36, 36); }, '#1a1430', 4);
    stroked(ctx, function (g) { g.rect(24, 80, 24, 24); }, '#3ad8ff', 4);
    inked(ctx, poly([[66, 92], [92, 72], [118, 92], [110, 94], [92, 84], [74, 94]]), '#1e3a34', 4);
    inked(ctx, function (g) { g.rect(80, 94, 24, 18); }, '#b8202a', 4);
  });

  // ------------------------------------------------------------ Plunder Bay
  // (decals the islands are painted with)
  painter('pb_grate', function (ctx) {
    // a hatch grating: crossed battens, the dark of the hold between them
    ctx.fillStyle = 'rgba(10,6,2,0.78)';
    ctx.fillRect(0, 0, 128, 128);
    ctx.fillStyle = 'rgba(255,236,200,0.34)';
    for (var i = 0; i < 6; i++) {
      ctx.fillRect(0, 4 + i * 21, 128, 7);
      ctx.fillRect(4 + i * 21, 0, 7, 128);
    }
    ctx.fillStyle = 'rgba(0,0,0,0.3)';
    for (var j = 0; j < 6; j++) ctx.fillRect(0, 10 + j * 21, 128, 1);
  });
  painter('pb_map', function (ctx) {
    // a treasure map: an island inked on parchment, a dotted trail, the X
    ctx.fillStyle = 'rgba(120,80,30,0.25)';
    ctx.fillRect(0, 0, 128, 128);
    ctx.strokeStyle = 'rgba(70,40,15,0.85)';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(24, 70); ctx.bezierCurveTo(20, 34, 60, 22, 84, 34);
    ctx.bezierCurveTo(112, 46, 110, 84, 86, 98); ctx.bezierCurveTo(60, 112, 28, 104, 24, 70);
    ctx.stroke();
    ctx.setLineDash([4, 5]);
    ctx.beginPath(); ctx.moveTo(34, 88); ctx.bezierCurveTo(50, 70, 60, 84, 78, 58); ctx.stroke();
    ctx.setLineDash([]);
    ctx.strokeStyle = 'rgba(170,20,20,0.95)';
    ctx.lineWidth = 5;
    ctx.beginPath(); ctx.moveTo(72, 50); ctx.lineTo(86, 64); ctx.moveTo(86, 50); ctx.lineTo(72, 64); ctx.stroke();
    ctx.strokeStyle = 'rgba(70,40,15,0.7)';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(104, 22, 10, 0, Math.PI * 2); ctx.moveTo(104, 8); ctx.lineTo(104, 36);
    ctx.moveTo(90, 22); ctx.lineTo(118, 22); ctx.stroke();
  });

  painter('pb_cobbles', function (ctx) {
    // cobbles: rounded setts in staggered rows, the mortar dark between them
    ctx.fillStyle = 'rgba(0,0,0,0.28)';
    ctx.fillRect(0, 0, 128, 128);
    for (var r = 0; r < 8; r++) {
      for (var c = 0; c < 9; c++) {
        var x = c * 16 - (r % 2 ? 8 : 0) + 1, y = r * 16 + 1;
        var shade = ((r * 7 + c * 3) % 5) * 0.04;
        ctx.fillStyle = 'rgba(255,255,255,' + (0.1 + shade) + ')';
        ctx.beginPath();
        ctx.moveTo(x + 3, y); ctx.lineTo(x + 11, y); ctx.quadraticCurveTo(x + 14, y, x + 14, y + 3);
        ctx.lineTo(x + 14, y + 11); ctx.quadraticCurveTo(x + 14, y + 14, x + 11, y + 14);
        ctx.lineTo(x + 3, y + 14); ctx.quadraticCurveTo(x, y + 14, x, y + 11);
        ctx.lineTo(x, y + 3); ctx.quadraticCurveTo(x, y, x + 3, y);
        ctx.fill();
      }
    }
  });

  painter('pb_glyphs', function (ctx) {
    // a temple's carving: stepped frets and a glaring face, cut into stone
    ctx.fillStyle = 'rgba(0,0,0,0.22)';
    ctx.fillRect(0, 0, 128, 6); ctx.fillRect(0, 122, 128, 6);
    ctx.strokeStyle = 'rgba(0,0,0,0.42)';
    ctx.lineWidth = 5;
    for (var i = 0; i < 4; i++) {
      var x = i * 32;
      ctx.beginPath();
      ctx.moveTo(x + 2, 26); ctx.lineTo(x + 2, 12); ctx.lineTo(x + 26, 12); ctx.lineTo(x + 26, 22);
      ctx.lineTo(x + 12, 22); ctx.moveTo(x + 2, 116); ctx.lineTo(x + 2, 102); ctx.lineTo(x + 26, 102);
      ctx.lineTo(x + 26, 112); ctx.lineTo(x + 12, 112);
      ctx.stroke();
    }
    ctx.fillStyle = 'rgba(0,0,0,0.38)';
    ctx.fillRect(34, 40, 60, 46);
    ctx.fillStyle = 'rgba(255,240,200,0.3)';
    ctx.fillRect(42, 50, 14, 10); ctx.fillRect(72, 50, 14, 10);
    ctx.fillRect(48, 70, 32, 8);
    for (var t = 0; t < 4; t++) ctx.fillRect(50 + t * 8, 78, 4, 5);
  });

  // (the badges)
  var PB_GOLD = '#ffc83a', PB_RED = '#c8302a', PB_BLUE = '#2a6ab8', PB_WOOD = '#8a5a2e',
    PB_IRON = '#5a5e66', PB_SEA = '#2a9aaa';

  function pbSkull(ctx, x, y, s, colour) {
    inked(ctx, function (g) {
      g.moveTo(x - 18 * s, y + 4 * s); g.quadraticCurveTo(x - 20 * s, y - 22 * s, x, y - 24 * s);
      g.quadraticCurveTo(x + 20 * s, y - 22 * s, x + 18 * s, y + 4 * s); g.lineTo(x + 10 * s, y + 10 * s);
      g.lineTo(x + 10 * s, y + 18 * s); g.lineTo(x - 10 * s, y + 18 * s); g.lineTo(x - 10 * s, y + 10 * s); g.closePath();
    }, colour || CREAM, 4);
    inked(ctx, circlePath(x - 8 * s, y - 6 * s, 6 * s), INK, 1);
    inked(ctx, circlePath(x + 8 * s, y - 6 * s, 6 * s), INK, 1);
    inked(ctx, poly([[x, y + 1 * s], [x - 3 * s, y + 7 * s], [x + 3 * s, y + 7 * s]]), INK, 1);
  }
  function pbCoin(ctx, x, y, r) {
    inked(ctx, circlePath(x, y, r), PB_GOLD, 4);
    inked(ctx, circlePath(x, y, r * 0.62), '#ffe88a', 2);
  }

  emblem('em_pb_skull', function (ctx) {
    // the Jolly Roger: a skull over crossed bones on a black flag
    inked(ctx, function (g) {
      g.moveTo(14, 22); g.quadraticCurveTo(40, 12, 64, 22); g.quadraticCurveTo(90, 32, 114, 20);
      g.lineTo(114, 102); g.quadraticCurveTo(90, 114, 64, 104); g.quadraticCurveTo(40, 94, 14, 104); g.closePath();
    }, '#1e1e24');
    stroked(ctx, function (g) { g.moveTo(34, 92); g.lineTo(94, 50); g.moveTo(34, 50); g.lineTo(94, 92); }, CREAM, 9);
    [[30, 94], [98, 48], [30, 48], [98, 94]].forEach(function (b) { inked(ctx, circlePath(b[0], b[1], 7), CREAM, 3); });
    pbSkull(ctx, 64, 60, 1.05);
  });

  emblem('em_pb_coins', function (ctx) {
    // a heap of doubloons, one standing on its edge
    inked(ctx, function (g) { g.ellipse(64, 100, 44, 12, 0, 0, Math.PI * 2); }, '#b8862a', 4);
    [[40, 94], [62, 98], [86, 94], [50, 84], [76, 84], [62, 74]].forEach(function (c) {
      inked(ctx, function (g) { g.ellipse(c[0], c[1], 16, 6, 0, 0, Math.PI * 2); }, PB_GOLD, 3);
    });
    pbCoin(ctx, 74, 42, 26);
    stroked(ctx, function (g) { g.moveTo(66, 32); g.lineTo(82, 52); g.moveTo(82, 32); g.lineTo(66, 52); }, '#c8901a', 4);
  });

  emblem('em_pb_x', function (ctx) {
    // a scrap of treasure map, a dotted trail to the red X
    inked(ctx, poly([[16, 26], [108, 18], [114, 100], [22, 110]]), '#e8d8a8');
    stroked(ctx, function (g) { g.moveTo(30, 94); g.quadraticCurveTo(44, 60, 66, 74); g.quadraticCurveTo(80, 82, 82, 52); },
            '#7a4a20', 4);
    stroked(ctx, function (g) { g.moveTo(66, 30); g.lineTo(96, 60); g.moveTo(96, 30); g.lineTo(66, 60); }, PB_RED, 10);
  });

  emblem('em_pb_chest', function (ctx) {
    // a treasure chest, lid up, gold spilling over its lip
    inked(ctx, function (g) { g.rect(20, 58, 88, 50); }, PB_WOOD);
    inked(ctx, function (g) { g.moveTo(20, 58); g.lineTo(28, 22); g.lineTo(100, 22); g.lineTo(108, 58); g.closePath(); }, '#6a4220');
    [[48, 50], [64, 46], [80, 50], [56, 56], [72, 56]].forEach(function (c) { pbCoin(ctx, c[0], c[1], 9); });
    inked(ctx, function (g) { g.rect(36, 58, 10, 50); g.rect(82, 58, 10, 50); }, PB_GOLD, 3);
    inked(ctx, function (g) { g.rect(56, 70, 16, 16); }, PB_GOLD, 3);
  });

  emblem('em_pb_idol', function (ctx) {
    // the cursed idol, its red eyes glaring
    inked(ctx, function (g) { g.rect(36, 96, 56, 14); }, '#b88a20');
    inked(ctx, function (g) { g.rect(46, 60, 36, 38); }, PB_GOLD);
    inked(ctx, function (g) { g.moveTo(38, 28); g.lineTo(90, 28); g.lineTo(86, 62); g.lineTo(42, 62); g.closePath(); }, PB_GOLD);
    inked(ctx, function (g) { g.rect(32, 20, 64, 10); }, '#c89a20', 3);
    inked(ctx, function (g) { g.rect(48, 38, 12, 8); g.rect(68, 38, 12, 8); }, '#ff2a2a', 3);
    stroked(ctx, function (g) { g.moveTo(52, 54); g.lineTo(76, 54); }, '#8a5a10', 4);
  });

  emblem('em_pb_hold', function (ctx) {
    // a raider's hand out of the hold's hatch, clutching a gold bar
    inked(ctx, function (g) { g.rect(18, 70, 92, 40); }, '#4a2e18');
    stroked(ctx, function (g) {
      for (var i = 0; i < 5; i++) { g.moveTo(24 + i * 20, 72); g.lineTo(24 + i * 20, 108); }
    }, '#a87a4a', 4);
    inked(ctx, poly([[40, 24], [92, 24], [100, 42], [32, 42]]), PB_GOLD);
    inked(ctx, function (g) { g.rect(52, 42, 26, 34); }, '#f5cd30');
    stroked(ctx, function (g) { g.moveTo(58, 46); g.lineTo(58, 60); g.moveTo(66, 46); g.lineTo(66, 60); g.moveTo(74, 46); g.lineTo(74, 60); }, '#c8a020', 3);
  });

  emblem('em_pb_cutlass', function (ctx) {
    // two cutlasses crossed, their guards gold
    [[1, PB_RED], [-1, PB_BLUE]].forEach(function (side) {
      var s = side[0];
      inked(ctx, function (g) {
        g.moveTo(64 - s * 44, 108); g.quadraticCurveTo(64 - s * 10, 60, 64 + s * 40, 16);
        g.lineTo(64 + s * 46, 24); g.quadraticCurveTo(64 - s * 0, 66, 64 - s * 34, 108); g.closePath();
      }, '#dfe4ea', 4);
      inked(ctx, circlePath(64 - s * 40, 96, 10), PB_GOLD, 4);
      stroked(ctx, function (g) { g.moveTo(64 - s * 40, 98); g.lineTo(64 - s * 52, 114); }, side[1], 8);
    });
  });

  emblem('em_pb_pistol', function (ctx) {
    // a flintlock, its muzzle smoking
    inked(ctx, circlePath(102, 34, 14), '#e8e8e8', 3);
    inked(ctx, circlePath(112, 18, 9), '#f4f4f4', 3);
    inked(ctx, function (g) { g.rect(26, 46, 70, 14); }, PB_IRON);
    inked(ctx, function (g) {
      g.moveTo(20, 54); g.lineTo(50, 54); g.lineTo(46, 70); g.quadraticCurveTo(40, 98, 22, 104);
      g.quadraticCurveTo(10, 100, 16, 86); g.quadraticCurveTo(22, 70, 20, 54); g.closePath();
    }, PB_WOOD);
    inked(ctx, circlePath(18, 98, 8), PB_GOLD, 3);
    inked(ctx, poly([[44, 40], [52, 30], [58, 34], [52, 46]]), PB_GOLD, 3);
    stroked(ctx, function (g) { g.moveTo(40, 72); g.quadraticCurveTo(46, 82, 54, 72); }, PB_GOLD, 4);
  });

  emblem('em_pb_cannon', function (ctx) {
    // a deck cannon firing, the shot and its smoke going out
    inked(ctx, function (g) { g.rect(18, 84, 60, 16); }, PB_WOOD);
    inked(ctx, circlePath(32, 100, 10), '#6a4220', 4);
    inked(ctx, circlePath(66, 100, 10), '#6a4220', 4);
    inked(ctx, function (g) {
      g.moveTo(16, 70); g.lineTo(82, 52); g.lineTo(86, 66); g.lineTo(24, 90); g.closePath();
    }, PB_IRON);
    inked(ctx, circlePath(98, 42, 14), '#e8e8e8', 3);
    inked(ctx, circlePath(110, 56, 10), '#f4f4f4', 3);
    inked(ctx, circlePath(108, 22, 7), '#2a2a30', 3);
  });

  emblem('em_pb_catch', function (ctx) {
    // a gold bar on its arc, dropping into a pair of hands
    stroked(ctx, function (g) { g.moveTo(14, 70); g.quadraticCurveTo(50, 4, 90, 50); }, CREAM, 4);
    inked(ctx, poly([[74, 40], [104, 40], [108, 56], [70, 56]]), PB_GOLD);
    inked(ctx, function (g) {
      g.moveTo(54, 112); g.lineTo(58, 80); g.quadraticCurveTo(62, 70, 72, 74); g.lineTo(90, 82);
      g.lineTo(108, 76); g.quadraticCurveTo(118, 76, 116, 86); g.lineTo(98, 112); g.closePath();
    }, '#f5cd30');
    stroked(ctx, function (g) { g.moveTo(76, 86); g.lineTo(98, 88); }, '#c8a020', 3);
  });

  emblem('em_pb_anchor', function (ctx) {
    // an anchor rising out of the waves
    inked(ctx, function (g) {
      g.moveTo(10, 100); g.quadraticCurveTo(26, 88, 42, 100); g.quadraticCurveTo(58, 112, 74, 100);
      g.quadraticCurveTo(90, 88, 106, 100); g.lineTo(118, 100); g.lineTo(118, 116); g.lineTo(10, 116); g.closePath();
    }, PB_SEA, 4);
    inked(ctx, circlePath(64, 22, 10), PB_IRON, 5);
    stroked(ctx, function (g) { g.moveTo(64, 32); g.lineTo(64, 96); g.moveTo(44, 44); g.lineTo(84, 44); }, PB_IRON, 9);
    stroked(ctx, function (g) { g.moveTo(28, 70); g.quadraticCurveTo(34, 98, 64, 96); g.quadraticCurveTo(94, 98, 100, 70); }, PB_IRON, 9);
    inked(ctx, poly([[22, 76], [28, 62], [36, 74]]), PB_IRON, 3);
    inked(ctx, poly([[106, 76], [100, 62], [92, 74]]), PB_IRON, 3);
  });

  emblem('em_pb_map', function (ctx) {
    // the four islands round a compass rose: a skull, a lighthouse, a fort
    // flag and a volcano
    inked(ctx, circlePath(64, 64, 50), PB_SEA);
    inked(ctx, poly([[64, 30], [70, 58], [98, 64], [70, 70], [64, 98], [58, 70], [30, 64], [58, 58]]), CREAM, 3);
    inked(ctx, circlePath(64, 64, 6), PB_RED, 2);
    pbSkull(ctx, 32, 32, 0.45);
    inked(ctx, function (g) { g.rect(90, 18, 8, 22); }, '#f4f4f4', 3);
    inked(ctx, function (g) { g.rect(90, 22, 8, 5); g.rect(90, 32, 8, 5); }, PB_RED, 1);
    stroked(ctx, function (g) { g.moveTo(30, 108); g.lineTo(30, 86); }, CREAM, 3);
    inked(ctx, poly([[32, 86], [46, 90], [32, 96]]), PB_BLUE, 2);
    inked(ctx, poly([[84, 108], [96, 86], [108, 108]]), '#3a2a26', 3);
    inked(ctx, circlePath(96, 84, 4), '#ff8a2a', 2);
  });

  // ---- rail_rivals: circus

  // ---- end circus

  // ---- rail_rivals: windwagon

  // ---- end windwagon

  // ---- rail_rivals: attic

  // ---- end attic

  // ---- rail_rivals: ghosttrain

  // ---- end ghosttrain

  // ---- rail_rivals: redwood

  // ---- end redwood

  // ---- rail_rivals: sevenhills

  // ---- end sevenhills

  // ---- rail_rivals: polarnight

  // ---- end polarnight

  // ---- rail_rivals: magnet

  // ---- end magnet

  // ---- prop_panic: postoffice

  // ---- end postoffice

  // ---- prop_panic: penguins

  // ---- end penguins

  // ---- prop_panic: olympus

  // ---- end olympus

  // ---- prop_panic: gameshow

  // ---- end gameshow

  // ---- prop_panic: yokai

  // ---- end yokai

  // ---- prop_panic: dollhouse

  // ---- end dollhouse

  // ---- prop_panic: airport

  // ---- end airport

  // ---- prop_panic: seaside

  // ---- end seaside

  // ---- whodunit: palais

  emblem('em_wd_palais', function (ctx) {
    // a gilt looking-glass, cracked across, a face in it that is not yours
    inked(ctx, function (g) { g.ellipse(64, 54, 38, 44, 0, 0, Math.PI * 2); }, WD_GOLD);
    inked(ctx, function (g) { g.ellipse(64, 54, 29, 35, 0, 0, Math.PI * 2); }, '#bcd8ec', 4);
    inked(ctx, function (g) { g.ellipse(64, 58, 13, 17, 0, 0, Math.PI * 2); }, CREAM, 3);
    inked(ctx, circlePath(58, 55, 2.6), INK, 1);
    inked(ctx, circlePath(70, 55, 2.6), INK, 1);
    stroked(ctx, function (g) { g.arc(64, 62, 6, 0.3, 2.8); }, WD_RED, 3);
    stroked(ctx, function (g) { g.moveTo(84, 26); g.lineTo(68, 44); g.lineTo(78, 56); g.lineTo(56, 88); }, '#ffffff', 3);
    inked(ctx, function (g) { g.rect(57, 96, 14, 24); }, WD_GOLD, 4);
  });

  // ---- end palais

  // ---- whodunit: cabinet

  emblem('em_wd_cabinet', function (ctx) {
    // a magician's cabinet, its door ajar on nothing at all, stars about it
    inked(ctx, poly([[34, 16], [94, 16], [94, 114], [34, 114]]), '#3a2a7a');
    inked(ctx, poly([[42, 26], [86, 26], [86, 106], [42, 106]]), '#0e0a1e', 4);
    inked(ctx, poly([[42, 26], [20, 34], [20, 116], [42, 106]]), WD_RED, 4);
    inked(ctx, circlePath(26, 76, 3), WD_GOLD, 2);
    [[64, 46, 9], [74, 72, 6], [55, 88, 7]].forEach(function (s) {
      inked(ctx, poly([[s[0], s[1] - s[2]], [s[0] + s[2] * 0.3, s[1] - s[2] * 0.3], [s[0] + s[2], s[1]],
                       [s[0] + s[2] * 0.3, s[1] + s[2] * 0.3], [s[0], s[1] + s[2]], [s[0] - s[2] * 0.3, s[1] + s[2] * 0.3],
                       [s[0] - s[2], s[1]], [s[0] - s[2] * 0.3, s[1] - s[2] * 0.3]]), WD_GOLD, 2);
    });
    inked(ctx, poly([[28, 8], [100, 8], [94, 18], [34, 18]]), WD_GOLD, 4);
  });

  // ---- end cabinet

  // ---- whodunit: chess

  emblem('em_wd_chess', function (ctx) {
    // king and rook, and the arrows of them changing places
    inked(ctx, poly([[22, 104], [54, 104], [50, 92], [48, 62], [54, 56], [54, 42], [47, 42], [47, 48], [42, 48],
                     [42, 42], [34, 42], [34, 48], [29, 48], [29, 42], [22, 42], [22, 56], [28, 62], [26, 92]]), CREAM);
    inked(ctx, poly([[74, 104], [108, 104], [102, 90], [98, 66], [108, 46], [96, 50], [95, 40], [87, 40], [86, 50],
                     [74, 46], [84, 66], [80, 90]]), '#3a3a46');
    stroked(ctx, function (g) { g.moveTo(91, 22); g.lineTo(91, 40); g.moveTo(84, 30); g.lineTo(98, 30); }, WD_GOLD, 5);
    stroked(ctx, function (g) { g.arc(62, 40, 26, -2.5, -0.9); }, WD_RED, 5);
    inked(ctx, poly([[74, 12], [88, 18], [76, 28]]), WD_RED, 3);
    stroked(ctx, function (g) { g.arc(66, 92, 26, 0.75, 2.3); }, WD_BLUE, 5);
    inked(ctx, poly([[56, 120], [42, 116], [52, 105]]), WD_BLUE, 3);
  });

  // ---- end chess

  // ---- whodunit: onair

  emblem('em_wd_onair', function (ctx) {
    // a ribbon microphone, the waves off it, the red lamp lit over it
    inked(ctx, function (g) { g.rect(30, 8, 68, 20); }, WD_RED, 4);
    stroked(ctx, function (g) { g.moveTo(40, 18); g.lineTo(88, 18); }, '#ffe8c8', 5);
    inked(ctx, function (g) { g.ellipse(64, 60, 20, 27, 0, 0, Math.PI * 2); }, WD_STEEL);
    [48, 56, 64, 72].forEach(function (y) {
      stroked(ctx, function (g) { g.moveTo(49, y); g.lineTo(79, y); }, '#6a7280', 3);
    });
    inked(ctx, function (g) { g.rect(59, 86, 10, 18); }, '#6a7280', 3);
    inked(ctx, function (g) { g.rect(42, 104, 44, 10); }, '#4a4e58', 4);
    stroked(ctx, function (g) { g.arc(64, 60, 34, -0.7, 0.7); }, WD_GOLD, 4);
    stroked(ctx, function (g) { g.arc(64, 60, 46, -0.6, 0.6); }, WD_GOLD, 4);
    stroked(ctx, function (g) { g.arc(64, 60, 34, 2.44, 3.84); }, WD_GOLD, 4);
    stroked(ctx, function (g) { g.arc(64, 60, 46, 2.54, 3.74); }, WD_GOLD, 4);
  });

  // ---- end onair

  // ---- whodunit: edelweiss

  emblem('em_wd_edelweiss', function (ctx) {
    // an edelweiss on the snow, the mountain it came down from behind it
    inked(ctx, poly([[8, 104], [48, 26], [68, 60], [84, 38], [120, 104]]), '#6a7a94');
    inked(ctx, poly([[34, 53], [48, 26], [61, 48], [52, 46], [47, 56], [42, 48]]), '#f4f8fc', 3);
    for (var i = 0; i < 8; i++) {
      (function (a, r) {
        inked(ctx, function (g) {
          g.ellipse(64 + Math.cos(a) * 17, 82 + Math.sin(a) * 17, r, 6.5, a, 0, Math.PI * 2);
        }, '#fbfaf2', 3);
      })(i * Math.PI / 4 + 0.2, i % 2 ? 15 : 18);
    }
    [[64, 82], [57, 78], [71, 78], [60, 89], [69, 89]].forEach(function (c) {
      inked(ctx, circlePath(c[0], c[1], 4.4), WD_GOLD, 2);
    });
  });

  // ---- end edelweiss

  // ---- whodunit: rangmahal

  emblem('em_wd_rangmahal', function (ctx) {
    // a hand held up, printed in powder, clouds of colour behind it
    [[38, 42, 26, '#ff5a9a'], [92, 46, 24, '#ffc83a'], [44, 92, 24, '#5ad06a'], [92, 90, 22, '#4a9ae8']].forEach(function (c) {
      inked(ctx, circlePath(c[0], c[1], c[2]), c[3], 3);
    });
    inked(ctx, function (g) {
      g.moveTo(48, 108); g.lineTo(44, 74); g.lineTo(32, 60); g.quadraticCurveTo(30, 50, 40, 53); g.lineTo(49, 62);
      g.lineTo(47, 32); g.quadraticCurveTo(52, 25, 57, 32); g.lineTo(60, 58); g.lineTo(61, 24);
      g.quadraticCurveTo(67, 17, 72, 24); g.lineTo(72, 58); g.lineTo(77, 30); g.quadraticCurveTo(83, 24, 87, 32);
      g.lineTo(83, 62); g.lineTo(90, 46); g.quadraticCurveTo(98, 43, 98, 52); g.lineTo(88, 84); g.lineTo(84, 108);
      g.closePath();
    }, '#e0402e');
    stroked(ctx, function (g) { g.arc(66, 82, 9, 0, 5.2); }, CREAM, 3);
  });

  // ---- end rangmahal

  // ---- whodunit: golem

  emblem('em_wd_golem', function (ctx) {
    // the golem's great clay head, the word on its brow, its eyes alight
    inked(ctx, poly([[28, 112], [22, 70], [34, 26], [64, 14], [94, 26], [106, 70], [100, 112]]), '#a8744a');
    inked(ctx, poly([[44, 34], [84, 34], [84, 50], [44, 50]]), '#f2e6c8', 3);
    stroked(ctx, function (g) {
      g.moveTo(52, 38); g.lineTo(56, 46); g.moveTo(62, 38); g.lineTo(62, 46); g.lineTo(68, 46);
      g.moveTo(74, 46); g.lineTo(74, 38); g.lineTo(79, 38);
    }, INK, 3);
    inked(ctx, function (g) { g.rect(38, 62, 18, 11); }, '#ffb347', 4);
    inked(ctx, function (g) { g.rect(72, 62, 18, 11); }, '#ffb347', 4);
    inked(ctx, poly([[44, 92], [84, 92], [80, 102], [48, 102]]), '#5a3a24', 4);
    stroked(ctx, function (g) { g.moveTo(94, 30); g.lineTo(86, 44); g.lineTo(94, 54); }, '#6a4428', 3);
    stroked(ctx, function (g) { g.moveTo(30, 84); g.lineTo(40, 88); g.lineTo(36, 98); }, '#6a4428', 3);
  });

  // ---- end golem

  // ---- whodunit: lair

  emblem('em_wd_lair', function (ctx) {
    // a volcano with a lit window in it, and a trapdoor hanging open below
    inked(ctx, poly([[10, 82], [44, 30], [84, 30], [118, 82]]), '#5a4a52');
    inked(ctx, poly([[44, 30], [54, 42], [62, 34], [70, 46], [84, 30]]), '#ff6a2a', 3);
    stroked(ctx, function (g) { g.moveTo(56, 22); g.quadraticCurveTo(48, 12, 60, 6); g.moveTo(74, 24); g.quadraticCurveTo(84, 14, 76, 6); },
            CREAM, 4);
    inked(ctx, function (g) { g.ellipse(64, 62, 19, 8, 0, 0, Math.PI * 2); }, '#8fe6ff', 3);
    inked(ctx, function (g) { g.rect(14, 82, 100, 10); }, WD_STEEL, 4);
    inked(ctx, poly([[42, 82], [86, 82], [86, 92], [42, 92]]), '#0e0e16', 3);
    inked(ctx, poly([[42, 92], [50, 92], [44, 120], [36, 118]]), WD_GOLD, 3);
    inked(ctx, poly([[78, 92], [86, 92], [92, 118], [84, 120]]), WD_GOLD, 3);
  });

  // ---- end lair

  // ---- sky_sprint: loom

  // ---- end loom

  // ---- sky_sprint: skywhales

  // ---- end skywhales

  // ---- sky_sprint: owls

  // ---- end owls

  // ---- sky_sprint: ministry

  // ---- end ministry

  // ---- sky_sprint: jellydrift

  // ---- end jellydrift

  // ---- sky_sprint: fridge

  // ---- end fridge

  // ---- sky_sprint: davinci

  // ---- end davinci

  // ---- sky_sprint: constellations

  // ---- end constellations

  // ---- plunder_bay: bathtub

  // ---- end bathtub

  // ---- plunder_bay: inkwell

  // ---- end inkwell

  // ---- plunder_bay: toadstool

  // ---- end toadstool

  // ---- plunder_bay: hulltown

  // ---- end hulltown

  // ---- plunder_bay: powderkeg

  // ---- end powderkeg

  // ---- plunder_bay: serpent

  // ---- end serpent

  // ---- plunder_bay: xochi

  // ---- end xochi

  // ---- plunder_bay: lamps

  // ---- end lamps

  // @@ event world emblems go above this line @@

  void inked; void stroked; void poly; void circlePath; void CREAM; void INK;
  void emblem; void painter;
})(typeof window !== 'undefined' ? window : globalThis);
