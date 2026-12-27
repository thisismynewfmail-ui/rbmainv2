/* TALL ORDER -- the rules, without a single picture: the stack, the feet, the
   road, everything on it and what it pays.  The game (../tall_order.js) draws
   what happens here; the autopilot (bot.js) imagines with the same few lines;
   a map gives it a course and a floor.  Nothing in here knows one map from
   another.

   Which way round.  ``s`` is sideways and is positive TO THE RIGHT OF THE
   SCREEN (in the renderer x = -s).  z is along the road, y is up.  Angles are
   radians and lean right when positive.  1 is a stud; the waiter is 5.4 tall.

   The stack is a broom on a hand.  All of its weight is one point, the heart,
   riding L = 4.5 + 0.15 n over the tray: S.q is where the heart is, S.s is
   where the feet are, and the lean is (q - s) / L.  Within a few degrees of
   straight up a flat pile rights itself; past that (tipOf) it goes, slowly if
   it is tall.  ``up`` is where straight up is on this floor, just now.

     var S = new TO.Shift(map, seed, {flip, kind, lesson, loops});
     S.tell = function (what, a, b, c, d) {};        // every event, as it happens
     S.want = 1.4;  S.hup();  S.step(1 / 60);        // the feet, the hop, a tick

   Reading it:
     S.n S.plates        how many, and which (numbers; the game knows their looks)
     S.s S.vs S.q S.vq   feet and heart, and how fast they are going sideways
     S.lean() S.top(h)   the lean; where the stack is at h over the tray (its top)
     S.z S.v S.t S.dt    along the road, walking speed, the clock, this tick
     S.room S.flip       which of the five rooms; -1 when the course is mirrored
     S.deep              0 upright .. 1 plates begin to slide off
     S.air S.down        seconds left of a hop; of picking yourself up again
     S.list              everything on the road: {k, a, side, n, z, room, beat, r}
     S.eta(e)            seconds until we get to it
     S.m                 a drawer for the map's own numbers  */
(function (global) {
  'use strict';
  var PK = global.PK, TO = PK.TO = PK.TO || {};
  var D = TO.D = Math.PI / 180, abs = Math.abs, sin = Math.sin, exp = Math.exp, max = Math.max, min = Math.min;
  var clamp = PK.clamp, smooth = PK.smooth;
  function sgn(v) { return v < 0 ? -1 : 1; }

  /* Every number that matters.  If real players find it too hard or too soft,
     turn R first, then the map's own swing, then carry, then g; leave the
     shape of the curve and the 24 degrees alone. */
  var K = TO.K = {
    g: 44, L0: 4.5, L1: 0.15,                       // the heart, over the tray
    R: 0.30, R1: 0.60, Rn: 7,                       // tipping: a short stack has a wider foot
    carry: 0.35, reach: 0.10,                       // how much of a step the plates come along with: standing, falling
    C: 0.9, Cs: 2.2,                                // sway dies down; faster in a short stack
    W: 4.8, om: 26, amax: 330, vmax: 20,            // the feet: how far, and the spring they hang on
    pitch: 0.30, tray: 6.3,                         // a plate's height; the tray's
    spill: 24 * D, spillShort: 16 * D, fall: 38 * D, // plates slide off; the lot goes
    shed: 9, shedK: 30,                             // plates a second at the edge, and how many more past it
    wob0: 0.8, wob1: 0.05,                          // its own restlessness, in degrees
    air: 0.50, airN: 0.0025, hupCool: 0.9, early: 0.16, late: 0.08,
    v0: 9.0, v1: 0.9, beat: 22, gap: 12, start: 26, rooms: 5, beats: 9,
    rat: 0.24, ratDecay: 0.6, ratGap: 0.30, ratMin: 0.26,   // a thumb that only shakes
    slowK: 0.55, slowT: 0.45, slowCool: 3.0,
    each: 0.08, fly: 0.20, sail: 0.34               // plates hop on and off this far apart; the first takes this long
  };
  var BODY = TO.BODY = 0.85, PLATE = TO.PLATE = 1.0;        // half widths, kindly
  function Lof(n) { return K.L0 + K.L1 * n; }
  var TIP = [], DAMP = [];
  TO.tables = function () {
    for (var n = 0; n < 420; n++) {
      TIP[n] = Math.atan((K.R + K.R1 * exp(-max(0, n - 6) / K.Rn)) / (0.5 * K.pitch * n + 0.1));
      DAMP[n] = K.Cs * exp(-n / 6);
    }
  };
  TO.tables();
  function tipOf(n) { return TIP[n < 419 ? n : 419]; }
  function spillOf(n) { return K.spill + K.spillShort * clamp((12 - n) / 8, 0, 1); }
  function basin(u, t) { var r = u / t; return u * (1 - 2 / (1 + r * r)); }
  /* up over ``up`` seconds, stay, and down again: 0..1 at u seconds in */
  function hump(u, up, hold, down) {
    return u <= 0 ? 0 : u < up ? smooth(u / up) : u < up + hold ? 1 : u < up + hold + down ? 1 - smooth((u - up - hold) / down) : 0;
  }
  /* '<' is -1, anything else 1: the side a token names */
  function sideOf(a) { return a && a.charAt(0) === '<' ? -1 : 1; }

  // ================================================================ the course
  /* A room is nine words, one a beat (22 studs):
       T5|S3    a pile of five on the left, an order of three on the right
       D        something in the way; two things in one beat are joined with +
     and is read mirrored on every other visit. */
  function swap(tok) {
    if (tok.indexOf('|') >= 0 && tok.charAt(0) !== 'W') { var q = tok.split('|'); return q[1] + '|' + q[0]; }
    return tok.replace(/[<>\/\\]/, function (c) { return { '<': '>', '>': '<', '/': '\\', '\\': '/' }[c]; });
  }
  function parse(word, flip) {
    var out = [];
    word.split('+').forEach(function (p) {
      if (p === '.' || !p) return;
      if (flip < 0) p = swap(p);
      if (p.indexOf('|') >= 0 && p.charAt(0) !== 'W') {
        p.split('|').forEach(function (q, i) { if (q) out.push({ k: q.charAt(0), side: i ? 1 : -1, n: parseInt(q.slice(1), 10) || 1, offer: 1 }); });
      } else out.push({ k: p.charAt(0), a: p.slice(1), side: 0, n: 0 });
    });
    return out;
  }

  // ================================================================== a shift
  function Shift(map, seed, o) {
    o = o || {};
    this.map = map; this.F = map.floor || {}; this.seed = seed; this.r = PK.rng((seed ^ 0x2f1b) >>> 0 || 1);
    this.offers = { T: { take: 1, reach: 2.2, deep: 4 }, S: { reach: 2.2, deep: 4 }, C: { reach: 2.2, deep: 4, critic: 1 } };
    for (var k in map.offers) this.offers[k] = map.offers[k];
    this.flip = o.flip || 1; this.kind = o.kind || 1; this.lesson = !!o.lesson;
    this.tell = function () {};
    this.t = 0; this.rt = 0; this.dt = 0; this.z = 0; this.v = K.v0;
    this.s = 0; this.s0 = 0; this.vs = 0; this.want = 0; this.q = 0; this.vq = 0;
    this.plates = [0, 1, 2]; this.n = 3; this.due = 0; this.hues = o.hues || 10;
    this.coming = []; this.going = [];
    this.air = 0; this.airD = 0.5; this.cool = 0; this.hupT = 0; this.toe = null;
    this.hearts = 3; this.score = 0; this.over = false; this.won = false; this.down = 0; this.grace = 2.5;
    this.slowK = 1; this.slowT = 0; this.slowC = 0;
    this.teeter = 0; this.dip = 0; this.beyond = false; this.deep = 0; this.shedA = 0; this.trip = 0; this.good = 0;
    this.rattle = 0; this.turnS = 0; this.turnT = -9; this.dir = 0; this.paced = 0;
    this.ph = [this.r() * 6.28, this.r() * 6.28, this.r() * 6.28];
    this.st = { served: 0, taken: 0, saves: 0, steady: 0, big: 0, miracles: 0, falls: 0, broken: 0, bells: 0, sets: 0, catches: 0, perfect: 0, bumps: 0,
                doors: 0, hups: 0, peak: 3, orders: 0, best: 0 };
    this.by = {};
    this.m = {};
    this.list = []; this.at = 0; this.pulse = []; this.pi = 0; this.rooms = []; this.room = 0; this.now = null; this.loop = 0; this.hard = 1;
    this.dice = PK.rng((seed ^ 0x51ed) >>> 0 || 1);
    var lines = map.rooms || TO.PLAIN;
    for (var i = 0; i < lines.length; i++) this.addRoom(i, i === 0 && o.lesson ? (map.lesson || TO.LESSON) : lines[i], this.flip);
    if (this.F.init) this.F.init(this);
  }
  /* a bare course for a map that is not written yet, and the first room anybody ever walks */
  TO.PLAIN = ['T5| |T5 S3| B^ |S3 T5| . D S4|T5', '. T6|S4 F. . B~ S5|T6 o. . |S5', 'T7|S5 . B< h> C8| . T7| F< S5|T7',
              'y> T8|S6 o> . W/ S7|T8 d> . T8|S7', 'S8|T8 . F> y> T9|S8 L. B~ D S8|T12'];
  TO.LESSON = 'T5| |T5 S3| B^ D S4|T5 . B~ S4|T5';

  var P = Shift.prototype;
  P.addRoom = function (theme, line, flip, o) {
    var i = this.rooms.length, z0 = i ? this.rooms[i - 1].z1 : K.start, words = line.trim().split(/\s+/), self = this, room, pk = this.F.pulse || '';
    room = { i: i, theme: theme, z0: z0, z1: z0 + K.beats * K.beat + K.gap, flip: flip, v: (K.v0 + K.v1 * theme) * (o && o.fast || 1), hard: o && o.hard || 1 };
    this.rooms.push(room);
    function put(e, b, z) {
      e.z = z; e.room = theme; e.nth = i; e.beat = b; e.flip = flip; e.r = self.dice(); e.r2 = self.dice();
      self.list.push(e);
      if (pk.indexOf(e.k) >= 0) self.pulse.push(e);
    }
    for (var b = 0; b < words.length; b++) parse(words[b], flip).forEach(function (e) { put(e, b, z0 + (b + 0.5) * K.beat); });
    put({ k: 'W', a: '|', side: 0, n: 0, door: 1 }, 9, room.z1 - K.gap / 2);
    this.end = room.z1;
    return room;
  };

  P.L = function () { return Lof(this.n); };
  P.lean = function () { return (this.q - this.s) / Lof(this.n); };
  /* how high the top is over the tray: where Wibble sits */
  P.height = function () { return K.pitch * this.n + 0.4; };
  P.top = function (h) { return this.s + (this.q - this.s) * (h === undefined ? K.pitch * this.n + 0.4 : h) / Lof(this.n); };
  P.mult = function () { return this.n + (this.m.extra || 0); };
  P.eta = function (e) { return (e.z - this.z) / max(1, this.v); };
  P.pay = function (base, why, mult) {
    var p = Math.round(base * (mult === undefined ? this.mult() : mult));
    this.score += p; this.by[why] = (this.by[why] || 0) + p;
    return p;
  };
  P.flat = function (p, why) { p = Math.round(p); this.score += p; this.by[why] = (this.by[why] || 0) + p; return p; };
  /* n changes; the lean stays and the heart moves up or down it */
  P.setN = function (n) {
    var a = this.lean();
    this.n = max(1, n); this.q = this.s + a * Lof(this.n);
    if (this.n > this.st.peak) this.st.peak = this.n;
  };
  P.push = function (id) { this.plates.push(id); this.setN(this.plates.length); };
  P.pop = function () { var id = this.plates.pop(); this.setN(this.plates.length); return id; };
  /* k plates off the top, never the last one: they are broken */
  P.lose = function (k, why, dir) {
    k = min(k, this.n - 1);
    if (k <= 0) return;
    var gone = [], at = this.n;
    while (k-- > 0) gone.push(this.pop());
    this.st.broken += gone.length; this.good = 0;
    this.tell('lose', gone, why, dir || sgn(this.lean()), at);
  };
  P.jolt = function (dir, k, plates, e) {
    this.vq += dir * k; this.trip = 0.4; this.st.bumps++;
    this.tell('bump', e, dir);
    this.lose(min(plates, Math.ceil(this.n * 0.15)), 'bump', dir);
  };
  /* the stack's own fidgeting, so that it is never quite dead */
  P.fidget = function (t) {
    var k = (K.wob0 + K.wob1 * this.n) * D * (this.F.wander === undefined ? 1 : this.F.wander);
    return k * (sin(t * 1.95 + this.ph[0]) + 0.6 * sin(t * 3.33 + this.ph[1]) + 0.35 * sin(t * 5.1 + this.ph[2])) / 1.45;
  };
  /* the floor's idea of straight up, ``ahead`` seconds from now, for somebody standing at s */
  P.slant = function (ahead, s, M) { return this.F.up ? this.F.up(this, this.t + (ahead || 0), s === undefined ? this.s : s, M || this) * this.hard : 0; };
  P.up = function (ahead, s) { return this.slant(ahead, s) + this.fidget(this.t + (ahead || 0)); };
  P.grav = function (ahead) { return (this.F.grav ? this.F.grav(this, this.t + (ahead || 0)) : 1) * (this.lesson && this.t < 20 ? 0.6 : 1); };

  /* One tick of the stack.  M is the shift itself or somebody's idea of it:
     {s, s0, q, vq, n, air}; ds is how far the feet have just moved. */
  function stackStep(M, dt, ds, up, g, C, kind) {
    var L = Lof(M.n), th = tipOf(M.n) * (kind || 1), u = (M.q - M.s0) / L - up, k;
    if (M.air > 0 || g <= 0) { M.q += M.vq * dt; return; }     // nothing falls, and nothing comes along
    k = abs(u) > th && u * ds > 0 ? K.reach : K.carry;
    M.q += k * ds;
    u = (M.q - M.s) / L - up;
    M.vq += (K.g * g * basin(u, th) - (C + DAMP[M.n < 419 ? M.n : 419]) * M.vq) * dt;
    M.q += M.vq * dt;
  }
  /* one tick of the feet, on a stiff spring to where the thumb wants them */
  function feetStep(M, dt, want, F, S) {
    if (F && F.feet) { var r = F.feet(M, dt, want, S); if (r !== undefined) return r; }
    var a = clamp(K.om * K.om * (want - M.s) - 2 * K.om * M.vs, -K.amax, K.amax);
    M.vs = clamp(M.vs + a * dt, -K.vmax, K.vmax);
    M.s0 = M.s; M.s = clamp(M.s + M.vs * dt, -K.W, K.W);
    if (abs(M.s) >= K.W) M.vs = 0;
    return M.s - M.s0;
  }

  P.hup = function () { this.hupT = K.early; };
  P.slow = function (k, sec) { this.slowK = k; this.slowT = sec; };

  P.step = function (rdt) {
    if (this.over) { this.dt = rdt; this.t += rdt; return; }
    var k = 1, F = this.F, i, e;
    if (this.slowT > 0) { this.slowT -= rdt; k = this.slowK; }
    this.slowC -= rdt; this.rt += rdt;
    var dt = this.dt = rdt * k;
    this.t += dt; this.grace -= dt; this.cool -= dt; this.trip -= dt; this.hupT -= rdt;
    // where we are, and how fast we are walking
    var room = this.rooms[0];
    for (i = 0; i < this.rooms.length; i++) if (this.z >= this.rooms[i].z0) room = this.rooms[i];
    if (room !== this.now) {
      this.now = room; this.room = room.theme; this.hard = room.hard;
      this.tell('room', room);
    }
    var want = room.v * (F.speed ? F.speed(this) : 1) * (this.trip > 0 ? 0.55 : 1) * (this.down > 0 ? 0.45 : 1);
    this.v += (want - this.v) * min(1, dt * 5); this.z += this.v * dt;
    for (i = this.pi; i < this.pulse.length; i++) {
      e = this.pulse[i];
      if (e.t0 === undefined) { if (e.z - 9 > this.z) break; e.t0 = this.t; this.tell('pulse', e); }
    }
    if (F.tick) F.tick(this, dt);
    this.parcels();
    if (this.down > 0) this.recover(dt, rdt); else this.carry(dt, rdt);
    // tips: a point a plate for every ten studs walked
    this.paced += this.v * dt;
    if (this.paced >= 10) { this.paced -= 10; if (this.down <= 0) this.tell('tip', this.pay(1, 'walk')); }
    for (i = this.at; i < this.list.length; i++) {
      e = this.list[i];
      var d = this.z - e.z;
      if (d < -16) break;
      if (d > 16) { if (i === this.at) this.at++; continue; }
      if (!e.off) this.meet(e, d);
    }
    if (F.after) F.after(this, dt);
    if (this.z >= this.end && !this.over) this.arrive();
  };

  /* on your feet again after a collapse: three plates come on a dog's back */
  P.recover = function (dt, rdt) {
    this.down -= dt; this.s0 = this.s;
    feetStep(this, rdt, this.want, this.F, this);
    this.q = this.s; this.vq = 0; this.rattle = 0; this.deep = 0;
    if (this.down <= 0) { this.grace = 2; this.tell('again'); }
  };

  P.carry = function (dt, rdt) {
    var F = this.F, st = this.st, was = this.air, from = this.s, g = this.grav(0);
    if (this.hupT > 0 && this.cool <= 0 && this.air <= 0 && g > 0) this.leap(K.air - K.airN * min(this.n, 60), 0.6);
    if (this.toe) this.stub(rdt);
    var ds = feetStep(this, rdt, this.want, F, this);
    if (F.drift) {
      // the floor itself slides under you, and the thumb's idea of where it is goes with it
      var x = this.s, go = F.drift(this, this) * dt;
      this.s = clamp(this.s + go, -K.W, K.W); ds += this.s - x; this.want = clamp(this.want + this.s - x, -K.W, K.W);
    }
    stackStep(this, dt, ds, this.up(0, this.s), g, F.damp === undefined ? K.C : F.damp, this.kind);
    this.shaken(rdt, from);
    if (this.air > 0) {
      this.air -= dt;
      if (this.air <= 0 && was > 0) {
        this.air = 0; this.vq *= 0.35; this.q = this.s + (this.q - this.s) * 0.85;
        this.tell('land');
      }
    }
    // safe, falling, sliding off, gone
    var up = this.slant(0, this.s), lean = this.lean(), u = abs(lean - this.up(0, this.s)), th = tipOf(this.n) * this.kind, far = abs(lean - up), sp = spillOf(this.n);
    this.deep = far / sp;
    if (this.lesson && this.t < 20 && far > sp * 0.92) { this.q = this.s + (up + clamp(lean - up, -sp * 0.92, sp * 0.92)) * this.L(); this.vq *= 0.4; }
    if (far > sp * 0.8 && this.slowC <= 0 && this.air <= 0 && (this.q - this.s) * this.vq > 0 && this.n > 7) {
      this.slow(K.slowK, K.slowT); this.slowC = K.slowCool; this.tell('edge', sgn(lean - up));
    }
    if (this.air > 0 || g <= 0) return;
    if (u > th && far > sp * 0.30) {
      if (!this.beyond) { this.beyond = true; this.teeter = 0; this.dip = 0; this.tell('teeter', sgn(lean - up)); }
      this.dip = max(this.dip, this.deep);
      if (this.n >= 6) this.teeter += dt * (this.deep > 0.65 ? 20 : 8);
    } else if (this.beyond && (u < th * 0.85 || far < sp * 0.25)) {
      this.beyond = false;
      if (this.n >= 6) {
        var grade = this.dip > 1 ? 3 : this.dip > 0.75 ? 2 : this.dip > 0.5 ? 1 : 0, pts = this.pay(this.teeter, 'teeter');
        if (grade) {
          pts += this.pay([0, 8, 20, 40][grade], 'save');
          st.saves++; if (grade === 1) st.steady++; if (grade === 2) st.big++; if (grade === 3) st.miracles++;
          st.best = max(st.best, grade);
        }
        this.tell('save', grade, pts, this.dip);
      }
      this.teeter = 0;
    }
    if (far > sp && this.grace <= 0) {
      this.shedA += dt * (K.shed + K.shedK * (far - sp) / (K.fall - K.spill));
      while (this.shedA >= 1 && this.n > 1) { this.shedA -= 1; this.lose(1, 'shed', sgn(lean)); this.q = this.s + (this.q - this.s) * 0.985; }
    } else this.shedA = 0;
    if (far > (sp > K.fall ? sp + 6 * D : K.fall) && this.grace <= 0) this.collapse(sgn(lean - up));
    else if (this.grace > 0 && far > sp) { this.q = this.s + (up + clamp(lean - up, -sp, sp)) * this.L(); this.vq *= 0.5; }
  };

  /* everything into the air for a moment: a Hup, a bump in the road, a whale's breath */
  P.leap = function (sec, keep, why) {
    this.airD = this.air = sec; this.vq *= keep;
    if (!why) { this.hupT = 0; this.cool = sec + K.hupCool; this.st.hups++; if (this.F.onHup) this.F.onHup(this); }
    this.tell('hup', why || '');
  };

  /* shaking is not balancing: quick turns back and forth chatter the plates, and then they hop off */
  P.shaken = function (rdt, from) {
    var d = this.s - from, way = abs(d) < 0.004 ? 0 : sgn(d);
    this.rattle = max(0, this.rattle - K.ratDecay * rdt); this.turnT += rdt;
    if (!way || way === this.dir) return;
    if (this.dir && abs(this.s - this.turnS) > K.ratMin) {
      if (this.turnT < K.ratGap) {
        this.rattle += K.rat;
        if (this.rattle > 1 && this.n > 4) { this.lose(1, 'rattle', way); this.vq += (this.r() - 0.5) * 3; }
      }
      this.turnT = 0;
    }
    this.turnS = this.s; this.dir = way;
  };

  P.collapse = function (dir) {
    var gone = this.plates.slice();
    this.st.falls++; this.st.broken += gone.length - 1; this.hearts--;
    this.tell('fall', dir, abs(this.vq) / this.L(), gone);
    this.plates = [this.hue(), this.hue(), this.hue()]; this.n = 3; this.coming.length = 0; this.going.length = 0;
    this.q = this.s; this.vq = 0; this.down = 1.5; this.beyond = false; this.teeter = 0; this.good = 0; this.slowT = 0; this.air = 0; this.toe = null; this.deep = 0;
    if (this.F.onFall) this.F.onFall(this);
    if (this.hearts <= 0 || this.loop) { this.over = true; this.won = false; this.tell('end', false); }
  };

  /* the last doorway: the long table, and what is left of the stack squared */
  P.arrive = function () {
    var n = this.n, k = this.st.falls ? 1 : 1.25;
    k *= [1, 1.5, 2, 2.5][this.loop];
    this.fin = this.flat((this.map.fin || 8) * n * (n + 1) / 2 * k, 'finale');
    this.over = true; this.won = true; this.st.served += n;
    this.tell('end', true);
  };
  /* the other door: rooms four and five again, turned round, quicker and livelier */
  P.again = function () {
    var lines = this.map.rooms || TO.PLAIN, o;
    this.loop++; this.flip = -this.flip;
    o = { fast: 1 + 0.08 * this.loop, hard: 1 + 0.15 * this.loop };
    this.addRoom(3, lines[3], this.flip, o); this.addRoom(4, lines[4], this.flip, o);
    this.tell('loop', this.loop);
  };

  // --------------------------------------------------------- plates on and off
  /* the next plain colour; the crockery goes round in order, so a tall stack is a rainbow */
  P.hue = function () { return this.due++ % this.hues; };
  P.take = function (k, e) {
    var pile = e && e.pile, t0 = this.t + K.fly;
    // a big pile never sits behind another: they all land within the mat
    for (var i = 0; i < k; i++) this.coming.push({ at: t0 + i * K.each, id: pile ? pile[k - 1 - i] : this.hue(), e: e, i: i, of: k });
    this.st.taken += k;
    this.tell('take', e, k);
    if (this.F.onTake) this.F.onTake(this, k, e);
  };
  P.order = function (k, e) {
    k = min(k, this.n - 1 - this.going.length);
    if (k <= 0) return;
    var crit = this.offers[e.k] && this.offers[e.k].critic, m = this.mult();
    for (var i = 0; i < k; i++) this.going.push({ at: this.t + i * K.each, e: e, i: i, of: k, m: m, pay: crit ? 8 : 4 });
    this.st.served += k; this.st.orders++; if (crit) this.st.critic = k;
    this.tell('serve', e, k);
    this.good++;
    if (this.good >= 3) {
      this.good = 0;
      if (this.hearts < 3) { this.hearts++; this.tell('heart'); } else this.tell('streak', this.flat(100, 'streak'));
    }
    if (this.F.onServe) this.F.onServe(this, k, e.side, e);
  };
  P.parcels = function () {
    var p;
    while (this.coming.length && this.coming[0].at <= this.t) {
      p = this.coming.shift();
      this.push(p.id); this.vq += (this.r() - 0.5) * 0.25;
      this.tell('plate', p);
    }
    while (this.going.length && this.going[0].at <= this.t) {
      p = this.going.shift();
      if (this.n <= 1) continue;
      var a = this.n;
      p.id = this.pop(); this.q = this.s + (this.q - this.s) * 0.95; this.vq *= 0.9;
      p.pts = this.pay(p.pay, p.pay > 4 ? 'critic' : 'serve', p.m);
      this.tell('off', p, a);
    }
  };

  // ------------------------------------------------------- things on the way
  function onto(e) { return e.a === '<' ? -1 : e.a === '>' ? 1 : 0; }
  P.meet = function (e, d) {
    var F = this.F, s = this.s, o = this.offers[e.k], a;
    if (F.meet && F.meet(this, e, d)) return;
    if (o) {
      if (abs(d) < o.deep && s * e.side >= o.reach && (o.take || this.n - this.going.length > 1)) { e.off = 1; if (o.take) this.take(e.n, e); else this.order(e.n, e); }
      return;
    }
    if (this.down > 0 && 'FB'.indexOf(e.k) < 0) { if (d > 0) { e.off = 1; e.kind = 1; } return; }
    switch (e.k) {
      case 'B': this.bells(e, d); break;
      case 'W': if (d >= 0) { e.off = 1; this.slot(e); } break;
      case 'F':
        if (d < 0) break;
        e.off = 1; a = this.top() - onto(e) * 2.8;
        if (abs(a) < 1.5 && this.down <= 0) {
          e.got = abs(a) < 0.5 ? 2 : 1; this.st.catches++; if (e.got > 1) this.st.perfect++;
          for (var i = 0; i < 3; i++) this.push(this.hue());
          if (e.got < 2) this.vq -= sgn(a) * 1.0;
          this.tell('catch', e, this.pay(e.got > 1 ? 10 : 5, 'catch'));
        } else this.tell('missed', e, a);
        break;
      case 'o':
        if (abs(d) < 1.4 && abs(s - onto(e) * 2.6) < 1.5 + BODY * 0.4 && this.air <= 0) this.stumble(e, abs(this.vs) > 1 ? sgn(this.vs) : e.r < 0.5 ? -1 : 1);
        break;
      case 'D':
        if (abs(d) < 0.6 && this.air <= 0) this.stumble(e, e.r < 0.5 ? -1 : 1);
        break;
      case '!': if (d > -8) { e.off = 1; this.tell('cue', e); } break;
      default:
        var b = this.block(e);
        if (b && abs(d) < b[2]) this.against(e, b);
    }
  };
  /* a toe on something that can be hopped: a Hup a twelfth of a second late still clears it */
  P.stumble = function (e, dir) {
    if (this.toe) return;
    e.off = 1; this.toe = { e: e, dir: dir, t: K.late };
  };
  P.stub = function (rdt) {
    var q = this.toe;
    if (this.air > 0) { this.toe = null; this.tell('nick', q.e); return; }
    q.t -= rdt;
    if (q.t > 0) return;
    this.toe = null;
    if (q.e.k === 'o') this.slip(q.dir, 2.2, q.e); else this.jolt(q.dir, 3.2, 3, q.e);
  };
  P.against = function (e, b) {
    var lo = b[0], hi = b[1], s = this.s, way;
    if (b[3]) {                                       // up high: a lamp
      var y = b[4] - K.tray, tall = K.pitch * this.n, x = this.top(y);
      if (tall > y && x > lo - PLATE && x < hi + PLATE) {
        e.off = 1; e.hit = 1; way = sgn(x - (lo + hi) / 2); this.vq += way * 2.2; this.st.bumps++;
        this.tell('lamp', e, way);
        this.lose(min(5, Math.ceil((tall - y) / K.pitch)), 'lamp', way);
      }
      return;
    }
    if (s <= lo - BODY || s >= hi + BODY || (b[5] && this.air > 0)) return;
    if (b[5]) { this.stumble(e, s - lo < hi - s ? -1 : 1); return; }
    e.off = 1; e.hit = 1;
    way = hi >= 6 ? -1 : lo <= -6 ? 1 : s - lo < hi - s ? -1 : 1;
    this.jolt(-way, 3.0, 2, e);
    this.put(clamp(way < 0 ? lo - BODY - 0.1 : hi + BODY + 0.1, -K.W, K.W), 0.5);
  };
  /* the feet are moved by something other than the thumb; ``bring`` is how much of it the plates feel */
  P.put = function (s, bring) {
    s = clamp(s, -K.W, K.W);
    this.q += (s - this.s) * bring; this.s = s; this.vs = 0; this.want = s; this.shoved = 1;
  };
  P.slip = function (dir, far, e) { this.put(this.s + dir * far, 0.35); this.st.bumps++; this.trip = 0.25; this.tell('slip', e, dir); };
  /* what a thing covers as we meet it: [from, to, half its depth, up high?, how high, can it be hopped?] */
  P.block = function (e) {
    var c, d = onto(e);
    if (this.F.block) { c = this.F.block(this, e); if (c) return c; }
    switch (e.k) {
      case 'h': return d < 0 ? [-9, -0.7, 1.2] : [0.7, 9, 1.2];
      case 'y': c = d * (0.9 + e.r * 0.8); return [c - 1.5, c + 1.5, 1.3];
      case 'm': c = d * 2.2; return [c - 1.1, c + 1.1, 1.0];
      case 'd': c = 0.6 + e.r * 1.4; return d > 0 ? [-9, c, 0.8, 0, 0, 1] : [-c, 9, 0.8, 0, 0, 1];
      case 'L': c = d * 2.8; return [c - 0.7, c + 0.7, 0.8, 1, 10.2];
    }
    return null;
  };
  /* where bell i of five hangs, sideways: in the middle, to a side, in a wave, or on a slant */
  function bellS(e, i) {
    var a = e.a;
    return a === '<' ? -3.4 : a === '>' ? 3.4 : a === '~' ? [0, 2.6, 0, -2.6, 0][i] * e.flip : a === '/' ? (i - 2) * 1.7 : a === '\\' ? (2 - i) * 1.7 : 0;
  }
  P.bells = function (e, d) {
    var h = e.rung || (e.rung = [0, 0, 0, 0, 0]);
    for (var i = 0; i < 5; i++) {
      if (h[i] || abs(d - (i - 2) * 3.2) > 0.9 || abs(this.top() - bellS(e, i)) > 1.3) continue;
      h[i] = 1; e.many = (e.many || 0) + 1; this.st.bells++;
      this.tell('bell', e, i, this.pay(2, 'bells'));
      if (e.many === 5) { this.st.sets++; this.tell('bells', e, this.pay(10, 'bells')); }
    }
  };
  /* a wall with a tall gap in it: '|' upright, '/' and '\' for a stack that leans */
  P.slot = function (e) {
    var slant = (e.a === '/' ? 10 : e.a === '\\' ? -10 : 0) * D, wide = e.a === '|' ? 2.9 : 2.3, bad = 0, h;
    if (abs(this.s) > wide) { this.jolt(this.s > 0 ? 1 : -1, 2.4, 3, e); this.put(sgn(this.s) * (wide - 0.1), 0); }
    for (var i = 1; i <= this.n; i++) { h = 0.4 + K.pitch * i; if (abs(this.top(h) - slant * h) > wide + 0.2) bad++; }
    if (bad) { this.vq *= 0.4; this.tell('door', e, 0); this.lose(min(bad, 8), 'door', sgn(this.lean() - slant)); }
    else { this.st.doors++; e.clean = 1; this.tell('door', e, this.pay(slant ? 20 : 8, 'door')); }
  };

  /* Things a floor does for a while -- a bend, a big roll -- set off nine studs
     before a token whose letter is in floor.pulse.  Adds up fn(e, seconds
     since it began) over those running, or about to be, at time t. */
  TO.pulses = function (S, t, fn) {
    var a = 0, l = S.pulse, i, e, t0;
    for (i = S.pi; i < l.length; i++) {
      e = l[i];
      if (e.t0 !== undefined) { if (i === S.pi && S.t - e.t0 > 9) S.pi++; else a += fn(e, t - e.t0); }
      else { t0 = S.t + max(0, e.z - 9 - S.z) / max(1, S.v); if (t0 > t) break; a += fn(e, t - t0); }
    }
    return a;
  };

  TO.Shift = Shift; TO.Lof = Lof; TO.tipOf = tipOf; TO.spillOf = spillOf; TO.basin = basin; TO.hump = hump; TO.sideOf = sideOf; TO.sgn = sgn;
  TO.stackStep = stackStep; TO.feetStep = feetStep; TO.parse = parse; TO.bellS = bellS; TO.onto = onto;
})(typeof window !== 'undefined' ? window : globalThis);
