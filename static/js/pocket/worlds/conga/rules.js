/* CONGA! -- the rules of the party.

   Everything that counts and nothing you can see: lines, rings, dance floors,
   guests, rivals, points.  It has no idea that there is a screen, so a whole
   song can be played in a fraction of a second to find out what a score is
   worth.  What happens is told to whoever is listening (P.tell), which is how
   the picture and the band hear about it (show.js, ../conga.js).

   Lengths are studs (an avatar is 5.4 tall) and times are BEATS of the song.
   On the floor x runs to the right and z runs UP THE SCREEN; a heading is 0
   up the screen and a quarter turn (PI / 2) to the right.

   The guide for making a party -- every number and hook a map may have -- is
   at the top of ../conga.js. */
(function (global) {
  'use strict';
  var PK = global.PK, PI = Math.PI, TAU = PI * 2, DEG = PI / 180;
  var sin = Math.sin, cos = Math.cos, sqrt = Math.sqrt, abs = Math.abs, atan2 = Math.atan2, max = Math.max, min = Math.min, floor = Math.floor;
  var CG = PK.Conga = PK.Conga || {};

  /* The numbers.  Most were found by letting the autopilot play thousands of
     songs; change one and play them again. */
  var T = CG.T = {
    step: 1 / 24,                         // the longest stride of the clock
    speed: 6, turn: 120 * DEG, ease: 0.1, // studs a beat; the most it turns in one; and how long it takes to start turning
    radius: 1.2,                          // how wide a leader is against the furniture
    gap: 3, pet: 3, streamer: 9,          // dancer to dancer; you to your pet; the ribbon at the back
    pack: 1.2, joins: 4,                  // how close newcomers squeeze in, and how many a beat
    sample: 0.5,                          // the path is remembered every half stud
    touch: 1.9, lone: 2.9, reach: 5, cone: 40 * DEG, step_in: 4,
    snap: 2.4, back: 14, area: 14,        // how near closes a ring; how far behind you it may; how small is only a wiggle
    magnet: 10, magnetCone: 80 * DEG, magnetHelp: 70 * DEG,
    linger: 6,                            // how long the end of the streamer waits for a leader who is nearly there
    along: 3,                             // how far outside a ring somebody may stand and still go with their friends
    groove: 4, grooveCone: 40 * DEG, grooveHelp: 45 * DEG,
    peek: 16,                             // the ring you are about to close shows from this far
    crash: 1.5, rivalCrash: 1.9, brush: 28 * DEG, cut: 1.6,
    loose: 6, full: 40, bubble: 32, grace: 6, start: 16, lost: 16,
    hey: 1.6, heyLong: 2, heyBest: 3, heyAgain: 8, heyNear: 0.12, heyEarly: 0.5,
    bulb: 2.4, bulbHold: 0.5, lit: 0.92,
    song: 240, hold: 4
  };
  CG.FLOORS = { S: { r: 3.5, bulbs: 14, room: 12, busy: 16 }, M: { r: 5.5, bulbs: 20, room: 24, busy: 16 }, L: { r: 8.5, bulbs: 27, room: 40, busy: 4 } };
  /* What each stretch of a song is.  ``two``: every open floor pays double. */
  CG.PLAN = [
    { name: 'verse', from: 0, to: 64 }, { name: 'chorus', from: 64, to: 96, two: 1 }, { name: 'verse2', from: 96, to: 144 },
    { name: 'chorus', from: 144, to: 176, two: 1 }, { name: 'break', from: 176, to: 192 }, { name: 'last', from: 192, to: 240, two: 1 }
  ];

  function wrap(a) { while (a > PI) a -= TAU; while (a < -PI) a += TAU; return a; }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  CG.wrap = wrap;

  /* twice the area is the usual way; this is once, and always positive */
  function areaOf(p) {
    var a = 0, n = p.length;
    for (var i = 0, j = n - 1; i < n; j = i++) a += p[j][0] * p[i][1] - p[i][0] * p[j][1];
    return abs(a) / 2;
  }
  function insideOf(p, x, z) {
    var c = false, n = p.length;
    for (var i = 0, j = n - 1; i < n; j = i++) {
      var a = p[i], b = p[j];
      if ((a[1] > z) !== (b[1] > z) && x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]) c = !c;
    }
    return c;
  }
  /* how far from a shape's edge (its corners are never more than half a stud apart, but for the last two) */
  function edge(p, x, z) {
    var best = 1e9, i, dx, dz, a = p[0], b = p[p.length - 1], ux = b[0] - a[0], uz = b[1] - a[1], l = ux * ux + uz * uz, u;
    for (i = 0; i < p.length; i++) { dx = p[i][0] - x; dz = p[i][1] - z; best = min(best, dx * dx + dz * dz); }
    if (l > 1) { u = clamp(((x - a[0]) * ux + (z - a[1]) * uz) / l, 0, 1); dx = a[0] + ux * u - x; dz = a[1] + uz * u - z; best = min(best, dx * dx + dz * dz); }
    return sqrt(best);
  }
  CG.areaOf = areaOf; CG.insideOf = insideOf;

  // =================================================================== a line
  /* A leader, the path behind them, and whoever is dancing along it.  The
     path is remembered as points half a stud apart; ``s`` is how far the
     leader has come, and everybody else is so many studs back from there. */
  var KEEP = 2048, MASK = KEEP - 1;

  function Line(P, o) {
    this.P = P;
    this.player = !!o.player; this.i = o.i || 0; this.who = o.who; this.kind = o.kind || '';
    this.x = o.x; this.z = o.z; this.h = o.h || 0; this.want = this.h; this.bias = 0; this.w = 0;
    this.pace = o.pace || 1; this.nimble = o.nimble || 1;
    this.pet = this.player ? T.pet : 0;
    this.members = []; this.coming = []; this.due = -99;
    this.stun = 0; this.grace = this.player ? T.start : 0; this.lock = 0; this.hey = 0; this.heyAt = 0; this.heyAsk = -9;
    this.bubbleAt = -99; this.vault = 0; this.linger = 0; this.looped = -99; this.cutAt = -99; this.steerLock = 0; this.moved = 0; this.crashes = 0; this.longest = 0;
    this.px = new Float32Array(KEEP); this.pz = new Float32Array(KEEP);
    this.lay(this.x, this.z, this.h);
  }
  /* a straight path behind it, as if it had walked on from there */
  Line.prototype.lay = function (x, z, h) {
    var n = 300, i;
    this.x = x; this.z = z; this.h = this.want = h; this.w = 0; this.bias = 0;
    this.top = n; this.s = n * T.sample;
    for (i = 0; i <= n; i++) { this.px[i] = x - sin(h) * (n - i) * T.sample; this.pz[i] = z - cos(h) * (n - i) * T.sample; }
    this.members.forEach(function (m, k) { m.d = this.goalOf(k); }, this);
  };
  /* the point ``d`` studs back from the leader, into out[0], out[1] */
  Line.prototype.point = function (d, out) {
    var k = (this.s - d) / T.sample, i = floor(k), f = k - i, lo = max(0, this.top - KEEP + 2);
    if (d <= 0 || i >= this.top) {
      // between the last point laid and the leader's own feet
      var u = d <= 0 ? 1 : clamp((k - this.top) / max(1e-4, this.s / T.sample - this.top), 0, 1), t = this.top & MASK;
      out[0] = this.px[t] + (this.x - this.px[t]) * u; out[1] = this.pz[t] + (this.z - this.pz[t]) * u;
      return out;
    }
    if (i < lo) { i = lo; f = 0; }
    var a = i & MASK, b = (i + 1) & MASK;
    out[0] = this.px[a] + (this.px[b] - this.px[a]) * f; out[1] = this.pz[a] + (this.pz[b] - this.pz[a]) * f;
    return out;
  };
  /* which way the line runs there */
  var qa = [0, 0], qb = [0, 0];
  Line.prototype.heading = function (d) {
    if (d < 0.4) return this.h;
    this.point(max(0, d - 0.7), qa); this.point(d + 0.7, qb);
    var dx = qa[0] - qb[0], dz = qa[1] - qb[1];
    return dx || dz ? atan2(dx, dz) : this.h;
  };
  /* how many places are taken: one each, more for somebody enormous */
  Line.prototype.slots = function () { var n = 0; for (var i = 0; i < this.members.length; i++) n += this.members[i].s; return n; };
  Line.prototype.booked = function () { var n = this.slots(); for (var i = 0; i < this.coming.length; i++) n += this.coming[i].s; return n; };
  Line.prototype.goalOf = function (k) {
    var g = this.pet, i;
    for (i = 0; i < k; i++) g += T.gap * this.members[i].s;
    return g + T.gap * (this.members[k].s + 1) / 2;
  };
  /* the last six (never more than half) have their arms in the air */
  Line.prototype.looseFrom = function () {
    var n = this.slots(), left = min(T.loose, floor(n / 2)), i = this.members.length;
    while (i > 0 && left >= this.members[i - 1].s) { left -= this.members[i - 1].s; i--; }
    return i;
  };
  Line.prototype.solid = function () {
    var i = this.looseFrom(), m = i ? this.members[i - 1] : null;
    return m ? m.d + T.gap * m.s / 2 - 0.3 : this.pet;
  };
  Line.prototype.end = function () {
    var n = this.members.length, m = n ? this.members[n - 1] : null;
    return m ? m.d + T.gap * (m.s - 1) / 2 : this.pet;
  };
  Line.prototype.len = function () { return this.end() + T.streamer; };
  Line.prototype.times = function () { return 1 + floor(this.slots() / 10); };
  Line.prototype.worth = function () {
    var v = 0, m = this.P.map, i;
    for (i = 0; i < this.members.length; i++) v += this.members[i].v;
    return m.lineWorth ? m.lineWorth(this.P, this, v) : v;
  };

  Line.prototype.steps = function (dt) {
    var P = this.P, map = P.map, i, m;
    if (this.steerLock > 0) this.steerLock -= dt;
    if (this.lock > 0) this.lock -= dt;
    if (this.stun > 0) { this.stun -= dt; this.moved = 0; if (this.stun <= 0) P.tell('up', { line: this }); return; }
    if (this.grace > 0) this.grace -= dt;
    var sp = T.speed * this.pace, lim = T.turn * this.nimble;
    if (this.hey > 0) { this.hey -= dt; sp *= T.hey; }
    if (map.speed) sp *= map.speed(P, this);
    if (map.still && map.still(P, this)) sp = 0;
    if (this.player) this.help(dt, sp);
    // turning: a tenth of a beat to get going, and no overshoot at the far end
    var err = this.want + this.bias - this.h, w = clamp(err * 14, -lim, lim), most = lim / T.ease * dt;
    if (sp <= 0) w = 0;
    this.w += clamp(w - this.w, -most, most);
    if (abs(this.w * dt) > abs(err) && err * this.w > 0) this.w = err / dt;
    this.h += this.w * dt;
    var nx = this.x + sin(this.h) * sp * dt, nz = this.z + cos(this.h) * sp * dt, was = [this.x, this.z];
    if (map.push) { var f = map.push(P, nx, nz, this, dt); if (f) { nx += f[0]; nz += f[1]; } }
    this.step(nx, nz, sp, dt);
    var dx = this.x - was[0], dz = this.z - was[1], went = sqrt(dx * dx + dz * dz);
    this.moved = went;
    this.trace(went);
    // everybody keeps their spot on the floor until the gap in front of them has opened
    var goal = this.pet;
    for (i = 0; i < this.members.length; i++) {
      m = this.members[i];
      var g = goal + T.gap * (m.s + 1) / 2;
      goal += T.gap * m.s;
      if (m.d < g) m.d = min(g, m.d + went);
      else if (m.d > g) m.d = max(g, m.d - went * 0.7);
    }
    this.welcome();
    var n = this.slots();
    if (n > this.longest) this.longest = n;
  };
  Line.prototype.trace = function (went) {
    this.s += went;
    // half a stud at a time, however far it went
    for (;;) {
      var t = this.top & MASK, dx = this.x - this.px[t], dz = this.z - this.pz[t], l = sqrt(dx * dx + dz * dz);
      if (l > 5) {                                  // put down somewhere else: the path starts afresh from there
        this.top++; t = this.top & MASK; this.px[t] = this.x; this.pz[t] = this.z; this.s = this.top * T.sample; return;
      }
      if (l < T.sample) { this.s = this.top * T.sample + l; return; }
      this.top++;
      var u = this.top & MASK;
      this.px[u] = this.px[t] + dx / l * T.sample; this.pz[u] = this.pz[t] + dz / l * T.sample;
    }
  };
  /* A step, without ever being pinned: furniture slides you along; if that
     costs more than two fifths of your speed your heading bends along it; and a
     whole beat with nothing to show for it is a leapfrog over the top. */
  Line.prototype.step = function (nx, nz, sp, dt) {
    var P = this.P, want = this.want + this.bias, far = sp * dt, ox = this.x, oz = this.z;
    if (sp > 0) {
      this.beatT = (this.beatT || 0) + dt;
      if (!this.beatP) this.beatP = [ox, oz];
      if (this.beatT >= 1) {
        var bx = ox - this.beatP[0], bz = oz - this.beatP[1];
        if (bx * bx + bz * bz < 4 && !(this.vault > 0)) { this.vault = 4; P.tell('vault', { line: this }); if (this.player) P.stats.vaults++; }
        this.beatT = 0; this.beatP = [ox, oz];
      }
    } else { this.beatT = 0; this.beatP = null; }
    if (this.vault > 0) {
      this.vault -= dt;
      P.slide(nx, nz, T.radius, this, true);
      if (P.sx !== nx || P.sz !== nz) {             // the edge of the world: turned round instead
        this.point_(atan2(-ox, -oz));
        nx = ox + sin(this.h) * far; nz = oz + cos(this.h) * far;
        P.slide(nx, nz, T.radius, this, true);
      }
      nx = P.sx; nz = P.sz;
      P.slide(nx, nz, T.radius, this);
      if (this.vault < 3 && P.sx === nx && P.sz === nz) this.vault = 0;
      this.x = nx; this.z = nz;
      return;
    }
    P.slide(nx, nz, T.radius, this);
    var sx = P.sx, sz = P.sz, gx = sx - ox, gz = sz - oz;
    if (far > 0 && gx * gx + gz * gz < 0.36 * far * far) {
      var ux = sx - nx, uz = sz - nz, l = sqrt(ux * ux + uz * uz);
      if (l > 1e-6) {
        ux /= l; uz /= l;
        var a1 = atan2(uz, -ux), a2 = atan2(-uz, ux), c1 = cos(want - a1), c2 = cos(want - a2);
        var a = abs(c1 - c2) < 0.25 && this.side ? (this.side > 0 ? a1 : a2) : (c1 > c2 ? a1 : a2);
        this.side = a === a1 ? 1 : -1;
        this.h += wrap(a - this.h); this.w = 0;
        P.slide(ox + sin(a) * far * 0.8 + ux * 0.02, oz + cos(a) * far * 0.8 + uz * 0.02, T.radius, this);
        sx = P.sx; sz = P.sz;
      }
    }
    this.x = sx; this.z = sz;
  };
  /* sent off another way, whatever the thumb was saying */
  Line.prototype.point_ = function (h, hold) {
    this.h += wrap(h - this.h); this.want = this.h; this.bias = 0; this.w = 0; this.turned = true;
    if (hold) this.steerLock = hold;
  };
  /* where the thumb would have it go: ``want`` runs on past a full turn, so a
     circle drawn faster than anybody can dance is still danced all the way round */
  Line.prototype.steer = function (dir, by) {
    if (this.steerLock > 0) return;
    var near = this.turned || by === undefined ? this.h : this.want + by;
    this.turned = false;
    this.want = near + wrap(dir - near);
    if (this.want - this.h > TAU * 1.5) this.want -= TAU;
    if (this.h - this.want > TAU * 1.5) this.want += TAU;
  };

  /* The two kindnesses a thumb gets.  Nearly at your own line with something
     worth having inside: the turn is helped towards it.  Running along the
     bulbs of a floor you are long enough for: the line settles onto them.
     Both lean on the heading and let go again; neither fights the thumb. */
  Line.prototype.help = function (dt, sp) {
    var P = this.P, goal = null, most = 0, k = P.peek, off, i;
    // (never so soon that it leaves somebody out; and a thumb that has been all the way round means it)
    var loop = P.beat - this.looped < 2.5 ? 1.6 : 1;
    if (sp > 0 && k && (k.worth || loop > 1) && k.gap < (k.short ? 3.5 : T.magnet) * loop) {
      off = wrap(k.to - this.h);
      if (abs(off) < T.magnetCone * loop) { goal = off; most = T.magnetHelp * (k.gap < 5 ? 1 : 0.6) * loop; }
    }
    // and the end of the streamer waits for a leader who is coming round to it
    if (k && (k.worth || loop > 1) && k.gap < 12 && (this.top - k.i) * T.sample > this.len() - 7) this.linger = min(T.linger, this.linger + sp * dt);
    else this.linger = max(0, this.linger - sp * dt * 1.5);
    if (goal === null && sp > 0 && this.lock <= 0) for (i = 0; i < P.floors.length; i++) {
      var f = P.floors[i];
      if (!P.open(f) || this.slots() < P.need(f)) continue;
      var dx = P.dx(this.x - f.x), dz = P.dz(this.z - f.z), d = sqrt(dx * dx + dz * dz), r = d - f.r - 2;
      if (abs(r) > T.groove || d < 0.5) continue;
      var out = atan2(dx, dz), side = wrap(this.h - out) >= 0 ? 1 : -1, run = out + side * (PI / 2 + clamp(r * 0.16, -0.5, 0.5));
      off = wrap(run - this.h);
      if (abs(off) < T.grooveCone) { goal = off; most = T.grooveHelp; break; }
    }
    if (goal !== null) this.bias = clamp(this.bias + clamp(goal, -most * dt, most * dt), -1.2, 1.2);
    else this.bias -= clamp(this.bias, -1.6 * dt, 1.6 * dt);
  };

  /* newcomers hop in right behind the leader, four to the beat */
  Line.prototype.welcome = function () {
    var P = this.P, c = this.coming, i, o;
    for (i = 0; i < c.length; i++) {
      o = c[i];
      if (o.due > P.beat) {
        // on their way over: they run after you until it is their turn
        this.point(4, qa);
        var dx = P.dx(qa[0] - o.x), dz = P.dz(qa[1] - o.z), d = sqrt(dx * dx + dz * dz), go = min(d, (d > 9 ? 13 : 9) * P.dt);
        if (o.off <= P.beat && d > 2.5) { o.x += dx / d * go; o.z += dz / d * go; o.h = atan2(dx, dz); }
        continue;
      }
      c.splice(i--, 1);
      this.insert(o);
    }
  };
  Line.prototype.insert = function (o) {
    var P = this.P, first = this.members[0], back = this.pet + 1.8 + (o.s - 1) * 1.5;
    o.d = first ? max(this.pet + 0.6, min(back, first.d - T.pack)) : back;
    o.at = 'line'; o.line = this; o.hop = P.beat; o.fx = o.x; o.fz = o.z; o.lost = 0; o.dizzy = 0;
    if (o.last) this.members.push(o); else this.members.unshift(o);     // (some arms are too short for anywhere but the back)
    if (o.last) o.d = this.goalOf(this.members.length - 1);
    if (this.player && !this.fullOnce && this.slots() >= T.full) {
      this.fullOnce = true;
      P.points(500, this.x, this.z, 'full');
      P.tell('full', { line: this });
    }
    P.tell('join', { line: this, one: o });
  };

  // ================================================================ the party
  /* map: the PK.map entry.  o: seed, lead (beats of count-in, 4), cast (names
     of the real people about, friends first), regulars (people who start in
     your line), tell(name, what). */
  function Party(map, o) {
    o = o || {};
    var P = this, i;
    this.map = map; this.o = o; this.r = PK.rng(o.seed === undefined ? 1 : o.seed);
    this.beat = -(o.lead === undefined ? 4 : o.lead); this.dt = T.step; this.listeners = o.tell ? [o.tell] : [];
    this.plan = map.plan || CG.PLAN; this.end = map.beats || T.song; this.sec = null; this.beatN = floor(this.beat) - 1;
    this.W = (map.size || [96, 116])[0]; this.H = (map.size || [96, 116])[1];
    this.space = map.space || {}; this.wrapped = this.space.wrap || 0;
    this.guests = []; this.lines = []; this.floors = []; this.blocks = []; this.things = []; this.todo = []; this.gone = [];
    this.score = 0; this.id = 0; this.peek = null; this.loss = null; this.over = false; this.held = 0; this.sx = 0; this.sz = 0;
    this.view = { x: 0, z: 0, w: 15, up: 26, down: 16 };          // what is on the screen, roughly; the camera keeps it true
    this.stats = { run: 0, ringed: 0, rings: 0, sizes: [], biggest: 0, cuts: 0, pileups: 0, crashes: 0, pops: 0, saved: 0, banks: [], banked: 0, chorusBanks: 0,
                   trick: 0, captured: 0, stolen: 0, vaults: 0, ringPoints: 0, signed: [], heys: 0, taken: 0 };
    this.cast = (o.cast || []).slice(0, 12);
    (map.floors || []).forEach(function (f) { P.floor(f[0], f[1], f[2]); });
    (map.blocks || []).forEach(function (b) { P.block(b[0], b[1], b[2], b[3]); });
    if (map.init) map.init(this);
    // you, and nobody behind you but your pet
    var st = map.start || [0, -this.H / 2 + 14];
    this.me = new Line(this, { player: true, x: st[0], z: st[1], h: st[2] || 0 });
    this.lines.push(this.me);
    if (!(map.crowd && map.crowd.none)) this.fill(this.crowd('n', 80));
    this.seatCast();
    var rv = map.rivals || {}, n = rv.n === undefined ? 3 : rv.n;
    for (i = 0; i < n; i++) this.rival(i, rv.start === undefined ? 4 : rv.start);
    (o.regulars || []).forEach(function (q) { var g = P.person(q); g.v = q.v || 2; g.lit = true; g.regular = true; P.me.members.push(g); g.at = 'line'; g.line = P.me; g.hop = -99; });
    this.me.lay(this.me.x, this.me.z, this.me.h);
    (map.vips || []).forEach(function (v, k) { P.vip(v, k); });
  }
  Party.prototype.tell = function (name, what) { for (var i = 0; i < this.listeners.length; i++) this.listeners[i](name, what); };
  Party.prototype.crowd = function (k, d) { var c = this.map.crowd; return c && c[k] !== undefined ? c[k] : d; };

  // ------------------------------------------------------------- where things are
  /* the way from there to here, the short way round where the world is round */
  Party.prototype.dx = Party.prototype.dz = function (d) { var p = this.wrapped; return p ? d - p * Math.round(d / p) : d; };
  Party.prototype.dist = function (ax, az, bx, bz) { var dx = this.dx(ax - bx), dz = this.dz(az - bz); return sqrt(dx * dx + dz * dz); };
  Party.prototype.inside = function (x, z) {
    var s = this.space;
    if (s.inside) return s.inside(this, x, z);
    return this.wrapped ? true : abs(x) < this.W / 2 && abs(z) < this.H / 2;
  };
  /* keep something ``r`` wide on the floor and out of the furniture: the
     answer is in P.sx, P.sz.  ``edges``: the edges alone (a leapfrog) */
  Party.prototype.slide = function (x, z, r, line, edges) {
    var s = this.space, i, b, dx, dz, d, k;
    this.sx = x; this.sz = z;
    if (s.slide) s.slide(this, x, z, r, line);
    else if (!this.wrapped) { this.sx = clamp(x, -this.W / 2 + r, this.W / 2 - r); this.sz = clamp(z, -this.H / 2 + r, this.H / 2 - r); }
    if (edges) return this;
    for (i = 0; i < this.blocks.length; i++) {
      b = this.blocks[i];
      if (b.off) continue;
      dx = this.dx(this.sx - b.x); dz = this.dz(this.sz - b.z);
      if (b.hw) {
        var ex = b.hw + r - abs(dx), ez = b.hd + r - abs(dz);
        if (ex > 0 && ez > 0) { if (ex < ez) this.sx += dx < 0 ? -ex : ex; else this.sz += dz < 0 ? -ez : ez; }
        continue;
      }
      d = dx * dx + dz * dz; k = b.r + r;
      if (d < k * k && d > 1e-6) { d = sqrt(d); k = k / d - 1; this.sx += dx * k; this.sz += dz * k; }
    }
    if (this.big) for (i = 0; i < this.guests.length; i++) {
      b = this.guests[i];
      if (!b.solid) continue;
      dx = this.dx(this.sx - b.x); dz = this.dz(this.sz - b.z);
      d = dx * dx + dz * dz; k = b.solid + r - 0.4;
      if (d < k * k && d > 1e-6) { d = sqrt(d); k = k / d - 1; this.sx += dx * k; this.sz += dz * k; }
    }
    return this;
  };
  /* a round thing to slide along, or a square one: [x, z, radius] or [x, z,
     half as wide, half as deep].  Move it, or set .off, whenever you like. */
  Party.prototype.block = function (x, z, a, b) {
    var o = b === undefined ? { x: x, z: z, r: a } : { x: x, z: z, hw: a, hd: b, r: max(a, b) };
    this.blocks.push(o);
    return o;
  };
  Party.prototype.floor = function (x, z, size) {
    var F = CG.FLOORS[size], f = { x: x, z: z, size: size, r: F.r, bulbs: F.bulbs, room: F.room, keep: F.busy, busy: -99, off: false, seen: new Float32Array(F.bulbs), q: 0, crew: [] };
    for (var i = 0; i < f.bulbs; i++) f.seen[i] = -99;
    this.floors.push(f);
    return f;
  };
  /* anything that does something when a ring goes round it:
     {x, z, r, ring: fn(P, ring), off} */
  Party.prototype.thing = function (o) { this.things.push(o); return o; };
  /* somewhere clear, ``m`` from everything */
  Party.prototype.spot = function (m, test) {
    var W = this.W - 2 * m, H = this.H - 2 * m, i, x, z, k, b, ok, own = this.crowd('spot', null);
    for (i = 0; i < 160; i++) {
      x = (this.r() - 0.5) * W; z = (this.r() - 0.5) * H;
      if (!this.inside(x, z)) continue;
      ok = true;
      for (k = 0; k < this.blocks.length && ok; k++) {
        b = this.blocks[k];
        if (!b.off && (b.hw ? abs(this.dx(x - b.x)) < b.hw + m * 0.6 && abs(this.dz(z - b.z)) < b.hd + m * 0.6 : this.dist(x, z, b.x, b.z) < b.r + m * 0.6)) ok = false;
      }
      for (k = 0; k < this.floors.length && ok; k++) if (!this.floors[k].off && this.dist(x, z, this.floors[k].x, this.floors[k].z) < this.floors[k].r + 4) ok = false;
      if (!ok || (own && !own(this, x, z)) || (test && !test(x, z))) continue;
      return [x, z];
    }
    return [0, 0];
  };

  // ------------------------------------------------------------------ people
  /* Anybody at all.  x, z, and any of:
       by     'any' (run at them or ring them), 'ring' (only a ring will do) or
              'none' (leave them to the map)
       base   what they are worth (1, or 2 ringed, if nobody says)
       s      how many places they take (1)      solid  too big to run through
       look   who they are to look at             kind   anything the map sorts by
       who    a real player's number in the cast  vip    the guest book's entry */
  Party.prototype.person = function (o) {
    var g = { id: ++this.id, x: 0, z: 0, h: PI, by: 'any', v: 1, s: 1, d: 0, at: 'floor', born: this.beat, hop: -99, dizzy: 0, lost: 0, lit: false, due: 0, off: 0 };
    for (var k in o) g[k] = o[k];
    if (g.look === undefined) g.look = this.map.crowd && this.map.crowd.looks ? this.r.pick(this.map.crowd.looks) : 'guest';
    return g;
  };
  Party.prototype.guest = function (o) {
    var g = this.person(o);
    if (!g.solid && !g.free) { this.slide(g.x, g.z, 1.6); g.x = this.sx; g.z = this.sz; }
    if (g.solid) this.big = true;
    g.hx = g.x; g.hz = g.z;                 // where they belong
    this.guests.push(g);
    return g;
  };
  /* ``k`` people standing in a ring of radius r (or the usual one) */
  Party.prototype.group = function (x, z, k, o) {
    o = o || {};
    var r = o.r === undefined ? (k <= 2 ? 1.5 : 0.48 * k + 0.2) : o.r, turn = this.r() * TAU, out = [], g = ++this.id, q, a, i, n;
    for (i = 0; i < k; i++) {
      a = turn + i / k * TAU + (o.neat ? 0 : (this.r() - 0.5) * 0.3 / max(1, k / 4)); q = {};
      for (n in o) if (n !== 'r' && n !== 'neat') q[n] = o[n];
      q.x = x + sin(a) * r; q.z = z + cos(a) * r; q.h = a + PI; q.group = g;
      out.push(this.guest(q));
    }
    return out;
  };
  Party.prototype.sizeOf = function (small) {
    var mix = this.crowd('mix', [0.3, 0.75]), u = this.r();
    if (small === false) return this.r() < mix[1] ? 4 + floor(this.r() * 4) : 8 + floor(this.r() * 5);
    return u < mix[0] ? 1 + floor(this.r() * 2) : u < mix[1] ? 4 + floor(this.r() * 4) : 8 + floor(this.r() * 5);
  };
  Party.prototype.fill = function (n) {
    var i = 0, k, at, shy;
    while (this.guests.length < n && i++ < 200) {
      k = min(this.sizeOf(), n - this.guests.length); at = this.spot(5);
      shy = k >= 3 && this.r() < this.crowd('shy', 0.4);
      if (this.near(at[0], at[1], 0.48 * k + 4)) continue;
      this.group(at[0], at[1], k, { by: shy ? 'ring' : 'any', shy: shy });
    }
  };
  Party.prototype.near = function (x, z, r) {
    for (var i = 0; i < this.guests.length; i++) if (this.dist(x, z, this.guests[i].x, this.guests[i].z) < r) return this.guests[i];
    return null;
  };
  /* the party goes on filling up, never in front of your nose */
  Party.prototype.refill = function (dt) {
    if (this.map.crowd && this.map.crowd.none) return;
    this.owed = min(14, (this.owed || 0) + dt * this.crowd('refill', 0.8));
    if (this.owed < 6 || this.guests.length >= this.crowd('n', 80)) return;
    this.owed -= 6;
    for (var t = 0; t < 12; t++) {
      var at = this.spot(5), k = this.sizeOf(false), shy = this.r() < this.crowd('shy', 0.4);
      if (this.dist(at[0], at[1], this.me.x, this.me.z) < 26 || this.near(at[0], at[1], 0.48 * k + 3)) continue;
      this.arrive(at[0], at[1], k, { by: shy ? 'ring' : 'any', shy: shy });
      return;
    }
  };
  /* a group that turns up in a puff, and counts two beats later */
  Party.prototype.arrive = function (x, z, k, o) {
    var l = this.group(x, z, k, o), b = this.beat;
    l.forEach(function (g) { g.born = b; g.fresh = true; });
    this.tell('arrive', { x: x, z: z, list: l });
    return l;
  };
  /* the real people: the first in the first group you will meet, the rest
     about the place; some lead the rival lines (see rival) */
  Party.prototype.seatCast = function () {
    var n = this.cast.length, lead = (this.map.rivals && this.map.rivals.n !== undefined ? this.map.rivals.n : 3), me = this.me, i, k = 0;
    var l = this.guests.filter(function (g) { return !g.vip && !g.kind && g.s === 1 && g.by !== 'none' && !g.odd; });
    l.sort(function (a, b) { return (a.x - me.x) * (a.x - me.x) + (a.z - me.z) * (a.z - me.z) - (b.x - me.x) * (b.x - me.x) - (b.z - me.z) * (b.z - me.z); });
    this.leaders = [];
    for (i = n - 1; i >= 0 && this.leaders.length < lead && i > 0; i--) this.leaders.push(i);
    for (i = 0; i < n - this.leaders.length && l.length; i++) {
      var g = l[min(l.length - 1, i === 0 ? 0 : floor(2 + k++ * (l.length - 2) / 9))];
      if (g.who === undefined) { g.who = i; g.friend = !!this.cast[i].friend; }
    }
  };
  /* A guest for the book: v is the map's entry, {id, look, at: [x, z], base,
     when: fn(P) (not here until it says so), move: fn(P, o, dt)} */
  Party.prototype.vip = function (v, k) {
    var P = this;
    if (v.when) { this.todo.push({ beat: -99, test: function () { return v.when(P); }, run: function () { enter(); } }); return; }
    enter();
    function enter() {
      var at = typeof v.at === 'function' ? v.at(P) : v.at || P.spot(8);
      var o = { x: at[0], z: at[1], by: v.by || 'ring', base: v.base || 10, look: v.look || v.id, vip: v, n: k, odd: true, s: v.s || 1, solid: v.solid, h: v.h === undefined ? PI : v.h, born: P.beat, fresh: P.beat > 0 };
      for (var q in v.is) o[q] = v.is[q];
      var g = P.guest(o);
      if (v.enter) v.enter(P, g);
      if (P.beat > 0) P.tell('vip', { one: g });
    }
  };
  Party.prototype.vipOf = function (id) {
    var hit = null;
    this.all(function (g) { if (g.vip && g.vip.id === id) hit = g; });
    return hit;
  };
  /* everybody: on the floor, on their way over, in every line */
  Party.prototype.all = function (fn) {
    var i, l, k;
    for (i = 0; i < this.guests.length; i++) fn(this.guests[i]);
    for (l = 0; l < this.lines.length; l++) {
      for (k = 0; k < this.lines[l].members.length; k++) fn(this.lines[l].members[k]);
      for (k = 0; k < this.lines[l].coming.length; k++) fn(this.lines[l].coming[k]);
    }
  };
  Party.prototype.drop = function (g) { var i = this.guests.indexOf(g); if (i >= 0) this.guests.splice(i, 1); return i >= 0; };
  /* send guests home: everybody the test picks */
  Party.prototype.clear = function (test, why) {
    var out = [], keep = [];
    this.guests.forEach(function (g) { (test(g) ? out : keep).push(g); });
    this.guests = keep;
    if (out.length) this.tell('leave', { list: out, why: why || '' });
    return out;
  };

  /* what somebody adds to a line, the way they were caught */
  Party.prototype.worth = function (g, ringed) {
    if (g.kept) return g.v;
    var v = g.base !== undefined ? g.base : (ringed ? 2 : 1);
    if (g.who !== undefined) v += 1;
    return this.map.worth ? this.map.worth(this, g, ringed, v) : v;
  };
  /* Somebody joins a line.  They wait their turn (four to the beat) and hop in
     right behind the leader; a full line pays them on the spot instead. */
  Party.prototype.take = function (L, g, ringed) {
    this.drop(g);
    g.v = this.worth(g, ringed);
    g.lit = L.player && (ringed || g.lit) || g.vip !== undefined;
    if (L.player) {
      if (g.lost) this.recover(g); else { this.stats.taken++; if (ringed) this.stats.ringed++; else this.stats.run++; }
      if (this.map.onTake) this.map.onTake(this, g, ringed, L);
    }
    g.kept = true; g.shy = false; g.lost = 0; g.from = g.group; g.group = 0;
    if (L.booked() + g.s > T.full) {
      g.at = 'away'; g.kept = false;
      if (L.player) this.points(10 * g.v, g.x, g.z, 'extra');
      this.tell('away', { one: g, line: L });
      return false;
    }
    g.at = 'coming'; g.line = L; g.off = ringed ? Math.ceil(this.beat * 2 + 0.2) / 2 : this.beat;
    g.due = L.player ? max(g.off + (ringed ? 0.25 : 0), L.due + 1 / T.joins) : this.beat;
    L.due = g.due;
    L.coming.push(g);
    this.tell('take', { line: L, one: g, ringed: !!ringed });
    return true;
  };
  Party.prototype.points = function (n, x, z, why) {
    n = Math.round(n);
    this.score += n;
    this.tell('points', { n: n, x: x, z: z, why: why || '' });
    return n;
  };
  /* the map's trick has been pulled off (the autopilot is judged on it) */
  Party.prototype.trick = function (n) { this.stats.trick += n || 1; };

  // ------------------------------------------------------------------- time
  Party.prototype.at = function (beat, fn) { this.todo.push({ beat: beat, run: fn }); };
  Party.prototype.when = function (test, fn) { this.todo.push({ beat: -99, test: test, run: fn }); };
  Party.prototype.section = function (b) {
    var p = this.plan, i;
    if (b === undefined) b = this.beat;
    for (i = 0; i < p.length; i++) if (b >= p[i].from && b < p[i].to) return p[i];
    return b < 0 ? p[0] : p[p.length - 1];
  };
  Party.prototype.chorus = function (b) { if (b === undefined) b = this.beat; return b >= 0 && !!this.section(b).two; };
  /* beats until the next chorus, 999 if there is none to come */
  Party.prototype.toChorus = function () { for (var i = 0; i < this.plan.length; i++) if (this.plan[i].two && this.plan[i].from > this.beat) return this.plan[i].from - this.beat; return 999; };
  Party.prototype.chorusLeft = function () { return this.chorus() ? this.section().to - this.beat : 0; };

  Party.prototype.advance = function (beats) {
    var n = max(1, Math.ceil(beats / T.step - 1e-6)), dt = beats / n;
    for (var i = 0; i < n && !this.over; i++) this.tick(dt);
  };
  Party.prototype.tick = function (dt) {
    var map = this.map, i, g, L, b, l;
    this.dt = dt; this.beat += dt;
    b = floor(this.beat);
    if (b !== this.beatN) {
      this.beatN = b;
      var s = this.section();
      if (s !== this.sec && this.beat >= 0) { this.sec = s; if (map.section) map.section(this, s); this.tell('section', { section: s }); }
      if (map.beat) map.beat(this, b);
      this.tell('beat', { n: b });
      this.crown();
    }
    for (i = 0; i < this.todo.length; i++) {
      var q = this.todo[i];
      if (this.beat < q.beat || (q.test && !q.test())) continue;
      this.todo.splice(i--, 1);
      q.run(this);
    }
    if (map.tick) map.tick(this, dt);
    for (i = this.guests.length - 1; i >= 0; i--) {
      g = this.guests[i];
      if (g.dizzy > 0) g.dizzy -= dt;
      if (g.lost > 0 && (g.lost -= dt) <= 0) this.forget(g);
      if (g.vip && g.vip.move && g.at === 'floor' && !(g.dizzy > 0)) g.vip.move(this, g, dt);
    }
    if (this.beat >= 0) this.refill(dt);
    for (i = this.gone.length - 1; i >= 0; i--) if (this.beat > this.gone[i].beat) { var d = this.gone.splice(i, 1)[0]; this.rival(d.i, 3); }
    l = this.lines.slice();
    for (i = 0; i < l.length; i++) {
      L = l[i];
      if (this.beat < 0 && !(L.show)) { this.idle(L, dt); continue; }
      if (L.stun <= 0) this.think(L, dt);
      if (L.player) { this.look(L); this.heyBuffered(L); }
      L.steps(dt);
      if (L.stun > 0) continue;
      this.touches(L, dt);
      this.crashes(L);
      if (L.stun > 0) continue;
      if (!this.bulbs(L)) this.rings(L);
    }
    if (map.after) map.after(this, dt);
    if (this.beat >= this.end) this.finish(dt);
  };
  /* before the first beat everybody dances on the spot */
  Party.prototype.idle = function (L) { L.moved = 0; };
  Party.prototype.think = function (L, dt) { if (CG.think) CG.think(this, L, dt); };
  /* the band holds its last note while you finish a floor you are half way round */
  Party.prototype.finish = function (dt) {
    var q = 0, i, f;
    for (i = 0; i < this.floors.length; i++) { f = this.floors[i]; if (this.open(f) && this.dist(this.me.x, this.me.z, f.x, f.z) < f.r + 6) q = max(q, f.q); }
    if (this.held < T.hold && q >= 0.5 && !this.lastBank) { if (!this.held) this.tell('hold', {}); this.held += dt; return; }
    this.over = true;
    var left = Math.round(this.me.worth() * 10);
    this.left = left;
    if (left) this.points(left, this.me.x, this.me.z, 'last');
    this.tell('end', {});
  };
  Party.prototype.crown = function () {
    var best = null, n = 5, i;
    for (i = 0; i < this.lines.length; i++) { var k = this.lines[i].slots(); if (k > n || (k === n && this.lines[i] === this.king)) { n = k; best = this.lines[i]; } }
    if (best !== this.king) { this.king = best; this.tell('crown', { line: best }); }
  };

  // ------------------------------------------------------------- the HEY!
  /* x1.6 for two beats, three if it lands on the beat.  Asked for a little
     early it waits until it can. */
  Party.prototype.hey = function (L) {
    L = L || this.me;
    L.heyAsk = this.beat;
    return this.heyBuffered(L);
  };
  Party.prototype.heyBuffered = function (L) {
    if (this.beat - L.heyAsk > T.heyEarly || L.stun > 0 || this.beat < 0 || this.beat < L.heyAt) return false;
    var off = abs(this.beat - Math.round(this.beat)), good = off < T.heyNear;
    L.heyAsk = -9; L.heyAt = this.beat + T.heyAgain; L.hey = good ? T.heyBest : T.heyLong;
    if (L.player) this.stats.heys++;
    this.tell('hey', { line: L, good: good });
    return true;
  };

  // ------------------------------------------------------------ catching people
  /* You catch with your front, not your side, so running round a circle of
     people never picks them off one by one. */
  Party.prototype.touches = function (L, dt) {
    var i, g, dx, dz, d, map = this.map, few = L.player && L.members.length < 2, near = few ? T.lone : T.touch;
    if (!L.player && L.booked() >= L.cap) return;
    for (i = this.guests.length - 1; i >= 0; i--) {
      g = this.guests[i];
      dx = g.x - L.x; dz = g.z - L.z;
      if (this.wrapped) { dx = this.dx(dx); dz = this.dz(dz); }
      if (dx > T.reach || dx < -T.reach || dz > T.reach || dz < -T.reach) continue;
      if (g.by !== 'any' || g.dizzy > 0 || (g.fresh && this.beat < g.born + 2)) continue;
      if (map.canRun && !map.canRun(this, L, g)) continue;
      d = sqrt(dx * dx + dz * dz);
      if (d < near) this.take(L, g, false);
      else if (L.player && d < T.reach && abs(wrap(atan2(dx, dz) - L.h)) < T.cone) {
        var k = T.step_in * dt / d;
        g.x -= dx * k; g.z -= dz * k; g.keen = this.beat;
      }
    }
  };

  // --------------------------------------------------------------------- rings
  /* The ring you are about to close, from sixteen studs off: how far to go,
     which way, what is in it.  The best place on your own line is the one
     nearest your nose, and dead ahead beats beside you. */
  Party.prototype.look = function (L) {
    if (this.map.look_ && this.map.look_(this, L)) return;
    this.peekT = (this.peekT || 0) - this.dt;
    var k = this.peek;
    if (L.lock > 0.35 || L.stun > 0) { this.peek = null; return; }
    if (this.peekT > 0 && k) {                    // between two looks: only the distance changes
      this.path(L, k.i, qa);
      var ex = qa[0] - L.x, ez = qa[1] - L.z;
      k.gap = sqrt(ex * ex + ez * ez); k.to = atan2(ex, ez); k.x = qa[0]; k.z = qa[1];
      if (k.gap < T.peek) return;
    }
    if (this.peekT > 0) return;
    this.peekT = 1 / 12;
    var best = null, bc = 1e9, n = min(L.top - max(0, L.top - KEEP + 4), floor((L.len() + L.linger) / T.sample)), i, dx, dz, d, a, c;
    for (i = floor(T.back / T.sample); i <= n; i++) {
      var q = (L.top - i) & MASK;
      dx = L.px[q] - L.x; dz = L.pz[q] - L.z;
      d = dx * dx + dz * dz;
      if (d > T.peek * T.peek) continue;
      d = sqrt(d); a = abs(wrap(atan2(dx, dz) - L.h - clamp(L.w * 0.5, -0.8, 0.8)));
      if (a > 1.9 && d > T.snap + 1) continue;
      c = d + a * 4.5;
      if (c < bc) { bc = c; best = i; }
    }
    if (best === null) { this.peek = null; return; }
    var poly = this.polyOf(L, best), area = areaOf(poly), r;
    if (area < T.area) { this.peek = null; return; }
    r = this.within(poly, area, L);
    this.path(L, L.top - best, qa);
    dx = qa[0] - L.x; dz = qa[1] - L.z;
    this.peek = { i: L.top - best, gap: sqrt(dx * dx + dz * dz), to: atan2(dx, dz), x: qa[0], z: qa[1], poly: poly, area: area, list: r.list, things: r.things, rivals: r.rivals,
                  n: r.list.length, short: r.short, worth: r.list.length + r.things.length + r.rivals.length };
    if (this.map.judge) this.map.judge(this, this.peek);       // may set .good (true or false) and .text
  };
  Party.prototype.path = function (L, i, out) { out[0] = L.px[i & MASK]; out[1] = L.pz[i & MASK]; return out; };
  /* the path from i samples back up to the leader, as a shape */
  Party.prototype.polyOf = function (L, i) {
    var out = [], k;
    for (k = L.top - i; k <= L.top; k++) out.push([L.px[k & MASK], L.pz[k & MASK]]);
    out.push([L.x, L.z]);
    return out;
  };
  /* who and what is inside a shape */
  var probe = [0, 0];
  Party.prototype.within = function (poly, area, L) {
    var x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9, i, q, P = this, w = this.wrapped, out = { list: [], things: [], rivals: [], poly: poly, area: area, line: L };
    for (i = 0; i < poly.length; i++) { q = poly[i]; if (q[0] < x0) x0 = q[0]; if (q[0] > x1) x1 = q[0]; if (q[1] < z0) z0 = q[1]; if (q[1] > z1) z1 = q[1]; }
    function inn(x, z) {
      if (w) { x = x0 + PK.mod(x - x0, w); z = z0 + PK.mod(z - z0, w); }
      return x >= x0 && x <= x1 && z >= z0 && z <= z1 && insideOf(poly, x, z);
    }
    out.has = inn; out.x = (x0 + x1) / 2; out.z = (z0 + z1) / 2; out.box = [x0, z0, x1, z1];
    var g, near = [];
    for (i = 0; i < this.guests.length; i++) {
      g = this.guests[i];
      if (g.by === 'none' || (g.fresh && this.beat < g.born + 1)) continue;
      if (inn(g.x, g.z)) { if (!g.solid || area > PI * g.solid * g.solid) out.list.push(g); } else if (g.group && L.player) near.push(g);
    }
    // friends who came together go together: if most of a circle is inside, whoever is just outside comes too
    out.short = 0;
    if (near.length && out.list.length) {
      var inn_ = {}, out_ = {};
      out.list.forEach(function (q) { if (q.group) inn_[q.group] = (inn_[q.group] || 0) + 1; });
      near.forEach(function (q) { if (inn_[q.group]) out_[q.group] = (out_[q.group] || 0) + 1; });
      near.forEach(function (q) {
        var a = inn_[q.group], b = out_[q.group];
        if (!a) return;
        if (!P.map.strict && a >= b * 1.5 && edge(poly, q.x, q.z) < T.along) out.list.push(q); else out.short++;
      });
    }
    for (i = 0; i < this.things.length; i++) {
      g = this.things[i];
      if (g.off || (g.by && !g.by(P, L)) || area < PI * g.r * g.r * 0.95) continue;
      if (inn(g.x, g.z)) out.things.push(g);
    }
    if (L.player) for (i = 0; i < this.lines.length; i++) {
      var R = this.lines[i], n = R.members.length, k, k2;
      if (R === L || R.stun > 0 || R.show) continue;
      if (inn(R.x, R.z)) {
        for (k = 0, k2 = 1; k < n; k++) { R.point(R.members[k].d, probe); if (inn(probe[0], probe[1])) k2++; }
        if (k2 >= 0.6 * (n + 1)) { out.rivals.push({ line: R, all: true, n: n }); continue; }
      }
      // or just the loose end of one
      var from = R.looseFrom(), tail = 0;
      for (k = n - 1; k >= from; k--) { R.point(R.members[k].d, probe); if (inn(probe[0], probe[1])) tail++; else break; }
      if (tail) out.rivals.push({ line: R, all: false, n: tail });
    }
    return out;
  };
  Party.prototype.rings = function (L) {
    if (L.lock > 0) return;
    if (this.map.close && this.map.close(this, L)) return;
    var n = min(L.top - max(0, L.top - KEEP + 4), floor((L.len() + L.linger) / T.sample)), i, dx, dz;
    for (i = floor(T.back / T.sample); i <= n; i++) {
      var q = (L.top - i) & MASK;
      dx = L.px[q] - L.x; dz = L.pz[q] - L.z;
      if (this.wrapped) { dx = this.dx(dx); dz = this.dz(dz); }
      if (dx * dx + dz * dz >= T.snap * T.snap) continue;
      if (this.wrapped) {                                  // met your own tail coming the other way round the world
        var fx = L.px[q] - L.x, fz = L.pz[q] - L.z;
        if (fx * fx + fz * fz > 36) { L.lock = 4; if (this.map.onRound) this.map.onRound(this, L, i * T.sample); return; }
      }
      var poly = this.polyOf(L, i), area = areaOf(poly);
      if (area < T.area) return;
      this.close(L, poly, area, i * T.sample);
      return;
    }
  };
  /* A ring is closed.  ``d``: how far back along the line it met.  A map with
     rings of its own (half ones, say) calls this with the whole shape. */
  Party.prototype.close = function (L, poly, area, d) {
    var ring = this.within(poly, area, L), map = this.map, P = this, i, k, n, r;
    ring.d = d; ring.n = ring.list.length;
    L.lock = 1;
    if (map.sift) ring.list = map.sift(this, ring) || ring.list;
    if (L.player && this.peek) this.peek = null;
    ring.list.forEach(function (g) { P.take(L, g, true); });
    n = ring.n;
    if (L.player) {
      this.stats.rings += n ? 1 : 0;
      if (n) { this.stats.sizes.push(n); this.stats.biggest = max(this.stats.biggest, n); }
      ring.points = this.ringPoints(n);
      this.stats.ringPoints += ring.points;
      for (i = 0; i < ring.rivals.length; i++) {
        r = ring.rivals[i];
        if (r.all) this.capture(L, r.line);
        else { var tail = r.line.members.splice(r.line.members.length - r.n, r.n); for (k = 0; k < tail.length; k++) this.swap(L, tail[k]); this.points(20 * tail.length, ring.x, ring.z, 'cut'); this.stats.cuts += tail.length; this.tell('cut', { line: L, from: r.line, list: tail, ring: true }); }
      }
      if (ring.points) this.points(ring.points, ring.x, ring.z, 'ring');
    }
    this.tell('ring', ring);
    ring.things.forEach(function (t) { if (t.ring) t.ring(P, ring, t); });
    if (map.onRing) map.onRing(this, ring);
    return ring;
  };
  Party.prototype.ringPoints = function (n) { return n < 3 ? 0 : (n < 6 ? 20 : (n < 10 ? 30 : (n < 16 ? 40 : 50))) * n; };
  /* a dancer changes lines without touching the ground */
  Party.prototype.swap = function (L, g, v) {
    var from = g.line;
    if (from) { from.point(g.d, probe); g.x = probe[0]; g.z = probe[1]; }
    g.v = max(v || (L.player ? 2 : 1), L.player ? g.v : 1); g.kept = false;
    if (g.vip) g.v = max(g.v, 10);
    g.kept = true; g.lit = L.player || g.vip !== undefined;
    if (L.booked() + g.s > T.full) { g.at = 'away'; if (L.player) this.points(10 * g.v, g.x, g.z, 'extra'); this.tell('away', { one: g, line: L }); return; }
    g.at = 'coming'; g.line = L; g.off = this.beat; g.due = L.player ? max(this.beat, L.due + 1 / T.joins) : this.beat; L.due = g.due;
    L.coming.push(g);
  };
  /* a whole rival line, leader and all */
  Party.prototype.capture = function (L, R) {
    var P = this, m = R.members, n = m.length, i;
    var g = this.person({ x: R.x, z: R.z, h: R.h, look: R.look || 'guest', who: R.who, base: 5, v: 5, leader: true });
    R.members = [];
    for (i = 0; i < n; i++) { R.point(m[i].d, probe); m[i].x = probe[0]; m[i].z = probe[1]; m[i].line = null; this.swap(L, m[i], 2); }
    this.swap(L, g, 5);
    this.points(300, R.x, R.z, 'capture');
    this.stats.captured++;
    this.remove(R);
    this.tell('capture', { line: L, from: R, n: n, one: g });
    void P;
  };
  Party.prototype.remove = function (R) {
    var i = this.lines.indexOf(R);
    if (i >= 0) this.lines.splice(i, 1);
    this.gone.push({ beat: this.beat + 8, i: R.i });
  };

  // ------------------------------------------------------------- dance floors
  Party.prototype.open = function (f) { return !f.off && f.busy <= this.beat; };
  /* how many dancers it takes to reach round one */
  Party.prototype.need = function (f) { return max(0, Math.ceil((TAU * (f.r + 2) * 0.98 - T.pet - T.streamer) / T.gap)); };
  Party.prototype.bulbs = function (L) {
    var i, k, f, dx, dz, d, R, n, near, step = L.player ? 1 : 2, banked = false;
    for (i = 0; i < this.floors.length; i++) {
      f = this.floors[i];
      if (L.player) f.near = false;
      if (!this.open(f)) { if (L.player) f.q = 0; continue; }
      dx = this.dx(L.x - f.x); dz = this.dz(L.z - f.z); R = f.r + 2;
      near = dx * dx + dz * dz < (f.r + 6) * (f.r + 6);
      if (!near && !(L.player && f.q > 0)) continue;
      if (!near && !L.player) continue;
      n = f.bulbs;
      var seen = L.player ? f.seen : (f.mask || (f.mask = new Float32Array(n))), top = floor(L.len() / T.sample), c = 0;
      if (!L.player) for (k = 0; k < n; k++) seen[k] = -99;
      for (k = 0; k <= top; k += step) {
        var q = (L.top - k) & MASK;
        dx = L.px[q] - f.x; dz = L.pz[q] - f.z;
        if (this.wrapped) { dx = this.dx(dx); dz = this.dz(dz); }
        d = dx * dx + dz * dz;
        if (d < (R - T.bulb) * (R - T.bulb) || d > (R + T.bulb) * (R + T.bulb)) continue;
        d = sqrt(d);
        var a = atan2(dx, dz), sp = Math.acos(clamp((d * d + R * R - T.bulb * T.bulb) / (2 * d * R), -1, 1));
        for (var j = Math.ceil((a - sp) / TAU * n); j <= floor((a + sp) / TAU * n); j++) seen[((j % n) + n) % n] = this.beat;
      }
      for (k = 0; k < n; k++) if (this.beat - seen[k] <= T.bulbHold) c++;
      if (L.player) {
        if (c > f.lit_) this.tell('bulb', { floor: f, n: c });
        f.lit_ = c; f.q = c / n; f.near = near;
      }
      if (c / n >= T.lit && L.lock <= 0 && L.members.length && !banked) { this.bank(L, f); banked = true; }
    }
    return banked;
  };
  Party.prototype.bank = function (L, f) {
    var n = L.slots(), worth = L.worth(), times = L.times(), two = this.chorus() ? 2 : 1, own = this.map.floorTimes ? this.map.floorTimes(this, f) : 1;
    var pts = Math.round(10 * worth * times * two * own), crew = L.members, i, m, P = this;
    for (i = 0; i < crew.length; i++) { m = crew[i]; m.at = 'crew'; m.bankAt = this.beat + (i + 1) / 8; m.arc = L.s - m.d; }
    L.members = []; L.lock = 2;
    f.busy = this.beat + f.keep; f.q = 0; f.lit_ = 0; f.two = two;
    for (i = 0; i < f.bulbs; i++) f.seen[i] = -99;
    var b = { line: L, floor: f, crew: crew, n: n, worth: worth, times: times, two: two, own: own, points: pts, beat: this.beat };
    if (L.player) {
      this.stats.banks.push({ beat: this.beat, n: n, points: pts, two: two });
      this.stats.banked += crew.length;
      if (two > 1) this.stats.chorusBanks++;
      if (this.beat >= this.end) this.lastBank = true;
      crew.forEach(function (g) { if (g.vip) { P.stats.signed.push(g.vip.id); P.tell('sign', { one: g, floor: f }); } });
      this.points(pts, f.x, f.z, 'bank');
    }
    if (this.map.onBank) this.map.onBank(this, b);
    this.tell('bank', b);
    return pts;
  };

  // --------------------------------------------------------- running into people
  Party.prototype.crashes = function (L) {
    if (L.stun > 0 || L.grace > 0) return;
    var near = L.player ? T.crash : T.rivalCrash, i, k, o, n, q, dx, dz;
    for (i = 0; i < this.lines.length; i++) {
      o = this.lines[i];
      if (o === L || o.stun > 0) continue;
      var solid = o.solid(), end = o.end() + 1.2;
      dx = this.dx(o.x - L.x); dz = this.dz(o.z - L.z);
      if (abs(dx) > end + 4 || abs(dz) > end + 4) continue;
      n = floor(solid / T.sample);
      for (k = 0; k <= n; k++) {
        q = (o.top - k) & MASK;
        dx = o.px[q] - L.x; dz = o.pz[q] - L.z;
        if (this.wrapped) { dx = this.dx(dx); dz = this.dz(dz); }
        if (dx * dx + dz * dz < near * near) { if (this.hit(L, o, k * T.sample, o.px[q], o.pz[q])) return; break; }
      }
      // through the arms in the air at the back
      if (o.members.length < 2) continue;
      for (k = n + 1; k <= floor(end / T.sample); k++) {
        q = (o.top - k) & MASK;
        dx = o.px[q] - L.x; dz = o.pz[q] - L.z;
        if (this.wrapped) { dx = this.dx(dx); dz = this.dz(dz); }
        if (dx * dx + dz * dz < T.cut * T.cut) { this.snip(L, o, k * T.sample); break; }
      }
    }
  };
  /* L's nose is in the solid part of o, d studs back.  True: something came of it */
  Party.prototype.hit = function (L, o, d, x, z) {
    var dir = o.heading(d), off = abs(wrap(dir - L.h)), side, P = this;
    if (off > PI / 2) off = PI - off;
    var px = this.dx(L.x - x), pz = this.dz(L.z - z);
    side = px * cos(dir) - pz * sin(dir) < 0 ? -1 : 1;
    if (off < T.brush && d > 1.5) {                          // a shoulder: along it, with a "sorry!"
      L.x += cos(dir) * side * 0.4; L.z -= sin(dir) * side * 0.4;
      if (this.beat - (L.brushed || -9) > 2) this.tell('brush', { line: L, other: o });
      L.brushed = this.beat;
      return true;
    }
    if (L.player && this.beat >= L.bubbleAt) {               // the bubble has it
      L.bubbleAt = this.beat + T.bubble; this.stats.pops++;
      L.point_(dir + (cos(dir - L.h) < 0 ? PI : 0) + side * 0.35, 0.8);
      L.x += cos(dir) * side * 1.6; L.z -= sin(dir) * side * 1.6; L.grace = 1.5;
      this.tell('pop', { line: L, other: o });
      return true;
    }
    if (L.player) L.bubbleAt = 0;
    var n = this.scatter(L, 'line', { x: x, z: z, by: o });
    if (o.player) {
      this.points(150, x, z, 'pileup'); this.stats.pileups++;
      var hitOne = null, bd = 9;
      o.members.forEach(function (m) { if (abs(m.d - d) < bd) { bd = abs(m.d - d); hitOne = m; } });
      this.tell('pileup', { line: L, n: n, x: x, z: z, one: hitOne });
    }
    if (!L.player) L.stun = 4;
    void P;
    return true;
  };
  /* Everybody in it goes flying.  Yours sit dizzy for two beats, then stand
     about for sixteen looking for you. */
  Party.prototype.scatter = function (L, why, o) {
    var m = L.members.concat(L.coming), list = [], i, g, a, d;
    L.members = []; L.coming = []; L.crashes++;
    for (i = 0; i < m.length; i++) {
      g = m[i];
      if (g.at === 'line') { L.point(g.d, probe); g.x = probe[0]; g.z = probe[1]; }
      a = this.r() * TAU; d = 1.5 + this.r() * 3.5;
      g.fx = g.x; g.fz = g.z; g.hop = this.beat;
      this.slide(g.x + sin(a) * d, g.z + cos(a) * d, 0.8);
      g.x = this.sx; g.z = this.sz; g.at = 'floor'; g.by = 'any'; g.line = null; g.dizzy = 2 + i * 0.02; g.hx = g.x; g.hz = g.z;
      if (g.vip) g.by = 'any';
      if (L.player) { g.lost = T.lost + 2; g.kept = true; } else { g.kept = false; g.v = 1; g.lit = false; g.lost = 0; g.spilt = this.beat; }
      this.guests.push(g);
      if (g.solid) this.big = true;
      list.push(g);
    }
    L.stun = 1; L.grace = T.grace; L.lock = 1; L.hey = 0; L.bias = 0; L.w = 0;
    if (L.player) { this.stats.crashes++; this.loss = list.length ? { n: list.length, back: 0, until: this.beat + T.lost + 2 } : null; this.peek = null; }
    this.tell('crash', { line: L, list: list, why: why, x: o && o.x !== undefined ? o.x : L.x, z: o && o.z !== undefined ? o.z : L.z, by: o && o.by });
    return list.length;
  };
  Party.prototype.recover = function () {
    var l = this.loss;
    if (!l) return;
    l.back++;
    if (l.back >= l.n * 0.6 && l.n >= 3 && !l.done) { l.done = true; this.stats.saved++; this.points(100, this.me.x, this.me.z, 'saved'); this.tell('saved', { n: l.back }); }
  };
  Party.prototype.forget = function (g) {
    g.lost = 0; g.kept = false; g.lit = false; g.v = 1;
    if (g.vip) { g.by = g.vip.by || 'ring'; g.lit = false; return; }
    if (this.r() < 0.5) { this.drop(g); this.tell('leave', { list: [g], why: 'home' }); }
  };
  /* somebody has run through the loose end of o's line */
  Party.prototype.snip = function (L, o, d) {
    if (this.beat < o.cutAt) return;
    if (!L.player && !o.player) return;
    if (!L.player && !(this.map.rivals && this.map.rivals.steal)) return;
    var i = o.members.length, from = o.looseFrom(), list, k;
    while (i > from && o.members[i - 1].d > d - 1) i--;
    list = o.members.splice(i);
    if (!list.length) return;
    o.cutAt = this.beat + 4;
    for (k = 0; k < list.length; k++) { list[k].line = o; this.swap(L, list[k]); }
    if (L.player) { this.points(20 * list.length, L.x, L.z, 'cut'); this.stats.cuts += list.length; } else this.stats.stolen += list.length;
    this.tell('cut', { line: L, from: o, list: list, x: L.x, z: L.z });
  };
  /* Take people out of a line wherever they stand: test(x, z, one) true for
     the ones who go.  They are gone (served, left behind, eaten); the list
     comes back for whatever becomes of them. */
  Party.prototype.pluck = function (L, test, why) {
    var out = [], keep = [], i, m;
    for (i = 0; i < L.members.length; i++) {
      m = L.members[i]; L.point(m.d, probe);
      if (test(probe[0], probe[1], m)) { m.x = probe[0]; m.z = probe[1]; m.at = 'gone'; m.line = null; out.push(m); } else keep.push(m);
    }
    L.members = keep;
    if (out.length) this.tell('plucked', { line: L, list: out, why: why || '' });
    return out;
  };

  // ------------------------------------------------------------------- rivals
  var KINDS = CG.KINDS = ['drifter', 'grabber', 'showoff'];
  Party.prototype.rival = function (i, n) {
    var map = this.map, rv = map.rivals || {}, at, k = 0, L;
    do { at = rv.spot ? rv.spot(this, i) : this.spot(6); k++; } while (k < 30 && this.dist(at[0], at[1], this.me.x, this.me.z) < 40);
    L = new Line(this, { i: i, x: at[0], z: at[1], h: atan2(-at[0], -at[1]), pace: rv.speed || 0.9, nimble: 0.85, kind: KINDS[i % 3], who: this.leaders ? this.leaders[i % max(1, this.leaders.length)] : undefined });
    L.look = 'rival'; L.cap0 = rv.cap || 14; L.start = n; L.bot = { rival: true };
    Object.defineProperty(L, 'cap', { get: function () { return n + (this.cap0 - n) * clamp(this.P.beat / 96, 0, 1); } });
    for (k = 0; k < n; k++) { var g = this.person({ x: at[0], z: at[1] }); g.at = 'line'; g.line = L; L.members.push(g); }
    L.members.forEach(function (m, q) { m.d = L.goalOf(q); });
    this.lines.push(L);
    this.tell('rival', { line: L });
    return L;
  };

  // --------------------------------------------------------------- the thumb
  /* A thumb has the line on a lead.  The lead's far end trails after the thumb
     (at most ``long`` px behind), so what counts is which way the thumb has
     been going, wherever on the glass it is; a circle drawn with the thumb is a
     circle danced by the line.  px are for a phone 390 wide: k scales them. */
  function Reins(line, k) { this.line = line; this.k = k || 1; this.on = false; this.dir = null; this.ax = this.ay = 0; }
  Reins.DEAD = 9; Reins.LONG = 30;
  Reins.prototype.down = function (x, y) { this.on = true; this.ax = this.x = x; this.ay = this.y = y; this.curl = 0; };
  Reins.prototype.move = function (x, y) {
    if (!this.on) return;
    this.x = x; this.y = y;
    var dx = x - this.ax, dy = y - this.ay, d = sqrt(dx * dx + dy * dy), long = Reins.LONG * this.k;
    if (d > Reins.DEAD * this.k) {
      var dir = atan2(dx, -dy);
      var by = this.dir === null ? 0 : wrap(dir - this.dir), beat = this.line.P.beat;
      this.line.steer(dir, this.dir === null ? undefined : by);
      this.dir = dir;
      // most of the way round without a change of mind, in four beats or so, is a ring being drawn
      this.curl = this.curl * Math.pow(0.8, beat - (this.last || beat)) * (this.curl * by < 0 ? 0.7 : 1) + by;
      this.last = beat;
      if (abs(this.curl) > 4.2) this.line.looped = beat;
    }
    if (d > long) { this.ax = x - dx / d * long; this.ay = y - dy / d * long; }
  };
  Reins.prototype.up = function () { this.on = false; };

  CG.Line = Line; CG.Party = Party; CG.Reins = Reins;
})(typeof window !== 'undefined' ? window : globalThis);
