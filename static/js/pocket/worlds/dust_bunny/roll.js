/* DUST BUNNY -- the thumb and the ball under it.

   The screen is the ball: rub it and the fluff goes with your thumb, throw it
   and it dashes, rest on it and it stops.  Three verbs, one thumb:

     BRUSH    the finger moves: the ball rolls with it, one to one.  Sideways
              bends the way it is going and never slows it
     (cruise) the finger has moved and stays down: it keeps rolling that way
     FLICK    the finger is thrown: a dash, if the ears are up
     REST     the finger stays put: it brakes, and then it freezes

   Speeds are in ball's radiuses a second, so a crumb and a house handle the
   same; big ones are a little heavier. */
(function (global) {
  'use strict';
  var PK = global.PK, DB = PK.DB, X = PK.xf, W = DB.World.prototype;
  var TAU = Math.PI * 2, PI = Math.PI, clamp = PK.clamp;
  var sin = Math.sin, cos = Math.cos, abs = Math.abs, min = Math.min, max = Math.max, sqrt = Math.sqrt;

  /* The feel of it, all in one place. */
  var F = DB.FEEL = {
    top: 7.0, cruise: 5.0, dash: 11.2, dashSec: 0.9, earsSec: 2.4, steep: 10.5,
    turn: [260, 180],          // degrees a second at size 1 and at size 9
    heavy: -0.055,             // R to this power: big is slower
    gain: 10,                  // how fast the ball takes up the finger's speed (1/sec)
    counter: 28, brake: 24,    // R/s^2, rolling back against itself; under a resting thumb
    half: 1.6,                 // coasting, speed halves in this long
    gravity: 26, step: 0.45, squash: 0.84, bonk: 5.0,
    move: 60,                  // px/s: slower than this is not moving
    land: 0.16, still: 0.08, stray: 10, back: 14, leash: 56,
    flickUp: 900, flickUpFar: 44, flickOn: 1500, flickOnFar: 60, buffer: 0.35,
    carry: 0.16                // what a stroke still turns you after the finger has gone
  };

  // ================================================================ the thumb
  function Thumb(w) {
    var me = this;
    this.w = w; this.input = w.ctx.input; this.t = this.input.t; this.f = null; this.eye = null;
    this.reset();
    this.input.on('press', function (f) { if (me.mine(f)) me.press(f); });
    this.input.on('drag', function (f) { if (me.mine(f)) me.drag(f); });
    this.input.on('release', function (f) { if (me.mine(f)) me.release(f); });
    // the grown-up at a desk: two quick taps on an arrow are a flick
    this.input.on('swipe', function (d, f) {
      if (f.id !== 'key') return;
      if (me.keyWas === d && me.t - me.keyT < 0.3) me.throwIt({ left: -1, right: 1 }[d] || 0, { up: -1, down: 1 }[d] || 0, 1400);
      me.keyWas = d; me.keyT = me.t;
      w.begin();
    });
  }
  var T = Thumb.prototype;
  /* behind the title the ball is played by itself: a real finger there is choosing a map */
  T.mine = function (f) { return !this.w.ctx.demo || /^auto/.test(String(f.id)); };
  T.reset = function () {
    this.mode = 'none'; this.vx = 0; this.vy = 0; this.speed = 0; this.ax = 0; this.ay = 0; this.far = 0; this.landT = 0; this.slowT = 0;
    this.want = null; this.power = 0; this.carryT = 0; this.latch = null; this.thrown = false; this.stroke = 0; this.downT = 0; this.moved = 0;
  };
  T.drop = function () { this.f = null; this.eye = null; this.reset(); };

  T.press = function (f) {
    var w = this.w, b = w.ball;
    if (w.phase === 'weigh' || w.phase === 'tidy' || w.phase === 'left') { w.emit('press', f); }
    if (this.f && this.f.id !== f.id && (this.mode === 'rest' || b.frozen)) { this.eye = f; return; }     // one thumb rests, the other looks round
    this.f = f; this.mode = 'land'; this.landT = 0; this.slowT = 0; this.far = 0; this.stroke = 0; this.thrown = false; this.moved = 0;
    this.ax = f.x; this.ay = f.y; this.latch = null;
    w.begin();
    w.bunny.touch(f);
  };
  T.drag = function (f) {
    var w = this.w;
    if (this.eye && f.id === this.eye.id) {
      w.lens.look = clamp(w.lens.look + f.dx * 0.009, -2.1, 2.1); w.lens.lookT = 0.8;
      return;
    }
    if (!this.f || f.id !== this.f.id) return;
    var d = Math.hypot(f.dx, f.dy), ox = f.x - this.ax, oy = f.y - this.ay, o = Math.hypot(ox, oy);
    this.far += d; this.moved += d;
    if (o > F.leash) { this.ax += ox * (o - F.leash) / o; this.ay += oy * (o - F.leash) / o; }
    // thrown hard enough, it goes while the finger is still on the glass
    var v = swift(f), s = Math.hypot(v[0], v[1]);
    this.stroke = s > 300 ? this.stroke + d : 0;
    if (s < 500) this.thrown = false;
    if (!this.thrown && s > F.flickOn && this.stroke > F.flickOnFar) { this.thrown = true; this.throwIt(v[0], v[1], s); }
  };
  T.release = function (f) {
    if (this.eye && f.id === this.eye.id) { this.eye = null; return; }
    if (!this.f || f.id !== this.f.id) return;
    var v = f.still > 0.07 ? [0, 0] : swift(f), s = Math.hypot(v[0], v[1]), w = this.w;
    if (!this.thrown && s > F.flickUp && this.stroke > F.flickUpFar) this.throwIt(v[0], v[1], s);
    this.f = null;
    if (this.mode === 'brush') this.carryT = F.carry; else this.want = null;
    if (this.mode === 'rest' || w.ball.frozen) this.liftT = 0.4;
    this.mode = 'none'; this.latch = null;
    w.emit('lift', f);
    // the other thumb may still be on the glass
    var o = this.input.first();
    if (o && o.id !== f.id && this.mine(o)) { this.eye = null; this.press(o); }
  };
  /* how fast a finger is going, from its last twentieth of a second */
  function swift(f) {
    var l = f.trail, n = l.length, a = l[n - 1], i = n - 1;
    while (i > 0 && a[0] - l[i][0] < 0.045) i--;
    var span = max(0.012, a[0] - l[i][0]);
    return [(a[1] - l[i][1]) / span, (a[2] - l[i][2]) / span];
  }
  /* a direction on the glass, as a heading in the world: up is always straight on */
  T.heading = function (dx, dy) { return PK.wrapAngle(this.w.lens.yaw + this.w.lens.look - Math.atan2(dx, -dy)); };
  T.throwIt = function (vx, vy, s) {
    var w = this.w;
    if (w.phase !== 'play' && w.phase !== 'last') { w.emit('flick', vx, vy); return; }
    w.ball.flick(this.heading(vx, vy), s);
  };

  T.update = function () {
    var I = this.input, dt = I.t - this.t, f = this.f, k = I.keys, w = this.w, was = this.mode;
    if (dt <= 0) return;
    this.t = I.t;
    var kx = (k.right ? 1 : 0) - (k.left ? 1 : 0), ky = (k.down ? 1 : 0) - (k.up ? 1 : 0);
    if (!f && (kx || ky)) { this.mode = 'brush'; this.speed = 330; this.want = this.heading(kx, ky); this.power = 330; this.keyed = true; return; }
    if (this.keyed && !f) { this.keyed = false; this.mode = 'none'; this.carryT = 0.05; }
    if (this.liftT > 0) this.liftT -= dt;
    if (!f) {
      this.speed = 0;
      if (this.carryT > 0) { this.carryT -= dt; if (this.carryT <= 0) this.want = null; }
      return;
    }
    this.landT += dt;
    var v = swift(f), fade = f.still > 0.035 ? max(0, 1 - (f.still - 0.035) / 0.05) : 1;
    this.vx = v[0] * fade; this.vy = v[1] * fade; this.speed = Math.hypot(this.vx, this.vy);
    if (this.speed > F.move && this.far > 5) {
      this.mode = 'brush'; this.slowT = 0; this.latch = null;
      this.want = this.heading(this.vx, this.vy); this.power = this.speed;
      return;
    }
    this.slowT += dt;
    if (this.slowT < F.still) return;
    var ox = f.x - this.ax, oy = f.y - this.ay, o = Math.hypot(ox, oy);
    if (o >= F.back && this.far >= F.back) {
      // held down a little way from where it began: on it rolls, that way
      var a = Math.atan2(ox, -oy);
      if (was !== 'cruise') this.latch = abs(a) > 1.75 ? this.heading(ox, oy) : null;
      this.mode = 'cruise';
      this.want = this.latch !== null ? this.latch : this.heading(ox, oy);
      this.lean = this.latch !== null ? 0 : a;
    } else if (this.landT >= F.land) this.mode = 'rest';
    void w;
  };
  DB.Thumb = Thumb;

  // ================================================================= the ball
  function Ball(w) {
    var s = w.def.start || [0, 0, 0];
    this.w = w; this.x = s[0]; this.z = s[1]; this.h = s[2] || 0; this.y = w.floorAt(this.x, this.z);
    this.v = 0; this.vy = 0; this.size = w.ctx.opts.size || 1; this.ring = 0; this.R = DB.radius(this.size, 0);
    this.air = false; this.dash = 0; this.ears = 0; this.late = 0; this.stun = 0; this.safe = 0; this.soft = 0; this.frozen = false; this.stillT = 0; this.frozenT = 0; this.roof = null;
    this.held = null; this.eatUp = 0; this.reach = 1; this.wide = 1; this.noEat = 0; this.popT = 1; this.popFrom = this.R; this.wants = 0;
    this.Q = X.identity(); this.spin = 0; this.gx = 0; this.gz = 0; this.touch = null; this.wx = this.x; this.wz = this.z; this.stuckT = 0; this.ghost = null; this.ghostT = 0; this.rolled = 0;
    this.draw = DB.drawn(this.R); this.slow = 1; this.grip = 1; this.kicks = 0;
    var tip = X.axis(1, 0, 0.3, 0.5); this.Q = tip;
  }
  var B = Ball.prototype;
  DB.Ball = Ball;
  B.wide0 = function () { return 2 * DB.radius(this.size, this.ring); };
  /* studs a second for a speed of one */
  B.unit = function () { return this.R * Math.pow(this.R, F.heavy); };
  B.top = function () { return this.w.ask('top', (this.w.def.top || F.top)); };
  B.pop = function () { this.popT = 0; this.popFrom = this.R; };

  /* the flick: a dash if the ears are up; kept a moment if they nearly are; else a good strong brush */
  B.flick = function (h, s) {
    var w = this.w;
    if (this.held) { if (this.held.flick) this.held.flick(h, s); return; }
    if (this.stun > 0) return;
    if (this.frozen) this.thaw();
    if (this.dash > 0) return;
    if (this.ears > 0) {
      if (this.ears < F.buffer) { this.asked = h; this.askedT = F.buffer; }
      this.v = max(this.v, min(this.top(), 6)); w.thumb.want = h; w.thumb.power = 900; w.thumb.carryT = F.carry;
      return;
    }
    this.go(h);
  };
  B.go = function (h) {
    var w = this.w, R = this.R, best = null, bd = 1e9, l = w.by[min(DB.MAX, this.size + this.eatUp + 1)], i;
    // a little help: it aims at what you must have meant
    for (i = 0; l && i < l.length; i++) {
      var t = l[i], dx = t.x - this.x, dz = t.z - this.z, d = sqrt(dx * dx + dz * dz);
      if (d > 8 * R + t.r || t.k.flat || t.loose > w.now) continue;
      var a = abs(PK.wrapAngle(Math.atan2(dx, dz) - h));
      if (a < 0.21 + t.r * 0.6 / d && d < bd) { bd = d; best = t; }
    }
    if (best) h = Math.atan2(best.x - this.x, best.z - this.z);
    this.h = h; this.v = max(this.v, 8.5); this.dash = w.ask('dashSec', F.dashSec); this.dashAt = h; this.asked = null;
    this.ears = 99;
    w.counts.dashes++;
    w.thumb.want = null;
    w.snd.play('db_dash'); PK.device.buzz(14);
    w.lens.kick(1.2);
    w.bunny.dash();
    w.emit('dash', h);
  };

  B.thaw = function () {
    if (!this.frozen) return;
    this.frozen = false; this.stillT = 0;
    this.w.bunny.thaw();
    this.w.snd.lowpass(0);
    this.w.emit('thaw', this.frozenT);
  };
  B.freeze = function () {
    this.frozen = true; this.frozenT = 0;
    this.w.snd.play('db_hush'); PK.device.buzz(10);
    this.w.snd.lowpass(0.62);
    this.w.bunny.freeze();
    this.w.emit('freeze');
  };

  /* Somebody else is carrying you: how = {at: fn(dt, ball) (sets x, y, z; true
     when it lets go), flick: fn(heading, speed), eats} */
  W.hold = function (how) { var b = this.ball; b.held = how; b.heldEats = how.eats; b.v = 0; b.vy = 0; b.dash = 0; if (b.frozen) b.thaw(); this.bunny.pose = how.pose || 'fall'; };
  /* thrown: a heading, a speed (R a second) and how high (R a second, upwards) */
  W.launch = function (h, v, up) {
    var b = this.ball;
    b.held = null; b.h = h; b.v = v; b.vy = (up || 0) * b.R; b.air = up > 0; b.dash = 0; this.bunny.pose = null; this.thumb.want = null;
    if (b.frozen) b.thaw();
    if (up > 0) b.y += b.R * 0.05;
  };

  B.update = function (dt) {
    var w = this.w, th = w.thumb, R = this.R, over = w.phase !== 'play' && w.phase !== 'last', i;
    // as big as the ring says; and the pop, when it closes
    var goal = DB.radius(this.size, this.ring);
    if (this.popT < 1) { this.popT = min(1, this.popT + dt / 0.45); this.R = this.popFrom + (goal - this.popFrom) * PK.ease.pop(this.popT); }
    else this.R = PK.approach(this.R, goal, 10, dt);
    R = this.R;
    if (this.kicks > 0) this.kicks -= dt;
    if (this.safe > 0) this.safe -= dt;
    if (this.soft > 0) this.soft -= dt;
    if (this.ghostT > 0) { this.ghostT -= dt; if (this.ghostT <= 0) this.ghost = null; }
    if (this.ears > 0 && this.dash <= 0) {
      this.ears -= dt;
      if (this.ears <= 0) { this.ears = 0; w.snd.play('db_ears'); PK.device.buzz(8); w.bunny.earsUp(); }
    }
    if (this.askedT > 0) { this.askedT -= dt; if (this.ears <= 0 && this.asked !== null && this.asked !== undefined && !over) this.go(this.asked); }
    if (this.held) {
      if (this.held.at(dt, this)) { this.held = null; w.bunny.pose = null; }
      this.turn(this.v * dt * 0.4);
      return;
    }
    if (over) this.idle(dt); else this.drive(dt, th);
    this.forces(dt);
    // on it rolls
    var climb = 1, along = this.gx * sin(this.h) + this.gz * cos(this.h);
    if (!this.air && along) climb = along > 0 ? 1 / (1 + along * 1.02) : 1;
    var u = this.unit() * this.slow, step = this.v * u * dt * climb;
    this.x += sin(this.h) * step; this.z += cos(this.h) * step;
    this.rolled += step / R;
    this.collide(dt);
    this.fence();
    this.turn(step / R + this.spin * dt);
    this.spin = PK.approach(this.spin, 0, 7, dt);
    this.freezing(dt, th);
    if (!over) this.wedge(dt, th);
    void i;
  };

  /* what the thumb asks for */
  B.drive = function (dt, th) {
    var w = this.w, k = (this.size - 1) / 8, turn = PK.lerp(F.turn[0], F.turn[1], k) * PI / 180 * w.ask('turn', 1), top = this.top(), air = this.air ? 0.7 : 1;
    if (this.stun > 0) {
      this.stun -= dt; this.v = PK.approach(this.v, 0, 6, dt);
      if (this.stun <= 0) w.bunny.up();
      return;
    }
    if (this.dash > 0) {
      this.dash -= dt;
      var full = w.ask('dash', F.dash);
      this.v = this.dash > 0.25 ? PK.approach(this.v, full, 16, dt) : PK.approach(this.v, top, 9, dt);
      if (th.want !== null && th.mode !== 'none') this.steer(th.want, turn * 0.5 * air * dt);
      if (this.dash <= 0) { this.dash = 0; this.late = 0.12; this.ears = max(0.3, F.earsSec - (w.fluff.ears || 0)); w.emit('dashed'); }
      return;
    }
    if (this.late > 0) this.late -= dt;
    var m = th.mode;
    if (m === 'brush' || (m === 'none' && th.want !== null && th.carryT > 0)) {
      if (this.frozen) { if (th.moved > 8) this.thaw(); else return; }
      var W0 = min(top, th.power / w.lens.px()), d = PK.wrapAngle(th.want - this.h), live = m === 'brush';
      if (abs(d) <= 1.75 || this.v < 0.6) {
        if (this.v < 0.6) this.h = th.want;
        else this.steer(th.want, turn * clamp(th.power / 250, 0.25, 1) * (live ? 1 : th.carryT / F.carry) * air * dt);
        if (live && W0 > this.v) {
          this.v = PK.approach(this.v, W0, F.gain, dt);
          // the fluff goes with the thumb at once; the rest of you is a moment behind
          this.spin = max(this.spin, min(9, th.power / w.lens.px() - this.v) * 0.8);
        }
      } else if (live) {
        // rolling back against itself
        this.v -= F.counter * dt;
        if (this.v > 3 && !this.skidT) { this.skidT = 1; w.bunny.skid(); }
        if (this.v < 1) { this.h = th.want; this.v = 1; this.skidT = 0; }
      }
      if (abs(d) < 1.4) this.nose(dt, th);
    } else if (m === 'cruise') {
      if (this.frozen) this.thaw();
      var c = F.cruise * top / F.top;
      d = PK.wrapAngle(th.want - this.h);
      if (abs(d) > 1.9 && this.v > 1) this.v -= F.counter * dt;
      else {
        if (this.v < 1) this.h = PK.wrapAngle(this.h + clamp(d, -8 * dt, 8 * dt));
        this.steer(th.want, turn * 0.75 * air * dt);
        this.v = this.v < c ? PK.approach(this.v, c, 5, dt) : max(c, this.v * Math.pow(0.5, dt / F.half));
      }
      if (abs(th.lean || 0) < 0.3) this.nose(dt, th);
    } else if (m === 'rest') {
      if (this.v > 4.5 && !this.skidT) { this.skidT = 1; w.bunny.skid(); }
      this.v = max(0, this.v - F.brake * dt * (this.air ? 0.3 : 1) * w.ask('grip', this.grip));
      if (this.v <= 0.1) this.skidT = 0;
    } else {
      this.idle(dt);
      this.nose(dt, th);
      this.skidT = 0;
    }
  };
  B.idle = function (dt) {
    // nobody is touching it: it rolls on, slowing gently, and settles
    var half = F.half * (this.w.fluff.coast || 1) * this.w.ask('coast', 1);
    if (this.v > 0.8) this.v *= Math.pow(0.5, dt / half); else if (!this.w.def.adrift) this.v = max(0, this.v - 2.7 * dt);
  };
  B.steer = function (want, most) {
    var d = PK.wrapAngle(want - this.h);
    this.h = PK.wrapAngle(this.h + clamp(d, -most, most));
  };
  /* The nose: nearly straight at the next thing on a trail, it leans to it. */
  B.nose = function (dt, th) {
    if (this.v < 1.5) return;
    var w = this.w, R = this.R;
    this.noseT = (this.noseT || 0) - dt;
    if (this.noseT <= 0) {
      this.noseT = 0.07;
      var best = null, bu = 0, sx = sin(this.h), sz = cos(this.h);
      for (var s = max(1, this.size - 2); s <= this.size + this.eatUp && s <= 9; s++) {
        var l = w.by[s], g = DB.SHARE[min(3, max(0, this.size - s))];
        for (var i = 0; i < l.length; i++) {
          var t = l[i], dx = t.x - this.x, dz = t.z - this.z, f = dx * sx + dz * sz;
          if (f < 0.8 * R || f > 10 * R) continue;
          var side = dx * sz - dz * sx, a = abs(side) / f;
          if (a > 0.25 || abs(side) < R * 0.5) { if (abs(side) < R * 0.5 && f < 5 * R) { best = null; bu = 9; } continue; }
          var u = g / (f / R + 2) * (1 - a * 2);
          if (u > bu) { bu = u; best = side; }
        }
      }
      this.noseTo = best;
    }
    if (!this.noseTo) return;
    if (th.mode === 'brush' && abs(th.vx) > 120 && abs(PK.wrapAngle(th.want - this.h)) > 0.24) return;
    this.h += PK.sign(this.noseTo) * min(35 * PI / 180 * dt, 0.2);
  };

  /* pushes on you: tilting floors, magnets, the pull of a planet.  fn(x, z, null, out) */
  W.field = function (fn) { var f = { fn: fn, on: true, stop: function () { f.on = false; } }; (this.pushes = this.pushes || []).push(f); return f; };
  W.fields = function () {};
  B.forces = function (dt) {
    var w = this.w, R = this.R, u = this.unit(), vx = 0, vz = 0, hit = false;
    if (w.pushes) { var o = w.pushAt(this.x, this.z, null); if (o[0] || o[1]) { vx = o[0]; vz = o[1]; hit = true; } }
    // downhill is quicker and uphill is work
    if (!this.air && (this.gx || this.gz) && (this.v > 0.3 || w.thumb.mode !== 'rest')) {
      var g = F.gravity * R * 0.42;
      vx -= this.gx * g; vz -= this.gz * g; hit = true;
    }
    if (!hit || this.stun > 0) return;
    if (w.thumb.mode === 'rest' && !this.air && this.frozen) return;
    var ax = sin(this.h) * this.v + vx / u * dt, az = cos(this.h) * this.v + vz / u * dt, v = sqrt(ax * ax + az * az), lim = max(this.dash > 0 ? 12 : F.steep, this.v);
    if (v < 0.02) return;
    var a = Math.atan2(ax, az), along = this.gx * sin(a) + this.gz * cos(a);
    this.h = a;
    // on a hill the thumb holds you to your speed: gravity adds going down, and does not stop you going up
    if (!w.pushes && w.thumb.mode !== 'none' && along > 0) v = max(v, min(this.v, this.top()));
    this.v = min(v, lim);
  };

  // =========================================================== bumping into it
  /* One round thing among boxes, posts and slopes: what holds it up, what is
     over it, and what is in its way. */
  B.collide = function (dt) {
    var w = this.w, R = this.R * this.wide, cols = w.cols, top = this.size + this.eatUp, now = w.now, i, o, t, step = F.step * R, was = this.air;
    var base = w.height ? w.height(this.x, this.z) : 0, sup = base, gx = 0, gz = 0, roof = 1e9, under = null, tight = null, tightN = 0;
    if (w.def.noFloor) { base = w.def.noFloor(this.x, this.z, w) ? -1e6 : base; sup = base; }
    if (w.height && base > -1e5) {
      var e = R * 0.3;
      gx = (w.height(this.x + e, this.z) - w.height(this.x - e, this.z)) / (2 * e); gz = (w.height(this.x, this.z + e) - w.height(this.x, this.z - e)) / (2 * e);
      sup = base + R * (sqrt(1 + gx * gx + gz * gz) - 1);
    }
    this.touch = null; this.touchD = 1e9;
    for (i = 0; i < cols.length; i++) {
      o = cols[i];
      if (o.dead || o.soft) continue;
      t = o.t;
      if (t && ((t.s <= top && !t.walls) || t.loose > now || t === this.ghost || t.ghost)) continue;
      var dx = this.x - o.x, dz = this.z - o.z, lim = o.rad + R;
      if (dx * dx + dz * dz > lim * lim) continue;
      var d, nx, nz, y1 = o.y1, inside = false, slope = 0;
      if (o.r) {
        var l = sqrt(dx * dx + dz * dz) || 1e-6;
        d = l - o.r; nx = dx / l; nz = dz / l; inside = d < 0;
      } else {
        var lx = dx * o.c - dz * o.sn, lz = dx * o.sn + dz * o.c, ex = abs(lx) - o.hw, ez = abs(lz) - o.hd, ax, az;
        if (ex >= R || ez >= R) continue;
        if (ex < 0 && ez < 0) { inside = true; if (ex > ez) { ax = lx < 0 ? -1 : 1; az = 0; d = ex; } else { ax = 0; az = lz < 0 ? -1 : 1; d = ez; } }
        else { var qx = max(ex, 0), qz = max(ez, 0); d = sqrt(qx * qx + qz * qz); if (d >= R) continue; ax = (lx < 0 ? -1 : 1) * qx / d; az = (lz < 0 ? -1 : 1) * qz / d; }
        nx = ax * o.c + az * o.sn; nz = -ax * o.sn + az * o.c;
        if (o.y2 !== o.y1) { slope = (o.y2 - o.y1) / (2 * o.hd); y1 = o.y1 + slope * (clamp(lz, -o.hd, o.hd) + o.hd); }
      }
      if (d >= R) continue;
      var dd = max(0, d), half = sqrt(R * R - dd * dd), cy = this.y + R, head = cy + half * F.squash, y0 = o.y0;
      if (y0 >= head - 1e-6) { if (inside && y0 < roof) { roof = y0; under = o; } continue; }
      if (y1 - this.y <= step || slope && inside && y1 - this.y < R) {
        // under me, or a step I can roll up
        var hold = y1 + half - R;
        if (slope && inside) hold = y1 + R * (sqrt(1 + slope * slope) - 1);
        if (hold > sup) { sup = hold; if (slope && inside) { gx = slope * o.sn; gz = slope * o.c; } else { gx = gz = 0; } }
        continue;
      }
      if (inside && y0 > this.y + R * 0.25 && y0 < 1e5) { tight = o; tightN = d; continue; }
      // in the way
      var gap = y1 < cy ? cy - y1 : (y0 > cy ? (y0 - cy) / F.squash : 0), need = sqrt(max(0, R * R - gap * gap)), push = need - d;
      if (push > 0) { this.bump(o, nx, nz, push, dt); }
    }
    if (tight) this.spat(tight);
    this.roof = under && roof - this.y < R * 9 ? under : null; this.roofY = roof;
    this.gx = gx; this.gz = gz;
    // up and down
    var fall = this.y - sup, stick = !was && this.vy <= 0 && fall < R * 0.17 + this.v * this.unit() * dt * (0.7 + sqrt(gx * gx + gz * gz));
    if (fall <= 0 || stick) {
      if (was && this.vy < -4 * R) this.thump(-this.vy / R);
      if (this.vy <= 0 || fall <= 0) { this.y = sup; this.vy = 0; this.air = false; this.kicks = 0; }
    } else this.air = true;
    if (this.air || this.vy > 0) {
      this.vy -= F.gravity * R * (w.fluff.fall || 1) * w.ask('gravity', 1) * dt;
      this.y += this.vy * dt; this.air = true;
      if (this.y < sup) { if (this.vy < -4 * R) this.thump(-this.vy / R); this.y = sup; this.vy = 0; this.air = false; }
    }
  };
  /* landing from a height: dust, and everything near you jumps */
  B.thump = function (v) {
    var w = this.w, k = clamp(v / 14, 0.2, 1);
    w.bunny.land(k); w.snd.play('land', { vol: 0.5 + k * 0.5 }); PK.device.buzz(8 + 16 * k);
    w.fx.ring([0, 0.2 + (this.y - w.ay) * w.S, 0], '#ffffff', this.draw, this.draw * (1.6 + 1.6 * k), 0.4, { w: 0.4 });
    w.emit('land', v);
    if (v < 7) return;
    for (var s = max(1, this.size - 2); s <= this.size; s++) {
      var l = w.by[s];
      for (var i = 0; i < l.length; i++) { var d = Math.hypot(l[i].x - this.x, l[i].z - this.z) / this.R; if (d < 3.4) l[i].hop = w.now + d * 0.03; }
    }
  };
  B.bump = function (o, nx, nz, push, dt) {
    var w = this.w, t = o.t, vx = sin(this.h) * this.v, vz = cos(this.h) * this.v, into = -(vx * nx + vz * nz), up = this.size + this.eatUp + 1;
    this.x += nx * push; this.z += nz * push;
    if (o.panel && o.panel.breaks && this.size >= o.panel.breaks && into > 0.5) { w.breakWall(o, -nx, -nz); return; }
    if (into <= 0.02) return;
    // how square-on it is, for the wedge rule
    var d = -nx * sin(this.h) - nz * cos(this.h);
    if (t && 1 - d < this.touchD) { this.touchD = 1 - d; this.touch = o; }
    if ((this.dash > 0 || this.late > 0) && t && t.s <= up + (w.power && w.power.topple || 0) && t.s > this.size + this.eatUp && !t.walls && !t.k.rider) {
      w.ctx.freeze(0.07); w.snd.play('db_timber'); PK.device.buzz([30, 40, 30]);
      w.lens.shake(0.2);
      w.topple(t, -nx + sin(this.h), -nz + cos(this.h));
      this.dash = min(this.dash, 0.12); this.v = min(this.v, 6.2);
      return;
    }
    if (into > F.bonk && w.thumb.mode !== 'cruise' && this.safe <= 0 && this.soft <= 0 && !(w.lesson && w.lesson.soft()) && this.square(o, nx, nz)) { this.bonk(o, nx, nz); return; }
    // along it goes, losing only what went into the wall
    vx += nx * into; vz += nz * into;
    var v = sqrt(vx * vx + vz * vz);
    if (v > 0.15) { this.h = Math.atan2(vx, vz); this.v = v * (1 - 0.6 * dt); } else this.v = max(0, this.v - 30 * dt);
  };
  /* A glancing hit slides round.  Is at least two thirds of the ball behind it? */
  B.square = function (o, nx, nz) {
    var sx = cos(this.h), sz = -sin(this.h), R = this.R, lo, hi;            // across the way we are going
    if (o.r) { var m = (o.x - this.x) * sx + (o.z - this.z) * sz; lo = m - o.r; hi = m + o.r; }
    else {
      lo = 1e9; hi = -1e9;
      for (var i = 0; i < 4; i++) {
        var a = (i & 1 ? 1 : -1) * o.hw, b = (i & 2 ? 1 : -1) * o.hd, px = o.x + a * o.c + b * o.sn - this.x, pz = o.z - a * o.sn + b * o.c - this.z, q = px * sx + pz * sz;
        lo = min(lo, q); hi = max(hi, q);
      }
    }
    void nx; void nz;
    return (min(R, hi) - max(-R, lo)) / (2 * R) > 0.65;
  };
  B.bonk = function (o, nx, nz) {
    var w = this.w, hard = this.dash > 0, t = o.t, body = t ? t.k.body : (o.q && o.q.body) || 'wood', cost = w.ask('bonk', hard ? 0.08 : 0.05, o);
    if (w.fluff.bounce && !hard) cost = 0;
    w.counts.bonks++;
    w.ctx.freeze(0.06);
    w.snd.play(DB.BODY[body] || 'thud'); w.snd.play('db_fweep'); PK.device.buzz(45);
    w.lens.shake(hard ? 0.42 : 0.3);
    this.h = Math.atan2(nx, nz); this.v = 2.6; this.vy = 4.2 * this.R; this.air = true; this.dash = 0;
    if (hard) this.ears = F.earsSec;
    if (!cost) { w.bunny.bonk(nx, nz); this.kicks = 0.4; return; }
    this.stun = 0.30; this.safe = 0.7;
    var lost = min(this.ring, cost), n = max(0, (hard ? 5 : 3) - (w.fluff.less || 0));
    this.ring -= lost;
    w.slip(2);
    w.bunny.bonk(nx, nz);
    w.spill(n, lost, nx, nz);
    if (t) t.hop = w.now;
    w.emit('bonk', t);
  };
  /* You have grown too big for the roof you are under: out you come, like a pip. */
  B.spat = function (o) {
    var w = this.w, t = o.t, c = t || o, a = Math.atan2(this.x - c.x, this.z - c.z);
    if (this.ghost === t && this.ghostT > 0) return;
    this.ghost = t; this.ghostT = 0.9; this.h = a; this.v = 10; this.vy = 7 * this.R; this.air = true; this.safe = max(this.safe, 0.8); this.dash = 0;
    if (this.frozen) this.thaw();
    w.snd.play('db_pop'); w.lens.shake(0.25); PK.device.buzz([12, 20, 30]);
    if (t) { t.hop = w.now; if (t.s > this.size + 1) t.jolt = w.now; }
    w.emit('spat', t);
  };
  W.breakWall = function (o, dx, dz) {
    var self = this, t = o.t, p = t.walls && t.walls.filter(function (q) { return q.p === o.panel; })[0], at = this.at(this.ball.x + dx * this.ball.R, this.ball.y + this.ball.R, this.ball.z + dz * this.ball.R);
    if (!p || p.gone) return;
    p.gone = true; p.g.visible = false;
    t.cols.forEach(function (c) { if (c.panel === o.panel) { c.dead = 1; self.colsDead++; } });
    this.fx.bricks(at, o.panel.bits || ['#e9d8b8', '#d8392f', '#ffffff'], 26, 1.3, { dir: [dx * 12, 4, dz * 12], floor: 0, size: 2.4 });
    this.fx.puff(at, '#f4ecdc', 14, 3);
    this.snd.play('smash'); this.lens.shake(0.5); PK.device.buzz([30, 30, 60]); this.ctx.freeze(0.06);
    this.emit('burst', o.panel, t);
  };

  /* The edge of the map is a soft bank that turns you round. */
  B.fence = function () {
    var f = this.w.def.rim, R = this.R, x = this.x, z = this.z;
    if (!f) return;
    if (f.r) {
      var dx = x - (f.x || 0), dz = z - (f.z || 0), d = sqrt(dx * dx + dz * dz), most = f.r - R;
      if (d > most) { this.x = (f.x || 0) + dx / d * most; this.z = (f.z || 0) + dz / d * most; this.along(-dx / d, -dz / d); }
      return;
    }
    if (x < f.x0 + R) { this.x = f.x0 + R; this.along(1, 0); }
    if (x > f.x1 - R) { this.x = f.x1 - R; this.along(-1, 0); }
    if (z < f.z0 + R) { this.z = f.z0 + R; this.along(0, 1); }
    if (z > f.z1 - R) { this.z = f.z1 - R; this.along(0, -1); }
  };
  B.along = function (nx, nz) {
    var vx = sin(this.h), vz = cos(this.h), into = -(vx * nx + vz * nz);
    if (into <= 0) return;
    vx += nx * into * 1.25; vz += nz * into * 1.25;
    this.h = Math.atan2(vx, vz); this.dash = min(this.dash, 0.05); this.v *= 0.985;
  };

  /* Never wedged: if the thumb is driving and you are getting nowhere, what
     you are pressing against gives way, whatever its size. */
  B.wedge = function (dt, th) {
    var w = this.w, R = this.R, dx = this.x - this.wx, dz = this.z - this.wz;
    if (dx * dx + dz * dz > 2.56 * R * R || this.stun > 0 || this.frozen || th.mode === 'none' || th.mode === 'rest' || th.mode === 'land' || this.air) { this.wx = this.x; this.wz = this.z; this.stuckT = 0; return; }
    this.stuckT += dt;
    if (this.stuckT < 1.5) return;
    this.stuckT = 0; this.wx = this.x; this.wz = this.z;
    var best = null, bg = 1e9, sx = sin(th.want === null ? this.h : th.want), sz = cos(th.want === null ? this.h : th.want), i;
    for (i = 0; i < w.cols.length; i++) {
      var o = w.cols[i], t = o.t;
      if (!t || o.dead || t.walls || !t.on || t.s <= this.size + this.eatUp || t.loose > w.now || t.k.flat) continue;
      var ex = o.x - this.x, ez = o.z - this.z, d = sqrt(ex * ex + ez * ez), edge;
      if (o.r) edge = d - o.r; else { var lx = -ex * o.c + ez * o.sn, lz = -ex * o.sn - ez * o.c; edge = Math.hypot(max(abs(lx) - o.hw, 0), max(abs(lz) - o.hd, 0)); }
      if (edge > 1.25 * R || o.y0 > this.y + 1.8 * R) continue;
      var g = edge / R - 0.35 * (ex * sx + ez * sz) / (d || 1);
      if (g < bg) { bg = g; best = t; }
    }
    if (!best) { if (this.touch && this.touch.panel) w.breakWall(this.touch, sx, sz); else if (this.touch === null) { var a = th.want === null ? this.h : th.want; this.y += R * 0.3; this.vy = 6 * R; this.air = true; this.h = a; this.v = 5; } return; }
    w.counts.wedged++;
    w.loosen(best, 5, true); best.jolt = w.now;
    if (best.k.panels) return;
    if (!best.fall && !best.k.rider) { best.fall = { x: sx, z: sz, t: 0, a: 0, d: 0.5 }; if (best.cols) best.cols.forEach(function (c) { c.soft = 1; }); }
    w.snd.play('creak');
    w.emit('wedged', best);
  };

  /* Rest the thumb long enough and you are a bit of fluff like any other. */
  B.freezing = function (dt, th) {
    var w = this.w;
    if (this.frozen) {
      this.frozenT += dt;
      if (w.fluff.moss && this.size < DB.MAX && this.mossy < 0.10) { this.mossy += 0.01 * dt; w.fillRing(0.01 * dt); }
      if (th.mode === 'none' && !(th.liftT > 0)) this.thaw();
      return;
    }
    if (th.mode === 'rest' && this.v < 0.4 && !this.air && this.stun <= 0 && (w.phase === 'play' || w.phase === 'last')) {
      this.stillT += dt;
      if (this.stillT > 0.25) { this.v = 0; this.freeze(); }
    } else this.stillT = 0;
  };

  /* The ball turns exactly as far as it has gone. */
  B.turn = function (a) {
    if (!a) return;
    var m = X.mul(X.axis(cos(this.h), 0, -sin(this.h), a), this.Q);
    this.Q = m;
    // keep it square
    if ((this.nTurn = (this.nTurn || 0) + 1) % 90 === 0) {
      var u = PK.v3.norm([m[0], m[4], m[8]]), v = PK.v3.norm([m[1], m[5], m[9]]), k = PK.v3.cross(u, v);
      v = PK.v3.cross(k, u);
      this.Q = [u[0], v[0], k[0], 0, u[1], v[1], k[1], 0, u[2], v[2], k[2], 0];
    }
  };
  void TAU;
})(typeof window !== 'undefined' ? window : globalThis);
