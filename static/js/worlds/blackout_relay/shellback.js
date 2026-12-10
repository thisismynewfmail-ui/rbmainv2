/* Shellback -- a town on the back of a swimming sea turtle: its moving
   scenery, its arrival scene and its world-page picture.

   Rigs (app/game/maps/relay/shellback.py places them)
     shellback_head      the turtle's head, out of the sea past the north rim:
                         it turns and nods with the stroke, blinks, breathes,
                         swings round to watch whoever is carrying a flag, and
                         bellows when somebody captures; in sudden death it
                         lets out a long, bubbling sigh
     shellback_flipper   the flippers sweeping past either side, breaking the
                         surface on the recovery stroke in sheets of spray
     shellback_tail      the stubby tail at the stern, swaying
     shellback_sea       the ocean streaming past: foam, the bow wave, the wake
     shellback_dolphins  dolphins keeping pace, leaping
     shellback_whale     a whale far off that blows, and now and then breaches
     shellback_flyfish   flying fish skipping off the bow wave
     shellback_towboat   the fishing boat towed astern on its long rope
     shellback_crab      crabs scuttling sideways along the lip
     shellback_gulls     the gulls that follow the town everywhere
     shellback_lantern   the great shell-lantern turning in the temple
     shellback_baby      a baby turtle going round and round the little
                         stone turtle in the temple
     shellback_anemone   glowing anemones in the Hollow
     shellback_drips     water dripping from the Hollow's roof
     shellback_boat      a team's boat in its harbour's tidepool
     shellback_fish      fish drying on the racks, swinging in the wind
     shellback_spill     rainwater spilling over a cistern's lip
     shellback_kelp      kelp waving in the rain pools
     shellback_palm      palm crowns in the wind
     shellback_sail      the market's sail awnings bellying and slapping
     shellback_chimes    the shell chimes at the Prow
     shellback_sigh      bubbles boiling up by the head in sudden death */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var SKIN = '#5e8a3e', SKIN_DARK = '#3e6a2a', SKIN_PALE = '#c8d8a0', SCALE = '#7aa04a';
  var BEAK = '#c8b070', SHELL = '#a8823a';

  // ================================================================ decals
  var T = global.Textures;
  if (T && T.registerPainter) {
    T.registerPainter('shellback_porthole', function (ctx) {
      ctx.fillStyle = 'rgba(0,0,0,0)'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#c8a040'; ctx.beginPath(); ctx.arc(64, 64, 54, 0, TAU); ctx.fill();
      ctx.fillStyle = '#2a5a7a'; ctx.beginPath(); ctx.arc(64, 64, 42, 0, TAU); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,0.55)';
      ctx.beginPath(); ctx.ellipse(50, 48, 14, 8, -0.6, 0, TAU); ctx.fill();
      ctx.fillStyle = '#8a6a20';
      for (var i = 0; i < 8; i++) {
        var a = i * TAU / 8;
        ctx.beginPath(); ctx.arc(64 + Math.cos(a) * 48, 64 + Math.sin(a) * 48, 4, 0, TAU); ctx.fill();
      }
    });
    T.registerPainter('shellback_plate', function (ctx) {
      ctx.fillStyle = '#b8903e'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = 'rgba(70,50,20,0.55)'; ctx.lineWidth = 3;
      for (var r = 0; r < 6; r++) {
        ctx.beginPath();
        for (var k = 0; k <= 6; k++) {
          var a = k * TAU / 6, rr = 10 + r * 10;
          ctx.lineTo(64 + Math.cos(a) * rr, 64 + Math.sin(a) * rr);
        }
        ctx.stroke();
      }
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    GA.register('br_shellback_bellow', function (vol) {
      this.tone({ type: 'sawtooth', freq: 62, freqEnd: 48, dur: 2.4, gain: 0.12 * vol });
      this.tone({ type: 'sine', freq: 124, freqEnd: 96, dur: 2.2, gain: 0.06 * vol });
      this.noise({ filter: 'lowpass', freq: 300, freqEnd: 120, dur: 2.0, gain: 0.08 * vol });
    });
    GA.register('br_shellback_sigh', function (vol) {
      this.noise({ filter: 'lowpass', freq: 240, freqEnd: 90, dur: 3.2, gain: 0.14 * vol });
      this.tone({ type: 'sine', freq: 70, freqEnd: 40, dur: 3.0, gain: 0.08 * vol });
      for (var i = 0; i < 10; i++) {
        this.later(400 + i * 180, function () { this.tone({ type: 'sine', freq: 300 + Math.random() * 500, freqEnd: 900, dur: 0.08, gain: 0.025 * vol }); });
      }
    });
    GA.register('br_shellback_splash', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1200, freqEnd: 300, dur: 0.9, gain: 0.1 * vol });
      this.noise({ filter: 'lowpass', freq: 400, dur: 0.6, gain: 0.06 * vol });
    });
    GA.register('br_shellback_bubbles', function (vol) {
      for (var i = 0; i < 12; i++) {
        this.later(i * 70, function () { this.tone({ type: 'sine', freq: 400 + Math.random() * 700, freqEnd: 1300, dur: 0.07, gain: 0.03 * vol }); });
      }
    });
    GA.register('br_shellback_chime', function (vol) {
      [1760, 2350, 2090, 2640].forEach(function (f, i) {
        this.later(i * 110, function () { this.tone({ type: 'triangle', freq: f, dur: 0.6, gain: 0.02 * vol }); });
      }, this);
    });
    GA.register('br_shellback_whoosh', function (vol) {
      this.noise({ filter: 'bandpass', freq: 300, freqEnd: 900, dur: 1.2, gain: 0.12 * vol });
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var child = Rigs.child, point = Rigs.point, clamp = Rigs.clamp, hash = Rigs.hash;
    var wander = Rigs.wander, approach = Rigs.approach;
    var dist = function (a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); };
    var STROKE = 9.0;   // seconds to a flipper stroke; the head nods with it

    // ------------------------------------------------------------ head
    Rigs.register('shellback_head', function (spec, ctx) {
      var me = { radius: 3000, at: spec.p, kind: 'shellback_head', yaw: 0, pitch: 0, jaw: 0,
                 bellowAt: -100, lid: 0, sudden: false, sighAt: -100, look: null };
      me.event = function (kind) {
        if (kind === 'flag_capture') {
          me.bellowAt = Rigs.clock();
          if (ctx.sound) ctx.sound('br_shellback_bellow', spec.p, 6);
        }
      };
      me.update = function (dt, t) {
        var carrier = null, best = 1e9;
        (ctx.flagSpots ? ctx.flagSpots() : []).forEach(function (f) {
          if (f.state === 'carried' && f.pos) {
            var d = dist(f.pos, spec.p);
            if (d < best) { best = d; carrier = f.pos; }
          }
        });
        // left alone it looks back over one shoulder at the town, then the
        // other -- a turtle keeping an eye on its passengers
        var side = Math.sin(t * 0.03) > 0 ? 1 : -1;
        var yaw = side * 1.05 + wander(t * 0.08, 3) * 0.2, pitch = Math.sin(t * TAU / STROKE) * 0.05;
        if (carrier) {
          var dx = carrier[0] - spec.p[0];
          yaw = clamp((dx >= 0 ? 1 : -1) * (Math.PI - Math.abs(Math.atan2(dx, spec.p[2] - carrier[2]))), -1.35, 1.35);
          pitch = clamp(Math.atan2(spec.p[1] + 40 - carrier[1], Math.hypot(carrier[0] - spec.p[0], carrier[2] - spec.p[2])), 0, 0.35);
        }
        me.yaw = Rigs.approachAngle(me.yaw, yaw, carrier ? 0.8 : 0.3, dt);
        me.pitch = approach(me.pitch, pitch, 0.8, dt);
        var bellow = t - me.bellowAt;
        me.jaw = approach(me.jaw, bellow >= 0 && bellow < 2.6 ? 0.55 : 0, 4, dt);
        var cyc = (t + 3) % 7.3;
        me.lid = cyc < 0.35 ? Math.sin(cyc / 0.35 * Math.PI) : 0;
        var st = ctx.round ? ctx.round() : null;
        var sudden = !!(st && st.sudden);
        if (sudden && !me.sudden) {
          me.sighAt = t;
          if (ctx.sound) ctx.sound('br_shellback_sigh', spec.p, 6);
        }
        me.sudden = sudden;
        if (t - me.sighAt < 4) me.lid = Math.max(me.lid, 0.7);
      };
      me.draw = function (pen, t) {
        var bob = Math.sin(t * TAU / STROKE) * 3.0;
        var base = Rigs.frame([spec.p[0], spec.p[1] - 14 + bob, spec.p[2]], 0, spec.s || 2.6);
        // the neck, coming up out of the sea at a slant
        var neck = child(base, [0, 0, 0], -0.55 + me.pitch * 0.4, me.yaw * 0.5, 0);
        pen.part(neck, 'rbox', [0, 14, 8], [24, 30, 26], SKIN);
        if (pen.near || true) {
          for (var s = 0; s < 4; s++) pen.part(neck, 'box', [s % 2 ? 7 : -7, 6 + s * 6, 21], [8, 4, 1.2], SKIN_DARK);
        }
        pen.part(neck, 'rbox', [0, 12, -2], [22, 24, 6], SKIN_PALE);
        for (var fold = 0; fold < 4; fold++) pen.part(neck, 'box', [0, 4 + fold * 6.5, 8], [25, 1.2, 27], fold % 2 ? SKIN_DARK : '#557a38');
        var head = child(neck, [0, 30, 14], 0.55 - me.pitch, me.yaw * 0.5, 0);
        pen.part(head, 'rbox', [0, 0, 6], [30, 22, 38], '#6a9a4a');
        pen.part(head, 'rbox', [0, -6, 8], [26, 10, 34], '#d8d098');
        pen.part(head, 'box', [0, 11.2, 4], [22, 1.6, 26], SKIN_DARK);
        var plates = [[-7, -2], [0, 2], [7, -2], [-4, 9], [4, 9], [0, 15]];
        for (var sc = 0; sc < plates.length; sc++) pen.part(head, 'box', [plates[sc][0], 12.3, plates[sc][1]], [6, 1.2, 6], sc % 2 ? SCALE : '#4a7a32');
        // the beak and the jaw
        pen.part(head, 'rbox', [0, -1, 27], [22, 10, 12], BEAK);
        var jaw = child(head, [0, -8, 14], me.jaw, 0, 0);
        pen.part(jaw, 'rbox', [0, -2, 8], [24, 6, 22], SKIN_PALE);
        pen.part(jaw, 'box', [0, -1, 18], [18, 4, 4], BEAK);
        if (me.jaw > 0.05) pen.part(head, 'box', [0, -6, 16], [18, 4, 14], '#7a2a2a');
        // the eyes, the lids that come down over them, the nostrils
        for (var e = -1; e <= 1; e += 2) {
          var eye = child(head, [e * 15.2, 4, 12], 0, e * 0.35, 0);
          pen.part(eye, 'sph', [e * -0.6, 0, 0], [8, 9, 9], '#c8a040');
          pen.part(eye, 'sph', [e * 1.4, 0, 0.4], [6, 7, 7], '#1a1a12');
          pen.part(eye, 'sph', [e * 3.6, 1.8, 2.0], [2.2, 2.2, 1.4], '#ffffff', { m: 'neon', a: 0.9 });
          var lid = 0.2 + me.lid * 0.8;
          pen.part(eye, 'box', [e * 0.8, 4.8 - lid * 4.6, 0], [6.4, lid * 9.4, 9.6], SKIN_DARK);
          pen.part(head, 'box', [e * 3, 1, 33], [1.6, 1.4, 0.6], '#1a1a12');
        }
        // the sea foaming round the neck
        var foam = Rigs.frame([spec.p[0], spec.p[1] - 0.6, spec.p[2] + 10], 0, spec.s || 2.6);
        pen.part(foam, 'torus', [0, 0, 0], [40 + Math.sin(t * 1.4) * 2, 1.2, 34], '#f4fbff', { a: 0.6 });
        if (me.jaw > 0.1 || t - me.sighAt < 6) {
          for (var bub = 0; bub < 10; bub++) {
            var ph = (t * 0.9 + bub / 10) % 1;
            pen.part(Rigs.frame([spec.p[0] + Math.sin(bub * 2.3) * 40, spec.p[1] + ph * 8, spec.p[2] + 24 + Math.cos(bub) * 24], 0, 1),
                     'sph', [0, 0, 0], [5 + ph * 6, 5 + ph * 6, 5 + ph * 6], '#dff4ff', { a: 0.5 * (1 - ph) });
          }
        }
      };
      return me;
    });

    // --------------------------------------------------------- flippers
    Rigs.register('shellback_flipper', function (spec, ctx) {
      var side = spec.side || 1, front = spec.front ? 1 : 0, phase = spec.phase || 0;
      var L = front ? 96 : 60, W = front ? 26 : 22;
      var me = { radius: 400, at: spec.p, kind: 'shellback_flipper', splashAt: -100 };
      me.update = function (dt, t) {
        var u = ((t / STROKE + phase / TAU) % 1 + 1) % 1;
        if (u < 0.02 && t - me.splashAt > STROKE * 0.5) {
          me.splashAt = t;
          if (front && ctx.sound) ctx.sound('br_shellback_splash', spec.p, 3);
        }
      };
      me.draw = function (pen, t) {
        var u = ((t / STROKE + phase / TAU) % 1 + 1) % 1;
        // power stroke (down and back) for 60% of the cycle, recovery out of
        // the water and forward
        var sweep, lift, twist;
        if (u < 0.6) { var k = u / 0.6; sweep = 0.75 - k * 1.5; lift = -0.18 - Math.sin(k * Math.PI) * 0.12; twist = 0.1; }
        else { var r = (u - 0.6) / 0.4; sweep = -0.75 + r * 1.5; lift = 0.12 + Math.sin(r * Math.PI) * 0.22; twist = 0.9; }
        var f = Rigs.frame(spec.p, side > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
        var arm = child(f, [0, 0, 0], -lift, sweep * (front ? 1 : 0.6), 0);
        var fl = child(arm, [0, 0, 0], 0, 0, twist * side * 0.0);
        pen.part(fl, 'rbox', [0, 0, L * 0.2], [W * 0.9, 9, L * 0.42], SKIN);
        var hand = child(fl, [0, 0, L * 0.4], 0, front ? -0.25 * side : 0, twist * 0.6);
        pen.part(hand, 'rbox', [0, 0, L * 0.18], [W, 5, L * 0.38], SKIN);
        pen.part(hand, 'rbox', [W * 0.1, 0, L * 0.46], [W * 0.72, 4.4, L * 0.32], SKIN);
        pen.part(hand, 'box', [W * 0.42, 0, L * 0.3], [2.4, 4.2, L * 0.6], SKIN_PALE);
        for (var p = 0; p < 4; p++) pen.part(hand, 'box', [-W * 0.2 + (p % 2) * 6, 2.8, L * 0.12 + p * L * 0.11], [6, 1.2, 6], SKIN_DARK);
        pen.part(hand, 'sph', [W * 0.15, 0, L * 0.62], [W * 0.46, 3.6, 10], SKIN);
        // spray where it cuts the surface
        var tip = point(hand, [0, 0, L * 0.5]);
        if (Math.abs(tip[1] - spec.p[1]) < 8 || (u > 0.55 && u < 0.7)) {
          for (var s = 0; s < 12; s++) {
            var ph = (t * 1.8 + s / 12) % 1;
            var at = point(hand, [(hash(s) - 0.5) * W, 0, L * (0.1 + hash(s * 3.3) * 0.6)]);
            pen.part(Rigs.frame([at[0], spec.p[1] - 1 + ph * 9, at[2] + ph * 6], 0, 1), 'sph', [0, 0, 0],
                     [2.4 + ph * 2, 2.4 + ph * 2, 2.4 + ph * 2], '#f4fbff', { a: 0.6 * (1 - ph) });
          }
        }
      };
      return me;
    });

    Rigs.register('shellback_tail', function (spec) {
      var me = { radius: 300, at: spec.p, kind: 'shellback_tail' };
      me.draw = function (pen, t) {
        var f = child(Rigs.frame(spec.p, Math.PI, 1), [0, -2, 0], -0.2, Math.sin(t * TAU / STROKE) * 0.3, 0);
        pen.part(f, 'rbox', [0, 0, 8], [18, 10, 20], SKIN);
        pen.part(f, 'cone', [0, 0, 22], [12, 14, 8], SKIN, { rx: Math.PI / 2 });
        for (var s = 0; s < 3; s++) pen.part(f, 'box', [0, 5.4, 2 + s * 6], [8, 1.2, 4], SKIN_DARK);
      };
      return me;
    });

    // --------------------------------------------------------- the sea
    Rigs.register('shellback_sea', function (spec) {
      var HX = spec.hx || 316, HZ = spec.hz || 231;
      var streaks = [];
      for (var i = 0; i < 60; i++) {
        streaks.push({ side: i % 4, off: hash(i * 3.1) * 120 + 8, ph: hash(i * 7.7) * 600, w: 4 + hash(i * 1.3) * 10 });
      }
      var me = { radius: 4000, at: spec.p, kind: 'shellback_sea' };
      me.draw = function (pen, t) {
        var y = spec.p[1] + 0.25;
        for (var i = 0; i < streaks.length; i++) {
          var s = streaks[i];
          // everything streams backwards (south) past the swimming turtle
          var along = ((s.ph - t * 14) % 1200 + 1200) % 1200 - 600;
          var x, z, w, d;
          if (s.side < 2) {
            x = spec.p[0] + (s.side ? 1 : -1) * (HX + s.off); z = spec.p[2] + along; w = 1.2; d = s.w;
          } else {
            x = spec.p[0] + (hash(i) - 0.5) * 2 * HX * 1.4; z = spec.p[2] + (s.side === 2 ? HZ + s.off : -HZ - s.off) + (along % 60);
            w = s.w; d = 1.2;
            if (s.side === 2 && Math.abs(x) < HX) continue;
          }
          pen.part(Rigs.frame([x, y, z], 0, 1), 'box', [0, 0, 0], [w, 0.12, d], '#f4fbff', { a: 0.55 });
        }
        // the bow wave curling off the head, the wake spreading astern
        for (var b = 0; b < 2; b++) {
          var sgn = b ? 1 : -1;
          for (var k = 0; k < 10; k++) {
            var ph = ((t * 0.35 + k / 10) % 1);
            var bx = spec.p[0] + sgn * (30 + ph * 220), bz = spec.p[2] + HZ + 40 - ph * 260;
            pen.part(Rigs.frame([bx, y, bz], sgn * 0.7, 1), 'box', [0, 0, 0], [10 + ph * 20, 0.14, 2.2], '#ffffff', { a: 0.7 * (1 - ph) });
            var wx = spec.p[0] + sgn * (16 + ph * 160), wz = spec.p[2] - HZ - 40 - ph * 300;
            pen.part(Rigs.frame([wx, y, wz], -sgn * 0.5, 1), 'box', [0, 0, 0], [8 + ph * 16, 0.14, 2.0], '#f4fbff', { a: 0.6 * (1 - ph) });
          }
        }
      };
      return me;
    });

    // ------------------------------------------------------- dolphins
    Rigs.register('shellback_dolphins', function (spec, ctx) {
      var seed = spec.seed || 0;
      var me = { radius: 400, at: spec.p, kind: 'shellback_dolphins', blocks: true };
      me.draw = function (pen, t) {
        for (var i = 0; i < 4; i++) {
          var per = 4.2 + i * 0.37, ph = ((t + seed * 3 + i * 1.3) / per) % 1;
          var z = spec.p[2] + i * 26 - 40 + Math.sin(t * 0.2 + i) * 20;
          var x = spec.p[0] + Math.sin(t * 0.3 + i * 2) * 30;
          var arc = ph < 0.45 ? Math.sin(ph / 0.45 * Math.PI) : -0.2;
          var y = spec.p[1] + arc * 12 - 1;
          if (arc < 0) continue;
          var f = child(Rigs.frame([x, y, z + ph * 30], 0, 1.4), [0, 0, 0], -Math.cos(ph / 0.45 * Math.PI) * 0.9, 0, 0);
          pen.part(f, 'rbox', [0, 0, 0], [2.4, 2.6, 8], '#7a8a9a');
          pen.part(f, 'rbox', [0, -0.6, 0], [2.0, 1.4, 7], '#e8ecf0');
          pen.part(f, 'box', [0, 2.0, -0.6], [0.4, 2.2, 2.0], '#6a7a8a', { rx: -0.4 });
          pen.part(f, 'box', [0, 0.2, 4.6], [1.0, 0.9, 2.0], '#7a8a9a');
          pen.part(f, 'box', [0, 0, -4.6], [4.0, 0.4, 1.6], '#6a7a8a');
          if (ph < 0.06 || (ph > 0.4 && ph < 0.47)) {
            for (var s = 0; s < 5; s++) pen.part(Rigs.frame([x + (hash(s + i) - 0.5) * 4, spec.p[1] + hash(s * 2.1) * 3, z + ph * 30], 0, 1), 'box', [0, 0, 0], [0.8, 0.8, 0.8], '#ffffff', { a: 0.6 });
          }
        }
      };
      return me;
    });

    // ------------------------------------------------------------ whale
    Rigs.register('shellback_whale', function (spec) {
      var seed = spec.seed || 0;
      var me = { radius: 4000, at: spec.p, kind: 'shellback_whale', blocks: true };
      me.draw = function (pen, t) {
        var cyc = (t + seed * 17) % 46;
        var f = Rigs.frame(spec.p, seed, 3);
        if (cyc < 5) {
          // a breach: up out of the sea, over, and down in a burst of white
          var k = cyc / 5;
          var up = Math.sin(k * Math.PI);
          var body = child(f, [0, up * 14 - 4, k * 20], -1.1 + k * 1.6, 0, k * 0.6);
          pen.part(body, 'rbox', [0, 0, 0], [8, 8, 26], '#3a4a5a');
          pen.part(body, 'rbox', [0, -2.6, 2], [6.4, 3.6, 22], '#d8dde2');
          pen.part(body, 'box', [5.2, -1, 2], [6, 0.8, 3], '#3a4a5a', { rz: -0.5 });
          pen.part(body, 'box', [-5.2, -1, 2], [6, 0.8, 3], '#3a4a5a', { rz: 0.5 });
          if (k > 0.75) {
            for (var s = 0; s < 14; s++) pen.part(child(f, [(hash(s) - 0.5) * 20, (k - 0.75) * 30 * hash(s * 2), 20], 0, 0, 0), 'box', [0, 0, 0], [3, 3, 3], '#ffffff', { a: 0.8 * (1 - (k - 0.75) * 4) });
          }
        } else if (cyc > 20 && cyc < 24) {
          var b2 = (cyc - 20) / 4;
          pen.part(child(f, [0, -1, 0], 0, 0, 0), 'rbox', [0, 0, 0], [8, 3, 24], '#3a4a5a');
          for (var p = 0; p < 6; p++) pen.part(child(f, [0, 2 + b2 * 10 + p, 6], 0, 0, 0), 'sph', [0, 0, 0], [2 + p, 2, 2 + p], '#f4fbff', { a: 0.6 * (1 - b2) });
        }
      };
      return me;
    });

    Rigs.register('shellback_flyfish', function (spec) {
      var me = { radius: 800, at: spec.p, kind: 'shellback_flyfish', blocks: true };
      me.draw = function (pen, t) {
        for (var i = 0; i < 9; i++) {
          var per = 2.6 + hash(i) * 1.4, ph = ((t + i * 0.7) / per) % 1;
          var x = spec.p[0] + (hash(i * 3.3) - 0.5) * 160 + ph * 30 * (hash(i) > 0.5 ? 1 : -1);
          var z = spec.p[2] + (hash(i * 5.1) - 0.5) * 60 + ph * 20;
          var y = spec.p[1] + Math.sin(ph * Math.PI) * 4;
          var f = Rigs.frame([x, y, z], hash(i) > 0.5 ? Math.PI / 2 : -Math.PI / 2, 1);
          pen.part(f, 'box', [0, 0, 0], [0.5, 0.5, 2.2], '#c8d8e8', { m: 'metal' });
          pen.part(f, 'box', [0, 0.1, 0.2], [3.4, 0.08, 1.0], '#a8c8e8', { a: 0.8 });
        }
      };
      return me;
    });

    Rigs.register('shellback_towboat', function (spec) {
      var me = { radius: 300, at: spec.p, kind: 'shellback_towboat' };
      me.draw = function (pen, t) {
        var sway = Math.sin(t * 0.3) * 14;
        var at = [spec.p[0] + sway, spec.p[1], spec.p[2]];
        var f = child(Rigs.frame(at, Math.PI + Math.sin(t * 0.3) * 0.2, 1), [0, 0, 0], Math.sin(t * 1.3) * 0.05, 0, Math.sin(t * 0.9) * 0.06);
        pen.part(f, 'rbox', [0, 0.8, 0], [7, 2.6, 20], '#c83a3a');
        pen.part(f, 'box', [0, 2.2, 0], [6.4, 0.3, 19], '#f2e8d0');
        pen.part(f, 'box', [0, 3.8, -4], [4.6, 3.0, 5], '#f4f1ea');
        pen.part(f, 'box', [0, 5.5, -4], [5.2, 0.4, 5.6], '#1a5fa8');
        pen.part(f, 'cyl', [0, 8, 3], [0.5, 12, 0.5], '#8a7458');
        pen.part(f, 'box', [0, 9, 5.5], [0.2, 7, 5], '#f8f4ea', { a: 0.95 });
        var bow = point(f, [0, 1.6, 10]);
        pen.rod(bow, [spec.p[0], spec.p[1] + 1.6, spec.p[2] + 80], 0.3, '#d8c8a0');
      };
      return me;
    });

    // --------------------------------------------------------- crabs
    Rigs.register('shellback_crab', function (spec, ctx) {
      var span = spec.span || 200, seed = spec.seed || 0;
      var me = { radius: span, at: spec.p, kind: 'shellback_crab', blocks: true, scare: -100 };
      me.event = function (kind, msg) { if (kind === 'shot' && msg && msg.from && Math.abs(msg.from[0] - spec.p[0]) < 60) me.scare = Rigs.clock(); };
      me.draw = function (pen, t) {
        var fast = t - me.scare < 3 ? 4 : 1;
        for (var i = 0; i < 6; i++) {
          var z = spec.p[2] + ((hash(i * 3.7 + seed) - 0.5) * span + Math.sin(t * 0.4 * fast + i) * 14 * fast);
          var f = Rigs.frame([spec.p[0], spec.p[1], z], 0, 1);
          var scuttle = Math.sin(t * 9 * fast + i) * 0.3;
          pen.part(f, 'box', [0, 0.5, 0], [2.2, 0.9, 1.8], i % 2 ? '#e8502a' : '#d8401a');
          pen.part(f, 'box', [0.4, 1.1, 1.0], [0.3, 0.5, 0.3], '#1a1a1a');
          pen.part(f, 'box', [-0.4, 1.1, 1.0], [0.3, 0.5, 0.3], '#1a1a1a');
          for (var l = -1; l <= 1; l += 2) {
            pen.part(f, 'box', [l * 1.4, 0.3, scuttle * l], [1.0, 0.25, 0.3], '#c83a1a');
            pen.part(f, 'box', [l * 1.2, 0.7, 1.2], [0.9, 0.7, 0.9], '#f05a2a', { ry: l * 0.4 });
          }
        }
      };
      return me;
    });

    Rigs.register('shellback_gulls', function (spec, ctx) {
      if (!global.Fauna) return null;
      return global.Fauna.Flock(spec, ctx, { kind: 'gull', n: spec.n || 6, mode: 'soar', r: spec.r || 60, alt: 16 });
    });

    // ------------------------------------------------------ temple
    Rigs.register('shellback_lantern', function (spec) {
      var me = { radius: 60, at: spec.p, kind: 'shellback_lantern' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, t * 0.2, 1);
        pen.part(f, 'box', [0, -1.5, 0], [0.3, 3, 0.3], '#5a4a32');
        // a nautilus: chambers spiralling out, glowing from inside
        for (var i = 0; i < 14; i++) {
          var a = i * 0.55, r = 0.8 + i * 0.42;
          pen.part(child(f, [0, -6.0, 0], 0, 0, a), 'box', [r, 0, 0], [0.7 + i * 0.12, 1.4 + i * 0.22, 2.6 + i * 0.1],
                   i % 2 ? '#ffe8d0' : '#ffd0b0', { m: 'neon', a: 0.75 });
        }
        pen.part(f, 'sph', [0, -6, 0], [7, 7, 4], '#ffd8a0', { m: 'neon', a: 0.25 + 0.1 * Math.sin(t * 2) });
      };
      return me;
    });

    Rigs.register('shellback_baby', function (spec) {
      var me = { radius: 30, at: spec.p, kind: 'shellback_baby', blocks: true };
      me.draw = function (pen, t) {
        var a = t * 0.5;
        var at = [spec.p[0] + Math.sin(a) * 3.4, spec.p[1] + 0.05, spec.p[2] + Math.cos(a) * 3.4];
        var f = Rigs.frame(at, a + Math.PI / 2, 1);
        pen.part(f, 'box', [0, 0.35, 0], [0.9, 0.5, 1.2], '#7a8a3a');
        pen.part(f, 'box', [0, 0.35, 0.8], [0.4, 0.35, 0.45], '#8aa04a');
        var flap = Math.sin(t * 8) * 0.5;
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.6, 0.25, 0.3], [0.6, 0.1, 0.3], '#8aa04a', { ry: s * flap });
      };
      return me;
    });

    // -------------------------------------------------------- the Hollow
    Rigs.register('shellback_anemone', function (spec) {
      var c = spec.c || '#5affd8', seed = spec.seed || 0;
      var me = { radius: 30, at: spec.p, kind: 'shellback_anemone' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, seed, 1);
        pen.part(f, 'cyl', [0, 0.5, 0], [1.8, 1.0, 1.8], '#8a3a6a');
        for (var i = 0; i < 9; i++) {
          var a = i * TAU / 9;
          var bend = 0.4 + Math.sin(t * 1.6 + i + seed) * 0.3;
          var tf = child(f, [Math.cos(a) * 0.5, 1.0, Math.sin(a) * 0.5], Math.cos(a) * bend, 0, -Math.sin(a) * bend);
          pen.part(tf, 'box', [0, 1.0, 0], [0.25, 2.0, 0.25], c, { m: 'neon', a: 0.85 });
          if (pen.near) pen.part(tf, 'sph', [0, 2.1, 0], [0.45, 0.45, 0.45], '#ffffff', { m: 'neon' });
        }
      };
      return me;
    });

    Rigs.register('shellback_drips', function (spec) {
      var me = { radius: 30, at: spec.p, kind: 'shellback_drips' };
      me.draw = function (pen, t) {
        for (var i = 0; i < 3; i++) {
          var ph = (t * 0.7 + i / 3) % 1;
          var fall = ph * ph * 9.6;
          var at = [spec.p[0] + (i - 1) * 1.4, spec.p[1] - fall, spec.p[2]];
          if (fall < 9.0) pen.part(Rigs.frame(at, 0, 1), 'sph', [0, 0, 0], [0.3, 0.5, 0.3], '#bfefff', { a: 0.8 });
          else pen.part(Rigs.frame([at[0], spec.p[1] - 9.15, at[2]], 0, 1), 'torus', [0, 0, 0], [(ph - 0.94) * 40, 0.06, (ph - 0.94) * 40], '#bfefff', { a: 0.5 });
        }
      };
      return me;
    });

    // --------------------------------------------------------- town
    Rigs.register('shellback_boat', function (spec) {
      var me = { radius: 40, at: spec.p, kind: 'shellback_boat' };
      me.draw = function (pen, t) {
        var f = child(Rigs.frame(spec.p, spec.yaw || 0, 1), [0, Math.sin(t * 1.1) * 0.15, 0], Math.sin(t * 0.8) * 0.03, 0, Math.sin(t * 1.3) * 0.05);
        pen.part(f, 'rbox', [0, 0.4, 0], [5, 2.2, 14], spec.c || '#c83a3a');
        pen.part(f, 'box', [0, 1.55, 0], [4.4, 0.2, 13.4], '#f2e8d0');
        pen.part(f, 'box', [0, 1.7, 2], [4.4, 0.4, 0.8], '#8a7458');
        pen.part(f, 'cyl', [0, 5, -1], [0.4, 8, 0.4], '#8a7458');
        pen.part(f, 'box', [0, 6, 0.8], [0.15, 5, 3.4], '#f8f4ea');
      };
      return me;
    });

    Rigs.register('shellback_fish', function (spec) {
      var W = spec.w || 9, seed = spec.seed || 0;
      var me = { radius: 20, at: spec.p, kind: 'shellback_fish' };
      me.draw = function (pen, t) {
        for (var i = 0; i < 6; i++) {
          var x = -W / 2 + (i + 0.5) * W / 6;
          var f = child(Rigs.frame([spec.p[0] + x, spec.p[1], spec.p[2]], 0, 1), [0, 0, 0], Math.sin(t * 2.3 + i + seed) * 0.25, 0, 0);
          pen.part(f, 'box', [0, -0.4, 0], [0.06, 0.8, 0.06], '#d8c8a0');
          pen.part(f, 'box', [0, -1.6, 0], [0.5, 1.8, 0.3], i % 2 ? '#c8d0d8' : '#d8b878', { m: 'metal' });
          pen.part(f, 'box', [0, -2.7, 0], [0.9, 0.5, 0.1], '#a8b0b8');
        }
      };
      return me;
    });

    Rigs.register('shellback_spill', function (spec) {
      var H = spec.h || 6;
      var me = { radius: 20, at: spec.p, kind: 'shellback_spill' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        pen.part(f, 'box', [0, -H / 2, 0], [0.5 + Math.sin(t * 9) * 0.05, H, 0.5], '#bfe8ff', { a: 0.6 });
        for (var i = 0; i < 4; i++) {
          var ph = (t * 1.2 + i / 4) % 1;
          pen.part(f, 'sph', [Math.sin(i * 2) * ph, -H + ph * 1.2, Math.cos(i * 2) * ph], [0.6, 0.4, 0.6], '#e8f8ff', { a: 0.6 * (1 - ph) });
        }
      };
      return me;
    });

    Rigs.register('shellback_kelp', function (spec) {
      var W = spec.w || 12;
      var me = { radius: 20, at: spec.p, kind: 'shellback_kelp' };
      me.draw = function (pen, t) {
        for (var i = 0; i < 7; i++) {
          var x = spec.p[0] + (hash(i * 2.2) - 0.5) * (W - 3), z = spec.p[2] + (hash(i * 4.1) - 0.5) * (W - 3);
          var seg = Rigs.frame([x, spec.p[1] + 0.2, z], i, 1);
          for (var s = 0; s < 4; s++) {
            seg = child(seg, [0, s ? 1.1 : 0, 0], Math.sin(t * 1.3 + i + s * 0.7) * 0.25, 0, Math.cos(t * 1.1 + i) * 0.2);
            pen.part(seg, 'box', [0, 0.55, 0], [0.7, 1.1, 0.12], s % 2 ? '#3a8a4a' : '#4a9a3a');
          }
        }
      };
      return me;
    });

    Rigs.register('shellback_palm', function (spec) {
      var seed = spec.seed || 0;
      var me = { radius: 30, at: spec.p, kind: 'shellback_palm' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, seed, 1);
        pen.part(f, 'sph', [0, 0.4, 0], [2.4, 1.6, 2.4], '#6a5a32');
        for (var i = 0; i < 7; i++) {
          var a = i * TAU / 7 + seed;
          var droop = 0.5 + Math.sin(t * 1.4 + i + seed) * 0.12;
          var fr = child(f, [0, 0.6, 0], 0, a, 0);
          var leaf = child(fr, [0, 0, 0], -0.2 + droop, 0, 0);
          pen.part(leaf, 'box', [0, 0, 3.4], [2.0, 0.2, 6.8], '#3a9a3a');
          var tip = child(leaf, [0, 0, 6.6], droop * 0.8, 0, 0);
          pen.part(tip, 'box', [0, 0, 1.6], [1.4, 0.2, 3.2], '#4aaa42');
        }
        pen.part(f, 'sph', [0.8, -0.6, 0.4], [0.9, 0.9, 0.9], '#6a4a2a');
        pen.part(f, 'sph', [-0.6, -0.7, -0.5], [0.9, 0.9, 0.9], '#6a4a2a');
      };
      return me;
    });

    Rigs.register('shellback_sail', function (spec) {
      var W = spec.w || 10, c = spec.c || '#ff7a6a', seed = spec.seed || 0;
      var me = { radius: 20, at: spec.p, kind: 'shellback_sail' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        for (var i = 0; i < 4; i++) {
          var belly = Math.sin(t * 2.1 + seed + i * 0.6) * 0.35 + 0.25;
          var strip = child(f, [-W / 2 + (i + 0.5) * W / 4, 0, 0], belly, 0, 0);
          pen.part(strip, 'box', [0, -0.1, -2.6], [W / 4 + 0.05, 0.12, 5.2], i % 2 ? c : '#f8f4ea');
        }
      };
      return me;
    });

    Rigs.register('shellback_chimes', function (spec, ctx) {
      var me = { radius: 30, at: spec.p, kind: 'shellback_chimes', rang: -10 };
      me.update = function (dt, t) {
        var v = ctx.viewer ? ctx.viewer() : null;
        if (v && dist(v.eye, spec.p) < 30 && t - me.rang > 4 && Math.sin(t * 0.7) > 0.6) {
          me.rang = t; if (ctx.sound) ctx.sound('br_shellback_chime', spec.p, 1.2);
        }
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < 9; i++) {
          var x = (i - 4) * 2.6;
          var f = child(Rigs.frame([spec.p[0] + x, spec.p[1], spec.p[2]], 0, 1), [0, 0, 0], Math.sin(t * 2.2 + i) * 0.25, 0, Math.cos(t * 1.7 + i) * 0.2);
          pen.part(f, 'box', [0, -1.6, 0], [0.06, 3.2, 0.06], '#d8c8a0');
          for (var s = 0; s < 3; s++) {
            pen.part(f, 'sph', [0, -1.2 - s * 1.0, 0], [0.8, 0.6, 0.3], ['#ffd8c8', '#ffffff', '#ffc8a0'][s]);
          }
        }
      };
      return me;
    });

    Rigs.register('shellback_sigh', function (spec, ctx) {
      var me = { radius: 600, at: spec.p, kind: 'shellback_sigh', on: 0 };
      me.update = function (dt) {
        var st = ctx.round ? ctx.round() : null;
        me.on = approach(me.on, st && st.sudden ? 1 : 0, 0.6, dt);
      };
      me.draw = function (pen, t) {
        if (me.on < 0.02) return;
        for (var i = 0; i < 24; i++) {
          var ph = (t * 0.5 + hash(i)) % 1;
          var x = spec.p[0] + (hash(i * 3.1) - 0.5) * 60, z = spec.p[2] + (hash(i * 5.3) - 0.5) * 30;
          var s = 1.5 + hash(i) * 3 + ph * 2;
          pen.part(Rigs.frame([x, -1 + ph * 3, z], 0, 1), 'sph', [0, 0, 0], [s, s * 0.6, s], '#e8f8ff', { a: 0.6 * me.on * (1 - ph) });
        }
      };
      return me;
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, TAU2 = K.TAU;
    var seg = K.seg, lerp = K.lerp, outCubic = K.outCubic, outBack = K.outBack, inOut = K.inOut;
    var dot = K.dot, additive = K.additive, fitSize = K.fitSize, between = K.between;

    Intro.register('br_shellback', {
      tagline: 'The ground beneath you is swimming.',
      accent: '#3ad4c0',
      cues: [[0.1, 'br_shellback_bubbles', 0.6], [0.7, 'br_shellback_whoosh', 0.9], [2.4, 'br_shellback_splash', 0.8],
             [3.0, 'br_gull', 0.5], [4.2, 'br_shellback_bellow', 0.7], [5.0, 'br_shellback_chime', 0.5]],
      shakes: [[0.9, 5, 0.6]],
      tagY: 846, tagAt: 4.3,
      setup: function (r) {
        var d = { motes: [], fish: [], bubbles: [], huts: [], gulls: [] };
        for (var i = 0; i < 90; i++) d.motes.push({ x: r() * VW, y: r() * VH, s: between(r, 1, 3), v: between(r, 6, 20) });
        for (i = 0; i < 26; i++) d.fish.push({ x: r() * VW, y: between(r, 200, 800), s: between(r, 0.6, 1.4), ph: r() * 6 });
        for (i = 0; i < 70; i++) d.bubbles.push({ x: r() * VW, y: between(r, 300, 1200), s: between(r, 3, 10), v: between(r, 200, 500) });
        for (i = 0; i < 14; i++) d.huts.push({ x: between(r, 360, 1240), c: ['#4ad8d8', '#ff7a6a', '#f2e25a', '#ff9ad8'][i % 4], w: between(r, 36, 60) });
        for (i = 0; i < 6; i++) d.gulls.push({ x: r() * VW, y: between(r, 80, 300), ph: r() * 6, v: between(r, 60, 120) });
        return d;
      },
      draw: function (ctx, t, d) {
        var rise = inOut(seg(t, 2.0, 3.0));     // 0 under the sea, 1 above it
        var water = lerp(-120, 690, rise);        // where the surface is on screen
        // ---- above: the sky, the sea, the town on the shell, the head
        if (rise > 0) {
          var sky = ctx.createLinearGradient(0, 0, 0, water);
          sky.addColorStop(0, '#3a9ae8'); sky.addColorStop(1, '#dcf4ff');
          ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, Math.max(0, water));
          ctx.fillStyle = '#fffbe8'; ctx.beginPath(); ctx.arc(1180, 190, 50, 0, TAU2); ctx.fill();
          additive(ctx, function () { dot(ctx, '#fff4c0', 1180, 190, 260, 0.55); dot(ctx, '#ffffff', 1180, 190, 70, 0.8); });
          // the shell: a dome of terraces, amber and brown, the town on it
          var sy = water + 10;
          for (var k = 0; k < 8; k++) {
            var w = 1300 * Math.sqrt(1 - Math.pow(k / 8.6, 2)) - k * 30, y = sy - (k + 1) * 30;
            ctx.fillStyle = k % 2 ? '#b8903e' : '#7a5a2a';
            K.roundRect(ctx, 800 - w / 2, y, w, 32, 12); ctx.fill();
            ctx.fillStyle = 'rgba(60,40,10,0.35)';
            for (var c = 0; c < w / 60; c++) ctx.fillRect(800 - w / 2 + c * 60 + (k % 2) * 30, y, 3, 30);
          }
          d.huts.forEach(function (hu, i) {
            var lvl = 1 + (i * 3) % 6, y = sy - (lvl + 1) * 30;
            var x = hu.x;
            if (Math.abs(x - 800) > (1300 * Math.sqrt(1 - Math.pow(lvl / 8.6, 2)) - lvl * 30) / 2 - 30) return;
            ctx.fillStyle = '#f4f1ea'; ctx.fillRect(x - hu.w / 2, y - 34, hu.w, 34);
            ctx.fillStyle = hu.c; ctx.fillRect(x - hu.w / 2 - 4, y - 42, hu.w + 8, 10);
            ctx.fillStyle = '#2a5a7a'; ctx.fillRect(x - 6, y - 24, 12, 12);
          });
          // the temple on top, its lantern glowing
          ctx.fillStyle = '#ff7a6a'; ctx.fillRect(700, sy - 8 * 30 - 46, 200, 46);
          ctx.fillStyle = '#ff8aa8'; ctx.beginPath(); ctx.ellipse(800, sy - 8 * 30 - 46, 70, 34, 0, Math.PI, TAU2); ctx.fill();
          additive(ctx, function () { dot(ctx, '#ffe8c0', 800, sy - 8 * 30 - 26, 40, 0.6 + 0.3 * Math.sin(t * 3)); });
          // the head, out of the sea on the right, turning to look at us
          var turn = inOut(seg(t, 3.2, 4.6));
          var hx = 1360 - turn * 40, hy = water - 150;
          ctx.fillStyle = '#5e8a3e';
          ctx.beginPath(); ctx.moveTo(1240, water + 5); ctx.lineTo(1300, hy + 40); ctx.lineTo(1420, hy + 30); ctx.lineTo(1480, water + 5); ctx.fill();
          ctx.save(); ctx.translate(hx, hy); ctx.rotate(-0.08 + turn * 0.14);
          ctx.fillStyle = '#5e8a3e'; K.roundRect(ctx, -110 + turn * 30, -70, 200, 120, 40); ctx.fill();
          ctx.fillStyle = '#c8b070'; K.roundRect(ctx, -132 + turn * 46, -20, 70, 44, 14); ctx.fill();
          ctx.fillStyle = '#3e6a2a'; ctx.fillRect(-60 + turn * 30, -70, 110, 14);
          // the eye: open, then a slow blink at us
          var blink = seg(t, 4.6, 4.9) * (1 - seg(t, 5.1, 5.4));
          var ex = -40 + turn * 40;
          ctx.fillStyle = '#1a1a12'; ctx.beginPath(); ctx.ellipse(ex, -24, 20, 22 * (1 - blink * 0.95), 0, 0, TAU2); ctx.fill();
          if (blink < 0.6) { ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(ex - 6, -32, 6, 0, TAU2); ctx.fill(); }
          ctx.fillStyle = '#3e6a2a'; ctx.fillRect(ex - 24, -48, 48, 10 + blink * 26);
          ctx.restore();
          // gulls
          ctx.fillStyle = '#ffffff';
          d.gulls.forEach(function (g) {
            var x = (g.x + t * g.v) % (VW + 200) - 100, y = g.y + Math.sin(t * 2 + g.ph) * 10, fl = Math.sin(t * 8 + g.ph) * 8;
            ctx.beginPath(); ctx.moveTo(x - 14, y - fl); ctx.quadraticCurveTo(x - 6, y - 6, x, y); ctx.quadraticCurveTo(x + 6, y - 6, x + 14, y - fl); ctx.lineTo(x, y + 3); ctx.fill();
          });
        }
        // ---- the sea itself, below the surface line
        var deep = ctx.createLinearGradient(0, Math.max(0, water), 0, VH);
        deep.addColorStop(0, '#1fb0b8'); deep.addColorStop(0.5, '#1a5fa8'); deep.addColorStop(1, '#0a2a5a');
        ctx.fillStyle = deep; ctx.fillRect(0, Math.max(0, water), VW, VH);
        additive(ctx, function () {
          // rays of light slanting down through the water
          for (var r2 = 0; r2 < 7; r2++) {
            var rx = 200 + r2 * 210 + Math.sin(t * 0.6 + r2) * 30;
            ctx.fillStyle = 'rgba(180,240,255,' + (0.07 * (1 - rise * 0.6)) + ')';
            ctx.beginPath(); ctx.moveTo(rx, Math.max(0, water)); ctx.lineTo(rx + 60, Math.max(0, water));
            ctx.lineTo(rx + 260, VH); ctx.lineTo(rx + 120, VH); ctx.fill();
          }
        });
        d.motes.forEach(function (m) {
          var y = (m.y - t * m.v) % VH; if (y < water) return;
          ctx.fillStyle = 'rgba(220,250,255,0.4)'; ctx.fillRect(m.x, y < 0 ? y + VH : y, m.s, m.s);
        });
        // ---- the flipper sweeping past, under the surface
        var sw = seg(t, 0.1, 2.4);
        if (sw > 0 && sw < 1) {
          var fx = lerp(VW + 700, -900, inOut(sw)), fy = Math.max(water, 0) + 330 + Math.sin(sw * 3) * 40;
          ctx.save(); ctx.translate(fx, fy); ctx.rotate(-0.25 + sw * 0.5);
          ctx.fillStyle = '#3e6a2a';
          ctx.beginPath(); ctx.moveTo(-500, -60); ctx.quadraticCurveTo(0, -170, 520, -40); ctx.quadraticCurveTo(300, 90, -500, 80); ctx.fill();
          ctx.fillStyle = '#5e8a3e';
          for (var p = 0; p < 9; p++) { ctx.fillRect(-380 + p * 90, -70 + Math.abs(p - 4) * 8, 60, 40); }
          ctx.fillStyle = '#c8d8a0'; ctx.fillRect(-500, 60, 900, 14);
          ctx.restore();
          // fish scattering in its wake
          d.fish.forEach(function (f, i) {
            var flee = Math.max(0, sw - 0.3) * 600;
            var x = f.x + (i % 2 ? -flee : flee) * 0.5, y = f.y + Math.sin(t * 3 + f.ph) * 10 - flee * 0.2;
            if (y < water) return;
            ctx.fillStyle = i % 3 ? '#ffd23a' : '#ff8a3a';
            ctx.beginPath(); ctx.ellipse(x, y, 14 * f.s, 6 * f.s, 0, 0, TAU2); ctx.fill();
            ctx.beginPath(); ctx.moveTo(x - 12 * f.s, y); ctx.lineTo(x - 22 * f.s, y - 7 * f.s); ctx.lineTo(x - 22 * f.s, y + 7 * f.s); ctx.fill();
          });
        }
        // ---- bubbles rushing up as we rise; the surface line itself
        d.bubbles.forEach(function (bb) {
          var y = bb.y - t * bb.v * (0.5 + rise);
          if (y < water || y > VH) return;
          ctx.strokeStyle = 'rgba(230,250,255,0.6)'; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.arc(bb.x, y, bb.s, 0, TAU2); ctx.stroke();
        });
        if (water > 0 && water < VH) {
          ctx.fillStyle = 'rgba(255,255,255,0.75)';
          ctx.beginPath(); ctx.moveTo(0, water);
          for (var x = 0; x <= VW; x += 40) ctx.lineTo(x, water + Math.sin(x * 0.02 + t * 3) * 6);
          ctx.lineTo(VW, water + 8); ctx.lineTo(0, water + 8); ctx.fill();
        }
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'Shellback').toUpperCase();
        // a scute of the shell rising out of the sea with the name carved in it
        var k = outBack(seg(t, 3.4, 4.3), 1.3);
        if (k <= 0) return;
        var cx = 800, cy = lerp(1000, 200, k), W = 620, H = 190;
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(K.wobble(t, 4.3, 0.03, 8, 2.5));
        ctx.fillStyle = '#7a5a2a';
        ctx.beginPath();
        ctx.moveTo(-W / 2, 0); ctx.lineTo(-W / 2 + 70, -H / 2); ctx.lineTo(W / 2 - 70, -H / 2);
        ctx.lineTo(W / 2, 0); ctx.lineTo(W / 2 - 70, H / 2); ctx.lineTo(-W / 2 + 70, H / 2); ctx.closePath(); ctx.fill();
        ctx.fillStyle = '#b8903e';
        ctx.beginPath();
        ctx.moveTo(-W / 2 + 18, 0); ctx.lineTo(-W / 2 + 80, -H / 2 + 14); ctx.lineTo(W / 2 - 80, -H / 2 + 14);
        ctx.lineTo(W / 2 - 18, 0); ctx.lineTo(W / 2 - 80, H / 2 - 14); ctx.lineTo(-W / 2 + 80, H / 2 - 14); ctx.closePath(); ctx.fill();
        ctx.strokeStyle = 'rgba(70,50,20,0.4)'; ctx.lineWidth = 3;
        for (var r = 1; r < 4; r++) {
          ctx.beginPath(); ctx.ellipse(0, 0, W * 0.12 * r, H * 0.12 * r, 0, 0, TAU2); ctx.stroke();
        }
        var size = fitSize(ctx, name, 'bold #px ' + K.HEAVY, 92, W - 150, 0.08);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = 'rgba(255,240,200,0.5)'; K.spaced(ctx, name, 2, 6, size * 0.08);
        ctx.fillStyle = '#3a2810'; K.spaced(ctx, name, 0, 3, size * 0.08);
        // barnacles on its rim, water still running off it
        ctx.fillStyle = '#efe9dc';
        [[-W / 2 + 60, -60], [W / 2 - 50, 50], [-W / 2 + 90, 70], [W / 2 - 90, -70]].forEach(function (bc) {
          ctx.beginPath(); ctx.arc(bc[0], bc[1], 12, 0, TAU2); ctx.fill();
        });
        var drip = seg(t, 4.0, 6.0);
        ctx.fillStyle = 'rgba(200,240,255,0.7)';
        for (var dr = 0; dr < 9; dr++) {
          var dx = -W / 2 + 90 + dr * (W - 180) / 8, dy = H / 2 - 10 + ((drip * 3 + dr * 0.37) % 1) * 120;
          ctx.fillRect(dx, dy, 3, 10);
        }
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
    Thumbs.registerWorld('br_shellback', {
      camera: [[-58, 34, 56], [4, 6, -6], 50],
      sky: { top: '#3a9ae8', horizon: '#dcf4ff', sun: [0.35, 0.72, 0.45], clouds: 0.5, tint: '#ffffff' },
      build: function (parts, k) {
        k.box([0, -1.4, 0], [400, 0.4, 400], '#1a86c8', { m: 'glass', a: 0.85 });
        // the shell: terraces of scutes, amber and brown
        var cols = ['#7a5a2a', '#b8903e', '#8a6a32', '#c8a040', '#7a5a2a', '#b8903e'];
        for (var lv = 0; lv < 6; lv++) {
          var rx = 46 - lv * 7, rz = 36 - lv * 5;
          k.box([0, lv * 2 + 1 - 1.2, 0], [rx * 2, 2, rz * 2], cols[lv], { st: 1 });
          for (var c = -2; c <= 2; c++) k.box([c * 9 + (lv % 2) * 4.5, lv * 2 + 0.81, rz - 0.4], [0.5, 0.1, 0.8], '#4a3010');
        }
        k.box([0, -1.0, 0], [100, 1.2, 80], '#5e4622');
        // the temple on the summit
        k.box([0, 14.6, 0], [18, 6, 12], '#ff7a6a', { st: 1 });
        k.shape('hemi', [0, 19.6, 0], [10, 6, 8], '#ff8aa8');
        // huts on the terraces
        [[-24, 12, 2, '#4ad8d8'], [-12, 22, 4, '#ff7a6a'], [20, 14, 4, '#f2e25a'], [28, -6, 2, '#ff9ad8'],
         [-30, -10, 2, '#4ad8d8'], [10, 26, 2, '#ff7a6a']].forEach(function (hu) {
          k.box([hu[0], hu[2] + 2, hu[1]], [5, 4, 5], '#f4f1ea');
          k.box([hu[0], hu[2] + 4.4, hu[1]], [6, 0.8, 6], hu[3], { st: 1 });
        });
        // barnacles
        [[-16, 4], [16, 20], [-36, 20], [34, 10]].forEach(function (bn) { k.shape('cyl', [bn[0], 2.4, bn[1]], [3, 2, 3], '#efe9dc'); });
        // the head, out of the sea past the rim
        k.box([0, 6, -50], [16, 22, 14], '#5e8a3e', { r: [-0.4, 0, 0] });
        k.box([2, 20, -56], [20, 14, 24], '#6a9a4a', { r: [0, 0.5, 0] });
        k.box([2, 15, -56], [18, 5, 22], '#d8d098', { r: [0, 0.5, 0] });
        k.box([-6, 18, -66], [12, 7, 8], '#c8b070', { r: [0, 0.5, 0] });
        k.shape('sph', [-8, 23, -58], [5, 5.6, 5], '#c8a040');
        k.shape('sph', [-8.8, 23, -58.6], [4, 4.6, 4], '#1a1a12');
        k.shape('sph', [-10.2, 24.4, -59.6], [1.4, 1.4, 1.4], '#ffffff', { m: 'neon' });
        // a flipper sweeping past
        k.box([-56, 0, -18], [30, 2, 12], '#5e8a3e', { r: [0, 0.4, 0.1] });
        // a blue runner on the terraces with red's flag, red after him
        k.player(-14, 8, 2.4, { y: 6, anim: 'run', time: 0.3, holding: flagItem('#c4281c'), wear: cap('#0d69ac') });
        k.player(-30, 20, 2.0, { y: 2, anim: 'run', time: 0.7, wear: cap('#c4281c') });
        k.tracer([-29.4, 6.6, 19.4], [-14.6, 10.4, 8.4]);
      }
    });
  }
})(window);
