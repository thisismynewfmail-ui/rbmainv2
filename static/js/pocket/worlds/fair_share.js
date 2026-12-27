/* FAIR SHARE -- cut it exactly in half.  They are watching.  So is the goat. */
(function (global) {
  'use strict';
  var PK = global.PK, FS = PK.FairShare = PK.FairShare || {};
  var X = PK.xf, E = PK.ease, PI = Math.PI, TAU = PI * 2, sin = Math.sin, cos = Math.cos, abs = Math.abs;
  var rgb = PK.color.rgb, shade = PK.color.shade;

  // ================================================================ the stage
  /* The board leans back 18 degrees and the camera looks straight at it, so a
     dish is never foreshortened and never lies about its own area. */
  var LEAN = 18 * PI / 180, CO = cos(LEAN), SI = sin(LEAN), CY = 16, EDGE = 14.4;
  var BOARD = X.make(0, CY, 0, -LEAN, 0, 0), UP = [0, CO, -SI], OUT = [0, SI, CO];
  FS.BOARD = BOARD;
  FS.at = function (u, v, w) { return X.point(BOARD, u, v, w || 0); };

  // how long things take, in seconds
  var DASH = 0.16, STILL = 0.17, FLY = 0.31, FALL = 0.34, KEEP = 0.30;

  // ================================================================ the table
  function Table(ctx) {
    var T = this, m = ctx.map;
    T.ctx = ctx; T.g = ctx.g; T.fx = ctx.fx; T.cam = ctx.cam; T.ui = ctx.ui; T.sound = ctx.sound; T.rng = ctx.rng; T.map = m; T.save = ctx.save;
    T.time = 0; T.beat = 0; T.belly = 0; T.cap = m.cap || 110; T.worth = m.worth || 1; T.chain = 0; T.perfects = 0; T.evens = 0;
    T.n = 0; T.shows = []; T.dishes = []; T.cuts = []; T.fingers = {}; T.peek = { x: 0, y: 0, tx: 0, ty: 0, id: null }; T.zoom = 0;
    T.phase = 'intro'; T.phaseT = 0; T.hurry = 1; T.say_ = []; T.ended = false; T.warm = 0;
    T.live = null; T.asleep = true;
  }
  var P = Table.prototype;

  P.layout = function () {
    var g = this.g, a = g.cssW / g.cssH, k = 2 * Math.tan(28 * PI / 180);
    this.wide = a > 1.1; this.tablet = !this.wide && a >= 0.8;
    this.far = this.wide ? 31 / k : (this.tablet ? Math.max(30 / (k * a), 47 / k) : 30 / (k * a));
    this.shift = this.wide ? -0.04 : (this.tablet ? -0.20 : -0.16);
    this.px = g.cssH / (k * this.far);                    // CSS pixels to a stud
    this.cam.fov = 56; this.cam.hfov = 0; this.cam.near = 2; this.cam.far = 700;
    if (this.scale) this.scale.layout();
  };
  P.aim = function () {
    var c = this.cam, d = this.far - this.zoom, k = this.peek, tx = Math.tan(k.x), ty = Math.tan(k.y), i;
    for (i = 0; i < 3; i++) {
      c.eye[i] = [0, CY, 0][i] + OUT[i] * d;
      c.target[i] = [0, CY, 0][i] + (i ? 0 : 1) * tx * d + UP[i] * ty * d;
    }
    c.shift[0] = 0; c.shift[1] = this.shift;
  };
  /* where a finger is on the face of the dish, in board studs: the plane the
     bricks' own faces are in, so that what is cut is what was under it */
  P.onBoard = function (x, y) {
    var r = this.g.ray(x, y), o = [r.o[0], r.o[1] - CY, r.o[2]], t = (FS.TOP - PK.v3.dot(o, OUT)) / PK.v3.dot(r.d, OUT);
    var h = PK.v3.mad(o, r.d, t);
    return [h[0], PK.v3.dot(h, UP)];
  };
  P.toScreen = function (u, v) { return this.g.project(FS.at(u, v, FS.TOP)); };
  /* the same place on the glass, but nearer: for what must be drawn over the
     bricks without appearing to have moved */
  P.above = function (u, v, k) {
    var p = FS.at(u, v, FS.TOP), e = this.cam.eye;
    return PK.v3.lerp(p, e, k === undefined ? 0.012 : k);
  };

  // ================================================================= a dish
  /* What lies on the board: one or more slabs, each with a way it lies (A, see
     FS.lie) and a height.  It keeps its last few poses, because a finger
     answers a picture that is a moment old. */
  function Dish(T, o) {
    this.T = T; this.name = o.name || ''; this.slabs = o.slabs; this.id = o.id; this.inside = o.inside || T.map.inside; this.o = o;
    this.u = o.u || 0; this.v = o.v || 0; this.rot = o.rot || 0; this.size = o.size || 1; this.squash = 1; this.along = 0; this.high = 0;
    this.state = 'fall'; this.t = 0; this.fallT = 0; this.past = []; this.tone = o.tone || 'crumb';
    this.lie();
  }
  Dish.prototype.lie = function () {
    this.A = FS.lie(this.u, this.v, this.rot, this.size, this.squash, this.along);
    for (var i = 0; i < this.slabs.length; i++) { var s = this.slabs[i]; s.A = s.pose ? s.pose(this) : this.A; }
  };
  /* The matrix its own studs are drawn with. */
  Dish.prototype.matrix = function (A, w) {
    A = A || this.A;
    var k = Math.sqrt(abs(A[0] * A[3] - A[1] * A[2]));
    return X.mul(BOARD, [A[0], A[1], 0, A[4], A[2], A[3], 0, A[5], 0, 0, k, w || 0]);
  };
  Dish.prototype.weight = function () { for (var t = 0, i = 0; i < this.slabs.length; i++) t += this.slabs[i].area; return t; };
  Dish.prototype.update = function (dt) {
    this.t += dt;
    if (this.state === 'fall') {
      this.fallT += dt;
      if (this.fallT >= FALL) { this.state = 'lie'; this.t = 0; this.T.landed(this); }
    }
    if (this.T.map.move && this.state === 'lie') this.T.map.move(this.T, this, dt);
    this.lie();
    this.past.push([this.T.clock, this.slabs.map(function (s) { return s.A; })]);
    while (this.past.length > 2 && this.T.clock - this.past[0][0] > 0.075) this.past.shift();
  };
  Dish.prototype.draw = function (g) {
    var T = this.T, me = this, look = T.map.brick, r2 = this.t, live = T.live && T.live.dish === this ? T.live : null, i;
    var ring = this.state === 'lie' && r2 < 0.55 ? Math.exp(-7 * r2) * 0.9 : 0, w = 0, turn = 0;
    if (this.state === 'fall') {
      // it comes down out of the camera's side of the room and stops dead
      var k = 1 - this.fallT / FALL, q = k * k;
      w = q * 46; turn = q * 0.5 * (this.rot < 0 ? 1 : -1);
    }
    for (i = 0; i < this.slabs.length; i++) {
      var s = this.slabs[i], M = this.matrix(s.A, (s.high || 0) + this.high);
      if (w) M = X.mul(M, X.make(0, -q * 9, w, 0, 0, turn, 1));
      FS.drawBricks(g, s, M, {
        lift: ring ? function (b) { var d = Math.sqrt(b.u * b.u + b.v * b.v); return ring * sin(r2 * 26 - d * 0.55) * (0.35 + d * 0.06); } : null,
        tint: live && live.k > 0 ? live.tint[i] : null, skip: s.hide, glow: 0.2
      });
      if (s.shard) s.shard.group.m = M;
    }
    void look; void me;
  };
  Dish.prototype.free = function () { this.slabs.forEach(function (s) { if (s.shard) { s.shard.free(); s.shard = null; } }); this.gone = true; };

  // =============================================================== the string
  /* Press, swing, let go.  The pin stays where the finger landed; the other
     end follows the finger, and the line through both is what will be cut. */
  function String_(T) {
    this.T = T; this.on = false; this.out = false; this.k = 0; this.t = 0; this.hist = []; this.hum = null;
  }
  var S = String_.prototype;
  S.press = function (f) {
    if (this.on) {
      // a second finger takes hold of the pin
      if (this.id2 === null && f.id !== this.id) { this.id2 = f.id; this.pinOff = [this.px - f.x, this.py - f.y]; }
      return;
    }
    var T = this.T;
    this.on = true; this.out = false; this.id = f.id; this.id2 = null; this.t = 0; this.k = 0;
    this.px = f.x; this.py = f.y;                          // the pin, in pixels
    this.rx = this.x = this.sx = f.x; this.ry = this.y = this.sy = f.y;      // the finger, smoothed, and the string's end
    this.vx = this.vy = 0; this.ox = this.oy = 0; this.slow = 0; this.hist = []; this.snap = null; this.spot = null;
    this.pin = T.onBoard(f.x, f.y);
    T.steady();
    T.sound.play('fs_pin'); PK.device.buzz(8);
    var at = T.above(this.pin[0], this.pin[1], 0.02);
    T.rider.pin(at);
    T.fx.ring(FS.at(this.pin[0], this.pin[1], 0.1), '#ffffff', 0.4, 2.2, 0.35, { rx: PI / 2 - LEAN });
  };
  S.drag = function (f) {
    if (!this.on) return;
    if (f.id === this.id2) { this.px = f.x + this.pinOff[0]; this.py = f.y + this.pinOff[1]; this.pin = this.T.onBoard(this.px, this.py); this.T.rider.goal = this.T.above(this.pin[0], this.pin[1], 0.02); return; }
    if (f.id !== this.id) return;
    this.rx = f.x; this.ry = f.y;
  };
  /* A One-Euro filter: steady when the finger hovers, no lag when it flies. */
  function euro(prev, now, speed, dt) { var c = TAU * (1.5 + 0.015 * speed) * dt; return prev + (now - prev) * (c / (1 + c)); }
  S.frame = function (dt) {
    var T = this.T;
    if (!this.on) { this.k = PK.approach(this.k, 0, 20, dt); return; }
    this.t += dt;
    var ax = 1 - Math.exp(-TAU * dt), dx = (this.rx - (this.lx === undefined || this.t <= dt * 1.5 ? this.rx : this.lx)) / dt, dy = (this.ry - (this.ly === undefined || this.t <= dt * 1.5 ? this.ry : this.ly)) / dt;
    ax = Math.min(1, ax * 3);
    this.vx += (dx - this.vx) * ax; this.vy += (dy - this.vy) * ax; this.lx = this.rx; this.ly = this.ry;
    var speed = Math.sqrt(this.vx * this.vx + this.vy * this.vy), wx = this.x, wy = this.y;
    this.x = euro(this.x, this.rx, speed, dt); this.y = euro(this.y, this.ry, speed, dt);
    // fine gear: a slow finger moves the string half as far, up to 28 px behind it
    this.slow = speed < 60 ? this.slow + dt : (speed > 140 ? 0 : this.slow);
    if (this.slow > 0.15) {
      this.ox -= (this.x - wx) * 0.5; this.oy -= (this.y - wy) * 0.5;
      var o = Math.sqrt(this.ox * this.ox + this.oy * this.oy);
      if (o > 28) { this.ox *= 28 / o; this.oy *= 28 / o; }
    } else if (speed > 140) { var q = Math.exp(-dt / 0.045); this.ox *= q; this.oy *= q; }
    var ex = this.x + this.ox, ey = this.y + this.oy, lx = ex - this.px, ly = ey - this.py, len = Math.sqrt(lx * lx + ly * ly);
    // the square click: within 1.2 degrees of level, upright or a true diagonal
    var a = Math.atan2(ly, lx), eighth = PI / 4, near = Math.round(a / eighth) * eighth, off = abs(PK.wrapAngle(a - near)), snap = null;
    if (off < 1.2 * PI / 180 && len > 40) { snap = Math.round(a / eighth); ex = this.px + cos(near) * len; ey = this.py + sin(near) * len; }
    if (snap !== null && snap !== this.snap) { T.sound.play('fs_square'); PK.device.buzz(4); }
    this.snap = snap;
    this.sx = ex; this.sy = ey; this.len = len;
    var was = this.out;
    this.out = len > (this.out ? 20 : 14);
    if (this.out && !was) { T.sound.play('fs_string'); this.sprung = this.t; }
    this.k = PK.approach(this.k, this.out ? 1 : 0, 34, dt);
    this.line = this.lineAt(this.px, this.py, ex, ey);
    this.hist.push([T.clock, this.line, this.out, this.rx, this.ry]);
    while (this.hist.length > 2 && T.clock - this.hist[0][0] > 0.16) this.hist.shift();
  };
  S.lineAt = function (x0, y0, x1, y1) {
    var a = this.T.onBoard(x0, y0), b = this.T.onBoard(x1, y1), th = Math.atan2(b[1] - a[1], b[0] - a[0]);
    this.end = b;
    return FS.line(th, a[0] * sin(th) - a[1] * cos(th));
  };
  S.region = function () { return this.on && this.out ? this.line : null; };
  S.lift = function (f, cancelled) {
    if (!this.on || (f.id !== this.id && f.id !== this.id2)) return;
    var T = this.T, line = this.line, out = this.out, i, h, now = T.clock;
    this.on = false;
    if (cancelled || !out) { T.rider.wait(); this.droop = 0.25; if (out) T.sound.play('fs_twang'); return; }
    // a thumb rolls a few pixels as it leaves: if it had been still, cut where the string was a moment before
    var first = this.hist[0];
    for (i = 0; i < this.hist.length; i++) if (now - this.hist[i][0] <= 0.085) { first = this.hist[i]; break; }
    var last = this.hist[this.hist.length - 1], v = Math.hypot(last[3] - first[3], last[4] - first[4]) / Math.max(0.016, last[0] - first[0]);
    if (v < 120) for (i = this.hist.length - 1; i >= 0; i--) { h = this.hist[i]; if (now - h[0] >= 0.058) { if (h[2]) line = h[1]; break; } }
    this.line = line;
    T.cut(line, { from: this.pin, to: this.end });
  };
  S.cancel = function () { if (this.on) { this.on = false; this.T.rider.wait(); } };
  /* the two ends of the whole line, at the edges of the board */
  S.ends = function (line) {
    var dx = cos(line.th), dy = sin(line.th), x = line.nx * line.c, y = line.ny * line.c, lo = -99, hi = 99, a, b;
    if (abs(dx) > 1e-6) { a = (-EDGE - x) / dx; b = (EDGE - x) / dx; lo = Math.max(lo, Math.min(a, b)); hi = Math.min(hi, Math.max(a, b)); }
    if (abs(dy) > 1e-6) { a = (-EDGE - y) / dy; b = (EDGE - y) / dy; lo = Math.max(lo, Math.min(a, b)); hi = Math.min(hi, Math.max(a, b)); }
    return [[x + dx * lo, y + dy * lo], [x + dx * hi, y + dy * hi], lo, hi];
  };
  S.draw = function (g) {
    var T = this.T;
    if (!this.on || !this.line) return;
    var L = this.line, k = this.k, e = this.ends(L), a = this.pin, b = this.end, dx = cos(L.th), dy = sin(L.th);
    var pa = T.above(a[0], a[1], 0.014), pin = 1 + 0.5 * Math.exp(-this.t * 14) * cos(this.t * 40);
    g.shape('pk_stick', pa[0], pa[1], pa[2], 0.95 * pin, 0.5, 0.95 * pin, FS.GOLD, { rx: PI / 2 - LEAN, m: 'metal', glow: 0.3 });
    if (k < 0.02) return;
    if (!this.out) return;
    // it snaps out both ways and quivers, once
    var grow = PK.clamp01((this.t - this.sprung) / 0.07), quiver = Math.exp(-(this.t - this.sprung) * 16) * 0.55 * sin((this.t - this.sprung) * 90);
    var self = this, len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    function pt(s, wob) { return T.above(a[0] + dx * s + L.nx * wob, a[1] + dy * s + L.ny * wob, 0.014); }
    var pts = [], n = 8, i;
    for (i = 0; i <= n; i++) pts.push(pt(len * grow * i / n, quiver * sin(i / n * PI)));
    g.ribbon(pts, 0.62, '#ffe9a8', { a: 0.30 * k, add: true });
    g.ribbon(pts, 0.20, this.snap !== null ? '#fff2a8' : '#ffffff', { a: 1 });
    // dashed past the finger and behind the pin, to the edges of the board
    function dashes(from, to) {
      var d = to > from ? 1 : -1, s = from + d * 0.5;
      for (; (to - s) * d > 0; s += d * 1.35) g.ribbon([pt(s, 0), pt(PK.clamp(s + d * 0.8, Math.min(from, to), Math.max(from, to)), 0)], 0.17, '#ffffff', { a: 0.85 * k * grow });
    }
    var a0 = a[0] * dx + a[1] * dy, c0 = L.nx * L.c * dx + L.ny * L.c * dy;
    dashes(len, e[3] + c0 - a0); dashes(0, e[2] + c0 - a0);
    var pb = T.above(b[0], b[1], 0.016);
    g.shape('pk_bead', pb[0], pb[1], pb[2], 0.7, 0.7, 0.7, '#ffffff', { glow: 1 });
    void self;
  };

  // ============================================================== who gets what
  /* One side of a cut goes to each twin.  For halves, the piece further left
     goes to the left; for a share, whichever way round is closer to what was
     asked.  ``was`` keeps it from flickering while a string swings. */
  function sort(slab, own, A, share, ask, was) {
    if (abs(ask.left - 0.5) > 1e-6) {
      var one = abs(share - ask.left), other = abs(1 - share - ask.left);
      if (was !== undefined && abs(one - other) < 0.02) return was;
      return one <= other ? 0 : 1;                      // 0: the plus side is the left twin's
    }
    var x = 0, y = 0, n = 0, m = 0, i, q, U;
    for (i = 0; i < slab.cells.length; i++) { q = slab.cells[i]; U = A[0] * q.u + A[1] * q.v; if (own.far(q.u, q.v) > 0) { x += U; n++; } else { y += U; m++; } }
    x = n ? x / n : 0; y = m ? y / m : 0;
    if (was !== undefined && abs(x - y) < 1.4) return was;
    return x <= y ? 0 : 1;
  }

  P.preview = function (dt) {
    var R = this.knife.region(), T = this, d = this.dishes[0], v;
    if (!R || !d || d.state !== 'lie') { if (this.live) { this.live.k = PK.approach(this.live.k, 0, 24, dt); if (this.live.k < 0.02) this.live = null; } return; }
    v = this.live && this.live.dish === d ? this.live : (this.live = { dish: d, k: 0, tint: [], side: [] });
    v.k = PK.approach(v.k, 1, 22, dt); v.region = R; v.shares = [];
    var OR = rgb(FS.ORANGE), BL = rgb(FS.BLUE), mix = 0.17 * v.k;
    d.slabs.forEach(function (s, i) {
      var own = R.into(s.A), sh = own.share(s);
      v.shares[i] = sh; v.side[i] = sort(s, own, s.A, sh, T.ask, v.side[i]);
      var a = v.side[i] === 0 ? OR : BL, b = v.side[i] === 0 ? BL : OR, ca = [a[0], a[1], a[2], mix], cb = [b[0], b[1], b[2], mix], none = sh < 0.01 || sh > 0.99;
      v.tint[i] = none ? null : function (q) { return own.far(q.u, q.v) > 0 ? ca : cb; };
    });
    if (T.map.aim) T.map.aim(T, d, v, dt);
  };

  // ================================================================= judging
  FS.grade = function (e) { return e < 0.05 ? 'even' : e < 0.55 ? 'perfect' : e < 2.05 ? 'fair' : e < 4.05 ? 'near' : e < 9.05 ? 'hmm' : 'no'; };
  var WORDS = { even: 'DEAD EVEN!', perfect: 'PERFECT!', fair: 'FAIR', near: 'NEAR ENOUGH', hmm: 'HMM', no: 'NO FAIR!' };
  var MULT = [1, 1.5, 2, 2.5, 3];
  FS.peaceOf = function (chain) { return chain < 1 ? 0 : chain < 3 ? 1 : chain < 5 ? 2 : chain < 8 ? 3 : 4; };

  P.judge = function (c) {
    var L = Math.round(c.left * 1000) / 10, ask = c.ask, lo = Math.round(ask.lo * 1000) / 10, hi = Math.round(ask.hi * 1000) / 10, due = Math.round(ask.left * 1000) / 10;
    c.shown = [L, Math.round((100 - L) * 10) / 10];
    c.err = L - PK.clamp(L, lo, hi);                    // + the left one has too much
    c.e = Math.round(abs(c.err) * 10) / 10;
    if (hi > lo) c.dead = abs(L - due) < 0.05; else c.dead = c.e < 0.05;
    c.grade = c.dead ? 'even' : (c.e < 0.05 ? 'perfect' : FS.grade(c.e));
    if (this.map.judge) this.map.judge(this, c);
  };

  // =================================================================== a cut
  /* The string (or whatever the map has for a knife) has come down: ``region``
     in board studs.  False if there was nothing under it. */
  P.cut = function (region, o) {
    var d = this.dishes[0], T = this, s, i, k, best = null;
    o = o || {};
    if (!d || d.state !== 'lie') { this.twang(); return false; }
    s = d.slabs[0];
    // judged kindly: of the last 70 ms, the moment that suits the player best
    for (i = d.past.length - 1; i >= 0; i--) {
      if (this.clock - d.past[i][0] > 0.07 && best) break;
      var A = d.past[i][1][0], own = region.into(A), sh = own.share(s);
      if (sh < 0.01 || sh > 0.99) continue;
      var side = sort(s, own, A, sh, this.ask, this.live && this.live.dish === d ? this.live.side[0] : undefined), left = side ? 1 - sh : sh;
      k = abs(left - PK.clamp(left, this.ask.lo, this.ask.hi));
      if (!best || k < best.k - 1e-9) best = { k: k, A: A, own: own, side: side, left: left };
    }
    if (!best) { this.twang(); return false; }
    var c = { dish: d, region: region, own: best.own, A: best.A, side: best.side, left: best.left, ask: this.ask, n: this.n, time: d.t, calm: this.calm, o: o };
    this.judge(c);
    d.state = 'cut'; this.dishes.shift(); this.live = null;
    this.phase = 'show'; this.phaseT = 0;
    this.shows.push(new Show(T, c));
    return true;
  };
  P.twang = function () { this.sound.play('fs_twang'); this.rider.wait(); this.ui.pop('twang', this.knife.pin ? this.above(this.knife.pin[0], this.knife.pin[1] + 2) : null, { color: '#fff', size: 20 }); };

  // ================================================================ the show
  /* One cut, played out: the dash, the snip, a beat of stillness, the halves
     on to the pans, the beam making up its mind, the stamp. */
  function Piece(T, c, slab, side, inside) {
    var b = [1e9, 1e9, -1e9, -1e9], A = c.A;
    this.slab = slab; this.side = side; this.A = [A[0], A[1], A[2], A[3], 0, 0];
    slab.cells.forEach(function (q) { var x = A[0] * q.u + A[1] * q.v, y = A[2] * q.u + A[3] * q.v; b[0] = Math.min(b[0], x - 0.6); b[1] = Math.min(b[1], y - 0.6); b[2] = Math.max(b[2], x + 0.6); b[3] = Math.max(b[3], y + 0.6); });
    slab.bits.forEach(function (t) { t.p.forEach(function (q) { var x = A[0] * q[0] + A[1] * q[1], y = A[2] * q[0] + A[3] * q[1]; b[0] = Math.min(b[0], x); b[1] = Math.min(b[1], y); b[2] = Math.max(b[2], x); b[3] = Math.max(b[3], y); }); });
    this.box = b; this.cx = (b[0] + b[2]) / 2; this.cy = (b[1] + b[3]) / 2;
    this.home = [A[4], A[5]]; this.shard = new FS.Shard(T.g, slab, inside); this.shard.group.visible = false;
    this.k = 1; this.u = 0; this.v = 0; this.w = 0; this.tip = 0; this.gone = false;
  }
  Piece.prototype.matrix = function (p, rx, k, tip, ax) {
    // about its own middle: placed, tipped along the cut, then its studs where they were
    var M = X.make(p[0], p[1], p[2], rx, 0, 0, k);
    if (tip) M = X.mul(M, X.axis(ax[0], ax[1], 0, tip));
    return X.mul(M, [this.A[0], this.A[1], 0, -this.cx, this.A[2], this.A[3], 0, -this.cy, 0, 0, 1, 0]);
  };
  Piece.prototype.draw = function (g, M, o) {
    if (this.gone) { this.shard.group.visible = false; return; }
    this.shard.group.visible = true; this.shard.group.m = M; this.shard.group.flash = o && o.flash ? [1, 1, 1, o.flash] : null;
    FS.drawBricks(g, this.slab, M, o);
  };
  Piece.prototype.free = function () { if (this.shard) { this.shard.free(); this.shard = null; } this.gone = true; };

  function Show(T, c) {
    this.T = T; this.c = c; this.t = 0; this.step = 0; this.pieces = null; this.value = null; this.stampT = -1; this.done = false; this.ticks = 0;
    var parts = c.own.split(c.dish.slabs[0]), L = parts[c.side ? 1 : 0], R = parts[c.side ? 0 : 1];
    this.pieces = [new Piece(T, c, L, 0, c.dish.inside), new Piece(T, c, R, 1, c.dish.inside)];
    // the way each half jumps: straight away from the cut
    var n = c.region.nx === undefined ? [1, 0] : [c.region.nx, c.region.ny], s = c.side ? -1 : 1;
    this.away = [[n[0] * s, n[1] * s], [-n[0] * s, -n[1] * s]];
    this.weighT = c.e > 4.04 ? 0.26 : (c.e > 2.04 ? 0.48 : 0.62 + 0.26 * PK.clamp01(1 - c.e / 2));
    // where you run: across the dish, from the pin's side
    var e = T.knife.ends ? T.knife.ends(c.region) : [[-14, 0], [14, 0]], from = c.o.from || e[0];
    var a = e[0], b = e[1];
    if (PK.dist2(from[0], from[1], b[0], b[1]) < PK.dist2(from[0], from[1], a[0], a[1])) { a = e[1]; b = e[0]; }
    this.a = a; this.b = b; this.ends = e;
    T.rider.dash(T.above(a[0], a[1], 0.03), T.above(b[0], b[1], 0.03), DASH);
    T.sound.play('fs_dash'); PK.device.buzz(10);
    c.cols = colours(c.dish.slabs[0]);
  }
  function colours(slab) {
    var n = {}, l;
    slab.cells.forEach(function (q) { n[q.c] = (n[q.c] || 0) + 1; });
    l = Object.keys(n).sort(function (a, b) { return n[b] - n[a]; }).slice(0, 3);
    return l.map(function (c) { return FS.COLS[c] || '#ffffff'; });
  }
  FS.colours = colours;

  var W = Show.prototype;
  W.at = function (sec) { return this.t >= sec && this.was < sec; };
  W.update = function (dt) {
    var T = this.T, c = this.c, i, fly = DASH + STILL, land = fly + FLY, weigh = land + 0.05, k;
    this.was = this.t; this.t += dt * T.hurry;
    if (this.t < DASH) {
      // bricks spray out behind the wheel in the dish's own colours
      k = this.t / DASH; k = k * k * (2.2 - 1.2 * k);
      if (!T.ctx.demo || Math.random() < 0.5) {
        var p = T.above(PK.lerp(this.a[0], this.b[0], k), PK.lerp(this.a[1], this.b[1], k), 0.02);
        T.fx.bricks(p, c.cols, 2, 0.45, { size: 0.55, dir: [(this.a[0] - this.b[0]) * 0.25, (this.a[1] - this.b[1]) * 0.25 + 2, 7], life: 0.6 });
      }
    }
    if (this.at(DASH)) this.snip();
    if (this.at(fly)) T.sound.play('fs_whish');
    for (i = 0; i < 2; i++) if (this.at(land + i * 0.06)) this.thump(i);
    if (this.at(weigh)) { T.scale.free = false; this.weighing = true; if (c.e < 2.05) { T.tense(true); } T.bar.show(c.left); T.sound.play(c.e < 2.05 ? 'fs_roll_up' : 'fs_swing'); }
    if (this.weighing) this.weigh((this.t - weigh) / this.weighT, dt);
    if (this.stampT >= 0) this.after(dt);
  };
  W.snip = function () {
    var T = this.T, c = this.c;
    T.ctx.freeze(0.045);
    T.sound.play('fs_snip'); PK.device.buzz(22);
    T.fx.bricks(T.above(this.pieces[0].home[0], this.pieces[0].home[1], 0.03), c.cols, 12, 0.7, { size: 0.7, floor: undefined });
    T.cam.punch(0, 0.35, 0);
    this.snipped = true;
  };
  W.thump = function (i) {
    var T = this.T, c = this.c, w = i ? 1 - c.left : c.left;
    T.scale.thump(i, 0.6 + w * 0.9); T.sound.play('fs_thump', { pitch: (0.5 - w) * 14 }); PK.device.buzz(i ? [12, 48, 12] : 12);
    T.pair.jump(i, 6 + w * 5); T.fx.dust(T.scale.pan(i));
    this.landed = (this.landed || 0) + 1;
  };
  /* The closer it was, the longer it takes to say so: the number comes down
     towards fair a tenth at a time, slower and slower, and stops where it
     stops.  The beam leans by exactly what the number says. */
  W.weigh = function (k, dt) {
    var T = this.T, c = this.c, sign = c.err < 0 ? -1 : 1, e = c.e, show;
    if (!c.err) sign = (c.n % 2) ? 1 : -1;
    if (e > 4.04) { show = e * E.outBack(PK.clamp01(k * 1.15)); }
    else if (e > 2.04) show = e + 7 * Math.exp(-5.2 * k) * cos(k * 8.5);
    else {
      var R0 = 3.4 + e, r = R0 * Math.exp(-Math.log(R0 / 0.05) * Math.min(1, k * 1.02));
      show = e + (k >= 1 ? 0 : r);
    }
    if (k >= 1) show = e;
    show = Math.max(0, Math.round(show * 10) / 10);
    if (show !== this.value) {
      this.fresh = this.time0 = 0;
      if (this.value !== null && e < 2.05) { T.sound.play('fs_count', { step: Math.min(12, this.ticks++) }); PK.device.buzz(4); }
      this.old = this.value; this.value = show; this.pop = 1;
    }
    this.pop = Math.max(0, (this.pop || 0) - dt * 14);
    var lean = FS.leanFor(sign * show), jit = e < 2.05 ? sin(this.t * 61) * 0.010 * PK.clamp01(1.15 - k) : 0;
    T.scale.tilt = T.scale.want = lean; T.scale.vel = 0; T.scale.shiver = jit;
    this.sign = sign;
    if (k >= 1 + (e < 2.05 ? 0.20 / this.weighT : 0)) this.stamp();
  };
  W.text = function () {
    var c = this.c, ask = PK.clamp(c.shown[0], Math.round(c.ask.lo * 1000) / 10, Math.round(c.ask.hi * 1000) / 10);
    if (this.value === null) return null;
    if (this.stampT >= 0) return [c.shown[0].toFixed(1), c.shown[1].toFixed(1)];
    var L = PK.clamp(ask + this.sign * this.value, 0, 100);
    return [L.toFixed(1), (100 - L).toFixed(1)];
  };
  W.stamp = function () {
    var T = this.T, c = this.c, g = c.grade, mid = FS.at(0, 3, 2);
    this.weighing = false; this.stampT = 0; T.scale.free = true; T.scale.shiver = 0; T.scale.weigh(c.err);
    T.tense(false);
    T.verdict(c);
    var small = g !== 'even' && g !== 'perfect', col = { even: FS.GOLD, perfect: FS.GOLD, fair: '#7dff9a', near: '#bfe6ff', hmm: '#ffd0a0', no: '#ff9a8a' }[g];
    T.ui.call(WORDS[g], { color: col, small: small, y: T.wide ? 0.62 : 0.66, hold: small ? 0.7 : 1.1 });
    if (g === 'perfect' || g === 'even') {
      T.sound.play(g === 'even' ? 'fs_even' : 'fs_perfect', { step: Math.min(8, T.chain) });
      T.ctx.freeze(0.09); T.fx.confetti(FS.at(0, 9, 4), 40, 1.3); T.fx.bricks(mid, c.cols.concat([FS.GOLD]), 18, 1.1); T.ui.flash('#fff6d8', 0.55, 0.3); T.cam.zoomKick(0.9);
      PK.device.buzz(g === 'even' ? [40, 80, 40, 80, 120] : [20, 40, 20, 40, 60]);
      T.rider.show(g);
      T.pair.react(g, 0);
      this.hold = g === 'even' ? 0.9 : 0.55;
    } else {
      T.sound.play('fs_stamp_' + g); PK.device.buzz(14);
      T.pair.react(c.e > 4.04 ? 'wide' : (c.e > 2.04 ? 'near' : 'fair'), c.err > 0 ? 0 : 1);
      this.hold = c.e > 4.04 ? 0.30 : 0.18;
    }
  };
  W.after = function (dt) {
    var T = this.T, was = this.stampT;
    this.stampT += dt * T.hurry;
    this.pop = Math.max(0, (this.pop || 0) - dt * 10);
    if (was < this.hold && this.stampT >= this.hold) { T.next(this); }
  };
  /* the next dish has landed on top of all this */
  W.clear = function () { this.cleared = true; this.eat = 0; };
  W.free = function () { this.pieces.forEach(function (p) { p.free(); }); this.done = true; };
  W.draw = function (g, dt) {
    var T = this.T, c = this.c, i, t = this.t, fly = DASH + STILL, self = this;
    if (!this.snipped) {
      // still whole, with a wheel going through it
      FS.drawBricks(g, c.dish.slabs[0], c.dish.matrix(c.A), { flash: 0 });
      var e = this.ends; g.ribbon([T.above(e[0][0], e[0][1], 0.014), T.above(e[1][0], e[1][1], 0.014)], 0.34, '#ffffff', { a: 1 });
      return;
    }
    for (i = 0; i < 2; i++) {
      var p = this.pieces[i], a = this.away[i], M;
      if (p.gone) continue;
      var gap = 0.72 * E.outBack(PK.clamp01((t - DASH) / 0.09)), tip = 0.42 * E.outBack(PK.clamp01((t - DASH) / 0.12));
      var axis = [-a[1], a[0]], C = X.point(BOARD, p.home[0] + p.cx + a[0] * gap, p.home[1] + p.cy + a[1] * gap, 0.9 * PK.clamp01((t - DASH) / 0.1));
      var u = PK.clamp01((t - fly - i * 0.03) / FLY), size = 0.42;
      if (u <= 0) M = p.matrix(C, -LEAN, 1, -tip, axis);
      else {
        var pan = T.scale.pan(i), y = p.cy - p.box[1], Q = [pan[0], pan[1] + 0.42 + y * size, pan[2] + 0.4], q = E.inOutQuad(u), k = PK.lerp(1, size, q);
        var arc = sin(q * PI) * 5, pos = [PK.lerp(C[0], Q[0], q), PK.lerp(C[1], Q[1], q) + arc * 0.4, PK.lerp(C[2], Q[2], q) + arc * 1.4];
        if (this.eat !== undefined) {
          // off the pan and into a mouth
          this.eat += dt * 0.5 * T.hurry;
          var m = PK.clamp01((this.eat - i * 0.05) / 0.26), h = T.pair.two[i].head(-1.0);
          pos = [PK.lerp(Q[0], h[0], m), PK.lerp(Q[1], h[1], m) + sin(m * PI) * 2.5, PK.lerp(Q[2], h[2] + 2, m)]; k = size * (1 - m * 0.85);
          if (m >= 1) { p.free(); T.pair.two[i].play('gulp', 0.5); T.fx.bricks(h, c.cols, 5, 0.4, { size: 0.5 }); if (!i) T.sound.play('fs_munch'); continue; }
        }
        M = p.matrix(pos, PK.lerp(-LEAN, -0.10, q), k, -tip * (1 - q), axis);
      }
      p.draw(g, M, { glow: 0.2, flash: t < DASH + 0.07 ? 0.5 : 0 });
    }
    if (this.pieces[0].gone && this.pieces[1].gone && this.cleared) { this.done = true; return; }
    if (this.cleared) return;
    // the X-ray: where the dish was, your line, and the fair one beside it
    var seen = this.stampT >= 0 ? 1 : 0.55 * PK.clamp01((t - fly) / 0.2);
    if (seen > 0.02) this.xray(g, seen);
    var words = this.text();
    if (words) {
      var y0 = 8.9, gold = this.stampT >= 0 && c.e < 0.55, jump = this.stampT >= 0 ? Math.max(0, 1 - this.stampT * 5) : 0;
      ['0', '1'].forEach(function (z, n) {
        FS.number(g, BOARD, words[n], n ? 7.1 : -7.1, y0, { size: 0.98, col: gold ? FS.GOLD : FS.SIDES[n], m: gold ? 1 : 0, glow: 0.45, flash: jump * 0.6, lift: function () { return 1.0 + jump * 3; },
          pop: function (j) { return self.pop && words[n].charAt(j) !== (self.last && self.last[n] || '').charAt(j) ? self.pop : 0; } });
      });
      if (!this.pop) this.last = words;
      FS.number(g, BOARD, '|', 0, y0, { size: 0.62, col: '#ffffff', glow: 0.6, lift: function () { return 0.6; } });
    }
  };
  W.xray = function (g, k) {
    var T = this.T, c = this.c, s = c.dish.slabs[0], i;
    if (!this.edges) {
      var has = {}; s.cells.forEach(function (q) { has[q.u + ',' + q.v] = 1; });
      this.edges = [];
      for (i = 0; i < s.cells.length; i++) {
        var q = s.cells[i], self = this;
        [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(function (d) { if (!has[(q.u + d[0]) + ',' + (q.v + d[1])]) self.edges.push([q.u + d[0] / 2, q.v + d[1] / 2, d[0] ? 1 : 0]); });
      }
    }
    var M = X.mul(BOARD, [c.A[0], c.A[1], 0, c.A[4], c.A[2], c.A[3], 0, c.A[5], 0, 0, 1, -0.28]), W2 = rgb('#dfe9ff');
    for (i = 0; i < this.edges.length; i++) { var e = this.edges[i]; g.pushXf('box', X.mul(M, X.make(e[0], e[1], 0, 0, 0, 0, e[2] ? 0.13 : 1.0, e[2] ? 1.0 : 0.13, 0.06)), W2, 0.55 * k, 0, 0, 0.8); }
    var E2 = this.ends;
    g.ribbon([T.above(E2[0][0], E2[0][1], 0), T.above(E2[1][0], E2[1][1], 0)], 0.16, '#ffffff', { a: 0.9 * k });
    if (this.stampT >= 0 && c.region.kind === 'line' && c.e >= 0.55) {
      // the fair line at the same slant, in gold, and the sliver between them
      if (!this.fairC) { var want = PK.clamp(c.left, c.ask.lo, c.ask.hi), own = c.own, best = FS.best(s, own.th, c.side ? 1 - want : want), f = FS.line(own.th, best), p1 = [f.nx * best, f.ny * best], a = FS.lain(c.A, p1[0], p1[1]); this.fairC = a[0] * c.region.nx + a[1] * c.region.ny; }
      var fl = FS.line(c.region.th, this.fairC), E3 = T.knife.ends(fl);
      g.ribbon([T.above(E3[0][0], E3[0][1], 0.002), T.above(E3[1][0], E3[1][1], 0.002)], 0.22, FS.GOLD, { a: 1 });
      var mid = (this.fairC + c.region.c) / 2, blink = 0.35 + 0.3 * sin(this.stampT * 26), sl = FS.line(c.region.th, mid), E4 = T.knife.ends(sl);
      g.ribbon([T.above(E4[0][0], E4[0][1], 0), T.above(E4[1][0], E4[1][1], 0)], abs(this.fairC - c.region.c), c.err > 0 ? FS.ORANGE : FS.BLUE, { a: blink });
    }
  };

  // ================================================================ a verdict
  P.verdict = function (c) {
    var e = c.e, T = this, was = FS.peaceOf(T.chain);
    if (e < 2.05) T.chain++; else if (e > 4.04) T.chain = 0;
    var peace = FS.peaceOf(T.chain), quick = e < 4.05 ? 150 * PK.clamp01(1 - c.time / (T.asleep ? 8 : c.calm)) : 0;
    c.quick = quick;
    c.pts = (1000 * Math.exp(-e / 2.4) + (c.grade === 'even' ? 1000 : c.grade === 'perfect' ? 300 : 0) + quick) * MULT[peace] * (T.finale ? 1.5 : 1) * T.worth;
    c.pts = Math.round(c.pts / 10) * 10;
    T.cuts.push(c);
    T.ctx.add(c.pts, T.wide ? { x: T.ui.w / 2, y: 96 } : { x: T.ui.w / 2, y: T.ui.h * 0.735 }, { color: '#ffffff', size: 24 });
    T.pair.peace(peace);
    T.ui.chip('peace', 'x' + MULT[peace], { icon: 'heart', color: ['#7c89b0', '#ffb3c8', '#ff8fae', '#ff6a94', '#ff3b6b'][peace] });
    if (c.grade === 'even') { T.evens++; T.perfects++; T.ctx.stat('fs_even', 1); T.ctx.stat('fs_perfect', 1); }
    else if (c.grade === 'perfect') { T.perfects++; T.ctx.stat('fs_perfect', 1); }
    var meal = c.grade === 'even' ? -10 : (c.grade === 'perfect' ? -5 : Math.min(24, 2 * e));
    T.feed(meal, c);
    void was;
  };
  /* what was unfair goes to the goat, a brick at a time */
  P.feed = function (n, c) {
    var T = this, G = T.goat, k = Math.max(1, Math.min(12, Math.round(n / 1.6))), i;
    if (n <= 0) { T.belly = Math.max(0, T.belly + n); G.belly = T.belly / T.cap; G.sulk = 1.2; T.sound.play('fs_rumble'); return; }
    if (T.asleep && n > 6) { T.asleep = false; G.wake(); }
    var to = T.belly, heavy = c && c.err > 0 ? 0 : 1, each = n / k;
    T.belly += n;
    for (i = 0; i < k; i++) (function (j) {
      T.ctx.tw.after(0.12 + j * 0.075, function () {
        var from = c ? T.scale.pan(heavy) : FS.at(-9, -8, 1), b = { t: 0, a: [from[0] + (Math.random() - 0.5) * 3, from[1] + 2, from[2] + 1], c: c ? c.cols[j % c.cols.length] : '#f2d9a0', j: j };
        T.crumbs.push(b);
        b.done = function () { to += each; G.belly = to / T.cap; G.gulp(each, j); if (j === k - 1) T.scale.weigh(0); };
      });
    })(i);
  };

  // =============================================================== the sitting
  P.tense = function (on) { this.tight = on; this.pair.hold(on); if (on) this.sound.duck(0.75, 0.9); };
  /* dead still while a finger is down */
  P.steady = function () { var c = this.cam; c.trauma = 0; c.kickFov.set(0); c.punchX.set(0); c.punchY.set(0); c.punchZ.set(0); this.peek.tx = this.peek.ty = this.peek.x = this.peek.y = 0; this.zoom = 0; this.aim(); this.g.aim(); };

  P.deal = function () {
    var T = this, L = T.map.larder || [['Toast', 'e 8 8 6 5 h;e 18 8 6 5 h;r 4 8 18 16 h;+e 8.5 9 4.2 3.4 s;+e 17.5 9 4.2 3.4 s;+r 6 9 14 13 s']], w = { weights: T.map.weights }, all;
    all = L.map(function (it, i) { var s = FS.slab(it[1], w); return { id: i, name: it[0], src: it[1], slab: s, lies: FS.deceit(s) }; });
    var pick = T.rng.shuffle(all).slice(0, 9).map(function (q) { return { q: q, k: q.lies + T.rng() * 4 }; }).sort(function (a, b) { return a.k - b.k; });
    T.orders = pick.map(function (p) { return { item: p.q }; });
  };
  var TURN = [0, 0, 10, 20, 35, 15, 60, 20, 180, 180], CALM = [99, 99, 7.5, 7, 6.5, 6.5, 6, 7, 5.5, 5];
  P.next = function (show) {
    var T = this;
    if (T.phase === 'fall' || T.ended) return;
    T.leaving = show || null;
    var o = T.orders[T.n % T.orders.length], turn = TURN[Math.min(9, T.n)] * PI / 180, slab = T.rng.chance(0.5) ? FS.mirrored(o.item.slab) : o.item.slab;
    T.calm = CALM[Math.min(9, T.n)];
    T.ask = { left: 0.5, lo: 0.5, hi: 0.5 };
    if (T.map.ask) T.ask = T.map.ask(T, T.n) || T.ask;
    T.bar.set(T.ask);
    T.dishes = [new Dish(T, { name: o.item.name, id: o.item.id, slabs: [slab], rot: T.rng.range(-turn, turn) })];
    T.n++; T.phase = 'fall'; T.phaseT = 0; T.sound.play('fs_fall');
    if (T.n > 2 && T.asleep) { T.asleep = false; T.goat.wake(); }
  };
  P.landed = function (d) {
    var T = this;
    T.phase = 'aim'; T.phaseT = 0; T.hurry = 1;
    T.shows.forEach(function (s) { s.clear(); });
    T.sound.play('fs_land'); PK.device.buzz(12);
    T.scale.weigh(0);
    T.fx.ring(FS.at(0, 0, 0.1), '#ffffff', 3, 15, 0.45, { rx: PI / 2 - LEAN, w: 0.5 });
    T.cam.punch(0, -0.6, 0);
    if (T.pending && T.input.fingers[T.pending.id]) T.knife.press(T.pending);
    T.pending = null;
    void d;
  };

  P.press = function (f) {
    var T = this;
    T.touched = true;
    if (T.phase === 'aim') { T.knife.press(f); return; }
    if (T.phase === 'show') T.hurry = 3;
    T.pending = f;
  };
  P.bind = function (input) {
    var T = this;
    T.input = input;
    input.on('press', function (f) { T.press(f); });
    input.on('drag', function (f) { T.knife.drag(f); });
    input.on('release', function (f) { T.knife.lift(f, false); if (T.pending && T.pending.id === f.id) T.pending = null; });
  };

  P.update = function (dt) {
    var T = this, i;
    T.time += dt; T.clock = (T.clock || 0) + dt; T.phaseT += dt; T.beat = T.sound.beat || T.time * 2;
    T.aim(); T.g.aim();
    if (T.phase === 'intro' && T.phaseT > 0.7) T.next();
    T.knife.frame(dt);
    for (i = 0; i < T.dishes.length; i++) T.dishes[i].update(dt);
    T.preview(dt);
    for (i = 0; i < T.shows.length; i++) T.shows[i].update(dt);
    T.shows = T.shows.filter(function (s) { if (s.done) { s.free(); return false; } return true; });
    T.scale.update(dt); T.bar.update(dt); T.pair.update(dt); T.goat.update(dt); T.rider.update(dt);
    for (i = T.crumbs.length - 1; i >= 0; i--) { var b = T.crumbs[i]; b.t += dt / 0.36; if (b.t >= 1) { T.crumbs.splice(i, 1); b.done(); } }
    T.zoom = PK.approach(T.zoom, T.tight ? 3 : 0, T.tight ? 5 : 9, dt);
    T.goat.frozen = T.knife.on && !T.goat.asleep;
    T.g.saturation = PK.approach(T.g.saturation, (T.tight ? 0.78 : 1) * (T.map.look && T.map.look.saturation || 1), 8, dt);
  };
  P.draw = function (g) {
    var T = this, i, dt = 1 / 60;
    for (i = 0; i < T.dishes.length; i++) T.dishes[i].draw(g);
    for (i = 0; i < T.shows.length; i++) T.shows[i].draw(g, dt);
    T.scale.draw(g); T.bar.draw(g); T.pair.draw(g); T.goat.draw(g); T.rider.draw(g);
    T.knife.draw(g);
    for (i = 0; i < T.crumbs.length; i++) {
      var b = T.crumbs[i], m = T.goat.mouth(), k = b.t, s = 0.55 * (1 - k * 0.4);
      g.shape('box', PK.lerp(b.a[0], m[0], k), PK.lerp(b.a[1], m[1], k) + sin(k * PI) * 4, PK.lerp(b.a[2], m[2], k) + sin(k * PI) * 3, s, s, s, b.c, { rx: b.t * 9 + b.j, ry: b.t * 7, glow: 0.2 });
    }
  };

  // ------------------------------------------------------------ the furniture
  P.furnish = function () {
    var T = this, m = T.map, g = T.g, st = m.stage || {}, frame = st.frame || '#a8703c', felt = st.felt || '#3e4a63', b = PK.kit(PK.hash(T.ctx.mapId)), i, r, y;
    FS.meshes(g);
    g.look(m.look || {});
    g.shadow.size = T.wide ? 34 : 30; g.shadow.center = [0, 18, 0];
    var parts = [], back = -1.1;
    function on(t, u, v, w, su, sv, sw, c, o) { var p = FS.at(u, v, w), q = { t: t, p: p, s: [su, sv, sw], c: c, r: [-LEAN, 0, 0] }; for (var k in o) q[k] = o[k]; parts.push(q); }
    on('box', 0, 0, back - 0.1, 29.4, 29.4, 1.2, shade(frame, -0.25));
    on('box', 0, 0, back + 0.42, 27.2, 27.2, 0.5, felt);
    // the frame is bricks, like everything else
    for (i = 0; i < 29; i++) for (y = 0; y < 2; y++) { r = i - 14; on('fs_brick', r, y ? 14 : -14, back + 0.15, 1, 1, 1, shade(frame, (PK.hash1(i + y * 40) - 0.5) * 0.14)); if (i && i < 28) on('fs_brick', y ? 14 : -14, r, back + 0.15, 1, 1, 1, shade(frame, (PK.hash1(i * 3 + y * 70) - 0.5) * 0.14)); }
    parts.push({ t: 'box', p: [0, 27.6, -7.6], s: [34, 1.6, 6.4], c: st.perch || '#c98a4b', st: 1 });
    parts.push({ t: 'box', p: [-15, 13, -9], s: [2, 28, 2], c: frame }, { t: 'box', p: [15, 13, -9], s: [2, 28, 2], c: frame });
    parts.push({ t: 'box', p: [0, 1.2, 6.2], s: [34, 2.4, 4], c: st.rail || '#7a4a28', st: 1 });
    if (T.wide) [-18.6, 18.6].forEach(function (x) { parts.push({ t: 'box', p: [x, 3, -7], s: [7, 6, 7], c: st.perch || '#c98a4b', st: 1 }); });
    parts.push({ t: 'box', p: [0, -1, -60], s: [400, 2, 400], c: st.ground || '#7fae5a', st: 1 });
    g.group(parts);
    if (m.build) { m.build(T, b); T.set = PK.Kit.stage(g, b, { most: m.movers === undefined ? 6 : m.movers }); }
  };

  // ================================================================= the game
  PK.game('fair_share', {
    orientation: 'any',
    howto: [
      { g: 'slash', text: 'Press, swing, let go', sub: 'It cuts exactly where the string was' },
      { g: 'tap', text: 'If it looks like string, snip it' },
      { g: 'drag-free', text: 'Drag the sky to look around' }
    ],
    create: function (ctx) {
      var T = new Table(ctx);
      T.layout(); T.furnish();
      T.crumbs = [];
      T.scale = new FS.Scale(T); T.bar = new FS.Bar(T); T.goat = new FS.Goat(T);
      T.pair = new FS.Pair(T, T.map.twins ? T.map.twins(T) : [FS.somebody({ top: FS.ORANGE, legs: '#7a3a10', scale: 2 }), FS.somebody({ top: FS.BLUE, legs: '#123a7a', scale: 2 })]);
      T.rider = new FS.Rider(T, 'wheel'); T.knife = new String_(T);
      T.scale.layout();
      T.ask = { left: 0.5, lo: 0.5, hi: 0.5 };
      T.deal(); T.bind(ctx.input); T.aim();
      if (T.map.weather) T.map.weather(T);
      global.__T = T;
      return {
        update: function (dt) { T.update(dt); if (T.set) T.set.update(dt); if (T.map.update) T.map.update(T, dt); },
        draw: function (g) { T.draw(g); if (T.map.draw) T.map.draw(T, g); },
        resize: function () { T.layout(); },
        auto: function (dt) { T.bot = T.bot || new FS.Bot(T); T.bot.update(dt); },
        dispose: function () { T.shows.forEach(function (s) { s.free(); }); T.dishes.forEach(function (d) { d.free(); }); }
      };
    }
  });

  // ================================================================ the robot
  FS.Bot = function (T) { this.T = T; this.state = 'wait'; this.t = 0; };
  FS.Bot.prototype.update = function (dt) {
    var T = this.T, f = T.ctx.input.fake, d = T.dishes[0], k;
    this.t += dt;
    if (this.state === 'wait') {
      if (T.phase !== 'aim' || !d || d.t < 0.35) return;
      var s = d.slabs[0], best = null, i, sig = T.ctx.opts.sigma === undefined ? 0.1 : T.ctx.opts.sigma;
      for (i = 0; i < 12; i++) { var th = i * PI / 12, u = (s.box[0] + s.box[2]) / 2, v = (s.box[1] + s.box[3]) / 2, e = abs(FS.line(th, u * sin(th) - v * cos(th)).share(s) - T.ask.left) + (i % 6 ? 0.01 : 0) + T.rng() * 0.02; if (!best || e < best.e) best = { e: e, th: th }; }
      var own = FS.line(best.th, FS.best(s, best.th, T.ask.left) + T.rng.gauss() * sig), p = [own.nx * own.c, own.ny * own.c], a = FS.lain(s.A, p[0], p[1]), b = FS.lain(s.A, p[0] + cos(own.th), p[1] + sin(own.th)), ang = Math.atan2(b[1] - a[1], b[0] - a[0]);
      var L = FS.line(ang, a[0] * sin(ang) - a[1] * cos(ang)), q = T.knife.ends(L), flip = q[0][1] > q[1][1];
      this.a = flip ? q[1] : q[0]; this.b = flip ? q[0] : q[1];
      var A = T.toScreen(this.a[0], this.a[1]), B = T.toScreen(this.b[0], this.b[1]);
      this.A = A; this.B = B; this.state = 'go'; this.t = 0; f.down(A.x, A.y);
      this.sec = 0.5 + T.rng() * 0.4;
    } else if (this.state === 'go') {
      k = E.inOutCubic(PK.clamp01(this.t / this.sec));
      var o = sin(PK.clamp01(this.t / this.sec) * PI) * 30;
      f.move(PK.lerp(this.A.x, this.B.x, k) + o, PK.lerp(this.A.y, this.B.y, k));
      if (this.t > this.sec + 0.35) { f.up(); this.state = 'wait'; this.t = 0; }
    }
  };
})(typeof window !== 'undefined' ? window : globalThis);
