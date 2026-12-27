/* TALL ORDER -- somebody to play it when nobody is: behind the title, in the
   tests, and (with worse eyes) in place of people when the stars are set.

   Ten times a second it imagines standing in two dozen different places,
   plays each forward most of a second with the game's own stack and feet
   (rules.js) and the map's own floor, and goes where it liked it best.  It
   knows nothing about any one map.  A map whose things are met in its own way
   (floor.meet) gives it a hint or two:

     bot: {
       touch: function (S, e, i, M, d, done, L, bot) {},   // imagining thing e at d studs past it: put what it costs
                                                           // (or, below zero, is worth) in done[i]; true if e is yours
       place: function (S, e, s, bot, M) {},               // where to be when it comes: [s, how much it matters] or null;
                                                           // undefined leaves it to the usual
       fuss: function (S, M, bot) {},                      // what a second of being like M costs
       keep: function (S, M) {}, dream: function (S, M, dt) {},   // state of the floor's own it must imagine as well
       tall: 24                                            // be content with this many plates
     }

   ``M`` is what it is imagining: {s, vs, q, vq, n, air, z}.

     var b = new TO.Bot(S, 'average', seed);  var o = b.act(1 / 60);   // -> {want, hup}  */
(function (global) {
  'use strict';
  var PK = global.PK, TO = PK.TO, K = TO.K, D = TO.D, clamp = PK.clamp, sgn = TO.sgn, abs = Math.abs, BODY = TO.BODY, PLATE = TO.PLATE;

  /* How late each of them sees it, how wrong (degrees), how often they decide,
     how far they miss by, how far ahead they look, how often they look away,
     how tall they dare to be.  ``auto`` is the same person with perfect eyes. */
  var PEOPLE = TO.PEOPLE = {
    first: { delay: 0.36, every: 0.34, seeA: 2.6, seeV: 0.30, hand: 0.55, H: 0.55, two: 0, pred: 0, fore: 0, look: 1.3, lapse: 0.25, N: 17, hupMiss: 0.25,
             panic: 0.10, bells: 0.2, greedy: 0.55, careless: 0.35 },
    novice: { delay: 0.31, every: 0.28, seeA: 1.8, seeV: 0.22, hand: 0.38, H: 0.65, two: 0, pred: 0.35, fore: 0.1, look: 1.7, lapse: 0.14, N: 24, hupMiss: 0.10,
              panic: 0.25, bells: 0.5, greedy: 0.6, careless: 0.18 },
    average: { delay: 0.26, every: 0.21, seeA: 1.1, seeV: 0.13, hand: 0.22, H: 0.80, two: 1, pred: 0.75, fore: 0.4, look: 2.2, lapse: 0.06, N: 34, hupMiss: 0.04,
               panic: 0.55, bells: 0.9, greedy: 0.7, careless: 0.07 },
    expert: { delay: 0.20, every: 0.13, seeA: 0.6, seeV: 0.07, hand: 0.12, H: 0.95, two: 1, pred: 1, fore: 0.9, look: 2.8, lapse: 0.015, N: 46, hupMiss: 0.01,
              panic: 0.9, bells: 1, greedy: 0.85, careless: 0.02 },
    auto: { delay: 0, every: 0.1, seeA: 0, seeV: 0, hand: 0, H: 0.95, two: 1, pred: 0, fore: 2, look: 2.8, lapse: 0, N: 32, hupMiss: 0, panic: 1, bells: 0.6,
            greedy: 0.8, careless: 0 }
  };
  var STAND = [-4.6, -3.6, -2.8, -2.0, -1.2, -0.5, 0, 0.5, 1.2, 2.0, 2.8, 3.6, 4.6];

  function Bot(S, who, seed) {
    this.S = S; this.p = typeof who === 'string' ? PEOPLE[who] || PEOPLE.auto : who; this.hint = S.map.bot || {};
    this.r = PK.rng((seed || 1) * 7919 + 13);
    this.N = Math.min(this.p.N, this.hint.tall || 99) * (this.hint.brave || 1);
    this.seen = []; this.next = 0; this.want = 0; this.aim = 0; this.lapse = 0; this.pick = {}; this.hop = {}; this.jump = false;
    this.out = { want: 0, hup: false };
  }
  var B = Bot.prototype;
  function key(e) { return e.id || (e.id = e.nth + '/' + e.beat + e.k + e.side + (e.a || '')); }
  B.g = function () { var a = 0; for (var i = 0; i < 5; i++) a += this.r(); return (a - 2.5) / 0.645; };

  /* is an offer wanted?  By how tall it dares to be; decided once */
  B.wants = function (e) {
    var S = this.S, id = key(e), w = this.pick[id], N = this.N, n = S.n + S.coming.length - S.going.length, o = S.offers[e.k];
    if (w !== undefined) return w;
    if (e.k === 'F' || (o && o.take)) w = n + e.n <= N * 1.1 ? (this.r() < this.p.greedy + 0.25 ? (n < N * 0.8 ? 1.3 : 0.8) : 0.2) : (n + e.n < N * 1.35 ? -0.4 : -1.5);
    else w = n > N * 0.8 ? 1.3 : (n > N * 0.4 ? 0.7 : (n > 6 ? 0.35 + (1 - this.p.greedy) * 0.6 : 0));
    if (o && o.critic && n >= 10) w = 1.4;
    if (this.r() < this.p.careless) w = this.r() < 0.5 ? 0 : -w;
    return (this.pick[id] = w);
  };

  B.act = function (dt) {
    var S = this.S, p = this.p, i, e, tz, id, o = this.out;
    this.seen.push({ s: S.s, vs: S.vs, q: S.q, vq: S.vq, n: S.n, z: S.z, air: S.air });
    if (this.seen.length > 40) this.seen.shift();
    if (S.shoved) { this.aim = this.want = S.s; S.shoved = 0; }
    this.next -= dt; this.lapse -= dt; this.jump = false;
    if (this.next <= 0 && this.lapse <= 0) {
      this.next = p.every * (0.85 + 0.3 * this.r());
      if (this.r() < p.lapse) this.lapse = 0.35;
      this.decide();
    }
    this.want += clamp(this.aim - this.want, -45 * dt, 45 * dt);
    // the hop over a thing right across the road
    for (i = S.at; i < S.list.length; i++) {
      e = S.list[i]; tz = S.eta(e);
      if (tz > 0.9) break;
      if ((e.k !== 'D' && !e.hop) || e.off || tz <= 0) continue;
      id = key(e);
      if (this.hop[id] === undefined) this.hop[id] = this.r() < p.hupMiss ? -1 : 0.16 + (this.g() * 0.05 + 0.02) * (p.delay / 0.26);
      if (this.hop[id] > 0 && tz <= this.hop[id]) { this.jump = true; this.hop[id] = -1; }
    }
    o.want = this.want; o.hup = this.jump;
    return o;
  };

  B.decide = function () {
    var S = this.S, p = this.p, F = S.F, o = this.seen[Math.max(0, this.seen.length - 1 - Math.round(p.delay * 60))], L = TO.Lof(o.n), t, i, self = this;
    var M = { s: o.s, vs: o.vs, s0: o.s, q: o.q, vq: o.vq, n: S.n, z: o.z, air: o.air };
    if (S.n !== o.n) M.q = o.s + (o.q - o.s) * TO.Lof(S.n) / L;
    L = TO.Lof(S.n);
    M.q += this.g() * p.seeA * D * L; M.vq *= 1 + this.g() * p.seeV; M.vq += this.g() * p.seeV * 1.2;
    function up(a, s, m) { return (F.up ? F.up(S, S.t + Math.min(a, p.fore), s, m) * S.hard : 0) + (p.delay === 0 ? S.fidget(S.t + a) : 0); }
    function grav(a) { return F.grav ? F.grav(S, S.t + Math.min(a, Math.max(p.fore, 0.15))) : 1; }
    // it knows what it has already told its feet
    if (p.pred > 0 && p.delay > 0) {
      var T = p.delay * p.pred;
      for (t = 0; t < T; t += 1 / 30) this.imagine(M, 1 / 30, this.want, up(t - T, M.s, M), grav(t - T));
    } else if (p.delay > 0) { M.s0 = M.s; M.q += S.s - M.s; M.s = S.s; }
    M.z = S.z; M.air = S.air;
    var ahead = [], sight = F.sight ? F.sight(S) : 1e9, e, dz;
    for (i = S.at; i < S.list.length; i++) {
      e = S.list[i]; dz = e.z - S.z;
      if (dz > S.v * (p.look + 0.8) || dz > sight) break;
      if (e.off || dz < -4.5 || this.r() < p.careless * 0.4) continue;
      ahead.push(e);
    }
    var tries = STAND.map(function (s) { return [s, s, 0]; }), W = K.W, stay = clamp(this.want, -W, W), under = clamp(M.q, -W, W), sp = TO.spillOf(S.n);
    tries.push([stay, stay, 0], [under, under, 0]);
    if (p.two) [-1, 1].forEach(function (w) {
      [1.2, 2.4].forEach(function (a) { var s = clamp(M.s - w * a, -W, W); tries.push([s, clamp(M.s + w * 2.6, -W, W), 0], [s, clamp(M.s, -W, W), 0]); });
    });
    if (S.cool <= 0 && S.air <= 0 && abs((M.q - M.s) / L) > sp * 0.62 && this.r() < p.panic) {
      var near = clamp(M.s + (M.q - M.s) * 0.6, -W, W);
      tries.push([under, under, 1], [near, near, 1]);
    }
    var best = null, least = 1e9;
    for (i = 0; i < tries.length; i++) {
      var c = this.cost(M, tries[i], ahead, up, grav, sp) + abs(tries[i][0] - this.aim) * 0.12 * (1 + 4 * S.rattle);
      if (c < least) { least = c; best = tries[i]; }
    }
    this.aim = clamp((best || tries[0])[0] + this.g() * p.hand, -W, W);
    if (best && best[2]) this.jump = true;
    void self;
  };
  B.imagine = function (M, dt, want, up, g) {
    var S = this.S, F = S.F, from = M.s, was = M.air, k, x;
    if (M.air > 0) M.air -= dt;
    for (k = 0; k < 2; k++) {
      TO.feetStep(M, dt / 2, want, F, S);
      if (F.drift) { x = F.drift(S, M) * dt / 2; M.s = clamp(M.s + x, -K.W, K.W); }
    }
    M.s0 = from;
    TO.stackStep(M, dt, M.s - from, up, g, F.damp === undefined ? K.C : F.damp);
    if (was > 0 && M.air <= 0) { M.vq *= 0.35; M.q = M.s + (M.q - M.s) * 0.85; }
  };
  B.cost = function (M0, plan, ahead, up, grav, sp) {
    var S = this.S, F = S.F, p = this.p, H = this.hint, dt = 1 / 30, t = 0, cost = 0, L = TO.Lof(M0.n), th = TO.tipOf(M0.n), i, z = S.z, v = S.v, done = {}, sl;
    var M = { s: M0.s, vs: M0.vs, s0: M0.s0, q: M0.q, vq: M0.vq, n: M0.n, air: M0.air, z: S.z }, own = H.keep ? H.keep(S, M0) : null;
    if (own) for (i in own) M[i] = own[i];
    if (plan[2]) { M.air = K.air - K.airN * Math.min(M.n, 60); M.vq *= 0.6; cost += 1.2; }
    while (t < p.H) {
      if (H.dream) H.dream(S, M, dt, t);
      this.imagine(M, dt, t < 0.3 ? plan[0] : plan[1], up(t, M.s, M), grav(t));
      t += dt; z = M.z = S.z + v * t;
      sl = F.up ? F.up(S, S.t + Math.min(t, p.fore), M.s, M) * S.hard : 0;
      var ln = abs((M.q - M.s) / L - sl) / sp;
      if (H.fuss) cost += H.fuss(S, M, this) * dt;
      if (M.air <= 0 && ln > 0.4) cost += Math.pow(ln, 5) * dt * 14;
      if (ln > 1) cost += 60 * dt;
      for (i = 0; i < ahead.length; i++) if (!done[i]) this.touch(ahead[i], i, M, z - ahead[i].z, done, L);
    }
    for (i in done) cost += done[i];
    // how bad is where it ends up?
    var u = (M.q - M.s) / L - up(p.H, M.s, M), cap = u + M.vq / Math.sqrt(K.g * L), need = Math.max(0, abs(cap) - th * 0.7) * L / 0.9, room = K.W - M.s * sgn(cap);
    cost += need * need * 0.5 + (need > room ? 14 + 6 * (need - room) : 0) + abs(M.s) * 0.02;
    // and is it on the way to what comes next?
    for (i = 0; i < ahead.length; i++) {
      if (done[i] !== undefined) continue;
      var left = (ahead[i].z - z) / v;
      if (left < -0.35 || left > p.look) continue;
      var tg = this.place(ahead[i], M.s, M);
      if (tg) cost += tg[1] * Math.pow(Math.max(0, abs(tg[0] - M.s) - 0.3) / (1.6 + left * 3.0), 2) * 5;
    }
    return cost;
  };
  /* somewhere it would rather be when it gets there: [s, how much it matters] */
  B.place = function (e, s, M) {
    var S = this.S, w, b, lo, hi, q = this.hint.place ? this.hint.place(S, e, s, this, M) : undefined, o = S.offers[e.k];
    if (q !== undefined) return q;
    if (o) {
      w = this.wants(e);
      if (w > 0) return s * e.side >= o.reach + 0.3 ? null : [e.side * (o.reach + 0.4), w * 0.8];
      if (w < 0) return s * e.side < o.reach - 0.2 ? null : [e.side * (o.reach - 0.5), -w * 0.6];
      return null;
    }
    switch (e.k) {
      case 'F': e.n = 3; w = this.wants(e); return w <= 0 ? null : [clamp(TO.onto(e) * 2.8 - (M.q - M.s) * 0.5, -K.W, K.W), 0.5];
      case 'B': return this.r() > this.p.bells ? null : [clamp(TO.bellS(e, 0) * 0.8, -3.4, 3.4), 0.25];
      case 'W': return [e.a === '/' ? 0.6 : e.a === '\\' ? -0.6 : 0, 0.8];
      case 'o': lo = TO.onto(e) * 2.6; return abs(s - lo) > 2.2 ? null : [clamp(lo + (s >= lo && lo < 2 ? 2.5 : -2.5), -K.W, K.W), 1];
      case 'D': case '!': return null;
    }
    b = S.block(e);
    if (!b || (b[3] && K.tray + K.pitch * S.n < b[4])) return null;
    lo = b[0] - BODY - 0.3; hi = b[1] + BODY + 0.3;
    if (s < lo || s > hi) return null;
    return lo < -K.W ? [hi, 1.3] : hi > K.W ? [lo, 1.3] : [s - lo < hi - s ? lo : hi, 1.3];
  };
  B.touch = function (e, i, M, d, done, L) {
    var S = this.S, o = S.offers[e.k], s = M.s, w, off, j, b, h = K.pitch * M.n + 0.4;
    if (this.hint.touch && this.hint.touch(S, e, i, M, d, done, L, this)) return;
    function at(y) { return M.s + (M.q - M.s) * y / L; }
    if (o) {
      if (abs(d) < o.deep) { if (s * e.side >= o.reach) done[i] = -this.wants(e) * 3; }
      else if (d >= o.deep) { w = this.wants(e); done[i] = w > 0 ? w * 1.5 : 0; }
      return;
    }
    switch (e.k) {
      case 'F':
        if (d < 0) return;
        e.n = 3; w = this.wants(e); off = abs(at(h) - TO.onto(e) * 2.8); done[i] = off < 1.5 ? -w * (off < 0.5 ? 3 : 2) : 0; return;
      case 'B':
        for (j = 0; j < 5; j++) if (abs(d - (j - 2) * 3.2) < 0.25 && !(e.rung && e.rung[j])) {
          off = abs(at(h) - TO.bellS(e, j)); done[i + 'b' + j] = (off < 1.2 ? -0.7 : Math.min(1, (off - 1.2) * 0.25)) * this.p.bells;
        }
        return;
      case 'o': if (abs(d) < 1.4 && M.air <= 0 && abs(s - TO.onto(e) * 2.6) < 2) done[i] = 7; return;
      case 'D': case '!': return;
      case 'W':
        if (d < 0) return;
        var sl = (e.a === '/' ? 10 : e.a === '\\' ? -10 : 0) * D, wide = e.a === '|' ? 2.9 : 2.3, bad = abs(s) > wide ? 5 : 0;
        for (j = 1; j <= M.n; j += 3) if (abs(at(0.4 + K.pitch * j) - sl * (0.4 + K.pitch * j)) > wide) bad += 1.2;
        done[i] = bad ? Math.min(12, bad) : -2; return;
    }
    b = S.block(e);
    if (!b || abs(d) > b[2] + 0.2) return;
    if (b[3]) {
      if (K.tray + K.pitch * M.n > b[4]) { off = at(b[4] - K.tray); if (off > b[0] - PLATE - 0.2 && off < b[1] + PLATE + 0.2) done[i] = 8; }
    } else if (s > b[0] - BODY - 0.15 && s < b[1] + BODY + 0.15 && !(b[5] && M.air > 0)) done[i] = 9;
  };

  TO.Bot = Bot;
})(typeof window !== 'undefined' ? window : globalThis);
