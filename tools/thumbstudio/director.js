/* The thumbnail studio's director: one shot, from the set to the picture.

   1. The set.  Each map's own diorama -- the same builder its world page
      draws (static/js/ui/thumbs.js and static/js/worlds/...) -- built with
      every stand-in character taken out: the classic-coloured players, the
      survivors and the hiders' googly eyes are noted (where they stood,
      which way they faced, what they were doing, which team their cap
      said) and not drawn; the infected are noted and drawn again later,
      re-posed.  So the cast stands where the set was designed for people
      to stand.
   2. The cast.  Each world's direction (worlds/<world>.js) puts its own
      players there -- the company's skin, real catalogue items, real gear,
      hand-posed mid-action -- with their pets and the round's effects.
   3. The camera and the light, from the diorama's own (worlds may move
      them), rendered by the key art's renderer (image_out_mat/studio.js):
      the world a touch darker and quieter than the cast, so the people
      read at a glance. */
(function (global) {
  'use strict';
  var R = global.Rig;
  var WORLDS = global.BH_WORLDS || [];
  var Direct = {};           // world id -> direction (worlds/<world>.js)

  function findShot(worldId, shotId) {
    var w = null;
    WORLDS.forEach(function (x) { if (x.id === worldId) w = x; });
    if (!w) throw new Error('unknown world ' + worldId);
    if (shotId === 'card') return { world: w, id: 'card', kind: w.card.kind, script: w.card.script, map: null };
    var m = null;
    w.maps.forEach(function (x) { if (x.id === shotId) m = x; });
    if (!m) throw new Error('unknown map ' + worldId + ':' + shotId);
    return { world: w, id: m.id, kind: m.kind, script: m.script, set: m.set || '', map: m };
  }

  /* The world's scripts, the map's own, and the map's set when that is a
     file of its own (sets/<world>/<map>.js) -- asked for shot by shot, so a
     mistake in one map's file spoils no other's picture. */
  function loadScripts(shot) {
    var list = [];
    [shot.world.card.script].concat(shot.world.rigs || [], [shot.script]).forEach(function (url) {
      if (url && list.indexOf(url) < 0) list.push(url);
    });
    var loaded = list.reduce(function (p, url) {
      return p.then(function () { return Thumbs.loadScript(url).catch(function () {}); });
    }, Promise.resolve());
    return loaded.then(function () {
      if (shot.map && shot.script !== shot.world.card.script && !Thumbs.worldScenes[shot.kind]) {
        throw new Error('no diorama: ' + shot.script + " does not say Thumbs.registerWorld('" + shot.kind + "', ...)");
      }
      return shot.set ? Thumbs.loadScript(shot.set) : null;
    }).then(function () {
      if (shot.set && !((global.SetRecipes || {})[shot.world.id] || {})[shot.id]) {
        throw new Error(shot.set + ' does not set SetRecipes.' + shot.world.id + '.' + shot.id);
      }
    });
  }

  // ------------------------------------------------------------ the set
  function isGooglyEye(q) {
    return q.t === 'sph' && ((q.c === '#ffffff' && q.s[2] === 0.2) || (q.c === '#1a1a1a' && q.s[2] === 0.1));
  }
  function teamOf(parts) {
    // a cap, a bandana, a headband: which team's colour is it?
    var red = 0, blue = 0;
    (parts || []).forEach(function (q) {
      var c = String(q.c || '').toLowerCase();
      if (!/^#[0-9a-f]{6}$/.test(c)) return;
      var r = parseInt(c.slice(1, 3), 16), g = parseInt(c.slice(3, 5), 16), b = parseInt(c.slice(5, 7), 16);
      if (r > b + 40 && r > g + 30) red++;
      else if (b > r + 40) blue++;
    });
    return red > blue ? 'red' : (blue > red ? 'blue' : '');
  }
  function lookTeam(desc) {
    var c = desc && desc.colors;
    if (!c) return '';
    return teamOf([{ c: c.torso }, { c: c.left_leg }]);
  }

  /* Build ``kind``'s diorama with the stand-ins noted rather than drawn. */
  function capture(kind) {
    var env = { kind: kind, parts: [], players: [], zombies: [], hiders: [], tracers: [], attached: [] };
    var parts = env.parts;
    var realBuild = Avatar.build, realPose = Avatar.pose, realZ = global.Zombies && Zombies.build;
    var ownKit = false;
    Avatar.pose = function (anim) {
      var p = realPose.apply(this, arguments);
      if (p && typeof p === 'object') p.__anim = anim;
      return p;
    };
    Avatar.build = function (desc, opts) {
      if (!ownKit) {
        opts = opts || {};
        env.players.push({ at: (opts.position || [0, 0, 0]).slice(), yaw: opts.yaw || 0,
                           anim: opts.pose && opts.pose.__anim || 'idle', pitch: opts.pitch || 0,
                           holding: opts.holding || null, team: lookTeam(desc), source: 'build' });
      }
      return [];
    };
    if (realZ) {
      Zombies.build = function (z, area, time) {
        env.zombies.push({ z: JSON.parse(JSON.stringify(z)), area: area, time: time });
        return [];
      };
    }
    try {
      var def = Thumbs.worldScenes[kind];
      if (def) {
        // an event world's set: its own kit, with the people taken out
        var kit = Thumbs.worldKit(parts);
        var attach = kit.attach;
        ownKit = true;
        kit.player = function (x, z, yaw, o) {
          o = o || {};
          env.players.push({ at: [x, o.y || 0, z], yaw: yaw || 0, anim: o.anim || 'idle', pitch: o.pitch || 0,
                             holding: o.holding === undefined ? 'gun' : o.holding, team: teamOf(o.wear),
                             wear: o.wear || null, source: 'kit' });
        };
        kit.survivor = function (x, z, yaw, look, y) {
          env.players.push({ at: [x, y || 0, z], yaw: yaw || 0, anim: 'idle', pitch: 0, holding: 'gun',
                             team: 'survivors', source: 'survivor' });
        };
        kit.tracer = function (from, to) { env.tracers.push({ from: from.slice(), to: to.slice() }); };
        kit.attach = function (x, y, z, yaw, local) {
          var eyes = local.filter(isGooglyEye);
          var rest = local.filter(function (q) { return !isGooglyEye(q); });
          if (eyes.length) env.hiders.push({ at: [x, y, z], yaw: yaw || 0, parts: rest.length });
          env.attached.push({ at: [x, y, z], yaw: yaw || 0, n: rest.length, eyes: eyes.length > 0 });
          attach(x, y, z, yaw, rest);
        };
        def.build(parts, kit);
        ownKit = false;
      } else {
        Thumbs.worldScene(kind).forEach(function (q) { parts.push(q); });
        // the built-in sets' shots and muzzle flashes go with their shooters
        for (var i = parts.length - 1; i >= 0; i--) {
          var q = parts[i];
          if ((q.c === '#ffe7a0' && q.m === 'neon' && q.t === 'box') || (q.c === '#fff3c0' && q.t === 'sph' && q.m === 'neon')) {
            parts.splice(i, 1);
          }
        }
      }
    } finally {
      Avatar.build = realBuild;
      Avatar.pose = realPose;
      if (realZ) Zombies.build = realZ;
    }
    var shot = Thumbs.worldShot(kind);
    env.camera = { eye: shot.camera[0].slice(), target: shot.camera[1].slice(), fov: shot.camera[2] };
    env.sky = JSON.parse(JSON.stringify(shot.sky));
    return env;
  }

  function bounds(parts) {
    var lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    parts.forEach(function (q) {
      for (var k = 0; k < 3; k++) {
        lo[k] = Math.min(lo[k], q.p[k] - Math.abs(q.s[k]) / 2);
        hi[k] = Math.max(hi[k], q.p[k] + Math.abs(q.s[k]) / 2);
      }
    });
    return { lo: lo, hi: hi };
  }

  function round1(v) { return Math.round(v * 10) / 10; }

  // ================================================================ a scene
  /* The working set for one shot: the set's parts, the cast as it is
     placed, the effects, the camera and the light -- with what a director
     needs to place people organically: where the floor is under a spot,
     whether a body fits there, whether the camera can see it, and where in
     the frame it lands. */
  function Scene(shot, env, seed) {
    this.shot = shot;
    this.env = env;
    this.world = shot.world;
    this.parts = env.parts;
    this.cast = [];
    this.people = [];
    this.fx = [];
    this.focus = [];
    this.r = FX.rng(seed);
    this.camera = { eye: env.camera.eye.slice(), target: env.camera.target.slice(), fov: env.camera.fov };
    this.sky = JSON.parse(JSON.stringify(env.sky));
    this.look = {};
    this.solids = solidsOf(env.parts);
    this.volumes = volumesOf(env.parts);
  }
  /* Every big thing, see-through or not: the camera never sits inside one
     (a lens under water or inside glass sees nothing but its colour). */
  function volumesOf(parts) {
    var out = [];
    parts.forEach(function (q) {
      if (!q.p || !q.s) return;
      if (Math.min(Math.abs(q.s[0]), Math.abs(q.s[1]), Math.abs(q.s[2])) < 2.5) return;
      var m = R.eulerMatrix(q.r || [0, 0, 0]), h = [Math.abs(q.s[0]) / 2, Math.abs(q.s[1]) / 2, Math.abs(q.s[2]) / 2];
      var ext = [0, 0, 0];
      for (var k = 0; k < 3; k++) ext[k] = Math.abs(m[k]) * h[0] + Math.abs(m[3 + k]) * h[1] + Math.abs(m[6 + k]) * h[2];
      out.push({ lo: R.sub(q.p, ext), hi: R.add(q.p, ext) });
    });
    return out;
  }

  /* World boxes of the set's parts, for floors, room and sight lines. */
  function solidsOf(parts) {
    var out = [];
    parts.forEach(function (q) {
      if (!q.p || !q.s) return;
      if (q.a !== undefined && q.a < 0.6) return;            // glass, water, light
      if (q.m === 'neon' && Math.max(q.s[0], q.s[1], q.s[2]) < 3) return;
      var r = q.r || [0, 0, 0];
      var m = R.eulerMatrix(r), h = [Math.abs(q.s[0]) / 2, Math.abs(q.s[1]) / 2, Math.abs(q.s[2]) / 2];
      var ext = [0, 0, 0];
      for (var k = 0; k < 3; k++) {
        ext[k] = Math.abs(m[k]) * h[0] + Math.abs(m[3 + k]) * h[1] + Math.abs(m[6 + k]) * h[2];
      }
      // round things fill less of their box
      var shrink = (q.t === 'sph' || q.t === 'cone') ? 0.8 : 1;
      out.push({ lo: [q.p[0] - ext[0] * shrink, q.p[1] - ext[1], q.p[2] - ext[2] * shrink],
                 hi: [q.p[0] + ext[0] * shrink, q.p[1] + ext[1], q.p[2] + ext[2] * shrink], q: q });
    });
    return out;
  }

  /* The floor under (x, z): the highest top surface at or a little above
     ``nearY`` (a spot on a roof stays on the roof). */
  Scene.prototype.floor = function (x, z, nearY, reach) {
    var best = null, top = (nearY === undefined ? 1e9 : nearY + (reach || 1.6));
    this.solids.forEach(function (b) {
      if (x < b.lo[0] || x > b.hi[0] || z < b.lo[2] || z > b.hi[2]) return;
      if (b.hi[1] > top) return;
      if (b.hi[0] - b.lo[0] < 0.9 || b.hi[2] - b.lo[2] < 0.9) return;   // a post is no floor
      if (best === null || b.hi[1] > best) best = b.hi[1];
    });
    return best;
  };

  /* Whether a body (radius ``rad``, height ``h``) fits standing at ``p``. */
  Scene.prototype.room = function (p, rad, h) {
    rad = rad || 1.1; h = h || 5.2;
    var lo = [p[0] - rad, p[1] + 0.35, p[2] - rad], hi = [p[0] + rad, p[1] + h, p[2] + rad];
    for (var i = 0; i < this.solids.length; i++) {
      var b = this.solids[i];
      if (b.hi[0] < lo[0] || b.lo[0] > hi[0] || b.hi[1] < lo[1] || b.lo[1] > hi[1] || b.hi[2] < lo[2] || b.lo[2] > hi[2]) continue;
      return false;
    }
    // ...and nobody already standing there
    for (var j = 0; j < this.people.length; j++) {
      var o = this.people[j];
      if (Math.hypot(o.at[0] - p[0], o.at[2] - p[2]) < (o.r || 1.6) + rad && Math.abs(o.at[1] - p[1]) < 4) return false;
    }
    return true;
  };

  /* Whether the camera sees ``p`` (nothing solid and big across the line). */
  Scene.prototype.sees = function (p, from) {
    var a = from || this.camera.eye, d = R.sub(p, a), L = R.len3(d);
    var u = R.scale(d, 1 / L);
    for (var i = 0; i < this.solids.length; i++) {
      var b = this.solids[i];
      var t0 = 0, t1 = L - 1.2, hit = true;
      for (var k = 0; k < 3; k++) {
        if (Math.abs(u[k]) < 1e-6) { if (a[k] < b.lo[k] || a[k] > b.hi[k]) { hit = false; break; } continue; }
        var ta = (b.lo[k] - a[k]) / u[k], tb = (b.hi[k] - a[k]) / u[k];
        if (ta > tb) { var t = ta; ta = tb; tb = t; }
        t0 = Math.max(t0, ta); t1 = Math.min(t1, tb);
        if (t0 > t1) { hit = false; break; }
      }
      if (hit) return false;
    }
    return true;
  };

  function viewProj(cam, aspect) {
    var M = GLX.mat;
    var view = M.lookAt(new Float32Array(16), cam.eye, cam.target, [0, 1, 0]);
    var proj = M.perspective(new Float32Array(16), cam.fov * Math.PI / 180, aspect, 0.5, 2000);
    if (cam.shiftY) proj[9] += cam.shiftY;
    return M.multiply(new Float32Array(16), proj, view);
  }
  /* Where ``p`` lands in the frame: [0..1, 0..1] from the top left, and
     whether it is in front of the camera. */
  Scene.prototype.screen = function (p, cam) {
    var vp = viewProj(cam || this.camera, 16 / 9);
    var v = [0, 0, 0, 0];
    for (var row = 0; row < 4; row++) v[row] = vp[row] * p[0] + vp[4 + row] * p[1] + vp[8 + row] * p[2] + vp[12 + row];
    return { x: v[0] / v[3] * 0.5 + 0.5, y: 1 - (v[1] / v[3] * 0.5 + 0.5), front: v[3] > 0 };
  };
  Scene.prototype.inFrame = function (p, margin) {
    var s = this.screen(p), m = margin === undefined ? 0.06 : margin;
    return s.front && s.x > m && s.x < 1 - m && s.y > m && s.y < 1 - m;
  };

  /* Whether ``p`` lands at least ``gap`` (of the frame's height) from every
     person on screen -- for a blast, a beam, smoke: never over a face. */
  Scene.prototype.clearOf = function (p, gap, keyOnly) {
    var s = this.screen(p), self = this;
    if (!s.front) return false;
    return this.people.every(function (o) {
      if (keyOnly && !o.key) return true;
      var pts = [o.parts.headCentre || R.add(o.at, [0, 4.6, 0]), R.add(o.at, [0, 2.4, 0]), R.add(o.at, [0, 0.3, 0])];
      return pts.every(function (q) {
        var t = self.screen(q);
        return Math.hypot((t.x - s.x) * 16 / 9, t.y - s.y) > gap;
      });
    });
  };
  /* Whether somebody standing at ``p`` keeps out from in front of (or
     behind) everybody else on screen. */
  Scene.prototype.apartOnScreen = function (p, gap) {
    var self = this, s1 = this.screen(R.add(p, [0, 2.6, 0]));
    return this.people.every(function (o) {
      var t = self.screen(R.add(o.at, [0, 2.6, 0]));
      return Math.hypot((t.x - s1.x) * 16 / 9, t.y - s1.y) > gap;
    });
  };
  /* Somewhere for an explosion: near ``around``, on the floor, in frame,
     clear of everybody's face, and preferably behind the action. */
  Scene.prototype.blastSpot = function (around, rmin, rmax, rad, opts) {
    opts = opts || {};
    var best = null, bestScore = -1e9, eye = this.camera.eye;
    for (var i = 0; i < 80; i++) {
      var a = this.r() * Math.PI * 2, d = rmin + this.r() * (rmax - rmin);
      var x = around[0] + Math.sin(a) * d, z = around[2] + Math.cos(a) * d;
      var y = this.floor(x, z, around[1], 2);
      if (y === null || Math.abs(y - around[1]) > 4) continue;
      var c = [x, y + rad * 0.6, z];
      if (!this.inFrame(c, 0.12) || !this.sees(c)) continue;
      if (!this.clearOf(c, opts.gap || 0.2, opts.keyOnly)) continue;
      var behind = R.len3(R.sub(c, eye)) - R.len3(R.sub(around, eye));
      if (behind < -3) continue;
      var score = behind + this.r() * 3;
      if (score > bestScore) { bestScore = score; best = [x, y, z]; }
    }
    return best;
  };

  /* A spot near ``around`` (within ``rmin``..``rmax``) on the floor, with
     room, in frame and in sight -- or null. */
  Scene.prototype.spot = function (around, rmin, rmax, opts) {
    opts = opts || {};
    for (var tries = 0; tries < (opts.tries || 60); tries++) {
      var a = opts.angle !== undefined ? opts.angle + (this.r() - 0.5) * (opts.spread || 1.2) : this.r() * Math.PI * 2;
      var d = rmin + this.r() * (rmax - rmin);
      var x = around[0] + Math.sin(a) * d, z = around[2] + Math.cos(a) * d;
      var y = this.floor(x, z, around[1], opts.reach);
      if (y === null || Math.abs(y - around[1]) > (opts.dy || 2.5)) continue;
      var p = [x, y, z];
      if (!this.room(p, opts.rad, opts.h)) continue;
      if (!opts.anywhere && !this.inFrame(R.add(p, [0, 2.6, 0]), opts.margin === undefined ? 0.07 : opts.margin)) continue;
      if (!opts.hidden && !this.sees(R.add(p, [0, 3, 0]))) continue;
      if (opts.apart !== false && !this.apartOnScreen(p, opts.apart || 0.075)) continue;
      return p;
    }
    return null;
  };

  Scene.prototype.addPeople = function (parts, at, rad, key) {
    var owner = this._owner || 0;
    parts.__owner = owner;
    this.cast.push(parts);
    this.people.push({ at: at, r: rad || 1.6, parts: parts, owner: owner, key: key !== false });
    if (key !== false) {
      var a = parts.headCentre || R.add(at, [0, 4.6, 0]), b = R.add(at, [0, 0.2, 0]);
      a.__owner = owner; b.__owner = owner;
      this.focus.push(a);
      this.focus.push(b);
    }
    return parts;
  };
  /* Everything one actor brought (their body, pet, shots), so it can go. */
  Scene.prototype.drop = function (owner) {
    if (!owner) return;
    function keep(x) { return x.__owner !== owner; }
    this.cast = this.cast.filter(keep);
    this.people = this.people.filter(function (o) { return o.owner !== owner; });
    this.focus = this.focus.filter(keep);
    this.fx = this.fx.filter(keep);
  };
  /* Whether a person can be seen in the frame as it is now. */
  Scene.prototype.visible = function (o, margin) {
    var head = o.parts.headCentre || R.add(o.at, [0, 4.6, 0]);
    var mid = R.add(o.at, [0, 2.2, 0]);
    return this.inFrame(head, margin === undefined ? 0.02 : margin) && this.inFrame(mid, 0.0) &&
           (this.sees(head) || this.sees(mid));
  };
  Scene.prototype.player = function (spec) {
    var parts = R.buildAvatar(spec);
    return this.addPeople(parts, spec.at, 1.6, spec.key);
  };
  Scene.prototype.pet = function (spec) {
    var parts = R.buildPet(spec);
    return this.addPeople(parts, parts.at, 1.2, spec.key);
  };
  Scene.prototype.add = function (list) {
    var self = this, owner = this._owner || 0;
    (list || []).forEach(function (q) { q.__owner = owner; self.fx.push(q); });
  };
  /* One of the infected, re-posed: Zombies.build as the game builds them. */
  Scene.prototype.zombie = function (z, area, time) {
    var parts = global.Zombies.build(z, area || 'town', time === undefined ? 0.7 : time, 0, 0, false, null) || [];
    parts.forEach(function (q) { q.layer = 1; q.rim = 0.6; });
    this.addPeople(parts, z.pos, 1.5, false);
    return parts;
  };

  // ================================================================ the map's own rigs
  /* A pen like the game's (static/js/game/rigs.js) that writes what it draws
     into the set, for the map's moving scenery and its people:
       S.pen(function (pen, t) {
         Mannequin.draw(pen, Rigs.frame([4, 0, 12], 1.6), { hat: 'tophat', ra: -2.4 });
       });                                                                  */
  Scene.prototype.pen = function (draw, t) {
    var parts = this.env.parts, MATERIAL = ['', 'metal', 'neon', 'glass', 'grass'];
    var from = parts.length;
    var pen = new Rigs.Pen({
      push: function (q) { parts.push(Object.assign({ set: 1 }, q)); },
      pushRaw: function (kind, x, y, z, rx, ry, rz, sx, sy, sz, colour, a, studs, material, glow, decal, wrapped) {
        parts.push({ t: kind, p: [x, y, z], r: [rx || 0, ry || 0, rz || 0], s: [sx, sy, sz], set: 1,
                     c: '#' + colour.map(function (v) {
                       return ('0' + Math.round(Math.max(0, Math.min(1, v)) * 255).toString(16)).slice(-2);
                     }).join(''),
                     a: a === undefined ? 1 : a, st: studs ? 1 : 0, m: MATERIAL[material] || '',
                     glow: glow || 0, decSlot: decal || null, dw: wrapped ? 1 : 0 });
      },
      queueTag: function () {}
    });
    pen.near = true;
    pen.eye = null;
    draw(pen, t === undefined ? 1000 : t);
    return parts.slice(from);
  };
  /* One of the map's rigs, as the game draws it: ``kind`` and ``spec`` as
     the map places it (spec.p in the set's own coordinates).
       o.t       the clock it is caught at (seconds; it starts at 0)
       o.settle  seconds of its life run up to then (4)
       o.events  [[seconds before, kind, msg]]: what happened to it
       o.ctx     what it sees of the game (players(), flagSpots() ...)     */
  Scene.prototype.rig = function (kind, spec, o) {
    o = o || {};
    var t = o.t === undefined ? 1000 : o.t, settle = o.settle === undefined ? 4 : o.settle;
    var ctx = Object.assign({
      critters: [], players: function () { return []; }, flagSpots: function () { return []; },
      viewer: function () { return null; }, round: function () { return {}; }, zombies: function () { return []; },
      wave: function () { return { wave: 3, phase: 'active', left: 0, zleft: 20, alive: 12, lure: false, tank: false }; },
      sound: function () {}
    }, o.ctx || {});
    spec = Object.assign({ kind: kind, p: [0, 0, 0] }, spec || {});
    if (!Rigs.has(kind)) { console.log('! no rig ' + kind); return []; }
    var clock = Rigs.clock, rig = Rigs.build({ markers: { extra: { rigs: [spec] } } }, ctx)[0];
    var events = (o.events || []).slice();
    if (!rig) return [];
    try {
      for (var i = Math.round(settle * 60); i >= 0; i--) {
        var now = t - i / 60;
        Rigs.clock = function () { return now; };
        for (var e = events.length - 1; e >= 0; e--) {
          if (t - events[e][0] > now) continue;
          var happened = events.splice(e, 1)[0];
          Rigs.notify([rig], happened[1], happened[2] || {}, ctx);
        }
        if (rig.update) rig.update(1 / 60, now, ctx);
      }
      return this.pen(function (pen, at) { pen.blocks = !!rig.blocks; rig.draw(pen, at, ctx); }, t);
    } finally {
      Rigs.clock = clock;
    }
  };

  // ================================================================ poses
  /* The actions a round is made of, as rig specs (Rig.buildAvatar). */
  var Pose = {
    /* flat out: the far leg reaching, the near one driving off the ground,
       the arms pumping, the body leaning into it */
    run: function (o) {
      var ph = o.phase === undefined ? 1 : o.phase;
      var spec = { at: o.at, yaw: o.yaw, lean: [o.lean || 0.24, o.tilt || 0], body: o.body,
                   legs: ph > 0 ? [-0.95, 0.72] : [0.72, -0.95],
                   look: o.look, lookLimit: 0.9 };
      if (!o.hold) {
        spec.armR = { swing: ph > 0 ? 0.85 : -1.05, roll: -0.12 };
        spec.armL = { swing: ph > 0 ? -1.05 : 0.85, roll: 0.12 };
      }
      return spec;
    },
    /* feet planted, a step forward, both eyes down the sights */
    aim: function (o) {
      return { at: o.at, yaw: o.yaw === undefined ? R.yawTo(o.at, o.target) : o.yaw, body: o.body,
               lean: [o.lean === undefined ? 0.08 : o.lean, 0], legs: o.legs || [-0.32, 0.26],
               chest: [o.twist || 0, 0, 0], look: o.target, lookLimit: 1.0, aim: o.target };
    },
    /* in the air: knees up, arms out for balance (or up, cheering) */
    jump: function (o) {
      var spec = { at: R.add(o.at, [0, o.height || 2.6, 0]), yaw: o.yaw, body: o.body,
                   lean: [o.lean === undefined ? 0.12 : o.lean, o.tilt || 0], legs: o.legs || [-1.25, 0.55],
                   look: o.look, lookLimit: 0.9 };
      if (!o.hold) {
        spec.armR = o.cheer ? { swing: -2.8, roll: -0.3 } : { swing: -1.9, roll: -0.55 };
        spec.armL = o.cheer ? { swing: -2.9, roll: 0.3 } : { swing: -0.4, roll: 1.1 };
      }
      return spec;
    },
    /* a swing: the blade up and back, the body winding into it */
    swing: function (o) {
      var yaw = o.yaw === undefined ? R.yawTo(o.at, o.target) : o.yaw;
      return { at: o.at, yaw: yaw, body: o.body, lean: [0.2, 0.05], legs: [-0.55, 0.45],
               chest: [-0.35, -0.12, 0.1], look: o.target, lookLimit: 1.1,
               armR: { swing: -2.75, roll: -0.55 }, armL: { swing: -0.9, roll: 0.45 } };
    },
    /* the chest in both arms, running for it */
    carry: function (o) {
      var ph = o.phase === undefined ? 1 : o.phase;
      return { at: o.at, yaw: o.yaw, body: o.body, lean: [0.22, 0], legs: ph > 0 ? [-0.85, 0.65] : [0.65, -0.85],
               look: o.look, lookLimit: 0.8,
               armR: { swing: -1.15, roll: 0.25 }, armL: { swing: -1.15, roll: -0.25 } };
    },
    /* a throw, the arm back */
    throwing: function (o) {
      var yaw = o.yaw === undefined ? R.yawTo(o.at, o.target) : o.yaw;
      return { at: o.at, yaw: yaw, body: o.body, lean: [-0.06, 0], legs: [-0.5, 0.4], chest: [0.4, 0.1, 0],
               look: o.target, lookLimit: 1.1, armR: { swing: 2.3, roll: -0.4 }, armL: { swing: -1.6, roll: 0.3 } };
    },
    cheer: function (o) {
      return { at: o.at, yaw: o.yaw, body: o.body, lean: [-0.05, 0], legs: [-0.15, 0.15], look: o.look,
               armR: { swing: -2.9, roll: -0.35 }, armL: { swing: -2.85, roll: 0.35 } };
    },
    /* a hand out to stop, the other pointing: "there!" */
    point: function (o) {
      var yaw = o.yaw === undefined ? R.yawTo(o.at, o.target) : o.yaw;
      return { at: o.at, yaw: yaw, body: o.body, lean: [0.06, 0], legs: [-0.3, 0.2], look: o.target,
               armR: { target: R.add(o.target, [0, 4, 0]) } };
    }
  };

  // ================================================================ casting
  /* The cast a slot calls for: who stood there in the set, doing what --
     each world's direction says how its players act (worlds/<world>.js). */
  Scene.prototype.slots = function () {
    var skip = this.skipSlots || [];
    return this.env.players.filter(function (p, i) { return skip.indexOf(i) < 0; }).concat(this.moreSlots || []);
  };
  /* A shot's own direction, by hand (the ``shot`` of the map's recipe, or
     worlds/<world>.js SHOTS[map]):
       centre  where the action is (the hero cluster's middle)
       skip    the set's stand-ins to leave out (their indices)
       slots   more stand-ins: {at, yaw, anim, team}
       camera  frameShot's options (elev, swing, eye/target/fov ...)
       count   how many players in all
       blast   false for none
     and in Last Light, front (how many of the infected are brought in close)
     and rocket: false.                                              */
  Scene.prototype.direct = function (d) {
    d = Object.assign({}, d || {}, (this.recipe && this.recipe.shot) || {});
    if (d.centre) this.heroCentre = d.centre;
    if (d.skip) this.skipSlots = d.skip;
    if (d.slots) this.moreSlots = d.slots.map(function (x) {
      return { at: x.at, yaw: x.yaw || 0, anim: x.anim || 'idle', team: x.team || '', holding: x.holding || 'gun', source: 'hand' };
    });
    return d;
  };

  /* A pet with her player: running at their heels when they run, leaping
     when they leap, at their side (alert, or ears covered at the gunfire)
     when they stand. */
  Scene.prototype.petFor = function (owner, petKey, mood) {
    var P = Looks.PETS[petKey];
    if (!P) return null;
    var at = owner.at, yaw = owner.yaw || 0;
    var fwd = [Math.sin(yaw), 0, Math.cos(yaw)], right = [Math.cos(yaw), 0, -Math.sin(yaw)];
    var side = this.r() < 0.5 ? -1 : 1, spot = null, act = 'idle', t = 0.5, lift = 0, pyaw = yaw;
    var place = function (self, f, s) {
      var p = R.add(at, R.add(R.scale(fwd, f), R.scale(right, s * side)));
      var y = self.floor(p[0], p[2], at[1], 1.2);
      if (y === null || Math.abs(y - at[1]) > 1.6) return null;
      p[1] = y;
      return self.room(p, 0.9, 2.6) && self.inFrame(R.add(p, [0, 1.3, 0]), 0.04) &&
             self.sees(R.add(p, [0, 1.4, 0])) ? p : null;
    };
    if (mood === 'run') {
      spot = place(this, -3.2, 2.4) || place(this, -2.2, -2.6) || place(this, 1.5, 3.2);
      act = 'run'; t = 0.3 + this.r() * 0.4;
      if (P.species === 'pixel' || P.species === 'luna') lift = 1.6 + this.r() * 1.2;
      else if (this.r() < 0.45) { act = 'jump'; t = 0.35; lift = 1.1 + this.r() * 0.8; }
    } else if (mood === 'jump') {
      spot = place(this, 1.2, 2.6) || place(this, -1.8, 2.6);
      act = 'jump'; t = 0.35; lift = 2.2 + this.r();
    } else {
      spot = place(this, 1.6, 2.6) || place(this, -1.4, 2.8) || place(this, 2.6, -2.2);
      act = mood === 'fire' ? (this.r() < 0.5 ? 'cover_ears' : 'ready') : (mood === 'cheer' ? 'cheer' : 'ready');
      t = 0.6;
      if (P.species === 'luna') lift = 1.2;
      if (P.species === 'pixel') lift = 0.9 + this.r() * 0.8;
    }
    if (!spot) return null;
    var lookAt = owner.lookAt || R.add(at, R.add(R.scale(fwd, 12), [0, 3, 0]));
    var spec = { species: P.species, items: P.items, act: act, t: t, key: owner.key,
                 at: R.add(spot, [0, lift, 0]), yaw: pyaw + (this.r() - 0.5) * 0.5, look: lookAt };
    if (act === 'run') spec.tilt = [0.12, 0];
    return this.pet(spec);
  };

  /* A shot: the muzzle's flame, the tracer, the sparks where it lands. */
  Scene.prototype.shoot = function (shooter, target, opt) {
    opt = opt || {};
    if (!shooter.muzzle) return;
    var from = shooter.muzzle, dir = shooter.muzzleDir;
    var to = target;
    this.add(FX.muzzle(from, dir, { size: opt.size || 1, seed: Math.floor(this.r() * 1e6) }));
    if (opt.tracer !== false) this.add(FX.tracer(from, to, { color: opt.color, reach: opt.reach || 0.84, width: opt.width }));
    if (opt.impact) this.add(FX.impact(opt.impact, opt.normal || R.norm(R.sub(from, to)), { seed: Math.floor(this.r() * 1e6) }));
  };

  /* The next outfit from a wardrobe (Looks.LOOKS[key]), dealt so nobody on
     one picture is dressed like anybody else. */
  Scene.prototype.dress = function (key) {
    this._deals = this._deals || {};
    var d = this._deals[key];
    if (!d) d = this._deals[key] = { list: Looks.deal(Looks.LOOKS[key] || Looks.LOOKS.survivors, 16, this.r), i: 0 };
    return d.list[d.i++ % d.list.length];
  };
  Scene.prototype.petKey = function (set) {
    this._petDeals = this._petDeals || {};
    var d = this._petDeals[set];
    var list = Looks.PET_SETS[set] || Looks.PET_SETS.action;
    if (!d) d = this._petDeals[set] = { list: Looks.deal(list, 12, this.r), i: 0 };
    return d.list[d.i++ % d.list.length];
  };

  /* One player in the middle of something:
       look     an outfit (Scene.dress)
       action   run | aim | jump | swing | carry | throwing | cheer | point
       at, yaw  where, which way (aim/swing/throwing/point face the target)
       gear     the item in their hand (an item id)
       target   what they are aiming at, swinging at, looking at
       fire     the shot itself: muzzle flash and tracer (``hit``: where it
                lands, sparks there; ``color``: the tracer's)
       pet      a pet to bring along (a Looks.PETS key), true for any     */
  Scene.prototype.actor = function (o) {
    this._ownerSeq = (this._ownerSeq || 0) + 1;
    var prevOwner = this._owner;
    this._owner = this._ownerSeq;
    try { return this._actor(o); } finally { this._owner = prevOwner; }
  };
  Scene.prototype._actor = function (o) {
    var look = o.look || this.dress('survivors');
    var yaw = o.yaw === undefined ? (o.target ? R.yawTo(o.at, o.target) : 0) : o.yaw;
    var fwd = [Math.sin(yaw), 0, Math.cos(yaw)];
    var ahead = o.target || R.add(o.at, R.add(R.scale(fwd, 20), [0, 3.5, 0]));
    var action = o.action || 'aim';
    var spec;
    if (action === 'aim') spec = Pose.aim({ at: o.at, target: ahead, body: look.body, lean: o.lean, legs: o.legs, twist: o.twist });
    else if (action === 'run') spec = Pose.run({ at: o.at, yaw: yaw, body: look.body, phase: o.phase, look: ahead, hold: !!o.gear, lean: o.lean });
    else if (action === 'jump') spec = Pose.jump({ at: o.at, yaw: yaw, body: look.body, height: o.height, look: ahead, hold: !!o.gear, cheer: o.cheer, legs: o.legs });
    else if (action === 'carry') spec = Pose.carry({ at: o.at, yaw: yaw, body: look.body, phase: o.phase, look: ahead });
    else spec = Pose[action]({ at: o.at, yaw: o.yaw, target: ahead, body: look.body, look: ahead });
    spec.items = look.items;
    spec.body = look.body;
    spec.name = o.name;
    if (o.key === false) spec.key = false;
    if (o.gear) {
      spec.hold = { id: o.gear, side: o.side || -1 };
      if (o.gear === 'pb_chest' || o.gear === 'pb_idol') spec.hold.along = 0.9;
      // running or leaping with a gun: carried at the ready, muzzle forward
      if ((action === 'run' || action === 'jump') && !o.fire && R.LONG_GUNS[o.gear]) {
        spec.armR = { target: R.add(o.at, R.add(R.scale(fwd, 6), [0, 2.2 + (action === 'jump' ? (o.height || 2.6) : 0), 0])) };
        spec.armL = { target: R.add(o.at, R.add(R.add(R.scale(fwd, 5), [Math.cos(yaw) * 0.8, 0, -Math.sin(yaw) * 0.8]), [0, 2 + (action === 'jump' ? (o.height || 2.6) : 0), 0])) };
      } else if ((action === 'run' || action === 'jump') && o.fire) {
        spec.aim = ahead;
      }
    }
    if (o.spec) Object.keys(o.spec).forEach(function (k) { spec[k] = o.spec[k]; });
    var parts = this.player(spec);
    parts.lookAt = ahead;
    parts.yaw = yaw;
    parts.team = o.team;
    parts.owner = this._owner;
    parts.role = o;
    if (o.fire && parts.muzzle) {
      this.shoot(parts, o.hit || ahead, { color: o.color, impact: o.impact === false ? null : (o.hit || null), size: o.flash });
    }
    if (action === 'run' || action === 'carry') {
      this.add(FX.dust(R.add(o.at, R.scale(fwd, -0.6)), R.scale(fwd, -1), { seed: Math.floor(this.r() * 1e6), color: o.dust }));
    }
    if (o.after) o.after(parts, this);
    if (o.pet) {
      var key = o.pet === true ? this.petKey(o.petSet || 'action') : o.pet;
      this.petFor({ at: o.at, yaw: yaw, lookAt: ahead, key: o.key }, key, action === 'aim' && o.fire ? 'fire' : (action === 'carry' ? 'run' : action));
    }
    return parts;
  };

  /* A firefight between two teams, out of the set's own stand-ins: each
     keeps their spot and their side; the runners stay runners (some
     running and gunning), the ones standing open fire on the nearest of
     the other side; more of both join in round them; pets at their heels;
     a rocket or a blast going off among them.
       o.looks  {red: wardrobe key, blue: ...}
       o.gear   {red: [item ids], blue: [...]}
       o.extras how many more to bring in (default: up to six in all)
       o.petSet, o.petChance, o.color (tracer colour), o.blast (false: none) */
  Scene.prototype.teamBattle = function (o) {
    var S = this, slots = S.slots();
    var hero = S.hero(o.cluster || 26);
    slots.forEach(function (s, i) {
      if (s.team !== 'red' && s.team !== 'blue') s.team = i % 2 ? 'blue' : 'red';
    });
    var gearAt = { red: 0, blue: 0 };
    function gear(team) {
      var list = (o.gear && o.gear[team]) || ['use_rifle'];
      return list[gearAt[team]++ % list.length];
    }
    function centre(team, list) {
      var c = [0, 0, 0], n = 0;
      (list || slots).forEach(function (s) { if (s.team === team) { c = R.add(c, s.at); n++; } });
      return n ? R.scale(c, 1 / n) : null;
    }
    var cRed = centre('red', hero.slots) || centre('red'), cBlue = centre('blue', hero.slots) || centre('blue');
    if (!cRed && cBlue) cRed = R.add(cBlue, [-16, 0, 8]);
    if (!cBlue && cRed) cBlue = R.add(cRed, [16, 0, -8]);
    if (!cRed) { cRed = R.add(hero.centre, [-8, 0, 0]); cBlue = R.add(hero.centre, [8, 0, 0]); }
    function enemyOf(s) {
      var best = null, bd = 1e9;
      slots.forEach(function (e) {
        if (e.team === s.team) return;
        var d = R.len3(R.sub(e.at, s.at));
        if (d < bd) { bd = d; best = e; }
      });
      return best ? { at: best.at, d: bd } : { at: s.team === 'red' ? cBlue : cRed, d: 30 };
    }
    function chest(p) { return R.add(p, [0, 3.4, 0]); }
    function near(p, r) { return R.add(p, [(S.r() - 0.5) * r, (S.r() - 0.2) * r * 0.5, (S.r() - 0.5) * r]); }
    var petChance = o.petChance === undefined ? 0.5 : o.petChance;

    // 1. the set's own stand-ins, re-cast, where they stood
    slots.forEach(function (s, i) {
      var e = enemyOf(s), look = S.dress(o.looks[s.team]), g = gear(s.team);
      var role = { at: s.at, team: s.team, look: look, gear: g, petSet: o.petSet,
                   pet: S.r() < petChance ? true : null, key: hero.slots.indexOf(s) >= 0 };
      if (s.anim === 'run' || s.anim === 'walk') {
        role.action = 'run'; role.yaw = s.yaw; role.phase = i % 2 ? 1 : -1;
        if (e.d < 60 && S.r() < 0.3) { role.fire = true; role.target = chest(e.at); role.hit = near(chest(e.at), 2.2); }
      } else if (s.anim === 'jump') {
        role.action = 'jump'; role.yaw = s.yaw; role.height = 2.4;
      } else {
        role.action = 'aim'; role.target = chest(e.at); role.fire = S.r() < 0.75; role.hit = near(chest(e.at), 2.4);
      }
      role.color = o.color;
      if (o.role) o.role(role, s, i);
      S.actor(role);
    });
    // 2. the camera: the stage round the action, not just whoever is on it
    var stage = o.stage === undefined ? 10 : o.stage;
    [[stage, 0], [-stage, 0], [0, stage], [0, -stage]].forEach(function (d) {
      S.focus.push(R.add(hero.centre, [d[0], 1, d[1]]));
    });
    S.frameShot(o.camera || {});
    // 3. nobody hidden behind the set or cut off by the frame
    S.people.slice().forEach(function (p) {
      if (p.key && !S.visible(p)) S.drop(p.owner);
    });
    // 4. more of both sides, where the camera can see them
    var want = o.count || (S.shot.id === 'card' ? 9 : 7);
    var players = function () { return S.people.filter(function (p) { return p.r > 1.4; }).length; };
    for (var k = 0; k < 14 && players() < want; k++) {
      var team = k % 2 ? 'blue' : 'red';
      var anchor = (team === 'red' ? cRed : cBlue) || hero.centre;
      anchor = R.lerp3(anchor, hero.centre, 0.35);
      var foe = team === 'red' ? cBlue : cRed;
      var away = Math.atan2(anchor[0] - foe[0], anchor[2] - foe[2]);
      var at = S.spot(anchor, 3, 12, { angle: away + (S.r() - 0.5) * 2.6, spread: 1.6, margin: 0.09 });
      if (!at) continue;
      var role = { at: at, team: team, look: S.dress(o.looks[team]), gear: gear(team), action: 'aim',
                   target: chest(foe), fire: S.r() < 0.7, hit: near(chest(foe), 3), color: o.color,
                   pet: S.r() < petChance ? true : null, petSet: o.petSet };
      if (S.r() < 0.3) { role.action = 'run'; role.yaw = R.yawTo(at, foe); role.fire = false; role.target = null; }
      if (o.role) o.role(role, null, slots.length + k);
      S.actor(role);
    }
    // 5. a blast among them: a rocket landing just short of one side,
    // behind the action and clear of every face
    if (o.blast !== false) {
      var side = R.lerp3(hero.centre, S.r() < 0.5 ? cRed : cBlue, 0.5);
      var rad = o.blastSize || 2.6;
      var bp = S.blastSpot(side, 4, 16, rad);
      if (bp) S.add(FX.explosion(R.add(bp, [0, rad * 0.55, 0]), { radius: rad, seed: Math.floor(S.r() * 1e6), ground: bp[1] }));
    }
  };

  /* The hero cluster: the slots that stand closest together (the
     set's own idea of where the action is), and the middle of them. */
  Scene.prototype.hero = function (radius) {
    radius = radius || 24;
    var slots = this.slots();
    if (this.heroCentre) {
      // a hand-set centre for the action (a shot's direction says where)
      var hc = this.heroCentre;
      return { centre: hc.slice(), slots: slots.filter(function (b) { return R.len3(R.sub(hc, b.at)) < radius; }) };
    }
    if (!slots.length) return { centre: this.camera.target.slice(), slots: [] };
    var best = null, bestN = -1;
    slots.forEach(function (a) {
      var n = 0;
      slots.forEach(function (b) { if (R.len3(R.sub(a.at, b.at)) < radius) n++; });
      if (n > bestN) { bestN = n; best = a; }
    });
    var group = slots.filter(function (b) { return R.len3(R.sub(best.at, b.at)) < radius; });
    var c = [0, 0, 0];
    group.forEach(function (b) { c = R.add(c, b.at); });
    return { centre: R.scale(c, 1 / group.length), slots: group };
  };

  /* Whether something solid hangs over ``p`` (an interior, a tunnel). */
  Scene.prototype.roofed = function (p) {
    var x = p[0], z = p[2], y = p[1] + 6;
    return this.solids.some(function (b) {
      return x > b.lo[0] && x < b.hi[0] && z > b.lo[2] && z < b.hi[2] && b.lo[1] > y && b.lo[1] < y + 16 &&
             (b.hi[0] - b.lo[0]) > 18 && (b.hi[2] - b.lo[2]) > 18 && !b.q.set;
    });
  };

  /* How much of the way to the cast is blocked by things close to the lens
     (a water tower in the foreground, a beam across the frame). */
  Scene.prototype.clutter = function (eye, pts) {
    var self = this, blocked = 0, n = 0;
    pts.forEach(function (p) {
      [[0, 0], [-3, 0], [3, 0], [0, 3], [0, -2]].forEach(function (o) {
        var q = [p[0] + o[0], p[1] + o[1], p[2]];
        n++;
        if (!self.sees(q, eye)) blocked++;
      });
    });
    return n ? blocked / n : 0;
  };

  /* "Top-down at an angle": the set's own camera, swung up to at least
     ``elev`` degrees over the action (not under a roof), turned a little
     round it for the view with the most faces and the least in the way,
     then brought in until the cast fills the frame -- never through a wall.
       opt.az (degrees round the action, 0 = +z), opt.elev (at least),
       opt.elevExact, opt.elevMax, opt.swing (degrees either way), opt.margin
       (marginTop, marginBottom), opt.pull, opt.closest (studs), opt.farthest
       (of the set's distance), opt.horizon, opt.fov, opt.eye/target/fov/
       shiftY (a hand-set camera: used as is), opt.keep (the set's own) */
  Scene.prototype.frameShot = function (opt) {
    opt = Object.assign({}, opt || {});
    var cam = this.camera;
    // an expansive shot (a set built round the action): the horizon in the
    // top of the frame, the cast in the lower two thirds, the place round
    // them filling the rest
    // the set's own camera, exactly (a place that only works from inside)
    if (opt.keep || (this.recipe && this.recipe.keepCamera)) {
      opt.eye = this.env.camera.eye.slice(); opt.target = this.env.camera.target.slice(); opt.fov = this.env.camera.fov;
    }
    var wide = this.recipe && this.recipe.expansive !== false && !opt.eye;
    if (wide) {
      if (opt.elev === undefined && opt.elevExact === undefined) opt.elev = 27;
      if (opt.marginTop === undefined) opt.marginTop = 0.26;
      if (opt.breathe === undefined) opt.breathe = 1.02;
      if (opt.horizon === undefined) opt.horizon = this.recipe.horizon === undefined ? 0.8 : this.recipe.horizon;
    }
    if (opt.eye) {
      cam.eye = opt.eye.slice(); cam.target = (opt.target || cam.target).slice();
      if (opt.fov) cam.fov = opt.fov;
      if (opt.shiftY !== undefined) cam.shiftY = opt.shiftY;
      this.framed = { dist0: R.len3(R.sub(cam.eye, cam.target)), dist: R.len3(R.sub(cam.eye, cam.target)), kept: 0, of: 0 };
      return;
    }
    if (opt.fov) cam.fov = opt.fov;
    var self = this;
    var pts = this.focus.length ? this.focus.slice() : [cam.target];
    function centroid(list) {
      var c = [0, 0, 0];
      list.forEach(function (p) { c = R.add(c, p); });
      return R.scale(c, 1 / list.length);
    }
    var c = centroid(pts);
    var pull = opt.pull === undefined ? 0.85 : opt.pull;
    var target = R.lerp3(cam.target, c, pull);
    var d0 = R.sub(cam.eye, cam.target), dist = R.len3(d0);
    var az0 = Math.atan2(d0[0], d0[2]), el0 = Math.atan2(d0[1], Math.hypot(d0[0], d0[2]));
    // a hand-set bearing for the camera (degrees round the action, 0 = +z)
    if (opt.az !== undefined) { az0 = opt.az * Math.PI / 180; if (opt.swing === undefined) opt.swing = 0; }
    var indoor = this.roofed(c);
    var elev = indoor ? el0 : Math.max(el0, (opt.elev === undefined ? 32 : opt.elev) * Math.PI / 180);
    if (opt.elevExact !== undefined) elev = opt.elevExact * Math.PI / 180;
    if (opt.elevMax !== undefined) elev = Math.min(elev, opt.elevMax * Math.PI / 180);
    var margin = opt.margin === undefined ? 0.12 : opt.margin;
    var mTop = opt.marginTop === undefined ? margin * 0.8 : opt.marginTop, mBottom = opt.marginBottom === undefined ? margin * 0.6 : opt.marginBottom;
    // the lens shift that puts the horizon ``opt.horizon`` of the way down
    // from the top of the frame's upper half (0.8: near the top)
    var shiftY = 0;
    if (opt.horizon) shiftY = Math.max(0, Math.tan(elev) / Math.tan(cam.fov * Math.PI / 360) - opt.horizon);
    function dirOf(az, el) { return [Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)]; }
    function fits(D, dir, list) {
      var test = { eye: R.add(target, R.scale(dir, D)), target: target, fov: cam.fov, shiftY: shiftY };
      return list.every(function (p) {
        var s = self.screen(p, test);
        return s.front && s.x > margin && s.x < 1 - margin && s.y > mTop && s.y < 1 - mBottom;
      });
    }
    function fitDist(dir, list) {
      var lo = Math.min(dist * 0.9, opt.closest || 16), hi = dist * (opt.farthest || 1.15);
      if (!fits(hi, dir, list)) return hi;
      for (var i = 0; i < 20; i++) {
        var mid = (lo + hi) / 2;
        if (fits(mid, dir, list)) hi = mid; else lo = mid;
      }
      return hi * (opt.breathe || 1.04);
    }
    // without stragglers far from the rest
    var keep = pts.slice();
    var dir0 = dirOf(az0, elev);
    while (!fits(dist * (opt.farthest || 1.15), dir0, keep) && keep.length > 4) {
      var worst = 0, wd = -1, cc = centroid(keep);
      keep.forEach(function (p, i) { var dd = R.len3(R.sub(p, cc)); if (dd > wd) { wd = dd; worst = i; } });
      keep.splice(worst, 1);
    }
    var swing = (opt.swing === undefined ? 30 : opt.swing) * Math.PI / 180;
    var best = null;
    for (var n = -4; n <= 4; n++) {
      var az = az0 + swing * n / 4;
      var dir = dirOf(az, elev);
      var D = fitDist(dir, keep);
      var eye = R.add(target, R.scale(dir, D));
      var score = -Math.abs(n) * 0.04 - this.clutter(eye, keep) * 4;
      // faces matter as much as they are big in the frame: the players
      // nearest the lens should face it, a back in the foreground costs
      var ref = R.len3(R.sub(eye, target));
      self.people.forEach(function (o) {
        if (!o.key) return;
        var head = o.parts.headCentre || R.add(o.at, [0, 4.6, 0]);
        if (!self.sees(head, eye)) { score -= 0.4; return; }
        var w = (o.r > 1.4 ? 1 : 0.4) * Math.min(2.2, ref / Math.max(6, R.len3(R.sub(head, eye))));
        var to = R.norm([eye[0] - head[0], 0, eye[2] - head[2]]);
        var yaw = o.parts.yaw === undefined ? 0 : o.parts.yaw;
        var f = Math.sin(yaw) * to[0] + Math.cos(yaw) * to[2];
        score += w * (0.3 + 0.7 * f);
      });
      if (!best || score > best.score) best = { score: score, dir: dir, D: D };
    }
    var Dbest = best.D;
    for (var k = 0; k < 30; k++) {
      var e2 = R.add(target, R.scale(best.dir, Dbest));
      var inside = this.volumes.some(function (b) {
        return e2[0] > b.lo[0] - 0.8 && e2[0] < b.hi[0] + 0.8 && e2[1] > b.lo[1] - 0.8 && e2[1] < b.hi[1] + 0.8 &&
               e2[2] > b.lo[2] - 0.8 && e2[2] < b.hi[2] + 0.8;
      });
      if (!inside) break;
      Dbest *= 1.05;
    }
    cam.eye = R.add(target, R.scale(best.dir, Dbest));
    cam.target = target;
    cam.shiftY = shiftY;
    this.framed = { dist0: dist, dist: Dbest, kept: keep.length, of: pts.length, indoor: indoor };
  };

  // ================================================================ light
  function hexLin(h) { return Studio.hexLinear(h); }
  function lum(c) { return c[0] * 0.2126 + c[1] * 0.7152 + c[2] * 0.0722; }
  function mix3(a, b, t) { return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; }
  function smooth(a, b, x) { var t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }

  /* The set's sky -- top, horizon, sun, clouds, the light's tint -- as the
     studio's sky, sun, key, rim and fill.  A night set keeps its night (a
     cool moon, the set's own lamps and windows lit) but its people still
     get a key and a rim, so every one of them reads. */
  function lighting(S, opts) {
    var sk = S.sky;
    var top = hexLin(sk.top || '#7fb2e5'), hor = hexLin(sk.horizon || '#e8f0f8'), tint = hexLin(sk.tint || '#ffffff');
    var sun = R.norm(sk.sun || [0.35, 0.7, -0.25]);
    if (sun[1] < 0.12) sun = R.norm([sun[0], 0.12, sun[2]]);
    var bright = lum(mix3(top, hor, 0.5));
    var night = smooth(0.12, 0.012, bright);           // 0 by day, 1 by night
    var low = smooth(0.45, 0.12, sun[1]);              // a low sun is a warm one
    var sky = {
      top: top, mid: mix3(top, hor, 0.45), horizon: hor, glow: mix3(tint, [1, 0.85, 0.6], low * 0.4),
      sunDir: sun, sunColor: R.scale(tint, 5 * (1 - night * 0.7)), clouds: sk.clouds || 0,
      cloudLit: mix3(tint, [1, 1, 1], 0.5), cloudShade: mix3(top, hor, 0.3)
    };
    // the camera's side: the key comes from over its shoulder
    var view = R.norm(R.sub(S.camera.target, S.camera.eye));
    var keyDir = R.norm([-view[0] + view[2] * 0.6, 0.85, -view[2] - view[0] * 0.6]);
    var rimDir = R.norm([view[0] * 0.9 - view[2] * 0.4, 0.45, view[2] * 0.9 + view[0] * 0.4]);
    var q = opts.preview ? 0.35 : 1;
    var sunRad = R.scale(mix3([1, 1, 1], tint, 0.6), 1.35 * (1 - night * 0.62));
    var lights = Studio.lightRig({
      seed: 11,
      sun: { dir: sun, spread: 0.035, samples: Math.max(5, Math.round(14 * q)), radiance: sunRad },
      key: { dir: keyDir, spread: 0.14, samples: Math.max(3, Math.round(8 * q)), radiance: R.scale([0.95, 0.93, 0.9], 0.75 + night * 0.35),
             far: true, world: 0.16 + 0.1 * (1 - night) },
      sky: { samples: Math.max(16, Math.round(60 * q)), intensity: 0.4 + 0.25 * night,
             color: (function () {
               var sd = sun;
               return function (d) {
                 var h = Math.max(0, d[1]);
                 var c = mix3(sky.horizon, mix3(sky.mid, sky.top, smooth(0.2, 0.85, h)), smooth(0, 0.22, h));
                 var cs = Math.max(0, d[0] * sd[0] + d[1] * sd[1] + d[2] * sd[2]);
                 c = R.add(c, R.scale(sky.glow, Math.pow(cs, 6) * 0.25));
                 // mostly white: a coloured fill turns yellow skin olive
                 var l = c[0] * 0.3 + c[1] * 0.55 + c[2] * 0.15;
                 var lift = Math.max(l, 0.18 + 0.12 * night);
                 var k = 0.35;
                 return [lift + (c[0] - l) * k, lift + (c[1] - l) * k, lift + (c[2] - l) * k];
               };
             })(), far: true }
    });
    return {
      sky: sky, lights: lights, night: night, keyDir: keyDir, rimDir: rimDir,
      cfg: {
        bounce: R.scale(mix3(hor, [0.6, 0.55, 0.45], 0.5), 0.22),
        rim: { color: mix3([1, 0.97, 0.92], tint, 0.35), dir: rimDir, strength: 0.75 + night * 0.5 },
        key: { dir: keyDir, color: [0.9, 0.88, 0.84] },
        ambient: mix3([0.55, 0.57, 0.62], [0.32, 0.36, 0.48], night),
        neon: 2.1 + night * 0.5,
        charLift: [0.1, 0.075, 0.04],
        worldLight: opts.worldLight || (0.8 + night * 0.08),
        worldSaturation: opts.worldSaturation || 0.72,
        worldSaturationRange: [30, 90],
        skySaturation: 0.8,
        fog: { color: mix3(hor, top, 0.3), start: 60, end: 900, max: 0.28 },
        bloom: { threshold: 1.05, strength: 0.26 + night * 0.08 },
        shafts: { strength: 0 },
        grade: { exposure: 1.0 + night * 0.12, vignette: 0.26, grain: 0.006, saturation: 1.06, contrast: 1.06,
                 lift: [0.008, 0.008, 0.014], gain: [1.0, 0.99, 0.975] }
      }
    };
  }

  // ================================================================ render
  var atlasReady = false;
  function hiresAtlas(k) {
    if (atlasReady) return;
    var CELL = Textures.CELL, GRID = Textures.GRID;
    var canvas = document.createElement('canvas');
    canvas.width = CELL * GRID * k;
    canvas.height = CELL * GRID * k;
    var ctx = canvas.getContext('2d', { willReadFrequently: true });
    ctx.setTransform(k, 0, 0, k, 0, 0);
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, CELL, CELL);
    Textures.atlasCanvas = canvas;
    Textures.ctx = ctx;
    atlasReady = true;
  }

  /* For directing by hand: the world's grid every 5 studs (labelled every
     10), the set's own stand-ins (white rings, numbered), the cast (yellow
     dots) and the infected (green crosses), drawn over the picture. */
  function overlay(canvas, S, W, H) {
    var g = canvas.getContext('2d');
    var c = S.hero(30).centre, y0 = c[1];
    function pt(p) { var s = S.screen(p); return s.front ? [s.x * W, s.y * H] : null; }
    g.lineWidth = 1;
    g.font = '11px sans-serif';
    for (var x = Math.round(c[0] / 5) * 5 - 60; x <= c[0] + 60; x += 5) {
      for (var z = Math.round(c[2] / 5) * 5 - 60; z <= c[2] + 60; z += 5) {
        var a = pt([x, y0, z]), b = pt([x + 5, y0, z]), d = pt([x, y0, z + 5]);
        if (!a) continue;
        g.strokeStyle = (x % 10 === 0 && z % 10 === 0) ? 'rgba(255,255,255,.35)' : 'rgba(255,255,255,.14)';
        if (b) { g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
        if (d) { g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(d[0], d[1]); g.stroke(); }
        if (x % 10 === 0 && z % 10 === 0 && a[0] > 0 && a[0] < W && a[1] > 0 && a[1] < H) {
          g.fillStyle = 'rgba(255,255,255,.75)';
          g.fillText(x + ',' + z, a[0] + 2, a[1] - 2);
        }
      }
    }
    S.env.players.forEach(function (p, i) {
      var q = pt(p.at);
      if (!q) return;
      g.strokeStyle = '#fff'; g.lineWidth = 2;
      g.beginPath(); g.arc(q[0], q[1], 9, 0, Math.PI * 2); g.stroke();
      g.fillStyle = '#fff'; g.fillText('S' + i + ' ' + p.at.map(Math.round).join(','), q[0] + 10, q[1] + 4);
    });
    S.people.forEach(function (o) {
      var q = pt(o.at);
      if (!q) return;
      g.fillStyle = o.r > 1.4 ? '#ffd23a' : '#ff7ad8';
      g.beginPath(); g.arc(q[0], q[1], 4, 0, Math.PI * 2); g.fill();
    });
    S.env.zombies.forEach(function (z) {
      var q = pt(z.z.pos);
      if (!q) return;
      g.strokeStyle = '#7dff9a'; g.lineWidth = 2;
      g.beginPath(); g.moveTo(q[0] - 5, q[1] - 5); g.lineTo(q[0] + 5, q[1] + 5); g.moveTo(q[0] + 5, q[1] - 5); g.lineTo(q[0] - 5, q[1] + 5); g.stroke();
    });
    g.fillStyle = 'rgba(0,0,0,.6)'; g.fillRect(0, H - 18, W, 18);
    g.fillStyle = '#fff';
    var cam = S.camera;
    g.fillText('eye ' + cam.eye.map(function (v) { return v.toFixed(1); }).join(',') + '  target ' +
               cam.target.map(function (v) { return v.toFixed(1); }).join(',') + '  fov ' + cam.fov +
               (cam.shiftY ? '  shiftY ' + cam.shiftY.toFixed(2) : ''), 6, H - 5);
  }

  function seedOf(str) {
    var h = 2166136261;
    for (var i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }

  function renderShot(worldId, shotId, opts) {
    opts = opts || {};
    var shot = findShot(worldId, shotId);
    return loadScripts(shot).then(function () {
      hiresAtlas(opts.preview ? 2 : 3);
      var env = capture(shot.kind);
      // the place: this map's set recipe (sets/<world>.js, or a file of its own)
      var recipes = (global.SetRecipes || {})[worldId] || {};
      var rc = recipes[shotId] || recipes._default || null;
      // (another ``seed`` deals the outfits, the gear and the spots again)
      var deal = worldId + ':' + shotId + (rc && rc.seed ? ':' + rc.seed : '');
      var S = new Scene(shot, env, seedOf(deal));
      S.seed = seedOf(deal + ':set');
      S.recipe = rc;
      if (rc && rc.look) S.look = Object.assign({}, rc.look);
      if (rc && rc.sky) Object.keys(rc.sky).forEach(function (k) { S.sky[k] = rc.sky[k]; });
      if (rc && rc.centre) S.heroCentre = rc.centre;
      if (rc && global.SetExpand) S.groundY = SetExpand.ground(S, rc);
      var direct = (rc && rc.direct) || Direct[worldId];
      if (direct) direct(S, shot, opts);
      if (rc && global.SetExpand) SetExpand.world(S, rc);
      if (rc && rc.finish && global.SetExpand) SetExpand.finish(S, rc);
      if (rc && rc.fog) S.look.cfg = Object.assign({}, S.look.cfg || {}, { fog: { color: Studio.hexLinear(rc.fog.color), start: rc.fog.start || 60, end: rc.fog.end || 700, max: rc.fog.max === undefined ? 0.35 : rc.fog.max } });
      if (opts.debug === 'plan') {
        var hc = S.hero(30).centre;
        S.camera = { eye: [hc[0] + 0.01, hc[1] + 95, hc[2] + 18], target: [hc[0], hc[1], hc[2]], fov: 50 };
      }
      var all = env.parts.concat(S.fx);
      S.cast.forEach(function (list) { list.forEach(function (q) { all.push(q); }); });
      all.forEach(function (p) { if (p.dec && !p.decSlot) p.decSlot = Textures.decal(p.dec); });
      var card = shotId === 'card';
      var W = opts.width || (card ? 1280 : 960), H = opts.height || (card ? 720 : 540);
      if (opts.preview && !opts.full) { W = Math.round(W / 2); H = Math.round(H / 2); }
      var studio = new Studio({ width: W, height: H, supersample: opts.ss || (opts.preview ? 1 : 2), log: function () {} });
      studio.prepareMeshes();
      studio.setParts(all);
      studio.uploadAtlas();
      var L = lighting(S, { preview: opts.preview, worldLight: S.look.worldLight, worldSaturation: S.look.worldSaturation });
      var focusC = [0, 0, 0];
      S.focus.forEach(function (p) { focusC = R.add(focusC, p); });
      if (S.focus.length) focusC = R.scale(focusC, 1 / S.focus.length); else focusC = S.camera.target;
      var focusD = R.len3(R.sub(focusC, S.camera.eye));
      var ext = 60;
      var cfg = Object.assign({
        camera: S.camera,
        shadow: { nearRes: opts.preview ? 1024 : 2048, farRes: opts.preview ? 1024 : 2048,
                  near: { centre: focusC, radius: Math.max(26, focusD * 0.55), depth: 160 },
                  far: { centre: S.camera.target, radius: Math.max(ext, focusD * 1.6), depth: 500 } },
        lights: L.lights,
        sky: L.sky,
        dof: { focus: focusD, aperture: opts.preview ? 0 : (S.look.aperture === undefined ? 3.2 : S.look.aperture),
               maxCoc: opts.preview ? 0 : 6, nearKeep: 0.9 }
      }, L.cfg);
      // the recipe's own (look.cfg), on top of what the sky asks for: a
      // ``grade`` that only says its contrast keeps the rest of the grade
      Object.keys(S.look.cfg || {}).forEach(function (k) {
        var v = S.look.cfg[k];
        cfg[k] = v && typeof v === 'object' && !Array.isArray(v) ? Object.assign({}, cfg[k], v) : v;
      });
      // an interior lit by its own lamps reads darker than the sky says
      if (rc && rc.exposure) cfg.grade = Object.assign({}, cfg.grade, { exposure: cfg.grade.exposure * rc.exposure });
      studio.render(cfg);
      var c2 = document.createElement('canvas');
      c2.width = W; c2.height = H;
      c2.getContext('2d').drawImage(studio.canvas, 0, 0);
      if (opts.debug === 'grid' || opts.debug === 'plan') overlay(c2, S, W, H);
      var png = c2.toDataURL('image/png');
      // let the GPU memory go before the next shot
      var gl = studio.gl, lose = gl.getExtension('WEBGL_lose_context');
      if (lose) lose.loseContext();
      return { png: png, width: W, height: H,
               note: S.people.length + ' people, ' + S.fx.length + ' fx parts' + (L.night > 0.5 ? ', night' : '') +
                     (S.framed ? ', camera ' + Math.round(S.framed.dist0) + '->' + Math.round(S.framed.dist) + ' (' + S.framed.kept + '/' + S.framed.of + ')' : '') };
    });
  }

  var Shoot = {
    solidsOf: solidsOf,
    volumesOf: volumesOf,
    Direct: Direct,
    Scene: Scene,
    Pose: Pose,
    findShot: findShot,
    capture: capture,
    render: renderShot,
    probe: function (worldId, shotId) {
      var shot = findShot(worldId, shotId);
      return loadScripts(shot).then(function () {
        var env = capture(shot.kind);
        return {
          world: worldId, shot: shotId, kind: shot.kind,
          summary: { parts: env.parts.length, players: env.players.length, zombies: env.zombies.length,
                     hiders: env.hiders.length, tracers: env.tracers.length },
          camera: env.camera, sky: env.sky, bounds: bounds(env.parts),
          players: env.players.map(function (p) {
            return { at: p.at.map(round1), yaw: round1(p.yaw), anim: p.anim, team: p.team,
                     holding: p.holding === 'gun' ? 'gun' : (p.holding ? 'item' : null), source: p.source };
          }),
          zombies: env.zombies.map(function (z) { return { kind: z.z.kind, at: z.z.pos.map(round1), anim: z.z.anim }; }),
          hiders: env.hiders.map(function (h) { return { at: h.at.map(round1), yaw: round1(h.yaw) }; }),
          tracers: env.tracers
        };
      });
    }
  };
  global.Shoot = Shoot;
})(window);
