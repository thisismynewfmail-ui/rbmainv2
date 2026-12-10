/* Plunder Bay -- Isla Rex (app/game/maps/events/plunder_bay/islarex.py).

   The island's own moving scenery, its arrival scene and its picture.  The
   T-Rex itself is the twist's (static/js/worlds/plunder_bay_twists.js).

     islarex_volcano      the volcano on the horizon smoking, now and then a glow
     islarex_vines        lianas hanging off the cliffs and the kapok, swaying
     islarex_ptero        pterosaurs wheeling over the cliffs, one diving now and then
     islarex_brachio      sauropods browsing beyond the cliffs (one has found a hat)
     islarex_stego        a stegosaurus grazing along the cliff top
     islarex_raptors      raptors darting through the meadow -- off when you come near
     islarex_compys       little compys on the beach, following you at a distance
     islarex_butterflies  blue morphos fluttering over the flowers
     islarex_ripples      the puddle in a footprint: rings, and a thump when the Rex is out
     islarex_ferns        giant fern clumps swaying, parting round whoever pushes through
     islarex_steam        steam puffing out of a crack
     islarex_dragonflies  giant dragonflies darting over the river
     islarex_hatch        a cracked egg in the nest -- and now and then a baby Rex
     islarex_cage         the cage door hanging off one hinge, creaking in the breeze
     islarex_leaves       leaves and petals drifting down the river */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var near = function (ctx, p, r) {
      var v = ctx && ctx.viewer ? ctx.viewer() : null;
      return v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[2] - p[2]) < r;
    };
    var players = function (ctx) { return ctx && ctx.players ? ctx.players() : []; };

    /* The volcano: a plume of smoke rolling up out of the crater and off
       on the wind, the crater glowing; every so often it coughs up a
       spatter of fire. */
    Rigs.register('islarex_volcano', function (spec) {
      var H = spec.h || 120;
      return {
        radius: 500,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          var glow = 0.55 + 0.25 * Math.sin(t * 0.9) + 0.2 * Math.sin(t * 2.3);
          pen.part(f, 'cyl', [0, -2, 0], [44, 4, 44], '#ff7a2a', { a: 0.5 * glow, m: 'neon' });
          for (var i = 0; i < 14; i++) {
            var u = (t * 0.035 + i / 14) % 1;
            var s = 18 + u * 70;
            pen.part(f, 'sph', [u * u * 90 + Math.sin(i * 2.1) * 8, u * H, -u * 30 + Math.cos(i * 1.7) * 6],
                     [s, s * 0.7, s], i % 3 ? '#8a8480' : '#6a6460', { a: 0.55 * (1 - u) });
          }
          var cough = (t + 13) % 23;
          if (cough < 3) {
            for (var k = 0; k < 8; k++) {
              var a = k * TAU / 8 + 0.4, g = cough;
              pen.part(f, 'sph', [Math.cos(a) * g * 14, g * 30 - g * g * 9, Math.sin(a) * g * 14], [5, 5, 5],
                       k % 2 ? '#ffb03a' : '#ff5a1a', { m: 'neon', a: Math.max(0, 1 - g / 3) });
            }
          }
        }
      };
    });

    /* Lianas: ropes of vine hanging down a cliff face (``w`` wide along x,
       in front of the face at p) or round a trunk (``ring``), swaying, a
       leaf here and there.  The waterfall's own stretch is left bare. */
    Rigs.register('islarex_vines', function (spec) {
      var n = spec.n || 8, W = spec.w || 40, seed = spec.seed || 0, vines = [];
      for (var i = 0; i < n; i++) {
        var x, z;
        if (spec.ring) {
          var a = i * TAU / n + seed;
          x = Math.sin(a) * (5 + hash(seed + i) * 3); z = Math.cos(a) * (5 + hash(seed + i) * 3);
        } else {
          x = -W / 2 + (i + 0.5) * W / n + (hash(seed + i * 3) - 0.5) * 3;
          if (Math.abs(x) < 15) x += x < 0 ? -15 : 15;
          z = 0.7;
        }
        vines.push({ x: x, z: z, len: 8 + hash(seed + i * 7) * 12, ph: hash(i + seed) * TAU });
      }
      return {
        radius: W / 2 + 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          vines.forEach(function (v) {
            var segs = 6, prev = [spec.p[0] + v.x, spec.p[1], spec.p[2] + v.z];
            for (var s = 1; s <= segs; s++) {
              var f = s / segs;
              var sway = Math.sin(t * 0.8 + v.ph) * 1.4 * f * f;
              var pt = [spec.p[0] + v.x + sway, spec.p[1] - v.len * f, spec.p[2] + v.z + Math.cos(t * 0.6 + v.ph) * 0.6 * f];
              pen.rod(prev, pt, 0.28, s % 2 ? '#3f7a2e' : '#4a8a34', null, 'box');
              if (s % 2 === 0) pen.part(frame(pt, v.ph + s, 1), 'box', [0.4, 0, 0], [1.0, 0.12, 0.6], '#5aa83a');
              prev = pt;
            }
          });
        }
      };
    });

    function drawPtero(pen, p, yaw, roll, flap, glide) {
      var f = child(frame(p, yaw, 1), [0, 0, 0], 0, 0, roll);
      pen.part(f, 'box', [0, 0, 0], [0.9, 0.8, 2.6], '#a8603a');
      pen.part(f, 'box', [0, 0.25, 1.9], [0.6, 0.6, 1.4], '#b8703a');
      pen.part(f, 'box', [0, 0.15, 3.4], [0.3, 0.3, 2.2], '#e8c070');
      pen.part(f, 'box', [0, 0.8, 1.6], [0.12, 1.2, 1.6], '#d8402a', { rx: -0.6 });
      pen.part(f, 'box', [0, 0, -1.8], [0.2, 0.2, 1.6], '#a8603a');
      var w = glide ? 0.06 : Math.sin(flap) * 0.7;
      [-1, 1].forEach(function (e) {
        var inner = child(f, [e * 0.4, 0.1, 0.2], 0, 0, -e * w);
        pen.part(inner, 'box', [e * 2.0, 0, 0], [4.0, 0.12, 1.8], '#c8804a');
        var outer = child(inner, [e * 4.0, 0, 0], 0, 0, -e * w * 0.7);
        pen.part(outer, 'box', [e * 1.8, 0, -0.3], [3.6, 0.1, 1.2], '#b8703a');
      });
    }

    /* Pterosaurs wheeling over the cliffs: wings beating and then a long
       glide, banking into the turns; now and then one folds and dives for
       the river, and climbs again. */
    Rigs.register('islarex_ptero', function (spec, ctx) {
      var n = spec.n || 3, R = spec.r || 30, seed = spec.seed || 0, said = -1;
      return {
        radius: R + 120,
        update: function (dt, t) {
          var slot = Math.floor(t / 9);
          if (slot !== said && hash(slot + seed) < 0.4) {
            said = slot;
            if (near(ctx, spec.p, 140) && ctx.sound) ctx.sound('islarex_screech', spec.p, 0.5);
          }
        },
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = t * 0.18 + i * TAU / n + seed;
            var dive = ((t + i * 7 + seed * 3) % 26) / 26, dy = 0, dz = 0;
            if (i === 0 && dive < 0.22) { var k = dive / 0.22; dy = -Math.sin(k * Math.PI) * 32; dz = Math.sin(k * Math.PI) * 40; }
            var p = [spec.p[0] + Math.cos(a) * R, spec.p[1] + Math.sin(a * 2 + i) * 4 + dy, spec.p[2] + Math.sin(a) * R * 0.6 + dz];
            var glide = Math.sin(t * 0.7 + i * 2.1) > -0.1;
            drawPtero(pen, p, a + Math.PI, -0.35, t * 7 + i, glide && dy > -4);
          }
        }
      };
    });

    /* Sauropods beyond the cliffs: great grey-green backs, necks climbing
       out of the trees, heads browsing the canopy and swinging slowly from
       one tree to the next; one of them is wearing a pirate's hat. */
    Rigs.register('islarex_brachio', function (spec) {
      var n = spec.n || 2, seed = spec.seed || 0;
      return {
        radius: 160,
        blocks: true,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var bx = spec.p[0] + (i - (n - 1) / 2) * 34, bz = spec.p[2] - i * 14;
            var yaw = Math.PI * 0.5 + Math.sin(seed + i) * 0.6;
            var f = frame([bx, spec.p[1], bz], yaw, 1.4);
            pen.part(f, 'box', [0, 16, 0], [12, 12, 26], '#6a7a68');
            pen.part(f, 'box', [0, 10.5, 0.5], [10, 3, 22], '#8a9a80');
            [[-4, 9], [4, 9], [-4, -9], [4, -9]].forEach(function (l) {
              pen.part(f, 'box', [l[0], 5, l[1]], [3.4, 10, 3.4], '#5e6e5c');
            });
            pen.part(f, 'box', [0, 15, -18], [5, 5, 12], '#6a7a68', { rx: -0.3 });
            var swing = Math.sin(t * 0.18 + i * 2 + seed) * 0.5, nod = Math.sin(t * 0.5 + i) * 0.12;
            var nf = child(f, [0, 19, 11], -0.45 + nod, swing, 0), seg = nf;
            for (var s = 0; s < 9; s++) {
              pen.part(seg, 'box', [0, 1.8, 0], [5.0 - s * 0.32, 4.0, 5.0 - s * 0.32], s % 2 ? '#6a7a68' : '#728270');
              pen.part(seg, 'box', [0, 1.8, -2.4 + s * 0.16], [1.0, 3.6, 0.6], '#5a6a58');
              seg = child(seg, [0, 3.6, 0], 0.05, 0, 0);
            }
            var hf = child(seg, [0, 0.6, 0.6], 1.0 + Math.sin(t * 0.9 + i) * 0.15, 0, 0);
            pen.part(hf, 'box', [0, 0.4, 1.4], [2.6, 2.2, 4.2], '#728270');
            pen.part(hf, 'box', [0, -0.5, 2.0 + Math.abs(Math.sin(t * 2.2 + i)) * 0.2], [2.2, 0.6, 3.0], '#62705e');
            pen.part(hf, 'box', [-1.35, 0.8, 1.8], [0.1, 0.5, 0.5], '#1a1a1a');
            pen.part(hf, 'box', [1.35, 0.8, 1.8], [0.1, 0.5, 0.5], '#1a1a1a');
            if (spec.hat && i === 0) {
              pen.part(hf, 'box', [0, 1.9, 1.0], [4.4, 0.4, 3.6], '#1a1a22');
              pen.part(hf, 'box', [0, 2.6, 1.0], [2.6, 1.2, 2.2], '#1a1a22');
              pen.part(hf, 'box', [0, 2.3, 2.15], [1.2, 0.8, 0.1], '#f0ece0');
            }
          }
        }
      };
    });

    /* A stegosaurus grazing along the cliff top: plates up its back in two
       colours, spikes on its tail, its head down in the ferns, walking a
       little way and stopping. */
    Rigs.register('islarex_stego', function (spec) {
      var W = spec.w || 30, seed = spec.seed || 0;
      return {
        radius: W + 40,
        blocks: true,
        draw: function (pen, t) {
          var cyc = (t * 0.03 + seed) % 2, u = cyc < 1 ? cyc : 2 - cyc;
          var walking = Math.abs(Math.sin(t * 0.5 + seed)) > 0.4;
          var x = spec.p[0] + (u - 0.5) * W, yaw = cyc < 1 ? Math.PI / 2 : -Math.PI / 2;
          var f = frame([x, spec.p[1], spec.p[2]], yaw, 1.2);
          var st = walking ? Math.sin(t * 4) * 0.35 : 0;
          pen.part(f, 'box', [0, 4.6, 0], [4.4, 3.8, 8.4], '#7a8a4a');
          pen.part(f, 'box', [0, 3.4, 0.4], [3.6, 1.4, 7.0], '#c8b878');
          [[-1.6, 2.6, st], [1.6, 2.6, -st], [-1.6, -2.6, -st], [1.6, -2.6, st]].forEach(function (l) {
            pen.part(child(f, [l[0], 4, l[1]], l[2], 0, 0), 'box', [0, -2, 0], [1.3, 4.0, 1.3], '#6a7a3a');
          });
          for (var k = 0; k < 6; k++) {
            var z = -3.2 + k * 1.3, h = 1.6 + Math.sin(k / 5 * Math.PI) * 1.4;
            pen.part(f, 'box', [0, 6.5 + h / 2, z], [0.4, h, 1.4], k % 2 ? '#c8502a' : '#e8803a');
          }
          var tf = child(f, [0, 4.4, -4.2], 0.25, Math.sin(t * 0.9) * 0.3, 0);
          pen.part(tf, 'box', [0, 0, -2.4], [1.8, 1.6, 5.0], '#7a8a4a');
          [-1, 1].forEach(function (e) { pen.part(tf, 'box', [e * 1.1, 0.6, -4.6], [0.3, 0.3, 1.6], '#e8e0c8', { ry: e * 0.6, rx: -0.4 }); });
          var graze = walking ? 0 : 0.6 + Math.sin(t * 1.4) * 0.12;
          var hf = child(f, [0, 4.0, 4.4], graze, 0, 0);
          pen.part(hf, 'box', [0, -0.4, 1.4], [1.4, 1.2, 2.6], '#7a8a4a');
          pen.part(hf, 'box', [-0.7, -0.1, 2.2], [0.1, 0.3, 0.3], '#1a1a1a');
          pen.part(hf, 'box', [0.7, -0.1, 2.2], [0.1, 0.3, 0.3], '#1a1a1a');
        }
      };
    });

    function drawRaptor(pen, p, yaw, run, t, i, colour) {
      var f = frame(p, yaw, 1);
      var st = Math.sin(t * 16 + i) * 0.7 * run;
      pen.part(f, 'box', [0, 2.2, 0], [1.2, 1.3, 2.6], colour);
      pen.part(f, 'box', [0, 2.9, 1.5], [0.8, 1.4, 0.9], colour, { rx: -0.5 });
      pen.part(f, 'box', [0, 3.6, 2.2], [0.8, 0.8, 1.6], colour);
      pen.part(f, 'box', [0, 3.3, 2.7], [0.7, 0.3, 1.0], '#c8b088');
      pen.part(f, 'box', [-0.42, 3.8, 2.4], [0.06, 0.2, 0.25], '#ffd23a');
      pen.part(f, 'box', [0.42, 3.8, 2.4], [0.06, 0.2, 0.25], '#ffd23a');
      for (var k = 0; k < 3; k++) pen.part(f, 'box', [0, 2.3 + k * 0.08, -2.0 - k * 1.2], [0.7 - k * 0.18, 0.6 - k * 0.12, 1.3], colour, { ry: Math.sin(t * 3 + i + k) * 0.15 });
      pen.part(f, 'box', [0, 2.75, 0], [1.25, 0.2, 2.2], '#7a4a2a');
      [-1, 1].forEach(function (e) {
        var leg = child(f, [e * 0.45, 1.8, -0.2], e * st, 0, 0);
        pen.part(leg, 'box', [0, -0.8, 0.1], [0.45, 1.6, 0.6], colour);
        pen.part(leg, 'box', [0, -1.6, 0.4], [0.5, 0.25, 0.9], '#5a4a30');
      });
    }

    /* Raptors in the meadow: a pack darting from spot to spot, heads low;
       somebody comes near and they are off in a burst the other way. */
    Rigs.register('islarex_raptors', function (spec, ctx) {
      var n = spec.n || 3, R = spec.r || 16, seed = spec.seed || 0, pack = [];
      for (var i = 0; i < n; i++) pack.push({ x: spec.p[0] + (hash(seed + i) - 0.5) * R, z: spec.p[2] + (hash(seed + i * 5) - 0.5) * R, yaw: 0, run: 0, goal: null, wait: hash(i) * 2 });
      var chirp = 0;
      return {
        radius: R + 50,
        blocks: true,
        update: function (dt, t) {
          var ps = players(ctx);
          pack.forEach(function (r, i) {
            var threat = null;
            ps.forEach(function (pl) { if (Math.hypot(pl.pos[0] - r.x, pl.pos[2] - r.z) < 12) threat = pl; });
            if (threat) {
              var dx = r.x - threat.pos[0], dz = r.z - threat.pos[2], dl = Math.hypot(dx, dz) || 1;
              r.goal = [clamp(r.x + dx / dl * 14, spec.p[0] - R, spec.p[0] + R), clamp(r.z + dz / dl * 14, spec.p[2] - R, spec.p[2] + R)];
              r.wait = 0;
              if (t - chirp > 4 && ctx.sound) { chirp = t; ctx.sound('islarex_chirp', [r.x, spec.p[1], r.z], 0.6); }
            }
            if (!r.goal) {
              r.wait -= dt;
              if (r.wait <= 0) r.goal = [spec.p[0] + (Math.random() - 0.5) * 2 * R, spec.p[2] + (Math.random() - 0.5) * 2 * R];
              r.run = Rigs.approach(r.run, 0, 6, dt);
              return;
            }
            var gx = r.goal[0] - r.x, gz = r.goal[1] - r.z, gd = Math.hypot(gx, gz);
            if (gd < 0.8) { r.goal = null; r.wait = 0.8 + Math.random() * 2.5; return; }
            var sp = (threat ? 18 : 9) * Math.min(1, gd / 2);
            r.x += gx / gd * sp * dt; r.z += gz / gd * sp * dt;
            r.yaw = Rigs.approachAngle(r.yaw, Math.atan2(gx, gz), 10, dt);
            r.run = Rigs.approach(r.run, 1, 8, dt);
          });
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          pack.forEach(function (r, i) {
            drawRaptor(pen, [r.x, spec.p[1], r.z], r.yaw, r.run, t, i, i % 2 ? '#b8986a' : '#a8885a');
          });
        }
      };
    });

    /* Compys: a gaggle of little dinosaurs on the beach, hopping about --
       and following whoever comes by, at a safe distance, heads cocked. */
    Rigs.register('islarex_compys', function (spec, ctx) {
      var n = spec.n || 6, R = spec.r || 14, seed = spec.seed || 0, crew = [];
      for (var i = 0; i < n; i++) crew.push({ x: spec.p[0] + (hash(seed + i) - 0.5) * R, z: spec.p[2] + (hash(seed + i * 3) - 0.5) * R, yaw: 0, hop: hash(i) * TAU });
      return {
        radius: R + 40,
        blocks: true,
        update: function (dt, t) {
          var ps = players(ctx), lead = null, best = 30;
          ps.forEach(function (pl) {
            var d = Math.hypot(pl.pos[0] - spec.p[0], pl.pos[2] - spec.p[2]);
            if (d < best) { best = d; lead = pl; }
          });
          crew.forEach(function (c, i) {
            var gx, gz;
            if (lead) {
              var a = i * TAU / n + t * 0.2;
              gx = lead.pos[0] + Math.sin(a) * 7; gz = lead.pos[2] + Math.cos(a) * 7;
            } else {
              gx = spec.p[0] + Math.sin(t * 0.13 + i * 1.7 + seed) * R; gz = spec.p[2] + Math.cos(t * 0.11 + i * 2.3) * R * 0.6;
            }
            gx = clamp(gx, spec.p[0] - R * 1.4, spec.p[0] + R * 1.4); gz = clamp(gz, spec.p[2] - R, spec.p[2] + R);
            var dx = gx - c.x, dz = gz - c.z, d = Math.hypot(dx, dz);
            if (d > 0.5) {
              var sp = Math.min(d, 8) * 1.4;
              c.x += dx / d * sp * dt; c.z += dz / d * sp * dt;
              c.yaw = Rigs.approachAngle(c.yaw, Math.atan2(dx, dz), 8, dt);
              c.hop += dt * 14;
            } else if (lead) {
              c.yaw = Rigs.approachAngle(c.yaw, Math.atan2(lead.pos[0] - c.x, lead.pos[2] - c.z), 6, dt);
            }
          });
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          crew.forEach(function (c, i) {
            var y = spec.p[1] + Math.abs(Math.sin(c.hop)) * 0.5;
            var f = frame([c.x, y, c.z], c.yaw, 0.55);
            pen.part(f, 'box', [0, 1.6, 0], [0.9, 0.9, 1.8], i % 2 ? '#6a9a4a' : '#7aa858');
            pen.part(f, 'box', [0, 2.3, 1.1], [0.6, 0.6, 1.0], '#7aa858', { rz: Math.sin(t * 2 + i) * 0.3 });
            pen.part(f, 'box', [0, 1.7, -1.6], [0.4, 0.4, 1.8], '#6a9a4a');
            pen.part(f, 'box', [-0.32, 2.45, 1.3], [0.06, 0.16, 0.16], '#1a1a1a');
            pen.part(f, 'box', [0.32, 2.45, 1.3], [0.06, 0.16, 0.16], '#1a1a1a');
            pen.part(f, 'box', [-0.3, 0.6, 0], [0.3, 1.2, 0.4], '#5a7a3a', { rx: Math.sin(c.hop) * 0.6 });
            pen.part(f, 'box', [0.3, 0.6, 0], [0.3, 1.2, 0.4], '#5a7a3a', { rx: -Math.sin(c.hop) * 0.6 });
          });
        }
      };
    });

    /* Blue morpho butterflies over the flowers, flickering blue and brown
       as their wings open and close. */
    Rigs.register('islarex_butterflies', function (spec) {
      var n = spec.n || 4, R = spec.r || 8, seed = spec.seed || 0;
      return {
        radius: R + 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var a = t * (0.5 + hash(i + seed) * 0.4) + i * 2.1 + seed;
            var p = [spec.p[0] + Math.sin(a) * R * (0.5 + 0.5 * Math.sin(a * 0.7)), spec.p[1] + 1 + Math.sin(t * 2.3 + i) * 1.2,
                     spec.p[2] + Math.cos(a * 1.3) * R * 0.7];
            var f = frame(p, a, 1), w = Math.sin(t * 18 + i * 3) * 0.9;
            var open = Math.cos(w) > 0.3;
            [-1, 1].forEach(function (e) {
              pen.part(child(f, [e * 0.04, 0, 0], 0, 0, -e * w), 'box', [e * 0.3, 0, 0], [0.6, 0.04, 0.55], open ? '#3a8aff' : '#6a4a2a', { a: 0.95 });
            });
            pen.part(f, 'box', [0, 0, 0], [0.08, 0.08, 0.45], '#1a1a1a');
          }
        }
      };
    });

    /* A puddle in one of the Rex's footprints: rain rings now and then --
       and while the Rex is out, rings that come in thumps, one, two, as if
       something heavy were walking. */
    Rigs.register('islarex_ripples', function (spec, ctx) {
      var R = spec.r || 1.4, seed = spec.seed || 0;
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'cyl', [0, 0, 0], [R * 2.4, 0.04, R * 2.4], '#4a7a8a', { a: 0.7 });
          var tw = ctx && ctx.twist ? ctx.twist() : null;
          var rex = tw && tw.on && tw.kind === 'rex';
          var period = rex ? 0.9 : 3.1;
          for (var k = 0; k < 3; k++) {
            var u = ((t + seed + k * period / 3) % period) / period;
            var rr = R * 2.2 * u;
            pen.part(f, 'torus', [0, 0.05, 0], [rr, 0.14, rr], '#d8f0f8', { a: (1 - u) * (rex ? 0.9 : 0.4) });
          }
        }
      };
    });

    /* Giant fern clumps (``points``): seven fronds each, arching out and
       swaying, bending away from anybody who pushes through them. */
    Rigs.register('islarex_ferns', function (spec, ctx) {
      var pts = spec.points || [spec.p], seed = spec.seed || 0, push = pts.map(function () { return 0; });
      var cx = 0, cz = 0;
      pts.forEach(function (q) { cx += q[0]; cz += q[2]; });
      cx /= pts.length; cz /= pts.length;
      return {
        radius: 90,
        at: [cx, spec.p[1], cz],
        update: function (dt) {
          var ps = players(ctx);
          pts.forEach(function (q, i) {
            var hit = ps.some(function (pl) { return Math.hypot(pl.pos[0] - q[0], pl.pos[2] - q[2]) < 5; });
            push[i] = Rigs.approach(push[i], hit ? 1 : 0, hit ? 8 : 2, dt);
          });
        },
        draw: function (pen, t) {
          pts.forEach(function (q, i) {
            if (pen.away(q) > 150) return;
            for (var k = 0; k < 7; k++) {
              var a = k * TAU / 7 + i + seed;
              var sway = Math.sin(t * 1.1 + k + i * 2) * 0.08 - push[i] * 0.5;
              var fr = child(frame(q, a, 1), [0, 0.2, 0], -1.1 + sway, 0, 0);
              var prev = fr;
              for (var s = 0; s < 3; s++) {
                pen.part(prev, 'box', [0, 1.3, 0], [1.4 - s * 0.35, 2.6, 0.12], s % 2 ? '#3f8a30' : '#4aa03a');
                prev = child(prev, [0, 2.6, 0], 0.45 + push[i] * 0.2, 0, 0);
              }
            }
          });
        }
      };
    });

    /* Steam puffing out of a crack in the rock. */
    Rigs.register('islarex_steam', function (spec) {
      var H = spec.h || 8, seed = spec.seed || 0, rate = spec.rate || 0.5;
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0, 1);
          for (var k = 0; k < 6; k++) {
            var u = (t * rate * 0.5 + k / 6 + seed) % 1;
            var s = 1.0 + u * 3.6;
            pen.part(f, 'sph', [Math.sin(k * 2.7 + t * 0.3) * u * 1.6, u * H, Math.cos(k * 1.9) * u * 1.2], [s, s * 0.8, s], '#f2f6f4', { a: 0.4 * (1 - u) });
          }
        }
      };
    });

    /* Giant dragonflies over the river: darting, hovering, darting again,
       their wings a blur. */
    Rigs.register('islarex_dragonflies', function (spec) {
      var n = spec.n || 3, R = spec.r || 10, seed = spec.seed || 0;
      return {
        radius: R + 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var slot = Math.floor(t * 0.7 + i * 0.37 + seed), u = (t * 0.7 + i * 0.37 + seed) - slot;
            var a0 = hash(slot * 3 + i) * TAU, a1 = hash(slot * 3 + 3 + i) * TAU;
            var r0 = hash(slot + i * 9) * R, r1 = hash(slot + 1 + i * 9) * R;
            var k = u < 0.35 ? u / 0.35 : 1, e = k * k * (3 - 2 * k);
            var p0 = [spec.p[0] + Math.cos(a0) * r0, spec.p[2] + Math.sin(a0) * r0];
            var p1 = [spec.p[0] + Math.cos(a1) * r1, spec.p[2] + Math.sin(a1) * r1];
            var p = [lerp(p0[0], p1[0], e), spec.p[1] + Math.sin(t * 3 + i) * 0.4, lerp(p0[1], p1[1], e)];
            var f = frame(p, Math.atan2(p1[0] - p0[0], p1[1] - p0[1]), 1);
            pen.part(f, 'box', [0, 0, 0], [0.3, 0.3, 2.4], i % 2 ? '#2ac8a8' : '#3a8ae8', { m: 'neon' });
            pen.part(f, 'box', [0, 0.05, 0.9], [0.45, 0.4, 0.5], '#1a4a3a');
            var blur = 0.35 + 0.2 * Math.sin(t * 60 + i);
            pen.part(f, 'box', [0, 0.15, 0.4], [3.2, 0.03, 0.5], '#e8fcff', { a: blur });
            pen.part(f, 'box', [0, 0.15, -0.1], [2.8, 0.03, 0.45], '#e8fcff', { a: blur });
          }
        }
      };
    });

    /* A cracked egg in the nest: every so often the top of its shell lifts,
       a baby Rex pokes its head out, looks round, squeaks, and ducks back. */
    Rigs.register('islarex_hatch', function (spec, ctx) {
      var seed = spec.seed || 0, said = -1;
      return {
        radius: 40,
        update: function (dt, t) {
          var slot = Math.floor((t + seed * 5) / 22), u = (t + seed * 5) - slot * 22;
          if (u > 2.0 && u < 2.3 && said !== slot) {
            said = slot;
            if (near(ctx, spec.p, 50) && ctx.sound) ctx.sound('islarex_squeak', spec.p, 0.8);
          }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, seed, 1);
          var u = (t + seed * 5) % 22;
          var lift = u < 1 ? u : (u < 6 ? 1 : (u < 7 ? 7 - u : 0));
          pen.part(f, 'sph', [0, 1.5, 0], [2.6, 3.0, 2.6], '#e4e6c4');
          pen.part(f, 'sph', [0.7, 1.9, 1.0], [0.6, 0.6, 0.3], '#7a9a5a');
          for (var c = 0; c < 4; c++) pen.part(f, 'box', [-0.8 + c * 0.5, 2.7 - (c % 2) * 0.3, 1.25], [0.5, 0.08, 0.08], '#5a5a48', { rz: c % 2 ? 0.6 : -0.6 });
          var cap = child(f, [0, 2.9 + lift * 1.4, 0], lift * 0.5, 0, lift * 0.3);
          pen.part(cap, 'sph', [0, 0.2, 0], [2.0, 1.2, 2.0], '#e4e6c4');
          if (lift > 0.1) {
            var look = Math.sin(t * 2.4) * 0.8;
            var hf = child(f, [0, 2.6 + lift * 0.6, 0], 0, look, 0, 0.9);
            pen.part(hf, 'box', [0, 0.3, 0.2], [1.1, 1.0, 1.4], '#6a9a4a');
            pen.part(hf, 'box', [0, -0.05, 0.6], [0.9, 0.3, 1.0], '#5a8a3a', { rx: u > 2 && u < 2.6 ? 0.5 : 0.1 });
            pen.part(hf, 'box', [-0.56, 0.5, 0.5], [0.06, 0.3, 0.3], '#1a1a1a');
            pen.part(hf, 'box', [0.56, 0.5, 0.5], [0.06, 0.3, 0.3], '#1a1a1a');
          }
        }
      };
    });

    /* The cage door, hanging by its top hinge, swinging and creaking. */
    Rigs.register('islarex_cage', function (spec, ctx) {
      var H = spec.h || 8, seed = spec.seed || 0, last = -1;
      return {
        radius: 50,
        update: function (dt, t) {
          var slot = Math.floor(t / 5 + seed);
          if (slot !== last && hash(slot) < 0.5) {
            last = slot;
            if (near(ctx, spec.p, 30) && ctx.sound) ctx.sound('islarex_creak', spec.p, 0.6);
          }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var swing = Math.sin(t * 0.9 + seed) * 0.35 + 0.5;
          var f = child(frame([spec.p[0], spec.p[1] + H, spec.p[2]], 0, 1), [0, 0, 0], swing, 0, 0.35);
          for (var k = 0; k < 4; k++) pen.part(f, 'box', [-0.4 + k * 1.0, -H * 0.42, 0], [0.24, H * 0.84, 0.24], '#3a3a40', { m: 'metal' });
          pen.part(f, 'box', [1.1, -0.3, 0], [3.4, 0.3, 0.3], '#3a3a40', { m: 'metal' });
          pen.part(f, 'box', [1.1, -H * 0.8, 0], [3.4, 0.3, 0.3], '#3a3a40', { m: 'metal' });
        }
      };
    });

    /* Leaves, petals and a lily pad or two drifting down the river along
       ``path``, turning slowly as they go. */
    Rigs.register('islarex_leaves', function (spec) {
      var path = spec.path || [spec.p], n = spec.n || 8, lens = [], total = 0;
      for (var i = 0; i < path.length - 1; i++) {
        var l = Math.hypot(path[i + 1][0] - path[i][0], path[i + 1][2] - path[i][2]);
        lens.push(l); total += l;
      }
      function at(d) {
        for (var k = 0; k < lens.length; k++) {
          if (d <= lens[k]) {
            var f = d / (lens[k] || 1), a = path[k], b = path[k + 1];
            return [lerp(a[0], b[0], f), lerp(a[1], b[1], f), lerp(a[2], b[2], f)];
          }
          d -= lens[k];
        }
        return path[path.length - 1];
      }
      return {
        radius: 260,
        at: path[Math.floor(path.length / 2)],
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var d = ((t * 2.2 + i * total / n) % total);
            var p = at(d);
            if (pen.away(p) > 120) continue;
            var f = frame([p[0] + Math.sin(t * 0.7 + i) * 1.5, p[1] + Math.sin(t * 1.8 + i) * 0.05, p[2]], t * 0.4 + i, 1);
            if (i % 3 === 0) {
              pen.part(f, 'cyl', [0, 0, 0], [2.2, 0.06, 2.2], '#4a9a3a');
              pen.part(f, 'sph', [0.4, 0.2, 0.2], [0.6, 0.4, 0.6], '#f4f0a0');
            } else {
              pen.part(f, 'box', [0, 0, 0], [0.9, 0.05, 1.6], i % 3 === 1 ? '#6ab04a' : '#e85aa8');
            }
          }
        }
      };
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('islarex_screech', function (vol) {
      this.tone({ type: 'sawtooth', freq: 1400, freqEnd: 900, dur: 0.35, gain: 0.04 * vol });
      this.later(220, function () { this.tone({ type: 'sawtooth', freq: 1300, freqEnd: 760, dur: 0.4, gain: 0.035 * vol }); });
    });
    GA.register('islarex_chirp', function (vol) {
      [0, 90, 170].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'square', freq: 1600 + i * 200, freqEnd: 1200, dur: 0.07, gain: 0.03 * vol }); });
      }, this);
    });
    GA.register('islarex_squeak', function (vol) {
      this.tone({ type: 'triangle', freq: 1100, freqEnd: 1700, dur: 0.18, gain: 0.07 * vol });
      this.later(240, function () { this.tone({ type: 'triangle', freq: 1300, freqEnd: 1900, dur: 0.2, gain: 0.06 * vol }); });
    });
    GA.register('islarex_creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 180, freqEnd: 240, dur: 0.6, gain: 0.03 * vol });
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 1300, dur: 0.6, gain: 0.05 * vol });
    });
    GA.register('islarex_thump', function (vol) {
      this.tone({ type: 'sine', freq: 48, freqEnd: 28, dur: 0.45, gain: 0.55 * vol });
      this.noise({ filter: 'lowpass', freq: 160, dur: 0.35, gain: 0.3 * vol });
    });
  }

  // ======================================================== arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, outCubic = K.outCubic, outBack = K.outBack, dot = K.dot, additive = K.additive;
    var roundRect = K.roundRect, between = K.between, wobble = K.wobble;
    var PB = global.PBIntro || {};

    /* The Rex side on, facing right; (x, y) is the back of its head.  Its
       jaws open by ``jaw`` (0..1). */
    var drawRexSide = function (ctx, x, y, s, jaw, t) {
      ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
      var back = '#4e6e34', flank = '#5f8240', stripe = '#3a5226', belly = '#c9b98a';
      // the far leg, the tail and the body
      ctx.fillStyle = '#3e5a2a';
      roundRect(ctx, -120, 140, 64, 150, 24); ctx.fill();
      roundRect(ctx, -134, 282, 96, 28, 10); ctx.fill();
      ctx.fillStyle = back;
      ctx.beginPath(); ctx.moveTo(-160, 10); ctx.quadraticCurveTo(-330, -20 + Math.sin(t * 2) * 14, -560, 20 + Math.sin(t * 2 + 1) * 30);
      ctx.quadraticCurveTo(-330, 60, -170, 120); ctx.closePath(); ctx.fill();
      ctx.save(); ctx.translate(-110, 60); ctx.rotate(-0.22);
      ctx.fillStyle = flank; ctx.beginPath(); ctx.ellipse(0, 0, 160, 88, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = belly; ctx.beginPath(); ctx.ellipse(20, 50, 120, 36, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = stripe;
      for (var k = 0; k < 6; k++) { ctx.beginPath(); ctx.ellipse(-110 + k * 42, -70 + Math.abs(k - 2.5) * 6, 9, 22, 0.2, 0, Math.PI * 2); ctx.fill(); }
      ctx.restore();
      // the near thigh and leg
      ctx.fillStyle = flank; ctx.beginPath(); ctx.ellipse(-150, 120, 62, 90, -0.2, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = back; roundRect(ctx, -176, 170, 56, 130, 20); ctx.fill();
      ctx.fillStyle = stripe; roundRect(ctx, -196, 286, 104, 30, 10); ctx.fill();
      ctx.fillStyle = '#f4efe0';
      for (var c = 0; c < 3; c++) { ctx.beginPath(); ctx.moveTo(-100 + c * 0, 290 + c * 8); ctx.lineTo(-80, 296 + c * 8); ctx.lineTo(-100, 302 + c * 8); ctx.fill(); }
      // the little arm, pawing
      ctx.fillStyle = flank; ctx.save(); ctx.translate(-10, 110); ctx.rotate(0.5 + Math.sin(t * 6) * 0.25);
      ctx.fillRect(-9, 0, 18, 46); ctx.fillStyle = '#f4efe0'; ctx.fillRect(-9, 44, 6, 10); ctx.fillRect(3, 44, 6, 10); ctx.restore();
      // the neck up to the head
      ctx.fillStyle = flank;
      ctx.beginPath(); ctx.moveTo(-70, -10); ctx.quadraticCurveTo(-10, -70, 40, -60); ctx.lineTo(90, 20); ctx.quadraticCurveTo(10, 60, -40, 90); ctx.closePath(); ctx.fill();
      // the head: skull and snout, eye and brow, the upper teeth
      ctx.save(); ctx.translate(30, -40); ctx.rotate(-0.12 - jaw * 0.28);
      ctx.fillStyle = back; roundRect(ctx, -30, -70, 270, 92, 30); ctx.fill();
      ctx.fillStyle = stripe; roundRect(ctx, 0, -72, 150, 16, 8); ctx.fill();
      ctx.fillStyle = '#2e3e1e'; ctx.fillRect(30, -58, 46, 12);
      ctx.fillStyle = '#ffd23a'; ctx.fillRect(40, -46, 24, 14);
      ctx.fillStyle = '#1a1a1a'; ctx.fillRect(52, -44, 8, 11);
      ctx.fillStyle = '#2e3e1e'; ctx.fillRect(216, -50, 10, 8);
      ctx.fillStyle = '#f4efe0';
      for (var tt = 0; tt < 8; tt++) { ctx.beginPath(); ctx.moveTo(70 + tt * 21, 20); ctx.lineTo(80 + tt * 21, 40 - (tt % 2) * 6); ctx.lineTo(90 + tt * 21, 20); ctx.fill(); }
      ctx.restore();
      // the lower jaw on its hinge, the red of the mouth
      ctx.save(); ctx.translate(40, 0); ctx.rotate(0.12 + jaw * 0.6);
      ctx.fillStyle = '#a8343a'; roundRect(ctx, 10, -14, 200, 30, 12); ctx.fill();
      ctx.fillStyle = flank; roundRect(ctx, 0, 6, 220, 46, 18); ctx.fill();
      ctx.fillStyle = '#f4efe0';
      for (var lt = 0; lt < 7; lt++) { ctx.beginPath(); ctx.moveTo(60 + lt * 22, 8); ctx.lineTo(70 + lt * 22, -10 + (lt % 2) * 5); ctx.lineTo(80 + lt * 22, 8); ctx.fill(); }
      ctx.restore();
      ctx.restore();
    };
    var fernSil = function (ctx, x, y, s, t, colour) {
      ctx.fillStyle = colour;
      for (var k = 0; k < 7; k++) {
        var a = -Math.PI / 2 + (k - 3) * 0.42 + Math.sin(t * 1.3 + k) * 0.05;
        ctx.save(); ctx.translate(x, y); ctx.rotate(a);
        ctx.beginPath(); ctx.moveTo(0, -4 * s); ctx.quadraticCurveTo(70 * s, -26 * s, 130 * s, 10 * s); ctx.quadraticCurveTo(70 * s, -2 * s, 0, 4 * s); ctx.fill();
        ctx.restore();
      }
    };

    Intro.register('pb_islarex', {
      name: 'Isla Rex',
      tagline: 'Haul the gold past the T-Rex. It hunts whoever carries it.',
      accent: '#9ad04a',
      cues: [[0.3, 'islarex_screech', 0.6], [1.0, 'islarex_thump', 0.9], [1.7, 'islarex_thump', 1.0],
             [2.4, 'islarex_thump', 1.0], [3.0, 'pb_twist_rex', 1.0], [3.5, 'pb_rush', 0.6], [4.4, 'pb_rex_roar', 0.6]],
      shakes: [[1.0, 3, 0.2], [1.7, 4, 0.22], [2.4, 6, 0.25], [3.0, 10, 0.8]],
      tagY: 640, tagAt: 3.9,
      setup: function (r) {
        var d = { ptero: [], spray: [], motes: [] };
        for (var i = 0; i < 3; i++) d.ptero.push([between(r, 0, 1), between(r, 80, 220), between(r, 0.6, 1.0)]);
        for (var s = 0; s < 40; s++) d.spray.push([between(r, -1, 1), between(r, 0.4, 1.2), r()]);
        for (var m = 0; m < 30; m++) d.motes.push([between(r, 0, VW), between(r, 300, 800), r()]);
        return d;
      },
      draw: function (ctx, t, d) {
        // steamy sky, the volcano and its smoke
        var sky = ctx.createLinearGradient(0, 0, 0, 600);
        sky.addColorStop(0, '#3a86c4'); sky.addColorStop(0.6, '#bcd8a8'); sky.addColorStop(1, '#e8efb4');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        ctx.fillStyle = '#5a6a6a';
        ctx.beginPath(); ctx.moveTo(1040, 420); ctx.lineTo(1240, 170); ctx.lineTo(1300, 170); ctx.lineTo(1520, 420); ctx.fill();
        for (var sm = 0; sm < 8; sm++) {
          var u = (t * 0.08 + sm / 8) % 1;
          dot(ctx, '#9a9a98', 1270 + u * 160, 160 - u * 150, 30 + u * 70, 0.35 * (1 - u));
        }
        // the sauropods' necks beyond the cliffs
        [[300, 0.0], [430, 1.3]].forEach(function (b2) {
          var sw = Math.sin(t * 0.6 + b2[1]) * 14;
          ctx.strokeStyle = '#6a7a68'; ctx.lineWidth = 34; ctx.lineCap = 'round';
          ctx.beginPath(); ctx.moveTo(b2[0], 420); ctx.quadraticCurveTo(b2[0] + 30, 260, b2[0] + 80 + sw, 200); ctx.stroke();
          ctx.fillStyle = '#728270'; roundRect(ctx, b2[0] + 70 + sw, 180, 70, 36, 14); ctx.fill();
        });
        // the pterosaurs
        d.ptero.forEach(function (p2, i) {
          var x = ((p2[0] + t * 0.07 * p2[2]) % 1.2) * VW - 80, y = p2[1] + Math.sin(t * 2 + i) * 10;
          var flap = Math.sin(t * 6 + i * 2) * 20;
          ctx.strokeStyle = '#5a3a2a'; ctx.lineWidth = 6;
          ctx.beginPath(); ctx.moveTo(x - 50, y - flap); ctx.lineTo(x, y); ctx.lineTo(x + 50, y - flap); ctx.stroke();
          ctx.fillStyle = '#5a3a2a'; ctx.beginPath(); ctx.moveTo(x - 6, y); ctx.lineTo(x + 30, y - 4); ctx.lineTo(x - 6, y + 6); ctx.fill();
        });
        // the black cliffs, moss on top, the cave and the falls in the middle
        ctx.fillStyle = '#3e3c3a'; ctx.fillRect(0, 300, VW, 330);
        ctx.fillStyle = '#4a4844';
        for (var c = 0; c < 9; c++) ctx.fillRect(c * 180, 290 + (c % 3) * 14, 170, 50);
        ctx.fillStyle = '#3f7a2e'; ctx.fillRect(0, 286, VW, 16);
        ctx.fillStyle = '#120e0c'; roundRect(ctx, 640, 380, 320, 260, 40); ctx.fill();
        ctx.fillStyle = '#f2ecda';
        for (var f = 0; f < 6; f++) { ctx.beginPath(); ctx.moveTo(660 + f * 52, 380); ctx.lineTo(684 + f * 52, 440 - (f % 2) * 20); ctx.lineTo(706 + f * 52, 380); ctx.fill(); }
        // the Rex bursting through the falls
        var burst = seg(t, 3.0, 3.5);
        if (t > 2.9) {
          var rx = 640 + outCubic(burst) * 190, ry = 430 - outCubic(burst) * 30;
          var jaw = t < 3.5 ? burst : 0.65 + 0.35 * Math.sin(t * 5);
          drawRexSide(ctx, rx, ry, 0.78, jaw, t);
        }
        // the falls: a curtain of white streaks (torn open by the Rex)
        for (var w = 0; w < 26; w++) {
          var x0 = 660 + w * 11.5, open = t > 3.0 && Math.abs(x0 - 800) < 120 * burst;
          if (open) continue;
          ctx.fillStyle = w % 2 ? 'rgba(220,240,248,0.85)' : 'rgba(190,225,236,0.8)';
          ctx.fillRect(x0, 300, 10, 340);
          var u2 = (t * 1.6 + hash(w) ) % 1;
          ctx.fillStyle = '#ffffff'; ctx.fillRect(x0 + 2, 300 + u2 * 320, 4, 30);
        }
        if (t > 3.0 && t < 4.4) {
          var k2 = seg(t, 3.0, 4.4);
          d.spray.forEach(function (sp) {
            dot(ctx, '#f4fbff', 800 + sp[0] * 260 * k2, 520 - sp[1] * 300 * k2 + k2 * k2 * 260, 10 + sp[2] * 14, 0.8 * (1 - k2));
          });
        }
        // the pool and the river, the jungle either side
        ctx.fillStyle = '#2a8a84'; ctx.fillRect(0, 630, VW, 60);
        if (PB.waves) PB.waves(ctx, 640, '#3a9a94', t, 4, 1.4, 0.8);
        ctx.fillStyle = '#2e5a2a'; ctx.fillRect(0, 690, VW, 210);
        if (PB.palm) { PB.palm(ctx, 120, 700, 330, -30, t, '#2a7a3a'); PB.palm(ctx, 1480, 700, 300, 40, t, '#2a7a3a'); }
        fernSil(ctx, 300, 720, 1.2, t, '#3f8a30');
        fernSil(ctx, 1320, 730, 1.3, t, '#3f8a30');
        // the footprint puddle in front: its rings jump with every thump
        var px = 520, py = 752;
        ctx.fillStyle = '#4a3a2a';
        ctx.beginPath(); ctx.ellipse(px, py, 150, 46, 0, 0, Math.PI * 2); ctx.fill();
        [-1, 0, 1].forEach(function (e) {
          ctx.beginPath(); ctx.ellipse(px + e * 110, py - 50 + Math.abs(e) * 14, 40, 22, e * 0.5, 0, Math.PI * 2); ctx.fill();
        });
        ctx.fillStyle = '#5a8a9a'; ctx.beginPath(); ctx.ellipse(px, py, 126, 36, 0, 0, Math.PI * 2); ctx.fill();
        [1.0, 1.7, 2.4].forEach(function (th) {
          var k3 = seg(t, th, th + 0.9);
          if (k3 <= 0 || k3 >= 1) return;
          ctx.strokeStyle = 'rgba(230,248,255,' + (1 - k3).toFixed(2) + ')'; ctx.lineWidth = 3;
          for (var rr = 0; rr < 3; rr++) {
            var R = (k3 * 120 - rr * 28);
            if (R <= 0) continue;
            ctx.beginPath(); ctx.ellipse(px, py, R, R * 0.29, 0, 0, Math.PI * 2); ctx.stroke();
          }
        });
        // a Corsair with a chest: stops at the thumps, looks back -- and runs
        if (PB.pirate) {
          var walk = seg(t, 0.0, 2.6), run = seg(t, 3.2, 5.0);
          var x = 1260 - walk * 260 - run * 900;
          var pose = 0, face = -1;
          if (t > 1.0 && t < 3.2) { face = 1; }
          PB.pirate(ctx, x, 780, 1.1, t * (t > 3.2 ? 1.8 : 1), 0, pose, face);
          ctx.fillStyle = '#7a4a26'; ctx.fillRect(x - 58 * face - 22, 664, 44, 30);
          ctx.fillStyle = '#e8b830'; ctx.fillRect(x - 58 * face - 22, 676, 44, 4);
        }
        // sunlit motes in the steam
        additive(ctx, function () {
          d.motes.forEach(function (m) { dot(ctx, '#fff6c8', m[0] + Math.sin(t + m[2] * 6) * 20, m[1] - t * 10 * m[2], 3, 0.5); });
        });
      },
      title: function (ctx, t, d, run) {
        // a slab of carved stone slams down with a row of fangs top and bottom
        var at = 3.3;
        if (t < at) return;
        var k = outBack(seg(t, at, at + 0.4), 1.5);
        ctx.save();
        ctx.translate(800, 236 - (1 - Math.min(1, seg(t, at, at + 0.25))) * 260);
        ctx.rotate(wobble(t, at + 0.4, 0.03, 9, 5));
        ctx.scale(0.86 + 0.14 * k, 0.86 + 0.14 * k);
        ctx.fillStyle = 'rgba(0,0,0,0.35)'; roundRect(ctx, -430, -66, 880, 160, 18); ctx.fill();
        var g = ctx.createLinearGradient(0, -90, 0, 90);
        g.addColorStop(0, '#b0a68e'); g.addColorStop(1, '#7a705a');
        ctx.fillStyle = g; roundRect(ctx, -440, -80, 880, 160, 16); ctx.fill();
        ctx.strokeStyle = '#5a5040'; ctx.lineWidth = 6; roundRect(ctx, -424, -64, 848, 128, 10); ctx.stroke();
        ctx.fillStyle = '#f2ecda';
        for (var f = 0; f < 12; f++) {
          var fx = -400 + f * 72;
          ctx.beginPath(); ctx.moveTo(fx, -80); ctx.lineTo(fx + 18, -40 - (f % 2) * 12); ctx.lineTo(fx + 36, -80); ctx.fill();
          ctx.beginPath(); ctx.moveTo(fx + 30, 80); ctx.lineTo(fx + 48, 44 + (f % 2) * 10); ctx.lineTo(fx + 66, 80); ctx.fill();
        }
        ctx.globalAlpha = run.alpha;
        ctx.font = 'bold 22px ' + HEAVY; ctx.textAlign = 'center'; ctx.fillStyle = '#3a2a1a';
        ctx.fillText('PLUNDER BAY', 0, -92);
        if (PB.titleText) PB.titleText(ctx, (run.info.name || 'Isla Rex').toUpperCase(), 0, 6, 700, 96, '#e8f0c0', '#2e4a1e', 10);
        ctx.restore();
        // dust off the slam
        var dust = seg(t, at + 0.2, at + 1.4);
        if (dust > 0 && dust < 1) {
          for (var i = 0; i < 14; i++) dot(ctx, '#d8ccb0', 800 + (i - 7) * 70 * (0.5 + dust), 326 + Math.sin(i) * 10 - dust * 30, 30 * (1 - dust) + 10, 0.4 * (1 - dust));
        }
      }
    });
  }

  // ======================================================== the picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var CHEST = { data: { parts: [
      { t: 'box', p: [-0.75, -0.25, 0.75], s: [1.9, 1.1, 1.3], c: '#7a4a26' },
      { t: 'box', p: [-0.75, 0.48, 0.75], s: [1.96, 0.42, 1.36], c: '#8a5a2e' },
      { t: 'box', p: [-1.35, 0.1, 0.75], s: [0.16, 1.5, 1.4], c: '#e8b830', m: 'metal' },
      { t: 'box', p: [-0.15, 0.1, 0.75], s: [0.16, 1.5, 1.4], c: '#e8b830', m: 'metal' }] } };
    var CUTLASS = { data: { parts: [
      { t: 'box', p: [0, 0.04, 1.2], s: [0.12, 0.42, 2.0], c: '#dfe4ea', m: 'metal' },
      { t: 'sph', p: [0, -0.08, 0.12], s: [0.56, 0.5, 0.4], c: '#e8b830', m: 'metal' },
      { t: 'cyl', p: [0, 0, -0.3], s: [0.18, 0.6, 0.18], c: '#4a2a18', r: [Math.PI / 2, 0, 0] }] } };
    var bandana = function (colour) {
      return [{ t: 'sph', p: [0, 5.55, 0], s: [2.3, 1.1, 2.3], c: colour },
              { t: 'box', p: [0, 5.3, -1.2], s: [0.5, 0.5, 0.4], c: colour }];
    };
    var PISTOL = { data: { parts: [
      { t: 'cyl', p: [0, 0.12, 0.78], s: [0.18, 1.5, 0.18], c: '#4a4e56', m: 'metal', r: [Math.PI / 2, 0, 0] },
      { t: 'box', p: [0, 0.04, 0.22], s: [0.2, 0.24, 0.9], c: '#6a3a1e' },
      { t: 'box', p: [0, -0.28, -0.3], s: [0.2, 0.62, 0.32], c: '#6a3a1e', r: [-0.5, 0, 0] }] } };
    /* the Rex mid-stride at (x, z) facing yaw, jaws wide */
    var rexModel = function (k, x, z, yaw, s) {
      var c = Math.cos(yaw), sn = Math.sin(yaw);
      function P(dx, dy, dz) { return [x + (dx * c + dz * sn) * s, dy * s, z + (-dx * sn + dz * c) * s]; }
      function B(dx, dy, dz, sx, sy, sz, col, rx, o) {
        var opts = { r: [rx || 0, yaw, 0] };
        if (o) for (var key in o) opts[key] = o[key];
        k.box(P(dx, dy, dz), [sx * s, sy * s, sz * s], col, opts);
      }
      var G = '#5f8240', D = '#4e6e34', S = '#3a5226';
      B(-2.5, 4.6, -1.2, 2.6, 5, 3.4, G, 0.45); B(2.5, 4.6, 1.0, 2.6, 5, 3.4, G, -0.4);
      B(-2.5, 1.6, -3.0, 1.7, 3.6, 1.9, D, 0.9); B(2.5, 1.8, 2.8, 1.7, 3.8, 1.9, D, -0.2);
      B(-2.5, 0.5, -2.2, 2.6, 0.9, 4.2, D); B(2.5, 0.5, 4.2, 2.6, 0.9, 4.2, D);
      B(0, 10.6, 0.6, 6.2, 6, 10.4, G, -0.22);
      B(0, 8.2, 1.4, 5.4, 2.4, 8.6, '#c9b98a', -0.22);
      for (var st = 0; st < 4; st++) B(0, 13.8 - st * 0.5, -3 + st * 2.4, 6.3, 0.5, 0.7, S, -0.22);
      B(0, 14.0, 6.0, 4.4, 5.2, 4.4, G, -0.6);
      B(0, 17.6, 9.2, 4.8, 3.6, 6.8, D, -0.45);
      B(0, 18.6, 8.6, 3.6, 0.5, 4.0, S, -0.45);
      B(0, 14.0, 10.6, 3.8, 1.2, 6.2, G, 0.45);
      B(0, 15.4, 10.4, 3.2, 0.3, 5.2, '#a8343a', 0.1);
      B(-2.45, 18.4, 8.0, 0.2, 0.8, 1.0, '#ffd23a', -0.45, { m: 'neon' });
      B(2.45, 18.4, 8.0, 0.2, 0.8, 1.0, '#ffd23a', -0.45, { m: 'neon' });
      for (var tt = 0; tt < 4; tt++) {
        k.shape('cone', P(-1.6, 16.0 - tt * 0.3, 9.4 + tt * 1.1), [0.45 * s, 1.0 * s, 0.45 * s], '#f4efe0', { r: [Math.PI, 0, 0] });
        k.shape('cone', P(1.6, 16.0 - tt * 0.3, 9.4 + tt * 1.1), [0.45 * s, 1.0 * s, 0.45 * s], '#f4efe0', { r: [Math.PI, 0, 0] });
      }
      B(-2.9, 10.4, 5.0, 0.8, 2.2, 0.8, G, 0.8); B(2.9, 10.4, 5.0, 0.8, 2.2, 0.8, G, 0.8);
      for (var tl = 0; tl < 6; tl++) B(0.5 * tl, 10.6 - tl * 0.45, -6.8 - tl * 3.1, 4.6 - tl * 0.7, 4.2 - tl * 0.6, 3.4, tl % 2 ? D : G, 0, { r: [0, yaw + tl * 0.08, 0] });
    };
    Thumbs.registerWorld('pb_islarex', {
      sky: { top: '#3a86c4', horizon: '#e8efb4', sun: [0.5, 0.6, 0.4], clouds: 0.6, tint: '#fff2cc' },
      camera: [[34, 12, 36], [-2, 11, -22], 58],
      build: function (parts, k) {
        k.box([0, -0.5, -10], [240, 1, 180], '#4f9a3a');
        [[18, 10, 10, 8, 1.0], [-22, 22, 12, 9, 1.4], [30, -10, 8, 10, 0.9], [-40, -6, 14, 10, 1.2]].forEach(function (l) {
          k.box([l[0], l[4] / 2, l[1]], [l[2], l[4], l[3]], '#5aa642');
          k.box([l[0], l[4] + 0.4, l[1]], [l[2] * 0.6, 0.8, l[3] * 0.6], '#67b24c');
        });
        k.box([10, 0.05, 20], [5, 0.12, 40], '#c09060');
        // the river out of the pool, mud on its banks
        k.box([0, -0.2, -10], [14, 0.6, 70], '#2a8a84', { m: 'glass', a: 0.85 });
        k.box([0, -0.25, -42], [40, 0.6, 14], '#2a8a84', { m: 'glass', a: 0.85 });
        k.box([10, 0.04, -30], [6, 0.1, 40], '#6a4a30');
        // the cliffs: basalt, moss on top, vines down them, the cave's fangs
        for (var c = 0; c < 11; c++) {
          var h = 26 + (c * 7 % 5) * 2.4, cx = -80 + c * 16;
          if (Math.abs(cx) < 10) continue;
          k.box([cx, h / 2, -58], [16, h, 14], ['#4a4844', '#56524c', '#3e3c3a'][c % 3]);
          k.box([cx, h + 0.6, -59], [15, 1.2, 12], '#3f7a2e');
          for (var v = 0; v < 3; v++) k.box([cx - 5 + v * 5, h - 6 - (v % 2) * 3, -50.9], [0.6, 10 + (v % 2) * 5, 0.2], '#3f7a2e');
        }
        k.box([0, 24.5, -58], [20, 7, 14], '#4a4844');
        k.box([0, 10, -64], [20, 20, 2], '#120e0c');
        for (var f = 0; f < 5; f++) k.shape('cone', [-8 + f * 4, 18.5, -51.4], [1.8, 3 + (f % 2) * 1.2, 1.8], '#f2ecda', { r: [Math.PI, 0, 0] });
        for (var w = 0; w < 10; w++) k.box([-9 + w * 2, 14, -50.4], [1.7, 28, 0.3], w % 2 ? '#cfe8f2' : '#bfe0ec', { a: 0.72 });
        k.shape('cyl', [0, 0.2, -47], [22, 0.3, 8], '#f4fafc', { a: 0.75 });
        // a sauropod's neck over the cliffs, pterosaurs overhead
        for (var ns = 0; ns < 7; ns++) k.box([-34 + ns * 1.6, 30 + ns * 3.4, -72 + ns * 0.6], [4.4 - ns * 0.3, 4, 4.4 - ns * 0.3], ns % 2 ? '#6a7a68' : '#728270');
        k.box([-23, 54, -68], [2.6, 2.2, 4.4], '#728270');
        [[-18, 44, -36], [14, 50, -46], [30, 40, -30]].forEach(function (pt, i) {
          k.box([pt[0], pt[1], pt[2]], [0.9, 0.8, 2.6], '#a8603a');
          k.box([pt[0], pt[1] + 0.2, pt[2] + 1.8], [0.3, 0.3, 2.2], '#e8c070');
          k.box([pt[0] - 3, pt[1] + 0.6, pt[2]], [5, 0.12, 1.8], '#c8804a', { r: [0, 0, 0.25 + i * 0.1] });
          k.box([pt[0] + 3, pt[1] + 0.6, pt[2]], [5, 0.12, 1.8], '#c8804a', { r: [0, 0, -0.25 - i * 0.1] });
        });
        // the Rex out through the falls, the bite coming down on a Corsair
        rexModel(k, -2, -30, 1.15, 1.15);
        k.shape('torus', [16, 0.3, -14], [11, 0.8, 11], '#ff5a3a', { m: 'neon', a: 0.85 });
        // the Altar of Teeth on the left, the idol up on its crown
        [[16, 2], [12, 4], [8, 6]].forEach(function (tier, i) {
          k.box([-30, tier[1] - 1, -10], [tier[0] * 2, 2, tier[0] * 2], ['#9a907a', '#b0a68e', '#c2b89e'][i]);
        });
        k.box([-30, 7, -10], [4.2, 2, 4.2], '#6a6458');
        k.box([-30, 9.2, -10], [1.2, 2.4, 0.9], '#e8b830', { m: 'metal' });
        k.box([-30, 11, -10], [1.4, 1.2, 1.1], '#e8b830', { m: 'metal' });
        k.shape('cyl', [-30, 22, -10], [2.2, 24, 2.2], '#ffcf30', { m: 'neon', a: 0.22 });
        [[-36, -16], [-24, -16], [-36, -4], [-24, -4]].forEach(function (tq) { k.shape('cone', [tq[0], 9.5, tq[1]], [1.8, 6, 1.8], '#f2ecda'); });
        // the kapok and its lookout on the right
        k.shape('cyl', [44, 18, -30], [5, 36, 5], '#7a5a3a');
        k.box([44, 13.7, -30], [14, 0.6, 14], '#8a6a44');
        [[38, -36], [50, -36], [38, -24], [50, -24]].forEach(function (pp) { k.shape('cyl', [pp[0], 6.7, pp[1]], [1, 13.4, 1], '#6a4a2e'); });
        [[44, 36, -30, 18], [37, 33, -26, 12], [51, 34, -33, 12]].forEach(function (cp) { k.shape('sph', [cp[0], cp[1], cp[2]], [cp[3], cp[3] * 0.45, cp[3]], '#3a8a34'); });
        // palms, tree ferns, jungle, eggs
        [[24, -2, 12, 2], [-52, 14, 14, 3]].forEach(function (p3) {
          for (var s2 = 0; s2 < 4; s2++) k.shape('cyl', [p3[0] + p3[3] * s2 / 4, p3[2] * (s2 + 0.5) / 4, p3[1]], [1, p3[2] / 4 + 0.2, 1], s2 % 2 ? '#7a5a34' : '#6a4a2a');
          for (var lf = 0; lf < 6; lf++) {
            var a = lf * Math.PI / 3;
            k.box([p3[0] + p3[3] + Math.sin(a) * 2.6, p3[2], p3[1] + Math.cos(a) * 2.6], [0.6, 0.18, 5.4], '#2a8a3a', { r: [0.45, a, 0] });
          }
        });
        [[18, -26, 4], [-14, 6, 3.4], [30, 14, 3.8], [-46, -24, 5]].forEach(function (bsh) {
          k.shape('sph', [bsh[0], bsh[2] * 0.4, bsh[1]], [bsh[2], bsh[2] * 0.9, bsh[2]], '#2e7a2a');
          k.shape('sph', [bsh[0] + 1.2, bsh[2] * 0.3, bsh[1] - 1], [bsh[2] * 0.6, bsh[2] * 0.5, bsh[2] * 0.6], '#3a8a34');
        });
        [[-8, 24], [-5.6, 25.4], [-9.6, 26.2]].forEach(function (e) { k.shape('sph', [e[0], 1.6, e[1]], [2.4, 3.2, 2.4], '#e4e6c4'); });
        for (var fn = 0; fn < 12; fn++) {
          var fa = fn * 0.63;
          k.box([8 + Math.sin(fa * 3) * 28, 0.15, 10 + Math.cos(fa * 2) * 12], [3.4, 0.12, 1.0], '#4aa03a', { r: [0, fa, 0] });
        }
        // a Corsair running with a chest out of the ring, a Buccaneer firing at the Rex
        k.player(17, -12, 0.7, { anim: 'run', time: 0.3, holding: CHEST, wear: bandana('#c8302a'), face: 'face_angry' });
        k.player(-14, 6, 2.9, { anim: 'idle', time: 0.2, holding: PISTOL, wear: bandana('#2a6ab8'), pitch: -0.3 });
        k.player(2, 12, 2.6, { anim: 'run', time: 0.8, holding: CUTLASS, wear: bandana('#2a6ab8') });
      }
    });
  }
})(window);
