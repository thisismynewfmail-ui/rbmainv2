/* Set kit, part two: towns and cities, the frontier, industry and the
   railways.  Every building faces +z in its own frame (its front), stands
   on y = 0 and is centred on x; ``k`` scales it.  Windows light up at night
   (``lit``), so a city in the backdrop reads as a skyline of lit windows. */
(function (global) {
  'use strict';
  var K = global.SetKit, shade = K.shade, pick = K.pick, C = K.C;

  function windows(B, w, y0, floors, perFloor, h, z, lit, r, colLit, colDark) {
    for (var f = 0; f < floors; f++) {
      for (var i = 0; i < perFloor; i++) {
        var px = -w / 2 + (i + 0.5) * w / perFloor;
        var on = lit && r() < lit;
        B.box(px, y0 + f * h + h * 0.25, z, (w / perFloor) * 0.55, h * 0.5, 0.3, on ? (colLit || C.WIN) : (colDark || C.GLASS),
              on ? { m: 'neon', glow: 0.2 } : null);
      }
    }
  }
  K.windows = windows;

  /* a terrace house / shop: a body, a door, windows, a cornice, a roof */
  K.townhouse = function (B, x, y, z, yaw, k, r, o) {
    o = o || {};
    var w = o.w || 9, fl = o.floors || 2, fh = 4.4, d = o.d || 9, wall = o.wall || pick(r, ['#b5654a', '#c9a27a', '#8a9aa8', '#a85a6a', '#6a8a6a', '#d8c8a0']);
    B.at(x, y, z, yaw, k);
    var H = fl * fh + 1;
    B.box(0, 0, -d / 2, w, H, d, wall);
    B.box(0, 0, 0.12, w + 0.3, 0.6, 0.4, shade(wall, -0.35), { st: 1 });
    windows(B, w, 1.2, fl, o.cols || 3, fh, 0.08, o.lit, r);
    B.box(w * 0.3, 0.6, 0.1, 1.8, 3.2, 0.3, o.door || shade(wall, -0.45));
    B.box(0, H, 0.15, w + 0.6, 0.6, 0.8, shade(wall, 0.3));
    if (o.roof === 'flat') return H;
    var roofCol = o.roofCol || pick(r, ['#5a3a30', '#3a4250', '#6a3a2a', '#4a4a52']);
    B.add('wedge', 0, H + 2.2, -d * 0.25, w + 0.6, 4.4, d * 0.5, roofCol);
    B.add('wedge', 0, H + 2.2, -d * 0.75, w + 0.6, 4.4, d * 0.5, roofCol, { r: [0, Math.PI, 0] });
    if (r() < 0.5) B.box(w * 0.25, H + 1, -d * 0.6, 1.2, 4, 1.2, '#6e3b2c');
    return H;
  };
  /* a city block: a tall body with rows of windows, a crown */
  K.tower = function (B, x, y, z, yaw, k, r, o) {
    o = o || {};
    var w = o.w || (12 + r() * 8), d = o.d || (12 + r() * 6), h = o.h || (30 + r() * 40);
    var wall = o.wall || pick(r, ['#4a5262', '#5a6070', '#3a4250', '#6a6a78', '#7a6a5a', '#525a6a']);
    B.at(x, y, z, yaw, k);
    B.box(0, 0, 0, w, h, d, wall);
    var fl = Math.floor(h / 4);
    windows(B, w * 0.92, 1.5, fl - 1, Math.max(3, Math.round(w / 3)), 4, d / 2 + 0.05, o.lit, r, o.litCol);
    // the other visible face
    B.at(x, y, z, yaw + Math.PI / 2, k);
    windows(B, d * 0.92, 1.5, fl - 1, Math.max(3, Math.round(d / 3)), 4, w / 2 + 0.05, o.lit, r, o.litCol);
    B.at(x, y, z, yaw, k);
    B.box(0, h, 0, w * 0.7, 2.5, d * 0.7, shade(wall, -0.2));
    if (r() < 0.5) B.add('cyl', w * 0.2, h + 5, 0, 0.3, 6, 0.3, '#8a8f96');
    if (o.beacon) B.add('sph', w * 0.2, h + 8.2, 0, 0.8, 0.8, 0.8, '#ff3a3a', { m: 'neon', glow: 1 });
    return h;
  };
  K.church = function (B, x, y, z, yaw, k, r, wall) {
    wall = wall || '#d8d0c0';
    B.at(x, y, z, yaw, k);
    B.box(0, 0, -6, 12, 10, 16, wall);
    B.add('wedge', 0, 12, -2, 12.6, 4, 8, '#5a3a30');
    B.add('wedge', 0, 12, -10, 12.6, 4, 8, '#5a3a30', { r: [0, Math.PI, 0] });
    B.box(0, 0, 2.5, 5, 18, 5, wall);
    B.add('cone', 0, 22.5, 2.5, 5.6, 9, 5.6, '#3a4250');
    B.box(0, 12.5, 5.05, 1.6, 2.4, 0.3, '#2a2a30');
    B.box(0, 0, 5.05, 2.4, 4, 0.3, '#5a3a22');
  };
  K.clockTower = function (B, x, y, z, yaw, k, wall) {
    wall = wall || '#c8b89a';
    B.at(x, y, z, yaw, k);
    B.box(0, 0, 0, 7, 26, 7, wall);
    B.box(0, 26, 0, 8, 1, 8, shade(wall, -0.2));
    B.add('cyl', 0, 21, 3.55, 5, 0.3, 5, '#f4efe4', { r: [Math.PI / 2, 0, 0], m: 'neon', glow: 0.2 });
    B.box(0, 21, 3.75, 0.3, 2.1, 0.2, '#2a2a30');
    B.add('cone', 0, 30, 0, 8.4, 7, 8.4, '#3a4a5a');
  };
  K.streetlamp = function (B, x, y, z, yaw, k, lit) {
    B.at(x, y, z, yaw, k);
    B.add('cyl', 0, 0.25, 0, 0.9, 0.5, 0.9, C.IRON, { m: 'metal' });
    B.add('cyl', 0, 4.2, 0, 0.36, 8, 0.36, C.IRON, { m: 'metal' });
    B.box(0, 8.1, 0.9, 0.3, 0.3, 2.2, C.IRON, { m: 'metal' });
    B.add('sph', 0, 7.8, 1.9, 1.0, 0.7, 1.0, lit ? '#ffe6a8' : '#f4efe4', lit ? { m: 'neon', glow: 1.2 } : null);
  };
  K.powerPole = function (B, x, y, z, yaw, k) {
    B.at(x, y, z, yaw, k);
    B.add('cyl', 0, 6.5, 0, 0.6, 13, 0.6, '#5a4632');
    B.box(0, 11.8, 0, 5, 0.4, 0.4, '#5a4632');
    [-2, 0, 2].forEach(function (px) { B.add('cyl', px, 12.3, 0, 0.3, 0.5, 0.3, '#e8e8e8'); });
  };
  K.road = function (B, x, y, z, yaw, len, w, o) {
    o = o || {};
    B.at(x, y, z, yaw, 1);
    B.box(0, 0, 0, w, 0.12, len, o.col || '#3e4249');
    if (o.line !== false) for (var i = -len / 2 + 2; i < len / 2; i += 7) B.box(0, 0.12, i, 0.4, 0.04, 3.2, o.lineCol || '#e8d070');
    if (o.kerb !== false) {
      B.box(-w / 2 - 1.2, 0, 0, 2.4, 0.4, len, o.kerbCol || '#8a8f96', { st: 1 });
      B.box(w / 2 + 1.2, 0, 0, 2.4, 0.4, len, o.kerbCol || '#8a8f96', { st: 1 });
    }
  };
  K.car = function (B, x, y, z, yaw, k, r, col) {
    col = col || pick(r, ['#c4281c', '#2f6aa8', '#e8b23a', '#f4f4f4', '#3a8a5a', '#6a3a8a', '#202428']);
    B.at(x, y, z, yaw, k);
    B.add('rbox', 0, 1.3, 0, 4.2, 1.4, 8.4, col);
    B.add('rbox', 0, 2.5, -0.4, 3.8, 1.3, 4.4, shade(col, -0.1));
    B.box(0, 1.9, 1.85, 3.6, 1.1, 0.2, '#2a3a4a', { m: 'glass', t: 'box' });
    [[-2.1, 2.6], [2.1, 2.6], [-2.1, -2.8], [2.1, -2.8]].forEach(function (w) {
      B.add('cyl', w[0], 0.8, w[1], 1.6, 0.6, 1.6, '#1a1a1e', { r: [0, 0, Math.PI / 2] });
    });
    B.box(-1.2, 1.2, 4.22, 0.8, 0.4, 0.1, '#fff6d0', { m: 'neon' });
    B.box(1.2, 1.2, 4.22, 0.8, 0.4, 0.1, '#fff6d0', { m: 'neon' });
  };
  K.truck = function (B, x, y, z, yaw, k, r, col) {
    col = col || pick(r, ['#c4281c', '#2f6aa8', '#e8b23a', '#4a6a4a']);
    B.at(x, y, z, yaw, k);
    B.add('rbox', 0, 2.2, 4, 4.4, 3.4, 4, col);
    B.box(0, 0.8, -3, 4.6, 5, 9, '#d8d8d0');
    [[-2.2, 4], [2.2, 4], [-2.2, -1], [2.2, -1], [-2.2, -5], [2.2, -5]].forEach(function (w) {
      B.add('cyl', w[0], 0.9, w[1], 1.8, 0.7, 1.8, '#1a1a1e', { r: [0, 0, Math.PI / 2] });
    });
  };
  K.barricade = function (B, x, y, z, yaw, k) {
    B.at(x, y, z, yaw, k);
    B.box(-2, 0, 0, 0.3, 2.2, 0.3, '#e8e8e8');
    B.box(2, 0, 0, 0.3, 2.2, 0.3, '#e8e8e8');
    B.box(0, 1.5, 0.2, 5, 0.7, 0.2, '#e8e8e8', { dec: 'hazard' });
  };
  K.cone = function (B, x, y, z, k) {
    B.at(x, y, z, 0, k);
    B.box(0, 0, 0, 1.2, 0.15, 1.2, '#e2621b');
    B.add('cone', 0, 0.9, 0, 0.9, 1.6, 0.9, '#e2621b');
    B.add('cyl', 0, 1.0, 0, 0.62, 0.3, 0.62, '#f4f4f4');
  };
  K.fence = function (B, x, y, z, yaw, len, o) {
    o = o || {};
    var col = o.col || '#efe6d6', h = o.h || 2.2;
    B.at(x, y, z, yaw, o.k || 1);
    for (var i = -len / 2; i <= len / 2; i += o.gap || 1.2) B.box(i, 0, 0, 0.35, h, 0.25, col);
    B.box(0, h * 0.35, 0, len, 0.3, 0.2, shade(col, -0.1));
    B.box(0, h * 0.75, 0, len, 0.3, 0.2, shade(col, -0.1));
  };
  K.wall = function (B, x, y, z, yaw, len, h, col, o) {
    B.at(x, y, z, yaw, 1);
    B.box(0, 0, 0, len, h, (o && o.d) || 1.4, col || '#8a5a4a', { st: o && o.st });
    if (o && o.cap) B.box(0, h, 0, len + 0.4, 0.5, ((o && o.d) || 1.4) + 0.4, o.cap);
  };
  K.bench = function (B, x, y, z, yaw) {
    B.at(x, y, z, yaw, 1);
    B.box(-1.6, 0, 0, 0.3, 1.1, 1.2, '#34373d');
    B.box(1.6, 0, 0, 0.3, 1.1, 1.2, '#34373d');
    B.box(0, 1.1, 0, 4.2, 0.35, 1.3, C.WOOD);
    B.box(0, 1.5, -0.55, 4.2, 1.1, 0.25, C.WOOD);
  };
  K.billboard = function (B, x, y, z, yaw, k, text, bg, fg) {
    B.at(x, y, z, yaw, k);
    B.box(-4, 0, 0, 0.6, 9, 0.6, C.IRON);
    B.box(4, 0, 0, 0.6, 9, 0.6, C.IRON);
    B.box(0, 8, 0, 14, 6, 0.5, bg || '#2f6aa8', { dec: K.sign(text || 'BLOCKHAVEN', bg || '#2f6aa8', fg || '#ffffff', 14 / 6) });
  };

  // ==================================================================== frontier
  K.falseFront = function (B, x, y, z, yaw, k, r, o) {
    o = o || {};
    var w = o.w || 10, wall = o.wall || pick(r, ['#a8704a', '#8a5a3a', '#b88a5a', '#7a4a2a', '#c8a06a']);
    B.at(x, y, z, yaw, k);
    B.box(0, 0, -5, w, 7, 10, wall);
    B.box(0, 7, -0.3, w, 4.4, 0.6, shade(wall, 0.08));
    B.box(0, 11.4, -0.3, w * 0.6, 1.2, 0.6, shade(wall, 0.08));
    B.box(0, 7.4, 0.05, w * 0.8, 2.2, 0.2, o.signBg || '#f0e2c0', { dec: K.sign(o.sign || 'SALOON', o.signBg || '#f0e2c0', o.signFg || '#5a2a14', w * 0.8 / 2.2) });
    B.box(0, 0, 2, w + 1, 0.4, 4, '#6a4a2a');
    B.box(0, 5.6, 2, w + 1, 0.3, 4.2, '#5a3a22');
    [-w / 2, w / 2].forEach(function (px) { B.box(px, 0.4, 3.8, 0.4, 5.2, 0.4, '#5a3a22'); });
    B.box(-w * 0.25, 1.2, 0.05, 2.6, 3, 0.3, o.lit ? C.WIN : '#3a2a1e', o.lit ? { m: 'neon', glow: 0.2 } : null);
    B.box(w * 0.22, 0.4, 0.05, 2.2, 4, 0.3, '#3a2414');
  };
  K.windmill = function (B, x, y, z, yaw, k) {
    B.at(x, y, z, yaw, k);
    for (var i = 0; i < 4; i++) {
      var a = i * Math.PI / 2 + 0.785;
      B.add('cyl', Math.sin(a) * 2, 7, Math.cos(a) * 2, 0.35, 14.5, 0.35, '#8a6a44', { r: [Math.cos(a) * 0.14, 0, -Math.sin(a) * 0.14] });
    }
    B.add('cyl', 0, 14.5, 0.6, 1.2, 1.2, 1.2, '#6a6a6a', { r: [Math.PI / 2, 0, 0] });
    for (var b = 0; b < 12; b++) {
      var t = b / 12 * Math.PI * 2;
      B.add('box', Math.sin(t) * 2.4, 14.5 + Math.cos(t) * 2.4, 1.2, 0.8, 3.6, 0.1, '#d8d8d0', { r: [0, 0, -t] });
    }
    B.box(0, 13.9, -3, 0.3, 1.2, 4, '#8a8a8a');
  };
  K.waterTower = function (B, x, y, z, k) {
    B.at(x, y, z, 0, k);
    [[-2.5, -2.5], [2.5, -2.5], [-2.5, 2.5], [2.5, 2.5]].forEach(function (p) { B.box(p[0], 0, p[1], 0.6, 10, 0.6, '#5a3a22'); });
    B.add('cyl', 0, 13, 0, 8, 6, 8, '#7a4a2a');
    B.add('cone', 0, 17.5, 0, 9, 3, 9, '#5a3a30');
  };
  K.wagon = function (B, x, y, z, yaw, k) {
    B.at(x, y, z, yaw, k);
    B.box(0, 1.4, 0, 3.6, 1.2, 7, '#8a5a3a');
    for (var i = 0; i < 4; i++) B.add('torus', 0, 4.2, -2.6 + i * 1.7, 4, 0.3, 4.4, '#efe6d6', { r: [0, 0, Math.PI / 2] });
    B.add('cyl', 0, 3.6, 0, 3.8, 6.2, 3.8, '#efe6d6', { r: [Math.PI / 2, 0, 0], a: 0.95 });
    [[-1.9, 2.2], [1.9, 2.2], [-1.9, -2.2], [1.9, -2.2]].forEach(function (w) {
      B.add('torus', w[0], 1.4, w[1], 2.6, 0.3, 2.6, '#5a3a22', { r: [0, 0, Math.PI / 2] });
    });
  };
  K.hayBale = function (B, x, y, z, yaw, k) {
    B.at(x, y, z, yaw, k);
    B.add('cyl', 0, 1.4, 0, 2.8, 2.8, 2.8, '#d8b050', { r: [0, 0, Math.PI / 2] });
  };
  K.barrel = function (B, x, y, z, k, r, col) {
    B.at(x, y, z, r() * 6.28, k);
    B.add('cask', 0, 1.2, 0, 1.8, 2.4, 1.8, col || '#7a4a26');
  };
  K.crate = function (B, x, y, z, k, r, col) {
    B.at(x, y, z, r() * 0.6, k);
    B.box(0, 0, 0, 2.4, 2.4, 2.4, col || '#9a6a3c', { st: 1 });
    B.box(0, 1.1, 1.21, 2.2, 0.3, 0.05, shade(col || '#9a6a3c', -0.25));
  };
  K.crates = function (B, x, y, z, k, r, col) {
    K.crate(B, x, y, z, k, r, col);
    K.crate(B, x + 2.6 * k, y, z + 0.4 * k, k, r, col);
    K.crate(B, x + 1.3 * k, y + 2.4 * k, z + 0.2 * k, k, r, col);
  };
  K.tumbleweed = function (B, x, y, z, k, r) {
    B.at(x, y, z, r() * 6.28, k);
    B.add('sph', 0, 1.1, 0, 2.2, 2.0, 2.2, '#9a7a4a', { a: 0.85 });
  };

  // ==================================================================== industry & rail
  K.track = function (B, x, y, z, yaw, len) {
    B.at(x, y, z, yaw, 1);
    B.box(0, 0, 0, 7, 0.5, len, '#7a6f62');
    for (var i = -len / 2 + 1; i < len / 2; i += 2.4) B.box(0, 0.5, i, 6.4, 0.3, 1.0, '#5e4630');
    B.box(-2.1, 0.8, 0, 0.4, 0.5, len, '#8c8a86', { m: 'metal' });
    B.box(2.1, 0.8, 0, 0.4, 0.5, len, '#8c8a86', { m: 'metal' });
  };
  K.signal = function (B, x, y, z, yaw, k, col) {
    B.at(x, y, z, yaw, k);
    B.add('cyl', 0, 4.5, 0, 0.4, 9, 0.4, '#3a3a3a');
    B.box(0, 8.2, 0.3, 1.2, 2.6, 0.6, '#1a1a1e');
    B.add('sph', 0, 9, 0.62, 0.6, 0.6, 0.3, col || '#ff3a3a', { m: 'neon', glow: 1 });
    B.add('sph', 0, 7.8, 0.62, 0.6, 0.6, 0.3, '#3a1a1a');
  };
  K.factory = function (B, x, y, z, yaw, k, r, o) {
    o = o || {};
    var wall = o.wall || pick(r, ['#8a4a3a', '#7a5a4a', '#6a6a72', '#9a6a4a']);
    B.at(x, y, z, yaw, k);
    B.box(0, 0, 0, 26, 12, 18, wall, { st: 1 });
    for (var i = 0; i < 4; i++) B.add('wedge', -9.75 + i * 6.5, 14, 0, 6.5, 4, 18, shade(wall, -0.25));
    windows(B, 24, 2, 2, 8, 4.5, 9.05, o.lit, r);
    [[8, -4], [11, 4]].forEach(function (c, n) {
      B.add('cyl', c[0], 14, c[1], 2.6, 28, 2.6, n ? '#6e3b2c' : '#7a4a3a');
      B.add('cyl', c[0], 28.5, c[1], 3.2, 1.2, 3.2, '#3a2a24');
    });
    return [B.point(8, 30, -4), B.point(11, 30, 4)];
  };
  K.silo = function (B, x, y, z, k, col) {
    B.at(x, y, z, 0, k);
    B.add('cyl', 0, 9, 0, 7, 18, 7, col || '#b8b8b0', { m: 'metal' });
    B.add('hemi', 0, 18, 0, 7, 3, 7, shade(col || '#b8b8b0', -0.15), { m: 'metal' });
  };
  K.tank = function (B, x, y, z, k, col) {
    B.at(x, y, z, 0, k);
    B.add('cyl', 0, 4, 0, 14, 8, 14, col || '#d8d8d0', { m: 'metal' });
    B.add('hemi', 0, 8, 0, 14, 2, 14, shade(col || '#d8d8d0', -0.1), { m: 'metal' });
  };
  K.derrick = function (B, x, y, z, k) {
    B.at(x, y, z, 0, k);
    [[-3, -3], [3, -3], [-3, 3], [3, 3]].forEach(function (p) {
      B.add('box', p[0] * 0.5, 9, p[1] * 0.5, 0.4, 18.4, 0.4, '#3a2a1e', { r: [p[1] * 0.04, 0, -p[0] * 0.04] });
    });
    for (var i = 1; i < 6; i++) B.box(0, i * 3, 0, 6 - i * 0.8, 0.3, 6 - i * 0.8, '#3a2a1e');
    B.box(0, 18, 0, 1.4, 1, 1.4, '#3a2a1e');
  };
  K.crane = function (B, x, y, z, yaw, k) {
    B.at(x, y, z, yaw, k);
    B.box(0, 0, 0, 2, 30, 2, '#e8b23a');
    B.box(4, 30, 0, 26, 1.6, 1.6, '#e8b23a');
    B.box(-6, 29, 0, 5, 3, 3, '#3a3a3a');
    B.box(14, 18, 0, 0.2, 12, 0.2, '#2a2a2a');
    B.box(14, 16.5, 0, 3, 1.5, 3, '#4a6a8a');
  };
  K.containers = function (B, x, y, z, yaw, k, r) {
    B.at(x, y, z, yaw, k);
    var cols = ['#c4281c', '#2f6aa8', '#e8b23a', '#3a8a5a', '#d8701e', '#6a6a72'];
    for (var i = 0; i < 4; i++) {
      for (var j = 0; j < 1 + Math.floor(r() * 3); j++) {
        B.box(i * 4.4 - 6.6, j * 4, 0, 4.2, 4, 12, pick(r, cols), { dec: 'ribs' });
      }
    }
  };
  K.pipes = function (B, x, y, z, yaw, len, k) {
    B.at(x, y, z, yaw, k || 1);
    B.add('cyl', 0, 2, 0, 1.4, len, 1.4, '#8a8f96', { r: [Math.PI / 2, 0, 0], m: 'metal' });
    B.add('cyl', 2, 3, 0, 1.0, len, 1.0, '#6a7078', { r: [Math.PI / 2, 0, 0], m: 'metal' });
    for (var i = -len / 2; i < len / 2; i += 6) B.box(1, 0, i, 4, 2.2, 0.5, '#4a4f56');
  };
})(window);
