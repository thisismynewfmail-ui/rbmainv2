/* POCKET WORLDS -- the core: maths, chance, easing, colour, tweens, springs.

   The mobile worlds (static/js/pocket/) are the phone's own game worlds:
   short, touch-first games drawn with the platform's own renderer language
   -- studded plastic, the avatar rig, the same textures and shapes -- but on
   an engine of their own, because a phone game wants things the desktop Game
   View does not: scenery that folds and streams, sun shadows, a camera that
   punches, music that follows the play.

   Everything hangs off one global, PK:

     core.js     PK.clamp/lerp/ease/rng/color/v3, PK.Tweens, PK.Spring
     gfx.js      PK.Gfx       the renderer (groups, prefabs, shadows, camera)
     actors.js   PK.Puppet    avatars with joints; PK.crowd; PK.PetActor
     touch.js    PK.Touch     gestures, sticks, trackball, drawn paths
     sound.js    PK.Sound     the mixer, the sound effects and the band
     ui.js       PK.UI        the HUD: score, combo, call-outs, coach, cards
     kit.js      PK.Kit       props: trees, houses, furniture, vehicles...
     phys2d.js   PK.Phys2D    a small deterministic rigid body engine
     app.js      PK.App       the shell: title, map picker, runs, results

   A world is one script that calls PK.game(id, def), and its maps are
   scripts that call PK.map(world, id, def).  howto_readmes/pocket_worlds.txt
   walks through building one. */
(function (global) {
  'use strict';

  var PK = global.PK = global.PK || {};
  var TAU = Math.PI * 2;
  PK.TAU = TAU;
  PK.GAMES = PK.GAMES || {};
  PK.MAPS = PK.MAPS || {};

  /* A world, and one of its maps.  Order of loading does not matter: a map
     registered before its game simply waits for it. */
  PK.game = function (id, def) { def.id = id; PK.GAMES[id] = def; return def; };
  PK.map = function (world, id, def) {
    def.id = id;
    var set = PK.MAPS[world] = PK.MAPS[world] || {};
    set[id] = def;
    return def;
  };
  PK.mapOf = function (world, id) { return (PK.MAPS[world] || {})[id] || null; };

  // --------------------------------------------------------------- numbers
  PK.clamp = function (v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); };
  PK.clamp01 = function (v) { return v < 0 ? 0 : (v > 1 ? 1 : v); };
  PK.lerp = function (a, b, t) { return a + (b - a) * t; };
  PK.invlerp = function (a, b, v) { return a === b ? 0 : (v - a) / (b - a); };
  /* v from the range a..b onto c..d, held inside it */
  PK.remap = function (v, a, b, c, d) {
    var t = PK.clamp01(PK.invlerp(a, b, v));
    return c + (d - c) * t;
  };
  PK.smooth = function (t) { t = PK.clamp01(t); return t * t * (3 - 2 * t); };
  PK.smoothstep = function (a, b, v) { return PK.smooth(PK.invlerp(a, b, v)); };
  PK.mod = function (a, n) { return ((a % n) + n) % n; };
  PK.sign = function (v) { return v < 0 ? -1 : (v > 0 ? 1 : 0); };
  /* ease a value toward a target at ``rate`` per second, frame-rate free */
  PK.approach = function (v, target, rate, dt) { return v + (target - v) * (1 - Math.exp(-rate * dt)); };
  /* move a value toward a target by at most ``step`` */
  PK.toward = function (v, target, step) {
    return v < target ? Math.min(target, v + step) : Math.max(target, v - step);
  };
  PK.wrapAngle = function (a) {
    a = (a + Math.PI) % TAU;
    if (a < 0) a += TAU;
    return a - Math.PI;
  };
  PK.approachAngle = function (v, target, rate, dt) {
    return v + PK.wrapAngle(target - v) * (1 - Math.exp(-rate * dt));
  };
  PK.dist2 = function (ax, ay, bx, by) { var dx = bx - ax, dy = by - ay; return Math.sqrt(dx * dx + dy * dy); };
  PK.comma = function (n) { return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ','); };
  PK.clock = function (s) {
    s = Math.max(0, Math.ceil(s));
    return Math.floor(s / 60) + ':' + (s % 60 < 10 ? '0' : '') + (s % 60);
  };

  // --------------------------------------------------------------- vectors
  PK.v3 = {
    add: function (a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; },
    sub: function (a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; },
    scale: function (a, k) { return [a[0] * k, a[1] * k, a[2] * k]; },
    mad: function (a, b, k) { return [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k]; },
    dot: function (a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; },
    cross: function (a, b) {
      return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    },
    len: function (a) { return Math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]); },
    dist: function (a, b) { return Math.sqrt((a[0] - b[0]) * (a[0] - b[0]) + (a[1] - b[1]) * (a[1] - b[1]) + (a[2] - b[2]) * (a[2] - b[2])); },
    norm: function (a) {
      var l = Math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]) || 1;
      return [a[0] / l, a[1] / l, a[2] / l];
    },
    lerp: function (a, b, t) {
      return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
    },
    approach: function (a, b, rate, dt) { return PK.v3.lerp(a, b, 1 - Math.exp(-rate * dt)); }
  };

  /* 3x4 affine transforms, row-major [r00 r01 r02 tx  r10 r11 r12 ty  r20 r21
     r22 tz].  Rotations compose the renderer's way, yaw then pitch then roll
     (R = Ry Rx Rz), so a turn written for a part means the same here. */
  var X = PK.xf = {
    identity: function () { return [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]; },
    make: function (x, y, z, rx, ry, rz, sx, sy, sz) {
      rx = rx || 0; ry = ry || 0; rz = rz || 0;
      if (sx === undefined) sx = 1;
      if (sy === undefined) sy = sx;
      if (sz === undefined) sz = sx;
      var cx = Math.cos(rx), snx = Math.sin(rx), cy = Math.cos(ry), sny = Math.sin(ry);
      var cz = Math.cos(rz), snz = Math.sin(rz);
      return [
        (cy * cz + sny * snx * snz) * sx, (-cy * snz + sny * snx * cz) * sy, sny * cx * sz, x || 0,
        cx * snz * sx, cx * cz * sy, -snx * sz, y || 0,
        (-sny * cz + cy * snx * snz) * sx, (sny * snz + cy * snx * cz) * sy, cy * cx * sz, z || 0
      ];
    },
    mul: function (a, b, out) {
      out = out || new Array(12);
      var a0 = a[0], a1 = a[1], a2 = a[2], a3 = a[3], a4 = a[4], a5 = a[5], a6 = a[6], a7 = a[7];
      var a8 = a[8], a9 = a[9], a10 = a[10], a11 = a[11];
      var b0 = b[0], b1 = b[1], b2 = b[2], b3 = b[3], b4 = b[4], b5 = b[5], b6 = b[6], b7 = b[7];
      var b8 = b[8], b9 = b[9], b10 = b[10], b11 = b[11];
      out[0] = a0 * b0 + a1 * b4 + a2 * b8; out[1] = a0 * b1 + a1 * b5 + a2 * b9;
      out[2] = a0 * b2 + a1 * b6 + a2 * b10; out[3] = a0 * b3 + a1 * b7 + a2 * b11 + a3;
      out[4] = a4 * b0 + a5 * b4 + a6 * b8; out[5] = a4 * b1 + a5 * b5 + a6 * b9;
      out[6] = a4 * b2 + a5 * b6 + a6 * b10; out[7] = a4 * b3 + a5 * b7 + a6 * b11 + a7;
      out[8] = a8 * b0 + a9 * b4 + a10 * b8; out[9] = a8 * b1 + a9 * b5 + a10 * b9;
      out[10] = a8 * b2 + a9 * b6 + a10 * b10; out[11] = a8 * b3 + a9 * b7 + a10 * b11 + a11;
      return out;
    },
    point: function (m, x, y, z) {
      return [m[0] * x + m[1] * y + m[2] * z + m[3], m[4] * x + m[5] * y + m[6] * z + m[7],
              m[8] * x + m[9] * y + m[10] * z + m[11]];
    },
    dir: function (m, x, y, z) {
      return [m[0] * x + m[1] * y + m[2] * z, m[4] * x + m[5] * y + m[6] * z,
              m[8] * x + m[9] * y + m[10] * z];
    },
    /* a turn by ``angle`` about any axis, through the origin */
    axis: function (ax, ay, az, angle) {
      var l = Math.sqrt(ax * ax + ay * ay + az * az) || 1;
      ax /= l; ay /= l; az /= l;
      var c = Math.cos(angle), s = Math.sin(angle), t = 1 - c;
      return [t * ax * ax + c, t * ax * ay - s * az, t * ax * az + s * ay, 0,
              t * ax * ay + s * az, t * ay * ay + c, t * ay * az - s * ax, 0,
              t * ax * az - s * ay, t * ay * az + s * ax, t * az * az + c, 0];
    },
    /* undo a turn-and-move (no scale) */
    invertRigid: function (m) {
      return [m[0], m[4], m[8], -(m[0] * m[3] + m[4] * m[7] + m[8] * m[11]),
              m[1], m[5], m[9], -(m[1] * m[3] + m[5] * m[7] + m[9] * m[11]),
              m[2], m[6], m[10], -(m[2] * m[3] + m[6] * m[7] + m[10] * m[11])];
    },
    /* the (rx, ry, rz) a part would say for this transform's turn */
    euler: function (m) {
      var sx = Math.hypot(m[0], m[4], m[8]) || 1, sy = Math.hypot(m[1], m[5], m[9]) || 1, sz = Math.hypot(m[2], m[6], m[10]) || 1;
      var s = PK.clamp(-m[6] / sz, -1, 1), rx = Math.asin(s);
      if (Math.abs(Math.cos(rx)) < 1e-5) return [rx, Math.atan2(-m[8] / sx, m[0] / sx), 0];
      return [rx, Math.atan2(m[2] / sz, m[10] / sz), Math.atan2(m[4] / sx, m[5] / sy)];
    }
  };
  void X;

  // ---------------------------------------------------------------- chance
  /* A seeded stream: the same seed is the same map, the same run, the same
     ghost, on every phone.  ``r()`` is 0..1; the rest are conveniences. */
  PK.hash = function (text) {
    var h = 2166136261;
    text = String(text);
    for (var i = 0; i < text.length; i++) { h ^= text.charCodeAt(i); h = Math.imul(h, 16777619); }
    h ^= h >>> 13; h = Math.imul(h, 0x5bd1e995); h ^= h >>> 15;
    return h >>> 0;
  };
  PK.rng = function (seed) {
    var s = (typeof seed === 'number' ? seed >>> 0 : PK.hash(seed === undefined ? 1 : seed)) || 1;
    function r() {
      s = (s + 0x6D2B79F5) >>> 0;
      var t = s;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    }
    r.range = function (a, b) { return a + (b - a) * r(); };
    r.int = function (a, b) { return a + Math.floor(r() * (b - a + 1)); };      // both ends included
    r.pick = function (list) { return list[Math.floor(r() * list.length) % list.length]; };
    r.chance = function (p) { return r() < p; };
    r.sign = function () { return r() < 0.5 ? -1 : 1; };
    r.gauss = function () { return (r() + r() + r() + r() - 2) / 1.15; };        // about -1..1, mostly near 0
    r.shuffle = function (list) {
      list = list.slice();
      for (var i = list.length - 1; i > 0; i--) {
        var j = Math.floor(r() * (i + 1)), t = list[i];
        list[i] = list[j]; list[j] = t;
      }
      return list;
    };
    /* pick by weight: [[value, weight], ...] */
    r.weighted = function (pairs) {
      var total = 0, i;
      for (i = 0; i < pairs.length; i++) total += pairs[i][1];
      var at = r() * total;
      for (i = 0; i < pairs.length; i++) { at -= pairs[i][1]; if (at <= 0) return pairs[i][0]; }
      return pairs[pairs.length - 1][0];
    };
    /* a stream of its own, so adding a flower never moves a wall */
    r.fork = function (name) { return PK.rng((PK.hash(name) ^ Math.floor(r() * 4294967295)) >>> 0); };
    return r;
  };
  /* smooth noise, -1..1: the same everywhere for the same seed */
  function hash1(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  PK.hash1 = hash1;
  PK.noise = function (x, seed) {
    var i = Math.floor(x), f = x - i, s = (seed || 0) * 57.31;
    f = f * f * (3 - 2 * f);
    return (hash1(i + s) * (1 - f) + hash1(i + 1 + s) * f) * 2 - 1;
  };
  PK.noise2 = function (x, y, seed) {
    var ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy, s = (seed || 0) * 57.31;
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
    function h(a, b) { return hash1(a * 1.31 + b * 157.7 + s); }
    var a = h(ix, iy), b = h(ix + 1, iy), c = h(ix, iy + 1), d = h(ix + 1, iy + 1);
    return ((a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy) * 2 - 1;
  };

  // ---------------------------------------------------------------- easing
  var E = PK.ease = {
    linear: function (t) { return t; },
    inQuad: function (t) { return t * t; },
    outQuad: function (t) { return t * (2 - t); },
    inOutQuad: function (t) { return t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t; },
    inCubic: function (t) { return t * t * t; },
    outCubic: function (t) { return 1 - Math.pow(1 - t, 3); },
    inOutCubic: function (t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; },
    outQuart: function (t) { return 1 - Math.pow(1 - t, 4); },
    outExpo: function (t) { return t >= 1 ? 1 : 1 - Math.pow(2, -10 * t); },
    inExpo: function (t) { return t <= 0 ? 0 : Math.pow(2, 10 * t - 10); },
    inOutSine: function (t) { return -(Math.cos(Math.PI * t) - 1) / 2; },
    outSine: function (t) { return Math.sin(t * Math.PI / 2); },
    inSine: function (t) { return 1 - Math.cos(t * Math.PI / 2); },
    outBack: function (t) { var c = 1.70158; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); },
    inBack: function (t) { var c = 1.70158; return (c + 1) * t * t * t - c * t * t; },
    /* a bigger overshoot, for things that pop */
    pop: function (t) { var c = 2.6; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); },
    outElastic: function (t) {
      if (t <= 0) return 0;
      if (t >= 1) return 1;
      return Math.pow(2, -10 * t) * Math.sin((t * 10 - 0.75) * (TAU / 3)) + 1;
    },
    outBounce: function (t) {
      var n = 7.5625, d = 2.75;
      if (t < 1 / d) return n * t * t;
      if (t < 2 / d) { t -= 1.5 / d; return n * t * t + 0.75; }
      if (t < 2.5 / d) { t -= 2.25 / d; return n * t * t + 0.9375; }
      t -= 2.625 / d; return n * t * t + 0.984375;
    },
    inBounce: function (t) { return 1 - E.outBounce(1 - t); },
    /* up and back: 0 at both ends, 1 in the middle */
    bump: function (t) { return Math.sin(PK.clamp01(t) * Math.PI); }
  };

  // ---------------------------------------------------------------- colour
  var rgbCache = {};
  function parse(h) {
    h = String(h || '#888888').replace('#', '');
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    var n = parseInt(h, 16) || 0;
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }
  function fmt(c) {
    var v = (1 << 24) | (PK.clamp(Math.round(c[0]), 0, 255) << 16) | (PK.clamp(Math.round(c[1]), 0, 255) << 8) |
      PK.clamp(Math.round(c[2]), 0, 255);
    return '#' + v.toString(16).slice(1);
  }
  PK.color = {
    /* '#rrggbb' -> [r, g, b] in 0..1 (cached: do not write to it) */
    rgb: function (h) {
      var hit = rgbCache[h];
      if (hit) return hit;
      var c = parse(h);
      return (rgbCache[h] = [c[0] / 255, c[1] / 255, c[2] / 255]);
    },
    hex: function (rgb01) { return fmt([rgb01[0] * 255, rgb01[1] * 255, rgb01[2] * 255]); },
    /* lighter (k > 0) or darker (k < 0) */
    shade: function (h, k) {
      var c = parse(h), to = k >= 0 ? 255 : 0, a = Math.abs(k);
      return fmt([c[0] + (to - c[0]) * a, c[1] + (to - c[1]) * a, c[2] + (to - c[2]) * a]);
    },
    mix: function (a, b, t) {
      var x = parse(a), y = parse(b);
      return fmt([x[0] + (y[0] - x[0]) * t, x[1] + (y[1] - x[1]) * t, x[2] + (y[2] - x[2]) * t]);
    },
    /* hue 0..1, saturation 0..1, lightness 0..1 */
    hsl: function (h, s, l) {
      h = PK.mod(h, 1);
      function f(n) {
        var k = (n + h * 12) % 12, a = s * Math.min(l, 1 - l);
        return l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1));
      }
      return fmt([f(0) * 255, f(8) * 255, f(4) * 255]);
    },
    luma: function (h) { var c = parse(h); return (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) / 255; },
    /* a list of colours sampled at t in 0..1 */
    ramp: function (list, t) {
      t = PK.clamp01(t) * (list.length - 1);
      var i = Math.min(list.length - 2, Math.floor(t));
      return list.length === 1 ? list[0] : PK.color.mix(list[i], list[i + 1], t - i);
    }
  };

  // --------------------------------------------------------------- springs
  /* A damped spring: set .target (or .kick() it) and read .v.  ``freq`` is
     how many times a second it would swing, ``damp`` 1 settles without
     overshoot, 0.4 wobbles.  Good for squash, meters, cameras, anything
     that should feel physical. */
  PK.Spring = function (value, freq, damp) {
    this.v = value || 0; this.target = this.v; this.vel = 0;
    this.w = TAU * (freq || 3); this.d = damp === undefined ? 0.5 : damp;
  };
  PK.Spring.prototype.update = function (dt) {
    var n = Math.max(1, Math.ceil(dt / 0.008)), h = dt / n;
    for (var i = 0; i < n; i++) {
      this.vel += (-(this.v - this.target) * this.w * this.w - 2 * this.d * this.w * this.vel) * h;
      this.v += this.vel * h;
    }
    return this.v;
  };
  PK.Spring.prototype.kick = function (impulse) { this.vel += impulse; return this; };
  PK.Spring.prototype.set = function (v) { this.v = this.target = v; this.vel = 0; return this; };

  // ---------------------------------------------------------------- tweens
  /* A clockwork of its own for one stage, so pausing, slow motion and the
     tests all move it together and nothing runs on after a run ends.

       tw.to(obj, {x: 5, 'pos.1': 2}, 0.4, 'outBack', {delay, loop, yoyo, done, step})
       tw.after(0.5, fn)      tw.every(1, fn)      tw.run(0.8, function (k) {}, 'outCubic')
     Each returns a handle with .stop(). */
  PK.Tweens = function () { this.list = []; };
  function getPath(o, path) { for (var i = 0; i < path.length; i++) o = o[path[i]]; return o; }
  function setPath(o, path, v) { for (var i = 0; i < path.length - 1; i++) o = o[path[i]]; o[path[i]] = v; }
  PK.Tweens.prototype.to = function (obj, props, dur, ease, opts) {
    opts = opts || {};
    var fields = Object.keys(props).map(function (k) { return { path: k.split('.'), to: props[k], from: null }; });
    var self = this;
    var t = {
      t: -(opts.delay || 0), dur: Math.max(1e-4, dur || 0.3),
      ease: typeof ease === 'function' ? ease : (E[ease] || E.outCubic),
      loop: !!opts.loop, yoyo: !!opts.yoyo, dir: 1, dead: false,
      stop: function () { t.dead = true; },
      step: function (dt) {
        t.t += dt;
        if (t.t < 0) return;
        if (fields[0] && fields[0].from === null) fields.forEach(function (f) { f.from = getPath(obj, f.path); });
        var k = PK.clamp01(t.t / t.dur), e = t.ease(t.dir > 0 ? k : 1 - k);
        for (var i = 0; i < fields.length; i++) setPath(obj, fields[i].path, fields[i].from + (fields[i].to - fields[i].from) * e);
        if (opts.step) opts.step(e, k);
        if (t.t >= t.dur) {
          if (t.loop || (t.yoyo && t.dir > 0)) {
            if (t.yoyo) t.dir = -t.dir;
            t.t -= t.dur;
          } else {
            t.dead = true;
            if (opts.done) opts.done();
          }
        }
      }
    };
    self.list.push(t);
    return t;
  };
  PK.Tweens.prototype.run = function (dur, fn, ease, done, delay) {
    return this.to({ k: 0 }, { k: 1 }, dur, ease || 'linear', { step: fn, done: done, delay: delay });
  };
  PK.Tweens.prototype.after = function (sec, fn) {
    var t = { t: sec, dead: false, stop: function () { t.dead = true; },
              step: function (dt) { t.t -= dt; if (t.t <= 0) { t.dead = true; fn(); } } };
    this.list.push(t);
    return t;
  };
  PK.Tweens.prototype.every = function (sec, fn, first) {
    var t = { t: first === undefined ? sec : first, dead: false, stop: function () { t.dead = true; },
              step: function (dt) { t.t -= dt; while (t.t <= 0 && !t.dead) { t.t += Math.max(0.001, sec); fn(); } } };
    this.list.push(t);
    return t;
  };
  PK.Tweens.prototype.update = function (dt) {
    var list = this.list, n = list.length, i;
    for (i = 0; i < n; i++) if (!list[i].dead) list[i].step(dt);
    var keep = 0;
    for (i = 0; i < list.length; i++) if (!list[i].dead) list[keep++] = list[i];
    list.length = keep;
  };
  PK.Tweens.prototype.clear = function () {
    this.list.forEach(function (t) { t.dead = true; });
    this.list.length = 0;
  };

  // ---------------------------------------------------------------- events
  PK.Emitter = function () { this.on_ = {}; };
  PK.Emitter.prototype.on = function (name, fn) {
    (this.on_[name] = this.on_[name] || []).push(fn);
    var self = this;
    return function () { self.off(name, fn); };
  };
  PK.Emitter.prototype.off = function (name, fn) {
    var l = this.on_[name];
    if (l) this.on_[name] = fn ? l.filter(function (f) { return f !== fn; }) : [];
  };
  PK.Emitter.prototype.emit = function (name, a, b, c) {
    var l = this.on_[name];
    if (!l) return false;
    l = l.slice();
    var used = false;
    for (var i = 0; i < l.length; i++) if (l[i](a, b, c) !== false) used = true;
    return used;
  };

  // ----------------------------------------------------------- the phone
  var mm = function (q) { return !!(global.matchMedia && global.matchMedia(q).matches); };
  PK.device = {
    calm: function () { return mm('(prefers-reduced-motion: reduce)'); },
    /* a buzz, where the phone has one (and the player wants it) */
    haptics: true,
    buzz: function (pattern) {
      if (!PK.device.haptics || PK.device.muteHaptics || PK.device.idle || !global.navigator || !navigator.vibrate) return;
      try { navigator.vibrate(pattern); } catch (e) { /* not allowed yet */ }
    }
  };
})(typeof window !== 'undefined' ? window : globalThis);
