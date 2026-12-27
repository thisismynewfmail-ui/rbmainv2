/* FAIR SHARE -- the larder and the knife.

   A dish is a picture on a 26 by 26 grid of studs, written as a line of tiny
   drawing words (FS.raster).  Everything the game knows about fairness comes
   from one question asked of it exactly, never by sampling: how much of this
   dish lies on that side of that cut?

     FS.raster(src)               the picture: 26 rows of 26 letters or null
     FS.slab(src, o)              the same as bricks that can be cut: {cells,
                                  bits, area, box, cu, cv}.  o.weights {G: 3}
     FS.deceit(slab)              how much a dish lies about its own middle
     FS.line(th, c)               the three shapes a cut can have.  A line's
     FS.ring(u, v, r)             plus side is the right hand side of th; a
     FS.wedge(u, v, from, sweep)  ring's is its inside; a wedge runs clockwise
                                  from twelve o'clock, in radians
       region.share(slab)         the part of the slab on the plus side, 0..1
       region.split(slab)         [plus, minus], two slabs of their own
       region.into(A)             the same cut as the dish itself would say it
                                  (A: how the dish lies on the board)
     FS.best(slab, th, share)     the offset that gives exactly that share
     FS.lie(u, v, rot, size, squash, along)   an A: own studs to board studs

   Own studs: origin in the middle of the grid, u right, v up.  th is the way
   a line runs, 0 to the right and a quarter turn straight up. */
(function (global) {
  'use strict';
  var PK = global.PK, FS = PK.FairShare = PK.FairShare || {};
  var N = 26, TAU = Math.PI * 2, HALF = 0.4925;       // half a brick, less the crack between two

  /* w white, k ink, r red, o orange, y yellow, g green, t teal, b blue, v
     violet, p pink, n brown, s sand, c cream, a grey, l sky, i ice, d dark
     green, h biscuit, x plum, G gold (metal) */
  FS.COLS = { w: '#f4f4f0', k: '#2b2b33', r: '#d8352a', o: '#f28a1e', y: '#ffd23c', g: '#4bae4f', t: '#22b5a7', b: '#2f7fe0', v: '#8e5bd0',
              p: '#ff8fc0', n: '#7a4a28', s: '#e2b36a', c: '#fff0cf', a: '#9aa3ad', l: '#9fd8ff', i: '#dff3ff', d: '#3f5f2f', h: '#c98a4b',
              x: '#c94f86', G: '#ffc400' };

  // ============================================================ the larder
  /* Five words and two signs, semicolons between, x right and y DOWN from the
     top left corner; the colour comes last.
       e cx cy rx ry C      an ellipse       r x y w h C   a rectangle
       p x,y x,y x,y C      a polygon        s cx cy R r n deg C   a star
       m                    the left half again, mirrored, on the right
       -  rubs out          +  only recolours bricks that are already there */
  FS.raster = function (src) {
    var g = [], x, y;
    for (y = 0; y < N; y++) { g.push([]); for (x = 0; x < N; x++) g[y].push(null); }
    src.split(';').forEach(function (op) {
      op = op.trim();
      if (!op) return;
      var mode = /^[-+]/.test(op) ? op.charAt(0) : '', t = op.replace(/^[-+]\s*/, '').split(/\s+/), k = t.shift(), i;
      if (k === 'm') { for (y = 0; y < N; y++) for (x = 0; x < N / 2; x++) g[y][N - 1 - x] = g[y][x]; return; }
      var col = mode === '-' ? null : t.pop(), a = t.map(Number), pts = null;
      if (k === 'p') pts = t.map(function (q) { return q.split(',').map(Number); });
      if (k === 's') {
        pts = [];
        for (i = 0; i < 2 * a[4]; i++) {
          var q = a[5] * Math.PI / 180 + Math.PI * i / a[4], R = i % 2 ? a[3] : a[2];
          pts.push([a[0] + R * Math.sin(q), a[1] - R * Math.cos(q)]);
        }
      }
      function inside(px, py) {
        if (k === 'e') return Math.pow((px - a[0]) / a[2], 2) + Math.pow((py - a[1]) / a[3], 2) <= 1;
        if (k === 'r') return px >= a[0] && px < a[0] + a[2] && py >= a[1] && py < a[1] + a[3];
        var c = false;
        for (var n = 0, j = pts.length - 1; n < pts.length; j = n++) {
          var p = pts[n], o = pts[j];
          if ((p[1] > py) !== (o[1] > py) && px < (o[0] - p[0]) * (py - p[1]) / (o[1] - p[1]) + p[0]) c = !c;
        }
        return c;
      }
      for (y = 0; y < N; y++) for (x = 0; x < N; x++) {
        if (!inside(x + 0.5, y + 0.5)) continue;
        if (mode === '-') g[y][x] = null; else if (mode !== '+' || g[y][x]) g[y][x] = col;
      }
    });
    // one tidy pass: a stud holding on by one side or none is dropped
    var kill = [];
    for (y = 0; y < N; y++) for (x = 0; x < N; x++) {
      if (!g[y][x]) continue;
      var near = (x > 0 && g[y][x - 1] ? 1 : 0) + (x < N - 1 && g[y][x + 1] ? 1 : 0) + (y > 0 && g[y - 1][x] ? 1 : 0) + (y < N - 1 && g[y + 1][x] ? 1 : 0);
      if (near < 2) kill.push([x, y]);
    }
    kill.forEach(function (q) { g[q[1]][q[0]] = null; });
    return g;
  };

  /* A brick knows where it is, what it weighs, its letter and its own shade of
     the colour: no two bricks out of a real box are quite the same. */
  FS.brick = function (u, v, c, w, col) {
    var rgb = PK.color.rgb(col || FS.COLS[c] || '#ff00ff'), k = 1 + (PK.hash1(u * 7.31 + v * 13.7) - 0.5) * 0.07;
    return { u: u, v: v, c: c, w: w === undefined ? 1 : w, rgb: [Math.min(1, rgb[0] * k), Math.min(1, rgb[1] * k), Math.min(1, rgb[2] * k)], m: c === 'G' ? 1 : 0 };
  };

  /* bricks made into something that can be weighed and cut */
  function measured(cells, bits, o) {
    var s = o || {}, i, q, t = 0, cu = 0, cv = 0, box = [1e9, 1e9, -1e9, -1e9];
    s.cells = cells; s.bits = bits || [];
    for (i = 0; i < cells.length; i++) {
      q = cells[i]; t += q.w; cu += q.u * q.w; cv += q.v * q.w;
      if (q.u - 0.5 < box[0]) box[0] = q.u - 0.5;
      if (q.v - 0.5 < box[1]) box[1] = q.v - 0.5;
      if (q.u + 0.5 > box[2]) box[2] = q.u + 0.5;
      if (q.v + 0.5 > box[3]) box[3] = q.v + 0.5;
    }
    s.bits.forEach(function (b) {
      var a = b.area * b.w;
      t += a;
      b.p.forEach(function (p) {
        cu += p[0] * a / b.p.length; cv += p[1] * a / b.p.length;
        box[0] = Math.min(box[0], p[0]); box[1] = Math.min(box[1], p[1]); box[2] = Math.max(box[2], p[0]); box[3] = Math.max(box[3], p[1]);
      });
    });
    s.area = t;
    if (!t) { s.cu = s.cv = 0; s.box = [0, 0, 0, 0]; return s; }
    s.cu = cu / t; s.cv = cv / t; s.box = box;
    return s;
  }
  FS.measured = measured;

  FS.slab = function (src, o) {
    o = o || {};
    var g = typeof src === 'string' ? FS.raster(src) : src, out = [], w = o.weights || {}, half = g[0].length / 2, tall = g.length / 2;
    g.forEach(function (row, y) {
      row.forEach(function (c, x) { if (c) out.push(FS.brick(x + 0.5 - half, tall - 0.5 - y, c, w[c], o.cols && o.cols[c])); });
    });
    return measured(out, [], { src: typeof src === 'string' ? src : '' });
  };
  /* the same dish the other way round: every picture is two */
  FS.mirrored = function (slab) {
    return measured(slab.cells.map(function (q) { return { u: -q.u, v: q.v, c: q.c, w: q.w, rgb: q.rgb, m: q.m }; }), [], { src: slab.src, flip: !slab.flip });
  };

  // ============================================================= the maths
  /* How much of a brick lies past a straight edge.  d is how far its middle is
     past, a and b the longer and shorter sides of the edge's normal. */
  function cover(d, a, b) {
    var m = d < 0 ? -d : d, h1 = (a + b) / 2, h2 = (a - b) / 2, k;
    if (m >= h1) return d > 0 ? 1 : 0;
    if (m <= h2) return 0.5 + d / a;
    k = (h1 - m) * (h1 - m) / (2 * a * b);
    return d > 0 ? 1 - k : k;
  }
  /* What is left of a polygon on the side where u nx + v ny >= k.  A corner is
     [u, v, 1 if the side that starts here was made by a knife]. */
  function clip(P, nx, ny, k) {
    var out = [];
    for (var i = 0, n = P.length; i < n; i++) {
      var A = P[i], B = P[(i + 1) % n], da = A[0] * nx + A[1] * ny - k, db = B[0] * nx + B[1] * ny - k;
      if (da >= 0) out.push([A[0], A[1], A[2]]);
      if (da * db < 0) {
        var t = da / (da - db);
        out.push([A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t, da > 0 ? 1 : A[2]]);
      }
    }
    return out.length > 2 ? out : null;
  }
  function areaOf(P) {
    if (!P) return 0;
    for (var s = 0, i = 0, n = P.length; i < n; i++) { var a = P[i], b = P[(i + 1) % n]; s += a[0] * b[1] - b[0] * a[1]; }
    return Math.abs(s) / 2;
  }
  function square(u, v) { return [[u - 0.5, v - 0.5, 0], [u + 0.5, v - 0.5, 0], [u + 0.5, v + 0.5, 0], [u - 0.5, v + 0.5, 0]]; }
  FS.clip = clip;
  FS.areaOf = areaOf;

  /* What every kind of cut can do, given two things of its own:
       far(u, v)    how far inside the plus side a point is (less than nothing:
                    outside); only trusted to say when a brick is well clear
       carve(P)     [the plus pieces of a polygon, the minus pieces]          */
  function Region() {}
  Region.prototype.share = function (slab) {
    var s = 0, i, q, d;
    for (i = 0; i < slab.cells.length; i++) {
      q = slab.cells[i]; d = this.far(q.u, q.v);
      if (d >= 0.7072) s += q.w; else if (d > -0.7072) s += this.part(q.u, q.v) * q.w;
    }
    for (i = 0; i < slab.bits.length; i++) { q = slab.bits[i]; s += sum(this.carve(q.p)[0]) * q.w; }
    return slab.area ? s / slab.area : 0;
  };
  Region.prototype.part = function (u, v) { return sum(this.carve(square(u, v))[0]); };
  function sum(list) { for (var t = 0, i = 0; i < list.length; i++) t += areaOf(list[i]); return t; }
  Region.prototype.split = function (slab) {
    var plus = [[], []], minus = [[], []], self = this;
    function bits(P, from) {
      self.carve(P).forEach(function (list, side) {
        list.forEach(function (p) {
          var a = areaOf(p);
          if (a > 1e-7) (side ? minus : plus)[1].push({ p: p, area: a, c: from.c, w: from.w, rgb: from.rgb, m: from.m, u: from.u, v: from.v });
        });
      });
    }
    slab.cells.forEach(function (q) {
      var d = self.far(q.u, q.v);
      if (d >= 0.7072) plus[0].push(q); else if (d <= -0.7072) minus[0].push(q); else bits(square(q.u, q.v), q);
    });
    slab.bits.forEach(function (b) { bits(b.p, b); });
    // (a stud's own middle goes with its brick, so its peg can be cut too)
    return [measured(plus[0], plus[1], {}), measured(minus[0], minus[1], {})];
  };
  function kind(make, methods) {
    make.prototype = Object.create(Region.prototype);
    for (var k in methods) make.prototype[k] = methods[k];
    return function (a, b, c, d) { return new make(a, b, c, d); };
  }

  // ---- a straight line: the plus side is where u sin th - v cos th > c
  FS.line = kind(function Line(th, c) { this.kind = 'line'; this.th = th; this.c = c; this.nx = Math.sin(th); this.ny = -Math.cos(th); }, {
    far: function (u, v) { return u * this.nx + v * this.ny - this.c; },
    share: function (slab) {
      var nx = this.nx, ny = this.ny, c = this.c, ax = Math.abs(nx), ay = Math.abs(ny), a = Math.max(ax, ay), b = Math.min(ax, ay), s = 0, i, q, L = slab.cells;
      for (i = 0; i < L.length; i++) { q = L[i]; s += cover(q.u * nx + q.v * ny - c, a, b) * q.w; }
      for (i = 0; i < slab.bits.length; i++) { q = slab.bits[i]; s += areaOf(clip(q.p, nx, ny, c)) * q.w; }
      return slab.area ? s / slab.area : 0;
    },
    carve: function (P) {
      var a = clip(P, this.nx, this.ny, this.c), b = clip(P, -this.nx, -this.ny, -this.c);
      return [a ? [a] : [], b ? [b] : []];
    },
    into: function (A) {
      var x = A[0] * this.nx + A[2] * this.ny, y = A[1] * this.nx + A[3] * this.ny, l = Math.sqrt(x * x + y * y) || 1;
      return FS.line(Math.atan2(x, -y), (this.c - A[4] * this.nx - A[5] * this.ny) / l);
    }
  });

  // ---- a ring: near a brick its edge is as good as straight (0.04 out at r 3)
  FS.ring = kind(function Ring(u, v, r) { this.kind = 'ring'; this.u = u; this.v = v; this.r = r; }, {
    far: function (u, v) { return this.r - Math.sqrt((u - this.u) * (u - this.u) + (v - this.v) * (v - this.v)); },
    part: function (u, v) {
      var x = u - this.u, y = v - this.v, d = Math.sqrt(x * x + y * y) || 1e-6, a = Math.abs(x / d), b = Math.abs(y / d);
      return cover(this.r - d, Math.max(a, b), Math.min(a, b));
    },
    carve: function (P) {
      for (var u = 0, v = 0, i = 0; i < P.length; i++) { u += P[i][0] / P.length; v += P[i][1] / P.length; }
      var x = this.u - u, y = this.v - v, d = Math.sqrt(x * x + y * y) || 1e-6, nx = x / d, ny = y / d, k = this.u * nx + this.v * ny - this.r;
      var a = clip(P, nx, ny, k), b = clip(P, -nx, -ny, -k);
      return [a ? [a] : [], b ? [b] : []];
    },
    into: function (A) { var p = FS.unlie(A, this.u, this.v), k = Math.sqrt(Math.abs(A[0] * A[3] - A[1] * A[2])); return FS.ring(p[0], p[1], this.r / k); }
  });

  // ---- a wedge: ``sweep`` radians clockwise from ``from`` (0 is twelve o'clock)
  FS.wedge = kind(function Wedge(u, v, from, sweep) {
    this.kind = 'wedge'; this.u = u; this.v = v; this.from = from; this.sweep = PK.clamp(sweep, 0, TAU);
    // the clockwise side of the first hand, the other side of the second
    var a = from, b = from + this.sweep;
    this.n1 = [Math.cos(a), -Math.sin(a)]; this.n2 = [-Math.cos(b), Math.sin(b)];
    this.k1 = u * this.n1[0] + v * this.n1[1]; this.k2 = u * this.n2[0] + v * this.n2[1];
    this.wide = this.sweep > Math.PI;
  }, {
    far: function (u, v) {
      var x = u - this.u, y = v - this.v, d = Math.sqrt(x * x + y * y);
      if (d < 1.5) return 0;                                   // too near the middle to call: let the knife decide
      var a = PK.mod(Math.atan2(x, y) - this.from, TAU);
      if (a <= this.sweep) return d * Math.sin(Math.min(Math.PI / 2, a, this.sweep - a));
      return -d * Math.sin(Math.min(Math.PI / 2, a - this.sweep, TAU - a));
    },
    carve: function (P) {
      // under half a turn the wedge is where both hands agree; past it, where either does
      var one = clip(P, this.n1[0], this.n1[1], this.k1), other = clip(P, -this.n1[0], -this.n1[1], -this.k1), a, b;
      if (!this.wide) {
        a = one && clip(one, this.n2[0], this.n2[1], this.k2); b = one && clip(one, -this.n2[0], -this.n2[1], -this.k2);
        return [a ? [a] : [], (other ? [other] : []).concat(b ? [b] : [])];
      }
      a = other && clip(other, this.n2[0], this.n2[1], this.k2); b = other && clip(other, -this.n2[0], -this.n2[1], -this.k2);
      return [(one ? [one] : []).concat(a ? [a] : []), b ? [b] : []];
    },
    into: function (A) {
      var p = FS.unlie(A, this.u, this.v), q = FS.unlie(A, this.u + Math.sin(this.from), this.v + Math.cos(this.from));
      return FS.wedge(p[0], p[1], Math.atan2(q[0] - p[0], q[1] - p[1]), this.sweep);
    }
  });

  /* the offset that gives exactly ``want`` of a slab to the plus side */
  FS.best = function (slab, th, want) {
    var lo = -26, hi = 26, m, L = FS.line(th, 0);
    for (var i = 0; i < 30; i++) { m = (lo + hi) / 2; L.c = m; if (L.share(slab) > want) lo = m; else hi = m; }
    return (lo + hi) / 2;
  };
  /* from where to where a slab reaches across a line that runs along th */
  FS.reach = function (slab, th) {
    var nx = Math.sin(th), ny = -Math.cos(th), e = (Math.abs(nx) + Math.abs(ny)) / 2, lo = 1e9, hi = -1e9;
    slab.cells.forEach(function (q) { var d = q.u * nx + q.v * ny; lo = Math.min(lo, d - e); hi = Math.max(hi, d + e); });
    slab.bits.forEach(function (b) { b.p.forEach(function (p) { var d = p[0] * nx + p[1] * ny; lo = Math.min(lo, d); hi = Math.max(hi, d); }); });
    return [lo, hi];
  };
  /* How much a dish lies: how far out a cut straight through the middle of its
     box would be, on average, in points.  Toast 1, a teapot 7, a guitar 12. */
  FS.deceit = function (slab) {
    if (slab.lies !== undefined) return slab.lies;
    var u = (slab.box[0] + slab.box[2]) / 2, v = (slab.box[1] + slab.box[3]) / 2, s = 0;
    for (var i = 0; i < 12; i++) { var th = i * Math.PI / 12; s += Math.abs(FS.line(th, u * Math.sin(th) - v * Math.cos(th)).share(slab) - 0.5); }
    return (slab.lies = s / 12 * 100);
  };

  // ================================================== how a dish lies
  /* Own studs to board studs, as [a, b, c, d, u, v]: U = a x + b y + u,
     V = c x + d y + v.  ``squash`` thins it across the direction ``along``
     (radians, the dish's own), which is what a flip looks like from above --
     and which changes nobody's share. */
  FS.lie = function (u, v, rot, size, squash, along) {
    var k = size === undefined ? 1 : size, c = Math.cos(rot || 0) * k, s = Math.sin(rot || 0) * k;
    if (squash === undefined || squash === 1) return [c, -s, s, c, u, v];
    var x = Math.cos(along || 0), y = Math.sin(along || 0), q = squash - 1;
    var m = [1 + q * y * y, -q * x * y, -q * x * y, 1 + q * x * x];          // thinner across, the same along
    return [c * m[0] - s * m[2], c * m[1] - s * m[3], s * m[0] + c * m[2], s * m[1] + c * m[3], u, v];
  };
  FS.unlie = function (A, U, V) {
    var det = A[0] * A[3] - A[1] * A[2], x = U - A[4], y = V - A[5];
    return [(A[3] * x - A[1] * y) / det, (A[0] * y - A[2] * x) / det];
  };
  FS.lain = function (A, x, y) { return [A[0] * x + A[1] * y + A[4], A[2] * x + A[3] * y + A[5]]; };

  // ============================================================ the bricks
  var LOW = -0.35, TOP = 1.05, PEG = 0.29, STUD = 0.24;
  FS.TOP = TOP;                          // how far a brick's face stands off the board
  FS.STUD = TOP + STUD;

  function Mesh() { this.p = []; this.n = []; this.i = []; }
  Mesh.prototype.face = function (pts, n) {
    var at = this.p.length / 3, i;
    for (i = 0; i < pts.length; i++) { this.p.push(pts[i][0], pts[i][1], pts[i][2]); this.n.push(n[0], n[1], n[2]); }
    for (i = 1; i < pts.length - 1; i++) this.i.push(at, at + i, at + i + 1);
  };
  Mesh.prototype.done = function () {
    var n = this.p.length / 3;
    return { positions: new Float32Array(this.p), normals: new Float32Array(this.n), uvs: new Float32Array(n * 2),
             indices: n > 65535 ? new Uint32Array(this.i) : new Uint16Array(this.i) };
  };
  /* a wall up the side of a polygon from corner a to corner b (counter-clockwise) */
  Mesh.prototype.wall = function (a, b, z0, z1) {
    var x = b[1] - a[1], y = a[0] - b[0], l = Math.sqrt(x * x + y * y);
    if (l < 1e-6) return;
    this.face([[a[0], a[1], z0], [b[0], b[1], z0], [b[0], b[1], z1], [a[0], a[1], z1]], [x / l, y / l, 0]);
  };

  /* One whole brick with its stud, at its real size, face to +z: studs on a
     dish that stands up have to be real ones.  The edges are shaved, which is
     what makes a wall of them look like bricks and not like squared paper. */
  function brickMesh() {
    var m = new Mesh(), h = HALF, c = 0.075, q = h - c, z = TOP - c * 0.8, k = Math.SQRT1_2, i, n = 12;
    m.face([[-q, -q, TOP], [q, -q, TOP], [q, q, TOP], [-q, q, TOP]], [0, 0, 1]);
    [[1, 0], [0, 1], [-1, 0], [0, -1]].forEach(function (d) {
      var x = d[0], y = d[1], a = [x * h - y * -h, y * h + x * -h], b = [x * h - y * h, y * h + x * h];
      var a2 = [x * q - y * -q, y * q + x * -q], b2 = [x * q - y * q, y * q + x * q];
      m.face([[a[0], a[1], LOW], [b[0], b[1], LOW], [b[0], b[1], z], [a[0], a[1], z]], [x, y, 0]);
      m.face([[a[0], a[1], z], [b[0], b[1], z], [b2[0], b2[1], TOP], [a2[0], a2[1], TOP]], [x * k, y * k, k]);
    });
    m.face([[-h, h, LOW], [h, h, LOW], [h, -h, LOW], [-h, -h, LOW]], [0, 0, -1]);
    var ring = [], cap = [];
    for (i = 0; i < n; i++) { var a = i / n * TAU; ring.push([Math.cos(a) * PEG, Math.sin(a) * PEG]); cap.push([Math.cos(a) * PEG * 0.86, Math.sin(a) * PEG * 0.86, TOP + STUD]); }
    m.face(cap, [0, 0, 1]);
    for (i = 0; i < n; i++) {
      var p = ring[i], r = ring[(i + 1) % n], o = cap[i], s = cap[(i + 1) % n], b = (i + 0.5) / n * TAU, lip = TOP + STUD * 0.78;
      m.wall(p, r, TOP, lip);
      m.face([[p[0], p[1], lip], [r[0], r[1], lip], [s[0], s[1], s[2]], [o[0], o[1], o[2]]], [Math.cos(b) * k, Math.sin(b) * k, k]);
    }
    return m.done();
  }
  /* a flat tile with a stud, for the board itself and things written on it */
  FS.meshes = function (g) {
    if (!g.meshes_.fs_brick) g.addMesh('fs_brick', brickMesh());
  };

  /* Everything whole in a slab, drawn this frame.  M is where its own studs go
     (PK.xf).  o: tint(q) a colour to lean towards and how far, [r, g, b, k];
     lift(q) how far off the board; skip(q); glow; flash; a. */
  var tmp = new Array(12);
  FS.drawBricks = function (g, slab, M, o) {
    var L = slab.cells, i, q, d, at, b, lift = o && o.lift, tint = o && o.tint, skip = o && o.skip, glow = o && o.glow !== undefined ? o.glow : 0.2, flash = o && o.flash || 0;
    var a = o && o.a !== undefined ? o.a : 1, k = o && o.k !== undefined ? o.k : 1;
    b = g.batchFor('fs_brick', a);
    for (i = 0; i < 12; i++) tmp[i] = M[i];
    for (i = 0; i < L.length; i++) {
      q = L[i];
      if (skip && skip(q)) continue;
      var w = lift ? lift(q) : 0, u = q.u, v = q.v, r = q.rgb[0], gg = q.rgb[1], bb = q.rgb[2];
      if (tint) { var t = tint(q); if (t) { r += (t[0] - r) * t[3]; gg += (t[1] - gg) * t[3]; bb += (t[2] - bb) * t[3]; } }
      at = b.slot(); d = b.data;
      d[at] = M[0] * k; d[at + 1] = M[4] * k; d[at + 2] = M[8] * k; d[at + 3] = 0;
      d[at + 4] = M[1] * k; d[at + 5] = M[5] * k; d[at + 6] = M[9] * k; d[at + 7] = 0;
      d[at + 8] = M[2]; d[at + 9] = M[6]; d[at + 10] = M[10]; d[at + 11] = 0;
      d[at + 12] = M[0] * u + M[1] * v + M[2] * w + M[3]; d[at + 13] = M[4] * u + M[5] * v + M[6] * w + M[7];
      d[at + 14] = M[8] * u + M[9] * v + M[10] * w + M[11]; d[at + 15] = 1;
      d[at + 16] = r; d[at + 17] = gg; d[at + 18] = bb; d[at + 19] = a;
      d[at + 20] = 0; d[at + 21] = q.m; d[at + 22] = glow; d[at + 23] = flash;
      d[at + 24] = 0; d[at + 25] = 0; d[at + 26] = 0; d[at + 27] = 0;
    }
  };

  // ------------------------------------------------------- the cut bricks
  /* The twenty to forty bricks the knife went through, as one mesh a colour:
     razor straight, studs and all, with the inside of the dish showing on the
     cut faces in stripes.  They live until .free() -- the buffers of a mesh
     made in play are ours to hand back. */
  var serial = 0;
  FS.Shard = function (g, slab, inside) {
    var by = {}, meshes = [], names = [], self = this;
    inside = inside || ['#f3d9a4', '#c8344a', '#f3d9a4'];
    function mesh(col, metal) { var k = col + (metal ? 'm' : ''); return by[k] || (by[k] = { m: new Mesh(), c: col, metal: metal }); }
    slab.bits.forEach(function (b) {
      var P = b.p, n = P.length, s = 0, i;
      for (i = 0; i < n; i++) s += P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1];
      if (s < 0) P = P.slice().reverse().map(function (p, j, all) { return [p[0], p[1], all[(j + 1) % n][2]]; });
      var M = mesh(FS.COLS[b.c] ? (b.col || FS.COLS[b.c]) : PK.color.hex(b.rgb), b.m).m;
      M.face(P.map(function (p) { return [p[0], p[1], TOP]; }), [0, 0, 1]);
      for (i = 0; i < n; i++) {
        var a = P[i], c = P[(i + 1) % n];
        if (!a[2]) { M.wall(a, c, LOW, TOP); continue; }
        inside.forEach(function (col, j) { mesh(col).m.wall(a, c, LOW + (TOP - LOW) * j / inside.length, LOW + (TOP - LOW) * (j + 1) / inside.length); });
      }
      // the stud, as far as it is on this side
      var peg = [];
      for (i = 0; i < 12; i++) { var t = i / 12 * TAU; peg.push([b.u + Math.cos(t) * PEG, b.v + Math.sin(t) * PEG, 0]); }
      for (i = 0; i < n && peg; i++) {
        var p = P[i], r = P[(i + 1) % n], x = p[1] - r[1], y = r[0] - p[0];
        if (p[2]) peg = clip(peg, x, y, x * p[0] + y * p[1]);
      }
      if (peg && areaOf(peg) > 0.01) {
        M.face(peg.map(function (p) { return [p[0], p[1], TOP + STUD]; }), [0, 0, 1]);
        for (i = 0; i < peg.length; i++) M.wall(peg[i], peg[(i + 1) % peg.length], TOP, TOP + STUD);
      }
    });
    Object.keys(by).forEach(function (k) {
      var name = 'fs_cut' + (serial = (serial + 1) % 4096);
      g.addMesh(name, by[k].m.done());
      names.push(name);
      meshes.push({ t: name, p: [0, 0, 0], s: [1, 1, 1], c: by[k].c, m: by[k].metal ? 'metal' : undefined, glow: 0.2 });
    });
    this.group = g.group(meshes, { cull: false });
    this.free = function () {
      if (!self.group) return;
      self.group.free(); self.group = null;
      names.forEach(function (n) {
        var hit = g.meshCache[n];
        if (hit) { g.gl.deleteBuffer(hit.vbo); g.gl.deleteBuffer(hit.ibo); }
        delete g.meshCache[n]; delete g.meshes_[n];
      });
    };
  };

  // ---------------------------------------------------- pictures of dishes
  /* a dish on a flat 2D canvas, for the Fair Book and the polaroids */
  FS.paint = function (c, cells, x, y, size) {
    var k = size / N;
    cells.forEach(function (q) {
      c.fillStyle = FS.COLS[q.c] || PK.color.hex(q.rgb);
      c.fillRect(x + (q.u + N / 2 - 0.5) * k, y + (N / 2 - 0.5 - q.v) * k, k + 0.4, k + 0.4);
    });
  };

  void TAU;
})(typeof window !== 'undefined' ? window : globalThis);
