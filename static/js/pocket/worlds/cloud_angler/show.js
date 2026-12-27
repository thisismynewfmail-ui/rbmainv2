/* CLOUD ANGLER -- Little You, the line and the tail: how the drop, the turn
   and the reel look, sound and feel.  The rules are in cloud_angler.js; what
   they announce (onSkim, onBump, onHook ...) is answered here. */
(function (global) {
  'use strict';
  var PK = global.PK, CA = PK.CA = PK.CA || {}, W = CA.World.prototype, T = CA.T;
  var clamp = PK.clamp, lerp = PK.lerp, ease = PK.ease, TAU = PK.TAU, PI = Math.PI, HALF = PI / 2;
  var abs = Math.abs, min = Math.min, max = Math.max, sin = Math.sin, cos = Math.cos, hypot = Math.hypot;
  var X = PK.xf, buzz = function (p) { PK.device.buzz(p); };

  // ================================================================== poses
  var P = PK.POSES;
  /* head first, grinning, with somewhere to be; a.steer leans him */
  P.ca_dive = function (p, t, a) {
    var f = sin(t * 15) * 0.13, s = a.steer || 0;
    p.pitch = 3.02; p.lean = -0.12; p.nod = -0.42; p.turn = -s * 0.5;
    p.la = -PI + 0.12 + max(0, s) * 1.1; p.ra = -PI + 0.12 + max(0, -s) * 1.1; p.lo = 0.16 + max(0, s) * 0.5; p.ro = 0.16 + max(0, -s) * 0.5;
    p.ll = 0.18 + f; p.rl = 0.18 - f; p.llo = p.rlo = 0.08 + abs(s) * 0.12; p.side = s * 0.12;
  };
  /* up on two balloons, one in each fist */
  P.ca_rise = function (p, t, a) {
    var s = a.steer || 0, f = sin(t * 3) * 0.05;
    p.la = p.ra = -PI + 0.1; p.lo = 0.42 + f; p.ro = 0.42 - f; p.ll = 0.12 + sin(t * 4) * 0.12; p.rl = 0.12 - sin(t * 4) * 0.12; p.llo = p.rlo = 0.1; p.nod = -0.42; p.side = -s * 0.25; p.lean = -0.05;
  };
  /* going home by the belt: one arm up for the next thing, legs trailing */
  P.ca_reel = function (p, t, a) {
    var s = a.steer || 0, r = a.want === undefined ? 0.5 : a.want, k = sin(t * 5);
    p.lean = 0.1; p.nod = -0.4; p.turn = r * 0.5; p.side = s * 0.18;
    if (r >= 0) { p.la = -PI + 0.15; p.lo = 0.12 + r * 0.85; p.ra = -0.5; p.ro = 0.85 + k * 0.08; } else { p.ra = -PI + 0.15; p.ro = 0.12 - r * 0.85; p.la = -0.5; p.lo = 0.85 + k * 0.08; }
    p.ll = -0.35 + s * 0.4 + k * 0.12; p.rl = 0.25 + s * 0.4 - k * 0.12; p.llo = p.rlo = 0.12;
  };
  /* feet first on somebody's ceiling (a map where down is up) */
  P.ca_ceiling = function (p, t, a) { P.run(p, t, a); p.pitch = PI; };

  // ================================================================== sounds
  var ICON = PK.icons;
  ICON.spool = '<ellipse cx="12" cy="5.6" rx="6.6" ry="2.2"/><ellipse cx="12" cy="18.4" rx="6.6" ry="2.2"/><path d="M8.2 7.6v8.8M15.8 7.6v8.8M8.2 9.8l7.6 1.8M8.2 13l7.600 1.8"/>';
  ICON.bubble = '<circle cx="12" cy="12" r="8" fill="currentColor" fill-opacity=".35"/><path d="M8.2 9.8a4.600 4.600 0 0 1 3-2.6"/>';
  ICON.hookloop = '<path d="M12 3.4v6.4"/><circle cx="12" cy="14.8" r="4.800"/>';
  ICON.chest = '<rect x="4" y="9" width="16" height="10" rx="1.800"/><path d="M4 13.200h16M9 9V6.800a1.600 1.600 0 0 1 1.600-1.600h2.800A1.600 1.600 0 0 1 15 6.800V9M11 13.200v2h2v-2"/>';

  CA.sounds = function (snd) {
    if (!snd || !snd.register || snd.caReady) return;
    snd.caReady = true;
    var tuned = { tuned: true, wet: 0.16 };
    snd.register('ca_skim', function (s) { s.note('pluck', 72, { vol: 0.5 }).note('kalimba', 84, { at: 0.02, vol: 0.22 }); s.noise({ kind: 'bp', f: [5200, 9000], q: 3, dur: 0.07, vol: 0.09 }); }, tuned);
    snd.register('ca_hook', function (s) { s.note('marimba', 72, { vol: 0.55 }).note('kalimba', 79, { at: 0.03, vol: 0.28 }); s.tone({ f: 420, to: 880, dur: 0.07, vol: 0.12 }); }, tuned);
    snd.register('ca_net', function (s) { s.note('glock', 84, { vol: 0.42 }).note('marimba', 72, { vol: 0.35 }); }, tuned);
    snd.register('ca_swish', function (s) { s.noise({ kind: 'bp', f: [900, 3600], q: 1.2, dur: 0.16, a: 0.02, vol: 0.2 }); }, { gap: 0.05 });
    snd.register('ca_twang', function (s) { s.note('twang', 64, { vol: 0.7, bend: -12, bt: 0.32 }).note('steel', 52, { vol: 0.5, bend: -12, bt: 0.4 }); s.tone({ f: 520, to: 130, dur: 0.34, vol: 0.16, type: 'triangle', vib: [34, 60] }); }, { tuned: true, wet: 0.3, duck: [0.95, 0.75] });
    snd.register('ca_wash', function (s) { s.hit('swell', { vol: 0.5 }); s.run('harp', [60, 64, 67, 72, 76, 79, 84, 88], { gap: 0.032, vol: 0.34, at: 0.05 }); }, tuned);
    snd.register('ca_shoop', function (s) { s.noise({ kind: 'bp', f: [500, 2600], q: 2.2, dur: 0.2, a: 0.02, vol: 0.32 }); s.tone({ f: 220, to: 720, dur: 0.18, vol: 0.2 }); s.note('marimba', 60, { at: 0.12, vol: 0.4 }); }, { tuned: true, wet: 0.25 });
    snd.register('ca_tie', function (s) { s.noise({ kind: 'hp', f: [1800, 6000], dur: 0.08, vol: 0.16 }); s.noise({ kind: 'hp', f: [2200, 7000], dur: 0.08, at: 0.09, vol: 0.18 }); s.run('glock', [72, 76, 79], { gap: 0.03, vol: 0.34, at: 0.2 }).run('brass', [60, 64, 67], { gap: 0.004, vol: 0.2, at: 0.2, dur: 0.4 }); }, tuned);
    snd.register('ca_lost', function (s) { s.tone({ f: 980, to: 240, dur: 0.42, vol: 0.16, vib: [9, 40] }); s.note('mutet', 60, { at: 0.12, vol: 0.2, bend: -2, dur: 0.3 }); }, { wet: 0.2 });
    snd.register('ca_cork', function (s) { s.tone({ f: 130, to: 520, dur: 0.05, vol: 0.5 }); s.tone({ f: 90, to: 46, dur: 0.5, at: 0.03, vol: 0.6 }); s.noise({ kind: 'lp', f: [3200, 300], dur: 0.3, vol: 0.4 }); s.hit('kick_hard', { vol: 0.8 }); }, { duck: [1, 1.1], wet: 0.35 });
    snd.register('ca_whistle', function (s) { s.tone({ f: 1500, to: 520, dur: 0.75, a: 0.04, vol: 0.13, vib: [6, 25] }); }, { wet: 0.3 });
    snd.register('ca_ratchet', function (s) { for (var i = 0; i < 7; i++) s.hit('click', { at: i * 0.045, vol: 0.34 + i * 0.03, n: i }); }, {});
    snd.register('ca_click', function (s) { s.hit('click', { vol: 0.5 }); s.tone({ f: 900, dur: 0.02, vol: 0.1 }); }, {});
    snd.register('ca_rip', function (s) { s.tone({ f: 300, to: 1500, dur: 0.12, vol: 0.2 }); s.note('kalimba', 91, { at: 0.08, vol: 0.4 }); }, tuned);
    snd.register('ca_feet', function (s) { s.hit('gravel', { vol: 0.12, dur: 0.05 }); }, { gap: 0.07 });
  };
  W.say = function (name, o) { this.ctx.sound.play(name, o); };

  // ================================================================ dressing up
  W.outfit = function () {
    var w = this, c = w.ctx;
    CA.meshes(w.g);
    CA.sounds(c.sound);
    w.men.forEach(function (m) {
      m.pup = c.hero({ scale: 0.7, seed: 3 + m.i });
      m.pup.to(w.s < 0 ? 'ca_dive' : 'ca_rise', 0);
      m.pup.face('happy');
    });
    w.knit = CA.SOCKS[0].c; w.lineHot = 0; w.streaks = [];
    for (var i = 0; i < 15; i++) w.streaks.push({ x: Math.random(), y: Math.random(), z: Math.random(), k: Math.random() });
    w.breeze = null;
  };

  // ================================================================= the events
  W.pop = function (text, x, d, o) { if (!this.demo) this.ui.pop(text, [x, this.y(d), 1], o); };
  W.where = function (x, d, z) { return [x, this.y(d), z || 0]; };

  W.onSkim = function (m, o, n) {
    var w = this, side = o.x > m.x ? 1 : -1, x = (m.x + side * 0.9 + o.x - side * o.r) / 2, at = w.where(x, m.d + 0.5, 0.6), k = w.chain, hot = k >= 4;
    w.say('ca_skim', { step: k - 1, vol: 0.9 });
    m.lean -= side * 0.55; o.flinch = 1; o.flinchBy = side;
    w.lineHot = 1;
    w.fx.sparks(at, hot ? '#ffd23f' : '#ffffff', 5 + min(8, k), 0.55);
    w.fx.spawn({ p: at, v: [0, w.s * -7, 0], life: 0.26, size: 0.5, grow: 2.6, gravity: 0, blend: 'add', shape: 'streamer', colors: ['#ffffff', hot ? '#ffd23f' : '#bfe8ff'] });
    if (k >= 3) buzz(8);
    w.pop('+' + n + ' m', m.x - side * 1.2, m.d - 3.4, { color: hot ? '#ffd23f' : '#ffffff', size: 19 + min(12, k * 1.6), rise: 70 });
    if (hot) { m.gilt = 1; if (k === 4 || k === 8 || k === 12) { w.ctx.cam.zoomKick(0.7); if (!w.demo) w.ui.call(k === 4 ? 'Close shave!' : k === 8 ? 'Whisker!' : 'Untouchable!', { small: true, color: '#ffd23f', y: 0.52 }); } }
    if (w.spool) w.spool.bump();
  };
  W.onBump = function (m, o, side) {
    var w = this, at = w.where(m.x, m.d);
    w.say('squeak', { vol: 1 }); w.say('pop', { delay: 0.02 }); w.say(o.def.noise || 'boing', { vol: 0.6, delay: 0.04 });
    buzz([20, 40, 20]);
    m.pup.squash(-0.42); m.pup.face('shock', 0.7); m.whirl = side * TAU; m.pup.flash = 0.7;
    w.ctx.freeze(0.045); w.ctx.cam.shake(0.34);
    w.suds(at, 12); w.fx.ring(at, '#d8f4ff', 0.6, 3.6, 0.35, { rx: HALF });
    o.flinch = 1.6; o.flinchBy = -side;
    if (!w.demo) w.ui.vignette(0.35, '#8fdcff');
  };
  /* one bubble into twelve */
  W.suds = function (at, n) {
    for (var i = 0; i < n; i++) {
      var a = Math.random() * TAU, v = 4 + Math.random() * 7;
      this.fx.spawn({ p: at, v: [cos(a) * v, sin(a) * v, Math.random() * 2], life: 0.45 + Math.random() * 0.4, size: 0.34 + Math.random() * 0.4, grow: 0.2, gravity: 3, blend: 'normal', shape: 'pet_bubble', shapes: ['ring', 'puff'], colors: ['#ffffff', '#bfeaff'] });
    }
  };
  W.onSoft = function (m, o) { this.say('bubble', { pitch: (o.i || 0) % 5 }); buzz(8); m.pup.squash(-0.2); m.lean += 0.3; o.flinch = 1; o.flinchBy = m.x > o.x ? -1 : 1; };
  W.onLand = function (m, f, v, bounced) {
    var w = this;
    if (bounced) return;
    m.pup.to(w.s < 0 ? 'land' : 'ca_ceiling', 0.05); m.pup.squash(-0.3 - min(0.2, v * 0.01)); m.feet = 0;
    w.say('land', { vol: min(1, 0.4 + v * 0.03) }); buzz(14);
    w.ctx.cam.punch(0, w.s * v * 0.16, 0);
    var at = [m.x, w.y(f.d) + 0.1 * -w.s, 0.4];
    w.fx.puff(at, f.dust || '#efe6d2', 7, 0.8);
    w.clicks = 0;
  };
  W.onSlip = function () { this.say('slide', { vol: 0.5, pitch: 3 }); };
  W.onThrough = function (m, h, clean) {
    var w = this, i, f = h.floor, at = w.where(h.x, f.d, 0.4);
    f.flash = 1;
    w.say('ca_shoop', { vol: clean ? 1 : 0.7 }); buzz(12);
    if (clean) w.pop('+' + T.clean + ' m', m.x, m.d - 3.6, { color: '#ffe9a8', size: 20 });
    for (i = 0; i < 9; i++) w.fx.spawn({ p: [h.x + (i / 8 - 0.5) * h.w, at[1] - w.s * (1 + Math.random() * 3), 0.4], v: [(m.x - h.x - (i / 8 - 0.5) * h.w) * 1.6, w.s * (14 + Math.random() * 8), 0], life: 0.4, size: 0.24, grow: -0.2, gravity: 0, blend: 'add', shape: 'spark', colors: ['#ffffff', '#ffe08a'] });
    m.pup.squash(0.22);
    if (h.soot) { m.soot = 3; w.fx.puff(at, '#4a4650', 8, 1); }
    w.ctx.sound.lowpass(0.55); w.tw.after(0.35, function () { w.ctx.sound.lowpass(w.def.hush === undefined ? 0.12 : w.def.hush); });
    w.ctx.cam.zoomKick(-0.35);
  };

  // ------------------------------------------------------------- the turn
  W.onTurn = function (why) {
    var w = this, c = w.ctx, m = w.men[0];
    c.freeze(0.1);
    w.say('ca_twang'); buzz([60, 40, 25, 25, 25]);
    c.sound.intensity(0);
    w.shiver = 1; w.lineHot = 1.4;
    w.men.forEach(function (q) { q.pup.squash(0.55); q.pup.face(why === 'bonk' ? 'dizzy' : why === 'line' || why === 'yank' ? 'shock' : 'star', 0.9); if (why === 'bonk') { q.pup.to('dizzy', 0.06); w.fx.stars(w.where(q.x, q.d - 1.5, 1), '#ffd23f', 8); } });
    c.cam.shake(why === 'bonk' ? 0.55 : 0.3);
    if (w.breeze) { w.breeze.stop(0.25); w.breeze = null; }
    if (why === 'bottom') { w.rung = true; w.say('bell', { vol: 1 }); w.say('great', { delay: 0.15 }); if (!w.demo) { w.ui.call('ROCK BOTTOM!', { color: '#ffd23f', sub: '+400' }); } w.fx.confetti(w.where(m.x, m.d - 1, 1), 34, 1); }
    // what the peek shows: the best thing just out of reach
    if (why === 'line') {
      var best = null, i, o;
      for (i = 0; i < w.ents.length; i++) { o = w.ents[i]; if (o.kind === 'thing' && !o.taken && o.d0 > w.d + 10 && o.d0 < w.d + 52 && (!best || o.val * (o.fresh ? 3 : 1) > best.val * (best.fresh ? 3 : 1))) best = o; }
      w.glint = best; if (best) best.glint = 1;
      if (best) w.say('shimmer', { delay: 0.2, vol: 0.6 }); 
    }
    if (!w.demo) { w.ui.speed(0); }
  };
  W.onWash = function () {
    var w = this;
    w.say('ca_wash');
    w.men.forEach(function (m) { m.pup.to('ca_reel', 0.2); m.pup.face('star', 1.6); m.twirl = 1; });
  };
  W.onReel = function () {
    var w = this;
    w.ctx.sound.intensity(0.62);
    w.ctx.cam.zoomKick(-1.2);
    w.say('ca_ratchet');
    w.men.forEach(function (m) { m.pup.squash(0.35); });
  };

  // ------------------------------------------------------------- the reel
  W.onHook = function (m, l, o) {
    var w = this, n = w.count(), col = CA.TAG[o.tag].c, at = w.where(o.x, o.d, 0.8), big = o.tag === 'big' || o.tag === 'legend';
    w.say('ca_hook', { step: w.hookStep = (w.hookStep || 0) });
    w.hookStep++;
    if (o.def.call) w.say(o.def.call, { vol: 0.7, delay: 0.05 });
    if (o.sits) l.sat = 1;
    buzz(big ? 25 : 12);
    w.fx.ring(at, col, 0.6, big ? 6.5 : 4, 0.34, { rx: HALF });
    w.fx.stars(at, o.fresh ? '#ffffff' : col, o.fresh ? 12 : 6, 0.7);
    w.ripple = 1; m.pup.squash(0.16); l.sq.kick(6);
    w.ctx.cam.zoomKick(big ? 1.2 : 0.6); if (big) w.ctx.cam.shake(0.3);
    if (o.fresh) { w.fx.flash(at, '#ffffff', 2.6); w.pop(o.def.name + '!', o.x, o.d - 2, { color: '#ffffff', size: 21, hold: 1.25, rise: 74 }); w.say('reveal', { vol: 0.5, delay: 0.06 }); }
    else if (big) w.pop(o.def.name, o.x, o.d - 2, { color: col, size: 20, hold: 1.1 });
    if (o.tag === 'legend') { w.say('tada', { vol: 1 }); w.fx.confetti(at, 40, 1); }
  };
  W.onBundle = function (m, a) {
    var w = this, at = w.where(a.x, a.d, 1);
    w.say('ca_tie'); buzz([15, 30, 15, 30, 40]);
    w.hookStep = (w.hookStep || 0) + 1; a.sq.kick(-9);
    w.tw.after(0.2, function () { w.fx.confetti(at, 8, 0.55); w.fx.ring(w.where(a.x, a.d, 1), '#ff4d5e', 0.6, 5.2, 0.4, { rx: HALF }); a.sq.kick(12); });
    w.pop('Three of a kind!', a.x, a.d - 1, { color: '#ff8a96', size: 21, hold: 1.1 });
    w.ctx.cam.zoomKick(1);
  };
  W.onClip = function (m, l, o, lost, why) {
    var w = this, q = lost || l.o, at = w.where(l.x, l.d, 0.6), s = l.x > (o ? o.x : m.x) ? 1 : -1;
    if (why === 'swap') { w.say('ca_lost', { vol: 0.5, pitch: 5 }); w.drop1(q, l, s * 3); return; }
    w.say('ca_lost'); w.say('thud', { vol: 0.5 }); buzz(30);
    w.fx.puff(at, '#ffffff', 6, 0.8); m.pup.face('sad', 0.8);
    m.tail.links.forEach(function (k) { k.px -= s * 0.35; });
    if (o) { o.flinch = 1.4; o.flinchBy = -s; }
    w.drop1(q, l, s * 7);
  };
  /* what falls, falls: arms out, turning over, into the view below */
  W.drop1 = function (o, l, vx) {
    (this.fallen = this.fallen || []).push({ o: o, x: l.x, y: this.y(l.d), vx: vx, vy: 6 * -this.s, r: l.roll, w: vx * 0.6, t: 0 });
  };
  W.onKnot = function (m, l, o) { var w = this; w.say('stretch', { vol: 0.8 }); buzz(12); l.sq.kick(8); w.fx.sparks(w.where(l.x, l.d, 1), '#ffd23f', 8, 0.6); w.pop('Good knot!', l.x, l.d - 1, { color: '#ffe9a8', size: 18 }); o.flinch = 1; o.flinchBy = 1; };
  W.onFull = function (m, o) {
    var w = this;
    if (o) { w.say('boing', { vol: 0.35, pitch: 4 }); o.flinch = 1; o.flinchBy = o.x > m.x ? 1 : -1; return; }
    if (w.rangFull) return;
    w.rangFull = true;
    w.say('ding', { vol: 0.9 }); w.say('ding', { vol: 0.7, delay: 0.14, pitch: 4 });
    if (!w.demo) w.ui.call('Full line!', { small: true, color: '#ffe9a8', y: 0.24 });
    w.ctx.sound.intensity(0.85);
  };
  W.onHome = function (m, f) { f.flash = 0.8; this.say('ca_shoop', { vol: 0.45, pitch: 4 }); this.ctx.cam.zoomKick(0.3); };

  // ================================================================= the numbers
  W.hud = function () {
    var w = this, ui = w.ui, ph = w.phase, left, c = w.ctx, i, h, was;
    if (w.demo) return;
    if (ph === 'drop' || ph === 'turn') {
      if (!w.spool) { w.spool = ui.meter('line', { icon: 'spool', side: 'right', color: '#ffffff', label: ' ' }); w.spoolText = w.spool.el.querySelector('em'); }
      left = max(0, w.line + w.free - w.d);
      w.spool.set(w.endless ? 1 : clamp(left / w.lineFull, 0, 1), left < 40 && !w.endless);
      w.spool.el.style.setProperty('--c', left > 40 || w.endless ? '#eaf4ff' : left > 24 ? '#ffb02e' : '#ff4a4a');
      was = w.endless ? '\u221e' : Math.ceil(left) + 'm';
      if (was !== w.spoolWas) { w.spoolText.textContent = was; w.spoolWas = was; }
      ui.hearts(w.soap, w.soapFull, 'bubble');
      if (ui.chips.hearts) ui.chips.hearts.style.setProperty('--rose', '#8fdcff');
      c.setScore(Math.round(w.deep * 2));
    } else if (w.spool) { w.spool.free(); w.spool = null; ui.chip('hearts', null); }
    if (ph !== 'perch' && ph !== 'fly') ui.chip('deep', Math.round(ph === 'drop' ? w.d : w.deep) + ' m', { icon: w.s < 0 ? 'down' : 'up', bump: false });
    if (ph === 'reel' || ph === 'heave') {
      h = '';
      w.men.forEach(function (m) { if (m.tail) m.tail.links.forEach(function (l) { h += '<i style="display:inline-block;width:' + (l.n > 1 ? 13 : 9) + 'px;height:' + (l.n > 1 ? 13 : 9) + 'px;border-radius:' + (l.n > 1 ? '4px' : '50%') + ';margin:1px;vertical-align:middle;background:' + CA.TAG[l.tag].c + '"></i>'; }); });
      for (i = w.count(); i < w.loops; i++) h += '<i style="display:inline-block;width:9px;height:9px;border-radius:50%;margin:1px;vertical-align:middle;box-shadow:inset 0 0 0 1.500px #93a3d0"></i>';
      if (h !== w.pips) { w.pips = h; var chip = ui.chip('loops', '', { icon: 'hookloop', html: '<span style="display:inline-block;max-width:74px;white-space:normal;line-height:1">' + h + '</span>' }); if (chip) { chip.style.height = 'auto'; PK.replay(chip, 'bump'); } }
    } else if (ui.chips.loops) { ui.chip('loops', null); w.pips = ''; }
    if (ph === 'drop' && w.chain > 1) ui.combo(w.chain, 1 - w.chainT / T.lapse, 'Skim'); else if (w.comboOn !== false && ph !== 'scoop') ui.combo(0);
  };

  // ================================================================== each frame
  W.showStep = function (dt, real) {
    var w = this, ph = w.phase, k, sp;
    w.lineHot = max(0, w.lineHot - real * 2.2); w.shiver = max(0, (w.shiver || 0) - real * 1.9); w.ripple = max(0, (w.ripple || 0) - real * 3);
    w.floors.forEach(function (f) { if (f.flash > 0) { f.flash = max(0, f.flash - real * 3); if (f.group) f.group.flash = f.flash > 0 ? [1, 0.95, 0.8, f.flash * 0.5] : null; } });
    // wind in his ears
    if (ph === 'drop' && !w.demo) {
      sp = clamp((w.men[0].v - 6) / 20, 0, 1);
      if (!w.breeze) w.breeze = w.ctx.sound.loop('wind', { vol: 0.1, pitch: 0 });
      w.breeze.set({ vol: 0.1 + sp * 0.32, pitch: sp * 7 });
      w.ctx.sound.intensity(0.34 + clamp(w.d / 420, 0, 0.3) + min(0.3, w.chain * 0.05));
      var left = w.line + w.free - w.d;
      if (!w.endless && left < 40 && left > 0) { w.humT = (w.humT || 0) - real; if (w.humT <= 0) { w.humT = 0.1 + left / 130; w.say('tick', { step: Math.round(9 - left / 4.500), vol: 0.45 }); } }
    }
    w.men.forEach(function (m) { w.littleYou(m, dt, real); });
    if (w.fallen) for (k = w.fallen.length - 1; k >= 0; k--) { var q = w.fallen[k]; q.t += dt; q.vy += 34 * w.s * dt; q.x += q.vx * dt; q.y += q.vy * dt; q.r += q.w * dt; if (q.t > 1.6) w.fallen.splice(k, 1); }
    w.hud();
  };
  /* his body: the pose, the lean, the face */
  W.littleYou = function (m, dt, real) {
    var w = this, a = m.pup, ph = w.phase, want = clamp((m.tx - m.x) / 5, -1, 1), v = clamp(m.vx / T.top, -1, 1);
    m.kick *= Math.exp(-9 * real);
    m.lean += (clamp(v * 0.75 + m.kick * 1.4, -1, 1) - m.lean) * (1 - Math.exp(-18 * real));
    a.steer = clamp(m.lean, -1.2, 1.2);
    if (m.whirl) { k = min(abs(m.whirl), real * 16) * PK.sign(m.whirl); m.whirl -= k; m.spun = (m.spun || 0) + k; if (abs(m.whirl) < 0.02) { m.whirl = 0; m.spun = 0; } }
    if (m.twirl > 0) m.twirl = max(0, m.twirl - real * 2.6);
    m.gilt = max(0, (m.gilt || 0) - real * 0.7); m.soot = max(0, (m.soot || 0) - real);
    var k;
    a.pos[0] = m.x; a.pos[1] = w.y(m.d) - T.stand * 1.01; a.pos[2] = 0.1; a.speed = 0; a.glow = 0.16;
    if (ph === 'drop') {
      if (m.floor) {
        a.speed = abs(m.vx) * 0.8 + (m.floor.slide ? 5 : 0);
        k = abs(m.vx) > 2 ? PK.sign(m.vx) : 0;
        if (m.held) a.to(m.held, 0.08);
        else if (a.state === 'land' && a.t < 0.13) { /* still getting up */ }
        else a.to(w.s > 0 ? 'ca_ceiling' : abs(m.vx) > 2 ? 'run' : m.idle > 0.55 ? 'think' : 'idle', 0.08);
        a.yaw = PK.approachAngle(a.yaw, k * 1.15, 18, real); a.roll = 0;
        if (abs(m.vx) > 4 && (m.feet = (m.feet || 0) - real) <= 0) { m.feet = 0.11; w.say('ca_feet'); w.fx.dust([m.x - k, w.y(m.floor.d) - 0.1 * w.s, 0.5], '#efe6d2'); }
        if (m.idle > 0.5) { k = Math.floor((m.idle - 0.5) / 0.3); if (k !== w.clicks && k < 3) { w.clicks = k; w.say('ca_click', { pitch: k * 3 }); } }
      } else {
        if (a.state !== 'ca_dive' && a.state !== 'ca_rise') { a.to(w.s < 0 ? 'ca_dive' : 'ca_rise', 0.16); w.clicks = 0; }
        a.yaw = PK.approachAngle(a.yaw, w.s < 0 ? PI : 0, 16, real);
        a.roll = a.steer * 0.62 * (w.s < 0 ? 1 : -1) + (m.spun || 0);
      }
    } else if (ph === 'turn') { a.yaw = PK.approachAngle(a.yaw, 0, 12, real); a.roll = a.steer * -0.3; }
    else if (ph === 'reel') {
      a.to('ca_reel', 0.15); a.yaw = PK.approachAngle(a.yaw, 0, 12, real);
      a.want = PK.approach(a.want || 0, abs(want) > 0.06 ? want : (a.want || 0.4) * 0.98, 9, real);
      a.roll = -a.steer * 0.42 * -w.s;
      if (m.twirl > 0) a.yaw = ease.outCubic(1 - m.twirl) * TAU;
    }
    if (w.phase !== 'heave' || !w.showHeave) a.update(real);
  };

  // =============================================================== the drawing
  var pt = [0, 0, 0], pu = [0, 0, 0];
  /* a stretch of knitted line from a to c: little stitches in the sock's colours */
  W.stitch = function (g, a, c, from, wide) {
    var w = this, dx = c[0] - a[0], dy = c[1] - a[1], len = hypot(dx, dy), n = max(1, Math.round(len / 1.25)), i, k = w.knit, hot = clamp(w.lineHot, 0, 1), left = w.phase === 'drop' && !w.endless ? w.line + w.free - w.d : 99, col;
    for (i = 0; i < n; i++) {
      pt[0] = a[0] + dx * i / n; pt[1] = a[1] + dy * i / n; pt[2] = a[2];
      pu[0] = a[0] + dx * (i + 1) / n; pu[1] = a[1] + dy * (i + 1) / n; pu[2] = c[2];
      col = k[((from + i) % 3 + 3) % 3];
      if (left < 40) col = left < 12 ? '#ff3b30' : left < 26 ? ((i + Math.floor(w.t * 14)) % 2 ? '#ff7a1a' : '#ff3b30') : '#ffb02e';
      g.rod(pt, pu, (wide || 0.2) * (1 + hot * 0.7), hot > 0.5 ? '#ffffff' : col, { glow: 0.25 + hot * 0.7 }, 'box');
    }
    return from + n;
  };
  /* The line, from his belt to the tip of the rod, through every hole he came by. */
  W.drawLine = function (g) {
    var w = this, tip = w.tip || [3, 9, 0], ph = w.phase;
    w.men.forEach(function (m, n) {
      var s = w.s, y = w.y(m.d), ax = m.x, ay = y + 0.35 * -s, i, x, d, up = w.edge.y1 + 3, ways = m.ways, W0 = m.wake, last, shiv = w.shiver;
      if (ph === 'scoop' || ph === 'whirl' || ph === 'weigh') return;
      // the slack he has left behind him straightens out in its own time
      last = ways.length ? ways[ways.length - 1] : null;
      var bx = last ? last.x : (w.men.length > 1 ? m.x * 0.9 : tip[0]), bd = last ? last.d : -tip[1];
      if (w.def.ceilings === false) { bx = tip[0]; bd = -tip[1]; }
      if (ph === 'drop') {
        if (!W0.length || m.d - W0[W0.length - 1][1] > 1.6) { W0.push([m.x, m.d]); if (W0.length > 34) W0.shift(); }
        while (W0.length && W0[W0.length - 1][1] > m.d) W0.pop();
      } else W0.length = 0;
      var px = ax, py = ay, from = Math.floor(m.d / 1.25);
      for (i = W0.length - 1; i >= 0; i--) {
        d = W0[i][1];
        if (d < bd + 0.5) break;
        x = bx + (m.x - bx) * clamp((d - bd) / max(0.5, m.d - bd), 0, 1);
        W0[i][0] += (x - W0[i][0]) * 0.055;
        if (W0[i][1] > m.d - 0.8) continue;
        from = w.stitch(g, [px, py, -0.15], [W0[i][0], w.y(d), -0.15], from); px = W0[i][0]; py = w.y(d);
        if ((py - up) * -s < 0 === false && abs(py - y) > 64) return;
      }
      // then taut from hole to hole, shivering if it has just been pulled up short
      for (i = ways.length - 1; i >= -1; i--) {
        var q = i >= 0 && w.def.ceilings !== false ? [ways[i].x, w.y(ways[i].d)] : [w.men.length > 1 ? tip[0] + (n ? -0.6 : 0.6) : tip[0], tip[1]], far = abs(q[1] - py), cut = min(1, 64 / max(1, far));
        var ex = px + (q[0] - px) * cut, ey = py + (q[1] - py) * cut;
        if (shiv > 0.02 && far > 4) {
          var N = 14, lx = px, ly = py;
          for (var j = 1; j <= N; j++) { var u = j / N, wob = sin(u * PI * 5 + w.t * 70) * sin(u * PI) * shiv * 0.8, nx = lerp(px, ex, u) + wob, ny = lerp(py, ey, u); from = w.stitch(g, [lx, ly, -0.15], [nx, ny, -0.15], from); lx = nx; ly = ny; }
        } else from = w.stitch(g, [px, py, -0.15], [ex, ey, -0.15], from);
        px = q[0]; py = q[1];
        if (abs(py - y) > 62) return;
        if (w.def.ceilings === false) return;
      }
    });
  };
  /* the tail: what hangs from him, thing by thing */
  W.drawTail = function (g, m) {
    var w = this, L = m.tail && m.tail.links, i, l, px = m.x, pd = m.d + 1.2, y, x, d, k, r, s = w.s, wob, from = 0;
    if (!L) return;
    for (i = 0; i < L.length; i++) {
      l = L[i];
      r = -s * Math.atan2(l.x - px, (l.d - pd) || 0.01);
      l.roll = PK.approachAngle(l.roll, r * 0.85, 15, 1 / 60);
      k = ease.outCubic(l.k);
      x = lerp(l.fx, l.x, k) + cos(l.roll) * l.side * 0.4 * k; d = lerp(l.fd, l.d, k); y = w.y(d);
      from = w.stitch(g, [px, w.y(pd), -0.3], [l.x, w.y(l.d), -0.3], from, 0.18);
      wob = 1 + w.ripple * 0.14 * sin(w.t * 26 - i * 1.1);
      w.drawLink(g, l, x, y, 0.15 + (L.length - i) * 0.02, { roll: l.roll, k: 1, sx: wob * (l.pinch ? 1 - 0.3 * l.pinch : 1) / Math.sqrt(l.sq.v), sy: l.sq.v * (l.pinch ? 1 + 0.2 * l.pinch : 1) * (1 + (1 - k) * 0.35), glow: 0.14 });
      px = l.x; pd = l.d;
    }
  };
  /* one link: a thing, a pair, or three in a bow */
  var TRIO = [[-0.27, 0.16, 0.22], [0.28, 0.13, -0.2], [0, -0.3, 0.05]];
  W.drawLink = function (g, l, x, y, z, q) {
    var w = this, i, n = l.list.length, k, c, sn, o, t, px, py, e, base = l.base || l.o.size;
    if (n < 2) { w.drawThing(g, l.o, x, y, z, q); return; }
    t = l.tied === undefined ? 1 : clamp((w.t - l.tied) / 0.24, 0, 1); e = ease.inOutCubic(t);
    c = cos(q.roll || 0); sn = sin(q.roll || 0);
    for (i = 0; i < n; i++) {
      o = TRIO[i]; k = base * 0.92 * (q.k || 1);
      px = x + (o[0] * c - o[1] * sn) * k * (q.sx || 1); py = y + (o[0] * sn + o[1] * c) * k * (q.sy || 1);
      if (t < 1 && l.from) { var f = i === 0 ? null : l.from[i - 1]; if (f) { px = lerp(f[0], px, e); py = lerp(w.y(f[1]), py, e); } }
      w.drawThing(g, l.list[i], px, py, z + i * 0.35, { roll: (q.roll || 0) + o[2], k: (q.k || 1) * 0.86, sx: q.sx, sy: q.sy, glow: q.glow, tag: i === 1 ? 1 : 0 });
    }
    if (n === 3 && t > 0.6) {
      k = ease.outBack(clamp((t - 0.6) / 0.4, 0, 1)) * (q.k || 1) * min(1.5, base / 3);
      g.shape('box', x, y - 0.1, z + 1.1, 0.34 * k, base * 1.15 * k, 0.12, '#e8303f', { rz: q.roll, glow: 0.3 }); g.shape('box', x, y - 0.1, z + 1.12, base * 1.15 * k, 0.34 * k, 0.12, '#e8303f', { rz: q.roll, glow: 0.3 });
      g.shape('bowtie', x, y + 0.1, z + 1.3, 2.6 * k, 1.5 * k, 0.6, '#ff4a58', { rz: (q.roll || 0) + sin(w.t * 6) * 0.08, glow: 0.35 });
    }
  };

  W.drawLittle = function (g, m) {
    var w = this, a = m.pup, i, n, t = w.t, y = w.y(m.d), ph = w.phase, r, k;
    // a breath of light behind him, so that he never sinks into the scenery
    g.shape('box', m.x, y, -1.5, 7.4, 8.4, 0.02, '#ffffff', { a: -(w.indoors ? 0.5 : 0.34), dec: 'ca_white', glow: 1 });
    a.draw(g);
    if (m.soot > 0) { var h = a.head(-0.2); g.shape('sph', h[0] + 0.3, h[1], h[2] + 0.62, 0.4, 0.3, 0.1, '#2a2730', { a: min(0.99, m.soot) }); }
    if (ph === 'drop' || ph === 'turn' || ph === 'perch') {
      n = w.s > 0 ? 0 : w.soap;
      for (i = 0; i < n; i++) {
        r = t * 1.9 + i * TAU / max(1, n); k = 1 + sin(t * 5 + i * 2) * 0.07;
        var bx = m.x + cos(r) * 2.35, by = y + sin(r * 1.0) * 1.7, bz = sin(r) * 1.4 + 0.6;
        g.shape('sph', bx, by, bz, 1.45 * k, 1.45 / k, 1.45 * k, '#bfeaff', { a: 0.34, m: 'glass' });
        g.shape('sph', bx - 0.34, by + 0.36, bz + 0.52, 0.34, 0.26, 0.14, '#ffffff', { a: 0.95, glow: 1 }); g.shape('sph', bx + 0.3, by - 0.38, bz + 0.5, 0.16, 0.14, 0.1, '#ffd9f4', { a: 0.9, glow: 1 });
      }
    }
    if (m.gilt > 0 && ph === 'drop') w.fx.trail('gilt' + m.i, [m.x, y + 1.4 * -w.s, -0.6], '#ffd23f', 0.9 * m.gilt, 0.45, { add: true, a: 0.8 });
  };
  /* what he sees going past: short pale strokes, longer the faster he goes */
  W.drawStreaks = function (g) {
    var w = this, e = w.edge, v = w.men[0].v, i, q, h = e.y1 - e.y0 + 20, y, len = clamp(abs(v) * 0.2, 0.5, 5.500), a = clamp((abs(v) - 8) / 22, 0, 1) * 0.42;
    if ((w.phase !== 'drop' && w.phase !== 'reel') || a <= 0.02) return;
    for (i = 0; i < w.streaks.length; i++) {
      q = w.streaks[i]; y = e.y0 - 10 + PK.mod(q.y * h - e.y0 * (1 + q.k * 0.35), h);
      g.shape('box', w.cam.x + (q.x - 0.5) * (w.viewW + 6), y, q.z * 6 - 5, 0.075, len * (0.6 + q.k), 0.05, '#ffffff', { a: a * (0.4 + q.k * 0.6), glow: 1 });
    }
  };
  W.draw = function (g) {
    var w = this, ph = w.phase, dt = 1 / 60, m, i;
    if (!w.edge) return;
    w.drawPlace(g, dt);
    w.drawHoles(g);
    if (ph !== 'scoop' && ph !== 'weigh' && ph !== 'whirl') { w.drawEnts(g); w.drawLine(g); }
    // the wash itself, a bar of gold going up the screen
    if (w.wash >= 0 && w.wash < 0.42) { var yy = w.y(w.turnAt + 24 - w.wash * 170); g.shape('box', w.cam.x, yy, 1.8, w.viewW * 1.3, 15, 0.02, '#ffffff', { a: -0.85 * (1 - w.wash / 0.42), dec: 'ca_gold', glow: 1 }); }
    if (w.glint && ph === 'turn') { var o = w.glint, k = sin(clamp(w.pt / 0.5, 0, 1) * PI), gy = w.y(o.d); g.shape('sparkle', o.x + 0.6, gy + 0.6, 1.6, 5.5 * k, 5.5 * k, 0.3, '#ffffff', { glow: 1, rz: w.t * 2 }); g.shape('box', o.x, gy, 1.4, 11 * k, 11 * k, 0.02, '#ffffff', { a: -0.8 * k, dec: 'ca_gold', glow: 1 }); }
    if (w.fallen) for (i = 0; i < w.fallen.length; i++) { m = w.fallen[i]; w.drawThing(g, m.o, m.x, m.y, 0.8, { roll: m.r, k: max(0.2, 1 - m.t * 0.45) }); }
    if (ph !== 'scoop' && ph !== 'weigh' && ph !== 'whirl') w.men.forEach(function (q) { if (ph === 'reel' || ph === 'heave') w.drawTail(g, q); w.drawLittle(g, q); });
    w.drawStreaks(g);
    if (w.drawCloud) w.drawCloud(g, dt);
    if (w.gold) w.gold.draw(g, dt);
    if (w.twist.draw) w.twist.draw(g, dt);
  };
})(typeof window !== 'undefined' ? window : globalThis);
