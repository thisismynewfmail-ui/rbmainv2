/* The thumbnail studio's set kit: the pieces every map's set is built from.

   The key art's way (image_out_mat): a set is built like a film set, only
   what the camera sees but all of it, out of the game's own studded
   plastic, meshes and texture painters.  A Builder places pieces in a local
   frame (x across, y up, z out of the front, turned by ``yaw`` and scaled
   by ``k``); each piece below builds one thing -- a tree, a storefront, a
   galleon, a floating island -- in its own frame, so a set can drop them
   anywhere, at any size, facing anywhere.

   Pieces are grouped: nature, water, towns, the frontier, industry and
   railways, the sea, the sky, fairs, night and spook, space, interiors. */
(function (global) {
  'use strict';

  function Builder(list) { this.parts = list; this.at(0, 0, 0, 0, 1); }
  Builder.prototype.at = function (x, y, z, yaw, k) {
    this.o = [x, y, z]; this.yaw = yaw || 0; this.k = k === undefined ? 1 : k;
    this.c = Math.cos(this.yaw); this.s = Math.sin(this.yaw);
    return this;
  };
  Builder.prototype.point = function (x, y, z) {
    var k = this.k;
    x *= k; y *= k; z *= k;
    return [this.o[0] + x * this.c + z * this.s, this.o[1] + y, this.o[2] - x * this.s + z * this.c];
  };
  Builder.prototype.add = function (t, x, y, z, sx, sy, sz, col, o) {
    var k = this.k;
    var p = { t: t, p: this.point(x, y, z), s: [sx * k, sy * k, sz * k], c: col, set: 1 };
    var r = o && o.r;
    p.r = [r ? r[0] : 0, (r ? r[1] : 0) + this.yaw, r ? r[2] : 0];
    if (o) {
      if (o.st) p.st = 1;
      if (o.m) p.m = o.m;
      if (o.a !== undefined) p.a = o.a;
      if (o.glow) p.glow = o.glow;
      if (o.noShadow) p.noShadow = 1;
      if (o.dec) p.dec = o.dec;
      if (o.dw) p.dw = o.dw;
      if (o.layer) p.layer = o.layer;
    }
    this.parts.push(p);
    return p;
  };
  /* a box standing on y0 (its bottom), centred on x, z */
  Builder.prototype.box = function (x, y0, z, sx, sy, sz, col, o) {
    return this.add((o && o.t) || 'box', x, y0 + sy / 2, z, sx, sy, sz, col, o);
  };

  function rng(seed) {
    var s = (seed >>> 0) || 1;
    return function () {
      s = (s + 0x6D2B79F5) >>> 0;
      var t = s;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function pick(r, list) { return list[Math.floor(r() * list.length) % list.length]; }
  function hexRgb(h) {
    h = String(h || '#888888').replace('#', '');
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
  }
  function rgbHex(c) {
    return '#' + c.map(function (v) { v = Math.max(0, Math.min(255, Math.round(v))); return (v < 16 ? '0' : '') + v.toString(16); }).join('');
  }
  /* lighter (k > 0) or darker (k < 0) */
  function shade(h, k) {
    var c = hexRgb(h);
    return rgbHex(c.map(function (v) { return k >= 0 ? v + (255 - v) * k : v * (1 + k); }));
  }
  function mix(a, b, t) {
    var x = hexRgb(a), y = hexRgb(b);
    return rgbHex([0, 1, 2].map(function (i) { return x[i] + (y[i] - x[i]) * t; }));
  }
  function sign(text, bg, fg, aspect) { return 't~' + text + '~' + bg + '~' + fg + '~' + (aspect || 3).toFixed(2); }

  var K = { Builder: Builder, rng: rng, pick: pick, shade: shade, mix: mix, sign: sign };
  var WOOD = '#7c4c2b', DARKWOOD = '#4f3220', TRUNK = '#5e3b22', IRON = '#3e444b', STONE = '#8a8f96',
      GLASS = '#4a6d90', WIN = '#ffd98a';
  K.C = { WOOD: WOOD, DARKWOOD: DARKWOOD, TRUNK: TRUNK, IRON: IRON, STONE: STONE, GLASS: GLASS, WIN: WIN };

  // ==================================================================== nature
  K.pine = function (B, x, y, z, k, r, cols) {
    cols = cols || ['#1f5a2a', '#24652f', '#1c5226'];
    B.at(x, y, z, r() * 6.28, k);
    B.add('cyl', 0, 1.1, 0, 1.1, 2.2, 1.1, TRUNK);
    [[6.4, 2.3, 1.8], [5.0, 2.1, 3.9], [3.6, 2.0, 5.8], [2.2, 1.7, 7.6]].forEach(function (t, i) {
      B.add('rbox', 0, t[2] + t[1] / 2, 0, t[0], t[1], t[0], cols[i % cols.length], { r: [0, i * 0.4, 0] });
    });
  };
  K.conifer = function (B, x, y, z, k, r, col, snow) {
    B.at(x, y, z, r() * 6.28, k);
    B.add('cyl', 0, 1.2, 0, 0.9, 2.4, 0.9, TRUNK);
    for (var i = 0; i < 3; i++) {
      B.add('cone', 0, 3.4 + i * 2.3, 0, 6 - i * 1.6, 3.6, 6 - i * 1.6, col || '#24502e');
      if (snow) B.add('cone', 0, 4.4 + i * 2.3, 0, (6 - i * 1.6) * 0.55, 1.6, (6 - i * 1.6) * 0.55, '#f2f6fb');
    }
  };
  K.oak = function (B, x, y, z, k, r, col) {
    B.at(x, y, z, r() * 6.28, k);
    B.add('cyl', 0, 2.2, 0, 1.2, 4.4, 1.2, TRUNK);
    col = col || pick(r, ['#2f7d3a', '#3a8a40', '#2a6f35', '#41944a']);
    B.add('sph', 0, 7.2, 0, 7, 6.6, 7, col);
    B.add('sph', 2.0, 6.4, 1.0, 4.0, 3.6, 4.0, shade(col, 0.08));
    B.add('sph', -1.9, 6.7, -0.8, 4.2, 3.8, 4.2, shade(col, -0.08));
  };
  K.autumnTree = function (B, x, y, z, k, r) {
    K.oak(B, x, y, z, k, r, pick(r, ['#c8641e', '#d8902a', '#a83a1e', '#e0b03a']));
  };
  K.palm = function (B, x, y, z, k, r) {
    B.at(x, y, z, r() * 6.28, k);
    var lean = 0.15 + r() * 0.15;
    for (var i = 0; i < 6; i++) {
      B.add('cyl', Math.sin(lean) * i * 1.6, 0.8 + i * 1.6, 0, 1.0 - i * 0.06, 1.7, 1.0 - i * 0.06, i % 2 ? '#8a6a44' : '#7a5a38', { r: [0, 0, -lean] });
    }
    var tx = Math.sin(lean) * 9.6, ty = 9.8;
    for (var j = 0; j < 7; j++) {
      var a = j / 7 * Math.PI * 2;
      B.add('box', tx + Math.sin(a) * 2.2, ty - 0.4, Math.cos(a) * 2.2, 0.9, 0.18, 5, j % 2 ? '#2f8a3a' : '#3a9a44',
            { r: [0.55, a, 0] });
    }
    B.add('sph', tx, ty, 0, 1.2, 1.0, 1.2, '#6a4a2a');
  };
  K.deadTree = function (B, x, y, z, k, r, col) {
    B.at(x, y, z, r() * 6.28, k);
    col = col || '#4a3a30';
    B.add('cyl', 0, 3, 0, 0.9, 6, 0.9, col);
    for (var i = 0; i < 4; i++) {
      var a = i * 1.7 + r();
      B.add('cyl', Math.sin(a) * 1.2, 4.2 + i * 0.8, Math.cos(a) * 1.2, 0.35, 3, 0.35, col, { r: [Math.cos(a) * 0.8, 0, -Math.sin(a) * 0.8] });
    }
  };
  K.bush = function (B, x, y, z, k, r, col) {
    B.at(x, y, z, r() * 6.28, k);
    col = col || pick(r, ['#2f7d3a', '#3a8a40', '#2a6f35']);
    B.add('sph', 0, 0.9, 0, 2.6, 1.9, 2.6, col);
    B.add('sph', 1.1, 0.7, 0.4, 1.7, 1.4, 1.7, shade(col, 0.1));
    B.add('sph', -1.0, 0.75, -0.3, 1.8, 1.4, 1.8, shade(col, -0.1));
  };
  K.rock = function (B, x, y, z, k, r, col) {
    B.at(x, y, z, r() * 6.28, k);
    col = col || '#7d7f84';
    B.add('sph', 0, 0.5, 0, 2.6, 1.6, 2.1, col, { r: [r() * 0.4, 0, r() * 0.4] });
    B.add('sph', 1.1, 0.35, 0.6, 1.5, 1.0, 1.4, shade(col, -0.12));
  };
  K.boulders = function (B, x, y, z, k, r, col) {
    for (var i = 0; i < 4; i++) K.rock(B, x + (r() - 0.5) * 6 * k, y, z + (r() - 0.5) * 6 * k, k * (0.6 + r() * 0.8), r, col);
  };
  K.grass = function (B, x, y, z, k, r, col) {
    B.at(x, y, z, r() * 6.28, k);
    col = col || '#3f8f3a';
    for (var i = 0; i < 5; i++) {
      var a = i * 1.3;
      B.add('cone', Math.sin(a) * 0.4, 0.5, Math.cos(a) * 0.4, 0.28, 1.1 + (i % 3) * 0.3, 0.28, i % 2 ? col : shade(col, 0.15), { r: [Math.cos(a) * 0.3, 0, Math.sin(a) * 0.3] });
    }
  };
  K.flowers = function (B, x, y, z, k, r, cols) {
    cols = cols || ['#ff5a8a', '#ffffff', '#b48cff', '#ff9f43', '#ffd23a'];
    B.at(x, y, z, r() * 6.28, k);
    for (var i = 0; i < 7; i++) {
      var a = r() * 6.28, d = r() * 1.4;
      B.add('cyl', Math.sin(a) * d, 0.45, Math.cos(a) * d, 0.12, 0.9, 0.12, '#3f8f3a');
      B.add('sph', Math.sin(a) * d, 1.0, Math.cos(a) * d, 0.5, 0.36, 0.5, pick(r, cols));
    }
  };
  K.reeds = function (B, x, y, z, k, r) {
    B.at(x, y, z, r() * 6.28, k);
    for (var i = 0; i < 7; i++) {
      var a = r() * 6.28, d = r() * 1.2;
      B.add('cyl', Math.sin(a) * d, 1.4, Math.cos(a) * d, 0.14, 2.8, 0.14, '#6a7a3a', { r: [r() * 0.2, 0, r() * 0.2] });
      if (i % 2) B.add('cyl', Math.sin(a) * d, 2.9, Math.cos(a) * d, 0.3, 0.9, 0.3, '#6a4a2a');
    }
  };
  K.cactus = function (B, x, y, z, k, r) {
    B.at(x, y, z, r() * 6.28, k);
    var col = '#4f8a3a';
    B.add('rbox', 0, 3, 0, 1.4, 6, 1.4, col);
    B.add('rbox', 1.4, 3.2, 0, 1.6, 0.9, 0.9, col);
    B.add('rbox', 1.9, 4.4, 0, 0.9, 2.4, 0.9, col);
    B.add('rbox', -1.3, 2.6, 0, 1.4, 0.8, 0.8, col);
    B.add('rbox', -1.8, 3.6, 0, 0.8, 2.0, 0.8, col);
  };
  K.mushroom = function (B, x, y, z, k, r, col, glow) {
    B.at(x, y, z, r() * 6.28, k);
    B.add('cyl', 0, 1.2, 0, 0.8, 2.4, 0.8, '#efe6d6');
    B.add('hemi', 0, 2.4, 0, 3.2, 1.6, 3.2, col || '#c8302a', glow ? { m: 'neon' } : null);
  };
  K.crystals = function (B, x, y, z, k, r, col) {
    B.at(x, y, z, r() * 6.28, k);
    col = col || '#7ad8ff';
    for (var i = 0; i < 5; i++) {
      var a = i * 1.25, h = 2 + r() * 3;
      B.add('hexprism', Math.sin(a) * 0.8, h / 2, Math.cos(a) * 0.8, 0.8, h, 0.8, i % 2 ? col : shade(col, 0.3),
            { m: 'neon', r: [Math.cos(a) * 0.35, 0, -Math.sin(a) * 0.35], a: 0.9 });
    }
  };
  /* landforms: big, simple, for the backdrop */
  K.hill = function (B, x, y, z, k, col) {
    B.at(x, y, z, 0, k);
    B.add('sph', 0, -3, 0, 40, 18, 32, col || '#3a7a3a');
  };
  K.mountain = function (B, x, y, z, k, col, snow) {
    B.at(x, y, z, 0, k);
    B.add('cone', 0, 18, 0, 46, 36, 46, col || '#6a7280');
    B.add('cone', 9, 12, 6, 30, 24, 30, shade(col || '#6a7280', -0.1));
    if (snow) B.add('cone', 0, 29.5, 0, 17, 13.2, 17, '#eef3f8');
  };
  K.mesa = function (B, x, y, z, k, r, col) {
    col = col || '#b0583a';
    B.at(x, y, z, r() * 6.28, k);
    // wide and low, in bands, with a talus slope at its foot
    var w = 34 + r() * 18, d = 22 + r() * 12, h = 8 + r() * 6;
    B.add('cone', 0, h * 0.25, 0, w * 1.25, h * 0.5, d * 1.25, shade(col, -0.05));
    for (var i = 0; i < 4; i++) {
      var t = i / 4;
      B.box(0, h * 0.3 + h * 0.7 * t, 0, w * (1 - t * 0.06), h * 0.7 / 4 + 0.05, d * (1 - t * 0.06), i % 2 ? col : shade(col, -0.12));
    }
    B.box(0, h, 0, w * 0.82, 0.6, d * 0.82, shade(col, 0.1));
  };
  /* a butte: a tall block of banded rock on a talus of its own rubble,
     stepping in toward its caprock, a broken pinnacle off one shoulder
     (w, h, d in studs, standing on y) */
  K.butte = function (B, x, y, z, w, h, d, r, col) {
    col = col || '#9a5a3a';
    B.at(x, y, z, (r() - 0.5) * 0.5, 1);
    B.add('cone', 0, h * 0.11, 0, w * 1.45, h * 0.22, d * 1.45, shade(col, -0.08));
    var bands = 7, y0 = 0;
    for (var i = 0; i < bands; i++) {
      var t = i / (bands - 1), hh = h * 0.9 / bands;
      var inset = 1 - t * 0.16 - (i % 2) * 0.035;
      B.box((r() - 0.5) * w * 0.05, y0, (r() - 0.5) * d * 0.05, w * inset, hh + 0.08, d * inset, i % 2 ? col : shade(col, -0.13));
      y0 += hh;
    }
    B.box(0, y0, 0, w * 0.86, h * 0.05, d * 0.86, shade(col, 0.1));
    B.box(w * 0.55, 0, d * 0.2, w * 0.22, h * 0.55, d * 0.26, shade(col, -0.05));
    B.box(w * 0.55, h * 0.55, d * 0.2, w * 0.17, h * 0.08, d * 0.2, shade(col, 0.06));
  };
  K.dune = function (B, x, y, z, k, col) {
    B.at(x, y, z, 0, k);
    B.add('sph', 0, -1, 0, 40, 6, 22, col || '#d8b878');
    B.add('sph', 6, -0.6, 4, 22, 4.4, 14, shade(col || '#d8b878', 0.06));
  };
  K.cliff = function (B, x, y, z, yaw, k, col, h) {
    B.at(x, y, z, yaw, k);
    col = col || '#7a7068';
    h = h || 24;
    for (var i = 0; i < 6; i++) {
      B.box(-15 + i * 6, 0, (i % 2) * 2, 6.5, h - (i % 3) * 4, 8, i % 2 ? col : shade(col, -0.08));
    }
    B.box(0, h - 1, 1, 38, 1.5, 10, '#4f7a3a');
  };
  K.iceberg = function (B, x, y, z, k, r) {
    B.at(x, y, z, r() * 6.28, k);
    B.add('cone', 0, 4, 0, 14, 12, 11, '#e8f4ff', { r: [0, 0, 0.1] });
    B.add('cone', 4, 2.5, 2, 8, 7, 7, '#cfe6f8');
  };

  // ==================================================================== water
  K.water = function (parts, cx, y, cz, w, d, col, o) {
    o = o || {};
    parts.push({ t: 'box', p: [cx, y - 0.5, cz], s: [w, 1, d], c: col || '#2f6fb8', m: 'glass', a: o.a || 0.88, set: 1 });
    parts.push({ t: 'box', p: [cx, y - 3, cz], s: [w, 2, d], c: o.deep || shade(col || '#2f6fb8', -0.45), set: 1 });
  };
  K.foam = function (B, x, y, z, k, r) {
    B.at(x, y, z, r() * 6.28, k);
    for (var i = 0; i < 4; i++) B.add('cyl', (r() - 0.5) * 4, 0.05, (r() - 0.5) * 4, 1.4 + r() * 2, 0.06, 0.5 + r(), '#f4fbff', { a: 0.75 });
  };
  K.lilypad = function (B, x, y, z, k, r) {
    B.at(x, y, z, r() * 6.28, k);
    B.add('cyl', 0, 0.06, 0, 2.4, 0.1, 2.4, '#3f8f3a');
    if (r() < 0.4) B.add('flower', 0.4, 0.4, 0, 0.9, 0.7, 0.9, '#ffb3d8');
  };

  global.SetKit = K;
})(window);
