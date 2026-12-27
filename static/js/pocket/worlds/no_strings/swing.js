/* NO STRINGS -- the swing, the sixteen machines, and the thumb that plays by
   itself.  Rules only: nothing in here is drawn, heard or scored, so all of it
   can be flown a thousand times a second.

   NS.Flight(course, rule, o)   somebody on (or off) a string.  Fixed steps of
                                1/120 s; x runs along the stage, y is up, the
                                point that moves is the shoulders, 3.9 over
                                the soles.
     .press() .release(sec) .tap()   the finger
     .step()                         one step; .p is where that got us
     .on(name, data)                 hears: grab off tap fall jump loop, and
                                     whatever the machine has to say
     .choose() .promise()            which string, and whether to let go

   NS.machines[name]            what makes one show different from the next: a
                                handful of functions over the swing (the list
                                of them is in the guide in no_strings.js)
   NS.Bot(flight, skill, dice, io)  the autopilot, and four pretend children */
(function (global) {
  'use strict';
  var PK = global.PK, NS = PK.NS = PK.NS || {};
  var TAU = Math.PI * 2, sqrt = Math.sqrt, abs = Math.abs, sin = Math.sin, cos = Math.cos, min = Math.min, max = Math.max;
  var clamp = PK.clamp, smooth = PK.smooth;

  var K = NS.K = {
    DT: 1 / 120, G: 46,
    VS: 33,                         // the speed at the bottom of a settled swing
    REACH: 17,                      // how far a string will jump to your hand
    LMIN: 6, LMAX: 13, SHORT: 8,    // the string between fist and rafters; caught this short it takes you right round
    CLEAR: 4.7,                     // nobody is ever swung nearer the boards than this
    STAND: 3.9,                     // shoulders over soles
    TAUT: 0.10,                     // from the touch until the string takes your weight
    TAP: 0.18,                      // a touch shorter than this is a somersault
    HOLDON: 0.10,                   // let go this much too soon and the string waits for the gold
    HOPX: 1.5, HOPY: 3,             // the little leap as you let go
    KEEP: 0.9,                      // how much of a bad catch's jerk becomes swing
    FALLMAX: 46, FLIP: 0.42, FQ: 0.11,
    UP: 0.28, PUSH: 80,             // the servo: how fast a swing settles, and the most it may push
    GOLD: 0.2                       // in reach for this long is a promise worth making
  };
  var EX = NS.EX = 1000;            // extra strings (the red one, a tree with crossed legs) are numbered from here

  /* how long n somersaults take */
  NS.flipTime = function (n) { return n * K.FLIP / (1 + K.FQ * (min(6, n) - 1)); };

  // ================================================================ the flight
  function Flight(course, rule, o) {
    o = o || {};
    var k, s = course.start || [3, 17.5, 14, 6];
    this.c = course; this.S = course.strings; this.X = course.extras || []; this.rule = rule || {}; this.k = {};
    for (k in K) this.k[k] = K[k];
    for (k in this.rule.k) this.k[k] = this.rule.k[k];
    for (k in course.k) this.k[k] = course.k[k];
    this.t = 0; this.n = 0; this.finger = false; this.pressT = -9; this.on = o.on || null; this.over = false;
    this.p = { x: s[0], y: s[1], vx: s[2], vy: s[3], mode: 'fly' }; this.px = s[0]; this.py = s[1];
    this.str = -1; this.last = -1; this.lastT = -9; this.target = -1; this.whip = -9; this.best = 0; this.L = 0; this.want = false; this.wantT = 0;
    this.spin = { q: 0, a: 0 }; this.swan = 0; this.air = 0; this.loop = 0; this.stun = 0; this.falls = 0; this.grabs = 0;
    this.goldM = 0; this.goldI = -1; this.warm = 0; this.white = false; this.fromBoards = false; this.passes = 0; this.still = 0;
    this.m = [];                    // the machine's own state: a flat list of numbers
    this.a_ = [0, 0, 0, 0]; this.b_ = [0, 0, 0, 0]; this.g_ = [0, 0];
    if (this.rule.init) this.rule.init(this);
  }
  var F = Flight.prototype;
  F.emit = function (name, d) { if (this.on) this.on(name, d || {}); };
  F.tie = function (i) { return i >= EX ? this.X[i - EX] : this.S[i]; };
  F.next = function () { return this.S[min(this.S.length - 1, this.best + 1)]; };

  /* which way is down, here: into out ([x, y]) */
  F.grav = function (x, y, t, out) {
    out = out || this.g_;
    if (this.rule.g) this.rule.g(this, x, y, t === undefined ? this.t : t, out); else { out[0] = 0; out[1] = -this.k.G; }
    return out;
  };
  /* where string i hangs from at time t, and how fast that is moving: into out */
  F.anchor = function (i, t, out) {
    var s = this.tie(i), at = i >= EX ? s.anchor : this.rule.anchor;
    out = out || this.a_;
    if (t === undefined) t = this.t;
    if (at) at.call(i >= EX ? s : this.rule, this, s, t, i, out); else { out[0] = s.x; out[1] = s.y; out[2] = 0; out[3] = 0; }
    return out;
  };
  F.floor = function (x, t) { return this.rule.floor ? this.rule.floor(this, x, t === undefined ? this.t : t) : 0; };
  F.open = function (i, t) {
    var s = this.tie(i);
    if (s.gone) return false;
    if (i >= EX) return s.i === this.last && (!s.when || s.when(this));
    return this.blind || this.white || !this.rule.open || this.rule.open(this, s, t === undefined ? this.t : t, i);
  };

  /* The nearest string, looking up and ahead: nearest to a spot 6 on and 9.5
     over you.  A string you have passed, or held a moment ago, is not there. */
  F.choose = function (x, y, t, from, reachK) {
    var R = this.k.REACH * (reachK || 1), hit = -1, bd = 1e9, low = this.rule.above === undefined ? 3 : this.rule.above, i, q, dx, dy, c;
    var a = max(0, this.best - 2), b = min(this.S.length, this.best + 6), behind = !this.fromBoards && y > 9;
    for (i = a; i < b; i++) {
      if (i === from && t - this.lastT < (this.rule.again || 0.6)) continue;
      if (!this.open(i, t)) continue;
      q = this.anchor(i, t, this.b_); dx = q[0] - x; dy = q[1] - y;
      if (dy < low || dx * dx + dy * dy > R * R || (dx < -1.5 && behind)) continue;
      c = sqrt((dx - 6) * (dx - 6) + (dy - 9.5) * (dy - 9.5)) + (i > this.best + 1 ? 3 * (i - this.best - 1) : 0) + (i < this.best ? 5 : 0);
      if (c < bd) { bd = c; hit = i; }
    }
    for (i = 0; i < this.X.length; i++) {
      if (!this.open(EX + i, t)) continue;
      q = this.anchor(EX + i, t, this.b_); dx = q[0] - x; dy = q[1] - y;
      if (dy < min(low, 3) || dx * dx + dy * dy > R * R || dx < -1.5) continue;
      c = sqrt((dx - 6) * (dx - 6) + (dy - 9.5) * (dy - 9.5)) + 0.5 + (this.X[i].dear || 0);
      if (c < bd) { bd = c; hit = EX + i; }
    }
    return hit;
  };
  F.pick = function () { return this.choose(this.p.x, this.p.y, this.t, this.last, this.fromBoards ? 1.35 : 1); };

  // ------------------------------------------------------------- the finger
  F.press = function () {
    if (this.finger || this.over) return;
    this.finger = true; this.pressT = this.t;
    if (this.p.mode === 'boards' && this.stun <= 0) this.jump();
    if (this.p.mode === 'fly') { this.target = this.pick(); this.whip = this.t; }
    if (this.rule.press) this.rule.press(this);
  };
  /* sec: how long it was down, on the clock on the wall */
  F.release = function (sec) {
    if (!this.finger || this.over) return;
    this.finger = false;
    var d = sec === undefined ? this.t - this.pressT : sec;
    if (this.p.mode === 'swing') {
      if (d < this.k.TAP) { this.off(true); this.tap(); } else { this.want = true; this.wantT = this.t; }
    } else {
      this.target = -1;
      if (d < this.k.TAP && this.p.mode === 'fly') this.tap();
    }
    if (this.rule.release) this.rule.release(this, d);
  };
  F.tap = function () {
    if (this.rule.tap && this.rule.tap(this)) return;
    if (this.spin.q < 9) { this.spin.q++; this.emit('tap', { n: this.spin.q }); }
  };
  /* off the boards: a star trap opens under your feet and fires you at the
     next string, as high as that takes */
  F.jump = function () {
    var p = this.p, g = -this.grav(p.x, p.y)[1], a = null, i, q, up;
    for (i = this.best; i < min(this.S.length, this.best + 5) && !a; i++) {
      if (this.S[i].gone || (!this.rule.soon && !this.open(i, this.t))) continue;
      q = this.anchor(i);
      if (q[0] - p.x > 5) a = [q[0], q[1]];
    }
    p.mode = 'fly';
    p.vy = a ? clamp(sqrt(2 * g * max(5, a[1] - 17 - p.y)), 22, 42) : 25;
    up = p.vy / g;
    p.vx = a ? clamp((a[0] - p.x - 9) / up, 9, 26) : 14;
    this.launch();
    this.emit('jump');
  };
  /* thrown by something (a trap, a wave, a slide): the reach is long until a string is in hand */
  F.launch = function () { this.p.mode = 'fly'; this.fromBoards = true; this.last = -1; this.air = 0; if (this.finger) this.pressT = this.t; };

  // ------------------------------------------------------- catch and let go
  F.flips = function () { return Math.floor(this.spin.a + 0.18); };
  F.calm = function () { this.spin.q = this.spin.a = 0; this.swan = 0; this.target = -1; };
  F.grab = function (i) {
    var p = this.p, k = this.k, q = this.anchor(i), s = this.tie(i), nx = p.x - q[0], ny = p.y - q[1], d = sqrt(nx * nx + ny * ny) || 1;
    nx /= d; ny /= d;
    var rx = p.vx - q[2], ry = p.vy - q[3], sp = sqrt(rx * rx + ry * ry), tx = -ny, ty = nx, vt = rx * tx + ry * ty, vr = rx * nx + ry * ny;
    // nothing is lost to the string: what would have been a jerk becomes swing
    vt = (abs(vt) < 0.3 * sp ? 1 : (vt < 0 ? -1 : 1)) * sqrt(vt * vt + k.KEEP * vr * vr);
    p.vx = vt * tx + q[2]; p.vy = vt * ty + q[3];
    p.mode = 'swing'; this.L = max(k.LMIN, d); this.L0 = min(this.L, i >= EX ? K.LMAX : k.LMAX); this.passes = 0; this.back = false;
    var got = { i: i, flips: this.flips(), swan: this.swan, air: this.air, L: this.L, speed: sp, from: this.str };
    this.str = i; this.goldM = 0; this.goldI = -1; this.warm = 0; this.target = -1; this.grabT = this.t; this.fromBoards = false; this.want = false; this.still = 0;
    this.turn = 0; this.th = Math.atan2(nx, -ny); this.spin.q = this.spin.a = 0; this.swan = 0; this.grabs++;
    this.own = i < EX;                        // an extra string is an ordinary one, whatever this show does to the others
    if (i < EX) { if (i > this.best) this.best = i; this.white = false; } else { this.white = true; if (s.onGrab) s.onGrab(this, s); }
    if (this.own && this.rule.onGrab) this.rule.onGrab(this, s, i);
    this.emit('grab', got);
  };
  /* let go; ``quiet`` when it was only ever a tap */
  F.off = function (quiet) {
    var p = this.p, k = this.k, i = this.str, own = this.own, d = { i: i, th: this.theta(), gold: this.isGold(), held: this.t - this.grabT };
    if (!quiet) {
      p.vx += k.HOPX * (p.vx < 0 ? -1 : 1); p.vy += k.HOPY;
      if (own && this.rule.fling) this.rule.fling(this, p);
      d.v = sqrt(p.vx * p.vx + p.vy * p.vy);
    }
    p.mode = 'fly'; this.last = i; this.lastT = this.t; this.str = -1; this.air = 0; this.want = false; this.warm = 0; this.goldM = 0; this.calm();
    if (own && this.rule.onLetGo) this.rule.onLetGo(this, this.S[i], i);
    if (!own && this.X[i - EX].onLetGo) this.X[i - EX].onLetGo(this, this.X[i - EX]);
    if (!quiet) this.emit('off', d);
  };
  F.theta = function () { var q = this.anchor(this.str); return Math.atan2(this.p.x - q[0], q[1] - this.p.y); };
  /* the string this one leads on from */
  F.from = function () { return this.str >= EX ? this.X[this.str - EX].i : this.str; };

  /* Would letting go now, and doing nothing clever, bring the next string to
     hand -- and for how long would it stay there (s)? */
  F.promise = function (p, from) {
    var r = this.rule, own = this.own, k = this.k, v, a, h = 1 / 60;
    if (own && r.promise) { v = r.promise(this, p, from); if (v !== undefined) return v; }
    var nx = this.S[from + 1];
    if (!nx || nx.via) {                      // a wall, the sea, a slide: any good leap will do
      a = this.anchor(this.str); v = Math.atan2(p.x - a[0], a[1] - p.y);
      return p.vx > 0 && v > 0.42 && v < 1.05 && p.vy > 0 ? 0.4 : 0;
    }
    var q = this.q_ || (this.q_ = { x: 0, y: 0, vx: 0, vy: 0 }), m = 0, R = k.REACH * 0.94, R2 = R * R, lo = from + 1, hi = min(this.S.length, from + 4);
    var far = r.horizon || 1.7, low = r.above === undefined ? 4.5 : r.above + 1, t, i, g, dx, dy, any;
    q.x = p.x; q.y = p.y; q.vx = p.vx + k.HOPX * (p.vx < 0 ? -1 : 1); q.vy = p.vy + k.HOPY;
    if (own && r.fling) r.fling(this, q);
    this.goldI = -1;
    for (t = h; t < far; t += h) {
      g = this.grav(q.x, q.y, this.t + t);
      q.vx += g[0] * h; q.vy = max(-k.FALLMAX, q.vy + g[1] * h); q.x += q.vx * h; q.y += q.vy * h;
      if (q.y < this.floor(q.x, this.t + t) + 4.2) break;
      if (t < 0.18) continue;
      any = false;
      for (i = lo; i < hi && !any; i++) {
        if (this.S[i].gone || (!r.soon && !this.open(i, this.t + t))) continue;
        a = this.anchor(i, this.t + t, this.b_); dx = a[0] - q.x; dy = a[1] - q.y;
        if (dy > low && dx > -1 && dx * dx + dy * dy < R2) { any = true; if (this.goldI < 0) this.goldI = i; }
      }
      if (any) m += h;
    }
    return m;
  };
  F.isGold = function () { return this.p.mode === 'swing' && this.goldM >= this.k.GOLD; };

  // ------------------------------------------------------------- one step
  F.step = function () {
    if (this.over) return;
    var p = this.p, k = this.k, r = this.rule, h = k.DT, g, i, f;
    this.px = p.x; this.py = p.y; this.t += h; this.n++;
    if (r.before) r.before(this, h);
    if (p.mode === 'fly') {
      this.air += h;
      if (this.spin.a < this.spin.q) this.spin.a = min(this.spin.q, this.spin.a + h / k.FLIP * (1 + k.FQ * (min(6, this.spin.q) - 1)));
      if (this.finger) {
        if (this.target < 0) {
          i = this.pick();
          if (i >= 0) { this.target = i; this.whip = this.t; this.emit('whip', { i: i }); } else if (this.t - this.pressT > 0.12) this.swan += h;
        }
        if (this.target >= 0 && this.t - this.whip >= k.TAUT && this.t - this.pressT >= k.TAUT) { this.grab(this.target); return this.end(); }
      }
      g = this.grav(p.x, p.y);
      p.vx += g[0] * h; p.vy = max(-k.FALLMAX, p.vy + g[1] * h); p.x += p.vx * h; p.y += p.vy * h;
      f = this.floor(p.x);
      if (p.y <= f + k.STAND && p.vy < 0) this.land(f);
    } else if (p.mode === 'swing') this.swing(h);
    else if (p.mode === 'boards') {
      p.y = this.floor(p.x) + k.STAND; p.vy = 0;
      if (r.onBoards && r.onBoards(this, h)) return this.end();
      if (this.stun > 0) {
        this.stun -= h; p.vx += (6 - p.vx) * min(1, 5 * h);
        if (this.stun <= 0 && this.finger) this.jump();
      } else p.vx += (15 - p.vx) * min(1, 6 * h);
      p.x += p.vx * h;
    } else if (r.mode) r.mode(this, h);
    this.end();
  };
  F.end = function () { if (this.rule.after) this.rule.after(this); };
  F.land = function (f) {
    if (this.rule.land && this.rule.land(this, f)) return;
    var n = this.flips();
    this.p.mode = 'boards'; this.p.y = f + this.k.STAND; this.stun = 0.45; this.falls++; this.air = 0; this.calm();
    this.emit('fall', { flips: n });
  };
  F.swing = function (h) {
    var p = this.p, k = this.k, r = this.rule, i = this.str, s = this.tie(i), own = this.own, from;
    if (own ? r.onHold : s.onHold) { (own ? r : s).onHold(this, s, h, i); if (p.mode !== 'swing') return; }
    if (own && r.motion) r.motion(this, s, h, i); else this.pendulum(h, s, i, own);
    if (p.mode !== 'swing') return;
    if (this.n % 4 === 0) {
      from = this.from(); this.goldM = this.promise(p, from);
      // a thumb is a quarter of a second behind the eye: warm the string up before it shines
      if (this.goldM >= k.GOLD) this.warm = 1; else if (this.n % 8 === 0) this.warm = this.soonGold(from);
    }
    if (this.want && (this.goldM >= k.GOLD || this.t - this.wantT > k.HOLDON)) this.off();
  };
  F.pendulum = function (h, s, i, own) {
    var p = this.p, k = this.k, r = this.rule, q = this.anchor(i), ax = q[0], ay = q[1], avx = q[2], avy = q[3];
    var g = this.grav(p.x, p.y), gx = g[0], gy = g[1], G = sqrt(gx * gx + gy * gy), stays = own && r.keepShort, LMAX = own ? k.LMAX : K.LMAX;
    // slack is taken up, a long string is reeled in, and nobody is dragged along the boards
    var top = min(LMAX, ay - this.floor(ax) - k.CLEAR);
    if (this.L > top) this.L = max(top, this.L - 16 * h); else if (this.L < this.L0 && p.y < ay - 2 && !stays) this.L = min(this.L0, top, this.L + 9 * h);
    var vx = p.vx - avx, vy = p.vy - avy, v = sqrt(vx * vx + vy * vy);
    // the servo: every swing settles to the same energy, whatever you arrived with
    var up = (gy / -G) * (p.y - (ay - this.L)) - (gx / G) * (p.x - ax);
    var Vs = max(k.VS * (1 + 0.08 * min(4, this.passes)), this.L <= k.SHORT && !stays && !(own && r.noLoop) ? sqrt(5.3 * G * this.L) : 0);
    var e = 0.5 * v * v + G * up - 0.5 * Vs * Vs, a = e < 0 ? min(k.PUSH, -e / (max(v, 7) * k.UP)) : -min(k.PUSH, e / (max(v, 7) * k.UP));
    if (v > 0.01) { vx += vx / v * a * h; vy += vy / v * a * h; } else vx += h * 20;
    vx += gx * h; vy += gy * h; p.x += (vx + avx) * h; p.y += (vy + avy) * h;
    q = this.anchor(i, this.t + h);
    var nx = p.x - q[0], ny = p.y - q[1], d = sqrt(nx * nx + ny * ny) || 1, vr;
    nx /= d; ny /= d; vr = vx * nx + vy * ny;
    if (d >= this.L) { p.x = q[0] + nx * this.L; p.y = q[1] + ny * this.L; if (vr > 0) { vx -= vr * nx; vy -= vr * ny; } } else this.L = max(k.LMIN, d);
    p.vx = vx + q[2]; p.vy = vy + q[3];
    if (vx < -1) this.back = true; else if (this.back && vx > 1) { this.back = false; this.passes++; }
    var th = Math.atan2(nx, -ny), dth = th - this.th;
    if (dth > Math.PI) dth -= TAU; if (dth < -Math.PI) dth += TAU;
    this.turn += dth; this.th = th;
    if (abs(this.turn) > TAU) { this.turn = 0; this.loop++; this.emit('loop', { i: i }); }
  };
  /* 0..1: how near the gold is.  Coast on along the swing for a quarter of a
     second, as if nothing pushed, and see when the promise would come. */
  F.soonGold = function (from) {
    var p = this.p, i = this.str, q = this.anchor(i), ax = q[0], ay = q[1], x, y, w, o = this.o_ || (this.o_ = { x: 0, y: 0, vx: 0, vy: 0 }), n, th, om, L, g, t0 = this.t, was = this.goldI, m;
    if (this.own && (this.rule.motion || this.rule.promise)) return 0;
    x = p.x - ax; y = p.y - ay; L = sqrt(x * x + y * y) || 1; th = Math.atan2(x, -y); om = ((p.vx - q[2]) * -y + (p.vy - q[3]) * x) / (L * L);
    if (om <= 0) return 0;
    for (n = 1; n <= 6; n++) {
      w = 1 / 24; g = this.grav(p.x, p.y); om += (g[1] * sin(th) + g[0] * cos(th)) / L * w; th += om * w;
      if (n % 2) continue;
      o.x = ax + q[2] * n * w + sin(th) * L; o.y = ay - cos(th) * L; o.vx = om * L * cos(th) + q[2]; o.vy = om * L * sin(th) + q[3];
      this.t = t0 + n * w; m = this.promise(o, from); this.t = t0;
      if (m >= this.k.GOLD) { this.goldI = was; return 1 - n * w / 0.3; }
    }
    this.goldI = was;
    return 0;
  };
  NS.Flight = Flight;

  // ============================================================== the machines
  /* What each show does to the swing.  Every one is a few functions over a
     Flight (w); w.m is the machine's own state, a flat list of numbers.  The
     names of them, and when each is called, are in the guide. */
  var M = NS.machines = {};
  function zeros(n) { var a = []; while (n--) a.push(0); return a; }
  /* pay for whatever somebody was turning when a machine caught them */
  function landed(S, d, lit, k, claps) {
    var f = min(9, d.flips || 0);
    if (f > 0) { S.count('flips', d.flips); S.most(d.flips); S.trick('f' + f, S.P.pFlip[f] * (k || 1), S.P.FLIP[f] * (claps || 1), lit, f); }
    return f;
  }

  /* 1. Nobody's Watching: nothing but the swing. */
  M.plain = {};

  /* 2. Trees are children.  Swing on one and he trots along with you. */
  M.trees = {
    WALK: 9, FAR: 16, SPEED: 79,
    init: function (w) { w.m = zeros(80); },
    anchor: function (w, s, t, i, o) { o[0] = s.x + (s.tree ? w.m[i] : 0); o[1] = s.y; o[2] = s.tree && w.str === i ? w.m[this.SPEED] : 0; o[3] = 0; },
    onGrab: function (w) { w.m[this.SPEED] = 0; },
    onHold: function (w, s, h, i) {
      if (!s.tree) return;
      var v = w.m[i] < this.FAR ? this.WALK : 0, dv = clamp(v - w.m[this.SPEED], -40 * h, 26 * h);
      w.m[this.SPEED] += dv; w.p.vx += dv; w.m[i] += w.m[this.SPEED] * h;
    }
  };

  /* 3. The sea is cardboard, and it rolls.  Land on it and you surf: you slide
     to the crest, and a leap from the crest is a big one.
     m: [how far off the crest, since when] */
  M.sea = {
    A: 2.6, LEN: 34, C: 21, Y: 3.2,
    init: function (w) { w.m = [0, 0]; },
    at: function (x, t) { return this.Y + this.A * sin(TAU * (x - this.C * t) / this.LEN); },
    floor: function (w, x, t) { return this.at(x, t); },
    land: function (w) {
      var p = w.p, o = ((p.x - this.C * w.t) / this.LEN) % 1 - 0.25, d = { flips: w.flips(), vy: p.vy };
      o -= Math.round(o);
      w.m[0] = o * this.LEN; w.m[1] = w.t; p.mode = 'surf'; w.calm();
      if (w.finger) w.pressT = w.t;
      w.emit('surf', d);
      return true;
    },
    mode: function (w, h) {
      var p = w.p, x = p.x, c;
      w.m[0] *= Math.exp(-3.2 * h);
      c = (Math.round((p.x - w.m[0] - this.C * w.t) / this.LEN - 0.25) + 0.25) * this.LEN + this.C * w.t;
      p.x = c + this.C * h + w.m[0]; p.vx = (p.x - x) / h; p.y = this.at(p.x, w.t) + w.k.STAND; p.vy = 0;
      // still holding on: he leaps for the next ring by himself
      if (w.finger && w.t - w.m[1] > 0.4 && abs(w.m[0]) < 2.4 && w.n % 6 === 0 && this.can(w)) { w.pressT = w.t; this.press(w); }
    },
    press: function (w) {
      var p = w.p, near = 1 - min(1, abs(w.m[0]) / 9);
      if (p.mode !== 'surf') return;
      p.vy = 25 + 9 * near; p.vx = 25; w.launch(); w.emit('leap', { near: near });
    },
    /* would a leap from here bring a ring to hand? */
    can: function (w) {
      var x = w.p.x, y = w.p.y, vy = 32, h = 1 / 30, t, i;
      for (t = 0; t < 1.15; t += h) {
        vy -= w.k.G * h; y += vy * h; x += 25 * h;
        if (t > 0.1) { i = w.choose(x, y, w.t + t, -1, 1.25); if (i >= 0 && i > w.best - 1) return true; }
        if (vy < 0 && y < 9) return false;
      }
      return false;
    },
    event: function (S, name, d, lit) {
      if (name === 'surf') { S.count('surfs'); landed(S, d, lit); S.clap(3); }
      if (name === 'leap' && d.near > 0.75) { S.count('crests'); S.trick('crest', 150, 5, false); }
    },
    botThink: function (w, b) {
      if (w.p.mode !== 'surf') return false;
      var u = w.t - w.m[1], first = b.skill === 'first';
      if (w.finger) { if (u < 0.05) b.up(); return true; }
      if (u > (first ? 0.45 : 0.3) && abs(w.m[0]) < (first ? 5 : 1.8) && this.can(w)) b.down();
      return true;
    }
  };

  /* 4. Strings of sausages, and a dog at the top.  From a quarter of a second
     on he eats one every 0.27 s, and up you go.  After every climb there is a
     helter-skelter: whatever comes down near it goes round it.
     m: [string gone?, ...; 80: caught this long, or slid from x; 81: eaten, or
     from y; 82: sliding since; 83: the way out] */
  M.sausages = {
    keepShort: true, k: { LMIN: 2.6 },
    FIRST: 0.25, EACH: 0.27, LIFT: 1.7, N: 6, EXIT: 34, RIDE: 1.3,
    init: function (w) { w.m = zeros(84); },
    open: function (w, s, t, i) { return !w.m[i]; },
    before: function (w) {
      var p = w.p, nx = w.S[w.best + 1], a, d;
      if (p.mode !== 'fly' || (w.last !== w.best && w.last < EX) || !nx || !nx.via) return;
      a = w.S[w.best];
      if (p.vy < 0 && p.x > a.x + 9 && p.y < a.y + 3) {
        d = { flips: w.flips() };
        p.mode = 'slide'; w.m[80] = p.x; w.m[81] = p.y; w.m[82] = w.t; w.m[83] = a.x + this.EXIT; w.calm(); w.emit('slide', d);
      }
    },
    mode: function (w) {
      var p = w.p, u = min(1, (w.t - w.m[82]) / this.RIDE), e = u * u * (3 - 2 * u);
      p.x = w.m[80] + (w.m[83] - w.m[80]) * e; p.y = w.m[81] + (7 - w.m[81]) * e;
      if (u >= 1) { p.vx = 25; p.vy = 29; w.launch(); w.emit('out'); }
    },
    onGrab: function (w) { w.m[80] = w.L; w.m[81] = 0; },
    onHold: function (w, s, h, i) {
      var n = max(0, Math.floor((w.t - w.grabT - this.FIRST) / this.EACH) + 1), want, p = w.p;
      if (n > w.m[81]) { w.m[81] = n; if (n <= this.N) w.emit('munch', { n: n, i: i }); }
      want = max(2.6, min(w.m[80], w.k.LMAX) - this.LIFT * min(n, this.N));
      if (w.L > want) w.L = max(want, w.L - 13 * h);
      if (n > this.N) { w.m[i] = 1; w.off(true); p.vx = 15; p.vy = 22; w.finger = false; w.emit('boop', { i: i }); }
    },
    onLetGo: function (w, s, i) { w.m[i] = 1; },
    event: function (S, name, d, lit) {
      if (name === 'slide') { S.count('slides'); landed(S, d, lit); S.clap(3); }
      if (name === 'boop') { S.count('boops'); S.trick('boop', 100, 4, false); }
    },
    botThink: function (w, b) { if (w.p.mode !== 'slide') return false; if (w.finger) b.up(); return true; }
  };

  /* 5. Where the Moon is up, gravity is 0.43 of itself, and a string may be
     caught from any side, even from above. */
  M.moon = {
    horizon: 2.8, above: -9, LOW: 0.43, EDGE: 14,
    up: function (w, x) {
      var k = 0, z = w.c.moon || [], i;
      for (i = 0; i < z.length; i++) k = max(k, min(smooth((x - z[i][0]) / this.EDGE), smooth((z[i][1] - x) / this.EDGE)));
      return k;
    },
    g: function (w, x, y, t, o) { o[0] = 0; o[1] = -w.k.G * (1 - (1 - this.LOW) * this.up(w, x)); }
  };

  /* 6. Knicker elastic: down one side of a U and up the other, one way in two
     beats.  m: [f, and how far off the U you were as you took hold (x, y), when, how tall] */
  M.pants = {
    k: { REACH: 21, LMAX: 20 }, X: 9.5, Y: 5.4, LOW: 13.5,
    init: function (w) { w.m = [0, 0, 0, -9, this.Y]; },
    om: function (w) { return Math.PI / (2 * 60 / (w.c.pbpm || w.c.bpm)); },
    onGrab: function (w, s) {
      var p = w.p, f = Math.asin(clamp((p.x - s.x) / this.X, -0.98, 0.98)), Y = clamp(4.6 + 0.05 * max(0, -p.vy), 4.6, 6.6);
      w.m[0] = f; w.m[1] = p.x - s.x - this.X * sin(f); w.m[2] = p.y - (s.y - this.LOW + Y - Y * cos(2 * f)); w.m[3] = w.t; w.m[4] = Y;
    },
    motion: function (w, s, h) {
      var p = w.p, o = this.om(w), f = w.m[0] += o * h, e = smooth(1 - (w.t - w.m[3]) / 0.26), Y = w.m[4];
      p.x = s.x + this.X * sin(f) + w.m[1] * e; p.y = s.y - this.LOW + Y - Y * cos(2 * f) + w.m[2] * e;
      p.vx = this.X * cos(f) * o; p.vy = 2 * Y * sin(2 * f) * o; w.L = PK.dist2(p.x, p.y, s.x, s.y);
    },
    fling: function (w, p) { if (p.vx > 0) p.vx += 3; }
  };

  /* 7. The Flying Nans.  She hangs from her bar by the knees, you hang from her
     hands, and she keeps time: there and back is four beats.
     m: [how far off her hands you were (x, y), since when] */
  M.nans = {
    k: { REACH: 15, GOLD: 0.15 }, A: 12, PHI: 0.72, ARMS: 6, NET: 29,
    init: function (w) { w.m = [0, 0, -9]; },
    om: function (w) { return TAU / (4 * 60 / w.c.bpm); },
    swingOf: function (w, s, t) { return this.PHI * sin(this.om(w) * t + s.ph); },
    anchor: function (w, s, t, i, o) {
      var m = this.om(w), a = m * t + s.ph, f = this.PHI * sin(a), df = this.PHI * cos(a) * m, sn = sin(f), cs = cos(f);
      o[0] = s.x + this.A * sn; o[1] = s.y - this.A * cs; o[2] = this.A * cs * df; o[3] = this.A * sn * df;
    },
    body: function (w, s, t, o) {
      var f = 1.3 * this.PHI * sin(this.om(w) * (t - 0.1) + s.ph);
      this.anchor(w, s, t, 0, o); o[0] += this.ARMS * sin(f); o[1] -= this.ARMS * cos(f);
      return o;
    },
    onGrab: function (w, s) { var q = this.body(w, s, w.t, w.a_); w.m[0] = w.p.x - q[0]; w.m[1] = w.p.y - q[1]; w.m[2] = w.t; },
    motion: function (w, s, h) {
      var p = w.p, e = smooth(1 - (w.t - w.m[2]) / 0.22), a = this.body(w, s, w.t, w.a_), b = this.body(w, s, w.t - h, w.b_);
      p.x = a[0] + w.m[0] * e; p.y = a[1] + w.m[1] * e; p.vx = (a[0] - b[0]) / h; p.vy = (a[1] - b[1]) / h; w.L = this.ARMS;
    },
    fling: function (w, p) { if (p.vx > 2) { p.vx += 7; p.vy += 9; } },
    land: function (w) {                      // a doily: not a heap, a bounce, until somebody has you
      var p = w.p, d = { flips: w.flips(), net: 1 };
      w.falls++; w.calm(); p.y = w.k.STAND + 0.05; p.vy = this.NET; p.vx = clamp(p.vx, 6, 14); w.launch(); w.emit('fall', d);
      return true;
    }
  };

  /* 8. Nobody mention the elephant: the stage tips towards wherever he is,
     downhill until you pass him and uphill after. */
  M.elephant = {
    TILT: 0.23, TURN: 13,
    tilt: function (w, x) {
      var E = w.c.eleph || [], T = this.TILT, t, a = null, b = null, i;
      for (i = 0; i < E.length; i++) { if (E[i] <= x) a = E[i]; else { b = E[i]; break; } }
      if (a === null && b === null) return 0;
      if (a === null) t = T * smooth((x - (b - 95)) / 70); else if (b === null) t = -T * smooth(((a + 95) - x) / 70); else t = -T * cos(Math.PI * (x - a) / (b - a));
      if (a !== null && x - a < this.TURN) t *= (x - a) / this.TURN;
      if (b !== null && b - x < this.TURN) t *= (b - x) / this.TURN;
      return t;
    },
    g: function (w, x, y, t, o) { var a = this.tilt(w, x); o[0] = w.k.G * sin(a); o[1] = -w.k.G * cos(a); }
  };

  /* 9. Soup.  You cannot fall into it, only dive: the deeper in, the higher out,
     and holding on takes you deeper.  m: [since, how hard, held for, vx, x, how deep] */
  M.soup = {
    Y: 3.5, UNDER: 0.62,
    init: function (w) { w.m = zeros(6); },
    floor: function (w) { return this.Y - w.k.STAND; },
    land: function (w) {
      var p = w.p, d = { flips: w.flips(), v: -p.vy, held: w.finger };
      w.m[0] = w.t; w.m[1] = min(46, -p.vy); w.m[2] = 0; w.m[3] = clamp(p.vx, 16, 26); w.m[4] = p.x; w.m[5] = 0; p.mode = 'soup'; w.calm(); w.emit('splash', d);
      return true;
    },
    mode: function (w, h) {
      var p = w.p, u = (w.t - w.m[0]) / this.UNDER, held, depth;
      if (w.finger) w.m[2] += h;
      held = clamp(w.m[2] / 0.4, 0, 1); depth = w.m[5] = w.m[1] * (0.10 + 0.13 * held);
      p.x += w.m[3] * 0.8 * h; p.y = this.Y - depth * sin(Math.PI * clamp(u, 0, 1)); p.vx = w.m[3]; p.vy = 0;
      if (u >= 1) { p.y = this.Y + 0.1; p.vy = 21 + 1.75 * depth; p.vx = w.m[3] + 2; w.launch(); w.pressT = w.t; w.emit('pop', { depth: depth, held: held }); }
    },
    event: function (S, name, d, lit) {
      if (name === 'splash') { S.count('dives'); if (d.flips > 0) landed(S, d, lit, 1.5, 1.2); else S.trick('d0', 60, 2, lit); }
      if (name === 'pop' && d.depth > 7.5) { S.count('deep'); S.trick('deep', 200, 5, false); }
    },
    botThink: function (w, b) {
      if (w.p.mode !== 'soup') return false;
      var t = w.t - w.m[0];
      if (t < 0.5 && !w.finger && (b.skill !== 'first' || t > 0.25)) b.down();
      if (t >= 0.56 && w.finger) b.up();
      return true;
    }
  };

  /* 10. Sawn in half: your legs run along underneath and jump when you tap.
     m: [when they last jumped, hats passed, hopped, tripped] */
  M.legs = {
    AIR: 0.62,
    init: function (w) { w.m = [-9, 0, 0, 0]; },
    tap: function (w) { w.m[0] = w.t; w.emit('legjump'); return false; },
    after: function (w) {
      var H = w.c.hats || [];
      while (w.m[1] < H.length && w.p.x >= H[w.m[1]]) {
        w.m[1]++;
        if (w.t - w.m[0] < this.AIR) { w.m[2]++; w.emit('hop', { i: w.m[1] - 1 }); } else { w.m[3]++; w.emit('trip', { i: w.m[1] - 1 }); }
      }
    },
    event: function (S, name) {
      if (name === 'hop') { S.count('hops'); S.points(200); S.clap(4); }
      if (name === 'trip') { S.count('trips'); S.clap(-22); S.seen = ''; }
    },
    flipsFor: function (w, b, n) {
      var next = (w.c.hats || [])[w.m[1]];
      if (next !== undefined && next - w.p.x < 34 && next > w.p.x && n < 1) return b.r.chance(b.skill === 'first' ? 0.55 : 0.95) ? 1 : 0;
    }
  };

  /* 11. It's behind you: the Hand comes the other way, and has to find you
     head over heels.  m: [when you last tapped, how many times you have met] */
  M.panto = {
    init: function (w) { w.m = [-9, 0]; },
    tap: function (w) { w.m[0] = w.t; return false; },
    after: function (w) {
      var H = w.c.meets || [], s = w.spin;
      while (w.m[1] < H.length && w.p.x >= H[w.m[1]]) {
        w.m[1]++;
        w.emit(w.p.mode === 'fly' && s.q > 0 && (s.a < s.q || w.t - w.m[0] < 0.5) ? 'slip' : 'clip', { i: w.m[1] - 1 });
      }
    },
    event: function (S, name) {
      if (name === 'slip') { S.count('slips'); S.points(500); S.clap(10); }
      if (name === 'clip') { S.count('clips'); S.clap(-30); S.D -= 12; }
    },
    flipsFor: function (w, b, n) {
      var next = (w.c.meets || [])[w.m[1]];
      if (next !== undefined && next - w.p.x < 34 && next > w.p.x && n < 1) return b.r.chance(b.skill === 'first' ? 0.6 : 0.96) ? 1 : 0;
    }
  };

  /* 12. Quiet, please: a wind that is not there -- and it is. */
  M.mimes = {
    WIND: 11, EDGE: 14,
    wind: function (w, x) {
      var g = 0, z = w.c.wind || [], i;
      for (i = 0; i < z.length; i++) g += z[i][2] * min(smooth((x - z[i][0]) / this.EDGE), smooth((z[i][1] - x) / this.EDGE));
      return g;
    },
    g: function (w, x, y, t, o) { o[0] = this.WIND * this.wind(w, x); o[1] = -w.k.G; }
  };

  /* 13. The people in black: every somersault flips the lamp, and only the lit
     colour is there.  m: [the lamp: 0 pink, 1 green] */
  M.black = {
    soon: true,
    init: function (w) { w.m = [0]; },
    open: function (w, s) { return s.col === undefined || s.col === w.m[0]; },
    onGrab: function (w, s) { if (s.col !== undefined) w.m[0] = s.col; },
    tap: function (w) { w.m[0] = 1 - w.m[0]; w.white = false; w.emit('lamp', { c: w.m[0] }); return false; },
    land: function (w) { var s = w.next(); if (s.col !== undefined && s.col !== w.m[0]) { w.m[0] = s.col; w.emit('lamp', { c: s.col, by: 'itself' }); } return false; },
    flipsFor: function (w, b, n) {
      var s = w.next(), need;
      if (s.col === undefined) return undefined;
      need = s.col === w.m[0] ? 0 : 1;
      if (b.skill === 'first' && b.r.chance(0.12)) need = 1 - need;
      while (n > 0 && n % 2 !== need) n--;
      return n % 2 !== need ? need : n;
    }
  };

  /* 14. One string, on a trolley, on a rail.  Let go and you throw it on ahead:
     flat and early goes far, late and high hardly moves it.
     m: [trolley's x when it was thrown, how far it is going, when] */
  M.potato = {
    noLoop: true, again: 0.22, k: { REACH: 18 }, THROW: 3.1, TAU: 0.55, ROLL: 7, Y: 34, WAVE: 170,
    init: function (w) { w.m = [w.S[0].x, 0, 0]; },
    rail: function (w, x) { return this.Y + (w.c.hill || 0) * sin(TAU * x / this.WAVE); },
    slope: function (w, x) { return (w.c.hill || 0) * TAU / this.WAVE * cos(TAU * x / this.WAVE); },
    place: function (w, t) { var u = max(0, t - w.m[2]); return w.m[0] + w.m[1] * (1 - Math.exp(-u / this.TAU)) + this.ROLL * u; },
    speed: function (w, t) { return w.m[1] * Math.exp(-max(0, t - w.m[2]) / this.TAU) / this.TAU + this.ROLL; },
    anchor: function (w, s, t, i, o) {
      var x = this.place(w, t), v = this.speed(w, t);
      o[0] = x; o[1] = this.rail(w, x); o[2] = v; o[3] = v * this.slope(w, x);
    },
    onGrab: function (w) { var v = this.speed(w, w.t); w.m[0] = this.place(w, w.t); w.m[1] = 0; w.m[2] = w.t; w.p.vx -= v - this.ROLL; },
    onLetGo: function (w) { w.m[0] = this.place(w, w.t); w.m[1] = max(10, this.THROW * max(4, w.p.vx) * this.TAU); w.m[2] = w.t; },
    land: function (w) { w.m[0] = w.p.x + 13; w.m[1] = 0; w.m[2] = w.t; return false; },
    onBoards: function (w) { w.m[0] = w.p.x + 11; w.m[2] = w.t; },
    promise: function (w, p) {
      var k = w.k, h = 1 / 60, x = p.x, y = p.y, vx = p.vx + k.HOPX, vy = p.vy + k.HOPY, x0 = this.place(w, w.t), m = 0, D, t, ax, dx, dy;
      if (p.vx < 0) return 0;
      D = max(10, this.THROW * max(4, vx) * this.TAU);
      for (t = h; t < 1.7; t += h) {
        vy -= k.G * h; y += vy * h; x += vx * h;
        if (y < 4.2) break;
        if (t < 0.3) continue;
        ax = x0 + D * (1 - Math.exp(-t / this.TAU)) + this.ROLL * t; dx = ax - x; dy = this.rail(w, ax) - y;
        if (dy > 4.5 && dx > -1 && sqrt(dx * dx + dy * dy) < k.REACH * 0.94) m += h;
      }
      return m;
    }
  };

  /* 16. Straight up.  For the swing it is a course like any other whose floor
     climbs with it, 27 under the strings; the walls fold it when it is drawn. */
  M.climb = {
    UNDER: 27,
    floor: function (w, x) {
      var S = w.S, a = S[0], b = S[S.length - 1], i;
      for (i = 1; i < S.length; i++) if (S[i].x > x) { b = S[i]; a = S[i - 1]; break; }
      return a.y + (b.y - a.y) * (b.x === a.x ? 0 : clamp((x - a.x) / (b.x - a.x), 0, 1)) - this.UNDER;
    }
  };
  /* which one each show runs on (Improv Night asks scene by scene) */
  NS.MACHINE_OF = { nobody_watching: 'plain', tree_number_four: 'trees', cardboard_mary: 'sea', sausages: 'sausages', barrys_moon: 'moon', emperors_pants: 'pants',
    flying_nans: 'nans', nobody_mention: 'elephant', soup_ballet: 'soup', sawn_in_half: 'legs', behind_you: 'panto', quiet_please: 'mimes', people_in_black: 'black',
    potato: 'potato', whos_pulling_his: 'climb' };

  // ============================================================ the listings
  /* A scene as it is printed in scores.js, made into something to fly. */
  NS.course = function (sc, bpm, machine) {
    var c = { bpm: bpm, start: sc.start || [3, 17.5, 14, 6], hand: sc.hand || 0, extras: [], lights: [], roses: [], say: sc.say, machine: sc.machine || sc.say || machine }, k;
    for (k in sc) if (c[k] === undefined) c[k] = sc[k];
    function nums(text) { return (text || '').trim().split(/\s+/).filter(Boolean).map(function (q) { return q.split(',').map(Number); }); }
    c.strings = sc.strings.trim().split(/\s+/).map(function (q, i) {
      var m = /^([\d.]+),([\d.]+)(~?)(t?)([pg]?)$/.exec(q), s = { x: +m[1], y: +m[2] };
      if (m[3]) s.via = 1;
      if (m[4]) s.tree = 1;
      if (m[5]) s.col = m[5] === 'g' ? 1 : 0;
      if (c.machine === 'nans') s.ph = -2.97 - 1.5 * Math.PI * i;
      return s;
    });
    c.lights = nums(sc.light).map(function (q) { return { x: q[0], y: q[1] }; });
    c.roses = nums(sc.roses).map(function (q) {
      var pts = [], i, u;
      for (i = 0; i < 7; i++) { u = i / 6; pts.push({ x: q[0] + (q[3] - q[0]) * u, y: q[1] * (1 - u) * (1 - 2 * u) + 4 * q[2] * u * (1 - u) + q[4] * u * (2 * u - 1), got: 0 }); }
      return { pts: pts, n: 0 };
    });
    c.wall = sc.wall || c.strings[c.strings.length - 1].x + 20;
    c.last = c.strings[c.strings.length - 1].x;
    return c;
  };

  // ============================================================== the autopilot
  /* The gold does the work: let go when the string shines, press when a ring
     is lit.  It looks at nothing a player cannot see, and it plays with the
     player's own finger (io.down, io.up).  Skill: 'auto' plays clean, 'demo'
     like a good thumb, and 'first' 'regular' 'good' 'expert' are the pretend
     children the stars are measured with:
       react  late by, sec     jit  give or take      press  the same for reaching
       miss   lets go without looking, one string in so many
       want   the most somersaults it dares, p how often it tries */
  NS.SKILLS = {
    auto: { react: 0, jit: 0, press: 0, miss: 0, want: 9, p: 1, pro: 1 },
    demo: { react: 0.01, jit: 0.025, press: 0.025, miss: 0, want: 5, p: 0.9, pro: 1 },
    first: { react: 0.06, jit: 0.11, press: 0.12, miss: 0.10, want: 1, p: 0.35 },
    regular: { react: 0.03, jit: 0.055, press: 0.07, miss: 0.03, want: 2, p: 0.75 },
    good: { react: 0.02, jit: 0.04, press: 0.05, miss: 0.015, want: 4, p: 0.9, good: 1 },
    expert: { react: 0.01, jit: 0.025, press: 0.035, miss: 0.006, want: 9, p: 0.96, pro: 1 }
  };
  function Bot(skill, r, io) {
    this.skill = skill; this.b = NS.SKILLS[skill] || NS.SKILLS.auto; this.r = r; this.io = io; this.w = null; this.at = null; this.taps = []; this.mode = ''; this.rush = 1; this.blind = null;
  }
  Bot.prototype.gauss = function () { var u = 0, i; for (i = 0; i < 12; i++) u += this.r(); return u - 6; };
  Bot.prototype.down = function () { this.io.down(); };
  Bot.prototype.up = function () { this.io.up(); };
  /* a flight to look after; ``seen`` tells what trick the house has just had */
  Bot.prototype.mind = function (w, seen) { this.w = w; this.seen = seen; this.mode = ''; this.at = null; this.taps = []; this.blind = null; };
  /* before every step */
  Bot.prototype.think = function () {
    var w = this.w, p = w.p, b = this.b, k = this.rush, q, into;
    if (p.mode !== this.mode) {
      this.mode = p.mode; this.at = null; this.taps.length = 0; this.t0 = w.t;
      if (p.mode === 'fly' && !w.finger) this.plan();
    }
    while (this.taps.length && w.t >= this.taps[0][0]) { q = this.taps.shift(); if (q[1]) this.down(); else this.up(); }
    if (this.taps.length) return;
    if (w.rule.botThink && w.rule.botThink(w, this)) return;
    if (p.mode === 'swing') {
      if (this.at === null) {
        if (this.blind === null) this.blind = this.r.chance(b.miss * k);
        if (w.isGold() || (this.blind && w.theta() > 0.1)) {
          into = 0.05 + (b.react + (k - 1) * 0.05) * k;
          this.at = w.t + max(0, into + this.gauss() * b.jit * k * (this.blind ? 3 : 1));
        }
      } else if (w.t >= this.at) { this.up(); this.blind = null; this.at = 1e9; }
    } else if (p.mode === 'fly') {
      if (w.finger) return;
      if (this.at === null) this.plan();
      if (w.t >= this.at) this.down();
    } else if (p.mode === 'boards') {
      if (w.finger && w.stun > 0) this.up();
      if (w.stun <= 0 && !w.finger && w.t - this.t0 > 0.5 + b.react * 2) this.down();
    }
  };
  /* when will a string be in reach?  Press then; before that, as many
     somersaults as fit */
  Bot.prototype.plan = function () {
    var w = this.w, p = w.p, b = this.b, k = w.k, P = NS.P, h = 1 / 60, x = p.x, y = p.y, vx = p.vx, vy = p.vy, T = null, last = 0, t, i, g, n = 0, tt = 0, q, dur, f, at, gap;
    w.blind = !!w.rule.soon;
    for (t = 0; t < 2.2; t += h) {
      i = w.choose(x, y, w.t + t, w.last, w.fromBoards ? 1.35 : 1);
      if (i >= 0 && (i > w.last || w.last >= EX || w.rule.again)) { if (T === null) T = t; last = t; } else if (T !== null) break;
      g = w.grav(x, y, w.t + t); vx += g[0] * h; vy = max(-k.FALLMAX, vy + g[1] * h); x += vx * h; y += vy * h;
      if (y < w.floor(x, w.t + t) + 4) break;
    }
    w.blind = false;
    if (T === null) { this.at = w.t + 0.3; return; }
    var room = max(0, last - T), press = T + min(room * 0.45, 0.16), want = min(b.want, 9), marg = b.pro ? 0.02 : b.good ? 0.05 : 0.1;
    var late = this.skill === 'auto' ? T + max(0, room - 0.2) : b.pro ? T + max(0, room - 0.14) : b.good ? T + max(0, room - 0.2) * 0.8 : press;
    if (!this.r.chance(b.p)) want = 0;
    for (q = 1; q <= want; q++) {
      dur = NS.flipTime(q) + 0.06 + 0.02 * q;
      if (dur + marg >= late + k.TAUT) break;
      n = q; tt = dur;
    }
    // they have just seen that one
    if (n > 1 && (b.pro || b.good) && this.seen && this.seen() === 'f' + n && P.pFlip[n] * 0.5 < P.pFlip[n - 1]) { n--; tt = NS.flipTime(n) + 0.06 + 0.02 * n; }
    if (w.rule.flipsFor) { f = w.rule.flipsFor(w, this, n); if (f !== undefined) n = f; tt = n > 0 ? NS.flipTime(n) + 0.06 : 0; }
    this.at = w.t + max(press, n ? min(late, tt) : 0) + (b.press ? this.gauss() * b.press * this.rush * 0.6 + 0.01 : 0);
    gap = this.skill === 'auto' ? 0.09 : 0.12; at = w.t + 0.05 + b.react;
    for (q = 0; q < n; q++) { this.taps.push([at, 1], [at + 0.05, 0]); at += gap; }
    if (n) this.at = max(this.at, at + 0.02);
  };
  NS.Bot = Bot;
})(typeof window !== 'undefined' ? window : globalThis);
