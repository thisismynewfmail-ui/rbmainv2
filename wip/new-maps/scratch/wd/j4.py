edits = [
('''/* Whodunit's twists that are more than the lights going out -- the client's
   half of each (the rules are in app/game/worlds/whodunit.py, ``_tw_<kind>_*``).

   Each registers with the plugin (whodunit.js):

     WdTwists.register(kind, function (api) { return {
       text: {warn, warnSub, on, onSub, off, colour, chip, warnSound, onSound, offSound},
       map(map), reset(), warn(msg), start(msg), end(msg), message(msg),
       snapshot(ax), step(dt, time) -> {dark, fog, fogColor, fogFar, ambient, veil, veilAlpha},
       draw(renderer, dt, time), nameTag(player), avatarParts(player, parts, self),
       disguised(player), moveScale(), jolt()
     }; });

   ``api`` is the plugin's: arena, client, extra(), centre(), local(p), play(name,
   at, vol), now(), rgb(hex), hash(n), esc(text), drawParts(...), playerPos(id),
   nameOf(id), inPlay(), eye(), role(), ax(), rigs(). */
(function (global) {
  'use strict';
  var WdTwists = global.WdTwists = global.WdTwists || {
    kinds: {},
    register: function (kind, factory) { this.kinds[kind] = factory; }
  };
  var GA = global.GameAudio;

  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }
''',
'''/* Whodunit's twists that are more than the lights going out -- the client's
   half of each.  The rules of the first twelve are in app/game/worlds/
   whodunit.py (``_tw_<kind>_*``); a place built since brings both halves in
   files of its own: app/game/worlds/area_rules/whodunit/<place>.py (a
   whodunit_twists.Twist) and static/js/worlds/whodunit/<place>.js.

   Each registers with the plugin (whodunit.js), every hook optional:

     WdTwists.register(kind, function (api) { return {
       text: {warn, warnSub, on, onSub, off, colour, chip, warnSound, onSound, offSound},
       map(map), reset(), warn(msg), start(msg), end(msg),
       message(msg)          what the rules say(): msg.what, and its data
       data(tw)              the rules' snapshot(), every tick (null: nothing)
       state(tw, wd)         the rules' hud(), when the state comes
       me(mine)              the rules' me(player), when it changes
       snapshot(ax)          the whole of a snapshot's extras
       step(dt, time) -> {dark, fog, fogColor, fogFar, ambient, veil, veilAlpha}
       draw(renderer, dt, time)
       hud(tw, wd) -> html   more on the panel's line
       prompt() -> html      the line over the hotbar, before the usual ones
       nameTag(player) -> {hide} | {colour, sub, name}
       avatarParts(player, parts, self) -> parts
       hidden(player) -> bool, disguised(player) -> bool (no hat's effects)
       faces(map)            who is taken for whom has changed
       moved(msg) -> bool    somebody was put elsewhere at once: {id, a, b, fx};
                             true if you drew it going
       body(renderer, b) -> bool   a body on the floor {id, p, yaw, name, tw};
                             true if you drew all of it
       solids: {key or group: way}  how a switchable solid is seen to come and
                             go (below); solid(renderer, s, dt) -> bool draws
                             one itself: {key, group, parts, boxes, on, k, since}
       moveScale(), jolt() -> [dx, dy, dz, dyaw]
     }; });

   ``api`` is the plugin's: arena, client, extra(), centre(), local(p), play(name,
   at, vol), now(), rgb(hex), hash(n), esc(text), drawParts(...), playerPos(id),
   nameOf(id), inPlay(), eye(), role(), ax(), rigs(), tw() / hudState() / me()
   (the rules' own snapshot, hud and me as they last came), on(), coming(),
   left(), dark(), solid(key) (how far shut, 0..1), lookOf(id) -- and what
   WdTwists.kit below adds:

     people()                 everybody in play: [{id, p, yaw, anim, me, name}]
     burst(at, o)             bits flying: {n, colours, speed, up, life, size,
                              grow, gravity, kind, m, a, spin, spread}
     puff(at, o)              a puff of smoke
     ring(at, o)              a ring opening on the floor: {from, to, life,
                              colour, a, w}
     movers()                 things the rules move, eased between snapshots:
                              sync(rows) rows of [id, x, y, z, yaw, moving,
                              ...more], step(dt), each(fn), get(id); each is
                              {id, p, yaw, moving, speed, walked, more, born}
     doubles()                people who are not there, drawn exactly like the
                              guests they look like: sync(rows) rows of [id,
                              whose, x, y, z, yaw, moving], draw(renderer, dt,
                              time), each(fn)
     pen(renderer)            a Rigs.Pen, for WdRig.person and the rest
     tint(parts, hex, k)      a body's parts, coloured k of the way to hex
     powder(player, parts, hex, k)  the same in patches, as if thrown at them
     footfalls(dt, fn)        fn({id, p, me, run}) for every step anybody takes
     mix(hex, hex, k), eased(k)

   A solid's ``way``: {move, secs, ...} --
     rise   grows up out of the floor     fall   comes down from above
     slide  from the side: {dir: 'x+'...}  swing  on a hinge: {hinge: 'x-'..., turn}
     flap   a trapdoor's two leaves: {axis: 'x' | 'z'}   fade   fades in */
(function (global) {
  'use strict';
  var WdTwists = global.WdTwists = global.WdTwists || {
    kinds: {},
    register: function (kind, factory) { this.kinds[kind] = factory; }
  };
  var GA = global.GameAudio;

  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }

  // ============================================================= the kit
  /* What every place's twist can use: added to the ``api`` it is given. */
  WdTwists.kit = function (api) {
    var client = api.client, now = api.now;
    var bits = [], rings = [], mixed = {}, treads = {};

    function eased(k) { return k * k * (3 - 2 * k); }
    function wrap(a) { return Math.atan2(Math.sin(a), Math.cos(a)); }
    function mix(a, b, k) {
      k = Math.round(Math.max(0, Math.min(1, k)) * 20) / 20;
      var key = a + b + k;
      if (mixed[key]) return mixed[key];
      var x = api.rgb(a || '#ffffff'), y = api.rgb(b), out = '#';
      for (var i = 0; i < 3; i++) {
        out += ('0' + Math.round((x[i] + (y[i] - x[i]) * k) * 255).toString(16)).slice(-2);
      }
      mixed[key] = out;
      return out;
    }
    api.eased = eased;
    api.mix = mix;

    // ---------------------------------------------------------- everybody
    api.people = function () {
      var out = [], me = client.local;
      if (client.myId && me && me.alive !== false && !api.arena.me.out) {
        out.push({ id: client.myId, p: me.pos, yaw: me.yaw || 0, anim: me.anim, me: true,
                   name: api.nameOf(client.myId) });
      }
      Object.keys(client.players || {}).forEach(function (id) {
        var pl = client.players[id];
        if (pl && pl.pos && pl.alive !== false && pl.id !== client.myId) {
          out.push({ id: pl.id, p: pl.pos, yaw: pl.yaw || 0, anim: pl.anim, me: false, name: pl.name });
        }
      });
      return out;
    };
    /* Every step anybody takes (call it from ``step``). */
    api.footfalls = function (dt, fn) {
      var seen = {};
      api.people().forEach(function (w) {
        seen[w.id] = true;
        var t = treads[w.id];
        if (!t) { treads[w.id] = { p: w.p.slice(), d: 0 }; return; }
        var d = Math.hypot(w.p[0] - t.p[0], w.p[2] - t.p[2]);
        t.p = w.p.slice();
        // (put somewhere else, not walked there; or in the air)
        if (d > 6 || w.anim === 'jump' || w.anim === 'fall') return;
        var run = w.anim === 'run';
        t.d += d;
        if (t.d < (run ? 7.5 : 4.5)) return;
        t.d = 0;
        fn({ id: w.id, p: w.p.slice(), me: w.me, run: run });
      });
      Object.keys(treads).forEach(function (id) { if (!seen[id]) delete treads[id]; });
    };

    // --------------------------------------------------- bits, puffs, rings
    api.burst = function (at, o) {
      o = o || {};
      var n = o.n || 14, cols = o.colours || ['#f4f4f4'], speed = o.speed === undefined ? 9 : o.speed;
      for (var i = 0; i < n && bits.length < 420; i++) {
        var a = Math.random() * Math.PI * 2, out = speed * (0.35 + Math.random() * 0.65);
        var s = (o.size || 0.4) * (0.6 + Math.random() * 0.8), r = o.spread || 0.5;
        bits.push({
          p: [at[0] + (Math.random() - 0.5) * r * 2, at[1] + (Math.random() - 0.5) * r * 2,
              at[2] + (Math.random() - 0.5) * r * 2],
          v: [Math.cos(a) * out, (o.up === undefined ? 6 : o.up) * (0.4 + Math.random() * 0.8), Math.sin(a) * out],
          life: (o.life || 1.1) * (0.7 + Math.random() * 0.6), age: 0, s: s, grow: o.grow || 0,
          g: o.gravity === undefined ? 26 : o.gravity, drag: o.drag || 0,
          c: api.rgb(cols[(Math.random() * cols.length) | 0]), kind: o.kind || 'box',
          m: { metal: 1, neon: 2, glass: 3 }[o.m] || 0, a: o.a === undefined ? 1 : o.a,
          flat: o.flat || 0, floor: at[1] - (o.floor === undefined ? 3 : o.floor),
          r: [Math.random() * 6, Math.random() * 6], w: (o.spin === undefined ? 8 : o.spin) * (Math.random() - 0.5)
        });
      }
    };
    api.puff = function (at, o) {
      o = o || {};
      api.burst(at, { n: o.n || 16, colours: o.colours || ['#e8e8ee', '#c8c8d2', '#a8a8b4'], speed: o.speed || 5,
                      up: o.up === undefined ? 2.4 : o.up, life: o.life || 1.0, size: o.size || 1.5, grow: 1.8,
                      gravity: -1.5, drag: 2.2, kind: 'sph', a: o.a || 0.6, spread: o.spread || 1.4, spin: 0 });
    };
    api.ring = function (at, o) {
      o = o || {};
      if (rings.length > 90) rings.shift();
      rings.push({ p: at.slice(), from: o.from || 0.8, to: o.to || 9, life: o.life || 0.9, age: 0,
                   c: api.rgb(o.colour || '#ffe8a8'), a: o.a === undefined ? 0.7 : o.a, w: o.w || 0.5 });
    };
    /* (the plugin calls this every frame) */
    api.drawBits = function (renderer, dt) {
      var i, b, k;
      for (i = bits.length - 1; i >= 0; i--) {
        b = bits[i];
        b.age += dt;
        if (b.age >= b.life) { bits.splice(i, 1); continue; }
        b.v[1] -= b.g * dt;
        var slow = Math.max(0, 1 - b.drag * dt);
        b.v[0] *= slow; b.v[2] *= slow;
        for (var j = 0; j < 3; j++) b.p[j] += b.v[j] * dt;
        if (b.g > 0 && b.p[1] < b.floor + 0.05) { b.p[1] = b.floor + 0.05; b.v = [b.v[0] * 0.4, 0, b.v[2] * 0.4]; b.w *= 0.3; }
        k = b.age / b.life;
        var s = Math.max(0.02, b.s + b.grow * b.age), a = b.a * (k > 0.6 ? 1 - (k - 0.6) / 0.4 : 1);
        renderer.pushRaw(b.kind, b.p[0], b.p[1], b.p[2], b.r[0] + b.w * b.age, b.r[1] + b.w * b.age, 0,
                         s, b.flat ? b.flat : s, s, b.c, Math.min(0.998, a), 0, b.m, 0, null);
      }
      for (i = rings.length - 1; i >= 0; i--) {
        b = rings[i];
        b.age += dt;
        if (b.age >= b.life) { rings.splice(i, 1); continue; }
        k = b.age / b.life;
        // (the mesh's ring runs at 0.4 of its box, a tenth thick)
        var d = (b.from + (b.to - b.from) * (1 - (1 - k) * (1 - k))) * 2.5;
        renderer.pushRaw('torus', b.p[0], b.p[1] + 0.12, b.p[2], 0, 0, 0, d, b.w, d, b.c, b.a * (1 - k), 0, 2, 0, null);
      }
    };
    api.clear = function () { bits.length = 0; rings.length = 0; treads = {}; };

    // ------------------------------------------------- things that move
    api.movers = function () {
      var all = {};
      return {
        all: all,
        sync: function (rows) {
          var here = {};
          (rows || []).forEach(function (r) {
            var m = all[r[0]], to = [r[1], r[2], r[3]];
            if (!m) {
              m = all[r[0]] = { id: r[0], p: to.slice(), yaw: r[4] || 0, walked: 0, speed: 0, born: now() };
            } else if (Math.hypot(to[0] - m.p[0], to[1] - m.p[1], to[2] - m.p[2]) > 14) {
              m.p = to.slice();              // put there, not walked
              m.yaw = r[4] || 0;
            }
            m.to = to; m.toYaw = r[4] || 0; m.moving = !!r[5]; m.more = r.slice(6);
            here[r[0]] = true;
          });
          Object.keys(all).forEach(function (id) {
            if (here[id]) return;
            var m = all[id];
            delete all[id];
            if (this.gone) this.gone(m);
          }, this);
        },
        step: function (dt) {
          var k = Math.min(1, dt * 14);
          Object.keys(all).forEach(function (id) {
            var m = all[id], x = m.p[0], z = m.p[2];
            for (var i = 0; i < 3; i++) m.p[i] += (m.to[i] - m.p[i]) * k;
            m.yaw += wrap(m.toYaw - m.yaw) * Math.min(1, dt * 12);
            var d = Math.hypot(m.p[0] - x, m.p[2] - z);
            m.walked += d;
            m.speed += ((dt > 0 ? d / dt : 0) - m.speed) * Math.min(1, dt * 8);
          });
        },
        each: function (fn) { Object.keys(all).forEach(function (id) { fn(all[id]); }); },
        get: function (id) { return all[id] || null; }
      };
    };
    /* Doubles: each drawn the way client.js draws a guest -- the avatar, what
       is in the hand, the shadow, the name -- of whoever it looks like. */
    api.doubles = function () {
      var track = api.movers();
      track.gone = function (m) { client.renderer.dropTag('dbl' + m.id); };
      return {
        sync: function (rows) {
          track.sync((rows || []).map(function (r) { return [r[0], r[2], r[3], r[4], r[5], r[6], r[1]]; }));
        },
        each: track.each, get: track.get,
        draw: function (renderer, dt, time) {
          track.step(dt);
          var eye = api.eye();
          track.each(function (m) {
            var who = m.more[0], look = api.lookOf(who);
            if (!look || !look.avatar) return;
            var parts = global.Avatar.build(look.avatar, {
              position: m.p, yaw: m.yaw, pitch: 0, time: time,
              holding: (look.avatar.hotbar || [])[look.slot] || null,
              pose: global.Avatar.smoothPose(m, m.moving ? 'run' : 'idle', time + m.id, 0, look.avatar, dt)
            });
            // (whatever the twist does to a guest's looks it does to their double)
            parts = api.arena.avatarParts({ id: who, pos: m.p, yaw: m.yaw, team: look.team, avatar: look.avatar,
                                            alive: true, double: m.id }, parts, false);
            parts.forEach(function (part) { renderer.push(part); });
            if (client.drawShadow) client.drawShadow(m.p);
            if (global.Settings && !global.Settings.showNames) return;
            var away = Math.hypot(m.p[0] - eye[0], m.p[1] - eye[1], m.p[2] - eye[2]);
            var tag = api.arena.nameTag({ id: who, name: look.name, pos: m.p, team: look.team, double: m.id }) || {};
            if (tag.hide || away > 320) return;
            renderer.queueTag('dbl' + m.id, tag.name || look.name, tag.colour || '#ffe08a', tag.sub || '',
                              [m.p[0], m.p[1] + 7.6, m.p[2]], Math.max(0.85, Math.min(3.4, 0.85 + away * 0.011)));
          });
        }
      };
    };
    api.pen = function (renderer) {
      if (!global.Rigs) return null;
      var pen = new global.Rigs.Pen(renderer);
      pen.near = true;
      pen.eye = api.eye();
      return pen;
    };

    // --------------------------------------------------- a body's colours
    function recolour(part, hex, k) {
      var out = {};
      for (var key in part) out[key] = part[key];
      out.c = mix(part.c || '#ffffff', hex, k);
      return out;
    }
    api.tint = function (parts, hex, k) {
      var out = parts.map(function (part) { return recolour(part, hex, k); });
      out.muzzle = parts.muzzle;
      return out;
    };
    api.powder = function (player, parts, hex, k) {
      k = k === undefined ? 1 : k;
      var id = parseInt(player.id, 10) || 0;
      var out = parts.map(function (part, i) {
        var h = api.hash(i * 3.7 + id * 1.3);
        return recolour(part, hex, k * (h > 0.62 ? 0.85 : (h > 0.3 ? 0.5 : 0.15)));
      });
      out.muzzle = parts.muzzle;
      return out;
    };

    // ------------------------------------------ solids on their way in or out
    function shapeOf(spec) {
      if (spec._shape) return spec._shape;
      var lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
      (spec.parts || []).forEach(function (q) {
        var s = q.s, turned = q.r && Math.round(q.r[1] / (Math.PI / 2)) % 2;
        var h = turned ? [s[2] / 2, s[1] / 2, s[0] / 2] : [s[0] / 2, s[1] / 2, s[2] / 2];
        for (var i = 0; i < 3; i++) {
          lo[i] = Math.min(lo[i], q.p[i] - h[i]);
          hi[i] = Math.max(hi[i], q.p[i] + h[i]);
        }
      });
      spec._shape = { lo: lo, hi: hi };
      return spec._shape;
    }
    function moved(part, p, s, r, a) {
      var q = part._moved;
      if (!q) {
        q = {};
        for (var key in part) q[key] = part[key];
        // (kept on the part, out of the way of anything that copies parts)
        Object.defineProperty(part, '_moved', { value: q, enumerable: false });
      }
      q.p = p; q.s = s || part.s; q.r = r || part.r; q.a = a === undefined ? part.a : a;
      return q;
    }
    /* One leaf of a flap: the parts (or the halves of them) on its side of
       the middle, turned down about the edge it hangs from. */
    function leaf(renderer, part, axis, edge, mid, top, angle, side) {
      var half = part.s[axis] / 2, a = part.p[axis] - half, b = part.p[axis] + half;
      if (side < 0) b = Math.min(b, mid); else a = Math.max(a, mid);
      if (b - a < 0.02) return;
      var out = Math.abs((a + b) / 2 - edge), drop = part.p[1] - top;
      var c = Math.cos(angle), sn = Math.sin(angle);
      var p = part.p.slice(), s = part.s.slice(), r = [0, 0, 0];
      p[axis] = edge - side * (out * c + drop * sn);
      p[1] = top - out * sn + drop * c;
      s[axis] = b - a;
      if (axis === 0) r[2] = side * angle; else r[0] = -side * angle;
      var q = {};
      for (var key in part) q[key] = part[key];
      q.p = p; q.s = s; q.r = r;
      renderer.push(q);
    }
    api.drawSolid = function (renderer, spec, way, st) {
      var box = shapeOf(spec), lo = box.lo, hi = box.hi, k = eased(st.k), move = way.move || 'rise';
      var parts = spec.parts || [], i, part;
      if (move === 'flap') {
        var ax = way.axis === 'z' ? 2 : 0, angle = (1 - k) * (way.turn || 1.45), mid = (lo[ax] + hi[ax]) / 2;
        for (i = 0; i < parts.length; i++) {
          if (k > 0.999) { renderer.push(parts[i]); continue; }
          leaf(renderer, parts[i], ax, lo[ax], mid, hi[1], angle, -1);
          leaf(renderer, parts[i], ax, hi[ax], mid, hi[1], angle, 1);
        }
        return;
      }
      if (k > 0.999) { for (i = 0; i < parts.length; i++) renderer.push(parts[i]); return; }
      if (move === 'swing') {
        var hinge = way.hinge || 'x-', turn = (1 - k) * (way.turn || 1.6);
        var along = hinge.charAt(0) === 'x' ? 0 : 2, low = hinge.charAt(1) === '-';
        var hx = along === 0 ? (low ? lo[0] : hi[0]) : (lo[0] + hi[0]) / 2;
        var hz = along === 2 ? (low ? lo[2] : hi[2]) : (lo[2] + hi[2]) / 2;
        var ct = Math.cos(turn), stn = Math.sin(turn);
        for (i = 0; i < parts.length; i++) {
          part = parts[i];
          var dx = part.p[0] - hx, dz = part.p[2] - hz, r0 = part.r || [0, 0, 0];
          renderer.push(moved(part, [hx + dx * ct + dz * stn, part.p[1], hz - dx * stn + dz * ct], null,
                              [r0[0], r0[1] + turn, r0[2]]));
        }
        return;
      }
      if (k < 0.004 && move !== 'slide') return;
      var dir = way.dir || 'x+', d = dir.charAt(0) === 'z' ? 2 : 0, sign = dir.charAt(1) === '-' ? -1 : 1;
      for (i = 0; i < parts.length; i++) {
        part = parts[i];
        var p = part.p.slice();
        if (move === 'rise') {
          p[1] = lo[1] + (part.p[1] - lo[1]) * k;
          renderer.push(moved(part, p, [part.s[0], part.s[1] * k, part.s[2]]));
        } else if (move === 'fade') {
          renderer.push(moved(part, p, null, null, (part.a === undefined ? 1 : part.a) * Math.min(0.998, k)));
        } else {
          if (move === 'slide') p[d] += sign * (1 - k) * (way.by || hi[d] - lo[d]);
          else p[1] += (1 - k) * (way.by || hi[1] - lo[1]);           // fall
          renderer.push(moved(part, p));
        }
      }
    };
    return api;
  };
'''),
('''  if (GA && GA.register) {
    GA.register('wd_bell_toll', function (vol) {
''',
'''  if (GA && GA.register) {
    // ---- what the kit plays: a puff of smoke, glass breaking, a hush
    GA.register('wd_poof', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1400, freqEnd: 240, dur: 0.4, gain: 0.3 * vol });
      this.tone({ type: 'sine', freq: 180, freqEnd: 70, dur: 0.22, gain: 0.1 * vol });
    });
    GA.register('wd_shatter', function (vol) {
      this.noise({ filter: 'highpass', freq: 3200, dur: 0.28, gain: 0.26 * vol });
      [0, 60, 110, 190, 260].forEach(function (d) {
        this.later(d, function () {
          this.tone({ type: 'triangle', freq: 2200 + Math.random() * 2600, dur: 0.12, gain: 0.05 * vol });
        });
      }, this);
    });
    GA.register('wd_hush', function (vol) {
      this.noise({ filter: 'highpass', freq: 4200, freqEnd: 2600, dur: 0.5, gain: 0.08 * vol });
    });
    GA.register('wd_bell_toll', function (vol) {
'''),
]
