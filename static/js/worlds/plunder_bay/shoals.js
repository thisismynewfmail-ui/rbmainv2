/* Plunder Bay -- Waterspout Shoals (app/game/maps/events/plunder_bay/shoals.py).

   The island's own moving scenery, its arrival scene and its picture.  The
   waterspouts themselves -- the funnels, their drag, the sky closing in --
   are the twist's (static/js/worlds/plunder_bay_twists.js), which hands on
   where they are in ``PBSpouts`` ({on, list: [{id, x, z, age}]}).

     shoals_thunderheads  thunderheads standing round the horizon, flickering with
                          lightning -- darker and busier while the spouts are down
     shoals_rain          curtains of rain hanging under the far storms
     shoals_glitter       the noon sun glittering on the water
     shoals_flamingos     flamingos wading in the shallows (they take off if you
                          come splashing up)
     shoals_pelicans      pelicans circling -- one folds up and plunges in after a
                          fish, bobs up gulping, and climbs back
     shoals_rays          eagle rays and stingrays gliding over the sand
     shoals_fish          a school of reef fish round a coral head -- scattering
                          when you wade up
     shoals_turtles       a sea turtle swimming, coming up to breathe
     shoals_bell          the diving bell going down into the blue hole on its chain
                          and coming up streaming -- swinging when a spout is near
     shoals_winch         the steam winch that works it: its drum and flywheel
                          turning, steam puffing from the stack
     shoals_pump          the diver's air pump, its wheels turned by a salvager
     shoals_diver         the diver on the floor of the blue hole, plodding round in
                          his lead boots, bubbles going up -- he waves
     shoals_buoys         the channel buoys bobbing along the Gut, lights blinking,
                          a bell clanging -- and a gull riding one
     shoals_fins          sharks' fins circling the blue hole
     shoals_manowar       Portuguese men o' war drifting, their sails up
     shoals_frigatebirds  frigatebirds hanging on the wind, high up
     shoals_flags         the office's flag and the stern house's, the washing on
                          the line -- and the tiny flag on the sandcastle
     shoals_tentacle      something in the blue hole that comes up for a look when
                          nobody is near
     shoals_sleeper       a salvager asleep in his hammock, snoring -- the
                          waterspouts take his hat */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function ease(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }

  /* The diving bell's day: up, going down, at the bottom, coming up, up.
     k is how far down it is (0 up, 1 at the bottom), m which way it is
     going.  The winch works to the same clock. */
  var BELL_CYCLE = 44;
  function bellPhase(t) {
    var c = (t % BELL_CYCLE) / BELL_CYCLE;
    if (c < 0.18) return { k: 0, m: 0, c: c };
    if (c < 0.42) return { k: ease((c - 0.18) / 0.24), m: 1, c: c };
    if (c < 0.64) return { k: 1, m: 0, c: c };
    if (c < 0.88) return { k: 1 - ease((c - 0.64) / 0.24), m: -1, c: c };
    return { k: 0, m: 0, c: c };
  }

  /* Where the waterspouts are, if they are down. */
  function spoutsNow() {
    var S = global.PBSpouts;
    return S && S.on && S.list ? S.list : [];
  }
  function nearestSpout(p) {
    var best = 1e9;
    spoutsNow().forEach(function (s) { best = Math.min(best, Math.hypot(s.x - p[0], s.z - p[2])); });
    return best;
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var players = function (ctx) { return ctx && ctx.players ? ctx.players() : []; };
    var near = function (ctx, p, r) {
      var v = ctx && ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[2] - p[2]) < r);
    };
    var stormy = function (ctx) { var tw = ctx && ctx.twist ? ctx.twist() : null; return !!(tw && tw.on && tw.kind === 'spouts'); };
    var closest = function (ctx, p, r) {
      var best = null, bd = r || 1e9;
      players(ctx).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - p[0], pl.pos[2] - p[2]);
        if (d < bd) { bd = d; best = pl; }
      });
      return best;
    };
    /* The ground under (x, z), from the physics if there is any. */
    var groundAt = function (ctx, x, z, from, fallback) {
      var ph = ctx && ctx.physics ? ctx.physics() : null;
      if (!ph || !ph.rayDistance) return fallback;
      var d = ph.rayDistance([x, from, z], [0, -1, 0], 40);
      return d < 40 ? from - d : fallback;
    };

    // ------------------------------------------------------------ weather
    /* A thunderhead on the horizon: a dark flat base, the tower of cloud
       boiling up out of it, the anvil spread at the top; lightning in it
       now and then, and the thunder after. */
    Rigs.register('shoals_thunderheads', function (spec, ctx) {
      var s = spec.s || 1, seed = spec.seed || 0, flashAt = -10, boomAt = 0, bolt = [];
      // the cloud as a heap of puffs: [x, y, z, w, h, d, tone] -- the dark flat
      // base, the shaded lower body, the tower going up white, the anvil
      var puffs = [];
      var h = function (k) { return hash(seed * 17.3 + k); };
      for (var i = 0; i < 4; i++) puffs.push([(i - 1.5) * 62 + (h(i) - 0.5) * 18, 14, (h(i + 9) - 0.5) * 30, 120, 22, 86, 0]);
      for (var j = 0; j < 6; j++) {
        var r = 46 + h(j + 20) * 14;
        puffs.push([(j - 2.5) * 34 + (h(j + 30) - 0.5) * 12, 42 + h(j + 40) * 12, (h(j + 50) - 0.5) * 40, r * 2, r * 1.5, r * 2, 1]);
      }
      for (var k = 0; k < 5; k++) {
        var r2 = 40 + h(k + 60) * 12;
        puffs.push([(k - 2) * 26 + 8 + (h(k + 70) - 0.5) * 10, 88 + (k % 2) * 16, (h(k + 80) - 0.5) * 34, r2 * 2, r2 * 1.6, r2 * 2, 2]);
      }
      for (var l = 0; l < 4; l++) {
        var r3 = 34 + h(l + 90) * 10;
        puffs.push([(l - 1.5) * 22 + 18, 140 + (l % 2) * 18, (h(l + 100) - 0.5) * 26, r3 * 2, r3 * 1.6, r3 * 2, 3]);
      }
      puffs.push([64, 202, 0, 330, 30, 180, 4]);
      puffs.push([116, 211, 10, 230, 20, 128, 4]);
      var TONES = [['#6e7884', '#3e4650'], ['#b8c0c8', '#7e8892'], ['#e2e6ea', '#aab2ba'], ['#f6f8fa', '#cdd3d8'],
                   ['#eef1f4', '#c2c8ce']];
      return {
        radius: 420 * s,
        update: function (dt, t) {
          var on = stormy(ctx);
          var slot = Math.floor(t * (on ? 1.2 : 0.45) + seed * 13);
          if (slot !== this.slot) {
            this.slot = slot;
            if (hash(slot * 1.7 + seed) > (on ? 0.55 : 0.8) && t - flashAt > 1.2) {
              flashAt = t;
              bolt = [];
              var x = (hash(slot + 3) - 0.5) * 90, z = (hash(slot + 5) - 0.5) * 30;
              for (var q = 0; q <= 6; q++) {
                bolt.push([x + (hash(slot * 3 + q) - 0.5) * 16 * (q > 0 && q < 6 ? 1 : 0), 10 - q * 10 / 6 * 1.0, z + (hash(slot * 5 + q) - 0.5) * 6]);
              }
              boomAt = t + 1.4 + hash(slot) * 1.6;
            }
          }
          if (boomAt && t >= boomAt) {
            boomAt = 0;
            if (near(ctx, spec.p, 900) && ctx.sound) ctx.sound('shoals_thunder', spec.p, on ? 0.7 : 0.45);
          }
        },
        draw: function (pen, t) {
          var dark = stormy(ctx) ? 1 : 0;
          var f = frame(spec.p, seed * 0.7, s);
          var drift = Math.sin(t * 0.02 + seed) * 8;
          puffs.forEach(function (p, i) {
            var swell = p[6] === 0 || p[6] === 4 ? 1 : 1 + Math.sin(t * 0.15 + i) * 0.04;
            pen.part(f, 'sph', [p[0] + drift * (p[1] / 200), p[1], p[2]], [p[3] * swell, p[4] * swell, p[5] * swell], TONES[p[6]][dark],
                     p[6] === 4 ? { a: 0.94 } : null);
          });
          var k = t - flashAt;
          if (k < 0.3) {
            var a = (1 - k / 0.3) * (Math.sin(k * 70) > -0.2 ? 1 : 0.35);
            pen.part(f, 'sph', [0, 30, 0], [170, 46, 110], '#dfe8ff', { m: 'neon', a: a * 0.4 });
            for (var b2 = 0; b2 < bolt.length - 1; b2++) {
              pen.rod(point(f, [bolt[b2][0], bolt[b2][1], bolt[b2][2]]), point(f, [bolt[b2 + 1][0], bolt[b2 + 1][1], bolt[b2 + 1][2]]),
                      1.4 * s, '#f4f8ff', { m: 'neon', a: a }, 'box');
            }
          }
        }
      };
    });

    /* Rain hanging in curtains under a storm out at sea. */
    Rigs.register('shoals_rain', function (spec) {
      var W = spec.w || 90, seed = spec.seed || 0;
      return {
        radius: W + 220,
        draw: function (pen, t) {
          var f = frame(spec.p, seed + Math.sin(t * 0.03 + seed) * 0.2, 1);
          for (var i = 0; i < 7; i++) {
            var u = i / 6 - 0.5, sway = Math.sin(t * 0.4 + i + seed) * 6, h = 48 + hash(seed + i) * 10;
            pen.part(f, 'box', [u * W + sway, h / 2 - 2, (hash(i * 3 + seed) - 0.5) * 30], [W / 6 * 1.15, h, 4], '#8a98a8',
                     { a: 0.15 + 0.06 * Math.sin(t * 0.7 + i) });
          }
          for (var j = 0; j < 26; j++) {
            var x = (hash(j + seed * 5) - 0.5) * W, z = (hash(j * 7 + seed) - 0.5) * 30;
            var y = 46 - ((t * 34 + hash(j * 3) * 46) % 46);
            pen.part(f, 'box', [x + y * 0.06, y, z], [0.7, 8, 0.7], '#c8d4e0', { a: 0.32 });
          }
        }
      };
    });

    /* The noon sun glittering on the water: points of light that come and
       go. */
    Rigs.register('shoals_glitter', function (spec) {
      var R = spec.r || 30, seed = spec.seed || 0, n = 22;
      return {
        radius: R + 70,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0, 1);
          for (var i = 0; i < n; i++) {
            var ph = t * (0.7 + hash(i + seed) * 0.8) + hash(i * 5 + seed) * 10;
            var cyc = Math.floor(ph), k = ph - cyc;
            var a = Math.sin(k * Math.PI);
            a = a * a;
            if (a < 0.05) continue;
            var x = (hash(cyc * 13.1 + i + seed) - 0.5) * 2 * R, z = (hash(cyc * 7.7 + i * 3 + seed) - 0.5) * 2 * R;
            var sz = 0.5 + hash(i * 11 + seed) * 0.9;
            pen.part(f, 'box', [x, 0.04, z], [sz * 2.2, 0.05, sz * 0.5], '#ffffff', { m: 'neon', a: a * 0.9 });
            pen.part(f, 'box', [x, 0.04, z], [sz * 0.5, 0.05, sz * 1.6], '#fffbe8', { m: 'neon', a: a * 0.6 });
          }
        }
      };
    });

    // ------------------------------------------------------------ birds
    /* Flamingos wading in the shallows, heads down in the water. */
    Rigs.register('shoals_flamingos', function (spec, ctx) {
      var F = global.Fauna;
      if (!F || !F.Flock) return { radius: 1, draw: function () {} };
      return F.Flock(spec, ctx, { kind: 'flamingo', mode: 'perch', n: spec.n || 7, r: spec.r || 7, y: spec.p[1] });
    });

    /* Pelicans circling the shoals; now and then one folds its wings and
       plunges in, bobs up gulping, and climbs back to the others. */
    Rigs.register('shoals_pelicans', function (spec, ctx) {
      var F = global.Fauna, n = spec.n || 3, R = spec.r || 40, seed = spec.seed || 0, CYCLE = 24;
      var water = function () { return ctx && ctx.water ? ctx.water() : -1; };
      var birds = [];
      for (var i = 0; i < n; i++) birds.push({ A: F ? F.bird('pelican', 400 + seed * 10 + i) : null, S: {}, splashAt: -10 });
      function circle(a, y) { return [spec.p[0] + Math.cos(a) * R, y, spec.p[2] + Math.sin(a) * R]; }
      return {
        radius: R + 60,
        draw: function (pen, t) {
          if (!F) return;
          var lod = F.lod(pen, spec.p);
          if (lod < 0) return;
          var w = water();
          birds.forEach(function (b, i) {
            var off = i * 7.3 + seed * 3, speed = 0.11;
            var tt = t + off, c = Math.floor(tt / CYCLE), ph = (tt - c * CYCLE) / CYCLE;
            var base = i * TAU / n + seed;
            var aOf = function (time) { return base + (time - off) * speed; };
            var pos, mode = 'fly', o = {};
            var ty = spec.p[1] + Math.sin(t * 0.3 + i) * 2;
            if (ph < 0.62 || i % 2) {
              pos = circle(aOf(t), ty);
            } else {
              var tDive = c * CYCLE + 0.62 * CYCLE - off, tEnd = (c + 1) * CYCLE - off;
              var a0 = aOf(tDive), d0 = circle(a0, spec.p[1]);
              var fwd = [-Math.sin(a0), Math.cos(a0)];
              var hit = [d0[0] + fwd[0] * 9, w + 0.2, d0[2] + fwd[1] * 9];
              if (ph < 0.7) {
                var k = (ph - 0.62) / 0.08;
                pos = [lerp(d0[0], hit[0], k), lerp(d0[1], hit[1], k * k), lerp(d0[2], hit[2], k)];
                o.spread = 0.2; o.glide = 1;
              } else if (ph < 0.86) {
                pos = [hit[0], w - 0.2 + Math.sin(t * 2) * 0.1, hit[2]];
                mode = 'swim'; o.gulp = Math.max(0, Math.sin((ph - 0.7) / 0.16 * TAU * 2));
                if (b.splashAt < tDive) b.splashAt = tDive + 0.08 * CYCLE;
              } else {
                var e = ease((ph - 0.86) / 0.14), back = circle(aOf(tEnd), spec.p[1]);
                pos = [lerp(hit[0], back[0], e), lerp(hit[1], back[1], Math.sqrt(e)), lerp(hit[2], back[2], e)];
              }
              var since = t - b.splashAt;
              if (since >= 0 && since < 0.8) {
                for (var s = 0; s < 6; s++) {
                  var sa = s * TAU / 6;
                  pen.part(frame(hit, 0, 1), 'sph', [Math.cos(sa) * (0.6 + since * 3), 0.3 + Math.sin(since * 4) * 1.2, Math.sin(sa) * (0.6 + since * 3)],
                           [0.8, 1.2, 0.8], '#ffffff', { a: 0.8 * (1 - since / 0.8) });
                }
              }
            }
            F.place(b.A, b.S, pos, t, mode, o);
            F.draw(pen, b.A, b.S, t, lod);
          });
        }
      };
    });

    /* Frigatebirds hanging on the wind high over the shoals, never a
       wingbeat: black, crooked wings, forked tails -- a male with his red
       pouch blown up. */
    Rigs.register('shoals_frigatebirds', function (spec) {
      var n = spec.n || 3, R = spec.r || 100, seed = spec.seed || 0;
      return {
        radius: R + 80,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = t * (0.05 + i * 0.008) + i * TAU / n + seed;
            var r = R * (0.7 + 0.3 * Math.sin(t * 0.05 + i));
            var y = spec.p[1] + Math.sin(t * 0.2 + i * 2) * 6;
            var f = child(frame([spec.p[0] + Math.cos(a) * r, y, spec.p[2] + Math.sin(a) * r], Math.atan2(-Math.sin(a), Math.cos(a)), 1.7),
                          [0, 0, 0], 0, 0, -0.3);
            var flex = Math.sin(t * 0.9 + i) * 0.08;
            pen.part(f, 'box', [0, 0, 0], [0.5, 0.45, 2.2], '#16161a');
            pen.part(f, 'box', [0, 0.05, 1.4], [0.3, 0.3, 0.6], '#1e1e22');
            pen.part(f, 'box', [0, 0, 2.0], [0.14, 0.14, 0.8], '#8a8a90');
            if (i === 0) pen.part(f, 'sph', [0, -0.35, 1.2], [0.7, 0.7, 0.8], '#e8302a');
            [-1, 1].forEach(function (e) {
              var w1 = child(f, [e * 0.25, 0, 0.2], 0, 0, e * (0.25 + flex));
              pen.part(w1, 'box', [e * 1.2, 0, 0], [2.4, 0.12, 0.8], '#1a1a1e');
              var w2 = child(w1, [e * 2.4, 0, 0], 0, e * 0.35, -e * (0.45 + flex));
              pen.part(w2, 'box', [e * 1.2, 0, -0.2], [2.4, 0.1, 0.55], '#1a1a1e');
              pen.part(f, 'box', [e * 0.25, 0, -1.6], [0.1, 0.06, 1.4], '#16161a', { ry: e * 0.3 });
            });
          }
        }
      };
    });

    // ----------------------------------------------------------- in the sea
    /* Eagle rays and stingrays gliding over the sand, wings rippling. */
    Rigs.register('shoals_rays', function (spec) {
      var R = spec.r || 14, seed = spec.seed || 0, n = 2 + (seed % 2);
      return {
        radius: R + 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var sp = 0.14 + i * 0.03;
            var path = function (time) {
              var a = time * sp + i * TAU / n + seed;
              return [Math.sin(a) * R * (0.7 + 0.3 * Math.cos(a * 0.5 + i)), Math.sin(a * 2) * R * 0.5];
            };
            var q = path(t), q2 = path(t + 0.1);
            var f = frame([spec.p[0] + q[0], spec.p[1] + Math.sin(t * 0.8 + i) * 0.3, spec.p[2] + q[1]],
                          Math.atan2(q2[0] - q[0], q2[1] - q[1]), 1 + i * 0.15);
            var flap = Math.sin(t * 2.2 + i * 1.7) * 0.32;
            var eagle = (i + seed) % 2 === 0;
            var col = eagle ? '#2e2e3a' : '#7a6a52';
            pen.part(f, 'box', [0, 0, 0], [1.8, 0.35, 2.4], col);
            pen.part(f, 'box', [0, 0.16, 1.4], [0.9, 0.22, 0.7], col);
            [-1, 1].forEach(function (e) {
              var w = child(f, [e * 0.8, 0, 0], 0, 0, e * flap);
              pen.part(w, 'box', [e * 1.3, 0, -0.2], [2.6, 0.18, 1.7], col, { ry: e * 0.35 });
              var tip = child(w, [e * 2.5, 0, -0.5], 0, 0, e * flap * 0.7);
              pen.part(tip, 'box', [e * 0.6, 0, 0], [1.3, 0.12, 0.8], col, { ry: e * 0.6 });
              if (eagle && pen.near) {
                for (var s = 0; s < 3; s++) {
                  pen.part(w, 'box', [e * (0.6 + s * 0.7), 0.1, -0.1 - (s % 2) * 0.5], [0.24, 0.04, 0.24], '#f2f2ea');
                }
              }
            });
            pen.part(f, 'box', [0, 0, -2.8], [0.12, 0.12, 3.8], '#1e1e24', { ry: Math.sin(t * 3 + i) * 0.15 });
          }
        }
      };
    });

    /* A school of reef fish round a coral head, wheeling -- and scattering
       wide when anybody wades up. */
    Rigs.register('shoals_fish', function (spec, ctx) {
      var n = spec.n || 12, R = spec.r || 5, seed = spec.seed || 0, scared = -10;
      var COLS = seed % 2 ? ['#f2d040', '#3a8ad8', '#f2f2f0'] : ['#4aa8e8', '#f08a3a', '#f2d040'];
      return {
        radius: R + 30,
        update: function (dt, t) {
          if (closest(ctx, spec.p, R + 5)) scared = t;
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var fright = clamp(1 - (t - scared) / 3, 0, 1);
          var spin = 0.9 + fright * 2.4;
          for (var i = 0; i < n; i++) {
            var a = t * spin * (1 + (i % 3) * 0.12) + i * TAU / n * 0.7 + seed;
            var r = R * (0.5 + 0.5 * hash(i + seed)) * (1 + fright * 1.8);
            var x = Math.cos(a) * r + Math.sin(t * 2.3 + i) * 0.5, z = Math.sin(a) * r;
            var y = spec.p[1] + Math.sin(t * 1.7 + i * 1.3) * 0.5 + (i % 3) * 0.3;
            var f = frame([spec.p[0] + x, y, spec.p[2] + z], Math.atan2(-Math.sin(a), Math.cos(a)), 1);
            var col = COLS[i % COLS.length];
            pen.part(f, 'box', [0, 0, 0], [0.22, 0.55, 0.9], col);
            pen.part(f, 'box', [0, 0, -0.62], [0.08, 0.45, 0.35], col, { ry: Math.sin(t * 14 + i) * 0.5 });
            pen.part(f, 'box', [0, 0.32, 0], [0.06, 0.18, 0.5], col);
          }
        }
      };
    });

    /* A green turtle paddling round, coming up for a breath now and then. */
    Rigs.register('shoals_turtles', function (spec, ctx) {
      var R = spec.r || 12, seed = spec.seed || 0, CYCLE = 22;
      return {
        radius: R + 40,
        draw: function (pen, t) {
          var path = function (time) { var a = time * 0.07 + seed * 2; return [Math.cos(a) * R, Math.sin(a * 1.3) * R * 0.7]; };
          var q = path(t), q2 = path(t + 0.2);
          var ph = ((t + seed * 5) % CYCLE) / CYCLE;
          var surf = clamp(Math.sin(ph * TAU) * 2.2 - 1.2, 0, 1);
          var y = spec.p[1] + surf * 1.05;
          var f = child(frame([spec.p[0] + q[0], y, spec.p[2] + q[1]], Math.atan2(q2[0] - q[0], q2[1] - q[1]), 1.2), [0, 0, 0],
                        -surf * 0.25, 0, Math.sin(t * 0.8) * 0.08);
          var stroke = Math.sin(t * 1.6 + seed);
          pen.part(f, 'sph', [0, 0, 0], [2.4, 0.9, 3.0], '#5a6a32');
          if (pen.near) {
            [[0, 0.38, 0.5], [-0.6, 0.3, -0.3], [0.6, 0.3, -0.3], [0, 0.34, -0.9]].forEach(function (s) {
              pen.part(f, 'box', s, [0.6, 0.1, 0.6], '#4a5a28');
            });
          }
          pen.part(f, 'sph', [0, -0.15, 0], [2.2, 0.5, 2.8], '#c8b878');
          pen.part(f, 'sph', [0, 0.1, 1.85], [0.75, 0.6, 0.9], '#7a8a52');
          [-1, 1].forEach(function (e) {
            pen.part(child(f, [e * 1.0, 0, 0.8], 0, e * (0.5 + stroke * 0.45), e * 0.2), 'box', [e * 0.8, 0, 0], [1.8, 0.14, 0.55], '#6a7a42');
            pen.part(child(f, [e * 0.8, 0, -1.1], 0, e * (0.9 - stroke * 0.3), 0), 'box', [e * 0.35, 0, -0.2], [0.7, 0.12, 0.5], '#6a7a42');
          });
          if (surf > 0.85) {
            var k = (surf - 0.85) / 0.15;
            pen.part(f, 'sph', [0, 0.9 + k, 2.0], [0.8 + k, 0.6 + k, 0.8 + k], '#f2f6f8', { a: 0.4 * (1 - k * 0.5) });
          }
        }
      };
    });

    /* Sharks' fins circling over the blue hole: a fin and a wake, the tail
       sweeping behind it; now and then it goes down and comes up again. */
    Rigs.register('shoals_fins', function (spec, ctx) {
      var R = spec.r || 12, seed = spec.seed || 0;
      return {
        radius: R + 40,
        draw: function (pen, t) {
          var w = ctx && ctx.water ? ctx.water() : spec.p[1];
          var sp = 0.2 + seed * 0.05, a = t * sp + seed * 3;
          var ph = ((t + seed * 7) % 17) / 17;
          var dip = ph > 0.8 ? Math.sin((ph - 0.8) / 0.2 * Math.PI) * 1.8 : 0;
          var x = spec.p[0] + Math.cos(a) * R, z = spec.p[2] + Math.sin(a) * R;
          var f = frame([x, w - dip, z], Math.atan2(-Math.sin(a), Math.cos(a)), 1);
          pen.part(f, 'box', [0, 0.25, 0], [0.22, 0.5, 1.6], '#4a5258');
          pen.part(f, 'box', [0, 0.7, -0.25], [0.2, 0.5, 1.1], '#4a5258');
          pen.part(f, 'box', [0, 1.15, -0.5], [0.18, 0.45, 0.6], '#4a5258');
          pen.part(f, 'box', [0, 1.45, -0.7], [0.14, 0.25, 0.25], '#3e464c');
          var sweep = Math.sin(t * 3 + seed) * 0.35;
          pen.part(f, 'box', [Math.sin(sweep) * 1.2, 0.3, -3.6], [0.16, 0.6, 0.7], '#4a5258', { ry: sweep });
          if (dip < 0.6) {
            [-1, 1].forEach(function (e) {
              pen.part(f, 'box', [e * 0.9, 0.05, -1.8], [0.2, 0.06, 3.0], '#ffffff', { ry: e * 0.4, a: 0.55 });
            });
            pen.part(f, 'sph', [0, 0.06, 0.6], [0.9, 0.2, 0.9], '#ffffff', { a: 0.6 });
          }
        }
      };
    });

    /* Portuguese men o' war: blue floats with their pink sails up, drifting,
       their tentacles trailing down. */
    Rigs.register('shoals_manowar', function (spec, ctx) {
      var R = spec.r || 10, seed = spec.seed || 0;
      return {
        radius: R + 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var w = ctx && ctx.water ? ctx.water() : spec.p[1];
          for (var i = 0; i < 4; i++) {
            var a = t * 0.04 + i * TAU / 4 + seed;
            var x = spec.p[0] + Math.cos(a) * R * (0.5 + hash(i + seed) * 0.5), z = spec.p[2] + Math.sin(a * 1.2) * R * 0.6;
            var f = child(frame([x, w + 0.25 + Math.sin(t * 1.3 + i) * 0.1, z], a * 0.5 + i, 0.8 + hash(i * 3 + seed) * 0.4), [0, 0, 0],
                          Math.sin(t * 0.9 + i) * 0.1, 0, Math.sin(t * 1.1 + i) * 0.12);
            pen.part(f, 'sph', [0, 0, 0], [0.9, 0.7, 1.9], '#9ab8ff', { a: 0.65 });
            pen.part(f, 'box', [0, 0.45, 0], [0.1, 0.5, 1.4], '#e08ac8', { a: 0.75 });
            for (var k = 0; k < 5; k++) {
              var hz = (k - 2) * 0.3, len = 2.4 + hash(i * 7 + k) * 2.4;
              pen.part(f, 'box', [Math.sin(t * 1.4 + k + i) * 0.3, -0.3 - len / 2, hz], [0.08, len, 0.08], '#6a8aff', { a: 0.55 });
            }
          }
        }
      };
    });

    // ----------------------------------------------------------- the salvage
    /* The diving bell: brass, with its portholes, hanging from the boom's
       end on its chain.  It goes down into the blue hole, sits at the
       bottom breathing bubbles up, and comes up streaming; it swings when
       a waterspout passes near. */
    Rigs.register('shoals_bell', function (spec, ctx) {
      var water = spec.water !== undefined ? spec.water : -1, depth = spec.depth !== undefined ? spec.depth : -11;
      var lastM = 0, lastK = 0, swing = 0;
      return {
        radius: 60,
        update: function (dt, t) {
          var b = bellPhase(t);
          if (b.m !== lastM) {
            if (b.m !== 0 && near(ctx, spec.p, 90) && ctx.sound) ctx.sound('shoals_chain', spec.p, 0.6);
            if (b.m === 0 && lastM === -1 && near(ctx, spec.p, 90) && ctx.sound) ctx.sound('shoals_bellclang', spec.p, 0.7);
            lastM = b.m;
          }
          var d = nearestSpout(spec.p);
          swing = lerp(swing, d < 50 ? (1 - d / 50) : 0, Math.min(1, dt * 0.8));
          lastK = b.k;
        },
        draw: function (pen, t) {
          var b = bellPhase(t);
          var bottom = lerp(water + 2.4, depth, b.k);
          var top = bottom + 3.8;
          var L = spec.p[1] - top;
          var th = Math.sin(t * 1.3) * (0.03 + swing * 0.16), th2 = Math.cos(t * 1.1) * swing * 0.1;
          var bx = spec.p[0] + Math.sin(th) * L, bz = spec.p[2] + Math.sin(th2) * L;
          // the block at the boom's end, its sheave turning as the chain runs
          var tip = frame(spec.p, 0, 1);
          pen.part(tip, 'box', [0, 0.3, 0], [1.5, 1.2, 1.5], '#3a3a40', { m: 'metal' });
          pen.part(tip, 'cyl', [0, 0.3, 0], [1.2, 0.4, 1.2], '#6a6a70', { m: 'metal', rx: Math.PI / 2, ry: t * b.m * 3 });
          pen.rod([spec.p[0], spec.p[1] - 0.3, spec.p[2]], [bx, top + 0.6, bz], 0.3, '#4a4a50', { m: 'metal' });
          var f = child(frame([bx, bottom, bz], 0, 1), [0, 0, 0], th2, 0, -th);
          pen.part(f, 'cyl', [0, 0.25, 0], [3.9, 0.5, 3.9], '#a8802a', { m: 'metal' });
          pen.part(f, 'cyl', [0, 1.1, 0], [3.6, 1.3, 3.6], '#c8a040', { m: 'metal' });
          pen.part(f, 'cyl', [0, 2.2, 0], [3.1, 1.0, 3.1], '#c8a040', { m: 'metal' });
          pen.part(f, 'cyl', [0, 3.0, 0], [2.5, 0.7, 2.5], '#b8902e', { m: 'metal' });
          pen.part(f, 'sph', [0, 3.4, 0], [2.3, 1.2, 2.3], '#c8a040', { m: 'metal' });
          pen.part(f, 'torus', [0, 4.1, 0], [0.9, 0.3, 0.9], '#4a4a50', { m: 'metal', rx: Math.PI / 2 });
          for (var p = 0; p < 3; p++) {
            var a = p * TAU / 3;
            pen.part(f, 'sph', [Math.cos(a) * 1.75, 1.3, Math.sin(a) * 1.75], [0.7, 0.7, 0.4], '#2a4a5a', { m: 'glass', ry: -a + Math.PI / 2 });
            pen.part(f, 'torus', [Math.cos(a) * 1.78, 1.3, Math.sin(a) * 1.78], [0.8, 0.2, 0.8], '#8a6a20', { m: 'metal', rx: Math.PI / 2, ry: -a + Math.PI / 2 });
          }
          // under the water: its breath going up; coming out: streaming
          if (top < water) {
            for (var q = 0; q < 7; q++) {
              var u = ((t * 0.55 + q / 7) % 1), y = lerp(top + 0.4, water, u);
              pen.part(frame([bx + Math.sin(t * 2 + q) * 0.5, y, bz + Math.cos(t * 1.7 + q) * 0.5], 0, 1), 'sph', [0, 0, 0],
                       [0.35 + u * 0.4, 0.35 + u * 0.4, 0.35 + u * 0.4], '#e8f8ff', { a: 0.7 });
            }
            pen.part(frame([bx, water + 0.05, bz], 0, 1), 'torus', [0, 0, 0], [2.4 + Math.sin(t * 3) * 0.3, 0.2, 2.4], '#ffffff', { a: 0.5 });
          } else if (b.c > 0.86 && b.c < 0.98) {
            for (var d = 0; d < 6; d++) {
              var da = d * TAU / 6, du = ((t * 1.6 + d * 0.37) % 1);
              pen.part(frame([bx + Math.cos(da) * 1.8, bottom - du * 2.2, bz + Math.sin(da) * 1.8], 0, 1), 'box', [0, 0, 0],
                       [0.14, 0.5, 0.14], '#d8f0ff', { a: 0.7 * (1 - du) });
            }
          }
          if (Math.abs(bottom - water) < 0.8 && b.m !== 0) {
            pen.part(frame([bx, water + 0.1, bz], 0, 1), 'torus', [0, 0, 0], [3.6, 0.4, 3.6], '#ffffff', { a: 0.7 });
          }
        }
      };
    });

    /* The steam winch that works the bell: its drum turning (one way down,
       the other up), the flywheel spinning, the piston going, steam puffing
       out of the stack. */
    Rigs.register('shoals_winch', function (spec, ctx) {
      var puffs = [], lastPuff = 0, chuffAt = 0;
      return {
        radius: 40,
        update: function (dt, t) {
          var b = bellPhase(t);
          var every = b.m !== 0 ? 0.28 : 2.2;
          if (t - lastPuff > every) {
            lastPuff = t;
            puffs.push({ t0: t, big: b.m !== 0 ? 1 : 0.5, dx: (hash(t) - 0.5) * 0.6 });
            if (puffs.length > 14) puffs.shift();
          }
          if (b.m !== 0 && t - chuffAt > 0.56 && near(ctx, spec.p, 36) && ctx.sound) { chuffAt = t; ctx.sound('shoals_chuff', spec.p, 0.35); }
        },
        draw: function (pen, t) {
          var b = bellPhase(t);
          var turn = (t % BELL_CYCLE) * 0;
          var ang = b.m === 0 ? 0 : t * 4 * b.m;
          var f = frame(spec.p, 0, 1);
          if (pen.near) {
            // the drum, the chain wound on it
            var drum = child(f, [1.0, 1.7, 0], ang, 0, 0);
            pen.part(drum, 'cyl', [0, 0, 0], [1.6, 2.6, 1.6], '#4a4a50', { m: 'metal', rz: Math.PI / 2 });
            pen.part(drum, 'cyl', [0, 0, 0], [1.75, 1.6, 1.75], '#2a2a2e', { m: 'metal', rz: Math.PI / 2 });
            for (var s = 0; s < 4; s++) {
              pen.part(drum, 'box', [1.35, 0, 0], [0.16, 2.3, 0.3], '#6a6a70', { m: 'metal', rx: s * Math.PI / 4 });
              pen.part(drum, 'box', [-1.35, 0, 0], [0.16, 2.3, 0.3], '#6a6a70', { m: 'metal', rx: s * Math.PI / 4 });
            }
            // the flywheel and the piston driving it
            var wheel = child(f, [-1.4, 2.0, 0.6], ang * 2.2, 0, 0);
            pen.part(wheel, 'torus', [0, 0, 0], [2.6, 0.3, 2.6], '#3a3a40', { m: 'metal', rz: Math.PI / 2 });
            for (var k = 0; k < 3; k++) pen.part(wheel, 'box', [0, 0, 0], [0.16, 2.4, 0.2], '#5a5a60', { m: 'metal', rx: k * Math.PI / 3 });
            var crank = ang * 2.2;
            pen.part(f, 'box', [-1.4, 2.0 + Math.sin(crank) * 0.5, 2.0 + Math.cos(crank) * 0.4], [0.4, 0.4, 1.8], '#8a8a90', { m: 'metal' });
            pen.part(f, 'cyl', [-1.4, 2.0, 3.2], [0.9, 1.6, 0.9], '#c8a040', { m: 'metal', rx: Math.PI / 2 });
            // the gauge on the boiler, its needle trembling
            pen.part(f, 'cyl', [-2.0, 3.4, -0.2], [0.7, 0.12, 0.7], '#f2ece0', { rx: Math.PI / 2 });
            pen.part(f, 'box', [-2.0, 3.4, -0.1], [0.06, 0.32, 0.04], '#c8302a', { rz: 0.4 + Math.sin(t * 7) * 0.1 + b.k * 0.6 });
          }
          // steam out of the stack, up through the roof
          var stack = [spec.p[0] - 3.2, spec.p[1] + 11.0, spec.p[2] - 0.6];
          puffs.forEach(function (p) {
            var u = (t - p.t0) / 2.6;
            if (u < 0 || u > 1) return;
            var sz = (0.8 + u * 3.2) * p.big;
            pen.part(frame([stack[0] + p.dx + u * 1.5, stack[1] + u * 6, stack[2] + u * 0.6], 0, 1), 'sph', [0, 0, 0], [sz, sz * 0.8, sz],
                     '#f4f6f8', { a: 0.55 * (1 - u) });
          });
          void turn;
        }
      };
    });

    /* Somebody: one of the map's mannequins (static/js/game/mannequin.js),
       or nobody without them. */
    var person = function (pen, f, o) { var M = global.Mannequin; return M && o ? M.draw(pen, f, o) : null; };
    var trunkAim = function (f, o, p) { var F = global.PBFolk; return F ? F.toTrunk(F.trunk(f, o), p) : [0, 0, 1]; };
    var SALVAGER = { hat: 'straw', band: '#c8402a', kit: ['neckerchief'] };

    /* The diver's air pump on its bench: the wheels going round, the gauge's
       needle trembling -- and a salvager in a straw hat beside the bench
       keeping the near wheel turning, hand over hand on its rim, leaning
       into it. */
    Rigs.register('shoals_pump', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0, 1);
          var ang = t * 3.0;
          pen.part(f, 'box', [0, 0.8, 0], [1.6, 1.6, 1.0], '#a8302a');
          pen.part(f, 'box', [0, 1.65, 0], [1.7, 0.1, 1.1], '#c8a040', { m: 'metal' });
          pen.part(f, 'cyl', [0, 1.2, 0.52], [0.6, 0.08, 0.6], '#f2ece0', { rx: Math.PI / 2 });
          pen.part(f, 'box', [0, 1.2, 0.56], [0.05, 0.26, 0.03], '#1a1a1a', { rz: Math.sin(t * 6) * 0.25 + 0.3 });
          [-1, 1].forEach(function (e) {
            var w = child(f, [e * 1.0, 1.0, 0], ang, 0, 0);
            pen.part(w, 'torus', [0, 0, 0], [2.0, 0.24, 2.0], '#3a3a40', { m: 'metal', rz: Math.PI / 2 });
            pen.part(w, 'box', [0, 0, 0], [0.12, 1.9, 0.16], '#5a5a60', { m: 'metal' });
            pen.part(w, 'box', [0, 0, 0], [0.12, 0.16, 1.9], '#5a5a60', { m: 'metal' });
            pen.part(w, 'box', [e * 0.3, 0.85, 0], [0.5, 0.14, 0.14], '#6a4a2a');
          });
          var M = global.Mannequin;
          if (!M) return;
          // beside the bench (it ends 2.1 out from the pump), facing the near
          // wheel; his hands take the rim near its top turn about, each
          // riding it over and coming back for the next
          var me = frame([spec.p[0] + 2.85, spec.p[1] - 1.0, spec.p[2]], -Math.PI / 2, 1);
          var o = M.merge(M.idle(t, 5), SALVAGER, { t: t, lean: 0.3 + Math.sin(ang * 2) * 0.04, nod: 0.35,
                                                   hat: global.PBFolk ? global.PBFolk.HATS.straw : 'boater' });
          var c = [spec.p[0] + 1.14, spec.p[1] + 1.0, spec.p[2]];
          var cyc = ((ang / 2.0) % 1 + 1) % 1;
          [['aimR', 0, -1], ['aimL', 0.5, 1]].forEach(function (h) {
            var u = (cyc + h[1]) % 1, th, off = 0;
            if (u < 0.5) th = h[2] > 0 ? u / 0.5 * 0.95 : -0.95 + u / 0.5 * 0.95;   // riding the rim over
            else { th = h[2] > 0 ? 0.95 - (u - 0.5) / 0.5 * 0.95 : -(u - 0.5) / 0.5 * 0.95; off = Math.sin((u - 0.5) / 0.5 * Math.PI) * 0.35; }
            o[h[0]] = trunkAim(me, o, [c[0] + off, c[1] + Math.cos(th) * 1.0 + off * 0.5, c[2] + Math.sin(th) * 1.0]);
          });
          person(pen, me, o);
        }
      };
    });

    /* The diver down on the floor of the blue hole: the brass helmet over
       his head and its corselet on his shoulders, a belt of lead weights,
       plodding round in his lead boots looking about, bubbles going up --
       and his hose all the way up to the pump.  He waves if you come down to
       see him. */
    Rigs.register('shoals_diver', function (spec, ctx) {
      var R = spec.r || 3.6, hose = spec.hose_p || [spec.p[0] + 14, -1, spec.p[2] + 15];
      var feet = {};
      return {
        radius: 60,
        draw: function (pen, t) {
          var w = ctx && ctx.water ? ctx.water() : -1;
          var a = t * 0.18;
          var x = spec.p[0] + Math.cos(a) * R, z = spec.p[2] + Math.sin(a) * R;
          var key = Math.round(x * 2) + ':' + Math.round(z * 2);
          if (feet[key] === undefined) feet[key] = groundAt(ctx, x, z, w - 0.5, spec.p[1]);
          var y = feet[key];
          var f = frame([x, y, z], Math.atan2(-Math.sin(a), Math.cos(a)), 1);
          var v = closest(ctx, [x, y, z], 12);
          var wave = v && v.pos[1] < w ? Math.sin(t * 8) : null;
          var M = global.Mannequin, fr = null;
          if (M && pen.near) {
            // slow heavy strides in the lead boots, matched to the ground he
            // covers (the circle's arc)
            var o = M.merge(M.walk(a * R / (8 * Math.sin(0.3)) * TAU, 0.3), { t: t, hat: global.PBFolk ? global.PBFolk.HATS.diving : 'hardhat',
                            turn: Math.sin(t * 0.5) * 0.5, lean: 0.08 });
            if (wave !== null) { o.ra = -2.6 + wave * 0.15; o.rx = 0.3 + wave * 0.3; }
            fr = person(pen, f, o);
            if (fr) {
              var T = fr.trunk;
              pen.part(T, 'rbox', [0, 1.98, 0], [2.3, 0.42, 1.5], '#c8a040', { m: 'metal' });
              for (var bq = 0; bq < 4; bq++) {
                pen.part(T, 'sph', [(bq % 2 ? 0.8 : -0.8), 2.0, (bq < 2 ? 0.7 : -0.7)], [0.16, 0.16, 0.16], '#8a6a20', { m: 'metal' });
              }
              pen.part(fr.pelvis, 'box', [0, 0.25, 0], [2.1, 0.32, 1.2], '#4a4a50', { m: 'metal' });
            }
          }
          var helm = fr ? point(fr.top, [0, 0.4, -0.3]) : point(f, [0, 5.8, 0]);
          // his breath going up to the surface
          for (var q = 0; q < 8; q++) {
            var u = ((t * 0.45 + q / 8) % 1), by = lerp(helm[1], w, u);
            if (by > w - 0.1) continue;
            var sz = 0.3 + u * 0.5;
            pen.part(frame([helm[0] + Math.sin(t * 2 + q) * 0.6 * u, by, helm[2] + Math.cos(t * 1.7 + q) * 0.6 * u], 0, 1), 'sph', [0, 0, 0],
                     [sz, sz, sz], '#e8f8ff', { a: 0.65 });
          }
          // the hose: up from his helmet, along the top of the water, to the pump
          var bend = [helm[0] * 0.4 + hose[0] * 0.6, w - 0.6, helm[2] * 0.4 + hose[2] * 0.6];
          pen.rod(helm, [helm[0], w - 0.8, helm[2]], 0.26, '#2a2a2a');
          pen.rod([helm[0], w - 0.8, helm[2]], bend, 0.26, '#2a2a2a');
          pen.rod(bend, hose, 0.26, '#2a2a2a');
        }
      };
    });

    /* A channel buoy, bobbing and nodding: a red can or a green cone, its
       light blinking -- a bell in a cage on some, clanging as it rolls --
       and a gull riding one of them. */
    Rigs.register('shoals_buoys', function (spec, ctx) {
      var red = !!spec.red, seed = spec.seed || 0, lastRoll = 0, gull = null, S = {};
      var F = global.Fauna;
      if (F && seed === 2) gull = F.bird('gull', 77);
      return {
        radius: 40,
        update: function (dt, t) {
          if (!spec.bell) return;
          var roll = Math.sin(t * 1.3 + seed);
          if ((roll > 0) !== (lastRoll > 0) && Math.abs(roll - lastRoll) > 0 && near(ctx, spec.p, 60) && ctx.sound && hash(Math.floor(t) + seed) > 0.4) {
            ctx.sound('shoals_buoybell', spec.p, 0.4);
          }
          lastRoll = roll;
        },
        draw: function (pen, t) {
          var w = ctx && ctx.water ? ctx.water() : spec.p[1];
          var bob = Math.sin(t * 1.7 + seed) * 0.25;
          var f = child(frame([spec.p[0], w + bob - 0.4, spec.p[2]], seed, 1), [0, 0, 0],
                        Math.sin(t * 1.3 + seed) * 0.14, 0, Math.cos(t * 1.1 + seed) * 0.12);
          var col = red ? '#c8302a' : '#2a8a4a';
          pen.part(f, 'cyl', [0, 0.4, 0], [2.6, 1.4, 2.6], col);
          pen.part(f, 'cyl', [0, 1.0, 0], [2.7, 0.3, 2.7], '#f2f2ea');
          if (spec.bell) {
            for (var k = 0; k < 4; k++) {
              var a = k * TAU / 4 + 0.4;
              pen.part(f, 'box', [Math.cos(a) * 0.9, 2.4, Math.sin(a) * 0.9], [0.14, 2.6, 0.14], '#3a3a40', { m: 'metal' });
            }
            pen.part(f, 'cyl', [0, 3.7, 0], [2.0, 0.18, 2.0], '#3a3a40', { m: 'metal' });
            var sw = Math.sin(t * 1.3 + seed) * 0.4;
            pen.part(child(f, [0, 3.5, 0], 0, 0, sw), 'cone', [0, -0.6, 0], [1.0, 1.0, 1.0], '#c8a040', { m: 'metal', rx: Math.PI });
          } else if (red) {
            pen.part(f, 'cyl', [0, 2.2, 0], [1.2, 1.8, 1.2], col);
          } else {
            pen.part(f, 'cone', [0, 2.4, 0], [1.6, 2.2, 1.6], col);
          }
          var blink = ((t + seed * 0.7) % 4) < 0.45;
          pen.part(f, 'sph', [0, spec.bell ? 4.1 : 3.6, 0], [0.5, 0.5, 0.5], blink ? (red ? '#ff6a5a' : '#6aff8a') : '#5a5a5a',
                   blink ? { m: 'neon' } : null);
          if (gull && pen.near) {
            var top = point(f, [0, spec.bell ? 3.8 : 3.1, 0]);
            F.place(gull, S, top, t, 'stand', { look: Math.sin(t * 0.7), yaw: seed + Math.sin(t * 0.3) * 0.6 });
            F.draw(pen, gull, S, t, F.lod(pen, top));
          }
        }
      };
    });

    // ----------------------------------------------------------- flags
    /* A flag at the top of its pole; the washing on its line; the little
       Jolly Roger stuck in the sandcastle. */
    Rigs.register('shoals_flags', function (spec, ctx) {
      var style = spec.style || 'flag', seed = spec.seed || 0;
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          var gusty = 1 + (spoutsNow().length ? 0.8 : 0);
          var f = frame(spec.p, spec.yaw || -Math.PI / 2, 1);
          if (style === 'flag') {
            var H = 2.4, W = 3.8, n = 6;
            for (var i = 0; i < n; i++) {
              var u = (i + 0.5) / n;
              var wav = Math.sin(t * 6 * gusty - u * 5 + seed) * u * 0.7;
              pen.part(f, 'box', [0.2 + u * W, -H / 2 - 0.1, wav], [W / n + 0.05, H, 0.08], spec.colour || '#2a4a6a', { ry: wav * 0.3 });
            }
            pen.part(f, 'box', [0.2 + W * 0.5, -H / 2 - 0.1, Math.sin(t * 6 * gusty - 2.5 + seed) * 0.35], [0.9, 0.9, 0.1], '#f2e8c8');
          } else if (style === 'tiny') {
            pen.part(f, 'box', [0, 0.8, 0], [0.08, 1.6, 0.08], '#8a6a46');
            for (var j = 0; j < 3; j++) {
              var v = (j + 0.5) / 3, wv = Math.sin(t * 8 * gusty - v * 4) * v * 0.15;
              pen.part(f, 'box', [0.05 + v * 0.75, 1.35, wv], [0.26, 0.5, 0.03], '#141414');
            }
            pen.part(f, 'box', [0.42, 1.38, Math.sin(t * 8 * gusty - 2) * 0.08], [0.16, 0.16, 0.05], '#f2f0e8');
          } else {
            var q = spec.q || [spec.p[0] + 7, spec.p[1], spec.p[2]];
            var mid = [(spec.p[0] + q[0]) / 2, (spec.p[1] + q[1]) / 2 - 0.5, (spec.p[2] + q[2]) / 2];
            pen.rod(spec.p, mid, 0.08, '#c8a878');
            pen.rod(mid, q, 0.08, '#c8a878');
            var COLS = ['#e8e4d8', '#3a6aa8', '#c8402a', '#e8d070', '#f2f2ea'];
            for (var k = 0; k < 5; k++) {
              var s = (k + 0.5) / 5;
              var px = lerp(spec.p[0], q[0], s), pz = lerp(spec.p[2], q[2], s);
              var py = lerp(spec.p[1], q[1], s) - Math.sin(s * Math.PI) * 0.5;
              var g = child(frame([px, py, pz], Math.atan2(q[0] - spec.p[0], q[2] - spec.p[2]) + Math.PI / 2, 1), [0, 0, 0],
                            Math.sin(t * 3 * gusty + k) * 0.35 * gusty, 0, 0);
              var tall = k % 2 ? 1.6 : 1.1;
              pen.part(g, 'box', [0, -tall / 2, 0], [k % 2 ? 0.9 : 1.3, tall, 0.06], COLS[k]);
              if (k === 2) pen.part(g, 'box', [0, -0.5, 0.04], [1.3, 0.16, 0.02], '#f2f2ea');
            }
          }
        }
      };
    });

    // ----------------------------------------------------------- easter eggs
    /* Something in the blue hole: when nobody is about, the tip of a great
       tentacle comes up out of the water, curls and uncurls, and slides back
       down -- and if anybody comes close it is gone at once. */
    Rigs.register('shoals_tentacle', function (spec, ctx) {
      var up = 0, gloopAt = 0, CYCLE = 30;
      return {
        radius: 60,
        update: function (dt, t) {
          var ph = ((t + (spec.seed || 0) * 11) % CYCLE) / CYCLE;
          var want = ph > 0.55 && ph < 0.85 ? 1 : 0;
          if (closest(ctx, spec.p, 26)) want = 0;
          var was = up;
          up = clamp(up + (want ? dt * 0.5 : -dt * (closest(ctx, spec.p, 26) ? 2.5 : 0.6)), 0, 1);
          if (was === 0 && up > 0 && t - gloopAt > 5 && near(ctx, spec.p, 70) && ctx.sound) { gloopAt = t; ctx.sound('shoals_gloop', spec.p, 0.6); }
        },
        draw: function (pen, t) {
          if (up <= 0.01) return;
          var w = ctx && ctx.water ? ctx.water() : spec.p[1];
          var f = frame([spec.p[0], w - 3 + up * 3, spec.p[2]], Math.sin(t * 0.2) * 0.8, 1);
          var g = f;
          var n = 12;
          for (var i = 0; i < n; i++) {
            var u = i / (n - 1);
            var curl = (0.18 + u * 0.32) * Math.sin(t * 1.1 - u * 2.4) + u * 0.25 * up;
            var sz = lerp(1.5, 0.3, u);
            g = child(g, [0, i ? 0.9 : 0, 0], curl, 0, Math.sin(t * 0.7 + u * 2) * 0.12);
            pen.part(g, 'box', [0, 0.45, 0], [sz, 1.0, sz], '#8a3a6a');
            if (pen.near && i % 2 === 0 && i < n - 1) pen.part(g, 'sph', [0, 0.45, sz * 0.5], [sz * 0.5, sz * 0.5, sz * 0.3], '#f0b8d0');
          }
          pen.part(frame([spec.p[0], w + 0.05, spec.p[2]], 0, 1), 'torus', [0, 0, 0], [3 + Math.sin(t * 2) * 0.4, 0.3, 3], '#ffffff', { a: 0.4 * up });
        }
      };
    });

    /* A salvager asleep in his hammock between two palms: hat over his face,
       an arm hanging down, the hammock swaying -- snoring, the Zs drifting
       up.  The waterspouts' wind takes his hat (he sleeps on). */
    var zed = function (pen, f, s, colour, a) {
      pen.part(f, 'box', [0, 0.5 * s, 0], [0.9 * s, 0.16 * s, 0.08], colour, { a: a });
      pen.part(f, 'box', [0, 0, 0], [0.16 * s, 1.1 * s, 0.08], colour, { a: a, rz: 0.95 });
      pen.part(f, 'box', [0, -0.5 * s, 0], [0.9 * s, 0.16 * s, 0.08], colour, { a: a });
    };
    Rigs.register('shoals_sleeper', function (spec, ctx) {
      var W = spec.w || 9, snoreAt = 0, hatGone = 0;
      return {
        radius: 40,
        update: function (dt, t) {
          if (t - snoreAt > 3.6 && near(ctx, spec.p, 28) && ctx.sound) { snoreAt = t; ctx.sound('shoals_snore', spec.p, 0.5); }
          hatGone = clamp(hatGone + (spoutsNow().length ? dt * 0.6 : -dt * 0.15), 0, 1);
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var sway = Math.sin(t * 0.9) * 0.12;
          var f = frame(spec.p, Math.PI / 2, 1);
          var g = child(f, [0, 0, 0], sway, 0, 0);
          var sag = 1.6, n = 8;
          var prev = null;
          for (var i = 0; i <= n; i++) {
            var u = i / n, x = (u - 0.5) * W, y = -Math.sin(u * Math.PI) * sag;
            var pt = point(g, [0, y, x]);
            if (prev) pen.rod(prev, pt, 0.1, '#c8a878');
            if (i > 1 && i < n - 1) pen.part(g, 'box', [0, y - 0.1, x], [1.6, 0.12, W / n + 0.05], i % 2 ? '#e8d8b0' : '#c84a3a', { rx: Math.cos(u * Math.PI) * 0.3 });
            prev = pt;
          }
          // him, on his back along it, his head at its +z end: hat over his
          // face, one arm over the side, the other on his belly rising and
          // falling with his breath
          var breath = Math.sin(t * 1.4);
          var body = child(g, [0, -sag + 0.4, 0], 0, 0, 0);
          var M = global.Mannequin, hf;
          if (M) {
            var F = child(child(g, [0, -sag + 0.56, -2.1], Math.PI / 2, 0, 0), [0, 0, 0], 0, Math.PI, 0);
            var fr = person(pen, F, { t: t, lean: 0.22 + breath * 0.02, ll: -0.32, rl: -0.26, lk: 0.2, rk: 0.12, spread: 0.06,
                                      ra: Math.PI / 2 - 0.15 + Math.sin(t * 0.9 + 1) * 0.12, rx: 0.42,
                                      aimL: [0.35, 0.55 + breath * 0.04, 0.85], nod: 0.1, kit: ['neckerchief'] });
            hf = hatGone > 0.02 ?
              child(body, [Math.sin(t * 2) * 3 * hatGone, 0.8 + hatGone * 9, 2.2 + hatGone * 6], t * 6 * hatGone, t * 3, 0) :
              (fr ? child(fr.head, [0, 0.55, 0.74], Math.PI / 2, 0, 0) : null);
            if (hf) global.PBFolk.HATS.straw(pen, hf, { band: '#c8402a' });
          }
          // the Zs going up
          for (var z = 0; z < 3; z++) {
            var k = ((t * 0.3 + z / 3) % 1);
            var zf = frame(point(body, [0.4 + k * 1.2, 1.4 + k * 3.2, 2.0]), Math.PI / 2 + Math.sin(t) * 0.2, 1);
            zed(pen, zf, 0.5 + k * 0.7, '#f2f2ea', 0.9 * (1 - k));
          }
          // the bottle he finished, in the sand under him
          pen.part(frame([spec.p[0] + 0.6, spec.p[1] - 3.1, spec.p[2] + 0.8], 0, 1), 'box', [0, 0.15, 0], [0.3, 0.3, 0.9], '#3a7a4a',
                   { m: 'glass', a: 0.8 });
        }
      };
    });
  }

  // ========================================================== the sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('shoals_thunder', function (vol) {
      this.noise({ filter: 'lowpass', freq: 220, freqEnd: 60, dur: 2.6, gain: 0.5 * vol });
      this.later(300, function () { this.noise({ filter: 'lowpass', freq: 160, freqEnd: 50, dur: 2.0, gain: 0.35 * vol }); });
    });
    GA.register('shoals_chain', function (vol) {
      for (var i = 0; i < 6; i++) {
        this.later(i * 90, function () { this.noise({ filter: 'bandpass', freq: 2400, freqEnd: 1800, dur: 0.08, gain: 0.25 * vol }); });
      }
    });
    GA.register('shoals_bellclang', function (vol) {
      this.tone({ type: 'sine', freq: 660, freqEnd: 650, dur: 1.4, gain: 0.08 * vol });
      this.tone({ type: 'sine', freq: 1650, freqEnd: 1640, dur: 0.8, gain: 0.03 * vol });
    });
    GA.register('shoals_buoybell', function (vol) {
      this.tone({ type: 'sine', freq: 420, freqEnd: 410, dur: 1.6, gain: 0.06 * vol });
      this.tone({ type: 'sine', freq: 1130, freqEnd: 1120, dur: 0.9, gain: 0.02 * vol });
    });
    GA.register('shoals_chuff', function (vol) {
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 400, dur: 0.22, gain: 0.3 * vol });
    });
    GA.register('shoals_gloop', function (vol) {
      this.tone({ type: 'sine', freq: 180, freqEnd: 420, dur: 0.25, gain: 0.08 * vol });
      this.later(220, function () { this.tone({ type: 'sine', freq: 150, freqEnd: 360, dur: 0.3, gain: 0.07 * vol }); });
    });
    GA.register('shoals_snore', function (vol) {
      this.noise({ filter: 'lowpass', freq: 260, freqEnd: 420, dur: 1.2, gain: 0.25 * vol });
      this.later(1400, function () { this.noise({ filter: 'highpass', freq: 1800, freqEnd: 2400, dur: 0.8, gain: 0.06 * vol }); });
    });
  }

  // =========================================================== the arrival
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, outBack = K.outBack, dot = K.dot, additive = K.additive;
    var roundRect = K.roundRect, between = K.between, wobble = K.wobble;
    var PB = global.PBIntro || {};

    var cloud = function (ctx, x, y, s, shade) {
      ctx.fillStyle = shade;
      [[0, 0, 90], [-80, 30, 70], [80, 26, 74], [-40, -60, 72], [40, -70, 76], [0, -130, 66], [-30, -190, 56], [30, -230, 52]].forEach(function (c) {
        ctx.beginPath(); ctx.arc(x + c[0] * s, y + c[1] * s, c[2] * s, 0, Math.PI * 2); ctx.fill();
      });
    };

    /* The storm cloud the spout comes out of: a dark, lumpy underside, the
       wall cloud lowering under it where the funnel hangs. */
    var stormCloud = function (ctx, x, y, w, dark, t) {
      var g = ctx.createLinearGradient(0, y - 140, 0, y + 30);
      g.addColorStop(0, 'rgba(206,212,220,1)'); g.addColorStop(1, 'rgba(' + Math.round(lerp(150, 84, dark)) + ',' +
                                                                     Math.round(lerp(158, 92, dark)) + ',' + Math.round(lerp(170, 104, dark)) + ',1)');
      ctx.fillStyle = g;
      for (var i = 0; i < 9; i++) {
        var u = i / 8;
        ctx.beginPath(); ctx.ellipse(x - w / 2 + u * w, y - 30 - Math.sin(u * Math.PI) * 60, 90 + (i % 3) * 20, 70, 0, 0, Math.PI * 2); ctx.fill();
      }
      ctx.fillStyle = 'rgb(' + Math.round(lerp(132, 70, dark)) + ',' + Math.round(lerp(140, 78, dark)) + ',' + Math.round(lerp(152, 90, dark)) + ')';
      for (var j = 0; j < 12; j++) {
        var v = j / 11;
        ctx.beginPath(); ctx.ellipse(x - w / 2 + v * w, y + 4 + Math.sin(j * 1.7 + t * 0.3) * 4, 60, 22, 0, 0, Math.PI * 2); ctx.fill();
      }
    };

    /* The funnel: wide where it hangs from the cloud, narrowing to a rope at
       the sea, bending as it sways, bands of spray spiralling down it. */
    var funnel = function (ctx, x, top, bottom, t, alpha) {
      var steps = 30, left = [], right = [];
      for (var i = 0; i <= steps; i++) {
        var u = i / steps, y = lerp(top, bottom, u);
        var w = lerp(160, 18, Math.pow(u, 0.5)) + Math.sin(t * 7 + i) * 2;
        var bend = Math.sin(u * 3.1 + t * 1.1) * 26 * (1 - u * 0.4) + u * u * 30;
        left.push([x + bend - w / 2, y]); right.push([x + bend + w / 2, y]);
      }
      var g = ctx.createLinearGradient(0, top, 0, bottom);
      g.addColorStop(0, 'rgba(120,130,142,' + alpha + ')'); g.addColorStop(0.5, 'rgba(190,200,208,' + alpha + ')');
      g.addColorStop(1, 'rgba(240,246,250,' + alpha + ')');
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.moveTo(left[0][0], left[0][1]);
      left.forEach(function (p) { ctx.lineTo(p[0], p[1]); });
      for (var r = right.length - 1; r >= 0; r--) ctx.lineTo(right[r][0], right[r][1]);
      ctx.closePath(); ctx.fill();
      // the bands spiralling down it
      ctx.save(); ctx.clip();
      ctx.strokeStyle = 'rgba(255,255,255,' + (0.45 * alpha) + ')'; ctx.lineWidth = 5;
      for (var k = 0; k < 9; k++) {
        var off = ((t * 140 + k * 60) % 540) - 60;
        ctx.beginPath(); ctx.moveTo(x - 140, top + off); ctx.lineTo(x + 140, top + off + 50); ctx.stroke();
      }
      ctx.restore();
      return left[steps][0] + 8;
    };

    Intro.register('pb_shoals', {
      name: 'Waterspout Shoals',
      tagline: 'Turquoise shoals at noon -- until the waterspouts come down. Keep clear, or put a cannonball through one.',
      accent: '#8ad0e8',
      cues: [[0.2, 'pb_waves', 0.6], [0.5, 'pb_gull', 0.5], [0.9, 'pb_twist_spouts', 0.9], [1.9, 'pb_spout_fling', 0.9],
             [2.5, 'pb_spout_dredge', 0.9], [2.9, 'pb_spout_dredge', 0.7], [3.2, 'pb_coins', 0.6]],
      shakes: [[2.5, 3, 0.3]],
      tagY: 650, tagAt: 4.0,
      setup: function (r) {
        var d = { glints: [], grass: [] };
        for (var i = 0; i < 70; i++) d.glints.push([between(r, 0, VW), between(r, 492, 860), r()]);
        for (var j = 0; j < 9; j++) d.grass.push([between(r, 0, VW), between(r, 560, 820), between(r, 60, 180), r()]);
        return d;
      },
      draw: function (ctx, t, d) {
        // the noon sky, white with haze down to the horizon, the sun high
        var sky = ctx.createLinearGradient(0, 0, 0, 470);
        sky.addColorStop(0, '#3a7ad0'); sky.addColorStop(0.6, '#9ac4ec'); sky.addColorStop(1, '#eef2ee');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        additive(ctx, function () { dot(ctx, '#fff6d8', 1380, 80, 220, 0.5); dot(ctx, '#ffffff', 1380, 80, 46, 1); });
        // thunderheads standing on the horizon either side, rain under one
        cloud(ctx, 190, 440, 1.05, '#eef1f4');
        cloud(ctx, 1490, 450, 0.85, '#f2f4f6');
        ctx.fillStyle = 'rgba(150,162,176,0.35)'; ctx.fillRect(1420, 452, 150, 22);
        // the storm over the shoals, darkening
        var dark = seg(t, 0.2, 1.4);
        stormCloud(ctx, 900, 300, 760, dark, t);
        // the sea: deep at the horizon, turquoise over the shoals; sea grass and
        // sand under it, the noon glitter on it
        var sea = ctx.createLinearGradient(0, 470, 0, VH);
        sea.addColorStop(0, '#2a7aa8'); sea.addColorStop(0.22, '#2ab0c0'); sea.addColorStop(1, '#72e4da');
        ctx.fillStyle = sea; ctx.fillRect(0, 470, VW, VH - 470);
        d.grass.forEach(function (g) {
          ctx.fillStyle = g[3] < 0.5 ? 'rgba(40,120,96,0.25)' : 'rgba(250,244,214,0.28)';
          ctx.beginPath(); ctx.ellipse(g[0], g[1], g[2], g[2] * 0.16, 0, 0, Math.PI * 2); ctx.fill();
        });
        additive(ctx, function () {
          d.glints.forEach(function (g, i) {
            var a = Math.max(0, Math.sin(t * (2 + g[2] * 3) + i));
            ctx.fillStyle = 'rgba(255,255,240,' + (a * a * 0.8) + ')';
            ctx.fillRect(g[0], g[1], 10 + g[2] * 14, 2);
          });
        });
        // the frigate's bow standing up out of the shoals, off to the right
        ctx.fillStyle = '#3e3024';
        ctx.beginPath(); ctx.moveTo(1160, 520); ctx.lineTo(1170, 470); ctx.lineTo(1230, 450); ctx.lineTo(1300, 410); ctx.lineTo(1330, 404);
        ctx.lineTo(1320, 520); ctx.closePath(); ctx.fill();
        ctx.fillStyle = '#c89a3a'; ctx.fillRect(1180, 476, 130, 5);
        ctx.strokeStyle = '#3e3024'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(1325, 408); ctx.lineTo(1380, 360); ctx.stroke();
        // the salvage platform on its piles, the derrick, the bell on its chain
        ctx.fillStyle = '#5a4630';
        for (var p = 0; p < 6; p++) ctx.fillRect(330 + p * 46, 520, 8, 44);
        ctx.fillStyle = '#8a6a46'; ctx.fillRect(310, 510, 270, 14);
        ctx.fillStyle = '#7a5c3c'; ctx.fillRect(350, 470, 60, 40); ctx.fillRect(490, 476, 56, 34);
        ctx.fillStyle = '#9aa2a8'; ctx.fillRect(344, 464, 72, 8); ctx.fillRect(484, 470, 68, 8);
        ctx.fillStyle = '#6a4a2e'; ctx.fillRect(442, 360, 8, 150);
        ctx.strokeStyle = '#6a4a2e'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(446, 440); ctx.lineTo(560, 380); ctx.stroke();
        var swing = Math.sin(t * 1.3) * (4 + dark * 10);
        ctx.strokeStyle = '#3a3a40'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(560, 380); ctx.lineTo(560 + swing, 472); ctx.stroke();
        ctx.fillStyle = '#c8a040'; ctx.beginPath(); ctx.moveTo(548 + swing, 494); ctx.lineTo(552 + swing, 472); ctx.lineTo(568 + swing, 472);
        ctx.lineTo(572 + swing, 494); ctx.fill();
        // the waterspout reaching down out of the storm, the sea boiling round its foot
        var reach = seg(t, 0.6, 1.6), sx = 930, top = 318, foot = 536;
        var footX = sx;
        if (reach > 0) footX = funnel(ctx, sx, top, lerp(top + 20, foot, reach), t, 0.92);
        if (reach >= 1) {
          for (var sp = 0; sp < 16; sp++) {
            var sa = sp / 16 * Math.PI * 2 + t * 4;
            ctx.fillStyle = 'rgba(248,252,255,0.65)';
            ctx.beginPath(); ctx.arc(footX + Math.cos(sa) * 48, foot + Math.sin(sa) * 9 - Math.abs(Math.sin(t * 6 + sp)) * 22, 12 + (sp % 3) * 5, 0, Math.PI * 2);
            ctx.fill();
          }
          ctx.fillStyle = 'rgba(255,255,255,0.25)';
          ctx.beginPath(); ctx.ellipse(footX, foot + 6, 110 + Math.sin(t * 3) * 10, 16, 0, 0, Math.PI * 2); ctx.fill();
        }
        // what it flings out: a barrel, a chest, gold -- down in splashes in front
        [[1.9, 760, 640, '#7a5232', 28, 0], [2.5, 1120, 700, '#a07a52', 36, 1], [2.9, 980, 760, '#e8c040', 14, 2]].forEach(function (o, i) {
          var u = seg(t, o[0] - 0.7, o[0]);
          if (u <= 0) return;
          if (u < 1) {
            var x = lerp(footX, o[1], u), y = lerp(foot - 60, o[2], u) - Math.sin(u * Math.PI) * 260;
            ctx.save(); ctx.translate(x, y); ctx.rotate(t * 8 + i);
            if (o[5] === 2) { ctx.fillStyle = '#ffd040'; ctx.beginPath(); ctx.arc(0, 0, o[4] / 2, 0, Math.PI * 2); ctx.fill(); }
            else {
              ctx.fillStyle = o[3]; ctx.fillRect(-o[4] / 2, -o[4] / 2.6, o[4], o[4] / 1.3);
              ctx.fillStyle = '#c8a040'; ctx.fillRect(-o[4] / 2, -2, o[4], 4);
            }
            ctx.restore();
          } else {
            var k = t - o[0];
            if (k < 0.8) {
              ctx.fillStyle = 'rgba(255,255,255,' + (0.85 * (1 - k / 0.8)) + ')';
              for (var j = 0; j < 7; j++) {
                ctx.beginPath(); ctx.arc(o[1] + (j - 3) * 13, o[2] - Math.sin(k * 4) * (34 + (j % 3) * 16), 9, 0, Math.PI * 2); ctx.fill();
              }
            }
            if (o[5] !== 2) { ctx.fillStyle = o[3]; ctx.fillRect(o[1] - o[4] / 2, o[2] - 8, o[4], 10); }
            else additive(ctx, function () { dot(ctx, '#ffe27a', o[1], o[2] - 4, 26 + Math.sin(t * 9) * 6, 0.8); });
          }
        });
        // a pelican going across
        var px = lerp(-80, VW + 80, seg(t, 0, 4.5));
        ctx.fillStyle = '#f2f0ea';
        ctx.beginPath(); ctx.ellipse(px, 230 + Math.sin(t * 2) * 6, 26, 9, 0, 0, Math.PI * 2); ctx.fill();
        var flap = Math.sin(t * 5) * 18;
        ctx.beginPath(); ctx.moveTo(px - 8, 230); ctx.lineTo(px - 50, 220 - flap); ctx.lineTo(px + 6, 226); ctx.fill();
        ctx.beginPath(); ctx.moveTo(px + 8, 230); ctx.lineTo(px + 46, 218 - flap); ctx.lineTo(px + 14, 228); ctx.fill();
        ctx.fillStyle = '#e8b84a'; ctx.fillRect(px + 24, 228, 22, 4);
        // the sandbar in front with its palm, our Corsair on it -- watching, then
        // off at a run through the shallows for the chest
        ctx.fillStyle = 'rgba(244,234,196,0.6)'; ctx.beginPath(); ctx.ellipse(250, 690, 300, 40, -0.04, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#f3e7c6'; ctx.beginPath(); ctx.ellipse(230, 684, 210, 24, -0.04, 0, Math.PI * 2); ctx.fill();
        if (PB.palm) PB.palm(ctx, 120, 690, 250, 40, t, '#2a8a3a');
        if (PB.pirate) {
          var run = seg(t, 2.6, 3.9);
          PB.pirate(ctx, lerp(300, 900, run), lerp(690, 720, run), 1.1, t, 0, run > 0 ? 0 : 1, 1);
        }
        if (PB.waves) PB.waves(ctx, 790, 'rgba(255,255,255,0.18)', t, 5, 1.2, 1);
      },
      title: function (ctx, t, d, run) {
        // a board of driftwood, bleached, lashed with rope at the corners
        var at = 3.0;
        if (t < at) return;
        var k = outBack(seg(t, at, at + 0.45), 1.6);
        ctx.save();
        ctx.translate(800, 200);
        ctx.scale(k * 0.86, k * 0.86);
        ctx.rotate(wobble(t, at + 0.45, 0.02, 9, 5) - 0.015);
        ctx.fillStyle = 'rgba(0,20,30,0.35)'; roundRect(ctx, -500, -60, 1010, 150, 18); ctx.fill();
        for (var p = 0; p < 3; p++) {
          ctx.fillStyle = ['#cbbfa6', '#bfb299', '#d4c9b2'][p];
          ctx.fillRect(-510, -74 + p * 50, 1020, 48);
          ctx.fillStyle = 'rgba(110,90,60,0.25)';
          for (var g = 0; g < 6; g++) ctx.fillRect(-500 + hash(p * 9 + g) * 980, -64 + p * 50 + hash(g + p) * 30, 80 + hash(g * 3) * 120, 2);
        }
        ctx.strokeStyle = '#a8916a'; ctx.lineWidth = 5;
        [[-490, -60], [490, -60], [-490, 60], [490, 60]].forEach(function (c) {
          ctx.beginPath(); ctx.moveTo(c[0] - 14, c[1] - 14); ctx.lineTo(c[0] + 14, c[1] + 14); ctx.moveTo(c[0] + 14, c[1] - 14); ctx.lineTo(c[0] - 14, c[1] + 14); ctx.stroke();
        });
        ctx.globalAlpha = run.alpha;
        ctx.font = 'bold 22px ' + HEAVY; ctx.textAlign = 'center'; ctx.fillStyle = '#2a6a8a';
        ctx.fillText('PLUNDER BAY', 0, -84);
        if (PB.titleText) PB.titleText(ctx, (run.info.name || 'Waterspout Shoals').toUpperCase(), 0, 4, 900, 82, '#2a9ab8', '#f6f2e6', 8);
        ctx.restore();
      }
    });
  }

  // ======================================================== the picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var bandana = function (colour) {
      return [{ t: 'sph', p: [0, 5.55, 0], s: [2.3, 1.1, 2.3], c: colour }, { t: 'box', p: [0, 5.3, -1.2], s: [0.5, 0.5, 0.4], c: colour }];
    };
    var GEM = { data: { parts: [
      { t: 'box', p: [0, 0.3, 0.9], s: [1.0, 1.0, 1.0], c: '#1ab0d8', m: 'metal' },
      { t: 'box', p: [0, 0.3, 0.9], s: [0.6, 1.2, 0.6], c: '#7ae8ff', m: 'metal' }] } };
    Thumbs.registerWorld('pb_shoals', {
      sky: { top: '#4f8fd6', horizon: '#eef2ec', sun: [0.3, 0.9, 0.3], clouds: 0.5, tint: '#fff6e2' },
      camera: [[-16, 5.0, 18], [8, 11, -22], 52],
      build: function (parts, k) {
        k.box([0, -1.1, -100], [1200, 0.3, 1000], '#3cc2cc', { m: 'glass', a: 0.5 });
        k.box([0, -2.7, -100], [1200, 0.4, 1000], '#e2d8b2');
        // sea grass and ripples under the shallows, a coral head awash
        [[-4, 2, 6, 3, '#4a9a6a'], [6, -8, 8, 4, '#3e8a5e'], [-10, -14, 6, 3, '#4a9a6a'], [12, 2, 5, 3, '#f2eacc'],
         [2, 10, 7, 2, '#f2eacc']].forEach(function (g) { k.box([g[0], -2.4, g[1]], [g[2], 0.2, g[3]], g[4]); });
        k.box([10, -1.4, 0], [2.4, 2.4, 2.2], '#f28a8a');
        k.shape('cyl', [10, -0.1, 0], [1.8, 0.4, 1.8], '#f0d060');
        // a sandbar on the left, a palm on its far end
        k.box([-17, -1.2, 0], [12, 1.6, 10], '#e9d8aa');
        k.box([-18, -0.1, 0], [8, 0.6, 7], '#f3e7c6');
        k.box([-22, -1.0, -24], [10, 1.6, 7], '#e9d8aa');
        k.box([-23, 4.6, -24], [0.8, 9.6, 0.8], '#7a5a38');
        [0, 1.3, 2.5, 3.8, 5.0].forEach(function (a, i) {
          k.shape('sph', [-23 + Math.cos(a) * 2.6, 9.5, -24 + Math.sin(a) * 2.6], [5, 0.7, 1.8], i % 2 ? '#3a8a3a' : '#4a9a40', { r: [0, -a, -0.25] });
        });
        // the platform on its piles to the left of the spout: the deck, a house,
        // the derrick, the bell over the water
        k.box([-6, 3.6, -26], [24, 0.6, 12], '#8a6a46');
        [-1, 1].forEach(function (e) { [-9, 0, 9].forEach(function (dx) { k.box([-6 + dx, 1.0, -26 + e * 5], [0.9, 5.0, 0.9], '#3e3024'); }); });
        k.box([-12, 6.4, -28], [6, 5, 5], '#7a5c3c');
        k.box([-12, 9.2, -28], [7, 0.4, 6], '#9aa2a8');
        k.box([-3, 14, -30], [0.9, 21, 0.9], '#6a4a2e');
        k.box([-3, 19.5, -35], [0.6, 0.6, 12], '#7a5c3c', { r: [-0.55, 0, 0] });
        k.box([-3, 16.0, -40], [0.15, 6, 0.15], '#3a3a40');
        k.shape('cyl', [-3, 12, -40], [2.8, 2.6, 2.8], '#c8a040', { m: 'metal' });
        // the frigate's bow standing up out of the water on the right
        [[26, 0, 2.2], [28.6, 1.6, 2.0], [31.2, 3.2, 1.8], [33.6, 4.8, 1.4]].forEach(function (b, i) {
          k.box([b[0], (b[1] - 2.6) / 2, -18], [2.6, b[1] + 2.6, b[2] * 2], ['#4a3a2a', '#5a4630', '#3e3024', '#4a3a2a'][i]);
          k.box([b[0], b[1] - 1.0, -18 + b[2] + 0.04], [2.6, 0.5, 0.06], '#c89a3a');
        });
        // the storm: a heap of cloud, dark underneath, the wall cloud hanging
        // lower over the spout
        [[-14, 0, 9], [0, -4, 11], [14, 2, 10], [28, -6, 12], [40, 0, 9], [6, -14, 10], [22, -16, 11]].forEach(function (c, i) {
          k.shape('sph', [c[0] + 4, 40 + (i % 3) * 2, -58 + c[1]], [c[2] * 2.2, c[2] * 1.4, c[2] * 2], i % 2 ? '#6a7480' : '#7c8692');
          k.shape('sph', [c[0] + 4, 46 + (i % 3) * 3, -62 + c[1]], [c[2] * 2, c[2] * 1.6, c[2] * 2], i % 2 ? '#c8ced4' : '#dfe4e8');
        });
        k.shape('sph', [16, 35, -56], [18, 8, 16], '#4e5862');
        // the waterspout hanging out of it to the sea, spray boiling at its foot
        for (var i = 0; i < 20; i++) {
          var u = i / 19, r = 1.2 + Math.pow(u, 1.5) * 7.5, y = -1 + u * 36;
          var bend = Math.sin(u * 3) * 2.5;
          for (var j = 0; j < 6; j++) {
            var a = j * Math.PI / 3 + i * 0.5;
            k.box([16 + bend + Math.cos(a) * r, y, -54 + Math.sin(a) * r], [0.9 + u, 2.6, Math.PI * r / 3 * 1.15],
                  u < 0.25 ? '#f4f8fa' : (u < 0.7 ? '#d4dde2' : '#a8b4bc'), { a: 0.75, r: [0, -a, 0] });
          }
        }
        for (var s2 = 0; s2 < 10; s2++) {
          var a2 = s2 * Math.PI * 2 / 10;
          k.shape('sph', [16 + Math.cos(a2) * 4.6, 0.6 + (s2 % 2) * 0.9, -54 + Math.sin(a2) * 4.6], [3.6, 2.8, 3.6], '#f8fbfc', { a: 0.75 });
        }
        // a barrel and planks going round in it, flung out
        k.shape('cyl', [10, 12, -50], [1.6, 2.2, 1.6], '#7a5232', { r: [0.8, 0.3, 0.4] });
        k.box([22, 7, -52], [3, 0.3, 0.7], '#8a6a46', { r: [0.4, 0.8, 0.3] });
        k.box([12, 20, -56], [2.4, 0.3, 0.6], '#a07a52', { r: [1.0, 0.3, 0.6] });
        // the pirate in the foreground, running out of its way with a gem
        k.player(3, 5, -0.8, { y: -1.6, anim: 'run', time: 0.4, holding: GEM, wear: bandana('#2a6ab8'), face: 'face_grin' });
      }
    });
  }
})(window);
