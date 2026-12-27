/* POCKET WORLDS -- touch.

   Every world has a control scheme of its own; they are all made of the
   same few things, tuned once, here.  What makes a phone game feel instant
   is *when* it answers, so nothing waits for the finger to lift that does
   not have to:

     * a swipe fires the moment the finger has clearly gone somewhere, while
       it is still moving, and re-arms at that point -- left, up, right can
       be drawn without lifting;
     * a press is reported on the touch itself; a tap when it lifts quickly
       and has not wandered;
     * a drag carries its own speed, measured over the last tenth of a
       second, so a flick throws as hard as the thumb did.

   Events (input.on(name, fn)), all in CSS pixels from the stage's corner:

     press    {id, x, y, zone}                       a finger lands
     release  {id, x, y, time, vx, vy, moved, zone}  ...and lifts
     tap      {id, x, y, zone}                       a quick touch that stayed put
     double   {id, x, y}                             two of those in one place
     hold     {id, x, y}                             0.35 s without moving
     drag     {id, x, y, dx, dy, tx, ty, zone}       it moved (dx, dy since the
                                                     last one; tx, ty in all)
     swipe    'left' | 'right' | 'up' | 'down', {id, x, y, speed}
     pinch    {scale, angle, x, y}                   two fingers

   Helpers a world may switch on:

     input.stick(o)      a stick that appears under the thumb: .x .y (-1..1)
                         .mag .angle .on
     input.ball()        the screen as a trackball: .vx .vy, spinning on
                         after the thumb lifts
     input.path(o)       a line drawn with a finger, simplified as it goes
     input.pads(rects)   parts of the screen that are buttons (multi-touch)
     input.steer(o)      one-thumb left and right: .v (-1..1)

   A keyboard and a mouse work too (arrows or WASD swipe, space taps, Esc
   pauses), for the grown-up at a desk -- and for the tests, which play with
   input.fake.swipe('up') and friends. */
(function (global) {
  'use strict';
  var PK = global.PK;

  var TAP_TIME = 0.24, TAP_MOVE = 12, HOLD_TIME = 0.35, DOUBLE_TIME = 0.30, DOUBLE_MOVE = 40;

  function Touch(el) {
    PK.Emitter.call(this);
    this.el = el;
    this.real = null;
    this.fingers = {};
    this.count = 0;
    this.enabled = true;
    this.t = 0;
    this.swipeDist = 26;          // how far is clearly somewhere (px)
    this.swipeAngle = 0;          // lean the up/down sector wider (radians)
    this.lastTap = { t: -9, x: 0, y: 0 };
    this.tools = [];
    this.keys = {};
    this.zoneOf = null;
    this.bind();
  }
  Touch.prototype = Object.create(PK.Emitter.prototype);

  Touch.prototype.bind = function () {
    var self = this, el = this.el;
    el.style.touchAction = 'none';
    function at(e) {
      var r = el.getBoundingClientRect();
      return [e.clientX - r.left, e.clientY - r.top];
    }
    this.h = {
      down: function (e) {
        self.real = e.timeStamp / 1000;
        if (e.pointerType === 'mouse' && e.button !== 0) return;
        if (e.target !== el && e.target.closest && e.target.closest('[data-ui]')) return;   // a button's own touch
        var p = at(e);
        try { el.setPointerCapture(e.pointerId); } catch (x) { /* gone already */ }
        if (e.cancelable) e.preventDefault();
        self.down(e.pointerId, p[0], p[1]);
        self.real = null;
      },
      move: function (e) {
        if (!self.fingers[e.pointerId]) return;
        // the points between frames too: a fast curve stays a curve
        var list = e.getCoalescedEvents ? e.getCoalescedEvents() : null;
        if (list && list.length > 1) for (var i = 0; i < list.length; i++) { var q = at(list[i]); self.real = list[i].timeStamp / 1000; self.move(e.pointerId, q[0], q[1]); }
        else { var p = at(e); self.real = e.timeStamp / 1000; self.move(e.pointerId, p[0], p[1]); }
        self.real = null;
        if (e.cancelable) e.preventDefault();
      },
      up: function (e) { if (self.fingers[e.pointerId]) { var p = at(e); self.up(e.pointerId, p[0], p[1], e.type === 'pointercancel'); } },
      stop: function (e) { if (e.cancelable) e.preventDefault(); },
      key: function (e) { self.key(e, true); },
      keyup: function (e) { self.key(e, false); },
      blur: function () { self.letGo(); }
    };
    el.addEventListener('pointerdown', this.h.down);
    el.addEventListener('pointermove', this.h.move);
    el.addEventListener('pointerup', this.h.up);
    el.addEventListener('pointercancel', this.h.up);
    // iOS: no rubber band, no callout, no double-tap zoom while playing
    el.addEventListener('touchstart', this.h.stop, { passive: false });
    el.addEventListener('touchmove', this.h.stop, { passive: false });
    el.addEventListener('contextmenu', this.h.stop);
    el.addEventListener('gesturestart', this.h.stop);
    global.addEventListener('keydown', this.h.key);
    global.addEventListener('keyup', this.h.keyup);
    global.addEventListener('blur', this.h.blur);
  };

  // -------------------------------------------------------------- the fingers
  Touch.prototype.down = function (id, x, y) {
    if (!this.enabled) return;
    var f = this.fingers[id] = {
      id: id, x: x, y: y, x0: x, y0: y, sx: x, sy: y, t0: this.now(), moved: false, held: false, swiped: false, still: 0,
      trail: [[this.stamp(), x, y]], vx: 0, vy: 0, zone: this.zoneOf ? this.zoneOf(x, y) : null, owner: null
    };
    this.count++;
    for (var i = 0; i < this.tools.length; i++) if (this.tools[i].down && this.tools[i].down(f)) { f.owner = this.tools[i]; break; }
    this.emit('press', f);
    this.pinchStart();
  };

  Touch.prototype.move = function (id, x, y) {
    var f = this.fingers[id];
    if (!f) return;
    var dx = x - f.x, dy = y - f.y;
    if (!dx && !dy) return;
    f.x = x; f.y = y;
    var now = this.stamp();
    f.trail.push([now, x, y]);
    while (f.trail.length > 2 && now - f.trail[0][0] > 0.1) f.trail.shift();
    var a = f.trail[0], span = Math.max(0.008, now - a[0]);
    f.vx = (x - a[1]) / span; f.vy = (y - a[2]) / span;
    if (!f.moved && Math.hypot(x - f.x0, y - f.y0) > TAP_MOVE) f.moved = true;
    f.still = 0;
    if (f.owner && f.owner.move) f.owner.move(f, dx, dy);
    f.dx = dx; f.dy = dy; f.tx = x - f.x0; f.ty = y - f.y0;
    this.emit('drag', f);
    if (!f.owner || f.owner.swipes) this.trySwipe(f);
    this.pinchMove();
  };

  Touch.prototype.trySwipe = function (f) {
    var ax = f.x - f.sx, ay = f.y - f.sy, d = Math.hypot(ax, ay);
    // a quick finger needs less road: the direction is already plain
    var need = this.swipeDist * PK.clamp(1.25 - Math.hypot(f.vx, f.vy) / 2600, 0.7, 1.15);
    if (d < need) return;
    var lean = Math.tan(Math.PI / 4 - this.swipeAngle);
    var dir = Math.abs(ax) * lean > Math.abs(ay) ? (ax > 0 ? 'right' : 'left') : (ay > 0 ? 'down' : 'up');
    // still going the way it just went is the same swipe, unless it has gone a good deal further
    if (f.swiped === dir && d < this.swipeDist * 3.4) return;
    f.swiped = dir;
    f.sx = f.x; f.sy = f.y;
    this.emit('swipe', dir, { id: f.id, x: f.x, y: f.y, speed: Math.hypot(f.vx, f.vy) });
  };

  Touch.prototype.up = function (id, x, y, cancelled) {
    var f = this.fingers[id];
    if (!f) return;
    delete this.fingers[id];
    this.count--;
    f.x = x; f.y = y;
    f.time = this.now() - f.t0;
    // a finger that stopped before lifting did not throw
    if (f.still > 0.07) { f.vx = 0; f.vy = 0; }
    f.tx = x - f.x0; f.ty = y - f.y0;
    if (f.owner && f.owner.up) f.owner.up(f, cancelled);
    this.emit('release', f);
    if (cancelled) return;
    if (!f.moved && f.time < TAP_TIME && !f.swiped) {
      var l = this.lastTap, now = this.now();
      if (now - l.t < DOUBLE_TIME && Math.hypot(x - l.x, y - l.y) < DOUBLE_MOVE && this.emit('double', f)) { l.t = -9; return; }
      l.t = now; l.x = x; l.y = y;
      this.emit('tap', f);
    }
  };
  Touch.prototype.letGo = function () {
    for (var id in this.fingers) this.up(id, this.fingers[id].x, this.fingers[id].y, true);
    this.keys = {};
  };
  Touch.prototype.now = function () { return this.t; };
  /* when a point was touched: the event's own clock, finer than a frame */
  Touch.prototype.stamp = function () { return this.real === null ? this.t : this.real; };
  Touch.prototype.first = function () { for (var id in this.fingers) return this.fingers[id]; return null; };

  Touch.prototype.pinchStart = function () {
    var l = Object.keys(this.fingers);
    if (l.length !== 2) { this.pinch_ = null; return; }
    var a = this.fingers[l[0]], b = this.fingers[l[1]];
    this.pinch_ = { d: Math.max(20, Math.hypot(b.x - a.x, b.y - a.y)), a: Math.atan2(b.y - a.y, b.x - a.x) };
  };
  Touch.prototype.pinchMove = function () {
    var l = Object.keys(this.fingers);
    if (!this.pinch_ || l.length !== 2) return;
    var a = this.fingers[l[0]], b = this.fingers[l[1]];
    this.emit('pinch', { scale: Math.hypot(b.x - a.x, b.y - a.y) / this.pinch_.d, x: (a.x + b.x) / 2, y: (a.y + b.y) / 2,
                         angle: PK.wrapAngle(Math.atan2(b.y - a.y, b.x - a.x) - this.pinch_.a) });
  };

  /* once a frame, on the stage's own clock (real time, not slow motion) */
  Touch.prototype.update = function (dt) {
    this.t += dt;
    for (var id in this.fingers) {
      var f = this.fingers[id];
      f.still += dt;
      if (f.still > 0.07) { f.vx *= 0.5; f.vy *= 0.5; }
      if (!f.held && !f.moved && this.now() - f.t0 > HOLD_TIME) { f.held = true; this.emit('hold', f); }
    }
    for (var i = 0; i < this.tools.length; i++) if (this.tools[i].update) this.tools[i].update(dt);
  };

  // ----------------------------------------------------------------- the keys
  var DIRS = { ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down' };
  Touch.prototype.key = function (e, down) {
    if (!this.enabled || (e.target && /INPUT|TEXTAREA|SELECT/.test(e.target.tagName))) return;
    var d = DIRS[e.code];
    if (!d && e.code !== 'Space' && e.code !== 'Enter') return;
    if (e.code === 'Enter' && e.target && e.target.tagName === 'BUTTON') return;
    if (down && e.repeat) { e.preventDefault(); return; }
    if (d) this.keys[d] = down;
    if (d && down) this.emit('swipe', d, { id: 'key', x: this.el.clientWidth / 2, y: this.el.clientHeight / 2, speed: 900 });
    if (e.code === 'Space' || e.code === 'Enter') {
      if (e.target && e.target.tagName === 'BUTTON') return;
      var x = this.el.clientWidth / 2, y = this.el.clientHeight * 0.6;
      if (down) this.down('space', x, y); else if (this.fingers.space) this.up('space', this.fingers.space.x, this.fingers.space.y);
    }
    e.preventDefault();
  };

  // ================================================================= helpers
  Touch.prototype.add = function (tool) { this.tools.push(tool); return tool; };
  Touch.prototype.drop = function (tool) { this.tools = this.tools.filter(function (t) { return t !== tool; }); };

  /* The stick appears where the thumb lands and trails after it when it
     goes too far, so a change of mind is never a long way back.
       o.reach (px, 46), o.dead (0..1, 0.12), o.zone fn(x, y) -> bool */
  Touch.prototype.stick = function (o) {
    o = o || {};
    var self = this, reach = o.reach || 46, dead = o.dead === undefined ? 0.12 : o.dead;
    var s = {
      x: 0, y: 0, mag: 0, angle: 0, on: false, ox: 0, oy: 0, px: 0, py: 0, swipes: !!o.swipes,
      down: function (f) {
        if (s.on || (o.zone && !o.zone(f.x, f.y))) return false;
        s.on = true; s.ox = s.px = f.x; s.oy = s.py = f.y; s.f = f; return true;
      },
      move: function (f) {
        s.px = f.x; s.py = f.y;
        var dx = f.x - s.ox, dy = f.y - s.oy, d = Math.hypot(dx, dy);
        if (d > reach) { var k = (d - reach) / d; s.ox += dx * k; s.oy += dy * k; dx = f.x - s.ox; dy = f.y - s.oy; d = reach; }
        var m = d / reach;
        m = m < dead ? 0 : (m - dead) / (1 - dead);
        s.mag = m; s.x = d ? dx / d * m : 0; s.y = d ? dy / d * m : 0;
        if (m) s.angle = Math.atan2(dy, dx);
      },
      up: function () { s.on = false; s.x = s.y = s.mag = 0; },
      update: function () {
        if (s.on) return;
        var k = self.keys, x = (k.right ? 1 : 0) - (k.left ? 1 : 0), y = (k.down ? 1 : 0) - (k.up ? 1 : 0), l = Math.hypot(x, y);
        s.x = l ? x / l : 0; s.y = l ? y / l : 0; s.mag = l ? 1 : 0;
        if (l) s.angle = Math.atan2(y, x);
      }
    };
    return this.add(s);
  };

  /* The screen as a ball under the thumb: brush it and it turns with you,
     flick it and it spins on.  vx, vy are its speed in px a second; read
     them, do not wait for events.  ``push`` is what the thumb added since
     you last took it (.take()). */
  Touch.prototype.ball = function (o) {
    o = o || {};
    var self = this, drag = o.friction === undefined ? 1.6 : o.friction;
    var b = {
      vx: 0, vy: 0, on: 0, px: 0, py: 0, swipes: false,
      down: function (f) { if (o.zone && !o.zone(f.x, f.y)) return false; b.on++; return true; },
      move: function (f, dx, dy) { b.px += dx; b.py += dy; b.vx = f.vx; b.vy = f.vy; },
      up: function (f) { b.on = Math.max(0, b.on - 1); b.vx = f.vx; b.vy = f.vy; },
      take: function () { var r = [b.px, b.py]; b.px = b.py = 0; return r; },
      update: function (dt) {
        var k = self.keys, x = (k.right ? 1 : 0) - (k.left ? 1 : 0), y = (k.down ? 1 : 0) - (k.up ? 1 : 0);
        if (x || y) { b.vx = x * 520; b.vy = y * 520; b.px += b.vx * dt; b.py += b.vy * dt; return; }
        if (b.on) { var f = self.first(); if (f && f.still > 0.05) { b.vx *= 0.6; b.vy *= 0.6; } return; }
        var q = Math.exp(-drag * dt);
        b.px += b.vx * dt; b.py += b.vy * dt;
        b.vx *= q; b.vy *= q;
      }
    };
    return this.add(b);
  };

  /* One-thumb left and right: the thumb's place across the screen from where
     it landed.  .v is -1..1, .dx what it has moved since .take(). */
  Touch.prototype.steer = function (o) {
    o = o || {};
    var self = this, reach = o.reach || 90;
    var s = {
      v: 0, dx: 0, on: false, swipes: !!o.swipes, o: 0,
      down: function (f) { if (o.zone && !o.zone(f.x, f.y)) return false; s.on = true; s.o = f.x - (o.keep ? s.v * reach : 0); return true; },
      move: function (f, dx) {
        s.dx += dx;
        var d = f.x - s.o;
        if (Math.abs(d) > reach) { s.o = f.x - PK.sign(d) * reach; d = PK.sign(d) * reach; }
        s.v = d / reach;
      },
      up: function () { s.on = false; if (!o.keep) s.v = 0; },
      take: function () { var d = s.dx; s.dx = 0; return d; },
      update: function (dt) {
        var k = self.keys, x = (k.right ? 1 : 0) - (k.left ? 1 : 0);
        if (x) { s.v = PK.approach(s.v, x, 10, dt); s.dx += x * 300 * dt; s.key = true; } else if (s.key && !s.on) { s.v = o.keep ? s.v : 0; s.key = false; }
      }
    };
    return this.add(s);
  };

  /* A line drawn with one finger.  Emits 'path' {pts, done} as it grows and
     once more when it is finished; points closer than o.step (px) are
     skipped. */
  Touch.prototype.path = function (o) {
    o = o || {};
    var self = this, step = o.step || 7;
    var p = {
      pts: [], on: false, swipes: false,
      down: function (f) { if (p.on || (o.zone && !o.zone(f.x, f.y))) return false; p.on = true; p.pts = [[f.x, f.y]]; return true; },
      move: function (f) {
        var l = p.pts[p.pts.length - 1];
        if (Math.hypot(f.x - l[0], f.y - l[1]) < step) return;
        p.pts.push([f.x, f.y]);
        self.emit('path', { pts: p.pts, done: false, id: f.id });
      },
      up: function (f, cancelled) { p.on = false; self.emit('path', { pts: p.pts, done: true, cancelled: cancelled, id: f.id }); }
    };
    return this.add(p);
  };

  /* Pieces of the screen that are buttons, each answering its own finger the
     moment it lands: input.pads([{id, x, y, w, h}], {slide: true}).  Emits
     'pad' (id, true|false, finger); ``slide`` lets a finger cross from one
     to the next.  .down[id] says which are held. */
  Touch.prototype.pads = function (rects, o) {
    o = o || {};
    var self = this;
    var pads = {
      rects: rects, held: {}, swipes: !!o.swipes,
      find: function (x, y) {
        for (var i = 0; i < pads.rects.length; i++) {
          var r = pads.rects[i];
          if (x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h) return r;
        }
        return null;
      },
      down: function (f) {
        var r = pads.find(f.x, f.y);
        if (!r) return false;
        f.pad = r.id; pads.held[r.id] = (pads.held[r.id] || 0) + 1;
        self.emit('pad', r.id, true, f);
        return true;
      },
      move: function (f) {
        if (!o.slide) return;
        var r = pads.find(f.x, f.y);
        if (r && r.id !== f.pad) { pads.up(f); f.pad = r.id; pads.held[r.id] = (pads.held[r.id] || 0) + 1; self.emit('pad', r.id, true, f); }
      },
      up: function (f) { if (f.pad === undefined || f.pad === null) return; pads.held[f.pad] = Math.max(0, (pads.held[f.pad] || 1) - 1); self.emit('pad', f.pad, false, f); f.pad = null; }
    };
    return this.add(pads);
  };

  /* A press remembered for a moment, so a jump asked for just before the
     landing still happens:  buf.set('jump');  if (buf.take('jump')) ... */
  Touch.prototype.buffer = function (sec) {
    var self = this, at = {}, keep = sec || 0.16;
    return {
      set: function (k, v) { at[k] = [self.t, v === undefined ? true : v]; },
      take: function (k) { var h = at[k]; if (!h) return null; delete at[k]; return self.t - h[0] <= keep ? h[1] : null; },
      peek: function (k) { var h = at[k]; return h && self.t - h[0] <= keep ? h[1] : null; },
      clear: function () { at = {}; }
    };
  };

  /* between runs: no listeners, no tools, no fingers left over */
  Touch.prototype.reset = function () {
    this.letGo();
    this.on_ = {};
    this.tools = [];
    this.zoneOf = null;
    this.swipeDist = 26; this.swipeAngle = 0;
    this.lastTap.t = -9;
  };
  Touch.prototype.free = function () {
    var el = this.el, h = this.h;
    ['pointerdown', 'pointermove', 'pointerup', 'pointercancel', 'touchstart', 'touchmove', 'contextmenu', 'gesturestart'].forEach(function (n) {
      el.removeEventListener(n, { pointerdown: h.down, pointermove: h.move, pointerup: h.up, pointercancel: h.up, touchstart: h.stop, touchmove: h.stop, contextmenu: h.stop, gesturestart: h.stop }[n]);
    });
    global.removeEventListener('keydown', h.key);
    global.removeEventListener('keyup', h.keyup);
    global.removeEventListener('blur', h.blur);
  };

  /* What an autopilot (or a test) plays with: real fingers in every way that
     matters, going through the same code. */
  Object.defineProperty(Touch.prototype, 'fake', {
    get: function () {
      var self = this;
      if (this.fake_) return this.fake_;
      return (this.fake_ = {
        swipe: function (dir) { self.emit('swipe', dir, { id: 'auto', x: self.el.clientWidth / 2, y: self.el.clientHeight * 0.6, speed: 1200 }); },
        tap: function (x, y) { self.down('auto-tap', x === undefined ? self.el.clientWidth / 2 : x, y === undefined ? self.el.clientHeight / 2 : y); self.up('auto-tap', x === undefined ? self.el.clientWidth / 2 : x, y === undefined ? self.el.clientHeight / 2 : y); },
        down: function (x, y, id) { self.down(id || 'auto', x, y); },
        move: function (x, y, id) { if (self.fingers[id || 'auto']) self.move(id || 'auto', x, y); },
        up: function (id) { var f = self.fingers[id || 'auto']; if (f) self.up(id || 'auto', f.x, f.y); },
        isDown: function (id) { return !!self.fingers[id || 'auto']; }
      });
    }
  });

  PK.Touch = Touch;
})(typeof window !== 'undefined' ? window : globalThis);
