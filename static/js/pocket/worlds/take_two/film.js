/* TAKE TWO! -- a film: one scene and the takes that were shot in it.

   Everything that counts happens in here and nothing is drawn.  A take is a
   few numbers,

     {a: 47.5,  p: 0.8,  t: 1.25,  taps: [0.9],  hold: 0.6}
      degrees   pull     its cue   taps, in      how long the last one was
                0..1     (sec)     sec after     held (the umbrella)

   and a film is what comes of a scene and a list of them, always the same,
   on every phone.  So nothing in this file, in tricks.js, in sets.js or in a
   scene's build() may use Math.random, Math.sin, cos, pow or a clock: TT.sin
   and TT.cos are there, f.t is the time.

     var f = new TT.Film(scene, map);
     f.roll(takes);                 load the set, wind to frame one
     f.step();                      1/120 s
     var k = f.fire(take);          one more leaves the sling now
     f.press(k);  f.lift(k);        its stunt; and letting go again
     f.still()                      has everything come to rest?
     f.shoot(takes)                 all of it at once, to the end

   Building a set (what build(f) has to work with; units are studs, y is up,
   the floor is y = 0, a thing is placed by its middle):

     f.put(mat, x, y, w, h, o)      a box      f.ball(mat, x, y, r, o)
     f.pile(mat, x, y, w, h, n, o)  n of them standing on y
     f.tower(x, y, n, o)            storeys of two legs and a plank
     f.wall(x, y, w, h, o)          scenery: never moves
     f.slab(x0, x1, y, o)           scenery to walk on: its top is y
     f.kin(mat, x, y, w, h, o)      moved by f.tween() and nothing else
     f.button(id, x, y, w, h, fn, o)   f.bell(id, x, y, r, o)
     f.zone(id, x0, y0, x1, y1)     a place somebody can get to
     f.nooger(x, y)                 the golden one
     f.tween(b, {dx, dy, da, pivot: [x, y], dur, p, then})
     f.after(sec, fn)   f.every(fn(f, dt))   f.shock(x, y, reach, shove, by)
     f.emit(type, id, by, x, y, points)
     f.gauge(name, fn(f))           a number the pictures want kept per frame
   o: id (how shots and pictures know it), type 0 to stay put till broken,
      m (weight), brk (0 never), cost, fr, re, a, data
   materials: card foam crate balsa glass plaster steel rubber set mat       */
(function (global) {
  'use strict';
  var PK = global.PK;
  var TT = PK.TT = PK.TT || {};
  var sin = TT.sin, cos = TT.cos;

  var C = TT.C = {
    G: 40, VMIN: 24, VMAX: 60, HZ: 120, DT: 1 / 120,
    YOU: { w: 2.2, h: 5.0, m: 10, fr: 0.5, re: 0.18 },
    CANS: 5, TAIL: 0.7, MAXT: 14, CAP: 4.8, BUSYCAP: 9,
    TAP0: 12, TAPLATE: 18,                         // a stunt: from a tenth of a second out, to a little after landing
    CHAIN_GAP: 0.7, CHAIN: [0, 6, 14, 24, 36],     // how long a chain must be for x1 .. x5
    PTS: { knock: 25, smash: 50, ring: 75, five: 100, air: 25, stunt: 50, splash: 75, gag: 150, drop: 75 },
    SHOT: [500, 500, 2000], CAMERA: 0.5, BUDGET: 400
  };
  /* d: weight of a square stud, fr: grip, re: bounce, brk: the power that
     breaks it (the speed of an ordinary you), cost: what that takes off the
     one who did it, pts */
  var MAT = TT.MAT = {
    card: { d: 0.08, fr: 0.65, re: 0.05 },
    foam: { d: 0.18, fr: 0.60, re: 0.10 },
    crate: { d: 0.20, fr: 0.60, re: 0.05, brk: 16, cost: 6, pts: 50 },
    balsa: { d: 0.07, fr: 0.55, re: 0.05, brk: 14, cost: 5, pts: 50 },
    glass: { d: 0.10, fr: 0.30, re: 0.05, brk: 6, cost: 2.5, pts: 35 },
    plaster: { d: 0.25, fr: 0.70, re: 0.02, brk: 34, cost: 15, pts: 120 },
    steel: { d: 0.60, fr: 0.50, re: 0.10 },
    rubber: { d: 0.12, fr: 0.70, re: 0.85 },
    set: { d: 1.0, fr: 0.70, re: 0.05 },
    mat: { d: 1.0, fr: 1.0, re: 0.0 }
  };

  function mix(a, b) { for (var k in b) a[k] = b[k]; return a; }
  TT.mix = mix;
  function capsule(s) {
    var w = C.YOU.w / 2 * s, h = C.YOU.h / 2 * s, k = 0.7 * s, q = 0.9 * s;
    return [-w + k, -h, w - k, -h, w, -h + q, w, h - q, w - k, h, -w + k, h, -w, h - q, -w, -h + q];
  }
  /* a take written the short way */
  TT.take = function (a, p, t, taps, hold) {
    return { a: a, p: p, t: t || 0, taps: taps === undefined || taps === null ? [] : (taps.length === undefined ? [taps] : taps), hold: hold === undefined ? 1.6 : hold };
  };
  function steps(sec) { return Math.round(sec * 120); }
  /* taps count from the step they fall in, or the next */
  function tapSteps(sec) { return Math.ceil(sec * 120 - 0.07); }

  function Film(scene, map, o) {
    this.scene = scene; this.map = map || {}; this.o = o || {};
    this.kind = this.o.stunt || this.map.stunt || 'slam';
    this.onEvent = null; this.onBang = null; this.onLaunch = null; this.onStunt = null;
  }
  var F = Film.prototype;

  // =============================================================== the set
  F.reset = function () {
    TT.resetIds();
    var self = this, s = this.scene;
    this.w = new TT.World({ gy: -C.G });
    this.i = 0; this.t = 0; this.ev = []; this.yous = []; this.ids = {}; this.zones = {};
    this.tweens = []; this.timers = []; this.jobs = []; this.hits = {}; this.who = {}; this.flags = {}; this.gauges = {};
    this.pairOff = {}; this.thumb = null; this.quiet = 0; this.busyAt = -999; this.lastCue = 0; this.maxAir = 0; this.bangs = [];
    // what a scene's own trick may hang on to
    this.early = this.after_ = this.pairing = this.each = this.onTap = this.busy = this.arcAt = null;
    this.marks = 0;
    this.w.pre = function (A, B, M, vn, fresh) { return self.meet(A, B, M, vn, fresh); };
    this.w.filter = function (A, B) { return self.mayTouch(A, B); };
    this.sling = mix({ x: -11, y: 5, dir: 1 }, s.sling || {});
    if (!s.nofloor) this.w.add({ type: 0, x: 0, y: -2, wd: 90, h: 4, fr: 0.8, mat: 'set', tag: 'floor' });
    if (!s.nonet) {
      this.w.add({ type: 0, x: 15.8, y: 30, wd: 1.6, h: 64, fr: 0.25, re: 0.12, mat: 'set', tag: 'floor' });
      this.w.add({ type: 0, x: -15.8, y: 30, wd: 1.6, h: 64, fr: 0.25, re: 0.12, mat: 'set', tag: 'floor' });
    }
    s.build(this);
    if (!s.nobits) this.bits();
    this.things = this.w.bodies.slice();           // a thing's number, less one, is its place in this list
    this.things.forEach(function (b) {
      if (b.type === 1 && !b.data.awake) b.sleep = true;
      b.data.x0 = b.x; b.data.y0 = b.y; b.data.a0 = b.a;
    });
    this.home = {};
    for (var k in this.ids) this.home[k] = [this.ids[k].x, this.ids[k].y];
    return this;
  };
  /* the small stuff -- cups, hats, tins -- on every ledge and along the
     floor, so that something always flies */
  F.bits = function () {
    var B = this.w.bodies, sling = this.sling, zones = this.zones, self = this;
    var loose = B.filter(function (b) { return b.type === 1 || b.data.cell; }).length, want = Math.min(16, 26 - loose);
    if (want <= 0) return;
    var tops = [], spots = [], free = [], SZ = [[0.9, 1.5], [1.3, 1.0], [1.1, 1.1]];
    if (!this.scene.nofloor) tops.push([-8.5, 14.4, 0]);
    B.forEach(function (b) {
      if (b.type === 0 && b.mat === 'set' && b.tag !== 'floor' && b.tag !== 'bells' && !b.a && b.data.wd >= 3 && b.data.hh <= 1.6 && b.y > 2)
        tops.push([b.x - b.data.wd / 2, Math.min(14.6, b.x + b.data.wd / 2), b.y + b.data.hh / 2]);
    });
    tops.forEach(function (t, k) { for (var x = t[0] + 0.9, i = 0; x < t[1] - 0.7; x += 1.7, i++) spots.push([x, t[2], (i + k) % 3]); });
    spots.forEach(function (q) {
      var w = SZ[q[2]][0], h = SZ[q[2]][1], x0 = q[0] - w / 2 - 0.12, x1 = q[0] + w / 2 + 0.12, y0 = q[1] + 0.05, y1 = q[1] + h + 0.1, i, b;
      if (Math.abs(q[0] - sling.x) < 2.6 && q[1] < sling.y + 2) return;
      for (i = 0; i < B.length; i++) {
        b = B[i];
        if (b.x1 > x0 && b.x0 < x1 && b.y1 > y0 && b.y0 < y1) return;
        if (b.mat === 'mat' && b.x0 < x1 && b.x1 > x0 && b.y1 > q[1] - 0.6 && b.y1 < q[1] + 0.6) return;
      }
      for (var k in zones) {
        var z = zones[k];
        if (z.keep !== false && (k.indexOf('door_') === 0 || k.indexOf('bed') === 0 || k === 'out' || k === 'hide' || k === 'nest') && x1 > z.x0 && x0 < z.x1 && y1 > z.y0 && y0 < z.y1) return;
      }
      free.push(q);
    });
    var step = Math.max(1, free.length / want);
    for (var i = 0; i < free.length; i += step) {
      var q = free[Math.floor(i)], z = SZ[q[2]], o = { m: 0.3, id: 'bit', data: { pts: 10, bit: true, kind: q[2] } };
      if (q[2] === 2) self.ball('foam', q[0], q[1] + 0.55, 0.55, o); else self.put('foam', q[0], q[1] + z[1] / 2, z[0], z[1], o);
    }
    delete this.ids.bit;
  };
  F.put = function (mat, x, y, wd, h, o) {
    o = o || {};
    var m = MAT[mat], b = this.w.add(mix({ x: x, y: y, wd: wd, h: h, d: m.d, fr: m.fr, re: m.re, mat: mat }, o));
    b.data = mix({}, o.data || {});
    if (o.id) { this.ids[o.id] = b; b.tag = o.id; }
    if (o.awake) b.data.awake = true;
    b.data.wd = wd; b.data.hh = h; b.data.norot = o.norot;
    if (o.norot) b.setType(b.type);
    b.brk = (o.brk !== undefined ? o.brk : m.brk) || 0;
    b.cost = (o.cost !== undefined ? o.cost : m.cost) || 0;
    return b;
  };
  F.ball = function (mat, x, y, r, o) { return this.put(mat, x, y, 2 * r, 2 * r, mix({ r: r }, o || {})); };
  F.wall = function (x, y, wd, h, o) { return this.put('set', x, y, wd, h, mix({ type: 0 }, o || {})); };
  F.slab = function (x0, x1, y, o) { return this.wall((x0 + x1) / 2, y - 0.5, x1 - x0, 1, o); };
  F.kin = function (mat, x, y, wd, h, o) { return this.put(mat, x, y, wd, h, mix({ type: 2 }, o || {})); };
  F.tower = function (x, y, n, o) {
    o = o || {};
    var W = o.w || 6, H = o.h || 4, m = o.mat || 'foam', L = o.leg || 1;
    for (var i = 0; i < n; i++) {
      this.put(m, x - W / 2 + L / 2 + 0.3, y + (H - 1) / 2, L, H - 1);
      this.put(m, x + W / 2 - L / 2 - 0.3, y + (H - 1) / 2, L, H - 1);
      this.put(m, x, y + H - 0.5, W, 1);
      y += H;
    }
    return y;
  };
  F.pile = function (mat, x, y, wd, h, n, o) { var b; for (var i = 0; i < n; i++) b = this.put(mat, x, y + h / 2 + i * h, wd, h, o); return b; };
  F.nooger = function (x, y, o) {
    var b = this.ball('steel', x, y, 1.1, mix({ type: 0, id: 'nooger' }, o || {}));
    b.data.hit = function (f, Y) { if (!f.flags.nooger) { f.flags.nooger = 1; f.emit('found', 'nooger', Y.data.you, x, y, 0); } return false; };
    b.data.thin = true;                            // it is there to be touched, not to be bumped into
    return b;
  };
  F.zone = function (id, x0, y0, x1, y1) { this.zones[id] = { x0: x0, y0: y0, x1: x1, y1: y1, id: id }; };
  F.button = function (id, x, y, wd, h, fn, o) {
    var b = this.put('steel', x, y, wd, h, mix({ type: 0, id: id }, o || {}));
    b.data.button = fn || function () {};
    return b;
  };
  F.bell = function (id, x, y, r, o) { var b = this.ball('steel', x, y, r || 1.4, mix({ type: 0, id: id, re: 0.3 }, o || {})); b.data.bell = true; return b; };
  /* p: 1 steady, 2 gathering speed, 2.5 falling over */
  F.tween = function (b, o) { this.tweens.push(mix({ b: b, t0: this.t, x0: b.x, y0: b.y, a0: b.a, dx: 0, dy: 0, da: 0, dur: 0.5, p: 2 }, o)); };
  F.after = function (s, fn) { this.timers.push({ t: this.t + s, fn: fn }); };
  F.every = function (fn) { this.jobs.push(fn); };
  F.gauge = function (name, fn) { this.gauges[name] = fn; };

  // ================================================================ events
  F.emit = function (type, id, by, x, y, pts, b) {
    var e = { t: this.t, type: type, id: id, by: by === undefined ? -1 : by, x: x, y: y, pts: pts === undefined ? (C.PTS[type] || 0) : pts, b: b || null };
    var k = type + ':' + (id || '_');
    this.ev.push(e);
    if (!this.hits[k]) { this.hits[k] = []; this.who[k] = []; }
    this.hits[k].push(this.t); this.who[k].push(e.by);
    if (this.onEvent) this.onEvent(e);
    return e;
  };
  /* a knock: for the ears and the camera, not for the score */
  function bang(f, A, B, M, vn, ya, yb) {
    var O = ya ? B : A, e = { t: f.t, type: 'bang', id: O.tag, mat: O.mat, v: vn, x: M.px[0], y: M.py[0], nx: ya ? M.nx : -M.nx, ny: ya ? M.ny : -M.ny,
                              you: ya ? A.data.you : (yb ? B.data.you : -1), m: Math.min(ya ? 10 : A.m || 30, yb ? 10 : B.m || 30), b: O };
    f.bangs.push(e);
    if (f.onBang) f.onBang(e);
  }
  F.isYou = function (b) { return b.data && b.data.you !== undefined; };
  F.mayTouch = function (A, B) {
    if (A.data.nc === B || B.data.nc === A) return false;
    if (A.data.ghost || B.data.ghost) return false;
    if (this.isYou(A) && this.isYou(B) && this.pairOff[A.data.you * 16 + B.data.you]) return false;
    if (A.data.grp && A.data.grp === B.data.grp) return false;
    if (this.pairing && this.pairing(A, B) === false) return false;
    return true;
  };
  /* two things are about to touch at speed vn: who breaks, what rings, who
     has landed.  false lets them pass through each other this step */
  F.meet = function (A, B, M, vn, fresh) {
    var k, P, H, O, r;
    if (this.early) { r = this.early(A, B, M, vn, fresh); if (r !== undefined) return r; }
    if (vn > 2) {
      for (k = 0; k < 2; k++) {
        P = k ? A : B; H = k ? B : A;
        if (!P.brk || P.dead) continue;
        var hm = H.type === 0 ? 0 : (H.type === 2 ? 30 : H.m), pw = vn * Math.min(3, hm / 10);
        if (H.data.drill > this.t) pw *= 3;
        if (H.type === 0 && P.type === 1) pw = vn * 0.55 * Math.min(1, P.m / 1.5 + 0.4);     // it fell
        if (pw < P.brk) continue;
        this.smash(P, H);
        if (H.type === 1 && !(H.data.drill > this.t)) {
          var dv = Math.min(vn * 0.8, P.cost * 10 / H.m), q = k ? 1 : -1;
          H.vx += q * M.nx * dv; H.vy += q * M.ny * dv; H.wake();
        }
        return false;
      }
    }
    var ya = this.isYou(A), yb = this.isYou(B);
    if (A.data.thin || B.data.thin) { if (ya || yb) (A.data.thin ? A : B).data.hit(this, ya ? A : B); return false; }
    if (fresh && vn > 3) bang(this, A, B, M, vn, ya, yb);
    if (ya || yb) {
      var Y = ya ? A : B, D = Y.data, both = ya && yb && A.data.fly && B.data.fly;
      O = ya ? B : A;
      if (D.fly && vn > 1.5) {
        D.fly = false; D.land = this.t; D.landI = this.i;
        var up = this.t - D.t0;
        if (up > 0.75) this.emit('air', '', D.you, Y.x, Y.y, Math.min(200, Math.floor((up - 0.75) / 0.25) * C.PTS.air));
      }
      if (O.data.button && vn > 3 && (!O.data.next || this.t > O.data.next)) { O.data.next = this.t + 0.6; this.emit('ring', O.tag, D.you, O.x, O.y, undefined, O); O.data.button(this, Y, O); }
      if (O.data.bell && vn > 4 && (!O.data.next || this.t > O.data.next)) { O.data.next = this.t + 0.5; this.emit('ring', O.tag, D.you, O.x, O.y, undefined, O); }
      if (ya && yb && vn > 4) {
        var a = A.data.you, b = B.data.you, key = 'f' + a + '_' + b, mx = (A.x + B.x) / 2, my = (A.y + B.y) / 2;
        if (both && a % 5 !== b % 5 && !this.flags.airfive) { this.flags.airfive = 1; this.emit('gag', 'airfive', Math.max(a, b), mx, my, 0); }
        if (!this.flags[key]) { this.flags[key] = 1; this.emit('five', 'five', Math.max(a, b), mx, my, a % 5 === b % 5 ? 25 : undefined); }
      }
      if (O.data.hit && O.data.hit(this, Y, O, vn, M) === false) return false;
      if (D.slam && !D.slammed && vn > 6) { D.slammed = true; this.shock(Y.x, Y.y - 2, 6 * D.s, 16, D.you, Y); this.emit('stunt', 'slam', D.you, Y.x, Y.y); }
    } else {
      for (k = 0; k < 2; k++) {
        O = k ? A : B; H = k ? B : A;
        if (H.type === 1 && vn > 5 && H.m >= 3) {
          var by = H.by === undefined ? -1 : H.by;
          if (O.data.button && (!O.data.next || this.t > O.data.next)) { O.data.next = this.t + 0.6; this.emit('ring', O.tag, by, O.x, O.y, undefined, O); O.data.button(this, H, O); }
          if (O.data.bell && (!O.data.next || this.t > O.data.next)) { O.data.next = this.t + 0.5; this.emit('ring', O.tag, by, O.x, O.y, undefined, O); }
        }
        if (O.data.hitany && O.data.hitany(this, H, O, vn, M) === false) return false;
      }
    }
    // whose doing it is
    if (vn > 1.5) {
      var ka = ya ? A.data.you : A.by, kb = yb ? B.data.you : B.by;
      if (ka !== undefined && !yb && (kb === undefined || A.vx * A.vx + A.vy * A.vy > B.vx * B.vx + B.vy * B.vy)) B.by = ka;
      else if (kb !== undefined && !ya) A.by = kb;
    }
    return !(this.after_ && this.after_(A, B, M, vn, fresh) === false);
  };
  F.smash = function (P, H) {
    var by = this.isYou(H) ? H.data.you : (H.by === undefined ? (P.by === undefined ? -1 : P.by) : H.by);
    this.emit('smash', P.tag || P.mat, by, P.x, P.y, MAT[P.mat].pts || 25, P);
    if (P.data.onbreak) P.data.onbreak(this, H, P);
    this.w.remove(P);
  };
  /* a ring that shoves everything loose: a slam, a bang, a cry */
  F.shock = function (x, y, R, dv, by, skip) {
    var L = this.w.bodies;
    for (var i = 0; i < L.length; i++) {
      var b = L[i];
      if (b.type !== 1 || b === skip || b.dead) continue;
      var dx = b.x - x, dy = b.y - y, d = Math.sqrt(dx * dx + dy * dy);
      if (d > R + 1 || d < 0.01) continue;
      var k = dv * (1 - d / (R + 1)) * Math.min(1, 6 / Math.max(2, b.m));
      this.w.wakeAround(b);
      b.vx += dx / d * k; b.vy += (dy / d * 0.6 + 0.5) * k; b.w += (dx > 0 ? -1 : 1) * k * 0.08;
      if (!this.isYou(b)) b.by = by;
    }
    this.bangs.push({ t: this.t, type: 'shock', x: x, y: y, R: R, v: dv, you: by, mat: '', id: '' });
    if (this.onBang) this.onBang(this.bangs[this.bangs.length - 1]);
  };

  // ================================================================== yous
  F.sizeOf = function (k) { return this.map.sizes ? this.map.sizes[k] : 1; };
  /* where take k leaves from: a big one needs a taller sling */
  F.slingOf = function (k) {
    if (!this.map.sizes) return this.sling;
    return { x: this.sling.x, y: Math.max(this.sling.y, 2.5 * this.sizeOf(k) + 1.8), dir: this.sling.dir };
  };
  F.speedOf = function (p) { return (C.VMIN + (C.VMAX - C.VMIN) * p) * (this.map.vk || 1); };
  F.launch = function (k, tk) {
    var self = this, S = this.slingOf(k), s = this.sizeOf(k), v = this.speedOf(tk.p), r = tk.a * Math.PI / 180, ca = cos(r), sa = sin(r);
    var taps = (tk.taps || []).map(tapSteps);
    function you(x, y, dir, evil) {
      var Y = self.w.add({ x: x, y: y, v: capsule(s), m: C.YOU.m * s * s, vx: v * ca * dir, vy: v * sa, fr: C.YOU.fr, re: C.YOU.re, mat: 'you' });
      Y.data = { you: evil ? k + 5 : k, t0: self.t, i0: self.i, fly: true, s: s, tk: tk, dir: dir, evil: !!evil, sx: x, sy: y, taps: taps.slice(), used: false, land: -1, landI: -1 };
      self.face(Y);
      self.yous.push(Y);
      return Y;
    }
    var Y = you(S.x, S.y, S.dir);
    if (this.map.twin) you(-S.x, S.y, -S.dir, true);
    this.emit('launch', '', k, S.x, S.y, 0);
    if (this.onLaunch) this.onLaunch(Y, k, tk);
    return Y;
  };
  F.you = function (k) { for (var i = 0; i < this.yous.length; i++) if (this.yous[i].data.you === k) return this.yous[i]; return null; };
  F.face = function (Y) {                          // head first along the flight
    var l = Math.sqrt(Y.vx * Y.vx + Y.vy * Y.vy);
    if (l < 4) return;
    Y.c = Y.vy / l; Y.s = -Y.vx / l; Y.w = 0; Y.xf();
  };
  F.upright = function () { return this.w.gy <= 0 ? 1 : -1; };
  /* may this you's tap do anything now?  The set's own trick has first call
     (letting go, throwing); after that it is the costume's, once */
  F.canStunt = function (Y) {
    var d = Y.data;
    return !d.used && (Y.type === 1) && (d.fly || (d.landI >= 0 && this.i - d.landI <= C.TAPLATE));
  };
  F.tapYou = function (Y) {
    if (Y.dead || Y.data.ghost) return false;
    if (this.onTap && this.onTap(Y)) return true;
    if (!this.canStunt(Y)) return false;
    this.stunt(Y);
    return true;
  };
  F.stunt = function (Y) {
    var kind = this.kind, d = Y.data, l = Math.sqrt(Y.vx * Y.vx + Y.vy * Y.vy) || 1, ux = Y.vx / l, uy = Y.vy / l;
    d.used = true; d.tapI = this.i;
    if (kind === 'slam') { if (!d.fly) return; Y.vx *= 0.15; Y.vy = -62 * this.upright(); d.slam = true; }
    else if (kind === 'glide') { d.glideI = this.i + tapSteps(d.tk.hold === undefined ? 1.6 : Math.min(1.6, d.tk.hold)); }
    else if (kind === 'burst') { Y.vx += ux * 30; Y.vy += uy * 30 + 4; d.fly = true; this.emit('stunt', 'burst', d.you, Y.x, Y.y); }
    else if (kind === 'drill') { d.drill = this.t + 0.8; var q = Math.max(l, 45); Y.vx = ux * q; Y.vy = uy * q; this.emit('stunt', 'drill', d.you, Y.x, Y.y); }
    else if (kind === 'turn') { Y.vx = -Y.vx; Y.vy += 8; d.fly = true; this.emit('stunt', 'turn', d.you, Y.x, Y.y); }
    else if (kind === 'bounce') { d.boing = this.t + 2.0; Y.re = 1.02; this.emit('stunt', 'bounce', d.you, Y.x, Y.y); }
    else if (kind === 'statue') { d.statue = this.t + 0.8; d.fly = false; Y.vx = 0; Y.vy = 0; Y.w = 0; Y.mass(2); this.emit('stunt', 'statue', d.you, Y.x, Y.y); }
    else if (kind === 'leap') { Y.vy = 22 * this.upright(); d.fly = true; this.emit('stunt', 'leap', d.you, Y.x, Y.y); }
    if (this.onStunt) this.onStunt(Y, kind);
  };

  // ================================================================= rolling
  /* wind to frame one with these takes in it */
  F.roll = function (takes) {
    this.reset();
    this.cues = [];
    var self = this;
    (takes || []).forEach(function (tk, k) { if (!tk.cut) { self.cues.push({ k: k, tk: tk, i: steps(tk.t) }); self.lastCue = Math.max(self.lastCue, steps(tk.t)); } });
    return this;
  };
  /* one more, now.  Its number is k, and its cue is this very step */
  F.fire = function (k, tk) {
    tk.t = Math.round(this.i / 120 * 1000) / 1000;
    this.cues.push({ k: k, tk: tk, i: this.i });
    this.lastCue = this.i; this.quiet = 0;
    return tk;
  };
  /* a thumb comes down (and lifts): written into the take as it happens, and
     acted on inside the next step, exactly where a replay will act on it.
     Too soon, and it waits its turn */
  F.press = function (k) {
    var Y = this.you(k);
    if (!Y || Y.data.tk.taps.length >= 3) return false;
    this.thumb = { tk: Y.data.tk, at: Math.max(this.i, Y.data.i0 + C.TAP0), did: false };
    return true;
  };
  F.lift = function (k) {
    var Y = this.you(k), self = this;
    if (!Y || !Y.data.glideI || Y.data.glideI <= this.i) return;
    Y.data.tk.hold = Math.round((this.i - Y.data.tapI) / 120 * 1000) / 1000;
    this.yous.forEach(function (q) { if (q.data.tk === Y.data.tk && q.data.glideI > self.i) q.data.glideI = self.i; });
  };
  F.step = function () {
    var i, q;
    this.t = this.i / 120;
    for (i = 0; i < this.cues.length; i++) { q = this.cues[i]; if (q.i === this.i) this.launch(q.k, q.tk); }
    this.tick();
    this.w.step();
    this.count();
    this.i++;
  };
  function ease(p, u) { return p === 1 ? u : (p === 2 ? u * u : u * u * Math.sqrt(u)); }
  F.tick = function () {
    var dt = C.DT, i, w, b, Y, d, self = this;
    for (i = 0; i < this.timers.length; i++) { w = this.timers[i]; if (!w.done && this.t >= w.t) { w.done = true; w.fn(this); } }
    for (i = 0; i < this.tweens.length; i++) {
      w = this.tweens[i];
      if (w.done) continue;
      var u = Math.min(1, (this.t + dt - w.t0) / w.dur), k = ease(w.p, Math.max(0, u));
      b = w.b;
      var tx = w.x0 + w.dx * k, ty = w.y0 + w.dy * k, ta = w.a0 + w.da * k;
      if (w.pivot) {
        var da = w.da * k, c = cos(da), s = sin(da), rx = w.x0 - w.pivot[0], ry = w.y0 - w.pivot[1];
        tx = w.pivot[0] + rx * c - ry * s; ty = w.pivot[1] + rx * s + ry * c;
      }
      b.vx = (tx - b.x) / dt; b.vy = (ty - b.y) / dt; b.w = (ta - b.a) / dt;
      if (u >= 1) { w.done = true; this.after(dt * 1.5, halt(b)); if (w.then) w.then(this); }
    }
    function halt(b2) { return function () { if (!self.tweens.some(function (z) { return z.b === b2 && !z.done; })) b2.vx = b2.vy = b2.w = 0; }; }
    if (this.tweens.length) this.tweens = this.tweens.filter(function (z) { return !z.done; });
    if (this.timers.length > 40) this.timers = this.timers.filter(function (z) { return !z.done; });
    for (i = 0; i < this.jobs.length; i++) this.jobs[i](this, dt);
    var N = this.yous.length, now = this.thumb && this.i >= this.thumb.at ? this.thumb : null;
    for (i = 0; i < N; i++) {
      Y = this.yous[i]; d = Y.data;
      if (Y.dead || (Y.type !== 1 && !d.hang)) continue;
      while (d.taps.length && this.i - d.i0 >= d.taps[0]) { d.taps.shift(); this.tapYou(Y); }
      if (now && d.tk === now.tk && this.tapYou(Y)) now.did = true;
      if (d.statue) { if (this.t < d.statue) { Y.vx = Y.vy = Y.w = 0; Y.gs = 0; Y.sleep = false; } else { Y.gs = 1; d.statue = 0; } }
      if (d.glideI > this.i && d.fly) {
        if (Y.vy < -7) Y.vy = -7;
        if (Y.vx > 26 || Y.vx < -26) Y.vx *= 0.985;
        if (!d.gl) { d.gl = 1; this.emit('stunt', 'glide', d.you, Y.x, Y.y); }
      }
      if (d.boing && this.t > d.boing) { d.boing = 0; Y.re = C.YOU.re; }
      if (d.fly && !d.hang) this.face(Y); else if (!d.hang) Y.w *= 0.985;
      if (this.each) this.each(Y, dt);
    }
    if (now) {
      if (now.did) { d = this.yous.filter(function (q) { return q.data.tk === now.tk; })[0].data; now.tk.taps.push(Math.round((this.i - d.i0) / 120 * 1000) / 1000); }
      this.thumb = null;
    }
    // yous leave each other alone until they have been apart once
    for (var a = 0; a < N; a++) for (var e = a + 1; e < N; e++) {
      var A = this.yous[a], B = this.yous[e], key = A.data.you * 16 + B.data.you;
      if (this.pairOff[key] === undefined) this.pairOff[key] = true;
      if (!this.pairOff[key]) continue;
      var dx = A.x - B.x, dy = A.y - B.y, ax = A.x - A.data.sx, ay = A.y - A.data.sy, bx = B.x - B.data.sx, by = B.y - B.data.sy;
      if (dx * dx + dy * dy > 30 && ax * ax + ay * ay > 36 && bx * bx + by * by > 36) this.pairOff[key] = false;
    }
  };
  /* after the step: what has been knocked over, who has got where */
  F.count = function () {
    var i, b, k, Y, L = this.w.bodies, lim = this.scene.lim || 26;
    for (i = 0; i < L.length; i++) {
      b = L[i];
      if (b.type !== 1 || b.sleep || b.data.you !== undefined || b.data.knocked || b.data.quiet) continue;
      var dx = b.x - b.data.x0, dy = b.y - b.data.y0, da = b.a - b.data.a0;
      if (da > 0.9 || da < -0.9 || dx * dx + dy * dy > 9) { b.data.knocked = true; this.emit('knock', b.tag, b.by, b.x, b.y, b.data.pts, b); }
    }
    for (var id in this.zones) {
      var z = this.zones[id], n = 0;
      if (z.deco) continue;
      for (i = 0; i < this.yous.length; i++) {
        Y = this.yous[i];
        if (Y.dead || !(Y.x > z.x0 && Y.x < z.x1 && Y.y > z.y0 && Y.y < z.y1)) continue;
        n++; k = id + '#' + Y.data.you;
        if (!this.flags[k]) { this.flags[k] = 1; this.emit('get', id, Y.data.you, Y.x, Y.y, 0); }
      }
      if (n > (z.max || 0)) { z.max = n; this.emit('group' + n, id, -1, 0, 0, 0); }
    }
    var air = 0;
    for (i = 0; i < this.yous.length; i++) if (this.yous[i].data.fly && !this.yous[i].dead) air++;
    if (air > this.maxAir) { this.maxAir = air; for (var q = 2; q <= air; q++) if (!this.flags['air' + q]) { this.flags['air' + q] = 1; this.emit('airborne', String(q), -1, 0, 0, 0); } }
    for (i = 0; i < L.length; i++) {
      b = L[i];
      if (b.type !== 1 || (b.x <= lim && b.x >= -lim && b.y >= -12 && b.y <= 90)) continue;
      b.data.gone = true;
      if (b.data.you !== undefined) { b.setType(0); b.data.ghost = true; b.data.fly = false; this.w.cells = null; b.vx = b.vy = b.w = 0; } else this.w.remove(b);
    }
  };
  /* Ask once after every step.  True when nothing has moved for a while, or
     when it has gone on for long enough. */
  F.still = function () {
    var i = this.i - 1, mv = false, j, b, L;
    if (i <= this.lastCue + 60) return false;
    for (j = 0; j < this.yous.length && !mv; j++) { b = this.yous[j]; if (!b.dead && !b.sleep && b.type === 1 && b.vx * b.vx + b.vy * b.vy > 2.2) mv = true; }
    var busy = !!(this.busy && this.busy());
    if (!mv && busy) mv = true;
    if (!mv) for (j = 0, L = this.w.bodies; j < L.length; j++) { b = L[j]; if (b.type === 1 && !b.sleep && b.vx * b.vx + b.vy * b.vy > 9) { mv = true; break; } }
    this.quiet = mv ? 0 : this.quiet + 1;
    if (this.quiet > C.TAIL * 120) return true;
    if (busy) this.busyAt = i;
    return i > this.lastCue + (i - this.busyAt < 150 ? C.BUSYCAP : C.CAP) * 120;
  };
  /* the whole film at once.  o.quick stops a second after the last shot is
     in the can; o.each(f) is asked after every step, and true stops it */
  F.shoot = function (takes, o) {
    o = o || {};
    this.roll(takes);
    var max = steps(o.maxT || C.MAXT), done = -1, self = this;
    if (o.near) { this.path = []; this.opath = []; }
    while (this.i < max) {
      this.step();
      if (o.near && this.i % 6 === 1) this.sniff();
      if (o.each && o.each(this)) break;
      if (o.quick && this.i > this.lastCue && this.i % 12 === 1) {
        if (done < 0) { if (this.scene.shots.every(function (q) { return self.shot(q) >= 0; })) done = this.i; }
        else if (this.i > done + 110) break;
      }
      if (this.still()) break;
    }
    this.end = this.i / 120;
    return this;
  };
  F.sniff = function () {
    var self = this, k, b;
    this.yous.forEach(function (Y) { if (!Y.dead) self.path.push([Y.x, Y.y]); });
    for (k in this.ids) { b = this.ids[k]; if (b.type === 1 && !b.dead && b.r) this.opath.push([b.x, b.y]); }
  };
  /* how close anybody came to the thing an event is about (needs near: true).
     The solver's nose, and the rewind's "that close!" */
  F.nearest = function (q) {
    var c = q.indexOf(':'), type = q.slice(0, c), id = q.slice(c + 1), z = this.zones[id] || this.zones['b_' + id], R = null, P = type === 'in' ? this.opath : this.path, best = 99;
    if (z) R = [z.x0, z.y0, z.x1, z.y1];
    else if (this.home[id]) R = [this.home[id][0], this.home[id][1], this.home[id][0], this.home[id][1]];
    if (!R || !P) return null;
    for (var i = 0; i < P.length; i++) {
      var dx = Math.max(R[0] - P[i][0], 0, P[i][0] - R[2]), dy = Math.max(R[1] - P[i][1], 0, P[i][1] - R[3]), d = Math.sqrt(dx * dx + dy * dy);
      if (d < best) best = d;
    }
    return best;
  };

  // ======================================================= shots and scoring
  /* When was this shot made?  -1: not in this film.
       {q: 'smash:vase'}               it happened ({n: 3}: three times)
       {any: [...]} {all: [...]}       one of them, all of them
       {both: [...], win: 1.5, diff: true}   within so many seconds, and by
                                       two different takes
       {count: 'smash:', n: 10, win}   that many of anything that starts so */
  F.shot = function (s) {
    var self = this, i, t, l, b;
    function first(q) { var h = self.hits[q]; return h ? h[0] : undefined; }
    if (s.q) { l = this.hits[s.q] || []; i = s.n || 1; return l.length >= i ? l[i - 1] : -1; }
    if (s.any) { b = -1; s.any.forEach(function (q) { t = first(q); if (t !== undefined && (b < 0 || t < b)) b = t; }); return b; }
    if (s.all) { b = 0; for (i = 0; i < s.all.length; i++) { t = first(s.all[i]); if (t === undefined) return -1; if (t > b) b = t; } return b; }
    if (s.both) return this.together(s);
    if (s.count) {
      l = [];
      for (var q in this.hits) if (q.indexOf(s.count) === 0) l = l.concat(this.hits[q]);
      l.sort(function (x, y) { return x - y; });
      if (s.win) { for (i = s.n - 1; i < l.length; i++) if (l[i] - l[i - s.n + 1] <= s.win) return l[i]; return -1; }
      return l.length >= s.n ? l[s.n - 1] : -1;
    }
    return -1;
  };
  F.together = function (s) {
    var self = this, L = s.both.map(function (q) { return self.hits[q] || []; }), W = s.both.map(function (q) { return self.who[q] || []; }), best = -1;
    if (L.some(function (l) { return !l.length; })) return -1;
    function several(used) { var seen = {}, n = 0; used.forEach(function (x) { if (x >= 0 && !seen[x % 5]) { seen[x % 5] = 1; n++; } }); return n; }
    function pick(i, lo, hi, used) {
      if (hi - lo > s.win) return;
      if (i === L.length) { if (s.diff && several(used) < 2) return; if (best < 0 || hi < best) best = hi; return; }
      for (var q = 0; q < L[i].length; q++) pick(i + 1, Math.min(lo, L[i][q]), Math.max(hi, L[i][q]), used.concat([W[i][q]]));
    }
    for (var q = 0; q < L[0].length; q++) pick(1, L[0][q], L[0][q], [W[0][q]]);
    return best;
  };
  /* Everything that scored, in order, with the chain it was part of:
     {list: [{e, n, x, pts}], pts, best}.  0.7 s with nothing going on is
     dead air, and the chain starts again */
  F.chain = function () {
    var E = this.ev.filter(function (e) { return e.pts > 0; }).map(function (e, i) { return [e, i]; }).sort(function (a, b) { return a[0].t - b[0].t || a[1] - b[1]; });
    var n = 0, last = -9, by = -1, sum = 0, best = 0, list = [];
    E.forEach(function (q) {
      var e = q[0], x = 1;
      if (e.t - last > C.CHAIN_GAP) n = 0;
      if (!(e.type === 'dig' && e.pts < 10)) { n += (e.by !== by && e.by >= 0 && by >= 0 && n > 0) ? 2 : 1; by = e.by; }
      last = e.t;
      for (var i = 0; i < C.CHAIN.length; i++) if (n >= C.CHAIN[i]) x = i + 1;
      sum += e.pts * x;
      if (n > best) best = n;
      list.push({ e: e, n: n, x: x, pts: e.pts * x, sum: sum });
    });
    return { list: list, pts: Math.round(sum), best: best };
  };
  /* what a shot is worth: the last one on a list is always the star */
  TT.worth = function (scene, i) { return i === scene.shots.length - 1 ? C.SHOT[2] : C.SHOT[i]; };
  /* A scene's score.  got: which shots are in the can, now: which of them
     happen in this film, pts: its chain, cans: how many takes it cost */
  TT.score = function (scene, got, now, pts, cans) {
    var s = pts + (C.CANS - cans) * C.BUDGET;
    got.forEach(function (g, i) { if (g) s += TT.worth(scene, i) * (now[i] ? 1 + C.CAMERA : 1); });
    return Math.round(s);
  };

  TT.Film = Film;

  // =============================================================== the reel
  /* What a film looked like, sixty times a second: enough to run it
     backwards, slowly, or from the side.  Things by their place in f.things
     (x, y, a; x is NaN once it is gone), yous by their number (0 to 4, their
     twins 5 to 9), and the set's own gauges. */
  var YOU = TT.YOUS = 10, YF = 6;                  // a you: x, y, a, state, extra, size
  TT.ST = { off: 0, fly: 1, down: 2, stuck: 3, sit: 4, hang: 5, flat: 6, gone: 7 };
  TT.EX = { slam: 1, glide: 2, drill: 4, boing: 8, statue: 16, egg: 32, used: 64 };
  function Reel() { this.data = new Float32Array(0); this.n = 0; this.w = 0; }
  Reel.prototype.start = function (f) {
    this.nb = f.things.length; this.names = Object.keys(f.gauges); this.ng = this.names.length;
    this.w = this.nb * 3 + YOU * YF + this.ng;
    this.n = 0;
    return this;
  };
  function stateOf(Y) {
    var d = Y.data, S = TT.ST;
    return d.gone ? S.gone : d.flat ? S.flat : d.hang ? S.hang : d.seated ? S.sit : d.stuck ? S.stuck : d.fly ? S.fly : S.down;
  }
  Reel.prototype.take = function (f, into) {
    var o = into ? 0 : this.n * this.w, i, b, d = into || this.data;
    if (!into && o + this.w > d.length) { d = new Float32Array(Math.max(this.w * 400, d.length * 2)); d.set(this.data); this.data = d; }
    for (i = 0; i < this.nb; i++) { b = f.things[i]; d[o++] = b.dead ? NaN : b.x; d[o++] = b.y; d[o++] = b.a; }
    for (i = 0; i < YOU * YF; i++) d[o + i] = 0;
    for (i = 0; i < f.yous.length; i++) {
      var Y = f.yous[i], q = Y.data, p = o + q.you * YF, E = TT.EX;
      d[p] = Y.x; d[p + 1] = Y.y; d[p + 2] = Math.atan2(Y.s, Y.c); d[p + 3] = stateOf(Y);
      d[p + 4] = (q.slam && !q.slammed ? E.slam : 0) | (q.glideI > f.i && q.fly ? E.glide : 0) | (q.drill > f.t ? E.drill : 0) | (q.boing ? E.boing : 0) |
        (q.statue ? E.statue : 0) | (q.egg ? E.egg : 0) | (q.used ? E.used : 0);
      d[p + 5] = q.s;
    }
    o += YOU * YF;
    for (i = 0; i < this.ng; i++) d[o++] = f.gauges[this.names[i]](f) || 0;
    if (!into) this.n++;
    return this;
  };
  Reel.prototype.length = function () { return Math.max(0, this.n - 1) / 60; };
  /* the frame at t seconds, somewhere between two that were kept */
  Reel.prototype.at = function (t, out) {
    var u = PK.clamp(t * 60, 0, Math.max(0, this.n - 1)), a = Math.floor(u), b = Math.min(this.n - 1, a + 1);
    return this.between(this.data, a * this.w, this.data, b * this.w, u - a, out);
  };
  Reel.prototype.between = function (A, oa, B, ob, k, out) {
    var i, n = this.nb * 3, w = this.w;
    for (i = 0; i < n; i += 3) {
      var ax = A[oa + i], bx = B[ob + i];
      if (bx !== bx || ax !== ax) { out[i] = k < 0.5 ? ax : bx; out[i + 1] = A[oa + i + 1]; out[i + 2] = A[oa + i + 2]; continue; }
      out[i] = ax + (bx - ax) * k; out[i + 1] = A[oa + i + 1] + (B[ob + i + 1] - A[oa + i + 1]) * k; out[i + 2] = A[oa + i + 2] + (B[ob + i + 2] - A[oa + i + 2]) * k;
    }
    for (; i < n + YOU * YF; i += YF) {
      var p = oa + i, q = ob + i, near = k < 0.5 ? A : B, m = k < 0.5 ? p : q;
      out[i + 3] = near[m + 3]; out[i + 4] = near[m + 4]; out[i + 5] = near[m + 5];
      var dx = B[q] - A[p], dy = B[q + 1] - A[p + 1];
      // on or off, or through a door: there is nothing in between
      if (!A[p + 3] || !B[q + 3] || dx * dx + dy * dy > 16) { out[i] = near[m]; out[i + 1] = near[m + 1]; out[i + 2] = near[m + 2]; continue; }
      out[i] = A[p] + dx * k; out[i + 1] = A[p + 1] + dy * k; out[i + 2] = A[p + 2] + PK.wrapAngle(B[q + 2] - A[p + 2]) * k;
    }
    for (; i < w; i++) out[i] = A[oa + i] + (B[ob + i] - A[oa + i]) * k;
    return out;
  };
  TT.Reel = Reel;
  TT.YF = YF;
})(typeof window !== 'undefined' ? window : globalThis);
