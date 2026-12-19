/* Breaker's Beach -- the sounds, moving scenery, arrival scene and
   world-page picture of the Blackout Relay's shipbreaking-beach map
   (app/game/maps/relay/breakers.py).

   The rig kinds:
     breakers_sun        the huge sun going down into the haze, its road of
                         light on the sea
     breakers_waves      the tide's lines of foam running up the flat
     breakers_gantry     the gantry crane over the tanker's hold, a cut
                         section on its hook
     breakers_horn       the tanker's horn, bellowing for a capture, steam
                         from its whistle (easter egg)
     breakers_gulls      gulls wheeling over the beach
     breakers_dog        the beach dog, trotting, chasing the gulls, barking
     breakers_duck       a rubber duck riding the tide (easter egg)
     breakers_bottle     a message in a bottle at the tide line: stand by it
                         and the scroll rises out (easter egg)
     breakers_torch      a cutter at work with his torch, sparks showering
     breakers_cutter     a cutter at a plate: now and then a piece drops
     breakers_winch      the winch's cable drawn taut to the section it drags
     breakers_crane      the yard crane's jib slewing, a hull section swaying
                         on its hook
     breakers_workers    workers in hard hats, some with gas cylinders on
                         their shoulders
     breakers_smoke      smoke from the burning heaps and the tug's stack
     breakers_dozer      the bulldozer shoving scrap up the hill
     breakers_laundry    washing on lines over the shanty town's alley
     breakers_bunting    bunting strung over the alley
     breakers_sparks     welding flashes in the freighter's hold
     breakers_figurehead the red freighter's figurehead, her lantern lit for
                         a capture (easter egg)
     breakers_beacons    the red beacons at the tanker's corners
     breakers_drips      water dripping in the bilge tunnel
     breakers_radar      the radar on the cut-off bridge block, still turning
     breakers_kites      kites flown from the shanty town's roofs
     breakers_ship       a ship on the horizon, steaming in to be beached
     breakers_goats      the shanty town's goats, wandering the alley, bleating
                         at anyone who comes near */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var SPARK = ['#ffd23a', '#ffb02a', '#fff2a0', '#ff8a2a'];

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    GA.register('br_breakers_horn', function (vol) {
      this.tone({ type: 'sawtooth', freq: 82, dur: 2.6, gain: 0.08 * vol });
      this.tone({ type: 'sawtooth', freq: 123, dur: 2.6, gain: 0.05 * vol });
      this.tone({ type: 'square', freq: 164, dur: 2.6, gain: 0.02 * vol });
      this.noise({ filter: 'lowpass', freq: 300, dur: 2.6, gain: 0.03 * vol });
    });
    GA.register('br_breakers_torch', function (vol) {
      this.noise({ filter: 'highpass', freq: 2800, dur: 1.4, gain: 0.04 * vol });
      this.noise({ filter: 'bandpass', freq: 900, dur: 1.4, gain: 0.02 * vol });
    });
    GA.register('br_breakers_clang', function (vol) {
      this.tone({ type: 'triangle', freq: 220, freqEnd: 180, dur: 1.4, gain: 0.1 * vol });
      this.tone({ type: 'sine', freq: 547, freqEnd: 520, dur: 1.0, gain: 0.05 * vol });
      this.tone({ type: 'sine', freq: 1310, dur: 0.6, gain: 0.03 * vol });
      this.noise({ filter: 'lowpass', freq: 600, dur: 0.3, gain: 0.1 * vol });
    });
    GA.register('br_breakers_bark', function (vol) {
      this.tone({ type: 'sawtooth', freq: 420, freqEnd: 300, dur: 0.12, gain: 0.06 * vol });
      this.later(200, function () { this.tone({ type: 'sawtooth', freq: 440, freqEnd: 310, dur: 0.12, gain: 0.06 * vol }); });
    });
    GA.register('br_breakers_gull', function (vol) {
      this.tone({ type: 'triangle', freq: 1300, freqEnd: 900, dur: 0.3, gain: 0.04 * vol });
      this.later(320, function () { this.tone({ type: 'triangle', freq: 1250, freqEnd: 850, dur: 0.25, gain: 0.035 * vol }); });
    });
    GA.register('br_breakers_winch', function (vol) {
      this.tone({ type: 'sawtooth', freq: 60, freqEnd: 75, dur: 1.6, gain: 0.04 * vol });
      for (var i = 0; i < 8; i++) {
        this.later(i * 180, function () { this.noise({ filter: 'bandpass', freq: 1400, dur: 0.04, gain: 0.03 * vol }); });
      }
    });
    GA.register('br_breakers_dozer', function (vol) {
      this.tone({ type: 'sawtooth', freq: 45, freqEnd: 52, dur: 1.8, gain: 0.04 * vol });
      this.noise({ filter: 'lowpass', freq: 250, dur: 1.8, gain: 0.04 * vol });
    });
    GA.register('br_breakers_waves', function (vol) {
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 1200, dur: 1.6, gain: 0.05 * vol });
      this.later(1200, function () { this.noise({ filter: 'highpass', freq: 1500, freqEnd: 800, dur: 1.6, gain: 0.03 * vol }); });
    });
    GA.register('br_breakers_chime', function (vol) {
      [660, 880, 990].forEach(function (f, i) {
        this.later(i * 160, function () { this.tone({ type: 'sine', freq: f, dur: 0.7, gain: 0.04 * vol }); });
      }, this);
    });
    GA.register('br_breakers_bleat', function (vol) {
      [0, 110, 220, 330].forEach(function (ms, i) {
        this.later(ms, function () {
          this.tone({ type: 'sawtooth', freq: 560 - i * 25, freqEnd: 520 - i * 30, dur: 0.12, gain: 0.04 * vol });
          this.tone({ type: 'square', freq: 1120 - i * 50, dur: 0.1, gain: 0.01 * vol });
        });
      }, this);
    });
    GA.register('br_breakers_squeak', function (vol) {
      this.tone({ type: 'square', freq: 1800, freqEnd: 2400, dur: 0.12, gain: 0.03 * vol });
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var child = Rigs.child, point = Rigs.point, hash = Rigs.hash, approach = Rigs.approach;
    var dist = function (a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); };
    var flat = function (a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); };
    var near = function (ctx, p, r) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return v && v.eye && dist(v.eye, p) < r;
    };
    var smooth = function (x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };
    /* The yard's people -- the cutters at their torches, the workers
       carrying gas bottles about -- are the shared mannequins
       (static/js/game/mannequin.js, through RelayFolk in
       blackout_relay_rigs.js), in hard hats. */
    var folk = function () { return global.Mannequin && global.RelayFolk ? global.RelayFolk : null; };
    var person = function (pen, f, o, fine) { var F = folk(); return F ? F.person(pen, f, o, fine) : null; };
    var sparks = function (pen, at, t, n, spread, seed) {
      for (var i = 0; i < n; i++) {
        var ph = (t * 2.4 + hash(i * 1.7 + seed)) % 1;
        var a = hash(i * 3.1 + seed) * TAU;
        var v = spread * (0.5 + hash(i * 2.3 + seed));
        var p = [at[0] + Math.cos(a) * v * ph, at[1] + 1.6 * ph - 6 * ph * ph, at[2] + Math.sin(a) * v * ph];
        pen.part(Rigs.frame(p, 0, 1), 'sph', [0, 0, 0], [0.22, 0.22, 0.22], SPARK[i % 4], { m: 'neon', a: 1 - ph });
      }
    };

    // ------------------------------------------------------- the sky and sea
    Rigs.register('breakers_sun', function (spec) {
      var R = spec.r || 150;
      var me = { radius: 1e6, at: spec.p, kind: 'breakers_sun' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        pen.part(f, 'sph', [0, 0, 0], [R * 2, R * 2, R * 0.4], '#ff8a3a', { m: 'neon' });
        pen.part(f, 'sph', [0, 0, -4], [R * 2.6, R * 2.6, R * 0.3], '#ffb070', { m: 'neon', a: 0.25 });
        for (var b = 0; b < 4; b++) {
          var y = -R * 0.55 + b * R * 0.28 + Math.sin(t * 0.05 + b) * 6;
          pen.part(f, 'box', [0, y, R * 0.25], [R * 2.6, R * 0.06 + b * 3, 2], '#a04a5a', { a: 0.35 });
        }
        for (var k = 0; k < 14; k++) {
          var u = k / 14;
          var z = spec.p[2] + R * 0.4 + u * 560;
          var w = 40 - u * 30 + Math.sin(t * 2 + k) * 6;
          pen.part(Rigs.frame([spec.p[0] + Math.sin(t * 0.7 + k * 1.3) * 8, 0.75, z], 0, 1), 'box', [0, 0, 0], [w, 0.05, 6],
                   '#ffc890', { m: 'neon', a: 0.35 * (1 - u * 0.6) });
        }
      };
      return me;
    });

    Rigs.register('breakers_waves', function (spec, ctx) {
      var HX = spec.hx || 300;
      var me = { radius: 1e5, at: spec.p, kind: 'breakers_waves', heard: -10 };
      me.update = function (dt, t) {
        if (t - me.heard > 6 && near(ctx, spec.p, 60) && ctx.sound) { me.heard = t; ctx.sound('br_breakers_waves', spec.p, 0.9); }
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < 5; i++) {
          var ph = (t * 0.09 + i / 5) % 1;
          var z = spec.p[2] - 90 + ph * 96;
          var a = Math.sin(ph * Math.PI) * 0.55;
          for (var s = -1; s <= 1; s += 2) {
            var xc = s * HX / 2 + Math.sin(i * 2.1 + t * 0.1) * 20;
            pen.part(Rigs.frame([spec.p[0] + xc, spec.p[1] + 0.05, z], 0, 1), 'box', [0, 0, 0], [HX - 20, 0.08, 2.4 + ph * 3],
                     '#f4f8f6', { a: a });
          }
        }
        var tide = Math.sin(t * 0.05) * 6;
        pen.part(Rigs.frame([spec.p[0], spec.p[1] + 0.06, spec.p[2] + 2 + tide], 0, 1), 'box', [0, 0, 0], [HX * 2 - 10, 0.06, 4],
                 '#e8f0ee', { a: 0.5 });
      };
      return me;
    });

    Rigs.register('breakers_gulls', function (spec, ctx) {
      var F = global.Fauna;
      if (F && F.Flock) {
        var flock = F.Flock(spec, ctx, { kind: 'gull', n: spec.n || 8, mode: 'soar', r: spec.r || 150, alt: 14 });
        if (flock) return flock;
      }
      var R = spec.r || 150, n = spec.n || 8;
      var me = { radius: R + 100, at: spec.p, kind: 'breakers_gulls' };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var a = t * (0.1 + hash(i) * 0.08) + i * 0.8;
          var p = [spec.p[0] + Math.sin(a) * R * (0.5 + hash(i * 2) * 0.5), spec.p[1] + Math.sin(a * 2.3 + i) * 6, spec.p[2] + Math.cos(a) * R * 0.5];
          var f = Rigs.frame(p, a + Math.PI / 2, 1);
          var flap = Math.sin(t * 8 + i) * 0.5;
          pen.part(f, 'sph', [0, 0, 0], [0.8, 0.7, 1.8], '#f4f4f0');
          for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.3, 0.1, 0], 0, 0, s * flap), 'box', [s * 1.3, 0, 0], [2.6, 0.08, 0.7], '#d8dce0');
        }
      };
      return me;
    });

    // ------------------------------------------------------- the tanker
    Rigs.register('breakers_gantry', function (spec, ctx) {
      var HZ = spec.hz || 30, HX = spec.hx || 50;
      var me = { radius: 300, at: spec.p, kind: 'breakers_gantry', heard: -10 };
      var where = function (t) {
        var k = (t / 90) % 1, u = k < 0.5 ? k * 2 : 2 - k * 2;
        return -HX + 2 * HX * smooth(u);
      };
      me.update = function (dt, t) {
        var at = [spec.p[0] + where(t), spec.p[1], spec.p[2]];
        if (t - me.heard > 5 && near(ctx, at, 50) && ctx.sound) { me.heard = t; ctx.sound('br_breakers_winch', at, 0.8); }
      };
      me.draw = function (pen, t) {
        var x = spec.p[0] + where(t);
        var f = Rigs.frame([x, spec.p[1], spec.p[2]], 0, 1);
        for (var s = -1; s <= 1; s += 2) {
          pen.part(f, 'box', [0, 6, s * HZ], [1.6, 12, 1.6], '#e8b83a');
          pen.part(f, 'box', [0, 0.6, s * HZ], [6, 1.2, 2.4], '#5a5f66');
        }
        pen.part(f, 'box', [0, 12.8, 0], [2.4, 1.6, HZ * 2 + 2], '#e8b83a');
        var tz = Math.sin(t * 0.07) * HZ * 0.6;
        var tr = child(f, [0, 12, tz], 0, 0, 0);
        pen.part(tr, 'box', [0, 0, 0], [3.2, 1.2, 3.2], '#3a3a3a');
        var drop = 10 + Math.sin(t * 0.11) * 4;
        pen.part(tr, 'box', [0, -drop / 2 - 0.6, 0], [0.12, drop, 0.12], '#2a2a2a');
        var hook = child(tr, [0, -drop - 1.2, 0], Math.sin(t * 0.7) * 0.04, 0, Math.sin(t * 0.5) * 0.05);
        pen.part(hook, 'box', [0, 0, 0], [0.8, 0.8, 0.8], '#e8b83a');
        pen.rod(point(hook, [0, 0, 0]), point(hook, [-3, -2.4, 0]), 0.1, '#2a2a2a');
        pen.rod(point(hook, [0, 0, 0]), point(hook, [3, -2.4, 0]), 0.1, '#2a2a2a');
        pen.part(hook, 'box', [0, -3.6, 0], [7, 2.4, 0.6], '#8a4a26');
        pen.part(hook, 'box', [0, -3.6, 0.32], [6, 0.3, 0.04], '#c8783a');
        var blink = (t % 1.2) < 0.3;
        pen.part(f, 'sph', [0, 14, 0], [0.7, 0.7, 0.7], blink ? '#ffb020' : '#5a3a10', blink ? { m: 'neon' } : null);
      };
      return me;
    });

    Rigs.register('breakers_horn', function (spec, ctx) {
      var me = { radius: 400, at: spec.p, kind: 'breakers_horn', blew: -100 };
      me.event = function (kind) {
        if (kind === 'flag_capture') { me.blew = Rigs.clock(); if (ctx.sound) ctx.sound('br_breakers_horn', spec.p, 3.0); }
      };
      me.draw = function (pen, t) {
        var age = t - me.blew;
        var f = Rigs.frame([spec.p[0], spec.p[1] + 7, spec.p[2] + 30], 0, 1);
        pen.part(f, 'cyl', [0, 0, 0], [1.2, 2.4, 1.2], '#c8a040', { m: 'metal' });
        pen.part(f, 'cone', [0, 1.6, 0.6], [1.0, 1.2, 1.0], '#c8a040', { m: 'metal', rx: 0.6 });
        if (age < 3) {
          for (var i = 0; i < 8; i++) {
            var ph = ((age * 1.2 + i / 8) % 1);
            pen.part(f, 'sph', [Math.sin(i) * ph, 2.4 + ph * 8, 1 + ph * 3], [1 + ph * 4, 1 + ph * 4, 1 + ph * 4], '#f4f4f0', { a: (1 - ph) * 0.6 });
          }
        }
      };
      return me;
    });

    Rigs.register('breakers_beacons', function (spec) {
      var HX = spec.hx || 60, HZ = spec.hz || 36;
      var me = { radius: 1e5, at: spec.p, kind: 'breakers_beacons' };
      me.draw = function (pen, t) {
        for (var sx = -1; sx <= 1; sx += 2) {
          for (var sz = -1; sz <= 1; sz += 2) {
            var on = ((t + (sx + 2) * 0.3 + (sz + 2) * 0.15) % 1.6) < 0.3;
            var p = [spec.p[0] + sx * (HX - 1), spec.p[1] + 2.4, spec.p[2] + sz * (HZ - 3)];
            var f = Rigs.frame(p, 0, 1);
            pen.part(f, 'box', [0, -1.2, 0], [0.3, 2.4, 0.3], '#5a5f66');
            pen.part(f, 'sph', [0, 0.2, 0], [0.9, 0.9, 0.9], on ? '#ff3a2a' : '#5a1410', on ? { m: 'neon' } : null);
          }
        }
      };
      return me;
    });

    // ------------------------------------------------------- the work
    /* A cutter knelt at the steel with his torch, the visor down: the
       flame on the work ``work`` up from where he kneels and two ahead of
       him, sparks showering off it; his gas bottles stood behind him. */
    Rigs.register('breakers_torch', function (spec, ctx) {
      var me = { radius: 140, at: spec.p, kind: 'breakers_torch', heard: -10 };
      var work = spec.work === undefined ? 1.4 : spec.work;
      me.update = function (dt, t) {
        if (t - me.heard > 2.5 && near(ctx, spec.p, 30) && ctx.sound) { me.heard = t; ctx.sound('br_breakers_torch', spec.p, 0.9); }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        pen.part(f, 'cyl', [-1.7, 1.4, -1.3], [1.0, 2.8, 1.0], '#3a6a3a');
        pen.part(f, 'cyl', [-2.8, 1.4, -1.3], [1.0, 2.8, 1.0], '#c83a2a');
        var drift = Math.sin(t * 1.2 + spec.p[0]) * 0.25;
        var tipAt = point(f, [-0.2 + drift, work, 2.0]);
        var F = folk(), M = global.Mannequin;
        if (F) {
          var o = F.kneel(M.merge(M.idle(t, spec.p[0] * 0.1), { hat: F.HATS.welder, hatColour: '#e8b83a', t: t,
                                                                lean: 0.25 + Math.max(0, 1.4 - work) * 0.25, nod: 0.35 }));
          o.hold = F.PROPS.torch;
          // the torch held in both hands, its nozzle on the flame
          var grip = [-0.25 + drift, work + 0.75, 1.15];
          o.aimR = F.trunk(grip, o);
          o.aimL = F.trunk([grip[0] + 0.45, grip[1] + 0.1, grip[2] - 0.15], o);
          var fr = person(pen, f, o);
          if (fr) pen.rod(point(fr.hand.r, [0, 0, 0.3]), tipAt, 0.2, '#8a8f96');
          // the hose back to the bottles
          if (fr && pen.near) pen.rod(point(fr.hand.r, [0, -0.1, 0]), point(f, [-2.2, 0.2, -1.3]), 0.12, '#2a2a2a');
        }
        var on = Math.sin(t * 0.4) > -0.6;
        if (on) {
          pen.part(Rigs.frame(tipAt, 0, 1), 'sph', [0, 0, 0], [0.5, 0.5, 0.5], '#c8e8ff', { m: 'neon' });
          pen.part(Rigs.frame(tipAt, 0, 1), 'sph', [0, 0, 0], [2.4, 2.4, 2.4], '#ffb060', { m: 'neon', a: 0.25 + 0.15 * Math.sin(t * 30) });
          if (pen.near) sparks(pen, tipAt, t, 16, 3.2, spec.p[0] * 0.1);
        }
      };
      return me;
    });

    Rigs.register('breakers_cutter', function (spec, ctx) {
      var seed = spec.seed || 0;
      var me = { radius: 160, at: spec.p, kind: 'breakers_cutter', slot: -1 };
      var T = 38;
      me.update = function (dt, t) {
        var slot = Math.floor((t + seed * 7) / T), k = (t + seed * 7) - slot * T;
        if (slot !== me.slot && k > 30) { me.slot = slot; if (near(ctx, spec.p, 90) && ctx.sound) ctx.sound('br_breakers_clang', spec.p, 1.4); }
      };
      me.draw = function (pen, t) {
        var k = (t + seed * 7) % T;
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        pen.part(f, 'box', [0, 3.5, 3], [8, 7, 0.6], '#8a4a26');
        var cut = Math.min(1, k / 30);
        var fall = k > 30 ? smooth((k - 30) / 1.2) : 0;
        if (k < 34) {
          var piece = child(f, [-1.8, 4.8 - fall * 4.2, 3.0 - fall * 1.5], fall * 1.2, 0, fall * 0.3);
          pen.part(piece, 'box', [0, 0, 0], [3.2, 3.2, 0.62], '#9a5a32');
        }
        pen.part(f, 'box', [-1.8, 4.8, 2.68], [3.4, 3.4, 0.05], '#2a1a10', { a: 0.8 * cut });
        // the cutter stood at the plate in his hard hat and visor, the torch
        // in both hands following the cut round the square, a step back
        // once the piece has dropped
        var man = child(f, [1.6, 0, 0.75], 0, -0.3, 0);
        var F = folk(), M = global.Mannequin;
        var tip = null;
        if (k < 30) {
          var along = cut * 13.6;
          var seg = Math.floor(along / 3.4), u = (along % 3.4) / 3.4;
          var pts = [[-0.1, 6.5], [-3.5, 6.5], [-3.5, 3.1], [-0.1, 3.1], [-0.1, 6.5]];
          var a = pts[Math.min(3, seg)], b = pts[Math.min(4, seg + 1)];
          tip = point(f, [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, 2.6]);
        }
        if (F) {
          var o = M.merge(M.idle(t, seed + 2), { hat: F.HATS.welder, hatColour: '#f2f2f2', kit: [{ k: 'apron', c: '#6a4a2a' }],
                                                  hold: F.PROPS.torch, t: t });
          if (tip) {
            var tl = F.inFrame(man, tip);
            var d = Math.hypot(tl[0], tl[2]) || 1;
            var grip = [tl[0] - tl[0] / d * 1.2, tl[1] - 0.3, tl[2] - tl[2] / d * 1.2];
            o.aimR = F.trunk(grip, o);
            o.aimL = F.trunk([grip[0] + 0.4, grip[1] - 0.1, grip[2] - 0.2], o);
            o.lean = 0.1;
          } else {
            o.ra = -0.3; o.nod = 0.25;
          }
          var fr = person(pen, man, o);
          if (fr && tip) pen.rod(point(fr.hand.r, [0, 0, 0.3]), tip, 0.2, '#8a8f96');
        }
        if (tip) {
          pen.part(Rigs.frame(tip, 0, 1), 'sph', [0, 0, 0], [0.5, 0.5, 0.5], '#c8e8ff', { m: 'neon' });
          if (pen.near) sparks(pen, tip, t, 12, 2.6, seed);
        }
      };
      return me;
    });

    Rigs.register('breakers_winch', function (spec, ctx) {
      var B = spec.b_p;
      var me = { radius: 200, at: spec.p, kind: 'breakers_winch', heard: -10 };
      me.update = function (dt, t) {
        if (t - me.heard > 8 && near(ctx, spec.p, 50) && ctx.sound) { me.heard = t; ctx.sound('br_breakers_winch', spec.p, 1.0); }
      };
      me.draw = function (pen, t) {
        var taut = 0.5 + 0.5 * Math.sin(t * 0.3);
        var f = Rigs.frame(spec.p, 0, 1);
        pen.part(child(f, [0, 0, 0], t * 0.6 * taut, 0, 0), 'cyl', [0, 0, 0], [3.2, 3.0, 3.2], '#5a5f66', { rz: Math.PI / 2 });
        var prev = spec.p;
        for (var i = 1; i <= 10; i++) {
          var u = i / 10;
          var p = [spec.p[0] + (B[0] - spec.p[0]) * u, spec.p[1] + (B[1] - spec.p[1]) * u - Math.sin(u * Math.PI) * (1 - taut) * 4,
                   spec.p[2] + (B[2] - spec.p[2]) * u];
          pen.rod(prev, p, 0.25, '#2a2a2a');
          prev = p;
        }
      };
      return me;
    });

    Rigs.register('breakers_crane', function (spec, ctx) {
      var seed = spec.seed || 0;
      var me = { radius: 400, at: spec.p, kind: 'breakers_crane' };
      me.draw = function (pen, t) {
        var slew = Math.sin(t * 0.05 + seed) * 1.1 + (spec.yaw || 0);
        var f = child(Rigs.frame([spec.p[0], spec.p[1] + 40, spec.p[2]], 0, 1), [0, 0, 0], 0, slew, 0);
        pen.part(f, 'box', [0, 2, 0], [7, 4, 7], '#e8b83a');
        pen.part(f, 'box', [0, 3, -1], [3, 3, 3], '#2a3a4a');
        pen.part(f, 'box', [0, 5.2, 18], [2.0, 1.6, 40], '#e8b83a');
        pen.part(f, 'box', [0, 5.2, -9], [2.4, 2.4, 10], '#e8b83a');
        pen.part(f, 'box', [0, 3, -13], [4, 4, 3], '#5a5f66');
        pen.rod(point(f, [0, 14, 0]), point(f, [0, 6, 36]), 0.15, '#2a2a2a');
        pen.rod(point(f, [0, 14, 0]), point(f, [0, 6, -12]), 0.15, '#2a2a2a');
        pen.part(f, 'box', [0, 9, 0], [1.2, 10, 1.2], '#e8b83a');
        var reach = 24 + Math.sin(t * 0.08 + seed) * 8;
        var drop = 18 + Math.sin(t * 0.06 + seed * 2) * 6;
        var tr = child(f, [0, 4.4, reach], 0, 0, 0);
        pen.part(tr, 'box', [0, 0, 0], [2.4, 0.8, 2.4], '#3a3a3a');
        pen.part(tr, 'box', [0, -drop / 2, 0], [0.12, drop, 0.12], '#2a2a2a');
        var load = child(tr, [0, -drop - 1, 0], Math.sin(t * 0.6 + seed) * 0.06, Math.sin(t * 0.2) * 0.4, Math.sin(t * 0.5) * 0.06);
        pen.part(load, 'box', [0, 0, 0], [0.8, 0.8, 0.8], '#e8b83a');
        pen.rod(point(load, [0, 0, 0]), point(load, [-4, -3, 0]), 0.1, '#2a2a2a');
        pen.rod(point(load, [0, 0, 0]), point(load, [4, -3, 0]), 0.1, '#2a2a2a');
        pen.part(load, 'box', [0, -5, 0], [9, 4, 1.2], '#8a2a24');
        pen.part(load, 'box', [0, -6.6, 0.1], [9, 0.8, 1.2], '#2a2a2c');
        var blink = (t % 1.4) < 0.3;
        pen.part(f, 'sph', [0, 6.4, 38], [0.6, 0.6, 0.6], blink ? '#ff3a2a' : '#5a1410', blink ? { m: 'neon' } : null);
      };
      return me;
    });

    /* Workers in hard hats and hi-vis vests carrying gas bottles across
       the yard on their shoulders, or going back empty-handed for the next:
       out along one side of their way and back along the other, so nobody
       walks through anybody, the stride matched to the ground. */
    Rigs.register('breakers_workers', function (spec) {
      var x0 = spec.x0, x1 = spec.x1, n = spec.n || 3, seed = spec.seed || 0;
      var lo = Math.min(x0, x1), hi = Math.max(x0, x1), R = 1.8;
      var me = { radius: (hi - lo) / 2 + 40, at: [(lo + hi) / 2, spec.p[1], spec.p[2]], kind: 'breakers_workers' };
      var VESTS = ['#f2a83a', '#e8f03a', '#f2a83a', '#e8f03a', '#ff6a2a'];
      var straight = hi - lo - 2 * R, L = 2 * straight + Math.PI * 2 * R, V = 2.4;
      function where(d) {
        d = ((d % L) + L) % L;
        var z = spec.p[2];
        if (d < straight) return [lo + R + d, z + R, Math.PI / 2];
        d -= straight;
        if (d < Math.PI * R) { var th = d / R; return [hi - R + Math.sin(th) * R, z + Math.cos(th) * R, Math.PI / 2 + th]; }
        d -= Math.PI * R;
        if (d < straight) return [hi - R - d, z - R, -Math.PI / 2];
        d -= straight;
        var th2 = d / R;
        return [lo + R - Math.sin(th2) * R, z - Math.cos(th2) * R, -Math.PI / 2 + th2];
      }
      me.draw = function (pen, t) {
        var F = folk(), M = global.Mannequin;
        if (!F) return;
        for (var i = 0; i < n; i++) {
          var d = t * V + (i / n + hash(i * 3.3 + seed) * 0.08) * L;
          var w = where(d);
          var at = [w[0], spec.p[1], w[1]];
          if (pen.away(at) > 160) continue;
          var o = M.merge(M.walk(d / 3.8 * TAU, 0.5), { hat: 'hardhat', hatColour: i % 2 ? '#e8b83a' : '#f2f2f2',
                                                         kit: [{ k: 'vest', c: VESTS[i % VESTS.length] }], t: t });
          // the bottle carriers take it out one way and come back empty,
          // the front end of the bottle held up in the right hand
          var into = ((d % L) + L) % L;
          var carrying = i % 2 === 0 && into < straight + Math.PI * R;
          if (carrying) { o.aimR = [-1.0, 2.5, 1.65]; o.twist = (o.twist || 0) * 0.5; }
          var fr = person(pen, Rigs.frame(at, w[2], 1), o, pen.away(at) < 70);
          if (carrying) F.wear(pen, fr, 'cylinder', ['#3a6a3a', '#c83a2a', '#e8b83a'][i % 3]);
        }
      };
      return me;
    });

    Rigs.register('breakers_smoke', function (spec) {
      var n = spec.n || 6;
      var me = { radius: 400, at: spec.p, kind: 'breakers_smoke' };
      me.draw = function (pen, t) {
        var m = n * 3;
        for (var i = 0; i < m; i++) {
          var ph = (t * 0.07 + i / m) % 1;
          var s = 2.2 + ph * 9 + hash(i + 3) * 2;
          var w = Math.sin(t * 0.3 + i * 1.7) * (1 + ph * 3);
          var at = [spec.p[0] + w + ph * 6, spec.p[1] + ph * 44, spec.p[2] + ph * 26 + Math.cos(t * 0.23 + i) * ph * 3];
          var fade = smooth(ph * 6) * (1 - ph);
          pen.part(Rigs.frame(at, 0, 1), 'sph', [0, 0, 0], [s, s * 0.85, s], ['#3a3236', '#4a4246', '#5a5256'][i % 3], { a: fade * 0.34 });
        }
        var fl = 0.35 + 0.25 * Math.sin(t * 7.3) + 0.15 * Math.sin(t * 13.1);
        pen.part(Rigs.frame([spec.p[0], spec.p[1] - 1, spec.p[2]], 0, 1), 'sph', [0, 0, 0], [3, 1.2, 3], '#ff8a2a', { m: 'neon', a: fl });
      };
      return me;
    });

    Rigs.register('breakers_dozer', function (spec, ctx) {
      var x0 = spec.x0, x1 = spec.x1;
      var me = { radius: 200, at: spec.p, kind: 'breakers_dozer', heard: -10 };
      me.update = function (dt, t) {
        if (t - me.heard > 4 && near(ctx, spec.p, 50) && ctx.sound) { me.heard = t; ctx.sound('br_breakers_dozer', spec.p, 0.9); }
      };
      me.draw = function (pen, t) {
        var k = (t / 24) % 1, u = k < 0.6 ? smooth(k / 0.6) : 1 - smooth((k - 0.6) / 0.4);
        var x = x0 + (x1 - x0) * u;
        var f = Rigs.frame([x, spec.p[1], spec.p[2]], x1 > x0 ? Math.PI / 2 : -Math.PI / 2, 1);
        pen.part(f, 'box', [-1.6, 0.9, 0], [1.2, 1.8, 6], '#2a2a2a');
        pen.part(f, 'box', [1.6, 0.9, 0], [1.2, 1.8, 6], '#2a2a2a');
        pen.part(f, 'box', [0, 2.6, -0.4], [4, 2, 5], '#e8b83a');
        pen.part(f, 'box', [0, 4.6, -1.2], [3, 2.2, 2.6], '#e8b83a');
        pen.part(f, 'box', [0, 4.8, -0.1], [2.6, 1.4, 0.1], '#a8d8f0', { a: 0.6 });
        pen.part(f, 'box', [0, 1.6, 3.8], [5.6, 2.6, 0.5], '#c89a2a');
        for (var j = 0; j < 4; j++) pen.part(f, 'box', [(j - 1.5) * 1.3, 0.6 + (j % 2) * 0.5, 4.6 + (j % 3) * 0.4], [1.2, 1.0 + j * 0.2, 1.0], '#8a4a26');
        pen.part(f, 'cyl', [1.2, 6.2, -2.0], [0.4, 1.6, 0.4], '#3a3a3a');
        var ph = (t * 1.5) % 1;
        pen.part(f, 'sph', [1.2, 7.4 + ph * 3, -2.0], [0.8 + ph * 2, 0.8 + ph * 2, 0.8 + ph * 2], '#3a3a3a', { a: (1 - ph) * 0.5 });
      };
      return me;
    });

    Rigs.register('breakers_laundry', function (spec) {
      var x0 = spec.x0, x1 = spec.x1;
      var me = { radius: Math.abs(x1 - x0) / 2 + 40, at: [(x0 + x1) / 2, spec.p[1], spec.p[2]], kind: 'breakers_laundry' };
      var CL = ['#e83a5a', '#3a8ae8', '#f2f2f2', '#e8c83a', '#4ab86a', '#c86ac8'];
      me.draw = function (pen, t) {
        for (var l = 0; l < 3; l++) {
          var y = spec.p[1] + 9 + l * 1.5, z = spec.p[2] + (l - 1) * 3;
          var a = [x0 + l * 12, y, z], b = [x0 + l * 12 + (x1 - x0) * 0.3, y, z];
          pen.rod(a, b, 0.06, '#2a2a2a');
          for (var k = 0; k < 7; k++) {
            var u = (k + 0.5) / 7;
            var p = [a[0] + (b[0] - a[0]) * u, y - 0.9, z];
            if (pen.away(p) > 120) continue;
            pen.part(child(Rigs.frame(p, 0, 1), [0, 0.9, 0], Math.sin(t * 2.2 + k + l) * 0.35, 0, 0), 'box', [0, -0.9, 0],
                     [1.4, 1.8, 0.08], CL[(k + l * 2) % CL.length]);
          }
        }
      };
      return me;
    });

    Rigs.register('breakers_bunting', function (spec) {
      var x0 = spec.x0, x1 = spec.x1;
      var me = { radius: Math.abs(x1 - x0) / 2 + 40, at: [(x0 + x1) / 2, spec.p[1], spec.p[2]], kind: 'breakers_bunting' };
      var CL = ['#e83a2a', '#ffd23a', '#2a8ae8', '#2ab86a', '#f2f2f2'];
      me.draw = function (pen, t) {
        var n = 26;
        var prev = null;
        for (var k = 0; k <= n; k++) {
          var u = k / n;
          var p = [x0 + (x1 - x0) * u, spec.p[1] - Math.sin(u * Math.PI * 3) * 1.2, spec.p[2]];
          if (prev) pen.rod(prev, p, 0.05, '#3a3a3a');
          if (k < n && pen.away(p) < 140) {
            pen.part(child(Rigs.frame(p, 0, 1), [0, 0, 0], Math.sin(t * 3 + k) * 0.3, 0, 0), 'tri', [0, -0.6, 0],
                     [1.0, 1.2, 0.1], CL[k % CL.length], { rz: Math.PI });
          }
          prev = p;
        }
      };
      return me;
    });

    Rigs.register('breakers_sparks', function (spec) {
      var me = { radius: 120, at: spec.p, kind: 'breakers_sparks' };
      me.draw = function (pen, t) {
        var on = (t % 5) < 3.2;
        if (!on) return;
        var at = [spec.p[0] + Math.sin(t * 0.3) * 4, spec.p[1], spec.p[2]];
        var flick = 0.5 + 0.5 * Math.sin(t * 47);
        pen.part(Rigs.frame(at, 0, 1), 'sph', [0, 0, 0], [6, 6, 6], '#bfe4ff', { m: 'neon', a: 0.12 + 0.1 * flick });
        pen.part(Rigs.frame(at, 0, 1), 'sph', [0, 0, 0], [0.6, 0.6, 0.6], '#ffffff', { m: 'neon' });
        if (pen.near) sparks(pen, at, t, 14, 2.4, 3);
      };
      return me;
    });

    // ------------------------------------------------------- the beach's folk
    Rigs.register('breakers_dog', function (spec, ctx) {
      var x0 = spec.x0, x1 = spec.x1;
      var me = { radius: 1e5, at: spec.p, kind: 'breakers_dog', barked: -10 };
      var where = function (t) {
        var k = (t / 60) % 1;
        var u = 0.5 + 0.5 * Math.sin(k * TAU);
        var dash = Math.max(0, Math.sin(t * 0.4)) * 6;
        return [x0 + (x1 - x0) * u, spec.p[1], spec.p[2] + Math.sin(t * 0.13) * 3 - dash * 0.5];
      };
      me.update = function (dt, t) {
        var at = where(t);
        if (t - me.barked > 9 && near(ctx, at, 40) && ctx.sound) { me.barked = t; ctx.sound('br_breakers_bark', at, 1.0); }
      };
      me.draw = function (pen, t) {
        var at = where(t), nx = where(t + 0.3);
        var moving = flat(at, nx) > 0.05;
        var f = Rigs.frame(at, Math.atan2(nx[0] - at[0], nx[2] - at[2]), 1);
        var gait = moving ? Math.sin(t * 14) * 0.6 : 0;
        pen.part(f, 'rbox', [0, 1.6, 0], [1.1, 1.0, 2.6], '#c8945a');
        pen.part(f, 'rhead', [0, 2.3, 1.5], [0.9, 0.9, 1.0], '#c8945a');
        pen.part(f, 'box', [0, 2.1, 2.1], [0.5, 0.4, 0.6], '#3a2a1a');
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.35, 2.85, 1.4], [0.25, 0.5, 0.2], '#8a643a');
        for (var l = 0; l < 4; l++) {
          var lx = l % 2 ? 0.4 : -0.4, lz = l < 2 ? 0.9 : -0.9;
          pen.part(child(f, [lx, 1.2, lz], (l === 0 || l === 3 ? gait : -gait), 0, 0), 'box', [0, -0.6, 0], [0.3, 1.2, 0.3], '#a87a4a');
        }
        pen.part(child(f, [0, 2.0, -1.3], -0.8 + Math.sin(t * 9) * 0.3, Math.sin(t * 11) * 0.5, 0), 'box', [0, 0.5, 0], [0.2, 1.0, 0.2], '#c8945a');
      };
      return me;
    });

    Rigs.register('breakers_duck', function (spec) {
      var me = { radius: 200, at: spec.p, kind: 'breakers_duck' };
      me.draw = function (pen, t) {
        var at = [spec.p[0] + Math.sin(t * 0.05) * 40, spec.p[1] + Math.sin(t * 1.3) * 0.15, spec.p[2] + Math.sin(t * 0.08) * 10];
        var f = child(Rigs.frame(at, t * 0.1, 1.4), [0, 0, 0], Math.sin(t * 1.3) * 0.15, 0, Math.sin(t * 1.1) * 0.12);
        pen.part(f, 'sph', [0, 0.3, 0], [1.4, 0.9, 1.8], '#ffd23a');
        pen.part(f, 'sph', [0, 1.0, 0.6], [0.9, 0.9, 0.9], '#ffd23a');
        pen.part(f, 'box', [0, 0.95, 1.15], [0.5, 0.2, 0.4], '#ff8a2a');
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'sph', [s * 0.3, 1.2, 0.95], [0.14, 0.14, 0.1], '#1a1a1a');
      };
      return me;
    });

    Rigs.register('breakers_bottle', function (spec, ctx) {
      var me = { radius: 80, at: spec.p, kind: 'breakers_bottle', open: 0, chimed: -100 };
      me.update = function (dt, t) {
        var list = ctx.players ? ctx.players() : [];
        var close = false;
        for (var i = 0; i < list.length; i++) if (list[i].pos && flat(list[i].pos, spec.p) < 4) close = true;
        if (close && me.open < 0.1 && t - me.chimed > 10 && ctx.sound) { me.chimed = t; ctx.sound('br_breakers_chime', spec.p, 1.0); }
        me.open = approach(me.open, close ? 1 : 0, 0.8, dt);
      };
      me.draw = function (pen, t) {
        var f = child(Rigs.frame([spec.p[0], spec.p[1] + 0.35, spec.p[2]], 0.7, 1), [0, 0, 0], 0, 0, Math.PI / 2 - 0.2);
        pen.part(f, 'capsule', [0, 0, 0], [0.7, 2.2, 0.7], '#4ab87a', { a: 0.6, m: 'glass' });
        pen.part(f, 'cyl', [0, 1.2, 0], [0.4, 0.4, 0.4], '#8a6a3a');
        var glint = Math.max(0, Math.sin(t * 1.3)) > 0.97;
        if (glint) pen.part(f, 'sph', [0, 0.3, 0.3], [0.5, 0.5, 0.5], '#ffffff', { m: 'neon' });
        if (me.open > 0.02) {
          var s = Rigs.frame([spec.p[0], spec.p[1] + 1.5 + me.open * 3, spec.p[2]], t * 0.5, 1);
          pen.part(s, 'box', [0, 0, 0], [1.6 * me.open, 2.2 * me.open, 0.05], '#f2e8c8');
          pen.part(s, 'cyl', [0, 1.1 * me.open, 0], [0.3, 1.8 * me.open, 0.3], '#d8c8a0', { rz: Math.PI / 2 });
          pen.part(s, 'sph', [0, 0, 0], [4 * me.open, 4 * me.open, 0.2], '#fff2c0', { m: 'neon', a: 0.2 * me.open });
        }
      };
      return me;
    });

    Rigs.register('breakers_figurehead', function (spec, ctx) {
      var me = { radius: 160, at: spec.p, kind: 'breakers_figurehead', lit: -100 };
      me.event = function (kind) { if (kind === 'flag_capture') me.lit = Rigs.clock(); };
      me.draw = function (pen, t) {
        var f = child(Rigs.frame(spec.p, 0, 1), [0, 0, 0], -0.5, 0, 0);
        pen.part(f, 'rbox', [0, 0, 0.8], [1.8, 4.6, 1.4], '#e8e0d0');
        pen.part(f, 'rhead', [0, 3.0, 1.0], [1.4, 1.4, 1.4], '#e8e0d0');
        pen.part(f, 'box', [0, 3.6, 0.6], [1.6, 1.2, 1.2], '#c8a040');
        pen.part(f, 'cone', [0, -3.2, 0.8], [2.0, 2.4, 1.6], '#2a6a6a', { rx: Math.PI });
        var arm = child(f, [0.8, 1.6, 1.2], -1.0, 0, -0.3);
        pen.part(arm, 'box', [0, -1.1, 0], [0.4, 2.2, 0.4], '#e8e0d0');
        var lp = point(arm, [0, -2.4, 0]);
        var on = t - me.lit < 8 ? 1 : 0.15 + 0.1 * Math.sin(t * 2);
        pen.part(Rigs.frame(lp, 0, 1), 'box', [0, 0, 0], [0.8, 1.0, 0.8], '#3a3a3a');
        pen.part(Rigs.frame(lp, 0, 1), 'sph', [0, 0, 0], [0.6, 0.7, 0.6], '#ffcf70', { m: 'neon', a: on });
        if (on > 0.5) pen.part(Rigs.frame(lp, 0, 1), 'sph', [0, 0, 0], [5, 5, 5], '#ffcf70', { m: 'neon', a: 0.2 });
      };
      return me;
    });

    Rigs.register('breakers_drips', function (spec) {
      var x0 = spec.x0, x1 = spec.x1;
      var me = { radius: Math.abs(x1 - x0) / 2 + 30, at: [(x0 + x1) / 2, spec.p[1], spec.p[2]], kind: 'breakers_drips' };
      me.draw = function (pen, t) {
        for (var i = 0; i < 12; i++) {
          var x = x0 + (x1 - x0) * hash(i * 2.7 + 1);
          var ph = ((t + hash(i) * 5) % 1.6) / 1.6;
          var at = [x, spec.p[1] - ph * ph * 8.8, spec.p[2] + (hash(i * 1.7) - 0.5) * 6];
          if (pen.away(at) > 60) continue;
          pen.part(Rigs.frame(at, 0, 1), 'sph', [0, 0, 0], [0.2, 0.4, 0.2], '#c8c0a8', { a: 0.8 });
        }
      };
      return me;
    });

    // ------------------------------------------------------- the yard's odds and ends
    Rigs.register('breakers_radar', function (spec) {
      var me = { radius: 260, at: spec.p, kind: 'breakers_radar' };
      var v = 0.9 + 0.2 * hash(spec.seed || 1);
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, t * v, 1);
        pen.part(Rigs.frame(spec.p, 0, 1), 'cyl', [0, 0.3, 0], [1.4, 0.6, 1.4], '#e8e4dc');
        pen.part(f, 'box', [0, 0.9, 0], [7.0, 0.5, 0.7], '#f2efe6');
        pen.part(f, 'box', [0, 0.9, 0.45], [6.6, 0.3, 0.2], '#2a2a2c');
        pen.part(f, 'sph', [3.6, 0.9, 0], [0.3, 0.3, 0.3], '#ff3a2a', { m: 'neon' });
      };
      return me;
    });

    Rigs.register('breakers_kites', function (spec) {
      var n = spec.n || 3, seed = spec.seed || 0, R = spec.r || 60;
      var me = { radius: 1e5, at: spec.p, kind: 'breakers_kites' };
      var COLS = [['#ff3a6a', '#ffd23a'], ['#3ac8ff', '#ffffff'], ['#7ae05a', '#ff8a2a'], ['#c86ac8', '#ffd23a']];
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var h1 = hash(i * 3.7 + seed), h2 = hash(i * 5.3 + seed + 1);
          var base = [spec.p[0] + (h1 - 0.5) * R * 2, spec.p[1], spec.p[2] + (h2 - 0.5) * 20];
          var sway = Math.sin(t * (0.4 + h1 * 0.3) + i) * 6, bob = Math.sin(t * (0.9 + h2 * 0.5) + i * 2) * 2.5;
          var at = [base[0] + sway, base[1] + 34 + h2 * 16 + bob, base[2] + 14 + h1 * 10];
          var c = COLS[(i + seed) % COLS.length];
          var f = child(Rigs.frame(at, Math.sin(t * 0.7 + i) * 0.3, 1), [0, 0, 0], -0.5, 0, Math.sin(t * 1.3 + i) * 0.35);
          pen.part(child(f, [0, 0, 0], 0, 0, Math.PI / 4), 'box', [0, 0, 0], [2.6, 2.6, 0.08], c[0]);
          pen.part(child(f, [0, 0, 0], 0, 0, Math.PI / 4), 'box', [0.65, 0.65, 0.05], [1.3, 1.3, 0.08], c[1]);
          for (var k = 1; k <= 5; k++) {
            var w = Math.sin(t * 4 + k * 0.9 + i) * 0.6 * k * 0.4;
            pen.part(f, 'box', [w, -1.9 - k * 1.1, 0], [0.5, 0.3, 0.08], c[k % 2]);
          }
          // the string, down to a roof in the town
          var a = at, b2 = base;
          var dx = b2[0] - a[0], dy = b2[1] - a[1], dz = b2[2] - a[2];
          var L = Math.hypot(dx, dy, dz);
          var mid = [(a[0] + b2[0]) / 2, (a[1] + b2[1]) / 2, (a[2] + b2[2]) / 2];
          var g = Rigs.frame(mid, Math.atan2(dx, dz), 1);
          pen.part(child(g, [0, 0, 0], Math.atan2(Math.hypot(dx, dz), dy), 0, 0), 'box',
                   [0, 0, 0], [0.06, L, 0.06], '#f2f2f2', { a: 0.7 });
        }
      };
      return me;
    });

    Rigs.register('breakers_ship', function (spec, ctx) {
      var X = spec.reach || 700, P = spec.period || 900;
      var me = { radius: 1e5, at: spec.p, kind: 'breakers_ship', hooted: -100 };
      var where = function (t) {
        var u = ((t / P) % 1);
        return [spec.p[0] - X + 2 * X * u, spec.p[1], spec.p[2] + Math.sin(u * Math.PI) * 60];
      };
      me.draw = function (pen, t) {
        var at = where(t);
        var f = Rigs.frame(at, Math.PI / 2, 1);
        pen.part(f, 'box', [0, 4, 0], [16, 8, 110], '#3a3034');
        pen.part(f, 'box', [0, 8.6, 0], [16.2, 1.2, 110.2], '#8a2a24');
        pen.part(f, 'box', [0, 6, 58], [10, 12, 10], '#3a3034');
        pen.part(f, 'box', [0, 14, -40], [13, 12, 16], '#d8d4cc');
        pen.part(f, 'box', [0, 18, -40], [13.2, 1.4, 16.2], '#2a3440');
        pen.part(f, 'cyl', [0, 25, -44], [5, 10, 5], '#e8b83a');
        pen.part(f, 'cyl', [0, 30.6, -44], [5.1, 1.4, 5.1], '#2a2a2c');
        for (var k = 0; k < 4; k++) pen.part(f, 'box', [0, 12, 28 - k * 18], [12, 6, 10], ['#c84a3a', '#3a8ac8', '#e8b83a', '#4aa86a'][k]);
        pen.part(f, 'sph', [0, 22, -40], [0.9, 0.9, 0.9], '#ff5a3a', { m: 'neon' });
        pen.part(f, 'sph', [0, 10, 62], [0.8, 0.8, 0.8], '#ffffff', { m: 'neon' });
        for (var i = 0; i < 6; i++) {
          var ph = ((t * 0.12 + i / 6) % 1);
          pen.part(f, 'sph', [0, 33 + ph * 22, -44 - ph * 26], [3 + ph * 9, 3 + ph * 9, 3 + ph * 9], '#4a4248', { a: 0.5 * (1 - ph) });
        }
      };
      return me;
    });

    Rigs.register('breakers_goats', function (spec, ctx) {
      var x0 = spec.x0, x1 = spec.x1, n = spec.n || 2, seed = spec.seed || 0;
      var me = { radius: Math.abs(x1 - x0) / 2 + 60, at: [(x0 + x1) / 2, spec.p[1], spec.p[2]], kind: 'breakers_goats', bleated: -10 };
      var where = function (i, t) {
        var h = hash(i * 4.1 + seed), v = 0.012 + h * 0.01;
        var u = 0.5 + 0.5 * Math.sin(t * v * TAU / 6 + h * 9);
        return [x0 + (x1 - x0) * u, spec.p[1], spec.p[2] + Math.sin(t * 0.21 + i * 2) * 2.4];
      };
      me.update = function (dt, t) {
        if (t - me.bleated < 7 || !ctx.sound) return;
        for (var i = 0; i < n; i++) {
          var at = where(i, t);
          if (near(ctx, at, 26)) { me.bleated = t; ctx.sound('br_breakers_bleat', at, 1.0); return; }
        }
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var at = where(i, t), nx = where(i, t + 0.5);
          if (pen.away(at) > 140) continue;
          var moving = flat(at, nx) > 0.02;
          var f = Rigs.frame(at, Math.atan2(nx[0] - at[0], nx[2] - at[2]), 1);
          var graze = moving ? 0 : 0.7;
          var gait = moving ? Math.sin(t * 10 + i) * 0.5 : 0;
          var coat = ['#f2efe6', '#5a4a3a', '#c8a27a'][(i + seed) % 3];
          pen.part(f, 'rbox', [0, 1.9, 0], [1.2, 1.2, 2.4], coat);
          var hd = child(f, [0, 2.4, 1.2], graze, 0, 0);
          pen.part(hd, 'rbox', [0, 0.3, 0.5], [0.7, 0.8, 1.1], coat);
          pen.part(hd, 'box', [0, -0.25, 0.75], [0.2, 0.6, 0.2], coat);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(child(hd, [s * 0.2, 0.75, 0.2], -0.6, 0, s * 0.3), 'box', [0, 0.35, 0], [0.14, 0.7, 0.14], '#8a7a6a');
            pen.part(hd, 'box', [s * 0.45, 0.45, 0.2], [0.5, 0.15, 0.25], coat);
          }
          for (var l = 0; l < 4; l++) {
            var lx = l % 2 ? 0.4 : -0.4, lz = l < 2 ? 0.85 : -0.85;
            pen.part(child(f, [lx, 1.4, lz], (l === 0 || l === 3 ? gait : -gait), 0, 0), 'box', [0, -0.7, 0], [0.25, 1.4, 0.25], '#4a3a2a');
          }
          pen.part(child(f, [0, 2.4, -1.2], 0.6 + Math.sin(t * 6 + i) * 0.3, 0, 0), 'box', [0, 0.25, 0], [0.25, 0.5, 0.15], coat);
        }
      };
      return me;
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH;
    var seg = K.seg, lerp = K.lerp, outCubic = K.outCubic;
    var dot = K.dot, additive = K.additive, fitSize = K.fitSize, between = K.between;

    Intro.register('br_breakers', {
      tagline: "The tide comes in. The ships don't leave.",
      accent: '#ff8a3a',
      cues: [[0.3, 'br_breakers_gull', 0.6], [0.8, 'br_breakers_torch', 0.9], [1.8, 'br_breakers_torch', 0.9],
             [2.7, 'br_breakers_clang', 1.2], [3.2, 'br_breakers_horn', 0.7]],
      shakes: [[2.75, 14, 0.5]],
      tagY: 784, tagAt: 4.0,
      setup: function (r) {
        var d = { haze: [], spark: [], gulls: [] };
        for (var i = 0; i < 60; i++) d.spark.push({ a: r() * TAU, v: between(r, 80, 320), ph: r() });
        for (var g = 0; g < 5; g++) d.gulls.push({ x: r() * VW, y: between(r, 80, 260), s: between(r, 0.6, 1.2), ph: r() * 6 });
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#4a3a6a'); sky.addColorStop(0.45, '#c86a6a'); sky.addColorStop(0.62, '#ffa060'); sky.addColorStop(0.63, '#6a5a6a'); sky.addColorStop(1, '#3a3038');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        // the sun, enormous, going down into the haze
        var sy = 520 + t * 8;
        additive(ctx, function () { dot(ctx, '#ff9a4a', 800, sy, 420, 0.5); });
        ctx.fillStyle = '#ff7a3a'; ctx.beginPath(); ctx.arc(800, sy, 230, 0, TAU); ctx.fill();
        ctx.fillStyle = 'rgba(120,60,80,0.45)';
        for (var b = 0; b < 4; b++) ctx.fillRect(500, sy - 120 + b * 60, 600, 8 + b * 3);
        ctx.fillStyle = 'rgba(255,190,120,0.35)';
        for (var k = 0; k < 10; k++) ctx.fillRect(800 - 120 + Math.sin(t * 2 + k) * 30, 570 + k * 9, 240 - k * 18, 3);
        // the next plots down the beach, ship after ship run up the sand
        ctx.fillStyle = '#4a3a44';
        for (var hs = 0; hs < 9; hs++) {
          var hx = 20 + hs * 180 + (hs % 2) * 50, hw = 110 + (hs * 37) % 60, hh = 34 + (hs * 23) % 30;
          ctx.fillRect(hx, 568 - hh, hw, hh);
          if (hs % 3 !== 1) ctx.fillRect(hx + hw * 0.15, 568 - hh - 22, hw * 0.24, 22);
          if (hs % 3 === 0) ctx.fillRect(hx + hw * 0.2, 568 - hh - 40, 12, 18);
        }
        // the beached hulls in silhouette: a freighter's raked bow, her
        // foremast; a liner's stern, her house and her funnel; a crane
        ctx.fillStyle = '#2a2026';
        ctx.beginPath(); ctx.moveTo(20, 568); ctx.lineTo(20, 336); ctx.lineTo(330, 326); ctx.lineTo(352, 304);
        ctx.lineTo(430, 296); ctx.quadraticCurveTo(436, 430, 476, 568); ctx.fill();
        ctx.fillRect(196, 150, 9, 180); ctx.fillRect(150, 196, 100, 6);
        ctx.fillRect(380, 268, 6, 30); ctx.fillRect(360, 262, 46, 6);
        ctx.beginPath(); ctx.moveTo(1090, 568); ctx.quadraticCurveTo(1096, 420, 1124, 356); ctx.lineTo(1600, 344);
        ctx.lineTo(1600, 568); ctx.fill();
        ctx.fillRect(1250, 262, 230, 96); ctx.fillRect(1236, 254, 258, 10); ctx.fillRect(1330, 186, 54, 72);
        ctx.fillRect(988, 200, 12, 368); ctx.fillRect(900, 200, 220, 9); ctx.fillRect(1096, 209, 3, 70);
        ctx.fillRect(1084, 279, 28, 16);
        ctx.fillStyle = '#ffcf80';
        for (var wv = 0; wv < 8; wv++) if ((wv * 7 + 3) % 5 !== 0) ctx.fillRect(1264 + wv * 26, 290, 12, 9);
        additive(ctx, function () { dot(ctx, '#ff3a2a', 994, 196, 16, (t * 1.3) % 1 < 0.5 ? 0.9 : 0.15); });
        ctx.fillStyle = '#3a2c30';
        ctx.fillRect(560, 400, 300, 168);
        ctx.fillStyle = '#ff9a5a';
        for (var rb = 0; rb < 7; rb++) ctx.fillRect(580 + rb * 40, 410, 10, 150);
        ctx.fillStyle = '#1a1418';
        for (var sm = 0; sm < 3; sm++) {
          ctx.globalAlpha = 0.35;
          ctx.beginPath(); ctx.ellipse(300 + sm * 40 + t * 12, 200 - sm * 50 - t * 10, 60 + sm * 20, 30 + sm * 10, 0, 0, TAU); ctx.fill();
        }
        ctx.globalAlpha = 1;
        d.gulls.forEach(function (g) {
          var x = (g.x + t * 60) % VW, y = g.y + Math.sin(t * 2 + g.ph) * 10, w = 26 * g.s, fl = Math.sin(t * 7 + g.ph) * 8;
          ctx.strokeStyle = '#2a2026'; ctx.lineWidth = 3;
          ctx.beginPath(); ctx.moveTo(x - w, y - fl); ctx.quadraticCurveTo(x - w / 2, y - 10, x, y); ctx.quadraticCurveTo(x + w / 2, y - 10, x + w, y - fl); ctx.stroke();
        });
        // the plate in front, the torch cutting a piece out of it
        var plate = function (x, y, w, h) {
          ctx.fillStyle = '#8a4a26'; ctx.fillRect(x, y, w, h);
          ctx.fillStyle = 'rgba(60,24,10,0.35)';
          for (var s = 0; s < 18; s++) ctx.fillRect(x + ((s * 137) % w), y + ((s * 61) % h), 30 + (s % 4) * 18, 5 + (s % 3) * 4);
          ctx.fillStyle = 'rgba(200,120,60,0.25)';
          for (var r2 = 0; r2 < 8; r2++) ctx.fillRect(x + ((r2 * 211) % w), y, 6, h * (0.3 + (r2 % 3) * 0.2));
          ctx.fillStyle = '#5a2a14';
          for (var rv = 0; rv < 10; rv++) { ctx.beginPath(); ctx.arc(x + 30 + rv * (w - 60) / 9, y + 24, 6, 0, TAU); ctx.fill(); }
        };
        var cutStart = 0.7, cutEnd = 2.6, fall = seg(t, 2.65, 3.3);
        var px = 360, py = 600, pw = 880, ph = 300;
        plate(px, py, pw, ph);
        var k2 = seg(t, cutStart, cutEnd);
        var cx0 = 560, cy0 = 640, cw = 480, chh = 200;
        var perim = 2 * (cw + chh), along = k2 * perim;
        var tip;
        var edge = function (s) {
          if (s < cw) return [cx0 + s, cy0];
          s -= cw; if (s < chh) return [cx0 + cw, cy0 + s];
          s -= chh; if (s < cw) return [cx0 + cw - s, cy0 + chh];
          s -= cw; return [cx0, cy0 + chh - s];
        };
        if (fall <= 0) {
          ctx.strokeStyle = '#1a0a04'; ctx.lineWidth = 6; ctx.beginPath();
          for (var e = 0; e <= along; e += 12) { var q = edge(e); if (e === 0) ctx.moveTo(q[0], q[1]); else ctx.lineTo(q[0], q[1]); }
          ctx.stroke();
          ctx.strokeStyle = '#ffb040'; ctx.lineWidth = 3; ctx.beginPath();
          for (var e2 = Math.max(0, along - 80); e2 <= along; e2 += 8) { var q2 = edge(e2); if (e2 === Math.max(0, along - 80)) ctx.moveTo(q2[0], q2[1]); else ctx.lineTo(q2[0], q2[1]); }
          ctx.stroke();
          tip = edge(along);
          if (k2 > 0 && k2 < 1) {
            additive(ctx, function () {
              dot(ctx, '#c8e8ff', tip[0], tip[1], 40, 0.9);
              dot(ctx, '#ffb060', tip[0], tip[1], 160, 0.35);
              d.spark.forEach(function (s) {
                var ph2 = (t * 2.2 + s.ph) % 1;
                dot(ctx, '#ffd23a', tip[0] + Math.cos(s.a) * s.v * ph2 * 0.4, tip[1] + Math.sin(s.a) * s.v * ph2 * 0.3 + 300 * ph2 * ph2, 6, 1 - ph2);
              });
            });
          }
        } else {
          ctx.fillStyle = '#140804'; ctx.fillRect(cx0, cy0, cw, chh);
          ctx.save();
          ctx.translate(cx0 + cw / 2, cy0 + chh / 2 + outCubic(fall) * 500);
          ctx.rotate(fall * 0.6);
          ctx.fillStyle = '#9a5a32'; ctx.fillRect(-cw / 2, -chh / 2, cw, chh);
          ctx.restore();
        }
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || "Breaker's Beach").toUpperCase();
        var s0 = seg(t, 3.0, 3.5);
        if (s0 <= 0) return;
        // stencilled on the plate where the piece came out
        var W = 760, H = 200;
        ctx.save();
        ctx.translate(800, 560);
        ctx.globalAlpha = Math.min(1, s0 * 1.6);
        ctx.fillStyle = '#2a1a12'; ctx.fillRect(-W / 2, -H / 2, W, H);
        ctx.fillStyle = 'rgba(255,200,120,0.08)';
        for (var s = 0; s < 30; s++) ctx.fillRect(-W / 2 + ((s * 97) % W), -H / 2 + ((s * 53) % H), 3, 3);
        var size = fitSize(ctx, name, 'bold #px ' + K.HEAVY, 100, W - 100, 0.12);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#ffd23a';
        K.spaced(ctx, name, 0, -8, size * 0.12);
        // the stencil's bridges across the letters
        ctx.fillStyle = '#2a1a12';
        for (var bx = -W / 2 + 40; bx < W / 2 - 40; bx += 34) ctx.fillRect(bx, -14, 5, 10);
        ctx.fillStyle = 'rgba(255,210,58,0.25)';
        for (var sp = 0; sp < 40; sp++) ctx.fillRect(-W / 2 + 40 + ((sp * 71) % (W - 80)), -H / 2 + 20 + ((sp * 37) % (H - 40)), 2, 2);
        ctx.restore();
      }
    });
  }

  // ===================================================== world-page picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var flagItem = function (colour) {
      return { parts: [
        { t: 'cyl', p: [0, 2.4, 0], s: [0.25, 5.4, 0.25], c: '#d8dce0', m: 'metal' },
        { t: 'box', p: [0, 4.3, 1.3], s: [0.12, 1.6, 2.6], c: colour }
      ] };
    };
    var cap = function (colour) { return [{ t: 'box', p: [0, 6.0, 0], s: [2.2, 0.5, 2.2], c: colour }]; };
    Thumbs.registerWorld('br_breakers', {
      camera: [[-36, 19, 64], [-6, 15, -12], 56],
      sky: { top: '#5a4a7a', horizon: '#ff9a62', sun: [-0.25, 0.14, -0.96], clouds: 0.5, tint: '#ffdcc0' },
      build: function (parts, k) {
        k.box([0, -0.5, 0], [260, 1, 220], '#8a7a5a', { st: 1 });
        k.box([0, 0.5, 20], [260, 1, 40], '#c8b088', { st: 1 });
        k.box([0, 0.3, -70], [260, 0.6, 60], '#5a7a8a', { a: 0.7 });
        // the tanker's cut end: her plating, her ribs, her decks
        var tx = 30, tz = -6;
        k.box([tx, 5, tz - 18], [40, 10, 2], '#8a2a24');
        k.box([tx, 20, tz - 18], [40, 20, 2], '#2a2a2c');
        k.box([tx, 5, tz + 18], [40, 10, 2], '#8a2a24');
        k.box([tx, 20, tz + 18], [40, 20, 2], '#2a2a2c');
        k.box([tx, 1.5, tz], [40, 3, 34], '#5a4a3a');
        for (var r = 0; r < 5; r++) {
          var rx = tx - 16 + r * 8;
          k.box([rx, 15, tz - 15.5], [1.4, 25, 3], '#a85a2a');
          k.box([rx, 15, tz + 15.5], [1.4, 25, 3], '#a85a2a');
          k.box([rx, 27.3, tz], [1.4, 1.4, 31], '#a85a2a');
        }
        k.box([tx, 30, tz - 14], [40, 1, 8], '#6a6a62');
        k.box([tx, 30, tz + 14], [40, 1, 8], '#6a6a62');
        k.box([tx - 20, 13.5, tz], [2, 1, 34], '#6a6a62');
        // blue's freighter, her bow stepping in to her stem, the flag on her forecastle
        var fx = -14, fz = -30;
        k.box([fx, 4, fz], [26, 8, 50], '#7a3e1e');
        k.box([fx, 15, fz], [26, 14, 50], '#1a4a8a');
        k.box([fx, 22.25, fz], [26, 0.5, 50], '#6a6a62', { st: 1 });
        var steps = [[29, 4, 22], [33, 4, 18], [36, 3, 12], [38.5, 2.5, 7], [40.5, 2, 3.5]];
        steps.forEach(function (s2) {
          k.box([fx, 4, fz + s2[0] - s2[1] / 2], [s2[2], 8, s2[1]], '#7a3e1e');
          k.box([fx, 15, fz + s2[0] - s2[1] / 2], [s2[2], 14, s2[1]], '#1a4a8a');
          k.box([fx, 22.25, fz + s2[0] - s2[1] / 2], [s2[2], 0.5, s2[1]], '#6a6a62', { st: 1 });
          k.box([fx, 8.3, fz + s2[0] - s2[1] / 2], [s2[2] + 0.2, 0.6, s2[1] + 0.2], '#e8e4dc');
        });
        k.box([fx, 8.3, fz], [26.2, 0.6, 50.2], '#e8e4dc');
        k.box([fx - 13.2, 17, fz + 20], [0.4, 6, 0.6], '#1a1a1c');
        for (var rl = 0; rl < 9; rl++) k.box([fx - 12.8, 23.4, fz - 22 + rl * 6], [0.25, 1.6, 0.25], '#5a5f66');
        k.box([fx - 12.8, 24.2, fz], [0.2, 0.2, 50], '#d8c060');
        k.box([fx, 23.5, fz + 10], [8, 2, 8], '#5a5f66');
        k.box([fx, 25.2, fz + 10], [5, 1.4, 5], '#0d69ac', { m: 'neon' });
        k.shape('cyl', [fx, 28, fz + 10], [0.25, 5.4, 0.25], '#d8dce0', { m: 'metal' });
        k.box([fx, 29.4, fz + 11.3], [0.12, 1.6, 2.6], '#0d69ac');
        k.shape('cyl', [fx + 8, 34, fz - 6], [0.9, 24, 0.9], '#e8e4dc');
        // the gangway down from her stem to the yard
        for (var gw = 0; gw < 9; gw++) k.box([fx, 22 - gw * 2.2, fz + 40 + gw * 3.4], [5, 0.5, 3.2], '#5a5f66', { st: 1 });
        k.shape('sph', [20, 40, -200], [120, 120, 20], '#ff8a3a', { m: 'neon' });
        for (var g = 0; g < 5; g++) k.box([-10 + g * 12, 32 + (g % 2) * 4, -20], [3, 0.2, 0.8], '#f4f4f0');
        // plate stacks, a crane's tower
        for (var p = 0; p < 4; p++) k.box([4 + p * 1.5, 1.5 + p, 20 + p], [10, 1, 14], ['#a85a2a', '#7a3e1e', '#5a5f66'][p % 3], { st: 1 });
        k.box([-50, 20, -30], [4, 40, 4], '#e8b83a');
        k.box([-40, 40, -30], [30, 2, 2], '#e8b83a');
        // sparks from a torch at the cut
        for (var s = 0; s < 14; s++) k.shape('sph', [tx - 20 + Math.cos(s) * 2, 6 + Math.sin(s * 2) * 2 - s * 0.2, tz + 6 + Math.sin(s) * 2], [0.4, 0.4, 0.4], '#ffd23a', { m: 'neon' });
        // red's runner coming down the gangway with blue's flag, blue's defender on the forecastle firing
        k.player(fx, fz + 50, 0.0, { anim: 'run', time: 0.3, y: 15.6, holding: flagItem('#0d69ac'), wear: cap('#c4281c') });
        k.player(fx - 5, fz + 18, 2.6, { anim: 'run', time: 0.7, y: 22.5, wear: cap('#0d69ac') });
        k.tracer([fx - 4.6, 26.6, fz + 19.2], [fx - 0.4, 19.5, fz + 49.2]);
      }
    });
  }
})(window);
