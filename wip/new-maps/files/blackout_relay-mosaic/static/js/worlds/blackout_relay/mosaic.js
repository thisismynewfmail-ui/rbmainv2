/* Parc del Drac -- the sculpted shapes, the broken-tile painters, the sounds,
   the moving scenery, the arrival scene and the world-page picture of the
   Blackout Relay's mosaic park (app/game/maps/relay/mosaic.py). */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  // ================================================================ shapes
  /* The park's architect could not abide a straight line, and a box is all
     straight lines, so what curves here is modelled: leaning columns, arches,
     vaults, dished ceilings, the serpent bench.  Every one is baked once into
     the unit cube, like the engine's own shapes (static/js/engine/shapes.js),
     and drawn instanced by name; the map puts plain blocks behind them for
     anybody to bump into. */
  var G = global.Geometry;
  function Mesh() { this.p = []; this.n = []; this.u = []; this.i = []; }
  Mesh.prototype.v = function (p, n, u) {
    this.p.push(p[0], p[1], p[2]); this.n.push(n[0], n[1], n[2]); this.u.push(u[0], u[1]);
    return this.p.length / 3 - 1;
  };
  Mesh.prototype.quad = function (a, b, c, d) { this.i.push(a, b, c, a, c, d); };
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function unit(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  /* A surface given point by point: at(u, v) for u, v in 0..1; ``faces`` is a
     direction the surface looks in, near enough to tell its two sides apart;
     ``nv`` how many rows, or a list of where each of them lies. */
  Mesh.prototype.sheet = function (nu, nv, at, uv, faces) {
    var base = this.p.length / 3, e = 1e-3, r, s, rows = nv.length ? nv : null;
    if (rows) nv = rows.length - 1;
    for (r = 0; r <= nv; r++) {
      for (s = 0; s <= nu; s++) {
        var u = s / nu, v = rows ? rows[r] : r / nv;
        var u0 = Math.max(0, u - e), u1 = Math.min(1, u + e), v0 = Math.max(0, v - e), v1 = Math.min(1, v + e);
        var a = at(u0, v), b = at(u1, v), c = at(u, v0), d = at(u, v1), p = at(u, v);
        var n = unit(cross([b[0] - a[0], b[1] - a[1], b[2] - a[2]], [d[0] - c[0], d[1] - c[1], d[2] - c[2]]));
        var f = faces(p, u, v);
        if (n[0] * f[0] + n[1] * f[1] + n[2] * f[2] < 0) n = [-n[0], -n[1], -n[2]];
        this.v(p, n, uv ? uv(u, v, p) : [u, v]);
      }
    }
    for (r = 0; r < nv; r++) {
      for (s = 0; s < nu; s++) {
        var q = base + r * (nu + 1) + s;
        this.quad(q, q + 1, q + nu + 2, q + nu + 1);
      }
    }
    return this;
  };
  Mesh.prototype.done = function (name) {
    var p = this.p, n = this.n, x = this.i;
    for (var t = 0; t < x.length; t += 3) {
      var a = x[t] * 3, b = x[t + 1] * 3, c = x[t + 2] * 3;
      var f = cross([p[b] - p[a], p[b + 1] - p[a + 1], p[b + 2] - p[a + 2]],
                    [p[c] - p[a], p[c + 1] - p[a + 1], p[c + 2] - p[a + 2]]);
      if (f[0] * (n[a] + n[b] + n[c]) + f[1] * (n[a + 1] + n[b + 1] + n[c + 1]) + f[2] * (n[a + 2] + n[b + 2] + n[c + 2]) < 0) {
        var s = x[t + 1]; x[t + 1] = x[t + 2]; x[t + 2] = s;
      }
    }
    if (G && G.register) {
      G.register(name, { positions: new Float32Array(p), normals: new Float32Array(n),
                         uvs: new Float32Array(this.u), indices: new Uint16Array(x) });
    }
    return this;
  };
  function smooth(k) { k = k < 0 ? 0 : (k > 1 ? 1 : k); return k * k * (3 - 2 * k); }
  /* A picture laid ``n`` times along a shape, every other one turned over so
     that each joins the next (a decal is one cell of an atlas: it cannot
     repeat by itself).  The rows of the mesh must fall on the folds. */
  function fold(t, n) { t = (t * n) % 2; return t > 1 ? 2 - t : t; }
  function ramp(t, list) {
    // a profile given as [t, value] pairs, eased between them
    for (var i = 1; i < list.length; i++) {
      if (t <= list[i][0]) {
        var k = (t - list[i - 1][0]) / (list[i][0] - list[i - 1][0] || 1);
        return list[i - 1][1] + (list[i][1] - list[i - 1][1]) * smooth(k);
      }
    }
    return list[list.length - 1][1];
  }

  if (G && G.register) {
    /* A leaning column: twice as wide as it is thick, its foot at -x and its
       head at +x, fluted in a slow twist, the head flaring to carry. */
    var LEAN = [[0, 0.98], [0.035, 0.98], [0.075, 0.74], [0.5, 0.66], [0.82, 0.68], [0.93, 0.86], [1, 1.0]];
    new Mesh().sheet(16, [0, 0.035, 0.075, 0.25, 0.5, 0.68, 0.82, 0.93, 1], function (u, v) {
      var a = u * TAU, r = ramp(v, LEAN) * (1 + 0.045 * Math.cos(8 * a + v * 5) * (v > 0.07 && v < 0.9 ? 1 : 0));
      var c = -0.25 + 0.5 * (0.45 * smooth(v) + 0.55 * v);
      return [c + Math.cos(a) * 0.25 * r, v - 0.5, Math.sin(a) * 0.5 * r];
    }, function (u, v) { return [u, fold(v, 2)]; }, function (p, u) { return [Math.cos(u * TAU), 0, Math.sin(u * TAU)]; }).done('mosaic_lean');

    /* The same, upright: the hall's fat columns (the solid part is a plain
       cylinder inside it). */
    var STAND = [[0, 1.0], [0.05, 1.0], [0.08, 0.86], [0.3, 0.84], [0.72, 0.76], [0.84, 0.78], [0.94, 0.95], [1, 1.0]];
    new Mesh().sheet(16, [0, 0.05, 0.08, 0.3, 0.34, 0.72, 0.8, 0.84, 0.94, 1], function (u, v) {
      var a = u * TAU, fl = v > 0.31 && v < 0.82 ? 1 : 0;
      var r = 0.5 * ramp(v, STAND) * (1 - 0.06 * fl * (0.5 + 0.5 * Math.cos(8 * a)));
      return [Math.cos(a) * r, v - 0.5, Math.sin(a) * r];
    }, null, function (p, u) { return [Math.cos(u * TAU), 0, Math.sin(u * TAU)]; }).done('mosaic_column');

    /* An arched opening: the square corners filled in down to the curve, so
       a plain doorway between blocks reads as an arch.  Set it in the hole,
       as deep as the wall. */
    (function () {
      var m = new Mesh(), n = 22;
      var curve = function (x) { return -0.5 + 0.95 * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(2 * x), 3)), 0.5); };
      [1, -1].forEach(function (side) {
        m.sheet(n, 1, function (u, v) {
          var x = -0.5 * Math.cos(u * Math.PI), y = curve(x);
          return [x, y + (0.5 - y) * v, side * 0.5];
        }, function (u, v, p) { return [p[0] * side + 0.5, p[1] + 0.5]; }, function () { return [0, 0, side]; });
      });
      m.sheet(n, 1, function (u, v) {
        var x = -0.5 * Math.cos(u * Math.PI);
        return [x, curve(x), v - 0.5];
      }, null, function (p) { return [-p[0], -1, 0]; });
      m.done('mosaic_arch');
    })();

    /* A barrel vault's underside, running along z: its springing at the
       bottom of the box and its crown at the top. */
    new Mesh().sheet(16, 1, function (u, v) {
      var a = u * Math.PI, x = -0.5 * Math.cos(a);
      return [x, -0.5 + Math.pow(Math.max(0, 1 - Math.pow(Math.abs(2 * x), 2.3)), 0.5), v - 0.5];
    }, null, function (p) { return [-p[0], -1, 0]; }).done('mosaic_vault');

    /* The inside of a breaking wave: the wall at the back (-z) curling over
       to the ceiling in front (+z). */
    new Mesh().sheet(1, 12, function (u, v) {
      var a = v * Math.PI / 2;
      return [u - 0.5, -0.5 + Math.sin(a), -0.5 + (1 - Math.cos(a))];
    }, null, function () { return [0, -1, 1]; }).done('mosaic_curl');

    /* One bay of the hall's ceiling: a square plate with a dish sunk up into
       it, all facing down, its picture printed right across. */
    (function () {
      var m = new Mesh(), R = 0.455;
      var flat = function (u, v, p) { return [p[0] + 0.5, p[2] + 0.5]; };
      m.sheet(24, 1, function (u, v) {
        var a = u * TAU, c = Math.cos(a), s = Math.sin(a), k = 0.5 / Math.max(Math.abs(c), Math.abs(s));
        var r = R + (k - R) * v;
        return [c * r, -0.5, s * r];
      }, flat, function () { return [0, -1, 0]; });
      m.sheet(24, [0, 0.22, 0.45, 0.72, 1], function (u, v) {
        var a = u * TAU, b = v * Math.PI / 2 * 0.985, r = R * Math.cos(b);
        return [Math.cos(a) * r, -0.5 + Math.sin(b), Math.sin(a) * r];
      }, flat, function (p) { return [-p[0], -0.4, -p[2]]; });
      m.done('mosaic_dish');
    })();

    /* The serpent bench: a seat and its back following a wave, cut into the
       four quarters of the wave (each its own cell of tiles, or the shards
       would smear).  The wave is WL long and swings WA either side; the back
       is on the +z side.  The box a quarter is drawn in is WL/4 by 4 by WD. */
    (function () {
      var WL = 18, WA = 3.1, WH = 4.0, WD = 10.0;
      var PROF = [[-1.7, 0], [-1.7, 1.35], [-1.55, 1.6], [-0.15, 1.52], [0.05, 1.9], [0.3, 3.45], [0.5, 3.86],
                  [0.82, 4.0], [1.1, 3.8], [1.2, 3.3], [1.2, 0]];
      var len = [0], i;
      for (i = 1; i < PROF.length; i++) len.push(len[i - 1] + Math.hypot(PROF[i][0] - PROF[i - 1][0], PROF[i][1] - PROF[i - 1][1]));
      var total = len[len.length - 1];
      for (var q = 0; q < 4; q++) {
        (function (q) {
          var m = new Mesh(), x0 = q * WL / 4, mid = x0 + WL / 8;
          var place = function (u, k) {
            var x = x0 + u * WL / 4, a = x / WL * TAU, z = WA * Math.sin(a), sl = WA * TAU / WL * Math.cos(a);
            var nl = Math.hypot(sl, 1), nx = -sl / nl, nz = 1 / nl;
            return [(x + nx * PROF[k][0] - mid) / (WL / 4), PROF[k][1] / WH - 0.5, (z + nz * PROF[k][0]) / WD];
          };
          for (var k = 0; k < PROF.length - 1; k++) {
            (function (k) {
              m.sheet(8, 1, function (u, v) {
                var a = place(u, k), b = place(u, k + 1);
                return [a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v, a[2] + (b[2] - a[2]) * v];
              }, function (u, v) { return [u, (len[k] + (len[k + 1] - len[k]) * v) / total]; },
              function () {
                var dn = PROF[k + 1][0] - PROF[k][0], dy = PROF[k + 1][1] - PROF[k][1];
                return [0, dn, -dy];
              });
            })(k);
          }
          m.done('mosaic_bench' + q);
        })(q);
      }
    })();

    /* A twisted chimney: six flutes going one and a quarter times round. */
    var CHIM = [[0, 0.98], [0.06, 0.98], [0.12, 0.74], [0.45, 0.62], [0.74, 0.8], [0.84, 0.98], [0.93, 0.86], [1, 0.05]];
    new Mesh().sheet(24, [0, 0.05, 0.06, 0.12, 0.22, 1 / 3, 0.45, 0.56, 2 / 3, 0.75, 0.84, 0.93, 0.97, 1], function (u, v) {
      var a = u * TAU, tw = v * TAU * 1.25;
      var r = 0.5 * ramp(v, CHIM) * (v > 0.05 && v < 0.97 ? 1 - 0.13 * (0.5 + 0.5 * Math.cos(6 * a + tw)) : 1);
      return [Math.cos(a) * r, v - 0.5, Math.sin(a) * r];
    }, function (u, v) { return [fold(u, 2), fold(v, 3)]; }, function (p, u, v) { return [Math.cos(u * TAU), v > 0.93 ? 1.5 : 0, Math.sin(u * TAU)]; }).done('mosaic_chimney');

    /* A mushroom of a cap: for chimneys, kiosks and the lodges' towers. */
    var CAP = [[0, 0.36], [0.1, 0.42], [0.22, 0.86], [0.36, 1.0], [0.55, 0.93], [0.78, 0.66], [0.92, 0.36], [1, 0.03]];
    new Mesh().sheet(20, [0, 0.1, 0.2, 0.27, 0.36, 0.5, 0.66, 0.8, 0.92, 1], function (u, v) {
      var a = u * TAU, r = 0.5 * ramp(v, CAP);
      return [Math.cos(a) * r, v - 0.5, Math.sin(a) * r];
    }, function (u, v) { return [fold(u, 4), fold(v, 2)]; }, function (p, u, v) { return [Math.cos(u * TAU), v < 0.25 ? -0.6 : 0.8, Math.sin(u * TAU)]; }).done('mosaic_cap');

    /* A spine of the dragon's back: a swept fin in the x-y plane, its tip
       laid back toward -x, a little thicker at the root. */
    (function () {
      var m = new Mesh();
      var bez = function (a, b, c, t) { var s = 1 - t; return [s * s * a[0] + 2 * s * t * b[0] + t * t * c[0], s * s * a[1] + 2 * s * t * b[1] + t * t * c[1]]; };
      var lead = function (t) { return bez([0.5, -0.5], [0.34, 0.28], [-0.46, 0.5], t); };
      var trail = function (t) { return bez([-0.38, -0.5], [-0.02, -0.12], [-0.46, 0.5], t); };
      [1, -1].forEach(function (side) {
        m.sheet(6, 10, function (u, v) {
          var a = lead(v), b = trail(v), th = (1 - v * 0.75) * 0.5 * Math.pow(Math.sin(Math.min(1, u * 1.0) * Math.PI), 0.35);
          return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, side * th * (u <= 0 || u >= 1 ? 0 : 1)];
        }, function (u, v, p) { return [p[0] * side + 0.5, p[1] + 0.5]; }, function () { return [0, 0, side]; });
      });
      m.done('mosaic_fin');
    })();

    /* A palm frond: root at -z, arching over and down to its tip at +z,
       leaflets cut into both edges; drawn on both faces. */
    (function () {
      var m = new Mesh(), n = 14;
      var mid = function (t) { return [0, -0.5 + Math.sin(Math.min(1, t * 1.02) * Math.PI * 0.78) * 1.0, t - 0.5]; };
      [1, -1].forEach(function (face) {
        [1, -1].forEach(function (side) {
          for (var k = 0; k < n; k++) {
            var t0 = k / n, t1 = (k + 1) / n;
            var w = 0.5 * Math.pow(Math.sin(Math.min(1, 0.08 + t0 * 0.95) * Math.PI), 0.6);
            var a = mid(t0), b = mid(t1), lift = face * 0.004;
            var tipZ = t1 - 0.5 + 0.09, drop = 0.16 + 0.1 * t0;
            var n1 = unit([side * 0.35 * face, face, -0.25 * face]);
            var i0 = m.v([a[0], a[1] + lift, a[2]], n1, [0.5, t0]);
            var i1 = m.v([b[0], b[1] + lift, b[2]], n1, [0.5, t1]);
            var i2 = m.v([side * w, b[1] - drop + lift, Math.min(0.5, tipZ)], n1, [0.5 + side * 0.5, t1]);
            m.i.push(i0, i1, i2);
          }
        });
      });
      m.done('mosaic_frond');
    })();

    /* A snail's shell, seen from its side: a tube coiled two and a half
       times round into its middle, the mouth at the bottom. */
    (function () {
      var m = new Mesh(), TURNS = 2.6;
      var spine = function (t) {
        var a = -Math.PI / 2 - t * TURNS * TAU, R = 0.315 * Math.pow(1 - t, 1.15);
        return { a: a, R: R, r: 0.185 * Math.pow(1 - t, 0.85) + 0.012 };
      };
      for (var k = 0; k < 8; k++) {
        (function (k) {
          m.sheet(12, 10, function (u, w) {
            var v = (k + w) / 8, s = spine(v), b = u * TAU, rr = s.R + Math.cos(b) * s.r;
            // the coils stand out more toward the middle, as a shell's do
            var bulge = 0.5 * (0.62 + 0.38 * Math.sin(Math.min(1, v * 1.3) * Math.PI / 2));
            return [Math.cos(s.a) * rr, Math.sin(s.a) * rr, Math.sin(b) * (s.r / 0.2) * bulge * 0.62];
          }, function (u, w) { return [w, u]; }, function (p, u, w) {
            var s = spine((k + w) / 8), b = u * TAU;
            return [Math.cos(s.a) * Math.cos(b), Math.sin(s.a) * Math.cos(b), Math.sin(b)];
          });
        })(k);
      }
      m.done('mosaic_shell');
    })();

    /* A wavy edge: a plate whose top is one long wave (a parapet, an eave, a
       row of icing when it is hung upside down). */
    (function () {
      var m = new Mesh(), n = 14;
      var top = function (x) { return 0.5 - 0.27 * (1 - Math.cos((x + 0.5) * TAU)); };
      [1, -1].forEach(function (side) {
        m.sheet(n, 1, function (u, v) { return [u - 0.5, -0.5 + (top(u - 0.5) + 0.5) * v, side * 0.5]; },
                function (u, v, p) { return [p[0] * side + 0.5, p[1] + 0.5]; }, function () { return [0, 0, side]; });
      });
      m.sheet(n, 1, function (u, v) { return [u - 0.5, top(u - 0.5), v - 0.5]; }, null, function () { return [0, 1, 0]; });
      [1, -1].forEach(function (side) {
        m.sheet(1, 1, function (u, v) { return [side * 0.5, -0.5 + (top(side * 0.5) + 0.5) * v, u - 0.5]; }, null,
                function () { return [side, 0, 0]; });
      });
      m.sheet(1, 1, function (u, v) { return [u - 0.5, -0.5, v - 0.5]; }, null, function () { return [0, -1, 0]; });
      m.done('mosaic_wave');
    })();
    /* A dragon's horn: a tapering tube, its root at the bottom (+x side),
       curling up and back to its point at -x. */
    (function () {
      var path = function (t) {
        // a quarter of a spiral: up first, then back
        var a = t * 1.45, r = 0.92;
        return [0.36 - (1 - Math.cos(a)) * r * 0.86, -0.5 + Math.sin(a) * r * 0.98];
      };
      new Mesh().sheet(12, 18, function (u, v) {
        var p = path(v), q = path(Math.min(1, v + 0.01)), q0 = path(Math.max(0, v - 0.01));
        var tx = q[0] - q0[0], ty = q[1] - q0[1], l = Math.hypot(tx, ty) || 1;
        var nx = -ty / l, ny = tx / l, a = u * TAU;
        var r = 0.15 * Math.pow(1 - v, 0.8) * (1 + 0.1 * Math.sin(v * 46)) + 0.004;
        return [p[0] + nx * Math.cos(a) * r, p[1] + ny * Math.cos(a) * r, Math.sin(a) * r * 3.3];
      }, function (u, v) { return [u, v]; }, function (p, u, v) {
        var q = path(Math.min(1, v + 0.01)), q0 = path(Math.max(0, v - 0.01));
        var tx = q[0] - q0[0], ty = q[1] - q0[1], l = Math.hypot(tx, ty) || 1, a = u * TAU;
        return [-ty / l * Math.cos(a), tx / l * Math.cos(a), Math.sin(a)];
      }).done('mosaic_horn');
    })();

    /* An egg, cracked across: the cup of it, and the cap. */
    ['mosaic_egg0', 'mosaic_egg1'].forEach(function (name, top) {
      var at = function (u, v) {
        var a = u * TAU, crack = 0.52 + 0.05 * (((u * 9) % 1) < 0.5 ? (u * 9) % 1 : 1 - (u * 9) % 1) * 2;
        var y = top ? crack + (1 - crack) * v : crack * v, r = 0.5 * Math.pow(Math.max(0, Math.sin(Math.PI * Math.pow(y, 0.84))), 0.62);
        return [Math.cos(a) * r, y - 0.5, Math.sin(a) * r];
      };
      new Mesh().sheet(36, 9, at, function (u, v) { return [fold(u, 4), fold(v, 1)]; }, function (p) { return [p[0], p[1] * 0.6, p[2]]; }).done(name);
    });

    /* A tooth (or a claw): four-sided, coming to a point that leans to +x. */
    (function () {
      var m = new Mesh(), n = 5;
      var ring = function (v) { return { r: 0.5 * Math.pow(1 - v, 0.72), x: 0.34 * v * v, y: v - 0.5 }; };
      for (var f = 0; f < 4; f++) for (var j = 0; j < n; j++) {
        var a = ring(j / n), b = ring((j + 1) / n), t0 = f * Math.PI / 2 + Math.PI / 4, t1 = t0 + Math.PI / 2, q = Math.SQRT2;
        var P = [[a, t0], [a, t1], [b, t1], [b, t0]].map(function (k) { return [k[0].x + Math.cos(k[1]) * k[0].r * q, k[0].y, Math.sin(k[1]) * k[0].r * q]; });
        var c0 = Math.cos((t0 + t1) / 2), s0 = Math.sin((t0 + t1) / 2), N = unit([c0, 0.35, s0]);
        var i = P.map(function (p, k) { return m.v(p, N, [k === 0 || k === 3 ? 0 : 1, (j + (k > 1 ? 1 : 0)) / n]); });
        m.quad(i[0], i[1], i[2], i[3]);
      }
      m.done('mosaic_tooth');
    })();

    /* A dragon's frill: a fan folded like a paper one, its root in the
       bottom corner at -x, its rim scalloped; its picture is printed right
       across it, and it is drawn on both faces. */
    (function () {
      var m = new Mesh(), RIBS = 7, A0 = -0.16, A1 = 1.66;
      var at = function (u, v) {
        var a = A0 + (A1 - A0) * u, f = u * RIBS - Math.floor(Math.min(u * RIBS, RIBS - 1e-6));
        var rim = 0.80 + 0.11 * Math.sin(Math.min(1, Math.max(0, f)) * Math.PI);
        var r = 0.05 + (rim - 0.05) * v;
        var fold = Math.abs(((u * RIBS) % 1) * 2 - 1);
        return [-0.40 + Math.cos(a) * r, -0.40 + Math.sin(a) * r, (fold - 0.5) * 0.9 * v];
      };
      [1, -1].forEach(function (side) {
        m.sheet(RIBS * 6, 6, function (u, v) {
          var p = at(u, v);
          return [p[0], p[1], p[2] + side * 0.02];
        }, function (u, v, p) { return [p[0] + 0.5, p[1] + 0.5]; }, function () { return [0, 0, side]; });
      });
      m.done('mosaic_frill');
    })();

    /* A clump: leaves, blossom, bougainvillea -- a lumpy ball, faceted. */
    (function () {
      var m = new Mesh(), nu = 9, nv = 6;
      var at = function (u, v) {
        var a = u * TAU, b = (v - 0.5) * Math.PI;
        var lump = 1 - 0.16 * (0.5 + 0.5 * Math.sin(a * 3 + v * 9)) - 0.08 * (0.5 + 0.5 * Math.cos(a * 5 - v * 7));
        var c = Math.cos(b) * 0.5 * lump;
        return [Math.cos(a) * c, Math.sin(b) * 0.5 * (0.94 + 0.06 * lump), Math.sin(a) * c];
      };
      for (var r = 0; r < nv; r++) for (var s = 0; s < nu; s++) {
        var p = [at(s / nu, r / nv), at((s + 1) / nu, r / nv), at((s + 1) / nu, (r + 1) / nv), at(s / nu, (r + 1) / nv)];
        var mid = [0, 1, 2].map(function (k) { return (p[0][k] + p[1][k] + p[2][k] + p[3][k]) / 4; });
        var n = unit(cross([p[2][0] - p[0][0], p[2][1] - p[0][1], p[2][2] - p[0][2]], [p[3][0] - p[1][0], p[3][1] - p[1][1], p[3][2] - p[1][2]]));
        if (n[0] * mid[0] + n[1] * mid[1] + n[2] * mid[2] < 0) n = [-n[0], -n[1], -n[2]];
        // half faceted, half round: crisp without looking like a cut stone
        var i = p.map(function (q, k) {
          var o = unit(q);
          return m.v(q, unit([n[0] + o[0] * 0.7, n[1] + o[1] * 0.7, n[2] + o[2] * 0.7]),
                     [((s * 7 + r * 4) % 3 + (k === 1 || k === 2 ? 1 : 0)) / 3, ((s * 2 + r * 5) % 3 + (k > 1 ? 1 : 0)) / 3]);
        });
        m.quad(i[0], i[1], i[2], i[3]);
      }
      m.done('mosaic_puff');
    })();

    /* A palm's trunk: ringed, thicker at the foot, bowing a little to +x. */
    new Mesh().sheet(7, 16, function (u, v) {
      var a = u * TAU, ring = 1 + 0.1 * (1 - ((v * 8 + 1e-6) % 1));
      var r = ramp(v, [[0, 0.5], [0.06, 0.36], [0.5, 0.26], [0.94, 0.24], [1, 0.34]]) * ring * 0.82;
      return [Math.cos(a) * r + 0.06 * Math.sin(v * Math.PI), v - 0.5, Math.sin(a) * r];
    }, null, function (p, u) { return [Math.cos(u * TAU), 0.15, Math.sin(u * TAU)]; }).done('mosaic_trunk');

    /* A little round thing -- an orange, a lamp's light -- for where there
       are hundreds of them. */
    new Mesh().sheet(10, 6, function (u, v) {
      var a = u * TAU, b = (v - 0.5) * Math.PI * 0.98;      // (never quite a point: a point has no normal)
      return [Math.cos(a) * Math.cos(b) * 0.5, Math.sin(b) * 0.5, Math.sin(a) * Math.cos(b) * 0.5];
    }, null, function (p, u, v) { return [p[0], v === 0 ? -1 : (v === 1 ? 1 : p[1]), p[2]]; }).done('mosaic_ball');

    /* A drip of icing, of moss, of a fringe: a wavy hem hung from its top
       edge, thin, three drops to the piece. */
    (function () {
      var m = new Mesh(), n = 18;
      var low = function (x) { return -0.5 + 0.62 * (1 - Math.pow(Math.abs(Math.sin((x + 0.5) * 3 * Math.PI)), 0.6)); };
      [1, -1].forEach(function (side) {
        m.sheet(n, 1, function (u, v) { var x = u - 0.5, y = low(x); return [x, y + (0.5 - y) * v, side * 0.5]; },
                function (u, v, p) { return [p[0] * side + 0.5, p[1] + 0.5]; }, function () { return [0, 0, side]; });
      });
      m.sheet(n, 1, function (u, v) { return [u - 0.5, low(u - 0.5), v - 0.5]; }, null, function () { return [0, -1, 0]; });
      m.sheet(1, 1, function (u, v) { return [u - 0.5, 0.5, v - 0.5]; }, null, function () { return [0, 1, 0]; });
      m.done('mosaic_drip');
    })();
  }

  // =============================================================== painters
  /* Trencadis: pictures laid in broken tile.  ``shards`` cuts a cell into
     irregular pieces (the nearest of a jittered grid of seeds, wrapped round
     so one cell joins the next), gives each piece a colour out of the region
     of the picture it lies in, tilts it a little so no two catch the light
     alike, and runs grout along every edge -- between pieces, and round the
     picture's own shapes, the way a tiler cuts to a line.

       n, ny   pieces across the cell, and down it
       aspect  how many times wider than high the face it goes on is (the
               cell is square: a stair's riser is not)
       g       half the grout, of a piece's width
       pic     (x, y) -> the region there, x and y in 0..1, y down
       regions a palette (list of colours) for each region; null leaves the
               part's own colour showing through, toned piece by piece
       shade   (x, y) -> how bright it is there (a scale's round back)
       tone    how much the pieces vary          grout  its colour */
  var T = global.Textures;
  function rgbOf(h) { var n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; }
  function rnd(a, b) { var x = Math.sin(a * 127.1 + b * 311.7 + 74.7) * 43758.5453; return x - Math.floor(x); }
  var GROUT = '#fbf3e2';
  function shards(ctx, o) {
    var S = 128, A = o.aspect || 1, NX = o.n || 8, NY = o.ny || Math.max(1, Math.round(NX / A));
    var seed = o.seed || 1, jit = o.jitter === undefined ? 0.8 : o.jitter;
    var cw = A / NX, ch = 1 / NY, px = A / S, py = 1 / S;
    var gw = (o.g === undefined ? 0.072 : o.g) * Math.min(cw, ch);
    var c = document.createElement('canvas'); c.width = c.height = S;
    var g = c.getContext('2d'), im = g.createImageData(S, S), D = im.data;
    // the seeds, and two rows of their neighbours over every edge
    var W = NX + 4, H = NY + 4, sx = new Float32Array(W * H), sy = new Float32Array(W * H), id = new Int16Array(W * H);
    var tone = [], pick = [], tx = [], ty = [], i, j, k;
    for (k = 0; k < NX * NY; k++) {
      var q = seed * 57 + k;
      tone.push(rnd(q, 3) * 2 - 1); pick.push(rnd(q, 4)); tx.push((rnd(q, 5) - 0.5) * 2); ty.push((rnd(q, 6) - 0.5) * 2);
    }
    for (j = 0; j < H; j++) for (i = 0; i < W; i++) {
      var wi = ((i - 2) % NX + NX) % NX, wj = ((j - 2) % NY + NY) % NY, m = wj * NX + wi, e = j * W + i;
      id[e] = m;
      sx[e] = (i - 2 + 0.5 + (rnd(seed * 57 + m, 1) - 0.5) * jit) * cw;
      sy[e] = (j - 2 + 0.5 + (rnd(seed * 57 + m, 2) - 0.5) * jit) * ch;
    }
    // the picture, once over
    var reg = new Int8Array(S * S), pic = o.pic, x, y;
    if (pic) for (y = 0; y < S; y++) for (x = 0; x < S; x++) reg[y * S + x] = pic((x + 0.5) / S, (y + 0.5) / S);
    var cut = o.cut === undefined ? 1 : Math.round(o.cut), cx1 = Math.max(cut ? 1 : 0, Math.round(cut / A));
    var other = function (r, x, y) {
      x = x < 0 ? 0 : (x > S - 1 ? S - 1 : x); y = y < 0 ? 0 : (y > S - 1 ? S - 1 : y);
      return reg[y * S + x] !== r;
    };
    var pal = (o.regions || [null]).map(function (r) { return r && r.map(rgbOf); });
    var amp = o.tone === undefined ? 0.13 : o.tone, gr = rgbOf(o.grout || GROUT), ga = o.groutA === undefined ? 1 : o.groutA;
    for (y = 0; y < S; y++) {
      var Y = (y + 0.5) * py, gj = Math.min(NY - 1, Math.floor(Y / ch));
      for (x = 0; x < S; x++) {
        var X = (x + 0.5) * px, gi = Math.min(NX - 1, Math.floor(X / cw)), d1 = 1e9, d2 = 1e9, a1 = 0, a2 = 0;
        for (var dj = 0; dj < 5; dj++) {
          var row = (gj + dj) * W + gi;
          for (var di = 0; di < 5; di++) {
            var s = row + di, ux = sx[s] - X, uy = sy[s] - Y, dd = ux * ux + uy * uy;
            if (dd < d1) { d2 = d1; a2 = a1; d1 = dd; a1 = s; } else if (dd < d2) { d2 = dd; a2 = s; }
          }
        }
        var ax = sx[a1], ay = sy[a1], ex = sx[a2] - ax, ey = sy[a2] - ay, el = Math.sqrt(ex * ex + ey * ey) || 1;
        var edge = ((ax + sx[a2]) / 2 - X) * ex / el + ((ay + sy[a2]) / 2 - Y) * ey / el;
        var aa = 0.6 * (Math.abs(ex) * px + Math.abs(ey) * py) / el;
        var line = edge < gw - aa ? 1 : (edge > gw + aa ? 0 : (gw + aa - edge) / (2 * aa));
        var at = (y * S + x) * 4, r = pic ? reg[y * S + x] : 0, P = pal[r < 0 ? 0 : r], k1 = id[a1];
        if (pic && cut && line < 0.85 && (other(r, x + cx1, y) || other(r, x - cx1, y) || other(r, x, y + cut) || other(r, x, y - cut))) line = 0.85;
        var lit = tone[k1] * amp + ((X - ax) / cw * tx[k1] + (Y - ay) / ch * ty[k1]) * amp * 0.9;
        var cr, cg, cb, ca;
        if (r < 0) { cr = cg = cb = 0; ca = 0; }
        else if (P) {
          var col = P[Math.floor(pick[k1] * P.length * 0.9999)], f = 1 + lit;
          if (o.shade) f *= o.shade((x + 0.5) / S, (y + 0.5) / S);
          if (o.dim) f *= o.dim;
          var up = Math.max(0, lit) * 60 * (o.dim || 1);
          cr = Math.min(255, col[0] * f + up); cg = Math.min(255, col[1] * f + up); cb = Math.min(255, col[2] * f + up); ca = 1;
        } else { cr = cg = cb = lit > 0 ? 255 : 0; ca = Math.min(0.6, Math.abs(lit) * 1.5); }
        var la = r < 0 ? 0 : line * ga, oa = la + ca * (1 - la);
        if (oa > 0) {
          var gd = o.dim || 1;
          D[at] = (gr[0] * gd * la + cr * ca * (1 - la)) / oa; D[at + 1] = (gr[1] * gd * la + cg * ca * (1 - la)) / oa;
          D[at + 2] = (gr[2] * gd * la + cb * ca * (1 - la)) / oa; D[at + 3] = oa * 255;
        }
      }
    }
    g.putImageData(im, 0, 0);
    ctx.drawImage(c, 0, 0);
  }
  var SEA = ['#0d47a1', '#1560c4', '#1f86dc', '#1aa6c4', '#21c2b4', '#6fdcd2', '#0f3a86'];
  var FIRE = ['#b81e1e', '#d8321c', '#ee5a1c', '#ff8420', '#ffae22', '#ffd23a', '#9a1430'];
  var LEAF = ['#1c7a3c', '#2f9a48', '#58b63c', '#98cc2e', '#d4dc46', '#149084'];
  var CREAM = ['#fbf4e4', '#f6ead2', '#fffaf0', '#eef2ee', '#f8efdc'];
  var GOLD = ['#ffd23a', '#ffbe28', '#ffe46a', '#f8a820'];
  var ORANGE = ['#ff8420', '#f46a1c', '#ffa030', '#e8501a'];
  var COBALT = ['#0d47a1', '#1560c4', '#0f3a86', '#2a78d8'];
  var TURQ = ['#21c2b4', '#18a89c', '#58d8cc', '#12948e'];
  var VIOLET = ['#6a3ab8', '#8a5ad4', '#5a2a9a', '#b48ae8'];
  var PINK = ['#e83a7a', '#f46a9a', '#c8246a', '#ff9abc'];
  var CANDY = FIRE.slice(0, 6).concat(SEA.slice(0, 5), LEAF.slice(1, 4), ['#fbf4e4', '#fbf4e4', '#8a5ad4', '#f46a9a']);
  var polar = function (x, y, cx, cy) { var dx = x - (cx === undefined ? 0.5 : cx), dy = y - (cy === undefined ? 0.5 : cy); return [Math.hypot(dx, dy), Math.atan2(dy, dx)]; };
  // how near (x, y) is to a line of points
  var near = function (x, y, pts) {
    var best = 9;
    for (var i = 1; i < pts.length; i++) {
      var ax = pts[i - 1][0], ay = pts[i - 1][1], bx = pts[i][0] - ax, by = pts[i][1] - ay;
      var k = ((x - ax) * bx + (y - ay) * by) / (bx * bx + by * by || 1);
      k = k < 0 ? 0 : (k > 1 ? 1 : k);
      best = Math.min(best, Math.hypot(ax + bx * k - x, ay + by * k - y));
    }
    return best;
  };

  if (T && T.registerPainter) {
    var mosaic = function (name, o) { T.registerPainter('mosaic_' + name, function (ctx) { shards(ctx, o); }); };
    // plain broken tile in whatever colour the part is, small and large
    mosaic('tile', { n: 8, seed: 3, regions: [null], tone: 0.2 });
    // the mixed fields
    mosaic('sea', { n: 8, seed: 11, regions: [SEA.concat(['#fbf4e4'])] });
    mosaic('fire', { n: 8, seed: 14, regions: [FIRE.concat(['#fbf4e4'])] });
    mosaic('leaf', { n: 8, seed: 17, regions: [LEAF.concat(['#fbf4e4'])] });
    mosaic('candy', { n: 8, seed: 21, regions: [CANDY] });
    mosaic('plate', { n: 8, seed: 23, regions: [CREAM.concat(CREAM, ['#1f86dc', '#ff8420', '#21c2b4'])], grout: '#d8ccb4' });
    // the dragons' hides: overlapping scales, every one of a few pieces, a
    // bright rim along its round edge
    var hide = function (name, seed, body, rim, dim) {
      var R = 4;
      var scale = function (x, y) {
        // which scale, and how far from its root this is
        var ry = y * R, r = Math.floor(ry), fy = ry - r, off = (((r % 2) + 2) % 2) * 0.5;
        var cx = Math.floor(x * R + off), fx = x * R + off - cx - 0.5, d = Math.hypot(fx, fy);
        if (d > 0.6) { r += 1; off = 0.5 - off; cx = Math.floor(x * R + off); d = 0.1; }   // (the root of one in the next row)
        return [((r % R) + R) % R * 5 + (((cx - (off ? 1 : 0)) % R) + R) % R * 3, d];
      };
      mosaic(name, { n: 10, seed: seed, g: 0.05, groutA: 0.8, tone: 0.12, cut: 1, dim: dim,
                     regions: body.map(function (c) { return [c, c, c]; }).concat([rim]),
                     pic: function (x, y) { var s = scale(x, y); return s[1] > 0.47 ? body.length : s[0] % body.length; },
                     shade: function (x, y) { return 0.7 + 0.66 * scale(x, y)[1]; } });
    };
    var EMBERS = ['#f0381e', '#ff6a24', '#e0281e', '#ff8a28', '#f8501c'], SPRAY = ['#1560c4', '#1f86dc', '#0f4aa8', '#1c9ccc', '#1a70d0'];
    hide('scalef', 31, EMBERS, ['#ffd23a', '#ffbe28', '#ffe46a']);
    hide('scales', 37, SPRAY, ['#7fe8dc', '#58d8cc', '#b8f4ec']);
    // ...and the same for the tiles that are lit from inside: the dragons'
    // faces look away from the sun, and must not look asleep
    hide('glowf', 31, EMBERS, ['#ffd23a', '#ffbe28', '#ffe46a'], 0.66);
    hide('glows', 37, SPRAY, ['#7fe8dc', '#58d8cc', '#b8f4ec'], 0.66);
    // the belly's broad plates, pale, one under the other
    var plates = function (name, seed, a, b) {
      mosaic(name, { n: 7, ny: 12, seed: seed, regions: [a, b], tone: 0.1, pic: function (x, y) {
        return ((y * 3 + 0.16 * Math.cos((x - 0.5) * 4)) % 1) < 0.8 ? 0 : 1;
      } });
    };
    plates('bellyf', 109, ['#ffd23a', '#ffbe28', '#ffe07a', '#ffcf50'], ['#ff8420', '#f46a1c']);
    plates('bellys', 113, ['#58d8cc', '#7fe8dc', '#3cc8c0', '#a4f0e8'], ['#1f86dc', '#1560c4']);
    // the irises, and the fans the frills are
    var iris = function (name, seed, a, b) {
      mosaic(name, { n: 12, seed: seed, regions: [a, b, ['#fbf4e4', '#ffe46a']], pic: function (x, y) {
        var p = polar(x, y), r = p[0], w = 0.5 + 0.5 * Math.cos(p[1] * 9);
        return r > 0.44 ? 2 : (r > 0.2 + 0.18 * w ? 0 : 1);
      } });
    };
    iris('irisf', 127, ['#ffd23a', '#ffbe28', '#ffe46a'], ['#ff8420', '#e8501a']);
    iris('iriss', 131, ['#58d8cc', '#3cc8c0', '#8ff0e4'], ['#1560c4', '#128c8c']);
    var fan = function (name, seed, bands, eye) {
      mosaic(name, { n: 14, seed: seed, g: 0.06, regions: bands.concat(eye), pic: function (x, y) {
        // from the root, in the corner at the bottom left
        var dx = x - 0.1, dy = 0.9 - y, r = Math.hypot(dx, dy), a = Math.atan2(dy, dx);
        var u = (a + 0.16) / 1.82 * 7, f = u - Math.floor(u) - 0.5;
        var e = Math.hypot(f * r * 0.29 * 3.2, (r - 0.66) * 3.2);
        if (e < 0.11) return bands.length + 1;
        if (e < 0.24) return bands.length;
        if (Math.abs(f) > 0.44) return 0;
        return r > 0.79 ? 1 : (r > 0.52 ? 2 : (r > 0.3 ? 3 : 1));
      } });
    };
    fan('fanf', 137, [GOLD, ['#d8321c', '#b81e1e'], ORANGE, PINK], [CREAM, TURQ]);
    fan('fans', 139, [CREAM, COBALT, TURQ, ['#1f86dc', '#1aa6c4']], [GOLD, ORANGE]);
    // a long thin run of tile, in whatever colour it is: a riser, a kerb
    mosaic('riser', { n: 15, ny: 2, aspect: 7, seed: 151, regions: [null], tone: 0.2 });
    // the ceiling's suns
    mosaic('sun1', { n: 11, seed: 41, regions: [CREAM, GOLD, ORANGE, COBALT, TURQ], pic: function (x, y) {
      var p = polar(x, y), r = p[0], a = p[1];
      if (r < 0.13) return 1;
      if (r < 0.165) return 2;
      if (r < 0.165 + 0.2 * (0.55 + 0.45 * Math.cos(12 * a))) return (Math.floor((a + Math.PI) / TAU * 12 + 0.5) % 2) ? 1 : 2;
      if (r < 0.40) return 3;
      return r < 0.45 ? 4 : 0;
    } });
    mosaic('sun2', { n: 11, seed: 43, regions: [CREAM, COBALT, TURQ, GOLD, ORANGE], pic: function (x, y) {
      var p = polar(x, y), r = p[0], a = p[1];
      if (r > 0.44) return 0;
      if (r < 0.07) return 4;
      return 1 + ((Math.floor((a / TAU + 1) * 8 + r * 11) % 4) + 4) % 4;
    } });
    mosaic('sun3', { n: 11, seed: 47, regions: [CREAM, LEAF, GOLD, PINK, VIOLET], pic: function (x, y) {
      var p = polar(x, y), r = p[0], a = p[1];
      if (r < 0.1) return 2;
      if (r < 0.1 + 0.2 * Math.abs(Math.cos(4 * a))) return 3;
      if (r < 0.32) return 1;
      return r < 0.44 && Math.cos(16 * a) > 0 ? 4 : 0;
    } });
    mosaic('sun4', { n: 11, seed: 53, regions: [CREAM, COBALT, GOLD, TURQ, ORANGE], pic: function (x, y) {
      // a moon in a ring of little waves
      var p = polar(x, y), r = p[0], a = p[1];
      if (r < 0.24) return polar(x, y, 0.6, 0.44)[0] < 0.19 ? 1 : 2;
      if (r < 0.29) return 1;
      if (r < 0.36 + 0.05 * Math.cos(10 * a)) return 3;
      return r < 0.45 ? 1 : 0;
    } });
    // creatures
    mosaic('fish', { n: 11, seed: 61, regions: [SEA, ORANGE, GOLD, CREAM, ['#1a1a2a']], pic: function (x, y) {
      var bx = (x - 0.45) / 0.3, by = (y - 0.5) / 0.19, e = bx * bx + by * by;
      if (polar(x, y, 0.27, 0.46)[0] < 0.028) return 4;
      if (e < 1) return x < 0.33 ? 2 : (Math.sin(x * 58) > 0.2 ? 2 : 1);
      if (x > 0.68 && x < 0.9 && Math.abs(y - 0.5) < (x - 0.66) * 0.95 && Math.abs(y - 0.5) > (x - 0.8) * 1.3) return 1;
      if (Math.abs(x - 0.47) < 0.1 && y < 0.36 && y > 0.36 - (x - 0.35) * 0.7) return 1;
      return Math.abs(((y * 6 + Math.sin(x * TAU * 2) * 0.22) % 1) - 0.5) < 0.12 ? 3 : 0;
    } });
    mosaic('lizard', { n: 12, seed: 67, regions: [CREAM, LEAF, ORANGE, COBALT, GOLD], pic: function (x, y) {
      var spine = [[0.2, 0.2], [0.3, 0.3], [0.44, 0.36], [0.54, 0.48], [0.56, 0.62], [0.66, 0.74], [0.8, 0.76], [0.88, 0.66], [0.84, 0.56]];
      var d = near(x, y, spine), along = (x + y) / 2;
      var wide = along < 0.27 ? 0.085 : (along < 0.6 ? 0.085 : Math.max(0.02, 0.085 - (along - 0.6) * 0.34));
      if (d < wide) return d < wide * 0.42 ? (Math.sin((x + y) * 34) > 0 ? 4 : 2) : 1;
      var legs = [[[0.34, 0.32], [0.46, 0.18], [0.56, 0.2]], [[0.34, 0.34], [0.22, 0.46], [0.24, 0.56]],
                  [[0.56, 0.56], [0.72, 0.46], [0.76, 0.36]], [[0.56, 0.6], [0.4, 0.7], [0.38, 0.8]]];
      for (var i = 0; i < 4; i++) if (near(x, y, legs[i]) < 0.03) return 1;
      return Math.max(Math.abs(x - 0.5), Math.abs(y - 0.5)) > 0.455 ? 3 : 0;
    } });
    mosaic('wave', { n: 9, seed: 71, regions: [COBALT, TURQ, CREAM, GOLD], pic: function (x, y) {
      var v = y * 3 + 0.32 * Math.sin(x * TAU), f = v - Math.floor(v);
      return f < 0.34 ? 0 : (f < 0.5 ? 2 : (f < 0.84 ? 1 : 3));
    } });
    mosaic('ember', { n: 9, seed: 73, regions: [['#b81e1e', '#d8321c', '#9a1430'], ORANGE, CREAM, GOLD], pic: function (x, y) {
      var v = y * 3 + 0.32 * Math.sin(x * TAU), f = v - Math.floor(v);
      return f < 0.34 ? 0 : (f < 0.5 ? 2 : (f < 0.84 ? 1 : 3));
    } });
    mosaic('flower', { n: 10, seed: 79, regions: [CREAM, PINK, GOLD, LEAF, COBALT], pic: function (x, y) {
      var p = polar(x, y), r = p[0], a = p[1];
      if (r < 0.09) return 2;
      if (r < 0.12 + 0.2 * Math.abs(Math.cos(2.5 * a))) return 1;
      if (r > 0.34 && r < 0.42) return 3;
      return Math.max(Math.abs(x - 0.5), Math.abs(y - 0.5)) > 0.46 ? 4 : 0;
    } });
    // stone: rubble laid dry, the joints dark; the lodges' biscuit walls
    mosaic('stone', { n: 6, seed: 97, regions: [null], tone: 0.24, grout: '#5a3c22', groutA: 0.55, g: 0.07, jitter: 0.95 });
    mosaic('biscuit', { n: 7, seed: 101, regions: [['#d89a54', '#c8863e', '#e2ac68', '#b87634', '#d8a468']], grout: '#f4e2bc', g: 0.087, tone: 0.16, jitter: 0.95 });
    // the tongue, and the roof of the mouth
    mosaic('tongue', { n: 8, seed: 103, regions: [PINK.concat(['#ff7a5a', '#ff9a7a'])] });
    mosaic('gum', { n: 7, ny: 10, seed: 107, regions: [['#c8246a', '#a81a52', '#d83a72'], ['#f46a9a', '#e83a7a']], pic: function (x, y) {
      return ((y * 2) % 1) < 0.7 ? 0 : 1;
    } });
    // gingerbread icing: white, stuck with sweets
    mosaic('icing', { n: 9, seed: 167, regions: [['#ffffff', '#fbf6ee', '#f6f0ea'], ['#e8307a', '#ff8420', '#ffd23a', '#21c2b4', '#7a48c4', '#58b63c']], tone: 0.06,
                      grout: '#e8dcd0', pic: function (x, y) {
      var gx = x * 4, gy = y * 4, i = Math.floor(gx), j = Math.floor(gy);
      var cx = i + 0.3 + rnd(i + j * 7, 11) * 0.4, cy = j + 0.3 + rnd(i * 3 + j, 12) * 0.4;
      return Math.hypot(gx - cx, gy - cy) < 0.2 ? 1 : 0;
    } });
    // the clock on the gate lodge: every hour is there, not every hour in its place
    T.registerPainter('mosaic_clock', function (ctx) {
      shards(ctx, { n: 11, seed: 173, regions: [CREAM, COBALT, GOLD], pic: function (x, y) {
        var r = polar(x, y)[0]; return r > 0.47 ? 1 : (r > 0.41 ? 2 : 0);
      } });
      ctx.fillStyle = '#10204a'; ctx.font = 'bold 17px Verdana, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ['12', '1', '2', '4', '3', '5', '6', '7', '9', '8', '10', '11'].forEach(function (n, k) {
        var a = k / 12 * TAU - Math.PI / 2; ctx.fillText(n, 64 + Math.cos(a) * 41, 65 + Math.sin(a) * 41);
      });
    });

    // ---- plain painting: what is cut in stone, cast in iron or printed
    var paint = function (name, fn) { T.registerPainter('mosaic_' + name, fn); };
    // the park's paving: a flower in every flag, cut into whatever colour it is
    paint('panot', function (c) {
      var N = 6, w = 128 / N;
      for (var j = 0; j < N; j++) for (var i = 0; i < N; i++) {
        var x = i * w, y = j * w, k = rnd(i + j * 7, 21) - 0.5;
        c.fillStyle = k > 0 ? 'rgba(255,255,255,' + k * 0.34 + ')' : 'rgba(120,70,30,' + -k * 0.24 + ')';
        c.fillRect(x, y, w, w);
        c.strokeStyle = 'rgba(110,66,34,0.30)'; c.lineWidth = 1.2; c.strokeRect(x + 0.6, y + 0.6, w - 1.2, w - 1.2);
        c.lineWidth = 1.2; c.strokeStyle = 'rgba(110,66,34,0.26)';
        for (var p = 0; p < 4; p++) {
          var a = p * Math.PI / 2 + Math.PI / 4;
          c.beginPath(); c.ellipse(x + w / 2 + Math.cos(a) * 4, y + w / 2 + Math.sin(a) * 4, 3.7, 2.4, a, 0, TAU); c.stroke();
        }
      }
    });
    // earth raked in long curves round nothing in particular
    paint('raked', function (c) {
      for (var k = -2; k < 18; k++) {
        c.strokeStyle = k % 2 ? 'rgba(120,70,25,0.20)' : 'rgba(255,240,200,0.24)'; c.lineWidth = 2.6;
        c.beginPath();
        for (var x = -4; x <= 132; x += 4) c[x < 0 ? 'moveTo' : 'lineTo'](x, k * 8 + 4 + Math.sin(x / 128 * TAU) * 7);
        c.stroke();
      }
    });
    // glazed wall tiles, each a quarter turn from its neighbour: arcs that never close
    var truchet = function (name, a, b, seed) {
      paint(name, function (c) {
        for (var j = 0; j < 4; j++) for (var i = 0; i < 4; i++) {
          c.save(); c.translate(i * 32 + 16, j * 32 + 16); c.rotate(Math.floor(rnd(seed + i, j) * 4) * Math.PI / 2);
          c.beginPath(); c.rect(-16, -16, 32, 32); c.clip();
          c.fillStyle = a; c.fillRect(-16, -16, 32, 32);
          c.fillStyle = b; c.beginPath(); c.arc(-16, -16, 22, 0, TAU); c.fill(); c.beginPath(); c.arc(16, 16, 22, 0, TAU); c.fill();
          c.fillStyle = a; c.beginPath(); c.arc(-16, -16, 10, 0, TAU); c.fill(); c.beginPath(); c.arc(16, 16, 10, 0, TAU); c.fill();
          c.fillStyle = 'rgba(255,255,255,0.14)'; c.fillRect(-16, -16, 32, 6);
          c.restore();
          c.strokeStyle = 'rgba(40,40,60,0.30)'; c.lineWidth = 1; c.strokeRect(i * 32 + 0.5, j * 32 + 0.5, 31, 31);
        }
      });
    };
    truchet('azul', '#fbf6ea', '#1f6ad0', 3);
    truchet('ocre', '#fff2c8', '#f0a01c', 7);
    truchet('rosa', '#ffeef0', '#e8507a', 13);
    // bricks in whatever colour the wall is
    paint('brick', function (c) {
      for (var j = 0; j < 8; j++) for (var i = -1; i < 4; i++) {
        var x = i * 32 + (j % 2) * 16, k = rnd((i + 4) % 4 + j * 5, 33) - 0.5;
        c.fillStyle = k > 0 ? 'rgba(255,220,180,' + k * 0.4 + ')' : 'rgba(50,10,0,' + -k * 0.42 + ')'; c.fillRect(x + 1, j * 16 + 1, 30, 14);
        c.strokeStyle = 'rgba(255,236,210,0.55)'; c.lineWidth = 2; c.strokeRect(x, j * 16, 32, 16);
      }
    });
    // the bark of a palm, the ribs of a cactus, leaves, blossom
    paint('bark', function (c) {
      c.strokeStyle = 'rgba(60,34,14,0.55)'; c.lineWidth = 3;
      for (var j = 0; j < 14; j++) for (var i = 0; i < 6; i++) {
        var x = i * 21.33 + (j % 2) * 10.6, y = j * 9.15;
        c.beginPath(); c.moveTo(x - 10, y); c.lineTo(x, y + 9); c.lineTo(x + 10, y); c.stroke();
      }
    });
    paint('cactus', function (c) {
      for (var i = 0; i < 8; i++) {
        c.fillStyle = 'rgba(10,50,20,0.34)'; c.fillRect(i * 16, 0, 5, 128);
        c.fillStyle = 'rgba(220,255,180,0.22)'; c.fillRect(i * 16 + 9, 0, 3, 128);
        c.fillStyle = '#fff6d8'; for (var j = 0; j < 8; j++) { c.fillRect(i * 16 + 8, j * 16 + (i % 2) * 8, 4, 2); c.fillRect(i * 16 + 9, j * 16 - 1 + (i % 2) * 8, 2, 4); }
      }
    });
    paint('leafy', function (c) {
      for (var i = 0; i < 230; i++) {
        var x = rnd(i, 1) * 128, y = rnd(i, 2) * 128, a = rnd(i, 3) * TAU, k = rnd(i, 4);
        c.fillStyle = k < 0.5 ? 'rgba(8,50,16,0.30)' : 'rgba(226,255,140,0.26)';
        for (var dx = -128; dx <= 128; dx += 128) { c.beginPath(); c.ellipse(x + dx, y, 7, 3.2, a, 0, TAU); c.fill(); }
      }
    });
    paint('petals', function (c) {
      for (var i = 0; i < 150; i++) {
        var x = rnd(i, 5) * 128, y = rnd(i, 6) * 128, k = rnd(i, 7);
        c.fillStyle = k < 0.4 ? 'rgba(120,0,50,0.20)' : (k < 0.86 ? 'rgba(255,255,255,0.42)' : 'rgba(80,150,50,0.75)');
        for (var dx = -128; dx <= 128; dx += 128) for (var p = 0; p < 4; p++) {
          c.beginPath(); c.arc(x + dx + Math.cos(p * 1.571 + k * 6) * 3, y + Math.sin(p * 1.571 + k * 6) * 3, 2.7, 0, TAU); c.fill();
        }
      }
    });
    // wrought iron: palm leaves in a frame, see-through between (a sticker)
    paint('iron', function (c) {
      c.strokeStyle = '#1c2430'; c.lineCap = 'round';
      c.lineWidth = 7; c.strokeRect(3.5, 3.5, 121, 121);
      for (var q = 0; q < 4; q++) {
        var cx = q % 2 ? 96 : 32, cy = q > 1 ? 104 : 42;
        c.lineWidth = 5; c.beginPath(); c.moveTo(cx, cy + 20); c.lineTo(cx, cy - 8); c.stroke();
        for (var k = -4; k <= 4; k++) {
          var a = -Math.PI / 2 + k * 0.36; c.lineWidth = 3.6;
          c.beginPath(); c.moveTo(cx, cy); c.quadraticCurveTo(cx + Math.cos(a) * 18, cy + Math.sin(a) * 20 - 3, cx + Math.cos(a) * 27, cy + Math.sin(a) * 27 + Math.abs(k) * 2.4); c.stroke();
        }
      }
    });
    // windows: a house's, with its shutters and its pots; a whole wall of the city's
    var windowed = function (name, shutter, lit) {
      paint(name, function (c) {
        c.fillStyle = '#fff6e4'; c.beginPath(); c.moveTo(22, 128); c.lineTo(22, 40); c.quadraticCurveTo(64, -14, 106, 40); c.lineTo(106, 128); c.fill();
        var g = c.createLinearGradient(0, 20, 0, 120); g.addColorStop(0, lit ? '#ffd98a' : '#3a5a86'); g.addColorStop(1, lit ? '#ff9a4a' : '#8ab4d0');
        c.fillStyle = g; c.beginPath(); c.moveTo(32, 112); c.lineTo(32, 46); c.quadraticCurveTo(64, 6, 96, 46); c.lineTo(96, 112); c.fill();
        c.fillStyle = shutter; c.fillRect(8, 44, 22, 68); c.fillRect(98, 44, 22, 68);
        c.fillStyle = 'rgba(0,0,0,0.25)'; for (var y = 48; y < 110; y += 6) { c.fillRect(10, y, 18, 2.4); c.fillRect(100, y, 18, 2.4); }
        c.strokeStyle = '#fff6e4'; c.lineWidth = 4; c.beginPath(); c.moveTo(64, 14); c.lineTo(64, 112); c.moveTo(32, 66); c.lineTo(96, 66); c.stroke();
        c.fillStyle = '#c8643a'; c.fillRect(20, 110, 88, 12);
        for (var i = 0; i < 9; i++) { c.fillStyle = ['#e8307a', '#ff5a3a', '#ffd23a'][i % 3]; c.beginPath(); c.arc(26 + i * 9.6, 106 - (i % 2) * 5, 6, 0, TAU); c.fill(); c.fillStyle = '#3a8f3e'; c.fillRect(24 + i * 9.6, 108, 5, 5); }
      });
    };
    windowed('windowl', '#2a6ab0', true);
    paint('city', function (c) {
      for (var j = 0; j < 6; j++) for (var i = 0; i < 5; i++) {
        var on = rnd(i + j * 7, 51) < 0.3, x = 8 + i * 24, y = 8 + j * 20.5;
        c.fillStyle = on ? '#ffd884' : 'rgba(60,60,110,0.55)'; c.fillRect(x, y, 13, 12);
        c.fillStyle = 'rgba(255,255,255,0.30)'; c.fillRect(x - 1, y + 12, 15, 2);
      }
    });
    // the unfinished tower's drawing: every line of it bends
    paint('plan', function (c) {
      c.fillStyle = '#1f4a8a'; c.fillRect(0, 0, 128, 128); c.strokeStyle = 'rgba(255,255,255,0.18)'; c.lineWidth = 1;
      for (var i = 0; i < 128; i += 12) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i, 128); c.moveTo(0, i); c.lineTo(128, i); c.stroke(); }
      c.strokeStyle = '#eaf4ff'; c.lineWidth = 2;
      for (var k = -3; k <= 3; k++) { c.beginPath(); c.moveTo(64 + k * 13, 116); c.bezierCurveTo(64 + k * 13 + 9, 80, 64 + k * 5 - 9, 50, 64 + k, 12); c.stroke(); }
      for (var y = 30; y < 112; y += 13) { c.beginPath(); c.ellipse(64, y, 5 + (y - 14) * 0.36, 4, 0, 0, TAU); c.stroke(); }
      c.fillStyle = '#ffd23a'; c.font = 'italic bold 11px Georgia, serif'; c.fillText('or taller', 74, 22);
    });
    // one tile for every other field the relay has been run on
    var rel = {
      ironvale: function (c) { c.fillRect(-20, -4, 40, 20); c.fillRect(-26, 6, 10, 14); c.fillRect(16, 6, 10, 14); c.fillRect(-3, -24, 6, 22); },
      substation: function (c) { c.beginPath(); c.moveTo(6, -24); c.lineTo(-14, 4); c.lineTo(0, 4); c.lineTo(-6, 24); c.lineTo(14, -6); c.lineTo(0, -6); c.fill(); },
      thimble: function (c) { c.beginPath(); c.moveTo(-10, -18); c.lineTo(10, -18); c.lineTo(16, 18); c.lineTo(-16, 18); c.fill(); },
      orrery: function (c) { c.beginPath(); c.arc(0, 0, 8, 0, TAU); c.fill(); c.lineWidth = 3; c.beginPath(); c.ellipse(0, 0, 24, 10, -0.4, 0, TAU); c.stroke(); },
      saltglass: function (c) { c.lineWidth = 4; [-14, 0, 14].forEach(function (x) { c.beginPath(); c.moveTo(x, 20); c.lineTo(x + 6, -20); c.stroke(); }); },
      drawdown: function (c) { [16, 6, -4, -14].forEach(function (y, i) { c.fillRect(-22 + i * 5, y, 44 - i * 10, 6); }); },
      lantern: function (c) { c.beginPath(); c.ellipse(0, 2, 14, 17, 0, 0, TAU); c.fill(); c.fillRect(-7, -22, 14, 5); c.fillRect(-7, 20, 14, 4); },
      meteora: function (c) { c.fillRect(-20, 0, 9, 24); c.fillRect(-4, -12, 10, 36); c.fillRect(12, 4, 9, 20); c.fillRect(-7, -20, 16, 8); },
      circuit: function (c) { c.fillRect(-12, -12, 24, 24); for (var i = -1; i < 2; i++) { c.fillRect(-22, i * 8 - 2, 44, 4); c.fillRect(i * 8 - 2, -22, 4, 44); } },
      snowglobe: function (c) { c.beginPath(); c.arc(0, -4, 18, 0, TAU); c.fill(); c.fillRect(-14, 14, 28, 8); },
      bigear: function (c) { c.beginPath(); c.arc(0, -6, 20, 0, Math.PI); c.fill(); c.fillRect(-3, 10, 6, 14); c.fillRect(-1, -22, 3, 20); },
      polder: function (c) { for (var i = 0; i < 4; i++) { c.save(); c.rotate(i * Math.PI / 2 + 0.4); c.fillRect(-3, -24, 7, 22); c.restore(); } },
      leviathan: function (c) { c.beginPath(); c.ellipse(-2, 4, 20, 12, 0, 0, TAU); c.fill(); c.beginPath(); c.moveTo(14, 0); c.lineTo(26, -14); c.lineTo(26, 12); c.fill(); },
      stacks: function (c) { c.fillRect(-20, 10, 40, 8); c.fillRect(-16, 0, 36, 8); c.fillRect(-20, -10, 34, 8); c.fillRect(-12, -20, 30, 8); },
      steamworks: function (c) { for (var i = 0; i < 8; i++) { c.save(); c.rotate(i * Math.PI / 4); c.fillRect(-4, -23, 8, 10); c.restore(); } c.beginPath(); c.arc(0, 0, 15, 0, TAU); c.fill(); },
      saddleback: function (c) { c.beginPath(); c.moveTo(-26, 20); c.lineTo(-8, -18); c.lineTo(2, 2); c.lineTo(10, -8); c.lineTo(26, 20); c.fill(); },
      stepwells: function (c) { c.save(); c.rotate(Math.PI / 4); c.fillRect(-15, -15, 30, 30); c.restore(); c.fillRect(-1, 18, 3, 10); },
      shellback: function (c) { c.beginPath(); c.arc(0, 8, 21, Math.PI, 0); c.fill(); c.fillRect(18, 2, 10, 7); c.fillRect(-16, 8, 8, 8); c.fillRect(8, 8, 8, 8); },
      corniche: function (c) { c.fillRect(-24, 0, 48, 10); c.fillRect(-8, -10, 18, 10); c.beginPath(); c.arc(-14, 12, 8, 0, TAU); c.arc(14, 12, 8, 0, TAU); c.fill(); },
      lavande: function (c) { [-12, 0, 12].forEach(function (x) { c.fillRect(x - 1, 0, 3, 22); for (var i = 0; i < 4; i++) c.fillRect(x - 5, -22 + i * 6, 11, 5); }); },
      claylegion: function (c) { c.fillRect(-9, -24, 18, 16); c.fillRect(-15, -7, 30, 20); c.fillRect(-10, 13, 8, 12); c.fillRect(2, 13, 8, 12); },
      tomorrow: function (c) { c.beginPath(); c.ellipse(0, 0, 25, 8, 0, 0, TAU); c.fill(); c.beginPath(); c.arc(0, -4, 11, Math.PI, 0); c.fill(); c.fillRect(-12, 6, 3, 16); c.fillRect(9, 6, 3, 16); },
      canopy: function (c) { c.fillRect(-4, 0, 8, 24); c.beginPath(); c.arc(-11, -6, 12, 0, TAU); c.arc(11, -6, 12, 0, TAU); c.arc(0, -14, 12, 0, TAU); c.fill(); },
      breakers: function (c) { c.lineWidth = 6; c.beginPath(); c.arc(-4, 6, 16, Math.PI, TAU * 1.05); c.stroke(); c.fillRect(-26, 14, 52, 7); }
    };
    var ids = Object.keys(rel);
    for (var nine = 0; nine * 9 < ids.length; nine++) (function (n, nine) {
      paint('relic' + n, function (c) {
        for (var i = 0; i < 9; i++) {
          var w = 128 / 3, id = nine[i];
          c.save(); c.translate((i % 3) * w, Math.floor(i / 3) * w);
          c.fillStyle = ['#fbf4e4', '#ffe9b0', '#d4f0ea', '#ffe0d0'][(i + n) % 4]; c.fillRect(1, 1, w - 2, w - 2);
          c.strokeStyle = 'rgba(60,40,30,0.35)'; c.lineWidth = 1.4; c.strokeRect(1, 1, w - 2, w - 2);
          c.beginPath(); c.rect(2, 2, w - 4, w - 4); c.clip(); c.translate(w / 2, w / 2); c.scale(0.62, 0.62);
          c.fillStyle = c.strokeStyle = ['#1560c4', '#d8321c', '#128c8c', '#7a48c4', '#e8307a', '#c86a1c'][(i * 5 + n) % 6];
          if (rel[id]) rel[id](c);      // (and the last few plain: there are more fields to come)
          c.restore();
        }
      });
    })(nine, ids.slice(nine * 9, nine * 9 + 9));
    // bills pasted up for the feast day
    var poster = function (name, bg, ink, big, small, draw) {
      paint(name, function (c) {
        c.fillStyle = bg; c.fillRect(0, 0, 128, 128); c.strokeStyle = ink; c.lineWidth = 4; c.strokeRect(5, 5, 118, 118);
        draw(c); c.fillStyle = ink; c.textAlign = 'center'; c.font = 'bold 19px Georgia, serif'; c.fillText(big, 64, 27); c.font = 'bold 9px Georgia, serif'; c.fillText(small, 64, 114);
      });
    };
    poster('billfesta', '#ffe9b0', '#b81e1e', 'FESTA!', 'GIANTS DANCE AT SIX', function (c) {
      [[42, '#1560c4'], [86, '#e8307a']].forEach(function (g) {
        c.fillStyle = g[1]; c.beginPath(); c.moveTo(g[0] - 20, 100); c.lineTo(g[0] - 9, 58); c.lineTo(g[0] + 9, 58); c.lineTo(g[0] + 20, 100); c.fill();
        c.fillStyle = '#e8d9b8'; c.fillRect(g[0] - 8, 40, 16, 18); c.fillStyle = '#ffd23a'; c.fillRect(g[0] - 9, 34, 18, 7);
      });
    });
    poster('billlost', '#fbf4e4', '#3a2a1a', 'LOST', 'ONE STRAIGHT LINE', function (c) {
      c.strokeStyle = '#3a2a1a'; c.lineWidth = 3; c.beginPath(); c.moveTo(22, 70); c.lineTo(106, 70); c.stroke();
      c.font = 'italic 11px Georgia, serif'; c.fillStyle = '#3a2a1a'; c.textAlign = 'center'; c.fillText('sentimental value: none', 64, 92);
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    GA.register('br_mosaic_snort', function (vol) {
      this.noise({ filter: 'bandpass', freq: 420, freqEnd: 1500, dur: 0.5, gain: 0.16 * vol });
      this.tone({ type: 'sawtooth', freq: 74, freqEnd: 48, dur: 0.7, gain: 0.06 * vol });
    });
    GA.register('br_mosaic_roar', function (vol) {
      // a long throat, and all the crockery on it shaking
      this.tone({ type: 'sawtooth', freq: 62, freqEnd: 118, dur: 0.7, gain: 0.10 * vol });
      this.later(520, function () { this.tone({ type: 'sawtooth', freq: 118, freqEnd: 44, dur: 1.5, gain: 0.10 * vol }); });
      this.noise({ filter: 'lowpass', freq: 300, freqEnd: 900, dur: 1.8, gain: 0.12 * vol });
      for (var i = 0; i < 12; i++) {
        this.later(260 + i * 105, function () { this.tone({ type: 'triangle', freq: 1700 + Math.random() * 2400, dur: 0.12, gain: 0.018 * vol }); });
      }
    });
    GA.register('br_mosaic_purr', function (vol) {
      for (var i = 0; i < 10; i++) this.later(i * 90, function () { this.noise({ filter: 'lowpass', freq: 130, freqEnd: 90, dur: 0.1, gain: 0.10 * vol }); });
    });
    GA.register('br_mosaic_heart', function (vol) {
      this.tone({ type: 'sine', freq: 62, freqEnd: 40, dur: 0.18, gain: 0.26 * vol });
      this.later(190, function () { this.tone({ type: 'sine', freq: 52, freqEnd: 34, dur: 0.24, gain: 0.18 * vol }); });
    });
    GA.register('br_mosaic_tiles', function (vol) {
      // a wave of tiles going over, one after the other
      for (var i = 0; i < 9; i++) this.later(i * 46, function () { this.tone({ type: 'triangle', freq: 2300 + i * 90, dur: 0.07, gain: 0.014 * vol }); });
    });
    GA.register('br_mosaic_smash', function (vol) {
      this.noise({ filter: 'highpass', freq: 2400, freqEnd: 5200, dur: 0.22, gain: 0.12 * vol });
      for (var i = 0; i < 6; i++) this.later(20 + i * 34, function () { this.tone({ type: 'triangle', freq: 1500 + Math.random() * 3000, dur: 0.1, gain: 0.03 * vol }); });
    });
    // four bars of a round dance, a reed over a plucked bass
    GA.register('br_mosaic_cobla', function (vol) {
      [523, 659, 587, 659, 784, 659, 587, 523, 494, 587, 523].forEach(function (f, i) {
        this.later(i * 190, function () { this.tone({ type: 'square', freq: f, dur: 0.17, gain: 0.014 * vol }); });
      }, this);
      [131, 196, 131, 196, 147, 196].forEach(function (f, i) {
        this.later(i * 380, function () { this.tone({ type: 'triangle', freq: f, freqEnd: f * 0.98, dur: 0.22, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('br_mosaic_strum', function (vol) {
      [196, 247, 294, 392, 494].forEach(function (f, i) { this.later(i * 26, function () { this.tone({ type: 'triangle', freq: f, dur: 0.7, gain: 0.022 * vol }); }); }, this);
    });
    GA.register('br_mosaic_horn', function (vol) {
      // the reed that tells a human tower it may start
      [440, 440, 587, 554, 440].forEach(function (f, i) { this.later(i * 230, function () { this.tone({ type: 'sawtooth', freq: f, dur: 0.24, gain: 0.03 * vol }); }); }, this);
    });
    GA.register('br_mosaic_squawk', function (vol) {
      this.tone({ type: 'sawtooth', freq: 1900, freqEnd: 2700, dur: 0.09, gain: 0.02 * vol });
      this.later(120, function () { this.tone({ type: 'sawtooth', freq: 2500, freqEnd: 1700, dur: 0.12, gain: 0.02 * vol }); });
    });
    GA.register('br_mosaic_croak', function (vol) {
      for (var i = 0; i < 3; i++) this.later(i * 70, function () { this.tone({ type: 'square', freq: 150 + i * 14, dur: 0.05, gain: 0.03 * vol }); });
    });
    GA.register('br_mosaic_drip', function (vol) {
      this.tone({ type: 'sine', freq: 900, freqEnd: 1700, dur: 0.09, gain: 0.04 * vol });
      this.later(240, function () { this.tone({ type: 'sine', freq: 900, freqEnd: 1650, dur: 0.08, gain: 0.014 * vol }); });
    });
    GA.register('br_mosaic_water', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 900, dur: 2.2, gain: 0.03 * vol });
    });
    GA.register('br_mosaic_geyser', function (vol) {
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 2600, dur: 1.6, gain: 0.16 * vol });
      this.tone({ type: 'sine', freq: 70, freqEnd: 180, dur: 1.0, gain: 0.10 * vol });
    });
    GA.register('br_mosaic_crack', function (vol) {
      [2600, 1900, 3300].forEach(function (f, i) { this.later(i * 90, function () { this.tone({ type: 'triangle', freq: f, dur: 0.05, gain: 0.05 * vol }); }); }, this);
      this.later(500, function () { this.tone({ type: 'sawtooth', freq: 700, freqEnd: 1300, dur: 0.18, gain: 0.03 * vol }); });
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var child = Rigs.child, point = Rigs.point, frame = Rigs.frame, clamp = Rigs.clamp, hash = Rigs.hash;
    var wander = Rigs.wander, approach = Rigs.approach;
    var SKIN = { red: '#e8461e', blue: '#1560c4' }, SKINL = { red: '#ff8420', blue: '#4ab4ec' };
    var BELLY = { red: '#ffd23a', blue: '#21c2b4' }, GLOW = { red: '#ff9a3a', blue: '#5ae0ff' };
    var IRIS = { red: 'mosaic_irisf', blue: 'mosaic_iriss' }, MIXED = { red: 'mosaic_fire', blue: 'mosaic_sea' };
    var TILES = ['#21c2b4', '#1560c4', '#ffd23a', '#ff8420', '#e8307a', '#fbf4e4', '#58b63c', '#7a48c4'];

    var dist = function (a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); };
    var spots = function (ctx) { return ctx.flagSpots ? ctx.flagSpots() : []; };
    /* The flag ``team`` has lost, if it is out of the dragon's mouth. */
    var missing = function (ctx, team) {
      var list = spots(ctx);
      for (var i = 0; i < list.length; i++) if (list[i].team === team && list[i].state !== 'home' && list[i].pos) return list[i];
      return null;
    };
    var carrier = function (ctx, at, range) {
      var best = null, bd = range || 1e9;
      spots(ctx).forEach(function (f) {
        if (f.state !== 'carried' || !f.pos) return;
        var d = dist(f.pos, at);
        if (d < bd) { bd = d; best = f; }
      });
      return best;
    };
    var nearest = function (ctx, at, range) {
      var best = null, bd = range;
      (ctx.players ? ctx.players() : []).forEach(function (p) { var d = dist(p.pos, at); if (d < bd) { bd = d; best = p; } });
      return best;
    };
    var heard = function (ctx, at, range) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return !!v && dist(v.eye, at) < range;
    };
    var say = function (ctx, name, at, vol) { if (ctx.sound) ctx.sound(name, at, vol || 1); };
    var folk = function () { return global.Mannequin && global.RelayFolk ? global.RelayFolk : null; };
    var person = function (pen, f, o, fine) { var F = folk(); return F ? F.person(pen, f, o, fine) : null; };
    var M = function () { return global.Mannequin; };
    var ease = function (k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
    var sag = function (pen, a, b, drop, colour, n, w) {
      var prev = a;
      for (var i = 1; i <= n; i++) {
        var u = i / n, p = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - Math.sin(u * Math.PI) * drop, a[2] + (b[2] - a[2]) * u];
        pen.rod(prev, p, w || 0.09, colour, null, 'box');
        prev = p;
      }
    };
    /* A blob of steam or smoke: rising, swelling, gone. */
    var puff = function (pen, at, k, size, colour, a) {
      pen.part(frame(at, 0, 1), 'sph', [0, 0, 0], [size * (0.4 + k), size * (0.4 + k), size * (0.4 + k)], colour, { a: a * (1 - k) });
    };
    // the country's own cap: red wool, folded forward over a black band
    var barretina = function (pen, f, o) {
      var c = o.hatColour || '#d8221e';
      pen.part(f, 'rbox', [0, -0.12, 0], [1.6, 0.34, 1.54], '#1c1c22');
      pen.part(f, 'rbox', [0, 0.22, -0.05], [1.5, 0.6, 1.44], c);
      pen.part(f, 'rbox', [0, 0.5, 0.42], [1.1, 0.42, 1.2], c, { rx: 0.45 });
      if (pen.near !== false) pen.part(f, 'rbox', [0, 0.26, 1.02], [0.7, 0.36, 0.5], c, { rx: 0.9 });
    };
    var sash = function (c) { return function (pen, B, fr) { pen.part(fr.trunk, 'box', [0, 0.36, 0], [B.torso[1].size[0] + 0.12, 0.56, B.torso[1].size[2] + 0.12], c); }; };

    // ----------------------------------------------------- the dragons
    /* Foc and Mar.  Their eyes go to whoever is carrying a flag -- their own
       before anybody's -- and otherwise to whoever is nearest; when their
       flag is out of their mouth their brows come down, their pupils close
       to a slit and the steam comes fast.  A wave of lifted tiles runs up
       the whole length of them from the tail, slow while all is well. */
    Rigs.register('mosaic_dragon', function (spec, ctx) {
      var team = spec.team, sx = spec.sx, O = spec.o_p, pts = spec.pts || [];
      var X = function (u) { return O[0] + sx * u; }, Z = function (z) { return O[2] + z; };
      var me = { at: spec.p, radius: 160, anger: 0, lid: 0.2, look: [[0, 0], [0, 0]], wide: 0.4, snortAt: -50, rippleAt: -50, phase: 0, purrAt: 0, last: 0, roar: -50 };
      var eyes = [[X(215.6), 50.2, Z(12.1)], [X(215.6), 50.2, Z(-12.1)]];
      me.event = function (kind, msg) {
        if (kind === 'flag_take' && msg && msg.team === team) { me.roar = me.snortAt = Rigs.clock(); say(ctx, 'br_mosaic_roar', spec.p, 2.4); }
        else if ((kind === 'flag_return' || kind === 'flag_capture') && msg && msg.team === team) { me.rippleAt = Rigs.clock(); say(ctx, 'br_mosaic_purr', spec.p, 1.6); }
        else if (kind === 'shot' && msg && msg.from && dist(msg.from, spec.p) < 60) me.blinkAt = Rigs.clock();
      };
      me.update = function (dt, t) {
        var gone = missing(ctx, team), c = gone || carrier(ctx, spec.p, 500), p = c ? c : nearest(ctx, spec.p, 190);
        me.anger = approach(me.anger, gone ? 1 : 0, 2.5, dt);
        me.lid = approach(me.lid, gone ? 0.24 : (c ? 0.03 : (p ? 0.12 : 0.3)), 3, dt);
        me.wide = approach(me.wide, gone ? 0.12 : (c ? 1 : 0.45), 3, dt);
        // the wave: faster and faster while the flag is away
        me.phase += dt * (0.16 + 0.42 * me.anger + (t - me.rippleAt < 6 ? 0.5 : 0));
        for (var i = 0; i < 2; i++) {
          var e = eyes[i], ty, tz;
          if (p) {
            var to = [p.pos[0] - e[0], p.pos[1] + 3 - e[1], p.pos[2] - e[2]], ahead = Math.max(12, -sx * to[0]);
            tz = clamp(to[2] / ahead * 2.6, -1.7, 1.7); ty = clamp(to[1] / ahead * 3.4, -2.0, 1.6);
          } else { tz = Math.sin(t * 0.31 + sx) * 1.5; ty = -0.5 + Math.sin(t * 0.23) * 0.6; }
          me.look[i][0] = approach(me.look[i][0], tz, 5, dt); me.look[i][1] = approach(me.look[i][1], ty, 5, dt);
        }
        if (heard(ctx, spec.p, 90)) {
          if (t - me.purrAt > (me.anger > 0.5 ? 5 : 11)) { me.purrAt = t; say(ctx, me.anger > 0.5 ? 'br_mosaic_snort' : 'br_mosaic_purr', spec.p, 0.8); }
        }
      };
      me.draw = function (pen, t) {
        var i, side, k;
        // ---- the eyes
        var slot = Math.floor(t / 5.3), into = t - slot * 5.3 - hash(slot + sx) * 3.6;
        var shut = into > 0 && into < 0.26 ? Math.sin(into / 0.26 * Math.PI) : 0;
        if (me.blinkAt && t - me.blinkAt < 0.3) shut = 1;
        for (i = 0; i < 2; i++) {
          side = i ? -1 : 1;
          var e = eyes[i], f = frame([e[0], e[1] + me.look[i][1], e[2] + me.look[i][0]], 0, 1), hot = me.anger > 0.4;
          var jig = hot ? Math.sin(t * 31 + i) * 0.05 : 0;
          pen.part(f, 'box', [0, 0, jig], [0.5, 5.8, 5.6], '#ffffff', { dec: IRIS[team], dw: 1, m: hot ? 'neon' : '' });
          pen.part(f, 'box', [-sx * 0.12, 0, jig], [0.5, 4.6, 0.7 + me.wide * 2.7], '#120c18');
          pen.part(f, 'box', [-sx * 0.24, 1.5, 1.3], [0.5, 1.2, 1.2], '#ffffff', { m: 'neon' });
          pen.part(f, 'box', [-sx * 0.24, -1.4, -1.1], [0.5, 0.6, 0.6], '#ffffff', { m: 'neon' });
          var lid = Math.min(1, me.lid + shut * (1 - me.lid)) * 9.6, low = Math.min(9.6 - lid, 0.9 + shut * 1.6);
          var lf = frame([e[0], 0, e[2]], 0, 1);
          if (lid > 0.05) pen.part(lf, 'box', [-sx * 0.2, 55.0 - lid / 2, 0], [1.0, lid, 8.8], SKINL[team], { dec: 'mosaic_tile', dw: 1 });
          if (low > 0.05) pen.part(lf, 'box', [-sx * 0.2, 45.4 + low / 2, 0], [1.0, low, 8.8], SKINL[team], { dec: 'mosaic_tile', dw: 1 });
          // the brow: up while it is only curious, down hard once it is not
          var bf = child(frame([X(215.2), 57.0 - me.anger * 1.3 + (me.wide > 0.8 ? 0.8 : 0), e[2]], 0, 1), [0, 0, 0], side * (0.10 - me.anger * 0.42), 0, 0);
          pen.part(bf, 'box', [0, 0, 0], [3.0, 1.9, 12.6], BELLY[team], { dec: 'mosaic_tile', dw: 1 });
          pen.part(bf, 'box', [0, 1.2, side * 3.4], [2.4, 1.2, 5.6], BELLY[team], { dec: 'mosaic_tile', dw: 1 });
        }
        // ---- the breath: a slow sigh, or a bull's
        var every = me.anger > 0.4 ? 1.7 : 6.4, ph = (t + (sx > 0 ? 2.1 : 0)) % every;
        for (side = -1; side <= 1; side += 2) for (k = 0; k < 7; k++) {
          var age = ph - k * 0.12, life = me.anger > 0.4 ? 1.3 : 2.6;
          if (age < 0 || age > life) continue;
          var q = age / life, go = me.anger > 0.4 ? 20 : 9;
          puff(pen, [X(196 - q * go - k * 0.3), 40 + q * q * 7 - (me.anger > 0.4 ? q * 3 : 0), Z(side * (5.4 + q * 3 + Math.sin(k * 2.4) * q * 1.6))], q, 3.0, '#fff6ec', 0.55);
          if (me.anger > 0.4) {
            var g = frame([X(195 - q * 26 - k), 39 + Math.sin(k * 3.3 + t) * q * 3 - q * 4, Z(side * (5.4 + Math.sin(k * 1.7) * q * 6))], t * 4, 1);
            pen.part(g, 'box', [0, 0, 0], [0.7, 0.7, 0.7], GLOW[team], { m: 'neon', a: 1 - q });
          }
        }
        // whiskers of tile beads, stirring
        for (side = -1; side <= 1; side += 2) {
          var prev = [X(199), 37.6, Z(side * 12.2)];
          for (k = 1; k <= 6; k++) {
            var next = [X(199 - k * 1.7 + Math.sin(t * 1.3 + k * 0.5) * 0.4 * k), 37.6 - k * 0.5 + Math.sin(t * 1.1 + k * 0.7 + side) * 0.3 * k - k * k * 0.12, Z(side * (12.2 + k * 2.1))];
            pen.rod(prev, next, 0.55 - k * 0.05, BELLY[team], null, 'box');
            if (k % 2) pen.part(frame(next, 0.4, 1), 'box', [0, 0, 0], [1.1, 1.1, 1.1], TILES[(k + (side > 0)) % 5]);
            prev = next;
          }
        }
        // ---- the wave of tiles, tail to nose
        var front = (me.phase % 1.5) - 0.25, back = ((me.phase + 0.75) % 1.5) - 0.25;
        for (i = 0; i < pts.length; i++) {
          var s = pts[i], d1 = (s[3] - front) * 13, d2 = (s[3] - back) * 13;
          var w = Math.exp(-d1 * d1) + Math.exp(-d2 * d2);
          if (w < 0.02) { if (pen.eye && pen.away(s) > 220) continue; w = 0; }
          var sf = child(frame([s[0], s[1] + w * 1.5, s[2]], hash(i) * 0.5 - 0.25, 1), [0, 0, 0], -w * 0.9, 0, 0);
          var c = w > 0.45 ? (i % 3 ? '#fff0a8' : GLOW[team]) : [BELLY[team], SKINL[team], '#fff4de', TILES[i % 8]][i % 4];
          pen.part(sf, 'box', [0, 0.09, 0], [1.9 + w * 0.5, 0.18, 1.9 + w * 0.5], c, w > 0.45 ? { m: 'neon' } : null);
        }
      };
      return me;
    });

    // ------------------------------------------------ the dragon's heart
    /* In the belly, on its iron: a heart of blocks that beats -- forty to the
       minute, and like a drum while its flag is out. */
    var HEART = ['0110110', '1111111', '1111111', '0111110', '0011100', '0001000'];
    Rigs.register('mosaic_heart', function (spec, ctx) {
      var team = spec.team, me = { at: spec.p, radius: 30, rate: 0.7, beat: 0, last: 0 };
      var C = team === 'red' ? ['#ff3a2a', '#ff6a24', '#ffb02a', '#e01e3a'] : ['#1a78e8', '#21c2b4', '#5ae0ff', '#1450b8'];
      me.update = function (dt) {
        me.rate = approach(me.rate, missing(ctx, team) ? 2.3 : 0.75, 1.4, dt);
        me.beat += dt * me.rate;
        if (Math.floor(me.beat) !== me.last) { me.last = Math.floor(me.beat); if (heard(ctx, spec.p, 46)) say(ctx, 'br_mosaic_heart', spec.p, me.rate > 1.4 ? 1.4 : 0.8); }
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 260) return;
        var p = me.beat % 1, pump = Math.exp(-p * 9) * 0.16 + (p > 0.22 ? Math.exp(-(p - 0.22) * 9) * 0.11 : 0);
        var f = child(frame(spec.p, spec.yaw + Math.sin(t * 0.4) * 0.25, 1 + pump), [0, 0, 0], 0, 0, Math.sin(t * 0.7) * 0.04);
        for (var j = 0; j < HEART.length; j++) for (var i = 0; i < 7; i++) {
          if (HEART[j].charAt(i) !== '1') continue;
          var deep = 1.6 + 1.5 * (1 - Math.abs(i - 3) / 4) * (j < 4 ? 1 : 0.6);
          var hot = pump > 0.07 && (i + j) % 2;
          pen.part(f, 'box', [(i - 3) * 1.12, (2.5 - j) * 1.12, 0], [1.08, 1.08, deep], C[(i * 3 + j * 5) % 4], hot ? { m: 'neon' } : { dec: 'mosaic_tile', dw: 1 });
        }
        for (var s = -1; s <= 1; s += 2) pen.rod(point(f, [s * 2.2, 3.4, 0]), [spec.p[0], spec.p[1] + 7.2, spec.p[2] + s * 1.5], 0.24, '#2c3038', { m: 'metal' }, 'box');
        pen.part(frame(spec.p, 0, 1), 'sph', [0, 0, 0], [11 + pump * 26, 11 + pump * 26, 11 + pump * 26], GLOW[team], { a: 0.06 + pump * 0.5, m: 'neon' });
      };
      return me;
    });

    // ------------------------------------------- what the dragons swallowed
    Rigs.register('mosaic_swallowed', function (spec, ctx) {
      var me = { at: spec.p, radius: 12 }, what = spec.what;
      var B = function (pen, f, p, s, c, o) { pen.part(f, 'box', p, s, c, o); };
      var THINGS = {
        piano: function (pen, f, t) {
          B(pen, f, [0, 1.5, -0.6], [4.0, 3.0, 1.4], '#1c1a22'); B(pen, f, [0, 1.35, 0.5], [4.0, 0.3, 1.2], '#1c1a22');
          B(pen, f, [0, 1.56, 0.6], [3.7, 0.14, 0.9], '#fffaf0');
          for (var k = 0; k < 9; k++) { var on = Math.sin(t * 7 + k * 2.3) > 0.7; B(pen, f, [-1.64 + k * 0.41, on ? 1.5 : 1.62, 0.74], [0.36, 0.12, 0.6], on ? '#ffd23a' : '#ffffff', on ? { m: 'neon' } : null); }
          for (k = 0; k < 6; k++) B(pen, f, [-1.4 + k * 0.56, 1.7, 0.42], [0.18, 0.16, 0.5], '#16141c');
          for (k = -1; k <= 1; k += 2) B(pen, f, [k * 1.8, 0.6, 0.9], [0.2, 1.2, 0.2], '#1c1a22');
        },
        bicycle: function (pen, f, t) {
          var w = child(f, [0.4, 1.5, 0], t * 1.6, 0, 0);
          pen.part(child(f, [0.4, 1.5, 0], 0, Math.PI / 2, 0), 'torus', [0, 0, 0], [2.8, 0.9, 2.8], '#1e1e24', { rx: Math.PI / 2 });
          B(pen, w, [0, 0, 0], [0.1, 2.6, 0.08], '#c8ccd2'); B(pen, w, [0, 0, 0], [0.1, 0.08, 2.6], '#c8ccd2');
          B(pen, f, [0.4, 2.6, -0.9], [0.2, 0.2, 2.4], '#e8302a', { rx: 0.6 }); B(pen, f, [0.4, 3.4, 0.4], [1.8, 0.18, 0.18], '#c8ccd2', { m: 'metal' });
          B(pen, f, [0.4, 1.3, -1.4], [0.5, 0.5, 0.5], '#8a8f96', { rz: 0.5 });
        },
        hat: function (pen, f, t) {
          var up = 0.9 + Math.sin(t * 1.1) * 0.35, g = child(f, [0, up, 0], 0, t * 0.5, Math.sin(t * 0.8) * 0.1);
          pen.part(g, 'cyl', [0, 0, 0], [3.4, 0.2, 3.4], '#16171b'); pen.part(g, 'cyl', [0, 1.2, 0], [2.0, 2.3, 2.0], '#1e2026'); pen.part(g, 'cyl', [0, 0.35, 0], [2.08, 0.5, 2.08], '#b81e2a');
        },
        canoe: function (pen, f, t) {
          var g = child(f, [0, 1.3 + Math.sin(t * 0.9) * 0.1, 0], 0, 0.4, 0.14 + Math.sin(t * 0.9) * 0.05);
          B(pen, g, [0, -0.5, 0], [5.4, 0.4, 1.3], '#2a8a78'); for (var s = -1; s <= 1; s += 2) { B(pen, g, [0, 0, s * 0.8], [5.4, 0.9, 0.26], '#2fa08a'); B(pen, g, [s * 2.9, 0.1, 0], [0.7, 1.1, 1.1], '#2fa08a', { rz: s * 0.4 }); }
          B(pen, g, [0.4, 0.8, 0.2], [0.2, 0.2, 4.6], '#c89a5a', { ry: 0.7, rx: 0.2 });
        },
        shoe: function (pen, f, t) {
          var tap = Math.max(0, Math.sin(t * 4.2)) * 0.22, g = child(f, [0, 0.1, -1.0], -tap, 0, 0);
          B(pen, g, [0, 0.2, 1.1], [1.5, 0.4, 3.6], '#2a1a12'); B(pen, g, [0, 0.9, 0.3], [1.4, 1.2, 1.9], '#8a4a26'); B(pen, g, [0, 0.7, 2.0], [1.4, 0.8, 1.5], '#9a562e');
          for (var k = 0; k < 3; k++) B(pen, g, [0, 1.2 - k * 0.1, 1.0 + k * 0.42], [1.0, 0.12, 0.16], '#fff4de');
        },
        homework: function (pen, f, t) {
          for (var k = 0; k < 7; k++) B(pen, f, [Math.sin(k * 2.1) * 0.3, 0.12 + k * 0.17, Math.cos(k * 1.7) * 0.2], [2.0, 0.14, 2.7], k % 2 ? '#fffaf0' : '#f4ead2', { ry: Math.sin(k * 3) * 0.3 });
          var fl = child(f, [0.4, 1.4 + Math.abs(Math.sin(t * 0.9)) * 1.6, 0], Math.sin(t * 1.9) * 0.5, t * 0.6, Math.cos(t * 1.4) * 0.4);
          B(pen, fl, [0, 0, 0], [1.9, 0.05, 2.5], '#ffffff'); B(pen, fl, [0.4, 0.05, -0.6], [0.8, 0.04, 0.14], '#d8221e');
        },
        anchor: function (pen, f, t) {
          var g = child(f, [0, 2.4, 0], 0, t * 0.25, 0.12);
          B(pen, g, [0, 0, 0], [0.5, 4.2, 0.5], '#3a4450', { m: 'metal' }); B(pen, g, [0, 1.3, 0], [2.4, 0.4, 0.4], '#3a4450', { m: 'metal' });
          pen.part(g, 'torus', [0, 2.4, 0], [1.2, 0.6, 1.2], '#3a4450', { rx: Math.PI / 2 });
          for (var s = -1; s <= 1; s += 2) { B(pen, g, [s * 0.9, -1.8, 0], [2.0, 0.5, 0.5], '#3a4450', { rz: s * 0.6, m: 'metal' }); B(pen, g, [s * 1.7, -1.0, 0], [0.8, 0.8, 0.5], '#4a5562', { rz: s * 0.4 }); }
        },
        bath: function (pen, f, t) {
          B(pen, f, [0, 0.9, 0], [4.2, 0.4, 2.2], '#fffaf0'); for (var s = -1; s <= 1; s += 2) { B(pen, f, [0, 1.6, s * 1.05], [4.2, 1.6, 0.26], '#ffffff'); B(pen, f, [s * 2.1, 1.7, 0], [0.26, 1.8, 2.2], '#ffffff'); B(pen, f, [s * 1.6, 0.4, 0.8], [0.4, 0.8, 0.4], '#d8b84a', { m: 'metal' }); B(pen, f, [s * 1.6, 0.4, -0.8], [0.4, 0.8, 0.4], '#d8b84a', { m: 'metal' }); }
          B(pen, f, [0, 2.0, 0], [3.9, 0.1, 1.9], '#6fdcf0', { a: 0.8 });
          for (var k = 0; k < 6; k++) { var q = (t * 0.4 + k / 6) % 1; pen.part(f, 'sph', [Math.sin(k * 2.2) * 1.4, 2.1 + q * 2.4, Math.cos(k * 3.1) * 0.6], [0.5 + q * 0.4, 0.5 + q * 0.4, 0.5 + q * 0.4], '#ffffff', { a: 0.5 * (1 - q) }); }
          var d = child(f, [Math.sin(t * 0.5) * 1.1, 2.3 + Math.sin(t * 2) * 0.06, 0], 0, Math.sin(t * 0.5) * 1.2 + 1.5, 0);
          B(pen, d, [0, 0, 0], [0.7, 0.5, 1.0], '#ffd23a'); B(pen, d, [0, 0.45, 0.3], [0.5, 0.5, 0.5], '#ffd23a'); B(pen, d, [0, 0.4, 0.65], [0.3, 0.14, 0.3], '#ff8420');
        },
        umbrella: function (pen, f, t) {
          var o = 0.5 + 0.5 * Math.sin(t * 0.8), g = child(f, [0, 2.6, 0], 0.1, t * 0.3, 0.08);
          B(pen, g, [0, 0, 0], [0.16, 4.4, 0.16], '#5e3c22');
          for (var k = 0; k < 8; k++) { var a = k * Math.PI / 4, r = child(g, [0, 2.2, 0], 0, a, 0); B(pen, child(r, [0, 0, 0], 0.25 + (1 - o) * 1.05, 0, 0), [0, 0, 1.15], [1.0, 0.12, 2.3], k % 2 ? '#ff8420' : '#fff4de'); }
        },
        tuba: function (pen, f, t) {
          var h = (t % 3.4) < 0.3 ? 0.35 : 0, g = child(f, [0, 0.2 + h, 0], 0, 0.5, 0.1);
          pen.part(g, 'cyl', [0, 1.2, 0], [1.5, 2.2, 1.5], '#ffc83a', { m: 'metal' }); pen.part(g, 'cone', [0.3, 3.0, 0], [2.9, 2.2, 2.9], '#ffd65a', { rx: Math.PI, m: 'metal' });
          pen.part(g, 'torus', [-0.5, 1.4, 0.7], [1.9, 1.1, 1.9], '#e8a820', { rx: Math.PI / 2, m: 'metal' });
          if (h) pen.part(g, 'torus', [0.3, 4.4 + ((t % 3.4) * 5), 0], [2.2, 0.4, 2.2], '#ffffff', { a: 0.7 });
        },
        clock: function (pen, f, t) {
          var r = (t % 9) < 1.6, g = child(f, [r ? Math.sin(t * 60) * 0.12 : 0, 1.8, 0], 0, 0, r ? Math.sin(t * 70) * 0.08 : 0);
          pen.part(g, 'cyl', [0, 0, 0], [2.8, 1.0, 2.8], '#e8302a', { rx: Math.PI / 2 }); pen.part(g, 'cyl', [0, 0, 0.52], [2.4, 0.06, 2.4], '#fffaf0', { rx: Math.PI / 2 });
          B(pen, child(g, [0, 0, 0.62], 0, 0, -t * 0.9), [0, 0.45, 0], [0.12, 0.9, 0.06], '#1b1b28'); B(pen, child(g, [0, 0, 0.62], 0, 0, -t * 0.08), [0, 0.3, 0], [0.18, 0.6, 0.06], '#1b1b28');
          for (var s = -1; s <= 1; s += 2) { pen.part(g, 'hemi', [s * 0.9, 1.6, 0], [1.0, 0.6, 1.0], '#ffc83a', { m: 'metal' }); B(pen, g, [s * 0.9, -1.5, 0], [0.3, 0.7, 0.3], '#2c3038', { rz: s * 0.4 }); }
        },
        message: function (pen, f, t) {
          var g = child(f, [0, 0.9 + Math.sin(t) * 0.2, 0], 0.3, Math.sin(t * 0.4) * 0.6, 0);
          B(pen, g, [0, 0, 0], [2.4, 0.06, 1.7], '#f4e6c0'); pen.part(g, 'cyl', [-1.2, 0.12, 0], [0.4, 1.7, 0.4], '#e8d4a0', { rx: Math.PI / 2 }); pen.part(g, 'cyl', [1.2, 0.12, 0], [0.4, 1.7, 0.4], '#e8d4a0', { rx: Math.PI / 2 });
          for (var k = 0; k < 4; k++) B(pen, g, [0, 0.06, -0.5 + k * 0.32], [1.6 - (k % 2) * 0.5, 0.03, 0.08], '#5a3a22');
        }
      };
      me.draw = function (pen, t) { if (pen.away(spec.p) < 130 && THINGS[what]) THINGS[what](pen, frame(spec.p, spec.yaw || 0, 1), t); };
      return me;
    });

    // --------------------------------------------- the ring of dancers
    /* A sardana: twelve of them hand in hand, two short steps left, two
       right, then the long ones with the hands up and a spring in it; the
       coats and bags in a heap in the middle, as is right. */
    Rigs.register('mosaic_sardana', function (spec, ctx) {
      var n = spec.n || 12, R = spec.r || 8.6, me = { at: spec.p, radius: 24, cheerAt: -50, playAt: 0 };
      var hats = [], i;
      for (i = 0; i < n; i++) hats.push(i % 3 === 0 ? { hat: barretina } : (i % 3 === 1 ? { hat: 'headband', hatColour: ['#e8307a', '#21c2b4', '#ffd23a'][i % 9 / 3 | 0] } : { hat: null }));
      me.event = function (kind) { if (kind === 'flag_capture') me.cheerAt = Rigs.clock(); };
      me.update = function (dt, t) { if (t - me.playAt > 7.5 && heard(ctx, spec.p, 48)) { me.playAt = t; say(ctx, 'br_mosaic_cobla', spec.p, 0.8); } };
      me.draw = function (pen, t) {
        var F = folk(), far = pen.away(spec.p);
        if (!F || far > 330) return;
        var bar = t * 0.88, cyc = Math.floor(bar / 8) % 2, b = bar % 8, long = cyc === 1;
        // two bars of steps one way, two back: the ring goes round and comes back
        var tri = b < 4 ? b / 4 : 2 - b / 4, turn = (tri - 0.5) * (long ? 0.9 : 0.42);
        var beat = (t * 1.76) % 1, hop = Math.abs(Math.sin(beat * Math.PI)) * (long ? 0.5 : 0.18), up = long ? 5.5 : 4.0;
        for (var i = 0; i < n; i++) {
          var a = i / n * TAU + turn, at = [spec.p[0] + Math.sin(a) * R, spec.p[1] + hop, spec.p[2] + Math.cos(a) * R];
          var f = frame(at, a + Math.PI, 0.97), s = Math.sin(t * 5.53);
          var o = { t: t, ll: s * 0.34, rl: -s * 0.34, lk: Math.max(0, -s) * 0.7, rk: Math.max(0, s) * 0.7, nod: -0.04, kit: [sash(i % 2 ? '#1c1c22' : '#d8221e')] };
          if (hats[i].hat) { o.hat = hats[i].hat; o.hatColour = hats[i].hatColour; }
          // the hand each holds is half way to the next one round
          var mid = R * Math.cos(Math.PI / n), aL = a - Math.PI / n, aR = a + Math.PI / n;
          o.aimL = F.trunk(F.inFrame(f, [spec.p[0] + Math.sin(aR) * mid, at[1] + up, spec.p[2] + Math.cos(aR) * mid]), o);
          o.aimR = F.trunk(F.inFrame(f, [spec.p[0] + Math.sin(aL) * mid, at[1] + up, spec.p[2] + Math.cos(aL) * mid]), o);
          person(pen, f, o, far < 90);
        }
        var heap = frame(spec.p, 0.3, 1);
        [['#1560c4', 1.6, 0.5, 0.2, 0], ['#8a5a32', 1.3, 1.1, -0.3, 0.6], ['#e8307a', 1.5, 0.4, 0.8, -0.7], ['#ffd23a', 1.0, 1.0, 0.7, 0.8], ['#2f7a48', 1.4, 0.6, -1.0, -0.6]].forEach(function (c, k) {
          pen.part(heap, 'rbox', [c[3], c[2] / 2 + (k === 1 ? 0.4 : 0), c[4]], [c[1], c[2], 1.2], c[0], { ry: k * 1.1 });
        });
      };
      return me;
    });

    // ------------------------------------------------------- the band
    Rigs.register('mosaic_cobla', function (spec, ctx) {
      var me = { at: spec.p, radius: 16, playAt: 0 };
      var pipe = function (len, c, tip) { return function (pen, h) { pen.part(h, 'cyl', [0, 0.1, 0.4], [0.26, len, 0.26], c, { rx: 1.0 }); pen.part(h, 'cone', [0, -len * 0.26, len * 0.42 + 0.5], [0.8, 0.8, 0.8], tip, { rx: 1.0 + Math.PI, m: 'metal' }); }; };
      me.update = function (dt, t) { if (t - me.playAt > 6.5 && heard(ctx, spec.p, 42)) { me.playAt = t; say(ctx, 'br_mosaic_strum', spec.p, 1.2); } };
      me.draw = function (pen, t) {
        var far = pen.away(spec.p), m = M();
        if (!m || far > 300) return;
        var seats = [[-4.6, -1.6], [-2.4, 1.4], [0, 2.2], [2.4, 1.4], [4.6, -1.6]];
        for (var i = 0; i < 5; i++) {
          var at = [spec.p[0] + seats[i][0], spec.p[1], spec.p[2] + seats[i][1]], f = frame(at, Math.atan2(-seats[i][0] * 0.4, -10) , 0.97);
          var o = m.merge(m.idle(t, i), { t: t, seed: i, sway: Math.sin(t * 2.8 + i) * 0.05, nod: Math.sin(t * 5.6) * 0.06, hat: i % 2 ? 'boater' : barretina });
          if (i === 0) { o.play = 'guitar'; o.sit = 'chair'; o.seat = 1.5; }
          else if (i === 4) {
            // the bass, as tall as its player
            o.aimL = [0.9, 2.2, 1.1]; o.aimR = [-0.3 + Math.sin(t * 5.6) * 0.3, 0.5, 1.4];
            var g = child(f, [0.35, 0, 1.7], -0.08, 0, 0);
            pen.part(g, 'rbox', [0, 1.6, 0], [2.4, 2.0, 0.8], '#9a4a1e'); pen.part(g, 'rbox', [0, 3.0, 0], [1.8, 1.4, 0.76], '#a8541f'); pen.part(g, 'box', [0, 5.0, 0.1], [0.3, 3.4, 0.3], '#2a1a12'); pen.part(g, 'box', [0, 3.2, 0.44], [0.24, 4.4, 0.06], '#1b1b22');
          } else { o.aimL = [0.35, 1.7, 1.4]; o.aimR = [-0.35, 1.3, 1.5]; o.hold = pipe(i === 2 ? 1.9 : 2.7, i === 2 ? '#1c1c22' : '#8a4a22', '#ffc83a'); }
          person(pen, f, o, far < 80);
          if (i === 0) pen.part(f, 'box', [0, 0.72, -0.1], [1.5, 1.44, 1.5], '#1560c4', { dec: 'mosaic_plate', dw: 1 });
        }
      };
      return me;
    });

    // --------------------------------------------------- the human tower
    /* Castellers: a crowd packed round the foot, then three on each other's
       shoulders, and three on theirs.  They practise low all day; a capture
       sends them right up, two, one, and the smallest of all at the top with
       a hand in the air -- and it wobbles the whole way. */
    Rigs.register('mosaic_castell', function (spec, ctx) {
      var me = { at: [spec.p[0], spec.p[1] + 10, spec.p[2]], radius: 40, tall: 0, goAt: -100, shirt: '#d8321c', top: 0 };
      var PLAN = [3, 3, 3, 3, 2, 1, 1];
      me.event = function (kind, msg) {
        if (kind === 'flag_capture') { me.goAt = Rigs.clock(); me.shirt = msg && msg.team === 'blue' ? '#1560c4' : '#d8321c'; say(ctx, 'br_mosaic_horn', spec.p, 2.2); }
      };
      me.draw = function (pen, t) {
        var far = pen.away(me.at), m = M(), F = folk();
        if (!m || !F || far > 420) return;
        // how many storeys are up: practising (two or three), or all seven
        var k = t - me.goAt, cyc = t % 46, want = cyc < 6 ? 0 : (cyc < 16 ? (cyc - 6) / 10 * 3 : (cyc < 30 ? 3 : Math.max(0, 3 - (cyc - 30) / 9 * 3)));
        if (k >= 0 && k < 34) want = k < 12 ? 0.8 + k / 12 * 6.2 : (k < 24 ? 7 : Math.max(0, 7 - (k - 24) / 10 * 7));
        var full = Math.floor(want), part = want - full, amp = 0.012 + (want > 5.5 ? 0.02 : 0);
        var lean = function (y) { return [Math.sin(t * 1.9) * amp * y * (0.4 + y * 0.03), Math.cos(t * 1.47) * amp * y * 0.6]; };
        // the foot of it: everybody leaning in with their arms up
        var n = far < 200 ? 11 : 7;
        for (var i = 0; i < n; i++) {
          var a = i / n * TAU + 0.2, r = 3.7 + (i % 2) * 0.5, f = frame([spec.p[0] + Math.sin(a) * r, spec.p[1], spec.p[2] + Math.cos(a) * r], a + Math.PI, 0.96);
          person(pen, f, { t: t, lean: 0.24 + Math.sin(t * 2 + i) * 0.02, la: -2.5, ra: -2.5, lx: -0.1, rx: -0.1, ll: -0.22, rl: 0.3, kit: [sash('#1c1c22')], hat: i % 4 === 0 ? 'headband' : null, hatColour: me.shirt }, far < 80);
        }
        for (var lv = 0; lv < Math.min(7, full + 1); lv++) {
          var going = lv === full ? part : 1;
          if (going < 0.08) continue;
          var y = spec.p[1] + lv * 3.95 - (1 - ease(going)) * 3.2, c = PLAN[lv], off = lean(lv * 3.95), small = lv > 5 ? 0.62 : (lv > 4 ? 0.74 : (lv > 3 ? 0.9 : 0.96));
          for (var q = 0; q < c; q++) {
            var b = q / c * TAU + 0.5, rr = c > 1 ? 1.25 : 0;
            var pf = frame([spec.p[0] + off[0] + Math.sin(b) * rr, y, spec.p[2] + off[1] + Math.cos(b) * rr], c > 1 ? b + Math.PI : 0.3, small);
            var last = lv === 6 || (lv === full && lv > 2 && going < 1);
            var o = { t: t, kit: [sash('#1c1c22')], hat: 'headband', hatColour: me.shirt, lean: 0.06, bob: 0 };
            if (lv === 6) { o.ra = -2.9; o.rx = 0.12 + Math.sin(t * 9) * 0.12; o.la = 0.1; o.hat = 'helmet' in F.HATS ? F.HATS.helmet : null; o.hatColour = '#ffd23a'; o.sit = null; }
            else { o.la = -1.5; o.ra = -1.5; o.lx = 0.55; o.rx = 0.55; }
            if (last && lv < 6) { o.la = -2.4; o.ra = -2.2; }
            person(pen, pf, o, far < 80);
          }
        }
      };
      return me;
    });

    // -------------------------------------------------------- the giants
    /* Two festival giants, a king and a queen as tall as a house, waltzing
       in the gate court with somebody underneath each doing the work. */
    Rigs.register('mosaic_giants', function (spec, ctx) {
      var me = { at: spec.p, radius: 40 }, G = [
        { robe: ['#1560c4', '#1a70d0', '#2a88e4'], dec: 'mosaic_sea', sash: '#ffd23a', crown: '#ffc83a', phase: 0, hair: '#5a3a22' },
        { robe: ['#e8307a', '#f0508e', '#f878a8'], dec: 'mosaic_candy', sash: '#21c2b4', crown: '#ffe46a', phase: Math.PI, hair: '#2a1a14' }];
      me.draw = function (pen, t) {
        var far = pen.away(spec.p);
        if (far > 520) return;
        var wild = 0;
        for (var i = 0; i < 2; i++) {
          var g = G[i], a = t * 0.34 + g.phase, R = 9.5 + Math.sin(t * 0.21) * 2.4, spin = -t * (0.95 + wild);
          var at = [spec.p[0] + Math.sin(a) * R, spec.p[1], spec.p[2] + Math.cos(a) * R];
          var sway = Math.sin(t * 2.1 + i * 1.6) * 0.07, bob = Math.abs(Math.sin(t * 2.1 + i)) * 0.35;
          // the bearer: two shins and a pair of shoes under the hem
          var foot = frame(at, spin, 1), st = Math.sin(t * 6.4 + i);
          for (var s = -1; s <= 1; s += 2) { pen.part(foot, 'box', [s * 0.6, 0.9 + Math.max(0, st * s) * 0.4, st * s * 0.5], [0.9, 1.8, 0.9], '#3a3d42'); pen.part(foot, 'box', [s * 0.6, 0.18 + Math.max(0, st * s) * 0.4, st * s * 0.5 + 0.2], [1.0, 0.36, 1.4], '#3a3d42'); }
          var f = child(frame([at[0], at[1] + 1.5 + bob, at[2]], spin, 1), [0, 0, 0], sway, 0, Math.cos(t * 2.1 + i) * 0.05);
          [[7.4, 0, 1.7], [6.6, 1.7, 1.9], [5.7, 3.6, 2.0], [4.7, 5.6, 2.0]].forEach(function (b, k) {
            pen.part(f, 'box', [0, b[1] + b[2] / 2, 0], [b[0], b[2], b[0] * 0.86], '#ffffff', { dec: k % 2 ? g.dec : 'mosaic_plate', dw: 1 });
          });
          pen.part(f, 'box', [0, 7.9, 0], [4.9, 0.7, 4.2], g.sash);
          pen.part(f, 'box', [0, 10.0, 0], [4.6, 3.6, 3.0], g.robe[0], { dec: 'mosaic_tile', dw: 1 });
          pen.part(f, 'box', [0, 11.9, 0], [5.8, 0.9, 3.5], '#fff4de');
          for (s = -1; s <= 1; s += 2) {
            // long loose arms: they swing out as it turns
            var arm = child(f, [s * 2.9, 11.4, 0], Math.sin(t * 2.1 + i) * 0.2, 0, s * (0.42 + Math.abs(sway) * 2));
            pen.part(arm, 'box', [0, -2.2, 0], [1.4, 4.6, 1.5], g.robe[1], { dec: 'mosaic_tile', dw: 1 });
            pen.part(arm, 'box', [0, -5.0, 0], [1.2, 1.2, 1.2], '#e8d9b8');
          }
          // a head like a mannequin's, a crown a size too large
          var hd = child(f, [0, 12.4, 0], Math.sin(t * 1.3 + i) * 0.06, Math.sin(t * 0.7 + i) * 0.3, 0);
          pen.part(hd, 'cyl', [0, 0.4, 0], [1.4, 1.0, 1.4], '#e8d9b8');
          pen.part(hd, 'box', [0, 2.2, -0.2], [3.4, 3.3, 3.2], g.hair);
          pen.part(hd, 'rhead', [0, 2.1, 0.25], [3.2, 3.0, 3.1], '#e8d9b8');
          if (i) pen.part(hd, 'box', [0, 0.6, -1.7], [2.8, 3.8, 0.9], g.hair);
          pen.part(hd, 'box', [0, 3.9, 0], [3.7, 0.8, 3.5], g.crown, { m: 'metal' });
          for (var c = 0; c < 6; c++) { var ca = c * TAU / 6; pen.part(hd, 'box', [Math.sin(ca) * 1.55, 4.7, Math.cos(ca) * 1.5], [0.7, 1.3, 0.7], g.crown, { ry: ca, m: 'metal' }); pen.part(hd, 'box', [Math.sin(ca) * 1.55, 5.5, Math.cos(ca) * 1.5], [0.5, 0.5, 0.5], TILES[c % 5], { ry: ca + 0.7 }); }
        }
        // a piper and a drummer going round in front of them
        var m = M();
        if (m && far < 260) for (var p = 0; p < 2; p++) {
          var pa = t * 0.34 + 1.35 + p * 0.24, pr = 14.5, pf = frame([spec.p[0] + Math.sin(pa) * pr, spec.p[1], spec.p[2] + Math.cos(pa) * pr], pa + Math.PI / 2, 0.97);
          var po = m.merge(m.walk(t * 4.6 + p, 0.5), { t: t, hat: barretina, kit: [sash('#1c1c22')] });
          if (p) { po.aimL = [0.6, 0.5, 1.2 + Math.max(0, Math.sin(t * 9)) * 0.3]; po.aimR = [-0.6, 0.5, 1.2 + Math.max(0, -Math.sin(t * 9)) * 0.3]; pen.part(pf, 'cyl', [0, 2.3, 1.2], [1.8, 1.2, 1.8], '#ffd23a', { dec: 'mosaic_fire', dw: 1 }); }
          else { po.aimL = [0.3, 1.7, 1.3]; po.aimR = [-0.3, 1.4, 1.4]; po.hold = function (pn, h) { pn.part(h, 'cyl', [0.2, 0.1, 0.4], [0.24, 1.8, 0.24], '#8a4a22', { rx: 1.0 }); }; }
          person(pen, pf, po, far < 80);
        }
      };
      return me;
    });

    // ------------------------------------------------ the water stair
    /* The cascade down the middle of the double stair, a curtain in front of
       each grotto, rings on the basin, spray. */
    Rigs.register('mosaic_cascade', function (spec, ctx) {
      var P = spec.p, me = { at: [P[0], P[1] + 6, P[2] + 12], radius: 34, soundAt: 0 };
      var FALLS = [[12.0, 9.75, 0, 1.6], [9.75, 6.75, 6.2, 6.0], [6.75, 3.75, 12.2, 6.0], [3.75, 1.35, 18.2, 2.2]];
      me.update = function (dt, t) { if (t - me.soundAt > 2.1 && heard(ctx, me.at, 40)) { me.soundAt = t; say(ctx, 'br_mosaic_water', me.at, 0.9); } };
      me.draw = function (pen, t) {
        if (pen.away(me.at) > 420) return;
        FALLS.forEach(function (f, k) {
          var hgt = f[0] - f[1], z = P[2] + f[2];
          pen.part(frame([P[0], P[1] + (f[0] + f[1]) / 2, z + 0.12], 0, 1), 'box', [0, 0, 0], [11.6, hgt, 0.3], '#58d4ec', { a: 0.55, m: 'glass' });
          // white threads running down it, and the flat run out to the next lip
          for (var i = 0; i < 9; i++) {
            var q = (t * 1.5 + hash(i + k * 11)) % 1, x = P[0] - 5.2 + i * 1.3;
            pen.part(frame([x, P[1] + f[0] - q * hgt, z + 0.32], 0, 1), 'box', [0, 0, 0], [0.5, 0.9 + hgt * 0.16, 0.12], '#ffffff', { a: 0.75 });
          }
          if (k < 3) pen.part(frame([P[0], P[1] + f[1] + 0.12, z + f[3] / 2 + 0.2], 0, 1), 'box', [0, 0, 0], [11.4, 0.16, f[3]], '#6fe0f0', { a: 0.6, m: 'glass' });
          for (i = 0; i < 6; i++) {
            var e = (t * 1.3 + hash(i * 3 + k)) % 1;
            puff(pen, [P[0] - 4.6 + i * 1.85, P[1] + f[1] + 0.3 + e * 1.1, z + 0.7 + e * 1.2], e, 1.6, '#ffffff', 0.5);
          }
        });
        for (var r = 0; r < 4; r++) {
          var u = (t * 0.45 + r / 4) % 1;
          pen.part(frame([P[0] - 3 + (r % 3) * 3, P[1] + 1.36, P[2] + 23 + (r % 2) * 4], 0, 1), 'torus', [0, 0, 0], [1 + u * 6, 0.1, 1 + u * 6], '#eafcff', { a: 0.6 * (1 - u) });
        }
        // the curtains
        for (var s = -1; s <= 1; s += 2) for (var i = 0; i < 8; i++) {
          var x0 = P[0] + s * (8.0 + i), w = 0.92, wob = Math.sin(t * 3 + i * 1.7) * 0.06;
          pen.part(frame([x0, P[1] + 5.0, P[2] + 0.5 + wob], 0, 1), 'box', [0, 0, 0], [w, 10.0, 0.16], i % 2 ? '#7fe4f4' : '#a8eefa', { a: 0.34, m: 'glass' });
          var q2 = (t * 1.2 + hash(i * 5 + s)) % 1;
          pen.part(frame([x0, P[1] + 10 - q2 * 9.4, P[2] + 0.66], 0, 1), 'box', [0, 0, 0], [0.3, 1.5, 0.1], '#ffffff', { a: 0.7 });
          if (i % 2) puff(pen, [x0, P[1] + 0.3 + q2 * 0.8, P[2] + 1.0 + q2], q2, 1.4, '#ffffff', 0.5);
        }
      };
      return me;
    });

    /* A small lizard of blocks and tile.  ``o``: walk (the legs' swing), look
       (its head's turn), s, c. */
    var lizard = function (pen, f, t, o) {
      var c = o.c || '#21c2b4', d = o.d || 'mosaic_candy', w = o.walk || 0, step = Math.sin(t * 16) * w;
      pen.part(f, 'box', [0, 0.55, 0], [1.1, 0.6, 1.9], '#ffffff', { dec: d, dw: 1 });
      pen.part(f, 'box', [0, 0.95, 0], [0.3, 0.24, 1.7], c);
      var h = child(f, [0, 0.62, 1.0], o.nod || 0, (o.look || 0) - step * 0.12, 0);
      pen.part(h, 'box', [0, 0.05, 0.5], [0.95, 0.52, 1.1], '#ffffff', { dec: d, dw: 1 });
      pen.part(h, 'box', [0, -0.16, 0.6], [0.8, 0.14, 1.0], '#ffd23a');
      for (var s = -1; s <= 1; s += 2) {
        pen.part(h, 'box', [s * 0.42, 0.36, 0.42], [0.26, 0.26, 0.3], '#ffd23a'); pen.part(h, 'box', [s * 0.53, 0.38, 0.46], [0.1, 0.16, 0.16], '#16121c');
        for (var e = -1; e <= 1; e += 2) {
          var leg = child(f, [s * 0.5, 0.5, e * 0.65], 0, s * e * step * 0.8, 0);
          pen.part(leg, 'box', [s * 0.42, -0.1, 0], [0.8, 0.24, 0.3], c); pen.part(leg, 'box', [s * 0.8, -0.34, 0.1], [0.4, 0.2, 0.55], c);
        }
      }
      var g = child(f, [0, 0.5, -0.9], 0, step * 0.3 + Math.sin(t * 1.3 + (o.seed || 0)) * 0.25, 0);
      for (var k = 0; k < 4; k++) {
        pen.part(g, 'box', [0, -0.04 * k, -0.4], [0.72 - k * 0.16, 0.5 - k * 0.1, 0.9], k % 2 ? c : '#ffffff', k % 2 ? null : { dec: d, dw: 1 });
        g = child(g, [0, 0, -0.78], 0, -step * 0.35 + Math.sin(t * 1.3 + k + (o.seed || 0)) * 0.3, 0);
      }
      return h;
    };

    // ------------------------------------------------ the lizard fountain
    Rigs.register('mosaic_fount', function (spec, ctx) {
      var P = spec.p, me = { at: P, radius: 16, heads: [0, 0, 0, 0] }, C = spec.team === 'red' ? ['#ff8420', 'mosaic_fire'] : ['#1f86dc', 'mosaic_sea'];
      me.draw = function (pen, t) {
        var far = pen.away(P);
        if (far > 260) return;
        var who = nearest(ctx, P, 60);
        for (var i = 0; i < 4; i++) {
          // one sits on each quarter of the bowl's rim, and spits
          var a = i * Math.PI / 2 + Math.PI / 4, base = frame([P[0] + Math.sin(a) * 2.9, P[1] + 6.62, P[2] + Math.cos(a) * 2.9], a, 1);
          var want = 0;
          if (who) { var l = Rigs.local(base, [who.pos[0] - base.p[0], 0, who.pos[2] - base.p[2]]); want = clamp(Math.atan2(l[0], l[2]), -0.8, 0.8); }
          me.heads[i] += (want - me.heads[i]) * 0.08;
          var h = lizard(pen, child(base, [0, 0, 0], 0.16, 0, 0, 1.15), t + i, { c: C[0], d: C[1], nod: -0.3, look: me.heads[i], seed: i });
          var m = point(h, [0, 0.05, 1.1]), yaw = a + me.heads[i], R = 3.0 + Math.sin(t * 1.7 + i) * 0.3;
          if (far < 130) for (var k = 0; k < 12; k++) {
            var u = ((t * 1.1 + k / 12) % 1), x = m[0] + Math.sin(yaw) * R * u, z = m[2] + Math.cos(yaw) * R * u, y = m[1] + 1.6 * u - (m[1] - P[1] - 1.5 + 1.6) * u * u;
            pen.part(frame([x, y, z], yaw, 1), 'box', [0, 0, 0], [0.2, 0.2, 0.62], '#e8fdff', { a: 0.9 });
          }
          var rq = (t * 0.7 + i / 4) % 1;
          pen.part(frame([m[0] + Math.sin(yaw) * R, P[1] + 1.55, m[2] + Math.cos(yaw) * R], 0, 1), 'torus', [0, 0, 0], [0.6 + rq * 2.0, 0.1, 0.6 + rq * 2.0], '#ffffff', { a: 0.6 * (1 - rq) });
        }
        // the jet in the middle
        for (k = 0; k < 9; k++) { u = (t * 1.3 + k / 9) % 1; pen.part(frame([P[0] + Math.sin(k * 2.4) * u * 0.5, P[1] + 6.7 + Math.sin(u * Math.PI) * 4.6, P[2] + Math.cos(k * 2.4) * u * 0.5], k, 1), 'box', [0, 0, 0], [0.3 + u * 0.3, 0.9, 0.3 + u * 0.3], '#d8f8ff', { a: 0.8 }); }
      };
      return me;
    });

    // ------------------------------------------ the salamander of the park
    /* Runs between its favourite places in short dashes, stops dead, looks,
       and takes the colours of wherever it is standing.  Shots send it on. */
    Rigs.register('mosaic_salamander', function (spec, ctx) {
      var pts = spec.pts, n = pts.length, me = { at: spec.p, radius: 60, pos: pts[0].slice(), yaw: 0, i: 0, goAt: 0, spook: false, run: 0 };
      var D = ['mosaic_candy', 'mosaic_sea', 'mosaic_fire', 'mosaic_leaf'], C = ['#ff8420', '#21c2b4', '#ffd23a', '#58b63c'];
      me.event = function (kind, msg) { if (kind === 'shot' && msg && msg.from && dist(msg.from, me.pos) < 45) me.spook = true; };
      me.update = function (dt, t) {
        // where it is is worked out from the clock, so everybody sees it there
        var LEG = 7.0, slot = Math.floor(t / LEG), k = (t - slot * LEG) / LEG;
        var a = pts[Math.floor(hash(slot * 3.7) * n) % n], b = pts[Math.floor(hash((slot + 1) * 3.7) * n) % n];
        var q = ease(clamp((k - 0.35) / 0.4, 0, 1)), dash = q > 0 && q < 1 ? 1 : 0;
        q = q > 0 && q < 1 ? Math.floor(q * 5 + ease((q * 5) % 1)) / 5 * 0.5 + q * 0.5 : q;
        me.pos = [a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, a[2] + (b[2] - a[2]) * q];
        me.run = approach(me.run, dash && a !== b ? 1 : 0, 14, dt);
        if (a !== b) me.yaw = Rigs.approachAngle(me.yaw, Math.atan2(b[0] - a[0], b[2] - a[2]), 7, dt);
        me.c = slot % 4;
      };
      me.draw = function (pen, t) {
        if (pen.away(me.pos) > 240) return;
        var f = frame([me.pos[0], me.pos[1] + 0.05, me.pos[2]], me.yaw, 2.1), who = nearest(ctx, me.pos, 40), look = 0;
        if (who && me.run < 0.2) { var l = Rigs.local(f, [who.pos[0] - me.pos[0], 0, who.pos[2] - me.pos[2]]); look = clamp(Math.atan2(l[0], l[2]), -1, 1); }
        lizard(pen, f, t, { walk: me.run, look: look, c: C[me.c], d: D[me.c] });
      };
      return me;
    });

    // --------------------------------------------------------- the pottery
    /* Fires behind the kilns' doors; one potter at the wheel, and one whose
       whole job is throwing plates at a wall. */
    Rigs.register('mosaic_pottery', function (spec, ctx) {
      var P = spec.p, sx = spec.sx, me = { at: P, radius: 40, smashAt: 0 }, SLOT = 3.2;
      me.update = function (dt, t) {
        var k = Math.floor((t - 1.55) / SLOT);
        if (k !== me.smashAt) { me.smashAt = k; if (heard(ctx, P, 45)) say(ctx, 'br_mosaic_smash', P, 1.1); }
      };
      me.draw = function (pen, t) {
        var far = pen.away(P), m = M();
        if (far > 170) return;
        var X = function (u) { return spec.o_p[0] + sx * u; }, z0 = spec.o_p[2];
        [97, 137].forEach(function (u, q) {
          for (var i = 0; i < 7; i++) {
            var hgt = 1.2 + 1.7 * Math.abs(Math.sin(t * (5 + i * 0.7) + i * 2 + q));
            pen.part(frame([X(u - 1.6 + i * 0.53), 0.6 + hgt / 2, z0 + 52.62], 0, 1), 'box', [0, 0, 0], [0.5, hgt, 0.16], ['#ff5a1c', '#ffb02a', '#ff8420'][i % 3], { m: 'neon' });
          }
          var g = 0.10 + 0.03 * Math.sin(t * 7 + q * 2);
          pen.part(frame([X(u), 2.6, z0 + 53.4], 0, 1), 'sph', [0, 0, 0], [8, 7, 6], '#ff8a2a', { a: g, m: 'neon' });
        });
        if (!m || far > 110) return;
        // the wheel, and the pot growing on it
        var wx = X(112), wz = z0 + 52.4, k = (t % 14) / 14, grow = k < 0.8 ? ease(k / 0.8) : 1 - (k - 0.8) / 0.2, spin = t * 7;
        pen.part(frame([wx, 0.9, wz], 0, 1), 'cyl', [0, 0, 0], [1.0, 1.8, 1.0], '#5e3c22');
        pen.part(frame([wx, 1.9, wz], spin, 1), 'cyl', [0, 0, 0], [2.6, 0.24, 2.6], '#8a6a4a');
        pen.part(frame([wx, 2.0, wz], spin, 1), 'cyl', [0, 0.5 + grow * 0.7, 0], [1.5 - grow * 0.4, 0.8 + grow * 1.5, 1.5 - grow * 0.4], '#c87a4a', { dec: 'mosaic_bark', dw: 1 });
        pen.part(frame([wx, 2.0, wz], spin, 1), 'cyl', [0, 1.1 + grow * 1.3, 0], [0.9 + grow * 0.8, 0.3, 0.9 + grow * 0.8], '#d88a58');
        var pf = frame([wx, 0, wz - 2.3], 0, 0.97);
        person(pen, pf, { t: t, sit: 'chair', seat: 1.5, lean: 0.3, aimL: [0.55, 0.9 + grow * 0.7, 2.0], aimR: [-0.55, 0.9 + grow * 0.7, 2.0], nod: 0.35, kit: [{ k: 'apron', c: '#21c2b4' }], hat: 'bandana', hatColour: '#ffd23a' });
        pen.part(pf, 'box', [0, 0.75, -0.1], [1.4, 1.5, 1.4], '#96622f');
        // the plate-thrower: wind up, let go, stand and admire it
        var c = t % SLOT, no = Math.floor(t / SLOT), from = [X(124), 5.4, z0 + 52.6], to = [X(144.4), 6 + hash(no) * 3, z0 + 57 + hash(no + 9) * 6];
        var wind = c < 0.9 ? ease(c / 0.9) : (c < 1.1 ? 1 - (c - 0.9) / 0.2 * 1.6 : -0.6 * Math.max(0, 1 - (c - 1.1) / 0.6));
        var yaw = Math.atan2(to[0] - from[0], to[2] - from[2]), tf = frame([from[0], 0, from[2]], yaw, 0.97);
        var o = { t: t, twist: 0.7 * wind, ra: -1.4 - wind * 0.9, rx: 0.3 + 0.3 * wind, la: -0.5, ll: -0.2, rl: 0.25, hat: 'hardhat', hatColour: '#ffd23a', kit: [{ k: 'apron', c: '#ff8420' }] };
        if (c > 1.9) { o.la = -0.9; o.ra = -0.9; o.aimL = [0.5, 0.6, 1.2]; o.aimR = [-0.5, 0.6, 1.2]; o.nod = 0.15 * Math.sin(t * 6); }
        var fr = person(pen, tf, o), col = TILES[no % 8];
        if (c < 1.05 && fr) pen.part(fr.hand.r, 'cyl', [0, 0.3, 0.2], [1.7, 0.16, 1.7], col, { rx: 0.4, dec: 'mosaic_plate', dw: 1 });
        else if (c < 1.55) { var q2 = (c - 1.05) / 0.5; pen.part(frame([from[0] + (to[0] - from[0]) * q2, from[1] + (to[1] - from[1]) * q2 + Math.sin(q2 * Math.PI) * 1.2, from[2] + (to[2] - from[2]) * q2], t * 22, 1), 'cyl', [0, 0, 0], [1.7, 0.16, 1.7], col, { rx: 0.3, dec: 'mosaic_plate', dw: 1 }); }
        else for (var s = 0; s < 11; s++) {
          var e = c - 1.55, vy = 2 + hash(s + no) * 7, fall = Math.max(0.3, to[1] + vy * e - 26 * e * e), flat = fall <= 0.31;
          if (e > 1.6) break;
          pen.part(frame([to[0] - sx * Math.min(e, flat ? 0.55 : e) * (3 + hash(s * 3 + no) * 8), fall, to[2] + (hash(s * 7 + no) - 0.5) * 9 * Math.min(e, 0.6)], s + (flat ? 0 : t * 9), 1), 'box', [0, 0, 0], [0.5, 0.12, 0.4], s % 3 ? col : '#ffffff', { rx: flat ? 0 : t * 11 + s });
        }
      };
      return me;
    });

    // ------------------------------------------------------ chimney smoke
    Rigs.register('mosaic_smoke', function (spec, ctx) {
      var me = { at: spec.p, radius: 46 }, pts = spec.pts, C = ['#ffd0e4', '#c8f0ec', '#fff0b8', '#ffd2ae', '#dcd0ff'];
      me.draw = function (pen, t) {
        var far = pen.away(spec.p);
        if (far > 460) return;
        for (var i = 0; i < pts.length; i++) {
          // each takes its turn; when it goes, it goes in rings
          var every = 7 + (i % 3) * 2.5, ph = (t + i * 3.1) % every, n = far < 220 ? 6 : 4;
          for (var k = 0; k < n; k++) {
            var age = ph - k * 0.42;
            if (age < 0 || age > 3.6) continue;
            var q = age / 3.6, at = [pts[i][0] + Math.sin(t * 0.7 + i + q * 3) * q * 2.4, pts[i][1] + q * 13, pts[i][2] - q * 5];
            if (i % 3 === 0) pen.part(frame(at, 0, 1), 'torus', [0, 0, 0], [1.6 + q * 5, 1.0 + q, 1.6 + q * 5], C[i % 5], { a: 0.75 * (1 - q), rx: Math.sin(t + i) * 0.2 });
            else puff(pen, at, q, 3.2, C[(i + k) % 5], 0.7);
          }
        }
      };
      return me;
    });

    // ---------------------------------------------- parakeets and doves
    /* A flock on the wing: blocks only.  Parakeets chase each other between
       the palms; the doves go round their tower, and up in a cloud when a
       flag comes home. */
    var bird = function (pen, f, t, c, s, seed) {
      var flap = Math.sin(t * 15 + seed * 2.1), g = child(f, [0, 0, 0], 0, 0, 0, s);
      if (pen.away(f.p) > 170) {
        pen.part(g, 'box', [0, 0.05, -0.1], [0.6, 0.6, 2.2], c[0]);
        for (var q = -1; q <= 1; q += 2) pen.part(child(g, [q * 0.28, 0.16, 0], 0, 0, q * flap * 0.9), 'box', [q * 0.8, 0, 0], [1.6, 0.1, 0.8], c[3]);
        return;
      }
      pen.part(g, 'box', [0, 0, 0], [0.6, 0.55, 1.2], c[0]);
      pen.part(g, 'box', [0, 0.28, 0.72], [0.5, 0.5, 0.55], c[1]);
      pen.part(g, 'box', [0, 0.2, 1.08], [0.2, 0.22, 0.26], c[2]);
      pen.part(g, 'box', [0, 0.02, -1.05], [0.34, 0.12, 1.2], c[3]);
      for (var w = -1; w <= 1; w += 2) {
        var a = child(g, [w * 0.28, 0.16, 0.05], 0, 0, w * flap * 0.85);
        pen.part(a, 'box', [w * 0.5, 0, 0], [1.0, 0.1, 0.8], c[0]);
        pen.part(child(a, [w * 1.0, 0, 0], 0, 0, w * flap * 0.5), 'box', [w * 0.4, 0, -0.1], [0.8, 0.08, 0.6], c[3]);
      }
    };
    Rigs.register('mosaic_flock', function (spec, ctx) {
      var n = spec.n || 9, R = spec.r || 26, dove = spec.kindof === 'dove', me = { at: spec.p, radius: R + 30, upAt: -50, cryAt: 0 };
      var C = dove ? [['#ffffff', '#ffffff', '#ff9a4a', '#e8ecf4']] : [['#3cc83a', '#5ce04a', '#ff5a2a', '#1a9a4a'], ['#58d83a', '#ffe03a', '#ff5a2a', '#1a8a8a']];
      me.event = function (kind) { if (kind === 'flag_capture' || (kind === 'flag_return' && dove)) me.upAt = Rigs.clock(); };
      me.update = function (dt, t) { if (!dove && t - me.cryAt > 6 && heard(ctx, spec.p, 70)) { me.cryAt = t; say(ctx, 'br_mosaic_squawk', spec.p, 0.8); } };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 420) return;
        var up = Math.max(0, 1 - Math.abs(t - me.upAt - 3) / 5);
        for (var i = 0; i < n; i++) {
          var sp = dove ? 0.42 : 0.55, ph = t * sp + i * (dove ? TAU / n : 0.24), r = R * (1 + (dove ? 0.12 : 0.22) * Math.sin(i * 2.3 + t * 0.4)) * (1 + up);
          var pos = function (p) {
            return dove ? [spec.p[0] + Math.sin(p) * r, spec.p[1] + Math.sin(p * 2 + i) * 1.6 + up * 16, spec.p[2] + Math.cos(p) * r] :
              [spec.p[0] + Math.sin(p) * r * 1.5, spec.p[1] + Math.sin(p * 2.3 + i * 0.5) * 3 + hash(i) * 2 + up * 9, spec.p[2] + Math.sin(p * 2) * r * 0.5];
          };
          var a = pos(ph), b = pos(ph + 0.03), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
          bird(pen, child(frame(a, yaw, 1), [0, 0, 0], -clamp((b[1] - a[1]) * 0.6, -0.5, 0.5), 0, dove ? -0.3 : Math.sin(t * 2 + i) * 0.3), t, C[i % C.length], dove ? 1.25 : 1.1, i);
        }
        // a few that would rather sit
        (spec.perch || []).forEach(function (p, k) {
          var hop = Math.max(0, Math.sin(t * 1.1 + k * 2.6) - 0.93) * 8, f = frame([p[0], p[1] + 0.35 + hop, p[2]], k * 1.7 + Math.sin(t * 0.5 + k) * 0.7, dove ? 1.2 : 1.05);
          var c = C[k % C.length];
          pen.part(f, 'box', [0, 0.3, 0], [0.7, 0.75, 1.0], c[0]); pen.part(child(f, [0, 0.75, 0.35], Math.max(0, Math.sin(t * 3 + k * 2)) * 0.5, Math.sin(t * 1.7 + k) * 0.8, 0), 'box', [0, 0.1, 0], [0.55, 0.55, 0.6], c[1]);
          pen.part(f, 'box', [0, 0.1, -0.85], [0.36, 0.14, 1.1], c[3], { rx: 0.35 });
        });
      };
      return me;
    });

    // -------------------------------------------------- the balloon seller
    Rigs.register('mosaic_balloons', function (spec) {
      var me = { at: spec.p, radius: 26 }, n = spec.n || 9;
      me.draw = function (pen, t) {
        var far = pen.away(spec.p), m = M();
        if (!m || far > 320) return;
        var f = frame(spec.p, (spec.yaw || 0) + Math.sin(t * 0.3) * 0.4, 0.97), fr = person(pen, f, m.merge(m.idle(t, 3), { t: t, ra: -2.0, rx: 0.12, hat: 'boater', kit: [{ k: 'apron', c: '#ffd23a' }, 'neckerchief'] }), far < 90);
        if (!fr) return;
        var h = fr.hand.r.p, KIND = ['sph', 'box', 'star', 'sph', 'mosaic_puff'];
        for (var i = 0; i < n + 1; i++) {
          var away = i === n, k = away ? (t % 23) / 23 : 0;
          var a = i * 2.4, r = 1.0 + (i % 3) * 1.0, y = 5.4 + (i % 4) * 1.3 + Math.sin(t * 1.2 + i) * 0.25;
          var at = [h[0] + Math.sin(a + t * 0.13) * r + (away ? Math.sin(t * 0.6) * 3 * k : 0), h[1] + y + (away ? k * 70 : 0), h[2] + Math.cos(a + t * 0.13) * r - (away ? k * 16 : 0)];
          var bf = frame(at, a + t * 0.4, 1), kind = KIND[i % 5];
          pen.part(bf, kind, [0, 0, 0], kind === 'star' ? [2.4, 2.4, 0.9] : (kind === 'box' ? [1.5, 1.7, 1.5] : [1.9, 2.2, 1.9]), TILES[i % 8], { dec: 'mosaic_tile', dw: 1, m: 'metal' });
          if (away) pen.rod([at[0], at[1] - 1, at[2]], [at[0] + Math.sin(t * 2) * 0.4, at[1] - 4, at[2]], 0.05, '#fff4de', null, 'box');
          else if (far < 150) pen.rod(h, [at[0], at[1] - 0.9, at[2]], 0.05, '#fff4de', null, 'box');
        }
      };
      return me;
    });

    // --------------------------------------------- washing over the street
    Rigs.register('mosaic_washing', function (spec) {
      var A = spec.a_p, Bq = spec.q, me = { at: spec.p, radius: 24 }, n = spec.n || 8, seed = spec.seed || 1;
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 240) return;
        sag(pen, A, Bq, 1.3, '#fff4de', 6, 0.08);
        var yaw = Math.atan2(Bq[0] - A[0], Bq[2] - A[2]);
        for (var i = 0; i < n; i++) {
          var u = (i + 0.7) / (n + 0.4), y = A[1] + (Bq[1] - A[1]) * u - Math.sin(u * Math.PI) * 1.3, h = hash(i * 3 + seed), gust = Math.sin(t * 2.1 + i * 0.9) * 0.3 + Math.sin(t * 4.7 + i * 2) * 0.1;
          var f = child(frame([A[0] + (Bq[0] - A[0]) * u, y, A[2] + (Bq[2] - A[2]) * u], yaw - Math.PI / 2, 1), [0, 0, 0], gust, 0, 0), c = TILES[Math.floor(h * 97) % 8];
          if (h < 0.4) { pen.part(f, 'box', [0, -1.0, 0], [1.7, 1.9, 0.1], c); for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.1, -0.45, 0], [0.7, 0.7, 0.1], c); }
          else if (h < 0.7) { pen.part(f, 'box', [0, -1.3, 0], [2.6, 2.6, 0.08], '#fffaf0', { dec: h < 0.55 ? 'mosaic_flower' : 'mosaic_wave' }); }
          else { for (s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.4, 0, 0], gust * 0.4 * s, 0, 0), 'box', [0, -1.1, 0], [0.6, 2.1, 0.1], c); pen.part(f, 'box', [0, -0.25, 0], [1.4, 0.6, 0.12], c); }
        }
      };
      return me;
    });

    // ------------------------------------------------------ paper lanterns
    /* Strings of paper lanterns.  They start the round unlit; as the light
       goes they come on by ones and twos, and by the last minutes the whole
       park is strung with them. */
    Rigs.register('mosaic_lanterns', function (spec, ctx) {
      var runs = spec.runs_, me = { at: spec.p, radius: spec.r || 60, lit: 0.35 }, C = ['#ff8a2a', '#ffd23a', '#ff5a8a', '#5ae0d0', '#ff6a3a', '#b48aff'];
      me.update = function (dt) {
        var r = ctx.round ? ctx.round() : null, f = r && r.time_left !== undefined ? 1 - r.time_left / (r.length || 900) : 0.45;
        me.lit = approach(me.lit, r && (r.sudden || r.overtime) ? 1.1 : 0.12 + f * 1.2, 0.8, dt);
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 460) return;
        for (var j = 0; j < runs.length; j++) {
          var A = runs[j][0], Bq = runs[j][1], drop = runs[j][2], n = runs[j][3], near = Math.min(pen.away(A), pen.away(Bq)) < 150;
          sag(pen, A, Bq, drop, '#5a4436', near ? 6 : 3, 0.09);
          for (var i = 0; i < n; i++) {
            var u = (i + 1) / (n + 1), y = A[1] + (Bq[1] - A[1]) * u - Math.sin(u * Math.PI) * drop, h = hash(i * 7 + j * 31), on = me.lit > h, c = C[(i + j * 2) % 6];
            var f = child(frame([A[0] + (Bq[0] - A[0]) * u, y, A[2] + (Bq[2] - A[2]) * u], h * 6, 1), [0, 0, 0], Math.sin(t * 1.4 + i) * 0.1, 0, Math.cos(t * 1.1 + i * 2) * 0.1);
            pen.part(f, 'box', [0, -0.95, 0], [1.15, 1.3, 1.15], c, on ? { m: 'neon' } : null);
            if (!near) continue;
            pen.part(f, 'box', [0, -0.25, 0], [0.8, 0.16, 0.8], '#5a4436'); pen.part(f, 'box', [0, -1.65, 0], [0.8, 0.16, 0.8], '#5a4436');
            if (on) pen.part(f, 'sph', [0, -0.95, 0], [3.4, 3.4, 3.4], c, { m: 'neon', a: 0.13 });
          }
        }
      };
      return me;
    });

    // ------------------------------------------------- the sprinkler
    Rigs.register('mosaic_sprinkler', function (spec) {
      var me = { at: spec.p, radius: 16 }, BOW = ['#ff5a5a', '#ff9a3a', '#ffe03a', '#5ad85a', '#4ab4ff', '#9a6aff'];
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 170) return;
        var P = spec.p, a = t * 1.1;
        pen.part(frame(P, a, 1), 'cyl', [0, 0.5, 0], [0.4, 1.0, 0.4], '#c8a040', { m: 'metal' }); pen.part(frame(P, a, 1), 'box', [0, 1.0, 0], [2.0, 0.2, 0.2], '#c8a040', { m: 'metal' });
        for (var s = 0; s < 2; s++) for (var k = 0; k < 11; k++) {
          var u = k / 11, b = a + s * Math.PI - u * 0.8, r = 1 + u * 8;
          pen.part(frame([P[0] + Math.sin(b) * r, P[1] + 1.1 + Math.sin(u * Math.PI) * 3.0, P[2] + Math.cos(b) * r], b, 1), 'box', [0, 0, 0], [0.16, 0.16, 0.6], '#e8faff', { a: 0.8 });
        }
        // the bow in the spray, seen against the sun's far side
        for (var c = 0; c < 6; c++) for (k = 0; k < 9; k++) {
          var q0 = Math.PI * k / 9, q1 = Math.PI * (k + 1) / 9, R = 7.4 - c * 0.42;
          var m0 = [P[0] + Math.cos(q0) * R, P[1] + Math.sin(q0) * R * 0.8, P[2] - 3], m1 = [P[0] + Math.cos(q1) * R, P[1] + Math.sin(q1) * R * 0.8, P[2] - 3];
          pen.rod(m0, m1, 0.42, BOW[c], { a: 0.26 + 0.1 * Math.sin(t * 0.7) }, 'box');
        }
      };
      return me;
    });

    // ------------------------------------------------------ the cistern
    /* Drips off the arches, rings where they land, fish that keep to the
       light -- and the Eye's jet: a cough of it now and then, and right up
       through the hall and out over the plaza when somebody captures. */
    Rigs.register('mosaic_cistern', function (spec, ctx) {
      var P = spec.p, me = { at: [P[0], P[1], P[2]], radius: 90, jetAt: -100, dripAt: 0 };
      me.event = function (kind) { if (kind === 'flag_capture') { me.jetAt = Rigs.clock(); say(ctx, 'br_mosaic_geyser', [P[0], P[1] + 20, P[2]], 2.0); } };
      me.update = function (dt, t) { if (t - me.dripAt > 1.7 && heard(ctx, P, 62)) { me.dripAt = t; var v = ctx.viewer(); if (v.eye[1] < 11) say(ctx, 'br_mosaic_drip', v.eye, 0.7); } };
      me.draw = function (pen, t) {
        var eye = pen.eye || P, under = eye[1] < 13 && Math.abs(eye[0] - P[0]) < 56 && Math.abs(eye[2] - P[2]) < 74, i, k;
        var top = P[1], age = t - me.jetAt, H = 5 + Math.max(0, Math.sin(t * 0.35)) * 4;
        if (age >= 0 && age < 9) H = age < 0.9 ? 9 + age / 0.9 * 48 : (age < 6 ? 57 + Math.sin(t * 9) * 2 : 57 - (age - 6) / 3 * 50);
        if (under || eye[1] > 12 && pen.away(P) < 320) {
          var n = H > 20 ? 20 : 8;
          for (i = 0; i < n; i++) {
            var u = (t * (H > 20 ? 1.5 : 1.1) + i / n) % 1, w = 0.9 + u * (H > 20 ? 2.6 : 0.8);
            pen.part(frame([P[0] + Math.sin(i * 2.4) * u * 0.7, top + u * H, P[2] + Math.cos(i * 2.4) * u * 0.7], i, 1), 'box', [0, 0, 0], [w, H / n * 1.7, w], i % 3 ? '#8fe8fa' : '#ffffff', { a: 0.75 * (1 - u * 0.5) });
          }
          for (i = 0; i < (H > 20 ? 26 : 10); i++) {
            // and what goes up comes down
            var q = (t * 0.8 + hash(i * 3.1)) % 1, a = i * 2.4, r = q * (H > 20 ? 9 : 3.4), y = top + H * (1 - q * q * 1.02);
            pen.part(frame([P[0] + Math.sin(a) * r, Math.max(top, y), P[2] + Math.cos(a) * r], a, 1), 'box', [0, 0, 0], [0.4, 0.8, 0.4], '#c8f6ff', { a: 0.8 });
          }
        }
        if (!under) return;
        var W = spec.water;
        for (i = 0; i < 16; i++) {
          var slot = Math.floor(t * 0.5 + hash(i)), ph = (t * 0.5 + hash(i)) % 1, x = P[0] + (hash(slot * 3 + i) - 0.5) * 96, z = P[2] + (hash(slot * 7 + i * 2) - 0.5) * 84;
          if (ph < 0.4) pen.part(frame([x, 11.6 - ph / 0.4 * (11.6 - W), z], 0, 1), 'box', [0, 0, 0], [0.14, 0.7, 0.14], '#d8fbff', { a: 0.9 });
          else { var e = (ph - 0.4) / 0.6; for (k = 0; k < 2; k++) pen.part(frame([x, W + 0.04, z], 0, 1), 'torus', [0, 0, 0], [0.4 + e * (4 - k * 1.6), 0.1, 0.4 + e * (4 - k * 1.6)], '#e8fdff', { a: 0.6 * (1 - e) }); }
        }
        for (i = 0; i < 9; i++) {
          var aa = t * (0.2 + hash(i) * 0.2) * (i % 2 ? 1 : -1) + i * 2, R = 12 + hash(i * 5) * 28, fx = P[0] + Math.sin(aa) * R, fz = P[2] + Math.cos(aa) * R * 0.8;
          var f = frame([fx, W - 0.42, fz], aa + (i % 2 ? Math.PI / 2 : -Math.PI / 2), 1), sw = Math.sin(t * 7 + i) * 0.4;
          pen.part(f, 'box', [0, 0, 0], [0.5, 0.6, 1.6], i % 3 ? '#ff8420' : '#fff4de', { dec: 'mosaic_tile', dw: 1 }); pen.part(child(f, [0, 0, -0.8], 0, sw, 0), 'box', [0, 0, -0.45], [0.14, 0.7, 0.9], '#ffd23a');
        }
        // light off the water, walking on the ceiling
        for (i = 0; i < 14; i++) {
          var sx = P[0] - 45 + (i % 7) * 15 + Math.sin(t * 0.8 + i) * 2, sz = P[2] - 26 + Math.floor(i / 7) * 44 + Math.cos(t * 0.6 + i * 2) * 3;
          pen.part(frame([sx, 11.86, sz], Math.sin(t * 0.3 + i) * 0.8, 1), 'box', [0, 0, 0], [5 + Math.sin(t * 1.3 + i) * 2, 0.06, 0.5], '#d8fbff', { a: 0.28, m: 'neon' });
        }
      };
      return me;
    });

    // ----------------------------------------------------------- frogs
    Rigs.register('mosaic_frogs', function (spec, ctx) {
      var me = { at: spec.p, radius: 30, croakAt: 0 }, pads = spec.pts;
      me.update = function (dt, t) { if (t - me.croakAt > 3.4 && heard(ctx, spec.p, 42)) { me.croakAt = t + hash(Math.floor(t)) * 3; say(ctx, 'br_mosaic_croak', spec.p, 1); } };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 150) return;
        for (var i = 0; i < 4; i++) {
          var LEG = 5.5 + i, slot = Math.floor(t / LEG + i), k = (t / LEG + i) % 1, n = pads.length;
          var a = pads[(slot * 3 + i * 5) % n], b = pads[((slot + 1) * 3 + i * 5) % n], q = clamp((k - 0.82) / 0.18, 0, 1), air = Math.sin(q * Math.PI);
          var f = frame([a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q + air * 3.2, a[2] + (b[2] - a[2]) * q], Math.atan2(b[0] - a[0], b[2] - a[2]), 1.05), c = ['#4fb83a', '#21a88a', '#8ac83a', '#ff8420'][i];
          var gulp = 1 + Math.max(0, Math.sin(t * 5 + i * 2)) * 0.18;
          pen.part(f, 'box', [0, 0.55, 0], [1.3, 0.8, 1.4], c, { dec: 'mosaic_tile', dw: 1 }); pen.part(f, 'box', [0, 0.42, 0.6], [1.0 * gulp, 0.6 * gulp, 0.5], '#fff0b8');
          for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.42, 1.1, 0.4], [0.42, 0.42, 0.42], c); pen.part(f, 'box', [s * 0.42, 1.14, 0.62], [0.24, 0.24, 0.06], '#16121c'); pen.part(child(f, [s * 0.65, 0.4, -0.4], air * 1.1, 0, 0), 'box', [0, 0, -0.2 - air * 0.4], [0.36, 0.4, 0.9 + air * 0.9], c); }
        }
      };
      return me;
    });

    // ------------------------------------------------------------ swans
    Rigs.register('mosaic_swans', function (spec, ctx) {
      var me = { at: spec.p, radius: 26 }, S = [0, 0];
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 230) return;
        for (var i = 0; i < 2; i++) {
          var a = t * 0.11 + i * 2.6, R = 11.4 + i * 1.2, at = [spec.p[0] + Math.sin(a) * R, spec.p[1] + Math.sin(t * 1.3 + i) * 0.05, spec.p[2] + Math.cos(a) * R * 0.86];
          var f = frame(at, a + Math.PI / 2, 1.5), c = carrier(ctx, at, 34);
          S[i] += ((c ? 1 : 0) - S[i]) * 0.06;
          pen.part(f, 'box', [0, 0.55, 0], [1.3, 1.0, 2.4], '#ffffff', { dec: 'mosaic_plate', dw: 1 }); pen.part(f, 'box', [0, 0.95, -1.35], [0.8, 0.5, 0.8], '#ffffff', { rx: 0.5 });
          for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.66, 0.9, 0.3], 0, 0, s * (0.1 + S[i] * (0.9 + Math.sin(t * 9) * 0.3))), 'box', [s * 0.12, 0, -0.5], [0.24 + S[i] * 1.6, 0.8 - S[i] * 0.5, 1.9], '#f2f6fa');
          var n = child(f, [0, 0.9, 1.05], 0.25 + S[i] * 0.6 + Math.sin(t * 0.7 + i) * 0.1, 0, 0);
          pen.part(n, 'box', [0, 0.7, 0], [0.42, 1.6, 0.42], '#ffffff');
          var h = child(n, [0, 1.5, 0], -0.1 - S[i] * 0.4, Math.sin(t * 0.5 + i) * 0.4, 0);
          pen.part(h, 'box', [0, 0.1, 0.15], [0.5, 0.46, 0.8], '#ffffff'); pen.part(h, 'box', [0, 0.02, 0.75], [0.3, 0.2, 0.5], '#ff8420'); pen.part(h, 'box', [0, 0.16, 0.5], [0.52, 0.16, 0.1], '#16121c');
          var w = (t * 0.5 + i * 0.5) % 1;
          pen.part(frame([at[0], spec.p[1] + 0.03, at[2]], 0, 1), 'torus', [0, 0, 0], [2 + w * 5, 0.1, 2 + w * 5], '#eafcff', { a: 0.5 * (1 - w) });
        }
      };
      return me;
    });

    // --------------------------------------------------------- the nest
    /* Three eggs.  Somebody is in the middle one: it rocks, and when a flag
       comes home it cracks, a small dragon looks out, thinks better of it. */
    Rigs.register('mosaic_eggs', function (spec, ctx) {
      var me = { at: spec.p, radius: 14, hatchAt: -100 }, team = spec.team, E = [[0, 0, 1.0], [4.2, 1.2, 0.86], [-3.9, 1.6, 0.8]];
      me.event = function (kind) { if (kind === 'flag_capture' || kind === 'flag_return') { me.hatchAt = Rigs.clock(); say(ctx, 'br_mosaic_crack', spec.p, 1.8); } };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 210) return;
        var k = t - me.hatchAt, open = k > 0 && k < 14 ? (k < 1 ? k : (k < 11 ? 1 : 1 - (k - 11) / 3)) : 0;
        for (var i = 0; i < 3; i++) {
          var rock = Math.sin(t * (i ? 1.1 : 2.3) + i * 2) * (i ? 0.03 : 0.09 * Math.max(0, Math.sin(t * 0.37) + 0.3));
          var f = child(frame([spec.p[0] + E[i][0] * (team === 'red' ? 1 : -1), spec.p[1], spec.p[2] + E[i][1]], i * 1.3, E[i][2]), [0, 0, 0], 0, 0, rock), dec = [MIXED[team], 'mosaic_leaf', 'mosaic_candy'][i];
          var lift = i ? 0 : open;
          pen.part(f, 'mosaic_egg0', [0, 2.3, 0], [3.8, 5.0, 3.8], '#ffffff', { dec: dec, dw: 1 });
          pen.part(child(f, [0, 2.3 + lift * 2.6, 0], lift * 0.3, 0, lift * 0.4), 'mosaic_egg1', [0, 0, 0], [3.8, 5.0, 3.8], '#ffffff', { dec: dec, dw: 1 });
          if (lift > 0.05) {
            var h = child(f, [0, 2.2 + lift * 1.5, 0], Math.sin(t * 2.3) * 0.12, Math.sin(t * 1.1) * 1.0, 0), col = SKINL[team];
            pen.part(h, 'box', [0, 0, 0], [1.5, 1.2, 1.4], col, { dec: 'mosaic_tile', dw: 1 }); pen.part(h, 'box', [0, -0.15, 1.0], [1.1, 0.7, 0.9], col, { dec: 'mosaic_tile', dw: 1 });
            for (var s = -1; s <= 1; s += 2) { pen.part(h, 'box', [s * 0.5, 0.75, 0.35], [0.6, 0.7, 0.5], '#fffaf0'); pen.part(h, 'box', [s * 0.5, 0.75, 0.62], [0.28, 0.46, 0.08], '#16121c'); pen.part(h, 'box', [s * 0.4, 1.0, -0.6], [0.24, 0.8, 0.24], '#ffd23a', { rx: -0.5 }); }
          }
        }
      };
      return me;
    });

    // ----------------------------------------------------------- the cat
    /* Half of this cat was broken once, and mended the way everything here
       is mended.  Black in front; from the ribs back, tile. */
    Rigs.register('mosaic_cat', function (spec, ctx) {
      var me = { at: spec.p, radius: 8, look: 0, purrAt: 0 };
      me.update = function (dt, t) {
        var p = nearest(ctx, spec.p, 26), f = frame(spec.p, spec.yaw || 0, 1), want = Math.sin(t * 0.3) * 0.5;
        if (p) { var l = Rigs.local(f, [p.pos[0] - spec.p[0], 0, p.pos[2] - spec.p[2]]); want = clamp(Math.atan2(l[0], l[2]), -1.2, 1.2); if (dist(p.pos, spec.p) < 9 && t - me.purrAt > 4) { me.purrAt = t; say(ctx, 'br_purr', spec.p, 0.9); } }
        me.look = Rigs.approachAngle(me.look, want, 4, dt);
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 110) return;
        var f = frame(spec.p, spec.yaw || 0, 0.95), K = '#1e1c24', D = { dec: 'mosaic_candy', dw: 1 }, br = 1 + Math.sin(t * 1.7) * 0.03;
        pen.part(f, 'box', [0, 0.62, 0.55], [1.15 * br, 1.05, 1.2], K); pen.part(f, 'box', [0, 0.62, -0.6], [1.2 * br, 1.1, 1.2], '#ffffff', D);
        for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.36, 0.2, 1.3], [0.34, 0.3, 0.9], K); pen.part(f, 'box', [s * 0.62, 0.3, -0.7], [0.4, 0.5, 1.0], '#ffffff', D); }
        var h = child(f, [0, 1.15, 1.15], Math.sin(t * 0.9) * 0.05, me.look, 0), blink = Math.sin(t * 0.8) > 0.97 ? 0.1 : 1;
        pen.part(h, 'box', [0, 0.25, 0.1], [1.05, 0.9, 0.9], K); pen.part(h, 'box', [0, 0.05, 0.62], [0.5, 0.36, 0.24], '#34303c');
        for (s = -1; s <= 1; s += 2) { pen.part(h, 'box', [s * 0.36, 0.82, 0.0], [0.3, 0.42, 0.2], s > 0 ? '#ffffff' : K, s > 0 ? D : null); pen.part(h, 'box', [s * 0.25, 0.34, 0.56], [0.24, 0.24 * blink, 0.05], s > 0 ? '#21e0c8' : '#ffd23a', { m: 'neon' }); }
        var g = child(f, [0, 0.8, -1.2], 0.5, 0, 0);
        for (var k = 0; k < 5; k++) { pen.part(g, 'box', [0, 0, -0.28], [0.26, 0.26, 0.6], '#ffffff', D); g = child(g, [0, 0, -0.52], 0.24 + Math.sin(t * 1.9 + k * 0.7) * 0.16, Math.sin(t * 1.3 + k * 0.8) * 0.3, 0); }
      };
      return me;
    });

    // ------------------------------------- the crane, and the man asleep
    Rigs.register('mosaic_crane', function (spec, ctx) {
      var me = { at: spec.p, radius: 60, wake: 0, wokeAt: -100 }, B2 = spec.bed_p;
      me.event = function (kind, msg) { if (kind === 'flag_capture' || (kind === 'shot' && msg && msg.from && dist(msg.from, B2) < 34)) me.wokeAt = Rigs.clock(); };
      me.update = function (dt, t) { me.wake = approach(me.wake, t - me.wokeAt < 4 ? 1 : 0, t - me.wokeAt < 4 ? 9 : 1.4, dt); };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 620) return;
        var a = Math.sin(t * 0.13) * 1.5 + 0.4, f = frame(spec.p, a, 1), W = '#c8923a';
        pen.part(f, 'box', [0, 5, 0], [1.6, 10, 1.6], W); pen.part(f, 'box', [0, 10.4, 0], [2.4, 1.0, 2.4], '#e8461e');
        var j = child(f, [0, 10.6, 0], 0, 0, 0);
        pen.part(j, 'box', [0, 0.6, 9], [0.9, 0.9, 24], W); pen.part(j, 'box', [0, 0.4, -6], [3.0, 2.6, 3.0], '#8a7a66');
        pen.rod(point(j, [0, 6, 0]), point(j, [0, 1, 20]), 0.24, '#2c3038', null, 'box'); pen.rod(point(j, [0, 6, 0]), point(j, [0, 1, -5]), 0.24, '#2c3038', null, 'box'); pen.part(j, 'box', [0, 3.4, 0], [0.7, 6, 0.7], W);
        // the next piece of the tower, on its way up for some years now
        var len = 14 + Math.sin(t * 0.21) * 8, h = point(j, [0, 0.6, 18]), sw = Math.sin(t * 0.9) * 0.05, e = [h[0] + sw * len, h[1] - len, h[2] + Math.cos(t * 0.8) * 0.6];
        pen.rod(h, e, 0.16, '#2c3038', null, 'box');
        pen.part(child(frame(e, t * 0.2, 1), [0, 0, 0], 0, 0, sw), 'star', [0, -2.2, 0], [5.4, 5.4, 1.8], '#ffd23a', { dec: 'mosaic_plate', dw: 1, m: 'metal' });
        // Mestre Rodo, hat over his face
        var m = M(), F = folk(), near = pen.away(B2);
        if (!m || !F || near > 190) return;
        var up = me.wake, lie = 1 - up, bf = frame(B2, Math.PI / 2, 0.97);
        var o = { t: t, sit: 'ground', seat: 0, lean: -(Math.PI / 2 - 0.08) * lie + Math.sin(t * 0.9) * 0.02, nod: 0.1 * lie, turn: up * Math.sin(t * 3) * 0.7, kit: ['tie'] };
        if (up > 0.5) { o.ra = -2.4; o.rx = 0.4 + Math.sin(t * 8) * 0.2; o.hat = F.HATS.fedora; } else { o.aimL = [0.4, 1.1, 0.9]; o.aimR = [-0.4, 1.0, 0.9]; }
        var fr = person(pen, child(bf, [0, 0, 1.0], 0, 0, 0), o);
        if (fr && lie > 0.6) {
          F.HATS.fedora(pen, child(fr.head, [0, 0.6, 0.86], Math.PI / 2, 0, 0), { hatColour: '#3a3228' });
          var z = (t * 0.5) % 1, zp = [fr.head.p[0] + z * 1.4, fr.head.p[1] + 1.2 + z * 3.4, fr.head.p[2]];
          for (var k = 0; k < 3; k++) pen.part(frame(zp, 0, 0.5 + z), 'box', [0, 0.45 - k * 0.45, 0], [k === 1 ? 1.15 : 1.0, 0.18, 0.1], '#ffffff', { a: 1 - z, rz: k === 1 ? 0.75 : 0 });
        }
        pen.part(bf, 'box', [1.3, 0.55, -2.2], [0.9, 1.1, 0.9], '#1560c4', { dec: 'mosaic_plate', dw: 1 });
      };
      return me;
    });

    // ------------------------------------- everybody else in the park
    /* ``mode``: stroll (along x0..x1), seats (sat where ``pts`` says, on
       their feet for a capture), wait (one of them, by the escalator). */
    Rigs.register('mosaic_people', function (spec, ctx) {
      var me = { at: spec.p, radius: spec.r || 60, upAt: -50 }, seed = spec.seed || 1, mode = spec.mode;
      var HATS = ['sunhat', 'boater', null, 'cap', 'bucket', null, 'beret'], KITS = [['sunnies'], ['satchel'], [], ['backpack'], ['scarf'], ['sunnies']];
      me.event = function (kind) { if (kind === 'flag_capture') me.upAt = Rigs.clock(); };
      me.draw = function (pen, t) {
        var m = M(), far = pen.away(spec.p);
        if (!m || far > (spec.far || 250)) return;
        var i, o, f;
        if (mode === 'stroll') for (i = 0; i < spec.n; i++) {
          var L = spec.x1 - spec.x0, sp = 3.0 + hash(i + seed) * 1.8, dir = i % 2 ? 1 : -1, d = (t * sp + hash(i * 3 + seed) * Math.abs(L) * 2) % (Math.abs(L) * 2);
          var fwd = d < Math.abs(L), u = fwd ? d : Math.abs(L) * 2 - d, x = spec.x0 + (L > 0 ? 1 : -1) * u, z = spec.p[2] + (hash(i * 7 + seed) - 0.5) * (spec.wide || 5) + dir * 0.4;
          f = frame([x, spec.p[1], z], (fwd ? 1 : -1) * (L > 0 ? 1 : -1) * Math.PI / 2, 0.97);
          o = m.merge(m.walk(t * sp * 1.55 + i, 0.5), { t: t, hat: HATS[(i + seed) % 7], hatColour: TILES[(i * 3 + seed) % 8], kit: KITS[(i + seed) % 6] });
          if (i % 4 === 1) { o.ra = -1.3; o.hold = global.RelayFolk && global.RelayFolk.PROPS.cone; o.holdColour = '#ffb0d0'; }
          person(pen, f, o, pen.away(f.p) < 70);
        }
        else if (mode === 'seats') for (i = 0; i < spec.pts.length; i++) {
          var p = spec.pts[i], k = t - me.upAt - hash(i) * 0.8, up = k > 0 && k < 9;
          f = frame([p[0], p[1], p[2]], p[3], 0.97);
          o = up ? m.merge(m.cheer(t, i), { t: t }) : m.merge(m.idle(t, i), i % 3 === 0 ? m.clap(t, i) : (i % 3 === 1 ? m.talk(t, i, 1) : {}), { sit: 'chair', seat: 1.5, t: t, ll: 0, rl: 0 });
          if (up) f = frame([p[0] + Math.sin(p[3]) * 1.0, p[1], p[2] + Math.cos(p[3]) * 1.0], p[3], 0.97);
          o.hat = HATS[(i * 5 + seed) % 7]; o.hatColour = TILES[(i * 3 + seed) % 8];
          person(pen, f, o, far < 90);
        }
        else {
          // stood on the bottom step of the escalator, waiting for it to go
          var tap = Math.max(0, Math.sin(t * 5)) * 0.18, look = (t % 7) < 1.8;
          o = { t: t, hat: 'bowler', kit: ['tie'], rk: tap, la: 0.05, ra: 0.05 };
          if (look) { o.aimL = [0.1, 1.5, 1.3]; o.nod = 0.4; o.turn = 0.2; } else { o.turn = Math.sin(t * 0.6) * 0.5; o.aimL = [-0.2, 0.7, 0.9]; o.aimR = [0.2, 0.9, 0.95]; }
          f = frame(spec.p, spec.yaw || 0, 0.97);
          person(pen, f, o);
          pen.part(f, 'rbox', [-1.9, 0.9, 0.2], [0.7, 1.7, 1.8], '#8a4a26'); pen.part(f, 'box', [-1.9, 1.85, 0.2], [0.2, 0.2, 0.7], '#2a1a12');
        }
      };
      return me;
    });

    // ------------------------------------------------- the far country
    /* The funicular's two cars, one going up as the other comes down; the
       big wheel and the captive aeroplane at the old fair on the summit. */
    Rigs.register('mosaic_summit', function (spec) {
      var A = spec.a_p, Bq = spec.q, W = spec.w_p, me = { at: spec.p, radius: 420 };
      me.draw = function (pen, t) {
        var k = 0.5 - 0.5 * Math.cos(clamp(((t * 0.022) % 1) * 1.2 - 0.1, 0, 1) * TAU), pitch = Math.atan2(Bq[1] - A[1], Math.abs(Bq[2] - A[2]));
        for (var i = 0; i < 2; i++) {
          var u = i ? 1 - k : k, x = i ? 3.1 : -3.1;
          var f = frame([A[0] + (Bq[0] - A[0]) * u + x, A[1] + (Bq[1] - A[1]) * u + 0.6, A[2] + (Bq[2] - A[2]) * u], 0, 1), c = i ? '#1560c4' : '#e8461e';
          for (var s = 0; s < 3; s++) {
            // three compartments, each level with itself: a stair on wheels
            var g = [f.p[0], f.p[1] + (s - 1) * 4.6 * Math.sin(pitch) + 2.6, f.p[2] - (s - 1) * 4.6];
            var q = frame(g, 0, 1);
            pen.part(q, 'box', [0, 0, 0], [5.2, 5.0, 4.5], c, { dec: 'mosaic_tile', dw: 1 }); pen.part(q, 'box', [0, 0.7, 0], [5.4, 1.9, 3.2], '#ffe8a8', { m: 'neon' }); pen.part(q, 'box', [0, 2.8, 0], [5.8, 0.7, 5.0], '#fff4de');
          }
        }
        pen.rod([A[0], A[1] + 1, A[2]], [Bq[0], Bq[1] + 1, Bq[2]], 0.3, '#2c3038', null, 'box');
        // the big wheel
        var R = 26, w = t * 0.16, hub = [W[0], W[1] + R + 4, W[2]];
        for (i = 0; i < 12; i++) {
          var a = w + i * TAU / 12, b = a + TAU / 12, p = [hub[0] + Math.sin(a) * R, hub[1] + Math.cos(a) * R, hub[2]], p2 = [hub[0] + Math.sin(b) * R, hub[1] + Math.cos(b) * R, hub[2]];
          pen.rod(hub, p, 0.6, '#fff4de', null, 'box'); pen.rod(p, p2, 0.9, TILES[i % 5], null, 'box');
          pen.part(frame([p[0], p[1] - 2.6, p[2] + 1], 0, 1), 'box', [0, 0, 0], [3.4, 3.2, 3.4], TILES[i % 8]); pen.part(frame([p[0], p[1], p[2] + 1.4], 0, 1), 'box', [0, 0, 0], [1.4, 1.4, 1.4], '#ffe8a8', { m: 'neon' });
        }
        for (s = -1; s <= 1; s += 2) pen.rod([hub[0] + s * 13, W[1] - 4, hub[2]], hub, 1.6, '#e8461e', null, 'box');
        // the aeroplane that has never been anywhere
        var pa = t * 0.35, pc = [W[0] + 46, W[1] + 22, W[2]], pp = [pc[0] + Math.sin(pa) * 17, pc[1] - 5 + Math.sin(pa * 2) * 1.4, pc[2] + Math.cos(pa) * 17], af = child(frame(pp, pa + Math.PI / 2, 1.4), [0, 0, 0], 0, 0, 0.35);
        pen.part(frame([pc[0], W[1] + 10, pc[2]], 0, 1), 'box', [0, 0, 0], [2, 26, 2], '#fff4de'); pen.rod(pc, pp, 0.4, '#2c3038', null, 'box');
        pen.part(af, 'box', [0, 0, 0], [2.2, 2.2, 8], '#e8461e'); pen.part(af, 'box', [0, 0.8, 1], [11, 0.4, 2.2], '#ffd23a'); pen.part(af, 'box', [0, 1.2, -3.4], [4, 0.3, 1.4], '#ffd23a'); pen.part(child(af, [0, 0, 4.3], 0, 0, t * 14), 'box', [0, 0, 0], [0.4, 4.4, 0.2], '#5e3c22');
      };
      return me;
    });

    /* The sea: the sun's road down the middle of it, sails, a steamer going
       nowhere fast, the lighthouse, gulls. */
    Rigs.register('mosaic_sea', function (spec) {
      var P = spec.p, me = { at: P, radius: 700 }, SAILS = [];
      for (var i = 0; i < 11; i++) SAILS.push({ x: (hash(i * 3) - 0.5) * 900, z: 40 + hash(i * 5) * 200, v: 1.4 + hash(i) * 2, c: TILES[i % 8], s: 1.3 + hash(i * 7) * 1.4 });
      me.draw = function (pen, t) {
        var k, x, z;
        for (k = 0; k < 46; k++) {
          var row = k / 46, slot = Math.floor(t * 1.4 + hash(k) * 9), ph = (t * 1.4 + hash(k) * 9) % 1;
          z = P[2] + 6 + row * 330; x = P[0] + (hash(slot * 3.3 + k) - 0.5) * (26 + row * 150);
          var s = Math.sin(ph * Math.PI);
          pen.part(frame([x, P[1] + 0.55, z], 0, 1), 'box', [0, 0, 0], [(4 + row * 12) * s, 0.2, 0.8 + row], '#fff2c0', { m: 'neon' });
        }
        for (k = 0; k < SAILS.length; k++) {
          var b = SAILS[k]; x = ((b.x + t * b.v + 450) % 900) - 450;
          var f = child(frame([P[0] + x, P[1] + 0.8, P[2] + b.z], Math.PI / 2, b.s), [0, 0, 0], Math.sin(t * 0.9 + k) * 0.04, 0, Math.sin(t * 0.7 + k) * 0.06);
          pen.part(f, 'box', [0, 0.6, 0], [2.4, 1.4, 8], '#fff4de'); pen.part(f, 'box', [0, 6.4, 0], [0.3, 11, 0.3], '#5e3c22');
          for (var j = 0; j < 4; j++) pen.part(f, 'box', [0.3, 2.6 + j * 2.1, -0.9 + j * 0.42], [0.16, 2.0, 5.6 - j * 1.35], j % 2 ? '#ffffff' : b.c);
        }
        x = ((t * 3.1) % 1100) - 550;
        var S = frame([P[0] - x, P[1] + 1, P[2] + 262], -Math.PI / 2, 1);
        pen.part(S, 'box', [0, 2, 0], [9, 5, 52], '#1c2c4a'); pen.part(S, 'box', [0, 6, -2], [7, 4, 34], '#fff4de'); pen.part(S, 'box', [0, 6.2, -2], [7.2, 1, 32], '#ffd884', { m: 'neon' });
        for (k = 0; k < 2; k++) { pen.part(S, 'cyl', [0, 12, 4 - k * 11], [3.4, 9, 3.4], '#e8461e'); for (j = 0; j < 5; j++) { var q = (t * 0.16 + j / 5 + k * 0.1) % 1; puff(pen, [P[0] - x + q * 44, P[1] + 18 + q * 17, P[2] + 262], q, 14, '#fff0e0', 0.45); } }
        // the lamp goes round: two beams off over the water
        var L = spec.l_p, la = t * 0.5;
        for (k = 0; k < 2; k++) { var e = la + k * Math.PI; pen.rod(L, [L[0] + Math.sin(e) * 130, L[1] - 4, L[2] + Math.cos(e) * 130], 6, '#fff0b0', { a: 0.13, m: 'neon' }, 'box'); }
        for (k = 0; k < 9; k++) {
          var ga = t * 0.17 + k * 0.7, gp = [P[0] + Math.sin(ga) * (60 + k * 9) - 40, P[1] + 58 + Math.sin(t * 0.5 + k) * 6, P[2] - 120 + Math.cos(ga) * 40];
          bird(pen, child(frame(gp, ga + Math.PI / 2, 1), [0, 0, 0], 0, 0, -0.35), t * 0.3 + k, ['#ffffff', '#ffffff', '#ffb02a', '#c8d0dc'], 1.9, k);
        }
      };
      return me;
    });

    /* A balloon of tile, which has no business flying, drifting round the
       park with somebody in the basket waving. */
    Rigs.register('mosaic_aerostat', function (spec) {
      var me = { at: spec.p, radius: 400 };
      me.draw = function (pen, t) {
        var a = t * 0.021 + 0.6, at = [spec.p[0] + Math.sin(a) * 250, spec.p[1] + Math.sin(t * 0.11) * 9, spec.p[2] - 40 + Math.cos(a) * 170], f = frame(at, t * 0.05, 1), k;
        pen.part(f, 'mosaic_cap', [0, 13, 0], [38, 25, 38], '#ffffff', { dec: 'mosaic_candy', dw: 1 }); pen.part(f, 'mosaic_chimney', [0, 1.4, 0], [13, 12, 13], '#ffd23a', { dec: 'mosaic_tile', dw: 1, rx: Math.PI });
        for (k = 0; k < 4; k++) { var b = k * Math.PI / 2 + 0.78; pen.rod(point(f, [Math.sin(b) * 4.4, 0, Math.cos(b) * 4.4]), point(f, [Math.sin(b) * 2.6, -9, Math.cos(b) * 2.6]), 0.2, '#5e3c22', null, 'box'); }
        pen.part(f, 'box', [0, -10.6, 0], [5.4, 3.6, 5.4], '#c8923a', { dec: 'mosaic_bark', dw: 1 }); pen.part(f, 'box', [0, -8.7, 0], [5.9, 0.6, 5.9], '#1560c4');
        if (Math.sin(t * 0.9) > 0.3) pen.part(f, 'cone', [0, -4.4, 0], [1.6, 4 + Math.sin(t * 20), 1.6], '#ffb02a', { m: 'neon' });
        var m = M();
        if (m && pen.away(at) < 330) person(pen, child(f, [0, -12.2, 0], 0, Math.sin(t * 0.4), 0), m.merge(m.idle(t, 1), m.wave(t, -1), { t: t, hat: 'tophat' }), false);
      };
      return me;
    });

    // almond blossom coming down over the top terraces
    Rigs.register('mosaic_blossom', function (spec) {
      var P = spec.pts, me = { at: spec.p, radius: 150 };
      me.draw = function (pen, t) {
        for (var i = 0; i < P.length; i++) {
          if (pen.away(P[i]) > 120) continue;
          for (var k = 0; k < 7; k++) {
            var ph = (t * 0.16 + hash(i * 7 + k)) % 1, a = k * 2.2 + t * 0.4;
            pen.part(frame([P[i][0] + Math.sin(a) * (2 + ph * 4) + ph * 3, P[i][1] + 9 - ph * 9, P[i][2] + Math.cos(a) * (2 + ph * 4) - ph * 5], a * 2, 1), 'box', [0, 0, 0], [0.42, 0.06, 0.32], k % 2 ? '#ffc8d8' : '#ffffff', { rx: t * 2 + k });
          }
        }
      };
      return me;
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro && Intro.kit) {
    var K = Intro.kit;
    Intro.register('br_mosaic', {
      tagline: 'The architect hated straight lines. The dragons are awake.', accent: '#21c2b4',
      cues: [[0.3, 'br_mosaic_smash', 0.8], [2.2, 'br_mosaic_tiles', 0.8], [3.2, 'br_mosaic_purr', 0.8]],
      tagY: 640, tagAt: 3.0,
      setup: function () { return {}; },
      draw: function (ctx) {
        var g = ctx.createLinearGradient(0, 0, 0, K.VH);
        g.addColorStop(0, '#8c86f4'); g.addColorStop(0.7, '#ffc487'); g.addColorStop(1, '#e8461e');
        ctx.fillStyle = g; ctx.fillRect(0, 0, K.VW, K.VH);
      },
      title: function (ctx, t, d, run) {
        ctx.font = 'bold 120px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#fff4de'; ctx.fillText((run.info.name || 'Parc del Drac').toUpperCase(), K.VW / 2, K.VH * 0.42);
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('br_mosaic', {
      camera: [[-40, 26, 44], [0, 6, 0], 46], sky: { top: '#8c86f4', horizon: '#ffc487', sun: [0, 0.44, 0.9], clouds: 0.4, tint: '#ffc08a' },
      build: function (parts, k) {
        k.box([0, -1, 0], [400, 2, 400], '#ffd272', { st: 1 });
        k.box([10, 6, 0], [16, 12, 16], '#e8461e', { st: 1 }); k.box([-2, 4, 0], [14, 1.4, 6], '#f46a9a');
        k.player(-12, 8, 2.4, { y: 0, anim: 'run', time: 0.3 });
      }
    });
  }
})(window);
