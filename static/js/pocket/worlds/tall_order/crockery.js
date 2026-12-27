/* TALL ORDER -- the crockery: the plates, the tower they make, the tray, the
   jelly on top with his paper flag, and every plate that is in the air,
   on the floor or on somebody's head.

   The rules (rules.js) know two numbers, where the feet are and where the
   heart of the stack is.  Everything that makes it look like one heavy, bendy
   thing is here, and none of it changes where the bottom or the top really
   is: the bow and the whip are bends that vanish at both ends, a kink is a
   ripple that runs through, and the chatter is a shiver.

     var T = new TO.Tower(w);          w is the game (see ../tall_order.js)
     T.update(dt, base);               base [x, y, z]: the middle of the tray
     T.draw(g);
     T.point(i)                        where plate i is drawn: [x, y, z, lean]
     T.kink(k)  T.squash(k)            a bump at the bottom; a weight on top
     T.fling(ids, at, ...)             plates that leave it
   A map may draw its own thing in place of a plate (``item`` in its scene). */
(function (global) {
  'use strict';
  var PK = global.PK, TO = PK.TO, X = PK.xf, D = TO.D, TAU = Math.PI * 2;
  var sin = Math.sin, cos = Math.cos, abs = Math.abs, max = Math.max, min = Math.min, exp = Math.exp, PI = Math.PI;
  var clamp = PK.clamp, shade = PK.color.shade, rgb = PK.color.rgb;
  var P = TO.K.pitch;

  // ================================================================= numbers
  /* Figures of our own, drawn fat and round like the rest of the plastic, so
     that they are the same on every phone. */
  var FIG = {
    0: [['e', 64, 64, 26, 40]], 1: [['l', 46, 38, 68, 24, 68, 104]],
    2: [['a', 64, 50, 26, 1.02, 2.12], ['l', 86, 62, 38, 104, 92, 104]], 3: [['a', 62, 45, 21, 1.1, 2.4], ['a', 62, 83, 23, 1.55, 2.9]],
    4: [['l', 76, 104, 76, 24, 34, 80, 96, 80]], 5: [['l', 88, 24, 46, 24, 42, 58], ['a', 62, 78, 26, 1.28, 2.75]],
    6: [['e', 64, 80, 25, 25], ['l', 78, 24, 56, 40, 42, 66]], 7: [['l', 36, 26, 92, 26, 58, 104]], 8: [['e', 64, 45, 20, 20], ['e', 64, 84, 25, 22]],
    9: [['e', 64, 48, 25, 25], ['l', 88, 56, 80, 86, 54, 104]], '+': [['l', 64, 34, 64, 94], ['l', 34, 64, 94, 64]], '-': [['l', 36, 64, 92, 64]]
  };
  function figure(c, ch, ink, wide) {
    c.strokeStyle = ink; c.lineWidth = wide; c.lineCap = c.lineJoin = 'round';
    FIG[ch].forEach(function (p) {
      c.beginPath();
      if (p[0] === 'e') c.ellipse(p[1], p[2], p[3], p[4], 0, 0, TAU);
      else if (p[0] === 'a') c.arc(p[1], p[2], p[3], p[4] * PI, p[5] * PI);
      else { c.moveTo(p[1], p[2]); for (var i = 3; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); }
      c.stroke();
    });
  }
  if (global.Textures && Textures.registerPainter) Object.keys(FIG).forEach(function (ch) {
    Textures.registerPainter('to_ink' + ch, function (c) { figure(c, ch, '#2a2440', 21); });
    Textures.registerPainter('to_gold' + ch, function (c) { figure(c, ch, '#3a2440', 32); figure(c, ch, '#ffd84a', 17); });
    Textures.registerPainter('to_white' + ch, function (c) { figure(c, ch, '#2a2440', 32); figure(c, ch, '#ffffff', 17); });
  });
  /* a number in the world, facing the player: kind 'ink', 'gold' or 'white' */
  TO.number = function (g, m, n, size, kind, a) {
    var t = String(n), w = size * 0.66, x = (t.length - 1) * w / 2;
    for (var i = 0; i < t.length; i++) {
      g.pushXf('box', X.mul(m, X.make(-x + i * w, 0, 0, 0, 0, 0, size, size, 0.02)), WHITE, -(a === undefined ? 1 : a), 0, 0, 1, Textures.decal('to_' + (kind || 'ink') + t.charAt(i)));
    }
  };
  var WHITE = [1, 1, 1];
  var FACE = X.make(0, 0, 0, 0, PI, 0, 1);           // turns a thing that faces +z round to the camera

  // ================================================================== plates
  /* What a plate is made of: a flared foot-to-rim shell and a studded dish.
     An odd one from the cupboard has a picture in it. */
  TO.plateParts = function (c, rim, dec) {
    var out = [{ t: 'pk_cup', p: [0, 0.10, 0], s: [2.26, 0.26, 2.26], c: c }, { t: 'cyl', p: [0, 0.185, 0], s: [1.98, 0.07, 1.98], c: shade(c, 0.22), st: 1 }];
    if (rim) out.push({ t: 'torus', p: [0, 0.23, 0], s: [2.2, 0.34, 2.2], c: rim });
    if (dec) out.push({ t: 'box', p: [0, 0.232, 0], s: [1.5, 1.5, 0.012], r: [-PI / 2, 0, 0], c: '#ffffff', a: -1, dec: dec });
    return out;
  };
  TO.CHINA = ['#ff5a4e', '#ff9330', '#ffd02e', '#8fd04a', '#3fbf86', '#35b8d8', '#4a86f0', '#8a68ea', '#f06ab8', '#fff6ea'];

  // =================================================================== tower
  var MOST = 200;
  function Tower(w) {
    this.w = w; this.S = w.S;
    var g = w.g, self = this;
    this.pf = (w.map.crockery || TO.CHINA).map(function (c) { return g.prefab(TO.plateParts(c)); });
    this.cols = w.map.crockery || TO.CHINA;
    this.odd = {};
    this.tray = g.prefab([{ t: 'cyl', p: [0, 0, 0], s: [2.9, 0.14, 2.9], c: '#c9d2dc', m: 'metal' }, { t: 'torus', p: [0, 0.08, 0], s: [3.0, 0.5, 3.0], c: '#eef3f8', m: 'metal' },
                          { t: 'cyl', p: [0, -0.12, 0], s: [1.2, 0.14, 1.2], c: '#9aa6b4', m: 'metal' }]);
    this.x = new Float32Array(MOST); this.y = new Float32Array(MOST); this.z = new Float32Array(MOST); this.a = new Float32Array(MOST);
    this.fl = new Float32Array(MOST);
    this.n = 0; this.base = [0, 6.3, 0]; this.top = [0, 7, 0, 0];
    this.bow = 0; this.bowV = 0; this.whip = 0; this.whipV = 0; this.was = 0; this.kinks = []; this.press = new PK.Spring(1, 5.2, 0.34); this.pitch = new PK.Spring(0, 2.6, 0.4);
    this.hop = null; this.loft = 0; this.t = 0; this.hidden = false; this.chat = 0;
    this.inn = []; this.out = []; this.loose = []; this.worn = [];
    this.jelly = new Wibble(w);
    void self;
  }
  var B = Tower.prototype;
  /* the look of plate ``id``: a plain colour, or (from 100) one of the cupboard's */
  B.prefab = function (id) {
    if (id < 100) return this.pf[id % this.pf.length];
    if (!this.odd[id]) { var q = TO.oddPlate && TO.oddPlate(id); this.odd[id] = this.w.g.prefab(q ? TO.plateParts(q.c, q.rim, q.dec) : TO.plateParts('#ffffff', '#ffd23a')); }
    return this.odd[id];
  };
  B.colour = function (id) { if (id < 100) return this.cols[id % this.cols.length]; var q = TO.oddPlate && TO.oddPlate(id); return q ? q.c : '#ffffff'; };
  B.point = function (i) { i = clamp(i, 0, max(0, this.n - 1)); return [this.x[i], this.y[i], this.z[i], this.a[i]]; };
  B.kink = function (k) { if (this.kinks.length < 5) this.kinks.push({ at: -1, k: k }); };
  B.squash = function (k) { this.press.kick(-k * 26); };
  B.leap = function (sec) { this.hop = { t: 0, T: sec, h: 1.4 * sec * sec / 0.2 }; };

  B.update = function (dt, base) {
    var S = this.S, n = this.hidden ? 0 : S.n, i, H = max(1.2, P * n), u;
    this.t += dt; this.base = base; this.n = n;
    // the bow and the whip: the middle hangs back when the hand goes, and swings through
    var dv = S.vs - this.was; this.was = S.vs;
    var heavy = min(1, n / 18), f1 = TAU * (3.1 / (1 + n / 26)), f2 = f1 * 2.1, steps = max(1, Math.ceil(dt / 0.008)), h = dt / steps;
    this.bowV -= dv * 0.42 * heavy; this.whipV += dv * 0.24 * heavy;
    for (i = 0; i < steps; i++) {
      this.bowV += (-this.bow * f1 * f1 - 2 * 0.16 * f1 * this.bowV) * h; this.bow += this.bowV * h;
      this.whipV += (-this.whip * f2 * f2 - 2 * 0.2 * f2 * this.whipV) * h; this.whip += this.whipV * h;
    }
    this.bow = clamp(this.bow, -0.5, 0.5); this.whip = clamp(this.whip, -0.3, 0.3);
    for (i = this.kinks.length - 1; i >= 0; i--) { this.kinks[i].at += 30 * dt; if (this.kinks[i].at > n + 6) { this.jelly.flick(this.kinks[i].k); this.kinks.splice(i, 1); } }
    this.press.update(dt); this.pitch.update(dt);
    if (this.hop) { this.hop.t += dt; if (this.hop.t > this.hop.T + 0.13) this.hop = null; }
    // the shiver, from the moment it is past saving itself
    var lean = S.lean(), off = abs(lean - S.up(0)), tip = TO.tipOf(S.n);
    this.chat = PK.approach(this.chat, S.down > 0 || S.air > 0 ? 0 : PK.smoothstep(tip * 0.9, tip * 2.2, off) * min(1, n / 10), 10, dt);
    var x = 0, y = 0.10, a = lean, sag = 0.26 + 0.12 * min(1, n / 40), pz = this.pitch.v, sq = clamp(this.press.v, 0.7, 1.25), gap = P * sq + this.loft, hop = this.hop, up, chat = this.chat * 4 * D, k, d;
    for (i = 0; i < n; i++) {
      u = n > 1 ? i / (n - 1) : 0;
      a = lean * (1 - sag + 2 * sag * u) + this.bow * cos(PI * u) + this.whip * cos(TAU * u);
      for (k = 0; k < this.kinks.length; k++) { d = (i - this.kinks[k].at) / 1.7; if (abs(d) < 3.5) a += this.kinks[k].k * d * exp(0.5 - d * d / 2); }
      up = hop ? hop.h * (1 + 0.9 * u) * sin(PI * min(1, hop.t / (hop.T + 0.12 * u))) : 0;
      this.x[i] = base[0] - x - jit(i) * 0.05; this.y[i] = base[1] + y + up; this.z[i] = base[2] + y * pz + jit(i + 77) * 0.04;
      this.a[i] = a + (chat ? sin(i * 7.3 + this.t * 61) * chat : 0) + jit(i + 31) * 0.012;
      if (this.fl[i] > 0) this.fl[i] = max(0, this.fl[i] - dt * 5);
      x += sin(a) * gap; y += cos(a) * gap;
    }
    up = hop ? hop.h * 1.9 * sin(PI * min(1, hop.t / (hop.T + 0.12))) : 0;
    var top = this.top;
    top[0] = base[0] - x; top[1] = base[1] + y - 0.06 + up; top[2] = base[2] + y * pz; top[3] = a;
    void H;
    this.flights(dt);
    this.tumble(dt);
    this.jelly.update(dt, top);
  };
  function jit(i) { var v = sin(i * 127.1 + 311.7) * 43758.5453; return (v - Math.floor(v)) * 2 - 1; }

  B.draw = function (g) {
    var S = this.S, i, q, item = this.w.scene.item, ids = S.plates, glint = this.w.glint;
    if (!this.trayGone) g.stamp(this.tray, this.base[0], this.base[1], this.base[2], { rz: S.lean() * 0.35 });
    for (i = 0; i < this.n; i++) {
      if (item) { item(g, i, this.x[i], this.y[i], this.z[i], this.a[i], this.n, this.fl[i], ids[i]); continue; }
      OPT.rz = this.a[i]; OPT.flash = this.fl[i]; OPT.yaw = 0; OPT.rx = 0; OPT.s = 1; OPT.glow = 0;
      g.stampXf(this.prefab(ids[i]), X.make(this.x[i], this.y[i], this.z[i], 0, 0, this.a[i], 1), OPT);
    }
    for (i = 0; i < this.inn.length; i++) { q = this.inn[i]; if (q.p) this.one(g, q.id, q.p, q.r, 1, q); }
    for (i = 0; i < this.out.length; i++) { q = this.out[i]; this.one(g, q.id, q.p, q.r, 1, q); }
    for (i = 0; i < this.loose.length; i++) {
      q = this.loose[i];
      if (q.roll) g.stampXf(this.prefab(q.id), X.make(q.p[0], q.p[1], q.p[2], 0, q.h, q.tilt - PI / 2, q.s), null);
      else this.one(g, q.id, q.p, q.r, q.s, q);
    }
    if (glint) glint(g);
    this.jelly.draw(g);
  };
  var OPT = {};
  B.one = function (g, id, p, r, s, q) {
    var it = this.w.scene.single;
    if (it) it(g, id, p, r, s, q); else g.stampXf(this.prefab(id), X.make(p[0], p[1], p[2], r[0], r[1], r[2], s), null);
  };

  // ------------------------------------------------------- to and from a mat
  /* a plate that will land on top in ``wait`` seconds, from ``from`` */
  B.fetch = function (id, from, wait, i) {
    this.inn.push({ id: id, a: from.slice(), wait: wait, t: 0, d: 0.26 + 0.03 * min(4, i), p: null, r: [0, 0, 0] });
  };
  B.landed = function () { this.inn.shift(); var i = min(MOST - 1, this.S.n - 1); this.fl[i] = 0.55; };
  /* the top plate sails off to ``to`` and stays there: done(q) when it lands */
  B.send = function (id, to, dur, done, keep) {
    var a = this.top;
    this.out.push({ id: id, a: [a[0], a[1], a[2]], b: to, t: 0, d: dur, p: [a[0], a[1], a[2]], r: [0, 0, 0], done: done, keep: keep });
  };
  B.flights = function (dt) {
    var i, q, k, top = this.top, e;
    for (i = 0; i < this.inn.length; i++) {
      q = this.inn[i]; q.wait -= dt;
      if (q.wait > q.d) continue;
      k = clamp(1 - q.wait / q.d, 0, 1); e = k * k * (1.6 - 0.6 * k);
      q.p = q.p || [0, 0, 0];
      q.p[0] = q.a[0] + (top[0] - q.a[0]) * k; q.p[2] = q.a[2] + (top[2] - q.a[2]) * k;
      q.p[1] = q.a[1] + (top[1] + 0.1 - q.a[1]) * k + sin(PI * k) * (1.6 + max(0, 3 - (top[1] - q.a[1]) * 0.15));
      q.r[0] = (1 - k) * 2.4; q.r[1] = k * 7; q.r[2] = (1 - e) * 1.2 + top[3] * k;
    }
    for (i = this.out.length - 1; i >= 0; i--) {
      q = this.out[i]; q.t += dt; k = min(1, q.t / q.d);
      if (k >= 1 && q.landed) continue;
      e = PK.ease.inOutSine(k);
      q.p[0] = q.a[0] + (q.b[0] - q.a[0]) * e; q.p[2] = q.a[2] + (q.b[2] - q.a[2]) * e; q.p[1] = q.a[1] + (q.b[1] - q.a[1]) * k * k + sin(PI * k) * 1.5;
      q.r[0] = sin(PI * k) * 0.5; q.r[1] = k * 6; q.r[2] = (1 - k) * top[3];
      if (k >= 1) { q.landed = true; q.r[0] = q.r[2] = 0; if (q.done) q.done(q); if (!q.keep) this.out.splice(i, 1); }
    }
  };
  /* forget plates left on tables behind z */
  B.clear = function (z) { this.out = this.out.filter(function (q) { return q.p[2] > z; }); };

  // ------------------------------------------------------------- on the floor
  /* One plate leaving the stack for good.  o: v (its speed), spin, to (a
     guest whose head it is going to land on) */
  B.drop = function (id, p, v, o) {
    var l = this.loose, w = this.w;
    if (l.length > 60) { var old = l.shift(); w.fx.bricks(old.p, [this.colour(old.id), '#ffffff'], 3, 0.4, { floor: 0, size: 0.7 }); }
    l.push({ id: id, p: [p[0], p[1], p[2]], v: v, r: [0, 0, p[3] || 0], w: o && o.spin || [rnd(-7, 7), rnd(-3, 3), rnd(-7, 7)], t: 0, s: 1, hits: 0, roller: o && o.roll !== undefined ? o.roll : Math.random() < 0.28,
             to: o && o.to || null, life: o && o.life || 3.4, last: o && o.last });
  };
  function rnd(a, b) { return a + Math.random() * (b - a); }
  B.tumble = function (dt) {
    var l = this.loose, i, k, b, w = this.w, fly = w.scene.fallen;
    for (i = l.length - 1; i >= 0; i--) {
      b = l[i]; b.t += dt;
      if (fly && fly(b, dt)) { if (b.gone) l.splice(i, 1); continue; }
      if (b.roll) { this.trundle(b, dt); if (b.s <= 0) l.splice(i, 1); continue; }
      if (b.still) { b.life -= dt; if (b.life < 0.3) b.s = max(0, b.life / 0.3); if (b.life <= 0) l.splice(i, 1); continue; }
      b.v[1] -= 40 * dt;
      for (k = 0; k < 3; k++) { b.p[k] += b.v[k] * dt; b.r[k] += b.w[k] * dt; }
      if (b.to && b.v[1] < 0 && b.p[1] <= b.to.crown()) { if (w.wear) w.wear(b.to, b.id); l.splice(i, 1); continue; }
      var floor = w.floorAt(b.p[0], b.p[2]);
      if (b.p[1] > floor + 0.12 || b.v[1] > 0) continue;
      b.hits++; b.p[1] = floor + 0.12;
      if (b.hits === 1) w.clatter(b);
      if (!b.roller && b.hits === 1 && Math.random() < 0.6) {
        w.fx.bricks([b.p[0], floor + 0.4, b.p[2]], [this.colour(b.id), '#ffffff', shade(this.colour(b.id), 0.3)], 4, 0.6, { floor: floor, size: 0.85, dir: [b.v[0] * 0.35, 0, b.v[2] * 0.35] });
        l.splice(i, 1); continue;
      }
      if (b.roller) { b.roll = Math.hypot(b.v[0], b.v[2]) * 0.8 + 2; b.h = Math.atan2(b.v[0], b.v[2]); b.tilt = 0.5; b.turn = rnd(-1, 1); b.ph = 0; b.floor = floor; continue; }
      b.v[1] *= -0.42; b.v[0] *= 0.66; b.v[2] *= 0.7; b.r[0] = b.r[2] = 0; b.w = [0, rnd(-4, 4), 0];
      if (b.v[1] < 1.6) { b.still = true; b.life = rnd(0.8, 1.7); }
    }
  };
  /* on its rim: rolls, curls round, and spins down like a dropped coin */
  B.trundle = function (b, dt) {
    var w = this.w, slow = b.last ? 0.75 : 1.5;
    b.roll = max(0, b.roll - (1.6 + b.roll * 0.5) * dt * slow); b.tilt = PK.approach(b.tilt, b.roll > 1.2 ? 0.16 : 1.5, b.roll > 1.2 ? 6 : b.last ? 0.75 : 2.2, dt);
    b.turn += PK.sign(b.turn || 1) * dt * 0.6; b.h += b.turn * dt * (b.roll > 1.2 ? 1 : 5 + 9 * b.tilt);
    b.p[0] += sin(b.h) * b.roll * dt; b.p[2] += cos(b.h) * b.roll * dt; b.p[1] = w.floorAt(b.p[0], b.p[2]) + 0.1 + cos(b.tilt) * 1.05;
    if (b.last && b.roll <= 1.2) { b.ph += dt * (6 + 26 * b.tilt * b.tilt); if (b.ph > 1) { b.ph -= 1; w.wub(b.tilt / 1.5); } }
    if (b.tilt > 1.44) { b.life -= dt; if (!b.told) { b.told = 1; if (b.last && w.settled) w.settled(); } }
    if (b.life < (b.last ? -1 : 1.4)) b.s = max(0, b.s - dt * 4);
  };
  B.count = function () { return this.loose.length + this.out.length; };

  // ================================================================== Wibble
  /* A raspberry jelly, and the only gauge there is: he looks the way he is
     about to go.  mood 0 asleep .. 1 awake .. 2 worried .. 3 holding on .. 4
     mouth like a letterbox. */
  function Wibble(w) {
    this.w = w; this.p = [0, 8, 0]; this.lean = new PK.Spring(0, 3.6, 0.22); this.sq = new PK.Spring(1, 4.6, 0.24); this.off = 0; this.offV = 0;
    this.look = [0, 0]; this.calm = 0; this.mood = 1; this.blink = 2; this.spin = 0; this.star = 0; this.t = 0; this.flag = { n: -1, flip: 0, side: 1, c: '#ffffff', turn: 0 }; this.air = null; this.shown = true; this.brag = 0;
    this.flavour(w.flavour || 0);
    this.hatPf = w.hat ? w.g.prefab(w.hat) : null;
  }
  TO.FLAVOURS = [['Raspberry', '#ff3f74'], ['Lime', '#58d63a'], ['Orange', '#ff8a1e'], ['Blueberry', '#4a78ff'], ['Lemon', '#ffd21e'], ['Grape', '#a04af0'], ['Liquorice', '#4a4660'], ['All of them', '#ff3f74']];
  var W = Wibble.prototype;
  W.flavour = function (i) { this.kind = i; var c = TO.FLAVOURS[i][1]; this.c = [rgb(shade(c, -0.12)), rgb(c), rgb(shade(c, 0.2)), rgb(shade(c, 0.5))]; };
  W.pop = function (v) { this.offV += v; };
  W.flick = function (k) { this.offV += 7 + abs(k) * 20; this.lean.kick(k * 60); this.sq.kick(3); };
  W.twirl = function () { this.spin = 1; };
  W.fly = function (p, v, to) { this.air = { p: p.slice(), v: v, t: 0, to: to, r: 0, w: rnd(-9, 9) }; };
  W.update = function (dt, top) {
    var S = this.w.S, a = this.air, i;
    this.t += dt;
    this.offV -= 60 * dt; this.off += this.offV * dt;
    if (this.off < 0) { if (this.offV < -4) this.sq.kick(this.offV * 0.55); this.off = 0; this.offV = max(0, -this.offV * 0.25); if (this.offV < 1.2) this.offV = 0; }
    if (a) {
      a.t += dt; a.v[1] -= 34 * dt; for (i = 0; i < 3; i++) a.p[i] += a.v[i] * dt;
      a.r += a.w * dt;
      var to = a.to ? a.to() : null;
      if (to) { var k = PK.smoothstep(0.25, 0.95, a.t); a.p[0] += (to[0] - a.p[0]) * k * min(1, dt * 14); a.p[2] += (to[2] - a.p[2]) * k * min(1, dt * 14); if (a.v[1] < 0 && a.p[1] <= to[1]) { this.air = null; this.offV = 0; this.sq.kick(-9); this.lean.set(0); if (this.w.plopped) this.w.plopped(); this.held = to; } }
      else if (a.p[1] < 0) { a.p[1] = 0; a.v[1] = abs(a.v[1]) * 0.4; a.v[0] *= 0.5; a.v[2] *= 0.5; }
      this.p = a.p; this.tilt = a.r; this.sq.update(dt); this.mood = 4;
      return;
    }
    // springs of his own: always a beat behind the stack
    this.lean.target = top[3]; this.lean.update(dt); this.sq.update(dt);
    this.tilt = top[3]; this.p[0] = top[0]; this.p[1] = top[1] + this.off; this.p[2] = top[2];
    var deep = S.down > 0 ? 0 : S.deep, way = S.lean() - S.up(0), vigour = min(1, abs(way) / 0.14), mood = deep > 0.85 ? 4 : deep > 0.65 ? 3 : deep > 0.35 ? 2 : 1;
    if (deep < 0.13 && S.air <= 0 && S.t > 1.4) this.calm += dt; else this.calm = 0;
    if (this.calm > 3) mood = 0;
    if (mood !== this.mood) { if (mood === 1 && this.mood === 0) this.sq.kick(2.2); this.mood = mood; }
    this.look[0] = PK.approach(this.look[0], PK.sign(way) * vigour, 9, dt); this.look[1] = PK.approach(this.look[1], -vigour * 0.7, 9, dt);
    this.blink -= dt; if (this.blink < -0.12) this.blink = rnd(1.4, 4.2);
    if (this.spin > 0) this.spin = max(0, this.spin - dt * 1.7);
    this.star = max(0, this.star - dt);
    this.wave(dt);
  };
  /* the flag: how many plates there are, which is what everything is multiplied by */
  W.wave = function (dt) {
    var f = this.flag, S = this.w.S, n = S.mult(), d = S.deep;
    if (n !== f.n) { f.up = n > f.n; f.n = n; f.flip = 1; f.c0 = f.c; }
    f.flip = max(0, f.flip - dt * 9);
    f.c = f.lit > 0 ? '#ffd84a' : S.down > 0 || S.air > 0 ? '#ffffff' : d > 0.8 ? '#ff6a5a' : S.beyond ? '#ffd84a' : '#ffffff';
    if (f.lit > 0) f.lit -= dt;
    // on the side with room
    var q = this.w.g.project(this.p), W0 = this.w.g.cssW, want = f.side;
    if (q.x > W0 * 0.60) want = -1; else if (q.x < W0 * 0.42) want = 1;
    f.side = want; f.turn = PK.approach(f.turn, want, 8, dt);
  };
  W.draw = function (g) {
    if (!this.shown) return;
    var a = this.air, sq = clamp(this.sq.v, 0.55, 1.5), wide = 1 / Math.sqrt(sq), p = this.p, sway = a ? sin(this.t * 13) * 0.25 : clamp(this.lean.v - this.tilt, -0.6, 0.6), turn = this.spin ? PK.ease.inOutCubic(1 - this.spin) * TAU : 0;
    var m = X.make(p[0], p[1], p[2], 0, turn, this.tilt, wide, sq, wide), c = this.c, S = this.w.S, kind = this.kind, T = this.t;
    function hue(i) { return kind === 7 ? rgb(PK.color.hsl(T * 0.12 + i * 0.22, 0.95, 0.62)) : c[i]; }
    // jelly leans in layers: each one a little further along than the last
    function layer(mesh, y, w0, h, w1, col, alpha, st, mat, glow, dec) { g.pushXf(mesh, X.mul(m, X.make(-sway * y * y * 0.75, y, 0, 0, 0, sway * y * 0.9, w0, h, w1)), col, alpha, st, mat, glow, dec); }
    layer('pk_drum', 0.19, 1.86, 0.38, 1.86, hue(0), 0.92, 0, 3, 0.12); layer('pk_dough', 0.58, 1.66, 0.66, 1.66, hue(1), 0.9, 0, 3, 0.12); layer('pk_dome', 1.16, 1.46, 0.98, 1.46, hue(2), 0.9, 0, 3, 0.16);
    layer('pk_ball', 1.72, 0.44, 0.44, 0.44, CHERRY, 1, 0, 1, 0.1); g.pushXf('pk_stick', X.mul(m, X.make(-sway * 2.8 - 0.08, 2.02, 0, 0, 0, sway * 1.6 + 0.35, 0.07, 0.36, 0.07)), STALK, 1, 0, 0, 0);
    this.features(g, m, sway, a);
    if (this.hatPf) g.stampXf(this.hatPf, X.mul(m, X.mul(X.make(-sway * 1.6, 1.52, 0, 0, 0, sway * 1.35, 1), FACE)), null);
    if (!a && !this.noFlag && S.down <= 0) this.pennant(g, p, sway);
  };
  var CHERRY = [0.86, 0.08, 0.16], STALK = [0.30, 0.55, 0.2], EYE = [1, 1, 1], DARK = [0.09, 0.07, 0.13], CHEEK = [1, 0.62, 0.72], TONGUE = [1, 0.45, 0.5], GOLD = [1, 0.83, 0.2];
  W.features = function (g, m, sway, a) {
    var mood = this.star > 0 ? 5 : a ? 4 : this.mood, i, lx = this.look[0], ly = this.look[1], y = 0.93, big = mood === 4 ? 1.28 : mood === 3 ? 1.16 : mood === 2 ? 1.06 : 1, shut = mood === 0 || (this.blink < 0 && mood < 3);
    function put(mesh, x, y0, z, sx, sy, sz, col, rz, mat, glow) { g.pushXf(mesh, X.mul(m, X.make(-x - sway * y0 * y0 * 0.75, y0, -z, 0, 0, rz || 0, sx, sy, sz)), col, 1, 0, mat || 0, glow === undefined ? 0.35 : glow); }
    for (i = -1; i < 2; i += 2) {
      var ex = i * 0.36 + lx * 0.05;
      if (mood === 5) { put('star', ex, y, 0.80, 0.58, 0.58, 0.16, GOLD, this.t * 2 * i, 2); continue; }
      if (shut) { put('arch', ex, y - 0.06, 0.78, 0.40, 0.2, 0.3, DARK, PI); continue; }
      put('pk_ball', ex, y, 0.70, 0.46 * big, 0.54 * big, 0.24, EYE);
      put('pk_ball', ex + lx * 0.10, y + ly * 0.10 - 0.01, 0.79, 0.24 / Math.sqrt(big), 0.30 / Math.sqrt(big), 0.16, DARK);
      put('pk_bead', ex + lx * 0.10 + 0.06, y + ly * 0.10 + 0.08, 0.86, 0.09, 0.10, 0.06, EYE, 0, 0, 0.9);
      if (mood === 2) put('pk_soft', ex, y + 0.36, 0.76, 0.34, 0.07, 0.10, DARK, i * 0.4);
    }
    var my = 0.47, mx = lx * 0.05;
    if (mood === 0) { put('pk_ball', mx, my, 0.82, 0.16, 0.13, 0.1, DARK); var s = PK.mod(this.t * 0.5, 1), r = 0.12 + s * 0.42; g.pushXf('pk_ball', X.mul(m, X.make(-(0.30 + s * 0.35), 0.55 + s * 0.75, -0.95, 0, 0, 0, r, r, r)), EYE, 0.45 * (1 - s * s), 0, 3, 0.3); }
    else if (mood === 1 || mood === 5) { put('arch', mx, my, 0.83, 0.42 + (mood === 5 ? 0.2 : 0), 0.22 + (mood === 5 ? 0.12 : 0), 0.34, DARK, PI); if (mood === 5) for (i = -1; i < 2; i += 2) put('pk_bead', i * 0.62, 0.62, 0.68, 0.24, 0.15, 0.1, CHEEK); }
    else if (mood === 2) put('pk_ball', mx, my, 0.83, 0.20, 0.22, 0.12, DARK);
    else { var open = mood === 4 ? 0.50 + sin(this.t * 24) * 0.03 : 0.30; put('pk_ball', mx, my - 0.02, 0.80, mood === 4 ? 0.62 : 0.44, open, 0.2, DARK); put('pk_ball', mx, my - open * 0.28, 0.87, 0.34, open * 0.34, 0.1, TONGUE); }
    // little hands that hold on to the plate
    if (mood === 3 || mood === 4) for (i = -1; i < 2; i += 2) put('pk_bead', i * 0.98, 0.10 + sin(this.t * 31 + i) * 0.02, 0.42, 0.34, 0.30, 0.42, this.c[1]);
  };
  var STICK = [0.93, 0.80, 0.55];
  W.pennant = function (g, p, sway) {
    var f = this.flag, t = this.t, side = f.turn, u = PK.ease.outBack(1 - f.flip), beat = 1 + f.flip * 0.22 + (f.lit > 0 ? 0.12 : 0), n = f.n, wide = n > 99 ? 2.7 : n > 9 ? 2.1 : 1.6, tall = 1.36;
    var root = [p[0] - side * 0.55, p[1] + 1.15, p[2] - 0.1], tip = [p[0] - side * 1.0 + sway * 0.6, p[1] + 3.2, p[2] - 0.25];
    g.rod(root, tip, 0.11, STICK, null, 'pk_stick');
    var m = X.mul(X.make(tip[0] - side * (0.15 + wide * beat / 2), tip[1] - 0.72, tip[2] - 0.05, (1 - u) * (f.up ? 1.3 : -1.3), sin(t * 5) * 0.10 * side, sin(t * 4.1) * 0.03, beat), FACE);
    g.pushXf('pk_soft', X.mul(m, X.make(0, 0, 0, 0, 0, 0, wide, tall, 0.10)), rgb(f.c), 1, 0, 0, 0.72);
    g.pushXf('pk_soft', X.mul(m, X.make(0, 0, -0.03, 0, 0, 0, wide + 0.2, tall + 0.2, 0.08)), DARK, 1, 0, 0, 0.5);
    TO.number(g, X.mul(m, X.make(0, 0, 0.075, 0, 0, 0, 1)), n, 1.12, 'ink');
  };

  TO.Tower = Tower; TO.Wibble = Wibble;
})(typeof window !== 'undefined' ? window : globalThis);
