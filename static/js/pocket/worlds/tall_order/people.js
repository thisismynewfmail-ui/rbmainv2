/* TALL ORDER -- everybody: the waiter (you), the guests whose heads follow the
   top of the stack, the chef who throws, and Frank, a sausage dog who is one
   sausage longer in every restaurant.

     TO.Waiter(w)                   the player, hands up under a tray
     TO.Guest(w, puppet, o)         somebody at a table: {s, z, yaw, sit}
     TO.dress(kind, o)              mannequins in costume: chef, porter, ...
     TO.Frank(w, o)                 {len} studs of dog  */
(function (global) {
  'use strict';
  var PK = global.PK, TO = PK.TO, X = PK.xf, TAU = Math.PI * 2, PI = Math.PI;
  var sin = Math.sin, cos = Math.cos, abs = Math.abs, max = Math.max, min = Math.min;
  var clamp = PK.clamp, lerp = PK.lerp, shade = PK.color.shade;

  // ================================================================ carrying
  /* The one pose of the game.  a.carry: two (0 one hand up like a waiter in a
     film .. 1 both, and meaning it), load (0..1), lean (the stack's), sway
     (-1..1, how fast sideways, + to the right of the screen), strain (0..1),
     air (0..1 through a hop, or -1), slow (0..1 plodding). */
  PK.POSES.to_carry = function (p, t, a) {
    var c = a.carry || {}, k = c.two || 0, load = c.load || 0, s = sin(a.phase), q = cos(a.phase), side = c.sway || 0, str = c.strain || 0, lean = c.lean || 0;
    var shiver = str > 0.35 ? sin(t * 47) * 0.05 * (str - 0.35) : 0, stride = 0.62 - 0.12 * k * load;
    // legs: walking, and stepping across when the feet go sideways
    p.ll = s * stride; p.rl = -s * stride;
    p.llo = max(0, -side) * 0.55 * abs(q) + abs(side) * 0.16 + load * 0.05; p.rlo = max(0, side) * 0.55 * abs(q) + abs(side) * 0.16 + load * 0.05;
    p.y = abs(s) * -0.06 + 0.06; p.sq = 1 - 0.035 * load - 0.10 * PK.smoothstep(0.4, 0.9, str) + abs(q) * 0.012 * load;
    p.hipX = -side * 0.22; p.hipR = -side * 0.10 + s * 0.04; p.hipT = s * 0.08;
    p.twist = -s * 0.06 * (1 - k * 0.6); p.lean = lerp(-0.07, 0.02 + load * 0.05, k) + abs(side) * 0.04;
    p.side = lean * 0.25 + side * 0.10 + lerp(-0.13, 0, k);
    // arms: straight up under the tray; the spare one behind the back
    p.ra = -PI + lerp(0.16, 0.06, k) + shiver; p.ro = lerp(-0.10, 0.10, k) - p.side * 0.4;
    p.la = lerp(0.62 + s * 0.05, -PI + 0.06 - shiver, k); p.lo = lerp(-0.42, 0.10 + p.side * 0.4, k); p.lt = lerp(0.6, 0, k);
    // eyes on the top, and round to the side it is going
    p.nod = lerp(-0.20, -0.34 - load * 0.12, k); p.turn = -clamp(lean * 1.7, -0.62, 0.62); p.tilt = clamp(lean * 0.9, -0.3, 0.3);
    if (c.air >= 0) {                                 // HUP: knees up, everything stretched
      var u = sin(c.air * PI);
      p.sq = 1 + 0.10 * u; p.ll = lerp(p.ll, -1.05, u); p.rl = lerp(p.rl, 0.55, u); p.llo = p.rlo = 0.12 * u; p.nod -= 0.16 * u; p.y = 0;
    }
  };
  /* after it has all gone: hands on head */
  PK.POSES.to_oh_no = function (p, t, a) {
    var u = min(1, t / 0.12), s = sin(a.phase);
    p.la = p.ra = -2.45 * u; p.lo = p.ro = -0.30 * u; p.nod = -0.30 + sin(t * 17) * 0.06; p.sq = 0.93; p.ll = s * 0.5; p.rl = -s * 0.5; p.lean = -0.10; p.turn = sin(t * 7) * 0.35;
  };
  /* a bow from the waist, tray hand out: how a shift ends */
  PK.POSES.to_bow = function (p, t) {
    var u = PK.ease.inOutSine(clamp(t / 0.45, 0, 1)) * (1 - PK.ease.inOutSine(clamp((t - 1.3) / 0.5, 0, 1)));
    p.lean = 1.05 * u; p.nod = 0.35 * u; p.ra = -1.2 * u; p.ro = -0.55 * u; p.la = 0.75 * u; p.lo = 0.45 * u; p.ll = 0.12 * u; p.rl = -0.12 * u;
  };
  /* washing up: elbow deep, scrubbing */
  PK.POSES.to_scrub = function (p, t) {
    var s = sin(t * 9), c = cos(t * 9);
    p.la = -1.05 + s * 0.16; p.ra = -1.2 - s * 0.22; p.lo = -0.15 + c * 0.08; p.ro = -0.20 - c * 0.10; p.lean = 0.24; p.nod = 0.22; p.side = s * 0.03; p.sq = 0.985 + abs(s) * 0.015;
  };

  // ================================================================== waiter
  function Waiter(w) {
    this.w = w; this.a = w.ctx.hero(); this.a.carry = { two: 0, load: 0, lean: 0, sway: 0, strain: 0, air: -1 };
    this.a.to('to_carry', 0); this.two = 0; this.sway = 0; this.tray = [0, 6.3, 0]; this.step = 0; this.oops = 0; this.shuffle = 0; this.lift = 0; this.mood = '';
  }
  var W = Waiter.prototype;
  W.update = function (dt) {
    var S = this.w.S, a = this.a, c = a.carry, n = S.n, down = S.down > 0;
    this.two = PK.approach(this.two, n > 9 ? 1 : 0, 9, dt);
    this.sway = PK.approach(this.sway, clamp(S.vs / 13, -1, 1), 16, dt);
    c.two = this.two; c.load = clamp(n / 44, 0, 1); c.lean = S.lean(); c.sway = this.sway; c.strain = PK.approach(c.strain, S.deep, 12, dt);
    c.air = S.air > 0 ? 1 - S.air / S.airD : -1;
    this.lift = S.air > 0 ? sin(PI * (1 - S.air / S.airD)) * 1.25 * min(1, S.airD * S.airD / 0.2) : 0;
    a.speed = S.v * 1.35 + abs(S.vs) * 1.1;
    if (this.oops > 0) { this.oops -= dt; a.to('to_oh_no', 0.06); } else a.to('to_carry', down ? 0.2 : 0.1);
    if (this.star > 0) { this.star -= dt; a.face('star', 0.1); } else if (this.oops > 0) a.face('shock', 0.1); else if (S.deep > 0.65) a.face('shock', 0.1); else if (S.deep > 0.4) a.face('grit', 0.1);
    a.yaw = PK.approach(a.yaw, -this.sway * 0.30, 14, dt);
    a.update(dt);
    var ground = this.w.floorAt(-S.s, S.z), hl, hr, k = this.two;
    a.pos[0] = -S.s; a.pos[1] = ground + this.lift; a.pos[2] = S.z;
    // the tray is where the rules say; the body finds its way underneath it
    a.solve(); hl = a.hand('L'); hr = a.hand('R');
    a.pos[0] += -S.s - lerp(hr[0], (hl[0] + hr[0]) / 2, k); a.pos[2] += S.z - lerp(hr[2], (hl[2] + hr[2]) / 2, k);
    this.tray[0] = -S.s; this.tray[1] = lerp(hr[1], (hl[1] + hr[1]) / 2, k) + 0.33; this.tray[2] = S.z;
    // shoes: one sound a step, and quick little ones when sliding
    var beat = Math.floor(a.phase / PI);
    if (beat !== this.step) { this.step = beat; if (S.air <= 0) this.w.footfall(abs(this.sway)); }
  };
  W.draw = function (g) { this.a.draw(g); };
  TO.Waiter = Waiter;

  // ================================================================= costume
  /* parts to wear, from the kit: authored on a head, k its size */
  function wear(name, y, k, o) {
    var b = PK.kit(3);
    b.put(name, 0, y, (o && o.z) || 0, { k: k, yaw: 0, col: o && o.col, kind: o && o.kind });
    return b.parts;
  }
  TO.wear = wear;
  var SKINS = ['#f5cd30', '#e8b98a', '#8d5a3a', '#c98a5a', '#f0d5b8', '#d9a066'];
  TO.SKINS = SKINS;
  /* the staff.  o: skin, top, legs, hat (parts), scale */
  TO.dress = function (kind, o) {
    o = o || {};
    var a;
    if (kind === 'chef') a = PK.mannequin({ skin: o.skin || '#e8b98a', top: '#ffffff', legs: '#3a4152', hat: wear('chefHat', 1.02, 0.62), scale: o.scale });
    else if (kind === 'porter') a = PK.mannequin({ skin: o.skin || '#c98a5a', top: o.top || '#d8392f', legs: '#23262e', hat: o.hat, scale: o.scale });
    else if (kind === 'critic') a = PK.mannequin({ skin: '#f0d5b8', top: '#3a3f58', legs: '#2a2e40', hat: wear('hat', 0.98, 0.42, { kind: 'bowler' }), scale: o.scale });
    else a = PK.mannequin(o);
    a.role = kind;
    return a;
  };

  // ================================================================== guests
  /* Somebody at a table.  Everybody's head turns to follow the top of the
     stack; they lean away as it leans over them, and enjoy themselves. */
  function Guest(w, a, o) {
    this.w = w; this.a = a; this.o = o || {}; this.a.pos = [-(o.s || 0), o.y || 0, o.z || 0]; this.a.yaw = o.yaw || 0;
    this.rest = o.sit === false ? 'idle' : 'sit'; this.a.to(o.pose || this.rest, 0); this.hats = []; this.want = 0; this.mood = ''; this.t = Math.random() * 9; this.turn = 0; this.nod = 0; this.busy = 0; this.away = 0;
    a.update(Math.random());
  }
  var G = Guest.prototype;
  G.act = function (pose, sec, face) { this.busy = sec; this.a.to(pose, 0.1); if (face) this.a.face(face, sec); };
  G.crown = function () { return this.a.pos[1] + (this.rest === 'sit' ? 3.9 : 5.45) * this.a.scale + this.hats.length * 0.28; };
  G.update = function (dt) {
    var a = this.a, S = this.w.S, top = this.w.tower.top, dz = a.pos[2] - S.z;
    if (dz < -16 || dz > 75) return;
    this.t += dt;
    if (this.busy > 0) { this.busy -= dt; if (this.busy <= 0) a.to(this.pose || this.rest, 0.2); }
    // the top of it hangs over me
    var x = top[0] - a.pos[0], y = top[1] - (a.pos[1] + 4.2), z = top[2] - a.pos[2], far = Math.hypot(x, z), near = S.down <= 0 && S.deep > 0.62 && far < 9 && PK.sign(S.lean()) === -PK.sign(a.pos[0]);
    if (near && this.busy <= 0.1) { this.act('scared', 0.35, 'shock'); }
    a.beat = this.w.ctx.sound.beat || this.t * 2;
    a.update(dt);
    if (this.o.watch === false) return;
    this.turn = PK.approach(this.turn, clamp(PK.wrapAngle(Math.atan2(x, z) - a.yaw), -1.15, 1.15), 9, dt);
    this.nod = PK.approach(this.nod, clamp(-Math.atan2(y, max(2, far)) * 0.75, -0.8, 0.3), 9, dt);
    if (this.busy <= 0) { a.out.turn = this.turn; a.out.nod = this.nod; a.out.twist += this.turn * 0.25; }
    this.away = PK.approach(this.away, near ? 1 : 0, 9, dt); a.out.lean -= this.away * 0.25;
  };
  G.draw = function (g, far) {
    this.a.draw(g, { far: far, plain: 1 });
    for (var i = 0; i < this.hats.length; i++) {
      var q = this.hats[i], m = X.mul(this.a.M.head, X.make(q.x, 1.42 + i * 0.28, 0, q.rx, 0, q.rz, 1));
      this.w.tower.one2(g, q.id, m);
    }
  };
  G.wear = function (id) { this.hats.push({ id: id, x: (Math.random() - 0.5) * 0.3, rx: (Math.random() - 0.5) * 0.3, rz: (Math.random() - 0.5) * 0.4 }); this.a.squash(-0.35); this.act('gulp', 0.5, 'shock'); };
  TO.Guest = Guest;
  TO.Tower.prototype.one2 = function (g, id, m) { var it = this.w.scene.single; if (it) it(g, id, [m[3], m[7], m[11]], X.euler(m), 1, null); else g.stampXf(this.prefab(id), m, null); };

  // =================================================================== Frank
  /* Nine studs of sausage dog, and one sausage more in every restaurant after
     the first.  He is made of segments strung along a line, so that he can lie
     across a carpet, trot, stretch, and be in two rooms at once.
       f.place(fn)      fn(u, out): where he is at u studs from the nose:
                        out = [x, y, z, heading]
       f.walk           how fast his feet are going; f.sleep 0..1; f.yawn  */
  function Frank(w, o) {
    o = o || {};
    this.w = w; this.len = o.len || w.frankLen || 9; this.n = Math.round(this.len / 1.1); this.walk = 0; this.ph = 0; this.sleep = 0; this.yawn = 0; this.t = Math.random() * 9; this.lift = 0; this.load = null; this.bark = 0; this.coat = o.coat || null;
    if (!Frank.pf || Frank.g !== w.g) this.make(w.g);
  }
  var F = Frank.prototype, FUR = '#b5652c', DARKFUR = '#8a4820', TAN = '#e2a25e';
  F.make = function (g) {
    Frank.g = g;
    Frank.pf = {
      body: g.prefab([{ t: 'pk_plump', p: [0, 0, 0], s: [1.34, 1.22, 1.36], c: FUR }, { t: 'pk_plump', p: [0, -0.32, 0], s: [1.12, 0.72, 1.3], c: TAN }]),
      ring: g.prefab([{ t: 'pk_plump', p: [0, 0.02, 0], s: [1.38, 1.24, 0.62], c: DARKFUR }]),
      collar: g.prefab([{ t: 'pk_plump', p: [0, 0.06, 0], s: [1.30, 1.18, 0.36], c: '#e0342c' }, { t: 'pk_ball', p: [0, -0.52, 0.22], s: [0.34, 0.34, 0.2], c: '#ffd23a', m: 'metal' }]),
      leg: g.prefab([{ t: 'pk_soft', p: [0, -0.28, 0], s: [0.36, 0.62, 0.38], c: FUR }, { t: 'pk_soft', p: [0, -0.56, 0.10], s: [0.42, 0.22, 0.56], c: TAN }]),
      head: g.prefab([{ t: 'pk_plump', p: [0, 0.10, 0.10], s: [1.24, 1.12, 1.26], c: FUR }, { t: 'pk_plump', p: [0, -0.16, 0.92], s: [0.78, 0.60, 1.10], c: TAN }, { t: 'pk_ball', p: [0, 0.06, 1.46], s: [0.38, 0.32, 0.30], c: '#241a18' }]),
      ear: g.prefab([{ t: 'pk_plump', p: [0, -0.46, 0], s: [0.22, 1.10, 0.74], c: DARKFUR }]),
      eye: g.prefab([{ t: 'pk_ball', p: [0, 0, 0], s: [0.24, 0.32, 0.16], c: '#1c1412' }, { t: 'pk_bead', p: [0.04, 0.08, 0.07], s: [0.09, 0.10, 0.06], c: '#ffffff', glow: 0.8 }]),
      shut: g.prefab([{ t: 'arch', p: [0, 0, 0], s: [0.34, 0.18, 0.2], c: '#1c1412', r: [0, 0, PI] }]),
      jaw: g.prefab([{ t: 'pk_plump', p: [0, 0, 0.42], s: [0.62, 0.20, 0.92], c: TAN }, { t: 'pk_plump', p: [0, 0.09, 0.46], s: [0.40, 0.08, 0.72], c: '#ff7f8f' }]),
      tail: g.prefab([{ t: 'pk_pill', p: [0, 0.46, 0], s: [0.26, 1.10, 0.26], c: DARKFUR }])
    };
  };
  F.update = function (dt) { this.t += dt; this.ph += this.walk * dt * 1.9; this.yawn = max(0, this.yawn - dt * 0.7); this.bark = max(0, this.bark - dt * 3); };
  var at = [0, 0, 0, 0], at2 = [0, 0, 0, 0];
  F.draw = function (g, place) {
    var pf = Frank.pf, i, n = this.n, t = this.t, k = this.walk > 0.3 ? 1 : 0, coat = this.coat, y0 = this.sleep ? 0.60 : 0.98;
    for (i = 0; i < n; i++) {
      place(1.5 + i * 1.1, at);
      if (!g.sees(at[0], at[1] + 1, at[2], 2)) continue;
      var breathe = this.sleep ? 1 + sin(t * 1.9 - i * 0.55) * 0.07 : 1, wag = k ? sin(this.ph * 2 - i * 0.7) * 0.06 : 0, y = at[1] + y0 + (k ? abs(sin(this.ph - i * 0.5)) * 0.09 : 0);
      g.stampXf(i === 0 ? pf.collar : pf.body, X.make(at[0], y, at[2], 0, at[3] + wag, 0, 1, breathe, 1), null);
      if (i === 0) g.stampXf(pf.body, X.make(at[0] - sin(at[3]) * 0.55, y, at[2] - cos(at[3]) * 0.55, 0, at[3], 0, 1, breathe, 1), null);
      else if (i % 2 === 0 && i < n - 1) g.stampXf(pf.ring, X.make(at[0], y, at[2], 0, at[3] + wag, 0, 1, breathe, 1), null);
      if (coat && i > 0) coat(g, i, n, at, y);
      if (i === 1 || i === n - 2 || (n > 13 && i % 6 === 0 && i < n - 3)) this.legs(g, y, i);
    }
    place(0.35, at); this.head(g, at, y0);
    place(1.5 + (n - 1) * 1.1 + 0.6, at);
    g.stampXf(pf.tail, X.make(at[0], at[1] + y0 + 0.25, at[2], -0.7, at[3], this.sleep ? 1.2 : sin(t * (k ? 16 : 9)) * 0.5, 1), null);
  };
  F.legs = function (g, y, i) {
    var s = sin(this.ph * 1.6 + i), c = cos(at[3]), z = sin(at[3]), q, sw;
    for (q = -1; q < 2; q += 2) {
      sw = this.sleep ? 1.35 * (i > 2 ? 1 : -1) : s * q * 0.8 * (this.walk > 0.3 ? 1 : 0);
      g.stampXf(Frank.pf.leg, X.make(at[0] + c * q * 0.46, y - 0.34, at[2] - z * q * 0.46, sw, at[3], 0, 1), null);
    }
  };
  F.head = function (g, at, y0) {
    var pf = Frank.pf, t = this.t, yawn = sin(PK.clamp01(this.yawn) * PI), y = at[1] + y0 + (this.sleep ? -0.05 + sin(t * 1.9) * 0.04 : 0.62) + yawn * 0.5, nod = this.sleep ? 0.05 : sin(this.ph * 1.6) * 0.08 - 0.05;
    var m = X.make(at[0], y, at[2], nod - yawn * 0.7 - this.bark * 0.35, at[3] + (this.look || 0), 0, 1.06), i, flap = this.sleep ? 0.15 : 0.22 + abs(sin(this.ph * 1.6)) * 0.35 * (this.walk > 0.3 ? 1 : 0);
    g.stampXf(pf.head, m, null);
    for (i = -1; i < 2; i += 2) {
      g.stampXf(pf.ear, X.mul(m, X.make(i * 0.66, 0.44, -0.05, 0, 0, i * flap, 1)), null);
      g.stampXf(this.sleep && !yawn ? pf.shut : pf.eye, X.mul(m, X.make(i * 0.30, 0.34, 0.70, 0, 0, 0, 1)), null);
    }
    var open = max(yawn * 0.75, this.bark * 0.5);
    g.stampXf(pf.jaw, X.mul(m, X.make(0, -0.40, 0.42, open + 0.04, 0, 0, 1)), null);
  };
  TO.Frank = Frank;
  /* a straight line for him to lie on: the nose at [x, z], facing yaw */
  TO.lie = function (x, y, z, yaw) { var c = cos(yaw), s = sin(yaw); return function (u, o) { o[0] = x - s * u; o[1] = y; o[2] = z - c * u; o[3] = yaw; }; };
  void at2; void TAU; void shade;
})(typeof window !== 'undefined' ? window : globalThis);
