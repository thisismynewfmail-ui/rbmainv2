/* LOUD! -- the troupe: you and your drums, and everybody you have drummed out
   of bed marching up the hill behind you.

   You stand at the origin and face the camera, as in a mirror: the arm on the
   left of the picture is the player's left thumb.  Each arm and its mallet is
   a two-bone reach for the drum it wants, so a hit looks like a hit, and
   between hits a mallet lifts over the drum that will be wanted next.

     T.strike(pad, q)     a thumb has landed: arm, skin, ring (q 0..3, or -1
                          for a drum hit with nothing on it)
     T.boom(q)            both of them on the big one
     T.join(who, from)    somebody runs out of a door to join the parade
     T.fling(v)           everybody off the ground (v 9 is a good hop)
     T.level(n)           the rig unfolds another instrument, the dance changes
     T.head(i)            where the i-th marcher's head is                     */
(function (global) {
  'use strict';
  var PK = global.PK, L = PK.LOUD = PK.LOUD || {}, X = PK.xf, P = PK.POSES;
  var PI = Math.PI, TAU = PI * 2, sin = Math.sin, cos = Math.cos, abs = Math.abs;

  L.PADS = ['#2d7ff9', '#19c8d8', '#ff9a2e', '#ff3b4e'];
  L.HIT = 1.2; L.TOP = 2.4;                     // where a thing meets the drum
  L.CROWD = 26;                                 // how many marchers are drawn

  // ================================================================= poses
  P.loud_play = function (p, t, a) {
    var s = sin(a.beat * PI), tread = a.tread;
    p.la = a.al[0]; p.lo = a.al[1]; p.ra = a.ar[0]; p.ro = a.ar[1];
    p.ll = -Math.max(0, s) * 0.8 * tread; p.rl = -Math.max(0, -s) * 0.8 * tread;
    p.y = abs(s) * 0.12 * tread + a.lift; p.hipR = s * 0.05; p.side = a.sway; p.twist = -a.sway * 0.6;
    p.nod = -0.36 + cos(a.beat * TAU) * 0.09 + a.look; p.turn = a.sway * -0.9; p.tilt = s * 0.05;
  };
  /* on the spot, a boot to a beat, arms swinging */
  P.loud_step = function (p, t, a) {
    var s = sin(a.beat * PI);
    p.ll = -Math.max(0, s) * 0.95; p.rl = -Math.max(0, -s) * 0.95; p.la = s * 0.75; p.ra = -s * 0.75; p.lo = p.ro = 0.12;
    p.y = abs(s) * 0.16; p.nod = -0.2 + cos(a.beat * TAU) * 0.08; p.hipR = s * 0.05;
  };
  P.loud_hop = function (p, t, a) {
    var s = abs(sin(a.beat * PI)), w = sin(a.beat * PI);
    p.y = s * 0.7; p.la = p.ra = -2.75; p.lo = 0.3 + w * 0.25; p.ro = 0.3 - w * 0.25; p.ll = -s * 0.4; p.rl = -s * 0.25; p.sq = 0.92 + s * 0.1; p.nod = -0.25; p.side = w * 0.1;
  };
  /* what the crowd does at each level */
  var MOVES = ['loud_step', 'd_sway', 'd_disco', 'd_shimmy', 'd_bounce', 'loud_hop'];
  PK.FACES.loud_wince = [{ k: 'line', x1: -0.25, y1: -0.13, x2: -0.1, y2: -0.05, w: 0.045 }, { k: 'line', x1: -0.1, y1: -0.05, x2: -0.25, y2: 0.02, w: 0.045 },
    { k: 'ellipse', x: 0.17, y: -0.05, w: 0.1, h: 0.15 }, { k: 'line', x1: -0.12, y1: 0.2, x2: 0.12, y2: 0.16, w: 0.045 }];
  PK.FACES.loud_grin = [{ k: 'ellipse', x: -0.17, y: -0.06, w: 0.11, h: 0.17 }, { k: 'ellipse', x: 0.17, y: -0.06, w: 0.11, h: 0.17 },
    { k: 'ellipse', c: '#ffffff', x: -0.15, y: -0.1, w: 0.04, h: 0.05 }, { k: 'ellipse', c: '#ffffff', x: 0.19, y: -0.1, w: 0.04, h: 0.05 },
    { k: 'poly', c: '#7a1f1f', pts: [[-0.21, 0.1], [0.21, 0.1], [0.15, 0.25], [0.05, 0.31], [-0.05, 0.31], [-0.15, 0.25]] }, { k: 'rect', c: '#ffffff', x: 0, y: 0.125, w: 0.36, h: 0.045 },
    { k: 'ellipse', c: '#ff7a8a', x: 0, y: 0.27, w: 0.16, h: 0.07 }];

  // ================================================================ the rig
  /* the one drum everybody starts with, r across half; a kit may bring its own */
  function shell(b, r, col) {
    b.up('cyl', 0, 0.30, 0, r * 1.94, 1.25, r * 1.94, col);
    b.up('cyl', 0, 0.20, 0, r * 2.08, 0.2, r * 2.08, '#e9edf3', { m: 'metal' });
    b.up('cyl', 0, 1.38, 0, r * 2.12, 0.22, r * 2.12, '#f4f6fa', { m: 'metal' });
    for (var i = 0; i < 6; i++) {
      var a = i / 6 * TAU + 0.35;
      b.box(sin(a) * r, 0.42, cos(a) * r, 0.24, 0.92, 0.14, '#dfe5ee', { r: [0, a, 0], m: 'metal' });
    }
    // a belt of studs, so that it is plainly made of the same stuff as the world
    b.up('cyl', 0, 0.72, 0, r * 2.0, 0.34, r * 2.0, PK.color.shade(col, 0.24));
  }
  L.drumShell = shell;

  L.Troupe = function (S) {
    var ctx = S.ctx, self = this;
    this.S = S; this.four = S.diff > 0;
    var me = this.me = ctx.hero({ seed: 1 });
    me.al = [-1.2, 0.2]; me.ar = [-1.2, 0.2]; me.tread = 1; me.lift = 0; me.look = 0; me.sway = 0;
    me.to('loud_play', 0);
    this.pet = ctx.pet();
    this.x = this.four ? [-5.3, -3.2, 3.2, 5.3] : [-3.9, -3.9, 3.9, 3.9];
    this.r = this.four ? 1.0 : 1.45;
    this.used = this.four ? [0, 1, 2, 3] : [0, 3];
    this.skins = [0, 1, 2, 3, 4].map(function () { return new PK.Spring(1, 8.5, 0.34); });
    this.glow = [0, 0, 0, 0, 0]; this.dip = [0, 0, 0, 0, 0]; this.hold = [0, 0, 0, 0]; this.colour = [1, 1, 1, 1, 1];
    this.hands = [0, 1].map(function (s) { return { s: s, pad: s ? 3 : 0, want: s ? 3 : 0, t: 9, wait: 9, at: [s ? 4 : -4, 4.6, 1], was: null, roll: 0 }; });
    this.members = []; this.stage = 0; this.parts = [0, 0, 0, 0, 0]; this.air = 0; this.airV = 0; this.float = 0; this.wakeful = 0;
    this.dress(S.kit);
    this.rig();
    if (this.pet) this.members.push({ pet: this.pet, state: 'in', x: 0.4, z: -3.6, y: 0, k: 0, v: 0, j: 0 });
    void self;
  };
  var T = L.Troupe.prototype;

  /* what the drums look like: a street's kit may build its own */
  T.dress = function (kit) {
    var self = this, g = this.S.g, r = this.r;
    this.shells = L.PADS.map(function (col, i) {
      var b = PK.kit(i + 1);
      if (kit && kit.shell) kit.shell(b, r, col, i); else shell(b, r, col);
      return g.prefab(b.parts);
    });
    var b2 = PK.kit(9);
    b2.few = 1;
    b2.add('cyl', 0, 0, 0, 2.7, 1.0, 2.7, kit && kit.chest || '#ffd23c', { r: [PI / 2, 0, 0] });
    b2.add('cyl', 0, 0, 0.46, 2.86, 0.2, 2.86, '#f4f6fa', { r: [PI / 2, 0, 0], m: 'metal' });
    b2.add('cyl', 0, 0, -0.46, 2.86, 0.2, 2.86, '#f4f6fa', { r: [PI / 2, 0, 0], m: 'metal' });
    for (var i = 0; i < 8; i++) { var a = i / 8 * TAU; b2.add('box', sin(a) * 1.38, cos(a) * 1.38, 0.05, 0.2, 0.14, 0.95, '#dfe5ee', { r: [0, 0, -a], m: 'metal' }); }
    this.chest = g.prefab(b2.parts);
    this.chestSkin = g.prefab([{ t: 'cyl', p: [0, 0, 0.56], s: [2.46, 0.12, 2.46], r: [PI / 2, 0, 0], c: '#fffaf0' },
      { t: 'box', p: [0, 0, 0.64], s: [1.98, 1.0, 0.05], c: '#fffaf0', dec: 't~LOUD!~#fffaf0~#e6332a~2.00' }]);
    this.felt = kit && kit.felt || '#ff5a4a';
    void self;
  };

  /* The instruments that unfold behind you, a level at a time.  Each is a
     prefab hung on your back or on the drums' bar, and grows out of nothing
     with a clack. */
  T.rig = function () {
    var g = this.S.g, G = '#f5b82e', C = PK.kit;
    var cym = C(1); cym.few = 1;
    cym.add('cyl', 0, 0, 0, 1.7, 0.1, 1.7, G, { m: 'metal' }); cym.add('hemi', 0, 0.1, 0, 0.62, 0.28, 0.62, '#ffd76a', { m: 'metal' });
    var horn = C(2); horn.few = 1;
    horn.rod([0, 0, 0], [0, 2.0, 0.5], 0.3, G, { m: 'metal' }); horn.add('cone', 0, 2.55, 1.0, 1.7, 1.7, 1.7, G, { r: [PI + 0.8, 0, 0], m: 'metal' });
    horn.add('torus', 0, 0.75, 0.1, 1.0, 0.45, 1.0, '#ffd76a', { r: [0, 0, PI / 2], m: 'metal' });
    var tuba = C(3); tuba.few = 1;
    tuba.add('torus', 0, 0.4, 0, 2.6, 1.6, 2.6, G, { r: [PI / 2, 0, 0], m: 'metal' }); tuba.rod([0.95, 0.2, 0], [1.35, 3.4, 0], 0.62, G, { m: 'metal' });
    tuba.add('cone', 1.45, 4.3, 0.1, 3.1, 2.1, 3.1, G, { r: [PI + 0.16, 0, 0], m: 'metal' }); tuba.add('cyl', 1.5, 5.1, 0.25, 2.5, 0.14, 2.5, '#8a5a12', { r: [0.16, 0, 0] });
    var jet = C(4); jet.few = 1;
    jet.add('cyl', 0, 0, 0, 0.72, 0.5, 0.72, '#c9d2da', { m: 'metal' }); jet.add('cyl', 0, -0.3, 0, 0.54, 0.2, 0.54, '#ff5fb0', { glow: 0.8 });
    this.bits = { cymbal: g.prefab(cym.parts), horn: g.prefab(horn.parts), tuba: g.prefab(tuba.parts), jet: g.prefab(jet.parts) };
  };

  T.level = function (n, quiet) {
    var S = this.S, up = n > this.stage, i;
    for (i = 0; i < 5; i++) {
      var on = n > i;
      if (on && !this.parts[i]) { this.parts[i] = 0.001; this.pop = i; }
      if (!on && this.parts[i] > 0) this.parts[i] = -Math.min(1, this.parts[i]);
    }
    this.stage = n;
    if (quiet) return;
    var self = this;
    this.members.forEach(function (m, k) { m.move = MOVES[n]; void k; });
    // when it goes quiet the ones at the back sit down on the kerb
    if (!up) {
      var tired = this.members.filter(function (m) { return !m.pet && m.state === 'in'; }).slice(-3);
      tired.forEach(function (m, k) { m.state = 'kerb'; m.u = S.uOf(self.slotZ(m.slot || 0)) + 1; m.kx = (k % 2 ? 1 : -1) * 2.05; if (m.a) m.a.to('doze'); });
      this.wakeful = 4;
    }
  };
  /* four good hits and they come sprinting after you */
  T.rouse = function () {
    if (!this.wakeful || --this.wakeful) return;
    this.members.forEach(function (m) { if (m.state === 'kerb') { m.state = 'run'; if (m.a) { m.a.to('sprint'); m.a.speed = 18; } } });
  };

  // ============================================================== the drums
  T.strike = function (pad, q) {
    var side = pad > 1 ? 1 : 0, h = this.hands[side], S = this.S;
    h.pad = pad; h.t = 0; h.was = h.at.slice();
    var k = this.skins[pad];
    k.v = q < 0 ? 0.86 : 0.70; k.vel = 0;
    this.glow[pad] = q < 0 ? 0.45 : 1; this.dip[pad] = 1;
    this.me.sway = PK.clamp(this.me.sway + (side ? 0.07 : -0.07), -0.12, 0.12);
    this.me.squash(-0.05);
    void S;
  };
  T.boom = function (q) {
    this.hands.forEach(function (h) { h.pad = 4; h.t = 0; h.was = h.at.slice(); });
    this.skins[4].v = 0.6; this.skins[4].vel = 0; this.glow[4] = 1; this.dip[4] = 1;
    this.me.squash(q > 0 ? -0.22 : -0.1);
  };
  /* what is coming next, so that a mallet can be there first */
  T.expect = function (side, pad, sec) { var h = this.hands[side]; h.want = pad; h.wait = sec; };

  function padAt(self, pad, side) { return pad === 4 ? [side ? 0.62 : -0.62, 2.15, 1.78] : [self.x[pad], L.TOP + 0.12, L.HIT]; }

  /* shoulder to hand to mallet head */
  var ARM = 2.4;
  T.reach = function (h, dt) {
    var me = this.me, S = this.S, J = me.b.J[h.s ? 'armL' : 'armR'], len = me.b.armLen;
    var hit = padAt(this, h.pad, h.s), next = h.wait < 0.9 && !h.roll ? h.want : h.pad, over = padAt(this, next, h.s), to;
    h.t += dt;
    // up over the next drum, higher as its moment comes
    var wind = h.wait < 0.42 ? PK.smooth(1 - h.wait / 0.42) : 0, up = 1.35 + wind * 1.25 + sin(S.sway * TAU + h.s * PI) * 0.16;
    var rest = [over[0] * (next === 4 ? 2.6 : 0.96), over[1] + up, over[2] - 0.25 - wind * 0.35];
    if (h.roll) {
      var j = abs(sin(S.ctx.time * 46 + h.s));
      to = [hit[0] + sin(S.ctx.time * 9) * 0.12, hit[1] + j * 0.5, hit[2]];
      h.at = to;
    } else if (h.t < 0.045) h.at = hit;
    else {
      var k = PK.clamp01((h.t - 0.045) / 0.17);
      if (k < 1) {
        var e = PK.ease.outBack(k);
        h.at = [hit[0] + (rest[0] - hit[0]) * e, hit[1] + (rest[1] - hit[1]) * e, hit[2] + (rest[2] - hit[2]) * e];
      } else for (var i = 0; i < 3; i++) h.at[i] = PK.approach(h.at[i], rest[i], 15, dt);
    }
    // two bones: shoulder to fist, fist to mallet head, elbow... fist up
    var sx = J[0], sy = J[1] + me.out.y, sz = 0, dx = h.at[0] - sx, dy = h.at[1] - sy, dz = h.at[2] - sz;
    var D = PK.clamp(Math.sqrt(dx * dx + dy * dy + dz * dz), ARM - len + 0.12, ARM + len - 0.02), l = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1;
    dx /= l; dy /= l; dz /= l;
    var ca = PK.clamp((len * len + D * D - ARM * ARM) / (2 * len * D), -1, 1), sa = Math.sqrt(1 - ca * ca);
    // the fist rides above the line, a little out to its own side
    var px = h.s ? 0.25 : -0.25, py = 1, pz = -0.15, dot = px * dx + py * dy + pz * dz;
    px -= dot * dx; py -= dot * dy; pz -= dot * dz;
    l = Math.sqrt(px * px + py * py + pz * pz) || 1;
    var ax = dx * ca + px / l * sa, ay = dy * ca + py / l * sa, az = dz * ca + pz / l * sa;
    var out = Math.asin(PK.clamp(h.s ? ax : -ax, -1, 1)), swing = Math.atan2(-az, -ay), arm = h.s ? me.al : me.ar;
    arm[0] = swing; arm[1] = out;
  };

  T.update = function (dt) {
    var S = this.S, me = this.me, i;
    for (i = 0; i < 5; i++) {
      this.skins[i].update(dt);
      this.glow[i] = Math.max(0, this.glow[i] - dt * 5.5); this.dip[i] = Math.max(0, this.dip[i] - dt * 9);
      if (this.parts[i] > 0 && this.parts[i] < 1) this.parts[i] = Math.min(1, this.parts[i] + dt / 0.26);
      if (this.parts[i] < 0) this.parts[i] = Math.min(0, this.parts[i] + dt / 0.2);
    }
    this.float = PK.approach(this.float, this.stage > 4 ? 0.55 : 0, 6, dt);
    me.sway = PK.approach(me.sway, 0, 7, dt);
    me.look = PK.approach(me.look, S.sticks.length && !S.busy ? -0.12 : 0, 6, dt);
    me.lift = this.float + sin(S.ctx.time * 3) * this.float * 0.12;
    me.tread = PK.approach(me.tread, S.still || this.stage > 4 ? 0 : 1, 8, dt);
    me.beat = S.sway;
    if (me.state === 'loud_play') { this.reach(this.hands[0], dt); this.reach(this.hands[1], dt); }
    me.update(dt);
    // the air under everybody, after a BOOM
    if (this.air > 0 || this.airV > 0) { this.airV -= 42 * dt; this.air = Math.max(0, this.air + this.airV * dt); if (!this.air) this.airV = 0; }
    this.march(dt);
  };
  T.fling = function (v) { this.airV = v; this.air = Math.max(this.air, 0.001); };

  // ============================================================== the crowd
  T.slotX = function (i) { return i % 2 ? 0.82 : -0.82; };
  T.slotZ = function (i) { return -4.9 - i * 2.35; };
  /* ``who``: a puppet, or {parts: prefab, feet}, or {animal}; ``from`` where
     they jump out of, in the street's own space; ``name`` floats over them */
  T.join = function (who, from, name) {
    var n = 0, last = null, S = this.S;
    this.members.forEach(function (m) { if (m.state !== 'gone' && m.state !== 'kerb') n++; });
    if (n >= L.CROWD) {
      // no room behind the brow: the one at the very back slips away over it
      for (var i = this.members.length - 1; i >= 0; i--) if (this.members[i].state === 'in' && !this.members[i].pet) { last = this.members[i]; break; }
      if (last) last.state = 'gone';
    }
    var m = { a: who.solve ? who : null, crit: who.solve ? null : who, state: 'leap', t: 0, from: from.slice(), p: from.slice(), name: name, tag: name ? 1.9 : 0, move: MOVES[this.stage], j: S.rng() };
    if (m.a) { m.a.scale = who.scale === 1 ? 0.85 : who.scale; m.a.yaw = 0; m.a.to('flip', 0); m.a.flipTime = 0.52; m.key = 'loud' + (L.tags = (L.tags || 0) + 1); }
    this.members.push(m);
    return m;
  };
  T.march = function (dt) {
    var S = this.S, list = this.members, i, slot = 0, beat = S.sway, wave = 0.06 / S.beatSec;
    for (i = 0; i < list.length; i++) {
      var m = list[i], x, z;
      if (m.state === 'gone') { list.splice(i--, 1); if (m.key) S.g.dropTag(m.key); continue; }
      if (m.pet) {
        x = 0; z = -3.1;
        m.pet.pos[0] = x + sin(beat * PI) * 0.25; m.pet.pos[2] = z; m.pet.pos[1] = this.air; m.pet.yaw = sin(beat * PI) * 0.3;
        m.pet.speed = 5;
        if (S.barBeat === 0 && !m.done) { m.pet.hop(8); m.done = true; } else if (S.barBeat !== 0) m.done = false;
        m.pet.update(dt);
        continue;
      }
      if (m.state === 'kerb') { m.p[2] = PK.approach(m.p[2], S.zOf(m.u), 14, dt); m.p[0] = PK.approach(m.p[0], m.kx, 6, dt); m.p[1] = 0; if (m.p[2] < -80) m.state = 'gone'; if (m.a) { m.a.update(dt); m.a.pos = m.p; } continue; }
      m.slot = slot; x = this.slotX(slot); z = this.slotZ(slot); slot++;
      m.t += dt; if (m.tag > 0) m.tag -= dt;
      if (m.state === 'leap') {
        // out of the door, head over heels, and down on the road
        var k = PK.clamp01(m.t / 0.52);
        m.p = [m.from[0] + (x - m.from[0]) * PK.smooth(k), m.from[1] * (1 - k) + sin(k * PI) * 8, m.from[2] + (Math.max(z, m.from[2] - 4) - m.from[2]) * k];
        if (k >= 1) { m.state = 'run'; m.p[1] = 0; if (m.a) { m.a.to('run'); m.a.speed = 14; m.a.squash(-0.35); } m.squash = 1; S.dust([m.p[0], 0.1, m.p[2]]); }
      } else if (m.state === 'run') {
        var dz = z - m.p[2], step = 26 * dt;
        m.p[0] = PK.approach(m.p[0], x, 8, dt); m.p[1] = 0;
        if (abs(dz) <= step) { m.p[2] = z; m.state = 'in'; if (m.a) { m.a.to(m.move); m.a.yaw = 0; } } else m.p[2] += PK.sign(dz) * step;
        if (m.a && m.state === 'run') m.a.yaw = PK.approachAngle(m.a.yaw, dz < 0 ? PI : 0, 12, dt);
      } else {
        m.p[0] = PK.approach(m.p[0], x, 7, dt); m.p[2] = PK.approach(m.p[2], z, 7, dt);
        m.p[1] = Math.max(0, this.air * (1 - slot * 0.012));
        if (m.a && m.a.state !== m.move && this.air <= 0) m.a.to(m.move, 0.2);
        if (m.a && this.air > 0.5 && m.a.state !== 'cheer') m.a.to('cheer', 0.08);
      }
      if (m.a) { m.a.beat = beat - (this.stage > 4 ? slot * wave : 0) + (m.state === 'in' ? 0 : 0); m.a.pos = m.p; m.a.update(dt); }
      else if (m.crit.tick) m.crit.tick(m, dt, beat);
    }
    this.count = slot;
  };
  T.head = function (i) { var m = this.members[PK.clamp(i, 0, this.members.length - 1)]; return m ? [m.p ? m.p[0] : 0, (m.p ? m.p[1] : 0) + 4.8, m.p ? m.p[2] : -3] : [0, 5, -4]; };

  // ================================================================ drawing
  T.draw = function (g) {
    var S = this.S, me = this.me, i, k, m, x, hidden = S.noDrums;
    if (this.pet && this.members.length && this.members[0].pet && !S.high) this.pet.draw(g);
    for (i = 0; i < this.members.length; i++) {
      m = this.members[i];
      if (m.pet || !m.p) continue;
      if (m.a) {
        m.a.draw(g, { far: i > 13 || S.high, plain: i > 5 });
        if (m.tag > 0 && m.name && m.state !== 'leap') g.queueTag(m.key, m.name, '#ffffff', '', [m.p[0], m.p[1] + 5.9, m.p[2]], 0.75, PK.clamp01(m.tag * 3));
      } else this.critter(g, m);
    }
    if (hidden) { me.draw(g); return; }
    me.draw(g);
    this.drawRig(g);
    // the bar they all hang from
    var far = this.x[3] + this.r * 0.4;
    g.box(0, 1.35, 0.95, far * 2, 0.2, 0.26, '#c9d2da', { m: 'metal' });
    for (var n = 0; n < this.used.length; n++) {
      i = this.used[n]; x = this.x[i];
      var dip = this.dip[i] * 0.16, y = 0.86 - dip, sk = this.skins[i].v, lit = this.glow[i], on = this.colour[i];
      if (on < 0.5) { g.stamp(this.greyShell(i), x, y, L.HIT, { cull: false }); } else g.stamp(this.shells[i], x, y, L.HIT, { cull: false, sy: 1 + (sk - 1) * 0.35, sx: 1 - (sk - 1) * 0.12, sz: 1 - (sk - 1) * 0.12 });
      var r = this.r, top = y + 1.52 + (sk - 1) * 0.55, c = PK.color.rgb(L.PADS[i]), w = lit * 0.75 + this.hold[i] * 0.55;
      if (on < 0.5) c = [0.55, 0.57, 0.62];
      g.shape('cyl', x, top, L.HIT, r * 1.94 * (2 - sk) * 1.0, 0.1, r * 1.94 * (2 - sk), [1 + (c[0] - 1) * w, 0.98 + (c[1] - 0.98) * w, 0.94 + (c[2] - 0.94) * w], { glow: w * 0.6 });
      // the ring a thing has to be standing in
      var beat = S.near ? S.near[i] : 0;
      g.shape('torus', x, top + 0.07, L.HIT, r * (1.98 + lit * 0.35), 0.34, r * (1.98 + lit * 0.35), c, { m: 'neon', glow: 1 });
      if (beat > 0) g.shape('cyl', x, top + 0.075, L.HIT, r * 1.7 * beat, 0.04, r * 1.7 * beat, c, { glow: 1, a: 0.55 * beat });
    }
    // and the big one on your chest
    k = this.skins[4].v;
    var bx = X.make(0, 1.95 + me.out.y * 0.5, 1.02 - this.dip[4] * 0.12, -0.05, 0, 0, 2 - k > 1 ? 1 + (1 - k) * 0.18 : 1);
    g.stampXf(this.chest, bx, null);
    g.stampXf(this.chestSkin, X.mul(bx, X.make(0, 0, (k - 1) * 0.9, 0, 0, 0, 1 + (1 - k) * 0.12)), { glow: this.glow[4] * 0.5 });
    this.mallets(g);
  };
  T.greyShell = function (i) {
    if (!this.greys) this.greys = [];
    if (!this.greys[i]) this.greys[i] = this.S.g.prefab(L.sleepy(this.shellParts(i)));
    return this.greys[i];
  };
  T.shellParts = function (i) { var b = PK.kit(i + 1); shell(b, this.r, L.PADS[i]); return b.parts; };

  T.mallets = function (g) {
    var me = this.me, S = this.S;
    for (var s = 0; s < 2; s++) {
      var h = this.hands[s];
      if (me.state !== 'loud_play') continue;
      var fist = me.hand(s ? 'L' : 'R'), d = [h.at[0] - fist[0], h.at[1] - fist[1], h.at[2] - fist[2]], l = PK.v3.len(d) || 1, u = [d[0] / l, d[1] / l, d[2] / l];
      var tip = [fist[0] + u[0] * ARM, fist[1] + u[1] * ARM, fist[2] + u[2] * ARM], butt = [fist[0] - u[0] * 0.35, fist[1] - u[1] * 0.35, fist[2] - u[2] * 0.35];
      if (!S.away || !S.away(s)) {
        g.rod(butt, tip, 0.2, '#e9d2a4');
        g.shape('sph', tip[0], tip[1], tip[2], 0.92, 0.92, 0.92, this.felt);
        g.shape('torus', tip[0], tip[1], tip[2], 0.98, 0.5, 0.98, '#ffffff', { rx: PI / 2 });
      }
      // a smear from where it was to the skin
      if (h.t < 0.09 && h.was) g.ribbon([h.was, [(h.was[0] + tip[0]) / 2, Math.max(h.was[1], tip[1]) + 0.3, (h.was[2] + tip[2]) / 2 + 0.2], tip], 0.9, this.felt, { a: 0.6 * (1 - h.t / 0.09), taper: true });
      if (S.mode === 'solo' && h.t < 0.35) for (var j = 0; j < 3; j++) {
        var q = [h.at[0] + sin(S.ctx.time * 31 + j * 2 + s) * 1.1, h.at[1] + abs(cos(S.ctx.time * 27 + j)) * 1.6, h.at[2]];
        g.rod(fist, q, 0.16, '#e9d2a4', { a: 0.35 });
        g.shape('sph', q[0], q[1], q[2], 0.8, 0.8, 0.8, this.felt, { a: 0.4 });
      }
    }
  };

  function grown(k) { return k > 0 ? PK.ease.pop(k) : (k < 0 ? -k : 0); }
  T.drawRig = function (g) {
    var S = this.S, me = this.me, p = this.parts, b = this.bits, M = me.M.torso, k, s, clap = PK.mod(S.sway, 2), beat = S.sway;
    if (!M || me.state !== 'loud_play') return;
    if (p[0]) {
      // cymbals behind the head, that clap on two and four
      k = grown(p[0]);
      var shut = PK.ease.bump(PK.clamp01((PK.mod(clap - 0.86, 2)) / 0.28)) * (PK.mod(clap - 0.86, 2) < 0.28 ? 1 : 0);
      for (s = -1; s < 2; s += 2) g.stampXf(b.cymbal, X.mul(M, X.make(s * (1.25 - shut * 0.95), 4.0, -0.95, 0, 0, s * (1.25 + shut * 0.32), k)), null);
    }
    if (p[1]) {
      k = grown(p[1]);
      var toot = 1 + Math.max(0, cos(beat * TAU)) * 0.10;
      for (s = -1; s < 2; s += 2) g.stampXf(b.horn, X.mul(M, X.make(s * 1.15, 1.7, -0.9, 0.1, s * 0.35, s * -0.35, k * toot)), null);
    }
    if (p[2]) {
      k = grown(p[2]);
      var top = X.point(M, 0, 1.4 + 6.2 * k, -1.35), foot = X.point(M, 0, 0.3, -1.1), w = sin(beat * PI) * 0.35;
      g.rod(foot, top, 0.2, '#e9edf3', { m: 'metal' });
      g.shape('box', top[0] + 1.35 * k, top[1] - 0.75, top[2] + w * 0.3, 2.5 * k, 1.5 * k, 0.12, S.def.flag || '#ff5a4a', { ry: w * 0.4 });
      if (S.emblem) g.stamp(S.emblem, top[0] + 1.35 * k, top[1] - 0.75, top[2] + w * 0.3 + 0.1, { yaw: w * 0.4, s: k, cull: false });
      // strings of little flags down to the outside drums
      for (s = -1; s < 2; s += 2) {
        var end = [s * (this.x[3] - 0.2), 2.75, 0.85], C = S.accents;
        for (var i = 1; i < 8; i++) {
          var u = i / 8, y = top[1] - 1.6 + (end[1] - top[1] + 1.6) * u - sin(u * PI) * 1.5 * k, fx = top[0] + (end[0] - top[0]) * u, fz = top[2] + (end[2] - top[2]) * u;
          if (abs(fx) < 1.0) continue;
          g.shape('tri', fx, y - 0.2, fz, 0.55 * k, 0.6 * k, 0.12, C[(i + (s > 0 ? 1 : 0)) % C.length], { rz: PI + sin(beat * PI + i) * 0.2 });
        }
      }
    }
    if (p[3]) { k = grown(p[3]); g.stampXf(b.tuba, X.mul(M, X.make(0.2, 0.6, -2.0, 0, 0, sin(beat * PI) * 0.05, k * (1 + Math.max(0, cos(beat * PI)) * 0.07))), null); }
    if (p[4]) {
      k = grown(p[4]);
      for (s = 0; s < 2; s++) {
        var f = me.foot(s ? 'L' : 'R');
        g.stamp(b.jet, f[0], f[1] - 0.1, f[2] - 0.1, { s: k, cull: false });
        if (p[4] >= 1 && Math.random() < 0.6) g.fx.spawn({ p: [f[0], f[1] - 0.4, f[2]], v: [(Math.random() - 0.5) * 3, -5 - Math.random() * 3, (Math.random() - 0.2) * 3], life: 0.45, size: 0.26, grow: -0.1, gravity: 0,
          spin: 6, blend: 'normal', shapes: ['confetti'], colors: [S.accents[(Math.random() * S.accents.length) | 0]] });
      }
    }
  };

  /* a marcher made of a few blocks: hops, squashes, waddles */
  T.critter = function (g, m) {
    var S = this.S, c = m.crit, b = S.sway + (m.slot || 0) * 0.02, hop = abs(sin(b * PI)), run = m.state === 'run' || m.state === 'leap', y = m.p[1] + (m.state === 'kerb' ? 0 : hop * (0.45 + this.stage * 0.12));
    if (c.draw) { c.draw(g, m, S); return; }
    g.stamp(c.parts, m.p[0], y, m.p[2], { yaw: (c.yaw || 0) + (run ? S.ctx.time * 14 : sin(b * PI) * 0.35), rz: sin(b * PI) * 0.10, s: c.s || 1, sy: 0.88 + hop * 0.18, cull: false });
  };
  T.free = function () { var g = this.S.g; this.members.forEach(function (m) { if (m.key) g.dropTag(m.key); if (m.a) m.a.free(g); }); this.me.free(g); };
})(typeof window !== 'undefined' ? window : globalThis);
