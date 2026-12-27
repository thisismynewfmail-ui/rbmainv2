/* CONGA! -- people: a hundred dancers for the price of a handful.

   The leaders are proper puppets (PK.Puppet).  Everybody else -- the guests,
   the lines, the crowd on a dance floor -- is drawn by this: one skeleton of
   seven limbs that every body hangs on, avatars, sheep, socks and dinosaurs
   alike, a pose worked out from the beat, and not a scrap of memory used from
   one frame to the next.  A look is cut up once and shared by everyone who
   wears it.

     CG.look(name, spec)     a body of your own, or a dressed-up avatar:

       {person: {skin, top, legs, body: 'male' | 'female', face: 'plain'},
        hat: fn(b), chest: fn(b), back: fn(b), handR: fn(b), handL: fn(b)}
           an avatar in those colours; each fn gets a PK.kit builder standing
           on the crown of the head, on the chest, on the back, in the fist

       {tall: 3.6, quad: 1, scale: 1,
        joints: {hips: [x, y, z], torso, head, armL, legL},   (right = left turned over)
        hips: fn(b), torso: fn(b), head: fn(b), armL: fn(b), legL: fn(b) ...,
        pose: fn(p, o, S)}
           a creature: each fn builds one limb with its joint at the origin,
           +z ahead and +y up.  What it has not got is left out.  ``quad``
           goes on all fours; ``hop`` has no legs to speak of and bounces;
           ``pose`` may put the last touch to any pose (p.la, p.lean, p.y ...)
       In any of them  tint: true  on a part of a builder takes the wearer's own
       colour (o.tint, '#rrggbb') -- one sock, five patterns.

     PK.Conga.skins, tops, legs   the quiet colours a crowd is dressed from */
(function (global) {
  'use strict';
  var PK = global.PK, CG = PK.Conga, X = PK.xf, TAU = Math.PI * 2, PI = Math.PI;
  var sin = Math.sin, cos = Math.cos, abs = Math.abs, max = Math.max, min = Math.min, floor = Math.floor;
  var rgb = PK.color.rgb;
  var NAMES = ['hips', 'torso', 'head', 'armL', 'armR', 'legL', 'legR'], UP = [-1, -1, 1, 1, 1, 0, 0];

  CG.skins = ['#f5cd30', '#e8b98a', '#c98a5a', '#8d5a3a', '#f0d5b8'];

  // ==================================================================== looks
  var SPECS = CG.SPECS = CG.SPECS || {}, made = {};
  CG.look = function (name, spec) { SPECS[name] = spec; delete made[name]; return name; };

  /* the plain, friendly face a guest wears when they are not an avatar */
  PK.FACES.cg_plain = [{ k: 'ellipse', x: -0.16, y: -0.06, w: 0.1, h: 0.16, c: '#1a1a1a' }, { k: 'ellipse', x: 0.16, y: -0.06, w: 0.1, h: 0.16, c: '#1a1a1a' },
                       { k: 'arc', x: 0, y: 0.07, r: 0.17, a0: 0.08, a1: 0.42, w: 0.045, c: '#1a1a1a' }];
  PK.FACES.cg_shy = [{ k: 'ellipse', x: -0.13, y: -0.02, w: 0.08, h: 0.13, c: '#1a1a1a' }, { k: 'ellipse', x: 0.19, y: -0.02, w: 0.08, h: 0.13, c: '#1a1a1a' },
                     { k: 'ellipse', x: -0.27, y: 0.12, w: 0.13, h: 0.07, c: '#ff9a9a' }, { k: 'ellipse', x: 0.29, y: 0.12, w: 0.13, h: 0.07, c: '#ff9a9a' },
                     { k: 'line', x1: -0.05, y1: 0.19, x2: 0.1, y2: 0.18, w: 0.04, c: '#1a1a1a' }];
  PK.FACES.cg_ooh = [{ k: 'ellipse', x: -0.16, y: -0.07, w: 0.12, h: 0.19, c: '#1a1a1a' }, { k: 'ellipse', x: 0.16, y: -0.07, w: 0.12, h: 0.19, c: '#1a1a1a' },
                     { k: 'ellipse', x: -0.14, y: -0.11, w: 0.04, h: 0.05, c: '#ffffff' }, { k: 'ellipse', x: 0.18, y: -0.11, w: 0.04, h: 0.05, c: '#ffffff' },
                     { k: 'ellipse', x: 0, y: 0.17, w: 0.12, h: 0.13, c: '#7a1f1f' }];
  function face(name) { return PK.FACES[name] ? Textures.drawFace('pk_' + name, PK.FACES[name]) : null; }
  CG.face = face;

  function cut(p, j) {
    return { kind: p.t || 'box', m: X.make(p.p[0] - j[0], p.p[1] - j[1], p.p[2] - j[2], p.r ? p.r[0] : 0, p.r ? p.r[1] : 0, p.r ? p.r[2] : 0, p.s[0], p.s[1], p.s[2]),
             c: rgb(p.c), a: p.a === undefined ? 1 : p.a, st: p.st ? 1 : 0, mat: PK.Gfx.MATERIAL[p.m] || 0, glow: p.glow || 0,
             dec: p.decSlot || (p.dec ? Textures.decal(p.dec) : null), dw: p.dw, spin: 0, big: max(p.s[0], p.s[1], p.s[2]), face: p.face || 0, tint: p.tint || 0 };
  }
  var ZERO = [0, 0, 0];
  /* parts from a limb's builder, joint at the origin */
  function limbOf(fn, name) {
    if (!fn) return [];
    var b = PK.kit(PK.hash(name));
    b.few = 1;
    fn(b);
    return b.parts.map(function (p) { return cut(p, ZERO); });
  }
  function shift(list, x, y, z) { return list.map(function (q) { q.m = q.m.slice(); q.m[3] += x; q.m[7] += y; q.m[11] += z; return q; }); }

  /* an avatar's bake (PK.bakeAvatar) as a look */
  function fromBake(b) {
    var L = NAMES.map(function (n) { return b.limbs[n]; }), J = NAMES.map(function (n) { return b.J[n]; });
    return { limbs: L, J: J, tall: 5.4, pivot: 2.75, fem: b.fem, armLen: b.armLen, person: true, scale: 1, hat: b.hat };
  }
  var byDesc = [];
  /* the look of a real player: descriptor -> look, the same one every time */
  CG.avatarLook = function (desc) {
    for (var i = 0; i < byDesc.length; i++) if (byDesc[i][0] === desc) return byDesc[i][1];
    var l = finish(fromBake(PK.bakeAvatar(desc)));
    byDesc.push([desc, l]);
    if (byDesc.length > 40) byDesc.shift();
    return l;
  };
  function finish(l) {
    // far away nobody misses the small pieces
    l.far = l.limbs.map(function (list) { return list.filter(function (q) { return q.big >= 0.75; }); });
    l.count = l.limbs.reduce(function (n, a) { return n + a.length; }, 0);
    return l;
  }

  CG.lookOf = function (name) {
    var hit = made[name];
    if (hit) return hit;
    var s = SPECS[name];
    if (!s) { if (name !== 'guest') { console.warn('[conga] there is no look called "' + name + '"'); SPECS[name] = SPECS.guest; } s = SPECS.guest; }
    if (typeof s === 'function') s = s();
    return (made[name] = finish(s.person ? person(s) : creature(s, name)));
  };
  function person(s) {
    var q = s.person, skin = q.skin || '#e8b98a', top = q.top || '#6a7a98', legs = q.legs || '#3a3d52';
    var d = { user_id: 0, username: '', body_type: q.body || 'male', items: {},
              colors: { head: skin, left_arm: q.sleeves || skin, right_arm: q.sleeves || skin, torso: top, hips: legs, left_leg: legs, right_leg: legs } };
    if (q.hair) d.items.hair = q.hair;
    var l = fromBake(PK.bakeAvatar(d)), f = face(q.face ? 'cg_' + q.face : 'cg_plain') || face(q.face), neck = l.J[2], T = l.J[1];
    l.limbs = l.limbs.map(function (a) { return a.slice(); });
    l.limbs[2] = l.limbs[2].map(function (p) { if (!p.face) return p; var c = {}; for (var k in p) c[k] = p[k]; c.dec = f; return c; });
    if (s.hat) l.limbs[2] = l.limbs[2].concat(shift(limbOf(s.hat, 'hat'), 0, 5.4 - neck[1], 0));
    if (s.chest) l.limbs[1] = l.limbs[1].concat(shift(limbOf(s.chest, 'chest'), 0, 3.2 - T[1], 0.54));
    if (s.back) l.limbs[1] = l.limbs[1].concat(shift(limbOf(s.back, 'back'), 0, 3.02 - T[1], -0.54));
    ['R', 'L'].forEach(function (h) {
      if (!s['hand' + h]) return;
      // held as the platform holds things: upright in the fist of an arm that hangs
      l.limbs[h === 'R' ? 4 : 3] = l.limbs[h === 'R' ? 4 : 3].concat(limbOf(s['hand' + h], 'hand').map(function (p) {
        p.m = X.mul(X.make(0, -l.armLen, 0, PI / 2, 0, 0), p.m); return p;
      }));
    });
    l.scale = s.scale || 1; l.pose = s.pose; l.tall = 5.4 * l.scale;
    return l;
  }
  function creature(s, name) {
    var j = s.joints || {}, J = [], L = [], i;
    for (i = 0; i < 7; i++) {
      var n = NAMES[i], left = i === 4 ? 'armL' : (i === 6 ? 'legL' : null), at = j[n];
      if (!at && left && j[left]) at = [-j[left][0], j[left][1], j[left][2]];
      J.push(at || (i === 2 ? [0, (s.tall || 4) * 0.7, 0] : [0, (s.tall || 4) * 0.35, 0]));
      L.push(limbOf(s[n] || (left && s[left] ? s[left] : null), name + (left || n)));
    }
    if (!s.hold && s.armL === undefined) L[3] = L[4] = [];
    return { limbs: L, J: J, tall: s.tall || 4, pivot: s.pivot || (s.tall || 4) * 0.5, scale: s.scale || 1, quad: s.quad, hop: s.hop, pose: s.pose, armLen: s.armLen || 1.4, fem: false };
  }

  /* what a crowd wears when a party has nothing to say about it */
  ['#6a7a98', '#a8826a', '#7a9a80', '#9a7a98'].forEach(function (top, i) {
    CG.look(i ? 'guest' + i : 'guest', { person: { skin: CG.skins[(i * 2 + 1) % 5], top: top, legs: ['#3a3d52', '#4a4038', '#34483c', '#403448'][i], body: i % 2 ? 'female' : 'male' } });
  });

  // ==================================================================== poses
  /* The conga step: a hop on every half beat, legs swinging turn about, and on
     the fourth beat the KICK, out to the side, the other side next time.
     beat has the ripple down the line in it already. */
  function step(p, beat, big) {
    var b = PK.mod(beat, 4), s = sin(beat * PI), left = PK.mod(floor(beat / 4), 2) === 0, k = b >= 3 ? sin(min(1, (b - 3) * 1.18) * PI) : 0;
    var h = abs(sin(beat * TAU));
    p.y = h * 0.3 * (big || 1); p.sq = 0.955 + h * 0.06;
    p.ll = s * 0.55 * (1 - k); p.rl = -s * 0.55 * (1 - k);
    if (k) { p[left ? 'llo' : 'rlo'] = k * 1.15; p[left ? 'll' : 'rl'] = -0.35 * k; p.side = (left ? 1 : -1) * k * -0.15; p.sq += k * 0.04; }
    p.hipR = s * 0.08; p.hipX = -s * 0.05; p.twist = -s * 0.06;
    return k;
  }
  CG.step = step;
  var P = PK.POSES;
  // the leader's, for the puppets: baton arm up and pumping, the other one out
  P.cg_lead = function (p, t, a) {
    var k = step(p, a.beat, 1), s = sin(a.beat * PI);
    p.ra = -2.75 + s * 0.28; p.ro = 0.2 + k * 0.25; p.la = -0.9 - s * 0.5; p.lo = 0.55 + k * 0.6; p.nod = -0.1; p.tilt = s * 0.07; p.lean = 0.06;
  };
  P.cg_surge = function (p, t, a) {
    step(p, a.beat, 1.2);
    p.lean = 0.42; p.nod = -0.34; p.ra = -1.75; p.ro = 0.05; p.la = 0.95; p.lo = 0.3; p.ll *= 1.5; p.rl *= 1.5;
  };
  P.cg_sit = function (p, t) { var u = min(1, t / 0.16); p.y = -1.62 * u; p.ll = p.rl = -1.42 * u; p.llo = p.rlo = 0.32; p.la = p.ra = 0.5; p.lo = p.ro = 0.35; p.lean = -0.12; p.tilt = sin(t * 5) * 0.26; p.nod = 0.12 + cos(t * 5) * 0.14; };
  P.cg_hold = function (p, t, a) { P.cg_lead(p, 0, a); };

  var DANCES = PK.DANCES, SOFT = ['d_bounce', 'd_sway', 'd_twist', 'd_wave', 'd_disco', 'd_shimmy', 'd_chicken', 'd_floss'];
  CG.DANCES_ = DANCES;
  function rest(p) {
    p.y = p.x = p.z = p.pitch = p.roll = p.spin = p.lean = p.twist = p.side = p.hipT = p.hipR = p.hipX = p.nod = p.turn = p.tilt = p.la = p.ra = p.lt = p.rt = p.ll = p.rl = p.llo = p.rlo = 0;
    p.sq = 1; p.lo = p.ro = 0.07;
    return p;
  }
  /* on all fours, or all bounce: the same pose said with another body */
  function four(p, o, beat, how) {
    var s = sin(beat * PI), h = abs(sin(beat * TAU));
    p.la = s * 0.5; p.ra = -s * 0.5; p.ll = -s * 0.5; p.rl = s * 0.5; p.lo = p.ro = p.llo = p.rlo = 0;
    p.lean = 0; p.side = 0; p.twist = 0; p.y = h * 0.16; p.nod = -0.08 + s * 0.09; p.hipR = 0; p.hipX = 0;
    if (how === 'kick') { var b = PK.mod(beat, 4), k = b >= 3 ? sin((b - 3) * PI) : 0, l = PK.mod(floor(beat / 4), 2) === 0; p[l ? 'llo' : 'rlo'] = k * 0.8; p.roll = (l ? 1 : -1) * k * 0.09; }
  }

  // ================================================================= the pen
  function Troupe(g) {
    this.g = g; this.M = []; this.root = new Array(12); this.t1 = new Array(12); this.t2 = new Array(12);
    for (var i = 0; i < 7; i++) this.M.push(new Array(12));
    this.p = rest({}); this.a = { beat: 0, phase: 0, speed: 0, seed: 0, fem: false }; this.drawn = 0;
    this.neck = null;
  }
  function make(m, x, y, z, rx, ry, rz, sx, sy, sz) {
    var cx = 1, nx = 0, cy = 1, ny = 0, cz = 1, nz = 0;
    if (rx) { cx = cos(rx); nx = sin(rx); }
    if (ry) { cy = cos(ry); ny = sin(ry); }
    if (rz) { cz = cos(rz); nz = sin(rz); }
    m[0] = (cy * cz + ny * nx * nz) * sx; m[1] = (-cy * nz + ny * nx * cz) * sy; m[2] = ny * cx * sz; m[3] = x;
    m[4] = cx * nz * sx; m[5] = cx * cz * sy; m[6] = -nx * sz; m[7] = y;
    m[8] = (-ny * cz + cy * nx * nz) * sx; m[9] = (ny * nz + cy * nx * cz) * sy; m[10] = cy * cx * sz; m[11] = z;
    return m;
  }
  /* Draw one body: a look, the pose in this.p, where it stands (in the world,
     y up), which way it faces.
       o: s (size), far, flash, glow, alpha, tint [r, g, b], mood (a face), neck
       (a necklace's colour), dark (a cut-out in that colour) */
  Troupe.prototype.draw = function (look, x, y, z, yaw, o) {
    var p = this.p, g = this.g, M = this.M, J = look.J, r = this.root, t1 = this.t1, t2 = this.t2, i, n, list, q, m;
    var s = look.scale * (o.s || 1), sq = p.sq < 0.35 ? 0.35 : (p.sq > 1.8 ? 1.8 : p.sq), bulge = 1 / Math.sqrt(sq), h = look.pivot;
    if (look.pose) look.pose(p, o.who || o, this);
    make(r, x, y, z, 0, yaw + p.spin, 0, s, s, s);
    if (p.pitch || p.roll) {
      make(t1, p.x, p.y + h * sq, p.z, p.pitch, 0, p.roll, 1, 1, 1); X.mul(r, t1, t2);
      make(t1, 0, -h * sq, 0, 0, 0, 0, bulge, sq, bulge); X.mul(t2, t1, r);
    } else { make(t1, p.x, p.y, p.z, 0, 0, 0, bulge, sq, bulge); X.mul(r, t1, t2); for (i = 0; i < 12; i++) r[i] = t2[i]; }
    var T = J[1], H = J[0];
    X.mul(r, make(t1, H[0] + p.hipX, H[1], H[2], 0, p.hipT, p.hipR, 1, 1, 1), M[0]);
    X.mul(r, make(t1, T[0] + p.hipX * 0.6, T[1], T[2], p.lean, p.twist, p.side, 1, 1, 1), M[1]);
    X.mul(M[1], make(t1, J[2][0] - T[0], J[2][1] - T[1], J[2][2] - T[2], p.nod, p.turn, p.tilt, 1, 1, 1), M[2]);
    X.mul(M[1], make(t1, J[3][0] - T[0], J[3][1] - T[1], J[3][2] - T[2], p.la, 0, p.lo, 1, 1, 1), M[3]);
    X.mul(M[1], make(t1, J[4][0] - T[0], J[4][1] - T[1], J[4][2] - T[2], p.ra, 0, -p.ro, 1, 1, 1), M[4]);
    X.mul(M[0], make(t1, J[5][0] - H[0], J[5][1] - H[1], J[5][2] - H[2], p.ll, 0, p.llo, 1, 1, 1), M[5]);
    X.mul(M[0], make(t1, J[6][0] - H[0], J[6][1] - H[1], J[6][2] - H[2], p.rl, 0, -p.rlo, 1, 1, 1), M[6]);
    var limbs = o.far ? look.far : look.limbs, a = o.alpha === undefined ? 1 : o.alpha, dark = o.dark, tint = o.tint, glow = o.glow || 0, flash = o.flash || 0, mood = o.mood;
    for (n = 0; n < 7; n++) {
      list = limbs[n]; m = M[n];
      for (i = 0; i < list.length; i++) {
        q = list[i];
        X.mul(m, q.m, t2);
        if (dark) g.pushXf(q.kind, t2, dark, q.a * a, 0, 0, 0.5, null, 0, 0);
        else g.pushXf(q.kind, t2, tint && q.tint ? tint : q.c, q.a * a, q.st, q.mat, q.glow + glow, q.face && mood ? mood : q.dec, q.dw, flash);
      }
    }
    if (o.neck && look.person) {
      // a neon necklace, for whoever came by ring
      X.mul(M[1], NECK, t2);
      g.pushXf('torus', t2, o.neck, a, 0, 2, 0.6, null, 0, flash);
    } else if (o.neck) {
      make(t1, 0, look.tall * 0.62, 0.1, 0, 0, 0, 1.5, 1.5, 1.5); X.mul(M[1], t1, t2);
      g.pushXf('torus', t2, o.neck, a, 0, 2, 0.6, null, 0, flash);
    }
    this.drawn++;
    return M;
  };
  var NECK = X.make(0, 2.02, 0.02, 0.12, 0, 0, 1.72, 1.35, 1.5);

  /* Fill this.p for somebody: how is what they are doing, t for how long (in
     beats), beat the song's with their own place in the ripple, seed theirs. */
  Troupe.prototype.pose = function (how, t, beat, seed, look, o) {
    var p = rest(this.p), a = this.a, s, k, u;
    a.beat = beat; a.seed = seed; a.fem = look.fem; a.phase = beat * PI * 2;
    switch (how) {
      case 'line':                                            // hands on the shoulders in front
        k = step(p, beat, 1);
        p.la = p.ra = -1.45; p.lo = p.ro = 0.03; p.lean = 0.2; p.nod = -0.16; p.tilt = sin(beat * PI) * 0.06;
        break;
      case 'loose':                                           // arms in the air: anybody's
        k = step(p, beat, 1.15); s = sin(beat * PI + seed);
        p.la = -2.75 + s * 0.22; p.ra = -2.75 - s * 0.22; p.lo = 0.32 + s * 0.2; p.ro = 0.32 - s * 0.2; p.nod = -0.12; p.tilt = s * 0.12;
        break;
      case 'bop':                                             // enjoying themselves
        s = sin(beat * PI + (seed % 2) * PI); k = abs(sin(beat * PI));
        u = floor(seed * 7) % 4;
        p.y = k * 0.18; p.sq = 0.95 + k * 0.06; p.hipR = s * 0.09; p.hipX = -s * 0.07; p.tilt = s * 0.09;
        if (u === 0) { p.la = -1.2 - s * 0.5; p.ra = -1.2 + s * 0.5; p.lo = p.ro = 0.35; }
        else if (u === 1) { p.la = p.ra = -2.6 - k * 0.2; p.lo = 0.2 + s * 0.25; p.ro = 0.2 - s * 0.25; }
        else if (u === 2) { p.la = p.ra = -1.55; p.lo = p.ro = -0.2 + k * 0.4; }
        else { p.la = -0.5 - s * 0.5; p.ra = -0.5 + s * 0.5; p.lo = p.ro = 0.6; p.twist = s * 0.25; }
        break;
      case 'shy':                                             // a drink, and a good look at their own shoes
        s = sin(beat * PI * 0.5 + seed);
        p.ra = -1.25 + sin(beat * PI * 0.25 + seed) * 0.12; p.ro = -0.28; p.la = -0.12; p.lo = 0.03; p.nod = 0.16; p.tilt = s * 0.05; p.side = s * 0.03; p.sq = 0.99 + s * 0.006;
        break;
      case 'keen':                                            // hands up: me, me, me
        k = abs(sin(beat * TAU));
        p.la = p.ra = -2.9 - k * 0.15; p.lo = p.ro = 0.2 + k * 0.14; p.y = k * 0.34; p.sq = 0.94 + k * 0.09; p.nod = -0.28;
        break;
      case 'wave': P.wave_on(p, t * 0.5, a); p.y = abs(sin(beat * PI)) * 0.2; break;
      case 'run':
        s = sin(t * 9); p.ll = s * 0.95; p.rl = -s * 0.95; p.la = -2.2 + s * 0.3; p.ra = -2.2 - s * 0.3; p.lo = p.ro = 0.35; p.y = abs(cos(t * 9)) * 0.3; p.lean = 0.2; p.nod = -0.15;
        break;
      case 'hop':                                             // over your shoulder: u is how far through the air
        u = t; p.spin = TAU * PK.ease.outQuad(min(1, u)); p.la = p.ra = -2.6; p.lo = p.ro = 0.4; p.ll = -0.9 + u * 0.8; p.rl = 0.35 - u * 0.3; p.nod = -0.2; p.sq = 1.08;
        break;
      case 'fly':                                             // knocked for six
        p.pitch = t * 5; p.roll = sin(t * 4 + seed) * 0.8; p.la = -1.6 + sin(t * 9) * 1.2; p.ra = -1.6 + cos(t * 8) * 1.2; p.lo = p.ro = 0.6; p.ll = sin(t * 7) * 0.9; p.rl = cos(t * 8) * 0.9;
        break;
      case 'dizzy': P.cg_sit(p, 9 + t * 0.5 + seed, a); p.tilt = sin(beat * PI * 1.5 + seed) * 0.28; p.nod = 0.1 + cos(beat * PI * 1.5 + seed) * 0.16; break;
      case 'lost':                                            // where have you gone?
        s = sin(beat * PI); p.ra = -2.45; p.ro = -0.35; p.la = -0.2; p.lo = 0.2; p.turn = sin(beat * PI * 0.5 + seed) * 0.8; p.nod = -0.08; p.y = abs(s) * 0.12; p.lean = 0.08;
        break;
      case 'dance': (P[SOFT[floor(seed * 5) % SOFT.length]] || P.d_bounce)(p, t, a); break;
      case 'cheer': P.cheer(p, beat * 0.55 + seed, a); break;
      case 'freeze': p.la = p.ra = 0.05; p.lo = p.ro = 0.05; break;
      case 'giggle': s = sin(t * 26) * 0.03; p.lean = -0.22; p.la = -0.6; p.ra = -1.5; p.ro = -0.3; p.lo = 0.2; p.nod = 0.1; p.x = s; break;
      default: if (P[how]) P[how](p, t, a); else P.idle(p, t, a);
    }
    if (look.quad) four(p, o, beat, how === 'line' || how === 'loose' ? 'kick' : how);
    else if (look.hop) { p.y = max(p.y, abs(sin(beat * PI)) * 0.5); p.ll = p.rl = p.llo = p.rlo = 0; }
    return p;
  };

  CG.Troupe = Troupe; CG.LIMBS = NAMES;
  void UP;
})(typeof window !== 'undefined' ? window : globalThis);
