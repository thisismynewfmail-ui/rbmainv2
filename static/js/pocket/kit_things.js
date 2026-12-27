/* POCKET WORLDS -- the prop kit, part three: things.

   Everything people keep, make, eat, play and perform with.  Books and
   stationery and paper craft; the film studio and the party; the kitchen and
   what comes out of it; the dig; rooms and their furniture, the toy box and
   what has rolled under the bed; the stage and the band; school, luggage and
   midwinter; what a level is made of, in the same plastic (gates, pads,
   targets, speech bubbles); and last, what the maps asked for by name.  See kit.js for the
   builder and how to put any of these on a map.

   Two sizes live here.  Furniture, food and instruments are true to a
   5.4-tall avatar.  What a map uses to make its player feel small -- books,
   pencils, buttons, socks, toys -- is built for somebody the height of a toy
   figure, and says so with the tag 'giant'; k 0.06 or so brings it back down
   to life. */
(function (global) {
  'use strict';

  var PK = global.PK, K = PK.Kit, C = K.C, prop = K.prop, any = K.any, shade = K.shade, mix = K.mix;
  var PI = Math.PI, TAU = PI * 2, HALF = PI / 2;
  var sin = Math.sin, cos = Math.cos, abs = Math.abs, max = Math.max, min = Math.min;
  var PAPER = '#fffaf0', PAGE = '#f6ecd4';

  /* Long things stand on end, or lie along x when asked to (o.lie): build it
     upright, ``len`` tall and ``r`` thick about its middle. */
  function longways(b, o, len, r, fn) {
    if (o.lie) b.push(-len / 2, r, 0, 0, 0, -HALF);
    fn(b);
    if (o.lie) b.pop();
  }
  /* Flat things (cutlery) lie on their backs, along x, unless o.stand. */
  function flatOn(b, o, len, r, fn) {
    if (!o.stand) b.push(-len / 2, r, 0, -HALF, -HALF, 0);
    fn(b);
    if (!o.stand) b.pop();
  }
  /* a wire bent through points */
  function wire(b, pts, w, col, o) { for (var i = 1; i < pts.length; i++) b.rod(pts[i - 1], pts[i], w, col, o); }
  function arcPts(cx, cy, r, from, to, n, z) {
    var out = []; for (var i = 0; i <= n; i++) { var a = from + (to - from) * i / n; out.push([cx + cos(a) * r, cy + sin(a) * r, z || 0]); }
    return out;
  }
  function each(n, fn) { for (var i = 0; i < n; i++) fn(i, i / n * TAU); }

  // ================================================================== at the desk
  /* a closed book lying flat, its spine to -x */
  function tome(b, x, y, z, w, h, d, col, yaw, o) {
    o = o || {};
    b.push(x, y, z, 0, yaw || 0, 0); b.box(0.1, 0.14, 0, w - 0.4, h - 0.28, d - 0.4, PAGE); b.box(0, 0, 0, w, 0.18, d, col);
    b.box(0, h - 0.18, 0, w, 0.18, d, col); b.box(-w / 2 + 0.06, 0.05, 0, 0.18, h - 0.1, d - 0.08, shade(col, -0.12));
    [-0.3, 0.3].forEach(function (t) { b.box(-w / 2 + 0.06, -0.03, d * t, 0.34, h + 0.06, 0.4, o.band || C.GOLD); }); b.pop();
  }
  prop('book', [10.1, 14, 2.6], 'book desk giant story', { col: any('#c8433a', '#2f6fb8', '#3f8f5a', '#7f4fa8', '#e0902e'), text: 'ONCE UPON A TIME',
      w: 10, h: 14, d: 2.4 }, function (b, o) {
    var w = o.w, h = o.h, d = o.d, c = o.col; b.box(0.12, 0.3, 0, w - 0.5, h - 0.6, d - 0.6, PAGE); b.box(0, 0, d / 2 - 0.15, w, h, 0.3, c);
    b.box(0, 0, -d / 2 + 0.15, w, h, 0.3, c); b.box(-w / 2 + 0.13, 0.04, 0, 0.34, h - 0.08, d - 0.1, shade(c, -0.14));
    [0.16, 0.84].forEach(function (t) { b.box(-w / 2 + 0.06, h * t - 0.2, 0, 0.36, 0.4, d - 0.05, C.GOLD); });
    b.box(0.2, h * 0.06, d / 2 - 0.1, w * 0.86, h * 0.88, 0.26, C.GOLD);
    b.box(0.2, h * 0.075, d / 2 - 0.06, w * 0.82, h * 0.85, 0.26, shade(c, 0.08));
    if (o.text) b.sign(o.text, 0.2, h * 0.52, d / 2, w * 0.7, h * 0.3, 0.2, PAPER, shade(c, -0.35));
    b.add('star', 0.2, h * 0.28, d / 2 + 0.06, w * 0.3, w * 0.285, 0.2, C.GOLD, { m: 'metal' });
  });
  prop('bookStack', [12.6, 8.8, 10], 'book desk giant', { cols: ['#c8433a', '#2f6fb8', '#e0902e', '#3f8f5a', '#7f4fa8'], n: 4 }, function (b, o, r) {
    var y = 0, n = PK.clamp(Math.round(o.n) || 4, 1, 9);
    for (var i = 0; i < n; i++) {
      var h = 1.6 + r() * 0.9, w = 11.4 - i * 0.7 + r() * 0.6;
      tome(b, r.range(-0.4, 0.4), y, r.range(-0.3, 0.3), w, h, w * 0.74, o.cols[i % o.cols.length] || '#c8433a', r.range(-0.16, 0.16)
          + (i % 2 ? PI : 0));
      y += h;
    }
    b.mark('top', 0, y, 0);
  });
  prop('bookRow', [15.3, 11.9, 7.7], 'book desk giant', { cols: ['#c8433a', '#2f6fb8', '#e0902e', '#3f8f5a', '#7f4fa8', '#23a69a'], n: 6 },
      function (b, o, r) {
    var x = -7.4, n = max(1, Math.round(o.n) || 6);
    for (var i = 0; i < n; i++) {
      var w = 13.2 / n * r.range(0.84, 1.12), h = r.range(9, 11.8), c = o.cols[i % o.cols.length] || '#c8433a', lean = i && i === n - 1 ? 0.2 : 0,
          D = 7.6 - (i % 2) * 0.3;
      b.push(x + w / 2 + h * sin(lean), w * 0.48 * sin(lean), (7.6 - D) * 0.3, 0, 0, lean); b.box(0, 0, 0, w * 0.92, h, D, c);
      b.box(0, h - 0.3, -0.24, w * 0.62, 0.36, D - 0.4, PAGE);
      [0.2, 0.78].forEach(function (t) { b.box(0, h * t, D / 2 - 0.1, w * 0.96, 0.3, 0.3, C.GOLD); });
      b.box(0, h * 0.42, D / 2 - 0.08, w * 0.5, h * 0.2, 0.26, PAPER); b.pop(); x += w;
    }
  });
  /* Lying open: the pages are a hill to walk on, their tops at about y = 2. */
  prop('openBook', [23, 3.1, 16.1], 'book desk giant story', { col: any('#c8433a', '#2f6fb8', '#3f8f5a'), text: 1, ribbon: '#e8433a' },
      function (b, o) {
    b.box(0, 0, 0, 23, 0.36, 15, o.col); b.box(0, 0.2, 0, 1.4, 0.4, 15.3, shade(o.col, -0.2));
    [-1, 1].forEach(function (s) {
      b.box(s * 5.5, 0.34, 0, 10.6, 0.5, 14, shade(PAGE, -0.06)); b.push(0, 0.8, 0, 0, s > 0 ? 0 : PI, 0);
      b.up('pk_page', 5.55, 0, 0, 10.9, 2.3, 13.8, PAPER, o.text ? { dec: 'pk_text', dw: 1 } : null); b.pop();
    });
    if (o.ribbon) {
      b.rod([0.1, 1.2, 0], [0.4, 1.5, 7.2], 0.7, o.ribbon, { t: 'box', d: 0.12 });
      b.rod([0.4, 1.5, 7.1], [0.6, 0.1, 8.4], 0.7, o.ribbon, { t: 'box', d: 0.12 });
    }
    b.mark('top', 5, 2.4, 0); b.mark('top', -5, 2.4, 0);
  });
  prop('pencil', [1.6, 15, 1.5], 'desk school giant', { col: any('#ffc21f', '#e8433a', '#2f8fd0', '#42a04b'), lie: 0, len: 15 }, function (b, o) {
    var L = o.len;
    longways(b, o, L, 0.68, function () {
      b.up('cyl', 0, 0, 0, 1.36, 1.2, 1.36, '#ff8fa8'); b.up('cyl', 0, 1.1, 0, 1.5, 1.2, 1.5, '#d5dae2', { m: 'metal' });
      b.up('cyl', 0, 1.55, 0, 1.56, 0.24, 1.56, '#a5b0be'); b.up('hexprism', 0, 2.2, 0, 1.56, L - 5, 1.36, o.col);
      b.up('cone', 0, L - 2.82, 0, 1.4, 2.8, 1.4, '#ecc490'); b.up('cone', 0, L - 0.86, 0, 0.47, 0.86, 0.47, '#33363f');
    });
  });
  prop('crayon', [1.9, 9, 1.8], 'desk school giant toy', { col: any('#e8433a', '#ff9f2e', '#ffd23f', '#42a04b', '#2f8fd0', '#8a5bd0', '#ff7fae'),
      lie: 0, len: 9 }, function (b, o) {
    var L = o.len;
    longways(b, o, L, 0.9, function () {
      b.up('cyl', 0, 0, 0, 1.7, L - 1.5, 1.7, o.col); b.up('cyl', 0, 0.7, 0, 1.8, L - 3, 1.8, shade(o.col, 0.4));
      [0.9, L - 2.7].forEach(function (y) { b.up('cyl', 0, y, 0, 1.87, 0.26, 1.87, C.INK); });
      b.up('pk_taper', 0, L - 1.55, 0, 1.4, 1.55, 1.4, o.col);
    });
  });
  prop('pen', [1.4, 13.9, 1.6], 'desk school giant', { col: any('#2a3a66', '#c8433a', '#2f7f5a'), lie: 0 }, function (b, o) {
    longways(b, o, 14, 0.72, function () {
      b.up('cyl', 0, 0.3, 0, 1.3, 7, 1.3, o.col); b.up('sph', 0, 0, 0, 1.3, 0.8, 1.3, o.col);
      b.up('cyl', 0, 7.2, 0, 1.44, 0.44, 1.44, C.GOLD, { m: 'metal' }); b.up('pk_taper', 0, 7.6, 0, 1.24, 3.4, 1.24, shade(o.col, -0.2));
      b.up('cone', 0, 10.7, 0, 0.84, 3.2, 0.84, C.GOLD, { m: 'metal' }); b.box(0, 2, 0.8, 0.3, 4.4, 0.2, C.GOLD, { m: 'metal' });
    });
  });
  prop('paintbrush', [1.5, 14, 1.5], 'desk school giant art', { col: any('#e8433a', '#2f8fd0', '#ffd23f', '#42a04b'), handle: '#d9a05a', lie: 0 },
      function (b, o) {
    longways(b, o, 14, 0.8, function () {
      b.up('pk_taper', 0, 0, 0, 0.9, 4, 0.9, o.handle, { r: [PI, 0, 0] }); b.up('pk_taper', 0, 3.9, 0, 0.92, 4.6, 0.92, o.handle);
      b.up('cyl', 0, 8.3, 0, 0.94, 1.9, 0.94, '#d5dae2', { m: 'metal' }); b.up('teardrop', 0, 9.9, 0, 1.5, 4.1, 1.5, '#8a5a36');
      b.up('teardrop', 0, 11.3, 0, 1.36, 2.7, 1.36, o.col);
    });
  });
  prop('ruler', [22.1, 0.5, 2.8], 'desk school giant flat', { col: '#ffd76a', len: 22 }, function (b, o) {
    var n = max(1, Math.round(o.len / 7.3)), w = o.len / n; b.box(0, 0, 0, o.len + 0.08, 0.4, 2.8, o.col); b.push(0, 0.42, 0, -HALF, 0, 0);
    for (var i = 0; i < n; i++) b.add('box', -o.len / 2 + (i + 0.5) * w, 0, 0, w, 2.7, 0.06, o.col, { dec: 'pk_ruler' }); b.pop();
    b.up('cyl', -o.len / 2 + 0.9, 0.36, 0.5, 0.7, 0.14, 0.7, '#6a5a3a');
  });
  prop('paperclip', [2.3, 6.6, 0.3], 'desk school giant small', { col: any('#c3cad4', '#e8433a', '#2f8fd0', '#42a04b'), lie: 0 }, function (b, o) {
    var q; if (o.lie) b.push(0, 0.2, 0, -HALF, 0, 0);
    q = [[0.55, 1.6, 0], [0.55, 4.9, 0]].concat(arcPts(0, 4.9, 0.55, 0, PI, 5), [[-0.55, 1.1, 0]], arcPts(0.25, 1.1, 0.8, PI, TAU, 6),
        [[1.05, 5.4, 0]], arcPts(0.05, 5.6, 1, 0, PI, 6), [[-0.95, 2.2, 0]]);
    wire(b, q.map(function (p) { return [p[0], p[1] - (o.lie ? 3.4 : 0.15), 0]; }), 0.32, o.col, { m: 'metal' }); if (o.lie) b.pop();
  });
  prop('inkPot', [5, 10.1, 4.6], 'desk school giant old', { col: '#2f4f9a', quill: '#ffffff' }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 4.6, 3, 4.6, '#a9cbe8', { m: 'glass' }); b.up('cyl', 0, 0.8, 0, 4.24, 1.1, 4.24, '#fff6dc');
    b.up('cyl', 0, 2.9, 0, 2.5, 0.9, 2.5, '#a9cbe8', { m: 'glass' }); b.up('cyl', 0, 3.7, 0, 2.9, 0.4, 2.9, C.GOLD, { m: 'metal' });
    b.up('cyl', 0, 4.04, 0, 2, 0.1, 2, o.col); b.push(0.2, 3.4, 0, 0, 0, -0.32); b.rod([0, 0, 0], [0, 3, 0], 0.16, '#f0e4c0');
    b.add('feather', 0, 4, 0, 1.9, 6, 0.16, o.quill); b.pop(); b.up('hemi', 2, 0, 1.6, 1.2, 0.12, 1, o.col);
  });
  prop('eraser', [5.6, 2, 2.6], 'desk school giant small', { col: '#2f7fd0', text: 'OOPS' }, function (b, o) {
    b.box(0, 0, 0, 5, 1.9, 2.3, '#fdf6f0', { t: 'rbox' }); b.box(-0.7, -0.0, 0, 3, 1.98, 2.4, o.col);
    b.box(-0.7, 0.02, 0, 2.2, 2.02, 2.48, '#ffffff'); b.sign(o.text, -0.7, 0.3, 1.22, 2.1, 1.4, 0.12, '#ffffff', o.col);
    b.up('pk_rock', 2.9, 0, 1.2, 0.4, 0.2, 0.4, '#d5cfd8');
  });
  prop('sharpener', [3.8, 2.3, 3.9], 'desk school giant small', { col: any('#e8433a', '#ffb81f', '#8a5bd0') }, function (b, o) {
    b.up('pk_trap', 0, 0, 0, 3, 2, 3.8, o.col); b.box(0, 1.94, 0.1, 1.2, 0.2, 2.8, '#d5dae2', { m: 'metal' });
    b.up('cyl', 0, 2.08, 0.1, 0.5, 0.14, 0.5, '#8f98a6'); b.add('cyl', 0, 0.96, 1.7, 1.2, 0.5, 1.2, C.INK, { r: [HALF, 0, 0] });
    [0, 1, 2].forEach(function (i) {
      b.add('pk_band', 1.75 + i * 0.12, 0.42, 1.2 - i * 0.9, 0.9, 0.2, 0.9, '#ecc490', { r: [0.7 + i * 0.3, i, 0.4] });
    });
  });
  prop('gluestick', [2.2, 6.6, 2.2], 'desk school giant small', { col: '#ffb81f', text: 'GLUE' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.9, 0.9, 1.9, C.RED); b.up('cyl', 0, 0.8, 0, 2.1, 4.6, 2.1, '#fffaf0'); b.up('cyl', 0, 1.6, 0, 2.18, 2.8, 2.18, o.col);
    b.sign(o.text, 0, 2.2, 0.98, 1.3, 1.5, 0.3, '#fffaf0', C.RED); b.up('cyl', 0, 5.3, 0, 1.6, 1.3, 1.6, '#f4f8ff');
  });
  prop('scissors', [6.1, 13.6, 1.1], 'desk school giant craft', { col: any('#e8433a', '#ff9f2e', '#8a5bd0') }, function (b, o) {
    [-1, 1].forEach(function (s) {
      b.push(0, 6.2, s * 0.12, 0, 0, s * 0.2); b.add('wedge', s * 0.12, 3.9, 0, 0.22, 7.6, 1.3, '#d5dae2', { r: [0, s * HALF, 0], m: 'metal' });
      b.rod([0, 0.4, 0], [-s * 0.4, -3.5, 0], 0.9, o.col, { t: 'rbox', d: 0.36 }); b.pop();
      b.add('torus', s * 1.55, 1.8, s * 0.12, 3, 1.4, 3.6, o.col, { r: [HALF, 0, 0] });
    });
    b.add('cyl', 0, 6.3, 0, 0.9, 0.7, 0.9, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
  });
  prop('letterBlock', [3.4, 3.4, 3.4], 'toy school giant small', { text: any('A', 'B', 'C'),
      col: any('#e8433a', '#2f8fd0', '#42a04b', '#ff9f2e', '#8a5bd0') }, function (b, o) {
    var t = String(o.text === undefined ? 'A' : o.text).charAt(0) || 'A'; b.box(0, 0, 0, 3.3, 3.3, 3.3, o.col, { t: 'rbox' });
    for (var i = 0; i < 4; i++) {
      b.push(0, 1.65, 0, 0, i * HALF, 0); b.add('box', 0, 0, 1.64, 2.6, 2.6, 0.16, '#fdf1d6', { dec: K.sign(t, '#fdf1d6', o.col, 1) }); b.pop();
    }
    b.push(0, 1.65, 0, -HALF, 0, 0); b.add('box', 0, 0, 1.64, 2.6, 2.6, 0.16, '#fdf1d6', { dec: K.sign(t, '#fdf1d6', o.col, 1) }); b.pop();
    b.mark('top', 0, 3.4, 0);
  });
  /* a word of them */
  prop('letterBlocks', [11.2, 3.4, 3.7], 'toy school giant sign', { text: 'ABC', cols: ['#e8433a', '#2f8fd0', '#42a04b', '#ff9f2e', '#8a5bd0'] },
      function (b, o, r) {
    var t = String(o.text === undefined ? '' : o.text).slice(0, 14);
    for (var i = 0; i < t.length; i++) if (t.charAt(i) !== ' ') b.put('letterBlock', (i - (t.length - 1) / 2) * 3.8, 0, 0,
        { text: t.charAt(i), col: o.cols[i % o.cols.length] || '#e8433a', yaw: r.range(-0.1, 0.1) });
  });
  prop('notebook', [9.8, 12.4, 1.9], 'desk school giant', { col: any('#2f8fd0', '#e8433a', '#42a04b'), text: 'NOTES' }, function (b, o) {
    b.push(0, -0.17, 0, -0.06, 0, 0); b.box(0, 0.2, -0.3, 9.2, 12.4, 0.3, shade(o.col, -0.2)); b.box(0, 0.3, 0, 9, 12.2, 0.5, PAPER);
    b.box(0, 0.2, 0.34, 9.2, 12.4, 0.24, o.col); b.sign(o.text, 0.4, 7.4, 0.44, 5.6, 2.6, 0.16, PAPER, C.INK);
    for (var i = 0; i < 9; i++) b.add('pk_band', -4.5, 1.4 + i * 1.28, 0, 1.3, 0.24, 1.3, '#a5b0be', { r: [0, 0, 0], m: 'metal' }); b.pop();
  });
  prop('stickyNote', [4.8, 1, 4.8], 'desk school giant small flat', { col: any('#ffe45a', '#ff9ec7', '#a8e06a', '#8ad4f4'), text: 'TO DO' },
      function (b, o) {
    b.box(0, 0, 0, 4.8, 0.5, 4.8, shade(o.col, -0.08)); b.push(0, 0.52, -2.4, -0.09, 0, 0); b.box(0, 0, 2.4, 4.8, 0.06, 4.8, o.col);
    b.push(0, 0.08, 2.4, -HALF, 0, 0); b.add('box', 0, 0.5, 0, 3.8, 2, 0.05, o.col, { dec: K.sign(o.text, o.col, C.INK, 1.9) }); b.pop(); b.pop();
  });
  prop('pushPin', [2.5, 4.2, 2.5], 'desk school giant small', { col: any('#e8433a', '#2f8fd0', '#ffd23f', '#42a04b') }, function (b, o) {
    b.push(0, 0, 0, 0.12, 0, 0.1); b.up('cone', 0, 0, 0, 0.3, 1.9, 0.3, '#d5dae2', { r: [PI, 0, 0], m: 'metal' });
    b.up('cyl', 0, 1.7, 0, 2.5, 0.4, 2.5, o.col); b.up('pk_taper', 0, 2, 0, 1.6, 1.6, 1.6, o.col);
    b.up('cyl', 0, 3.5, 0, 2, 0.6, 2, shade(o.col, 0.1)); b.pop();
  });
  prop('envelope', [9, 6, 1.1], 'desk post giant', { col: '#fff6e0', seal: '#e8433a' }, function (b, o) {
    b.push(0, 0, 0, -0.08, 0, 0); b.box(0, 0.05, 0, 9, 6, 0.5, o.col);
    b.add('tri', 0, 4.4, 0.3, 8.7, 3.2, 0.12, shade(o.col, -0.07), { r: [0, 0, PI] });
    b.add('tri', 0, 1.38, 0.24, 8.6, 2.6, 0.12, shade(o.col, -0.04)); b.add('disc', 0, 3, 0.36, 1.5, 1.5, 0.24, o.seal);
    b.add('heart', 0, 3, 0.48, 0.7, 0.68, 0.14, shade(o.seal, 0.3)); b.pop();
  });
  prop('stamp', [6, 6.9, 0.8], 'desk post giant', { col: '#52b6ea', text: '1' }, function (b, o) {
    b.push(0, 0, 0, -0.06, 0, 0); b.box(0, 0.25, 0, 5.4, 6.4, 0.26, PAPER);
    [-1, 1].forEach(function (s) {
      each(6, function (i) { b.add('cyl', s * 2.7, 0.9 + i * 1.02, 0, 0.6, 0.25, 0.6, PAPER, { r: [HALF, 0, 0] }); });
      each(5, function (i) { b.add('cyl', -2.04 + i * 1.02, s > 0 ? 6.64 : 0.3, 0, 0.6, 0.25, 0.6, PAPER, { r: [HALF, 0, 0] }); });
    });
    b.box(0, 0.9, 0.06, 4.6, 5.1, 0.22, o.col); b.add('cyl', 1, 4.6, 0.12, 1.3, 0.22, 1.3, '#ffe04a', { r: [HALF, 0, 0] });
    b.add('tri', -0.9, 2.2, 0.12, 3, 2.4, 0.2, '#42a04b'); b.add('tri', 1.1, 1.9, 0.17, 2.4, 1.8, 0.2, '#5cc06a');
    b.box(0, 0.93, 0.2, 4.5, 0.34, 0.2, '#2f8a48'); b.sign(o.text, -1.6, 4.7, 0.12, 1.1, 1.1, 0.2, o.col, '#ffffff'); b.pop();
  });
  prop('rubberStamp', [3.8, 5, 2.6], 'desk post giant small', { col: '#a8623a' }, function (b, o) {
    b.box(0, 0.4, 0, 3.8, 0.9, 2.6, o.col, { t: 'rbox' }); b.box(0, 0, 0, 3.4, 0.5, 2.3, '#e8433a');
    b.up('pk_taper', 0, 1.2, 0, 1.4, 1.8, 1.4, shade(o.col, 0.12)); b.up('sph', 0, 2.6, 0, 1.9, 2.4, 1.9, shade(o.col, 0.2));
  });
  prop('magnifyingGlass', [6.6, 10.8, 1.2], 'desk detective giant', { col: '#5a3a28' }, function (b, o) {
    b.up('pk_pill', 0, 0, 0, 1.2, 4.4, 1.2, o.col); b.up('cyl', 0, 4, 0, 0.8, 0.8, 0.8, C.GOLD, { m: 'metal' });
    b.add('torus', 0, 7.5, 0, 6.6, 3, 6.6, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
    b.add('cyl', 0, 7.5, 0, 5.4, 0.3, 5.4, '#bfe8fb', { r: [HALF, 0, 0], m: 'glass', a: 0.5 });
    [[-0.9, 0.5, 3], [-0.2, 0.24, 3.4]].forEach(function (q) {
      b.add('box', q[0], 7.7, 0.18, q[1], q[2], 0.04, '#ffffff', { r: [0, 0, -0.6], a: 0.7 });
    });
  });
  prop('calculator', [6.2, 9.2, 2.1], 'desk school giant', { col: '#3a4258', text: '7 x 8 = 56' }, function (b, o) {
    b.push(0, 0, 0, -0.12, 0, 0); b.box(0, 0, 0, 6.2, 9.2, 1, o.col, { t: 'rbox' });
    b.sign(o.text, 0, 6.9, 0.44, 5.2, 1.6, 0.2, '#c8e0b8', '#33403a');
    each(16, function (i) {
      b.box(-1.95 + (i % 4) * 1.3, 0.7 + (i >> 2) * 1.48, 0.5, 1, 1.1, 0.3, i % 4 === 3 ? '#ff9f2e' : (i === 0 ? '#e8433a' : '#f4f1e6'),
          { t: 'rbox' });
    });
    b.pop();
  });
  prop('paintPalette', [9, 1, 7], 'school art giant flat', { col: '#e0b078' }, function (b, o) {
    b.push(0, 0.3, 0, -HALF, 0, 0); b.add('pk_fiddle', 0, 0, 0, 7, 9, 0.5, o.col, { r: [0, 0, HALF] }); b.pop();
    [['#e8433a', -3.2, 0.9], ['#ff9f2e', -1.9, -1.3], ['#ffd23f', 0, -2], ['#42a04b', 2, -1.6], ['#2f8fd0', 3.2, 0],
        ['#8a5bd0', 2.6, 1.7]].forEach(function (q) {
      b.up('sph', q[1], 0.44, q[2], 1.4, 0.6, 1.2, q[0]);
    });
    b.up('cyl', -0.6, 0.5, 1.6, 1.1, 0.08, 1.1, '#5a4a3a');
  });
  prop('tapeRoll', [7.4, 6, 2.1], 'desk school giant', { col: '#ffd76a' }, function (b, o) {
    b.add('ring', 0, 3, 0, 6, 1.9, 6, o.col, { r: [HALF, 0, 0] }); b.add('pk_band', 0, 3, 0, 4.4, 2.1, 4.4, '#c98f56', { r: [HALF, 0, 0] });
    b.box(3.4, 0, 0, 2, 0.12, 1.9, o.col);
  });
  prop('scroll', [7.9, 5.4, 1.4], 'desk old story pirate dig', { col: '#f2dfb0', text: '', map: 1 }, function (b, o) {
    b.push(0, 0.5, 0, -0.1, 0, 0);
    b.box(0, 0.2, 0, 6, 4.2, 0.12, o.col, o.text ? { dec: K.sign(o.text, o.col, '#6a4426', 6 / 4.2) } : (o.map ? { dec: 'pb_map' } : null));
    [0, 4.4].forEach(function (y) {
      b.add('cyl', 0, y, 0, 1, 6.2, 1, shade(o.col, -0.1), { r: [0, 0, HALF] });
      [-1, 1].forEach(function (s) { b.add('sph', s * 3.5, y, 0, 0.9, 0.9, 0.9, C.WOOD); });
    });
    b.pop();
  });
  prop('penPot', [5.7, 13.1, 6.1], 'desk school giant', { col: any('#ff7fae', '#52b6ea', '#ffd23f') }, function (b, o) {
    b.up('pk_cup', 0, 0, 0, 5, 5.6, 5, o.col, { dec: 'pk_dots', dw: 1 });
    [['pencil', -0.8, 0.4, 0.14, 0.76], ['crayon', 0.9, 0.5, -0.16, 1], ['paintbrush', 0, -0.9, 0.02, 0.92, -0.19],
        ['pencil', 0.9, -0.6, -0.2, 0.68]].forEach(function (q, i) {
      b.put(q[0], q[1], 0.5, q[2], { rz: q[3], k: q[4], rx: q[5], seed: i });
    });
  });
  prop('typewriter', [7.2, 5.9, 6], 'desk old story', { col: '#3f8f86', text: 'CHAPTER ONE' }, function (b, o) {
    b.box(0, 0, 0, 7, 1, 6, o.col, { t: 'rbox' }); b.add('wedge', 0, 1.45, 1.4, 6.4, 1.1, 2.9, shade(o.col, -0.1));
    b.box(0, 0.9, -1.4, 6.6, 1.7, 2.8, o.col, { t: 'rbox' });
    each(15, function (i) {
      var z = 0.5 + Math.floor(i / 5) * 0.86;
      b.up('cyl', -2.4 + (i % 5) * 1.2 + (i > 4 && i < 10 ? 0.3 : 0) - 0.1, 2 - (z + 0.05) * 0.38 + 0.02, z, 0.74, 0.44, 0.74, '#fff6dc');
    });
    b.add('cyl', 0, 3.1, -1.6, 1.1, 6.4, 1.1, C.INK, { r: [0, 0, HALF] });
    [-1, 1].forEach(function (s) { b.add('cyl', s * 3.4, 3.1, -1.6, 1.4, 0.4, 1.4, C.STEEL, { r: [0, 0, HALF], m: 'metal' }); });
    b.add('box', 0, 4.7, -1.75, 4.4, 2.5, 0.1, PAPER, { r: [-0.16, 0, 0], dec: K.sign(o.text, PAPER, C.INK, 4.4 / 2.5) });
  });
  prop('globe', [5.4, 6.9, 4.4], 'school desk', { col: '#3a8fe0' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 3.2, 0.5, 3.2, C.WOOD); b.up('cyl', 0, 0.4, 0, 0.6, 1.2, 0.6, C.GOLD, { m: 'metal' }); b.push(0, 4.2, 0, 0, 0, 0.4);
    b.add('pk_band', 0, 0, 0, 5.4, 0.4, 5.4, C.GOLD, { r: [HALF, 0, 0], m: 'metal' }); b.up('cyl', 0, -2.8, 0, 0.3, 5.6, 0.3, C.GOLD, { m: 'metal' });
    b.mover('globe', 0, 0, 0, { spin: 0.7 }, function () { b.add('sph', 0, 0, 0, 4.6, 4.6, 4.6, o.col, { dec: 'pk_lands', dw: 1 }); }); b.pop();
  });

  // =================================================================== paper craft
  /* Card and paper, cut and folded: everything keeps its edges and its slots,
     and nothing is round that could not be. */
  prop('paperTree', [5, 7.8, 5], 'paper tree nature giant', { col: any('#5cb86a', '#7fc86a', '#3f9f7a') }, function (b, o) {
    [0, HALF].forEach(function (t, k) {
      b.push(0, 0, 0, 0, t, 0); b.box(0, 0, 0, 0.9, 2, 0.12, '#b98a5c');
      [[5, 3.4, 1.4], [3.9, 3, 3.2], [2.7, 2.8, 5]].forEach(function (q, i) {
        b.up('tri', 0, q[2], 0, q[0], q[1], 0.18, shade(o.col, (k ? -0.08 : 0.06) + i * 0.05));
      });
      b.pop();
    });
    b.box(0, 0, 0, 2.6, 0.12, 2.6, shade(o.col, 0.3));
  });
  prop('paperMountain', [17.9, 11.1, 3.8], 'paper nature backdrop giant', { col: any('#8fa0c8', '#a88fc0', '#7fb0a8') }, function (b, o) {
    [[-3.6, -1.6, 11, 11, 0], [4, -0.4, 9.6, 8, -0.08], [-1, 1, 8, 5.4, 0.12]].forEach(function (q, i) {
      b.up('tri', q[0], 0, q[1], q[2], q[3], 0.24, shade(o.col, q[4]));
      b.up('tri', q[0], q[3] * 0.62, q[1] + 0.06, q[2] * 0.39, q[3] * 0.385, 0.26, PAPER);
      b.box(q[0], 0, q[1] - 0.5, q[2] * 0.7, 0.1, 1, shade(o.col, 0.3)); void i;
    });
  });
  prop('paperHills', [24, 7, 4.5], 'paper nature backdrop giant', { cols: ['#7fc86a', '#5cb06a', '#3f9270'] }, function (b, o) {
    [[0, -1, 24, 7], [-5, 0.6, 14, 5], [6, 2.2, 12, 3.4]].forEach(function (q, i) {
      b.up('pk_half', q[0], 0, q[1], q[2], q[3], 0.24, o.cols[(2 - i) % o.cols.length] || '#5cb06a');
      b.box(q[0], 0, q[1] - 0.6, q[2] * 0.8, 0.1, 1.2, shade(o.cols[(2 - i) % o.cols.length] || '#5cb06a', 0.25));
    });
  });
  prop('paperCloud', [6, 8, 0.5], 'paper sky hang giant', { col: PAPER, drops: 1, len: 3 }, function (b, o) {
    b.rod([0, 0, 0], [0, -o.len, 0], 0.06, '#d8d2c4'); b.add('skycloud', 0, -o.len - 1.7, 0, 6, 4.2, 0.3, o.col);
    b.add('skycloud', 0.7, -o.len - 2, 0.22, 4, 2.8, 0.2, shade(o.col, -0.05));
    if (o.drops) [-1.6, 0, 1.6].forEach(function (x, i) {
      b.rod([x, -o.len - 3, 0], [x, -o.len - 3.7 - (i % 2) * 0.5, 0], 0.05, '#d8d2c4');
      b.add('teardrop', x, -o.len - 4 - (i % 2) * 0.5, 0, 0.6, 0.9, 0.16, '#7ac8f4');
    });
  });
  prop('paperStar', [3.4, 5.2, 0.6], 'paper sky hang giant party', { col: any('#ffd23f', '#ff9ec7', '#8ad4f4'), len: 2 }, function (b, o) {
    b.rod([0, 0, 0], [0, -o.len, 0], 0.06, '#d8d2c4'); b.add('star', 0, -o.len - 1.6, 0, 3.4, 3.24, 0.6, o.col);
  });
  prop('paperSun', [6.9, 7.5, 0.4], 'paper sky giant story', { col: '#ffcf3a', face: 1 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 0.3, 2.4, 0.3, C.PALEWOOD); b.push(0, 4, 0);
    each(12, function (i, a) {
      b.add('tri', sin(a) * 2.8, cos(a) * 2.8, 0, 1.3, 1.3, 0.12, i % 2 ? '#ff9f2e' : shade(o.col, 0.2), { r: [0, 0, -a] });
    });
    b.add('cyl', 0, 0, 0.1, 5, 0.2, 5, o.col, { r: [HALF, 0, 0] });
    if (o.face) b.add('box', 0, 0, 0.22, 3.8, 3.8, 0.04, o.col, { dec: 'pk_happy', a: -1 }); b.pop();
  });
  prop('paperBoat', [8, 5, 3.4], 'paper sea boat giant toy', { col: any(PAPER, '#ffe08a', '#a9d8f0', '#ffb7c8') }, function (b, o) {
    b.up('pk_paperboat', 0, 0, 0, 8, 5, 3.4, o.col);
  });
  prop('paperPlane', [5, 2, 8], 'paper sky giant toy air', { col: any(PAPER, '#a9d8f0', '#ffe08a', '#ffb7c8') }, function (b, o) {
    b.up('pk_dart', 0, 0, 0, 5, 2, 8, o.col);
  });
  prop('paperCrane', [9, 6.6, 9], 'paper sky giant bird air', { col: any('#ff8a7a', PAPER, '#8ad4c8', '#c8a0f0') }, function (b, o) {
    b.up('pk_crane', 0, 0, 0, 9, 6.6, 9, o.col);
  });
  prop('foldedHouse', [9, 7.6, 6.6], 'paper building home giant', { col: any('#ff9f8a', '#ffd76a', '#8ad4c8', '#c0a8f0'), lit: 0 }, function (b, o) {
    var c = o.col; b.box(0, 0, 0, 9, 0.12, 6.6, '#a8d88a'); b.box(0, 0.1, 2, 6, 4.4, 0.14, c); b.box(0, 0.1, -2, 6, 4.4, 0.14, shade(c, -0.1));
    [-1, 1].forEach(function (s) { b.box(s * 2.9, 0.1, 0, 0.14, 4.4, 3.9, shade(c, -0.16)); });
    [-1, 1].forEach(function (s) { b.rod([0, 6.92, 0], [0, 3.72, s * 2.7], 7, s > 0 ? '#f4f1e6' : '#ddd6c6', { t: 'box', d: 0.14 }); });
    [-1, 1].forEach(function (s) { b.push(s * 2.9, 4.46, 0, 0, HALF, 0); b.up('tri', 0, 0, 0, 3.9, 2.34, 0.14, shade(c, -0.16)); b.pop(); });
    b.box(0, 0.1, 2.08, 1.5, 2.6, 0.12, '#7a4c36');
    [-1.9, 1.9].forEach(function (x) {
      b.box(x, 1.8, 2.08, 1.3, 1.4, 0.12, o.lit ? C.WIN : PAPER, { glow: o.lit ? 1 : 0 }); b.box(x, 1.8, 2.14, 0.12, 1.4, 0.1, c);
      b.box(x, 2.44, 2.14, 1.3, 0.12, 0.1, c);
    });
    b.box(1.8, 5.2, 0.9, 0.9, 2.4, 0.14, '#c8503f'); b.box(1.8, 5.2, 0.4, 0.9, 2.4, 0.14, '#a83f34');
  });
  prop('popUpCastle', [18, 12.9, 9], 'paper castle building giant story', { col: '#c8b4ec', roof: '#ff8fae' }, function (b, o) {
    var c = o.col; b.box(0, 0, 0, 18, 0.14, 9, '#8fd07a');
    [[-2.6, 15, 8, 0], [0, 12, 6, 0.1], [2.4, 14, 3.4, 0.2]].forEach(function (q, k) {
      b.box(0, 0.1, q[0], q[1], q[2], 0.16, shade(c, q[3]));
      for (var i = 0; i < 6; i++) b.box(-q[1] / 2 + (i + 0.5) * q[1] / 6, q[2] + 0.1, q[0], q[1] / 11, 0.7, 0.16, shade(c, q[3])); void k;
    });
    [[-6.4, -2.4, 10], [6.4, -2.4, 10], [0, -2.9, 11.6], [-4, 0.2, 7.6], [4, 0.2, 7.6]].forEach(function (q, i) {
      b.box(q[0], 0.1, q[1] + 0.16, 2.6, q[2] - 2, 0.16, shade(c, i > 2 ? 0.16 : 0.06));
      b.up('tri', q[0], q[2] - 1.94, q[1] + 0.16, 3.4, 3.2, 0.16, o.roof);
      b.up('pk_portal', q[0], q[2] - 4.2, q[1] + 0.24, 0.8, 1.4, 0.14, '#6a5a8a');
    });
    b.up('pk_portal', 0, 0.1, 2.5, 3, 3, 0.16, '#6a5a8a');
  });
  prop('paperFlower', [3.3, 6.9, 1], 'paper plant giant', { col: any('#ff7fae', '#ffd23f', '#8a9cf0', '#ff9f5a') }, function (b, o) {
    b.up('cyl', 0, 0, 0, 0.24, 5.4, 0.24, '#8fca75'); b.push(0, 5.4, 0.1, 0.3, 0, 0);
    [0, 1].forEach(function (k) {
      b.add('flower', 0, 0, k * 0.16, 3.2 - k * 0.9, 3.1 - k * 0.9, 0.1, shade(o.col, k * 0.3), { r: [0, 0, k * 0.6] });
    });
    b.add('cyl', 0, 0, 0.26, 0.9, 0.16, 0.9, '#fff3b0', { r: [HALF, 0, 0] }); b.pop();
    [-1, 1].forEach(function (s) { b.add('leaf', s * 0.8, 2.2, 0, 0.9, 2.2, 0.08, '#8fca75', { r: [0, 0, -s * 0.9] }); });
  });
  prop('paperChain', [12.1, 2.8, 1.1], 'paper party hang', { cols: ['#ff8a7a', '#ffd76a', '#8ad4c8', '#a8b4f8', '#ff9ec7'], w: 12, sag: 1.6 },
      function (b, o) {
    var n = max(4, Math.round(o.w * 1.02));
    b.along([-o.w / 2, -0.06, 0], [o.w / 2, -0.06, 0], o.sag, n, function (g, i) {
      g.add('pk_band', 0, -0.52, 0, 1.12, 0.5, 1.12, o.cols[i % o.cols.length] || '#ff8a7a', { r: i % 2 ? [0, 0, 0] : [HALF, 0, 0] });
    });
    [-1, 1].forEach(function (s) { b.rod([s * o.w / 2, 0, 0], [s * (o.w / 2 - 0.4), -0.5, 0], 0.08, '#d8d2c4'); });
  });
  prop('paperLantern', [3.3, 5.4, 3.3], 'paper party light hang', { col: any('#ff5a4a', '#ffb02e', '#ff9ec7', '#8ad4f4', '#ffffff'), lit: 1,
      len: 1.2 }, function (b, o) {
    b.rod([0, 0, 0], [0, -o.len, 0], 0.07, C.INK); b.up('cyl', 0, -o.len - 0.3, 0, 1.4, 0.34, 1.4, C.INK);
    b.add('sph', 0, -o.len - 1.75, 0, 3.4, 3, 3.4, o.col, { glow: o.lit ? 0.85 : 0, dec: 'jl_paperlantern', dw: 1 });
    b.up('cyl', 0, -o.len - 3.4, 0, 1.4, 0.34, 1.4, C.INK); b.rod([0, -o.len - 3.3, 0], [0, -o.len - 4.2, 0], 0.3, C.GOLD);
    b.mark('light', 0, -o.len - 1.8, 0, { col: o.col });
  });
  prop('paperWindmill', [2.9, 6, 0.9], 'paper toy giant small garden', { cols: ['#ff5f8f', '#ffd23f', '#52b6ea', '#8fca45'] }, function (b, o) {
    b.up('cyl', 0, 0, 0, 0.24, 4.8, 0.24, PAPER);
    b.mover('sails', 0, 4.6, 0.3, { spin: 3, axis: 'z' }, function () {
      each(4, function (i, a) {
        b.push(0, 0, 0, 0, 0, a); b.add('wedge', 0.72, 0.52, 0.1, 0.14, 1.04, 1.44, o.cols[i % o.cols.length] || '#ff5f8f', { r: [0, HALF, 0] });
        b.add('wedge', 0.5, 0.36, 0.2, 0.14, 0.7, 1, shade(o.cols[i % o.cols.length] || '#ff5f8f', 0.35), { r: [0, HALF, 0] }); b.pop();
      });
      b.rod([0, 0, -0.36], [0, 0, 0.3], 0.2, '#fff3b0'); b.add('sph', 0, 0, 0.34, 0.44, 0.44, 0.34, '#fff3b0');
    });
  });
  prop('paperDolls', [12.9, 4.9, 0.3], 'paper giant toy', { cols: ['#ff8a7a', '#ffd76a', '#8ad4c8', '#a8b4f8'], n: 4 }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 4, 1, 9);
    for (var i = 0; i < n; i++) {
      var x = (i - (n - 1) / 2) * 3, c = o.cols[i % o.cols.length] || '#ff8a7a'; b.up('gingerman', x, 0, i % 2 * 0.05, 3.9, 4.9, 0.16, c);
      b.add('heart', x, 2.7, 0.1 + i % 2 * 0.05, 0.7, 0.68, 0.08, PAPER);
    }
  });
  prop('cardboardBox', [8.9, 5.7, 7.2], 'paper box home giant hide', { col: '#c99a66', open: 1, text: 'THIS WAY UP' }, function (b, o) {
    var c = o.col; b.box(0, 0, 0, 5.8, 0.2, 4.6, shade(c, -0.12));
    [-1, 1].forEach(function (s) {
      b.box(0, 0, s * 2.3, 6, 4.2, 0.16, c); b.box(s * 2.88, 0, 0, 0.16, 4.2, 4.5, shade(c, -0.06));
      if (o.open) {
        b.push(0, 4.2, s * 2.3, s * 0.7, 0, 0); b.box(0, 0, 0, 6, 1.9, 0.14, shade(c, 0.08)); b.pop(); b.push(s * 2.92, 4.2, 0, 0, 0, -s * 0.9);
        b.box(0, 0, 0, 0.14, 1.9, 4.4, shade(c, 0.04)); b.pop();
      }
    });
    if (!o.open) { b.box(0, 4.1, 0, 6, 0.16, 4.7, c); b.box(0, 4.24, 0, 6.12, 0.06, 0.9, '#e8d0a0'); }
    if (o.text) b.sign(o.text, 0, 1, 2.36, 3.6, 1.8, 0.1, c, '#6a4426');
  });
  prop('paperFish', [6, 4, 0.4], 'paper sea giant hang', { col: any('#ff9f5a', '#8ad4f4', '#ffd23f'), len: 1.4 }, function (b, o) {
    b.rod([0, 0, 0], [0, -o.len, 0], 0.06, '#d8d2c4'); b.add('pk_fish', 0, -o.len - 1.2, 0, 6, 2.8, 0.3, o.col);
    b.add('cyl', 1.8, -o.len - 1, 0.16, 0.6, 0.1, 0.6, PAPER, { r: [HALF, 0, 0] });
    b.add('cyl', 1.84, -o.len - 1, 0.2, 0.3, 0.1, 0.3, C.INK, { r: [HALF, 0, 0] });
    [0.8, 0, -0.8].forEach(function (x) { b.add('arch', x, -o.len - 1.2, 0.16, 0.9, 0.5, 0.1, shade(o.col, -0.2), { r: [0, 0, HALF] }); });
  });
  prop('partyHat', [2, 2.6, 2], 'paper party small', { col: any('#ff5f8f', '#52b6ea', '#8a5bd0', '#8fca45') }, function (b, o) {
    b.up('cone', 0, 0, 0, 2, 2.3, 2, o.col, { dec: 'party', dw: 1 }); b.up('sph', 0, 2, 0, 0.6, 0.6, 0.6, '#ffd23f');
  });

  // ================================================================ the film studio
  function tripod(b, h, spread, col) { each(3, function (i, a) { b.rod([0, h, 0], [sin(a) * spread, 0, cos(a) * spread], 0.26, col || C.IRON); }); }
  prop('filmCamera', [3.9, 8.8, 6.3], 'film', { col: '#3a4152', lit: 1 }, function (b, o) {
    tripod(b, 4.8, 2.1); b.up('cyl', 0, 4.5, 0, 1.4, 0.5, 1.4, C.STEEL, { m: 'metal' }); b.box(0, 5, 0, 1.7, 2.1, 3.4, o.col, { t: 'rbox' });
    [-0.86, 0.95].forEach(function (z, i) {
      b.add('cyl', 0, 7.7 - i * 0.1, z, 2, 1 - i * 0.08, 2, i ? '#4a5268' : o.col, { r: [0, 0, HALF] });
      b.add('cyl', 0, 7.7 - i * 0.1, z, 0.9, 1.1, 0.9, C.STEEL, { r: [0, 0, HALF], m: 'metal' });
    });
    b.add('cyl', 0, 6.1, 2.1, 1.2, 1.2, 1.2, C.INK, { r: [HALF, 0, 0] }); b.add('pk_taper', 0, 6.1, 3, 1.9, 0.9, 1.9, C.INK, { r: [-HALF, 0, 0] });
    b.add('cyl', 0, 6.1, 2.72, 1, 0.1, 1, '#7ac8f0', { r: [HALF, 0, 0], glow: 0.4 });
    b.add('cyl', 1, 6.5, -1.4, 0.6, 1.4, 0.6, C.INK, { r: [HALF, 0, 0] });
    b.add('sph', 0.5, 7.2, 1.72, 0.34, 0.34, 0.2, '#ff4438', { glow: o.lit ? 1 : 0 }); b.rod([0.4, 5.1, -1.4], [1.1, 4.4, -2.8], 0.2, C.STEEL);
  });
  prop('clapperboard', [7.1, 8.2, 1.2], 'film giant sign', { text: 'SCENE 1 TAKE 7', open: 0.35 }, function (b, o) {
    b.push(0, 0, 0, -0.08, 0, 0); b.box(0, 0, 0, 6.8, 4.4, 0.4, C.INK); b.sign(o.text, 0, 0.3, 0.1, 6.2, 3.5, 0.36, '#2f3444', '#ffffff');
    b.box(0, 4.4, 0, 6.8, 0.8, 0.5, C.INK, { dec: 'candy' }); b.push(-3.2, 5.2, 0, 0, 0, +o.open || 0);
    b.box(3.2, 0, 0, 6.8, 0.8, 0.5, C.INK, { dec: 'candy' }); b.pop();
    b.add('cyl', -3.2, 5.1, 0, 0.6, 0.7, 0.6, C.STEEL, { r: [HALF, 0, 0], m: 'metal' }); b.pop();
  });
  prop('spotlight', [4.2, 10.8, 4.8], 'film theatre light music', { col: '#3a4152', lit: 1, beam: 0 }, function (b, o) {
    tripod(b, 2.6, 2, C.IRON); b.up('cyl', 0, 2.2, 0, 0.34, 5.6, 0.34, C.STEEL); b.box(0, 7.5, 0, 3.4, 0.24, 0.5, C.IRON);
    [-1.65, 1.65].forEach(function (x) { b.box(x, 7.5, 0, 0.24, 2, 0.5, C.IRON); }); b.push(0, 9, 0, 0.32, 0, 0);
    b.add('cyl', 0, 0, 0, 2.7, 2.8, 2.7, o.col, { r: [HALF, 0, 0] });
    b.add('cyl', 0, 0, 1.36, 2.3, 0.2, 2.3, o.lit ? '#fff3c0' : '#c3cad4', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0 });
    each(4, function (i, a) { b.push(0, 0, 1.3, 0, 0, a); b.add('box', 0, 1.7, 0.6, 2.1, 0.1, 1.5, C.INK, { r: [-0.5, 0, 0] }); b.pop(); });
    if (o.beam) b.add('pk_taper', 0, 0, 7.4, 6.6, 12, 6.6, '#fff6c8', { r: [-HALF, 0, 0], a: 0.22, glow: 1 });
    b.mark('light', 0, 0, 1.6, { col: '#fff3c0' }); b.pop();
  });
  prop('directorsChair', [3.8, 6.3, 3], 'film furniture', { col: '#2a2f42', text: 'DIRECTOR', wood: C.PALEWOOD }, function (b, o) {
    [-1, 1].forEach(function (z) {
      b.rod([-1.6, 0, z * 1.2], [1.6, 2.9, z * 1.2], 0.26, o.wood, { t: 'box' });
      b.rod([1.6, 0, z * 1.3], [-1.6, 2.9, z * 1.3], 0.26, o.wood, { t: 'box' });
    });
    b.box(0, 2.8, 0, 3.2, 0.24, 2.5, o.col);
    [-1.7, 1.7].forEach(function (x) {
      b.box(x, 2.7, 0, 0.3, 0.3, 3, o.wood); b.box(x, 2.9, -1.3, 0.3, 3.3, 0.3, o.wood); b.box(x, 2.9, 1.2, 0.3, 1.3, 0.3, o.wood);
      b.box(x, 4.1, 0, 0.44, 0.24, 3, o.wood); b.box(x, 0, 0, 0.24, 0.24, 3, o.wood);
    });
    b.box(0, 4.7, -1.3, 3.3, 1.5, 0.2, o.col); b.sign(o.text, 0, 4.9, -1.18, 3, 1.1, 0.1, o.col, '#ffffff'); b.mark('seat', 0, 3.04, 0);
  });
  prop('lightRig', [17.8, 12.3, 3.4], 'film theatre light party music',
      { col: '#8f98a6', cols: ['#ff5a6a', '#ffd84a', '#5ae08a', '#5ab8ff', '#c87aff'], n: 5, lit: 1 }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 5, 1, 8);
    [-7.4, 7.4].forEach(function (x) { b.box(x, 0, 0, 3, 0.4, 3.4, C.IRON); b.box(x, 0.3, 0, 0.7, 12, 0.7, o.col); });
    [[11, 0.5], [12.2, 0.5], [11, -0.5], [12.2, -0.5]].forEach(function (q) {
      b.add('cyl', 0, q[0], q[1], 0.26, 15.6, 0.26, o.col, { r: [0, 0, HALF] });
    });
    each(8, function (i) {
      b.rod([-7.2 + i * 1.84, 11, 0.5], [-6.3 + i * 1.84, 12.2, 0.5], 0.18, o.col);
      b.rod([-6.3 + i * 1.84, 12.2, 0.5], [-5.36 + i * 1.84, 11, 0.5], 0.18, o.col);
    });
    for (var i = 0; i < n; i++) {
      var c = o.cols[i % o.cols.length] || '#ffd84a', x = (i - (n - 1) / 2) * 12.4 / Math.max(1, n - 1 || 1); b.push(x, 10.6, 0.2, 0.7, 0, 0);
      b.box(0, -0.2, 0, 0.3, 0.8, 0.3, C.IRON); b.add('cyl', 0, -0.9, 0.2, 1.3, 1.8, 1.3, C.INK, { r: [HALF, 0, 0] });
      b.add('cyl', 0, -0.9, 1.08, 1.1, 0.16, 1.1, c, { r: [HALF, 0, 0], glow: o.lit ? 1 : 0 }); b.mark('light', 0, -0.9, 1.3, { col: c }); b.pop();
    }
  });
  prop('greenScreen', [15.8, 11.7, 8.8], 'film', { col: '#4ae05a' }, function (b, o) {
    [-7.6, 7.6].forEach(function (x) { b.up('cyl', x, 0, -3.4, 0.36, 11.6, 0.36, C.IRON); b.box(x, 0, -3.4, 0.4, 0.3, 2.4, C.IRON); });
    b.add('cyl', 0, 11.4, -3.4, 0.5, 15.8, 0.5, C.STEEL, { r: [0, 0, HALF] }); b.box(0, 1.4, -3.4, 14.6, 10, 0.16, o.col);
    b.rod([0, 1.6, -3.4], [0, 0.4, -2.6], 14.5, shade(o.col, -0.08), { t: 'box', d: 0.16 }); b.box(0, 0.06, 0.7, 14.6, 0.16, 7, o.col);
    [-7, 7].forEach(function (x) { b.add('box', x, 11.2, -3.2, 0.4, 0.7, 0.5, '#ff8a2a'); });
  });
  /* the front of a house with nothing behind it but two props */
  prop('fakeFlat', [12.4, 12.8, 4.8], 'film theatre building', { col: '#ffcf8a', roof: '#c8503f' }, function (b, o) {
    b.push(0, 0, 0.9); b.box(0, 0, 1, 11, 8.4, 0.3, o.col); b.up('tri', 0, 8.3, 1, 12.4, 4.4, 0.36, o.roof);
    b.box(0, 0, 1.2, 2.6, 5.4, 0.2, '#3f7fb0'); b.add('sph', 0.9, 2.6, 1.36, 0.3, 0.3, 0.2, C.GOLD);
    [-3.6, 3.6].forEach(function (x) {
      K.window(b, x, 2.6, 1.14, 2.4, 2.7, {}); b.rod([x, 6.8, 0.8], [x, 0, -3], 0.36, C.PALEWOOD, { t: 'box' });
      b.box(x, 0, -1, 0.36, 0.36, 4, C.PALEWOOD); b.up('pk_plump', x, 0.3, -2.8, 1.2, 0.7, 1, '#b99a6a'); b.box(x, 0, 0.7, 0.4, 7.6, 0.4, C.PALEWOOD);
    });
    b.box(0, 7, 0.7, 10, 0.4, 0.44, C.PALEWOOD); b.pop();
  });
  prop('crashMat', [9.1, 2.1, 6.9], 'film sport bounce', { col: '#3f8fe0', col2: '#ffd23f' }, function (b, o) {
    b.box(0, 0, 0, 9, 2, 6.6, o.col, { t: 'rbox' }); b.box(0, 0.8, 0, 9.1, 0.4, 6.7, o.col2, { t: 'rbox' });
    [-1, 1].forEach(function (s) {
      b.add('box', 0, 2, 0, 5, 0.12, 0.8, o.col2, { r: [0, s * PI / 4, 0] });
      [-2.6, 2.6].forEach(function (x) { b.box(x, 1, s * 3.3, 1.3, 0.3, 0.26, C.INK); });
    });
    b.mark('top', 0, 2.06, 0);
  });
  prop('megaphone', [3.5, 4.1, 5.3], 'film sport school', { col: '#ffffff', col2: '#e8433a' }, function (b, o) {
    b.push(0, 2.06, 0, -0.12, 0, 0); b.add('pk_taper', 0, 0, 0.6, 3.2, 3.6, 3.2, o.col, { r: [-HALF, 0, 0] });
    b.add('cyl', 0, 0, 2.4, 3.5, 0.4, 3.5, o.col2, { r: [HALF, 0, 0] }); b.add('cyl', 0, 0, 2.54, 2.8, 0.2, 2.8, C.INK, { r: [HALF, 0, 0] });
    b.add('cyl', 0, 0, -1.7, 1.5, 1.4, 1.5, o.col2, { r: [HALF, 0, 0] }); b.box(0, -1.9, -1.1, 0.5, 1.4, 0.7, C.INK); b.pop();
  });
  prop('filmReel', [7, 7, 1.7], 'film giant', { col: '#a5b0be' }, function (b, o) {
    b.push(0, 3.5, 0); [-0.6, 0.6].forEach(function (z) { b.add('cyl', 0, 0, z, 7, 0.24, 7, o.col, { r: [HALF, 0, 0], m: 'metal' }); });
    b.add('cyl', 0, 0, 0, 5.8, 1.1, 5.8, C.INK, { r: [HALF, 0, 0] });
    each(5, function (i, a) { b.add('cyl', sin(a) * 2, cos(a) * 2, 0, 1.7, 1.5, 1.7, '#33384a', { r: [HALF, 0, 0] }); });
    b.add('cyl', 0, 0, 0, 1.2, 1.7, 1.2, shade(o.col, -0.25), { r: [HALF, 0, 0] }); b.pop();
  });
  prop('filmStrip', [16, 4, 0.7], 'film giant flat', { cols: ['#52b6ea', '#ffb02e', '#ff7fae', '#8fca45'], n: 4 }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 4, 1, 10), w = 4;
    for (var i = 0; i < n; i++) {
      var x = (i - (n - 1) / 2) * w, t = i % 2 ? 0.14 : -0.14; b.push(x, 0, 0, 0, t, 0); b.box(0, 0, 0, w + 0.06, 4, 0.16, C.INK);
      b.box(0, 0.8, 0, 3.4, 2.4, 0.24, o.cols[i % o.cols.length] || '#52b6ea');
      each(4, function (j) { [0.2, 3.4].forEach(function (y) { b.box(-1.5 + j, y, 0, 0.5, 0.4, 0.24, '#f4f1e6'); }); });
      b.add('sph', -0.6 + i * 0.4, 1.7, 0, 0.8, 0.8, 0.36, '#ffffff'); b.pop();
    }
  });
  prop('boomMic', [3.3, 9.8, 8.8], 'film sound lopsided', { col: '#6a7486' }, function (b, o) {
    tripod(b, 2.4, 1.8); b.up('cyl', 0, 2, 0, 0.3, 6, 0.3, C.STEEL); b.rod([0, 7.4, -2.4], [0, 9.6, 4.6], 0.24, C.INK);
    b.rod([0, 9.5, 4.4], [0, 8.6, 4.8], 0.12, C.INK); b.add('pk_pill', 0, 8.2, 4.9, 1.2, 3, 1.2, o.col, { r: [HALF, 0, 0], dec: 'fur', dw: 1 });
  });
  prop('projector', [3.4, 7.5, 4.9], 'film old light', { col: '#5a6a8a', lit: 1 }, function (b, o) {
    b.legs(3, 4, 3, 0.3, C.IRON); b.box(0, 2.9, 0, 3.4, 0.3, 4.4, C.WOOD); b.box(0, 3.2, 0, 1.9, 2, 3, o.col, { t: 'rbox' });
    b.add('cyl', 0, 4.3, 1.9, 1, 1.2, 1, C.INK, { r: [HALF, 0, 0] });
    b.add('cyl', 0, 4.3, 2.5, 0.8, 0.12, 0.8, '#fff6c8', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0 });
    b.mover('reel', 0, 6.4, 1.1, { spin: 2, axis: 'x' }, function () {
      b.add('cyl', 0, 0, 0, 2.2, 0.4, 2.2, C.STEEL, { r: [0, 0, HALF], m: 'metal' });
      b.add('cyl', 0, 0, 0, 1.4, 0.5, 1.4, C.INK, { r: [0, 0, HALF] });
    });
    b.mover('reel', 0, 6.2, -1.3, { spin: 2, axis: 'x' }, function () {
      b.add('cyl', 0, 0, 0, 2.2, 0.4, 2.2, C.STEEL, { r: [0, 0, HALF], m: 'metal' }); b.add('cyl', 0, 0, 0, 1, 0.5, 1, C.INK, { r: [0, 0, HALF] });
    });
    b.rod([0, 5, 0.7], [0, 6.4, 1.1], 0.3, C.IRON); b.rod([0, 5, -0.8], [0, 6.2, -1.3], 0.3, C.IRON);
    b.mark('light', 0, 4.3, 2.7, { col: '#fff6c8' });
  });
  prop('cinemaScreen', [23, 15.4, 3], 'film landmark big', { lit: 1, text: 'THE END' }, function (b, o) {
    b.box(0, 2, 0, 21, 12, 0.5, C.INK);
    b.sign(o.text, 0, 2.6, 0.1, 19.8, 10.8, 0.5, o.lit ? '#fdf6e0' : '#d8d8d4', '#3a3440', { glow: o.lit ? 0.9 : 0 });
    [-1, 1].forEach(function (s) { b.up('pk_drape', s * 9.6, 0.4, 0.9, 3.8, 14.4, 1.5, '#c8323f'); }); b.box(0, 14.2, 0.9, 22, 1.2, 1.2, '#c8323f');
    b.box(0, 0, 0, 22, 2, 2.6, '#4a3a4a');
  });
  prop('makeupMirror', [6, 8.7, 2.8], 'film theatre furniture light', { col: '#ff9ec7', lit: 1 }, function (b, o) {
    b.legs(5.6, 2.4, 3, 0.4, '#ffffff'); b.box(0, 2.9, 0, 6, 0.4, 2.8, '#ffffff'); b.box(0, 3.3, -1, 5, 5.4, 0.4, o.col, { t: 'rbox' });
    b.box(0, 3.9, -0.86, 3.6, 4.2, 0.3, '#cfeefa', { m: 'metal' });
    each(4, function (i) {
      [-2.15, 2.15].forEach(function (x) { b.add('sph', x, 4.1 + i * 1.2, -0.7, 0.56, 0.56, 0.4, '#fff6c8', { glow: o.lit ? 1 : 0 }); });
    });
    [-1, 0, 1].forEach(function (x) { b.add('sph', x * 1.1, 8.4, -0.7, 0.56, 0.56, 0.4, '#fff6c8', { glow: o.lit ? 1 : 0 }); });
    b.up('cyl', -1.8, 3.3, 0.6, 0.4, 0.9, 0.4, '#e8433a'); b.up('cyl', 1.6, 3.3, 0.5, 1, 0.3, 1, '#ffd76a');
    b.up('sph', 1.6, 3.5, 0.5, 0.7, 0.5, 0.7, '#fff3f6'); b.mark('light', 0, 6, 0.4, { col: '#fff6c8' });
  });
  prop('starTile', [5, 0.3, 5], 'film street flat', { col: '#4a4f66', star: '#ff8a9a', text: 'YOU' }, function (b, o) {
    b.box(0, 0, 0, 5, 0.14, 5, o.col); b.push(0, 0.16, 0, -HALF, 0, 0); b.add('star', 0, 0, 0, 4.4, 4.2, 0.16, C.GOLD);
    b.add('star', 0, 0, 0.05, 4, 3.8, 0.16, o.star); b.add('box', 0, 0, 0.1, 1.6, 0.8, 0.12, o.star, { dec: K.sign(o.text, o.star, '#5a2a3a', 2) });
    b.pop();
  });
  prop('redCarpet', [6.7, 3.7, 18], 'film party', { len: 18, col: '#d8323f' }, function (b, o) {
    var n = max(1, Math.round(o.len / 6)), i; b.box(0, 0, 0, 5, 0.12, o.len, o.col);
    [-2.36, 2.36].forEach(function (x) {
      b.box(x, 0.04, 0, 0.2, 0.12, o.len - 0.08, C.GOLD);
      for (i = 0; i <= n; i++) {
        var z = -o.len / 2 + 0.6 + i * (o.len - 1.2) / n; b.up('cyl', x * 1.2, 0, z, 1, 0.24, 1, C.GOLD, { m: 'metal' });
        b.up('cyl', x * 1.2, 0.2, z, 0.24, 3.1, 0.24, C.GOLD, { m: 'metal' }); b.up('sph', x * 1.2, 3.2, z, 0.54, 0.54, 0.54, C.GOLD, { m: 'metal' });
        if (i < n) b.rope([x * 1.2, 3, z], [x * 1.2, 3, z + (o.len - 1.2) / n], 0.3, o.col, { sag: 0.7, n: 5 });
      }
    });
  });
  prop('ropeBarrier', [6, 3.8, 1], 'museum film dig', { col: '#c8323f', w: 6 }, function (b, o) {
    var h = o.w / 2 - 0.5;
    [-h, h].forEach(function (x) {
      b.up('cyl', x, 0, 0, 1, 0.24, 1, C.GOLD, { m: 'metal' }); b.up('cyl', x, 0.2, 0, 0.24, 3.1, 0.24, C.GOLD, { m: 'metal' });
      b.up('sph', x, 3.2, 0, 0.6, 0.6, 0.6, C.GOLD, { m: 'metal' });
    });
    b.rope([-h, 3, 0], [h, 3, 0], 0.32, o.col, { sag: 0.7, n: 6 });
  });
  prop('trailer', [14.2, 8.2, 8.4], 'film vehicle camp', { col: '#e4eaf0', col2: '#52b6ea', lit: 0 }, function (b, o) {
    b.box(0, 1.2, 0, 13, 6.6, 6, o.col, { t: 'pk_plump', m: 'metal' }); b.box(0, 2.6, 0, 13.1, 0.7, 6.1, o.col2, { t: 'pk_plump' });
    [-1, 1].forEach(function (s) { b.push(0, 0, 0, 0, HALF, 0); b.wheel(s * 2.8, 1.1, -1.4, 2.2, 0.6); b.pop(); });
    b.box(2, 1.4, 3, 2.4, 5, 0.24, shade(o.col, -0.1)); b.add('star', 2, 5, 3.18, 1.5, 1.43, 0.16, C.GOLD);
    K.window(b, -2.8, 3.8, 2.96, 3.4, 2, { lit: o.lit }); K.window(b, 5, 4, 2.9, 1.6, 1.6, { lit: o.lit }); b.box(2, 0, 3.8, 2.4, 0.6, 1.4, C.STEEL);
    b.push(0, 0, 0, 0, PI, 0); [-3.4, 2.6].forEach(function (x) { K.window(b, x, 3.8, 2.96, 3, 2, { lit: o.lit, bars: 0, sill: 0 }); }); b.pop();
    b.add('box', -2.8, 6.2, 4, 4.4, 0.2, 2.4, '#e8433a', { r: [0.35, 0, 0], dec: 'xm_parachute', dw: 1 });
    b.rod([6.4, 1.4, 0], [7.6, 1, 0], 0.4, C.IRON); b.up('cyl', 7.4, 0, 0, 0.4, 1.2, 0.4, C.IRON); b.box(0, 7.6, 0, 2.4, 0.6, 1.8, C.STEEL);
  });
  prop('windMachine', [6.6, 8.1, 3.6], 'film industry', { col: '#ffb81f' }, function (b, o) {
    b.box(0, 0, 0, 5, 0.6, 3.6, C.IRON); [-2.4, 2.4].forEach(function (x) { b.box(x, 0.5, 0, 0.5, 4.4, 0.6, C.IRON); }); b.push(0, 4.8, 0);
    b.add('pk_band', 0, 0, 0, 6.6, 1.6, 6.6, o.col, { r: [HALF, 0, 0] });
    b.mover('fan', 0, 0, 0, { spin: 9, axis: 'z' }, function () {
      each(3, function (i) { b.add('prop', 0, 0, 0, 5.8, 1.7, 0.3, '#dfe6ee', { r: [0, 0, i * PI / 3] }); });
      b.add('cyl', 0, 0, 0, 1.2, 0.9, 1.2, C.INK, { r: [HALF, 0, 0] });
    });
    [4.4, 2.6].forEach(function (d) { b.add('pk_band', 0, 0, 0.8, d, 0.14, d, C.STEEL, { r: [HALF, 0, 0] }); });
    [0, 1, 2, 3].forEach(function (i) { b.add('box', 0, 0, 0.8, 0.12, 6.2, 0.12, C.STEEL, { r: [0, 0, i * PI / 4] }); }); b.pop();
  });

  // ======================================================================= a party
  prop('discoBall', [3.5, 6.6, 3.5], 'party light hang music', { col: '#dfe8f8', len: 2.8, lit: 1 }, function (b, o) {
    b.rod([0, 0, 0], [0, -o.len, 0], 0.1, C.STEEL); b.up('cyl', 0, -o.len - 0.34, 0, 0.9, 0.4, 0.9, C.STEEL, { m: 'metal' });
    b.mover('ball', 0, -o.len - 2, 0, { spin: 0.8 }, function () {
      b.add('sph', 0, 0, 0, 3.6, 3.6, 3.6, o.col, { dec: 'mirror', dw: 1, m: 'metal', glow: o.lit ? 0.35 : 0 });
    });
    b.mark('light', 0, -o.len - 2, 0, { col: '#ffffff', spin: 0.8 });
  });
  prop('speakerStack', [5, 11.4, 4.1], 'party music', { col: '#33384a', cone: '#ff5a8a', n: 2 }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 2, 1, 4), y = 0;
    for (var i = 0; i < n; i++) {
      var h = i === n - 1 ? 4.4 : 7, w = 5 - i * 0.4; b.box(0, y, 0, w, h, 3.8 - i * 0.2, o.col, { t: 'rbox' });
      (h > 5 ? [[4.8, 1.6], [1.9, 3]] : [[2.2, 3]]).forEach(function (q) {
        b.add('cyl', 0, y + q[0], 1.78 - i * 0.1, q[1] + 0.5, 0.36, q[1] + 0.5, C.STEEL, { r: [HALF, 0, 0] });
        b.add('cyl', 0, y + q[0], 1.86 - i * 0.1, q[1], 0.36, q[1], shade(o.col, -0.4), { r: [HALF, 0, 0] });
        b.add('sph', 0, y + q[0], 2 - i * 0.1, q[1] * 0.5, q[1] * 0.5, 0.5, o.cone);
      });
      y += h;
    }
  });
  prop('djBooth', [11.6, 5.3, 4.6], 'party music light', { col: '#5a3fd0', col2: '#ff5fb0', text: 'DJ', lit: 1 }, function (b, o) {
    b.box(0, 0, 0, 11, 4, 4, o.col); b.box(0, 0, 0.1, 11.2, 0.4, 4.3, o.col2, { glow: o.lit ? 0.7 : 0 }); b.box(0, 3.9, 0.1, 11.6, 0.4, 4.6, C.INK);
    b.sign(o.text, 0, 0.8, 2, 5, 2.6, 0.3, '#2a1f5a', '#7af0ff', { glow: o.lit ? 0.9 : 0 });
    [-1, 1].forEach(function (s) {
      b.box(s * 4.2, 0.9, 2, 1.8, 2.4, 0.2, o.col2, { glow: o.lit ? 0.7 : 0 }); b.box(s * 3, 4.3, 0, 3.6, 0.5, 3.2, '#4a4f66');
      b.up('cyl', s * 3, 4.78, 0, 2.9, 0.2, 2.9, C.INK);
      b.mover('record', s * 3, 4.98, 0, { spin: 3 }, function () {
        b.up('cyl', 0, -0.05, 0, 2.5, 0.1, 2.5, '#2a2d38'); b.up('cyl', 0, 0.01, 0, 1, 0.1, 1, s > 0 ? '#ffd23f' : o.col2);
        b.box(0.28, 0.06, 0, 0.3, 0.08, 0.16, '#ffffff');
      });
      b.up('cyl', s * 3 + 1.5, 4.78, -1.2, 0.4, 0.5, 0.4, C.STEEL); b.rod([s * 3 + 1.5, 5.2, -1.2], [s * 3 + 0.7, 5.2, 0.3], 0.16, C.STEEL);
    });
    b.box(0, 4.3, 0.1, 2, 0.7, 2.8, '#33384a');
    each(6, function (i) {
      b.box(-0.6 + (i % 3) * 0.6, 4.96, -0.5 + (i >> 1) * 0.5, 0.36, 0.16, 0.36, ['#ff5a6a', '#ffd84a', '#5ae08a'][i % 3], { glow: 0.9 });
    });
    b.mark('seat', 0, 0, -3.4);
  });
  prop('pinata', [6.2, 7.4, 1.9], 'party hang', { cols: ['#ff5f8f', '#ffd23f', '#42c0b0', '#8a5bd0', '#ff9f2e'], len: 3 }, function (b, o) {
    var c = o.cols, n = c.length || 1; function q(i) { return c[i % n] || '#ff5f8f'; } b.rod([0, 0, 0], [0, -o.len, 0], 0.12, '#e0c48a');
    b.mover('pinata', 0, -o.len, 0, { swing: 0.16, rate: 0.4, axis: 'z' }, function () {
      b.push(0, -2.38, 0); [0, 1, 2, 3].forEach(function (i) { b.box(0, i * 0.62 - 0.1, 0, 4, 0.62, 1.9, q(i)); });
      [[-1.5, 0.5], [-1.5, -0.5], [1.5, 0.5], [1.5, -0.5]].forEach(function (p, i) {
        b.box(p[0], -1.2, p[1], 0.8, 1.2, 0.8, q(i + 1)); b.box(p[0], -2, p[1], 0.9, 0.9, 0.9, q(i + 3));
      });
      b.box(1.9, 2, 0, 1.1, 1.3, 1.3, q(4)); b.box(2.3, 3.1, 0, 2.2, 1.4, 1.5, q(0)); b.box(3.3, 3, 0, 0.9, 1, 1.3, q(1));
      [-0.5, 0.5].forEach(function (z) { b.box(1.7, 4.3, z, 0.4, 0.84, 0.4, q(2)); });
      [-0.78, 0.78].forEach(function (z) { b.add('sph', 2.5, 4, z, 0.36, 0.4, 0.16, C.INK); }); b.box(-2.2, 1.4, 0, 0.5, 1.6, 0.6, q(2)); b.pop();
    });
  });
  function balloon(b, x, y, z, k, col) {
    b.push(x, y, z, 0, 0, 0, k); b.up('balloon', 0, 0, 0, 2.2, 2.7, 2.2, col); b.add('sph', 0.5, 1.9, 0.75, 0.5, 0.6, 0.2, '#ffffff', { a: 0.6 });
    b.pop();
  }
  prop('balloons', [5.2, 9.7, 4.8], 'party small light', { cols: ['#ff5a6a', '#ffd23f', '#52b6ea', '#8fca45', '#b07af0'], n: 6 }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 6, 1, 12); b.up('pk_taper', 0, 0, 0, 1.2, 0.9, 1.2, '#ff9f2e');
    for (var i = 0; i < n; i++) {
      var a = i * 2.4, d = i ? 1.1 + (i % 3) * 0.45 : 0, x = sin(a) * d, z = cos(a) * d * 0.8, y = 7 - d * 0.9 - (i % 2) * 0.4;
      b.rod([0, 0.8, 0], [x, y, z], 0.05, '#e8ecf2'); balloon(b, x, y - 0.04, z, 1, o.cols[i % o.cols.length] || '#ff5a6a');
    }
  });
  prop('balloon1', [2.2, 6.7, 2.2], 'party small', { col: any('#ff5a6a', '#ffd23f', '#52b6ea', '#8fca45', '#b07af0', '#ff9f2e') }, function (b, o) {
    b.up('cyl', 0, 0, 0, 0.7, 0.3, 0.7, C.INK); b.rod([0, 0.2, 0], [0, 4.1, 0], 0.06, '#e8ecf2'); balloon(b, 0, 4, 0, 1, o.col);
  });
  prop('balloonArch', [17.3, 12.2, 3.4], 'party gate landmark', { cols: ['#ff5a6a', '#ffd23f', '#52b6ea', '#ff9ec7', '#8fca45'] }, function (b, o) {
    var n = 19;
    for (var i = 0; i < n; i++) {
      var a = i / (n - 1) * PI, x = -cos(a) * 7.4, y = 1.3 + sin(a) * 9.6;
      b.add('sph', x, y, (i % 2 ? 0.5 : -0.5), 2.5, 2.6, 2.5, o.cols[i % o.cols.length] || '#ff5a6a');
      if (i % 3 === 1) b.add('sph', x * 1.08, y * 1.04, i % 2 ? -0.7 : 0.8, 1.4, 1.4, 1.4, o.cols[(i + 2) % o.cols.length] || '#ffd23f');
    }
  });
  prop('gift', [3.7, 4.2, 3.7], 'party small box', { col: any('#ff5a6a', '#52b6ea', '#8a5bd0', '#8fca45', '#ff9f2e'), ribbon: '#ffe27a' },
      function (b, o) {
    b.box(0, 0, 0, 3.2, 2.6, 3.2, o.col, { dec: 'pk_dots', dw: 1 }); b.box(0, 2.5, 0, 3.5, 0.7, 3.5, shade(o.col, 0.12));
    b.box(0, 0.05, 0, 0.7, 2.56, 3.38, o.ribbon); b.box(0, 0.05, 0, 3.38, 2.56, 0.7, o.ribbon); b.box(0, 2.42, 0, 0.72, 0.86, 3.66, o.ribbon);
    b.box(0, 2.42, 0, 3.66, 0.86, 0.72, o.ribbon);
    [0, PI].forEach(function (t) {
      b.push(0, 3.5, 0, 0, t, 0); b.add('bowloop', 0.8, 0.2, 0, 1.6, 0.8, 0.8, o.ribbon, { r: [0, 0, 0.4] }); b.pop();
    });
    b.add('sph', 0, 3.4, 0, 0.6, 0.6, 0.6, o.ribbon);
  });
  prop('giftPile', [8.8, 6.9, 7.3], 'party box', {}, function (b, o, r) {
    b.put('gift', -2.2, 0, -0.4, { col: '#ff5a6a', k: 1.1 }); b.put('gift', 1.9, 0, -0.8, { col: '#52b6ea', yaw: 0.3, k: 1.25 });
    b.put('gift', 0.4, 0, 2.1, { col: '#8a5bd0', yaw: -0.2, k: 0.8 }); b.put('gift', -1.8, 3.52, -0.6, { col: '#8fca45', yaw: 0.4, k: 0.8 }); void r;
  });
  prop('punchTable', [9.8, 5.9, 4.6], 'party food furniture', { col: '#ff9ec7' }, function (b, o) {
    b.box(0, 0, 0, 9.4, 3, 4.2, o.col); b.box(0, 2.9, 0, 9.8, 0.3, 4.6, '#ffffff');
    each(8, function (i) { b.add('cyl', -4.2 + i * 1.2, 2.6, 2.2, 1.1, 0.2, 1.1, '#ffffff', { r: [HALF, 0, 0] }); });
    b.up('bowl', 0, 3.2, 0, 3.4, 1.8, 3.4, '#cfeefa', { m: 'glass', a: 0.6 }); b.up('cyl', 0, 4.1, 0, 2.9, 0.3, 2.9, '#ff5a6a');
    [[0.4, 0.3], [-0.5, -0.2], [0, 0.7]].forEach(function (q, i) {
      b.add('cyl', q[0], 4.42 + i * 0.04, q[1], 0.8, 0.1, 0.8, i ? '#ffb02e' : '#8fca45');
    });
    b.rod([0.7, 4.4, -0.4], [1.9, 5.8, -0.8], 0.16, C.STEEL);
    each(3, function (i) { b.up('pk_cup', -3.6 + i * 0.9, 3.2, 0.9 - (i % 2) * 1.2, 0.8, 0.9, 0.8, ['#52b6ea', '#ffd23f', '#8fca45'][i]); });
    b.up('cyl', 3.2, 3.2, 0.4, 2, 0.16, 2, '#ffffff');
    each(5, function (i, a) { b.up('pk_soft', 3.2 + sin(a) * 0.55, 3.34, 0.4 + cos(a) * 0.55, 0.6, 0.5, 0.6, i % 2 ? '#a86a44' : '#fff0c8'); });
    b.mark('top', 0, 3.2, 0);
  });
  prop('limboBar', [11, 7.5, 2.2], 'party play', { cols: ['#ff5a6a', '#ffd23f'], h: 4.6 }, function (b, o) {
    [-4.4, 4.4].forEach(function (x) {
      b.up('cyl', x, 0, 0, 2.2, 0.4, 2.2, C.INK); b.up('cyl', x, 0.3, 0, 0.4, 7.2, 0.4, C.STEEL);
      each(5, function (i) { b.box(x, 2 + i * 1, 0.3, 0.3, 0.14, 0.7, C.INK); }); b.box(x, o.h - 0.34, 0.3, 0.36, 0.14, 0.86, C.INK);
    });
    each(8, function (i) {
      b.add('cyl', -4.4 + i * 1.257, o.h, 0.5, 0.44, 1.26, 0.44, o.cols[i % o.cols.length] || '#ff5a6a', { r: [0, 0, HALF] });
    });
  });
  prop('photoBooth', [6.3, 9.8, 6.9], 'party fair film', { col: '#2fb0a8', text: 'PHOTOS', lit: 1 }, function (b, o) {
    b.box(0, 0, -2, 5.6, 8.6, 2.6, o.col); b.box(0, 0, 2, 5.6, 8.6, 1, o.col); b.box(0, 8.4, 0, 6, 1.4, 6.8, shade(o.col, -0.15));
    b.sign(o.text, 0, 8.5, 3.2, 5.2, 1.2, 0.5, '#fff6e2', '#c8202c', { glow: o.lit ? 0.6 : 0 });
    [-1, 1].forEach(function (s) {
      b.push(s * 2.7, 0, 0.4, 0, s * HALF, 0); b.up('pk_drape', 0, 1.6, 0, 2.6, 6.8, 0.9, '#e8433a');
      b.sign(o.text, 0, 8.5, 0.2, 5.4, 1.2, 0.3, '#fff6e2', '#c8202c', { glow: o.lit ? 0.6 : 0 }); b.pop();
    });
    b.up('cyl', 0, 0, 0.4, 1.4, 2.4, 1.4, C.STEEL);
    each(3, function (i) {
      b.box(-1.4 + i * 1.4, 4.6, 2.5, 1.2, 1.5, 0.16, '#ffffff');
      b.box(-1.4 + i * 1.4, 4.9, 2.56, 0.9, 1, 0.14, ['#ffd23f', '#ff9ec7', '#8ad4f4'][i]);
    });
    b.box(0, 2.6, 2.5, 2, 1, 0.2, C.INK);
  });
  prop('danceTile', [5, 0.5, 5], 'party light flat', { col: any('#ff5fa0', '#52d0ff', '#ffe04a', '#7af08a', '#b07aff'), lit: 1 }, function (b, o) {
    b.box(0, 0, 0, 5, 0.4, 5, C.INK); b.box(0, 0.2, 0, 4.6, 0.3, 4.6, o.col, { glow: o.lit ? 0.9 : 0 });
    b.box(0, 0.24, 0, 3.4, 0.3, 3.4, shade(o.col, 0.35), { glow: o.lit ? 0.9 : 0 }); b.mark('top', 0, 0.54, 0);
  });
  prop('danceFloor', [21, 0.6, 21], 'party light flat big', { n: 5, cols: ['#ff5fa0', '#52d0ff', '#ffe04a', '#7af08a', '#b07aff'], lit: 1 },
      function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 5, 2, 7), i, j; b.box(0, 0, 0, n * 4 + 1, 0.4, n * 4 + 1, '#2a2d3c');
    for (i = 0; i < n; i++) for (j = 0; j < n; j++) b.box((i - (n - 1) / 2) * 4, 0.3, (j - (n - 1) / 2) * 4, 3.7, 0.3, 3.7,
        o.cols[(i * 2 + j * 3) % o.cols.length] || '#ff5fa0', { glow: o.lit ? 0.8 : 0 });
    b.mark('top', 0, 0.6, 0);
  });
  prop('stringLights', [17.2, 8.5, 1.2], 'party light garden', { w: 16, h: 8, lit: 1, cols: ['#ffe9a6', '#ff8a9a', '#8ad4ff', '#a8f08a'] },
      function (b, o) {
    [-o.w / 2, o.w / 2].forEach(function (x) {
      b.up('cyl', x, 0, 0, 0.36, o.h, 0.36, C.WOOD); b.up('cyl', x, 0, 0, 1.2, 0.4, 1.2, C.IRON); b.up('sph', x, o.h - 0.1, 0, 0.6, 0.6, 0.6, C.GOLD);
    });
    b.stringLights([-o.w / 2, o.h - 0.2, 0], [o.w / 2, o.h - 0.2, 0], { sag: 1.5, cols: o.cols, lit: o.lit ? 1 : 0,
        n: max(4, Math.round(o.w / 1.6)) });
  });
  prop('bunting', [17.2, 8.5, 1.2], 'party fair garden', { w: 16, h: 8 }, function (b, o) {
    [-o.w / 2, o.w / 2].forEach(function (x) {
      b.up('cyl', x, 0, 0, 0.36, o.h, 0.36, '#fff6e2'); b.up('cyl', x, 0, 0, 1.2, 0.4, 1.2, C.IRON);
      b.up('sph', x, o.h - 0.1, 0, 0.6, 0.6, 0.6, C.GOLD);
    });
    b.bunting([-o.w / 2, o.h - 0.2, 0], [o.w / 2, o.h - 0.2, 0], { sag: 1.4, cols: o.cols, n: max(4, Math.round(o.w / 1.3)) });
  });
  prop('confettiCannon', [2.7, 5.7, 4.1], 'party loose', { col: '#ff5fa0' }, function (b, o) {
    [-1.1, 1.1].forEach(function (x) { b.box(x, 0, 0, 0.3, 2.4, 1.6, C.IRON); }); b.box(0, 0, 0, 2.7, 0.4, 3, C.IRON);
    b.add('cyl', 0, 2.1, 0, 0.44, 2.6, 0.44, C.IRON, { r: [0, 0, HALF] }); b.push(0, 2.3, 0, -0.9, 0, 0);
    b.add('cyl', 0, 0, 0.8, 1.7, 4, 1.7, o.col, { r: [HALF, 0, 0], dec: 'candy', dw: 1 });
    b.add('cyl', 0, 0, 2.8, 2, 0.4, 2, '#ffd23f', { r: [HALF, 0, 0] });
    [[0.3, 0.3, '#ffd23f'], [-0.4, 0.1, '#52b6ea'], [0, -0.4, '#8fca45'], [0.2, 0.6, '#ffffff']].forEach(function (q, i) {
      b.add('box', q[0], q[1], 3.1 + i * 0.2, 0.34, 0.34, 0.08, q[2], { r: [i, i * 2, 0] });
    });
    b.mark('confetti', 0, 0, 3.2); b.pop();
  });
  prop('jukebox', [5.8, 9.2, 4.1], 'party music light old', { col: '#c8503f', lit: 1 }, function (b, o) {
    var g = o.lit ? 1 : 0; b.box(0, 0, 0, 5.8, 0.8, 3.6, C.INK); b.up('pk_portal', 0, 0.6, 0, 5.6, 8.6, 3.2, o.col);
    b.up('pk_portal', 0, 1, 0.24, 5, 7.8, 3.2, '#ffb02e', { glow: g * 0.9 }); b.up('pk_portal', 0, 1.2, 0.34, 4.2, 7.1, 3.2, '#5a2f4a');
    b.up('pk_portal', 0, 5, 0.44, 3.4, 2.9, 3.1, '#8ae0f0', { glow: g * 0.6 }); b.add('cyl', 0, 6, 2.04, 1.9, 0.1, 1.9, C.INK, { r: [HALF, 0, 0] });
    b.add('cyl', 0, 6, 2.1, 0.6, 0.1, 0.6, '#ff5a6a', { r: [HALF, 0, 0] }); b.box(0, 3.9, 0.7, 4, 0.8, 3, '#fff3dc');
    each(5, function (i) {
      b.box(-1.4 + i * 0.7, 4.06, 2.24, 0.46, 0.46, 0.1, ['#ff5a6a', '#ffd84a', '#5ae08a', '#5ab8ff', '#c87aff'][i], { glow: g });
    });
    each(5, function (i) { b.box(-1.4 + i * 0.7, 1.5, 1.98, 0.36, 2, 0.12, C.GOLD, { m: 'metal' }); });
    b.mark('light', 0, 5, 2.4, { col: '#ffb02e' });
  });
  prop('arcadeMachine', [4, 8.8, 4.2], 'party fair toy light', { col: any('#5a3fd0', '#e8433a', '#23a69a'), text: 'BLOCK OUT', lit: 1 },
      function (b, o) {
    var g = o.lit ? 1 : 0;
    [-1.8, 1.8].forEach(function (x) {
      b.box(x, 0, -0.5, 0.36, 8.8, 3.4, shade(o.col, -0.12)); b.box(x, 2.6, 1, 0.36, 1.4, 2, shade(o.col, -0.12));
    });
    b.box(0, 0, -0.4, 3.4, 3.6, 3, o.col); b.add('box', 0, 3.8, 1, 3.4, 0.3, 2, C.INK, { r: [0.14, 0, 0] });
    b.box(0, 3.8, -1.2, 3.4, 4.7, 1.8, C.INK); b.add('box', 0, 5.4, 0, 3, 2.7, 0.2, '#1f2a5a', { r: [-0.2, 0, 0], glow: g * 0.6 });
    [[-0.9, 5.9, '#ff5a6a'], [0, 5.9, '#ffd84a'], [0.9, 5.9, '#5ae08a'], [-0.4, 5.3, '#5ab8ff'], [0.5, 5.3, '#ff5a6a'],
        [0.1, 4.6, '#ffffff']].forEach(function (q) {
      b.add('box', q[0], q[1], 0.16 - (q[1] - 5.4) * 0.2, 0.6, 0.3, 0.1, q[2], { r: [-0.2, 0, 0], glow: g });
    });
    b.sign(o.text, 0, 7.4, 0.1, 3.3, 1.2, 2.36, '#ffd23f', '#c8202c', { glow: g * 0.8 }); b.rod([-0.9, 3.9, 1.1], [-0.9, 4.5, 1.1], 0.16, C.STEEL);
    b.add('sph', -0.9, 4.6, 1.1, 0.46, 0.46, 0.46, '#ff5a6a');
    [0.3, 0.9, 1.4].forEach(function (x, i) { b.up('cyl', x, 3.9 - i * 0.02, 1.1, 0.4, 0.24, 0.4, ['#ffd84a', '#5ae08a', '#5ab8ff'][i]); });
    b.box(0, 1.2, 1.08, 1, 1.4, 0.1, C.STEEL); b.mark('light', 0, 5.4, 0.6, { col: '#8ab4ff' });
  });
  prop('clawMachine', [5.6, 9.6, 6], 'party fair toy light', { col: '#ff7fae', lit: 1 }, function (b, o) {
    b.box(0, 0, 0, 5.4, 3, 5.4, o.col); b.box(0, 3, 0, 5.6, 0.3, 5.6, '#ffffff');
    [[-2.5, -2.5], [2.5, -2.5], [-2.5, 2.5], [2.5, 2.5]].forEach(function (q) { b.box(q[0], 3, q[1], 0.36, 5, 0.36, '#ffffff'); });
    b.box(0, 8, 0, 5.6, 1.6, 5.6, o.col); b.sign('GRAB IT!', 0, 8.2, 2.7, 4.6, 1.2, 0.3, '#fff6e2', '#c8202c', { glow: o.lit ? 0.7 : 0 });
    each(9, function (i) {
      b.up(i % 3 ? 'sph' : 'pk_soft', ((i * 5) % 7 - 3) * 0.62, 3.2 + (i % 2) * 0.3, ((i * 3) % 5 - 2) * 0.8, 1.2, 1.1, 1.2,
          ['#ffd23f', '#52b6ea', '#8fca45', '#ff5a6a', '#b07af0'][i % 5]);
    });
    b.rod([0.6, 8, 0.4], [0.6, 6.4, 0.4], 0.14, C.STEEL); b.up('cyl', 0.6, 6, 0.4, 0.8, 0.5, 0.8, C.STEEL, { m: 'metal' });
    each(3, function (i, a) {
      b.rod([0.6 + sin(a) * 0.3, 6.1, 0.4 + cos(a) * 0.3], [0.6 + sin(a) * 0.62, 5.3, 0.4 + cos(a) * 0.62], 0.12, C.STEEL);
    });
    b.box(0, 3.2, 0, 4.8, 4.8, 4.8, '#cfeefa', { m: 'glass', a: 0.2 }); b.box(1.2, 2.2, 2.9, 1.6, 0.8, 0.6, C.INK);
    b.box(-1.4, 0.6, 2.72, 1.8, 1.4, 0.1, C.INK);
  });
  prop('popcornMachine', [4.8, 9.2, 3.8], 'party fair film food', { col: '#e8433a', lit: 1 }, function (b, o) {
    b.box(0, 0, 0, 4.4, 2.6, 3.4, o.col); b.sign('POPCORN', 0, 0.7, 1.64, 3.8, 1.2, 0.2, '#fff6e2', o.col); b.box(0, 2.6, 0, 4.6, 0.3, 3.6, C.GOLD);
    b.box(0, 2.9, 0, 4, 4.4, 3, '#cfeefa', { m: 'glass', a: 0.28 });
    [[-2, -1.5], [2, -1.5], [-2, 1.5], [2, 1.5]].forEach(function (q) { b.box(q[0], 2.8, q[1], 0.26, 4.6, 0.26, C.GOLD); });
    each(10, function (i) {
      b.up('sph', ((i * 7) % 5 - 2) * 0.72, 2.9 + (i % 3) * 0.24, ((i * 3) % 4 - 1.5) * 0.7, 1.1, 1, 1.1, i % 3 ? '#fff6d8' : '#ffe9a8',
          { glow: o.lit ? 0.3 : 0 });
    });
    b.up('pk_cup', 0, 5.6, 0, 1.6, 1.1, 1.6, C.STEEL, { m: 'metal' }); b.rod([0, 6.6, 0], [0, 7.3, 0], 0.2, C.STEEL);
    b.box(0, 7.2, 0, 4.8, 0.9, 3.8, o.col); b.up('pk_half', 0, 8.1, 0, 4.8, 1.1, 3.6, o.col, { dec: 'xm_parachute', dw: 1 });
  });
  prop('microphone', [2.2, 7.2, 2.5], 'party music theatre small', { col: '#c3cad4' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2.2, 0.4, 2.2, C.INK); b.up('cyl', 0, 0.3, 0, 0.24, 4.8, 0.24, C.STEEL, { m: 'metal' }); b.push(0, 5, 0, 0.5, 0, 0);
    b.up('pk_taper', 0, 0, 0, 0.8, 1.5, 0.8, C.INK, { r: [PI, 0, 0] });
    b.add('sph', 0, 1.8, 0, 1.1, 1.2, 1.1, o.col, { dec: 'netting', dw: 1, m: 'metal' });
    b.up('cyl', 0, 1.36, 0, 0.94, 0.2, 0.94, C.GOLD, { m: 'metal' }); b.pop();
  });
  prop('trophy', [4.1, 5.4, 3.1], 'party sport small treasure', { col: C.GOLD, text: '1' }, function (b, o) {
    b.box(0, 0, 0, 2.8, 1.2, 2.4, '#5a3a28'); b.sign(o.text, 0, 0.2, 1.14, 1.6, 0.8, 0.2, C.GOLD, '#5a3a28');
    b.up('cyl', 0, 1.2, 0, 1.8, 0.3, 1.8, o.col, { m: 'metal' }); b.up('pk_taper', 0, 1.4, 0, 1, 1, 1, o.col, { m: 'metal' });
    b.up('pk_cup', 0, 2.3, 0, 3, 3, 3, o.col, { m: 'metal' }); b.up('cyl', 0, 5.1, 0, 3.1, 0.3, 3.1, shade(o.col, 0.25), { m: 'metal' });
    [-1, 1].forEach(function (s) { b.add('arch', s * 1.5, 4, 0, 1.9, 1.1, 0.4, o.col, { r: [0, 0, -s * HALF], m: 'metal' }); });
    b.add('star', 0, 3.9, 1.4, 1.3, 1.24, 0.24, '#fff3b8', { m: 'metal' });
  });
  prop('podium', [12.6, 3.6, 4.2], 'party sport film', { cols: ['#c3cad4', '#ffc62e', '#d08a4a'] }, function (b, o) {
    [[-4.2, 2.4, '2'], [0, 3.6, '1'], [4.2, 1.6, '3']].forEach(function (q, i) {
      var c = o.cols[i % o.cols.length] || '#ffc62e'; b.box(q[0], 0, 0, 4.1, q[1], 4, c, { st: 1 });
      b.box(q[0], q[1] - 0.3, 0, 4.2, 0.34, 4.2, shade(c, 0.2), { st: 1 });
      b.sign(q[2], q[0], 0.3, 2, 1.4, Math.min(1.4, q[1] - 0.7), 0.14, c, '#ffffff'); b.mark('top', q[0], q[1] + 0.04, 0, { place: +q[2] });
    });
  });
  prop('fireworks', [5.8, 7.5, 2.6], 'party light', {}, function (b) {
    b.box(0, 0, 0, 5.4, 1.4, 2.6, C.WOOD, { dec: 'planks', dw: 1 });
    [[-1.7, '#e8433a', 0.1], [0, '#2f8fd0', 0], [1.7, '#ffb02e', -0.12]].forEach(function (q, i) {
      b.push(q[0], 1, 0, 0, 0, q[2]); b.rod([0.3, 0, -0.4], [0.3, 5, -0.4], 0.14, C.PALEWOOD);
      b.up('cyl', 0, 1.4 + i % 2 * 0.6, 0, 1.1, 3, 1.1, q[1], { dec: 'candy', dw: 1 });
      b.up('cone', 0, 4.36 + i % 2 * 0.6, 0, 1.5, 1.5, 1.5, shade(q[1], 0.2)); b.rod([0, 1.4 + i % 2 * 0.6, 0.3], [0.1, 0.7, 0.8], 0.08, '#fff3dc');
      b.pop(); b.mark('fire', q[0], 1.2, 0.8);
    });
  });


  // ================================================================= things to eat
  /* Hand-held size: a burger is a big one for an avatar.  k: 6 makes scenery
     of any of them. */
  prop('burger', [2.8, 2.4, 2.8], 'food small', { layers: 1 }, function (b, o) {
    var n = PK.clamp(Math.round(o.layers) || 1, 1, 8), y = 0.5; b.up('cyl', 0, 0, 0, 2.3, 0.52, 2.3, '#d9954a');
    for (var i = 0; i < n; i++) {
      b.up('ruffle', 0, y - 0.04, 0, 2.7, 0.3, 2.7, '#7fca4a'); b.up('cyl', 0, y + 0.14, 0, 2.4, 0.44, 2.4, '#7a4426');
      b.box(0, y + 0.55, 0, 2.1, 0.12, 2.1, '#ffc62e', { r: [0, 0.5, 0] }); b.up('cyl', 0, y + 0.64, 0, 2.2, 0.2, 2.2, '#e8433a'); y += 0.82;
    }
    b.up('hemi', 0, y, 0, 2.5, 1.06, 2.5, '#e0a052');
    [[0, 1, 0], [0.5, 0.88, 0.3], [-0.5, 0.88, 0.2], [0.1, 0.92, 0.62], [-0.2, 0.9, -0.55], [0.6, 0.8, -0.45],
        [-0.75, 0.72, -0.3]].forEach(function (q) {
      b.add('sph', q[0], y + q[1] + 0.03, q[2], 0.16, 0.1, 0.22, '#fff3d2');
    });
  });
  prop('fries', [1.9, 2.8, 1.2], 'food small', { col: '#e8433a' }, function (b, o) {
    b.up('pk_trap', 0, 0, 0, 1.9, 1.7, 1.2, o.col, { r: [PI, 0, 0] }); b.add('star', 0, 0.9, 0.55, 0.8, 0.76, 0.12, '#ffd23f');
    each(11, function (i) {
      var x = -0.66 + (i % 6) * 0.26, z = i > 5 ? -0.2 : 0.18;
      b.box(x, 1, z, 0.2, 1.2 + ((i * 7) % 5) * 0.14, 0.2, i % 2 ? '#ffd76a' : '#f7c23f', { r: [0, 0, (x) * -0.16] });
    });
  });
  prop('hotDog', [3.4, 1.2, 1.5], 'food small', {}, function (b) {
    [-0.36, 0.36].forEach(function (z) { b.add('pk_pill', 0, 0.5, z, 0.98, 3, 0.8, '#dda255', { r: [0, 0, HALF] }); });
    b.add('pk_pill', 0, 0.74, 0, 0.66, 3.4, 0.66, '#c8503a', { r: [0, 0, HALF] });
    each(7, function (i) {
      b.add('sph', -1.15 + i * 0.38, 1.08, i % 2 ? 0.13 : -0.13, 0.42, 0.16, 0.2, '#ffd23f', { r: [0, i % 2 ? 0.8 : -0.8, 0] });
    });
  });
  prop('pizza', [4.6, 0.5, 4.6], 'food small', {}, function (b) {
    b.up('cyl', 0, 0, 0, 4.4, 0.24, 4.4, '#d99a4a'); b.add('torus', 0, 0.24, 0, 4.6, 2.2, 4.6, '#e0a852');
    b.up('cyl', 0, 0.2, 0, 3.9, 0.12, 3.9, '#e8503a'); b.up('cyl', 0, 0.26, 0, 3.66, 0.12, 3.66, '#ffd45a');
    [[0.8, 0.6], [-0.9, 0.7], [0.1, -1.1], [1.1, -0.6], [-1.1, -0.5], [0, 1.3], [0.1, 0]].forEach(function (q) {
      b.up('cyl', q[0], 0.34, q[1], 0.66, 0.1, 0.66, '#c8322a');
    });
    [[0.4, 1], [-0.4, -0.5], [0.7, -0.1], [-0.5, 1.2]].forEach(function (q, i) {
      b.add('leaf', q[0], 0.44, q[1], 0.3, 0.6, 0.06, '#4aa04a', { r: [-HALF, i, 0] });
    });
  });
  prop('pizzaSlice', [2.5, 0.5, 3], 'food small', {}, function (b) {
    b.push(0, 0, 0, -HALF, 0, PI); b.add('tri', 0, 0.1, 0.13, 2.4, 2.8, 0.26, '#e0a852'); b.add('tri', 0, 0.18, 0.22, 2, 2.4, 0.24, '#ffd45a');
    b.pop(); b.add('cyl', 0, 0.26, -1.2, 0.52, 2.5, 0.52, '#d0903e', { r: [0, 0, HALF] });
    [[-0.4, -0.6], [0.45, -0.4], [0, 0.4]].forEach(function (q) { b.up('cyl', q[0], 0.3, q[1], 0.56, 0.1, 0.56, '#c8322a'); });
    b.add('leaf', 0.1, 0.4, -0.1, 0.3, 0.6, 0.06, '#4aa04a', { r: [-HALF, 0.6, 0] });
  });
  prop('cake', [5, 4.6, 5], 'food party', { col: '#ff9ec7', col2: '#fff6e2', tiers: 2, candles: 5, lit: 1 }, function (b, o) {
    var n = PK.clamp(Math.round(o.tiers) || 2, 1, 6), y = 0.2, i, w; b.up('cyl', 0, 0, 0, 5, 0.24, 5, '#ffffff');
    for (i = 0; i < n; i++) {
      w = 4.4 - i * (3 / n); b.up('cyl', 0, y, 0, w, 1.5, w, i % 2 ? o.col : o.col2);
      b.up('cyl', 0, y + 1.2, 0, w + 0.14, 0.4, w + 0.14, i % 2 ? o.col2 : o.col);
      (function (wd, yy, k) {
        each(8, function (j, a) {
          b.up('sph', sin(a) * wd / 2, yy + 0.84 - (j % 2) * 0.24, cos(a) * wd / 2, 0.44, 0.6, 0.44, k % 2 ? o.col2 : o.col);
        });
      })(w, y, i);
      y += 1.56;
    }
    var m = PK.clamp(Math.round(o.candles), 0, 12) || 0;
    each(m, function (j, a) {
      var d = m > 1 ? w * 0.3 : 0; b.up('cyl', sin(a) * d, y, cos(a) * d, 0.18, 0.9, 0.18, ['#52b6ea', '#ffd23f', '#8fca45', '#ff5a6a'][j % 4]);
      if (o.lit) b.up('teardrop', sin(a) * d, y + 0.92, cos(a) * d, 0.22, 0.4, 0.22, '#ffb02e', { glow: 1 });
    });
    b.mark('fire', 0, y + 1, 0);
  });
  prop('cakeSlice', [1.9, 2.1, 2.5], 'food small party', { col: '#ff9ec7', col2: '#fff3d2' }, function (b, o) {
    [[0, 0.7, 0], [0.7, 0.16, 1], [0.86, 0.6, 0], [1.44, 0.24, 1]].forEach(function (q) {
      b.push(0, q[0], 0.1, -HALF, 0, PI); b.add('tri', 0, 0, q[1] / 2, 1.9, 2.5, q[1], q[2] ? o.col : o.col2); b.pop();
    });
    b.up('sph', 0, 1.62, -0.6, 0.5, 0.5, 0.5, '#e8283a');
  });
  prop('cupcake', [2, 2.8, 2], 'food small party', { col: any('#ff9ec7', '#a9d8f0', '#fff0c8', '#b8e0a0', '#8a5a3a'), cup: '#52b6ea' },
      function (b, o) {
    b.up('pk_flute', 0, 0, 0, 1.9, 1, 1.9, o.cup, { r: [PI, 0, 0] }); b.up('pk_swirl', 0, 0.9, 0, 2, 1.6, 2, o.col);
    b.up('sph', 0, 2.3, 0, 0.54, 0.54, 0.54, '#e8283a');
    [[0.5, 1.6, 0.5], [-0.6, 1.4, 0.5], [0.1, 1.5, 0.8], [-0.2, 1.9, 0.5]].forEach(function (q, i) {
      b.add('box', q[0], q[1], q[2], 0.24, 0.1, 0.1, ['#ffd23f', '#e8433a', '#42a04b', '#2f8fd0'][i], { r: [i, i * 1.4, i] });
    });
  });
  prop('doughnut', [2.9, 1.1, 2.9], 'food small', { col: any('#ff8fc0', '#8a5236', '#fff6ea', '#8ad4f4'), stand: 0 }, function (b, o) {
    if (o.stand) b.push(0, 1.4, 0, HALF, 0, 0); else b.push(0, 0.45, 0); b.add('pk_dough', 0, 0, 0, 2.8, 0.96, 2.8, '#dda052');
    b.add('pk_dough', 0, 0.16, 0, 2.86, 0.8, 2.86, o.col);
    each(11, function (i, a) {
      var d = 0.86 + (i % 3 - 1) * 0.26;
      b.add('box', sin(a) * d, 0.56 - abs(i % 3 - 1) * 0.09, cos(a) * d, 0.28, 0.12, 0.1,
          ['#ffd23f', '#e8433a', '#42a04b', '#ffffff', '#2f8fd0'][i % 5], { r: [0, i * 1.3, 0] });
    });
    b.pop();
  });
  prop('iceCream', [2.1, 4.3, 2.1], 'food small summer', { col: any('#ff9ec7', '#fff3c8', '#8fd8c0', '#8a5a3e'), scoops: 1 }, function (b, o) {
    var n = PK.clamp(Math.round(o.scoops) || 1, 1, 6), c = [o.col, '#fff3c8', '#8fd8c0', '#ffb04a', '#b8a0f0', '#8a5a3e'], y;
    b.up('cone', 0, 0, 0, 1.6, 2.4, 1.6, '#e0a852', { r: [PI, 0, 0], dec: 'ea25_chocbar', dw: 1 });
    b.up('cyl', 0, 2.2, 0, 1.76, 0.24, 1.76, '#cf9240'); y = 2.2;
    for (var i = 0; i < n; i++) {
      b.up('sph', 0, y, 0, 2 - i * 0.1, 1.7, 2 - i * 0.1, c[i % c.length]); if (i === 0) b.add('torus', 0, y + 0.34, 0, 2.1, 2.2, 2.1, c[0]);
      y += 1.3;
    }
    b.up('sph', 0, y + 0.28, 0, 0.5, 0.5, 0.5, '#e8283a'); b.add('box', 0.6, y - 0.1, -0.2, 0.3, 1.3, 0.12, '#b87a3a', { r: [0, 0.3, -0.45] });
  });
  prop('softServe', [2, 4.6, 2], 'food small summer', { col: '#fff8ea' }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 1.5, 1.5, 1.5, '#e0a852', { r: [PI, 0, 0], dec: 'ea25_chocbar', dw: 1 });
    b.up('cyl', 0, 1.4, 0, 1.7, 0.7, 1.7, '#e0a852'); b.up('pk_swirl', 0, 2, 0, 2, 2.6, 2, o.col);
  });
  prop('iceLolly', [1.5, 4, 0.6], 'food small summer', { cols: ['#ff5a6a', '#ffb02e', '#ffe45a'] }, function (b, o) {
    b.box(0, 0, 0, 0.36, 1.4, 0.16, C.PALEWOOD);
    [0, 1, 2].forEach(function (i) {
      b.up(i === 2 ? 'pk_portal' : 'box', 0, 1.1 + i * 0.9, 0, 1.5, i === 2 ? 1.1 : 0.9, 0.6, o.cols[i % o.cols.length] || '#ff5a6a');
    });
    [-0.36, 0.36].forEach(function (x) { b.box(x, 1.4, 0.3, 0.2, 1.6, 0.1, '#ffffff', { a: 0.45 }); });
  });
  prop('lolly', [2.2, 4.6, 0.8], 'food small sweet party', { col: any('#ff5f8f', '#52b6ea', '#8fca45', '#b07af0', '#ff9f2e') }, function (b, o) {
    b.up('cyl', 0, 0, 0, 0.2, 2.8, 0.2, '#fff6ea'); b.add('cyl', 0, 3.5, 0, 2.2, 0.5, 2.2, o.col, { r: [HALF, 0, 0] });
    [-1, 1].forEach(function (s) {
      b.push(0, 3.5, s * 0.26, 0, s < 0 ? PI : 0, 0);
      [[1.86, '#ffffff'], [1.42, null], [0.98, '#ffffff'], [0.54, null]].forEach(function (q, i) {
        b.add('cyl', i % 2 * 0.06, 0, i * 0.03, q[0], 0.08, q[0], q[1] || o.col, { r: [HALF, 0, 0] });
      });
      b.pop();
    });
  });
  prop('candyCane', [2.6, 6.1, 0.8], 'food sweet winter party', { col: '#e8283a' }, function (b, o) {
    b.up('cane', 0.6, 0, 0, 2.6, 6, 0.72, '#fff6f2').p = b.point(0, 3, 0);
    each(7, function (i) { b.add('cyl', -0.92, 0.5 + i * 0.66, 0, 0.78, 0.3, 0.78, o.col, { r: [0, 0, 0.35] }); });
    [[-0.55, 5.35, 0.9], [0.25, 5.66, 1.7], [0.86, 5, 2.7]].forEach(function (q) {
      b.add('cyl', q[0], q[1], 0, 0.78, 0.3, 0.78, o.col, { r: [0, 0, -q[2] + 0.35] });
    });
  });
  prop('sweet', [3, 1.3, 1.2], 'food sweet small giant', { col: any('#ff5f8f', '#52b6ea', '#8fca45', '#ffb02e', '#b07af0') }, function (b, o) {
    b.add('sph', 0, 0.65, 0, 1.7, 1.3, 1.3, o.col, { dec: 'candy', dw: 1 });
    [-1, 1].forEach(function (s) { b.add('cone', s * 1.05, 0.65, 0, 1, 0.9, 1, shade(o.col, 0.3), { r: [0, 0, s * HALF] }); });
  });
  prop('chocolateBar', [4.3, 0.7, 6.7], 'food sweet giant small', { col: '#7a4628', wrap: '#8a5bd0' }, function (b, o) {
    b.box(0, 0, 0, 4, 0.44, 6.2, o.col);
    each(6, function (i) { b.up('pk_trap', (i % 2 ? 1 : -1) * 0.98, 0.42, -2.3 + (i >> 1) * 1.36, 1.7, 0.3, 1.2, shade(o.col, 0.1)); });
    b.box(0, 0, 2.3, 4.3, 0.62, 2.5, o.wrap); b.box(0, 0.02, 1, 4.14, 0.56, 0.5, '#e8ecf2', { m: 'metal' }); b.push(0, 0.64, 2.3, -HALF, 0, 0);
    b.add('box', 0, 0, 0, 3.2, 1.4, 0.06, o.wrap, { dec: K.sign('CHOC', o.wrap, '#ffd76a', 3.2 / 1.4) }); b.pop();
  });
  prop('cookie', [2.8, 0.6, 2.8], 'food sweet small', {}, function (b) {
    b.up('cyl', 0, 0, 0, 2.8, 0.4, 2.8, '#d99a52'); b.up('sph', 0, 0.1, 0, 2.6, 0.5, 2.6, '#e0a45c');
    [[0.6, 0.5], [-0.7, 0.3], [0.1, -0.8], [0.8, -0.4], [-0.5, -0.5], [0, 0.1], [-0.2, 0.9]].forEach(function (q) {
      b.up('sph', q[0], 0.38, q[1], 0.42, 0.26, 0.42, '#5a3422');
    });
  });
  prop('gingerbread', [3.4, 4.2, 0.6], 'food sweet winter friendly', { col: '#c07a3a' }, function (b, o) {
    b.up('gingerman', 0, 0, 0, 3.4, 4.2, 0.5, o.col); b.face(0, 3.5, 0.28, 1, {});
    [2.5, 1.9].forEach(function (y, i) { b.add('sph', 0, y, 0.26, 0.3, 0.3, 0.16, i ? '#42a04b' : '#e8433a'); });
    [-1, 1].forEach(function (s) { b.box(s * 1.1, 2.3, 0.22, 0.14, 0.7, 0.12, '#ffffff'); b.box(s * 0.74, 0.5, 0.22, 0.7, 0.14, 0.12, '#ffffff'); });
  });
  prop('gingerbreadHouse', [10, 10.1, 9], 'food sweet building winter story giant home', { lit: 0 }, function (b, o) {
    var c = '#c98442'; b.box(0, 0, 0, 10, 0.3, 9, '#ffffff', { t: 'rbox' }); b.push(0, 0, 0, 0, HALF, 0); b.box(0, 0.2, 0, 6.6, 5, 7, c);
    b.up('pk_gable', 0, 5.1, 0, 6.6, 4.6, 7, c);
    [-1, 1].forEach(function (s) {
      b.rod([0, 9.9, 0], [0, 4.6, s * 4.1], 7.6, '#fff3f6', { t: 'box', d: 0.5 });
      each(6, function (i) {
        b.add('sph', -2.6 + (i % 3) * 2.6, 8 - (i > 2 ? 2 : 0), s * (1.6 + (i > 2 ? 1.5 : 0)), 0.9, 0.9, 0.9,
            ['#ff5a6a', '#ffd23f', '#52b6ea', '#8fca45'][i % 4]);
      });
    });
    b.pop(); b.up('pk_portal', 0, 0.2, 3.3, 2, 3.6, 0.3, '#7a4628'); b.up('pk_portal', 0, 0.2, 3.24, 2.5, 4, 0.3, '#ffffff');
    [-2.3, 2.3].forEach(function (x) {
      b.box(x, 1.8, 3.26, 1.4, 1.5, 0.2, '#ffffff'); b.box(x, 1.95, 3.32, 1.1, 1.2, 0.2, o.lit ? C.WIN : '#ffd76a', { glow: o.lit ? 1 : 0.2 });
    });
    b.add('cyl', 0, 6.4, 3.3, 1.6, 0.4, 1.6, '#ff5a6a', { r: [HALF, 0, 0], dec: 'xm_swirl' });
    b.push(0, 0, 0, 0, PI, 0); b.add('heart', 0, 6.4, 3.36, 2, 1.8, 0.3, '#ff7fae');
    [-1.7, 1.7].forEach(function (x) {
      b.up('pk_portal', x, 1.8, 3.26, 1.7, 2.1, 0.2, '#ffffff'); b.up('pk_portal', x, 1.95, 3.32, 1.3, 1.7, 0.2, '#ffd76a');
    });
    b.pop();
    [-4, 4].forEach(function (x) { b.put('lolly', x, 0.2, 3.4, { k: 0.8, col: x < 0 ? '#ff5f8f' : '#52b6ea' }); });
  });
  prop('sushi', [2.4, 1.1, 1.3], 'food small', { kind: any('salmon', 'prawn', 'egg') }, function (b, o) {
    b.box(0, 0, 0, 2.1, 0.8, 1.1, '#fdfbf4', { t: 'pk_plump' }); var c = { salmon: '#ff8a5a', prawn: '#ff9f8a', egg: '#ffd84a' }[o.kind] || '#ff8a5a';
    b.box(0, 0.7, 0, 2.4, 0.4, 1.24, c, { t: 'rbox' }); if (o.kind === 'egg') b.box(0, 0.02, 0, 0.44, 1.12, 1.3, '#2a3a34');
    else [-0.7, -0.2, 0.3, 0.8].forEach(function (x) { b.add('box', x, 1.1, 0, 0.12, 0.06, 1.1, '#fff0e6', { r: [0, 0.4, 0] }); });
  });
  prop('sushiRoll', [1.5, 1.2, 1.5], 'food small', { col: any('#ff8a5a', '#8fca45', '#ffd84a') }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.5, 1.1, 1.5, '#26352f'); b.up('cyl', 0, 0.06, 0, 1.24, 1.1, 1.24, '#fdfbf4'); b.up('cyl', 0, 0.1, 0, 0.6, 1.1, 0.6, o.col);
  });
  prop('sushiBoard', [7, 1.8, 3.8], 'food', {}, function (b) {
    b.box(0, 0.4, 0, 7, 0.4, 3.8, '#a8623a'); [-2.4, 2.4].forEach(function (x) { b.box(x, 0, 0, 0.5, 0.5, 3.6, '#8a4e2e'); });
    ['salmon', 'prawn', 'egg'].forEach(function (k, i) { b.put('sushi', -2 + i * 2.6 - 0.4, 0.8, -0.9, { kind: k, yaw: HALF, k: 0.85 }); });
    each(4, function (i) { b.put('sushiRoll', -2.6 + i * 1.4, 0.8, 0.9, { k: 0.8, col: ['#ff8a5a', '#8fca45', '#ffd84a', '#ff8a5a'][i] }); });
    b.up('sph', 2.7, 0.76, 0.9, 0.8, 0.6, 0.8, '#a8d86a'); b.rod([-3, 0.87, 1.76], [3, 0.87, 1.66], 0.14, '#3a2a28');
    b.rod([-2.8, 0.87, 1.5], [3.1, 0.87, 1.42], 0.14, '#3a2a28');
  });
  prop('noodles', [2.9, 2.9, 2.9], 'food small', { col: '#d8392f' }, function (b, o) {
    b.up('pk_cup', 0, 0.2, 0, 2.8, 1.3, 2.8, o.col); b.up('cyl', 0, 0, 0, 1.3, 0.25, 1.3, shade(o.col, -0.3));
    b.up('pk_band', 0, 1.36, 0, 2.92, 0.18, 2.92, '#fff3dc'); b.up('cyl', 0, 1.02, 0, 2.5, 0.24, 2.5, '#d98a3a');
    each(4, function (i, a) { b.add('torus', sin(a) * 0.42, 1.34, cos(a) * 0.42, 1.3, 0.7, 1.3, '#ffe6a0', { r: [i * 0.2, 0, 0.1] }); });
    b.add('sph', 0.6, 1.5, 0.5, 0.8, 0.5, 0.9, '#ffffff'); b.add('sph', 0.62, 1.62, 0.52, 0.42, 0.4, 0.46, '#ffb02e');
    b.add('cyl', -0.6, 1.44, 0.6, 0.7, 0.1, 0.7, '#ffb7c8', { r: [0.2, 0, 0.2] });
    [[-0.3, 0.9], [0.1, 1.05]].forEach(function (q) { b.rod([q[0], 1.2, -0.3], [q[1], 2.9, -0.9], 0.12, '#5a2f28', { t: 'box' }); });
    b.mark('steam', 0, 1.8, 0);
  });
  prop('taco', [3, 1.9, 1.1], 'food small', {}, function (b) {
    [-1, 1].forEach(function (s) {
      b.add('pk_half', 0, 0.9, s * 0.4, 3, 1.7, 0.16, '#f0c052', { r: [s * 0.16, 0, 0] }).p = b.point(0, 0.86, s * 0.36);
    });
    b.up('pk_half', 0, 0.1, 0, 2.7, 1.5, 0.5, '#7a4426');
    each(5, function (i) {
      b.add('sph', -1 + i * 0.5, 1.42 + (i === 2 ? 0.2 : (i % 4 ? 0.1 : -0.2)), 0, 0.66, 0.5, 0.6, i % 2 ? '#7fca4a' : '#e8433a');
    });
  });
  prop('sandwich', [2.8, 2.6, 2.5], 'food small', {}, function (b) {
    [[0, '#f2d3a0', 2.6, 0.5], [0.46, '#7fca4a', 2.8, 0.2], [0.62, '#ff9aa8', 2.6, 0.26], [0.86, '#ffd23f', 2.7, 0.18], [1, '#e8433a', 2.5, 0.2],
        [1.18, '#f2d3a0', 2.6, 0.5]].forEach(function (q, i) {
      b.push(0, q[0], 0.1, -HALF, 0, PI); b.add('tri', 0, 0, q[3] / 2, q[2], q[2] * 0.9, q[3], q[1]); b.pop(); void i;
    });
    b.up('cyl', 0, 1.6, -0.3, 0.1, 1, 0.1, C.PALEWOOD); b.up('sph', 0, 2.2, -0.3, 0.4, 0.4, 0.4, '#5a9a3a');
  });
  prop('toast', [2.2, 2.3, 0.7], 'food small', { spread: any('#e8433a', '#ffd23f', '#8a5230') }, function (b, o) {
    b.push(0, 0, 0, -0.12, 0, 0); b.box(0, 0, 0, 2.2, 2.3, 0.44, '#b87a3e', { t: 'pk_plump' });
    b.box(0, 0.14, 0.04, 1.9, 2, 0.44, '#f0cf96', { t: 'pk_plump' }); b.box(0, 0.4, 0.1, 1.4, 1.4, 0.42, o.spread, { t: 'pk_plump' }); b.pop();
  });
  prop('bread', [2.2, 1.9, 3.9], 'food small', {}, function (b) {
    b.box(0, 0, 0, 2, 1.1, 3.8, '#c9853e', { t: 'rbox' }); b.up('pk_half', 0, 0.8, 0, 2.2, 1.1, 3.9, '#d9954a');
    [-1.1, 0, 1.1].forEach(function (z) { b.add('box', 0, 1.88, z, 1.1, 0.1, 0.2, '#f2d3a0', { r: [0, 0.5, 0] }); });
  });
  prop('baguette', [1, 0.8, 5.4], 'food small', {}, function (b) {
    b.add('pk_pill', 0, 0.42, 0, 1, 5.4, 0.8, '#d9954a', { r: [HALF, 0, 0] });
    each(5, function (i) { b.add('box', 0, 0.82, -1.8 + i * 0.9, 0.7, 0.08, 0.2, '#f6dcae', { r: [0, 0.6, 0] }); });
  });
  prop('croissant', [3.3, 1.1, 1.7], 'food small', {}, function (b) {
    [[0, 0, 1.15, 0], [0.62, 0.12, 0.98, 0.3], [-0.62, 0.12, 0.98, -0.3], [1.1, 0.42, 0.72, 0.7], [-1.1, 0.42, 0.72, -0.7], [1.36, 0.76, 0.44, 1],
        [-1.36, 0.76, 0.44, -1]].forEach(function (q, i) {
      b.add('sph', q[0], q[2] * 0.46, q[1] - 0.25, 0.86, q[2] * 0.92, q[2], i % 2 ? '#d08a3a' : '#e0a04e', { r: [0, -q[3], 0] });
    });
  });
  prop('pancakes', [3.4, 2.1, 3.3], 'food small', {}, function (b) {
    b.up('cyl', 0, 0, 0, 3.4, 0.16, 3.4, '#ffffff');
    each(4, function (i) { b.up('cyl', (i % 2 - 0.5) * 0.12, 0.14 + i * 0.36, (i % 3 - 1) * 0.08, 2.6, 0.32, 2.6, i % 2 ? '#e8b05a' : '#dd9f48'); });
    b.up('cyl', 0, 1.56, 0, 2, 0.1, 2, '#a8562a');
    [[0.9, 0.5], [-0.7, 0.8], [0.2, -1]].forEach(function (q) { b.up('pk_pill', q[0] * 1.18, 0.7, q[1] * 1.18, 0.4, 1, 0.3, '#a8562a'); });
    b.up('pk_soft', 0, 1.62, 0, 0.8, 0.44, 0.8, '#ffe27a');
  });
  prop('waffle', [2.8, 1.4, 2.8], 'food small', {}, function (b) {
    b.box(0, 0, 0, 2.8, 0.4, 2.8, '#d9963f', { t: 'rbox' });
    [-1.12, -0.38, 0.38, 1.12].forEach(function (p) { b.box(p, 0.3, 0, 0.2, 0.24, 2.7, '#e8ad58'); b.box(0, 0.3, p, 2.7, 0.23, 0.2, '#e8ad58'); });
    b.up('sph', 0.1, 0.5, 0, 1.2, 0.6, 1.2, '#fff8ea'); b.up('sph', 0.2, 0.9, 0.1, 0.5, 0.5, 0.5, '#e8283a');
    b.box(-0.6, 0.5, 0.75, 0.9, 0.06, 0.5, '#a8562a');
  });
  prop('friedEgg', [2.5, 0.6, 2.1], 'food small flat', {}, function (b) {
    b.up('sph', 0, 0, 0, 2.2, 0.24, 2, '#ffffff'); b.up('sph', 0.6, 0, 0.5, 1.3, 0.2, 1.3, '#ffffff');
    b.up('sph', -0.6, 0, -0.4, 1.4, 0.22, 1.2, '#ffffff'); b.up('hemi', 0, 0.12, 0, 0.94, 0.5, 0.94, '#ffb02e');
  });
  prop('pie', [3.4, 1.1, 3.4], 'food small', { col: '#a8283a' }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 3.2, 0.8, 3.2, '#c3cad4', { r: [PI, 0, 0], m: 'metal' }); b.up('cyl', 0, 0.7, 0, 3, 0.24, 3, o.col);
    [-0.9, -0.3, 0.3, 0.9].forEach(function (p) {
      var w = 2 * Math.sqrt(2.2 - p * p); b.box(p, 0.88, 0, 0.36, 0.16, w, '#e8b05a'); b.box(0, 0.94, p, w, 0.16, 0.36, '#dda24a');
    });
    b.add('torus', 0, 0.94, 0, 3.4, 1.7, 3.4, '#e0a650'); each(3, function (i) { b.mark('steam', (i - 1) * 0.6, 1.3, 0); });
  });
  prop('jelly', [3, 2.6, 3], 'food small party', { col: any('#ff4a6a', '#5ad06a', '#ffb02e', '#b07af0') }, function (b, o) {
    b.up('cyl', 0, 0, 0, 3, 0.14, 3, '#ffffff');
    b.mover('jelly', 0, 0.12, 0, { swing: 0.05, rate: 1.6, axis: 'z' }, function () {
      b.up('pk_flute', 0, 0, 0, 2.5, 1.1, 2.5, o.col, { m: 'glass', a: 0.82 });
      b.up('pk_flute', 0, 1.02, 0, 1.8, 0.8, 1.8, shade(o.col, 0.15), { m: 'glass', a: 0.82, r: [0, 0.26, 0] });
      b.up('hemi', 0, 1.78, 0, 1.2, 0.4, 1.2, '#fff8ea'); b.up('sph', 0, 2.1, 0, 0.4, 0.4, 0.4, '#e8283a');
    });
  });
  prop('cheese', [2.8, 1.5, 3.2], 'food small', { col: '#ffcf3a' }, function (b, o) {
    b.push(0, 0, -0.1, -HALF, 0, PI); b.add('tri', 0, 0, 0.75, 2.8, 3.2, 1.5, o.col); b.pop();
    [[1, 0.3, 0.95, 0.56], [1, 0.62, 0.55, 0.66], [1, 0.1, 0.5, 0.34], [-1, 0.45, 0.8, 0.6]].forEach(function (q) {
      b.push(q[0] * 1.37 * (1 - q[1]), q[2], -1.5 + 2.95 * q[1], 0, q[0] * 1.13, 0);
      b.add('cyl', 0, 0, -0.04, q[3], 0.16, q[3], shade(o.col, -0.28), { r: [HALF, 0, 0] }); b.pop();
    });
    [[0.3, -0.8, 0.7], [-0.5, -0.9, 0.5], [0, 0.1, 0.5]].forEach(function (q) {
      b.up('cyl', q[0], 1.45, q[1], q[2], 0.08, q[2], shade(o.col, -0.22));
    });
  });
  // ---- fruit
  prop('apple', [1.8, 2.1, 1.7], 'food fruit small', { col: any('#e8332f', '#8fca45', '#ffd23f') }, function (b, o) {
    b.up('sph', 0, 0, 0, 1.8, 1.6, 1.8, o.col); b.up('cyl', 0, 1.5, 0, 0.14, 0.5, 0.14, C.TRUNK, { r: [0, 0, -0.2] });
    b.add('leaf', 0.36, 1.86, 0, 0.4, 0.8, 0.06, '#5cb84c', { r: [0.4, 0, -1.1] });
  });
  prop('orange', [1.8, 1.9, 1.7], 'food fruit small', { col: '#ff9a2e' }, function (b, o) {
    b.up('sph', 0, 0, 0, 1.8, 1.7, 1.8, o.col); b.up('cyl', 0, 1.64, 0, 0.3, 0.1, 0.3, '#5a8a3a');
    b.add('leaf', 0.3, 1.76, 0, 0.4, 0.8, 0.06, '#5cb84c', { r: [0.4, 0, -1.3] });
  });
  prop('banana', [3.1, 1.3, 0.7], 'food fruit small', { col: '#ffdc3a', n: 1 }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 1, 1, 4);
    for (var i = 0; i < n; i++) {
      b.push(0, 0, (i - (n - 1) / 2) * 0.5, (i - (n - 1) / 2) * 0.3, 0, 0); b.up('pk_banana', 0, 0, 0, 3, 1.22, 0.68, o.col);
      [-1, 1].forEach(function (s) { b.add('sph', s * 1.42, 1.1, 0, 0.26, 0.3, 0.26, '#6a5a2a'); }); b.pop();
    }
  });
  prop('strawberry', [1.6, 2.1, 1.6], 'food fruit small', { col: '#f0304a' }, function (b, o) {
    b.up('teardrop', 0, 0, 0, 1.6, 1.8, 1.6, o.col, { r: [PI, 0, 0], dec: 'ea25_seeds', dw: 1 });
    each(5, function (i, a) { b.add('leaf', sin(a) * 0.34, 1.68, cos(a) * 0.34, 0.34, 0.8, 0.06, '#5cb84c', { r: [1.35, a, 0] }); });
    b.up('cyl', 0, 1.66, 0, 0.12, 0.4, 0.12, '#5cb84c');
  });
  prop('watermelon', [3.4, 1.8, 1.1], 'food fruit small summer', {}, function (b) {
    b.push(0, 1.7, 0, 0, 0, PI); b.up('pk_half', 0, 0, 0, 3.4, 1.7, 0.9, '#3f9a45'); b.up('pk_half', 0, -0.02, 0, 3.1, 1.52, 0.96, '#e8f5d0');
    b.up('pk_half', 0, -0.05, 0, 2.86, 1.4, 1.02, '#ff4a5a');
    [[-0.8, 0.4], [0, 0.4], [0.8, 0.4], [-0.4, 0.85], [0.4, 0.85]].forEach(function (q) {
      [-0.53, 0.53].forEach(function (z) { b.add('sph', q[0], q[1], z, 0.16, 0.24, 0.08, '#2a1f22'); });
    });
    b.pop();
  });
  prop('cherries', [2.2, 2.6, 1.2], 'food fruit small', { col: '#e01f38' }, function (b, o) {
    b.up('sph', -0.55, 0, 0, 1.1, 1.06, 1.1, o.col); b.up('sph', 0.55, 0.1, 0.1, 1.1, 1.06, 1.1, o.col);
    b.rod([-0.55, 0.96, 0], [0.1, 2.5, 0], 0.09, '#6a8a3a'); b.rod([0.55, 1.06, 0.1], [0.1, 2.5, 0], 0.09, '#6a8a3a');
    b.add('leaf', 0.5, 2.4, 0, 0.5, 1, 0.06, '#5cb84c', { r: [0, 0, -1.3] });
  });
  prop('pineapple', [2, 4.3, 1.9], 'food fruit small', { col: '#f2b53a' }, function (b, o) {
    b.up('sph', 0, 0, 0, 2, 2.6, 2, o.col, { dec: 'xm_quilted', dw: 1 });
    each(5, function (i, a) { b.add('leaf', sin(a) * 0.42, 3.05, cos(a) * 0.42, 0.44, 1.6, 0.08, '#4f9f4a', { r: [0.5, a, 0] }); });
    each(4, function (i, a) { b.add('leaf', sin(a + 0.4) * 0.16, 3.4, cos(a + 0.4) * 0.16, 0.44, 1.8, 0.08, '#6cb84a', { r: [0.16, a + 0.4, 0] }); });
  });
  prop('grapes', [2.3, 2.9, 1.5], 'food fruit small', { col: any('#8a4ac0', '#a8d84a') }, function (b, o) {
    [[0, 0.35, 0], [-0.4, 0.86, 0.1], [0.4, 0.86, 0.1], [0, 0.95, -0.4], [-0.74, 1.4, 0], [0, 1.4, 0.36], [0.74, 1.4, 0], [-0.4, 1.86, -0.1],
        [0.4, 1.86, 0.1], [0, 1.9, -0.3]].forEach(function (q, i) {
      b.add('sph', q[0], q[1], q[2], 0.82, 0.8, 0.82, i % 3 ? o.col : shade(o.col, 0.15));
    });
    b.up('cyl', 0, 2, 0, 0.14, 0.8, 0.14, C.TRUNK); b.add('leaf', 0.5, 2.5, 0.1, 0.8, 1.1, 0.06, '#5cb84c', { r: [0.4, 0, -1] });
  });
  prop('carrot', [1.1, 3.8, 1.1], 'food vegetable small', { col: '#ff8a2a' }, function (b, o) {
    b.up('carrot', 0, 0, 0, 1.1, 2.8, 1.1, o.col);
    each(4, function (i, a) {
      b.add('leaf', sin(a) * 0.26, 3.2, cos(a) * 0.26, 0.3, 1.3, 0.06, i % 2 ? '#5cb84c' : '#6cc455', { r: [0.35, a, 0] });
    });
  });
  prop('cornCob', [1.6, 3.2, 1.7], 'food vegetable small', {}, function (b) {
    b.up('capsule', 0, 0.2, 0, 0.96, 3, 0.96, '#ffd23f', { dec: 'jl_kernels', dw: 1 });
    each(3, function (i, a) {
      b.add('leaf', sin(a + 0.5) * 0.62, 0.96, cos(a + 0.5) * 0.62, 0.9, 2, 0.1, i ? '#8fca45' : '#7ab83f', { r: [0.24, a + 0.5, 0] });
    });
    b.up('cyl', 0, 0, 0, 0.3, 0.4, 0.3, '#8fca45');
  });
  prop('chilli', [1.1, 2.6, 0.6], 'food vegetable small', { col: '#e8281f' }, function (b, o) {
    b.up('horn', 0, 0, 0, 1, 2.1, 0.6, o.col, { r: [PI, 0, 0] }); b.up('cyl', -0.3, 2, 0, 0.62, 0.2, 0.62, '#5cb84c');
    b.rod([-0.3, 2.1, 0], [-0.1, 2.6, 0], 0.14, '#5cb84c');
  });

  // ================================================================= in the kitchen
  prop('teapot', [4.6, 3.4, 2.7], 'food kitchen', { col: any('#52b6ea', '#ff9ec7', '#ffd76a', '#8ad4c8'), col2: '#ffffff' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.7, 0.3, 1.7, shade(o.col, -0.15)); b.up('sph', 0, 0.16, 0, 2.8, 2.5, 2.8, o.col, { dec: 'rosebuds', dw: 1 });
    b.up('hemi', 0, 2.4, 0, 1.7, 0.6, 1.7, o.col2); b.up('sph', 0, 2.92, 0, 0.5, 0.5, 0.5, C.GOLD);
    b.rod([1.1, 1, 0], [2.2, 2.3, 0], 0.6, o.col, { t: 'pk_taper' }); b.add('cyl', 2.26, 2.36, 0, 0.5, 0.2, 0.5, o.col2, { r: [0, 0, -0.6] });
    b.add('arch', -1.5, 1.5, 0, 1.9, 1.1, 0.36, o.col2, { r: [0, 0, HALF] }); b.mark('steam', 2.3, 2.6, 0);
  });
  prop('teacup', [2.7, 1.5, 2.7], 'food kitchen small', { col: '#ffffff', col2: '#ff9ec7', tea: '#a8622e' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2.6, 0.16, 2.6, o.col); b.add('pk_band', 0, 0.13, 0, 2.7, 0.14, 2.7, o.col2);
    b.up('pk_cup', 0, 0.14, 0, 1.9, 1.4, 1.9, o.col); b.add('pk_band', 0, 1.36, 0, 1.94, 0.24, 1.94, o.col2);
    b.up('cyl', 0, 1.1, 0, 1.66, 0.16, 1.66, o.tea); b.add('arch', 0.98, 0.86, 0, 0.96, 0.6, 0.26, o.col, { r: [0, 0, -HALF] });
    b.mark('steam', 0, 1.6, 0);
  });
  prop('mug', [2.1, 1.9, 1.8], 'food kitchen small', { col: any('#e8433a', '#2f8fd0', '#42a04b', '#ffb81f'), tea: '#6a3f28' }, function (b, o) {
    b.up('ring', 0, 0, 0, 1.7, 1.9, 1.7, o.col); b.up('cyl', 0, 0, 0, 1.5, 1.6, 1.5, o.tea); b.up('cyl', 0, 0, 0, 1.64, 0.3, 1.64, o.col);
    [0.3, 1.4].forEach(function (y) { b.add('pk_band', 0, y, 0, 1.78, 0.16, 1.78, shade(o.col, 0.5)); });
    b.add('heart', 0, 0.86, 0.84, 0.76, 0.74, 0.12, '#ffffff'); b.add('arch', 0.86, 1, 0, 1.1, 0.66, 0.28, o.col, { r: [0, 0, -HALF] });
    b.mark('steam', 0, 1.9, 0);
  });
  prop('plate', [3.6, 0.4, 3.6], 'food kitchen flat small', { col: '#ffffff', col2: '#52b6ea' }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 3.6, 0.3, 3.6, o.col, { r: [PI, 0, 0] }); b.add('pk_band', 0, 0.3, 0, 3.5, 0.1, 3.5, o.col2);
    b.up('cyl', 0, 0.28, 0, 2.3, 0.06, 2.3, shade(o.col, -0.06)); b.mark('top', 0, 0.34, 0);
  });
  prop('bowl', [3, 1.4, 3], 'food kitchen small', { col: any('#52b6ea', '#ff8a7a', '#ffd76a'), food: '#fff3d2' }, function (b, o) {
    b.up('bowl', 0, 0, 0, 3, 1.4, 3, o.col); b.up('cyl', 0, 0.8, 0, 2.5, 0.3, 2.5, o.food); b.mark('top', 0, 1.1, 0);
  });
  function onEnd(b, o, len, r, fn) { longways(b, { lie: !o.stand }, len, r, fn); }
  prop('fork', [4.4, 0.2, 0.8], 'food kitchen small', { col: '#d5dae2', stand: 0 }, function (b, o) {
    flatOn(b, o, 4.4, 0.1, function () {
      b.up('pk_soft', 0, 0, 0, 0.4, 2.8, 0.2, o.col, { m: 'metal' }); b.up('pk_soft', 0, 2.6, 0, 0.8, 0.7, 0.2, o.col, { m: 'metal' });
      [-0.3, 0, 0.3].forEach(function (x) { b.box(x, 3.2, 0, 0.16, 1.2, 0.16, o.col, { m: 'metal' }); });
    });
  });
  prop('knife', [4.6, 0.3, 0.6], 'food kitchen small', { col: '#d5dae2', stand: 0 }, function (b, o) {
    flatOn(b, o, 4.6, 0.13, function () {
      b.up('pk_soft', 0, 0, 0, 0.44, 2.2, 0.26, o.col, { m: 'metal' });
      b.up('pk_portal', 0, 2.1, 0, 0.6, 2.5, 0.14, shade(o.col, 0.2), { m: 'metal' });
    });
  });
  prop('spoon', [4.4, 0.3, 1], 'food kitchen small', { col: '#d5dae2', stand: 0 }, function (b, o) {
    flatOn(b, o, 4.4, 0.17, function () {
      b.up('pk_soft', 0, 0, 0, 0.36, 3.1, 0.18, o.col, { m: 'metal' }); b.up('sph', 0, 2.9, 0, 1, 1.5, 0.34, o.col, { m: 'metal' });
    });
  });
  prop('cutlery', [3.9, 4.6, 0.3], 'food kitchen sign giant', { col: '#d5dae2' }, function (b, o) {
    b.put('fork', -1.5, 0, 0, { stand: 1, col: o.col }); b.put('knife', 0, 0, 0, { stand: 1, col: o.col });
    b.put('spoon', 1.5, 0, 0, { stand: 1, col: o.col });
  });
  prop('bottle', [1.5, 4.2, 1.5], 'food kitchen small', { col: any('#4aa86a', '#e8433a', '#3f8fd0', '#8a5a2e'), label: '#fff6e2' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.4, 2.3, 1.4, o.col, { m: 'glass' }); b.up('pk_taper', 0, 2.28, 0, 1.4, 0.8, 1.4, o.col, { m: 'glass' });
    b.up('cyl', 0, 2.8, 0, 0.56, 1.1, 0.56, o.col, { m: 'glass' }); b.up('cyl', 0, 3.8, 0, 0.7, 0.4, 0.7, C.GOLD);
    b.up('cyl', 0, 0.6, 0, 1.48, 1.1, 1.48, o.label); b.add('star', 0, 1.15, 0.72, 0.6, 0.57, 0.12, o.col);
  });
  prop('jar', [2, 2.7, 2], 'food kitchen small', { col: any('#ff5a6a', '#ffb02e', '#8a4ac0', '#8fca45'), text: 'JAM' }, function (b, o) {
    b.up('cyl', 0, 0.06, 0, 1.6, 1.8, 1.6, o.col); b.up('cyl', 0, 0, 0, 1.9, 2.2, 1.9, '#dff2fa', { m: 'glass', a: 0.4 });
    b.up('cyl', 0, 2.1, 0, 2, 0.6, 2, '#ffd76a', { dec: 'jl_gingham', dw: 1 }); b.sign(o.text, 0, 0.7, 0.84, 1.1, 0.8, 0.3, '#fff6e2', '#5a3a28');
  });
  prop('milk', [1.8, 3.4, 1.8], 'food kitchen small', { col: '#3f8fd0', text: 'MILK' }, function (b, o) {
    b.box(0, 0, 0, 1.7, 2.4, 1.7, '#ffffff'); b.box(0, 0.4, 0, 1.76, 0.9, 1.76, o.col); b.sign(o.text, 0, 1.4, 0.8, 1.5, 0.7, 0.16, '#ffffff', o.col);
    b.up('pk_gable', 0, 2.38, 0, 1.7, 0.7, 1.7, '#ffffff'); b.box(0, 2.9, 0, 1.6, 0.5, 0.2, o.col);
  });
  prop('sodaCan', [1.5, 2.2, 1.5], 'food kitchen small', { col: any('#e8433a', '#2f8fd0', '#42a04b', '#ff9f2e') }, function (b, o) {
    b.up('cyl', 0, 0.06, 0, 1.3, 2, 1.3, o.col); b.up('cyl', 0, 0.66, 0, 1.36, 0.8, 1.36, '#ffffff');
    b.up('cyl', 0, 0.76, 0, 1.45, 0.16, 1.45, shade(o.col, -0.25)); b.add('star', 0, 1.2, 0.7, 0.8, 0.76, 0.1, o.col);
    [0, 2.02].forEach(function (y) { b.up('cyl', 0, y, 0, 1.14, 0.16, 1.14, '#d5dae2', { m: 'metal' }); });
    b.up('cyl', 0.1, 2.16, 0.2, 0.44, 0.08, 0.3, '#a5b0be');
  });
  prop('milkshake', [1.9, 4.7, 1.8], 'food small party', { col: any('#ff9ec7', '#fff0c8', '#a8704a', '#b8e0a0') }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 1.4, 0.4, 1.4, '#dff2fa'); b.up('pk_cup', 0, 0.3, 0, 1.8, 2.6, 1.8, '#dff2fa', { m: 'glass', a: 0.4 });
    b.up('pk_taper', 0, 0.44, 0, 1.64, 2.3, 1.64, o.col, { r: [PI, 0, 0] }); b.up('pk_swirl', 0, 2.6, 0, 1.7, 1.2, 1.7, '#fff8ea');
    b.up('sph', 0, 3.6, 0, 0.44, 0.44, 0.44, '#e8283a'); b.rod([0.4, 2.4, -0.2], [0.9, 4.7, -0.4], 0.24, '#e8433a');
  });
  prop('saucepan', [4.8, 2.6, 3], 'food kitchen', { col: '#e8433a', lid: 1 }, function (b, o) {
    b.up('cyl', -0.6, 0, 0, 2.8, 1.8, 2.8, o.col); b.add('pk_band', -0.6, 1.8, 0, 3, 0.2, 3, '#d5dae2', { m: 'metal' });
    if (o.lid) {
      b.up('hemi', -0.6, 1.84, 0, 2.8, 0.4, 2.8, '#d5dae2', { m: 'metal' }); b.up('sph', -0.6, 2.16, 0, 0.5, 0.44, 0.5, C.INK);
    } else b.up('cyl', -0.6, 1.56, 0, 2.6, 0.3, 2.6, '#ffb02e');
    b.rod([0.7, 1.5, 0], [2.7, 1.7, 0], 0.36, C.INK, { t: 'rbox' }); b.mark('steam', -0.6, 2.4, 0);
  });
  prop('fryingPan', [5.3, 1.1, 3.2], 'food kitchen', { col: '#3a4152', egg: 1 }, function (b, o) {
    b.up('pk_taper', -0.9, 0, 0, 3.2, 0.6, 3.2, o.col, { r: [PI, 0, 0] }); b.up('cyl', -0.9, 0.5, 0, 2.7, 0.14, 2.7, shade(o.col, -0.35));
    b.add('pk_band', -0.9, 0.62, 0, 3.24, 0.2, 3.24, shade(o.col, 0.2)); b.rod([0.6, 0.5, 0], [2.8, 0.8, 0], 0.44, '#8a5230', { t: 'rbox', d: 0.3 });
    if (o.egg) b.put('friedEgg', -0.9, 0.62, 0, { k: 0.8 }); b.mark('top', -0.9, 0.66, 0);
  });
  prop('whisk', [5.4, 1.3, 1.3], 'food kitchen small', { stand: 0 }, function (b, o) {
    onEnd(b, o, 5.4, 0.68, function () {
      b.up('cyl', 0, 0, 0, 0.5, 2.3, 0.5, '#e8433a'); b.up('cyl', 0, 2.2, 0, 0.4, 0.4, 0.4, '#d5dae2', { m: 'metal' });
      [0, 1, 2, 3].forEach(function (i) {
        b.push(0, 3.9, 0, 0, i * PI / 4, 0); b.add('pk_band', 0, 0, 0, 1.34, 0.1, 3, '#d5dae2', { r: [HALF, 0, 0], m: 'metal' }); b.pop();
      });
    });
  });
  prop('rollingPin', [6, 1.2, 1.2], 'food kitchen small', { col: '#d9a05a' }, function (b, o) {
    b.add('cyl', 0, 0.6, 0, 1.2, 3.8, 1.2, o.col, { r: [0, 0, HALF] });
    [-1, 1].forEach(function (s) { b.add('pk_pill', s * 2.4, 0.6, 0, 0.5, 1.2, 0.5, '#e8433a', { r: [0, 0, HALF] }); });
  });
  prop('choppingBoard', [5, 0.9, 3.2], 'food kitchen flat', { col: '#d9a868' }, function (b, o) {
    b.box(0, 0, 0, 5, 0.36, 3.2, o.col, { t: 'rbox' }); b.up('cyl', 2, 0.32, 0, 0.6, 0.08, 0.6, shade(o.col, -0.4));
    each(4, function (i) { b.add('cyl', -1.7 + i * 0.4, 0.6, 0.6, 0.6, 0.12, 0.6, '#ff8a2a', { r: [0, 0, 0.9] }); });
    b.add('carrot', 0.6, 0.62, 0.6, 0.56, 1.8, 0.56, '#ff8a2a', { r: [0, 0, -HALF] });
    b.rod([-1.7, 0.48, -0.8], [0, 0.48, -0.9], 0.36, C.INK, { t: 'rbox', d: 0.24 });
    b.rod([0, 0.46, -0.9], [1.9, 0.46, -0.9], 0.1, '#d5dae2', { t: 'box', d: 0.7, m: 'metal' });
  });
  prop('toaster', [4, 3.5, 2.4], 'food kitchen', { col: any('#e8433a', '#52b6ea', '#ffd76a'), up: 1 }, function (b, o) {
    b.box(0, 0.2, 0, 3.8, 2.4, 2.4, o.col, { t: 'pk_plump' }); b.box(0, 0, 0, 3.6, 0.4, 2.2, C.INK);
    [-0.5, 0.5].forEach(function (z) {
      b.box(0, 2.46, z, 2.7, 0.2, 0.5, C.INK); if (o.up) b.box(0, 1.8, z, 2.2, 1.7, 0.36, '#c98a48', { t: 'pk_plump' });
    });
    b.box(1.94, 1.4, 0, 0.3, 0.44, 0.6, C.INK); b.add('cyl', 1.9, 0.8, 0, 0.6, 0.2, 0.6, '#ffffff', { r: [0, 0, HALF] });
    b.box(0, 0.9, 1.18, 2.8, 0.2, 0.1, shade(o.col, 0.4));
  });
  prop('kettle', [3.4, 4.1, 2.8], 'food kitchen', { col: '#52b6ea' }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 2.8, 2.4, 2.8, o.col); b.up('hemi', 0, 2.36, 0, 1.9, 0.5, 1.9, shade(o.col, -0.1));
    b.up('sph', 0, 2.76, 0, 0.44, 0.44, 0.44, C.INK); b.rod([0.9, 1, 0], [1.9, 2.1, 0], 0.5, o.col, { t: 'pk_taper' });
    b.add('arch', 0, 2.7, 0, 2.5, 2.8, 0.34, C.INK); b.mark('steam', 1.95, 2.3, 0);
  });
  prop('mixer', [2.6, 4.6, 4.2], 'food kitchen', { col: '#ff9ec7' }, function (b, o) {
    b.box(0, 0, 0, 2.6, 0.6, 4, o.col, { t: 'rbox' }); b.box(0, 0.5, -1.4, 1.4, 3, 1.1, o.col, { t: 'rbox' });
    b.box(0, 3.2, 0.2, 1.7, 1.4, 4, o.col, { t: 'pk_plump' }); b.up('pk_cup', 0, 0.6, 0.8, 2.4, 1.7, 2.4, '#d5dae2', { m: 'metal' });
    b.up('cyl', 0, 1.7, 0.8, 2.1, 0.2, 2.1, '#fff3dc');
    b.mover('beater', 0, 3.3, 0.8, { spin: 9 }, function () {
      b.up('cyl', 0, -1, 0, 0.24, 1.1, 0.24, C.STEEL); b.add('torus', 0, -1.5, 0, 1.2, 0.6, 0.9, C.STEEL, { r: [HALF, 0, 0] });
    });
    b.add('sph', 0.9, 3.9, -0.4, 0.4, 0.5, 0.5, '#ffffff');
  });
  prop('fridge', [4.8, 9.8, 4.1], 'kitchen home furniture', { col: any('#ffffff', '#ff9a8a', '#a8dcd0', '#ffe08a'), open: 0 }, function (b, o) {
    b.box(0, 0.2, -0.2, 4.8, 9.6, 3.4, o.col, { t: 'rbox' }); b.box(0, 0, -0.2, 4.4, 0.4, 3.2, C.INK);
    if (o.open) {                               // somebody has eaten the good bits
      b.box(0, 0.7, 1.46, 4.2, 5.5, 0.2, '#f4fbff', { glow: 0.7 }); b.mark('light', 0, 4, 2, { col: '#f4fbff' });
      [2.4, 4.2].forEach(function (y) { b.box(0, y, 1.6, 4.1, 0.16, 0.6, '#c3d4de'); });
      b.box(-1.2, 0.9, 1.7, 1.5, 1.1, 0.5, '#8fca45', { t: 'rbox' }); b.box(0.9, 0.9, 1.7, 1.7, 1.1, 0.5, '#ff9f2e', { t: 'rbox' });
      b.up('cyl', -1.4, 2.56, 1.66, 0.6, 1.2, 0.5, '#ffffff'); b.up('sph', 0, 2.56, 1.7, 0.9, 0.9, 0.7, '#e8433a');
      b.up('pk_trap', 1.3, 2.56, 1.66, 1.1, 0.8, 0.5, '#ffd23f');
      b.up('cyl', 0.9, 4.36, 1.66, 0.6, 1.4, 0.5, '#42a04b');
    }
    // two doors, the big one on its hinge
    b.box(0, 6.6, 1.72, 4.7, 3, 0.5, o.col, { t: 'rbox' }); b.box(-1.8, 7, 2.02, 0.26, 1.9, 0.36, '#d5dae2', { m: 'metal' });
    b.add('star', -0.4, 7.9, 1.98, 0.6, 0.57, 0.12, '#ffb02e'); b.box(0.8, 8.8, 1.94, 1.8, 0.3, 0.1, '#d5dae2', { m: 'metal' });
    b.up('cyl', 2.2, 0.9, 1.52, 0.36, 5.1, 0.36, '#a5b0be'); b.push(2.35, 0.5, 1.48, 0, o.open ? 1.9 : 0, 0);
    b.box(-2.35, 0, 0.24, 4.7, 5.9, 0.5, o.col, { t: 'rbox' });
    b.box(-4.15, 2.9, 0.54, 0.26, 2.4, 0.36, '#d5dae2', { m: 'metal' }); b.box(-1.75, 3.9, 0.48, 1.4, 1.2, 0.1, '#fff6c8', { r: [0, 0, 0.08] });
    b.add('heart', -1.15, 4.9, 0.54, 0.5, 0.48, 0.12, '#e8433a'); b.pop();
  });
  prop('oven', [5.4, 7, 4.5], 'kitchen home furniture food', { col: any('#ffffff', '#3a4152', '#e8433a'), lit: 1 }, function (b, o) {
    var g = o.lit ? 1 : 0; b.box(0, 0.2, 0, 5.2, 5, 4, o.col); b.box(0, 0, 0, 4.8, 0.3, 3.6, C.INK); b.box(0, 5.1, 0, 5.4, 0.3, 4.2, '#4a5262');
    [[-1.2, -0.9], [1.2, -0.9], [-1.2, 0.9], [1.2, 0.9]].forEach(function (q, i) {
      b.up('cyl', q[0], 5.34, q[1], 1.5, 0.14, 1.5, i === 2 && o.lit ? '#ff6a2a' : C.INK, { glow: i === 2 ? g : 0 });
    });
    b.box(0, 5.4, -1.9, 5.4, 1.6, 0.4, o.col); b.sign('12:30', 0, 5.8, -1.66, 1.6, 0.8, 0.1, C.INK, '#7af0a0', { glow: g * 0.8 });
    each(4, function (i) { b.add('cyl', -1.8 + i * 1.2, 4.6, 2.04, 0.56, 0.3, 0.56, i % 2 ? '#d5dae2' : C.INK, { r: [HALF, 0, 0] }); });
    b.box(0, 0.9, 2, 4.4, 3, 0.16, shade(o.col, -0.12)); b.box(0, 1.3, 2.06, 3.2, 1.8, 0.16, o.lit ? '#ffb347' : '#2a2f3a', { glow: g });
    b.add('cyl', 0, 3.6, 2.3, 0.24, 3.8, 0.24, '#d5dae2', { r: [0, 0, HALF], m: 'metal' });
    [-1.6, 1.6].forEach(function (x) { b.box(x, 3.5, 2.18, 0.2, 0.2, 0.3, '#a5b0be'); }); b.mark('top', 0, 5.4, 0);
    b.mark('light', 0, 2, 2.4, { col: '#ffb347' });
  });
  prop('counter', [8.2, 5.4, 4.1], 'kitchen home furniture', { len: 8, col: '#fff3dc', top: '#8a5a3a' }, function (b, o) {
    b.box(0, 0, -0.1, o.len - 0.2, 0.5, 3.2, shade(o.col, -0.5)); b.box(0, 0.4, 0, o.len, 4.6, 3.6, o.col);
    b.box(0, 5, 0.05, o.len + 0.2, 0.4, 4, o.top); var n = max(1, Math.round(o.len / 2.7)), w = o.len / n;
    for (var i = 0; i < n; i++) {
      var x = -o.len / 2 + (i + 0.5) * w; b.box(x, 0.8, 1.8, w - 0.4, 2.6, 0.14, shade(o.col, -0.07));
      b.box(x, 3.7, 1.8, w - 0.4, 1, 0.14, shade(o.col, -0.07)); b.add('sph', x, 4.2, 1.96, 0.3, 0.3, 0.3, C.GOLD);
      b.add('sph', x + w * 0.3, 2.8, 1.96, 0.3, 0.3, 0.3, C.GOLD);
    }
    b.mark('top', 0, 5.4, 0);
  });
  prop('sink', [6, 7.4, 4], 'kitchen home furniture water', { col: '#ffffff' }, function (b, o) {
    b.box(0, 0, 0, 5.4, 4.6, 3.4, '#a9d3d0');
    [-1.3, 1.3].forEach(function (x) { b.box(x, 0.6, 1.7, 2.3, 3.4, 0.12, '#c3e4e0'); b.add('sph', x * 0.3, 2.6, 1.82, 0.26, 0.26, 0.26, C.GOLD); });
    b.box(0, 4.6, 0, 6, 0.9, 4, o.col, { t: 'rbox' }); b.box(0, 5.42, 0.3, 4.2, 0.12, 2.6, '#8ad0f0');
    b.up('cyl', 0, 5.4, -1.4, 0.36, 1.7, 0.36, '#d5dae2', { m: 'metal' });
    b.add('arch', 0, 7.05, -0.8, 1.2, 0.7, 0.4, '#d5dae2', { r: [0, HALF, 0], m: 'metal' });
    [-1, 1].forEach(function (x) { b.up('cyl', x, 5.4, -1.4, 0.5, 0.5, 0.5, x < 0 ? '#e8433a' : '#2f8fd0'); }); b.mark('water', 0, 6.7, -0.2);
  });
  prop('cloche', [4, 2.5, 3.9], 'food kitchen party', { col: '#dfe5ee', open: 0 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 4, 0.2, 4, o.col, { m: 'metal' }); if (o.open) b.put(['burger', 'cake', 'jelly', 'pie'], 0, 0.2, 0, { k: 0.7 });
    else { b.up('hemi', 0, 0.18, 0, 3.4, 1.9, 3.4, shade(o.col, 0.1), { m: 'metal' }); b.up('sph', 0, 2, 0, 0.5, 0.5, 0.5, C.GOLD, { m: 'metal' }); }
  });
  prop('chefHat', [2.5, 2.8, 2.5], 'food kitchen small', { col: '#ffffff' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.9, 1.2, 1.9, o.col);
    each(5, function (i, a) { b.add('sph', sin(a) * 0.56, 1.7, cos(a) * 0.56, 1.5, 1.5, 1.5, i % 2 ? o.col : shade(o.col, -0.05)); });
    b.add('sph', 0, 2, 0, 1.6, 1.5, 1.6, o.col);
  });
  prop('popcorn', [1.9, 2.9, 1.9], 'food small film fair', {}, function (b) {
    b.up('pk_taper', 0, 0, 0, 1.9, 2, 1.9, '#e8332f', { r: [PI, 0, 0], dec: 'xm_parachute', dw: 1 });
    b.add('star', 0, 1, 0.82, 0.8, 0.76, 0.14, '#ffd23f', { r: [0.14, 0, 0] });
    each(8, function (i, a) {
      var d = i ? 0.56 : 0; b.add('sph', sin(a) * d, 2.24 + (i ? 0 : 0.36), cos(a) * d, 0.72, 0.64, 0.72, i % 2 ? '#fff6d8' : '#ffe9a8');
    });
  });
  prop('honeyPot', [2.8, 4, 2.7], 'food small story', { text: 'HONEY', col: '#d9822e' }, function (b, o) {
    b.up('sph', 0, 0, 0, 2.8, 2.6, 2.8, o.col); b.up('cyl', 0, 2.2, 0, 2.1, 0.5, 2.1, shade(o.col, 0.15));
    b.up('cyl', 0, 2.6, 0, 1.76, 0.16, 1.76, '#ffc62e'); b.sign(o.text, 0, 0.9, 1.26, 1.5, 0.7, 0.24, '#fff6e2', '#5a3a28', { r: [-0.05, 0, 0] });
    [[0.7, 0.7, 0.9], [-0.5, 0.8, 1.3]].forEach(function (q) { b.add('pk_pill', q[0], 2.3, q[1], 0.36, q[2], 0.3, '#ffc62e'); });
    b.rod([0.1, 2.6, 0], [0.9, 4, -0.4], 0.16, C.PALEWOOD);
  });
  prop('eggBox', [6, 1.7, 2.8], 'food kitchen farm small', { col: '#a9b8a4' }, function (b, o) {
    b.box(0, 0, 0, 6, 0.9, 2.8, o.col, { t: 'rbox' });
    each(6, function (i) { b.up('egg', -1.9 + (i % 3) * 1.9, 0.44, i > 2 ? 0.64 : -0.64, 0.96, 1.26, 0.96, i % 4 === 1 ? '#f0cfa8' : '#fffaf0'); });
  });
  prop('tray', [4.5, 0.4, 3.3], 'food kitchen flat small', { col: '#c3cad4' }, function (b, o) {
    b.box(0, 0, 0, 4.4, 0.2, 3.2, o.col, { t: 'rbox', m: 'metal' });
    [-1, 1].forEach(function (s) {
      b.box(0, 0.06, s * 1.58, 4.4, 0.36, 0.14, shade(o.col, 0.15), { m: 'metal' });
      b.box(s * 2.18, 0.06, 0, 0.14, 0.36, 3.2, shade(o.col, 0.15), { m: 'metal' });
    });
    b.mark('top', 0, 0.2, 0);
  });
  prop('menuBoard', [4, 6.3, 2.8], 'food street sign small', { text: 'TODAY SOUP', col: '#2f3a3a' }, function (b, o) {
    [1, -1].forEach(function (s) {
      b.push(0, 0, s * 1.3, -s * 0.2, 0, 0); b.box(0, 0, 0, 4, 6.4, 0.2, C.WOOD); b.push(0, 0, s * 0.06, 0, s < 0 ? PI : 0, 0);
      b.sign(o.text, 0, 1, 0, 3.4, 4.8, 0.2, o.col, '#fff6e2'); b.pop(); b.pop();
    });
  });


  // =================================================================== on the stage
  prop('curtains', [24.2, 14.6, 3.5], 'theatre big', { col: '#c8283a', trim: C.GOLD, open: 1, w: 22, h: 14 }, function (b, o) {
    var w = o.w, h = o.h; b.add('cyl', 0, h, 0, 0.6, w + 0.8, 0.6, o.trim, { r: [0, 0, HALF], m: 'metal' });
    [-1, 1].forEach(function (s) {
      b.add('sph', s * (w / 2 + 0.5), h, 0, 1.2, 1.2, 1.2, o.trim, { m: 'metal' });
      if (o.open) {
        b.up('pk_tieback', s * w * 0.26, 0, 0.1, w * 0.48, h, 2.6, s > 0 ? shade(o.col, -0.06) : o.col, { r: [0, s > 0 ? PI : 0, 0] });
        b.add('torus', s * w * 0.435, h * 0.3, 0.1, w * 0.15, 1.8, 1.8, o.trim); b.add('cone', s * w * 0.4, h * 0.22, 0.9, 0.7, 1.4, 0.7, o.trim);
      } else b.up('pk_drape', s * w * 0.249, 0, 0, w * 0.505, h, 2.4, s > 0 ? shade(o.col, -0.05) : o.col);
    });
    each(4, function (i) { b.up('pk_swag', (i - 1.5) * w / 4, h - 2.6, 1.5, w / 4 + 0.1, 3, 1.6, shade(o.col, i % 2 ? 0.1 : 0.04)); });
  });
  prop('proscenium', [28.6, 22.7, 5.1], 'theatre landmark big gate', { col: '#e8c46a', col2: '#8a2f4a', lit: 0 }, function (b, o) {
    [-1, 1].forEach(function (s) {
      b.box(s * 12, 0, 0, 4, 1.4, 5, shade(o.col, -0.15)); b.box(s * 12, 1.4, 0, 3, 14.6, 3.6, o.col2);
      b.up('pk_flute', s * 12, 1.4, 1.7, 1.7, 14, 1.7, o.col); b.box(s * 12, 15.4, 0, 4, 1.2, 5, o.col);
    });
    b.box(0, 16.6, 0, 28, 2.6, 4, o.col2); b.box(0, 16.4, 0.2, 28.4, 0.6, 4.7, o.col); b.box(0, 19.1, 0.2, 28.6, 0.7, 4.8, o.col);
    b.up('pk_half', 0, 19.7, 0, 9, 3, 2.6, o.col); b.up('pk_half', 0, 19.8, 0.1, 7.6, 2.4, 2.7, o.col2);
    b.add('mask', -1.1, 20.9, 1.6, 2.4, 1.7, 0.3, '#fff6e2', { r: [0, 0, 0.12] });
    b.add('mask', 1.3, 20.8, 1.56, 2.2, 1.6, 0.3, '#ffd76a', { r: [0, 0, -0.12] });
    each(11, function (i) { b.add('sph', -11 + i * 2.2, 17.9, 2.1, 0.7, 0.7, 0.4, '#fff3b0', { glow: o.lit ? 1 : 0.2 }); });
    b.box(0, 0, 0, 20.2, 1.2, 4.8, '#6a3f2e'); b.box(0, 1.1, 0, 20.2, 0.24, 4.94, C.PALEWOOD);
  });
  prop('stage', [22.4, 2.2, 14.4], 'theatre party music flat big', { col: '#7a3a4a', w: 22, d: 14, h: 2.2, lit: 0 }, function (b, o) {
    b.box(0, 0, 0, o.w, o.h - 0.3, o.d, o.col); b.box(0, o.h - 0.3, 0, o.w + 0.4, 0.3, o.d + 0.4, C.PALEWOOD, { st: 1 });
    var n = max(2, Math.round(o.w / 2.4));
    each(n, function (i) {
      b.add('sph', -o.w / 2 + (i + 0.5) * o.w / n, o.h * 0.42, o.d / 2 + 0.04, 0.66, 0.66, 0.4, '#fff3b0', { glow: o.lit ? 1 : 0.2 });
    });
    b.mark('top', 0, o.h, 0);
  });
  prop('paintedFlat', [12.1, 11.9, 2.9], 'theatre film', { kind: any('tree', 'house', 'castle', 'hills') }, function (b, o) {
    var k = o.kind; b.push(0, 0, 1.1);
    if (k === 'tree') {
      b.box(0, 0, 0, 1.8, 5, 0.22, '#8a5a36');
      [[0, 8.6, 7.6], [-2.6, 6.6, 5], [2.6, 6.8, 5.2]].forEach(function (q, i) {
        b.add('cyl', q[0], q[1], i * 0.1, q[2], 0.3, q[2], i ? '#5cb84c' : '#4aa650', { r: [HALF, 0, 0] });
      });
      [[-1.4, 9.4], [1.2, 7.4], [-2.8, 6.2], [2.9, 7.6]].forEach(function (q) {
        b.add('cyl', q[0], q[1], 0.2, 0.9, 0.44, 0.9, '#e8433a', { r: [HALF, 0, 0] });
      });
    } else if (k === 'house') {
      b.box(0, 0, 0, 7, 7, 0.3, '#ffd76a'); b.up('tri', 0, 6.9, 0.05, 9, 4.4, 0.3, '#e8433a'); b.box(0, 0, 0.12, 2, 4.2, 0.3, '#2f8fd0');
      [-2.2, 2.2].forEach(function (x) { b.box(x, 3.4, 0.12, 1.5, 1.7, 0.3, '#ffffff'); b.box(x, 3.6, 0.18, 1.1, 1.3, 0.3, '#8ad4f4'); });
    } else if (k === 'castle') {
      b.box(0, 0, 0, 8, 6, 0.3, '#b8b0d8');
      [-3.6, 3.6].forEach(function (x) { b.box(x, 0, 0.1, 2.6, 9, 0.3, '#a89fd0'); b.up('tri', x, 8.9, 0.1, 3.4, 3, 0.3, '#e8638a'); });
      each(3, function (i) { b.box(-1.6 + i * 1.6, 5.9, 0, 0.9, 0.9, 0.3, '#b8b0d8'); }); b.up('pk_portal', 0, 0, 0.12, 2.6, 3.8, 0.3, '#5a4a7a');
    } else {
      [[-1.6, 9, 8, '#7fc0e8'], [1.8, 8.4, 6, '#8fd07a'], [-1, 7, 4, '#5cb06a']].forEach(function (q, i) {
        b.up('pk_half', q[0], 0, i * 0.12, q[1], q[2], 0.3, q[3]);
      });
    }
    [-2, 2].forEach(function (x) {
      b.rod([x, 4.6, -0.2], [x, 0.1, -2.4], 0.26, C.PALEWOOD, { t: 'box' }); b.box(x, 0, -1.2, 0.3, 0.24, 2.6, C.PALEWOOD);
      b.box(x, 0, -0.26, 0.34, 4.8, 0.2, C.PALEWOOD);
    });
    b.pop();
  });
  prop('cardboardWave', [15.7, 4.4, 1.9], 'theatre paper sea', { col: '#3f9fe0', n: 4 }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 4, 1, 12);
    b.mover('waves', 0, 0, 0.4, { swing: 0 , bob: 0.16, rate: 0.35 }, function () {
      for (var i = 0; i < n; i++) b.up('pk_wave', (i - (n - 1) / 2) * 3.5, 0.16, 0, 3.58, 3.4, 0.24, o.col);
    });
    for (var i = 0; i < n; i++) { b.up('pk_wave', (i - (n - 1) / 2) * 3.5 + 1.2, 0.6, -0.3, 3.58, 3.8, 0.24, shade(o.col, 0.22)); }
    b.box(0, 0, -0.3, n * 3.5 + 1, 0.7, 0.3, shade(o.col, 0.22)); b.box(0, 0, 0.4, n * 3.5 + 1, 0.6, 0.5, shade(o.col, -0.2));
    [-0.4, 0.4].forEach(function (t) {
      b.box(t * n * 3.5, 0, -0.7, 0.4, 2.6, 0.24, C.PALEWOOD); b.box(t * n * 3.5, 0, -0.6, 0.4, 0.24, 1.4, C.PALEWOOD);
    });
  });
  prop('cardboardSun', [9.1, 12, 0.6], 'theatre paper sky story hang', { col: '#ffcf3a', len: 3 }, function (b, o) {
    [-1.4, 1.4].forEach(function (x) { b.rod([x, 0, 0], [x, -o.len - 1.4, 0], 0.08, '#d9bb80'); }); b.push(0, -o.len - 4.4, 0);
    b.add('cyl', 0, 0, -0.2, 6.6, 0.24, 6.6, '#ff9f2e', { r: [HALF, 0, 0] });
    each(12, function (i, a) { b.add('tri', sin(a) * 3.7, cos(a) * 3.7, -0.1, 1.6, 1.7, 0.24, i % 2 ? '#ff9f2e' : '#ffe27a', { r: [0, 0, -a] }); });
    b.add('cyl', 0, 0, 0.1, 6, 0.3, 6, o.col, { r: [HALF, 0, 0] }); b.add('box', 0, 0, 0.27, 4.7, 4.7, 0.04, o.col, { dec: 'pk_happy', a: -1 });
    b.pop();
  });
  prop('cardboardMoon', [7, 10.1, 0.4], 'theatre paper sky story hang night', { col: '#fff0b8', len: 3 }, function (b, o) {
    [-1.2, 1.2].forEach(function (x) { b.rod([x, 0, 0], [x, -o.len - 1, 0], 0.08, '#d9bb80'); }); b.push(0, -o.len - 3.6, 0);
    b.add('cyl', 0, 0, 0, 7, 0.3, 7, o.col, { r: [HALF, 0, 0] });
    [[1.9, 2, 1], [-2.3, -1.4, 0.8], [2.2, -1.9, 0.6]].forEach(function (q) {
      b.add('cyl', q[0], q[1], 0.1, q[2], 0.2, q[2], shade(o.col, -0.12), { r: [HALF, 0, 0] });
    });
    b.add('box', 0, 0, 0.25, 4.7, 4.7, 0.04, o.col, { dec: 'pk_sleepy', a: -1 }); b.pop();
  });
  prop('cardboardStar', [3.4, 6.5, 0.4], 'theatre paper sky story hang night', { col: '#ffe27a', len: 3.4 }, function (b, o) {
    b.rod([0, 0, 0], [0, -o.len, 0], 0.07, '#d9bb80'); b.add('star', 0, -o.len - 1.5, 0, 3.4, 3.24, 0.3, o.col);
    b.add('star', 0, -o.len - 1.5, 0.1, 2.6, 2.48, 0.3, shade(o.col, 0.35));
  });
  prop('ropePulley', [5.1, 11.4, 3], 'theatre rope', { load: 'sandbag' }, function (b, o) {
    b.box(0, 0, -0.6, 4.4, 0.4, 3, C.WOOD); b.box(-1.6, 0.3, -0.8, 0.6, 11, 0.6, C.WOOD); b.box(0, 10.8, -0.4, 4.4, 0.6, 0.7, C.WOOD);
    b.rod([-1.6, 8.6, -0.7], [0.4, 10.9, -0.5], 0.4, C.WOOD, { t: 'box' });
    b.add('cyl', 1.2, 9.9, 0, 1.5, 0.4, 1.5, C.GOLD, { r: [HALF, 0, 0], m: 'metal' }); b.box(1.2, 9.9, -0.3, 0.3, 1.1, 0.2, C.IRON);
    b.box(1.2, 9.9, 0.26, 0.3, 1.1, 0.12, C.IRON); b.rod([1.9, 9.9, 0], [1.9, 4.4, 0], 0.18, '#e0c48a');
    b.rod([0.5, 9.9, 0], [-1.2, 2.4, 0], 0.18, '#e0c48a'); b.box(-1.6, 2, -0.3, 1.1, 0.3, 0.7, C.IRON);
    each(3, function (i) { b.add('torus', -1.5, 2.1 - i * 0.2, 0.05, 1 - i * 0.1, 0.8, 1 - i * 0.1, '#e0c48a', { r: [HALF - 0.2, 0, 0] }); });
    if (o.load) b.put(o.load, 1.9, 1.9, 0, { k: 0.8 });
  });
  prop('sandbag', [2.5, 3.4, 1.9], 'theatre film small', { col: '#c9a870' }, function (b, o) {
    b.up('pk_plump', 0, 0, 0, 2.5, 2.3, 1.9, o.col); b.up('cyl', 0, 2.1, 0, 0.9, 0.5, 0.9, shade(o.col, -0.2));
    b.up('pk_taper', 0, 2.5, 0, 1.4, 0.5, 1.1, o.col, { r: [PI, 0, 0] }); b.add('torus', 0, 3, 0, 0.8, 0.8, 0.8, '#e0c48a', { r: [HALF, 0, 0] });
    b.add('box', 0, 1.1, 0.94, 1.1, 0.24, 0.1, shade(o.col, -0.3));
  });
  prop('trapdoor', [6.4, 4.9, 6.4], 'theatre flat', { col: C.PALEWOOD, open: 1 }, function (b, o) {
    b.box(0, 0, 0, 6.4, 0.24, 6.4, shade(o.col, -0.3)); b.box(0, 0.06, 0, 5, 0.24, 5, o.open ? '#1f1820' : o.col);
    if (o.open) {
      b.push(0, 0.26, -2.5, -1.15, 0, 0); b.box(0, 0, 2.5, 5, 0.3, 5, o.col, { dec: 'planks', dw: 1 });
      b.add('torus', 0, 0.4, 4.3, 0.9, 0.7, 0.9, C.IRON); b.pop();
      [0, 1, 2].forEach(function (i) { b.box(0, 0.28, 1.9 - i, 1.9, 0.07, 0.3, shade(o.col, -0.4 - i * 0.12)); });
    } else {
      b.add('torus', 0, 0.36, 1.6, 0.9, 0.7, 0.9, C.IRON); [-1.8, 1.8].forEach(function (x) { b.box(x, 0.3, -2.3, 0.6, 0.12, 0.9, C.IRON); });
    }
  });
  prop('footlights', [14, 1.7, 1.6], 'theatre light', { n: 7, lit: 1, col: C.GOLD }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 7, 1, 14), w = n * 2; b.box(0, 0, 0, w, 0.5, 1.6, '#5a3a34');
    for (var i = 0; i < n; i++) {
      var x = (i - (n - 1) / 2) * 2; b.up('fan', x, 0.4, 0.5, 1.8, 1.3, 0.3, o.col, { r: [0.12, 0, 0] });
      b.add('sph', x, 0.8, -0.1, 0.7, 0.7, 0.7, '#fff3b8', { glow: o.lit ? 1 : 0.1 });
    }
    b.mark('light', 0, 1, -0.4, { col: '#fff3b8' });
  });
  prop('theatreSeats', [12.6, 5.2, 3], 'theatre film furniture', { col: '#c8283a', n: 4 }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 4, 1, 10);
    for (var i = 0; i < n; i++) {
      var x = (i - (n - 1) / 2) * 3; b.box(x, 1.3, 0.2, 2.3, 0.7, 2.3, o.col, { t: 'rbox' }); b.push(x, 1.6, -0.9, -0.12, 0, 0);
      b.box(0, 0, 0, 2.4, 3.6, 0.6, o.col, { t: 'pk_plump' }); b.box(0, 0.4, -0.3, 2, 2.6, 0.2, '#7a3a34'); b.pop(); b.mark('seat', x, 2, 0.3);
    }
    for (i = 0; i <= n; i++) { x = (i - n / 2) * 3; b.box(x, 0, 0, 0.4, 2.8, 2, '#5a3a34'); b.box(x, 2.7, 0.2, 0.6, 0.3, 2.2, C.GOLD); }
  });
  prop('balconyBox', [10, 13, 7.5], 'theatre building', { col: '#8a2f4a', trim: C.GOLD }, function (b, o) {
    b.push(0, 0, 1.4); b.box(0, 0, -2.6, 10, 13, 0.8, shade(o.col, -0.15)); b.up('pk_portal', 0, 4.6, -2.1, 7, 7.6, 0.4, '#3a1f2a');
    b.up('cyl', 0, 3.6, -2.2, 9, 1, 7.4, o.trim); b.up('cyl', 0, 4.4, -2.2, 8.7, 2.4, 7.1, o.col); b.up('cyl', 0, 6.7, -2.2, 9.1, 0.5, 7.5, o.trim);
    b.up('pk_taper', 0, 1.6, -2.2, 8, 2.1, 6.4, shade(o.col, -0.1), { r: [PI, 0, 0] });
    each(5, function (i) {
      var a = (i - 2) * 0.55; b.add('sph', sin(a) * 4.36, 5.5, -2.2 + cos(a) * 3.56, 0.7, 0.7, 0.4, o.trim, { r: [0, a, 0] });
    });
    [-1, 1].forEach(function (s) { b.up('pk_tieback', s * 2.2, 6.6, -1.5, 2.6, 5.4, 1.2, '#c8283a', { r: [0, s > 0 ? PI : 0, 0] }); });
    b.mark('seat', 0, 6, -1); b.pop();
  });
  prop('spotlightBeam', [8, 16.5, 8], 'theatre light hang', { col: '#fff6c8', len: 15, w: 8 }, function (b, o) {
    b.add('cyl', 0, -0.7, 0, 2, 1.4, 2, C.INK); b.add('cyl', 0, -1.42, 0, 1.6, 0.16, 1.6, o.col, { glow: 1 });
    b.up('cone', 0, -1.5 - o.len, 0, o.w, o.len + 1.4, o.w, o.col, { a: 0.2, glow: 1 });
    b.up('cone', 0, -1.5 - o.len, 0, o.w * 0.66, o.len + 1.4, o.w * 0.66, o.col, { a: 0.2, glow: 1 }); b.mark('light', 0, -1.6, 0, { col: o.col });
  });
  prop('puppetTheatre', [8.8, 13.2, 4.3], 'theatre toy story', { col: '#e8433a', col2: '#ffd23f', text: 'PUPPETS' }, function (b, o) {
    b.box(0, 0, 0, 8, 5.4, 3.4, o.col, { dec: 'xm_parachute', dw: 1 }); [-3.6, 3.6].forEach(function (x) { b.box(x, 5.4, 0, 0.9, 5, 3.4, o.col); });
    b.box(0, 5.2, 0.3, 8.6, 0.5, 4.2, o.col2); b.box(0, 5.4, -1.5, 6.6, 5, 0.3, '#8ad4f4'); b.up('pk_half', 0, 5.7, -1.3, 5, 1.6, 0.16, '#5cb86a');
    b.box(0, 10.2, 0, 8.6, 1.4, 3.8, o.col); b.sign(o.text, 0, 10.3, 1.8, 6, 1.1, 0.3, '#fff6e2', '#c8202c');
    b.up('tri', 0, 11.5, 1, 8.8, 1.7, 0.5, o.col2);
    [-1, 1].forEach(function (s) { b.up('pk_tieback', s * 2.2, 5.7, 1.2, 2.2, 4.6, 1, '#8a5bd0', { r: [0, s > 0 ? PI : 0, 0] }); });
    b.put('puppet', -1, 5.5, 0.3, { k: 0.62, col: '#ffb02e' }); b.put('puppet', 1.2, 5.5, 0.3, { k: 0.62, col: '#52b6ea', crown: 1 });
  });
  prop('puppet', [3.4, 5.4, 2], 'theatre toy friendly small', { col: any('#e8433a', '#52b6ea', '#8fca45', '#ffb02e'), skin: '#ffdf9a', crown: 0 },
      function (b, o) {
    b.up('pk_taper', 0, 0, 0, 2.2, 2.4, 1.8, o.col);
    [-1, 1].forEach(function (s) {
      b.rod([s * 0.4, 1.7, 0], [s * 1.4, 2.1, 0.5], 0.56, o.col, { t: 'pk_pill' }); b.add('sph', s * 1.45, 2.14, 0.5, 0.56, 0.56, 0.56, o.skin);
    });
    b.add('ruffle', 0, 2.44, 0, 1.6, 0.4, 1.6, '#ffffff'); b.up('sph', 0, 2.3, 0, 1.8, 1.7, 1.7, o.skin);
    b.face(0, 3.24, 0.82, 1.4, { cheek: '#ff9a8a', round: 0.88 }); b.add('sph', 0, 3.12, 0.94, 0.3, 0.26, 0.3, '#f08a6a');
    if (o.crown) b.up('spikecrown', 0, 3.7, 0, 1.3, 0.8, 1.3, C.GOLD, { m: 'metal' });
    else {
      b.up('hemi', 0, 3.4, -0.06, 1.86, 0.7, 1.76, '#8a5230'); b.up('cone', 0, 3.8, 0, 1.5, 1.4, 1.5, shade(o.col, 0.25));
      b.up('sph', 0, 5, 0, 0.44, 0.44, 0.44, '#ffffff');
    }
  });
  prop('marionette', [4.4, 10.2, 2.2], 'theatre toy friendly hang', { col: any('#e8433a', '#52b6ea', '#8fca45') }, function (b, o) {
    b.box(0, -0.4, 0, 4.4, 0.4, 0.5, C.WOOD); b.box(0, -0.38, 0, 0.5, 0.36, 2, C.WOOD);
    b.mover('puppet', 0, -0.4, 0, { swing: 0.08, rate: 0.4, axis: 'z' }, function () {
      [[-1.9, -7.1, 0.2], [1.9, -6.5, 0.2], [0, -4.4, 0]].forEach(function (q) { b.rod([q[0] * 0.98, 0, 0], [q[0], q[1], q[2]], 0.05, '#e8ecf2'); });
      b.box(0, -7.8, 0, 1.6, 2, 1, o.col, { t: 'rbox' }); b.box(0, -5.6, 0, 1.4, 1.3, 1.2, '#f0c890', { t: 'pk_plump' });
      b.face(0, -4.94, 0.6, 1.1, { cheek: '#ff9a8a' }); b.add('cone', 0, -5, 0.8, 0.26, 0.6, 0.26, '#e0a868', { r: [HALF, 0, 0] });
      b.up('cone', 0, -4.4, 0, 1.4, 1, 1.4, o.col);
      [[-1, -6.1, -1.9, -7.1], [1, -6.1, 1.9, -6.5]].forEach(function (q) {
        b.rod([q[0] * 0.7, q[1], 0], [q[2], q[3], 0.2], 0.34, '#f0c890'); b.add('sph', q[2], q[3], 0.2, 0.56, 0.56, 0.56, '#ffffff');
      });
      [-0.44, 0.44].forEach(function (x, i) {
        b.rod([x, -7.7, 0], [x * 1.2, -9.4, i * 0.4], 0.36, '#f0c890'); b.box(x * 1.2, -9.8, i * 0.4 + 0.2, 0.7, 0.5, 1.1, '#5a3a28', { t: 'rbox' });
      });
    });
  });
  prop('propTrunk', [5.9, 6.4, 4.4], 'theatre box treasure', { col: '#8a5230', text: 'PROPS' }, function (b, o) {
    b.box(0, 0, 0, 5.8, 2.8, 3.6, o.col); [-2.7, 2.7].forEach(function (x) { b.box(x, 0, 0, 0.5, 2.86, 3.72, C.GOLD); });
    b.sign(o.text, 0, 0.8, 1.76, 2.8, 1.2, 0.16, '#fff3dc', '#5a3a28'); b.push(0, 2.8, -1.8, -1.1, 0, 0);
    b.box(0, 0, 1.8, 5.8, 0.8, 3.6, shade(o.col, 0.1)); [-2.7, 2.7].forEach(function (x) { b.box(x, -0.03, 1.8, 0.5, 0.86, 3.72, C.GOLD); }); b.pop();
    b.up('sph', -1.4, 2, 0.2, 1.8, 1.8, 1.8, '#ffd23f'); b.up('cone', 0.4, 2.4, 0.6, 1.5, 2.2, 1.5, '#8a5bd0', { r: [0.3, 0, -0.3] });
    b.add('mask', 1.6, 3.1, 1, 2, 1.4, 0.2, '#ff7fae', { r: [-0.4, 0, -0.2] });
    b.rod([1.2, 2, -0.4], [2.4, 4.8, -0.8], 0.2, '#d5dae2', { t: 'box', m: 'metal' }); b.box(0, 2.3, 0, 5, 0.4, 3, '#c8283a');
  });
  prop('masks', [8, 4.4, 1.1], 'theatre sign giant', { col: '#ffd76a', col2: '#fff6ea' }, function (b, o) {
    [[-1.6, 0.1, o.col, 1], [1.7, -0.08, o.col2, 0]].forEach(function (q, i) {
      b.push(q[0], 2.2 - i * 0.1, i * -0.4, 0, 0, q[1]); b.add('shield', 0, 0, 0, 3.8, 4.2, 0.6, q[2]);
      [-0.8, 0.8].forEach(function (x) { b.add('arch', x, 0.6, 0.3, 1.1, 0.6, 0.2, '#5a3a4a', { r: [0, 0, q[3] ? 0 : (x > 0 ? -0.3 : 0.3)] }); });
      b.add('arch', 0, q[3] ? -0.7 : -0.8, 0.3, 1.7, 0.9, 0.24, '#5a3a4a', { r: [0, 0, q[3] ? PI : 0] }); b.pop();
    });
    [[-3.4, '#e8433a'], [3.5, '#52b6ea']].forEach(function (q) {
      b.add('ribbon', q[0], 1.8, -0.3, 0.6, 3.2, 0.1, q[1], { r: [0, 0, q[0] * 0.05] });
    });
  });

  // ===================================================================== the band
  prop('drum', [3.6, 3.2, 3.6], 'music small', { col: any('#e8433a', '#2f8fd0', '#42a04b'), sticks: 1 }, function (b, o) {
    b.up('cyl', 0, 0.1, 0, 3.4, 2.3, 3.4, o.col); [0, 2.2].forEach(function (y) { b.up('cyl', 0, y, 0, 3.6, 0.4, 3.6, C.GOLD, { m: 'metal' }); });
    b.up('cyl', 0, 2.34, 0, 3.2, 0.32, 3.2, '#fff8ea');
    each(8, function (i, a) {
      b.rod([sin(a) * 1.74, 0.3, cos(a) * 1.74], [sin(a + 0.39) * 1.74, 2.2, cos(a + 0.39) * 1.74], 0.1, '#fff3dc');
      b.rod([sin(a + 0.39) * 1.74, 2.2, cos(a + 0.39) * 1.74], [sin(a + 0.785) * 1.74, 0.3, cos(a + 0.785) * 1.74], 0.1, '#fff3dc');
    });
    if (o.sticks) [-0.5, 0.5].forEach(function (x) {
      b.rod([x * 1.6, 2.75, 1.5], [-x * 0.6, 2.95, -1.2], 0.18, C.PALEWOOD); b.add('sph', -x * 0.6, 2.98, -1.2, 0.36, 0.36, 0.36, C.PALEWOOD);
    });
    b.mark('top', 0, 2.66, 0);
  });
  prop('bassDrum', [6.3, 6.5, 2.9], 'music', { col: '#2f5fb8', text: 'BOOM' }, function (b, o) {
    b.push(0, 3.2, 0); b.add('cyl', 0, 0, 0, 6, 2.6, 6, o.col, { r: [HALF, 0, 0] });
    [-1.2, 1.2].forEach(function (z) { b.add('pk_band', 0, 0, z, 6.3, 0.5, 6.3, C.GOLD, { r: [HALF, 0, 0], m: 'metal' }); });
    b.add('cyl', 0, 0, 0, 5.6, 2.7, 5.6, '#fff8ea', { r: [HALF, 0, 0] }); b.sign(o.text, 0, -0.8, 1.32, 3.6, 1.6, 0.12, '#fff8ea', o.col); b.pop();
    [-1, 1].forEach(function (s) {
      b.rod([s * 2, 0.6, 0], [s * 2.7, 0, 0.8], 0.24, C.STEEL); b.rod([s * 2, 0.6, 0], [s * 2.7, 0, -0.8], 0.24, C.STEEL);
    });
  });
  prop('drumKit', [12.4, 8.2, 6.4], 'music party', { col: '#e8433a' }, function (b, o) {
    b.put('bassDrum', 0, 0, 0.4, { k: 0.72, col: o.col, text: 'KIT' });
    [[-1.4, 5, 0.2, 2, -0.2], [1.4, 5, 0.2, 2.2, 0.2]].forEach(function (q) {
      b.push(q[0], q[1], q[2], 0.3, 0, q[4]); b.add('cyl', 0, 0, 0, q[3], 1.4, q[3], o.col);
      b.add('cyl', 0, 0.62, 0, q[3] + 0.1, 0.24, q[3] + 0.1, '#fff8ea'); b.pop(); b.rod([q[0] * 0.5, 4.2, 0.4], [q[0], 4.6, 0.2], 0.2, C.STEEL);
    });
    [[-3.6, 0, -0.6, 2.6, 2.8], [3.6, 0, -0.4, 2.8, 3.4]].forEach(function (q) {
      b.up('cyl', q[0], q[4] - 1.8, q[2], q[3], 1.8, q[3], o.col); b.up('cyl', q[0], q[4] - 0.1, q[2], q[3] + 0.1, 0.2, q[3] + 0.1, '#fff8ea');
      each(3, function (i, a) {
        b.rod([q[0] + sin(a) * q[3] * 0.45, q[4] - 1, q[2] + cos(a) * q[3] * 0.45], [q[0] + sin(a) * q[3] * 0.56, 0, q[2] + cos(a) * q[3] * 0.56],
            0.16, C.STEEL);
      });
    });
    [[-4.6, 7, 1.2, 3.2, 0.2], [4.6, 7.6, 1, 3.4, -0.2], [-5, 4.4, -1.6, 2.4, 0]].forEach(function (q) {
      b.up('cyl', q[0], 0, q[2], 0.16, q[1], 0.16, C.STEEL);
      each(3, function (i, a) { b.rod([q[0], 0.7, q[2]], [q[0] + sin(a) * 0.8, 0, q[2] + cos(a) * 0.8], 0.12, C.STEEL); });
      b.add('sph', q[0], q[1], q[2], q[3], 0.3, q[3], C.GOLD, { r: [0.2, 0, q[4]], m: 'metal' });
    });
    b.up('cyl', 0, 2, -2.8, 1.8, 0.5, 1.8, C.INK); b.up('cyl', 0, 0, -2.8, 0.3, 2, 0.3, C.STEEL); b.mark('seat', 0, 2.5, -2.8);
  });
  prop('bongos', [3.9, 2.5, 2], 'music small', { col: '#d9822e' }, function (b, o) {
    [[-1, 1.9, 2.4], [1, 1.6, 2.1]].forEach(function (q) {
      b.up('pk_taper', q[0], 0, 0, q[1], q[2], q[1], o.col, { r: [PI, 0, 0] });
      b.up('cyl', q[0], q[2] - 0.3, 0, q[1] + 0.1, 0.24, q[1] + 0.1, '#d5dae2', { m: 'metal' });
      b.up('cyl', q[0], q[2] - 0.1, 0, q[1], 0.18, q[1], '#fff3dc');
    });
    b.box(0, 1, 0, 0.8, 0.6, 0.6, C.DARKWOOD);
  });
  prop('tuba', [4.6, 8.4, 4.6], 'music', { col: C.GOLD }, function (b, o) {
    var c = o.col, m = { m: 'metal' }; b.up('trumpet', 0, 4, 0, 4.6, 4.4, 4.6, c, m); b.up('pk_pill', 0, 1.2, 0, 1.4, 4, 1.4, c, m);
    b.add('torus', 0, 1.6, 0, 3.4, 4.4, 3.2, c, { r: [HALF, 0, 0], m: 'metal' }); b.rod([0.1, 2.9, 0], [-0.1, 2.9, 1], 0.44, c, m);
    b.add('cyl', -0.1, 2.7, 1, 0.3, 1.7, 0.3, c, { r: [0, 0, HALF], m: 'metal' }); b.up('cyl', 1.4, 1.6, 0.1, 0.7, 3, 0.7, c, m);
    b.add('torus', 0.8, 3.7, 0.1, 1.9, 2, 1.9, c, { r: [HALF, 0, 0], m: 'metal' });
    [-0.5, 0, 0.5].forEach(function (x) {
      b.up('cyl', x - 0.1, 2.4, 1, 0.4, 1.5, 0.4, shade(c, 0.2), m); b.up('cyl', x - 0.1, 3.8, 1, 0.3, 0.3, 0.3, '#ffffff');
    });
    b.rod([-0.6, 3.2, 0.4], [-1.9, 4.5, 1.3], 0.3, c, m); b.add('cyl', -2, 4.6, 1.38, 0.6, 0.3, 0.6, '#d5dae2', { r: [0.7, 0, 0.7], m: 'metal' });
  });
  prop('trumpet', [7.1, 2.4, 2], 'music small', { col: C.GOLD }, function (b, o) {
    var c = o.col, m = { m: 'metal' }; b.push(0, 1, 0); b.add('trumpet', 1.4, 0.4, 0, 2, 4, 2, c, { r: [0, 0, -HALF], m: 'metal' });
    b.rod([-0.6, 0.4, 0], [-3.4, 0.4, 0], 0.26, c, m); b.add('cyl', -3.5, 0.4, 0, 0.6, 0.3, 0.6, shade(c, 0.2), { r: [0, 0, HALF], m: 'metal' });
    b.rod([-1.8, -0.7, 0], [1.4, -0.7, 0], 0.26, c, m);
    [[-1.8, 1], [1.4, -1]].forEach(function (q) { b.add('arch', q[0], -0.15, 0, 1.2, 0.6, 0.26, c, { r: [0, 0, q[1] * HALF], m: 'metal' }); });
    [-0.7, 0, 0.7].forEach(function (x) {
      b.up('cyl', x, -1, 0, 0.4, 1.8, 0.4, shade(c, 0.15), m); b.up('cyl', x, 0.8, 0, 0.3, 0.4, 0.3, '#ffffff');
    });
    b.pop();
  });
  prop('piano', [8.6, 9.5, 10.5], 'music furniture landmark', { col: '#2a2d3a', open: 1 }, function (b, o) {
    b.push(0, 3.2, -0.6); b.box(0, 0, 3, 8.4, 1.6, 2.6, o.col); b.box(-1.9, 0, -1.2, 4.6, 1.6, 6.4, o.col); b.box(2, 0, 0.6, 4.4, 1.6, 3, o.col);
    b.up('cyl', 0.4, 0, -2.4, 4.4, 1.6, 4.4, o.col); b.box(-0.6, 1.58, -0.2, 6.6, 0.1, 5, C.GOLD);
    if (o.open) {
      b.push(-4.2, 1.6, 0, 0, 0, 0.62); b.box(3.9, 0, 0.2, 7.8, 0.24, 6.6, o.col); b.pop(); b.rod([2.6, 1.6, 1.6], [1.2, 5.4, 1.6], 0.16, C.STEEL);
    }
    b.box(0, 0.6, 5, 8.4, 0.4, 1.7, o.col); b.box(0, 0.96, 5, 7.4, 0.2, 1.5, '#fffaf0'); b.push(0, 1.17, 5, -HALF, 0, 0);
    b.add('box', 0, 0, 0, 7.3, 1.44, 0.04, '#fffaf0', { dec: 'keys' }); b.pop();
    [-4, 4].forEach(function (x) { b.box(x, 0.6, 5, 0.5, 1, 1.8, o.col); }); b.box(0, 1.6, 3.6, 4, 1.6, 0.2, o.col, { r: [-0.2, 0, 0] });
    b.box(0, 1.8, 3.72, 2.6, 1.3, 0.1, PAPER, { r: [-0.2, 0, 0], dec: 'pk_tune' }); b.pop();
    [[-3.6, 3.4], [3.6, 3.4], [-1.2, -3.8]].forEach(function (q) {
      b.up('pk_taper', q[0], 0, q[1], 0.6, 3.3, 0.6, o.col, { r: [PI, 0, 0] }); b.up('sph', q[0], 0, q[1], 0.5, 0.5, 0.5, C.GOLD);
    });
  });
  prop('uprightPiano', [9, 7.4, 4.3], 'music furniture home old', { col: '#8a5230' }, function (b, o) {
    b.box(0, 0, -1, 8.6, 7, 2.4, o.col); b.box(0, 7, -1, 9, 0.4, 2.8, shade(o.col, 0.12)); b.box(0, 2.8, 0.9, 8.6, 0.7, 2, o.col);
    b.box(0, 3.5, 0.95, 7.6, 0.2, 1.4, '#fffaf0'); b.push(0, 3.72, 0.95, -HALF, 0, 0);
    b.add('box', 0, 0, 0, 7.6, 1.4, 0.03, '#fffaf0', { dec: 'keys' }); b.pop();
    [-4, 4].forEach(function (x) { b.box(x * 0.985, 0, 1.5, 0.6, 2.9, 0.6, shade(o.col, -0.12)); b.box(x, 3.4, 0.9, 0.6, 0.5, 2, o.col); });
    b.box(0, 4.6, 0.24, 3.4, 1.7, 0.12, PAPER, { r: [-0.14, 0, 0], dec: 'pk_tune' }); b.box(0, 4.4, 0.36, 3.8, 0.2, 0.4, o.col);
    [-2.6, 2.6].forEach(function (x) { b.box(x, 0.8, 0.22, 2.2, 1.6, 0.1, shade(o.col, 0.14)); });
    [-0.4, 0.4].forEach(function (x) { b.box(x, 0.2, 0.5, 0.36, 0.14, 0.9, C.GOLD, { m: 'metal' }); });
  });
  prop('xylophone', [8.4, 3.3, 4.6], 'music toy', { cols: ['#e8433a', '#ff9f2e', '#ffd23f', '#8fca45', '#42b8a0', '#52b6ea', '#6a7af0', '#b07af0'],
      n: 8 }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 8, 3, 14), w = 8.4 / n;
    [-1, 1].forEach(function (s) {
      b.rod([-4.2, 2.2, s * 1.7], [4.2, 2.2, s * 1], 0.4, C.WOOD, { t: 'box' }); b.box(-4, 0, s * 1.6, 0.4, 2.2, 0.4, C.WOOD);
      b.box(4, 0, s * 0.9, 0.4, 2.2, 0.4, C.WOOD);
    });
    for (var i = 0; i < n; i++) {
      var L = 4.6 - i * 2 / n; b.box(-4.2 + (i + 0.5) * w, 2.4, 0, w * 0.82, 0.3, L, o.cols[i % o.cols.length] || '#e8433a', { t: 'rbox' });
      [-1, 1].forEach(function (s) { b.up('cyl', -4.2 + (i + 0.5) * w, 2.66, s * L * 0.36, 0.2, 0.1, 0.2, '#ffffff'); });
    }
    b.rod([-1, 2.8, 1.6], [1.6, 2.98, -0.6], 0.14, C.PALEWOOD); b.add('sph', 1.7, 2.99, -0.7, 0.6, 0.6, 0.6, '#e8433a');
  });
  prop('cymbals', [3.3, 4.1, 4], 'music small', { col: C.GOLD }, function (b, o) {
    [-1, 1].forEach(function (s) {
      b.push(s * 0.52, 2.04, 0, 0, 0, s * 0.24); b.add('sph', 0, 0, 0, 0.4, 4.2, 4.2, o.col, { m: 'metal' });
      b.add('sph', s * 0.2, 0, 0, 0.7, 1.4, 1.4, shade(o.col, 0.15), { m: 'metal' });
      b.add('torus', s * 0.62, 0, 0, 1.1, 0.9, 0.9, '#8a5230', { r: [HALF, 0, 0] }); b.pop();
    });
  });
  prop('musicStand', [3.4, 6.5, 2.2], 'music theatre', { col: '#3a4152' }, function (b, o) {
    each(3, function (i, a) { b.rod([0, 0.8, 0], [sin(a) * 1.4, 0, cos(a) * 1.4], 0.18, o.col); }); b.up('cyl', 0, 0.6, 0, 0.2, 3.6, 0.2, o.col);
    b.push(0, 4.1, 0.1, -0.35, 0, 0); b.box(0, 0, 0, 3.4, 2.4, 0.12, o.col); b.box(0, -0.05, 0.24, 3.4, 0.14, 0.5, o.col);
    [-0.78, 0.78].forEach(function (x) { b.box(x, 0.1, 0.1, 1.5, 2, 0.06, PAPER, { dec: 'pk_tune' }); }); b.pop();
  });
  prop('metronome', [6, 11, 5.3], 'music giant toy', { col: '#a8623a' }, function (b, o) {
    b.up('pk_trap', 0, 0.6, 0, 5.4, 9.6, 4.4, o.col); b.box(0, 0, 0, 6, 0.7, 5, shade(o.col, -0.25));
    b.up('pk_trap', 0, 1.2, 0.24, 3.8, 8, 4.4, '#fff3dc'); each(7, function (i) { b.box(0, 3 + i * 0.8, 2.26 - i * 0.045, 1.2, 0.12, 0.2, C.INK); });
    b.up('pk_pyr', 0, 10.18, 0, 4.4, 0.8, 3.6, shade(o.col, -0.25));
    b.mover('arm', 0, 1.8, 2.5, { swing: 0.42, rate: 0.5, phase: 0, axis: 'z' }, function () {
      b.box(0, 0, 0, 0.24, 7.8, 0.14, '#d5dae2', { m: 'metal' }); b.up('pk_trap', 0, 5, 0.04, 1.4, 1.1, 0.5, C.GOLD, { m: 'metal' });
    });
    b.add('cyl', 0, 1.8, 2.46, 0.7, 0.3, 0.7, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
  });
  prop('gramophone', [5.1, 8.2, 5], 'music old home', { col: '#8a5230', horn: '#e8b23a' }, function (b, o) {
    b.box(0, 0, 0, 4, 1.7, 4, o.col); b.box(0, 1.6, 0, 4.4, 0.3, 4.4, shade(o.col, 0.14));
    b.mover('record', 0, 1.9, 0.2, { spin: 2.6 }, function () {
      b.up('cyl', 0, 0, 0, 3.4, 0.2, 3.4, C.INK); b.up('cyl', 0, 0.06, 0, 1.2, 0.2, 1.2, '#e8433a'); b.box(0.36, 0.2, 0, 0.36, 0.1, 0.16, '#fff3dc');
    });
    b.rod([0, 1.7, -1.8], [0, 4, -2], 0.4, C.GOLD, { m: 'metal' }); b.rod([0, 4, -2], [0, 2.4, -0.4], 0.24, C.GOLD, { m: 'metal' });
    b.push(0, 3.9, -1.9, 0.95, 0, 0); b.up('trumpet', 0, 0, 0, 4.6, 4.2, 4.6, o.horn, { m: 'metal' }); b.pop();
    b.rod([2, 0.9, 0], [2.7, 0.9, 0], 0.2, C.STEEL); b.rod([2.7, 0.9, 0], [2.7, 1.7, 0], 0.2, C.STEEL); b.mark('light', 0, 6, 1);
  });
  prop('recordPlayer', [5.2, 5.2, 4.2], 'music home party', { col: any('#ff8a7a', '#52b6ea', '#ffd76a') }, function (b, o) {
    b.box(0, 0.2, 0, 5.2, 1.2, 4.2, o.col, { t: 'rbox' });
    [[-2, -1.6], [2, -1.6], [-2, 1.6], [2, 1.6]].forEach(function (q) { b.up('cyl', q[0], 0, q[1], 0.6, 0.3, 0.6, C.INK); });
    b.mover('record', -0.6, 1.4, 0, { spin: 3.4 }, function () {
      b.up('cyl', 0, 0, 0, 3.4, 0.16, 3.4, C.INK); b.up('cyl', 0, 0.05, 0, 1.2, 0.16, 1.2, '#ffd23f');
      b.box(0.36, 0.17, 0, 0.36, 0.08, 0.16, '#e8433a');
    });
    b.up('cyl', 1.9, 1.36, -1.3, 0.8, 0.4, 0.8, '#d5dae2', { m: 'metal' }); b.rod([1.9, 1.8, -1.3], [1, 1.8, 0.8], 0.16, '#d5dae2', { m: 'metal' });
    b.up('cyl', 1.9, 1.36, 1.2, 0.6, 0.24, 0.6, '#ffffff'); b.push(0, 1.4, -2, -1.2, 0, 0);
    b.box(0, 0, 2, 5, 0.16, 4, '#cfeefa', { m: 'glass', a: 0.45 }); b.pop();
  });
  prop('boombox', [6.7, 6, 2.2], 'music party street', { col: any('#ff5fa0', '#ffb81f', '#23a69a', '#5a6af0') }, function (b, o) {
    b.box(0, 0, 0, 6.2, 3.6, 1.9, o.col, { t: 'rbox' });
    [-1.9, 1.9].forEach(function (x) {
      b.add('cyl', x, 1.5, 0.86, 2.1, 0.4, 2.1, '#d5dae2', { r: [HALF, 0, 0], m: 'metal' });
      b.add('cyl', x, 1.5, 0.94, 1.7, 0.4, 1.7, C.INK, { r: [HALF, 0, 0] }); b.add('sph', x, 1.5, 1.1, 0.8, 0.8, 0.3, shade(o.col, 0.2));
    });
    b.box(0, 0.7, 0.9, 1.5, 1.2, 0.2, C.INK);
    [-0.34, 0.34].forEach(function (x) { b.add('cyl', x, 1.3, 1, 0.44, 0.1, 0.44, '#ffffff', { r: [HALF, 0, 0] }); });
    b.box(0, 2.3, 0.9, 1.5, 0.5, 0.2, '#8af0c0', { glow: 0.8 });
    each(5, function (i) { b.box(-0.9 + i * 0.45, 3.56, 0, 0.34, 0.2, 0.6, i === 2 ? '#ff5a4a' : '#ffffff'); });
    b.add('arch', 0, 3.6, 0, 4.6, 1, 0.3, C.INK).p = b.point(0, 3.96, 0); b.rod([2.6, 3.5, -0.6], [3.6, 6, -0.6], 0.1, '#d5dae2');
  });
  function guitarish(b, c, top, s, h) {
    b.up('pk_fiddle', 0, 0, 0, s, s * 1.3, 0.7, c); b.add('cyl', 0, s * 0.72, 0.36, s * 0.28, 0.1, s * 0.28, C.INK, { r: [HALF, 0, 0] });
    b.box(0, s * 0.36, 0.38, s * 0.34, 0.24, 0.16, C.DARKWOOD); b.box(0, s * 1.18, 0.19, 0.46, h, 0.4, C.DARKWOOD);
    b.box(0, s * 1.18 + h, 0.1, 0.8, 1.2, 0.3, top); each(5, function (i) { b.box(0, s * 1.36 + i * h * 0.17, 0.4, 0.46, 0.08, 0.06, '#d5dae2'); });
    [-0.12, 0, 0.12].forEach(function (x) { b.box(x, s * 0.42, 0.46, 0.03, s * 0.76 + h, 0.03, '#ffffff'); });
    [-1, 1].forEach(function (d) {
      each(3, function (i) { b.add('sph', d * 0.52, s * 1.18 + h + 0.24 + i * 0.36, 0.1, 0.24, 0.2, 0.2, '#d5dae2', { m: 'metal' }); });
    });
  }
  prop('guitar', [3.6, 9.5, 1.2], 'music home', { col: '#e0a050' }, function (b, o) {
    b.push(0, 0, 0, -0.08, 0, 0); guitarish(b, o.col, '#8a5230', 3.6, 4); b.pop();
  });
  prop('electricGuitar', [3.6, 9.3, 1.1], 'music party', { col: any('#e8433a', '#2f8fd0', '#8a5bd0', '#ffb81f') }, function (b, o) {
    b.push(0, 0, 0, -0.08, 0, 0); b.up('pk_fiddle', 0, 0, 0, 3.6, 3.6, 0.5, o.col);
    [-1, 1].forEach(function (s) { b.add('horn', s * 1.05, 3.6, 0, 1, 1.5, 0.5, o.col, { r: [0, s > 0 ? PI : 0, 0] }); });
    b.add('shield', 0.1, 1.9, 0.26, 2, 2.3, 0.1, '#ffffff'); [1.4, 2.4].forEach(function (y) { b.box(0, y, 0.26, 1.1, 0.4, 0.2, C.INK); });
    b.box(0, 0.8, 0.28, 0.9, 0.3, 0.2, '#d5dae2', { m: 'metal' }); b.box(0, 3, 0.16, 0.44, 5, 0.36, C.PALEWOOD);
    each(6, function (i) { b.box(0, 3.5 + i * 0.7, 0.36, 0.44, 0.08, 0.06, '#8f98a6'); });
    b.box(0.12, 7.9, 0.12, 0.8, 1.4, 0.22, o.col, { r: [0, 0, -0.12] });
    each(4, function (i) { b.add('sph', -0.34 + i * 0.03, 8.1 + i * 0.32, 0.1, 0.22, 0.2, 0.2, '#d5dae2', { m: 'metal' }); });
    [-0.11, 0, 0.11].forEach(function (x) { b.box(x, 0.9, 0.42, 0.03, 7, 0.03, '#ffffff'); }); b.pop();
  });
  prop('violin', [2.4, 6.1, 1.1], 'music small', { col: '#b8622e' }, function (b, o) {
    b.push(0, 0, 0, -0.08, 0, 0); b.up('pk_fiddle', 0, 0.3, 0, 2.2, 3.3, 0.5, o.col); b.box(0, 2.8, 0.24, 0.3, 2.6, 0.24, C.INK);
    b.add('hook', 0, 5.7, 0.1, 0.5, 0.7, 0.3, o.col, { r: [0, HALF, 0] }); b.box(0, 1, 0.3, 0.7, 0.3, 0.2, C.PALEWOOD);
    [-0.5, 0.5].forEach(function (x) { b.box(x, 1.2, 0.26, 0.08, 0.8, 0.06, C.INK, { r: [0, 0, x * 0.3] }); });
    b.up('cyl', 0, 0, 0, 0.14, 0.5, 0.14, C.INK); b.rod([1.3, 0.04, 0.4], [1, 6, 0.2], 0.1, '#8a5230'); b.pop();
  });
  prop('harp', [5.2, 9.9, 2.2], 'music old story', { col: C.GOLD }, function (b, o) {
    b.box(0, 0, 0, 5, 0.7, 2.2, o.col, { m: 'metal' }); b.up('pk_flute', 2.2, 0.7, 0, 0.7, 8.4, 0.7, o.col);
    b.rod([-2, 0.6, 0], [-1.4, 7.6, 0], 1, o.col, { t: 'rbox' });
    wire(b, [[-1.4, 7.5, 0], [-0.8, 8.2, 0], [0, 8, 0], [1, 8.2, 0], [2.2, 9.2, 0]], 0.6, o.col);
    b.up('sph', 2.2, 8.9, 0, 1, 1, 1, o.col, { m: 'metal' });
    each(8, function (i) { var x = -1.3 + i * 0.42; b.rod([x, 0.7, 0], [x, 8 - abs(i - 3) * 0.02, 0], 0.05, i % 3 ? '#fffaf0' : '#e8433a'); });
  });
  prop('bigBell', [4.8, 6.4, 3.1], 'music church old', { col: C.GOLD }, function (b, o) {
    [-2, 2].forEach(function (x) { b.box(x, 0, 0, 0.6, 6, 0.8, C.WOOD); b.box(x, 0, 0, 0.8, 0.5, 3, C.WOOD); });
    b.box(0, 5.8, 0, 4.8, 0.6, 0.9, C.WOOD);
    b.mover('bell', 0, 5.8, 0, { swing: 0.35, rate: 0.5, axis: 'x' }, function () {
      b.add('handbell', 0, -1.76, 0, 3, 3.6, 3, o.col, { m: 'metal' });
      b.add('pk_band', 0, -3.2, 0, 3.1, 0.24, 3.1, shade(o.col, -0.2), { m: 'metal' }); b.add('sph', 0, -3.7, 0, 0.8, 0.8, 0.8, C.IRON);
    });
  });
  prop('musicNote', [3.3, 5.4, 0.9], 'music giant sign', { col: any('#8a5bd0', '#ff5fa0', '#2f8fd0', '#23262e'), two: 0 }, function (b, o) {
    function note(x) { b.add('sph', x - 0.2, 0.7, 0, 1.9, 1.4, 0.9, o.col, { r: [0, 0, 0.35] }); b.box(x + 0.54, 0.8, 0, 0.34, 4.6, 0.5, o.col); }
    if (o.two) {
      note(-1.4); note(1.4); b.box(0.56, 4.6, 0, 3.1, 0.9, 0.56, o.col);
    } else {
      note(-0.4); b.add('leaf', 0.96, 4.3, 0, 0.9, 2.4, 0.4, o.col, { r: [0, 0, 0.75] });
    }
  });
  prop('record', [6, 6, 0.5], 'music giant flat party', { col: '#e8433a', stand: 1 }, function (b, o) {
    if (o.stand) b.push(0, 3, 0); else b.push(0, 0.25, 0, -HALF, 0, 0); b.add('cyl', 0, 0, 0, 6, 0.3, 6, C.INK, { r: [HALF, 0, 0] });
    [5, 4.2, 3.4].forEach(function (d) { b.add('pk_band', 0, 0, 0, d, 0.38, d, '#4a4f60', { r: [HALF, 0, 0] }); });
    b.add('cyl', 0, 0, 0, 2.2, 0.42, 2.2, o.col, { r: [HALF, 0, 0] }); b.add('box', 0.6, 0.3, 0.22, 0.7, 0.16, 0.06, '#fff3dc');
    b.add('box', 0.6, 0, 0.22, 0.9, 0.12, 0.06, '#fff3dc'); b.add('cyl', 0, 0, 0, 0.4, 0.5, 0.4, C.INK, { r: [HALF, 0, 0] }); b.pop();
  });
  prop('cassette', [7, 4.4, 1], 'music giant party', { col: any('#52d0e8', '#ff5fa0', '#ffd23f') }, function (b, o) {
    b.box(0, 0, 0, 7, 4.4, 0.8, o.col, { t: 'rbox' }); b.box(0, 1.2, 0.36, 6, 2.6, 0.16, '#fff6e2'); b.box(0, 3, 0.4, 5.4, 0.3, 0.16, '#ff8a3a');
    b.box(0, 2.5, 0.4, 5.4, 0.3, 0.16, '#e8433a'); b.box(0, 1.4, 0.42, 3.6, 1, 0.16, C.INK);
    [-1.2, 1.2].forEach(function (x) { b.add('cog', x, 1.9, 0.52, 0.86, 0.86, 0.1, '#ffffff'); });
    b.up('pk_trap', 0, 0, 0.4, 4.6, 0.8, 0.4, shade(o.col, -0.2));
  });
  prop('headphones', [5.2, 5.5, 2.4], 'music giant party', { col: any('#ff5a4a', '#52b6ea', '#8a5bd0') }, function (b, o) {
    b.add('arch', 0, 3.9, 0, 5.2, 3.2, 0.9, C.INK); b.add('arch', 0, 3.96, 0, 4.6, 3, 1.1, o.col);
    [-1, 1].forEach(function (s) {
      b.rod([s * 2.2, 2.4, 0], [s * 2, 1.6, 0], 0.4, C.INK); b.add('cyl', s * 2.1, 1.25, 0, 2.4, 0.9, 2.4, o.col, { r: [0, 0, HALF] });
      b.add('torus', s * 1.6, 1.25, 0, 2.3, 2.6, 2.3, C.INK, { r: [0, 0, HALF] });
    });
  });
  prop('amp', [5, 5, 3], 'music party', { col: '#33384a', text: 'LOUD' }, function (b, o) {
    b.box(0, 0, 0, 5, 4.6, 2.8, o.col, { t: 'rbox' }); b.box(0, 0.4, 1.34, 4.4, 2.9, 0.16, '#6a7486', { dec: 'netting' });
    b.box(0, 3.5, 1.34, 4.4, 0.8, 0.16, C.GOLD);
    each(5, function (i) { b.add('cyl', -1.7 + i * 0.6, 3.9, 1.5, 0.4, 0.24, 0.4, C.INK, { r: [HALF, 0, 0] }); });
    b.add('sph', 1.7, 3.9, 1.44, 0.36, 0.36, 0.2, '#ff4438', { glow: 1 }); b.sign(o.text, 0, 1.4, 1.4, 2.4, 0.8, 0.16, o.col, '#ffffff');
    b.add('arch', 0, 4.7, 0, 2.2, 0.6, 0.3, C.INK);
  });
  prop('organPipes', [12.5, 14.8, 4.7], 'music church theatre landmark', { col: '#e8c46a', wood: '#7a4a30' }, function (b, o) {
    b.box(0, 0, 0, 12, 4.6, 3.6, o.wood); b.box(0, 4.5, 0.1, 12.4, 0.5, 4, shade(o.wood, 0.15));
    each(9, function (i) {
      var h = 5 + abs(i - 4) * 0.95, x = -4.8 + i * 1.2; b.up('cyl', x, 5, 0, 0.96, h, 0.96, o.col, { m: 'metal' });
      b.up('cone', x, 5, 0.1, 0.9, 0.9, 0.9, shade(o.col, -0.15)); b.box(x, 5.9, 0.4, 0.5, 0.36, 0.24, C.INK);
      b.up('cyl', x, 4.94 + h, 0, 0.7, 0.12, 0.7, C.INK);
    });
    b.box(0, 3, 2, 6.6, 0.3, 1.6, o.wood); b.push(0, 3.33, 2.05, -HALF, 0, 0); b.add('box', 0, 0, 0, 6, 1.2, 0.05, '#fffaf0', { dec: 'keys' });
    b.pop();
    [-5.8, 5.8].forEach(function (x) { b.box(x, 5, 0, 0.6, 9, 1.4, o.wood); b.up('sph', x, 13.9, 0, 0.9, 0.9, 0.9, C.GOLD, { m: 'metal' }); });
  });
  prop('tambourine', [3.4, 3.4, 0.8], 'music small', { col: '#e8433a' }, function (b, o) {
    b.push(0, 1.7, 0); b.add('pk_band', 0, 0, 0, 3.4, 0.8, 3.4, o.col, { r: [HALF, 0, 0] });
    b.add('cyl', 0, 0, 0.3, 3.1, 0.1, 3.1, '#fff6e2', { r: [HALF, 0, 0] });
    each(6, function (i, a) { b.add('cyl', sin(a) * 1.64, cos(a) * 1.64, 0, 0.6, 0.12, 0.6, C.GOLD, { r: [0, 0, -a], m: 'metal' }); }); b.pop();
  });
  prop('maracas', [3.5, 3.7, 1.3], 'music small party', { cols: ['#e8433a', '#42a04b'] }, function (b, o) {
    [-1, 1].forEach(function (s, i) {
      b.push(s * 0.5, 0, 0, 0, 0, -s * 0.2); b.up('pk_taper', 0, 0, 0, 0.5, 2.1, 0.5, C.PALEWOOD);
      b.up('sph', 0, 1.8, 0, 1.4, 1.9, 1.4, o.cols[i % o.cols.length] || '#e8433a', { dec: 'ea_zigzag', dw: 1 }); b.pop();
    });
  });


  // ====================================================================== the dig
  prop('amphora', [3.2, 6.1, 3.2], 'dig museum old', { col: '#d9763a', broken: 0 }, function (b, o) {
    var c = o.col; b.up('pk_taper', 0, 0, 0, 1.6, 0.6, 1.6, shade(c, -0.2)); b.up('sph', 0, 0.4, 0, 3.3, 4, 3.3, c, { dec: 'pk_greek', dw: 1 });
    b.up('cyl', 0, 4.1, 0, 1.3, 1.5, 1.3, c); b.add('pk_band', 0, 4.4, 0, 1.54, 0.3, 1.54, '#2a2024');
    if (o.broken) {
      b.up('pk_rock', 0, 5.2, 0, 1.4, 0.4, 1.4, c); b.up('pk_rock', 2, 0, 1, 1, 0.4, 0.8, c);
    } else {
      b.up('pk_taper', 0, 5.5, 0, 2, 0.5, 2, c, { r: [PI, 0, 0] }); b.up('cyl', 0, 5.96, 0, 1.6, 0.1, 1.6, '#2a2024');
      [-1, 1].forEach(function (s) { b.add('arch', s * 1.05, 4.5, 0, 2.2, 1, 0.36, c, { r: [0, 0, -s * HALF] }); });
    }
  });
  prop('pots', [5.8, 3.1, 2.8], 'dig old small', { cols: ['#d9763a', '#a8623a', '#c9a06a'] }, function (b, o) {
    [[-1.7, 0, 2.2, 2.6], [0.7, -0.5, 1.8, 3], [2.2, 0.6, 1.4, 1.6]].forEach(function (q, i) {
      var c = o.cols[i % o.cols.length] || '#d9763a'; b.up('sph', q[0], 0, q[1], q[2], q[3] * 0.86, q[2], c);
      b.up('pk_taper', q[0], q[3] * 0.72, q[1], q[2] * 0.7, q[3] * 0.3, q[2] * 0.7, c, { r: [PI, 0, 0] });
      b.up('cyl', q[0], q[3] * 1.02 - 0.04, q[1], q[2] * 0.52, 0.08, q[2] * 0.52, C.INK);
      b.add('pk_band', q[0], q[3] * 0.44, q[1], q[2] * 1.04, 0.24, q[2] * 1.04, shade(c, 0.4));
    });
  });
  prop('bust', [3.8, 7.7, 2.8], 'dig museum stone', { col: '#e9e4d8', hair: 1 }, function (b, o) {
    var c = o.col; b.box(0, 0, 0, 2.6, 2, 2.4, '#a8a29a'); b.box(0, 1.9, 0, 3, 0.4, 2.8, '#b9b4aa'); b.up('pk_trap', 0, 2.3, 0, 3.8, 1.9, 1.9, c);
    b.up('cyl', 0, 4, 0, 1, 0.7, 1, c); b.box(0, 4.5, 0.1, 2.1, 2.5, 2.1, c, { t: 'pk_plump' });
    b.box(0, 5.36, 1.12, 0.42, 0.7, 0.4, shade(c, 0.06), { t: 'rbox' });
    [-0.5, 0.5].forEach(function (x) { b.box(x, 5.9, 1.12, 0.5, 0.2, 0.14, shade(c, -0.25)); b.box(x * 2.2, 5.4, 0, 0.2, 0.6, 0.5, c); });
    b.box(0, 4.95, 1.12, 0.8, 0.16, 0.16, shade(c, -0.25));
    if (o.hair) {
      each(7, function (i) {
        b.add('sph', -0.9 + (i % 4) * 0.6 + (i > 3 ? 0.3 : 0), 6.9 + (i > 3 ? 0.4 : 0), 0.5 - (i > 3 ? 0.6 : 0), 0.86, 0.8, 0.9, shade(c, -0.06));
      });
      b.box(0, 6.36, 0.1, 2.24, 0.3, 2.24, C.GOLD, { t: 'pk_plump', m: 'metal' });
    }
  });
  prop('sarcophagus', [4.7, 11.2, 3.2], 'dig museum old story', { col: C.GOLD, col2: '#2f6fc0', lie: 0 }, function (b, o) {
    if (o.lie) b.push(0, 1.33, 5.6, -HALF, 0, 0); var c = o.col; b.box(0, 0, 0, 3.4, 1.4, 2.6, o.col2, { t: 'rbox' });
    b.box(0, 1.2, 0, 4.2, 6.6, 2.6, c, { t: 'rbox' }); b.box(0, 7, 0, 4.6, 4.2, 2.6, o.col2, { t: 'pk_plump' });
    [2, 3.2, 4.4].forEach(function (y) { b.box(0, y, 0, 4.26, 0.4, 2.66, o.col2, { t: 'rbox' }); });
    b.box(0, 7.3, 0.7, 2.6, 2.8, 1.6, '#f0c878', { t: 'pk_plump' }); b.face(0, 8.9, 1.5, 1.8, {});
    [-1.9, 1.9].forEach(function (x) { [6.4, 7.4, 8.4, 9.4].forEach(function (y) { b.box(x, y, 0.4, 0.86, 0.36, 2.2, c); }); });
    b.box(0, 6.4, 1.4, 0.5, 1.2, 0.5, o.col2); b.rod([-1.6, 5.2, 1.3], [0.6, 6.4, 1.6], 0.5, shade(c, 0.2), { t: 'rbox' });
    b.rod([1.6, 5.2, 1.3], [-0.6, 6.4, 1.6], 0.5, shade(c, 0.2), { t: 'rbox' }); b.rod([-0.6, 6.2, 1.7], [-1.2, 7.4, 1.7], 0.2, '#e8433a');
    b.rod([0.6, 6.2, 1.7], [1.2, 7.4, 1.7], 0.2, '#e8433a'); if (o.lie) b.pop();
  });
  prop('dinoSkeleton', [9, 12.4, 24.7], 'dig museum landmark big friendly', { col: '#f3ead2', base: 1 }, function (b, o) {
    var c = o.col, d = shade(c, -0.1), i, z, y; if (o.base) b.box(0, 0, -1, 9, 0.8, 22, '#8a7a6a'); b.push(0, o.base ? 0.7 : 0, 0);
    // tail to neck, one knuckle at a time
    for (i = 0; i < 15; i++) {
      z = -12 + i * 1.35; y = 5.2 + sin(i / 14 * PI * 0.9) * 1.6 + (i > 11 ? (i - 11) * 1.2 : 0);
      var w0 = (0.7 + min(i, 9) * 0.06) * (i % 2 ? 1.1 : 0.92);
      b.add('pk_soft', 0, y, z, w0, w0, i > 10 ? 2 : 1.44, i % 2 ? c : d, { r: [i > 10 ? -0.66 : 0, 0, 0] });
      if (i > 5 && i < 12) [-1, 1].forEach(function (s) {
        var w = 1.5 - abs(i - 8.5) * 0.12; b.add('arch', s * w * 0.5, y - 1.3, z, 3.4, w * 0.7, 0.34, c, { r: [0, 0, -s * HALF] });
      });
    }
    [-1, 1].forEach(function (s) {
      b.rod([s * 0.5, 6.4, -2.6], [s * 1.5, 3.6, -1.4], 0.7, c, { t: 'pk_pill' });
      b.rod([s * 1.5, 3.8, -1.4], [s * 1.5, 1.2, -2.6], 0.56, c, { t: 'pk_pill' });
      b.rod([s * 1.5, 1.4, -2.6], [s * 1.5, 0.1, -1.5], 0.5, c, { t: 'pk_pill' });
      [-0.4, 0, 0.4].forEach(function (t) { b.add('cone', s * 1.5 + t, 0.28, -1, 0.36, 1, 0.36, c, { r: [HALF, 0, 0] }); });
      b.rod([s * 0.4, 6.4, 3], [s * 1.2, 4.6, 4.4], 0.34, c, { t: 'pk_pill' });
      b.rod([s * 1.2, 4.7, 4.3], [s * 1.1, 5, 5.4], 0.28, c, { t: 'pk_pill' });
    });
    b.push(0, 9.86, 8.5, 0.1, 0, 0); b.box(0, 0, 0, 2.3, 1.7, 2.6, c, { t: 'rbox' }); b.box(0, 0, 2, 1.7, 1.1, 2.8, c, { t: 'rbox' });
    b.box(0, -1.2, 1.3, 1.6, 0.6, 3.6, d, { t: 'rbox' }); b.box(0, -0.9, -0.5, 1.4, 1.1, 0.7, d, { t: 'rbox' });
    [-1, 1].forEach(function (s) {
      b.add('sph', s * 1.1, 1, 0.5, 0.3, 0.9, 0.9, '#3a3038');
      each(4, function (k) { b.add('cone', s * 0.66, -0.2, 1 + k * 0.6, 0.3, 0.6, 0.3, '#ffffff', { r: [PI, 0, 0] }); });
    });
    b.pop(); [[0, -5], [0, 3]].forEach(function (q) { b.box(q[0], 0, q[1], 0.24, 6.5, 0.24, C.IRON); }); b.pop();
  });
  prop('dinoSkull', [4.3, 4.6, 6.4], 'dig museum friendly', { col: '#f3ead2' }, function (b, o) {
    var c = o.col; b.box(0, 1.6, -1, 4, 3, 3.6, c, { t: 'pk_plump' }); b.box(0, 1.6, 1.6, 3, 1.9, 4, c, { t: 'rbox' });
    b.box(0, 0, 0.8, 2.8, 0.9, 5, shade(c, -0.1), { t: 'rbox' }); b.box(0, 0.6, -1.4, 3, 1.4, 1.2, shade(c, -0.1));
    [-1, 1].forEach(function (s) {
      b.add('sph', s * 1.9, 3.4, -0.4, 0.5, 1.4, 1.4, '#3a3038'); b.add('sph', s * 0.6, 3.3, 3.4, 0.4, 0.3, 0.5, '#3a3038');
      each(5, function (i) { b.add('cone', s * 1.2, 1.3, 0.4 + i * 0.7, 0.44, 0.9, 0.44, '#ffffff', { r: [PI, 0, 0] }); });
    });
  });
  prop('dinoEggs', [7, 3.1, 6], 'dig nature story', { col: '#cfe0b8' }, function (b, o) {
    b.up('pk_mound', 0, 0, 0, 7, 1, 6, '#b08a5a');
    each(14, function (i, a) {
      b.rod([sin(a) * 2.2, 0.4, cos(a) * 1.8], [sin(a + 0.9) * 2.3, 0.56 + (i % 3) * 0.18, cos(a + 0.9) * 1.9], 0.2, i % 2 ? '#8a6238' : '#c9a06a');
    });
    [[-1, 0.2, 2.4, -0.15], [1, 0.4, 2.2, 0.2], [0, -0.9, 2.5, 0]].forEach(function (q, i) {
      b.up('egg', q[0], 0.6, q[1], 1.8, q[2], 1.8, shade(o.col, i * 0.12), { r: [0, 0, q[3]], dec: 'pk_dots', dw: 1 });
    });
  });
  prop('ammonite', [4.8, 4.9, 1.7], 'dig museum giant stone', { col: '#c99a62' }, function (b, o) {
    b.box(0, 0, -0.2, 4.6, 0.6, 1.6, '#8d929c', { t: 'rbox' }); b.up('pk_ammonite', 0, 0.4, 0, 4.8, 4.5, 1.4, o.col);
  });
  prop('fossilSlab', [7, 5.1, 1.7], 'dig museum stone', { col: '#d9c49a', kind: any('fish', 'leaf', 'shell') }, function (b, o) {
    b.push(0, 0, 0, -0.14, 0, 0); b.box(0, 0, 0, 7, 5, 0.9, o.col, { t: 'rbox' }); b.box(0, 0.4, 0.1, 6, 4.2, 0.8, shade(o.col, 0.14), { t: 'rbox' });
    var k = shade(o.col, -0.42);
    if (o.kind === 'leaf') {
      b.add('box', 0, 2.5, 0.5, 0.2, 3.6, 0.16, k, { r: [0, 0, 0.3] });
      each(5, function (i) {
        [-1, 1].forEach(function (s) {
          b.add('leaf', s * 0.7 - (i - 2) * 0.22, 2.5 + (i - 2) * 0.7, 0.52, 0.5, 1.4, 0.16, k, { r: [0, 0, 0.3 - s * 0.9] });
        });
      });
    } else if (o.kind === 'shell') {
      b.add('pk_ammonite', 0, 2.5, 0.5, 3.6, 3.4, 0.5, k);
    } else {
      b.rod([-1.6, 2.5, 0.54], [1.8, 2.5, 0.54], 0.2, k);
      each(6, function (i) { b.add('arch', -0.9 + i * 0.42, 2.5, 0.54, 1.7 - abs(i - 3) * 0.24, 0.3, 0.2, k, { r: [0, 0, HALF] }); });
      b.add('tri', -2.1, 2.5, 0.54, 1.5, 1, 0.16, k, { r: [0, 0, -HALF] }); b.add('sph', 2, 2.5, 0.54, 1.2, 1.1, 0.2, k);
      b.add('sph', 2.2, 2.7, 0.64, 0.3, 0.3, 0.1, o.col);
    }
    b.pop();
  });
  prop('stoneTablet', [4.8, 5.8, 1.9], 'dig museum stone old', { col: '#c9b890' }, function (b, o) {
    b.push(0, 0, 0, -0.12, 0, 0); b.up('pk_portal', 0, 0, 0, 4.8, 5.8, 0.9, o.col);
    b.add('box', 0, 2.7, 0.46, 3.8, 4, 0.06, o.col, { dec: 'pb_glyphs' }); b.up('pk_rock', 1.9, 0, 0.4, 0.9, 0.6, 0.8, shade(o.col, -0.1)); b.pop();
  });
  prop('mosaic', [12, 0.2, 12], 'dig ruin flat old', { col: '#e6d6ae' }, function (b, o) {
    b.box(0, 0, 0, 12, 0.14, 12, shade(o.col, -0.15)); b.push(0, 0.16, 0, -HALF, 0, 0);
    b.add('box', 0, 0, 0, 11, 11, 0.12, o.col, { dec: 'pk_mosaic' }); b.pop();
  });
  prop('treasurePile', [9, 5.4, 8], 'dig pirate treasure', { col: C.GOLD }, function (b, o) {
    b.up('pk_mound', 0, 0, 0, 9, 3.4, 8, shade(o.col, -0.1));
    each(26, function (i) {
      var a = i * 2.4, d = 0.9 + Math.sqrt(i / 26) * 3.1, y = 3.4 * Math.pow(0.5 + 0.5 * cos(min(1, d / 4.4) * PI), 0.85) + 0.05 + d * 0.03;
      b.add('cyl', sin(a) * d, y, cos(a) * d * 0.88, 0.95, 0.16, 0.95, i % 3 ? o.col : shade(o.col, 0.3),
          { r: [(0.5 + (i % 3) * 0.12) * cos(a), 0, -(0.5 + (i % 3) * 0.12) * sin(a)], m: 'metal' });
    });
    b.up('spikecrown', 0.3, 3.1, 0.2, 2, 1.3, 2, o.col, { r: [0.14, 0, -0.16], m: 'metal' });
    [[0.9, 3.5, 0.9, '#ff4a6a'], [-1.9, 1.9, 1.7, '#52d0e8'], [2.4, 1.3, 1.4, '#7ae08a'], [-0.6, 1.9, 2.2, '#c87aff']].forEach(function (q) {
      b.add('gem', q[0], q[1], q[2], 0.9, 0.7, 0.9, q[3], { r: [0.4, 0.3, 0.3], glow: 0.25 });
    });
    b.up('pk_cup', -1.5, 2.1, 0.2, 1.1, 1.4, 1.1, o.col, { r: [0.2, 0, 0.3], m: 'metal' });
    b.rod([2.6, 0.6, -0.4], [1.2, 4.6, -0.8], 0.36, '#d5dae2', { t: 'box', d: 0.12, m: 'metal' });
    b.rod([0.9, 4, -0.9], [2.2, 4.4, -0.7], 0.24, o.col, { t: 'box' }); b.rod([1.2, 4.5, -0.8], [0.9, 5.3, -0.9], 0.26, '#8a5230');
    b.mark('light', 0, 3.4, 0, { col: '#ffd84a' });
  });
  prop('goldIdol', [2.8, 4.8, 2.2], 'dig treasure museum friendly small', { col: C.GOLD }, function (b, o) {
    var m = { m: 'metal', t: 'rbox' }; b.box(0, 0, 0, 2.6, 0.7, 2.2, '#8a7a6a'); b.box(0, 0.7, 0, 2, 1.6, 1.5, o.col, m);
    [-1, 1].forEach(function (s) {
      b.box(s * 0.6, 0.7, 0.6, 0.6, 0.6, 1, o.col, m); b.rod([s * 1, 2.1, 0], [s * 0.4, 1.4, 0.9], 0.44, o.col, { t: 'rbox', m: 'metal' });
      b.box(s * 1.24, 2.8, 0, 0.3, 0.9, 0.7, o.col, m);
    });
    b.box(0, 2.2, 0, 2.1, 1.8, 1.7, o.col, { m: 'metal', t: 'pk_plump' }); b.face(0, 3.2, 0.84, 1.6, { ink: '#6a3f1a' });
    b.box(0, 3.9, 0, 1.7, 0.4, 1.4, o.col, m); b.add('gem', 0, 4.5, 0, 0.7, 0.6, 0.7, '#5ae08a', { glow: 0.4 });
  });
  prop('mineCart', [4.5, 4.3, 5.5], 'dig rail vehicle', { col: '#8a94a6', load: any('gold', 'coal', 'gems', '') }, function (b, o) {
    b.box(0, 0.7, 0, 3.4, 0.5, 4.6, C.IRON); b.up('pk_trap', 0, 1.1, 0, 4.4, 2.5, 5.4, o.col, { r: [PI, 0, 0] });
    [-1, 1].forEach(function (s) {
      b.box(s * 2.1, 3.4, 0, 0.34, 0.3, 5.5, C.IRON); b.box(0, 3.4, s * 2.6, 4.5, 0.3, 0.34, C.IRON);
      b.wheel(s * 1.5, 0.75, 1.5, 1.5, 0.4, { col: C.IRON, hub: '#a5b0be' }); b.wheel(s * 1.5, 0.75, -1.5, 1.5, 0.4, { col: C.IRON, hub: '#a5b0be' });
    });
    if (o.load) each(7, function (i) {
      var x = ((i * 3) % 4 - 1.5) * 0.8, z = -1.7 + i * 0.56;
      if (o.load === 'gems') b.add('gem', x, 3.7, z, 1.2, 1, 1.2, ['#ff4a6a', '#52d0e8', '#7ae08a', '#c87aff'][i % 4], { r: [i, i, 0], glow: 0.25 });
      else b.up('pk_rock', x, 3, z, 1.6, 1.3, 1.5, o.load === 'gold' ? (i % 2 ? C.GOLD : '#ffd76a') : (i % 2 ? '#2a2d36' : '#3a3e4a'),
          { r: [0, i, 0], m: o.load === 'gold' ? 'metal' : null });
    });
    else b.box(0, 1.3, 0, 3.6, 0.2, 4.6, shade(o.col, -0.4)); b.mark('seat', 0, 1.6, 0);
  });
  prop('oilLantern', [1.8, 3.4, 1.6], 'dig light camp small old', { col: '#c8433a', lit: 1 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.6, 0.5, 1.6, o.col);
    b.up('cask', 0, 0.44, 0, 1.4, 1.5, 1.4, o.lit ? '#ffe9a6' : '#dbeaf0', { m: 'glass', glow: o.lit ? 0.6 : 0, a: 0.7 });
    b.up('teardrop', 0, 0.6, 0, 0.5, 0.9, 0.5, '#ff9f2e', { glow: 1 }); b.up('pk_taper', 0, 1.9, 0, 1.6, 0.6, 1.6, o.col);
    b.up('cyl', 0, 2.44, 0, 0.6, 0.3, 0.6, o.col); each(4, function (i, a) { b.up('cyl', sin(a) * 0.74, 0.4, cos(a) * 0.74, 0.1, 1.6, 0.1, o.col); });
    b.add('arch', 0, 2.5, 0, 1.8, 1.7, 0.16, C.STEEL); b.mark('light', 0, 1.1, 0, { col: '#ffb347' });
  });
  prop('pickaxe', [4.2, 5.4, 0.6], 'dig tool small', { col: '#a5b0be', lie: 0 }, function (b, o) {
    if (o.lie) b.push(0, 0.3, 2.4, -HALF, 0, 0); b.up('cyl', 0, 0, 0, 0.34, 5.4, 0.34, C.WOOD);
    [-1, 1].forEach(function (s) { b.rod([0, 4.9, 0], [s * 2.1, 4.2, 0], 0.5, o.col, { t: 'cone', m: 'metal' }); });
    b.box(0, 4.6, 0, 0.7, 0.7, 0.56, shade(o.col, -0.2), { m: 'metal' }); if (o.lie) b.pop();
  });
  prop('shovel', [1.5, 5.6, 0.3], 'dig tool small garden', { col: '#a5b0be', lie: 0 }, function (b, o) {
    if (o.lie) b.push(0, 0.15, 3, -HALF, 0, 0); b.up('cyl', 0, 1.6, 0, 0.3, 3.8, 0.3, C.PALEWOOD); b.box(0, 5.3, 0, 1.1, 0.3, 0.3, '#e8433a');
    b.add('shield', 0, 0.95, 0, 1.5, 1.9, 0.2, o.col, { m: 'metal' }); if (o.lie) b.pop();
  });
  prop('supportBeam', [10, 9.6, 1.5], 'dig cave wood gate', { col: '#a8703e' }, function (b, o) {
    [-4, 4].forEach(function (x) {
      b.box(x, 0, 0, 1.1, 8.6, 1.1, o.col); b.box(x, 0, 0, 1.5, 0.6, 1.5, shade(o.col, -0.2));
      b.rod([x, 5.6, 0], [x * 0.45, 8.6, 0], 0.7, shade(o.col, 0.08), { t: 'box' });
    });
    b.box(0, 8.5, 0, 10, 1.1, 1.3, shade(o.col, -0.1));
    [-4, 4].forEach(function (x) { b.add('cyl', x, 9, 0.66, 0.4, 0.14, 0.4, C.IRON, { r: [HALF, 0, 0] }); });
    b.rod([0, 8.6, 0], [0, 7.8, 0], 0.08, C.INK); b.up('cone', 0, 7.2, 0, 1.2, 0.6, 1.2, C.IRON);
    b.add('sph', 0, 7.1, 0, 0.6, 0.6, 0.6, '#ffe9a6', { glow: 1 }); b.mark('light', 0, 7, 0, { col: '#ffe9a6' });
  });
  prop('ladder', [2.8, 10, 0.4], 'dig home tool wood', { col: '#d9a868', h: 10 }, function (b, o) {
    [-1.2, 1.2].forEach(function (x) { b.box(x, 0, 0, 0.36, o.h, 0.36, o.col); }); var n = max(2, Math.round(o.h / 1.25));
    each(n, function (i) { b.box(0, (i + 0.5) * o.h / n - 0.12, 0, 2.3, 0.26, 0.3, shade(o.col, 0.14)); });
  });
  prop('bucket', [2.2, 2.5, 2.2], 'dig farm small beach', { col: any('#a5b0be', '#e8433a', '#ffb81f'), fill: '' }, function (b, o) {
    b.up('pk_cup', 0, 0, 0, 2.1, 1.9, 2.1, o.col); b.add('pk_band', 0, 1.84, 0, 2.2, 0.2, 2.2, shade(o.col, 0.2));
    if (o.fill) b.up('cyl', 0, 1.3, 0, 1.7, 0.3, 1.7, o.fill); b.add('arch', 0, 2, 0, 2, 1.1, 0.14, C.STEEL, { r: [0.5, 0, 0] });
  });
  prop('digTent', [12.8, 9.3, 11.8], 'dig camp tent building', { col: '#ecd9a8' }, function (b, o) {
    [[-5.6, -4.6], [5.6, -4.6], [-5.6, 4.6], [5.6, 4.6], [0, -4.6], [0, 4.6]].forEach(function (q) {
      b.up('cyl', q[0], 0, q[1], 0.36, 6.6, 0.36, C.PALEWOOD);
    });
    b.up('pk_gable', 0, 6.5, 0, 12.6, 2.8, 10.4, o.col); b.box(0, 5.7, 5.1, 12.6, 0.9, 0.16, shade(o.col, -0.12));
    b.box(0, 5.7, -5.1, 12.6, 0.9, 0.16, shade(o.col, -0.12));
    [[-5.8, 5.2], [5.8, 5.2]].forEach(function (q) { b.rod([q[0], 6.5, q[1]], [q[0] * 1.1, 0, q[1] + 1.4], 0.08, '#fff6e2'); });
    b.box(-2, 2.4, -1, 5, 0.3, 3, C.WOOD);
    [[-4.2, -2.2], [0.2, -2.2], [-4.2, 0.2], [0.2, 0.2]].forEach(function (q) { b.box(q[0], 0, q[1], 0.26, 2.4, 0.26, C.DARKWOOD); });
    b.push(-2.4, 2.74, -0.9, -HALF, 0, 0); b.add('box', 0, 0, 0, 3, 2.1, 0.06, '#f2dfb0', { dec: 'pb_map' }); b.pop();
    b.put('amphora', 3.6, 0, -2, { k: 0.5 }); b.box(3.6, 0, 1.6, 1.8, 1.4, 1.6, C.PALEWOOD, { dec: 'planks', dw: 1 });
  });
  prop('plinth', [4, 4, 4], 'museum dig stone', { col: '#efe9dc', h: 4, text: '' }, function (b, o) {
    b.box(0, 0, 0, 4, 0.6, 4, shade(o.col, -0.1)); b.box(0, 0.6, 0, 3.2, o.h - 1.1, 3.2, o.col);
    b.box(0, o.h - 0.5, 0, 3.8, 0.5, 3.8, shade(o.col, 0.3)); if (o.text) b.sign(o.text, 0, o.h * 0.4, 1.56, 2.4, 1, 0.16, C.GOLD, '#5a3a28');
    b.mark('top', 0, o.h, 0);
  });
  prop('museumCase', [5.2, 9.2, 5.2], 'museum dig glass', { col: '#7a4a36', hold: any('goldIdol', 'amphora', 'dinoSkull', 'crystals'), lit: 1 },
      function (b, o) {
    b.box(0, 0, 0, 5, 3.4, 5, o.col); b.box(0, 3.3, 0, 5.2, 0.4, 5.2, shade(o.col, 0.2));
    if (o.hold) {
      var z = (K.props[o.hold] || { size: [4, 4, 4] }).size, k = min(3.4 / z[0], 3.8 / z[1], 3.4 / z[2]); b.put(o.hold, 0, 3.7, 0, { k: k });
    }
    b.box(0, 3.7, 0, 4.6, 5, 4.6, '#d4eef8', { m: 'glass', a: 0.24 });
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q) { b.box(q[0] * 2.3, 3.6, q[1] * 2.3, 0.2, 5.2, 0.2, C.GOLD); });
    b.box(0, 8.7, 0, 5, 0.5, 5, o.col); b.box(0, 1.2, 2.5, 2, 1.2, 0.16, C.GOLD);
    b.box(0, 8.54, 0, 4, 0.2, 4, '#fff3c8', { glow: o.lit ? 1 : 0 }); if (o.lit) b.mark('light', 0, 8.4, 0, { col: '#fff3c8' });
  });
  prop('gem', [2.6, 2.2, 2.6], 'treasure small giant light', { col: any('#ff4a6a', '#52d0e8', '#7ae08a', '#c87aff', '#ffd84a') }, function (b, o) {
    b.up('gem', 0, 0, 0, 2.6, 2.2, 2.6, o.col, { glow: 0.35 });
  });
  prop('crownCushion', [4.2, 3, 4.2], 'treasure museum story small', { col: '#c8283a' }, function (b, o) {
    b.up('pk_plump', 0, 0, 0, 3.6, 1.3, 3.6, o.col);
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q) {
      b.add('sph', q[0] * 1.66, 0.6, q[1] * 1.66, 0.5, 0.5, 0.5, C.GOLD); b.up('cone', q[0] * 1.86, 0, q[1] * 1.86, 0.44, 0.5, 0.44, C.GOLD);
    });
    b.up('spikecrown', 0, 1.2, 0, 2.2, 1.7, 2.2, C.GOLD, { m: 'metal' });
    b.add('pk_band', 0, 1.4, 0, 2.4, 0.4, 2.4, shade(C.GOLD, 0.2), { m: 'metal' });
    each(7, function (i, a) {
      b.add('sph', cos(a + PI / 7) * 1.08, 2.9, sin(a + PI / 7) * 1.08, 0.28, 0.28, 0.28, ['#ff4a6a', '#52d0e8'][i % 2], { glow: 0.3 });
    });
    b.up('hemi', 0, 1.2, 0, 1.9, 1.1, 1.9, o.col);
  });
  prop('mapTable', [7.8, 5.3, 5.2], 'dig pirate furniture story', {}, function (b) {
    b.legs(7, 4.4, 3.4, 0.5, C.DARKWOOD); b.box(0, 3.3, 0, 7.8, 0.4, 5.2, C.WOOD); b.push(-0.4, 3.76, 0, -HALF, 0, 0.08);
    b.add('box', 0, 0, 0, 5.4, 3.8, 0.08, '#f2dfb0', { dec: 'pb_map' }); b.pop();
    b.up('pk_taper', 2.9, 3.7, -1.4, 0.9, 0.3, 0.9, C.GOLD, { m: 'metal' }); b.up('cyl', 2.9, 3.9, -1.4, 0.34, 0.9, 0.34, '#fff6e2');
    b.up('teardrop', 2.9, 4.8, -1.4, 0.3, 0.5, 0.3, '#ffb347', { glow: 1 }); b.up('cyl', 2.6, 3.7, 1.2, 1.3, 0.3, 1.3, C.GOLD, { m: 'metal' });
    b.push(2.6, 4.03, 1.2, -HALF, 0, 0); b.add('disc', 0, 0, 0, 1.1, 1.1, 0.06, '#fff6e2', { dec: 'xm_compass' }); b.pop();
    b.mark('light', 2.9, 5, -1.4, { col: '#ffb347' });
  });
  // ---- magic and things that go bump
  prop('candle', [2, 3.6, 1.6], 'light spooky home small', { col: '#fff6e2', lit: 1, h: 2.4 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.6, 0.24, 1.6, C.GOLD, { m: 'metal' }); b.add('torus', 0.9, 0.3, 0, 0.6, 0.4, 0.6, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
    b.up('cyl', 0, 0.2, 0, 0.8, o.h, 0.8, o.col); b.up('pk_pill', 0.36, o.h - 0.8, 0.1, 0.2, 0.9, 0.2, shade(o.col, 0.4));
    b.up('cyl', 0, o.h + 0.16, 0, 0.08, 0.3, 0.08, C.INK); if (o.lit) b.up('teardrop', 0, o.h + 0.3, 0, 0.5, 0.9, 0.5, '#ffb02e', { glow: 1 });
    b.mark('fire', 0, o.h + 0.6, 0); b.mark('light', 0, o.h + 0.8, 0, { col: '#ffb347' });
  });
  prop('candelabra', [4.3, 5.9, 2], 'light spooky home old', { col: C.GOLD, lit: 1 }, function (b, o) {
    var m = { m: 'metal' }; b.up('pk_taper', 0, 0, 0, 2, 0.7, 2, o.col, m); b.up('cyl', 0, 0.6, 0, 0.36, 3, 0.36, o.col, m);
    b.up('sph', 0, 1.7, 0, 0.8, 0.7, 0.8, o.col, m); b.add('arch', 0, 2.9, 0, 3.8, 1.6, 0.3, o.col, { r: [0, 0, PI], m: 'metal' });
    [[-1.7, 3.6], [0, 3.6], [1.7, 3.6]].forEach(function (q, i) {
      b.up('cyl', q[0], q[1] - 0.1, 0, 0.9, 0.2, 0.9, o.col, m); b.up('cyl', q[0], q[1], 0, 0.4, 1.2 + (i === 1 ? 0.4 : 0), 0.4, '#fff6e2');
      if (o.lit) b.up('teardrop', q[0], q[1] + 1.2 + (i === 1 ? 0.4 : 0), 0, 0.36, 0.7, 0.36, '#ffb02e', { glow: 1 });
      b.mark('fire', q[0], q[1] + 1.6, 0);
    });
  });
  prop('cauldron', [5.6, 4, 4.6], 'spooky story fire food', { col: '#3a4152', brew: '#8af05a', lit: 1 }, function (b, o) {
    b.up('bowl', 0, 0.8, 0, 4.6, 3.2, 4.6, o.col); b.up('cyl', 0, 3.1, 0, 3.8, 0.4, 3.8, o.brew, { glow: o.lit ? 0.7 : 0 });
    [[0.6, 0.5, 0.9], [-0.9, 0.2, 0.7], [0.1, -0.9, 0.6], [1.1, -0.5, 0.5]].forEach(function (q) {
      b.up('hemi', q[0], 3.4, q[1], q[2], q[2] * 0.5, q[2], shade(o.brew, 0.3), { glow: o.lit ? 0.7 : 0 });
    });
    each(3, function (i, a) { b.up('pk_taper', sin(a) * 1.3, 0, cos(a) * 1.3, 0.5, 1.3, 0.5, o.col, { r: [PI, 0, 0] }); });
    [-1, 1].forEach(function (s) { b.add('torus', s * 2.3, 3, 0, 1, 0.8, 1, o.col, { r: [HALF, 0, 0] }); });
    if (o.lit) each(4, function (i, a) {
      b.up('teardrop', sin(a + 0.6) * 0.8, 0, cos(a + 0.6) * 0.8, 0.9, 1.3, 0.9, i % 2 ? '#ffb02e' : '#ff7a22', { glow: 1 });
    });
    b.mark('steam', 0, 3.6, 0, { col: o.brew }); b.mark('light', 0, 3.8, 0, { col: o.brew });
  });
  prop('potions', [6, 3.5, 2.6], 'spooky story small shop', {}, function (b) {
    b.box(0, 0, 0, 6, 0.3, 2.6, C.WOOD);
    [[-1.9, '#ff5fa0', 1.5], [0, '#5ad0ff', 1.8], [1.9, '#8af05a', 1.4]].forEach(function (q, i) {
      b.up('sph', q[0], 0.3, 0, q[2], q[2], q[2], q[1], { m: 'glass', glow: 0.35 });
      b.up('cyl', q[0], q[2] + 0.1, 0, 0.5, 0.9 + (i === 1 ? 0.4 : 0), 0.5, shade(q[1], 0.4), { m: 'glass' });
      b.up('cyl', q[0], q[2] + 0.9 + (i === 1 ? 0.4 : 0), 0, 0.38, 0.44, 0.38, C.WOOD);
    });
    b.mark('light', 0, 1.6, 0, { col: '#5ad0ff' });
  });
  prop('crystalBall', [2.9, 3.7, 2.9], 'spooky story fair light small', { col: '#b8a0ff', lit: 1 }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 2.8, 1, 2.8, C.GOLD, { m: 'metal' });
    b.up('sph', 0, 0.8, 0, 2.9, 2.9, 2.9, o.col, { m: 'glass', glow: o.lit ? 0.5 : 0 });
    b.add('sph', 0.5, 2.7, 0.9, 0.6, 0.5, 0.3, '#ffffff', { glow: 0.8 }); b.add('star', -0.2, 2, 1.42, 0.7, 0.67, 0.12, '#ffffff', { glow: 0.8 });
    b.mark('light', 0, 2.2, 0, { col: o.col });
  });
  prop('broomstick', [1.9, 7, 1.9], 'spooky home story tool', { col: '#d9a05a' }, function (b, o) {
    b.up('cyl', 0, 1.6, 0, 0.3, 5.4, 0.3, C.WOOD); b.up('pk_taper', 0, 0, 0, 1.9, 2, 1.9, o.col, { dec: 'straw', dw: 1 });
    [1.7, 1.3].forEach(function (y) { b.add('pk_band', 0, y, 0, 1.4, 0.2, 1.4, '#e8433a'); });
  });
  prop('jackOLantern', [2.8, 2.6, 2.8], 'spooky autumn light small friendly', { col: '#ff8f2a', lit: 1 }, function (b, o) {
    b.put('pumpkin', 0, 0, 0, { face: 1, lit: o.lit, col: o.col });
  });
  prop('lantern', [2.3, 3.4, 2.3], 'light party hang small', { col: '#ff5a3a', lit: 1, len: 0.8 }, function (b, o) {
    b.rod([0, 0, 0], [0, -o.len, 0], 0.08, C.INK); b.up('cyl', 0, -o.len - 0.3, 0, 1, 0.3, 1, '#4a2f24');
    b.add('sph', 0, -o.len - 1.3, 0, 2.2, 2.2, 2.2, o.col, { glow: o.lit ? 0.9 : 0 });
    [-0.6, 0, 0.6].forEach(function (y) {
      b.add('pk_band', 0, -o.len - 1.3 + y, 0, 2.26 * Math.sqrt(1 - y * y / 1.21), 0.1, 2.26 * Math.sqrt(1 - y * y / 1.21), shade(o.col, -0.25));
    });
    b.up('cyl', 0, -o.len - 2.6, 0, 1, 0.3, 1, '#4a2f24'); b.mark('light', 0, -o.len - 1.3, 0, { col: o.col });
  });


  // ============================================================ rooms and furniture
  /* A room's two far walls, floor and trimmings: the corner a camera looks
     into.  The back wall is at -z; ``side`` 1 or -1 is the side wall's x, 0
     for none.  Its floor is at y = 0 (and the slab under it). */
  prop('room', [25, 14.5, 21], 'home building deck big', { w: 24, d: 20, h: 14, wall: '#a9cfd8', trim: '#fff8ea', floor: '#c98f5a', side: 1,
      windows: 1, lit: 0 }, function (b, o) {
    var w = o.w, d = o.d, h = o.h, s = o.side;
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q) {
      b.box(q[0] * (w + 1) / 4, -0.5, q[1] * (d + 1) / 4, (w + 1) / 2, 0.5, (d + 1) / 2, o.floor, { dec: 'planks', dw: 1 });
    });
    b.box(0, 0, -d / 2 - 0.2, w + 1, h, 0.6, o.wall); b.box(0, 0, -d / 2 + 0.16, w, 1.2, 0.24, o.trim);
    b.box(0, h - 0.56, -d / 2 + 0.16, w, 0.5, 0.3, o.trim); b.box(0, h * 0.36, -d / 2 + 0.12, w, 0.3, 0.16, o.trim);
    if (s) {
      b.box(s * (w / 2 + 0.24), 0, 0, 0.6, h + 0.04, d + 0.9, shade(o.wall, -0.08)); b.box(s * (w / 2 - 0.16), 0, 0, 0.24, 1.2, d, o.trim);
      b.box(s * (w / 2 - 0.16), h - 0.56, 0, 0.3, 0.5, d, o.trim); b.box(s * (w / 2 - 0.12), h * 0.36, 0, 0.16, 0.3, d, o.trim);
    }
    var n = PK.clamp(Math.round(o.windows) || 0, 0, 4);
    for (var i = 0; i < n; i++) K.window(b, (i - (n - 1) / 2) * w / Math.max(1, n), h * 0.42, -d / 2 + 0.2, 5, h * 0.42,
        { lit: o.lit, litCol: '#fff3c8', trim: o.trim });
  });
  prop('skirting', [24, 8, 2.5], 'home wall giant flat', { len: 24, col: '#fff8ea', wall: '#a9cfd8', hole: 1 }, function (b, o) {
    b.box(0, 0, -0.6, o.len, 8, 0.8, o.wall); b.box(0, 0, 0, o.len - 0.06, 5, 0.8, o.col);
    b.box(0, 4.9, -0.05, o.len - 0.12, 0.7, 0.6, shade(o.col, -0.06)); b.box(0, 0.8, 0.1, o.len - 0.18, 0.3, 0.8, shade(o.col, -0.1));
    if (o.hole) {
      b.up('pk_portal', o.len * 0.24, 0, 0.36, 3.6, 4, 0.4, '#3a2a28'); b.up('pk_portal', o.len * 0.24, 0, 0.3, 4.2, 4.4, 0.4, shade(o.col, -0.16));
      b.up('box', o.len * 0.24, 0, 0.9, 2.4, 0.14, 1.2, '#e8705a'); b.sign('HOME', o.len * 0.24, 4.5, 0.42, 1.8, 0.6, 0.16, '#ffd76a', '#5a3a28');
    }
  });
  prop('rug', [13, 0.3, 8], 'home flat', { w: 12, d: 8, col: '#d8584a', col2: '#fff0d2', kind: any('plain', 'round') }, function (b, o) {
    if (o.kind === 'round') {
      [[1, o.col], [0.84, o.col2], [0.62, o.col], [0.34, o.col2]].forEach(function (q, i) {
        b.up('cyl', 0, 0, 0, o.w * q[0], 0.12 + i * 0.05, o.d * q[0], q[1]);
      });
    } else {
      b.box(0, 0, 0, o.w, 0.12, o.d, o.col); b.box(0, 0, 0, o.w * 0.86, 0.17, o.d * 0.8, o.col2); b.box(0, 0, 0, o.w * 0.78, 0.22, o.d * 0.7, o.col);
      b.box(0, 0, 0, o.w * 0.3, 0.27, o.d * 0.4, o.col2);
      [-1, 1].forEach(function (s) {
        each(8, function (i) { b.box(s * (o.w / 2 + 0.24), 0, -o.d / 2 + (i + 0.5) * o.d / 8, 0.5, 0.08, 0.3, o.col2); });
      });
    }
  });
  function cushions(b, w, y, z, d, col, n) {
    for (var i = 0; i < n; i++) b.box((i - (n - 1) / 2) * w / n, y, z, w / n - 0.08, 0.9, d, col, { t: 'rbox' });
  }
  prop('sofa', [9.2, 4.6, 4], 'home furniture', { col: any('#3f8f9a', '#e8705a', '#8a6ad0', '#e8b23a'), cushion: '#ffe9b8' }, function (b, o) {
    b.box(0, 0.5, 0, 8.4, 1.3, 3.6, shade(o.col, -0.12), { t: 'rbox' });
    [[-3.8, -1.4], [3.8, -1.4], [-3.8, 1.4], [3.8, 1.4]].forEach(function (q) { b.up('cyl', q[0], 0, q[1], 0.4, 0.6, 0.4, C.WOOD); });
    cushions(b, 7, 1.6, 0.4, 2.9, o.col, 2); b.box(0, 1.4, -1.5, 8, 3.2, 1.1, o.col, { t: 'rbox' });
    [-4, 4].forEach(function (x) { b.box(x, 0.6, 0, 1.2, 2.6, 3.8, o.col, { t: 'rbox' }); });
    b.box(-2.6, 2.4, -0.6, 1.5, 1.5, 0.6, o.cushion, { t: 'pk_plump', r: [-0.24, 0, 0.1] });
    b.box(2.7, 2.4, -0.6, 1.5, 1.5, 0.6, shade(o.col, 0.4), { t: 'pk_plump', r: [-0.24, 0, -0.1] }); b.mark('seat', 0, 2.5, 0.6);
  });
  prop('armchair', [5, 5.1, 4.2], 'home furniture', { col: any('#e8705a', '#3f8f9a', '#5a8f5a', '#e8b23a') }, function (b, o) {
    b.box(0, 0.5, 0, 4.4, 1.3, 3.8, shade(o.col, -0.12), { t: 'rbox' });
    [[-1.8, -1.5], [1.8, -1.5], [-1.8, 1.5], [1.8, 1.5]].forEach(function (q) { b.up('cyl', q[0], 0, q[1], 0.4, 0.6, 0.4, C.WOOD); });
    b.box(0, 1.6, 0.4, 2.9, 0.9, 3, shade(o.col, 0.12), { t: 'rbox' }); b.box(0, 1.4, -1.5, 4.2, 3.7, 1.2, o.col, { t: 'rbox' });
    [-1.95, 1.95].forEach(function (x) { b.box(x, 0.7, 0.1, 1.1, 2.5, 3.9, o.col, { t: 'rbox' }); }); b.mark('seat', 0, 2.5, 0.6);
  });
  prop('table', [7, 3.6, 4.4], 'home furniture', { w: 7, d: 4.4, h: 3.6, col: '#b97a48', cloth: '' }, function (b, o) {
    b.legs(o.w - 0.6, o.d - 0.6, o.h - 0.3, 0.5, shade(o.col, -0.12)); b.box(0, o.h - 0.4, 0, o.w, 0.4, o.d, o.col);
    if (o.cloth) {
      b.box(0, o.h - 0.1, 0, o.w + 0.16, 0.16, o.d + 0.16, o.cloth, { dec: 'jl_gingham', dw: 1 });
      [-1, 1].forEach(function (s) {
        b.box(0, o.h - 1.1, s * (o.d / 2 + 0.06), o.w + 0.16, 1.1, 0.1, o.cloth, { dec: 'jl_gingham' });
        b.box(s * (o.w / 2 + 0.06), o.h - 1.1, 0, 0.1, 1.1, o.d + 0.1, o.cloth);
      });
    }
    b.mark('top', 0, o.h + (o.cloth ? 0.06 : 0), 0);
  });
  prop('chair', [2.2, 5.4, 2.3], 'home furniture small', { col: any('#c98f56', '#e8705a', '#52a8c8', '#ffd76a') }, function (b, o) {
    b.box(0, 2, 0.06, 2.2, 0.3, 2.2, o.col);
    [[-0.9, 0.9], [0.9, 0.9]].forEach(function (q) { b.box(q[0], 0, q[1], 0.28, 2.1, 0.28, shade(o.col, -0.14)); });
    [-0.9, 0.9].forEach(function (x) { b.box(x, 0, -0.95, 0.28, 5.4, 0.28, shade(o.col, -0.14)); });
    [3.4, 4.6].forEach(function (y) { b.box(0, y, -0.95, 1.8, 0.7, 0.42, o.col); }); b.mark('seat', 0, 2.3, 0);
  });
  prop('stool', [2, 2.6, 2], 'home furniture small', { col: any('#e8433a', '#52b6ea', '#ffd23f') }, function (b, o) {
    each(3, function (i, a) { b.rod([sin(a) * 0.5, 2.2, cos(a) * 0.5], [sin(a) * 0.9, 0, cos(a) * 0.9], 0.24, C.PALEWOOD); });
    b.up('cyl', 0, 2.1, 0, 2, 0.5, 2, o.col); b.mark('seat', 0, 2.6, 0); b.mark('top', 0, 2.6, 0);
  });
  /* legs tall enough to live under */
  prop('bed', [8, 7.6, 11.7], 'home furniture', { col: any('#52a8c8', '#e8705a', '#8a6ad0', '#5aa86a'), wood: C.WOOD, pillow: '#ffffff' },
      function (b, o) {
    [[-3.6, 5.5], [3.6, 5.5], [-3.6, -5.5], [3.6, -5.5]].forEach(function (q) {
      b.box(q[0], 0, q[1], 0.6, q[1] < 0 ? 7 : 4.6, 0.6, shade(o.wood, -0.14)); if (q[1] < 0) b.up('sph', q[0], 6.8, q[1], 0.8, 0.8, 0.8, o.wood);
    });
    b.box(0, 3.4, -5.5, 7, 3, 0.4, o.wood); b.box(0, 2.6, 5.5, 7, 1.6, 0.4, o.wood); b.box(0, 1.9, 0, 7, 0.6, 11, o.wood);
    b.box(0, 2.4, 0, 6.8, 1.1, 10.6, '#fff8ea', { t: 'rbox' }); b.box(0, 2.6, 1.6, 7.2, 1.24, 7.6, o.col, { t: 'rbox', dec: 'pk_dots', dw: 1 });
    b.box(0, 2.7, -2.1, 7.24, 1.24, 1, '#ffffff', { t: 'rbox' });
    [-1.7, 1.7].forEach(function (x) { b.box(x, 3.3, -4.2, 3, 0.9, 1.8, o.pillow, { t: 'pk_plump', r: [0.16, 0, 0] }); }); b.mark('seat', 0, 3.9, 1);
  });
  prop('bunkBed', [7.9, 13.3, 12], 'home furniture play', { col: '#e8433a', col2: '#52b6ea', col3: '#ffd23f' }, function (b, o) {
    [[-3.5, 5.4], [3.5, 5.4], [-3.5, -5.4], [3.5, -5.4]].forEach(function (q) {
      b.box(q[0], 0, q[1], 0.7, 12.6, 0.7, o.col); b.up('sph', q[0], 12.4, q[1], 0.9, 0.9, 0.9, o.col3);
    });
    [1.6, 7.6].forEach(function (y, i) {
      b.box(0, y, 0, 7, 0.6, 10.8, o.col); b.box(0, y + 0.5, 0, 6.6, 0.9, 10.4, '#fff8ea', { t: 'rbox' });
      b.box(0, y + 0.7, 1.46, 6.8, 0.9, 7.6, i ? o.col2 : o.col3, { t: 'rbox' }); b.box(0, y + 1.3, -4, 4, 0.8, 1.7, '#ffffff', { t: 'pk_plump' });
    });
    [[-3.5, 1], [3.5, 1]].forEach(function (q) { b.box(q[0], 10, 1.6, 0.3, 0.6, 7.6, o.col); });
    [1.2, 3].forEach(function (x) { b.box(x, 0, 6, 0.3, 11, 0.3, o.col3); });
    each(7, function (i) { b.box(2.1, 0.9 + i * 1.5, 6, 1.6, 0.3, 0.3, o.col3); });
  });
  prop('drawers', [6.2, 6.8, 4.3], 'home furniture', { col: any('#ffffff', '#c98f56', '#8ad4c8', '#ffb7c8') }, function (b, o) {
    b.box(0, 0.5, 0, 5.8, 6, 3.2, o.col); b.box(0, 6.4, 0, 6.2, 0.4, 3.6, shade(o.col, -0.12));
    [[-2.6, 1.3], [2.6, 1.3], [-2.6, -1.3], [2.6, -1.3]].forEach(function (q) { b.box(q[0], 0, q[1], 0.5, 0.6, 0.5, shade(o.col, -0.3)); });
    each(3, function (i) {
      b.box(0, 0.8 + i * 1.9, 1.62 + (i === 2 ? 0.5 : 0), 5.2, 1.6, 0.2, shade(o.col, -0.06));
      if (i === 2) {
        b.box(0, 0.88 + i * 1.9, 1.6, 5, 1.2, 0.9, shade(o.col, -0.25));
        b.add('stocking', 0.1, 5.5, 2.32, 1, 1.7, 0.2, '#e8433a', { r: [0.06, 0, 0] });
      }
      [-1.3, 1.3].forEach(function (x) { b.add('sph', x, 1.6 + i * 1.9, 1.8 + (i === 2 ? 0.5 : 0), 0.44, 0.44, 0.44, C.GOLD, { m: 'metal' }); });
    });
    b.mark('top', 0, 6.8, 0);
  });
  prop('wardrobe', [7, 11.6, 4.4], 'home furniture', { col: any('#c98f56', '#8ab0d8', '#ffffff'), open: 0 }, function (b, o) {
    b.box(0, 0.4, -0.1, 6.6, 9.8, 3.6, o.col); b.box(0, 0, 0, 6.8, 0.6, 4, shade(o.col, -0.25)); b.box(0, 10.1, 0, 7, 0.6, 4.3, shade(o.col, -0.12));
    b.up('pk_half', 0, 10.6, 1.7, 4.6, 1, 0.6, o.col); b.add('star', 0, 11, 2.02, 0.7, 0.67, 0.1, C.GOLD, { m: 'metal' });
    if (o.open) {
      b.box(0, 0.8, 1.66, 6, 9, 0.2, shade(o.col, -0.55)); b.rod([-2.9, 8.8, 2], [2.9, 8.8, 2], 0.2, C.GOLD, { m: 'metal' });
      ['#e8433a', '#52b6ea', '#ffd23f', '#8a5bd0', '#5aa86a'].forEach(function (c, i) {
        b.box(-2.2 + i * 1.1, 4.4 - (i % 2) * 1.3, 2, 0.9, 4.1 + (i % 2) * 1.3, 0.44, c, { t: 'rbox' });
        b.rod([-2.2 + i * 1.1, 8.4, 2], [-2.2 + i * 1.1, 8.9, 2], 0.1, C.STEEL);
      });
      b.box(-1.6, 0.84, 2, 1.2, 0.8, 0.7, '#5a3a28', { t: 'rbox' }); b.box(1.4, 0.84, 2, 1.8, 1.3, 0.7, '#d9ab6c');
    }
    [-1, 1].forEach(function (s) {
      b.up('cyl', s * 3.1, 1, 1.78, 0.24, 8.6, 0.24, shade(o.col, -0.2)); b.push(s * 3.1, 0.8, 1.86, 0, o.open ? s * 1.9 : 0, 0);
      b.box(-s * 1.5, 0, 0, 3, 9, 0.24, shade(o.col, 0.1));
      [0.6, 4.8].forEach(function (y) { b.box(-s * 1.5, y, 0.08, 2.3, 3.6, 0.16, shade(o.col, -0.08)); });
      b.add('sph', -s * 2.72, 4.4, 0.24, 0.4, 0.4, 0.4, C.GOLD, { m: 'metal' }); b.pop();
    });
  });
  prop('bookshelf', [7.1, 10, 2.3], 'home furniture book school', { w: 7, h: 10, col: '#8a5a38' }, function (b, o, r) {
    var n = PK.clamp(Math.floor((o.h - 0.6) / 2.3), 1, 6), i, x; b.box(0, 0, -0.95, o.w - 0.1, o.h - 0.08, 0.4, shade(o.col, -0.25));
    [-1, 1].forEach(function (s) { b.box(s * (o.w / 2 - 0.2), 0, 0, 0.4, o.h, 2.2, o.col); });
    for (i = 0; i <= n; i++) b.box(0, i * (o.h - 0.36) / n, 0, o.w - 0.6, 0.36, 2.1, o.col);
    for (i = 0; i < n; i++) {
      x = -o.w / 2 + 0.5; var y = i * (o.h - 0.36) / n + 0.34, room = (o.h - 0.36) / n - 0.36;
      while (x < o.w / 2 - 1) {
        var bw = r.range(0.5, 0.95), bh = room * r.range(0.7, 0.94);
        if (r() < 0.12) { b.up('sph', x + 0.6, y, 0.1, 1.1, 1.1, 1.1, r.pick(['#ffd23f', '#ff7fae', '#52b6ea'])); x += 1.3; continue; }
        b.box(x + bw / 2, y, 0.06, bw - 0.05, bh, 1.5, r.pick(['#c8433a', '#2f6fb8', '#3f8f5a', '#e0a02e', '#7f4fa8', '#f0e2c0', '#e8705a']));
        x += bw;
      }
    }
    b.mark('top', 0, o.h, 0);
  });
  prop('shelfGoods', [8.4, 8.1, 2.6], 'shop furniture', { w: 8, cols: ['#e8433a', '#2f8fd0', '#ffb81f', '#42a04b', '#f28a2a', '#8a5bd0'] },
      function (b, o, r) {
    b.box(0, 0, -1.1, o.w, 8, 0.3, '#e8ecf2');
    each(4, function (i) {
      b.box(0, i * 2.4 + (i ? 0 : 0.2), 0, o.w, 0.3, 2.4, '#dfe4ea'); b.box(0, i * 2.4 + (i ? 0 : 0.2) - 0.04, 1.2, o.w, 0.4, 0.1, '#ffd23f');
      if (i > 2) return; var n = max(2, Math.round(o.w / 1.15));
      for (var j = 0; j < n; j++) {
        var c = o.cols[(i * 2 + Math.floor(j / 2)) % o.cols.length] || '#e8433a', x = -o.w / 2 + (j + 0.5) * o.w / n;
        b.up(i === 1 ? 'cyl' : 'box', x, i * 2.4 + 0.3 + (i ? 0 : 0.2), 0.2, 0.86, 1.4 + r() * 0.2, 0.86, c);
      }
    });
    [-1, 1].forEach(function (s) { b.box(s * (o.w / 2 + 0.05), 0, 0, 0.3, 8.06, 2.6, '#c3cad4'); });
  });
  prop('fireplace', [8, 8.5, 3.4], 'home fire light', { col: '#b9b0a6', lit: 1 }, function (b, o) {
    b.box(0, 0, 0, 8, 0.5, 3.4, shade(o.col, -0.3)); b.up('pk_arch', 0, 0.4, -0.2, 7, 5.8, 2.4, '#c4674e', { dec: 'ea24_shingles', dw: 1 });
    b.box(0, 0.5, -1.1, 4.4, 4.6, 0.4, '#2a2024'); [-3.1, 3.1].forEach(function (x) { b.box(x, 0.4, 1, 1, 5.8, 0.5, o.col); });
    b.box(0, 6.1, 0, 8, 0.6, 3.2, o.col);
    [-0.6, 0.6].forEach(function (x, i) { b.rod([x - 1, 0.8 + i * 0.1, 0.1], [x + 1, 0.8 + i * 0.1, -0.3], 0.5, C.TRUNK); });
    if (o.lit) {
      b.up('teardrop', -0.3, 0.8, -0.1, 1.5, 2.7, 1.2, '#ff7a22', { glow: 1 }); b.up('teardrop', 0.5, 0.8, 0.1, 1.1, 2, 1, '#ffb02e', { glow: 1 });
      b.up('teardrop', 0, 0.8, 0.4, 0.7, 1.2, 0.6, '#fff0a0', { glow: 1 });
    }
    b.put('candle', -2.8, 6.7, 0.2, { k: 0.5, lit: o.lit }); b.up('pk_portal', 0, 6.7, 0, 1.5, 1.8, 0.7, C.WOOD);
    b.add('cyl', 0, 7.7, 0.36, 1.1, 0.1, 1.1, '#fff8ea', { r: [HALF, 0, 0] }); b.box(0, 7.7, 0.44, 0.08, 0.4, 0.05, C.INK);
    b.mark('fire', 0, 1.6, 0.2); b.mark('light', 0, 1.8, 0.8, { col: '#ffb347' });
  });
  prop('floorLamp', [3.1, 8.8, 3.1], 'home light furniture', { col: any('#ffd76a', '#ff9a8a', '#8ad4c8'), lit: 1 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2.2, 0.36, 2.2, C.INK); b.up('cyl', 0, 0.3, 0, 0.26, 6.8, 0.26, C.INK);
    b.up('pk_taper', 0, 6.6, 0, 3, 2.2, 3, o.col, { glow: o.lit ? 0.75 : 0 }); b.add('pk_band', 0, 6.66, 0, 3.12, 0.2, 3.12, shade(o.col, -0.2));
    b.rod([0.7, 6.6, 0], [0.7, 5.6, 0], 0.06, C.GOLD); b.mark('light', 0, 7, 0, { col: '#ffe6a0' });
  });
  prop('tableLamp', [2.7, 3.9, 2.7], 'home light furniture small', { col: any('#ffd76a', '#ff9a8a', '#8ad4c8'), base: '#52a8c8', lit: 1 },
      function (b, o) {
    b.up('sph', 0, 0.1, 0, 1.6, 1.7, 1.6, o.base); b.up('cyl', 0, 0, 0, 1.2, 0.3, 1.2, shade(o.base, -0.2));
    b.up('cyl', 0, 1.7, 0, 0.3, 0.6, 0.3, C.GOLD); b.up('pk_taper', 0, 2.1, 0, 2.7, 1.8, 2.7, o.col, { glow: o.lit ? 0.75 : 0 });
    b.mark('light', 0, 2.6, 0, { col: '#ffe6a0' });
  });
  prop('deskLamp', [2, 4.6, 2.9], 'home light school small desk', { col: any('#e8433a', '#2f8fd0', '#ffb81f'), lit: 1 }, function (b, o) {
    b.up('cyl', 0, 0, -0.8, 2, 0.4, 2, o.col); b.rod([0, 0.4, -0.8], [0, 2.6, -1.6], 0.2, C.STEEL);
    b.add('sph', 0, 2.6, -1.6, 0.44, 0.44, 0.44, o.col); b.rod([0, 2.6, -1.6], [0, 4.1, 0.2], 0.2, C.STEEL); b.push(0, 4, 0.4, 0.7, 0, 0);
    b.up('pk_taper', 0, -1, 0, 1.9, 1.3, 1.9, o.col); b.up('cyl', 0, -1.04, 0, 1.6, 0.1, 1.6, '#fff3c0', { glow: o.lit ? 1 : 0 });
    b.mark('light', 0, -1.2, 0, { col: '#fff3c0' }); b.pop();
  });
  prop('chandelier', [6, 5.5, 6.2], 'home light hang old', { col: C.GOLD, lit: 1, len: 2.4 }, function (b, o) {
    var m = { m: 'metal' }; b.rod([0, 0, 0], [0, -o.len, 0], 0.16, o.col, m); b.add('sph', 0, -o.len - 0.4, 0, 1, 1.2, 1, o.col, m);
    b.add('pk_band', 0, -o.len - 1.6, 0, 6, 0.36, 6, o.col, m); b.rod([0, -o.len - 0.6, 0], [0, -o.len - 2.4, 0], 0.3, o.col, m);
    b.add('gem', 0, -o.len - 2.7, 0, 0.8, 0.8, 0.8, '#cfeefa', { glow: 0.4 });
    each(6, function (i, a) {
      b.rod([0, -o.len - 0.6, 0], [sin(a) * 2.9, -o.len - 1.6, cos(a) * 2.9], 0.14, o.col, m);
      b.up('cyl', sin(a) * 2.9, -o.len - 1.5, cos(a) * 2.9, 0.4, 0.9, 0.4, '#fff8ea');
      if (o.lit) b.up('teardrop', sin(a) * 2.9, -o.len - 0.64, cos(a) * 2.9, 0.36, 0.6, 0.36, '#ffe27a', { glow: 1 });
      b.add('teardrop', sin(a) * 2.9, -o.len - 2.1, cos(a) * 2.9, 0.3, 0.7, 0.3, '#cfeefa', { r: [PI, 0, 0] });
    });
    b.mark('light', 0, -o.len - 1, 0, { col: '#ffe6a0' });
  });
  prop('painting', [6, 5, 0.6], 'home museum wall', { w: 6, h: 5, col: '#8ad0f0', kind: any('land', 'duck', 'moon') }, function (b, o) {
    var w = o.w, h = o.h; b.box(0, 0, 0, w, h, 0.4, C.GOLD, { m: 'metal' });
    b.box(0, 0.4, 0.06, w - 0.8, h - 0.8, 0.4, o.kind === 'moon' ? '#2f3f7a' : o.col);
    if (o.kind === 'duck') {
      b.box(0, 0.43, 0.1, w - 0.88, h * 0.3, 0.4, '#3f8fd0'); b.add('sph', 0, h * 0.42, 0.28, w * 0.34, h * 0.24, 0.16, '#ffd23f');
      b.add('sph', w * 0.14, h * 0.62, 0.28, w * 0.18, h * 0.2, 0.16, '#ffd23f');
      b.add('sph', w * 0.25, h * 0.6, 0.28, w * 0.1, h * 0.06, 0.16, '#ff8a2a'); b.add('sph', w * 0.17, h * 0.65, 0.36, 0.2, 0.2, 0.06, C.INK);
    } else if (o.kind === 'moon') {
      b.add('cyl', w * 0.16, h * 0.62, 0.24, w * 0.3, 0.1, w * 0.3, '#fff3c8', { r: [HALF, 0, 0] });
      [[-0.28, 0.76], [-0.12, 0.5], [-0.32, 0.4], [0.32, 0.36]].forEach(function (q) {
        b.add('sparkle', w * q[0], h * q[1], 0.26, 0.5, 0.5, 0.06, '#ffffff');
      });
      b.up('pk_half', 0, 0.44, 0.27, w * 0.7, h * 0.2, 0.1, '#1f2a5a');
    } else {
      b.box(0, 0.43, 0.13, w - 0.88, h * 0.32, 0.4, '#5cb86a');
      b.add('cyl', -w * 0.2, h * 0.7, 0.26, w * 0.14, 0.1, w * 0.14, '#ffe04a', { r: [HALF, 0, 0] });
      b.up('tri', w * 0.14, h * 0.36, 0.25, w * 0.4, h * 0.4, 0.08, '#8a94b0');
      b.up('tri', -w * 0.12, h * 0.36, 0.25, w * 0.3, h * 0.24, 0.24, '#a5aec8');
    }
  });
  prop('mirror', [4, 8.9, 2.3], 'home furniture', { col: C.GOLD }, function (b, o) {
    b.push(0, 0.3, 0, -0.1, 0, 0); b.up('pk_portal', 0, 0, 0, 4, 8.6, 0.5, o.col, { m: 'metal' });
    b.up('pk_portal', 0, 0.36, 0.08, 3.3, 7.8, 0.5, '#d4eef8', { m: 'metal' });
    b.add('box', -0.5, 5, 0.36, 0.3, 4, 0.04, '#ffffff', { r: [0, 0, -0.5], a: 0.6 }); b.pop();
    [-1.7, 1.7].forEach(function (x) {
      b.rod([x, 0, 0.8], [x, 4, -0.3], 0.3, shade(o.col, -0.2), { t: 'box' });
      b.rod([x, 0, -1.2], [x, 4, -0.5], 0.3, shade(o.col, -0.2), { t: 'box' });
    });
  });
  prop('plant', [2.9, 5.4, 2.9], 'home plant small', { col: '#4fae4b', pot: any('#d0764a', '#52a8c8', '#ffd76a') }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 2.2, 1.9, 2.2, o.pot, { r: [PI, 0, 0] }); b.add('pk_band', 0, 1.8, 0, 2.4, 0.4, 2.4, shade(o.pot, -0.12));
    b.up('cyl', 0, 1.7, 0, 1.9, 0.14, 1.9, '#5a3a28');
    each(8, function (i, a) {
      var up = i % 2 ? 1 : 0; b.push(0, 1.8, 0, 0, a, 0);
      b.add('leaf', 0, 1.36 + up * 0.44, 0.7 - up * 0.24, 1, 3 + up * 0.7, 0.1, shade(o.col, up ? 0.14 : -0.04), { r: [0.5 - up * 0.26, 0, 0] });
      b.pop();
    });
  });
  prop('potPlant', [2.7, 4.5, 2.3], 'home plant garden small', { col: '#4fae4b', pot: any('#d0764a', '#52a8c8', '#ffd76a') }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 2, 1.7, 2, o.pot, { r: [PI, 0, 0] }); b.add('pk_band', 0, 1.6, 0, 2.2, 0.36, 2.2, shade(o.pot, -0.12));
    b.add('sph', 0, 2.8, 0, 2.4, 2.3, 2.4, o.col); b.add('sph', 0.5, 3.7, 0.2, 1.7, 1.6, 1.7, shade(o.col, 0.1));
    b.add('sph', -0.7, 3.4, 0.5, 1.4, 1.3, 1.4, shade(o.col, 0.05));
  });
  prop('tv', [6.6, 7.7, 3], 'home furniture film', { col: any('#e8705a', '#c98f56', '#52a8c8'), lit: 1 }, function (b, o) {
    [[-2.2, 0.8, -2.8], [2.2, 0.8, 2.8], [-2.2, -0.8, -2.8], [2.2, -0.8, 2.8]].forEach(function (q) {
      b.rod([q[0], 1.6, q[1]], [q[2], 0, q[1] * 1.6], 0.26, C.WOOD);
    });
    b.box(0, 1.4, 0, 6.6, 4.4, 2.8, o.col, { t: 'rbox' }); b.box(-0.8, 1.9, 1.3, 4.4, 3.4, 0.24, '#2a2f3a', { t: 'pk_plump' });
    b.box(-0.8, 2.1, 1.36, 4, 3, 0.24, '#8ad4f4', { t: 'rbox', dec: 'pk_testcard', glow: o.lit ? 0.85 : 0 });
    [4.8, 3.9].forEach(function (y) { b.add('cyl', 2.4, y, 1.44, 0.8, 0.3, 0.8, '#fff3dc', { r: [HALF, 0, 0] }); });
    [2, 2.4, 2.8].forEach(function (y) { b.box(2.4, y, 1.4, 1.1, 0.16, 0.1, shade(o.col, -0.35)); });
    b.rod([0, 5.7, 0], [-1.6, 7.6, -0.2], 0.12, C.STEEL); b.rod([0, 5.7, 0], [1.6, 7.6, -0.2], 0.12, C.STEEL);
    b.up('hemi', 0, 5.6, 0, 1, 0.4, 1, C.INK); b.mark('light', 0, 3.6, 2, { col: '#8ad4f4' });
  });
  prop('grandfatherClock', [3.4, 11.7, 2.5], 'home furniture old clock spooky', { col: '#7a4a30' }, function (b, o) {
    b.box(0, 0, 0, 3.4, 1.6, 2.4, o.col); b.box(0, 1.6, 0, 2.4, 5.6, 1.8, o.col); b.box(0, 7, 0, 3.2, 3.2, 2.2, o.col);
    b.up('pk_half', 0, 10.2, 0, 3.2, 1.1, 2.2, shade(o.col, 0.12)); b.up('sph', 0, 11.1, 0, 0.6, 0.6, 0.6, C.GOLD, { m: 'metal' });
    b.add('disc', 0, 8.6, 1.14, 2.6, 2.6, 0.16, '#fff8ea', { dec: 'clockface' });
    b.mover('hour', 0, 8.6, 1.26, { spin: -0.03, axis: 'z' }, function () {
      b.add('box', 0.3, 0.2, 0, 0.16, 0.7, 0.05, C.INK, { r: [0, 0, -0.98] });
    });
    b.mover('minute', 0, 8.6, 1.32, { spin: -0.36, axis: 'z' }, function () { b.box(0, 0, 0, 0.12, 1.1, 0.05, C.INK); });
    b.box(0, 2.2, 0.86, 1.7, 4.4, 0.14, '#2a2024');
    b.mover('pendulum', 0, 6.4, 1, { swing: 0.16, rate: 0.5, axis: 'z' }, function () {
      b.box(0, -3, 0, 0.12, 3, 0.08, C.GOLD, { m: 'metal' }); b.add('cyl', 0, -3.2, 0.02, 0.9, 0.14, 0.9, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
    });
  });
  prop('bigClock', [5.4, 5.8, 1.5], 'clock giant street sign', { col: '#6a4632' }, function (b, o) {
    b.box(0, 0, 0, 2.4, 0.5, 1.4, o.col); b.push(0, 3.1, 0); b.add('cyl', 0, 0, 0, 5.4, 0.9, 5.4, o.col, { r: [HALF, 0, 0] });
    b.add('disc', 0, 0, 0.46, 4.7, 4.7, 0.2, '#fff8ea', { dec: 'clockface' });
    b.mover('hour', 0, 0, 0.62, { spin: -0.03, axis: 'z' }, function () {
      b.add('box', -0.46, 0.3, 0, 0.26, 1.2, 0.08, C.INK, { r: [0, 0, 0.98] });
    });
    b.mover('minute', 0, 0, 0.7, { spin: -0.36, axis: 'z' }, function () {
      b.add('box', 0.34, 0.86, 0, 0.2, 1.9, 0.08, C.INK, { r: [0, 0, -0.38] });
    });
    b.add('cyl', 0, 0, 0.75, 0.4, 0.16, 0.4, C.GOLD, { r: [HALF, 0, 0] });
    // a face behind as well, which stopped years ago and is still right twice a day
    b.push(0, 0, 0, 0, PI, 0); b.add('disc', 0, 0, 0.46, 4.7, 4.7, 0.2, '#fff8ea', { dec: 'clockface' });
    b.add('box', -0.46, 0.3, 0.6, 0.26, 1.2, 0.1, C.INK, { r: [0, 0, 0.98] });
    b.add('box', 0.34, 0.86, 0.66, 0.2, 1.9, 0.1, C.INK, { r: [0, 0, -0.38] }); b.pop(); b.pop();
  });
  prop('cuckooClock', [4, 7, 2.7], 'clock home hang story', { col: '#a8623a' }, function (b, o) {
    b.push(0, -3.95, 0); b.box(0, 0, 0, 3, 2.6, 1.6, o.col); b.push(0, 0, 0, 0, HALF, 0); b.up('pk_gable', 0, 2.5, 0, 1.6, 1.3, 3, o.col);
    [-1, 1].forEach(function (s) { b.rod([0, 3.86, 0], [0, 2.3, s * 1.9], 2.3, '#c8433a', { t: 'box', d: 0.24 }); }); b.pop();
    b.add('cyl', 0, 1.1, 0.8, 1.7, 0.16, 1.7, '#fff8ea', { r: [HALF, 0, 0] }); b.box(0, 1.1, 0.92, 0.1, 0.6, 0.06, C.INK);
    b.box(0.2, 1.06, 0.92, 0.4, 0.1, 0.06, C.INK); b.up('pk_portal', 0, 2.24, 0.8, 0.8, 0.94, 0.16, '#3a2a28');
    b.mover('cuckoo', 0, 2.5, 0.9, { bob: 0.05, rate: 1 }, function () {
      b.add('sph', 0, 0.1, 0.1, 0.5, 0.5, 0.6, '#ffd23f'); b.add('cone', 0, 0.12, 0.5, 0.16, 0.26, 0.16, '#ff8a2a', { r: [HALF, 0, 0] });
    });
    [-0.6, 0.6].forEach(function (x, i) {
      b.rod([x, 0, 0.3], [x, -1.6 - i * 0.7, 0.3], 0.06, C.GOLD); b.up('teardrop', x, -2.4 - i * 0.6, 0.3, 0.44, 0.9, 0.44, '#7a4a30');
    });
    b.add('cyl', 0, 3.72, -0.7, 0.3, 0.2, 0.3, C.IRON, { r: [HALF, 0, 0] }); b.pop();
  });
  prop('bath', [5.6, 5.1, 9], 'home furniture water', { col: '#ffffff', water: '#7ad0f4', ducks: 1 }, function (b, o) {
    b.box(0, 0.8, 0, 5, 2.6, 8.6, o.col, { t: 'pk_plump' }); b.box(0, 3.1, 0, 5.6, 0.5, 9, shade(o.col, -0.05), { t: 'pk_plump' });
    b.box(0, 3.46, 0, 4.3, 0.24, 7.6, o.water, { t: 'pk_plump' });
    [[-1.8, 3], [1.8, 3], [-1.8, -3], [1.8, -3]].forEach(function (q) { b.up('sph', q[0], 0, q[1], 1, 1.2, 1, C.GOLD, { m: 'metal' }); });
    b.up('cyl', 0, 3.4, -4, 0.34, 1.6, 0.34, C.GOLD, { m: 'metal' }); b.rod([0, 4.9, -4], [0, 4.8, -3], 0.34, C.GOLD, { m: 'metal' });
    [-0.8, 0.8].forEach(function (x) { b.up('cyl', x, 3.5, -4, 0.5, 0.5, 0.5, x < 0 ? '#e8433a' : '#2f8fd0'); });
    [[1, 2.2, 1.2], [-0.4, 2.7, 1], [0.5, 3, 0.8], [1.5, 1.4, 0.8]].forEach(function (q) {
      b.add('sph', q[0], 3.8, q[1], q[2], q[2] * 0.8, q[2], '#f4fbff');
    });
    if (o.ducks) b.put('rubberDuck', -0.6, 3.6, 0, { k: 0.2, yaw: 0.6 }); b.mark('seat', 0, 1.4, 1);
  });
  prop('toilet', [3, 5, 4.6], 'home furniture', { col: '#ffffff', seat: '#e8705a' }, function (b, o) {
    b.up('pk_taper', 0, 0, 0.2, 2, 1.8, 2.6, o.col); b.up('sph', 0, 1, 0.6, 2.7, 1.6, 3.4, o.col);
    b.up('pk_dough', 0, 2.2, 0.75, 2.6, 0.4, 3.3, o.seat); b.up('cyl', 0, 2.1, 0.75, 1.6, 0.24, 2.2, '#9ad8f0');
    b.box(0, 1.6, -1.5, 2.8, 2.9, 1.2, o.col, { t: 'rbox' }); b.box(0, 4.4, -1.5, 3, 0.4, 1.4, shade(o.col, -0.06));
    b.push(0, 2.5, -0.62, -0.1, 0, 0); b.add('cyl', 0, 1.2, 0, 2.4, 0.2, 2.6, o.seat, { r: [HALF, 0, 0] }); b.pop();
    b.add('sph', 1, 4.1, -0.84, 0.4, 0.3, 0.3, C.GOLD);
  });
  prop('washingMachine', [4.8, 5.6, 4.4], 'home furniture', { col: '#ffffff', lit: 1 }, function (b, o) {
    b.box(0, 0.2, 0, 4.8, 5.4, 4.2, o.col, { t: 'rbox' }); b.box(0, 0, 0, 4.4, 0.3, 3.8, C.INK);
    b.box(0, 4.4, 2, 4.4, 0.9, 0.24, shade(o.col, -0.12)); b.box(-1.3, 4.55, 2.08, 1.4, 0.6, 0.2, shade(o.col, -0.25));
    b.add('cyl', 1.5, 4.85, 2.14, 0.7, 0.3, 0.7, '#52a8c8', { r: [HALF, 0, 0] });
    b.add('sph', 0.5, 4.85, 2.12, 0.26, 0.26, 0.14, '#5ae08a', { glow: o.lit ? 1 : 0 });
    b.add('torus', 0, 2.4, 2.1, 3.4, 1.8, 3.4, '#c3cad4', { r: [HALF, 0, 0], m: 'metal' });
    b.add('cyl', 0, 2.4, 2, 2.7, 0.3, 2.7, '#7ab8e0', { r: [HALF, 0, 0] });
    b.mover('drum', 0, 2.4, 2.14, { spin: 3, axis: 'z' }, function () {
      [['#e8433a', 0.5, 0.3], ['#ffd23f', -0.5, 0.1], ['#8a5bd0', 0.1, -0.5]].forEach(function (q) {
        b.add('sph', q[1], q[2], 0, 1.1, 0.8, 0.24, q[0]);
      });
    });
    b.mark('top', 0, 5.6, 0);
  });
  prop('vacuum', [3.4, 8.8, 4.5], 'home tool', { col: any('#e8433a', '#8a5bd0', '#23a69a') }, function (b, o) {
    b.box(0, 0, 1.6, 3.4, 0.9, 1.8, C.INK, { t: 'rbox' }); b.box(0, 0.3, 1.7, 3, 0.9, 1.4, o.col, { t: 'rbox' });
    [-1.1, 1.1].forEach(function (x) { b.wheel(x, 0.6, -0.2, 1.2, 0.4, { hub: o.col }); }); b.push(0, 0.9, 0.6, -0.26, 0, 0);
    b.up('pk_pill', 0, 0, 0, 1.9, 4, 1.7, o.col); b.up('cyl', 0, 1.2, 0.36, 1.3, 1.7, 1.3, '#cfeefa', { m: 'glass', a: 0.5 });
    b.up('cyl', 0, 3.8, -0.1, 0.4, 4, 0.4, C.STEEL); b.add('arch', 0, 7.6, -0.1, 1.2, 1.2, 0.36, C.INK, { r: [0, HALF, 0] });
    b.box(0, 3.2, 0.7, 0.6, 0.4, 0.3, '#ffd23f'); b.pop(); b.rope([0.5, 4.8, -0.9], [1.3, 0.6, -1.4], 0.18, C.INK, { sag: 0.8, n: 5 });
  });
  prop('umbrella', [6.2, 6.4, 6.2], 'home small street weather rain', { col: any('#e8433a', '#2f8fd0', '#8a5bd0', '#42a04b') },
      function (b, o) {
    b.push(0, -0.35, 0); b.up('cyl', 0, 0.6, 0, 0.22, 5.4, 0.22, C.WOOD); b.add('arch', 0.3, 0.6, 0, 0.8, 0.5, 0.24, C.WOOD, { r: [0, 0, PI] });
    b.up('hemi', 0, 4.2, 0, 6, 2, 6, o.col, { dec: 'xm_parachute', dw: 1 }); b.up('cone', 0, 6.1, 0, 0.3, 0.6, 0.3, C.WOOD);
    each(8, function (i, a) { b.add('sph', sin(a) * 2.98, 4.24, cos(a) * 2.98, 0.24, 0.24, 0.24, C.GOLD); }); b.pop();
  });
  prop('umbrellaStand', [2.6, 5.4, 2.4], 'home small', { col: '#52a8c8' }, function (b, o) {
    b.up('pk_cup', 0, 0, 0, 2.4, 3.2, 2.4, o.col);
    [0.5, 2.5].forEach(function (y) { b.add('pk_band', 0, y, 0, 1.94 + y * 0.18, 0.24, 1.94 + y * 0.18, C.GOLD); });
    [[-0.36, 0.2, '#e8433a', 0.1], [0.4, 0.1, '#ffd23f', -0.08], [0, -0.5, '#8a5bd0', 0.02]].forEach(function (q) {
      b.push(q[0], 0.4, q[1], 0, 0, q[3]); b.up('pk_taper', 0, 0.3, 0, 0.8, 3.4, 0.8, q[2], { r: [PI, 0, 0] });
      b.up('cyl', 0, -0.2, 0, 0.16, 5, 0.16, C.WOOD); b.add('arch', 0.24, 4.8, 0, 0.7, 0.44, 0.2, C.WOOD); b.pop();
    });
  });
  prop('coatRack', [3.5, 9.3, 3.3], 'home furniture', { col: C.WOOD }, function (b, o) {
    each(4, function (i, a) { b.rod([0, 0.8, 0], [sin(a) * 1.4, 0.12, cos(a) * 1.4], 0.32, o.col); }); b.up('cyl', 0, 0.4, 0, 0.44, 8.4, 0.44, o.col);
    b.up('sph', 0, 8.6, 0, 0.7, 0.7, 0.7, o.col);
    each(4, function (i, a) { b.rod([0, 7.6, 0], [sin(a + 0.785) * 1.3, 8.2, cos(a + 0.785) * 1.3], 0.24, o.col); });
    b.up('cape', 0.86, 4.46, 0.86, 2, 3.8, 0.7, '#e8433a', { r: [0, 0.8, 0] }); b.add('sph', 0.94, 8.2, 0.94, 0.6, 0.4, 0.6, '#c8303a');
    b.up('cyl', -0.92, 8.1, 0.92, 1.9, 0.14, 1.9, '#3f6f5a'); b.up('pk_taper', -0.92, 8.2, 0.92, 1.2, 0.9, 1.2, '#3f6f5a');
    [[0, 5.2, 3], [0.36, 5.9, 2.3]].forEach(function (q) {
      b.box(-0.9 + q[0] * 0.7, q[1], -0.9 - q[0] * 0.7, 0.5, q[2], 0.18, '#ffd23f', { r: [0, 0.785, 0] });
    });
  });
  prop('door', [5.4, 9.3, 1.1], 'home gate furniture', { col: any('#e8705a', '#52a8c8', '#ffd76a', '#5aa86a'), open: 0, trim: '#ffffff' },
      function (b, o) {
    [-2.4, 2.4].forEach(function (x) { b.box(x, 0, 0, 0.6, 8.9, 0.9, o.trim); }); b.box(0, 8.6, 0, 5.4, 0.7, 1, o.trim);
    b.push(-2.1, 0.05, 0, 0, o.open ? -1.1 : 0, 0); b.box(2.1, 0, 0, 4.2, 8.6, 0.4, o.col);
    [[1.15, 5], [3.05, 5], [1.15, 0.9], [3.05, 0.9]].forEach(function (q) {
      b.box(q[0], q[1], 0, 1.4, 2.8 + (q[1] < 2 ? 0.4 : 0), 0.52, shade(o.col, 0.14));
    });
    [-0.36, 0.36].forEach(function (z) { b.add('sph', 3.8, 4.2, z, 0.44, 0.44, 0.44, C.GOLD, { m: 'metal' }); }); b.pop();
  });
  prop('stairs', [5, 8.1, 9.7], 'home building', { w: 5, n: 8, col: '#c98f56', carpet: '#d8584a' }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 8, 2, 20), w = o.w;
    for (var i = 0; i < n; i++) {
      var z = n * 0.6 - i * 1.2 - 0.6; b.box(0, 0, z, w, i + 1, 1.2, i % 2 ? o.col : shade(o.col, 0.06));
      b.box(0, i + 0.96, z + 0.04, w * 0.6, 0.1, 1.2, o.carpet); b.box(0, i + 0.02, z + 0.62, w * 0.6, 0.98, 0.12, shade(o.carpet, -0.12));
    }
    b.mark('top', 0, n + 0.06, -n * 0.6 + 0.6);
  });
  prop('radiator', [6, 4, 1], 'home wall', { col: '#ffffff' }, function (b, o) {
    each(9, function (i) { b.box(-2.56 + i * 0.64, 0.6, 0, 0.5, 3.4, 1, o.col, { t: 'rbox' }); });
    [1, 3.3].forEach(function (y) { b.box(0, y, 0, 5.4, 0.3, 0.5, shade(o.col, -0.12)); });
    [-2.4, 2.4].forEach(function (x) { b.box(x, 0, 0, 0.3, 0.8, 0.8, shade(o.col, -0.2)); });
    b.add('cyl', 2.95, 3.5, 0, 0.6, 0.5, 0.6, '#e8433a', { r: [0, 0, HALF] });
  });
  prop('ironingBoard', [2.4, 6.1, 8], 'home tool', { col: any('#52a8c8', '#ff9ec7') }, function (b, o) {
    b.rod([0, 4.4, 2], [0, 0.1, -2.4], 0.26, C.STEEL); b.rod([0, 4.4, -2.4], [0, 0.1, 2.2], 0.26, C.STEEL);
    [-2.4, 2.2].forEach(function (z) { b.box(0, 0, z, 2.4, 0.24, 0.24, C.STEEL); }); b.up('box', 0, 4.4, -1, 2.4, 0.44, 6, o.col);
    b.up('cyl', 0, 4.4, 2, 2.4, 0.43, 4, o.col); b.box(0, 4.84, -2.2, 1.3, 0.3, 2.2, '#d5dae2', { t: 'rbox', m: 'metal' });
    b.box(0, 5.1, -2.3, 1, 0.5, 1.6, '#e8433a', { t: 'rbox' }); b.add('arch', 0, 5.8, -2.3, 1.4, 0.6, 0.3, C.INK, { r: [0, HALF, 0] });
    b.mark('steam', 0, 5, -1);
  });
  prop('mopBucket', [2.8, 6.8, 2.8], 'home tool small', { col: '#ffd23f' }, function (b, o) {
    b.up('pk_cup', 0, 0, 0, 2.8, 2.3, 2.8, o.col); b.up('cyl', 0, 1.6, 0, 2.3, 0.24, 2.3, '#7ad0f4');
    [[0.6, 0.4], [-0.5, 0.5], [0.1, -0.6]].forEach(function (q) { b.add('sph', q[0], 1.9, q[1], 0.8, 0.6, 0.8, '#ffffff'); });
    b.rod([0.2, 1.2, -0.2], [1, 6.8, -0.9], 0.24, C.PALEWOOD);
    each(5, function (i, a) { b.add('pk_pill', 0.24 + sin(a) * 0.36, 1.5, -0.26 + cos(a) * 0.36, 0.3, 1.2, 0.3, '#f0f4f8'); });
  });
  prop('laundryBasket', [4.1, 3.5, 3.4], 'home small', { col: '#f0e2c0' }, function (b, o) {
    b.up('pk_trap', 0, 0, 0, 4, 2.4, 3, o.col, { r: [PI, 0, 0], dec: 'ea_wicker', dw: 1 }); b.box(0, 2.3, 0, 4.1, 0.3, 3.1, shade(o.col, -0.15));
    [['#e8433a', -0.9, 0.3, 1.8], ['#52b6ea', 0.8, -0.2, 1.9], ['#ffd23f', 0, 0.6, 1.4], ['#ffffff', 0.2, -0.6, 1.6]].forEach(function (q, i) {
      b.add('sph', q[1], 2.7 + (i % 2) * 0.3, q[2], q[3], 1, q[3] * 0.8, q[0]);
    });
    b.add('stocking', 1.1, 2.1, 1.6, 0.9, 1.6, 0.24, '#ff9ec7', { r: [0.14, 0, 0.1] });
  });
  prop('fishbowl', [3.3, 3.2, 3.3], 'home small pet', {}, function (b) {
    b.up('cyl', 0, 0, 0, 2, 0.3, 2, '#52a8c8'); b.up('sph', 0, 0.3, 0, 2.3, 0.5, 2.3, '#ffd76a');
    b.mover('fish', 0, 1.6, 0, { spin: 0.7 }, function () {
      b.add('pk_fish', 0.1, 0, 0.7, 1.1, 0.56, 0.2, '#ff8a2a'); b.add('sph', 0.44, 0.06, 0.82, 0.14, 0.14, 0.08, C.INK);
    });
    b.add('leaf', -0.6, 1.4, -0.4, 0.4, 1.4, 0.08, '#4fae4b', { r: [0, 0, 0.2] });
    b.up('sph', 0, 0.16, 0, 3.4, 3, 3.4, '#bfe8f8', { m: 'glass', a: 0.35 }); b.add('torus', 0, 3, 0, 2.2, 0.9, 2.2, '#e8f6fc');
  });


  // ================================================ the toy box, and under the bed
  /* Built for a player the height of a toy figure. */
  prop('sock', [10, 15.9, 3.1], 'giant home cloth', { col: any('#e8705a', '#52a8c8', '#8fca75', '#b08ae0'), lie: 0 }, function (b, o) {
    if (o.lie) b.push(0, 1.2, 6, -HALF, 0, 0); else b.push(0, 0, 0, -0.05, 0, 0); b.up('stocking', 0, 0, 0, 9.6, 15.4, 2.2, o.col);
    b.box(-1.5, 13.2, 0, 5.4, 2.6, 2.5, shade(o.col, 0.45), { t: 'rbox' });
    [6.6, 9, 11.4].forEach(function (y) { b.box(-1.7, y, 0, 4.9, 0.8, 2.32, shade(o.col, 0.45)); });
    b.add('sph', 3.7, 2.6, 0, 3, 3.6, 2.4, shade(o.col, 0.45)); b.pop();
  });
  prop('slipper', [6, 6.7, 12.6], 'giant home cloth', { col: any('#e8705a', '#8a6ad0', '#52a8c8'), bunny: 1 }, function (b, o) {
    b.box(0, 0, 0, 5.8, 0.9, 12.6, '#8a5a3a', { t: 'pk_plump' }); b.box(0, 0.7, -0.7, 5.4, 0.7, 10.6, '#fff3dc', { t: 'pk_plump' });
    b.up('hemi', 0, 0.8, 2.9, 6, 3.6, 6.6, o.col); b.add('torus', 0, 1.5, -1.2, 5.6, 4, 9, shade(o.col, 0.4));
    if (o.bunny) {
      [-1.3, 1.3].forEach(function (x) {
        b.add('bunnyear', x, 5, 2.4, 1.7, 3.6, 0.6, o.col, { r: [-0.3, 0, -x * 0.16] });
        b.add('bunnyear', x, 4.9, 2.72, 1, 2.7, 0.3, '#ffc4d6', { r: [-0.3, 0, -x * 0.16] });
      });
      b.face(0, 3.1, 5.4, 3.2, { cheek: '#ff9ab0' }); b.add('sph', 0, 2.8, 5.7, 0.6, 0.5, 0.4, '#ff7f9a');
    }
    b.mark('seat', 0, 1.6, -2.4);
  });
  prop('button', [4, 0.7, 4], 'giant home small flat', { col: any('#e8433a', '#52b6ea', '#ffd23f', '#8fca45', '#b07af0', '#f4f1e6'), stand: 0 },
      function (b, o) {
    if (o.stand) b.push(0, 2, 0, HALF, 0, 0); else b.push(0, 0.3, 0); b.add('cyl', 0, 0, 0, 4, 0.6, 4, o.col);
    b.add('torus', 0, 0.24, 0, 4, 1.8, 4, shade(o.col, 0.16));
    [[-0.5, -0.5], [0.5, -0.5], [-0.5, 0.5], [0.5, 0.5]].forEach(function (q) { b.add('cyl', q[0], 0, q[1], 0.6, 0.66, 0.6, shade(o.col, -0.5)); });
    b.pop();
  });
  prop('coin', [4.1, 4.1, 0.7], 'giant treasure small', { col: C.GOLD, stand: 1 }, function (b, o) {
    if (o.stand) b.push(0, 2.05, 0); else b.push(0, 0.34, 0, -HALF, 0, 0); b.add('cyl', 0, 0, 0, 4, 0.5, 4, o.col, { r: [HALF, 0, 0], m: 'metal' });
    b.add('pk_band', 0, 0, 0, 4.1, 0.68, 4.1, shade(o.col, 0.15), { r: [HALF, 0, 0], m: 'metal' });
    [-1, 1].forEach(function (s) { b.add('star', 0, 0, s * 0.26, 2.2, 2.1, 0.2, shade(o.col, 0.25), { m: 'metal' }); }); b.pop();
  });
  prop('coinStack', [4.3, 4.8, 4.2], 'giant treasure small', { col: C.GOLD, n: 8 }, function (b, o, r) {
    var n = PK.clamp(Math.round(o.n) || 8, 1, 20);
    for (var i = 0; i < n; i++) {
      var x = r.range(-0.16, 0.16), z = r.range(-0.16, 0.16);
      b.up('cyl', x, i * 0.6, z, 4, 0.56, 4, i % 2 ? shade(o.col, -0.1) : o.col, { m: 'metal' });
    }
    b.mark('top', 0, n * 0.6, 0);
  });
  prop('marble', [3, 3, 2.9], 'giant toy small ball', { col: any('#52b6ea', '#e8433a', '#8fca45', '#b07af0', '#ff9f2e') }, function (b, o) {
    b.up('sph', 0, 0, 0, 3, 3, 3, shade(o.col, 0.55), { m: 'glass', a: 0.55 }); b.add('sph', 0, 1.5, 0, 0.7, 2.6, 1.9, o.col, { r: [0.4, 0.4, 0.5] });
    b.add('sph', 0, 1.5, 0, 1.9, 2.5, 0.6, shade(o.col, -0.25), { r: [0.4, 0.4, 0.5] });
  });
  prop('marbles', [8.3, 3, 6.2], 'giant toy small ball', {}, function (b) {
    [[-2.6, 0, 1, '#52b6ea'], [1.4, -1.2, 0.9, '#e8433a'], [0.2, 2, 0.8, '#ffd23f'], [3.2, 1.4, 0.7, '#8fca45'],
        [-1.4, -2.2, 0.62, '#b07af0']].forEach(function (q) {
      b.put('marble', q[0], 0, q[1], { k: q[2], col: q[3] });
    });
  });
  prop('toyCar', [5, 3.6, 7.7], 'giant toy vehicle small', { col: any('#e8433a', '#ffd23f', '#42a04b', '#2f8fd0') }, function (b, o) {
    b.box(0, 0.8, 0, 4.2, 1.5, 7.6, o.col, { t: 'pk_plump' }); b.box(0, 1.9, -0.5, 3.5, 1.7, 4, shade(o.col, 0.2), { t: 'pk_plump' });
    b.box(0, 2.3, -0.5, 3.6, 0.8, 3.4, '#fff3dc', { t: 'rbox' });
    [[-2, 2.3], [2, 2.3], [-2, -2.3], [2, -2.3]].forEach(function (q) {
      b.add('cyl', q[0], 0.95, q[1], 1.9, 0.8, 1.9, C.PALEWOOD, { r: [0, 0, HALF] });
      b.add('cyl', q[0] * 1.06, 0.95, q[1], 0.6, 0.8, 0.6, '#e8433a', { r: [0, 0, HALF] });
    });
    [-1.2, 1.2].forEach(function (x) { b.add('sph', x, 1.6, 3.7, 0.7, 0.7, 0.4, '#fff3b0'); });
    b.add('arch', 0, 1.3, 3.76, 1.1, 0.5, 0.2, C.INK, { r: [0, 0, PI] });
  });
  prop('toyTrain', [3.7, 5.3, 16.2], 'giant toy vehicle rail', { cols: ['#e8433a', '#2f8fd0', '#ffd23f', '#42a04b'] }, function (b, o) {
    function c(i) { return o.cols[i % o.cols.length] || '#e8433a'; } b.push(0, 0, 4.8); b.box(0, 1, -0.1, 3.2, 0.7, 6.4, c(3));
    b.add('cyl', 0, 2.8, 1.1, 2.6, 3.6, 2.6, c(0), { r: [HALF, 0, 0] }); b.add('cyl', 0, 2.8, 3, 2.7, 0.4, 2.7, c(2), { r: [HALF, 0, 0] });
    b.face(0, 2.9, 3.2, 1.9, {}); b.up('pk_taper', 0, 3.8, 2, 1.2, 1.5, 1.2, c(2), { r: [PI, 0, 0] }); b.box(0, 1.6, -1.8, 3.1, 3.2, 2.4, c(1));
    b.box(0, 4.7, -1.8, 3.6, 0.5, 3, c(0), { t: 'rbox' }); b.box(0, 2.9, -1.8, 3.2, 1.2, 1.3, '#fff3dc');
    [-1.6, 1.6].forEach(function (x) { [2, 0, -2].forEach(function (z) { b.add('cyl', x, 0.8, z, 1.6, 0.5, 1.6, c(2), { r: [0, 0, HALF] }); }); });
    b.pop();
    [[-1.6, 1], [-6.2, 3]].forEach(function (q, i) {
      b.push(0, 0, q[0]); b.box(0, 1, 0, 3.2, 1.8, 3.6, c(q[1])); b.box(0, 0.9, 2.1, 0.4, 0.4, 1.2, C.WOOD);
      [-1.6, 1.6].forEach(function (x) { [1, -1].forEach(function (z) { b.add('cyl', x, 0.7, z, 1.4, 0.5, 1.4, c(2), { r: [0, 0, HALF] }); }); });
      if (i) b.put('letterBlock', 0, 2.7, 0, { k: 0.6 });
      else [[-0.7, 0], [0.7, 0.5], [0, -0.8]].forEach(function (p, j) { b.add('sph', p[0], 3.2, p[1], 1.5, 1.5, 1.5, c(j)); }); b.pop();
    });
  });
  prop('teddy', [10.2, 13.1, 8.3], 'giant toy friendly', { col: any('#c98a4a', '#a8704a', '#e0b078', '#d99ab0'), bow: '#e8433a' }, function (b, o) {
    var c = o.col, l = shade(c, 0.45); b.up('sph', 0, 0, 0, 7, 7, 6, c); b.add('sph', 0, 3.4, 1.4, 4.6, 5, 4, l);
    [-1, 1].forEach(function (s) {
      b.add('sph', s * 2.9, 1.5, 3, 3, 3, 4.6, c); b.add('sph', s * 2.9, 1.5, 5, 2, 2, 0.8, l);
      b.add('sph', s * 3.7, 4.8, 1, 2.3, 4, 2.4, c, { r: [-0.6, 0, s * 0.5] }); b.add('sph', s * 2.3, 11.8, -0.2, 2.6, 2.6, 1.5, c);
      b.add('sph', s * 2.3, 11.8, 0.4, 1.5, 1.5, 0.9, l);
    });
    b.add('sph', 0, 9.2, 0.2, 6.6, 6, 5.8, c); b.add('sph', 0, 8.4, 2.6, 3, 2.3, 2, l); b.add('sph', 0, 9, 3.5, 1, 0.7, 0.6, C.INK);
    b.add('arch', 0, 8.2, 3.52, 1.1, 0.5, 0.2, C.INK, { r: [0, 0, PI] });
    [-1.4, 1.4].forEach(function (x) {
      b.add('sph', x, 10, 2.8, 0.7, 0.8, 0.4, C.INK); b.add('sph', x + 0.14, 10.2, 3, 0.24, 0.24, 0.1, '#ffffff', { glow: 0.6 });
    });
    b.add('bowtie', 0, 6.2, 2.8, 3, 1.7, 0.8, o.bow); b.add('sph', 0, 6.2, 3.1, 0.8, 0.8, 0.6, shade(o.bow, -0.15));
  });
  prop('alarmClock', [7.5, 9.8, 3.4], 'giant home clock', { col: any('#e8433a', '#52b6ea', '#ffd23f') }, function (b, o) {
    [-1.9, 1.9].forEach(function (x) { b.rod([x, 1.4, 0], [x * 1.5, 0.2, 0], 0.7, C.INK); }); b.push(0, 4.4, 0);
    b.add('cyl', 0, 0, 0, 7.2, 3, 7.2, o.col, { r: [HALF, 0, 0] });
    b.add('pk_band', 0, 0, 1.4, 7.5, 0.5, 7.5, '#d5dae2', { r: [HALF, 0, 0], m: 'metal' });
    b.add('disc', 0, 0, 1.5, 6.4, 6.4, 0.24, '#fff8ea', { dec: 'clockface' });
    b.mover('hour', 0, 0, 1.7, { spin: -0.03, axis: 'z' }, function () { b.add('box', -0.62, 0.4, 0, 0.34, 1.6, 0.1, C.INK, { r: [0, 0, 0.98] }); });
    b.mover('minute', 0, 0, 1.8, { spin: -0.36, axis: 'z' }, function () { b.add('box', 0.5, 1.2, 0, 0.26, 2.7, 0.1, C.INK, { r: [0, 0, -0.39] }); });
    b.add('cyl', 0, 0, 1.8, 0.5, 0.2, 0.5, o.col, { r: [HALF, 0, 0] });
    [-1, 1].forEach(function (s) {
      b.push(s * 2.2, 3.6, 0, 0, 0, -s * 0.5); b.up('hemi', 0, 0, 0, 2.9, 1.5, 2.9, '#ffd76a', { m: 'metal' });
      b.up('cyl', 0, -0.6, 0, 0.4, 0.8, 0.4, C.INK); b.pop();
    });
    b.mover('hammer', 0, 3.6, 0, { swing: 0.2, rate: 5, axis: 'z' }, function () {
      b.up('cyl', 0, 0, 0, 0.24, 1.4, 0.24, C.INK); b.add('cyl', 0, 1.4, 0, 0.7, 1, 0.7, C.INK, { r: [0, 0, HALF] });
    });
    b.pop();
  });
  prop('plugSocket', [11.3, 8, 4.7], 'giant home wall lopsided', { col: '#ffffff', plug: 1 }, function (b, o) {
    b.box(0, 0, -0.6, 8, 8, 0.8, o.col, { t: 'rbox' }); b.box(0, 0.6, -0.2, 6.8, 6.8, 0.3, shade(o.col, -0.05), { t: 'rbox' });
    [[-1.5, 5], [1.5, 5]].forEach(function (q) { b.add('box', q[0], q[1], 0, 0.6, 1.4, 0.16, C.INK); });
    b.up('pk_portal', 0, 2, 0, 1.1, 1.2, 0.16, C.INK); b.add('arch', 0, 1.5, 0, 2, 0.7, 0.16, shade(o.col, -0.3), { r: [0, 0, PI] });
    if (o.plug) {
      b.box(6, 0, 1.6, 2.6, 2.4, 2, C.INK, { t: 'rbox' });
      [-0.6, 0.6].forEach(function (x) { b.box(6 + x, 2.4, 1.6, 0.3, 1.3, 0.5, C.GOLD, { m: 'metal' }); });
      wire(b, [[6, 0.4, 0.8], [6.4, 0.24, -0.4], [5, 0.24, -1.6], [2, 0.24, -1.9]], 0.5, C.INK);
    }
  });
  prop('dustBunny', [4.5, 3.2, 3.5], 'giant home friendly small', { col: any('#b8b4c0', '#a8b0bc', '#c4b8b0') }, function (b, o) {
    b.up('sph', 0, 0, 0, 3.2, 2.9, 3.2, o.col);
    each(12, function (i) {
      var y = 1 - (i + 0.5) / 6, a = i * 2.4, d = Math.sqrt(1 - y * y);
      b.add('sph', sin(a) * d * 1.3, 1.5 + y * 1.2, cos(a) * d * 1.3, 1.1, 1, 1.1, shade(o.col, i % 3 * 0.1 - 0.05));
    });
    b.face(0, 1.9, 1.66, 2.2, { cheek: '#ff9ab0', round: 1.7 });
    [[-1.1, 2, -1], [1.5, 1.2, 1]].forEach(function (q, i) {
      b.rod([q[0], q[1], 0.6], [q[0] + q[2] * 0.9, q[1] + 1.1, 0.9], 0.1, i ? '#e8433a' : '#52b6ea');
    });
  });
  prop('bobbin', [5.5, 5, 4.2], 'giant home craft small', { col: any('#e8433a', '#52b6ea', '#ffd23f', '#8fca45', '#b07af0') }, function (b, o) {
    [0, 4.2].forEach(function (y) { b.up('cyl', 0, y, 0, 4, 0.8, 4, C.PALEWOOD); }); b.up('cyl', 0, 0.7, 0, 3.2, 3.6, 3.2, o.col);
    [1.2, 2, 2.8, 3.6].forEach(function (y) { b.add('pk_band', 0, y, 0, 3.34, 0.2, 3.34, shade(o.col, -0.2)); });
    b.up('cyl', 0, 4.94, 0, 1, 0.1, 1, C.INK); b.rope([1.7, 1.2, 0.4], [3.4, 0.1, 2.2], 0.14, o.col, { sag: 0.3, n: 4 }); b.mark('top', 0, 5, 0);
  });
  prop('safetyPin', [8.8, 2.6, 0.8], 'giant home craft small', { col: '#d5dae2' }, function (b, o) {
    b.push(0, 0.05, 0); b.add('torus', -3.5, 0.9, 0, 1.9, 1.7, 1.9, o.col, { r: [HALF, 0, 0], m: 'metal' });
    b.rod([-3.4, 0.2, 0], [3.4, 0.2, 0], 0.32, o.col, { m: 'metal' }); b.rod([-3.4, 1.6, 0], [3.2, 2, 0], 0.26, o.col, { m: 'metal' });
    b.box(3.5, 0, 0, 1.7, 2.5, 0.8, '#ffd23f', { t: 'pk_plump' }); b.pop();
  });
  prop('key', [3.6, 9, 1], 'giant home small treasure', { col: C.GOLD, lie: 0 }, function (b, o) {
    if (o.lie) b.push(0, 0.5, 4.5, -HALF, 0, 0); b.add('torus', 0, 7.2, 0, 3.6, 3, 3.6, o.col, { r: [HALF, 0, 0], m: 'metal' });
    b.add('heart', 0, 7.14, 0, 2.3, 2.24, 0.34, shade(o.col, 0.2), { m: 'metal' }); b.up('cyl', 0, 0, 0, 0.7, 5.8, 0.7, o.col, { m: 'metal' });
    [5, 0.1].forEach(function (y) { b.up('cyl', 0, y, 0, 1, 0.4, 1, shade(o.col, 0.15), { m: 'metal' }); });
    [[0.5, 1.4], [1.5, 1.1], [2.4, 1.4]].forEach(function (q) { b.box(q[1] / 2, q[0], 0, q[1], 0.6, 0.4, o.col, { m: 'metal' }); });
    if (o.lie) b.pop();
  });
  prop('glasses', [11.2, 4.6, 9.4], 'giant home small', { col: any('#3a2a28', '#e8433a', '#2f6fb8') }, function (b, o) {
    [-1, 1].forEach(function (s) {
      b.add('torus', s * 3.1, 2.3, 4, 4.8, 2.4, 4.6, o.col, { r: [HALF, 0, 0] });
      b.add('cyl', s * 3.1, 2.3, 4, 4, 0.16, 3.8, '#cfeefa', { r: [HALF, 0, 0], m: 'glass', a: 0.4 });
      b.rod([s * 5.4, 3.4, 4], [s * 5.4, 3.3, -3.4], 0.44, o.col, { t: 'rbox' });
      b.rod([s * 5.4, 3.4, -3.2], [s * 5.4, 1.4, -5], 0.44, o.col, { t: 'rbox' });
    });
    b.add('arch', 0, 2.9, 4, 1.7, 0.8, 0.5, o.col);
  });
  prop('matchbox', [9, 2.3, 4.5], 'giant home small', { text: 'LUCKY', col: '#ffd23f' }, function (b, o) {
    b.box(0, 0, 0, 7, 2.2, 4.4, o.col); [-1, 1].forEach(function (s) { b.box(0, 0.4, s * 2.18, 7.04, 1.4, 0.1, '#7a4a3a'); });
    b.push(0, 2.24, 0, -HALF, 0, 0); b.add('box', 0, 0, 0, 5.4, 3, 0.1, o.col, { dec: K.sign(o.text, o.col, '#c8202c', 5.4 / 3) }); b.pop();
    b.box(2.2, 0.2, 0, 5, 1.8, 4, '#f4f1e6');
    [-1, 0, 1].forEach(function (z) {
      b.box(4.4, 1.1, z * 1.1, 1.4, 0.4, 0.4, C.PALEWOOD); b.add('sph', 5.1, 1.3, z * 1.1, 0.7, 0.66, 0.66, '#e8433a');
    });
  });
  prop('battery', [2.8, 8, 2.9], 'giant home small', { col: '#ffb81f', lie: 0 }, function (b, o) {
    longways(b, o, 8, 1.4, function () {
      b.up('cyl', 0, 0, 0, 2.8, 5, 2.8, C.INK); b.up('cyl', 0, 5, 0, 2.8, 2.3, 2.8, o.col);
      b.up('cyl', 0, 7.2, 0, 2.6, 0.3, 2.6, '#d5dae2', { m: 'metal' }); b.up('cyl', 0, 7.4, 0, 1.1, 0.6, 1.1, '#d5dae2', { m: 'metal' });
      b.add('bolt', 0, 2.6, 1.36, 1.3, 2.8, 0.24, o.col);
    });
  });
  prop('comb', [12, 3.9, 0.7], 'giant home small', { col: any('#ff7fae', '#52b6ea', '#8fca45') }, function (b, o) {
    b.box(0, 2.5, 0, 12, 1.4, 0.7, o.col, { t: 'rbox' });
    each(15, function (i) { b.box(-5.5 + i * 0.786, 0, 0, i === 0 || i === 14 ? 0.7 : 0.36, 2.7, 0.44, o.col); });
  });
  prop('thimble', [3.2, 3.4, 3.2], 'giant home craft small', { col: '#c3cad4' }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 3, 2.6, 3, o.col, { m: 'metal', dec: 'pk_dots', dw: 1 });
    b.up('hemi', 0, 2.5, 0, 2.04, 0.9, 2.04, o.col, { m: 'metal' }); b.add('pk_band', 0, 0.2, 0, 3.2, 0.4, 3.2, shade(o.col, 0.2), { m: 'metal' });
  });
  /* the brick everything here is descended from */
  prop('brick', [7.9, 3.4, 3.9], 'giant toy small', { col: any('#e8433a', '#2f8fd0', '#ffd23f', '#42a04b', '#ffffff'), nx: 4, nz: 2 },
      function (b, o) {
    var nx = PK.clamp(Math.round(o.nx) || 4, 1, 10), nz = PK.clamp(Math.round(o.nz) || 2, 1, 10);
    b.box(0, 0, 0, nx * 2 - 0.06, 2.9, nz * 2 - 0.06, o.col);
    for (var i = 0; i < nx; i++) for (var j = 0; j < nz; j++) b.up('cyl', (i - (nx - 1) / 2) * 2, 2.88, (j - (nz - 1) / 2) * 2, 1.24, 0.5, 1.24,
        o.col);
    b.mark('top', 0, 2.9, 0);
  });
  prop('bricks', [11.2, 9.2, 8.5], 'giant toy', { cols: ['#e8433a', '#2f8fd0', '#ffd23f', '#42a04b'] }, function (b, o) {
    function c(i) { return o.cols[i % o.cols.length] || '#e8433a'; } b.put('brick', -1.6, 0, -2.2, { col: c(0) });
    b.put('brick', 1.4, 2.9, -2.2, { col: c(1), nx: 3 }); b.put('brick', 0.4, 5.8, -2.2, { col: c(2), nx: 2 });
    b.put('brick', 3, 0, 1.7, { col: c(3), nx: 2, yaw: 0.5 });
  });
  prop('jigsaw', [4.8, 7.6, 0.8], 'giant toy small', { col: any('#ff8a7a', '#ffd23f', '#52b6ea', '#8fca75'), lie: 0 }, function (b, o) {
    if (o.lie) b.push(0, 0.3, 3.8, -HALF, 0, 0); b.up('pk_puzzle', 0, 0, 0, 4.8, 7.6, 0.8, o.col); if (o.lie) b.pop();
  });
  prop('dice', [3.1, 3, 3.1], 'giant toy small', { col: any('#e8433a', '#ffffff', '#2f8fd0', '#ffd23f') }, function (b, o) {
    var p = PK.color.luma(o.col) > 0.8 ? C.INK : '#ffffff', q = 0.72; b.box(0, 0, 0, 3, 3, 3, o.col, { t: 'pk_plump' });
    [[0, [[0, 0]]], [1, [[-q, q], [q, -q]]], [2, [[-q, q], [0, 0], [q, -q]]], [3, [[-q, q], [q, q], [-q, -q], [q, -q]]]].forEach(function (f) {
      b.push(0, 1.5, 0, 0, f[0] * HALF, 0); f[1].forEach(function (d) { b.add('sph', d[0], d[1], 1.44, 0.56, 0.56, 0.2, p); }); b.pop();
    });
    [[-q, -q], [q, q], [-q, q], [q, -q], [0, 0]].forEach(function (d) { b.add('sph', d[0], 2.94, d[1], 0.56, 0.2, 0.56, p); });
  });
  prop('domino', [3, 6, 0.9], 'giant toy small', { col: '#2a2d38', a: any(1, 2, 3), b: any(2, 3) }, function (b, o) {
    b.box(0, 0, 0, 3, 6, 0.9, o.col, { t: 'rbox' }); b.box(0, 2.94, 0.44, 2.4, 0.12, 0.1, '#ffffff');
    var P = { 1: [[0, 0]], 2: [[-0.7, 0.7], [0.7, -0.7]], 3: [[-0.7, 0.7], [0, 0], [0.7, -0.7]],
        4: [[-0.7, 0.7], [0.7, 0.7], [-0.7, -0.7], [0.7, -0.7]], 5: [[-0.7, 0.7], [0.7, 0.7], [-0.7, -0.7], [0.7, -0.7], [0, 0]] };
    [[o.a, 4.5], [o.b, 1.5]].forEach(function (h) {
      (P[h[0]] || P[1]).forEach(function (d) { b.add('cyl', d[0], h[1] + d[1], 0.42, 0.6, 0.12, 0.6, '#ffffff', { r: [HALF, 0, 0] }); });
    });
  });
  prop('playingCard', [5, 7.2, 0.8], 'giant toy small story', { suit: any('heart', 'diamond'), lie: 0 }, function (b, o) {
    if (o.lie) b.push(0, 0.1, 3.7, -HALF, 0, 0); else b.push(0, 0, 0, -0.08, 0, 0); b.box(0, 0, 0, 5, 7.2, 0.16, '#fffdf6');
    b.box(0, 0.3, 0.03, 4.4, 6.6, 0.16, '#ffffff'); b.box(0, 0.4, -0.04, 4.2, 6.4, 0.16, '#2f6fd4', { dec: 'harlequin', dw: 1 });
    function s(x, y, k) {
      if (o.suit === 'diamond') b.add('box', x, y, 0.1, k * 0.72, k * 0.72, 0.12, '#e8283a', { r: [0, 0, PI / 4] });
      else b.add('heart', x, y, 0.1, k, k * 0.98, 0.14, '#e8283a');
    }
    s(0, 3.6, 2.4); s(-1.7, 6.2, 0.7); s(1.7, 1, 0.7); b.pop();
  });
  prop('cardTower', [10.3, 12.7, 4.8], 'giant toy story', {}, function (b) {
    [[0, 2], [6.38, 1]].forEach(function (lv, l) {
      for (var i = 0; i < 2 - l; i++) {
        var x = (i - (1 - l) / 2) * 5.4;
        [-1, 1].forEach(function (s) {
          b.push(x + s * 1.24, lv[0] + 3.13, 0, 0, HALF, 0); b.push(0, 0, 0, -s * 0.36, 0, 0); b.box(0, -3.3, 0, 4.8, 6.7, 0.12, '#fffdf6');
          b.box(0, -2.9, 0, 4, 5.9, 0.2, (i + l) % 2 ? '#2f6fd4' : '#e8433a', { dec: 'harlequin' }); b.pop(); b.pop();
        });
      }
      if (!l) b.box(0, 6.26, 0, 7.4, 0.12, 4.8, '#fffdf6');
    });
  });
  function chess(b, o, h, top) {
    b.up('cyl', 0, 0, 0, 3.4, 0.6, 3.4, o.col); b.up('cyl', 0, 0.5, 0, 2.8, 0.5, 2.8, shade(o.col, -0.1));
    b.up('pk_taper', 0, 0.9, 0, 2.4, h, 2.4, o.col); b.up('cyl', 0, 0.8 + h, 0, 2.2, 0.4, 2.2, shade(o.col, -0.1)); top(1.1 + h);
  }
  prop('chessPawn', [3.4, 5.4, 3.3], 'giant toy small story', { col: any('#fff3dc', '#3a3440') }, function (b, o) {
    chess(b, o, 2, function (y) { b.up('sph', 0, y - 0.1, 0, 2.4, 2.4, 2.4, o.col); });
  });
  prop('chessKing', [3.4, 9.5, 3.3], 'giant toy story', { col: any('#fff3dc', '#3a3440') }, function (b, o) {
    chess(b, o, 4.4, function (y) {
      b.up('pk_taper', 0, y, 0, 2.6, 1.8, 2.6, o.col, { r: [PI, 0, 0] }); b.up('hemi', 0, y + 1.7, 0, 2.5, 0.8, 2.5, o.col);
      b.box(0, y + 2.3, 0, 0.5, 1.7, 0.5, C.GOLD); b.box(0, y + 2.9, 0, 1.4, 0.5, 0.5, C.GOLD);
    });
  });
  prop('chessKnight', [3.4, 7, 4.5], 'giant toy story', { col: any('#fff3dc', '#3a3440') }, function (b, o) {
    chess(b, o, 1, function (y) {
      b.rod([0, y - 0.2, -0.5], [0, y + 3, 0.1], 1.8, o.col, { t: 'rbox', d: 2 });
      b.add('rbox', 0, y + 3.2, 1.1, 1.5, 1.5, 3, o.col, { r: [0.45, 0, 0] });
      b.rod([0, y + 0.6, -1.4], [0, y + 4, -0.7], 0.5, shade(o.col, -0.25), { t: 'box', d: 0.7 });
      [-0.44, 0.44].forEach(function (x) {
        b.up('cone', x, y + 3.9, 0, 0.5, 1, 0.5, o.col);
        b.add('sph', x * 1.75, y + 3.5, 0.9, 0.2, 0.4, 0.4, PK.color.luma(o.col) > 0.5 ? C.INK : '#ffffff');
      });
    });
  });
  prop('yoyo', [5.2, 3.5, 2.2], 'giant toy small lopsided', { col: any('#e8433a', '#52b6ea', '#8fca45'), col2: '#ffd23f' }, function (b, o) {
    [-1, 1].forEach(function (s) {
      b.add('cyl', 0, 1.8, s * 0.6, 3.6, 0.8, 3.6, o.col, { r: [HALF, 0, 0] });
      b.add('cyl', 0, 1.8, s * 0.94, 2.4, 0.2, 2.4, o.col2, { r: [HALF, 0, 0] }); b.add('star', 0, 1.8, s * 1.04, 1.5, 1.43, 0.1, o.col);
    });
    b.add('cyl', 0, 1.8, 0, 1.4, 1, 1.4, '#fff3dc', { r: [HALF, 0, 0] }); b.rope([0.7, 1.9, 0], [3.4, 0.1, 1], 0.1, '#fff3dc', { sag: 0.5, n: 5 });
  });
  prop('spinningTop', [4.7, 5.5, 4.7], 'giant toy small', { cols: ['#e8433a', '#ffd23f', '#52b6ea', '#8fca45'] }, function (b, o) {
    function c(i) { return o.cols[i % o.cols.length] || '#e8433a'; }
    b.mover('top', 0, 0, 0, { spin: 9 }, function () {
      b.push(0, 0, 0, 0, 0, 0.1); b.up('cone', 0, 0, 0, 1.4, 1.2, 1.4, C.STEEL, { r: [PI, 0, 0], m: 'metal' });
      b.up('pk_taper', 0, 0.8, 0, 4.2, 1.5, 4.2, c(0), { r: [PI, 0, 0] }); b.up('cyl', 0, 2.2, 0, 4.3, 0.5, 4.3, c(1));
      b.up('pk_taper', 0, 2.6, 0, 4.2, 1.2, 4.2, c(2)); b.up('cyl', 0, 3.7, 0, 0.5, 1.3, 0.5, C.PALEWOOD);
      b.up('sph', 0, 4.8, 0, 0.8, 0.7, 0.8, c(3)); each(4, function (i, a) { b.add('sph', sin(a) * 2, 2.46, cos(a) * 2, 0.7, 0.6, 0.7, c(i + 2)); });
      b.pop();
    });
  });
  prop('toyRobot', [6.7, 9.5, 3.9], 'giant toy friendly', { col: any('#52a8c8', '#e8705a', '#9aa5b5'), lit: 1 }, function (b, o) {
    [-1.1, 1.1].forEach(function (x) {
      b.box(x, 0, 0.2, 1.7, 0.8, 2.6, C.IRON, { t: 'rbox' }); b.box(x, 0.7, 0, 1.1, 1.4, 1.3, shade(o.col, -0.2));
    });
    b.box(0, 2, 0, 4, 3.6, 2.8, o.col, { t: 'rbox' }); b.box(0, 2.7, 1.36, 2.6, 1.8, 0.2, '#2a2f3a');
    [['#ff5a5a', -0.7], ['#ffd84a', 0], ['#5ae08a', 0.7]].forEach(function (q) {
      b.add('sph', q[1], 3.9, 1.5, 0.44, 0.44, 0.24, q[0], { glow: o.lit ? 1 : 0 });
    });
    b.add('cog', 0, 3.1, 1.5, 0.8, 0.8, 0.14, C.GOLD); b.box(0, 5.5, 0, 1.2, 0.5, 1.2, C.IRON);
    b.box(0, 5.9, 0, 3.4, 2.4, 2.6, shade(o.col, 0.15), { t: 'rbox' });
    [-0.8, 0.8].forEach(function (x) {
      b.add('cyl', x, 7.2, 1.3, 0.9, 0.3, 0.9, '#fff6c8', { r: [HALF, 0, 0], glow: o.lit ? 0.9 : 0 });
      b.add('cyl', x, 7.2, 1.42, 0.4, 0.2, 0.4, C.INK, { r: [HALF, 0, 0] });
    });
    b.box(0, 6.2, 1.28, 1.6, 0.36, 0.16, C.INK);
    [-1, 1].forEach(function (s) {
      b.add('cyl', s * 1.8, 7.1, 0, 0.8, 0.5, 0.8, C.GOLD, { r: [0, 0, HALF] }); b.rod([s * 2, 5, 0], [s * 2.7, 3.2, 0.6], 0.6, C.IRON);
      b.add('torus', s * 2.75, 2.8, 0.7, 1.2, 1.6, 1.2, '#e8433a', { r: [HALF, 0, 0] });
    });
    b.up('cyl', 0, 8.2, 0, 0.16, 0.9, 0.16, C.STEEL); b.up('sph', 0, 9, 0, 0.5, 0.5, 0.5, '#ff5a5a', { glow: o.lit ? 1 : 0 });
    b.mover('winder', 0, 3.6, -1.5, { spin: 1.6, axis: 'z' }, function () {
      b.add('cyl', 0, 0, -0.3, 0.3, 0.7, 0.3, C.GOLD, { r: [HALF, 0, 0] }); b.add('bowtie', 0, 0, -0.7, 1.7, 1.1, 0.24, C.GOLD);
    });
  });
  prop('toySoldier', [3.7, 10.1, 3.3], 'giant toy story winter', { col: '#d8323f' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 3.4, 0.5, 3.4, '#42a04b');
    [-0.6, 0.6].forEach(function (x) { b.up('cyl', x, 0.4, 0, 1, 2.6, 1, '#2f4f9a'); b.box(x, 0.4, 0.3, 1, 0.6, 1.4, C.INK, { t: 'rbox' }); });
    b.up('cyl', 0, 2.9, 0, 2.4, 2.8, 2, o.col); b.up('cyl', 0, 3.2, 0, 2.52, 0.4, 2.12, '#ffffff');
    each(3, function (i) { b.add('sph', 0, 4 + i * 0.5, 1, 0.3, 0.3, 0.2, C.GOLD); });
    [-1, 1].forEach(function (s) {
      b.rod([s * 1.4, 5.4, 0], [s * 1.5, 3.2, 0.1], 0.7, o.col); b.up('sph', s * 1.52, 2.7, 0.1, 0.6, 0.6, 0.6, '#f5cfa0');
      b.add('sph', s * 1.35, 5.5, 0, 1, 0.5, 1, C.GOLD);
    });
    b.up('cyl', 0, 5.6, 0, 1.8, 1.9, 1.8, '#f5cfa0'); b.face(0, 6.8, 0.86, 1.3, { cheek: '#ff8a8a' });
    b.add('mustache', 0, 6.36, 0.94, 1.1, 0.4, 0.2, C.INK); b.up('cyl', 0, 7.3, 0, 2.1, 2.2, 2.1, C.INK);
    b.add('pk_band', 0, 7.54, 0, 2.2, 0.36, 2.2, C.GOLD); b.up('sph', 0, 9.2, 0.6, 0.7, 0.9, 0.7, '#e8433a');
  });
  prop('dollHouse', [11.2, 14.6, 7.5], 'giant toy home building', { col: '#ffb7d0', roof: '#8a6ad0' }, function (b, o) {
    b.box(0, 0, 0, 11, 0.6, 7, '#ffffff'); b.box(0, 0.6, -2.8, 9.9, 8.6, 0.4, o.col);
    [-4.8, 4.8].forEach(function (x) { b.box(x, 0.6, -0.14, 0.4, 8.6, 5.6, shade(o.col, -0.08)); }); b.box(0, 4.7, -0.2, 9.4, 0.36, 5.4, '#ffffff');
    b.box(0.4, 0.6, -0.3, 0.3, 4.2, 5.2, '#fff3dc'); b.box(-1.2, 5, -0.3, 0.3, 4.2, 5.2, '#fff3dc');
    b.up('pk_gable', 0, 9.1, -0.2, 10.4, 4.4, 6, o.col); K.backWall(b, -3, { rows: [5.86], w: 8.8, door: [-0.8, 0.62] });
    [-1, 1].forEach(function (s) { b.rod([0, 13.7, -0.2], [0, 8.8, s * 3.6 - 0.2], 11.2, o.roof, { t: 'box', d: 0.36 }); });
    b.box(3, 11.4, -1.4, 1.1, 3.2, 1.1, '#c4674e'); b.put('bed', 1.9, 5, -0.6, { k: 0.3 }); b.put('table', -2.4, 0.6, 0, { k: 0.36 });
    b.put('floorLamp', 3.8, 5, -1.6, { k: 0.34 }); b.put('sofa', 2.7, 0.6, -1.2, { k: 0.36 });
    b.put('chair', -3.2, 5, -1, { k: 0.36, col: '#52a8c8' });
  });
  prop('rockingHorse', [3.3, 8.3, 9.1], 'giant toy home', { col: '#e0b078', mane: '#e8433a' }, function (b, o) {
    var c = o.col;
    [-1.2, 1.2].forEach(function (x) {
      b.add('arch', x, 1.1, 0, 8.6, 2.2, 0.5, o.mane, { r: [0, HALF, PI] });
      [[2, 1.4], [-2, -1.4]].forEach(function (q) { b.rod([x * 0.6, 3.8, q[1]], [x, 0.4, q[0]], 0.7, c, { t: 'rbox' }); });
    });
    b.box(0, 3.2, 0, 2, 2, 4.4, c, { t: 'pk_plump' }); b.rod([0, 4.2, 1.6], [0, 6.6, 2.7], 1.3, c, { t: 'rbox', d: 1.6 });
    b.add('rbox', 0, 6.9, 3.5, 1.3, 1.4, 2.4, c, { r: [0.4, 0, 0] }); b.rod([0, 4.4, 1], [0, 7.4, 2.1], 0.5, o.mane, { t: 'box', d: 0.8 });
    [-0.4, 0.4].forEach(function (x) { b.up('cone', x, 7.4, 2.7, 0.44, 0.9, 0.44, c); b.add('sph', x * 1.75, 7.1, 3.4, 0.2, 0.36, 0.36, C.INK); });
    b.rod([0, 4.6, -2], [0, 3, -3], 0.7, o.mane, { t: 'rbox' }); b.box(0, 4.9, -0.1, 2.2, 0.5, 1.9, '#52a8c8', { t: 'rbox' });
    b.rod([-1.2, 6, 2.5], [1.2, 6, 2.5], 0.3, C.PALEWOOD); b.mark('seat', 0, 5.4, -0.1);
  });
  prop('jackInBox', [5.8, 10.6, 6.6], 'giant toy party friendly', { col: any('#e8433a', '#2f8fd0', '#8a5bd0'), col2: '#ffd23f' }, function (b, o) {
    b.box(0, 0, 0, 4.6, 4, 4.6, o.col); [0, 3.7].forEach(function (y) { b.box(0, y, 0, 4.9, 0.4, 4.9, o.col2); });
    each(4, function (i, a) { b.push(0, 2, 0, 0, a, 0); b.add('star', 0, 0, 2.34, 2.2, 2.1, 0.16, o.col2); b.pop(); });
    b.push(0, 4.1, -2.3, -1.9, 0, 0); b.box(0, 0, 2.3, 4.7, 0.36, 4.7, o.col); b.pop();
    b.mover('jack', 0, 4, 0, { swing: 0.12, rate: 0.6, axis: 'z' }, function () {
      b.up('spiral', 0, 0, 0, 1.7, 2.6, 1.7, '#d5dae2'); b.up('cyl', 0, 2.3, 0, 1.7, 0.6, 1.7, o.col);
      b.up('ruffle', 0, 2.4, 0, 2.8, 0.7, 2.8, '#ffffff'); b.up('sph', 0, 2.7, 0, 2.5, 2.4, 2.4, '#ffdf9a');
      b.face(0, 4.05, 1.12, 1.9, { cheek: '#ff8a8a' }); b.add('sph', 0, 3.86, 1.3, 0.5, 0.46, 0.46, '#e8433a');
      [[-1, '#8fca45', 0.7], [1, '#ff9f2e', -0.7]].forEach(function (q) {
        b.push(q[0] * 0.4, 4.7, 0, 0, 0, q[2]); b.up('cone', 0, 0, 0, 1.4, 2, 1.4, q[1]); b.up('sph', 0, 1.8, 0, 0.6, 0.6, 0.6, C.GOLD); b.pop();
      });
    });
    b.rod([2.4, 2.2, 0.8], [3.1, 2.2, 0.8], 0.24, C.STEEL); b.rod([3.1, 2.2, 0.8], [3.1, 1.2, 0.8], 0.24, C.STEEL);
    b.add('sph', 3.1, 1.1, 0.8, 0.5, 0.5, 0.5, '#8fca45');
  });
  prop('toyBox', [8.3, 8.7, 5.7], 'toy home box furniture', { col: '#52a8c8', text: 'TOYS' }, function (b, o) {
    b.box(0, 0, 0, 8, 3.8, 5, o.col); b.box(0, 0, 0, 8.3, 0.5, 5.3, shade(o.col, -0.2));
    b.sign(o.text, 0, 1, 2.46, 4, 1.8, 0.16, '#ffd23f', '#c8202c'); b.push(0, 3.8, -2.5, -1.2, 0, 0);
    b.box(0, 0, 2.5, 8.2, 0.5, 5.2, shade(o.col, 0.15)); b.pop(); b.box(0, 3.4, 0, 7.4, 0.3, 4.4, shade(o.col, -0.4));
    b.put('teddy', -2.2, 2.2, -0.2, { k: 0.34, col: '#c98a4a' }); b.put('beachBall', 0.9, 2.9, 0.8, { k: 0.66, col: '#e8433a' });
    b.put('letterBlock', 2.8, 3.4, -0.6, { k: 0.6, yaw: 0.4 }); b.put('jigsaw', -0.4, 3, -1.8, { k: 0.34, rz: 0.24, col: '#ffd23f' });
  });
  prop('football', [3.1, 3, 3], 'toy sport ball small', { col: '#ffffff', spot: C.INK }, function (b, o) {
    b.up('sph', 0, 0, 0, 3, 3, 3, o.col);
    [[0, 0, 1], [0, 1, 0], [0.894, 0.45, 0], [-0.894, 0.45, 0], [0.55, -0.6, 0.6], [-0.55, -0.6, 0.6], [0.7, 0.1, -0.7], [-0.7, 0.1, -0.7],
        [0, 0.6, -0.8], [0, -0.7, -0.7], [0.6, 0.62, 0.55], [-0.6, 0.62, 0.55]].slice(0, 10).forEach(function (q) {
      var l = Math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2]), y = q[1] / l; b.push(0, 1.5, 0, 0, Math.atan2(q[0], q[2]), 0);
      b.push(0, 0, 0, Math.acos(PK.clamp(y, -1, 1)), 0, 0); b.add('hexprism', 0, 1.46, 0, 0.98, 0.14, 0.86, o.spot); b.pop(); b.pop();
    });
  });
  prop('beachBall', [3.9, 4, 3.8], 'toy beach ball small summer', { col: any('#e8433a', '#2f8fd0', '#ffb81f') }, function (b, o) {
    b.up('sph', 0, 0, 0, 4, 4, 4, o.col, { dec: 'xm_parachute', dw: 1 }); b.up('cyl', 0, 3.9, 0, 0.8, 0.14, 0.8, '#ffd23f');
  });
  prop('rubberDuck', [6.9, 6.9, 8.8], 'giant toy friendly home water small', { col: '#ffd23f' }, function (b, o) {
    b.up('sph', 0, 0, -0.4, 6.4, 4, 7.4, o.col); b.add('cone', 0, 3.2, -3.6, 1.8, 2, 1.4, o.col, { r: [-0.8, 0, 0] });
    b.add('sph', 0, 5, 1.6, 4, 3.8, 3.8, o.col);
    [-1, 1].forEach(function (s) {
      b.add('sph', s * 2.9, 2.4, -0.6, 1.1, 2.2, 3.8, shade(o.col, -0.1), { r: [0.2, 0, 0] }); b.add('sph', s * 1.1, 5.7, 3, 0.7, 0.9, 0.5, C.INK);
      b.add('sph', s * 1.1 + 0.14, 5.94, 3.22, 0.24, 0.26, 0.1, '#ffffff', { glow: 0.6 });
    });
    b.add('sph', 0, 4.9, 3.7, 2, 0.6, 1.7, '#ff8a2a'); b.add('sph', 0, 4.6, 3.5, 1.6, 0.44, 1.3, '#e8702a');
  });
  prop('toothbrush', [1.3, 15, 2], 'giant home small lopsided', { col: any('#52b6ea', '#ff7fae', '#8fca45'), lie: 0 }, function (b, o) {
    longways(b, o, 15, 0.7, function () {
      b.up('pk_pill', 0, 0, 0, 1.3, 9, 0.9, o.col); b.up('pk_pill', 0, 8, 0, 0.8, 7, 0.66, o.col);
      each(5, function (i) { b.box(0, 11.2 + i * 0.7, 0.9, 1.1, 0.56, 1.3, i % 2 ? '#ffffff' : shade(o.col, 0.6)); });
      [2, 3, 4].forEach(function (y) { b.box(0, y, 0.4, 0.9, 0.4, 0.16, '#ffffff'); });
    });
  });
  prop('toothpaste', [3.8, 9.8, 2.2], 'giant home small', { text: 'MINTY', col: '#2fb0a8' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.6, 1.2, 1.6, o.col); b.up('pk_taper', 0, 1.2, 0, 2.6, 0.7, 2.2, '#ffffff', { r: [PI, 0, 0] });
    b.box(0, 1.8, 0, 3.4, 7.4, 1.6, '#ffffff', { t: 'pk_plump' }); b.box(0, 8.8, 0, 3.8, 1, 0.5, o.col);
    b.sign(o.text, 0, 4, 0.76, 3, 2, 0.14, o.col, '#ffffff');
    [2.8, 7].forEach(function (y) { b.box(0, y, 0, 3.54, 0.5, 1.74, '#e8433a', { t: 'rbox' }); });
  });
  prop('soap', [5.2, 2.5, 3.4], 'giant home small', { col: any('#ff9ec7', '#a8e0c8', '#ffe08a') }, function (b, o) {
    b.box(0, 0, 0, 5, 1.8, 3.4, o.col, { t: 'pk_plump' }); b.push(0, 1.82, 0, -HALF, 0, 0);
    b.add('heart', 0, 0, 0, 1.6, 1.56, 0.24, shade(o.col, 0.35)); b.pop();
    [[1.8, 1.8, 0.9, 1.2], [-1.9, 1.6, 0.8, 0.9], [1.2, 2.1, -0.7, 0.7], [2.4, 0.9, 1.3, 0.7]].forEach(function (q) {
      b.add('sph', q[0], q[1], q[2], q[3], q[3], q[3], '#eefaff', { m: 'glass', a: 0.6 });
    });
  });
  prop('snowGlobe', [4.9, 6.3, 4.9], 'giant toy winter home story', { col: '#8a5230', hold: any('conifer', 'snowman', 'rubberDuck') },
      function (b, o) {
    b.up('pk_taper', 0, 0, 0, 4.8, 1.5, 4.8, o.col); b.add('pk_band', 0, 0.3, 0, 4.9, 0.4, 4.9, C.GOLD, { m: 'metal' });
    b.up('cyl', 0, 1.4, 0, 3.4, 0.6, 3.4, '#f3f8fd');
    if (o.hold) {
      var z = (K.props[o.hold] || { size: [4, 4, 4] }).size; b.put(o.hold, 0, 1.9, 0, { k: min(2.7 / z[0], 3 / z[1], 2.7 / z[2]), snow: 1 });
    }
    each(9, function (i, a) {
      b.add('sph', sin(a * 2) * (0.8 + (i % 3) * 0.4), 3 + (i % 5) * 0.6, cos(a * 2) * (0.8 + (i % 3) * 0.4), 0.16, 0.16, 0.16, '#ffffff');
    });
    b.up('sph', 0, 1.3, 0, 5, 5, 5, '#dff2fc', { m: 'glass', a: 0.28 });
  });
  prop('musicBox', [6.1, 6.6, 5.8], 'giant toy music story', { col: '#b07ad8' }, function (b, o) {
    b.box(0, 0, 0, 5, 2.4, 4.4, o.col); [0.1, 2].forEach(function (y) { b.box(0, y, 0, 5.2, 0.3, 4.6, C.GOLD); }); b.push(0, 2.3, -2.2, -1.75, 0, 0);
    b.box(0, 0, 2.2, 5, 0.5, 4.4, o.col); b.box(0, -0.06, 2.2, 4, 0.1, 3.4, '#cfeefa', { m: 'metal' }); b.pop();
    b.box(0, 2.2, 0, 4.4, 0.16, 3.8, '#ff9ec7');
    b.mover('dancer', 0, 2.3, 0, { spin: 1.4 }, function () {
      b.up('cyl', 0, 0, 0, 1.4, 0.2, 1.4, C.GOLD); b.rod([0, 0.2, 0], [0, 1.6, 0], 0.18, '#f5cfa0');
      b.rod([0, 1.4, 0], [0.7, 1, 0.3], 0.16, '#f5cfa0'); b.up('pk_taper', 0, 1.36, 0, 1.7, 0.5, 1.7, '#ffb7d0');
      b.up('ruffle', 0, 1.5, 0, 2.2, 0.5, 2.2, '#ffd0e0'); b.up('pk_taper', 0, 1.6, 0, 0.6, 0.8, 0.5, '#ff7fae', { r: [PI, 0, 0] });
      b.add('sph', 0, 2.8, 0, 0.7, 0.7, 0.7, '#f5cfa0'); b.add('sph', 0, 3.1, -0.1, 0.5, 0.5, 0.5, '#7a4a30');
      [-1, 1].forEach(function (s) {
        b.rod([s * 0.2, 2.3, 0], [s * 0.7, 3, 0], 0.14, '#f5cfa0'); b.rod([s * 0.7, 3, 0], [s * 0.1, 3.7, 0], 0.14, '#f5cfa0');
      });
    });
    b.rod([2.5, 1.2, 0], [3.2, 1.2, 0], 0.2, C.GOLD); b.add('sph', 3.3, 1.2, 0, 0.5, 0.5, 0.5, C.GOLD);
  });
  prop('bowlingPin', [2.2, 6, 2.1], 'toy sport small', { col: '#ffffff', col2: '#e8433a' }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 1.54, 1.2, 1.54, o.col, { r: [PI, 0, 0] }); b.up('sph', 0, 0.3, 0, 2.2, 3.5, 2.2, o.col);
    b.up('pk_taper', 0, 2.8, 0, 1.76, 1.9, 1.76, o.col); b.up('sph', 0, 4.2, 0, 1.4, 1.8, 1.4, o.col);
    [3.5, 4].forEach(function (y) { b.add('pk_band', 0, y, 0, 1.46, 0.26, 1.46, o.col2); });
  });
  prop('abacus', [9.1, 7, 2], 'giant toy school', { cols: ['#e8433a', '#ffd23f', '#42a04b', '#2f8fd0'] }, function (b, o) {
    [-4.2, 4.2].forEach(function (x) { b.box(x, 0, 0, 0.6, 7, 0.8, C.WOOD); b.box(x, 0, 0, 0.7, 0.4, 2, C.WOOD); });
    [0.5, 6.4].forEach(function (y) { b.box(0, y, 0, 8.2, 0.5, 0.7, C.WOOD); });
    each(4, function (r) {
      var y = 1.8 + r * 1.3; b.add('cyl', 0, y, 0, 0.14, 8.2, 0.14, C.STEEL, { r: [0, 0, HALF] });
      each(5, function (i) {
        b.add('sph', i < 5 - r ? -3.4 + i * 0.96 : 3.4 - (4 - i) * 0.96, y, 0, 0.94, 1.1, 1.1, o.cols[r % o.cols.length] || '#e8433a');
      });
    });
  });
  prop('cushion', [4.2, 1.9, 4.2], 'home small furniture', { col: any('#e8705a', '#52a8c8', '#ffd76a', '#8a6ad0') }, function (b, o) {
    b.box(0, 0.26, 0, 4, 0.9, 4, o.col, { t: 'pk_plump' }); b.up('sph', 0, 0, 0, 3.7, 1.7, 3.7, o.col);
    b.up('sph', 0, 1.6, 0, 0.6, 0.3, 0.6, shade(o.col, 0.4));
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q) { b.add('sph', q[0] * 1.88, 0.7, q[1] * 1.88, 0.5, 0.5, 0.5, shade(o.col, 0.4)); });
  });


  // ================================================================ at school
  prop('bookmark', [2.6, 10.6, 0.9], 'desk school giant book small', { col: any('#e8433a', '#2f8fd0', '#42a04b', '#8a5bd0'), text: 'P. 7', lie: 0 },
      function (b, o) {
    if (o.lie) b.push(0, 0.24, 5.4, -HALF, 0, 0); else b.push(0, 0, 0, -0.05, 0, 0);
    b.box(0, 1.6, 0, 2.6, 8.6, 0.2, o.col); b.box(0, 1.9, 0.03, 2.1, 8, 0.2, shade(o.col, 0.25));
    b.sign(o.text, 0, 6.6, 0.06, 1.9, 1.3, 0.2, shade(o.col, 0.25), '#ffffff'); b.add('star', 0, 4.2, 0.12, 1.6, 1.53, 0.16, C.GOLD);
    // a tassel at the top, and it is the tassel that people chew
    b.add('torus', 0, 10.3, 0, 0.7, 0.6, 0.7, C.GOLD, { r: [HALF, 0, 0] });
    b.rod([0, 1.7, 0], [0, 1, 0], 0.2, C.GOLD); b.up('pk_taper', 0, 0, 0, 0.9, 1.1, 0.5, C.GOLD);
    b.pop();
  });
  prop('blackboard', [9.6, 8.6, 3], 'school furniture sign', { text: 'HELLO', col: '#2f5a48', frame: C.WOOD }, function (b, o) {
    [-4.4, 4.4].forEach(function (x) { b.box(x, 0, 0, 0.5, 8.6, 0.5, o.frame); b.box(x, 0, 0, 0.6, 0.4, 3, o.frame); });
    b.box(0, 2.6, 0, 9.6, 5.8, 0.3, o.frame); b.sign(o.text, 0, 2.9, 0.1, 9, 5.2, 0.24, o.col, '#f4f1e6');
    b.box(0, 2.3, 0.4, 8, 0.2, 0.7, o.frame);
    b.box(-2.4, 2.5, 0.4, 0.8, 0.2, 0.2, '#ffffff'); b.box(-1.2, 2.5, 0.44, 0.7, 0.2, 0.2, '#ff9ec7'); b.box(2, 2.5, 0.4, 1.3, 0.36, 0.5, '#8a6ad0');
  });
  prop('schoolDesk', [4.8, 4.3, 5.1], 'school furniture', { col: '#d9a868', seat: '#52a8c8' }, function (b, o) {
    b.push(0, 0, 0.8); b.legs(4.2, 2.6, 3, 0.24, C.STEEL); b.box(0, 2.4, 0, 4.4, 0.7, 2.8, shade(o.col, -0.15));
    b.box(0, 3.1, 0, 4.8, 0.24, 3.2, o.col);
    b.box(-1.1, 3.32, 0.2, 1.5, 0.08, 1.9, PAPER, { r: [0, 0.1, 0] }); b.rod([0.4, 3.42, 0.8], [1.5, 3.42, -0.2], 0.16, '#ffb81f'); b.pop();
    b.push(0, 0, -1.7); b.legs(1.8, 1.7, 1.9, 0.2, C.STEEL); b.box(0, 1.9, 0, 2.2, 0.24, 2, o.seat, { t: 'rbox' });
    [-0.8, 0.8].forEach(function (x) { b.box(x, 1.9, -0.84, 0.2, 2.3, 0.2, C.STEEL); }); b.box(0, 3.2, -0.84, 2.2, 1.1, 0.26, o.seat, { t: 'rbox' });
    b.pop();
    b.mark('seat', 0, 2.14, -1.7);
  });
  prop('backpack', [3.4, 4.5, 2.8], 'school small camp', { col: any('#e8433a', '#2f8fd0', '#ffb81f', '#8a5bd0'), col2: '#ffffff' }, function (b, o) {
    b.box(0, 0, 0, 3.4, 4, 1.9, o.col, { t: 'pk_plump' }); b.box(0, 0.4, 0.7, 2.6, 1.8, 1, shade(o.col, -0.12), { t: 'pk_plump' });
    b.box(0, 1.7, 1.08, 2, 0.2, 0.34, o.col2); b.box(0, 2.9, 0.9, 2.8, 0.2, 0.16, o.col2); b.add('star', 0.6, 1, 1.22, 0.7, 0.67, 0.12, o.col2);
    b.add('arch', 0, 4.1, 0, 1.2, 0.8, 0.3, shade(o.col, -0.3));
    [-0.9, 0.9].forEach(function (x) {
      [[3.6, -0.8, 3, -1.4], [3.1, -1.4, 1.1, -1.3], [1.2, -1.35, 0.6, -0.8]].forEach(function (q) {
        b.rod([x, q[0], q[1]], [x, q[2], q[3]], 0.5, shade(o.col, -0.3), { t: 'rbox', d: 0.24 });
      });
    });
  });
  prop('compasses', [3.9, 8.8, 0.8], 'school desk giant craft', { col: '#c3cad4' }, function (b, o) {
    b.up('cyl', 0, 7.4, 0, 0.5, 1.4, 0.5, o.col, { m: 'metal' }); b.add('cyl', 0, 7.2, 0, 1.2, 0.8, 1.2, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
    b.rod([-0.1, 7, 0], [-1.6, 1.2, 0], 0.5, o.col, { t: 'rbox', d: 0.4, m: 'metal' }); b.rod([-1.55, 1.4, 0], [-1.9, 0, 0], 0.16, C.STEEL);
    b.rod([0.1, 7, 0], [1.3, 2.4, 0], 0.5, o.col, { t: 'rbox', d: 0.4, m: 'metal' }); b.box(1.36, 2, 0, 0.8, 0.9, 0.7, C.GOLD, { m: 'metal' });
    b.push(1.42, 2.6, 0, PI, 0, -0.16); b.up('cyl', 0, -1, 0, 0.5, 2.6, 0.5, '#ffb81f'); b.up('cone', 0, 1.6, 0, 0.5, 0.9, 0.5, '#ecc490'); b.pop();
  });
  prop('setSquare', [7, 6.8, 0.6], 'school desk giant craft', { col: '#7fd0e8' }, function (b, o) {
    b.box(-3.2, 0, 0, 0.6, 6.8, 0.3, o.col, { m: 'glass', a: 0.75 }); b.box(0.3, 0, 0, 6.3, 0.6, 0.26, o.col, { m: 'glass', a: 0.75 });
    b.rod([-3.2, 6.4, 0], [3.2, 0.4, 0], 0.6, o.col, { t: 'box', d: 0.22, m: 'glass', a: 0.75 });
    each(8, function (i) {
      b.box(-3.34, 0.9 + i * 0.7, 0.14, i % 2 ? 0.2 : 0.34, 0.08, 0.06, C.INK);
      b.box(-2.4 + i * 0.7, 0.44, 0.12, 0.08, i % 2 ? 0.2 : 0.34, 0.06, C.INK);
    });
  });
  prop('hourglass', [4, 6.9, 3.9], 'clock kitchen giant old story', { col: C.WOOD, sand: '#ffd76a', full: 0.5 }, function (b, o) {
    [0, 6.3].forEach(function (y) { b.up('cyl', 0, y, 0, 4, 0.6, 4, o.col); });
    each(3, function (i, a) { b.up('cyl', sin(a) * 1.6, 0.5, cos(a) * 1.6, 0.3, 5.9, 0.3, shade(o.col, 0.2)); });
    var f = PK.clamp(o.full, 0.1, 0.95);
    b.up('cone', 0, 0.6, 0, 2.2, 0.4 + 1.9 * (1 - f), 2.2, o.sand);
    b.up('cone', 0, 3.4, 0, 2.3 * f + 0.2, 0.4 + 2.2 * f, 2.3 * f + 0.2, o.sand, { r: [PI, 0, 0] }); b.up('cyl', 0, 1, 0, 0.12, 2.6, 0.12, o.sand);
    b.up('sph', 0, 0.5, 0, 2.8, 3.1, 2.8, '#dff2fc', { m: 'glass', a: 0.32 });
    b.up('sph', 0, 3.4, 0, 2.8, 3.1, 2.8, '#dff2fc', { m: 'glass', a: 0.32 });
  });
  prop('filingCabinet', [3.2, 7.3, 4], 'school furniture city', { col: any('#7fa08a', '#8a94a6', '#d9a868') }, function (b, o) {
    b.box(0, 0.1, 0, 3.2, 7.2, 3.2, o.col); b.box(0, 0, 0, 3, 0.2, 3, C.INK);
    each(4, function (i) {
      var out = i === 2 ? 0.5 : 0; b.box(0, 0.4 + i * 1.72, 1.6 + out, 2.8, 1.5, 0.2, shade(o.col, 0.14));
      if (out) { b.box(0, 0.5 + i * 1.72, 1.6, 2.6, 1.1, 0.9, shade(o.col, -0.2)); b.box(0.3, 1.2 + i * 1.72, 1.7, 1.8, 0.9, 0.1, '#ffe9b8'); }
      b.box(0, 1.3 + i * 1.72, 1.72 + out, 1, 0.34, 0.1, '#ffffff'); b.box(0, 0.8 + i * 1.72, 1.76 + out, 1, 0.2, 0.2, C.STEEL, { m: 'metal' }); });
    b.mark('top', 0, 7.3, 0);
  });

  // ---- more for the kitchen and the bathroom, which giants also use
  prop('pepperMill', [2.2, 6.9, 2.2], 'food kitchen giant', { col: '#7a4a30' }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 2.2, 1.6, 2.2, o.col); b.up('pk_taper', 0, 1.5, 0, 1.6, 2.6, 1.6, shade(o.col, 0.1), { r: [PI, 0, 0] });
    b.up('cyl', 0, 4.06, 0, 1.8, 0.3, 1.8, C.GOLD, { m: 'metal' });
    b.up('sph', 0, 4.2, 0, 2, 2, 2, o.col); b.up('sph', 0, 6.1, 0, 0.8, 0.8, 0.8, C.GOLD, { m: 'metal' });
  });
  prop('saltShaker', [2.2, 4.3, 2.2], 'food kitchen giant small friendly', { col: '#ffffff', cap: '#c3cad4', face: 0 }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 2.2, 3.2, 2.2, o.col); b.up('hemi', 0, 3.1, 0, 1.8, 1.2, 1.8, o.cap, { m: 'metal' });
    each(5, function (i, a) { b.add('sph', sin(a) * 0.4, 4.1, cos(a) * 0.4, 0.2, 0.2, 0.2, C.INK); });
    if (o.face) b.face(0, 1.9, 0.92, 1.4, { cheek: '#ffab9a' }); else b.sign('S', 0, 1, 0.92, 0.76, 1, 0.2, o.col, C.INK, { r: [-0.1, 0, 0] });
  });
  prop('grater', [4, 7.9, 3.1], 'kitchen giant', { col: '#c3cad4' }, function (b, o) {
    b.up('pk_trap', 0, 0, 0, 4, 6.6, 3, o.col, { m: 'metal' }); b.box(0, 6.5, 0, 3.3, 0.3, 2.5, '#e8433a');
    b.add('arch', 0, 7.2, 0, 2.6, 1.3, 0.4, '#e8433a');
    each(5, function (r) {
      each(4 - r % 2, function (i) { b.add('sph', (i - (3 - r % 2) / 2) * 0.8, 1.1 + r * 1.1, 1.46 - r * 0.055 * 1.1, 0.5, 0.36, 0.24, '#5d6673'); });
    });
  });
  prop('gravyBoat', [4.9, 2.2, 2.4], 'kitchen food small', { col: '#ffffff', col2: '#52b6ea', gravy: '#8a4a2a' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2.2, 0.36, 1.6, o.col2); b.push(0, 0.24, 0, 0, HALF, 0); b.up('pk_hull', 0, 0, 0.3, 2.4, 2, 4.4, o.col);
    b.add('pk_deck', 0, 1.3, 0.34, 2, 0.14, 3.9, o.gravy); b.pop();
    b.add('arch', -1.9, 1.3, 0, 1.6, 1, 0.34, o.col2, { r: [0, 0, HALF] }); b.mark('steam', 0, 1.8, 0);
  });
  prop('cerealBox', [4, 6, 1.6], 'food kitchen giant small', { text: 'HOOPS', col: any('#ffb81f', '#52b6ea', '#ff7fae') }, function (b, o) {
    b.box(0, 0, 0, 4, 5.8, 1.3, o.col); b.sign(o.text, 0, 3.9, 0.62, 3.5, 1.2, 0.16, o.col, '#ffffff');
    b.up('bowl', 0, 0.5, 0.62, 2.6, 1.3, 0.6, '#ffffff');
    [[-0.6, 2, '#e8433a'], [0.1, 2.3, '#ffd23f'], [0.7, 1.95, '#42a04b']].forEach(function (q) {
      b.add('torus', q[0], q[1], 0.7, 0.8, 0.9, 0.8, q[2], { r: [HALF, 0, 0] });
    });
    b.add('box', 0, 5.86, 0.2, 3.9, 0.1, 0.9, shade(o.col, 0.3), { r: [-0.3, 0, 0] });
  });
  prop('eggCup', [1.9, 3.5, 1.9], 'food kitchen small', { col: any('#52b6ea', '#ffd23f', '#ff9ec7'), hat: 1 }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 1.6, 0.6, 1.6, o.col); b.up('pk_cup', 0, 0.5, 0, 1.9, 1.1, 1.9, o.col);
    b.up('egg', 0, 0.76, 0, 1.6, 2.1, 1.6, '#ffe6cc');
    if (o.hat) {
      b.up('hemi', 0, 2, 0, 1.54, 1.1, 1.54, '#e8433a'); b.up('pk_band', 0, 1.94, 0, 1.76, 0.34, 1.76, '#ffffff');
      b.up('sph', 0, 2.95, 0, 0.5, 0.5, 0.5, '#ffffff');
    }
  });
  prop('toiletRoll', [2.9, 2.7, 3], 'giant home small', { col: '#ffffff', stand: 1 }, function (b, o) {
    if (o.stand) {
      b.up('cyl', 0, 0, 0, 2.8, 2.6, 2.8, o.col); b.up('cyl', 0, 0.03, 0, 1.1, 2.62, 1.1, '#a8764a');
      b.box(0.9, 0, 1.36, 1.2, 2.5, 0.08, shade(o.col, -0.05), { r: [0, 0.4, 0] }); return;
    }
    b.add('cyl', 0, 1.4, 0, 2.8, 2.6, 2.8, o.col, { r: [0, 0, HALF] }); b.add('cyl', 0, 1.4, 0, 1.1, 2.66, 1.1, '#a8764a', { r: [0, 0, HALF] });
    b.box(0, 0, 1.9, 2.5, 0.08, 2.4, shade(o.col, -0.05));
  });
  prop('plunger', [2.6, 5.5, 2.6], 'home tool small giant', { col: '#d8483a' }, function (b, o) {
    b.up('hemi', 0, 0.3, 0, 2.4, 1.3, 2.4, o.col); b.up('cyl', 0, 0, 0, 2.6, 0.34, 2.6, shade(o.col, -0.15));
    b.up('cyl', 0, 1.4, 0, 0.36, 4.1, 0.36, C.PALEWOOD);
  });
  prop('shampoo', [2.4, 5.7, 1.7], 'giant home small', { col: any('#ff9ec7', '#8ad4f4', '#a8e06a'), text: 'SUDS' }, function (b, o) {
    b.box(0, 0, 0, 2.4, 4.2, 1.6, o.col, { t: 'pk_plump' }); b.sign(o.text, 0, 1.2, 0.78, 1.7, 1.3, 0.14, '#ffffff', '#3a4152');
    b.up('cyl', 0, 4.1, 0, 0.9, 0.6, 0.9, '#ffffff'); b.up('cyl', 0, 4.6, 0, 0.3, 0.8, 0.3, '#ffffff');
    b.box(0, 5.3, 0.2, 0.6, 0.36, 1.2, '#ffffff', { t: 'rbox' });
  });
  prop('sponge', [4.4, 1.4, 2.9], 'giant home small', { col: '#ffd84a', back: '#5aa86a' }, function (b, o) {
    b.box(0, 0, 0, 4.4, 1.1, 2.8, o.col, { t: 'rbox' }); b.box(0, 1.04, 0, 4.3, 0.4, 2.7, o.back);
    [[-1.4, 0.6], [-0.4, 0.4], [0.7, 0.7], [1.6, 0.44], [0.2, 0.8]].forEach(function (q) {
      b.add('sph', q[0], q[1], 1.38, 0.4, 0.3, 0.16, shade(o.col, -0.3));
    });
  });

  // ============================================================== going on holiday
  prop('suitcase', [4.9, 4.3, 2], 'travel small box', { col: any('#b5653a', '#2f8fa0', '#e8b23a', '#c8433a'), sticker: 1 }, function (b, o) {
    b.box(0, 0.1, 0, 4.8, 3.6, 1.8, o.col, { t: 'rbox' });
    [-1.5, 1.5].forEach(function (x) {
      b.box(x, 0.06, 0, 0.44, 3.7, 1.9, shade(o.col, -0.35)); b.box(x, 2.6, 0.94, 0.5, 0.5, 0.16, C.GOLD, { m: 'metal' });
    });
    b.add('arch', 0, 3.9, 0, 1.6, 0.8, 0.4, shade(o.col, -0.35));
    [-2.2, 2.2].forEach(function (x) { b.box(x, 0, 0, 0.5, 0.5, 1.9, C.GOLD, { m: 'metal' }); });
    if (o.sticker) {
      b.add('star', 0, 1.5, 0.93, 1.2, 1.15, 0.1, '#ffd23f'); b.add('cyl', -0.7, 2.7, 0.9, 0.7, 0.1, 0.7, '#ffffff', { r: [HALF, 0, 0] });
      b.add('heart', 0.8, 2.7, 0.93, 0.6, 0.58, 0.1, '#ff7fae');
    }
  });
  prop('suitcases', [5.9, 7.8, 5.2], 'travel box', {}, function (b) {
    b.push(0, 1.22, -2.4, HALF, 0, 0, 1.2); b.put('suitcase', 0, 0, 0, { col: '#2f8fa0', sticker: 0 }); b.pop();
    b.push(0.2, 3.34, -2.1, HALF, 0.12, 0); b.put('suitcase', 0, 0, 0, { col: '#b5653a', sticker: 0 }); b.pop();
    b.push(-0.1, 5.06, -1.6, HALF, -0.15, 0, 0.8); b.put('suitcase', 0, 0, 0, { col: '#e8b23a', sticker: 0 }); b.pop();
    b.put('hatBox', 0, 5.78, -0.1, { k: 0.75 });
  });
  prop('hatBox', [3.2, 2.7, 3.2], 'travel box small', { col: any('#ff9ec7', '#8ad4c8', '#ffe27a'), col2: '#ffffff' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 3, 1.7, 3, o.col, { dec: 'xm_parachute', dw: 1 }); b.up('cyl', 0, 1.6, 0, 3.2, 0.5, 3.2, o.col2);
    b.add('bowtie', 0, 2.3, 0, 1.4, 0.7, 0.4, shade(o.col, -0.2)); b.up('sph', 0, 2, 0, 0.5, 0.5, 0.5, shade(o.col, -0.3));
  });
  /* kinds: 'luggage' (a hotel's), 'tea', 'shopping' */
  prop('trolley', [4.5, 7.2, 6.8], 'travel shop vehicle small', { kind: any('luggage', 'tea', 'shopping'), col: C.GOLD, load: 1 }, function (b, o) {
    var m = { m: 'metal' }, k = o.kind;
    [[-1.6, 2.4], [1.6, 2.4], [-1.6, -2.4], [1.6, -2.4]].forEach(function (q) {
      b.add('cyl', q[0], 0.4, q[1], 0.8, 0.3, 0.8, C.INK, { r: [0, 0, HALF] }); b.box(q[0], 0.4, q[1], 0.24, 0.8, 0.24, C.STEEL);
    });
    if (k === 'shopping') {
      b.box(0, 1.1, 0, 3.4, 0.2, 5.4, C.STEEL, m); [-1.5, 1.5].forEach(function (x) { b.box(x, 1.2, -2, 0.2, 2.2, 0.2, C.STEEL, m); });
      b.up('pk_trap', 0, 3, 0.2, 4.4, 2.6, 6.4, '#c3cad4', { r: [PI, 0, 0], m: 'metal', dec: 'netting', dw: 1 });
      b.box(0, 5.5, -3.2, 4, 0.4, 0.4, '#e8433a');
      if (o.load) {
        b.put('cerealBox', -0.8, 3.6, 0.6, { k: 0.6 }); b.put('milk', 0.9, 3.8, 1.2, { k: 0.8 }); b.put('bread', 0.2, 4.6, -1.2, { k: 0.8 });
      }
    } else if (k === 'tea') {
      [1.4, 3.8].forEach(function (y) { b.box(0, y, 0, 3.8, 0.3, 5.8, o.col, m); b.box(0, y + 0.26, 0, 3.4, 0.12, 5.4, '#ffffff'); });
      [[-1.7, 2.6], [1.7, 2.6], [-1.7, -2.6], [1.7, -2.6]].forEach(function (q) { b.up('cyl', q[0], 0.7, q[1], 0.24, 4.2, 0.24, o.col, m); });
      b.rod([-1.7, 4.8, -2.9], [1.7, 4.8, -2.9], 0.3, o.col, m);
      if (o.load) {
        b.put('teapot', -0.4, 4.16, 1, { k: 0.8, col: '#52b6ea' }); b.put('teacup', 0.6, 4.16, -1.2, { k: 0.6 });
        b.put('pie', 0, 1.76, 0.4, { k: 0.8 });
      }
    } else {
      b.box(0, 1.1, 0, 4.2, 0.4, 6.4, '#a8283a'); b.box(0, 1, 0, 4.5, 0.36, 6.7, o.col, m);
      [-3, 3].forEach(function (z) { b.add('arch', 0, 4, z, 4.2, 6, 0.36, o.col, m); }); b.rod([0, 6.86, -3], [0, 6.86, 3], 0.3, o.col, m);
      if (o.load) {
        b.put('suitcase', -0.4, 1.5, -1.6, { k: 0.72, yaw: 0.1 }); b.put('suitcase', 0.2, 1.5, 0.2, { k: 0.8, yaw: -0.1 });
        b.put('hatBox', 0, 1.5, 2, { k: 0.6 });
      }
    }
  });
  prop('deskBell', [2, 1.4, 2], 'travel small music', { col: C.GOLD }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2, 0.3, 2, C.DARKWOOD); b.up('hemi', 0, 0.36, 0, 1.7, 0.86, 1.7, o.col, { m: 'metal' });
    b.up('cyl', 0, 0.28, 0, 0.5, 0.2, 0.5, C.INK); b.up('cyl', 0, 1.1, 0, 0.24, 0.34, 0.24, o.col, { m: 'metal' });
  });
  prop('reception', [11.6, 9.1, 4.9], 'travel furniture', { col: '#7a4a30', text: 'RECEPTION', keys: 1 }, function (b, o) {
    b.box(0, 0, 0.6, 11, 3.8, 2.4, o.col); b.box(0, 3.7, 0.7, 11.6, 0.4, 3, shade(o.col, 0.25)); b.box(0, 0, 0.7, 11.2, 0.5, 2.5, C.GOLD);
    b.sign(o.text, 0, 1.4, 1.82, 7, 1.4, 0.2, o.col, '#ffd76a');
    b.put('deskBell', 2.4, 4.1, 1, { k: 0.6 }); b.box(-2.2, 4.1, 0.8, 1.9, 0.2, 1.3, '#f6ecd4', { r: [0, 0.1, 0] });
    b.put('tableLamp', -4.4, 4.1, 0.6, { k: 0.7 });
    if (!o.keys) return;
    b.box(0, 0, -2.2, 10, 8.8, 0.6, shade(o.col, -0.2)); b.box(0, 8.6, -2.1, 10.6, 0.5, 1.1, o.col);
    each(15, function (i) {
      var x = -4 + (i % 5) * 2, y = 4.6 + Math.floor(i / 5) * 1.3; b.box(x, y, -1.86, 1.6, 1, 0.16, shade(o.col, -0.5));
      if (i % 4 !== 2) b.box(x, y + 0.2, -1.74, 0.26, 0.6, 0.1, C.GOLD, { m: 'metal' });
    });
  });
  prop('lift', [8.8, 11.3, 2.2], 'travel city building gate', { col: C.GOLD, open: 0, floor: '3', lit: 1 }, function (b, o) {
    [-3.9, 3.9].forEach(function (x) { b.box(x, 0, 0, 1, 9.4, 2, shade(o.col, -0.1), { m: 'metal' }); });
    b.box(0, 9.3, 0, 8.8, 2, 2, shade(o.col, -0.1), { m: 'metal' });
    b.add('cyl', 0, 10, 1, 2.4, 0.3, 2.4, '#fff8ea', { r: [HALF, 0, 0] }); b.box(0.3, 10, 1.16, 0.12, 1, 0.08, C.INK, { r: [0, 0, -0.5] });
    b.box(0, 0, -0.6, 6.8, 9.3, 0.4, '#5a2f3a'); b.box(0, 0, -0.2, 6.8, 0.2, 1.6, '#c8283a'); var x = o.open ? 3.2 : 1.7;
    [-1, 1].forEach(function (s) {
      b.box(s * x, 0.1, o.open ? 0.1 : 0.2, o.open ? 0.8 : 3.36, 9.2, 0.3, o.col, { m: 'metal' });
      if (!o.open) each(4, function (i) { b.box(s * (0.5 + i * 0.8), 1, 0.36, 0.16, 7.4, 0.12, shade(o.col, -0.3)); });
    });
    b.sign(o.floor, 3.92, 5.4, 1, 0.8, 0.8, 0.16, C.INK, '#ff8a5a', { glow: o.lit ? 0.8 : 0 });
    b.add('sph', 4, 4.4, 1, 0.5, 0.5, 0.3, '#ffe27a', { glow: o.lit ? 1 : 0 });
  });


  // ========================================================= straight out of a comic
  prop('speechBubble', [8, 6.4, 0.9], 'comic sign story air loose', { text: 'HELLO!', col: '#ffffff', ink: C.INK, think: 0 }, function (b, o) {
    b.box(0, 1.9, 0, 8, 4.5, 0.7, o.ink, { t: 'pk_plump' }); b.box(0, 2.1, 0, 7.6, 4.1, 0.84, o.col, { t: 'pk_plump' });
    if (o.think) [[-2, 1.5, 1], [-2.6, 0.7, 0.7], [-3, 0.2, 0.44]].forEach(function (q) { b.add('sph', q[0], q[1], 0, q[2], q[2], 0.6, o.col); });
    else {
      b.add('tri', -2.1, 1.1, 0, 1.9, 2.3, 0.56, o.ink, { r: [0, 0, PI - 0.3] });
      b.add('tri', -2.04, 1.42, 0, 1.4, 1.9, 0.8, o.col, { r: [0, 0, PI - 0.3] });
    }
    if (o.text) [0, PI].forEach(function (a) { b.push(0, 0, 0, 0, a, 0); b.sign(o.text, 0, 2.9, 0.4, 6, 2.5, 0.1, o.col, o.ink); b.pop(); });
  });
  prop('pow', [8.1, 8.1, 0.9], 'comic sign story air', { text: any('POW!', 'BANG!', 'WHAM!', 'BOING!'), col: '#ffd23f', col2: '#e8433a',
      ink: '#ffffff' }, function (b, o) {
    b.push(0, 4, 0);
    each(12, function (i, a) {
      b.add('tri', sin(a) * 3.1, cos(a) * 2.7, -0.2, 1.9, i % 2 ? 1.9 : 2.7, 0.3, o.col2, { r: [0, 0, -a] });
      b.add('tri', sin(a) * 2.7, cos(a) * 2.3, 0, 1.7, i % 2 ? 1.6 : 2.3, 0.3, o.col, { r: [0, 0, -a] });
    });
    b.add('cyl', 0, 0, -0.1, 6.2, 0.4, 5.4, o.col2, { r: [HALF, 0, 0] }); b.add('cyl', 0, 0, 0.05, 5.4, 0.4, 4.6, o.col, { r: [HALF, 0, 0] });
    b.sign(o.text, 0, -1.2, 0.34, 5.6, 2.4, 0.34, o.col2, o.ink, { r: [0, 0, 0.1] }); b.pop();
  });
  prop('bomb', [3.2, 5, 3.1], 'comic toy small fire', { col: '#33384a', lit: 1, text: '' }, function (b, o) {
    b.up('sph', 0, 0, 0, 3.2, 3.2, 3.2, o.col); b.up('cyl', 0, 3, 0, 1.1, 0.6, 1.1, shade(o.col, -0.3));
    b.rod([0, 3.5, 0], [0.3, 4.1, 0], 0.2, '#e0c48a'); b.rod([0.3, 4.05, 0], [0.9, 4.4, 0], 0.2, '#e0c48a');
    b.add('sph', -0.7, 2.4, 1.1, 0.7, 0.5, 0.2, shade(o.col, 0.5), { r: [0, 0, 0.6] });
    if (o.lit) {
      b.add('star', 1.1, 4.5, 0, 1.1, 1.05, 0.3, '#ffd23f', { glow: 1 }); b.add('star', 1.1, 4.5, 0.1, 0.6, 0.57, 0.3, '#ffffff', { glow: 1 });
    }
    if (o.text) b.sign(o.text, 0, 1, 1.5, 2, 1, 0.24, '#f4f1e6', C.INK); b.mark('fire', 1.1, 4.5, 0);
  });
  prop('spring', [2.6, 3.9, 2.6], 'comic toy giant play bounce', { col: '#a5b0be', h: 3.4, cap: '#e8433a' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2.6, 0.3, 2.6, shade(o.cap, -0.25)); b.up('spiral', 0, 0.16, 0, 2.2, o.h, 2.2, o.col, { m: 'metal' });
    b.up('cyl', 0, o.h, 0, 2.6, 0.5, 2.6, o.cap); b.mark('top', 0, o.h + 0.5, 0);
  });
  prop('anvil', [5.3, 3, 2.2], 'comic old tool', { col: '#5a6274', text: '' }, function (b, o) {
    b.up('pk_trap', 0, 0, 0, 3.6, 1, 2.2, o.col); b.box(0, 0.9, 0, 1.8, 1, 1.2, shade(o.col, -0.1)); b.box(0.4, 1.8, 0, 3.6, 1.2, 1.7, o.col);
    b.add('cone', -2.2, 2.4, 0, 1.2, 1.8, 1.4, o.col, { r: [0, 0, HALF] });
    if (o.text) b.sign(o.text, 0.4, 2, 0.82, 2.6, 0.8, 0.12, o.col, '#ffffff'); b.mark('top', 0.4, 3, 0);
  });
  prop('magnet', [4.5, 4.9, 1.2], 'comic toy school giant', { col: '#e8433a' }, function (b, o) {
    b.add('arch', 0, 3.6, 0, 4.4, 2.6, 1.1, o.col); b.box(-1.76, 1.1, 0, 0.94, 1.4, 1.16, o.col); b.box(1.76, 1.1, 0, 0.94, 1.4, 1.16, '#2f6fd4');
    [-1.76, 1.76].forEach(function (x) { b.box(x, 0, 0, 1.02, 1.2, 1.24, '#d5dae2', { m: 'metal' }); });
  });
  prop('trebleClef', [3.4, 7.9, 0.7], 'music giant sign story', { col: any('#23262e', '#8a5bd0', '#ff5fa0') }, function (b, o) {
    wire(b, arcPts(0, 2.9, 1.5, -0.4, PI * 1.5, 9).concat(arcPts(0, 2.6, 1.2, PI * 1.5, PI * 2.4, 5)), 0.4, o.col);
    wire(b, [[-1.5, 2.9, 0], [-1.3, 4.2, 0], [0.6, 5.8, 0], [0.9, 6.8, 0], [0.4, 7.7, 0], [-0.3, 7.2, 0], [-0.4, 6, 0], [0.5, 1, 0]], 0.4, o.col);
    b.add('sph', -0.1, 0.56, 0, 1.1, 1.1, 0.7, o.col); b.add('sph', 1.1, 3, 0, 0.5, 0.5, 0.5, o.col); b.rod([0.5, 1.1, 0], [0.2, 0.4, 0], 0.4, o.col);
  });
  prop('gong', [8.1, 9, 3.3], 'music landmark old', { col: C.GOLD, frame: '#8a2f2a' }, function (b, o) {
    [-3.6, 3.6].forEach(function (x) {
      b.box(x, 0, 0, 0.7, 8.2, 0.7, o.frame); b.box(x, 0, 0, 0.9, 0.5, 3, o.frame); b.up('sph', x, 8.1, 0, 0.9, 0.9, 0.9, C.GOLD, { m: 'metal' });
    });
    b.box(0, 7.4, 0, 8, 0.6, 0.6, o.frame);
    b.mover('gong', 0, 7.4, 0, { swing: 0.08, rate: 0.6, axis: 'x' }, function () {
      [-1.3, 1.3].forEach(function (x) { b.rod([x, 0, 0], [x, -1, 0], 0.12, '#e0c48a'); }); b.push(0, -3.3, 0);
      b.add('cyl', 0, 0, 0, 5.6, 0.4, 5.6, o.col, { r: [HALF, 0, 0], m: 'metal' });
      b.add('pk_band', 0, 0, 0, 5.8, 0.6, 5.8, shade(o.col, -0.2), { r: [HALF, 0, 0], m: 'metal' });
      b.add('sph', 0, 0, 0.1, 2, 2, 0.7, shade(o.col, 0.2), { m: 'metal' }); b.pop();
    });
    b.rod([2.6, 0.2, 1.3], [3.4, 4.4, 0.6], 0.24, C.PALEWOOD); b.add('sph', 2.56, 0.5, 1.32, 1, 1, 1, '#f4f1e6');
  });
  prop('timpani', [5, 4.2, 5], 'music', { col: '#c8703a' }, function (b, o) {
    b.up('pk_dome', 0, 1, 0, 4.6, 2.8, 4.6, o.col, { r: [PI, 0, 0], m: 'metal' }); b.up('cyl', 0, 3.7, 0, 4.9, 0.4, 4.9, C.STEEL, { m: 'metal' });
    b.up('cyl', 0, 3.94, 0, 4.5, 0.24, 4.5, '#fff8ea');
    each(4, function (i, a) { b.rod([sin(a) * 2.4, 3.6, cos(a) * 2.4], [sin(a) * 1.8, 0, cos(a) * 1.8], 0.24, C.IRON); }); b.mark('top', 0, 4.18, 0);
  });
  prop('moneyBag', [3.9, 3.8, 3.1], 'comic treasure small', { col: '#d9b27a', text: '$' }, function (b, o) {
    b.up('sph', 0, 0, 0, 3.4, 2.9, 3, o.col); b.up('cyl', 0, 2.6, 0, 1.2, 0.4, 1.2, '#8a5a36');
    b.up('pk_taper', 0, 2.9, 0, 1.9, 0.9, 1.6, o.col, { r: [PI, 0, 0] }); b.add('cyl', 0, 1.4, 1.42, 1.7, 0.2, 1.7, '#fff3dc', { r: [HALF, 0, 0] });
    b.sign(o.text, 0, 0.8, 1.5, 0.9, 1.1, 0.14, '#fff3dc', '#3f8f5a');
    [[1.6, 0.6], [-1.5, 1], [1.1, 1.3]].forEach(function (q) { b.up('cyl', q[0], 0, q[1], 0.8, 0.16, 0.8, C.GOLD, { m: 'metal' }); });
  });
  prop('safe', [5, 5.4, 4.7], 'comic treasure furniture', { col: '#5a6a7a', open: 0 }, function (b, o) {
    [[-1.9, 1.5], [1.9, 1.5], [-1.9, -1.5], [1.9, -1.5]].forEach(function (q) { b.up('cyl', q[0], 0, q[1], 0.8, 0.5, 0.8, C.INK); });
    b.box(0, 0.4, 0, 5, 5, 4, o.col, { t: 'rbox' }); b.box(0, 0.8, 1.92, 4.2, 4.2, 0.2, '#23262e');
    b.push(-2, 0.9, 2.1, 0, o.open ? -1.9 : 0, 0); b.box(2, 0, 0, 4, 4, 0.4, shade(o.col, 0.15), { t: 'rbox' });
    b.add('cyl', 2.4, 2.4, 0.26, 1.5, 0.2, 1.5, '#f4f1e6', { r: [HALF, 0, 0] });
    b.add('cyl', 2.4, 2.4, 0.4, 0.9, 0.3, 0.9, C.INK, { r: [HALF, 0, 0] });
    each(3, function (i) { b.add('box', 1, 1.1, 0.28 + i * 0.03, 0.2, 1.3, 0.2, C.GOLD, { r: [0, 0, i * PI / 3], m: 'metal' }); }); b.pop();
    if (o.open) {
      b.box(0, 1.1, 1.8, 3.6, 1.3, 0.9, C.GOLD, { dec: 'sp_coins', dw: 1 }); b.up('gem', -0.8, 2.36, 1.9, 0.8, 0.7, 0.8, '#ff4a6a', { glow: 0.3 });
      b.box(0.9, 2.36, 1.8, 1.4, 0.4, 0.7, '#8fd0a0'); b.mark('light', 0, 2.4, 1.6, { col: '#ffd84a' });
    }
  });

  // ============================================================== for playing with
  /* What a level is made of, in the kit's own plastic: gates, targets, pads. */
  prop('finishArch', [18.2, 11.4, 2.4], 'play gate landmark sport', { text: 'FINISH', col: '#e8433a', w: 16 }, function (b, o) {
    var w = o.w;
    [-1, 1].forEach(function (s) {
      b.box(s * w / 2, 0, 0, 2.2, 0.8, 2.4, C.INK); b.box(s * w / 2, 0.8, 0, 1.6, 8, 1.6, o.col); b.box(s * w / 2, 4, 0, 1.68, 0.8, 1.68, '#ffffff');
    });
    b.box(0, 8.6, 0, w + 1.8, 2.8, 1.2, C.INK);
    for (var i = 0, n = Math.round(w / 0.9); i < n; i++) [0, 1].forEach(function (j) {
      if ((i + j) % 2) b.box((i - (n - 1) / 2) * w / n, 8.7 + j * 2.1, 0, w / n, 0.5, 1.28, '#ffffff');
    });
    [0, PI].forEach(function (a) { b.push(0, 0, 0, 0, a, 0); b.sign(o.text, 0, 9.2, 0.56, w * 0.6, 1.5, 0.16, C.INK, '#ffffff'); b.pop(); });
    b.mark('door', 0, 0, 0);
  });
  prop('checkpoint', [3.6, 7.1, 2.2], 'play sport small sign lopsided', { col: '#42a04b', on: 1 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2.2, 0.4, 2.2, C.INK); b.up('cyl', 0, 0.3, 0, 0.3, 6.4, 0.3, '#ffffff');
    b.up('sph', 0, 6.5, 0, 0.6, 0.6, 0.6, o.on ? '#ffe27a' : '#9aa5b5', { glow: o.on ? 1 : 0 });
    b.mover('flag', 0, o.on ? 5.4 : 2, 0, { swing: 0.16, rate: 0.6 }, function () {
      b.add('flag', 1.3, 0, 0, 2.4, 1.7, 0.44, o.on ? o.col : '#9aa5b5');
    });
  });
  prop('target', [4.8, 6.5, 3], 'play sport fair', { col: '#e8433a', stand: 1 }, function (b, o) {
    b.push(0, 0, 0.6);
    if (o.stand) {
      b.rod([-1.6, 0, 0.4], [0, 6.4, -0.3], 0.34, C.PALEWOOD); b.rod([1.6, 0, 0.4], [0, 6.4, -0.3], 0.34, C.PALEWOOD);
      b.rod([0, 0, -2], [0, 6, -0.4], 0.34, C.PALEWOOD);
    }
    b.push(0, o.stand ? 4 : 2.4, 0.3, -0.08, 0, 0);
    [4.8, 3.9, 3, 2.1, 1.1].forEach(function (d, i) { b.add('cyl', 0, 0, i * 0.05, d, 0.5, d, i % 2 ? '#ffffff' : o.col, { r: [HALF, 0, 0] }); });
    b.mark('target', 0, 0, 0.5); b.pop(); b.pop();
  });
  prop('bouncePad', [5, 1.7, 5], 'play flat bounce', { col: '#8a5bd0', col2: '#ffd23f' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 5, 0.6, 5, o.col);
    each(8, function (i, a) { b.up('cyl', sin(a) * 1.9, 0.5, cos(a) * 1.9, 0.3, 0.8, 0.3, C.STEEL, { m: 'metal' }); });
    b.up('cyl', 0, 1.2, 0, 4.6, 0.4, 4.6, o.col2); b.push(0, 1.62, 0, -HALF, 0, 0); b.add('arrow', 0, 0, 0, 2.6, 3, 0.16, '#ffffff'); b.pop();
    b.mark('top', 0, 1.6, 0);
  });
  prop('boostPad', [6, 0.4, 8], 'play flat road', { col: '#2f8fd0', col2: '#7af0ff', lit: 1 }, function (b, o) {
    b.box(0, 0, 0, 6, 0.3, 8, shade(o.col, -0.3)); b.box(0, 0, 0, 5.2, 0.36, 7.4, o.col);
    each(3, function (i) {
      [-1, 1].forEach(function (s) {
        b.add('box', s * 0.9, 0.36, 2.1 - i * 2.2, 2.4, 0.12, 0.7, o.col2, { r: [0, s * 0.6, 0], glow: o.lit ? 0.9 : 0 });
      });
    });
  });
  prop('arrowSign', [6, 6, 1.4], 'play sign road', { col: '#ffd23f', text: '' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.4, 0.3, 1.4, C.INK); b.up('cyl', 0, 0.2, 0, 0.36, 4.2, 0.36, C.STEEL); b.push(0, 4.5, 0.2);
    b.add('arrow', 0, 0, 0, 3, 6, 0.4, o.col, { r: [0, 0, -HALF] }); if (o.text) b.sign(o.text, -0.8, -0.34, 0.22, 2.8, 0.7, 0.1, o.col, C.INK);
    b.pop();
  });
  prop('ramp', [6, 3.2, 8], 'play road skate', { col: '#e8433a', w: 6, h: 3, len: 8 }, function (b, o) {
    b.push(0, 0, 0, 0, PI, 0); b.up('wedge', 0, 0, 0, o.w, o.h, o.len, o.col); b.pop();
    [-1, 1].forEach(function (s) {
      b.rod([s * (o.w / 2 - 0.2), 0.06, -o.len / 2 + 0.1], [s * (o.w / 2 - 0.2), o.h, o.len / 2 - 0.1], 0.3, '#ffffff', { t: 'box' });
    });
    b.mark('top', 0, o.h, o.len / 2);
  });
  prop('heart', [4, 3.9, 1.1], 'play small story air', { col: '#ff4a6a', glow: 0.2 }, function (b, o) {
    b.up('heart', 0, 0, 0, 4, 3.9, 1.1, o.col, { glow: o.glow }); b.add('sph', -1, 2.9, 0.5, 1, 0.56, 0.2, '#ffd9e2', { r: [0, 0, 0.6], glow: 0.4 });
  });
  prop('luckyBlock', [4, 3.9, 4], 'play box small', { col: '#8a5bd0', col2: '#ffe27a', text: '?' }, function (b, o) {
    b.box(0, 0, 0, 3.8, 3.8, 3.8, o.col, { t: 'rbox' });
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q) {
      [0, 3.1].forEach(function (y) { b.box(q[0] * 1.6, y, q[1] * 1.6, 0.8, 0.8, 0.8, o.col2, { t: 'rbox' }); });
    });
    each(4, function (i, a) { b.push(0, 1.9, 0, 0, a, 0); b.sign(o.text, 0, -1, 1.88, 2, 2, 0.14, o.col, o.col2); b.pop(); });
    b.mark('top', 0, 3.8, 0);
  });

  // ===================================================================== midwinter
  prop('christmasTree', [9, 13.5, 9], 'winter tree nature party light landmark',
      { col: '#2f8a4c', lit: 1, cols: ['#e8433a', '#ffd23f', '#52b6ea', '#ff7fae'] }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 3, 2, 3, '#c8433a', { r: [PI, 0, 0] }); b.up('cyl', 0, 1.6, 0, 1, 1.4, 1, C.TRUNK);
    [[2.4, 9, 4.6], [5, 7.2, 4.2], [7.8, 5.2, 3.8]].forEach(function (q, i) { b.up('cone', 0, q[0], 0, q[1], q[2], q[1], shade(o.col, i * 0.06)); });
    for (var i = 0; i < 18; i++) {
      var t = i / 18, a = i * 2.4, tier = i % 3, y = [2.9, 5.4, 8.2][tier] + (i % 2) * 0.9, d = [4.1, 3.2, 2.2][tier] * (1 - (i % 2) * 0.24);
      b.add('sph', sin(a) * d, y, cos(a) * d, 0.8, 0.8, 0.8, o.cols[i % o.cols.length] || '#ffd23f',
          { m: i % 2 ? 'metal' : null, glow: o.lit && i % 2 === 0 ? 0.8 : 0 });
      void t;
    }
    b.add('star', 0, 12.4, 0, 2.2, 2.1, 0.6, '#ffe04a', { glow: o.lit ? 1 : 0 }); b.mark('light', 0, 7, 0, { col: '#ffe6a0' });
  });
  prop('bauble', [3.1, 4.3, 3.1], 'winter party giant small hang', { col: any('#e8433a', '#2f8fd0', '#ffb81f', '#42a04b'), len: 1 }, function (b, o) {
    b.rod([0, 0, 0], [0, -o.len - 0.1, 0], 0.08, C.GOLD); b.up('cyl', 0, -o.len - 0.5, 0, 0.8, 0.5, 0.8, C.GOLD, { m: 'metal' });
    b.add('sph', 0, -o.len - 1.8, 0, 3, 3, 3, o.col, { m: 'metal' }); b.add('pk_band', 0, -o.len - 1.8, 0, 3.14, 0.3, 3.14, '#ffffff');
    [-0.7, 0.7].forEach(function (y) { b.add('pk_band', 0, -o.len - 1.8 + y, 0, 2.78, 0.14, 2.78, C.GOLD); });
  });
  prop('cracker', [7.4, 1.7, 1.8], 'winter party giant small', { col: any('#e8433a', '#42a04b', '#8a5bd0'), col2: C.GOLD }, function (b, o) {
    b.push(0, 0.86, 0); b.add('cyl', 0, 0, 0, 1.6, 3.2, 1.6, o.col, { r: [0, 0, HALF] });
    [-1.1, 1.1].forEach(function (x) { b.add('pk_band', x, 0, 0, 1.72, 0.3, 1.72, o.col2, { r: [0, 0, HALF] }); });
    [-1, 1].forEach(function (s) {
      b.add('cyl', s * 1.8, 0, 0, 0.8, 0.8, 0.8, shade(o.col, -0.15), { r: [0, 0, HALF] });
      b.add('pk_taper', s * 2.9, 0, 0, 1.7, 1.6, 1.7, o.col, { r: [0, 0, s * HALF] });
    });
    b.add('star', 0, 0, 0.84, 1, 0.95, 0.16, o.col2, { m: 'metal' }); b.pop();
  });
  prop('sleigh', [4.3, 6.6, 8.2], 'winter vehicle story', { col: '#d8323f', trim: C.GOLD, load: 1 }, function (b, o) {
    [-1.7, 1.7].forEach(function (x) {
      wire(b, [[x, 0.2, -3.6], [x, 0.2, 2.8], [x, 0.7, 3.7], [x, 1.7, 4.2], [x, 2.5, 3.9]], 0.36, o.trim, { m: 'metal' });
      [-2, 1.4].forEach(function (z) { b.rod([x, 0.2, z], [x * 0.9, 1.4, z], 0.3, o.trim, { m: 'metal' }); });
    });
    b.box(0, 1.3, -0.4, 4, 0.5, 6.4, shade(o.col, -0.2));
    [-1.9, 1.9].forEach(function (x) { b.box(x, 1.4, -0.8, 0.3, 1.8, 5.4, o.col); b.box(x, 3.1, -0.8, 0.44, 0.3, 5.5, o.trim); });
    b.box(0, 1.4, -3.5, 4, 3, 0.4, o.col); b.box(0, 4.3, -3.5, 4.3, 0.3, 0.6, o.trim); b.box(0, 1.7, 2.2, 3.8, 1.5, 0.4, o.col);
    b.box(0, 1.7, 0.2, 3.4, 0.8, 1.4, '#7a4a30', { t: 'rbox' }); b.box(0, 2.4, -0.6, 3.4, 1.4, 0.4, '#7a4a30', { t: 'rbox' });
    if (o.load) { b.up('sph', 0, 1.7, -2.1, 3.2, 3.6, 2.5, '#a8703e'); b.put('gift', 0.4, 4.9, -2, { k: 0.4, col: '#52b6ea', rz: 0.2 }); }
    b.mark('seat', 0, 2.6, 0.2);
  });
  prop('stockingUp', [2.6, 4.4, 1], 'winter home hang small', { col: '#e8433a', fill: 1 }, function (b, o) {
    b.add('torus', -0.4, -0.24, 0, 0.5, 0.6, 0.5, C.GOLD, { r: [HALF, 0, 0] }); b.up('stocking', 0, -4.4, 0, 2.6, 4, 0.8, o.col);
    b.box(-0.42, -1.34, 0, 1.6, 0.96, 1, '#ffffff', { t: 'rbox' });
    if (o.fill) {
      b.put('candyCane', -0.8, -1.94, 0, { k: 0.28, rz: 0.1 }); b.box(-0.1, -0.8, 0, 0.66, 0.66, 0.6, '#52b6ea', { r: [0, 0, -0.2] });
      b.box(-0.1, -0.84, 0, 0.18, 0.74, 0.68, '#ffe27a', { r: [0, 0, -0.2] });
    }
  });
  prop('wreath', [4.6, 4.8, 1.3], 'winter home wall nature', { col: '#3f8f4a' }, function (b, o) {
    b.push(0, 2.45, 0); b.add('torus', 0, 0, 0, 4.6, 5.6, 4.6, o.col, { r: [HALF, 0, 0] });
    each(9, function (i, a) { b.add('sph', sin(a) * 1.86, cos(a) * 1.86, 0.52, 0.5, 0.5, 0.5, i % 3 ? '#e8433a' : C.GOLD); });
    b.add('bowtie', 0, -1.8, 0.5, 2.2, 1.3, 0.5, '#e8433a'); b.pop();
  });

  // ================================================================ odds and ends
  prop('birdcage', [4, 6.4, 3.9], 'home old story hang', { col: C.GOLD, bird: 1, len: 1 }, function (b, o) {
    var y = -o.len - 5.4, m = { m: 'metal' }; b.rod([0, 0, 0], [0, -o.len - 0.3, 0], 0.12, o.col, m); b.up('cyl', 0, y, 0, 4, 0.4, 4, o.col, m);
    b.add('pk_band', 0, y + 3.2, 0, 3.8, 0.2, 3.8, o.col, m); b.up('sph', 0, -o.len - 0.6, 0, 0.6, 0.6, 0.6, o.col, m);
    each(8, function (i, a) {
      b.up('cyl', sin(a) * 1.8, y + 0.3, cos(a) * 1.8, 0.12, 3, 0.12, o.col, m);
      b.rod([sin(a) * 1.8, y + 3.2, cos(a) * 1.8], [0, y + 5.1, 0], 0.12, o.col, m);
    });
    b.rod([-1.8, y + 1.5, 0], [1.8, y + 1.5, 0], 0.14, C.WOOD);
    if (o.bird) {
      b.add('sph', 0, y + 2.1, 0, 1, 1.2, 1, '#5cc86a'); b.add('sph', 0, y + 2.8, 0.1, 0.8, 0.8, 0.8, '#ffd23f');
      b.add('cone', 0, y + 2.74, 0.56, 0.24, 0.34, 0.24, '#ff8a2a', { r: [HALF, 0, 0] });
      b.add('leaf', 0, y + 1.3, -0.4, 0.4, 1.2, 0.12, '#3f8fd0', { r: [0.3, 0, 0] });
    }
  });
  prop('operaGlasses', [4.8, 3.4, 2.4], 'theatre giant small', { col: '#8a2f4a' }, function (b, o) {
    b.push(0, -0.08, 0);
    [-1, 1].forEach(function (s) {
      b.add('pk_taper', s * 1.05, 1.1, 0.1, 1.9, 2, 1.9, o.col, { r: [-HALF, 0, 0] });
      b.add('pk_band', s * 1.05, 1.1, 1.1, 2.04, 0.3, 2.04, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
      b.add('cyl', s * 1.05, 1.1, 1.06, 1.7, 0.2, 1.7, '#bfe8f8', { r: [HALF, 0, 0] });
      b.add('cyl', s * 1.05, 1.1, -1, 1.4, 0.3, 1.4, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
    });
    b.rod([-0.6, 1.1, 0], [0.6, 1.1, 0], 0.4, C.GOLD, { m: 'metal' }); b.rod([1.9, 1.1, 0], [2.6, 3.4, 0], 0.24, C.GOLD, { m: 'metal' }); b.pop();
  });
  prop('pocketWatch', [5, 6.6, 1.1], 'clock giant old treasure', { col: C.GOLD, lie: 0 }, function (b, o) {
    if (o.lie) b.push(0, 0.44, 3, -HALF, 0, 0); b.push(0, 2.5, 0); b.add('cyl', 0, 0, 0, 5, 0.8, 5, o.col, { r: [HALF, 0, 0], m: 'metal' });
    b.add('disc', 0, 0, 0.42, 4.4, 4.4, 0.16, '#fff8ea', { dec: 'clockface' });
    b.mover('hour', 0, 0, 0.56, { spin: -0.03, axis: 'z' }, function () {
      b.add('box', 0.36, 0.4, 0, 0.22, 1.2, 0.06, C.INK, { r: [0, 0, -0.73] });
    });
    b.mover('minute', 0, 0, 0.64, { spin: -0.36, axis: 'z' }, function () { b.box(0, -0.2, 0, 0.16, 1.9, 0.06, C.INK); }); b.pop();
    b.up('cyl', 0, 4.9, 0, 0.7, 0.6, 0.7, o.col, { m: 'metal' }); b.add('torus', 0, 5.9, 0, 1.4, 1, 1.4, o.col, { r: [HALF, 0, 0], m: 'metal' });
    if (o.lie) b.pop();
  });
  prop('scales', [7.8, 5.8, 3], 'kitchen old story', { col: C.GOLD, tip: 0.12 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 3, 0.5, 3, C.DARKWOOD); b.up('pk_taper', 0, 0.4, 0, 0.8, 4.8, 0.8, o.col, { m: 'metal' });
    b.up('sph', 0, 5, 0, 0.8, 0.8, 0.8, o.col, { m: 'metal' });
    b.mover('beam', 0, 5.3, 0, { swing: o.tip * 0.4, rate: 0.3, axis: 'z' }, function () {
      b.push(0, 0, 0, 0, 0, o.tip); b.rod([-2.9, 0, 0], [2.9, 0, 0], 0.3, o.col, { m: 'metal' }); b.pop();
      [-1, 1].forEach(function (s) {
        var x = s * 2.8 * cos(o.tip), y = s * 2.8 * sin(o.tip);
        each(3, function (i, a) { b.rod([x, y, 0], [x + sin(a) * 0.9, y - 2.6, cos(a) * 0.9], 0.06, C.STEEL); });
        b.up('bowl', x, y - 2.9, 0, 2.2, 0.6, 2.2, o.col, { m: 'metal' });
      });
    });
  });
  prop('stainedGlass', [6, 10, 1.1], 'church window light spooky', { cols: ['#e8433a', '#ffd23f', '#52b6ea', '#42a04b', '#8a5bd0'], lit: 1,
      frame: '#a39c92' }, function (b, o) {
    // everything goes right through the wall, so that it is a window from either side
    b.up('pk_portal', 0, 0, 0, 6, 10, 0.7, o.frame); b.up('pk_portal', 0, 0.5, 0, 5, 9, 0.86, C.INK);
    function c(i) { return o.cols[i % o.cols.length] || '#ffd23f'; } var g = { glow: o.lit ? 0.75 : 0.1 };
    each(8, function (i) { b.box((i % 2 ? 1 : -1) * 1.12, 0.8 + Math.floor(i / 2) * 1.24, 0, 2, 1.08, 0.96, c(i + Math.floor(i / 2)), g); });
    b.add('cyl', 0, 7.34, 0, 2.2, 1.12, 2.2, c(1), { r: [HALF, 0, 0], glow: o.lit ? 0.9 : 0.1 });
    each(6, function (i, a) {
      a += PI / 6; b.add('cyl', sin(a) * 1.5, 7.34 + cos(a) * 1.46, 0, 0.9, 1.04, 0.9, c(i + 2), { r: [HALF, 0, 0], glow: o.lit ? 0.75 : 0.1 });
    });
    b.mark('light', 0, 5, 1.4, { col: '#ffe6a0' });
  });
  prop('dustSheet', [7, 5, 6], 'home spooky old hide', { col: '#eef0ea' }, function (b, o) {
    b.up('pk_mound', 0, 0, 0, 7, 0.7, 6, o.col); b.box(0, 0, 0, 5.2, 2.9, 4.4, o.col, { t: 'pk_plump' });
    b.box(0, 1.6, -1.24, 4.6, 3.4, 1.8, shade(o.col, -0.03), { t: 'pk_plump' });
    [-2.1, 2.1].forEach(function (x) { b.box(x, 1.2, 0.2, 1.3, 2.3, 4.2, shade(o.col, 0.3), { t: 'pk_plump' }); });
  });
  /* A handful of stars, hung where a dark sky wants them. */
  prop('stars', [24.2, 14, 9.8], 'sky air night light loose space', { n: 14, w: 24, h: 14, d: 10, col: '#fff6c8', big: 3 }, function (b, o, r) {
    var n = PK.clamp(Math.round(o.n) || 14, 1, 80);
    for (var i = 0; i < n; i++) {
      var k = r.range(0.24, 0.6), x = r.range(-0.5, 0.5) * o.w, y = 0.4 + r() * (o.h - 0.8), z = r.range(-0.5, 0.5) * o.d; if (!i) y = k * 1.43;
      if (i < o.big) b.add('star', x, y, z, k * 3, k * 2.86, k, o.col, { glow: 1 });
      else b.add('sph', x, y, z, k, k, k, i % 3 ? '#ffffff' : o.col, { glow: 1 });
    }
  });


  // ========================================================== and the rest of the house
  prop('easel', [5, 8.7, 3.9], 'school theatre sign home', { text: '', col: '#fffaf0', wood: C.PALEWOOD }, function (b, o) {
    b.push(0, 0, 0.8); [-1, 1].forEach(function (s) { b.rod([s * 1.9, 0, 0.9], [s * 0.4, 8.6, -0.4], 0.32, o.wood, { t: 'box' }); });
    b.rod([0, 0, -2.6], [0, 8, -0.4], 0.32, o.wood, { t: 'box' }); b.box(0, 2.6, 0.7, 4.6, 0.3, 0.8, o.wood);
    b.push(0, 2.9, 0.62, -0.14, 0, 0); if (o.text) b.sign(o.text, 0, 0, 0, 5, 3.8, 0.24, o.col, C.INK);
    else {
      b.box(0, 0, 0, 5, 3.8, 0.24, o.col); b.box(0, 0.2, 0.1, 4.6, 1.4, 0.2, '#7fc86a');
      b.add('cyl', 1.3, 2.8, 0.1, 1, 0.14, 1, '#ffb02e', { r: [HALF, 0, 0] }); b.up('tri', -0.9, 1.5, 0.1, 2, 1.4, 0.12, '#52a8c8');
    }
    b.pop(); b.pop();
  });
  prop('vase', [2.8, 6.1, 2.7], 'home small plant', { col: any('#52a8c8', '#e8705a', '#8a6ad0', '#ffffff'), cols: ['#ff7fae', '#ffd23f', '#ffffff'],
      full: 1 }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 1.5, 0.4, 1.5, o.col); b.up('sph', 0, 0.2, 0, 2.3, 2.2, 2.3, o.col);
    b.up('pk_taper', 0, 2, 0, 1.4, 1, 1.4, o.col, { r: [PI, 0, 0] }); b.add('pk_band', 0, 1.3, 0, 2.4, 0.3, 2.4, shade(o.col, 0.4));
    b.up('cyl', 0, 2.9, 0, 1.1, 0.16, 1.1, C.INK);
    if (o.full) each(5, function (i, a) {
      var x = sin(a) * 0.9, z = cos(a) * 0.9, y = 4.6 + (i % 2) * 0.8; b.rod([0, 2.8, 0], [x, y, z], 0.12, '#4a9a4a');
      b.add('sph', x, y + 0.1, z, 1.1, 0.9, 1.1, o.cols[i % o.cols.length] || '#ff7fae');
      b.add('sph', x * 1.1, y + 0.5, z * 1.1, 0.4, 0.3, 0.4, '#ffe9a0');
    });
  });
  prop('crispPacket', [4, 5.7, 1.6], 'food giant small', { text: 'CRISPS', col: any('#e8433a', '#2f8fd0', '#42a04b', '#ff9f2e') }, function (b, o) {
    b.box(0, 0.3, 0, 3.8, 5, 1.5, o.col, { t: 'pk_plump' }); [0, 5].forEach(function (y) { b.box(0, y, 0, 4, 0.7, 0.3, shade(o.col, 0.25)); });
    b.sign(o.text, 0, 3, 0.74, 3.1, 1.2, 0.16, '#ffd23f', '#c8202c');
    [[-0.6, 1.7, 0.3], [0.5, 1.5, -0.3]].forEach(function (q) { b.add('sph', q[0], q[1], 0.76, 1.2, 0.9, 0.2, '#ffd76a', { r: [0, 0, q[2]] }); });
  });
  prop('milkCrate', [3.1, 2.7, 3.1], 'food small farm shop', { col: any('#2f8fd0', '#e8433a', '#42a04b'), n: 4 }, function (b, o) {
    b.box(0, 0, 0, 3, 0.2, 3, shade(o.col, -0.2));
    [-1, 1].forEach(function (s) {
      [0.3, 1.2].forEach(function (y) { b.box(0, y, s * 1.42, 3, 0.4, 0.16, o.col); b.box(s * 1.42, y, 0, 0.16, 0.4, 2.7, o.col); });
    });
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q, i) {
      b.box(q[0] * 1.44, 0, q[1] * 1.44, 0.24, 1.7, 0.24, shade(o.col, -0.1));
      if (i < o.n) {
        b.up('cyl', q[0] * 0.66, 0.16, q[1] * 0.66, 1.1, 1.8, 1.1, '#ffffff');
        b.up('pk_taper', q[0] * 0.66, 1.9, q[1] * 0.66, 1.1, 0.5, 1.1, '#ffffff'); b.up('cyl', q[0] * 0.66, 2.34, q[1] * 0.66, 0.7, 0.36, 0.7, o.col);
      }
    });
  });
  prop('cheeseWheel', [4, 1.6, 4], 'food giant small', { col: '#ffcf3a', rind: '#d8392f', cut: 1 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 4, 1.4, 4, o.rind); b.up('cyl', 0, 1.2, 0, 3.8, 0.26, 3.8, shade(o.rind, 0.12));
    if (o.cut) { b.push(0, 0, 0, 0, 0.5, 0); b.add('tri', 0, 1.5, 1.2, 1.6, 2.2, 0.16, o.col, { r: [HALF, 0, 0] }); b.pop(); }
    b.add('star', -0.8, 1.52, -0.6, 1.1, 1.05, 0.12, '#ffd76a', { r: [-HALF, 0, 0] });
    [[1.2, -0.9], [0.2, -1.4]].forEach(function (q) { b.up('cyl', q[0], 1.4, q[1], 0.4, 0.1, 0.4, shade(o.rind, -0.25)); });
  });
  prop('wineGlass', [1.8, 4.5, 1.8], 'food party small', { col: '#dff2fc', drink: '#ffe08a' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.8, 0.14, 1.8, o.col, { m: 'glass', a: 0.6 }); b.up('cyl', 0, 0.1, 0, 0.2, 2, 0.2, o.col, { m: 'glass', a: 0.6 });
    b.up('pk_taper', 0, 2, 0, 1.1, 2.2, 1.1, o.drink, { r: [PI, 0, 0] });
    b.up('pk_taper', 0, 1.94, 0, 1.4, 2.6, 1.4, o.col, { r: [PI, 0, 0], m: 'glass', a: 0.35 });
    [[0.1, 3.2], [-0.2, 2.7], [0.2, 2.4]].forEach(function (q) { b.add('sph', q[0], q[1], 0.42, 0.14, 0.14, 0.14, '#ffffff'); });
  });
  prop('glassTower', [7.6, 9.4, 7.6], 'food party landmark', { drink: '#ffe08a' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 7.6, 0.24, 7.6, '#d5dae2', { m: 'metal' });
    [[6, 2.5, 0.2], [3, 1.3, 3.26], [1, 0, 6.32]].forEach(function (lv) {
      each(lv[0], function (i, a) {
        b.push(sin(a) * lv[1], lv[2], cos(a) * lv[1]); b.up('cyl', 0, 0, 0, 1.5, 0.14, 1.5, '#dff2fc', { m: 'glass', a: 0.6 });
        b.up('cyl', 0, 0.1, 0, 0.2, 1.4, 0.2, '#dff2fc'); b.up('pk_taper', 0, 1.4, 0, 1.9, 1.7, 1.9, o.drink, { r: [PI, 0, 0], a: 0.85 }); b.pop();
      });
    });
    b.mark('top', 0, 9.44, 0);
  });
  prop('teaUrn', [3.9, 5.5, 3.3], 'food kitchen school', { col: '#c3cad4', text: 'TEA' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 3, 0.4, 3, C.INK); b.up('cyl', 0, 0.4, 0, 2.7, 4, 2.7, o.col, { m: 'metal' });
    b.up('hemi', 0, 4.3, 0, 2.7, 0.8, 2.7, shade(o.col, 0.15), { m: 'metal' }); b.up('sph', 0, 4.96, 0, 0.6, 0.5, 0.6, C.INK);
    [-1, 1].forEach(function (s) { b.add('torus', s * 1.44, 3.2, 0, 1, 0.8, 1, C.INK, { r: [HALF, 0, 0] }); });
    b.rod([0, 1.1, 1.2], [0, 1.1, 1.8], 0.3, C.GOLD, { m: 'metal' }); b.box(0, 0.8, 1.7, 0.24, 0.5, 0.24, C.GOLD, { m: 'metal' });
    b.box(0, 1.24, 1.7, 0.7, 0.16, 0.34, '#e8433a'); b.sign(o.text, 0, 2.4, 1.3, 1.4, 0.8, 0.16, '#fff6e2', '#5a3a28'); b.mark('steam', 0, 5.2, 0);
  });
  prop('cot', [5.2, 5.9, 7.8], 'home furniture', { col: '#ffffff', col2: any('#a8d8f0', '#ffc4d6', '#c8e8b0') }, function (b, o) {
    [[-2.3, -3.6], [2.3, -3.6], [-2.3, 3.6], [2.3, 3.6]].forEach(function (q) {
      b.box(q[0], 0, q[1], 0.4, 5.4, 0.4, o.col); b.up('sph', q[0], 5.3, q[1], 0.6, 0.6, 0.6, o.col2);
    });
    [1.6, 4.9].forEach(function (y) {
      [-1, 1].forEach(function (s) { b.box(s * 2.3, y, 0, 0.3, 0.3, 7, o.col); b.box(0, y, s * 3.6, 4.4, 0.3, 0.3, o.col); });
    });
    [-1, 1].forEach(function (s) {
      each(7, function (i) { b.box(s * 2.3, 1.8, -2.7 + i * 0.9, 0.16, 3.2, 0.16, o.col); });
      each(4, function (i) { b.box(-1.4 + i * 0.93, 1.8, s * 3.6, 0.16, 3.2, 0.16, o.col); });
    });
    b.box(0, 1.8, 0, 4.3, 0.8, 6.9, '#fff8ea', { t: 'rbox' }); b.box(0, 2, 0.9, 4.36, 0.8, 5, o.col2, { t: 'rbox' });
    b.box(0, 2.5, -2.4, 2.6, 0.6, 1.4, '#ffffff', { t: 'pk_plump' });
  });
  prop('swivelChair', [3.6, 6.6, 3.6], 'furniture school', { col: '#3a4152' }, function (b, o) {
    each(5, function (i, a) {
      b.rod([0, 0.9, 0], [sin(a) * 1.6, 0.5, cos(a) * 1.6], 0.3, C.STEEL); b.add('sph', sin(a) * 1.62, 0.24, cos(a) * 1.62, 0.5, 0.5, 0.5, C.INK);
    });
    b.up('cyl', 0, 0.7, 0, 0.4, 1.8, 0.4, C.STEEL);
    b.mover('seat', 0, 2.4, 0, { swing: 0.5, rate: 0.12 }, function () {
      b.box(0, 0, 0, 3, 0.7, 2.8, o.col, { t: 'pk_plump' }); b.box(0, 0.4, -1.5, 0.6, 0.8, 0.4, C.INK);
      b.box(0, 0.8, -1.44, 2.9, 3.4, 0.6, o.col, { t: 'pk_plump' });
      [-1.6, 1.6].forEach(function (x) { b.box(x, 0.3, 0, 0.24, 1.1, 0.4, C.INK); b.box(x, 1.3, 0.1, 0.44, 0.24, 1.8, C.INK, { t: 'rbox' }); });
    });
    b.mark('seat', 0, 3.1, 0);
  });
  prop('fishTank', [8.8, 6.1, 4.2], 'home pet water', { col: '#3a4152', lit: 1, shark: 0 }, function (b, o) {
    b.box(0, 0, 0, 8.8, 0.5, 4.2, o.col); b.box(0, 0.5, 0, 8.3, 0.6, 3.7, '#ffd76a'); b.box(0, 5.6, 0, 8.8, 0.5, 4.2, o.col);
    b.box(0, 5.5, 0, 7.6, 0.16, 3, '#eefaff', { glow: o.lit ? 1 : 0 });
    b.put('seaweed', -3, 1.05, -0.8, { k: 0.5 }); b.put('coral', 2.6, 1.05, -0.6, { k: 0.46 });
    b.up('pk_arch', 0.2, 1.05, 0.2, 1.6, 1.3, 0.7, '#a5a9b2');
    b.mover('fish', 0, 3.2, 0.3, { bob: 0.3, rate: 0.3 }, function () {
      if (o.shark) {
        b.add('pk_fish', 0, 0, 0, 4, 1.7, 0.6, '#6a7486'); b.add('tri', 0.3, 0.9, 0, 0.8, 0.8, 0.24, '#5a6274');
        b.add('sph', 1.3, 0.2, 0.26, 0.24, 0.24, 0.16, C.INK);
      } else [[-1.8, 0.4, '#ff8a2a', 1], [1.6, 0.9, '#52d0e8', -1], [0.6, -0.5, '#ffd23f', 1]].forEach(function (q) {
        b.add('pk_fish', q[0], q[1], 0, 1.3 * 1, 0.8, 0.24, q[2], { r: [0, q[3] < 0 ? PI : 0, 0] });
        b.add('sph', q[0] + q[3] * 0.4, q[1] + 0.08, 0.12, 0.14, 0.14, 0.1, C.INK);
      });
    });
    b.box(0, 0.5, 0, 8.6, 5.1, 4, '#9ad8f4', { m: 'glass', a: 0.34 });
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q) { b.box(q[0] * 4.26, 0.4, q[1] * 1.96, 0.24, 5.3, 0.24, o.col); });
  });
  prop('rayGun', [4.4, 5.8, 7.3], 'space comic future', { col: '#8a94a6', col2: '#ff5f8f', lit: 1, cap: 0 }, function (b, o) {
    b.up('pk_trap', 0, 0, -0.6, 4.4, 1.6, 4.4, C.INK); b.up('cyl', 0, 1.5, -0.6, 1.6, 1.6, 1.6, C.STEEL, { m: 'metal' });
    b.mover('barrel', 0, 4, -0.6, { swing: 0.35, rate: 0.12 }, function () {
      b.push(0, 0, 0, -0.2, 0, 0); b.add('sph', 0, 0, -0.8, 3.2, 3.2, 3.4, o.col, { m: 'metal' });
      b.add('cyl', 0, 0, 2, 1.2, 4.2, 1.2, o.col, { r: [HALF, 0, 0], m: 'metal' });
      each(4, function (i) {
        b.add('torus', 0, 0, 0.9 + i * 0.7, 2.1 - i * 0.16, 2, 2.1 - i * 0.16, o.col2, { r: [HALF, 0, 0], glow: o.lit ? 0.7 : 0 });
      });
      if (o.cap) b.add('cyl', 0, 0, 4.2, 1.6, 0.6, 1.6, C.INK, { r: [HALF, 0, 0] });
      else b.add('sph', 0, 0, 4.2, 1.1, 1.1, 1.1, '#ff4438', { glow: o.lit ? 1 : 0 }); b.add('wedge', 0, 1.6, -1.2, 0.3, 1.4, 2, o.col2); b.pop();
    });
  });
  prop('departuresBoard', [12, 8.8, 1.4], 'travel rail sign', { a: 'NOWHERE  09:00', b: 'ELSEWHERE  10:15', c: 'HOME  LATE', lit: 1 },
      function (b, o) {
    [-5.2, 5.2].forEach(function (x) { b.box(x, 0, 0, 0.5, 8.6, 0.5, C.STEEL); b.box(x, 0, 0, 1, 0.3, 1.4, C.STEEL); });
    b.box(0, 3, 0, 12, 5.8, 0.8, C.INK); b.box(0, 7.9, 0, 11.4, 0.6, 1, '#ffd23f');
    [0, PI].forEach(function (a) {
      b.push(0, 0, 0, 0, a, 0);
      [o.a, o.b, o.c].forEach(function (t, i) { b.sign(t, 0, 6.2 - i * 1.5, 0.36, 11, 1.3, 0.2, '#14161c', '#ffd84a', { glow: o.lit ? 0.6 : 0 }); });
      b.pop();
    });
  });
  prop('crayonBox', [7.9, 8, 2.3], 'desk school giant', { text: 'CRAYONS', col: '#ffd23f',
      cols: ['#e8433a', '#ff9f2e', '#ffe04a', '#42a04b', '#2f8fd0', '#8a5bd0'], n: 6 }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 6, 1, 12), w = n * 1.24 + 0.4; b.box(0, 0, 0, w, 5, 2.2, o.col);
    b.sign(o.text, 0, 1.4, 1.06, w * 0.86, 2, 0.16, o.col, '#c8202c'); b.box(0, 4.9, -0.9, w - 0.1, 1.4, 0.3, shade(o.col, -0.1));
    b.box(0, 0.4, 0, w + 0.08, 0.5, 2.28, '#42a04b');
    each(n, function (i) {
      var c = o.cols[i % o.cols.length] || '#e8433a', x = (i - (n - 1) / 2) * 1.24;
      b.up('cyl', x, 4.6, 0.1, 1.04, 2.2 - (i * 7 % 3) * 0.4, 1.04, shade(c, 0.2));
      b.up('pk_taper', x, 6.78 - (i * 7 % 3) * 0.4, 0.1, 0.84, 1.2, 0.84, c);
    });
  });
  prop('amber', [3.9, 3.6, 2.9], 'dig museum small treasure', { col: '#ffa62e' }, function (b, o) {
    b.up('sph', 0, 0, 0, 4, 3.6, 3, o.col, { m: 'glass', a: 0.6, glow: 0.2 });
    b.add('sph', 0, 1.8, 0, 0.4, 0.4, 1.2, '#4a2f24', { r: [0, 0.6, 0.2] });
    [-1, 1].forEach(function (s) {
      b.add('leaf', s * 0.5, 2.1, 0, 0.4, 1.2, 0.06, '#8a5a3a', { r: [0, 0, s * -1.1] });
      each(3, function (i) { b.rod([s * 0.1, 1.7, -0.3 + i * 0.3], [s * 0.7, 1.2, -0.5 + i * 0.5], 0.06, '#4a2f24'); });
    });
    b.rod([0.1, 1.8, 0.5], [0.2, 1.5, 1.1], 0.06, '#4a2f24');
  });
  prop('coffeeRing', [6.7, 0.1, 6.9], 'desk giant flat', { col: '#a8764a' }, function (b, o) {
    b.add('torus', 0, 0.05, 0, 6, 0.6, 6, o.col);
    [[3.4, 1, 0.6], [-2.4, 2.4, 0.4], [0.6, -3.5, 0.8]].forEach(function (q) { b.up('cyl', q[0], 0, q[1], q[2], 0.06, q[2], o.col); });
  });
  prop('glassSlipper', [1.5, 2.6, 3.8], 'story treasure small giant', { col: '#bfe8fb' }, function (b, o) {
    var c = o.col, g = { m: 'glass', a: 0.8, glow: 0.12 };
    b.add('sph', 0, 0.52, 1.1, 1.5, 1, 2.1, c, g); b.rod([0, 0.24, 0.9], [0, 1.34, -1.2], 1.2, c, { t: 'rbox', d: 0.26, m: 'glass', a: 0.8 });
    b.up('pk_taper', 0, 0, -1.2, 0.56, 1.4, 0.5, c, { m: 'glass', a: 0.8, r: [PI, 0, 0] });
    b.add('rbox', 0, 1.9, -1.5, 1.1, 1.3, 0.28, c, { r: [-0.16, 0, 0], m: 'glass', a: 0.8 });
    [-0.6, 0.6].forEach(function (x) { b.rod([x, 1.9, -1.4], [x, 0.8, 0.7], 0.2, c, { t: 'rbox', d: 0.7, m: 'glass', a: 0.8 }); });
    b.add('bowtie', 0, 1.06, 1.3, 1, 0.56, 0.3, '#ffffff', { r: [-0.5, 0, 0] }); b.add('sph', 0, 1.08, 1.4, 0.26, 0.26, 0.26, C.GOLD, { m: 'metal' });
  });
  prop('alphorn', [3.4, 6.8, 14.7], 'music old country winter', { col: '#c98f56' }, function (b, o) {
    b.rod([0, 6.4, -6], [0, 1.4, 3.6], 0.6, o.col); b.rod([0, 1.46, 3.5], [0, 1.2, 5.2], 0.9, o.col); b.push(0, 1.2, 5, 1.1, 0, 0);
    b.up('trumpet', 0, 0, 0, 3.4, 2.8, 3.4, o.col); b.pop();
    [[0.2, 0], [0.5, 0], [0.8, 0]].forEach(function (q) {
      b.push(0, 6.4 - q[0] * 5, -6 + q[0] * 9.6, 0, 0, 0); b.add('torus', 0, 0, 0, 0.9, 1.4, 0.9, '#e8433a', { r: [2.06, 0, 0] }); b.pop();
    });
    b.rod([0, 0, 4.4], [0, 1.1, 4.6], 0.4, C.WOOD); b.rod([0, 6.4, -6], [0, 6.6, -6.4], 0.4, C.GOLD);
    [-1, 1].forEach(function (s) { b.rod([0, 5.4, -4.1], [s * 1.1, 0, -3.8], 0.24, C.WOOD); });
  });

  // ========================================================= what the maps asked for
  prop('airer', [6.2, 5.8, 3.4], 'home cloth', { cols: ['#52b6ea', '#ffd23f', '#ff7fae', '#8fca45'] }, function (b, o) {
    function c(i) { return o.cols[i % o.cols.length] || '#52b6ea'; }
    [-3, 3].forEach(function (x) { [-1, 1].forEach(function (s) { b.rod([x, 0, s * 1.6], [x, 5.7, s * -1.1], 0.2, '#ffffff'); }); });
    [[5.5, 1], [5.5, -1], [3.9, 0.24], [3.9, -0.24], [1.2, 1], [1.2, -1]].forEach(function (q) {
      b.rod([-3.1, q[0], q[1]], [3.1, q[0], q[1]], 0.14, '#ffffff');
    });
    b.box(-1.7, 3.2, 1, 1.9, 2.44, 0.3, c(0)); b.box(-1.7, 3.5, 1, 1.94, 0.3, 0.38, '#ffffff');                       // a towel
    b.box(1.3, 3.6, 1, 1.5, 2.04, 0.3, c(1));
    [-1, 1].forEach(function (s) { b.add('box', 1.3 + s * 1, 5.2, 1, 0.9, 0.7, 0.28, c(1), { r: [0, 0, s * -0.4] }); });
    [-2.2, -1].forEach(function (x) { b.add('stocking', x, 4.7, -1, 0.9, 1.9, 0.4, c(2)); });
    b.box(1.4, 4.9, -1, 1.7, 0.76, 0.3, c(3)); [-0.46, 0.46].forEach(function (x) { b.box(1.4 + x, 2.9, -1, 0.76, 2.1, 0.28, c(3)); });
  });
  prop('lockers', [6.8, 7.6, 2.5], 'school sport box', { col: any('#4a8fd0', '#e8703a', '#5aa86a'), n: 3, open: 0 }, function (b, o, r) {
    var n = PK.clamp(Math.round(o.n) || 3, 1, 8), w = 2.2;
    b.box(0, 0.4, -0.1, n * w + 0.2, 7.2, 2.2, shade(o.col, -0.3)); b.box(0, 0, -0.1, n * w, 0.5, 2, C.INK);
    each(n, function (i) {
      var x = (i - (n - 1) / 2) * w, up = o.open && i === n - 1;
      if (up) {
        b.box(x, 0.6, 0.94, w - 0.3, 6.8, 0.16, '#2a2e38'); b.box(x, 0.6, 1, 1.4, 1.1, 0.3, '#ffffff', { t: 'rbox' });
        b.box(x - 0.3, 1.7, 1, 0.6, 1.2, 0.3, '#ffd23f');
      }
      b.push(x - w / 2 + 0.12, 0.6, 1.06, 0, up ? -1.7 : 0, 0); b.box(w / 2 - 0.12, 0, 0, w - 0.2, 6.8, 0.2, o.col);
      [5.5, 5.9].forEach(function (y) { b.box(w / 2 - 0.12, y, 0.04, 1.2, 0.16, 0.2, shade(o.col, -0.35)); });
      b.box(w - 0.5, 3, 0.1, 0.2, 0.9, 0.24, C.STEEL, { m: 'metal' });
      b.box(w / 2 - 0.12, 4.6, 0.05, 0.6, 0.5, 0.2, '#ffffff'); b.pop();
    });
  });
  prop('coatPegs', [8.7, 6, 1.5], 'school home wall cloth', { col: '#c98f5a', cols: ['#ffd23f', '#e8433a', '#2f8fd0'] }, function (b, o) {
    function c(i) { return o.cols[i % o.cols.length] || '#ffd23f'; }
    b.box(0, 5, -0.5, 8.4, 1, 0.3, o.col); each(5, function (i) { b.rod([-3.2 + i * 1.6, 5.4, -0.4], [-3.2 + i * 1.6, 5.6, 0.3], 0.26, C.GOLD); });
    b.box(-3.2, 1.6, 0.1, 1.8, 3.9, 0.7, c(0), { t: 'rbox' });
    [-1, 1].forEach(function (s) { b.rod([-3.2 + s * 0.8, 5, 0.1], [-3.2 + s * 1.05, 2.3, 0.1], 0.6, c(0), { t: 'rbox' }); });
    b.add('hemi', -3.2, 5.2, 0, 1.2, 0.9, 0.9, shade(c(0), -0.12));
    b.box(0, 2.2, 0.1, 1.9, 2, 0.9, c(1), { t: 'rbox' }); b.box(0, 2.4, 0.5, 1.4, 1, 0.3, shade(c(1), -0.15), { t: 'rbox' });
    b.rod([0, 4.1, 0.1], [0, 5.5, 0.2], 0.3, shade(c(1), -0.2));
    b.add('pk_drape', 3.2, 2.8, 0.05, 0.9, 5.4, 1.2, c(2)); b.box(3.2, 0, 0.05, 1, 0.5, 0.3, '#ffffff');
    b.add('capcrown', 1.6, 5.4, 0.2, 1.2, 0.8, 1.2, '#42a04b');
  });
  prop('drinkingFountain', [2.6, 4.5, 2.6], 'park school street water small', { col: '#a9b1bc', on: 1 }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 1.8, 3, 1.8, o.col); b.up('cyl', 0, 2.8, 0, 1.5, 0.3, 1.5, shade(o.col, -0.15));
    b.up('pk_cup', 0, 3, 0, 2.6, 0.9, 2.6, shade(o.col, 0.25), { m: 'metal' });
    b.up('cyl', 0, 3.3, 0, 2.2, 0.16, 2.2, '#7fd0ff'); b.up('cyl', 0, 3.4, -0.8, 0.3, 0.7, 0.3, C.STEEL);
    b.box(0, 1.9, 0.6, 0.6, 0.5, 0.4, '#2f8fd0');
    if (o.on) [[-0.8, 4.1, -0.5], [-0.5, 4.4, -0.1], [-0.1, 4.3, 0.3], [0.3, 3.8, 0.7]].reduce(function (a, p) {
      b.rod([0, a[1], a[2]], [0, p[1], p[2]], 0.18, '#bfeaff'); return p;
    }, [0, 4, -0.8]);
    b.mark('water', 0, 4.4, 0);
  });
  prop('trophyCabinet', [8.4, 8.2, 2.8], 'school sport museum', { col: '#8a5a34', lit: 1 }, function (b, o) {
    b.box(0, 0, 0, 8.4, 2, 2.6, o.col); b.box(0, 2, -1.1, 8, 5.7, 0.3, shade(o.col, -0.3)); b.box(0, 7.6, 0, 8.4, 0.6, 2.6, o.col);
    [-4, 4].forEach(function (x) { b.box(x, 2, 0, 0.3, 5.7, 2.4, o.col); }); b.box(0, 4.7, -0.1, 7.8, 0.2, 2, shade(o.col, 0.25));
    b.box(0, 7.46, 0.2, 7, 0.2, 0.5, C.LAMP, { glow: o.lit ? 1 : 0 });
    [[-2.6, 2, 1], [0, 2, 1.25], [2.6, 2, 0.85], [-1.5, 4.9, 0.9], [1.5, 4.9, 1.05]].forEach(function (q, i) {
      var c = i % 3 === 1 ? '#c5cad3' : C.GOLD; b.push(q[0], q[1], 0, 0, 0, 0, q[2]); b.box(0, 0, 0, 0.9, 0.4, 0.9, C.INK);
      b.up('cyl', 0, 0.3, 0, 0.24, 0.6, 0.24, c);
      b.up('pk_cup', 0, 0.8, 0, 1.3, 1.1, 1.3, c, { m: 'metal' }); b.pop();
    });
    b.box(0, 2, 1.1, 7.8, 5.6, 0.1, '#cfe8f6', { m: 'glass', a: 0.25 });
    [-2, 2].forEach(function (x) { b.box(x, 0.3, 1.26, 3.6, 1.4, 0.16, shade(o.col, 0.12)); });
    b.add('sph', -0.4, 1, 1.4, 0.24, 0.24, 0.24, C.GOLD); b.add('sph', 0.4, 1, 1.4, 0.24, 0.24, 0.24, C.GOLD);
  });
  prop('clockingMachine', [6.4, 7.9, 2], 'work industry clock', { col: '#6a7686', text: 'YOU ARE LATE' }, function (b, o) {
    [-2.9, 2.9].forEach(function (x) { b.box(x, 0, -0.5, 0.4, 7.9, 0.4, C.IRON); b.box(x, 0, 0, 0.6, 0.3, 2, C.IRON); });
    b.box(0, 2, -0.4, 5.9, 5.8, 0.3, '#c9ccd2');
    b.box(-1.3, 3, 0.2, 2.6, 4, 1.2, o.col, { t: 'rbox' }); b.add('cyl', -1.3, 5.7, 0.8, 1.9, 0.16, 1.9, '#fff8ea', { r: [HALF, 0, 0] });
    b.box(-1.3, 5.7, 0.86, 0.12, 0.7, 0.1, C.INK); b.add('box', -1.05, 5.7, 0.86, 0.5, 0.12, 0.1, C.INK);
    b.box(-1.3, 3.8, 0.78, 1.3, 0.24, 0.16, C.INK); b.add('box', -1.3, 4.3, 0.9, 0.9, 1.1, 0.06, '#fff3c8', { r: [0.12, 0, 0] });
    each(6, function (i) {
      var x = 0.9 + (i % 2) * 1.2, y = 2.6 + Math.floor(i / 2) * 1.5; b.box(x, y, -0.16, 1, 0.7, 0.3, '#8a94a2');
      b.box(x, y + 0.2, -0.14, 0.8, 1.1, 0.12, i === 3 ? '#ffb0a0' : '#fff3c8');
    });
    b.sign(o.text, 0, 6.98, -0.2, 5.6, 0.72, 0.16, '#2a303c', '#ffd23f');
  });
  prop('vaultingHorse', [5.4, 5.5, 3.5], 'school sport', { col: '#d9a868' }, function (b, o) {
    for (var i = 0; i < 4; i++) {
      b.box(0, i * 1.1, 0, 5.4 - i * 0.3, 1.06, 3.4 - i * 0.24, i % 2 ? shade(o.col, -0.12) : o.col);
      [-1, 1].forEach(function (s) { b.box(0, i * 1.1 + 0.4, s * (1.7 - i * 0.12), 1.2, 0.36, 0.1, '#5a3d26', { t: 'rbox' }); });
    }
    b.box(0, 4.4, 0, 4.6, 1.1, 2.8, '#8a5a3a', { t: 'pk_plump' }); b.mark('top', 0, 5.5, 0);
  });
  prop('barre', [9.1, 4.3, 1.5], 'theatre school', { col: '#e8c89a' }, function (b, o) {
    [-3.8, 0, 3.8].forEach(function (x) { b.up('cyl', x, 0, 0, 0.3, 4, 0.3, '#f4f1e6'); b.up('cyl', x, 0, 0, 1.5, 0.2, 1.5, '#d5d9df'); });
    b.rod([-4.5, 4.1, 0], [4.5, 4.1, 0], 0.34, o.col); b.rod([-4.2, 2.6, 0], [4.2, 2.6, 0], 0.26, o.col);
    b.add('pk_leaf', 2, 3.2, 0.24, 0.5, 1.9, 0.3, '#ffb0c8', { r: [0, 0, PI] });
    b.add('pk_leaf', 2.5, 3.1, 0.24, 0.5, 1.9, 0.3, '#ff9fbc', { r: [0, 0, PI + 0.1] });
  });
  prop('balletShoes', [4.5, 1.1, 5.6], 'theatre giant small cloth', { col: '#ffb0c8' }, function (b, o) {
    [-1, 1].forEach(function (s) {
      b.push(s * 1.2, 0, 0, 0, s * 0.2, 0); b.add('sph', 0, 0.52, 0.1, 1.6, 1.04, 5, o.col);
      b.add('sph', 0, 0.86, -0.8, 1.06, 0.5, 2.9, shade(o.col, -0.35));
      b.add('pk_plump', 0, 0.5, 2.2, 1.12, 0.84, 0.8, shade(o.col, 0.35));
      b.rod([-0.5, 0.86, -0.2], [0.5, 0.9, -1], 0.24, shade(o.col, 0.35), { t: 'box', d: 0.1 });
      b.rod([0.5, 0.86, -0.2], [-0.5, 0.94, -1], 0.24, shade(o.col, 0.35), { t: 'box', d: 0.1 });
      b.rod([0, 0.7, -2.1], [s * 1.3, 0.1, -2.7], 0.26, shade(o.col, 0.35), { t: 'box', d: 0.1 }); b.pop();
    });
  });
  /* it is an old boiler, and it has had a hard life, but it is warm */
  prop('boiler', [6, 11.7, 5.7], 'industry home friendly water', { col: any('#c8503f', '#3f7a8a', '#6a7a4a'), lit: 1 }, function (b, o) {
    each(3, function (i, a) { b.box(sin(a + 0.5) * 1.9, 0, cos(a + 0.5) * 1.9, 0.7, 1, 0.7, C.IRON); }); b.up('cyl', 0, 0.8, 0, 5.2, 7.2, 5.2, o.col);
    b.up('hemi', 0, 7.9, 0, 5.2, 1.9, 5.2, shade(o.col, 0.1));
    [1.2, 7.2].forEach(function (y) { b.up('cyl', 0, y, 0, 5.4, 0.5, 5.4, shade(o.col, -0.3)); }); b.up('cyl', -1, 9, 0, 1, 2.6, 1, C.IRON);
    b.up('cyl', -1, 11.4, 0, 1.5, 0.3, 1.5, C.IRON);
    // two gauges for eyes, and a grate it can smile with
    [-1, 1].forEach(function (s) {
      b.push(s * 1.05, 5.8, 2.36, 0, s * 0.4, 0); b.add('cyl', 0, 0, 0.1, 1.7, 0.4, 1.7, C.BRASS, { r: [HALF, 0, 0], m: 'metal' });
      b.add('cyl', 0, 0, 0.16, 1.3, 0.4, 1.3, '#fff8ea', { r: [HALF, 0, 0] });
      b.add('sph', s * -0.14, -0.06, 0.36, 0.5, 0.6, 0.2, C.INK); b.add('box', 0, 0.98, 0.3, 1.3, 0.24, 0.3, C.IRON, { r: [0, 0, s * -0.22] });
      b.pop();
    });
    b.add('cyl', 0, 4.7, 2.7, 0.7, 0.6, 0.7, C.BRASS, { r: [HALF, 0, 0] }); b.push(0, 3.4, 2.5, 0, 0, PI);
    b.up('pk_half', 0, 0, 0, 3.2, 1.5, 0.7, C.IRON);
    b.up('pk_half', 0, 0.16, 0.06, 2.6, 1.1, 0.7, o.lit ? '#ffb02e' : '#2a2230', { glow: o.lit ? 1 : 0 });
    [-0.7, 0, 0.7].forEach(function (x) { b.box(x, 0.02, 0.1, 0.16, 1.2, 0.74, C.IRON); }); b.pop();
    b.rod([2.4, 6.6, 0], [3, 6.6, 0], 0.7, C.BRASS); b.rod([3, 0, 0], [3, 6.8, 0], 0.5, C.BRASS, { m: 'metal' }); b.mark('steam', -1, 11.8, 0);
    b.mark('fire', 0, 2.8, 2.8);
  });
  prop('sewingMachine', [6.6, 6.2, 3.6], 'home craft cloth', { col: any('#2a303c', '#3f8f8a', '#e8703a') }, function (b, o) {
    b.box(0, 0, 0, 6.4, 0.9, 3, C.WOOD, { t: 'rbox' }); b.box(1.9, 0.8, 0, 1.4, 4, 1.4, o.col, { t: 'rbox' });
    b.box(-0.2, 3.7, 0, 5.4, 1.4, 1.4, o.col, { t: 'pk_plump' }); b.box(-2.2, 2.5, 0, 1, 1.6, 1.1, o.col, { t: 'rbox' });
    b.add('cyl', 2.8, 4.2, 0, 1.7, 0.4, 1.7, C.STEEL, { r: [0, 0, HALF], m: 'metal' }); b.up('cyl', 0.6, 5, 0, 0.7, 1, 0.7, '#ff7fae');
    b.up('cyl', 0.6, 5.9, 0, 0.3, 0.3, 0.3, C.STEEL); b.box(0.2, 4.1, 0.68, 2.4, 0.5, 0.1, C.GOLD);
    b.mover('needle', -2.2, 1.9, 0, { bob: 0.24, rate: 4 }, function () { b.add('cyl', 0, 0.2, 0, 0.16, 1.7, 0.16, C.STEEL, { m: 'metal' }); });
    b.box(-1.6, 0.86, 0.3, 3, 0.16, 3, '#ffd76a', { r: [0, 0.2, 0], dec: 'jl_gingham' });
  });
  prop('dressForm', [3.8, 7.7, 3.2], 'theatre home cloth craft', { col: '#e8d2b0', dress: any('', '#e8433a', '#2f6fd4', '#42a04b') },
      function (b, o) {
    each(3, function (i, a) { b.rod([0, 1.1, 0], [sin(a) * 1.4, 0, cos(a) * 1.4], 0.26, C.WOOD); }); b.up('cyl', 0, 0.9, 0, 0.36, 2.4, 0.36, C.WOOD);
    b.up('pk_taper', 0, 3, 0, 2.2, 1.7, 1.7, o.col); b.box(0, 4.4, 0, 2.3, 2.1, 1.6, o.col, { t: 'pk_plump' });
    b.up('cyl', 0, 6.3, 0, 0.8, 0.8, 0.8, o.col); b.up('cyl', 0, 7, 0, 0.9, 0.16, 0.9, C.WOOD); b.up('sph', 0, 7.1, 0, 0.5, 0.5, 0.5, C.WOOD);
    [-1, 1].forEach(function (s) { b.add('box', s * 0.44, 5.6, 0.84, 0.26, 1.9, 0.1, '#ffd23f', { r: [-0.04, 0, s * 0.1] }); });
    if (o.dress) {
      b.up('pk_taper', 0, 1.6, 0, 3.8, 3.2, 3.2, o.dress); b.box(0, 4.5, 0, 2.5, 1.7, 1.9, o.dress, { t: 'pk_plump' });
      b.up('cyl', 0, 4.5, 0, 2.62, 0.4, 2.1, shade(o.dress, 0.4));
    }
  });
  prop('clothesRail', [8.3, 6.7, 2.7], 'theatre home shop cloth', { n: 7 }, function (b, o, r) {
    var n = PK.clamp(Math.round(o.n) || 7, 1, 10), cols = ['#e8433a', '#ffd23f', '#2f8fd0', '#8a5bd0', '#42a04b', '#ff7fae', '#f28a2a'];
    [-3.9, 3.9].forEach(function (x) {
      b.up('cyl', x, 0.3, 0, 0.26, 6.4, 0.26, C.STEEL, { m: 'metal' }); b.rod([x, 0.5, -1.2], [x, 0.5, 1.2], 0.26, C.STEEL);
      [-1.1, 1.1].forEach(function (z) { b.add('sph', x, 0.25, z, 0.5, 0.5, 0.5, C.INK); });
    });
    b.rod([-4, 6.6, 0], [4, 6.6, 0], 0.26, C.STEEL, { m: 'metal' }); b.rod([-3.9, 0.6, 0], [3.9, 0.6, 0], 0.2, C.STEEL);
    each(n, function (i) {
      var x = -3 + (i + 0.5) * 6 / n, h = r.range(2.4, 4.2), c = cols[(i * 3 + r.int(0, 1)) % 7]; b.up('cyl', x, 6, 0, 0.12, 0.66, 0.12, C.INK);
      b.box(x, 6 - h, 0, 0.6, h, 2, c, { t: 'rbox' }); if (i % 2) b.box(x, 6 - h - 0.06, 0, 0.72, 0.46, 2.12, shade(c, -0.25));
    });
  });
  prop('clothesHanger', [3.3, 2.1, 0.3], 'hang home cloth small', { col: C.PALEWOOD }, function (b, o) {
    wire(b, [[-0.4, -0.3, 0], [-0.2, -0.06, 0], [0.2, -0.06, 0], [0.34, -0.36, 0], [0, -0.7, 0], [0, -1.1, 0]], 0.12, C.STEEL);
    [-1, 1].forEach(function (s) { b.rod([0, -1.05, 0], [s * 1.6, -2, 0], 0.26, o.col, { t: 'rbox' }); });
    b.rod([-1.5, -2.06, 0], [1.5, -2.06, 0], 0.16, o.col);
  });
  prop('highChair', [3.3, 6.4, 3.7], 'home furniture', { col: any('#ffffff', '#ffd76a', '#a8d8f0') }, function (b, o) {
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q) {
      b.rod([q[0] * 1.5, 0, q[1] * 1.5], [q[0] * 0.9, 3.4, q[1] * 0.9], 0.34, C.PALEWOOD);
    });
    [-1, 1].forEach(function (s) { b.rod([-1.2, 1.5, s * 1.25], [1.2, 1.5, s * 1.25], 0.2, C.PALEWOOD); });
    b.box(0, 3.3, 0, 2.4, 0.5, 2.4, o.col, { t: 'rbox' }); b.box(0, 3.6, -1.1, 2.4, 2.8, 0.44, o.col, { t: 'rbox' });
    [-1.15, 1.15].forEach(function (x) { b.box(x, 3.6, 0, 0.3, 1.3, 2.2, o.col, { t: 'rbox' }); });
    b.box(0, 4.7, 1.2, 3.2, 0.24, 1.6, o.col, { t: 'rbox' }); b.up('pk_taper', 0.5, 4.9, 1.2, 1, 0.5, 1, '#ff7a5a', { r: [PI, 0, 0] });
    b.up('sph', 0.5, 5.1, 1.2, 0.8, 0.5, 0.8, '#ffb02e'); b.mark('seat', 0, 3.8, 0);
  });
  prop('foldingChair', [2.6, 4.7, 2.6], 'home furniture camp film small', { col: any('#52b6ea', '#ff7a5a', '#8fca45') }, function (b, o) {
    [-1.2, 1.2].forEach(function (x) {
      b.rod([x, 0, 1.2], [x, 4.6, -1.2], 0.2, C.STEEL, { m: 'metal' }); b.rod([x * 0.86, 0, -1.2], [x * 0.86, 2.4, 1], 0.2, C.STEEL, { m: 'metal' });
    });
    b.box(0, 2.2, 0.1, 2.5, 0.24, 2, o.col, { t: 'rbox' }); b.push(0, 3.9, -0.84, -0.48, 0, 0);
    b.box(0, -0.6, 0, 2.5, 1.2, 0.24, o.col, { t: 'rbox' }); b.pop(); b.rod([-1.2, 0.3, 1.04], [1.2, 0.3, 1.04], 0.16, C.STEEL);
    b.mark('seat', 0, 2.4, 0.1);
  });
  prop('campBed', [3.6, 2.3, 7.4], 'camp travel furniture', { col: '#6a8a5a', col2: any('#e8433a', '#2f6fd4', '#f28a2a') }, function (b, o) {
    [-2.9, 0, 2.9].forEach(function (z) { [-1, 1].forEach(function (s) { b.rod([s * 1.6, 0, z], [s * -1.6, 1.3, z], 0.2, C.PALEWOOD); }); });
    [-1.7, 1.7].forEach(function (x) { b.rod([x, 1.3, -3.7], [x, 1.3, 3.7], 0.24, C.PALEWOOD); });
    b.box(0, 1.2, 0, 3.3, 0.2, 7.3, o.col); b.box(0, 1.36, 0.8, 3, 0.8, 5.4, o.col2, { t: 'pk_plump' });
    b.box(0, 1.36, -2.8, 2.4, 0.7, 1.3, '#ffffff', { t: 'pk_plump' }); b.box(0, 1.44, -1.5, 3.04, 0.8, 0.7, shade(o.col2, 0.4), { t: 'rbox' });
  });
  prop('firstAidBox', [4, 3.6, 1.9], 'rescue school small box', { col: '#ffffff', cross: '#2f9a5a' }, function (b, o) {
    b.box(0, 0, 0, 4, 2.9, 1.7, o.col, { t: 'rbox' }); b.add('cyl', 0, 1.45, 0.82, 2, 0.16, 2, o.cross, { r: [HALF, 0, 0] });
    b.add('box', 0, 1.45, 0.92, 1.3, 0.44, 0.1, '#ffffff'); b.add('box', 0, 1.45, 0.94, 0.44, 1.3, 0.12, '#ffffff');
    b.add('arch', 0, 3.2, 0, 1.6, 0.8, 0.4, o.cross); [-1.3, 1.3].forEach(function (x) { b.box(x, 2.3, 0.84, 0.4, 0.5, 0.12, C.STEEL); });
  });
  prop('stretcher', [2.7, 1.2, 9], 'rescue sport', { col: '#f28a2a' }, function (b, o) {
    [-1.2, 1.2].forEach(function (x) {
      b.rod([x, 0.7, -4.5], [x, 0.7, 4.5], 0.26, C.PALEWOOD); [-3, 3].forEach(function (z) { b.box(x, 0, z, 0.3, 0.7, 0.4, C.IRON); });
    });
    b.box(0, 0.6, 0, 2.5, 0.2, 7, o.col); [-3, 3].forEach(function (z) { b.rod([-1.2, 0.6, z], [1.2, 0.6, z], 0.2, C.IRON); });
    b.box(0, 0.76, -2.6, 1.9, 0.4, 1.3, '#ffffff', { t: 'rbox' }); [-0.6, 1.6].forEach(function (z) { b.box(0, 0.62, z, 2.54, 0.24, 0.3, C.INK); });
  });

  // ---- to win, to wear and to wave about
  /* from the biology room; he answers to Humphrey */
  prop('skeleton', [4, 7.4, 2.3], 'school spooky friendly party', { stand: 1, hivis: 0 }, function (b, o) {
    var W = '#f4efe0', c = o.hivis ? '#ffe04a' : W;
    if (o.stand) {
      b.up('cyl', 0, 0, -0.5, 2, 0.3, 2, C.IRON); b.up('cyl', 0, 0.2, -0.8, 0.2, 6.3, 0.2, C.STEEL);
      b.rod([0, 6.4, -0.8], [0, 6.4, -0.5], 0.2, C.STEEL);
    }
    b.push(0, o.stand ? 0.5 : 0, 0);
    [-1, 1].forEach(function (s) {
      b.box(s * 0.6, 0, 0.24, 0.5, 0.3, 1.1, W, { t: 'rbox' }); b.rod([s * 0.58, 0.2, 0], [s * 0.54, 1.5, 0.12], 0.28, W);
      b.add('sph', s * 0.54, 1.5, 0.1, 0.5, 0.44, 0.5, W); b.rod([s * 0.54, 1.5, 0.1], [s * 0.42, 2.8, 0], 0.32, W);
    });
    b.box(0, 2.6, 0, 1.5, 0.5, 0.8, W, { t: 'rbox' }); b.up('cyl', 0, 2.9, -0.1, 0.3, 2.4, 0.3, W);
    b.box(0, 3.5, 0, 1.24, 0.24, 0.9, c, { t: 'rbox' }); b.box(0, 3.94, 0, 1.44, 0.24, 1, c, { t: 'rbox' });
    b.box(0, 4.38, 0, 1.56, 0.24, 1, c, { t: 'rbox' }); b.rod([-1, 4.8, 0], [1, 4.8, 0], 0.3, W);
    b.box(0, 5.4, 0, 1.7, 1.5, 1.4, W, { t: 'pk_plump' }); b.box(0, 5.12, 0.1, 1.1, 0.46, 1, W, { t: 'rbox' });
    [-1, 1].forEach(function (s) {
      b.add('sph', s * 0.38, 6.14, 0.62, 0.48, 0.56, 0.3, C.INK); b.box(s * 0.2, 5.2, 0.58, 0.08, 0.3, 0.08, '#8a8474');
    });
    b.add('tri', 0, 5.76, 0.68, 0.24, 0.24, 0.1, C.INK); b.box(0, 5.2, 0.58, 0.08, 0.3, 0.08, '#8a8474');
    b.mover('wave', 1, 4.8, 0, { swing: 0.35, rate: 0.9, axis: 'z' }, function () {
      b.rod([0, 0, 0], [0.9, -0.5, 0.1], 0.26, W); b.rod([0.9, -0.5, 0.1], [1, 0.9, 0.2], 0.24, W); b.add('mitten', 1, 1.2, 0.2, 0.6, 0.8, 0.3, W);
    });
    b.rod([-1, 4.8, 0], [-1.6, 3.9, 0.1], 0.26, W); b.rod([-1.6, 3.9, 0.1], [-0.8, 3, 0.4], 0.24, W);
    b.add('sph', -0.74, 2.94, 0.42, 0.44, 0.44, 0.4, W); b.pop();
  });
  prop('armour', [4.5, 9.3, 3], 'castle museum', { col: '#b9c2cf', plume: any('#e8433a', '#2f6fd4', '#f7c832') }, function (b, o) {
    var c = o.col, M = { m: 'metal' }, D = shade(c, -0.25); b.box(0, 0, 0, 3.6, 0.6, 3, C.WOOD);
    [-1, 1].forEach(function (s) {
      b.box(s * 0.62, 0.6, 0.24, 0.8, 0.5, 1.6, c, { t: 'rbox', m: 'metal' }); b.up('cyl', s * 0.6, 0.9, 0, 0.8, 1.4, 0.8, c, M);
      b.add('sph', s * 0.6, 2.3, 0.14, 0.9, 0.7, 0.9, D, M); b.up('cyl', s * 0.56, 2.4, 0, 0.9, 1.2, 0.9, c, M);
      b.add('sph', s * 1.36, 5.7, 0, 1.2, 1.1, 1.3, D, M); b.rod([s * 1.45, 5.6, 0], [s * 1.75, 4.3, 0.1], 0.62, c, M);
      b.rod([s * 1.75, 4.3, 0.1], [s * 1.7, 3.6, 1], 0.56, c, M); b.add('rbox', s * 1.7, 3.5, 1.1, 0.7, 0.7, 0.8, D, M);
    });
    b.up('pk_taper', 0, 3.2, 0, 2.4, 1, 1.9, D, M); b.box(0, 4, 0, 2.4, 2.2, 1.7, c, { t: 'pk_plump', m: 'metal' });
    b.box(0, 4.3, 0.76, 0.24, 1.6, 0.24, D); b.up('cyl', 0, 6, 0, 1.1, 0.4, 1.1, D, M);
    b.up('cyl', 0, 6.3, 0, 1.6, 1, 1.6, c, M); b.up('hemi', 0, 7.24, 0, 1.6, 0.9, 1.6, c, M); b.box(0, 6.84, 0.66, 1.2, 0.18, 0.3, C.INK);
    b.add('pk_leaf', 0, 8.4, -0.5, 0.9, 1.9, 0.6, o.plume, { r: [-0.5, 0, 0] });
    b.up('cyl', 1.75, 0.6, 1.2, 0.24, 7.6, 0.24, C.WOOD); b.up('cone', 1.75, 8.1, 1.2, 0.4, 1.2, 0.4, c, M);
    b.add('blade', 1.75, 7.4, 1.2, 1.4, 1.3, 0.2, c, M);
  });
  prop('tooth', [3.6, 4.6, 3.2], 'giant friendly story small', { col: '#fffaf0', face: 1 }, function (b, o) {
    [[-0.9, 0.7], [0.9, 0.7], [-0.9, -0.7], [0.9, -0.7]].forEach(function (q) {
      b.up('pk_taper', q[0], 0, q[1], 1.6, 2.4, 1.4, shade(o.col, -0.06), { r: [PI, 0, 0] }); b.add('sph', q[0], 3.95, q[1], 1.8, 1.3, 1.7, o.col);
    });
    b.box(0, 1.6, 0, 3.6, 2.7, 3.1, o.col, { t: 'pk_plump' }); if (o.face) b.face(0, 3, 1.5, 2.2, { cheek: '#ffb0b8' });
  });
  prop('foamHand', [4, 7.3, 1.5], 'sport party giant', { col: any('#2f8fd0', '#e8433a', '#42a04b', '#8a5bd0'), text: 'NO. 1' }, function (b, o) {
    var c = o.col; b.box(0, 0, 0, 2.3, 1.4, 1.2, shade(c, -0.2), { t: 'rbox' }); b.box(0, 1, 0, 3.1, 3, 1.4, c, { t: 'pk_plump' });
    b.box(-0.85, 3.2, 0, 1.3, 4.1, 1.2, c, { t: 'pk_plump' });
    [0.28, 1.02].forEach(function (x) { b.box(x, 3.2, 0.12, 0.96, 1.4, 1.3, shade(c, 0.1), { t: 'pk_plump' }); });
    b.add('pk_plump', 1.6, 2.7, 0, 0.9, 2, 1, shade(c, 0.1), { r: [0, 0, -0.55] }); b.sign(o.text, -0.1, 1.7, 0.68, 2.1, 1.1, 0.12, c, '#ffffff');
  });
  prop('balloonDog', [2, 7, 5.7], 'party fair toy', { col: any('#ff5f8f', '#52b6ea', '#8fca45', '#ffb02e', '#b58cff'), kind: any('dog', 'giraffe') },
      function (b, o) {
    var c = o.col, up = o.kind === 'giraffe' ? 2.6 : 0.5, y = 3.1 + up;
    function sausage(a, q, w) { b.rod(a, q, w, c, { t: 'pk_pill' }); }
    [[-1, 1.1], [1, 1.1], [-1, -1.3], [1, -1.3]].forEach(function (q) { sausage([q[0] * 0.66, 0.05, q[1] * 1.15], [q[0] * 0.32, 2, q[1]], 0.8); });
    sausage([0, 2.1, -1.5], [0, 2.1, 1.3], 1); sausage([0, 2.2, 1.1], [0, y, 1.5], 0.86); sausage([0, y - 0.1, 1.3], [0, y - 0.2, 3], 0.86);
    sausage([0, 2.2, -1.5], [0, 3.8, -2.4], 0.5);
    [-1, 1].forEach(function (s) { sausage([0, y, 1.4], [s * 0.7, y + 1.3, 1], 0.6); });
    b.add('sph', 0, y - 0.2, 3.02, 0.3, 0.3, 0.3, shade(c, -0.25));
  });
  prop('swimRing', [4.6, 4.7, 5.5], 'beach water toy party small', { col: any('#ff7fae', '#52b6ea', '#ffb02e'),
      kind: any('duck', 'flamingo', 'ring') }, function (b, o) {
    var k = o.kind, c = k === 'duck' ? '#ffd23f' : (k === 'flamingo' ? '#ff8fb8' : o.col);
    b.add('pk_dough', 0, 0.86, 0, 4.6, 1.72, 4.6, c, k === 'ring' ? { dec: 'xm_parachute', dw: 1 } : null);
    if (k === 'duck') {
      b.add('sph', 0, 1.8, 1.8, 1.5, 1.4, 1.4, c); b.add('sph', 0, 3, 1.9, 2, 1.9, 1.9, c);
      b.box(0, 2.55, 2.7, 1.1, 0.4, 0.9, '#ff8a2a', { t: 'rbox' });
      [-1, 1].forEach(function (s) { b.add('sph', s * 0.5, 3.3, 2.66, 0.34, 0.44, 0.24, C.INK); });
      b.add('cone', 0, 1.7, -2, 1, 1.2, 0.8, c, { r: [-0.6, 0, 0] });
    }
    if (k === 'flamingo') {
      b.rod([0, 1, 1.9], [0, 3, 2.4], 0.8, c, { t: 'pk_pill' }); b.rod([0, 2.8, 2.4], [0, 4.2, 1.7], 0.76, c, { t: 'pk_pill' });
      b.add('sph', 0, 4.2, 1.8, 1.1, 1, 1.3, c); b.rod([0, 4.2, 2.3], [0, 3.5, 2.9], 0.5, '#fff6f0', { t: 'rbox' });
      b.add('sph', 0, 3.42, 2.92, 0.46, 0.5, 0.4, C.INK);
      [-1, 1].forEach(function (s) {
        b.add('sph', s * 0.46, 4.4, 2.1, 0.2, 0.3, 0.24, C.INK); b.add('sph', s * 1.9, 1.7, -0.5, 0.7, 1, 2, shade(c, 0.2), { r: [0.3, 0, 0] });
      });
    }
  });
  prop('rosette', [4.2, 6.3, 2], 'farm sport party sign small', { col: any('#e8433a', '#2f6fd4', '#42a04b'), text: '1ST' }, function (b, o) {
    [-1, 1].forEach(function (s) { b.add('box', s * 0.7, 1.7, -0.1, 1.1, 3.4, 0.14, shade(o.col, -0.12), { r: [0, 0, s * 0.2] }); });
    b.add('ruffle', 0, 4.1, 0, 4.2, 2, 4.2, o.col, { r: [HALF, 0, 0] }); b.add('cyl', 0, 4.1, 0.1, 2.9, 0.4, 2.9, '#ffffff', { r: [HALF, 0, 0] });
    b.add('cyl', 0, 4.1, 0.16, 2.5, 0.4, 2.5, o.col, { r: [HALF, 0, 0] }); b.sign(o.text, 0, 3.6, 0.36, 1.7, 1, 0.1, o.col, '#ffffff');
  });
  prop('medal', [2.6, 5.3, 0.8], 'sport treasure small', { col: C.GOLD, ribbon: any('#e8433a', '#2f6fd4', '#42a04b'), text: '1' }, function (b, o) {
    [-1, 1].forEach(function (s) {
      b.rod([0, 2.4, s * 0.06], [s * 0.95, 5.3, s * 0.06], 0.7, s > 0 ? o.ribbon : shade(o.ribbon, -0.15), { t: 'box', d: 0.1 });
    });
    b.up('cyl', 0, 2.2, 0, 0.5, 0.4, 0.5, o.col, { m: 'metal' });
    b.add('cyl', 0, 1.3, 0, 2.6, 0.4, 2.6, o.col, { r: [HALF, 0, 0], m: 'metal' });
    b.add('cyl', 0, 1.3, 0, 2, 0.52, 2, shade(o.col, 0.25), { r: [HALF, 0, 0] });
    b.sign(o.text, 0, 0.8, 0.26, 1.1, 1.04, 0.1, shade(o.col, 0.25), '#8a5a1a');
  });
  prop('scorePaddle', [2.8, 5.4, 0.5], 'sport sign film small', { text: '10', col: '#ffffff' }, function (b, o) {
    b.box(0, 0, 0, 0.5, 3, 0.34, C.PALEWOOD); b.add('cyl', 0, 4, 0, 2.8, 0.24, 2.8, C.INK, { r: [HALF, 0, 0] });
    b.add('cyl', 0, 4, 0, 2.5, 0.44, 2.5, o.col, { r: [HALF, 0, 0] });
    [0, PI].forEach(function (a) { b.push(0, 0, 0, 0, a, 0); b.sign(o.text, 0, 3.4, 0.22, 1.6, 1.2, 0.08, o.col, C.INK); b.pop(); });
  });
  prop('hat', [4, 3.6, 3.9], 'cloth party theatre small', { kind: any('top', 'bowler', 'straw', 'cowboy', 'wizard', 'beanie'), col: '' },
      function (b, o) {
    var k = o.kind, c = o.col || { top: '#2a2c36', bowler: '#4a3a34', straw: '#f0d48a', cowboy: '#a8703e', wizard: '#4a3a9a', beanie: '#e8433a' }[k]
        || '#2a2c36', band = k === 'straw' ? '#e8433a' : (k === 'bowler' ? C.INK : '#c04a7a');
    if (k === 'cowboy') {
      b.up('cowbrim', 0, 0, 0, 4.2, 0.9, 4.2, c); b.up('pk_taper', 0, 0.1, 0, 2.5, 1.8, 2.2, c); b.up('cyl', 0, 0.2, 0, 2.6, 0.44, 2.3, '#5a3a26');
      return;
    }
    if (k === 'wizard') {
      b.up('cyl', 0, 0, 0, 4, 0.24, 4, c); b.up('cone', 0, 0.16, 0, 2.7, 3.4, 2.7, c);
      b.add('star', 0.1, 1.2, 0.98, 0.8, 0.76, 0.16, '#ffe27a', { r: [-0.36, 0, 0] }); b.up('cyl', 0, 0.2, 0, 2.66, 0.4, 2.66, '#ffd23f'); return;
    }
    if (k === 'beanie') {
      b.up('hemi', 0, 0.3, 0, 2.9, 1.8, 2.9, c, { dec: 'knit', dw: 1 }); b.up('cyl', 0, 0, 0, 3, 0.8, 3, shade(c, 0.35), { dec: 'knit', dw: 1 });
      b.up('sph', 0, 1.8, 0, 1, 1, 1, '#ffffff'); return;
    }
    b.up('cyl', 0, 0, 0, k === 'top' ? 3.8 : 4, 0.24, k === 'top' ? 3.8 : 4, c);
    if (k === 'bowler') b.up('hemi', 0, 0.2, 0, 2.7, 1.8, 2.7, c); else b.up('cyl', 0, 0.2, 0, 2.5, k === 'top' ? 2.6 : 1.3, 2.5, c);
    b.up('cyl', 0, 0.22, 0, k === 'bowler' ? 2.74 : 2.58, 0.5, k === 'bowler' ? 2.74 : 2.58, band);
  });
  prop('welly', [4.3, 4.7, 3.6], 'garden farm cloth rain', { col: any('#42a04b', '#e8433a', '#ffd23f', '#2f6fb8'), pair: 1 }, function (b, o) {
    (o.pair ? [-1, 1] : [0]).forEach(function (s) {
      b.push(s * 1.1, 0, s * -0.2, 0, s * 0.16, 0); b.box(0, 0, 0.3, 1.6, 0.3, 3, shade(o.col, -0.4), { t: 'rbox' });
      b.box(0, 0.2, 0.5, 1.6, 1.3, 2.7, o.col, { t: 'pk_plump' }); b.up('cyl', 0, 0.5, -0.3, 1.6, 4, 1.6, o.col);
      b.up('cyl', 0, 4.1, -0.3, 1.74, 0.5, 1.74, shade(o.col, 0.4)); b.up('cyl', 0, 4.52, -0.3, 1.3, 0.14, 1.3, '#3a2a30');
      b.box(0, 3.1, 0.5, 0.6, 0.8, 0.1, '#ffffff'); b.pop();
    });
  });
  prop('trainer', [3.4, 4.2, 9], 'giant cloth sport home', { col: any('#f7f7f3', '#e8433a', '#2f8fd0', '#ffb81f'), col2: '#2a303c' },
      function (b, o) {
    b.box(0, 0, 0, 3.3, 0.9, 9, '#ffffff', { t: 'pk_plump' }); b.box(0, 0.5, 0, 3.36, 0.24, 8.8, o.col2, { t: 'rbox' });
    b.box(0, 0.7, 2.2, 3, 1.8, 4.2, o.col, { t: 'pk_plump' }); b.box(0, 0.7, -1.9, 3, 3.1, 4.8, o.col, { t: 'pk_plump' });
    b.box(0, 3.6, -2.2, 1.9, 0.3, 3, '#3a2a30', { t: 'rbox' }); b.box(0, 1.2, -4.1, 1, 2.8, 0.5, o.col2, { t: 'rbox' });
    b.rod([0, 2.4, 2.6], [0, 3.9, 0.1], 1.7, '#ffffff', { t: 'rbox', d: 0.4 });
    each(4, function (i) { var t = i / 3; b.box(0, 2.62 + t * 1.1, 2.24 - t * 1.8, 1.9, 0.16, 0.34, o.col2); });
    [-1, 1].forEach(function (s) {
      b.add('bolt', s * 1.53, 1.9, -1.4, 2.4, 1.7, 0.16, o.col2, { r: [0, HALF, 0] });
      b.add('torus', s * 0.66, 3.9, 0, 1.2, 1, 0.8, o.col2, { r: [0.3, 0, s * 0.3] });
    });
  });
  prop('glove', [2.9, 4.2, 1], 'winter cloth small', { col: any('#e8433a', '#2f8fd0', '#42a04b'), lie: 0 }, function (b, o) {
    if (o.lie) b.push(0, 0.5, 2, -HALF, 0, 0); else b.push(0, 0, 0); b.up('mitten', 0, 0.9, 0, 2.9, 3.3, 0.9, o.col);
    b.box(0, 0, 0, 1.9, 1.2, 1, shade(o.col, 0.5), { t: 'rbox' }); b.add('snowflake', 0.1, 2.5, 0.46, 1.1, 1.1, 0.12, '#ffffff'); b.pop();
  });
  prop('bouquet', [3.6, 4.9, 3.3], 'party plant small', { cols: ['#ff5f8f', '#ffd23f', '#ffffff', '#b58cff', '#ff8a4a'], lie: 0 },
      function (b, o, r) {
    if (o.lie) b.push(0, 1.5, -2.4, HALF, 0, 0); else b.push(0, 0, 0);
    b.up('cone', 0, 0, 0, 3.2, 3.6, 3.2, '#fff3e0', { r: [PI, 0, 0], dec: 'jl_gingham', dw: 1 }); b.add('sph', 0, 3.4, 0, 2.7, 1.3, 2.7, '#4a9a4a');
    each(7, function (i, a) {
      var q = i ? 1.02 : 0, y = i ? 3.9 + (i % 2) * 0.22 : 4.6;
      b.add('pk_daisy', sin(a) * q, y, cos(a) * q, 1.5, 1.5, 0.4, o.cols[i % o.cols.length] || '#ff5f8f', { r: [-HALF + (i ? 0.6 : 0), a, 0] });
      b.add('sph', sin(a) * q * 1.12, y + 0.14, cos(a) * q * 1.12, 0.5, 0.4, 0.5, '#ffb02e');
    });
    b.up('cyl', 0, 1.3, 0, 1.3, 0.4, 1.3, '#e8433a'); b.add('bowtie', 0, 1.5, 0.7, 1.7, 1, 0.3, '#e8433a'); b.pop();
  });
  prop('diamondRing', [3.1, 4.3, 3.9], 'treasure giant story small party', { col: '#bff0ff', box: 1 }, function (b, o) {
    if (o.box) {
      b.box(0, 0, 0, 3.1, 1.2, 2.7, '#8a2a4a', { t: 'rbox' }); b.box(0, 1.06, 0, 2.7, 0.2, 2.3, '#fff3f6', { t: 'rbox' });
      b.push(0, 1.1, -1.24, -0.3, 0, 0); b.box(0, 0, -0.3, 3.1, 2.6, 0.7, '#8a2a4a', { t: 'rbox' });
      b.box(0, 0.2, 0.06, 2.6, 2.2, 0.2, '#fff3f6', { t: 'rbox' }); b.pop();
    }
    b.push(0, o.box ? 0.6 : 0, 0.2); b.add('pk_hoop', 0, 1.3, 0, 2.6, 2.6, 2.6, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
    b.up('pk_cup', 0, 2.4, 0, 0.9, 0.5, 0.9, C.GOLD, { m: 'metal' }); b.add('gem', 0, 3.1, 0, 1.4, 1.2, 1.4, o.col, { glow: 0.3 }); b.pop();
  });
  prop('brideGroom', [4.9, 5.2, 4], 'party food story small', { arch: 1 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 4, 0.4, 4, '#ffffff'); b.up('ruffle', 0, 0.1, 0, 4, 0.6, 4, '#fff3f6');
    b.box(-0.8, 0.4, 0, 0.9, 1.3, 0.7, '#2a2c36', { t: 'rbox' }); b.box(-0.8, 1.6, 0, 1.1, 1.1, 0.7, '#2a2c36', { t: 'rbox' });
    b.add('bowtie', -0.8, 2.5, 0.38, 0.5, 0.26, 0.14, '#e8433a'); b.box(-0.8, 2.66, 0, 0.9, 0.9, 0.86, C.SKIN, { t: 'pk_plump' });
    b.up('cyl', -0.8, 3.5, 0, 1.1, 0.12, 1.1, '#2a2c36'); b.up('cyl', -0.8, 3.56, 0, 0.74, 0.7, 0.74, '#2a2c36');
    b.up('cone', 0.8, 0.4, 0, 1.9, 2.4, 1.7, '#ffffff'); b.box(0.8, 1.6, 0, 1, 1, 0.66, '#ffffff', { t: 'rbox' });
    b.box(0.8, 2.56, 0, 0.9, 0.9, 0.86, C.SKIN, { t: 'pk_plump' }); b.up('hemi', 0.8, 3.1, -0.14, 1.1, 0.6, 1.1, '#7a4c2c');
    b.add('cape', 0.8, 2.3, -0.56, 1.4, 2.4, 0.4, '#ffffff', { a: 0.8 }); b.up('pk_daisy', 0.5, 1.6, 0.5, 0.6, 0.6, 0.2, '#ff5f8f');
    [-0.8, 0.8].forEach(function (x) { [-0.2, 0.2].forEach(function (q) { b.add('sph', x + q, 3.14, 0.42, 0.12, 0.16, 0.1, C.INK); }); });
    if (o.arch) b.add('pk_hoop', 0, 2.7, -0.8, 4.9, 2, 4.9, '#a8d8a0', { r: [HALF, 0, 0] });
  });

  // ---- and to put down somewhere and forget
  prop('phone', [4, 7.8, 0.8], 'giant home light', { col: '#2a2c36', call: '43 MISSED CALLS', lit: 1, lie: 0 }, function (b, o) {
    if (o.lie) b.push(0, 0.36, 3.9, -HALF, 0, 0); else b.push(0, 0, 0); b.box(0, 0, 0, 4, 7.8, 0.66, o.col, { t: 'rbox' });
    b.box(0, 0.4, 0.06, 3.6, 7, 0.6, o.lit ? '#3a6ad0' : '#1a1c24', { glow: o.lit ? 0.7 : 0 });
    if (o.lit) {
      b.sign(o.call, 0, 5, 0.36, 3.2, 1.3, 0.06, '#ffffff', '#e8433a', { glow: 0.6 });
      each(9, function (i) {
        b.box(-1.1 + (i % 3) * 1.1, 3.7 - Math.floor(i / 3) * 1.1, 0.34, 0.8, 0.8, 0.12,
            ['#ffb02e', '#42a04b', '#ff5f8f', '#52d8ff', '#ffffff', '#8a5bd0', '#8fca45', '#e8433a', '#ffd23f'][i], { glow: 0.6 });
      });
    }
    b.add('cyl', -1.3, 7, -0.34, 0.7, 0.2, 0.7, C.INK, { r: [HALF, 0, 0] }); b.pop();
  });
  prop('remote', [2.4, 8, 1], 'giant home small', { col: '#2a303c', lie: 0 }, function (b, o) {
    if (o.lie) b.push(0, 0.4, 4, -HALF, 0, 0); else b.push(0, 0, 0); b.box(0, 0, 0, 2.4, 8, 0.8, o.col, { t: 'rbox' });
    b.add('cyl', 0, 7.2, 0.42, 0.6, 0.12, 0.6, '#ff4a3a', { r: [HALF, 0, 0], glow: 0.5 });
    b.add('cyl', 0, 5.4, 0.42, 1.7, 0.14, 1.7, '#4a5264', { r: [HALF, 0, 0] });
    b.add('cyl', 0, 5.4, 0.48, 0.7, 0.14, 0.7, '#ffffff', { r: [HALF, 0, 0] });
    each(9, function (i) { b.box(-0.7 + (i % 3) * 0.7, 3.3 - Math.floor(i / 3) * 0.7, 0.4, 0.5, 0.5, 0.14, '#d5d9df', { t: 'rbox' }); });
    [['#e8433a', -0.75], ['#42a04b', -0.25], ['#ffd23f', 0.25], ['#2f8fd0', 0.75]].forEach(function (q) {
      b.box(q[1], 0.7, 0.4, 0.36, 0.3, 0.12, q[0]);
    });
    b.pop();
  });
  prop('laptop', [4.6, 3.2, 4.1], 'home school work light small', { col: '#c5cad3', text: 'UPDATING', lit: 1 }, function (b, o) {
    b.box(0, 0, 0.3, 4.6, 0.26, 3.2, o.col, { t: 'rbox' }); b.box(0, 0.22, 0, 4, 0.08, 1.5, '#2a303c');
    each(4, function (i) { b.box(0, 0.26, -0.56 + i * 0.36, 3.8, 0.08, 0.24, '#5a6272'); }); b.box(0, 0.23, 1.3, 1.3, 0.06, 0.8, shade(o.col, -0.2));
    b.push(0, 0.2, -1.3, -0.24, 0, 0); b.box(0, 0, -0.1, 4.6, 3.1, 0.2, o.col, { t: 'rbox' });
    b.sign(o.text, 0, 0.24, 0.05, 4.2, 2.6, 0.12, o.lit ? '#3a6ad0' : '#1a1c24', '#ffffff', { glow: o.lit ? 0.7 : 0 });
    b.add('heart', 0, 1.6, -0.22, 0.7, 0.68, 0.1, '#ffffff', { r: [0, PI, 0] }); b.pop();
  });
  prop('yarnBall', [3.4, 4.7, 3.8], 'home craft giant toy small', { col: any('#ff7fae', '#52b6ea', '#ffb02e', '#8a5bd0'), needles: 1 },
      function (b, o) {
    b.up('sph', 0, 0, 0, 3.2, 3.2, 3.2, o.col);
    [[0.3, 0, 0.4], [1.2, 0.4, 0], [0.6, 0, 1.4], [1.7, 0, -0.5]].forEach(function (q, i) {
      b.add('pk_band', 0, 1.6, 0, 3.32, 0.5, 3.32, shade(o.col, i % 2 ? 0.18 : -0.12), { r: q });
    });
    b.rope([0.3, 0.13, 0.4], [1.5, 0.12, 1.5], 0.24, o.col); b.rope([1.5, 0.12, 1.5], [0.7, 0.12, 2], 0.24, o.col);
    if (o.needles) [-1, 1].forEach(function (s) {
      b.rod([s * 0.3, 1.6, 0], [s * 1.5, 4.4, -0.4], 0.2, '#d9ab6c'); b.add('sph', s * 1.5, 4.4, -0.4, 0.44, 0.44, 0.44, '#e8433a');
    });
  });
  prop('pouffe', [4.1, 2.4, 4], 'home furniture small', { col: any('#e8705a', '#4aa8a0', '#f0b84a') }, function (b, o) {
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q) {
      b.up('pk_taper', q[0] * 1.2, 0, q[1] * 1.2, 0.5, 0.6, 0.5, C.DARKWOOD, { r: [PI, 0, 0] });
    });
    b.up('cyl', 0, 0.5, 0, 4, 1.4, 4, o.col); b.add('pk_dome', 0, 2.06, 0, 4, 0.5, 4, shade(o.col, 0.12));
    b.up('cyl', 0, 1.7, 0, 4.1, 0.2, 4.1, shade(o.col, -0.3)); b.add('sph', 0, 2.3, 0, 0.5, 0.2, 0.5, shade(o.col, -0.3)); b.mark('seat', 0, 2.3, 0);
  });
  prop('coffeeTable', [7.4, 4.1, 4.4], 'home furniture', { col: C.PALEWOOD, stuff: 1 }, function (b, o) {
    b.box(0, 1.8, 0, 7.4, 0.4, 4.4, o.col, { t: 'rbox' }); b.legs(6.4, 3.4, 1.9, 0.44, shade(o.col, -0.25));
    b.box(0, 0.6, 0, 6, 0.24, 3, shade(o.col, -0.15));
    if (o.stuff) {
      b.put('mug', 2.4, 2.2, 0.7, { k: 0.6 }); b.push(-1.8, 2.2, 0.2, 0, 0.3, 0); b.box(0, 0, 0, 1.9, 0.14, 2.5, '#52b6ea');
      b.box(0.1, 0.12, 0.1, 1.9, 0.14, 2.5, '#ff7a5a'); b.box(0.1, 0.24, -0.6, 1.5, 0.06, 0.6, '#ffffff'); b.pop();
      b.put('plant', 0.5, 2.2, -0.9, { k: 0.36 });
    }
  });
  prop('sprayBottle', [2, 4.8, 2], 'home small', { col: any('#52b6ea', '#8fca45', '#ff7fae'), text: 'SQUIRT' }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 2, 3.4, 1.7, o.col); b.up('cyl', 0, 3.3, 0, 0.7, 0.8, 0.7, '#ffffff');
    b.box(0, 3.9, 0.1, 0.9, 0.9, 1.5, '#e8433a', { t: 'rbox' }); b.box(0, 4.2, 0.9, 0.4, 0.4, 0.5, '#ffffff');
    b.rod([0, 4, 0.5], [0, 3.1, 0.8], 0.36, '#ffffff', { t: 'rbox' }); b.sign(o.text, 0, 0.9, 0.64, 1.3, 0.9, 0.5, '#ffffff', '#2a3a66');
  });
  prop('paintTin', [3, 5.1, 3.1], 'home school street art small', { col: any('#e8433a', '#ffd23f', '#2f8fd0', '#42a04b', '#ff7fae'), brush: 1 },
      function (b, o) {
    b.up('cyl', 0, 0, 0, 2.8, 2.8, 2.8, '#c5cad3', { m: 'metal' }); b.up('cyl', 0, 0.5, 0, 2.86, 1.5, 2.86, o.col);
    b.up('cyl', 0, 2.6, 0, 3, 0.3, 3, '#a9b1bc', { m: 'metal' }); b.up('cyl', 0, 2.8, 0, 2.6, 0.14, 2.6, o.col);
    [[0.9, 1.1, 1.3], [0.4, 0.8, 1.8], [1.2, 0.5, 1]].forEach(function (q) {
      b.box(q[0], 2.86 - q[2], q[1] + 0.32, 0.36, q[2], 0.3, o.col, { t: 'rbox', r: [0, 0.5, 0] });
    });
    if (o.brush) {
      b.push(-0.4, 2.6, -0.2, -0.3, 0, 0.24); b.box(0, 0, 0, 0.9, 0.8, 0.4, o.col); b.box(0, 0.7, 0, 1, 0.5, 0.5, '#a9b1bc', { m: 'metal' });
      b.box(0, 1.1, 0, 0.5, 1.5, 0.36, C.PALEWOOD, { t: 'rbox' }); b.pop();
    }
  });
  prop('stepladder', [3.9, 8.1, 4.8], 'home work film small', { col: '#ffb81f' }, function (b, o) {
    [-1, 1].forEach(function (s) {
      b.rod([s * 1.7, 0, 2.2], [s * 1.1, 7.8, 0.2], 0.4, '#c5cad3', { t: 'box' });
      b.rod([s * 1.7, 0, -2.2], [s * 1.1, 7.8, -0.2], 0.34, '#c5cad3', { t: 'box' });
      b.rod([s * 1.45, 3.4, 1.2], [s * 1.45, 3.4, -1.2], 0.16, C.STEEL);
    });
    each(5, function (i) { var t = (i + 0.8) / 6; b.box(0, t * 7.8, 2.2 - t * 2, 3.2 - t * 1.2, 0.24, 0.9, i % 2 ? '#c5cad3' : o.col); });
    b.box(0, 7.7, 0, 2.8, 0.34, 1.7, o.col, { t: 'rbox' }); b.rod([-1.5, 2, -1.7], [1.5, 2, -1.7], 0.2, '#c5cad3'); b.mark('top', 0, 8, 0);
  });
  prop('dustpan', [3.5, 1.5, 7.2], 'home giant small', { col: any('#2f8fd0', '#e8433a', '#42a04b') }, function (b, o) {
    b.box(0, 0, 0.8, 3.4, 0.24, 3, o.col); b.box(0, 0.1, -0.7, 3.5, 1.2, 0.3, o.col);
    [-1.65, 1.65].forEach(function (x) { b.add('wedge', x, 0.7, 0.7, 0.24, 1.2, 2.9, o.col, { r: [0, PI, 0] }); });
    b.rod([0, 0.9, -0.7], [0, 1.3, -3], 0.8, o.col, { t: 'rbox', d: 0.4 });
    b.push(0.2, 0.3, 1.2, 0, 1.2, 0.1); b.box(0, 0.5, 0, 2.6, 0.5, 0.7, '#ffd23f', { t: 'rbox' }); b.box(0, 0, 0, 2.4, 0.56, 0.6, '#5a4a44');
    b.rod([-1.2, 0.8, 0], [-3, 1.1, 0], 0.5, '#ffd23f', { t: 'rbox' }); b.pop();
    [[-0.9, 1.9], [0.9, 0.2], [1.1, 1.6]].forEach(function (q) { b.add('sph', q[0], 0.36, q[1], 0.5, 0.3, 0.44, '#a8a0b0'); });
  });
  prop('featherDuster', [2.6, 8.4, 2.8], 'home giant', { col: any('#ff8fb8', '#52b6ea', '#ffb02e'), lie: 0 }, function (b, o) {
    longways(b, o, 8.4, 1.3, function () {
      b.up('cyl', 0, 0, 0, 0.5, 4.4, 0.5, C.WOOD); b.up('sph', 0, -0.02, 0, 0.8, 0.8, 0.8, C.WOOD); b.up('cyl', 0, 4.2, 0, 0.9, 0.6, 0.9, C.GOLD);
      each(6, function (i, a) {
        b.push(0, 4.6, 0, 0.36, a, 0); b.up('pk_leaf', 0, 0, 0, 1.6, 3.2, 0.7, i % 2 ? o.col : shade(o.col, 0.25)); b.pop();
      });
      b.up('pk_leaf', 0, 4.6, 0, 1.7, 3.8, 0.9, shade(o.col, 0.12));
      b.up('pk_leaf', 0, 4.6, 0, 1.7, 3.6, 0.9, shade(o.col, -0.08), { r: [0, HALF, 0] });
    });
  });
  prop('towels', [4.2, 3.3, 3.1], 'home cloth beach', { cols: ['#ffffff', '#52b6ea', '#ff9fbc', '#ffd76a'], n: 4 }, function (b, o, r) {
    each(PK.clamp(Math.round(o.n) || 4, 1, 12), function (i) {
      var c = o.cols[i % o.cols.length] || '#ffffff', x = r.range(-0.12, 0.12);
      b.box(x, i * 0.8, 0, 4 - (i % 2) * 0.1, 0.84, 3, c, { t: 'pk_plump' });
      b.box(x + 1.2, i * 0.8 + 0.02, 0, 0.3, 0.84, 3.08, shade(c, -0.2), { t: 'rbox' });
    });
  });

  prop('lavaLamp', [2.2, 6.8, 2.2], 'home light party', { col: any('#ff5fa0', '#52d8ff', '#8af05a', '#ffb02e'), lit: 1 }, function (b, o) {
    var g = o.lit ? 1 : 0.1; b.up('pk_taper', 0, 0, 0, 2.2, 1.7, 2.2, C.STEEL, { m: 'metal' });
    b.up('pk_taper', 0, 1.6, 0, 1.9, 4.2, 1.9, shade(o.col, 0.6), { m: 'glass', a: 0.4, glow: o.lit ? 0.4 : 0 });
    b.up('cyl', 0, 1.6, 0, 1.5, 0.3, 1.5, o.col, { glow: g });
    [[0.05, 3, 1, 0.8, 0.13], [-0.16, 4.2, 0.72, 0.8, 0.09], [0.2, 3.8, 0.5, 1.3, 0.07]].forEach(function (q, i) {
      b.mover('blob' + i, q[0], q[1], 0, { bob: q[3], rate: q[4] }, function () {
        b.add('sph', 0, 0, 0, q[2], q[2] * 1.25, q[2], o.col, { glow: g });
      });
    });
    b.up('pk_taper', 0, 5.7, 0, 1.4, 1.1, 1.4, C.STEEL, { m: 'metal' }); b.mark('light', 0, 4, 0, { col: o.col });
  });
  prop('neonSign', [6.6, 4.4, 0.5], 'sign light night city food wall', { text: 'OPEN', col: '#ff5fa0', col2: '#52d8ff', lit: 1 }, function (b, o) {
    var g = { glow: o.lit ? 1 : 0.1 }; b.box(0, 0, 0, 6.6, 4.4, 0.3, '#20242e', { t: 'rbox' });
    b.sign(o.text, 0, 1, 0.16, 5, 2.4, 0.1, '#20242e', o.col, { glow: o.lit ? 0.95 : 0.1 });
    [0.4, 4].forEach(function (y) { b.rod([-2.7, y, 0.3], [2.7, y, 0.3], 0.18, o.col2, g); }); [-1, 1].forEach(function (s) {
      b.rod([s * 3, 0.7, 0.3], [s * 3, 3.7, 0.3], 0.18, o.col2, g); b.rod([s * 3, 3.7, 0.3], [s * 2.7, 4, 0.3], 0.18, o.col2, g);
      b.rod([s * 3, 0.7, 0.3], [s * 2.7, 0.4, 0.3], 0.18, o.col2, g);
      [0.4, 4].forEach(function (y) { b.box(s * 1.5, y - 0.15, 0.2, 0.2, 0.3, 0.2, C.STEEL); });
    });
    b.mark('light', 0, 2.2, 1, { col: o.col });
  });
  prop('dreamcatcher', [3.8, 8.5, 0.5], 'hang home story small', { col: '#8a5a34', cols: ['#52b6ea', '#ff7fae', '#ffffff'] }, function (b, o) {
    function c(i) { return o.cols[i % o.cols.length] || '#ffffff'; }
    b.rod([0, 0, 0], [0, -0.9, 0], 0.08, '#caa56a'); b.add('pk_hoop', 0, -2.6, 0, 3.8, 2.4, 3.8, o.col, { r: [HALF, 0, 0] });
    each(8, function (i, a) { b.rod([sin(a) * 1.6, -2.6 + cos(a) * 1.6, 0], [sin(a + 2.4) * 1.6, -2.6 + cos(a + 2.4) * 1.6, 0], 0.05, '#fff6e2'); });
    b.rod([0, -1, 0], [0, -4.2, 0], 0.05, '#fff6e2'); b.add('sph', 0, -2.6, 0, 0.4, 0.4, 0.4, c(0));
    [-1, 0, 1].forEach(function (x, i) {
      var y = x ? -3.9 : -4.4; b.rod([x * 1.2, y, 0], [x * 1.2, y - 1.4, 0], 0.07, '#caa56a');
      b.add('sph', x * 1.2, y - 1.2, 0, 0.34, 0.34, 0.34, c(i)); b.add('feather', x * 1.2, y - 2.7, 0, 0.9, 2.8, 0.2, c(i + 1), { r: [0, 0, PI] });
    });
  });
  prop('thermometer', [2.5, 8.4, 0.8], 'school rescue sign giant home', { t: 0.7, col: '#e8433a' }, function (b, o) {
    var t = PK.clamp(+o.t || 0, 0, 1); b.box(0, 0, 0, 2.5, 8.4, 0.4, '#fffaf0', { t: 'rbox' });
    b.box(-0.4, 1.4, 0.2, 0.6, 6.4, 0.2, '#cfdbe6', { t: 'rbox' }); b.add('sph', -0.4, 1.2, 0.3, 1.2, 1.2, 0.7, o.col);
    b.box(-0.4, 1.4, 0.26, 0.32, 0.3 + 5.8 * t, 0.2, o.col);
    each(7, function (i) { b.box(0.44, 2 + i * 0.86, 0.18, i % 3 ? 0.4 : 0.7, 0.1, 0.1, C.INK); });
  });
  prop('lever', [2.6, 3.6, 3.8], 'theatre industry play small', { on: 0, col: '#e8433a' }, function (b, o) {
    b.box(0, 0, 0, 2.6, 0.7, 3.4, C.IRON); b.box(0, 0.6, 0, 0.6, 0.16, 2.4, C.INK);
    b.box(0, 0.6, 1.4, 1.8, 0.16, 0.4, '#5ae08a', { glow: o.on ? 1 : 0.1 }); b.box(0, 0.6, -1.4, 1.8, 0.16, 0.4, '#ff5a4a', { glow: o.on ? 0.1 : 1 });
    b.push(0, 0.5, 0, o.on ? 0.55 : -0.55, 0, 0); b.up('cyl', 0, 0, 0, 0.36, 2.8, 0.36, C.STEEL, { m: 'metal' });
    b.up('sph', 0, 2.6, 0, 1, 1, 1, o.col); b.pop();
  });
  prop('tapeMeasure', [8.5, 4, 2.1], 'giant craft work small', { col: '#ffc21f', len: 5 }, function (b, o) {
    var L = max(0.5, o.len); b.push(-L / 2, 0, 0); b.box(0, 0, 0, 3.6, 3.8, 1.9, o.col, { t: 'pk_plump' });
    b.add('cyl', 0, 2, 0, 2.5, 2.04, 2.5, '#3a4152', { r: [HALF, 0, 0] }); b.add('cyl', 0, 2, 0, 1.4, 2.12, 1.4, '#ffffff', { r: [HALF, 0, 0] });
    b.box(1.6 + L / 2, 0.3, 0, L, 0.1, 1.1, '#fff6d8', { dec: 'pk_ruler', dw: 1 }); b.box(1.6 + L, 0, 0, 0.14, 0.7, 1.2, C.STEEL, { m: 'metal' });
    b.box(0.9, 3.5, 0, 0.8, 0.5, 1, '#e8433a', { t: 'rbox' }); b.pop();
  });
  prop('eggTimer', [3.6, 4.4, 3.6], 'kitchen clock small', { col: any('#ffd23f', '#e8433a', '#8fca45') }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2.2, 0.3, 2.2, '#ffffff'); b.up('hemi', 0, 0.2, 0, 3.4, 1.7, 3.4, '#ffffff', { r: [PI, 0, 0] });
    b.up('cyl', 0, 1.84, 0, 3.5, 0.3, 3.5, C.INK);
    each(8, function (i, a) { b.box(sin(a) * 1.72, 1.4, cos(a) * 1.72, 0.12, 0.4, 0.12, C.INK, { r: [0, a, 0] }); });
    b.mover('dial', 0, 2.1, 0, { spin: -0.5 }, function () {
      b.up('hemi', 0, 0, 0, 3.4, 2.1, 3.4, o.col); b.add('tri', 0, 0.3, 1.66, 0.6, 0.6, 0.2, '#ffffff', { r: [-0.1, 0, PI] });
      b.box(0, 1.9, 0, 1.5, 0.4, 0.4, shade(o.col, -0.2), { t: 'rbox' });
    });
  });
  prop('briefcase', [5.2, 4.2, 1.4], 'travel work box small', { col: '#6a4632' }, function (b, o) {
    b.box(0, 0, 0, 5, 3.4, 1.3, o.col, { t: 'rbox' }); b.box(0, 1.9, 0, 5.06, 0.12, 1.36, shade(o.col, -0.4));
    [-1.5, 1.5].forEach(function (x) { b.box(x, 1.7, 0.66, 0.6, 0.6, 0.12, C.GOLD, { m: 'metal' }); });
    b.add('arch', 0, 3.7, 0, 1.6, 0.9, 0.4, shade(o.col, -0.4));
    [-2.3, 2.3].forEach(function (x) { [0, 2.94].forEach(function (y) { b.box(x, y, 0, 0.6, 0.5, 1.44, shade(o.col, -0.25), { t: 'rbox' }); }); });
  });
  prop('flask', [2.7, 5.9, 2.2], 'camp food travel small', { col: any('#c8433a', '#2f6fb8', '#3f8f5a') }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2.1, 4.2, 2.1, o.col, { dec: 'flannel', dw: 1 });
    [0, 3.9].forEach(function (y) { b.up('cyl', 0, y, 0, 2.2, 0.4, 2.2, C.STEEL, { m: 'metal' }); });
    b.up('cyl', 0, 4.2, 0, 1.5, 0.5, 1.5, '#f4f1e6'); b.up('pk_taper', 0, 4.6, 0, 1.9, 1.3, 1.9, C.STEEL, { m: 'metal' });
    wire(b, [[1, 1, 0], [1.5, 1.3, 0], [1.5, 3, 0], [1, 3.3, 0]], 0.26, '#f4f1e6');
  });
  prop('campStove', [3.9, 4.1, 2.7], 'camp food fire small', { col: '#2f7fd0', pan: 1, lit: 1 }, function (b, o) {
    b.push(-0.5, 0, 0); b.up('cyl', 0, 0, 0, 2.4, 1.6, 2.4, o.col); b.add('hemi', 0, 1.7, 0, 2.4, 0.5, 2.4, shade(o.col, 0.1));
    b.up('cyl', 0, 1.7, 0, 0.5, 0.8, 0.5, C.STEEL); b.up('pk_taper', 0, 2.3, 0, 1.3, 0.4, 1.3, C.IRON, { r: [PI, 0, 0] });
    b.rod([0, 2, 0], [0, 2, 1.1], 0.2, C.STEEL); b.add('cyl', 0, 2, 1.1, 0.6, 0.2, 0.6, '#e8433a', { r: [HALF, 0, 0] });
    each(3, function (i, a) { b.rod([0, 2.4, 0], [sin(a) * 1.4, 2.96, cos(a) * 1.4], 0.2, C.STEEL); });
    if (o.lit) { b.up('pk_cup', 0, 2.62, 0, 1, 0.34, 1, '#6ac8ff', { glow: 1 }); b.mark('fire', 0, 2.8, 0, { size: 0.4 }); }
    if (o.pan) {
      b.up('cyl', 0, 2.94, 0, 2.6, 1.1, 2.6, C.STEEL, { m: 'metal' }); b.up('cyl', 0, 3.98, 0, 2.3, 0.12, 2.3, '#e8a13c');
      b.rod([1.2, 3.8, 0], [2.6, 4, 0], 0.26, C.INK); b.mark('steam', 0, 4.2, 0);
    }
    b.pop();
  });
  prop('doorHanger', [3.2, 8, 0.6], 'giant sign home travel', { text: 'DO NOT DISTURB', col: any('#2a8f8a', '#c8433a', '#4a5ab0') }, function (b, o) {
    b.box(0, 0, 0, 3, 5.3, 0.3, o.col, { t: 'rbox' }); b.add('pk_hoop', 0, 6.4, 0, 3.2, 3, 3.2, o.col, { r: [HALF, 0, 0] });
    [0, PI].forEach(function (a) {
      b.push(0, 0, 0, 0, a, 0); b.sign(o.text, 0, 1.5, 0.15, 2.7, 3, 0.1, o.col, '#ffffff');
      b.add('crescent', 0, 0.9, 0.16, 0.6, 0.7, 0.1, '#ffe27a'); b.pop();
    });
  });
  prop('sack', [3.4, 4.5, 2.8], 'farm shop small box food', { text: '', col: '#c9a86a', open: 0, fill: '#8a5a3a' }, function (b, o, r) {
    var S = { t: 'pk_plump', dec: 'ea24_burlap', dw: 1 }; b.box(0, 0, 0, 3.4, o.open ? 2.9 : 3.4, 2.8, o.col, S);
    if (o.open) {
      b.add('pk_dough', 0, 2.9, 0, 3.3, 0.9, 2.8, shade(o.col, 0.15)); b.add('sph', 0, 2.9, 0, 2.6, 1.2, 2.1, o.fill);
      each(6, function (i, a) {
        b.add('sph', sin(a) * 0.7, 3.26 + r() * 0.16, cos(a) * 0.6, 0.76, 0.66, 0.76, i % 2 ? o.fill : shade(o.fill, 0.14));
      });
    }
    else {
      b.up('cyl', 0, 3.2, 0, 1.3, 0.6, 1.2, '#8a5a34');
      b.up('pk_taper', 0, 3.6, 0, 1.9, 0.9, 1.6, o.col, { r: [PI, 0, 0], dec: 'ea24_burlap', dw: 1 });
    }
    if (o.text) b.sign(o.text, 0, 0.9, 1.36, 2.4, 1.3, 0.16, '#fff6e2', '#5a3a22'); b.mark('top', 0, o.open ? 3.6 : 4.5, 0);
  });
  /* press the button. Go on */
  prop('singingFish', [7.2, 4.2, 1.9], 'home friendly sea', { col: '#5a9a6a', text: 'PRESS ME' }, function (b, o) {
    b.push(0, 0, -0.6); b.box(0, 0, 0, 7.2, 4.2, 0.6, '#8a5a34', { t: 'pk_plump' }); b.box(0, 0.24, 0.1, 6.5, 3.7, 0.6, '#a8703e', { t: 'pk_plump' });
    b.sign(o.text, -0.6, 0.4, 0.42, 2.4, 0.7, 0.1, C.GOLD, '#5a3a22'); b.add('cyl', 1.6, 0.76, 0.44, 0.7, 0.3, 0.7, '#e8433a', { r: [HALF, 0, 0] });
    b.add('pk_fish', -0.5, 2.6, 0.8, 5.4, 2.3, 0.9, o.col);
    b.mover('head', 1, 2.6, 0.7, { swing: 0.5, rate: 1.2, axis: 'y' }, function () {
      b.add('sph', 0.7, 0, 0.1, 2.6, 1.7, 1.2, shade(o.col, 0.1)); b.add('sph', 1.1, 0.4, 0.64, 0.5, 0.5, 0.3, '#ffffff');
      b.add('sph', 1.16, 0.42, 0.8, 0.26, 0.28, 0.14, C.INK); b.add('pk_pill', 1.9, -0.24, 0.1, 0.4, 1, 0.6, '#ff8a8a', { r: [0, 0, HALF] });
    });
    b.add('sph', -0.5, 2.1, 0.9, 3.2, 0.9, 0.9, '#f4e6c0'); b.add('tri', -0.4, 3.7, 0.7, 1.5, 0.9, 0.3, shade(o.col, -0.2)); b.pop();
  });
  prop('airHockey', [9.5, 4, 5.4], 'party play sport', { col: '#2f6fd4' }, function (b, o) {
    [-3.4, 3.4].forEach(function (x) { b.box(x, 0, 0, 1.2, 2.2, 3.8, C.INK); }); b.box(0, 2, 0, 9.4, 1.2, 5.4, o.col, { t: 'rbox' });
    b.box(0, 2.3, 0, 8.4, 0.96, 4.4, '#f4f8ff'); b.box(0, 2.4, 0, 0.16, 0.9, 4.42, '#e8433a'); b.up('cyl', 0, 2.4, 0, 1.9, 0.88, 1.9, '#ff9a8a');
    [-1, 1].forEach(function (s) {
      b.box(s * 4.5, 2.5, 0, 0.5, 0.5, 1.7, C.INK); b.up('cyl', s * 2.7, 3.24, s * 0.7, 1.1, 0.24, 1.1, s > 0 ? '#e8433a' : '#ffd23f');
      b.up('cyl', s * 2.7, 3.4, s * 0.7, 0.5, 0.6, 0.5, s > 0 ? '#e8433a' : '#ffd23f');
    });
    b.up('cyl', 0.9, 3.24, -0.8, 0.7, 0.14, 0.7, '#2a303c');
  });
  prop('googlyEyes', [5, 2.4, 0.6], 'toy craft friendly small giant', { look: 0 }, function (b, o) { [-1, 1].forEach(function (s, i) {
    b.add('cyl', s * 1.25, 1.24, 0, 2.48, 0.5, 2.48, '#ffffff', { r: [HALF, 0, 0] });
    b.add('cyl', s * 1.25 + (i ? 0.24 : -0.3), 0.86 + i * 0.2, 0.06, 1.3, 0.5, 1.3, C.INK, { r: [HALF, 0, 0] });
  }); });

  // ---- from the bottom drawer, at the size a thimble would see them
  prop('nut', [3, 1.2, 2.6], 'giant metal work small', { col: '#b8c0cc' }, function (b, o) {
    b.up('hexprism', 0, 0, 0, 3, 1.1, 2.6, o.col, { m: 'metal' }); b.up('cyl', 0, 0.06, 0, 1.5, 1.1, 1.5, '#3a3f4a');
    b.up('pk_band', 0, 0.02, 0, 1.7, 1.18, 1.7, shade(o.col, 0.2), { m: 'metal' });
  });
  /* standing on its head; kind: bolt or screw */
  prop('screw', [2.7, 5.4, 2.5], 'giant metal work small', { col: '#b8c0cc', kind: any('bolt', 'screw'), lie: 0 }, function (b, o) {
    longways(b, o, 5.2, 1.35, function () {
      var M = { m: 'metal' }; if (o.kind === 'bolt') b.up('hexprism', 0, 0, 0, 2.7, 1, 2.34, o.col, M);
      else { b.up('hemi', 0, 0, 0, 2.5, 0.9, 2.5, o.col, { r: [PI, 0, 0], m: 'metal' }); b.up('cyl', 0, 0.8, 0, 2.5, 0.2, 2.5, o.col, M); }
      b.up('cyl', 0, 0.8, 0, 1.2, 3.6, 1.2, shade(o.col, -0.12), M);
      each(5, function (i) { b.up('cyl', 0, 1.7 + i * 0.56, 0, 1.44, 0.24, 1.44, shade(o.col, 0.1), M); });
      if (o.kind === 'bolt') b.up('cyl', 0, 4.3, 0, 1, 0.3, 1, o.col, M); else b.up('cone', 0, 4.3, 0, 1.2, 1.1, 1.2, shade(o.col, -0.12), M);
    });
  });
  prop('spanner', [10.9, 0.7, 2.7], 'giant metal work flat', { col: '#b8c0cc' }, function (b, o) {
    var M = { m: 'metal' }; b.box(0, 0.1, 0, 7, 0.5, 1.2, o.col, { t: 'rbox', m: 'metal' }); b.add('pk_dough', -4, 0.36, 0, 2.5, 0.72, 2.5, o.col, M);
    b.push(3.5, 0.36, 0, -HALF, 0, -HALF); b.add('horseshoe', 0, 0.8, 0, 2.7, 2.7, 0.66, o.col, { r: [0, 0, PI], m: 'metal' }); b.pop();
    b.box(0, 0.16, 0, 4.6, 0.52, 0.5, shade(o.col, -0.2));
  });
  prop('hammer', [4.8, 8.5, 1.8], 'giant metal work wood', { lie: 0 }, function (b, o) {
    if (o.lie) b.push(-4.3, 0.9, 0, HALF, 0, -HALF); else b.push(0, -0.1, 0);                    // on its side, or on its head
      b.box(0, 0.2, 0, 1.5, 1.6, 1.4, C.IRON, { t: 'rbox', m: 'metal' });
      b.add('cyl', -1.4, 1, 0, 1.2, 1.4, 1.2, C.IRON, { r: [0, 0, HALF], m: 'metal' });
      b.add('cyl', -2, 1, 0, 1.8, 0.7, 1.8, C.STEEL, { r: [0, 0, HALF], m: 'metal' });
      b.add('wedge', 1.5, 1, 0, 1, 1.4, 1.8, C.IRON, { r: [0, HALF, 0], m: 'metal' });
      b.up('cyl', 0, 1.6, 0, 0.7, 6.4, 0.8, C.PALEWOOD); b.up('cyl', 0, 5.4, 0, 0.96, 3, 1.04, '#e8433a');
      b.up('sph', 0, 7.9, 0, 1, 0.7, 1.06, '#e8433a'); b.pop();
  });
  prop('lightBulb', [3.2, 5.2, 3.2], 'giant light home small', { lit: 1, col: '#ffe9a6' }, function (b, o) {
    b.up('sph', 0, 0, 0, 0.7, 0.5, 0.7, C.INK);
    each(3, function (i) { b.up('cyl', 0, 0.24 + i * 0.42, 0, 1.5 - (i % 2) * 0.16, 0.42, 1.5 - (i % 2) * 0.16, '#b8c0cc', { m: 'metal' }); });
    b.up('pk_taper', 0, 1.4, 0, 2.3, 1.1, 2.3, o.lit ? o.col : '#dff2fa', { r: [PI, 0, 0], glow: o.lit ? 0.9 : 0 });
    b.add('sph', 0, 3.6, 0, 3.2, 3.2, 3.2, o.lit ? o.col : '#dff2fa', { glow: o.lit ? 0.9 : 0 });
    wire(b, [[-0.4, 3, 1.4], [-0.3, 3.9, 1.5], [0, 3.6, 1.6], [0.3, 3.9, 1.5], [0.4, 3, 1.4]], 0.12, o.lit ? '#ffffff' : '#8a6a3a',
        { glow: o.lit ? 1 : 0 });
    b.mark('light', 0, 3.6, 0, { col: o.col });
  });
  prop('flashlight', [2.5, 2.4, 8.1], 'giant light camp home small', { col: any('#e8433a', '#ffc21f', '#2f8fd0'), lit: 1 }, function (b, o) {
    var L = { r: [HALF, 0, 0] }; b.push(0, 1.24, 0); b.add('cyl', 0, 0, -1, 1.7, 5.6, 1.7, o.col, L);
    b.add('cyl', 0, 0, -3.9, 1.8, 0.5, 1.8, C.INK, L);
    each(3, function (i) { b.add('cyl', 0, 0, -3 + i * 0.6, 1.82, 0.24, 1.82, shade(o.col, -0.25), L); });
    b.add('pk_taper', 0, 0, 2.6, 2.4, 2, 2.4, o.col, { r: [-HALF, 0, 0] });
    b.add('cyl', 0, 0, 3.7, 2.48, 0.4, 2.48, C.INK, L);
    b.add('cyl', 0, 0, 3.8, 2.1, 0.3, 2.1, o.lit ? '#fff6d0' : '#cfe0ea', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0 });
    b.box(0, 0.8, 0.4, 0.7, 0.24, 1.1, '#ffffff', { t: 'rbox' });
    b.pop(); b.mark('light', 0, 1.24, 4.2, { col: '#fff6d0' });
  });
  prop('plaster', [8.3, 0.4, 2.5], 'giant home rescue flat small', { col: '#e8b48a' }, function (b, o) {
    b.box(0, 0, 0, 5.8, 0.24, 2.5, o.col); [-2.9, 2.9].forEach(function (x) { b.up('cyl', x, 0, 0, 2.48, 0.22, 2.48, o.col); });
    b.box(0, 0.12, 0, 2.6, 0.3, 2.1, shade(o.col, 0.45), { t: 'rbox' });
    each(8, function (i) {
      b.up('cyl', (i < 4 ? -1 : 1) * (2 + (i % 2) * 0.8), 0.16, (i % 4 < 2 ? -0.5 : 0.5), 0.26, 0.14, 0.26, shade(o.col, -0.3));
    });
  });
  prop('bottleCap', [3, 0.9, 3], 'giant metal small', { col: any('#e8433a', '#2f8fd0', '#42a04b', '#ffb02e') }, function (b, o) {
    b.up('pk_flute', 0, 0, 0, 3, 0.6, 3, o.col, { m: 'metal' }); b.up('cyl', 0, 0.5, 0, 2.5, 0.24, 2.5, o.col);
    b.up('cyl', 0, 0.6, 0, 2, 0.2, 2, '#ffffff'); b.add('star', 0, 0.84, 0, 1.4, 1.34, 0.12, o.col, { r: [-HALF, 0, 0] });
  });
  prop('cork', [2, 2.9, 1.9], 'giant party small', { col: '#d9b07a' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.5, 1.9, 1.5, o.col); b.up('sph', 0, 1.4, 0, 2, 1.5, 2, shade(o.col, 0.08));
    b.up('cyl', 0, 1.1, 0, 1.6, 0.2, 1.6, shade(o.col, -0.2));
  });
  prop('hairgrip', [1.5, 7.1, 0.4], 'giant metal small home', { col: '#2a2c36', lie: 0 }, function (b, o) {
    if (o.lie) b.push(0, 0.2, 3.6, -HALF, 0, 0); else b.push(0, 0, 0);
    wire(b, [[-0.4, 0.2, 0], [-0.4, 6.4, 0], [-0.2, 6.9, 0], [0.2, 6.9, 0], [0.4, 6.4, 0], [0.24, 5.4, 0], [0.5, 4.7, 0], [0.24, 4, 0], [0.5, 3.3, 0],
        [0.24, 2.6, 0], [0.5, 1.6, 0], [0.7, 0.9, 0]], 0.26, o.col);
    [[-0.4, 0.16], [0.7, 0.86]].forEach(function (q) { b.add('sph', q[0], q[1], 0, 0.4, 0.36, 0.4, '#ffb0c8'); }); b.pop();
  });
  prop('badge', [4, 3.9, 1], 'giant party sign small', { text: 'I AM 7', col: any('#ff5f8f', '#2f8fd0', '#ffb02e', '#8a5bd0') }, function (b, o) {
    b.push(0, 2, 0); b.add('cyl', 0, 0, 0, 4, 0.4, 4, o.col, { r: [HALF, 0, 0] });
    b.add('pk_dome', 0, 0, 0.3, 3.9, 0.4, 3.9, o.col, { r: [HALF, 0, 0] }); b.sign(o.text, 0, -0.9, 0.42, 2.6, 1.8, 0.24, o.col, '#ffffff');
    b.rod([-1.3, -0.2, -0.36], [1.3, -0.2, -0.36], 0.14, C.STEEL, { m: 'metal' });
    [-1.2, 1.2].forEach(function (x) { b.box(x, -0.36, -0.28, 0.3, 0.32, 0.24, C.GOLD); }); b.pop();
  });
  prop('feather', [2, 7.2, 0.3], 'giant plant small sky', { col: any('#52b6ea', '#ffffff', '#ff8fb8', '#8fca45'), lie: 0 }, function (b, o) {
    if (o.lie) b.push(0, 0.16, 3.6, -HALF, 0, 0); else b.push(0, 0, 0); b.up('feather', 0, 1.2, 0, 2, 6, 0.24, o.col);
    b.up('cyl', 0, 0, 0, 0.16, 6.4, 0.3, '#fff6e2'); b.pop();
  });
  prop('acorn', [2.4, 3.4, 2.4], 'giant plant autumn small food', {}, function (b) {
    b.up('pk_egg', 0, 0, 0, 2, 2.5, 2, '#c98a3f', { r: [PI, 0, 0] });
    b.up('hemi', 0, 1.5, 0, 2.4, 1.2, 2.4, '#7a5230', { dec: 'ea24_burlap', dw: 1 }); b.up('cyl', 0, 1.36, 0, 2.3, 0.3, 2.3, '#6a4628');
    b.rod([0, 2.6, 0], [0.24, 3.4, 0], 0.26, '#6a4628');
  });
  prop('conker', [3.4, 2.2, 3.4], 'giant plant autumn small', { shell: 1 }, function (b, o) {
    var y = o.shell ? 0.1 : 0; b.up('sph', 0, y, 0.1, 2.2, 2, 2.2, '#7a2f1a', { m: 'metal' });
    b.add('sph', 0.2, y + 1.8, 0.5, 1, 0.5, 0.9, '#e8cfa0');
    if (o.shell) {
      b.up('hemi', 0, 0, 0, 3, 1.3, 3, '#8fae4a', { r: [PI, 0, 0] }); b.add('pk_band', 0, 1.26, 0, 3.06, 0.24, 3.06, '#fff3d8');
      each(8, function (i, a) {
        b.push(0, 0.9, 0, 0, a, 0); b.add('cone', 0, (i % 2) * 0.24 - 0.3, 1.46, 0.3, 0.5, 0.3, '#8fae4a', { r: [HALF, 0, 0] }); b.pop();
      });
    }
  });
  prop('ladybird', [2.9, 2.1, 3.9], 'giant friendly garden small', { col: '#e8433a' }, function (b, o) {
    [-1, 1].forEach(function (s) { [-0.8, 0, 0.8].forEach(function (z) { b.rod([s * 0.9, 0.5, z], [s * 1.4, 0, z * 1.3], 0.2, C.INK); }); });
    b.up('hemi', 0, 0.3, -0.2, 2.8, 1.7, 3.2, o.col); b.up('hemi', 0, 0.36, -0.2, 0.14, 1.7, 3.24, C.INK);
    b.add('sph', 0, 0.8, 1.5, 1.5, 1.2, 1.1, C.INK);
    [[-0.8, 1.5, 0.3], [0.8, 1.5, 0.3], [-0.9, 1.3, -0.9], [0.9, 1.3, -0.9], [-0.42, 1.84, -0.4], [0.42, 1.84, -0.4]].forEach(function (q) {
      b.add('sph', q[0], q[1], q[2], 0.6, 0.4, 0.6, C.INK);
    });
    [-1, 1].forEach(function (s) {
      b.add('sph', s * 0.36, 1.1, 1.92, 0.44, 0.5, 0.3, '#ffffff'); b.add('sph', s * 0.34, 1.1, 2.06, 0.2, 0.26, 0.14, C.INK);
      b.rod([s * 0.3, 1.3, 1.6], [s * 0.6, 2, 1.9], 0.1, C.INK);
    });
  });
  prop('peanut', [1.8, 1.6, 3.6], 'giant food small', {}, function (b) {
    b.add('sph', 0, 0.8, -0.9, 1.8, 1.6, 1.9, '#d9ae6a', { dec: 'netting', dw: 1 });
    b.add('sph', 0, 0.76, 0.9, 1.7, 1.5, 1.8, '#e0b878', { dec: 'netting', dw: 1 });
    b.add('cyl', 0, 0.74, 0, 1.2, 1.2, 1.2, '#d0a460', { r: [HALF, 0, 0] });
  });
  prop('popcornPiece', [2.5, 2.1, 2.4], 'giant food film small', {}, function (b, o, r) {
    b.up('sph', 0, 0.2, 0, 1.6, 1.5, 1.6, '#fff3cf');
    each(5, function (i, a) {
      b.add('sph', sin(a) * 0.72, 0.62 + (i % 2) * 0.7 + r() * 0.2, cos(a) * 0.72, 1.1, 1.06, 1.1, i % 2 ? '#fffaf0' : '#ffeec0');
    });
    b.up('sph', 0.1, 1.2, 0.1, 1, 0.9, 1, '#ffffff'); b.add('cone', 0, 0.24, 0, 0.8, 0.5, 0.8, '#d98a2a', { r: [PI, 0, 0] });
  });
  prop('bananaSkin', [4.3, 1.7, 4.3], 'food small comic', {}, function (b) {
    each(4, function (i, a) {
      b.push(0, 1.1, 0, 0, a + 0.3, 0); b.rod([0, 0.1, 0.1], [0, 0, 0.9], 0.9, '#ffd23f', { t: 'rbox', d: 0.24 });
      b.rod([0, 0.06, 0.8], [0, -1, 2.1], 0.8, i % 2 ? '#ffd23f' : '#f7c52e', { t: 'rbox', d: 0.2 }); b.pop();
    });
    b.up('cyl', 0, 1, 0, 0.6, 0.6, 0.6, '#d9a82a'); b.up('cyl', 0, 1.5, 0, 0.36, 0.2, 0.36, '#6a4a28');
  });

  // ---- and something to eat
  prop('lemon', [1.9, 2.1, 2.9], 'food fruit small', { half: 0, col: '#ffd93f' }, function (b, o) {
    if (o.half) {
      b.up('hemi', 0, 0, 0, 2.4, 1.3, 2.4, o.col, { r: [PI, 0, 0] }); b.up('cyl', 0, 1.2, 0, 2.36, 0.12, 2.36, '#fff8d8');
      b.up('cyl', 0, 1.24, 0, 2, 0.12, 2, '#ffe96a');
      [0, 1, 2, 3].forEach(function (i) { b.box(0, 1.3, 0, 1.96, 0.1, 0.1, '#fff8d8', { r: [0, i * PI / 4, 0] }); }); return;
    }
    b.up('sph', 0, 0, 0, 1.9, 1.9, 2.3, o.col);
    [-1, 1].forEach(function (s) { b.add('cone', 0, 0.95, s * 1.14, 0.7, 0.5, 0.7, o.col, { r: [s * HALF, 0, 0] }); });
    b.add('pk_leaf', 0.3, 1.7, -1, 0.7, 1.3, 0.2, '#42a04b', { r: [-1, 0.5, 0] });
  });
  prop('onion', [2.4, 2.8, 2.3], 'food vegetable small', { half: 0, col: any('#d99a4a', '#a83a6a') }, function (b, o) {
    if (o.half) {
      b.up('hemi', 0, 0, 0, 2.4, 1.2, 2.4, o.col, { r: [PI, 0, 0] });
      [2.3, 1.8, 1.3, 0.8].forEach(function (d, i) { b.up('cyl', 0, 1.06 + i * 0.05, 0, d, 0.16, d, i % 2 ? shade(o.col, 0.7) : '#fff8ee'); });
      return;
    }
    b.up('sph', 0, 0, 0, 2.4, 2, 2.4, o.col); b.up('cone', 0, 1.6, 0, 1.4, 1.1, 1.4, shade(o.col, 0.15));
    b.up('cyl', 0, 2.3, 0, 0.3, 0.5, 0.3, shade(o.col, 0.3));
    each(3, function (i, a) { b.add('pk_band', 0, 1, 0, 2.44, 0.1, 2.06, shade(o.col, -0.15), { r: [HALF, a / 2, 0] }); });
  });
  prop('tomato', [2.2, 2.2, 2.1], 'food vegetable small', { col: '#e8382e' }, function (b, o) {
    b.up('sph', 0, 0, 0, 2.2, 1.8, 2.2, o.col);
    each(5, function (i, a) { b.push(0, 1.74, 0, 1.36, a, 0); b.up('pk_leaf', 0, 0, 0, 0.36, 0.9, 0.12, '#3f9a4a'); b.pop(); });
    b.rod([0, 1.7, 0], [0.1, 2.2, 0], 0.18, '#3f9a4a');
  });
  prop('peaPod', [5.4, 1, 1.4], 'food vegetable small giant', {}, function (b) {
    b.push(0, 0.5, 0, HALF, 0, 0); b.add('pk_leaf', 0, 0, 0.1, 1.4, 5, 0.7, '#4a9a3f', { r: [0, 0, HALF] }); b.pop();
    each(5, function (i) { var k = [0.7, 0.9, 1, 0.9, 0.7][i]; b.add('sph', -1.5 + i * 0.75, 0.62, 0, k * 0.86, k * 0.86, k * 0.86, '#8fd84a'); });
    b.rod([-2.4, 0.5, 0], [-2.9, 0.7, 0], 0.2, '#4a9a3f');
  });
  prop('sprout', [1.9, 2, 1.9], 'food vegetable winter small', {}, function (b) {
    b.up('sph', 0, 0.1, 0, 1.9, 1.9, 1.9, '#8fca5a');
    each(4, function (i, a) {
      b.add('hemi', sin(a) * 0.24, 1.06, cos(a) * 0.24, 1.9, 0.9, 1.9, i % 2 ? '#6fb044' : '#7dbd4e', { r: [HALF - 0.3, a, 0] });
    });
    b.up('cyl', 0, 0, 0, 0.7, 0.3, 0.7, '#dfe8b0');
  });
  prop('prawn', [1.5, 2.8, 3.5], 'food sea small', { col: '#ff9a7a' }, function (b, o) {
    var p = [[2.2, 1.2], [2.3, 0.5], [2, -0.2], [1.4, -0.7], [0.8, -0.7], [0.4, -0.2]]; b.push(0, -0.1, 0);
    p.forEach(function (q, i) { b.add('sph', 0, q[0], q[1], 1.2 - i * 0.11, 1.1 - i * 0.1, 1.1 - i * 0.1, i % 2 ? shade(o.col, 0.2) : o.col); });
    b.add('fan', 0, 0.36, 0.5, 1.1, 0.9, 0.2, shade(o.col, -0.12), { r: [HALF, 0, 0] });
    [-1, 1].forEach(function (s) {
      b.add('sph', s * 0.36, 2.5, 1.5, 0.26, 0.26, 0.26, C.INK); b.rod([s * 0.2, 2.3, 1.7], [s * 0.7, 2.9, 2.4], 0.07, shade(o.col, -0.2));
      [0.9, 0.4].forEach(function (z) { b.rod([s * 0.2, 1.9, z], [s * 0.4, 1.2, z + 0.3], 0.12, shade(o.col, 0.3)); });
    });
    b.pop();
  });
  prop('lobster', [5.4, 2.1, 8.6], 'food sea friendly', { col: '#e8432e' }, function (b, o) {
    var c = o.col, D = shade(c, -0.15); b.add('sph', 0, 0.9, 0.6, 2.2, 1.6, 3, c);
    each(4, function (i) { b.add('sph', 0, 0.8 - i * 0.08, -0.9 - i * 0.66, 1.9 - i * 0.24, 1.3 - i * 0.16, 1, i % 2 ? D : c); });
    b.add('fan', 0, 0.44, -3.5, 2, 1.3, 0.3, c, { r: [-HALF, 0, 0] });
    [-1, 1].forEach(function (s) {
      b.rod([s * 0.8, 0.8, 1.6], [s * 1.9, 0.9, 2], 0.44, D); b.add('sph', s * 2, 0.9, 2.9, 1.4, 0.9, 1.9, c);
      b.add('pk_leaf', s * 1.56, 0.96, 3.7, 0.7, 1.6, 0.6, D, { r: [HALF, s * 0.25, 0] });
      b.add('pk_leaf', s * 2.3, 0.96, 3.7, 0.6, 1.3, 0.6, c, { r: [HALF, s * -0.1, 0] });
      each(3, function (i) { b.rod([s * 0.8, 0.7, 0.9 - i * 0.6], [s * 2, 0, 0.8 - i * 0.9], 0.2, D); });
      b.rod([s * 0.3, 1.1, 1.6], [s * 0.4, 1.8, 2], 0.16, c); b.add('sph', s * 0.4, 1.86, 2, 0.4, 0.4, 0.4, C.INK);
      b.rod([s * 0.3, 1.1, 2], [s * 1, 1.9, 3.8], 0.08, D);
    });
  });
  prop('scone', [2.7, 2.6, 2.7], 'food party small', {}, function (b) {
    b.up('cyl', 0, 0, 0, 2.6, 1, 2.6, '#dba968'); b.up('cyl', 0, 0.96, 0, 2.7, 0.24, 2.7, '#d8323f');
    b.add('sph', 0, 1.3, 0, 2.6, 0.7, 2.6, '#fffaf0'); b.up('cyl', 0, 1.5, 0, 2.5, 0.7, 2.5, '#dba968');
    b.up('hemi', 0, 2.1, 0, 2.5, 0.5, 2.5, '#c98a48');
  });
  prop('sugarCubes', [3.3, 2.8, 2.2], 'food kitchen small', {}, function (b, o, r) {
    [[-0.8, 0, 0.2, 0.2], [0.9, 0, -0.1, -0.3], [0, 1.4, 0, 0.5]].forEach(function (q, i) {
      b.box(q[0], q[1], q[2], 1.4, 1.4, 1.4, i % 2 ? '#f4f8ff' : '#ffffff', { t: 'pk_soft', r: [0, q[3], 0] });
    });
    each(4, function (i) { b.add('box', r.range(-1.5, 1.5), 0.08, r.range(0.9, 1.2), 0.16, 0.16, 0.16, '#ffffff', { r: [0, i, 0] }); });
  });
  prop('trifle', [3.7, 4.3, 3.6], 'food party sweet', {}, function (b, o) {
    b.up('cyl', 0, 0, 0, 2, 0.3, 2, '#dff2fa'); b.up('cyl', 0, 0.2, 0, 0.7, 0.6, 0.7, '#dff2fa');
    [['#e8c078', 0.7, 0.6], ['#e8324a', 1.26, 0.6], ['#ffd76a', 1.82, 0.6], ['#fffaf0', 2.38, 0.36]].forEach(function (q, i) {
      b.up('cyl', 0, q[1], 0, 3.38 + (i % 2) * 0.08, q[2], 3.38 + (i % 2) * 0.08, q[0]);
    });
    b.up('cyl', 0, 0.6, 0, 3.7, 2.3, 3.7, '#dff2fa', { m: 'glass', a: 0.32 });
    b.up('pk_swirl', 0, 2.6, 0, 1.7, 1.1, 1.7, '#fffaf0'); b.up('sph', 0, 3.5, 0, 0.8, 0.8, 0.8, '#d8202f');
    each(5, function (i, a) { b.up('pk_dome', sin(a) * 1.24, 2.7, cos(a) * 1.24, 0.8, 0.44, 0.8, '#fffaf0'); });
  });
  /* it has been a warm evening */
  prop('iceSwan', [4.8, 5.7, 5.7], 'party winter food landmark small', { col: '#cfeffc' }, function (b, o) {
    var g = { m: 'glass', a: 0.82, glow: 0.12 }, c = o.col; b.box(0, 0, 0, 4.2, 0.9, 5, c, { t: 'rbox', m: 'glass', a: 0.82, glow: 0.12 });
    b.add('sph', 0, 1.9, -0.2, 2.6, 2.2, 3.8, c, g);
    b.add('cone', 0, 2.6, -2.2, 1.2, 1.6, 1, c, { r: [-0.8, 0, 0], m: 'glass', a: 0.82, glow: 0.12 });
    b.rod([0, 2.2, 1.3], [0, 3.7, 2], 0.8, c, g); b.rod([0, 3.6, 2], [0, 5.1, 1.5], 0.66, c, g); b.add('sph', 0, 5.2, 1.7, 0.9, 0.9, 1.2, c, g);
    b.add('cone', 0, 5.1, 2.5, 0.4, 0.8, 0.4, c, { r: [HALF, 0, 0], m: 'glass', a: 0.82, glow: 0.12 });
    [-1, 1].forEach(function (s) {
      b.push(s * 1.1, 2.6, -0.4, 0.5, 0, s * -0.3);
      b.up('pk_leaf', 0, -0.8, 0, 2.2, 3, 0.6, shade(c, 0.3), { r: [-0.9, 0, 0], m: 'glass', a: 0.82, glow: 0.12 }); b.pop();
    });
    b.mark('water', 0, 0.4, 2.6);
  });
  prop('chocolateFountain', [5, 7.8, 5], 'food party sweet water', { col: '#6a3a22' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 4.4, 0.9, 4.4, C.STEEL, { m: 'metal' }); b.up('pk_cup', 0, 0.8, 0, 5, 0.9, 5, C.STEEL, { m: 'metal' });
    b.up('cyl', 0, 1.2, 0, 4.4, 0.3, 4.4, o.col); b.up('cyl', 0, 1, 0, 0.7, 6.4, 0.7, C.STEEL, { m: 'metal' });
    [[3.1, 3, 1.76], [2.2, 5, 1.8], [1.3, 6.6, 1.5]].forEach(function (q, i) {
      b.up('cyl', 0, q[1] - q[2] + 0.1, 0, q[0] * 0.93, q[2], q[0] * 0.93, shade(o.col, i % 2 ? 0.08 : 0.02), { t: 'pk_flute' });
      b.add('hemi', 0, q[1] + 0.2, 0, q[0], 0.6, q[0], o.col);
    });
    b.up('sph', 0, 7, 0, 0.9, 0.8, 0.9, o.col);
    each(4, function (i, a) { b.add('pk_gourd', sin(a + 0.4) * 1.9, 1.7, cos(a + 0.4) * 1.9, 0.7, 0.8, 0.7, i % 2 ? '#e8324a' : '#fffaf0'); });
    b.mark('water', 0, 3, 1.6, { col: o.col });
  });
  prop('picnicBasket', [4.8, 4.6, 3.4], 'food camp summer small box', { col: '#c98f4a' }, function (b, o) {
    b.box(0, 0, 0, 4.6, 2.3, 3.2, o.col, { t: 'rbox', dec: 'wicker', dw: 1 }); b.box(0, 2.1, 0, 4.8, 0.3, 3.4, shade(o.col, -0.2));
    b.box(0, 1.9, 0, 4.2, 0.6, 2.8, '#e8433a', { dec: 'jl_gingham', dw: 1 }); b.push(-0.1, 2.4, 0, 0, 0, 0.5);
    b.box(-1.1, 0, 0, 2.2, 0.24, 3.28, shade(o.col, 0.1), { dec: 'wicker', dw: 1 }); b.pop();
    b.add('arch', 0, 3.3, 0, 4.4, 2.6, 0.5, shade(o.col, -0.2)); b.add('pk_pill', 1.2, 2.9, 0.4, 0.8, 2.6, 0.8, '#d99a4e', { r: [0.5, 0, -0.4] });
    b.up('cyl', 0.8, 2.3, -0.8, 0.7, 1.4, 0.7, '#3f7a5a'); b.up('cyl', 0.8, 3.6, -0.8, 0.3, 0.7, 0.3, '#3f7a5a');
    b.add('sph', 1.8, 2.7, -0.5, 0.9, 0.9, 0.9, '#e8433a');
  });
  prop('pizzaBox', [5.4, 5.4, 7.1], 'food box party', { open: 1, text: 'PIZZA', col: '#e0b888' }, function (b, o) {
    b.push(0, 0, o.open ? 0.9 : 0); b.box(0, 0, 0, 5.4, 0.7, 5.4, o.col);
    if (!o.open) {
      b.box(0, 0.6, 0, 5.5, 0.2, 5.5, shade(o.col, 0.15)); b.push(0, 0.8, 0, -HALF, 0, 0);
      b.sign(o.text, 0, -0.9, 0, 4.4, 1.8, 0.1, shade(o.col, 0.15), '#d8322a'); b.pop(); b.pop(); return;
    }
    b.box(0, 0.6, 0, 5, 0.14, 5, '#fff3e0'); b.put('pizza', 0, 0.7, 0, { k: 1 }); b.push(0, 0.6, -2.7, -0.3, 0, 0);
    b.box(0, 0, -0.1, 5.4, 5, 0.2, o.col); b.sign(o.text, 0, 1.6, 0.02, 4.2, 1.7, 0.1, shade(o.col, 0.12), '#d8322a'); b.pop(); b.pop();
  });
  prop('butterDish', [4.4, 2.1, 3], 'food kitchen small', { col: any('#52a8c8', '#ff9fbc', '#ffd76a'), open: 1 }, function (b, o) {
    b.box(0, 0, 0, 4.4, 0.4, 3, o.col, { t: 'rbox' });
    if (!o.open) { b.box(0, 0.34, 0, 3.7, 1.7, 2.3, o.col, { t: 'pk_plump' }); b.up('sph', 0, 1.9, 0, 0.6, 0.6, 0.6, shade(o.col, -0.2)); return; }
    b.box(-0.3, 0.36, 0, 2.6, 1.2, 1.5, '#ffe680'); b.box(1.24, 0.36, 0.1, 0.3, 1.2, 1.5, '#fff0a0', { r: [0, 0.2, -0.5] });
    b.push(0.4, 0.4, 0.2, 0, 0.5, 0.24); b.box(0.4, 1.1, 0, 3.4, 0.12, 0.4, C.STEEL, { m: 'metal' }); b.pop();
  });
  prop('jarCandle', [2, 2.6, 2.1], 'light home small night', { lit: 1, col: '#fff3d0' }, function (b, o) {
    b.up('cyl', 0, 0.08, 0, 1.6, 1, 1.6, o.col); b.up('cyl', 0, 0.9, 0, 0.1, 0.5, 0.1, C.INK);
    if (o.lit) { b.add('teardrop', 0, 1.6, 0, 0.5, 0.8, 0.5, '#ffb02e', { glow: 1 }); b.mark('fire', 0, 1.6, 0, { size: 0.3 }); }
    b.up('cyl', 0, 0, 0, 1.9, 2.4, 1.9, '#dff2fa', { m: 'glass', a: 0.32 }); b.up('pk_band', 0, 2.3, 0, 2, 0.3, 2, '#dff2fa', { m: 'glass', a: 0.6 });
    b.add('pk_band', 0, 2, 0, 2.04, 0.14, 2.04, '#caa56a'); b.add('bowtie', 0, 2, 1.04, 0.8, 0.4, 0.14, '#caa56a');
    b.mark('light', 0, 1.6, 0, { col: '#ffd27a' });
  });
  prop('teabag', [3, 6.3, 1], 'giant food kitchen small', { text: 'TEA', col: '#e8433a' }, function (b, o) {
    b.box(0, 0, 0, 3, 2.7, 1, '#d8c098', { t: 'pk_plump' }); b.box(0, 0.2, 0, 2.3, 1.4, 1.04, '#a87a4a', { t: 'pk_plump' });
    b.up('pk_gable', 0, 2.5, 0, 2.4, 0.8, 0.7, '#d8c098'); wire(b, [[0, 3.2, 0], [0.3, 4.2, 0.1], [0.1, 5, 0]], 0.08, '#ffffff');
    b.box(0.1, 4.9, 0, 1.6, 1.4, 0.16, '#ffffff'); b.sign(o.text, 0.1, 5.06, 0.06, 1.36, 1.1, 0.12, o.col, '#ffffff');
  });
  prop('steamer', [4.4, 3.8, 4.3], 'food kitchen wood', { open: 1 }, function (b, o) {
    var W = '#d9b06a';
    [0, 1.3].forEach(function (y, i) {
      b.up('cyl', 0, y, 0, 4.2, 1.3, 4.2, i ? W : shade(W, -0.08));
      [0.1, 0.9].forEach(function (q) { b.up('cyl', 0, y + q, 0, 4.36, 0.26, 4.36, shade(W, -0.25)); });
    });
    if (o.open) {
      b.up('cyl', 0, 2.52, 0, 3.8, 0.16, 3.8, '#a87a3f');
      each(4, function (i, a) {
        b.up('sph', sin(a) * 1, 2.4, cos(a) * 1, 1.5, 1.2, 1.5, '#fffaf0'); b.up('sph', sin(a) * 1, 3.46, cos(a) * 1, 0.4, 0.3, 0.4, '#f4e8d8');
      });
      b.mark('steam', 0, 3.6, 0);
    }
    else {
      b.up('cyl', 0, 2.6, 0, 4.3, 0.4, 4.3, W); b.up('pk_dome', 0, 2.98, 0, 4.1, 0.7, 4.1, shade(W, 0.1));
      b.add('torus', 0, 3.76, 0, 1.2, 1.2, 1.2, C.WOOD, { r: [HALF, 0, 0] });
    }
  });
  prop('chopsticks', [2.6, 0.9, 8.5], 'food kitchen small wood', { col: any('#c8433a', '#2a2c36', '#a8703e') }, function (b, o) {
    b.box(0, 0, 2.4, 2.6, 0.5, 0.9, '#ffffff', { t: 'rbox' });
    [-1, 1].forEach(function (s) {
      b.rod([s * 0.4, 0.68, 4.2], [s * 0.6, 0.16, -4.2], 0.3, o.col, { t: 'box' });
      b.rod([s * 0.62, 0.17, -3.4], [s * 0.64, 0.12, -4.3], 0.32, C.GOLD, { t: 'box' });
    });
  });
  prop('iceTray', [7, 1.4, 3.6], 'food kitchen winter small', { col: any('#52b6ea', '#ff8fb8', '#8fca45') }, function (b, o) {
    b.box(0, 0, 0, 7, 1, 3.6, o.col, { t: 'rbox' }); b.box(0, 0.9, 0, 6.6, 0.16, 3.2, shade(o.col, 0.25));
    each(8, function (i) { b.box(-2.4 + (i % 4) * 1.6, 0.5, i < 4 ? -0.8 : 0.8, 1.2, 0.86, 1.2, '#dff6ff', { t: 'pk_soft', m: 'glass', a: 0.8 }); });
  });
})(typeof window !== 'undefined' ? window : globalThis);
