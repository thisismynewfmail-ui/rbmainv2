/* CLOUD ANGLER -- places: the slab of world a map is cut out of, floors with
   holes in them, rooms, the people at home, and the light at every depth.
   (The guide for maps at the top of cloud_angler.js says how to use it.) */
(function (global) {
  'use strict';
  var PK = global.PK, CA = PK.CA = PK.CA || {}, W = CA.World.prototype, T = CA.T;
  var clamp = PK.clamp, lerp = PK.lerp, TAU = PK.TAU, PI = Math.PI, HALF = PI / 2;
  var abs = Math.abs, min = Math.min, max = Math.max, sin = Math.sin, cos = Math.cos;
  var shade = PK.color.shade, mix = PK.color.mix;

  var CREAM = '#FFF1D6', LIP = '#FFC845';

  // ================================================================ the paint
  /* Soft light and soft shade, as stickers: what makes a box a room. */
  function painter(name, fn) { if (global.Textures && Textures.registerPainter) Textures.registerPainter('ca_' + name, fn); }
  function blob(rgb, core) {
    return function (c) {
      var S = 128, g = c.createRadialGradient(S / 2, S / 2, 2, S / 2, S / 2, S / 2 - 2);
      g.addColorStop(0, 'rgba(' + rgb + ',' + (core || 1) + ')'); g.addColorStop(0.35, 'rgba(' + rgb + ',' + (core || 1) * 0.62 + ')');
      g.addColorStop(0.7, 'rgba(' + rgb + ',' + (core || 1) * 0.18 + ')'); g.addColorStop(1, 'rgba(' + rgb + ',0)');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
    };
  }
  painter('warm', blob('255,214,130')); painter('white', blob('255,255,255')); painter('gold', blob('255,200,40')); painter('cool', blob('150,214,255'));
  painter('dark', blob('16,14,30'));
  /* shade that falls from an edge: dark at the top of the sticker, gone at the foot */
  painter('fall', function (c) {
    var g = c.createLinearGradient(0, 0, 0, 128);
    g.addColorStop(0, 'rgba(14,12,34,0.85)'); g.addColorStop(0.3, 'rgba(14,12,34,0.42)'); g.addColorStop(1, 'rgba(14,12,34,0)');
    c.fillStyle = g; c.fillRect(0, 0, 128, 128);
  });
  /* light standing in a hole */
  painter('beam', function (c) {
    for (var x = 0; x < 128; x += 1) {
      var e = Math.pow(sin((x + 0.5) / 128 * PI), 0.8), g = c.createLinearGradient(0, 128, 0, 0);
      g.addColorStop(0, 'rgba(255,226,140,' + 0.95 * e + ')'); g.addColorStop(0.4, 'rgba(255,216,120,' + 0.42 * e + ')'); g.addColorStop(1, 'rgba(255,216,120,0)');
      c.fillStyle = g; c.fillRect(x, 0, 1, 128);
    }
  });

  // =============================================================== a whole map
  /* What a map leaves out is filled in from here -- and a map that has not
     been written yet is this, with its own name on it. */
  CA.PLAIN = {
    look: { sky: { top: '#4FA3F0', horizon: '#CFEBFF', bottom: '#BFE2FB', sun: [-0.45, 0.72, 0.53], clouds: 0.7 }, sun: '#FFF6E0', shadow: 0.55, fog: { near: 150, far: 520 } },
    cut: '#8893A8', edge: CREAM, top: '#A9B4C6', wall: '#C5CEDC', every: 9, difficulty: 2, music: { style: 'swing', key: 'G', bpm: 108, seed: 1 },
    floors: [[-134, [[-10, 6], [6, 6]]], [-168, [[-13, 5], [3, 5]]], [-200, [[-6, 6], [12, 6]]], [-244, [[8, 6]]], [-298, [[-8, 7]]], [-350, [[0, 8]]], [-420, [[7, 7]]]],
    fill: [{ dress: 'goose', k: 'drift', band: 'ST' }, { dress: 'kite', k: 'swing', band: 'ST' }, { dress: 'crow', k: 'drift' }, { dress: 'crow', k: 'swing' }],
    things: [
      { id: 'hat', name: 'Bowler Hat', tag: 'common', kg: 0.2, air: 'drift', size: 3, says: 'Blew off.', build: function (b) { b.put('hat', 0, 0, 0, { kind: 'bowler' }); } },
      { id: 'mug', name: 'Mug', tag: 'common', kg: 0.4, air: 'drop', size: 2.6, says: 'Still warm.', build: function (b) { b.put('mug', 0, 0, 0); } },
      { id: 'book', name: 'Book', tag: 'common', kg: 0.5, air: 'drop', size: 2.8, says: 'Overdue.', build: function (b) { b.put('book', 0, 0, 0); } },
      { id: 'brolly', name: 'Umbrella', tag: 'common', kg: 0.6, air: 'drift', size: 3.4, says: 'Opens by itself.', build: function (b) { b.put('umbrella', 0, 0, 0); } },
      { id: 'kettle', name: 'Kettle', tag: 'uncommon', kg: 1.4, air: 'drop', size: 3, says: 'Cross.', build: function (b) { b.put('kettle', 0, 0, 0); } },
      { id: 'teddy', name: 'Teddy', tag: 'uncommon', kg: 0.6, air: 'bounce', size: 3.2, says: 'Pleased to see you.', build: function (b) { b.put('teddy', 0, 0, 0); } },
      { id: 'guitar', name: 'Guitar', tag: 'uncommon', kg: 3, air: 'drop', size: 4, says: 'One string short.', build: function (b) { b.put('guitar', 0, 0, 0); } },
      { id: 'globe', name: 'Globe', tag: 'rare', kg: 1.2, air: 'drop', size: 3, says: 'You are here.', build: function (b) { b.put('globe', 0, 0, 0); } },
      { id: 'cake', name: 'Cake', tag: 'rare', kg: 2, air: 'drop', size: 3, says: 'Somebody is missing this.', build: function (b) { b.put('cake', 0, 0, 0); } },
      { id: 'sock', name: 'Odd Sock', tag: 'sock', kg: 0.05, air: 'drift', size: 3, says: 'One of two.', build: function (b) { CA.sock(b, CA.SOCKS[0]); } },
      { id: 'chair', name: 'Armchair', tag: 'big', kg: 60, air: 'drop', size: 6.4, says: 'Comfortable.', build: function (b) { b.put('armchair', 0, 0, 0); } },
      { id: 'ufo', name: 'A Small UFO', tag: 'legend', kg: 310, air: 'drop', size: 7, says: 'Asked for directions.', build: function (b) { b.put('ufo', 0, 0, 0); } }
    ]
  };
  CA.whole = function (map, id) {
    var o = {}, k;
    for (k in CA.PLAIN) o[k] = CA.PLAIN[k];
    for (k in map) if (map[k] !== undefined && map[k] !== null) o[k] = map[k];
    if (map.look) o.look = map.look;
    o.id = id;
    o.floors = (o.floors || []).slice();
    if (!o.floors.some(function (f) { return abs(f[0]) >= T.deep - 1; })) o.floors.push([(o.up ? 1 : -1) * T.deep, [], { last: 1, th: 4 }]);
    return o;
  };

  // ==================================================================== floors
  /* A floor, sawn: its top, its cut face with the cream line that means
     "this is solid", and a bright lip round every hole. */
  W.paintFloor = function (f) {
    var w = this, d = w.def, s = w.s, parts = [], H = w.half + (f.wide === undefined ? 0 : f.wide), xs = [-H], i, a, c, back = f.back || 10, cut = f.cut || d.cut, top = f.top || d.top || cut, th = f.th, y = s * f.d, k;
    if (f.group) { f.group.free(); f.group = null; }
    if (f.bare || f.off) return;
    f.holes.slice().sort(function (p, q) { return p.x - q.x; }).forEach(function (h) { if (!h.shut) xs.push(h.x - h.w / 2, h.x + h.w / 2); });
    xs.push(H);
    function put(t, x, yy, z, sx, sy, sz, col, o) { var p = { t: t, p: [x, yy, z], s: [sx, sy, sz], c: col }; for (var q in o) p[q] = o[q]; parts.push(p); }
    for (i = 0; i < xs.length; i += 2) {
      a = max(-H, xs[i]); c = min(H, xs[i + 1]);
      if (c - a <= 0.05) continue;
      var mx = (a + c) / 2, wd = c - a;
      put('box', mx, y + s * th / 2, (1.4 - back) / 2, wd, th, back + 1.4, top, { st: s < 0 ? 1 : 0 });
      put('box', mx, y + s * (th / 2 + 0.2), 1.44, wd, th - 0.4, 0.14, cut, { glow: 0.12 });
      put('box', mx, y + s * 0.2, 1.5, wd, 0.42, 0.18, d.edge, { glow: 0.45 });
      // courses in the cut, so it is made of something
      for (k = a + 1.6 + (i % 3) * 0.7; k < c - 1.2; k += f.grain || 3.3) put('box', k, y + s * (th * 0.62), 1.52, 1.5, min(0.5, th * 0.2), 0.08, shade(cut, (Math.round(k * 7) % 2 ? 1 : -1) * 0.13), { glow: 0.12 });
      if (xs[i] > -H) { put('box', a + 0.16, y + s * th / 2, 1.5, 0.34, th, 0.24, LIP, { glow: 0.6 }); put('box', a + 0.05, y + s * th / 2, -3.6, 0.12, th - 0.1, 9.8, shade(LIP, -0.12), { glow: 0.45 }); }
      if (xs[i + 1] < H) { put('box', c - 0.16, y + s * th / 2, 1.5, 0.34, th, 0.24, LIP, { glow: 0.6 }); put('box', c - 0.05, y + s * th / 2, -3.6, 0.12, th - 0.1, 9.8, shade(LIP, -0.12), { glow: 0.45 }); }
    }
    f.group = w.g.group(parts);
  };
  /* everything a hole says about itself: warm light, dust going up, and on a
     first visit three little arrows */
  W.drawHoles = function (g) {
    var w = this, i, j, k, f, h, y, s = w.s, e = w.edge, t = w.t, near, a, down = w.phase === 'drop' || w.phase === 'perch' || w.phase === 'fly', d = w.d;
    if (!down) return;
    for (i = 0; i < w.floors.length; i++) {
      f = w.floors[i];
      if (f.off || f.quiet) continue;
      y = s * f.d;
      if (y < e.y0 - 6 || y > e.y1 + 10) continue;
      near = w.phase === 'drop' ? clamp(1 - (f.d - d - 14) / 26, 0, 1) * clamp((f.d - d + 3) / 4, 0, 1) : 0.6;
      if (near <= 0.02) continue;
      for (j = 0; j < f.holes.length; j++) {
        h = f.holes[j];
        if (h.shut) continue;
        a = near * (w.open(h) ? 1 : 0.16);
        g.shape('box', h.x, y - s * 3.4, -1.9, h.w * 1.12, 7.4, 0.02, '#ffffff', { a: -0.62 * a, dec: 'ca_beam', glow: 1, rz: s > 0 ? PI : 0 });
        for (k = 0; k < 5; k++) {
          var u = PK.mod(t * (0.22 + k * 0.03) + k * 0.37 + j * 0.2, 1);
          g.shape('box', h.x + sin(k * 7.3 + t * 0.8) * h.w * 0.38, y - s * (u * 9 - 1.4), -0.6 + k * 0.2, 0.2, 0.2, 0.2, '#ffe9a8', { a: (1 - u) * a * 0.95, glow: 1, rz: t + k });
        }
        if (w.arrows && w.open(h)) for (k = 0; k < 3; k++) {
          var b = sin(t * 5 - k * 0.9), yy = y + s * (k * 1.05 - 0.2 + b * 0.18);
          g.shape('chevron', h.x, yy, 0.6, 1.7, 1.1, 0.3, '#ffffff', { a: near * (0.55 + 0.4 * b) * 0.9, glow: 1, rz: s < 0 ? PI : 0 });
        }
      }
    }
  };

  // ================================================================== dressing
  /* Stretches of scenery, baked when they are wanted.  def.place is a list of
     [from, to, function (b, w) {...}]: b is a PK.kit builder in the map's own
     studs -- y is the renderer's, so 134 studs down is y = -134 -- with these
     extra ways of putting things (all chain unless they give something back). */
  var PLACE = {
    /* the back of a room, from x0 to x1 and y0 (floor) to y1 (ceiling):
       o.paper [wall, pattern], o.kind stripes | dots | panels | bricks | tiles
       | plain, o.skirt (skirting board), o.lamp (where a pool of light hangs:
       [x, y, size]), o.z (-9.4) */
    room: function (x0, x1, y0, y1, o) {
      var b = this, z = o && o.z || -9.4, w = x1 - x0, h = y1 - y0, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, i, j, p, n;
      o = o || {};
      p = o.paper || ['#c9b38a', '#d8c59c'];
      var G = { glow: o.glow === undefined ? 0.34 : o.glow };
      b.add('box', cx, cy, z, w, h, 0.5, p[0], G);
      if (o.kind === 'stripes') { n = Math.round(w / (o.gap || 2)); for (i = 0; i < n; i++) b.add('box', x0 + (i + 0.5) * w / n, cy, z + 0.28, w / n * 0.42, h, 0.06, p[1], G); }
      else if (o.kind === 'dots') { for (j = 0; j * 2.6 < h - 1; j++) for (i = 0; i * 2.6 < w - 1; i++) b.add(o.shape || 'box', x0 + 1.4 + i * 2.6 + (j % 2) * 1.3, y0 + 2.6 + j * 2.6, z + 0.3, 0.8, 0.8, 0.08, p[1], { glow: G.glow, r: o.shape ? null : [0, 0, PI / 4] }); }
      else if (o.kind === 'panels') { n = max(1, Math.round(w / 4)); for (i = 0; i < n; i++) { b.add('box', x0 + (i + 0.5) * w / n, y0 + h * 0.24, z + 0.3, w / n * 0.8, h * 0.36, 0.14, p[1], G); b.add('box', x0 + (i + 0.5) * w / n, y0 + h * 0.24, z + 0.4, w / n * 0.62, h * 0.24, 0.12, shade(p[1], -0.08), G); } }
      else if (o.kind === 'bricks') { for (j = 0; j * 1.5 < h - 0.6; j++) for (i = 0; i * 4.4 < w; i++) if (PK.hash1(i * 3.1 + j * 7.7 + x0) < 0.62) b.add('box', min(x1 - 0.9, x0 + 1.2 + i * 4.4 + (j % 2) * 2.2), y0 + 0.9 + j * 1.5, z + 0.28, 1.9, 0.95, 0.12, PK.hash1(i + j * 5.3) < 0.5 ? p[1] : shade(p[0], -0.1), G); }
      else if (o.kind === 'tiles') { n = Math.round(w / 1.6); for (j = 0; j < 3; j++) for (i = 0; i < n; i++) if ((i + j) % 2) b.add('box', x0 + (i + 0.5) * w / n, y0 + 0.9 + j * 1.5, z + 0.28, w / n * 0.94, 1.42, 0.08, p[1], G); }
      if (o.skirt !== 0) { b.box(cx, y0, z + 0.4, w, 0.95, 0.4, o.skirt || '#f3ead6', G); if (o.rail) b.box(cx, y0 + h * (o.rail === 1 ? 0.45 : o.rail), z + 0.4, w, 0.32, 0.3, o.skirt || '#f3ead6', G); }
      // the ceiling's own shade, and the corners'
      b.add('box', cx, y1 - min(3.2, h * 0.3), z + 0.62, w, min(6.4, h * 0.6), 0.02, '#ffffff', { a: -0.62, dec: 'ca_fall' });
      if (o.lamp) b.glow(o.lamp[0], o.lamp[1], z + 0.7, o.lamp[2] || 12, o.lamp[2] || 12, 'warm', 0.75);
      return b;
    },
    /* a wall between two rooms, set back so that he goes past in front of it */
    party: function (x, y0, y1, col, o) { var w = o && o.w || 0.9; this.add('box', x, (y0 + y1) / 2, -6.2, w, y1 - y0, 7, col || '#d9cbb0', { glow: 0.22 }); this.add('box', x, (y0 + y1) / 2, -2.66, w * 0.7, y1 - y0, 0.1, shade(col || '#d9cbb0', 0.25), { glow: 0.3 }); return this; },
    /* soft light or shade on something flat: warm white gold cool dark fall */
    glow: function (x, y, z, w, h, kind, a) { this.add('box', x, y, z, w, h, 0.02, '#ffffff', { a: -(a === undefined ? 0.7 : a), dec: 'ca_' + (kind || 'warm'), glow: 1 }); return this; },
    /* a lamp on a flex, lit, with its pool of light on the wall behind */
    lamp: function (x, y, len, col, o) {
      o = o || {};
      var z = o.z === undefined ? -4 : o.z;
      this.up('box', x, y - len, z, 0.12, len, 0.12, '#3a3340'); this.add('hemi', x, y - len - 0.3, z, 2.2, 1.1, 2.2, col || '#E8503A', { glow: 0.3 }); this.add('sph', x, y - len - 0.62, z, 0.9, 0.8, 0.9, '#fff3c0', { glow: 1 });
      return this.glow(x, y - len - 1.6, -8.6, o.size || 13, o.size || 11, o.kind || 'warm', o.a === undefined ? 0.62 : o.a);
    },
    /* solid ground in the slice, sawn like a floor is */
    ground: function (x0, x1, y0, y1, col, o) {
      var b = this, w = x1 - x0, h = y1 - y0, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
      o = o || {};
      b.add('box', cx, cy, -4.3, w, h, 11.4, col, { glow: 0.1 });
      if (o.edge !== 0) { [[x0, 1], [x1, -1]].forEach(function (q) { b.add('box', q[0] + q[1] * 0.16, cy, 1.5, 0.32, h, 0.16, o.edge || CREAM, { glow: 0.45 }); }); }
      return b;
    },
    /* the earth either side of the slice, for wide screens, with odds and ends in it */
    flanks: function (y0, y1, col, o) {
      var b = this, h = y1 - y0, H = b.half || 20, r = PK.rng(abs(Math.round(y0 * 3)) + 5), i;
      o = o || {};
      [-1, 1].forEach(function (s) {
        b.add('box', s * (H + 22), (y0 + y1) / 2, -4.3, 44, h, 11.4, col, { glow: 0.08 });
        b.add('box', s * (H + 0.18), (y0 + y1) / 2, 1.5, 0.36, h, 0.16, o.edge || CREAM, { glow: 0.45 });
        if (o.bits !== 0) for (i = 0; i < h / 3.2; i++) { var k = r.range(0.7, 2.2), dark = r() < 0.6; b.add(o.bit || 'rbox', s * (H + r.range(1.6, 34)), r.range(y0 + 1, y1 - 1), 1.42, k * 1.5, k * 0.7, 0.24, shade(o.bitCol || col, dark ? -0.16 : 0.14), { glow: 0.08, r: [0, 0, r.range(-0.2, 0.2)] }); }
      });
      return b;
    },
    /* clouds to fall past: o.n of them, o.z [near, far], o.col */
    clouds: function (y0, y1, o) {
      var b = this, i, r = PK.rng(abs(Math.round(y0)) + 11);
      o = o || {};
      for (i = 0; i < (o.n || 5); i++) {
        var z = r.range(o.z ? o.z[1] : -70, o.z ? o.z[0] : -16), s = z < -30 ? 1.7 : 1, x = r.range(-1, 1) * (26 - z * 0.62);
        b.put(r() < 0.6 ? 'cloud' : 'cloudLong', x, lerp(y0, y1, (i + r()) / (o.n || 5)), z, { k: r.range(0.7, 1.25) * s, col: o.col ? r.pick([].concat(o.col)) : '#ffffff' });
      }
      return b;
    },
    /* Somebody at home.  o: who ('friend' i, or a mannequin's {top, legs, skin,
       body, hat}), pose, yaw, k (size), hold (parts), face, act: fn(a, dt, w, me) */
    person: function (x, y, z, o) { var q = { x: x, y: y, z: z, o: o || {} }; this.folk.push(q); return q; },
    /* an animal that minds its own business: kind as PK.animal has them */
    beast: function (kind, x, y, z, o) { var q = { x: x, y: y, z: z, beast: kind, o: o || {} }; this.folk.push(q); return q; },
    /* something of your own that moves: fn(g, dt, w) every frame it is in view */
    moving: function (y, fn) { this.live.push({ y: y, fn: fn }); return this; }
  };
  CA.PLACE = PLACE;

  W.dress = function () {
    var w = this, list = w.def.place || CA.greyPlace(w), i;
    w.chunks = list.map(function (q) { return { a: abs(q[0]), b: abs(q[1]), fn: q[2], far: q[3], made: false, folk: [], live: [] }; });
    w.floors.forEach(function (f) { w.paintFloor(f); });
    // what will be seen first is made now, the rest a piece at a time while you sit there
    for (i = 0; i < w.chunks.length; i++) if (w.chunks[i].a < (w.arrive ? 300 : 40)) w.bake(w.chunks[i]);
  };
  W.bake = function (c) {
    var w = this, g = w.g, b, k, cast = [], still = [], key = w.id + ':' + c.a + ':' + (c.tag || '');
    if (c.made) return;
    c.made = true;
    b = PK.kit(Math.round(c.a) + 7);
    for (k in PLACE) b[k] = PLACE[k];
    b.folk = c.folk; b.live = c.live; b.half = w.half; b.y0 = w.s * c.b; b.y1 = w.s * c.a; b.few = 1;
    c.fn(b, w);
    void key;
    var most = b.most === undefined ? 2 : b.most;
    b.parts.forEach(function (p) { if (p.mv === undefined || most === 0) (p.p[2] < -9 || (p.a !== undefined && p.a < 0.99) ? still : cast).push(p); });
    c.groups = [g.group(cast), g.group(still, { cast: false })];
    if (most && b.movers.length) { var bb = { parts: b.parts.filter(function (p) { return p.mv !== undefined; }), movers: b.movers, marks: [] }; c.stage = PK.Kit.stage(g, bb, { most: most }); }
    c.folk.forEach(function (q) { q.c = c; });
    c.seen = false;
  };
  /* scenery that changes under you: everything from this depth down is thrown
     away and dressed again */
  W.redress = function (from, place) {
    var w = this;
    w.chunks = w.chunks.filter(function (c) {
      if (c.a < from) return true;
      if (c.groups) c.groups.forEach(function (q) { q.free(); });
      if (c.stage) c.stage.free();
      return false;
    });
    place.forEach(function (q) { if (abs(q[0]) >= from) w.chunks.push({ a: abs(q[0]), b: abs(q[1]), fn: q[2], far: q[3], made: false, folk: [], live: [], tag: 'x' }); });
    w.floors.forEach(function (f) { if (f.d >= from) w.paintFloor(f); });
  };
  /* grey blocks, for a map that has no scenery of its own yet */
  CA.greyPlace = function (w) {
    var out = [], f = w.floors, i, d = w.def;
    if (w.def.place) return w.def.place;
    out.push([0, 130, function (b) { b.clouds(-4, -120, { n: 9 }); }]);
    for (i = 0; i < f.length - 1; i++) (function (a, c, n) {
      out.push([a.d, c.d, function (b) {
        var y0 = w.s * c.d, y1 = w.s * (a.d + a.th), lo = min(y0, y1), hi = max(y0, y1), col = n % 2 ? d.wall : mix(d.wall, d.cut, 0.25);
        b.room(-20, 20, lo, hi, { paper: [col, shade(col, 0.12)], kind: 'dots', lamp: [n % 2 ? -8 : 9, (lo + hi) / 2 + 2, 18] });
        b.flanks(lo - 2, hi, d.cut);
      }]);
    })(f[i], f[i + 1], i);
    return out;
  };

  // ============================================================= people at home
  W.wake = function (q) {
    var w = this, o = q.o, a;
    if (q.beast) {
      a = PK.animal(q.beast, o.seed || Math.round(q.x * 7 + 50), { size: o.k || 1 });
      if (!a) return;
      if (a.face) a.face(o.yaw || 0); else { a.yaw = o.yaw || 0; }
      q.a = a; a.pos = [q.x, q.y, q.z];
      return;
    }
    if (typeof o.who === 'number') a = w.ctx.actor(o.who, { scale: o.k || 0.85 });
    else { var m = {}, k; for (k in o.who) m[k] = o.who[k]; m.scale = o.k || 0.85; a = PK.mannequin(m); }
    a.pos = [q.x, q.y, q.z]; a.yaw = o.yaw || 0; a.seed = PK.hash1(q.x * 3.7 + q.y) * 9;
    if (o.pose) a.to(o.pose, 0);
    if (o.face) a.face(o.face);
    if (o.hold) a.hold(o.hold, { hand: 'R' });
    if (o.roll) a.roll = o.roll;
    q.a = a;
  };
  W.live = function (dt, real) {
    var w = this, e = w.edge, i, c, y0, y1, pad, vis;
    if (!e) return;
    if (!w.baking || w.t > w.baking) {
      for (i = 0; i < w.chunks.length; i++) if (!w.chunks[i].made && (w.phase !== 'drop' || w.chunks[i].a < w.d + 110)) { w.bake(w.chunks[i]); w.baking = w.t + 0.07; break; }
    }
    for (i = 0; i < w.chunks.length; i++) {
      c = w.chunks[i];
      if (!c.made) continue;
      y0 = min(w.s * c.a, w.s * c.b); y1 = max(w.s * c.a, w.s * c.b); pad = c.far || 4;
      vis = y1 + pad > e.y0 && y0 - pad < e.y1;
      if (vis !== c.vis) { c.vis = vis; c.groups.forEach(function (g) { g.visible = vis; }); if (c.stage) { c.stage.still.visible = vis; c.stage.movers.forEach(function (m) { m.group.visible = vis; }); } }
      if (!vis) continue;
      if (c.stage) c.stage.update(dt);
      c.folk.forEach(function (q) {
        q.on = q.y > e.y0 - 8 && q.y < e.y1 + 6 && q.x > e.x0 - 7 && q.x < e.x1 + 7;
        if (!q.on) return;
        if (!q.a) w.wake(q);
        if (!q.a) return;
        q.t = (q.t || 0) + dt;
        if (q.beast) { if (q.o.act) q.o.act(q.a, dt, w, q); else if (q.a.bird) q.a.go([q.x, q.y, q.z], dt, { look: sin(w.t + q.x) }); else q.a.go([q.x, q.y, q.z], dt, { graze: q.o.graze || 0 }); }
        else { q.a.beat = w.beat || 0; if (q.o.act) q.o.act(q.a, dt, w, q); q.a.update(dt); }
      });
    }
    w.floors.forEach(function (f) { if (f.group) f.group.visible = w.s * f.d > e.y0 - 6 && w.s * f.d < e.y1 + 6; });
    w.lights();
    void real;
  };
  W.drawPlace = function (g, dt) {
    var w = this;
    w.chunks.forEach(function (c) {
      if (!c.vis) return;
      c.folk.forEach(function (q) { if (q.on && q.a) q.a.draw(g, q.beast ? undefined : { plain: true }); });
      c.live.forEach(function (q) { var y = q.y; if (y > w.edge.y0 - 14 && y < w.edge.y1 + 14) q.fn(g, dt, w); });
    });
  };

  // ================================================================= the light
  /* def.looks: [[depth, look], ...], each good from its depth until the next,
     crossing over in the last ``ease`` studs (10). */
  W.lights = function () {
    var w = this, L = w.def.looks, d = clamp(-w.s * -w.midY * w.s * w.s, -1e6, 1e6), i, a, b, t, key;
    if (w.lit) return;                               // a twist is holding the switch
    if (!L) { if (!w.lookKey) { w.g.look(w.def.look); w.lookKey = 1; } return; }
    d = w.s * w.midY;
    for (i = 0; i < L.length - 1 && abs(L[i + 1][0]) < d + 5; i++);
    a = i ? L[i - 1][1] : L[i][1]; b = L[i][1];
    t = i ? clamp((d + 5 - abs(L[i][0])) / 10, 0, 1) : 1;
    key = i + ':' + t.toFixed(2);
    if (key === w.lookKey) return;
    w.lookKey = key;
    if (t >= 1) w.g.look(b); else w.g.blendLook(a, b, t);
  };
  /* a twist's own light: hold the switch, and let go of it again with null */
  W.light = function (a, b, t) { this.lit = !!a; if (a) { if (b) this.g.blendLook(a, b, t); else this.g.look(a); } else this.lookKey = null; };
  void lerp; void HALF; void TAU; void cos;
})(typeof window !== 'undefined' ? window : globalThis);
