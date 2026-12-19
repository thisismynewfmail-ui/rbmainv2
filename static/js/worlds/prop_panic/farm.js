/* The Big Red Barn (Prop Panic) -- the place's own client script: its
   moving scenery, its arrival scene and its world-page picture
   (app/game/maps/events/prop_panic/farm.py builds the farm; the twister
   itself is drawn by the world's plugin).

   Rigs (all drawn, none solid):
     farm_windmill     the windmill's wheel turning into the wind, its tail
     farm_lightning    lightning over the prairie, and the thunder after it
     farm_cows         cows chewing, tails swishing (in the stalls, the field)
     farm_horses       horses in their stalls, heads over the doors
     farm_pigs         pigs rooting in the mud
     farm_chickens     hens pecking about (and roosting in the coop)
     farm_ducks        ducks paddling round the pond
     farm_tractor      the farmer on his tractor, round the cornfield
     farm_scarecrow    the scarecrow in the crop circle (it watches you)
     farm_crows        crows on the fences: they lift off when you come
     farm_laundry      sheets flapping on the washing line
     farm_grandma      Grandma rocking on the porch, knitting
     farm_dog          the farm dog: he follows you about, wagging
     farm_weathervane  the rooster on the roof, swinging with the wind
     farm_hoist        the hay hoists swinging their bales
     farm_kittens      kittens in the hay (find them...)
     farm_slippers     something sparkling in the storm cellar
     farm_ufo          what made the crop circle (look up, sometimes)
     farm_swing        the rope swing in the hayloft
     farm_farmer       the farmhands: pitching hay, feeding the hens, picking apples */
(function (global) {
  'use strict';
  var NAME = 'The Big Red Barn', ACCENT = '#a8282a';
  var TAU = Math.PI * 2;
  var RED = '#a8282a', WHITE = '#f0ece0', HAY = '#d8b860', WOOD = '#6a4a2a';

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('pp_fa_moo', function (vol) {
      this.tone({ type: 'sawtooth', freq: 140, freqEnd: 110, dur: 1.1, gain: 0.05 * vol });
      this.tone({ type: 'sine', freq: 280, freqEnd: 220, dur: 1.1, gain: 0.03 * vol });
    });
    GA.register('pp_fa_cluck', function (vol) {
      for (var i = 0; i < 3; i++) this.later(i * 140, function () { this.tone({ type: 'square', freq: 700, freqEnd: 500, dur: 0.07, gain: 0.03 * vol }); });
    });
    GA.register('pp_fa_bark', function (vol) {
      this.noise({ filter: 'bandpass', freq: 600, dur: 0.12, gain: 0.2 * vol });
      this.later(220, function () { this.noise({ filter: 'bandpass', freq: 650, dur: 0.12, gain: 0.2 * vol }); });
    });
    GA.register('pp_fa_thunder', function (vol) {
      this.noise({ filter: 'lowpass', freq: 200, freqEnd: 50, dur: 2.8, gain: 0.22 * vol });
    });
    GA.register('pp_fa_mew', function (vol) {
      this.tone({ type: 'triangle', freq: 900, freqEnd: 1300, dur: 0.25, gain: 0.04 * vol });
      this.later(300, function () { this.tone({ type: 'triangle', freq: 1000, freqEnd: 1400, dur: 0.2, gain: 0.03 * vol }); });
    });
    GA.register('pp_fa_home', function (vol) {
      var notes = [523, 659, 784, 1047, 988, 784];
      for (var i = 0; i < notes.length; i++) {
        (function (f, k) { this.later(k * 200, function () { this.tone({ type: 'sine', freq: f, dur: 0.5, gain: 0.04 * vol }); }); }).call(this, notes[i], i);
      }
    });
    GA.register('pp_fa_ufo', function (vol) {
      this.tone({ type: 'sine', freq: 300, freqEnd: 1200, dur: 1.4, gain: 0.04 * vol });
      this.later(700, function () { this.tone({ type: 'sine', freq: 1200, freqEnd: 300, dur: 1.4, gain: 0.04 * vol }); });
    });
    GA.register('pp_fa_caw', function (vol) {
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 500, dur: 0.3, gain: 0.16 * vol });
    });
  }

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, approach = Rigs.approach;
    var PP = global.PPRigs || {};
    function twist(ctx) { var s = ctx && ctx.twist ? ctx.twist() : null; return s ? s.phase || 'idle' : 'idle'; }
    function people(ctx) { return ctx && ctx.players ? ctx.players() || [] : []; }
    function nearest(ctx, p, far, dy) {
      var list = people(ctx), best = null, bd = far || 1e9;
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos;
        if (!q) continue;
        var d = Math.hypot(q[0] - p[0], q[2] - p[2]);
        if (d < bd && Math.abs(q[1] - p[1]) < (dy || 10)) { bd = d; best = list[i]; }
      }
      return best ? { p: best.pos, d: bd } : null;
    }
    function heard(ctx, p, far) {
      var v = ctx && ctx.viewer ? ctx.viewer() : null, e = v && v.eye;
      return !!(e && Math.hypot(e[0] - p[0], e[1] - p[1], e[2] - p[2]) < far);
    }
    function sound(ctx, name, p, vol, far) { if (ctx && ctx.sound && heard(ctx, p, far || 80)) ctx.sound(name, p, vol || 1); }
    /* Somebody in a scene: one of the map's mannequins (PPRigs.person,
       static/js/game/mannequin.js) -- the farmhands in straw hats and
       neckerchiefs, Grandma in her bonnet and specs. */
    function person(pen, f, o) { return PP.person ? PP.person(pen, f, o) : null; }
    function MQ() { return global.Mannequin; }
    function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
    var STRAW = { hat: 'cowboy', hatColour: '#d8c080', band: '#8a5a2a' };
    function windy(ctx) { return twist(ctx) === 'on' ? 3 : twist(ctx) === 'warn' ? 2 : 1; }
    function along(pts, s) {
      var total = 0, legs = [], i;
      for (i = 0; i < pts.length - 1; i++) { var L = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][2] - pts[i][2]); legs.push(L); total += L; }
      var k = ((s % total) + total) % total;
      for (i = 0; i < legs.length; i++) {
        if (k <= legs[i]) {
          var u = legs[i] ? k / legs[i] : 0;
          return { p: [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1], pts[i][2] + (pts[i + 1][2] - pts[i][2]) * u],
                   yaw: Math.atan2(pts[i + 1][0] - pts[i][0], pts[i + 1][2] - pts[i][2]) };
        }
        k -= legs[i];
      }
      return { p: pts[0], yaw: 0 };
    }
    // a cow (body along +z), chewing, its tail going
    function cow(pen, f, t, seed, horse) {
      var hide = horse ? ['#6a3a1a', '#3a2418', '#8a5a2a'][seed % 3] : WHITE;
      pen.part(f, 'box', [0, 3.2, 0], [2.6, 2.4, 5.4], hide);
      if (!horse) { pen.part(f, 'box', [0.8, 3.6, 0.8], [1.1, 1.4, 1.6], '#1a1a1a'); pen.part(f, 'box', [-0.7, 3.0, -1.4], [1.3, 1.2, 1.2], '#1a1a1a'); }
      for (var l = 0; l < 4; l++) pen.part(f, 'box', [l % 2 ? 0.9 : -0.9, 1.0, l < 2 ? 2.0 : -2.0], [0.6, 2.0, 0.6], horse ? hide : WHITE);
      var hd = child(f, [0, horse ? 4.6 : 3.8, 2.8], horse ? -0.5 : Math.sin(t * 0.4 + seed) * 0.2, Math.sin(t * 0.3 + seed) * 0.3, 0);
      pen.part(hd, 'box', [0, 0, 0.9], [1.4, 1.4, horse ? 2.4 : 1.8], hide);
      pen.part(hd, 'box', [0, -0.3 + Math.abs(Math.sin(t * 3 + seed)) * 0.08, horse ? 2.1 : 1.85], [1.2, 0.7, 0.4], horse ? '#4a2a1a' : '#e8a8a8');
      if (!horse) { pen.part(hd, 'box', [-0.8, 0.6, 0.4], [0.5, 0.15, 0.15], '#e8e0c0'); pen.part(hd, 'box', [0.8, 0.6, 0.4], [0.5, 0.15, 0.15], '#e8e0c0'); }
      else pen.part(hd, 'box', [0, 0.9, -0.2], [0.3, 0.8, 1.6], '#2a1a10');
      pen.part(child(f, [0, 4.0, -2.7], 0.2, 0, Math.sin(t * 2 + seed) * 0.5), 'box', [0, -1.2, 0], [0.2, 2.4, 0.2], horse ? '#2a1a10' : hide);
    }

    // ------------------------------------------------ the windmill
    Rigs.register('farm_windmill', function (spec, ctx) {
      var spin = 0;
      return {
        radius: 300,
        update: function (dt) { spin += dt * (1.2 * windy(ctx)); },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), w = child(f, [0, 0, 0], 0, 0, spin);
          for (var k = 0; k < 16; k++) {
            var a = k * TAU / 16;
            pen.part(child(w, [0, 0, 0], 0, 0, a), 'box', [0, 3.6, 0], [0.9, 5.4, 0.1], '#c8c8c8', { m: 'metal' });
          }
          pen.part(f, 'cyl', [0, 0, -0.4], [1.4, 1.2, 1.4], '#6a6a6a', { rx: Math.PI / 2 });
          pen.part(f, 'box', [0, 0, -4.4], [0.3, 0.3, 7.0], '#6a6a6a');
          pen.part(child(f, [0, 0, -7.8], 0, Math.sin(t * 0.7) * 0.2, 0), 'box', [0, 0, 0], [0.1, 3.4, 3.0], RED);
        }
      };
    });

    Rigs.register('farm_lightning', function (spec, ctx) {
      var next = 6, flash = 0, at = [0, 0, 0], boomed = true;
      return {
        radius: 2000,
        update: function (dt, t) {
          flash = Math.max(0, flash - dt * 3);
          if (t > next) {
            var a = hash(Math.floor(t)) * TAU;
            at = [spec.p[0] + Math.cos(a) * 320, 0, spec.p[2] + Math.sin(a) * 320];
            flash = 1; boomed = false;
            next = t + (twist(ctx) === 'idle' ? 9 + hash(t) * 14 : 3 + hash(t) * 4);
          }
          if (!boomed && flash < 0.6) { boomed = true; if (ctx && ctx.sound) ctx.sound('pp_fa_thunder', spec.p, 0.7); }
        },
        draw: function (pen) {
          if (flash < 0.05) return;
          var x = at[0], z = at[2], y = 200;
          for (var k = 0; k < 7; k++) {
            var nx = x + (hash(k + Math.floor(x)) - 0.5) * 40, ny = y - 30;
            pen.part(child(frame([(x + nx) / 2, (y + ny) / 2, z], 0, 1), [0, 0, 0], 0, 0, Math.atan2(nx - x, 30)), 'box', [0, 0, 0], [2.4, 32, 2.4], '#f4f0ff', { m: 'neon', a: flash });
            x = nx; y = ny;
          }
          pen.part(frame([spec.p[0], 160, spec.p[2]], 0, 1), 'box', [0, 0, 0], [1200, 1, 1200], '#e8e8ff', { m: 'neon', a: 0.08 * flash });
        }
      };
    });

    // ------------------------------------------------ the animals
    Rigs.register('farm_cows', function (spec, ctx) {
      var cows = spec.cows_xz || [], mooed = 0;
      return {
        radius: 120,
        draw: function (pen, t) {
          for (var i = 0; i < cows.length; i++) cow(pen, frame([cows[i][0] + Math.sin(t * 0.05 + i) * 0.6, spec.p[1], cows[i][1]], cows[i][2] || 0, 1), t, i, false);
          if (cows.length && t - mooed > 25 + (cows[0][0] % 7)) { mooed = t; sound(ctx, 'pp_fa_moo', [cows[0][0], spec.p[1], cows[0][1]], 0.8, 70); }
        }
      };
    });
    Rigs.register('farm_horses', function (spec) {
      var horses = spec.horses_xz || [];
      return {
        radius: 100,
        draw: function (pen, t) {
          for (var i = 0; i < horses.length; i++) cow(pen, frame([horses[i][0], spec.p[1], horses[i][1]], horses[i][2] || 0, 1), t, i, true);
        }
      };
    });
    Rigs.register('farm_pigs', function (spec) {
      var n = spec.n || 3;
      return {
        radius: 80,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var a = t * 0.15 + i * TAU / n, r = 4 + (i % 2) * 2;
            var f = frame([spec.p[0] + Math.cos(a) * r, spec.p[1], spec.p[2] + Math.sin(a) * r], a + Math.PI, 1);
            pen.part(f, 'sph', [0, 1.4, 0], [2.4, 2.0, 3.6], '#f0a8a8');
            pen.part(f, 'box', [0, 1.3 + Math.abs(Math.sin(t * 4 + i)) * 0.2, 1.9], [0.9, 0.7, 0.4], '#e88a8a');
            for (var l = 0; l < 4; l++) pen.part(f, 'box', [l % 2 ? 0.6 : -0.6, 0.3, l < 2 ? 1.0 : -1.0], [0.4, 0.6, 0.4], '#e8a0a0');
            pen.part(f, 'box', [-0.5, 2.3, 1.3], [0.4, 0.4, 0.2], '#e88a8a');
            pen.part(f, 'box', [0.5, 2.3, 1.3], [0.4, 0.4, 0.2], '#e88a8a');
            pen.part(f, 'box', [0, 0.06, 0], [3.4, 0.12, 4.4], '#4a3020', { a: 0.6 });
          }
        }
      };
    });
    Rigs.register('farm_chickens', function (spec, ctx) {
      var n = spec.n || 4, clucked = 0;
      return {
        radius: 70,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var seed = hash(i * 13 + spec.p[0]), x, z, yaw;
            if (spec.roost) { x = spec.p[0] - 5 + i * 3.4; z = spec.p[2] - 4.6; yaw = 0; }
            else {
              var a = t * (0.1 + seed * 0.1) + seed * TAU;
              x = spec.p[0] + Math.cos(a) * (3 + seed * 5); z = spec.p[2] + Math.sin(a * 1.3) * (3 + seed * 4); yaw = a + Math.PI / 2;
            }
            var peck = spec.roost ? 0 : Math.max(0, Math.sin(t * 5 + i * 2)) * 0.7;
            var f = frame([x, spec.p[1] + (spec.roost ? 2.2 : 0), z], yaw, 1);
            var c = ['#f4f0e8', '#a86a3a', '#2a2a2a', '#c8a060'][i % 4];
            pen.part(f, 'sph', [0, 0.6, 0], [1.0, 1.0, 1.3], c);
            var hd = child(f, [0, 1.1, 0.5], peck, 0, 0);
            pen.part(hd, 'sph', [0, 0.2, 0.1], [0.6, 0.6, 0.6], c);
            pen.part(hd, 'box', [0, 0.55, 0.1], [0.12, 0.25, 0.3], '#d8243a');
            pen.part(hd, 'box', [0, 0.2, 0.45], [0.2, 0.15, 0.3], '#e8a83a');
            pen.part(f, 'box', [0, 0.9, -0.7], [0.2, 0.6, 0.3], c);
          }
          if (t - clucked > 14 + n) { clucked = t; sound(ctx, 'pp_fa_cluck', spec.p, 0.6, 40); }
        }
      };
    });
    Rigs.register('farm_ducks', function (spec) {
      var n = spec.n || 4;
      return {
        radius: 90,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = t * 0.12 + i * 0.6, r = 9 + (i % 3) * 2;
            var f = frame([spec.p[0] + Math.cos(a) * r, spec.p[1] + Math.sin(t * 2 + i) * 0.05, spec.p[2] + Math.sin(a) * r * 0.7], a + Math.PI, 1);
            pen.part(f, 'sph', [0, 0.3, 0], [1.0, 0.8, 1.5], i ? '#8a6a4a' : WHITE);
            pen.part(f, 'sph', [0, 0.9, 0.6], [0.6, 0.6, 0.6], i ? '#2a6a3a' : WHITE);
            pen.part(f, 'box', [0, 0.85, 1.05], [0.3, 0.12, 0.4], '#e8a83a');
            pen.part(f, 'cyl', [0, 0.02, -0.9], [1.6, 0.04, 1.6], '#cfe0ef', { a: 0.4 * (1 - (t * 0.5 + i) % 1) });
          }
        }
      };
    });
    Rigs.register('farm_crows', function (spec, ctx) {
      var n = spec.n || 3, up = 0, cawed = 0;
      return {
        radius: 90,
        update: function (dt, t) {
          var q = nearest(ctx, spec.p, 10, 8);
          up = approach(up, q ? 1 : 0, q ? 1.5 : 0.1, dt);
          if (q && t - cawed > 8) { cawed = t; sound(ctx, 'pp_fa_caw', spec.p, 0.7, 50); }
        },
        draw: function (pen, t) {
          if (!PP.bird) return;
          for (var i = 0; i < n; i++) {
            var f = frame([spec.p[0] + i * 1.6 + up * i * 4, spec.p[1] + up * (10 + i * 3), spec.p[2] - up * 8], (hash(i) - 0.5) + up * 0.5, 0.7);
            PP.bird(pen, child(f, [0, 0, 0], up > 0.05 ? 0 : Math.max(0, Math.sin(t * 2 + i * 3)) * 0.3, 0, 0), up > 0.05 ? t * 12 + i : null, '#1a1a20', { beak: '#3a3a3a' });
          }
        }
      };
    });

    // ------------------------------------------------ the people
    Rigs.register('farm_tractor', function (spec) {
      var pts = spec.route_path || [];
      return {
        radius: 200,
        draw: function (pen, t) {
          if (pts.length < 2) return;
          var at = along(pts, t * 4.5), f = frame(at.p, at.yaw, 1);
          pen.part(f, 'box', [0, 2.6, 0.6], [4.0, 3.0, 8.0], '#3a7a3a');
          pen.part(f, 'box', [0, 5.6, -2.0], [3.6, 3.0, 3.4], '#3a7a3a');
          pen.part(f, 'cyl', [0.8, 5.2, 3.6], [0.5, 3.4, 0.5], '#2a2a2a');
          for (var w = 0; w < 4; w++) {
            var big = w < 2;
            pen.part(child(f, [w % 2 ? 2.4 : -2.4, big ? 2.7 : 1.4, big ? -2.4 : 3.4], t * (big ? 2 : 4), 0, 0), 'cyl', [0, 0, 0], [big ? 5.4 : 2.8, 0.7, big ? 5.4 : 2.8], '#1a1a1a', { rz: Math.PI / 2 });
          }
          // the farmer up on the seat over the back axle, hands on the wheel
          // (its column up out of the bonnet), looking about the field
          var M = MQ();
          pen.part(f, 'box', [0, 5.0, 0.4], [0.2, 2.2, 0.2], '#2a2a2a', { rx: -0.5 });
          pen.part(f, 'cyl', [0, 6.0, -0.15], [1.4, 0.12, 1.4], '#1a1a1a', { rx: -0.5 });
          if (M) {
            var df = child(f, [0, 0, -2.6], 0, 0, 0);
            var dro = PP.seated(7.1, { t: t, kit: [{ k: 'neckerchief', c: '#c8282a' }], ll: -0.4, rl: -0.4, lk: -0.2, rk: -0.2,
                                       turn: Math.sin(t * 0.3) * 0.5, lean: 0.12 });
            dro = M.merge(STRAW, dro);
            dro.aimL = PP.reach(df, dro, Rigs.point(f, [0.55, 6.1, -0.2]));
            dro.aimR = PP.reach(df, dro, Rigs.point(f, [-0.55, 6.1, -0.2]));
            person(pen, df, dro);
          }
          if (PP.puff) PP.puff(pen, [at.p[0], at.p[1] + 9 + (t * 0.8 % 1) * 3, at.p[2]], (t * 0.8) % 1, 1.2, '#6a6a6a', 0.4);
        }
      };
    });
    Rigs.register('farm_grandma', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          // Grandma rocking in her rocking chair (it rocks with her, on its
          // runners), knitting; the ball of wool on the boards at her feet
          var rock = Math.sin(t * 1.4) * 0.12;
          // (facing out over the yard, the way the porch's other rocker does)
          var f = child(frame(spec.p, 0, 1), [0, 0, -0.3], rock, 0, 0);
          var W = '#8a6a44', WL = '#a8865a';
          pen.part(f, 'box', [-0.85, 0.12, 0], [0.25, 0.25, 2.5], '#5a4030', { rx: 0 });
          pen.part(f, 'box', [0.85, 0.12, 0], [0.25, 0.25, 2.5], '#5a4030');
          [[-0.8, 0.6], [0.8, 0.6], [-0.8, -0.6], [0.8, -0.6]].forEach(function (l) { pen.part(f, 'box', [l[0], 0.78, l[1]], [0.2, 1.05, 0.2], W); });
          pen.part(f, 'box', [0, 1.4, 0], [1.8, 0.2, 1.6], WL);
          pen.part(f, 'rbox', [0, 1.65, 0.05], [1.5, 0.3, 1.3], '#8aa080');
          pen.part(f, 'box', [-0.8, 2.5, -0.7], [0.18, 2.0, 0.18], W);
          pen.part(f, 'box', [0.8, 2.5, -0.7], [0.18, 2.0, 0.18], W);
          pen.part(f, 'box', [0, 3.45, -0.7], [1.84, 0.3, 0.32], W);
          var M = MQ();
          if (M) {
            var knit = Math.sin(t * 6) * 0.08;
            person(pen, child(f, [0, 0, 0.15], 0, 0, 0), PP.seated(1.8, {
              t: t, hat: 'bonnet', hatColour: '#f4f0f0', band: '#8a6aa0', wear: ['specs'], kit: [{ k: 'scarf', c: '#8a6aa0' }],
              ll: 0, rl: 0, nod: 0.38, lean: -0.05,
              aimL: PP.handAt(1, 0.25 + knit, 1.05), aimR: PP.handAt(-1, -0.25 - knit, 1.05), hold: 'needles', holdL: 'needles' }));
          }
          pen.part(frame([spec.p[0] - 0.9, spec.p[1] + 0.3, spec.p[2] - 1.6], 0, 1), 'sph', [0, 0, 0], [0.6, 0.6, 0.6], '#c84a4a');
        }
      };
    });
    Rigs.register('farm_farmer', function (spec) {
      var job = spec.job || 'pitch';
      return {
        radius: 70,
        draw: function (pen, t) {
          if (!pen.near) return;
          var M = MQ();
          if (!M) return;
          var swing = Math.sin(t * 2.2);
          if (job === 'feed') {
            // round the yard scattering corn for the hens from her pail,
            // a few steps between handfuls
            var y0 = spec.yaw || 0, c = spec.p;
            var stops = [0, 1, 2].map(function (k) {
              var a = y0 + k * 2.1;
              return { p: [c[0] + Math.sin(a) * 2.4, c[1], c[2] + Math.cos(a) * 2.4], face: a + 1.2, dwell: 4.0 };
            });
            var at = PP.tour(stops, t, 1.1, true);
            var o = at.moving ? PP.stride(at.s, 0.35) : M.merge(M.idle(t, 3), at.turning ? M.walk(at.wait * 8, 0.12) : null);
            o = M.merge(o, STRAW, { t: t, hat: 'sunhat', hatColour: '#e8d8b0', band: '#c84a6a', kit: ['apron'],
                                    holdL: 'pail', aimL: [1.2, 1.0, 0.9] });
            var toss = !at.moving && at.wait > 0.6 && at.left > 0.4 ? Math.max(0, Math.sin(t * 2.2)) : 0;
            if (!at.moving) { o.aimR = [-1.0 - toss * 0.6, 1.4 + toss * 0.4, 1.0 + toss * 0.6]; o.nod = 0.3; }
            person(pen, frame(at.p, at.yaw, 1), o);
            if (toss > 0.8 && PP.puff) PP.puff(pen, Rigs.point(frame(at.p, at.yaw, 1), [-2.2, 0.4, 2.0]), (t * 2) % 1, 0.8, HAY, 0.6);
          } else if (job === 'pick') {
            // up into the apple tree in front of her, a basket by her feet
            var f = frame(spec.p, spec.yaw || 0, 1);
            person(pen, f, M.merge(STRAW, { t: t, kit: [{ k: 'neckerchief', c: '#4a7a4a' }], hold: 'apple',
                                            aimL: [0.55 + swing * 0.2, 3.7, 0.9], aimR: [-0.6 - swing * 0.2, 3.6 + Math.sin(t * 1.7) * 0.1, 1.0],
                                            nod: -0.45, lean: -0.05 }));
            var bk = child(f, [1.4, 0, 0.8], 0, 0.4, 0);
            pen.part(bk, 'box', [0, 0.6, 0], [1.4, 1.2, 1.1], '#a07a52');
            for (var a2 = 0; a2 < 4; a2++) pen.part(bk, 'sph', [-0.35 + a2 * 0.24, 1.25, (a2 % 2) * 0.2 - 0.1], [0.4, 0.4, 0.4], '#c8282a');
          } else {
            // pitching hay up: the fork down into the pile, then up over the
            // shoulder
            var f2 = frame(spec.p, spec.yaw || 0, 1), lift = (swing + 1) / 2;
            var po = M.merge(STRAW, { t: t, kit: [{ k: 'neckerchief', c: '#2a4a8a' }], spread: 0.15, rl: 0.2, ll: -0.15 });
            var hx = -0.35, hy = 0.6 + lift * 2.2;
            po.aimR = PP.handAt(-1, hx, hy); po.aimL = PP.handAt(1, hx + 0.9, hy + 0.35);
            po.lean = 0.3 - lift * 0.35; po.nod = 0.25 - lift * 0.5;
            po.tip = -0.9 + lift * 1.4;
            po.hold = function (pn, h) {
              pn.part(h, 'box', [0, 0, 1.4], [0.12, 0.12, 4.2], '#8a6a40');
              for (var k = -1; k <= 1; k++) pn.part(h, 'box', [k * 0.22, 0, 3.6], [0.06, 0.06, 0.9], '#9a9aa0', { m: 'metal' });
              pn.part(h, 'box', [0, 0.25, 3.6], [0.9, 0.35, 0.7], HAY);
            };
            person(pen, f2, po);
          }
        }
      };
    });
    Rigs.register('farm_dog', function (spec, ctx) {
      var pos = spec.p.slice(), yaw = 0, barked = 0;
      return {
        radius: 120,
        update: function (dt, t) {
          var q = nearest(ctx, pos, 40, 6), tx = spec.p[0], tz = spec.p[2];
          if (q && q.d > 5) { tx = q.p[0] - (q.p[0] - pos[0]) / q.d * 5; tz = q.p[2] - (q.p[2] - pos[2]) / q.d * 5; }
          var dx = tx - pos[0], dz = tz - pos[2], d = Math.hypot(dx, dz);
          if (d > 0.5) { var step = Math.min(d, dt * 9); pos[0] += dx / d * step; pos[2] += dz / d * step; yaw = Math.atan2(dx, dz); }
          if (q && q.d < 8 && t - barked > 12) { barked = t; sound(ctx, 'pp_fa_bark', pos, 0.8, 50); }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame([pos[0], spec.p[1], pos[2]], yaw, 1), c = '#8a5a2a';
          pen.part(f, 'box', [0, 1.6, 0], [1.4, 1.3, 3.0], c);
          for (var l = 0; l < 4; l++) pen.part(f, 'box', [l % 2 ? 0.45 : -0.45, 0.5, l < 2 ? 1.1 : -1.1], [0.35, 1.0, 0.35], c);
          var hd = child(f, [0, 2.3, 1.6], 0, Math.sin(t) * 0.3, 0);
          pen.part(hd, 'box', [0, 0.2, 0.3], [1.1, 1.0, 1.2], c);
          pen.part(hd, 'box', [0, -0.05, 1.0], [0.6, 0.5, 0.6], '#f0e0c8');
          pen.part(hd, 'box', [-0.5, 0.6, 0.1], [0.3, 0.7, 0.3], '#5a3a1a');
          pen.part(hd, 'box', [0.5, 0.6, 0.1], [0.3, 0.7, 0.3], '#5a3a1a');
          pen.part(child(f, [0, 2.0, -1.5], 0.8, Math.sin(t * 14) * 0.6, 0), 'box', [0, 0, -0.6], [0.2, 0.2, 1.2], c);
        }
      };
    });

    // ------------------------------------------------ the farm moving
    Rigs.register('farm_scarecrow', function (spec, ctx) {
      var look = 0;
      return {
        radius: 90,
        update: function (dt) {
          var q = nearest(ctx, spec.p, 24, 8);
          var want = q ? Math.atan2(q.p[0] - spec.p[0], q.p[2] - spec.p[2]) : 0;
          look += (((want - look + Math.PI * 3) % TAU) - Math.PI) * Math.min(1, dt * 1.5);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'box', [0, 3.5, 0], [0.4, 7.0, 0.4], WOOD);
          pen.part(f, 'box', [0, 6.2, 0], [7.0, 0.4, 0.4], WOOD);
          pen.part(f, 'box', [0, 5.0, 0], [2.6, 3.0, 1.2], '#5a7a9a');
          pen.part(f, 'box', [-2.4, 6.0, 0], [2.4, 1.0, 1.0], '#5a7a9a', { rz: Math.sin(t * 2) * 0.1 });
          pen.part(f, 'box', [2.4, 6.0, 0], [2.4, 1.0, 1.0], '#5a7a9a', { rz: -Math.sin(t * 2.2) * 0.1 });
          var hd = child(f, [0, 7.4, 0], 0, look, 0);
          pen.part(hd, 'sph', [0, 0.6, 0], [1.8, 1.8, 1.6], '#d8c890');
          pen.part(hd, 'box', [-0.35, 0.8, 0.8], [0.3, 0.3, 0.06], '#1a1a1a');
          pen.part(hd, 'box', [0.35, 0.8, 0.8], [0.3, 0.3, 0.06], '#1a1a1a');
          pen.part(hd, 'box', [0, 0.25, 0.8], [0.8, 0.12, 0.06], '#1a1a1a');
          pen.part(hd, 'cyl', [0, 1.5, 0], [3.0, 0.2, 3.0], '#c8a050');
          pen.part(hd, 'cone', [0, 2.2, 0], [1.6, 1.4, 1.6], '#c8a050');
        }
      };
    });
    Rigs.register('farm_laundry', function (spec, ctx) {
      var span = spec.span || 16;
      return {
        radius: 80,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), w = windy(ctx);
          pen.part(f, 'box', [0, 0, 0], [span, 0.08, 0.08], '#e8e8e8');
          var cols = [WHITE, '#c84a4a', '#4a6aa8', WHITE, '#e8c84a'];
          for (var k = 0; k < cols.length; k++) {
            var x = -span / 2 + 1.6 + k * (span - 3.2) / (cols.length - 1);
            pen.part(child(f, [x, 0, 0], Math.sin(t * 3 * w + k) * 0.35 * w, 0, 0), 'box', [0, -1.6, 0], [2.4, 3.2, 0.08], cols[k]);
          }
        }
      };
    });
    Rigs.register('farm_weathervane', function (spec, ctx) {
      return {
        radius: 160,
        draw: function (pen, t) {
          var f = frame(spec.p, Math.sin(t * 0.3 * windy(ctx)) * 1.2 + (windy(ctx) > 1 ? t * 2 : 0), 1);
          pen.part(frame(spec.p, 0, 1), 'box', [0, -1.5, 0], [0.2, 3.0, 0.2], '#3a3a3a');
          pen.part(f, 'box', [0, 0.5, 0], [0.2, 1.4, 2.4], '#2a2a2a');
          pen.part(f, 'box', [0, 1.4, 1.0], [0.2, 0.8, 0.8], '#2a2a2a');
          pen.part(f, 'box', [0, 1.0, -1.4], [0.2, 1.6, 0.8], '#2a2a2a');
          pen.part(f, 'box', [0, -0.4, 0], [0.1, 0.1, 3.4], '#2a2a2a');
        }
      };
    });
    Rigs.register('farm_hoist', function (spec, ctx) {
      return {
        radius: 100,
        draw: function (pen, t) {
          var sw = Math.sin(t * 0.9 + spec.p[0]) * 0.15 * windy(ctx), f = child(frame(spec.p, 0, 1), [0, 0, 0], sw, 0, sw * 0.5);
          var drop = 4 + Math.sin(t * 0.2 + spec.p[0]) * 2;
          pen.part(f, 'box', [0, -drop / 2, 0], [0.08, drop, 0.08], '#c8b890');
          pen.part(f, 'box', [0, -drop - 1.0, 0], [2.0, 2.0, 3.0], HAY);
        }
      };
    });
    Rigs.register('farm_swing', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], Math.sin(t * 1.3) * 0.35, 0, 0);
          pen.part(f, 'box', [0, -4.5, 0], [0.12, 9.0, 0.12], '#c8b890');
          pen.part(f, 'box', [0, -9.1, 0], [1.6, 0.3, 0.6], WOOD);
        }
      };
    });

    // ------------------------------------------------ the easter eggs
    Rigs.register('farm_kittens', function (spec, ctx) {
      var peek = 0, mewed = 0;
      return {
        radius: 40,
        update: function (dt, t) {
          var q = nearest(ctx, spec.p, 8, 8);
          peek = approach(peek, q ? 1 : 0, 1.2, dt);
          if (q && t - mewed > 10) { mewed = t; sound(ctx, 'pp_fa_mew', spec.p, 0.8, 25); }
        },
        draw: function (pen, t) {
          if (peek < 0.02) return;
          ['#e8a050', '#2a2a2a', '#f0ece0'].forEach(function (c, i) {
            var f = frame([spec.p[0] - 1.5 + i * 1.5, spec.p[1] - 0.8 + peek * 0.8, spec.p[2] + 1.0], Math.sin(t + i) * 0.4, 0.7);
            pen.part(f, 'sph', [0, 0.4, 0], [0.9, 0.8, 0.9], c);
            pen.part(f, 'cone', [-0.25, 0.9, 0], [0.25, 0.35, 0.2], c);
            pen.part(f, 'cone', [0.25, 0.9, 0], [0.25, 0.35, 0.2], c);
            pen.part(f, 'box', [-0.15, 0.5, 0.42], [0.1, 0.12, 0.05], '#3a8a3a', { m: 'neon' });
            pen.part(f, 'box', [0.15, 0.5, 0.42], [0.1, 0.12, 0.05], '#3a8a3a', { m: 'neon' });
          });
        }
      };
    });
    Rigs.register('farm_slippers', function (spec, ctx) {
      var played = 0;
      return {
        radius: 40,
        update: function (dt, t) {
          var q = nearest(ctx, spec.p, 4, 4);
          if (q && t - played > 20) { played = t; sound(ctx, 'pp_fa_home', spec.p, 0.8, 20); }
        },
        draw: function (pen, t) {
          for (var s = -1; s <= 1; s += 2) {
            var f = frame([spec.p[0] + s * 0.5, spec.p[1], spec.p[2]], 0.2 * s, 1);
            pen.part(f, 'box', [0, 0.25, 0], [0.7, 0.5, 1.6], '#d8142a', { m: 'metal' });
            pen.part(f, 'box', [0, 0.55, 0.6], [0.5, 0.2, 0.4], '#ff3a4a', { m: 'neon' });
            if (PP.twinkle) PP.twinkle(pen, [spec.p[0] + s * 0.5, spec.p[1] + 0.8, spec.p[2]], t, s + 2, '#ff8a9a', 0.3);
          }
        }
      };
    });
    Rigs.register('farm_ufo', function (spec, ctx) {
      var played = -1;
      return {
        radius: 400,
        draw: function (pen, t) {
          var cyc = t % 120;
          if (cyc > 18) return;
          var k = Math.min(1, cyc / 3, (18 - cyc) / 3), y = spec.p[1] + 40 + (1 - k) * 80;
          if (cyc < 1 && t - played > 60) { played = t; sound(ctx, 'pp_fa_ufo', spec.p, 0.8, 300); }
          var f = frame([spec.p[0], y, spec.p[2]], t * 2, 1);
          pen.part(f, 'sph', [0, 0, 0], [16, 3, 16], '#a8b0b8', { m: 'metal' });
          pen.part(f, 'sph', [0, 1.6, 0], [6, 4, 6], '#9ae0c8', { m: 'glass', a: 0.6 });
          for (var i = 0; i < 8; i++) {
            var a = i * TAU / 8;
            pen.part(f, 'sph', [Math.cos(a) * 7, -0.6, Math.sin(a) * 7], [1, 0.8, 1], (i + Math.floor(t * 6)) % 2 ? '#9affd0' : '#ff9ad0', { m: 'neon' });
          }
          if (k > 0.9) pen.part(frame([spec.p[0], spec.p[1], spec.p[2]], 0, 1), 'cyl', [0, (y - spec.p[1]) / 2, 0], [10, y - spec.p[1], 10], '#c8ffe0', { m: 'neon', a: 0.12 });
        }
      };
    });
  }

  // ================================================= the arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, seg = K.seg, outBack = K.outBack;
    var dot = K.dot, additive = K.additive, fitSize = K.fitSize, between = K.between;

    Intro.register('pp_farm', {
      name: NAME,
      tagline: 'A twister is coming. Anything left out in the open goes for a ride.',
      accent: ACCENT,
      cues: [[0.3, 'pp_fa_moo', 0.8], [1.8, 'pp_fa_thunder', 0.9], [3.2, 'pp_tornado_siren', 0.9], [4.4, 'pp_tornado', 0.9]],
      shakes: [[1.8, 2, 0.2], [4.4, 4, 0.3]],
      tagY: 660, tagAt: 4.9,
      setup: function (r) {
        var d = { corn: [], debris: [] };
        for (var i = 0; i < 60; i++) d.corn.push({ x: between(r, 0, VW), h: between(r, 60, 120) });
        for (var k = 0; k < 24; k++) d.debris.push({ a: r() * TAU, r: between(r, 40, 160), y: between(r, 0, 1), s: between(r, 6, 16) });
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#2a3434'); sky.addColorStop(0.6, '#6a7a64'); sky.addColorStop(1, '#a8b090');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        var bolt = t > 1.8 && t < 2.1;
        if (bolt) { ctx.fillStyle = 'rgba(240,240,255,0.5)'; ctx.fillRect(0, 0, VW, VH); }
        // the twister coming over the fields
        var tx = 1500 - seg(t, 0.5, 5.5) * 500, grow = seg(t, 0.2, 3.5);
        for (var s = 0; s < 18; s++) {
          var yy = 80 + s * 34, w = (30 + s * s * 1.1) * grow * (1 - s / 26) + 20, sway = Math.sin(t * 2 + s * 0.4) * s * 2;
          ctx.fillStyle = 'rgba(70,72,70,' + (0.75 - s * 0.02) + ')';
          ctx.beginPath(); ctx.ellipse(tx + sway - s * 4, 690 - yy + 80, w * 1.6, 22, 0, 0, TAU); ctx.fill();
        }
        d.debris.forEach(function (b, i) {
          var a = b.a + t * 3, x = tx + Math.cos(a) * b.r * grow, y = 640 - b.y * 500 * grow + Math.sin(a) * 20;
          ctx.fillStyle = ['#8a6a3a', '#c8b070', '#a8282a'][i % 3]; ctx.fillRect(x, y, b.s, b.s * 0.4);
        });
        // the farm: the red barn, the silo, the windmill, the house
        ctx.fillStyle = '#4a5a2a'; ctx.fillRect(0, 700, VW, 200);
        ctx.fillStyle = '#a8282a'; ctx.fillRect(420, 440, 440, 280);
        ctx.fillStyle = '#5a5a62'; ctx.beginPath(); ctx.moveTo(400, 450); ctx.lineTo(500, 340); ctx.lineTo(780, 340); ctx.lineTo(880, 450); ctx.fill();
        ctx.strokeStyle = '#f0ece0'; ctx.lineWidth = 8; ctx.strokeRect(560, 540, 160, 180);
        ctx.beginPath(); ctx.moveTo(560, 540); ctx.lineTo(720, 720); ctx.moveTo(720, 540); ctx.lineTo(560, 720); ctx.stroke();
        ctx.fillStyle = '#f0ece0'; ctx.fillRect(610, 380, 60, 60);
        ctx.fillStyle = '#c8c4bc'; ctx.fillRect(900, 300, 110, 420);
        ctx.beginPath(); ctx.arc(955, 300, 55, Math.PI, 0); ctx.fill();
        ctx.fillStyle = '#f0ece0'; ctx.fillRect(100, 520, 240, 200);
        ctx.fillStyle = '#4a4a52'; ctx.beginPath(); ctx.moveTo(80, 530); ctx.lineTo(220, 430); ctx.lineTo(360, 530); ctx.fill();
        ctx.strokeStyle = '#8a8a8a'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(1180, 720); ctx.lineTo(1220, 420); ctx.lineTo(1260, 720); ctx.stroke();
        var spin = t * 4 * (1 + seg(t, 3, 5) * 3);
        for (var b = 0; b < 12; b++) { var a2 = spin + b * TAU / 12; ctx.beginPath(); ctx.moveTo(1220, 410); ctx.lineTo(1220 + Math.cos(a2) * 70, 410 + Math.sin(a2) * 70); ctx.stroke(); }
        d.corn.forEach(function (c, i) { ctx.fillStyle = i % 2 ? '#5a8a3a' : '#6a9a3a'; ctx.fillRect(c.x, 900 - c.h - Math.sin(t * 3 + i) * 6, 12, c.h); });
        if (bolt) { ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(300, 0); ctx.lineTo(340, 120); ctx.lineTo(300, 200); ctx.lineTo(360, 330); ctx.stroke(); }
        if (seg(t, 3.2, 3.4) > 0 && t < 4.4) additive(ctx, function () { dot(ctx, '#ff4a3a', 800, 120, 80, 0.3 + 0.3 * Math.sin(t * 20)); });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase();
        var k = outBack(seg(t, 4.5, 5.2), 1.3);
        if (k <= 0) return;
        ctx.save(); ctx.translate(800, 260); ctx.scale(k, k); ctx.rotate(Math.sin(t * 3) * 0.02);
        var size = fitSize(ctx, name, 'bold #px Georgia, serif', 90, 980, 0.05);
        ctx.fillStyle = 'rgba(120,20,22,0.9)'; ctx.fillRect(-560, -size * 0.9, 1120, size * 1.8);
        ctx.strokeStyle = '#f0ece0'; ctx.lineWidth = 6; ctx.strokeRect(-546, -size * 0.9 + 12, 1092, size * 1.8 - 24);
        ctx.font = 'bold ' + size + 'px Georgia, serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#f0ece0'; ctx.fillText(name, 0, 4);
        ctx.restore();
      }
    });
  }

  // ======================================================= world page
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    function eyes(h, front, gap) {
      return [{ t: 'sph', p: [-gap, h, front], s: [0.42, 0.42, 0.2], c: '#ffffff' }, { t: 'sph', p: [gap, h, front], s: [0.42, 0.42, 0.2], c: '#ffffff' },
              { t: 'sph', p: [-gap + 0.06, h - 0.04, front + 0.1], s: [0.2, 0.2, 0.1], c: '#1a1a1a' }, { t: 'sph', p: [gap + 0.06, h - 0.04, front + 0.1], s: [0.2, 0.2, 0.1], c: '#1a1a1a' }];
    }
    Thumbs.registerWorld('pp_farm', {
      sky: { top: '#3a4648', horizon: '#9aa888', sun: [0.4, 0.35, -0.6], clouds: 0.85, tint: '#d0dcb8' },
      camera: [[14, 7, 20], [-5, 6, -10], 58],
      build: function (parts, k) {
        k.box([0, -0.25, 0], [80, 0.5, 60], '#6a8a3a');
        k.box([0, 8, -16], [26, 16, 10], '#a8282a');
        k.box([0, 17, -16], [20, 3, 10], '#5a5a62'); k.box([0, 19.5, -16], [12, 2, 10], '#5a5a62');
        k.box([0, 5, -10.9], [8, 10, 0.2], '#f0ece0'); k.box([0, 5, -10.8], [7, 9, 0.2], '#8a1a1a');
        k.shape('cyl', [17, 12, -18], [8, 24, 8], '#c8c4bc'); k.shape('sph', [17, 24, -18], [8, 5, 8], '#9aa0a8');
        for (var c = 0; c < 8; c++) k.box([-30 + c * 2.2, 4, -6 - (c % 3)], [1.2, 8, 1.2], '#5a8a3a');
        k.attach(-3, 0, 0, 0.3, [{ t: 'box', p: [0, 0.96, 0], s: [3.0, 1.92, 2.0], c: '#d8b860' }, { t: 'box', p: [-0.8, 1.0, 0], s: [0.12, 2.0, 2.0], c: '#8a6a2a' },
                                 { t: 'box', p: [0.8, 1.0, 0], s: [0.12, 2.0, 2.0], c: '#8a6a2a' }].concat(eyes(1.2, 1.05, 0.4)));
        k.attach(1.5, 0, 2, -0.4, [{ t: 'sph', p: [0, 0.5, -0.1], s: [1.0, 1.0, 1.3], c: '#f4f0e8' }, { t: 'sph', p: [0, 1.1, 0.45], s: [0.6, 0.6, 0.6], c: '#f4f0e8' },
                                   { t: 'box', p: [0, 1.48, 0.45], s: [0.12, 0.25, 0.3], c: '#d8243a' }, { t: 'box', p: [0, 0.92, 0.8], s: [0.2, 0.15, 0.3], c: '#e8a83a' }].concat(eyes(1.15, 0.72, 0.18)));
        k.attach(5, 0, -1, 0.2, [{ t: 'cyl', p: [0, 0.65, 0], s: [1.2, 1.3, 1.2], c: '#b8bcc4', m: 'metal' }, { t: 'cyl', p: [0, 1.32, 0], s: [1.0, 0.05, 1.0], c: '#f8f8f0' }].concat(eyes(0.8, 0.62, 0.25)));
        for (var s = 0; s < 6; s++) k.shape('cyl', [-26 + s * 0.6, 4 + s * 3.2, -30], [3 + s * 2.4, 3.2, 3 + s * 2.4], '#6a6460', { a: 0.6 });
      }
    });
  }
})(window);
