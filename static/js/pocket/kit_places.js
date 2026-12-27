/* POCKET WORLDS -- the prop kit, part two: places.

   Everything people have built out of doors.  Homes, shops and streets and
   what stands in them; cars, buses and trains; the harbour and its ships;
   the sky and what flies in it; the fairground; ruins and temples; gardens
   and building sites; space; and last, what the maps asked for by name.
   See kit.js for the builder and how to put any of these on a map.

   Every building faces +z and has a back worth driving past.  ``lit`` puts
   its lamps on (0..1 is the share of the windows with somebody in), and
   chimneys, lamps and fountains leave a mark (b.marks) where their smoke,
   light or water comes out. */
(function (global) {
  'use strict';

  var PK = global.PK, K = PK.Kit, C = K.C, prop = K.prop, any = K.any, shade = K.shade, mix = K.mix;
  var PI = Math.PI, TAU = PI * 2, HALF = PI / 2;
  var sin = Math.sin, cos = Math.cos, abs = Math.abs, max = Math.max, min = Math.min;
  var pane = K.window, backWall = K.backWall;

  // ============================================================ what houses share
  /* A pitched roof over walls w x d, its ridge along x: the ends filled in
     with the wall's colour, and rows of big tiles laid on it, each lapping
     the one below and all of them overhanging the walls. */
  function pitched(b, y, w, h, d, wall, col, o) {
    o = o || {};
    var over = o.over === undefined ? 0.8 : o.over, t = o.t || 0.45, rows = o.rows || 3, a = Math.atan2(h, d / 2), len = Math.sqrt(h * h + d * d / 4)
        + over, step = len / rows;
    if (wall) b.up('pk_gable', 0, y, 0, w, h, d, wall);
    for (var s = -1; s < 2; s += 2) for (var i = 0; i < rows; i++) {
      var at = (i + 0.5) * step, up = t / 2 + 0.02, ln = step + (i ? 0.3 : 0.05);
      b.add('box', 0, y + h - sin(a) * at + cos(a) * up, s * (cos(a) * at + sin(a) * up), w + over * 2 - (rows - 1 - i) * 0.12, t, ln, i % 2
          ? shade(col, -0.09) : col, { r: [s * (a - (rows > 1 ? 0.045 : 0)), 0, 0] });
    }
    b.box(0, y + h - 0.12, 0, w + over * 2 + 0.16, t + min(0.34, t * 0.8), min(0.9, d * 0.2 + t * 0.4), shade(col, -0.2));
  }
  /* a front door: frame, leaf, knob, and a step below it */
  function door(b, x, y, z, w, h, col, o) {
    o = o || {};
    var t = o.round ? 'pk_portal' : 'box';
    b.up(t, x, y, z, w + 0.5, h + 0.25, 0.3, o.trim || C.WHITE); b.up(t, x, y, z + 0.08, w, h, 0.34, col);
    if (o.glass !== 0) b.up(o.round ? 'cyl' : 'box', x, y + h * 0.58, z + 0.14, w * 0.5, o.round ? 0.34 : h * 0.24, o.round ? w * 0.5 : 0.34, o.lit
        ? C.WIN : C.GLASS, { glow: o.lit ? 1 : 0, r: o.round ? [HALF, 0, 0] : null });
    b.add('sph', x + w * 0.34, y + h * 0.44, z + 0.32, 0.3, 0.3, 0.3, C.GOLD, { m: 'metal' });
    if (o.step !== 0) b.box(x, 0, z + 0.5, w + 1.2, max(0.2, y), 1.4, '#b9b4aa');
  }
  var BRICK = { dec: 'ea24_shingles', dw: 1 };
  /* a window standing up out of a roof */
  function dormer(b, x, y, z, wall, col, lit) {
    b.push(x, y, z);
    b.box(0, 0, -1.4, 2.8, 2.5, 3, wall); b.push(0, 2.4, -1.3, 0, HALF, 0); b.up('pk_gable', 0, 0, 0, 3.7, 1.7, 3.6, col); b.pop();
    pane(b, 0, 0.4, 0.06, 1.8, 1.9, { lit: lit });
    b.pop();
  }
  function chimney(b, x, y, z, h, col) {
    b.box(x, y, z, 1.5, h, 1.5, col || '#c4674e', BRICK); b.box(x, y + h, z, 1.9, 0.4, 1.9, shade(col || '#b05a44', -0.2));
    b.up('pk_taper', x, y + h + 0.4, z, 0.95, 0.9, 0.95, '#c97a52');
    b.mark('smoke', x, y + h + 1.4, z);
  }

  // ======================================================================= homes
  prop('cottage', [12.8, 13.9, 11.1], 'building home street country', { col: any('#fbefd2', '#f6d9c4', '#dfeadb', '#d5e4f2'),
      roof: any('#d0563f', '#5a86b8', '#8a5b9e', '#4f8f63'), door: any('#3f7cc4', '#d8392f', '#4a9a55', '#f2a33a'), lit: 0 }, function (b, o) {
    b.box(0, 0, 0, 11.4, 0.6, 9.4, '#a49e94'); b.box(0, 0.6, 0, 11, 6, 9, o.col);
    pitched(b, 6.5, 11, 5.6, 9, o.col, o.roof);
    door(b, 0, 0.6, 4.42, 2.7, 5.3, o.door, { round: 1, lit: o.lit });
    pane(b, -3.6, 2.4, 4.42, 2.4, 2.7, { lit: o.lit, shutters: o.door }); pane(b, 3.6, 2.4, 4.42, 2.4, 2.7, { lit: o.lit, shutters: o.door });
    [-3.6, 3.6].forEach(function (x) {
      b.box(x, 1.55, 4.9, 2.7, 0.65, 0.8, '#9a6238');
      for (var i = -1; i < 2; i++) b.add('sph', x + i * 0.8, 2.36, 5, 0.62, 0.62, 0.62, ['#ff6f9c', '#ffd23f', '#ffffff'][i + 1]);
    });
    dormer(b, 0, 7.6, 4, o.col, shade(o.roof, -0.12), o.lit);
    chimney(b, 3.4, 9.2, -1.4, 3.4); backWall(b, -4.5, { door: [-1.2, 0.6], pipe: [5, 6.2] });
    b.mark('door', 0, 0, 6);
  });
  prop('townhouse', [11.3, 19.9, 11.6], 'building home street town', { wall: any('#d98a6a', '#f0d9a8', '#a9c0d4', '#d99aa8', '#a8c4a0', '#efe2cc',
      '#e8b07a'), door: any('#3f7cc4', '#c8392f', '#3f7f52', '#e8a02e', '#6a4a9a'), roofCol: any('#8a4a3a', '#56607a', '#6a4a5a',
      '#4a6a6a'), floors: 2, w: 10, d: 9.6, roof: 'gable', lit: 0 }, function (b, o, r) {
    var w = o.w, d = o.d, fl = PK.clamp(Math.round(o.floors) || 2, 1, 6), fh = 6.4, H = fl * fh + 0.8, n = w > 11 ? 4 : 3, f, i,
        trim = shade(o.wall, 0.45), up = [];
    b.box(0, 0, 0, w, H, d, o.wall); b.box(0, 0, 0.12, w + 0.3, 0.9, d + 0.3, shade(o.wall, -0.32));
    door(b, w * 0.3, 0.9, d / 2 - 0.05, 2.5, 4.9, o.door, { lit: o.lit, trim: trim });
    pane(b, -w * 0.2, 2, d / 2, w * 0.4, 3.3, { lit: o.lit && r() < o.lit + 0.2, trim: trim });
    for (f = 1; f < fl; f++) {
      up.push(f * fh + 1.8); b.box(0, f * fh + 0.5, 0.06, w + 0.24, 0.34, d + 0.24, trim);
      for (i = 0; i < n; i++) pane(b, (i - (n - 1) / 2) * w / n, f * fh + 1.9, d / 2, w / n * 0.6, 3.1, { lit: o.lit && r() < o.lit, trim: trim });
    }
    b.box(0, H, 0.1, w + 0.9, 0.6, d + 0.9, trim);
    if (o.roof === 'flat') { b.box(0, H + 0.6, 0, w + 0.2, 1.1, d + 0.2, shade(o.wall, -0.14)); b.box(0, H + 1.7, 0, w + 0.6, 0.3, d + 0.6, trim); }
    else pitched(b, H + 0.5, w, 4.6, d, o.wall, o.roofCol, { over: 0.55, rows: 2 });
    chimney(b, -w * 0.28, H + 1.4, -d * 0.2, o.roof === 'flat' ? 2 : 3.6, '#a8604a');
    backWall(b, -d / 2, { rows: up, w: min(w * 0.9, 11), door: [w * 0.42 - 5, 0.9], pipe: [w / 2 - 0.4, H], lit: o.lit });
    b.mark('door', w * 0.3, 0, d / 2 + 1.4);
  });
  /* round corners, a shallow roof, and every wall a different sweet */
  prop('blueHouse', [9, 11.8, 10.6], 'building home town warm', { col: any('#3f86d8', '#62a7ea', '#2f6fc8', '#7fbcf0'), h: any(7.6, 9.4, 11),
      lit: 0 }, function (b, o, r) {
    var t = shade(o.col, 0.72);
    b.box(0, 0, 0, 8.6, o.h, 8.6, o.col); b.box(0, 0, 0.06, 8.9, 0.8, 9, shade(o.col, -0.25)); b.box(0, o.h, 0, 9, 0.7, 9, shade(o.col, 0.35));
    b.box(0, o.h + 0.62, 0, 7.6, 0.16, 7.6, shade(o.col, -0.1));
    b.up('pk_portal', -1.6, 0.8, 4.24, 3.2, 5.4, 0.4, t); b.up('pk_portal', -1.6, 0.8, 4.34, 2.5, 4.9, 0.4, '#2a4f8c');
    b.add('sph', -0.75, 3, 4.6, 0.3, 0.3, 0.3, C.GOLD, { m: 'metal' });
    b.up('pk_portal', 2.3, 2.8, 4.24, 1.9, 2.7, 0.4, t);
    b.up('pk_portal', 2.3, 3, 4.34, 1.3, 2.2, 0.4, o.lit ? C.WIN : '#24406e', { glow: o.lit ? 1 : 0 });
    b.box(-1.6, 0, 5.1, 3.6, 0.7, 1.6, shade(o.col, 0.35));
    b.up('pk_taper', 2.6, 0, 5.2, 1.4, 1.2, 1.4, '#d0764a', { r: [PI, 0, 0] }); b.add('sph', 2.6, 1.9, 5.2, 1.7, 1.6, 1.7, '#55ad52');
    if (r() < 0.5 && o.h > 8) {
      b.up('pk_portal', -2.2, o.h - 3, 4.24, 1.7, 2.2, 0.3, t); b.up('pk_portal', -2.2, o.h - 2.85, 4.32, 1.2, 1.8, 0.3, '#24406e');
    }
    // round the back: a smaller door, and a window
    b.push(0, 0, 0, 0, PI, 0); b.up('pk_portal', 2, 0.8, 4.24, 2.8, 4.9, 0.4, t); b.up('pk_portal', 2, 0.8, 4.34, 2.2, 4.5, 0.4, '#2a4f8c');
    b.up('pk_portal', -1.9, 3, 4.24, 2.2, 2.8, 0.4, t); b.up('pk_portal', -1.9, 3.2, 4.34, 1.6, 2.3, 0.4, '#24406e'); b.pop();
  });
  prop('cabin', [12.8, 13.7, 12.3], 'building home country forest', { col: '#a86d3e', roof: '#5a7a4a', lit: 0, snow: 0 }, function (b, o) {
    var i, c = o.col, y, L;
    b.box(0, 0, 0, 10.4, 6.6, 8.4, shade(c, -0.35));
    for (i = 0; i < 6; i++) {
      y = 0.6 + i * 1.12; L = i % 2 ? 11.88 : 12;
      b.add('cyl', 0, y, 4.15, 1.2, L, 1.2, i % 2 ? c : shade(c, 0.1), { r: [0, 0, HALF] });
      b.add('cyl', 0, y, -4.15, 1.2, L, 1.2, i % 2 ? c : shade(c, 0.1), { r: [0, 0, HALF] });
      b.add('cyl', 5.15, y + 0.1, 0, 1.2, L - 2.2, 1.2, i % 2 ? shade(c, 0.1) : c, { r: [HALF, 0, 0] });
      b.add('cyl', -5.15, y + 0.1, 0, 1.2, L - 2.2, 1.2, i % 2 ? shade(c, 0.1) : c, { r: [HALF, 0, 0] });
    }
    pitched(b, 6.6, 10.4, 4.6, 8.8, shade(c, -0.1), o.roof, { over: 1.1, rows: 2 });
    if (o.snow) pitched(b, 7.1, 10.4, 4.6, 8.8, null, C.SNOW, { over: 0.8, rows: 1, t: 0.4 });
    b.box(-2.2, 0, 4.72, 3.1, 5.7, 0.4, shade(c, -0.45)); b.box(-2.2, 0.1, 4.86, 2.5, 5.3, 0.3, '#7a4c2c');
    b.add('sph', -1.3, 2.7, 5.06, 0.3, 0.3, 0.3, C.GOLD, { m: 'metal' });
    pane(b, 2.4, 2.4, 4.68, 2.8, 2.5, { lit: o.lit, trim: '#e8d3a6' });
    b.box(-2.2, 0, 5.8, 3.6, 0.4, 1.7, shade(c, -0.2));
    chimney(b, 3.2, 8.4, -1.6, 4, '#8f939d');
    // round the back, a window over the woodpile
    b.push(0, 0, 0, 0, PI, 0); pane(b, 2.2, 3, 4.68, 2.4, 2.2, { trim: '#e8d3a6', bars: 1 });
    [-3.2, -2.3, -1.4, -2.75, -1.85].forEach(function (x, n) {
      b.add('cyl', x, n < 3 ? 0.45 : 1.2, 5.1, 0.9, 1.2, 0.9, n % 2 ? '#c08a52' : '#d3a066', { r: [HALF, 0, 0] });
    });
    b.pop();
    b.mark('door', -2.2, 0, 6.6);
  });
  /* one built up in the arms of a tree */
  prop('treehouse', [15.4, 18, 12.3], 'building home forest tree', { col: '#c98f56', roof: '#d8543f', leaf: '#4fae4b', lit: 0 }, function (b, o) {
    var i;
    b.up('pk_taper', 0, 0, 0, 3.6, 9, 3.6, C.TRUNK);
    [[4, 4], [-4, 4], [4, -4], [-4, -4]].forEach(function (q) { b.rod([q[0] * 0.2, 4.4, q[1] * 0.2], [q[0], 7.7, q[1]], 0.6, C.TRUNK); });
    b.add('sph', -5, 11, -3.4, 5.6, 4.8, 5.6, o.leaf); b.add('sph', 4.6, 12, -4, 6, 5, 5.6, shade(o.leaf, 0.1));
    b.add('sph', 0, 15.6, -3, 6.4, 4.8, 5.4, shade(o.leaf, -0.08));
    b.box(0, 7.6, 0, 10, 0.5, 10, C.WOOD, { st: 1 });
    b.box(-0.6, 8.1, -1, 6.6, 5.4, 6, o.col, { dec: 'planks', dw: 1 });
    b.push(-0.6, 0, -1); pitched(b, 13.5, 6.6, 3, 6, o.col, o.roof, { over: 0.6, rows: 2 }); b.pop();
    b.box(-1.8, 8.1, 2.05, 2.2, 4.6, 0.3, '#7a4c2c'); pane(b, 1.2, 9.6, 2, 1.9, 1.9, { lit: o.lit, trim: C.CREAM });
    for (i = 0; i < 5; i++) {
      b.box(-4.7 + i * 2.35, 8.1, 4.75, 0.3, 1.7, 0.3, C.DARKWOOD); if (i < 4) b.box(4.75, 8.1, -4.7 + i * 2.35, 0.3, 1.7, 0.3, C.DARKWOOD);
    }
    b.box(0, 9.7, 4.75, 9.8, 0.26, 0.36, C.WOOD); b.box(4.75, 9.7, 0, 0.36, 0.26, 9.4, C.WOOD);
    b.box(3, 0, 5.4, 0.24, 9.4, 0.24, C.DARKWOOD); b.box(4.4, 0, 5.4, 0.24, 9.4, 0.24, C.DARKWOOD);
    for (i = 0; i < 8; i++) b.box(3.7, 0.7 + i * 1.08, 5.4, 1.5, 0.22, 0.3, C.PALEWOOD);
    b.mark('top', 2.4, 8.1, 3);
  });
  prop('barn', [15.9, 16.8, 16.3], 'building farm country', { col: '#c63f35', trim: '#fbf3e2', roof: '#6b5566', lit: 0 }, function (b, o) {
    var w = 14, h = 8, d = 13;
    b.box(0, 0, 0, w, h, d, o.col); b.box(0, 0, 0, w + 0.3, 0.7, d + 0.3, '#8d8f96');
    // the two-pitched roof, turned so that its end is the front
    b.push(0, 0, 0, 0, HALF, 0);
    b.up('pk_gable', 0, h, 0, d, 8.6, w, o.col);
    [-1, 1].forEach(function (s) {
      b.rod([0, h - 0.3, s * (w / 2 + 0.75)], [0, h + 5.2, s * 4.3], d + 1.6, o.roof, { t: 'box', d: 0.5 });
      b.rod([0, h + 5, s * 4.5], [0, h + 8.5, 0], d + 1.9, shade(o.roof, 0.1), { t: 'box', d: 0.5 });
    });
    b.box(0, h + 8.2, 0, d + 2.1, 0.6, 1, shade(o.roof, -0.2));
    b.pop();
    b.box(0, 0.4, d / 2 + 0.05, 6.6, 6.7, 0.3, o.trim);
    [-1, 1].forEach(function (s) {
      b.box(s * 1.55, 0.6, d / 2 + 0.1, 2.9, 6.1, 0.3, shade(o.col, -0.1));
      b.add('box', s * 1.55, 3.65, d / 2 + 0.24, 0.42, 6.4, 0.14, o.trim, { r: [0, 0, s * 0.42] });
      b.add('box', s * 1.55, 3.65, d / 2 + 0.2, 0.42, 6.4, 0.14, o.trim, { r: [0, 0, -s * 0.42] });
    });
    b.up('box', 0, 9.4, d / 2 + 0.05, 3, 3.4, 0.4, o.trim);
    b.box(0, 9.7, d / 2 + 0.16, 2.4, 2.8, 0.4, o.lit ? C.WIN : '#5a3a30', { glow: o.lit ? 1 : 0 });
    b.box(0, 13.2, d / 2 + 1, 0.5, 0.5, 2.4, C.DARKWOOD); b.rod([0, 13.2, d / 2 + 2], [0, 12, d / 2 + 2], 0.12, '#caa56a');
    [-w / 2, w / 2].forEach(function (x) { b.box(x, 0.7, d / 2, 0.5, h - 0.6, 0.5, o.trim); b.box(x, 0.7, -d / 2, 0.5, h - 0.6, 0.5, o.trim); });
    b.push(0, 0, -d / 2, 0, PI, 0); b.up('box', 0, 9.4, 0.05, 3, 3.4, 0.4, o.trim); b.box(0, 9.7, 0.16, 2.4, 2.8, 0.4, shade(o.col, -0.35));
    b.box(3, 0.7, 0.05, 3, 5.4, 0.3, o.trim); b.box(3, 0.7, 0.12, 2.5, 5, 0.3, shade(o.col, -0.12)); b.pop();
    b.mark('door', 0, 0, d / 2 + 2);
  });
  prop('shed', [7.6, 8.7, 6.6], 'building garden country small', { col: '#8fb0c4', roof: '#5d6b7c' }, function (b, o) {
    b.box(0, 0, 0, 6.2, 5.8, 5, o.col, { dec: 'ea24_barnboards', dw: 1 }); pitched(b, 5.8, 6.2, 2.2, 5, o.col, o.roof, { over: 0.6, rows: 1 });
    b.box(-0.8, 0.1, 2.5, 2.9, 5.1, 0.24, C.WHITE); b.box(-0.8, 0.2, 2.6, 2.4, 4.7, 0.24, shade(o.col, -0.3));
    b.add('sph', 0.1, 2.5, 2.78, 0.24, 0.24, 0.24, C.GOLD, { m: 'metal' });
    b.push(0, 0, 0, 0, PI, 0); pane(b, 0.6, 2.4, 2.5, 2.2, 1.9, { bars: 1 }); b.pop();
    pane(b, 2.1, 2.7, 2.5, 1.4, 1.6, {}); b.rod([3.3, 0, 1.6], [3.16, 5, 1.4], 0.18, C.PALEWOOD);
    b.box(3.32, 0, 1.62, 0.2, 1.1, 0.8, C.STEEL, { m: 'metal' });
  });
  prop('greenhouse', [11.3, 8.7, 7.3], 'building garden glass', { col: '#cfeadd', frame: '#f4f7f4' }, function (b, o) {
    var i, x;
    b.box(0, 0, 0, 11, 1.4, 7, '#c0765a'); b.box(0, 1.3, 0, 11.3, 0.3, 7.3, o.frame);
    b.box(0, 1.6, 0, 10.8, 4, 6.8, o.col, { m: 'glass', a: 0.35 }); b.up('pk_gable', 0, 5.6, 0, 10.8, 2.8, 6.8, o.col, { m: 'glass', a: 0.35 });
    for (i = 0; i < 5; i++) {
      x = -5.4 + i * 2.7;
      b.box(x, 1.6, 3.42, 0.26, 4.1, 0.26, o.frame); b.box(x, 1.6, -3.42, 0.26, 4.1, 0.26, o.frame);
      b.rod([x, 5.6, 3.5], [x, 8.5, 0], 0.26, o.frame, { t: 'box' }); b.rod([x, 5.6, -3.5], [x, 8.5, 0], 0.26, o.frame, { t: 'box' });
    }
    b.box(0, 8.35, 0, 11, 0.34, 0.34, o.frame); b.box(0, 5.5, 3.44, 11, 0.3, 0.3, o.frame); b.box(0, 5.5, -3.44, 11, 0.3, 0.3, o.frame);
    b.box(0, 1.62, -1.4, 9.8, 0.5, 2.6, '#6e4a30'); b.box(0, 1.62, 1.9, 9.8, 0.5, 1.8, '#6e4a30');
    for (i = 0; i < 5; i++) {
      b.add('sph', -3.9 + i * 1.95, 2.9, -1.4, 1.5, 1.8, 1.5, i % 2 ? '#5cb84c' : '#44a34e');
      b.add('sph', -3.9 + i * 1.95, 3.6, -0.8, 0.5, 0.5, 0.5, ['#e23a3a', '#ffd23f', '#ff7fae'][i % 3]);
      b.add('sph', -3.9 + i * 1.95, 2.45, 1.9, 1, 0.9, 1, i % 2 ? '#8fca45' : '#5cb84c');
    }
  });
  prop('gazebo', [11.3, 11.6, 11.3], 'building garden park', { col: '#fbf7ee', roof: '#7fb0a4' }, function (b, o) {
    var i, a;
    b.up('hexprism', 0, 0, 0, 10.4, 0.9, 9, '#cfc6b6'); b.up('hexprism', 0, 0.9, 0, 9.6, 0.2, 8.3, '#d9ab6c');
    for (i = 0; i < 6; i++) {
      a = i * PI / 3 + HALF;
      b.box(sin(a) * 4.5, 1, cos(a) * 4.5, 0.55, 6.6, 0.55, o.col);
      if (i !== 4 && i !== 5) {
        b.push(sin(a + PI / 6) * 3.9, 1, cos(a + PI / 6) * 3.9, 0, a + PI / 6, 0); b.box(0, 1.6, 0, 4.1, 0.3, 0.3, o.col);
        for (var j = -2; j < 3; j++) b.box(j * 0.8, 0, 0, 0.22, 1.7, 0.22, o.col); b.pop();
      }
    }
    b.up('hexprism', 0, 7.4, 0, 10.2, 0.6, 8.85, o.col);
    b.push(0, 0, 0, 0, PI / 6, 0); b.up('cone', 0, 7.9, 0, 11.4, 3.2, 11.4, o.roof); b.pop();
    b.add('sph', 0, 11.2, 0, 0.8, 0.8, 0.8, C.GOLD, { m: 'metal' });
    b.mark('top', 0, 1.1, 0);
  });
  prop('bandstand', [15, 13.4, 15.9], 'building garden park music', { col: '#fbf7ee', roof: '#d8475a' }, function (b, o) {
    var i, a, n = 8;
    b.up('cyl', 0, 0, 0, 14.4, 1.6, 14.4, '#c9bfae'); b.up('cyl', 0, 1.6, 0, 13.6, 0.24, 13.6, C.PALEWOOD);
    for (i = 0; i < n; i++) {
      a = (i + 0.5) / n * TAU;
      b.up('cyl', sin(a) * 6.2, 1.7, cos(a) * 6.2, 0.44, 6.6, 0.44, o.col); b.up('cyl', sin(a) * 6.2, 1.7, cos(a) * 6.2, 0.8, 0.5, 0.8, o.col);
      if (i !== 0 && i !== n - 1) {
        b.push(sin(a + PI / n) * 5.75, 1.7, cos(a + PI / n) * 5.75, 0, a + PI / n, 0); b.box(0, 1.7, 0, 4.7, 0.26, 0.26, shade(o.roof, -0.1));
        b.box(0, 0.5, 0, 4.7, 0.2, 0.2, o.col); b.pop();
      }
    }
    b.up('cyl', 0, 8.2, 0, 14.4, 0.7, 14.4, o.col); b.up('cone', 0, 8.8, 0, 15, 3.4, 15, o.roof, { dec: 'xm_parachute', dw: 1 });
    b.up('cyl', 0, 11.6, 0, 1.6, 0.9, 1.6, o.col); b.up('cone', 0, 12.4, 0, 1.9, 1, 1.9, o.roof);
    b.box(0, 0, 7.6, 4.2, 0.55, 1.6, '#c9bfae'); b.box(0, 0, 7.2, 4, 1.1, 1.2, '#bdb3a2');
    b.mark('top', 0, 1.84, 0);
  });

  // ---- towers of flats: the windows are painted on, so a skyline is cheap
  prop('tower', [14.6, 44.8, 14.6], 'building city skyline backdrop big',
      { wall: any('#8094b8', '#b0a595', '#6d8ba6', '#c0958a', '#9d9fc0', '#87a89e'), w: any(12, 14, 16), d: any(12, 14), h: any(30, 36, 42), lit: 0,
      beacon: any(0, 0, 1) }, function (b, o) {
    var w = o.w, d = o.d, h = o.h, wall = o.lit ? shade(o.wall, -0.55) : o.wall,
        dec = { dec: o.lit ? 'pk_windows_lit' : 'pk_windows', dw: 1, glow: o.lit ? 0.75 : 0 };
    b.box(0, 0, 0, w + 0.6, 3.2, d + 0.6, shade(wall, -0.25)); b.box(0, 3.2, 0, w, h * 0.5 - 1.6, d, wall, dec);
    b.box(0, h * 0.5 + 1.6, 0, w, h * 0.5 - 1.6, d, wall, dec);
    b.box(0, h, 0, w + 0.5, 0.8, d + 0.5, shade(wall, 0.14)); b.box(w * 0.12, h + 0.8, 0, w * 0.45, 2, d * 0.45, shade(wall, -0.12));
    b.up('cyl', -w * 0.28, h + 0.8, d * 0.2, 2.2, 1.4, 2.2, shade(wall, 0.2));
    if (o.beacon) {
      b.up('cyl', w * 0.12, h + 2.8, 0, 0.3, 4.6, 0.3, C.STEEL); b.add('sph', w * 0.12, h + 7.6, 0, 0.9, 0.9, 0.9, '#ff4a3a', { glow: 1 });
      b.mark('light', w * 0.12, h + 7.6, 0, { col: '#ff4a3a' });
    }
  });
  prop('decoTower', [14.9, 57.1, 14.9], 'building city skyline landmark big', { wall: any('#e0cfa8', '#c9d2dc', '#e8b89a'), trim: '#3f9a92', lit: 0 },
      function (b, o) {
    var wall = o.lit ? shade(o.wall, -0.55) : o.wall, dec = { dec: o.lit ? 'pk_windows_lit' : 'pk_windows', dw: 1, glow: o.lit ? 0.75 : 0 }, y = 0;
    [[14, 16], [11.4, 14], [8.6, 10], [5.6, 6]].forEach(function (q, i) {
      b.box(0, y, 0, q[0], q[1], q[0], wall, dec); b.box(0, y + q[1], 0, q[0] + 0.5, 0.5, q[0] + 0.5, o.trim);
      [-1, 1].forEach(function (s) {
        b.box(s * q[0] / 2, y, q[0] / 2, 0.9, q[1] + 1.3, 0.9, shade(wall, 0.25));
        b.box(s * q[0] / 2, y, -q[0] / 2, 0.9, q[1] + 1.3, 0.9, shade(wall, 0.25));
      });
      y += q[1] + (i < 3 ? 0.4 : 0.5);
    });
    b.up('pk_taper', 0, y - 0.1, 0, 4.4, 3, 4.4, o.trim); b.up('cone', 0, y + 2.8, 0, 1.6, 6.6, 1.6, C.GOLD, { m: 'metal' });
    b.up('pk_portal', 0, 0, 7, 4, 6, 0.6, C.GOLD, { m: 'metal' });
    b.up('pk_portal', 0, 0, 7.12, 3, 5.4, 0.6, o.lit ? C.WIN : C.DARKGLASS, { glow: o.lit ? 1 : 0 });
  });
  /* every floor turned a little further than the one below */
  prop('twistTower', [16.1, 46.3, 16.1], 'building city skyline modern big',
      { col: any('#5fb8e0', '#6ad0b8', '#8aa4f0', '#f0a45f'), floors: 12, twist: 0.13, lit: 0 }, function (b, o) {
    var i, n = PK.clamp(Math.round(o.floors) || 12, 3, 24), g = o.lit ? shade(o.col, 0.35) : o.col;
    b.box(0, 0, 0, 12.4, 4.4, 12.4, g, { glow: o.lit ? 0.7 : 0 }); b.box(0, 4.4, 0, 13.2, 0.7, 13.2, '#f4f7fa');
    for (i = 1; i < n; i++) {
      b.push(0, 5.1 + (i - 1) * 3.6, 0, 0, i * o.twist, 0); b.box(0, 0, 0, 10.6, 3, 10.6, i % 2 ? g : shade(g, -0.1), { glow: o.lit ? 0.7 : 0 });
      b.box(0, 3, 0, 11.4, 0.6, 11.4, '#f4f7fa'); b.pop();
    }
    b.push(0, 5.1 + (n - 1) * 3.6, 0, 0, n * o.twist, 0); b.box(0, 0, 0, 5, 1.6, 5, '#dfe6ee'); b.pop();
    door(b, 0, 0.2, 6.2, 3.6, 3.9, C.DARKGLASS, { lit: o.lit });
  });
  prop('flats', [15.6, 31.2, 12.2], 'building city home', { wall: any('#f0a27a', '#8fc7c0', '#f2cf7c', '#b9a7da'), lit: 0, floors: 4 },
      function (b, o, r) {
    var fl = PK.clamp(Math.round(o.floors) || 4, 2, 7), fh = 6, f, i, green = 0, up = [];
    b.box(0, 0, 0, 15, fl * fh + 1, 10, o.wall); b.box(0, 0, 0.1, 15.4, 1, 10.4, shade(o.wall, -0.3));
    door(b, 0, 1, 5, 3, 4.6, shade(o.wall, -0.45), { lit: o.lit });
    for (f = 0; f < fl; f++) for (i = -1; i < 2; i++) {
      if (f === 0 && i === 0) continue;
      pane(b, i * 4.9, f * fh + (i ? 1.6 : 2.4), 5, i ? 2.6 : 1.9, i ? 3.9 : 2.6, { lit: o.lit && r() < o.lit, bars: 0, sill: 0 });
      if (i && f) {
        b.box(i * 4.9, f * fh + 1, 5.9, 3.7, 0.4, 2, C.WHITE); b.box(i * 4.9, f * fh + 1.4, 6.75, 3.7, 1.3, 0.2, shade(o.wall, 0.35));
        if (r() < 0.5 && green++ < 4) b.add('sph', i * 4.9 + 1.2, f * fh + 2, 6.2, 1.1, 1.3, 1, '#55ad52');
      }
    }
    b.box(0, fl * fh + 1, 0, 15.6, 0.8, 10.6, C.WHITE); b.box(-4, fl * fh + 1.8, 0, 3, 2, 3, shade(o.wall, -0.15));
    for (f = 1; f < fl; f++) up.push(f * fh + 1.3);
    backWall(b, -5, { rows: up, w: 12.4, door: [-2.6, 1], lit: o.lit });
    b.put('tvAerial', 4, fl * fh + 1.8, -1);
  });

  // ====================================================================== shops
  /* One building, many trades: a shop window with its goods, an awning, a
     painted sign and, on the roof, the thing itself, enormous. */
  function shop(b, o, r, s) {
    var w = 11, d = 9, wall = o.wall, trim = o.trim, lit = o.lit;
    b.box(0, 0, 0, w, 14, d, wall); b.box(0, 0, 0.1, w + 0.3, 0.8, d + 0.3, shade(trim, -0.3));
    // the shop front
    b.box(0, 0.8, d / 2 - 0.1, w - 0.6, 6.4, 0.5, trim);
    b.box(-1.7, 1.7, d / 2 + 0.02, 6, 4.4, 0.5, lit ? '#ffe9b0' : '#3f5f80', { glow: lit ? 0.85 : 0 });
    b.box(-1.7, 1.3, d / 2 + 0.5, 6.3, 0.4, 1, shade(trim, 0.2));
    b.box(3.4, 0.8, d / 2 + 0.05, 2.7, 5.3, 0.4, shade(trim, -0.35));
    b.box(3.4, 2.6, d / 2 + 0.12, 1.9, 3, 0.4, lit ? C.WIN : C.GLASS, { glow: lit ? 1 : 0 });
    b.add('sph', 2.4, 3, d / 2 + 0.34, 0.28, 0.28, 0.28, C.GOLD, { m: 'metal' }); b.box(3.4, 0, d / 2 + 0.6, 3.2, 0.72, 1.2, '#b9b4aa');
    // awning and sign
    b.add('box', 0, 7, d / 2 + 1.35, w + 0.4, 0.26, 3, o.awn, { r: [0.42, 0, 0], dec: 'xm_parachute', dw: 1 });
    b.box(0, 5.55, d / 2 + 2.66, w + 0.4, 0.85, 0.2, o.awn, { dec: 'xm_parachute', dw: 1 });
    b.sign(o.text, 0, 7.9, d / 2, w - 0.8, 1.7, 0.5, s.bg || trim, s.fg || '#fff7dc');
    [-3.4, 0, 3.4].forEach(function (x) {
      pane(b, x, 10.5, d / 2, 1.9, 2.7, { lit: lit && r() < lit, trim: shade(trim, 0.55), bars: 1 });
    });
    b.box(0, 14, 0.05, w + 0.7, 0.7, d + 0.7, trim); b.box(0, 14.7, 0, w + 0.1, 0.5, d + 0.1, shade(wall, -0.12));
    backWall(b, -d / 2, { rows: [9.6], door: [-1.2, 0.8], pipe: [5, 14], lit: lit });
    b.mark('door', 3.4, 0, d / 2 + 2); b.mark('sign', 0, 8.7, d / 2 + 0.5);
    // goods in the window, and the sign of the trade up above
    if (s.goods) { b.push(-1.7, 1.7, d / 2 + 0.62); s.goods(b, r); b.pop(); }
    b.push(0, 15.2, 0.6); s.top(b, r, o); b.pop();
    if (s.street) s.street(b, r, d / 2);
  }
  function trade(name, size, text, wall, trim, awn, s) {
    prop(name, size, 'building shop street town' + (s.street ? ' lopsided' : ''), { text: text, wall: wall, trim: trim, awn: awn, lit: 0 },
        function (b, o, r) {
      shop(b, o, r, s);
    });
  }
  function along3(fn) { for (var i = -1; i < 2; i++) fn(i * 1.8, i + 1); }

  trade('bakery', [11.7, 20.1, 12.1], 'BAKERY', '#f6dcb4', '#a8603a', '#e8954a', {
    goods: function (b) {
      along3(function (x, i) {
        if (i === 1) {
          b.up('pk_plump', x, 0, 0, 1.5, 0.9, 0.7, '#d9954a');
        } else {
          b.up('pk_pill', x, -0.24, 0, 0.55, 1.6, 0.55, '#e0a45a', { r: [0, 0, i - 1] });
          b.up('pk_pill', x + 0.3, -0.12, 0.05, 0.55, 1.6, 0.55, '#c9853e', { r: [0, 0, (i - 1) * 0.6] });
        }
      });
    },
    top: function (b) {                       // a pretzel, of course
      b.up('cyl', -1.6, 0, 0, 0.3, 1.2, 0.3, C.IRON); b.up('cyl', 1.6, 0, 0, 0.3, 1.2, 0.3, C.IRON);
      b.add('torus', -1.25, 2.5, 0, 3, 3, 3, '#c77a34', { r: [HALF, 0, 0] });
      b.add('torus', 1.25, 2.5, 0.04, 3, 3, 3, '#c77a34', { r: [HALF, 0, 0] });
      b.add('torus', 0, 3.4, 0.1, 3.4, 3, 3, '#d58a40', { r: [HALF, 0, 0] });
      for (var i = 0; i < 9; i++) b.add('box', [-2.4, -1.4, -0.3, 0.6, 1.7, 2.5, -1, 1.1, 0][i], [2.9, 1.3, 4.7, 4.6, 1.4, 2.7, 3.7, 3.5, 2.1][i],
          0.36, 0.2, 0.26, 0.2, '#fffaf0', { r: [0, 0, i] });
    }
  });
  trade('toyShop', [11.7, 25.3, 12.1], 'TOYS', '#ffd76a', '#d8392f', '#3f7fe0', {
    goods: function (b) {
      along3(function (x, i) {
        b.box(x, 0, 0, 1.1, 1.1, 0.8, ['#e8433a', '#42a04b', '#7f4fd0'][i],
            { dec: K.sign('ABC'.charAt(i), ['#e8433a', '#42a04b', '#7f4fd0'][i], '#ffffff', 1) });
        if (i === 1) b.up('sph', x + 0.1, 1.1, 0, 0.9, 0.9, 0.8, '#f47bb0');
      });
    },
    top: function (b) { b.put('jackInBox', 0, 0, 0, { k: 0.95 }); }
  });
  trade('bookShop', [11.7, 18, 12.1], 'BOOKS', '#cfe0d2', '#2f6b57', '#c8504a', {
    goods: function (b) {
      for (var i = 0; i < 8; i++) b.box(-2.4 + i * 0.66, 0, 0, 0.5, 1.5 + (i * 7 % 4) * 0.2, 0.8,
          ['#d8392f', '#2f6fd4', '#f7c832', '#42a04b', '#7f4fd0'][i % 5], { r: i === 5 ? [0, 0, 0.14] : null });
    },
    top: function (b) {
      b.push(0, 0.4, 0.3, 0.75, 0, 0, 0.34); b.put('openBook', 0, 0, 0, { col: '#c8504a' }); b.pop(); b.box(0, 0, -0.8, 3, 2.1, 0.4, C.DARKWOOD);
    }
  });
  trade('flowerShop', [11.7, 19, 12.3], 'FLOWERS', '#fbeef2', '#4a9a6a', '#f47bb0', {
    goods: function (b) {
      along3(function (x, i) {
        b.up('pk_cup', x, 0, 0, 0.9, 0.9, 0.8, '#d0764a'); b.add('sph', x, 1.25, 0, 1.3, 1, 0.9, ['#ff7fae', '#ffd23f', '#b58cff'][i]);
      });
    },
    top: function (b) { b.put('flowers', 0, 0, 0, { k: 2.4, seed: 4 }); },
    street: function (b, r, z) {
      [-4.6, -3.2, -1.8].forEach(function (x, i) {
        b.up('pk_cup', x, 0, z + 1.6 + (i % 2) * 0.6, 1.1, 1.2, 1.1, '#8fa8b8', { m: 'metal' });
        b.add('sph', x, 1.6, z + 1.6 + (i % 2) * 0.6, 1.5, 1.2, 1.5, ['#e8433a', '#ffffff', '#f7a03a'][i]);
      });
    }
  });
  trade('sweetShop', [11.7, 26.2, 12.1], 'SWEETS', '#ffc9de', '#8a4fc0', '#ff6fa5', {
    goods: function (b) {
      along3(function (x, i) {
        b.up('cyl', x, 0, 0, 1.1, 1.5, 0.9, ['#ff8a8a', '#a8e05a', '#8ac8ff'][i]); b.up('cyl', x, 1.5, 0, 0.8, 0.3, 0.7, C.GOLD);
      });
    },
    top: function (b) {
      b.put('lolly', -2.2, 0, 0, { k: 2.4, col: '#ff5f8f', rz: 0.12 }); b.put('lolly', 2, 0, 0.2, { k: 2.1, col: '#52b6ea', rz: -0.12 });
      b.add('sph', 0, 0.9, 0.8, 1.8, 1.8, 1.8, '#8fca45'); b.add('cone', -1.3, 0.9, 0.8, 1.3, 1.1, 1.3, '#b8e080', { r: [0, 0, -HALF] });
      b.add('cone', 1.3, 0.9, 0.8, 1.3, 1.1, 1.3, '#b8e080', { r: [0, 0, HALF] });
    }
  });
  trade('recordShop', [11.7, 20.5, 12.1], 'RECORDS', '#6f7fd8', '#2a2f4a', '#f7c832', {
    goods: function (b) {
      along3(function (x, i) {
        b.box(x, 0, 0, 1.5, 1.5, 0.2, ['#f28a2a', '#e8433a', '#42a04b'][i], { r: [-0.2, 0, 0] });
        b.add('cyl', x, 0.8, 0.16, 1, 0.1, 1, C.INK, { r: [HALF - 0.2, 0, 0] });
      });
    },
    top: function (b) {
      b.box(0, 0, 0, 2, 0.5, 1.4, C.IRON);
      b.mover('record', 0, 2.75, 0, { spin: 1.6, axis: 'z' }, function () {
        b.add('cyl', 0, 0, 0, 5, 0.4, 5, '#24262e', { r: [HALF, 0, 0] });
        [4.2, 3.2].forEach(function (s) { b.add('pk_band', 0, 0, 0, s, 0.5, s, '#3c404c', { r: [HALF, 0, 0] }); });
        b.add('cyl', 0, 0, 0, 1.9, 0.6, 1.9, '#f04a5a', { r: [HALF, 0, 0] }); b.add('box', 0.45, 0, 0.33, 0.7, 0.16, 0.1, '#fff3c8');
        b.add('cyl', 0, 0, 0, 0.34, 0.8, 0.34, '#f7f7f3', { r: [HALF, 0, 0] });
      });
    }
  });
  trade('petShop', [11.7, 19.3, 12.1], 'PETS', '#bfe6f2', '#e8803a', '#42a04b', {
    goods: function (b) {
      along3(function (x, i) {
        b.up('sph', x, 0, 0, 1.1, 1, 0.9, ['#f2a35a', '#8a8f9a', '#fff3dc'][i]);
        b.add('sph', x, 1.25, 0.1, 0.9, 0.8, 0.8, ['#f2a35a', '#8a8f9a', '#fff3dc'][i]);
        b.add('cone', x - 0.28, 1.72, 0.1, 0.3, 0.4, 0.3, ['#f2a35a', '#8a8f9a', '#fff3dc'][i]);
        b.add('cone', x + 0.28, 1.72, 0.1, 0.3, 0.4, 0.3, ['#f2a35a', '#8a8f9a', '#fff3dc'][i]);
      });
    },
    top: function (b) {
      b.up('cyl', -1.2, 0, 0, 0.3, 1.4, 0.3, C.IRON); b.up('cyl', 1.2, 0, 0, 0.3, 1.4, 0.3, C.IRON);
      b.add('bone', 0, 2.3, 0, 6.4, 2.8, 0.8, '#fff8e6', { r: [0, 0, 0.16] });
    }
  });
  trade('fishShop', [11.7, 20.2, 12.1], 'FRESH FISH', '#a9d3e8', '#2a4f8c', '#2fa8c0', {
    goods: function (b) {
      b.box(0, 0, 0, 5.4, 0.3, 0.9, '#e8f6ff');
      along3(function (x, i) { b.add('pk_fish', x, 0.62, 0.1, 1.6, 0.8, 0.3, ['#ff8f6a', '#8ab4d8', '#f7c832'][i]); });
    },
    top: function (b) {
      b.up('cyl', 0, 0, 0, 0.4, 1.4, 0.4, C.IRON); b.add('pk_fish', 0, 2.9, 0, 7, 3.5, 1.2, '#ff8a4a');
      b.add('sph', 2.2, 3.3, 0.6, 0.8, 0.8, 0.3, '#ffffff'); b.add('sph', 2.32, 3.32, 0.74, 0.42, 0.42, 0.2, C.INK);
      b.add('tri', 0, 4.35, 0, 1.6, 1.3, 0.5, '#e8703a'); b.add('arch', 1.2, 2.9, 0.62, 1.6, 0.8, 0.2, '#e8703a', { r: [0, 0, -HALF] });
    }
  });
  trade('barberShop', [11.7, 21, 12.1], 'BARBER', '#f2efe6', '#2f4f9a', '#d8392f', {
    goods: function (b) {
      along3(function (x, i) {
        b.up('sph', x, 0.3, 0, 0.9, 1, 0.8, '#f0c9a0');
        b.up('hemi', x, 0.9, -0.02, 1.05, [0.7, 0.9, 0.6][i], 0.95, ['#6b4a34', '#e8a03a', '#23262e'][i]);
        b.up('cyl', x, 0, 0, 0.5, 0.4, 0.5, '#caa56a');
      });
    },
    top: function (b) {
      b.up('cyl', 0, 0, 0, 2, 0.5, 2, C.STEEL, { m: 'metal' });
      b.mover('pole', 0, 0.5, 0, { spin: 1.4 }, function () {
        b.up('cyl', 0, 0, 0, 1.5, 3.8, 1.5, '#f7f7f3');
        for (var i = 0; i < 7; i++) b.add('box', 0, 0.35 + i * 0.53, 0, 1.53, 0.26, 1.53, i % 2 ? '#2f6fd4' : '#e8433a',
            { r: [0.0, i * 0.3, 0.2], t: 'cyl' });
      });
      b.up('cyl', 0, 4.3, 0, 2, 0.4, 2, C.STEEL, { m: 'metal' }); b.up('sph', 0, 4.6, 0, 1.4, 1.2, 1.4, '#fff6d8', { glow: 0.5 });
    }
  });
  trade('clockShop', [11.7, 21, 12.1], 'CLOCKS', '#d8c3a0', '#6a4632', '#3f8f7a', {
    goods: function (b) {
      along3(function (x, i) {
        b.up('pk_portal', x, 0, 0, 1.2, 1.7, 0.7, ['#8a5a36', '#c8503f', '#a8703e'][i]);
        b.add('cyl', x, 1.05, 0.38, 0.8, 0.1, 0.8, '#fff8e6', { r: [HALF, 0, 0] }); b.add('box', x, 1.18, 0.46, 0.08, 0.3, 0.06, C.INK);
      });
    },
    top: function (b) { b.put('bigClock', 0, 0, 0, { k: 1 }); }
  });
  trade('hatShop', [11.7, 19.8, 12.1], 'HATS', '#e2d3ee', '#4a3a6a', '#c04a7a', {
    goods: function (b) {
      along3(function (x, i) {
        b.up('cyl', x, 0, 0, 0.3, 0.8, 0.3, C.PALEWOOD); b.up('cyl', x, 0.75, 0, 1.5, 0.14, 1.1, ['#d8392f', '#2f6fd4', '#42a04b'][i]);
        b.up(i === 1 ? 'cyl' : 'hemi', x, 0.86, 0, 0.9, 0.8, 0.8, ['#d8392f', '#2f6fd4', '#42a04b'][i]);
      });
    },
    top: function (b) {
      b.up('cyl', 0, 0, 0, 6, 0.4, 6, C.INK); b.up('pk_taper', 0, 0.36, 0, 5.4, 4.2, 5.4, C.INK, { r: [PI, 0, 0] });
      b.up('cyl', 0, 0.5, 0, 4.1, 0.9, 4.1, '#c04a7a'); b.box(0.9, 0.7, 1.9, 1, 0.5, 0.4, C.GOLD);
    }
  });
  trade('noodleBar', [11.7, 21.1, 12.1], 'NOODLES', '#d9534a', '#33262e', '#f7c832', {
    goods: function (b) {
      along3(function (x, i) {
        b.up('pk_cup', x, 0, 0, 1.3, 0.8, 1.1, ['#2f6fd4', '#f7f3e6', '#42a04b'][i]); b.add('sph', x, 0.74, 0, 1.1, 0.5, 0.9, '#ffe6a0');
      });
    },
    top: function (b) { b.put('noodles', 0, 0, 0, { k: 2 }); b.mark('steam', 0, 3.4, 0); }
  });
  trade('iceCreamShop', [11.7, 25, 12.1], 'ICES', '#fff1dc', '#f47bb0', '#7fd4c0', {
    goods: function (b) {
      along3(function (x, i) {
        b.up('pk_cup', x, 0, 0, 1, 1, 0.9, '#cfe8f6', { m: 'glass' }); b.up('sph', x, 0.75, 0, 1, 0.9, 0.85, ['#ffb7d0', '#fff3c8', '#a87048'][i]);
      });
    },
    top: function (b) { b.put('iceCream', 0, 0, 0, { k: 2.3 }); }
  });
  trade('pizzeria', [11.7, 20.7, 12.1], 'PIZZA', '#f2e6c8', '#3f8a4a', '#d8392f', {
    goods: function (b) {
      along3(function (x) {
        b.add('cyl', x, 0.8, 0, 1.5, 0.16, 1.5, '#e8b860', { r: [HALF - 0.25, 0, 0] });
        b.add('cyl', x, 0.82, 0.08, 1.2, 0.14, 1.2, '#f2c94c', { r: [HALF - 0.25, 0, 0] });
      });
      b.box(0, 0, -0.1, 5.4, 0.2, 0.7, C.WOOD);
    },
    top: function (b) {
      b.push(0, 3, 0, HALF, 0, 0, 1.75); b.put('pizzaSlice', 0, -0.2, 0); b.pop(); b.up('cyl', 0, 0, -0.3, 0.4, 1.6, 0.4, C.IRON);
    }
  });
  trade('cafe', [11.7, 18.7, 15.5], 'CAFE', '#d9c4b0', '#5a4038', '#8fca45', {
    goods: function (b) {
      along3(function (x, i) {
        if (i !== 1) b.up('cyl', x, 0, 0, 1, 0.12, 0.9, '#ffffff');
        b.up(i === 1 ? 'pk_cup' : 'pk_taper', x, 0.1, 0, 0.8, 0.9, 0.8, i === 1 ? '#ffffff' : '#a86a44');
      });
    },
    top: function (b) { b.put('teacup', 0, 0, 0, { k: 2.3, col: '#ffffff', col2: '#e8433a' }); b.mark('steam', 0, 3.6, 0); },
    street: function (b, r, z) { b.put('cafeTable', -3.2, 0, z + 3.6, { k: 0.8 }); }
  });
  prop('cinema', [16.6, 18.6, 13.5], 'building film street town night',
      { text: 'NOW SHOWING', name: 'STARLIGHT', wall: '#a8324a', trim: '#f7c832', lit: 1 }, function (b, o) {
    var i, g = o.lit ? 1 : 0;
    b.box(0, 0, -1, 16, 13, 9, o.wall); b.box(0, 13, -1, 16.6, 0.6, 9.6, o.trim);
    b.box(0, 0.1, 3.4, 11, 6.2, 0.4, '#3a2030');
    [-3.6, -1.2, 1.2, 3.6].forEach(function (x) {
      b.box(x, 0.2, 3.55, 2, 5.6, 0.3, o.lit ? '#ffe2a0' : '#7a9ab8', { glow: g * 0.7 }); b.box(x + 0.7, 2.6, 3.72, 0.16, 1.3, 0.16, C.GOLD);
    });
    // the canopy, its lamps, and the words
    b.box(0, 6.6, 5, 15, 0.5, 5.4, o.trim); b.sign(o.text, 0, 7.1, 5, 14.6, 2.2, 5, '#fffaf0', '#c8202c', { glow: g * 0.8 });
    b.box(0, 9.3, 5, 15, 0.4, 5.4, o.trim);
    for (i = 0; i < 9; i++) {
      b.add('sph', -6.8 + i * 1.7, 6.5, 7.5, 0.44, 0.44, 0.44, '#fff3b0', { glow: g });
      b.add('sph', -6.8 + i * 1.7, 9.9, 7.5, 0.44, 0.44, 0.44, '#fff3b0', { glow: g });
    }
    // the fin with the name down it
    b.box(0, 9.7, 4.2, 3.4, 8, 1.4, '#3a2a6a'); b.box(0, 17.7, 4.2, 2.4, 0.9, 1.4, o.trim);
    for (i = 0; i < 6; i++) {
      b.box(-1.86, 10.3 + i * 1.25, 4.6, 0.4, 0.6, 0.8, '#ff5fa0', { glow: g });
      b.box(1.86, 10.3 + i * 1.25, 4.6, 0.4, 0.6, 0.8, '#52d8ff', { glow: g });
    }
    b.add('star', 0, 15.3, 4.95, 2.6, 2.5, 0.4, '#ffe27a', { glow: g });
    b.sign(o.name, 0, 10.4, 4.25, 3, 2.6, 1.4, '#3a2a6a', '#ffe27a', { glow: g * 0.6 });
    [-6.6, 6.6].forEach(function (x) {
      b.box(x, 1.6, 3.5, 2.2, 3.6, 0.3, C.GOLD); b.box(x, 1.8, 3.6, 1.8, 3.2, 0.3, x < 0 ? '#2f6fd4' : '#42a04b');
      b.add('star', x, 3.8, 3.8, 1.1, 1.05, 0.12, '#fff3c8');
    });
    // its name again, painted on the bricks at the back long ago
    backWall(b, -5.5, { door: [-3, 0.1], pipe: [7.4, 13] });
    b.push(0, 0, -5.5, 0, PI, 0); b.sign(o.name, 0, 7.4, 0, 13, 3.6, 0.1, shade(o.wall, -0.16), shade(o.wall, 0.3)); b.pop();
  });
  prop('fireStation', [16.4, 18.9, 12.1], 'building street town', { wall: '#c9503f', text: 'FIRE STATION', lit: 0 }, function (b, o) {
    b.box(0, 0, 0, 14, 11, 11, o.wall, BRICK); b.box(0, 11, 0, 14.6, 0.7, 11.6, C.CREAM); b.box(0, 0, 0.1, 14.3, 0.8, 11.3, '#8a8f9a');
    [-3.3, 3.3].forEach(function (x) {
      b.box(x, 0, 5.4, 5.8, 7.2, 0.5, C.CREAM);
      for (var i = 0; i < 5; i++) b.box(x, 0.1 + i * 1.34, 5.62, 5, 1.24, 0.4, i === 3 ? (o.lit ? C.WIN : C.GLASS) : '#e8e4da',
          { glow: i === 3 && o.lit ? 1 : 0 });
    });
    b.sign(o.text, 0, 8, 5.6, 10, 1.7, 0.4, C.CREAM, '#c8202c');
    b.box(6.6, 0, -2.6, 4.4, 16, 4.4, shade(o.wall, -0.08), BRICK); b.box(6.6, 16, -2.6, 5, 0.6, 5, C.CREAM);
    b.up('pk_pyr', 6.6, 16.5, -2.6, 5, 2.4, 5, '#56607a'); pane(b, 6.6, 12.4, -0.42, 1.9, 2.4, { lit: o.lit });
    b.add('sph', 0, 10.5, 5.8, 0.9, 0.9, 0.9, '#ff4a3a', { glow: 1 }); b.mark('light', 0, 10.5, 5.8, { col: '#ff4a3a' });
    backWall(b, -5.5, { rows: [7], w: 10, door: [1.2, 0.8], pipe: [6.5, 11], lit: o.lit });
  });
  prop('petrolStation', [18.5, 9.8, 12], 'building street road', { col: '#e8433a', text: 'FUEL', lit: 0 }, function (b, o) {
    b.box(0, 0, 0, 18, 0.3, 12, '#a8adb6'); b.box(-3.6, 0.3, -3.4, 10, 6.4, 4.6, C.WHITE); b.box(-3.6, 6.7, -3.4, 10.4, 0.6, 5, o.col);
    b.box(-5.2, 1.4, -1.1, 4.6, 3.6, 0.3, o.lit ? C.WIN : C.GLASS, { glow: o.lit ? 1 : 0 });
    b.box(-0.9, 0.3, -1.1, 2.4, 5.2, 0.3, o.lit ? C.WIN : C.DARKGLASS, { glow: o.lit ? 1 : 0 });
    b.box(1, 8.6, 1.6, 14.6, 1.2, 7.6, C.WHITE); b.box(1, 8.9, 1.6, 14.9, 0.6, 7.9, o.col);
    [-4, 6].forEach(function (x) { b.box(x, 0.3, 1.6, 0.7, 8.4, 0.7, C.WHITE); });
    [-1.6, 3.6].forEach(function (x) {
      b.box(x, 0.3, 1.6, 3, 0.4, 2, '#d8dce2'); b.box(x, 0.7, 1.6, 1.7, 3.6, 1.2, o.col); b.box(x, 2.9, 2.16, 1.3, 0.9, 0.2, '#23323e');
      b.add('cyl', x, 4.9, 1.6, 1.5, 0.5, 1.5, '#fff8e6', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0.1 });
      b.rod([x + 0.9, 3.2, 1.7], [x + 1.1, 1.6, 2.1], 0.16, C.INK); b.rod([x + 1.1, 1.6, 2.1], [x + 0.95, 2.6, 2.2], 0.16, C.INK);
    });
    b.box(-7.6, 0.3, 4.6, 0.6, 6, 0.6, C.STEEL); b.sign(o.text, -7.6, 6.3, 4.6, 3.8, 3, 0.7, o.col, '#ffffff');
    backWall(b, -5.7, { door: [3.2, 0.3] });
  });
  prop('diner', [16.9, 10, 11.5], 'building street road food', { col: '#e84a5a', text: 'DINER', lit: 1 }, function (b, o) {
    var g = o.lit ? 1 : 0, i;
    b.up('rbox', 0, 0, 0, 16.6, 7, 8.6, '#dfe6ee', { m: 'metal' });
    [0.6, 2, 6.2].forEach(function (y) { b.up('rbox', 0, y, 0, 16.9, 0.5, 8.9, o.col); });
    for (i = 0; i < 6; i++) { if (i === 3) continue; b.box(-6.4 + i * 2.55, 2.9, 4.3, 2.1, 2.8, 0.26, o.lit ? C.WIN : C.GLASS, { glow: g }); }
    b.box(1.25, 0.2, 4.4, 2.6, 5.8, 0.4, o.col); b.box(1.25, 2.4, 4.52, 1.7, 3, 0.4, o.lit ? C.WIN : C.GLASS, { glow: g });
    b.box(1.25, 0, 5.2, 3.2, 0.5, 1.5, '#b9c0ca');
    b.sign(o.text, 0, 7.4, 1, 9, 2.6, 0.7, '#2a2f5a', '#ff8ad0', { glow: g * 0.8 }); b.box(0, 6.9, 1, 9.6, 0.6, 1, '#dfe6ee');
    // the way in for potatoes, the flue, and the sign for whoever comes from behind
    b.push(0, 0, 0, 0, PI, 0); b.box(3, 0.2, 4.4, 2.6, 5.4, 0.4, '#8d95a3'); b.box(3, 3, 4.52, 1.6, 1.8, 0.4, o.lit ? C.WIN : C.GLASS, { glow: g });
    b.up('cyl', -4.4, 2.8, 4.6, 0.9, 6.2, 0.9, C.STEEL, { m: 'metal' }); b.up('cone', -4.4, 8.9, 4.6, 1.6, 0.8, 1.6, C.IRON);
    b.sign(o.text, 0, 7.55, -0.64, 8.7, 2.3, 0.1, '#2a2f5a', '#ff8ad0', { glow: g * 0.8 }); b.pop();
    b.add('star', 5.2, 8.7, 1.1, 2, 1.9, 0.4, '#ffe27a', { glow: g });
    [-7.2, 7.2].forEach(function (x) {
      b.up('pk_taper', x, 0, 5.4, 1.4, 1.1, 1.4, '#d0764a', { r: [PI, 0, 0] }); b.add('sph', x, 1.7, 5.4, 1.5, 1.5, 1.5, '#4fae4b');
    });
  });
  prop('church', [11.4, 26.7, 16.7], 'building town country landmark', { wall: any('#efe6d4', '#d9d4cc'), roof: any('#56708c', '#8a5a4a'), lit: 0 },
      function (b, o) {
    b.push(0, 0, -2.6, 0, HALF, 0); b.box(0, 0, 0, 11, 8, 9.6, o.wall); pitched(b, 7.9, 11, 5.6, 9.6, o.wall, o.roof, { over: 0.6, rows: 2 });
    b.pop();
    b.box(0, 0, 4, 5.6, 16, 5.6, shade(o.wall, 0.12)); b.box(0, 16, 4, 6.2, 0.6, 6.2, shade(o.wall, -0.15));
    b.up('pk_pyr', 0, 16.5, 4, 6, 8.4, 6, o.roof); b.box(0, 24.4, 4, 0.24, 2.3, 0.24, C.GOLD, { m: 'metal' });
    b.box(0, 25.5, 4, 1.3, 0.24, 0.24, C.GOLD, { m: 'metal' });
    door(b, 0, 0.3, 6.74, 2.8, 5.4, '#7a4c2c', { round: 1, glass: 0 });
    b.add('cyl', 0, 7.6, -8.08, 4, 0.3, 4, C.WHITE, { r: [HALF, 0, 0] });                        // a rose window over the altar
    b.add('cyl', 0, 7.6, -8.16, 3.4, 0.3, 3.4, o.lit ? C.WIN : '#e8707a', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0 });
    b.add('flower', 0, 7.6, -8.34, 3, 3, 0.16, o.lit ? '#ffb84a' : '#6fa6e8', { glow: o.lit ? 1 : 0, r: [0, PI, 0] });
    b.up('pk_portal', 0, 11.4, 6.74, 2.2, 3.2, 0.3, shade(o.wall, -0.4)); b.add('handbell', 0, 12.6, 6.7, 1.3, 1.4, 0.8, C.GOLD, { m: 'metal' });
    b.add('cyl', 0, 8.6, 6.78, 2.2, 0.26, 2.2, o.lit ? C.WIN : '#7f9ad0', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0 });
    [-1, 1].forEach(function (s) {
      [-5, -1.6].forEach(function (z) {
        b.push(s * 4.76, 2, z, 0, s * HALF, 0); b.up('pk_portal', 0, 0, 0, 1.7, 4.2, 0.24, C.WHITE);
        b.up('pk_portal', 0, 0.2, 0.07, 1.2, 3.7, 0.24, o.lit ? C.WIN : (z < -3 ? '#e8707a' : '#6fa6e8'), { glow: o.lit ? 1 : 0 }); b.pop();
      });
    });
  });
  prop('clockTower', [8.4, 36, 9], 'building town landmark', { wall: any('#e0c8a0', '#c98a6e', '#c8cdd6'), roof: any('#4f7f8c', '#6a4a7a'), lit: 0 },
      function (b, o) {
    b.box(0, 0, 0, 7, 26, 7, o.wall); b.box(0, 0, 0, 7.8, 1.4, 7.8, shade(o.wall, -0.25)); b.box(0, 17, 0, 7.5, 0.6, 7.5, shade(o.wall, 0.3));
    b.box(0, 26, 0, 8.4, 1, 8.4, shade(o.wall, 0.3));
    for (var i = 0; i < 4; i++) {
      b.push(0, 0, 0, 0, i * HALF, 0);
      b.add('cyl', 0, 21.7, 3.52, 6, 0.4, 6, shade(o.wall, -0.4), { r: [HALF, 0, 0] });
      b.add('disc', 0, 21.7, 3.7, 5.3, 5.3, 0.24, '#fff8e6', { dec: 'clockface', glow: o.lit ? 0.9 : 0 });
      if (i === 0) {
        b.mover('hour', 0, 21.7, 3.86, { spin: -0.02, axis: 'z' }, function () {
          b.add('box', 0.45, 0.4, 0, 0.3, 1.5, 0.08, C.INK, { r: [0, 0, -0.85] });
        });
        b.mover('minute', 0, 21.7, 3.94, { spin: -0.24, axis: 'z' }, function () { b.add('box', 0, 1, 0, 0.22, 2.2, 0.08, C.INK); });
      }
      else { b.add('box', 0.45, 22.1, 3.86, 0.3, 1.5, 0.08, C.INK, { r: [0, 0, -0.85] }); b.add('box', 0, 22.7, 3.94, 0.22, 2.2, 0.08, C.INK); }
      b.up('pk_portal', 0, 10, 3.48, 1.6, 4, 0.2, o.lit ? C.WIN : C.DARKGLASS, { glow: o.lit ? 1 : 0 });
      b.pop();
    }
    door(b, 0, 0.6, 3.6, 2.6, 5.2, '#7a4c2c', { round: 1, glass: 0 });
    b.up('pk_pyr', 0, 27, 0, 8, 7.6, 8, o.roof); b.up('cyl', 0, 34.2, 0, 0.24, 1.6, 0.24, C.GOLD, { m: 'metal' });
    b.add('sph', 0, 35.6, 0, 0.8, 0.8, 0.8, C.GOLD, { m: 'metal' });
  });

  // =============================================================== in the street
  prop('streetlamp', [1.5, 11.2, 3.8], 'street light town lopsided', { lit: 0, col: '#3d4a5c' }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 1.4, 1.1, 1.4, o.col); b.up('cyl', 0, 0.9, 0, 0.42, 9.6, 0.42, o.col); b.up('cyl', 0, 5, 0, 0.62, 0.3, 0.62, o.col);
    b.rod([0, 10.2, 0], [0, 11, 1.2], 0.3, o.col); b.rod([0, 11, 1.1], [0, 11, 2.4], 0.3, o.col);
    b.up('pk_taper', 0, 10.4, 2.3, 1.5, 0.6, 1.5, o.col);
    b.up('hemi', 0, 9.95, 2.3, 1.2, 0.5, 1.2, o.lit ? '#fff0b0' : '#f7f3e4', { r: [PI, 0, 0], glow: o.lit ? 1 : 0 });
    b.mark('light', 0, 10, 2.3, { col: '#ffe6a0' });
  });
  prop('lampPost', [2, 9.4, 2], 'street light town old park', { lit: 0, col: '#2f5a4c' }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 1.5, 1.2, 1.5, o.col); b.up('cyl', 0, 1.1, 0, 0.44, 5.6, 0.44, o.col);
    b.up('cyl', 0, 1.5, 0, 0.8, 0.3, 0.8, shade(o.col, 0.2)); b.box(0, 6, 0, 2, 0.24, 0.24, o.col);
    b.up('pk_taper', 0, 6.6, 0, 1.5, 1.7, 1.5, o.lit ? '#ffe9a6' : '#dbe9ee', { r: [PI, 0, 0], glow: o.lit ? 1 : 0 });
    for (var i = 0; i < 4; i++) b.rod([sin(i * HALF + 0.785) * 0.52, 6.6, cos(i * HALF + 0.785) * 0.52],
        [sin(i * HALF + 0.785) * 0.78, 8.3, cos(i * HALF + 0.785) * 0.78], 0.12, o.col);
    b.up('cone', 0, 8.25, 0, 2, 0.9, 2, o.col); b.up('sph', 0, 9, 0, 0.4, 0.4, 0.4, C.GOLD);
    b.mark('light', 0, 7.4, 0, { col: '#ffe6a0' });
  });
  prop('trafficLight', [1.9, 10, 1.6], 'street light road', { go: 0, lit: 1 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1, 0.4, 1, C.INK); b.up('cyl', 0, 0.3, 0, 0.4, 6.4, 0.4, '#5d6673'); b.box(0, 6, 0, 1.7, 4, 1, C.INK);
    b.box(0, 6.1, -0.1, 1.9, 3.8, 0.7, '#f7c832');
    [['#ff4438', 9.3], ['#ffb82e', 8], ['#4fe06a', 6.7]].forEach(function (q, i) {
      var on = o.lit && (o.go ? i === 2 : i === 0);
      b.add('cyl', 0, q[1], 0.46, 0.94, 0.2, 0.94, on ? q[0] : shade(q[0], -0.62), { r: [HALF, 0, 0], glow: on ? 1 : 0 });
      b.add('box', 0, q[1] + 0.54, 0.78, 1.1, 0.12, 0.6, C.INK);
    });
    b.box(0, 3.6, 0.3, 0.7, 1.1, 0.4, '#f7c832'); b.add('cyl', 0, 4, 0.54, 0.34, 0.1, 0.34, '#e8433a', { r: [HALF, 0, 0] });
  });
  prop('bench', [5.2, 3.4, 1.9], 'street park furniture outdoor', { col: '#b97a48' }, function (b, o) {
    [-2, 2].forEach(function (x) {
      b.box(x, 0, 0.5, 0.3, 1.6, 0.3, C.IRON); b.add('box', x, 1.7, -0.62, 0.3, 3.4, 0.3, C.IRON, { r: [-0.14, 0, 0] });
      b.box(x, 1.4, 0, 0.32, 0.26, 1.7, C.IRON); b.box(x, 2.3, 0.1, 0.34, 0.2, 1.4, C.IRON); b.box(x, 1.5, 0.62, 0.26, 0.9, 0.26, C.IRON);
    });
    [0.62, 0.08, -0.46].forEach(function (z) { b.box(0, 1.62, z, 5.2, 0.2, 0.46, o.col); });
    [2.35, 2.95].forEach(function (y) { b.box(0, y, -0.5 - (y - 2.35) * 0.14, 5.2, 0.46, 0.2, o.col, { r: [-0.14, 0, 0] }); });
    b.mark('seat', 0, 1.84, 0.1);
  });
  prop('picnicTable', [6.2, 3.2, 5.8], 'park furniture outdoor garden', { col: '#c08a54' }, function (b, o) {
    [-0.95, 0, 0.95].forEach(function (z) { b.box(0, 2.9, z, 6.2, 0.26, 0.88, o.col); });
    [-2.4, 2.4].forEach(function (z) { b.box(0, 1.7, z, 6.2, 0.26, 1, o.col); });
    [-2.2, 2.2].forEach(function (x) {
      b.rod([x, 0, 1.9], [x, 2.95, 0.4], 0.34, shade(o.col, -0.2), { t: 'box' });
      b.rod([x, 0, -1.9], [x, 2.95, -0.4], 0.34, shade(o.col, -0.2), { t: 'box' }); b.box(x, 1.44, 0, 0.36, 0.3, 5.6, shade(o.col, -0.2));
    });
    b.mark('top', 0, 3.16, 0); b.mark('seat', 0, 1.96, 2.4); b.mark('seat', 0, 1.96, -2.4);
  });
  prop('postBox', [2.2, 5.9, 2.2], 'street town post', { col: '#d8342c' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2.1, 0.7, 2.1, C.INK); b.up('cyl', 0, 0.6, 0, 1.8, 4.4, 1.8, o.col);
    b.up('cyl', 0, 4.9, 0, 2.2, 0.4, 2.2, shade(o.col, 0.1)); b.up('hemi', 0, 5.25, 0, 2, 0.6, 2, o.col);
    b.box(0, 4.2, 0.72, 1.1, 0.3, 0.4, C.INK); b.box(0, 2.5, 0.72, 1, 1.2, 0.42, '#fff8e6'); b.box(0, 3.3, 0.76, 0.8, 0.12, 0.42, C.INK);
    b.box(0, 2.9, 0.76, 0.8, 0.12, 0.42, '#8a8f9a');
  });
  prop('mailbox', [1.4, 4.8, 2.5], 'street country post home', { col: '#5a8ed0' }, function (b, o) {
    b.box(0, 0, 0, 0.4, 3.2, 0.4, C.WOOD); b.box(0, 3.1, 0, 1.3, 0.7, 2.4, o.col); b.add('cyl', 0, 3.8, 0, 1.3, 2.4, 1.3, o.col, { r: [HALF, 0, 0] });
    b.add('cyl', 0, 3.8, 1.2, 1.16, 0.14, 1.16, shade(o.col, 0.35), { r: [HALF, 0, 0] }); b.box(0, 3.15, 1.2, 1.16, 0.66, 0.14, shade(o.col, 0.35));
    b.box(0.72, 3.6, -0.3, 0.12, 1.1, 0.16, '#e8433a'); b.box(0.72, 4.3, 0, 0.12, 0.46, 0.7, '#e8433a');
  });
  prop('phoneBox', [3.7, 9, 3.7], 'street town landmark', { col: '#d2302a', lit: 1 }, function (b, o) {
    b.box(0, 0, 0, 3.7, 0.5, 3.7, shade(o.col, -0.3)); b.box(0, 0.5, 0, 2.9, 6.8, 2.9, o.lit ? '#ffeec0' : '#a9cbdc', { glow: o.lit ? 0.7 : 0 });
    b.box(0, 7.2, 0, 3.6, 1, 3.6, o.col); b.up('pk_pyr', 0, 8.2, 0, 3.5, 0.8, 3.5, o.col);
    for (var i = 0; i < 4; i++) {
      b.push(0, 0, 0, 0, i * HALF, 0); b.box(1.6, 0.5, 1.6, 0.46, 6.8, 0.46, o.col); b.box(0, 0.5, 1.5, 2.9, 1, 0.2, o.col);
      for (var j = 0; j < 4; j++) b.box(0, 2.6 + j * 1.18, 1.52, 2.9, 0.16, 0.16, o.col); b.box(-0.5, 1.4, 1.52, 0.14, 5.8, 0.14, o.col);
      b.box(0.5, 1.4, 1.52, 0.14, 5.8, 0.14, o.col);
      b.sign('PHONE', 0, 7.45, 1.8, 2.6, 0.55, 0.12, '#fff8e6', C.INK); b.pop();
    }
    b.mark('light', 0, 6.6, 0, { col: '#ffe6a0' });
  });
  prop('bin', [1.9, 3.2, 1.8], 'street park small', { col: '#3f8a5a' }, function (b, o) {
    b.up('pk_cup', 0, 0, 0, 1.8, 2.7, 1.8, o.col);
    [0.7, 1.7].forEach(function (y) { b.up('cyl', 0, y, 0, 1.56 + y * 0.12, 0.2, 1.56 + y * 0.12, shade(o.col, 0.3)); });
    b.up('pk_rock', 0.1, 2, 0, 1.2, 0.8, 1.2, '#f4f1e6'); b.up('cyl', -0.36, 2.2, 0.3, 0.36, 0.9, 0.36, '#e8433a', { r: [0.3, 0, 0.3] });
    b.add('pk_banana', 0.5, 2.8, 0.2, 1, 0.42, 0.26, '#ffd83d', { r: [0, 0.4, -0.4] });
  });
  prop('trashCan', [2.2, 3.6, 2.2], 'street town small', { col: '#a3adb8' }, function (b, o) {
    b.up('pk_taper', 0, 0, 0, 2.2, 2.7, 2.2, o.col, { r: [PI, 0, 0], m: 'metal' });
    b.up('cyl', 0, 2.66, 0, 2.2, 0.24, 2.2, shade(o.col, 0.25), { m: 'metal' });
    b.up('hemi', 0, 2.86, 0, 2, 0.5, 2, shade(o.col, 0.1), { m: 'metal' }); b.add('arch', 0, 3.4, 0, 0.8, 0.36, 0.2, shade(o.col, -0.3));
    [0.8, 1.7].forEach(function (y) { b.up('cyl', 0, y, 0, 2 + y * 0.03, 0.16, 2 + y * 0.03, shade(o.col, -0.15), { m: 'metal' }); });
  });
  prop('hydrant', [1.9, 3.2, 1.6], 'street town water small', { col: '#e8433a' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.6, 0.36, 1.6, shade(o.col, -0.2)); b.up('cyl', 0, 0.3, 0, 1.1, 2, 1.1, o.col);
    b.up('cyl', 0, 2.1, 0, 1.4, 0.26, 1.4, shade(o.col, 0.2)); b.up('hemi', 0, 2.34, 0, 1.2, 0.6, 1.2, o.col);
    b.up('hexprism', 0, 2.9, 0, 0.4, 0.3, 0.36, C.GOLD);
    b.add('cyl', 0, 1.5, 0, 0.7, 1.9, 0.7, shade(o.col, 0.2), { r: [0, 0, HALF] });
    b.add('cyl', 0, 1.4, 0.56, 0.8, 0.5, 0.8, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
    b.mark('water', 0, 1.4, 0.9);
  });
  prop('busStop', [7, 8.2, 3.6], 'street road town', { col: '#2f8fd0', text: 'BUS', lit: 0 }, function (b, o) {
    b.box(-0.8, 7, 0, 5.4, 0.36, 3.6, o.col); b.box(-0.8, 0.4, -1.5, 5, 6.6, 0.16, '#cfe8f6', { m: 'glass', a: 0.45 });
    b.box(-3.3, 0.4, -0.1, 0.16, 6.6, 2.6, '#cfe8f6', { m: 'glass', a: 0.45 });
    [[-3.3, -1.5], [1.7, -1.5], [-3.3, 1.3]].forEach(function (q) { b.box(q[0], 0, q[1], 0.26, 7.1, 0.26, C.STEEL); });
    b.box(-0.8, 1.6, -0.8, 4, 0.24, 1.1, o.col); b.box(-2.4, 0, -0.8, 0.26, 1.6, 0.8, C.STEEL); b.box(0.8, 0, -0.8, 0.26, 1.6, 0.8, C.STEEL);
    b.up('cyl', 2.7, 0, 0.6, 0.3, 7.4, 0.3, C.STEEL); b.sign(o.text, 2.7, 6.3, 0.6, 1.5, 1.9, 0.3, o.col, '#ffffff');
    b.box(2.7, 3.3, 0.6, 1, 1.5, 0.3, '#fff8e6', { dec: 'pk_text', glow: o.lit ? 0.6 : 0 });
    b.box(-0.8, 6.86, 0.3, 3.8, 0.2, 0.5, C.LAMP, { glow: o.lit ? 1 : 0 }); if (o.lit) b.mark('light', -0.8, 6.6, 0.3, { col: C.LAMP });
    b.mark('seat', -0.8, 1.86, -0.7);
  });
  prop('zebraCrossing', [12, 0.2, 7], 'street road flat', { w: 12, d: 7 }, function (b, o) {
    b.box(0, 0, 0, o.w, 0.1, o.d, '#4b505b'); var n = max(2, Math.round(o.w / 2));
    for (var i = 0; i < n; i++) b.box(-o.w / 2 + (i + 0.5) * o.w / n, 0.06, 0, o.w / n * 0.52, 0.1, o.d * 0.94, '#f7f7f3');
  });
  prop('road', [16, 0.6, 24], 'street road flat', { len: 24, w: 11, col: '#565c68', line: '#fff6d2', kerb: '#c3c7ce' }, function (b, o) {
    b.box(0, 0, 0, o.w, 0.12, o.len, o.col); var n = max(1, Math.round(o.len / 6));
    if (o.line) for (var i = 0; i < n; i++) b.box(0, 0.08, -o.len / 2 + (i + 0.5) * o.len / n, 0.42, 0.09, o.len / n * 0.52, o.line);
    if (o.kerb) [-1, 1].forEach(function (s) {
      b.box(s * (o.w / 2 + 1.25), 0, 0, 2.5, 0.5, o.len, o.kerb, { st: 1 });
      b.box(s * (o.w / 2 + 0.1), 0, 0, 0.42, 0.58, o.len - 0.08, shade(o.kerb, 0.4));
    });
  });
  prop('cone', [1.7, 2.7, 1.7], 'street road small', { col: '#ff7a2a' }, function (b, o) {
    b.box(0, 0, 0, 1.7, 0.24, 1.7, shade(o.col, -0.12)); b.up('cone', 0, 0.2, 0, 1.2, 2.5, 1.2, o.col);
    b.up('pk_taper', 0, 0.95, 0, 0.98, 0.55, 0.98, '#ffffff');
  });
  prop('barricade', [6, 3.4, 1.7], 'street road wood', { col: '#ff8a2a', lit: 1 }, function (b, o) {
    [-2.3, 2.3].forEach(function (x) {
      b.rod([x, 0, 0.7], [x, 2.8, 0], 0.28, C.PALEWOOD, { t: 'box' }); b.rod([x, 0, -0.7], [x, 2.8, 0], 0.28, C.PALEWOOD, { t: 'box' });
      b.add('sph', x, 3.1, 0, 0.6, 0.6, 0.5, '#ffb02e', { glow: o.lit ? 1 : 0 });
    });
    b.box(0, 2.1, 0.26, 6, 0.75, 0.2, o.col, { dec: 'candy' }); b.box(0, 1.1, 0.5, 6, 0.6, 0.2, o.col, { dec: 'candy' });
  });
  prop('roadworks', [8.4, 5.7, 5.9], 'street road', {}, function (b, o, r) {
    b.up('cyl', 0.4, 0, 0, 3.6, 0.08, 3, '#2a2320');
    for (var i = 0; i < 9; i++) {
      var a = i * 0.7; b.up('pk_rock', 0.4 + sin(a) * 2, 0, cos(a) * 1.7, 0.9, 0.5 + r() * 0.3, 0.9, i % 2 ? '#6a5a4c' : '#565c68');
    }
    b.put('barricade', 0.4, 0, 2.5, { k: 0.8 }); b.put('cone', -2.6, 0, 1.7); b.put('cone', 3.4, 0, 1, { rz: 0 });
    b.up('pk_mound', -2.4, 0, -1.4, 3, 1.6, 2.6, '#7a5a40'); b.rod([-2.4, 0.9, -1.4], [-1.6, 4.4, -1.8], 0.2, C.PALEWOOD);
    b.add('box', -1.55, 4.5, -1.82, 0.7, 0.16, 0.16, C.INK);
    b.up('cyl', 3.2, 0, -1.6, 0.2, 3.4, 0.2, C.STEEL); b.push(3.2, 4.3, -1.6);
    b.add('box', 0, 0, 0, 1.9, 1.9, 0.16, '#ffb02e', { r: [0, 0, PI / 4] }); b.add('box', 0, 0, 0.05, 1.66, 1.66, 0.16, C.INK, { r: [0, 0, PI / 4] });
    b.add('box', 0, 0, 0.09, 1.56, 1.56, 0.16, '#ffb02e', { r: [0, 0, PI / 4] }); b.add('sph', -0.1, 0.62, 0.18, 0.36, 0.36, 0.1, C.INK);
    b.rod([-0.1, 0.4, 0.2], [0.05, -0.2, 0.2], 0.24, C.INK); b.rod([0.05, -0.2, 0.2], [-0.24, -0.72, 0.2], 0.16, C.INK);
    b.rod([0.05, -0.2, 0.2], [0.34, -0.72, 0.2], 0.16, C.INK); b.rod([-0.05, 0.3, 0.2], [0.55, 0, 0.2], 0.13, C.INK); b.pop();
  });
  prop('roadSign', [2.6, 7.3, 0.9], 'street road sign', { text: 'SLOW', col: '#e8433a', shape: 'round' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 0.9, 0.24, 0.9, '#8a8f9a'); b.up('cyl', 0, 0.1, -0.05, 0.28, 5.8, 0.28, C.STEEL);
    if (o.shape === 'round') {
      b.add('cyl', 0, 6, 0.04, 2.5, 0.1, 2.5, '#8a8f9a', { r: [HALF, 0, 0] }); b.add('cyl', 0, 6, 0.12, 2.6, 0.18, 2.6, o.col, { r: [HALF, 0, 0] });
      b.add('cyl', 0, 6, 0.18, 2.1, 0.18, 2.1, '#ffffff', { r: [HALF, 0, 0] });
      b.add('box', 0, 6, 0.24, 1.7, 0.7, 0.14, '#ffffff', { dec: K.sign(o.text, '#ffffff', C.INK, 1.7 / 0.7) });
    }
    else { b.box(0, 5.1, 0.12, 2.6, 1.8, 0.18, '#ffffff'); b.sign(o.text, 0, 5.22, 0.18, 2.36, 1.56, 0.18, o.col, '#ffffff'); }
  });
  prop('signpost', [5.3, 8, 1.4], 'street country sign wood', { a: 'HERE', b: 'THERE', c: 'ELSEWHERE' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 0.5, 7.4, 0.5, C.WOOD); b.up('sph', 0, 7.2, 0, 0.8, 0.8, 0.8, C.GOLD); b.up('hemi', 0, 0, 0, 1.4, 0.4, 1.4, '#5cb84c');
    [[o.a, 6, 1, '#fff3d2', 0.06], [o.b, 4.9, -1, '#ffe1a6', -0.05], [o.c, 3.8, 1, '#fff3d2', 0.03]].forEach(function (q) {
      if (!q[0]) return;
      b.push(0, q[1], 0.3, 0, 0, q[4]); b.sign(q[0], q[2] * 0.7, -0.4, 0, 3, 0.86, 0.24, q[3], '#5a3a22');
      b.add('box', q[2] * 2.2, 0.03, 0, 0.61, 0.61, 0.18, q[3], { r: [0, 0, PI / 4] }); b.pop();
    });
  });
  prop('billboard', [14.6, 14.4, 4.3], 'street road sign', { text: 'BLOCKHAVEN', bg: '#2f6fd4', fg: '#ffffff', lit: 0 }, function (b, o) {
    [-4.5, 4.5].forEach(function (x) { b.box(x, 0, -0.5, 0.7, 9, 0.7, C.IRON); b.rod([x, 0, -2], [x, 6, -0.6], 0.4, C.IRON, { t: 'box' }); });
    b.box(0, 8, 0, 14.6, 6.4, 0.5, '#d8dce4'); b.sign(o.text, 0, 8.3, 0.12, 14, 5.8, 0.5, o.bg, o.fg, { glow: o.lit ? 0.7 : 0 });
    b.box(0, 7.6, 0.7, 14.6, 0.24, 1.6, C.IRON);
    [-4.6, 0, 4.6].forEach(function (x) {
      b.rod([x, 7.7, 1.4], [x, 8.3, 1.8], 0.16, C.IRON);
      b.add('sph', x, 8.4, 1.8, 0.7, 0.5, 0.6, o.lit ? '#fff3c0' : '#e8ecf0', { glow: o.lit ? 1 : 0 });
    });
  });
  prop('fence', [8, 3.1, 0.4], 'street garden wall wood', { len: 8, h: 3, col: '#fbf7ee' }, function (b, o) {
    var n = max(2, Math.round(o.len / 1)), i, x;
    for (i = 0; i < n; i++) {
      x = -o.len / 2 + (i + 0.5) * o.len / n; b.box(x, 0, 0.1, 0.56, o.h - 0.3, 0.2, o.col);
      b.up('pk_pyr', x, o.h - 0.32, 0.1, 0.56, 0.42, 0.2, o.col);
    }
    b.box(0, o.h * 0.24, -0.06, o.len, 0.36, 0.2, shade(o.col, -0.08)); b.box(0, o.h * 0.64, -0.06, o.len, 0.36, 0.2, shade(o.col, -0.08));
  });
  prop('ranchFence', [8, 3, 0.6], 'country farm wall wood', { len: 8, col: '#a8703e' }, function (b, o) {
    var n = max(1, Math.round(o.len / 4));
    for (var i = 0; i <= n; i++) b.box(-o.len / 2 + 0.3 + i * (o.len - 0.6) / n, 0, 0, 0.6, 3, 0.6, shade(o.col, -0.12));
    [0.8, 1.75, 2.4].forEach(function (y, i) { if (i < 2) b.box(0, y, 0.2, o.len - 0.2, 0.44, 0.24, i ? o.col : shade(o.col, 0.08)); });
  });
  prop('ironFence', [8.1, 4.2, 0.4], 'street park spooky wall', { len: 8, col: '#3a4152' }, function (b, o) {
    var n = max(2, Math.round(o.len / 0.9));
    for (var i = 0; i <= n; i++) {
      var x = -o.len / 2 + 0.15 + i * (o.len - 0.3) / n; b.up('cyl', x, 0, 0, 0.2, 3.5, 0.2, o.col); b.up('cone', x, 3.45, 0, 0.42, 0.7, 0.42, o.col);
    }
    b.box(0, 0.5, 0, o.len, 0.22, 0.26, o.col); b.box(0, 3, 0, o.len, 0.22, 0.26, o.col);
  });
  prop('wall', [10.3, 4, 1.8], 'wall street garden brick', { len: 10, h: 3.6, col: '#c4705a', cap: '#e6ddcc' }, function (b, o) {
    b.box(0, 0, 0, o.len, o.h, 1.3, o.col, BRICK); b.box(0, o.h, 0, o.len + 0.3, 0.42, 1.8, o.cap);
    b.box(0, 0, 0, o.len + 0.06, 0.5, 1.5, shade(o.col, -0.25));
  });
  prop('stoneWall', [9, 3.2, 1.8], 'wall country farm stone', { len: 9, col: '#a3a19a' }, function (b, o, r) {
    for (var row = 0; row < 3; row++) {
      var n = max(2, Math.round(o.len / 1.9)), w = o.len / n;
      for (var i = 0; i < n + row % 2; i++) {
        var ww = row % 2 && (i === 0 || i === n) ? w / 2 : w, x = -o.len / 2
            + (row % 2 ? (i === 0 ? w / 4 : (i === n ? o.len - w / 4 : i * w)) : (i + 0.5) * w);
        b.box(x, row * 0.94, (r() - 0.5) * 0.14, ww - 0.06, 0.98, 1.4 + r() * 0.3, shade(o.col, r.range(-0.12, 0.1)), { t: 'rbox' });
      }
    }
    b.box(0, 2.76, 0, o.len, 0.4, 1.5, shade(o.col, 0.12), { t: 'rbox' });
  });
  prop('powerPole', [6.2, 15, 1], 'street road country', {}, function (b) {
    b.up('cyl', 0, 0, 0, 0.7, 15, 0.7, '#8a6442'); b.box(0, 13.2, 0, 6.2, 0.44, 0.44, '#7a5638'); b.box(0, 11.6, 0, 4.4, 0.4, 0.4, '#7a5638');
    [-2.8, -1, 1, 2.8].forEach(function (x) { b.up('cyl', x, 13.6, 0, 0.36, 0.6, 0.36, '#cfe8e0'); });
    b.up('cyl', 0.7, 9.4, 0, 1, 1.9, 1, C.STEEL, { m: 'metal' }); b.mark('wire', -2.8, 14.1, 0); b.mark('wire', 2.8, 14.1, 0);
  });
  prop('fountain', [11, 9.3, 11], 'street park water landmark', { col: '#d8d2c4', water: '#5cc0f2' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 11, 0.6, 11, shade(o.col, -0.12)); b.up('ring', 0, 0.5, 0, 10.4, 1.6, 10.4, o.col);
    b.up('cyl', 0, 0.5, 0, 9, 1.1, 9, o.water, { m: 'glass' });
    b.up('pk_flute', 0, 0.6, 0, 1.6, 3.4, 1.6, o.col); b.up('bowl', 0, 3.7, 0, 5.4, 1.5, 5.4, o.col);
    b.up('cyl', 0, 4.6, 0, 4.7, 0.4, 4.7, o.water, { m: 'glass' }); b.up('pk_flute', 0, 4.4, 0, 0.9, 2, 0.9, o.col);
    b.up('bowl', 0, 6.3, 0, 2.6, 0.9, 2.6, o.col); b.up('cyl', 0, 6.86, 0, 2.2, 0.26, 2.2, o.water);
    b.up('teardrop', 0, 6.9, 0, 0.8, 2.4, 0.8, shade(o.water, 0.55));
    for (var i = 0; i < 8; i++) {
      var a = i * PI / 4; b.rod([sin(a) * 2.3, 4.9, cos(a) * 2.3], [sin(a) * 3.2, 1.5, cos(a) * 3.2], 0.3, shade(o.water, 0.45));
      b.up('sph', sin(a) * 3.25, 1.35, cos(a) * 3.25, 0.9, 0.5, 0.9, '#f4fbff');
    }
    b.mark('water', 0, 8.6, 0);
  });
  prop('stoneBridge', [9.7, 7.2, 24], 'street country water stone', { col: '#b5aca0', w: 9, len: 24 }, function (b, o) {
    var w = o.w, L = o.len, i;
    b.push(0, 0, 0, 0, HALF, 0); b.up('pk_arch', 0, 0, 0, L * 0.62, 5, w, o.col); b.pop();
    [-1, 1].forEach(function (s) { b.up('wedge', 0, 0, s * L * 0.405, w, 5, L * 0.19, o.col, { r: [0, s > 0 ? 0 : PI, 0] }); });
    b.box(0, 5, 0, w - 0.4, 0.2, L * 0.62, '#d9c9a8');
    [-1, 1].forEach(function (s) {
      b.box(s * (w / 2 - 0.3), 5, 0, 0.9, 1.6, L * 0.62, shade(o.col, 0.1));
      b.box(s * (w / 2 - 0.3), 6.55, 0, 1.2, 0.36, L * 0.62 + 0.3, shade(o.col, 0.25));
      for (i = -1; i < 2; i += 2) b.box(s * (w / 2 - 0.3), 4.8, i * L * 0.31, 1.3, 2.4, 1.3, shade(o.col, -0.08));
    });
    b.mark('top', 0, 5.2, 0);
  });
  prop('footbridge', [5.8, 5.5, 16.6], 'garden water wood', { col: '#d8483a' }, function (b, o) {
    var n = 9, i, a, y, z, last = null;
    for (i = 0; i < n; i++) {
      a = -0.62 + 1.24 * (i + 0.5) / n; z = sin(a) * 14; y = (cos(a) - cos(0.62)) * 14 - 0.13;
      b.add('box', 0, y + 0.3, z, i % 2 ? 5.5 : 5.6, 0.36, 2.06, i % 2 ? '#c9945a' : '#d9a868', { r: [a, 0, 0] });
      [-1, 1].forEach(function (s) {
        if (i % 2 === 0) {
          b.box(s * 2.7, y + 0.3, z, 0.4, 2.7, 0.4, o.col);
          if (last) b.rod([s * 2.7, last[0] + 2.8, last[1]], [s * 2.7, y + 2.8, z], 0.42, o.col, { t: 'box' });
        }
      });
      if (i % 2 === 0) last = [y, z]; }
    b.mark('top', 0, 2.95, 0);
  });
  prop('manhole', [2.6, 0.2, 2.6], 'street road flat small', { col: '#6d7482' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2.6, 0.1, 2.6, shade(o.col, -0.25)); b.up('cyl', 0, 0.03, 0, 2.2, 0.12, 2.2, o.col, { m: 'metal' });
    [-0.6, 0, 0.6].forEach(function (x) { b.box(x, 0.08, 0, 0.2, 0.1, 1.5, shade(o.col, -0.25)); });
  });
  prop('planter', [4.5, 3.1, 2], 'street garden plant', { col: '#c9875a', cols: ['#ff6f9c', '#ffd23f', '#ffffff'] }, function (b, o) {
    b.box(0, 0, 0, 4.2, 1.6, 1.8, o.col); b.box(0, 1.5, 0, 4.4, 0.3, 2, shade(o.col, 0.2));
    [-1.4, 0, 1.4].forEach(function (x, i) {
      b.add('sph', x, 2.2, 0, 1.7, 1.3, 1.6, i % 2 ? '#5cb84c' : '#4aa84e');
      b.add('sph', x - 0.4, 2.7, 0.5, 0.56, 0.5, 0.56, o.cols[i % o.cols.length] || '#ffffff');
      b.add('sph', x + 0.4, 2.8, 0.1, 0.56, 0.5, 0.56, o.cols[(i + 1) % o.cols.length] || '#ffffff');
    });
  });
  prop('newsstand', [6.8, 8.1, 5.3], 'street town shop', { text: 'NEWS', col: '#2f8f7a', lit: 0 }, function (b, o) {
    b.box(0, 0, -0.6, 6, 6.6, 3.4, o.col); b.box(0, 2.9, 1.06, 4.8, 2.6, 0.3, o.lit ? C.WIN : '#24403c', { glow: o.lit ? 0.8 : 0 });
    b.box(0, 2.6, 1.7, 5.6, 0.3, 1.5, C.PALEWOOD);
    b.add('box', 0, 6.3, 1.7, 6.8, 0.24, 2.6, '#fff3dc', { r: [0.34, 0, 0], dec: 'xm_parachute', dw: 1 }).c = '#e8433a';
    b.sign(o.text, 0, 6.6, -0.4, 5.6, 1.5, 2.2, '#fff3dc', '#c8202c');
    for (var i = 0; i < 5; i++) b.box(-2.1 + i * 1.05, 2.9, 1.9, 0.86, 0.14 + (i % 3) * 0.12, 1,
        ['#f7f7f3', '#ffd76a', '#ff9ec7', '#a9d3e8', '#f7f7f3'][i], { dec: null });
    [-2, 0, 2].forEach(function (x, i) { b.box(x, 0.7, 1.14, 1.5, 1.7, 0.16, ['#e8433a', '#2f6fd4', '#f7c832'][i], { r: [-0.1, 0, 0] }); });
    b.push(0, 0, -2.3, 0, PI, 0); b.box(0, 0.8, 0, 4, 5, 0.12, '#fff8ea', { dec: 'pk_text' }); b.pop();                     // today's front page
  });
  prop('foodCart', [6, 8.8, 6], 'street food fair small', { text: 'HOT DOGS', col: '#e8433a' }, function (b, o) {
    b.box(0, 1.6, 0, 5, 2.4, 2.8, o.col); b.box(0, 3.9, 0, 5.4, 0.3, 3.2, '#e8ecf2', { m: 'metal' });
    b.sign(o.text, 0, 2, 1.36, 4, 1.4, 0.2, '#fff3dc', '#c8202c'); b.push(0, 0, 0, 0, HALF, 0);
    b.wheel(1.5, 1.2, 1.2, 2.4, 0.3, { spokes: 1, col: C.INK, hub: C.GOLD });
    b.wheel(-1.5, 1.2, 1.2, 2.4, 0.3, { spokes: 1, col: C.INK, hub: C.GOLD }); b.pop();
    b.box(2.1, 0, 0, 0.24, 1.7, 0.24, C.STEEL); b.up('cyl', 0, 4.1, -0.6, 0.24, 3.4, 0.24, C.STEEL);
    b.up('cone', 0, 7.2, -0.6, 6, 1.6, 6, o.col, { dec: 'xm_parachute', dw: 1 });
    [-1.6, -0.5].forEach(function (x) {
      b.up('cyl', x, 4.1, 0.4, 0.44, 0.9, 0.44, x < -1 ? '#e8433a' : '#f7c832');
      b.up('cone', x, 5, 0.4, 0.3, 0.4, 0.3, x < -1 ? '#e8433a' : '#f7c832');
    });
    b.add('pk_pill', 1.2, 4.5, 0.5, 0.7, 1.9, 0.7, '#e0a45a', { r: [0, 0, HALF] });
    b.add('pk_pill', 1.2, 4.72, 0.5, 0.46, 2.3, 0.46, '#c8503a', { r: [0, 0, HALF] });
    b.mark('steam', 1.2, 5, 0.5);
  });
  prop('cafeTable', [6.4, 8.3, 6.4], 'street food furniture garden', { col: '#e8433a', parasol: 1 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.6, 0.24, 1.6, C.IRON); b.up('cyl', 0, 0.2, 0, 0.26, o.parasol ? 7.2 : 2.6, 0.26, '#f2efe8');
    b.up('cyl', 0, 2.7, 0, 3.4, 0.24, 3.4, '#fdfbf4');
    if (o.parasol) {
      b.up('cone', 0, 6.3, 0, 6.4, 1.8, 6.4, o.col, { dec: 'xm_parachute', dw: 1 }); b.up('sph', 0, 7.9, 0, 0.44, 0.44, 0.44, '#f2efe8');
    }
    [-1, 1].forEach(function (s) {
      b.push(s * 2.4, 0, 0, 0, -s * HALF, 0); b.up('cyl', 0, 1.6, 0, 1.4, 0.2, 1.4, o.col); b.legs(1.1, 1.1, 1.6, 0.14, C.IRON);
      b.add('arch', 0, 2.7, -0.62, 1.3, 2.4, 0.2, C.IRON); b.pop(); b.mark('seat', s * 2.4, 1.8, 0);
    });
    b.up('pk_cup', 0.6, 2.92, 0.5, 0.6, 0.5, 0.6, '#ffffff'); b.up('cyl', -0.6, 2.92, 0.2, 1, 0.08, 1, '#ffffff');
    b.up('pk_soft', -0.6, 2.96, 0.2, 0.6, 0.4, 0.5, '#d98a4a'); b.mark('top', 0, 2.94, 0);
  });
  prop('stall', [8.4, 7.8, 5.6], 'street fair shop food', { col: any('#e8433a', '#2f8fd0', '#42a04b', '#f28a2a'),
      goods: any('fruit', 'flowers', 'bread', 'toys') }, function (b, o, r) {
    var G = { fruit: ['#e8433a', '#ffb02e', '#8fca45', '#7f4fd0'], flowers: ['#ff7fae', '#ffffff', '#ffd23f', '#b58cff'],
        bread: ['#d9954a', '#e8b86a', '#c98545', '#e0a45a'], toys: ['#52b6ea', '#ffd23f', '#f47bb0', '#42a04b'] }[o.goods] || ['#e8433a', '#ffb02e',
        '#8fca45', '#7f4fd0'], i, j;
    b.box(0, 0, 0, 7, 2.6, 3, C.WOOD, { dec: 'planks', dw: 1 });
    [[-3.6, -1.7], [3.6, -1.7], [-3.6, 1.7], [3.6, 1.7]].forEach(function (q) {
      b.box(q[0], 0, q[1], 0.36, q[1] < 0 ? 7.6 : 6.6, 0.36, C.PALEWOOD);
    });
    b.add('box', 0, 7.1, 0.2, 8.4, 0.26, 5.6, o.col, { r: [0.22, 0, 0], dec: 'xm_parachute', dw: 1 });
    b.box(0, 5.55, 2.9, 8.4, 0.9, 0.2, o.col, { dec: 'xm_parachute', dw: 1 });
    for (i = 0; i < 4; i++) {
      b.push(-2.55 + i * 1.7, 2.6, 0.3, 0.3, 0, 0); b.box(0, -0.1, 0, 1.5, 0.7, 2.2, C.PALEWOOD);
      for (j = 0; j < 5; j++) b.add(o.goods === 'bread' ? 'pk_soft' : 'sph', (j % 2 - 0.5) * 0.66 + (j === 4 ? 0.33 : 0), 0.72 + (j === 4 ? 0.16 : 0),
          (j >> 1) * 0.72 - 0.7 + (j === 4 ? 0.04 : 0), 0.7, 0.66, 0.7, G[(i + (o.goods === 'fruit' ? 0 : j)) % 4]);
      b.pop();
    }
    void r;
  });
  prop('statue', [4.5, 12.6, 4.4], 'street park stone landmark dig', { col: '#c9ced6', base: '#a8a29a', kind: any('hero', 'thinker', 'waver') },
      function (b, o) {
    b.box(0, 0, 0, 4.4, 0.7, 4.4, shade(o.base, -0.12)); b.box(0, 0.7, 0, 3.4, 4.4, 3.4, o.base); b.box(0, 5.1, 0, 4, 0.5, 4, shade(o.base, 0.14));
    b.box(0, 2.2, 1.66, 2.2, 1.4, 0.2, C.GOLD, { m: 'metal' });
    figure(b, 5.6, o.col, o.kind); b.mark('top', 0, 5.6, 0);
  });
  /* somebody blocky, in stone (or gold) */
  function figure(b, y, c, kind) {
    b.push(0, y, 0); b.box(-0.54, 0, 0, 0.96, 2.1, 1, c, { t: 'rbox' }); b.box(0.54, 0, kind === 'hero' ? 0.4 : 0, 0.96, 2.1, 1, c, { t: 'rbox' });
    b.box(0, 2, 0, 2, 2, 1.06, shade(c, 0.06), { t: 'rbox' }); b.box(0, 3.94, 0, 1.46, 1.36, 1.4, c, { t: 'pk_plump' });
    if (kind === 'waver') {
      b.rod([1.3, 3.8, 0], [1.9, 5.6, 0.1], 0.8, c, { t: 'rbox' }); b.rod([-1.4, 3.9, 0], [-1.5, 2, 0], 0.8, c, { t: 'rbox' });
    }
    else if (kind === 'thinker') {
      b.rod([1.3, 3.7, 0.2], [0.6, 3, 1.1], 0.78, c, { t: 'rbox' }); b.rod([-1.3, 3.8, 0.1], [-0.4, 4.05, 1.1], 0.74, c, { t: 'rbox' });
    }
    else {
      b.rod([1.3, 3.8, 0.1], [1.5, 5.7, 0.8], 0.8, c, { t: 'rbox' }); b.rod([1.5, 5.2, 0.75], [1.7, 7, 1.1], 0.26, C.GOLD, { t: 'box', d: 0.12 });
      b.rod([-1.3, 3.8, 0], [-1.7, 2.3, 0.4], 0.8, c, { t: 'rbox' }); b.add('cape', 0, 2.7, -0.75, 2.4, 3.4, 0.6, shade(c, -0.12));
    }
    b.pop();
  }
  K.figure = figure;

  // ---- a place to play
  prop('swings', [9.8, 9, 4.8], 'park play garden', { col: '#e8433a' }, function (b, o) {
    [-4.6, 4.6].forEach(function (x) {
      b.rod([x, 0, 2.2], [x, 8.8, 0], 0.44, o.col); b.rod([x, 0, -2.2], [x, 8.8, 0], 0.44, o.col); b.rod([x, 3.4, 1.35], [x, 3.4, -1.35], 0.3, o.col);
    });
    b.add('cyl', 0, 8.7, 0, 0.5, 9.8, 0.5, shade(o.col, 0.15), { r: [0, 0, HALF] });
    [-2, 2].forEach(function (x, i) {
      b.mover('swing', x, 8.6, 0, { swing: 0.5, rate: 0.36, phase: i * 2, axis: 'x' }, function () {
        b.rod([-0.8, 0, 0], [-0.8, -6.3, 0], 0.1, C.STEEL); b.rod([0.8, 0, 0], [0.8, -6.3, 0], 0.1, C.STEEL);
        b.box(0, -6.5, 0, 2, 0.26, 0.9, i ? '#2f8fd0' : '#ffd23f'); b.mark('seat', 0, -6.2, 0);
      });
    });
  });
  prop('slide', [3.4, 8, 10.5], 'park play garden', { col: '#ffd23f', col2: '#2f8fd0' }, function (b, o) {
    b.box(0, 5.4, -3.6, 3.2, 0.36, 2.6, o.col2);
    [[-1.5, -4.8], [1.5, -4.8], [-1.5, -2.5], [1.5, -2.5]].forEach(function (q) { b.box(q[0], 0, q[1], 0.32, 8, 0.32, o.col2); });
    [-1.5, 1.5].forEach(function (x) { b.box(x, 7.6, -3.65, 0.4, 0.44, 2.8, C.RED); });
    b.rod([0, 5.55, -2.4], [0, 1, 3.6], 2.6, o.col, { t: 'box', d: 0.24 }); b.rod([0, 1, 3.5], [0, 0.8, 5.4], 2.6, o.col, { t: 'box', d: 0.24 });
    [-1.4, 1.4].forEach(function (x) {
      b.rod([x, 5.95, -2.4], [x, 1.35, 3.6], 0.26, shade(o.col, -0.12), { t: 'box', d: 0.9 });
      b.rod([x, 1.3, 3.4], [x, 1.1, 5.4], 0.26, shade(o.col, -0.12), { t: 'box', d: 0.7 });
    });
    b.box(0, 0, 4.7, 1.2, 0.8, 0.5, o.col2); for (var i = 0; i < 6; i++) b.box(0, 0.7 + i * 0.86, -4.8, 2.8, 0.22, 0.2, C.PALEWOOD);
    b.mark('top', 0, 5.76, -3.6);
  });
  prop('seesaw', [2, 3.5, 11.8], 'park play garden', { col: '#42a04b' }, function (b, o) {
    b.up('pk_gable', 0, 0, 0, 2, 1.8, 2.2, '#8a8f9a');
    b.mover('plank', 0, 1.8, 0, { swing: 0.16, rate: 0.4, axis: 'x' }, function () {
      b.box(0, -0.05, 0, 1.4, 0.36, 11.8, o.col);
      [-1, 1].forEach(function (s) {
        b.box(0, 0.3, s * 5, 1.5, 0.16, 1.4, s > 0 ? '#e8433a' : '#ffd23f'); b.box(0, 0.3, s * 3.8, 0.2, 1.2, 0.2, C.STEEL);
        b.box(0, 1.4, s * 3.8, 1.5, 0.26, 0.26, C.INK); b.mark('seat', 0, 0.46, s * 5);
      });
    });
  });
  prop('sandpit', [8, 3.4, 8], 'park play garden beach', { col: '#f0d68c' }, function (b, o) {
    [0, 1, 2, 3].forEach(function (i) {
      b.push(0, 0, 0, 0, i * HALF, 0); b.box(-0.25, 0, 3.75, 7.5, 0.8, 0.5, ['#e8433a', '#2f8fd0', '#ffd23f', '#42a04b'][i]); b.pop();
    });
    b.box(0, 0, 0, 7.1, 0.5, 7.1, o.col); b.up('pk_mound', -1.6, 0.45, -1.2, 3, 0.9, 3, shade(o.col, 0.1));
    b.put('sandcastle', 1.4, 0.45, -1.2, { k: 0.5 }); b.up('pk_taper', 1.6, 0.45, 2, 1, 0.9, 1, '#e8433a', { r: [PI, 0, 0] });
    b.rod([-1.2, 0.5, 1.8], [-0.2, 1.7, 1.6], 0.16, '#2f8fd0'); b.add('box', -1.3, 0.55, 1.82, 0.5, 0.12, 0.7, '#2f8fd0', { r: [0.6, 0.6, 0] });
  });
  prop('roundabout', [8, 3.3, 8], 'park play garden', { cols: ['#e8433a', '#ffd23f', '#2f8fd0', '#42a04b'] }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.4, 0.5, 1.4, C.IRON);
    b.mover('platter', 0, 0.4, 0, { spin: 0.8 }, function () {
      b.up('cyl', 0, 0, 0, 8, 0.4, 8, '#dfe4ea', { st: 1 }); b.up('cyl', 0, 0.36, 0, 1.6, 0.3, 1.6, C.IRON);
      for (var i = 0; i < 4; i++) {
        var a = i * HALF, c = o.cols[i % o.cols.length] || '#e8433a';
        b.rod([sin(a) * 0.5, 0.4, cos(a) * 0.5], [sin(a) * 1.2, 2.8, cos(a) * 1.2], 0.26, c);
        b.rod([sin(a) * 1.2, 2.8, cos(a) * 1.2], [sin(a) * 3.6, 2.8, cos(a) * 3.6], 0.26, c);
        b.rod([sin(a) * 3.6, 2.9, cos(a) * 3.6], [sin(a) * 3.6, 0.3, cos(a) * 3.6], 0.26, c);
      }
    });
  });
  prop('goal', [11.8, 6.9, 3.7], 'park play sport', { col: '#f7f7f3' }, function (b, o) {
    [-5.7, 5.7].forEach(function (x) {
      b.up('cyl', x, 0, 1.6, 0.4, 6.8, 0.4, o.col); b.rod([x, 6.6, 1.5], [x, 0.1, -1.8], 0.16, o.col);
      b.rod([x, 0.1, 1.5], [x, 0.1, -1.8], 0.16, o.col);
    });
    b.add('cyl', 0, 6.7, 1.6, 0.4, 11.8, 0.4, o.col, { r: [0, 0, HALF] }); b.rod([-5.7, 0.1, -1.8], [5.7, 0.1, -1.8], 0.16, o.col);
    b.rod([0, 6.5, 1.4], [0, 0.1, -1.8], 11.3, '#ffffff', { t: 'box', d: 0.06, a: 0.5, dec: 'netting' });
  });
  prop('hoop', [6, 13.8, 5.6], 'park play sport street', { col: '#e8433a' }, function (b, o) {
    b.box(0, 0, -1.8, 2.4, 0.5, 2, C.IRON); b.box(0, 0.4, -1.8, 0.7, 10.6, 0.7, C.IRON);
    b.rod([0, 10.8, -1.8], [0, 11.6, 0], 0.5, C.IRON, { t: 'box' }); b.box(0, 9.6, 0.1, 6, 4.2, 0.3, '#f7f7f3');
    b.box(0, 10, 0.18, 2.4, 1.8, 0.3, o.col); b.box(0, 10.2, 0.24, 2, 1.4, 0.3, '#f7f7f3');
    b.box(0, 9.78, 0.4, 0.8, 0.24, 0.7, C.IRON); b.add('torus', 0, 9.9, 1.6, 2.4, 0.7, 2.4, o.col);
    b.up('pk_taper', 0, 8.2, 1.6, 1.9, 1.7, 1.9, '#ffffff', { r: [PI, 0, 0], a: 0.6, dec: 'netting', dw: 1 });
  });
  prop('skateRamp', [10.1, 5, 8.6], 'park play sport street', { col: '#c98f56', col2: '#7f4fd0' }, function (b, o) {
    var i, R = 6;
    for (i = 0; i < 6; i++) {
      var a = (i + 0.5) / 6 * 1.32, y = R - cos(a) * R, z = 4.4 - sin(a) * R;
      b.add('box', 0, y + 0.06, z, i % 2 ? 9.6 : 9.5, 0.26, 1.42, i % 2 ? o.col : shade(o.col, 0.1), { r: [a, 0, 0] });
    }
    [-4.7, 4.7].forEach(function (x) {
      for (i = 0; i < 4; i++) {
        var u = i / 4 * 1.32, h = R - cos(u) * R, z0 = 4.4 - sin(u + 0.33) * R, z1 = 4.4 - sin(u) * R;
        b.box(x, 0, (z0 + z1) / 2, 0.3, h + 0.16, z1 - z0 + 0.02, o.col2);
      }
    });
    b.box(0, 4.3, -2.9, 10, 0.4, 2.4, o.col, { st: 1 }); b.box(0, 0, -3.9, 9.9, 4.4, 0.3, o.col2);
    b.add('cyl', 0, 4.68, -1.7, 0.36, 10.1, 0.36, C.STEEL, { r: [0, 0, HALF], m: 'metal' }); b.mark('top', 0, 4.7, -2.9);
  });


  // ================================================================== on wheels
  /* the side of a thing: s = 1 its left (+x), -1 its right; what is built
     there faces out */
  function side(b, s, x, fn) { b.push(s * x, 0, 0, 0, s * HALF, 0); fn(s); b.pop(); }
  function sides(b, x, fn) { side(b, -1, x, fn); side(b, 1, x, fn); }
  function lamps(b, x, y, z, size, lit) {
    [-x, x].forEach(function (q) { b.add('cyl', q, y, z, size, 0.3, size, lit ? '#fff3b8' : '#fdf6dc', { r: [HALF, 0, 0], glow: lit ? 1 : 0.15 }); });
    if (lit) b.mark('light', 0, y, z + 0.4, { col: '#fff3b8' });
  }
  function rears(b, x, y, z, w, lit) { [-x, x].forEach(function (q) { b.add('box', q, y, z, w, 0.44, 0.2, '#e8322a', { glow: lit ? 1 : 0.1 }); }); }

  /* the family car: everything else on the road starts from it */
  function car(b, o) {
    var c = o.col;
    b.box(0, 0.8, 0, 4.8, 1.7, 9.8, c, { t: 'rbox' }); b.box(0, 0.62, 0, 4.4, 0.5, 9, '#30343e');
    b.up('pk_trap', 0, 2.4, -0.5, 4.3, 1.75, 5.9, o.glass || '#3a5878'); b.box(0, 4.05, -0.5, 3.6, 0.36, 4.8, o.top || c, { t: 'rbox' });
    b.rod([-2.05, 2.4, -0.7], [-1.72, 4.1, -0.7], 0.3, o.top || c, { t: 'box', d: 0.4 });
    b.rod([2.05, 2.4, -0.7], [1.72, 4.1, -0.7], 0.3, o.top || c, { t: 'box', d: 0.4 });
    b.wheels(2.15, 3.05, 2.1, 0.8); lamps(b, 1.6, 1.9, 4.82, 0.86, o.lit); rears(b, 1.6, 1.8, -4.86, 0.9, o.lit);
    b.box(0, 0.8, 4.86, 4.6, 0.42, 0.44, '#d5dae2', { m: 'metal' }); b.box(0, 0.8, -4.86, 4.6, 0.42, 0.44, '#d5dae2', { m: 'metal' });
    b.box(0, 1.5, 4.84, 1.9, 0.66, 0.2, '#30343e');
    sides(b, 2.38, function () { b.box(-0.2, 1.9, 0, 0.7, 0.16, 0.12, '#e8ecf2'); });
    b.mark('seat', 0.9, 1.7, 0.2);
  }
  prop('car', [5.3, 4.4, 10.2], 'vehicle street road', { col: any('#e8433a', '#2f7fd8', '#f7c832', '#f4f4f0', '#3aa565', '#8a5bd0', '#f28a2a'),
      lit: 0 }, function (b, o) {
    car(b, o);
  });
  prop('taxi', [5.3, 5.3, 10.2], 'vehicle street road city', { col: '#ffc926', lit: 1, text: 'TAXI' }, function (b, o) {
    car(b, o); b.box(0, 4.36, -0.5, 1.8, 0.2, 0.8, C.INK); b.sign(o.text, 0, 4.5, -0.5, 1.9, 0.76, 0.7, '#fff6d0', C.INK, { glow: o.lit ? 0.9 : 0 });
    sides(b, 2.4, function () {
      b.box(0, 1.28, 0, 8.6, 0.42, 0.12, o.col, { dec: K.sign('\u25A0 \u25A0 \u25A0 \u25A0 \u25A0 \u25A0 \u25A0 \u25A0 \u25A0', o.col, C.INK, 12) });
    });
  });
  prop('policeCar', [5.3, 5.1, 10.2], 'vehicle street road rescue', { col: '#f6f8fa', lit: 1, text: 'POLICE' }, function (b, o) {
    car(b, { col: o.col, lit: o.lit }); b.box(0, 4.36, -0.5, 3, 0.2, 0.9, C.INK);
    b.box(-0.8, 4.5, -0.5, 1.3, 0.56, 0.7, '#ff3f36', { glow: o.lit ? 1 : 0 });
    b.box(0.8, 4.5, -0.5, 1.3, 0.56, 0.7, '#3f7cff', { glow: o.lit ? 1 : 0 });
    sides(b, 2.44, function () { b.box(0, 1.2, 0, 8.8, 0.8, 0.1, '#2f5fd0'); b.sign(o.text, 0, 1.25, 0.04, 3.6, 0.7, 0.1, '#2f5fd0', '#ffffff'); });
    b.box(0, 2.42, 3.6, 3, 0.12, 1.8, '#2f5fd0');
    b.mark('light', 0, 5, -0.5, { col: '#3f7cff' });
  });
  prop('sportsCar', [5.9, 3.4, 10.6], 'vehicle street road fast', { col: any('#ff4a3a', '#ffb01f', '#22b0c8', '#7fdc4a'), col2: '#ffffff', lit: 0 },
      function (b, o) {
    b.box(0, 0.6, 0, 5.1, 1.2, 10.4, o.col, { t: 'rbox' }); b.box(0, 1.5, -1.6, 4.7, 0.6, 6.6, o.col, { t: 'rbox' });
    b.up('wedge', 0, 1.6, 3.3, 4.7, 0.5, 3.4, o.col); b.up('pk_trap', 0, 2, -0.9, 4, 1.2, 4.8, '#2f4a66');
    b.box(0, 3.14, -0.9, 3.2, 0.22, 3.6, o.col, { t: 'rbox' });
    [-0.5, 0.5].forEach(function (x) {
      b.box(x, 3.34, -0.9, 0.5, 0.06, 3.5, o.col2); b.box(x, 2.08, -4, 0.5, 0.06, 1.8, o.col2);
      b.add('box', x, 1.88, 3.35, 0.5, 0.06, 3.44, o.col2, { r: [0.146, 0, 0] });
    });
    b.wheel(-2.3, 1.05, 3.4, 2.1, 0.9); b.wheel(2.3, 1.05, 3.4, 2.1, 0.9); b.wheel(-2.3, 1.2, -3.2, 2.4, 1.1); b.wheel(2.3, 1.2, -3.2, 2.4, 1.1);
    [-1.6, 1.6].forEach(function (x) { b.box(x, 2, -4.7, 0.3, 1.2, 0.5, C.INK); }); b.box(0, 3.1, -4.8, 5, 0.26, 1.2, o.col);
    lamps(b, 1.8, 1.3, 5.1, 0.7, o.lit); rears(b, 1.7, 1.4, -5.16, 1.2, o.lit); b.box(0, 0.66, 5.1, 3, 0.4, 0.3, C.INK);
    b.mark('seat', 0.9, 1.6, -0.6);
  });
  prop('goKart', [4.9, 2.6, 6.4], 'vehicle fair small fast', { col: any('#ff4a3a', '#2f8fd0', '#8fca45', '#f7c832'), n: 7 }, function (b, o) {
    b.box(0, 0.5, 0, 2.6, 0.4, 5, C.IRON); b.box(0, 0.8, 2.3, 2.5, 0.7, 1.6, o.col, { t: 'rbox' });
    b.box(0, 0.7, 3, 3.6, 0.5, 0.5, o.col, { t: 'rbox' }); b.box(0, 0.8, -1.2, 1.8, 0.5, 1.6, C.INK, { t: 'rbox' });
    b.box(0, 1.1, -1.9, 1.8, 1.5, 0.4, C.INK, { t: 'rbox' });
    b.box(-1.5, 0.7, -0.4, 0.7, 0.7, 2.4, o.col, { t: 'rbox' }); b.box(1.5, 0.7, -0.4, 0.7, 0.7, 2.4, o.col, { t: 'rbox' });
    b.wheel(-1.8, 0.75, 1.9, 1.5, 0.7); b.wheel(1.8, 0.75, 1.9, 1.5, 0.7); b.wheel(-1.9, 0.85, -2, 1.7, 0.9); b.wheel(1.9, 0.85, -2, 1.7, 0.9);
    b.rod([0, 1.2, 1.5], [0, 2, 0.7], 0.2, C.STEEL); b.add('torus', 0, 2.05, 0.64, 1.2, 0.7, 1.2, C.INK, { r: [0.8, 0, 0] });
    b.sign(String(o.n), 0, 0.98, 3.04, 0.8, 0.5, 0.16, '#ffffff', C.INK); b.box(0, 0.86, -2.7, 1.4, 0.94, 0.8, C.STEEL, { m: 'metal' });
    b.mark('seat', 0, 1.3, -1); b.mark('smoke', 0.4, 1.2, -3.2);
  });
  function vanWindow(b, s, z, w, y, h, lit) {
    side(b, s, 2.52, function () { b.box(-s * z, y, 0, w, h, 0.12, lit ? C.WIN : '#3a5878', { glow: lit ? 1 : 0 }); });
  }
  prop('camperVan', [5.5, 7.2, 11.3], 'vehicle road holiday beach', { col: any('#f28a4a', '#4ab0a8', '#e86a8a', '#5a9ae0'), board: 1, lit: 0 },
      function (b, o) {
    b.box(0, 0.9, 0, 5, 2.4, 11, o.col, { t: 'rbox' }); b.box(0, 3.1, 0, 4.9, 2.9, 10.7, '#fdf8ea', { t: 'rbox' });
    b.box(0, 2.98, 0, 5.12, 0.24, 11.1, '#d5dae2', { m: 'metal' });
    b.box(-1.15, 3.7, 5.28, 2, 1.7, 0.2, '#3a5878'); b.box(1.15, 3.7, 5.28, 2, 1.7, 0.2, '#3a5878');
    [-1, 1].forEach(function (s) { [3.6, 0.6, -2.4].forEach(function (z) { vanWindow(b, s, z, 2.3, 3.7, 1.6, o.lit); }); });
    b.add('cyl', 0, 2.1, 5.5, 1.3, 0.16, 1.3, '#fdf8ea', { r: [HALF, 0, 0] }); lamps(b, 1.75, 1.95, 5.5, 0.9, o.lit);
    rears(b, 1.8, 1.8, -5.52, 0.6, o.lit); b.box(0, 0.8, 5.5, 4.8, 0.44, 0.4, '#d5dae2', { m: 'metal' }); b.wheels(2.25, 3.4, 2.1, 0.8);
    if (o.board) {
      [-1.6, 1.8].forEach(function (z) { b.box(0, 5.95, z, 4.2, 0.24, 0.3, C.STEEL); }); b.add('sph', 0.7, 6.36, 0, 1.6, 0.4, 9.6, '#ffd23f');
      b.add('sph', 0.7, 6.44, 0, 0.5, 0.4, 9.2, '#e8433a'); b.box(-1.2, 5.96, 0, 1.6, 1.2, 2.4, '#8a5a36', { t: 'rbox' });
      b.box(-1.2, 6.16, 1.8, 1.3, 0.9, 1, '#4a8ad0', { t: 'rbox' });
    }
  });
  prop('truck', [5.7, 8.4, 14.7], 'vehicle road street', { col: any('#e8433a', '#2f7fd8', '#f7c832', '#3aa565'), box: '#f4f1e6', text: 'FAST & FUN',
      lit: 0 }, function (b, o) {
    b.box(0, 1.1, -0.4, 4.4, 0.7, 14, C.IRON); b.box(0, 1.5, 5, 5.2, 4.8, 4, o.col, { t: 'rbox' }); b.box(0, 3.7, 6.9, 4.5, 1.9, 0.3, '#3a5878');
    [-1, 1].forEach(function (s) { side(b, s, 2.6, function () { b.box(-s * 5.2, 3.7, 0, 2.2, 1.7, 0.14, '#3a5878'); }); });
    b.box(0, 1.3, 7, 5.3, 0.7, 0.5, '#d5dae2', { m: 'metal' }); lamps(b, 1.9, 2.5, 7, 0.8, o.lit); b.box(0, 2.2, 6.98, 2.2, 0.9, 0.2, C.INK);
    b.box(0, 1.8, -2.6, 5.4, 6.4, 9.4, o.box); b.box(0, 8.1, -2.6, 5.7, 0.3, 9.7, o.col); b.box(0, 1.7, -2.6, 5.7, 0.4, 9.7, o.col);
    sides(b, 2.7, function (s) { b.sign(o.text, s * 2.6, 3.6, 0, 7.6, 2.4, 0.12, o.box, o.col); });
    [4.6, -3.4, -5.8].forEach(function (z) { b.wheel(-2.2, 1.1, z, 2.2, 0.9); b.wheel(2.2, 1.1, z, 2.2, 0.9); }); rears(b, 2, 1.4, -7.36, 0.8, o.lit);
  });
  prop('iceCreamVan', [7.5, 12.5, 11.8], 'vehicle road street food summer', { col: '#ffc4dc', col2: '#fff6e2', lit: 1, text: 'ICE CREAM' },
      function (b, o) {
    b.box(0, 1, -0.8, 5.4, 5.8, 9, o.col, { t: 'rbox' }); b.box(0, 1, 4.6, 5, 2.4, 2.8, o.col, { t: 'rbox' });
    b.box(0, 0.95, -0.4, 5.56, 1, 10.6, o.col2, { t: 'rbox' }); b.add('box', 0, 4.6, 4.1, 4.5, 2.4, 0.2, '#3a5878', { r: [-0.32, 0, 0] });
    b.wheels(2.46, 3.3, 2, 0.8, { dz: 0.2, hub: '#f47bb0' }); lamps(b, 1.7, 2.6, 5.96, 0.8, o.lit);
    b.box(0, 1.06, 5.9, 4.8, 0.44, 0.44, '#d5dae2', { m: 'metal' }); rears(b, 2, 2.2, -5.3, 0.6, o.lit);
    side(b, 1, 2.72, function () {
      b.box(1.2, 3.3, 0, 4.4, 2.3, 0.14, '#ffe9b0', { glow: o.lit ? 0.9 : 0 }); b.box(1.2, 3.05, 0.4, 4.8, 0.24, 1, C.WHITE);
      b.add('box', 1.2, 5.95, 0.9, 5, 0.2, 2, '#e8433a', { r: [0.4, 0, 0], dec: 'xm_parachute', dw: 1 }); b.put('iceCream', 0, 3.3, 0.35, { k: 0.5 });
      b.put('iceCream', 2.4, 3.3, 0.35, { k: 0.5, col: '#a8e0c8' });
    });
    side(b, -1, 2.72, function () { b.sign(o.text, -1, 3.2, 0, 6.4, 1.9, 0.14, o.col2, '#e8437a'); });
    b.sign(o.text, 0, 6.7, 3, 4.6, 1.1, 0.4, o.col2, '#e8437a'); b.put('iceCream', 0, 6.7, -1.6, { k: 1.35 });
  });
  prop('fireEngine', [6.1, 7.7, 17.4], 'vehicle road street rescue', { col: '#e02d26', lit: 1, text: 'FIRE' }, function (b, o) {
    b.box(0, 1.1, 0, 5.6, 1.5, 17, o.col, { t: 'rbox' }); b.box(0, 2.4, 5.6, 5.6, 4, 5.4, o.col, { t: 'rbox' });
    b.box(0, 4.2, 8.2, 4.8, 1.8, 0.3, '#3a5878');
    sides(b, 2.8, function (s) {
      b.box(-s * 6.8, 4.2, 0, 1.9, 1.6, 0.14, '#3a5878'); b.box(-s * 4.4, 4.2, 0, 1.7, 1.6, 0.14, '#3a5878');
      b.sign(o.text, -s * 5.6, 2.6, 0, 3.6, 1.2, 0.14, '#ffffff', o.col);
    });
    b.box(0, 2.4, -2.6, 5.6, 3, 10.6, o.col); b.box(0, 2.9, -2.6, 5.72, 0.5, 10.7, '#ffffff');
    sides(b, 2.8, function (s) { for (var i = 0; i < 3; i++) b.box(s * (i * 3 - 0.4), 3.6, 0, 2.6, 1.5, 0.14, '#c3cad4', { m: 'metal' }); });
    // the ladder, on its turntable
    b.up('cyl', 0, 5.4, -4.6, 3, 0.6, 3, C.IRON); b.push(0, 6.2, -5.6, -0.07, 0, 0);
    [-0.9, 0.9].forEach(function (x) { b.box(x, 0, 5.4, 0.3, 0.6, 13.6, '#e8ecf2', { m: 'metal' }); });
    for (var i = 0; i < 9; i++) b.box(0, 0.2, -0.8 + i * 1.54, 1.8, 0.2, 0.3, '#e8ecf2'); b.pop();
    [6, -3, -5.8].forEach(function (z) { b.wheel(-2.5, 1.2, z, 2.4, 0.9); b.wheel(2.5, 1.2, z, 2.4, 0.9); });
    b.box(0, 1.1, 8.5, 5.8, 0.7, 0.5, '#e8ecf2', { m: 'metal' }); lamps(b, 2, 3.1, 8.36, 0.9, o.lit); rears(b, 2.2, 2, -8.5, 0.7, o.lit);
    [-1.6, 1.6].forEach(function (x, n) {
      b.up('cyl', x, 6.35, 6.6, 1.1, 0.8, 1.1, '#3f8cff', { glow: o.lit ? 1 : 0 }); b.mark('light', x, 6.9, 6.6, { col: '#3f8cff', n: n });
    });
  });
  prop('ambulance', [5.8, 7.5, 11.3], 'vehicle road street rescue', { col: '#f7f9fb', lit: 1 }, function (b, o) {
    b.box(0, 1, -1, 5.4, 5.8, 8.8, o.col, { t: 'rbox' }); b.box(0, 1, 4.4, 5, 2.6, 2.6, o.col, { t: 'rbox' });
    b.add('box', 0, 4.6, 3.95, 4.5, 2.3, 0.2, '#3a5878', { r: [-0.34, 0, 0] }); b.box(0, 2.3, -1, 5.52, 0.8, 8.9, '#ff8a2a');
    b.box(0, 3.2, -1, 5.52, 0.3, 8.9, '#ffd23f');
    sides(b, 2.72, function (s) {
      b.add('heart', s * 1.6, 5.05, 0.02, 1.9, 1.8, 0.16, '#e8433a'); b.box(-s * 2.2, 3.9, 0, 1.6, 1.8, 0.12, '#3a5878');
    });
    b.wheels(2.38, 3.2, 2.1, 0.8, { dz: 0.2 }); lamps(b, 1.7, 2.7, 5.64, 0.8, o.lit); rears(b, 2, 2, -5.36, 0.6, o.lit);
    b.box(0, 1.06, 5.6, 4.9, 0.5, 0.44, '#d5dae2', { m: 'metal' });
    b.box(0, 6.75, 2, 3.6, 0.24, 0.9, C.INK); [-1, 1].forEach(function (x) { b.box(x, 6.9, 2, 1.5, 0.6, 0.7, '#3f8cff', { glow: o.lit ? 1 : 0 }); });
    b.mark('light', 0, 7.4, 2, { col: '#3f8cff' });
  });
  /* one floor or two */
  prop('bus', [6.8, 14, 22.3], 'vehicle road street city', { col: any('#e0342c', '#2f8f7a', '#3f7cd0'), col2: '#fff3dc', decks: 2, text: '42 HARBOUR',
      lit: 0 }, function (b, o) {
    var h = o.decks > 1 ? 12.8 : 7, i, f, g = { glow: o.lit ? 1 : 0 }, win = o.lit ? C.WIN : '#3f6286';
    b.box(0, 1, 0, 6.2, h, 22, o.col, { t: 'rbox' }); b.box(0, 1 + h - 0.3, 0, 5.9, 0.5, 21.4, o.col2, { t: 'rbox' });
    b.box(0, 0.9, 0, 6.36, 0.8, 22.2, shade(o.col, -0.35), { t: 'rbox' });
    for (f = 0; f < (o.decks > 1 ? 2 : 1); f++) {
      var y = 3.7 + f * 5.9;
      b.box(0, y, 0, 6.34, 2.5, 19.6, win, g); for (i = 0; i < 6; i++) b.box(0, y, -8.1 + i * 3.24, 6.46, 2.5, 0.4, o.col);
      b.box(0, y - 0.7, 0, 6.38, 0.5, 22.1, o.col2, { t: 'rbox' }); b.box(0, y, 10.8, 5, 2.4, 0.5, win, g); b.box(0, y, -10.8, 5, 2.4, 0.5, win, g);
    }
    b.sign(o.text, 0, o.decks > 1 ? 7.1 : 6.5, 10.84, 4.6, 1, 0.5, C.INK, '#ffd84a', { glow: o.lit ? 0.8 : 0.15 });
    side(b, -1, 3.2, function () { b.box(9.6, 1.4, 0, 2.2, 5, 0.2, win, g); b.box(9.6, 1.34, 0.06, 0.2, 5.12, 0.2, o.col); });
    [7.2, -6.8].forEach(function (z) { b.wheel(-2.78, 1.2, z, 2.4, 1); b.wheel(2.78, 1.2, z, 2.4, 1); }); lamps(b, 2.2, 2.2, 11, 0.9, o.lit);
    rears(b, 2.4, 2.2, -11, 0.8, o.lit); b.mark('door', -4, 0, 9.6);
  });
  prop('schoolBus', [6.4, 8.1, 18.2], 'vehicle road street school', { col: '#ffb81f', text: 'SCHOOL', lit: 0 }, function (b, o) {
    var i, win = o.lit ? C.WIN : '#3f6286';
    b.box(0, 1.1, -1.6, 5.8, 7, 14.6, o.col, { t: 'rbox' }); b.box(0, 1.1, 7, 5, 3.4, 4, o.col, { t: 'rbox' });
    [1.9, 3.4].forEach(function (y) { b.box(0, y, -1.6, 5.94, 0.26, 14.7, C.INK); });
    b.box(0, 4.5, -1.6, 5.94, 2, 12.4, win, { glow: o.lit ? 1 : 0 }); for (i = 0; i < 5; i++) b.box(0, 4.5, -6.6 + i * 2.5, 6.04, 2, 0.36, o.col);
    b.add('box', 0, 5.6, 5.76, 4.9, 2, 0.24, '#3f6286'); b.sign(o.text, 0, 7, 5.6, 4.4, 1, 0.5, o.col, C.INK); lamps(b, 1.7, 3, 9, 0.9, o.lit);
    b.box(0, 1.1, 9, 5.2, 0.7, 0.5, C.INK); b.box(0, 2.2, 9, 2, 1.4, 0.2, C.INK); rears(b, 2.2, 6.9, -8.86, 0.8, 1);
    [6.6, -5.6].forEach(function (z) { b.wheel(-2.5, 1.2, z, 2.4, 0.9); b.wheel(2.5, 1.2, z, 2.4, 0.9); });
    side(b, 1, 2.96, function () {
      b.box(-2.6, 3.06, 0.12, 0.3, 0.3, 0.36, C.STEEL); b.add('hexprism', -2.6, 3.2, 0.3, 1.6, 0.12, 1.4, '#e02d26', { r: [HALF, 0, 0] });
    });
  });
  prop('tram', [6, 11.4, 25.3], 'vehicle rail street city', { col: any('#3f9f8a', '#e8a02e', '#c8433a'), col2: '#fff3dc', text: 'LINE 7', lit: 0 },
      function (b, o) {
    var i, win = o.lit ? C.WIN : '#3f6286', g = { glow: o.lit ? 1 : 0 };
    b.box(0, 1.1, 0, 5.8, 2.9, 25, o.col, { t: 'rbox' }); b.box(0, 3.8, 0, 5.6, 4, 24.4, o.col2, { t: 'rbox' });
    b.box(0, 7.6, 0, 5.8, 0.7, 24.8, shade(o.col, -0.15), { t: 'rbox' }); b.box(0, 8.2, 0, 3, 0.6, 15, shade(o.col, -0.3));
    b.box(0, 4.5, 0, 5.74, 2.4, 20.6, win, g); for (i = 0; i < 7; i++) b.box(0, 4.5, -8.85 + i * 2.95, 5.84, 2.4, 0.5, o.col2);
    [-1, 1].forEach(function (s) {
      b.box(0, 4.4, s * 12.1, 4.4, 2.5, 0.4, win, g);
      b.sign(o.text, 0, 6.95, s * 12.1, 3, 0.7, 0.5, C.INK, '#ffd84a', { glow: o.lit ? 0.8 : 0.15, r: [0, s < 0 ? PI : 0, 0] });
      b.add('cyl', 0, 2.5, s * 12.5, 1.1, 0.3, 1.1, '#fdf6dc', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0.15 });
    });
    sides(b, 2.92, function () {
      [-7.4, 7.4].forEach(function (x) { b.box(x, 1.5, 0, 2.4, 5.4, 0.12, win, g); b.box(x, 1.5, 0.04, 0.16, 5.4, 0.12, o.col); });
    });
    b.box(0, 0.5, 7, 4.4, 0.9, 6, C.IRON); b.box(0, 0.5, -7, 4.4, 0.9, 6, C.IRON);
    [9, 5, -5, -9].forEach(function (z) {
      b.wheel(-2.1, 0.8, z, 1.6, 0.4, { col: '#6d7482', hub: '#8a919e' }); b.wheel(2.1, 0.8, z, 1.6, 0.4, { col: '#6d7482', hub: '#8a919e' });
    });
    b.rod([0, 8.8, -2.4], [0, 10, 0.4], 0.24, C.IRON); b.rod([0, 10, 0.4], [0, 11.3, -1.4], 0.24, C.IRON);
    b.box(0, 11.2, -1.4, 3.6, 0.24, 0.3, C.IRON);
  });
  prop('bicycle', [2.7, 4.1, 6.6], 'vehicle street park small', { col: any('#e8433a', '#2f8fd0', '#8fca45', '#f47bb0'), basket: 1 }, function (b, o) {
    [-2.05, 2.05].forEach(function (z) {
      b.add('torus', 0, 1.25, z, 2.5, 0.9, 2.5, C.TYRE, { r: [0, 0, HALF] });
      for (var i = 0; i < 3; i++) b.add('box', 0, 1.25, z, 0.05, 2.1, 0.05, C.STEEL, { r: [i * PI / 3, 0, 0] });
      b.add('cyl', 0, 1.25, z, 0.3, 0.3, 0.3, C.STEEL, { r: [0, 0, HALF] });
    });
    var q = [[0, 1.25, -2.05], [0, 1.15, 0.05], [0, 2.7, -0.8], [0, 2.8, 1.35], [0, 1.25, 2.05]];
    [[0, 1], [1, 2], [0, 2], [2, 3], [1, 3]].forEach(function (e) { b.rod(q[e[0]], q[e[1]], 0.22, o.col); });
    b.rod([0, 3.4, 1.2], q[4], 0.2, shade(o.col, -0.2)); b.rod([0, 2.6, -0.75], [0, 3.2, -0.95], 0.18, C.STEEL);
    b.box(0, 3.15, -1, 0.7, 0.26, 1.2, C.INK, { t: 'rbox' });
    b.rod([-1.1, 3.6, 0.8], [0, 3.5, 1.2], 0.16, C.STEEL); b.rod([1.1, 3.6, 0.8], [0, 3.5, 1.2], 0.16, C.STEEL);
    [-1.15, 1.15].forEach(function (x) { b.add('box', x, 3.6, 0.72, 0.4, 0.24, 0.3, C.INK); });
    b.add('cyl', 0, 1.15, 0.05, 0.9, 0.16, 0.9, C.GOLD, { r: [0, 0, HALF], m: 'metal' }); b.rod([0.24, 1.15, 0.05], [0.24, 0.5, 0.4], 0.14, C.STEEL);
    b.box(0.5, 0.4, 0.4, 0.6, 0.12, 0.34, C.INK); b.rod([-0.24, 1.15, 0.05], [-0.24, 1.8, -0.3], 0.14, C.STEEL);
    b.box(-0.5, 1.8, -0.3, 0.6, 0.12, 0.34, C.INK);
    if (o.basket) {
      b.up('pk_trap', 0, 2.7, 2.1, 1.6, 1, 1.3, '#c98f56', { r: [PI, 0, 0], dec: 'ea_wicker', dw: 1 });
      b.add('sph', -0.3, 3.8, 2.1, 0.7, 0.6, 0.7, '#ff7fae'); b.add('sph', 0.35, 3.8, 2.1, 0.7, 0.6, 0.7, '#ffffff');
    }
  });
  prop('moped', [2.5, 4.9, 6.2], 'vehicle street small', { col: any('#7fd4c0', '#ff8a7a', '#ffd23f', '#a9c8f0') }, function (b, o) {
    [-1.9, 1.95].forEach(function (z) { b.wheel(0, 0.85, z, 1.7, 0.5, { hub: '#f4f1e6' }); });
    b.box(0, 1, -1.3, 1.5, 1.4, 2.8, o.col, { t: 'pk_plump' }); b.box(0, 0.7, 0.5, 1.4, 0.3, 1.8, shade(o.col, -0.15), { t: 'rbox' });
    b.rod([0, 0.9, 1.3], [0, 3.5, 0.9], 1.4, o.col, { t: 'rbox', d: 0.36 }); b.rod([0, 0.9, 1.9], [0, 3.8, 0.9], 0.24, C.STEEL);
    b.add('pk_plump', 0, 1.7, 1.95, 0.9, 0.5, 1.6, o.col);
    b.box(0, 2.35, -1.2, 1.2, 0.4, 2.4, '#7a4c36', { t: 'rbox' }); b.rod([-1.2, 4, 0.6], [1.2, 4, 0.6], 0.2, C.INK);
    b.add('pk_plump', 0, 3.9, 0.95, 0.9, 0.8, 0.8, o.col); b.add('cyl', 0, 3.95, 1.36, 0.56, 0.2, 0.56, '#fdf6dc', { r: [HALF, 0, 0], glow: 0.3 });
    [-0.9, 0.9].forEach(function (x) {
      b.rod([x, 4, 0.6], [x * 1.1, 4.6, 0.5], 0.08, C.STEEL);
      b.add('cyl', x * 1.1, 4.7, 0.5, 0.5, 0.1, 0.5, C.STEEL, { r: [HALF, 0, 0], m: 'metal' });
    });
    b.box(0, 2.4, -2.9, 1.5, 1.1, 1, '#fff3dc', { t: 'rbox' }); b.mark('seat', 0, 2.75, -1);
  });
  prop('scooter', [2.1, 3.9, 3.7], 'vehicle street park small toy', { col: any('#2f8fd0', '#f47bb0', '#8fca45') }, function (b, o) {
    [-1.4, 1.5].forEach(function (z) { b.wheel(0, 0.4, z, 0.8, 0.26, { hub: '#ffffff' }); });
    b.box(0, 0.5, -0.1, 0.9, 0.2, 2.6, o.col, { t: 'rbox' }); b.rod([0, 0.6, 1.4], [0, 3.8, 0.9], 0.2, C.STEEL);
    b.rod([-0.9, 3.8, 0.9], [0.9, 3.8, 0.9], 0.2, C.INK); [-0.9, 0.9].forEach(function (x) { b.add('box', x, 3.8, 0.9, 0.34, 0.28, 0.28, o.col); });
  });
  prop('skateboard', [1.7, 1.1, 4.7], 'vehicle street park small sport toy', { col: any('#7f4fd0', '#e8433a', '#23a69a') }, function (b, o) {
    b.box(0, 0.62, 0, 1.4, 0.2, 3, o.col, { t: 'rbox' }); b.add('rbox', 0, 0.84, 1.85, 1.4, 0.2, 1, o.col, { r: [-0.42, 0, 0] });
    b.add('rbox', 0, 0.84, -1.85, 1.4, 0.2, 1, o.col, { r: [0.42, 0, 0] }); b.box(0, 0.8, 0, 1.2, 0.06, 2.8, C.INK);
    [-1.1, 1.1].forEach(function (z) {
      b.box(0, 0.36, z, 0.7, 0.3, 0.3, C.STEEL); b.wheel(-0.55, 0.26, z, 0.52, 0.36, { col: '#ffd23f', hub: '#ffffff' });
      b.wheel(0.55, 0.26, z, 0.52, 0.36, { col: '#ffd23f', hub: '#ffffff' });
    });
  });
  prop('tractor', [6.6, 9, 9.9], 'vehicle farm country', { col: any('#3f9f4a', '#e8433a', '#2f7fd8'), lit: 0 }, function (b, o) {
    b.box(0, 2.2, 2.4, 2.8, 2.6, 5, o.col, { t: 'rbox' }); b.box(0, 1.6, 0.4, 2.2, 1.2, 8.4, C.IRON);
    b.add('cyl', 0, 2.35, -2.4, 0.8, 4.2, 0.8, C.IRON, { r: [0, 0, HALF] }); b.box(0, 1, 3.5, 3.4, 0.7, 0.5, C.IRON);
    b.box(0, 2.4, 4.9, 2.3, 2, 0.24, C.INK); lamps(b, 0.9, 3.4, 5, 0.7, o.lit); b.up('cyl', 0.8, 4.7, 3, 0.4, 2.6, 0.4, C.INK);
    b.up('cyl', 0.8, 7.2, 3, 0.56, 0.3, 0.56, C.INK);
    b.wheel(-2.5, 2.35, -2.4, 4.7, 1.3, { hub: '#ffd23f' }); b.wheel(2.5, 2.35, -2.4, 4.7, 1.3, { hub: '#ffd23f' });
    b.wheel(-1.9, 1.2, 3.5, 2.4, 0.8, { hub: '#ffd23f' }); b.wheel(1.9, 1.2, 3.5, 2.4, 0.8, { hub: '#ffd23f' });
    [-2.5, 2.5].forEach(function (x) { b.box(x, 4.6, -2.4, 1.6, 0.34, 3.2, o.col, { t: 'rbox' }); });
    b.box(0, 2.6, -2, 3.2, 1.2, 3.4, o.col); b.box(0, 3.8, -2.3, 1.7, 0.4, 1.5, C.INK, { t: 'rbox' });
    b.box(0, 4.1, -3.1, 1.7, 1.4, 0.4, C.INK, { t: 'rbox' }); b.rod([0, 3.6, 0.1], [0, 4.9, -0.7], 0.2, C.IRON);
    b.add('torus', 0, 4.95, -0.76, 1.4, 0.8, 1.4, C.INK, { r: [0.6, 0, 0] });
    [[-1.5, -3.6], [1.5, -3.6], [-1.5, -0.4], [1.5, -0.4]].forEach(function (q) { b.box(q[0], 3.7, q[1], 0.24, 5, 0.24, o.col); });
    b.box(0, 8.6, -2, 3.8, 0.36, 4.2, o.col, { t: 'rbox' }); b.mark('seat', 0, 4.2, -2.2); b.mark('smoke', 0.8, 7.6, 3);
  });
  prop('digger', [5.8, 9.9, 14.5], 'vehicle road work lopsided', { col: '#ffb81f' }, function (b, o) {
    [-2.1, 2.1].forEach(function (x) {
      b.box(x, 0, -1.4, 1.5, 1.8, 7.4, C.INK, { t: 'pk_plump' });
      [-2.6, 0, 2.6].forEach(function (z) { b.add('cyl', x * 1.05, 0.9, -1.4 + z, 1.2, 1.4, 1.2, '#5d6673', { r: [0, 0, HALF] }); });
    });
    b.box(0, 0.8, -1.4, 3, 1.2, 4, C.IRON); b.up('cyl', 0, 1.9, -1.4, 3.4, 0.6, 3.4, C.IRON);
    b.box(0, 2.4, -2.4, 5, 2.2, 6, o.col, { t: 'rbox' }); b.box(0, 2.6, -5.4, 4.6, 2.6, 1, shade(o.col, -0.2), { t: 'rbox' });
    b.box(-1.2, 4.5, -1.2, 2.4, 3.2, 3, '#3f6286'); b.box(-1.2, 7.6, -1.2, 2.7, 0.36, 3.4, o.col);
    [[-2.3, 0.2], [-0.1, 0.2], [-2.3, -2.6], [-0.1, -2.6]].forEach(function (q) { b.box(q[0], 4.5, q[1], 0.3, 3.2, 0.3, o.col); });
    b.mover('arm', 1.3, 3.8, 0.4, { swing: 0.14, rate: 0.22, axis: 'x' }, function () {
      b.rod([0, 0, 0], [0, 5.6, 4.2], 0.9, o.col, { t: 'box', d: 1.3 }); b.rod([0, 5.5, 4], [0, 1, 7.8], 0.8, shade(o.col, 0.12), { t: 'box', d: 1 });
      b.rod([0, 1.6, 1.6], [0, 4.6, 4], 0.36, C.STEEL, { m: 'metal' }); b.add('cyl', 0, 5.5, 4.1, 1.2, 1.2, 1.2, C.IRON, { r: [0, 0, HALF] });
      b.push(0, 0.8, 7.9, 0.5, 0, 0);
      b.box(0, -1.5, 0, 2.2, 1.9, 0.3, C.IRON); b.box(0, -1.6, -0.9, 2.2, 0.3, 1.9, C.IRON);
      [-1.1, 1.1].forEach(function (x) { b.box(x, -1.5, -0.8, 0.2, 1.6, 1.7, C.IRON); });
      [-0.8, 0, 0.8].forEach(function (x) { b.box(x, -2, -1.8, 0.3, 0.5, 0.4, C.STEEL); });
      b.pop();
    });
  });
  prop('dumper', [6.8, 8, 12.8], 'vehicle road work', { col: '#ffb81f', load: '#a87a4c' }, function (b, o) {
    b.box(0, 1.5, 0, 3.6, 1, 11.6, C.IRON); b.box(0, 2.2, 4.4, 5.2, 4, 3.4, o.col, { t: 'rbox' }); b.box(0, 4.2, 6, 4.4, 1.6, 0.3, '#3f6286');
    sides(b, 2.62, function (s) { b.box(-s * 4.5, 4.2, 0, 1.8, 1.5, 0.12, '#3f6286'); }); lamps(b, 1.7, 3, 6.1, 0.8, 0);
    b.box(0, 1.7, 6.2, 5.2, 0.8, 0.5, C.IRON);
    b.up('pk_trap', 0, 2.6, -2, 6.4, 3.4, 8.4, shade(o.col, 0.06), { r: [PI, 0, 0] }); b.box(0, 5.9, -2, 6.6, 0.5, 8.6, o.col);
    b.box(0, 6.2, 3, 5.6, 0.4, 2.6, o.col); b.up('pk_mound', 0, 6.1, -2.2, 6, 1.9, 7.6, o.load);
    b.up('pk_rock', 1, 7, -1.4, 1.3, 0.9, 1.2, shade(o.load, -0.15)); b.up('pk_rock', -1.2, 6.9, -3, 1.1, 0.8, 1.1, shade(o.load, 0.1));
    [3.9, -3.4].forEach(function (z) { b.wheel(-2.7, 1.45, z, 2.9, 1.2, { hub: '#e8ecf2' }); b.wheel(2.7, 1.45, z, 2.9, 1.2, { hub: '#e8ecf2' }); });
  });
  prop('hoverCar', [5.6, 4.3, 10.5], 'vehicle space future city', { col: any('#ff5fa0', '#52d0e8', '#ffb02e', '#a87bff'), lit: 1 }, function (b, o) {
    b.push(0, 1, 0); b.add('sph', 0, 1.2, 0, 5.4, 2, 10.4, o.col); b.box(0, 1, 0, 5.6, 0.3, 8.6, '#f4f7fa', { t: 'rbox' });
    b.add('sph', 0, 2.1, 0.3, 3.4, 2.4, 4.8, '#bfe8f8', { m: 'glass', a: 0.55 }); b.box(0, 1.5, -0.4, 2.2, 0.84, 1.6, C.INK, { t: 'rbox' });
    [[-1.7, 2.6], [1.7, 2.6], [-1.7, -2.6], [1.7, -2.6]].forEach(function (q) {
      b.add('cyl', q[0], 0.4, q[1], 1.9, 0.5, 1.9, '#39404e'); b.add('cyl', q[0], 0.08, q[1], 1.4, 0.3, 1.4, '#7af0ff', { glow: o.lit ? 1 : 0.2 });
    });
    [-1.9, 1.9].forEach(function (x) {
      b.add('wedge', x * 1.05, 2.4, -3.6, 0.24, 1.8, 2.6, o.col, { r: [0, 0, 0] });
      b.add('sph', x * 0.7, 1.3, 4.5, 0.9, 0.5, 0.7, '#fffbe0', { glow: o.lit ? 1 : 0.2 });
    });
    b.add('cyl', 0, 1.2, -4.9, 1.5, 0.8, 1.5, '#39404e', { r: [HALF, 0, 0] });
    b.add('cyl', 0, 1.2, -5.24, 1.1, 0.3, 1.1, '#ff8a3a', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0.2 }); b.pop();
    [[-1.7, 2.6], [1.7, 2.6], [-1.7, -2.6], [1.7, -2.6]].forEach(function (q) {
      b.up('cone', q[0], 0, q[1], 1.5, 1.1, 1.5, '#7af0ff', { a: 0.4, glow: 1 });
    });
    b.mark('seat', 0, 2.9, 0.2); b.mark('fire', 0, 2.2, -5.6);
  });
  prop('wagon', [5.3, 7.1, 10.9], 'vehicle frontier country old', { col: '#a8703e', cloth: '#f7eed8' }, function (b, o) {
    b.box(0, 1.9, 0, 4, 1.7, 9, o.col, { dec: 'planks', dw: 1 }); b.add('cyl', 0, 4.4, 0, 5, 8.6, 5, o.cloth, { r: [HALF, 0, 0] });
    for (var i = 0; i < 4; i++) b.add('torus', 0, 4.4, -3.9 + i * 2.6, 5.3, 1, 5.3, shade(o.cloth, -0.14), { r: [HALF, 0, 0] });
    b.add('cyl', 0, 4.4, 4.24, 4.2, 0.2, 4.2, '#6a4a34', { r: [HALF, 0, 0] });
    b.wheel(-2.3, 1.4, 2.8, 2.8, 0.3, { spokes: 1, col: C.WOOD }); b.wheel(2.3, 1.4, 2.8, 2.8, 0.3, { spokes: 1, col: C.WOOD });
    b.wheel(-2.3, 1.7, -2.8, 3.4, 0.3, { spokes: 1, col: C.WOOD }); b.wheel(2.3, 1.7, -2.8, 3.4, 0.3, { spokes: 1, col: C.WOOD });
    b.box(0, 3.3, 4.9, 3.4, 0.24, 1, o.col); b.rod([0, 2, 4.4], [0, 1.4, 6.4], 0.3, C.DARKWOOD);
    b.mark('seat', 0, 3.56, 4.9);
  });

  // =================================================================== on rails
  /* The rails run along z with their tops at y = 1.3; a train stands on its
     wheels, so put one at that height. */
  prop('track', [7.6, 1.3, 24], 'rail flat', { len: 24, bed: '#a89c8c', sleeper: '#7a5638' }, function (b, o) {
    b.box(0, 0, 0, 7.6, 0.46, o.len, o.bed); var n = max(1, Math.round(o.len / 2.4));
    for (var i = 0; i < n; i++) b.box(0, 0.4, -o.len / 2 + (i + 0.5) * o.len / n, 6.4, 0.42, 1.1, i % 2 ? o.sleeper : shade(o.sleeper, 0.08));
    [-2.1, 2.1].forEach(function (x) { b.box(x, 0.8, 0, 0.4, 0.5, o.len, '#b9c0ca', { m: 'metal' }); }); b.mark('top', 0, 1.3, 0);
  });
  prop('signal', [1.7, 10.8, 1.7], 'rail light', { go: 0 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.2, 0.4, 1.2, C.INK); b.up('cyl', 0, 0.3, -0.1, 0.44, 7.4, 0.44, '#5d6673');
    b.box(0, 7.2, 0.1, 1.7, 3.6, 0.9, C.INK, { t: 'rbox' });
    [['#ff4438', 9.8, !o.go], ['#4fe06a', 8.2, o.go]].forEach(function (q) {
      b.add('cyl', 0, q[1], 0.52, 0.96, 0.2, 0.96, q[2] ? q[0] : shade(q[0], -0.62), { r: [HALF, 0, 0], glow: q[2] ? 1 : 0 });
      b.add('box', 0, q[1] + 0.56, 0.8, 1.1, 0.12, 0.6, C.INK);
    });
    b.mark('light', 0, o.go ? 8.2 : 9.8, 0.8, { col: o.go ? '#4fe06a' : '#ff4438' });
  });
  prop('semaphore', [4.5, 13.2, 1.4], 'rail old country lopsided', { go: 0, col: '#e8433a' }, function (b, o) {
    b.box(0, 0, 0, 0.7, 12.4, 0.7, '#f7f7f3'); b.box(0, 0, 0, 1.4, 1, 1.4, C.INK); b.up('cone', 0, 12.3, 0, 0.9, 0.9, 0.9, '#e8433a');
    b.mover('arm', 0, 11, 0.5, { swing: 0 }, function () {
      b.push(0, 0, 0, 0, 0, o.go ? 0.7 : 0); b.box(1.9, -0.45, 0, 3.8, 0.9, 0.2, o.col); b.box(2.7, -0.48, 0.04, 0.5, 0.96, 0.2, '#ffffff');
      b.add('cyl', -0.2, 0, 0.1, 0.8, 0.24, 0.8, o.go ? '#4fe06a' : '#ff4438', { r: [HALF, 0, 0], glow: 0.8 }); b.pop();
    });
    for (var i = 0; i < 8; i++) b.box(0, 1.6 + i * 1.1, -0.44, 1.1, 0.16, 0.2, C.IRON);
  });
  /* the old steam engine, chimney forward */
  prop('steamTrain', [6.2, 9.5, 17.9], 'rail vehicle old landmark', { col: any('#d8392f', '#2f8f5a', '#2f5fb8'), trim: C.GOLD, lit: 0 },
      function (b, o) {
    var c = o.col, i;
    b.box(0, 1.7, -0.4, 3.9, 0.9, 16, C.INK); b.add('cyl', 0, 4.7, 2.6, 4.2, 9.2, 4.2, c, { r: [HALF, 0, 0] });
    [-0.6, 2.4, 5.2].forEach(function (z) { b.add('cyl', 0, 4.7, z, 4.36, 0.34, 4.36, o.trim, { r: [HALF, 0, 0], m: 'metal' }); });
    b.add('cyl', 0, 4.7, 7.3, 4.4, 1, 4.4, C.INK, { r: [HALF, 0, 0] }); b.add('cyl', 0, 4.7, 7.8, 3.3, 0.3, 3.3, '#4a505e', { r: [HALF, 0, 0] });
    b.add('cyl', 0, 4.7, 8, 0.7, 0.3, 0.7, o.trim, { r: [HALF, 0, 0], m: 'metal' });
    b.up('pk_taper', 0, 6.4, 6.2, 2, 2.8, 2, C.INK, { r: [PI, 0, 0] }); b.up('cyl', 0, 9.1, 6.2, 2.2, 0.4, 2.2, o.trim, { m: 'metal' });
    b.up('hemi', 0, 6.5, 3.4, 1.7, 1.4, 1.7, o.trim, { m: 'metal' }); b.up('cyl', 0, 6.6, 1, 0.9, 1, 0.9, c);
    b.add('handbell', 0, 7.24, -0.4, 0.9, 1, 0.9, o.trim, { m: 'metal' });
    b.box(0, 2.4, -4.8, 5.4, 4, 5, c);
    [[-2.5, -2.6], [2.5, -2.6], [-2.5, -7], [2.5, -7]].forEach(function (q) { b.box(q[0], 6.3, q[1], 0.4, 2.4, 0.5, c); });
    b.box(0, 8.6, -4.8, 6.2, 0.5, 6, C.INK, { t: 'rbox' }); b.box(0, 6.3, -2.6, 4.6, 0.2, 0.4, c);
    b.up('cyl', 0, 7.9, 7, 1, 0.5, 1, C.INK); b.add('cyl', 0, 8.2, 7.4, 1, 0.8, 1, o.trim, { r: [HALF, 0, 0], m: 'metal' });
    b.add('cyl', 0, 8.2, 7.78, 0.76, 0.2, 0.76, '#fff6d0', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0.2 });
    [3.4, 0.2, -3].forEach(function (z) {
      [-1, 1].forEach(function (s) { b.wheel(s * 2.2, 1.5, z, 3, 0.4, { spokes: 1, col: '#d8382f', hub: C.GOLD }); });
    });
    [6.6, -6.4].forEach(function (z) { [-1, 1].forEach(function (s) { b.wheel(s * 2.2, 0.9, z, 1.8, 0.4, { col: '#c8322a', hub: '#e8b84a' }); }); });
    [-2.62, 2.62].forEach(function (x) {
      b.box(x, 1.2, 0.2, 0.2, 0.4, 7.4, '#d5dae2', { m: 'metal' }); b.add('cyl', x * 0.94, 1.9, 6, 1.1, 2, 1.1, C.INK, { r: [HALF, 0, 0] });
    });
    b.up('wedge', 0, 0.2, 8.5, 4.8, 1.8, 1.4, c); b.box(0, 1.9, 7.9, 5.4, 0.7, 0.5, '#c8322a');
    for (i = -1; i < 2; i++) b.box(i * 1.4, 0.3, 8.65, 0.24, 1.6, 1, shade(c, 0.25), { r: [-0.7, 0, 0] });
    b.mark('smoke', 0, 9.8, 6.2, { size: 1.6 }); b.mark('seat', 0, 3.4, -5); b.mark('light', 0, 8.2, 8.2, { col: '#fff3b8' });
  });
  prop('tender', [5.6, 6.5, 9], 'rail vehicle old', { col: any('#d8392f', '#2f8f5a', '#2f5fb8') }, function (b, o) {
    b.box(0, 1.6, 0, 4.6, 0.8, 9, C.INK); b.box(0, 2.3, 0, 5.4, 3, 8.4, o.col); b.box(0, 5.2, 0, 5.6, 0.3, 8.6, C.GOLD, { m: 'metal' });
    for (var i = 0; i < 7; i++) b.up('pk_rock', ((i * 5) % 3 - 1) * 1.4, 4.9, -3 + i, 2, 1.6, 1.9, i % 2 ? '#2a2d36' : '#3a3e4a', { r: [0, i, 0] });
    [2.6, -2.6].forEach(function (z) { [-1, 1].forEach(function (s) { b.wheel(s * 2.2, 0.95, z, 1.9, 0.4, { col: '#c8322a', hub: '#e8b84a' }); }); });
  });
  prop('carriage', [6, 8.8, 17.8], 'rail vehicle old', { col: any('#8a2f3a', '#2f6f5a', '#e0a83a', '#3f5fa8'), col2: '#fff0d2', lit: 0 },
      function (b, o) {
    var i, win = o.lit ? C.WIN : '#3f6286';
    b.box(0, 1.5, 0, 4.8, 0.8, 17.6, C.INK); b.box(0, 2.2, 0, 5.4, 2.6, 17, o.col); b.box(0, 4.7, 0, 5.3, 3, 16.8, o.col2);
    b.box(0, 5.1, 0, 5.42, 2, 15.4, win, { glow: o.lit ? 1 : 0 }); for (i = 0; i < 6; i++) b.box(0, 5, -7.75 + i * 3.1, 5.54, 2.3, 0.7, o.col2);
    b.box(0, 7.6, 0, 6, 0.6, 17.8, shade(o.col, -0.25), { t: 'rbox' }); b.box(0, 8.1, 0, 3, 0.7, 15, o.col2);
    b.box(0, 4.55, 0, 5.56, 0.24, 17.1, C.GOLD, { m: 'metal' });
    [5.6, -5.6].forEach(function (z) {
      b.box(0, 0.7, z, 3.6, 0.9, 4.4, C.IRON);
      [1.4, -1.4].forEach(function (d) {
        [-1, 1].forEach(function (s) { b.wheel(s * 2.1, 0.85, z + d, 1.7, 0.36, { col: '#6d7482', hub: '#9aa2ae' }); });
      });
    });
    [-1, 1].forEach(function (s) { b.box(0, 2.4, s * 8.6, 2, 4.8, 0.2, shade(o.col, -0.2)); });
  });
  prop('freightWagon', [5.8, 5.2, 12], 'rail vehicle industry', { col: any('#a8583a', '#5a7a9a', '#7a8a4a'),
      load: any('logs', 'coal', 'crates', 'melons') }, function (b, o, r) {
    var i; b.box(0, 1.5, 0, 4.8, 0.7, 12, C.INK); b.box(0, 2.1, 0, 5.4, 0.4, 11.4, o.col);
    [-1, 1].forEach(function (s) {
      b.box(s * 2.6, 2.4, 0, 0.3, 2, 11.4, o.col); b.box(0, 2.4, s * 5.6, 5.4, 2, 0.3, o.col);
      for (i = -2; i < 3; i++) b.box(s * 2.78, 2.1, i * 2.6, 0.2, 2.5, 0.4, shade(o.col, -0.2));
    });
    [3.8, -3.8].forEach(function (z) {
      [-1, 1].forEach(function (s) { b.wheel(s * 2.1, 0.85, z, 1.7, 0.36, { col: '#6d7482', hub: '#9aa2ae' }); });
    });
    if (o.load === 'logs') [[-1.4, 3.2], [0, 3.2], [1.4, 3.2], [-0.7, 4.5], [0.7, 4.5]].forEach(function (q) {
      b.add('cyl', q[0], q[1], 0, 1.5, 10.6, 1.5, C.TRUNK, { r: [HALF, 0, 0] });
      b.add('cyl', q[0], q[1], 5.28, 1.2, 0.12, 1.2, '#e2b67c', { r: [HALF, 0, 0] });
    });
    else if (o.load === 'crates') [[-1.2, -3.6], [1.2, -3.4], [0, -0.6], [-1.2, 2.4], [1.3, 2.8]].forEach(function (q, n) {
      b.box(q[0], 2.5, q[1], 2.2, 2.2 + (n % 2) * 0.5, 2.2, n % 2 ? C.PALEWOOD : C.WOOD, { dec: 'planks', dw: 1 });
    });
    else {
      if (o.load === 'melons') b.box(0, 2.5, 0, 4.9, 0.8, 10.9, '#e8cf7a');
      for (i = 0; i < 8; i++) {
        var x = (i % 2 ? 1 : -1) * (0.9 + r() * 0.4), z = -4.4 + i * 1.25;
        if (o.load === 'melons') b.add('sph', x, 3.6 + (i % 3) * 0.3, z, 2, 1.8, 2, '#5cb84c', { dec: 'jl_melon', dw: 1 });
        else b.up('pk_rock', x, 2.5, z, 2.8, 2.4, 2.6, i % 2 ? '#2a2d36' : '#3a3e4a', { r: [0, i, 0] });
      }
    }
  });
  prop('bulletTrain', [6, 7.5, 27.4], 'rail vehicle future fast', { col: '#f6f8fb', col2: any('#2f7fd8', '#e8433a', '#23a69a'), lit: 0 },
      function (b, o) {
    b.box(0, 0.9, -4.4, 5.8, 6.6, 19, o.col, { t: 'rbox' }); b.add('sph', 0, 3.9, 4.6, 5.8, 6.5, 18, o.col);
    b.box(0, 0.9, 6.6, 5, 1.6, 8, o.col, { t: 'rbox' }); b.add('sph', 0, 6.35, 7.2, 3.9, 1.95, 6, '#2f4a66');
    b.box(0, 3.9, -5, 5.94, 1.5, 17.4, o.lit ? C.WIN : '#3f5a78', { glow: o.lit ? 1 : 0 });
    for (var i = 0; i < 6; i++) b.box(0, 3.9, -12.2 + i * 2.9, 6.04, 1.5, 0.7, o.col);
    b.box(0, 2.9, -4.4, 5.98, 0.6, 19.1, o.col2);
    [-1, 1].forEach(function (s) { b.add('sph', s * 1.7, 2.9, 11, 0.7, 0.6, 2.6, '#fff6d0', { glow: o.lit ? 1 : 0.3 }); });
    b.box(0, 0.3, -4, 4.4, 0.8, 18, C.IRON);
    [3, -11].forEach(function (z) { [-1, 1].forEach(function (s) { b.wheel(s * 2.1, 0.8, z, 1.6, 0.4, { col: '#6d7482' }); }); });
    b.mark('light', 0, 2.6, 12.6, { col: '#fff6d0' });
  });
  prop('levelCrossing', [20.8, 8.5, 12], 'rail road', { open: 0 }, function (b, o) {
    b.put('track', 0, 0, 0, { len: 12 }); b.box(0, 0.5, 0, 3.6, 0.76, 9, '#565c68');
    [-1, 1].forEach(function (s) {
      b.box(s * 4.2, 0, 0, 3.4, 1.26, 9, '#565c68'); b.push(s * 8, 0, 0, 0, s * HALF, 0); b.up('wedge', 0, 0, 0, 9, 1.26, 4.2, '#565c68'); b.pop();
    });
    [-1, 1].forEach(function (s) {
      b.push(s * 9, 0, s * 5, 0, s > 0 ? PI : 0, 0); b.box(0, 0, 0, 1.4, 2.6, 1.4, '#f7c832'); b.up('cyl', 0, 2.4, -0.3, 0.36, 5.8, 0.36, '#f7f7f3');
      [-0.8, 0.8].forEach(function (x, i) {
        b.add('cyl', x, 5.6, 0.1, 1, 0.3, 1, C.INK, { r: [HALF, 0, 0] });
        b.add('cyl', x, 5.6, 0.2, 0.74, 0.3, 0.74, '#ff4438', { r: [HALF, 0, 0], glow: o.open || i ? 0 : 1 });
      });
      b.box(0, 5.45, -0.1, 1.9, 0.3, 0.3, C.INK);
      b.add('box', 0, 7.4, 0, 3, 0.56, 0.2, '#f7f7f3', { r: [0, 0, 0.6] }); b.add('box', 0, 7.4, 0.06, 3, 0.56, 0.2, '#f7f7f3', { r: [0, 0, -0.6] });
      b.push(0.4, 2, 0.8, 0, 0, o.open ? 1.35 : 0);
      for (var i = 0; i < 6; i++) b.box(0.8 + i * 1.4, -0.2, 0, 1.4, 0.44, 0.3, i % 2 ? '#f7f7f3' : '#e8433a');
      b.box(-0.9, -0.5, 0, 1.4, 1, 0.5, C.IRON); b.pop(); b.pop();
    });
  });
  /* its edge, with the yellow line, is on the +x side */
  prop('platform', [9.4, 10.3, 24], 'rail building town', { len: 24, text: 'HAVEN HALT', col: '#5a9a7a', lit: 0 }, function (b, o) {
    var L = o.len; b.box(0, 0, 0, 8.4, 3.2, L, '#c4b3a2', BRICK); b.box(0, 3.2, 0, 9, 0.4, L, '#d8cfc0', { st: 1 });
    b.box(4, 3.54, 0, 0.8, 0.1, L - 0.08, '#ffd23f');
    [-L * 0.28, L * 0.28].forEach(function (z) {
      b.up('cyl', -1.6, 3.6, z, 0.5, 6, 0.5, o.col); b.rod([-1.6, 8.2, z], [1.4, 9.6, z], 0.3, o.col);
      b.rod([-1.6, 8.2, z], [-4, 9.6, z], 0.3, o.col);
      b.up('cone', 1.4, 9, z, 1.3, 0.56, 1.3, C.IRON); b.add('sph', 1.4, 8.96, z, 0.7, 0.6, 0.7, C.LAMP, { glow: o.lit ? 1 : 0 });
      if (o.lit) b.mark('light', 1.4, 8.8, z, { col: C.LAMP });
    });
    b.box(-0.9, 9.5, 0, 8, 0.44, L * 0.78, o.col); b.box(-0.9, 9.9, 0, 7, 0.4, L * 0.74, shade(o.col, 0.35));
    for (var i = 0; i < 9; i++) b.box(3.12, 8.8, -L * 0.36 + i * L * 0.09, 0.14, 0.9, L * 0.05, C.CREAM);
    b.push(-2.6, 3.6, 0, 0, HALF, 0); b.put('bench', 0, 0, 0, { k: 0.95 }); b.pop(); b.push(-1.6, 7, 0, 0, HALF, 0);
    b.sign(o.text, 0, 0, 0, 6.4, 1.6, 0.3, '#fff8e6', '#2f4f9a'); b.pop();
    [-2.6, 2.6].forEach(function (z) { b.rod([-1.6, 8.4, z], [-1.6, 9.6, z], 0.16, C.IRON); }); b.mark('top', 1.6, 3.6, 0);
  });
  prop('tunnel', [34, 18, 26.9], 'rail road stone backdrop', { col: '#5aa84a', stone: '#a39c92' }, function (b, o) {
    b.push(0, 0, 3.4); b.up('pk_mound', 0, 0, -4, 34, 18, 26, o.col); b.up('pk_portal', 0, 0, -0.4, 17, 14.6, 14, shade(o.col, 0.05));
    b.up('pk_arch', 0, 0, 6.4, 13, 12, 4, o.stone); b.up('pk_portal', 0, 0.04, 6, 8.1, 9.6, 3, '#1d1a22');
    b.up('pk_arch', 0, 0, 8.3, 14, 1.2, 0.5, shade(o.stone, -0.2)); b.box(0, 12, 6.4, 14, 1, 4.6, shade(o.stone, 0.15));
    [-6, 6].forEach(function (x) {
      b.box(x * 1.35, 0, 7.4, 3.6, 5.6, 2.6, shade(o.stone, -0.08)); b.up('pk_rock', x * 1.7, 0, 8.6, 3, 2, 2.6, '#8d929c');
    });
    b.box(0, 9.8, 8.4, 1.6, 2, 0.6, shade(o.stone, 0.25)); b.pop();
  });
  prop('buffers', [5.6, 4.4, 3], 'rail', { col: '#e8433a' }, function (b, o) {
    [-2.1, 2.1].forEach(function (x) {
      b.box(x, 0, -0.6, 0.5, 3.6, 0.5, C.IRON); b.rod([x, 0, -1.6], [x, 2.8, -0.6], 0.4, C.IRON, { t: 'box' });
      b.add('cyl', x * 0.7, 2.7, 0.5, 0.6, 1.2, 0.6, C.STEEL, { r: [HALF, 0, 0] });
      b.add('cyl', x * 0.7, 2.7, 1.1, 1.5, 0.3, 1.5, C.INK, { r: [HALF, 0, 0] });
    });
    b.box(0, 2, -0.2, 5.6, 1.4, 0.6, o.col, { dec: 'candy' }); b.add('cyl', 0, 3.9, -0.3, 0.9, 0.3, 0.9, '#ff4438', { r: [HALF, 0, 0], glow: 1 });
    b.box(0, 3.3, -0.4, 0.3, 0.6, 0.3, C.IRON);
  });


  // ================================================================= the harbour
  /* A hull w wide and len long whose rail is about 0.65 h up amidships and h
     at the bow, with a deck laid inside it at 0.52 h.  Bow to +z. */
  function hull(b, w, h, len, col, deck, o) {
    o = o || {};
    b.up('pk_hull', 0, o.y || 0, 0, w, h, len, col);
    if (deck) b.add('pk_deck', 0, (o.y || 0) + h * (o.at || 0.5), len * 0.012, w * 0.93, h * 0.08, len * 0.92, deck);
  }
  /* a square sail on its yard */
  function sail(b, y, z, w, h, col, dec) {
    b.add('cyl', 0, y + h, z, 0.34, w + 1.2, 0.34, C.DARKWOOD, { r: [0, 0, HALF] });
    b.up('pk_sail', 0, y, z + h * 0.16, w, h, h * 0.42, col, dec ? { dec: dec } : null);
  }

  prop('galleon', [11.2, 34.9, 36.6], 'sea ship pirate landmark big', { col: '#8a5634', stripe: C.GOLD, sail: '#fbf1d8', flag: C.INK, lit: 0 },
      function (b, o) {
    var c = o.col, i;
    hull(b, 10, 9, 32, c, '#c99a62'); b.add('pk_deck', 0, 5.5, 0.4, 10.5, 0.7, 33, o.stripe);
    b.add('pk_deck', 0, 5.58, 0.4, 9.5, 0.68, 31.4, '#c99a62');
    b.box(0, 4, -12.6, 8.6, 6.4, 7.2, c); b.box(0, 10.2, -12.6, 9.2, 0.6, 7.6, o.stripe); b.box(0, 7.4, -12.6, 8.9, 0.4, 7.3, o.stripe);
    [-2.6, 0, 2.6].forEach(function (x) { b.box(x, 8.1, -16.2, 1.6, 1.5, 0.3, o.lit ? C.WIN : '#7fb4d8', { glow: o.lit ? 1 : 0 }); });
    for (i = 0; i < 5; i++) [-1, 1].forEach(function (s) {
      b.box(s * 4.75, 3.9, -7 + i * 3.4, 0.5, 1.2, 1.4, C.DARKWOOD);
      b.add('cyl', s * 5.1, 4.4, -7 + i * 3.4, 0.6, 1, 0.6, C.INK, { r: [0, 0, HALF] });
    });
    [[-6, 25, 8.6], [2.6, 29, 9.4], [10, 21, 7]].forEach(function (m, n) {
      b.up('cyl', 0, 4.4, m[0], 0.7, m[1], 0.7, C.DARKWOOD); sail(b, 4.4 + m[1] * 0.22, m[0] + 0.3, m[2], m[1] * 0.34, o.sail);
      sail(b, 4.4 + m[1] * 0.64, m[0] + 0.3, m[2] * 0.76, m[1] * 0.24, n === 1 ? shade(o.sail, -0.06) : o.sail);
    });
    b.rod([0, 5.4, 12.8], [0, 11.4, 20], 0.5, C.DARKWOOD); b.push(0, 33.6, 2.6, 0, -HALF, 0);
    b.mover('flag', 0, 0, 0, { swing: 0.16, rate: 0.6 }, function () {
      b.add('flag', 1.9, 0, 0, 3.8, 2.6, 0.5, o.flag); b.add('skullface', 1.9, 0.05, 0.12, 1.1, 1.2, 0.5, '#f7f7f3');
    });
    b.pop(); b.up('cyl', 0, 23, 2.6, 2.4, 1.3, 2.4, c);
    b.mark('top', 0, 5.9, 0); b.mark('light', 0, 9, -16.4, { col: '#ffd77e' });
  });
  prop('sailboat', [4.6, 14.8, 12], 'sea boat', { col: any('#f7f7f3', '#e8433a', '#2f7fd8'), sail: any('#ffffff', '#ffd23f', '#ff8a7a', '#8fd8d0') },
      function (b, o) {
    hull(b, 4.6, 3.4, 12, o.col, '#d9ab6c', { at: 0.55 }); b.up('cyl', 0, 1.7, 0.8, 0.3, 13, 0.3, '#f4f1e6');
    b.rod([0, 3.4, 0.6], [0, 3.2, -5], 0.24, '#f4f1e6');
    b.add('wedge', 0, 8.6, -1.86, 0.12, 10, 5.2, o.sail, { r: [0, PI, 0] }); b.add('wedge', 0, 7.5, 2.7, 0.12, 8, 3.6, shade(o.sail, -0.08));
    b.box(0, 5, -1.8, 0.2, 0.5, 4.2, shade(o.sail, -0.35)); b.add('tri', 0, 14.4, 0.35, 0.8, 0.9, 0.1, '#e8433a', { r: [0, HALF, -HALF] });
    b.rod([0, 1.6, -5.6], [0, 3.2, -5.4], 0.2, C.WOOD); b.box(0, 1.7, -2.4, 3, 0.7, 0.9, C.WOOD); b.mark('seat', 0, 2.4, -2.4);
  });
  prop('rowboat', [9.4, 2.6, 8.8], 'sea boat small water', { col: any('#3f8fd0', '#e8433a', '#4aa86a'), oars: 1 }, function (b, o) {
    hull(b, 4.2, 2.6, 8.8, o.col, C.PALEWOOD, { at: 0.2 }); [-2, 0.6].forEach(function (z) { b.box(0, 1.2, z, 3.3, 0.24, 1, '#d9ab6c'); });
    b.box(0, 1.05, 2.8, 2.2, 0.24, 0.9, '#d9ab6c');
    if (o.oars) [-1, 1].forEach(function (s) {
      b.rod([s * 0.6, 2.1, -0.9], [s * 3.8, 1, 0.5], 0.18, C.PALEWOOD);
      b.add('box', s * 4, 0.95, 0.6, 1.3, 0.12, 0.6, '#ffffff', { r: [0, s * 0.4, -s * 0.3] });
    });
    b.mark('seat', 0, 1.44, -2); b.mark('seat', 0, 1.44, 0.6);
  });
  prop('tugboat', [6.8, 10, 13.2], 'sea boat harbour', { col: any('#d8392f', '#2f6f9a'), lit: 0 }, function (b, o) {
    hull(b, 6.4, 4.6, 13, o.col, '#c99a62', { at: 0.58 }); b.add('pk_deck', 0, 0.55, 0.1, 5.4, 1, 11, C.INK);
    for (var i = 0; i < 4; i++) [-1, 1].forEach(function (s) {
      b.add('torus', s * (3.24 - (i === 3 ? 0.7 : (i ? 0 : 0.2))), 2.1, -4 + i * 2.7, 1.6, 1.7, 1.6, C.TYRE, { r: [0, 0, HALF] });
    });
    b.add('torus', 0, 3.7, 6.5, 2, 2, 2, C.TYRE, { r: [HALF, 0, 0] });
    b.box(0, 2.8, -0.6, 3.8, 2, 5.6, '#fdf8ea', { t: 'rbox' }); b.box(0, 4.7, 0.8, 3.2, 2.4, 2.6, '#fdf8ea', { t: 'rbox' });
    b.box(0, 5.3, 0.8, 3.3, 1.2, 2.72, o.lit ? C.WIN : '#3f6286', { glow: o.lit ? 1 : 0 });
    [[-1.6, 2.1], [1.6, 2.1], [-1.6, -0.5], [1.6, -0.5], [0, 2.16]].forEach(function (q) { b.box(q[0], 5.2, q[1], 0.26, 1.4, 0.26, '#fdf8ea'); });
    b.box(0, 7, 0.8, 3.8, 0.36, 3.2, o.col, { t: 'rbox' });
    b.up('cyl', 0, 4.6, -2, 1.7, 3.8, 1.7, '#ffb81f'); b.up('cyl', 0, 6.7, -2, 1.8, 0.8, 1.8, '#fdf8ea');
    b.up('cyl', 0, 8, -2, 1.86, 0.6, 1.86, C.INK); b.up('cyl', 0, 7.3, 0.8, 0.24, 2.4, 0.24, C.STEEL);
    b.up('sph', 0, 9.5, 0.8, 0.5, 0.5, 0.5, '#ff5a4a', { glow: 0.8 });
    b.mark('smoke', 0, 8.7, -2); b.mark('seat', 0, 3, 3.6);
  });
  prop('ferry', [11, 18.8, 32], 'sea ship harbour big', { col: '#2f5fa8', col2: '#e8433a', text: 'ISLAND FERRY', lit: 0 }, function (b, o) {
    var win = o.lit ? C.WIN : '#3f6286', g = { glow: o.lit ? 1 : 0 }, i;
    hull(b, 11, 7.4, 32, o.col, '#5d9a8a', { at: 0.62 }); b.add('pk_deck', 0, 0.7, 0.1, 9.6, 1.4, 28.6, o.col2);
    b.box(0, 4.6, -2.6, 9, 4, 22, '#ffffff', { t: 'rbox' }); b.box(0, 8.6, -3.4, 8.2, 3.4, 17.4, '#ffffff', { t: 'rbox' });
    b.box(0, 5.9, -2.6, 9.14, 1.5, 19.6, win, g); b.box(0, 9.7, -3.4, 8.34, 1.4, 15.2, win, g);
    for (i = 0; i < 7; i++) {
      b.box(0, 5.8, -11.2 + i * 2.86, 9.24, 1.7, 0.7, '#ffffff'); if (i < 6) b.box(0, 9.6, -9.6 + i * 2.5, 8.44, 1.6, 0.6, '#ffffff');
    }
    b.box(0, 12, 2, 6.8, 2.6, 4.4, '#ffffff', { t: 'rbox' }); b.box(0, 12.7, 2, 6.94, 1.2, 4.54, win, g); b.box(0, 14.5, 1.8, 7.4, 0.4, 5.2, o.col);
    b.box(0, 8.4, -2.6, 9.6, 0.3, 22.4, o.col2);
    b.up('cyl', 0, 11.6, -6.6, 3, 5, 3, o.col2); b.up('cyl', 0, 15, -6.6, 3.1, 0.8, 3.1, '#ffffff');
    b.up('cyl', 0, 16.4, -6.6, 3.14, 0.6, 3.14, C.INK); b.up('cyl', 0, 14.8, 2, 0.3, 4, 0.3, C.STEEL);
    sides(b, 5.08, function (s) { b.sign(o.text, s * 2.2, 2.6, 0, 11, 1.5, 0.3, o.col, '#ffffff'); });
    [-1, 1].forEach(function (s) { [-9, -4].forEach(function (z) { b.add('sph', s * 4.7, 9.2, z, 0.9, 1, 3.2, '#ff8a2a'); }); });
    b.mark('smoke', 0, 17.2, -6.6, { size: 1.6 }); b.mark('top', 0, 5, 10);
  });
  prop('submarine', [6.8, 9.7, 16.9], 'sea ship vehicle', { col: any('#ffc926', '#ff7f5a', '#3fb0c0'), lit: 1 }, function (b, o) {
    b.push(0, 3.1, 0); b.add('sph', 0, 0, 5, 5.6, 5.6, 5.6, o.col); b.add('cyl', 0, 0, -0.4, 5.6, 10.8, 5.6, o.col, { r: [HALF, 0, 0] });
    b.add('pk_taper', 0, 0, -7, 5.6, 3, 5.6, o.col, { r: [-HALF, 0, 0] });
    [3.6, -4.6].forEach(function (z) { b.add('torus', 0, 0, z, 6.1, 1.6, 6.1, shade(o.col, -0.18), { r: [HALF, 0, 0] }); });
    b.add('sph', 0, 0.3, 6.6, 3.2, 3.2, 2.6, '#bfe8f8', { m: 'glass', glow: o.lit ? 0.4 : 0 });
    b.add('torus', 0, 0.15, 7.1, 4.3, 2.2, 4.3, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
    sides(b, 2.66, function () {
      [-2, 0.6, 3].forEach(function (x) {
        b.add('cyl', x, 0.4, 0, 1.5, 0.4, 1.5, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
        b.add('cyl', x, 0.4, 0.08, 1.05, 0.4, 1.05, o.lit ? C.WIN : '#7fb4d8', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0 });
      });
    });
    b.box(0, 2.3, -0.6, 2.4, 2.6, 4.2, o.col, { t: 'pk_plump' }); b.box(0, 4.6, -0.6, 2.8, 0.34, 4.6, shade(o.col, -0.18), { t: 'rbox' });
    b.up('cyl', 0, 4.8, -1.4, 0.36, 1.7, 0.36, C.STEEL); b.add('cyl', 0, 6.4, -1.1, 0.44, 1, 0.44, C.STEEL, { r: [HALF, 0, 0] });
    b.add('cyl', 0, 6.4, -0.58, 0.32, 0.14, 0.32, '#7af0ff', { r: [HALF, 0, 0], glow: 0.8 });
    b.box(0, -0.16, -7.4, 6.8, 0.32, 1.8, shade(o.col, -0.18)); b.box(0, 0, -7.4, 0.32, 3.2, 1.8, shade(o.col, -0.18));
    b.mover('screw', 0, 0, -8.7, { spin: 5, axis: 'z' }, function () {
      b.add('cyl', 0, 0, 0, 0.8, 0.8, 0.8, C.GOLD, { r: [HALF, 0, 0] });
      [0, 1, 2].forEach(function (i) { b.add('prop', 0, 0, -0.1, 3.4, 0.9, 0.24, C.GOLD, { r: [0, 0, i * PI / 3], m: 'metal' }); });
    });
    b.pop();
    b.mark('light', 0, 3.4, 8, { col: '#bfe8f8' }); b.mark('bubbles', 0, 3, -8.8);
  });
  prop('raft', [6.6, 7.5, 7.5], 'sea boat pirate wood', { col: '#b98250', cloth: '#f7eed8' }, function (b, o) {
    for (var i = 0; i < 6; i++) b.add('cyl', -2.6 + i * 1.04, 0.5, (i % 2) * 0.3, 1, 7.2, 1, i % 2 ? o.col : shade(o.col, -0.1), { r: [HALF, 0, 0] });
    [-2.2, 2.2].forEach(function (z) { b.box(0, 0.94, z, 6.6, 0.3, 0.4, '#e0c48a'); }); b.up('cyl', 0, 0.9, -0.4, 0.3, 6.6, 0.3, C.DARKWOOD);
    sail(b, 2.6, -0.3, 3.6, 3.8, o.cloth); b.box(-1.8, 1, -2, 1.3, 1.2, 1.3, C.PALEWOOD, { dec: 'planks', dw: 1 }); b.mark('seat', 1.4, 1, 1.4);
  });
  prop('shipwreck', [14, 14.7, 20.6], 'sea ship pirate old', { col: '#6e5242' }, function (b, o) {
    b.push(0, 0.6, 0, 0.08, 0, 0.3); b.up('pk_hull', 0, 0, 0, 9, 8, 20, o.col); b.add('pk_deck', 0, 3.4, 0.3, 8.3, 0.6, 18.4, shade(o.col, 0.2));
    [3, -0.8, -4.6].forEach(function (z) { b.up('pk_portal', 3.9, 4.2, z, 1.6, 1.7, 1.5, '#1f1a1c', { r: [0, HALF, 0] }); });
    b.rod([0, 3.4, 2], [0.6, 14.6, 2.6], 0.7, C.DARKWOOD); b.rod([-2.6, 10.6, 2.4], [3.2, 11.4, 2.4], 0.34, C.DARKWOOD);
    b.up('pk_sail', -0.8, 7, 2.9, 3.2, 3.9, 1.2, '#d8cdb4', { r: [0, 0.2, 0.12] }); b.rod([0, 3.2, -5], [-2.4, 7.4, -7.4], 0.6, C.DARKWOOD); b.pop();
    b.up('pk_mound', 0, 0, 0, 14, 1.7, 20, '#e6d29c'); b.up('pk_rock', -4.8, 0.4, 4, 2.6, 1.8, 2.4, '#8d929c');
    b.add('star', 3.4, 0.44, 5.6, 1.4, 1.35, 0.3, '#ff8a4a', { r: [-1.36, 0, 0] });
  });
  /* its deck at y = 0, its legs in the water */
  prop('dock', [7.6, 6.8, 19.9], 'sea wood deck harbour', { len: 20, w: 7, col: '#b98a5c', legs: 5 }, function (b, o) {
    var n = max(2, Math.round(o.len / 1.7)), i, m = max(1, Math.round(o.len / 6));
    for (i = 0; i < n; i++) b.box(0, -0.4, -o.len / 2 + (i + 0.5) * o.len / n, o.w, 0.4, o.len / n - 0.12, i % 3 ? o.col : shade(o.col, 0.1));
    [-1, 1].forEach(function (s) {
      b.box(s * o.w * 0.36, -0.9, 0, 0.5, 0.56, o.len - 0.4, shade(o.col, -0.3));
      for (i = 0; i <= m; i++) b.up('cyl', s * (o.w / 2 - 0.1), -o.legs, -o.len / 2 + 0.7 + i * (o.len - 1.4) / m, 0.8, o.legs
          + (i === m || i === 0 ? 1.8 : 0.4), 0.8, shade(o.col, -0.22));
    });
    b.mark('top', 0, 0, 0);
  });
  prop('lighthouse', [9, 26.7, 9], 'sea building landmark light', { col: '#e8433a', lit: 0 }, function (b, o) {
    b.up('pk_rock', 0, 0, 0, 9, 2.6, 9, '#8d929c'); b.up('cyl', 0, 1.8, 0, 7, 1, 7, '#c9ced6'); var y = 2.8, i;
    for (i = 0; i < 5; i++) { b.up('pk_taper', 0, y, 0, 6 - i * 0.62, 3.7, 6 - i * 0.62, i % 2 ? '#fdf8ea' : o.col); y += 3.6; }
    b.up('cyl', 0, y, 0, 5, 0.5, 5, C.INK);
    for (i = 0; i < 8; i++) b.up('cyl', sin(i * PI / 4) * 2.2, y + 0.4, cos(i * PI / 4) * 2.2, 0.16, 1.2, 0.16, C.INK);
    b.add('torus', 0, y + 1.6, 0, 4.7, 0.8, 4.7, C.INK);
    b.up('cyl', 0, y + 0.4, 0, 2.8, 3, 2.8, o.lit ? '#fff3b8' : '#a9cbdc', { glow: o.lit ? 0.9 : 0, m: o.lit ? null : 'glass' });
    b.up('cone', 0, y + 3.3, 0, 3.9, 2.2, 3.9, o.col); b.up('sph', 0, y + 5.2, 0, 0.7, 0.7, 0.7, C.GOLD, { m: 'metal' });
    if (o.lit) b.mover('beam', 0, y + 1.9, 0, { spin: 0.8 }, function () {
      [0, PI].forEach(function (t) {
        b.push(0, 0, 0, 0, t, 0); b.add('pk_taper', 0, 0, 8, 5, 14, 3.4, '#fff6c8', { r: [-HALF, 0, 0], a: 0.22, glow: 1 }); b.pop();
      });
    });
    door(b, 0, 2.8, 2.62, 1.9, 3.6, '#2f5fa8', { round: 1, glass: 0, step: 0 });
    [8, 15].forEach(function (h, n) { b.up('pk_portal', 0, h, 2.46 - n * 0.42, 1, 1.5, 0.4, o.lit ? C.WIN : '#3f6286', { glow: o.lit ? 1 : 0 }); });
    b.mark('light', 0, y + 1.9, 0, { col: '#fff3b8' });
  });
  prop('buoy', [3.4, 6.2, 3.3], 'sea light small', { col: '#e8433a', lit: 1 }, function (b, o) {
    b.mover('buoy', 0, 0.8, 0, { swing: 0.12, rate: 0.3, axis: 'z' }, function () {
      b.up('cyl', 0, -0.8, 0, 3.4, 1.3, 3.4, o.col); b.up('pk_taper', 0, 0.4, 0, 2.6, 3, 2.6, o.col);
      b.up('pk_taper', 0, 1.3, 0, 2.5, 0.9, 2.5, '#ffffff'); b.up('cyl', 0, 3.3, 0, 1.2, 0.3, 1.2, C.INK);
      b.up('sph', 0, 3.5, 0, 1, 1.1, 1, o.lit ? '#ffe27a' : '#f4e6b0', { glow: o.lit ? 1 : 0 });
      b.add('torus', 0, 5, 0, 0.8, 0.5, 0.8, C.INK, { r: [HALF, 0, 0] });
    });
    b.mark('light', 0, 4.8, 0, { col: '#ffe27a' });
  });
  prop('anchor', [5.5, 6.6, 1], 'sea pirate giant', { col: '#5d6b80' }, function (b, o) {
    b.push(0, 0.1, 0); b.box(0, 0.5, 0, 0.7, 4.8, 0.7, o.col); b.add('torus', 0, 5.7, 0, 1.6, 1.2, 1.6, o.col, { r: [HALF, 0, 0] });
    b.box(0, 4, 0, 3, 0.6, 0.8, C.WOOD); b.add('arch', 0, 1.15, 0, 4.6, 2.3, 0.7, o.col, { r: [0, 0, PI] });
    [-1, 1].forEach(function (s) { b.add('tri', s * 2, 2.3, 0, 1.2, 1.2, 0.5, o.col, { r: [0, 0, s * 0.25] }); });
    b.add('sph', 0, 0.35, 0, 1, 0.9, 0.9, o.col); b.pop(); b.rod([0.4, 5.4, 0.2], [2, 2.4, 0.4], 0.24, '#d9bb80');
  });
  prop('seaStack', [10, 16.6, 9], 'sea stone backdrop', { col: '#8c8178', top: '#5aa84a' }, function (b, o, r) {
    [[0, 0, 7, 16], [2.9, 1.2, 4, 10], [-3, 0.9, 3.6, 7]].forEach(function (q, i) {
      b.up('hexprism', q[0], 0, q[1], q[2], q[3] * 0.6, q[2] * 0.87, shade(o.col, i * -0.06));
      b.up('hexprism', q[0] + 0.2, q[3] * 0.56, q[1], q[2] * 0.9, q[3] * 0.44, q[2] * 0.78, shade(o.col, 0.08 - i * 0.05), { r: [0, 0.5, 0] });
      b.up('hexprism', q[0] + 0.2, q[3], q[1], q[2] * 0.98, 0.6, q[2] * 0.85, o.top, { r: [0, 0.5, 0] });
    });
    b.up('cyl', 0, 0, 0.4, 10, 0.2, 9, '#f4fbff', { a: 0.8 }); void r;
  });
  prop('island', [30, 11.3, 24], 'sea beach backdrop big', { col: '#5fb552', sand: '#f0dca4', palms: 2 }, function (b, o) {
    b.up('pk_mound', 0, 0, 0, 30, 2.6, 24, o.sand); b.up('pk_mound', -1, 1, -1, 19, 5, 15, o.col);
    [[-3, 0.6, 1], [3.4, 1.4, 0.8], [0.6, -3.4, 0.9]].slice(0, max(0, o.palms)).forEach(function (q, i) {
      b.put('palm', q[0], 3.2 - i * 0.4, q[1], { k: 0.75 * q[2], yaw: i * 2.2 });
    });
    b.up('pk_rock', 8, 1, 4, 3, 2, 2.6, '#8d929c');
  });
  prop('beachHut', [6, 8.7, 6.2], 'beach building small', { col: any('#ff8a7a', '#5ab8d8', '#ffd23f', '#8fca75'), roof: '#fff8ea' }, function (b, o) {
    b.box(0, 0, 0, 5.8, 0.6, 5.8, C.PALEWOOD); b.push(0, 0, 0, 0, HALF, 0); b.box(0, 0.6, 0, 5, 5, 4.8, o.col, { dec: 'ea24_barnboards', dw: 1 });
    pitched(b, 5.6, 5, 2.7, 4.8, o.col, o.roof, { over: 0.5, rows: 1, t: 0.3 }); b.pop(); b.box(0, 0.7, 2.45, 2.6, 4.5, 0.2, o.roof);
    b.box(0, 0.8, 2.54, 2.1, 4.2, 0.2, shade(o.col, -0.25)); b.add('cyl', 0, 6.5, 2.46, 1, 0.2, 1, o.roof, { r: [HALF, 0, 0] });
    b.add('sph', 0.8, 2.7, 2.7, 0.24, 0.24, 0.24, C.GOLD);
  });
  prop('parasol', [6.3, 7.5, 6.3], 'beach summer', { col: any('#e8433a', '#2f8fd0', '#ffb02e', '#42a04b') }, function (b, o) {
    b.up('pk_mound', 0, 0, 0, 2, 0.5, 2, '#f0dca4'); b.push(0, 0, 0, 0, 0, 0.1); b.up('cyl', 0, 0, 0, 0.26, 7, 0.26, '#f4f1e6');
    b.up('cone', 0, 5.6, 0, 6.3, 1.7, 6.3, o.col, { dec: 'xm_parachute', dw: 1 }); b.up('sph', 0, 7.1, 0, 0.4, 0.4, 0.4, '#f4f1e6'); b.pop();
  });
  prop('deckchair', [2.7, 4.5, 4.1], 'beach summer furniture', { col: any('#2f8fd0', '#e8433a', '#42a04b', '#ffb02e') }, function (b, o) {
    [-1.2, 1.2].forEach(function (x) {
      b.rod([x, 0, 2], [x, 4.3, -1.9], 0.26, C.PALEWOOD, { t: 'box' });
      b.rod([x * 0.86, 0, -1.8], [x * 0.86, 2.4, 1.2], 0.24, C.PALEWOOD, { t: 'box' });
    });
    b.rod([-1.2, 4.2, -1.8], [1.2, 4.2, -1.8], 0.24, C.PALEWOOD); b.rod([-1.1, 1.4, 0.8], [1.1, 1.4, 0.8], 0.24, C.PALEWOOD);
    b.rod([0, 4.2, -1.7], [0, 1.5, -0.3], 2, o.col, { t: 'box', d: 0.14, dec: 'xm_parachute', dw: 1 });
    b.rod([0, 1.55, -0.4], [0, 1.6, 0.9], 2, o.col, { t: 'box', d: 0.14, dec: 'xm_parachute', dw: 1 }); b.mark('seat', 0, 1.7, 0.2);
  });
  prop('sandcastle', [6, 5.9, 6], 'beach summer castle small', { col: '#eccf8a' }, function (b, o) {
    var c = o.col, i; b.up('pk_mound', 0, 0, 0, 6, 0.6, 6, shade(c, 0.1));
    [[-1.6, -1.6], [1.6, -1.6], [-1.6, 1.6], [1.6, 1.6]].forEach(function (q) {
      b.up('cyl', q[0], 0.1, q[1], 1.5, 2.4, 1.5, c);
      for (i = 0; i < 4; i++) b.box(q[0] + sin(i * HALF + 0.785) * 0.54, 2.44, q[1] + cos(i * HALF + 0.785) * 0.54, 0.44, 0.4, 0.44, shade(c, 0.08));
    });
    b.box(0, 0.2, 0, 3.2, 1.7, 3.2, shade(c, -0.08)); b.up('cyl', 0, 1.8, 0, 1.9, 2, 1.9, c); b.up('cone', 0, 3.7, 0, 2.2, 1.3, 2.2, shade(c, 0.12));
    b.up('pk_portal', 0, 0.3, 1.52, 0.9, 1.2, 0.3, shade(c, -0.45)); b.up('cyl', 0, 4.9, 0, 0.08, 1, 0.08, C.WOOD);
    b.add('tri', 0.36, 5.6, 0, 0.6, 0.7, 0.08, '#e8433a', { r: [0, 0, -HALF] });
    b.up('fan', 1.4, 0.3, 2.4, 0.9, 0.7, 0.16, '#ff9ec7', { r: [-0.4, 0, 0] });
  });
  prop('surfboard', [2.2, 8.5, 1.6], 'beach summer sport', { col: any('#ff6fa5', '#ffd23f', '#52b6ea', '#8fca45') }, function (b, o) {
    b.up('pk_mound', 0, 0, 0, 2.2, 0.4, 1.6, '#f0dca4'); b.push(0, 0, 0, -0.06, 0, 0); b.add('sph', 0, 4.3, 0, 2.1, 8.5, 0.5, o.col);
    b.add('sph', 0, 4.3, 0.06, 0.5, 8.2, 0.5, '#ffffff'); b.add('flower', 0, 5.8, 0.28, 1.2, 1.15, 0.1, '#ffffff'); b.pop();
  });
  prop('lifeguard', [5, 10.5, 5.1], 'beach summer sea', { col: '#e8433a' }, function (b, o) {
    [[-1.7, 1.7], [1.7, 1.7], [-1.7, -1.7], [1.7, -1.7]].forEach(function (q) {
      b.rod([q[0] * 1.3, 0, q[1] * 1.3], [q[0], 6, q[1]], 0.4, '#fdf8ea', { t: 'box' });
    });
    b.box(0, 5.8, 0, 4.4, 0.4, 4.4, C.PALEWOOD); b.box(0, 6.2, -0.8, 2.4, 1.2, 1.6, o.col, { t: 'rbox' });
    b.box(0, 7.2, -1.5, 2.4, 2, 0.4, o.col, { t: 'rbox' });
    for (var i = 0; i < 5; i++) b.box(0, 0.8 + i * 1.1, 2.16 - i * 0.1, 4.3 - i * 0.18, 0.24, 0.3, C.PALEWOOD);
    [-2, 2].forEach(function (x) {
      b.box(x, 6.2, -1.9, 0.24, 4, 0.24, '#fdf8ea'); b.rod([x, 6.2, 1.8], [x, 10, 0.6], 0.24, '#fdf8ea', { t: 'box' });
    });
    b.add('box', 0, 10.2, -0.6, 5, 0.24, 3.4, o.col, { r: [-0.1, 0, 0], dec: 'xm_parachute', dw: 1 }); b.put('lifebelt', 0, 3, 2.3, { k: 0.7 });
    b.mark('seat', 0, 7.4, -0.6);
  });
  prop('lifebelt', [3, 3, 0.8], 'sea beach small rescue', { col: '#ff6a3a' }, function (b, o) {
    b.add('torus', 0, 1.5, 0, 3, 3.6, 3, '#ffffff', { r: [HALF, 0, 0] });
    for (var i = 0; i < 4; i++) {
      var a = i * HALF + 0.785; b.add('box', sin(a) * 1.2, 1.5 + cos(a) * 1.2, 0, 0.66, 0.82, 0.84, o.col, { r: [0, 0, -a] });
    }
  });
  prop('lobsterPot', [3.1, 2.1, 4.5], 'sea harbour small', { col: '#b98a5c' }, function (b, o) {
    b.box(0, 0, 0, 3, 0.2, 3.6, o.col); b.up('pk_half', 0, 0.16, 0, 2.7, 1.86, 3.3, '#7fae9a', { a: 0.5, dec: 'netting', dw: 1 });
    [-1.7, 0, 1.7].forEach(function (z) { b.add('arch', 0, 1.1, z, 2.9, 2, 0.3, o.col); });
    b.rope([1.2, 1.6, 1], [1.24, 0.7, 2.2], 0.14, '#d9bb80', { sag: 0.4, n: 4 }); b.up('sph', 1.2, 0, 2.2, 0.9, 0.9, 0.9, '#ff8a2a');
  });
  prop('bollard', [1.7, 2.1, 1.6], 'sea harbour small street', { col: '#4a5262' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.5, 0.3, 1.5, shade(o.col, -0.2)); b.up('pk_taper', 0, 0.2, 0, 1.3, 1.4, 1.3, o.col);
    b.up('sph', 0, 1.3, 0, 1.7, 0.8, 1.7, o.col); b.add('torus', 0, 0.8, 0, 1.6, 1.4, 1.6, '#e0c48a');
  });
  prop('cannon', [4.4, 3.6, 5.8], 'pirate sea castle old', { col: '#3f4654', wood: C.WOOD }, function (b, o) {
    b.box(0, 0.8, -0.8, 2, 1, 3.6, o.wood); b.box(-0.8, 1.6, -0.2, 0.4, 0.9, 2.2, o.wood); b.box(0.8, 1.6, -0.2, 0.4, 0.9, 2.2, o.wood);
    b.add('cyl', 0, 1.1, 0.2, 0.46, 3, 0.46, C.IRON, { r: [0, 0, HALF] }); b.wheel(-1.4, 1.1, 0.2, 2.2, 0.4, { spokes: 1, col: C.DARKWOOD });
    b.wheel(1.4, 1.1, 0.2, 2.2, 0.4, { spokes: 1, col: C.DARKWOOD }); b.push(0, 2.3, 0, -0.2, 0, 0);
    b.add('pk_taper', 0, 0, 0.5, 1.7, 4.6, 1.7, o.col, { r: [HALF, 0, 0], m: 'metal' });
    b.add('torus', 0, 0, 2.7, 1.6, 1.4, 1.6, o.col, { r: [HALF, 0, 0], m: 'metal' });
    b.add('cyl', 0, 0, 2.86, 0.76, 0.1, 0.76, C.INK, { r: [HALF, 0, 0] }); b.add('sph', 0, 0, -1.9, 1.6, 1.6, 1, o.col, { m: 'metal' }); b.pop();
    [[1.7, -1.8], [2.3, -1.2], [2, -2.4]].forEach(function (q) { b.up('sph', q[0], 0, q[1], 0.9, 0.9, 0.9, o.col); }); b.mark('fire', 0, 2.9, 3.2);
  });
  prop('chest', [3.3, 3.9, 2.9], 'pirate treasure small', { col: '#a0653a', trim: C.GOLD, open: 1 }, function (b, o) {
    b.box(0, 0, 0, 3.2, 1.7, 2.2, o.col, { dec: 'planks', dw: 1 });
    [-1.45, 1.45].forEach(function (x) { b.box(x, 0, 0, 0.4, 1.76, 2.32, o.trim, { m: 'metal' }); });
    b.box(0, 1.5, 0, 3.3, 0.26, 2.3, o.trim, { m: 'metal' });
    b.push(0, 1.74, -1.1, o.open ? -1.05 : 0, 0, 0); b.up('pk_half', 0, 0, 1.1, 2.2, 1.1, 3.2, o.col, { r: [0, HALF, 0] });
    [-1.45, 0, 1.45].forEach(function (x) { b.up('pk_half', x, -0.04, 1.1, 2.34, 1.2, x ? 0.4 : 0.3, o.trim, { r: [0, HALF, 0], m: 'metal' }); });
    b.box(0, -0.4, 2.2, 0.7, 0.8, 0.2, o.trim, { m: 'metal' }); b.box(0, -0.1, 1.1, 3, 0.12, 2, '#6a3f28'); b.pop();
    if (o.open) {
      b.box(0, 1.2, 0, 2.6, 0.62, 1.7, C.GOLD, { dec: 'sp_coins', dw: 1 });
      [[-0.7, 0.3], [0.5, 0.4], [0, -0.1], [0.9, -0.2], [-0.3, 0.5]].forEach(function (q, i) {
        b.add(i === 1 ? 'gem' : 'cyl', q[0], 1.92 + (i % 2) * 0.1, q[1], i === 1 ? 0.6 : 0.7, i === 1 ? 0.5 : 0.14, i === 1 ? 0.6 : 0.7, i === 1
            ? '#ff4a6a' : C.GOLD, { r: [0.3 * i, 0, 0.2], m: 'metal' });
      });
      b.mark('light', 0, 2.4, 0, { col: '#ffd84a' });
    }
  });
  prop('whaleTail', [9.4, 6.6, 4.2], 'sea nature', { col: '#4a7fb0' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 8, 0.16, 4, '#f4fbff', { a: 0.85 }); b.up('pk_taper', 0, 0, 0, 2.6, 4.6, 2, o.col);
    [-1, 1].forEach(function (s) { b.add('leaf', s * 2.2, 5, 0, 2.8, 5.2, 0.6, o.col, { r: [0, 0, -s * 1.28] }); });
    b.add('sph', 0, 4.4, 0, 1.9, 1.5, 1.2, o.col);
    [[-2.6, 1], [2.4, 1.2], [0.4, 1.7]].forEach(function (q) { b.up('sph', q[0], 0, q[1], 1.2, 0.7, 1, '#ffffff'); }); b.mark('water', 0, 0.4, 0);
  });
  prop('sharkFin', [2.6, 2.8, 5], 'sea nature small', { col: '#6d8296' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2.6, 0.14, 5, '#f4fbff', { a: 0.8 }); b.add('wedge', 0, 1.4, 0.2, 0.5, 2.8, 2.8, o.col);
    b.up('sph', 0, 0, 1.6, 1, 0.5, 1.4, '#ffffff');
  });
  prop('bottleMessage', [3.8, 1.7, 1.4], 'sea small treasure', { col: '#7fd0b0' }, function (b, o) {
    b.push(0, 0.9, 0, 0, 0, HALF - 0.15); b.up('cyl', 0, -1.4, 0, 1.4, 2, 1.4, o.col, { m: 'glass', a: 0.5 });
    b.up('pk_taper', 0, 0.6, 0, 1.4, 0.7, 1.4, o.col, { m: 'glass', a: 0.5 }); b.up('cyl', 0, 1.2, 0, 0.6, 0.7, 0.6, o.col, { m: 'glass', a: 0.5 });
    b.up('cyl', 0, 1.75, 0, 0.5, 0.5, 0.5, C.WOOD); b.up('cyl', 0, -1.2, 0, 0.7, 1.7, 0.7, '#fff3d2');
    b.add('torus', 0, -0.4, 0, 0.84, 0.6, 0.84, '#e8433a'); b.pop();
  });


  // ===================================================================== the sky
  /* The grass is at y = 0 and everything else hangs under it. */
  prop('skyIsland', [14, 19.1, 14], 'sky nature deck big', { col: '#5fb84f', rock: '#9a8674', tree: any('oak', 'pine', 'cherryTree', '') },
      function (b, o) {
    b.box(0, -1.5, 0, 14, 1.5, 14, o.col, { t: 'cyl', st: 1 }); b.up('cyl', 0, -2.6, 0, 13, 1.3, 13, '#8a5f42');
    b.add('pk_peak', 0, -7.4, 0, 13.6, 10, 13.6, o.rock, { r: [PI, 0, 0] });
    b.add('pk_peak', 2.6, -7, 1.6, 7, 7.6, 7, shade(o.rock, -0.12), { r: [PI, 1, 0] });
    b.add('pk_peak', -3, -5.6, -1.6, 6, 5.6, 6, shade(o.rock, 0.08), { r: [PI, 2, 0] });
    if (o.tree) b.put(o.tree, 2.2, -0.02, -2.4, { k: 0.62 }); b.up('pk_rock', -3.4, -0.02, 2.4, 1.8, 1.1, 1.6, '#a9adb6'); b.mark('top', 0, 0, 0);
  });
  prop('cloud', [13.2, 5.8, 6.7], 'sky weather air', { col: '#ffffff' }, function (b, o) {
    [[0, 2.9, 0, 7, 5.8, 6.4, 0], [3.8, 2.2, 0.4, 5.6, 4.4, 5, -0.03], [-3.6, 2.4, -0.2, 6, 4.8, 5.4, -0.02], [1.2, 1.7, 1.6, 5, 3.4, 4, -0.04],
        [-1.6, 1.6, 1.8, 4.6, 3.2, 3.6, 0]].forEach(function (q) {
      b.add('sph', q[0], q[1], q[2], q[3], q[4], q[5], shade(o.col, q[6]), { glow: 0.15 });
    });
  });
  prop('cloudLong', [22.3, 4.4, 6.5], 'sky weather air big', { col: '#ffffff' }, function (b, o) {
    [[0, 2.2, 0, 9, 4.4, 6], [5.8, 1.8, 0.3, 7.4, 3.6, 5.4], [-5.8, 1.9, -0.2, 7.8, 3.8, 5.6], [9, 1.3, 0, 4.4, 2.4, 4],
        [-9.2, 1.3, 0.1, 4, 2.4, 3.8], [2.6, 1.5, 1.6, 6, 3, 4]].forEach(function (q, i) {
      b.add('sph', q[0], q[1], q[2], q[3], q[4], q[5], i % 2 ? shade(o.col, -0.03) : o.col, { glow: 0.15 });
    });
  });
  /* one with somebody in it */
  prop('cloudFace', [13.1, 6.4, 6.4], 'sky weather air story', { col: '#ffffff', shut: 0 }, function (b, o) {
    [[0, 3.2, 0, 7.6, 6.4, 6.4], [3.9, 2.2, 0, 5.4, 4.2, 5], [-3.8, 2.3, 0, 5.6, 4.4, 5], [1.9, 1.6, 0.6, 5, 3.2, 5],
        [-1.9, 1.6, 0.6, 5, 3.2, 5]].forEach(function (q, i) {
      b.add('sph', q[0], q[1], q[2], q[3], q[4], q[5], i % 2 ? shade(o.col, -0.03) : o.col, { glow: 0.15 });
    });
    b.face(0, 3.4, 3, 3.4, { cheek: '#ffb3c8', shut: o.shut, gap: 0.3 });
  });
  prop('stormCloud', [13.4, 10.5, 6.7], 'sky weather air loose rain', { col: '#6b7488', bolt: '#ffd93a', rain: 1 }, function (b, o) {
    [[0, 7.6, 0, 7.4, 5.8, 6.4], [3.8, 7, 0.3, 5.8, 4.4, 5], [-3.7, 7.1, -0.2, 6, 4.8, 5.4], [0.6, 6.4, 1.4, 6, 3.4, 4.4]].forEach(function (q, i) {
      b.add('sph', q[0], q[1], q[2], q[3], q[4], q[5], shade(o.col, i * 0.05 - 0.05));
    });
    b.add('bolt', 0.6, 2.9, 1.4, 2.7, 5.8, 0.5, o.bolt, { glow: 1 });
    if (o.rain) [[-4.2, 3.4], [-2.6, 2.4], [-3.4, 4.6], [3, 2.8], [4.4, 3.8], [3.8, 1.9]].forEach(function (q) {
      b.add('teardrop', q[0], q[1], 0.4, 0.4, 0.9, 0.4, '#7ac8f4', { glow: 0.3 });
    });
    b.mark('light', 0.6, 3, 1.4, { col: o.bolt });
  });
  prop('balloon', [10.4, 17.3, 10.2], 'sky air vehicle landmark', { col: any('#e8433a', '#2f8fd0', '#42a04b', '#8a5bd0', '#f28a2a'), lit: 0 },
      function (b, o) {
    b.box(0, 0, 0, 2.6, 2, 2.6, '#b98250', { dec: 'ea_wicker', dw: 1 }); b.box(0, 1.9, 0, 2.9, 0.34, 2.9, '#8a5a36');
    b.up('pk_taper', 0, 3.9, 0, 6.6, 3.6, 6.6, o.col, { r: [PI, 0, 0], dec: 'xm_parachute', dw: 1, glow: o.lit ? 0.55 : 0 });
    b.add('sph', 0, 11.4, 0, 10.4, 11.4, 10.4, o.col, { dec: 'xm_parachute', dw: 1, glow: o.lit ? 0.4 : 0 });
    b.up('cyl', 0, 16.8, 0, 2, 0.5, 2, '#ffd23f');
    b.add('torus', 0, 7.4, 0, 6.9, 1.4, 6.9, '#ffd23f');
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q) { b.rod([q[0] * 1.2, 2, q[1] * 1.2], [q[0] * 1.5, 4.3, q[1] * 1.5], 0.1, '#6a4a34'); });
    b.up('flame', 0, 2.6, 0, 0.9, 1.5, 0.3, '#ffb02e', { glow: 1 }); b.mark('fire', 0, 3.2, 0); b.mark('seat', 0, 0.3, 0);
  });
  prop('airship', [10.4, 15.8, 32.5], 'sky air vehicle landmark big', { col: any('#f4d9a0', '#a9d3e8', '#f2b8a8'), col2: '#c8433a',
      text: 'BLOCKHAVEN', lit: 0 }, function (b, o) {
    b.add('sph', 0, 10, 0, 9.6, 9.6, 33, o.col);
    [-9, 0, 9].forEach(function (z) {
      var d = 9.66 * Math.sqrt(1 - z * z / 272); b.add('torus', 0, 10, z, d * 1.06, 1.4, d * 1.06, o.col2, { r: [HALF, 0, 0] });
    });
    sides(b, 4.6, function () { b.sign(o.text, 0, 9.2, 0, 13, 2.4, 0.5, o.col, o.col2); });
    b.box(0, 11.4, -13.4, 0.5, 4.4, 5, o.col2); b.box(0, 9.8, -13.4, 10.4, 0.5, 4.6, o.col2); b.box(0, 5.4, -13.4, 0.5, 3.4, 4.4, o.col2);
    b.box(0, 1, 1.6, 3.4, 3, 10, '#8a5a3a', { t: 'rbox' }); b.box(0, 2.2, 1.6, 3.5, 1.2, 8.6, o.lit ? C.WIN : '#3f6286', { glow: o.lit ? 1 : 0 });
    for (var i = 0; i < 5; i++) b.box(0, 2.1, -2 + i * 1.8, 3.6, 1.4, 0.4, '#8a5a3a');
    [-1.2, 1.2].forEach(function (x) {
      b.rod([x, 3.9, 4.6], [x * 1.4, 6, 4.6], 0.24, C.IRON); b.rod([x, 3.9, -1.4], [x * 1.4, 6, -1.4], 0.24, C.IRON);
    });
    [-1, 1].forEach(function (s) {
      b.rod([s * 1.6, 2.4, -2.6], [s * 3.4, 2.4, -2.6], 0.3, C.IRON);
      b.add('cyl', s * 3.4, 2.4, -2.6, 1, 1.8, 1, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
      b.mover('screw', s * 3.4, 2.4, -3.56, { spin: 7 * s, axis: 'z' }, function () {
        b.add('prop', 0, 0, 0, 3.4, 0.9, 0.2, C.DARKWOOD); b.add('prop', 0, 0, 0.03, 3.4, 0.9, 0.2, C.DARKWOOD, { r: [0, 0, HALF] });
      });
    });
    b.box(0, 0, 3, 1.2, 1.1, 1.2, C.IRON);
  });
  prop('biplane', [13.2, 5.1, 9.9], 'sky air vehicle', { col: any('#e8433a', '#ffb81f', '#2f8fd0', '#5cb84c'), col2: '#fff6e2' }, function (b, o) {
    b.push(0, 2.6, 0); b.add('pk_taper', 0, 0, -1.6, 2.2, 7.4, 2.2, o.col, { r: [-HALF, 0, 0] });
    b.add('cyl', 0, 0, 2.7, 2.3, 1.6, 2.3, o.col2, { r: [HALF, 0, 0] }); b.add('sph', 0, 0, 3.4, 1.4, 1.4, 1, C.INK);
    [-1.1, 2.15].forEach(function (y) {
      b.box(0, y, 1, 13.2, 0.26, 2.5, y > 0 ? o.col : shade(o.col, 0.08), { t: 'rbox' });
      [-1, 1].forEach(function (s) { b.box(s * 5.4, y - 0.04, 1, 1.6, 0.34, 2.6, o.col2); });
    });
    [-4, -1.5, 1.5, 4].forEach(function (x) { b.rod([x, -1, 1.7], [x, 2.2, 1.7], 0.16, C.WOOD); b.rod([x, -1, 0.2], [x, 2.2, 0.2], 0.16, C.WOOD); });
    b.add('cyl', 0, 1.02, -1.2, 1.3, 0.3, 1.5, C.DARKWOOD);
    b.add('box', 0, 1.4, -0.4, 1.2, 0.8, 0.12, '#bfe8f8', { r: [-0.4, 0, 0], m: 'glass', a: 0.6 });
    b.box(0, 0.1, -4.8, 4.8, 0.2, 1.4, o.col, { t: 'rbox' }); b.add('wedge', 0, 1.2, -4.7, 0.2, 2, 1.8, o.col2);
    b.mover('screw', 0, 0, 3.95, { spin: 14, axis: 'z' }, function () {
      b.add('prop', 0, 0, 0, 4.2, 1, 0.24, C.WOOD); b.add('sph', 0, 0, 0.1, 0.6, 0.6, 0.6, C.GOLD);
    });
    [-1.3, 1.3].forEach(function (x) {
      b.rod([x * 0.5, -0.9, 1.4], [x, -2, 1.7], 0.18, C.IRON); b.wheel(x, -1.95, 1.7, 1.3, 0.36, { hub: '#ffffff' });
    });
    b.rod([0, -0.4, -4.9], [0, -2.5, -5.2], 0.16, C.IRON); b.pop(); b.mark('seat', 0, 3.4, -1.2); b.mark('smoke', 0, 2.4, -5.6);
  });
  prop('aeroplane', [30, 11, 29], 'sky air vehicle airport big', { col: any('#2f7fd8', '#e8433a', '#23a69a', '#f28a2a'), lit: 0 }, function (b, o) {
    b.push(0, 4.4, 0); b.add('capsule', 0, 0, 0, 5, 29, 5, '#f7f9fb', { r: [HALF, 0, 0] });
    b.box(0, 0.4, -0.4, 5.1, 0.7, 21, '#3f6286', { glow: o.lit ? 1 : 0 }).c = o.lit ? C.WIN : '#3f6286';
    for (var i = 0; i < 9; i++) b.box(0, 0.3, -9.6 + i * 2.3, 5.16, 0.9, 1, '#f7f9fb'); b.box(0, -0.6, -0.4, 5.06, 0.5, 23, o.col);
    b.add('sph', 0, 1.2, 11.6, 3, 1.6, 3.4, '#2f4a66');
    [-1, 1].forEach(function (s) {
      b.add('box', s * 8, -0.8, -0.8, 13.4, 0.4, 4.2, '#e4e9ef', { r: [0, s * 0.42, s * 0.05] });
      b.add('cyl', s * 5.4, -2.1, 1.6, 1.9, 3.8, 1.9, o.col, { r: [HALF, 0, 0] });
      b.add('cyl', s * 5.4, -2.1, 3.5, 1.5, 0.2, 1.5, C.INK, { r: [HALF, 0, 0] });
      b.add('box', s * 3.4, 0.9, -12.4, 5.6, 0.3, 2.2, '#e4e9ef', { r: [0, s * 0.4, 0] }); b.box(s * 14.2, -0.7, -3.6, 0.4, 1.4, 2, o.col);
    });
    b.add('wedge', 0, 4, -11.6, 0.5, 5.2, 4.8, o.col); b.rod([0, -2.2, 8.6], [0, -3.8, 8.6], 0.4, C.STEEL); b.pop(); b.wheel(0, 0.65, 8.6, 1.3, 0.8);
    [-2.4, 2.4].forEach(function (x) { b.rod([x, 2.6, -1.6], [x, 0.8, -1.6], 0.4, C.STEEL); b.wheel(x, 0.8, -1.6, 1.6, 1); });
    b.mark('light', 0, 4.4, 14.6, { col: '#fff6d0' });
  });
  prop('helicopter', [14, 6.9, 16.7], 'sky air vehicle rescue', { col: any('#e8433a', '#ffb81f', '#2f8f7a'), lit: 0 }, function (b, o) {
    b.push(0, 3.4, 0); b.add('sph', 0, 0, 1.4, 4.4, 4.4, 6, o.col);
    b.add('sph', 0, 0.3, 2.3, 3.9, 3.7, 4.8, '#bfe8f8', { m: 'glass', glow: o.lit ? 0.4 : 0 });
    b.add('pk_taper', 0, 0.7, -4.4, 1.8, 7.6, 1.8, o.col, { r: [-HALF, 0, 0] });
    b.add('wedge', 0, 1.9, -8, 0.3, 2.6, 1.8, '#fff6e2', { r: [0.2, 0, 0] }); b.box(0, 0.8, -7.4, 3, 0.2, 1, '#fff6e2');
    b.up('cyl', 0, 2, 0.4, 1.4, 0.8, 1.4, C.IRON);
    b.mover('rotor', 0, 3.3, 0.4, { spin: 13 }, function () {
      b.up('cyl', 0, -0.6, 0, 0.4, 0.8, 0.4, C.IRON); b.box(0, 0, 0, 14, 0.14, 0.7, C.INK); b.box(0, 0, 0, 0.7, 0.14, 14, C.INK);
    });
    b.mover('tail', 0.4, 1, -8, { spin: 16, axis: 'x' }, function () {
      b.box(0, -1.3, 0, 0.12, 2.6, 0.34, C.INK); b.box(0, -0.17, 0, 0.12, 0.34, 2.6, C.INK);
    });
    [-1.7, 1.7].forEach(function (x) {
      b.rod([x * 0.8, -1.7, 2.4], [x, -3, 2.4], 0.2, C.STEEL); b.rod([x * 0.8, -1.7, 0], [x, -3, 0], 0.2, C.STEEL);
      b.rod([x, -3.2, -1.4], [x, -3.2, 4], 0.3, C.STEEL); b.rod([x, -3.2, 4], [x, -2.7, 4.8], 0.3, C.STEEL);
    });
    b.pop(); b.mark('light', 0, 1.6, 3.8, { col: '#fff6d0' });
  });
  prop('ufo', [10, 5.3, 9.8], 'sky air space vehicle alien', { col: '#c3cad6', dome: '#7dffb0', beam: 0, lit: 1 }, function (b, o) {
    if (o.beam) { b.up('cone', 0, 0, 0, 8, 8, 8, '#d6ffe6', { a: 0.28, glow: 1 }); b.push(0, 7, 0); } else b.push(0, 0, 0);
    b.up('pk_taper', 0, 0, 0, 5.4, 1.1, 5.4, shade(o.col, -0.25), { r: [PI, 0, 0], m: 'metal' });
    b.add('sph', 0, 1.7, 0, 10, 1.9, 10, o.col, { m: 'metal' }); b.up('cyl', 0, -0.05, 0, 2.6, 0.3, 2.6, '#fff6b0', { glow: o.lit ? 1 : 0 });
    b.up('hemi', 0, 2.2, 0, 4.8, 3, 4.8, o.dome, { m: 'glass', a: 0.6 });
    b.up('torus', 0, 2.1, 0, 5.6, 0.7, 5.6, shade(o.col, -0.25), { m: 'metal' });
    b.up('sph', 0, 2.3, 0, 1.5, 1.6, 1.4, '#8fe05a'); [-0.34, 0.34].forEach(function (x) { b.add('sph', x, 3.3, 0.6, 0.42, 0.6, 0.24, C.INK); });
    b.mover('lights', 0, 2.2, 0, { spin: 1.1 }, function () {
      for (var i = 0; i < 8; i++) b.add('sph', sin(i * PI / 4) * 4, 0, cos(i * PI / 4) * 4, 0.95, 0.8, 0.95,
          ['#ff5f6a', '#ffd84a', '#5af0a0', '#5ac8ff'][i % 4], { glow: o.lit ? 1 : 0.1 });
    });
    b.pop(); b.mark('light', 0, o.beam ? 6.8 : 0, 0, { col: '#d6ffe6' });
  });
  prop('kite', [3.5, 7.8, 0.3], 'sky air toy small park', { col: any('#e8433a', '#8a5bd0', '#23a69a'), col2: '#ffd23f' }, function (b, o) {
        // four sails round a cross, and a tail of bows
    b.push(0, 5.8, 0);
    [[0.88, 0.95, o.col, 0], [-0.88, 0.95, o.col2, HALF], [-0.88, -1.3, o.col, PI], [0.88, -1.3, o.col2, -HALF]].forEach(function (q, i) {
      var up = i < 2;
      b.add('wedge', q[0], up ? 0.95 : -1.3, 0, 0.14, up ? 1.9 : 2.6, 1.74, q[2], { r: [up ? 0 : PI, (q[0] > 0) === up ? HALF : -HALF, 0] });
    });
    b.rod([0, 1.95, 0.1], [0, -2.65, 0.1], 0.14, C.PALEWOOD); b.rod([-1.75, 0, 0.1], [1.75, 0, 0.1], 0.14, C.PALEWOOD); b.pop();
    b.rope([0, 3.2, 0.1], [1.4, 0, 0.1], 0.07, '#fff6e2', { sag: 0.4, n: 4 });
    [[0.28, 2.3, '#e8433a'], [0.6, 1.4, '#2f8fd0'], [1.05, 0.5, '#42a04b']].forEach(function (q) {
      b.add('bowtie', q[0], q[1], 0.12, 1.1, 0.7, 0.16, q[2]);
    });
  });
  prop('parachute', [9.1, 13.2, 9.1], 'sky air', { col: any('#f28a2a', '#e8433a', '#42a04b'), load: 'crate' }, function (b, o) {
    b.up('hemi', 0, 8.8, 0, 9, 4.4, 9, o.col, { dec: 'xm_parachute', dw: 1 }); b.up('cyl', 0, 8.7, 0, 9.05, 0.24, 9.05, shade(o.col, -0.2));
    for (var i = 0; i < 6; i++) { var a = i * PI / 3; b.rod([sin(a) * 4.3, 8.8, cos(a) * 4.3], [sin(a) * 0.9, 2.5, cos(a) * 0.9], 0.07, '#fff6e2'); }
    if (o.load) b.put(o.load, 0, 0, 0);
  });
  prop('rainbow', [44, 22, 1.9], 'sky weather air big', { a: 0.8 }, function (b, o) {
    ['#ff5a5a', '#ff9f43', '#ffe04a', '#5ad06a', '#4aa8f0', '#8a6af0'].forEach(function (c, i) {
      b.add('arch', 0, (44 - i * 3) / 4, 0, 44 - i * 3, (44 - i * 3) / 2, 1.5 + i * 0.08, c, { a: o.a, glow: 0.6 });
    });
  });
  /* storybook sun and moon */
  prop('moon', [12, 12, 11.8], 'sky air space light night', { col: '#fff3c8', lit: 1 }, function (b, o) {
    b.add('sph', 0, 6, 0, 12, 12, 12, o.col, { glow: o.lit ? 0.6 : 0, dec: 'pk_craters', dw: 1 });
  });
  prop('crescentMoon', [6.4, 12.3, 2.3], 'sky air story light night', { col: '#ffe48a', cap: '#5b7fe0', lit: 1 }, function (b, o) {
    b.push(0, -0.1, 0); b.add('crescent', 0, 5.6, 0, 6.4, 11, 1.8, o.col, { glow: o.lit ? 0.8 : 0.1 });
    b.add('arch', -0.9, 6.6, 0.95, 1.2, 0.7, 0.3, '#7a5a2a', { r: [0, 0, PI] });
    b.add('arch', 0.05, 4.5, 0.95, 1.2, 0.6, 0.3, '#7a5a2a', { r: [0, 0, PI - 0.3] }); b.add('sph', -0.6, 5.2, 0.9, 1.1, 0.7, 0.3, '#ffb38a');
    b.add('cone', 0.9, 11, 0, 2.8, 3, 2.2, o.cap, { r: [0, 0, -0.9] }); b.add('sph', 2.6, 11.9, 0, 1, 1, 1, '#ffffff');
    b.add('torus', 0.35, 10.3, 0, 2.9, 1.8, 2.3, '#ffffff', { r: [0, 0, -0.9] }); b.pop();
  });
  prop('sun', [14, 15, 4.6], 'sky air story light day', { col: '#ffcf3a', face: 1, lit: 1 }, function (b, o) {
    b.mover('rays', 0, 7.5, -0.4, { spin: 0.15, axis: 'z' }, function () {
      for (var i = 0; i < 12; i++) {
        var a = i * PI / 6;
        b.add('cone', sin(a) * 5.9, cos(a) * 5.9, 0, 2, i % 2 ? 2.2 : 3.2, 1, i % 2 ? shade(o.col, 0.2) : '#ff9f2e',
            { r: [0, 0, -a], glow: o.lit ? 0.8 : 0 });
      }
    });
    b.add('sph', 0, 7.5, 0, 9.6, 9.6, 4.4, o.col, { glow: o.lit ? 0.7 : 0 });
    if (o.face) b.face(0, 7.7, 1.98, 5.6, { cheek: '#ff9a6a', ink: '#6a3a1a' });
  });
  prop('star', [5.6, 5.4, 1.1], 'sky air space story light small', { col: '#ffe04a', face: 0, lit: 1 }, function (b, o) {
    b.add('star', 0, 2.68, 0, 5.6, 5.36, 1.1, o.col, { glow: o.lit ? 0.75 : 0 }); if (o.face) b.face(0, 2.6, 0.54, 2.1, { cheek: '#ffab7a' });
  });

  // ---- up on the roofs
  prop('chimney', [4.4, 7.6, 2.5], 'roof town brick', { col: '#c4674e', pots: 3 }, function (b, o) {
    var n = PK.clamp(Math.round(o.pots) || 1, 1, 5), w = n * 1.4 + 0.2; b.box(0, 0, 0, w - 0.4, 5, 2, o.col, BRICK);
    b.box(0, 4.9, 0, w, 0.5, 2.5, shade(o.col, -0.2));
    for (var i = 0; i < n; i++) {
      var x = (i - (n - 1) / 2) * 1.4; b.up('pk_taper', x, 5.3, 0, 1.1, 1.8 + (i % 2) * 0.4, 1.1, '#d98a5e');
      b.up('cyl', x, 7.02 + (i % 2) * 0.4, 0, 0.6, 0.14, 0.6, C.INK); b.mark('smoke', x, 7.4, 0);
    }
  });
  prop('tvAerial', [4.2, 5.4, 2.2], 'roof town small', { col: '#8f98a6' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 0.24, 5.4, 0.24, o.col); b.rod([-2.1, 4.8, 0], [2.1, 4.8, 0], 0.16, o.col);
    for (var i = 0; i < 6; i++) b.rod([-1.9 + i * 0.76, 4.8, -1.1 + i * 0.08], [-1.9 + i * 0.76, 4.8, 1.1 - i * 0.08], 0.12, o.col);
    b.box(0, 0, 0, 0.9, 0.24, 0.9, shade(o.col, -0.3));
  });
  prop('weathercock', [5, 7.1, 4.2], 'roof country farm', { col: C.GOLD }, function (b, o) {
    b.up('pk_pyr', 0, 0, 0, 1.8, 1.3, 1.8, '#6d7a8c'); b.up('cyl', 0, 1, 0, 0.24, 3.4, 0.24, C.IRON);
    b.rod([-1.7, 2.7, 0], [1.7, 2.7, 0], 0.14, C.IRON); b.rod([0, 2.7, -1.7], [0, 2.7, 1.7], 0.14, C.IRON);
    [['N', 0, -1.9], ['S', 0, 1.9], ['E', 1.9, 0], ['W', -1.9, 0]].forEach(function (q) { b.add('sph', q[1], 2.7, q[2], 0.44, 0.44, 0.44, o.col); });
    b.mover('vane', 0, 4.3, 0, { swing: 0.9, rate: 0.13 }, function () {
      b.rod([-2.2, 0, 0], [2.2, 0, 0], 0.18, o.col); b.add('tri', 2.4, 0, 0, 0.8, 0.8, 0.16, o.col, { r: [0, 0, -HALF] });
      b.add('sph', 0, 1.1, 0, 1.9, 1.4, 0.34, o.col); b.add('sph', 0.8, 1.9, 0, 0.8, 0.9, 0.3, o.col);
      b.add('tri', 1.34, 1.9, 0, 0.36, 0.4, 0.16, '#f28a2a', { r: [0, 0, -HALF] }); b.add('sph', 0.8, 2.5, 0, 0.7, 0.5, 0.2, '#e8433a');
      [-0.3, 0.1, 0.5].forEach(function (a, i) {
        b.add('leaf', -1.1, 1.7 + i * 0.1, (i - 1) * 0.05, 0.7, 1.7, 0.16, i % 2 ? shade(o.col, -0.15) : o.col, { r: [0, 0, 0.2 + a * 1.6] });
      });
      b.rod([0, 0.08, 0], [0, 0.6, 0], 0.32, o.col);
    });
  });
  prop('washingLine', [14, 6.4, 1.4], 'roof garden home', { cols: ['#e8433a', '#52b6ea', '#ffd23f', '#8fca45'], w: 14 }, function (b, o) {
    var w = o.w / 2, n = max(3, Math.round(o.w / 2.4));
    [-1, 1].forEach(function (s) {
      b.up('cyl', s * (w - 0.2), 0, 0, 0.36, 6.4, 0.36, C.PALEWOOD); b.box(s * (w - 0.2), 5.9, 0, 0.3, 0.3, 1.4, C.PALEWOOD);
    });
    b.rope([-w + 0.2, 6, 0], [w - 0.2, 6, 0], 0.08, '#fff6e2', { sag: 0.5, n: 6 });
    b.along([-w + 0.6, 6, 0], [w - 0.6, 6, 0], 0.5, n, function (g, i) {
      var c = o.cols[i % o.cols.length] || '#ffffff', c2 = shade(c, 0.35); g.push(0, 0, 0, (i % 2 ? 0.1 : -0.08), 0, 0);
      [-0.44, 0.44].forEach(function (x) { g.box(x, -0.26, 0, 0.14, 0.4, 0.2, C.PALEWOOD); });
      if (i % 4 === 0) {
        g.box(0, -2.2, 0, 1.4, 2.1, 0.12, c);
        [-1, 1].forEach(function (s) { g.add('box', s * 0.92, -0.62, 0, 0.8, 0.7, 0.12, c, { r: [0, 0, s * 0.4] }); });
        g.add('star', 0, -1.1, 0.08, 0.8, 0.76, 0.06, '#ffffff');
      }
      else if (i % 4 === 1) { [-0.5, 0.5].forEach(function (x) { g.add('stocking', x, -0.9, 0, 0.72, 1.4, 0.14, c); }); }
      else if (i % 4 === 2) { g.box(0, -2.7, 0, 1.9, 2.6, 0.08, c2, { dec: 'jl_gingham' }); }
      else { g.box(0, -0.7, 0, 1.4, 0.6, 0.12, c); [-0.4, 0.4].forEach(function (x) { g.box(x, -2.3, 0, 0.56, 1.7, 0.12, c); }); }
      g.pop();
    });
  });
  prop('rooftopTank', [7, 12.7, 7], 'roof city wood', { col: '#a8703e' }, function (b, o) {
    b.legs(5, 5, 5, 0.5, C.IRON);
    [-2.25, 2.25].forEach(function (q) { b.box(0, 2.2, q, 4.6, 0.3, 0.24, C.IRON); b.box(q, 2.2, 0, 0.24, 0.3, 4.6, C.IRON); });
    b.box(0, 4.8, 0, 5.8, 0.4, 5.8, C.IRON); b.up('cyl', 0, 5.2, 0, 6, 5, 6, o.col, { dec: 'jl_staves', dw: 1 });
    [5.9, 7.6, 9.3].forEach(function (y) { b.up('cyl', 0, y, 0, 6.14, 0.24, 6.14, C.IRON); }); b.up('cone', 0, 10.1, 0, 7, 2.6, 7, '#6d7a8c');
    b.up('cyl', 1.2, 0, 1.2, 0.5, 5, 0.5, C.STEEL);
  });
  prop('skylight', [6, 3, 5], 'roof city light window', { lit: 0, frame: '#dfe6ee' }, function (b, o) {
    b.box(0, 0, 0, 6, 0.9, 5, shade(o.frame, -0.15));
    b.up('pk_gable', 0, 0.86, 0, 5.4, 2, 4.4, o.lit ? '#ffe7a0' : '#9fd0ea', { glow: o.lit ? 0.9 : 0.1 });
    [-2.65, -0.9, 0.9, 2.65].forEach(function (x) {
      [-1, 1].forEach(function (s) { b.rod([x, 0.9, s * 2.25], [x, 2.92, 0], 0.2, o.frame, { t: 'box' }); });
    });
    b.box(0, 2.76, 0, 5.7, 0.24, 0.3, o.frame); b.mark('light', 0, 2, 0, { col: '#ffe7a0' });
  });
  prop('airVent', [4.2, 3.3, 3.8], 'roof city small', { col: '#c3cad4' }, function (b, o) {
    b.box(0, 0, 0, 4.2, 0.4, 3.8, shade(o.col, -0.3)); b.box(0, 0.3, 0, 4, 2.7, 3.6, o.col);
    [0.8, 1.3, 1.8, 2.3].forEach(function (y) { b.box(0, y, 1.8, 3.2, 0.2, 0.16, shade(o.col, -0.35)); });
    b.up('cyl', 0, 2.94, 0, 2.8, 0.24, 2.8, shade(o.col, -0.2));
    b.mover('fan', 0, 3.2, 0, { spin: 5 }, function () {
      b.add('prop', 0, 0, 0, 2.4, 0.9, 0.12, C.INK, { r: [HALF, 0, 0] }); b.add('prop', 0, 0.02, 0, 2.4, 0.9, 0.12, C.INK, { r: [HALF, 0, HALF] });
    });
    b.mark('steam', 0, 3.4, 0);
  });
  prop('dormer', [4.4, 5.3, 4.8], 'roof town home', { wall: '#fbefd2', roof: '#d0563f', lit: 0 }, function (b, o) {
    b.box(0, 0, -0.4, 3.4, 3.2, 3.6, o.wall); b.push(0, 3.1, -0.2, 0, HALF, 0);
    pitched(b, 0, 3.8, 1.8, 3.4, o.wall, o.roof, { over: 0.4, rows: 1, t: 0.3 }); b.pop(); pane(b, 0, 0.7, 1.42, 2.1, 2.2, { lit: o.lit });
  });
  prop('gargoyle', [3.9, 4.4, 2.6], 'roof spooky stone castle', { col: '#8f939e' }, function (b, o) {
    var c = o.col; b.box(0, 0, 0, 2.4, 0.7, 2.6, shade(c, -0.15)); b.up('sph', 0, 0.6, -0.1, 1.9, 2, 1.9, c);
    b.up('pk_plump', 0, 2.2, 0.4, 1.7, 1.5, 1.6, c);
    [-1, 1].forEach(function (s) {
      b.add('cone', s * 0.66, 3.9, 0.2, 0.5, 1, 0.5, c, { r: [0, 0, -s * 0.4] });
      b.add('wing', s * 1.1, 2.3, -0.72, 1.9, 1.9, 0.24, shade(c, -0.1), { r: [0, s > 0 ? -0.5 : PI + 0.5, 0] });
      b.up('sph', s * 0.6, 0.7, 0.9, 0.7, 0.5, 0.9, c);
    });
    b.face(0, 3, 1.16, 1.3, { smile: 0.9 });
  });
  prop('windsock', [5, 9, 1.5], 'airport roof', { col: '#ff7a2a' }, function (b, o) {
    b.up('cyl', -1.8, 0, 0, 0.3, 9, 0.3, '#f4f1e6'); b.box(-1.8, 0, 0, 1.2, 0.3, 1.2, C.IRON); b.push(-1.7, 8.2, 0);
    b.mover('sock', 0, 0, 0, { swing: 0.1, rate: 0.5, axis: 'z' }, function () {
      [[1.5, 0], [1.3, 1], [1.1, 2], [0.9, 3]].forEach(function (q, i) {
        b.add('cyl', 0.6 + q[1] * 1.05, -q[1] * 0.12, 0, q[0], 1.1, q[0], i % 2 ? '#ffffff' : o.col, { r: [0, 0, HALF - 0.12] });
      });
    });
    b.pop();
  });
  prop('controlTower', [10, 23.8, 10], 'airport building landmark', { col: '#eef1f5', col2: '#2f8fd0', lit: 0 }, function (b, o) {
    b.box(0, 0, 0, 7, 3, 7, shade(o.col, -0.15)); b.up('pk_trap', 0, 3, 0, 5.4, 12, 5.4, o.col);
    [5, 9, 13].forEach(function (y) { b.box(0, y, 0, 5.4 - y * 0.07, 0.5, 5.4 - y * 0.07, o.col2); });
    b.up('pk_trap', 0, 14.6, 0, 9.4, 4, 9.4, o.lit ? C.WIN : '#3f6286', { r: [PI, 0, 0], glow: o.lit ? 0.9 : 0 });
    b.box(0, 14.4, 0, 7.6, 0.5, 7.6, o.col); b.box(0, 18.5, 0, 10, 0.7, 10, o.col); b.box(0, 19.2, 0, 4, 1, 4, o.col2);
    b.up('cyl', 0, 20, 0, 0.3, 3.4, 0.3, C.STEEL); b.add('sph', 0, 23.4, 0, 0.8, 0.8, 0.8, '#ff4a3a', { glow: 1 });
    b.mover('radar', 1.4, 20.2, 1, { spin: 1.2 }, function () {
      b.up('cyl', 0, 0, 0, 0.24, 1, 0.24, C.STEEL); b.add('box', 0, 1.3, 0.1, 2.6, 0.9, 0.2, '#ffffff', { r: [-0.2, 0, 0] });
    });
    door(b, 0, 0, 3.5, 2.6, 2.7, C.DARKGLASS, { step: 0, glass: 0 });
  });
  prop('hangar', [24.2, 12.3, 19.2], 'airport building industry big', { col: '#b8c4d0', open: 1, text: 'HANGAR' }, function (b, o) {
    b.up('pk_half', 0, 0, -0.6, 23.6, 12, 18.6, o.col);
    for (var i = 0; i < 5; i++) b.up('pk_half', 0, 0, -8.6 + i * 4, 24.2, 12.3, 0.7, shade(o.col, -0.15));
    b.up('pk_half', 0, 0, 8.4, 20, 10, 0.7, o.open ? '#2a303c' : shade(o.col, 0.2));
    if (o.open) [-1, 1].forEach(function (s) { b.box(s * 9.4, 0, 9, 3, 6, 0.4, shade(o.col, 0.25)); });
    b.sign(o.text, 0, 9.6, 8.8, 7, 1.6, 0.4, '#ffd23f', C.INK);
    b.up('pk_half', 0, 0, -9.7, 20, 10, 0.5, shade(o.col, 0.12)); backWall(b, -9.95, { rows: [5.6], w: 7.6, door: [-1.6, 0] });
  });
  prop('runwayLights', [5.9, 0.8, 20.9], 'airport light flat', { len: 24, lit: 1, w: 6 }, function (b, o) {
    var n = max(1, Math.round(o.len / 4));
    for (var i = 0; i < n; i++) [-1, 1].forEach(function (s) {
      var z = -o.len / 2 + (i + 0.5) * o.len / n; b.up('pk_taper', s * (o.w / 2 - 0.5), 0, z, 0.9, 0.4, 0.9, C.IRON);
      b.up('hemi', s * (o.w / 2 - 0.5), 0.36, z, 0.6, 0.44, 0.6, i % 3 ? '#7ad8ff' : '#ffb02e', { glow: o.lit ? 1 : 0 });
    });
  });


  // ===================================================================== space
  /* Planets float: their lowest point is at y = 0.  ``kind`` changes one
     into any of the others. */
  var WORLDS = {
    ocean: { col: '#3a8fe0', dec: 'pk_lands', air: '#bfe6ff' }, gas: { col: '#e8a05a', dec: 'pk_bands' }, moon: { col: '#c9ccd6', dec: 'pk_craters' },
        ice: { col: '#a9e0f8', dec: 'xm_glacier', air: '#ffffff' },
    lava: { col: '#4a3038', dec: null, hot: '#ff7a2a' }, candy: { col: '#ff8fc0', dec: 'xm_parachute' },
        cheese: { col: '#ffcf4a', dec: 'pk_craters' }, melon: { col: '#6cc455', dec: 'jl_melon' }, disco: { col: '#c9d2e6', dec: 'mirror' },
        ball: { col: '#ff8a3a', dec: 'pk_dots' }
  };
  function world(b, kind, d, o) {
    var w = WORLDS[kind] || WORLDS.ocean, c = o.col || w.col, r = d / 2, i, t = o.tilt === undefined ? 0.3 : o.tilt;
    b.push(0, r * (w.air ? 1.06 : (w.hot ? 1.064 : 1)), 0, 0, 0, t);
    b.add('sph', 0, 0, 0, d, d, d, w.hot || c, { dec: w.dec, dw: 1, glow: w.hot ? 1 : (o.lit ? 0.5 : 0.12), m: kind === 'disco' ? 'metal' : null });
    // a skin that has cooled and cracked: plates of it afloat on the hot part
    if (w.hot) for (i = 0; i < 22; i++) {
      var y = 1 - (i + 0.5) / 11, a = i * 2.4, q = Math.sqrt(1 - y * y), k = r * (0.62 + (i % 3) * 0.05);
      b.add('pk_rock', sin(a) * q * r * 0.955, y * r * 0.955, cos(a) * q * r * 0.955, k, r * 0.26, k, i % 2 ? c : shade(c, 0.1),
          { r: [Math.acos(PK.clamp(y, -1, 1)), a, 0] });
    }
    if (w.air) b.add('sph', 0, 0, 0, d * 1.06, d * 1.06, d * 1.06, w.air, { m: 'glass', a: 0.16 });
    if (o.ring) {
      b.add('torus', 0, 0, 0, d * 1.75, d * 0.05, d * 1.75, o.ring, { r: [0.12, 0, 0] });
      b.add('torus', 0, 0, 0, d * 2.2, d * 0.04, d * 2.2, shade(o.ring, 0.3), { r: [0.12, 0, 0] });
    }
    if (o.face) b.face(0, r * 0.1, r * (w.hot ? 1.03 : 0.97), d * 0.42, { cheek: '#ff9aa8', round: r });
    b.pop();
  }
  function planetProp(name, size, kind, extra) {
    var q = { d: 14, col: null, kind: kind, lit: 0, face: 0, tilt: 0.3, ring: null }, i; for (i in extra) q[i] = extra[i];
    prop(name, size, 'space planet air' + (q.ring ? ' loose' : ''), q, function (b, o) { world(b, o.kind, o.d, o); });
  }
  planetProp('planet', [14.8, 14.8, 14.6], 'ocean');
  planetProp('planetGas', [14, 14, 13.8], 'gas');
  planetProp('planetRinged', [28.8, 13.9, 30.6], 'gas', { col: '#c9a0f0', ring: '#f4d8a0', tilt: 0.36 });
  planetProp('planetMoon', [14, 14, 13.8], 'moon');
  planetProp('planetIce', [14.8, 14.8, 14.6], 'ice');
  planetProp('planetLava', [14.5, 14.6, 14.6], 'lava');
  planetProp('planetCandy', [14, 14, 13.8], 'candy');
  planetProp('planetCheese', [14, 14, 14], 'cheese', { face: 1, tilt: 0 });
  planetProp('planetMelon', [14, 14, 13.8], 'melon');
  /* Its craters sit flat on five of the rock's own faces (K.broadFaces). */
  prop('asteroid', [4.9, 4.7, 4.8], 'space stone air', { col: any('#8f8796', '#a08a78', '#7a8496') }, function (b, o, r) {
    var lie = r.pick([[0, 2.15], [1.6, 2.37], [3.4, 2.09]]), s = [4.9, 4.3, 4.7]; b.push(0, lie[1], 0, lie[0], 0, 0);
    b.add('pk_lump', 0, 0, 0, s[0], s[1], s[2], o.col);
    K.broadFaces('pk_lump', 5).forEach(function (f, i) {
      var n = PK.v3.norm([f.n[0] / s[0], f.n[1] / s[1], f.n[2] / s[2]]), d = 1.5 - i * 0.16;
      b.push(f.p[0] * s[0], f.p[1] * s[1], f.p[2] * s[2], 0, Math.atan2(n[0], n[2]), 0); b.push(0, 0, 0, Math.acos(PK.clamp(n[1], -1, 1)), 0, 0);
      b.add('torus', 0, 0, 0, d, 0.9, d, shade(o.col, 0.14)); b.add('cyl', 0, 0, 0, d * 0.7, 0.1, d * 0.7, shade(o.col, -0.35)); b.pop(); b.pop();
    });
    b.pop();
  });
  prop('comet', [6, 6, 22.8], 'space air light lopsided', { col: '#8fe8ff', lit: 1 }, function (b, o) {
    var g = o.lit ? 1 : 0.2; b.push(0, 3, 0); b.add('sph', 0, 0, 5, 5, 5, 5, shade(o.col, 0.6), { glow: g });
    b.add('pk_rock', 0, 0, 5.4, 4.4, 4.2, 4.4, '#dff8ff', { r: [1.2, 0, 0], glow: g * 0.6 });
    [[6, 16, 0.34], [4, 20, 0.4], [2.4, 13, 0.6]].forEach(function (q) {
      b.add('cone', 0, 0, 4.6 - q[1] / 2, q[0], q[1], q[0], o.col, { r: [-HALF, 0, 0], a: q[2], glow: g });
    });
    b.pop(); b.mark('light', 0, 3, 5, { col: o.col });
  });
  prop('crater', [14, 1.6, 14], 'space stone flat', { col: '#b4b6c2' }, function (b, o) {
    b.add('torus', 0, 0.26, 0, 14, 2.6, 14, o.col); b.up('cyl', 0, 0, 0, 10.6, 0.16, 10.6, shade(o.col, -0.22));
    [[5.4, 2.2], [-5.6, 1.4], [1.4, -6]].forEach(function (q) { b.up('pk_rock', q[0], 0, q[1], 2, 1.6, 1.8, shade(o.col, -0.06)); });
  });
  prop('dome', [16, 9.1, 16.9], 'space building future', { col: '#bfe4f8', lit: 0 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 16, 1, 16, '#dfe5ee'); b.up('hemi', 0, 1, 0, 14.6, 7.6, 14.6, o.col, { m: 'glass', a: 0.38 });
    for (var i = 0; i < 4; i++) b.add('arch', 0, 4.8, 0, 14.8, 7.7, 0.4, '#f4f7fa', { r: [0, i * PI / 4, 0] });
    b.up('cyl', 0, 1, 0, 6, 0.4, 6, '#6cc455', { st: 1 }); b.put('oak', -0.6, 1.4, -0.6, { k: 0.42 }); b.put('flowers', 1.6, 1.4, 1.4, { k: 0.7 });
    b.box(0, 0, 7.6, 4, 4, 2.4, '#dfe5ee', { t: 'rbox' }); b.box(0, 0.2, 8.7, 2.6, 3.3, 0.3, o.lit ? C.WIN : '#3f6286', { glow: o.lit ? 1 : 0 });
    b.up('sph', 0, 8.4, 0, 0.7, 0.7, 0.7, '#ff5a4a', { glow: 1 });
  });
  prop('antenna', [9, 12.1, 7], 'space building future lopsided', { col: '#eef2f7' }, function (b, o) {
    b.up('pk_trap', 0, 0, 0, 4, 5, 4, '#c3cad4'); b.up('cyl', 0, 4.8, 0, 2, 1, 2, C.IRON);
    b.mover('dish', 0, 6, 0, { swing: 0.7, rate: 0.06 }, function () {
      b.push(0, 1.6, 0.4, 0.85, 0, 0); b.up('bowl', 0, -0.8, 0, 9, 2.8, 9, o.col);
      [0, 1, 2].forEach(function (i) { b.rod([sin(i * 2.09) * 3.4, 0.4, cos(i * 2.09) * 3.4], [0, 4.6, 0], 0.18, C.STEEL); });
      b.add('sph', 0, 4.7, 0, 0.9, 0.9, 0.9, '#ff5a4a', { glow: 0.9 }); b.pop(); b.box(0, 0, 0, 1, 1.6, 1, C.IRON);
    });
  });
  prop('satellite', [16, 4.3, 4.6], 'space air', { col: '#ffc94a' }, function (b, o) {
    b.push(0, 1.7, 0); b.add('box', 0, 0, 0, 3, 3.4, 3, o.col, { m: 'metal' }); b.add('box', 0, 0, 0, 3.1, 0.4, 3.1, '#e8ecf2');
    [-1, 1].forEach(function (s) {
      b.rod([s * 1.4, 0, 0], [s * 8, 0, 0], 0.24, C.STEEL);
      [3.4, 6.4].forEach(function (x) { b.add('box', s * x, 0, 0, 2.7, 3.4, 0.16, '#2c56a8', { dec: 'pk_solar', dw: 1 }); });
    });
    b.push(0, 0.4, 1.5, HALF, 0, 0); b.up('bowl', 0, 0, 0, 2.6, 0.9, 2.6, '#f4f7fa'); b.rod([0, 0.06, 0], [0, 1.4, 0], 0.12, C.STEEL);
    b.add('sph', 0, 1.4, 0, 0.36, 0.36, 0.36, '#ff5a4a', { glow: 1 }); b.pop(); b.rod([0.8, 1.6, 0], [1.3, 2.6, -0.4], 0.1, C.STEEL); b.pop();
  });
  /* red and white, three fins, one porthole: the rocket everybody draws */
  prop('rocket', [9.5, 16.9, 8.3], 'space vehicle landmark', { col: any('#f04a3f', '#2f8fe0', '#ff9f2e'), col2: '#f7f9fb', lit: 1, fire: 0 },
      function (b, o) {
    b.push(0, o.fire ? 4.8 : 2.2, 0); b.up('pk_taper', 0, 0, 0, 5, 2.6, 5, o.col2, { r: [PI, 0, 0] }); b.up('cyl', 0, 2.5, 0, 5, 5.4, 5, o.col2);
    b.up('pk_taper', 0, 7.8, 0, 5, 3, 5, o.col2); b.up('cone', 0, 10.7, 0, 3.5, 4, 3.5, o.col);
    [2.4, 7.7].forEach(function (y) { b.up('cyl', 0, y, 0, 5.2, 0.5, 5.2, o.col); });
    b.add('torus', 0, 6, 2.3, 2.6, 1.6, 2.6, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
    b.add('cyl', 0, 6, 2.44, 1.9, 0.4, 1.9, o.lit ? '#bff4ff' : '#4a7fb0', { r: [HALF, 0, 0], glow: o.lit ? 0.8 : 0 });
    b.up('pk_taper', 0, -1.2, 0, 3, 1.4, 3, C.IRON);
    for (var i = 0; i < 3; i++) {
      b.push(0, 0, 0, 0, i * TAU / 3 + PI / 3, 0); b.add('wedge', 0, 1.5, 3.6, 0.6, 6.4, 3.4, o.col);
      b.box(0, -2.2, 4.54, 0.96, 1.06, 1.24, shade(o.col, -0.2), { t: 'rbox' }); b.pop();
    }
    if (o.fire) {
      b.add('teardrop', 0, -2.8, 0, 2.4, 4, 2.4, '#ff8a2a', { r: [PI, 0, 0], glow: 1 });
      b.add('teardrop', 0, -2.2, 0, 1.5, 2.8, 1.5, '#fff0a0', { r: [PI, 0, 0], glow: 1 });
    }
    b.mark('fire', 0, -1.4, 0); b.mark('door', 0, 6, 2.6); b.pop();
  });
  prop('lander', [7.3, 8.8, 7.4], 'space vehicle', { col: '#dfe5ee', foil: '#ffc94a' }, function (b, o) {
    b.up('hexprism', 0, 2.2, 0, 6, 1.9, 5.2, o.foil, { m: 'metal' }); b.up('pk_trap', 0, 4, 0, 4.4, 2.8, 4, o.col);
    b.up('cyl', 0, 6.7, 0, 1.8, 0.6, 1.8, C.IRON);
    [-1, 1].forEach(function (s) { b.add('tri', s * 1.05, 5.7, 1.72, 1.2, 1, 0.24, '#3f6286', { r: [-0.16, 0, PI - s * 0.3] }); });
    b.box(0, 4, 1.96, 1.5, 1.5, 0.3, shade(o.col, -0.25), { t: 'rbox' });
    b.add('cyl', 0, 4.8, 2.1, 0.7, 0.16, 0.7, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
    for (var i = 0; i < 4; i++) {
      var a = i * HALF + 0.785, x = sin(a), z = cos(a); b.rod([x * 2.2, 3.4, z * 2.2], [x * 4.1, 0.2, z * 4.1], 0.34, o.col);
      b.rod([x * 2.2, 2.3, z * 2.2], [x * 3.7, 0.9, z * 3.7], 0.24, o.col); b.up('cyl', x * 4.1, 0, z * 4.1, 1.5, 0.3, 1.5, o.foil);
    }
    b.up('pk_taper', 0, 1.2, 0, 2.2, 1.1, 2.2, C.IRON); b.up('cyl', 1.2, 6.6, -0.8, 0.14, 1.6, 0.14, C.STEEL); b.push(1.2, 8, -0.8, 0.8, 0, 0);
    b.up('bowl', 0, 0, 0, 1.4, 0.5, 1.4, '#ffffff'); b.pop();
    [-0.55, 0.55].forEach(function (x) { b.rod([x, 3.6, 2.4], [x, 0.4, 3.7], 0.16, o.col); });
    for (i = 0; i < 4; i++) b.box(0, 0.8 + i * 0.66, 3.5 - i * 0.27, 1.1, 0.14, 0.24, o.col);
  });
  prop('rover', [5.7, 5.6, 7.1], 'space vehicle small', { col: '#f4f7fa', col2: '#ff8a3a' }, function (b, o) {
    b.box(0, 1.7, 0, 3.6, 1, 5.4, o.col, { t: 'rbox' }); b.box(0, 2.66, -0.6, 3.4, 0.16, 3.8, '#2c56a8', { dec: 'pk_solar', dw: 1 });
    b.box(0, 1.8, 0, 3.7, 0.3, 5.5, o.col2);
    [2.3, 0, -2.3].forEach(function (z) {
      b.wheel(-2.3, 0.85, z, 1.7, 0.9, { hub: '#c3cad4' }); b.wheel(2.3, 0.85, z, 1.7, 0.9, { hub: '#c3cad4' });
      b.box(0, 0.7, z, 4, 0.3, 0.3, C.IRON);
    });
    [-1.4, 1.4].forEach(function (x) { b.box(x, 0.75, 0, 0.36, 0.34, 5, C.IRON); b.box(x, 0.9, 0, 0.3, 1, 0.5, C.IRON); });
    b.box(0, 2.6, 2, 0.4, 2, 0.4, C.STEEL);
    b.mover('head', 0, 4.6, 2, { swing: 0.6, rate: 0.12 }, function () {
      b.box(0, 0, 0, 2.1, 1, 1, o.col, { t: 'rbox' });
      [-0.5, 0.5].forEach(function (x) {
        b.add('cyl', x, 0.5, 0.5, 0.7, 0.3, 0.7, C.INK, { r: [HALF, 0, 0] }); b.add('sph', x, 0.5, 0.66, 0.4, 0.4, 0.14, '#7ad8ff', { glow: 1 });
      });
    });
    b.rod([1.3, 2.5, 2.4], [1.8, 2.2, 3.7], 0.24, C.STEEL); b.box(1.9, 1.9, 3.8, 0.7, 0.4, 0.4, o.col2);
    b.up('cyl', -1.3, 2.7, -2.1, 0.12, 2.6, 0.12, C.STEEL); b.add('sph', -1.3, 5.3, -2.1, 0.3, 0.3, 0.3, '#ff5a4a', { glow: 1 });
  });
  prop('spaceStation', [30, 15.1, 20.6], 'space air landmark big', { col: '#eef2f7', lit: 1 }, function (b, o) {
    b.push(0, 6.7, 0); b.add('cyl', 0, 0, 0, 5, 16, 5, o.col, { r: [HALF, 0, 0] });
    [-6.4, 0, 6.4].forEach(function (z) { b.add('cyl', 0, 0, z, 5.4, 0.9, 5.4, '#ff8a3a', { r: [HALF, 0, 0] }); });
    b.add('pk_taper', 0, 0, 9, 5, 2.2, 5, '#c3cad4', { r: [HALF, 0, 0] }); b.add('cyl', 0, 0, 10.3, 2.6, 0.8, 2.6, C.IRON, { r: [HALF, 0, 0] });
    b.add('sph', 0, 0, -8, 5, 5, 4, '#c3cad4');
    b.add('cyl', 0, 4.4, 0, 3.6, 5, 3.6, o.col); b.up('hemi', 0, 6.8, 0, 3.6, 1.6, 3.6, '#bfe8f8', { m: 'glass', glow: o.lit ? 0.6 : 0 });
    b.add('cyl', 0, -4, 3, 3, 4, 3, o.col); b.add('sph', 0, -6, 3, 3, 1.4, 3, '#c3cad4');
    sides(b, 2.5, function () {
      [-3.4, 3.4].forEach(function (x) {
        b.add('cyl', x, 0.3, 0, 1.3, 0.24, 1.3, o.lit ? C.WIN : '#3f6286', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0 });
      });
    });
    b.box(0, -0.3, 0, 30, 0.7, 0.7, C.STEEL);
    [-1, 1].forEach(function (s) {
      b.mover('wing', s * 9.6, 0, 0, { swing: 0.35, rate: 0.05, axis: 'x' }, function () {
        [-3, 0, 3].forEach(function (x) { b.box(s * 0.9 + x, -5, 0, 2.7, 10, 0.2, '#2c56a8', { dec: 'pk_solar', dw: 1 }); });
      });
    });
    b.pop(); b.mark('light', 0, 13, 0, { col: '#bfe8f8' });
  });
  /* pieces to build a station out of: they join end to end along z */
  prop('stationModule', [5.6, 5.6, 9.3], 'space air building', { col: '#eef2f7', col2: any('#ff8a3a', '#2f8fe0', '#42b06a'), lit: 1 },
      function (b, o) {
    b.push(0, 2.8, 0); b.add('cyl', 0, 0, 0, 5, 7.6, 5, o.col, { r: [HALF, 0, 0] });
    [-3.9, 3.9].forEach(function (z) {
      b.add('cyl', 0, 0, z, 5.6, 0.8, 5.6, o.col2, { r: [HALF, 0, 0] }); b.add('cyl', 0, 0, z * 1.1, 3.4, 0.7, 3.4, C.IRON, { r: [HALF, 0, 0] });
    });
    sides(b, 2.46, function () {
      [-1.8, 1.8].forEach(function (x) {
        b.add('cyl', x, 0.2, 0, 1.5, 0.24, 1.5, '#c3cad4', { r: [HALF, 0, 0] });
        b.add('cyl', x, 0.2, 0.06, 1.1, 0.24, 1.1, o.lit ? C.WIN : '#3f6286', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0 });
      });
    });
    b.box(0, 2.3, 0, 1.2, 0.4, 5, '#c3cad4'); b.pop();
  });
  prop('stationRing', [22, 22, 3.8], 'space air building big', { col: '#eef2f7', lit: 1 }, function (b, o) {
    b.mover('ring', 0, 11, 0, { spin: 0.14, axis: 'z' }, function () {
      b.add('torus', 0, 0, 0, 22, 14, 22, o.col, { r: [HALF, 0, 0] });
      for (var i = 0; i < 6; i++) {
        var a = i * PI / 3; if (i < 3) b.add('box', 0, 0, i * 0.04, 1, 18, 1, '#c3cad4', { r: [0, 0, -a] });
        b.push(sin(a) * 8.8, cos(a) * 8.8, 0, 0, 0, -a); b.box(0, -1.5, 0, 2.6, 3, 3.3, '#ff8a3a', { t: 'rbox' });
        b.box(0, -0.7, 1.66, 1.6, 1.3, 0.2, o.lit ? C.WIN : '#3f6286', { glow: o.lit ? 1 : 0 }); b.pop();
      }
      b.add('cyl', 0, 0, 0, 5, 3.6, 5, o.col, { r: [HALF, 0, 0] });
      b.add('cyl', 0, 0, 1.8, 3.4, 0.4, 3.4, '#bfe8f8', { r: [HALF, 0, 0], glow: o.lit ? 0.6 : 0 });
    });
  });
  /* the mouth of an oven big enough for planets */
  prop('ovenRim', [24, 25.7, 4.3], 'space light food landmark big fire', { col: '#8a94a6', hot: '#ff8a2a', lit: 1 }, function (b, o) {
    var i, g = o.lit ? 1 : 0; b.push(0, 12, 0); b.add('torus', 0, 0, 0, 24, 20, 24, o.col, { r: [HALF, 0, 0], m: 'metal' });
    b.add('torus', 0, 0, 0.8, 19.6, 6, 19.6, '#4a3a42', { r: [HALF, 0, 0] });
    b.add('torus', 0, 0, 0.2, 18.4, 7, 18.4, o.hot, { r: [HALF, 0, 0], glow: g });
    b.add('torus', 0, 0, -0.6, 16.6, 5, 16.6, '#ffd84a', { r: [HALF, 0, 0], glow: g });
    for (i = 0; i < 12; i++) {
      var a = (i + 0.5) * PI / 6; b.add('hexprism', sin(a) * 9.7, cos(a) * 9.7, 1.9, 1.5, 0.8, 1.3, '#dfe5ee', { r: [HALF, 0, 0], m: 'metal' });
    }
    for (i = 0; i < 6; i++) {
      a = i * PI / 3 + 0.3; b.add('flame', sin(a) * 5, cos(a) * 5, 0.4, 2.4, 3.6, 0.5, i % 2 ? '#ffd84a' : o.hot, { r: [0, 0, PI - a], glow: g });
    }
    b.push(0, 11.4, 1.6); b.add('cyl', 0, 0, 0, 4.6, 0.8, 4.6, '#f7f3e6', { r: [HALF, 0, 0] });
    b.add('disc', 0, 0, 0.46, 4, 4, 0.2, '#fffaf0', { dec: 'ea24_dial' }); b.pop(); b.pop(); b.mark('fire', 0, 12, 0, { size: 8 });
    b.mark('light', 0, 12, 2, { col: o.hot });
  });
  prop('blackHole', [16.2, 7.4, 15.1], 'space air light', { col: '#8a5bff', lit: 1 }, function (b, o) {
    b.push(0, 3.6, 0, 0.42, 0, 0.2); b.add('sph', 0, 0, 0, 5.6, 5.6, 5.6, '#0c0a18');
    b.mover('disc', 0, 0, 0, { spin: 0.6 }, function () {
      [[8, '#fff3c8', 0.9], [10.4, '#ffb347', 0.75], [13, '#ff6a8a', 0.55], [16.5, o.col, 0.4]].forEach(function (q) {
        b.add('torus', 0, 0, 0, q[0], 0.9, q[0], q[1], { a: q[2], glow: o.lit ? 1 : 0.3 });
      });
      b.add('sph', 5.6, 0, 0, 0.8, 0.8, 0.8, '#ffffff', { glow: o.lit ? 1 : 0.3 });
      b.add('sph', -3.6, 0, 5, 0.6, 0.6, 0.6, '#ffffff', { glow: o.lit ? 1 : 0.3 });
    });
    b.pop();
  });
  prop('moonFlag', [5.2, 7, 1.6], 'space small', { col: '#ff8a3a' }, function (b, o) {
    b.up('pk_mound', -1.6, 0, 0, 2, 0.5, 1.6, '#b4b6c2'); b.up('cyl', -1.6, 0, 0, 0.2, 7, 0.2, C.STEEL);
    b.add('flag', 0.5, 5.6, 0, 4.2, 2.8, 0.4, o.col); b.add('star', 0.3, 5.6, 0.14, 1.3, 1.25, 0.4, '#ffffff');
  });
  prop('telescope', [4.1, 7.4, 5.8], 'space school', { col: '#3f5fa8' }, function (b, o) {
    b.rod([0, 4.4, 0], [0, 0, 2.2], 0.3, C.WOOD); b.rod([0, 4.4, 0], [1.9, 0, -1.2], 0.3, C.WOOD); b.rod([0, 4.4, 0], [-1.9, 0, -1.2], 0.3, C.WOOD);
    b.push(0, 4.9, 0, HALF - 0.6, 0, 0); b.up('cyl', 0, -2.6, 0, 1, 2.6, 1, C.GOLD, { m: 'metal' }); b.up('cyl', 0, -0.4, 0, 1.4, 3, 1.4, o.col);
    b.up('cyl', 0, 2.5, 0, 1.8, 0.5, 1.8, C.GOLD, { m: 'metal' }); b.up('cyl', 0, 2.94, 0, 1.4, 0.1, 1.4, '#bfe8f8', { glow: 0.3 });
    b.up('cyl', 0, -3.2, 0, 0.6, 0.7, 0.6, C.INK); b.pop();
  });
  // ---- things that grow a long way from here
  prop('alienTree', [8, 12.5, 6], 'space alien nature tree', { col: any('#ff7ad0', '#7ae0ff', '#c8ff7a'), stem: '#6a4a9a', lit: 1 }, function (b, o) {
    b.add('spiral', 0, 3.4, 0, 1.9, 6.8, 1.9, o.stem); b.up('cyl', 0, 0, 0, 0.9, 8, 0.9, shade(o.stem, 0.2));
    [[0, 10, 0, 5, 1], [2.6, 7.6, 0.6, 2.8, 0], [-2.5, 8.2, -0.5, 3, 0], [0.3, 7.4, 2.4, 2.2, 0]].forEach(function (q, i) {
      if (i) b.rod([0, 6.6, 0], [q[0], q[1], q[2]], 0.34, o.stem);
      b.add('sph', q[0], q[1], q[2], q[3], q[3], q[3], i % 2 ? shade(o.col, 0.25) : o.col, { glow: o.lit ? 0.35 : 0, dec: 'pk_dots', dw: 1 });
    });
    b.up('pk_mound', 0, 0, 0, 5, 0.9, 5, shade(o.stem, -0.2));
  });
  prop('eyePlant', [4.3, 6.9, 3.5], 'space alien nature plant', { col: any('#8fe05a', '#ff9a5a', '#5ad0c8') }, function (b, o) {
    [[0, 5, 0.2, 1.9], [-1.4, 3.4, 0.6, 1.4], [1.4, 3.9, 0.4, 1.5]].forEach(function (q, i) {
      b.rod([0, 0, 0], [q[0] * 0.6, q[1] * 0.55, q[2]], 0.34, o.col); b.rod([q[0] * 0.6, q[1] * 0.55, q[2]], [q[0], q[1], q[2]], 0.3, o.col);
      b.add('sph', q[0], q[1] + q[3] * 0.4, q[2], q[3], q[3], q[3], '#ffffff');
      b.add('sph', q[0], q[1] + q[3] * 0.42, q[2] + q[3] * 0.4, q[3] * 0.5, q[3] * 0.5, q[3] * 0.3, ['#7f4fd0', '#2f8fe0', '#f04a6a'][i]);
      b.add('sph', q[0], q[1] + q[3] * 0.42, q[2] + q[3] * 0.5, q[3] * 0.24, q[3] * 0.24, q[3] * 0.2, C.INK);
      b.add('sph', q[0], q[1] + q[3] * 0.62, q[2] - q[3] * 0.05, q[3] * 1.04, q[3] * 0.66, q[3] * 1.02, shade(o.col, -0.12));
    });
    for (i = 0; i < 5; i++) b.add('leaf', sin(i * 1.257) * 0.95, 0.34, cos(i * 1.257) * 0.95, 0.9, 2, 0.14, shade(o.col, i % 2 ? -0.1 : 0.1),
        { r: [1.25, i * 1.257, 0] });
    var i;
  });
  prop('alienPods', [5.2, 4, 4], 'space alien nature plant light', { col: any('#7dffb0', '#ffb04a', '#a88aff'), lit: 1 }, function (b, o) {
    [[0, 0, 2.3, 3.8], [1.6, 0.6, 1.6, 2.5], [-1.5, 0.7, 1.7, 2.8]].forEach(function (q, i) {
      b.up('egg', q[0], 0.2, q[1], q[2], q[3], q[2], shade(o.col, i * 0.15), { glow: o.lit ? 0.45 : 0, dec: 'pk_dots', dw: 1 });
      b.up('petalcup', q[0], 0, q[1], q[2] * 1.25, q[3] * 0.45, q[2] * 1.25, '#5a4a8a');
    });
    b.up('pk_mound', 0, 0, 0.2, 5, 0.5, 4, '#4a3a6a'); b.mark('light', 0, 3, 0, { col: o.col });
  });
  prop('tentaclePlant', [5, 5.4, 5.4], 'space alien nature plant', { col: any('#b06ce8', '#ff7a9a', '#4ac0b0') }, function (b, o) {
    for (var i = 0; i < 6; i++) {
      var a = i * PI / 3; b.push(sin(a) * 0.9, 0.1, cos(a) * 0.9, 0.24, a - HALF, 0);
      b.up('tentacle', 0.3, 0, 0, 3, 5.4 - (i % 3) * 1.1, 1.3, i % 2 ? o.col : shade(o.col, 0.18)); b.pop();
    }
    b.up('hemi', 0, 0, 0, 3, 1.4, 3, shade(o.col, -0.2));
  });


  // ================================================================ the fairground
  prop('ferris', [26.6, 28.1, 9], 'fair ride landmark big light', { col: '#3f5fa8',
      cols: ['#e8433a', '#ffb81f', '#42a04b', '#2f8fd0', '#8a5bd0', '#ff7fae'], lit: 1 }, function (b, o) {
    var R = 11.4, H = 16, i, a;
    [-3, 3].forEach(function (z) {
      [-1, 1].forEach(function (s) { b.rod([s * 7, 0.22, z * 1.2], [0, H, z], 0.9, o.col, { t: 'box' }); });
      b.rod([-3.8, 7.2, z * 1.1], [3.8, 7.2, z * 1.1], 0.5, o.col, { t: 'box' });
    });
    b.box(0, 0, 0, 17, 0.6, 9, '#c9bfae'); b.box(0, 0.6, 3.4, 6, 0.6, 2, C.PALEWOOD);
    b.mover('wheel', 0, H, 0, { spin: 0.22, axis: 'z' }, function () {
      b.add('cyl', 0, 0, 0, 2.6, 6.8, 2.6, '#ffb81f', { r: [HALF, 0, 0] });
      [-1.7, 1.7].forEach(function (z) {
        b.add('pk_band', 0, 0, z, R * 2.04, 0.6, R * 2.04, o.col, { r: [HALF, 0, 0] });
        if (z > 0) b.add('pk_band', 0, 0, z, R * 1.3, 0.4, R * 1.3, '#e8ecf2', { r: [HALF, 0, 0] });
        for (i = 0; i < 4; i++) b.add('box', 0, 0, z, 0.4, R * 1.9, 0.4, '#e8ecf2', { r: [0, 0, i * PI / 4] });
      });
      for (i = 0; i < 8; i++) {
        a = (i + 0.5) * PI / 4; var c = o.cols[i % o.cols.length] || '#e8433a';
        b.add('sph', sin(a) * R * 0.98, cos(a) * R * 0.98, 2.1, 0.9, 0.9, 0.9, '#fff3b0', { glow: o.lit ? 1 : 0 });
        b.mover('cabin', sin(i * PI / 4) * R, cos(i * PI / 4) * R, 0, { spin: -0.22, axis: 'z' }, function () {
          b.add('cyl', 0, 0, 0, 0.4, 4.2, 0.4, C.STEEL, { r: [HALF, 0, 0] }); b.box(0, -2.7, 0, 3, 1.6, 2.6, c, { t: 'rbox' });
          b.up('cone', 0, -0.5, 0, 3.8, 1.2, 3.6, shade(c, 0.35)); b.up('cyl', 0, -1.4, 0, 0.3, 1.4, 0.3, C.STEEL);
        });
      }
    });
    b.mark('light', 0, H, 3, { col: '#fff3b0' });
  });
  function horse(b, c, mane) {
    b.box(0, 0, 0, 0.9, 1.1, 2.4, c, { t: 'rbox' }); b.rod([0, 0.8, 1], [0, 2, 1.5], 0.7, c, { t: 'rbox', d: 0.8 });
    b.add('rbox', 0, 2.2, 1.9, 0.6, 0.7, 1.2, c, { r: [0.4, 0, 0] }); b.rod([0, 1, 0.7], [0, 2.4, 1.15], 0.3, mane, { t: 'box', d: 0.5 });
    b.rod([0, 0.3, 0.9], [0, -1.1, 1.5], 0.7, c, { t: 'box', d: 0.34 }); b.rod([0, 0.3, -0.9], [0, -1.1, -1.5], 0.7, c, { t: 'box', d: 0.34 });
    b.rod([0, 0.9, -1.1], [0, 0, -1.7], 0.3, mane, { t: 'rbox' }); b.box(0, 0.96, -0.1, 1, 0.3, 0.9, mane, { t: 'rbox' });
  }
  prop('carousel', [16, 14.6, 16], 'fair ride landmark light', { col: '#e8433a', cols: ['#ffffff', '#ffd76a', '#a9d8f0', '#ffb7d0', '#c9e8a0'], n: 4,
      lit: 1 }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 4, 2, 8), i, a; b.up('cyl', 0, 0, 0, 16, 0.9, 16, '#d9c4a0');
    b.mover('carousel', 0, 0.9, 0, { spin: 0.5 }, function () {
      b.up('cyl', 0, 0, 0, 14.8, 0.5, 14.8, shade(o.col, 0.1)); b.up('cyl', 0, 0.5, 0, 3, 7, 3, '#fff3dc', { dec: 'jl25_chute', dw: 1 });
      b.up('cyl', 0, 7.4, 0, 15, 1.1, 15, o.col); b.up('cyl', 0, 7.2, 0, 15.4, 0.3, 15.4, C.GOLD); b.up('cyl', 0, 8.44, 0, 15.4, 0.3, 15.4, C.GOLD);
      b.up('cone', 0, 8.6, 0, 15.6, 4, 15.6, o.col, { dec: 'xm_parachute', dw: 1 }); b.up('sph', 0, 12.4, 0, 1.3, 1.3, 1.3, C.GOLD, { m: 'metal' });
      for (i = 0; i < 10; i++) {
        a = i * TAU / 10; b.add('sph', sin(a) * 7.5, 7.95, cos(a) * 7.5, 0.6, 0.6, 0.6, '#fff3b0', { glow: o.lit ? 1 : 0 });
      }
      for (i = 0; i < n; i++) {
        a = i / n * TAU; b.push(sin(a) * 5.2, 0, cos(a) * 5.2, 0, a + HALF, 0); b.up('cyl', 0, 0.4, 0, 0.24, 7, 0.24, C.GOLD);
        b.mover('horse', 0, 2.6, 0, { bob: 0.7, rate: 0.36, phase: i * 2.4 }, (function (c) {
          return function () { horse(b, c, o.col); b.mark('seat', 0, 1.2, 0); };
        })(o.cols[i % o.cols.length] || '#ffffff'));
        b.pop();
      }
    });
  });
  prop('helterSkelter', [12.8, 24.4, 13.2], 'fair ride landmark tower', { col: '#e8433a', slide: '#ffd23f', lit: 0 }, function (b, o) {
    var i, n = 18, last = null; b.up('pk_taper', 0, 0, 0, 9, 16, 9, o.col, { dec: 'candy', dw: 1 }); b.up('cyl', 0, 16, 0, 7.4, 0.5, 7.4, C.PALEWOOD);
    for (i = 0; i < 6; i++) b.up('cyl', sin(i * PI / 3) * 3.2, 16.4, cos(i * PI / 3) * 3.2, 0.3, 3, 0.3, '#fff6e2');
    b.up('cone', 0, 19.3, 0, 8.6, 3.6, 8.6, o.col, { dec: 'xm_parachute', dw: 1 }); b.up('cyl', 0, 22.6, 0, 0.2, 1.8, 0.2, C.INK);
    b.add('flag', 0.9, 23.8, 0, 1.8, 1.2, 0.2, '#ffd23f');
    for (i = 0; i <= n; i++) {
      var t = i / n, a = t * TAU * 1.5 + 0.8, y = 15.8 - t * 15, R = 4.3 + (16 - y) * 0.09 + 0.3, at = [sin(a) * R, y, cos(a) * R];
      if (last) {
        b.rod(last, at, 2.3, i % 2 ? o.slide : shade(o.slide, -0.08), { t: 'box', d: 0.34 }); var out = (R + 1) / R;
        b.rod([last[0] * out, last[1] + 0.24, last[2] * out], [at[0] * out, at[1] + 0.24, at[2] * out], 0.24, '#2f8fd0', { t: 'box', d: 0.6 });
      }
      last = at;
    }
    for (i = 0; i < 10; i++) b.add('sph', sin(i * PI / 5) * 4.2, 19.3, cos(i * PI / 5) * 4.2, 0.6, 0.6, 0.6, '#fff3b0', { glow: o.lit ? 1 : 0 });
    b.up('pk_portal', 0, 0, 4.3, 2.4, 4.6, 0.6, '#3a2030'); b.mark('top', 0, 16.5, 0); if (o.lit) b.mark('light', 0, 18, 0, { col: '#fff3b0' });
  });
  prop('bigTop', [23, 18.7, 23], 'fair building landmark tent big', { col: any('#e8433a', '#2f6fd4', '#8a5bd0'), lit: 0 }, function (b, o) {
    var i, a, st = { dec: 'xm_parachute', dw: 1 }; b.up('cyl', 0, 0, 0, 20, 7, 20, o.col, st); b.up('cone', 0, 7, 0, 23, 8.4, 23, o.col, st);
    b.up('cyl', 0, 6.7, 0, 22.4, 0.9, 22.4, '#ffd23f'); b.up('cyl', 0, 14.6, 0, 1, 3.4, 1, C.GOLD);
    b.add('flag', 1.9, 17.6, 0, 3.6, 2.2, 0.4, '#ffd23f');
    for (i = 0; i < 8; i++) {
      a = (i + 0.5) * PI / 4; b.up('cyl', sin(a) * 10.7, 0, cos(a) * 10.7, 0.4, 8.4, 0.4, '#fff6e2');
      b.add('sph', sin(a) * 10.7, 8.6, cos(a) * 10.7, 0.8, 0.8, 0.8, '#ffd23f', { glow: o.lit ? 1 : 0 });
    }
    b.up('pk_portal', 0, 0, 9.9, 6, 6.4, 0.8, '#3a2030');
    [-1, 1].forEach(function (s) { b.up('pk_tieback', s * 2.1, 0.05, 10.5, 3, 6, 1, '#ffd23f', { r: [0, s < 0 ? 0 : PI, 0] }); });
    b.sign('CIRCUS', 0, 6.4, 11, 7, 1.7, 0.4, '#fff6e2', '#c8202c'); b.mark('door', 0, 0, 12);
  });
  prop('tent', [7, 5.6, 8.4], 'camp fair tent small', { col: any('#f28a2a', '#42a04b', '#2f8fd0', '#e8433a') }, function (b, o) {
    b.push(0, 0, 0, 0, HALF, 0); b.up('pk_gable', 0, 0, 0, 6.4, 5.4, 6.6, o.col);
    [-1, 1].forEach(function (s) { b.rod([0, 0, s * 3.42], [0, 5.52, 0], 6.8, shade(o.col, 0.12), { t: 'box', d: 0.16 }); }); b.pop();
    b.up('pk_pyr', 0, 0, 3.22, 3.6, 4.6, 0.2, '#3a2a30'); b.rod([0, 0, 3.4], [0, 5.6, 3.3], 0.2, C.PALEWOOD);
    b.rod([0, 5.5, 3.4], [0, 0, 5], 0.08, '#fff6e2');
    [-1, 1].forEach(function (s) { b.add('box', s * 1.25, 1.9, 3.36, 0.8, 3.6, 0.1, shade(o.col, 0.3), { r: [0, 0, s * 0.5] }); });
  });
  prop('ticketBooth', [6.4, 10.3, 6.4], 'fair building theatre film small', { col: '#e8433a', text: 'TICKETS', lit: 1 }, function (b, o) {
    b.box(0, 0, 0, 5.2, 0.6, 5.2, shade(o.col, -0.3)); b.box(0, 0.6, 0, 4.6, 6.6, 4.6, o.col);
    b.box(0, 0.6, 0, 4.7, 2.2, 4.7, '#fff3dc', { dec: 'xm_parachute', dw: 1 }).c = o.col; b.up('pk_portal', 0, 3, 2.2, 3.2, 3, 0.4, C.GOLD);
    b.up('pk_portal', 0, 3.1, 2.3, 2.7, 2.6, 0.4, o.lit ? '#ffe9a6' : '#3a2a30', { glow: o.lit ? 0.9 : 0 }); b.box(0, 2.8, 2.6, 3.6, 0.3, 1, C.GOLD);
    b.sign(o.text, 0, 6, 2.45, 4.6, 1.05, 0.3, '#fff6e2', '#c8202c'); b.up('cyl', 0, 7.2, 0, 6, 0.5, 6, C.GOLD);
    b.box(0, 0.6, -2.32, 2.4, 5, 0.3, C.GOLD); b.box(0, 0.6, -2.4, 2, 4.7, 0.3, shade(o.col, -0.25));
    b.add('star', 0, 4.1, -2.6, 1.1, 1.05, 0.12, C.GOLD);
    b.up('cone', 0, 7.6, 0, 6.4, 2.2, 6.4, o.col, { dec: 'xm_parachute', dw: 1 }); b.up('sph', 0, 9.6, 0, 0.7, 0.7, 0.7, C.GOLD, { m: 'metal' });
    b.mark('light', 0, 4.4, 2.6, { col: '#ffe9a6' });
  });
  prop('highStriker', [5.2, 18.1, 5], 'fair game landmark', { col: '#2f8fd0', lit: 1 }, function (b, o) {
    b.box(0, 0, 0, 4.4, 0.8, 5, C.WOOD); b.box(0, 0.8, -1.2, 2.4, 15, 0.8, o.col); b.box(0, 1.6, -0.8, 1, 13.6, 0.24, '#fff6e2');
    for (var i = 0; i < 6; i++) b.box(0, 2.4 + i * 2, -0.72, 1.12, 1.3, 0.24, ['#42a04b', '#8fca45', '#ffd23f', '#ffb02e', '#f28a2a', '#e8433a'][i]);
    b.box(0, 5, -0.5, 0.7, 0.9, 0.3, C.INK); b.add('handbell', 0, 16.9, -1, 2.6, 2.4, 2.6, C.GOLD, { m: 'metal' });
    b.up('cyl', 0, 0.8, 1.4, 1.8, 0.6, 1.8, '#e8433a'); b.rod([1.7, 0.8, 1.8], [2.2, 4.4, 1.2], 0.2, C.PALEWOOD);
    b.add('cyl', 2.22, 4.6, 1.16, 1, 1.7, 1, C.WOOD, { r: [HALF, 0.4, 0] });
    [-1.4, 1.4].forEach(function (x) {
      for (var j = 0; j < 6; j++) b.add('sph', x, 2.4 + j * 2.4, -0.9, 0.5, 0.5, 0.5, '#fff3b0', { glow: o.lit ? 1 : 0 });
    });
    b.mark('top', 0, 1.4, 1.4);
  });
  prop('bumperCar', [4.8, 6.3, 6.4], 'fair ride vehicle small', { col: any('#e8433a', '#2f8fd0', '#ffb81f', '#42a04b', '#8a5bd0') }, function (b, o) {
    b.box(0, 0.04, 0, 4.8, 1.16, 6.4, C.INK, { t: 'pk_plump' }); b.box(0, 0.9, 0, 4.2, 1.5, 5.6, o.col, { t: 'pk_plump' });
    b.box(0, 1.9, -0.5, 2.6, 0.7, 2.4, C.INK, { t: 'rbox' }); b.box(0, 2.1, -1.7, 2.8, 1.7, 0.6, shade(o.col, 0.4), { t: 'rbox' });
    b.rod([0, 2, 1.5], [0, 3, 0.7], 0.24, C.STEEL); b.add('torus', 0, 3.1, 0.62, 1.5, 0.8, 1.5, C.INK, { r: [0.7, 0, 0] });
    b.add('star', 0, 1.6, 2.84, 1.2, 1.15, 0.16, '#fff3b0');
    [-1.4, 1.4].forEach(function (x) { b.add('sph', x * 0.9, 1.75, 2.72, 0.9, 0.9, 0.5, '#fffbe0', { glow: 0.7 }); });
    b.up('cyl', 0, 1.6, -2.4, 0.2, 4.6, 0.2, C.STEEL); b.add('sph', 0, 6.1, -2.4, 0.5, 0.5, 0.5, '#7ad8ff', { glow: 1 });
    b.mark('seat', 0, 2.6, -0.5);
  });
  prop('swingBoat', [12.1, 13.9, 7.6], 'fair ride landmark pirate', { col: '#8a5634', col2: C.GOLD }, function (b, o) {
    [-2.8, 2.8].forEach(function (z) {
      [-1, 1].forEach(function (s) { b.rod([s * 5.6, 0.16, z * 1.2], [0, 13.4, z], 0.8, '#e8433a', { t: 'box' }); });
    });
    b.add('cyl', 0, 13.4, 0, 1.1, 6.6, 1.1, o.col2, { r: [HALF, 0, 0] });
    b.mover('boat', 0, 13.4, 0, { swing: 0.55, rate: 0.2, axis: 'z' }, function () {
      [-3, 3].forEach(function (x) { b.rod([0, 0, 0], [x, -9, 0], 0.5, C.STEEL); }); b.push(0, -11.6, 0, 0, HALF, 0);
      b.up('pk_hull', 0, 0, 0, 4, 4, 11, o.col); b.add('pk_deck', 0, 2, 0.16, 3.6, 0.3, 10, '#c99a62');
      b.up('cone', 0, 3.2, 5.6, 0.9, 1.6, 0.9, o.col2);
      [-2.4, 0, 2.4].forEach(function (z) { b.box(0, 2.1, z, 2.8, 0.7, 0.8, '#e8433a', { t: 'rbox' }); b.mark('seat', 0, 2.8, z); }); b.pop();
    });
  });
  prop('teacupRide', [14.1, 5, 14], 'fair ride food', { cols: ['#ff9ec7', '#a9d8f0', '#ffe08a', '#b8e0a0'] }, function (b, o) {
    b.mover('saucer', 0, 0, 0, { spin: 0.4 }, function () {
      b.up('cyl', 0, 0, 0, 14, 0.7, 14, '#fdf6e6', { st: 1 }); b.up('pk_taper', 0, 0.7, 0, 2.6, 3, 2.6, '#e8433a');
      b.up('sph', 0, 3.4, 0, 1.6, 1.6, 1.6, C.GOLD, { m: 'metal' });
      for (var i = 0; i < 4; i++) {
        var a = i * HALF, c = o.cols[i % o.cols.length] || '#ff9ec7';
        b.mover('cup', sin(a) * 4.6, 0.7, cos(a) * 4.6, { spin: -1.1 }, (function (c2, k) {
          return function () {
            b.up('cyl', 0, 0, 0, 4.4, 0.24, 4.4, shade(c2, 0.4)); b.up('pk_cup', 0, 0.2, 0, 3.8, 2.4, 3.8, c2);
            b.add('arch', 2, 1.5, 0, 1.6, 0.9, 0.4, c2, { r: [0, 0, -HALF] }); b.up('cyl', 0, 0.4, 0, 0.4, 1.5, 0.4, C.GOLD);
            b.up('cyl', 0, 1.8, 0, 1.2, 0.2, 1.2, C.GOLD); b.mark('seat', 0, 0.8, 1);
          };
        })(c, i));
      }
    });
  });
  prop('bouncyCastle', [16.6, 11.9, 14.5], 'fair play castle party bounce', { col: '#ff5f8f', col2: '#ffd23f', col3: '#52b6ea' }, function (b, o) {
    b.box(0, 0, 0, 15, 2, 12, o.col3, { t: 'rbox' });
    for (var i = 0; i < 6; i++) b.add('cyl', -6 + i * 2.4, 1.9, 0.6, 2.5, 10.6, 1.3, i % 2 ? shade(o.col3, 0.25) : shade(o.col3, 0.1),
        { r: [HALF, 0, 0] });
    [[-6.6, -5], [6.6, -5], [-6.6, 5], [6.6, 5]].forEach(function (q, n) {
      b.up('cyl', q[0], 1.4, q[1], 2.9, 7, 2.9, n % 2 ? o.col : o.col2); b.up('cyl', q[0], 7.6, q[1], 3.4, 1, 3.4, n % 2 ? o.col2 : o.col);
      b.up('cone', q[0], 8.5, q[1], 3.3, 3.4, 3.3, o.col3);
    });
    b.box(0, 1.4, -5.4, 11, 6, 1.6, o.col, { t: 'rbox' });
    [-1, 1].forEach(function (s) { b.box(s * 6.7, 1.4, 0, 1.4, 4, 8, o.col2, { t: 'rbox' }); });
    for (i = 0; i < 4; i++) b.box(-4.2 + i * 2.8, 7.1, -5.4, 1.6, 1.4, 1.6, o.col2, { t: 'rbox' }); b.face(0, 5, -4.56, 3.6, { cheek: '#ffb7d0' });
    b.box(0, 0, 6.8, 6, 1, 2, o.col, { t: 'rbox' }); b.mark('top', 0, 2.6, 0);
  });
  prop('prizeWheel', [7, 9.6, 2.2], 'fair game party', { lit: 1 }, function (b, o) {
    b.rod([-2.4, 0, -0.6], [0, 5.6, -0.4], 0.44, C.WOOD, { t: 'box' }); b.rod([2.4, 0, -0.6], [0, 5.6, -0.4], 0.44, C.WOOD, { t: 'box' });
    b.rod([0, 0, 1.2], [0, 5.4, -0.2], 0.4, C.WOOD, { t: 'box' });
    b.mover('wheel', 0, 5.6, 0.2, { spin: 0.7, axis: 'z' }, function () {
      b.add('cyl', 0, 0, 0, 7, 0.4, 7, C.GOLD, { r: [HALF, 0, 0] });
      ['#e8433a', '#ffd23f', '#42a04b', '#2f8fd0', '#ff7fae', '#f28a2a', '#8a5bd0', '#23a69a'].forEach(function (c, i) {
        b.push(0, 0, 0.16, 0, 0, i * PI / 4); b.add('tri', 0, 1.64, 0, 2.6, 3.26, 0.3, c, { r: [0, 0, PI] });
        b.add('sph', 0.0, 3.2, 0.1, 0.4, 0.4, 0.4, '#fff3b0', { glow: o.lit ? 1 : 0 }); b.pop();
      });
      b.add('cyl', 0, 0, 0.3, 1.2, 0.4, 1.2, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
    });
    b.add('tri', 0, 9.05, 0.4, 0.9, 1, 0.3, C.INK, { r: [0, 0, PI] }); b.box(0, 8.9, 0, 0.5, 0.5, 0.9, C.INK);
    b.box(0, 5.6, -0.5, 0.4, 3.4, 0.3, C.WOOD);
  });
  prop('fairGate', [20.6, 14.9, 2.6], 'fair gate landmark light', { col: '#e8433a', text: 'FUN FAIR', bye: 'COME AGAIN', lit: 1 }, function (b, o) {
    [-9, 9].forEach(function (x) {
      b.box(x, 0, 0, 2.6, 0.8, 2.6, C.GOLD); b.box(x, 0.8, 0, 2, 9, 2, o.col, { dec: 'candy', dw: 1 }); b.box(x, 9.8, 0, 2.6, 0.7, 2.6, C.GOLD);
      b.up('cone', x, 10.4, 0, 2.6, 3, 2.6, '#2f8fd0'); b.up('sph', x, 13.2, 0, 0.9, 0.9, 0.9, '#ffd23f', { glow: o.lit ? 1 : 0 });
    });
    b.box(0, 8.8, 0, 16, 0.7, 1, C.GOLD); b.sign(o.text, 0, 9.4, 0, 13, 3, 0.8, '#fff6e2', '#c8202c', { glow: o.lit ? 0.6 : 0 });
    b.push(0, 0, 0, 0, PI, 0); b.sign(o.bye, 0, 9.44, 0.46, 12.9, 2.92, 0.12, '#fff6e2', '#2f6fd4', { glow: o.lit ? 0.6 : 0 }); b.pop();
    b.add('arch', 0, 13.3, 0, 13.4, 3.2, 0.94, o.col);
    for (var i = 0; i < 11; i++) {
      var a = (i + 0.5) / 11 * PI; b.add('sph', -cos(a) * 6.7 * 0.9, 11.9 + sin(a) * 2.7, 0, 0.6, 0.6, 1.6, '#fff3b0', { glow: o.lit ? 1 : 0 });
    }
    b.add('star', 0, 13.2, 0, 2.2, 2.1, 1.5, '#ffd23f', { glow: o.lit ? 0.9 : 0 });
  });
  prop('torch', [1.1, 5.6, 1.1], 'light fire castle camp small', { lit: 1, h: 3.8 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 0.36, o.h, 0.36, C.WOOD); b.up('pk_taper', 0, o.h - 0.5, 0, 1.1, 0.8, 1.1, C.IRON, { r: [PI, 0, 0] });
    if (o.lit) {
      b.up('teardrop', 0, o.h + 0.1, 0, 1, 1.7, 1, '#ff8a2a', { glow: 1 }); b.up('teardrop', 0, o.h + 0.16, 0.1, 0.6, 1, 0.8, '#ffe27a', { glow: 1 });
    }
    b.mark('fire', 0, o.h + 0.8, 0);
  });
  prop('campfire', [4.9, 3.4, 4.9], 'light fire camp', { lit: 1 }, function (b, o) {
    for (var i = 0; i < 9; i++) {
      var a = i * TAU / 9; b.up('pk_rock', sin(a) * 1.95, 0, cos(a) * 1.95, 1.1, 0.8, 1, i % 2 ? '#8d929c' : '#a5a9b2', { r: [0, i, 0] });
    }
    b.up('cyl', 0, 0, 0, 3.4, 0.16, 3.4, '#4a3a34');
    for (i = 0; i < 4; i++) { a = i * HALF + 0.4; b.rod([sin(a) * 1.3, 0.2, cos(a) * 1.3], [-sin(a) * 0.3, 1.5, -cos(a) * 0.3], 0.44, C.TRUNK); }
    if (o.lit) {
      b.up('teardrop', 0, 0.4, 0, 1.9, 3, 1.9, '#ff7a22', { glow: 1 }); b.up('teardrop', 0.24, 0.5, 0.4, 1.2, 2, 1.3, '#ffb02e', { glow: 1 });
      b.up('teardrop', 0, 0.6, 0.55, 0.7, 1.2, 0.8, '#fff0a0', { glow: 1 });
    }
    b.mark('fire', 0, 1.6, 0); b.mark('light', 0, 1.6, 0, { col: '#ffb02e' });
  });


  // ============================================================= farm and frontier
  /* the storybook mill: four sails and a cap */
  prop('windmill', [19.9, 24.1, 11.1], 'building farm country landmark', { col: '#fbefd8', cap: '#a8503f', sail: '#fff8ea', lit: 0 },
      function (b, o) {
    b.up('pk_taper', 0, 0, 0, 10, 14, 10, o.col); b.up('cyl', 0, 0, 0, 10.4, 1.2, 10.4, '#a39c92'); b.up('cyl', 0, 6, 0, 9.4, 0.4, 9.4, o.cap);
    b.up('hemi', 0, 13.8, 0, 7.6, 3.6, 7.6, o.cap); b.up('sph', 0, 17, 0, 0.8, 0.8, 0.8, C.GOLD);
    door(b, 0, 0.3, 4.7, 2.6, 5, '#3f7f9a', { round: 1, glass: 0 });
    [[0, 8.4, 4.02], [2.6, 10.6, 2.7]].forEach(function (q, i) {
      b.push(q[0], q[1], q[2], 0, i * 0.76, 0); pane(b, 0, 0, 0, 1.5, 1.8, { lit: o.lit }); b.pop();
    });
    b.add('cyl', 0, 14.2, 3.8, 1.3, 2.4, 1.3, C.DARKWOOD, { r: [HALF, 0, 0] });
    b.mover('sails', 0, 14.2, 5.1, { spin: 0.55, axis: 'z' }, function () {
      b.add('cyl', 0, 0, 0, 1.6, 0.6, 1.6, C.GOLD, { r: [HALF, 0, 0] });
      for (var i = 0; i < 4; i++) {
        b.push(0, 0, 0, 0, 0, i * HALF + 0.4); b.box(0, 0, 0, 0.44, 10.4, 0.34, C.WOOD); b.box(0.95, 2.2, 0.02, 1.8, 7.8, 0.12, o.sail);
        for (var j = 0; j < 4; j++) b.box(0.95, 2.7 + j * 2, 0.05, 1.9, 0.22, 0.26, C.WOOD); b.pop();
      }
    });
    b.mark('door', 0, 0, 6);
  });
  prop('windPump', [7.7, 17.3, 7.4], 'farm frontier desert landmark lopsided', { col: '#c3cad4' }, function (b, o) {
    for (var i = 0; i < 4; i++) {
      var a = i * HALF + 0.785; b.rod([sin(a) * 3.2, 0, cos(a) * 3.2], [sin(a) * 0.5, 13, cos(a) * 0.5], 0.36, C.WOOD, { t: 'box' });
    }
    [2.6, 6, 9.4].forEach(function (y) {
      var w = 4.6 - y * 0.29;
      [-1, 1].forEach(function (s) { b.box(0, y, s * w / 2, w, 0.24, 0.24, C.WOOD); b.box(s * w / 2, y, 0, 0.24, 0.24, w, C.WOOD); });
    });
    b.box(0, 12.8, 0, 1.4, 0.4, 1.4, C.WOOD);
    b.mover('head', 0, 13.4, 0, { swing: 0.35, rate: 0.05 }, function () {
      b.box(0, -0.4, 0, 0.7, 0.8, 2, C.IRON); b.box(0, 0, -2.4, 0.2, 0.2, 3.4, C.IRON); b.box(0, -0.8, -4, 0.14, 1.9, 1.8, '#e8433a');
      b.mover('fan', 0, 0, 1.2, { spin: 1.6, axis: 'z' }, function () {
        b.add('cyl', 0, 0, 0, 1, 0.5, 1, C.IRON, { r: [HALF, 0, 0] }); b.add('pk_band', 0, 0, 0, 5.4, 0.16, 5.4, C.STEEL, { r: [HALF, 0, 0] });
        for (var j = 0; j < 12; j++) b.push(0, 0, 0, 0, 0, j * PI / 6).add('box', 0, 2.3, 0, 0.95, 3.1, 0.08, j % 2 ? o.col : shade(o.col, -0.12),
            { r: [0, 0.4, 0] }), b.pop();
      });
    });
  });
  prop('waterTower', [9.4, 20.4, 10.6], 'frontier industry landmark wood', { col: '#a8623a', text: '' }, function (b, o) {
    [[-3, -3], [3, -3], [-3, 3], [3, 3]].forEach(function (q) {
      b.rod([q[0] * 1.2, 0, q[1] * 1.2], [q[0], 10, q[1]], 0.7, C.DARKWOOD, { t: 'box' });
    });
    [-1, 1].forEach(function (s) {
      b.rod([-3.4, 1.4, s * 3.4], [3.1, 8.6, s * 3.1], 0.3, C.DARKWOOD, { t: 'box' });
      b.rod([s * 3.4, 1.4, 3.4], [s * 3.1, 8.6, -3.1], 0.3, C.DARKWOOD, { t: 'box' });
    });
    b.box(0, 9.8, 0, 7.6, 0.5, 7.6, C.DARKWOOD); b.up('cyl', 0, 10.3, 0, 8, 6.6, 8, o.col, { dec: 'jl_staves', dw: 1 });
    [11.2, 13.4, 15.6].forEach(function (y) { b.up('cyl', 0, y, 0, 8.14, 0.34, 8.14, C.IRON); }); b.up('cone', 0, 16.8, 0, 9.4, 3.6, 9.4, '#6b5566');
    b.rod([0, 10.2, 3.6], [0, 7.4, 5.6], 0.7, C.IRON); if (o.text) b.sign(o.text, 0, 12.2, 4, 5, 1.6, 0.4, '#fff3dc', '#5a2a14');
    b.mark('water', 0, 7.2, 5.7);
  });
  prop('falseFront', [12.2, 13.7, 13.2], 'frontier building shop town',
      { wall: any('#c98a5a', '#a86a44', '#d9a86a', '#8fa8a0', '#c9765a'), text: any('SALOON', 'GENERAL STORE', 'BANK', 'HOTEL', 'SHERIFF'), lit: 0 },
      function (b, o) {
    b.box(0, 0.5, -1.8, 10.6, 7.6, 9, o.wall, { dec: 'ea24_barnboards', dw: 1 }); b.box(0, 0.5, 2.7, 11, 11.6, 0.6, shade(o.wall, 0.1));
    b.box(0, 12.1, 2.7, 6.6, 1.3, 0.6, shade(o.wall, 0.1)); b.box(0, 13.3, 2.8, 7.2, 0.4, 0.9, '#fff3dc');
    [-4.4, 4.4].forEach(function (x) { b.box(x, 12, 2.8, 2.4, 0.4, 0.9, '#fff3dc'); });
    b.sign(o.text, 0, 9.2, 2.85, 9, 2.1, 0.5, '#fff3dc', '#5a2a14');
    b.box(0, 0, 4.4, 12, 0.6, 4.4, C.WOOD, { st: 1 }); b.box(0, 7.6, 4.6, 12.2, 0.3, 4.4, C.DARKWOOD);
    [-5.6, -1.9, 1.9, 5.6].forEach(function (x) {
      b.box(x, 0.6, 6.3, 0.4, 7, 0.4, C.DARKWOOD); if (abs(x) > 2) b.box(x * 0.67, 2.2, 6.3, 3.6, 0.26, 0.26, C.DARKWOOD);
    });
    [-3.3, 3.3].forEach(function (x) { pane(b, x, 2.4, 3, 2.4, 3.2, { lit: o.lit, trim: '#fff3dc' }); }); b.box(0, 0.6, 2.8, 3, 5.6, 0.5, '#4a3026');
    [-0.72, 0.72].forEach(function (x) {
      b.box(x, 2, 3.1, 1.36, 2.8, 0.2, C.WOOD); [0, 1].forEach(function (i) { b.box(x, 2.4 + i * 1.1, 3.16, 1, 0.7, 0.2, shade(C.WOOD, -0.2)); });
    });
    // and what the street does not see: a plain back, and the props that hold the front up
    backWall(b, -6.3, { door: [-0.8, 0.54] }); [-3, 3].forEach(function (x) { b.rod([x, 8, -1.6], [x, 11.6, 2.5], 0.4, C.DARKWOOD); });
    b.mark('door', 0, 0.6, 4);
  });
  prop('hayBale', [3, 2.9, 2.8], 'farm country frontier small', { col: '#e8c05a' }, function (b, o) {
    b.add('cyl', 0, 1.4, 0, 2.8, 2.8, 2.8, o.col, { r: [0, 0, HALF] });
    [-0.8, 0.8].forEach(function (x) { b.add('cyl', x, 1.4, 0, 2.86, 0.18, 2.86, shade(o.col, -0.3), { r: [0, 0, HALF] }); });
    [-1.4, 1.4].forEach(function (x) {
      b.add('cyl', x * 1.01, 1.4, 0, 2, 0.1, 2, shade(o.col, -0.12), { r: [0, 0, HALF] });
      b.add('cyl', x * 1.03, 1.4, 0, 1, 0.1, 1, shade(o.col, 0.15), { r: [0, 0, HALF] });
    });
  });
  prop('haystack', [7, 6.4, 7], 'farm country', { col: '#ecc65e' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 6.6, 2.6, 6.6, o.col); b.up('hemi', 0, 2.5, 0, 7, 3.6, 7, shade(o.col, 0.08));
    [1, 2.1].forEach(function (y) { b.up('cyl', 0, y, 0, 6.72, 0.2, 6.72, shade(o.col, -0.16)); }); b.rod([2.6, 0, 3], [1, 5.6, 2.36], 0.2, C.WOOD);
    [-0.4, 0, 0.4].forEach(function (x) { b.rod([1 + x, 5.6, 2.34], [0.86 + x, 6.4, 2.2], 0.1, C.STEEL); });
    b.rod([0.5, 5.55, 2.36], [1.5, 5.55, 2.36], 0.12, C.STEEL); b.rod([-2.6, 2, 2.2], [-3.4, 3, 2.8], 0.12, shade(o.col, -0.1));
  });
  prop('scarecrow', [6.1, 8, 2.9], 'farm country friendly', { col: '#c8503f', hat: '#a8703e' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 0.36, 5.4, 0.36, C.WOOD); b.rod([-2.6, 4.5, 0], [2.6, 4.5, 0], 0.3, C.WOOD);
    b.box(0, 2.6, 0, 1.7, 2.4, 0.9, o.col, { t: 'rbox' }); b.add('box', 0.4, 3.2, 0.42, 0.6, 0.6, 0.14, '#ffd23f', { r: [0, 0, 0.2] });
    b.add('box', -0.4, 4.1, 0.42, 0.5, 0.5, 0.14, '#4a9ad0', { r: [0, 0, -0.15] }); b.box(0, 1, 0, 1.6, 1.8, 0.8, '#4a6aa8', { t: 'rbox' });
    [-1, 1].forEach(function (s) {
      b.add('rbox', s * 1.6, 4.4, 0, 1.7, 0.9, 0.8, o.col, { r: [0, 0, s * -0.12] });
      for (var i = -1; i < 2; i++) b.rod([s * 2.4, 4.4, 0], [s * 3, 4.2 + i * 0.3, i * 0.1], 0.12, '#ecc65e');
    });
    b.add('sph', 0, 5.9, 0, 1.7, 1.7, 1.5, '#f0d9a4'); b.face(0, 5.96, 0.68, 1.3, { cheek: '#f08a6a' });
    b.add('tri', 0, 5.76, 0.8, 0.3, 0.34, 0.2, '#f28a2a'); b.up('cyl', 0, 6.5, 0, 2.9, 0.2, 2.9, o.hat);
    b.up('pk_taper', 0, 6.64, 0, 1.8, 1.4, 1.8, o.hat); b.up('cyl', 0, 6.7, 0, 1.76, 0.3, 1.76, '#e8433a');
    b.up('pk_mound', 0, 0, 0, 1.9, 0.4, 1.9, '#7a5638');
  });
  prop('cornStalk', [3.8, 6.9, 3.8], 'farm plant country', { col: '#6cb84a' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 0.34, 5.6, 0.34, o.col);
    for (var i = 0; i < 6; i++) {
      b.push(0, 1 + i * 0.7, 0, 0, i * 2.2, 0); b.add('leaf', 0, 0.5, 1.05, 0.6, 2.6, 0.1, i % 2 ? shade(o.col, 0.14) : o.col, { r: [0.95, 0, 0] });
      b.pop();
    }
    [[0.36, 3, 0.1], [-0.32, 4, 0.14]].forEach(function (q, i) {
      b.up('capsule', q[0], q[1], q[2], 0.66, 1.5, 0.66, '#ffd23f', { dec: 'jl_kernels', dw: 1, r: [0, 0, i ? 0.3 : -0.3] });
      b.add('leaf', q[0] * 1.5, q[1] + 0.4, q[2], 0.7, 1.5, 0.2, shade(o.col, 0.2), { r: [0, 0, i ? 0.5 : -0.5] });
    });
    for (i = 0; i < 4; i++) b.rod([0, 5.4, 0], [sin(i * 1.57) * 0.5, 6.9, cos(i * 1.57) * 0.5], 0.12, '#e0b84e');
  });
  prop('pumpkin', [2.8, 2.6, 2.8], 'farm autumn spooky small', { col: '#ff8f2a', face: 0, lit: 0 }, function (b, o) {
    b.up('pumpkin', 0, 0, 0, 2.8, 2.1, 2.8, o.col, { glow: o.lit ? 0.3 : 0 });
    b.up('pk_taper', 0, 1.9, 0, 0.5, 0.7, 0.5, '#5a8a3a', { r: [0, 0, 0.2] });
    if (o.face) {
      [-0.55, 0.55].forEach(function (x) {
        b.add('tri', x, 1.32, 1.22, 0.6, 0.56, 0.24, o.lit ? '#ffe27a' : '#4a2410', { glow: o.lit ? 1 : 0, r: [-0.1, x * 0.5, 0] });
      });
      b.add('grin', 0, 0.8, 1.3, 1.6, 0.74, 0.24, o.lit ? '#ffe27a' : '#4a2410', { glow: o.lit ? 1 : 0 });
      b.mark('light', 0, 1, 1.4, { col: '#ffb02e' });
    }
  });
  prop('pumpkinPatch', [8.2, 2.8, 6], 'farm autumn country', { col: '#ff8f2a' }, function (b, o) {
    [[-1.9, 0.6, 1.05], [1.5, 1.2, 0.8], [0.4, -1.8, 0.9], [2.9, -1.4, 0.6]].forEach(function (q, i) {
      b.put('pumpkin', q[0], 0, q[1], { k: q[2], yaw: i * 1.3, col: shade(o.col, i * 0.06 - 0.08) });
    });
    [[-3.4, 0.6, -1.2], [-0.4, 0.4, 2.2], [1.6, 0.5, -0.4], [3.4, 0.4, 1.4]].forEach(function (q, i) {
      b.add('leaf', q[0], q[1], q[2], 1.5, 1.7, 0.12, i % 2 ? '#5cb84c' : '#4a9f45', { r: [-1.1, i * 1.4, 0] });
    });
    [[[-3.3, 0.2, -1.4], [-1.9, 0.3, 0.2]], [[-0.4, 0.2, 2.2], [1.3, 0.2, 1.6]], [[1.6, 0.2, -0.4], [0.6, 0.2, -1.6]],
        [[2.9, 0.2, -1], [3.4, 0.2, 1.3]], [[1.6, 0.2, -0.4], [-1.4, 0.2, 0.4]]].forEach(function (q) {
      b.rod(q[0], q[1], 0.2, '#4a8f3f');
    });
  });
  prop('well', [6.8, 9.2, 6], 'farm country water old story', { col: '#a5a9b2', roof: '#c8503f' }, function (b, o) {
    b.up('ring', 0, 0, 0, 5.6, 2.8, 5.6, o.col); b.up('ring', 0, 2.7, 0, 6, 0.44, 6, shade(o.col, 0.18));
    [0.9, 1.8].forEach(function (y) { b.up('cyl', 0, y, 0, 5.68, 0.1, 5.68, shade(o.col, -0.3)); }); b.up('cyl', 0, 0, 0, 4.2, 1.6, 4.2, '#3a8fd0');
    [-2.4, 2.4].forEach(function (x) { b.box(x, 3, 0, 0.5, 4, 0.5, C.WOOD); });
    pitched(b, 6.8, 5.6, 2, 3.4, C.WOOD, o.roof, { over: 0.5, rows: 2, t: 0.3 });
    b.add('cyl', 0, 5.6, 0, 0.38, 5, 0.38, C.PALEWOOD, { r: [0, 0, HALF] }); b.add('cyl', 0, 5.6, 0, 0.7, 1, 0.7, '#e0c48a', { r: [0, 0, HALF] });
    b.rod([0, 5.4, 0.2], [0, 4.62, 0.2], 0.1, '#e0c48a'); b.up('pk_cup', 0, 3.4, 0.2, 1.1, 0.9, 1.1, C.WOOD);
    b.add('arch', 0, 4.36, 0.2, 1.1, 0.6, 0.12, C.IRON); b.rod([2.7, 5.6, 0], [3.1, 5.6, 0], 0.24, C.IRON);
    b.rod([3.1, 5.6, 0], [3.1, 4.8, 0], 0.24, C.IRON);
  });
  prop('trough', [6, 1.8, 2.3], 'farm country frontier water', { col: '#b07a4a' }, function (b, o) {
    b.box(0, 0.46, 0, 5.4, 0.3, 1.7, o.col);
    [-1, 1].forEach(function (s) {
      b.box(0, 0.4, s * 0.95, 6, 1.4, 0.3, o.col); b.box(s * 2.75, 0.43, 0, 0.3, 1.3, 1.7, shade(o.col, -0.1));
      b.box(s * 2, 0, 0, 0.5, 0.5, 2.3, shade(o.col, -0.25));
    });
    b.box(0, 0.6, 0, 5.4, 0.8, 1.7, '#5cc0f2');
  });
  prop('henHouse', [6, 7.1, 7.2], 'farm country building small', { col: '#e8655a', roof: '#6b5566' }, function (b, o) {
    b.legs(4.4, 4.4, 1.6, 0.4, C.WOOD); b.push(0, 1.5, -0.4); b.box(0, 0, 0, 4.8, 3.4, 4.6, o.col, { dec: 'ea24_barnboards', dw: 1 });
    b.push(0, 0, 0, 0, HALF, 0); pitched(b, 3.4, 4.6, 1.8, 4.8, o.col, o.roof, { over: 0.5, rows: 1, t: 0.3 }); b.pop();
    b.up('pk_portal', 0, 0.2, 2.24, 1.5, 2, 0.3, '#3a2a28'); b.pop(); b.rod([0, 1.6, 1.9], [0, 0.1, 3.8], 1.3, C.PALEWOOD, { t: 'box', d: 0.16 });
    [0.3, 0.6].forEach(function (t) { b.box(0, 1.6 - t * 1.5 + 0.05, 1.9 + t * 1.9, 1.3, 0.14, 0.14, C.WOOD); });
    b.add('sph', 1.5, 0.5, 3, 1, 0.9, 1.2, '#ffffff'); b.add('sph', 1.5, 1.1, 3.4, 0.6, 0.6, 0.6, '#ffffff');
    b.add('cone', 1.5, 1.05, 3.78, 0.2, 0.3, 0.2, '#ffb02e', { r: [HALF, 0, 0] }); b.add('sph', 1.5, 1.46, 3.4, 0.14, 0.3, 0.4, '#e8433a');
  });
  prop('vegetables', [7.8, 1.8, 5.4], 'farm garden plant food', {}, function (b) {
    [-2, 0, 2].forEach(function (z, r) {
      b.up('pk_soft', 0, 0, z, 7.8, 0.5, 1.4, '#7a5638');
      for (var i = 0; i < 4; i++) {
        var x = -2.9 + i * 1.95;
        if (r === 0) {
          b.up('cone', x, 0.4, z, 0.7, 0.5, 0.7, '#ff8a2a');
          [-0.3, 0, 0.3].forEach(function (d) { b.rod([x, 0.8, z], [x + d, 1.7, z + d * 0.4], 0.14, '#5cb84c'); });
        } else if (r === 1) {
          b.add('sph', x, 0.95, z, 1.2, 1, 1.2, '#8fd05a'); b.up('petalcup', x, 0.36, z, 1.6, 0.8, 1.6, '#5cb84c');
        } else {
          b.up('sph', x, 0.3, z, 0.9, 0.9, 0.9, i % 2 ? '#e8433a' : '#d8486a');
          b.add('leaf', x, 1.4, z, 0.6, 0.9, 0.1, '#5cb84c', { r: [0, 0, 0.3] });
        }
      }
    });
  });
  prop('barrel', [2.2, 2.8, 2.2], 'frontier pirate industry small wood', { col: '#a0653a', water: 0 }, function (b, o) {
    b.up('cask', 0, 0, 0, 2.2, 2.8, 2.2, o.col, { dec: 'jl_staves', dw: 1 });
    [0.4, 2.1].forEach(function (y) { b.up('cyl', 0, y, 0, 2.12, 0.3, 2.12, C.IRON); });
    b.up('cyl', 0, 2.72, 0, 1.6, 0.12, 1.6, o.water ? '#5cc0f2' : shade(o.col, -0.25)); b.mark('top', 0, 2.8, 0);
  });
  prop('crate', [2.6, 2.6, 2.6], 'industry frontier small wood', { col: '#c08a54' }, function (b, o) {
    b.box(0, 0.06, 0, 2.4, 2.48, 2.4, o.col, { dec: 'planks', dw: 1 }); var t = shade(o.col, -0.22);
    [-1, 1].forEach(function (x) {
      [-1, 1].forEach(function (z) { b.box(x * 1.14, 0, z * 1.14, 0.34, 2.6, 0.34, t); }); b.box(0, 0, x * 1.14, 2.2, 0.34, 0.34, t);
      b.box(0, 2.26, x * 1.14, 2.2, 0.34, 0.34, t); b.box(x * 1.14, 0, 0, 0.34, 0.34, 2.2, t); b.box(x * 1.14, 2.26, 0, 0.34, 0.34, 2.2, t);
    });
    b.mark('top', 0, 2.6, 0);
  });
  prop('crates', [5.8, 5.2, 4.7], 'industry frontier wood', { col: '#c08a54' }, function (b, o) {
    b.put('crate', -1.4, 0, -0.6, { col: o.col }); b.put('crate', 1.56, 0, -0.2, { col: shade(o.col, 0.1), yaw: 0.2 });
    b.put('crate', 0, 2.6, -0.5, { col: shade(o.col, -0.08), yaw: -0.25 });
    b.box(-1, 0, 1.7, 1.7, 1.2, 1.4, C.PALEWOOD, { dec: 'planks', dw: 1, r: [0, 0.3, 0] });
  });
  prop('tumbleweed', [2.9, 2.9, 2.9], 'frontier desert small', { col: '#b98a4c' }, function (b, o) {
    b.push(0, 1.43, 0);
    for (var i = 0; i < 9; i++) b.add('pk_band', 0, 0, 0, 2.9 - (i % 3) * 0.3, 0.12, 2.9 - (i % 3) * 0.3, i % 2 ? o.col : shade(o.col, -0.2),
        { r: [i * 0.7, i * 1.1, i * 0.4] });
    b.pop();
  });
  prop('cartWheel', [4, 4, 0.6], 'frontier farm small wood', { col: '#a8703e' }, function (b, o) {
    b.add('pk_spoked', 0, 2, 0, 4, 0.44, 4, o.col, { r: [HALF, 0, 0] }); b.add('cyl', 0, 2, 0, 0.7, 0.64, 0.7, C.IRON, { r: [HALF, 0, 0] });
  });
  prop('wheelbarrow', [2.9, 3.7, 5.8], 'farm garden small', { col: '#42a04b', load: 1 }, function (b, o) {
    b.wheel(0, 0.8, 2.2, 1.6, 0.4, { hub: '#ffd23f' });
    [-0.9, 0.9].forEach(function (x) {
      b.rod([x * 0.4, 0.8, 2.3], [x * 1.1, 1.9, -2.8], 0.22, C.WOOD, { t: 'box' }); b.rod([x, 1.4, -0.7], [x, 0, -1], 0.2, C.IRON);
    });
    b.up('pk_trap', 0, 1.3, 0.3, 2.9, 1.3, 3.4, o.col, { r: [PI, 0, 0] });
    if (o.load) {
      b.up('pk_mound', 0, 2.5, 0.3, 2.6, 0.7, 3, '#7a5638'); b.add('leaf', 0.4, 3.2, 0.6, 0.6, 1, 0.1, '#5cb84c', { r: [0.2, 0, -0.4] });
      b.add('leaf', -0.2, 3.2, 0.5, 0.6, 1, 0.1, '#6cc455', { r: [0.2, 0, 0.4] });
    }
  });

  // ==================================================================== industry
  prop('factory', [26.6, 28.5, 17.8], 'industry building landmark big', { wall: any('#c9705a', '#a88a7a', '#7f94a8'), lit: 0, text: '' },
      function (b, o, r) {
    var i, lit = o.lit; b.box(0, 0, 0, 26, 11, 17, o.wall, BRICK); b.box(0, 0, 0, 26.4, 1, 17.4, shade(o.wall, -0.3));
    b.box(0, 11, 0, 26.6, 0.6, 17.6, '#e6ddcc');
    for (i = 0; i < 4; i++) {
      b.push(-9.75 + i * 6.5, 11.5, 0, 0, HALF, 0); b.up('wedge', 0, 0, 0, 16.6, 4, 6.4, '#6d7a8c');
      b.add('box', 0, 2.1, -3.2, 14.6, 3, 0.2, lit ? C.WIN : '#9fd0ea', { glow: lit ? 1 : 0.1 }); b.pop();
    }
    for (i = 0; i < 6; i++) { if (i === 2 || i === 3) continue; pane(b, -10.6 + i * 4.24, 4, 8.5, 2.8, 4.4, { lit: lit && r() < lit }); }
    [-6.6, 6.6].forEach(function (x) { backWall(b, -8.5, { rows: [4], w: 11.6, x: x, lit: lit }); });
    b.box(0, 0, 8.6, 6.4, 7.4, 0.5, '#e6ddcc'); b.box(0, 0.1, 8.7, 5.4, 6.7, 0.5, '#5d6b80');
    for (i = 0; i < 4; i++) b.box(0, 0.8 + i * 1.6, 8.96, 5.4, 0.16, 0.1, '#43506a');
    if (o.text) b.sign(o.text, 0, 8, 8.7, 9, 2, 0.4, '#fff3dc', '#5a2a14');
    [[8.6, -5, 28], [11.4, -1, 24]].forEach(function (q, n) {
      b.up('pk_taper', q[0], 0, q[1], 3.6, q[2], 3.6, n ? '#b56048' : '#c4674e'); b.up('cyl', q[0], q[2] - 1.6, q[1], 2.9, 0.8, 2.9, '#fff3dc');
      b.up('cyl', q[0], q[2] - 0.1, q[1], 2.9, 0.6, 2.9, '#4a3a34'); b.mark('smoke', q[0], q[2] + 1, q[1], { size: 1.6 });
    });
    b.mark('door', 0, 0, 10);
  });
  prop('silo', [7.6, 23.7, 7.6], 'farm industry', { col: '#d5dbe3', cap: '#e8433a' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 7.6, 1, 7.6, '#8a8f9a'); b.up('cyl', 0, 0.8, 0, 7, 19, 7, o.col, { m: 'metal' });
    for (var i = 0; i < 5; i++) b.up('cyl', 0, 2.6 + i * 3.8, 0, 7.2, 0.36, 7.2, shade(o.col, -0.2)); b.up('hemi', 0, 19.7, 0, 7.2, 3.4, 7.2, o.cap);
    b.up('cyl', 0, 23, 0, 1, 0.7, 1, shade(o.cap, -0.2)); [-0.6, 0.6].forEach(function (x) { b.box(x, 1, 3.6, 0.16, 19, 0.16, C.IRON); });
    for (i = 0; i < 10; i++) b.box(0, 2 + i * 1.8, 3.6, 1.2, 0.14, 0.14, C.IRON);
  });
  prop('tank', [14, 10.8, 14.6], 'industry', { col: '#eef1f5', col2: '#2f8fd0' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 13.4, 8, 13.4, o.col); b.up('cyl', 0, 5.06, 0, 13.6, 1.2, 13.6, o.col2);
    b.up('hemi', 0, 8, 0, 13.4, 2, 13.4, shade(o.col, -0.08)); b.up('cyl', 0, 0, 0, 14, 0.6, 14, '#8a8f9a');
    b.up('cyl', 0, 9.8, 0, 1.4, 1, 1.4, o.col2);
    for (var i = 0; i < 9; i++) { var a = -0.9 + i * 0.22; b.push(0, 0.7 + i * 0.86, 0, 0, a, 0); b.box(0, 0, 7.1, 1.6, 0.2, 0.9, C.IRON); b.pop(); }
  });
  prop('derrick', [9.6, 25.7, 9.6], 'industry frontier landmark', { col: '#7a5638' }, function (b, o) {
    var i;
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q) {
      b.rod([q[0] * 4.4, 0, q[1] * 4.4], [q[0] * 1, 25, q[1] * 1], 0.6, o.col, { t: 'box' });
    });
    for (i = 0; i < 5; i++) {
      var y = 1.6 + i * 5, w = (4.4 - y * 0.136) * 2;
      [-1, 1].forEach(function (s) {
        b.box(0, y, s * w / 2, w, 0.4, 0.3, o.col); b.box(s * w / 2, y, 0, 0.3, 0.4, w, o.col);
        if (i < 4) { var w2 = (4.4 - (y + 5) * 0.136); b.rod([-w / 2, y, s * w / 2], [w2, y + 5, s * w2], 0.24, o.col, { t: 'box' }); }
      });
    }
    b.box(0, 25, 0, 3, 0.6, 3, C.DARKWOOD); b.up('cyl', 0, 0, 0, 1.2, 25, 1.2, C.IRON); b.mark('water', 0, 26, 0);
  });
  prop('crane', [30.2, 37.6, 6], 'industry city landmark big lopsided', { col: '#ffb81f' }, function (b, o) {
    var i, c = o.col; b.box(0, 0, 0, 6, 1.4, 6, '#a5a9b2');
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q) { b.box(q[0], 1.4, q[1], 0.5, 28, 0.5, c); });
    for (i = 0; i < 9; i++) [-1, 1].forEach(function (s) {
      b.rod([i % 2 ? -1 : 1, 1.6 + i * 3.1, s], [i % 2 ? 1 : -1, 4.7 + i * 3.1, s], 0.26, c, { t: 'box' });
    });
    b.box(0, 29.4, 0, 3, 0.8, 3, C.IRON);
    b.mover('jib', 0, 30.2, 0, { swing: 0.5, rate: 0.03 }, function () {
      b.box(0, 0, 0, 2.6, 3, 2.6, c); b.box(0.4, 0.9, 1.34, 1.6, 1.4, 0.2, '#3f6286'); b.box(11, 2, 0, 22, 0.44, 1.6, c);
      b.box(11, 3.8, 0, 20, 0.36, 0.36, c); for (var j = 0; j < 7; j++) b.rod([1.6 + j * 3, 2.3, 0], [3.1 + j * 3, 3.9, 0], 0.24, c);
      b.box(-4.6, 2, 0, 7, 0.44, 1.6, c); b.box(-7, 0.4, 0, 2.4, 2, 2.4, '#8a8f9a'); b.box(0, 3, 0, 0.6, 4.4, 0.6, c);
      b.rod([0, 7.2, 0], [18, 4, 0], 0.16, C.IRON); b.rod([0, 7.2, 0], [-7, 2.4, 0], 0.16, C.IRON);
      b.mover('hook', 15, 2, 0, { swing: 0.07, rate: 0.16, axis: 'z' }, function () {
        b.rod([0, 0, 0], [0, -11, 0], 0.14, C.IRON); b.box(0, -12, 0, 0.9, 1.1, 0.9, c);
        b.add('arch', 0, -12.3, 0, 1.2, 0.8, 0.3, C.IRON, { r: [0, 0, PI] }); b.mark('hook', 0, -13, 0);
      });
    });
  });
  prop('containers', [22.2, 8.4, 8.8], 'industry harbour', { cols: ['#e8433a', '#2f7fd8', '#ffb81f', '#42a04b', '#f28a2a', '#8a5bd0'] },
      function (b, o, r) {
    [[-5.4, 0, -2.1], [5.6, 0, -2.2], [-5.2, 0, 2.3], [0.4, 4.2, -2.1], [-6, 4.2, 2.3]].forEach(function (q, i) {
      var c = o.cols[(i + Math.floor(r() * 3)) % o.cols.length] || '#e8433a'; b.box(q[0], q[1], q[2], 10.4, 4.1, 4.1, c);
      b.box(q[0], q[1], q[2], 10.6, 0.36, 4.3, shade(c, -0.2)); b.box(q[0], q[1] + 3.84, q[2], 10.6, 0.36, 4.3, shade(c, -0.2));
      for (var j = 0; j < 5; j++) b.box(q[0] - 4 + j * 2, q[1] + 0.4, q[2], 0.5, 3.4, 4.26, shade(c, 0.14));
    });
  });
  prop('pipes', [5.8, 5.6, 16], 'industry', { len: 16, col: '#4aa89a', col2: '#ffb02e' }, function (b, o) {
    [[-1.8, 2.4, 1.9, o.col], [0.8, 2.2, 1.5, o.col2], [0.2, 4.6, 1.5, '#d5dbe3']].forEach(function (q) {
      b.add('cyl', q[0], q[1], 0, q[2], o.len, q[2], q[3], { r: [HALF, 0, 0] });
      [-0.42, 0, 0.42].forEach(function (t) {
        b.add('cyl', q[0], q[1], t * o.len, q[2] * 1.3, 0.6, q[2] * 1.3, shade(q[3], -0.15), { r: [HALF, 0, 0] });
      });
    });
    [-0.28, 0.28].forEach(function (t) {
      b.box(0, 0, t * o.len, 5.4, 0.4, 1, C.IRON); b.box(-2.9, 0, t * o.len, 0.4, 5, 0.6, C.IRON); b.box(2, 0, t * o.len, 0.4, 5, 0.6, C.IRON);
      b.box(-0.4, 3.5, t * o.len, 5.4, 0.4, 0.6, C.IRON); b.box(-0.5, 1.08, t * o.len, 5.2, 0.4, 0.6, C.IRON);
    });
    b.add('torus', 0.8, 3.4, 2, 1.8, 1, 1.8, '#e8433a'); b.box(0.8, 3.32, 2, 1.5, 0.14, 0.2, '#e8433a');
    b.up('cyl', 0.8, 2.6, 2, 0.24, 1, 0.24, C.IRON);
  });
  prop('gears', [9.1, 7.9, 2.3], 'industry clock', { cols: ['#d9a441', '#b9723f', '#a5b0be'] }, function (b, o) {
    [[-1.9, 4.6, 5.6, 0.5, 0], [2.4, 2.9, 3.9, -0.72, 1], [2.2, 6.6, 2.6, -1.08, 2]].forEach(function (q, i) {
      var c = o.cols[i % o.cols.length] || '#d9a441';
      b.mover('gear', q[0], q[1], (i % 2) * 0.1, { spin: q[3], axis: 'z' }, function () {
        b.add('cog', 0, 0, 0, q[2], q[2], 0.9, c, { m: 'metal', r: [0, 0, i * 0.2] });
        b.add('cyl', 0, 0, 0, q[2] * 0.36, 1.2, q[2] * 0.36, shade(c, -0.25), { r: [HALF, 0, 0] });
        [0, 1, 2, 3].forEach(function (k) {
          b.add('cyl', sin(k * HALF) * q[2] * 0.29, cos(k * HALF) * q[2] * 0.29, 0, q[2] * 0.14, 1, q[2] * 0.14, shade(c, -0.4), { r: [HALF, 0, 0] });
        });
      });
    });
    b.box(0, 0, -0.9, 8.6, 0.8, 1.4, C.IRON); b.rod([-1.9, 0.4, -0.8], [-1.9, 4.6, -0.8], 0.6, C.IRON, { t: 'box' });
    b.rod([2.4, 0.4, -0.8], [2.2, 6.7, -0.8], 0.6, C.IRON, { t: 'box' });
    [[-1.9, 4.6], [2.4, 2.9], [2.2, 6.6]].forEach(function (q) { b.add('cyl', q[0], q[1], -0.4, 0.5, 1.2, 0.5, C.IRON, { r: [HALF, 0, 0] }); });
  });
  prop('conveyor', [4.5, 3.2, 14.5], 'industry shop', { len: 14, col: '#ffb81f' }, function (b, o) {
    var n = max(2, Math.round(o.len / 1.2)), i; [-2, 2].forEach(function (x) { b.box(x, 2.3, 0, 0.5, 0.9, o.len, o.col); });
    b.box(0, 2.5, 0, 3.6, 0.4, o.len - 0.6, C.INK);
    for (i = 0; i < n; i++) b.box(0, 2.72, -o.len / 2 + (i + 0.5) * o.len / n, 3.5, 0.22, o.len / n * 0.7, i % 2 ? '#5d6673' : '#4f5866'); m2(b, o);
    [-1, 1].forEach(function (s) { b.add('cyl', 0, 2.6, s * (o.len / 2 - 0.2), 0.9, 4, 0.9, C.STEEL, { r: [0, 0, HALF] }); });
    b.mark('top', 0, 2.96, 0);
    function m2(q, p) {
      var m = max(1, Math.round(p.len / 5));
      for (var j = 0; j <= m; j++) {
        var z = -p.len / 2 + 1 + j * (p.len - 2) / m; q.box(-1.9, 0, z, 0.5, 2.4, 0.5, C.IRON); q.box(1.9, 0, z, 0.5, 2.4, 0.5, C.IRON);
      }
    }
  });
  prop('robotArm', [5, 9.2, 8.8], 'industry future lopsided', { col: '#ff8a2a' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 5, 0.8, 5, C.IRON);
    b.mover('arm', 0, 0.8, 0, { swing: 0.7, rate: 0.12 }, function () {
      b.up('cyl', 0, 0, 0, 3.4, 1.4, 3.4, o.col); b.add('cyl', 0, 2, 0, 1.9, 2.6, 1.9, C.IRON, { r: [0, 0, HALF] });
      b.rod([0, 2, 0], [0, 7.4, 1.6], 1.3, o.col, { t: 'rbox' }); b.add('cyl', 0, 7.5, 1.6, 1.7, 2.2, 1.7, C.IRON, { r: [0, 0, HALF] });
      b.rod([0, 7.5, 1.6], [0, 6.2, 5.6], 1, o.col, { t: 'rbox' }); b.add('cyl', 0, 6.1, 5.7, 1.2, 1.6, 1.2, C.IRON, { r: [0, 0, HALF] });
      b.rod([0, 6, 5.7], [0, 4.6, 5.9], 0.6, C.STEEL);
      [-0.5, 0.5].forEach(function (x) {
        b.rod([x * 0.6, 4.7, 5.9], [x * 1.3, 3.8, 5.9], 0.3, C.STEEL, { t: 'box' });
        b.rod([x * 1.3, 3.9, 5.9], [x * 0.7, 3, 5.9], 0.3, C.STEEL, { t: 'box' });
      });
      b.mark('hook', 0, 2.8, 5.9);
    });
  });
  prop('scaffold', [8.6, 13.1, 4.2], 'industry city', { col: '#a5b0be', planks: C.PALEWOOD }, function (b, o) {
    [-4, 4].forEach(function (x) { [-1.8, 1.8].forEach(function (z) { b.up('cyl', x, 0, z, 0.3, 13, 0.3, o.col); }); });
    [4, 8.2, 12].forEach(function (y, i) {
      [-1.8, 1.8].forEach(function (z) { b.rod([-4.3, y, z], [4.3, y, z], 0.24, o.col); });
      [-4, 4].forEach(function (x) { b.rod([x, y, -2.1], [x, y, 2.1], 0.24, o.col); });
      if (i < 2) {
        [-1.2, 0, 1.2].forEach(function (z) { b.box(0, y + 0.14, z, 8.4, 0.24, 1.1, z ? o.planks : shade(o.planks, -0.1)); });
        b.rod([-4, y - 4, 1.8], [4, y, 1.8], 0.2, o.col);
      }
    });
    b.up('pk_cup', 2.4, 8.57, 0, 1.2, 1.2, 1.2, '#e8433a'); b.mark('top', 0, 4.4, 0); b.mark('top', 0, 8.6, 0);
  });


  // ========================================================= castles, temples, ruins
  function battlements(b, x, y, z, len, n, col, along) {
    for (var i = 0; i < n; i++) {
      var p = -len / 2 + (i + 0.5) * len / n;
      b.box(along ? x : x + p, y, along ? z + p : z, along ? 1.1 : len / n * 0.56, 1.3, along ? len / n * 0.56 : 1.1, col);
    }
  }
  prop('castleTower', [10.5, 26.7, 10.4], 'castle building landmark stone',
      { col: any('#b4b3b8', '#c9b89a', '#a3adc0'), roof: any('#4f7fc0', '#c8433a', '#7f5bb0'), lit: 0, pointed: 1 }, function (b, o) {
    var c = o.col, i, a; b.up('cyl', 0, 0, 0, 9.6, 1.4, 9.6, shade(c, -0.2)); b.up('cyl', 0, 1.2, 0, 8.4, 13, 8.4, c, BRICK);
    b.up('pk_taper', 0, 13.4, 0, 10.4, 1.8, 10.4, shade(c, -0.1), { r: [PI, 0, 0] }); b.up('cyl', 0, 15.1, 0, 10.4, 0.9, 10.4, c);
    for (i = 0; i < 9; i++) { a = i * TAU / 9; b.push(sin(a) * 4.7, 15.9, cos(a) * 4.7, 0, a, 0); b.box(0, 0, 0, 1.8, 1.4, 0.9, c); b.pop(); }
    if (o.pointed) {
      b.up('cyl', 0, 15.9, 0, 6, 2.4, 6, shade(c, 0.08)); b.up('cone', 0, 18, 0, 8, 7, 8, o.roof); b.up('cyl', 0, 24.6, 0, 0.2, 2, 0.2, C.IRON);
      b.add('flag', 1, 26, 0, 2, 1.3, 0.24, '#ffd23f');
    }
    [[0, 5, 0], [0.9, 9, 1], [-1.2, 8, 2]].forEach(function (q) {
      b.push(0, q[1], 0, 0, q[0], 0); b.up('pk_portal', 0, 0, 4.1, 1.4, 2.6, 0.3, o.lit ? C.WIN : '#3a4152', { glow: o.lit ? 1 : 0 });
      b.box(0, -0.3, 4.2, 1.9, 0.3, 0.5, shade(c, 0.2)); b.pop();
    });
    b.mark('top', 0, 16, 0);
  });
  prop('castleWall', [14, 12.8, 4.4], 'castle wall stone', { len: 14, h: 11, col: any('#b4b3b8', '#c9b89a', '#a3adc0') }, function (b, o) {
    var c = o.col, n = max(2, Math.round(o.len / 2.8)); b.box(0, 0, 0, o.len, 1.2, 4.4, shade(c, -0.2));
    b.box(0, 1.1, 0, o.len - 0.1, o.h - 1.1, 3.4, c, BRICK); b.box(0, o.h, 0, o.len, 0.6, 4.2, shade(c, -0.1));
    battlements(b, 0, o.h + 0.5, 1.5, o.len, n, c); b.box(0, o.h + 0.5, -1.7, o.len - 0.1, 0.7, 0.6, c);
    for (var i = 0; i < n; i += 2) b.up('pk_portal', -o.len / 2 + (i + 0.5) * o.len / n, o.h * 0.5, 1.72, 0.7, 2.2, 0.2, '#3a4152');
    b.mark('top', 0, o.h + 0.6, 0);
  });
  prop('castleGate', [22.8, 20.3, 7.2], 'castle gate building landmark stone',
      { col: any('#b4b3b8', '#c9b89a', '#a3adc0'), roof: any('#4f7fc0', '#c8433a', '#7f5bb0'), open: 1, lit: 0 }, function (b, o) {
    var c = o.col, i; b.up('pk_arch', 0, 0, 0, 12, 12, 5, c); b.box(0, 12, 0, 12.4, 0.7, 5.6, shade(c, -0.12));
    battlements(b, 0, 12.6, 2.2, 12, 5, c);
    [-1, 1].forEach(function (s) {
      b.up('cyl', s * 7.8, 0, 0, 6, 14.6, 6, shade(c, 0.05), BRICK); b.up('cyl', s * 7.8, 0, 0, 6.6, 1.2, 6.6, shade(c, -0.2));
      b.up('cyl', s * 7.8, 14.4, 0, 6.8, 1, 6.8, shade(c, -0.1)); b.up('cone', s * 7.8, 15.3, 0, 7.2, 5, 7.2, o.roof);
      b.up('pk_portal', s * 7.8, 8, 2.86, 1.3, 2.4, 0.4, o.lit ? C.WIN : '#3a4152', { glow: o.lit ? 1 : 0 });
      b.add('ribbon', s * 7.8, 5, 3.1, 1.8, 4, 0.16, o.roof);
    });
    if (o.open) {
      for (i = 0; i < 5; i++) b.box(-2.8 + i * 1.4, 7, 0, 0.4, 2.8, 0.4, C.IRON); b.box(0, 7.6, 0, 7, 0.36, 0.5, C.IRON);
    } else {
      b.up('pk_portal', 0, 0, -0.4, 7.5, 9.6, 0.6, C.WOOD); [2, 6].forEach(function (y) { b.box(0, y, 0, 7.3, 0.7, 0.6, C.IRON); });
      b.add('torus', 0, 4.4, 0, 1.4, 1.2, 1.4, C.GOLD, { r: [HALF, 0, 0] });
    }
    b.add('shield', 0, 10.9, 2.6, 2.4, 2.6, 0.5, o.roof); b.add('star', 0, 11, 2.86, 1.2, 1.15, 0.24, C.GOLD); b.mark('door', 0, 0, 3);
  });
  /* crooked all over, and somebody is in */
  prop('hauntedHouse', [12.7, 24.4, 11.7], 'spooky building home landmark night', { col: '#6a5f86', roof: '#3a3450', lit: 1 }, function (b, o) {
    var c = o.col, g = o.lit ? 1 : 0, w = '#b8f05a'; b.box(0, 0, 0, 12, 1, 10, '#4a4656'); b.push(0, 1, 0, 0, 0, 0.03);
    b.box(0, 0, 0, 10.6, 7.6, 8.6, c, { dec: 'ea24_barnboards', dw: 1 }); pitched(b, 7.6, 10.6, 5.4, 8.6, c, o.roof, { over: 0.9, rows: 3 }); b.pop();
    b.push(-3.2, 7, 1.6, 0, 0, -0.07); b.box(0, 0, 0, 4.6, 9, 4.6, shade(c, 0.1), { dec: 'ea24_barnboards', dw: 1 });
    b.box(0, 9, 0, 5.4, 0.5, 5.4, o.roof); b.push(0, 0, 0, 0, 0, 0.05); b.up('pk_pyr', 0, 9.4, 0, 5.8, 8, 5.8, o.roof); b.pop();
    b.up('pk_portal', 0, 4.6, 2.24, 1.8, 3, 0.3, '#2a2438'); b.up('pk_portal', 0, 4.8, 2.32, 1.3, 2.5, 0.3, o.lit ? w : '#3a4152', { glow: g });
    b.box(0, 5.8, 2.4, 1.3, 0.16, 0.3, '#2a2438'); b.pop();
    b.push(3.4, 9.4, 3.2, 0, 0, 0.08); b.box(0, 0, -0.6, 2.6, 2.8, 2.4, shade(c, 0.1)); b.push(0, 2.7, -0.4, 0, HALF, 0);
    b.up('pk_gable', 0, 0, 0, 3.2, 1.9, 3.4, o.roof); b.pop(); b.box(0, 0.6, 0.62, 1.5, 1.6, 0.2, o.lit ? w : '#3a4152', { glow: g });
    b.box(0, 0.55, 0.68, 0.16, 1.7, 0.2, '#2a2438'); b.pop();
    b.up('pk_portal', 0.4, 0.8, 4.3, 3.2, 5.6, 0.4, '#2a2438'); b.up('pk_portal', 0.4, 0.8, 4.42, 2.6, 5.2, 0.4, '#4a3440');
    b.add('torus', 0.4, 3.2, 4.72, 0.7, 0.5, 0.7, C.GOLD, { r: [HALF, 0, 0] });
    [-3, 3.8].forEach(function (x, i) {
      b.push(x, 3.2, 4.34, 0, 0, i ? 0.1 : -0.1); b.box(0, 0, 0, 2, 2.6, 0.2, '#2a2438');
      b.box(0, 0.2, 0.06, 1.6, 2.2, 0.2, i || !o.lit ? '#3a4152' : w, { glow: i ? 0 : g }); b.box(0, 1.2, 0.12, 1.7, 0.16, 0.2, '#2a2438'); b.pop();
    });
    [-3.2, 2.4].forEach(function (x, i) {
      b.push(-x, 2.6 + i, -4.3, 0, PI, i ? -0.12 : 0.1); b.up('pk_portal', 0, 0, 0, 2, 3, 0.3, '#2a2438');
      b.up('pk_portal', 0, 0.2, 0.08, 1.5, 2.5, 0.3, i && o.lit ? w : '#3a4152', { glow: i ? g : 0 }); b.box(0, 1.3, 0.16, 1.5, 0.16, 0.3, '#2a2438');
      b.pop();
    });
    b.box(0.4, 0, 5.4, 4.4, 0.9, 1.8, '#4a4656'); b.push(4, 9, -2.4, 0, 0, -0.12); b.box(0, 0, 0, 1.5, 5, 1.5, '#5a4656');
    b.box(0, 5, 0, 1.9, 0.4, 1.9, '#3a3440'); b.mark('smoke', 0, 5.8, 0); b.pop(); b.add('bat', 4.6, 16.2, 3, 2.4, 1.2, 0.2, '#2a2438');
    b.rod([4.6, 16.2, 3], [4.4, 14.4, -0.4], 0.05, '#2a2438'); b.mark('light', -3.2, 13, 4, { col: w });
  });
  prop('grave', [2.7, 3.8, 2], 'spooky stone small', { col: any('#a5a9b6', '#8f96a5'), kind: any('round', 'cross', 'slab') }, function (b, o, r) {
    b.box(0, 0, 0, 2.6, 0.5, 1.4, shade(o.col, -0.15)); b.push(0, 0.4, 0, (r() - 0.5) * 0.1, 0, (r() - 0.5) * 0.14);
    if (o.kind === 'cross') {
      b.box(0, 0, 0, 0.7, 3.4, 0.6, o.col); b.box(0, 1.9, 0, 2.1, 0.7, 0.6, o.col);
    } else if (o.kind === 'slab') {
      b.box(0, 0, 0, 1.9, 2.5, 0.6, o.col); b.box(0, 2.4, 0, 2.3, 0.4, 0.8, shade(o.col, 0.12));
    } else b.up('pk_portal', 0, 0, 0, 2, 3, 0.6, o.col);
    if (o.kind !== 'cross') { b.box(0, 1.5, 0.3, 1.1, 0.2, 0.1, shade(o.col, -0.3)); b.box(0, 1.1, 0.3, 0.8, 0.2, 0.1, shade(o.col, -0.3)); } b.pop();
    b.up('hemi', 0.9, 0, 0.9, 0.9, 0.5, 0.7, '#5a9a5a');
  });
  prop('column', [3.6, 13, 3.6], 'temple ruin stone museum', { h: 13, col: '#efe6d2' }, function (b, o) {
    b.box(0, 0, 0, 3.5, 0.7, 3.5, o.col); b.up('cyl', 0, 0.7, 0, 3, 0.6, 3, shade(o.col, -0.08));
    b.up('pk_flute', 0, 1.2, 0, 2.5, o.h - 3, 2.5, o.col); b.up('pk_taper', 0, o.h - 1.9, 0, 3.2, 1.1, 3.2, shade(o.col, -0.05), { r: [PI, 0, 0] });
    b.box(0, o.h - 0.8, 0, 3.6, 0.8, 3.6, o.col);
  });
  prop('columnRuin', [4.4, 7.4, 3.8], 'temple ruin stone dig', { col: '#e6dcc6', h: 7 }, function (b, o, r) {
    b.box(0, 0, 0, 3.5, 0.7, 3.5, o.col); b.up('cyl', 0, 0.7, 0, 3, 0.5, 3, shade(o.col, -0.08));
    b.up('pk_flute', 0, 1.1, 0, 2.5, o.h - 1.6, 2.5, o.col);
    b.up('pk_rock', 0.1, o.h - 0.8, 0, 2.3, 1.2, 2.2, shade(o.col, 0.06), { r: [0.2, r() * 6, 0] });
    b.up('pk_rock', 2, 0, 1.4, 1.3, 0.9, 1.2, shade(o.col, -0.1)); b.add('leaf', -1.2, 2.4, 1, 0.8, 1.4, 0.12, '#5cb84c', { r: [0.2, -0.6, 0.4] });
    b.add('leaf', -1, 3.4, 1, 0.7, 1.3, 0.12, '#6cc455', { r: [0.2, -0.5, -0.5] }); b.rod([-1.3, 0.6, 1], [-0.9, 3.8, 0.96], 0.16, '#4a8f3f');
  });
  prop('brokenColumn', [10.1, 2.5, 5.1], 'temple ruin stone dig', { col: '#e6dcc6' }, function (b, o) {
    [[-3, 0, 0.1], [0.3, 0.5, 0.05], [3.1, -0.6, 0.5]].forEach(function (q, i) {
      b.push(q[0], 1.25, q[1], 0, q[2], HALF); b.add('pk_flute', 0, 0, 0, 2.5, 2.7, 2.5, i % 2 ? shade(o.col, 0.06) : o.col);
      b.add('cyl', 0, 0, 0, 0.7, 2.78, 0.7, shade(o.col, -0.3)); b.pop();
    });
    b.box(-0.6, 0, -2, 2.4, 0.6, 1.4, shade(o.col, -0.1), { r: [0, 0.4, 0] }); b.up('pk_rock', 4.4, 0, 1.4, 1.2, 0.8, 1.1, shade(o.col, -0.12));
    b.up('hemi', -4.6, 0, 1, 1, 0.6, 1, '#5cb84c');
  });
  prop('columns', [17.6, 13, 3.6], 'temple stone museum', { n: 3, gap: 7, h: 13, col: '#efe6d2' }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 3, 1, 9);
    for (var i = 0; i < n; i++) b.put('column', (i - (n - 1) / 2) * o.gap, 0, 0, { h: o.h, col: o.col });
  });
  prop('temple', [26, 19.7, 20], 'temple building landmark stone museum', { col: '#f0e7d3', roof: '#c9705a', lit: 0 }, function (b, o) {
    var c = o.col, i; [0, 1, 2].forEach(function (k) { b.box(0, k * 0.8, 0, 26 - k * 1.4, 0.82, 20 - k * 1.4, shade(c, -0.12 + k * 0.05)); });
    b.box(0, 2.4, -1.6, 17, 10, 12, shade(c, -0.06));
    for (i = 0; i < 5; i++) {
      var x = -9.2 + i * 4.6; b.up('pk_flute', x, 2.4, 6.6, 2, 9, 2, c); b.box(x, 11.2, 6.6, 2.6, 0.8, 2.6, c);
      if (i === 0 || i === 4) [1.4, -3.8, -7.6].forEach(function (z) {
        b.up('pk_flute', x, 2.4, z, 2, 9, 2, c); b.box(x, 11.2, z, 2.6, 0.8, 2.6, c);
      });
    }
    b.box(0, 12, 0, 22.4, 1.6, 17, shade(c, 0.1)); b.box(0, 13.5, 0, 23.4, 0.5, 18, c); b.push(0, 14, 0, 0, HALF, 0);
    pitched(b, 0, 17, 5, 22.4, c, o.roof, { over: 0.7, rows: 2 }); b.pop(); b.add('disc', 0, 16, 8.6, 2.8, 2.8, 0.4, C.GOLD, { m: 'metal' });
    b.up('pk_portal', 0, 2.4, 4.4, 4, 7.6, 0.4, o.lit ? C.WIN : '#4a3a40', { glow: o.lit ? 0.9 : 0 }); b.mark('door', 0, 2.4, 6);
  });
  prop('triumphArch', [20, 17.9, 8.2], 'temple ruin landmark stone gate city', { col: '#ecdfc4' }, function (b, o) {
    var c = o.col; b.up('pk_arch', 0, 0, 0, 19, 13.4, 6.4, c); b.box(0, 13.4, 0, 20, 0.8, 7.4, shade(c, -0.12)); b.box(0, 14.2, 0, 18.4, 3, 6.2, c);
    b.box(0, 17.2, 0, 19.4, 0.7, 7, shade(c, -0.08));
    [-1, 1].forEach(function (s) {
      b.up('pk_flute', s * 8.3, 1, 3.6, 1.4, 11.4, 1.4, shade(c, 0.12)); b.up('pk_flute', s * 5.5, 1, 3.6, 1.4, 11.4, 1.4, shade(c, 0.12));
      b.box(s * 6.9, 0, 3.5, 5, 1, 1.9, shade(c, -0.15)); b.add('disc', s * 6.9, 9.6, 3.24, 2, 2, 0.3, shade(c, -0.2));
    });
    b.add('star', 0, 15.7, 3.16, 2, 1.9, 0.3, C.GOLD, { m: 'metal' }); b.box(0, 9.9, 3.3, 1.6, 2.4, 0.5, shade(c, 0.15));
  });
  prop('aqueduct', [26.4, 18.6, 5.8], 'ruin water landmark stone backdrop', { col: '#d9c7a4', n: 2 }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 2, 1, 6), w = 13, i;
    for (i = 0; i < n; i++) {
      var x = (i - (n - 1) / 2) * w; b.up('pk_arch', x, 0, 0, w, 11, 5, i % 2 ? shade(o.col, -0.05) : o.col);
      b.up('pk_arch', x - w / 4, 11.5, 0, w / 2, 5.4, 3.8, o.col); b.up('pk_arch', x + w / 4, 11.5, 0, w / 2, 5.4, 3.8, shade(o.col, -0.05));
    }
    b.box(0, 10.9, 0, n * w + 0.4, 0.7, 5.8, shade(o.col, 0.12)); b.box(0, 16.8, 0, n * w + 0.2, 0.5, 4.4, shade(o.col, 0.12));
    [-1.86, 1.86].forEach(function (z) { b.box(0, 17.2, z, n * w + 0.12, 1.4, 0.6, o.col); }); b.box(0, 17.2, 0, n * w, 0.9, 3.3, '#5cc0f2');
  });
  prop('pagoda', [15.3, 28.2, 15.2], 'temple building landmark garden', { col: any('#d8432f', '#2f7f8a'), roof: '#3f4658', lit: 0 }, function (b, o) {
    var y = 0, i; b.box(0, 0, 0, 13, 1, 13, '#b9b4aa'); y = 1;
    for (i = 0; i < 4; i++) {
      var w = 9.4 - i * 1.7, h = 4.6 - i * 0.3; b.box(0, y, 0, w, h, w, i ? '#fbefd8' : '#fbefd8');
      [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q) { b.box(q[0] * w / 2, y, q[1] * w / 2, 0.6, h, 0.6, o.col); });
      b.up(i ? 'box' : 'pk_portal', 0, y + (i ? h * 0.3 : 0), w / 2, i ? w * 0.4 : 2.8, i ? h * 0.44 : 4, 0.3, o.lit || !i
          ? (o.lit ? C.WIN : '#6a3a34') : '#6a3a34', { glow: o.lit ? 1 : 0 });
      b.box(0, y + h, 0, w + 4.6, 0.4, w + 4.6, o.col); b.up('pk_trap', 0, y + h + 0.36, 0, w + 5.2, 1.7, w + 5.2, o.roof);
      [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q) {
        b.add('cone', q[0] * (w / 2 + 2.6), y + h + 1, q[1] * (w / 2 + 2.6), 0.7, 1.5, 0.7, C.GOLD, { r: [q[1] * 0.5, 0, -q[0] * 0.5] });
      });
      y += h + 1.7;
    }
    b.up('cyl', 0, y - 0.2, 0, 0.5, 4, 0.5, C.GOLD, { m: 'metal' });
    [1, 1.9, 2.7].forEach(function (q, k) { b.up('cyl', 0, y + q, 0, 1.6 - k * 0.4, 0.3, 1.6 - k * 0.4, C.GOLD, { m: 'metal' }); });
  });
  prop('stepPyramid', [36, 23.6, 37.8], 'temple ruin landmark stone jungle big', { col: '#cbb68c' }, function (b, o) {
    var c = o.col, i; for (i = 0; i < 6; i++) b.box(0, i * 3, 0, 36 - i * 5.2, 3.02, 36 - i * 5.2, i % 2 ? shade(c, -0.1) : c, { st: 1 });
    b.box(0, 18, 0, 7, 4.6, 7, shade(c, 0.1)); b.box(0, 22.6, 0, 8, 1, 8, shade(c, -0.1)); b.up('pk_portal', 0, 18, 3.4, 2.6, 3.8, 0.4, '#3a3026');
    for (i = 0; i < 6; i++) b.box(0, i * 3, 18 - i * 2.6 + 0.5, 6, 1.5, 1.4, shade(c, 0.14));
    [-3.4, 3.4].forEach(function (x) { b.rod([x, 0.6, 19.4], [x, 18.4, 3.8], 1, shade(c, -0.18), { t: 'box' }); }); b.mark('top', 0, 18, 5);
  });
  prop('pyramid', [40, 25.3, 41.5], 'temple ruin landmark stone desert big backdrop', { col: '#e8cc8a' }, function (b, o) {
    b.up('pk_pyr', 0, 0, 0, 40, 25, 40, o.col);
    for (var i = 0; i < 6; i++) { var y = 2.6 + i * 3.3, w = 40 * (1 - y / 25); b.box(0, y, 0, w + 0.5, 0.36, w + 0.5, shade(o.col, -0.14)); }
    b.up('pk_pyr', 0, 21.4, 0, 6.2, 3.9, 6.2, C.GOLD, { m: 'metal' }); b.box(0, 0, 18.4, 6, 5.4, 5, shade(o.col, -0.08));
    b.box(0, 0, 20.8, 3, 4.2, 0.4, '#3a3026'); b.box(0, 5.2, 18.6, 7, 0.8, 5.8, shade(o.col, 0.12));
  });
  prop('obelisk', [5, 21.8, 5], 'temple ruin landmark stone desert city', { col: '#e0c79a' }, function (b, o) {
    b.box(0, 0, 0, 5, 1, 5, shade(o.col, -0.15)); b.box(0, 1, 0, 3.8, 1.6, 3.8, o.col);
    b.up('pk_trap', 0, 2.6, 0, 3, 16.8, 3, o.col, { dec: 'pb_glyphs', dw: 1 }); b.up('pk_pyr', 0, 19.36, 0, 2.4, 2.4, 2.4, C.GOLD, { m: 'metal' });
  });
  prop('sphinx', [9, 11.9, 20], 'temple ruin landmark stone desert', { col: '#e3c587', col2: '#3f7fc0' }, function (b, o) {
    var c = o.col; b.box(0, 0, 0, 9, 1, 20, shade(c, -0.15)); b.box(0, 1, -2.4, 5.4, 5, 12, c, { t: 'rbox' });
    b.box(0, 1, 3.2, 4.8, 6.6, 3.6, c, { t: 'rbox' });
    [-1.9, 1.9].forEach(function (x) {
      b.box(x, 1, 6.2, 1.7, 1.7, 7, c, { t: 'rbox' }); b.box(x * 1.4, 1, -6.5, 1.9, 3, 4, shade(c, -0.05), { t: 'rbox' });
    });
    b.box(0, 7.4, 3.6, 3.4, 3.6, 3.2, shade(c, 0.12), { t: 'pk_plump' });
    [-1, 1].forEach(function (s) {
      b.add('box', s * 2.1, 8.4, 3, 1.3, 4.8, 2, o.col2, { r: [0, 0, -s * 0.16] });
      [0, 1, 2].forEach(function (i) { b.box(s * 2.16, 6.8 + i * 1.3, 3.0, 1.44, 0.4, 2.1, C.GOLD); });
    });
    b.box(0, 10.6, 3, 4, 1.3, 2.8, o.col2, { t: 'rbox' }); b.box(0, 7, 1.86, 3.9, 4.6, 0.7, o.col2, { t: 'rbox' }); b.face(0, 9.3, 5.16, 2.2, {});
    b.box(0, 6.5, 5, 0.6, 1.4, 0.5, C.GOLD);
  });
  /* one of the big quiet heads */
  prop('stoneHead', [6.2, 12.8, 5.7], 'ruin landmark stone island', { col: '#9a9890' }, function (b, o) {
    var c = o.col; b.box(0, 0, 0, 5.4, 4, 4.4, shade(c, -0.1), { t: 'rbox' }); b.box(0, 3.4, 0.2, 5, 9, 4.8, c, { t: 'rbox' });
    b.box(0, 9.3, 1.9, 5.2, 1.2, 1.8, shade(c, 0.08), { t: 'rbox' }); b.box(0, 5.8, 2.6, 1.3, 4, 1.8, shade(c, 0.05), { t: 'rbox' });
    [-1.4, 1.4].forEach(function (x) {
      b.box(x, 7.9, 2.4, 1.3, 1.1, 0.5, shade(c, -0.4)); b.box(x * 1.86, 5.4, 0.2, 0.6, 4.6, 1.8, shade(c, -0.08), { t: 'rbox' });
    });
    b.box(0, 4.6, 2.5, 2.6, 0.7, 0.6, shade(c, -0.25), { t: 'rbox' }); b.box(0, 3.6, 2.4, 3.2, 0.8, 1, shade(c, 0.05), { t: 'rbox' });
    b.up('hemi', 1.6, 12.3, -0.4, 1.4, 0.5, 1.4, '#6cb84a'); b.up('hemi', -2.4, 0, 2.4, 1.8, 0.8, 1.6, '#6cb84a');
  });
  prop('standingStones', [16.2, 8.7, 15], 'ruin landmark stone country', { col: '#9b9fa8' }, function (b, o, r) {
    var i, a, n = 7;
    for (i = 0; i < n; i++) {
      a = i / n * TAU + PI; b.push(sin(a) * 7, 0, cos(a) * 6.4, 0, a, (r() - 0.5) * 0.08);
      b.box(0, 0, 0, 2.6 - (i % 2) * 0.4, 7 + (i % 3) * 0.5, 1.5, shade(o.col, r.range(-0.1, 0.08)), { t: 'rbox' });
      b.up('hemi', 0.7, 0, 0.8, 1.2, 0.6, 1, '#6cb84a'); b.pop();
    }
    [[3, 0], [4, 0]].forEach(function (q) {
      a = (q[0] + 0.5) / n * TAU + PI; b.push(sin(a) * 6.4, 7.2, cos(a) * 5.8, 0, a, 0);
      b.box(0, 0, 0, 7.4, 1.4, 1.8, shade(o.col, 0.06), { t: 'rbox' }); b.pop();
    });
    b.box(0, 0, 0, 4.4, 1.5, 2.4, shade(o.col, 0.1), { t: 'rbox' });
  });
  prop('gardenGate', [10.8, 10.7, 2.6], 'garden gate landmark wall', { col: '#fbf4e6', cap: '#5f7f8a' }, function (b, o) {
    b.box(-4.1, 0, 0, 1.8, 9.4, 1.2, o.col); b.box(4.1, 0, 0, 1.8, 9.4, 1.2, o.col); b.box(0, 8, 0, 8, 1.4, 1.2, o.col);
    [[-1, 1], [1, 1], [-1, -1], [1, -1]].forEach(function (q) {
      b.add('wedge', q[0] * 2.5, 4.7 + q[1] * 2.4, 0, 1.2, 1.9, 1.6, o.col, { r: [q[1] > 0 ? PI : 0, q[0] * (q[1] > 0 ? HALF : -HALF), 0] });
    });
    b.box(0, 0, 0, 6.8, 1.4, 1.2, o.col); b.add('pk_band', 0, 4.7, 0, 7.2, 1.6, 7.2, shade(o.cap, 0.2), { r: [HALF, 0, 0] });
    b.push(0, 9.3, 0, 0, 0, 0); b.up('pk_gable', 0, 0, 0, 10.8, 1.4, 2.6, o.cap); b.pop();
  });
  prop('caveMouth', [16.3, 12, 12.6], 'nature stone cave gate', { col: '#8a8078', lit: 0 }, function (b, o) {
    var c = o.col;
    [[0, 7, -1.4, 13, 5, 8], [-4.8, 0, 0, 6, 9.4, 7.6], [4.9, 0, 0, 6, 8.6, 7.4], [0, 0, -3.4, 12, 10, 5.4], [-6, 0, 3, 3, 3, 3],
        [5.8, 0, 3.2, 3.4, 3.8, 3.2]].forEach(function (q, i) {
      b.up('pk_rock', q[0], q[1], q[2], q[3], q[4], q[5], shade(c, (i % 3 - 1) * 0.07), { r: [0, i * 1.3, 0] });
    });
    b.up('pk_portal', 0, 0, 0.6, 6, 8, 3, '#1e1a22');
    [[-1.6, 1.4], [0.2, 1], [1.5, 1.5]].forEach(function (q) { b.add('icicle', q[0], 7.6 - q[1] / 2, 2.4, 0.8, q[1] + 0.6, 0.8, shade(c, -0.1)); });
    if (o.lit) [-1.2, 0.9].forEach(function (x, i) {
      b.add('sph', x, 3 + i, 2.12, 0.4, 0.5, 0.1, '#ffe27a', { glow: 1 }); b.add('sph', x + 0.7, 3 + i, 2.12, 0.4, 0.5, 0.1, '#ffe27a', { glow: 1 });
    });
    b.up('hemi', -3, 10.6, 0, 4, 1, 3, '#6cb84a');
  });


  // ================================================================ in the garden
  /* Clipped hedge in a tub: it takes years, and nobody asked for the swan. */
  prop('topiary', [3.5, 8, 5.5], 'nature plant garden park friendly', { kind: any('bunny', 'swan', 'bear', 'elephant', 'spiral', 'balls'),
      col: any('#3f9147', '#4a9f4a', '#37854a'), pot: 1 }, function (b, o) {
    var c = o.col, d = shade(c, 0.12), k = o.kind, i, y = 0;
    if (o.pot) {
      b.up('pk_trap', 0, 0, 0, 2.6, 1.6, 2.6, '#d0764a', { r: [PI, 0, 0] }); b.box(0, 1.5, 0, 2.8, 0.4, 2.8, '#b9623c'); y = 1.8;
    } else b.up('pk_mound', 0, 0, 0, 4, 0.5, 4, '#7a5638');
    b.push(0, y, 0);
    if (k === 'spiral') { b.up('pk_swirl', 0, 0, 0, 3.2, 5.6, 3.2, c); b.up('sph', 0, 5.2, 0, 1, 1, 1, d); }
    else if (k === 'balls') {
      b.up('cyl', 0, 0, 0, 0.3, 4.8, 0.3, C.TRUNK);
      [[0.6, 2.8], [2.7, 2.1], [4.3, 1.4]].forEach(function (q, n) { b.up('sph', 0, q[0], 0, q[1], q[1], q[1], n % 2 ? d : c); });
    }
    else if (k === 'swan') {
      b.up('sph', 0, 0, -0.3, 2.8, 2.4, 4, c);
      [-1, 1].forEach(function (s) { b.add('sph', s * 1.2, 1.7, -0.6, 0.8, 1.8, 3, d, { r: [0.3, 0, 0] }); });
      [[0.9, 1.6, 1.4], [2, 2.1, 1.1], [3, 2.1, 1], [3.9, 1.8, 0.96]].forEach(function (q) { b.up('sph', 0, q[0], q[1], q[2], 1.4, q[2], c); });
      b.add('cone', 0, 4.5, 2.7, 0.5, 1.1, 0.5, '#ff9f2e', { r: [HALF, 0, 0] });
    } else if (k === 'elephant') {
      [[-0.8, 1], [0.8, 1], [-0.8, -1], [0.8, -1]].forEach(function (q) { b.up('cyl', q[0], 0, q[1], 1.1, 1.6, 1.1, d); });
      b.up('sph', 0, 1, -0.2, 3, 2.8, 3.8, c); b.up('sph', 0, 2.2, 1.9, 2.1, 2.1, 1.9, c);
      [-1, 1].forEach(function (s) { b.add('sph', s * 1.4, 3.3, 1.6, 1.4, 1.9, 0.5, d, { r: [0, -s * 0.4, 0] }); });
      b.rod([0, 3, 2.6], [0, 1.5, 3.2], 0.6, d, { t: 'pk_pill' }); b.rod([0, 1.6, 3.1], [0, 1.9, 3.7], 0.5, d, { t: 'pk_pill' });
    } else {                                    // a bunny, or a bear: it is all in the ears
      b.up('sph', 0, 0, 0, 2.9, 3, 2.7, c); b.up('sph', 0, 2.5, 0.1, 2.2, 2.1, 2, c); b.up('sph', 0, 2.8, 0.9, 0.9, 0.7, 0.7, d);
      [-1, 1].forEach(function (s) {
        if (k === 'bear') b.add('sph', s * 0.86, 4.4, 0, 0.9, 0.9, 0.6, d);
        else b.add('sph', s * 0.5, 5.1, -0.1, 0.7, 2.3, 0.5, d, { r: [0, 0, -s * 0.14] }); b.add('sph', s * 1, 0.4, 1, 1, 0.8, 1.3, d);
        b.add('sph', s * 1.36, 1.7, 0.7, 0.8, 1.3, 0.8, d, { r: [-0.5, 0, 0] });
      });
    }
    b.pop();
    for (i = 0; i < 3; i++) if (o.pot) b.add('sph', (i - 1) * 0.9, 1.94, 1.1, 0.5, 0.36, 0.4, ['#ff9ec7', '#ffffff', '#ffd23f'][i]);
  });
  prop('gnome', [2.6, 4.9, 2.8], 'garden friendly small story', { hat: any('#e8433a', '#2f8fd0', '#42a04b', '#ffb81f'), col: '#4a7fc0',
      rod: any(0, 1) }, function (b, o) {
    [-0.44, 0.44].forEach(function (x) { b.box(x, 0, 0.2, 0.8, 0.6, 1.2, '#5a3a28', { t: 'rbox' }); });
    b.up('pk_taper', 0, 0.4, 0, 1.9, 1.7, 1.6, o.col); b.up('pk_band', 0, 0.8, 0, 1.96, 0.3, 1.66, '#5a3a28');
    b.box(0, 0.75, 0.8, 0.5, 0.4, 0.22, C.GOLD);
    b.up('sph', 0, 1.8, 0, 1.5, 1.4, 1.4, '#f5cfa0'); b.add('teardrop', 0, 1.8, 0.5, 1.3, 1.9, 0.7, '#ffffff', { r: [PI, 0, 0] });
    b.add('sph', 0, 2.44, 0.74, 0.36, 0.3, 0.34, '#f0a080');
    [-0.3, 0.3].forEach(function (x) { b.add('sph', x, 2.74, 0.63, 0.2, 0.26, 0.14, C.INK); });
    b.up('cone', 0, 2.94, -0.04, 1.64, 2, 1.64, o.hat); b.rod([-0.8, 1.9, 0], [-1.1, 1.1, 0.4], 0.44, shade(o.col, 0.15));
    b.rod([0.8, 1.9, 0], [1, 1.4, 0.8], 0.44, shade(o.col, 0.15));
    if (o.rod) {
      b.rod([1, 1, 0.7], [1.1, 3.4, 1.6], 0.12, C.WOOD); b.rod([1.1, 3.4, 1.6], [1.1, 0.7, 1.9], 0.05, '#ffffff');
      b.add('pk_fish', 1.1, 0.6, 1.9, 0.6, 0.3, 0.12, '#ff9f2e', { r: [0, 0, HALF] });
    }
  });
  prop('sprinkler', [3.1, 2.4, 1.6], 'garden water small', { col: '#e8433a', on: 1 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.6, 0.3, 1.6, o.col); b.up('cyl', 0, 0.2, 0, 0.36, 1.2, 0.36, C.GOLD, { m: 'metal' });
    b.mover('spray', 0, 1.4, 0, { spin: 4 }, function () {
      b.rod([-1, 0, 0], [1, 0, 0], 0.24, o.col); [-1, 1].forEach(function (s) { b.rod([s, 0, 0], [s * 1.2, 0.3, s * 0.1], 0.2, C.GOLD); });
      if (o.on) [-1, 1].forEach(function (s) { b.rod([s * 1.2, 0.3, 0], [s * 1.5, 1, 0], 0.12, '#8ad4f4', { a: 0.7 }); });
    });
    b.mark('water', 0, 1.6, 0);
  });
  prop('paddlingPool', [9, 2.8, 9], 'garden water play summer flat', { cols: ['#ff7fae', '#ffd23f', '#52b6ea'], duck: 1 }, function (b, o) {
    [0, 1, 2].forEach(function (i) {
      b.add('torus', 0, 0.42 + i * 0.6, 0, 9 - i * 0.08, 4.2, 9 - i * 0.08, o.cols[i % o.cols.length] || '#52b6ea');
    });
    b.up('cyl', 0, 0, 0, 7.8, 1.2, 7.8, '#7ad0f4'); b.up('cyl', 0, 1.1, 0, 7.6, 0.16, 7.6, '#a8e4fa', { a: 0.8 });
    if (o.duck) { b.put('rubberDuck', 1.4, 1.1, 0.6, { k: 0.24, yaw: 0.8 }); b.put('beachBall', -1.6, 1.1, -1, { k: 0.4 }); }
  });
  prop('kennel', [5.4, 5.8, 7.1], 'garden home building small pet', { col: '#d8584a', roof: '#4a6a8a', text: 'REX' }, function (b, o) {
    b.box(0, 0, 0, 4.2, 3.2, 5, o.col, { dec: 'ea24_barnboards', dw: 1 }); b.push(0, 0, 0, 0, HALF, 0);
    pitched(b, 3.2, 5, 2.2, 4.2, o.col, o.roof, { over: 0.5, rows: 1, t: 0.3 }); b.pop();
    b.up('pk_portal', 0, 0, 2.5, 2.3, 2.9, 0.3, '#2a2024'); b.sign(o.text, 0, 3.3, 2.5, 1.7, 0.7, 0.24, '#fff3dc', '#5a3a28');
    b.up('pk_cup', 1.6, 0, 3.4, 1.2, 0.5, 1.2, '#52b6ea'); b.up('hemi', 1.6, 0.2, 3.4, 0.9, 0.4, 0.9, '#8a5230');
  });
  prop('birdHouse', [2.3, 8, 2.4], 'garden small nature', { col: any('#ffd23f', '#52b6ea', '#ff8a7a'), roof: '#8a4a3a' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 0.36, 5.4, 0.36, C.WOOD); b.box(0, 5.2, 0, 2, 0.2, 2, C.WOOD); b.box(0, 5.4, 0, 1.6, 1.6, 1.6, o.col);
    b.push(0, 0, 0, 0, HALF, 0); pitched(b, 7, 1.6, 0.8, 1.6, o.col, o.roof, { over: 0.3, rows: 1, t: 0.16 }); b.pop();
    b.add('cyl', 0, 6.3, 0.78, 0.6, 0.1, 0.6, '#2a2024', { r: [HALF, 0, 0] }); b.rod([0, 5.8, 0.7], [0, 5.8, 1.2], 0.12, C.WOOD);
  });
  prop('birdBath', [4, 4.3, 4], 'garden water stone', { col: '#c9ced6' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2.4, 0.4, 2.4, o.col); b.up('pk_flute', 0, 0.3, 0, 1.2, 2.4, 1.2, o.col); b.up('bowl', 0, 2.5, 0, 4, 1, 4, o.col);
    b.up('cyl', 0, 3, 0, 3.4, 0.2, 3.4, '#7ad0f4');
    b.add('sph', 1.4, 3.6, 0.4, 0.8, 0.7, 1, '#52a8e0'); b.add('sph', 1.4, 4, 0.8, 0.5, 0.5, 0.5, '#52a8e0');
    b.add('cone', 1.4, 4, 1.14, 0.16, 0.26, 0.16, '#ffb02e', { r: [HALF, 0, 0] }); b.rod([1.4, 3.6, 0], [1.4, 3.8, -0.6], 0.24, '#3f8fd0');
  });
  prop('wateringCan', [4.1, 2.9, 1.9], 'garden small tool', { col: any('#5aa86a', '#52a8c8', '#e8705a') }, function (b, o) {
    b.push(-0.6, 0, 0); b.up('cyl', 0, 0, 0, 1.8, 1.9, 1.8, o.col); b.add('pk_band', 0, 1.84, 0, 1.9, 0.2, 1.9, shade(o.col, 0.25));
    b.rod([0.7, 0.6, 0], [2.1, 2.3, 0], 0.4, o.col); b.push(2.1, 2.3, 0, 0, 0, -0.7);
    b.up('pk_taper', 0, 0, 0, 0.9, 0.4, 0.9, shade(o.col, 0.25), { r: [PI, 0, 0] }); b.pop();
    b.add('arch', -0.9, 1.3, 0, 1.7, 1, 0.3, o.col, { r: [0, 0, HALF] }); b.add('arch', 0, 2.3, 0, 1.6, 1.1, 0.24, o.col); b.pop();
  });
  prop('lawnmower', [3.4, 4, 5], 'garden tool', { col: '#e8433a' }, function (b, o) {
    b.box(0, 0.6, 0.4, 3, 0.9, 3, o.col, { t: 'rbox' }); b.box(0, 1.4, 0.4, 1.4, 0.8, 1.5, C.INK, { t: 'rbox' });
    b.up('cyl', 0, 2.1, 0.4, 0.8, 0.3, 0.8, '#d5dae2', { m: 'metal' }); b.wheels(1.38, 1.2, 1, 0.4, { dz: 0.4, hub: '#ffd23f' });
    [-1.1, 1.1].forEach(function (x) { b.rod([x, 1.2, -0.8], [x, 3.8, -2.8], 0.2, C.STEEL); });
    b.rod([-1.2, 3.8, -2.8], [1.2, 3.8, -2.8], 0.3, C.INK); b.box(0, 0.7, -1.7, 2.2, 1.4, 1.6, '#4a9f5a', { t: 'rbox' });
  });
  prop('barbecue', [3.3, 5.9, 4.2], 'garden food fire party', { col: '#e8433a', lit: 1 }, function (b, o) {
    each3(function (i, a) { b.rod([sin(a) * 0.8, 1.9, cos(a) * 0.8], [sin(a) * 1.3, 0, cos(a) * 1.3], 0.2, C.IRON); });
    b.up('pk_dome', 0, 1.6, 0, 3.2, 1.2, 3.2, o.col, { r: [PI, 0, 0] }); b.up('cyl', 0, 2.6, 0, 3.3, 0.24, 3.3, C.IRON);
    b.up('cyl', 0, 2.76, 0, 2.8, 0.14, 2.8, o.lit ? '#ff7a2a' : '#3a3030', { glow: o.lit ? 0.8 : 0 });
    each5(function (i) { b.box(-1.1 + i * 0.55, 2.94, 0, 0.12, 0.1, 2.6, C.STEEL); });
    b.up('cyl', -0.6, 3, 0.4, 0.9, 0.24, 0.9, '#7a4628'); b.rod([0.2, 3.16, 0.6], [1, 3.16, -0.2], 0.3, '#c8603a', { t: 'pk_pill' });
    b.rod([0, 3.16, -0.4], [0.7, 3.16, -1], 0.3, '#c8603a', { t: 'pk_pill' });
    b.push(0, 2.8, -1.6, -1.2, 0, 0); b.up('hemi', 0, 0, 1.6, 3.2, 1.4, 3.2, shade(o.col, -0.08)); b.up('sph', 0, 1.3, 1.6, 0.4, 0.4, 0.4, C.INK);
    b.pop(); b.mark('smoke', 0, 3.4, 0); b.mark('fire', 0, 2.9, 0);
  });
  prop('hammock', [13, 5.8, 3], 'garden beach furniture summer', { col: '#ff8a5a', col2: '#fff3dc' }, function (b, o) {
    [-6, 6].forEach(function (x) { b.rod([x, 0, 0], [x * 1.04, 5.8, 0], 0.5, C.WOOD); });
    [-1, 1].forEach(function (s) { [-1.2, 0, 1.2].forEach(function (z) { b.rod([s * 6.2, 5, 0], [s * 3.84, 3.14, z], 0.1, '#e0c48a'); }); });
    each7(function (i) {
      var x = -3.4 + i * 1.14, y = 1.7 + x * x * 0.1;
      b.add('box', x, y, 0, 1.24, 0.2, 3 - i % 2 * 0.08, i % 2 ? o.col2 : o.col, { r: [0, 0, Math.atan(x * 0.2)] });
    });
    b.box(-3, 2.6, 0, 1.2, 0.7, 2, '#ffffff', { t: 'pk_plump', r: [0, 0, -0.5] }); b.mark('seat', 0, 1.9, 0);
  });
  prop('flagpole', [5.1, 13.9, 1.6], 'street school castle sign lopsided',
      { col: any('#e8433a', '#2f8fd0', '#ffb81f', '#42a04b'), text: '', chequered: 0 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.6, 0.5, 1.6, C.STONE); b.up('cyl', 0, 0.4, 0, 0.3, 13, 0.3, '#f7f7f3');
    b.up('sph', 0, 13.2, 0, 0.7, 0.7, 0.7, C.GOLD, { m: 'metal' });
    b.push(0, 11.4, 0, 0, 0, 0);
    b.mover('flag', 0, 0, 0, { swing: 0.14, rate: 0.5 }, function () {
      if (o.chequered) for (var i = 0; i < 12; i++) b.box(0.6 + (i % 4), -1.4 + Math.floor(i / 4) * 0.9, 0, 1, 0.9, 0.12, (i + Math.floor(i / 4)) % 2
          ? C.INK : '#ffffff');
      else if (o.text) b.sign(o.text, 2.2, -1.4, 0, 4, 2.7, 0.14, o.col, '#ffffff'); else { b.add('flag', 2.2, 0, 0, 4.2, 2.8, 0.6, o.col); }
    });
    b.pop();
  });
  prop('milkChurn', [2.8, 3.9, 2.1], 'farm small food', { col: '#c3cad4' }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2, 2.4, 2, o.col, { m: 'metal' }); b.up('pk_taper', 0, 2.36, 0, 2, 0.8, 2, o.col, { m: 'metal' });
    b.up('cyl', 0, 3.1, 0, 1.5, 0.6, 1.5, o.col, { m: 'metal' }); b.up('cyl', 0, 3.6, 0, 1.7, 0.3, 1.7, shade(o.col, 0.2), { m: 'metal' });
    [0.3, 1.9].forEach(function (y) { b.add('pk_band', 0, y, 0, 2.12, 0.2, 2.12, shade(o.col, -0.2)); });
    [-1, 1].forEach(function (s) { b.add('torus', s * 1.05, 2.5, 0, 0.7, 0.8, 0.7, C.IRON, { r: [HALF, 0, 0] }); });
  });
  function each3(fn) { for (var i = 0; i < 3; i++) fn(i, i / 3 * TAU); }
  function each5(fn) { for (var i = 0; i < 5; i++) fn(i); }
  function each7(fn) { for (var i = 0; i < 7; i++) fn(i); }

  // ============================================================ machines and works
  prop('vendingMachine', [4.8, 8.4, 3.6], 'street school city food light', { col: any('#e8433a', '#2f8fd0', '#42a04b'), text: 'SNACKS', lit: 1 },
      function (b, o) {
    var g = o.lit ? 0.7 : 0; b.box(0, 0.2, 0, 4.8, 8.2, 3.4, o.col, { t: 'rbox' }); b.box(0, 0, 0, 4.4, 0.3, 3, C.INK);
    b.sign(o.text, 0, 7, 1.62, 4, 0.9, 0.2, o.col, '#ffffff', { glow: g }); b.box(-0.7, 2.2, 1.6, 3, 4.6, 0.3, '#eef6fb', { glow: g });
    for (var i = 0; i < 12; i++) {
      var y = 2.5 + Math.floor(i / 3) * 1.12;
      b.box(-1.6 + (i % 3) * 0.9, y, 1.72, 0.6, 0.76, 0.16, ['#ffd23f', '#e8433a', '#52b6ea', '#8fca45', '#ff9f2e'][(i * 2 + Math.floor(i / 3)) % 5]);
      if (i % 3 === 0) b.box(-0.7, y - 0.14, 1.74, 2.9, 0.1, 0.24, C.STEEL);
    }
    b.box(1.6, 4.4, 1.66, 0.9, 1.4, 0.16, C.INK); b.box(1.6, 5.2, 1.74, 0.7, 0.4, 0.1, '#7af0a0', { glow: g });
    b.box(1.6, 3.2, 1.66, 0.7, 0.2, 0.16, C.STEEL); b.box(-0.7, 0.8, 1.66, 3, 1, 0.16, C.INK); b.mark('light', 0, 5, 2.4, { col: '#eef6fb' });
  });
  prop('ticketMachine', [2.8, 6.1, 2.1], 'street rail fair', { col: '#ffb81f', text: 'TICKETS', lit: 1 }, function (b, o) {
    b.box(0, 0, 0, 2, 2, 1.6, C.IRON); b.box(0, 1.9, 0, 2.8, 4.2, 2, o.col, { t: 'rbox' });
    b.sign(o.text, 0, 5, 0.94, 2.4, 0.7, 0.2, C.INK, '#ffffff'); b.add('box', 0, 4.2, 0.98, 1.9, 1, 0.16, '#7ae0ff', { glow: o.lit ? 0.8 : 0 });
    b.box(-0.5, 2.8, 0.98, 0.9, 0.4, 0.16, C.INK); b.box(-0.5, 2.5, 1.1, 0.6, 0.5, 0.06, '#fff3dc'); b.box(0.8, 2.7, 0.98, 0.3, 0.8, 0.16, C.STEEL);
    b.add('sph', 0.8, 3.7, 1, 0.3, 0.3, 0.2, '#ff5a4a', { glow: o.lit ? 1 : 0 });
  });
  prop('portaloo', [4.3, 8.3, 4.4], 'street work building', { col: any('#52a8c8', '#5aa86a'), text: 'LOO' }, function (b, o) {
    b.box(0, 0, 0, 4.2, 0.5, 4.2, C.IRON); b.box(0, 0.4, 0, 4, 6.8, 4, o.col); b.box(0, 7.1, 0, 4.3, 0.4, 4.3, '#ffffff');
    b.up('pk_half', 0, 7.4, 0, 3.8, 0.9, 3.8, '#ffffff'); b.box(0, 0.7, 1.96, 3.2, 6, 0.2, shade(o.col, 0.25));
    b.sign(o.text, 0, 4.6, 2.04, 1.8, 0.9, 0.14, '#ffffff', shade(o.col, -0.3)); b.box(1.1, 3.4, 2.1, 0.5, 0.3, 0.2, C.STEEL);
    b.box(1.1, 3.8, 2.08, 0.4, 0.24, 0.1, '#5ae08a'); each3(function (i) { b.box(0, 5.9 + i * 0.26, 2.04, 2, 0.12, 0.12, shade(o.col, -0.3)); });
  });
  prop('cementMixer', [4.3, 5.7, 4.4], 'work industry street', { col: '#ffb81f' }, function (b, o) {
    [-1.4, 1.4].forEach(function (x) {
      b.rod([x, 0.1, 1.8], [x, 3.4, 0], 0.3, C.IRON, { t: 'box' }); b.rod([x, 0.1, -1.8], [x, 3.4, 0], 0.3, C.IRON, { t: 'box' });
    });
    b.add('cyl', 0, 0.9, -1.6, 0.24, 3.4, 0.24, C.IRON, { r: [0, 0, HALF] }); b.wheel(-1.8, 0.9, -1.6, 1.8, 0.5); b.wheel(1.8, 0.9, -1.6, 1.8, 0.5);
    b.add('cyl', 0, 3.4, 0, 0.4, 3.2, 0.4, C.IRON, { r: [0, 0, HALF] });
    b.push(0, 3.6, 0, 0.6, 0, 0);
    b.mover('drum', 0, 0, 0, { spin: 1.8 }, function () {
      b.up('pk_taper', 0, -1.6, 0, 2.6, 1, 2.6, o.col, { r: [PI, 0, 0] }); b.up('cyl', 0, -0.6, 0, 2.6, 0.9, 2.6, o.col);
      b.up('pk_taper', 0, 0.3, 0, 2.6, 1.6, 2.6, o.col); b.up('cyl', 0, 1.84, 0, 1.4, 0.1, 1.4, '#6a6e79');
      each3(function (i, a) { b.box(sin(a) * 1.32, -0.6, cos(a) * 1.32, 0.3, 0.9, 0.3, C.IRON); });
    });
    b.pop();
  });
  prop('wreckingBall', [3.9, 15.7, 3.8], 'work industry hang', { col: '#4a4f5a', len: 11 }, function (b, o) {
    b.box(0, -0.6, 0, 0.8, 0.6, 0.8, C.GOLD);
    b.mover('ball', 0, -0.6, 0, { swing: 0.35, rate: 0.2, axis: 'z' }, function () {
      var n = max(2, Math.round(o.len / 0.9));
      for (var i = 0; i < n; i++) b.add('torus', 0, -0.42 - i * 0.9, 0, 0.8, 1.2, 1.2, C.STEEL, { r: [HALF, i % 2 ? HALF : 0, 0] });
      b.up('cyl', 0, -n * 0.9 - 0.5, 0, 1, 0.7, 1, C.IRON); b.add('sph', 0, -n * 0.9 - 2.3, 0, 4, 4, 4, o.col, { m: 'metal' });
      b.mark('hook', 0, -n * 0.9 - 2.3, 0);
    });
  });
  prop('forklift', [4.1, 7.9, 7.9], 'vehicle work industry', { col: '#ffb81f', load: 1 }, function (b, o) {
    b.box(0, 0.8, -0.8, 3.4, 2, 4.6, o.col, { t: 'rbox' }); b.box(0, 0.9, -3, 3.2, 2.4, 1, C.INK, { t: 'rbox' }); b.wheel(-1.6, 0.9, 1, 1.8, 0.7);
    b.wheel(1.6, 0.9, 1, 1.8, 0.7); b.wheel(-1.6, 0.75, -2.2, 1.5, 0.7); b.wheel(1.6, 0.75, -2.2, 1.5, 0.7);
    b.box(0, 2.7, -1, 1.7, 0.5, 1.5, C.INK, { t: 'rbox' }); b.box(0, 3, -1.8, 1.7, 1.4, 0.4, C.INK, { t: 'rbox' });
    [[-1.4, 0.8], [1.4, 0.8], [-1.4, -2.4], [1.4, -2.4]].forEach(function (q) { b.box(q[0], 2.6, q[1], 0.24, 4.6, 0.24, C.INK); });
    b.box(0, 7.1, -0.8, 3.4, 0.24, 3.8, C.INK); b.add('sph', 0.9, 7.6, -2, 0.6, 0.6, 0.6, '#ff8a2a', { glow: 0.8 });
    [-1, 1].forEach(function (x) { b.box(x, 0.6, 1.76, 0.36, 7, 0.36, C.IRON); b.box(x * 0.8, 0.5, 3, 0.44, 0.16, 2.8, C.STEEL, { m: 'metal' }); });
    b.box(0, 0.56, 2, 2.6, 1.6, 0.2, C.IRON); b.rod([0, 2.7, 0.7], [0, 3.6, 0.2], 0.2, C.INK);
    b.add('torus', 0, 3.6, 0.16, 1.2, 0.8, 1.2, C.INK, { r: [0.6, 0, 0] });
    if (o.load) b.put('crate', 0, 0.66, 3.4, { k: 0.8 }); b.mark('seat', 0, 3.2, -0.9);
  });
  prop('tyreStack', [3.3, 4.2, 3.3], 'street fair road small', { n: 4, cols: ['#2a2c33', '#2a2c33', '#ffffff', '#2a2c33'] }, function (b, o, r) {
    var n = PK.clamp(Math.round(o.n) || 4, 1, 10);
    for (var i = 0; i < n; i++) b.up('pk_dough', r.range(-0.12, 0.12), i * 1.02, r.range(-0.12, 0.12), 3.1, 1.1, 3.1, o.cols[i % o.cols.length]
        || C.TYRE);
    b.mark('top', 0, n * 1.02, 0);
  });
  prop('wetFloor', [2, 3.5, 1.9], 'street home sign small', { col: '#ffd23f', text: 'WET' }, function (b, o) {
    [-1, 1].forEach(function (s) { b.rod([0, 3.4, 0], [0, 0.06, s * 0.9], 1.9, o.col, { t: 'box', d: 0.12 }); }); b.push(0, 0, 0.9, -0.262, 0, 0);
    b.sign(o.text, 0, 1.5, 0.12, 1.5, 0.8, 0.08, o.col, C.INK); b.add('teardrop', 0, 0.9, 0.12, 0.6, 0.8, 0.08, '#2f8fd0'); b.pop();
    b.add('cyl', 0, 3.4, 0, 0.3, 2, 0.3, shade(o.col, -0.2), { r: [0, 0, HALF] });
  });


  // ================================================================ out and about
  /* the frame over a motorway that tells everybody to be patient */
  prop('gantry', [30.6, 15.2, 2.8], 'road street gate landmark sign light', { text: 'QUEUE', w: 28, col: '#5d6673', lit: 1 }, function (b, o) {
    var w = o.w;
    [-1, 1].forEach(function (s) {
      b.box(s * w / 2, 0, 0, 2.6, 0.8, 2.6, '#a5a9b2'); [-0.6, 0.6].forEach(function (z) { b.box(s * w / 2, 0.8, z, 0.6, 14.4, 0.5, o.col); });
      for (var i = 0; i < 6; i++) b.rod([s * w / 2, 1.4 + i * 2.2, i % 2 ? 0.6 : -0.6], [s * w / 2, 3.6 + i * 2.2, i % 2 ? -0.6 : 0.6], 0.24,
          shade(o.col, 0.2));
    });
    [12.6, 14.6].forEach(function (y) { [-0.6, 0.6].forEach(function (z) { b.box(0, y, z, w, 0.5, 0.44, o.col); }); });
    for (var i = 0; i < 8; i++) b.rod([-w / 2 + i * w / 8, 12.9, 0.6], [-w / 2 + (i + 1) * w / 8, 14.8, 0.6], 0.2, shade(o.col, 0.2));
    b.box(0, 10.6, 1.1, w * 0.56, 4.6, 0.8, C.INK);
    b.sign(o.text, 0, 10.9, 1.24, w * 0.53, 4, 0.6, '#14161c', '#ffb02e', { glow: o.lit ? 0.9 : 0.05 });
    [-1, 1].forEach(function (s) {
      b.add('sph', s * w * 0.31, 12.8, 1.2, 1, 1, 0.6, '#ffb02e', { glow: o.lit ? 1 : 0 }); b.box(s * w * 0.31, 12.2, 0.8, 1.3, 1.3, 0.5, C.INK);
    });
    b.mark('door', 0, 0, 0);
  });
  prop('milkFloat', [5.3, 7.4, 10.8], 'vehicle street food road', { col: '#f7f9fb', col2: '#52b6ea', text: 'MILK', lit: 0 }, function (b, o) {
    b.box(0, 1, 0, 5, 0.7, 10.6, o.col2, { t: 'rbox' }); b.box(0, 1.6, 3.8, 4.8, 4.4, 2.6, o.col, { t: 'rbox' });
    b.box(0, 3.5, 4.96, 4, 1.8, 0.4, '#3f6286'); [-1, 1].forEach(function (s) { b.box(s * 2.36, 3.5, 3.7, 0.2, 1.8, 1.6, '#3f6286'); });
    b.box(0, 6.4, -0.6, 5.2, 0.4, 9.8, o.col2, { t: 'rbox' });
    [[-2.3, -5], [2.3, -5], [-2.3, -1], [2.3, -1]].forEach(function (q) { b.box(q[0], 1.6, q[1], 0.24, 4.9, 0.24, o.col); });
    b.sign(o.text, 0, 6.7, 3.8, 3, 0.7, 0.3, o.col2, '#ffffff'); lamps(b, 1.6, 2.2, 5.12, 0.7, o.lit); rears(b, 1.8, 1.4, -5.3, 0.6, o.lit);
    b.wheels(2.27, 3.5, 1.9, 0.6);
    for (var i = 0; i < 6; i++) {
      var x = i % 2 ? 1.2 : -1.2, z = -4 + (i >> 1) * 1.9; b.box(x, 1.7, z, 2, 0.9, 1.6, i % 3 ? '#e8433a' : '#ffd23f');
      [-0.5, 0.5].forEach(function (q) {
        b.up('cyl', x + q, 2.2, z, 0.7, 1.2, 0.7, '#ffffff'); b.up('cyl', x + q, 3.36, z, 0.4, 0.3, 0.4, C.STEEL);
      });
    }
    b.mark('seat', 0.9, 2.2, 3.4);
  });
  prop('shepherdHut', [6.4, 10.3, 10.9], 'building home farm country vehicle', { col: any('#8fb89a', '#8ab0c8', '#e0b0a0'), roof: '#6d7a8c', lit: 0 },
      function (b, o) {
    b.box(0, 2.1, 0, 5.8, 0.5, 9.4, C.DARKWOOD); b.box(0, 2.6, 0, 5.4, 4.6, 9, o.col, { dec: 'ea24_barnboards', dw: 1 }); b.push(0, 0, 0, 0, 0, 0);
    b.up('pk_half', 0, 7.1, 0, 6.4, 1.9, 10, o.roof); b.pop();
    [-3, 3].forEach(function (z) {
      b.wheel(-2.7, 1.2, z, 2.4, 0.4, { spokes: 1, col: C.DARKWOOD }); b.wheel(2.7, 1.2, z, 2.4, 0.4, { spokes: 1, col: C.DARKWOOD });
      b.add('cyl', 0, 1.2, z, 0.3, 5, 0.3, C.IRON, { r: [0, 0, HALF] }); b.box(0, 1.2, z, 0.5, 1.1, 0.5, C.IRON);
    });
    b.box(0, 2.7, 4.5, 2.2, 4.2, 0.2, shade(o.col, -0.3)); b.add('sph', 0.7, 4.6, 4.66, 0.3, 0.3, 0.3, C.GOLD);
    for (var i = 0; i < 3; i++) b.box(0, 0.5 + i * 0.7, 5.6 - i * 0.36, 2.2, 0.2, 0.5, C.WOOD);
    [-0.9, 0.9].forEach(function (x) { b.rod([x, 0, 5.8], [x, 2.5, 4.6], 0.2, C.WOOD, { t: 'box' }); });
    side(b, 1, 2.68, function () { pane(b, 0, 3.8, 0, 2.2, 2, { lit: o.lit }); }); b.up('cyl', 1.4, 8, -2.6, 0.6, 2, 0.6, C.IRON);
    b.up('cone', 1.4, 9.8, -2.6, 1.1, 0.5, 1.1, C.IRON); b.mark('smoke', 1.4, 10.4, -2.6); b.mark('door', 0, 0, 7);
  });
  prop('wheelieBin', [2.5, 3.7, 2.8], 'street small home', { col: any('#3f8f5a', '#3a4152', '#2f6fb8'), open: 0 }, function (b, o) {
    b.up('pk_trap', 0, 0.3, 0, 2.3, 3, 2.3, o.col, { r: [PI, 0, 0] }); b.box(0, 3.2, 0, 2.44, 0.24, 2.44, shade(o.col, -0.2));
    [-0.9, 0.9].forEach(function (x) { b.add('cyl', x, 0.4, -0.8, 0.8, 0.3, 0.8, C.INK, { r: [0, 0, HALF] }); });
    b.box(0, 0, 0.7, 1.4, 0.4, 0.3, shade(o.col, -0.3)); b.rod([-0.9, 3.2, -1.36], [0.9, 3.2, -1.36], 0.24, C.INK);
    b.push(0, 3.36, -1.16, o.open ? -2 : 0, 0, 0); b.box(0, 0, 1.2, 2.5, 0.3, 2.6, shade(o.col, 0.12), { t: 'rbox' }); b.pop();
    if (o.open) b.box(0, 3.3, 0, 2, 0.2, 2, '#3a3e4a');
  });
  prop('tyreSwing', [10.4, 14.8, 5.9], 'play garden park tree', { col: C.TRUNK, leaf: '#4fae4b' }, function (b, o) {
    b.up('pk_taper', -2.6, 0, 0, 1.6, 9, 1.6, o.col); b.rod([-2.6, 8, 0], [3, 9, 0], 0.9, o.col); b.add('sph', -2.2, 11, 0, 7, 5, 6, o.leaf);
    b.add('sph', 2.2, 10.7, -0.3, 5, 3.6, 4.6, shade(o.leaf, 0.1)); b.add('sph', 0.2, 13, 0.2, 5, 3.6, 4.6, shade(o.leaf, 0.05));
    b.mover('swing', 1.4, 8.6, 0, { swing: 0.3, rate: 0.35, axis: 'x' }, function () {
      b.rod([0, 0, 0], [0, -4.4, 0], 0.16, '#e0c48a'); b.add('pk_dough', 0, -5.7, 0, 3, 1.2, 3, C.TYRE, { r: [HALF, HALF, 0] });
      b.mark('seat', 0, -6.6, 0);
    });
  });
  prop('divingBoard', [3.6, 12.7, 11.5], 'sport water play', { col: '#52b6ea', h: 10 }, function (b, o) {
    var h = o.h;
    [-1.4, 1.4].forEach(function (x) {
      b.box(x, 0, -3.6, 0.5, h, 0.5, C.STEEL); b.box(x, 0, -0.6, 0.5, h, 0.5, C.STEEL); b.rod([x, h * 0.2, -3.6], [x, h * 0.8, -0.6], 0.3, C.STEEL);
      b.box(x, h, -2.1, 0.2, 2.6, 0.2, C.STEEL); b.box(x, h, -4.4, 0.2, 2.6, 0.2, C.STEEL); b.box(x, h + 2.4, -3.2, 0.3, 0.3, 2.8, C.STEEL);
    });
    b.box(0, h - 0.1, -2.4, 3.6, 0.4, 4.6, C.STEEL); b.box(0, h + 0.3, 1.2, 2, 0.3, 10.4, o.col); b.box(0, h + 0.56, 5.6, 1.9, 0.1, 1.2, '#ffffff');
    b.add('cyl', 0, h + 0.1, 0.4, 0.5, 2.6, 0.5, C.INK, { r: [0, 0, HALF] });
    var n = Math.max(2, Math.round(h / 1.2)); for (var i = 0; i < n; i++) b.box(0, (i + 0.5) * h / n - 0.1, -4.9, 2, 0.2, 0.3, C.STEEL);
    [-1, 1].forEach(function (x) { b.box(x, 0, -4.9, 0.24, h, 0.24, C.STEEL); }); b.mark('top', 0, h + 0.6, 5.4);
  });
  prop('windbreak', [11.8, 4.4, 1.3], 'beach holiday summer', { cols: ['#e8433a', '#ffd23f', '#52b6ea', '#ffffff'], n: 5 }, function (b, o) {
    var n = PK.clamp(Math.round(o.n) || 5, 2, 12), w = 2.3;
    for (var i = 0; i <= n; i++) b.rod([(i - n / 2) * w, 0, i % 2 ? 0.5 : -0.5], [(i - n / 2) * w, 4.4, i % 2 ? 0.5 : -0.5], 0.32, C.PALEWOOD);
    for (i = 0; i < n; i++) {
      var a = (i % 2 ? 0.5 : -0.5), c = -a; b.push((i - n / 2 + 0.5) * w, 0, 0, 0, -Math.atan2(c - a, w), 0);
      b.box(0, 0.5, 0, Math.sqrt(w * w + 1) - 0.1, 3.4, 0.1, o.cols[i % o.cols.length] || '#e8433a'); b.pop();
    }
  });
  prop('swanBoat', [5.3, 6.8, 9.4], 'sea boat park fair friendly', { col: '#ffffff' }, function (b, o) {
    b.up('sph', 0, 0, -0.4, 4.8, 3, 7.4, o.col); b.box(0, 1.8, -0.4, 2.8, 1, 3, '#ff9ec7', { t: 'rbox' });
    b.box(0, 2, -1.9, 2.8, 2, 0.5, '#ff9ec7', { t: 'rbox' });
    [-1, 1].forEach(function (s) { b.add('sph', s * 2.2, 2.2, -0.8, 0.9, 2.2, 4.6, shade(o.col, -0.06), { r: [0.24, 0, 0] }); });
    b.rod([0, 1.6, 2.6], [0, 4.4, 3.6], 1.1, o.col, { t: 'pk_pill' }); b.rod([0, 4, 3.6], [0, 6, 2.7], 1, o.col, { t: 'pk_pill' });
    b.add('sph', 0, 6.1, 3, 1.4, 1.3, 1.7, o.col); b.add('cone', 0, 5.96, 4.2, 0.7, 1.3, 0.6, '#ff8a2a', { r: [HALF, 0, 0] });
    [-0.62, 0.62].forEach(function (x) { b.add('sph', x, 6.3, 3.4, 0.2, 0.34, 0.3, C.INK); });
    b.add('cone', 0, 2.6, -4, 1.6, 1.6, 1.2, o.col, { r: [-0.8, 0, 0] }); b.mark('seat', 0, 2.9, -0.4);
  });
  prop('cableCar', [4.6, 9.8, 5.5], 'sky air vehicle winter hang', { col: any('#e8433a', '#2f8fd0', '#ffb81f'), lit: 0 }, function (b, o) {
    b.box(0, -0.5, 0, 0.6, 0.5, 2.6, C.IRON);
    [-0.9, 0.9].forEach(function (z) { b.add('cyl', 0, -0.36, z, 0.72, 0.8, 0.72, C.STEEL, { r: [0, 0, HALF] }); });
    b.mover('car', 0, -0.4, 0, { swing: 0.05, rate: 0.3, axis: 'x' }, function () {
      b.box(0, -4.2, 0, 0.36, 4.2, 0.36, C.IRON); b.box(0, -4.5, 0, 4.4, 0.4, 5.4, shade(o.col, -0.25), { t: 'rbox' });
      b.box(0, -9.4, 0, 4.4, 5, 5.4, o.col, { t: 'pk_plump' }); b.box(0, -7.2, 0, 4.5, 2, 4.4, o.lit ? C.WIN : '#7fb4d8', { glow: o.lit ? 1 : 0 });
      b.box(0, -7.2, 0, 3.4, 2, 5.52, o.lit ? C.WIN : '#7fb4d8', { glow: o.lit ? 1 : 0 });
      [-1, 0, 1].forEach(function (z) { b.box(0, -7.3, z * 2.1, 4.6, 2.2, 0.24, '#ffffff'); }); b.mark('seat', 0, -8.8, 0);
    });
  });

  // ========================================================= what the maps asked for
  function each(n, fn) { for (var i = 0; i < n; i++) fn(i, i / n * TAU); }
  /* a board on two stakes, for whatever a map has to say */
  prop('woodSign', [5, 5.1, 0.6], 'sign street country garden wood', { text: 'PLEASE DO NOT POKE', w: 5, h: 3.2, col: '#f0d8a8', ink: '#5a3a22' },
      function (b, o) {
    [-1, 1].forEach(function (s) { b.box(s * o.w * 0.3, 0, -0.18, 0.44, 1.9 + o.h * 0.9, 0.3, C.WOOD); });
    b.box(0, 1.9, 0.06, o.w, o.h, 0.24, shade(o.col, -0.25)); b.sign(o.text, 0, 2.05, 0.14, o.w - 0.3, o.h - 0.3, 0.2, o.col, o.ink);
  });
  prop('pubSign', [5.2, 9.8, 1.4], 'sign street country night', { text: 'THE SLY MOON', col: '#2a3a66', lit: 0 }, function (b, o) {
    b.up('cyl', -2, 0, 0, 1.4, 0.5, 1.4, C.STONE); b.box(-2, 0.4, 0, 0.5, 9, 0.5, C.DARKWOOD); b.up('sph', -2, 9.2, 0, 0.6, 0.6, 0.6, C.GOLD);
    b.box(0.2, 8.3, 0, 4.6, 0.36, 0.36, C.DARKWOOD); b.rod([-1.9, 6.6, 0], [-0.4, 8.4, 0], 0.26, C.DARKWOOD);
    b.mover('board', 0.9, 8.4, 0, { swing: 0.1, rate: 0.25, axis: 'x' }, function () {
      [-0.9, 0.9].forEach(function (x) { b.box(x, -0.7, 0, 0.14, 0.7, 0.14, C.IRON); }); b.box(0, -4.3, 0, 3.2, 3.7, 0.3, C.GOLD);
      b.box(0, -4.15, 0, 2.9, 3.4, 0.4, o.col); b.add('crescent', -0.1, -1.95, 0, 1.3, 1.5, 0.56, '#ffe9a6', { glow: o.lit ? 1 : 0.1 });
      b.add('star', 0.8, -1.4, 0, 0.5, 0.48, 0.52, '#ffe9a6', { glow: o.lit ? 1 : 0.1 });
      [0, PI].forEach(function (a) { b.push(0, 0, 0, 0, a, 0); b.sign(o.text, 0, -4, 0.22, 2.7, 1.1, 0.08, o.col, '#ffe9a6'); b.pop(); });
    });
  });
  /* the one on the green, all beams and lean */
  prop('pub', [17, 19.3, 12.4], 'building street country town food', { name: 'THE SLY MOON', col: '#fbf3e2', roof: '#8a5a4a', lit: 0 },
      function (b, o, r) {
    var w = 15, d = 10, T = '#4a3226', f = d / 2 + 0.3;
    b.box(0, 0, 0, w + 0.3, 0.8, d + 0.3, '#8a8f9a'); b.box(0, 0.8, 0, w, 5.5, d, o.col); b.box(0, 6.2, 0, w + 0.9, 0.5, d + 0.9, T);
    b.box(0, 6.7, 0, w + 0.6, 4.9, d + 0.6, o.col); pitched(b, 11.4, w + 0.6, 5.4, d + 0.6, o.col, o.roof, { over: 0.6, rows: 3 });
    [-7.5, -3.7, 0, 3.7, 7.5].forEach(function (x) { b.box(x, 6.7, f, 0.42, 4.8, 0.2, T); });
    [-1, 1].forEach(function (s) { b.add('box', s * 6.6, 7.3, f - 0.03, 0.34, 2.1, 0.2, T, { r: [0, 0, s * 0.95] }); });
    door(b, 0, 0.8, d / 2 - 0.05, 2.8, 4.6, '#2f6b57', { lit: o.lit, trim: T });
    [-4.5, 4.5].forEach(function (x, i) {
      pane(b, x, 2.2, d / 2, 3.4, 2.7, { lit: o.lit, trim: T }); b.box(x, 1.5, d / 2 + 0.4, 3.8, 0.6, 0.8, C.WOOD);
      b.add('sph', x, 2.2, d / 2 + 0.5, 3.6, 0.8, 0.8, i ? '#ff7fae' : '#ffd23f');
    });
    [-5.6, -1.85, 1.85, 5.6].forEach(function (x) { pane(b, x, 8.1, f - 0.02, 1.9, 2.3, { lit: o.lit && r() < o.lit, trim: T, bars: 1, sill: 0 }); });
    b.sign(o.name, 0, 5.75, d / 2 + 0.52, 8, 1.2, 0.24, '#2a3a66', '#ffe9a6', { glow: o.lit ? 0.6 : 0 });
    chimney(b, 5, 13.6, -1.6, 4.4, '#a8604a'); backWall(b, -d / 2, { door: [-2.4, 0.8] }); backWall(b, -f, { rows: [7.4], w: 10, lit: o.lit });
    b.mark('door', 0, 0, d / 2 + 2);
  });
  prop('school', [23.4, 19.5, 15.4], 'building school town landmark big', { name: 'SCHOOL', col: '#c9705a', roof: '#5d6b7c', lit: 0 },
      function (b, o, r) {
    var K1 = '#f1e6d0', z = 5.5;
    b.box(0, 0, 0, 22, 8.6, 11, o.col, BRICK); b.box(0, 0, 0, 22.4, 1, 11.4, '#8a8f9a');
    pitched(b, 8.6, 22, 4.6, 11, o.col, o.roof, { over: 0.6, rows: 2 });
    b.box(0, 0, z + 0.6, 7.4, 10.4, 2.4, shade(o.col, 0.08), BRICK); b.box(0, 10.2, z + 0.6, 8, 0.5, 2.9, K1);
    b.push(0, 10.7, z + 0.6, 0, HALF, 0); b.up('pk_gable', 0, 0, 0, 2.6, 2.8, 7.8, K1); b.pop();
    b.add('cyl', 0, 11.8, z + 1.92, 2.2, 0.16, 2.2, '#5a3a22', { r: [HALF, 0, 0] });
    b.add('disc', 0, 11.8, z + 2.02, 1.9, 1.9, 0.12, '#fff8ea', { dec: 'clockface' }); b.box(0, 11.8, z + 2.12, 0.16, 0.7, 0.1, C.INK);
    b.add('box', 0.22, 11.8, z + 2.16, 0.56, 0.16, 0.1, C.INK);
    // two doors that swing both ways, and the name of the place
    b.box(0, 0.8, z + 1.8, 4.8, 5.4, 0.2, K1); [-1.1, 1.1].forEach(function (x) {
      b.box(x, 0.8, z + 1.9, 2.1, 5.1, 0.2, '#2f6fb8'); b.box(x, 3.6, z + 1.98, 1.3, 1.7, 0.2, o.lit ? C.WIN : C.GLASS, { glow: o.lit ? 1 : 0 });
    });
    b.box(0, 0, z + 2.6, 6, 0.8, 1.8, '#b9b4aa'); b.sign(o.name, 0, 7.2, z + 1.86, 6.4, 1.6, 0.2, K1, '#5a3a22');
    [-9.2, -5.6, 5.6, 9.2].forEach(function (x) { pane(b, x, 3, z, 2.6, 3.8, { lit: o.lit && r() < o.lit, trim: K1 }); });
    // the bell
    b.box(0, 12.6, 0, 3, 1.4, 3, K1); [-1, 1].forEach(function (s) { b.box(s * 1.1, 14, 0, 0.4, 2.9, 2.6, K1); });
    b.up('pk_pyr', 0, 16.8, 0, 3.8, 2.4, 3.8, o.roof);
    b.mover('bell', 0, 16.8, 0, { swing: 0.35, rate: 0.5, axis: 'x' }, function () {
      b.add('handbell', 0, -0.9, 0, 1.5, 1.9, 1.5, C.GOLD, { m: 'metal' });
    });
    b.up('sph', 0, 19, 0, 0.5, 0.5, 0.5, C.GOLD);
    [-6.6, 6.6].forEach(function (x) { backWall(b, -5.5, { rows: [3.2], w: 10, x: x, lit: o.lit }); }); b.mark('door', 0, 0, z + 5);
  });

  // ---- by the sea, up a mountain, in the park
  prop('chairLift', [5.1, 8.8, 3.1], 'hang winter ride sport vehicle', { col: any('#e8433a', '#2f8fd0', '#ffd23f') }, function (b, o) {
    b.box(0, -0.5, 0, 0.6, 0.5, 1.6, C.IRON);
    [-0.5, 0.5].forEach(function (z) { b.add('cyl', 0, -0.36, z, 0.72, 0.8, 0.72, C.STEEL, { r: [0, 0, HALF] }); });
    b.mover('chair', 0, -0.4, 0, { swing: 0.06, rate: 0.3, axis: 'x' }, function () {
      b.rod([0, 0, 0], [0, -4, -1.5], 0.34, C.STEEL); b.rod([-2.5, -4, -1.5], [2.5, -4, -1.5], 0.34, C.STEEL);
      [-2.4, 2.4].forEach(function (x) {
        b.rod([x, -4, -1.5], [x, -6.7, -1.2], 0.26, C.STEEL); b.rod([x, -6.6, -1.3], [x, -6.6, 1], 0.26, C.STEEL);
        b.rod([x, -5.2, -1.4], [x, -5.2, 0.9], 0.2, C.STEEL);
      });
      b.box(0, -6.75, 0, 4.7, 0.36, 2.1, o.col, { t: 'rbox' }); b.add('rbox', 0, -5.3, -1.3, 4.7, 2.1, 0.36, shade(o.col, -0.1));
      b.rod([-2.5, -5.2, 0.9], [2.5, -5.2, 0.9], 0.26, C.GOLD); b.rod([-1.9, -8.3, 1.3], [1.9, -8.3, 1.3], 0.24, C.STEEL);
      [-1.1, 1.1].forEach(function (x) { b.rod([x, -5.2, 0.9], [x, -8.3, 1.3], 0.16, C.STEEL); b.mark('seat', x, -6.4, 0); });
    });
  });
  prop('sledge', [2.5, 1.3, 5.7], 'winter vehicle wood small', { col: '#c98f4a', col2: '#e8433a' }, function (b, o) {
    [-1.1, 1.1].forEach(function (x) {
      b.rod([x, 0.14, -2.6], [x, 0.14, 2], 0.26, o.col2); b.rod([x, 0.14, 2], [x, 0.7, 2.8], 0.26, o.col2);
      b.rod([x, 0.7, 2.8], [x, 1.3, 2.7], 0.26, o.col2);
      [-2, 0, 1.6].forEach(function (z) { b.box(x, 0.2, z, 0.24, 0.8, 0.24, o.col); });
    });
    [-1.6, 1.3].forEach(function (z) { b.box(0, 0.8, z, 2.3, 0.2, 0.4, shade(o.col, -0.2)); });
    [-0.9, 0, 0.9].forEach(function (x) { b.box(x, 0.96, -0.2, 0.7, 0.2, 5.2, o.col); }); b.rod([-1.1, 1.24, 2.72], [1.1, 1.24, 2.72], 0.22, o.col);
    b.rope([-1.1, 1.3, 2.7], [1.1, 1.3, 2.7], 0.1, '#fff6e2', { sag: 0.7, n: 4 }); b.mark('seat', 0, 1.2, -0.4);
  });
  /* somebody has gone in for a hot chocolate */
  prop('skis', [4.4, 7.3, 3.2], 'winter sport small', { col: any('#e8433a', '#2f8fd0', '#ffb81f') }, function (b, o) {
    b.up('pk_mound', 0, 0, 0, 4.4, 0.9, 3.2, C.SNOW);
    [-1, 1].forEach(function (s) {
      b.push(s * 0.42, 0.2, s * 0.12 - 0.2, 0, 0, s * -0.07); b.box(0, 0, 0, 0.6, 6.4, 0.16, o.col); b.box(0, 2.6, 0, 0.7, 1.2, 0.3, C.INK);
      b.push(0, 6.4, 0, -0.5, 0, 0); b.up('pk_portal', 0, -0.06, 0, 0.6, 0.8, 0.16, o.col); b.pop(); b.pop();
      b.push(s * 1.4, 0.1, 0.5, 0, 0, s * -0.1); b.up('cyl', 0, 0, 0, 0.12, 4.8, 0.12, C.STEEL); b.up('cyl', 0, 4.4, 0, 0.26, 0.9, 0.26, C.INK);
      b.up('cyl', 0, 0.9, 0, 0.7, 0.1, 0.7, C.INK); b.pop();
    });
  });
  prop('coinTelescope', [2.4, 5.5, 4.3], 'beach park street small', { col: any('#2f7fa8', '#3f8f6a', '#c8503f') }, function (b, o) {
    b.up('cyl', 0, 0, 0, 2.2, 0.4, 2.2, C.STONE); b.up('pk_taper', 0, 0.3, 0, 1.3, 3.2, 1.3, shade(o.col, -0.15));
    b.box(0, 3.3, 0, 1, 0.8, 1, C.IRON);
    b.box(0, 0, -1.6, 1.9, 0.9, 1.2, '#c9ccd2'); b.push(0, 4.6, 0, -0.14, 0, 0); b.box(0, -0.85, 0, 2.3, 1.7, 2.5, o.col, { t: 'pk_plump' });
    [-0.56, 0.56].forEach(function (x) {
      b.add('cyl', x, 0.1, 1.5, 0.96, 1.1, 0.96, shade(o.col, -0.25), { r: [HALF, 0, 0] });
      b.add('cyl', x, 0.1, 1.56, 0.7, 1.1, 0.7, '#bfe6fb', { r: [HALF, 0, 0] });
      b.add('cyl', x * 0.8, 0.1, -1.4, 0.56, 0.6, 0.56, C.INK, { r: [HALF, 0, 0] });
    });
    b.box(1.1, -0.35, 0, 0.24, 0.7, 0.6, C.GOLD, { m: 'metal' }); b.pop();
  });
  prop('changingTent', [6.2, 11.6, 6.2], 'beach fair tent country story', { col: any('#e8433a', '#2f8fd0', '#42a04b', '#f28a2a') }, function (b, o) {
    var S = { dec: 'xm_parachute', dw: 1 };
    b.up('cyl', 0, 0, 0, 5, 6.4, 5, o.col, S); b.up('cyl', 0, 6, 0, 5.6, 0.8, 5.6, '#fff6e2'); b.up('cone', 0, 6.7, 0, 6.2, 3.4, 6.2, o.col, S);
    b.up('cyl', 0, 9.6, 0, 0.24, 2, 0.24, C.GOLD); b.add('tri', 0.8, 11.1, 0, 0.9, 1.5, 0.14, '#ffd23f', { r: [0, 0, -HALF] });
    b.up('pk_portal', 0, 0, 2.38, 1.9, 5, 0.3, '#3a2a30');
    [-1, 1].forEach(function (s) { b.add('box', s * 0.84, 2.5, 2.56, 0.6, 5, 0.14, shade(o.col, 0.35), { r: [0, s * 0.3, s * 0.07] }); });
  });
  prop('trampoline', [9.4, 2.6, 9.4], 'play garden sport bounce', { col: any('#2f8fd0', '#e8433a', '#42a04b') }, function (b, o) {
    each(6, function (i, a) { b.box(sin(a) * 4, 0, cos(a) * 4, 0.3, 2.3, 0.3, C.STEEL, { r: [0, a, 0] }); });
    b.up('cyl', 0, 2, 0, 7.4, 0.2, 7.4, C.INK); b.add('torus', 0, 2.3, 0, 9.4, 2.8, 9.4, o.col); b.up('cyl', 0, 2.16, 0, 4.2, 0.1, 4.2, '#3a4152');
    b.rod([3.2, 0.1, 3.6], [2.6, 2.4, 2.9], 0.2, C.STEEL); b.rod([4, 0.1, 2.9], [3.4, 2.4, 2.2], 0.2, C.STEEL);
    [0.8, 1.6].forEach(function (y) { var t = y / 2.3 * 0.6; b.rod([3.2 - t, y, 3.6 - t], [4 - t, y, 2.9 - t], 0.16, C.STEEL); });
    b.mark('top', 0, 2.3, 0);
  });
  prop('climbingFrame', [7.7, 4.7, 8.8], 'play park', { cols: ['#e8433a', '#ffd23f', '#2f8fd0'] }, function (b, o) {
    var ring = [[4.3, 0.13], [3.7, 2.6], [2.1, 4.6]];
    function c(i) { return o.cols[i % o.cols.length] || '#e8433a'; }
    function at(l, i) { var a = (i + (l % 2) * 0.5) / 6 * TAU; return [sin(a) * ring[l][0], ring[l][1], cos(a) * ring[l][0]]; }
    each(6, function (i) {
      b.rod(at(0, i), at(1, i), 0.26, c(0)); b.rod(at(0, i), at(1, i + 5), 0.26, c(0)); b.rod(at(1, i), at(2, i), 0.26, c(1));
      b.rod(at(1, i), at(2, i + 1), 0.26, c(1));
      b.rod(at(1, i), at(1, i + 1), 0.26, c(2)); b.rod(at(2, i), at(2, i + 1), 0.26, c(2));
    });
  });
  /* a tube you go down round a corner, one ring at a time */
  prop('tubeSlide', [9.1, 10.1, 7.4], 'play home park big', { cols: ['#ffb81f', '#e8433a', '#2f8fd0'] }, function (b, o) {
    var pts = [], n = 7;
    function on(p, q, t) { return [0, 1, 2].map(function (j) { return p[j] + (q[j] - p[j]) * t; }); }
    for (var i = 0; i <= n; i++) { var a = i / n * 2.7 - 0.3; pts.push([cos(a) * 3.4, 8.4 - i * 0.92, sin(a) * 3.4 - 1.4]); }
    for (i = 0; i < n; i++) b.rod(on(pts[i], pts[i + 1], -0.12), on(pts[i], pts[i + 1], 1.12), 3.2 - (i % 2) * 0.12, o.cols[i % o.cols.length]
        || '#e8433a');
    // the way in and the way out, each with a lip and a dark inside
    [[pts[0], pts[1], -0.12, -0.32], [pts[n], pts[n - 1], -0.12, -0.32]].forEach(function (q) {
      b.rod(on(q[0], q[1], q[2] + 0.1), on(q[0], q[1], q[3]), 3.4, '#ffffff', { t: 'pk_band' });
      b.rod(on(q[0], q[1], q[2]), on(q[0], q[1], q[2] - 0.05), 3, '#3a2a40');
    });
    [[pts[1], 0], [pts[4], 0]].forEach(function (q) { b.up('cyl', q[0][0], 0, q[0][2], 0.6, q[0][1], 0.6, C.STEEL); });
    b.mark('door', pts[n][0], 0, pts[n][2] - 1);
  });
  prop('ballPit', [12, 2.7, 12], 'play home party bounce', { cols: ['#e8433a', '#ffd23f', '#2f8fd0', '#42a04b', '#f47bb0'] }, function (b, o, r) {
    b.box(0, 0, 0, 11, 1.5, 11, '#2f6fb8');
    [[0, 5.4, 12, 1.2, '#ffb81f'], [0, -5.4, 12, 1.2, '#8a5bd0'], [5.4, 0, 1.2, 9.6, '#42a04b'],
        [-5.4, 0, 1.2, 9.6, '#ff7fae']].forEach(function (q) {
      b.box(q[0], 0, q[1], q[2], 2.6, q[3], q[4], { t: 'rbox' });
    });
    for (var i = 0; i < 40; i++) {
      var x = -4.1 + (i % 7) * 1.37 + r.range(-0.3, 0.3), z = -4.1 + Math.floor(i / 7) * 1.64 + r.range(-0.3, 0.3);
      b.add('pk_bead', x, 1.5 + r() * 0.5, z, 1.5, 1.5, 1.5, o.cols[(i * 3 + Math.floor(i / 7)) % o.cols.length] || '#e8433a');
    }
    b.mark('top', 0, 2.2, 0);
  });
  prop('softBlocks', [8.3, 8.6, 6], 'play home toy bounce', { cols: ['#e8433a', '#2f8fd0', '#ffd23f', '#42a04b', '#8a5bd0'] }, function (b, o) {
    function c(i) { return o.cols[i % o.cols.length] || '#e8433a'; }
    b.push(0, 0, -1.2); b.box(-2.5, 0, 0, 3.4, 3.4, 3.4, c(0), { t: 'rbox' }); b.up('pk_arch', 1.7, 0, 0, 4.8, 3.4, 3, c(1));
    b.up('pk_half', 1.8, 0, 2.9, 3, 1.5, 2.6, c(4));
    b.push(0, 3.4, 0, 0, 0.12, 0); b.box(0, 0, 0, 7, 1.3, 3, c(2), { t: 'rbox' }); b.pop();
    b.up('cyl', -1.9, 4.7, 0, 2.4, 2.6, 2.4, c(3)); b.up('pk_gable', 1.7, 4.7, 0, 3.6, 2.2, 3, c(0)); b.up('cone', -1.9, 7.3, 0, 2.4, 1.3, 2.4, c(1));
    b.pop();
  });

  // ---- sport and the fair
  prop('dugout', [12.6, 5.4, 4.3], 'sport park furniture', { col: any('#2f6fd4', '#e8433a', '#42a04b'), text: 'HOME' }, function (b, o) {
    b.box(0, 0, 0, 12.2, 0.4, 4.2, '#a5a9b2'); b.box(0, 0.4, -1.9, 12, 4.7, 0.3, o.col); b.box(0, 0.4, -1, 11.4, 0.7, 0.5, C.STEEL);
    [-5.9, 5.9].forEach(function (x) {
      b.box(x, 0.4, -0.2, 0.3, 4.7, 3.1, '#cfe8f6', { m: 'glass', a: 0.45 }); b.box(x, 0.4, 1.5, 0.4, 4.7, 0.36, C.STEEL);
    });
    b.push(0, 5.02, -0.1, 0.05, 0, 0); b.box(0, 0, 0, 12.6, 0.3, 4.3, shade(o.col, -0.15)); b.pop();
    b.sign(o.text, 0, 4, 1.8, 5, 1.05, 0.2, '#ffffff', shade(o.col, -0.2));
    each(5, function (i) {
      var x = -4.6 + i * 2.3; b.box(x, 1.1, -0.7, 1.7, 0.36, 1.5, '#f7f7f3', { t: 'rbox' });
      b.box(x, 1.3, -1.5, 1.7, 2, 0.5, '#f7f7f3', { t: 'rbox' }); b.mark('seat', x, 1.5, -0.6);
    });
    [3.6, 4.2].forEach(function (x) { b.up('cyl', x, 0.4, 1, 0.4, 0.9, 0.4, '#52b6ea'); b.up('cyl', x, 1.3, 1, 0.24, 0.2, 0.24, '#ffffff'); });
  });
  prop('cornerFlag', [2.5, 5.8, 1], 'sport small play lopsided', { col: any('#e8433a', '#ffb81f', '#2f8fd0') }, function (b, o) {
    b.up('hemi', 0, 0, 0, 1, 0.3, 1, '#ffffff'); b.up('cyl', 0, 0.1, 0, 0.2, 5.4, 0.2, '#ffffff'); b.up('sph', 0, 5.4, 0, 0.36, 0.36, 0.36, C.GOLD);
    b.mover('flag', 0, 4.6, 0, { swing: 0.2, rate: 0.7 }, function () { b.add('flag', 1, 0, 0, 1.9, 1.4, 0.4, o.col); });
  });
  prop('grandstand', [20.4, 13.5, 10.6], 'sport landmark big', { col: any('#2f6fd4', '#e8433a', '#42a04b'), crowd: 1 }, function (b, o, r) {
    var i, tops = ['#e8433a', '#ffd23f', '#2f8fd0', '#ffffff', '#42a04b', '#f47bb0'];
    for (i = 0; i < 5; i++) {
      b.box(0, 0, 4.4 - i * 1.9, 20 - i * 0.1, 1.2 + i * 1.4, 1.92, i % 2 ? '#a5a9b2' : '#b6bac3');
      b.box(0, 1.2 + i * 1.4, 4 - i * 1.9, 19, 0.5, 0.9, i % 2 ? '#ffffff' : o.col);
    }
    [-9.4, 0, 9.4].forEach(function (x) { b.box(x, 0, -4.7, 0.5, 12.8, 0.5, C.STEEL); b.rod([x, 10.4, -4.6], [x, 12.7, -0.6], 0.3, C.STEEL); });
    b.push(0, 12.8, -0.6, -0.06, 0, 0); b.box(0, 0, 0, 20.4, 0.4, 9.2, shade(o.col, -0.15)); b.box(0, -0.5, 4.5, 20.3, 0.8, 0.34, '#ffffff'); b.pop();
    if (o.crowd) for (i = 0; i < 18; i++) {
      var row = i % 5, x = -8.4 + Math.floor(i / 5) * 4.7 + row * 0.8 + r() * 0.8, y = 1.7 + row * 1.4, z = 4 - row * 1.9;
      b.box(x, y, z, 1, 1.4, 0.6, tops[(i * 5) % 6], { t: 'rbox' }); b.box(x, y + 1.36, z, 0.7, 0.7, 0.66, C.SKIN, { t: 'pk_soft' });
    }
  });
  prop('crowdBarrier', [7.4, 3.7, 1.6], 'sport street gate wall', { col: '#b8c0cc' }, function (b, o) {
    [0.7, 3.6].forEach(function (y) { b.rod([-3.6, y, 0], [3.6, y, 0], 0.24, o.col, { m: 'metal' }); });
    [-3.6, 3.6].forEach(function (x) {
      b.box(x, 0, 0, 0.24, 3.7, 0.24, o.col, { m: 'metal' }); b.box(x * 0.8, 0, 0, 0.3, 0.2, 1.6, o.col);
      b.box(x * 0.8, 0.1, 0, 0.2, 0.7, 0.2, o.col);
    });
    each(7, function (i) { b.box(-2.7 + i * 0.9, 0.7, 0, 0.14, 2.9, 0.14, o.col); });
  });
  prop('coconutShy', [10.8, 8.2, 5.8], 'fair play shop', { col: any('#e8433a', '#2f8fd0', '#42a04b'), text: 'COCONUT SHY' }, function (b, o) {
    var S = { dec: 'xm_parachute', dw: 1 };
    b.box(0, 0, -2.6, 10, 7.4, 0.3, o.col, S); b.box(0, 0, 2.3, 9.6, 2.2, 0.7, shade(o.col, -0.15)); b.box(0, 2.2, 2.3, 10, 0.24, 1.1, C.PALEWOOD);
    [-5, 5].forEach(function (x) {
      b.box(x, 0, -2.6, 0.4, 8, 0.5, C.PALEWOOD); b.box(x, 0, 2.2, 0.4, 7.3, 0.4, C.PALEWOOD); b.box(x, 0, -0.2, 0.16, 2.2, 4.6, shade(o.col, 0.4));
    });
    b.push(0, 7.7, -0.2, 0.14, 0, 0); b.box(0, -0.1, 0, 10.8, 0.26, 5.6, o.col, S); b.pop();
    b.sign(o.text, 0, 6.1, 2.5, 7.6, 1.3, 0.24, '#fff6e2', '#c8202c');
    each(5, function (i) {
      var x = -3.6 + i * 1.8, h = 2.7 + (i % 2) * 0.9; b.up('cyl', x, 0, -1.2, 0.3, h, 0.3, C.WOOD);
      b.up('pk_cup', x, h - 0.1, -1.2, 0.8, 0.4, 0.8, '#ffd23f');
      if (i !== 3) b.up('sph', x, h, -1.2, 1, 1.05, 1, '#7a4c2c');
    });
    b.up('sph', 2.4, 0, 0.2, 1, 1, 1.05, '#7a4c2c');                                                     // got one
    [[-1.4, 0], [-0.9, 0.3], [-0.5, -0.1]].forEach(function (q) { b.up('sph', q[0], 2.44, 2.3 + q[1], 0.5, 0.5, 0.5, '#e8d2a0'); });
  });
  /* the guard is on his break, and has left his hat */
  prop('sentryBox', [4.2, 10.2, 4.2], 'castle street story', { col: any('#e8433a', '#2f6fd4'), hat: 1 }, function (b, o) {
    var S = { dec: 'candy', dw: 1 };
    b.box(0, 0, 0, 3.8, 0.4, 3.8, C.STONE); b.box(0, 0.4, -1.5, 3.4, 7, 0.3, o.col, S); b.up('pk_arch', 0, 0.4, 1.5, 3.5, 7, 0.3, '#fff6e2');
    [-1.55, 1.55].forEach(function (x) { b.box(x, 0.4, 0, 0.3, 7, 2.9, o.col, S); });
    b.box(0, 7.4, 0, 3.9, 0.4, 3.9, C.GOLD); b.up('pk_pyr', 0, 7.7, 0, 4.2, 2, 4.2, shade(o.col, -0.25));
    b.up('sph', 0, 9.5, 0, 0.7, 0.7, 0.7, C.GOLD);
    if (o.hat) { b.up('pk_pill', 0, 0.4, 0.3, 1.5, 1.7, 1.5, C.INK); b.up('cyl', 0, 0.5, 0.3, 1.56, 0.16, 1.56, C.GOLD); }
  });
  prop('outhouse', [5, 8.9, 5.3], 'frontier country building small', { col: '#a8703e', roof: '#5a4a44' }, function (b, o) {
    b.box(0, 0, 0, 4.6, 0.5, 4.4, C.STONE); b.box(0, 0.5, 0, 4, 6.6, 4, o.col, { dec: 'ea24_barnboards', dw: 1 });
    pitched(b, 7.1, 4, 1.4, 4, o.col, o.roof, { over: 0.4, rows: 1, t: 0.3 });
    b.box(0, 0.6, 2, 2.9, 5.9, 0.2, shade(o.col, -0.3)); b.box(0, 0.7, 2.08, 2.5, 5.6, 0.2, shade(o.col, 0.15), { dec: 'planks' });
    b.add('crescent', 0, 5.3, 2.2, 0.9, 1, 0.1, '#2a2230'); b.add('sph', 0.9, 3.2, 2.26, 0.26, 0.26, 0.26, C.IRON);
    b.box(0, 0, 2.4, 2.8, 0.44, 0.8, C.STONE);
  });

  // ---- in the city, at the station, at the docks
  prop('revolvingDoor', [9, 9.4, 9.1], 'building city gate travel', { col: C.BRASS, text: 'HOTEL', lit: 1 }, function (b, o) {
    var G = { m: 'glass', a: 0.4 };
    b.up('cyl', 0, 0, 0, 9, 0.3, 9, '#8a8f9a'); b.up('cyl', 0, 8, 0, 9, 1.2, 9, shade(o.col, -0.15));
    b.up('cyl', 0, 9.1, 0, 8.4, 0.3, 8.4, shade(o.col, 0.2));
    b.sign(o.text, 0, 8.15, 4.4, 4.4, 0.9, 0.4, '#2a2230', '#ffe27a', { glow: o.lit ? 0.7 : 0 });
    [-1, 1].forEach(function (s) {
      [-0.58, 0, 0.58].forEach(function (t) {
        b.push(cos(t) * 4.1 * s, 0.3, sin(t) * 4.1, 0, s * HALF - t * s, 0); b.box(0, 0, 0, 2.4, 7.7, 0.14, '#cfe8f6', G); b.pop();
      });
      [-0.88, 0.88].forEach(function (t) { b.up('cyl', cos(t) * 4.1 * s, 0.3, sin(t) * 4.1, 0.4, 7.7, 0.4, o.col, { m: 'metal' }); });
    });
    b.mover('door', 0, 0.3, 0, { spin: 0.6 }, function () {
      b.up('cyl', 0, 0, 0, 0.5, 7.7, 0.5, o.col, { m: 'metal' });
      [0, HALF].forEach(function (a) {
        b.push(0, 0, 0, 0, a, 0); b.box(0, 0.1, 0, 7.4, 7.4, 0.12, '#cfe8f6', G); b.box(0, 3, 0, 7.2, 0.24, 0.5, o.col, { m: 'metal' });
        [-3.6, 3.6].forEach(function (x) { b.box(x, 0.04, 0, 0.24, 7.6, 0.24, o.col, { m: 'metal' }); }); b.pop();
      });
    });
    b.mark('door', 0, 0, 5.4);
  });
  prop('ticketBarrier', [7.3, 3.6, 4.5], 'rail travel gate', { col: '#3a4152', open: 0 }, function (b, o) {
    [-3.1, 0, 3.1].forEach(function (x, i) {
      b.box(x, 0, 0, 1, 3.4, 4.4, o.col, { t: 'rbox' }); b.box(x, 3.3, 0, 1.1, 0.24, 4.5, C.STEEL, { m: 'metal' });
      b.up('cyl', x, 3.48, 1.3, 0.8, 0.16, 0.8, '#ffd23f');
      b.box(x, 1.9, 2.16, 0.7, 0.7, 0.16, i < 2 ? '#5ae08a' : '#ff5a4a', { glow: 0.9 });
    });
    [-1.55, 1.55].forEach(function (x) {
      [-1, 1].forEach(function (s) {
        b.push(x + s * 1.08, 0.8, 0, 0, o.open ? s * -1.3 : 0, 0); b.box(-s * 0.5, 0, 0, 1.04, 2.6, 0.18, '#ff9a4a', { m: 'glass', a: 0.8 }); b.pop();
      });
    });
  });
  prop('scannerArch', [5.9, 9.4, 2.6], 'airport travel gate', { col: '#d5dae2', lit: 1 }, function (b, o) {
    [-2.5, 2.5].forEach(function (x) {
      b.box(x, 0, 0, 0.9, 8.6, 2.4, o.col, { t: 'rbox' });
      each(5, function (i) { b.box(x, 1.2 + i * 1.4, 1.14, 0.3, 0.8, 0.16, i > 3 ? '#ff5a4a' : '#5ae08a', { glow: o.lit ? 0.9 : 0 }); });
    });
    b.box(0, 7.9, 0, 5.9, 1.5, 2.5, shade(o.col, -0.12), { t: 'rbox' });
    b.sign('PLEASE WALK, NOT DANCE', 0, 8.15, 1.24, 4.4, 1, 0.16, '#2a303c', '#7ae0a0', { glow: o.lit ? 0.7 : 0 });
    b.box(0, 0, 0, 4.4, 0.12, 2.4, C.IRON); b.mark('door', 0, 0.1, 0);
  });
  /* letters go up it with a thup */
  prop('tubePost', [3.8, 13.1, 3.2], 'story industry museum', { col: C.BRASS }, function (b, o) {
    b.box(0, 0, 0, 3.6, 3.4, 3, '#6a4632'); b.box(0, 3.4, 0, 3.8, 0.3, 3.2, o.col); b.box(0, 0.6, 1.44, 2.5, 2, 0.2, '#4a3020');
    b.box(0, 1.9, 1.54, 1.5, 0.3, 0.2, o.col);
    b.up('pk_taper', 0, 3.7, 0, 2.1, 0.9, 2.1, o.col, { m: 'metal' }); b.up('cyl', 0, 4.4, 0, 1.3, 8.3, 1.3, '#d8f0fa', { m: 'glass', a: 0.4 });
    [6.6, 9.4].forEach(function (y) { b.up('cyl', 0, y, 0, 1.5, 0.4, 1.5, o.col, { m: 'metal' }); });
    b.up('cyl', 0, 12.4, 0, 1.8, 0.7, 1.8, o.col, { m: 'metal' });
    b.mover('capsule', 0, 8.4, 0, { bob: 2.4, rate: 0.25 }, function () {
      b.add('pk_pill', 0, 0, 0, 0.9, 1.8, 0.9, '#e8433a'); b.add('cyl', 0, 0, 0, 0.98, 0.5, 0.98, '#ffe9a6');
    });
    b.mark('top', 0, 3.7, 1.2);
  });
  prop('siren', [3.8, 11.1, 3.8], 'rescue street city', { col: '#ffc21f', lit: 1 }, function (b, o) {
    b.up('cyl', 0, 0, 0, 1.4, 0.4, 1.4, C.STONE); b.up('cyl', 0, 0.3, 0, 0.5, 9.2, 0.5, C.STEEL); b.box(0, 8.9, 0, 1, 1.2, 1, C.IRON);
    each(4, function (i, a) {
      b.push(0, 9.5, 0, 0, a, 0); b.add('cone', 0, 0, 1.06, 1.9, 1.6, 1.9, o.col, { r: [-HALF, 0, 0] });
      b.add('cyl', 0, 0, 1.88, 1.5, 0.08, 1.5, C.INK, { r: [HALF, 0, 0] }); b.pop();
    });
    b.up('cyl', 0, 10, 0, 0.9, 0.3, 0.9, C.IRON); b.up('hemi', 0, 10.3, 0, 0.8, 0.8, 0.8, '#ff4a3a', { glow: o.lit ? 1 : 0.1 });
    b.mark('light', 0, 10.6, 0, { col: '#ff4a3a' });
  });
  prop('satelliteDish', [3.4, 5.1, 2.9], 'roof home city small', { col: '#e4e8ee' }, function (b, o) {
    b.push(0, 0, -0.6); b.box(0, 0, 0, 1.6, 0.3, 1.6, C.IRON); b.up('cyl', 0, 0.2, 0, 0.3, 2.5, 0.3, C.STEEL);
    b.mover('dish', 0, 2.7, 0, { swing: 0.4, rate: 0.1 }, function () {
      b.add('box', 0, 0, 0, 0.6, 0.6, 0.6, C.IRON); b.push(0, 0.6, 0.1, 0.95, 0, 0); b.up('bowl', 0, -0.2, 0, 3.4, 1.1, 3.4, o.col);
      b.rod([0, 0.2, 1.4], [0, 2, 0.1], 0.14, C.STEEL); b.add('box', 0, 2, 0.05, 0.5, 0.6, 0.5, C.INK); b.pop();
    });
    b.pop();
  });
  prop('skip', [10, 6.5, 5.4], 'street work industry box', { col: '#ffc21f', load: 1 }, function (b, o) {
    b.up('pk_trap', 0, 0, 0, 9.8, 3.6, 5.2, o.col, { r: [PI, 0, 0] }); b.box(0, 3.4, 0, 10, 0.4, 5.4, shade(o.col, -0.15));
    b.box(0, 3.5, 0, 9.2, 0.36, 4.6, '#5a4a42');
    [-2.6, 0, 2.6].forEach(function (x) { b.rod([x, 0.3, 1.96], [x, 3.5, 2.6], 0.3, shade(o.col, -0.15), { t: 'box' }); });
    if (o.load) {
      b.up('pk_mound', 0.6, 3.6, 0, 7.6, 1.5, 4, '#8a7a6a'); b.rod([-3.6, 3.5, 0.6], [-1.6, 6, -0.6], 0.7, C.PALEWOOD, { t: 'box', d: 0.2 });
      b.rod([-2.4, 3.6, -1], [0.4, 5.9, 0.8], 0.6, C.WOOD, { t: 'box', d: 0.2 });
      b.add('pk_dough', 2.6, 4.7, 0.5, 2.2, 1.9, 2.2, C.TYRE, { r: [0.5, 0, 0.3] });
      b.put('teddy', 0.7, 4.7, 0.9, { k: 0.14, yaw: 0.3 });
    }
    b.mark('top', 0, 3.8, 0);
  });
  prop('mattress', [5, 1.3, 8.1], 'home bounce furniture', { col: '#f4efe6', col2: any('#8fb8e8', '#f4a8c0', '#a8d8a0'), stand: 0 }, function (b, o) {
    if (o.stand) b.push(0, 4, 0, -HALF + 0.08, 0, 0); else b.push(0, 0, 0);
    b.box(0, 0.1, 0, 4.9, 1.2, 8, o.col, { t: 'rbox', dec: 'xm_quilted', dw: 1 });
    [0.06, 1.1].forEach(function (y) { b.box(0, y, 0, 5, 0.24, 8.1, o.col2, { t: 'rbox' }); });
    [-1, 1].forEach(function (x) { [-2, 0, 2].forEach(function (z) { b.up('cyl', x, 1.26, z, 0.4, 0.14, 0.4, o.col2); }); }); b.pop();
  });
  prop('shipsWheel', [5.6, 7, 2.7], 'sea pirate boat wood', { col: '#9a5a2e' }, function (b, o) {
    b.box(0, 0, -0.5, 2.4, 0.4, 2, C.DARKWOOD); b.up('pk_taper', 0, 0.3, -0.5, 1.8, 4.6, 1.6, o.col);
    b.up('cyl', 0, 4.8, -0.5, 1.7, 0.4, 1.7, C.BRASS, { m: 'metal' });
    b.up('hemi', 0, 5.1, -0.5, 1.4, 0.8, 1.4, '#cfe8f6', { m: 'glass', a: 0.5 }); b.rod([0, 4.2, -0.4], [0, 4.2, 1.1], 0.4, C.IRON);
    b.mover('wheel', 0, 4.2, 0.9, { swing: 0.7, rate: 0.1, axis: 'z' }, function () {
      b.add('pk_spoked', 0, 0, 0, 4.2, 0.4, 4.2, o.col, { r: [HALF, 0, 0] });
      b.add('cyl', 0, 0, 0, 0.9, 0.6, 0.9, C.GOLD, { r: [HALF, 0, 0], m: 'metal' });
      each(8, function (i, a) { b.rod([cos(a) * 1.9, sin(a) * 1.9, 0], [cos(a) * 2.8, sin(a) * 2.8, 0], 0.28, shade(o.col, 0.2)); });
    });
  });
  prop('porthole', [4.4, 4.3, 0.8], 'sea boat window wall small', { col: C.BRASS, cat: 1, lit: 0 }, function (b, o) {
    b.push(0, 2.2, 0); b.add('cyl', 0, 0, 0, 4.4, 0.5, 4.4, o.col, { r: [HALF, 0, 0], m: 'metal' });
    b.add('cyl', 0, 0, 0, 3.3, 0.62, 3.3, o.lit ? C.WIN : '#7fc4ea', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0 });
    if (o.cat) {
      b.add('cyl', 0, -0.5, 0.2, 1.7, 0.4, 1.5, '#e8924a', { r: [HALF, 0, 0] });
      [-1, 1].forEach(function (s) {
        b.add('tri', s * 0.52, 0.34, 0.2, 0.6, 0.6, 0.36, '#e8924a', { r: [0, 0, s * -0.25] });
        b.add('sph', s * 0.32, -0.36, 0.4, 0.2, 0.28, 0.1, C.INK);
        b.add('box', s * 0.62, -0.72, 0.42, 0.6, 0.05, 0.05, '#fff6e2', { r: [0, 0, s * 0.15] });
      });
      b.add('sph', 0, -0.64, 0.42, 0.2, 0.14, 0.1, '#ff8fa8');
    }
    else {
      b.push(0, -0.1, 0, 0, 0, PI); b.up('pk_half', 0, 0, 0, 3.1, 1.55, 0.7, '#2f7fa8'); b.pop();
      b.add('pk_wave', 0, 0.06, 0, 2.9, 0.5, 0.78, '#bfe6fb');
    }
    each(8, function (i, a) {
      b.add('cyl', cos(a + 0.4) * 1.92, sin(a + 0.4) * 1.92, 0.26, 0.3, 0.16, 0.3, shade(o.col, -0.3), { r: [HALF, 0, 0] });
    });
    b.pop();
  });
  prop('dryingRack', [9, 6.1, 3.1], 'sea harbour food country', { n: 6 }, function (b, o, r) {
    var n = PK.clamp(Math.round(o.n) || 6, 1, 9);
    [-4, 4].forEach(function (x) { [-1, 1].forEach(function (s) { b.rod([x, 0, s * 1.4], [x, 6, s * -0.1], 0.3, C.PALEWOOD); }); });
    b.rod([-4.5, 5.6, 0], [4.5, 5.6, 0], 0.26, C.PALEWOOD);
    each(n, function (i) {
      var x = -3.3 + (i + 0.5) * 6.6 / n; b.rod([x, 5.6, 0], [x, 4.8, 0], 0.1, '#fff6e2');
      b.add('pk_fish', x, 3.7, 0, 2.5, 1.2, 0.36, r.pick(['#9fb4c8', '#8aa4bc', '#c8b48a']), { r: [0, 0, -HALF] });
      b.add('sph', x + 0.12, 2.75, 0.16, 0.18, 0.18, 0.1, C.INK);
    });
  });
  prop('lifeboat', [5.9, 6.4, 15], 'sea boat rescue', { col: '#f28a2a', text: 'NOT YET', cover: 0 }, function (b, o) {
    hull(b, 5.8, 3.6, 15, o.col, C.PALEWOOD, { at: 0.6 });
    [-4, -1.4, 1.2, 3.8].forEach(function (z) { b.box(0, 2.1, z, 4.6 - (z > 3 ? 1.2 : 0), 0.5, 0.9, C.WOOD); });
    [-1, 1].forEach(function (s) {
      b.rod([s * 2.86, 2, -5.4], [s * 2.86, 2, 0.6], 0.2, '#fff6e2'); b.rod([s * 1, 2.68, -4], [s * 1.6, 2.68, 3.8], 0.2, C.PALEWOOD);
      b.push(s * 2.7, 0.9, -2.4, 0, s * HALF, 0); b.sign(o.text, 0, 0, 0.06, 3.4, 0.9, 0.2, '#ffffff', '#2a3a66'); b.pop();
    });
    if (o.cover) b.up('pk_half', 0, 2.7, -1.4, 5.2, 2.4, 10, '#f7f3e6');
    else { b.up('cyl', 0, 2.2, 5, 0.3, 4.2, 0.3, C.PALEWOOD); b.add('flag', 0.9, 5.6, 5, 1.7, 1.2, 0.3, '#ffffff'); }
    b.put('lifebelt', 0, 2.2, -5.8, { k: 0.6 }); b.mark('seat', 0, 2.6, 1.2);
  });
  prop('motorbike', [3.7, 4.4, 8.4], 'vehicle street fast', { col: any('#e8433a', '#2f6fd4', '#2a303c', '#ffb81f'), lit: 0 }, function (b, o) {
    [-2.8, 2.8].forEach(function (z) { b.wheel(0, 1.4, z, 2.8, 0.7, { hub: '#c5cad3' }); });
    b.rod([0, 1.4, -2.8], [0, 1.5, 0.6], 0.5, C.IRON); b.box(0, 1, 0, 1.4, 1.6, 2, '#8a909c', { m: 'metal' });
    [1.4, 1.9].forEach(function (y) { b.box(0, y, 0, 1.6, 0.16, 1.7, '#c5cad3', { m: 'metal' }); });
    b.box(0, 2.5, 0.7, 1.3, 1.2, 2.4, o.col, { t: 'pk_plump' }); b.box(0, 2.6, -1.4, 1.1, 0.5, 2.6, '#3a2a28', { t: 'rbox' });
    b.rod([0, 2.7, -2.4], [0, 3.4, -3.4], 0.9, o.col, { t: 'rbox', d: 0.3 });
    [-0.46, 0.46].forEach(function (x) { b.rod([x, 1.4, 2.8], [x, 4.26, 1.24], 0.22, '#c5cad3', { m: 'metal' }); });
    b.add('pk_plump', 0, 2.95, 2.8, 0.9, 0.36, 2, o.col);
    b.rod([-1.6, 4.2, 1.2], [1.6, 4.2, 1.2], 0.22, '#c5cad3');
    [-1.6, 1.6].forEach(function (x) { b.rod([x * 0.75, 4.2, 1.2], [x * 1.1, 4.1, 0.9], 0.36, C.INK); });
    b.add('sph', 0, 3.6, 2.1, 1.1, 1.1, 1, '#c5cad3', { m: 'metal' });
    b.add('cyl', 0, 3.6, 2.54, 0.84, 0.2, 0.84, '#fff6d0', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0.2 });
    b.rod([0.75, 0.9, 0.6], [0.75, 0.8, -3.4], 0.4, '#c5cad3', { m: 'metal' });
    b.box(0, 3.3, -3.4, 0.7, 0.3, 0.16, '#ff4a3a', { glow: o.lit ? 1 : 0.2 }); b.mark('seat', 0, 3.1, -1);
  });
  prop('monsterTruck', [9.4, 9.8, 13.2], 'vehicle fair landmark big', { col: any('#8a3ad0', '#42a04b', '#e8433a'), text: 'GRUMPY', lit: 0 },
      function (b, o) {
    [-1, 1].forEach(function (s) {
      [-4, 4].forEach(function (z) {
        b.wheel(s * 3.4, 2.6, z, 5.2, 2.4, { hub: '#ffd23f' }); b.rod([s * 1.4, 2.8, z], [s * 1.9, 5.2, z * 0.8], 0.4, '#ffd23f');
      });
    });
    [-4, 4].forEach(function (z) { b.rod([-3, 2.6, z], [3, 2.6, z], 0.7, C.IRON); }); b.box(0, 4.4, 0, 3.6, 0.8, 11, C.IRON);
    b.box(0, 5, 0, 5.4, 2.2, 12.4, o.col, { t: 'pk_plump' }); b.up('pk_trap', 0, 7, 0.4, 5, 2.4, 4.8, shade(o.col, -0.1));
    b.up('pk_trap', 0, 7.2, 0.4, 5.06, 1.8, 4.4, '#8ab8d8'); b.box(0, 9.24, 0.4, 3.8, 0.2, 3.6, o.col);
    b.box(0, 6.9, -4, 4.4, 0.4, 3.6, C.INK); b.rod([-2.2, 7, -1.8], [-2.2, 9.2, -1.8], 0.3, '#ffd23f');
    b.rod([2.2, 7, -1.8], [2.2, 9.2, -1.8], 0.3, '#ffd23f'); b.rod([-2.3, 9.2, -1.8], [2.3, 9.2, -1.8], 0.3, '#ffd23f');
    [-1.5, -0.5, 0.5, 1.5].forEach(function (x) {
      b.add('cyl', x, 9.5, -1.7, 0.7, 0.4, 0.7, '#fff6d0', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0.2 });
    });
    [-1, 1].forEach(function (s) {
      b.push(s * 2.7, 5.4, -0.2, 0, s * HALF, 0); b.sign(o.text, 0, 0.1, 0, 5, 1.2, 0.12, o.col, '#ffd23f'); b.pop();
      b.add('cyl', s * 1.9, 6, 6.1, 1, 0.3, 1, '#fff6d0', { r: [HALF, 0, 0], glow: o.lit ? 1 : 0.2 });
      b.add('box', s * 1.9, 6.7, 6.2, 1.5, 0.3, 0.3, C.INK, { r: [0, 0, s * 0.35] });
    });
    // teeth
    b.box(0, 5, 6.1, 2.6, 0.8, 0.3, C.INK);
    each(4, function (i) { b.add('tri', -0.96 + i * 0.64, 5.56, 6.28, 0.5, 0.44, 0.12, '#ffffff', { r: [0, 0, PI] }); }); b.mark('seat', 0, 7.6, 0.4);
  });
  prop('golfBuggy', [5.5, 7.1, 8.4], 'vehicle park sport small', { col: any('#ffffff', '#8fd8c0', '#ffd76a') }, function (b, o) {
    b.wheels(2.3, 2.9, 1.8, 0.7); b.box(0, 0.8, 0, 4.6, 0.6, 8.4, C.IRON); b.box(0, 1.2, 3.1, 4.6, 1.7, 2.2, o.col, { t: 'pk_plump' });
    b.box(0, 1.2, -2.2, 4.8, 1.6, 3.8, o.col, { t: 'pk_plump' });
    b.box(0, 2.6, -0.9, 4.2, 0.5, 1.8, '#c98f5a', { t: 'rbox' }); b.box(0, 3, -1.9, 4.2, 1.6, 0.4, '#c98f5a', { t: 'rbox' });
    [[-2, 2.4], [2, 2.4], [-2, -3], [2, -3]].forEach(function (q) { b.rod([q[0], 2.2, q[1]], [q[0], 6.8, q[1] * 0.8], 0.2, '#ffffff'); });
    b.box(0, 6.7, -0.3, 5.2, 0.4, 6.6, o.col, { t: 'rbox' });
    b.rod([-1, 2.6, 2.1], [-1, 3.8, 1.2], 0.2, C.IRON); b.add('torus', -1, 3.9, 1.1, 1.4, 1, 1.4, C.INK, { r: [1, 0, 0] });
    [-1.5, 1.5].forEach(function (x) { b.add('cyl', x, 2.1, 4.14, 0.6, 0.2, 0.6, '#fff6d0', { r: [HALF, 0, 0], glow: 0.2 }); });
    [-0.9, 0.9].forEach(function (x, i) {
      b.up('pk_taper', x, 2.6, -3.4, 1.1, 2.4, 1.1, i ? '#e8433a' : '#2f6fd4', { r: [PI, 0, 0] });
      [-0.2, 0.2].forEach(function (q) { b.rod([x + q, 4.6, -3.4], [x + q * 1.6, 6, -3.4 + q], 0.16, C.STEEL); });
    });
    b.mark('seat', 0, 3.1, -0.7);
  });
  prop('hangGlider', [13, 4.9, 6.1], 'air sky sport vehicle', { col: any('#ff7a4a', '#ffd23f', '#52b6ea', '#8a5bd0'), col2: '#ffffff' },
      function (b, o) {
    b.add('tri', 0, 4.1, 0, 13, 5.6, 0.16, o.col, { r: [HALF, 0, 0] }); b.add('tri', 0, 4.12, 0.5, 6.6, 3.4, 0.24, o.col2, { r: [HALF, 0, 0] });
    b.rod([0, 4, 2.9], [0, 4, -2.8], 0.2, C.STEEL);
    b.rod([0, 4, 0.4], [0, 4.95, 0.4], 0.14, C.STEEL);
    [-1, 1].forEach(function (s) {
      b.rod([0, 4, 0.4], [s * 1.5, 0.12, 0.9], 0.16, C.STEEL); b.rod([0, 4.9, 0.4], [s * 5.4, 4.16, -2], 0.06, C.STEEL);
    });
    b.rod([-1.6, 0.1, 0.9], [1.6, 0.1, 0.9], 0.2, C.INK); b.add('pk_pill', 0, 1.7, -0.9, 1, 4.6, 1, '#3a4152', { r: [HALF - 0.1, 0, 0] });
    b.rod([0, 4, -0.7], [0, 2.1, -0.7], 0.12, C.INK); b.mark('seat', 0, 1.7, -0.4);
  });

  // ---- down the garden
  prop('wigwam', [4.2, 8.4, 4.1], 'garden farm plant vegetable', {}, function (b, o, r) {
    b.up('cyl', 0, 0, 0, 4.2, 0.3, 4.2, '#7a5236');
    each(6, function (i, a) {
      b.rod([sin(a) * 1.7, 0, cos(a) * 1.7], [sin(a) * -0.24, 8.4, cos(a) * -0.24], 0.16, C.PALEWOOD);
      [0.16, 0.4, 0.64].forEach(function (t, n) {
        var q = 1.72 * (1 - t * 1.14);
        b.add('sph', sin(a + n * 0.12) * q, t * 8.2 + r() * 0.4, cos(a + n * 0.12) * q, 1.3 - n * 0.2, 1.2, 1.3 - n * 0.2, n % 2 ? '#57b562'
            : '#3f9a4a');
      });
      if (i % 2) b.add('sph', sin(a) * 0.8, 4.4, cos(a) * 0.8, 0.44, 0.44, 0.44, '#ff5a4a');
      else b.add('pk_pill', sin(a) * 1.2, 2.7, cos(a) * 1.2, 0.26, 1.4, 0.26, '#8fca45');
    });
    b.add('cyl', 0, 7.6, 0, 0.7, 0.2, 0.7, '#caa56a');
  });
  prop('compostHeap', [5.8, 4.9, 5.2], 'garden farm', { col: '#8a6a4a' }, function (b, o) {
    [[-2.7, -2.4], [2.7, -2.4], [-2.7, 2.4], [2.7, 2.4]].forEach(function (q) { b.box(q[0], 0, q[1], 0.4, 3.9, 0.4, shade(o.col, -0.25)); });
    [0.3, 1.4, 2.5].forEach(function (y) {
      b.box(0, y, -2.42, 5.3, 0.8, 0.2, o.col); [-2.72, 2.72].forEach(function (x) { b.box(x, y, 0, 0.2, 0.8, 4.6, o.col); });
    });
    b.box(0, 0.3, 2.42, 5.3, 0.8, 0.2, o.col); b.box(0, 0, 0, 5.2, 2.2, 4.5, '#5a4030'); b.up('pk_mound', 0, 2, 0, 5.2, 2.4, 4.5, '#6a4c34');
    b.add('pk_banana', -1.2, 3.2, 1.2, 1.5, 0.7, 0.3, '#ffd23f', { r: [-0.6, 0.4, 0.3] }); b.add('sph', 1.2, 3.1, 1.1, 0.9, 0.8, 0.9, '#e8433a');
    b.add('hemi', 0.2, 3.6, 1, 0.7, 0.4, 0.7, '#fff6e2', { r: [2.6, 0, 0.3] });
    b.add('pk_leaf', 1.5, 3.3, 0.4, 0.8, 1.4, 0.3, '#57b562', { r: [-0.9, 0.5, 0] }); b.rod([-0.6, 4, -0.4], [-1.4, 4.8, -1.4], 0.16, C.WOOD);
    b.mark('steam', 0, 4.6, 0);
  });
  prop('waterButt', [3.6, 5.2, 4], 'garden farm water small', { col: '#3f7a5a' }, function (b, o) {
    [-0.8, 0.8].forEach(function (x) { b.box(x, 0, 0, 1, 0.8, 3, '#b9b4aa'); }); b.up('cask', 0, 0.8, 0, 3.6, 4, 3.6, o.col);
    [1.5, 3.7].forEach(function (y) { b.up('cyl', 0, y, 0, 3.46, 0.3, 3.46, shade(o.col, -0.3)); });
    b.up('cyl', 0, 4.7, 0, 3.2, 0.3, 3.2, shade(o.col, 0.2)); b.up('cyl', 0, 4.9, 0, 0.8, 0.3, 0.8, shade(o.col, -0.3));
    b.rod([0, 1.3, 1.4], [0, 1.3, 2.2], 0.36, C.BRASS); b.box(0, 1.4, 2.05, 0.7, 0.2, 0.2, '#e8433a');
    b.add('teardrop', 0, 0.98, 2.1, 0.24, 0.4, 0.24, '#7fd0ff'); b.mark('water', 0, 1, 2.2);
  });
  prop('hangingBasket', [3.8, 5.4, 3.7], 'garden hang plant street small', { cols: ['#ff7fae', '#ffd23f', '#b58cff', '#ffffff'] },
      function (b, o, r) {
    each(3, function (i, a) { b.rod([0, -0.1, 0], [sin(a) * 1.4, -3, cos(a) * 1.4], 0.08, C.IRON); }); b.up('sph', 0, -0.3, 0, 0.3, 0.3, 0.3, C.IRON);
    b.add('hemi', 0, -3.7, 0, 3, 1.5, 3, '#7a5236', { r: [PI, 0, 0] }); b.add('sph', 0, -2.9, 0, 3.2, 1.2, 3.2, '#4a9a4a');
    each(7, function (i, a) {
      b.add('pk_daisy', sin(a) * 1.36, -2.62 + r() * 0.1, cos(a) * 1.36, 1, 1, 0.34, o.cols[i % o.cols.length] || '#ff7fae', { r: [-0.9, a, 0] });
    });
    each(5, function (i, a) {
      b.push(sin(a + 0.4) * 1.4, -3, cos(a + 0.4) * 1.4, PI - 0.16, a + 0.4, 0); b.up('pk_leaf', 0, 0, 0, 0.8, 1.7 + r() * 0.7, 0.3, '#57b562');
      b.pop();
    });
  });
})(typeof window !== 'undefined' ? window : globalThis);
