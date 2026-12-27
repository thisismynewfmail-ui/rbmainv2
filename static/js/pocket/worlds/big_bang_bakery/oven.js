/* BIG BANG BAKERY -- the oven: what happens in the bowl.

   Rules only.  Nothing in this file knows about pictures, noises or thumbs,
   so a whole run can be played in a tenth of a second to see how long an
   oven lasts and what it pays (B.measure, at the foot).  It holds

     Pile      a heap of round things, and the bars that shove them
     Oven      doughs, bakes, heat, STARS, Gas Marks, the whisk, the spill
     Player    somebody to play it, at four ages
     measure   many runs of one oven, summed up

   Plan coordinates: x to the right, y away, the middle of the bowl at 0, 0,
   angles anticlockwise as seen from above.  On the stage plan x, y is world
   x, -z (see "Where things are" in ../big_bang_bakery.js).  The hooks a map
   may answer are listed there too; every one is handed the oven first. */
(function (global) {
  'use strict';
  var PK = global.PK, B = PK.BBB = PK.BBB || {};
  var sqrt = Math.sqrt, abs = Math.abs, sin = Math.sin, cos = Math.cos, atan2 = Math.atan2, max = Math.max, min = Math.min, floor = Math.floor;
  var TAU = Math.PI * 2, STEP = 1 / 60, DEG = Math.PI / 180;

  // ================================================================= the pile
  /* Small steps, positions first: a thing may be made inside another, or
     swell, and the rest just make room.  Only + - * / and sqrt happen inside
     a step, so the same tosses make the same heap on every phone.  Three
     rules in it were learnt the hard way:
       - an old overlap is undone no faster than ``part`` units a second, or a
         planet baked in a crowd bursts out of the bowl;
       - what is leaned on and hardly moving is calmed, or the heap simmers;
       - the very middle is thick until a thing has landed (``thick``, set by
         the oven), or the first crumb swings to and fro for six seconds. */
  function Pile(sub, mu, damp) {
    this.b = []; this.sub = sub; this.mu = mu; this.damp = damp;
    this.bars = []; this.nb = 0; this.pairs = []; this.np = 0;
    this.id = 1; this.part = 3; this.calm = 0.4; this.F = [0, 0]; this.N = [0, 0, 0];
    this.field = null;            // fn(b, F): what pulls and pushes it, added to F
    this.wall = null;             // fn(b, N): a closed rim -- the way in, and how much room is left
    this.touch = null;            // fn(a, b, speed): these two are touching
  }
  Pile.prototype.add = function (b) { b.im = 1 / b.m; b.alive = true; b.id = this.id++; this.b.push(b); return b; };
  Pile.prototype.drop = function (b) { b.alive = false; var i = this.b.indexOf(b); if (i >= 0) this.b.splice(i, 1); };
  Pile.prototype.step = function (dt) {
    var L = this.b, n = L.length, sub = this.sub, h = dt / sub, F = this.F, N = this.N, P = this.pairs, np = 0, part = this.part * h;
    var i, j, s, q, a, b, p, dx, dy, d, d2, rr, nx, ny, tx, ty, C, l, w, wa, wb, k, sl, lim, mu, ih = 1 / h, calm = this.calm * this.calm;
    // who could meet whom
    for (i = 0; i < n; i++) {
      a = L[i];
      for (j = i + 1; j < n; j++) {
        b = L[j]; dx = b.x - a.x; dy = b.y - a.y;
        rr = a.r + b.r + 0.12 + (abs(a.vx - b.vx) + abs(a.vy - b.vy)) * dt;
        if (dx * dx + dy * dy < rr * rr) {
          p = P[np] || (P[np] = { a: null, b: null, sp: 0, on: false });
          p.a = a; p.b = b; p.on = false; p.sp = 0; np++;
        }
      }
      a.load = 0;
    }
    for (s = 0; s < sub; s++) {
      for (i = 0; i < n; i++) {
        b = L[i];
        F[0] = F[1] = 0;
        this.field(b, F);
        k = 1 / (1 + (this.damp + b.damp + b.thick) * h);
        b.vx = (b.vx + F[0] * h) * k; b.vy = (b.vy + F[1] * h) * k; b.w *= 1 / (1 + 1.2 * h);
        b.px = b.x; b.py = b.y; b.x += b.vx * h; b.y += b.vy * h; b.a += b.w * h;
      }
      for (q = 0; q < np; q++) {
        p = P[(s & 1) ? np - 1 - q : q]; a = p.a; b = p.b;
        dx = b.x - a.x; dy = b.y - a.y; rr = a.r + b.r; d2 = dx * dx + dy * dy;
        if (d2 >= rr * rr) continue;
        d = sqrt(d2) || 1e-6; nx = dx / d; ny = dy / d; wa = a.im; wb = b.im; w = wa + wb;
        if (!p.on) { p.on = true; C = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny; if (C > p.sp) p.sp = C; }
        // stop them dead, but undo an old overlap gently
        C = rr - d;
        k = ((a.x - a.px) - (b.x - b.px)) * nx + ((a.y - a.py) - (b.y - b.py)) * ny + part;
        if (C > k) C = k > 0 ? k : 0;
        l = C / w;
        a.x -= nx * l * wa; a.y -= ny * l * wa; b.x += nx * l * wb; b.y += ny * l * wb;
        a.load += l; b.load += l;
        // rubbing: what they slid past each other in this little step.  A
        // disc's own spin takes a third of it (1/m + r2/I = 3/m)
        tx = -ny; ty = nx;
        sl = ((a.x - a.px) - (b.x - b.px)) * tx + ((a.y - a.py) - (b.y - b.py)) * ty + (a.w * a.r + b.w * b.r) * h;
        mu = a.mu >= 0 || b.mu >= 0 ? max(a.mu, b.mu) : this.mu; lim = mu * C / w;
        l = sl / (3 * w); if (l > lim) l = lim; else if (l < -lim) l = -lim;
        a.x -= tx * l * wa; a.y -= ty * l * wa; b.x += tx * l * wb; b.y += ty * l * wb;
        a.w -= 2 * l * wa / (a.r * h); b.w -= 2 * l * wb / (b.r * h);
      }
      for (q = 0; q < this.nb; q++) this.shove(this.bars[q], L, n, h);
      if (this.wall) for (i = 0; i < n; i++) {
        b = L[i];
        if (!this.wall(b, N) || N[2] >= 0) continue;
        C = -N[2]; if (C > 20 * h) C = 20 * h;
        b.x += N[0] * C; b.y += N[1] * C;
      }
      for (i = 0; i < n; i++) {
        b = L[i]; b.vx = (b.x - b.px) * ih; b.vy = (b.y - b.py) * ih;
        if (b.load > 0) {
          d2 = b.vx * b.vx + b.vy * b.vy;
          if (d2 < calm) { k = 0.55 + 0.45 * d2 / calm; b.vx *= k; b.vy *= k; }
        }
      }
    }
    for (i = 0; i < n; i++) { b = L[i]; b.age += dt; b.load /= sub; }
    this.np = np;
    if (this.touch) for (q = 0; q < np; q++) { p = P[q]; if (p.on && p.a.alive && p.b.alive) this.touch(p.a, p.b, p.sp); }
  };
  /* a bar with round ends (or a disc, when both ends are one place) that nothing can push back */
  Pile.prototype.shove = function (S, L, n, h) {
    var ex = S.x1 - S.x0, ey = S.y1 - S.y0, L2 = ex * ex + ey * ey, i, b, t, cx, cy, dx, dy, rr, d2, d, nx, ny, C, sx, sy, sl, lim;
    for (i = 0; i < n; i++) {
      b = L[i];
      t = L2 > 0 ? ((b.x - S.x0) * ex + (b.y - S.y0) * ey) / L2 : 0; t = t < 0 ? 0 : t > 1 ? 1 : t;
      cx = S.x0 + ex * t; cy = S.y0 + ey * t; dx = b.x - cx; dy = b.y - cy; rr = b.r + S.r; d2 = dx * dx + dy * dy;
      if (d2 >= rr * rr || (S.skip && S.skip(b))) continue;
      d = sqrt(d2) || 1e-6; nx = dx / d; ny = dy / d; C = min(rr - d, S.push * h);
      b.x += nx * C; b.y += ny * C; b.load += C * b.m;
      // it drags them along by the side as well
      sx = S.vx - S.w * cy; sy = S.vy + S.w * cx;
      sl = ((b.x - b.px) - sx * h) * -ny + ((b.y - b.py) - sy * h) * nx; lim = S.mu * C;
      sl = sl > lim ? lim : sl < -lim ? -lim : sl; b.x += ny * sl; b.y -= nx * sl;
      if (S.hit) S.hit(b);
    }
  };
  B.Pile = Pile;

  // ============================================================= the numbers
  /* What an oven's ``cfg`` may change, and what it is when it does not. */
  var DEF = B.DEF = {
    R: 7.8, Rmin: 4.4, inch: 0.45,          // the lamps, the closest they come, their step for a STAR
    G: 34, damp: 0.8, mu: 0.28, sub: 6,     // the pull, drag, friction, little steps in a frame
    syrup: 5,                               // how thick the very middle is until a thing has landed
    V0: 15, OFF: 1.2,                       // a toss: how fast, from how far outside the lamps
    top: 7,                                 // the size that is a STAR
    rad: [0, 0.74, 0.98, 1.30, 1.72, 2.28, 3.00, 3.70],
    mass: null, dens: 0.12,                 // seven weights, or radius squared and a bit for the big ones
    pts: [0, 5, 10, 20, 40, 80, 160, 320], worth: 1,
    mult: [0, 1, 2, 3, 5, 8, 13], hot: 1.2, // what heat 1, 2, 3 ... counts, and how long a bake glows
    mix: [null, [5, 4, 1, 0], [4, 4, 2, 0], [3, 4, 3, 0], [3, 3, 3, 1], [2, 3, 3, 2]],     // doughs, by Gas Mark
    left: [[5, 2], [5, 3], [4, 3], [5, 1], [4, 2], [5, 3, 1]],      // what the night shift left in the middle
    script: null,                           // the first doughs, written down
    cooks: 1,                               // how many of you throw
    cool: 1.0, quick: 0.35, pour: 0.16,     // the next dough: after a toss, after a clean one, while a STAR hums
    hold: [0, 8, 7, 6.2, 5.5, 4.9, 4.4, 4], // too hot to hold after this long, by Gas Mark
    spill: 3.0, grace: 0.5, lip: 0.12,      // over the lamps: seconds, a last gasp, how much counts as over
    fuse: 2.6, novaK: 1.35, novaR: 0,       // a STAR: how long it hums, how far it reaches (in its own radii, or in units)
    whiskAt: 45, whiskT: 2.6, whiskR: 0.75, whiskV: 22
  };
  var SCORE = B.SCORE = { nova: 500, taken: 2, clean: 1000, phew: 50 };

  function planet(o) {
    return { k: 0, x: 0, y: 0, vx: 0, vy: 0, w: 0, a: 0, r: 1, m: 1, im: 1, px: 0, py: 0, id: 0, age: 0, load: 0, damp: 0, mu: -1, gs: 1, thick: 0,
             ox: 0, oy: 0, oa: 0, alive: true, full: 1, busy: 0, over: 0, hot: 0, n: 0, raw: false, fresh: false, clean: false, landed: false,
             dud: false, keep: false, frost: 0, probe: 0, phewed: -9, guest: null, v: null, made: o || 0 };
  }

  // ================================================================= the oven
  function Oven(map, seed, cfg) {
    var C = this.C = {}, k, self = this, w;
    this.map = map = map || {};
    for (k in DEF) C[k] = DEF[k];
    for (k in map.cfg) C[k] = map.cfg[k];
    for (k in cfg) C[k] = cfg[k];
    w = this.w = new Pile(C.sub, C.mu, C.damp);
    w.field = function (b, F) { self.field(b, F); };
    w.touch = function (a, b, sp) { self.touch(a, b, sp); };
    this.wall = function (b, N) {
      if (b.fresh && !b.landed) return false;            // the way in is always open
      var d = sqrt(b.x * b.x + b.y * b.y) || 1e-6;
      N[0] = -b.x / d; N[1] = -b.y / d; N[2] = self.gap(b);
      return true;
    };
    // three sorts of luck, so that a nudge never changes which dough comes next
    seed = seed === undefined ? 1 : seed;
    this.dough = PK.rng(PK.hash(seed + '/dough')); this.luck = PK.rng(PK.hash(seed + '/luck')); this.rng = PK.rng(PK.hash(seed + '/clock'));
    this.hear = null;                                     // fn(what, a, b, c): whoever draws it listens here
    this.s = {};                                          // the map's own memory
    this.R = C.R; this.g = 1; this.t = 0; this.mark = 1; this.score = 0; this.closed = 0; this.theta = Math.PI / 2; this.finger = false;
    this.cool = 0; this.since = 9; this.held = 0; this.patient = false; this.lastA = 99; this.tosses = 0; this.dealt = 0; this.same = 0; this.last = 0;
    this.star = null; this.fuse = 0; this.stir = null; this.drops = 0; this.over = false; this.loser = null; this.worst = 0;
    this.bakes = 0; this.stars = 0; this.best = 0; this.hist = {}; this.made = {}; this.starAt = []; this.cleans = 0; this.phews = 0; this.stirs = 0; this.whisked = 0;
    this.eaten = 0; this.q = []; this.M = [0, 0]; this.tmpF = [0, 0]; this.probe = planet(); this.probe.probe = 1; this.probe.fresh = true;
    this.crumbs = 0;
    this.hand = this.deal(); this.next = this.deal();
    if (map.init) map.init(this);
    this.nightShift();
  }
  var O = Oven.prototype;
  B.Oven = Oven;

  O.tell = function (what, a, b, c) { if (this.hear) this.hear(what, a, b, c); };

  /* what the last shift left in the middle */
  O.nightShift = function () {
    var left = this.C.left, l, a, d = 0, i;
    if (!left) return;
    l = left[floor(this.dough() * left.length) % left.length]; a = this.dough() * TAU;
    for (i = 0; i < l.length; i++) {
      this.make(l[i], cos(a) * d, sin(a) * d, 0, 0).landed = true;
      d = this.rOf(l[0]) + this.rOf(l[i]) + 1.4; a += 2.2;
    }
  };
  /* the next dough, by Gas Mark, and never the same thing four times running */
  O.deal = function () {
    var C = this.C, m, s = 0, q, i, k = 1;
    if (C.script && this.dealt < C.script.length) k = C.script[this.dealt++];
    else {
      m = C.mix[min(C.mix.length - 1, this.mark)];
      for (i = 0; i < m.length; i++) s += m[i];
      if (this.same >= 3) s -= m[this.last - 1] || 0;
      q = this.dough() * s;
      for (i = 0; i < m.length; i++) {
        if (this.same >= 3 && i === this.last - 1) continue;
        q -= m[i]; if (q < 0) { k = i + 1; break; }
      }
      this.dealt++;
    }
    this.same = k === this.last ? this.same + 1 : 1; this.last = k;
    return k;
  };
  O.rOf = function (k) { return this.C.rad[k]; };
  O.mOf = function (k) { var C = this.C; return C.mass ? C.mass[k] : C.rad[k] * C.rad[k] * (1 + C.dens * (k - 1)); };
  O.make = function (k, x, y, vx, vy) {
    var b = planet(this.t);
    b.k = k; b.x = b.ox = x; b.y = b.oy = y; b.vx = vx || 0; b.vy = vy || 0; b.r = b.full = this.rOf(k); b.m = this.mOf(k);
    return this.w.add(b);
  };
  /* something that is not a planet but lies among them: ``name`` is what the
     map draws it as, and it never bakes, never spills and never goes with a STAR */
  O.guest = function (name, x, y, vx, vy, r, m) {
    var b = planet(this.t);
    b.guest = name; b.keep = true; b.x = b.ox = x; b.y = b.oy = y; b.vx = vx || 0; b.vy = vy || 0; b.r = b.full = r; b.m = m || r * r;
    return this.w.add(b);
  };
  /* a bar (or a disc) that shoves, this step only: call it from tick.
     o: vx, vy  how it moves; w  how it turns about the middle; push  how
     fast it can shove (14); mu  how it drags (0.4); skip fn(b); hit fn(b) */
  O.bar = function (x0, y0, x1, y1, r, o) {
    var w = this.w, S = w.bars[w.nb] || (w.bars[w.nb] = {});
    w.nb++;
    S.x0 = x0; S.y0 = y0; S.x1 = x1; S.y1 = y1; S.r = r;
    S.vx = o && o.vx || 0; S.vy = o && o.vy || 0; S.w = o && o.w || 0; S.push = o && o.push || 14; S.mu = o && o.mu !== undefined ? o.mu : 0.4;
    S.skip = o && o.skip || null; S.hit = o && o.hit || null;
    return S;
  };
  /* shut the rim for this long at least */
  O.shut = function (sec) { if (this.closed < sec) this.closed = sec; };

  // ------------------------------------------------------------ which way is down
  O.middle = function (b) {
    var M = this.M; M[0] = M[1] = 0;
    if (this.map.middle) this.map.middle(this, b, M);
    return M;
  };
  /* towards a place, the same at every distance, fading over the last 1.2 */
  O.pull = function (b, F, cx, cy, g) {
    var dx = b.x - cx, dy = b.y - cy, d = sqrt(dx * dx + dy * dy) || 1e-6, k = -g * b.gs * (d < 1.2 ? d / 1.2 : 1) / d;
    F[0] += dx * k; F[1] += dy * k;
  };
  O.field = function (b, F) {
    if (this.map.field) { this.map.field(this, b, F); return; }
    var M = this.middle(b); this.pull(b, F, M[0], M[1], this.C.G * this.g);
  };
  O.rimR = function (a) { return this.map.rimR ? this.map.rimR(this, a) : this.R; };
  /* how much room there is between a planet and the lamps: less than nothing when it sticks out */
  O.gap = function (b) { return (this.map.rimR ? this.map.rimR(this, atan2(b.y, b.x)) : this.R) - sqrt(b.x * b.x + b.y * b.y) - b.r; };

  // --------------------------------------------------------------- the toss
  O.handAt = function (a) { return this.map.hand ? this.map.hand(this, a) : this.hand; };
  O.ready = function () { return this.cool <= 0 && !this.over; };
  /* Where a dough let go at ``a`` would first touch something, through
     whatever pulls at this moment.  out: {x, y, on (a planet, or null),
     stop (a bar), t, n, px, py (the way there, a point a step)} */
  O.land = function (a, k, out) {
    var C = this.C, L = this.w.b, F = this.tmpF, p = this.probe, d = this.rimR(a) + C.OFF, ca = cos(a), sa = sin(a), i, j, o, dx, dy, rr, e, best, M, q, S, t, n;
    out = out || {};
    if (!out.px) { out.px = []; out.py = []; }
    p.k = k; p.r = p.full = this.rOf(k) || 1; p.m = this.mOf(k) || 1; p.x = ca * d; p.y = sa * d; p.vx = -ca * C.V0; p.vy = -sa * C.V0; p.landed = false; p.gs = 1;
    out.on = null; out.stop = null; n = this.w.nb; q = 1 / (1 + C.damp * STEP);
    for (i = 0; i < 90; i++) {
      F[0] = F[1] = 0; this.field(p, F);
      p.vx = (p.vx + F[0] * STEP) * q; p.vy = (p.vy + F[1] * STEP) * q; p.x += p.vx * STEP; p.y += p.vy * STEP;
      out.px[i] = p.x; out.py[i] = p.y;
      best = 0;
      for (j = 0; j < L.length; j++) { o = L[j]; dx = o.x - p.x; dy = o.y - p.y; rr = o.r + p.r; e = rr * rr - dx * dx - dy * dy; if (e > best) { best = e; out.on = o; } }
      if (out.on) break;
      for (j = 0; j < n; j++) {
        S = this.w.bars[j]; dx = S.x1 - S.x0; dy = S.y1 - S.y0; t = dx * dx + dy * dy; t = t > 0 ? ((p.x - S.x0) * dx + (p.y - S.y0) * dy) / t : 0; t = t < 0 ? 0 : t > 1 ? 1 : t;
        dx = p.x - S.x0 - dx * t; dy = p.y - S.y0 - dy * t; rr = p.r + S.r;
        if (dx * dx + dy * dy < rr * rr) { out.stop = S; break; }
      }
      if (out.stop) break;
      M = this.middle(p); dx = p.x - M[0]; dy = p.y - M[1];
      if (i > 4 && dx * dx + dy * dy < 0.09) break;
    }
    out.n = min(90, i + 1); out.x = p.x; out.y = p.y; out.t = i * STEP; out.a = a; out.k = k;
    // the step that found something may have gone well into it: back to where they only touch
    if (out.on) {
      o = out.on; dx = p.x - o.x; dy = p.y - o.y; e = sqrt(dx * dx + dy * dy) || 1; rr = o.r + p.r;
      out.x = o.x + dx / e * rr; out.y = o.y + dy / e * rr;
      out.px[i] = out.x; out.py[i] = out.y;
    }
    out.gold = !!(out.on && out.on.k === k && k && !out.on.dud && !out.on.frost && k < C.top);
    return out;
  };
  /* The aim as the player gets it: within 4 degrees of a twin it is a twin.
     What is shown is what is thrown, so the pull happens here and not at the
     moment of letting go. */
  var TRY = {};
  O.aim = function (a, out) {
    var k = this.handAt(a), i, q, L = this.w.b, any = false;
    this.land(a, k, out);
    if (out.gold || !k) return out;
    for (i = 0; i < L.length; i++) if (L[i].k === k && !L[i].dud && !L[i].frost) { any = true; break; }
    if (!any) return out;
    for (i = 1; i <= 8; i++) {
      q = a + (i & 1 ? 1 : -1) * ((i + 1) >> 1) * DEG;
      if (this.handAt(q) !== k) continue;
      this.land(q, k, TRY);
      if (TRY.gold) return this.land(q, k, out);
    }
    return out;
  };
  /* Let go at ``a``.  -> the planets thrown, or null if there was nothing to throw. */
  O.toss = function (a, gold) {
    if (this.over || this.cool > 0) return null;
    var C = this.C, k = this.handAt(a), n = C.cooks, list = [], i, q = a, d, b;
    if (!k) return null;
    if (this.map.toss && (list = this.map.toss(this, a, k))) n = 0; else list = [];
    // twice from exactly the same spot and the second goes a hair to one side, or a stack stands on its own head
    if (abs(a - this.lastA) < 0.004 && !gold) q += (this.luck() - 0.5) * 0.042;
    this.lastA = a;
    for (i = 0; i < n; i++) {
      b = q + i * TAU / n; d = this.rimR(b) + C.OFF;
      list.push(this.make(k, cos(b) * d, sin(b) * d, -cos(b) * C.V0, -sin(b) * C.V0));
    }
    for (i = 0; i < list.length; i++) { b = list[i]; b.fresh = true; if (b.k) { b.raw = true; b.n = 1; b.hot = 9; } }
    if (this.map.took) this.map.took(this, a, k); else { this.hand = this.next; this.next = this.deal(); }
    this.tosses++; this.crumbs += n * (1 << (k - 1)); this.cool = this.star ? C.pour : C.cool; this.since = 0; this.held = 0;
    this.tell('toss', list, a, k);
    return list;
  };
  /* your pet has a dough too: change over */
  O.swap = function () {
    if (this.map.hand || this.over || this.cool > 0) return false;
    var k = this.hand; this.hand = this.next; this.next = k; this.held = 0;
    this.tell('swap');
    return true;
  };

  // ----------------------------------------------------------- two things meet
  O.touch = function (a, b, sp) {
    var twin = a.k && a.k === b.k && !a.frost && !b.frost && !a.dud && !b.dud;
    this.cooled(a, twin); this.cooled(b, twin);
    if (!a.landed) { a.landed = true; this.tell('land', a, b, sp); }
    if (!b.landed) { b.landed = true; this.tell('land', b, a, sp); }
    if (sp > 1.2) this.tell('knock', a, b, sp);
    if (this.map.touch && this.map.touch(this, a, b, sp)) return;
    if (twin && a.k < this.C.top && a.busy <= 0 && b.busy <= 0) this.q.push(a, b);
  };
  /* dough is hot from the hand until it touches something that is not its twin */
  O.cooled = function (p, twin) {
    if (!p.raw) return;
    if (twin) p.clean = true; else if (!p.clean) { p.raw = false; p.hot = 0; p.n = 0; }
  };
  O.heatOf = function (n) { var m = this.C.mult; return m[min(m.length - 1, n)]; };
  O.bake = function (a, b) {
    var C = this.C, k = a.k + 1, m = a.m + b.m, x = (a.x * a.m + b.x * b.m) / m, y = (a.y * a.m + b.y * b.m) / m, c, n, gain, i, o, dx, dy, d, e, p;
    this.w.drop(a); this.w.drop(b);
    // she throws the next one across if this one went straight home
    if (a.clean || b.clean) this.cool = min(this.cool, C.quick - this.since);
    c = this.make(k, x, y, (a.vx * a.m + b.vx * b.m) / m * 0.5, (a.vy * a.m + b.vy * b.m) / m * 0.5);
    c.landed = true; c.r = c.full * 0.74; c.busy = 0.1; c.over = min(a.over, b.over) * 0.5; c.a = c.oa = (a.a + b.a) / 2;
    // one more than the hotter of the two that made it
    n = 1 + max(a.hot > 0 ? a.n : 0, b.hot > 0 ? b.n : 0);
    c.n = n; c.hot = C.hot; this.hist[min(9, n)] = (this.hist[min(9, n)] || 0) + 1; if (n > this.best) this.best = n;
    gain = Math.round(C.pts[k] * this.heatOf(n) * this.mark * C.worth * (this.map.boost ? this.map.boost(this, c, a, b) : 1));
    this.score += gain; this.bakes++; if (this.stir || this.stirred > 0) this.whisked++;
    if (this.drops < C.whiskAt + 20) { this.drops++; if (this.drops === C.whiskAt) this.tell('full'); }
    // everything near is shoved outwards, which is what sets off the next one
    for (i = 0; i < this.w.b.length; i++) {
      o = this.w.b[i]; if (o === c) continue;
      dx = o.x - x; dy = o.y - y; d = sqrt(dx * dx + dy * dy) || 1e-6; e = d - o.r - c.full;
      if (e < 0.9) { p = 2.6 * min(1, c.m / o.m) * (1 - max(0, e) / 0.9); o.vx += dx / d * p; o.vy += dy / d * p; }
    }
    this.tell('bake', c, a, b, gain);
    this.first(k, c);
    if (this.map.merged) this.map.merged(this, a, b, c);
    if (k === C.top) this.born(c);
    return c;
  };
  O.first = function (k, c) {
    if (this.made[k]) return;
    this.made[k] = this.t || 0.001;
    if (this.map.first) this.map.first(this, k, c);
    this.tell('first', k, c);
  };
  /* one size up, all by itself, where it lies; it pays its worth */
  O.grow = function (b) {
    var gain;
    b.k++; b.full = this.rOf(b.k); b.m = this.mOf(b.k); b.im = 1 / b.m; b.busy = 0.1;
    gain = Math.round(this.C.pts[b.k] * this.mark * this.C.worth); this.score += gain;
    this.tell('grow', b, gain); this.first(b.k, b);
    if (b.k === this.C.top) this.born(b);
    return b;
  };
  /* taken out of the bowl by the oven: ``how`` is for whoever draws it ('sink', 'pop', 'fly'), x, y where it is going */
  O.lose = function (b, how, x, y) { this.w.drop(b); if (this.star === b) this.star = null; this.tell('gone', b, how || 'pop', x === undefined ? b.x : x, y === undefined ? b.y : y); };
  O.pay = function (n, b) { n = Math.round(n); this.score += n; this.tell('pay', n, b); return n; };

  // ----------------------------------------------------------------- the STAR
  O.born = function (c) {
    this.stars++; this.starAt.push(this.t); c.hot = 0;
    if (!this.star) { this.star = c; this.fuse = this.C.fuse; this.cool = min(this.cool, 0.12); this.tell('born', c); }
    else { c.busy = 99; this.tell('binary', c); }
  };
  O.nova = function () {
    var s = this.star, C = this.C, L, i, o, reach, hit = [], left = 0, v, clean, dx, dy, d, p;
    this.star = null;
    if (!s || !s.alive) return;
    reach = C.novaR || s.full * C.novaK; L = this.w.b;
    for (i = 0; i < L.length; i++) {
      o = L[i]; if (o === s || o.keep) continue;
      // what was already in the air for it counts as fed
      if (sqrt((o.x - s.x) * (o.x - s.x) + (o.y - s.y) * (o.y - s.y)) - o.r < reach || (o.fresh && !o.landed)) { if (o.k < C.top) hit.push(o); }
    }
    this.w.drop(s); v = SCORE.nova;
    for (i = 0; i < hit.length; i++) { v += (C.pts[hit[i].k] || 5) * SCORE.taken; this.w.drop(hit[i]); }
    for (i = 0; i < this.w.b.length; i++) if (this.w.b[i].k) left++;
    clean = !left;
    if (clean) { v += SCORE.clean; this.cleans++; }
    v = Math.round(v * this.mark); this.score += v; this.mark++; this.eaten += hit.length;
    this.R = max(C.Rmin, this.R - C.inch);
    for (i = 0; i < this.w.b.length; i++) {
      o = this.w.b[i]; dx = o.x - s.x; dy = o.y - s.y; d = sqrt(dx * dx + dy * dy) || 1e-6; p = 9 * max(0, 1 - (d - reach) / 6);
      o.vx += dx / d * p; o.vy += dy / d * p;
    }
    this.shut(1.6); this.held = 0; this.cool = max(this.cool, 0.5);
    this.tell('nova', s, hit, { gain: v, clean: clean, reach: reach });
    for (i = 0; i < this.w.b.length; i++) if (this.w.b[i].k === C.top) { this.star = this.w.b[i]; this.star.busy = 0; this.fuse = 1.2; this.tell('born', this.star, true); break; }
    if (this.map.nova) this.map.nova(this, s, hit);
  };

  // ---------------------------------------------------------------- the whisk
  /* For a couple of seconds the player's finger is in the bowl. */
  O.full = function () { return this.drops >= this.C.whiskAt; };
  O.startStir = function (x, y) {
    if (this.stir || !this.full() || this.star || this.over) return false;
    this.drops -= this.C.whiskAt; this.stirs++;
    this.stir = { t: this.C.whiskT, x: x, y: y, tx: x, ty: y, vx: 0, vy: 0 };
    this.tell('stir', true);
    return true;
  };

  // ------------------------------------------------------------ one step of it
  O.step = function (dt) {
    var C = this.C, w = this.w, L = w.b, i, b, M, dx, dy, d, q, S, g, worst = null, limit, soft = 1;
    if (this.over) return;
    for (i = 0; i < L.length; i++) { b = L[i]; b.ox = b.x; b.oy = b.y; b.oa = b.a; }
    this.t += dt; this.since += dt; this.closed -= dt; this.stirred = (this.stirred || 0) - dt;
    if (this.cool > 0) { this.cool -= dt; if (this.cool <= 0) { this.held = 0; this.tell('ready'); } }
    else if (!this.patient && !this.star && !this.stir) {
      // hot dough: hold on too long and it goes by itself
      this.held += dt * (this.finger ? 0.5 : 1); limit = C.hold[min(C.hold.length - 1, this.mark)];
      if (this.held > limit) { this.tell('ow'); this.toss(this.theta); }
    }
    w.nb = 0;
    if (this.map.tick) this.map.tick(this, dt);
    if (this.stir) {
      S = this.stir; S.t -= dt; dx = S.tx - S.x; dy = S.ty - S.y; d = sqrt(dx * dx + dy * dy); q = d > C.whiskV * dt ? C.whiskV * dt / d : 1;
      S.vx = dx * q / dt; S.vy = dy * q / dt;
      this.bar(S.x, S.y, S.x, S.y, C.whiskR, { vx: S.vx, vy: S.vy, push: 26, mu: 0.1, hit: this.whiskHit || (this.whiskHit = whisker(this)) });
      S.x += S.vx * dt; S.y += S.vy * dt; soft = 0.55; this.shut(0.8); this.stirred = 0.6;
      if (S.t <= 0) { this.stir = null; this.tell('stir', false); }
    }
    g = this.g; this.g *= soft;
    w.wall = this.closed > 0 ? this.wall : null;
    for (i = 0; i < L.length; i++) {
      b = L[i];
      if (b.hot > 0 && !b.raw) b.hot -= dt;
      if (b.busy > 0) b.busy -= dt;
      if (b.r < b.full) b.r = min(b.full, b.r + b.full * 0.26 * dt / 0.14); else if (b.r > b.full) b.r = max(b.full, b.r - b.full * 0.26 * dt / 0.14);
      if (!b.landed) {
        M = this.middle(b); dx = b.x - M[0]; dy = b.y - M[1]; d = dx * dx + dy * dy; b.thick = d < 6 ? C.syrup : 0;
        if (d < 1.2 && b.vx * b.vx + b.vy * b.vy < 6) { b.landed = true; b.thick = 0; this.cooled(b, false); this.tell('land', b, null, 1); }
      } else b.thick = 0;
    }
    w.step(dt);
    this.g = g;
    if (this.q.length) { q = this.q; this.q = []; for (i = 0; i < q.length; i += 2) if (q[i].alive && q[i + 1].alive) this.bake(q[i], q[i + 1]); }
    if (this.star) { this.fuse -= dt; if (this.fuse <= 0) this.nova(); }
    // over the lamps?
    this.worst = 0; L = w.b;
    for (i = 0; i < L.length; i++) {
      b = L[i];
      if (!b.landed || b.k === C.top || b.keep) { b.over = 0; continue; }
      if (this.gap(b) < -C.lip && this.closed <= 0 && !this.star) {
        if (b.vx * b.vx + b.vy * b.vy < 36) { if (b.over === 0) this.tell('eek', b); b.over += dt; }
      } else if (b.over > 0) {
        if (b.over > 1.5) { if (this.t - b.phewed > 4) { b.phewed = this.t; this.phews++; this.score += SCORE.phew * this.mark; this.tell('phew', b, SCORE.phew * this.mark); } b.over = 1.5; }
        b.over = max(0, b.over - dt * 3);
      }
      if (b.over > this.worst) { this.worst = b.over; worst = b; }
    }
    if (this.worst > C.spill && !(this.worst < C.spill + C.grace && this.warmBeside(worst))) this.boilOver(worst);
  };
  function whisker(o) { return function (b) { o.tell('stirred', b); }; }
  /* a last gasp: is anything hot touching it that might yet bake it? */
  O.warmBeside = function (b) {
    var L = this.w.b, i, c, dx, dy, rr;
    for (i = 0; i < L.length; i++) {
      c = L[i]; if (c === b || !(c.hot > 0)) continue;
      dx = c.x - b.x; dy = c.y - b.y; rr = c.r + b.r + 0.15; if (dx * dx + dy * dy < rr * rr) return true;
    }
    return false;
  };
  O.boilOver = function (b) {
    var i, L = this.w.b, v = 0;
    this.over = true; this.loser = b;
    for (i = 0; i < L.length; i++) v += this.C.pts[L[i].k] || 0;
    this.score += v;
    this.tell('spill', b, v);
  };
  O.fill = function () { var a = 0, i, L = this.w.b; for (i = 0; i < L.length; i++) a += L[i].r * L[i].r; return a / (this.R * this.R); };
  /* is anything still glowing? -> how hot */
  O.warmth = function () { var n = 0, i, L = this.w.b; for (i = 0; i < L.length; i++) if (L[i].hot > 0 && !L[i].raw && L[i].n > n) n = L[i].n; return n; };

  // ================================================================ the players
  /* Four ages of player, for the demo behind the title and for finding out
     what a score is worth.  gap: seconds between tosses; sigma: how far they
     miss (radians); tries: how many places they look at; mash: how often they
     just throw; level: what they know about; whisk: how keen on it. */
  B.SKILL = {
    hammer: { gap: [0, 0], sigma: 0, tries: 1, mash: 0, level: 0, whisk: 0, still: 1 },
    child:  { gap: [0.85, 1.45], sigma: 0.20, tries: 7, mash: 0.35, level: 1, whisk: 0.3 },
    player: { gap: [0.85, 1.35], sigma: 0.09, tries: 24, mash: 0.08, level: 2, whisk: 0.7 },
    baker:  { gap: [0.75, 1.10], sigma: 0.045, tries: 60, mash: 0, level: 3, whisk: 1 }
  };
  function Player(o, skill, rng) { this.o = o; this.s = B.SKILL[skill] || skill || B.SKILL.player; this.rng = rng; this.wait = 0.6; this.pair = null; this.l = {}; }
  B.Player = Player;
  Player.prototype.gauss = function () { var s = 0, i; for (i = 0; i < 6; i++) s += this.rng(); return (s - 3) / 0.7071; };
  /* what a place on the ring looks worth to somebody who knows ``L`` things */
  Player.prototype.value = function (a, k, L) {
    var o = this.o, l = o.land(a, k, this.l), M, d, r = o.rOf(k), v, g, i, b, e, dk, B2 = o.w.b;
    if (o.map.value) { v = o.map.value(o, l, k, L); if (v !== undefined) return v; }
    M = o.middle(l); d = sqrt((l.x - M[0]) * (l.x - M[0]) + (l.y - M[1]) * (l.y - M[1])); v = -1.1 * d;                       // low is good
    g = o.rimR(atan2(l.y, l.x)) - sqrt(l.x * l.x + l.y * l.y) - r; if (g < 0.4) v -= (0.4 - g) * 14;                       // but not over the lamps
    if (!l.on) return v + 3;
    if (l.gold) {
      v += 11 + k * 1.5;
      if (L >= 3) for (i = 0; i < B2.length; i++) { b = B2[i]; if (b.k === k + 1 && !b.dud && !b.frost && Math.hypot(b.x - l.x, b.y - l.y) - b.r - o.rOf(k + 1) < 0.3) { v += 7; break; } }
    } else if (L >= 2) {
      dk = l.on.k - k; v += dk < 0 ? dk * 1.5 : dk === 1 ? 2 : 0.6;                                                       // do not bury the small ones
      for (i = 0; i < B2.length; i++) { b = B2[i]; if (b.k === k && !b.dud && !b.frost) { e = Math.hypot(b.x - l.x, b.y - l.y) - b.r - r; if (e < 1.1) v += 6 * (1 - e / 1.6); } }
    }
    return v;
  };
  /* -> the angle they would like to throw from */
  Player.prototype.pick = function () {
    var o = this.o, s = this.s, n = s.tries, off, i, a, k, v, best = o.theta, bv = -1e9, l;
    if (s.still) return 1;
    if (!o.star && this.rng() < s.mash) return o.theta + (this.rng() - 0.5) * (s.level ? 2.4 : TAU);
    if (o.map.hand) n = max(6, n);
    for (off = this.rng() * TAU, i = 0; i < n; i++) {
      a = off + i / n * TAU; k = o.handAt(a); if (!k) continue;
      if (o.star && s.level > 0) { l = o.land(a, k, this.l); v = -Math.hypot(l.x - o.star.x, l.y - o.star.y) - (l.on === o.star ? 0 : 1); }
      else v = this.value(a, k, s.level) + this.rng() * 0.3;
      if (v > bv) { bv = v; best = a; }
    }
    return best;
  };
  /* the pair the whisk would do most for */
  Player.prototype.couple = function () {
    var L = this.o.w.b, best = null, bv = 0, i, j, a, b, v;
    for (i = 0; i < L.length; i++) for (j = i + 1; j < L.length; j++) {
      a = L[i]; b = L[j]; if (!a.k || a.k !== b.k || a.k >= this.o.C.top || a.dud || b.dud) continue;
      v = (a.k + 1) / (2 + Math.hypot(a.x - b.x, a.y - b.y)); if (v > bv) { bv = v; best = [a, b]; }
    }
    return best;
  };
  /* round the middle, if the middle is in the way */
  Player.prototype.way = function (a, b) {
    var da = atan2(a.y, a.x), q = PK.wrapAngle(atan2(b.y, b.x) - da), dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1, s;
    if (abs(q) < 0.9) return [dx / d, dy / d];
    s = q > 0 ? 1 : -1; return [-sin(da) * s * 0.96 + cos(da) * 0.18, cos(da) * s * 0.96 + sin(da) * 0.18];
  };
  Player.prototype.wantsWhisk = function () { var o = this.o; return o.full() && !o.star && this.s.whisk > 0 && (o.worst > 1 || o.fill() > 0.62) && this.rng() < this.s.whisk * 0.08; };
  /* where the finger goes; ``far``: planting it, rather than pushing */
  Player.prototype.stirAt = function (far) {
    var p = this.pair, d, k;
    if (!p || !p[0].alive || !p[1].alive) p = this.pair = this.couple();
    if (!p) return null;
    d = this.way(p[0], p[1]); k = far ? p[0].r + 0.9 : p[0].r * 0.55;
    return [p[0].x - d[0] * k, p[0].y - d[1] * k];
  };
  /* play the rules straight, with nobody watching */
  Player.prototype.step = function (dt) {
    var o = this.o, s = this.s, q, a;
    this.wait -= dt;
    if (o.stir) { q = this.stirAt(); if (q) { o.stir.tx = q[0]; o.stir.ty = q[1]; } return; }
    if (this.wantsWhisk() && (q = this.stirAt(true)) && o.startStir(q[0], q[1])) return;
    if (!o.ready() || this.wait > (o.star && s.level > 0 ? 0.4 : 0)) return;
    a = this.pick() + this.gauss() * s.sigma;
    this.l = this.l || {};
    q = s.still ? null : o.aim(a, this.l); o.theta = a; o.toss(q ? q.a : a, q && q.gold);
    this.wait = o.star && s.level > 0 ? 0.2 + 0.1 * this.rng() : s.gap[0] + this.rng() * (s.gap[1] - s.gap[0]);
  };

  // =============================================================== the proving
  /* n runs of one oven with nobody watching.  skill: a name in B.SKILL.
     -> [{score, t, stars, bakes, tosses, best, hot, cleans, phews, stirs, first}] */
  B.measure = function (id, skill, n, o) {
    var map = PK.mapOf('big_bang_bakery', id) || {}, out = [], i, v, p, cap = o && o.cap || 420, from = o && o.from || 9000;
    for (i = 0; i < (n || 20); i++) {
      v = new Oven(map, from + i, o && o.cfg); p = new Player(v, skill, PK.rng((from + i) * 7 + 3));
      while (!v.over && v.t < cap) { p.step(STEP); v.step(STEP); }
      out.push({ score: v.score, t: v.t, stars: v.stars, bakes: v.bakes, tosses: v.tosses, best: v.best, over: v.over, cleans: v.cleans, phews: v.phews, stirs: v.stirs, whisked: v.whisked,
                 hot: (v.hist[4] || 0) + (v.hist[5] || 0) + (v.hist[6] || 0) + (v.hist[7] || 0) + (v.hist[8] || 0) + (v.hist[9] || 0), first: v.starAt[0] || 0 });
    }
    return out;
  };
  /* The same in words, a line a player, with the marks the house rule gives:
     one star 7,000 ("you let one go"); two, what a good player passes every
     other time; three, what a careful one passes one time in four. */
  B.table = function (id, n, o) {
    var lines = [], q = {};
    function at(l, p) { l = l.slice().sort(function (a, b) { return a - b; }); return l[min(l.length - 1, floor(p * l.length))]; }
    ['hammer', 'child', 'player', 'baker'].forEach(function (s) {
      var L = B.measure(id, s, n, o), sc = L.map(function (r) { return r.score; }), t = L.map(function (r) { return r.t; }), sum = function (k) { return L.reduce(function (a, r) { return a + r[k]; }, 0) / L.length; };
      q[s] = sc;
      lines.push(s + ': score ' + [0.1, 0.25, 0.5, 0.75, 0.9].map(function (p) { return at(sc, p); }).join(' ') + ' | sec ' + [0.1, 0.5, 0.9].map(function (p) { return at(t, p).toFixed(0); }).join(' ') +
        ' | STARS ' + sum('stars').toFixed(1) + ', none ' + Math.round(L.filter(function (r) { return !r.stars; }).length / L.length * 100) + '%, first at ' + at(L.map(function (r) { return r.first || 999; }), 0.5).toFixed(0) +
        ' | bakes ' + sum('bakes').toFixed(0) + ' in ' + sum('tosses').toFixed(0) + ' tosses, hot ' + sum('hot').toFixed(1) + ', clean ' + sum('cleans').toFixed(1) + ', phew ' + sum('phews').toFixed(1) + ', whisk ' + sum('stirs').toFixed(1) +
        ' | points a second ' + at(L.map(function (r) { return r.score / r.t; }), 1).toFixed(0));
    });
    lines.push('marks: 7000 / ' + at(q.player, 0.5) + ' / ' + at(q.baker, 0.75));
    return lines;
  };
  B.STEP = STEP;
})(typeof window !== 'undefined' ? window : globalThis);
