/* TAKE TWO! -- what falls down, and how.

   A small rigid body engine for flat things: boxes, balls and convex shapes,
   standing still, loose, or moved by the set's own clockwork; hinges, welds
   and ropes.  It is this world's own, and not the shared one, because every
   set in it was built and proved with exactly this one: a film is nothing but
   its takes, so the same takes must make the same film on every phone, for
   ever.  Three rules keep it so, and nobody may bend them:

     * a step uses + - * /, Math.sqrt, abs, min, max and floor and nothing
       else (Math.sin may differ between two browsers; TT.sin may not);
     * a step is always 1/120 s;
     * the order in which things are added to a set is part of the set.

   Change a number in here and all forty-eight scenes want proving again. */
(function (global) {
  'use strict';
  var PK = global.PK;
  var TT = PK.TT = PK.TT || {};

  var SLOP = 0.03, BETA = 0.2, MAXBIAS = 8, REST_V = 3.0, MARGIN = 0.04;
  var next = 1;

  /* sine out of plain arithmetic: the same number everywhere */
  function sin(x) {
    var T = 6.283185307179586;
    x = x - T * Math.floor(x / T + 0.5);
    if (x > 1.5707963267948966) x = 3.141592653589793 - x;
    else if (x < -1.5707963267948966) x = -3.141592653589793 - x;
    var q = x * x;
    return x * (1 - q / 6 * (1 - q / 20 * (1 - q / 42 * (1 - q / 72 * (1 - q / 110 * (1 - q / 156))))));
  }
  TT.sin = sin;
  TT.cos = function (x) { return sin(x + 1.5707963267948966); };

  function polyMass(v, density) {
    var area = 0, I = 0, n = v.length / 2;
    for (var i = 0; i < n; i++) {
      var x1 = v[2 * i], y1 = v[2 * i + 1], j = (i + 1) % n, x2 = v[2 * j], y2 = v[2 * j + 1];
      var d = x1 * y2 - x2 * y1;
      area += d * 0.5;
      I += d * (x1 * x1 + x1 * x2 + x2 * x2 + y1 * y1 + y1 * y2 + y2 * y2) / 12;
    }
    return { m: area * density, I: I * density };
  }

  // ================================================================= bodies
  /* o: type (0 fixed, 1 loose, 2 moved by clockwork), x, y, a, and a shape:
     r for a ball, wd and h for a box, or v [x, y, x, y...] anticlockwise;
     d how heavy a square unit is (or m, the whole weight), fr, re */
  function Body(o) {
    this.id = next++;
    this.type = o.type === undefined ? 1 : o.type;
    this.x = o.x; this.y = o.y; this.c = 1; this.s = 0; this.a = 0;
    this.vx = o.vx || 0; this.vy = o.vy || 0; this.w = o.w || 0;
    this.fr = o.fr === undefined ? 0.5 : o.fr;
    this.re = o.re === undefined ? 0.05 : o.re;
    this.r = o.r || 0;
    this.gs = 1;                       // how much gravity it feels
    this.mat = o.mat || ''; this.tag = o.tag || ''; this.data = o.data || {};
    this.dead = false; this.sleep = false; this.still = 0;
    this.surf = 0;                     // a belt's speed
    this.by = undefined;               // the take that last had a hand in it
    this.brk = 0; this.cost = 0; this.seen = 0;
    this.wv = null; this.wn = null; this.v = null; this.nrm = null;
    this.x0 = this.x1 = this.y0 = this.y1 = 0;
    this.m = this.I = this.im = this.iI = 0;
    if (this.r) {
      this.m0 = 3.14159265 * this.r * this.r * (o.d || 0.1); this.I0 = this.m0 * this.r * this.r * 0.5;
    } else {
      this.v = o.v || [-o.wd / 2, -o.h / 2, o.wd / 2, -o.h / 2, o.wd / 2, o.h / 2, -o.wd / 2, o.h / 2];
      var n = this.v.length / 2;
      this.nrm = new Array(n * 2);
      for (var i = 0; i < n; i++) {
        var j = (i + 1) % n;
        var ex = this.v[2 * j] - this.v[2 * i], ey = this.v[2 * j + 1] - this.v[2 * i + 1];
        var l = Math.sqrt(ex * ex + ey * ey);
        this.nrm[2 * i] = ey / l; this.nrm[2 * i + 1] = -ex / l;
      }
      var mm = polyMass(this.v, o.d || 0.1);
      this.m0 = mm.m; this.I0 = mm.I;
      this.wv = new Array(n * 2); this.wn = new Array(n * 2);
    }
    if (o.m) { var k = o.m / this.m0; this.m0 *= k; this.I0 *= k; }
    if (o.a) this.setAngle(o.a);
    this.setType(this.type);
    this.xf();
  }
  Body.prototype.setAngle = function (a) { this.a = a; this.c = sin(a + 1.5707963267948966); this.s = sin(a); };
  Body.prototype.setType = function (t) {
    this.type = t;
    if (t === 1) { this.m = this.m0; this.I = this.I0; this.im = 1 / this.m; this.iI = this.data.norot ? 0 : 1 / this.I; }
    else { this.m = 0; this.I = 0; this.im = 0; this.iI = 0; }
  };
  Body.prototype.mass = function (k) { this.m0 *= k; this.I0 *= k; this.setType(this.type); };
  /* its corners and its box, where it is now */
  Body.prototype.xf = function () {
    var c = this.c, s = this.s, x = this.x, y = this.y;
    if (this.r) { this.x0 = x - this.r; this.x1 = x + this.r; this.y0 = y - this.r; this.y1 = y + this.r; return; }
    var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    var v = this.v, n = this.nrm, wv = this.wv, wn = this.wn;
    for (var i = 0; i < v.length; i += 2) {
      var px = x + c * v[i] - s * v[i + 1], py = y + s * v[i] + c * v[i + 1];
      wv[i] = px; wv[i + 1] = py;
      wn[i] = c * n[i] - s * n[i + 1]; wn[i + 1] = s * n[i] + c * n[i + 1];
      if (px < x0) x0 = px;
      if (px > x1) x1 = px;
      if (py < y0) y0 = py;
      if (py > y1) y1 = py;
    }
    this.x0 = x0; this.x1 = x1; this.y0 = y0; this.y1 = y1;
  };
  Body.prototype.wake = function () { this.sleep = false; this.still = 0; };

  // ============================================================ what touches
  var M = { n: 0, nx: 0, ny: 0, px: [0, 0], py: [0, 0], sep: [0, 0], id: [0, 0] };
  var far = [0, 0];

  function maxSep(A, B, out) {
    var best = -1e9, bi = 0, av = A.wv, an = A.wn, bv = B.wv;
    for (var i = 0; i < av.length; i += 2) {
      var nx = an[i], ny = an[i + 1], ax = av[i], ay = av[i + 1], mn = 1e9;
      for (var j = 0; j < bv.length; j += 2) {
        var d = (bv[j] - ax) * nx + (bv[j + 1] - ay) * ny;
        if (d < mn) mn = d;
      }
      if (mn > best) { best = mn; bi = i; }
      if (best > MARGIN) break;
    }
    out[0] = best; out[1] = bi;
    return best;
  }
  var far2 = [0, 0];

  function polyPoly(A, B) {
    M.n = 0;
    if (maxSep(A, B, far) > MARGIN) return;
    if (maxSep(B, A, far2) > MARGIN) return;
    var P = A, Q = B, e = far[1], flip = 0, i;
    if (far2[0] > far[0] + 0.02) { P = B; Q = A; e = far2[1]; flip = 1; }
    var nx = P.wn[e], ny = P.wn[e + 1];
    var pn = P.wv.length, e2 = (e + 2) % pn;
    var v1x = P.wv[e], v1y = P.wv[e + 1], v2x = P.wv[e2], v2y = P.wv[e2 + 1];
    // the side of Q that faces it
    var mi = 1e9, ie = 0, qn = Q.wn;
    for (i = 0; i < qn.length; i += 2) { var dd = qn[i] * nx + qn[i + 1] * ny; if (dd < mi) { mi = dd; ie = i; } }
    var ql = Q.wv.length, ie2 = (ie + 2) % ql;
    var c1x = Q.wv[ie], c1y = Q.wv[ie + 1], c2x = Q.wv[ie2], c2y = Q.wv[ie2 + 1];
    var id1 = ie, id2 = ie2 + 32, t;
    var tx = v2x - v1x, ty = v2y - v1y, tl = Math.sqrt(tx * tx + ty * ty);
    tx /= tl; ty /= tl;
    // cut to the width of P's side
    var d1 = (c1x - v1x) * tx + (c1y - v1y) * ty, d2 = (c2x - v1x) * tx + (c2y - v1y) * ty;
    if (d1 < 0 && d2 < 0) return;
    if (d1 < 0) { t = d1 / (d1 - d2); c1x += (c2x - c1x) * t; c1y += (c2y - c1y) * t; id1 += 64; }
    else if (d2 < 0) { t = d2 / (d2 - d1); c2x += (c1x - c2x) * t; c2y += (c1y - c2y) * t; id2 += 64; }
    d1 = tl - ((c1x - v1x) * tx + (c1y - v1y) * ty); d2 = tl - ((c2x - v1x) * tx + (c2y - v1y) * ty);
    if (d1 < 0 && d2 < 0) return;
    if (d1 < 0) { t = d1 / (d1 - d2); c1x += (c2x - c1x) * t; c1y += (c2y - c1y) * t; id1 += 128; }
    else if (d2 < 0) { t = d2 / (d2 - d1); c2x += (c1x - c2x) * t; c2y += (c1y - c2y) * t; id2 += 128; }
    var base = e * 256 + flip * 16384;
    var s1 = (c1x - v1x) * nx + (c1y - v1y) * ny, s2 = (c2x - v1x) * nx + (c2y - v1y) * ny;
    M.nx = flip ? -nx : nx; M.ny = flip ? -ny : ny;
    if (s1 <= MARGIN) { M.px[M.n] = c1x - nx * s1 * 0.5; M.py[M.n] = c1y - ny * s1 * 0.5; M.sep[M.n] = s1; M.id[M.n] = base + id1; M.n++; }
    if (s2 <= MARGIN) { M.px[M.n] = c2x - nx * s2 * 0.5; M.py[M.n] = c2y - ny * s2 * 0.5; M.sep[M.n] = s2; M.id[M.n] = base + id2; M.n++; }
  }

  function circPoly(C, P, flip) {
    M.n = 0;
    var best = -1e9, bi = 0, v = P.wv, n = P.wn, d;
    for (var i = 0; i < v.length; i += 2) {
      d = (C.x - v[i]) * n[i] + (C.y - v[i + 1]) * n[i + 1];
      if (d > best) { best = d; bi = i; }
      if (d > C.r + MARGIN) return;
    }
    var j = (bi + 2) % v.length;
    var nx = n[bi], ny = n[bi + 1], sep = best - C.r;
    var ex = v[j] - v[bi], ey = v[j + 1] - v[bi + 1], l2 = ex * ex + ey * ey;
    var t = ((C.x - v[bi]) * ex + (C.y - v[bi + 1]) * ey) / l2;
    if (best > 0 && (t < 0 || t > 1)) {
      var k = t < 0 ? bi : j, dx = C.x - v[k], dy = C.y - v[k + 1];
      d = Math.sqrt(dx * dx + dy * dy);
      if (d > C.r + MARGIN) return;
      if (d > 1e-6) { nx = dx / d; ny = dy / d; }
      sep = d - C.r;
    }
    M.n = 1; M.px[0] = C.x - nx * C.r; M.py[0] = C.y - ny * C.r; M.sep[0] = sep; M.id[0] = 1;
    if (flip) { M.nx = nx; M.ny = ny; } else { M.nx = -nx; M.ny = -ny; }
  }

  function circCirc(A, B) {
    M.n = 0;
    var dx = B.x - A.x, dy = B.y - A.y, R = A.r + B.r, d2 = dx * dx + dy * dy;
    if (d2 > (R + MARGIN) * (R + MARGIN)) return;
    var d = Math.sqrt(d2), nx = 0, ny = 1;
    if (d > 1e-6) { nx = dx / d; ny = dy / d; }
    M.n = 1; M.nx = nx; M.ny = ny; M.px[0] = A.x + nx * A.r; M.py[0] = A.y + ny * A.r; M.sep[0] = d - R; M.id[0] = 1;
  }

  function collide(A, B) {
    if (A.r) { if (B.r) circCirc(A, B); else circPoly(A, B, false); }
    else if (B.r) circPoly(B, A, true);
    else polyPoly(A, B);
  }

  // ================================================================= joints
  var NOBODY = { vx: 0, vy: 0, w: 0, im: 0, iI: 0, sleep: false, type: 0, a: 0 };

  function place(b, l, j, k) {
    if (!b) { j[k + 'x'] = l[0]; j[k + 'y'] = l[1]; j['r' + k + 'x'] = 0; j['r' + k + 'y'] = 0; return; }
    var rx = b.c * l[0] - b.s * l[1], ry = b.s * l[0] + b.c * l[1];
    j['r' + k + 'x'] = rx; j['r' + k + 'y'] = ry; j[k + 'x'] = b.x + rx; j[k + 'y'] = b.y + ry;
  }
  function push(A, B, j, Px, Py) {
    A.vx -= Px * A.im; A.vy -= Py * A.im; A.w -= A.iI * (j.rpx * Py - j.rpy * Px);
    B.vx += Px * B.im; B.vy += Py * B.im; B.w += B.iI * (j.rqx * Py - j.rqy * Px);
  }
  function preJoint(j, dt) {
    var A = j.A || NOBODY, B = j.B || NOBODY;
    if ((A.sleep || A.type !== 1) && (B.sleep || B.type !== 1) && !(A.type === 2 && (A.vx || A.vy || A.w))) { j.idle = true; return; }
    j.idle = false;
    if (A.sleep) A.wake();
    if (B.sleep) B.wake();
    place(j.A, j.la, j, 'p'); place(j.B, j.lb, j, 'q');
    var im = A.im + B.im;
    if (j.k === 'rope') {
      var dx = j.qx - j.px, dy = j.qy - j.py, d = Math.sqrt(dx * dx + dy * dy) || 1e-6;
      j.nx = dx / d; j.ny = dy / d; j.C = d - j.len;
      var c1 = j.rpx * j.ny - j.rpy * j.nx, c2 = j.rqx * j.ny - j.rqy * j.nx;
      j.mm = 1 / (im + A.iI * c1 * c1 + B.iI * c2 * c2);
      if (j.C < 0) j.i = 0;
      push(A, B, j, j.i * j.nx, j.i * j.ny);
      return;
    }
    var k11 = im + A.iI * j.rpy * j.rpy + B.iI * j.rqy * j.rqy, k12 = -A.iI * j.rpx * j.rpy - B.iI * j.rqx * j.rqy;
    var k22 = im + A.iI * j.rpx * j.rpx + B.iI * j.rqx * j.rqx, det = 1 / (k11 * k22 - k12 * k12);
    j.a11 = k22 * det; j.a12 = -k12 * det; j.a22 = k11 * det;
    j.bx = -0.2 / dt * (j.qx - j.px); j.by = -0.2 / dt * (j.qy - j.py);
    j.mw = (A.iI + B.iI) > 0 ? 1 / (A.iI + B.iI) : 0; j.ang = (B.a || 0) - (A.a || 0) - j.ref;
    push(A, B, j, j.ix, j.iy);
    if (j.k === 'weld') { A.w -= A.iI * j.iw; B.w += B.iI * j.iw; } else j.iw = 0;
    j.il = 0;
  }
  function solveJoint(j, dt) {
    if (j.dead || j.idle) return;
    var A = j.A || NOBODY, B = j.B || NOBODY, wr, d, o;
    if (j.k === 'rope') {
      if (j.C < -0.05) return;
      var rvx = B.vx - B.w * j.rqy - A.vx + A.w * j.rpy, rvy = B.vy + B.w * j.rqx - A.vy - A.w * j.rpx;
      var dP = j.mm * -(rvx * j.nx + rvy * j.ny + 0.2 / dt * Math.max(0, j.C));
      o = j.i; j.i = Math.min(0, o + dP); dP = j.i - o;
      push(A, B, j, dP * j.nx, dP * j.ny);
      return;
    }
    if (j.k === 'weld') { wr = B.w - A.w; d = j.mw * (-wr - 0.2 / dt * j.ang); A.w -= A.iI * d; B.w += B.iI * d; j.iw += d; }
    if (j.lo !== undefined && j.ang <= j.lo) {
      wr = B.w - A.w; d = j.mw * (-wr + Math.min(4, 0.1 / dt * (j.lo - j.ang)));
      o = j.il; j.il = Math.max(0, o + d); d = j.il - o; A.w -= A.iI * d; B.w += B.iI * d;
    } else if (j.hi !== undefined && j.ang >= j.hi) {
      wr = B.w - A.w; d = j.mw * (-wr - Math.min(4, 0.1 / dt * (j.ang - j.hi)));
      o = j.il; j.il = Math.min(0, o + d); d = j.il - o; A.w -= A.iI * d; B.w += B.iI * d;
    }
    var vx = B.vx - B.w * j.rqy - A.vx + A.w * j.rpy, vy = B.vy + B.w * j.rqx - A.vy - A.w * j.rpx;
    var cx = j.bx - vx, cy = j.by - vy, Px = j.a11 * cx + j.a12 * cy, Py = j.a12 * cx + j.a22 * cy;
    j.ix += Px; j.iy += Py;
    push(A, B, j, Px, Py);
  }

  /* what two things that touch know about each other: kept from step to step,
     so there is no litter while a set comes down */
  function contact(A, B, o) {
    var c = o || { A: A, B: B, key: 0, stamp: 0, n: 0, nx: 0, ny: 0, px: [0, 0], py: [0, 0], sep: [0, 0], id: [0, 0], Pn: [0, 0], Pt: [0, 0],
                   mn: [0, 0], mt: [0, 0], bias: [0, 0], r1x: [0, 0], r1y: [0, 0], r2x: [0, 0], r2y: [0, 0], fr: 0, re: 0, surf: 0, aim: 0, bim: 0, aI: 0, bI: 0 };
    var n = M.n, a0 = 0, b0 = 0, a1 = 0, b1 = 0;
    if (o) {
      for (var j = 0; j < o.n; j++) {
        if (M.id[0] === o.id[j]) { a0 = o.Pn[j]; b0 = o.Pt[j]; }
        if (n > 1 && M.id[1] === o.id[j]) { a1 = o.Pn[j]; b1 = o.Pt[j]; }
      }
    }
    c.n = n; c.nx = M.nx; c.ny = M.ny;
    c.px[0] = M.px[0]; c.px[1] = M.px[1]; c.py[0] = M.py[0]; c.py[1] = M.py[1];
    c.sep[0] = M.sep[0]; c.sep[1] = M.sep[1]; c.id[0] = M.id[0]; c.id[1] = M.id[1];
    c.Pn[0] = a0; c.Pn[1] = a1; c.Pt[0] = b0; c.Pt[1] = b1;
    c.fr = Math.sqrt(A.fr * B.fr); c.re = Math.max(A.re, B.re); c.surf = 0;
    // a belt drags what stands on it along x
    if (A.surf) c.surf += A.surf * (c.ny > 0 ? 1 : -1);
    if (B.surf) c.surf += B.surf * (c.ny < 0 ? 1 : -1);
    return c;
  }

  // ================================================================== world
  function World(o) {
    o = o || {};
    this.gx = 0; this.gy = o.gy === undefined ? -40 : o.gy;
    this.dt = 1 / 120; this.iters = 10;
    this.bodies = []; this.joints = []; this.cons = new Map(); this.count = 0;
    this.filter = null;                // (A, B) -> false: these two never touch
    this.pre = null;                   // (A, B, M, speed, fresh) -> false: not this time
    this.force = null;                 // (b, dt) for every loose thing awake
    this.cells = null; this.gs = 4; this.list = []; this.mark = 0; this.act = []; this.mov = [];
  }
  World.prototype.add = function (o) {
    var b = new Body(o);
    this.bodies.push(b);
    if (b.type === 0) this.cells = null;
    return b;
  };
  World.prototype.remove = function (b) {
    b.dead = true;
    var self = this;
    this.cons.forEach(function (c, k) {
      if (c.A !== b && c.B !== b) return;
      c.A.wake(); c.B.wake();
      self.wakeAround(c.A === b ? c.B : c.A);
      self.cons.delete(k);
    });
    this.joints.forEach(function (j) { if (j.A === b || j.B === b) { j.dead = true; if (j.A) j.A.wake(); if (j.B) j.B.wake(); } });
  };
  World.prototype.sweep = function () {
    var i, gone = false;
    for (i = 0; i < this.bodies.length; i++) if (this.bodies[i].dead) { gone = true; if (this.bodies[i].type === 0) this.cells = null; }
    if (gone) this.bodies = this.bodies.filter(function (b) { return !b.dead; });
    for (i = 0; i < this.joints.length; i++) if (this.joints[i].dead) { this.joints = this.joints.filter(function (j) { return !j.dead; }); break; }
  };
  /* what never moves is found by where it is */
  World.prototype.buildCells = function () {
    var g = new Map(), G = this.gs;
    this.bodies.forEach(function (b) {
      if (b.type !== 0) return;
      var x0 = Math.floor((b.x0 - 0.1) / G), x1 = Math.floor((b.x1 + 0.1) / G), y0 = Math.floor((b.y0 - 0.1) / G), y1 = Math.floor((b.y1 + 0.1) / G);
      for (var i = x0; i <= x1; i++) for (var j = y0; j <= y1; j++) {
        var k = i * 4096 + j, l = g.get(k);
        if (!l) g.set(k, l = []);
        l.push(b);
      }
    });
    this.cells = g;
  };
  function own(b, x, y) { return b ? [(x - b.x) * b.c + (y - b.y) * b.s, -(x - b.x) * b.s + (y - b.y) * b.c] : [x, y]; }
  /* pin A to B at a point (A null: to the world); o.lo and o.hi stop the turn */
  World.prototype.hinge = function (A, B, x, y, o) {
    o = o || {};
    var j = { k: 'hinge', A: A, B: B, la: own(A, x, y), lb: own(B, x, y), ix: 0, iy: 0, iw: 0, lo: o.lo, hi: o.hi, il: 0, ref: (B ? B.a : 0) - (A ? A.a : 0), dead: false };
    this.joints.push(j);
    return j;
  };
  World.prototype.weld = function (A, B, x, y, o) { var j = this.hinge(A, B, x, y, o); j.k = 'weld'; return j; };
  World.prototype.rope = function (A, B, ax, ay, bx, by, len) {
    var j = { k: 'rope', A: A, B: B, la: own(A, ax, ay), lb: own(B, bx, by), len: len, i: 0, dead: false };
    this.joints.push(j);
    return j;
  };
  /* wake it, and everything that leans on it */
  World.prototype.wakeAround = function (b) {
    var q = [b], seen = {}, z, i, j, self = this;
    seen[b.id] = 1;
    function next_(o) { if (o && o.type === 1 && !seen[o.id]) { seen[o.id] = 1; if (o.sleep) q.push(o); } }
    function look(c) { if (c.A === z) next_(c.B); else if (c.B === z) next_(c.A); }
    while (q.length) {
      z = q.pop();
      if (z.type !== 1) continue;
      z.wake();
      self.cons.forEach(look);
      for (i = 0; i < this.joints.length; i++) { j = this.joints[i]; if (j.A === z) next_(j.B); else if (j.B === z) next_(j.A); }
    }
  };
  World.prototype.pair = function (A, B) {
    if (A.x0 > B.x1 + MARGIN || B.x0 > A.x1 + MARGIN || A.y0 > B.y1 + MARGIN || B.y0 > A.y1 + MARGIN) return;
    if (A.im === 0 && B.im === 0) return;
    var key = A.id * 1048576 + B.id, o = this.cons.get(key);
    var idle = (A.type !== 1 || A.sleep) && (B.type !== 1 || B.sleep) && !(A.type === 2 && (A.vx !== 0 || A.vy !== 0 || A.w !== 0)) &&
      !(B.type === 2 && (B.vx !== 0 || B.vy !== 0 || B.w !== 0));
    if (idle && o) { o.stamp = this.count; this.list.push(o); return; }
    if (this.filter && !this.filter(A, B)) return;
    collide(A, B);
    if (!M.n) return;
    if (!idle && this.pre) {
      var mx = M.px[0], my = M.py[0];
      var rvx = B.vx - B.w * (my - B.y) - A.vx + A.w * (my - A.y), rvy = B.vy + B.w * (mx - B.x) - A.vy - A.w * (mx - A.x);
      if (this.pre(A, B, M, -(rvx * M.nx + rvy * M.ny), !o) === false) return;
      if (A.dead || B.dead) return;
    }
    var c = contact(A, B, o);
    c.stamp = this.count;
    if (!o) this.cons.set(key, c);
    c.key = key;
    this.list.push(c);
  };

  World.prototype.step = function () {
    var dt = this.dt, bodies = this.bodies, n = bodies.length, i, j, k, q, b, c, A, B, it;
    for (i = 0; i < n; i++) {
      b = bodies[i];
      if (b.type !== 1 || b.sleep) continue;
      b.vx += this.gx * b.gs * dt; b.vy += this.gy * b.gs * dt;
      if (this.force) this.force(b, dt);
    }
    if (!this.cells) this.buildCells();
    this.count++;
    var prev = this.list, list = this.list = [], mov = this.mov;
    mov.length = 0;
    for (i = 0; i < n; i++) if (bodies[i].type !== 0) mov.push(bodies[i]);
    var G = this.gs, nm = mov.length;
    for (i = 0; i < nm; i++) {
      A = mov[i];
      if (A.dead) continue;
      var ax0 = A.x0 - MARGIN, ax1 = A.x1 + MARGIN, ay0 = A.y0 - MARGIN, ay1 = A.y1 + MARGIN;
      for (j = i + 1; j < nm; j++) {
        B = mov[j];
        if (ax0 > B.x1 || B.x0 > ax1 || ay0 > B.y1 || B.y0 > ay1 || B.dead) continue;
        this.pair(A, B);
        if (A.dead) break;
      }
      if (A.dead || A.type === 2) continue;
      var x0 = Math.floor((A.x0 - 0.1) / G), x1 = Math.floor((A.x1 + 0.1) / G), y0 = Math.floor((A.y0 - 0.1) / G), y1 = Math.floor((A.y1 + 0.1) / G), tag = ++this.mark;
      for (var gx = x0; gx <= x1 && !A.dead; gx++) for (var gy = y0; gy <= y1 && !A.dead; gy++) {
        var l = this.cells ? this.cells.get(gx * 4096 + gy) : null;
        if (!l) continue;
        for (q = 0; q < l.length; q++) {
          B = l[q];
          if (B.dead || B.seen === tag) continue;
          B.seen = tag;
          this.pair(A, B);
          if (A.dead) break;
        }
      }
    }
    for (i = 0; i < prev.length; i++) { c = prev[i]; if (c.stamp !== this.count) this.cons.delete(c.key); }
    // who wakes whom, then the contacts that want working out
    var act = this.act;
    act.length = 0;
    for (i = 0; i < list.length; i++) {
      c = list[i]; A = c.A; B = c.B;
      if (A.dead || B.dead) continue;
      if (A.type === 1 && B.type === 1) {
        if (A.sleep !== B.sleep) { var aw = A.sleep ? B : A; if (aw.vx * aw.vx + aw.vy * aw.vy + aw.w * aw.w > 0.6) this.wakeAround(A.sleep ? A : B); }
      } else if (A.type === 2 && B.sleep && (A.vx || A.vy || A.w)) this.wakeAround(B);
      else if (B.type === 2 && A.sleep && (B.vx || B.vy || B.w)) this.wakeAround(A);
    }
    for (i = 0; i < list.length; i++) {
      c = list[i]; A = c.A; B = c.B;
      if (A.dead || B.dead || ((A.type !== 1 || A.sleep) && (B.type !== 1 || B.sleep))) continue;
      act.push(c);
      c.aim = A.sleep ? 0 : A.im; c.bim = B.sleep ? 0 : B.im; c.aI = A.sleep ? 0 : A.iI; c.bI = B.sleep ? 0 : B.iI;
      var im = c.aim + c.bim, nx = c.nx, ny = c.ny, tx = -ny, ty = nx;
      for (k = 0; k < c.n; k++) {
        var r1x = c.px[k] - A.x, r1y = c.py[k] - A.y, r2x = c.px[k] - B.x, r2y = c.py[k] - B.y;
        c.r1x[k] = r1x; c.r1y[k] = r1y; c.r2x[k] = r2x; c.r2y[k] = r2y;
        var rn1 = r1x * ny - r1y * nx, rn2 = r2x * ny - r2y * nx, rt1 = r1x * ty - r1y * tx, rt2 = r2x * ty - r2y * tx;
        c.mn[k] = 1 / (im + c.aI * rn1 * rn1 + c.bI * rn2 * rn2); c.mt[k] = 1 / (im + c.aI * rt1 * rt1 + c.bI * rt2 * rt2);
        var s = c.sep[k], bias = s > 0 ? -s / dt : Math.min(MAXBIAS, -BETA / dt * Math.min(0, s + SLOP));
        var vn0 = (B.vx - B.w * r2y - A.vx + A.w * r1y) * nx + (B.vy + B.w * r2x - A.vy - A.w * r1x) * ny;
        c.bias[k] = vn0 < -REST_V ? Math.max(bias, -c.re * vn0) : bias;
      }
    }
    // last step's pushes, in a pass of their own, so a stack's own weight never reads as a bounce
    for (i = 0; i < act.length; i++) {
      c = act[i]; A = c.A; B = c.B;
      for (k = 0; k < c.n; k++) {
        var Qx = c.Pn[k] * c.nx - c.Pt[k] * c.ny, Qy = c.Pn[k] * c.ny + c.Pt[k] * c.nx;
        A.vx -= Qx * c.aim; A.vy -= Qy * c.aim; A.w -= c.aI * (c.r1x[k] * Qy - c.r1y[k] * Qx);
        B.vx += Qx * c.bim; B.vy += Qy * c.bim; B.w += c.bI * (c.r2x[k] * Qy - c.r2y[k] * Qx);
      }
    }
    var J = this.joints;
    for (i = 0; i < J.length; i++) preJoint(J[i], dt);
    for (it = 0; it < this.iters; it++) {
      for (i = 0; i < J.length; i++) solveJoint(J[i], dt);
      for (q = 0; q < act.length; q++) solve(act[q]);
    }
    for (i = 0; i < n; i++) {
      b = bodies[i];
      if (b.type === 0 || b.sleep || b.dead) continue;
      if (b.type === 2 && !b.vx && !b.vy && !b.w) continue;
      b.x += b.vx * dt; b.y += b.vy * dt;
      var th = b.w * dt;
      if (th) {
        b.a += th;
        var co = b.c - b.s * th - b.c * th * th * 0.5, si = b.s + b.c * th - b.s * th * th * 0.5, ln = 1 / Math.sqrt(co * co + si * si);
        b.c = co * ln; b.s = si * ln;
      }
      b.xf();
      if (b.type === 1) { if (b.vx * b.vx + b.vy * b.vy < 0.09 && b.w * b.w < 0.02) b.still += dt; else b.still = 0; }
    }
    if (this.count % 12 === 0) this.settle();
    this.sweep();
  };
  /* one contact, once over: push apart, then rub */
  function solve(c) {
    var A = c.A, B = c.B, aim = c.aim, bim = c.bim, aI = c.aI, bI = c.bI, nx = c.nx, ny = c.ny;
    var avx = A.vx, avy = A.vy, aw = A.w, bvx = B.vx, bvy = B.vy, bw = B.w;
    for (var k = 0; k < c.n; k++) {
      var r1x = c.r1x[k], r1y = c.r1y[k], r2x = c.r2x[k], r2y = c.r2y[k];
      var vn = (bvx - bw * r2y - avx + aw * r1y) * nx + (bvy + bw * r2x - avy - aw * r1x) * ny, o = c.Pn[k], P = o + c.mn[k] * (c.bias[k] - vn);
      if (P < 0) P = 0;
      c.Pn[k] = P;
      var d = P - o, Px = d * nx, Py = d * ny;
      avx -= Px * aim; avy -= Py * aim; aw -= aI * (r1x * Py - r1y * Px); bvx += Px * bim; bvy += Py * bim; bw += bI * (r2x * Py - r2y * Px);
      var vt = (bvy + bw * r2x - avy - aw * r1x) * nx - (bvx - bw * r2y - avx + aw * r1y) * ny + c.surf;
      var mx = c.fr * P, ot = c.Pt[k], T = ot - c.mt[k] * vt;
      if (T > mx) T = mx; else if (T < -mx) T = -mx;
      c.Pt[k] = T; d = T - ot; Px = -d * ny; Py = d * nx;
      avx -= Px * aim; avy -= Py * aim; aw -= aI * (r1x * Py - r1y * Px); bvx += Px * bim; bvy += Py * bim; bw += bI * (r2x * Py - r2y * Px);
    }
    A.vx = avx; A.vy = avy; A.w = aw; B.vx = bvx; B.vy = bvy; B.w = bw;
  }
  /* heaps in which nothing has moved for a third of a second go to sleep */
  World.prototype.settle = function () {
    var p = {}, mn = {}, kin = {}, awake = this.bodies.filter(function (b) { return b.type === 1 && !b.sleep; }), i;
    if (!awake.length) return;
    function root(x) { while (p[x] !== x) x = p[x]; return x; }
    function join(a, b) { if (p[a] !== undefined && p[b] !== undefined) { var x = root(a), y = root(b); if (x !== y) p[Math.max(x, y)] = Math.min(x, y); } }
    for (i = 0; i < awake.length; i++) p[awake[i].id] = awake[i].id;
    this.cons.forEach(function (c) {
      join(c.A.id, c.B.id);
      if (c.A.type === 2 && (c.A.vx || c.A.vy || c.A.w)) kin[c.B.id] = 1;
      if (c.B.type === 2 && (c.B.vx || c.B.vy || c.B.w)) kin[c.A.id] = 1;
    });
    this.joints.forEach(function (j) { if (j.A && j.B) join(j.A.id, j.B.id); });
    awake.forEach(function (b) { var r = root(b.id), s = kin[b.id] ? 0 : b.still; if (mn[r] === undefined || s < mn[r]) mn[r] = s; });
    awake.forEach(function (b) { if (mn[root(b.id)] > 0.35) { b.sleep = true; b.vx = b.vy = b.w = 0; } });
  };
  /* the first solid thing within r of a point (skip: fn(b) -> true to pass through it).
     Only the aim line asks: it changes nothing. */
  World.prototype.at = function (x, y, r, skip) {
    for (var i = 0; i < this.bodies.length; i++) {
      var b = this.bodies[i];
      if (b.dead || x < b.x0 - r || x > b.x1 + r || y < b.y0 - r || y > b.y1 + r || (skip && skip(b))) continue;
      if (b.r) { if ((x - b.x) * (x - b.x) + (y - b.y) * (y - b.y) < (b.r + r) * (b.r + r)) return b; continue; }
      var out = false;
      for (var k = 0; k < b.wv.length; k += 2) if ((x - b.wv[k]) * b.wn[k] + (y - b.wv[k + 1]) * b.wn[k + 1] > r) { out = true; break; }
      if (!out) return b;
    }
    return null;
  };

  TT.World = World;
  TT.Body = Body;
  /* a new set numbers its things from one again: the numbers are how a picture finds its thing */
  TT.resetIds = function () { next = 1; };
})(typeof window !== 'undefined' ? window : globalThis);
