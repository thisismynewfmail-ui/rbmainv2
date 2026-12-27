/* DUST BUNNY -- roll up the map, from a crumb to a house. */
(function (global) {
  'use strict';
  var PK = global.PK, X = PK.xf;
  var TAU = Math.PI * 2, clamp = PK.clamp;

  var DB = PK.DB = PK.DB || {};

  // ================================================================ numbers
  /* Nine sizes, each exactly twice the last; the tenth is MAX. */
  DB.MAX = 10;
  DB.NEED = { gentle: [8, 16, 25, 32, 40, 43, 43, 40, 32], normal: [10, 18, 28, 36, 44, 48, 48, 44, 36] };
  DB.POINTS = [10, 12, 15, 20, 25, 35, 50, 70, 100, 4000];
  DB.SHARE = [1, 0.5, 0.2, 0.05];              // of a ring's N: your own size, one down, two down, crumbs
  DB.SWELL = 0.6;                              // how much of a doubling you grow while the ring fills
  DB.STEPS = [[0, 1], [8, 2], [20, 3], [40, 4], [70, 5]];   // a chain this long is worth this much
  DB.WINDOW = [[10, 1.20], [25, 1.05], [50, 0.95], [1e9, 0.85]];
  DB.HEAT = ['#b9a9f0', '#b9a9f0', '#7fe8c0', '#ffd24a', '#ff9a3c', '#ff6fb8'];      // the ring's colour at x1 .. x5
  DB.rad = function (size) { return Math.pow(2, size - 1); };
  DB.radius = function (size, ring) { return Math.pow(2, size - 1 + (size < DB.MAX ? DB.SWELL * ring : 0)); };
  /* the ball as it is drawn: it hardly grows, so that the world seems to shrink */
  DB.drawn = function (R) { return 3.75 * Math.pow(R, 0.08); };
  DB.multOf = function (chain) { var m = 1; for (var i = 0; i < DB.STEPS.length; i++) if (chain >= DB.STEPS[i][0]) m = DB.STEPS[i][1]; return m; };
  DB.windowOf = function (chain) { for (var i = 0; i < 4; i++) if (chain < DB.WINDOW[i][0]) return DB.WINDOW[i][1]; return 0.85; };

  /* as big as...: [across in cm, what] */
  DB.AS_BIG_AS = [
    [0.4, 'a grain of rice'], [0.8, 'a lentil'], [1.2, 'a pea'], [2, 'a grape'], [3, 'a walnut'], [4, 'a table-tennis ball'], [5.2, 'a satsuma'], [6.7, 'a tennis ball'],
    [9, 'an orange'], [12, 'a big mug'], [16, 'a teapot'], [22, 'a football'], [30, 'a pumpkin'], [40, 'a cat, curled up'], [50, 'a very big cake'], [60, 'a beach ball'],
    [80, 'a paddling pool'], [100, 'a washing machine'], [130, 'a sheep'], [170, 'a wardrobe'], [220, 'a hippo'], [260, 'a garden shed'], [330, 'a caravan'],
    [410, 'a car'], [550, 'an elephant'], [680, 'an ice-cream van'], [820, 'a bungalow'], [1050, 'a house'], [1400, 'a bus'], [2000, 'a blue whale, folded'],
    [2600, 'a lighthouse, lying down'], [3400, 'an airliner'], [4500, 'the middle of a football pitch'], [7000, 'a hill']
  ];
  DB.asBigAs = function (cm) {
    var best = DB.AS_BIG_AS[0], b = 1e9;
    DB.AS_BIG_AS.forEach(function (r) { var d = Math.abs(Math.log(r[0] / cm)); if (d < b) { b = d; best = r; } });
    return best[1];
  };
  DB.lengthText = function (cm) {
    if (cm < 1) return Math.round(cm * 10) + ' mm';
    if (cm < 100) return (cm < 10 ? Math.round(cm * 10) / 10 : Math.round(cm)) + ' cm';
    return (cm < 1000 ? (cm / 100).toFixed(1) : Math.round(cm / 100)) + ' m';
  };

  // ============================================================== the world
  /* One run on one map.  The other files hang their parts on its prototype. */
  function World(ctx) {
    var w = this, def = ctx.map;
    w.ctx = ctx; w.g = ctx.g; w.fx = ctx.fx; w.cam = ctx.cam; w.ui = ctx.ui; w.snd = ctx.sound; w.tw = ctx.tw;
    w.hud = !ctx.demo; w.calm = ctx.calm;
    w.plain = !def.kinds;
    if (w.plain) for (var k in DB.PLAIN) if (def[k] === undefined || k === 'kinds') def[k] = DB.PLAIN[k];
    w.def = def; w.mapId = ctx.mapId; w.cm = def.cm || 1;
    w.rng = ctx.rng; w.day = PK.rng(ctx.daily);
    w.need = def.gentle ? DB.NEED.gentle : DB.NEED.normal;
    w.now = 0; w.t = 0; w.clock = def.clock || 150; w.phase = 'wait';
    w.first = !ctx.demo && !ctx.app.autoplay && !!def.lesson && ctx.progress.plays === 0;
    w.evs = {}; w.rules = {}; w.data = {};
    w.chain = 0; w.chainT = 0; w.best = 0; w.mult = 1; w.popT = 0; w.eaten = 0; w.counts = { topples: 0, froze: 0, bonks: 0, caught: 0, wedged: 0, dashes: 0 };
    w.S = 1; w.ax = 0; w.ay = 0; w.az = 0;               // the root: (place - a) * S
    w.reached = [0, 0];                                  // when each size was first reached
    w.timeUp = false;
    w.sounds();
    w.build();                                           // things.js: ground, kinds, layout
    w.thumb = new DB.Thumb(w);
    w.ball = new DB.Ball(w);
    w.bunny = new DB.Bunny(w);
    w.lens = new DB.Lens(w);
    w.hunters = DB.hunters(w);
    w.hunter = w.hunters[0] || null;
    w.power = null;
    w.keepsakes();                                       // closet.js: socks, the Golden Nooger, ghosts
    w.twist = def.twist ? def.twist(w) || {} : {};
    w.fresh(true);
    if (DB.Bot) w.bot = new DB.Bot(w);
    if (w.first && DB.Lesson) w.lesson = new DB.Lesson(w);
    w.lens.snap();
    w.anchor(0);
  }
  DB.World = World;
  var W = World.prototype;

  /* Events: something has happened.  w.on('eat', function (t, got) {}) */
  W.on = function (name, fn) { (this.evs[name] = this.evs[name] || []).push(fn); return this; };
  W.emit = function (name, a, b, c) {
    var l = this.evs[name];
    if (l) for (var i = 0; i < l.length; i++) l[i](a, b, c);
  };
  /* Rules: a number (or a yes) on its way to being used, handed through every
     function that has asked to see it.  w.rule('points', function (v, t) { return v * 2; }) */
  W.rule = function (name, fn) { (this.rules[name] = this.rules[name] || []).push(fn); return this; };
  W.ask = function (name, v, a, b) {
    var l = this.rules[name];
    if (l) for (var i = 0; i < l.length; i++) v = l[i](v, a, b);
    return v;
  };

  // ---------------------------------------------------------- where things are
  /* a place in the world, in the picture's own space (for effects and pops) */
  W.at = function (x, y, z) { return [(x - this.ax) * this.S, (y - this.ay) * this.S, (z - this.az) * this.S]; };
  /* how far a place is from the middle of the ball, in ball's radiuses */
  W.dist = function (x, z) { var b = this.ball, dx = x - b.x, dz = z - b.z; return Math.sqrt(dx * dx + dz * dz) / b.R; };

  /* The root moves with the ball.  Whatever is flying about in the picture
     stays behind with the world instead of being carried along. */
  W.anchor = function (dt) {
    var b = this.ball, was = [this.ax, this.ay, this.az, this.S], c = this.lens;
    this.S = c.S; this.ax = b.x; this.az = b.z; this.ay = c.y;
    if (!dt) return;
    var k = this.S / was[3], dx = (was[0] - this.ax) * this.S, dy = (was[1] - this.ay) * this.S, dz = (was[2] - this.az) * this.S;
    if (dx || dy || dz || k !== 1) drift(this.fx, k, dx, dy, dz);
  };
  function drift(fx, k, dx, dy, dz) {
    var i, j, p, n = fx.ps.count, a = fx.ps.pos, o = fx.ps.origin;
    for (i = 0; i < n; i++) {
      a[i * 3] = a[i * 3] * k + dx; a[i * 3 + 1] = a[i * 3 + 1] * k + dy; a[i * 3 + 2] = a[i * 3 + 2] * k + dz;
      o[i * 3] = o[i * 3] * k + dx; o[i * 3 + 1] = o[i * 3 + 1] * k + dy; o[i * 3 + 2] = o[i * 3 + 2] * k + dz;
    }
    for (i = 0; i < fx.bits.length; i++) { p = fx.bits[i].p; p[0] = p[0] * k + dx; p[1] = p[1] * k + dy; p[2] = p[2] * k + dz; if (fx.bits[i].floor !== undefined) fx.bits[i].floor = fx.bits[i].floor * k + dy; }
    for (i = 0; i < fx.rings.length; i++) { p = fx.rings[i].p; p[0] = p[0] * k + dx; p[1] = p[1] * k + dy; p[2] = p[2] * k + dz; }
    for (j in fx.trails) for (i = 0; i < fx.trails[j].pts.length; i++) { p = fx.trails[j].pts[i]; p[0] = p[0] * k + dx; p[1] = p[1] * k + dy; p[2] = p[2] * k + dz; }
    // the weather hangs in the place too: this is what makes the air rush past
    for (j = 0; j < fx.sky.length; j++) {
      var s = fx.sky[j], u = dx / (s.reach * 2), v = dy / (s.high * 2), q = dz / (s.reach * 2);
      for (i = 0; i < s.bits.length; i++) { s.bits[i].x += u; s.bits[i].y += v; s.bits[i].z += q; }
    }
  }

  // ================================================================ the score
  /* Points, worth more the longer the chain; ``raw`` is not multiplied. */
  W.points = function (n, at, o) {
    o = o || {};
    if (this.phase !== 'play' && this.phase !== 'last' && !o.always) return 0;
    if (!o.raw) n *= this.mult;
    n = Math.round(this.ask('points', n, o.t || null));
    if (n) this.ctx.add(n, this.hud && at ? at : null, { label: o.label, color: o.color || '#ffffff', size: o.size || 20 });
    return n;
  };
  /* a feat of the map's own: a word, some points and a fuss of the right size */
  W.feat = function (word, n, o) {
    o = o || {};
    var b = this.ball, at = this.at(b.x, b.y + b.R * 2.6, b.z);
    if (n) this.points(n, null, { raw: true });
    if (this.hud && word) this.ui.call(word, { color: o.color || '#ffd95e', sub: n ? '+' + PK.comma(n) : o.sub, small: o.small !== false && !o.big, icon: o.icon });
    if (o.sound !== '') this.snd.play(o.sound || 'great', { step: o.step || 0 });
    if (o.stars !== 0) this.fx.stars(at, o.color || '#ffd95e', o.stars || 10);
    PK.device.buzz(o.buzz || 24);
    this.emit('feat', word, n);
  };

  /* One more in the chain.  It lives as long as something is eaten inside its
     window; miss one and it falls to the step below, not to nothing. */
  W.link = function () {
    this.chain++; this.chainT = this.window();
    if (this.chain > this.best) this.best = this.chain;
    var m = DB.multOf(this.chain);
    if (m > this.mult) this.stepUp(m);
    this.mult = m;
  };
  W.window = function () { return DB.windowOf(this.chain) + (this.fluff.chain || 0); };
  W.slip = function (steps) {
    var i = 0, j;
    for (j = 0; j < DB.STEPS.length; j++) if (this.chain >= DB.STEPS[j][0]) i = j;
    if (!this.chain) return;
    var was = this.mult;
    this.chain = DB.STEPS[Math.max(0, i - steps)][0]; this.chainT = this.chain ? this.window() : 0;
    this.mult = DB.multOf(this.chain);
    if (this.mult < was) { this.snd.play('db_slip', { step: this.mult }); this.bunny.ringKick(-0.5); }
    this.emit('slip', this.mult);
  };
  W.stepUp = function (m) {
    this.snd.play('db_step', { step: m });
    PK.device.buzz([15, 20, 15]);
    this.bunny.flash(m); this.lens.kick(-0.5);
    this.emit('mult', m);
  };

  /* A share of the ring, and what happens when it closes. */
  W.fillRing = function (share) {
    var b = this.ball;
    if (b.size >= DB.MAX) return;
    b.ring += share;
    if (b.ring < 1) return;
    this.double(Math.min(0.3, b.ring - 1));
  };
  W.double = function (over) {
    var b = this.ball, n = ++b.size, first = !this.reached[n];
    b.ring = n >= DB.MAX ? 0 : over || 0;
    if (first) { this.reached[n] = Math.max(0.01, this.t); this.points(250 * n, null, { raw: true }); }
    b.pop();
    this.fresh();
    this.lens.pull();
    this.bunny.floomp();
    this.floomp(n, first);
    this.emit('size', n, first);
    if (n >= DB.MAX) this.goMax();
  };
  /* the sticker, the noise and the dust */
  W.floomp = function (n, first) {
    var b = this.ball, cm = b.wide0() * this.cm, name = this.def.words ? this.def.words[n - 1] : null;
    this.snd.play('db_floomp', { step: Math.max(0, n - 2) });
    PK.device.buzz([20, 30, 60]);
    this.ctx.freeze(0.05); this.ctx.slow(0.35, 0.28);
    this.lens.shake(0.12 + 0.03 * n);
    this.fx.ring([0, 0.2, 0], '#ffffff', b.draw * 1.2, b.draw * 5, 0.8, { w: 0.5 });
    for (var i = 0; i < 14; i++) {
      var a = i / 14 * TAU;
      this.fx.spawn({ p: [Math.sin(a) * b.draw, 0.4, Math.cos(a) * b.draw], v: [Math.sin(a) * 26, 1.4, Math.cos(a) * 26], life: 0.55, size: 1.5, grow: 2.4, gravity: 0, shape: 'puff', colors: [this.fluff.c[0], '#ffffff'] });
    }
    if (!this.hud || !first || n >= DB.MAX) return;
    if (name) this.ui.call(name, { small: true, color: '#ffffff', hold: 1.2 });
    else this.ui.call(DB.lengthText(cm), { color: '#ffffff', sub: DB.asBigAs(cm), hold: 1.25, small: true });
  };

  // ================================================================= the clock
  W.begin = function () {
    if (this.phase !== 'wait') return;
    this.phase = 'play';
    this.bunny.wake();
    this.emit('start');
  };
  W.tick = function (dt) {
    if (this.phase === 'play') {
      this.t += dt;
      if (!this.lesson || !this.lesson.holdClock()) this.clock -= dt;
    } else if (this.phase === 'last') { this.t += dt; this.lastT += dt; }
    if (this.chain) {
      this.chainT -= dt;
      if (this.chainT <= 0) {
        if (this.phase === 'last') { this.chain = 0; this.mult = 1; } else this.slip(1);
      }
    }
    if (this.phase === 'play' && this.clock <= 0) this.zero();
    else if (this.phase === 'last' && (!this.chain || this.lastT > 8)) this.runOut();
  };
  /* 0:00 is not quite the end: while the chain is alive, so are you */
  W.zero = function () {
    this.clock = 0;
    if (this.chain < 2) { this.runOut(); return; }
    this.phase = 'last'; this.lastT = 0;
    this.snd.lowpass(0.55); this.snd.play('heartbeat_one');
    if (this.hud) this.ui.call('LAST CHAIN!', { color: '#ff6f8f', small: true, sub: 'Keep it alive' });
    this.emit('last');
  };

  // ================================================================== the HUD
  PK.icons.db_size = '<path d="M3.5 12h17M3.5 12l3.6-3.6M3.5 12l3.6 3.6M20.500 12l-3.600-3.600M20.500 12l-3.600 3.600"/>';
  PK.icons.db_sock = '<path d="M9 3.500h7v9.200l-6.400 6.700a3.600 3.600 0 0 1-5.200-5l4.600-4.700z"/><path d="M9 7h7"/>';
  PK.icons.db_fluff = '<circle cx="12" cy="14.500" r="6"/><path d="M9.600 9 8 2.800M14.400 9 16 2.800"/>';
  W.board = function () {
    if (!this.hud || this.phase === 'done') return;
    var ui = this.ui, b = this.ball, play = this.phase === 'play' || this.phase === 'wait';
    if (this.def.chip) this.def.chip(this);
    else if (play) ui.timer(this.clock);
    else if (this.phase === 'last') ui.chip('timer', '0:00', { icon: 'heart', warn: true, bump: false });
    var cm = b.wide0() * this.cm, txt = this.def.words ? null : DB.lengthText(cm);
    if (txt && txt !== this.wideWas) { this.wideWas = txt; ui.chip('size', txt, { icon: 'db_size', bump: false, color: '#c9b8ff' }); }
    if (this.mult !== this.multWas || this.mult > 1) {
      this.multWas = this.mult;
      ui.combo(this.mult > 1 ? this.mult : 0, this.chainT / this.window());
      ui.n.combo.style.setProperty('--heat', ((this.mult - 1) / 4).toFixed(2));
    }
  };

  // ================================================================ the sounds
  W.sounds = function () {
    var s = this.snd;
    if (DB.heard || !s.register) return;
    DB.heard = true;
    DB.voices(s);
  };
  /* everything of the game's own; the notes come out in the music's key */
  DB.voices = function (s) {
    // eating: a note that climbs with the chain, and under it the thing's own weight
    s.register('db_eat', function (a, o) {
      var z = o.z || 1, low = [0, 1500, 1050, 760, 520, 360, 250, 170, 118, 84, 60][z], v = o.soft ? 0.5 : 1;
      a.note('marimba', z < 6 ? 72 : 60, { vol: 0.5 * v });
      if (z > 3) a.note('kalimba', 60, { vol: 0.2 * v });
      a.tone({ f: low * 1.5, to: low * 0.7, dur: 0.05 + z * 0.014, vol: (0.10 + z * 0.028) * v, type: z < 4 ? 'triangle' : 'sine' });
      a.noise({ f: z < 4 ? 3600 - z * 600 : 900 - z * 60, kind: z < 4 ? 'hp' : 'lp', dur: 0.03 + z * 0.009, vol: (0.05 + z * 0.014) * v });
    }, { tuned: true, gap: 0.028, max: 7 });
    s.register('db_crumb', function (a) { a.tone({ f: 2100, to: 2700, dur: 0.022, vol: 0.05 }); }, { gap: 0.05, max: 3 });
    s.register('db_step', function (a) {
      var n = a.step || 2;
      a.run('glock', [60, 64, 67, 72, 76].slice(0, n + 1).map(function (m) { return m + 12; }), { gap: 0.045, vol: 0.42 });
      a.noise({ f: [1800, 5200], kind: 'bp', q: 2, dur: 0.2, vol: 0.08 });
    }, { tuned: true, own: true, wet: 0.2 });
    s.register('db_slip', function (a) { a.run('marimba', [67, 60], { gap: 0.08, vol: 0.3 }); }, { tuned: true, own: true });
    s.register('db_floomp', function (a) {
      a.noise({ f: [500, 2600], kind: 'bp', q: 0.8, dur: 0.13, vol: 0.12, a: 0.1 });
      a.tone({ f: 190, to: 52, dur: 0.55, vol: 0.62, at: 0.1, type: 'sine' });
      a.noise({ f: [1400, 160], kind: 'lp', dur: 0.5, vol: 0.34, at: 0.1, color: 'pink' });
      a.run('glock', [72, 76, 79, 84], { at: 0.14, gap: 0.055, vol: 0.34 });
      a.note('brass', 48, { at: 0.12, dur: 0.4, vol: 0.32 });
      for (var i = 0; i < 9; i++) a.tone({ f: 900 + a.rnd(0, 1400), dur: 0.02, vol: 0.05 * (1 - i / 10), at: 0.32 + i * 0.05 });
    }, { tuned: true, wet: 0.3, duck: [0.5, 0.5] });
    s.register('db_dash', function (a) {
      a.noise({ f: [500, 3400], kind: 'bp', q: 1.2, dur: 0.24, vol: 0.4, a: 0.03 });
      a.tone({ f: 320, to: 920, dur: 0.16, vol: 0.16, type: 'triangle' });
    }, { gap: 0.1 });
    s.register('db_ears', function (a) { a.note('glock', 84, { vol: 0.34 }); a.note('glock', 91, { vol: 0.22, at: 0.05 }); }, { tuned: true, wet: 0.2 });
    s.register('db_fweep', function (a) {
      a.tone({ f: 1250, to: 420, dur: 0.22, vol: 0.16, at: 0.03, type: 'triangle', vib: [22, 60] });
      a.noise({ f: [2600, 700], kind: 'bp', q: 3, dur: 0.2, vol: 0.12, at: 0.03 });
      a.run('marimba', [64, 57], { at: 0.1, gap: 0.09, vol: 0.3 });
    }, { tuned: true, gap: 0.12 });
    s.register('db_skid', function (a) { a.noise({ f: [1500, 480], kind: 'bp', q: 2.6, dur: 0.26, vol: 0.2, color: 'pink' }); a.tone({ f: 260, to: 150, dur: 0.2, vol: 0.05, type: 'sawtooth', lp: 700 }); }, { gap: 0.3 });
    s.register('db_hush', function (a) { a.noise({ f: [1300, 260], kind: 'lp', dur: 0.4, vol: 0.2, color: 'pink' }); a.tone({ f: 150, to: 96, dur: 0.3, vol: 0.2 }); }, { gap: 0.4, duck: [0.4, 0.5] });
    s.register('heartbeat_one', function (a) { a.tone({ f: 74, to: 46, dur: 0.16, vol: 0.6 }); a.tone({ f: 64, to: 42, dur: 0.18, vol: 0.42, at: 0.19 }); }, { gap: 0.3 });
    s.register('db_oh', function (a) { a.note('ooh', 67, { dur: 0.34, vol: 0.5, bend: -3, bt: 0.3 }); }, { tuned: true, wet: 0.3 });
    s.register('db_timber', function (a) {
      a.tone({ f: 300, to: 1500, dur: 0.24, vol: 0.12, type: 'triangle' });
      a.note('trumpet', 72, { at: 0.1, dur: 0.12, vol: 0.3 }); a.note('trumpet', 67, { at: 0.24, dur: 0.22, vol: 0.34 });
    }, { tuned: true, gap: 0.2 });
    s.register('db_boink', function (a) { a.tone({ f: 180, to: 520, dur: 0.12, vol: 0.2 }); a.tone({ f: 520, to: 300, dur: 0.14, vol: 0.12, at: 0.1 }); }, { gap: 0.06 });
    s.register('db_pop', function (a) { a.tone({ f: 240, to: 980, dur: 0.07, vol: 0.4 }); a.noise({ f: 2400, dur: 0.05, vol: 0.2, at: 0.04 }); a.note('marimba', 72, { at: 0.05, vol: 0.4 }); }, { tuned: true });
    s.register('db_gulp', function (a) {
      a.tone({ f: 340, to: 70, dur: 0.34, vol: 0.6 }); a.tone({ f: 90, to: 210, dur: 0.16, vol: 0.4, at: 0.36 });
      a.noise({ f: [900, 200], kind: 'lp', dur: 0.4, vol: 0.3 }); a.run('brass', [48, 55, 60], { at: 0.45, gap: 0.07, dur: 0.3, vol: 0.4 });
    }, { tuned: true, wet: 0.2, duck: [0.5, 0.6] });
    s.register('db_notice', function (a) { a.note('bassoon', 41, { dur: 0.5, vol: 0.5 }); a.note('strings', 58, { dur: 0.6, vol: 0.2, at: 0.05 }); a.note('strings', 59, { dur: 0.6, vol: 0.2, at: 0.05 }); }, { tuned: true, gap: 1 });
    s.register('db_strip', function (a) { a.noise({ f: [700, 1700], kind: 'bp', q: 5, dur: 0.07, vol: 0.3 }); a.tone({ f: 420, to: 620, dur: 0.05, vol: 0.12, type: 'triangle' }); }, { gap: 0.03 });
    s.register('db_max', function (a) {
      a.tone({ f: 62, to: 34, dur: 1.4, vol: 0.8 }); a.noise({ f: [700, 90], kind: 'lp', dur: 1.2, vol: 0.5, color: 'brown' });
      a.note('bell', 48, { vol: 0.6, at: 0.03 }); a.note('bell', 55, { vol: 0.4, at: 0.1 });
    }, { tuned: true, wet: 0.7, duck: [0.7, 1] });
    s.register('db_ting', function (a) { a.hit('triangle', { vol: 0.6 }); a.note('glock', 96, { vol: 0.4 }); }, { tuned: true, wet: 0.5 });
    s.register('db_boioing', function (a) { a.tone({ f: 220, to: 660, dur: 0.5, vol: 0.24, vib: [13, 240], type: 'triangle' }); a.note('whistle', 79, { dur: 0.4, vol: 0.3, bend: 7, bt: 0.4 }); }, { tuned: true, wet: 0.2 });
    s.register('db_burp', function (a) { a.fm({ f: 86, to: 60, ratio: 0.5, index: 6, dur: 0.5, vol: 0.4 }); a.noise({ f: 220, kind: 'lp', dur: 0.5, vol: 0.4, color: 'brown' }); }, {});
    s.register('db_whump', function (a) { a.tone({ f: 120, to: 34, dur: 0.6, vol: 0.8 }); a.noise({ f: [900, 120], kind: 'lp', dur: 0.4, vol: 0.5 }); a.hit('spring', { vol: 0.2 }); }, { wet: 0.2 });
  };

  // ================================================================ the camera
  /* How the picture is framed, by the shape of the glass: far back, high up
     (small and big), tilted down, the lens, all in drawn ball's radiuses */
  var FRAMES = {
    phone: { back: 12, up: [6.6, 7.8], tilt: [22.5, 25], fov: 58 },
    tablet: { back: 12, up: [6.6, 7.2], tilt: [21, 21.5], fov: 50 },
    wide: { back: 11, up: [4.6, 5.4], tilt: [15, 17], fov: 40 }
  };
  function Lens(w) {
    this.w = w;
    this.yaw = w.ball.h; this.turn = 0; this.waitT = 0; this.look = 0; this.lookT = 0;
    this.S = DB.drawn(1); this.R = 1; this.y = w.ball.y; this.back = 0; this.lag = [0, 0]; this.roofK = 0; this.chaseK = 0; this.roll = 0; this.tip = 0;
    this.over = null;                         // somebody else has the camera: {eye, target, fov, k}
    this.pullT = 1; this.pullFrom = 1; this.fovK = 0; this.hold = 0;
  }
  Lens.prototype.frame = function () {
    var a = this.w.g.aspect;
    return a > 1.15 ? FRAMES.wide : (this.w.g.cssW > 600 ? FRAMES.tablet : FRAMES.phone);
  };
  Lens.prototype.snap = function () { var b = this.w.ball; this.yaw = b.h; this.R = b.R; this.S = DB.drawn(b.R) / b.R; this.y = b.y; this.pullT = 1; this.update(0); };
  Lens.prototype.shake = function (k) { this.w.cam.shake(k); };
  Lens.prototype.kick = function (deg) { this.w.cam.zoomKick(deg); };
  /* the world takes a step back: from what it was to what it now is, a little too far, and settles */
  Lens.prototype.pull = function () { this.pullFrom = this.R; this.pullT = 0; };
  Lens.prototype.update = function (dt) {
    var w = this.w, b = w.ball, g = w.g, cam = w.cam, F = this.frame(), calm = w.calm;
    // the scale
    if (this.pullT < 1) {
      this.pullT = Math.min(1, this.pullT + dt / 0.9);
      var e = this.pullT < 0.12 ? 0 : PK.ease.outBack((this.pullT - 0.12) / 0.88);
      this.R = this.pullFrom * Math.pow(b.R / this.pullFrom, e);
    } else this.R = dt ? PK.approach(this.R, b.R, 7, dt) : b.R;
    this.S = DB.drawn(this.R) / this.R;
    var Rr = DB.drawn(this.R), k = Math.log(Math.max(1, this.R)) / Math.LN2 / 9;
    // up and down with the ground, a little late, so a hop is a hop
    this.y = dt ? PK.approach(this.y, b.y, b.air ? 5 : 9, dt) : b.y;
    if (this.y - b.y > b.R * 5) this.y = b.y + b.R * 5; else if (b.y - this.y > b.R * 5) this.y = b.y - b.R * 5;
    // the turn: it follows the way you are rolling, slower than you turn
    var err = PK.wrapAngle(b.h - this.yaw), max = calm ? 70 : 120, want = 0;
    if (b.v > 0.8 && !b.held && this.hold <= 0) {
      if (Math.abs(err) > 2.2) {
        this.waitT += dt;
        if (this.waitT > 0.7) want = PK.sign(err) * (calm ? 90 : 220);
      } else { this.waitT = 0; want = clamp(1.9 * err * 180 / Math.PI, -max, max); }
    } else this.waitT = 0;
    this.hold -= dt;
    this.turn = PK.approach(this.turn, want, 9, dt);
    var step = this.turn * Math.PI / 180 * dt;
    if (Math.abs(step) > Math.abs(err)) step = err;
    this.yaw = PK.wrapAngle(this.yaw + step);
    // a look round with the other thumb
    if (this.lookT > 0) this.lookT -= dt; else this.look = PK.approach(this.look, 0, 5, dt);
    // under something low, down it goes; chased from behind, back it goes
    this.roofK = PK.approach(this.roofK, b.roof ? 1 : 0, 4.5, dt || 1);
    this.chaseK = PK.approach(this.chaseK, w.chasedFrom ? 1 : 0, 2.6, dt);
    var back = F.back + 3 * this.chaseK, up = PK.lerp(F.up[0], F.up[1], k) + 1.6 * this.chaseK, tilt = PK.lerp(F.tilt[0], F.tilt[1], k);
    back = PK.lerp(back, F.back * 0.92, this.roofK); up = PK.lerp(up, F === FRAMES.wide ? 3.2 : 4.2, this.roofK); tilt = PK.lerp(tilt, F === FRAMES.wide ? 7 : 8, this.roofK);
    // it is on a string, not a stick
    var pull = b.v * 0.055 + (b.dash > 0 ? 0.35 : 0), lx = Math.sin(b.h) * pull, lz = Math.cos(b.h) * pull;
    this.lag[0] = PK.approach(this.lag[0], lx, 5, dt); this.lag[1] = PK.approach(this.lag[1], lz, 5, dt);
    this.fovK = PK.approach(this.fovK, b.dash > 0 ? 6 : b.v > 7.2 ? 2.5 : 0, 6, dt);
    var yaw = this.yaw + this.look, s = Math.sin(yaw), c = Math.cos(yaw), t = tilt * Math.PI / 180;
    var ox = -this.lag[0] * Rr, oz = -this.lag[1] * Rr;
    var eye = [ox - s * back * Rr, Rr + up * Rr, oz - c * back * Rr];
    var tgt = [eye[0] + s * Math.cos(t) * 40, eye[1] - Math.sin(t) * 40, eye[2] + c * Math.cos(t) * 40], fov = F.fov + this.fovK;
    var o = this.over;
    if (o) {
      o.t = (o.t || 0) + dt;
      var q = o.k === undefined ? PK.smooth(Math.min(1, o.t / (o.in || 0.5))) : o.k, v = o.shot(o.t);
      eye = PK.v3.lerp(eye, v.eye, q); tgt = PK.v3.lerp(tgt, v.target, q); fov = PK.lerp(fov, v.fov || fov, q);
    }
    cam.near = 0.8; cam.far = 620;
    cam.eye = eye; cam.target = tgt; cam.fov = fov; cam.hfov = 0;
    cam.roll = calm ? 0 : this.roll;
    this.f = [s, c]; this.eye = eye; this.back = back; this.tiltNow = t;
    // the shadow sits on what is in front of you
    g.shadow.size = 64; g.shadow.center = [s * 22, 0, c * 22];
  };
  Lens.prototype.free = function () { this.over = null; };
  /* the ball's radius on the glass, in CSS pixels */
  Lens.prototype.px = function () {
    var g = this.w.g, F = this.frame(), d = Math.sqrt(F.back * F.back + F.up[0] * F.up[0]);
    return clamp(g.cssH / 2 / Math.tan(F.fov * Math.PI / 360) / d, 45, 75);
  };
  DB.Lens = Lens;

  // ================================================================== the run
  W.update = function (dt) {
    this.now += dt;
    this.thumb.update();
    if (this.lesson) this.lesson.update(dt);
    if (this.phase === 'wait') this.bunny.sleep(dt);
    this.ball.update(dt);
    this.loosen_(dt);
    if (this.phase === 'play' || this.phase === 'last') this.eatRound(dt);
    for (var i = 0; i < this.hunters.length; i++) this.hunters[i].update(dt);
    this.fields(dt);
    if (this.phase === 'play' || this.phase === 'last' || this.phase === 'wait') { if (this.twist.update) this.twist.update(dt); this.emit('tick', dt); }
    if (this.power && this.power.update && (this.phase === 'play' || this.phase === 'last')) this.power.update(dt);
    this.keep(dt);
    this.tick(dt);
    if (this.scene) this.scene(dt);
    this.bunny.update(dt);
    this.lens.update(dt);
    this.anchor(dt);
    this.mood(dt);
    this.board();
  };
  /* the band thickens as you grow, as the chain climbs, as something comes */
  W.mood = function (dt) {
    this.moodT = (this.moodT || 0) - dt;
    if (this.moodT > 0) return;
    this.moodT = 0.4;
    var b = this.ball, k = 0.15 + 0.07 * b.size + 0.05 * (this.mult - 1) + (this.chased ? 0.15 : 0);
    if (this.turned) k = 1;
    if (this.phase === 'wait') k = 0.2;
    this.snd.intensity(this.ask('music', clamp(k, 0, 1)));
  };

  W.draw = function (g) {
    this.drawGround(g);
    this.drawThings(g);
    this.bunny.draw(g);
    for (var i = 0; i < this.hunters.length; i++) this.hunters[i].draw(g);
    this.drawKeepsakes(g);
    if (this.twist.draw) this.twist.draw(g);
    this.emit('draw', g);
    if (this.power && this.power.draw) this.power.draw(g);
    if (this.scenery) this.scenery(g);
    if (this.bot && this.ctx.demo) this.bot.show();
  };

  PK.game('dust_bunny', {
    orientation: 'any',
    howto: [
      { g: 'swipe-up', text: 'Rub the screen to roll', sub: 'The ball turns under your thumb' },
      { g: 'flick', text: 'Flick to knock over things one size too big', sub: 'When your ears are up' },
      { g: 'hold', text: 'Rest your thumb and freeze', sub: 'It cannot see you' },
      { g: 'drag-free', text: 'Fill the ring and you double', sub: 'Anything your size or smaller sticks' }
    ],
    menu: [
      { id: 'wardrobe', label: 'Fluff', icon: 'db_fluff', open: function (app) { DB.wardrobe(app); } },
      { id: 'files', label: 'Files', icon: 'book', open: function (app) { DB.files(app); } }
    ],
    card: { map: 'underbed', at: 30, seed: 7 },
    create: function (ctx) {
      var w = new World(ctx);
      return {
        w: w,
        start: function () { w.emit('ready'); },
        update: function (dt) { w.update(dt); },
        draw: function (g) { w.draw(g); },
        auto: function (dt) { if (w.bot) w.bot.update(dt); },
        resize: function () { w.lens.update(0); },
        pause: function () { w.emit('pause'); },
        resume: function () { w.thumb.drop(); w.emit('resume'); },
        dispose: function () { w.dispose(); },
        check: function () { return w.check(); },
        photo: function (what) { w.photo(what); }
      };
    }
  });
})(typeof window !== 'undefined' ? window : globalThis);
