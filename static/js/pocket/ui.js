/* POCKET WORLDS -- the HUD.

   Everything drawn over the 3D view: the score and its three stars, the
   combo, hearts, clock and meters; the big call-outs; the little numbers
   that fly off things; the ghost hand that teaches a gesture without a word
   too many; the buttons under the thumbs; the sheets; and a 2D canvas (the
   "ink") for aim dots, slices and drawn lines.

   It is plain DOM over the canvas, styled by static/css/pocket/play.css in
   the platform's own two looks, laid out in safe areas and thumb reach.
   Times run on the stage's clock (ui.update), so a paused game's numbers
   wait too.

   A world talks to it like this:

     ui.score(1200)                      the big number; stars fill by themselves
     ui.combo(5, 0.6)                    x5, with this much of its time left
     ui.hearts(2, 3)   ui.timer(41.2)   ui.progress(0.4, {icon: 'flag'})
     ui.chip('gold', '12', {icon: 'star'})
     ui.meter('ink', {label: 'INK', color: '#7ad8ff'}).set(0.7)
     ui.call('PERFECT!', {color: '#ffd95e', sub: '50.0 / 50.0'})
     ui.pop('+50', [x, y, z] or {x, y}, {color, size})
     ui.toast('A shortcut!', {icon: 'spark'})
     var c = ui.coach({g: 'swipe-up', text: 'Jump'}); ... c.done();
     var b = ui.button({icon: 'bolt', label: 'Boost', side: 'right', on: fn});
     ui.choice({title, options: [{icon, label, sub}], pick: fn(i)})
     ui.sheet({title, html, onClose})    ui.letterbox(true)   ui.caption('CUT!')
     var c2d = ui.ink();                 CSS pixels, cleared every frame     */
(function (global) {
  'use strict';
  var PK = global.PK;

  // ================================================================== icons
  var I = {
    pause: '<path d="M9 5.5v13M15 5.5v13"/>',
    play: '<path d="M8 5.2v13.6a.8.8 0 0 0 1.2.7l10.6-6.8a.8.8 0 0 0 0-1.4L9.2 4.5a.8.8 0 0 0-1.2.7z" fill="currentColor"/>',
    again: '<path d="M19.5 12a7.5 7.5 0 1 1-2.3-5.4"/><path d="M19.8 3.8v4.4h-4.4"/>',
    home: '<path d="M4 11.2 12 4.5l8 6.7"/><path d="M6.2 9.8V19a.9.9 0 0 0 .9.9h9.8a.9.9 0 0 0 .9-.9V9.8"/><path d="M10 19.7v-5h4v5"/>',
    maps: '<path d="M4 6.6 9.2 4.4l5.6 2.4L20 4.6v12.8l-5.2 2.2-5.6-2.4L4 19.4z"/><path d="M9.2 4.4v12.8M14.8 6.8v12.8"/>',
    trophy: '<path d="M7.5 4.5h9v5.2a4.5 4.5 0 0 1-9 0z"/><path d="M7.5 6H4.6a3.4 3.4 0 0 0 3.3 4.6M16.5 6h2.9a3.4 3.4 0 0 1-3.3 4.6"/><path d="M12 14.2v3M8.6 19.6h6.8M10 17.2h4v2.4h-4z"/>',
    star: '<path d="m12 3.4 2.6 5.4 5.9.8-4.3 4.1 1 5.9L12 16.8l-5.2 2.8 1-5.9-4.3-4.1 5.9-.8z" fill="currentColor" stroke-linejoin="round"/>',
    heart: '<path d="M12 19.6S4.2 15 4.2 9.4A4.3 4.3 0 0 1 12 6.9a4.3 4.3 0 0 1 7.8 2.5C19.8 15 12 19.6 12 19.6z" fill="currentColor"/>',
    sound: '<path d="M4.5 9.8v4.4h3l4.4 3.6V6.2L7.5 9.8z"/><path d="M15.2 9.2a4 4 0 0 1 0 5.6M17.8 6.8a7.4 7.4 0 0 1 0 10.4"/>',
    mute: '<path d="M4.5 9.8v4.4h3l4.4 3.6V6.2L7.5 9.8z"/><path d="m15.4 9.8 4.6 4.6M20 9.8l-4.6 4.6"/>',
    music: '<path d="M9 17.6V6.2l10-2v11.2"/><circle cx="6.7" cy="17.6" r="2.3"/><circle cx="16.7" cy="15.4" r="2.3"/>',
    buzz: '<rect x="8.2" y="4.2" width="7.6" height="15.6" rx="1.8"/><path d="M5 8.4v7.2M19 8.4v7.2M2.6 10.4v3.2M21.4 10.4v3.2"/>',
    help: '<circle cx="12" cy="12" r="8.4"/><path d="M9.6 9.6a2.5 2.5 0 1 1 3.6 2.2c-.8.4-1.2.9-1.2 1.8"/><path d="M12 16.6v.1"/>',
    close: '<path d="m6.5 6.5 11 11M17.5 6.5l-11 11"/>',
    next: '<path d="m9.2 5.4 6.6 6.6-6.6 6.6"/>',
    back: '<path d="m14.8 5.4-6.6 6.6 6.6 6.6"/>',
    check: '<path d="m5 12.6 4.6 4.6L19.4 7.4"/>',
    bolt: '<path d="M13.2 3.4 5.4 13.6h5.2l-1 7 8-10.4h-5.2z" fill="currentColor"/>',
    clock: '<circle cx="12" cy="12.4" r="7.9"/><path d="M12 8v4.6l3 1.9M9.6 2.9h4.8"/>',
    flag: '<path d="M6 20.4V4.2"/><path d="M6 5h11.4l-2.4 3.9 2.4 3.9H6z" fill="currentColor"/>',
    book: '<path d="M12 6.4c-1.7-1.3-4-1.8-7.4-1.8v13.2c3.4 0 5.7.5 7.4 1.8 1.7-1.3 4-1.8 7.4-1.8V4.6c-3.4 0-5.7.5-7.4 1.8z"/><path d="M12 6.4v13.2"/>',
    bag: '<path d="M5.2 8h13.6l-1 11.2a1.6 1.6 0 0 1-1.6 1.4H7.8a1.6 1.6 0 0 1-1.6-1.4z"/><path d="M9 8V6.8a3 3 0 0 1 6 0V8"/>',
    up: '<path d="M12 19.5V5M5.8 11 12 4.8l6.2 6.2"/>',
    down: '<path d="M12 4.5V19M5.8 13l6.2 6.2 6.2-6.2"/>',
    crown: '<path d="m4.4 8 3.9 3.6L12 5.2l3.7 6.4L19.6 8l-1.5 9.6H5.9z" fill="currentColor"/>',
    gear: '<circle cx="12" cy="12" r="3"/><path d="M12 3.6v2.2M12 18.2v2.2M3.6 12h2.2M18.2 12h2.2M6 6l1.6 1.6M16.4 16.4 18 18M18 6l-1.6 1.6M7.6 16.4 6 18"/>',
    eye: '<path d="M3 12s3.4-6 9-6 9 6 9 6-3.4 6-9 6-9-6-9-6z"/><circle cx="12" cy="12" r="2.6"/>',
    spark: '<path d="M12 3.6c.7 4.6 3 7 7.6 7.8-4.6.8-6.9 3.2-7.6 9-.7-5.8-3-8.2-7.6-9 4.6-.8 6.9-3.2 7.6-7.8z" fill="currentColor"/>',
    lock: '<rect x="5.6" y="10.6" width="12.8" height="9" rx="2"/><path d="M8.4 10.6V8a3.6 3.6 0 0 1 7.2 0v2.6"/>',
    friends: '<circle cx="9" cy="8.6" r="3.2"/><path d="M3.4 19a5.6 5.6 0 0 1 11.2 0"/><path d="M15.4 5.8a3 3 0 0 1 0 5.7M17.2 14a5.4 5.4 0 0 1 3.4 5"/>',
    globe: '<circle cx="12" cy="12" r="8.4"/><path d="M3.8 12h16.4M12 3.6c2.4 2.4 3.6 5.2 3.6 8.4s-1.2 6-3.6 8.4c-2.4-2.4-3.6-5.2-3.6-8.4s1.2-6 3.6-8.4z"/>',
    noog: '<rect x="6.4" y="3.6" width="11.2" height="9" rx="2.2" fill="currentColor"/><path d="M9.8 7.2v1.6M14.2 7.2v1.6" stroke="#0b1020"/><rect x="7.6" y="14" width="8.8" height="6.4" rx="1.6" fill="currentColor"/>',
    live: '<circle cx="12" cy="12" r="3.4" fill="currentColor"/><path d="M6.6 6.6a7.6 7.6 0 0 0 0 10.8M17.4 6.6a7.6 7.6 0 0 1 0 10.8"/>',
    tool: '<path d="M14.6 6.2a4 4 0 0 1 5-2.1l-2.7 2.7.4 2 2 .4 2.7-2.7a4 4 0 0 1-5.4 4.8L9 18.9a2 2 0 0 1-2.9-2.9l7.6-7.6a4 4 0 0 1 .9-2.2z"/>'
  };
  PK.icon = function (name, cls) {
    return '<svg class="pk-i' + (cls ? ' ' + cls : '') + '" viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + (I[name] || I.spark) + '</svg>';
  };
  PK.icons = I;

  function el(tag, cls, html) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (html !== undefined) n.innerHTML = html;
    return n;
  }
  PK.el = el;
  PK.esc = function (t) {
    return String(t === undefined || t === null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  };

  /* restart a CSS animation on a node */
  function replay(n, cls) { n.classList.remove(cls); void n.offsetWidth; n.classList.add(cls); }
  PK.replay = replay;

  var HAND = '<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M24 58c-7-5-13-14-15.500-20.500-1-2.700.4-4.900 2.600-5.300 2.200-.4 4 .8 5.500 3L20 40V12.500C20 9.500 22 8 24.200 8s4.200 1.500 4.200 4.500V28c.3-2.400 2-3.700 4.200-3.700s4 1.500 4.100 4c.5-2 2.100-3.200 4.200-3.200 2.300 0 4 1.600 4 4.200.7-1.500 2-2.300 3.700-2.300 2.300 0 3.900 1.700 3.900 4.300V42c0 7-2.500 12-6.500 16z" fill="#fff" stroke="#1b2440" stroke-width="3" stroke-linejoin="round"/></svg>';

  // ================================================================= the HUD
  function UI(root, gfx) {
    this.root = root;
    this.g = gfx;
    this.t = 0;
    this.calm = PK.device.calm();
    this.build();
    this.reset();
  }

  UI.prototype.build = function () {
    var r = this.root;
    this.inkCanvas = el('canvas', 'pk-ink');
    r.appendChild(this.inkCanvas);
    this.inkCtx = this.inkCanvas.getContext('2d');
    this.hud = el('div', 'pk-hud');
    this.hud.innerHTML =
      '<div class="pk-vig" data-n="vig"></div><div class="pk-flash" data-n="flash"></div><div class="pk-lines" data-n="lines"></div>' +
      '<div class="pk-top">' +
        '<button type="button" class="pk-round" data-ui data-n="pause" aria-label="Pause">' + PK.icon('pause') + '</button>' +
        '<div class="pk-mid"><div class="pk-score" data-n="score" aria-live="off">0</div>' +
          '<div class="pk-starbar" data-n="starbar" hidden><i data-n="starfill"></i><b>' + PK.icon('star') + '</b><b>' + PK.icon('star') + '</b><b>' + PK.icon('star') + '</b></div>' +
          '<div class="pk-combo" data-n="combo" hidden><span data-n="comboN"></span><i data-n="comboK"></i></div></div>' +
        '<div class="pk-side" data-n="side"></div>' +
      '</div>' +
      '<div class="pk-progress" data-n="progress" hidden><i data-n="progFill"></i><b data-n="progDot"></b></div>' +
      '<div class="pk-meters" data-n="meters"></div>' +
      '<div class="pk-toasts" data-n="toasts" role="status" aria-live="polite"></div>' +
      '<div class="pk-pops" data-n="pops" aria-hidden="true"></div>' +
      '<div class="pk-calls" data-n="calls" aria-hidden="true"></div>' +
      '<div class="pk-coach" data-n="coach" hidden aria-hidden="true"></div>' +
      '<div class="pk-btns" data-n="btns"></div>' +
      '<div class="pk-bars" data-n="bars"><i></i><i></i></div><div class="pk-caption" data-n="caption"></div>';
    r.appendChild(this.hud);
    var n = this.n = {};
    this.hud.querySelectorAll('[data-n]').forEach(function (e) { n[e.getAttribute('data-n')] = e; });
    this.stars_ = Array.prototype.slice.call(this.n.starbar.querySelectorAll('b'));
    this.sheets = el('div', 'pk-sheets');
    r.appendChild(this.sheets);
  };

  /* a clean HUD for a new run; ``goals`` are the score's three stars */
  UI.prototype.reset = function (goals) {
    var n = this.n;
    this.val = 0; this.shown = 0; this.goals = goals || null; this.got = 0;
    n.score.textContent = '0'; n.score.hidden = false;
    n.starbar.hidden = !goals; n.starfill.style.transform = 'scaleX(0)';
    this.stars_.forEach(function (s) { s.className = ''; });
    n.combo.hidden = true; n.progress.hidden = true; this.hud.classList.remove('has-progress');
    n.side.innerHTML = ''; n.meters.innerHTML = ''; n.btns.innerHTML = ''; n.toasts.innerHTML = '';
    n.pops.innerHTML = ''; n.calls.innerHTML = ''; n.caption.textContent = ''; n.caption.className = 'pk-caption';
    n.bars.classList.remove('on'); n.vig.style.opacity = 0; n.lines.style.opacity = 0; n.flash.style.opacity = 0;
    this.chips = {}; this.meters = {}; this.flashK = 0; this.vigK = 0; this.vigHold = 0; this.lineK = 0;
    this.coachDone();
    this.callQ = []; this.callT = 0; this.popN = 0; this.onStar = null; this.scoreFmt = null;
    this.inkUsed = false; this.clearInk();
  };
  UI.prototype.show = function (on) { this.hud.classList.toggle('off', !on); };

  UI.prototype.resize = function () {
    var c = this.inkCanvas, k = Math.min(global.devicePixelRatio || 1, 2);
    this.w = this.root.clientWidth; this.h = this.root.clientHeight;
    c.width = Math.round(this.w * k); c.height = Math.round(this.h * k);
    this.inkK = k;
    this.portrait = this.h >= this.w;
    this.root.classList.toggle('is-wide', !this.portrait);
    var cs = getComputedStyle(this.root);
    this.safe = { top: parseFloat(cs.getPropertyValue('--sat')) || 0, bottom: parseFloat(cs.getPropertyValue('--sab')) || 0 };
  };

  // ------------------------------------------------------------- the numbers
  UI.prototype.score = function (v, instant) {
    if (v === this.val && !instant) return;
    var up = v > this.val;
    this.val = v;
    if (instant) { this.shown = v; this.paintScore(); }
    if (up && !this.calm) replay(this.n.score, 'bump');
    var g = this.goals;
    if (!g) return;
    while (this.got < 3 && v >= g[this.got]) {
      this.got++;
      var s = this.stars_[this.got - 1];
      s.classList.add('on');
      if (!instant) {
        replay(s, 'pop');
        if (PK.sound) PK.sound.play('star', { step: this.got });
        PK.device.buzz([18, 40, 26]);
        this.call(['One star!', 'Two stars!', 'THREE STARS!'][this.got - 1], { color: '#ffd95e', icon: 'star', small: this.got < 3 });
        if (this.onStar) this.onStar(this.got);
      }
    }
    // the bar runs from star to star, each third its own stretch of score
    var lo = this.got ? g[this.got - 1] : 0, hi = this.got < 3 ? g[this.got] : g[2];
    var k = this.got >= 3 ? 1 : (this.got + PK.clamp01((v - lo) / Math.max(1, hi - lo))) / 3;
    this.n.starfill.style.transform = 'scaleX(' + k.toFixed(4) + ')';
  };
  UI.prototype.paintScore = function () {
    var v = Math.round(this.shown);
    this.n.score.textContent = this.scoreFmt ? this.scoreFmt(this.shown) : PK.comma(v);
  };
  /* show the score some other way: fn(value) -> text (a distance, a percent) */
  UI.prototype.format = function (fn) { this.scoreFmt = fn; this.paintScore(); };
  UI.prototype.hideScore = function () { this.n.score.hidden = true; this.n.starbar.hidden = true; };

  UI.prototype.combo = function (count, k, label) {
    var c = this.n.combo;
    if (!count || count < 2) { c.hidden = true; this.comboWas = 0; return; }
    c.hidden = false;
    if (count !== this.comboWas) {
      this.n.comboN.textContent = (label ? label + ' ' : '') + 'x' + count;
      c.style.setProperty('--heat', Math.min(1, count / 20).toFixed(2));
      if (count > (this.comboWas || 0)) replay(c, 'bump');
      this.comboWas = count;
    }
    this.n.comboK.style.transform = 'scaleX(' + PK.clamp01(k === undefined ? 1 : k).toFixed(3) + ')';
  };

  /* small counters at the top right: ui.chip('letters', 'F L _', {icon}) ; null takes one away */
  UI.prototype.chip = function (id, text, o) {
    o = o || {};
    var c = this.chips[id];
    if (text === null) { if (c) { c.remove(); delete this.chips[id]; } return null; }
    if (!c) {
      c = this.chips[id] = el('div', 'pk-chip' + (o.big ? ' big' : ''), (o.icon ? PK.icon(o.icon) : '') + '<span></span>');
      if (o.color) c.style.setProperty('--c', o.color);
      this.n.side.appendChild(c);
    }
    var s = c.querySelector('span');
    if (o.html !== undefined) { if (c.__h !== o.html) { c.__h = o.html; s.innerHTML = o.html; } }
    else if (s.textContent !== String(text)) { s.textContent = text; if (o.bump !== false && !this.calm) replay(c, 'bump'); }
    c.classList.toggle('warn', !!o.warn);
    return c;
  };
  UI.prototype.hearts = function (n, max, icon) {
    var h = '';
    for (var i = 0; i < max; i++) h += '<i class="' + (i < n ? 'on' : '') + '">' + PK.icon(icon || 'heart') + '</i>';
    var c = this.chip('hearts', '', { html: h });
    c.classList.add('hearts');
    if (this.heartsWas !== undefined && n < this.heartsWas) replay(c, 'hurt');
    this.heartsWas = n;
  };
  UI.prototype.timer = function (sec, o) {
    var low = sec <= (o && o.low !== undefined ? o.low : 10), s = Math.ceil(Math.max(0, sec));
    this.chip('timer', PK.clock(sec), { icon: 'clock', warn: low, bump: false });
    if (low && s !== this.tickWas && s > 0) { this.tickWas = s; replay(this.chips.timer, 'bump'); if (PK.sound) PK.sound.play('tick', { step: 10 - s }); }
    if (!low) this.tickWas = -1;
  };
  UI.prototype.progress = function (k, o) {
    var p = this.n.progress;
    if (k === null) { p.hidden = true; this.hud.classList.remove('has-progress'); return; }
    if (p.hidden) {
      p.hidden = false;
      this.hud.classList.add('has-progress');
      p.querySelectorAll('u').forEach(function (u) { u.remove(); });
      this.n.progDot.innerHTML = PK.icon(o && o.icon || 'flag');
      (o && o.marks || []).forEach(function (m) { var t = el('u'); t.style.left = m * 100 + '%'; p.appendChild(t); });
    }
    this.n.progFill.style.transform = 'scaleX(' + PK.clamp01(k) + ')';
    this.n.progDot.style.left = PK.clamp01(k) * 100 + '%';
  };
  /* a bar of its own: {label, icon, color, side: 'left' | 'right'} -> {set(k), el} */
  UI.prototype.meter = function (id, o) {
    var m = this.meters[id], self = this;
    if (m) return m;
    o = o || {};
    var e = el('div', 'pk-meter ' + (o.side || 'left'), (o.icon ? PK.icon(o.icon) : '') + '<span class="t"><i></i></span>' + (o.label ? '<em>' + PK.esc(o.label) + '</em>' : ''));
    if (o.color) e.style.setProperty('--c', o.color);
    this.n.meters.appendChild(e);
    var bar = e.querySelector('i'), was = -1;
    m = this.meters[id] = {
      el: e,
      set: function (k, warn) {
        k = PK.clamp01(k);
        if (Math.abs(k - was) > 0.002) { bar.style.transform = (o.tall === false ? 'scaleX(' : 'scaleY(') + k.toFixed(3) + ')'; was = k; }
        e.classList.toggle('warn', !!warn); return m;
      },
      bump: function () { replay(e, 'bump'); return m; },
      free: function () { e.remove(); delete self.meters[id]; }
    };
    return m;
  };

  // ------------------------------------------------------------ the big words
  /* One at a time; a newer one takes over from an older.  o: color, sub,
     icon, small, hold (sec), y (0..1 down the screen) */
  UI.prototype.call = function (text, o) {
    o = o || {};
    var box = this.n.calls;
    while (box.children.length > 1) box.removeChild(box.firstChild);
    if (box.firstChild) box.firstChild.classList.add('go');
    var c = el('div', 'pk-call' + (o.small ? ' small' : '') + (o.big ? ' big' : ''));
    c.style.setProperty('--c', o.color || '#ffffff');
    if (o.y !== undefined) c.style.top = o.y * 100 + '%';
    var word = String(text), html = '';
    // letter by letter, word by word: a word never breaks in the middle
    word.split(' ').forEach(function (w, wi) {
      html += (wi ? ' ' : '') + '<span class="w">';
      for (var i = 0; i < w.length; i++) html += '<b style="--i:' + (wi * 3 + i) + '">' + PK.esc(w[i]) + '</b>';
      html += '</span>';
    });
    c.innerHTML = '<div class="in">' + (o.icon ? PK.icon(o.icon) : '') + html + '</div>' + (o.sub ? '<small>' + PK.esc(o.sub) + '</small>' : '');
    box.appendChild(c);
    c.__left = o.hold || (o.big ? 1.5 : 0.95);
    return c;
  };
  /* a number (or a word) flying off a thing in the world */
  UI.prototype.pop = function (text, at, o) {
    o = o || {};
    var p = at && at.length === 3 ? this.g.project(at) : at || { x: this.w / 2, y: this.h * 0.4 };
    if (p.behind) return;
    var box = this.n.pops;
    if (box.children.length > 22) box.removeChild(box.firstChild);
    var e = el('span', 'pk-pop');
    e.textContent = text;
    e.style.cssText = 'left:' + PK.clamp(p.x, 24, this.w - 24).toFixed(1) + 'px;top:' + PK.clamp(p.y, 60, this.h - 30).toFixed(1) + 'px;color:' + (o.color || '#fff') +
      ';font-size:' + (o.size || 22) + 'px;--dx:' + ((this.popN++ % 3) - 1) * 12 + 'px;--up:' + (o.rise || 58) + 'px';
    e.__left = o.hold || 0.85;
    e.style.animationDuration = e.__left + 's';
    box.appendChild(e);
  };
  UI.prototype.toast = function (text, o) {
    o = o || {};
    var box = this.n.toasts;
    while (box.children.length > 2) box.removeChild(box.firstChild);
    var e = el('div', 'pk-toast' + (o.kind ? ' ' + o.kind : ''), (o.icon ? PK.icon(o.icon) : '') + '<span>' + PK.esc(text) + (o.sub ? '<small>' + PK.esc(o.sub) + '</small>' : '') + '</span>');
    e.__left = o.hold || 2.4;
    box.appendChild(e);
  };
  UI.prototype.banner = function (title, line) {
    var c = el('div', 'pk-banner', '<b>' + PK.esc(title) + '</b>' + (line ? '<span>' + PK.esc(line) + '</span>' : ''));
    c.__left = 2.6;
    this.n.calls.appendChild(c);
  };
  /* 3 2 1 GO, on the stage's clock */
  UI.prototype.countdown = function (from, done, word) {
    var self = this, n = from;
    this.cd = { t: 0, step: function () {
      if (n > 0) { self.call(String(n), { big: true, hold: 0.55 }); if (PK.sound) PK.sound.play('count'); n--; self.cd.t = 0.62; }
      else { self.call(word || 'GO!', { big: true, color: '#7dff9a', hold: 0.7 }); if (PK.sound) PK.sound.play('go'); self.cd = null; if (done) done(); }
    } };
    this.cd.step();
  };

  // --------------------------------------------------------------- the coach
  /* A hand that shows the gesture, over and over, until it has been done.
       g: tap | hold | swipe-up/down/left/right | swipe-sides | drag-sides |
          drag-back | drag-free | circle | slash | trace | flick | pads
       text (two or three words), x, y (0..1), sub */
  UI.prototype.coach = function (o) {
    var c = this.n.coach, self = this;
    c.hidden = false;
    c.className = 'pk-coach g-' + o.g;
    c.style.left = (o.x === undefined ? 0.5 : o.x) * 100 + '%';
    c.style.top = (o.y === undefined ? 0.68 : o.y) * 100 + '%';
    c.innerHTML = '<div class="path"></div><div class="hand">' + HAND + '</div>' + (o.text ? '<p>' + PK.esc(o.text) + (o.sub ? '<small>' + PK.esc(o.sub) + '</small>' : '') + '</p>' : '');
    var me = this.coachMe = { done: function () {
      if (self.coachMe !== me) return;
      self.coachMe = null;
      c.classList.add('done');
      self.coachT = 0.35;
      if (PK.sound) PK.sound.play('ok');
    }, g: o.g };
    return me;
  };
  UI.prototype.coachDone = function () { this.coachMe = null; this.n.coach.hidden = true; this.n.coach.innerHTML = ''; };

  // -------------------------------------------------------------- the buttons
  /* A thumb button.  o: icon, label, side 'left' | 'right' | 'mid', row (0 is
     lowest), size, color, on (pressed), off (let go), hold.  Answers on touch.
     -> {el, enable(bool), cool(sec), count(n), label(t), free()} */
  UI.prototype.button = function (o) {
    var self = this;
    var b = el('button', 'pk-btn ' + (o.side || 'right') + (o.size ? ' ' + o.size : ''), (o.icon ? PK.icon(o.icon) : '') + (o.html || '') + (o.label ? '<span>' + PK.esc(o.label) + '</span>' : '') + '<i class="cool"></i>');
    b.type = 'button';
    b.setAttribute('data-ui', '');
    b.setAttribute('aria-label', o.aria || o.label || o.icon || 'Action');
    b.style.setProperty('--row', o.row || 0);
    b.style.setProperty('--col', o.col || 0);
    if (o.color) b.style.setProperty('--c', o.color);
    var h = { el: b, enabled: true, coolT: 0, coolD: 0,
      enable: function (on) { h.enabled = !!on; b.classList.toggle('dim', !on); return h; },
      cool: function (sec) { h.coolT = h.coolD = sec; return h; },
      count: function (n) { var c = b.querySelector('.n'); if (n === null) { if (c) c.remove(); return h; } if (!c) { c = el('b', 'n'); b.appendChild(c); } c.textContent = n; return h; },
      label: function (t) { var s = b.querySelector('span'); if (s) s.textContent = t; return h; },
      pulse: function (on) { b.classList.toggle('pulse', on !== false); return h; },
      press: function () { down(); up(); },
      free: function () { b.remove(); self.live = self.live.filter(function (x) { return x !== h; }); } };
    function down(e) {
      if (e) { if (e.cancelable) e.preventDefault(); e.stopPropagation(); try { b.setPointerCapture(e.pointerId); } catch (x) { /* fine */ } }
      if (!h.enabled || h.coolT > 0) return;
      h.down = true; b.classList.add('in'); PK.device.buzz(8);
      if (o.on) o.on(h);
    }
    function up(e) { if (e) e.stopPropagation(); if (!h.down) return; h.down = false; b.classList.remove('in'); if (o.off) o.off(h); }
    b.addEventListener('pointerdown', down);
    b.addEventListener('pointerup', up);
    b.addEventListener('pointercancel', up);
    b.addEventListener('click', function (e) { if (e.detail === 0) { down(); up(); } });    // the keyboard's click
    this.n.btns.appendChild(b);
    (this.live = this.live || []).push(h);
    return h;
  };

  /* Stop and choose: cards to tap.  o: title, sub, options [{icon, label,
     sub, color, html}], pick(i, option), hold (true keeps the game running) */
  UI.prototype.choice = function (o) {
    var self = this, box = el('div', 'pk-choice', '<h3>' + PK.esc(o.title || '') + '</h3>' + (o.sub ? '<p>' + PK.esc(o.sub) + '</p>' : '') + '<div class="row"></div>');
    var row = box.querySelector('.row');
    o.options.forEach(function (op, i) {
      var b = el('button', 'pk-card', (op.html || '<span class="ico">' + PK.icon(op.icon || 'spark') + '</span>') + '<b>' + PK.esc(op.label) + '</b>' + (op.sub ? '<small>' + PK.esc(op.sub) + '</small>' : ''));
      b.type = 'button'; b.setAttribute('data-ui', '');
      b.style.setProperty('--i', i);
      if (op.color) b.style.setProperty('--c', op.color);
      b.addEventListener('click', function () {
        if (box.__done) return;
        box.__done = true;
        b.classList.add('picked');
        PK.device.buzz(14);
        if (PK.sound) PK.sound.play('ok');
        setTimeout(function () { box.remove(); self.choosing = null; }, 220);
        o.pick(i, op);
      });
      row.appendChild(b);
    });
    this.sheets.appendChild(box);
    this.choosing = { el: box, pick: function (i) { row.children[i].click(); }, n: o.options.length, free: function () { box.remove(); self.choosing = null; } };
    return this.choosing;
  };

  /* A sheet that slides up over the game: {title, html | node, foot, onClose,
     cls} -> {el, body, close()} */
  UI.prototype.sheet = function (o) {
    var self = this;
    var s = el('div', 'pk-sheet ' + (o.cls || ''), '<div class="pk-sheet-card" role="dialog" aria-modal="true" aria-label="' + PK.esc(o.title || '') + '">' +
      '<header><h2>' + PK.esc(o.title || '') + '</h2>' + (o.head || '') + '<button type="button" class="pk-round x" aria-label="Close">' + PK.icon('close') + '</button></header><div class="body"></div>' + (o.foot ? '<footer>' + o.foot + '</footer>' : '') + '</div>');
    s.setAttribute('data-ui', '');
    var body = s.querySelector('.body');
    if (o.html !== undefined) body.innerHTML = o.html;
    if (o.node) body.appendChild(o.node);
    var closed = false;
    var h = { el: s, body: body, close: function (quiet) {
      if (closed) return;
      closed = true;
      s.classList.add('out');
      self.openSheets = (self.openSheets || []).filter(function (x) { return x !== h; });
      setTimeout(function () { s.remove(); }, self.calm ? 0 : 240);
      if (o.onClose && quiet !== true) o.onClose();
    } };
    s.querySelector('.x').addEventListener('click', function () { if (PK.sound) PK.sound.play('ui'); h.close(); });
    s.addEventListener('click', function (e) { if (e.target === s) h.close(); });
    this.sheets.appendChild(s);
    (this.openSheets = this.openSheets || []).push(h);
    return h;
  };
  UI.prototype.closeSheets = function () { (this.openSheets || []).slice().forEach(function (h) { h.close(true); }); if (this.choosing) this.choosing.free(); };

  // --------------------------------------------------------------- the lens
  UI.prototype.flash = function (color, k, sec) {
    if (this.calm) k = Math.min(k || 0.6, 0.25);
    this.n.flash.style.background = color || '#fff';
    this.flashK = k === undefined ? 0.6 : k; this.flashD = sec || 0.28;
  };
  /* the edges close in: hurt (red, passing), or a mood that stays (hold) */
  UI.prototype.vignette = function (k, color, hold) {
    this.n.vig.style.setProperty('--c', color || '#e02040');
    if (hold) this.vigHold = k; else this.vigK = Math.max(this.vigK, k);
  };
  UI.prototype.speed = function (k) { this.lineK = this.calm ? 0 : k; };
  UI.prototype.letterbox = function (on) { this.n.bars.classList.toggle('on', !!on); };
  UI.prototype.caption = function (text, cls) {
    this.n.caption.className = 'pk-caption ' + (text ? 'on ' : '') + (cls || '');
    this.n.caption.textContent = text || '';
  };

  // ---------------------------------------------------------------- the ink
  UI.prototype.ink = function () {
    if (!this.inkUsed) { this.inkUsed = true; this.clearInk(); }
    return this.inkCtx;
  };
  UI.prototype.clearInk = function () {
    var c = this.inkCtx;
    if (!c) return;
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.clearRect(0, 0, this.inkCanvas.width, this.inkCanvas.height);
    c.setTransform(this.inkK || 1, 0, 0, this.inkK || 1, 0, 0);
    c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
  };
  UI.prototype.newFrame = function () {
    if (this.inkUsed) { this.inkUsed = false; this.inkStale = true; }
    else if (this.inkStale) { this.inkStale = false; this.clearInk(); }
  };

  // --------------------------------------------------------------- the clock
  function age(box, dt, out) {
    for (var i = box.children.length - 1; i >= 0; i--) {
      var c = box.children[i];
      if (c.__left === undefined) continue;
      c.__left -= dt;
      if (c.__left <= 0) {
        if (out && !c.__out) { c.__out = true; c.__left = out; c.classList.add('go'); }
        else box.removeChild(c);
      }
    }
  }
  UI.prototype.update = function (dt) {
    var n = this.n, self = this;
    this.t += dt;
    if (Math.abs(this.shown - this.val) > 0.4) {
      this.shown = PK.approach(this.shown, this.val, 14, dt);
      if (Math.abs(this.shown - this.val) < 0.6) this.shown = this.val;
      this.paintScore();
    } else if (this.shown !== this.val) { this.shown = this.val; this.paintScore(); }
    age(n.toasts, dt, 0.25);
    age(n.pops, dt);
    age(n.calls, dt, 0.22);
    if (this.cd) { this.cd.t -= dt; if (this.cd.t <= 0) this.cd.step(); }
    if (this.coachT > 0) { this.coachT -= dt; if (this.coachT <= 0 && !this.coachMe) this.coachDone(); }
    if (this.flashK > 0) { this.flashK = Math.max(0, this.flashK - dt / (this.flashD || 0.28)); n.flash.style.opacity = (this.flashK * this.flashK).toFixed(3); }
    this.vigK = Math.max(0, this.vigK - dt * 1.8);
    var v = Math.max(this.vigK, this.vigHold);
    if (v !== this.vigWas) { n.vig.style.opacity = v.toFixed(3); this.vigWas = v; }
    if (this.lineK !== this.lineWas) { n.lines.style.opacity = this.lineK.toFixed(2); this.lineWas = this.lineK; }
    (this.live || []).forEach(function (h) {
      if (h.coolT <= 0) return;
      h.coolT = Math.max(0, h.coolT - dt);
      h.el.style.setProperty('--cool', (h.coolT / h.coolD).toFixed(3));
      h.el.classList.toggle('cooling', h.coolT > 0);
      if (h.coolT === 0) replay(h.el, 'ready');
    });
    void self;
  };

  PK.UI = UI;
})(typeof window !== 'undefined' ? window : globalThis);
