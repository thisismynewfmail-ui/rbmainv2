/* Plunder Bay -- Siren's Reef (app/game/maps/events/plunder_bay/sirenreef.py).

   The island's own moving scenery, its arrival scene and its picture.  The
   song itself -- the charm, the drag, the notes streaming from a siren to
   whoever she has a hold on -- is the twist's (static/js/worlds/
   plunder_bay_twists.js), which hands this the sirens' live state in
   ``PBSirens`` (siren id -> {p, state, since, yaw}).

     sirenreef_siren      a siren on her rock: combing her hair and looking in her
                          mirror; singing, arms wide, eyes alight; diving when struck
     sirenreef_spray      the sea bursting white against a rock, now and again
     sirenreef_beam       the lighthouse's beam sweeping round (rose while they sing)
     sirenreef_gannets    gannets wheeling high, folding up and plunging into the sea
     sirenreef_seals      grey seals hauled out on a skerry -- in they flop if you come
     sirenreef_puffins    puffins on the cliff tops, bobbing; off they whirr at you
     sirenreef_kelp       kelp standing up out of the deep, swaying
     sirenreef_oysters    the pearl beds' oysters opening and shutting on their pearls
     sirenreef_sails      the wreck's torn sails flogging in the wind
     sirenreef_bell       the drowned sailors' bell, swinging -- it tolls when they sing
     sirenreef_sailor     a sailor lashed to the Pulpit's mast: he fights the ropes when
                          the song starts (he asked to hear it)
     sirenreef_cat        the lighthouse keeper's cat on the gallery, watching you
     sirenreef_bottle     a message in a bottle, bobbing in the shallows
     sirenreef_storm      the storm going away over the sea, lightning in it
     sirenreef_anemones   anemones and a starfish in a tide pool
     sirenreef_diver      a pearl diver working the beds -- she swims for her raft and
                          stops her ears when the song starts
     sirenreef_eyes       the Lorelei's figurehead: her eyes kindle when they sing
     sirenreef_rainbow    a rainbow out over the sea behind the storm */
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
    var players = function (ctx) { return ctx && ctx.players ? ctx.players() : []; };
    var singing = function (ctx) { var tw = ctx && ctx.twist ? ctx.twist() : null; return !!(tw && tw.on && tw.kind === 'sirens'); };
    var nearest = function (ctx, p, r) {
      var best = null, bd = r || 1e9;
      players(ctx).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - p[0], pl.pos[2] - p[2]);
        if (d < bd) { bd = d; best = pl; }
      });
      return best;
    };
    var water = function (ctx) { return ctx && ctx.water ? ctx.water() : -1; };
    var smoothstep = function (k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
    /* Somebody: one of the map's mannequins, or nobody without them. */
    var FOLKS = { person: function (pen, f, o) { var M = global.Mannequin; return M && o ? M.draw(pen, f, o) : null; } };

    var SKIN = ['#f0c8a8', '#c88a5a', '#e8b890', '#a8704a'];
    var HAIR = ['#d8402a', '#e8b830', '#2e9a6a', '#1a1a22'];
    var TAIL = [['#1f9a8a', '#27b8a0', '#9a5ad8'], ['#2a7ab8', '#3a9ad8', '#e85a9a'],
                ['#3a9a5a', '#5ab86a', '#e8b830'], ['#6a4ab8', '#8a6ad8', '#3ad8c8']];

    /* The siren on her rock (the seat is spec.p).  Her state comes from the
       twist (PBSirens: the nearest live siren to her seat); without it --
       a picture of the map -- she sings while the twist is on and sits
       combing her hair otherwise. */
    Rigs.register('sirenreef_siren', function (spec, ctx) {
      var seed = Math.floor(Math.abs(spec.seed || 0) * 7) % 4;
      var skin = SKIN[seed], hair = HAIR[(seed + 1) % 4], tail = TAIL[seed];
      var live = null, lastState = '', since = 0;
      return {
        radius: 40,
        blocks: true,
        update: function (dt, t) {
          live = null;
          var all = global.PBSirens || {};
          Object.keys(all).forEach(function (k) {
            var s = all[k];
            if (s && s.p && Math.hypot(s.p[0] - spec.p[0], s.p[2] - spec.p[2]) < 4) live = s;
          });
          var state = live ? live.state : (singing(ctx) ? 'sing' : 'sit');
          if (state !== lastState) { since = t; lastState = state; }
        },
        draw: function (pen, t) {
          var state = lastState || 'sit', k = t - since;
          var w = water(ctx), y = spec.p[1], tilt = 0;
          var yaw = live && live.yaw !== undefined ? live.yaw : (spec.yaw || 0);
          if (state === 'away') {
            // struck: she arches up and dives, then only rings on the water
            if (k > 1.0) {
              var rr = 1 + ((t * 0.8) % 1) * 4;
              pen.part(frame([spec.p[0], w + 0.05, spec.p[2]], 0, 1), 'box', [0, 0, 0], [rr * 2, 0.06, rr * 2], '#e8f4f4', { a: 0.35 * (1 - (rr - 1) / 4) });
              return;
            }
            y += Math.sin(k * Math.PI) * 2.4 - k * 6;
            tilt = k * 2.4;
          } else if (k < 0.8 && lastState && since > 0) {
            y -= (1 - k / 0.8) * 4;
          }
          var sing = state === 'sing';
          // struck but not silenced: she flinches back, shuddering
          var fl = live && live.flinch ? t - live.flinch : 9;
          if (fl < 0.6) tilt -= Math.sin(fl / 0.6 * Math.PI) * 0.35 + Math.sin(fl * 60) * 0.04;
          var f = child(frame([spec.p[0], y, spec.p[2]], yaw, 1.3), [0, 0, 0], tilt, 0, 0);
          var sway = Math.sin(t * (sing ? 1.6 : 0.8) + seed) * (sing ? 0.12 : 0.05);
          // the tail: over the front of the rock and down into the sea, its fin swishing
          var tf = child(f, [0, 0.4, 0.4], 0, 0, 0);
          pen.part(tf, 'box', [0, 0, 0.4], [1.3, 0.7, 1.4], tail[0]);
          var t2 = child(tf, [0, -0.1, 1.1], 0.55, Math.sin(t * 1.4 + seed) * 0.15, 0);
          pen.part(t2, 'box', [0, 0, 0.55], [1.1, 0.6, 1.2], tail[1]);
          var t3 = child(t2, [0, 0, 1.1], 0.45, Math.sin(t * 1.4 + seed + 0.6) * 0.2, 0);
          pen.part(t3, 'box', [0, 0, 0.5], [0.85, 0.5, 1.1], tail[0]);
          var t4 = child(t3, [0, 0, 1.0], 0.3, Math.sin(t * 1.4 + seed + 1.2) * 0.3, 0);
          pen.part(t4, 'box', [0, 0, 0.45], [0.6, 0.4, 0.9], tail[1]);
          var fin = child(t4, [0, 0, 0.9], -0.2, 0, Math.sin(t * 2.2 + seed) * 0.35);
          pen.part(fin, 'box', [0, 0, 0.4], [2.2, 0.12, 0.9], tail[2], { a: 0.9 });
          pen.part(fin, 'box', [0, 0, 0.9], [1.4, 0.1, 0.5], tail[2], { a: 0.75 });
          // scales: a few paler studs down the tail
          pen.part(tf, 'box', [0, 0.36, 0.4], [0.8, 0.04, 0.9], tail[1]);
          // hips, a belt of shells, the body swaying
          var bf = child(f, [0, 0.4, 0], 0, 0, sway);
          pen.part(bf, 'box', [0, 0.25, 0], [1.4, 0.7, 1.0], tail[0]);
          pen.part(bf, 'box', [0, 0.62, 0], [1.3, 0.16, 0.95], '#f6e0d6');
          pen.part(bf, 'box', [0, 1.4, 0], [1.15, 1.4, 0.75], skin);
          pen.part(bf, 'box', [-0.3, 1.75, 0.4], [0.42, 0.36, 0.1], '#f2d6e6');
          pen.part(bf, 'box', [0.3, 1.75, 0.4], [0.42, 0.36, 0.1], '#f2d6e6');
          pen.part(bf, 'box', [0, 1.75, 0.38], [0.2, 0.08, 0.06], '#e8b830');
          // her head: tipped back when she sings, eyes alight, mouth open
          var hf = child(bf, [0, 2.15, 0], sing ? -0.35 + Math.sin(t * 1.1) * 0.08 : 0.12 + Math.sin(t * 0.6 + seed) * 0.06,
                         sing ? Math.sin(t * 0.7) * 0.3 : Math.sin(t * 0.3 + seed) * 0.4, 0);
          pen.part(hf, 'box', [0, 0.5, 0], [0.9, 1.0, 0.85], skin);
          pen.part(hf, 'box', [-0.2, 0.62, 0.43], [0.16, 0.12, 0.04], sing ? '#bff6ff' : '#1e3a4a', sing ? { m: 'neon' } : null);
          pen.part(hf, 'box', [0.2, 0.62, 0.43], [0.16, 0.12, 0.04], sing ? '#bff6ff' : '#1e3a4a', sing ? { m: 'neon' } : null);
          pen.part(hf, 'box', [0, 0.28, 0.43], [0.26, sing ? 0.12 + 0.1 * Math.abs(Math.sin(t * 5)) : 0.05, 0.04], sing ? '#5a1a2a' : '#c86a6a');
          // her hair: over the crown and down her back, lifting in the wind
          pen.part(hf, 'box', [0, 0.95, -0.05], [1.0, 0.25, 0.95], hair);
          pen.part(hf, 'box', [0, 0.5, -0.5], [1.05, 1.1, 0.25], hair);
          [-0.5, 0.5].forEach(function (e) { pen.part(hf, 'box', [e, 0.35, 0.05], [0.14, 1.0, 0.8], hair); });
          var h1 = child(bf, [0, 2.4, -0.45], 0.15 + Math.sin(t * 1.2 + seed) * 0.12, 0, 0);
          pen.part(h1, 'box', [0, -0.7, -0.05], [1.0, 1.4, 0.22], hair);
          var h2 = child(h1, [0, -1.4, 0], 0.2 + Math.sin(t * 1.2 + seed + 0.8) * 0.2, 0, Math.sin(t * 0.9) * 0.1);
          pen.part(h2, 'box', [0, -0.6, -0.05], [0.9, 1.2, 0.2], hair);
          // her arms: combing and holding up her glass -- or flung wide, singing
          [-1, 1].forEach(function (e) {
            var a = child(bf, [e * 0.72, 1.95, 0], 0, 0, 0);
            var arm;
            if (sing) {
              arm = child(a, [0, 0, 0], -0.5 + Math.sin(t * 1.3 + e) * 0.15, 0, e * (1.2 + Math.sin(t * 1.6 + e) * 0.2));
            } else if (e > 0) {
              arm = child(a, [0, 0, 0], -2.3 + Math.sin(t * 2.0 + seed) * 0.35, 0, 0.5);
            } else {
              arm = child(a, [0, 0, 0], -1.25, 0, -0.25);
            }
            pen.part(arm, 'box', [0, -0.65, 0], [0.32, 1.3, 0.32], skin);
            if (!sing && e > 0) pen.part(arm, 'box', [0, -1.35, 0.15], [0.12, 0.2, 0.7], '#e8c868', { m: 'metal' });
            if (!sing && e < 0) {
              pen.part(arm, 'box', [0, -1.45, 0.1], [0.1, 0.4, 0.1], '#c8a040', { m: 'metal' });
              pen.part(arm, 'box', [0, -1.85, 0.12], [0.6, 0.6, 0.08], '#c8a040', { m: 'metal' });
              pen.part(arm, 'box', [0, -1.85, 0.17], [0.46, 0.46, 0.03], '#dceef4', { m: 'metal' });
            }
          });
          // notes of the song drifting off her (a hum, now and then, while she combs)
          if (pen.near) {
            var count = sing ? 6 : 1;
            for (var i = 0; i < count; i++) {
              var u = ((t * (sing ? 0.35 : 0.18) + i / count + seed * 0.3) % 1);
              if (!sing && u > 0.6) continue;
              var ang = yaw + (hash(i + seed * 5) - 0.5) * 1.6;
              var r = 1 + u * 10, ny = y + 3.6 + u * 6 + Math.sin(t * 3 + i) * 0.4;
              var np = [spec.p[0] + Math.sin(ang) * r, ny, spec.p[2] + Math.cos(ang) * r];
              var nf = frame(np, ang, 0.8 + u * 0.5);
              var col = ['#ff8ad8', '#c88aff', '#ffd27a', '#8ae8ff'][i % 4];
              var alpha = Math.sin(u * Math.PI) * (sing ? 0.9 : 0.5);
              pen.part(nf, 'box', [0, 0, 0], [0.6, 0.45, 0.2], col, { a: alpha, m: 'neon' });
              pen.part(nf, 'box', [0.25, 0.75, 0], [0.1, 1.4, 0.1], col, { a: alpha, m: 'neon' });
              if (i % 2) pen.part(nf, 'box', [0.45, 1.3, 0], [0.4, 0.12, 0.1], col, { a: alpha, m: 'neon', rz: -0.6 });
            }
          }
        }
      };
    });

    /* The sea bursting white against a rock: every few seconds a swell
       comes in and throws up a sheet of spray that hangs and falls. */
    Rigs.register('sirenreef_spray', function (spec, ctx) {
      var W = spec.w || 6, seed = spec.seed || 0, every = spec.every || 5.5, H = spec.h || 8;
      return {
        radius: 30 + H,
        draw: function (pen, t) {
          var phase = ((t + seed * 1.7) % every) / every;
          var w0 = water(ctx);
          if (phase > 0.42) {
            // between bursts, a skirt of foam where the water meets the rock
            pen.part(frame([spec.p[0], w0 + 0.12, spec.p[2]], spec.yaw || 0, 1), 'box', [0, 0, 0], [W, 0.1, 1.4], '#f4f8f8', { a: 0.6 });
            return;
          }
          var k = phase / 0.42;
          var f = frame([spec.p[0], w0, spec.p[2]], spec.yaw || 0, 1);
          for (var i = 0; i < 9; i++) {
            var u = (i + 0.5) / 9 - 0.5, h = H * (0.6 + hash(i + seed) * 0.6);
            var rise = Math.sin(k * Math.PI) * h, out = k * (1.5 + hash(i * 3 + seed) * 3);
            var s = 1.2 + k * 3 * (0.6 + hash(i * 7) * 0.8);
            pen.part(f, 'sph', [u * W, rise * 0.9, out], [s, s * 1.2, s], '#ffffff', { a: 0.7 * (1 - k) });
          }
          pen.part(f, 'box', [0, 0.1, 0.6], [W * 1.2, 0.12, 2.6], '#f4f8f8', { a: 0.8 * (1 - k * 0.5) });
        }
      };
    });

    /* The lighthouse's beam: two long shafts of light turning slowly round
       the lantern; rose-coloured while the sirens sing. */
    Rigs.register('sirenreef_beam', function (spec, ctx) {
      var L = spec.len || 140;
      return {
        radius: L + 20,
        draw: function (pen, t) {
          var rose = singing(ctx);
          var col = rose ? '#ffb0e0' : '#fff2c0';
          var a = t * 0.55;
          var f = frame(spec.p, a, 1);
          pen.part(f, 'sph', [0, 0, 0], [3.2, 3.2, 3.2], col, { a: 0.6, m: 'neon' });
          [1, -1].forEach(function (e) {
            for (var i = 0; i < 4; i++) {
              var z = e * (L / 8 + i * L / 4), w = 1.6 + i * 1.6;
              pen.part(f, 'box', [0, -i * 0.6, z], [w, w * 0.7, L / 4], col, { a: 0.16 - i * 0.03, m: 'neon' });
            }
          });
        }
      };
    });

    /* Gannets: big white seabirds with black wingtips wheeling high over the
       sea -- every so often one folds its wings and plunges straight in. */
    Rigs.register('sirenreef_gannets', function (spec, ctx) {
      var n = spec.n || 4, R = spec.r || 40, seed = spec.seed || 0;
      return {
        radius: R + 80,
        blocks: true,
        draw: function (pen, t) {
          var w0 = water(ctx);
          for (var i = 0; i < n; i++) {
            var cycle = 14 + hash(i + seed) * 8, u = ((t + hash(i * 3 + seed) * cycle) % cycle) / cycle;
            var a = t * 0.15 + i * TAU / n + seed;
            var p = [spec.p[0] + Math.cos(a) * R, spec.p[1] + Math.sin(t * 0.3 + i) * 3, spec.p[2] + Math.sin(a) * R * 0.8];
            var dive = u > 0.82 ? (u - 0.82) / 0.18 : 0;
            if (dive > 0) {
              p[1] = lerp(p[1], w0 - 2, dive * dive);
              if (dive > 0.92) {
                var sk = (dive - 0.92) / 0.08;
                pen.part(frame([p[0], w0, p[2]], 0, 1), 'box', [0, 1.5 * sk, 0], [1.5 + sk, 3 * sk, 1.5 + sk], '#ffffff', { a: 0.7 * (1 - sk) });
                continue;
              }
            }
            var f = child(frame(p, a + Math.PI, 1), [0, 0, 0], dive > 0 ? 1.4 : 0, 0, 0);
            var flap = dive > 0 ? 0 : (Math.sin(t * 2 + i) > 0.4 ? Math.sin(t * 9 + i) * 0.5 : 0.05);
            pen.part(f, 'box', [0, 0, 0], [0.8, 0.7, 2.2], '#f6f6f2');
            pen.part(f, 'box', [0, 0.15, 1.4], [0.6, 0.6, 0.7], '#e8d890');
            pen.part(f, 'box', [0, 0.05, 2.0], [0.22, 0.25, 0.8], '#9aa4b0');
            pen.part(f, 'box', [0, 0, -1.5], [0.5, 0.1, 0.9], '#f6f6f2');
            [-1, 1].forEach(function (e) {
              var wf = child(f, [e * 0.4, 0.1, 0.2], 0, dive > 0 ? -e * 1.2 : 0, -e * flap);
              pen.part(wf, 'box', [e * 1.8, 0, 0], [3.6, 0.1, 1.1], '#f6f6f2');
              pen.part(wf, 'box', [e * 3.4, 0, -0.1], [0.9, 0.11, 0.9], '#1a1a1a');
            });
          }
        }
      };
    });

    /* Grey seals hauled out on a rock, heads up now and then, a flipper
       scratching -- come near and they flop off into the sea, to bob there
       watching you till you go. */
    Rigs.register('sirenreef_seals', function (spec, ctx) {
      var n = spec.n || 3, R = spec.r || 3, seed = spec.seed || 0, crew = [];
      for (var i = 0; i < n; i++) {
        var a = hash(seed + i) * TAU, rr = R * (0.2 + hash(seed + i * 5) * 0.8);
        crew.push({ x: Math.cos(a) * rr, z: Math.sin(a) * rr, yaw: hash(i * 9 + seed) * TAU, off: 0 });
      }
      return {
        radius: R + 40,
        blocks: true,
        update: function (dt) {
          var threat = nearest(ctx, spec.p, 14);
          crew.forEach(function (c) { c.off = clamp(c.off + (threat ? dt * 1.2 : -dt * 0.08), 0, 1); });
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var w0 = water(ctx);
          crew.forEach(function (c, i) {
            var grey = ['#7a7e84', '#8a8a86', '#6a6e74'][i % 3];
            if (c.off > 0.3) {
              // in the water: just the head, bobbing, watching
              var a = c.yaw + 1.2, d = R + 6 + i * 2;
              var hp = [spec.p[0] + Math.cos(a) * d, w0 - 0.2 + Math.sin(t * 1.5 + i) * 0.2, spec.p[2] + Math.sin(a) * d];
              var hf = frame(hp, Math.atan2(spec.p[0] - hp[0], spec.p[2] - hp[2]), 1);
              pen.part(hf, 'box', [0, 0.3, 0], [0.9, 0.8, 1.0], grey);
              pen.part(hf, 'box', [0, 0.25, 0.55], [0.5, 0.4, 0.3], '#5a5e64');
              pen.part(hf, 'box', [-0.22, 0.55, 0.5], [0.12, 0.12, 0.04], '#111111');
              pen.part(hf, 'box', [0.22, 0.55, 0.5], [0.12, 0.12, 0.04], '#111111');
              return;
            }
            var f = frame([spec.p[0] + c.x, spec.p[1], spec.p[2] + c.z], c.yaw, 1);
            var up = Math.max(0, Math.sin(t * 0.5 + i * 2.1 + seed)) * 0.9;
            pen.part(f, 'box', [0, 0.45, 0], [1.3, 0.9, 2.6], grey);
            pen.part(f, 'box', [0, 0.35, -1.6], [0.9, 0.6, 0.9], grey);
            pen.part(f, 'box', [0, 0.25, -2.2], [1.4, 0.12, 0.6], '#5a5e64', { ry: Math.sin(t * 2 + i) * 0.2 });
            pen.part(f, 'box', [0.1, 0.4, 0.2], [1.0, 0.04, 1.2], '#5a5e64');
            var hf = child(f, [0, 0.7, 1.2], -up, 0, 0);
            pen.part(hf, 'box', [0, 0.2, 0.4], [0.9, 0.8, 1.0], grey);
            pen.part(hf, 'box', [0, 0.1, 0.95], [0.5, 0.4, 0.3], '#5a5e64');
            pen.part(hf, 'box', [-0.22, 0.4, 0.9], [0.12, 0.12, 0.04], '#111111');
            pen.part(hf, 'box', [0.22, 0.4, 0.9], [0.12, 0.12, 0.04], '#111111');
            pen.part(child(f, [0.7, 0.3, 0.6], 0, 0, -0.6 - Math.max(0, Math.sin(t * 3 + i)) * 0.6), 'box', [0.35, 0, 0], [0.7, 0.12, 0.5], '#5a5e64');
          });
        }
      };
    });

    /* Puffins on the cliff tops: black backs, white fronts, great striped
       orange bills; standing about bobbing and turning their heads -- and
       off in a whirr of little wings at anybody who comes near. */
    Rigs.register('sirenreef_puffins', function (spec, ctx) {
      var n = spec.n || 5, R = spec.r || 4, seed = spec.seed || 0, crew = [], fly = 0;
      for (var i = 0; i < n; i++) {
        var a = hash(seed + i * 2) * TAU, rr = R * (0.2 + hash(seed + i * 7) * 0.8);
        crew.push({ x: Math.cos(a) * rr, z: Math.sin(a) * rr, yaw: hash(i + seed * 3) * TAU });
      }
      return {
        radius: R + 50,
        blocks: true,
        update: function (dt) {
          var threat = nearest(ctx, spec.p, 10);
          fly = threat ? Math.min(1, fly + dt * 0.7) : Math.max(0, fly - dt * 0.12);
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          crew.forEach(function (c, i) {
            var p = [spec.p[0] + c.x, spec.p[1], spec.p[2] + c.z], yaw = c.yaw + Math.sin(t * 0.7 + i) * 0.6;
            if (fly > 0) {
              var a = t * 1.4 + i * TAU / n;
              p = [lerp(p[0], spec.p[0] + Math.cos(a) * (R + 10), fly), p[1] + fly * (6 + i), lerp(p[2], spec.p[2] + Math.sin(a) * (R + 10), fly)];
              yaw = fly > 0.5 ? a + Math.PI : yaw;
            }
            var f = frame(p, yaw, 0.8);
            var bob = fly > 0 ? 0 : Math.abs(Math.sin(t * 2 + i * 1.3)) * 0.12;
            pen.part(f, 'box', [0, 0.7 + bob, 0], [0.7, 1.1, 0.7], '#1a1a1e');
            pen.part(f, 'box', [0, 0.65 + bob, 0.33], [0.5, 0.8, 0.08], '#f4f4f0');
            pen.part(f, 'box', [0, 1.45 + bob, 0.05], [0.6, 0.55, 0.6], '#1a1a1e');
            pen.part(f, 'box', [0, 1.4 + bob, 0.33], [0.46, 0.4, 0.06], '#f0eee8');
            pen.part(f, 'box', [0, 1.35 + bob, 0.5], [0.3, 0.36, 0.36], '#ff7a2a');
            pen.part(f, 'box', [0, 1.42 + bob, 0.58], [0.3, 0.08, 0.2], '#f0c040');
            pen.part(f, 'box', [-0.16, 0.08, 0.12], [0.18, 0.16, 0.36], '#ff7a2a');
            pen.part(f, 'box', [0.16, 0.08, 0.12], [0.18, 0.16, 0.36], '#ff7a2a');
            var flap = fly > 0 ? Math.sin(t * 30 + i) * 0.9 : 0;
            [-1, 1].forEach(function (e) {
              pen.part(child(f, [e * 0.36, 1.0 + bob, 0], 0, 0, -e * (0.15 + flap)), 'box', [e * 0.25, -0.2, 0], [0.5, 0.7, 0.5], '#1a1a1e');
            });
          });
        }
      };
    });

    /* Kelp standing up out of the deep and lying along the top of the
       water, swaying with the swell. */
    Rigs.register('sirenreef_kelp', function (spec, ctx) {
      var n = spec.n || 6, W = spec.w || 10, D = spec.d || 10, seed = spec.seed || 0, bed = spec.bed || -3;
      return {
        radius: Math.max(W, D) + 30,
        blocks: true,
        draw: function (pen, t) {
          if (!pen.near) return;
          var w0 = water(ctx);
          for (var i = 0; i < n; i++) {
            var x = spec.p[0] + (hash(i + seed) - 0.5) * W, z = spec.p[2] + (hash(i * 3 + seed) - 0.5) * D;
            var f = frame([x, bed, z], hash(i * 5 + seed) * TAU, 1);
            var seg = (w0 - bed + 0.6) / 3, cur = f;
            for (var s = 0; s < 3; s++) {
              cur = child(cur, [0, s === 0 ? 0 : seg, 0], Math.sin(t * 0.9 + i + s * 0.7) * 0.2, 0, Math.cos(t * 0.7 + i * 2 + s) * 0.15);
              pen.part(cur, 'box', [0, seg / 2, 0], [0.5, seg, 0.18], s === 2 ? '#7a6a2a' : '#5a5a22');
              pen.part(cur, 'box', [0.35, seg * 0.6, 0], [0.5, 0.3, 0.12], '#8a7a32');
            }
            pen.part(cur, 'box', [0.6, seg + 0.05, 0], [2.4, 0.08, 0.7], '#8a7a32', { ry: Math.sin(t * 0.5 + i) * 0.4 });
          }
        }
      };
    });

    /* The pearl beds: oysters on the lagoon floor, gaping and shutting in
       their own time, a pearl glowing inside each when it is open. */
    Rigs.register('sirenreef_oysters', function (spec, ctx) {
      var n = spec.n || 6, W = spec.w || 10, D = spec.d || 10, seed = spec.seed || 0;
      return {
        radius: Math.max(W, D) + 20,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var x = spec.p[0] + (hash(i + seed) - 0.5) * W, z = spec.p[2] + (hash(i * 7 + seed) - 0.5) * D;
            var f = frame([x, spec.p[1], z], hash(i * 3) * TAU, 1);
            var open = Math.max(0, Math.sin(t * 0.25 + i * 1.9 + seed));
            pen.part(f, 'box', [0, 0.15, 0], [1.6, 0.3, 1.3], '#8a8a80');
            pen.part(f, 'box', [0, 0.3, 0], [1.2, 0.04, 1.0], '#e8e0d8');
            pen.part(child(f, [0, 0.3, -0.6], -open * 0.9, 0, 0), 'box', [0, 0.12, 0.6], [1.6, 0.26, 1.3], '#9a9a8e');
            if (open > 0.3) pen.part(f, 'sph', [0, 0.5, 0], [0.4, 0.4, 0.4], '#fff6f0', { m: 'neon', a: 0.6 + 0.4 * open });
          }
        }
      };
    });

    /* The wreck's torn sails: ragged strips of canvas hanging off a yard,
       flogging in the wind, holes in them. */
    Rigs.register('sirenreef_sails', function (spec) {
      var W = spec.w || 10, H = spec.h || 7, seed = spec.seed || 0, n = spec.n || 6;
      return {
        radius: W + H + 20,
        blocks: true,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          for (var i = 0; i < n; i++) {
            if (hash(i + seed) < 0.18) continue;
            var x = -W / 2 + (i + 0.5) * W / n, len = H * (0.45 + hash(i * 3 + seed) * 0.55);
            var s = child(f, [x, 0, 0], Math.sin(t * 2.6 + i * 0.9 + seed) * 0.25 + 0.15, 0, Math.sin(t * 1.7 + i) * 0.06);
            pen.part(s, 'box', [0, -len * 0.3, 0], [W / n - 0.15, len * 0.6, 0.12], ['#d8d0b8', '#c8c0a6', '#e0d8c2'][i % 3]);
            var s2 = child(s, [0, -len * 0.6, 0], Math.sin(t * 3.1 + i * 1.3) * 0.35, 0, 0);
            pen.part(s2, 'box', [0, -len * 0.2, 0], [(W / n - 0.15) * (0.5 + hash(i * 11) * 0.4), len * 0.4, 0.1], '#c8c0a6');
          }
        }
      };
    });

    /* The drowned sailors' bell in its cote: swinging a little in the wind,
       swinging hard and tolling when the sirens start to sing. */
    Rigs.register('sirenreef_bell', function (spec, ctx) {
      var swing = 0, was = false, toll = 0;
      return {
        radius: 40,
        update: function (dt, t) {
          var on = singing(ctx);
          if (on && !was) { swing = 1; toll = t; if (ctx && ctx.sound) ctx.sound('sirenreef_bell', spec.p, 1); }
          was = on;
          swing = Math.max(on ? 0.5 : 0.08, swing - dt * 0.1);
          if (on && t - toll > 4) { toll = t; if (ctx && ctx.sound) ctx.sound('sirenreef_bell', spec.p, 0.7); }
        },
        draw: function (pen, t) {
          var a = Math.sin(t * 2.6) * swing * 0.6;
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], a, 0, 0);
          pen.part(f, 'box', [0, -0.2, 0], [0.3, 0.4, 0.3], '#3a3a40', { m: 'metal' });
          pen.part(f, 'cone', [0, -1.1, 0], [1.7, 1.5, 1.7], '#b89040', { m: 'metal' });
          pen.part(f, 'cyl', [0, -1.85, 0], [1.9, 0.18, 1.9], '#a88030', { m: 'metal' });
          pen.part(child(f, [0, -0.6, 0], -a * 1.4, 0, 0), 'sph', [0, -1.2, 0], [0.4, 0.4, 0.4], '#3a3a40', { m: 'metal' });
        }
      };
    });

    /* The sailor lashed to the Pulpit's mast (``mast_p``), his back to it,
       his wrists bound behind it -- he asked to hear the song.  When it
       starts he fights the ropes: straining against them, wrenching one way
       and the other, his head turned out to sea where they sing. */
    Rigs.register('sirenreef_sailor', function (spec, ctx) {
      var mast = spec.mast_p || [spec.p[0], spec.p[1], spec.p[2] + 1.0];
      var face = spec.yaw || 0, look = 0, last = null;
      // he stands with his back against it: the mast's radius and his half depth
      var at = [mast[0] + Math.sin(face) * 1.15, spec.p[1], mast[2] + Math.cos(face) * 1.15];
      return {
        radius: 40,
        draw: function (pen, t) {
          var M = global.Mannequin;
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1);
          last = t;
          var on = singing(ctx);
          var strain = on ? 0.08 + Math.abs(Math.sin(t * 5)) * 0.1 : 0;
          var f = frame(at, face, 1);
          if (M) {
            look += ((on ? Math.sin(t * 1.7) * 0.9 : Math.sin(t * 0.4) * 0.5) - look) * Math.min(1, dt * 3);
            var o = { t: t, hat: global.PBFolk ? global.PBFolk.HATS.sou : 'bandana', hatColour: '#e0b830',
                      kit: [{ k: 'neckerchief', c: '#c8302a' }],
                      lean: strain, twist: on ? Math.sin(t * 3) * 0.28 : Math.sin(t * 0.3) * 0.05,
                      sway: on ? Math.sin(t * 6) * 0.06 : 0, turn: look, nod: on ? -0.25 : 0.05,
                      // his wrists behind the mast, bound, wrenching at it
                      aimL: [0.78, 0.62 + (on ? Math.sin(t * 7) * 0.15 : 0), -1.25],
                      aimR: [-0.78, 0.62 + (on ? Math.sin(t * 7 + 1) * 0.15 : 0), -1.25],
                      ll: on ? Math.sin(t * 4) * 0.08 : 0, rl: on ? -Math.sin(t * 4) * 0.08 : 0 };
            FOLKS.person(pen, f, o);
          }
          // the ropes round him and the mast, at his thighs, his middle, his chest
          // (the one at his chest round his arms too), and back round the mast
          [1.4, 2.6, 3.5].forEach(function (y, i) {
            var w = [2.16, 2.28, 3.7][i], front = 0.62 + (i === 1 ? strain * 0.6 : 0);
            pen.part(f, 'box', [0, y, front], [w, 0.18, 0.12], '#c8a878');
            pen.part(f, 'box', [w / 2, y, (front - 1.8) / 2], [0.12, 0.18, front + 1.8], '#c8a878');
            pen.part(f, 'box', [-w / 2, y, (front - 1.8) / 2], [0.12, 0.18, front + 1.8], '#c8a878');
            pen.part(f, 'box', [0, y, -1.8], [w, 0.18, 0.12], '#c8a878');
          });
        }
      };
    });

    /* The lighthouse keeper's cat, on the gallery rail: tail swinging, head
       turning to keep an eye on the nearest of you; its fur up while the
       sirens sing. */
    Rigs.register('sirenreef_cat', function (spec, ctx) {
      var look = 0;
      return {
        radius: 30,
        blocks: true,
        update: function (dt) {
          var who = nearest(ctx, spec.p, 60);
          var want = who ? Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) - (spec.yaw || 0) : 0;
          want = clamp(Math.atan2(Math.sin(want), Math.cos(want)), -1.4, 1.4);
          look += (want - look) * Math.min(1, dt * 3);
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var up = singing(ctx) ? 1.15 : 1;
          var f = frame(spec.p, spec.yaw || 0, up);
          var coat = '#2a2a2e';
          pen.part(f, 'box', [0, 0.45, 0], [0.8, 0.8, 1.4], coat);
          pen.part(f, 'box', [0, 0.25, 0.55], [0.7, 0.5, 0.4], coat);
          var hf = child(f, [0, 1.0, 0.55], 0, look, 0);
          pen.part(hf, 'box', [0, 0.25, 0.1], [0.75, 0.65, 0.65], coat);
          pen.part(hf, 'box', [-0.25, 0.7, 0.1], [0.18, 0.3, 0.15], coat);
          pen.part(hf, 'box', [0.25, 0.7, 0.1], [0.18, 0.3, 0.15], coat);
          pen.part(hf, 'box', [-0.17, 0.32, 0.44], [0.14, 0.1, 0.04], '#d8e84a', { m: 'neon' });
          pen.part(hf, 'box', [0.17, 0.32, 0.44], [0.14, 0.1, 0.04], '#d8e84a', { m: 'neon' });
          pen.part(hf, 'box', [0, 0.18, 0.44], [0.12, 0.08, 0.04], '#e8a0a8');
          var tl = child(f, [0, 0.3, -0.7], 0.3 + Math.sin(t * 2.2) * 0.4, Math.sin(t * 1.6) * 0.6, 0);
          pen.part(tl, 'box', [0, 0, -0.5], [0.18, 0.18, 1.0], coat);
          pen.part(child(tl, [0, 0, -1.0], -0.9, 0, 0), 'box', [0, 0, -0.35], [0.18, 0.18, 0.7], coat);
        }
      };
    });

    /* A message in a bottle, bobbing in the shallows; it catches the light. */
    Rigs.register('sirenreef_bottle', function (spec, ctx) {
      var seed = spec.seed || 0;
      return {
        radius: 20,
        draw: function (pen, t) {
          if (!pen.near) return;
          var w0 = water(ctx);
          var f = frame([spec.p[0] + Math.sin(t * 0.3 + seed) * 0.6, w0 + 0.1 + Math.sin(t * 1.3 + seed) * 0.12, spec.p[2]],
                        Math.sin(t * 0.2 + seed) * 0.8, 1);
          pen.part(f, 'cyl', [0, 0, 0], [0.5, 1.2, 0.5], '#5aa86a', { a: 0.7, rx: Math.PI / 2 - 0.2 + Math.sin(t * 1.1) * 0.15 });
          pen.part(f, 'box', [0, 0.05, 0.1], [0.24, 0.24, 0.7], '#f0e6c8', { rx: -0.2 });
          pen.part(f, 'box', [0, 0.15, 0.75], [0.2, 0.2, 0.25], '#8a5a2a');
          var glint = Math.max(0, Math.sin(t * 1.9 + seed * 3)) > 0.97 ? 1 : 0;
          if (glint) pen.part(f, 'sph', [0, 0.35, 0], [0.7, 0.7, 0.7], '#ffffff', { m: 'neon', a: 0.9 });
        }
      };
    });

    /* The storm going away over the sea: banks of dark cloud low on the
       horizon, lightning flickering in them, thunder a long way off. */
    Rigs.register('sirenreef_storm', function (spec, ctx) {
      var W = spec.w || 260, seed = spec.seed || 0, next = 0, bolt = -9, at = 0;
      return {
        radius: W + 200,
        update: function (dt, t) {
          if (t > next) {
            bolt = t; at = (hash(Math.floor(t) + seed) - 0.5) * W * 0.8;
            next = t + 3 + hash(Math.floor(t * 3) + seed) * 7;
            if (ctx && ctx.sound2d) ctx.sound2d('pb_thunder_far', 0.25);
          }
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          for (var i = 0; i < 9; i++) {
            var x = (i / 8 - 0.5) * W, h = 30 + hash(i + seed) * 26;
            pen.part(f, 'sph', [x, h * 0.4, (hash(i * 3) - 0.5) * 40], [60 + hash(i * 5) * 40, h, 40], ['#3a4050', '#4a5060', '#2e3442'][i % 3], { a: 0.85 });
          }
          var k = t - bolt;
          if (k < 0.35 && (k < 0.08 || (k > 0.15 && k < 0.24))) {
            var b = child(f, [at, 30, 0], 0, 0, 0);
            var y = 0, x = 0;
            for (var s = 0; s < 5; s++) {
              var nx = x + (hash(s + Math.floor(bolt * 10)) - 0.5) * 10, ny = y - 7;
              pen.part(b, 'box', [(x + nx) / 2, (y + ny) / 2, 0], [0.8, 7.4, 0.8], '#e8f0ff', { m: 'neon', rz: Math.atan2(nx - x, 7) });
              x = nx; y = ny;
            }
            pen.part(f, 'sph', [at, 26, -6], [70, 30, 30], '#c8d4ff', { a: 0.25, m: 'neon' });
          }
        }
      };
    });

    /* A tide pool's life: anemones opening and closing their tentacles, a
       starfish creeping round. */
    Rigs.register('sirenreef_anemones', function (spec, ctx) {
      var n = spec.n || 5, W = spec.w || 8, D = spec.d || 6, seed = spec.seed || 0;
      return {
        radius: Math.max(W, D) + 20,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var x = spec.p[0] + (hash(i + seed) - 0.5) * W, z = spec.p[2] + (hash(i * 5 + seed) - 0.5) * D;
            var col = ['#e84a6a', '#f0904a', '#5ac87a', '#c86ae8'][i % 4];
            var f = frame([x, spec.p[1], z], 0, 0.9 + hash(i) * 0.4);
            pen.part(f, 'cyl', [0, 0.3, 0], [0.7, 0.6, 0.7], col);
            var open = 0.4 + 0.6 * Math.max(0, Math.sin(t * 0.6 + i * 1.7));
            for (var k = 0; k < 6; k++) {
              var a = k * TAU / 6 + i;
              pen.part(child(f, [Math.cos(a) * 0.25, 0.6, Math.sin(a) * 0.25], Math.sin(a) * open, 0, -Math.cos(a) * open),
                       'box', [0, 0.25, 0], [0.12, 0.5, 0.12], col);
            }
          }
          var sa = t * 0.05 + seed;
          var sf = frame([spec.p[0] + Math.cos(sa) * W * 0.3, spec.p[1] + 0.05, spec.p[2] + Math.sin(sa) * D * 0.3], sa * 3, 1);
          for (var j = 0; j < 5; j++) pen.part(sf, 'box', [Math.cos(j * TAU / 5) * 0.45, 0.06, Math.sin(j * TAU / 5) * 0.45], [0.9, 0.12, 0.3], '#f08a3a', { ry: -j * TAU / 5 });
        }
      };
    });

    /* A pearl diver working the beds by her raft: swimming out on the top
       of the water, taking a breath and going down to the bed, coming up
       with her basket and swimming about again -- and when the sirens sing
       she swims for her raft, sits on its edge with her feet in the water
       and clamps her hands over her head till it stops. */
    Rigs.register('sirenreef_diver', function (spec, ctx) {
      var seed = spec.seed || 0, safe = 0, heading = 0, lastP = null, swum = 0;
      var raft = spec.raft_p || [spec.p[0], spec.p[1], spec.p[2]];
      var dir = spec.p[0] > raft[0] ? 1 : -1;                     // from the raft toward the lagoon
      var home = [spec.p[0] + dir * 4, spec.p[2]];                // where she works, clear of the raft
      var seat = [raft[0] + dir * 1.75, raft[1], raft[2] - 0.9];   // on the raft's lagoon edge
      var bed = spec.bed === undefined ? -2.6 : spec.bed;
      var SWIMMER = { hat: 'bandana', hatColour: '#2a2a2e', t: 0 };
      return {
        radius: 40,
        update: function (dt) { safe = singing(ctx) ? Math.min(1, safe + dt * 0.5) : Math.max(0, safe - dt * 0.3); },
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!pen.near || !M) return;
          var w0 = water(ctx);
          var o = M.merge(SWIMMER, { t: t });
          if (safe > 0.9) {
            // sat on the edge, feet in the water, hands clamped over her head
            var sf = frame([seat[0], seat[1] - 0.5, seat[2]], dir > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
            o = M.merge(o, { sit: 'chair', seat: 0.5, lean: 0.25, nod: 0.45, aimL: [0.35, 3.95, 0.25], aimR: [-0.35, 3.95, 0.25],
                             ll: 0.1 + Math.sin(t * 1.3) * 0.08, rl: 0.1 - Math.sin(t * 1.3) * 0.08 });
            FOLKS.person(pen, sf, o);
            return;
          }
          var cyc = ((t * 0.08 + seed) % 1 + 1) % 1;
          var swim = [home[0] + Math.sin(t * 0.2 + seed) * 3, home[1] + Math.cos(t * 0.17 + seed) * 3];
          var toward = safe > 0 ? [seat[0] + dir * 3.4, seat[2]] : swim;
          var p = [swim[0] + (toward[0] - swim[0]) * Math.min(1, safe * 1.25), swim[1] + (toward[1] - swim[1]) * Math.min(1, safe * 1.25)];
          if (lastP) {
            var dx = p[0] - lastP[0], dz = p[1] - lastP[1], d = Math.hypot(dx, dz);
            if (d > 1e-4) { heading += ((Math.atan2(dx, dz) - heading + 3 * Math.PI) % TAU - Math.PI) * Math.min(1, d * 2); swum += d; }
          }
          lastP = p;
          if (safe > 0) heading += ((Math.atan2(-dir, 0) - heading + 3 * Math.PI) % TAU - Math.PI) * Math.min(1, safe * 0.2);
          // down: from 0.55 to 0.85 of her round she is on the bed; she
          // ducks under before it and comes up with the basket after
          var under = cyc > 0.55 && cyc < 0.85 && safe <= 0;
          var dive = safe > 0 ? 0 : (cyc < 0.5 ? 0 : (cyc < 0.55 ? (cyc - 0.5) / 0.05 : (cyc < 0.85 ? 1 : (cyc < 0.9 ? 1 - (cyc - 0.85) / 0.05 : 0))));
          var depth = smoothstep(dive);
          var y = lerp(w0 - 0.12, bed + 0.6, depth);
          var s = frame([p[0], y, p[1]], heading, 1);
          // lying on the water face down, head forward: her feet behind
          var body = child(s, [0, 0, -2.8], Math.PI / 2 + depth * 0.25, 0, 0);
          var stroke = (swum / 2.2) % 1, sw = Math.sin(stroke * TAU);
          var reach = under ? 0.5 + 0.5 * Math.sin(t * 2) : 0;
          o = M.merge(o, { nod: -0.85, spread: 0.12 + Math.max(0, sw) * 0.15,
                           ll: sw * 0.15, rl: -sw * 0.15, lk: Math.max(0, -sw) * 0.5, rk: Math.max(0, -sw) * 0.5,
                           la: under ? -2.4 + reach * 0.4 : -Math.PI + Math.max(0, sw) * 0.85,
                           ra: under ? -2.4 + reach * 0.4 : -Math.PI + Math.max(0, sw) * 0.85,
                           lx: under ? 0.3 : 0.1 + Math.max(0, sw) * 1.2, rx: under ? 0.3 : 0.1 + Math.max(0, sw) * 1.2 });
          if (cyc > 0.85 && safe <= 0) {
            // back up with what she found
            o.holdL = function (pen2, hf) { pen2.part(hf, 'box', [0, -0.35, 0.1], [0.9, 0.7, 0.9], '#a88a5a'); };
            o.la = -1.9; o.lx = 0.2;
          }
          FOLKS.person(pen, body, o);
        }
      };
    });

    /* The Lorelei's figurehead: her painted eyes kindle when the sirens
       sing, and a light comes off her gilding. */
    Rigs.register('sirenreef_eyes', function (spec, ctx) {
      var glow = 0;
      return {
        radius: 40,
        update: function (dt) { glow = singing(ctx) ? Math.min(1, glow + dt * 0.8) : Math.max(0, glow - dt * 0.5); },
        draw: function (pen, t) {
          if (glow <= 0.01) return;
          var f = frame(spec.p, 0, 1);
          [-0.3, 0.3].forEach(function (e) {
            pen.part(f, 'sph', [e, 0, 0], [0.7, 0.7, 0.7], '#bff6ff', { m: 'neon', a: glow * (0.6 + 0.3 * Math.sin(t * 4)) });
          });
          pen.part(f, 'sph', [0, -1.5, 0.4], [4, 6, 2], '#ffd27a', { m: 'neon', a: glow * 0.12 });
        }
      };
    });

    /* A rainbow standing out over the sea behind the storm. */
    Rigs.register('sirenreef_rainbow', function (spec) {
      var R = spec.r || 120;
      var BANDS = ['#ff4a4a', '#ff9a3a', '#ffe84a', '#5ae86a', '#4aa8ff', '#6a5aff', '#b04aff'];
      return {
        radius: R + 60,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          var a = 0.08 + 0.04 * Math.sin(t * 0.05);
          for (var s = 0; s < 16; s++) {
            var u = (s + 0.5) / 16 * Math.PI;
            for (var bnd = 0; bnd < BANDS.length; bnd++) {
              var r = R - bnd * 2.2;
              pen.part(f, 'box', [Math.cos(u) * r, Math.sin(u) * r, 0], [2.2, R * Math.PI / 16 + 0.6, 0.4], BANDS[bnd],
                       { a: a, m: 'neon', rz: u });
            }
          }
        }
      };
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('sirenreef_bell', function (vol) {
      this.tone({ type: 'sine', freq: 392, freqEnd: 390, dur: 2.6, gain: 0.08 * vol });
      this.tone({ type: 'sine', freq: 784, freqEnd: 780, dur: 1.8, gain: 0.04 * vol });
      this.tone({ type: 'triangle', freq: 1175, freqEnd: 1170, dur: 1.0, gain: 0.02 * vol });
    });
    GA.register('pb_thunder_far', function (vol) {
      this.noise({ filter: 'lowpass', freq: 220, freqEnd: 60, dur: 2.6, gain: 0.35 * vol });
    });
  }

  // =========================================================== the arrival
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, outBack = K.outBack, dot = K.dot, additive = K.additive;
    var roundRect = K.roundRect, between = K.between, wobble = K.wobble;
    var PB = global.PBIntro || {};

    /* A siren in silhouette on her rock: tail curled down into the sea, hair
       streaming, combing it -- or arms wide, singing. */
    var siren2d = function (ctx, x, y, s, t, sing, dive) {
      ctx.save(); ctx.translate(x, y + dive * 220); ctx.scale(s, s); ctx.rotate(dive * 1.2);
      ctx.fillStyle = '#1f9a8a';
      ctx.beginPath(); ctx.moveTo(-30, -10); ctx.quadraticCurveTo(20, 30, 70, 50); ctx.lineTo(60, 64);
      ctx.quadraticCurveTo(0, 40, -36, 10); ctx.fill();
      ctx.fillStyle = '#9a5ad8';
      ctx.beginPath(); ctx.moveTo(62, 52); ctx.lineTo(100 + Math.sin(t * 3) * 6, 36); ctx.lineTo(96, 76 + Math.sin(t * 3) * 6); ctx.fill();
      ctx.fillStyle = '#f0c8a8';
      ctx.fillRect(-26, -80, 34, 70);
      ctx.beginPath(); ctx.arc(-9, -98, 18, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#d8402a';
      ctx.beginPath(); ctx.moveTo(-28, -112); ctx.quadraticCurveTo(-70 - Math.sin(t * 2) * 10, -60, -60 - Math.sin(t * 2.4) * 14, 0);
      ctx.lineTo(-34, -10); ctx.quadraticCurveTo(-36, -70, -2, -114); ctx.fill();
      ctx.strokeStyle = '#f0c8a8'; ctx.lineWidth = 9; ctx.lineCap = 'round';
      ctx.beginPath();
      if (sing) {
        ctx.moveTo(-24, -70); ctx.lineTo(-64, -120 + Math.sin(t * 3) * 6);
        ctx.moveTo(6, -70); ctx.lineTo(46, -122 - Math.sin(t * 3) * 6);
      } else {
        ctx.moveTo(-24, -70); ctx.lineTo(-40, -110 + Math.sin(t * 4) * 10);
        ctx.moveTo(6, -70); ctx.lineTo(22, -50);
      }
      ctx.stroke();
      if (sing) {
        additive(ctx, function () { dot(ctx, '#bff6ff', -15, -100, 7, 0.9); dot(ctx, '#bff6ff', -3, -100, 7, 0.9); });
      } else {
        ctx.fillStyle = '#e8c868'; ctx.fillRect(18, -58, 14, 18);
      }
      ctx.restore();
    };

    var note2d = function (ctx, x, y, s, colour, a) {
      ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.scale(s, s);
      ctx.fillStyle = colour; ctx.strokeStyle = colour; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.ellipse(0, 0, 9, 7, -0.4, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.moveTo(8, -2); ctx.lineTo(8, -34); ctx.quadraticCurveTo(20, -26, 22, -14); ctx.stroke();
      ctx.restore();
    };

    Intro.register('pb_sirenreef', {
      name: "Siren's Reef",
      tagline: 'They sing, and you walk into the sea. Put rock between you -- or strike them silent.',
      accent: '#ff8ad8',
      cues: [[0.2, 'pb_waves', 0.8], [1.0, 'pb_twist_sirens', 0.9], [1.9, 'pb_siren_song', 0.9],
             [3.3, 'pb_pistol', 0.8], [3.4, 'pb_siren_shriek', 0.9], [3.6, 'pb_coins', 0.5]],
      shakes: [[3.35, 2, 0.25]],
      tagY: 650, tagAt: 4.0,
      setup: function (r) {
        var d = { cols: [], notes: [], spray: [] };
        for (var i = 0; i < 26; i++) d.cols.push([i * 64 - 20, between(r, 470, 600), between(r, 0, 1)]);
        for (var n = 0; n < 14; n++) d.notes.push([between(r, 0, 1), between(r, -60, 60), r()]);
        for (var s = 0; s < 10; s++) d.spray.push([between(r, 0, VW), between(r, 0, 1)]);
        return d;
      },
      draw: function (ctx, t, d) {
        // a storm going away, the sun breaking low under it
        var sky = ctx.createLinearGradient(0, 0, 0, 560);
        sky.addColorStop(0, '#3a4668'); sky.addColorStop(0.55, '#a8869a'); sky.addColorStop(1, '#f2c49e');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        additive(ctx, function () { dot(ctx, '#fff0c8', 300, 470, 260, 0.6); });
        ctx.fillStyle = 'rgba(40,46,64,0.85)';
        for (var c = 0; c < 6; c++) {
          ctx.beginPath(); ctx.ellipse(160 + c * 280, 150 + (c % 2) * 40, 240, 70, 0, 0, Math.PI * 2); ctx.fill();
        }
        // the rainbow out over the sea
        ctx.save(); ctx.globalAlpha = 0.18; ctx.lineWidth = 9;
        ['#ff4a4a', '#ff9a3a', '#ffe84a', '#5ae86a', '#4aa8ff', '#8a5aff'].forEach(function (col, i) {
          ctx.strokeStyle = col; ctx.beginPath(); ctx.arc(1200, 560, 330 - i * 9, Math.PI * 1.05, Math.PI * 1.95); ctx.stroke();
        });
        ctx.restore();
        // the lighthouse far off on its headland, its beam turning
        ctx.fillStyle = '#3a4048'; ctx.fillRect(1290, 440, 220, 120);
        ctx.fillStyle = '#e8e4da'; ctx.fillRect(1380, 330, 34, 110);
        ctx.fillStyle = '#b83a2a'; ctx.fillRect(1380, 360, 34, 10); ctx.fillRect(1380, 395, 34, 10); ctx.fillRect(1374, 316, 46, 14);
        var sweep = t * 1.4;
        additive(ctx, function () {
          ctx.fillStyle = t > 1.0 ? 'rgba(255,176,224,0.07)' : 'rgba(255,242,192,0.07)';
          ctx.beginPath(); ctx.moveTo(1397, 322); ctx.lineTo(1397 + Math.cos(sweep) * 900, 322 + Math.sin(sweep) * 60 - 18);
          ctx.lineTo(1397 + Math.cos(sweep) * 900, 322 + Math.sin(sweep) * 60 + 18); ctx.fill();
          dot(ctx, '#fff6d0', 1397, 322, 22, 0.8);
        });
        // the sea, the swell
        ctx.fillStyle = '#2a7a7a'; ctx.fillRect(0, 540, VW, 360);
        if (PB.waves) { PB.waves(ctx, 548, '#3a9a8a', t, 3, 1.2, 0.8); PB.waves(ctx, 600, '#4aaa9a', t * 1.3, 2, 1.0, 0.6); }
        // the broken wreck on the reef in the middle distance
        ctx.fillStyle = '#4a3826';
        ctx.beginPath(); ctx.moveTo(560, 548); ctx.lineTo(600, 470); ctx.lineTo(700, 482); ctx.lineTo(712, 548); ctx.fill();
        ctx.beginPath(); ctx.moveTo(760, 548); ctx.lineTo(772, 476); ctx.lineTo(880, 452); ctx.lineTo(905, 548); ctx.fill();
        ctx.fillStyle = '#33261a'; ctx.fillRect(640, 380, 8, 100); ctx.fillRect(820, 360, 8, 100);
        ctx.fillStyle = 'rgba(216,208,184,0.8)'; ctx.fillRect(618, 395, 50, 34); ctx.fillRect(800, 380, 46, 40);
        // the reef: basalt columns, stepped, black against the light
        d.cols.forEach(function (cl, i) {
          if (cl[0] > 980 && cl[0] < 1260) return;
          ctx.fillStyle = ['#2e3238', '#383d44', '#262a30'][i % 3];
          ctx.fillRect(cl[0], cl[1] + 80, 62, 900);
          ctx.fillStyle = 'rgba(120,128,140,0.35)'; ctx.fillRect(cl[0], cl[1] + 80, 62, 6);
        });
        // the siren's rock and the siren on it; she sings, and is struck
        var sx = 1120, sy = 640;
        ctx.fillStyle = '#262a30'; ctx.fillRect(sx - 70, sy, 150, 300); ctx.fillRect(sx + 40, sy - 50, 60, 350);
        var sing = t > 1.0 && t < 3.4, dive = clamp((t - 3.4) / 0.7, 0, 1);
        if (dive < 1) siren2d(ctx, sx, sy, 1.15, t, sing, dive);
        if (dive > 0 && dive < 1) {
          for (var sp = 0; sp < 12; sp++) {
            var a = sp / 12 * Math.PI;
            ctx.fillStyle = 'rgba(240,250,250,' + (0.8 * (1 - dive)) + ')';
            ctx.beginPath(); ctx.arc(sx + Math.cos(a) * 60 * dive * 2, sy + 40 - Math.sin(a) * 90 * dive, 10, 0, Math.PI * 2); ctx.fill();
          }
        }
        // the song: notes streaming from her across to the pirate
        var px = lerp(330, 760, seg(t, 1.2, 3.3)), py = 720;
        if (sing) {
          d.notes.forEach(function (n, i) {
            var u = (n[0] + t * 0.45) % 1;
            var nx = lerp(sx - 40, px + 30, u), ny = lerp(sy - 110, py - 120, u) - Math.sin(u * Math.PI) * 120 + n[1] * 0.5;
            note2d(ctx, nx, ny, 1.1, ['#ff8ad8', '#c88aff', '#ffd27a', '#8ae8ff'][i % 4], Math.sin(u * Math.PI) * 0.9);
          });
        }
        // our Corsair: chest in his arms, dazed, walking to her -- till she dives
        if (PB.pirate) {
          var dazed = sing ? 1 : 0, free = t > 3.5;
          PB.pirate(ctx, px, py, 1.05, dazed ? t * 0.55 : t, 0, 0, 1);
          ctx.fillStyle = '#7a4a26'; ctx.fillRect(px - 4, py - 86, 54, 32); ctx.fillStyle = '#e8b830'; ctx.fillRect(px - 4, py - 74, 54, 4);
          if (dazed) {
            for (var h = 0; h < 3; h++) {
              var ha = t * 3 + h * 2.1;
              note2d(ctx, px + Math.cos(ha) * 40, py - 190 + Math.sin(ha) * 10, 0.7, '#ff8ad8', 0.9);
            }
          }
          if (free && t < 4.2) additive(ctx, function () { dot(ctx, '#fff6c8', px, py - 150, 40 * (4.2 - t), 0.8); });
        }
        // a crewmate's shot from off to the left: the flash
        if (t > 3.25 && t < 3.45) additive(ctx, function () { dot(ctx, '#fff2c0', 60, 690, 50, 0.9); });
        // spray and the rose haze of the song
        d.spray.forEach(function (s, i) {
          var k = ((t * 0.4 + s[1]) % 1);
          ctx.fillStyle = 'rgba(244,248,248,' + (0.35 * (1 - k)) + ')';
          ctx.beginPath(); ctx.ellipse(s[0], 560 - k * 80, 30 + k * 40, 12 + k * 20, 0, 0, Math.PI * 2); ctx.fill();
        });
        if (sing) {
          var hz = ctx.createRadialGradient(VW / 2, VH / 2, 300, VW / 2, VH / 2, 900);
          hz.addColorStop(0, 'rgba(255,140,210,0)'); hz.addColorStop(1, 'rgba(200,80,180,' + (0.35 * seg(t, 1.0, 2.2)) + ')');
          ctx.fillStyle = hz; ctx.fillRect(0, 0, VW, VH);
        }
      },
      title: function (ctx, t, d, run) {
        // a scallop shell of a plaque, pearls along its edge, letters in rose and gold
        var at = 2.9;
        if (t < at) return;
        var k = outBack(seg(t, at, at + 0.45), 1.6);
        ctx.save();
        ctx.translate(800, 210);
        ctx.scale(k * 0.88, k * 0.88);
        ctx.rotate(wobble(t, at + 0.45, 0.02, 9, 5));
        ctx.fillStyle = 'rgba(30,20,40,0.35)'; roundRect(ctx, -500, -60, 1010, 150, 70); ctx.fill();
        var g = ctx.createLinearGradient(0, -80, 0, 80);
        g.addColorStop(0, '#f8e6de'); g.addColorStop(1, '#d8a8a0');
        ctx.fillStyle = g; roundRect(ctx, -510, -74, 1020, 150, 70); ctx.fill();
        ctx.strokeStyle = 'rgba(160,100,110,0.5)'; ctx.lineWidth = 3;
        for (var r = -9; r <= 9; r++) { ctx.beginPath(); ctx.moveTo(r * 50, 76); ctx.lineTo(r * 54, -74); ctx.stroke(); }
        for (var p = -12; p <= 12; p++) {
          additive(ctx, function () { dot(ctx, '#ffffff', p * 40, -76, 7, 0.5); });
          ctx.fillStyle = '#f6f2ee'; ctx.beginPath(); ctx.arc(p * 40, -76, 8, 0, Math.PI * 2); ctx.fill();
        }
        ctx.globalAlpha = run.alpha;
        ctx.font = 'bold 22px ' + HEAVY; ctx.textAlign = 'center'; ctx.fillStyle = '#5a2a3a';
        ctx.fillText('PLUNDER BAY', 0, -96);
        if (PB.titleText) PB.titleText(ctx, (run.info.name || "Siren's Reef").toUpperCase(), 0, 4, 820, 84, '#ffd27a', '#5a1a3a', 9);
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
    /* A siren in the picture's own boxes: seated at (x, y, z) facing yaw,
       arms flung up, singing. */
    var siren3d = function (k, x, y, z, yaw, sc) {
      var c = Math.cos(yaw), sn = Math.sin(yaw);
      function P(dx, dy, dz) { return [x + (dx * c + dz * sn) * sc, y + dy * sc, z + (-dx * sn + dz * c) * sc]; }
      function B(dx, dy, dz, w, h, d, col, o) {
        o = o || {};
        var r = o.r || [0, 0, 0];
        k.box(P(dx, dy, dz), [w * sc, h * sc, d * sc], col, { r: [r[0], r[1] + yaw, r[2]], m: o.m, a: o.a });
      }
      var skin = '#f0c8a8', hair = '#d8402a', t0 = '#1f9a8a', t1 = '#27b8a0', fin = '#9a5ad8';
      B(0, 0.65, 0.4, 1.4, 0.7, 1.4, t0);
      B(0, 0.3, 1.5, 1.1, 0.6, 1.2, t1, { r: [0.55, 0, 0] });
      B(0, -0.45, 2.3, 0.85, 0.5, 1.1, t0, { r: [1.0, 0, 0] });
      B(0, -1.3, 2.8, 0.6, 0.4, 0.9, t1, { r: [1.3, 0, 0] });
      B(0, -1.9, 3.1, 2.3, 0.12, 0.9, fin, { r: [1.1, 0, 0.3] });
      B(0, 0.9, 0, 1.4, 0.7, 1.0, t0);
      B(0, 1.25, 0, 1.3, 0.16, 0.95, '#f6e0d6');
      B(0, 2.05, 0, 1.15, 1.4, 0.75, skin);
      B(-0.3, 2.4, 0.4, 0.42, 0.36, 0.1, '#f2d6e6');
      B(0.3, 2.4, 0.4, 0.42, 0.36, 0.1, '#f2d6e6');
      B(0, 3.25, 0.05, 0.9, 1.0, 0.85, skin, { r: [-0.3, 0, 0] });
      B(-0.2, 3.4, 0.5, 0.16, 0.12, 0.04, '#bff6ff', { m: 'neon', r: [-0.3, 0, 0] });
      B(0.2, 3.4, 0.5, 0.16, 0.12, 0.04, '#bff6ff', { m: 'neon', r: [-0.3, 0, 0] });
      B(0, 3.05, 0.52, 0.26, 0.2, 0.04, '#5a1a2a', { r: [-0.3, 0, 0] });
      B(0, 3.75, -0.1, 1.0, 0.3, 0.95, hair);
      B(0, 3.1, -0.55, 1.05, 1.2, 0.25, hair, { r: [0.2, 0, 0] });
      B(0.1, 2.0, -0.75, 1.0, 1.6, 0.22, hair, { r: [0.45, 0, 0.1] });
      B(0.3, 1.0, -1.15, 0.9, 1.2, 0.2, hair, { r: [0.7, 0, 0.2] });
      B(-0.95, 3.3, 0, 0.32, 1.4, 0.32, skin, { r: [0, 0, -0.9] });
      B(0.95, 3.3, 0, 0.32, 1.4, 0.32, skin, { r: [0, 0, 0.9] });
    };
    Thumbs.registerWorld('pb_sirenreef', {
      sky: { top: '#3e4c70', horizon: '#f2c49e', sun: [-0.75, 0.1, -0.6], clouds: 0.85, tint: '#ffe2cc' },
      camera: [[-14, 9.0, 30], [4, 4.4, 4], 48],
      build: function (parts, k) {
        k.box([0, -2.6, -40], [800, 1, 700], '#2a8a7a', { m: 'glass', a: 0.88 });
        k.box([0, -3.2, -40], [800, 0.4, 700], '#1e5a62');
        // the reef's columns stepping down to the sea under the pirate
        var cols = [[-10, 6, 1.2], [-15, 4, 2.6], [-8, 0, 1.6], [-8, 13, 0.4], [-12, 10, 0.8], [-19, 8, 3.2],
                    [-16, -4, 4.4], [-10, -6, 2.6], [-22, -2, 5.6], [-6, -10, 1.8], [-4, 12, -0.2], [-2, 2, -0.6], [-14, 15, 1.4]];
        cols.forEach(function (cl, i) {
          k.box([cl[0], (cl[2] - 3) / 2, cl[1]], [4.2, cl[2] + 3, 4.2], ['#454a54', '#4f555f', '#5b616b', '#3c4048'][i % 4]);
          if (i % 4 === 1) k.box([cl[0], cl[2] + 0.05, cl[1]], [2.6, 0.1, 2.6], ['#d0843a', '#6a8a4e', '#e88aa8'][(i >> 2) % 3]);
        });
        // the siren's rock and the siren on it, singing
        k.box([8, -1.0, 4], [4.6, 4.4, 4.2], '#3c4048');
        k.box([10.4, 0.6, 2.6], [3.0, 7.6, 3.0], '#454a54');
        k.box([5.6, -1.8, 6.2], [2.4, 2.4, 2.4], '#4f555f');
        siren3d(k, 8, 1.2, 4, -1.17, 1.5);
        // the song: an arc of notes from her mouth to the pirate she has
        for (var i = 0; i < 9; i++) {
          var u = (i + 0.5) / 9;
          var nx = 6.4 - u * 14, ny = 6.6 + Math.sin(u * Math.PI) * 3.4, nz = 4.8 + u * 7.4 + Math.sin(u * 9) * 0.8;
          var col = ['#ff8ad8', '#c88aff', '#ffd27a', '#8ae8ff'][i % 4];
          k.box([nx, ny, nz], [0.7, 0.52, 0.22], col, { m: 'neon' });
          k.box([nx + 0.3, ny + 0.85, nz], [0.12, 1.6, 0.12], col, { m: 'neon' });
          if (i % 2) k.box([nx + 0.55, ny + 1.5, nz], [0.46, 0.14, 0.12], col, { m: 'neon', r: [0, 0, -0.6] });
        }
        // the pirate she has: chest in his arms, walking to the sea, dazed
        k.player(-8, 13, 2.08, { y: 0.4, anim: 'walk', time: 0.45, holding: CHEST, wear: bandana('#c8302a'), face: 'face_happy' });
        // and his crewmate behind on the columns, pistol up at her
        k.player(-15, 4, 1.57, { y: 2.6, anim: 'idle', time: 0.2, holding: PISTOL, wear: bandana('#c8302a'), face: 'face_angry', pitch: 0.06 });
        // the Lorelei broken across the reef behind, the lighthouse far off
        k.box([34, 3, -14], [22, 8, 12], '#4a3826');
        k.box([34, 7.6, -14], [20.6, 1.2, 10.6], '#8a6a44');
        k.box([34, 5.4, -14], [22.1, 0.6, 12.1], '#b8902a');
        k.box([52, 5, -26], [20, 12, 11], '#5a4430');
        k.box([52, 11.4, -26], [20.1, 0.6, 11.1], '#b8902a');
        k.box([36, 14, -14], [1.0, 14, 1.0], '#33261a');
        k.box([36.6, 17, -14], [0.3, 5, 7], '#d8d0b8');
        k.box([50, 20, -26], [1.0, 16, 1.0], '#33261a');
        k.box([50.6, 23, -26], [0.3, 6, 8], '#c8c0a6');
        k.box([80, 1, -80], [36, 10, 24], '#3c4048');
        k.box([80, 14, -80], [5, 16, 5], '#e8e4da');
        k.box([80, 10, -80], [5.2, 1.2, 5.2], '#b83a2a');
        k.box([80, 16, -80], [5.2, 1.2, 5.2], '#b83a2a');
        k.box([80, 23.4, -80], [3, 3, 3], '#fff2c0', { m: 'neon' });
        k.shape('cone', [80, 26.2, -80], [3.8, 2.6, 3.8], '#b83a2a');
        k.box([62, 23.4, -62], [44, 2.0, 1.6], '#ffd8f0', { m: 'neon', a: 0.22, r: [0, 0.8, 0] });
        // spray bursting on the rocks, far stacks on the horizon
        [[2.4, 3.4], [12, 9], [-24, 12]].forEach(function (sp) {
          k.shape('sph', [sp[0], -0.6, sp[1]], [6.4, 1.4, 3.8], '#f4f8f8', { a: 0.5 });
        });
        [[-90, -200, 30], [60, -230, 40], [140, -160, 22], [-160, -150, 26]].forEach(function (st, i) {
          k.box([st[0], st[2] / 2 - 3, st[1]], [16, st[2], 14], ['#3c4048', '#454a54'][i % 2]);
          k.box([st[0], st[2] - 2.6, st[1]], [11, 0.8, 9], '#e8e8e0');
        });
      }
    });
  }
})(window);
