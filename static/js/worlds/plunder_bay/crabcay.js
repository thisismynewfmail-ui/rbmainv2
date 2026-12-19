/* Plunder Bay -- Crab Cay (app/game/maps/events/plunder_bay/crabcay.py).

   The island's own moving scenery, its arrival scene and its picture.  The
   crab tide itself is the twist's (static/js/worlds/plunder_bay_twists.js).

     crabcay_crabs      red crabs scuttling about a spot -- off when you come near,
                        and off south with the rest when the tide comes
     crabcay_hermits    hermit crabs dragging their shells along the beach, hiding in them
     crabcay_robber     a coconut crab climbing a palm (now and then with a doubloon)
     crabcay_boobies    red-footed boobies on the net frames, bobbing, flapping
     crabcay_frigates   frigatebirds wheeling high, throat pouches swelling red
     crabcay_lanterns   a string of shell lanterns sagging along the boardwalk
     crabcay_ranger     a crab ranger patrolling the road with his STOP sign --
                        frantic when the migration comes
     crabcay_sun        the sun going down over the bay, birds across it
     crabcay_turtle     a sea turtle surfacing in the bay
     crabcay_king       the Crab King's claws out from under his shell, and his
                        eyes on their stalks -- snapping when the tide is out
     crabcay_blowhole   spray bursting out of the limestone shelf
     crabcay_tidepool   anemones waving, a starfish, little fish darting
     crabcay_pot        the crabbers' pot on the boil
     crabcay_net        a fishing net hung up to dry, swaying, its floats bobbing */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child;
    var near = function (ctx, p, r) {
      var v = ctx && ctx.viewer ? ctx.viewer() : null;
      return v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[2] - p[2]) < r;
    };
    var players = function (ctx) { return ctx && ctx.players ? ctx.players() : []; };
    var tideOn = function (ctx) { var tw = ctx && ctx.twist ? ctx.twist() : null; return !!(tw && tw.on && tw.kind === 'crabs'); };
    /* Somebody: one of the map's mannequins, or nobody without them. */
    var FOLKS = { person: function (pen, f, o) { var M = global.Mannequin; return M && o ? M.draw(pen, f, o) : null; } };

    var crabBody = function (pen, f, t, k, colour, claws) {
      pen.part(f, 'box', [0, 0.45, 0], [1.4, 0.6, 1.1], colour);
      pen.part(f, 'box', [0, 0.78, 0], [1.0, 0.2, 0.8], '#e8482a');
      [-1, 1].forEach(function (e) {
        pen.part(child(f, [e * 0.8, 0.6, 0.6], -claws, 0, e * 0.3), 'box', [0, 0.25, 0.3], [0.5, 0.45, 0.7], '#ff5a2a');
        for (var l = 0; l < 3; l++) {
          pen.part(f, 'box', [e * 0.95, 0.22, -0.35 + l * 0.35], [0.75, 0.1, 0.12], '#b8281a', { rz: e * (0.5 + Math.sin(t * 18 + l + k) * 0.2) });
        }
      });
      pen.part(f, 'box', [-0.25, 0.95, 0.5], [0.12, 0.4, 0.12], '#1a1a1a');
      pen.part(f, 'box', [0.25, 0.95, 0.5], [0.12, 0.4, 0.12], '#1a1a1a');
    };

    /* Red crabs scuttling about a spot, sideways, claws up when anybody
       comes near -- and while the tide is out, off south at a run. */
    Rigs.register('crabcay_crabs', function (spec, ctx) {
      var n = spec.n || 6, R = spec.r || 8, seed = spec.seed || 0, crabs = [];
      for (var i = 0; i < n; i++) crabs.push({ x: (hash(seed + i) - 0.5) * 2 * R, z: (hash(seed + i * 3) - 0.5) * 2 * R, yaw: hash(i + seed) * TAU, scared: 0, run: 0 });
      return {
        radius: R + 40,
        blocks: true,
        update: function (dt, t) {
          var ps = players(ctx), tide = tideOn(ctx);
          crabs.forEach(function (c, i) {
            var wx = spec.p[0] + c.x, wz = spec.p[2] + c.z;
            var threat = null;
            ps.forEach(function (pl) { if (Math.hypot(pl.pos[0] - wx, pl.pos[2] - wz) < 7) threat = pl; });
            c.scared = threat ? 1 : Math.max(0, c.scared - dt);
            var vx = 0, vz = 0;
            if (tide) { vz = 5; vx = Math.sin(t + i) * 2; }
            else if (threat) { var dx = wx - threat.pos[0], dz = wz - threat.pos[2], dl = Math.hypot(dx, dz) || 1; vx = dx / dl * 8; vz = dz / dl * 8; }
            else if (Math.sin(t * 0.6 + i * 1.7 + seed) > 0.2) { vx = Math.cos(c.yaw) * 2.4; vz = -Math.sin(c.yaw) * 2.4; }
            c.x += vx * dt; c.z += vz * dt;
            if (Math.hypot(c.x, c.z) > R) {
              if (tide) { c.z = -R + hash(i + t) * 2; c.x = (hash(i * 3 + t) - 0.5) * R; }
              else { c.x *= 0.98; c.z *= 0.98; }
            }
            c.run = Math.hypot(vx, vz);
            if (Math.sin(t * 0.3 + i) > 0.95) c.yaw += dt * 2;
          });
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          crabs.forEach(function (c, i) {
            var f = frame([spec.p[0] + c.x, spec.p[1], spec.p[2] + c.z], c.yaw, 0.85);
            crabBody(pen, f, t, i, i % 3 ? '#d8301e' : '#c8281a', c.scared ? 0.9 : 0.2 + Math.sin(t * 3 + i) * 0.1);
          });
        }
      };
    });

    /* Hermit crabs dragging their borrowed shells along the beach; anybody
       near, and they are just shells. */
    Rigs.register('crabcay_hermits', function (spec, ctx) {
      var n = spec.n || 4, W = spec.w || 30, seed = spec.seed || 0;
      return {
        radius: W / 2 + 30,
        blocks: true,
        draw: function (pen, t) {
          if (!pen.near) return;
          var ps = players(ctx);
          for (var i = 0; i < n; i++) {
            var u = (t * (0.012 + hash(i + seed) * 0.01) + hash(i * 3 + seed)) % 2, k = u < 1 ? u : 2 - u;
            var x = spec.p[0] + (k - 0.5) * W, z = spec.p[2] + Math.sin(t * 0.1 + i) * 4;
            var hide = ps.some(function (pl) { return Math.hypot(pl.pos[0] - x, pl.pos[2] - z) < 6; });
            var f = frame([x, spec.p[1], z], u < 1 ? Math.PI / 2 : -Math.PI / 2, 1);
            var cols = ['#f4e8d0', '#f8c8b0', '#e8b0d0', '#d8d0f0'];
            for (var w = 0; w < 3; w++) pen.part(f, 'cyl', [0, 0.6 + w * 0.45, -0.3 - w * 0.25], [1.5 - w * 0.4, 0.5, 1.5 - w * 0.4], cols[(i + w) % 4], { rx: -0.5 });
            if (!hide) {
              pen.part(f, 'box', [0, 0.35, 0.65], [0.7, 0.4, 0.6], '#e06a3a');
              pen.part(f, 'box', [-0.3, 0.5, 1.0], [0.25, 0.25, 0.3], '#ff7a4a', { rx: Math.sin(t * 5 + i) * 0.3 });
              pen.part(f, 'box', [0.3, 0.6, 1.0], [0.35, 0.35, 0.35], '#ff7a4a');
              for (var l = -1; l <= 1; l += 2) pen.part(f, 'box', [l * 0.5, 0.2, 0.6], [0.6, 0.08, 0.1], '#c84a2a', { rz: l * (0.6 + Math.sin(t * 12 + i) * 0.2) });
            }
          }
        }
      };
    });

    /* A coconut crab -- a robber crab, blue and orange and as big as a
       dog -- climbing a palm's trunk to the crown and back down; once in a
       while what it brings down is a doubloon. */
    Rigs.register('crabcay_robber', function (spec) {
      var H = spec.h || 10, seed = spec.seed || 0;
      return {
        radius: 40,
        blocks: true,
        draw: function (pen, t) {
          if (!pen.near) return;
          var cyc = (t * 0.05 + hash(seed)) % 1, up = cyc < 0.5 ? cyc * 2 : 2 - cyc * 2;
          var y = spec.p[1] + 1.2 + up * (H - 2.5);
          var f = child(frame([spec.p[0] + 1.6, y, spec.p[2]], -Math.PI / 2, 0.9), [0, 0, 0], cyc < 0.5 ? -Math.PI / 2 : Math.PI / 2, 0, 0);
          pen.part(f, 'box', [0, 0, 0], [1.8, 0.9, 2.2], '#4a5ab8');
          pen.part(f, 'box', [0, 0.1, -1.4], [1.2, 0.8, 1.2], '#d87a3a');
          [-1, 1].forEach(function (e) {
            pen.part(f, 'box', [e * 1.1, 0, 1.4], [0.6, 0.6, 1.4], '#3a4aa8', { ry: e * 0.3 });
            for (var l = 0; l < 3; l++) pen.part(f, 'box', [e * 1.3, -0.2, -0.4 + l * 0.6], [1.2, 0.15, 0.2], '#3a4aa8', { rz: e * (0.4 + Math.sin(t * 10 + l) * 0.2) });
          });
          var gold = Math.floor(t / 20 + seed) % 4 === 0;
          pen.part(f, 'sph', [0, 0, 2.3], [1.2, 1.2, 1.2], gold ? '#ffd040' : '#6a4a2a', { m: gold ? 'metal' : '' });
        }
      };
    });

    /* Red-footed boobies perched in a row: white, blue bills, bright red
       feet; they bob and peer, and now and then one stretches its wings. */
    Rigs.register('crabcay_boobies', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 40,
        blocks: true,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 3; i++) {
            var f = frame([spec.p[0] + (i - 1) * 2.4, spec.p[1], spec.p[2]], Math.PI + Math.sin(t * 0.4 + i + seed) * 0.6, 0.8);
            var bob = Math.abs(Math.sin(t * 2 + i)) * 0.1;
            pen.part(f, 'box', [-0.3, 0.2, 0], [0.15, 0.4, 0.15], '#e8301e');
            pen.part(f, 'box', [0.3, 0.2, 0], [0.15, 0.4, 0.15], '#e8301e');
            pen.part(f, 'box', [0, 1.0 + bob, 0], [1.0, 1.2, 1.4], '#f4f4f0');
            pen.part(f, 'box', [0, 1.9 + bob, 0.4], [0.7, 0.7, 0.7], '#f4f4f0');
            pen.part(f, 'box', [0, 1.8 + bob, 1.0], [0.25, 0.25, 0.8], '#7ab8e8');
            var spread = Math.max(0, Math.sin(t * 0.5 + i * 2.1 + seed) * 3 - 2.2);
            [-1, 1].forEach(function (e) {
              pen.part(child(f, [e * 0.5, 1.4 + bob, 0], 0, 0, -e * spread * 1.2), 'box', [e * 0.9 * (0.4 + spread), 0, -0.1], [1.8 * (0.4 + spread), 0.1, 1.0], '#3a3a3a');
            });
          }
        }
      };
    });

    /* Frigatebirds wheeling high on long crooked wings, forked tails, the
       males' red throat pouches swelling and going down. */
    Rigs.register('crabcay_frigates', function (spec) {
      var n = spec.n || 3, R = spec.r || 30, seed = spec.seed || 0;
      return {
        radius: R + 80,
        blocks: true,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = t * 0.08 + i * TAU / n + seed;
            var p = [spec.p[0] + Math.cos(a) * R, spec.p[1] + Math.sin(t * 0.3 + i) * 6 + i * 4, spec.p[2] + Math.sin(a) * R];
            var f = child(frame(p, a + Math.PI, 1.2), [0, 0, 0], 0, 0, 0.3);
            pen.part(f, 'box', [0, 0, 0], [0.7, 0.6, 2.4], '#1a1a22');
            pen.part(f, 'box', [0, 0.1, 1.5], [0.4, 0.4, 0.9], '#1a1a22');
            pen.part(f, 'box', [0, 0, 2.2], [0.15, 0.15, 0.8], '#8a8a90');
            var pouch = 0.4 + Math.max(0, Math.sin(t * 0.4 + i * 2)) * 0.9;
            pen.part(f, 'sph', [0, -0.4, 1.3], [pouch, pouch, pouch], '#e8301e');
            [-1, 1].forEach(function (e) {
              var inner = child(f, [e * 0.3, 0.1, 0], 0, 0, -e * (0.25 + Math.sin(t * 1.2 + i) * 0.08));
              pen.part(inner, 'box', [e * 1.8, 0, 0.2], [3.6, 0.08, 1.0], '#22222a');
              pen.part(child(inner, [e * 3.6, 0, 0.2], 0, e * 0.4, e * 0.3), 'box', [e * 1.6, 0, -0.4], [3.4, 0.06, 0.7], '#22222a');
            });
            pen.part(f, 'box', [0.3, 0, -1.8], [0.12, 0.06, 1.6], '#1a1a22', { ry: 0.3 });
            pen.part(f, 'box', [-0.3, 0, -1.8], [0.12, 0.06, 1.6], '#1a1a22', { ry: -0.3 });
          }
        }
      };
    });

    /* Shell lanterns strung along the boardwalk, sagging, swaying, lit. */
    Rigs.register('crabcay_lanterns', function (spec) {
      var a = spec.p, b = spec.q || spec.p, n = spec.n || 8;
      return {
        radius: Math.hypot(b[0] - a[0], b[2] - a[2]) / 2 + 30,
        at: [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2],
        draw: function (pen, t) {
          var prev = a;
          for (var i = 1; i <= n; i++) {
            var u = i / n, sag = Math.sin(u * Math.PI) * 1.6;
            var p = [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - sag, lerp(a[2], b[2], u)];
            pen.rod(prev, p, 0.1, '#4a3a2a', null, 'box');
            prev = p;
            if (i < n) {
              var sw = Math.sin(t * 1.4 + i) * 0.12;
              var f = child(frame(p, 0, 1), [0, 0, 0], sw, 0, sw * 0.5);
              pen.part(f, 'box', [0, -0.6, 0], [0.06, 1.2, 0.06], '#4a3a2a');
              pen.part(f, 'sph', [0, -1.5, 0], [0.9, 1.1, 0.9], ['#ffd8a0', '#ffb8c8', '#ffe8b0'][i % 3], { m: 'neon', a: 0.9 });
              pen.part(f, 'cone', [0, -0.9, 0], [1.0, 0.5, 1.0], '#f4e8d0');
            }
          }
        }
      };
    });

    /* A crab ranger in his slouch hat and neckerchief, strolling the road
       with his STOP sign up on its stick (one of the map's mannequins:
       static/js/game/mannequin.js); when the migration comes he hurries to
       the middle of the road, stands in it facing them, the other hand up,
       and waves the sign for all he is worth. */
    var RANGER = { hat: 'akubra', hatColour: '#6a5a3a', band: '#3a4a2a',
                   kit: [{ k: 'neckerchief', c: '#3a6a3a' }, { k: 'satchel', c: '#5a4a2a' }] };
    Rigs.register('crabcay_ranger', function (spec, ctx) {
      var W = spec.w || 40, seed = spec.seed || 0, blew = -10;
      var x = null, yaw = Math.PI / 2, walked = 0, last = null;
      return {
        radius: W / 2 + 40,
        update: function (dt, t) {
          if (tideOn(ctx) && t - blew > 3 && near(ctx, spec.p, 70) && ctx.sound) { blew = t; ctx.sound('crabcay_whistle', spec.p, 0.6); }
        },
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M) return;
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1);
          last = t;
          var tide = tideOn(ctx);
          // his beat, up and down the road; or the middle of it, at a run
          var u = (t * 0.04 + seed) % 2, k = u < 1 ? u : 2 - u;
          var want = tide ? spec.p[0] : spec.p[0] + (k - 0.5) * W;
          if (x === null) x = want;
          var gap = want - x, go = Math.min(Math.abs(gap), (tide ? 6.5 : 2.6) * dt);
          if (Math.abs(gap) > 0.01) { x += gap > 0 ? go : -go; walked += go; }
          var moving = dt > 0 && go / dt > 0.3;
          var wantYaw = moving ? (gap > 0 ? Math.PI / 2 : -Math.PI / 2) : (tide ? Math.PI : yaw);
          var dy = wantYaw - yaw;
          while (dy > Math.PI) dy -= TAU;
          while (dy < -Math.PI) dy += TAU;
          yaw += dy * Math.min(1, dt * 7);
          var f = frame([x, spec.p[1], spec.p[2]], yaw, 1);
          var running = tide && moving;
          var o = M.merge(M.idle(t, seed + 2), RANGER, { t: t });
          if (moving) o = M.merge(o, running ? M.run(walked / 5.15 * TAU, 0.7) : M.walk(walked / 3.8 * TAU, 0.5));
          var wave = tide && !moving ? Math.sin(t * 9) : 0;
          // the sign up on its stick in his right hand; frantic, it goes side
          // to side, the other hand up to stop them
          o.ra = -2.75 + Math.abs(wave) * 0.15; o.rx = 0.12 + wave * 0.45;
          if (tide && !moving) { o.aimL = [1.0, 2.35, 1.75]; o.nod = 0.1; o.lean = -0.05; }
          var fr = FOLKS.person(pen, f, o);
          if (fr) {
            var arm = fr.arm.r;
            pen.part(arm, 'box', [0, -3.5, 0], [0.2, 3.2, 0.2], '#c8c0a8');
            pen.part(arm, 'box', [0, -5.4, 0], [1.4, 1.4, 0.13], '#d8301e');
            pen.part(arm, 'box', [0, -5.4, 0.08], [1.0, 0.3, 0.05], '#f4f0e8');
          }
        }
      };
    });

    /* The sun going down over the bay: a great orange disc on the
       horizon, its glow, a flight of birds across it now and then. */
    Rigs.register('crabcay_sun', function (spec) {
      var R = spec.r || 30;
      return {
        radius: 2000,
        draw: function (pen, t) {
          var f = frame(spec.p, Math.PI / 2, 1);
          pen.part(f, 'cyl', [0, 0, 0], [R * 2, 0.5, R * 2], '#ffb040', { m: 'neon', rx: Math.PI / 2, a: 0.95 });
          pen.part(f, 'cyl', [0, 0, -1], [R * 2.8, 0.4, R * 2.8], '#ff8a4a', { m: 'neon', rx: Math.PI / 2, a: 0.25 });
          pen.part(f, 'cyl', [0, 0, -2], [R * 4.2, 0.4, R * 4.2], '#ff9a6a', { m: 'neon', rx: Math.PI / 2, a: 0.1 });
          var fly = (t * 0.02) % 1;
          if (fly < 0.4) {
            for (var b = 0; b < 5; b++) {
              var u = fly / 0.4, wing = Math.sin(t * 8 + b) * 0.6;
              var p = [-R * 1.6 + u * R * 3.2 + b * 3, (b % 2) * 3 - 6, 4];
              pen.part(f, 'box', [p[0] - 1, p[1] + wing, p[2]], [2.2, 0.3, 0.3], '#2a1a2a', { rz: wing * 0.6 });
              pen.part(f, 'box', [p[0] + 1, p[1] + wing, p[2]], [2.2, 0.3, 0.3], '#2a1a2a', { rz: -wing * 0.6 });
            }
          }
        }
      };
    });

    /* A sea turtle swimming a slow loop in the bay, coming up for air. */
    Rigs.register('crabcay_turtle', function (spec) {
      var R = spec.r || 20, seed = spec.seed || 0;
      return {
        radius: R + 40,
        blocks: true,
        draw: function (pen, t) {
          var a = t * 0.05 + seed, up = Math.max(0, Math.sin(t * 0.3 + seed));
          var p = [spec.p[0] + Math.cos(a) * R, spec.p[1] - 1.4 + up * 1.3, spec.p[2] + Math.sin(a) * R];
          var f = frame(p, -a, 1.3);
          pen.part(f, 'box', [0, 0, 0], [3.0, 0.9, 3.6], '#5a7a3a');
          pen.part(f, 'box', [0, 0.45, 0], [2.4, 0.4, 2.8], '#7a9a4a');
          pen.part(f, 'box', [0, 0.1, 2.3], [0.9, 0.8, 1.2], '#8aa86a');
          var st = Math.sin(t * 2) * 0.5;
          [-1, 1].forEach(function (e) {
            pen.part(f, 'box', [e * 1.9, 0, 0.9], [1.6, 0.2, 0.8], '#8aa86a', { ry: e * (0.4 + st) });
            pen.part(f, 'box', [e * 1.4, 0, -1.6], [0.9, 0.2, 0.6], '#8aa86a', { ry: e * (0.3 - st * 0.5) });
          });
        }
      };
    });

    /* The Crab King: his great claws out from under the back of his shell,
       opening and closing slowly; his eyes up on their stalks, looking
       about.  When the tide is out, the claws snap. */
    Rigs.register('crabcay_king', function (spec, ctx) {
      var W = spec.w || 20, said = -1;
      return {
        radius: 80,
        update: function (dt, t) {
          if (!tideOn(ctx)) return;
          var slot = Math.floor(t / 1.6);
          if (slot !== said) { said = slot; if (near(ctx, spec.p, 60) && ctx.sound) ctx.sound('crabcay_snap', spec.p, 0.7); }
        },
        draw: function (pen, t) {
          var tide = tideOn(ctx);
          var f = frame(spec.p, 0, 1);
          [-1, 1].forEach(function (e) {
            var open = tide ? Math.max(0, Math.sin(t * 4 + e)) * 0.7 : 0.25 + Math.sin(t * 0.6 + e) * 0.2;
            var arm = child(f, [e * W * 0.32, 0.9, 0.4], 0, e * 0.3, 0);
            pen.part(arm, 'box', [0, 0, 1.4], [1.6, 1.4, 2.8], '#c8281a');
            var claw = child(arm, [0, 0.2, 3.0], 0, 0, 0);
            pen.part(claw, 'box', [0, 0.5, 1.6], [2.4, 1.2, 3.2], '#d8301e');
            pen.part(child(claw, [0, -0.2, 0.4], open, 0, 0), 'box', [0, -0.2, 1.4], [1.8, 0.7, 2.8], '#e8482a');
            pen.part(claw, 'box', [0, 1.2, 2.6], [1.4, 0.3, 1.4], '#ff6a3a');
          });
          for (var k = -1; k <= 1; k += 2) {
            var look = Math.sin(t * 0.7 + k) * 0.5;
            var stalk = child(f, [k * 1.6, 0.4, 0.2], 0.2, look, k * 0.1);
            pen.part(stalk, 'box', [0, 1.4, 0], [0.4, 2.8, 0.4], '#c8281a');
            pen.part(stalk, 'sph', [0, 3.0, 0], [1.0, 1.0, 1.0], '#1a1a1a');
            pen.part(stalk, 'sph', [0.2, 3.2, 0.35], [0.3, 0.3, 0.2], '#ffffff', { m: 'neon' });
          }
        }
      };
    });

    /* A blowhole in the limestone shelf: every so often the swell forces a
       column of spray up through it with a whoosh, and the mist drifts. */
    Rigs.register('crabcay_blowhole', function (spec, ctx) {
      var H = spec.h || 12, seed = spec.seed || 0, last = -1;
      var period = 6 + hash(seed) * 4;
      return {
        radius: H + 50,
        update: function (dt, t) {
          var slot = Math.floor((t + seed * 3) / period);
          if (slot !== last && (t + seed * 3) % period < 0.3) {
            last = slot;
            if (near(ctx, spec.p, 70) && ctx.sound) ctx.sound('crabcay_whoosh', spec.p, 0.8);
          }
        },
        draw: function (pen, t) {
          var u = ((t + seed * 3) % period) / 1.8;
          if (u > 1) return;
          var f = frame(spec.p, 0, 1), h = H * Math.sin(Math.min(1, u * 1.6) * Math.PI / 2) * (u < 0.7 ? 1 : (1 - u) / 0.3);
          for (var k = 0; k < 6; k++) {
            var g = (k + 0.5) / 6;
            pen.part(f, 'cyl', [Math.sin(t * 9 + k) * 0.2, h * g, 0], [1.6 - g * 0.6, h / 6 + 0.3, 1.6 - g * 0.6], k % 2 ? '#e8fcff' : '#bfe8f4', { a: 0.75 });
          }
          for (var j = 0; j < 8; j++) {
            var a = j * TAU / 8 + t;
            pen.part(f, 'sph', [Math.cos(a) * (1 + u * 4), h * 0.9 - u * 3, Math.sin(a) * (1 + u * 4)], [1.4, 1.2, 1.4], '#f4fcff', { a: 0.6 * (1 - u) });
          }
        }
      };
    });

    /* A tide pool's life: anemones waving their tentacles, a starfish, a
       little shoal of fish darting from one side to the other. */
    Rigs.register('crabcay_tidepool', function (spec) {
      var W = spec.w || 10, D = spec.d || 8, seed = spec.seed || 0;
      return {
        radius: W + 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 4; i++) {
            var f = frame([spec.p[0] + (hash(seed + i) - 0.5) * W * 0.8, spec.p[1], spec.p[2] + (hash(seed + i * 5) - 0.5) * D * 0.8], 0, 1);
            var col = ['#ff6a9a', '#7affc8', '#ffb04a', '#c87aff'][i % 4];
            pen.part(f, 'cyl', [0, 0.3, 0], [0.9, 0.6, 0.9], col);
            for (var k = 0; k < 6; k++) {
              var a = k * TAU / 6;
              pen.part(child(f, [Math.cos(a) * 0.35, 0.6, Math.sin(a) * 0.35], Math.cos(a) * (0.4 + Math.sin(t * 2 + k + i) * 0.25), 0, Math.sin(a) * (0.4 + Math.sin(t * 2 + k) * 0.25)), 'box', [0, 0.4, 0], [0.15, 0.8, 0.15], col);
            }
          }
          var sf = frame([spec.p[0] + W * 0.25, spec.p[1] + 0.05, spec.p[2] - D * 0.2], t * 0.05, 1);
          for (var s = 0; s < 5; s++) pen.part(sf, 'box', [Math.cos(s * TAU / 5) * 0.5, 0, Math.sin(s * TAU / 5) * 0.5], [1.0, 0.15, 0.35], '#ff7a3a', { ry: -s * TAU / 5 });
          var u = (t * 0.25 + seed) % 2, k2 = u < 1 ? u : 2 - u;
          for (var fsh = 0; fsh < 5; fsh++) {
            var p = [spec.p[0] + (k2 - 0.5) * W * 0.8 + fsh * 0.6, spec.p[1] + 0.5 + Math.sin(t * 3 + fsh) * 0.1, spec.p[2] + Math.sin(t + fsh) * D * 0.25];
            pen.part(frame(p, u < 1 ? Math.PI / 2 : -Math.PI / 2, 1), 'box', [0, 0, 0], [0.2, 0.25, 0.5], fsh % 2 ? '#ffd040' : '#40c8ff');
          }
        }
      };
    });

    /* The crabbers' pot on the boil: the water heaving, bubbles bursting,
       steam rolling off; a claw comes up out of it now and then. */
    Rigs.register('crabcay_pot', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'cyl', [0, Math.sin(t * 5) * 0.05, 0], [2.6, 0.1, 2.6], '#e8e0c0');
          for (var k = 0; k < 5; k++) {
            var u = (t * 1.4 + k / 5 + seed) % 1, a = k * 2.3 + seed;
            pen.part(f, 'sph', [Math.cos(a) * 0.8, 0.1 + u * 0.3, Math.sin(a) * 0.8], [0.3 + u * 0.3, 0.3 + u * 0.3, 0.3 + u * 0.3], '#fff8e8', { a: 1 - u });
          }
          for (var s = 0; s < 4; s++) {
            var v = (t * 0.3 + s / 4) % 1;
            pen.part(f, 'sph', [Math.sin(s * 1.7 + t * 0.4) * v, 0.5 + v * 6, Math.cos(s) * v * 0.6], [1 + v * 2.4, 0.8 + v * 1.6, 1 + v * 2.4], '#f4f4f0', { a: 0.35 * (1 - v) });
          }
          if ((t + seed * 7) % 14 < 1.2) pen.part(f, 'box', [0.5, 0.6, 0], [0.4, 1.0, 0.5], '#ff3a1a', { rz: Math.sin(t * 8) * 0.3 });
        }
      };
    });

    /* A fishing net hung up to dry between two posts, swaying in the
       evening breeze, its cork floats bobbing along the bottom. */
    Rigs.register('crabcay_net', function (spec) {
      var W = spec.w || 7, H = spec.h || 4, seed = spec.seed || 0;
      return {
        radius: W + 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0, 1), n = 6;
          for (var i = 0; i < n; i++) {
            var x = -W / 2 + (i + 0.5) * W / n, sway = Math.sin(t * 1.1 + i * 0.6 + seed) * 0.35;
            var sag = 0.5 + Math.sin((i + 0.5) / n * Math.PI) * 0.5;
            pen.part(child(f, [x, 0, 0], sway, 0, 0), 'box', [0, -H * sag / 2, 0], [W / n + 0.05, H * sag, 0.08], '#8a9a8a', { dec: 'netting', a: 0.95 });
            pen.part(child(f, [x, 0, 0], sway, 0, 0), 'sph', [0, -H * sag, 0], [0.5, 0.5, 0.5], '#ff8a2a');
          }
        }
      };
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('crabcay_whistle', function (vol) {
      [0, 160, 320].forEach(function (ms) {
        this.later(ms, function () { this.tone({ type: 'sine', freq: 2400, freqEnd: 2350, dur: 0.12, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('crabcay_whoosh', function (vol) {
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 1800, dur: 0.6, gain: 0.35 * vol });
      this.later(300, function () { this.noise({ filter: 'highpass', freq: 2000, freqEnd: 800, dur: 1.2, gain: 0.12 * vol }); });
    });
    GA.register('crabcay_snap', function (vol) {
      this.noise({ filter: 'highpass', freq: 2600, dur: 0.05, gain: 0.3 * vol });
      this.tone({ type: 'square', freq: 400, freqEnd: 220, dur: 0.08, gain: 0.05 * vol });
    });
  }

  // ======================================================== arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, outCubic = K.outCubic, outBack = K.outBack, dot = K.dot, additive = K.additive;
    var roundRect = K.roundRect, between = K.between, wobble = K.wobble;
    var PB = global.PBIntro || {};

    var crab2d = function (ctx, x, y, s, t, k) {
      ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
      ctx.fillStyle = k % 3 ? '#d8301e' : '#b8221a';
      ctx.beginPath(); ctx.ellipse(0, 0, 14, 9, 0, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#a81e12'; ctx.lineWidth = 2.5;
      for (var l = 0; l < 3; l++) {
        var wig = Math.sin(t * 20 + k + l) * 3;
        ctx.beginPath(); ctx.moveTo(-10, 2 + l * 2); ctx.lineTo(-20, 6 + l * 3 + wig); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(10, 2 + l * 2); ctx.lineTo(20, 6 + l * 3 - wig); ctx.stroke();
      }
      ctx.fillStyle = '#ff5a2a';
      var sn = Math.max(0, Math.sin(t * 7 + k)) * 4;
      ctx.beginPath(); ctx.ellipse(-14, -10 - sn, 6, 5, -0.5, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.ellipse(14, -10 - sn, 6, 5, 0.5, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#1a1a1a'; ctx.fillRect(-5, -12, 3, 5); ctx.fillRect(2, -12, 3, 5);
      ctx.restore();
    };

    Intro.register('pb_crabcay', {
      name: 'Crab Cay',
      tagline: 'Dig up the gold -- and get up off the ground when the crabs come down.',
      accent: '#ff6a3a',
      cues: [[0.3, 'pb_gull', 0.5], [0.9, 'pb_dig', 0.6], [1.8, 'pb_crab_click', 0.7], [2.3, 'pb_crab_click', 0.9],
             [2.6, 'pb_twist_crabs', 1.0], [3.3, 'pb_crab_snatch', 0.8], [4.0, 'pb_coins', 0.6]],
      shakes: [[2.6, 4, 0.6]],
      tagY: 650, tagAt: 3.9,
      setup: function (r) {
        var d = { crabs: [], coins: [], birds: [] };
        for (var i = 0; i < 160; i++) d.crabs.push([between(r, -0.05, 1.05), between(r, 0, 1), r(), Math.floor(r() * 100)]);
        for (var c = 0; c < 6; c++) d.coins.push([between(r, 0.2, 0.8), between(r, 0.3, 0.9), r()]);
        for (var b = 0; b < 6; b++) d.birds.push([between(r, 0, 1), between(r, 120, 260), r()]);
        return d;
      },
      draw: function (ctx, t, d) {
        // the golden hour: violet overhead, orange and pink on the horizon
        var sky = ctx.createLinearGradient(0, 0, 0, 520);
        sky.addColorStop(0, '#3a4a90'); sky.addColorStop(0.5, '#d87aa0'); sky.addColorStop(1, '#ffb878');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        additive(ctx, function () { dot(ctx, '#ffcf8a', 1240, 420, 300, 0.5); dot(ctx, '#ffe0a0', 1240, 420, 110, 0.9); });
        ctx.fillStyle = '#ffd080'; ctx.beginPath(); ctx.arc(1240, 420, 70, 0, Math.PI * 2); ctx.fill();
        d.birds.forEach(function (bd, i) {
          var x = ((bd[0] + t * 0.05) % 1.2) * VW - 80, y = bd[1], w = Math.sin(t * 6 + i) * 8;
          ctx.strokeStyle = '#2a1a2a'; ctx.lineWidth = 3;
          ctx.beginPath(); ctx.moveTo(x - 14, y - w); ctx.lineTo(x, y); ctx.lineTo(x + 14, y - w); ctx.stroke();
        });
        // the sea, the sun's path on it
        ctx.fillStyle = '#2a8ab0'; ctx.fillRect(0, 430, VW, 120);
        if (PB.waves) PB.waves(ctx, 440, '#3a9ac0', t, 5, 1.2, 0.8);
        ctx.fillStyle = 'rgba(255,200,120,0.45)';
        for (var g = 0; g < 8; g++) ctx.fillRect(1180 + Math.sin(t * 2 + g) * 20, 446 + g * 12, 120 - g * 8, 4);
        // the plateau's jungle at the left, the Crab King's shell on the right
        ctx.fillStyle = '#2e5a2e'; ctx.beginPath(); ctx.moveTo(0, 470); ctx.lineTo(0, 300); ctx.quadraticCurveTo(200, 260, 420, 330); ctx.lineTo(520, 470); ctx.fill();
        ctx.fillStyle = '#d8d0bc'; ctx.fillRect(140, 250, 26, 90); ctx.fillRect(330, 280, 20, 70);
        ctx.save(); ctx.translate(1020, 470);
        ctx.fillStyle = '#f4e8d0';
        for (var w2 = 0; w2 < 6; w2++) { ctx.beginPath(); ctx.ellipse(w2 * 8, -40 - w2 * 26, 110 - w2 * 16, 34 - w2 * 3, -0.2, 0, Math.PI * 2); ctx.fillStyle = w2 % 2 ? '#e8884a' : '#f4e8d0'; ctx.fill(); }
        ctx.fillStyle = '#3a1a1a'; ctx.beginPath(); ctx.ellipse(-60, -30, 40, 30, 0, 0, Math.PI * 2); ctx.fill();
        additive(ctx, function () { dot(ctx, '#ffcf30', -60, -34, 26, 0.7 + 0.3 * Math.sin(t * 5)); });
        // his claws out from under it, snapping once the tide is out
        var snap = t > 2.6 ? Math.max(0, Math.sin(t * 8)) : 0.2;
        [-1, 1].forEach(function (e) {
          ctx.save(); ctx.translate(e * 80 + 20, -10); ctx.rotate(e * 0.3);
          ctx.fillStyle = '#d8301e'; roundRect(ctx, -14, -60, 28, 60, 10); ctx.fill();
          ctx.beginPath(); ctx.ellipse(0, -76, 22, 16, 0, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = '#e8482a'; ctx.save(); ctx.translate(-4, -84); ctx.rotate(-snap * 0.8); ctx.fillRect(-4, -24, 10, 24); ctx.restore();
          ctx.restore();
        });
        ctx.restore();
        // the beach
        var sand = ctx.createLinearGradient(0, 470, 0, 820);
        sand.addColorStop(0, '#f2dcc4'); sand.addColorStop(1, '#e0c0a0');
        ctx.fillStyle = sand; ctx.fillRect(0, 470, VW, 360);
        ctx.fillStyle = '#e8d0b4';
        for (var dn = 0; dn < 5; dn++) { ctx.beginPath(); ctx.ellipse(160 + dn * 330, 560 + (dn % 2) * 40, 150, 26, 0, 0, Math.PI * 2); ctx.fill(); }
        if (PB.palm) { PB.palm(ctx, 1460, 740, 300, -40, t, '#2a7a3a'); PB.palm(ctx, 90, 760, 260, 30, t, '#2a7a3a'); }
        // the X, the dig, the chest; a Corsair up on a rock when they come
        var dig = seg(t, 0.6, 1.8);
        ctx.strokeStyle = '#c81e1e'; ctx.lineWidth = 10;
        ctx.beginPath(); ctx.moveTo(760, 700); ctx.lineTo(820, 740); ctx.moveTo(820, 700); ctx.lineTo(760, 740); ctx.stroke();
        ctx.fillStyle = '#b8a080'; ctx.beginPath(); ctx.ellipse(800, 722, 60 * dig, 18 * dig, 0, 0, Math.PI * 2); ctx.fill();
        // the tide: a red carpet pouring over the dunes from the left and
        // sweeping across the sand, carrying a few coins along with it
        var sweep = seg(t, 2.4, 5.6);
        if (sweep > 0) {
          var edge = -200 + outCubic(sweep) * 2000;
          var grad = ctx.createLinearGradient(edge - 600, 0, edge, 0);
          grad.addColorStop(0, 'rgba(160,30,20,0)'); grad.addColorStop(0.6, 'rgba(190,36,22,0.55)'); grad.addColorStop(1, 'rgba(216,48,30,0.8)');
          ctx.fillStyle = grad; ctx.fillRect(Math.max(0, edge - 600), 520, Math.min(600, edge), 300);
          d.crabs.forEach(function (c) {
            var x = edge - c[0] * 620 + Math.sin(t * 6 + c[3]) * 4, y = 540 + c[1] * 270;
            if (x < -20 || x > VW + 20) return;
            if (y > 600 && y < 700 && Math.abs(x - 1036) < 80) return;
            crab2d(ctx, x, y, 0.8 + c[2] * 0.6, t, c[3]);
          });
          d.coins.forEach(function (cn) {
            var x = edge - cn[0] * 500, y = 560 + cn[1] * 220;
            if (x > 0 && PB.coin) PB.coin(ctx, x, y - 14 + Math.sin(t * 9 + cn[2] * 6) * 4, 11, t * 6 + cn[2] * 5);
          });
        }
        ctx.fillStyle = '#a89888'; roundRect(ctx, 960, 650, 150, 90, 16); ctx.fill();
        ctx.fillStyle = '#c8bea8'; roundRect(ctx, 976, 636, 118, 30, 12); ctx.fill();
        if (PB.pirate) {
          var onRock = t > 2.4, jump = seg(t, 2.2, 2.6);
          var px = onRock ? 1036 : lerp(860, 1030, jump), py = onRock ? 640 : 760 - Math.sin(jump * Math.PI) * 120;
          PB.pirate(ctx, px, py, 1.0, t, 0, t < 1.9 ? 2 : (onRock ? 1 : 0), -1);
          if (t > 1.9) {
            ctx.fillStyle = '#7a4a26'; ctx.fillRect(px - 26, py - 168, 52, 32);
            ctx.fillStyle = '#e8b830'; ctx.fillRect(px - 26, py - 156, 52, 4);
          }
        }
      },
      title: function (ctx, t, d, run) {
        // a scalloped shell plaque, a claw at each end, snapping
        var at = 3.0;
        if (t < at) return;
        var k = outBack(seg(t, at, at + 0.45), 1.7);
        ctx.save();
        ctx.translate(800, 236);
        ctx.scale(k * 0.9, k * 0.9);
        ctx.rotate(wobble(t, at + 0.45, 0.025, 10, 5));
        ctx.fillStyle = 'rgba(40,10,10,0.35)'; roundRect(ctx, -420, -58, 860, 150, 40); ctx.fill();
        var g = ctx.createLinearGradient(0, -80, 0, 80);
        g.addColorStop(0, '#ff8a5a'); g.addColorStop(1, '#c8301e');
        ctx.fillStyle = g;
        ctx.beginPath();
        for (var i = 0; i <= 16; i++) {
          var x = -400 + i * 50;
          ctx.arc(x, -66, 25, Math.PI, 0);
        }
        ctx.lineTo(400, 70); ctx.lineTo(-400, 70); ctx.closePath(); ctx.fill();
        ctx.strokeStyle = '#ffe0b0'; ctx.lineWidth = 5; roundRect(ctx, -380, -50, 760, 108, 20); ctx.stroke();
        [-1, 1].forEach(function (e) {
          var sn = Math.max(0, Math.sin(t * 6 + e)) * 0.5;
          ctx.save(); ctx.translate(e * 440, 0);
          ctx.fillStyle = '#d8301e'; ctx.beginPath(); ctx.ellipse(0, 0, 50, 36, 0, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = '#e8482a'; ctx.save(); ctx.translate(e * 20, -16); ctx.rotate(e * (-0.4 - sn)); ctx.fillRect(-8, -40, 18, 40); ctx.restore();
          ctx.restore();
        });
        ctx.globalAlpha = run.alpha;
        ctx.font = 'bold 22px ' + HEAVY; ctx.textAlign = 'center'; ctx.fillStyle = '#fff0d8';
        ctx.fillText('PLUNDER BAY', 0, -86);
        if (PB.titleText) PB.titleText(ctx, (run.info.name || 'Crab Cay').toUpperCase(), 0, 6, 680, 96, '#fff4e0', '#7a1a10', 10);
        ctx.restore();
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
    var SPADE = { data: { parts: [
      { t: 'box', p: [0, 0, 0.9], s: [0.16, 0.16, 2.6], c: '#7a4a28' },
      { t: 'box', p: [0, 0, 2.4], s: [0.7, 0.08, 0.8], c: '#9aa0a8', m: 'metal' }] } };
    var bandana = function (colour) {
      return [{ t: 'sph', p: [0, 5.55, 0], s: [2.3, 1.1, 2.3], c: colour }, { t: 'box', p: [0, 5.3, -1.2], s: [0.5, 0.5, 0.4], c: colour }];
    };
    var crabK = function (k, x, y, z, yaw, s) {
      var c = Math.cos(yaw), sn = Math.sin(yaw);
      function P(dx, dz) { return [x + (dx * c + dz * sn) * s, z + (-dx * sn + dz * c) * s]; }
      k.box([x, y + 0.4 * s, z], [1.4 * s, 0.6 * s, 1.1 * s], '#d8301e', { r: [0, yaw, 0] });
      var q = P(-0.85, 0.7); k.box([q[0], y + 0.7 * s, q[1]], [0.5 * s, 0.45 * s, 0.7 * s], '#ff5a2a', { r: [-0.4, yaw, 0] });
      q = P(0.85, 0.7); k.box([q[0], y + 0.7 * s, q[1]], [0.5 * s, 0.45 * s, 0.7 * s], '#ff5a2a', { r: [-0.4, yaw, 0] });
      q = P(0, 0.4); k.box([q[0], y + 0.85 * s, q[1]], [0.5 * s, 0.3 * s, 0.15 * s], '#1a1a1a', { r: [0, yaw, 0] });
    };
    Thumbs.registerWorld('pb_crabcay', {
      sky: { top: '#4a5aa0', horizon: '#ffb070', sun: [-0.7, 0.25, 0.4], clouds: 0.5, tint: '#ffe0c0' },
      camera: [[20, 8, 26], [-6, 5, -12], 60],
      build: function (parts, k) {
        k.box([0, -0.5, -20], [260, 1, 200], '#74aa48');
        [[24, -30, 12, 9, 0.8], [-30, 12, 10, 8, 0.7], [30, 14, 8, 10, 0.9]].forEach(function (l) {
          k.box([l[0], l[4] / 2, l[1]], [l[2], l[4], l[3]], '#80b452');
          k.box([l[0], l[4] + 0.35, l[1]], [l[2] * 0.6, 0.7, l[3] * 0.6], '#8cbe5c');
        });
        k.box([0, -0.6, 70], [260, 1, 60], '#2aa8b8', { m: 'glass', a: 0.85 });
        // the Crab Road, its fences, a crab bridge over it
        k.box([0, 0.05, -4], [200, 0.12, 10], '#e8dcc8');
        for (var f = -6; f <= 6; f++) {
          k.box([f * 12 + 3, 0.5, -9.6], [9, 1, 0.5], '#f4f0e8'); k.box([f * 12 + 3, 0.5, 1.6], [9, 1, 0.5], '#f4f0e8');
          k.box([f * 12 + 3, 1.06, -9.6], [9, 0.12, 0.6], '#d8301e'); k.box([f * 12 + 3, 1.06, 1.6], [9, 0.12, 0.6], '#d8301e');
        }
        [[-1.6, -10.8], [1.6, -10.8], [-1.6, 2.8], [1.6, 2.8]].forEach(function (pp) { k.shape('cyl', [-16 + pp[0], 4.5, pp[1]], [0.7, 9, 0.7], '#f4f0e8'); });
        k.box([-16, 8.6, -4], [3.9, 0.3, 14], '#7a8a7a');
        k.box([-16, 8.2, 3.6], [3, 0.9, 0.15], '#d8301e');
        k.box([8, 3, 4.5], [0.5, 6, 0.5], '#6a4a2a');
        k.box([8, 5.4, 4.8], [5, 2.4, 0.2], '#f4d040');
        k.box([8, 5.6, 4.95], [3.6, 0.5, 0.05], '#1a1a1a'); k.box([8, 4.9, 4.95], [2.4, 0.4, 0.05], '#1a1a1a');
        // the crab tide pouring across the road
        for (var c = 0; c < 120; c++) {
          var cx = -46 + (c * 37 % 80) + (c % 5) * 0.3, cz = -20 + (c * 13 % 24) + (c % 3) * 0.7;
          if (cx > 8 && cx < 12 && cz > -12 && cz < -2) continue;
          crabK(k, cx, cz > -9.6 && cz < 1.6 ? 0.12 : 0, cz, c * 0.7, c % 4 ? 1.0 : 1.3);
        }
        // a chest riding off on their backs
        k.box([0, 1.2, -6], [2.2, 1.1, 1.5], '#7a4a26', { r: [0, 0.4, 0] });
        k.box([0, 1.95, -6], [2.26, 0.44, 1.56], '#8a5a2e', { r: [0, 0.4, 0] });
        crabK(k, -0.8, 0.12, -6.4, 0.3, 1); crabK(k, 0.9, 0.12, -5.4, 2.2, 1);
        // a limestone rock with a Corsair up on it holding his chest out of reach,
        // the boardwalk behind with another, a Buccaneer wading through
        k.box([12, 1.0, 8], [7, 2.0, 6], '#d8d0bc'); k.box([12, 2.7, 8], [5, 1.4, 4], '#c8bea8');
        k.player(12, 8, 2.6, { y: 3.4, anim: 'idle', time: 0.4, holding: CHEST, wear: bandana('#c8302a'), face: 'face_angry' });
        k.box([-30, 2, -24], [30, 0.4, 6], '#a07a52');
        [[-44, -26.5], [-44, -21.5], [-16, -26.5], [-16, -21.5]].forEach(function (pp) { k.shape('cyl', [pp[0], 0.9, pp[1]], [0.6, 1.8, 0.6], '#6a4a2e'); });
        k.player(-26, -24, 1.0, { y: 2.2, anim: 'idle', time: 0.2, holding: SPADE, wear: bandana('#c8302a') });
        k.player(-6, -2, 0.6, { anim: 'run', time: 0.4, holding: SPADE, wear: bandana('#2a6ab8'), face: 'face_angry' });
        // the Crab King's shell, its spire twisting up into the sunset, his claws
        k.box([-30, 0.75, -52], [30, 1.5, 22], '#e89a8a');
        k.box([-30, 6, -52], [16, 9, 14], '#f4e8d0');
        for (var w = 0; w < 7; w++) {
          var a = w * 1.25;
          k.shape('cyl', [-30 + Math.sin(a) * 2, 11.5 + w * 2.2, -52 + Math.cos(a) * 2], [14 - w * 1.8, 2.5, 14 - w * 1.8],
                  w % 2 ? '#e8884a' : '#f4e8d0', { r: [0.18 * Math.cos(a), 0, 0.18 * Math.sin(a)] });
        }
        k.shape('cone', [-30, 28, -52], [2.4, 3.2, 2.4], '#f8c8b0');
        k.box([-30, 4.5, -44.9], [5, 6, 0.3], '#3a1a1a');
        k.shape('cyl', [-30, 18, -48], [2.4, 26, 2.4], '#ffcf30', { m: 'neon', a: 0.2 });
        [-1, 1].forEach(function (e) {
          k.box([-30 + e * 10, 3, -43], [2.4, 1.6, 4], '#d8301e', { r: [0, e * 0.3, 0] });
          k.box([-30 + e * 11, 3.6, -40], [3, 1.4, 3.4], '#e8482a', { r: [0, e * 0.3, 0] });
        });
        // palms, the setting sun
        [[30, -10, 13, -2], [-60, -30, 14, 3], [36, -44, 12, 2]].forEach(function (p3) {
          for (var s2 = 0; s2 < 4; s2++) k.shape('cyl', [p3[0] + p3[3] * s2 / 4, p3[2] * (s2 + 0.5) / 4, p3[1]], [1, p3[2] / 4 + 0.2, 1], s2 % 2 ? '#7a5a34' : '#6a4a2a');
          for (var lf = 0; lf < 6; lf++) {
            var a2 = lf * Math.PI / 3;
            k.box([p3[0] + p3[3] + Math.sin(a2) * 2.6, p3[2], p3[1] + Math.cos(a2) * 2.6], [0.6, 0.18, 5.4], '#2a8a3a', { r: [0.45, a2, 0] });
          }
        });
        k.shape('sph', [-150, 26, -120], [44, 44, 4], '#ffb040', { m: 'neon', a: 0.95 });
        k.shape('sph', [-150, 26, -121], [70, 70, 2], '#ff8a4a', { m: 'neon', a: 0.25 });
      }
    });
  }
})(window);
