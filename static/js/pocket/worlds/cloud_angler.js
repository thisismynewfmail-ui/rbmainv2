/* CLOUD ANGLER -- the core.  (The guide for maps is written here.) */
(function (global) {
  'use strict';
  var PK = global.PK, CA = PK.CA = PK.CA || {};
  var clamp = PK.clamp, lerp = PK.lerp, TAU = PK.TAU, ease = PK.ease;
  var abs = Math.abs, min = Math.min, max = Math.max, sin = Math.sin, cos = Math.cos, hypot = Math.hypot;

  // ================================================================= numbers
  /* Everything that is a feeling and not a fact.  Depths are studs below the
     rim of the cloud, always counted as positive in here whichever way up the
     map is; speeds are studs a second. */
  var T = CA.T = {
    deep: 480,
    fall: function (d) { return 12 + 11 * Math.pow(clamp(d / 480, 0, 1), 0.8); },
    pull: 40, brake: 60,                 // how hard he picks up speed, and loses it
    chase: 18, top: 48, grip: 900,       // Little You after the thumb: spring, top speed, how fast that changes
    gain: [1.35, 1.5],                   // studs across for a stud of thumb: going down, coming up
    stand: 1.9,                          // from his middle to whatever he stands on
    body: 0.9, thing: 0.85, ahead: 0.6,  // going down he is small, and everything else is smaller than it looks
    reach: 1.5, up: 0.9, foe: 0.8,       // coming up he is all arms
    skim: 1.7, pay: [3, 4, 5, 6], lapse: 3.5,
    clean: 5,
    lip: 3, lipBy: 0.9, lipV: 14,
    run: 26, slip: 0.35,
    idle: 1.4, stay: 5,
    grace: 0.6, shove: 4,
    reel: 19, room: 12, under: 16, full: 1.15,
    linkG: 34, linkDamp: 0.985
  };
  CA.WORTH = { common: 50, uncommon: 110, rare: 240, sock: 300, big: 400, legend: 1000 };
  CA.BANDS = { S: [0, 95], T: [95, 150], M: [150, 230], U: [230, 350], D: [350, 480] };
  CA.LADDER = [1, 1, 1.15, 1.3, 1.45, 1.6, 1.8];

  // =============================================================== the world
  /* One run on one map.  Everything a map's twist is handed is this. */
  var World = CA.World = function (ctx) {
    var w = this, i;
    w.ctx = ctx; w.g = ctx.g; w.fx = ctx.fx; w.ui = ctx.ui; w.tw = ctx.tw; w.demo = ctx.demo;
    w.def = CA.whole(ctx.map, ctx.mapId);
    w.id = ctx.mapId;
    w.s = w.def.up ? 1 : -1;             // which way is further down the line
    w.half = w.def.half || 20;
    w.rng = PK.rng(ctx.seed);
    w.t = 0; w.clock = 0; w.rate = 1; w.pace = 1; w.slow = 1; w.phase = ''; w.pt = 0;
    w.d = 0; w.deep = 0; w.free = 0; w.line = 220; w.lineFull = 220; w.soap = 2; w.soapFull = 2;
    w.loops = 6; w.knots = 0; w.soft = 1; w.net = 1.2; w.grease = 1;
    w.chain = 0; w.chainT = 9; w.wash = -1; w.why = '';
    w.stats = { skims: 0, clean: 0, bumps: 0, hooked: 0, bundles: 0, lost: 0, bagged: 0, dropped: 0, bigs: 0 };
    w.floors = []; w.zones = w.def.zones || []; w.ents = []; w.men = []; w.items = []; w.heap = [];
    w.cam = { W: 24, H: 44, from: 0.28, pitch: -7, x: 0, y: 0, z: 0 };
    w.goal = { W: 24, H: 44, from: 0.28, pitch: -7, x: 0, y: 0, rate: 5 };
    w.refloor(0, w.def.floors);
    for (i = 0; i < (w.def.men || 1); i++) w.men.push(w.newMan(i));
    w.twist = (w.def.twist && w.def.twist(w)) || {};
    if (w.outfit) w.outfit();
    w.controls();
  };
  var W = World.prototype;

  /* the way from "how deep" to the renderer's own up and down */
  W.y = function (d) { return this.s * d; };
  /* ask the twist, if it has anything to say */
  W.ask = function (name, a, b, c) { var f = this.twist[name]; return f ? f.call(this.twist, a, b, c) : undefined; };

  W.newMan = function (i) {
    var pair = (this.def.men || 1) > 1;
    return {
      i: i, side: pair ? (i ? -1 : 1) : 0,
      x: pair ? (i ? -5 : 5) : 3, d: -1, v: 0, vx: 0, tx: pair ? (i ? -5 : 5) : 3,
      kick: 0, lean: 0, floor: null, last: null, slot: null, stood: null, idle: 0, stay: 0, grace: 0, act: null,
      ways: [], wake: [], spin: 0
    };
  };

  // =============================================================== the floors
  /* Floors as the maps write them -- [depth, [[x, width, more], ...], more] --
     made into objects.  ``from``: keep what is above this depth and replace
     the rest (a map whose world changes while you fall). */
  W.refloor = function (from, list) {
    var w = this, keep = w.floors.filter(function (f) { return f.d < from; });
    (list || []).forEach(function (q) {
      if (abs(q[0]) < from) return;
      var f = { d: abs(q[0]), th: 2, belt: 0, holes: [], i: 0 }, k;
      for (k in q[2]) f[k] = q[2][k];
      f.holes = (q[1] || []).map(function (h, n) {
        var o = { x: h[0], w: h[1], i: n, floor: f }, j;
        for (j in h[2]) o[j] = h[2][j];
        return o;
      });
      keep.push(f);
    });
    keep.sort(function (a, b) { return a.d - b.d; });
    keep.forEach(function (f, n) { f.i = n; });
    w.floors = keep;
  };
  /* is this hole open just now?  (shut: a map's own door that is still shut) */
  W.open = function (h, t) {
    if (h.shut) return false;
    var v = this.ask('open', h, t === undefined ? this.clock : t);
    return v === undefined ? true : !!v;
  };
  /* the stretch of rules at a depth */
  var PLAIN = {};
  W.zone = function (d) {
    var z = this.zones, i;
    for (i = 0; i < z.length; i++) if (d >= abs(z[i].from) && d < abs(z[i].to)) return z[i];
    return PLAIN;
  };
  W.nextFloor = function (d) {
    var f = this.floors, i;
    for (i = 0; i < f.length; i++) if (f[i].d > d) return f[i];
    return null;
  };

  // ============================================================= the thumb
  W.controls = function () {
    var w = this, input = w.ctx.input;
    function mine(f) { return !w.demo || /^auto/.test(f.id); }
    input.on('press', function (f) { if (mine(f)) w.press(f); });
    input.on('drag', function (f) { if (mine(f)) w.drag(f); });
    input.on('release', function (f) { if (mine(f)) w.lift(f); });
    input.on('tap', function (f) { if (mine(f)) w.tap(f); });
    input.on('swipe', function (dir, f) { if (mine(f)) w.swipe(dir, f); });
  };
  W.press = function (f) {
    f.marks = [[this.t, f.x, f.y]];
    if (this.phase === 'fly') this.skipFly();
    else if (this.phase === 'scoop' && this.openNet) this.openNet(f);
  };
  W.drag = function (f) {
    var w = this, ph = w.phase;
    if (!f.marks) f.marks = [];
    f.marks.push([w.t, f.x, f.y]);
    while (f.marks.length > 2 && w.t - f.marks[0][0] > 0.2) f.marks.shift();
    if (ph === 'drop' || ph === 'reel' || ph === 'turn') {
      w.push(f);
      if (ph === 'drop' && w.dropT > 1) w.yank(f);
    } else if (ph === 'heave') w.flickUp(f);
    else if (ph === 'scoop' && w.dragNet) w.dragNet(f);
    else if (ph === 'perch' && f.ty > 26 && f.ty > abs(f.tx)) w.cast();
  };
  /* the thumb pushes him about: he goes where it goes, from wherever he is */
  W.push = function (f) {
    var w = this, gain = T.gain[w.phase === 'drop' ? 0 : 1], dx = f.dx * w.unit * gain, men = w.men, i, m;
    for (i = 0; i < men.length; i++) {
      m = men[i];
      if (men.length > 1 && f.man !== undefined && f.man !== i) continue;
      var q = men.length > 1 && f.man === undefined && i ? -dx : dx;
      m.tx = clamp(m.tx + q, w.lo(m), w.hi(m));
      m.kick = clamp(m.kick + q * 0.09, -0.5, 0.5);
    }
    if (w.onSteer) w.onSteer(dx);
  };
  W.lo = function (m) { return m.side > 0 ? 1.9 : 1 - this.half; };
  W.hi = function (m) { return m.side < 0 ? -1.9 : this.half - 1; };
  /* flick up, hard and straight: turn now */
  W.yank = function (f) {
    var a = f.marks[0], dx = f.x - a[1], dy = a[2] - f.y;
    if (dy > 70 && dy > 2.2 * abs(dx)) this.turn('yank');
  };
  W.lift = function (f) { if (this.phase === 'scoop' && this.shutNet) this.shutNet(f); };
  W.tap = function (f) {
    if (this.phase === 'perch') { if (!(this.touchPerch && this.touchPerch(f))) this.cast(); }
  };
  W.swipe = function (dir) {
    if (this.phase === 'perch' && dir === 'down') this.cast();
    else if (this.phase === 'drop' && dir === 'up' && this.dropT > 1 && arguments[1] && arguments[1].id === 'key') this.turn('yank');
  };

  // ============================================================= the phases
  W.go = function (phase) { this.phase = phase; this.pt = 0; };

  W.update = function (dt) {
    var w = this, ph = w.phase, real = dt, step;
    w.unit = w.viewW / max(1, w.g.cssW);
    dt *= w.slow;
    w.t += real; w.pt += real;
    w.clock += dt * w.rate * w.pace;
    if (w.twist.tick) w.twist.tick(dt);
    step = w[ph + 'Step'];
    if (step) step.call(w, dt, real);
    w.moveAll(dt);
    if (w.live) w.live(dt, real);
    w.look(real);
  };

  // ------------------------------------------------------------- the drop
  W.cast = function () {
    var w = this;
    if (w.phase !== 'perch' && w.phase !== 'fly') return;
    w.go('drop');
    w.dropT = 0; w.wash = -1;
    w.men.forEach(function (m) { m.v = 6; m.d = 0; m.tx = m.x; });
    w.aim({ W: 24, H: 44, from: 0.28, pitch: -7 }, 6);
    if (w.onCast) w.onCast();
    w.ask('cast');
  };
  W.dropStep = function (dt) {
    var w = this, i, m;
    w.dropT += dt; w.chainT += dt;
    if (w.twist.drop) w.twist.drop(dt);
    for (i = 0; i < w.men.length && w.phase === 'drop'; i++) w.fallOne(w.men[i], dt);
    if (w.phase !== 'drop') return;
    m = w.men[0];
    w.d = m.d;
    if (w.d > w.deep) w.deep = w.d;
    for (i = 0; i < w.men.length && w.phase === 'drop'; i++) w.meetDown(w.men[i]);
    if (w.phase === 'drop' && !w.endless && w.d >= w.line + w.free) w.turn('line');
  };

  /* one of him, falling, or running about on somebody's floor */
  W.fallOne = function (m, dt) {
    var w = this, z = w.zone(m.d), f, h, i, vt, nd, q;
    m.grace = max(0, m.grace - dt);
    if (m.act) { if (m.act(dt, m) === false) m.act = null; return; }
    if (w.twist.fall && w.twist.fall(m, dt)) return;
    w.steer(m, dt, (z.steer || 1) * (m.slot ? 1 : 1));
    if (z.push) m.x += (typeof z.push === 'function' ? z.push(m, w.clock) : z.push) * dt;
    m.x = clamp(m.x, w.lo(m), w.hi(m));

    if (m.floor) { w.standOne(m, dt); return; }

    vt = T.fall(m.d) * w.soft * (z.fall || 1);
    q = w.ask('speed', vt, m);
    if (q !== undefined) vt = q;
    m.v += clamp(vt - m.v, -T.brake * dt, T.pull * dt);
    nd = m.d + m.v * dt;

    // inside a hole its walls hold him
    if (m.slot) {
      h = m.slot; f = h.floor;
      m.x = clamp(m.x, h.x - h.w / 2 + 0.6, h.x + h.w / 2 - 0.6);
      if (m.d < f.d && nd >= f.d) w.through(m, h);
      if (nd > f.d + f.th + 0.8 || nd < f.d - T.stand - 0.4) m.slot = null;
      m.d = nd;
      return;
    }
    // is there a floor in the way?
    for (i = 0; i < w.floors.length; i++) {
      f = w.floors[i];
      var top = f.d - T.stand;
      if (top < m.d - 0.01) continue;
      if (top > nd + T.lip) break;
      if (w.solidFloor(f, m.x) === false) continue;
      h = w.holeAt(f, m.x, T.slip);
      if (!h && top > m.d && !f.span) {              // the lip rolls a near miss in
        q = w.holeAt(f, m.x, -T.lipBy);
        if (q && w.open(q)) m.x += clamp(q.x - m.x, -T.lipV * dt, T.lipV * dt);
      }
      if (nd < top) continue;
      if (h && w.open(h)) { m.slot = h; h.slotAt = w.t; continue; }
      if (w.land(m, f, m.v)) return;
      nd = m.d;
      break;
    }
    m.d = nd;
  };
  /* the hole of a floor that holds x, ``by`` inside its edges */
  W.holeAt = function (f, x, by) {
    for (var i = 0; i < f.holes.length; i++) { var h = f.holes[i]; if (abs(x - h.x) < h.w / 2 - by) return h; }
    return null;
  };
  /* is this floor there at all, just here and just now? */
  W.solidFloor = function (f, x, t) {
    if (f.off) return false;
    if (t === undefined) t = this.clock;
    if (f.span) { var s = f.span(t); if (!s || x < s[0] || x > s[1]) return false; }
    var v = this.ask('solid', f, x, t);
    return v === undefined ? true : !!v;
  };
  W.steer = function (m, dt, k) {
    var topv = T.top * (k || 1), want;
    if (m.floor) topv = T.run;
    want = clamp((m.tx - m.x) * T.chase, -topv, topv);
    m.vx += clamp(want - m.vx, -T.grip * dt, T.grip * dt);
    m.x += m.vx * dt;
  };

  W.land = function (m, f, v) {
    var w = this;
    m.d = f.d - T.stand;
    if (f.bounce) { m.v = -f.bounce; m.stood = f; if (w.onLand) w.onLand(m, f, v, true); w.ask('land', f, m); return false; }
    m.floor = f; m.stood = f; m.v = 0; m.idle = 0; m.stay = 0; m.landed = w.t;
    if (w.onLand) w.onLand(m, f, v);
    w.ask('land', f, m);
    if (f.last) w.turn('bottom');
    return true;
  };
  W.standOne = function (m, dt) {
    var w = this, f = m.floor, h, q, p = w.def.patience || [T.idle, T.stay];
    if (f.belt) m.x = clamp(m.x + f.belt * dt, w.lo(m), w.hi(m));
    if (f.belt) m.tx = clamp(m.tx + f.belt * dt, w.lo(m), w.hi(m));
    if (f.slide) {                                   // a pitched roof: down to the nearest hole
      q = w.nearHole(f, m.x);
      if (q) { var by = clamp(q.x - m.x, -f.slide * dt, f.slide * dt); m.x += by; m.tx += by; }
    }
    w.ask('stand', f, m, dt);
    if (m.floor !== f || w.phase !== 'drop') return;
    if (w.solidFloor(f, m.x) === false) { m.floor = null; m.v = 3; return; }
    h = w.holeAt(f, m.x, T.slip);
    if (h && w.open(h)) { m.floor = null; m.slot = h; m.v = 4; if (w.onSlip) w.onSlip(m, h); return; }
    m.stay += dt;
    m.idle = abs(m.vx) < 1.5 ? m.idle + dt : 0;
    if (m.idle > p[0] || m.stay > p[1]) w.turn('dawdle');
  };
  W.nearHole = function (f, x) {
    var best = null, bd = 1e9;
    f.holes.forEach(function (h) { var q = abs(h.x - x) - h.w / 2; if (!h.shut && q < bd) { bd = q; best = h; } });
    return best;
  };
  W.through = function (m, h) {
    var w = this, clean = m.stood !== h.floor;
    m.ways.push({ d: h.floor.d, h: h, x: h.x, w: h.w });
    if (clean) { w.stats.clean++; w.pay(T.clean, m); }
    if (w.onThrough) w.onThrough(m, h, clean);
    w.ask('pass', h, m, clean);
  };
  /* more line, for being good */
  W.pay = function (metres) { this.line += metres; };

  /* Take hold of him.  fling: up into the air at once.  hold: rooted to the
     spot for a while, then ``done``.  take: ``fn(dt, m)`` moves him itself
     until it returns false. */
  W.fling = function (m, up) { m.floor = null; m.slot = null; m.v = -Math.sqrt(2 * T.pull * up); };
  W.hold = function (m, sec, pose, done) {
    var t = 0;
    m.vx = 0; m.held = pose || 'pull';
    m.act = function (dt) { t += dt; m.tx = m.x; if (t < sec) return true; m.held = null; if (done) done(m); return false; };
  };
  W.take = function (m, fn) { m.floor = null; m.slot = null; m.act = fn; };

  // -------------------------------------------------------- close by things
  W.meetDown = function (m) {
    var w = this, list = w.ents, i, o, dx, dy, gap;
    if (m.act) return;
    for (i = w.first; i < list.length; i++) {
      o = list[i];
      if (o.d0 > m.d + 26) break;
      if (o.taken || !o.here || o.only === 'reel') continue;
      dy = o.d - m.d;
      if (dy > 6 || dy < -6) { if (dy < -6) o.done = true; continue; }
      if (o.test) { if (o.test(m, w)) { if (m.grace <= 0) w.bump(m, o); } continue; }
      dx = o.x - m.x; dy = o.d - (m.d + T.ahead);
      gap = hypot(dx, dy) - T.body - o.r * T.thing;
      if (gap < (o.near === undefined ? 9 : o.near)) o.near = gap;
      if (gap < 0) {
        if (o.touch && o.touch(o, m, null)) continue;
        if (m.grace <= 0 && !o.hit) { w.bump(m, o); if (w.phase !== 'drop') return; }
      } else if (!o.done && !o.hit && o.d < m.d - 0.2) {
        o.done = true;
        if (o.near < T.skim) w.skim(m, o);
      }
    }
  };
  W.skim = function (m, o) {
    var w = this, n;
    if (w.chainT > T.lapse) w.chain = 0;
    n = T.pay[min(w.chain, T.pay.length - 1)];
    w.chain++; w.chainT = 0; w.stats.skims++;
    w.pay(n, m);
    if (w.onSkim) w.onSkim(m, o, n);
    w.ask('skim', o, w.chain, m);
  };
  /* he has touched something he should not have */
  W.bump = function (m, o) {
    var w = this, side = m.x >= o.x ? 1 : -1;
    if (o.soft) {                                    // billiard balls: nothing lost
      o.hit = true; m.tx = clamp(m.x + side * 3.4, w.lo(m), w.hi(m)); m.vx = side * 22; m.grace = 0.25;
      if (w.onSoft) w.onSoft(m, o);
      return;
    }
    if (w.twist.bump && w.twist.bump(o, m)) return;
    o.hit = true; w.chain = 0;
    if (w.soap > 0) {
      w.soap--; w.stats.bumps++;
      m.grace = T.grace; m.v *= 0.6;
      m.tx = clamp(m.x + side * T.shove, w.lo(m), w.hi(m)); m.vx = side * 26;
      if (w.onBump) w.onBump(m, o, side);
      return;
    }
    w.turn(o.kind === 'foe' ? 'bonk' : 'caught', o, m);
  };

  // ------------------------------------------------------------- the turn
  W.turn = function (why, o, m) {
    var w = this;
    if (w.phase !== 'drop') return;
    w.why = why; w.go('turn');
    w.men.forEach(function (q) { q.act = null; q.slot = null; q.held = null; q.floor = null; });
    if (o && o.kind === 'foe') o = null;
    w.caught = o || null; w.catcher = m || w.men[0];
    w.turnAt = w.d;
    if (w.onTurn) w.onTurn(why);
    w.ask('turn', why);
  };
  W.turnStep = function (dt) {
    var w = this, t = w.pt, long = w.why === 'line', at = long ? 0.5 : 0.18;
    w.men.forEach(function (m) { m.v = 0; m.vx *= Math.exp(-8 * dt); });
    if (t > at && w.wash < 0) { w.wash = 0; if (w.onWash) w.onWash(); }
    if (w.wash >= 0) w.wash += dt;
    if (t >= at + 0.4) w.reelIn();
  };
  W.reelIn = function () {
    var w = this;
    w.go('reel');
    w.reelT = 0;
    w.men.forEach(function (m) { m.v = 0; m.tx = m.x; m.tail = w.newTail(m); });
    if (w.caught) { w.hook(w.catcher, w.caught); w.caught = null; }
    w.aim({ W: 24, H: 44, from: 0.58, pitch: 5 }, 5);
    if (w.onReel) w.onReel();
    w.ask('home');
  };

  // ------------------------------------------------------------- the reel
  W.reelStep = function (dt) {
    var w = this, i, m, top = true;
    w.reelT += dt; w.wash += dt;
    if (w.twist.reel) w.twist.reel(dt);
    for (i = 0; i < w.men.length; i++) {
      m = w.men[i];
      m.grace = max(0, m.grace - dt);
      if (m.d > 6) { w.riseOne(m, dt); top = false; }
      m.tail.step(dt);
      if (w.phase === 'reel') w.meetUp(m);
    }
    w.d = w.men[0].d;
    if (top && w.phase === 'reel') w.atTop();
  };
  W.riseOne = function (m, dt) {
    var w = this, z = w.zone(m.d), f, v, i, gap, lo, hi, h, best, bd, q;
    if (m.act) { if (m.act(dt, m) === false) m.act = null; return; }
    if (w.twist.rise && w.twist.rise(m, dt)) return;
    // the floor above him, and how far below it he is
    f = null;
    if (w.def.ceilings !== false) for (i = w.floors.length - 1; i >= 0; i--) if (w.floors[i].d < m.d + 1 && !w.floors[i].soft && !w.floors[i].off) { f = w.floors[i]; break; }
    gap = f ? m.d - f.d : 1e9;
    v = (gap < T.under ? T.room : T.reel) * (z.reel || 1) * (w.count() >= w.loops ? T.full : 1) * w.soft;
    q = w.ask('climb', v, m);
    if (q !== undefined) v = q;
    m.v += clamp(v - m.v, -T.brake * dt, 30 * dt);
    w.steer(m, dt, z.steer || 1);
    m.x = clamp(m.x, w.lo(m), w.hi(m));
    if (f) {
      /* Home through a hole.  Close under a floor he is drawn into the one he
         is nearest to -- usually the one he came by, but any open one will do. */
      best = null; bd = 1e9;
      for (i = 0; i < f.holes.length; i++) {
        h = f.holes[i];
        if (h.shut || (!w.open(h) && !f.kind)) continue;
        q = h.w / 2 - 0.9 + 1.2 * max(0, gap - 1);
        lo = h.x - q; hi = h.x + q;
        q = m.x < lo ? lo - m.x : m.x > hi ? m.x - hi : 0;
        if (m.way === h) q -= 0.4;
        if (q < bd) { bd = q; best = h; }
      }
      if (best) {
        q = best.w / 2 - 0.9 + 1.2 * max(0, gap - 1);
        m.x = clamp(m.x, best.x - q, best.x + q);
        if (gap < 9) m.way = best;
      }
      if (m.d - m.v * dt < f.d && f.home !== w) { f.home = w; f.via = best || f.holes[0]; if (w.onHome) w.onHome(m, f, best); w.ask('rose', f, best, m); }
    }
    m.d = max(6, m.d - m.v * dt);
  };

  /* everything on the end of every line; a bundle is one */
  W.count = function () { var n = 0; this.men.forEach(function (m) { if (m.tail) n += m.tail.links.length; }); return n; };

  W.meetUp = function (m) {
    var w = this, list = w.ents, i, k, o, dx, dy, hit, l, links = m.tail.links;
    for (i = 0; i < list.length; i++) {
      o = list[i];
      if (o.taken || !o.here || o.only === 'drop') continue;
      if (o.d > m.d + 46 || o.d < m.d - 8) continue;
      if (o.kind === 'foe' || o.kind === 'own') { w.meetFoe(m, o); continue; }
      dx = o.x - m.x; dy = o.d - (m.d - 0.4);
      hit = null;
      if (dx * dx + dy * dy < (T.reach + o.r * T.up) * (T.reach + o.r * T.up)) hit = m;
      else for (k = 0; k < links.length; k++) {
        l = links[k]; dx = o.x - l.x; dy = o.d - l.d;
        if (dx * dx + dy * dy < (l.size * 0.42 + o.r * T.up) * (l.size * 0.42 + o.r * T.up)) { hit = l; break; }
      }
      if (hit && !(o.touch && o.touch(o, m, hit === m ? null : hit))) w.hook(m, o, hit === m ? null : hit);
    }
  };
  W.meetFoe = function (m, o) {
    var w = this, k, l, links = m.tail.links, dx, dy, R;
    if (o.soft) return;
    if (o.test) { if (o.test(m, w) && m.grace <= 0 && links.length) w.clip(m, links[links.length - 1], o); return; }
    dx = o.x - m.x; dy = o.d - m.d; R = T.foe + o.r * T.foe;
    if (dx * dx + dy * dy < R * R) { if (o.touch && o.touch(o, m, null)) return; if (m.grace <= 0 && links.length) w.clip(m, links[links.length - 1], o); return; }
    for (k = 0; k < links.length; k++) {
      l = links[k]; dx = o.x - l.x; dy = o.d - l.d; R = l.size * 0.32 + o.r * T.foe;
      if (dx * dx + dy * dy < R * R) { if (o.touch && o.touch(o, m, l)) return; if (m.grace <= 0) w.clip(m, l, o); return; }
    }
  };

  // ------------------------------------------------------------- the tail
  /* What he is trailing: a chain of links, each a lost thing (or three tied
     together), hanging the way things hang where he is. */
  function Tail(w, m) { this.w = w; this.m = m; this.links = []; this.was = 1 / 60; }
  W.newTail = function (m) { return new Tail(this, m); };
  Tail.prototype.add = function (o, val) {
    var w = this.w, l = {
      o: o, id: o.id, tag: o.tag, x: o.x, d: o.d, px: o.x, pd: o.d, val: val, n: 1, size: o.size, kg: o.kg, base: o.size,
      side: this.links.length % 2 ? 1 : -1, k: 0, fx: o.x, fd: o.d, roll: 0, sq: new PK.Spring(1, 5, 0.3), born: w.t, list: [o]
    };
    this.links.push(l);
    return l;
  };
  Tail.prototype.step = function (dt) {
    if (dt <= 0) return;
    var w = this.w, m = this.m, L = this.links, i, it, l, p, bx, bd, bs, ex, ed, q, len, k, g, c = dt / this.was;
    this.was = dt;
    for (i = 0; i < L.length; i++) {
      l = L[i];
      g = w.ask('pull', l.d);
      g = (g === undefined ? 1 : g) * T.linkG;
      ex = (l.x - l.px) * T.linkDamp * c; ed = (l.d - l.pd) * T.linkDamp * c;
      l.px = l.x; l.pd = l.d;
      l.x += ex; l.d += ed + g * dt * dt;
      l.k = min(1, l.k + dt / 0.15);
      l.sq.update(dt);
    }
    for (it = 0; it < 6; it++) {
      bx = m.x; bd = m.d + T.stand; bs = 1.4;
      for (i = 0; i < L.length; i++) {
        l = L[i];
        len = clamp(0.32 * (bs + l.size), 1.2, 3.4);
        ex = l.x - bx; ed = l.d - bd; q = hypot(ex, ed) || 1e-6; k = (q - len) / q;
        if (!i) { l.x -= ex * k; l.d -= ed * k; }
        else { p = L[i - 1]; l.x -= ex * k * 0.6; l.d -= ed * k * 0.6; p.x += ex * k * 0.4; p.d += ed * k * 0.4; }
        bx = l.x; bd = l.d; bs = l.size;
      }
    }
    for (i = 0; i < L.length; i++) this.hold(L[i], dt);
  };
  /* a link going through a hole is squeezed to fit it */
  Tail.prototype.hold = function (l) {
    var w = this.w, i, f, h, room, gap;
    l.pinch = 0;
    if (w.twist.hold && w.twist.hold(l)) return;
    if (w.def.ceilings === false) return;
    for (i = 0; i < w.floors.length; i++) {
      f = w.floors[i];
      if (f.soft || f.off || !f.holes.length) continue;
      gap = l.d - f.d;
      if (gap < -1.5 || gap > f.th + 1.5) continue;
      h = f.via || f.holes[0];
      room = max(0.3, h.w / 2 - min(h.w * 0.32, l.size * 0.35));
      if (l.x < h.x - room) l.x = h.x - room; else if (l.x > h.x + room) l.x = h.x + room;
      l.pinch = l.size > h.w * 0.6 ? 1 : 0.5;
      return;
    }
  };

  /* what a thing is worth, hooked here */
  W.worth = function (o) {
    var v = o.val * (1 + o.d / 480) * (this.zone(o.d).worth || 1), q = this.ask('worth', o, v);
    return q === undefined ? v : q;
  };
  W.single = function (o) { return o.tag === 'big' || o.tag === 'sock' || o.tag === 'legend'; };

  /* He has it (or his tail has).  ``by`` is the link that caught it. */
  W.hook = function (m, o, by) {
    var w = this, tail = m.tail, L = tail.links, twins = [], l, i, a, b, low, val = w.worth(o);
    if (o.taken) return null;
    if (!w.single(o)) w.men.forEach(function (q) { q.tail.links.forEach(function (k) { if (k.n < 3 && k.id === o.id) twins.push([q, k]); }); });
    // a tied pair (one of three that lost a friend) counts as two
    var have = twins.reduce(function (s, k) { return s + k[1].n; }, 0);
    if (have < 2 && w.count() >= w.loops) {
      // no loop free: only a better thing, for the worst one here
      low = null;
      w.men.forEach(function (q) { q.tail.links.forEach(function (k) { if (k.n === 1 && !k.keep && (!low || k.val < low[1].val)) low = [q, k]; }); });
      if (!low || low[1].val >= val) { if (!o.spurned) { o.spurned = true; if (w.onFull) w.onFull(m, o); } return null; }
      w.letGo(low[0], low[1], 'swap');
    }
    o.taken = true;
    w.stats.hooked++;
    if (have >= 2) {
      a = twins[0][1];
      a.val = a.n === 2 ? (a.val + val) * 1.5 : 0;
      if (!a.val) { b = twins[1][1]; a.val = (a.kept || a.val0 || 0); }
      return w.bundle(m, o, val, twins);
    }
    l = tail.add(o, val); l.val0 = val; l.by = by || null;
    if (w.onHook) w.onHook(m, l, o, by);
    w.ask('hook', l, m, by);
    if (w.count() === w.loops && w.onFull) w.onFull(m, null);
    return l;
  };
  /* three the same tie themselves together */
  W.bundle = function (m, o, val, twins) {
    var w = this, m0 = twins[0][0], a = twins[0][1], sum = val, i, k;
    a.list.push(o);
    for (i = 0; i < twins.length; i++) {
      k = twins[i][1]; sum += k.val0;
      if (i) { a.list = a.list.concat(k.list); k.gone = true; twins[i][0].tail.links.splice(twins[i][0].tail.links.indexOf(k), 1); }
    }
    a.from = [[o.x, o.d]].concat(twins.slice(1).map(function (q) { return [q[1].x, q[1].d]; }));
    a.val0 = sum; a.val = sum * 1.5; a.n = 3; a.size = a.base * 1.4; a.kg = a.list.reduce(function (s, q) { return s + q.kg; }, 0);
    a.tied = w.t; a.list.length = 3;
    w.stats.bundles++;
    if (w.onBundle) w.onBundle(m0, a, o);
    w.ask('bundle', a, m0);
    return a;
  };
  /* something has clipped one off */
  W.clip = function (m, l, o) {
    var w = this;
    m.grace = 0.8;
    if (w.knots > 0) { w.knots--; if (w.onKnot) w.onKnot(m, l, o); return; }
    if (w.twist.clip && w.twist.clip(l, m, o)) return;
    w.stats.lost++;
    if (l.n === 3) {
      l.n = 2; l.val0 *= 2 / 3; l.val = l.val0; l.size = l.base * 1.2; l.kg *= 2 / 3;
      var lost = l.list.pop();
      if (w.onClip) w.onClip(m, l, o, lost);
      return;
    }
    w.letGo(m, l, 'clip', o);
  };
  W.letGo = function (m, l, why, o) {
    var w = this, i = m.tail.links.indexOf(l);
    if (i >= 0) m.tail.links.splice(i, 1);
    if (w.onClip) w.onClip(m, l, o, null, why);
  };

  W.atTop = function () {
    var w = this;
    w.go('heave');
    if (w.onTop) w.onTop();
    w.ask('top');
  };

  // ================================================== where everything is
  /* Movers are pure functions of the clock, so a ghost, a bot and you all see
     the same sky.  ``first`` is where the list starts to matter. */
  W.moveAll = function () {
    var w = this, list = w.ents, i, o, lo = w.d - 60, hi = w.d + 70, first = -1;
    if (w.phase === 'fly' || w.phase === 'perch') { lo = -10; hi = 420; }
    for (i = 0; i < list.length; i++) {
      o = list[i];
      if (o.taken || o.d0 < lo) continue;
      if (o.d0 > hi) break;
      if (first < 0 && o.d0 > w.d - 26) first = i;
      w.at(o, w.clock);
    }
    w.first = first < 0 ? 0 : first;
  };
  W.at = function (o, t) {
    CA.movers[o.mv.k](o, t, this);
    if (this.twist.place) this.twist.place(o, t);
    var h = o.there ? o.there(o, t, this) : true;
    if (h && this.twist.there) { h = this.twist.there(o, t); if (h === undefined) h = true; }
    o.here = !!h;
    return o;
  };
  /* where it will be, for somebody who is thinking ahead */
  W.when = function (o, t, out) {
    var x = o.x, d = o.d, h = o.here, r = o.roll, y = o.yaw;
    this.at(o, t);
    out.x = o.x; out.d = o.d; out.here = o.here;
    o.x = x; o.d = d; o.here = h; o.roll = r; o.yaw = y;
    return out;
  };
  /* put something new in the world: a thing by its id, or an object of your own */
  W.spawn = function (id, x, d, o) {
    var w = this, e = CA.entity(w, id, x, abs(d), o || {});
    w.ents.push(e);
    w.sortEnts();
    w.at(e, w.clock);
    return e;
  };
  W.sortEnts = function () { this.ents.sort(function (a, b) { return a.d0 - b.d0; }); this.first = 0; };

  // ============================================================= the camera
  W.aim = function (o, rate) { for (var k in o) this.goal[k] = o[k]; if (rate) this.goal.rate = rate; };
  W.look = function (dt, snap) {
    var w = this, c = w.cam, q = w.goal, g = w.g, cam = w.ctx.cam, k, r = snap ? 1 : 1 - Math.exp(-q.rate * dt);
    ['W', 'H', 'from', 'pitch'].forEach(function (n) { c[n] += (q[n] - c[n]) * r; });
    var asp = g.aspect || 0.46, Hv = max(c.H, c.W / asp), D = Hv / 2 / Math.tan(20 * Math.PI / 180), p = c.pitch * Math.PI / 180 * -w.s;
    w.viewH = Hv; w.viewW = Hv * asp;
    w.follow(dt, snap);
    var cy = c.y + w.s * (0.5 - c.from) * Hv * (w.sky ? -w.s * -1 : 1);
    k = c.x;
    cam.fov = 40; cam.hfov = 0; cam.near = 4; cam.far = 700;
    cam.eye[0] = k; cam.eye[1] = cy - sin(p) * D; cam.eye[2] = cos(p) * D;
    cam.target[0] = k; cam.target[1] = cy; cam.target[2] = 0;
    w.midY = cy;
    w.edge = { x0: k - w.viewW / 2, x1: k + w.viewW / 2, y0: cy - Hv / 2, y1: cy + Hv / 2 };
    g.shadow.center = [k, cy, -3]; g.shadow.size = max(30, Hv * 0.62);
  };
  /* what the camera keeps in its place on the screen */
  W.follow = function (dt, snap) {
    var w = this, c = w.cam, m = w.men[0], ph = w.phase, x, y, r = snap ? 1 : 1 - Math.exp(-14 * dt);
    if (ph === 'drop' || ph === 'turn' || ph === 'reel') {
      x = w.men.length > 1 ? 0 : clamp(m.x * 0.55, -8, 8);
      y = w.y(m.d);
    } else { x = w.goal.x || 0; y = w.goal.y || 0; r = snap ? 1 : 1 - Math.exp(-w.goal.rate * dt); }
    c.x += (x - c.x) * r; c.y += (y - c.y) * r;
  };
})(typeof window !== 'undefined' ? window : globalThis);
