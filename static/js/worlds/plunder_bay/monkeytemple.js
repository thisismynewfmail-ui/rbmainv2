/* Plunder Bay -- Monkey King's Temple (app/game/maps/events/plunder_bay/monkeytemple.py).

   The island's own moving scenery, its arrival scene and its picture.  The
   thieving troop itself is the twist's (static/js/worlds/plunder_bay_twists.js).

     monkeytemple_monkeys    monkeys on the ruins grooming, scratching, hopping about --
                             off in a leap when you come near (one has a pirate's hat)
     monkeytemple_hornbills  hornbills flapping over, great yellow casques on their bills
     monkeytemple_peacock    a peacock strutting -- it fans its tail at you
     monkeytemple_shafts     shafts of dawn light slanting through the mist
     monkeytemple_elephant   the temple elephant in its red and gold, walking the beach
     monkeytemple_mist       banks of mist drifting low over the ground and the water
     monkeytemple_lotus      lotuses on the moat and the tanks, opening and closing
     monkeytemple_eyes       the Monkey King's eyes: they follow you
     monkeytemple_incense    incense smoke curling up from a burner
     monkeytemple_wheels     prayer wheels -- brush past them and they spin
     monkeytemple_roots      a banyan's aerial roots hanging and swaying
     monkeytemple_bells      the sea gate's bells -- they ring when the troop comes out */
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
    var troopOut = function (ctx) { var tw = ctx && ctx.twist ? ctx.twist() : null; return !!(tw && tw.on && tw.kind === 'monkeys'); };

    var sitMonkey = function (pen, f, t, k, pose, hat) {
      var fur = '#7a5a3a', tan = '#d8b888';
      pen.part(f, 'box', [0, 0.45, 0], [1.1, 0.9, 1.0], fur);
      pen.part(f, 'box', [0, 1.25, 0], [1.0, 1.0, 0.8], fur);
      pen.part(f, 'box', [0, 1.2, 0.42], [0.7, 0.7, 0.06], tan);
      var nod = Math.sin(t * 1.3 + k) * 0.15;
      var hf = child(f, [0, 1.9, 0.05], nod, Math.sin(t * 0.7 + k) * 0.5, 0);
      pen.part(hf, 'box', [0, 0.35, 0], [0.85, 0.8, 0.8], fur);
      pen.part(hf, 'box', [0, 0.25, 0.42], [0.55, 0.45, 0.08], tan);
      pen.part(hf, 'box', [-0.48, 0.45, 0], [0.18, 0.32, 0.3], tan);
      pen.part(hf, 'box', [0.48, 0.45, 0], [0.18, 0.32, 0.3], tan);
      pen.part(hf, 'box', [-0.16, 0.45, 0.43], [0.1, 0.1, 0.04], '#1a1a1a');
      pen.part(hf, 'box', [0.16, 0.45, 0.43], [0.1, 0.1, 0.04], '#1a1a1a');
      if (hat) {
        pen.part(hf, 'box', [0, 0.85, 0], [1.3, 0.12, 1.1], '#1a1a22');
        pen.part(hf, 'box', [0, 1.05, 0], [0.8, 0.35, 0.7], '#1a1a22');
        pen.part(hf, 'box', [0, 0.92, 0.56], [0.3, 0.2, 0.04], '#f0ece0');
      }
      var arm = pose === 1 ? -1.6 + Math.sin(t * 9 + k) * 0.4 : (pose === 2 ? -0.8 + Math.sin(t * 6) * 0.3 : 0.2);
      pen.part(child(f, [0.6, 1.6, 0.1], arm, 0, -0.2), 'box', [0, -0.5, 0], [0.28, 1.0, 0.28], fur);
      pen.part(child(f, [-0.6, 1.6, 0.1], pose === 2 ? arm : 0.3, 0, 0.2), 'box', [0, -0.5, 0], [0.28, 1.0, 0.28], fur);
      for (var s = 0; s < 4; s++) pen.part(f, 'box', [0.1 * s, 0.3 + s * 0.25, -0.6 - s * 0.25], [0.18, 0.35, 0.18], fur, { rx: 0.8 - s * 0.3 });
    };

    /* Monkeys about a spot: sitting on the stones grooming, scratching, now
       and then hopping across to another; anybody comes near and they are
       off in a bound to the far side. */
    Rigs.register('monkeytemple_monkeys', function (spec, ctx) {
      var n = spec.n || 4, R = spec.r || 8, seed = spec.seed || 0, crew = [];
      for (var i = 0; i < n; i++) {
        var a = hash(seed + i) * TAU, rr = R * (0.3 + hash(seed + i * 3) * 0.7);
        crew.push({ x: Math.cos(a) * rr, z: Math.sin(a) * rr, tx: Math.cos(a) * rr, tz: Math.sin(a) * rr, yaw: a, hop: 1, pose: i % 3 });
      }
      return {
        radius: R + 40,
        blocks: true,
        update: function (dt, t) {
          var ps = players(ctx);
          crew.forEach(function (c, i) {
            var wx = spec.p[0] + c.x, wz = spec.p[2] + c.z;
            var threat = null;
            ps.forEach(function (pl) { if (Math.hypot(pl.pos[0] - wx, pl.pos[2] - wz) < 8 && Math.abs(pl.pos[1] - spec.p[1]) < 6) threat = pl; });
            if (c.hop >= 1 && (threat || hash(Math.floor(t / 4) + i * 7 + seed) < 0.06 * dt * 60)) {
              var a = threat ? Math.atan2(wz - threat.pos[2], wx - threat.pos[0]) + (Math.random() - 0.5) : Math.random() * TAU;
              var rr = R * (0.4 + Math.random() * 0.6);
              c.fx = c.x; c.fz = c.z; c.tx = clamp(Math.cos(a) * rr, -R, R); c.tz = clamp(Math.sin(a) * rr, -R, R);
              c.hop = 0; c.yaw = Math.atan2(c.tx - c.x, c.tz - c.z);
            }
            if (c.hop < 1) {
              c.hop = Math.min(1, c.hop + dt * 1.6);
              c.x = lerp(c.fx, c.tx, c.hop); c.z = lerp(c.fz, c.tz, c.hop);
            }
          });
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          crew.forEach(function (c, i) {
            var y = spec.p[1] + Math.sin(c.hop * Math.PI) * 2.2;
            sitMonkey(pen, frame([spec.p[0] + c.x, y, spec.p[2] + c.z], c.yaw, 0.9), t, i, c.hop < 1 ? 1 : c.pose, spec.hat && i === 0);
          });
        }
      };
    });

    /* Hornbills: big black-and-white birds with great yellow casques on
       their bills, flapping slow and heavy, gliding. */
    Rigs.register('monkeytemple_hornbills', function (spec) {
      var n = spec.n || 2, R = spec.r || 30, seed = spec.seed || 0;
      return {
        radius: R + 60,
        blocks: true,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = t * 0.12 + i * TAU / n + seed;
            var p = [spec.p[0] + Math.cos(a) * R, spec.p[1] + Math.sin(t * 0.4 + i) * 4, spec.p[2] + Math.sin(a) * R * 0.7];
            var f = frame(p, a + Math.PI, 1.1);
            var flap = Math.sin(t * 4 + i) > 0.2 ? Math.sin(t * 8 + i) * 0.6 : 0.05;
            pen.part(f, 'box', [0, 0, 0], [0.9, 0.8, 2.4], '#1a1a1a');
            pen.part(f, 'box', [0, 0.2, 1.5], [0.6, 0.6, 0.8], '#1a1a1a');
            pen.part(f, 'box', [0, 0.1, 2.6], [0.3, 0.4, 1.6], '#f0c830');
            pen.part(f, 'box', [0, 0.45, 2.3], [0.32, 0.4, 1.2], '#e8a020');
            pen.part(f, 'box', [0, 0, -1.8], [0.8, 0.12, 1.4], '#f4f4f0');
            [-1, 1].forEach(function (e) {
              var w = child(f, [e * 0.4, 0.1, 0.2], 0, 0, -e * flap);
              pen.part(w, 'box', [e * 1.4, 0, 0], [2.8, 0.1, 1.4], '#1a1a1a');
              pen.part(w, 'box', [e * 2.2, 0, -0.2], [1.2, 0.11, 1.0], '#f4f4f0');
            });
          }
        }
      };
    });

    /* A peacock strutting about; somebody comes near, or once in a while
       anyway, and up goes its great fan of a tail, shivering. */
    Rigs.register('monkeytemple_peacock', function (spec, ctx) {
      var W = spec.w || 12, seed = spec.seed || 0, fan = 0;
      return {
        radius: W + 30,
        blocks: true,
        update: function (dt, t) {
          var p = [spec.p[0], spec.p[1], spec.p[2]];
          var close = players(ctx).some(function (pl) { return Math.hypot(pl.pos[0] - p[0], pl.pos[2] - p[2]) < W + 6; });
          var show = close || Math.sin(t * 0.21 + seed) > 0.7;
          fan = Rigs.approach(fan, show ? 1 : 0, 2, dt);
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var u = (t * 0.05 + seed) % 2, k = u < 1 ? u : 2 - u;
          var walk = fan < 0.3;
          var x = spec.p[0] + (k - 0.5) * W * (walk ? 1 : 1), yaw = u < 1 ? Math.PI / 2 : -Math.PI / 2;
          var f = frame([x, spec.p[1], spec.p[2]], yaw, 1);
          var st = walk ? Math.sin(t * 6) * 0.4 : 0;
          pen.part(child(f, [-0.25, 1.2, 0], st, 0, 0), 'box', [0, -0.6, 0], [0.15, 1.2, 0.15], '#8a8070');
          pen.part(child(f, [0.25, 1.2, 0], -st, 0, 0), 'box', [0, -0.6, 0], [0.15, 1.2, 0.15], '#8a8070');
          pen.part(f, 'box', [0, 1.6, 0], [0.8, 0.8, 1.4], '#1a4aa8');
          pen.part(f, 'box', [0, 2.4, 0.6], [0.35, 1.2, 0.35], '#1a5ad8', { rx: 0.2 });
          pen.part(f, 'box', [0, 3.0, 0.8], [0.4, 0.4, 0.5], '#1a5ad8');
          pen.part(f, 'box', [0, 3.4, 0.8], [0.05, 0.4, 0.3], '#1a5ad8');
          pen.part(f, 'box', [0, 2.95, 1.12], [0.12, 0.1, 0.3], '#c8b890');
          for (var j = 0; j < 11; j++) {
            var a = (j - 5) * 0.27 * (0.25 + fan * 0.75), shiver = fan > 0.9 ? Math.sin(t * 30 + j) * 0.03 : 0;
            var fe = child(f, [0, 1.7, -0.5], -0.25 - fan * 1.1, 0, a + shiver);
            var L = 1.6 + fan * 2.2;
            pen.part(fe, 'box', [0, L / 2, -0.1], [0.32, L, 0.06], '#2a8a5a');
            pen.part(fe, 'box', [0, L - 0.3, -0.05], [0.42, 0.42, 0.06], '#1a3aa8');
            pen.part(fe, 'box', [0, L - 0.3, -0.02], [0.2, 0.2, 0.06], '#e8c830');
          }
        }
      };
    });

    /* Shafts of dawn light slanting through the mist, shifting slowly. */
    Rigs.register('monkeytemple_shafts', function (spec) {
      var n = spec.n || 4, W = spec.w || 60, seed = spec.seed || 0;
      return {
        radius: W + 80,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var x = spec.p[0] + (hash(seed + i) - 0.5) * W, z = spec.p[2] + (hash(seed + i * 5) - 0.5) * W;
            var a = 0.18 + 0.09 * Math.sin(t * 0.13 + i * 2);
            var f = child(frame([x, spec.p[1] + 22, z], 0.4, 1), [0, 0, 0], 0, 0, 0.55);
            var w = 4 + hash(i) * 4, c = 1.6 + hash(i) * 2;
            // four lengths, faint at either end, so a shaft reads as light in
            // the mist rather than a pane of glass hung in the sky
            for (var s = 0; s < 4; s++) {
              var k = Math.sin((s + 0.5) / 4 * Math.PI);
              pen.part(f, 'box', [0, -18 + s * 12, 0], [w, 12, 3], '#fff0c8', { a: a * 0.45 * k });
              pen.part(f, 'box', [0, -18 + s * 12, 0], [c, 12, 1.4], '#fff6e0', { a: a * 0.55 * k });
            }
          }
        }
      };
    });

    /* The temple elephant in its red-and-gold cloth, walking slowly along
       the beach, turning at either end, its trunk swinging. */
    Rigs.register('monkeytemple_elephant', function (spec, ctx) {
      var F = global.Fauna;
      if (!F) return null;
      var W = spec.w || 60, seed = spec.seed || 0;
      var A = F.quad('elephant', 900 + seed), S = F.state(spec.p.slice(), 0, 900 + seed);
      var pos = spec.p.slice();
      return {
        radius: W / 2 + 60,
        update: function (dt, t) {
          var u = (t * 0.012 + seed * 0.1) % 2, k = u < 1 ? u : 2 - u;
          var e = k * k * (3 - 2 * k);
          pos = [spec.p[0] + (e - 0.5) * W, spec.p[1], spec.p[2] + Math.sin(e * Math.PI) * 4];
          var close = null;
          players(ctx).forEach(function (pl) { if (Math.hypot(pl.pos[0] - pos[0], pl.pos[2] - pos[2]) < 20) close = pl; });
          F.drive(A, S, pos, dt, t, { look: close ? close.pos : null, alert: close ? 0.5 : 0 });
        },
        draw: function (pen, t) {
          var lod = F.lod(pen, S.pos);
          if (lod >= 0) F.draw(pen, A, S, t, lod);
          if (lod < 1) return;
          var f = frame([S.pos[0], S.pos[1], S.pos[2]], S.yaw || 0, A.k || 1);
          pen.part(f, 'box', [0, 6.0, -0.4], [4.4, 0.3, 5.0], '#c8302a');
          pen.part(f, 'box', [0, 6.1, -0.4], [4.6, 0.12, 5.2], '#e8b830', { m: 'metal' });
          pen.part(f, 'box', [0, 6.6, -0.4], [2.6, 1.0, 2.8], '#e8b830', { m: 'metal' });
        }
      };
    });

    /* Banks of mist drifting low over the ground and the moat. */
    Rigs.register('monkeytemple_mist', function (spec) {
      var n = spec.n || 8, R = spec.r || 60, seed = spec.seed || 0;
      return {
        radius: R + 120,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = t * 0.01 + i * TAU / n + seed;
            var rr = R * (0.4 + hash(i + seed) * 0.6);
            var p = [spec.p[0] + Math.cos(a) * rr, spec.p[1] + 1.4 + Math.sin(t * 0.2 + i) * 0.5, spec.p[2] + Math.sin(a) * rr * 0.8];
            if (pen.away(p) > 220) continue;
            var s = 26 + hash(i * 3) * 20;
            pen.part(frame(p, a, 1), 'sph', [0, 0, 0], [s, 2.6, s * 0.6], '#f4f4f0', { a: 0.085 });
          }
        }
      };
    });

    /* Lotuses floating: pads and pink flowers opening at dawn and closing,
       bobbing on the water -- round a moat's ring (``ring``: its inner and
       outer half-widths) or over a tank (``w`` by ``d``). */
    Rigs.register('monkeytemple_lotus', function (spec) {
      var n = spec.n || 8, seed = spec.seed || 0, spots = [];
      for (var i = 0; i < n; i++) {
        if (spec.ring) {
          var lo = spec.ring[0] + 2, hi = spec.ring[1] - 2, along = (hash(seed + i) - 0.5) * 2 * hi;
          var across = lerp(lo, hi, hash(seed + i * 3)), side = i % 4;
          spots.push(side === 0 ? [along, -across] : side === 1 ? [along, across] : side === 2 ? [-across, along] : [across, along]);
        } else {
          spots.push([(hash(seed + i) - 0.5) * (spec.w || 8), (hash(seed + i * 3) - 0.5) * (spec.d || 8)]);
        }
      }
      return {
        radius: spec.ring ? spec.ring[1] + 40 : 40,
        draw: function (pen, t) {
          spots.forEach(function (s, i) {
            var p = [spec.p[0] + s[0], spec.p[1] + 0.05 + Math.sin(t * 1.3 + i) * 0.05, spec.p[2] + s[1]];
            if (pen.away(p) > 90) return;
            var f = frame(p, i * 1.7 + Math.sin(t * 0.2 + i) * 0.3, 1);
            pen.part(f, 'cyl', [0, 0, 0], [2.6, 0.06, 2.6], '#3a8a3a');
            pen.part(f, 'cyl', [1.4, 0, 0.8], [1.6, 0.05, 1.6], '#4a9a40');
            if (i % 2 === 0) {
              var open = 0.4 + 0.5 * (0.5 + 0.5 * Math.sin(t * 0.25 + i));
              for (var k = 0; k < 6; k++) {
                var a = k * TAU / 6;
                pen.part(child(f, [0, 0.2, 0], 0, a, 0), 'box', [0, 0.35, 0.25], [0.45, 0.7, 0.12], k % 2 ? '#f4a8c8' : '#f8c8d8', { rx: -open });
              }
              pen.part(f, 'sph', [0, 0.4, 0], [0.4, 0.4, 0.4], '#f8d040');
            }
          });
        }
      };
    });

    /* The Monkey King's eyes: two embers in the gold that turn to follow
       whoever is nearest -- and flare when his troop is out. */
    Rigs.register('monkeytemple_eyes', function (spec, ctx) {
      var look = 0;
      return {
        radius: 120,
        update: function (dt) {
          var best = null, bd = 80;
          players(ctx).forEach(function (pl) { var d = Math.hypot(pl.pos[0] - spec.p[0], pl.pos[2] - spec.p[2]); if (d < bd) { bd = d; best = pl; } });
          var want = best ? clamp(Math.atan2(best.pos[0] - spec.p[0], best.pos[2] - spec.p[2]), -0.6, 0.6) : 0;
          look = Rigs.approach(look, want, 3, dt);
        },
        draw: function (pen, t) {
          var out = troopOut(ctx);
          var glow = out ? 0.8 + 0.2 * Math.sin(t * 12) : 0.5 + 0.2 * Math.sin(t * 1.5);
          [-0.8, 0.8].forEach(function (e) {
            var f = frame([spec.p[0] + e + look * 0.25, spec.p[1], spec.p[2]], 0, 1);
            pen.part(f, 'box', [0, 0, 0], [0.6, 0.4, 0.06], out ? '#ff5a2a' : '#ffb03a', { m: 'neon', a: glow });
          });
        }
      };
    });

    /* Incense smoke curling up off a burner in thin wisps. */
    Rigs.register('monkeytemple_incense', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var k = 0; k < 7; k++) {
            var u = (t * 0.18 + k / 7 + seed) % 1;
            var p = [spec.p[0] + Math.sin(u * 9 + t + k) * u * 1.4, spec.p[1] + 1.0 + u * 9, spec.p[2] + Math.cos(u * 7 + k) * u * 1.0];
            pen.part(frame(p, u * 5, 1), 'sph', [0, 0, 0], [0.5 + u * 1.6, 0.9 + u * 0.8, 0.5 + u * 1.6], '#e8e4dc', { a: 0.4 * (1 - u) });
          }
          pen.part(frame(spec.p, 0, 1), 'box', [0, 1.05, 0], [0.12, 0.6, 0.12], '#ff6a2a', { m: 'neon' });
        }
      };
    });

    /* Prayer wheels in a row on their spindles, turning slowly -- brush
       past and they spin. */
    Rigs.register('monkeytemple_wheels', function (spec, ctx) {
      var n = spec.n || 5, gap = spec.gap || 4, seed = spec.seed || 0, spin = [], ang = [];
      for (var i = 0; i < n; i++) { spin.push(0.3); ang.push(hash(seed + i) * TAU); }
      return {
        radius: n * gap + 30,
        update: function (dt) {
          var ps = players(ctx);
          for (var i = 0; i < n; i++) {
            var x = spec.p[0] + (i - (n - 1) / 2) * gap;
            var touch = ps.some(function (pl) { return Math.hypot(pl.pos[0] - x, pl.pos[2] - spec.p[2]) < 2.6; });
            spin[i] = touch ? 6 : Rigs.approach(spin[i], 0.3, 0.6, dt);
            ang[i] += spin[i] * dt;
          }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var f = frame([spec.p[0] + (i - (n - 1) / 2) * gap, spec.p[1], spec.p[2]], ang[i], 1);
            pen.part(f, 'cyl', [0, 3.4, 0], [0.2, 6.8, 0.2], '#4a3a2a');
            pen.part(f, 'cyl', [0, 3.2, 0], [1.4, 2.0, 1.4], '#c8a040', { m: 'metal' });
            pen.part(f, 'cyl', [0, 3.2, 0], [1.46, 0.3, 1.46], '#c8302a');
            pen.part(f, 'box', [0.72, 3.2, 0], [0.06, 1.2, 0.3], '#7a2a1a');
          }
        }
      };
    });

    /* A banyan's aerial roots hanging down from its canopy, swaying. */
    Rigs.register('monkeytemple_roots', function (spec) {
      var n = spec.n || 8, R = spec.r || 10, seed = spec.seed || 0;
      return {
        radius: R + 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var a = i * TAU / n + seed, r = R * (0.6 + hash(i + seed) * 0.4);
            var top = [spec.p[0] + Math.cos(a) * r, spec.p[1], spec.p[2] + Math.sin(a) * r];
            var len = 8 + hash(i * 3 + seed) * 6, sway = Math.sin(t * 0.9 + i) * 0.8;
            pen.rod(top, [top[0] + sway, top[1] - len, top[2] + sway * 0.5], 0.3, '#8a6a4a', null, 'box');
          }
        }
      };
    });

    /* The sea gate's bells, hanging in a row: swinging gently -- and
       pealing when the Monkey King's troop comes out. */
    Rigs.register('monkeytemple_bells', function (spec, ctx) {
      var n = spec.n || 3, W = spec.w || 6, rang = false;
      return {
        radius: 60,
        update: function (dt, t) {
          var out = troopOut(ctx);
          if (out && !rang) { rang = true; if (near(ctx, spec.p, 120) && ctx.sound) ctx.sound('monkeytemple_bell', spec.p, 1); }
          if (!out) rang = false;
        },
        draw: function (pen, t) {
          var out = troopOut(ctx);
          for (var i = 0; i < n; i++) {
            var x = spec.p[0] + (i - (n - 1) / 2) * (W / Math.max(1, n - 1));
            var sw = Math.sin(t * (out ? 4 : 0.8) + i) * (out ? 0.6 : 0.08);
            var f = child(frame([x, spec.p[1], spec.p[2]], 0, 1), [0, 0, 0], sw, 0, 0);
            pen.part(f, 'box', [0, -0.4, 0], [0.12, 0.8, 0.12], '#3a3030');
            pen.part(f, 'cone', [0, -1.5, 0], [1.4, 1.6, 1.4], '#c89a3a', { m: 'metal' });
            pen.part(f, 'sph', [0, -2.4, 0], [0.4, 0.4, 0.4], '#8a6a2a', { m: 'metal' });
          }
        }
      };
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('monkeytemple_bell', function (vol) {
      [0, 300, 650].forEach(function (ms, i) {
        this.later(ms, function () {
          this.tone({ type: 'sine', freq: 520 - i * 60, dur: 1.6, gain: 0.1 * vol });
          this.tone({ type: 'sine', freq: 1310 - i * 150, dur: 0.9, gain: 0.04 * vol });
        });
      }, this);
    });
  }

  // ======================================================== arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, outCubic = K.outCubic, outBack = K.outBack, dot = K.dot, additive = K.additive;
    var roundRect = K.roundRect, between = K.between, wobble = K.wobble;
    var PB = global.PBIntro || {};

    var monkey2d = function (ctx, x, y, s, t, k, loot) {
      ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
      var b = Math.abs(Math.sin(t * 12 + k)) * 6;
      ctx.translate(0, -b);
      ctx.fillStyle = '#7a5a3a';
      ctx.beginPath(); ctx.ellipse(0, -26, 14, 18, 0, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(0, -52, 12, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#d8b888';
      ctx.beginPath(); ctx.ellipse(0, -50, 8, 7, 0, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(-12, -54, 4, 0, Math.PI * 2); ctx.arc(12, -54, 4, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#1a1a1a'; ctx.fillRect(-5, -54, 3, 3); ctx.fillRect(2, -54, 3, 3);
      ctx.strokeStyle = '#7a5a3a'; ctx.lineWidth = 5; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(-6, -10); ctx.lineTo(-10 + Math.sin(t * 14 + k) * 6, 6); ctx.moveTo(6, -10); ctx.lineTo(10 - Math.sin(t * 14 + k) * 6, 6); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-10, -34); ctx.lineTo(-16, loot ? -70 : -20); ctx.moveTo(10, -34); ctx.lineTo(16, loot ? -70 : -20); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-10, -14); ctx.quadraticCurveTo(-40, -10 + Math.sin(t * 6 + k) * 6, -34, -44); ctx.stroke();
      if (loot) {
        ctx.fillStyle = '#7a4a26'; ctx.fillRect(-16, -86, 32, 20);
        ctx.fillStyle = '#e8b830'; ctx.fillRect(-16, -78, 32, 3);
      }
      ctx.restore();
    };

    Intro.register('pb_monkeytemple', {
      name: "Monkey King's Temple",
      tagline: 'The Monkey King keeps a troop of thieves. Hit one, and it drops your gold.',
      accent: '#e8b830',
      cues: [[0.3, 'monkeytemple_bell', 0.6], [1.4, 'pb_monkey_chatter', 0.7], [2.2, 'pb_twist_monkeys', 1.0],
             [2.6, 'pb_monkey_screech', 0.9], [3.6, 'pb_monkey_yelp', 0.8], [3.9, 'pb_coins', 0.6]],
      shakes: [[2.2, 3, 0.3]],
      tagY: 650, tagAt: 4.0,
      setup: function (r) {
        var d = { troop: [], mist: [] };
        for (var i = 0; i < 9; i++) d.troop.push([between(r, 0.2, 1.1), between(r, 600, 760), r()]);
        for (var m = 0; m < 8; m++) d.mist.push([between(r, 0, VW), between(r, 420, 700), between(r, 200, 420)]);
        return d;
      },
      draw: function (ctx, t, d) {
        // dawn through the mist
        var sky = ctx.createLinearGradient(0, 0, 0, 600);
        sky.addColorStop(0, '#7a90c0'); sky.addColorStop(0.6, '#e8c0b0'); sky.addColorStop(1, '#f8dcc0');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        additive(ctx, function () { dot(ctx, '#fff0c8', 1380, 360, 320, 0.5); });
        // the temple-mountain: terraces, corner towers, the King in gold
        ctx.fillStyle = '#8a7a62';
        [[300, 500, 1000], [380, 450, 840], [470, 400, 660]].forEach(function (tr, i) {
          ctx.fillStyle = ['#9a8a6e', '#a8987a', '#b8a888'][i];
          ctx.fillRect(tr[0], tr[1], tr[2], 560 - tr[1]);
          ctx.fillStyle = 'rgba(60,40,20,0.25)';
          for (var fz = tr[0] + 30; fz < tr[0] + tr[2] - 30; fz += 60) ctx.fillRect(fz, tr[1] + 14, 34, 10);
        });
        [[420, 500], [1180, 500], [500, 450], [1100, 450]].forEach(function (tw) {
          ctx.fillStyle = '#988462';
          for (var k = 0; k < 4; k++) ctx.fillRect(tw[0] - 34 + k * 7, tw[1] - k * 40 - 40, 68 - k * 14, 40);
          ctx.fillStyle = '#e8b830'; ctx.beginPath(); ctx.moveTo(tw[0] - 6, tw[1] - 200); ctx.lineTo(tw[0], tw[1] - 230); ctx.lineTo(tw[0] + 6, tw[1] - 200); ctx.fill();
        });
        // the King, seated, his eyes kindling when the troop comes out
        var kx = 800, ky = 410;
        ctx.fillStyle = '#e8b830';
        roundRect(ctx, kx - 120, ky - 40, 240, 50, 16); ctx.fill();
        roundRect(ctx, kx - 70, ky - 170, 140, 140, 30); ctx.fill();
        ctx.beginPath(); ctx.arc(kx, ky - 210, 56, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#f0c850'; ctx.beginPath(); ctx.ellipse(kx, ky - 196, 34, 26, 0, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#b88a20'; ctx.fillRect(kx - 50, ky - 276, 100, 18);
        for (var c = -1; c <= 1; c++) { ctx.beginPath(); ctx.moveTo(kx + c * 30 - 10, ky - 276); ctx.lineTo(kx + c * 30, ky - 306); ctx.lineTo(kx + c * 30 + 10, ky - 276); ctx.fill(); }
        ctx.strokeStyle = '#c83a2a'; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(kx - 160, ky - 60); ctx.lineTo(kx + 160, ky - 60); ctx.stroke();
        var kindle = seg(t, 2.0, 2.4);
        additive(ctx, function () {
          dot(ctx, kindle > 0 ? '#ff5a2a' : '#ffb03a', kx - 20, ky - 216, 10 + kindle * 16, 0.5 + kindle * 0.5);
          dot(ctx, kindle > 0 ? '#ff5a2a' : '#ffb03a', kx + 20, ky - 216, 10 + kindle * 16, 0.5 + kindle * 0.5);
        });
        // the idol on its altar at his feet, its light going up
        ctx.fillStyle = '#7a6a52'; ctx.fillRect(kx - 30, ky + 30, 60, 40);
        ctx.fillStyle = '#e8b830'; ctx.fillRect(kx - 12, ky - 4, 24, 34);
        additive(ctx, function () { ctx.fillStyle = 'rgba(255,207,48,0.18)'; ctx.fillRect(kx - 14, 0, 28, ky); });
        // the moat, the causeway
        ctx.fillStyle = '#3a9a8a'; ctx.fillRect(0, 560, VW, 60);
        if (PB.waves) PB.waves(ctx, 566, '#4aaa9a', t, 3, 1.0, 0.7);
        ctx.fillStyle = '#b8a27a'; ctx.fillRect(660, 540, 280, 90);
        ctx.fillStyle = '#4e7a3a'; ctx.fillRect(0, 620, VW, 280);
        // the troop pouring down the terraces and over the causeway, one of
        // them away with a Corsair's chest over its head
        var pour = seg(t, 2.2, 5.0);
        d.troop.forEach(function (m, i) {
          var u = clamp(pour * 1.4 - m[2] * 0.4, 0, 1);
          if (u <= 0) return;
          var x = lerp(800 + (m[0] - 0.65) * 300, 160 + m[0] * 1200, u), y = lerp(420, m[1], u);
          monkey2d(ctx, x, y, 0.9, t, i, i === 0 && t > 2.6);
        });
        // our Corsair: carrying a chest along the causeway, then robbed
        if (PB.pirate) {
          var px = lerp(1240, 900, seg(t, 0.2, 2.4)), robbed = t > 2.6;
          PB.pirate(ctx, px, 720, 1.05, t, 0, robbed ? 1 : 0, -1);
          if (!robbed) { ctx.fillStyle = '#7a4a26'; ctx.fillRect(px + 36, 600, 48, 32); ctx.fillStyle = '#e8b830'; ctx.fillRect(px + 36, 612, 48, 4); }
          else {
            var yelp = seg(t, 3.5, 3.9);
            if (yelp > 0 && yelp < 1) additive(ctx, function () { dot(ctx, '#fff6c8', px - 160 + yelp * 40, 620, 40 * (1 - yelp), 0.9); });
          }
        }
        // the mist rolling over it all
        d.mist.forEach(function (ms, i) {
          var x = (ms[0] + t * 30 * (i % 2 ? 1 : -1) + VW) % (VW + 400) - 200;
          ctx.fillStyle = 'rgba(245,242,236,0.22)';
          ctx.beginPath(); ctx.ellipse(x, ms[1], ms[2], 34, 0, 0, Math.PI * 2); ctx.fill();
        });
        // shafts of light
        additive(ctx, function () {
          for (var s = 0; s < 4; s++) {
            ctx.fillStyle = 'rgba(255,240,200,0.06)';
            ctx.beginPath(); ctx.moveTo(1300 - s * 120, 0); ctx.lineTo(1360 - s * 120, 0); ctx.lineTo(900 - s * 160, 900); ctx.lineTo(820 - s * 160, 900); ctx.fill();
          }
        });
      },
      title: function (ctx, t, d, run) {
        // a sandstone lintel carved with monkeys, gold letters, a crown on top
        var at = 2.9;
        if (t < at) return;
        var k = outBack(seg(t, at, at + 0.45), 1.6);
        ctx.save();
        ctx.translate(800, 200);
        ctx.scale(k * 0.88, k * 0.88);
        ctx.rotate(wobble(t, at + 0.45, 0.02, 9, 5));
        ctx.fillStyle = 'rgba(30,20,10,0.35)'; roundRect(ctx, -500, -56, 1010, 150, 18); ctx.fill();
        var g = ctx.createLinearGradient(0, -80, 0, 80);
        g.addColorStop(0, '#c8b48c'); g.addColorStop(1, '#8a7a5a');
        ctx.fillStyle = g; roundRect(ctx, -510, -70, 1020, 150, 14); ctx.fill();
        ctx.strokeStyle = '#6a5a40'; ctx.lineWidth = 5; roundRect(ctx, -490, -52, 980, 114, 8); ctx.stroke();
        ctx.fillStyle = '#e8b830';
        ctx.beginPath(); ctx.moveTo(-60, -70); ctx.lineTo(-40, -110); ctx.lineTo(-20, -80); ctx.lineTo(0, -122); ctx.lineTo(20, -80); ctx.lineTo(40, -110); ctx.lineTo(60, -70); ctx.fill();
        [-1, 1].forEach(function (e) {
          ctx.save(); ctx.translate(e * 445, 4);
          ctx.fillStyle = '#7a5a3a'; ctx.beginPath(); ctx.arc(0, 0, 34, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = '#d8b888'; ctx.beginPath(); ctx.ellipse(0, 6, 22, 18, 0, 0, Math.PI * 2); ctx.fill();
          ctx.beginPath(); ctx.arc(-34, -4, 10, 0, Math.PI * 2); ctx.arc(34, -4, 10, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = '#1a1a1a'; ctx.fillRect(-10, -2, 6, 6); ctx.fillRect(4, -2, 6, 6);
          ctx.restore();
        });
        ctx.globalAlpha = run.alpha;
        ctx.font = 'bold 22px ' + HEAVY; ctx.textAlign = 'center'; ctx.fillStyle = '#3a2a10';
        ctx.fillText('PLUNDER BAY', 0, -84);
        if (PB.titleText) PB.titleText(ctx, (run.info.name || "Monkey King's Temple").toUpperCase(), 0, 6, 780, 80, '#ffd040', '#4a3010', 9);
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
      { t: 'box', p: [-1.35, 0.1, 0.75], s: [0.16, 1.5, 1.4], c: '#e8b830', m: 'metal' }] } };
    var PISTOL = { data: { parts: [
      { t: 'cyl', p: [0, 0.12, 0.78], s: [0.18, 1.5, 0.18], c: '#4a4e56', m: 'metal', r: [Math.PI / 2, 0, 0] },
      { t: 'box', p: [0, 0.04, 0.22], s: [0.2, 0.24, 0.9], c: '#6a3a1e' }] } };
    var bandana = function (colour) {
      return [{ t: 'sph', p: [0, 5.55, 0], s: [2.3, 1.1, 2.3], c: colour }, { t: 'box', p: [0, 5.3, -1.2], s: [0.5, 0.5, 0.4], c: colour }];
    };
    var monkeyK = function (k, x, y, z, yaw, loot) {
      var c = Math.cos(yaw), s = Math.sin(yaw);
      function P(dx, dy, dz) { return [x + dx * c + dz * s, y + dy, z - dx * s + dz * c]; }
      k.box(P(0, 1.3, 0), [1.0, 0.9, 1.7], '#7a5a3a', { r: [0, yaw, 0] });
      k.box(P(0, 1.9, 1.0), [0.85, 0.85, 0.8], '#7a5a3a', { r: [0, yaw, 0] });
      k.box(P(0, 1.8, 1.42), [0.55, 0.45, 0.1], '#d8b888', { r: [0, yaw, 0] });
      [[-0.4, 0.6], [0.4, 0.6], [-0.4, -0.6], [0.4, -0.6]].forEach(function (l) { k.box(P(l[0], 0.55, l[1]), [0.32, 1.1, 0.32], '#5a3e26', { r: [0, yaw, 0] }); });
      k.box(P(0, 2.4, -1.2), [0.2, 1.6, 0.2], '#7a5a3a', { r: [0.5, yaw, 0] });
      if (loot) {
        k.box(P(0, 3.2, 0.6), [1.6, 0.9, 1.1], '#7a4a26', { r: [0, yaw, 0] });
        k.box(P(0, 3.2, 0.6), [0.2, 0.95, 1.15], '#e8b830', { r: [0, yaw, 0], m: 'metal' });
      }
    };
    Thumbs.registerWorld('pb_monkeytemple', {
      sky: { top: '#7a90c0', horizon: '#f8d4b8', sun: [0.7, 0.2, -0.4], clouds: 0.7, tint: '#ffe8d8' },
      camera: [[30, 12, 40], [0, 9, -8], 56],
      build: function (parts, k) {
        k.box([0, -0.5, -10], [600, 1, 420], '#4e8a3a');
        // the cliffs at the island's back, hung with creepers
        for (var cl = 0; cl < 14; cl++) {
          var cx = -130 + cl * 20, ch = 30 + ((cl * 7) % 5) * 4;
          k.box([cx, ch / 2, -104 - (cl % 3) * 4], [21, ch, 14], cl % 2 ? '#4a4a46' : '#55554e');
          k.box([cx, ch + 0.6, -104 - (cl % 3) * 4], [21.4, 1.2, 14.4], '#3a6a2a');
          k.box([cx - 4, ch - 7, -96.9 - (cl % 3) * 4], [0.6, 14, 0.4], '#2e5a24');
        }
        // the moat, with lilies, and a causeway with its serpent balustrades
        k.box([0, -0.4, 20], [120, 0.8, 12], '#2a8a8a', { m: 'glass', a: 0.92 });
        [[-14, 17], [-21, 23], [13, 22], [24, 18], [-30, 21]].forEach(function (lp, i) {
          k.shape('cyl', [lp[0], 0.05, lp[1]], [2.2, 0.1, 2.2], '#3a8a3a');
          if (i % 2 === 0) k.shape('sph', [lp[0] + 0.3, 0.4, lp[1]], [0.9, 0.7, 0.9], '#f08ab8');
        });
        k.box([0, 1.0, 20], [8, 2, 12], '#c8b48c');
        k.box([-4.4, 2.6, 20], [0.8, 1.2, 12], '#988462'); k.box([4.4, 2.6, 20], [0.8, 1.2, 12], '#988462');
        k.box([-4.4, 4.2, 26], [0.8, 3, 0.8], '#988462'); k.box([4.4, 4.2, 26], [0.8, 3, 0.8], '#988462');
        // the temple-mountain's terraces, a corner spire, the King in gold
        [[30, 2], [22, 4.5], [13, 7]].forEach(function (tr, i) {
          k.box([0, tr[1] - (i ? 1.25 : 1), -16], [tr[0] * 2, i ? 2.5 : 2, tr[0] * 2], ['#b8a27a', '#c8b48c', '#b8a27a'][i]);
        });
        for (var st = 0; st < 3; st++) k.box([0, 2 + st * 0.84 + 0.42, 9 - st * 2.6], [8, 0.84, 2.6], '#a8926c');
        [[-17.5, -33.5], [17.5, -33.5], [-17.5, 1.5], [17.5, 1.5]].forEach(function (tw) {
          var y = 4.5;
          [[5, 9.6], [4, 2.4], [3, 2.4], [2, 2.4]].forEach(function (lv, i) { k.box([tw[0], y + lv[1] / 2, tw[1]], [lv[0], lv[1], lv[0]], ['#988462', '#a8926c', '#c8b48c', '#b8a27a'][i]); y += lv[1]; });
          k.shape('cone', [tw[0], y + 1.6, tw[1]], [1.6, 3.2, 1.6], '#e8b830', { m: 'metal' });
        });
        var G = '#e8b830';
        k.box([0, 8.1, -23], [8.4, 1.8, 5.6], G, { m: 'metal' });
        k.box([0, 11.0, -23.4], [5.6, 4.6, 3.8], G, { m: 'metal' });
        k.box([0, 14.4, -23.2], [3.6, 3.0, 3.2], G, { m: 'metal' });
        k.box([0, 14.0, -21.5], [2.2, 1.4, 0.4], '#f0c850', { m: 'metal' });
        k.box([-0.8, 14.8, -21.55], [0.6, 0.4, 0.1], '#ff8a3a', { m: 'neon' }); k.box([0.8, 14.8, -21.55], [0.6, 0.4, 0.1], '#ff8a3a', { m: 'neon' });
        k.box([0, 16.3, -23.2], [3.8, 0.8, 3.4], '#b88a20', { m: 'metal' });
        for (var cr = -1; cr <= 1; cr++) k.shape('cone', [cr * 1.2, 17.4, -23.2], [0.8, 1.6, 0.8], G, { m: 'metal' });
        k.box([0, 8.6, -11.5], [4.2, 2.4, 4.2], '#7a6a52');
        k.box([0, 10.6, -11.5], [1.2, 2.0, 0.9], G, { m: 'metal' });
        k.shape('cyl', [0, 22, -11.5], [2.2, 22, 2.2], '#ffcf30', { m: 'neon', a: 0.2 });
        // the troop pouring over the causeway, one off with a Corsair's chest
        monkeyK(k, 2, 2.0, 18, 2.6, true);
        monkeyK(k, -2, 2.0, 22, 2.9, false);
        monkeyK(k, 9, 2.0, 2, 1.8, false);
        monkeyK(k, -8, 4.5, -2, -1.2, false);
        monkeyK(k, 12, 0, 30, 0.6, true);
        k.player(4, 30, 3.0, { anim: 'run', time: 0.3, holding: PISTOL, wear: bandana('#c8302a'), face: 'face_angry' });
        k.player(-10, 34, 2.4, { anim: 'idle', time: 0.2, holding: CHEST, wear: bandana('#2a6ab8') });
        // two of the great rainforest trees framing it, a monkey up one
        [[34, -6, 17], [-30, 12, 19]].forEach(function (tr, i) {
          k.shape('cyl', [tr[0], tr[2] / 2, tr[1]], [1.8, tr[2], 1.8], '#b0a490');
          k.shape('cyl', [tr[0], 0.6, tr[1]], [3.6, 1.2, 3.6], '#9a8e78');
          [[0, 0, 11], [3.5, -2, 8], [-3.4, 2.4, 8.4], [1, 3.6, 7]].forEach(function (cr, j) {
            k.shape('sph', [tr[0] + cr[0], tr[2] + 1 + (j ? -0.8 : 0.6), tr[1] + cr[1]], [cr[2], cr[2] * 0.36, cr[2]], j % 2 ? '#2e6a2a' : '#3a7a32');
          });
          if (i === 0) {
            k.box([tr[0] - 2.2, tr[2] - 3.7, tr[1] + 0.6], [4.2, 0.6, 0.7], '#9a8e78', { r: [0, 0.4, 0] });
            monkeyK(k, tr[0] - 2.6, tr[2] - 3.4, tr[1] + 0.8, 2.4, false);
          }
        });
        monkeyK(k, 4.4, 3.2, 24, 2.2, false);
        // jungle, a fallen pillar, mist
        [[26, 10, 4], [-30, 14, 4.6], [34, -4, 3.6], [-26, 34, 3.4]].forEach(function (bs) {
          k.shape('sph', [bs[0], bs[2] * 0.4, bs[1]], [bs[2], bs[2] * 0.9, bs[2]], '#2e6a2a');
          k.shape('sph', [bs[0] + 1.2, bs[2] * 0.3, bs[1] - 1], [bs[2] * 0.6, bs[2] * 0.5, bs[2] * 0.6], '#3a7a32');
        });
        k.box([22, 0.8, 30], [6, 1.6, 1.8], '#a8926c');
        k.shape('sph', [0, 2, 26], [60, 3, 18], '#f4f4f0', { a: 0.25 });
      }
    });
  }
})(window);
