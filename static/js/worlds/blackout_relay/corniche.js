/* Corniche Grand Prix -- race day on the Riviera: its moving scenery, its
   painted signs, its arrival scene and its world-page picture.

   Rigs (app/game/maps/relay/corniche.py places them)
     corniche_racers     the field streaming round the outside of town behind
                         the catch fences, screaming as they pass you
     corniche_bridgecar  cars flat out over the bridge across the middle
     corniche_tunnelcar  a car blasting through the road tunnel now and then
     corniche_crew       a pit crew changing four tyres in two seconds
     corniche_marshal    a marshal with his flags: yellow, waved; chequered
                         when the clock runs out; green behind the safety car
     corniche_safety     the safety car, out on the straight in sudden death
     corniche_crowd      the grandstand, doing the wave, on its feet for a
                         capture
     corniche_heli       the television helicopter circling
     corniche_seaplane   a seaplane coming in to land in the harbour
     corniche_screen     the giant screen beside the stand
     corniche_podium     champagne spraying and confetti at a capture
     corniche_trophy     the trophy on the podium, lit in the colour of the
                         team that has captured more since you came
     corniche_dog        a small dog in a very small kart, lapping the square
     corniche_palm       palms in the sea breeze
     corniche_flags      flags on poles along the track
     corniche_beacon     the lighthouses' turning lamps
     corniche_bob        yachts riding at their moorings, masts and pennants
     corniche_chandelier the ballrooms' chandeliers
     corniche_gulls      gulls over the harbour
     corniche_waiter     waiters with their trays between the cafe tables,
                         ducking when shots go off
     corniche_paparazzo  a photographer in dark glasses who swings round on
                         whoever is carrying a flag and fires his flash at
                         them, and goes wild for a capture (easter egg)
     corniche_scooter    scooters buzzing along the upper road
     corniche_fireworks  fireworks over the harbour for a capture
     corniche_cablecar   the cable car up the mountain behind town
     corniche_tyre       a tyre loose in town, bouncing down the steps
                         from the villas to the upper road (easter egg)
     corniche_bunting    bunting strung between the lamps
     corniche_blimp      the sponsor's airship circling the bay */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var RED = '#c4281c', BLUE = '#0d69ac';
  var LIVERIES = [['#e83a2a', '#f2f2f2'], ['#2a6ad8', '#ffd23a'], ['#f2f2f2', '#1a1a1a'],
                  ['#ffd23a', '#1a1a1a'], ['#2ab84a', '#f2f2f2'], ['#ff8a2a', '#2a6ad8'],
                  ['#8a3aff', '#ffffff'], ['#1a1a1a', '#e83a2a']];

  // ================================================================ decals
  var T = global.Textures;
  if (T && T.registerPainter) {
    T.registerPainter('corniche_timing', function (ctx) {
      ctx.fillStyle = '#0a1420'; ctx.fillRect(0, 0, 128, 128);
      ctx.font = 'bold 13px monospace'; ctx.textAlign = 'left';
      var names = ['RED  1:12.4', 'BLU  1:12.9', 'VEL  1:13.1', 'AZU  1:13.6', 'RIV  1:14.0', 'SPD  1:14.2'];
      for (var i = 0; i < names.length; i++) {
        ctx.fillStyle = i === 0 ? '#ff6a54' : (i === 1 ? '#63c0ff' : '#ffd23a');
        ctx.fillText((i + 1) + ' ' + names[i], 6, 20 + i * 18);
      }
    });
    T.registerPainter('corniche_window', function (ctx) {
      ctx.fillStyle = '#f6ecd8'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#3a5a7a';
      ctx.beginPath(); ctx.moveTo(24, 124); ctx.lineTo(24, 50); ctx.arc(64, 50, 40, Math.PI, 0); ctx.lineTo(104, 124); ctx.fill();
      ctx.strokeStyle = '#e8c050'; ctx.lineWidth = 5; ctx.stroke();
      ctx.fillStyle = 'rgba(255,240,200,0.5)'; ctx.fillRect(30, 60, 30, 50);
      ctx.strokeStyle = '#f6ecd8'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(64, 12); ctx.lineTo(64, 124); ctx.moveTo(24, 80); ctx.lineTo(104, 80); ctx.stroke();
    });
    T.registerPainter('corniche_shutter', function (ctx) {
      ctx.fillStyle = '#2a4a6a'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#4a8a5a'; ctx.fillRect(0, 0, 40, 128); ctx.fillRect(88, 0, 40, 128);
      ctx.fillStyle = 'rgba(0,0,0,0.3)';
      for (var y = 6; y < 128; y += 10) { ctx.fillRect(4, y, 32, 3); ctx.fillRect(92, y, 32, 3); }
      ctx.fillStyle = 'rgba(255,255,255,0.4)'; ctx.fillRect(48, 10, 32, 40);
      ctx.fillStyle = '#c4603a'; ctx.fillRect(40, 110, 48, 18);
      ctx.fillStyle = '#ff5a8a'; for (var f = 0; f < 4; f++) { ctx.beginPath(); ctx.arc(48 + f * 11, 106, 5, 0, TAU); ctx.fill(); }
    });
    T.registerPainter('corniche_door', function (ctx) {
      ctx.fillStyle = '#3a2a1a'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#e8c050'; ctx.lineWidth = 6; ctx.strokeRect(10, 10, 108, 118);
      ctx.beginPath(); ctx.moveTo(64, 10); ctx.lineTo(64, 128); ctx.stroke();
      ctx.fillStyle = '#e8c050'; ctx.fillRect(54, 64, 6, 10); ctx.fillRect(68, 64, 6, 10);
    });
    T.registerPainter('corniche_rose', function (ctx) {
      ctx.fillStyle = '#f4efe4'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#2a4a8a'; ctx.beginPath(); ctx.arc(64, 64, 58, 0, TAU); ctx.fill();
      var cols = ['#e83a2a', '#ffd23a', '#3a8ae8', '#2ab84a'];
      for (var i = 0; i < 12; i++) {
        var a = i * TAU / 12;
        ctx.fillStyle = cols[i % 4];
        ctx.beginPath(); ctx.arc(64 + Math.cos(a) * 36, 64 + Math.sin(a) * 36, 12, 0, TAU); ctx.fill();
      }
      ctx.fillStyle = '#ffd23a'; ctx.beginPath(); ctx.arc(64, 64, 14, 0, TAU); ctx.fill();
      ctx.strokeStyle = '#e8dcc0'; ctx.lineWidth = 4;
      for (var j = 0; j < 12; j++) {
        var b = j * TAU / 12 + TAU / 24;
        ctx.beginPath(); ctx.moveTo(64, 64); ctx.lineTo(64 + Math.cos(b) * 58, 64 + Math.sin(b) * 58); ctx.stroke();
      }
      ctx.beginPath(); ctx.arc(64, 64, 58, 0, TAU); ctx.stroke();
    });
    T.registerPainter('corniche_painting', function (ctx) {
      // a gilt frame round the bay at noon: sea, sky, a red car on the corniche
      ctx.fillStyle = '#c8a040'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#8a6a20'; ctx.fillRect(8, 8, 112, 112);
      var g = ctx.createLinearGradient(0, 14, 0, 70);
      g.addColorStop(0, '#5aa8e8'); g.addColorStop(1, '#d8ecff');
      ctx.fillStyle = g; ctx.fillRect(14, 14, 100, 56);
      ctx.fillStyle = '#c8b894'; ctx.beginPath(); ctx.moveTo(14, 70); ctx.lineTo(40, 34); ctx.lineTo(62, 52);
      ctx.lineTo(86, 28); ctx.lineTo(114, 58); ctx.lineTo(114, 70); ctx.fill();
      ctx.fillStyle = '#1f8fd8'; ctx.fillRect(14, 70, 100, 44);
      ctx.fillStyle = '#f2b48a'; ctx.fillRect(22, 60, 10, 10); ctx.fillStyle = '#f2d36a'; ctx.fillRect(34, 56, 9, 14);
      ctx.fillStyle = '#e8a0a0'; ctx.fillRect(45, 61, 10, 9); ctx.fillStyle = '#c4603a'; ctx.fillRect(21, 58, 35, 3);
      ctx.fillStyle = '#f8f8f4'; ctx.fillRect(70, 86, 22, 6); ctx.fillRect(76, 80, 10, 6);
      ctx.fillStyle = '#e83a2a'; ctx.fillRect(30, 100, 26, 6);
      ctx.fillStyle = '#1a1a1e'; ctx.fillRect(32, 105, 6, 4); ctx.fillRect(48, 105, 6, 4);
    });
    T.registerPainter('corniche_rack', function (ctx) {
      // wine racks: bottle ends in their diamonds
      ctx.fillStyle = '#4a3020'; ctx.fillRect(0, 0, 128, 128);
      var cols = ['#2a4a2a', '#5a1a24', '#3a2a1a', '#2a3a1a'];
      for (var y = 0; y < 8; y++) {
        for (var x = 0; x < 8; x++) {
          ctx.fillStyle = '#6a4a2a'; ctx.fillRect(x * 16, y * 16, 16, 2); ctx.fillRect(x * 16, y * 16, 2, 16);
          ctx.fillStyle = cols[(x * 3 + y * 5) % cols.length];
          ctx.beginPath(); ctx.arc(x * 16 + 9, y * 16 + 9, 5, 0, TAU); ctx.fill();
          ctx.fillStyle = 'rgba(255,255,255,0.25)'; ctx.fillRect(x * 16 + 7, y * 16 + 6, 2, 2);
        }
      }
    });
    T.registerPainter('corniche_floor', function (ctx) {
      for (var y = 0; y < 8; y++) {
        for (var x = 0; x < 8; x++) {
          ctx.fillStyle = (x + y) % 2 ? '#f2ece0' : '#1a1a1e';
          ctx.fillRect(x * 16, y * 16, 16, 16);
        }
      }
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    GA.register('br_corniche_engine', function (vol) {
      // a car going by flat out: a scream that drops as it passes
      this.tone({ type: 'sawtooth', freq: 620, freqEnd: 340, dur: 0.9, gain: 0.06 * vol });
      this.tone({ type: 'square', freq: 1240, freqEnd: 680, dur: 0.8, gain: 0.02 * vol });
      this.noise({ filter: 'bandpass', freq: 2200, freqEnd: 900, dur: 0.8, gain: 0.04 * vol });
    });
    GA.register('br_corniche_cheer', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1400, freqEnd: 1000, dur: 2.2, gain: 0.08 * vol });
      for (var i = 0; i < 6; i++) {
        this.later(i * 160, function () { this.tone({ type: 'triangle', freq: 500 + Math.random() * 600, dur: 0.18, gain: 0.015 * vol }); });
      }
    });
    GA.register('br_corniche_pop', function (vol) {
      this.noise({ filter: 'highpass', freq: 3000, dur: 0.06, gain: 0.12 * vol });
      this.tone({ type: 'sine', freq: 900, freqEnd: 300, dur: 0.12, gain: 0.05 * vol });
      this.later(80, function () { this.noise({ filter: 'highpass', freq: 5000, freqEnd: 2000, dur: 1.2, gain: 0.04 * vol }); });
    });
    GA.register('br_corniche_rotor', function (vol) {
      for (var i = 0; i < 8; i++) {
        this.later(i * 90, function () { this.noise({ filter: 'lowpass', freq: 300, dur: 0.06, gain: 0.07 * vol }); });
      }
    });
    GA.register('br_corniche_gun', function (vol) {
      for (var i = 0; i < 4; i++) {
        this.later(i * 120, function () { this.noise({ filter: 'bandpass', freq: 3000, dur: 0.09, gain: 0.06 * vol }); });
      }
    });
    GA.register('br_corniche_yip', function (vol) {
      this.tone({ type: 'triangle', freq: 900, freqEnd: 1400, dur: 0.08, gain: 0.05 * vol });
      this.later(110, function () { this.tone({ type: 'triangle', freq: 1000, freqEnd: 1500, dur: 0.08, gain: 0.05 * vol }); });
    });
    GA.register('br_corniche_light', function (vol) {
      this.tone({ type: 'square', freq: 880, dur: 0.18, gain: 0.04 * vol });
    });
    GA.register('br_corniche_moped', function (vol) {
      // a scooter buzzing by
      this.tone({ type: 'sawtooth', freq: 190, freqEnd: 150, dur: 0.9, gain: 0.035 * vol });
      this.tone({ type: 'square', freq: 380, freqEnd: 300, dur: 0.9, gain: 0.012 * vol });
    });
    GA.register('br_corniche_bang', function (vol) {
      // a firework bursting over the bay, and its crackle
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 120, dur: 0.7, gain: 0.12 * vol });
      this.later(90, function () { this.noise({ filter: 'highpass', freq: 3000, freqEnd: 1500, dur: 0.9, gain: 0.03 * vol }); });
    });
    GA.register('br_corniche_click', function (vol) {
      // a camera's shutter and the whine of its flash
      this.noise({ filter: 'highpass', freq: 4000, dur: 0.03, gain: 0.05 * vol });
      this.tone({ type: 'sine', freq: 2600, freqEnd: 5200, dur: 0.25, gain: 0.012 * vol });
    });
    GA.register('br_corniche_boing', function (vol) {
      // a loose tyre hitting a step
      this.tone({ type: 'sine', freq: 140, freqEnd: 90, dur: 0.18, gain: 0.08 * vol });
      this.noise({ filter: 'lowpass', freq: 400, dur: 0.08, gain: 0.04 * vol });
    });
    GA.register('br_corniche_go', function (vol) {
      this.tone({ type: 'sawtooth', freq: 180, freqEnd: 900, dur: 1.4, gain: 0.08 * vol });
      this.tone({ type: 'sawtooth', freq: 240, freqEnd: 1100, dur: 1.3, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 800, freqEnd: 3000, dur: 1.2, gain: 0.06 * vol });
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var child = Rigs.child, point = Rigs.point, clamp = Rigs.clamp, hash = Rigs.hash;
    var approach = Rigs.approach;
    var dist = function (a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); };

    /* Race day's people -- the pit crews, the marshals, the crowd in the
       grandstands, the winners on the podium, the waiters, the paparazzi,
       the scooter riders, somebody sunbathing on a yacht -- are the shared
       mannequins (static/js/game/mannequin.js, through RelayFolk in
       blackout_relay_rigs.js): nobody is drawn without them. */
    var folk = function () { return global.Mannequin && global.RelayFolk ? global.RelayFolk : null; };
    var person = function (pen, f, o, fine) { var F = folk(); return F ? F.person(pen, f, o, fine) : null; };
    var smooth = function (x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };
    // a pit crew's wheel gun, pointing on from the hands
    var wheelGun = function (pen, h) {
      pen.part(h, 'box', [0, -0.1, 0.35], [0.5, 0.55, 0.9], '#2a2a2e');
      pen.part(h, 'cyl', [0, 0.0, 0.95], [0.32, 0.5, 0.32], '#ffd23a', { rx: Math.PI / 2, m: 'metal' });
    };

    /* A racing car in a livery, nose along its frame's +z. */
    var racer = function (pen, f, livery, t, near) {
      var a = livery[0], b = livery[1];
      pen.part(f, 'box', [0, 0.7, 0], [2.4, 1.0, 9.0], a);
      pen.part(f, 'box', [0, 1.35, -0.6], [1.6, 0.6, 3.6], '#1a1a1e');
      pen.part(f, 'box', [0, 1.5, 0.8], [1.2, 0.5, 1.6], b);
      pen.part(f, 'box', [0, 0.4, 4.8], [4.4, 0.3, 1.0], b);
      pen.part(f, 'box', [0, 2.0, -4.2], [3.6, 0.3, 1.1], a);
      pen.part(f, 'box', [0, 1.3, -4.2], [0.3, 1.2, 0.6], '#1a1a1e');
      var spin = t * 40;
      for (var x = -1; x <= 1; x += 2) {
        for (var z = -1; z <= 1; z += 2) {
          var w = child(f, [x * 1.9, 0.7, z * 3.0], spin, 0, 0);
          pen.part(w, 'cyl', [0, 0, 0], [1.4, 1.1, 1.4], '#1a1a1e', { rz: Math.PI / 2 });
          if (near) pen.part(w, 'box', [0, 0, 0], [1.15, 0.2, 1.0], '#8a8a8a', { m: 'metal' });
        }
      }
    };

    // ---------------------------------------------- the field, round town
    Rigs.register('corniche_racers', function (spec, ctx) {
      var HX = spec.hx || 340, HZ = spec.hz || 250, n = spec.n || 6;
      var YN = spec.yn || 0, YS = spec.ys || 0, PITCH = Math.atan2(YN - YS, 2 * HZ);
      var L = 4 * (HX + HZ);
      // [x, z, yaw, height, pitch]: along the sea wall, up the east
      // headland, along the corniche road in the cliff, down the west
      function at(s) {
        s = ((s % L) + L) % L;
        if (s < 2 * HX) return [-HX + s, -HZ, Math.PI / 2, YS, 0];
        s -= 2 * HX;
        if (s < 2 * HZ) return [HX, -HZ + s, 0, YS + (YN - YS) * s / (2 * HZ), -PITCH];
        s -= 2 * HZ;
        if (s < 2 * HX) return [HX - s, HZ, -Math.PI / 2, YN, 0];
        s -= 2 * HX;
        return [-HX, HZ - s, Math.PI, YN + (YS - YN) * s / (2 * HZ), PITCH];
      }
      var me = { radius: 1e5, at: spec.p, kind: 'corniche_racers', heard: {} };
      me.update = function (dt, t) {
        var v = ctx.viewer ? ctx.viewer() : null;
        if (!v) return;
        for (var i = 0; i < n; i++) {
          var p = at(t * 95 + i * L / n + Math.sin(i) * 30);
          var w = [spec.p[0] + p[0], spec.p[1] + p[3], spec.p[2] + p[1]];
          if (dist(w, v.eye) < 70 && (!me.heard[i] || t - me.heard[i] > 3)) {
            me.heard[i] = t;
            if (ctx.sound) ctx.sound('br_corniche_engine', w, 2.5);
          }
        }
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var p = at(t * 95 + i * L / n + Math.sin(i) * 30);
          var w = [spec.p[0] + p[0], spec.p[1] + p[3] + 0.4, spec.p[2] + p[1]];
          if (pen.away(w) > 1100) continue;
          racer(pen, child(Rigs.frame(w, p[2], 1.2), [0, 0, 0], p[4], 0, 0), LIVERIES[i % LIVERIES.length], t,
                pen.away(w) < 120);
        }
      };
      return me;
    });

    Rigs.register('corniche_bridgecar', function (spec, ctx) {
      var L = spec.len || 500;
      var me = { radius: L, at: spec.p, kind: 'corniche_bridgecar', last: -10 };
      me.update = function (dt, t) {
        var k = (t * 0.22) % 1;
        if (k < 0.02 && t - me.last > 2) {
          me.last = t;
          var v = ctx.viewer ? ctx.viewer() : null;
          if (v && Math.abs(v.eye[0] - spec.p[0]) < 120 && ctx.sound) ctx.sound('br_corniche_engine', v.eye, 1.0);
        }
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < 2; i++) {
          var k = ((t * 0.22 + i * 0.13) % 1);
          var z = spec.p[2] + L / 2 - k * L * 1.3;
          if (Math.abs(z - spec.p[2]) > L / 2) continue;
          racer(pen, Rigs.frame([spec.p[0] + (i ? 2.4 : -2.4), spec.p[1], z], Math.PI, 1.2), LIVERIES[(i * 3 + 1) % 8], t, false);
          // a smear of speed behind it
          pen.part(Rigs.frame([spec.p[0] + (i ? 2.4 : -2.4), spec.p[1] + 1, z + 9], 0, 1), 'box', [0, 0, 0], [2.0, 0.8, 10], '#ffffff', { a: 0.18 });
        }
      };
      return me;
    });

    Rigs.register('corniche_tunnelcar', function (spec, ctx) {
      var me = { radius: 200, at: spec.p, kind: 'corniche_tunnelcar', last: -10 };
      me.draw = function (pen, t) {
        var cyc = (t + spec.p[0] * 0.01) % 14;
        if (cyc > 1.6) return;
        var k = cyc / 1.6;
        var x = spec.x0 + (spec.x1 - spec.x0) * k;
        var at = [x, spec.p[1], spec.p[2]];
        if (cyc < 0.05 && t - me.last > 5) {
          me.last = t;
          var v = ctx.viewer ? ctx.viewer() : null;
          if (v && dist(v.eye, at) < 160 && ctx.sound) ctx.sound('br_corniche_engine', v.eye, 2.0);
        }
        racer(pen, Rigs.frame(at, spec.x1 > spec.x0 ? Math.PI / 2 : -Math.PI / 2, 1.2), LIVERIES[2], t, true);
        pen.part(Rigs.frame([x - (spec.x1 > spec.x0 ? 8 : -8), spec.p[1] + 1, spec.p[2]], 0, 1), 'box', [0, 0, 0], [12, 0.8, 2.0], '#ffd8a0', { a: 0.25, m: 'neon' });
      };
      return me;
    });

    // -------------------------------------------------------- pit crew
    /* The pit crew round their car (the solid one parked in the box): a
       gunner knelt at each wheel, a jack at the nose and the tail, the
       lollipop held out in front -- standing easy between stops, then two
       seconds of everybody down on the car, the guns rattling, the lollipop
       red, and up again. */
    Rigs.register('corniche_crew', function (spec, ctx) {
      var team = spec.team || 'red', col = team === 'red' ? RED : BLUE;
      var me = { radius: 40, at: spec.p, kind: 'corniche_crew', gunAt: -10 };
      // in the frame: the car runs along x, its wheels at (+-3.4, +-2.1);
      // each crew member is [x, z, facing, job]
      var crew = [[-3.4, -4.0, 0, 'gun'], [3.4, -4.0, 0, 'gun'], [-3.4, 4.0, Math.PI, 'gun'], [3.4, 4.0, Math.PI, 'gun'],
                  [7.6, 0, -Math.PI / 2, 'jack'], [-7.8, 0, Math.PI / 2, 'jack'], [-7.0, 4.6, 2.15, 'pop']];
      me.update = function (dt, t) {
        var cyc = (t + (team === 'red' ? 0 : 5)) % 12;
        if (cyc < 0.1 && t - me.gunAt > 6) {
          me.gunAt = t;
          var v = ctx.viewer ? ctx.viewer() : null;
          if (v && dist(v.eye, spec.p) < 60 && ctx.sound) ctx.sound('br_corniche_gun', spec.p, 1.5);
        }
      };
      me.draw = function (pen, t) {
        var cyc = (t + (team === 'red' ? 0 : 5)) % 12;
        var busy = cyc < 2.2;
        var down = smooth(Math.min(cyc / 0.25, (2.5 - cyc) / 0.3));
        var f = Rigs.frame(spec.p, (spec.yaw || 0) - Math.PI / 2, 1);
        var F = folk(), M = global.Mannequin;
        if (!F) return;
        for (var i = 0; i < crew.length; i++) {
          var c = crew[i], job = c[3];
          var m = child(f, [c[0], -0.3, c[1]], 0, c[2], 0);
          var o = M.merge(M.idle(t, i + (team === 'red' ? 0 : 9)), { hat: F.HATS.helmet, hatColour: col, band: '#1a1a1e', t: t });
          if (job === 'gun') {
            var rattle = busy ? Math.sin(t * 40 + i) * 0.04 : 0;
            if (down > 0.01) {
              var kn = F.kneel({});
              o.lk = kn.lk * down; o.rk = kn.rk * down; o.bob = kn.bob * down;
              o.ll = 0; o.rl = 0;
            }
            o.lean = 0.8 * down + 0.05;
            o.hold = wheelGun;
            var hub = [0, 1.3 + (1 - down) * 1.2, 1.5 - (1 - down) * 0.4];
            o.aimR = F.trunk([hub[0] - 0.3, hub[1] + rattle, hub[2]], o);
            o.aimL = F.trunk([hub[0] + 0.35, hub[1] + 0.15, hub[2] - 0.1], o);
          } else if (job === 'jack') {
            // the jack's long handle in both hands, leaning back on it to lift
            o.lean = -0.15 * down + 0.05;
            var bar = [0, 2.2 - down * 0.5, 1.4];
            o.aimL = F.trunk([0.5, bar[1], bar[2]], o);
            o.aimR = F.trunk([-0.5, bar[1], bar[2]], o);
            var jf = child(m, [0, 0, 0], 0, 0, 0);
            pen.rod(point(jf, [0, bar[1], bar[2] + 0.2]), point(jf, [0, 0.5, 3.4]), 0.22, '#3a3a3a', { m: 'metal' });
            pen.part(jf, 'box', [0, 0.25, 3.5], [1.2, 0.5, 0.8], '#ffd23a');
          } else {
            // the lollipop held out over the lane: red while they work
            o.aimR = [-0.9, 2.4, 1.2];
            o.hold = function (pn, h) {
              pn.part(h, 'cyl', [0, 1.4, 0.15], [0.12, 3.4, 0.12], '#3a3a3a');
              pn.part(h, 'cyl', [0, 3.2, 0.15], [1.6, 0.15, 1.6], busy ? '#e83a2a' : '#2ab84a', { rx: Math.PI / 2 });
            };
            o.turn = busy ? -0.3 : Math.sin(t * 0.4) * 0.4;
          }
          person(pen, m, o);
        }
      };
      return me;
    });

    // ---------------------------------------------- marshal and his flags
    /* The marshal at his post in his orange vest and white cap, the flag up
       and going: yellow, waved; chequered when the clock is running out;
       green behind the safety car. */
    Rigs.register('corniche_marshal', function (spec, ctx) {
      var me = { radius: 40, at: spec.p, kind: 'corniche_marshal' };
      me.draw = function (pen, t) {
        var st = ctx.round ? ctx.round() : null;
        var flag = '#ffd23a', chequer = false;
        if (st && st.sudden) flag = '#2ab84a';
        else if (st && typeof st.time_left === 'number' && st.time_left < 15) chequer = true;
        var F = folk(), M = global.Mannequin;
        if (!F) return;
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        var wave = Math.sin(t * 6);
        var o = M.merge(M.idle(t, 7), { hat: 'cap', hatColour: '#f2f2f2', band: '#d8d8d8',
                                         kit: [{ k: 'vest', c: '#ff8a2a' }], ra: -2.45 + wave * 0.35, rx: 0.25 + wave * 0.25,
                                         hold: F.PROPS.flag, flagC: flag, chequer: chequer, t: t, seed: 1,
                                         lean: -0.04, sway: wave * 0.03, turn: Math.sin(t * 0.3) * 0.5 });
        person(pen, f, o);
      };
      return me;
    });

    Rigs.register('corniche_safety', function (spec, ctx) {
      var me = { radius: 400, at: spec.p, kind: 'corniche_safety', on: 0 };
      me.update = function (dt) {
        var st = ctx.round ? ctx.round() : null;
        me.on = approach(me.on, st && st.sudden ? 1 : 0, 0.5, dt);
      };
      me.draw = function (pen, t) {
        if (me.on < 0.05) return;
        var span = spec.x1 - spec.x0;
        var k = (t * 0.06) % 2, u = k < 1 ? k : 2 - k;
        var x = spec.x0 + span * (u * u * (3 - 2 * u));
        var f = Rigs.frame([x, spec.p[1], spec.p[2]], k < 1 ? Math.PI / 2 : -Math.PI / 2, 1.1);
        pen.part(f, 'box', [0, 1.0, 0], [3.6, 1.6, 8.0], '#f2f2f2');
        pen.part(f, 'box', [0, 2.3, -0.6], [3.2, 1.2, 4.0], '#1a2a3a');
        pen.part(f, 'box', [0, 1.0, 0.0], [3.62, 0.4, 8.02], '#ffd23a');
        var blink = Math.sin(t * 14) > 0;
        pen.part(f, 'box', [-0.8, 3.1, -0.6], [1.2, 0.4, 0.6], blink ? '#ffb020' : '#5a3a10', { m: blink ? 'neon' : '' });
        pen.part(f, 'box', [0.8, 3.1, -0.6], [1.2, 0.4, 0.6], blink ? '#5a3a10' : '#ffb020', { m: blink ? '' : 'neon' });
        for (var w = -1; w <= 1; w += 2) for (var z = -1; z <= 1; z += 2) {
          pen.part(f, 'cyl', [w * 1.9, 0.6, z * 2.6], [1.2, 0.6, 1.2], '#1a1a1e', { rz: Math.PI / 2 });
        }
      };
      return me;
    });

    // ------------------------------------------------------ the stand
    /* The grandstand: a crowd stood along each tier looking out over the
       straight, caps and sun hats, a flag here and there -- clapping and
       chatting, doing the wave (arms up and a hop as it reaches them), and
       all on their toes cheering for a capture.  Not every place is taken.
       The rows further from you drop their small details, and from across
       the map only one in three is drawn. */
    var FANS = [['cap', '#e83a2a'], ['sunhat', '#e8d49a'], ['cap', '#2a6ad8'], ['bucket', '#f2f0e8'],
                ['visor', '#f2f2ee'], ['cap', '#ffd23a'], ['boater', '#e8d49a'], ['cap', '#1a1a1a']];
    var FLAGS = ['#e83a2a', '#2a6ad8', '#ffd23a', '#2ab84a', '#f2f2f2'];
    Rigs.register('corniche_crowd', function (spec, ctx) {
      var rows = spec.rows || 6, x0 = spec.x0, x1 = spec.x1;
      var front = spec.front_p ? spec.front_p[2] : spec.front;
      var me = { radius: Math.abs(x1 - x0) / 2 + 40, at: spec.p, kind: 'corniche_crowd', cheer: -100 };
      me.event = function (kind) {
        if (kind === 'flag_capture' || kind === 'flag_take') {
          me.cheer = Rigs.clock();
          if (ctx.sound) ctx.sound('br_corniche_cheer', spec.p, 3);
        }
      };
      // the places, worked out once: three and a half apart along a tier,
      // about a third of them empty
      var dirZ = front < spec.p[2] ? -1 : 1;
      var seats = [], n = Math.floor(Math.abs(x1 - x0) / 3.6);
      for (var r = 0; r < rows; r++) {
        for (var i = 0; i < n; i++) {
          var k = r * 97 + i;
          if (Rigs.hash(k * 1.31 + spec.p[0] * 0.01) < 0.35) continue;
          var u = (i + 0.5) / n + (Rigs.hash(k * 2.7) - 0.5) * 0.25 / n;
          seats.push({ u: u, r: r, k: k, x: x0 + (x1 - x0) * u, z: front - dirZ * (2 + r * 4) + (Rigs.hash(k * 3.9) - 0.5) * 0.6,
                       y: spec.p[1] + 2 * (r + 1), hat: FANS[Math.floor(Rigs.hash(k * 5.3) * FANS.length)],
                       flag: Rigs.hash(k * 7.1) < 0.18 ? FLAGS[Math.floor(Rigs.hash(k * 8.3) * FLAGS.length)] : null,
                       sunnies: Rigs.hash(k * 9.7) < 0.3 });
        }
      }
      me.draw = function (pen, t) {
        var M = global.Mannequin;
        if (!folk()) return;
        var cheering = t - me.cheer < 6;
        var yaw = dirZ > 0 ? 0 : Math.PI;
        for (var j = 0; j < seats.length; j++) {
          var st = seats[j];
          var at = [st.x, st.y, st.z];
          var away = pen.away(at);
          if (away > 160 && j % 3) continue;
          var o;
          var waveK = Math.sin(st.u * 6 - t * 1.4);
          if (cheering) {
            o = M.cheer(t, st.k);
          } else if (waveK > 0.55) {
            // the wave going through: up, arms high, a hop
            var w = (waveK - 0.55) / 0.45;
            o = M.merge(M.idle(t, st.k), { la: -2.8 * w, ra: -2.8 * w, lx: 0.3 * w, rx: 0.3 * w, bob: Math.sin(w * Math.PI) * 0.5, nod: -0.2 * w });
          } else if (Rigs.hash(st.k * 4.4) < 0.5) {
            o = M.merge(M.idle(t, st.k), M.clap(t * 0.8, st.k));
          } else {
            o = M.merge(M.idle(t, st.k), M.talk(t, st.k, st.k % 2 ? 1 : -1));
          }
          o.hat = st.hat[0]; o.hatColour = st.hat[1]; o.t = t; o.seed = st.k;
          if (st.sunnies) o.kit = ['sunnies'];
          if (st.flag) {
            o.hold = 'flag'; o.holdColour = st.flag;
            if (!cheering && waveK <= 0.55) { o.ra = -1.6 + Math.sin(t * 3 + st.k) * 0.4; o.rx = 0.2; o.aimR = null; }
          }
          person(pen, Rigs.frame(at, yaw, 1), o, away < 70);
        }
      };
      return me;
    });

    Rigs.register('corniche_screen', function (spec, ctx) {
      var me = { radius: 60, at: spec.p, kind: 'corniche_screen', flash: -100, team: '' };
      me.event = function (kind, msg) { if (kind === 'flag_capture') { me.flash = Rigs.clock(); me.team = msg && msg.team; } };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        pen.part(f, 'box', [0, 0, 0], [16, 9, 0.4], '#1a1a1e');
        var cap = t - me.flash < 6;
        var col = cap ? (me.team === 'blue' ? BLUE : RED) : '#2a6ad8';
        var flick = Math.sin(t * 40) > -0.9 ? 1 : 0.4;
        pen.part(f, 'box', [0, 0, 0.22], [15, 8, 0.05], col, { m: 'neon', a: 0.55 * flick });
        // a little car crossing the screen, on a loop
        var k = (t * 0.25) % 1;
        pen.part(f, 'box', [-6 + k * 12, -1.5, 0.26], [2.4, 0.8, 0.05], '#ffffff', { m: 'neon' });
        pen.part(f, 'box', [0, 3, 0.26], [12, 0.5, 0.05], cap ? '#ffd23a' : '#f2f2f2', { m: 'neon', a: 0.8 });
      };
      return me;
    });

    // ------------------------------------------------- podium and trophy
    Rigs.register('corniche_podium', function (spec, ctx) {
      var me = { radius: 80, at: spec.p, kind: 'corniche_podium', at2: -100, team: 'red' };
      me.event = function (kind, msg) {
        if (kind === 'flag_capture') {
          me.at2 = Rigs.clock(); me.team = (msg && msg.team) || 'red';
          if (ctx.sound) ctx.sound('br_corniche_pop', spec.p, 2.5);
        }
      };
      me.draw = function (pen, t) {
        var age = t - me.at2;
        if (age < 0 || age > 8) return;
        var col = me.team === 'blue' ? BLUE : RED;
        // champagne arcing from the top step
        for (var i = 0; i < 16; i++) {
          var ph = (age * 1.6 + i / 16) % 1;
          var a = (i / 16) * TAU;
          var at = [spec.p[0] + Math.cos(a) * ph * 7, spec.p[1] + 4 + ph * 6 - ph * ph * 8, spec.p[2] + Math.sin(a) * ph * 7];
          pen.part(Rigs.frame(at, 0, 1), 'sph', [0, 0, 0], [0.5, 0.5, 0.5], '#fff2b0', { a: 0.8 * (1 - ph) });
        }
        // confetti in the team's colours, raining down over the square
        for (var c = 0; c < 60; c++) {
          var fall = (age * (4 + hash(c) * 3) + hash(c * 3.1) * 20) % 30;
          var cx = spec.p[0] + (hash(c * 5.7) - 0.5) * 40, cz = spec.p[2] + (hash(c * 2.3) - 0.5) * 40;
          pen.part(Rigs.frame([cx + Math.sin(t * 3 + c) * 1.2, spec.p[1] + 22 - fall, cz], t * 4 + c, 1), 'box', [0, 0, 0],
                   [0.5, 0.05, 0.35], c % 3 === 0 ? '#ffd23a' : (c % 3 === 1 ? col : '#ffffff'), { rx: t * 3 + c });
        }
        // the winners on the steps in their caps, the one on top in the
        // scorers' colour: arms up, jumping, and the champagne going
        var M = global.Mannequin;
        if (!folk()) return;
        var F = folk();
        for (var w = -1; w <= 1; w++) {
          // (stood behind the trophy, at the back of the steps)
          var f = Rigs.frame([spec.p[0] + w * 6, spec.p[1] + (w === 0 ? 2 : 1), spec.p[2] + 1.8], Math.PI - w * 0.25, 1);
          var o = M.merge(M.cheer(t, w + 5), { hat: 'cap', hatColour: w === 0 ? col : '#f2f2f2', t: t });
          if (w === 0) {
            // the magnum up and spraying over the crowd
            o.aimR = [-0.7, 3.6, 1.2];
            o.hold = F.PROPS.bottle; o.spray = true; o.tip = 0.4;
            o.bob = (o.bob || 0) * 0.5;
          }
          person(pen, f, o);
        }
      };
      return me;
    });

    Rigs.register('corniche_trophy', function (spec) {
      var tally = { red: 0, blue: 0 };
      var me = { radius: 60, at: spec.p, kind: 'corniche_trophy' };
      me.event = function (kind, msg) { if (kind === 'flag_capture' && msg && tally[msg.team] !== undefined) tally[msg.team] += 1; };
      me.draw = function (pen, t) {
        var col = tally.red > tally.blue ? '#ff6a54' : (tally.blue > tally.red ? '#63c0ff' : '#ffe080');
        var f = Rigs.frame(spec.p, t * 0.4, 1);
        pen.part(f, 'cyl', [0, 0.4, 0], [1.6, 0.8, 1.6], '#3a3a3a');
        pen.part(f, 'cyl', [0, 1.4, 0], [0.4, 1.4, 0.4], '#e8c050', { m: 'metal' });
        pen.part(f, 'bowl', [0, 2.8, 0], [2.4, 1.8, 2.4], '#e8c050', { m: 'metal' });
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'torus', [s * 1.4, 2.8, 0], [1.0, 0.3, 1.0], '#e8c050', { m: 'metal', rz: Math.PI / 2 });
        pen.part(f, 'sph', [0, 2.6, 0], [3.4, 3.4, 3.4], col, { m: 'neon', a: 0.25 + 0.1 * Math.sin(t * 3) });
      };
      return me;
    });

    // -------------------------------------------------------- the dog
    Rigs.register('corniche_dog', function (spec, ctx) {
      var R = spec.r || 16;
      var me = { radius: R + 20, at: spec.p, kind: 'corniche_dog', yip: -10, blocks: true };
      me.update = function (dt, t) {
        var v = ctx.viewer ? ctx.viewer() : null;
        if (v && dist(v.eye, spec.p) < 30 && t - me.yip > 5) { me.yip = t; if (ctx.sound) ctx.sound('br_corniche_yip', spec.p, 1.2); }
      };
      me.draw = function (pen, t) {
        var a = t * 0.55;
        var at = [spec.p[0] + Math.sin(a) * R, spec.p[1], spec.p[2] + Math.cos(a) * R];
        var f = Rigs.frame(at, a + Math.PI / 2, 1);
        pen.part(f, 'box', [0, 0.35, 0], [1.6, 0.4, 2.6], '#e83a2a');
        pen.part(f, 'box', [0, 0.75, -0.9], [1.2, 0.6, 0.4], '#1a1a1e');
        for (var w = -1; w <= 1; w += 2) for (var z = -1; z <= 1; z += 2) pen.part(f, 'box', [w * 0.85, 0.3, z * 0.9], [0.3, 0.6, 0.6], '#1a1a1e');
        // the driver: a terrier in goggles and a scarf
        pen.part(f, 'box', [0, 1.1, -0.2], [0.8, 0.8, 1.0], '#c89a5a');
        pen.part(f, 'box', [0, 1.7, 0.35], [0.7, 0.6, 0.7], '#c89a5a');
        pen.part(f, 'box', [0, 1.6, 0.8], [0.35, 0.3, 0.3], '#1a1a1a');
        pen.part(f, 'box', [0, 1.85, 0.62], [0.72, 0.2, 0.1], '#4a8ad8', { m: 'glass' });
        pen.part(f, 'box', [-0.3, 2.15, 0.25], [0.15, 0.4, 0.15], '#a87a4a', { rz: 0.3 + Math.sin(t * 9) * 0.2 });
        pen.part(f, 'box', [0.3, 2.15, 0.25], [0.15, 0.4, 0.15], '#a87a4a', { rz: -0.3 - Math.sin(t * 9) * 0.2 });
        pen.part(child(f, [0, 1.4, 0.1], 0, 0, 0), 'box', [0, 0, -0.9], [0.2, 0.1, 1.6 + Math.sin(t * 12) * 0.2], '#e83a2a');
      };
      return me;
    });

    // ----------------------------------------------------- the sky, sea
    Rigs.register('corniche_heli', function (spec, ctx) {
      var R = spec.r || 140;
      var me = { radius: 1e5, at: spec.p, kind: 'corniche_heli', sound: -10 };
      me.update = function (dt, t) {
        var v = ctx.viewer ? ctx.viewer() : null;
        var a = t * 0.08;
        var at = [spec.p[0] + Math.sin(a) * R, spec.p[1], spec.p[2] + Math.cos(a) * R * 0.7];
        if (v && dist(v.eye, at) < 90 && t - me.sound > 1.0) { me.sound = t; if (ctx.sound) ctx.sound('br_corniche_rotor', at, 1.5); }
      };
      me.draw = function (pen, t) {
        var a = t * 0.08;
        var at = [spec.p[0] + Math.sin(a) * R, spec.p[1] + Math.sin(t * 0.3) * 4, spec.p[2] + Math.cos(a) * R * 0.7];
        var f = child(Rigs.frame(at, a + Math.PI / 2, 1.4), [0, 0, 0], 0.12, 0, -0.15);
        pen.part(f, 'rbox', [0, 0, 0], [3.2, 3.0, 6.0], '#f2f2f2');
        pen.part(f, 'box', [0, 0.3, 2.4], [2.8, 1.8, 1.6], '#1a2a4a', { m: 'glass' });
        pen.part(f, 'box', [0, 0.6, -5.0], [0.6, 0.8, 5.0], '#f2f2f2');
        pen.part(f, 'box', [0, 1.2, -7.4], [0.2, 2.4, 1.0], '#e83a2a');
        pen.part(f, 'box', [0, -1.2, 0], [0.5, 0.2, 5.0], '#3a3a3a');
        var rot = child(f, [0, 2.0, 0], 0, t * 25, 0);
        pen.part(rot, 'box', [0, 0, 0], [16, 0.12, 0.6], '#2a2a2a', { a: 0.8 });
        pen.part(rot, 'box', [0, 0, 0], [0.6, 0.12, 16], '#2a2a2a', { a: 0.8 });
        pen.part(f, 'box', [1.62, 0, 0], [0.05, 1.0, 2.6], '#e83a2a');
      };
      return me;
    });

    Rigs.register('corniche_seaplane', function (spec) {
      var me = { radius: 1e5, at: spec.p, kind: 'corniche_seaplane' };
      me.draw = function (pen, t) {
        var cyc = (t % 70) / 70;
        var x = spec.p[0] - 700 + cyc * 1400;
        var y = spec.p[1] + Math.max(0, 1 - Math.max(0, (cyc - 0.2)) * 3) * 120 + 1.2;
        if (cyc > 0.55) y = spec.p[1] + 1.2;
        if (cyc > 0.7) y = spec.p[1] + 1.2 + (cyc - 0.7) * 300;
        var f = Rigs.frame([x, y, spec.p[2] - 60], Math.PI / 2, 1.6);
        pen.part(f, 'rbox', [0, 1.6, 0], [2.2, 2.2, 9], '#f2f2f2');
        pen.part(f, 'box', [0, 2.8, 0.6], [16, 0.3, 2.4], '#e83a2a');
        pen.part(f, 'box', [0, 2.6, -4.2], [0.2, 2.2, 1.4], '#e83a2a');
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'rbox', [s * 2.4, -0.4, 0], [0.9, 0.7, 8], '#e8e8e8');
        pen.part(child(f, [0, 1.6, 4.8], 0, 0, t * 30), 'box', [0, 0, 0], [3.0, 0.2, 0.1], '#2a2a2a');
      };
      return me;
    });

    Rigs.register('corniche_beacon', function (spec) {
      var me = { radius: 600, at: spec.p, kind: 'corniche_beacon' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, t * 0.9, 1);
        pen.part(f, 'box', [0, 0, 14], [1.2, 1.2, 28], '#fff4c0', { m: 'neon', a: 0.18 });
        pen.part(f, 'box', [0, 0, -14], [1.2, 1.2, 28], '#fff4c0', { m: 'neon', a: 0.18 });
      };
      return me;
    });

    Rigs.register('corniche_bob', function (spec) {
      var L = spec.L || 26;
      var me = { radius: L + 20, at: spec.p, kind: 'corniche_bob' };
      me.draw = function (pen, t) {
        var roll = Math.sin(t * 0.9 + spec.p[0]) * 0.06;
        var f = child(Rigs.frame(spec.p, 0, 1), [0, 0, 0], 0, 0, roll);
        pen.part(f, 'box', [0, 8.0, -L * 0.1], [0.3, 9, 0.3], '#d8d8d8', { m: 'metal' });
        pen.part(child(f, [0, 12.6, -L * 0.1], 0, t * 2, 0), 'box', [0, 0, 0], [2.4, 0.2, 0.4], '#2a2a2a');
        for (var k = 0; k < 6; k++) {
          pen.part(child(f, [0, 12 - k * 1.3, -L * 0.1 - 0.4 - k * 1.6], Math.sin(t * 4 + k) * 0.2, 0, 0), 'box', [0, 0, 0], [0.05, 0.8, 1.0],
                   ['#e83a2a', '#ffd23a', '#2a6ad8', '#2ab84a', '#ffffff', '#ff8a2a'][k]);
        }
        // somebody sunbathing on the foredeck in sunglasses, flat out on a
        // towel, who now and then lifts a hand to wave at the boats going by
        pen.part(f, 'box', [0, 0.25, L * 0.32], [1.6, 0.5, 3.4], '#ff5a8a');
        var M = global.Mannequin;
        if (folk()) {
          var wv = (t + spec.p[0] * 0.1) % 17 < 2.5;
          var o = { sit: 'ground', seat: 0, lean: -Math.PI / 2 + 0.06, kit: ['sunnies'], la: 0.05, ra: 0.05,
                    lx: 0.12, rx: 0.12, nod: 0.12, t: t };
          if (wv) { o.aimL = [0.9, 1.8 + Math.sin(t * 7) * 0.5, 2.2]; o.nod = 0.4; }
          person(pen, child(f, [0, 0.5, L * 0.32 - 0.8], 0, Math.PI, 0), o);
        }
      };
      return me;
    });

    Rigs.register('corniche_chandelier', function (spec) {
      var me = { radius: 40, at: spec.p, kind: 'corniche_chandelier' };
      me.draw = function (pen, t) {
        var f = child(Rigs.frame(spec.p, t * 0.05, 1), [0, 0, 0], Math.sin(t * 0.7) * 0.02, 0, 0);
        pen.part(f, 'cyl', [0, 0, 0], [4.4, 0.4, 4.4], '#e8c050', { m: 'metal' });
        for (var i = 0; i < 8; i++) {
          var a = i * TAU / 8;
          pen.part(f, 'sph', [Math.cos(a) * 2.0, -0.6, Math.sin(a) * 2.0], [0.6, 0.9, 0.6], '#fff4d0', { m: 'neon' });
          pen.part(f, 'box', [Math.cos(a) * 2.0, -1.4, Math.sin(a) * 2.0], [0.12, 1.0, 0.12], '#e8f4ff', { a: 0.7 });
        }
        pen.part(f, 'sph', [0, -1.6, 0], [1.4, 2.0, 1.4], '#e8f4ff', { m: 'glass', a: 0.6 });
      };
      return me;
    });

    Rigs.register('corniche_palm', function (spec) {
      var seed = spec.seed || 0, S = spec.s || 1;
      var me = { radius: 30, at: spec.p, kind: 'corniche_palm' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, seed, S);
        pen.part(f, 'sph', [0, 0.3, 0], [2.2, 1.4, 2.2], '#7a6a3a');
        for (var i = 0; i < 8; i++) {
          var a = i * TAU / 8 + seed;
          var droop = 0.55 + Math.sin(t * 1.2 + i + seed) * 0.1;
          var leaf = child(child(f, [0, 0.5, 0], 0, a, 0), [0, 0, 0], -0.15 + droop, 0, 0);
          pen.part(leaf, 'box', [0, 0, 3.2], [1.8, 0.18, 6.4], '#3a9a3a');
          pen.part(child(leaf, [0, 0, 6.2], droop * 0.7, 0, 0), 'box', [0, 0, 1.4], [1.2, 0.18, 2.8], '#4aaa42');
        }
      };
      return me;
    });

    Rigs.register('corniche_flags', function (spec) {
      var n = spec.n || 6, seed = spec.seed || 0;
      var me = { radius: 60, at: spec.p, kind: 'corniche_flags' };
      var cols = ['#e83a2a', '#ffd23a', '#2a6ad8', '#2ab84a', '#f2f2f2', '#ff8a2a'];
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var at = [spec.p[0] + (seed > 0 ? 1 : -1) * i * 0.0, spec.p[1], spec.p[2] - i * 7];
          var f = Rigs.frame(at, 0, 1);
          pen.part(f, 'cyl', [0, 6, 0], [0.3, 12, 0.3], '#d8d8d8', { m: 'metal' });
          for (var s = 0; s < 4; s++) {
            var fl = child(f, [0, 10.6, 0.3 + s * 0.9], 0, Math.sin(t * 5 + i + s) * 0.3, 0);
            pen.part(fl, 'box', [0, 0, 0.45], [0.05, 2.2, 0.9], cols[(i + Math.floor(seed + 9)) % cols.length]);
          }
        }
      };
      return me;
    });

    Rigs.register('corniche_gulls', function (spec, ctx) {
      if (!global.Fauna) return null;
      return global.Fauna.Flock(spec, ctx, { kind: 'gull', n: spec.n || 6, mode: 'soar', r: spec.r || 60, alt: 12 });
    });

    // ----------------------------------------------------- town folk
    // a napkin over the waiter's free hand
    var napkin = function (pen, h) {
      pen.part(h, 'box', [0, -0.35, 0.1], [0.5, 0.8, 0.08], '#f8f8f4');
    };
    /* A waiter in a long white apron and a bow tie, the tray up on one
       hand and a napkin over the other, walking the terrace and back with a
       stop at each end; down on his knees with an arm over his head when
       shots go off near him. */
    Rigs.register('corniche_waiter', function (spec, ctx) {
      var x0 = spec.x0, x1 = spec.x1, span = Math.abs(x1 - x0);
      var me = { radius: span / 2 + 30, at: spec.p, kind: 'corniche_waiter', duck: -10 };
      me.event = function (kind, msg) {
        if (kind === 'shot' && msg && msg.from && dist(msg.from, spec.p) < 50) me.duck = Rigs.clock();
      };
      var SPEED = 5;
      me.draw = function (pen, t) {
        var walkT = span / SPEED, period = walkT + 3;
        var tt = t + spec.p[0] * 0.01 + 50;
        var k = tt % (2 * period), laps = Math.floor(tt / (2 * period));
        var u, walking, back, walked;
        if (k < walkT) { u = k / walkT; walking = true; back = false; walked = k * SPEED; }
        else if (k < period) { u = 1; walking = false; back = false; walked = span; }
        else if (k < period + walkT) { u = 1 - (k - period) / walkT; walking = true; back = true; walked = span + (k - period) * SPEED; }
        else { u = 0; walking = false; back = true; walked = 2 * span; }
        walked += laps * 2 * span;
        var x = x0 + (x1 - x0) * u;
        var heading = (x1 > x0) !== back ? Math.PI / 2 : -Math.PI / 2;
        var M = global.Mannequin, F = folk();
        if (!F) return;
        var ducking = t - me.duck < 2.5;
        var o = walking && !ducking ? M.walk(walked / 3.8 * TAU, 0.5) : M.idle(t, spec.p[0]);
        o = M.merge(o, { kit: [{ k: 'apron', c: '#f8f8f4' }], hold: F.PROPS.tray, holdL: napkin, t: t });
        o.aimR = [-1.05, 2.35, 1.2];
        o.la = walking && !ducking ? (o.la || 0) * 0.5 - 0.5 : -0.5; o.lx = 0.15;
        if (ducking) {
          o = F.kneel(M.merge(o, { lean: 0.55, nod: 0.3 }));
          o.aimL = [0.25, 3.25, 0.7];
          o.aimR = [-1.0, 1.2, 1.3];
        }
        var fr = person(pen, Rigs.frame([x, spec.p[1], spec.p[2]], heading, 1), o);
        F.wear(pen, fr, 'bowtie', '#1a1a1e');
      };
      return me;
    });

    // -------------------------------------- the paparazzo (easter egg)
    Rigs.register('corniche_paparazzo', function (spec, ctx) {
      var me = { radius: 90, at: spec.p, kind: 'corniche_paparazzo', yaw: spec.yaw || 0, shot: -10, wild: -100,
                 target: null };
      me.event = function (kind) { if (kind === 'flag_capture') me.wild = Rigs.clock(); };
      me.update = function (dt, t) {
        // swing round on the nearest flag being carried, and shoot it
        var best = null, bd = 80;
        var spots = ctx.flagSpots ? ctx.flagSpots() : [];
        for (var i = 0; i < spots.length; i++) {
          var s = spots[i];
          if (s.state !== 'carried' || !s.pos) continue;
          var d = dist(s.pos, spec.p);
          if (d < bd) { bd = d; best = s.pos; }
        }
        me.target = best;
        var want = best ? Math.atan2(best[0] - spec.p[0], best[2] - spec.p[2]) : (spec.yaw || 0) + Math.sin(t * 0.3) * 0.6;
        me.yaw = Rigs.approachAngle ? Rigs.approachAngle(me.yaw, want, best ? 4 : 0.8, dt) : want;
        var wild = t - me.wild < 5;
        if ((best || wild) && t - me.shot > (wild ? 0.35 : 1.1)) {
          me.shot = t;
          var v = ctx.viewer ? ctx.viewer() : null;
          if (v && dist(v.eye, spec.p) < 60 && ctx.sound) ctx.sound('br_corniche_click', spec.p, 1.0);
        }
      };
      /* A photographer in dark glasses and a cap, the camera at his chest
         -- up to his eye and firing at whoever carries a flag, and hopping
         about firing at everything for a capture. */
      me.draw = function (pen, t) {
        var M = global.Mannequin, F = folk();
        if (!F) return;
        var wild = t - me.wild < 5;
        var hop = wild ? Math.abs(Math.sin(t * 9)) * 0.8 : 0;
        var f = Rigs.frame([spec.p[0], spec.p[1] + hop, spec.p[2]], me.yaw, 1);
        var up = me.target || wild;
        var o = M.merge(M.idle(t, 3), { hat: 'cap', hatColour: '#3a2a1a', kit: ['sunnies', { k: 'satchel', c: '#2a2a30' }],
                                         hold: 'camera', t: t });
        if (up) {
          o.aimR = [-0.2, 2.72, 1.4]; o.aimL = [0.2, 2.72, 1.4];
          if (me.target) {
            var tp = F.inFrame(f, me.target);
            o.nod = -Math.max(-0.5, Math.min(0.5, Math.atan2(tp[1] - 4.6, Math.max(2, Math.hypot(tp[0], tp[2])))));
          }
        } else {
          o.aimR = [-0.35, 1.25, 1.0];
        }
        if (wild) o.twist = Math.sin(t * 5) * 0.5;
        var fr = person(pen, f, o);
        if (fr && t - me.shot < 0.08) {
          pen.part(Rigs.frame(point(fr.hand.r, [0.3, 0.45, 0.6]), 0, 1), 'sph', [0, 0, 0], [3.2, 3.2, 3.2], '#ffffff', { m: 'neon', a: 0.85 });
        }
      };
      return me;
    });

    // ---------------------------------------- scooters on the upper road
    Rigs.register('corniche_scooter', function (spec, ctx) {
      var x0 = spec.x0, x1 = spec.x1, span = Math.abs(x1 - x0), dir = x1 > x0 ? 1 : -1;
      var seed = spec.seed || 0;
      var me = { radius: span / 2 + 40, at: [(x0 + x1) / 2, spec.p[1], spec.p[2]], kind: 'corniche_scooter', heard: -10 };
      var cols = ['#7ac8b8', '#e83a2a', '#f2d36a', '#9ac8f0'];
      function pos(t) { return (t * 15 + seed * 137) % (span + 160); }
      me.update = function (dt, t) {
        var s = pos(t);
        if (s > span) return;
        var at = [x0 + dir * s, spec.p[1], spec.p[2]];
        var v = ctx.viewer ? ctx.viewer() : null;
        if (v && dist(v.eye, at) < 40 && t - me.heard > 2.5) { me.heard = t; if (ctx.sound) ctx.sound('br_corniche_moped', at, 1.2); }
      };
      me.draw = function (pen, t) {
        var s = pos(t);
        if (s > span) return;
        var at = [x0 + dir * s, spec.p[1], spec.p[2]];
        var f = Rigs.frame(at, dir > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
        var c = cols[seed % cols.length];
        pen.part(f, 'rbox', [0, 1.3, -0.6], [1.2, 1.4, 2.6], c);
        pen.part(f, 'box', [0, 1.0, 0.8], [0.9, 0.3, 1.2], '#e8e8e8');
        pen.part(f, 'rbox', [0, 2.0, 1.4], [1.0, 1.6, 0.5], c);
        pen.part(f, 'box', [0, 2.9, 1.5], [1.8, 0.15, 0.15], '#3a3a3a');
        for (var w = -1; w <= 1; w += 2) {
          pen.part(child(f, [0, 0.55, w * 1.5], t * 20, 0, 0), 'cyl', [0, 0, 0], [1.1, 0.4, 1.1], '#1a1a1e', { rz: Math.PI / 2 });
        }
        // the rider sat up on the saddle, feet on the boards, hands on the
        // bars, in an open helmet
        var M = global.Mannequin, F = folk();
        if (F) {
          var seat = 2.0, z0 = -0.25;
          var ft = F.leg(1.29 - (seat + 0.51), 0.95 - z0);
          var o = { sit: 'chair', seat: seat, ll: ft.s + Math.PI / 2, rl: ft.s + Math.PI / 2, lk: ft.k - Math.PI / 2,
                    rk: ft.k - Math.PI / 2, lean: 0.3, spread: 0.08, hat: F.HATS.helmet, hatColour: seed % 2 ? '#e83a2a' : '#f2f2f2',
                    visor: true, turn: Math.sin(t * 0.5 + seed) * 0.3, t: t };
          o.aimL = F.trunk([0.8, 2.9, 1.5 - z0], o);
          o.aimR = F.trunk([-0.8, 2.9, 1.5 - z0], o);
          person(pen, child(f, [0, 0, z0], 0, 0, 0), o);
        }
        pen.part(f, 'box', [0, 2.2, -2.0], [1.2, 0.8, 1.0], '#a8784a');
        pen.part(f, 'box', [0.2, 2.9, -2.0], [0.3, 0.3, 2.2], '#e8b870', { rx: 0.6 });
      };
      return me;
    });

    // ----------------------------------------- fireworks for a capture
    Rigs.register('corniche_fireworks', function (spec, ctx) {
      var shows = [];
      var me = { radius: 1e5, at: spec.p, kind: 'corniche_fireworks' };
      me.event = function (kind, msg) {
        if (kind === 'flag_capture') {
          shows.push({ t0: Rigs.clock(), team: (msg && msg.team) || 'red', banged: {} });
          if (shows.length > 3) shows.shift();
        }
      };
      function rocket(i, k) {
        return { x: spec.p[0] + (hash(k * 3.3 + i) - 0.5) * 180, z: spec.p[2] + (hash(k * 7.1 + i) - 0.5) * 70,
                 y: spec.p[1] + 64 + hash(k * 1.7 + i) * 40, at: 0.4 + k * 0.5 };
      }
      me.update = function (dt, t) {
        for (var i = 0; i < shows.length; i++) {
          var sh = shows[i];
          for (var k = 0; k < 8; k++) {
            var r = rocket(i, k);
            if (!sh.banged[k] && t - sh.t0 >= r.at + 1.2) {
              sh.banged[k] = 1;
              if (ctx.sound) ctx.sound('br_corniche_bang', [r.x, r.y, r.z], 3.0);
            }
          }
        }
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < shows.length; i++) {
          var sh = shows[i], age = t - sh.t0;
          if (age > 9) continue;
          var col = sh.team === 'blue' ? '#63c0ff' : '#ff6a54';
          for (var k = 0; k < 8; k++) {
            var r = rocket(i, k), a = age - r.at;
            if (a < 0) continue;
            var c = k % 3 === 2 ? '#ffe080' : (k % 3 === 1 ? '#ffffff' : col);
            if (a < 1.2) {
              var u = a / 1.2;
              var p = [spec.p[0] + (r.x - spec.p[0]) * u, spec.p[1] + (r.y - spec.p[1]) * (1 - (1 - u) * (1 - u)),
                       spec.p[2] + (r.z - spec.p[2]) * u];
              pen.part(Rigs.frame(p, 0, 1), 'sph', [0, 0, 0], [0.9, 2.6, 0.9], '#fff2c0', { m: 'neon' });
              continue;
            }
            var b2 = a - 1.2;
            if (b2 > 2.8) continue;
            var R = 4 + b2 * 17 - b2 * b2 * 2.4, fade = 1 - b2 / 2.8;
            for (var s = 0; s < 22; s++) {
              var th = hash(s * 2.1 + k) * TAU, ph = Math.acos(2 * hash(s * 5.3 + k + 1) - 1);
              var q = [r.x + Math.sin(ph) * Math.cos(th) * R, r.y + Math.cos(ph) * R - b2 * b2 * 3,
                       r.z + Math.sin(ph) * Math.sin(th) * R];
              pen.part(Rigs.frame(q, 0, 1), 'sph', [0, 0, 0], [1.5, 1.5, 1.5], c, { m: 'neon', a: fade });
            }
          }
        }
      };
      return me;
    });

    // --------------------------------- the cable car up the mountain
    Rigs.register('corniche_cablecar', function (spec) {
      var A = spec.a_p || [spec.p[0], 59, spec.p[2] + 22], B = spec.b_p || [spec.p[0], 172, spec.p[2] + 132];
      var me = { radius: 1e5, at: A, kind: 'corniche_cablecar' };
      me.draw = function (pen, t) {
        if (pen.away(A) > 1300) return;
        var sa = Rigs.frame([A[0], A[1], A[2] + 4], 0, 1), sb = Rigs.frame([B[0], B[1], B[2] + 4], 0, 1);
        pen.part(sa, 'box', [0, 3, 0], [10, 6, 8], '#f2ece0');
        pen.part(sa, 'box', [0, 6.4, 0], [11, 0.8, 9], '#c4603a');
        pen.part(sb, 'box', [0, 3, 0], [10, 6, 8], '#f2ece0');
        pen.part(sb, 'box', [0, 6.4, 0], [11, 0.8, 9], '#c4603a');
        for (var s = -1; s <= 1; s += 2) pen.rod([A[0] + s * 1.6, A[1] + 5.6, A[2]], [B[0] + s * 1.6, B[1] + 5.6, B[2]], 0.15, '#2a2a2a');
        for (var c = 0; c < 2; c++) {
          var k = (t / 50 + c * 0.5) % 1;
          var u = k < 0.5 ? k * 2 : 2 - k * 2;
          u = u * u * (3 - 2 * u);
          var p = [A[0] + (c ? 1.6 : -1.6), A[1] + 5.6 + (B[1] - A[1]) * u, A[2] + (B[2] - A[2]) * u];
          var f = Rigs.frame(p, 0, 1.4);
          pen.part(f, 'box', [0, -1.2, 0], [0.2, 2.4, 0.2], '#3a3a3a');
          pen.part(f, 'rbox', [0, -4.0, 0], [3.2, 3.2, 4.4], c ? '#e83a2a' : '#ffd23a');
          pen.part(f, 'box', [0, -3.6, 0], [3.3, 1.2, 4.5], '#cfe8ff', { m: 'glass', a: 0.6 });
        }
      };
      return me;
    });

    // ------------------- a tyre loose in town, bouncing down the steps
    Rigs.register('corniche_tyre', function (spec, ctx) {
      var pts = spec.points || [];
      var segs = [], total = 0;
      for (var i = 1; i < pts.length; i++) { var l = dist(pts[i - 1], pts[i]); segs.push(l); total += l; }
      var me = { radius: total / 2 + 60, at: spec.p, kind: 'corniche_tyre', last: -10 };
      var SPEED = 9, PERIOD = total / SPEED + 45, seed = Math.abs(spec.p[0]) * 0.37;
      function where(t) {
        var s = ((t + seed) % PERIOD) * SPEED;
        if (s > total || !segs.length) return null;
        for (var i = 0; i < segs.length; i++) {
          if (s <= segs[i]) {
            var a = pts[i], b = pts[i + 1], u = s / segs[i];
            var p = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
            var drop = a[1] - b[1], down = drop > 0.5;
            if (down) p[1] += Math.abs(Math.sin(u * Math.PI * Math.max(2, Math.round(drop)))) * 1.4;
            return { p: p, yaw: Math.atan2(b[0] - a[0], b[2] - a[2]), roll: s / 1.4, down: down };
          }
          s -= segs[i];
        }
        return null;
      }
      me.update = function (dt, t) {
        var w = where(t);
        if (!w || !w.down || t - me.last < 0.5) return;
        var v = ctx.viewer ? ctx.viewer() : null;
        if (v && dist(v.eye, w.p) < 60 && ctx.sound) { me.last = t; ctx.sound('br_corniche_boing', w.p, 0.8); }
      };
      me.draw = function (pen, t) {
        var w = where(t);
        if (!w) return;
        var f = child(Rigs.frame([w.p[0], w.p[1] + 0.2, w.p[2]], w.yaw, 1), [0, 0, 0], w.roll, 0, 0);
        pen.part(f, 'cyl', [0, 0, 0], [2.8, 1.2, 2.8], '#1e1e22', { rz: Math.PI / 2 });
        pen.part(f, 'cyl', [0, 0, 0], [1.6, 1.24, 1.6], '#9a9aa2', { rz: Math.PI / 2, m: 'metal' });
        pen.part(f, 'box', [0.64, 0, 0], [0.06, 2.2, 0.4], '#ffd23a');
      };
      return me;
    });

    // ------------------------------------------------- bunting, strung
    Rigs.register('corniche_bunting', function (spec) {
      var pts = spec.points || [];
      var cols = ['#e83a2a', '#f2f2f2', '#2a6ad8', '#ffd23a', '#2ab84a'];
      var a0 = pts[0] || spec.p, a1 = pts[pts.length - 1] || spec.p;
      var me = { radius: dist(a0, a1) / 2 + 40, at: [(a0[0] + a1[0]) / 2, a0[1], (a0[2] + a1[2]) / 2], kind: 'corniche_bunting' };
      var seed = Math.abs(Math.round(spec.seed || 0));
      me.draw = function (pen, t) {
        for (var s = 1; s < pts.length; s++) {
          var a = pts[s - 1], b = pts[s];
          var L = dist(a, b), n = Math.max(6, Math.floor(L / 2.4));
          var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + Math.PI / 2;
          var prev = a;
          for (var i = 1; i <= n; i++) {
            var u = i / n;
            var p = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - Math.sin(u * Math.PI) * Math.min(4, L * 0.05),
                     a[2] + (b[2] - a[2]) * u];
            pen.rod(prev, p, 0.07, '#e8e8e8');
            if (i < n && (pen.near || i % 2 === 0)) {
              var pf = child(Rigs.frame(p, yaw, 1), [0, 0, 0], Math.sin(t * 3.4 + i * 0.7 + seed) * 0.35, 0, 0);
              pen.part(pf, 'cone', [0, -0.8, 0], [1.3, 1.6, 0.06], cols[(i + s + seed) % cols.length], { rx: Math.PI });
            }
            prev = p;
          }
        }
      };
      return me;
    });

    // ------------------------------------------- the airship over the bay
    Rigs.register('corniche_blimp', function (spec) {
      var R = spec.r || 240;
      var me = { radius: 1e5, at: spec.p, kind: 'corniche_blimp' };
      me.draw = function (pen, t) {
        var a = t * 0.02;
        var at = [spec.p[0] + Math.sin(a) * R, spec.p[1] + Math.sin(t * 0.17) * 4, spec.p[2] + Math.cos(a) * R * 0.45];
        if (pen.away(at) > 1500) return;
        var f = Rigs.frame(at, a + Math.PI / 2, 1);
        pen.part(f, 'sph', [0, 0, 0], [13, 13, 44], '#e8eaee');
        pen.part(f, 'box', [0, -7.0, 2], [3.4, 2.6, 8], '#d8dce0');
        pen.part(f, 'box', [0, -7.0, 3.6], [3.5, 1.0, 4], '#1a2a4a', { m: 'glass' });
        for (var k = 0; k < 4; k++) {
          pen.part(child(f, [0, 0, -19], 0, 0, k * Math.PI / 2), 'box', [0, 5.6, 0], [0.4, 6, 6], '#e83a2a');
        }
        for (var s = -1; s <= 1; s += 2) {
          pen.part(f, 'box', [s * 6.0, 0, 1], [0.1, 4.0, 18], '#1a1a1a', { dec: 't~CORNICHE GP~#1a1a1a~#ffd23a~4.50' });
        }
        pen.part(child(f, [0, -7.0, -2.4], 0, 0, t * 20), 'box', [0, 0, 0], [3.2, 0.15, 0.3], '#2a2a2a');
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
    var LIGHTS = [0.55, 1.05, 1.55, 2.05, 2.55], OUT_AT = 3.15;

    Intro.register('br_corniche', {
      tagline: 'Lights out. Flags out. Away we go.',
      accent: '#ff3a3a',
      cues: [[0.55, 'br_corniche_light', 0.6], [1.05, 'br_corniche_light', 0.6], [1.55, 'br_corniche_light', 0.6],
             [2.05, 'br_corniche_light', 0.6], [2.55, 'br_corniche_light', 0.6], [3.15, 'br_corniche_go', 0.9],
             [3.4, 'br_corniche_engine', 0.9], [4.2, 'br_corniche_cheer', 0.6]],
      shakes: [[3.25, 8, 0.5]],
      tagY: 846, tagAt: 4.4,
      setup: function (r) {
        var d = { crowd: [], houses: [], lines: [] };
        for (var i = 0; i < 160; i++) d.crowd.push({ x: r() * VW, y: between(r, 560, 640), c: ['#e83a2a', '#2a6ad8', '#ffd23a', '#f2f2f2', '#2ab84a'][Math.floor(r() * 5)], ph: r() * 6 });
        var x = -20;
        while (x < VW + 40) { var w = between(r, 60, 110); d.houses.push({ x: x, w: w, h: between(r, 80, 170), c: ['#f2b48a', '#f2d36a', '#e8a0a0', '#9ad8b8', '#9ac8f0'][Math.floor(r() * 5)] }); x += w; }
        for (i = 0; i < 40; i++) d.lines.push({ y: between(r, 600, 860), l: between(r, 200, 600), o: r() * VW });
        return d;
      },
      draw: function (ctx, t, d) {
        var go = t > OUT_AT;
        var sky = ctx.createLinearGradient(0, 0, 0, 540);
        sky.addColorStop(0, '#2f86e0'); sky.addColorStop(1, '#c8ecff');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, 540);
        // the town up the hill, the sea at the side, the grandstand
        d.houses.forEach(function (hs) {
          ctx.fillStyle = hs.c; ctx.fillRect(hs.x, 500 - hs.h, hs.w - 4, hs.h + 40);
          ctx.fillStyle = '#c4603a'; ctx.fillRect(hs.x - 3, 500 - hs.h - 10, hs.w + 2, 12);
          ctx.fillStyle = 'rgba(40,70,100,0.5)';
          for (var wy = 500 - hs.h + 20; wy < 480; wy += 34) ctx.fillRect(hs.x + 12, wy, 12, 16);
        });
        ctx.fillStyle = '#1f8fd8'; ctx.fillRect(0, 500, VW, 40);
        ctx.fillStyle = '#2a6aa8'; ctx.fillRect(0, 540, VW, 110);
        d.crowd.forEach(function (c) {
          var up = go ? Math.abs(Math.sin(t * 9 + c.ph)) * 8 : 0;
          ctx.fillStyle = c.c; ctx.fillRect(c.x, c.y - up, 8, 12);
          ctx.fillStyle = '#f5cd30'; ctx.fillRect(c.x + 1, c.y - 8 - up, 6, 6);
        });
        // the track: asphalt in perspective, kerbs, the grid line
        ctx.fillStyle = '#4a4e56';
        ctx.beginPath(); ctx.moveTo(0, 650); ctx.lineTo(VW, 650); ctx.lineTo(VW, VH); ctx.lineTo(0, VH); ctx.fill();
        for (var k = 0; k < 20; k++) {
          ctx.fillStyle = k % 2 ? '#e83a2a' : '#f2f2f2';
          ctx.fillRect(k * 80, 650, 80, 12);
        }
        ctx.fillStyle = '#f2f2f2'; ctx.fillRect(0, 760, VW, 8);
        // the gantry and its five pairs of red lights
        ctx.fillStyle = '#1a1a1e'; ctx.fillRect(360, 70, 880, 150);
        ctx.fillRect(380, 220, 20, 440); ctx.fillRect(1200, 220, 20, 440);
        for (var i = 0; i < 5; i++) {
          var cx = 470 + i * 165;
          ctx.fillStyle = '#2a2a30'; K.roundRect(ctx, cx - 56, 92, 112, 108, 12); ctx.fill();
          for (var row = 0; row < 2; row++) {
            var on = !go && t >= LIGHTS[i];
            var y = 120 + row * 52;
            ctx.fillStyle = on ? '#ff2a1a' : '#3a1a18';
            ctx.beginPath(); ctx.arc(cx - 22, y, 20, 0, TAU2); ctx.fill();
            ctx.beginPath(); ctx.arc(cx + 22, y, 20, 0, TAU2); ctx.fill();
            if (on) additive(ctx, function () { dot(ctx, '#ff3a1a', cx - 22, y, 46, 0.8); dot(ctx, '#ff3a1a', cx + 22, y, 46, 0.8); });
          }
        }
        // lights out: a car blurs across, speed lines, the crowd on its feet
        if (go) {
          var k2 = seg(t, OUT_AT, OUT_AT + 0.7);
          var cx2 = lerp(-500, VW + 600, outCubic(k2));
          ctx.save(); ctx.translate(cx2, 780);
          ctx.fillStyle = '#e83a2a';
          ctx.beginPath(); ctx.moveTo(-220, 20); ctx.lineTo(-200, -30); ctx.lineTo(60, -40); ctx.lineTo(220, -14); ctx.lineTo(240, 20); ctx.fill();
          ctx.fillStyle = '#1a1a1e'; ctx.fillRect(-60, -70, 70, 32);
          ctx.fillStyle = '#f2f2f2'; ctx.fillRect(-240, -60, 50, 30); ctx.fillRect(200, 6, 70, 14);
          ctx.fillStyle = '#111'; ctx.beginPath(); ctx.arc(-140, 26, 34, 0, TAU2); ctx.arc(140, 26, 34, 0, TAU2); ctx.fill();
          ctx.restore();
          ctx.strokeStyle = 'rgba(255,255,255,0.7)'; ctx.lineWidth = 3;
          d.lines.forEach(function (ln) {
            var x = (ln.o - (t - OUT_AT) * 2400) % (VW + 600);
            ctx.beginPath(); ctx.moveTo(x, ln.y); ctx.lineTo(x + ln.l * (1 - k2 * 0.5), ln.y); ctx.stroke();
          });
          if (t < OUT_AT + 0.6) {
            ctx.save(); ctx.globalAlpha = (1 - seg(t, OUT_AT, OUT_AT + 0.6)) * 0.9;
            ctx.font = 'bold 120px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.fillStyle = '#ffffff';
            ctx.fillText('LIGHTS OUT', 800, 470);
            ctx.restore();
          }
        }
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'Corniche Grand Prix').toUpperCase();
        // a chequered banner rolls out across the top, the name on a strip
        var k = outCubic(seg(t, 3.6, 4.3));
        if (k <= 0) return;
        var W = 1200 * k, H = 150, x0 = 800 - W / 2, y0 = 330;
        ctx.save();
        ctx.beginPath(); ctx.rect(x0, y0, W, H); ctx.clip();
        for (var i = 0; i < 40; i++) {
          for (var j = 0; j < 5; j++) {
            ctx.fillStyle = (i + j) % 2 ? '#111111' : '#f8f8f8';
            ctx.fillRect(200 + i * 30, y0 + j * 30, 30, 30);
          }
        }
        ctx.fillStyle = '#e83a2a'; ctx.fillRect(x0, y0 + 36, W, 78);
        var size = fitSize(ctx, name, 'bold #px ' + K.HEAVY, 70, 1100, 0.06);
        ctx.font = 'italic bold ' + size + 'px ' + K.HEAVY;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#ffffff';
        K.spaced(ctx, name, 800, y0 + 77, size * 0.06);
        ctx.restore();
        ctx.fillStyle = '#d8d8d8'; ctx.fillRect(x0 - 10, y0 - 10, 10, H + 20); ctx.fillRect(x0 + W, y0 - 10, 10, H + 20);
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
    Thumbs.registerWorld('br_corniche', {
      camera: [[-58, 36, 96], [10, 8, -14], 50],
      sky: { top: '#2f86e0', horizon: '#c8ecff', sun: [0.3, 0.8, 0.5], clouds: 0.25, tint: '#ffffff' },
      build: function (parts, k) {
        k.box([0, -0.5, 0], [200, 1, 160], '#e2d8c2', { st: 1 });
        k.box([0, -0.3, 40], [200, 0.6, 50], '#1f8fd8', { m: 'glass', a: 0.85 });
        // the straight with its kerbs and grid
        k.box([0, 0.15, 0], [160, 0.3, 14], '#4a4e56');
        for (var i = 0; i < 20; i++) k.box([-76 + i * 8, 0.32, 7.4], [8, 0.1, 1.2], i % 2 ? '#e83a2a' : '#f2f2f2');
        // racing cars on it
        [[-14, -3, '#e83a2a'], [8, 3, '#2a6ad8'], [26, -2, '#ffd23a']].forEach(function (c) {
          k.box([c[0], 1.0, c[1]], [9, 1.2, 2.4], c[2]);
          k.box([c[0] - 0.6, 1.7, c[1]], [3.4, 0.6, 1.6], '#1a1a1e');
          k.box([c[0] + 4.8, 0.5, c[1]], [1.0, 0.3, 4.2], c[2]);
          k.box([c[0] - 4.2, 2.1, c[1]], [1.0, 0.3, 3.6], c[2]);
          for (var w = -1; w <= 1; w += 2) for (var z = -1; z <= 1; z += 2) k.shape('cyl', [c[0] + w * 3, 0.8, c[1] + z * 1.9], [1.4, 1.0, 1.4], '#1a1a1e', { r: [Math.PI / 2, 0, 0] });
        });
        // the grandstand on the promenade, its crowd, the harbour and a yacht
        k.box([-10, 0.75, 19], [120, 1.5, 16], '#e8dcc8', { st: 1 });
        for (var s = 0; s < 5; s++) k.box([-10, 2.5 + s, 13 + s * 2.4], [60, 2, 2.4], s % 2 ? '#2a6aa8' : '#3a7ab8', { st: 1 });
        for (var c2 = 0; c2 < 26; c2++) k.box([-38 + c2 * 2.2, 4.2 + (c2 % 5), 13 + (c2 % 5) * 2.4], [1.2, 1.6, 0.8], ['#e83a2a', '#ffd23a', '#2a6ad8', '#f2f2f2'][c2 % 4]);
        k.box([-10, 12, 22], [64, 0.6, 8], '#f2f2f2');
        k.box([40, 1.2, 46], [8, 2.4, 22], '#f8f8f4', { st: 1 });
        k.box([40, 3.4, 44], [6, 2, 10], '#f8f8f4');
        // the town climbing its terraces behind the pits: limestone faces,
        // pastel houses, terracotta roofs, stairs up the faces
        var pastel = ['#f2b48a', '#f2d36a', '#e8a0a0', '#9ad8b8', '#9ac8f0', '#f6ecd8', '#d8b8e8'];
        for (var tz = 0; tz < 5; tz++) {
          var ty = 3 + tz * 4, z0 = -14 - tz * 14;
          k.box([-10, ty / 2 - 0.25, z0 - 7], [180, ty - 0.5, 14], '#d9c49a');
          k.box([-10, ty - 0.25, z0 - 7], [180, 0.5, 14], '#e2d8c2', { st: 1 });
          for (var hx = 0; hx < 9; hx++) {
            var x = -92 + hx * 19 + (tz % 2) * 8, hh = 8 + ((hx + tz) % 3) * 3;
            k.box([x, ty + hh / 2, z0 - 10], [15, hh, 8], pastel[(hx * 2 + tz) % pastel.length]);
            k.box([x, ty + hh + 0.5, z0 - 10], [16.2, 1, 8.6], '#c4603a', { st: 1 });
            k.box([x - 3, ty + hh * 0.6, z0 - 5.9], [2.2, 2.8, 0.2], '#3a6a9a');
            k.box([x + 3, ty + hh * 0.6, z0 - 5.9], [2.2, 2.8, 0.2], '#3a6a9a');
          }
          k.box([-30 + tz * 9, ty - 1.5, z0 + 1], [6, 3, 2], '#cfc3a8');
        }
        // the hotel on its garden hill, the grand stair up its front
        for (var g = 0; g < 4; g++) {
          k.box([68 + g * 3, 2 * g + 1, -12], [44 - g * 6, 2, 60 - g * 8], g % 2 ? '#78b25a' : '#8cc46a', { st: 1 });
        }
        k.box([74, 15, -12], [22, 14, 30], '#f6ecd8');
        k.box([74, 23, -12], [20, 2, 28], '#4a5a6a');
        k.shape('hemi', [74, 25, -12], [10, 6, 10], '#4a8aa8');
        k.box([60, 4, -12], [6, 8, 10], '#f8f8f4', { st: 1 });
        // the bridge high overhead, the mountain beyond
        k.box([-4, 36, 0], [8, 1.2, 180], '#b8bec6');
        k.shape('cyl', [-4, 18, -24], [3, 36, 3], '#c8ccd2');
        k.box([-4, 37.2, 0], [8.2, 0.4, 180], '#e83a2a');
        [[-80, 50, '#e2d2b0'], [-30, 62, '#d6c49e'], [30, 56, '#cab690'], [80, 66, '#e2d2b0']].forEach(function (m) {
          k.box([m[0], m[1] / 2, -110], [52, m[1], 30], m[2]);
          k.box([m[0], m[1] + 0.8, -110], [48, 1.6, 26], '#7a9a56');
        });
        [[-60, -6], [44, -8], [-30, 28], [20, 30]].forEach(function (p) {
          k.shape('cyl', [p[0], 6, p[1]], [1.2, 12, 1.2], '#9a7a52');
          k.shape('sph', [p[0], 12.5, p[1]], [8, 2.4, 8], '#3a9a3a');
        });
        // a blue runner across the straight with red's flag
        k.player(0, -6, 1.6, { anim: 'run', time: 0.3, holding: flagItem('#c4281c'), wear: cap('#0d69ac') });
        k.player(-20, -8, 1.4, { anim: 'run', time: 0.8, wear: cap('#c4281c') });
        k.tracer([-19.4, 4.6, -8.4], [-0.6, 3.6, -6.2]);
      }
    });
  }
})(window);
