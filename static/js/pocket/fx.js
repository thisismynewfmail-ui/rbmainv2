/* POCKET WORLDS -- effects: everything that flies, sparks, drifts or rings.

   It wraps the platform's particles (static/js/engine/particles.js: the same
   soft puffs, stars, flames and confetti the worlds and the Unusual hats
   use) and adds what a block game wants on a phone:

     fx.bricks(p, colours, n, power)   studded bricks that burst out, tumble,
                                       bounce on the floor and shrink away
     fx.ring(p, colour, from, to, sec) a shock ring across the ground
     fx.trail(id, p, colour, width)    a ribbon that follows a thing and fades
     fx.weather(kind, options)         rain, snow, petals, leaves, embers,
                                       dust, fireflies, bubbles, confetti,
                                       sparkle, ash or stars round the camera
     fx.puff / dust / sparks / stars / confetti / hearts / notes / splash
   Plus fx.spawn(...) and fx.burst(kind, p, options) of the original. */
(function (global) {
  'use strict';
  var PK = global.PK;
  var TAU = Math.PI * 2;

  function rnd(a, b) { return a + Math.random() * (b - a); }

  function FX(g) {
    this.g = g;
    this.ps = new Particles(g.gl);
    this.bits = [];
    this.rings = [];
    this.trails = {};
    this.sky = [];
    this.calm = PK.device.calm();
    this.k = 1;                      // how much of everything (quality)
    g.fx = this;
  }
  FX.prototype.spawn = function (o) { this.ps.spawn(o); };
  FX.prototype.burst = function (kind, p, o) { this.ps.burst(kind, p, o); };
  FX.prototype.emitter = function (key, effect, p) { this.ps.setEmitter(key, effect, p); };

  // ------------------------------------------------------------- one-shots
  function spray(self, p, n, o) {
    n = Math.max(1, Math.round(n * self.k));
    for (var i = 0; i < n; i++) {
      var a = Math.random() * TAU, up = rnd(o.up[0], o.up[1]), out = rnd(o.out[0], o.out[1]);
      self.ps.spawn({
        p: [p[0] + rnd(-1, 1) * (o.jitter || 0), p[1] + rnd(-0.5, 0.5) * (o.jitter || 0), p[2] + rnd(-1, 1) * (o.jitter || 0)],
        v: [Math.cos(a) * out + (o.push ? o.push[0] : 0), up + (o.push ? o.push[1] : 0), Math.sin(a) * out + (o.push ? o.push[2] : 0)],
        life: rnd(o.life[0], o.life[1]), size: rnd(o.size[0], o.size[1]), grow: o.grow || 0, gravity: o.gravity || 0,
        spin: (o.spin || 0) * rnd(-1, 1), blend: o.add ? 'add' : 'normal', shape: o.shape, shapes: o.shapes,
        colors: o.pickColour ? [o.colors[i % o.colors.length]] : o.colors, upright: o.upright, wobble: o.wobble
      });
    }
  }
  FX.prototype.puff = function (p, colour, n, size) {
    size = size || 1;
    spray(this, p, n || 6, { up: [0.6, 2.4], out: [0.8, 3 * size], life: [0.35, 0.8], size: [0.35 * size, 0.8 * size], grow: 1.2 * size,
                             gravity: 0.6, shape: 'puff', colors: [colour || '#ffffff', PK.color.shade(colour || '#ffffff', 0.3)], jitter: 0.2 * size });
  };
  FX.prototype.dust = function (p, colour) {
    spray(this, p, 3, { up: [0.2, 1.2], out: [0.4, 1.6], life: [0.25, 0.5], size: [0.2, 0.42], grow: 0.9, gravity: 0.3,
                        shape: 'puff', colors: [colour || '#d8d2c4', '#ffffff'] });
  };
  FX.prototype.sparks = function (p, colour, n, power) {
    power = power || 1;
    spray(this, p, n || 10, { up: [1 * power, 8 * power], out: [2 * power, 8 * power], life: [0.25, 0.6], size: [0.14, 0.32], grow: -0.25,
                              gravity: -18, spin: 8, add: true, shape: 'spark', colors: ['#ffffff', colour || '#ffd95e'] });
  };
  FX.prototype.stars = function (p, colour, n, power) {
    power = power || 1;
    spray(this, p, n || 10, { up: [2 * power, 7 * power], out: [1.5 * power, 5 * power], life: [0.45, 0.95], size: [0.24, 0.55], grow: -0.25,
                              gravity: -9, spin: 5, add: true, shape: 'star', colors: ['#ffffff', colour || '#ffd95e'] });
  };
  FX.prototype.confetti = function (p, n, power, colours) {
    power = power || 1;
    spray(this, p, n || 30, { up: [5 * power, 15 * power], out: [2 * power, 8 * power], life: [1.1, 2.2], size: [0.2, 0.42], gravity: -11, spin: 9,
                              shapes: ['confetti', 'confetti', 'streamer'], pickColour: true, jitter: 0.6,
                              colors: colours || ['#ff3b4e', '#ffd36a', '#3cc8ff', '#7dff9a', '#ff5ad1', '#ffffff'] });
  };
  FX.prototype.hearts = function (p, n, colour) {
    spray(this, p, n || 6, { up: [1.5, 3.4], out: [0.3, 1.4], life: [0.7, 1.3], size: [0.3, 0.6], gravity: 0.6, shape: 'pet_heart',
                             upright: true, colors: [colour || '#ff5a8a', '#ff9ac0'] });
  };
  FX.prototype.notes = function (p, n, colour) {
    spray(this, p, n || 4, { up: [1.8, 3.6], out: [0.4, 1.6], life: [0.8, 1.4], size: [0.35, 0.65], gravity: 0.2, shapes: PK.FX.NOTES,
                             upright: true, colors: [colour || '#ffffff', colour || '#ffe08a'] });
  };
  FX.prototype.splash = function (p, colour, power) {
    power = power || 1;
    spray(this, p, 14, { up: [3 * power, 9 * power], out: [1.5 * power, 4.5 * power], life: [0.4, 0.8], size: [0.2, 0.45], grow: -0.1, gravity: -20,
                         shape: 'puff', colors: ['#ffffff', colour || '#7ac8f0'] });
    this.ring(p, colour || '#d8f2ff', 0.4 * power, 3.4 * power, 0.55);
  };
  FX.prototype.flash = function (p, colour, size) {
    this.ps.spawn({ p: p, v: [0, 0, 0], life: 0.22, size: size || 2.4, grow: (size || 2.4) * 3, gravity: 0, blend: 'add', shape: 'puff',
                    colors: ['#ffffff', colour || '#ffe08a'] });
  };
  FX.NOTES = ['note'];

  // ---------------------------------------------------------------- bricks
  /* ``o``: floor (the height they bounce on; none by default), size, dir (a
     push), up (how high), spread, life, kind ('box', or any part) */
  FX.prototype.bricks = function (p, colours, n, power, o) {
    o = o || {};
    power = power === undefined ? 1 : power;
    n = Math.max(1, Math.round((n || 12) * this.k));
    if (typeof colours === 'string') colours = [colours];
    if (this.bits.length > 260) this.bits.splice(0, this.bits.length - 260 + n);
    for (var i = 0; i < n; i++) {
      var a = Math.random() * TAU, out = rnd(2, 9) * power * (o.spread || 1), s = rnd(0.22, 0.62) * (o.size || 1);
      this.bits.push({
        p: [p[0] + rnd(-0.6, 0.6), p[1] + rnd(-0.4, 0.6), p[2] + rnd(-0.6, 0.6)],
        v: [Math.cos(a) * out + (o.dir ? o.dir[0] : 0), rnd(4, 13) * power * (o.up || 1) + (o.dir ? o.dir[1] : 0), Math.sin(a) * out + (o.dir ? o.dir[2] : 0)],
        r: [rnd(0, 6), rnd(0, 6), rnd(0, 6)], w: [rnd(-9, 9), rnd(-9, 9), rnd(-9, 9)],
        s: [s, s * rnd(0.5, 1), s * rnd(0.7, 1.5)], c: PK.color.rgb(colours[i % colours.length]), t: rnd(0.9, 1.6) * (o.life || 1), life: 0,
        floor: o.floor, kind: o.kind || 'box', g: o.gravity || -30, glow: o.glow || 0
      });
    }
  };

  // ----------------------------------------------------------------- rings
  FX.prototype.ring = function (p, colour, from, to, sec, o) {
    this.rings.push({ p: p.slice(), c: PK.color.rgb(colour || '#ffffff'), a: from || 0.5, b: to || 5, t: 0, d: sec || 0.5,
                      rx: o && o.rx || 0, rz: o && o.rz || 0, w: o && o.w || 1 });
  };

  // ---------------------------------------------------------------- trails
  FX.prototype.trail = function (id, p, colour, width, life, o) {
    var t = this.trails[id];
    if (!t) t = this.trails[id] = { pts: [], ages: [], c: colour, w: width || 0.5, life: life || 0.35, o: o || {} };
    t.c = colour || t.c; t.w = width || t.w; t.life = life || t.life;
    var last = t.pts[t.pts.length - 1];
    if (last && PK.v3.dist(last, p) < 0.06) { t.ages[t.ages.length - 1] = 0; return; }
    t.pts.push(p.slice()); t.ages.push(0);
    if (t.pts.length > 40) { t.pts.shift(); t.ages.shift(); }
  };
  FX.prototype.cutTrail = function (id) { delete this.trails[id]; };

  // --------------------------------------------------------------- weather
  /* Falls (or drifts, or rises) in a box round the camera's view and wraps,
     so a little goes a long way and it never runs out. */
  var WEATHER = {
    rain: { n: 130, v: [-1.5, -46, 0], size: [0.03, 0.9], c: ['#bcd8ee'], a: 0.42, box: true, streak: 1 },
    snow: { n: 120, v: [0.6, -3.4, 0], size: [0.10, 0.22], c: ['#ffffff'], a: 0.95, sway: 1.2 },
    petals: { n: 60, v: [1.6, -2.2, 0], size: [0.18, 0.3], c: ['#ffc2d8', '#ffe1ec', '#ff9fc4'], a: 1, sway: 1.6, flat: 1, turn: 2 },
    leaves: { n: 46, v: [2.4, -2.6, 0], size: [0.24, 0.42], c: ['#d8802a', '#c8501e', '#e0b03a', '#8a9a3a'], a: 1, sway: 1.8, flat: 1, turn: 3 },
    paper: { n: 40, v: [1.2, -2.0, 0], size: [0.26, 0.46], c: ['#fdf6e3', '#f2e7c9', '#ffffff'], a: 1, sway: 2.2, flat: 1, turn: 2.4 },
    embers: { n: 70, v: [0.6, 3.4, 0], size: [0.06, 0.16], c: ['#ffb347', '#ff6b1a', '#ffe08a'], a: 1, sway: 1.4, glow: 1 },
    ash: { n: 70, v: [0.5, -1.3, 0], size: [0.07, 0.17], c: ['#5a5a62', '#8a8a92'], a: 0.9, sway: 1.1 },
    dust: { n: 50, v: [0.7, 0.12, 0], size: [0.05, 0.11], c: ['#fff1cf'], a: 0.55, sway: 0.7 },
    fireflies: { n: 34, v: [0.2, 0.15, 0.1], size: [0.10, 0.18], c: ['#e6ff7a', '#fff2a0'], a: 1, sway: 2.4, glow: 1, blink: 1 },
    bubbles: { n: 46, v: [0.1, 2.6, 0], size: [0.12, 0.42], c: ['#d8f6ff'], a: 0.4, sway: 0.9, kind: 'sph' },
    sparkle: { n: 44, v: [0.1, -0.7, 0], size: [0.08, 0.16], c: ['#ffffff', '#ffe9a8', '#c8f0ff'], a: 1, sway: 0.8, glow: 1, blink: 1 },
    confetti: { n: 80, v: [0.4, -4.6, 0], size: [0.18, 0.32], c: ['#ff3b4e', '#ffd36a', '#3cc8ff', '#7dff9a', '#ff5ad1'], a: 1, sway: 1.8, flat: 1, turn: 6 },
    stars: { n: 60, v: [0, 0, 0], size: [0.10, 0.2], c: ['#ffffff', '#bcd4ff'], a: 1, sway: 0.1, glow: 1, blink: 1 }
  };
  FX.WEATHER = WEATHER;
  FX.prototype.weather = function (kind, o) {
    if (!kind || kind === 'none') { this.sky = []; return null; }
    var W = WEATHER[kind];
    if (!W) return null;
    o = o || {};
    var n = Math.round(W.n * (o.density === undefined ? 1 : o.density) * this.k * (this.calm ? 0.4 : 1));
    var w = { kind: kind, W: W, wind: o.wind || [0, 0, 0], reach: o.reach || 26, high: o.high || 22, a: o.a === undefined ? W.a : o.a, bits: [],
              c: (o.colors || W.c).map(PK.color.rgb), speed: o.speed || 1 };
    for (var i = 0; i < n; i++) {
      w.bits.push({ x: Math.random(), y: Math.random(), z: Math.random(), s: rnd(W.size[0], W.size[1]) * (o.size || 1), k: Math.random(), c: i % w.c.length });
    }
    if (!o.also) this.sky = [];
    this.sky.push(w);
    return w;
  };

  // ------------------------------------------------------------- the clock
  FX.prototype.update = function (dt) {
    var i, b;
    this.ps.update(dt);
    for (i = this.bits.length - 1; i >= 0; i--) {
      b = this.bits[i];
      b.life += dt;
      if (b.life >= b.t) { this.bits[i] = this.bits[this.bits.length - 1]; this.bits.pop(); continue; }
      b.v[1] += b.g * dt;
      for (var k = 0; k < 3; k++) { b.p[k] += b.v[k] * dt; b.r[k] += b.w[k] * dt; }
      if (b.floor !== undefined && b.p[1] < b.floor + b.s[1] * 0.4 && b.v[1] < 0) {
        b.p[1] = b.floor + b.s[1] * 0.4;
        b.v[1] *= -0.42; b.v[0] *= 0.7; b.v[2] *= 0.7;
        b.w[0] *= 0.5; b.w[1] *= 0.6; b.w[2] *= 0.5;
        if (b.v[1] < 1.2) { b.v[1] = 0; b.w[0] = b.w[2] = 0; }
      }
    }
    for (i = this.rings.length - 1; i >= 0; i--) {
      this.rings[i].t += dt;
      if (this.rings[i].t >= this.rings[i].d) this.rings.splice(i, 1);
    }
    for (var id in this.trails) {
      var t = this.trails[id];
      for (i = 0; i < t.ages.length; i++) t.ages[i] += dt;
      while (t.ages.length && t.ages[0] > t.life) { t.ages.shift(); t.pts.shift(); }
      if (!t.pts.length) delete this.trails[id];
    }
  };

  /* what goes in with the solid things; the particles themselves are drawn
     by the renderer at the end (``draw``) */
  FX.prototype.solids = function (g) {
    var i, b, X = PK.xf;
    for (i = 0; i < this.bits.length; i++) {
      b = this.bits[i];
      var k = Math.min(1, (b.t - b.life) / 0.35);
      g.pushXf(b.kind, X.make(b.p[0], b.p[1], b.p[2], b.r[0], b.r[1], b.r[2], b.s[0] * k, b.s[1] * k, b.s[2] * k), b.c, 1, 1, 0, b.glow);
    }
    for (i = 0; i < this.rings.length; i++) {
      var r = this.rings[i], u = r.t / r.d, e = 1 - Math.pow(1 - u, 3), R = (r.a + (r.b - r.a) * e) * 2.2;
      g.pushXf('torus', X.make(r.p[0], r.p[1], r.p[2], r.rx, 0, r.rz, R, R * 0.16 * (1 - u) * r.w + 0.05, R), r.c, Math.max(0.01, 0.75 * (1 - u)), 0, 2, 0);
    }
    for (var id in this.trails) {
      var t = this.trails[id];
      if (t.pts.length > 1) g.ribbon(t.pts, t.w, t.c, { a: t.o.a === undefined ? 0.75 : t.o.a, add: t.o.add, taper: true, up: t.o.up });
    }
    var eye = g.eye, f = g.forward;
    for (i = 0; i < this.sky.length; i++) {
      var w = this.sky[i], W = w.W, T = g.time * w.speed, R2 = w.reach, H = w.high;
      // a box ahead of the eye
      var cx = eye[0] + f[0] * R2 * 0.72, cy = eye[1] + f[1] * R2 * 0.72, cz = eye[2] + f[2] * R2 * 0.72;
      for (var n = 0; n < w.bits.length; n++) {
        b = w.bits[n];
        var sp = 0.7 + b.k * 0.6;
        var x = b.x * R2 * 2 + (W.v[0] + w.wind[0]) * T * sp + Math.sin(T * (0.6 + b.k) + b.k * 40) * (W.sway || 0);
        var y = b.y * H * 2 + (W.v[1] + w.wind[1]) * T * sp;
        var z = b.z * R2 * 2 + (W.v[2] + w.wind[2]) * T * sp + Math.cos(T * (0.5 + b.k) + b.k * 70) * (W.sway || 0);
        x = cx + PK.mod(x - cx, R2 * 2) - R2; y = cy + PK.mod(y - cy, H * 2) - H; z = cz + PK.mod(z - cz, R2 * 2) - R2;
        var a = w.a, s = b.s;
        if (W.blink) { var bl = 0.5 + 0.5 * Math.sin(T * (1.4 + b.k * 2) + b.k * 90); a *= bl; if (a < 0.06) continue; }
        if (W.streak) {
          g.pushXf('box', X.make(x, y, z, 0, 0, -(W.v[0] + w.wind[0]) / W.v[1], 0.045, 1.5, 0.045), w.c[b.c], a, 0, 0, 0.6);
        } else if (W.flat) {
          g.pushXf('box', X.make(x, y, z, T * W.turn * sp + b.k * 9, b.k * 30, T * W.turn * 0.6 + b.k * 5, s, s * 0.14, s * 0.7), w.c[b.c], a, 0, 0, 0.15);
        } else g.pushXf(W.kind || 'box', X.make(x, y, z, b.k * 9 + T * 0.4, b.k * 20, 0, s, s, s), w.c[b.c], a, 0, W.glow ? 2 : 0, W.glow ? 0.6 : 0.15);
      }
    }
  };
  FX.prototype.draw = function (g) { this.ps.draw(g); };
  FX.prototype.clear = function () {
    this.bits.length = 0; this.rings.length = 0; this.trails = {}; this.sky = [];
    this.ps.count = 0; this.ps.emitters = {};
  };

  PK.FX = FX;
})(typeof window !== 'undefined' ? window : globalThis);
