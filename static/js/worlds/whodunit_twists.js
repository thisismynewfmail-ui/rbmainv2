/* Whodunit's twists that are more than the lights going out -- the client's
   half of each.  The rules of the first twelve are in app/game/worlds/
   whodunit.py (``_tw_<kind>_*``); a place built since brings both halves in
   files of its own: app/game/worlds/area_rules/whodunit/<place>.py (a
   whodunit_twists.Twist) and static/js/worlds/whodunit/<place>.js.

   Each registers with the plugin (whodunit.js), every hook optional:

     WdTwists.register(kind, function (api) { return {
       text: {warn, warnSub, on, onSub, off, colour, chip, warnSound, onSound, offSound},
       map(map), reset(), warn(msg), start(msg), end(msg),
       message(msg)          what the rules say(): msg.what, and its data
       event(msg)            everything else that happens, as it does: msg.k is
                             swing {id}, throw {p, by}, stick {p}, shot {id, a,
                             b}, body {p, name}, gun {p}, clue, hint, caught...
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
                              colour, a, w, through} (``through``: how much of
                              it shows through walls, 0..1)
     screen(p)                where a point in the world is on the screen: [x,
                              y, how far], or null behind you
     sketch()                 a 2D context over the view for this frame, in
                              the same pixels (seen through anything)
     movers()                 things the rules move, eased between snapshots:
                              sync(rows) rows of [id, x, y, z, yaw, moving,
                              ...more], step(dt), each(fn), get(id); each is
                              {id, p, yaw, moving, speed, walked, more, born}
     doubles()                people who are not there, drawn exactly like the
                              guests they look like: sync(rows) rows of [id,
                              whose, x, y, z, yaw, moving], draw(renderer, dt,
                              time, {shadow: false, tag: false}), each(fn)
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
    var sheet = null, sheetUsed = false, sheetDirty = false;     // the drawing over the view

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
                   c: api.rgb(o.colour || '#ffe8a8'), a: o.a === undefined ? 0.7 : o.a, w: o.w || 0.5,
                   hex: o.colour || '#ffe8a8', through: o.through || 0 });
    };
    api.screen = function (p) {
      var m = client.renderer.viewProj, view = client.canvas;
      var w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15];
      if (w < 0.3) return null;
      return [((m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / w * 0.5 + 0.5) * view.clientWidth,
              (0.5 - (m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / w * 0.5) * view.clientHeight, w];
    };
    api.sketch = function () {
      if (!sheet) {
        sheet = document.getElementById('wd-sketch') || document.createElement('canvas');
        sheet.id = 'wd-sketch';
        sheet.style.cssText = 'position:fixed;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:4;';
        (document.querySelector('#game-root .hud') || document.body).appendChild(sheet);
      }
      var g = sheet.getContext('2d'), view = client.canvas;
      if (!sheetUsed) {
        if (sheet.width !== view.clientWidth || sheet.height !== view.clientHeight) {
          sheet.width = view.clientWidth;
          sheet.height = view.clientHeight;
        } else {
          g.clearRect(0, 0, sheet.width, sheet.height);
        }
        sheetUsed = sheetDirty = true;
      }
      return g;
    };
    /* A ring as it would look from here with nothing in the way of it. */
    function ringThrough(b, r, a) {
      var g = api.sketch(), open = false;
      g.globalAlpha = a;
      g.strokeStyle = b.hex;
      g.lineWidth = 2.5;
      g.beginPath();
      for (var i = 0; i <= 20; i++) {
        var t = i * Math.PI / 10, q = api.screen([b.p[0] + Math.cos(t) * r, b.p[1] + 0.12, b.p[2] + Math.sin(t) * r]);
        if (!q) { open = false; continue; }
        if (open) g.lineTo(q[0], q[1]); else g.moveTo(q[0], q[1]);
        open = true;
      }
      g.stroke();
      g.globalAlpha = 1;
    }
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
        if (b.through) ringThrough(b, d * 0.4, b.a * b.through * (1 - k));
      }
      // nothing drawn over the view this frame: wipe what the last one left
      if (!sheetUsed && sheetDirty) {
        sheet.getContext('2d').clearRect(0, 0, sheet.width, sheet.height);
        sheetDirty = false;
      }
      sheetUsed = false;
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
        draw: function (renderer, dt, time, o) {
          track.step(dt);
          o = o || {};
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
            if (client.drawShadow && o.shadow !== false) client.drawShadow(m.p);
            if (o.tag === false || (global.Settings && !global.Settings.showNames)) return;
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

  // ========================================================= the overture
  /* The Paragon Opera House: the house lights go down and the follow spot
     comes up.  Dark everywhere -- no names but on whoever is close -- and a
     circle of light on the boards that picks out one guest after another:
     whoever is in it is lit for the whole house to see.  The beam is drawn
     from the lamp in the gods (extra.spot_from) to the circle. */
  WdTwists.register('overture', function (api) {
    var spot = null, shown = null, on = false, flash = 0;
    var motes = [];
    for (var i = 0; i < 26; i++) motes.push([Math.random(), Math.random(), Math.random() * 6.28]);
    function from() {
      var ex = api.extra();
      return ex.spot_from || null;
    }
    function lit(p) {
      return !!(shown && p && flat(p, shown) < shown[3] && Math.abs(p[1] - shown[1]) < 4);
    }
    return {
      text: { warn: 'THE OVERTURE', warnSub: 'The house lights are going down...',
              on: 'CURTAIN UP', onSub: 'A dark house -- whoever stands in the spotlight is seen by all',
              off: 'The house lights come up', colour: '#fff1a8', chip: 'SPOTLIGHT',
              warnSound: 'wd_tuning', onSound: 'wd_spot', offSound: 'wd_applause' },
      reset: function () { spot = null; shown = null; on = false; },
      start: function () { on = true; },
      end: function () { on = false; spot = null; shown = null; },
      snapshot: function (ax) { spot = ax.sp || null; if (!spot) shown = null; },
      message: function (msg) {
        if (msg.what === 'spotlit') {
          api.arena.banner('MURDER IN THE SPOTLIGHT', 'The whole house saw it' +
            (msg.where ? ' -- ' + api.esc(msg.where) : ''), 'red', 3600);
          api.play('wd_scream', null, 1);
          flash = api.now() + 0.4;
        }
      },
      step: function (dt) {
        if (!on) return null;
        if (spot) {
          if (!shown) shown = spot.slice();
          var k = Math.min(1, dt * 10);
          for (var j = 0; j < 4; j++) shown[j] += (spot[j] - shown[j]) * k;
          shown[4] = spot[4];
        }
        return { dark: 0.9, veil: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 30%, rgba(4,2,10,0.62) 100%)' };
      },
      draw: function (renderer, dt, time) {
        if (!on || !shown) return;
        var col = api.rgb('#fff1c8');
        var hot = api.now() < flash ? 1.6 : 1;
        // the circle on the boards, its bright rim, and the beam from the gods
        renderer.pushRaw('cyl', shown[0], shown[1] + 0.07, shown[2], 0, 0, 0, shown[3] * 2, 0.05, shown[3] * 2,
                         col, 0.42 * hot, 0, 2, 0, null);
        renderer.pushRaw('cyl', shown[0], shown[1] + 0.09, shown[2], 0, 0, 0, shown[3] * 2.12, 0.03,
                         shown[3] * 2.12, api.rgb('#ffffff'), 0.25, 0, 2, 0, null);
        var src = from();
        if (src) {
          var dx = shown[0] - src[0], dy = shown[1] + 1 - src[1], dz = shown[2] - src[2];
          var len = Math.sqrt(dx * dx + dy * dy + dz * dz);
          var yaw = Math.atan2(dx, dz), pitch = Math.atan2(Math.sqrt(dx * dx + dz * dz), dy);
          // a cone, point at the lamp: drawn as stacked rings of thin light
          for (var s = 0; s < 6; s++) {
            var u = (s + 0.5) / 6;
            var w = 1.2 + u * shown[3] * 1.6;
            renderer.pushRaw('cyl', src[0] + dx * u, src[1] + dy * u, src[2] + dz * u, pitch, yaw, 0,
                             w, len / 6, w, col, 0.05, 0, 2, 0, null);
          }
          // dust turning in the beam
          motes.forEach(function (m, i) {
            var u2 = (m[0] + time * 0.03) % 1;
            var r = (0.3 + u2 * shown[3] * 0.8) * (m[1] - 0.5);
            renderer.pushRaw('box', src[0] + dx * u2 + Math.cos(m[2] + time) * r,
                             src[1] + dy * u2 + Math.sin(time * 0.7 + i) * 0.4,
                             src[2] + dz * u2 + Math.sin(m[2] + time) * r, 0, 0, 0, 0.12, 0.12, 0.12,
                             col, 0.7, 0, 2, 0, null);
          });
        }
      },
      nameTag: function (player) {
        if (!on) return null;
        if (lit(player.pos)) return { colour: '#fff1a8', sub: 'IN THE SPOTLIGHT' };
        var me = api.client.local.pos;
        // in the dark you know the guest at your elbow, nobody further
        if (flat(me, player.pos) > 12) return { hide: true };
        return null;
      }
    };
  });

  // ======================================================= the turbulence
  /* The LZ Aurelia: the seat-belt sign, and then the ship lurching -- the
     view thrown sideways with every lurch (the server shoves the body; this
     shakes the eye), the girders groaning, the lamps flickering. */
  WdTwists.register('turbulence', function (api) {
    var on = false, kick = null, flick = 0;
    return {
      text: { warn: 'ROUGH AIR AHEAD', warnSub: 'Fasten your seat belts -- and keep off the catwalks',
              on: 'TURBULENCE', onSub: 'The ship lurches -- hold on, and keep away from the rail',
              off: 'Smooth air again', colour: '#9fd8ff', chip: 'TURBULENCE',
              warnSound: 'wd_seatbelt', onSound: 'wd_creak', offSound: 'wd_seatbelt' },
      reset: function () { on = false; kick = null; },
      start: function () { on = true; },
      end: function () { on = false; },
      message: function (msg) {
        if (msg.what !== 'lurch') return;
        kick = { at: api.now(), x: msg.x || 0, z: msg.z || 0, p: msg.p || 1 };
        api.play('wd_creak', null, 0.7);
        api.play('wd_gust', null, 0.6 * (msg.p || 1));
      },
      step: function (dt, time) {
        if (!on) return null;
        flick = Math.sin(time * 23) * Math.sin(time * 7.7) > 0.55 ? 0.35 : 0.08;
        return { dark: flick };
      },
      jolt: function () {
        if (!kick) return null;
        var k = api.now() - kick.at;
        if (k > 1.2) { kick = null; return null; }
        var swing = Math.exp(-3.2 * k) * Math.sin(k * 11) * kick.p;
        return [kick.x * swing * 1.2, Math.abs(swing) * -0.4, kick.z * swing * 1.2, (kick.z - kick.x) * swing * 0.05];
      }
    };
  });

  // ============================================================ the quake
  /* Thalassa Deep: the seismograph jumps, the alarm whoops, and the station
     lurches (the server's shoves, the same as the airship's rough air);
     the lights flicker, red; the hull groans. */
  /* Dar Zellij: the chergui.  The medina goes the colour of the desert and
     nobody sees past arm's length; in the open the gusts shove (the server
     says which way: ``lurch``), and sand streams past the eye. */
  WdTwists.register('sandstorm', function (api) {
    var on = false, kick = null, wind = [1, 0];
    var grains = [];
    for (var i = 0; i < 70; i++) grains.push([Math.random(), Math.random(), Math.random(), Math.random()]);
    return {
      text: { warn: 'THE CHERGUI IS RISING', warnSub: 'A wall of sand is coming in off the desert -- get indoors',
              on: 'SANDSTORM', onSub: 'Nobody can see who is who -- and out in the open the wind takes you',
              off: 'The wind drops', colour: '#e8b870', chip: 'SANDSTORM',
              warnSound: 'wd_sand_warn', onSound: 'wd_sand_gust', offSound: 'wd_sand_calm' },
      reset: function () { on = false; kick = null; },
      start: function () { on = true; },
      end: function () { on = false; },
      message: function (msg) {
        if (msg.what !== 'lurch') return;
        kick = { at: api.now(), x: msg.x || 0, z: msg.z || 0, p: msg.p || 1 };
        wind = [msg.x || 1, msg.z || 0];
        api.play('wd_sand_gust', null, 0.4 * (msg.p || 1));
      },
      step: function (dt, time) {
        if (!on) return null;
        return { fog: 1, fogColor: [0.74, 0.56, 0.36], fogFar: 30, dark: 0.3,
                 veil: 'radial-gradient(ellipse at center, rgba(210,160,100,0.08) 15%, rgba(160,100,45,0.75) 100%)',
                 veilAlpha: 0.85 + 0.1 * Math.sin(time * 3) };
      },
      draw: function (renderer, dt, time) {
        if (!on) return;
        var eye = api.eye();
        if (!eye) return;
        var sand = api.rgb('#e8c08a');
        grains.forEach(function (g) {
          var u = (g[0] + time * (0.5 + g[3] * 0.6)) % 1;
          var along = (u - 0.5) * 30, side = (g[1] - 0.5) * 24, up = (g[2] - 0.3) * 10;
          var x = eye[0] + wind[0] * along - wind[1] * side, z = eye[2] + wind[1] * along + wind[0] * side;
          renderer.pushRaw('box', x, eye[1] + up, z, 0, Math.atan2(wind[0], wind[1]), 0, 0.08, 0.08, 1.6, sand, 0.55, 0, 0, 0, null);
        });
      },
      jolt: function () {
        if (!kick) return null;
        var k = api.now() - kick.at;
        if (k > 0.9) { kick = null; return null; }
        var swing = Math.exp(-4 * k) * Math.sin(k * 11) * kick.p * 0.6;
        return [kick.x * swing, 0, kick.z * swing, (kick.z - kick.x) * swing * 0.03];
      }
    };
  });

  WdTwists.register('quake', function (api) {
    var on = false, kick = null, flick = 0;
    return {
      text: { warn: 'SEAQUAKE WARNING', warnSub: 'The seismograph is jumping -- get inside the station',
              on: 'SEAQUAKE', onSub: 'The station shakes -- out on the seabed the current takes you',
              off: 'The sea is calm again', colour: '#6ad8ff', chip: 'SEAQUAKE',
              warnSound: 'wd_sonar_alarm', onSound: 'wd_quake_rumble', offSound: 'wd_sonar_ping' },
      reset: function () { on = false; kick = null; },
      start: function () { on = true; },
      end: function () { on = false; },
      message: function (msg) {
        if (msg.what !== 'lurch') return;
        kick = { at: api.now(), x: msg.x || 0, z: msg.z || 0, p: msg.p || 1 };
        api.play('wd_quake_rumble', null, 0.5 * (msg.p || 1));
        api.play('wd_creak', null, 0.6);
      },
      step: function (dt, time) {
        if (!on) return null;
        flick = Math.sin(time * 19) * Math.sin(time * 6.1) > 0.5 ? 0.45 : 0.15;
        return { dark: flick, veil: '#5a0a0a', veilAlpha: 0.08 + 0.08 * Math.max(0, Math.sin(time * 6)) };
      },
      jolt: function () {
        if (!kick) return null;
        var k = api.now() - kick.at;
        if (k > 1.2) { kick = null; return null; }
        var swing = Math.exp(-3.2 * k) * Math.sin(k * 13) * kick.p;
        return [kick.x * swing * 1.2, Math.abs(swing) * -0.5, kick.z * swing * 1.2, (kick.z - kick.x) * swing * 0.05];
      }
    };
  });

  // ============================================================ the raid
  /* The Blue Parrot: the lookout's whistle, the band stopping dead, the
     lights out and the coppers' flashlights coming through the rooms (the
     server moves them, ``ax.rb``); stand in one and you are collared, and
     then you are in the paddy wagon (``ax.rj``) till it is over. */
  WdTwists.register('raid', function (api) {
    var on = false, beams = [], shown = [], jail = {}, flash = 0;
    function lerp(a, b, k) { return a + (b - a) * k; }
    return {
      text: { warn: 'THE COPS!', warnSub: 'A whistle from the street -- hide the hooch, and yourself',
              on: 'RAID!', onSub: 'Keep out of the flashlights, or you go in the wagon',
              off: 'The coast is clear', colour: '#ffd86a', chip: 'RAID',
              warnSound: 'wd_whistle', onSound: 'wd_klaxon', offSound: 'wd_whistle' },
      reset: function () { on = false; beams = []; shown = []; jail = {}; },
      start: function () { on = true; },
      end: function () { on = false; beams = []; shown = []; jail = {}; },
      snapshot: function (ax) {
        beams = (ax && ax.rb) || [];
        jail = {};
        ((ax && ax.rj) || []).forEach(function (id) { jail[String(id)] = true; });
      },
      message: function (msg) {
        if (msg.what === 'collar') {
          flash = api.now();
          api.play('wd_cuffs', api.playerPos(msg.id), 1.0);
          if (String(msg.id) === String(api.client.myId)) {
            api.arena.banner('COLLARED!', 'Hands where I can see them -- you are going in the wagon', 'red', 3000);
          }
        } else if (msg.what === 'wagon') {
          api.arena.banner('IN THE PADDY WAGON', 'Sit tight till the raid is over', 'area', 3000);
        } else if (msg.what === 'seen') {
          api.arena.banner('CAUGHT IN THE FLASHLIGHT', 'Everybody saw it' + (msg.where ? ' -- ' + api.esc(msg.where) : ''),
                           'red', 3600);
          api.play('wd_scream', null, 1);
        }
      },
      step: function (dt) {
        if (!on) return null;
        // the beams ease after the server's
        while (shown.length < beams.length) shown.push(beams[shown.length].slice());
        shown.length = beams.length;
        for (var i = 0; i < beams.length; i++) {
          var k = Math.min(1, dt * 8);
          shown[i][0] = lerp(shown[i][0], beams[i][0], k);
          shown[i][1] = beams[i][1];
          shown[i][2] = lerp(shown[i][2], beams[i][2], k);
        }
        return { dark: 0.85, veil: '#06060c', veilAlpha: 0.25 };
      },
      draw: function (renderer, dt, time) {
        if (!on) return;
        var light = api.rgb('#fff1b8');
        var W = global.WdRig, R = global.Rigs;
        var pen = W && R ? new R.Pen(renderer) : null;
        if (pen) { pen.near = true; pen.eye = null; }
        shown.forEach(function (b, i) {
          // the pool on the floor, and the copper going round it with his
          // flashlight on it: one of the map's mannequins in his peaked cap,
          // walking his circle (his stride matched to it), his torso turned
          // in and his arm pointing the light down at the pool
          renderer.pushRaw('cyl', b[0], b[1] + 0.07, b[2], 0, 0, 0, 12, 0.05, 12, light, 0.4, 0, 2, 0, null);
          var ang = time * 0.7 + i * 2.1;
          var hx = b[0] + Math.cos(ang) * 4.2, hz = b[2] + Math.sin(ang) * 4.2;
          var heading = Math.atan2(-Math.sin(ang), Math.cos(ang));
          var src = [hx, b[1] + 4.0, hz];
          if (pen) {
            var o = W.mix(W.pose('walk', ang * 4.2 / 1.9 * Math.PI, 0.5), W.ROLES.copper, {
              t: time, twist: -0.45, turn: -0.5, nod: 0.35, aimR: [-4.0, -1.7, 0.9] });
            var fr = W.person(pen, R.frame([hx, b[1], hz], heading, 1), o);
            if (fr) {
              var A = fr.arm.r;
              pen.part(A, 'cyl', [0, -2.0, 0], [0.34, 0.9, 0.34], '#2a2a2e', { m: 'metal' });
              pen.part(A, 'cyl', [0, -2.48, 0], [0.46, 0.12, 0.46], '#fff4c8', { m: 'neon' });
              src = R.point(A, [0, -2.5, 0]);
            }
          }
          var dx = b[0] - src[0], dz = b[2] - src[2], dy = b[1] - src[1];
          var len = Math.sqrt(dx * dx + dy * dy + dz * dz);
          var face = Math.atan2(dx, dz);
          var pitch = Math.atan2(Math.sqrt(dx * dx + dz * dz), dy);
          for (var s = 0; s < 5; s++) {
            var u = (s + 0.5) / 5;
            var w = 0.6 + u * 9.0;
            renderer.pushRaw('cyl', src[0] + dx * u, src[1] + dy * u, src[2] + dz * u, pitch, face, 0,
                             w, len / 5, w, light, 0.06, 0, 2, 0, null);
          }
        });
      },
      nameTag: function (player) {
        if (!on || !player) return null;
        if (jail[String(player.id)]) return { colour: '#ffd86a', sub: 'NICKED' };
        return null;
      }
    };
  });

  /* The statues' hour (Villa Luminosa): the tower bell tolls, the lights
     go out, and whoever moves glows for everybody to see -- their name over
     their head -- while the still are just more marble in the dark. */
  WdTwists.register('statues', function (api) {
    var on = false, shown = {};
    return {
      text: { warn: 'THE BELL', warnSub: "The statues' hour is coming -- when it tolls, stand still",
              on: 'STATUES!', onSub: 'Freeze. Whoever moves is seen by everybody',
              off: 'The hour is over', colour: '#e8e4dc', chip: 'STATUES',
              warnSound: 'wd_bell_toll', onSound: 'wd_bell_toll', offSound: 'wd_marble' },
      reset: function () { on = false; shown = {}; },
      start: function () { on = true; },
      end: function () { on = false; shown = {}; },
      snapshot: function (ax) {
        shown = {};
        ((ax && ax.sv) || []).forEach(function (id) { shown[String(id)] = true; });
      },
      message: function (msg) {
        if (msg.what === 'moved') {
          shown[String(msg.id)] = true;
          if (String(msg.id) === String(api.client.myId)) {
            api.arena.banner('YOU MOVED', 'Everybody saw that -- be a statue', 'red', 1500);
            api.play('wd_marble', null, 0.6);
          }
        } else if (msg.what === 'seen') {
          api.arena.banner('SEEN ON THE MOVE', "A murder in the statues' hour" + (msg.where ? ' -- ' + api.esc(msg.where) : ''),
                           'red', 3600);
          api.play('wd_scream', null, 1);
        }
      },
      step: function (dt) {
        if (!on) return null;
        return { dark: 0.8, veil: '#0a0e1a', veilAlpha: 0.3 };
      },
      draw: function (renderer, dt, time) {
        if (!on) return;
        var glow = api.rgb('#ffe8a8');
        Object.keys(shown).forEach(function (id, i) {
          var p = api.playerPos(id);
          if (!p) return;
          var pulse = 0.22 + 0.12 * Math.sin(time * 8 + i);
          renderer.pushRaw('cyl', p[0], p[1] + 3.0, p[2], 0, 0, 0, 3.4, 6.4, 3.4, glow, pulse, 0, 2, 0, null);
          renderer.pushRaw('cyl', p[0], p[1] + 0.06, p[2], 0, 0, 0, 5.0, 0.05, 5.0, glow, 0.35, 0, 2, 0, null);
        });
      },
      nameTag: function (player) {
        if (!on || !player) return null;
        if (shown[String(player.id)]) return { colour: '#ffe8a8', sub: 'MOVED' };
        return { hide: true };
      }
    };
  });

  if (GA && GA.register) {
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
      // the tower bell: a deep strike, its hum, its overtones dying away
      [0, 1700].forEach(function (d) {
        this.later(d, function () {
          this.tone({ type: 'sine', freq: 196, dur: 2.6, gain: 0.11 * vol });
          this.tone({ type: 'sine', freq: 392 * 1.19, dur: 1.8, gain: 0.04 * vol });
          this.tone({ type: 'sine', freq: 587, dur: 1.2, gain: 0.03 * vol });
          this.noise({ filter: 'bandpass', freq: 1200, dur: 0.06, gain: 0.08 * vol });
        });
      }, this);
    });
    GA.register('wd_marble', function (vol) {
      // stone grinding on stone
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 220, dur: 0.8, gain: 0.16 * vol });
      this.tone({ type: 'sawtooth', freq: 60, freqEnd: 48, dur: 0.7, gain: 0.03 * vol });
    });
    GA.register('wd_sand_warn', function (vol) {
      // the wind getting up: a rising moan, the shutters rattling
      this.noise({ filter: 'bandpass', freq: 300, freqEnd: 900, dur: 2.4, gain: 0.12 * vol });
      [600, 900, 1150].forEach(function (d) {
        this.later(d, function () { this.noise({ filter: 'highpass', freq: 1800, dur: 0.06, gain: 0.08 * vol }); });
      }, this);
    });
    GA.register('wd_sand_gust', function (vol) {
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 300, dur: 1.4, gain: 0.16 * vol });
      this.noise({ filter: 'highpass', freq: 3000, dur: 1.0, gain: 0.04 * vol });
    });
    GA.register('wd_sand_calm', function (vol) {
      this.noise({ filter: 'lowpass', freq: 400, freqEnd: 120, dur: 1.6, gain: 0.08 * vol });
    });
    GA.register('wd_sonar_alarm', function (vol) {
      // the station's alarm: a whoop, three times
      [0, 520, 1040].forEach(function (d) {
        this.later(d, function () { this.tone({ type: 'square', freq: 320, freqEnd: 760, dur: 0.42, gain: 0.04 * vol }); });
      }, this);
    });
    GA.register('wd_quake_rumble', function (vol) {
      this.noise({ filter: 'lowpass', freq: 160, freqEnd: 60, dur: 1.6, gain: 0.3 * vol });
      this.tone({ type: 'sawtooth', freq: 42, freqEnd: 30, dur: 1.4, gain: 0.06 * vol });
    });
    GA.register('wd_sonar_ping', function (vol) {
      this.tone({ type: 'sine', freq: 1240, freqEnd: 1180, dur: 0.9, gain: 0.05 * vol });
    });
    GA.register('wd_whistle', function (vol) {
      // the lookout's police whistle, trilling
      for (var i = 0; i < 6; i++) {
        this.later(i * 90, function () { this.tone({ type: 'square', freq: 2600, freqEnd: 2400, dur: 0.08, gain: 0.03 * vol }); });
      }
    });
    GA.register('wd_klaxon', function (vol) {
      // the wagon's klaxon: awooga
      this.tone({ type: 'sawtooth', freq: 220, freqEnd: 440, dur: 0.45, gain: 0.06 * vol });
      this.later(480, function () { this.tone({ type: 'sawtooth', freq: 220, freqEnd: 440, dur: 0.45, gain: 0.06 * vol }); });
    });
    GA.register('wd_cuffs', function (vol) {
      this.noise({ filter: 'highpass', freq: 3000, dur: 0.06, gain: 0.12 * vol });
      this.later(90, function () { this.noise({ filter: 'highpass', freq: 3600, dur: 0.05, gain: 0.1 * vol }); });
    });
    GA.register('wd_seatbelt', function (vol) {
      // the cabin chime: two notes, and the captain clearing his throat
      this.tone({ type: 'sine', freq: 880, dur: 0.5, gain: 0.08 * vol });
      this.later(320, function () { this.tone({ type: 'sine', freq: 660, dur: 0.7, gain: 0.08 * vol }); });
    });
    GA.register('wd_creak', function (vol) {
      // girders groaning under the strain
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 52, dur: 0.9, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 320, freqEnd: 180, dur: 0.7, gain: 0.08 * vol });
      this.later(240, function () { this.tone({ type: 'square', freq: 95, freqEnd: 80, dur: 0.3, gain: 0.03 * vol }); });
    });
    GA.register('wd_gust', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 300, dur: 1.2, gain: 0.18 * vol });
    });
    GA.register('wd_tuning', function (vol) {
      // the orchestra tuning to the oboe's A, then a hush
      [440, 442, 438, 220, 660, 330].forEach(function (f, i) {
        this.later(i * 90, function () {
          this.tone({ type: i % 2 ? 'sawtooth' : 'triangle', freq: f, freqEnd: f * 1.003, dur: 1.6,
                      gain: 0.035 * vol });
        });
      }, this);
    });
    GA.register('wd_spot', function (vol) {
      // the follow spot's shutter thrown open: a clunk and the arc's hum
      this.noise({ filter: 'lowpass', freq: 700, freqEnd: 160, dur: 0.12, gain: 0.35 * vol });
      this.tone({ type: 'square', freq: 110, dur: 0.6, gain: 0.03 * vol });
      this.later(180, function () {
        [392, 494, 587, 784].forEach(function (f, i) {
          this.later(i * 70, function () { this.tone({ type: 'triangle', freq: f, dur: 0.9, gain: 0.05 * vol }); });
        }, this);
      });
    });
    GA.register('wd_applause', function (vol) {
      for (var i = 0; i < 10; i++) {
        this.later(i * 120, function () {
          this.noise({ filter: 'bandpass', freq: 2200 + Math.random() * 1200, dur: 0.5, gain: 0.05 * vol });
        });
      }
    });
  }
})(window);
