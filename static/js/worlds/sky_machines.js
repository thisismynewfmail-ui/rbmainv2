/* Sky Sprint's machines: the browser's half of app/game/worlds/
   sky_machines.py and sky_machines_stock.py (read those for what each kind
   does and what its numbers are).

   A machine is a function of the race's clocks, worked out here for your own
   body by the same sums as the server does for the bots: where its solid
   bodies are (they carry you, and push you out of their way) and what it does
   to a body near it (an *effect*).  Keep the two in step -- the headless tests
   (tools/eventtests.py) hold every pose and every touch of the one against the
   other.

     SkyMachines.register('kind', {
       init:   function (m) {},                 // once: m.s is its numbers; set
                                                // m.bodies if it has solid ones
       pose:   function (m, k, t) {},           // -> [x, y, z, yaw] or null
       shapes: function (m, k, t) {},           // -> [[ox, oz, w, d, y0, y1]...] (or m.s.body)
       touch:  function (m, body, t, dt) {},    // -> an effect or null
       draw:   function (pen, m, t, ctx) {},    // how it looks (a rigs' pen)
       heard:  function (m, e, msg, ctx) {},    // effect ``e`` came to somebody:
                                                // msg.id who, msg.me you, msg.n
       state:  function (m, data, ctx) {},      // what the server's state() says
       snap:   function (m, data, ctx) {},      // ... and its snapshot()
       use:    function (m, body, ctx) {},      // E: true if that was for it (tell
                                                // the server with ctx.tell(m, e, n))
       prompt: function (m, body) {}            // a word at the foot of the screen
     });
     SkyMachines.look('name', function (pen, m, t, ctx) {});

   ``look`` draws every machine whose spec says ``look: 'name'`` instead of its
   kind's own way (or give it ``{draw, heard}``).  ``m`` has ``s`` (its
   numbers), ``id``, ``bodies``, ``mix`` (how far the twist's numbers are in)
   and ``st``, a scratch pad.  A course's own script registers its own.

   What draws them all is a rig, ss_machines, that the course kit lays: the
   Game View and the picture tools draw them alike. */
(function (global) {
  'use strict';

  var KINDS = {}, LOOKS = {};
  var TAU = Math.PI * 2;
  var GRAVITY = 62, RUN = 22, HALF_W = 1.2, HALF_D = 0.9, HEIGHT = 5.4, STEP = 2.1;
  var MIDDLE = 2.7, LEAP = 6, BRUSH = 0.55, TWIST_EASE = 1.2, FLING_LEGS = 0.25;
  var CLOCKS = ['hazard', 'hammer', 'laser', 'beat'];

  // =============================================================== the maths
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function smooth(f) { f = clamp(f, 0, 1); return f * f * (3 - 2 * f); }
  function mod(a, n) { var m = a % n; return m !== 0 && (m < 0) !== (n < 0) ? m + n : m; }
  function phase(t, period, ph) { return mod(t + (ph || 0), period) / period; }
  function keyed(keys, x) {
    for (var i = 1; i < keys.length; i++) {
      var a = keys[i - 1], b = keys[i];
      if (x <= b[0]) {
        return a[1] === b[1] || b[0] <= a[0] ? a[1] : a[1] + (b[1] - a[1]) * smooth((x - a[0]) / (b[0] - a[0]));
      }
    }
    return keys[keys.length - 1][1];
  }
  function hashed(seed, k, n) {
    var h = (k * 1103515245 + seed * 12345 + 1013904223) % 2147483648;
    return Math.floor(h / 256) % n;
  }
  function turned(ox, oz, yaw) {
    if (!yaw) return [ox, oz];
    var c = Math.cos(yaw), s = Math.sin(yaw);
    return [ox * c + oz * s, -ox * s + oz * c];
  }
  function wrap(a) { return mod(a + Math.PI, TAU) - Math.PI; }
  function dist3(a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); }
  function rising(height) { return Math.sqrt(2 * GRAVITY * Math.max(0, height)); }
  function along(pts, cum, s) {
    if (s <= 0) return pts[0].slice();
    for (var i = 1; i < pts.length; i++) {
      if (s <= cum[i]) {
        var f = (s - cum[i - 1]) / Math.max(1e-6, cum[i] - cum[i - 1]), p = pts[i - 1], q = pts[i];
        return [p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, p[2] + (q[2] - p[2]) * f];
      }
    }
    return pts[pts.length - 1].slice();
  }
  /* The nearest point of a line to ``at``: how far off, how far along, the
     point, and the way the line runs there. */
  function nearest(pts, cum, at) {
    var best = { off: 1e18, at: 0, p: [0, 0, 0], d: [0, 0, 1] };
    for (var i = 1; i < pts.length; i++) {
      var p = pts[i - 1], q = pts[i], d = [q[0] - p[0], q[1] - p[1], q[2] - p[2]];
      var size2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2];
      if (size2 < 1e-9) continue;
      var f = ((at[0] - p[0]) * d[0] + (at[1] - p[1]) * d[1] + (at[2] - p[2]) * d[2]) / size2;
      f = f < 0 ? 0 : (f > 1 ? 1 : f);
      var c = [p[0] + d[0] * f, p[1] + d[1] * f, p[2] + d[2] * f], off = dist3(c, at);
      if (off < best.off - 1e-9) {
        var size = Math.sqrt(size2);
        best = { off: off, at: cum[i - 1] + (cum[i] - cum[i - 1]) * f, p: c, d: [d[0] / size, d[1] / size, d[2] / size] };
      }
    }
    return best;
  }
  function thrown(pos, to, seconds, g, dt) {
    return [(to[0] - pos[0]) / seconds, (to[1] - pos[1]) / seconds + 0.5 * GRAVITY * g * (seconds + dt),
            (to[2] - pos[2]) / seconds];
  }
  function inRect(r, pos) { return r[0] <= pos[0] && pos[0] <= r[1] && r[2] <= pos[2] && pos[2] <= r[3]; }

  // ============================================================ the registry
  function register(kind, def) { KINDS[kind] = def; }
  function look(name, how) { LOOKS[name] = typeof how === 'function' ? { draw: how } : how; }

  /* A number of a machine's -- with what the twist makes of it eased in. */
  function p(m, key, otherwise) {
    var value = m.s[key], own = m.s.twist;
    if (value === undefined || value === null) value = otherwise;
    if (m.mix > 0 && own && own[key] !== undefined) {
      if (m.mix < 1 && typeof value === 'number' && typeof own[key] === 'number') return value + (own[key] - value) * m.mix;
      return m.mix >= 0.5 ? own[key] : value;
    }
    return value;
  }
  function live(m) { return m.twisted || !m.s.tw; }
  function time(m, T) { return T[m.clock]; }
  function pose(m, k, t) { return m.def.pose ? m.def.pose(m, k, t) : null; }

  // ============================================================== machinery
  /* All of a course's machines (extra.machines), told the time by the plugin. */
  function Machinery(extra) {
    this.items = [];
    this.byId = {};
    this.poses = {};
    this.solid = [];
    this.T = { hazard: 0, hammer: 0, laser: 0, beat: 0, rates: [1, 1, 1] };
    this.twisting = [false, -99];
    var self = this;
    (extra.machines || []).forEach(function (spec) {
      var def = KINDS[spec.k];
      if (!def) { if (global.console) console.warn('no machine of kind ' + spec.k); return; }
      var m = { s: spec, id: spec.id, kind: spec.k, def: def, clock: spec.clock || def.clock || 'hammer', bodies: 0,
                twisted: false, mix: 0, st: {}, course: self, box: spec.box || [-1e9, 1e9, -1e9, 1e9, -1e9, 1e9] };
      if (def.init) def.init(m);
      self.items.push(m);
      self.byId[m.id] = m;
    });
    this.items.forEach(function (m) { if (m.def.link) m.def.link(m); });
    this.place(this.T);
  }

  Machinery.prototype.twist = function (on, hazard, since) {
    if (since !== undefined) this.twisting = [on, since];
    else if (on !== this.twisting[0]) this.twisting = [on, hazard];
    var f = smooth((hazard - this.twisting[1]) / TWIST_EASE), mix = on ? f : 1 - f;
    this.items.forEach(function (m) { m.twisted = on; m.mix = mix; });
  };

  /* Every box of a machine at ``t``: [lo, hi, machine, body]. */
  function solids(m, t, poses, out) {
    out = out || [];
    if (!live(m)) return out;
    for (var k = 0; k < m.bodies; k++) {
      var at = pose(m, k, t);
      if (poses) poses[m.id + ':' + k] = at;
      if (!at) continue;
      var shapes = (m.def.shapes ? m.def.shapes(m, k, t) : m.s.body) || [];
      for (var i = 0; i < shapes.length; i++) {
        var s = shapes[i], o = turned(s[0], s[1], at[3]), cx = at[0] + o[0], cz = at[2] + o[1];
        out.push([[cx - s[2] / 2, at[1] + s[4], cz - s[3] / 2], [cx + s[2] / 2, at[1] + s[5], cz + s[3] / 2], m, k]);
      }
    }
    return out;
  }

  Machinery.prototype.place = function (T) {
    var out = [], poses = {};
    this.T = T;
    for (var i = 0; i < this.items.length; i++) {
      var m = this.items[i];
      if (m.bodies) solids(m, time(m, T), poses, out);
    }
    this.poses = poses;
    this.solid = out;
  };

  /* The moving solids as the physics wants them. */
  Machinery.prototype.boxes = function () {
    return this.solid.map(function (b) {
      return { minX: b[0][0], minY: b[0][1], minZ: b[0][2], maxX: b[1][0], maxY: b[1][1], maxZ: b[1][2] };
    });
  };

  /* Where a point that rides body ``k`` has got to between two poses. */
  function moved(a, b, pos) {
    if (!a || !b || dist3(a, b) > LEAP) return null;
    var o = a[3] !== b[3] ? turned(pos[0] - a[0], pos[2] - a[2], b[3] - a[3]) : [pos[0] - a[0], pos[2] - a[2]];
    return [b[0] + o[0], pos[1] + b[1] - a[1], b[2] + o[1]];
  }

  function overlaps(pos, lo, hi, skin) {
    return hi[0] > pos[0] - HALF_W + skin && lo[0] < pos[0] + HALF_W - skin && hi[1] > pos[1] + 0.05 &&
      lo[1] < pos[1] + HEIGHT - skin && hi[2] > pos[2] - HALF_D + skin && lo[2] < pos[2] + HALF_D - skin;
  }

  /* What a body stands on: the moving box its middle is over, or that holds it
     up by an edge with nothing still under it. */
  Machinery.prototype.under = function (body, solid, physics) {
    var pos = body.pos, x = pos[0], y = pos[1], z = pos[2], edge = null;
    for (var i = 0; i < solid.length; i++) {
      var lo = solid[i][0], hi = solid[i][1], off = y - hi[1];
      if (off < -0.3 || off > 0.35 || hi[0] <= x - HALF_W || lo[0] >= x + HALF_W || hi[2] <= z - HALF_D ||
          lo[2] >= z + HALF_D) continue;
      if (lo[0] <= x && x <= hi[0] && lo[2] <= z && z <= hi[2]) return solid[i];
      edge = edge || solid[i];
    }
    if (edge && physics) {
      var still = physics.nearby(x - 0.1, x + 0.1, z - 0.1, z + 0.1);
      for (var j = 0; j < still.length; j++) {
        var b = still[j];
        if (b.minX <= x && x <= b.maxX && b.minZ <= z && z <= b.maxZ && Math.abs(y - b.maxY) < 0.4) return null;
      }
    }
    return edge;
  };

  /* The clocks have moved on to ``T``: so has everything solid, taking your
     body along if it stands on it and pushing it if it is in the way. */
  Machinery.prototype.step = function (T, body, physics, dt, tell) {
    var was = this.solid, before = this.poses;
    this.place(T);
    if (!physics) return;
    physics.moving = null;                 // (against what stays put)
    if (body && (this.solid.length || was.length)) {
      this.carry(body, was, before, physics, dt, tell);
      this.shove(body, before, physics, dt, tell);
    }
    physics.moving = this.boxes();
  };

  Machinery.prototype.carry = function (body, was, before, physics, dt, tell) {
    var on = body.airborne ? null : this.under(body, was, physics), pos = body.pos;
    if (on) {
      var m = on[2], k = on[3], key = m.id + ':' + k, to = moved(before[key], this.poses[key], pos);
      if (!to) on = null;
      else {
        var vx = (to[0] - pos[0]) / dt, vz = (to[2] - pos[2]) / dt;
        pos[1] = to[1];
        if (vx || vz) physics.move({ pos: pos, vel: [vx, 0, vz] }, dt);
        body.drift = [vx, vz];
        var bounce = p(m, 'bounce');
        if (bounce) {
          body.vy = bounce;
          body.airborne = true;
          tell(m, 'bounce', k);
        } else if (body.on !== key) this.say(body, m, 'ride', k, tell);
      }
    } else if (!body.airborne) body.drift = null;
    body.on = on ? on[2].id + ':' + on[3] : null;
  };

  Machinery.prototype.shove = function (body, before, physics, dt, tell) {
    var pos = body.pos;
    for (var i = 0; i < this.solid.length; i++) {
      var lo = this.solid[i][0], hi = this.solid[i][1], m = this.solid[i][2], k = this.solid[i][3];
      if (!overlaps(pos, lo, hi, 0.05)) continue;
      var out = [hi[0] + HALF_W - pos[0], lo[0] - HALF_W - pos[0], hi[2] + HALF_D - pos[2], lo[2] - HALF_D - pos[2]], way = 0;
      for (var j = 1; j < 4; j++) if (Math.abs(out[j]) < Math.abs(out[way])) way = j;
      var brush = Math.abs(out[way]) < BRUSH;       // only an edge of it: aside, not up
      if (!brush && hi[1] - pos[1] <= STEP && !physics.blocked(pos[0], hi[1] + 0.02, pos[2])) {
        pos[1] = hi[1] + 0.02;
        if (body.vy < 0) { body.vy = 0; body.airborne = false; }
        continue;
      }
      var a = before[m.id + ':' + k], b = this.poses[m.id + ':' + k], dx = 0, dz = 0;
      if (a && b && dist3(a, b) <= LEAP) { dx = b[0] - a[0]; dz = b[2] - a[2]; }
      if (!brush && (Math.abs(dx) > 1e-6 || Math.abs(dz) > 1e-6)) {
        way = Math.abs(dx) >= Math.abs(dz) ? (dx > 0 ? 0 : 1) : (dz > 0 ? 2 : 3);
      }
      var vel = [0, 0, 0];
      vel[way < 2 ? 0 : 2] = (out[way] + (out[way] < 0 ? -0.02 : 0.02)) / dt;
      physics.move({ pos: pos, vel: vel }, dt);
      this.say(body, m, 'shove', k, tell);
    }
  };

  /* Something solid took you along or pushed you: said once in a while. */
  Machinery.prototype.say = function (body, m, e, n, tell) {
    var mem = of(body, m), now = this.T.hazard;
    if (now - (mem['said_' + e] === undefined ? -99 : mem['said_' + e]) > 1.5) tell(m, e, n);
    mem['said_' + e] = now;
  };

  function of(body, m) { return body.mem[m.id] || (body.mem[m.id] = {}); }

  /* A body as the machines know it. */
  function makeBody(pos) {
    var body = { pos: pos || [0, 0, 0], vy: 0, airborne: false, speed: 0, wish: [0, 0], look: 0, pitch: 0,
                 letgo: false, shield: false };
    rest(body);
    return body;
  }
  function rest(body, keep) {
    body.push = [0, 0]; body.g = 1; body.legs = 1; body.fling = null; body.drift = null; body.on = null;
    if (!keep) body.mem = {};
  }
  function carried(body) {
    var x = body.push[0], z = body.push[1];
    if (body.fling) { x += body.fling.v[0]; z += body.fling.v[1]; }
    if (body.airborne && body.drift) { x += body.drift[0]; z += body.drift[1]; }
    return [x, z];
  }

  /* One step of what the machines do to a body (the same as Machinery.act in
     sky_machines.py): what is left for the plugin is {knock, back, m}. */
  Machinery.prototype.act = function (body, dt, tell) {
    var T = this.T, pos = body.pos, px = 0, pz = 0, g = 1, legs = 1, vy = null, knock = null, f = body.fling;
    if (f) {
      f.left -= dt;
      f.age += dt;
      if (f.left <= 0 || (!body.airborne && f.age > 0.12)) body.fling = null;
    }
    for (var i = 0; i < this.items.length; i++) {
      var m = this.items[i], b = m.box;
      if (!m.def.touch) continue;
      if (!(b[0] <= pos[0] && pos[0] <= b[1] && b[2] <= pos[1] && pos[1] <= b[3] && b[4] <= pos[2] && pos[2] <= b[5])) {
        var held = body.mem[m.id];
        if (!held || held.held === undefined || held.held === null) continue;
      }
      if (!live(m)) continue;
      var fx = m.def.touch(m, body, time(m, T), dt);
      if (!fx || (body.shield && (fx.back || fx.knock))) continue;
      if (fx.e) tell(m, fx.e, fx.n, fx);
      if (fx.back) return { back: fx.back, m: m };
      if (fx.fling) {
        body.fling = { v: [fx.fling[0], fx.fling[2]], left: fx.fling[3], age: 0, g: fx.g === undefined ? 1 : fx.g,
                       legs: fx.legs === undefined ? FLING_LEGS : fx.legs };
        vy = fx.fling[1];
        continue;
      }
      if (fx.push) { px += fx.push[0]; pz += fx.push[1]; }
      if (fx.vy !== undefined && fx.vy !== null) vy = vy === null ? fx.vy : Math.max(vy, fx.vy);
      g *= fx.g === undefined ? 1 : fx.g;
      legs = Math.min(legs, fx.legs === undefined ? 1 : fx.legs);
      if (fx.knock) knock = { knock: fx.knock, m: m };
    }
    f = body.fling;
    if (f) { g *= f.g; legs = Math.min(legs, f.legs); }
    body.push = [px, pz];
    body.g = g;
    body.legs = legs;
    if (vy !== null) { body.vy = vy; body.airborne = true; }
    return knock;
  };

  Machinery.prototype.state = function (data, ctx) {
    var self = this;
    Object.keys(data || {}).forEach(function (id) {
      var m = self.byId[id];
      if (m && m.def.state) m.def.state(m, data[id], ctx);
    });
  };
  Machinery.prototype.snap = function (data, ctx) {
    var self = this;
    this.items.forEach(function (m) { if (m.def.snap) m.def.snap(m, (data || {})[m.id], ctx); });
  };
  Machinery.prototype.heard = function (m, e, msg, ctx) {
    if (!m) return;
    var own = LOOKS[m.s.look], said = own && own.heard ? own.heard(m, e, msg, ctx) : undefined;
    if (said !== true && m.def.heard) m.def.heard(m, e, msg, ctx);
  };
  Machinery.prototype.use = function (body, ctx) {
    return this.items.some(function (m) { return !!(m.def.use && m.def.use(m, body, ctx)); });
  };
  Machinery.prototype.prompt = function (body) {
    for (var i = 0; i < this.items.length; i++) {
      var said = this.items[i].def.prompt && this.items[i].def.prompt(this.items[i], body);
      if (said) return said;
    }
    return '';
  };

  // ========================================================= the stock kinds
  // (the same sums as app/game/worlds/sky_machines_stock.py: keep them in step)
  var R = global.Rigs;

  function colours(m) { return m.s.c || ['#c8a060', '#7a4a2a', '#ffe8a0', '#6a5a4a']; }
  function mix(a, b, f) {
    function part(h, i) { return parseInt(h.substr(1 + i * 2, 2), 16); }
    var out = '#';
    for (var i = 0; i < 3; i++) out += ('0' + Math.round(part(a, i) + (part(b, i) - part(a, i)) * f).toString(16)).slice(-2);
    return out;
  }
  function frameOf(m, k, t) {
    var at = pose(m, k, t);
    return at ? R.frame([at[0], at[1], at[2]], at[3], 1) : null;
  }
  function play(ctx, name, at, vol) { if (ctx && ctx.sound) ctx.sound(name, at, vol); }
  function where(ctx, msg) { return ctx && ctx.playerPos ? ctx.playerPos(msg.id) : null; }

  // ------------------------------------------------------------------ mover
  register('mover', {
    clock: 'hammer',
    init: function (m) { m.bodies = m.s.n || 1; m.len = m.s.cum[m.s.cum.length - 1]; },
    place: function (m, k, t) {
      var s = m.s, u = mod(t + (s.ph || 0) + k * s.period / m.bodies, s.period);
      for (var i = 0; i < s.plan.length; i++) {
        var r = s.plan[i];
        if (u <= r[1]) {
          if (r[2] === r[3]) return r[2];
          var f = (u - r[0]) / (r[1] - r[0]);
          return r[2] + (r[3] - r[2]) * (s.ease ? smooth(f) : f);
        }
      }
      return s.plan[s.plan.length - 1][3];
    },
    pose: function (m, k, t) {
      var s = m.s, at = this.place(m, k, t), q = along(s.pts, s.cum, at), yaw = 0;
      if (s.turn) {
        var a = along(s.pts, s.cum, mod(at - 2.5, m.len)), b = along(s.pts, s.cum, mod(at + 2.5, m.len));
        yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
      }
      if (s.bob) q[1] += p(m, 'bob') * Math.sin(2 * Math.PI * t / s.bobp + k * 1.7);
      return [q[0], q[1], q[2], yaw];
    },
    draw: function (pen, m, t) {
      var c = colours(m), s = m.s;
      for (var k = 0; k < m.bodies; k++) {
        var f = frameOf(m, k, t);
        if (!f) continue;
        var press = m.st.bounced && m.st.bounced[k] ? Math.max(0, 1 - (t - m.st.bounced[k]) * 3) : 0;
        if (s.bounce) {
          // a springy one: a cushion that squashes under whoever lands on it
          var w0 = s.size[0], d0 = s.size[2], h0 = s.size[1] + 1.4 - press;
          pen.part(f, 'sph', [0, -h0 / 2, 0], [w0 * 1.12 + press, h0, d0 * 1.12 + press], c[0], { m: 'glass', a: 0.9 });
          pen.part(f, 'cyl', [0, -0.12, 0], [w0 * 0.8, 0.2, d0 * 0.8], c[2], { m: 'neon', a: 0.6 });
          continue;
        }
        s.body.forEach(function (b, i) {
          pen.part(f, 'box', [b[0], (b[4] + b[5]) / 2, b[1]], [b[2], b[5] - b[4], b[3]], i % 2 ? mix(c[0], c[1], 0.15) : c[0], { st: 1 });
        });
        if (s.body.length === 1) {
          var w = s.size[0], h = s.size[1], d = s.size[2];
          pen.part(f, 'box', [0, -0.3, d / 2 + 0.1], [w + 0.4, 0.6, 0.2], c[1]);
          pen.part(f, 'box', [0, -0.3, -d / 2 - 0.1], [w + 0.4, 0.6, 0.2], c[1]);
          pen.part(f, 'box', [w / 2 + 0.1, -0.3, 0], [0.2, 0.6, d], c[1]);
          pen.part(f, 'box', [-w / 2 - 0.1, -0.3, 0], [0.2, 0.6, d], c[1]);
          pen.part(f, 'box', [0, -h - 0.5, 0], [w * 0.7, 1.0, d * 0.7], c[3]);
          for (var q = -1; q <= 1; q += 2) {
            pen.part(f, 'sph', [q * (w / 2 - 0.6), -h - 0.3, d / 2 - 0.6], [0.7, 0.7, 0.7], c[2], { m: 'neon' });
            pen.part(f, 'sph', [q * (w / 2 - 0.6), -h - 0.3, -d / 2 + 0.6], [0.7, 0.7, 0.7], c[2], { m: 'neon' });
          }
        }
      }
    },
    heard: function (m, e, msg, ctx) {
      if (e === 'bounce') {
        (m.st.bounced = m.st.bounced || {})[msg.n || 0] = msg.t;
        play(ctx, 'sm_bounce', where(ctx, msg), 0.8);
      } else if (e === 'ride' && msg.me) play(ctx, 'sm_board', where(ctx, msg), 0.5);
    }
  });

  // --------------------------------------------------------- slats, drawers
  register('slats', {
    clock: 'hammer',
    init: function (m) { m.bodies = m.s.slats.length; },
    offset: function (m, k, t) {
      var s = m.s;
      return keyed(p(m, 'keys'), phase(t, s.period, (s.ph || 0) + s.slats[k][4] * s.period / s.groups));
    },
    pose: function (m, k, t) {
      var q = m.s.slats[k];
      return [q[0], m.s.y + this.offset(m, k, t), q[1], 0];
    },
    shapes: function (m, k) {
      var q = m.s.slats[k];
      return [[0, 0, q[2], q[3], -m.s.h, 0]];
    },
    draw: function (pen, m, t) {
      var c = colours(m), s = m.s;
      for (var k = 0; k < m.bodies; k++) {
        var f = frameOf(m, k, t), q = s.slats[k], level = Math.abs(f.p[1] - s.y) < 0.2;
        pen.part(f, 'box', [0, -s.h / 2, 0], [q[2], s.h, q[3]], q[4] % 2 ? mix(c[0], c[1], 0.3) : c[0], { st: 1 });
        pen.part(f, 'box', [0, 0.05, 0], [q[2] * 0.25, 0.1, q[3] - 0.6], c[2], { m: level ? 'neon' : undefined, a: level ? 0.8 : 0.35 });
        for (var e = -1; e <= 1; e += 2) {
          var x = s.axis === 'z' ? e * (q[2] / 2 - 0.3) : 0, z = s.axis === 'z' ? 0 : e * (q[3] / 2 - 0.3);
          pen.part(f, 'box', [x, 9, z], [0.14, 18, 0.14], c[3]);
          pen.part(f, 'cyl', [x, 0.3, z], [0.6, 0.6, 0.6], c[1]);
        }
      }
    }
  });

  register('drawers', {
    clock: 'hammer',
    init: function (m) { m.bodies = m.s.drawers.length; },
    out: function (m, k, t) {
      return keyed(p(m, 'keys'), phase(t, m.s.period, (m.s.ph || 0) + m.s.drawers[k][5]));
    },
    pose: function (m, k, t) {
      var s = m.s, q = s.drawers[k], back = (1 - this.out(m, k, t)) * s.reach;
      return [q[0] - s.dir[0] * back, q[1], q[2] - s.dir[1] * back, 0];
    },
    shapes: function (m, k) {
      var q = m.s.drawers[k];
      return [[0, 0, q[3], q[4], -m.s.h, 0]];
    },
    draw: function (pen, m, t) {
      var c = colours(m), s = m.s, yaw = Math.atan2(s.dir[0], s.dir[1]);
      for (var k = 0; k < m.bodies; k++) {
        var at = pose(m, k, t), q = s.drawers[k], f = R.frame([at[0], at[1], at[2]], yaw, 1);
        var side = Math.abs(s.dir[0]) > 0.5, w = side ? q[4] : q[3], d = side ? q[3] : q[4];
        pen.part(f, 'box', [0, -s.h / 2, 0], [w, s.h, d], c[0], { st: 1 });
        // its front, a label and a handle
        pen.part(f, 'box', [0, -s.h / 2 - 0.1, d / 2 + 0.16], [w + 0.6, s.h + 0.6, 0.3], c[1]);
        pen.part(f, 'box', [0, -s.h / 2 + 0.35, d / 2 + 0.34], [w * 0.4, 0.6, 0.06], '#fffaf0');
        pen.part(f, 'box', [0, -s.h / 2 - 0.45, d / 2 + 0.6], [w * 0.3, 0.25, 0.3], c[2], { m: 'metal' });
      }
    }
  });

  // ------------------------------------------------------------------ spout
  register('spout', {
    clock: 'beat',
    link: function (m) {
      m.host = m.s.on ? m.course.byId[m.s.on[0]] : null;
      if (m.host) m.clock = m.host.clock;
    },
    foot: function (m, t) {
      if (!m.host) return m.s.p;
      var on = m.s.on, at = pose(m.host, on[1], t), o = turned(on[2], on[4], at[3]);
      return [at[0] + o[0], at[1] + on[3], at[2] + o[1]];
    },
    blowing: function (m, t) {
      var x = phase(t, m.s.period, m.s.ph) / p(m, 'on_for');
      return x < 1 ? x : -1;
    },
    touch: function (m, body, t) {
      var f = this.foot(m, t), pos = body.pos, mem = of(body, m);
      if (this.blowing(m, t) < 0) { mem.up = false; return null; }
      var rise = p(m, 'rise');
      if (Math.hypot(pos[0] - f[0], pos[2] - f[2]) > m.s.r || !(f[1] - 1 < pos[1] && pos[1] < f[1] + rise + 1)) return null;
      var fx = { vy: Math.min(rising(f[1] + rise - pos[1]), 60), g: 0 };
      if (!mem.up) { mem.up = true; fx.e = 'spout'; }
      return fx;
    },
    draw: function (pen, m, t, ctx) {
      var f = R.frame(this.foot(m, t), 0, 1), c = colours(m), r = m.s.r, rise = p(m, 'rise');
      var x = phase(t, m.s.period, m.s.ph), on = p(m, 'on_for'), water = m.s.water || '#8ad8ff', foam = '#f4fcff';
      pen.part(f, 'torus', [0, 0.25, 0], [r * 2.3, 1.2, r * 2.3], c[1]);
      if (x < on) {
        // the jet: up quickly, held, let fall at the end
        var k = Math.min(1, x / on * 6) * (x > on * 0.86 ? (on - x) / (on * 0.14) : 1), h = Math.max(0.6, rise * k);
        pen.part(f, 'cyl', [0, h / 2, 0], [r * 1.3, h, r * 1.3], water, { m: 'glass', a: 0.6 });
        pen.part(f, 'cyl', [0, h / 2, 0], [r * 0.7, h, r * 0.7], foam, { a: 0.7 });
        pen.part(f, 'sph', [0, h, 0], [r * 2.6, 1.8 + Math.sin(t * 17) * 0.3, r * 2.6], foam, { a: 0.8 });
        for (var i = 0; i < 9; i++) {
          var u = (t * 1.6 + i / 9) % 1, a = i * 2.4 + Math.floor(t * 1.6 + i / 9), out = r * (0.7 + u * 1.7);
          pen.part(f, 'box', [Math.cos(a) * out, h + 1 + u * 2 - u * u * 9, Math.sin(a) * out], [0.35, 0.35, 0.35], foam, { a: 1 - u });
        }
      } else {
        // simmering: harder the nearer it comes to going off
        var soon = clamp(1 - (1 - x) * m.s.period / 1.0, 0, 1);
        for (var b = 0; b < 5; b++) {
          var v = (t * (0.7 + soon * 2) + b / 5) % 1, q = b * 2.51;
          pen.part(f, 'sph', [Math.cos(q) * r * 0.5, 0.2 + v * (0.8 + soon * 2.6), Math.sin(q) * r * 0.5],
                   [0.4 + soon * 0.5, 0.4 + soon * 0.5, 0.4 + soon * 0.5], foam, { a: (1 - v) * (0.5 + soon * 0.5) });
        }
        if (soon > 0) pen.part(f, 'cyl', [0, 0.35, 0], [r * 1.7, 0.1, r * 1.7], c[2], { m: 'neon', a: soon * 0.8 });
      }
      var blow = Math.floor((t + (m.s.ph || 0)) / m.s.period);
      if (x < on && m.st.blow !== blow) { m.st.blow = blow; play(ctx, 'sm_spout', f.p, 0.6); }
    },
    heard: function (m, e, msg, ctx) { if (e === 'spout' && msg.me) play(ctx, 'sm_whoosh', where(ctx, msg), 0.8); }
  });

  // ------------------------------------------------------------------- gaze
  register('gaze', {
    clock: 'beat',
    lid: function (m, t) {
      if (m.s.sweep) return 1;
      var x = phase(t, m.s.period, m.s.ph), shut = p(m, 'shut'), wake = p(m, 'wake');
      if (x < shut) return x > 0.04 ? 0 : 1 - x / 0.04;
      if (x < shut + wake) {
        var f = (x - shut) / wake;
        return 0.35 * f + 0.15 * Math.pow(Math.sin(f * 9 * Math.PI), 2) * f;
      }
      return Math.min(1, 0.35 + (x - shut - wake) / 0.02);
    },
    staring: function (m, t) {
      var x = phase(t, m.s.period, m.s.ph) - p(m, 'shut') - p(m, 'wake');
      return x >= 0 ? x * m.s.period : -1;
    },
    facing: function (m, t) {
      var w = p(m, 'sweep');
      return w[1] + (w[2] - w[1]) * (0.5 - 0.5 * Math.cos(2 * Math.PI * phase(t, m.s.period, m.s.ph)));
    },
    sees: function (m, pos) {
      var s = m.s;
      if (!inRect(s.rect, pos) || pos[1] < s.y0 || pos[1] > s.y1) return false;
      return !(s.covers || []).some(function (c) { return inRect(c, pos); });
    },
    watches: function (m, pos, t) {
      if (!this.sees(m, pos)) return false;
      if (!m.s.sweep) return this.staring(m, t) >= 0;
      var eye = m.s.eyes[0];
      return Math.abs(wrap(Math.atan2(pos[0] - eye[0], pos[2] - eye[2]) - this.facing(m, t))) < p(m, 'sweep')[0];
    },
    touch: function (m, body, t, dt) {
      var mem = of(body, m);
      if (!this.watches(m, body.pos, t)) { mem.for = 0; mem.frozen = false; return null; }
      mem.for = (mem.for || 0) + dt;
      if (mem.for <= p(m, 'grace_for', 0.45)) return null;
      if (body.speed > 2 || (body.airborne && body.vy > 4)) {
        mem.for = 0;
        return { back: m.s.back || true, e: 'gazed' };
      }
      mem.frozen = true;
      return null;
    },
    draw: function (pen, m, t, ctx) {
      var s = m.s, self = this, lid = this.lid(m, t), c = colours(m), sweep = s.sweep ? p(m, 'sweep') : null;
      s.eyes.forEach(function (e) {
        var f = R.frame([e[0], e[1], e[2]], sweep ? self.facing(m, t) : e[3], 1);
        for (var q = -1; q <= 1; q += 2) {
          // an eye: the white, the iris, the pupil, and the lids over them
          pen.part(f, 'sph', [q * 2.6, 0, 0], [4.4, 4.4, 3.4], '#fff6d8', { m: lid > 0.9 ? 'neon' : undefined });
          pen.part(f, 'sph', [q * 2.6, 0, 1.0], [2.8, 2.8, 2.0], '#ffb020', { m: lid > 0.9 ? 'neon' : undefined });
          pen.part(f, 'sph', [q * 2.6, 0, 1.75], [1.4, 1.4, 0.9], '#14100c');
          if (lid < 0.99) {
            var shut = 1 - lid;
            pen.part(f, 'box', [q * 2.6, 2.4 - shut * 1.25, 0.5], [4.7, 0.2 + shut * 2.5, 3.9], c[3]);
            pen.part(f, 'box', [q * 2.6, -2.4 + shut * 1.15, 0.5], [4.7, 0.2 + shut * 2.3, 3.9], c[3]);
          }
        }
      });
      // where they are looking, on the ground: a warning first, then their stare
      var y = s.y0 + 3.08, stare = sweep ? 1 : (this.staring(m, t) >= 0 ? 1 : lid * 0.6), r = s.rect;
      if (sweep) {
        var eye = s.eyes[0], look = this.facing(m, t);
        for (var i = -4; i <= 4; i++) {
          var a = look + i / 4 * sweep[0];
          for (var d = 6; d < 70; d += 4) {
            var x = eye[0] + Math.sin(a) * d, z = eye[2] + Math.cos(a) * d;
            if (x > r[0] && x < r[1] && z > r[2] && z < r[3]) {
              pen.part(R.frame([x, y, z], a, 1), 'box', [0, 0, 0], [d * sweep[0] / 4 + 0.1, 0.06, 3.6], '#ffb020', { m: 'neon', a: 0.3 });
            }
          }
        }
      } else if (stare > 0.02) {
        pen.part(R.frame([(r[0] + r[1]) / 2, y, (r[2] + r[3]) / 2], 0, 1), 'box', [0, 0, 0], [r[1] - r[0], 0.06, r[3] - r[2]],
                 stare >= 1 ? '#ff5a3a' : '#ffb020', { m: 'neon', a: 0.12 + 0.14 * stare });
      }
      var beat = Math.floor((t + (s.ph || 0)) / s.period), open = !sweep && this.staring(m, t) >= 0;
      if (open && m.st.beat !== beat) { m.st.beat = beat; play(ctx, 'sm_stare', s.eyes[0], 0.9); }
    },
    heard: function (m, e, msg, ctx) {
      if (e !== 'gazed') return;
      play(ctx, 'sm_gust', where(ctx, msg), 0.9);
      if (msg.me && ctx.toast) ctx.toast('It saw you move! Blown back', 'bad');
    }
  });

  // ------------------------------------------------------------------ walls
  register('walls', {
    clock: 'laser',
    init: function (m) {
      var s = m.s;
      m.ax = Math.abs(s.b[0] - s.a[0]) >= Math.abs(s.b[2] - s.a[2]) ? 0 : 2;
      m.bodies = Math.ceil(s.travel / s.period) + 1;
    },
    wave: function (m, k, t) {
      var u = t + (m.s.ph || 0), now = Math.floor(u / m.s.period), j = now - mod(now - k, m.bodies);
      return [j, u - j * m.s.period];
    },
    pose: function (m, k, t) {
      var s = m.s, age = this.wave(m, k, t)[1];
      if (age > s.travel) return null;
      var f = age / s.travel;
      return [s.a[0] + (s.b[0] - s.a[0]) * f, s.a[1], s.a[2] + (s.b[2] - s.a[2]) * f, 0];
    },
    cut: function (m, k, t) { return m.s.cuts[mod(this.wave(m, k, t)[0], m.s.cuts.length)]; },
    shapes: function (m, k, t) {
      var th = m.s.th;
      return this.cut(m, k, t).bricks.map(function (b) {
        return m.ax === 0 ? [0, (b[0] + b[1]) / 2, th, b[1] - b[0], b[2], b[3]] : [(b[0] + b[1]) / 2, 0, b[1] - b[0], th, b[2], b[3]];
      });
    },
    draw: function (pen, m, t, ctx) {
      var c = colours(m), s = m.s, w = s.w, way = m.ax === 0 ? Math.PI / 2 : 0;
      for (var k = 0; k < m.bodies; k++) {
        var at = pose(m, k, t);
        if (!at) continue;
        var f = R.frame([at[0], at[1], at[2]], 0, 1), cut = this.cut(m, k, t), age = this.wave(m, k, t)[1];
        var grow = Math.min(1, age / 0.25);        // up out of the floor as it sets off
        this.shapes(m, k, t).forEach(function (b, i) {
          pen.part(f, 'box', [b[0], (b[4] + b[5]) / 2 * grow, b[1]], [b[2], (b[5] - b[4]) * grow, b[3]], i % 2 ? mix(c[0], c[1], 0.12) : c[0], { st: 1 });
        });
        // a lit edge round every hole
        cut.holes.forEach(function (h) {
          var u = (h[0] + h[1]) / 2, v0 = h[2], v1 = Math.min(h[3], s.h), g = R.child(f, m.ax === 0 ? [0, 0, u] : [u, 0, 0], 0, way, 0);
          var span = h[1] - h[0], z = s.th + 0.14;
          pen.part(g, 'box', [-span / 2 + 0.14, (v0 + v1) / 2, 0], [0.28, v1 - v0, z], c[2], { m: 'neon' });
          pen.part(g, 'box', [span / 2 - 0.14, (v0 + v1) / 2, 0], [0.28, v1 - v0, z], c[2], { m: 'neon' });
          if (v1 < s.h - 0.05) pen.part(g, 'box', [0, v1 - 0.14, 0], [span, 0.28, z], c[2], { m: 'neon' });
          if (v0 > 0.05) pen.part(g, 'box', [0, v0 + 0.14, 0], [span, 0.28, z], c[2], { m: 'neon' });
        });
        pen.part(f, 'box', [0, s.h * grow + 0.25, 0], m.ax === 0 ? [s.th + 0.4, 0.5, w] : [w, 0.5, s.th + 0.4], c[1]);
      }
      var wave = Math.floor((t + (s.ph || 0)) / s.period);
      if (m.st.wave !== wave) { m.st.wave = wave; play(ctx, 'sm_rumble', s.a, 0.6); }
    },
    heard: function (m, e, msg, ctx) { if (e === 'shove') play(ctx, 'sm_shove', where(ctx, msg), 0.8); }
  });

  // ------------------------------------------------------------------- orbs
  register('orbs', {
    clock: 'hazard',
    blue: function (m, i, t) {
      var h = m.s.hold;
      return !h || phase(t, h[0], (m.s.ph || 0) - i * h[2] * h[0]) < h[1];
    },
    after: function (m, i) {
      var q = m.s.pts[i + 1];
      return q ? [q[0], q[1] - MIDDLE, q[2]] : m.s.land;
    },
    throws: function (m, body, i, dt) {
      var mem = of(body, m), hop = m.s.hops[i], seconds = hop[0] / p(m, 'haste', 1);
      var v = thrown(body.pos, this.after(m, i), seconds, hop[1], dt);
      mem.last = i;
      mem.cool = 0.9;
      return { fling: [v[0], v[1], v[2], seconds + 0.3], g: hop[1], e: 'orb', n: i };
    },
    touch: function (m, body, t, dt) {
      var mem = of(body, m), pts = m.s.pts, pos = body.pos;
      mem.cool = Math.max(0, (mem.cool || 0) - dt);
      if (mem.held !== undefined && mem.held !== null) {
        if (this.blue(m, mem.held, t)) {
          var q = pts[mem.held];
          return { push: [clamp((q[0] - pos[0]) * 8, -26, 26), clamp((q[2] - pos[2]) * 8, -26, 26)],
                   vy: clamp((q[1] - MIDDLE - pos[1]) * 8, -26, 26), g: 0, legs: 0 };
        }
        var was = mem.held;
        mem.held = null;
        return this.throws(m, body, was, dt);
      }
      for (var i = 0; i < pts.length; i++) {
        if (i === mem.last && mem.cool > 0) continue;
        if (!(Math.hypot(pos[0] - pts[i][0], pos[2] - pts[i][2]) < m.s.r + 1 &&
              Math.abs(pos[1] + MIDDLE - pts[i][1]) < m.s.r + 2.4)) continue;
        if (!m.s.hold) return this.throws(m, body, i, dt);
        if (this.blue(m, i, t)) {
          mem.held = mem.last = i;
          return { push: [0, 0], vy: 0, g: 0, legs: 0, e: 'grab', n: i };
        }
      }
      return null;
    },
    draw: function (pen, m, t) {
      var c = colours(m), s = m.s, self = this;
      s.pts.forEach(function (q, i) {
        var to = self.after(m, i), dx = to[0] - q[0], dy = to[1] + MIDDLE - q[1], dz = to[2] - q[2];
        var yaw = Math.atan2(dx, dz), pitch = Math.atan2(dy, Math.hypot(dx, dz)), age = t - ((m.st.hit || {})[i] || -9);
        var beat = 1 + 0.06 * Math.sin(t * 3 + i * 1.3) + 0.5 * Math.max(0, 1 - age * 3), D = s.r * 2 * beat;
        var f = R.frame(q, 0, 1), aim = R.child(f, [0, 0, 0], 0, yaw, 0);
        if (s.hold) {
          // a horseshoe magnet: blue while it catches, red as it throws
          var blue = self.blue(m, i, t), col = blue ? '#3a8aff' : '#ff4a3a';
          pen.part(aim, 'box', [-s.r * 0.8, 0, 0], [s.r * 0.5, s.r * 2, s.r * 0.7], col, { m: 'metal' });
          pen.part(aim, 'box', [s.r * 0.8, 0, 0], [s.r * 0.5, s.r * 2, s.r * 0.7], col, { m: 'metal' });
          pen.part(aim, 'box', [0, s.r * 0.8, 0], [s.r * 1.2, s.r * 0.5, s.r * 0.7], col, { m: 'metal' });
          pen.part(aim, 'box', [-s.r * 0.8, -s.r * 1.1, 0], [s.r * 0.52, s.r * 0.4, s.r * 0.72], '#e8ecf0', { m: 'metal' });
          pen.part(aim, 'box', [s.r * 0.8, -s.r * 1.1, 0], [s.r * 0.52, s.r * 0.4, s.r * 0.72], '#e8ecf0', { m: 'metal' });
          pen.part(f, 'sph', [0, 0, 0], [D * 1.5, D * 1.5, D * 1.5], col, { m: 'glass', a: blue ? 0.22 : 0.1 });
        } else {
          pen.part(f, 'sph', [0, 0, 0], [D, D, D], c[2], { m: 'glass', a: 0.45 });
          pen.part(f, 'sph', [0, 0, 0], [D * 0.55, D * 0.55, D * 0.55], c[2], { m: 'neon', a: 0.9 });
        }
        // its arrow, and sparks along the way it throws
        var arrow = R.child(aim, [0, 0, 0], -pitch, 0, 0);
        pen.part(arrow, 'box', [0, 0, s.r + 0.9], [0.45, 0.45, 1.6], c[1]);
        pen.part(R.child(arrow, [0, 0, s.r + 2.1], Math.PI / 2, 0, 0), 'cone', [0, 0, 0], [1.4, 1.2, 1.4], c[1]);
        for (var k = 0; k < 4; k++) {
          var u = (t * 0.7 + k / 4) % 1, hop = s.hops[i][0], lift = 0.5 * GRAVITY * s.hops[i][1] * hop * hop * u * (1 - u);
          pen.part(R.frame([q[0] + dx * u, q[1] + dy * u + lift, q[2] + dz * u], t, 1), 'box', [0, 0, 0], [0.3, 0.3, 0.3], c[2],
                   { m: 'neon', a: 0.7 * Math.sin(u * Math.PI) });
        }
      });
    },
    heard: function (m, e, msg, ctx) {
      (m.st.hit = m.st.hit || {})[msg.n || 0] = msg.t;
      play(ctx, e === 'grab' ? 'sm_grab' : 'sm_orb', m.s.pts[msg.n || 0], 0.9);
    }
  });

  // ---------------------------------------------------------------- current
  register('current', {
    clock: 'beat',
    running: function (m, t) { return !m.s.period || phase(t, m.s.period, m.s.ph) < p(m, 'on_for', 1); },
    touch: function (m, body, t, dt) {
      var s = m.s, mem = of(body, m), pos = body.pos;
      mem.cool = Math.max(0, (mem.cool || 0) - dt);
      if (mem.cool > 0 || !this.running(m, t)) { mem.in = false; return null; }
      var mid = [pos[0], pos[1] + MIDDLE, pos[2]], q = nearest(s.pts, s.cum, mid);
      if (q.off > s.r + (mem.in ? 0.8 : 0)) { mem.in = false; return null; }
      var v = p(m, 'v');
      if (q.at > s.cum[s.cum.length - 1] - Math.max(1, v * dt)) {
        mem.in = false;
        mem.cool = 1;
        var u = thrown(pos, s.land, s.out, 1, dt);
        return { fling: [u[0], u[1], u[2], s.out + 0.3] };
      }
      var pull = [(q.p[0] - mid[0]) * 3, (q.p[1] - mid[1]) * 3, (q.p[2] - mid[2]) * 3];
      var size = Math.sqrt(pull[0] * pull[0] + pull[1] * pull[1] + pull[2] * pull[2]);
      if (size > 10) pull = pull.map(function (w) { return w * 10 / size; });
      var fx = { push: [q.d[0] * v + pull[0], q.d[2] * v + pull[2]], vy: q.d[1] * v + pull[1], g: 0, legs: 0.35 };
      if (!mem.in) { mem.in = true; fx.e = 'swept'; }
      return fx;
    },
    draw: function (pen, m, t) {
      var c = colours(m), s = m.s, L = s.cum[s.cum.length - 1], on = this.running(m, t), a = on ? 1 : 0.25;
      if (!s.quiet) {
        // hoops along the way
        for (var h = 0; h <= L; h += 9) {
          var q = along(s.pts, s.cum, h), n = along(s.pts, s.cum, Math.min(L, h + 0.6)), b = along(s.pts, s.cum, Math.max(0, h - 0.6));
          var yaw = Math.atan2(n[0] - b[0], n[2] - b[2]), pitch = Math.atan2(n[1] - b[1], Math.hypot(n[0] - b[0], n[2] - b[2]));
          pen.part(R.child(R.frame(q, yaw, 1), [0, 0, 0], Math.PI / 2 - pitch, 0, 0), 'torus', [0, 0, 0], [s.r * 2, 1.0, s.r * 2], c[2],
                   { m: 'neon', a: 0.4 * a });
        }
      }
      // bubbles and streaks racing down it
      var count = Math.min(70, Math.round(L * 0.8)), v = p(m, 'v');
      for (var i = 0; i < count; i++) {
        var u = mod(t * v * (0.8 + 0.4 * R.hash(i)) * (on ? 1 : 0.1) + R.hash(i * 3.3) * L, L), at = along(s.pts, s.cum, u);
        var th = R.hash(i * 5.7) * TAU + t * 1.5, rr = s.r * Math.sqrt(R.hash(i * 2.1)) * 0.9, z = 0.25 + R.hash(i * 7.9) * 0.55;
        pen.part(R.frame([at[0] + Math.cos(th) * rr, at[1] + Math.sin(th) * rr, at[2] + Math.cos(th * 0.7) * rr * 0.6], 0, 1), 'sph', [0, 0, 0],
                 [z, z, z], i % 3 ? c[2] : '#ffffff', { m: 'glass', a: 0.65 * a });
      }
    },
    heard: function (m, e, msg, ctx) { if (e === 'swept') play(ctx, 'sm_stream', where(ctx, msg), msg.me ? 0.9 : 0.5); }
  });

  // ----------------------------------------------------------------- magnet
  var POLE = { '1': '#ff4a3a', '-1': '#3a8aff', '0': '#8a8e98' };
  register('magnet', {
    clock: 'beat',
    pole: function (m, t) {
      var x = phase(t, m.s.period, m.s.ph), beats = p(m, 'beats');
      for (var i = 0; i < beats.length; i++) if (x < beats[i][0]) return beats[i][1];
      return beats[beats.length - 1][1];
    },
    touch: function (m, body, t) {
      var s = m.s, pos = body.pos, mem = of(body, m), pole = this.pole(m, t);
      if (!pole || pos[1] < s.y0 || pos[1] > s.y1) return null;
      var f = p(m, 'f') * pole, push;
      if (s.rect) {
        if (!inRect(s.rect, pos)) return null;
        push = [s.dir[0] * f, s.dir[1] * f];
      } else {
        var dx = pos[0] - s.p[0], dz = pos[2] - s.p[2], d = Math.hypot(dx, dz);
        if (d > s.r || (d < 0.8 && pole < 0) || d < 1e-6) return null;
        f *= 1 - 0.6 * d / s.r;
        push = [dx / d * f, dz / d * f];
      }
      var fx = { push: push };
      if (pole < 0 && s.g !== undefined && s.g !== null) fx.g = s.g;
      if (mem.pole !== pole) { mem.pole = pole; fx.e = 'pull'; fx.n = pole; }
      return fx;
    },
    draw: function (pen, m, t, ctx) {
      var s = m.s, pole = this.pole(m, t), col = POLE[pole], y = s.p[1];
      if (!s.rect) {
        // a horseshoe standing on end, its poles towards you, humming
        var f = R.frame(s.p, s.yaw || 0, 1), hum = pole ? Math.sin(t * 50) * 0.04 : 0;
        pen.part(f, 'box', [-1.7 + hum, 2.6, 0], [1.2, 5.2, 1.6], col, { m: 'metal' });
        pen.part(f, 'box', [1.7 + hum, 2.6, 0], [1.2, 5.2, 1.6], col, { m: 'metal' });
        pen.part(f, 'box', [hum, 0.7, 0], [2.2, 1.4, 1.6], col, { m: 'metal' });
        pen.part(f, 'box', [-1.7 + hum, 5.7, 0], [1.24, 1.0, 1.64], '#e8ecf0', { m: 'metal' });
        pen.part(f, 'box', [1.7 + hum, 5.7, 0], [1.24, 1.0, 1.64], '#e8ecf0', { m: 'metal' });
      }
      if (pole && s.rect) {
        // chevrons marching the way it works
        var cx = (s.rect[0] + s.rect[1]) / 2, cz = (s.rect[2] + s.rect[3]) / 2, w = s.rect[1] - s.rect[0], d = s.rect[3] - s.rect[2];
        var ax = Math.abs(s.dir[0]) > 0.5, span = ax ? w : d, wide = (ax ? d : w) * 0.7, yaw = Math.atan2(s.dir[0], s.dir[1]);
        for (var i = 0; i < span / 4; i++) {
          var u = mod(i * 4 + t * 7 * pole, span) - span / 2;
          pen.part(R.frame([cx + s.dir[0] * u, y + 0.1, cz + s.dir[1] * u], yaw, 1), 'box', [0, 0, 0], [wide, 0.06, 0.7], col, { m: 'neon', a: 0.55 });
        }
      } else if (pole) {
        // rings closing in on it, or spreading from it
        for (var k = 0; k < 3; k++) {
          var v = mod(t * 0.9 * pole + k / 3, 1), D = s.r * 2 * v;
          pen.part(R.frame([s.p[0], y + 0.12, s.p[2]], 0, 1), 'torus', [0, 0, 0], [D, 0.8, D], col, { m: 'neon', a: 0.5 * (1 - v * 0.7) });
        }
      }
      if (m.st.pole !== pole) { m.st.pole = pole; if (pole) play(ctx, pole > 0 ? 'sm_push' : 'sm_pull', s.p, 0.5); }
    }
  });

  // ------------------------------------------------------------------ climb
  register('climb', {
    clock: 'beat',
    init: function (m) { m.half = Math.abs(m.s.n[0]) > 0.5 ? HALF_W : HALF_D; },
    holds: function (m, t) { return !m.s.period || phase(t, m.s.period, m.s.ph) < p(m, 'on_for', 1); },
    onIt: function (m, pos) {
      var s = m.s, dx = pos[0] - s.p[0], dz = pos[2] - s.p[2], gap = dx * s.n[0] + dz * s.n[1] - m.half;
      return gap >= -0.4 && gap <= 0.5 && Math.abs(dx * s.n[1] - dz * s.n[0]) <= s.w / 2 && s.p[1] - 1 <= pos[1] && pos[1] < s.y1 + 0.25;
    },
    touch: function (m, body, t) {
      var mem = of(body, m);
      if (!this.onIt(m, body.pos) || !this.holds(m, t)) { mem.on = false; return null; }
      var pressing = -(body.wish[0] * m.s.n[0] + body.wish[1] * m.s.n[1]);
      if (pressing > 0.35) {
        var fx = { vy: p(m, 'v'), g: 0 };
        if (!mem.on) { mem.on = true; fx.e = 'climb'; }
        return fx;
      }
      if (mem.on && body.airborne && body.vy < 0) return { vy: -5, g: 0 };
      return null;
    },
    draw: function (pen, m, t) {
      var s = m.s, c = colours(m), h = s.y1 - s.p[1], on = this.holds(m, t), yaw = Math.atan2(s.n[0], s.n[1]);
      var f = R.frame([s.p[0] + s.n[0] * 0.08, s.p[1], s.p[2] + s.n[1] * 0.08], yaw, 1);
      pen.part(f, 'box', [0, h / 2, 0], [s.w, h, 0.16], on ? c[1] : c[3]);
      pen.part(f, 'box', [-s.w / 2 + 0.2, h / 2, 0.06], [0.4, h, 0.2], c[2], { m: on ? 'neon' : undefined });
      pen.part(f, 'box', [s.w / 2 - 0.2, h / 2, 0.06], [0.4, h, 0.2], c[2], { m: on ? 'neon' : undefined });
      for (var y = 0; y < h - 1; y += 3) {
        var u = on ? mod(y + t * 6, h - 1) : y;
        for (var q = -1; q <= 1; q += 2) {
          pen.part(f, 'box', [q * s.w * 0.17, u + 0.7, 0.12], [s.w * 0.4, 0.45, 0.1], c[2], { rz: -q * 0.6, m: on ? 'neon' : undefined, a: on ? 0.9 : 0.4 });
        }
      }
    },
    heard: function (m, e, msg, ctx) { if (e === 'climb') play(ctx, 'sm_climb', where(ctx, msg), msg.me ? 0.8 : 0.4); }
  });

  // ----------------------------------------------------------------- glider
  /* A glider over somebody's head: canvas wings, a bar to hang from. */
  function wing(pen, f, c, flap) {
    var top = R.child(f, [0, 7.6, 0], 0, 0, 0);
    pen.part(top, 'box', [0, 0, -0.4], [0.35, 0.35, 5.4], c[3]);
    for (var q = -1; q <= 1; q += 2) {
      var w = R.child(top, [0, 0, 0], 0, 0, q * (0.16 + flap));
      pen.part(w, 'box', [q * 3.4, 0, 0.6], [6.4, 0.16, 2.6], c[0]);
      pen.part(w, 'box', [q * 2.4, 0, -1.4], [4.4, 0.16, 1.6], mix(c[0], c[1], 0.25));
      pen.part(w, 'box', [q * 3.4, 0.06, 1.95], [6.6, 0.24, 0.24], c[1]);
      pen.part(top, 'box', [q * 0.7, -1.1, 0.4], [0.14, 2.3, 0.14], c[3], { rz: q * 0.35 });
    }
    pen.part(top, 'box', [0, -2.1, 0.4], [2.6, 0.2, 0.2], c[3]);
    pen.part(top, 'box', [0, 0.1, -3.4], [2.6, 0.14, 1.4], c[1]);
  }
  register('glider', {
    clock: 'hazard',
    touch: function (m, body, t, dt) {
      var s = m.s, pos = body.pos, mem = of(body, m), held = mem.held;
      if (held === undefined || held === null) {
        mem.cool = Math.max(0, (mem.cool || 0) - dt);
        if (mem.cool > 0 || !inRect(s.rect, pos) || !(pos[1] - s.y > -1 && pos[1] - s.y < 6)) return null;
        mem.held = 0;
        mem.yaw = s.yaw;
        return { push: [0, 0], vy: 12, g: 0, legs: 0, e: 'glide' };
      }
      held += dt;
      mem.held = held;
      var v = p(m, 'v');
      var yaw = mem.yaw = wrap(mem.yaw + clamp(wrap(body.look - mem.yaw), -s.turn * dt, s.turn * dt));
      var was = mem.at, hit = !!was && held > 0.7 && Math.hypot(pos[0] - was[0], pos[2] - was[1]) < v * dt * 0.3;
      mem.at = [pos[0], pos[2]];
      mem.hits = hit ? (mem.hits || 0) + dt : 0;
      if ((held > 0.7 && !body.airborne) || body.letgo || held > s.last || mem.hits > 0.09) {
        mem.held = null;
        mem.cool = 1.6;
        mem.at = null;
        if (!body.airborne) return null;
        return { fling: [Math.sin(yaw) * v * 0.5, body.letgo ? 9 : 2, Math.cos(yaw) * v * 0.5, 0.5], legs: 1 };
      }
      var down = Math.max(0, -body.pitch), up = Math.max(0, body.pitch), sink = p(m, 'sink');
      var vy = -sink - 20 * Math.min(down, 1) + Math.min(sink * 0.55, 9 * up);
      (s.lifts || []).forEach(function (l) { if (Math.hypot(pos[0] - l[0], pos[2] - l[1]) < l[2]) vy = l[3]; });
      if (held < 0.55) vy = 12 * (1 - held / 0.55) + 2;
      var speed = v * (1 + 0.25 * Math.min(down, 1) - 0.2 * Math.min(up, 1));
      mem.v = speed;
      return { push: [Math.sin(yaw) * speed, Math.cos(yaw) * speed], vy: vy, g: 0, legs: 0 };
    },
    snap: function (m, data) { m.st.flying = data || []; },
    prompt: function (m, body) {
      var mem = body.mem[m.id];
      return mem && mem.held !== undefined && mem.held !== null ? 'Fly where you look -- A and D to bank, jump to let go' : '';
    },
    use: function (m, body) {
      var mem = body.mem[m.id];
      if (!mem || mem.held === undefined || mem.held === null) return false;
      body.letgo = true;
      return true;
    },
    draw: function (pen, m, t, ctx) {
      var s = m.s, c = colours(m), self = this, f = R.frame(s.p, s.yaw, 1);
      // the rack, one always ready on it
      pen.part(f, 'box', [-7.4, 4.4, -1.6], [0.7, 8.8, 0.7], c[3]);
      pen.part(f, 'box', [7.4, 4.4, -1.6], [0.7, 8.8, 0.7], c[3]);
      pen.part(f, 'box', [0, 8.9, -1.6], [16, 0.6, 0.6], c[1]);
      wing(pen, R.child(f, [0, 0.4 + Math.sin(t * 1.7) * 0.15, 0], 0, 0, Math.sin(t * 1.3) * 0.04), c, 0);
      pen.part(R.frame([s.p[0], s.y + 0.1, s.p[2]], s.yaw, 1), 'cyl', [0, 0, 0], [s.rect[1] - s.rect[0], 0.12, s.rect[3] - s.rect[2]], c[2], { m: 'neon', a: 0.35 });
      (s.lifts || []).forEach(function (l) {
        for (var i = 0; i < 14; i++) {
          var u = (t * 0.35 + R.hash(i)) % 1, a = i * 2.4 + t;
          pen.part(R.frame([l[0] + Math.cos(a) * l[2] * 0.7, s.y - 40 + u * 70, l[1] + Math.sin(a) * l[2] * 0.7], a, 1), 'box', [0, 0, 0], [0.2, 2.4, 0.2], '#ffffff', { a: 0.4 * Math.sin(u * Math.PI) });
        }
      });
      if (!ctx || !ctx.playerPos) return;
      // and over everybody who has hold of one
      var mine = ctx.myId ? ctx.myId() : 0, body = ctx.body ? ctx.body() : null, mem = body && body.mem[m.id];
      (m.st.flying || []).forEach(function (id) {
        if (id === mine) return;
        var at = ctx.playerPos(id);
        if (at) wing(pen, R.frame(at, ctx.playerYaw ? ctx.playerYaw(id) : 0, 1), c, Math.sin(t * 5 + id) * 0.05);
      });
      if (mem && mem.held !== undefined && mem.held !== null) {
        var bank = clamp(wrap(body.look - mem.yaw), -1, 1) * 0.5;
        wing(pen, R.child(R.frame(body.pos, mem.yaw, 1), [0, 0, 0], 0, 0, bank), c, Math.sin(t * 5) * 0.05);
      }
    },
    heard: function (m, e, msg, ctx) { if (e === 'glide') play(ctx, 'sm_canvas', where(ctx, msg), msg.me ? 0.9 : 0.5); }
  });

  // ----------------------------------------------------------------- memory
  register('memory', {
    clock: 'beat',
    init: function (m) { m.st.path = 0; m.st.creak = {}; },
    path: function (m) { return m.s.paths[mod(m.st.path, m.s.paths.length)]; },
    state: function (m, data) { if (data && data.path !== undefined) m.st.path = data.path; },
    draw: function (pen, m, t, ctx) {
      var s = m.s, c = colours(m), path = this.path(m), shown = phase(t, s.period, s.ph) * s.period / s.step;
      // the true tiles, one after another, each fading behind the next; then
      // all of them together for a blink, and it is dark
      for (var i = 0; i < path.length; i++) {
        var age = shown - i, q = s.tiles[path[i]], glow = age >= 0 && age < 2.6 ? 1 - age / 2.6 : 0;
        if (shown > path.length + 0.4 && shown < path.length + 1.6) glow = Math.max(glow, 0.8);
        if (glow <= 0) continue;
        var f = R.frame([q[1], s.y, q[2]], 0, 1);
        pen.part(f, 'box', [0, 0.1, 0], [q[3] - 0.5, 0.14, q[4] - 0.5], c[2], { m: 'neon', a: glow });
        pen.part(f, 'box', [0, 1.6, 0], [q[3] - 1.4, 3.2, q[4] - 1.4], c[2], { m: 'neon', a: glow * 0.16 });
        if (age >= 0 && age < 1 && m.st.note !== i && shown < path.length) {
          m.st.note = i;
          play(ctx, 'sm_note' + (i % 8), [q[1], s.y, q[2]], 0.7);
        }
      }
      if (shown > path.length + 1) m.st.note = -1;
      Object.keys(m.st.creak).forEach(function (k) {
        var since = t - m.st.creak[k], b = s.tiles[k];
        if (since > 0.4 || since < 0) { delete m.st.creak[k]; return; }
        pen.part(R.frame([b[1], s.y, b[2]], 0, 1), 'box', [Math.sin(t * 60) * 0.12, 0.12, 0], [b[3], 0.16, b[4]], '#ff4a3a', { m: 'neon', a: 0.7 });
      });
    },
    heard: function (m, e, msg, ctx) {
      if (e !== 'creak') return;
      m.st.creak[msg.n] = msg.t;
      var q = m.s.tiles[msg.n];
      if (q) play(ctx, 'sm_wrong', [q[1], m.s.y, q[2]], 0.9);
    }
  });

  // ------------------------------------------------------------------ stamp
  var LIFT = 0.26, CROSS = 0.52, WARN = 0.9;
  register('stamp', {
    clock: 'hammer',
    init: function (m) {
      m.heads = m.s.n || 1;
      m.seq = m.s.seq || m.s.spots.map(function (_, i) { return i; });
    },
    head: function (m, j, t) {
      var s = m.s, seq = m.seq, u = (t + (s.ph || 0)) / s.period, c = Math.floor(u), x = u - c;
      var step = c + j * Math.floor(seq.length / m.heads), here = seq[mod(step, seq.length)], there = seq[mod(step + 1, seq.length)];
      var a = s.spots[here], b = s.spots[there], up = s.up, f;
      if (x < 0.1) return [a[0], 0, a[1], here, x, c];
      if (x < LIFT) return [a[0], up * smooth((x - 0.1) / (LIFT - 0.1)), a[1], here, x, c];
      if (x < CROSS) {
        f = smooth((x - LIFT) / (CROSS - LIFT));
        return [a[0] + (b[0] - a[0]) * f, up, a[1] + (b[1] - a[1]) * f, there, x, c];
      }
      if (x < WARN) return [b[0], up, b[1], there, x, c];
      f = (x - WARN) / (1 - WARN);
      return [b[0], up * (1 - f * f), b[1], there, x, c];
    },
    touch: function (m, body, t) {
      var s = m.s, pos = body.pos;
      for (var j = 0; j < m.heads; j++) {
        var h = this.head(m, j, t);
        if (Math.abs(pos[0] - h[0]) > s.w / 2 + 0.6 || Math.abs(pos[2] - h[2]) > s.d / 2 + 0.6) continue;
        var foot = s.y + h[1];
        if (pos[1] + 5 > foot && pos[1] < foot + s.th) {
          if (s.hit !== 'knock') return { back: true, e: 'stamped' };
          var dx = pos[0] - h[0], dz = pos[2] - h[2], d = Math.hypot(dx, dz) || 1;
          return { knock: [dx / d, dz / d, 34, 16], e: 'stamped' };
        }
      }
      return null;
    },
    draw: function (pen, m, t, ctx) {
      var s = m.s, c = colours(m);
      if (!live(m)) return;
      for (var j = 0; j < m.heads; j++) {
        var h = this.head(m, j, t), f = R.frame([h[0], s.y + h[1], h[2]], 0, 1), x = h[4];
        // the block, its rubber foot, its handle
        pen.part(f, 'box', [0, 0.35, 0], [s.w, 0.7, s.d], c[1]);
        pen.part(f, 'box', [0, 0.7 + (s.th - 0.7) / 2, 0], [s.w * 0.94, s.th - 0.7, s.d * 0.94], c[0], { st: 1 });
        pen.part(f, 'cyl', [0, s.th + 1.6, 0], [1.5, 3.2, 1.5], c[3]);
        pen.part(f, 'sph', [0, s.th + 3.8, 0], [2.8, 2.6, 2.8], c[3]);
        // where it is coming down: a shadow that closes in, then a red edge
        if (x > CROSS) {
          var spot = s.spots[h[3]], k = (x - CROSS) / (1 - CROSS), g = R.frame([spot[0], s.y, spot[1]], 0, 1);
          pen.part(g, 'box', [0, 0.07, 0], [s.w * (1.5 - 0.5 * k), 0.06, s.d * (1.5 - 0.5 * k)], '#1a1410', { a: 0.15 + 0.35 * k });
          if (x > 0.7) pen.part(g, 'box', [0, 0.12, 0], [s.w, 0.06, s.d], '#ff4a3a', { m: 'neon', a: 0.3 + 0.3 * Math.sin(t * 24) });
        } else if (x < 0.3) {
          pen.part(R.frame([h[0], s.y, h[2]], 0, 1), 'box', [0, 0.08, 0], [s.w * (1 + x), 0.05, s.d * (1 + x)], c[1], { a: 0.5 * (1 - x / 0.3) });
        }
        if ((m.st.down = m.st.down || {})[j] !== h[5]) { m.st.down[j] = h[5]; if (x < 0.2) play(ctx, 'sm_thump', [h[0], s.y, h[2]], 0.9); }
      }
    },
    heard: function (m, e, msg, ctx) {
      if (e !== 'stamped') return;
      play(ctx, 'sm_splat', where(ctx, msg), 0.9);
      if (msg.me && m.s.hit !== 'knock' && ctx.toast) ctx.toast('Flattened! Back to your checkpoint', 'bad');
    }
  });

  // ================================================================ drawing
  function drawAll(pen, course, T, ctx, far) {
    course.items.forEach(function (m) {
      if (m.dead) return;
      var b = m.box, e = pen.eye;
      if (e && b[1] - b[0] < 1e8) {
        // (out of sight in the haze)
        var dx = Math.max(b[0] - e[0], 0, e[0] - b[1]), dz = Math.max(b[4] - e[2], 0, e[2] - b[5]);
        if (Math.hypot(dx, dz) > (far || 900)) return;
      }
      var own = LOOKS[m.s.look], how = own && own.draw ? own : m.def;
      if (!how.draw) return;
      try {
        if (how === m.def) m.def.draw(pen, m, time(m, T), ctx);
        else own.draw(pen, m, time(m, T), ctx);
      } catch (err) {
        m.dead = true;                       // (not every frame from now on)
        if (global.console) console.error('machine ' + m.id + ' (' + m.kind + '):', err);
      }
    });
  }

  if (R && R.register) {
    R.register('ss_machines', function (spec, ctx) {
      var own = null;                        // the picture tools have no race on
      return {
        radius: 4000,
        draw: function (pen, t) {
          var live_ = ctx && ctx.machines ? ctx.machines() : null;
          if (!live_) {
            own = own || new Machinery(ctx && ctx.extra ? ctx.extra() : {});
            own.place({ hazard: t, hammer: t, laser: t, beat: t, rates: [1, 1, 1] });
            live_ = own;
          }
          drawAll(pen, live_, live_.T, ctx || {}, 900);
        }
      };
    });
  }

  // ================================================================= sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('sm_bounce', function (vol) {
      this.tone({ type: 'sine', freq: 190, freqEnd: 560, dur: 0.24, gain: 0.16 * vol });
      this.tone({ type: 'triangle', freq: 95, freqEnd: 280, dur: 0.2, gain: 0.1 * vol });
    });
    GA.register('sm_board', function (vol) { this.noise({ filter: 'lowpass', freq: 420, dur: 0.12, gain: 0.2 * vol }); });
    GA.register('sm_spout', function (vol) {
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 1900, dur: 0.9, gain: 0.2 * vol });
      this.tone({ type: 'sine', freq: 70, freqEnd: 130, dur: 0.6, gain: 0.12 * vol });
    });
    GA.register('sm_whoosh', function (vol) { this.noise({ filter: 'bandpass', freq: 600, freqEnd: 2600, dur: 0.5, gain: 0.22 * vol }); });
    GA.register('sm_stare', function (vol) {
      this.tone({ type: 'sine', freq: 330, freqEnd: 247, dur: 0.5, gain: 0.12 * vol });
      this.later(260, function () { this.tone({ type: 'sine', freq: 294, freqEnd: 220, dur: 0.7, gain: 0.12 * vol }); });
    });
    GA.register('sm_gust', function (vol) { this.noise({ filter: 'bandpass', freq: 900, freqEnd: 240, dur: 0.8, gain: 0.3 * vol }); });
    GA.register('sm_rumble', function (vol) { this.noise({ filter: 'lowpass', freq: 160, freqEnd: 90, dur: 0.7, gain: 0.34 * vol }); });
    GA.register('sm_shove', function (vol) {
      this.noise({ filter: 'lowpass', freq: 500, dur: 0.14, gain: 0.32 * vol });
      this.tone({ type: 'sine', freq: 120, freqEnd: 60, dur: 0.18, gain: 0.2 * vol });
    });
    GA.register('sm_orb', function (vol) {
      [660, 990, 1320].forEach(function (f, i) {
        this.later(i * 45, function () { this.tone({ type: 'triangle', freq: f, dur: 0.16, gain: 0.09 * vol }); });
      }, this);
    });
    GA.register('sm_grab', function (vol) {
      this.tone({ type: 'square', freq: 180, freqEnd: 120, dur: 0.12, gain: 0.09 * vol });
      this.noise({ filter: 'bandpass', freq: 2600, dur: 0.05, gain: 0.2 * vol });
    });
    GA.register('sm_stream', function (vol) { this.noise({ filter: 'bandpass', freq: 380, freqEnd: 1100, dur: 1.1, gain: 0.18 * vol }); });
    GA.register('sm_pull', function (vol) { this.tone({ type: 'sawtooth', freq: 70, freqEnd: 110, dur: 0.5, gain: 0.05 * vol }); });
    GA.register('sm_push', function (vol) { this.tone({ type: 'sawtooth', freq: 140, freqEnd: 80, dur: 0.4, gain: 0.05 * vol }); });
    GA.register('sm_climb', function (vol) {
      [0, 70, 140, 210].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'square', freq: 300 + i * 90, dur: 0.05, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('sm_canvas', function (vol) {
      [0, 120, 230].forEach(function (ms) {
        this.later(ms, function () { this.noise({ filter: 'lowpass', freq: 900, freqEnd: 300, dur: 0.1, gain: 0.26 * vol }); });
      }, this);
    });
    [523, 587, 659, 784, 880, 1047, 1175, 1319].forEach(function (f, i) {
      GA.register('sm_note' + i, function (vol) { this.tone({ type: 'triangle', freq: f, dur: 0.3, gain: 0.1 * vol }); });
    });
    GA.register('sm_wrong', function (vol) {
      this.tone({ type: 'square', freq: 160, freqEnd: 90, dur: 0.3, gain: 0.09 * vol });
      this.noise({ filter: 'lowpass', freq: 700, dur: 0.2, gain: 0.2 * vol });
    });
    GA.register('sm_thump', function (vol) {
      this.tone({ type: 'sine', freq: 95, freqEnd: 34, dur: 0.28, gain: 0.4 * vol });
      this.noise({ filter: 'lowpass', freq: 420, dur: 0.12, gain: 0.3 * vol });
    });
    GA.register('sm_splat', function (vol) {
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 200, dur: 0.24, gain: 0.36 * vol });
      this.tone({ type: 'sine', freq: 220, freqEnd: 60, dur: 0.22, gain: 0.2 * vol });
    });
  }

  global.SkyMachines = {
    register: register, look: look, Machinery: Machinery, KINDS: KINDS, LOOKS: LOOKS, CLOCKS: CLOCKS,
    p: p, live: live, pose: pose, solids: solids, frame: frameOf, of: of, makeBody: makeBody, rest: rest, carried: carried,
    colours: colours, mix: mix, wing: wing, play: play, where: where,
    phase: phase, smooth: smooth, keyed: keyed, hashed: hashed, turned: turned, wrap: wrap, clamp: clamp, mod: mod,
    along: along, nearest: nearest, thrown: thrown, rising: rising, inRect: inRect,
    RUN: RUN, GRAVITY: GRAVITY, MIDDLE: MIDDLE
  };
})(window);
