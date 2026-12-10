/* Whodunit's moving scenery: what every place can use ("rigs":
   static/js/game/rigs.js).  A place names what moves in it in
   markers.extra.rigs (ArenaArea.rig(); whodunit/common.py's rig() moves
   point lists with the place), the plugin (whodunit.js) builds and draws
   them every frame, and nothing here collides or reaches the server.

   Each place's own kinds are in its own script (static/js/worlds/whodunit/
   <place>.js), drawn with the helpers here (global WdRig):

     WdRig.figure(pen, f, look, pose)   a blocky person (a musician, a
                                         waiter, a copper, a skeleton) in a
                                         frame: look {skin, shirt, pants,
                                         hat, ...}, pose {la, ra, ll, rl, lean,
                                         nod, turn} in radians
     WdRig.flame(pen, p, size, t, seed)  a flickering flame with its glow
     WdRig.puff(pen, p, t, o)            smoke or steam rising off a point
     WdRig.along(path, u)                a point (and heading) along a path
     WdRig.walk(t, speed)                a walk cycle's swing

   and the kinds every place shares:

     wd_weather   rain, snow, sand, autumn leaves, petals, embers or dust
                  round the eye (stopping at roofs), with gusts
     wd_candles   candle flames at a list of points, flickering
     wd_smoke     a column of smoke (or steam) from a chimney or a pot
     wd_birds     birds (or bats) wheeling round a point
     wd_clock     a clock's hands telling the real time on a face
     wd_fan       a ceiling fan turning
     wd_walker    somebody walking a beat along a path and back
     wd_npc       somebody busy in one spot: playing, dancing, sweeping */
(function (global) {
  'use strict';
  var Rigs = global.Rigs;
  if (!Rigs) return;
  var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, point = Rigs.point;
  var TAU = Math.PI * 2;

  function dist(a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); }
  function lerp(a, b, k) { return a + (b - a) * k; }

  // =========================================================== helpers
  var SKIN = '#f5cd30';

  /* A person built of blocks, standing in ``f`` (its feet at the origin,
     facing +z), about a player's size.  ``look``: skin, shirt, pants,
     shoes, hat (a function (pen, headFrame) or a colour for a cap), sleeve
     (arm colour), apron, tie, bones (a skeleton: white bones on black).
     ``pose``: la/ra (arms swung forward, radians), lx/rx (arms out to the
     side), ll/rl (legs), lean (torso forward), nod (head pitch), turn (head
     yaw), hold (a function (pen, handFrame, side) for what is in a hand). */
  function figure(pen, f, look, pose) {
    look = look || {};
    pose = pose || {};
    var skin = look.skin || SKIN, shirt = look.shirt || '#c83a3a', pants = look.pants || '#2a4a8a';
    var sleeve = look.sleeve || shirt, shoes = look.shoes || '#2a2420';
    var lean = pose.lean || 0;
    // the legs, swinging from the hips
    [[-0.45, pose.ll || 0], [0.45, pose.rl || 0]].forEach(function (leg) {
      var hip = child(f, [leg[0], 2.6, 0], leg[1], 0, 0);
      pen.part(hip, 'box', [0, -1.2, 0], [0.86, 2.4, 0.92], pants);
      pen.part(hip, 'box', [0, -2.45, 0.12], [0.88, 0.3, 1.1], shoes);
    });
    var body = child(f, [0, 2.6, 0], lean, 0, 0);
    pen.part(body, 'box', [0, 1.0, 0], [1.9, 2.0, 0.96], shirt);
    if (look.apron) pen.part(body, 'box', [0, 0.4, 0.5], [1.5, 1.8, 0.06], look.apron);
    if (look.tie) pen.part(body, 'box', [0, 1.3, 0.5], [0.24, 1.2, 0.06], look.tie);
    if (look.vest) {
      pen.part(body, 'box', [-0.55, 1.0, 0.5], [0.7, 1.9, 0.06], look.vest);
      pen.part(body, 'box', [0.55, 1.0, 0.5], [0.7, 1.9, 0.06], look.vest);
    }
    if (look.bones) {
      // a calavera's ribs and spine, painted bone on the black
      for (var r = 0; r < 4; r++) pen.part(body, 'box', [0, 0.45 + r * 0.42, 0.5], [1.4 - r * 0.1, 0.14, 0.05], look.bones);
      pen.part(body, 'box', [0, 1.0, 0.51], [0.18, 1.8, 0.05], look.bones);
    }
    // the arms, from the shoulders
    [[-1.33, pose.la || 0, pose.lx || 0, -1], [1.33, pose.ra || 0, pose.rx || 0, 1]].forEach(function (arm) {
      var sh = child(body, [arm[0], 1.9, 0], -arm[1], 0, arm[3] * arm[2]);
      pen.part(sh, 'box', [0, -0.95, 0], [0.76, 1.9, 0.86], sleeve);
      pen.part(sh, 'box', [0, -1.95, 0], [0.7, 0.3, 0.8], look.hands || skin);
      if (pose.hold) pose.hold(pen, child(sh, [0, -2.1, 0], 0, 0, 0), arm[3]);
    });
    // the head
    var head = child(body, [0, 2.0, 0], pose.nod || 0, pose.turn || 0, 0);
    pen.part(head, 'box', [0, 0.6, 0], [1.2, 1.2, 1.2], skin);
    if (look.face !== false && pen.near) {
      var eyes = look.eyes || '#1a1a1a';
      pen.part(head, 'box', [-0.25, 0.72, 0.61], [0.16, 0.2, 0.04], eyes);
      pen.part(head, 'box', [0.25, 0.72, 0.61], [0.16, 0.2, 0.04], eyes);
      if (look.bones) {
        pen.part(head, 'box', [0, 0.36, 0.61], [0.6, 0.1, 0.04], '#1a1a1a');
      } else {
        pen.part(head, 'box', [0, 0.38, 0.61], [0.44, 0.08, 0.04], look.mouth || '#5a2a1a');
      }
    }
    if (look.hair) pen.part(head, 'box', [0, 1.12, -0.1], [1.26, 0.3, 1.1], look.hair);
    if (typeof look.hat === 'function') look.hat(pen, head);
    else if (look.hat) {
      pen.part(head, 'box', [0, 1.3, 0], [1.3, 0.2, 1.3], look.hat);
      pen.part(head, 'box', [0, 1.62, 0], [0.96, 0.5, 0.96], look.hat);
    }
    return head;
  }

  /* A flame on a wick at ``p`` (world), ``s`` tall, flickering. */
  function flame(pen, p, s, t, seed) {
    var k = 0.82 + 0.18 * Math.sin(t * 13 + seed * 7.1) * Math.sin(t * 7.3 + seed);
    var sway = Math.sin(t * 5.3 + seed * 3) * 0.08;
    var f = frame([p[0], p[1], p[2]], 0, s);
    pen.part(f, 'cone', [sway, 0.4 * k, 0], [0.34, 0.8 * k, 0.34], '#ffb84a', { m: 'neon' });
    pen.part(f, 'cone', [sway * 0.5, 0.28 * k, 0], [0.2, 0.5 * k, 0.2], '#fff1a8', { m: 'neon' });
    if (pen.near) pen.part(f, 'sph', [0, 0.4, 0], [1.6, 1.8, 1.6], '#ffb84a', { m: 'neon', a: 0.12 * k });
  }

  /* Smoke (or steam) rising off ``p``: o = {n, rise, spread, size, colour,
     a, wind: [x, z], rate}. */
  function puff(pen, p, t, o) {
    o = o || {};
    var n = o.n || 6, rise = o.rise || 8, spread = o.spread || 1.5, size = o.size || 1.4;
    var col = o.colour || '#c8c8cc', alpha = o.a === undefined ? 0.45 : o.a;
    var wind = o.wind || [0.6, 0.2], rate = o.rate || 0.35, seed = o.seed || 0;
    for (var i = 0; i < n; i++) {
      var age = ((t * rate + i / n + seed * 0.37) % 1);
      var y = age * rise;
      var s = size * (0.6 + age * 1.6);
      pen.part(frame([p[0] + wind[0] * y * 0.4 + Math.sin(t + i * 2.1 + seed) * spread * age,
                      p[1] + y,
                      p[2] + wind[1] * y * 0.4 + Math.cos(t * 0.8 + i * 1.7 + seed) * spread * age], 0, 1),
               'sph', [0, 0, 0], [s, s * 0.8, s], col, { a: alpha * (1 - age) });
    }
  }

  /* A point along a path of world points, ``u`` from 0 to 1 over its whole
     length: [x, y, z, heading]. */
  function along(path, u) {
    if (!path || !path.length) return [0, 0, 0, 0];
    if (path.length === 1) return [path[0][0], path[0][1], path[0][2], 0];
    var total = 0, legs = [];
    for (var i = 0; i < path.length - 1; i++) {
      var l = Math.hypot(path[i + 1][0] - path[i][0], path[i + 1][2] - path[i][2], path[i + 1][1] - path[i][1]);
      legs.push(l);
      total += l;
    }
    var d = Math.max(0, Math.min(1, u)) * total;
    for (var j = 0; j < legs.length; j++) {
      if (d <= legs[j] || j === legs.length - 1) {
        var k = legs[j] > 0 ? Math.min(1, d / legs[j]) : 0, a = path[j], b = path[j + 1];
        return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k),
                Math.atan2(b[0] - a[0], b[2] - a[2])];
      }
      d -= legs[j];
    }
    var last = path[path.length - 1];
    return [last[0], last[1], last[2], 0];
  }
  function pathLength(path) {
    var total = 0;
    for (var i = 0; i < (path || []).length - 1; i++) {
      total += Math.hypot(path[i + 1][0] - path[i][0], path[i + 1][2] - path[i][2]);
    }
    return total;
  }
  function walk(t, speed) { return Math.sin(t * (speed || 6)) * 0.6; }

  global.WdRig = { figure: figure, flame: flame, puff: puff, along: along, pathLength: pathLength,
                   walk: walk, dist: dist, lerp: lerp, SKIN: SKIN };

  // ============================================================ weather
  var WEATHER = {
    rain:   { n: 200, fall: 78, size: [0.07, 2.6, 0.07], colour: '#b8cce0', a: 0.34, slant: 0.14 },
    snow:   { n: 180, fall: 7, size: [0.36, 0.36, 0.36], colour: '#ffffff', a: 0.9, drift: 1.8 },
    sand:   { n: 160, fall: 1.2, size: [0.22, 0.12, 0.22], colour: '#e0b878', a: 0.7, drift: 4.0, gust: 14 },
    leaves: { n: 70, fall: 3.2, size: [0.7, 0.08, 0.5], colour: ['#d84a1a', '#e88a1a', '#b8301a', '#e8b82a'],
              a: 1, drift: 2.6, spin: 1 },
    petals: { n: 80, fall: 2.4, size: [0.45, 0.06, 0.36], colour: ['#ff9a2a', '#ffb82a', '#ff6a1a'], a: 1,
              drift: 1.8, spin: 1 },
    embers: { n: 60, fall: -5, size: [0.22, 0.22, 0.22], colour: '#ffae4a', a: 0.95, glow: 1, drift: 2.4 },
    dust:   { n: 50, fall: 0.3, size: [0.14, 0.14, 0.14], colour: '#f0e8d0', a: 0.55, drift: 0.8, glow: 1 }
  };

  /* Weather round the eye: ``weather`` names it, ``wind`` [x, z] leans it,
     ``inside`` lists rectangles [x0, x1, z0, z1, y0, y1] (world) where it
     never falls (a roof's shadow is found on its own too).  ``gusts`` makes
     it come and go in sheets; ``storm`` (a twist kind) thickens it while
     that twist is on. */
  Rigs.register('wd_weather', function (spec, ctx) {
    var kind = WEATHER[spec.weather];
    if (!kind) return null;
    var drops = [];
    var roofs = { at: -10, eye: [1e9, 0, 1e9], cells: {} };
    var clock = 0, step = 1 / 60;
    var inside = spec.inside || [];
    function roofAt(x, z) {
      var y = roofs.cells[Math.round((x - roofs.eye[0]) / 8) + ',' + Math.round((z - roofs.eye[2]) / 8)];
      return y === undefined ? -1e9 : y;
    }
    function updateRoofs(at) {
      if (clock - roofs.at < 0.5 && Math.hypot(at[0] - roofs.eye[0], at[2] - roofs.eye[2]) < 4) return;
      roofs.at = clock;
      roofs.eye = at.slice();
      roofs.cells = {};
      var phys = ctx.physics ? ctx.physics() : null;
      if (!phys || !phys.rayDistance) return;
      for (var gx = -5; gx <= 5; gx++) {
        for (var gz = -5; gz <= 5; gz++) {
          var x = at[0] + gx * 8, z = at[2] + gz * 8, top = at[1] + 70;
          roofs.cells[gx + ',' + gz] = top - phys.rayDistance([x, top, z], [0, -1, 0], 180);
        }
      }
    }
    function sheltered(x, y, z) {
      for (var i = 0; i < inside.length; i++) {
        var r = inside[i];
        if (x > r[0] && x < r[1] && z > r[2] && z < r[3] && y > (r[4] === undefined ? -1e9 : r[4]) &&
            y < (r[5] === undefined ? 1e9 : r[5])) return true;
      }
      return false;
    }
    return {
      radius: 1e6,
      at: spec.p,
      update: function (dt) { clock += dt; step = Math.min(0.1, dt); },
      draw: function (pen, t) {
        var r = pen.r, eye = pen.eye || spec.p;
        var tw = ctx.twist ? ctx.twist() : null;
        var storm = !!(spec.storm && tw && tw.on && tw.kind === spec.storm);
        var target = Math.round(kind.n * (spec.density || 1) * (storm ? 2.2 : 1));
        while (drops.length < target) {
          drops.push({ o: [(Math.random() - 0.5) * 80, Math.random() * 46 - 14, (Math.random() - 0.5) * 80],
                       s: 0.75 + Math.random() * 0.5, p: Math.random() * TAU,
                       c: Array.isArray(kind.colour) ? kind.colour[Math.floor(Math.random() * kind.colour.length)] : kind.colour });
        }
        if (drops.length > target) drops.length = target;
        updateRoofs(eye);
        var slant = kind.slant || 0, wind = spec.wind || [1, 0.3];
        var gust = kind.gust ? (1 + Math.max(0, Math.sin(t * 0.7)) * (storm ? 3 : 1)) : 1;
        var dt = step;
        for (var i = 0; i < drops.length; i++) {
          var d = drops[i];
          d.o[1] -= kind.fall * d.s * dt;
          d.o[0] += wind[0] * kind.fall * slant * dt;
          d.o[2] += wind[1] * kind.fall * slant * dt;
          if (kind.drift) {
            d.o[0] += (Math.sin(t * 0.9 + d.p) * kind.drift + wind[0] * kind.drift * gust) * dt * (kind.gust ? 3 : 1);
            d.o[2] += (Math.cos(t * 0.7 + d.p * 1.3) * kind.drift + wind[1] * kind.drift * gust) * dt * (kind.gust ? 3 : 1);
          }
          if (d.o[1] < -16 || d.o[1] > 34 || Math.abs(d.o[0]) > 40 || Math.abs(d.o[2]) > 40) {
            d.o = [(Math.random() - 0.5) * 80, kind.fall > 0 ? 26 + Math.random() * 8 : -14 + Math.random() * 4,
                   (Math.random() - 0.5) * 80];
            if (kind.gust || kind.fall < 2) d.o[1] = Math.random() * 40 - 12;
          }
          var x = eye[0] + d.o[0], y = eye[1] + d.o[1], z = eye[2] + d.o[2];
          if (y < roofAt(x, z) || sheltered(x, y, z)) continue;
          var col = Rigs.rgb(d.c);
          var spin = kind.spin ? t * 2 + d.p : 0;
          r.pushRaw('box', x, y, z, slant ? -wind[1] * slant : spin * 0.7, spin, slant ? wind[0] * slant : spin * 0.4,
                    kind.size[0], kind.size[1], kind.size[2], col,
                    kind.a * (kind.glow ? 0.6 + 0.4 * Math.sin(t * 4 + d.p) : 1), 0, kind.glow ? 2 : 0, 0, null);
        }
      }
    };
  });

  // ====================================================== little lights
  /* Candle flames at ``pts`` (world points, the top of each wick). */
  Rigs.register('wd_candles', function (spec) {
    var pts = spec.pts || [spec.p];
    var cx = 0, cy = 0, cz = 0;
    pts.forEach(function (p) { cx += p[0]; cy += p[1]; cz += p[2]; });
    var mid = [cx / pts.length, cy / pts.length, cz / pts.length];
    var reach = 0;
    pts.forEach(function (p) { reach = Math.max(reach, dist(p, mid)); });
    var s = spec.s || 1;
    return {
      radius: reach + 10,
      at: mid,
      draw: function (pen, t) {
        if (!pen.near && reach < 30) return;
        for (var i = 0; i < pts.length; i++) {
          if (pen.away(pts[i]) > 140) continue;
          flame(pen, pts[i], s, t, i * 1.7 + (spec.seed || 0));
        }
      }
    };
  });

  /* Smoke or steam rising from ``p``: n, rise, spread, size, colour, a. */
  Rigs.register('wd_smoke', function (spec) {
    return {
      radius: (spec.rise || 10) + 20,
      draw: function (pen, t) {
        puff(pen, spec.p, t, { n: spec.n || 7, rise: spec.rise || 12, spread: spec.spread || 1.6,
                               size: spec.size || 1.8, colour: spec.colour || '#b8b8c0',
                               a: spec.a === undefined ? 0.4 : spec.a, wind: spec.wind || [0.6, 0.2],
                               rate: spec.rate || 0.25, seed: spec.seed || 0 });
      }
    };
  });

  /* Birds (or bats: ``bats``) wheeling round ``p`` at radius r. */
  Rigs.register('wd_birds', function (spec) {
    var n = spec.n || 5, R = spec.r || 24, seed = spec.seed || 0;
    var col = spec.colour || (spec.bats ? '#1a1418' : '#e8e8e8');
    return {
      blocks: true,
      radius: R + 20,
      draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var sp = (spec.speed || 0.35) * (0.8 + hash(seed + i) * 0.4);
          var a = t * sp + i * TAU / n + seed;
          var rr = R * (0.7 + 0.3 * Math.sin(t * 0.3 + i));
          var x = spec.p[0] + Math.cos(a) * rr, z = spec.p[2] + Math.sin(a) * rr;
          var y = spec.p[1] + Math.sin(t * 0.8 + i * 1.3) * 3;
          var flap = Math.sin(t * (spec.bats ? 18 : 9) + i * 2) * (spec.bats ? 0.9 : 0.6);
          var f = frame([x, y, z], a + Math.PI, spec.size || 1);
          pen.part(f, 'box', [0, 0, 0], [0.5, 0.4, 1.3], col);
          pen.part(child(f, [0.25, 0.1, 0], 0, 0, -flap), 'box', [0.8, 0, 0], [1.6, 0.1, 0.7], col);
          pen.part(child(f, [-0.25, 0.1, 0], 0, 0, flap), 'box', [-0.8, 0, 0], [1.6, 0.1, 0.7], col);
        }
      }
    };
  });

  /* A clock face's hands, telling the real time: ``p`` the middle of the
     face, ``yaw`` the way it faces, ``r`` the face's radius. */
  Rigs.register('wd_clock', function (spec) {
    var R = spec.r || 2, col = spec.colour || '#1a1a1a';
    return {
      radius: R + 10,
      draw: function (pen, t) {
        var d = new Date();
        var h = (d.getHours() % 12) + d.getMinutes() / 60, m = d.getMinutes() + d.getSeconds() / 60;
        var f = frame(spec.p, spec.yaw || 0, 1);
        var hf = child(f, [0, 0, 0.12], 0, 0, -h / 12 * TAU);
        pen.part(hf, 'box', [0, R * 0.28, 0], [R * 0.12, R * 0.56, 0.06], col);
        var mf = child(f, [0, 0, 0.16], 0, 0, -m / 60 * TAU);
        pen.part(mf, 'box', [0, R * 0.4, 0], [R * 0.08, R * 0.8, 0.06], col);
        if (spec.pendulum) {
          var sw = Math.sin(t * Math.PI) * 0.22;
          var pf = child(f, [0, -R * 1.2, 0], 0, 0, sw);
          pen.part(pf, 'box', [0, -spec.pendulum / 2, 0], [0.12, spec.pendulum, 0.08], '#c89a3a', { m: 'metal' });
          pen.part(pf, 'cyl', [0, -spec.pendulum, 0], [0.9, 0.9, 0.16], '#c89a3a', { m: 'metal', rx: Math.PI / 2 });
        }
      }
    };
  });

  /* A ceiling fan turning under ``p`` (the ceiling). */
  Rigs.register('wd_fan', function (spec) {
    var speed = spec.speed || 3, col = spec.colour || '#5a3a24', R = spec.r || 3;
    return {
      radius: R + 10,
      draw: function (pen, t) {
        var f = frame(spec.p, t * speed + (spec.seed || 0), 1);
        pen.part(f, 'cyl', [0, -0.6, 0], [0.2, 1.2, 0.2], '#3a3a3a', { m: 'metal' });
        pen.part(f, 'cyl', [0, -1.3, 0], [0.8, 0.4, 0.8], '#c89a3a', { m: 'metal' });
        for (var i = 0; i < 4; i++) {
          var bf = child(f, [0, -1.3, 0], 0, i * TAU / 4, 0);
          pen.part(bf, 'box', [0, 0, R / 2 + 0.3], [0.7, 0.06, R], col);
        }
      }
    };
  });

  // ============================================================ people
  var LOOKS = {
    waiter: { shirt: '#f2f0ea', vest: '#1a1a1a', pants: '#1a1a1a', tie: '#1a1a1a' },
    chef: { shirt: '#f2f0ea', pants: '#3a3a3a', apron: '#e8e8e8', hat: function (pen, h) {
      pen.part(h, 'box', [0, 1.5, 0], [1.1, 0.8, 1.1], '#ffffff');
      pen.part(h, 'box', [0, 2.0, 0], [1.4, 0.4, 1.4], '#ffffff');
    } },
    maid: { shirt: '#1a1a24', pants: '#1a1a24', apron: '#f2f0ea', hair: '#5a3a24' },
    porter: { shirt: '#7a1a2a', pants: '#1a1a24', hat: '#7a1a2a' },
    copper: { shirt: '#1e2a4a', pants: '#1e2a4a', hat: function (pen, h) {
      pen.part(h, 'cyl', [0, 1.3, 0], [1.5, 0.2, 1.5], '#1a2238');
      pen.part(h, 'cyl', [0, 1.65, 0], [1.2, 0.6, 1.2], '#1e2a4a');
      pen.part(h, 'box', [0, 1.6, 0.62], [0.3, 0.3, 0.06], '#d8b040', { m: 'metal' });
    } },
    worker: { shirt: '#e8dcc0', pants: '#8a7a5a', hat: function (pen, h) {
      pen.part(h, 'cyl', [0, 1.3, 0], [1.9, 0.12, 1.9], '#e8e0c8');
      pen.part(h, 'box', [0, 1.55, 0], [1.0, 0.5, 1.0], '#e8e0c8');
    } },
    skeleton: { skin: '#f2ece0', shirt: '#1a1a1a', pants: '#1a1a1a', bones: '#f2ece0', hands: '#f2ece0',
                eyes: '#1a1a1a' }
  };
  function lookOf(spec) {
    var base = LOOKS[spec.look] || {};
    var out = {};
    Object.keys(base).forEach(function (k) { out[k] = base[k]; });
    ['skin', 'shirt', 'pants', 'hat', 'hair', 'apron', 'tie', 'vest', 'sleeve', 'shoes'].forEach(function (k) {
      if (spec[k] !== undefined) out[k] = spec[k];
    });
    return out;
  }
  WdRig.LOOKS = LOOKS;
  WdRig.lookOf = lookOf;

  /* Somebody walking a beat: along ``path`` (world points) and back, at
     ``speed``, pausing ``pause`` seconds at each end; ``look`` as LOOKS or
     colours; ``carry`` 'tray', 'lamp' or 'mop'. */
  Rigs.register('wd_walker', function (spec) {
    var path = spec.path || [spec.p, spec.p];
    var len = Math.max(1, pathLength(path)), speed = spec.speed || 6, pause = spec.pause || 2;
    var leg = len / speed, cycle = 2 * (leg + pause);
    var look = lookOf(spec), seed = spec.seed || 0;
    var mid = along(path, 0.5);
    function carry(pen, hand, side) {
      if (side < 0) return;
      if (spec.carry === 'tray') {
        pen.part(hand, 'cyl', [0, 0.1, 0.6], [2.0, 0.1, 2.0], '#c8ccd4', { m: 'metal' });
        pen.part(hand, 'cyl', [0.4, 0.5, 0.6], [0.3, 0.8, 0.3], '#f2e8c8', { m: 'glass', a: 0.7 });
      } else if (spec.carry === 'lamp') {
        pen.part(hand, 'box', [0, -0.4, 0], [0.7, 0.8, 0.7], '#ffd27a', { m: 'neon' });
      } else if (spec.carry === 'mop') {
        pen.part(hand, 'box', [0, -0.4, 0.4], [0.12, 4, 0.12], '#a07a52');
      }
    }
    return {
      radius: len / 2 + 20,
      at: [mid[0], mid[1], mid[2]],
      draw: function (pen, t) {
        var c = (t + seed * 3.7) % cycle;
        var u, moving = true, back = false;
        if (c < leg) u = c / leg;
        else if (c < leg + pause) { u = 1; moving = false; }
        else if (c < 2 * leg + pause) { u = 1 - (c - leg - pause) / leg; back = true; }
        else { u = 0; moving = false; back = true; }
        var at = along(path, u);
        var yaw = at[3] + (back ? Math.PI : 0);
        var sw = moving ? walk(t, 9) : 0;
        figure(pen, frame([at[0], at[1], at[2]], yaw, spec.scale || 1), look,
               { la: sw, ra: spec.carry ? 1.4 : -sw, ll: -sw, rl: sw, hold: spec.carry ? carry : null });
      }
    };
  });

  /* Somebody busy in one spot: ``act`` play (an instrument: violin, cello,
     horn, drum, piano, guitar, trumpet), dance, sweep, sit, wave, chop,
     conduct, stir, read, pray -- facing ``yaw``. */
  Rigs.register('wd_npc', function (spec) {
    var look = lookOf(spec), act = spec.act || 'stand', seed = spec.seed || 0;
    function instrument(pen, body, t) {
      var k = spec.thing || 'violin';
      if (k === 'violin') pen.part(child(body, [0.6, 4.4, 0.6], 0, 0, 0.6), 'box', [0, 0, 0], [0.5, 1.6, 0.3], '#8a4a1a');
      if (k === 'cello') pen.part(body, 'box', [0, 2.6, 1.0], [1.2, 3.2, 0.6], '#7a3a14');
      if (k === 'horn') pen.part(body, 'cyl', [0.4, 4.0, 0.9], [1.1, 0.4, 1.1], '#d8b040', { m: 'metal', rx: 1.2 });
      if (k === 'trumpet') pen.part(child(body, [0, 5.0, 1.0], 1.3, 0, 0), 'cyl', [0, 0.6, 0], [0.4, 1.6, 0.4], '#d8b040', { m: 'metal' });
      if (k === 'drum') {
        pen.part(body, 'cyl', [0, 2.2, 1.6], [2.2, 1.4, 2.2], '#e8e0cc');
        pen.part(body, 'cyl', [0, 2.95, 1.6], [2.2, 0.1, 2.2], '#c83a3a');
      }
      if (k === 'guitar') pen.part(child(body, [0.2, 3.6, 0.7], 0, 0, 0.9), 'box', [0, 0, 0], [0.9, 2.6, 0.3], '#a8642a');
      if (k === 'bass') pen.part(body, 'box', [0.8, 3.0, 0.8], [1.3, 5.4, 0.7], '#6a3414');
    }
    return {
      radius: 20,
      draw: function (pen, t) {
        var ph = t + seed * 2.3;
        var f = frame(spec.p, spec.yaw || 0, spec.scale || 1);
        var pose = {};
        var y = 0, turn = 0;
        if (act === 'play') {
          var bow = Math.sin(ph * 4) * 0.4;
          pose = { la: 1.2 + bow * 0.3, ra: 0.9 - bow, lx: 0.2, rx: 0.3, nod: Math.sin(ph * 2) * 0.12 };
          if (spec.thing === 'drum') pose = { la: 0.9 + Math.max(0, Math.sin(ph * 8)) * 0.6, ra: 0.9 + Math.max(0, -Math.sin(ph * 8)) * 0.6 };
          if (spec.thing === 'piano') pose = { la: 1.1 + Math.sin(ph * 9) * 0.12, ra: 1.1 + Math.cos(ph * 11) * 0.12, nod: 0.2 };
          if (spec.thing === 'trumpet') pose = { la: 1.4, ra: 1.5, nod: -0.25 + Math.sin(ph * 3) * 0.1 };
        } else if (act === 'conduct') {
          pose = { la: 1.4 + Math.sin(ph * 3) * 0.5, ra: 1.2 + Math.sin(ph * 6) * 0.6, lx: 0.4, rx: 0.4 + Math.cos(ph * 6) * 0.3,
                   lean: Math.sin(ph * 1.5) * 0.08 };
        } else if (act === 'dance') {
          turn = ph * (spec.spin || 1.6);
          y = Math.abs(Math.sin(ph * 3)) * 0.6;
          pose = { la: 2.6, ra: 2.6, lx: 0.5, rx: 0.5, ll: Math.sin(ph * 6) * 0.5, rl: 0.6 };
        } else if (act === 'sweep' || act === 'mop') {
          pose = { la: 0.7 + Math.sin(ph * 2.4) * 0.4, ra: 0.9 + Math.sin(ph * 2.4) * 0.4, lean: 0.2 };
        } else if (act === 'sit') {
          y = -1.0;
          pose = { ll: 1.5, rl: 1.5, la: 0.5, ra: 0.5 + Math.max(0, Math.sin(ph * 0.7)) * 0.6, nod: Math.sin(ph * 0.4) * 0.1 };
        } else if (act === 'wave') {
          pose = { ra: 2.8, rx: 0.3 + Math.sin(ph * 6) * 0.4 };
        } else if (act === 'chop' || act === 'stir') {
          pose = { la: 0.9, ra: 1.0 + Math.abs(Math.sin(ph * (act === 'chop' ? 7 : 2.5))) * 0.6, lean: 0.25, nod: 0.4 };
        } else if (act === 'read') {
          pose = { la: 1.1, ra: 1.1, nod: 0.35 };
        } else if (act === 'pray') {
          pose = { la: 1.3, ra: 1.3, lx: -0.3, rx: -0.3, nod: 0.45, lean: 0.12 };
        } else {
          pose = { la: Math.sin(ph * 0.5) * 0.08, ra: -Math.sin(ph * 0.5) * 0.08, turn: Math.sin(ph * 0.3) * 0.6 };
        }
        var g = child(f, [0, y, 0], 0, turn, 0);
        figure(pen, g, look, pose);
        if (act === 'play') instrument(pen, g, t);
        if (act === 'sweep' || act === 'mop') {
          pen.part(child(g, [0.8, 1.6, 1.4], 0.4 + Math.sin(ph * 2.4) * 0.3, 0, 0), 'box', [0, 0, 0], [0.14, 4.0, 0.14], '#a07a52');
        }
        if (act === 'conduct') {
          pen.part(child(g, [1.5, 3.6, 1.2], -0.6 + Math.sin(ph * 6) * 0.5, 0, 0), 'box', [0, 0.6, 0], [0.06, 1.2, 0.06], '#f2f0ea');
        }
      }
    };
  });
})(window);
