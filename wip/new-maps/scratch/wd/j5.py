edits = [
('''    stroked(ctx, function (g) { g.moveTo(68, 16); g.lineTo(68, 30); }, '#8a6a24', 3);
  });

  emblem('em_wd_map', function (ctx) {
''',
'''    stroked(ctx, function (g) { g.moveTo(68, 16); g.lineTo(68, 30); }, '#8a6a24', 3);
  });

  // the places that bring files of their own (app/models/areas/whodunit/):
  // one each, em_wd_<place>, for the badge its twist gives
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

  emblem('em_wd_map', function (ctx) {
'''),
]
