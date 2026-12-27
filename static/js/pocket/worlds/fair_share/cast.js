/* FAIR SHARE -- the cast: everybody and everything at the table that is not
   the dish.  Each is made for one sitting with the table (T, fair_share.js):

     new FS.Scale(T)     the brass scales: .weigh(points) tilts them, .thump(side)
     new FS.Bar(T)       the Share Bar: ten bricks that show what was asked
     new FS.Goat(T)      Remainder: .belly .feed(n) .sleep .trot() .ping()
     new FS.Pair(T, o)   the twins: .peace(0..4) .react(kind, side) .hold(on)
     new FS.Figure(o)    somebody made of five parts (an alien, a sock), who
                         answers to the same names as PK.Puppet
     new FS.Rider(T)     the player on the cutter: .wait() .pin(p) .dash(a, b)
     FS.number(g, ...)   a number built out of studded bricks                 */
(function (global) {
  'use strict';
  var PK = global.PK, FS = PK.FairShare = PK.FairShare || {};
  var X = PK.xf, E = PK.ease, PI = Math.PI, TAU = PI * 2, sin = Math.sin, cos = Math.cos;
  var rgb = PK.color.rgb, shade = PK.color.shade;

  FS.ORANGE = '#F28A1E'; FS.BLUE = '#2F7FE0'; FS.GOLD = '#FFD95E';
  FS.SIDES = [FS.ORANGE, FS.BLUE];

  // ================================================================ numbers
  /* Three by five, a stud a dot, on the same grid as the dishes. */
  var FONT = { '0': '757', '1': 0, '.': 0 };
  FONT = {
    '0': ['###', '# #', '# #', '# #', '###'], '1': [' # ', '## ', ' # ', ' # ', '###'], '2': ['###', '  #', '###', '#  ', '###'],
    '3': ['###', '  #', ' ##', '  #', '###'], '4': ['# #', '# #', '###', '  #', '  #'], '5': ['###', '#  ', '###', '  #', '###'],
    '6': ['###', '#  ', '###', '# #', '###'], '7': ['###', '  #', ' # ', ' # ', ' # '], '8': ['###', '# #', '###', '# #', '###'],
    '9': ['###', '# #', '###', '  #', '###'], '.': [' ', ' ', ' ', ' ', '#'], '%': ['# #', '  #', ' # ', '#  ', '# #'], ' ': [' ', ' ', ' ', ' ', ' '],
    '|': ['#', '#', '#', '#', '#'], '-': ['   ', '   ', '###', '   ', '   '], '/': ['  #', '  #', ' # ', '#  ', '#  ']
  };
  FS.FONT = FONT;
  FS.wide = function (text) { for (var w = 0, i = 0; i < text.length; i++) w += (FONT[text.charAt(i)] || FONT[' '])[0].length + 1; return Math.max(0, w - 1); };
  /* text on the plane M (PK.xf), its middle at u, v.  o: size (studs a dot),
     col, glow, flash, lift(i, x, y) off the board, pop(i) 0..1 how fresh each
     character is, m (1 for metal), align -1 | 0 | 1 */
  FS.number = function (g, M, text, u, v, o) {
    var k = o.size || 1, w = FS.wide(text) * k, x0 = u - (o.align === undefined ? w / 2 : o.align < 0 ? 0 : o.align > 0 ? w : w / 2), c = typeof o.col === 'string' ? rgb(o.col) : o.col, n = 0;
    for (var i = 0; i < text.length; i++) {
      var f = FONT[text.charAt(i)] || FONT[' '], fw = f[0].length, p = o.pop ? o.pop(i) : 0, s = k * (1 - 0.35 * p);
      for (var y = 0; y < 5; y++) for (var x = 0; x < fw; x++) {
        if (f[y].charAt(x) !== '#') continue;
        var up = (o.lift ? o.lift(i, x, y) : 0) + p * 2.2, sh = 1 + (PK.hash1(++n * 3.7) - 0.5) * 0.06;
        g.pushXf('fs_brick', X.mul(M, X.make(x0 + (x + 0.5) * k, v + (2 - y) * k, up, 0, 0, 0, s, s, s)),
                 [Math.min(1, c[0] * sh), Math.min(1, c[1] * sh), Math.min(1, c[2] * sh)], o.a === undefined ? 1 : o.a, 0, o.m || 0, o.glow === undefined ? 0.35 : o.glow, null, 0, o.flash || 0);
      }
      x0 += (fw + 1) * k;
    }
  };

  // ============================================================== the scales
  var BEAM = 11.4, HANG = 9.3;
  FS.Scale = function (T) {
    var self = this, metal = T.map.brass || '#e0b83a';
    this.T = T; this.metal = metal;
    this.tilt = 0; this.want = 0; this.vel = 0; this.free = true; this.shiver = 0;
    this.dip = [new PK.Spring(0, 1.6, 0.35), new PK.Spring(0, 1.6, 0.35)];
    this.sway = [new PK.Spring(0, 0.9, 0.12), new PK.Spring(0, 0.9, 0.12)];
    this.duck = null; this.duckK = 0;
    this.post = T.g.group([
      { t: 'cyl', p: [0, 34.6, -9], s: [0.95, 12.6, 0.95], c: metal, m: 'metal' }, { t: 'sph', p: [0, 41.1, -8.8], s: [1.9, 1.9, 1.6], c: shade(metal, 0.15), m: 'metal' },
      { t: 'cyl', p: [0, 28.7, -9], s: [3.2, 0.6, 2.6], c: shade(metal, -0.2), m: 'metal' }, { t: 'torus', p: [0, 37.4, -9], s: [1.6, 1.4, 1.6], c: shade(metal, -0.15), m: 'metal' },
      { t: 'cone', p: [0, 42.5, -8.8], s: [0.8, 1.3, 0.8], c: shade(metal, 0.15), m: 'metal' }
    ]);
    this.beam = T.g.group([
      { t: 'box', p: [0, 0, 0], s: [BEAM * 2, 0.55, 0.62], c: metal, m: 'metal' }, { t: 'box', p: [0, 0.42, 0], s: [BEAM * 1.3, 0.34, 0.5], c: shade(metal, 0.12), m: 'metal' },
      { t: 'sph', p: [-BEAM, 0, 0], s: [1.15, 1.15, 1.15], c: FS.ORANGE }, { t: 'box', p: [BEAM, 0, 0], s: [1.0, 1.0, 1.0], c: FS.BLUE }
    ]);
    // left is always orange and round, right is always blue and square
    this.pans = [T.g.group([
      { t: 'cyl', p: [0, 0, 0], s: [8.4, 0.42, 5.8], c: FS.ORANGE, m: 'metal' }, { t: 'cyl', p: [0, 0.24, 0], s: [8.9, 0.24, 6.2], c: shade(FS.ORANGE, 0.2), m: 'metal' },
      { t: 'cyl', p: [0, 0.3, 0], s: [8.0, 0.2, 5.4], c: shade(FS.ORANGE, -0.12) }
    ]), T.g.group([
      { t: 'box', p: [0, 0, 0], s: [8.0, 0.42, 5.2], c: FS.BLUE, m: 'metal' }, { t: 'box', p: [0, 0.24, 0], s: [8.5, 0.24, 5.6], c: shade(FS.BLUE, 0.2), m: 'metal' },
      { t: 'box', p: [0, 0.3, 0], s: [7.6, 0.2, 4.8], c: shade(FS.BLUE, -0.12) }
    ])];
    this.stands = null;
    this.layout = function () {
      var wide = T.wide;
      self.post.visible = self.beam.visible = !wide && !T.noScale;
      self.pans[0].visible = self.pans[1].visible = !T.noScale;
    };
    this.layout();
  };
  /* How far the beam leans for so many points of unfairness: a tenth can be
     seen, and past fifteen it is resting on its stop. */
  FS.leanFor = function (points) { var a = Math.abs(points); return (points < 0 ? -1 : 1) * Math.min(0.235, 0.040 * Math.pow(a, 0.72)); };
  FS.Scale.prototype.weigh = function (points, hard) {        // + when the left pan has too much
    this.want = FS.leanFor(points);
    if (hard) { this.tilt = this.want; this.vel = 0; }
  };
  FS.Scale.prototype.thump = function (side, k) { this.dip[side].kick(-7 * (k || 1)); this.sway[side].kick((side ? 1 : -1) * 0.5 * (k || 1)); };
  /* the top of a pan, where a piece may stand */
  FS.Scale.prototype.pan = function (side) {
    var s = side ? 1 : -1, d = this.dip[side].v, T = this.T;
    if (T.wide) return [s * 24, 20 - s * 0 + (side ? 1 : -1) * this.tilt * 26 + d * 0.8, 1];
    var a = this.tilt, y = 41 + (side ? sin(a) : -sin(a)) * BEAM - HANG + d * 0.55;
    return [s * BEAM * cos(a) + this.sway[side].v * 1.2, y, -6.2 + 0.4];
  };
  FS.Scale.prototype.update = function (dt) {
    var i;
    if (this.free) {
      // a heavy beam on a good bearing: it swings, it does not slide
      this.vel += ((this.want - this.tilt) * 150 - this.vel * 9) * dt;
      this.tilt += this.vel * dt;
    }
    for (i = 0; i < 2; i++) { this.dip[i].update(dt); this.sway[i].update(dt); }
    this.duckK = PK.approach(this.duckK, this.duck ? 1 : 0, 10, dt);
    var a = this.tilt + this.shiver;
    this.beam.at(0, 41, -9); this.beam.rot[2] = a;
    for (i = 0; i < 2; i++) {
      var p = this.pan(i);
      this.pans[i].at(p[0], p[1], p[2]);
      this.pans[i].rot[2] = this.sway[i].v * 0.12;
    }
  };
  FS.Scale.prototype.draw = function (g) {
    if (this.T.noScale) return;
    for (var i = 0; i < 2; i++) {
      var p = this.pan(i), s = i ? 1 : -1;
      if (this.T.wide) {
        // no beam on a phone on its side: each pan rides a post of its own
        g.rod([s * 24, 6, 0.4], [s * 24, p[1], 0.4], 0.7, this.metal, { m: 'metal' });
        g.shape('cyl', s * 24, 6.3, 0.4, 3, 0.6, 3, shade(this.metal, -0.2), { m: 'metal' });
        continue;
      }
      var a = this.tilt + this.shiver, top = [s * BEAM * cos(a), 41 + s * sin(a) * BEAM - 0.4, -8.7];
      g.rod(top, [p[0] - 3.4, p[1] + 0.2, p[2]], 0.13, '#fff6df', null); g.rod(top, [p[0] + 3.4, p[1] + 0.2, p[2]], 0.13, '#fff6df', null);
    }
    if (this.duckK > 0.02 && this.duck) this.drawDuck(g);
  };
  /* A brass duck makes up the difference when a half was not what was asked,
     so that level always means right. */
  FS.Scale.prototype.drawDuck = function (g) {
    var p = this.pan(this.duck.side), k = (0.55 + this.duck.w * 1.1) * E.outBack(PK.clamp01(this.duckK)), x = p[0] + (this.duck.side ? 1 : -1) * 2.6, y = p[1] + 0.4, z = p[2] + 1.5, m = { m: 'metal' };
    g.shape('sph', x, y + 0.9 * k, z, 2.4 * k, 1.7 * k, 1.7 * k, '#d9a441', m); g.shape('sph', x - 0.7 * k, y + 2.2 * k, z, 1.3 * k, 1.3 * k, 1.2 * k, '#e4b23a', m);
    g.shape('box', x - 1.5 * k, y + 2.1 * k, z, 0.7 * k, 0.3 * k, 0.6 * k, '#f28a1e'); g.shape('cone', x + 1.3 * k, y + 1.4 * k, z, 0.7 * k, 0.9 * k, 0.7 * k, '#d9a441', { m: 'metal', rz: -0.9 });
    g.shape('sph', x - 1.0 * k, y + 2.45 * k, z + 0.5 * k, 0.24 * k, 0.24 * k, 0.24 * k, '#2b2b33');
  };

  // ============================================================ the Share Bar
  /* Ten bricks between the twins' feet: orange for what the left one is due.
     After a cut the join slides to what they got; the notch stays put. */
  FS.Bar = function (T) { this.T = T; this.at = 0.5; this.want = 0.5; this.ask = { left: 0.5, lo: 0.5, hi: 0.5 }; this.glow = 0; this.k = 1; this.rows = 1; };
  FS.Bar.prototype.set = function (ask) { this.ask = ask; this.want = ask.left; this.glow = 1; };
  FS.Bar.prototype.show = function (left) { this.want = left; };
  FS.Bar.prototype.update = function (dt) { this.at = PK.approach(this.at, this.want, 12, dt); this.glow = Math.max(0, this.glow - dt * 1.6); };
  FS.Bar.prototype.draw = function (g) {
    var T = this.T;
    if (T.noBar) return;
    var y = T.wide ? 31.0 : 31.2, z = T.wide ? -3.6 : -5.4, w = 1.0, i, k = this.k, x0 = -5 * w, h = 1.5;
    var OR = rgb(FS.ORANGE), BL = rgb(FS.BLUE), gl = 0.25 + this.glow * 0.5;
    for (i = 0; i < 10; i++) {
      // a brick the join runs through is two bricks
      var a = i / 10, b = (i + 1) / 10, m = PK.clamp(this.at, a, b);
      if (m > a + 0.002) g.shape('box', x0 + (a + m) * 5 * w, y, z, (m - a) * 10 * w - 0.05, h * k, 0.9, OR, { glow: gl });
      if (b > m + 0.002) g.shape('box', x0 + (m + b) * 5 * w, y, z, (b - m) * 10 * w - 0.05, h * k, 0.9, BL, { glow: gl });
      g.shape('pk_stick', x0 + (i + 0.5) * w, y, z + 0.52, 0.5, 0.2, 0.5, m > (a + b) / 2 ? OR : BL, { rx: PI / 2, glow: gl });
    }
    g.box(0, y - h * 0.5 - 0.22, z, 10.7, 0.34, 1.2, T.map.brass || '#e0b83a', { m: 'metal' });
    g.box(0, y + h * 0.5 + 0.16, z, 10.7, 0.2, 1.1, T.map.brass || '#e0b83a', { m: 'metal' });
    // the notch: where the join ought to be
    var q = this.ask, nx = x0 + q.left * 10 * w, lo = x0 + q.lo * 10 * w, hi = x0 + q.hi * 10 * w, bob = sin(T.time * 4) * 0.08;
    if (hi - lo > 0.02) {
      var pulse = 0.5 + 0.3 * sin(T.time * 5);
      g.box((lo + hi) / 2, y, z + 0.56, Math.max(0.16, hi - lo), h * 1.12, 0.12, FS.GOLD, { a: 0.35 + pulse * 0.4, glow: 1 });
    }
    g.shape('tri', nx, y + h * 0.5 + 0.86 + bob, z + 0.3, 1.05, 0.9, 0.5, FS.GOLD, { rz: PI, glow: 0.6 });
    g.box(nx, y, z + 0.6, 0.14, h * 1.1, 0.14, '#ffffff', { glow: 1 });
  };

  // =============================================================== the goat
  /* Remainder.  Drawn by the platform's own fauna, with a body plan of his
     own so that his barrel can grow while his legs and his face do not. */
  var HOME = [-9.6, 0, 9.4], HOMEYAW = 1.0;
  FS.Goat = function (T) {
    var a = PK.animal('goat', 5, { size: 1.5 }), A = a.A, D0 = A.D, D = {}, k;
    for (k in D0) D[k] = D0[k];
    A.D = D; A.coat = A.face = A.legs = '#f4efe4'; A.muzzle = '#e6c3ae'; A.horns = { type: 'goat', colour: '#8a7a62', len: 1.05 };
    this.T = T; this.a = a; this.D0 = D0; this.D = D;
    this.pos = HOME.slice(); this.goal = HOME.slice(); this.y = 0; this.vy = 0;
    this.belly = 0;                                   // 0 .. 1 of what he can hold
    this.fat = new PK.Spring(0, 3.1, 0.30);           // what you see of it: jelly
    this.asleep = true; this.up = false; this.frozen = false; this.chew = 0; this.gulps = 0; this.shut = 0; this.sulk = 0;
    this.visible = true; this.fly = null; this.turnTo = null; this.look = null; this.jig = 0; this.holes = 0; this.spark = 0; this.zT = 0;
    a.pos = this.pos.slice(); a.face(HOMEYAW); A.k *= 1;
    a.S.pos = this.pos.slice(); a.S.lie = 1;
    this.body(); for (var i = 0; i < 6; i++) a.go(this.pos, 0.05, { lie: 1 });
    a.S.yaw = HOMEYAW;
  };
  var Goat = FS.Goat.prototype;
  Goat.body = function () {
    var b = Math.max(-0.12, this.fat.v), d = this.D0, D = this.D;
    D.body = [d.body[0] * (1 + 1.5 * b), d.body[1] * (1 + 1.25 * b), d.body[2] * (1 + 0.35 * b)];
    D.bodyY = d.bodyY + d.body[1] * 0.5 * b; D.legX = d.legX * (1 + 0.7 * b);
    D.neck = { at: [0, 0.45 + 0.35 * b, 1.3 + 0.12 * b], len: 1.0, w: 0.7, tilt: 0.55 - 0.25 * b };
  };
  Goat.wake = function () { if (this.asleep) { this.asleep = false; this.jump(6); this.T.sound.play('fs_bell'); } };
  Goat.jump = function (v) { if (this.y <= 0.01) this.vy = v; };
  /* one brick swallowed: ``n`` points of belly */
  Goat.gulp = function (n, step) {
    this.fat.target = Math.max(0, this.belly); this.fat.kick(1.1 + n * 0.06); this.shut = 0.28; this.chew = 0.5;
    this.T.sound.play('fs_gulp', { step: step || 0 }); PK.device.buzz(6);
  };
  Goat.go = function (p, yaw) { this.goal = p.slice(); this.turnTo = yaw === undefined ? null : yaw; };
  Goat.home = function () { this.up = false; this.go(HOME, HOMEYAW); };
  Goat.mouth = function () { return this.M ? this.M : [this.pos[0] + 2.4, 4.4, this.pos[2] + 1.2]; };
  Goat.update = function (dt) {
    var a = this.a, T = this.T, want = {}, i, p = this.pos, d, k;
    this.fat.target = Math.max(0, this.belly) - (this.sulk > 0 ? 0.05 : 0);
    this.fat.update(dt); this.body();
    this.sulk = Math.max(0, this.sulk - dt); this.shut = Math.max(0, this.shut - dt); this.chew = Math.max(0, this.chew - dt); this.spark = Math.max(0, this.spark - dt);
    if (this.fly) { this.float(dt); return; }
    // trot where he is wanted; hop on to the rail when it is in the way
    d = [this.goal[0] - p[0], this.goal[2] - p[2]]; k = Math.hypot(d[0], d[1]);
    if (k > 0.05 && !this.frozen && !this.asleep) {
      var step = Math.min(k, (k > 3 ? 11 : 6) * dt * (this.speed || 1));
      p[0] += d[0] / k * step; p[2] += d[1] / k * step;
    }
    var floor = this.goal[1] > 0 && p[2] < 8.4 ? this.goal[1] : (p[2] < 8.4 ? 2.4 : 0);
    if (this.y < floor && this.vy <= 0) { this.y = PK.approach(this.y, floor, 16, dt); if (floor - this.y < 0.05) this.y = floor; }
    this.vy -= 46 * dt; this.y += this.vy * dt;
    if (this.y <= floor) { if (this.vy < -7) { this.fat.kick(1.6); T.fx.dust([p[0], floor, p[2]]); } this.y = floor; this.vy = 0; }
    p[1] = this.y;
    if (this.asleep) want.lie = 1;
    if (this.turnTo !== null && k < 0.4) want.face = this.turnTo;
    want.look = this.look; want.alert = this.up ? 0.4 : 0;
    if (this.frozen) { want.look = [p[0] + 9, 30, 30]; }
    a.go(p, dt, want);
    if (this.turnTo !== null && k < 0.4 && !this.asleep) a.S.yaw = PK.approachAngle(a.S.yaw, this.turnTo, 7, dt);
    a.S.paw = this.frozen ? 0.9 : 0;
    a.S.chew = this.chew > 0 ? Math.abs(sin(T.time * 17)) : a.S.chew;
    if (this.asleep || this.shut > 0) a.S.blink = 1;
    if (this.asleep && !T.ctx.demo) {
      this.zT -= dt;
      if (this.zT <= 0) { this.zT = 1.5; T.fx.spawn({ p: [p[0] + 2, 6.4, p[2] + 0.6], v: [0.5, 1.5, 0], life: 1.7, size: 0.62, grow: 0.3, gravity: 0, shape: 'note', upright: true, wobble: 1, colors: ['#ffffff', '#dfe7ff'] }); }
    }
  };
  /* PING: he goes up like a balloon, waving */
  Goat.lift = function () { this.fly = { t: 0, x: this.pos[0], z: this.pos[2] }; this.asleep = false; this.frozen = false; };
  Goat.float = function (dt) {
    var f = this.fly, a = this.a, p = this.pos;
    f.t += dt;
    this.belly = 1.15 + sin(f.t * 5) * 0.04;
    var k = PK.smooth(f.t / 1.4);
    p[0] = f.x + sin(f.t * 1.5) * 2.6 + k * 6; p[1] = Math.pow(f.t, 1.7) * 7.5; p[2] = f.z + f.t * 6.5;
    a.S.pos = p; a.pos = p; a.t += dt;
    Fauna.drive(a.A, a.S, p, 0.016, a.t, {});
    a.S.speed = 0; a.S.stride = 1.4; a.S.phase = (f.t * 1.2) % 1; a.S.gait = 'trot'; a.S.yaw = HOMEYAW + sin(f.t * 1.1) * 0.5; a.S.roll = sin(f.t * 2) * 0.18; a.S.pitch = -0.12; a.S.blink = f.t < 0.9 ? 1 : 0;
  };
  Goat.draw = function (g) {
    if (!this.visible) return;
    var a = this.a, A = a.A, S = a.S, D = this.D, R = global.Rigs, t = a.t;
    a.draw(g, 2);
    // the same frames the fauna drew him in, so that what he wears moves with him
    var lie = S.lie, F = R.frame([S.pos[0], S.pos[1], S.pos[2]], S.yaw, A.k), drop = (D.bodyY - D.body[1] * 0.55 - 0.05) * PK.smooth(lie);
    var B = R.child(F, [0, D.bodyY + S.bob - drop, 0], S.pitch, 0, S.roll + lie * 0.06), N = D.neck, H = D.head;
    var tilt = N.tilt + PK.smooth(S.graze) * 0.95 - S.alert * 0.45 - S.lie * 0.2 + (S.gait === 'walk' ? cos(S.phase * 4 * PI) * 0.05 * PK.clamp01(S.speed) : 0) - S.lookPitch * 0.4;
    var Nf = R.child(B, N.at, tilt, S.lookYaw * 0.55 + sin(t * 0.7 + S.seed) * 0.25 * PK.smooth(S.graze), 0);
    var down = PK.smooth(S.graze) * 0.95 + 0.25 - S.alert * 0.15 + S.lookPitch * -0.5, Hf = R.child(Nf, [0, N.len, 0], down - tilt, S.lookYaw * 0.45, 0);
    this.B = B; this.H = Hf; this.M = R.point(Hf, [0, -H.h * 0.2, H.len * 0.86]);
    var pen = g.pen, bw = D.body[0], bh = D.body[1], bl = D.body[2], leather = '#6b3d22';
    pen.blocks = false;
    // the belt: five holes, and a buckle that slips a hole at a time
    pen.part(B, 'box', [0, 0.02, 0.05], [bw * 1.09, bh * 1.03, 0.5], leather);
    var hole = Math.min(4, Math.floor(this.belly * 5)), bx = bw * 0.545 + 0.05;
    if (!this.fly) {
      pen.part(B, 'box', [bx, 0.05, 0.05], [0.14, 0.78, 0.72], FS.GOLD, { m: 'metal' }); pen.part(B, 'box', [bx + 0.04, 0.05, 0.05], [0.14, 0.42, 0.36], leather);
    }
    for (var i = hole; i < 4; i++) pen.part(B, 'box', [bx, 0.62 + (i - hole) * 0.3, 0.05], [0.12, 0.14, 0.14], '#2b1a10');
    if (hole > this.holes) { this.holes = hole; this.spark = 0.3; this.T.fx.sparks(R.point(B, [bx + 0.2, 0.05, 0.05]), '#ffd95e', 7, 0.7); this.T.sound.play('fs_notch'); }
    // and the bell he cannot help ringing
    pen.part(Nf, 'box', [0, N.len * 0.3, 0], [N.w * 1.12, 0.2, N.w * 1.2], '#c4281c'); pen.part(Nf, 'sph', [0, N.len * 0.08, N.w * 0.68], [0.42, 0.42, 0.42], '#ffc83d', { m: 'metal' });
    if (this.T.costume) this.T.costume(pen, { body: B, head: Hf, neck: Nf, w: bw, h: bh, l: bl, hw: H.w, hh: H.h, hl: H.len, belly: this.belly, t: t });
  };

  // ============================================================== the twins
  /* Hair, hats and faces for two, without a catalogue: parts in head units
     for hair, studs above the crown for a hat, the platform's face shapes. */
  var dressed = 0;
  FS.somebody = function (o) {
    var skin = o.skin || '#f5cd30', legs = o.legs || '#33415c', items = {}, id = 'fs' + (dressed++);
    var ink = '#1a1a1a', face = o.face || [{ k: 'ellipse', x: -0.17, y: -0.05, w: 0.1, h: 0.17, c: ink }, { k: 'ellipse', x: 0.17, y: -0.05, w: 0.1, h: 0.17, c: ink }, { k: 'arc', x: 0, y: 0.06, r: 0.17, a0: 0.08, a1: 0.42, w: 0.045, c: ink }];
    items.face = { item_id: o.faceId || 'fs_face_' + id, data: { shapes: face } };
    if (o.hair) items.hair = { item_id: id, data: { parts: o.hair } };
    if (o.hat) items.hat = { item_id: id, data: { parts: o.hat, hair: o.hatHair || 'show' } };
    if (o.back) items.back = { item_id: id, data: { parts: o.back } };
    if (o.shirt) items.shirt = { item_id: id, data: o.shirt };
    return new PK.Puppet({ user_id: 0, username: '', body_type: o.body || 'male', items: items,
                           colors: { head: skin, left_arm: o.sleeves || skin, right_arm: o.sleeves || skin, torso: o.top, hips: legs, left_leg: legs, right_leg: legs } }, { scale: o.scale || 2, seed: o.seed });
  };

  /* Somebody made of five parts: {body, head, arm, foot} are lists of parts
     (body stands on 0; head from the neck; an arm hangs from the shoulder; a
     foot under the body), o.neck, o.shoulder [x, y], o.hip x.  Moods are the
     same names as a Puppet's poses, played with squash, lean, turn and hop. */
  FS.Figure = function (g, o) {
    this.o = o; this.g = g; this.pf = {}; this.pos = [0, 0, 0]; this.yaw = 0; this.pitch = 0; this.roll = 0; this.scale = o.scale || 2; this.state = 'idle'; this.t = 0; this.beat = 0; this.seed = o.seed || Math.random() * 9;
    this.sq = new PK.Spring(1, 4.2, 0.3); this.over = null; this.v = { y: 0, lean: 0, turn: 0, tilt: 0, la: 0, ra: 0, lo: 0.3, ro: 0.3, nod: 0 }; this.alpha = 1; this.flash = 0; this.mood = null; this.moodT = 0; this.visible = true;
    var self = this;
    ['body', 'head', 'arm', 'armR', 'foot'].forEach(function (k) { if (o[k]) self.pf[k] = g.prefab(o[k]); });
    this.faces = o.faces || {};
    for (var f in this.faces) this.pf['face_' + f] = g.prefab(this.faces[f]);
  };
  var MOOD = {
    idle: function (v, t, a) { v.y = 0; v.tilt = sin(t * 1.6 + a.seed) * 0.05; v.lo = v.ro = 0.25 + sin(t * 2 + a.seed) * 0.05; },
    think: function (v, t) { v.nod = 0.16; v.tilt = 0.14 + sin(t * 1.2) * 0.04; v.ra = -2; v.ro = -0.2; },
    clap: function (v, t, a) { var s = Math.abs(sin(a.beat * PI)); v.la = v.ra = -1.5; v.lo = v.ro = -0.3 + s * 0.5; v.y = s * 0.25; },
    cheer: function (v, t, a) { var s = Math.abs(sin(t * 6 + a.seed)); v.la = v.ra = -2.8; v.lo = v.ro = 0.35; v.y = s * 0.7; v.tilt = sin(t * 6) * 0.1; },
    stomp: function (v, t) { var u = (t * 2) % 1; v.y = u < 0.5 ? sin(u * TAU) * 0.35 : 0; v.lo = v.ro = 0.6; v.nod = 0.14; v.lean = 0.08; },
    sad: function (v) { v.nod = 0.4; v.lean = 0.14; v.lo = v.ro = 0.06; },
    scared: function (v, t) { v.la = v.ra = -2.2; v.lo = v.ro = -0.1; v.tilt = sin(t * 36) * 0.02; v.lean = 0.12; },
    d_sway: function (v, t, a) { var s = sin(a.beat * PI); v.tilt = s * 0.22; v.turn = s * 0.12; v.lo = 0.5 + s * 0.4; v.ro = 0.5 - s * 0.4; v.y = Math.abs(s) * 0.12; },
    wave: function (v, t) { v.ra = -2.8; v.ro = 0.2 + sin(t * 12) * 0.35; },
    gulp: function (v, t) { v.nod = -0.25 + sin(t * 14) * 0.1; v.la = v.ra = -2.3; }
  };
  var Fig = FS.Figure.prototype;
  Fig.to = function (s) { if (s !== this.state) { this.state = s; this.t = 0; } return this; };
  Fig.play = function (s, sec) { this.over = { s: s, t: 0, d: sec || 1 }; return this; };
  Fig.squash = function (k) { this.sq.kick(k * 26); return this; };
  Fig.face = function (f, sec) { this.mood = f; this.moodT = sec === undefined ? 1e9 : sec; return this; };
  Fig.hold = function () { return this; };
  Fig.update = function (dt) {
    this.t += dt; this.sq.update(dt);
    if (this.moodT > 0 && (this.moodT -= dt) <= 0) this.mood = null;
    this.flash = Math.max(0, this.flash - dt * 4);
    var name = this.state, t = this.t, goal = { y: 0, lean: 0, turn: 0, tilt: 0, la: 0, ra: 0, lo: 0.25, ro: 0.25, nod: 0 }, k;
    if (this.over) { this.over.t += dt; if (this.over.t >= this.over.d) this.over = null; else { name = this.over.s; t = this.over.t; } }
    (MOOD[name] || MOOD.idle)(goal, t, this);
    for (k in goal) this.v[k] = PK.approach(this.v[k], goal[k], 16, dt);
    return this;
  };
  Fig.draw = function (g) {
    if (!this.visible) return;
    var v = this.v, o = this.o, q = PK.clamp(this.sq.v, 0.5, 1.6), w = 1 / Math.sqrt(q), s = this.scale, opt = { a: this.alpha, flash: this.flash, glow: o.glow || 0 };
    var root = X.mul(X.make(this.pos[0], this.pos[1] + v.y * s, this.pos[2], this.pitch, this.yaw + v.turn, this.roll, s), X.make(0, 0, 0, v.lean, 0, v.tilt, w, q, w));
    this.root = root;
    if (this.pf.foot) for (var i = -1; i < 2; i += 2) g.stampXf(this.pf.foot, X.mul(root, X.make(i * (o.hip || 0.5), Math.max(0, sin(this.t * 6) * 0) - v.y / q, 0, 0, 0, 0, 1)), opt);
    g.stampXf(this.pf.body, root, opt);
    var H = X.mul(root, X.make(0, o.neck, o.headZ || 0, v.nod, 0, v.tilt * 0.6, 1));
    this.Hd = H;
    g.stampXf(this.pf.head, H, opt);
    var f = this.pf['face_' + (this.mood || 'idle')] || this.pf.face_idle;
    if (f) g.stampXf(f, H, opt);
    if (this.pf.arm) {
      var S = o.shoulder || [1, 2];
      g.stampXf(this.pf.arm, X.mul(root, X.make(S[0], S[1], 0, v.la, 0, v.lo, 1)), opt);
      g.stampXf(this.pf.armR || this.pf.arm, X.mul(root, X.make(-S[0], S[1], 0, v.ra, 0, -v.ro, 1)), opt);
    }
  };
  Fig.head = function (up) { return X.point(this.Hd || X.make(this.pos[0], this.pos[1] + this.o.neck * this.scale, this.pos[2], 0, 0, 0, this.scale), 0, (this.o.crown || 1) + (up || 0), 0); };
  Fig.chest = function () { return [this.pos[0], this.pos[1] + this.o.neck * this.scale * 0.6, this.pos[2]]; };
  Fig.hand = function (side) { return [this.pos[0] + (side === 'L' ? 1 : -1) * (this.o.shoulder || [1])[0] * this.scale, this.pos[1] + this.o.neck * this.scale * 0.5, this.pos[2] + 1]; };
  Fig.free = function () {};

  /* The two of them.  ``o``: [left, right] actors.  Peace is how they stand. */
  FS.Pair = function (T, two) {
    this.T = T; this.two = two; this.level = 0; this.react_ = null; this.breath = 0; this.hug = 0; this.t = 0;
    this.yaw = [0, 0]; this.hop = [0, 0]; this.vy = [0, 0]; this.x = [0, 0]; this.off = [0, 0, 0];
    this.away = 2.6;
    var self = this;
    two.forEach(function (a, i) { self.yaw[i] = (i ? 1 : -1) * -2.6; a.scale = a.scale || 2; });
  };
  var Pair = FS.Pair.prototype;
  Pair.spot = function (i) {
    var s = i ? 1 : -1;
    if (this.T.pairSpot) return this.T.pairSpot(i);
    return this.T.wide ? [s * 18.6, 6, -7] : [s * 7.2, 28.4, -9.4];
  };
  Pair.peace = function (n) {
    if (n === this.level) return;
    var up = n > this.level;
    this.level = n;
    if (up) this.jump(0, 5), this.jump(1, 6);
  };
  Pair.jump = function (i, v) { this.vy[i] = v; };
  /* kind: 'wide' (side has more), 'close' (both hold their breath), 'perfect',
     'even', 'fair', 'thump' */
  Pair.react = function (kind, side, sec) {
    var L = this.two, me = this;
    this.react_ = { kind: kind, side: side, t: 0, d: sec || 1.1 };
    if (kind === 'wide') {
      L[side].play('cheer', 1.0, true).face('cheeky', 1.3); L[1 - side].play('stomp', 1.0, true).face('sad', 1.3); this.jump(side, 8);
    } else if (kind === 'fair') { L.forEach(function (a, i) { a.face('happy', 1.0); me.jump(i, 5); a.play('clap', 0.7); }); }
    else if (kind === 'near') { L.forEach(function (a) { a.play('shrug', 0.8); }); }
    else if (kind === 'perfect' || kind === 'even') { L.forEach(function (a) { a.face(kind === 'even' ? 'star' : 'love', 1.7); }); this.hugT = kind === 'even' ? 1.9 : 1.2; }
  };
  Pair.hold = function (on) { if (on && !this.breath) this.two.forEach(function (a) { a.face('shock', 9); }); if (!on && this.breath) this.two.forEach(function (a) { a.face(null); }); this.breath = on ? 1 : 0; };
  Pair.update = function (dt) {
    var T = this.T, self = this, wide = T.wide, n = this.level;
    this.t += dt;
    if (this.react_ && (this.react_.t += dt) > this.react_.d) this.react_ = null;
    this.hugT = Math.max(0, (this.hugT || 0) - dt);
    this.hug = PK.approach(this.hug, this.hugT > 0 ? 1 : 0, this.hugT > 0 ? 9 : 5, dt);
    this.two.forEach(function (a, i) {
      var s = i ? 1 : -1, home = self.spot(i), r = self.react_, yaw, pose;
      // left faces out to the left when they are not speaking, right to the right
      if (n === 0) { yaw = s * self.away; pose = 'think'; }
      else if (n === 1) { yaw = s * 1.25 + sin(self.t * 1.1 + i) * 0.35; pose = 'idle'; }
      else if (n === 2) { yaw = -s * 0.18; pose = 'idle'; }
      else if (n === 3) { yaw = -s * 0.75; pose = 'clap'; }
      else { yaw = -s * 0.35; pose = 'd_sway'; }
      if (self.breath || r) yaw = -s * (self.breath ? 0.5 : 0.18);
      if (self.breath) pose = 'scared';
      if (self.hug > 0.1) { yaw = -s * 1.35; pose = 'cheer'; }
      a.to(pose);
      self.yaw[i] = PK.approachAngle(self.yaw[i], yaw, 11, dt);
      self.vy[i] -= 40 * dt; self.hop[i] += self.vy[i] * dt;
      if (self.hop[i] <= 0) { if (self.vy[i] < -4) a.squash(-0.18); self.hop[i] = 0; self.vy[i] = 0; }
      if (n >= 2 && !self.breath && !r && self.hop[i] === 0) self.hop[i] = 0;
      var near = wide ? 0 : self.hug * 4.3 + (n === 4 ? 2.2 : 0) + (n === 3 ? 0.8 : 0);
      self.x[i] = PK.approach(self.x[i], near, 9, dt);
      a.pos[0] = home[0] - s * self.x[i]; a.pos[1] = home[1] + self.hop[i]; a.pos[2] = home[2] + self.breath * 1.2;
      a.yaw = self.yaw[i]; a.beat = T.beat; a.speed = 0;
      if (a.pitch !== undefined) a.pitch = PK.approach(a.pitch || 0, self.breath ? 0.16 : 0, 8, dt);
      a.update(dt);
    });
  };
  Pair.draw = function (g) { this.two[0].draw(g, { plain: 1 }); this.two[1].draw(g, { plain: 1 }); };

  // ========================================================= you, on the wheel
  /* Every cutter is a round thing about 2.6 across, facing the camera, made
     of parts with its middle at the origin. */
  FS.CUTTERS = {
    wheel: { name: 'Pizza wheel', parts: [
      { t: 'cyl', p: [0, 0, 0], s: [2.7, 0.26, 2.7], c: '#d5dbe6', m: 'metal', r: [PI / 2, 0, 0] }, { t: 'cyl', p: [0, 0, 0.1], s: [2.1, 0.2, 2.1], c: '#eef2f8', m: 'metal', r: [PI / 2, 0, 0] },
      { t: 'cyl', p: [0, 0, 0.2], s: [0.9, 0.3, 0.9], c: '#d8352a', r: [PI / 2, 0, 0] }, { t: 'box', p: [0.72, 0, 0.17], s: [0.16, 0.16, 0.2], c: '#8e97a8' },
      { t: 'box', p: [-0.72, 0, 0.17], s: [0.16, 0.16, 0.2], c: '#8e97a8' }, { t: 'box', p: [0, 0.72, 0.17], s: [0.16, 0.16, 0.2], c: '#8e97a8' }, { t: 'box', p: [0, -0.72, 0.17], s: [0.16, 0.16, 0.2], c: '#8e97a8' }] }
  };
  var RAIL = [9, 2.4, 6.6];
  FS.Rider = function (T, cutter) {
    this.T = T; this.me = T.ctx.hero({ scale: 1 }); this.pet = T.ctx.pet();
    this.wheel = T.g.prefab((FS.CUTTERS[cutter] || FS.CUTTERS.wheel).parts);
    this.state = 'wait'; this.t = 0; this.p = [RAIL[0], RAIL[1] + 1.3, RAIL[2]]; this.from = this.p.slice(); this.spin = 0; this.size = 1; this.trick = null; this.at = null; this.roll = 0; this.dir = 1; this.vx = 0;
    this.me.to('surf');
    if (this.pet) { this.pet.pos = [6.4, 0, 9.2]; this.pet.yaw = 0.2; }
    this.lean = 0;
  };
  var Rider = FS.Rider.prototype;
  Rider.wait = function () { if (this.state === 'wait') return; this.state = 'back'; this.t = 0; this.from = this.p.slice(); };
  /* whizz to a pin: a point in the world, and which side of it to stand */
  Rider.pin = function (p) {
    this.state = 'fly'; this.t = 0; this.from = this.p.slice(); this.goal = p; this.me.to('ready'); this.me.squash(0.16);
  };
  Rider.dash = function (a, b, sec) { this.state = 'dash'; this.t = 0; this.a = a; this.b = b; this.sec = sec; this.me.to('surf', 0.03); this.dir = b[0] >= a[0] ? 1 : -1; };
  Rider.show = function (kind) { this.trick = { kind: kind, t: 0 }; };
  Rider.update = function (dt) {
    var T = this.T, me = this.me, p = this.p, i, k;
    this.t += dt;
    if (this.state === 'fly') {
      k = E.outQuart(PK.clamp01(this.t / 0.14));
      for (i = 0; i < 3; i++) p[i] = PK.lerp(this.from[i], this.goal[i], k);
      this.spin += dt * 26 * (1 - k); this.lean = PK.lerp(-0.5 * (this.goal[0] > this.from[0] ? 1 : -1), 0, k);
      if (this.t >= 0.14) { this.state = 'pin'; me.squash(-0.22); T.fx.puff([p[0], p[1], p[2] + 0.4], '#fff6e4', 5, 0.7); }
    } else if (this.state === 'pin') {
      for (i = 0; i < 3; i++) p[i] = this.goal[i];
      this.spin += dt * 1.5;
    } else if (this.state === 'dash') {
      k = PK.clamp01(this.t / this.sec); k = k * k * (2.2 - 1.2 * k);
      for (i = 0; i < 3; i++) p[i] = PK.lerp(this.a[i], this.b[i], k);
      this.spin -= dt * 60 * this.dir; this.lean = -0.42 * this.dir;
      if (this.t >= this.sec) { this.state = 'out'; this.t = 0; this.from = p.slice(); this.v = [(this.b[0] - this.a[0]) / this.sec * 0.10, (this.b[1] - this.a[1]) / this.sec * 0.05 + 11, 16]; me.to('jump'); }
    } else if (this.state === 'out') {
      // off the end of the string and round to the rail in one long hop
      k = PK.clamp01(this.t / 0.62);
      var u = 1 - k;
      p[0] = PK.lerp(this.from[0] + this.v[0] * this.t, RAIL[0], PK.smooth(k)); p[2] = PK.lerp(this.from[2], RAIL[2], k) + sin(k * PI) * 7;
      p[1] = PK.lerp(this.from[1], RAIL[1] + 1.3, k * k) + sin(k * PI) * 4 * u;
      this.spin -= dt * 14 * this.dir; this.lean *= Math.exp(-6 * dt);
      if (this.t > 0.1 && me.state !== 'flip' && this.trick) { me.flipTime = 0.5; me.to(this.trick.kind === 'even' ? 'twirl' : 'flip'); }
      if (k >= 1) { this.state = 'wait'; this.t = 0; this.trick = null; me.to('land', 0); me.squash(-0.25); T.sound.play('fs_roll'); T.fx.dust([p[0], RAIL[1], p[2]]); }
    } else if (this.state === 'back') {
      k = PK.smooth(this.t / 0.35);
      for (i = 0; i < 3; i++) p[i] = PK.lerp(this.from[i], [RAIL[0], RAIL[1] + 1.3, RAIL[2]][i], k);
      p[1] += sin(k * PI) * 2; this.lean *= Math.exp(-8 * dt);
      if (this.t >= 0.35) { this.state = 'wait'; this.t = 0; me.to('surf'); }
    } else {
      // rolling up and down the rail, waiting, the way people do
      if (this.t > 0.25 && me.state !== 'surf' && !me.over) me.to('surf');
      var x = 8.6 + sin(T.time * 0.9) * 2.1, was = p[0];
      p[0] = PK.approach(p[0], x, 5, dt); p[1] = RAIL[1] + 1.3; p[2] = RAIL[2];
      this.vx = (p[0] - was) / Math.max(dt, 1e-3); this.spin -= this.vx * dt / 1.35; this.lean = PK.approach(this.lean, -this.vx * 0.05, 8, dt);
    }
    me.pos[0] = p[0]; me.pos[1] = p[1] + 1.32; me.pos[2] = p[2];
    me.roll = this.lean; me.yaw = PK.approachAngle(me.yaw, this.state === 'dash' ? this.dir * 0.9 : 0.12, 14, dt); me.beat = T.beat;
    me.update(dt);
    if (this.pet) { var q = this.pet; q.speed = 0; q.update(dt); }
  };
  Rider.draw = function (g) {
    var p = this.p;
    g.stampXf(this.wheel, X.make(p[0], p[1], p[2], -0.10, 0, this.spin, 1), null);
    this.me.draw(g);
    if (this.pet && !this.T.noPet) this.pet.draw(g);
  };
})(typeof window !== 'undefined' ? window : globalThis);
