/* Whodunit's moving scenery: what every place can use ("rigs":
   static/js/game/rigs.js).  A place names what moves in it in
   markers.extra.rigs (ArenaArea.rig(); whodunit/common.py's rig() moves
   point lists with the place), the plugin (whodunit.js) builds and draws
   them every frame, and nothing here collides or reaches the server.

   Each place's own kinds are in its own script (static/js/worlds/whodunit/
   <place>.js), drawn with the helpers here (global WdRig):

     WdRig.person(pen, f, o)             somebody: one of the map's mannequins
                                         (static/js/game/mannequin.js) in the
                                         hat and kit of what they are doing
     WdRig.HATS, WEAR, PROPS, ROLES      the fedoras, fezzes, bow ties, trays
                                         and lanterns these places need
     WdRig.play(name, t, seed)           an instrument played: the pose and
                                         the instrument where the hands are
     WdRig.grip, reach                   where a straight arm's hand can be
     WdRig.statue(pen, f, look, pose)    a carved figure (never a person)
     WdRig.flame(pen, p, size, t, seed)  a flickering flame with its glow
     WdRig.puff(pen, p, t, o)            smoke or steam rising off a point
     WdRig.along(path, u)                a point (and heading) along a path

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
  /* A statue's figure: the old blocky person, kept for what is carved or
     cast rather than alive -- the villa's marble gods, the tomb's black
     and gold guardians, the surgery's anatomical skeleton -- in a frame,
     its feet at the origin, facing +z.  ``look``: skin, shirt, pants,
     shoes, hat (a function (pen, headFrame) or a colour), sleeve, apron,
     tie, bones; ``pose``: la/ra, lx/rx, ll/rl, lean, nod, turn, hold (a
     function (pen, handFrame, side)).  People are never drawn with this:
     they are person()s. */
  function statue(pen, f, look, pose) {
    look = look || {};
    pose = pose || {};
    var skin = look.skin || '#e8e4dc', shirt = look.shirt || skin, pants = look.pants || skin;
    var sleeve = look.sleeve || shirt, shoes = look.shoes || pants;
    var lean = pose.lean || 0;
    [[-0.45, pose.ll || 0], [0.45, pose.rl || 0]].forEach(function (leg) {
      var hip = child(f, [leg[0], 2.6, 0], leg[1], 0, 0);
      pen.part(hip, 'box', [0, -1.2, 0], [0.86, 2.4, 0.92], pants);
      pen.part(hip, 'box', [0, -2.45, 0.12], [0.88, 0.3, 1.1], shoes);
    });
    var body = child(f, [0, 2.6, 0], lean, 0, 0);
    pen.part(body, 'box', [0, 1.0, 0], [1.9, 2.0, 0.96], shirt);
    if (look.apron) pen.part(body, 'box', [0, 0.4, 0.5], [1.5, 1.8, 0.06], look.apron);
    if (look.tie) pen.part(body, 'box', [0, 1.3, 0.5], [0.24, 1.2, 0.06], look.tie);
    if (look.bones) {
      // an anatomical skeleton's ribs and spine
      for (var r = 0; r < 4; r++) pen.part(body, 'box', [0, 0.45 + r * 0.42, 0.5], [1.4 - r * 0.1, 0.14, 0.05], look.bones);
      pen.part(body, 'box', [0, 1.0, 0.51], [0.18, 1.8, 0.05], look.bones);
    }
    [[-1.33, pose.la || 0, pose.lx || 0, -1], [1.33, pose.ra || 0, pose.rx || 0, 1]].forEach(function (arm) {
      var sh = child(body, [arm[0], 1.9, 0], -arm[1], 0, arm[3] * arm[2]);
      pen.part(sh, 'box', [0, -0.95, 0], [0.76, 1.9, 0.86], sleeve);
      pen.part(sh, 'box', [0, -1.95, 0], [0.7, 0.3, 0.8], look.hands || skin);
      if (pose.hold) pose.hold(pen, child(sh, [0, -2.1, 0], 0, 0, 0), arm[3]);
    });
    var head = child(body, [0, 2.0, 0], pose.nod || 0, pose.turn || 0, 0);
    pen.part(head, 'box', [0, 0.6, 0], [1.2, 1.2, 1.2], skin);
    if (look.face !== false && pen.near) {
      var eyes = look.eyes || '#1a1a1a';
      pen.part(head, 'box', [-0.25, 0.72, 0.61], [0.16, 0.2, 0.04], eyes);
      pen.part(head, 'box', [0.25, 0.72, 0.61], [0.16, 0.2, 0.04], eyes);
      pen.part(head, 'box', [0, 0.36, 0.61], [look.bones ? 0.6 : 0.44, 0.08, 0.04], look.mouth || '#1a1a1a');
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
  function wrap(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function mix() {
    var out = {};
    for (var i = 0; i < arguments.length; i++) {
      var p = arguments[i];
      if (!p) continue;
      for (var k in p) if (Object.prototype.hasOwnProperty.call(p, k)) out[k] = p[k];
    }
    return out;
  }

  // ============================================================ people
  /* Everybody in these places -- the waiters, the cooks, the band, the
     coppers, the punters at the tables -- is one of the map's mannequins
     (static/js/game/mannequin.js): faceless, always in its own beige,
     brown and charcoal, and said to be a waiter or a copper only by a hat,
     a little kit and what is in their hands.

       person(pen, f, o)     draw one: ``o`` is Mannequin.draw's, plus
                             ``wear``, a list of WEAR pieces drawn on top
                             (a bow tie, a waistcoat, a tutu)
       reach(side, target)   where a rigid arm aimed at ``target`` (trunk
                             coordinates) puts the hand: an instrument or a
                             broom is drawn where the hands really are
       HATS, WEAR, PROPS     what these places need that the shared
                             library has not got
       ROLES                 hat and kit for the people a map names
                             (wd_walker, wd_npc: look="waiter") */
  function M() { return global.Mannequin; }
  function person(pen, f, o) {
    var Mq = M();
    if (!Mq || !o) return null;
    var fr = Mq.draw(pen, f, o);
    if (fr && o.wear) for (var i = 0; i < o.wear.length; i++) o.wear[i](pen, fr, Mq.body(), o);
    return fr;
  }
  function body() { var Mq = M(); return Mq ? Mq.body() : null; }
  function reach(side, target) {
    var B = body();
    var ax = B ? B.arm.x : 1.36, ay = B ? B.arm.y : 1.98, len = B ? B.arm.size[1] - 0.12 : 1.9;
    var dx = target[0] - side * ax, dy = target[1] - ay, dz = target[2];
    var l = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1;
    return [side * ax + dx / l * len, ay + dy / l * len, dz / l * len];
  }
  function shade(c, k) { var Mq = M(); return Mq ? Mq.shade(c, k) : c; }
  function place(pen, f, t, at, k, c, anchor, o) { var Mq = M(); if (Mq) Mq.place(pen, f, t, at, k, c, anchor, o); }
  /* A pose from the shared library, or nothing where it is missing. */
  function pose(name) {
    var Mq = M();
    if (!Mq || !Mq[name]) return {};
    return Mq[name].apply(null, Array.prototype.slice.call(arguments, 1));
  }
  /* A walk's stride matched to the ground it covers: ``len`` walked in a
     whole number of steps, so the feet are together at each end of it.
     Returns fn(d) -> the walk pose ``d`` along. */
  function strider(len, amp) {
    amp = amp || 0.5;
    var steps = Math.max(1, Math.round(len / 1.9));
    var stride = len / steps;                         // ground per step
    var a = amp * stride / 1.9;                       // a 0.5 swing covers 1.9 a step
    return function (d) { return pose('walk', d / stride * Math.PI, Math.min(0.62, a)); };
  }

  // ---------------------------------------------------------------- hats
  /* Each drawn on ``top``, a frame on the crown of the head (y up, z the
     way the face looks; the head is 1.46 across, 1.40 deep and 1.28 tall
     under it), in the manner of Mannequin.HATS. */
  var HATS = {
    // the felt hat of every man in Chicago in 1925
    fedora: function (pen, f, o) {
      var c = o.hatColour || '#3a3a40';
      place(pen, f, 'brim', [0, -0.08, 0], [2.36, 1.0, 2.26], shade(c, -0.1), [0, 0, 0]);
      place(pen, f, 'cask', [0, -0.08, 0], [1.56, 0.72, 1.48], c, [0, 0, 0]);
      place(pen, f, 'hemi', [0, 0.6, 0], [1.34, 0.26, 1.26], c, [0, 0, 0]);
      pen.part(f, 'cyl', [0, 0.06, 0], [1.6, 0.2, 1.52], o.band || '#1a1a1e');
      if (pen.near !== false) pen.part(f, 'rbox', [0, 0.72, -0.02], [0.14, 0.07, 0.84], shade(c, -0.3), { rx: 0.08 });
    },
    // the tarboosh, its black tassel over the side
    fez: function (pen, f, o) {
      var c = o.hatColour || '#b8242a';
      pen.part(f, 'cyl', [0, 0.2, 0], [1.34, 0.56, 1.3], c);
      pen.part(f, 'cyl', [0, 0.54, 0], [1.18, 0.16, 1.14], shade(c, -0.08));
      if (pen.near !== false) {
        pen.part(f, 'sph', [0, 0.63, 0], [0.16, 0.08, 0.16], '#1a1a1a');
        pen.part(f, 'box', [0.33, 0.6, -0.06], [0.62, 0.05, 0.05], '#1a1a1a', { rz: -0.2 });
        pen.part(f, 'box', [0.66, 0.3, -0.08], [0.05, 0.56, 0.05], '#1a1a1a');
        pen.part(f, 'cyl', [0.66, -0.02, -0.08], [0.16, 0.22, 0.16], '#1a1a1a');
      }
    },
    // a cloth wound round the head
    turban: function (pen, f, o) {
      var c = o.hatColour || '#f2ece0';
      pen.part(f, 'rbox', [0, -0.14, 0], [1.64, 0.56, 1.58], c);
      pen.part(f, 'sph', [0, 0.12, 0], [1.72, 0.68, 1.66], shade(c, -0.04));
      if (pen.near !== false) pen.part(f, 'rbox', [0, 0.0, 0.02], [1.7, 0.16, 1.66], shade(c, -0.12), { rx: 0.35 });
    },
    // the broad-brimmed straw (or, with o.trimMetal, the charro's felt
    // with its silver)
    sombrero: function (pen, f, o) {
      var c = o.hatColour || '#d8c898', trim = o.band || shade(c, -0.25);
      place(pen, f, 'brim', [0, -0.1, 0], [3.9, 1.3, 3.9], shade(c, -0.05), [0, 0, 0]);
      pen.part(f, 'torus', [0, 0.02, 0], [3.86, 0.22, 3.86], c);
      place(pen, f, 'cask', [0, -0.1, 0], [1.6, 0.85, 1.54], c, [0, 0, 0]);
      place(pen, f, 'hemi', [0, 0.72, 0], [1.6, 1.2, 1.54], c, [0, 0, 0]);
      if (pen.near !== false) pen.part(f, 'rbox', [0, 1.28, 0], [0.16, 0.08, 0.9], shade(c, -0.25), { rx: 0.1 });
      pen.part(f, 'cyl', [0, 0.16, 0], [1.64, 0.2, 1.58], trim, o.trimMetal ? { m: 'metal' } : null);
      if (o.trimMetal && pen.near !== false) pen.part(f, 'torus', [0, 0.1, 0], [3.7, 0.08, 3.7], trim, { m: 'metal' });
    },
    // the flapper's close little bell of a hat, a flower at the side
    cloche: function (pen, f, o) {
      var c = o.hatColour || '#1a1a1e';
      place(pen, f, 'hemi', [0, -0.38, 0], [1.9, 1.7, 1.86], c, [0, 0, 0]);
      place(pen, f, 'brim', [0, -0.44, 0], [2.06, 0.9, 2.02], shade(c, -0.08), [0, 0, 0]);
      pen.part(f, 'cyl', [0, -0.24, 0], [1.92, 0.16, 1.88], o.band || '#c8202a');
      if (pen.near !== false) {
        pen.part(f, 'sph', [0.6, -0.2, 0.56], [0.38, 0.32, 0.22], o.band || '#c8202a');
        if (o.feather) place(pen, f, 'feather', [0.7, -0.12, 0.2], [1.1, 1.1, 1.1], o.feather, [0, -0.5, 0],
                             { rx: 0.25, ry: Math.PI / 2, rz: -0.45 });
      }
    },
    // a maid's frilled white cap
    maidcap: function (pen, f, o) {
      var c = o.hatColour || '#f6f4ee';
      pen.part(f, 'sph', [0, 0.0, -0.12], [1.36, 0.36, 1.14], c);
      pen.part(f, 'rbox', [0, 0.08, 0.38], [1.5, 0.36, 0.12], c, { rx: -0.3 });
      if (pen.near !== false) pen.part(f, 'rbox', [0, -0.26, 0], [1.56, 0.1, 1.5], o.band || '#1a1a1e');
    },
    // the excavator's sun helmet
    pith: function (pen, f, o) {
      var c = o.hatColour || '#e0d4b0';
      place(pen, f, 'brim', [0, -0.4, 0.04], [2.5, 0.9, 2.8], shade(c, -0.06), [0, 0, 0]);
      place(pen, f, 'hemi', [0, -0.4, 0], [1.96, 1.8, 2.1], c, [0, 0, 0]);
      pen.part(f, 'cyl', [0, -0.28, 0], [1.98, 0.14, 2.12], o.band || shade(c, -0.3));
      pen.part(f, 'sph', [0, 0.5, 0], [0.22, 0.12, 0.22], shade(c, -0.15));
    },
    // a working man's cloth cap
    flatcap: function (pen, f, o) {
      var c = o.hatColour || '#5a5248';
      pen.part(f, 'rbox', [0, -0.2, 0], [1.56, 0.3, 1.5], c);
      pen.part(f, 'sph', [0, -0.02, 0.1], [1.84, 0.44, 1.9], shade(c, 0.05), { rx: 0.1 });
      place(pen, f, 'peak', [0, -0.24, 0.02], [1.62, 1.3, 1.5], shade(c, -0.12), [0, 0, 0]);
    },
    // a flyer's leather helmet, the goggles up on the brow
    aviator: function (pen, f, o) {
      var c = o.hatColour || '#5a3a22';
      place(pen, f, 'hemi', [0, -0.46, 0], [1.88, 1.9, 1.84], c, [0, 0, 0]);
      for (var s = -1; s <= 1; s += 2) pen.part(f, 'rbox', [s * 0.8, -0.76, -0.02], [0.14, 0.62, 0.66], shade(c, -0.1));
      if (pen.near !== false) {
        pen.part(f, 'rbox', [0, -0.3, 0], [1.9, 0.12, 1.86], '#2a1a12');
        for (var g = -1; g <= 1; g += 2) {
          pen.part(f, 'cyl', [g * 0.3, -0.3, 0.86], [0.38, 0.12, 0.38], '#e8b85a', { m: 'glass', rx: Math.PI / 2 });
          pen.part(f, 'torus', [g * 0.3, -0.3, 0.88], [0.42, 0.08, 0.42], '#8a8e96', { m: 'metal', rx: Math.PI / 2 });
        }
      }
    },
    // a hard-hat diver's brass helmet (its corselet is WEAR.corselet)
    diving: function (pen, f, o) {
      var c = o.hatColour || '#c89a3a';
      pen.part(f, 'sph', [0, -0.6, 0], [2.5, 2.5, 2.5], c, { m: 'metal' });
      pen.part(f, 'cyl', [0, -0.66, 1.18], [1.0, 0.1, 1.0], '#9fd8ff', { m: 'glass', a: 0.65, rx: Math.PI / 2 });
      pen.part(f, 'torus', [0, -0.66, 1.2], [1.16, 0.1, 1.16], shade(c, -0.2), { m: 'metal', rx: Math.PI / 2 });
      if (pen.near !== false) {
        for (var s = -1; s <= 1; s += 2) {
          pen.part(f, 'cyl', [s * 1.2, -0.6, 0.1], [0.6, 0.1, 0.6], '#9fd8ff', { m: 'glass', a: 0.6, rz: Math.PI / 2 });
        }
        pen.part(f, 'cyl', [0, 0.7, -0.2], [0.34, 0.3, 0.34], shade(c, -0.2), { m: 'metal' });
      }
    },
    // La Catrina's great hat heaped with flowers, a plume at the back
    catrina: function (pen, f, o) {
      var c = o.hatColour || '#2a1a2a', near = pen.near !== false;
      place(pen, f, 'brim', [0, -0.12, 0], [3.5, 1.0, 3.4], c, [0, 0, 0]);
      place(pen, f, 'cask', [0, -0.12, 0], [1.6, 0.58, 1.52], shade(c, 0.1), [0, 0, 0]);
      var cols = ['#e83a8a', '#ff9a1a', '#f2ece0', '#c8202a'];
      var n = near ? 8 : 4;
      for (var k = 0; k < n; k++) {
        var a = k / n * TAU + 0.3;
        pen.part(f, 'sph', [Math.sin(a) * 1.02, 0.24, Math.cos(a) * 0.98], [0.56, 0.44, 0.56], cols[k % cols.length]);
      }
      if (near) place(pen, f, 'feather', [0.5, 0.36, -0.55], [1.6, 1.6, 1.6], o.band || '#3a1a5a', [0, -0.5, 0],
                      { rx: 0.45, ry: Math.PI / 2, rz: -0.5 });
    },
    // a rebozo drawn up over the head, hanging down the back
    rebozo: function (pen, f, o) {
      var c = o.hatColour || '#4a2a5a';
      pen.part(f, 'rbox', [0, -0.08, -0.06], [1.62, 0.3, 1.6], c);
      for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.8, -0.66, -0.1], [0.12, 1.2, 1.5], c);
      pen.part(f, 'box', [0, -0.66, -0.8], [1.62, 1.3, 0.12], c);
      pen.part(f, 'box', [0, -1.62, -0.86], [1.74, 0.9, 0.12], shade(c, -0.1), { rx: 0.1 });
    },
    // a dancer's little silver tiara
    tiara: function (pen, f, o) {
      var c = o.hatColour || '#e8e8f0';
      pen.part(f, 'rbox', [0, -0.2, 0], [1.54, 0.1, 1.48], c, { m: 'metal' });
      if (pen.near !== false) {
        for (var k = -2; k <= 2; k++) {
          var up = 2 - Math.abs(k);
          pen.part(f, 'box', [k * 0.22, -0.08 + up * 0.04, 0.72], [0.08, 0.2 + up * 0.08, 0.05], c, { m: 'metal' });
        }
      }
    },
    // a Gnawa player's cap sewn with cowries, its long tassel (spun out
    // by o.tassel, the way o.tasselYaw says)
    gnawa: function (pen, f, o) {
      var c = o.hatColour || '#c83a3a';
      pen.part(f, 'cyl', [0, 0.14, 0], [1.4, 0.44, 1.36], c);
      pen.part(f, 'rbox', [0, -0.12, 0], [1.54, 0.14, 1.48], shade(c, -0.2));
      if (pen.near !== false) {
        for (var k = 0; k < 8; k++) {
          var a = k / 8 * TAU;
          pen.part(f, 'sph', [Math.sin(a) * 0.7, 0.14, Math.cos(a) * 0.68], [0.2, 0.26, 0.12], '#f2ece0', { ry: a });
        }
      }
      var tf = child(f, [0, 0.36, 0], 0, o.tasselYaw || 0, 0);
      pen.part(child(tf, [0, 0, 0], 0, 0, Math.PI - (o.tassel || 0.15)), 'box', [0, 0.8, 0], [0.1, 1.6, 0.1], '#1a1a1a');
    },
    // a close white skullcap
    kufi: function (pen, f, o) {
      place(pen, f, 'hemi', [0, -0.28, 0], [1.9, 1.1, 1.84], o.hatColour || '#f2ece0', [0, 0, 0]);
    },
    // a porter's or a bellhop's pillbox, worn a little to one side
    pillbox: function (pen, f, o) {
      var c = o.hatColour || '#8a1a24';
      var g = child(f, [0.12, 0, 0.05], 0, 0, -0.12);
      pen.part(g, 'cyl', [0, 0.2, 0], [1.2, 0.5, 1.2], c);
      pen.part(g, 'cyl', [0, 0.02, 0], [1.24, 0.12, 1.24], o.band || '#d8b84a', { m: 'metal' });
    },
    // a wireless operator's headphones
    headset: function (pen, f, o) {
      var c = o.hatColour || '#2a2a2e';
      pen.part(f, 'box', [0, 0.04, 0], [1.62, 0.1, 0.2], c);
      for (var s = -1; s <= 1; s += 2) {
        pen.part(f, 'box', [s * 0.79, -0.3, 0], [0.1, 0.66, 0.18], c);
        pen.part(f, 'cyl', [s * 0.82, -0.66, 0.02], [0.52, 0.18, 0.52], '#1a1a1e', { rz: Math.PI / 2 });
      }
    }
  };
  /* A hat worn at an angle: tipped forward (rx > 0) over the eyes, or back. */
  function tipped(hat, rx, rz) {
    var fn = typeof hat === 'function' ? hat : null;
    return function (pen, f, o) {
      var h = fn || HATS[hat] || (M() && M().HATS[hat]);
      if (h) h(pen, child(f, [0, -0.06, 0.05], rx || 0, 0, rz || 0), o);
    };
  }

  // ---------------------------------------------------------------- wear
  /* Small things worn that the shared library has not got: each a
     function (pen, frames, body) drawn after the figure (person's o.wear). */
  var WEAR = {
    bowtie: function (c) {
      return function (pen, fr, B) {
        if (pen.near === false) return;
        var T = fr.trunk, y = B.neck.y - 0.24, z = B.torso[0].size[2] / 2 + 0.05;
        pen.part(T, 'box', [-0.17, y, z], [0.28, 0.22, 0.06], c, { rz: 0.15 });
        pen.part(T, 'box', [0.17, y, z], [0.28, 0.22, 0.06], c, { rz: -0.15 });
        pen.part(T, 'box', [0, y, z + 0.02], [0.12, 0.14, 0.06], c);
      };
    },
    // a waistcoat's two fronts and its back, open at the throat
    waistcoat: function (c) {
      return function (pen, fr, B) {
        var T = fr.trunk, s0 = B.torso[0], s1 = B.torso[1];
        var z0 = s0.size[2] / 2 + 0.03, z1 = s1.size[2] / 2 + 0.03;
        for (var s = -1; s <= 1; s += 2) {
          pen.part(T, 'box', [s * 0.53, s0.y - 0.12, z0], [0.8, s0.size[1] - 0.24, 0.05], c, { rz: s * 0.07 });
          pen.part(T, 'box', [s * 0.49, s1.y + 0.06, z1], [0.9, s1.size[1] - 0.12, 0.05], c);
        }
        pen.part(T, 'box', [0, (s0.y + s1.y) / 2 + 0.06, -z0], [s0.size[0] - 0.16, 1.6, 0.05], c);
        if (pen.near !== false) {
          for (var b = 0; b < 3; b++) pen.part(T, 'box', [0.12, s1.y + 0.3 - b * 0.3, z1 + 0.03], [0.07, 0.07, 0.03], '#d8c890');
        }
      };
    },
    // a ballerina's tutu, round the hips
    tutu: function (c) {
      return function (pen, fr) {
        pen.part(fr.pelvis, 'cyl', [0, -0.04, 0], [3.1, 0.2, 2.9], c);
        pen.part(fr.pelvis, 'cyl', [0, 0.12, 0], [2.6, 0.18, 2.4], shade(c, 0.12));
      };
    },
    // a long string of pearls
    pearls: function (pen, fr, B) {
      if (pen.near === false) return;
      var T = fr.trunk, y = B.neck.y - 0.14, z = B.torso[0].size[2] / 2 + 0.05;
      for (var k = 0; k < 9; k++) {
        var a = (k - 4) / 4;
        pen.part(T, 'sph', [a * 0.46, y - 0.62 * (1 - a * a), z], [0.15, 0.15, 0.1], '#f4f0e6');
      }
    },
    // sleeve garters on both arms (a croupier, a clerk, a barman)
    garters: function (c) {
      return function (pen, fr, B) {
        if (pen.near === false) return;
        ['l', 'r'].forEach(function (s) {
          pen.part(fr.arm[s], 'rlimb', [0, -0.62, 0], [B.arm.size[0] + 0.08, 0.18, B.arm.size[2] + 0.08], c);
        });
      };
    },
    // a hard-hat diver's breastplate on the shoulders
    corselet: function (c) {
      return function (pen, fr) {
        pen.part(fr.trunk, 'rbox', [0, 1.88, 0], [2.3, 0.5, 1.4], c, { m: 'metal' });
        pen.part(fr.trunk, 'cyl', [0, 2.14, 0], [1.3, 0.24, 1.3], shade(c, -0.15), { m: 'metal' });
      };
    },
    // the barber's sheet over a customer, and the lather on his chin
    barbercape: function (pen, fr, B) {
      pen.part(fr.trunk, 'box', [0, 0.95, B.torso[0].size[2] / 2 + 0.1], [2.4, 2.2, 0.08], '#f6f4ee');
      pen.part(fr.trunk, 'cyl', [0, B.neck.y - 0.04, 0], [0.92, 0.22, 0.88], '#f6f4ee');
      pen.part(fr.head, 'rbox', [0, B.head.y - 0.36, B.head.size[2] / 2 + 0.03], [0.92, 0.4, 0.12], '#ffffff');
    },
    // a flyer's (or a lookout's) scarf streaming behind in the wind
    windscarf: function (c) {
      return function (pen, fr, B, o) {
        var T = fr.trunk, t = o.t || 0;
        pen.part(T, 'cyl', [0, B.neck.y - 0.04, 0], [0.98, 0.32, 0.94], c);
        for (var k = 0; k < 3; k++) {
          var fl = child(T, [0.3, B.neck.y - 0.1, -0.5 - k * 0.55], Math.sin(t * 9 - k) * 0.25, 0, 0);
          pen.part(fl, 'box', [0, 0, -0.3], [0.34, 0.08, 0.62], c);
        }
      };
    }
  };

  // --------------------------------------------------------------- props
  /* Things held, each on the level frame at the hand Mannequin.draw makes
     (y up, z the way the trunk faces, the origin where the fingers close;
     ``side`` -1 for the right hand, 1 for the left). */
  var PROPS = {
    // a waiter's salver with a drink or two on it
    tray: function (pen, h, o) {
      pen.part(h, 'cyl', [0, 0.46, 0.2], [2.0, 0.08, 2.0], '#c8ccd4', { m: 'metal' });
      pen.part(h, 'cyl', [0.4, 0.82, 0.4], [0.3, 0.64, 0.3], '#f2e8c8', { m: 'glass', a: 0.7 });
      pen.part(h, 'cyl', [-0.3, 0.76, 0.05], [0.26, 0.52, 0.26], '#c8402a', { m: 'glass', a: 0.75 });
      if (pen.near !== false) pen.part(h, 'cyl', [-0.05, 0.62, 0.62], [0.46, 0.26, 0.46], '#f2f0ea');
    },
    // a lantern hanging from its bail
    lantern: function (pen, h) {
      pen.part(h, 'box', [0, -0.34, 0.05], [0.06, 0.48, 0.06], '#2a2a2a');
      pen.part(h, 'box', [0, -0.58, 0.05], [0.76, 0.1, 0.76], '#3a3a3a', { m: 'metal' });
      pen.part(h, 'box', [0, -0.98, 0.05], [0.62, 0.7, 0.62], '#ffd27a', { m: 'neon', a: 0.9 });
      pen.part(h, 'box', [0, -1.38, 0.05], [0.76, 0.1, 0.76], '#3a3a3a', { m: 'metal' });
      if (pen.near !== false) pen.part(h, 'sph', [0, -0.98, 0.05], [2.6, 2.6, 2.6], '#ffd27a', { m: 'neon', a: 0.1 });
    },
    // a porter's suitcase
    suitcase: function (pen, h, o) {
      var c = o.propColour || '#7a4a2a';
      pen.part(h, 'box', [0, -0.08, 0.05], [0.5, 0.1, 0.12], '#2a1a12');
      pen.part(h, 'rbox', [0, -0.78, 0.05], [1.8, 1.3, 0.62], c);
      pen.part(h, 'box', [0, -0.78, 0.05], [1.84, 0.12, 0.66], '#c8a040', { m: 'metal' });
    },
    knife: function (pen, h) {
      pen.part(h, 'box', [0, 0, 0.05], [0.14, 0.16, 0.42], '#3a2418');
      pen.part(h, 'box', [0, -0.06, 0.6], [0.05, 0.34, 0.8], '#d8dce4', { m: 'metal' });
    },
    cleaver: function (pen, h) {
      pen.part(h, 'box', [0, 0, 0.0], [0.14, 0.16, 0.42], '#3a2418');
      pen.part(h, 'box', [0, -0.18, 0.55], [0.05, 0.62, 0.7], '#c8ccd4', { m: 'metal' });
    },
    // a ladle, its bowl down in the pot
    ladle: function (pen, h) {
      pen.part(h, 'cyl', [0, -0.55, 0.12], [0.08, 1.3, 0.08], '#c8ccd4', { m: 'metal', rx: 0.2 });
      pen.part(h, 'sph', [0, -1.18, 0.26], [0.46, 0.24, 0.46], '#c8ccd4', { m: 'metal' });
    },
    // a wooden spoon
    spoon: function (pen, h) {
      pen.part(h, 'cyl', [0, -0.5, 0.12], [0.1, 1.2, 0.1], '#c8a070', { rx: 0.2 });
      pen.part(h, 'sph', [0, -1.12, 0.24], [0.26, 0.16, 0.36], '#c8a070');
    },
    // a book held open in both hands (in the right: the left steadies it)
    book: function (pen, h, o, side) {
      var c = o.propColour || '#6a1a1a', x = -side * 0.42;
      pen.part(h, 'box', [x, 0.12, 0.12], [1.3, 0.08, 0.92], c);
      pen.part(h, 'box', [x - 0.31, 0.18, 0.12], [0.6, 0.06, 0.84], '#f2ead8', { rz: -0.08 });
      pen.part(h, 'box', [x + 0.31, 0.18, 0.12], [0.6, 0.06, 0.84], '#f2ead8', { rz: 0.08 });
    },
    // a newspaper opened out
    newspaper: function (pen, h, o, side) {
      var x = -side * 0.42;
      pen.part(h, 'box', [x - 0.55, 0.62, 0.1], [1.1, 1.5, 0.04], '#e8e2d2', { ry: 0.12, dec: 'newspaper' });
      pen.part(h, 'box', [x + 0.55, 0.62, 0.1], [1.1, 1.5, 0.04], '#e8e2d2', { ry: -0.12 });
    },
    // a clipboard, read
    clipboard: function (pen, h, o, side) {
      var x = -side * 0.42;
      pen.part(h, 'box', [x, 0.14, 0.12], [0.9, 0.06, 1.2], '#8a6a44');
      pen.part(h, 'box', [x, 0.18, 0.1], [0.78, 0.04, 0.96], '#f2f0ea');
      pen.part(h, 'box', [x, 0.2, 0.6], [0.4, 0.08, 0.14], '#8a8e96', { m: 'metal' });
    },
    // the conductor's baton
    baton: function (pen, h) {
      pen.part(h, 'cyl', [0, 0.3, 0.55], [0.06, 1.4, 0.06], '#f6f4ee', { rx: 1.05 });
      pen.part(h, 'cyl', [0, 0.02, 0.06], [0.14, 0.26, 0.14], '#c8b890', { rx: 1.05 });
    },
    // a glass of champagne (or wine)
    coupe: function (pen, h, o) {
      pen.part(h, 'cyl', [0, 0.12, 0.25], [0.08, 0.5, 0.08], '#e8f4ff', { m: 'glass', a: 0.6 });
      pen.part(h, 'cyl', [0, -0.12, 0.25], [0.36, 0.04, 0.36], '#e8f4ff', { m: 'glass', a: 0.6 });
      pen.part(h, 'cyl', [0, 0.46, 0.25], [0.5, 0.22, 0.5], o.propColour || '#f2e08a', { m: 'glass', a: 0.75 });
    },
    // a teacup on its saucer (a nice cup of tea, officer)
    teacup: function (pen, h) {
      pen.part(h, 'cyl', [0, 0.08, 0.35], [0.9, 0.06, 0.9], '#f2f0ea');
      pen.part(h, 'cyl', [0, 0.32, 0.35], [0.5, 0.42, 0.5], '#f2f0ea');
    },
    bottle: function (pen, h, o) {
      pen.part(h, 'cyl', [0, 0.25, 0.3], [0.42, 0.95, 0.42], o.propColour || '#2a5a2a', { m: 'glass', a: 0.85 });
      pen.part(h, 'cyl', [0, 0.9, 0.3], [0.18, 0.4, 0.18], o.propColour || '#2a5a2a', { m: 'glass', a: 0.85 });
    },
    // the barman's cocktail shaker
    shaker: function (pen, h) {
      pen.part(h, 'cyl', [0, 0.32, 0.25], [0.5, 1.1, 0.5], '#c8ccd4', { m: 'metal' });
      pen.part(h, 'cone', [0, 1.0, 0.25], [0.42, 0.3, 0.42], '#c8ccd4', { m: 'metal' });
    },
    // a hand of cards, fanned
    cards: function (pen, h) {
      for (var c = 0; c < 4; c++) {
        pen.part(child(h, [0, 0.1, 0.3], -0.9, (c - 1.5) * 0.26, 0), 'box', [0, 0.3, 0], [0.5, 0.7, 0.03], '#f2f0ea');
      }
    },
    // the croupier's rake
    rake: function (pen, h) {
      pen.part(h, 'box', [0, -0.1, 1.4], [0.08, 0.08, 2.8], '#5a3a24', { rx: 0.18 });
      pen.part(h, 'box', [0, -0.62, 2.76], [0.7, 0.14, 0.06], '#5a3a24');
    },
    razor: function (pen, h) {
      pen.part(h, 'box', [0, 0.02, 0.18], [0.1, 0.16, 0.4], '#2a2a2a');
      pen.part(h, 'box', [0, 0.1, 0.5], [0.04, 0.24, 0.5], '#d8dce4', { m: 'metal' });
    },
    // a copper's night stick, up the forearm
    nightstick: function (pen, h) {
      pen.part(h, 'cyl', [0, 0.38, 0.4], [0.2, 1.7, 0.2], '#2a1a14', { rx: 0.95 });
    },
    // an open fan (La Catrina fanning herself)
    fan: function (pen, h, o) {
      var c = o.propColour || '#1a1a1a';
      for (var k = 0; k < 6; k++) {
        pen.part(child(h, [0, 0.1, 0.15], -0.3, 0, (k - 2.5) * 0.3), 'box', [0, 0.5, 0], [0.32, 1.0, 0.03], k % 2 ? c : '#c8202a');
      }
    },
    // the sculptor's mallet
    mallet: function (pen, h) {
      pen.part(h, 'cyl', [0, 0.3, 0.1], [0.1, 0.9, 0.1], '#8a6a44');
      pen.part(h, 'cyl', [0, 0.82, 0.1], [0.5, 0.6, 0.5], '#6a4a2a', { rz: Math.PI / 2 });
    },
    chisel: function (pen, h) {
      pen.part(h, 'cyl', [0, 0.0, 0.4], [0.12, 0.9, 0.12], '#9a9ea6', { m: 'metal', rx: Math.PI / 2 });
    },
    // a switch, for a mule
    switch_: function (pen, h) {
      pen.part(h, 'cyl', [0, 0.5, 0.7], [0.06, 1.9, 0.06], '#6a4a2a', { rx: 0.9 });
    },
    // a wrench (a mechanic's)
    wrench: function (pen, h) {
      pen.part(h, 'box', [0, -0.3, 0.12], [0.12, 0.9, 0.2], '#8a8e96', { m: 'metal' });
      pen.part(h, 'box', [0, -0.8, 0.12], [0.36, 0.2, 0.22], '#8a8e96', { m: 'metal' });
    },
    // an oil can
    oilcan: function (pen, h) {
      pen.part(h, 'cyl', [0, -0.3, 0.2], [0.6, 0.5, 0.6], '#a8282a', { m: 'metal' });
      pen.part(h, 'cyl', [0, -0.1, 0.55], [0.08, 0.8, 0.08], '#8a8e96', { m: 'metal', rx: 1.1 });
    },
    cigar: function (pen, h) {
      pen.part(h, 'cyl', [0, 0.1, 0.3], [0.14, 0.6, 0.14], '#5a3a24', { rx: Math.PI / 2 - 0.2 });
      pen.part(h, 'cyl', [0, 0.16, 0.6], [0.15, 0.06, 0.15], '#ff6a2a', { m: 'neon', rx: Math.PI / 2 - 0.2 });
    },
    wateringcan: function (pen, h) {
      pen.part(h, 'cyl', [0, -0.25, 0.35], [0.7, 0.7, 0.9], '#5a8a6a', { m: 'metal', rx: Math.PI / 2 });
      pen.part(h, 'cyl', [0, -0.05, 1.05], [0.1, 0.9, 0.1], '#5a8a6a', { m: 'metal', rx: 1.0 });
      pen.part(h, 'cyl', [0, 0.2, 1.4], [0.24, 0.1, 0.24], '#5a8a6a', { m: 'metal', rx: 1.0 });
    },
    notebook: function (pen, h, o, side) {
      var x = -side * 0.42;
      pen.part(h, 'box', [x, 0.14, 0.12], [0.8, 0.06, 1.0], '#3a3a40');
      pen.part(h, 'box', [x, 0.18, 0.12], [0.7, 0.04, 0.9], '#f2ead8');
    },
    // a mug of tea or coffee
    mug: function (pen, h, o, side) {
      var Mq = M();
      if (Mq) Mq.PROPS.mug(pen, h, o, side);
    }
  };
  function propOf(name) {
    if (typeof name === 'function') return name;
    var Mq = M();
    return PROPS[name] || (Mq && Mq.PROPS[name]) || null;
  }

  // --------------------------------------------------------------- roles
  /* The people a map places by name, by what they do: hat, kit, wear. */
  var ROLES = {
    waiter: { wear: [WEAR.bowtie('#1a1a1e'), WEAR.waistcoat('#1a1a1e')] },
    steward: { wear: [WEAR.bowtie('#1a1a1e')], kit: [{ k: 'apron', c: '#f6f4ee' }] },
    chef: { hat: 'chef', kit: [{ k: 'apron', c: '#f6f4ee' }, { k: 'neckerchief', c: '#f6f4ee' }] },
    cook: { hat: 'chef', kit: [{ k: 'apron', c: '#f6f4ee' }] },
    maid: { hat: HATS.maidcap, kit: [{ k: 'apron', c: '#f6f4ee' }] },
    porter: { hat: HATS.pillbox, hatColour: '#8a1a24', wear: [WEAR.bowtie('#1a1a1e')] },
    copper: { hat: 'peaked', hatColour: '#1e2a4a', band: '#141a2a' },
    officer: { hat: 'peaked', hatColour: '#1e2a4a', band: '#141a2a', kit: [{ k: 'tie', c: '#1a1a1e' }] },
    captain: { hat: 'peaked', hatColour: '#f2f2ee', band: '#1a1a22', kit: [{ k: 'tie', c: '#1a1a1e' }] },
    musician: { wear: [WEAR.bowtie('#1a1a1e')] },
    worker: { hat: HATS.flatcap, kit: [{ k: 'neckerchief', c: '#c8282a' }] },
    stagehand: { hat: HATS.flatcap, hatColour: '#2a2a30', kit: [{ k: 'apron', c: '#5a4a3a' }] },
    // the hacienda's: a straw sombrero and a red kerchief
    campesino: { hat: HATS.sombrero, hatColour: '#d8c898', kit: [{ k: 'neckerchief', c: '#b82a2a' }] },
    // the tomb's workmen, in white turbans
    fellah: { hat: HATS.turban, hatColour: '#f2ece0' },
    // the expedition's own people: a sun helmet
    excavator: { hat: HATS.pith, kit: [{ k: 'neckerchief', c: '#c8a040' }] },
    // the riad's and the souk's
    souk: { hat: HATS.fez, hatColour: '#b8242a' },
    // the station's crew
    aquanaut: { hat: 'cap', hatColour: '#2a4a8a', kit: [{ k: 'lanyard', c: '#e8783a' }] },
    engineer: { hat: 'hardhat', hatColour: '#f2c83a', kit: [{ k: 'vest', c: '#e8783a' }] },
    scientist: { hat: 'visor', hatColour: '#f2f2ee', kit: [{ k: 'lanyard', c: '#2f6ad8' }] },
    // a passenger, a guest
    lady: { hat: HATS.cloche, hatColour: '#5a2a4a', band: '#e8c060', wear: [WEAR.pearls] },
    gent: { hat: HATS.fedora, hatColour: '#4a3a2a', kit: [{ k: 'tie', c: '#5a1a1a' }] },
    // in mourning at a grave, or at prayer
    mourner: { hat: HATS.rebozo, hatColour: '#3a2a4a' },
    // behind a counter: an eyeshade, sleeve garters, an apron
    storekeeper: { hat: 'visor', hatColour: '#2a6a3a', wear: [WEAR.garters('#1a1a1e')], kit: [{ k: 'apron', c: '#e8e0d0' }] },
    newsboy: { hat: HATS.flatcap, hatColour: '#6a5a48', kit: [{ k: 'satchel', c: '#8a6a44' }] },
    laundryman: { hat: HATS.flatcap, hatColour: '#2a2a30', kit: [{ k: 'apron', c: '#f2f0ea' }] },
    // a night watchman by his hut
    guard: { hat: HATS.turban, hatColour: '#e8e0d0', kit: [{ k: 'scarf', c: '#3a5a8a' }] },
    gardener: { hat: 'sunhat', hatColour: '#d8c898', band: '#3a6a2a', kit: [{ k: 'apron', c: '#3a6a3a' }] },
    usher: { hat: HATS.pillbox, hatColour: '#8a1a24', wear: [WEAR.bowtie('#1a1a1e')] },
    barman: { wear: [WEAR.bowtie('#1a1a1e'), WEAR.waistcoat('#5a1a24'), WEAR.garters('#1a1a1e')] },
    none: {}
  };

  global.WdRig = {
    statue: statue, flame: flame, puff: puff, along: along, pathLength: pathLength, dist: dist, lerp: lerp,
    wrap: wrap, clamp: clamp, smooth: smooth, mix: mix,
    person: person, reach: reach, body: body, pose: pose, strider: strider, tipped: tipped,
    HATS: HATS, WEAR: WEAR, PROPS: PROPS, ROLES: ROLES, prop: propOf
  };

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
  /* A frame at ``from`` (in ``f``) with its +z pointing at ``to``. */
  function aimed(f, from, to, roll) {
    var dx = to[0] - from[0], dy = to[1] - from[1], dz = to[2] - from[2];
    return child(f, from, -Math.atan2(dy, Math.hypot(dx, dz)), Math.atan2(dx, dz), roll || 0);
  }
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function addv(a, b, k) { return [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k]; }
  function unit(v) { var l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }
  function mixv(a, b, k) { return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; }

  /* Where a hand at ``x`` across and ``hy`` up from the waist (as the
     trunk leans ``lean`` forward) is when the rigid arm reaches it: the
     point in the trunk to aim at (its z, how far ahead, is what the arm's
     length leaves). */
  function grip(side, x, hy, lean) {
    var B = body(), ax = B ? B.arm.x : 1.36, ay = B ? B.arm.y : 1.98, len = B ? B.arm.size[1] - 0.12 : 1.9;
    lean = lean || 0;
    var dx = x - side * ax, r = Math.sqrt(Math.max(0.01, len * len - dx * dx));
    var v = clamp((hy - ay * Math.cos(lean)) / r, -1, 1);
    var th = Math.acos(v) - lean;
    return [x, ay + r * Math.cos(th), r * Math.sin(th)];
  }

  /* A broom's or a mop's handle through both hands (world points, the
     upper first) and on down to the floor at ``floorY``, its head there. */
  function pole(pen, up, low, floorY, kind) {
    var d = unit(sub(low, up));
    if (d[1] > -0.25) d = unit([d[0], -0.25, d[2]]);
    var k = Math.min(5.2, (up[1] - floorY - 0.2) / -d[1]);
    var end = addv(up, d, k), top = addv(up, d, -0.5);
    pen.rod(top, end, 0.13, kind === 'paddle' ? '#8a6a44' : '#a07a52');
    var f = frame(end, Math.atan2(d[0], d[2]), 1);
    if (kind === 'paddle') {
      pen.part(f, 'box', [0, 0.5, 0], [0.12, 1.4, 0.8], '#8a6a44', { rx: -Math.atan2(d[1], Math.hypot(d[0], d[2])) - Math.PI / 2 });
    } else if (kind === 'mop') {
      pen.part(f, 'cyl', [0, 0.0, 0.1], [1.1, 0.36, 1.0], '#e8e4d8');
      if (pen.near) for (var s = 0; s < 5; s++) pen.part(f, 'box', [-0.4 + s * 0.2, -0.12, 0.3 + (s % 2) * 0.15], [0.12, 0.08, 0.7], '#d8d4c8');
    } else {
      pen.part(f, 'box', [0, 0.12, 0], [1.6, 0.26, 0.4], '#6a4a2a');
      pen.part(f, 'box', [0, -0.08, 0.04], [1.5, 0.3, 0.3], '#c8a860');
    }
  }

  // ---------------------------------------------------------- instruments
  /* Something played: play(name, t, seed, opts) -> {o, draw(pen, frames)}.
     These arms are straight, so every instrument is held where a hand at
     the end of a straight arm can be on it, and drawn from where the
     hands really are (reach), never the other way round. */
  var PLAYS = {
    // under the chin on the left, the bow across it near the bridge
    violin: function (t, seed) {
      var s = 0.5 + 0.5 * Math.sin(t * 3.2 + seed * 1.7);
      var L = grip(1, 0.95, 2.25), R = grip(-1, lerp(-0.05, -1.0, s), lerp(2.42, 2.26, s));
      // it rests on the collarbone under the jaw and lies along the top of
      // the left arm out to the hand on its neck
      var chin = [0.4, 2.22, 0.46], tip = reach(1, L);
      return {
        o: { aimL: L, aimR: R, turn: 0.42, tilt: -0.28, nod: 0.12 + Math.sin(t * 1.6 + seed) * 0.04, lean: 0.04 },
        draw: function (pen, fr) {
          var V = aimed(fr.trunk, chin, [tip[0] - 0.04, tip[1] + 0.44, tip[2] + 0.05], -0.45);
          violinBody(pen, V, 1.15);
          bow(pen, fr.trunk, reach(-1, R), Rigs.point(V, [0, 0.2, 0.62]), 2.4);
        }
      };
    },
    // a cello stood on its pin in front of the player, the bow across it
    cello: function (t, seed) {
      var s = 0.5 + 0.5 * Math.sin(t * 2.2 + seed * 1.3);
      var L = grip(1, 0.46, 1.35), R = grip(-1, lerp(-0.25, -0.85, s), lerp(0.62, 0.42, s));
      return {
        o: { aimL: L, aimR: R, nod: 0.3, turn: 0.15, tilt: -0.1, lean: 0.08 },
        draw: function (pen, fr) {
          var lh = reach(1, L);
          var foot = [0.15, -1.95, 1.65], top = [lh[0] - 0.12, lh[1] + 0.6, lh[2] - 0.1];
          var C = aimed(fr.trunk, foot, top, 0);
          // its axis is +z in C: the pin, the body low, the neck up
          // through the left hand
          pen.part(C, 'cyl', [0, 0, 0.3], [0.06, 0.06, 0.6], '#3a3a40', { rx: Math.PI / 2 });
          pen.part(C, 'rbox', [0, 0, 1.25], [1.5, 0.62, 1.2], '#7a3a14');
          pen.part(C, 'rbox', [0, 0, 1.9], [1.05, 0.58, 0.5], '#7a3a14');
          pen.part(C, 'rbox', [0, 0, 2.45], [1.2, 0.58, 0.85], '#7a3a14');
          pen.part(C, 'box', [0, -0.18, 3.5], [0.2, 0.16, 2.0], '#2a1a10');
          pen.part(C, 'box', [0, -0.12, 4.55], [0.26, 0.3, 0.3], '#4a2a14');
          bow(pen, fr.trunk, reach(-1, R), Rigs.point(C, [0, -0.32, 1.9]), 2.4);
        }
      };
    },
    // the double bass: the same, taller, plucked
    bass: function (t, seed) {
      var pl = Math.abs(Math.sin(t * 6.4 + seed));
      var L = grip(1, 0.62, 2.05), R = grip(-1, -0.4 - pl * 0.12, 0.62 + pl * 0.08);
      return {
        o: { aimL: L, aimR: R, nod: 0.15, turn: 0.25, lean: 0.05 },
        draw: function (pen, fr) {
          var lh = reach(1, L);
          var foot = [0.25, -1.95, 1.75], top = [lh[0] - 0.1, lh[1] + 0.9, lh[2] - 0.12];
          var C = aimed(fr.trunk, foot, top, 0);
          pen.part(C, 'cyl', [0, 0, 0.3], [0.06, 0.06, 0.6], '#3a3a40', { rx: Math.PI / 2 });
          pen.part(C, 'rbox', [0, 0, 1.4], [1.9, 0.8, 1.6], '#6a3414');
          pen.part(C, 'rbox', [0, 0, 2.2], [1.3, 0.74, 0.6], '#6a3414');
          pen.part(C, 'rbox', [0, 0, 2.85], [1.5, 0.72, 1.0], '#6a3414');
          pen.part(C, 'box', [0, -0.24, 4.1], [0.22, 0.18, 2.4], '#2a1a10');
          pen.part(C, 'box', [0, -0.16, 5.35], [0.3, 0.34, 0.34], '#4a2a14');
        }
      };
    },
    // the French horn: the bell down at the right hip with the hand in it,
    // the left on the valves, the mouthpipe up to the lips
    horn: function (t, seed) {
      var L = grip(1, 0.18, 1.62), R = grip(-1, -0.75, 1.0);
      return {
        o: { aimL: L, aimR: R, nod: 0.1 + Math.sin(t * 1.3 + seed) * 0.05, turn: -0.05 },
        draw: function (pen, fr) {
          var lh = reach(1, L), rh = reach(-1, R);
          var coil = mixv(lh, rh, 0.45);
          var H = child(fr.trunk, [coil[0], coil[1], coil[2] - 0.15], 0, 0.5, 0);
          pen.part(H, 'torus', [0, 0, 0], [1.4, 0.2, 1.4], '#d8b040', { m: 'metal', rz: Math.PI / 2 });
          pen.part(H, 'torus', [0, 0, 0], [0.9, 0.16, 0.9], '#d8b040', { m: 'metal', rz: Math.PI / 2 });
          var bell = aimed(fr.trunk, rh, [rh[0] - 0.6, rh[1] - 0.25, rh[2] - 0.9], 0);
          pen.part(bell, 'cone', [0, 0, 0.35], [1.1, 0.7, 1.1], '#d8b040', { m: 'metal', rx: -Math.PI / 2 });
          pen.rod(Rigs.point(fr.trunk, [lh[0], lh[1] + 0.1, lh[2]]), Rigs.point(fr.head, [0, 0.32, 0.72]), 0.1, '#d8b040', { m: 'metal' });
        }
      };
    },
    // the trumpet: up at the lips, both hands on it, the bell lifted on a
    // solo (o.solo)
    trumpet: function (t, seed, op) {
      var up = op && op.solo ? 0.35 : 0;
      var L = grip(1, 0.18, 2.42 + up * 0.5), R = grip(-1, -0.12, 2.3 + up * 0.5);
      return {
        o: { aimL: L, aimR: R, nod: -0.1 - up + Math.sin(t * 2.4 + seed) * 0.05, lean: up ? -0.12 : 0.03 },
        draw: function (pen, fr) {
          var mouth = Rigs.point(fr.head, [0, 0.3, 0.74]);
          var H = child(frame(mouth, 0, 1), [0, 0, 0], 0, 0, 0);
          var A = child(fr.head, [0, 0.3, 0.74], 0.02, 0, 0);
          pen.part(A, 'cyl', [0, 0, 0.75], [0.16, 1.5, 0.16], '#d8b040', { m: 'metal', rx: Math.PI / 2 });
          pen.part(A, 'box', [0, -0.14, 0.7], [0.22, 0.3, 0.5], '#d8b040', { m: 'metal' });
          pen.part(A, 'cone', [0, 0, 1.6], [0.7, 0.5, 0.7], '#d8b040', { m: 'metal', rx: -Math.PI / 2 });
          return H;
        }
      };
    },
    // the saxophone down the front, the bell at the right hip
    sax: function (t, seed) {
      var k = Math.sin(t * 5 + seed) * 0.04;
      var L = grip(1, 0.1, 1.45 + k), R = grip(-1, -0.3, 0.75 - k);
      return {
        o: { aimL: L, aimR: R, nod: 0.12, lean: 0.06 + Math.sin(t * 1.6 + seed) * 0.05 },
        draw: function (pen, fr) {
          var lh = reach(1, L), rh = reach(-1, R);
          var top = [0, 2.3, 0.85], low = [rh[0] + 0.05, rh[1] - 0.45, rh[2] + 0.1];
          pen.rod(Rigs.point(fr.head, [0, 0.3, 0.72]), Rigs.point(fr.trunk, top), 0.14, '#d8b040', { m: 'metal' });
          pen.rod(Rigs.point(fr.trunk, top), Rigs.point(fr.trunk, low), 0.34, '#d8b040', { m: 'metal' });
          var b = aimed(fr.trunk, low, [low[0] - 0.1, low[1] + 0.5, low[2] + 0.5], 0);
          pen.part(b, 'cone', [0, 0, 0.3], [0.7, 0.6, 0.7], '#d8b040', { m: 'metal', rx: -Math.PI / 2 });
          if (pen.near) for (var v = 0; v < 3; v++) pen.part(fr.trunk, 'box', mixv(lh, rh, 0.2 + v * 0.3), [0.12, 0.12, 0.12], '#f2ead8');
        }
      };
    },
    // a guitar (the vihuela, the guitarron with o.big): Mannequin's own
    guitar: function () { return { o: { play: 'guitar' }, draw: null }; },
    // timpani or a drum: a stick in each hand, coming down in turn on the
    // head ``o.top`` up from the waist, ``o.at`` ahead
    drum: function (t, seed, op) {
      var hy = (op && op.top !== undefined ? op.top : 1.2), zf = op && op.at || 1.5;
      var hit = t * 6.4 + seed;
      var l = Math.max(0, Math.sin(hit)), r = Math.max(0, -Math.sin(hit));
      var L = grip(1, 0.55, hy + 0.15 + l * 0.5, 0.1), R = grip(-1, -0.55, hy + 0.15 + r * 0.5, 0.1);
      return {
        o: { aimL: L, aimR: R, lean: 0.1, nod: 0.35, tipL: -0.6 + l * 0.8, tip: -0.6 + r * 0.8, holdL: stick, hold: stick }
      };
    }
  };
  function stick(pen, h) {
    pen.part(h, 'cyl', [0, -0.1, 0.45], [0.08, 0.9, 0.08], '#c8a070', { rx: 1.2 });
    pen.part(h, 'sph', [0, -0.27, 0.85], [0.24, 0.24, 0.24], '#f2ead8');
  }
  function violinBody(pen, V, s) {
    pen.part(V, 'rbox', [0, 0, 0.42 * s], [0.62 * s, 0.24 * s, 0.86 * s], '#8a4a1a');
    pen.part(V, 'box', [0, 0.02, 1.08 * s], [0.12 * s, 0.1 * s, 0.6 * s], '#2a1a10');
    pen.part(V, 'box', [0, 0.02, 1.42 * s], [0.16 * s, 0.18 * s, 0.14 * s], '#4a2a14');
  }
  /* A bow held at its frog in the hand at ``h`` (trunk) and drawn across
     the strings at ``c`` (world), ``len`` long. */
  function bow(pen, T, h, c, len) {
    var a = Rigs.point(T, h), d = unit(sub(c, a));
    pen.rod(a, addv(a, d, len), 0.07, '#5a3a24');
    if (pen.near) pen.rod(addv(a, [0, -0.08, 0], 1), addv(addv(a, d, len), [0, -0.08, 0], 1), 0.04, '#f2ead8');
  }
  function play(name, t, seed, op) { var p = PLAYS[name]; return p ? p(t, seed || 0, op || {}) : null; }
  global.WdRig.play = play;
  global.WdRig.grip = grip;
  global.WdRig.pole = pole;
  global.WdRig.aimed = aimed;
  global.WdRig.violinBody = violinBody;
  global.WdRig.bow = bow;

  /* Somebody walking a beat: along ``path`` (world points) and back, at
     ``speed``, pausing ``pause`` seconds at each end (turning round there);
     ``look`` a role (ROLES); ``carry`` 'tray', 'lamp', 'mop' or
     'suitcase'.  The stride is matched to the ground covered. */
  Rigs.register('wd_walker', function (spec) {
    var path = spec.path || [spec.p, spec.p];
    var len = Math.max(1, pathLength(path)), speed = spec.speed || 4, pause = Math.max(1.2, spec.pause || 2);
    var leg = len / speed, cycle = 2 * (leg + pause), seed = spec.seed || 0;
    var role = ROLES[spec.look] || ROLES.none, carry = spec.carry || null;
    var mid = along(path, 0.5);
    var steps = strider(len, carry === 'mop' ? 0.32 : 0.5);
    function at(d) { return along(path, clamp(d, 0, len) / len); }
    function heading(d) {
      var a = at(d - 1.4), b = at(d + 1.4);
      return Math.atan2(b[0] - a[0], b[2] - a[2]);
    }
    var endIn = heading(len), startOut = heading(0);
    return {
      radius: len / 2 + 20,
      at: [mid[0], mid[1], mid[2]],
      draw: function (pen, t) {
        if (!M()) return;
        var c = ((t + seed * 3.7) % cycle + cycle) % cycle;
        var d, walked = 0, moving = true, yaw;
        if (c < leg) { d = c * speed; walked = d; yaw = heading(d); }
        else if (c < leg + pause) {
          // round at the far end, a step or two on the spot
          var k = smooth((c - leg - 0.2) / (pause - 0.5));
          d = len; moving = false; yaw = endIn + Math.PI * k;
          walked = k > 0 && k < 1 ? (c - leg) * 2.2 : 0;
        } else if (c < 2 * leg + pause) { d = len - (c - leg - pause) * speed; walked = len - d; yaw = heading(d) + Math.PI; }
        else {
          var k2 = smooth((c - 2 * leg - pause - 0.2) / (pause - 0.5));
          d = 0; moving = false; yaw = startOut + Math.PI * (k2 - 1);
          walked = k2 > 0 && k2 < 1 ? (c - 2 * leg - pause) * 2.2 : 0;
        }
        var p = at(d);
        var o = moving ? steps(walked) : mix(pose('idle', t, seed), walked ? pose('walk', walked / 1.9 * Math.PI, 0.18) : null);
        o = mix(o, role, { t: t, seed: seed, scale: spec.scale || 1 });
        if (carry === 'tray') {
          o.aimL = [0.95, 1.32, 1.5]; o.holdL = 'tray'; o.tipL = 0;
        } else if (carry === 'lamp') {
          o.ra = -0.55; o.rx = 0.12; o.hold = PROPS.lantern;
        } else if (carry === 'stick') {
          // a copper's night stick swinging from its loop
          o.hold = PROPS.nightstick; o.tip = -1.0 + (o.ra || 0) * 0.5;
        } else if (carry === 'suitcase') {
          o.ra = 0.04; o.rx = 0.2; o.hold = PROPS.suitcase; o.sway = (o.sway || 0) + 0.05;
        } else if (carry === 'mop') {
          var sw = Math.sin(t * 2.2 + seed);
          o.lean = 0.2; o.nod = 0.3; o.twist = sw * 0.2;
          o.aimR = grip(-1, 0.05 + sw * 0.3, 1.45, 0.2); o.aimL = grip(1, 0.42 + sw * 0.35, 0.82, 0.2);
        }
        var f = frame([p[0], p[1], p[2]], yaw, 1);
        var fr = person(pen, f, o);
        if (fr && carry === 'mop') pole(pen, fr.hand.r.p, fr.hand.l.p, p[1], 'mop');
      }
    };
  });

  /* The surgery's anatomical skeleton on its stand: a thing, not a person
     (kept as it always was). */
  function skeleton(spec) {
    var look = { skin: '#f2ece0', shirt: '#1a1a1a', pants: '#1a1a1a', bones: '#f2ece0', hands: '#f2ece0', eyes: '#1a1a1a' };
    return {
      radius: 20,
      draw: function (pen, t) {
        var ph = t + (spec.seed || 0) * 2.3;
        statue(pen, frame(spec.p, spec.yaw || 0, spec.scale || 1), look,
               { la: Math.sin(ph * 0.5) * 0.08, ra: -Math.sin(ph * 0.5) * 0.08, turn: Math.sin(ph * 0.3) * 0.6 });
      }
    };
  }

  /* Somebody busy in one spot, facing ``yaw``: ``act`` play (``thing``: a
     violin, cello, horn, drum, piano, bass, trumpet, sax), conduct, sit,
     read, chop, stir, sweep or mop, wave, pray (kneeling), dance, or
     stand; ``look`` a role (ROLES).  ``seat`` is the height of what they
     sit on over ``p`` (sit, piano; read and the strings too when given);
     ``top`` the height of the worktop, the keys or the drum's head over
     ``p`` (chop, stir, piano, drum); ``hold`` names what is in the hand
     where it is not the act's own. */
  Rigs.register('wd_npc', function (spec, ctx) {
    if (spec.look === 'skeleton') return skeleton(spec);
    var act = spec.act || 'stand', seed = spec.seed || 0, thing = spec.thing || 'violin';
    var role = mix(ROLES[spec.look] || ROLES.none);
    if (spec.hat) role.hat = HATS[spec.hat] || spec.hat;
    if (spec.hatColour) role.hatColour = spec.hatColour;
    var seat = spec.seat, top = spec.top;
    return {
      radius: 30,
      draw: function (pen, t) {
        if (!M()) return;
        var ph = t + seed * 2.3;
        var f = frame(spec.p, spec.yaw || 0, spec.scale || 1);
        // a stool or a bench of their own to sit on, a keyboard on an
        // upright that has none
        if (spec.bench && seat !== undefined) {
          pen.part(f, 'box', [0, seat - 0.12, -0.15], [spec.bench > 1 ? spec.bench : 1.9, 0.24, 1.4], '#4a3020');
          pen.part(f, 'box', [0, (seat - 0.24) / 2, -0.15], [(spec.bench > 1 ? spec.bench : 1.9) - 0.3, seat - 0.24, 1.0], '#3a2418');
        }
        if (spec.keys && top !== undefined) {
          pen.part(f, 'box', [0, top - 0.1, spec.keys > 1 ? spec.keys : 1.55], [4.2, 0.2, 0.7], '#f2ece0');
          pen.part(f, 'box', [0, top + 0.12, (spec.keys > 1 ? spec.keys : 1.55) + 0.35], [4.4, 0.3, 0.2], '#2a1a12');
        }
        var o, inst = null, extra = null;
        var floorY = spec.p[1];
        if (act === 'play') {
          if (thing === 'piano') {
            var ky = (top === undefined ? 3.0 : top) - 2.0 + 0.12;
            var s = seat === undefined ? 1.4 : seat;
            var waist = s + 0.51;
            var hy = ky + 2.0 - waist;                       // the keys over the seated waist
            o = { sit: 'chair', seat: s, lean: 0.1, nod: 0.3 + Math.sin(ph * 1.1) * 0.08,
                  aimL: grip(1, 0.42 + Math.sin(ph * 1.3) * 0.25, hy + Math.max(0, Math.sin(ph * 9)) * 0.12, 0.1),
                  aimR: grip(-1, -0.42 + Math.sin(ph * 0.9) * 0.25, hy + Math.max(0, Math.cos(ph * 11)) * 0.12, 0.1),
                  sway: Math.sin(ph * 0.8) * 0.05 };
          } else {
            var dt = thing === 'drum' ? { top: (top === undefined ? 3.4 : top) - 2.0, at: 1.5 } : {};
            inst = play(thing, ph, seed, dt);
            o = inst ? inst.o : {};
            if (seat !== undefined) o = mix(o, { sit: 'chair', seat: seat });
          }
        } else if (act === 'conduct') {
          // the beat in four: down, in, out, up; the left hand marking the
          // dynamics, now and then a cue
          var b = (ph * 1.6) % 4, bi = Math.floor(b), u = b - bi;
          var pts = [[-0.3, 2.3], [-0.2, 1.3], [0.35, 1.6], [-0.8, 1.7]];
          var p0 = pts[bi], p1 = pts[(bi + 1) % 4], e = smooth(u * 1.6);
          o = { aimR: grip(-1, lerp(p0[0], p1[0], e), lerp(p0[1], p1[1], e) - Math.sin(u * Math.PI) * 0.15),
                aimL: grip(1, 0.9, 1.5 + Math.max(0, Math.sin(ph * 0.4)) * 0.8), hold: PROPS.baton,
                lean: 0.06 + Math.sin(ph * 0.8) * 0.04, nod: -0.05, turn: Math.sin(ph * 0.3) * 0.4 };
        } else if (act === 'dance') {
          o = mix(pose('cheer', ph, seed), { bob: Math.abs(Math.sin(ph * 3)) * 0.4 });
          f = child(f, [0, 0, 0], 0, ph * (spec.spin || 1.6), 0);
        } else if (act === 'sweep' || act === 'mop') {
          var sw = Math.sin(ph * 2.2);
          o = mix(pose('idle', ph, seed), { lean: 0.2, nod: 0.32, twist: sw * 0.2,
                 aimR: grip(-1, 0.05 + sw * 0.3, 1.45, 0.2), aimL: grip(1, 0.42 + sw * 0.35, 0.82, 0.2) });
          extra = function (fr) { pole(pen, fr.hand.r.p, fr.hand.l.p, floorY, act === 'mop' ? 'mop' : 'broom'); };
        } else if (act === 'sit') {
          var sitAt = seat === undefined ? 1.14 : seat;
          o = mix(pose('idle', ph, seed), spec.ground ? { sit: 'ground', seat: 0 } : { sit: 'chair', seat: sitAt });
          o.aimL = grip(1, 0.6, spec.ground ? 0.35 : 0.62); o.aimR = grip(-1, -0.6, spec.ground ? 0.35 : 0.62);
          if (spec.hold) {
            var sp = pose('sip', ph, seed, -1);
            o.aimR = sp.aimR; o.tip = sp.tip; o.nod = (o.nod || 0) + (sp.nod || 0); o.hold = propOf(spec.hold);
          }
        } else if (act === 'read') {
          var flip = ((ph % 9) < 0.7) ? Math.sin((ph % 9) / 0.7 * Math.PI) : 0;
          o = mix(pose('idle', ph, seed), { aimL: [0.42, 1.25 + flip * 0.35, 1.5], aimR: [-0.42, 1.25, 1.5],
                                           hold: propOf(spec.hold || 'book'), tip: 0.55, nod: 0.4, turn: 0 });
          if (spec.ground) o = mix(o, { sit: 'ground', seat: 0, aimL: [0.42, 0.95 + flip * 0.3, 1.6], aimR: [-0.42, 0.95, 1.6], lean: 0.1 });
          else if (seat !== undefined) o = mix(o, { sit: 'chair', seat: seat, aimL: [0.42, 0.95 + flip * 0.3, 1.6], aimR: [-0.42, 0.95, 1.6] });
        } else if (act === 'chop' || act === 'stir') {
          var wy = (top === undefined ? 3.2 : top) - 2.0;
          var lean = 0.14;
          if (act === 'chop') {
            var ch = Math.max(0, Math.sin(ph * 7));
            o = { lean: lean, nod: 0.5, aimL: grip(1, 0.3, wy + 0.22, lean), aimR: grip(-1, -0.35, wy + 0.2 + ch * 0.45, lean),
                  hold: propOf(spec.hold || 'knife'), tip: -0.3 + ch * 0.6 };
          } else {
            var a = ph * 2.6;
            o = { lean: lean, nod: 0.45 + Math.sin(a) * 0.04,
                  aimR: grip(-1, -0.2 + Math.cos(a) * 0.28, wy + 0.95 + Math.sin(a) * 0.12, lean), hold: propOf(spec.hold || 'ladle'),
                  aimL: grip(1, 0.62, wy + 0.4, lean), tip: 0.2 };
          }
          o = mix(pose('idle', ph, seed), o);
          extra = function (fr) {
            if (act === 'chop') {
              // the board under the hands, something on it
              var bp = mixv(fr.hand.l.p, fr.hand.r.p, 0.5);
              var bf = frame([bp[0], floorY + wy + 2.02, bp[2]], spec.yaw || 0, 1);
              pen.part(bf, 'box', [0, 0, 0], [2.0, 0.12, 1.2], '#c8a070');
              if (pen.near) pen.part(bf, 'sph', [0.35, 0.22, 0], [0.5, 0.36, 0.42], ['#e8783a', '#6aa83a', '#e8d8a8'][seed % 3]);
            } else if (spec.pot) {
              var pp = frame(Rigs.point(f, [-0.2, wy + 2.0, 1.75]), spec.yaw || 0, 1);
              pen.part(pp, 'cyl', [0, 0.55, 0], [1.6, 1.1, 1.6], '#5a5a60', { m: 'metal' });
              pen.part(pp, 'cyl', [0, 1.06, 0], [1.4, 0.04, 1.4], '#d8b870');
            }
          };
        } else if (act === 'work') {
          // at a table or a desk: typing, sewing, writing (``style``)
          var wH = seat !== undefined ? seat + 0.51 : 2.0, sy = (top === undefined ? 3.0 : top) - wH + 0.14;
          var st = spec.style || 'write', l2 = 0.12;
          var lx2 = 0.4, rx2 = -0.4, ly2 = sy, ry2 = sy;
          if (st === 'type') { ly2 += Math.max(0, Math.sin(ph * 14)) * 0.1; ry2 += Math.max(0, Math.sin(ph * 14 + 2)) * 0.1; lx2 = 0.32; rx2 = -0.32; }
          else if (st === 'sew') { var fd = Math.sin(ph * 1.5) * 0.12; lx2 = 0.45 + fd; rx2 = -0.35 + fd; }
          else { rx2 = -0.3 + Math.sin(ph * 2.3) * 0.15; ry2 += Math.abs(Math.sin(ph * 9)) * 0.04; }
          o = mix(pose('idle', ph, seed), { lean: l2, nod: 0.5, aimL: grip(1, lx2, ly2, l2), aimR: grip(-1, rx2, ry2, l2), turn: 0 });
          if (seat !== undefined) o = mix(o, { sit: 'chair', seat: seat });
        } else if (act === 'stoke') {
          // a poker into a furnace's door, worked in and out
          var pk = Math.sin(ph * 1.6);
          o = mix(pose('idle', ph, seed), { lean: 0.32, nod: 0.4,
                 aimR: grip(-1, -0.15, 0.7 + pk * 0.12, 0.32), aimL: grip(1, 0.3, 0.2 + pk * 0.12, 0.32) });
          extra = function (fr) {
            var a2 = fr.hand.r.p, b2 = fr.hand.l.p, d2 = unit(sub(b2, a2));
            pen.rod(addv(a2, d2, -0.4), addv(b2, d2, 2.4), 0.1, '#3a3a3a', { m: 'metal' });
          };
        } else if (act === 'water') {
          var tipw = 0.55 + Math.max(0, Math.sin(ph * 0.7)) * 0.5;
          o = mix(pose('idle', ph, seed), { aimR: grip(-1, -0.45, (top === undefined ? 3.5 : top) - 2.0 + 0.1), hold: PROPS.wateringcan,
                                            tip: -tipw, aimL: grip(1, 0.6, 0.4), nod: 0.15, lean: 0.05 });
        } else if (act === 'watch') {
          // field glasses up at the eyes, lowered now and then for a look
          var up = smooth(Math.sin(ph * 0.42 + seed) * 3 + 2);
          o = mix(pose('idle', ph, seed), { hold: 'binoculars', nod: -0.12 * up + 0.05,
                 aimL: mixv([0.5, 1.0, 1.3], [0.18, 2.8, 1.3], up), aimR: mixv([-0.5, 1.0, 1.3], [-0.18, 2.8, 1.3], up),
                 twist: Math.sin(ph * 0.21 + seed) * 0.3 * up, turn: up < 0.5 ? Math.sin(ph * 0.3) * 0.5 : 0 });
        } else if (act === 'photo') {
          // framing a picture, the camera down now and then to look
          var cu = smooth(Math.sin(ph * 0.37 + seed * 2.0) * 2.5 + 0.8);
          o = mix(pose('idle', ph, seed), { hold: 'camera', nod: cu > 0.5 ? 0 : 0.18,
                 aimR: [-0.2 - (1 - cu) * 1.15, 2.72 - (1 - cu) * 2.3, 1.4 - (1 - cu) * 0.5] });
          if (cu > 0.5) o.aimL = [0.2, 2.72, 1.4];
        } else if (act === 'shake') {
          // behind a bar: a cocktail shaken, poured, and a glass polished
          var cyc = ph % 9, sk = Math.sin(ph * 17);
          if (cyc < 3.2) {
            o = { aimR: grip(-1, -0.12, 2.0 + sk * 0.14), aimL: grip(1, 0.12, 2.45 + sk * 0.14), hold: PROPS.shaker,
                  nod: -0.05, sway: sk * 0.02 };
          } else if (cyc < 5) {
            o = { aimR: grip(-1, -0.25, (top === undefined ? 3.4 : top) - 2.0 + 0.9, 0.08), hold: PROPS.shaker, tip: 1.6, lean: 0.08, nod: 0.4,
                  aimL: grip(1, 0.6, 0.7) };
          } else {
            var po = Math.sin(ph * 5);
            o = { aimL: grip(1, 0.3, 1.35), aimR: grip(-1, -0.3 + po * 0.1, 1.45 + Math.cos(ph * 5) * 0.08), holdL: PROPS.coupe, nod: 0.3 };
          }
          o = mix(pose('idle', ph, seed), o);
        } else if (act === 'wave') {
          o = mix(pose('idle', ph, seed), pose('wave', ph, -1), { bob: Math.max(0, Math.sin(ph * 3.5)) * 0.06, nod: -0.08 });
        } else if (act === 'pray') {
          // kneeling, the hands together, the head bowed
          o = { ll: 0, rl: 0, lk: Math.PI / 2, rk: Math.PI / 2, bob: -0.49, aimL: [0.42, 1.42, 1.45], aimR: [-0.42, 1.42, 1.45],
                nod: 0.4 + Math.sin(ph * 0.7) * 0.06, lean: 0.06 };
        } else {
          o = pose('idle', ph, seed);
          if (spec.hold) { o.hold = propOf(spec.hold); }
        }
        o = mix(o, role, { t: t, seed: seed });
        if (spec.hold && act !== 'read' && act !== 'sit' && act !== 'chop' && act !== 'stir') o.hold = propOf(spec.hold);
        var fr = person(pen, f, o);
        if (!fr) return;
        if (inst && inst.draw) inst.draw(pen, fr);
        if (extra) extra(fr);
      }
    };
  });
})(window);
