/* Set kit, part three: the sea and its ships, the sky and its islands,
   fairs and festivals, night and spook, space, temples and far places,
   snow and ice, and interiors (rooms are built as a cutaway: the walls the
   camera looks at, never the one it would have to see through). */
(function (global) {
  'use strict';
  var K = global.SetKit, shade = K.shade, pick = K.pick, C = K.C;

  // ==================================================================== the sea
  /* A galleon: hull, decks, three masts with sails, a flag, gunports. */
  K.galleon = function (B, x, y, z, yaw, k, r, o) {
    o = o || {};
    var hull = o.hull || '#5a3a22', stripe = o.stripe || '#c8a040', sail = o.sail || '#efe6d0';
    B.at(x, y, z, yaw, k);
    // the hull: a long rounded body, a raised sterncastle, a beak at the bow
    B.add('rbox', 0, 2.4, 0, 9, 5.2, 30, hull);
    B.add('rbox', 0, 1.2, 0, 7.6, 3, 28, shade(hull, -0.15));
    B.add('wedge', 0, 3.4, 16.4, 8.6, 3.4, 4.6, hull);
    B.box(0, 4.6, -11.5, 9, 4.4, 7, shade(hull, 0.06));
    B.box(0, 9.0, -11.5, 9.4, 0.6, 7.4, stripe);
    B.box(0, 4.3, 0, 9.3, 0.5, 30.4, stripe);
    for (var g = -8; g <= 10; g += 3.6) {
      B.box(-4.62, 2.8, g, 0.2, 0.9, 1.1, '#1a1410');
      B.box(4.62, 2.8, g, 0.2, 0.9, 1.1, '#1a1410');
    }
    // masts, yards and billowing sails (each sail a shallow curve of panels)
    [[-5, 24], [3, 28], [11, 20]].forEach(function (m, i) {
      B.add('cyl', 0, 4.8 + m[1] / 2, m[0], 0.6, m[1], 0.6, '#4a3020');
      [0.5, 0.78].forEach(function (h, j) {
        var w = (j ? 6.6 : 8.4) - i * 0.6, sh = m[1] * (j ? 0.2 : 0.28), yy = 4.8 + m[1] * h;
        B.add('cyl', 0, yy + sh / 2 + 0.2, m[0] + 0.2, 0.3, w + 0.8, 0.3, '#4a3020', { r: [0, 0, Math.PI / 2] });
        for (var p = 0; p < 4; p++) {
          var bulge = Math.sin((p + 0.5) / 4 * Math.PI) * 0.9;
          B.add('box', -w / 2 + (p + 0.5) * w / 4, yy, m[0] + 0.5 + bulge, w / 4 + 0.05, sh, 0.16, sail, { r: [0.08, 0, 0] });
        }
      });
    });
    B.add('cyl', 0, 6, 20, 0.4, 10, 0.4, '#4a3020', { r: [1.0, 0, 0] });
    B.box(0, 4.8 + 28 + 0.4, 3.6, 0.1, 2.2, 3.4, o.flag || '#1a1a1e');
    if (o.lit) for (var w = -6; w <= 6; w += 3) B.box(-4.6, 6, w, 0.2, 0.8, 1, '#ffd98a', { m: 'neon' });
  };
  K.rowboat = function (B, x, y, z, yaw, k, col) {
    B.at(x, y, z, yaw, k);
    B.add('rbox', 0, 0.5, 0, 3, 1.4, 7, col || '#8a5a3a');
    B.box(0, 0.6, 0, 2.4, 0.6, 6.2, '#3a2a1e');
    B.box(0, 1, 0, 2.8, 0.2, 1, '#8a5a3a');
  };
  K.dock = function (B, x, y, z, yaw, len, w) {
    B.at(x, y, z, yaw, 1);
    B.box(0, 0, 0, w || 6, 0.5, len, '#8a6a4a');
    for (var i = -len / 2; i < len / 2; i += 1.2) B.box(0, 0.5, i, (w || 6), 0.06, 0.12, '#6a4a2a');
    for (var p = -len / 2 + 1; p < len / 2; p += 5) {
      B.add('cyl', -(w || 6) / 2, -2, p, 0.7, 5, 0.7, '#5a3a22');
      B.add('cyl', (w || 6) / 2, -2, p, 0.7, 5, 0.7, '#5a3a22');
    }
  };
  K.lighthouse = function (B, x, y, z, k, lit) {
    B.at(x, y, z, 0, k);
    B.add('cyl', 0, 0.6, 0, 7.4, 1.2, 7.4, '#62676f', { st: 1 });
    var yy = 1.2;
    for (var i = 0; i < 5; i++) {
      var d = 5.2 - 1.4 * i / 5;
      B.add('cyl', 0, yy + 1.55, 0, d, 3.1, d, i % 2 ? '#f4efe4' : '#c4281c');
      yy += 3.1;
    }
    B.add('cyl', 0, yy + 0.25, 0, 5.4, 0.5, 5.4, '#34373d');
    B.add('cyl', 0, yy + 1.6, 0, 2.8, 2.6, 2.8, lit ? '#fff3c0' : '#7fa6c8', lit ? { m: 'neon', glow: 1.5 } : { m: 'glass' });
    B.add('cone', 0, yy + 3.8, 0, 3.6, 2.2, 3.6, '#c4281c');
  };
  K.island = function (B, x, y, z, k, r, o) {
    o = o || {};
    B.at(x, y, z, r() * 6.28, k);
    B.add('sph', 0, -1.5, 0, 28, 6, 22, o.sand || '#e8d4a0');
    B.add('sph', 0, 0.8, 0, 20, 6, 15, o.green || '#3a8a3a');
    if (o.palms !== false) for (var i = 0; i < 4; i++) K.palm(new K.Builder(B.parts), B.point(-6 + i * 4, 0, (r() - 0.5) * 6)[0], y + 2 * k, B.point(-6 + i * 4, 0, (r() - 0.5) * 6)[2], k * (0.7 + r() * 0.4), r);
  };
  K.seaStack = function (B, x, y, z, k, r, col) {
    B.at(x, y, z, r() * 6.28, k);
    col = col || '#6a6258';
    B.add('hexprism', 0, 6, 0, 7, 16, 6, col);
    B.add('hexprism', 3, 3, 2, 4, 10, 4, shade(col, -0.1));
    B.box(0, 14, 0, 6, 1, 5, '#4f7a3a');
  };
  K.cannon = function (B, x, y, z, yaw, k) {
    B.at(x, y, z, yaw, k);
    B.box(0, 0, 0, 2, 1, 3, '#5a3a22');
    B.add('cyl', 0, 1.6, 0.6, 1.1, 4, 1.1, '#2a2a2e', { r: [Math.PI / 2 - 0.15, 0, 0], m: 'metal' });
    B.add('torus', -1.1, 0.8, -0.8, 1.6, 0.25, 1.6, '#3a2a1e', { r: [0, 0, Math.PI / 2] });
    B.add('torus', 1.1, 0.8, -0.8, 1.6, 0.25, 1.6, '#3a2a1e', { r: [0, 0, Math.PI / 2] });
  };
  K.chest = function (B, x, y, z, yaw, k, open) {
    B.at(x, y, z, yaw, k);
    B.box(0, 0, 0, 2.6, 1.6, 1.8, '#7a4a26');
    B.box(0, 1.6, open ? -0.8 : 0, 2.7, 0.7, 1.9, '#8a5a2e', open ? { r: [-1.0, 0, 0] } : null);
    if (open) for (var i = 0; i < 6; i++) B.add('cyl', -0.8 + i * 0.32, 1.7, 0.1 * (i % 3), 0.6, 0.15, 0.6, '#ffc830', { m: 'metal', glow: 0.2 });
    B.box(-1.1, 0, 0, 0.2, 2.2, 1.9, '#e8b830', { m: 'metal' });
    B.box(1.1, 0, 0, 0.2, 2.2, 1.9, '#e8b830', { m: 'metal' });
  };

  // ==================================================================== the sky
  K.skyIsland = function (B, x, y, z, k, r, o) {
    o = o || {};
    B.at(x, y, z, r() * 6.28, k);
    var top = o.top || '#4f9a3f', rock = o.rock || '#7a6a5a';
    B.add('cyl', 0, -0.5, 0, 14, 2, 14, top, { st: 1 });
    B.add('cone', 0, -6, 0, 13, 10, 13, rock, { r: [Math.PI, 0, 0] });
    B.add('cone', 3, -9, 2, 6, 7, 6, shade(rock, -0.12), { r: [Math.PI, 0, 0] });
    if (o.tree !== false && r() < 0.7) K.oak(new K.Builder(B.parts), B.point(2, 0, -2)[0], y + 0.5 * k, B.point(2, 0, -2)[2], k * 0.6, r, o.leaf);
  };
  K.cloud = function (B, x, y, z, k, r, col) {
    B.at(x, y, z, r() * 6.28, k);
    col = col || '#f4f6fb';
    B.add('sph', 0, 0, 0, 10, 5, 7, col);
    B.add('sph', 4.5, 1.2, 0.6, 7, 5, 6, shade(col, -0.03));
    B.add('sph', -4.2, 0.8, -0.4, 7.5, 4.6, 6, shade(col, -0.05));
    B.add('sph', 1, 2.6, 0, 6, 4, 5, col);
  };
  K.balloon = function (B, x, y, z, k, r, cols) {
    cols = cols || pick(r, [['#c4281c', '#f2c230'], ['#2f6aa8', '#f4f4f4'], ['#3a9a5a', '#f2c230'], ['#8a3ab8', '#ff8ac8']]);
    B.at(x, y, z, r() * 6.28, k);
    for (var i = 0; i < 8; i++) {
      B.add('sph', 0, 10, 0, 10 - i * 0.2, 12, 10 - i * 0.2, i % 2 ? cols[0] : cols[1], { r: [0, i * Math.PI / 8, 0] });
    }
    B.add('cone', 0, 4.2, 0, 5, 3.4, 5, cols[0], { r: [Math.PI, 0, 0] });
    B.box(0, 0, 0, 2.4, 1.8, 2.4, '#8a5a3a');
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (p) { B.add('cyl', p[0], 2.6, p[1], 0.08, 2.4, 0.08, '#5a4a3a'); });
    B.add('sph', 0, 2.8, 0, 0.8, 0.8, 0.8, '#ffb347', { m: 'neon', glow: 1 });
  };
  K.airship = function (B, x, y, z, yaw, k, col) {
    B.at(x, y, z, yaw, k);
    B.add('sph', 0, 0, 0, 10, 9, 34, col || '#b8b8c0');
    B.box(0, -6, 0, 3.4, 2.4, 9, '#5a3a22');
    B.add('box', 0, 2.5, -16, 0.4, 6, 4, shade(col || '#b8b8c0', -0.2));
    B.add('box', 0, -1, -16, 8, 0.4, 4, shade(col || '#b8b8c0', -0.2));
  };
  K.rainbow = function (B, x, y, z, yaw, k) {
    B.at(x, y, z, yaw, k);
    B.add('rainbowarc', 0, 20, 0, 60, 30, 3, '#ffffff', { a: 0.75, noShadow: 1 });
  };

  // ==================================================================== fairs, festivals
  K.tent = function (B, x, y, z, k, r, cols) {
    cols = cols || pick(r, [['#c4281c', '#f4efe4'], ['#2f6aa8', '#f4efe4'], ['#e8b23a', '#7a3ab8']]);
    B.at(x, y, z, r() * 6.28, k);
    for (var i = 0; i < 8; i++) B.add('wedge', 0, 2.5, 0, 6, 5, 6, i % 2 ? cols[0] : cols[1], { r: [0, i * Math.PI / 4, 0] });
    B.add('cone', 0, 7.5, 0, 9, 5, 9, cols[0]);
    B.add('cyl', 0, 4, 0, 8.4, 8, 8.4, cols[1]);
    B.add('flag', 0, 11, 0, 1.4, 1, 1, cols[0]);
  };
  K.stall = function (B, x, y, z, yaw, k, r, cols) {
    cols = cols || pick(r, [['#c4281c', '#f4efe4'], ['#2f6aa8', '#f4efe4'], ['#3a8a5a', '#f4efe4']]);
    B.at(x, y, z, yaw, k);
    B.box(0, 0, 0, 6, 3, 3, '#8a6a4a');
    [[-2.8, -1.3], [2.8, -1.3], [-2.8, 1.3], [2.8, 1.3]].forEach(function (p) { B.box(p[0], 3, p[1], 0.3, 3.2, 0.3, '#5a3a22'); });
    for (var s = 0; s < 6; s++) B.add('box', -2.5 + s, 6.6, 0.4, 1.0, 0.3, 4.2, s % 2 ? cols[1] : cols[0], { r: [0.3, 0, 0] });
    for (var g = 0; g < 4; g++) B.add('sph', -2 + g * 1.3, 3.4, 0.4, 0.8, 0.7, 0.8, pick(r, ['#ff5a8a', '#ffd23a', '#7dff9a', '#ff8c1a']));
  };
  K.lantern = function (B, x, y, z, k, col) {
    B.at(x, y, z, 0, k);
    B.add('sph', 0, 0, 0, 1.1, 1.4, 1.1, col || '#ff4a2a', { m: 'neon', glow: 0.8 });
    B.box(0, 0.7, 0, 0.6, 0.2, 0.6, '#2a1a10');
  };
  K.stringLights = function (parts, a, b, sag, cols, glow) {
    var d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
    var n = Math.max(6, Math.round(Math.hypot(d[0], d[1], d[2]) / 1.6));
    for (var i = 0; i <= n; i++) {
      var t = i / n;
      parts.push({ t: 'sph', p: [a[0] + d[0] * t, a[1] + d[1] * t - Math.sin(Math.PI * t) * sag, a[2] + d[2] * t],
                   s: [0.45, 0.55, 0.45], c: cols ? cols[i % cols.length] : '#ffe6a8', m: 'neon', glow: glow || 0.8, noShadow: 1, set: 1 });
    }
  };
  K.bunting = function (parts, a, b, sag, cols) {
    cols = cols || ['#c4281c', '#f2c230', '#2f6aa8', '#3a9a5a'];
    var d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
    var n = Math.max(6, Math.round(Math.hypot(d[0], d[1], d[2]) / 1.3));
    var yaw = Math.atan2(d[0], d[2]) - Math.PI / 2;
    for (var i = 0; i < n; i++) {
      var t = (i + 0.5) / n;
      parts.push({ t: 'tri', p: [a[0] + d[0] * t, a[1] + d[1] * t - Math.sin(Math.PI * t) * sag - 0.5, a[2] + d[2] * t],
                   s: [0.95, 1.1, 1], c: cols[i % cols.length], r: [0, yaw, Math.PI], noShadow: 1, set: 1 });
    }
  };
  K.ferris = function (B, x, y, z, yaw, k) {
    B.at(x, y, z, yaw, k);
    var R = 17, hub = 20.5, i;
    [-1, 1].forEach(function (side) {
      B.add('box', side * 5.2, hub / 2, 2.4, 0.9, hub * 1.06, 0.9, '#33406a', { r: [0, 0, side * 0.26] });
      B.add('box', side * 5.2, hub / 2, -2.4, 0.9, hub * 1.06, 0.9, '#33406a', { r: [0, 0, side * 0.26] });
    });
    B.add('cyl', 0, hub, 0, 2.2, 5.6, 2.2, '#d8336a', { r: [Math.PI / 2, 0, 0] });
    for (i = 0; i < 36; i++) {
      var a = (i + 0.5) / 36 * Math.PI * 2;
      B.add('box', Math.sin(a) * R, hub + Math.cos(a) * R, 1.2, 0.55, 2 * Math.PI * R / 36 + 0.1, 0.55, '#33406a', { r: [0, 0, -a] });
      if (i % 3 === 0) B.add('sph', Math.sin(a) * R, hub + Math.cos(a) * R, 1.6, 0.5, 0.5, 0.5, '#ffe6a8', { m: 'neon', glow: 0.8 });
    }
    var cols = ['#e0336e', '#2f62d8', '#2f9a4a', '#7e45cf', '#f06a28', '#16917a'];
    for (i = 0; i < 12; i++) {
      var b = i / 12 * Math.PI * 2;
      B.add('box', Math.sin(b) * R / 2, hub + Math.cos(b) * R / 2, 1.2, 0.3, R, 0.3, '#33406a', { r: [0, 0, -b] });
      B.add('rbox', Math.sin(b) * R, hub + Math.cos(b) * R - 2.0, 0, 2.6, 2.4, 2.6, cols[i % cols.length]);
    }
  };
  K.torch = function (B, x, y, z, k) {
    B.at(x, y, z, 0, k);
    B.add('cyl', 0, 1.6, 0, 0.3, 3.2, 0.3, '#5a3a22');
    B.add('flame', 0, 3.6, 0, 0.8, 1.4, 0.8, '#ff8c1a', { m: 'neon', glow: 1.4 });
  };
  K.campfire = function (B, x, y, z, k) {
    B.at(x, y, z, 0, k);
    for (var i = 0; i < 6; i++) B.add('cyl', Math.sin(i) * 1.2, 0.3, Math.cos(i) * 1.2, 0.5, 0.6, 0.5, '#6a6a6a');
    B.add('flame', 0, 1.0, 0, 1.4, 2.2, 1.4, '#ff8c1a', { m: 'neon', glow: 1.6 });
    B.add('flame', 0, 0.8, 0, 0.8, 1.4, 0.8, '#ffe08a', { m: 'neon', glow: 2 });
  };

  // ==================================================================== night & spook
  K.grave = function (B, x, y, z, yaw, k, r) {
    B.at(x, y, z, yaw, k);
    B.add('rbox', 0, 1.2, 0, 1.6, 2.4, 0.5, '#8a8a90');
    if (r() < 0.4) B.add('box', 0, 2.4, 0, 0.3, 1.6, 0.3, '#8a8a90');
  };
  K.ironFence = function (B, x, y, z, yaw, len) {
    B.at(x, y, z, yaw, 1);
    for (var i = -len / 2; i <= len / 2; i += 0.8) {
      B.box(i, 0, 0, 0.18, 3, 0.18, '#1a1a1e');
      B.add('cone', i, 3.2, 0, 0.3, 0.5, 0.3, '#1a1a1e');
    }
    B.box(0, 2.4, 0, len, 0.2, 0.2, '#1a1a1e');
  };
  K.pumpkin = function (B, x, y, z, k, r, lit) {
    B.at(x, y, z, r() * 6.28, k);
    B.add('sph', 0, 0.8, 0, 2, 1.6, 2, '#ff8c1a', lit ? { glow: 0.4 } : null);
    B.add('cyl', 0, 1.8, 0, 0.3, 0.6, 0.3, '#3f6a2a');
  };
  K.moon = function (B, x, y, z, k, col) {
    B.at(x, y, z, 0, k);
    B.add('sph', 0, 0, 0, 14, 14, 2, col || '#f4f0dc', { m: 'neon', glow: 0.6, noShadow: 1 });
  };
  K.stars = function (parts, centre, radius, n, r, col) {
    for (var i = 0; i < n; i++) {
      var a = r() * Math.PI * 2, e = 0.15 + r() * 1.2;
      var p = [centre[0] + Math.cos(a) * Math.cos(e) * radius, centre[1] + Math.sin(e) * radius, centre[2] + Math.sin(a) * Math.cos(e) * radius];
      var s = 0.8 + r() * 1.6;
      parts.push({ t: 'sph', p: p, s: [s, s, s], c: col || '#ffffff', m: 'neon', glow: 1, noShadow: 1, set: 1 });
    }
  };

  // ==================================================================== space
  K.crater = function (B, x, y, z, k, col) {
    B.at(x, y, z, 0, k);
    B.add('torus', 0, 0.2, 0, 14, 2.4, 14, col || '#9a9aa2');
    B.add('cyl', 0, 0.05, 0, 11, 0.1, 11, shade(col || '#9a9aa2', -0.2));
  };
  K.dome = function (B, x, y, z, k, lit) {
    B.at(x, y, z, 0, k);
    B.add('hemi', 0, 0, 0, 14, 7, 14, '#dfe8f0', { m: 'glass', a: 0.75 });
    B.add('cyl', 0, 0.3, 0, 14.4, 0.6, 14.4, '#8a8f96', { st: 1 });
    if (lit) B.add('cyl', 0, 1.2, 0, 4, 2.4, 4, '#bfe8ff', { m: 'neon', glow: 0.4 });
  };
  K.antenna = function (B, x, y, z, yaw, k) {
    B.at(x, y, z, yaw, k);
    B.box(0, 0, 0, 1, 8, 1, '#8a8f96');
    B.add('bowl', 0, 10, 0.5, 9, 3, 9, '#e8ecf0', { r: [-0.9, 0, 0] });
    B.add('sph', 0, 10.5, 2.5, 0.8, 0.8, 0.8, '#ff3a3a', { m: 'neon', glow: 1 });
  };
  K.planet = function (B, x, y, z, k, col, ring) {
    B.at(x, y, z, 0, k);
    B.add('sph', 0, 0, 0, 30, 30, 30, col || '#3a6ad8', { noShadow: 1, glow: 0.15 });
    if (ring) B.add('torus', 0, 0, 0, 52, 1, 52, ring, { r: [0.4, 0, 0.2], a: 0.8, noShadow: 1 });
  };

  // ==================================================================== temples, far places
  K.pagoda = function (B, x, y, z, yaw, k, r, col) {
    col = col || '#b8302a';
    B.at(x, y, z, yaw, k);
    for (var i = 0; i < 4; i++) {
      var w = 14 - i * 2.6, h = 5;
      B.box(0, i * (h + 1.6), 0, w * 0.7, h, w * 0.7, i ? col : '#e8dcc0');
      B.add('cone', 0, i * (h + 1.6) + h + 0.8, 0, w * 1.15, 1.8, w * 1.15, '#2a2a30');
    }
    B.add('cyl', 0, 4 * 6.6 + 2, 0, 0.3, 4, 0.3, '#e8b830', { m: 'metal' });
  };
  K.columnRuin = function (B, x, y, z, k, r, col) {
    B.at(x, y, z, r() * 6.28, k);
    col = col || '#d8cdb0';
    var h = 6 + r() * 8;
    B.add('cyl', 0, h / 2, 0, 1.6, h, 1.6, col);
    B.box(0, h, 0, 2.4, 0.8, 2.4, shade(col, -0.1));
  };
  K.stepPyramid = function (B, x, y, z, yaw, k, col) {
    col = col || '#a8987a';
    B.at(x, y, z, yaw, k);
    for (var i = 0; i < 6; i++) B.box(0, i * 3, 0, 36 - i * 5.5, 3, 36 - i * 5.5, i % 2 ? col : shade(col, -0.08), { st: 1 });
    B.box(0, 18, 0, 5, 5, 5, shade(col, -0.2));
  };
  K.blueHouse = function (B, x, y, z, yaw, k, r) {
    var col = pick(r, ['#3a7ad0', '#5a9ae0', '#2a6ac0', '#6aaee8']);
    B.at(x, y, z, yaw, k);
    B.box(0, 0, 0, 8, 6 + r() * 5, 8, col);
    B.box(-1.5, 2, 4.05, 1.6, 2, 0.2, '#1a2a4a');
    B.box(1.8, 1, 4.05, 1.4, 2.6, 0.2, '#e8dcc0');
  };

  // ==================================================================== snow & ice
  K.snowman = function (B, x, y, z, k) {
    B.at(x, y, z, 0, k);
    B.add('sph', 0, 1.2, 0, 2.6, 2.4, 2.6, '#f4f8fc');
    B.add('sph', 0, 3.1, 0, 1.9, 1.8, 1.9, '#f4f8fc');
    B.add('sph', 0, 4.5, 0, 1.4, 1.3, 1.4, '#f4f8fc');
    B.add('cone', 0, 4.5, 0.9, 0.3, 0.9, 0.3, '#ff8c1a', { r: [Math.PI / 2, 0, 0] });
  };
  K.snowDrift = function (B, x, y, z, k) {
    B.at(x, y, z, 0, k);
    B.add('sph', 0, -0.4, 0, 8, 2.4, 5, '#f4f8fc');
  };

  // ==================================================================== interiors
  /* A room's far walls (cutaway): the back wall and the side wall away from
     the camera, with windows (lit or showing the night), skirting, a picture
     rail.  ``w`` x ``d`` floor centred on x, z; the back wall at -d/2 in the
     room's frame (turned by yaw so it faces the camera). */
  K.room = function (B, x, y, z, yaw, w, d, h, o) {
    o = o || {};
    var wall = o.wall || '#b8a888', trim = o.trim || '#e8dcc0';
    B.at(x, y, z, yaw, 1);
    if (o.floor !== false) B.box(0, -0.2, 0, w, 0.2, d, o.floorCol || '#8a5a3a', { dec: o.floorDec || null });
    B.box(0, 0, -d / 2, w, h, 0.6, wall);
    B.box(0, 0, -d / 2 + 0.35, w, 1.2, 0.2, trim);
    B.box(0, h * 0.68, -d / 2 + 0.35, w, 0.25, 0.15, trim);
    var n = o.windows === undefined ? Math.max(1, Math.round(w / 9)) : o.windows;
    for (var i = 0; i < n; i++) {
      var px = -w / 2 + (i + 0.5) * w / n;
      B.box(px, h * 0.25, -d / 2 + 0.32, 4, h * 0.5, 0.2, trim);
      B.box(px, h * 0.25 + 0.3, -d / 2 + 0.4, 3.4, h * 0.5 - 0.6, 0.2, o.glass || '#2a3a5a', o.glassLit ? { m: 'neon', glow: 0.3 } : { m: 'glass' });
    }
    if (o.side !== false) {
      var sx = (o.side === 'left' ? -1 : 1) * w / 2;
      B.box(sx, 0, 0, 0.6, h, d, shade(wall, -0.08));
      B.box(sx - Math.sign(sx) * 0.35, 0, 0, 0.2, 1.2, d, trim);
    }
  };
  K.rug = function (B, x, y, z, yaw, w, d, col, col2) {
    B.at(x, y, z, yaw, 1);
    B.box(0, 0, 0, w, 0.12, d, col || '#8a2a3a');
    B.box(0, 0.12, 0, w * 0.8, 0.04, d * 0.8, col2 || '#c89a4a');
    B.box(0, 0.16, 0, w * 0.74, 0.04, d * 0.74, col || '#8a2a3a');
  };
  K.sofa = function (B, x, y, z, yaw, k, col) {
    col = col || '#6a3a4a';
    B.at(x, y, z, yaw, k);
    B.add('rbox', 0, 1.0, 0, 6.4, 1.4, 2.6, col);
    B.add('rbox', 0, 2.2, -1.0, 6.4, 2.4, 0.8, col);
    B.add('rbox', -3.0, 1.8, 0, 0.8, 1.6, 2.6, col);
    B.add('rbox', 3.0, 1.8, 0, 0.8, 1.6, 2.6, col);
  };
  K.armchair = function (B, x, y, z, yaw, k, col) {
    col = col || '#4a6a8a';
    B.at(x, y, z, yaw, k);
    B.add('rbox', 0, 1.0, 0, 2.8, 1.4, 2.6, col);
    B.add('rbox', 0, 2.3, -1.0, 2.8, 2.6, 0.7, col);
    B.add('rbox', -1.3, 1.8, 0, 0.6, 1.4, 2.6, col);
    B.add('rbox', 1.3, 1.8, 0, 0.6, 1.4, 2.6, col);
  };
  K.table = function (B, x, y, z, yaw, w, d, h, col, cloth) {
    B.at(x, y, z, yaw, 1);
    col = col || '#6a4228';
    B.box(0, h - 0.3, 0, w, 0.3, d, cloth || col);
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (p) { B.box(p[0] * (w / 2 - 0.3), 0, p[1] * (d / 2 - 0.3), 0.3, h - 0.3, 0.3, col); });
  };
  K.chair = function (B, x, y, z, yaw, col) {
    B.at(x, y, z, yaw, 1);
    col = col || '#6a4228';
    B.box(0, 1.4, 0, 1.6, 0.25, 1.6, col);
    B.box(0, 1.65, -0.7, 1.6, 2, 0.2, col);
    [[-0.65, -0.65], [0.65, -0.65], [-0.65, 0.65], [0.65, 0.65]].forEach(function (p) { B.box(p[0], 0, p[1], 0.2, 1.4, 0.2, col); });
  };
  K.bookshelf = function (B, x, y, z, yaw, k, r, w, h) {
    w = w || 6; h = h || 8;
    B.at(x, y, z, yaw, k);
    B.box(0, 0, 0, w, h, 1.4, '#4a2e1a');
    for (var s = 0; s < Math.floor(h / 1.6); s++) {
      var yy = 0.3 + s * 1.6, xx = -w / 2 + 0.4;
      while (xx < w / 2 - 0.5) {
        var bw = 0.3 + r() * 0.3;
        B.box(xx + bw / 2, yy, 0.25, bw, 1.0 + r() * 0.35, 1.0, pick(r, ['#8a2a2a', '#2a4a8a', '#3a6a3a', '#8a6a2a', '#5a2a6a', '#c8a050']));
        xx += bw + 0.03;
      }
    }
  };
  K.fireplace = function (B, x, y, z, yaw, k, lit) {
    B.at(x, y, z, yaw, k);
    B.box(0, 0, 0, 6, 5, 1.6, '#8a7a6a', { st: 1 });
    B.box(0, 5, 0.1, 7, 0.5, 2, '#5a4632');
    B.box(0, 0, 0.5, 3.2, 3, 1.2, '#1a1410');
    if (lit !== false) {
      B.add('flame', -0.5, 1.0, 0.9, 1.0, 1.6, 1.0, '#ff8c1a', { m: 'neon', glow: 1.4 });
      B.add('flame', 0.5, 0.9, 0.9, 0.8, 1.3, 0.8, '#ffd04a', { m: 'neon', glow: 1.6 });
    }
  };
  K.floorLamp = function (B, x, y, z, k, lit) {
    B.at(x, y, z, 0, k);
    B.add('cyl', 0, 0.1, 0, 1.2, 0.2, 1.2, '#3a3a3a');
    B.add('cyl', 0, 3, 0, 0.2, 6, 0.2, '#3a3a3a');
    B.add('cone', 0, 6.4, 0, 2.2, 1.6, 2.2, '#f4e6c8', lit !== false ? { m: 'neon', glow: 0.5 } : null);
  };
  K.chandelier = function (B, x, y, z, k) {
    B.at(x, y, z, 0, k);
    B.add('cyl', 0, 1.5, 0, 0.1, 3, 0.1, '#c9a227');
    B.add('torus', 0, 0, 0, 5, 0.3, 5, '#c9a227', { m: 'metal' });
    for (var i = 0; i < 8; i++) {
      var a = i * Math.PI / 4;
      B.add('sph', Math.sin(a) * 2.4, 0.5, Math.cos(a) * 2.4, 0.5, 0.7, 0.5, '#fff3c0', { m: 'neon', glow: 1 });
    }
  };
  K.painting = function (B, x, y, z, yaw, w, h, col) {
    B.at(x, y, z, yaw, 1);
    B.box(0, 0, 0, w + 0.6, h + 0.6, 0.2, '#c9a227', { m: 'metal' });
    B.box(0, 0.3, 0.12, w, h, 0.1, col || '#3a5a4a');
  };
  K.plant = function (B, x, y, z, k, r) {
    B.at(x, y, z, 0, k);
    B.add('cyl', 0, 0.7, 0, 1.4, 1.4, 1.4, '#a8603a');
    B.add('sph', 0, 2.4, 0, 2.2, 2.4, 2.2, '#3a8a3a');
    B.add('sph', 0.6, 3.2, 0.3, 1.4, 1.6, 1.4, '#4a9a44');
  };
  K.shelfGoods = function (B, x, y, z, yaw, w, r) {
    B.at(x, y, z, yaw, 1);
    B.box(0, 0, 0, w, 6, 2, '#d8dde2');
    for (var s = 0; s < 3; s++) {
      for (var i = -w / 2 + 0.8; i < w / 2 - 0.4; i += 1.1) {
        B.box(i, 0.4 + s * 1.9, 0.5, 0.9, 1.4, 0.9, pick(r, ['#c4281c', '#2f6aa8', '#e8b23a', '#3a8a5a', '#f08a2a', '#8a3ab8']));
      }
    }
  };
  K.columns = function (B, x, y, z, yaw, n, gap, h, col) {
    B.at(x, y, z, yaw, 1);
    for (var i = 0; i < n; i++) {
      var px = -(n - 1) * gap / 2 + i * gap;
      B.add('cyl', px, h / 2, 0, 1.6, h, 1.6, col || '#e8dcc0');
      B.box(px, h, 0, 2.4, 0.7, 2.4, K.shade(col || '#e8dcc0', -0.1));
      B.box(px, 0, 0, 2.4, 0.7, 2.4, K.shade(col || '#e8dcc0', -0.1));
    }
  };
})(window);
