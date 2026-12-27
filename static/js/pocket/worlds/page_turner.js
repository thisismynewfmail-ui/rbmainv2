/* PAGE TURNER -- a pop-up runner.  (The guide for maps goes here.) */
(function () {
  'use strict';
  var PK = window.PK, PT = PK.PT = PK.PT || {};
  var X = PK.xf, clamp = PK.clamp, clamp01 = PK.clamp01, lerp = PK.lerp, sin = Math.sin, cos = Math.cos, PI = Math.PI, TAU = PI * 2;

  // ================================================================ the numbers
  PT.LANE = 3.6;
  var G = 75, UP = 23.2;                         // a jump: 3.6 high, 0.62 s
  var SHIFT = 0.14, SLIDE = 0.60, FLIP = 0.25;   // seconds
  var COYOTE = 0.12, KEEP = 0.16, LATE = 0.09, DOWN = 0.12, MERCY = 0.45;
  var LEAD = 22, FULL = 30, REGEN = [0.7, 0.6, 0.5, 0.45, 0.4, 0.35];
  var PLOT = [0, 8, 20, 36, 56, 80];             // clean rows for x1 .. x6
  var COST = { side: 5, trip: 8, smash: 12 };
  PT.PLOT = PLOT;

  function regen(ch) { return ch < 6 ? REGEN[ch] : -0.15 - 0.35 * (ch - 6); }

  // ================================================================== the book
  /* What a map leaves out is filled in here, so that a book with nothing in
     it yet is still a plain road that can be run along. */
  PT.book = function (id, map) {
    var b = {}, k, hue = (PK.hash(id) % 360) / 360, plain = PK.color.hsl;
    for (k in map) b[k] = map[k];
    b.id = id;
    b.bpm = b.bpm || 116;
    b.lanes = b.lanes || 3;
    b.tellings = b.tellings || [
      { top: plain(hue, 0.6, 0.62), horizon: plain(hue, 0.5, 0.92), road: plain(hue, 0.35, 0.90), wall: plain(hue + 0.5, 0.55, 0.38), ink: plain(hue + 0.55, 0.7, 0.32), sun: [40, 48, '#fff4d8'] },
      { top: plain(hue + 0.55, 0.5, 0.24), horizon: plain(hue + 0.55, 0.4, 0.55), road: plain(hue + 0.55, 0.35, 0.42), wall: plain(hue + 0.1, 0.7, 0.62), ink: plain(hue + 0.12, 0.9, 0.82), sun: [-30, 45, '#cfe0ff'] }];
    b.accents = b.accents || ['#e2412e', '#5ba84a', '#ffd34e'];
    b.end = b.end || { colour: '#1b1430', foam: 'bubble' };
    b.cells = b.cells || {};
    b.codes = b.codes || {};
    b.props = b.props || {};
    b.places = b.places && b.places.length ? b.places : [{}];
    b.words = b.words && b.words.length ? b.words : [['BIG', 'giant'], ['HOT', 'dash'], ['BUN', 'bounce']];
    b.wear = b.wear || {};
    b.riff = b.riff || [0, 2, 4, 7, 4, 2, 0, -3, 0, 2, 4, 9, 7, 4, 2, 0];
    b.fin = b.fin || {};
    return b;
  };

  // =================================================================== the run
  function Run(ctx) {
    var R = this, book;
    R.ctx = ctx; R.g = ctx.g; R.fx = ctx.fx; R.cam = ctx.cam; R.snd = ctx.sound; R.ui = ctx.ui; R.demo = ctx.demo; R.calm = ctx.calm;
    R.book = book = PT.book(ctx.mapId, ctx.map);
    R.id = ctx.mapId;
    R.rng = ctx.rng; R.dice = PK.rng(ctx.seed ^ 0x5bd1e995);
    R.t = 0; R.real = 0; R.z = 0; R.beat = 0; R.tune = 0; R.v = PT.speedAt(0, 0);
    R.side = 0; R.flips = 0; R.waves = []; R.flipT = -9; R.flipWait = 0;
    R.rows = []; R.decks = []; R.holes = []; R.actors = []; R.dots = []; R.turns = []; R.ab = [0]; R.az = [0]; R.ai = 0;
    R.lead = LEAD; R.leadShown = LEAD + 8; R.clean = 0; R.mult = 1; R.points = 0; R.safe = 0; R.slowT = 0; R.slowK = 1; R.owed = 0; R.brake = 0; R.brakeK = 1;
    R.ch = 0; R.place = 0; R.pend = null; R.over = false; R.mode = 'run'; R.fingers = 0;
    R.count = { rows: 0, L: 0, B: 0, W: 0, G: 0, flips: 0, cliffs: 0, hits: 0, words: 0, letters: 0, smashed: 0, dots: 0, saves: 0, turned: 0 };
    R.phys = { jump: 1, air: 1, pace: 1, half: 1 };
    R.last = null; R.moves = []; R.scoreT = 0;
    R.me = { lane: (book.lanes - 1) >> 1, was: (book.lanes - 1) >> 1, u: (book.lanes - 1) >> 1, k: 1, y: 0, vy: 0, g: G, air: false, coyote: 0, slide: 0, next: 0, jumpAsk: 0, slideAsk: 0,
             dive: false, spin: 0, spinT: 1, how: '', lean: 0, floor: 0, fall: false, launch: null };
    R.twist = typeof book.twist === 'function' ? book.twist(R) || {} : book.twist || {};
    R.edition = ctx.opts.edition === undefined ? PT.edition(R) : ctx.opts.edition;
    R.deal_ = PT.dealer(R, PK.hash(R.id + '/' + ctx.daily + '/' + R.edition));
    R.stage = PT.stage(R);
    R.words = PT.words(R);
    R.tale = PT.tale(R);
    R.bot = PT.bot(R);
    R.hero = ctx.hero();
    R.pet = ctx.pet();
    R.hero.to('run', 0);
    this.camera(1, true);
    R.deal_.skip(ctx.opts.wait || 2.2);
    if (R.twist.start) R.twist.start(R.deal_);
    while (R.deal_.z < R.z + 150) R.deal_.more();
    R.stage.begin();
    hands(R);
  }
  var P = Run.prototype;
  PT.Run = Run;

  // ----------------------------------------------------- where things are
  /* across: lane 0 is the one on the left of the screen, which is +x */
  P.x = function (u) { return ((this.book.lanes - 1) / 2 - u) * PT.LANE; };
  /* A place on the road as a transform: x across, y up, z on.  A book may
     bend it (twist.place), and everything that stands on the road follows. */
  P.at = function (u, z, y, out) {
    if (this.twist.place) return this.twist.place(u, z, y || 0, out || new Array(12));
    out = out || new Array(12);
    out[0] = 1; out[1] = 0; out[2] = 0; out[3] = this.x(u);
    out[4] = 0; out[5] = 1; out[6] = 0; out[7] = y || 0;
    out[8] = 0; out[9] = 0; out[10] = 1; out[11] = z;
    return out;
  };
  P.point = function (u, z, y) { var m = this.at(u, z, y); return [m[3], m[7], m[11]]; };

  // the course: which beat reaches where.  Rows are laid on it by the dealer.
  P.anchor = function (beat, z) { this.ab.push(beat); this.az.push(z); };
  P.zAt = function (b) {
    var ab = this.ab, az = this.az, i = this.ai, n = ab.length - 1;
    while (i < n - 1 && b > ab[i + 1]) i++;
    this.ai = i;
    if (n < 1) return b * 60 / this.book.bpm * this.v;
    if (b > ab[n]) return az[n] + (b - ab[n]) * 60 / this.book.bpm * this.v;
    return az[i] + (az[i + 1] - az[i]) * (b - ab[i]) / (ab[i + 1] - ab[i]);
  };
  P.beatAt = function (z) {
    var ab = this.ab, az = this.az, i = Math.max(0, this.ai - 1), n = ab.length - 1;
    while (i < n - 1 && z > az[i + 1]) i++;
    if (z > az[n]) return ab[n] + (z - az[n]) / this.v * this.book.bpm / 60;
    return ab[i] + (ab[i + 1] - ab[i]) * (z - az[i]) / Math.max(0.001, az[i + 1] - az[i]);
  };
  /* seconds until the runner gets to z, if nothing happens */
  P.eta = function (z) { return (z - this.z) / Math.max(1, this.v); };

  // ------------------------------------------------------------- the rows
  function Row(R, spec) {
    for (var k in spec) this[k] = spec[k];
    this.R = R;
    this.cells = [spec.cells[0], spec.cells[1]];
    this.seed = R.deal_ ? R.deal_.rng.int(0, 1e6) : 0;
    this.up = 0; this.upT = -9; this.vis = R.side; this.visT = -9; this.next = -1; this.done = false; this.flat = 0; this.lanes = [];
  }
  /* what stands in a lane, now or in the other telling */
  Row.prototype.cell = function (lane, side) { return this.cells[side === undefined ? this.R.side : side].charAt(lane); };
  /* put something else there (a book's doing): it folds and unfolds in place */
  Row.prototype.set = function (lane, side, c) {
    var s = this.cells[side];
    if (s.charAt(lane) === c) return this;
    this.cells[side] = s.slice(0, lane) + c + s.slice(lane + 1);
    this.R.stage.redress(this, lane, side);
    return this;
  };
  P.row = function (spec) { return new Row(this, spec); };
  P.deal = function (row) {
    var R = this;
    R.rows.push(row);
    R.stage.dress(row);
    for (var side = 0; side < 2; side++) for (var l = 0; l < R.book.lanes; l++) R.lay(row, l, side);
    R.scatter(row);
  };
  /* ramps, tables and holes are more than a line across the road */
  P.lay = function (row, l, side) {
    var c = row.cells[side].charAt(l), prev = this.rows[this.rows.length - 2], was = prev && prev.cells[side] ? prev.cells[side].charAt(l) : '.', R = this;
    if (c === 'R') R.deck({ lane: l, side: side, z0: row.z - 3.5, z1: row.z + 5, ramp: 7, high: 3.6, row: row, code: 'R' });
    else if (c === 'T') {
      var on = was === 'T' || was === 'R', z0 = on && prev ? prev.z + 5 : row.z - Math.max(4, (row.z - row.z0) * 0.55);
      R.deck({ lane: l, side: side, z0: z0, z1: row.z + 5, high: 3.6, row: row, code: 'T', joined: on });
    }
  };
  /* A road up in the air: {lane, side (or null for both), z0, z1, high: a
     number or fn(z), ramp: how much of its start slopes up from the ground} */
  P.deck = function (d) {
    d.top = function (z) {
      if (z < d.z0 || z > d.z1) return -1;
      if (d.ramp && z < d.z0 + d.ramp) return d.high * (z - d.z0) / d.ramp;
      return typeof d.high === 'function' ? d.high(z, d) : d.high;
    };
    if (d.side === undefined) d.side = null;
    this.decks.push(d);
    if (this.stage) this.stage.deck(d);
    return d;
  };
  /* the ground under a place: a table's top if there is one no more than a
     step above the feet, or the road (0) */
  P.ground = function (lane, z, y) {
    var best = 0, L = this.decks;
    this.under = null;
    for (var i = 0; i < L.length; i++) {
      var d = L[i];
      if (z < d.z0 || z > d.z1 || d.gone || (d.side !== null && d.side !== this.side)) continue;
      if (d.lane !== null && d.lane !== lane && !(d.lanes && d.lanes.indexOf(lane) >= 0)) continue;
      var h = d.top(z, lane);
      if (h > best && h <= y + 1.5) { best = h; this.under = d; }
    }
    return best;
  };

  // ------------------------------------------------------- the gold dots
  P.dot = function (z, u, side, y, o) {
    var d = { z: z, u: u, side: side === undefined ? null : side, y: y === undefined ? 1.4 : y, n: 10, t: 0 };
    if (o) for (var k in o) d[k] = o[k];
    this.dots.push(d);
    return d;
  };
  P.scatter = function (row) {
    var D = this.deal_, a = row.way, r = D.rng, z = row.z, u0 = a.from.lane, u1 = a.lane, i, n, back = this.book.round;
    if (this.twist.dots) { if (this.twist.dots(row, D) === true) return; }
    if (row.bare || D.ch === 0 && this.rows.length < 2) return;
    D.marks++;
    var side = a.side;
    if (back && Math.abs(u1 - u0) > this.book.lanes / 2) u0 += u0 < u1 ? this.book.lanes : -this.book.lanes;
    if (a.act === PT.JUMP) {
      for (i = -3; i <= 3; i++) this.dot(z + i * 2.0 * row.v / 24, u1, side, 1.5 + 3.4 * (1 - i * i / 11));
    } else if (a.act === PT.SLIDE) {
      for (i = -2; i <= 2; i++) this.dot(z + i * 2.6, u1, side, 0.9);
    } else {
      n = 5;
      for (i = 0; i < n; i++) {
        var q = (i + 1) / n, dz = (n - 1 - i) * 3.2 + 3.4;
        if (z - dz < row.z0 + 5) continue;
        this.dot(z - dz, lerp(u0, u1, PK.smooth(q * 1.6 - 0.2)), side, a.high || (a.from.high && this.deal_.at.high) ? 5 : 1.4);
      }
    }
    // something bigger, somewhere awkward, once a chapter from the second on
    if (D.ch > 0 && D.sinceBig > 26 && r.chance(0.3)) {
      D.sinceBig = 0;
      this.dot(z - (z - row.z0) * 0.5, clamp(u1 + r.sign(), 0, this.book.lanes - 1), 1 - side, 2, { n: 100, big: true });
    }
  };

  // ============================================================ hands on glass
  /* Every touch is judged by itself and while it is still moving.  See the
     table of gestures in the how-to: 22 px and an axis that leads by 1.2 is a
     swipe, 30 more the same way is another, 18 across is a different one, and
     a touch that has swiped can never be a tap. */
  function hands(R) {
    var ctx = R.ctx, input = ctx.input, u = 1;
    R.scaleHands = function () { u = clamp(Math.min(innerWidth, innerHeight) / 390, 0.9, 1.5); };
    R.scaleHands();
    function mine(f) { return !R.demo || /^auto/.test(f.id); }
    if (!R.demo) input.swipeDist = 1e9;                    // the engine's own swipes are for the keys and the autopilot
    input.on('swipe', function (dir, f) { if (mine(f) && (f.id === 'auto' || f.id === 'key')) R.swipe(dir); });
    input.on('press', function (f) {
      if (!mine(f)) return;
      f.pt = { x: f.x, y: f.y, dir: null, t: input.t };
      R.touched(f);
    });
    input.on('drag', function (f) {
      var p = f.pt;
      if (!p || !mine(f)) return;
      var dx = f.x - p.x, dy = f.y - p.y, ax = Math.abs(dx), ay = Math.abs(dy), d = Math.sqrt(dx * dx + dy * dy), dir;
      if (Math.max(ax, ay) > 12 * u) p.far = true;
      if (ax > ay * 1.2) dir = dx > 0 ? 'right' : 'left';
      else if (ay > ax * 1.2) dir = dy > 0 ? 'down' : 'up';
      else if (d >= 28 * u) dir = R.kinder(dx > 0 ? 'right' : 'left', dy > 0 ? 'down' : 'up');
      else return;
      var need = 22;
      if (p.dir) need = p.dir === dir ? 30 : (/left|right/.test(p.dir) === /left|right/.test(dir) ? 22 : 18);
      if (d < need * u) return;
      p.dir = dir; p.x = f.x; p.y = f.y; p.far = true;
      R.swipe(dir);
    });
    input.on('release', function (f) {
      var p = f.pt;
      if (!p || !mine(f)) return;
      var held = input.t - p.t;
      if (p.dir) return;
      if (!p.far && held < 0.26) { R.tap(f); return; }
      // a flick too short to be a swipe, but in a hurry, was meant to be one
      var dx = f.x - p.x, dy = f.y - p.y;
      if (p.far && held < 0.3) R.swipe(Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 'right' : 'left') : (dy > 0 ? 'down' : 'up'));
    });
    /* is there a finger down that could still turn out to be a tap? */
    R.maybeTap = function () {
      for (var id in input.fingers) { var f = input.fingers[id], p = f.pt; if (p && !p.dir && !p.far && input.t - p.t < 0.26) return true; }
      return false;
    };
  }
  /* a swipe that could be either: the one that gets past the next row */
  P.kinder = function (h, v) {
    var row = this.coming(), me = this.me, n = this.book.lanes, to;
    if (!row) return h;
    to = me.lane + (h === 'left' ? -1 : 1);
    if (this.book.round) to = PK.mod(to, n);
    if (to >= 0 && to < n && !this.stops(row, to, this.side, me.y, false)) return h;
    return v;
  };
  P.touched = function () {
    if (this.over || this.mode !== 'run') return;
    this.stage.press();
  };
  P.tap = function () {
    if (this.mode === 'book') { this.tale.open(); return; }
    if (this.over) { this.tale.again(); return; }
    if (this.twist.tap && this.twist.tap() === true) return;
    this.flip('tap');
  };
  P.swipe = function (dir) {
    if (this.over || this.mode !== 'run') return;
    this.tale.did(dir);
    if (this.twist.swipe && this.twist.swipe(dir) === true) return;
    if (dir === 'left') this.shift(-1); else if (dir === 'right') this.shift(1); else if (dir === 'up') this.jump(); else this.duck();
  };

  // ============================================================== the moves
  /* Every move is weighed: did it save you, and how late did you leave it? */
  P.saved = function (move, fn) {
    var row = this.coming(), before = row ? this.foresee(row) : null, pend = this.pend, done;
    done = fn.call(this);
    if (done === false || !row || !before) return;
    if (!this.foresee(row) || (pend && !this.meets(row))) {
      var left = Math.max(0, (row.z - reachOf(row, this) - this.z) / Math.max(1, this.v));
      row.how = move;
      if (left < 0.30) { row.cliff = Math.min(row.cliff === undefined ? 1 : row.cliff, left); this.stage.close(row, left, move); }
    }
  };
  P.note = function (m) { this.moves.push([this.z, m]); };

  P.shift = function (d) {
    var me = this.me, n = this.book.lanes;
    if (me.k < 0.55 && me.k > 0) { me.next = d; return; }
    var to = me.lane + d;
    if (this.book.round) to = PK.mod(to, n);
    else if (to < 0 || to >= n) { this.stage.nudge(d); this.snd.play('land_soft', { vol: 0.4, pan: d * 0.5 }); return; }
    this.saved('lane', function () {
      me.was = me.u; me.lane = to; me.k = 0; me.d = d;
    });
    this.note(d < 0 ? 'l' : 'r');
    this.stage.shifted(d);
    this.snd.play('swipe', { vol: 0.6, pan: d * 0.35, pitch: d < 0 ? -1 : 1 });
    PK.device.buzz(6);
  };
  P.jump = function (free) {
    var me = this.me;
    if (me.launch || this.words.flying()) return;
    if (me.air && me.coyote <= 0 && !free) { me.jumpAsk = KEEP; return; }
    if (this.twist.jump && this.twist.jump() === true) return;
    this.saved('jump', function () {
      me.slide = 0; me.air = true; me.coyote = 0; me.vy = UP * Math.sqrt(this.phys.jump) / Math.sqrt(this.phys.air / Math.sqrt(this.phys.jump)); me.g = G / this.phys.air; me.dive = false;
    });
    this.note('u');
    this.stage.jumped();
    this.snd.play('jump', { vol: 0.8 });
    PK.device.buzz(8);
  };
  P.duck = function () {
    var me = this.me;
    if (me.launch && me.launch.held || this.words.flying()) return;
    if (me.air) {
      if (me.dive) return;
      this.saved('slide', function () { me.dive = true; me.launch = null; me.vy = -60; me.g = G; me.slideAsk = 1; });
      this.note('d');
      this.stage.dived();
      this.snd.play('swipe', { vol: 0.7, pitch: -5 });
      return;
    }
    if (me.slide > 0.08) { me.slideAsk = KEEP; me.slide = Math.max(me.slide, 0.3); return; }
    if (this.twist.slide && this.twist.slide() === true) return;
    this.saved('slide', function () { me.slide = SLIDE; me.slideAsk = 0; });
    this.note('d');
    this.stage.slid();
    this.snd.play('slide', { vol: 0.7 });
    PK.device.buzz(8);
  };

  /* Turn the page.  The logic changes here and now; everything you see
     follows in the next quarter of a second (stage.js). */
  P.flip = function (by) {
    var me = this.me, gap = this.calm ? 0.5 : FLIP, wait = gap - (this.real - this.flipT);
    if (this.over) return false;
    if (wait > 0.001) { this.flipWait = Math.max(this.flipWait, wait); return false; }
    this.flipWait = 0; this.flipT = this.real;
    this.saved('flip', function () {
      this.side = 1 - this.side; this.flips++; this.count.flips++;
    });
    this.waves.push({ t: this.t, z: this.z, side: this.side });
    if (this.waves.length > 5) this.waves.shift();
    this.lifted();
    me.spinT = 0; me.spinAir = me.air || me.y > 0.5;
    this.note('f');
    this.stage.flipped();
    this.tale.did('tap');
    if (this.twist.flip) this.twist.flip(this.side, by);
    PK.device.buzz(8);
    return true;
  };
  /* what springs up under your feet takes you with it */
  P.lifted = function () {
    var me = this.me, h, i, row;
    for (i = 0; i < this.decks.length; i++) {
      var d = this.decks[i];
      if (d.side !== this.side || d.gone || this.z < d.z0 || this.z > d.z1 || (d.lane !== me.lane && !(d.lanes && d.lanes.indexOf(me.lane) >= 0))) continue;
      h = d.top(this.z, me.lane);
      if (h > me.y + 0.2) { this.rise(h); return; }
    }
    for (i = 0; i < this.rows.length; i++) {
      row = this.rows[i];
      if (row.done && row.z < this.z - 2) continue;
      if (row.z > this.z + 3) break;
      if (Math.abs(row.z - this.z) > 1.5) continue;
      var c = row.cell(me.lane), w = this.stops(row, me.lane, this.side, me.y, me.slide > 0);
      if (!w) continue;
      row.free = true;
      this.rise(c === 'W' ? 5.3 : c === 'L' ? 1.7 : c === 'G' ? 1.2 : 5.3);
      return;
    }
  };
  P.rise = function (h) {
    var me = this.me;
    me.y = Math.max(me.y, 0.4); me.air = true; me.launch = null; me.dive = false; me.slide = 0; me.g = G;
    me.vy = Math.sqrt(2 * G * Math.max(0.5, h + 0.7 - me.y));
    this.stage.sprung(h);
  };
  /* Throw the runner ``high`` units up, to be back after ``sec``.  held: 1
     and a swipe down does not bring you back early */
  P.launch = function (high, sec, o) {
    var me = this.me;
    me.launch = { t: 0, d: sec, high: high, y0: me.y, held: o && o.held, why: o && o.why };
    me.g = 8 * high / (sec * sec); me.vy = me.g * sec / 2; me.air = true; me.dive = false; me.slide = 0; me.jumpAsk = 0;
    this.stage.launched(high);
    return this;
  };
  P.hop = function (high) {
    var me = this.me;
    if (me.air) return this;
    me.air = true; me.g = G; me.vy = Math.sqrt(2 * G * high); me.launch = null;
    return this;
  };

  // ============================================================ what stops you
  /* half as deep as the thing is, and half as deep as you are */
  function reachOf(row, R) {
    var c = row.cell(R.me.lane);
    return c === 'G' ? 2.3 : c === 'L' ? 0.85 : c === 'B' ? 0.6 : c === 'R' ? 3.5 : 0.8;
  }
  /* what would happen to somebody in that lane, that high, sliding or not:
     null, or 'trip' 'smash' (or a word of the book's own) */
  P.stops = function (row, lane, side, y, sliding) {
    var c = row.cells[side].charAt(lane), k = this.phys.half, own = this.book.codes[c], w = this.words.form;
    if (row.free || row.laid && row.laid[side + ':' + lane]) return null;
    if (this.twist.pass) { var a = this.twist.pass(c, row, lane, side, y, sliding); if (a !== undefined) return a; }
    if (own && own.pass) return own.pass(this, row, lane, side, y, sliding);
    switch (c) {
      case 'L': return y > (w.tiny ? 1.0 : 1.2 * k) ? null : 'trip';
      case 'B': return sliding || w.tiny || y > 5.2 * k ? null : 'trip';
      case 'W': return w.tiny || y > 5.0 * k ? null : 'smash';
      case 'G': return y > 0.02 ? null : 'smash';
      default: return null;
    }
  };
  /* the lane you count as being in */
  P.laneNow = function () { var me = this.me; return me.k < MERCY ? me.from : me.lane; };
  P.meets = function (row) {
    var me = this.me, lane = this.laneNow();
    return this.stops(row, lane, this.side, me.air && me.coyote > 0 ? Math.max(me.y, 0.5) : me.y, me.slide > 0 || me.dive && me.y < 1);
  };
  /* the first row that still matters */
  P.coming = function () {
    for (var i = 0; i < this.rows.length; i++) { var r = this.rows[i]; if (!r.done && r.z + reachOf(r, this) > this.z) return r; }
    return null;
  };
  /* the same question about the moment you will get there */
  P.foresee = function (row) {
    var me = this.me, t = Math.max(0, (row.z - reachOf(row, this) - this.z) / Math.max(1, this.v)), lane = me.k + t / SHIFT >= MERCY ? me.lane : me.from;
    var y = me.air ? me.y + me.vy * t - me.g * t * t / 2 : me.y, dive = me.dive;
    if (y < me.floor) y = me.floor;
    if (t > 0.05 && !me.air && me.y > 0) y = Math.max(0, this.ground(lane, row.z, me.y));
    return this.stops(row, lane, this.side, y, me.slide > t || dive);
  };

  /* You go through it, leave a you-shaped hole, and lose ground. */
  P.hurt = function (kind, row, lane) {
    var me = this.me, cost = COST[kind] === undefined ? COST.trip : COST[kind], ch = this.ch, free = this.t < 10 && !this.count.hits;
    if (this.words.guard(kind, row)) return;
    if (this.twist.hit && this.twist.hit(kind, row) === true) return;
    this.count.hits++;
    if (ch >= 6) cost *= 1.25;
    if (!free) this.lose(cost);
    this.thin(kind === 'smash' ? 2 : 1);
    this.safe = 1.0;
    if (kind === 'trip') { this.brake = 0.4; this.brakeK = 0.8; } else if (kind === 'smash') { this.brake = 0.6; this.brakeK = 0.6; }
    if (row) { row.hitBy = kind; this.last = { kind: kind, row: row, name: this.stage.nameOf(row, lane === undefined ? me.lane : lane, this.side), code: row.cell(lane === undefined ? me.lane : lane) }; }
    // the next one lies down for you
    var i = this.rows.indexOf(row), after = i >= 0 ? this.rows[i + 1] : this.coming();
    if (after) after.soft = true;
    if (row && row.cell(me.lane) === 'G') this.hop(2.2);
    this.stage.hurt(kind, row, lane);
    this.tale.hurt(kind);
  };
  P.lose = function (n) { this.lead -= n; this.lost = this.t; if (this.lead < 3) this.low = true; };
  P.gain = function (n) {
    this.lead = Math.min(FULL, this.lead + n);
    if (this.low && this.lead > 12) { this.low = false; this.count.saves++; this.tale.escaped(); }
  };
  P.thin = function (steps) {
    var was = this.mult;
    this.mult = Math.max(1, this.mult - steps);
    this.clean = PLOT[this.mult - 1];
    if (this.mult < was) this.tale.plot(-1);
  };
  P.thicken = function (n) {
    this.clean += n;
    var m = 1;
    while (m < PLOT.length && this.clean >= PLOT[m]) m++;
    if (m > this.mult) { this.mult = m; this.tale.plot(1); }
  };

  // ================================================================ the score
  /* kinds: road dot big letter word cliff smash flat chapter new cover ribbon,
     and a book's own.  flat: not multiplied */
  P.give = function (kind, n, at, o) {
    var m = o && o.flat ? 1 : this.mult, got = n * m;
    if (this.twist.score) { var q = this.twist.score(kind, got, at); if (q !== undefined) got = q; }
    this.points += got;
    if (at && got > 0 && !this.demo && !(o && o.quiet)) this.ui.pop((o && o.label ? o.label + ' ' : '') + '+' + PK.comma(got), at, o || {});
    return got;
  };

  // ================================================================ the clock
  P.update = function (dt) {
    var R = this, me = R.me, i, row;
    R.real += dt;
    if (R.mode === 'book') { R.tale.update(dt); R.stage.update(dt); R.camera(dt); return; }
    if (R.over) { R.t += dt; R.tale.update(dt); R.stage.update(dt); R.words.update(dt); R.camera(dt); R.hero.update(dt); if (R.pet) R.pet.update(dt); if (R.twist.after) R.twist.after(dt); return; }

    // ------------------------------------------------ how fast time is going
    var k = 1;
    if (R.slowT > 0) { R.slowT -= dt; k = R.slowK; R.owed += dt * (1 - k); }
    if (R.pend) k = Math.min(k, 0.12);
    var gdt = dt * k;                                       // the game's own seconds
    R.t += gdt;
    var pace = R.phys.pace * R.words.pace() * (R.twist.speed ? R.twist.speed() : 1);
    if (R.brake > 0) { R.brake -= gdt; pace *= R.brakeK; }
    if (R.tale.pace) pace *= R.tale.pace();
    // the band keeps its own time, and the road leans towards it
    var bps = R.book.bpm / 60, heard = R.heard(dt, bps), off = heard - R.beat;
    off -= Math.round(off);
    if (pace > 0.95 && pace < 1.05 && k === 1) pace *= 1 + clamp(off * 0.6, -0.04, 0.06);
    var beat0 = Math.floor(R.beat);
    R.beat += gdt * bps * pace;
    var z0 = R.z;
    R.z = R.zAt(R.beat);
    var dz = R.z - z0;
    R.v = dz > 0 && gdt > 0 ? lerp(R.v, clamp(dz / gdt, 4, 90), 0.5) : R.v;
    R.cruise = R.v;
    if (R.flipWait > 0 && (R.flipWait -= dt) <= 0) { R.flipWait = 0; R.flip('kept'); }

    // ------------------------------------------------------------ the runner
    R.runner(gdt);

    // ------------------------------------------------- the road, and what is on it
    while (R.deal_.z < R.z + 150) R.deal_.more();
    if (R.pend) R.pending(dt);
    if (!R.pend) R.collide();
    R.pickup(gdt);
    for (i = R.actors.length - 1; i >= 0; i--) {
      var a = R.actors[i];
      a.t = (a.t || 0) + gdt;
      if (a.vz) a.z += a.vz * gdt;
      if (a.update) a.update(gdt, a);
      if (!a.met && a.meet && R.z >= a.z - (a.near || 0) && R.z <= a.z + (a.len || 0) + 1.5 && (a.lane === undefined || a.lane === R.laneNow()) && (a.side === undefined || a.side === null || a.side === R.side)) {
        if (a.meet(a) !== false) a.met = true;
      }
      if (a.dead || a.z + (a.len || 0) < R.z - (a.behind || 18)) { R.actors.splice(i, 1); if (a.gone) a.gone(a); }
    }
    while (R.rows.length && R.rows[0].z < R.z - 24) { row = R.rows.shift(); R.stage.undress(row); }
    for (i = R.decks.length - 1; i >= 0; i--) if (R.decks[i].z1 < R.z - 24 || R.decks[i].gone) R.decks.splice(i, 1);
    while (R.turns.length && R.z > R.turns[0].z) R.turn(R.turns.shift());

    // -------------------------------------------------------- THE END, coming
    if (!R.words.quiet()) R.lead = Math.min(FULL, R.lead + (R.twist.lead ? R.twist.lead(regen(R.ch)) : regen(R.ch)) * gdt);
    R.safe = Math.max(0, R.safe - gdt);
    R.leadShown = PK.approach(R.leadShown, R.lead, R.leadShown > R.lead ? 7 : 3, dt);
    if (dz > 0) R.give('road', dz);
    R.words.update(gdt, dt);
    if (Math.floor(R.beat) !== beat0) { if (R.twist.onBeat) R.twist.onBeat(Math.floor(R.beat)); R.stage.onBeat(Math.floor(R.beat)); }
    if (R.twist.tick) R.twist.tick(gdt, R.beat);
    R.tale.update(gdt);
    R.stage.update(gdt);
    R.camera(dt);
    R.ctx.score = Math.round(R.points);
    if ((R.scoreT -= dt) <= 0) { R.scoreT = 0.2; if (!R.demo) R.ui.score(R.ctx.score); }
    if (R.lead <= 0 && !R.over && !R.immortal) R.tale.end();
  };

  /* the beat the player hears, or would */
  P.heard = function (dt, bps) {
    this.tune += dt * bps;
    if (this.demo || this.ctx.app.BH.test || !this.snd.deck) return this.tune;
    var b = this.snd.beat;
    // our own count, drawn to the band's: it does not jump when a song begins
    var off = b - this.tune;
    off -= Math.round(off);
    this.tune += off * Math.min(1, dt * 4);
    return this.tune;
  };

  P.runner = function (dt) {
    var R = this, me = R.me, n = R.book.lanes, was;
    // across
    if (me.k < 1) {
      was = me.u;
      me.k = Math.min(1, me.k + dt / SHIFT);
      var from = me.was, to = me.lane;
      if (R.book.round && Math.abs(to - from) > n / 2) to += to < from ? n : -n;
      me.u = lerp(from, to, PK.ease.outCubic(me.k));
      if (me.k >= 1) {
        me.u = me.lane; me.from = me.lane;
        if (me.next) { var d = me.next; me.next = 0; R.shift(d); }
      } else if (me.k >= MERCY) me.from = me.lane;
      me.drift = (me.u - was) / Math.max(dt, 1e-4);
    } else { me.from = me.lane; me.drift = 0; }
    // up and down
    var y = me.y, floor = R.words.floor ? R.words.floor() : R.ground(R.laneNow(), R.z, me.y);
    if (me.launch) { me.launch.t += dt; if (me.launch.t >= me.launch.d) me.launch = null; }
    if (me.air) {
      me.y += me.vy * dt - me.g * dt * dt / 2;
      me.vy -= me.g * dt;
      me.coyote -= dt;
      if (me.y <= floor && me.vy <= 0) R.landed(floor);
    } else if (floor > me.y + 0.001) me.y = floor;                // up a ramp
    else if (floor < me.y - 0.3) {                               // off the end of something
      me.air = true; me.vy = 0; me.g = 150; me.coyote = COYOTE; me.fall = true;
    } else me.y = floor;
    me.floor = floor;
    if (y !== me.y && !me.air) me.vy = 0;
    // on the ground: what was asked for a moment ago
    if (me.slide > 0 && !me.air) { me.slide -= dt; if (me.slide <= 0) { me.slide = 0; if (me.slideAsk > 0) { me.slideAsk = 0; R.duck(); } } }
    if (me.jumpAsk > 0) { me.jumpAsk -= dt; if (!me.air) { me.jumpAsk = 0; R.jump(); } }
    if (me.slideAsk > 0 && !me.dive) me.slideAsk -= dt;
    me.spinT += dt;
    // nothing under the feet
    var hole = R.holeAt(R.laneNow(), R.z);
    if (hole && !me.air && me.y < 0.05 && R.safe <= 0 && !R.words.form.over) { hole.met = true; R.hurt('smash', hole.row || null); R.hop(2.4); }
  };
  P.landed = function (floor) {
    var me = this.me, v = -me.vy, dive = me.dive;
    me.y = floor; me.vy = 0; me.air = false; me.launch = null; me.dive = false; me.g = G; me.fall = false; me.coyote = COYOTE;
    this.stage.landed(v, dive);
    if (this.twist.land) this.twist.land(v, floor);
    if (dive || me.slideAsk > 0) { me.slideAsk = 0; me.slide = SLIDE; this.stage.slid(true); this.snd.play('slide', { vol: 0.6 }); }
  };

  /* a hole that is not part of a row: {lane, side, z0, z1} */
  P.hole = function (h) { this.holes.push(h); this.stage.hole(h); return h; };
  P.holeAt = function (lane, z) {
    for (var i = 0; i < this.holes.length; i++) {
      var h = this.holes[i];
      if (z > h.z0 + 0.4 && z < h.z1 - 0.4 && !h.shut && h.lane === lane && (h.side === null || h.side === undefined || h.side === this.side)) return h;
    }
    return null;
  };

  P.collide = function () {
    var R = this, me = R.me, i, row, r, w, lane;
    for (i = 0; i < R.rows.length; i++) {
      row = R.rows[i];
      if (row.done) continue;
      r = reachOf(row, R);
      if (row.z - r > R.z) break;
      if (row.soft && !row.softened) { row.softened = true; row.free = true; R.stage.soften(row, R.laneNow()); }
      lane = R.laneNow();
      if (R.words.breaks(row, lane)) { if (row.done) continue; }
      w = R.safe > 0 ? null : R.meets(row);
      // the side of a table, met from the road
      if (!w && R.safe <= 0 && row.cell(lane) === 'T' && me.y < 2.1 && R.z > row.z - 1 && !row.free && !R.under && !R.words.form.over) w = null;
      if (w) {
        if (typeof w !== 'string') w = 'trip';
        // moving over, out of somewhere that was clear: only a knock
        if (me.k < 1 && me.k > 0 && lane === me.lane && !R.stops(row, Math.round(me.was), R.side, me.y, me.slide > 0)) w = 'side';
        R.pend = { row: row, t: 0, kind: w, lane: lane };
        R.stage.nose(row, lane);
        return;
      }
      if (R.z > row.z + r * 0.8) R.past(row);
    }
    R.tables();
  };
  /* long things are walls to anybody who is not up on them */
  P.tables = function () {
    var R = this, me = R.me, lane = R.laneNow();
    if (R.safe > 0 || R.words.form.over) return;
    for (var i = 0; i < R.decks.length; i++) {
      var d = R.decks[i];
      if (d.soft || d.gone || d.ramp && R.z < d.z0 + 5 || (d.side !== null && d.side !== R.side) || d.lane !== lane || R.z < d.z0 - 0.6 || R.z > d.z1 - 0.5) continue;
      if (d.met) continue;
      if (me.y < d.top(clamp(R.z, d.z0, d.z1), lane) - 1.5) {
        d.met = true;
        if (me.k < 1 && lane === me.lane && R.z > d.z0 + 1.2) {        // its side: back you go
          var b = clamp(Math.round(me.was), 0, R.book.lanes - 1);
          me.was = me.u; me.lane = b; me.from = b; me.k = 0.2; d.met = false;
          R.hurt('side', d.row, d.lane);
        } else { d.soft = true; R.pend = { row: d.row, deck: d, t: 0, kind: 'smash', lane: lane }; R.stage.nose(d.row, lane, d); }
        return;
      }
    }
  };
  /* Your nose is in the paper.  Time all but stops, and there is still a
     moment to talk your way out of it. */
  P.pending = function (dt) {
    var p = this.pend, d = p.deck, R = this;
    p.t += dt;
    var w = d ? (d.side !== null && d.side !== R.side || d.lane !== R.laneNow() || R.me.y > 2.2 ? null : 'smash') : R.meets(p.row);
    if (!w) {
      R.pend = null;
      if (p.row) { p.row.cliff = 0; p.row.how = p.row.how || 'flip'; }
      if (d) { d.soft = false; d.met = false; if (!d.row.cliffed) { d.row.cliffed = true; R.cliff(d.row, 0); } }
      R.stage.freed(p);
      return;
    }
    if (p.t < LATE || (p.t < LATE + DOWN && R.maybeTap && R.maybeTap()) || (p.t < LATE + FLIP && R.flipWait > 0)) return;
    R.pend = null;
    if (p.row) p.row.done = true;
    if (d) d.soft = true;
    R.hurt(p.kind === 'side' ? 'side' : w === 'trip' ? 'trip' : 'smash', p.row, p.lane);
    if (p.kind === 'side') { var me = R.me; me.lane = clamp(Math.round(me.was), 0, R.book.lanes - 1); me.was = me.u; me.k = 0.2; me.from = me.lane; }
  };

  /* a row is behind you, and it did not touch you */
  P.past = function (row) {
    if (row.done) return;
    row.done = true;
    var me = this.me, lane = this.laneNow(), c = row.cell(lane), other = row.cell(lane, 1 - this.side), shut = row.shutNow === undefined ? /^W+$/.test(row.cells[1 - this.side]) : row.shutNow;
    this.stage.passed(row);
    if (row.hitBy) return;
    this.count.rows++;
    this.thicken(1);
    if (/[LBG]/.test(c)) this.count[c]++;
    if (shut && row.how === 'flip') { this.count.turned++; }
    this.tale.cleared(row, lane, c, other);
    if (row.cliff !== undefined && !row.cliffed) { row.cliffed = true; this.cliff(row, row.cliff); }
    if (this.twist.cleared) this.twist.cleared(row, lane, c);
    void me;
  };
  P.cliff = function (row, left) {
    this.count.cliffs++;
    this.thicken(2);
    this.stage.cliffhanger(row, left);
    this.give('cliff', 50, this.point(this.me.u, this.z + 6, 5), { color: '#ffd95e', size: 24 });
    this.tale.cliff(row);
  };

  P.pickup = function (dt) {
    var R = this, me = R.me, y = me.y + 2.2, reach = R.words.magnet(), both = R.words.form.ghost;
    for (var i = R.dots.length - 1; i >= 0; i--) {
      var d = R.dots[i];
      if (d.z > R.z + 60) break;                                   // laid in order, near enough
      if (d.z < R.z - 4 && !d.go) { R.dots.splice(i, 1); continue; }
      var here = d.side === null || d.side === R.side || both;
      if (d.go) {
        d.go += dt * 5;
        if (d.go >= 1) { R.dots.splice(i, 1); R.gotDot(d); }
        continue;
      }
      if (!here || Math.abs(d.z - R.z) > 1.2 + reach * 1.4) continue;
      var dx = Math.abs(R.x(d.u) - R.x(me.u)), w = R.book.lanes * PT.LANE;
      if (R.book.round) dx = Math.min(dx, w - dx);
      if (dx < 2.2 + reach && Math.abs(d.y - y) < 3 + reach + R.words.tall()) { d.go = 0.01; if (Math.abs(d.z - R.z) < 1.4) d.go = 0.6; }
    }
  };
  P.gotDot = function (d) {
    this.count.dots++;
    var n = this.give(d.big ? 'big' : 'dot', d.n * this.words.richer(), d.big ? this.point(this.me.u, this.z + 3, 5) : null, { color: '#ffd95e', size: 28 });
    this.stage.gotDot(d, n);
  };

  // ================================================================ the page turns
  P.turnAt = function (t) { this.turns.push(t); };
  P.turn = function (t) {
    this.ch = t.to;
    this.gain(6);
    this.give('chapter', Math.min(3000, 500 * t.to), null, { flat: true });
    this.stage.turnPage(t);
    this.words.ribbons(t);
    this.tale.chapter(t);
    if (this.twist.page) this.twist.page(t);
  };

  // ================================================================== the camera
  var SHAPES = {
    tall: [15, 12, 16, 1.5, 66], pad: [16, 12.5, 17, 1.5, 60], padWide: [16, 11, 17, 1.2, 50], wide: [16, 9.5, 18, 1.0, 48]
  };
  P.shape = function () {
    var w = this.ui.w || 390, h = this.ui.h || 844, big = Math.min(w, h) >= 600;
    return h >= w ? (big ? SHAPES.pad : SHAPES.tall) : (big ? SHAPES.padWide : SHAPES.wide);
  };
  P.camera = function (dt, now) {
    var R = this, me = R.me, c = R.cam, s = R.shape(), hx = R.at(me.u, R.z, 0)[3];
    if (now) { R.cx = hx * 0.6; R.cy = 0; R.croll = 0; R.cfov = 0; R.cback = 1; }
    R.cx = PK.approach(R.cx, hx * 0.6, 14, dt);
    R.cy = PK.approach(R.cy, me.y * 0.35, me.y * 0.35 > R.cy ? 9 : 7, dt);
    R.croll = PK.approach(R.croll, -(me.drift || 0) * 0.0009, 12, dt);
    R.cback = PK.approach(R.cback, R.words.camBack(), 5, dt);
    var b = R.cback, view = { eye: [R.cx, s[1] * b + R.cy, R.z - s[0] * b], target: [R.cx * 0.9, s[3] + R.cy * 0.9, R.z + s[2]], fov: s[4] + R.words.camFov(), roll: R.croll };
    if (R.tale.camera) R.tale.camera(view, dt);
    if (R.twist.camera) R.twist.camera(view, dt);
    if (R.stage.camera) R.stage.camera(view, dt);
    c.eye = view.eye; c.target = view.target; c.fov = view.fov; c.roll = view.roll;
  };

  P.draw = function (g) {
    this.stage.draw(g);
    if (this.twist.draw) this.twist.draw(g);
    this.words.draw(g);
    this.tale.draw(g);
  };

  PT.edition = function (R) {
    var s = R.ctx.save.pt || {}, last = (s.ed || {})[R.id], ghosts = R.ctx.ghosts || [], e, i;
    for (i = 0; i < ghosts.length; i++) { e = parseInt(String(ghosts[i].trace || '').charAt(0), 10); if (e >= 0 && e < 5 && e !== last) return e; }
    do { e = Math.floor(R.dice() * 5); } while (e === last);
    return e;
  };

  // ================================================================== the world
  PK.game('page_turner', {
    howto: [
      { g: 'swipe-sides', text: 'Swipe to change lane' },
      { g: 'swipe-up', text: 'Swipe up to jump', sub: 'and down to slide' },
      { g: 'tap', text: 'Tap to turn the page', sub: 'A door means a tap opens it. A sketch means a tap puts it there' }
    ],
    orientation: 'any',
    create: function (ctx) {
      var R = new Run(ctx);
      ctx.R = R;
      return {
        start: function () { R.tale.start(); },
        update: function (dt) { R.update(dt); },
        draw: function (g) { R.draw(g); },
        auto: function (dt) { R.bot.play(dt); },
        resize: function () { R.scaleHands(); R.camera(1, true); },
        dispose: function () { R.stage.free(); R.words.free(); R.tale.free(); if (R.twist.free) R.twist.free(); R.hero.free(ctx.g); },
        photo: function (what) { if (R.twist.photo) R.twist.photo(what); }
      };
    }
  });
})();
