/* The Clay Legion -- the decals, sounds, moving scenery, arrival scene and
   world-page picture of the Blackout Relay's terracotta-army map
   (app/game/maps/relay/claylegion.py).

   The rig kinds:
     claylegion_watcher    one soldier in the front file whose head turns,
                           grinding, to follow whoever carries a flag, his
                           eyes lit (easter egg)
     claylegion_phone      a soldier with a smartphone in his hand, its
                           screen lit, a selfie now and then (easter egg)
     claylegion_archer     a kneeling archer whose bowstring twangs for a
                           capture (easter egg)
     claylegion_shafts     the morning coming through the skylights in
                           shafts, dust turning in them
     claylegion_crane      the gantry crane running the length of the hall
                           with a soldier slung under its hook
     claylegion_diggers    archaeologists brushing and sieving in a trench
     claylegion_guide      a tour guide with her little flag along the
                           railing, her group behind her, cameras flashing
     claylegion_lanterns   red lanterns, singly or strung, swaying
     claylegion_swallows   swallows in the roof trusses
     claylegion_mist       the morning mist lying on the loess outside
     claylegion_dragon     a dragon kite over the burial mound
     claylegion_drips      water dripping in the tomb drain
     claylegion_drone      the survey drone over the pits, scanning
     claylegion_gong       the lab's bronze gong, struck for a capture
     claylegion_screens    the lab's monitors turning their scans
     claylegion_restorer   a restorer gluing a head back on in the workshop
     claylegion_fan        the big slow fans hung from the roof
     claylegion_banner     long red banners hung from the trusses
     claylegion_crows      crows over the mound
     claylegion_persimmons ripe persimmons dropping in the orchard */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var RED = '#c4281c', BLUE = '#0d69ac';
  var CLAY = ['#b8643a', '#c97a4a', '#a45a34', '#b8704a'];

  // ================================================================ decals
  var T = global.Textures;
  if (T && T.registerPainter) {
    T.registerPainter('claylegion_window', function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, '#f8e8c8'); g.addColorStop(1, '#e8b880');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#4a4e54'; ctx.lineWidth = 6; ctx.strokeRect(3, 3, 122, 122);
      ctx.lineWidth = 4;
      for (var x = 32; x < 128; x += 32) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, 128); ctx.stroke(); }
      ctx.beginPath(); ctx.moveTo(0, 64); ctx.lineTo(128, 64); ctx.stroke();
    });
    T.registerPainter('claylegion_banner', function (ctx) {
      ctx.fillStyle = '#c43a2a'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#e8c050'; ctx.lineWidth = 6; ctx.strokeRect(6, 6, 116, 116);
      ctx.lineWidth = 5; ctx.lineCap = 'square';
      // three made-up seal glyphs down the strip
      for (var k = 0; k < 3; k++) {
        var y = 22 + k * 38;
        ctx.beginPath();
        ctx.moveTo(40, y); ctx.lineTo(88, y);
        ctx.moveTo(64, y); ctx.lineTo(64, y + 26);
        ctx.moveTo(44, y + 12); ctx.lineTo(84, y + 12);
        ctx.moveTo(48, y + 26); ctx.lineTo(80, y + 26);
        if (k % 2) { ctx.moveTo(44, y + 4); ctx.lineTo(44, y + 22); } else { ctx.moveTo(84, y + 4); ctx.lineTo(84, y + 22); }
        ctx.stroke();
      }
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    GA.register('br_claylegion_twang', function (vol) {
      this.tone({ type: 'triangle', freq: 180, freqEnd: 150, dur: 0.6, gain: 0.08 * vol });
      this.tone({ type: 'sine', freq: 360, freqEnd: 300, dur: 0.4, gain: 0.04 * vol });
    });
    GA.register('br_claylegion_gong', function (vol) {
      this.tone({ type: 'sine', freq: 110, dur: 3.6, gain: 0.12 * vol });
      this.tone({ type: 'sine', freq: 167, dur: 2.8, gain: 0.06 * vol });
      this.tone({ type: 'sine', freq: 263, freqEnd: 255, dur: 2.2, gain: 0.04 * vol });
      this.noise({ filter: 'bandpass', freq: 900, dur: 0.4, gain: 0.05 * vol });
    });
    GA.register('br_claylegion_grind', function (vol) {
      this.noise({ filter: 'lowpass', freq: 300, freqEnd: 160, dur: 1.2, gain: 0.07 * vol });
      this.tone({ type: 'sawtooth', freq: 48, freqEnd: 40, dur: 1.2, gain: 0.03 * vol });
    });
    GA.register('br_claylegion_hum', function (vol) {
      this.tone({ type: 'sawtooth', freq: 70, dur: 1.4, gain: 0.025 * vol });
      this.noise({ filter: 'lowpass', freq: 400, dur: 1.4, gain: 0.02 * vol });
    });
    GA.register('br_claylegion_whistle', function (vol) {
      this.tone({ type: 'sine', freq: 2100, freqEnd: 2300, dur: 0.25, gain: 0.04 * vol });
      this.later(300, function () { this.tone({ type: 'sine', freq: 2100, freqEnd: 2300, dur: 0.35, gain: 0.04 * vol }); });
    });
    GA.register('br_claylegion_brush', function (vol) {
      this.noise({ filter: 'highpass', freq: 3000, dur: 0.25, gain: 0.02 * vol });
    });
    GA.register('br_claylegion_shutter', function (vol) {
      this.noise({ filter: 'highpass', freq: 4500, dur: 0.03, gain: 0.05 * vol });
      this.later(60, function () { this.noise({ filter: 'highpass', freq: 4000, dur: 0.03, gain: 0.04 * vol }); });
    });
    GA.register('br_claylegion_buzz', function (vol) {
      this.tone({ type: 'sawtooth', freq: 320, freqEnd: 340, dur: 0.8, gain: 0.015 * vol });
      this.tone({ type: 'square', freq: 640, freqEnd: 680, dur: 0.8, gain: 0.006 * vol });
    });
    GA.register('br_claylegion_lights', function (vol) {
      this.noise({ filter: 'lowpass', freq: 600, dur: 0.12, gain: 0.08 * vol });
      this.tone({ type: 'square', freq: 120, dur: 0.06, gain: 0.03 * vol });
    });
    GA.register('br_claylegion_stamp', function (vol) {
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 120, dur: 0.35, gain: 0.14 * vol });
      this.tone({ type: 'sine', freq: 90, freqEnd: 50, dur: 0.3, gain: 0.1 * vol });
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var child = Rigs.child, point = Rigs.point, hash = Rigs.hash, approach = Rigs.approach;
    var dist = function (a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); };
    var near = function (ctx, p, r) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return v && dist(v.eye, p) < r;
    };
    var carrier = function (ctx, from, range) {
      var spots = ctx.flagSpots ? ctx.flagSpots() : [];
      var best = null, bd = range;
      for (var i = 0; i < spots.length; i++) {
        var s = spots[i];
        if (s.state !== 'carried' || !s.pos) continue;
        var d = dist(s.pos, from);
        if (d < bd) { bd = d; best = s.pos; }
      }
      return best;
    };
    /* The hall's people -- the archaeologists in the trenches, the tour
       guide and her group, the restorer -- are the shared mannequins
       (static/js/game/mannequin.js, through RelayFolk in
       blackout_relay_rigs.js); the soldiers are clay and stay clay. */
    var folk = function () { return global.Mannequin && global.RelayFolk ? global.RelayFolk : null; };
    var person = function (pen, f, o) { var F = folk(); return F ? F.person(pen, f, o) : null; };
    var smooth = function (x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };
    var turnTo = function (a, b, k) {
      var d = b - a;
      while (d > Math.PI) d -= TAU;
      while (d < -Math.PI) d += TAU;
      return a + d * k;
    };
    var clayHead = function (pen, f, c, glow) {
      pen.part(f, 'box', [0, 0, 0], [1.1, 1.1, 1.1], c);
      pen.part(f, 'box', [0.2, 0.75, -0.1], [0.5, 0.45, 0.5], c);
      pen.part(f, 'box', [0, -0.05, 0.56], [0.7, 0.12, 0.04], glow ? '#ff3a1a' : '#7a3a20', glow ? { m: 'neon' } : null);
    };

    // ------------------------------------------- the watcher (egg)
    Rigs.register('claylegion_watcher', function (spec, ctx) {
      var me = { radius: 160, at: spec.p, kind: 'claylegion_watcher', yaw: spec.yaw || 0, lit: 0, ground: -10, was: false };
      me.update = function (dt, t) {
        var target = carrier(ctx, spec.p, 160);
        var want = target ? Math.atan2(target[0] - spec.p[0], target[2] - spec.p[2]) : (spec.yaw || 0);
        var before = me.yaw;
        me.yaw = Rigs.approachAngle(me.yaw, want, 0.5, dt);
        me.lit = approach(me.lit, target ? 1 : 0, 1.5, dt);
        if (target && !me.was && t - me.ground > 6 && near(ctx, spec.p, 70) && ctx.sound) { me.ground = t; ctx.sound('br_claylegion_grind', spec.p, 1.2); }
        me.was = !!target;
        void before;
      };
      me.draw = function (pen, t) {
        clayHead(pen, Rigs.frame(spec.p, me.yaw, 1), CLAY[1], me.lit > 0.5);
        if (me.lit > 0.05) pen.part(Rigs.frame(spec.p, me.yaw, 1), 'sph', [0, -0.05, 0.62], [0.9, 0.3, 0.2], '#ff5a2a', { m: 'neon', a: me.lit * 0.6 });
      };
      return me;
    });

    Rigs.register('claylegion_phone', function (spec, ctx) {
      var me = { radius: 60, at: spec.p, kind: 'claylegion_phone', flash: -10 };
      me.update = function (dt, t) {
        if ((t % 23) < dt * 1.5) me.flash = t;
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        var arm = child(f, [0.9, 0, 0.4], -1.3, 0, 0.2);
        pen.part(arm, 'box', [0, -0.8, 0], [0.5, 1.6, 0.5], CLAY[0]);
        var ph = child(arm, [0, -1.7, 0.1], 1.1, 0, 0);
        pen.part(ph, 'box', [0, 0, 0], [0.5, 0.9, 0.08], '#1a1a1e');
        pen.part(ph, 'box', [0, 0, -0.05], [0.42, 0.8, 0.02], Math.sin(t * 3) > 0 ? '#5ad8ff' : '#8ae0ff', { m: 'neon' });
        if (t - me.flash < 0.12) pen.part(ph, 'sph', [0, 0.3, 0.1], [1.4, 1.4, 1.4], '#ffffff', { m: 'neon', a: 0.8 });
      };
      return me;
    });

    Rigs.register('claylegion_archer', function (spec, ctx) {
      var me = { radius: 60, at: spec.p, kind: 'claylegion_archer', twang: -10 };
      me.event = function (kind) {
        if (kind === 'flag_capture') {
          me.twang = Rigs.clock();
          if (ctx.sound) ctx.sound('br_claylegion_twang', spec.p, 1.6);
        }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        clayHead(pen, f, CLAY[2], false);
        // the bow held upright before him, its string humming
        var bow = child(f, [0.9, -1.4, 0.8], 0, 0, 0);
        pen.part(bow, 'box', [0, 0, 0], [0.2, 3.8, 0.2], '#5a3a1a');
        pen.part(bow, 'box', [0, 1.8, 0.25], [0.2, 0.3, 0.5], '#5a3a1a');
        pen.part(bow, 'box', [0, -1.8, 0.25], [0.2, 0.3, 0.5], '#5a3a1a');
        var age = t - me.twang;
        var buzz = age < 2.5 ? Math.sin(age * 90) * 0.25 * (1 - age / 2.5) : 0;
        pen.part(bow, 'box', [0, 0, 0.5 + buzz], [0.05, 3.6, 0.05], '#e8e0d0');
      };
      return me;
    });

    // ------------------------------------------- light, crane, people
    Rigs.register('claylegion_shafts', function (spec) {
      var n = spec.n || 8, HX = spec.hx || 200, HZ = spec.hz || 60;
      var me = { radius: 1e5, at: spec.p, kind: 'claylegion_shafts' };
      var list = [];
      for (var i = 0; i < n; i++) list.push({ x: -HX + (2 * HX) * (i + 0.5) / n + (hash(i) - 0.5) * 20, z: (hash(i * 3.1) - 0.5) * HZ, w: 6 + hash(i * 1.7) * 6 });
      me.draw = function (pen, t) {
        for (var i = 0; i < list.length; i++) {
          var s = list[i];
          var top = [spec.p[0] + s.x, spec.p[1], spec.p[2] + s.z];
          var foot = [top[0] - 22, 0, top[2] + 10];
          var a = 0.08 + 0.03 * Math.sin(t * 0.3 + i);
          pen.rod(top, foot, s.w, '#ffe6b0', { a: a, m: 'neon' }, 'box');
          if (!pen.near) continue;
          for (var k = 0; k < 10; k++) {
            var u = (hash(k + i * 11) + t * 0.01 * (1 + hash(k))) % 1;
            var p = [top[0] + (foot[0] - top[0]) * u + Math.sin(t * 0.7 + k) * 1.4, top[1] + (foot[1] - top[1]) * u,
                     top[2] + (foot[2] - top[2]) * u + Math.cos(t * 0.6 + k) * 1.4];
            pen.part(Rigs.frame(p, 0, 1), 'sph', [0, 0, 0], [0.25, 0.25, 0.25], '#fff2c8', { m: 'neon', a: 0.7 });
          }
        }
      };
      return me;
    });

    Rigs.register('claylegion_crane', function (spec, ctx) {
      var x0 = spec.x0, x1 = spec.x1, HZ = spec.hz || 118;
      var me = { radius: 1e5, at: spec.p, kind: 'claylegion_crane', heard: -10 };
      function where(t) {
        var k = (t / 160) % 1, u = k < 0.5 ? k * 2 : 2 - k * 2;
        u = u * u * (3 - 2 * u);
        var z = Math.sin(t * 0.05) * HZ * 0.6;
        var drop = 4 + (Math.sin(t * 0.09) * 0.5 + 0.5) * 8;
        return { x: x0 + (x1 - x0) * u, z: z, drop: drop };
      }
      me.update = function (dt, t) {
        var w = where(t);
        var at = [w.x, spec.p[1], spec.p[2] + w.z];
        if (t - me.heard > 3 && near(ctx, at, 60) && ctx.sound) { me.heard = t; ctx.sound('br_claylegion_hum', at, 1.0); }
      };
      me.draw = function (pen, t) {
        var w = where(t);
        var f = Rigs.frame([w.x, spec.p[1], spec.p[2]], 0, 1);
        pen.part(f, 'box', [0, 1.0, 0], [3.0, 2.0, HZ * 2], '#e8b820');
        pen.part(f, 'box', [0, 1.0, 0], [3.1, 0.4, HZ * 2 + 0.1], '#1a1a1a');
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [0, 0.4, s * HZ], [4.4, 1.6, 2.4], '#d8a810');
        var tr = child(f, [0, -0.4, w.z], 0, 0, 0);
        pen.part(tr, 'box', [0, 0, 0], [4.0, 1.4, 4.0], '#4a4a4a');
        pen.part(tr, 'box', [0, -w.drop / 2 - 0.7, 0], [0.12, w.drop, 0.12], '#2a2a2a');
        var hook = child(tr, [0, -w.drop - 1.2, 0], Math.sin(t * 0.8) * 0.05, 0, Math.sin(t * 0.6) * 0.05);
        pen.part(hook, 'box', [0, 0, 0], [0.8, 0.8, 0.8], '#3a3a3a');
        pen.rod(point(hook, [0, 0, 0]), point(hook, [-1.6, -2, 0]), 0.1, '#e8e0c0');
        pen.rod(point(hook, [0, 0, 0]), point(hook, [1.6, -2, 0]), 0.1, '#e8e0c0');
        pen.part(hook, 'box', [0, -3.2, 0], [1.8, 3.2, 1.5], CLAY[1]);
        pen.part(hook, 'box', [0, -5.4, 0], [2.0, 1.4, 1.4], CLAY[0]);
        var blink = Math.sin(t * 6) > 0.3;
        pen.part(f, 'sph', [0, 2.2, 0], [0.8, 0.8, 0.8], blink ? '#ffb020' : '#5a3a10', blink ? { m: 'neon' } : null);
      };
      return me;
    });

    Rigs.register('claylegion_diggers', function (spec, ctx) {
      var n = spec.n || 2;
      var me = { radius: 60, at: spec.p, kind: 'claylegion_diggers', heard: -10 };
      me.update = function (dt, t) {
        if (t - me.heard > 2.2 && near(ctx, spec.p, 25) && ctx.sound) { me.heard = t; ctx.sound('br_claylegion_brush', spec.p, 1.0); }
      };
      /* Knelt in the trench: the brushers bent right over the floor,
         working at it with a trowel, now and then up on their knees to look;
         the last of three shaking a sieve, the dust falling through.  Hats
         against the skylights' sun; a bucket each. */
      var HATS = [['bucket', '#f2f2f2'], ['hardhat', '#e8b820'], ['akubra', '#c8a860']];
      me.draw = function (pen, t) {
        var F = folk(), M = global.Mannequin;
        for (var i = 0; i < n; i++) {
          var at = [spec.p[0] + (i - (n - 1) / 2) * 4.2, spec.p[1], spec.p[2] + (i % 2 ? 2.0 : -2.0)];
          var f = Rigs.frame(at, i * 2.1, 1);
          var sieve = i === n - 1 && n > 2;
          pen.part(f, 'cyl', [1.6, 0.6, 1.0], [1.0, 1.2, 1.0], '#2a6ad8');
          if (!F) continue;
          var hat = HATS[i % 3];
          var o = M.merge(M.idle(t, i * 3 + spec.p[0] * 0.1), { hat: hat[0], hatColour: hat[1], t: t });
          if (sieve) {
            var sh = Math.sin(t * 14) * 0.3;
            o = F.kneel(M.merge(o, { lean: 0.25 }));
            var rim = [sh, 2.4, 1.5];
            o.aimL = F.trunk([rim[0] + 1.05, rim[1], rim[2]], o);
            o.aimR = F.trunk([rim[0] - 1.05, rim[1], rim[2]], o);
            person(pen, f, o);
            pen.part(f, 'cyl', rim, [2.2, 0.35, 2.2], '#8a6a42');
            if (pen.near) pen.part(f, 'cyl', [rim[0], rim[1] + 0.05, rim[2]], [1.9, 0.3, 1.9], '#5a4a32', { a: 0.6 });
            if (Math.sin(t * 3) > 0) pen.part(Rigs.frame(Rigs.point(f, [sh, 1.2, 1.5]), 0, 1), 'sph', [0, 0, 0], [1.6, 0.6, 1.6], '#d8b880', { a: 0.4 });
          } else {
            var look = smooth(Math.sin(t * 0.19 + i * 2.3) * 3 - 2.2);
            o = F.kneel(M.merge(o, { lean: 1.05 - look * 0.75, nod: -0.25 + look * 0.45, hold: F.PROPS.trowel }));
            var work = Math.sin(t * 7 + i) * 0.3 * (1 - look);
            o.aimR = F.trunk([-0.45 + work, 0.25 + look * 1.6, 2.0 - look * 0.6], o);
            o.aimL = F.trunk([0.85, 0.25 + look * 1.1, 1.6 - look * 0.4], o);
            o.tip = -0.3;
            person(pen, f, o);
          }
        }
      };
      return me;
    });

    /* A tour along the visitors' walk: the guide out in front in her red
       cap with her yellow flag held up, the group behind her in a loose
       knot -- sun hats and caps, backpacks, cameras.  They stroll from one
       end of the walk to the other and stop there to look down at the
       legion (cameras up, flashes going) while she talks; then she walks
       round the wall side of them to the front again and leads them back. */
    var TOURISTS = [
      { at: [-3.9, 1.7], hat: 'sunhat', c: '#e8d49a', kit: ['sunnies'], act: 'photo' },
      { at: [-3.4, -1.8], hat: 'cap', c: '#2a6ad8', kit: ['backpack'], act: 'look' },
      { at: [-0.3, 0.2], hat: 'bucket', c: '#f2f0e8', kit: [], act: 'photo' },
      { at: [2.9, 1.9], hat: 'visor', c: '#f2f2ee', kit: [{ k: 'backpack', c: '#c84a3a' }], act: 'point' },
      { at: [3.3, -1.6], hat: 'sunhat', c: '#d8c0e8', kit: ['sunnies'], act: 'photo' },
      { at: [-6.8, 0.3], hat: 'cap', c: '#2ab84a', kit: [], act: 'look' }
    ];
    Rigs.register('claylegion_guide', function (spec, ctx) {
      var xa = spec.x0, xb = spec.x1, n = Math.min(spec.n || 5, TOURISTS.length);
      var zc = spec.p[2], wall = zc > 0 ? 1 : -1;       // the wall side, away from the pit
      var dir0 = xb > xa ? 1 : -1;
      var A = xa + dir0 * 8, L = Math.abs(xb - xa) - 16;
      var SPEED = 3.0, W = L / SPEED, P = 14, PERIOD = 2 * (W + P);
      var me = { radius: Math.abs(xb - xa) / 2 + 40, at: [(xa + xb) / 2, spec.p[1], zc], kind: 'claylegion_guide',
                 blew: -10, yaws: [] };
      /* Where the tour is at t: the middle of the group, which way it is
         going, how far it has walked (for the stride), and whether (and
         how long) it has been stopped. */
      function where(t) {
        var laps = Math.floor(t / PERIOD), k = t - laps * PERIOD;
        var walked = laps * 2 * L, out;
        if (k < W) out = { x: A + dir0 * SPEED * k, dir: dir0, stop: -1, walked: walked + SPEED * k };
        else if (k < W + P) out = { x: A + dir0 * L, dir: dir0, stop: k - W, walked: walked + L };
        else if (k < 2 * W + P) out = { x: A + dir0 * (L - SPEED * (k - W - P)), dir: -dir0, stop: -1, walked: walked + L + SPEED * (k - W - P) };
        else out = { x: A, dir: -dir0, stop: k - 2 * W - P, walked: walked + 2 * L };
        return out;
      }
      me.update = function (dt, t) {
        var g = where(t);
        var at = [g.x, spec.p[1], zc];
        if (t - me.blew > 14 && near(ctx, at, 50) && ctx.sound) { me.blew = t; ctx.sound('br_claylegion_whistle', at, 0.8); }
      };
      me.draw = function (pen, t) {
        var F = folk(), M = global.Mannequin;
        if (!F) return;
        var g = where(t);
        var going = g.dir > 0 ? Math.PI / 2 : -Math.PI / 2;
        var pit = wall > 0 ? Math.PI : 0;
        var stopped = g.stop >= 0;
        // ---- the group
        for (var i = 0; i < n; i++) {
          var tr = TOURISTS[i];
          var at = [g.x + tr.at[0], spec.p[1], zc + tr.at[1] * wall];
          if (pen.away(at) > 220) continue;
          // stopped: turn to the pit a second after arriving, and back to the
          // way they are going in the last two seconds
          var face = going, look = 0;
          if (stopped) {
            var turnIn = smooth((g.stop - 0.8 - i * 0.15) / 1.0), turnOut = smooth((g.stop - (P - 2.2)) / 1.4);
            face = turnTo(turnTo(going, pit, turnIn), -going, turnOut);
            look = turnIn * (1 - turnOut);
          }
          var o;
          if (!stopped) {
            o = M.merge(M.walk(g.walked / 3.8 * TAU + i * 0.4, 0.5), { turn: Math.sin(t * 0.4 + i * 1.7) * 0.35 });
          } else {
            o = M.idle(t, i + 2);
          }
          o = M.merge(o, { hat: tr.hat, hatColour: tr.c, kit: tr.kit, t: t });
          if (tr.act === 'photo') {
            o.hold = 'camera';
            if (look > 0.5) {
              var up = smooth(Math.sin(t * 0.5 + i * 2.0) * 2.5 + 1.2);
              o.aimR = [-0.2 - (1 - up) * 1.15, 2.72 - (1 - up) * 2.3, 1.4 - (1 - up) * 0.5];
              if (up > 0.5) o.aimL = [0.2, 2.72, 1.4];
              o.nod = up > 0.5 ? 0.25 : 0.4;
            }
          } else if (tr.act === 'point' && look > 0.5) {
            var pt = Math.sin(t * 0.45 + i);
            if (pt > 0) o.aimL = [1.5, 1.6 + pt * 0.6, 2.2];
            o.nod = 0.35;
            o.turn = Math.sin(t * 0.3 + i) * 0.5;
          } else if (look > 0.5) {
            o.nod = 0.35;
            o.turn = Math.sin(t * 0.25 + i * 3.1) * 0.6;
          }
          var fr = person(pen, Rigs.frame(at, face, 1), o);
          if (fr && tr.act === 'photo' && look > 0.5 && Math.sin(t * 1.7 + i * 2.9) > 0.985) {
            pen.part(Rigs.frame(point(fr.hand.r, [0.3, 0.1, 0.8]), 0, 1), 'sph', [0, 0, 0], [1.2, 1.2, 1.2], '#ffffff', { m: 'neon', a: 0.9 });
          }
        }
        // ---- the guide: out in front walking; stopped, she talks to them
        // with her back to the rail, then walks round them on the wall
        // side to the new front
        var gx, gz = zc, gyaw = going, walking = !stopped, gw = g.walked;
        if (!stopped) {
          gx = g.x + g.dir * 6.5;
        } else {
          var u = smooth((g.stop - (P - 6.5)) / 4.5);
          var from = g.x + g.dir * 6.5, to = g.x - g.dir * 6.5;
          gx = from + (to - from) * u;
          gz = zc + wall * 4.4 * Math.sin(u * Math.PI);
          walking = u > 0.01 && u < 0.99;
          gw = g.walked + u * 15;
          var toGroup = Math.atan2(g.x - gx, zc - gz);
          var u2 = Math.min(1, u + 0.03);
          var x2 = from + (to - from) * u2, z2 = zc + wall * 4.4 * Math.sin(u2 * Math.PI);
          gyaw = walking ? Math.atan2(x2 - gx, z2 - gz) : (u < 0.5 ? toGroup : -going);
        }
        var go = walking ? M.walk(gw / 3.8 * TAU, 0.5) : M.merge(M.idle(t, 1), M.talk(t, 1, -1));
        go = M.merge(go, { hat: 'cap', hatColour: '#c43a2a', kit: [{ k: 'lanyard', c: '#c43a2a' }], holdL: 'flag',
                           holdColourL: '#ffd23a', la: -2.55, lx: 0.22, t: t, seed: 4 });
        person(pen, Rigs.frame([gx, spec.p[1], gz], gyaw, 1), go);
      };
      return me;
    });

    Rigs.register('claylegion_lanterns', function (spec) {
      var pts = spec.points || [spec.p];
      var a0 = pts[0], a1 = pts[pts.length - 1];
      var me = { radius: dist(a0, a1) / 2 + 30, at: [(a0[0] + a1[0]) / 2, a0[1], (a0[2] + a1[2]) / 2], kind: 'claylegion_lanterns' };
      var lantern = function (pen, p, t, k) {
        var f = child(Rigs.frame(p, 0, 1), [0, 0, 0], Math.sin(t * 1.3 + k) * 0.12, 0, Math.sin(t * 1.1 + k * 2) * 0.1);
        pen.part(f, 'box', [0, -0.6, 0], [0.08, 1.2, 0.08], '#2a2a2a');
        pen.part(f, 'sph', [0, -2.4, 0], [2.0, 2.4, 2.0], '#d83a2a', { m: 'neon', a: 0.92 });
        pen.part(f, 'cyl', [0, -1.2, 0], [1.0, 0.3, 1.0], '#e8c050');
        pen.part(f, 'cyl', [0, -3.6, 0], [1.0, 0.3, 1.0], '#e8c050');
        pen.part(f, 'box', [0, -4.4, 0], [0.12, 1.2, 0.12], '#e8c050');
      };
      me.draw = function (pen, t) {
        if (spec.string) {
          for (var s = 1; s < pts.length; s++) {
            var a = pts[s - 1], b = pts[s];
            var prev = a;
            for (var i = 1; i <= 4; i++) {
              var u = i / 4;
              var p = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - Math.sin(u * Math.PI) * 2, a[2] + (b[2] - a[2]) * u];
              pen.rod(prev, p, 0.06, '#3a3a3a');
              if (i < 4) lantern(pen, p, t, s * 4 + i);
              prev = p;
            }
          }
        } else {
          for (var k = 0; k < pts.length; k++) lantern(pen, pts[k], t, k);
        }
      };
      return me;
    });

    Rigs.register('claylegion_swallows', function (spec) {
      var n = spec.n || 6, R = spec.r || 100;
      var me = { radius: R + 60, at: spec.p, kind: 'claylegion_swallows' };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var a = t * (0.4 + hash(i) * 0.3) + i * 1.9;
          var p = [spec.p[0] + Math.sin(a) * R * (0.4 + 0.6 * hash(i * 2.1)), spec.p[1] + Math.sin(a * 1.7 + i) * 6,
                   spec.p[2] + Math.cos(a * 0.8) * 60];
          var f = Rigs.frame(p, Math.atan2(Math.cos(a), -Math.sin(a * 0.8) * 0.5), 1);
          var flap = Math.sin(t * 15 + i) * 0.5;
          pen.part(f, 'box', [0, 0, 0], [0.4, 0.35, 1.2], '#1a1a3a');
          pen.part(child(f, [0.15, 0.1, 0], 0, 0, flap - 0.3), 'box', [0.9, 0, -0.2], [1.8, 0.05, 0.5], '#1a1a3a', { ry: -0.4 });
          pen.part(child(f, [-0.15, 0.1, 0], 0, 0, -flap + 0.3), 'box', [-0.9, 0, -0.2], [1.8, 0.05, 0.5], '#1a1a3a', { ry: 0.4 });
        }
      };
      return me;
    });

    Rigs.register('claylegion_mist', function (spec) {
      var n = spec.n || 10, R = spec.r || 200;
      var me = { radius: R + 100, at: spec.p, kind: 'claylegion_mist' };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var x = spec.p[0] + (((hash(i) * 2 - 1) * R + t * 1.5) % (2 * R) + 2 * R) % (2 * R) - R;
          var p = [x, spec.p[1] + hash(i * 1.3) * 2, spec.p[2] + (hash(i * 2.7) - 0.5) * 50];
          pen.part(Rigs.frame(p, 0, 1), 'sph', [0, 0, 0], [26 + hash(i) * 20, 5, 18 + hash(i * 3) * 12], '#f2ece4', { a: 0.12 });
        }
      };
      return me;
    });

    Rigs.register('claylegion_dragon', function (spec) {
      var R = spec.r || 40;
      var me = { radius: 1e5, at: spec.p, kind: 'claylegion_dragon' };
      me.draw = function (pen, t) {
        var head = [spec.p[0] + Math.sin(t * 0.17) * R, spec.p[1] + 70 + Math.sin(t * 0.4) * 8, spec.p[2] + 30 + Math.cos(t * 0.13) * R * 0.6];
        pen.rod(spec.p, head, 0.08, '#f2f2f2');
        var prev = head;
        for (var i = 0; i < 16; i++) {
          var p = [head[0] - i * 2.6 + Math.sin(t * 2 - i * 0.6) * 1.4, head[1] - i * 0.9 + Math.sin(t * 2.4 - i * 0.7) * 1.8,
                   head[2] + Math.cos(t * 1.7 - i * 0.5) * 1.2];
          var c = i === 0 ? '#e8c050' : (i % 2 ? '#c43a2a' : '#e8c050');
          pen.part(Rigs.frame(p, Math.PI / 2, 1), 'cyl', [0, 0, 0], [3.0 - i * 0.12, 1.4, 3.0 - i * 0.12], c, { rz: Math.PI / 2 });
          if (i % 3 === 1) pen.part(Rigs.frame(p, 0, 1), 'box', [0, -1.8, 0], [0.12, 2.4, 0.6], '#2a8a4a');
          prev = p;
        }
        var hf = Rigs.frame(head, Math.PI / 2, 1);
        pen.part(hf, 'box', [0, 0.4, 1.6], [2.4, 1.8, 2.4], '#c43a2a');
        pen.part(hf, 'box', [-0.8, 1.6, 1.2], [0.3, 1.2, 0.3], '#e8c050');
        pen.part(hf, 'box', [0.8, 1.6, 1.2], [0.3, 1.2, 0.3], '#e8c050');
        void prev;
      };
      return me;
    });

    Rigs.register('claylegion_drips', function (spec) {
      var x0 = spec.x0, x1 = spec.x1;
      var me = { radius: Math.abs(x1 - x0) / 2 + 20, at: [(x0 + x1) / 2, spec.p[1], spec.p[2]], kind: 'claylegion_drips' };
      me.draw = function (pen, t) {
        for (var i = 0; i < 12; i++) {
          var x = x0 + (x1 - x0) * hash(i * 2.7 + 1);
          var ph = ((t + hash(i) * 5) % 1.8) / 1.8;
          pen.part(Rigs.frame([x, spec.p[1] - ph * ph * 7.6, spec.p[2] + (hash(i * 1.7) - 0.5) * 6], 0, 1), 'sph', [0, 0, 0], [0.22, 0.4, 0.22], '#bfe4f4', { a: 0.8 });
        }
      };
      return me;
    });

    Rigs.register('claylegion_drone', function (spec, ctx) {
      var R = spec.r || 140;
      var me = { radius: 1e5, at: spec.p, kind: 'claylegion_drone', heard: -10 };
      function where(t) { return [spec.p[0] + Math.sin(t * 0.07) * R, spec.p[1] + Math.sin(t * 0.3) * 2, spec.p[2] + Math.sin(t * 0.11) * 60]; }
      me.update = function (dt, t) {
        var at = where(t);
        if (t - me.heard > 1.2 && near(ctx, at, 30) && ctx.sound) { me.heard = t; ctx.sound('br_claylegion_buzz', at, 1.0); }
      };
      me.draw = function (pen, t) {
        var at = where(t);
        var f = Rigs.frame(at, t * 0.1, 1);
        pen.part(f, 'box', [0, 0, 0], [1.2, 0.5, 1.2], '#e8e8e8');
        for (var k = 0; k < 4; k++) {
          var a = k * TAU / 4 + Math.PI / 4;
          var arm = [Math.cos(a) * 1.4, 0.1, Math.sin(a) * 1.4];
          pen.part(f, 'box', [arm[0] / 2, 0.1, arm[2] / 2], [0.2, 0.15, 1.4], '#2a2a2a', { ry: -a + Math.PI / 2 });
          pen.part(child(f, arm, 0, t * 40 + k, 0), 'box', [0, 0.3, 0], [1.4, 0.04, 0.16], '#3a3a3a', { a: 0.7 });
        }
        var blink = Math.sin(t * 8) > 0;
        pen.part(f, 'sph', [0, -0.3, 0.6], [0.3, 0.3, 0.3], blink ? '#ff3a2a' : '#3a1010', blink ? { m: 'neon' } : null);
        pen.part(Rigs.frame([at[0], at[1] - 11, at[2]], 0, 1), 'box', [0, 0, 0], [0.06, 20, 0.06], '#ff3a2a', { m: 'neon', a: 0.35 });
      };
      return me;
    });

    Rigs.register('claylegion_gong', function (spec, ctx) {
      var me = { radius: 60, at: spec.p, kind: 'claylegion_gong', struck: -100 };
      me.event = function (kind) {
        if (kind === 'flag_capture') { me.struck = Rigs.clock(); if (ctx.sound) ctx.sound('br_claylegion_gong', spec.p, 2.5); }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 2.6, 3.4, 0], [0.4, 6.8, 0.4], '#5a2a1a');
        pen.part(f, 'box', [0, 6.8, 0], [6.0, 0.4, 0.5], '#5a2a1a');
        var age = t - me.struck;
        var wob = age < 4 ? Math.sin(age * 20) * 0.08 * (1 - age / 4) : Math.sin(t * 0.7) * 0.01;
        var g = child(f, [0, 6.6, 0], wob, 0, 0);
        pen.part(g, 'box', [0, -0.6, 0], [0.06, 1.2, 0.06], '#2a2a2a');
        pen.part(g, 'cyl', [0, -3.0, 0], [3.8, 0.3, 3.8], '#c8a040', { rx: Math.PI / 2, m: 'metal' });
        pen.part(g, 'cyl', [0, -3.0, 0.1], [1.4, 0.3, 1.4], '#a88030', { rx: Math.PI / 2, m: 'metal' });
        if (age < 1.5) pen.part(g, 'sph', [0, -3.0, 0.3], [5, 5, 1], '#ffe8a0', { m: 'neon', a: 0.3 * (1 - age / 1.5) });
      };
      return me;
    });

    Rigs.register('claylegion_screens', function (spec) {
      var n = spec.n || 3;
      var me = { radius: 40, at: spec.p, kind: 'claylegion_screens' };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var f = Rigs.frame([spec.p[0] + (i - (n - 1) / 2) * 2.6, spec.p[1] + 1.3, spec.p[2]], Math.PI, 1);
          pen.part(f, 'box', [0, 0, 0], [2.2, 1.5, 0.2], '#1a1a1e');
          var c = ['#3a8ad8', '#d87a3a', '#3ad89a'][(i + Math.floor(t / 2)) % 3];
          pen.part(f, 'box', [0, 0, 0.11], [2.0, 1.3, 0.02], c, { m: 'neon', a: 0.7 });
          pen.part(f, 'box', [0, -0.3 + ((t * 0.5 + i * 0.3) % 1) * 1.0, 0.13], [1.9, 0.06, 0.02], '#ffffff', { m: 'neon' });
          pen.part(f, 'box', [0, -1.0, 0], [0.3, 0.6, 0.3], '#2a2a2a');
        }
      };
      return me;
    });

    /* The restorer at the bench in her apron and magnifying glasses, a
       soldier's head in one hand coming down onto his neck and the glue
       brush in the other, bent over the work under the lamp. */
    Rigs.register('claylegion_restorer', function (spec) {
      var me = { radius: 40, at: spec.p, kind: 'claylegion_restorer' };
      var brush = function (pen, h) {
        pen.part(h, 'box', [0, 0.05, 0.3], [0.1, 0.1, 0.6], '#8a5a2a', { rx: -0.6 });
        pen.part(h, 'box', [0, 0.25, 0.6], [0.14, 0.14, 0.18], '#e8d8a0', { rx: -0.6 });
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        // the soldier on the bench, his head coming down to his neck
        var lift = Math.max(0, Math.sin(t * 0.5)) * 0.8;
        pen.part(f, 'box', [0, 3.8, 2.6], [1.8, 1.6, 1.4], CLAY[0]);
        pen.part(f, 'box', [0, 5.3 + lift, 2.6], [1.0, 1.0, 1.0], CLAY[1]);
        pen.part(f, 'box', [1.6, 4.4, 2.6], [0.2, 1.6, 0.2], '#3a3a3a');
        pen.part(f, 'cone', [1.6, 5.2, 2.4], [1.0, 0.8, 1.0], '#3a3a3a', { rx: 0.6 });
        pen.part(f, 'sph', [1.6, 4.9, 2.6], [0.4, 0.4, 0.4], '#fff2c0', { m: 'neon' });
        var F = folk(), M = global.Mannequin;
        if (!F) return;
        var stand = child(f, [0, 0, 0.75], 0, 0, 0);
        var o = M.merge(M.idle(t, 6), { lean: 0.32, nod: -0.1, turn: 0, kit: [{ k: 'apron', c: '#f2f0ea' },
                                         { k: 'sunnies', c: '#a8c8d8' }], hold: brush, t: t });
        // the left hand under the head, the right dabbing glue on the neck
        o.aimL = F.trunk([0.55, 5.0 + lift, 1.85], o);
        var dab = Math.sin(t * 3.1) * 0.12;
        o.aimR = F.trunk([-0.35 + dab, 4.55, 1.75], o);
        person(pen, stand, o);
      };
      return me;
    });

    Rigs.register('claylegion_fan', function (spec) {
      var R = spec.r || 8, seed = spec.seed || 0;
      var me = { radius: 60, at: spec.p, kind: 'claylegion_fan' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        pen.part(f, 'box', [0, 3, 0], [0.4, 6, 0.4], '#5a5f66');
        var rot = child(f, [0, 0, 0], 0, t * 0.9 + seed, 0);
        pen.part(rot, 'cyl', [0, 0, 0], [2.0, 0.8, 2.0], '#3a3e44');
        for (var k = 0; k < 6; k++) {
          pen.part(child(rot, [0, 0, 0], 0, k * TAU / 6, 0), 'box', [R / 2 + 0.8, -0.2, 0], [R, 0.12, 1.4], '#c8ccd2', { rx: 0.15 });
        }
      };
      return me;
    });

    Rigs.register('claylegion_banner', function (spec) {
      var L = spec.len || 12, seed = spec.seed || 0;
      var me = { radius: 50, at: spec.p, kind: 'claylegion_banner' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, Math.PI / 2, 1);
        pen.part(f, 'box', [0, 0.2, 0], [0.3, 0.3, 4.6], '#3a2a1a');
        var sway = Math.sin(t * 0.6 + seed) * 0.05;
        var b = child(f, [0, 0, 0], sway, 0, 0);
        pen.part(b, 'box', [0, -L / 2, 0], [0.08, L, 4.0], '#c43a2a', { dec: 'claylegion_banner' });
        pen.part(b, 'box', [0, -L - 0.3, 0], [0.3, 0.6, 4.4], '#e8c050');
      };
      return me;
    });

    Rigs.register('claylegion_crows', function (spec, ctx) {
      if (!global.Fauna) return null;
      return global.Fauna.Flock(spec, ctx, { kind: 'crow', n: spec.n || 6, mode: 'soar', r: spec.r || 40, alt: 10 });
    });

    Rigs.register('claylegion_persimmons', function (spec) {
      var A = spec.area || [spec.p[0] - 20, spec.p[0] + 20, spec.p[2] - 20, spec.p[2] + 20];
      var me = { radius: 120, at: spec.p, kind: 'claylegion_persimmons' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 260) return;
        for (var i = 0; i < 8; i++) {
          var per = 9 + hash(i) * 7, k = ((t + hash(i * 3) * 20) % per) / per;
          var x = A[0] + (A[1] - A[0]) * hash(i * 2.3 + 1), z = A[2] + (A[3] - A[2]) * hash(i * 4.1 + 2);
          var fall = Math.min(1, k * 4);
          var y = spec.p[1] + 0.5 + (1 - fall * fall) * 5.5;
          var roll = k > 0.25 ? (k - 0.25) * 3 : 0;
          pen.part(Rigs.frame([x + roll, y, z], roll * 4, 1), 'sph', [0, 0, 0], [1.0, 0.9, 1.0], '#f2802a');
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
    var seg = K.seg, lerp = K.lerp, outCubic = K.outCubic, outBack = K.outBack;
    var dot = K.dot, additive = K.additive, fitSize = K.fitSize, between = K.between, sputter = K.sputter;
    var VX = 800, VY = 330;
    var ROWS = [0.45, 0.85, 1.25, 1.65, 2.05, 2.45];

    Intro.register('br_claylegion', {
      tagline: 'Eight thousand soldiers. None of them on your side.',
      accent: '#e0703a',
      cues: [[0.45, 'br_claylegion_lights', 0.7], [0.85, 'br_claylegion_lights', 0.7], [1.25, 'br_claylegion_lights', 0.7],
             [1.65, 'br_claylegion_lights', 0.7], [2.05, 'br_claylegion_lights', 0.7], [2.45, 'br_claylegion_lights', 0.7],
             [3.1, 'br_claylegion_grind', 0.8], [3.75, 'br_claylegion_stamp', 1.0], [4.0, 'br_claylegion_gong', 0.6]],
      shakes: [[3.75, 10, 0.4]],
      tagY: 846, tagAt: 4.3,
      setup: function (r) {
        var d = { dust: [] };
        for (var i = 0; i < 120; i++) d.dust.push({ x: r() * VW, y: r() * VH, s: between(r, 1, 3), v: between(r, 8, 30), ph: r() * 6 });
        return d;
      },
      draw: function (ctx, t, d) {
        ctx.fillStyle = '#050403'; ctx.fillRect(0, 0, VW, VH);
        // how much each band of the hall is lit: the ceiling lights come
        // on a row at a time, nearest first
        var lit = ROWS.map(function (at, i) { return sputter(t, at, i + 1); });
        var total = lit.reduce(function (a, b) { return a + b; }, 0) / ROWS.length;
        // the far wall, the roof's trusses, the rows of lamps
        ctx.fillStyle = 'rgba(70,58,46,' + (0.2 + total * 0.6) + ')'; ctx.fillRect(0, 0, VW, VY + 20);
        ctx.strokeStyle = 'rgba(140,140,150,' + (0.1 + total * 0.5) + ')'; ctx.lineWidth = 4;
        for (var k = 0; k < 7; k++) {
          var y = VY - 30 - k * 40;
          ctx.beginPath(); ctx.moveTo(0, y - k * 20); ctx.quadraticCurveTo(VX, y - 90 - k * 30, VW, y - k * 20); ctx.stroke();
        }
        for (var i = 0; i < ROWS.length; i++) {
          var dd = 1 - i / ROWS.length;
          var y2 = lerp(VY - 10, 40, dd * dd);
          for (var j = -4; j <= 4; j++) {
            var x = VX + j * (60 + 260 * dd * dd);
            if (lit[i] > 0.5) additive(ctx, function () { dot(ctx, '#ffe2a8', x, y2, 20 + 70 * dd, 0.9); });
            ctx.fillStyle = lit[i] > 0.5 ? '#fff2d0' : '#2a2620';
            ctx.fillRect(x - 6 - 10 * dd, y2 - 3, 12 + 20 * dd, 6);
          }
        }
        // the pit floor in perspective, its rammed-earth walls running away
        ctx.fillStyle = 'rgba(120,84,52,' + (0.15 + total * 0.75) + ')';
        ctx.beginPath(); ctx.moveTo(0, VH); ctx.lineTo(VX - 40, VY + 10); ctx.lineTo(VX + 40, VY + 10); ctx.lineTo(VW, VH); ctx.fill();
        for (var w = -3; w <= 3; w++) {
          ctx.fillStyle = 'rgba(200,160,112,' + (0.1 + total * 0.6) + ')';
          ctx.beginPath();
          ctx.moveTo(VX + w * 12 - 2, VY + 10); ctx.lineTo(VX + w * 12 + 2, VY + 10);
          ctx.lineTo(VX + w * 300 + 22, VH); ctx.lineTo(VX + w * 300 - 22, VH); ctx.fill();
        }
        // the ranks: soldiers receding to the vanishing point, each lit by
        // the lamp row over him
        for (var rank = 11; rank >= 0; rank--) {
          var z = rank / 12;
          var sc = 1 / (0.35 + z * 3.4);
          var yb = VY + 12 + (VH - VY - 12) * sc * 0.55;
          var band = Math.min(ROWS.length - 1, Math.floor(z * ROWS.length));
          var L = 0.1 + lit[ROWS.length - 1 - band] * 0.9;
          for (var file = -3; file <= 3; file++) {
            for (var c = 0; c < 2; c++) {
              var xc = VX + (file * 300 + (c ? 70 : -70)) * sc;
              var hgt = 180 * sc, wid = 46 * sc;
              ctx.fillStyle = 'rgba(' + Math.round(184 * L) + ',' + Math.round(100 * L) + ',' + Math.round(58 * L) + ',1)';
              ctx.fillRect(xc - wid / 2, yb - hgt, wid, hgt);
              ctx.fillStyle = 'rgba(' + Math.round(150 * L) + ',' + Math.round(80 * L) + ',' + Math.round(46 * L) + ',1)';
              ctx.fillRect(xc - wid * 0.6, yb - hgt * 0.8, wid * 1.2, hgt * 0.32);
              ctx.fillRect(xc - wid * 0.25, yb - hgt - wid * 0.6, wid * 0.5, wid * 0.6);
              ctx.fillRect(xc - wid * 0.08, yb - hgt - wid * 0.9, wid * 0.3, wid * 0.32);
              // one of them, front and centre, looks back at you
              if (rank === 2 && file === 0 && c === 1 && t > 3.0) {
                var g = seg(t, 3.0, 3.4);
                additive(ctx, function () {
                  dot(ctx, '#ff3a1a', xc - wid * 0.1, yb - hgt - wid * 0.35, 12 * sc * 4, g);
                  dot(ctx, '#ff3a1a', xc + wid * 0.1, yb - hgt - wid * 0.35, 12 * sc * 4, g);
                });
              }
            }
          }
        }
        // dust falling through the light
        additive(ctx, function () {
          d.dust.forEach(function (p) {
            var y = (p.y + t * p.v) % VH;
            dot(ctx, '#ffe6b8', p.x + Math.sin(t + p.ph) * 8, y, p.s * 3, 0.25 * total);
          });
        });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'The Clay Legion').toUpperCase();
        var s0 = seg(t, 3.6, 3.85);
        if (s0 <= 0) return;
        // a red chop seal stamped down on it all
        var k = 1.7 - 0.7 * outCubic(s0);
        var W = 760, H = 240;
        ctx.save();
        ctx.translate(800, 380); ctx.rotate(-0.04); ctx.scale(k, k);
        ctx.globalAlpha = Math.min(1, s0 * 2);
        ctx.fillStyle = '#c43a2a';
        K.roundRect(ctx, -W / 2, -H / 2, W, H, 10); ctx.fill();
        ctx.strokeStyle = '#f8efe0'; ctx.lineWidth = 8;
        K.roundRect(ctx, -W / 2 + 18, -H / 2 + 18, W - 36, H - 36, 6); ctx.stroke();
        // the seal's ink is uneven: a few pale flecks
        ctx.fillStyle = 'rgba(248,239,224,0.25)';
        for (var i = 0; i < 26; i++) ctx.fillRect(-W / 2 + ((i * 97) % W), -H / 2 + ((i * 53) % H), 6, 3);
        var size = fitSize(ctx, name, 'bold #px ' + K.HEAVY, 92, W - 110, 0.1);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#f8efe0';
        K.spaced(ctx, name, 0, 0, size * 0.1);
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
    Thumbs.registerWorld('br_claylegion', {
      camera: [[-30, 10, 30], [18, -2, -20], 56],
      sky: { top: '#3a4a78', horizon: '#f2b48a', sun: [-0.6, 0.45, 0.35], clouds: 0.3, tint: '#fff0e0' },
      build: function (parts, k) {
        k.box([0, -9.5, 0], [140, 1, 120], '#b08a5a', { st: 1 });
        k.box([0, -0.3, 52], [140, 0.6, 20], '#9a9894', { st: 1 });
        // the trenches' rammed-earth walls and the files of soldiers in them
        for (var w = -2; w <= 2; w++) k.box([0, -5, w * 18 + 9], [110, 8, 4], '#c8a070', { st: 1 });
        var clay = ['#b8643a', '#c97a4a', '#a45a34', '#b8704a'];
        for (var tr = -2; tr <= 2; tr++) {
          for (var f = -1; f <= 1; f += 2) {
            for (var i = 0; i < 10; i++) {
              var x = -45 + i * 10, z = tr * 18 + f * 3.5;
              var c = clay[(i + tr + f + 9) % 4];
              k.box([x, -7, z], [1.8, 3.2, 1.5], c);
              k.box([x, -4.4, z], [2.2, 2.0, 1.6], clay[(i + tr + 10) % 4]);
              k.box([x, -2.85, z], [1.1, 1.1, 1.1], c);
            }
          }
        }
        // a chariot at the head of one trench, the railing, the roof's arch
        k.box([52, -6.6, 0], [4, 1.6, 3.6], '#1e1a1a');
        k.shape('cyl', [52, -6.6, -2.3], [4.8, 0.5, 4.8], '#1e1a1a', { r: [Math.PI / 2, 0, 0] });
        k.shape('cyl', [52, -6.6, 2.3], [4.8, 0.5, 4.8], '#1e1a1a', { r: [Math.PI / 2, 0, 0] });
        k.box([0, 0.6, 43], [140, 1.2, 0.6], '#8a8f96');
        // the hall: its far wall with windows and lanterns, the roof's ribs
        k.box([0, 6, -52], [150, 30, 2], '#8e8c8a');
        k.box([0, 2, -50.9], [150, 1.2, 0.2], '#c43a2a');
        for (var wdw = 0; wdw < 6; wdw++) k.box([-55 + wdw * 22, 12, -50.9], [9, 7, 0.2], '#e8c890');
        for (var ln = 0; ln < 12; ln++) k.shape('sph', [-60 + ln * 11, 6.5, -48], [1.8, 2.2, 1.8], '#d83a2a', { m: 'neon' });
        for (var r = 0; r < 6; r++) {
          var rx = -60 + r * 24;
          for (var sgm = 0; sgm < 6; sgm++) {
            var a0 = -0.9 + sgm * 0.3, a1 = a0 + 0.3;
            var z0 = Math.sin(a0) * 70, z1 = Math.sin(a1) * 70, y0 = 10 + Math.cos(a0) * 30, y1 = 10 + Math.cos(a1) * 30;
            k.box([rx, (y0 + y1) / 2, (z0 + z1) / 2], [1.2, 1.6, Math.hypot(z1 - z0, y1 - y0) + 0.4], '#6a6f76',
                  { r: [-Math.atan2(y1 - y0, z1 - z0), 0, 0] });
          }
        }
        k.box([0, 40.2, 0], [150, 0.4, 24], '#dceaf4', { a: 0.35 });
        // a red runner down the middle trench with blue's flag
        k.player(-8, 16.5, 1.6, { anim: 'run', time: 0.3, y: -9, holding: flagItem('#0d69ac'), wear: cap('#c4281c') });
        k.player(12, 18, 1.6, { anim: 'run', time: 0.7, y: -9, wear: cap('#0d69ac') });
        k.tracer([11.4, -4.4, 18.1], [-7.4, -5.4, 16.9]);
      }
    });
  }
})(window);
