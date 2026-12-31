/* Plunder Bay's rides, the Game View half (app/game/worlds/plunder_rides.py
   has the rules and does the carrying: a line down from a masthead, a rope to
   swing on, a mortar that fires pirates, a raft on its rope).

     PBRides.make(spec) -> {spec, time, at(tau) -> {p, v, done}}
         a ride's line, from the numbers the server moves riders by (Ride.at
         in plunder_rides.py is this same sum): ``p`` is where a rider's feet
         are ``tau`` seconds in, ``v`` how fast they are going
     PBRides.rider(client, send, now)
         your own body on one: the plugin (plunder_bay.js) hands it the map's
         rides, the ``ride`` and ``unride`` messages and every step
     PBRides.HANG
         how far over their feet a rider's hands are

   and what a ride looks like when its island does not draw it, the rig
   ``pb_ride`` (coast.py puts one in for each, or one for a ride and the
   same thing the other way, whose number is ``back``): ``look``

     zip      a block running on the rope, a bar under it to hang from; it
              goes with whoever is on it and runs back for the next
     swing    a rope from its beam with a knot and a loop, waiting at the pad
     mortar   the muzzle under your feet: a glowing rim, a fuse, the bang
     raft     a raft of barrels and planks that goes over with you
     none     the island draws it all itself

   A rig of an island's own that goes along with a ride hears ``ride`` as an
   event ({i, id}) and follows it with PBRides.make(spec.ride). */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function dist(a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); }

  function make(spec) {
    var a = spec.a, b = spec.b;
    if (spec.kind === 'arc') {
      var T = spec.time, g = spec.g || 62;
      return { spec: spec, time: T, at: function (tau) {
        var s = clamp(tau, 0, T), u = s / T;
        return { p: [a[0] + (b[0] - a[0]) * u, a[1] + spec.vy * s - 0.5 * g * s * s, a[2] + (b[2] - a[2]) * u],
                 v: [(b[0] - a[0]) / T, spec.vy - g * s, (b[2] - a[2]) / T], done: tau >= T };
      } };
    }
    var pts = spec.path || [a, b], lens = [0];
    for (var i = 1; i < pts.length; i++) lens.push(lens[i - 1] + dist(pts[i - 1], pts[i]));
    var L = lens[lens.length - 1], V = Math.max(1, spec.speed || 30);
    var ease = Math.min(spec.ease === undefined ? 0.45 : spec.ease, L / V), time = L / V + ease;
    var e = Math.max(1e-6, ease);
    return { spec: spec, time: time, at: function (tau) {
      var t = clamp(tau, 0, time), s, v;
      if (t < e) { s = V * t * t / (2 * e); v = V * t / e; }
      else if (t < time - e) { s = V * (t - e / 2); v = V; }
      else { s = L - V * (time - t) * (time - t) / (2 * e); v = V * (time - t) / e; }
      for (var k = 1; k < pts.length; k++) {
        if (s > lens[k] && k < pts.length - 1) continue;
        var seg = Math.max(1e-6, lens[k] - lens[k - 1]), f = clamp((s - lens[k - 1]) / seg, 0, 1);
        var p = pts[k - 1], q = pts[k];
        return { p: [p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, p[2] + (q[2] - p[2]) * f],
                 v: [(q[0] - p[0]) / seg * v, (q[1] - p[1]) / seg * v, (q[2] - p[2]) / seg * v],
                 done: tau >= time };
      }
      return { p: b.slice(), v: [0, 0, 0], done: true };
    } };
  }

  /* Your own body on a ride.  The server moves it; so does this, along the
     same line from the moment the word came, and hands it back at the end. */
  function rider(client, send, now) {
    var list = [], on = null;
    function off() { on = null; }
    return {
      map: function (specs) { list = (specs || []).map(make); off(); },
      reset: off,
      riding: function () { return on ? on.line.spec : null; },
      /* the ride whose pad (x, y, z) is on, if any */
      pad: function (p) {
        for (var i = 0; i < list.length; i++) {
          var s = list[i].spec;
          if (Math.abs(p[1] - s.a[1]) < 1.4 && Math.hypot(p[0] - s.a[0], p[2] - s.a[2]) < (s.r || 2.4)) return s;
        }
        return null;
      },
      message: function (msg) {
        if (String(msg.id) !== String(client.myId)) return;
        if (msg.k === 'unride') {
          if (on && client.local) client.local.vel = on.line.at(now() - on.t0).v.slice();
          off();
          return;
        }
        var line = msg.r ? make(msg.r) : list[msg.i];
        // (whoever boards with the jump key down has to let go of it first)
        if (line) on = { line: line, t0: now(), held: !!(client.keys && client.keys.jump) };
      },
      /* true while the body is the ride's */
      step: function (local, result) {
        if (!on) return false;
        if (local.alive === false) { off(); return false; }
        var spec = on.line.spec, tau = now() - on.t0, at = on.line.at(tau);
        local.pos[0] = at.p[0]; local.pos[1] = at.p[1]; local.pos[2] = at.p[2];
        local.vel = [0, spec.pose === 'jump' ? 2 : at.v[1], 0];
        result.grounded = false;
        result.landed = false;
        var jump = !!(client.keys && client.keys.jump);
        if (!jump) on.held = false;
        if (at.done) {
          var dx = spec.b[0] - spec.a[0], dz = spec.b[2] - spec.a[2], n = Math.hypot(dx, dz) || 1;
          var hop = spec.hop === undefined ? 6 : spec.hop;
          local.vel = [dx / n * hop, 0, dz / n * hop];
          off();
          send('down');
        } else if (spec.drop && jump && !on.held && tau > 0.35) {
          local.vel = at.v.slice();
          off();
          send('letgo');
        }
        return true;
      }
    };
  }

  var PB = global.PBRides = { make: make, rider: rider, HANG: 6.9 };

  // ============================================================== the looks
  var Rigs = global.Rigs;
  if (!Rigs) return;
  var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;

  Rigs.register('pb_ride', function (spec, ctx) {
    var R = spec.ride, line = make(R), look = spec.look || 'zip', H = PB.HANG;
    var a = R.a, b = R.b, r = R.r || 2.4, c = spec.colour || '#ffcf7a', rope = spec.rope || '#c8a878';
    var heading = Math.atan2(b[0] - a[0], b[2] - a[2]);
    var me = { left: -100, radius: dist(a, b) / 2 + 40,
               at: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2] };
    var SOUND = { zip: 'pb_ride_zip', swing: 'pb_ride_swing', mortar: 'pb_ride_mortar', raft: 'pb_ride_raft' };

    me.event = function (kind, msg) {
      if (kind !== 'ride' || !msg || (msg.i !== spec.i && msg.i !== spec.back)) return;
      me.left = Rigs.clock();
      me.over = msg.i === spec.i;
      if (ctx && ctx.sound && SOUND[look]) ctx.sound(SOUND[look], a, look === 'mortar' ? 1 : 0.8);
      var P = look === 'mortar' && ctx && ctx.particles ? ctx.particles() : null;
      if (P) {
        for (var k = 0; k < 14; k++) {
          var w = Math.random() * TAU, v = 4 + Math.random() * 9;
          P.spawn({ p: [a[0], a[1] + 0.6, a[2]], v: [Math.cos(w) * v, 3 + Math.random() * 10, Math.sin(w) * v],
            life: 1.5, size: 2.4, grow: 2.6, gravity: 1, spin: 1, blend: 'normal', shape: 'puff', colors: ['#fff0d0', '#c8c4bc', '#7a7672'] });
        }
      }
    };

    /* Where the moving part of it is: along with its rider, at the far end a
       moment, back empty, waiting -- or, where there is a way back, on the
       side it was last taken to. */
    function along(t) {
      var age = t - me.left, T = line.time, wait = 0.6, home = T + wait + Math.max(1.2, T * 0.9);
      if (spec.back !== undefined) {
        if (me.over === undefined) return 0;
        return me.over ? Math.min(age, T) : Math.max(0, T - age);
      }
      if (age < T) return age;
      if (age < T + wait) return T;
      if (age < home) { var k = (age - T - wait) / (home - T - wait); return T * (1 - k * k * (3 - 2 * k)); }
      return 0;
    }

    function drawPad(pen, t) {
      ring(pen, t, a, heading);
      if (spec.back !== undefined) ring(pen, t, b, heading + Math.PI);
      // and where it puts you down
      else if (pen.near) pen.part(frame(b, 0, 1), 'torus', [0, 0.1, 0], [3.4, 0.14, 3.4], c, { m: 'neon', a: 0.22 });
    }
    function ring(pen, t, at, yaw) {
      // a coil of rope laid round where you stand, and which way it goes
      var f = frame(at, yaw, 1), beat = 0.5 + 0.5 * Math.sin(t * 3 + at[0]);
      pen.part(f, 'torus', [0, 0.14, 0], [r * 2.1, 0.55, r * 2.1], rope);
      if (!pen.near) return;
      pen.part(f, 'torus', [0, 0.32, 0], [r * 1.98, 0.4, r * 1.98], '#a88858');
      pen.part(f, 'torus', [0, 0.2, 0], [r * 1.6, 0.12, r * 1.6], c, { m: 'neon', a: 0.3 + 0.4 * beat });
      for (var k = 0; k < 3; k++) {
        var lit = (t * 1.8 - k * 0.45) % 1.5;
        lit = Math.max(0, 1 - (lit < 0 ? lit + 1.5 : lit) * 1.5);
        pen.part(f, 'tri', [0, 0.08, -r * 0.45 + k * r * 0.45], [1.3, 0.9, 0.2], c, { rx: Math.PI / 2, m: 'neon', a: 0.2 + 0.7 * lit });
      }
    }

    function drawZip(pen, t) {
      var tau = along(t), at = line.at(tau), run = Math.min(1, Math.hypot(at.v[0], at.v[1], at.v[2]) / 30);
      var sway = Math.sin(t * 5 + a[2]) * (0.05 + 0.12 * run), spin = (tau * (R.speed || 30)) % TAU;
      var f = child(frame([at.p[0], at.p[1] + H, at.p[2]], heading, 1), [0, 0, 0], 0, 0, sway);
      pen.part(f, 'box', [0, 0.1, 0], [0.3, 0.9, 1.5], '#5a3a22');
      pen.part(f, 'cyl', [0, 0.34, 0.42], [0.62, 0.36, 0.62], '#8a8f96', { rx: spin, rz: Math.PI / 2, m: 'metal' });
      pen.part(f, 'cyl', [0, 0.34, -0.42], [0.62, 0.36, 0.62], '#8a8f96', { rx: spin, rz: Math.PI / 2, m: 'metal' });
      pen.part(f, 'box', [0, -0.7, 0], [0.12, 0.9, 0.12], rope);
      pen.part(f, 'cyl', [0, -1.12, 0], [0.26, 2.8, 0.26], '#7a5232', { rz: Math.PI / 2 });
      if (pen.near) {
        pen.part(f, 'sph', [1.4, -1.12, 0], [0.4, 0.4, 0.4], '#c8a040', { m: 'metal' });
        pen.part(f, 'sph', [-1.4, -1.12, 0], [0.4, 0.4, 0.4], '#c8a040', { m: 'metal' });
        pen.part(f, 'box', [0, -1.75, 0.1], [0.5, 0.8, 0.06], c, { rx: 0.25 * run + 0.1 * Math.sin(t * 7) });
      }
    }

    function drawSwing(pen, t) {
      // it hangs from its beam at ``pivot``, tied back at the pad until it goes
      var pivot = spec.pivot_p || [me.at[0], a[1] + 24, me.at[2]];
      var at = line.at(along(t)).p, hand = [at[0], at[1] + H, at[2]];
      if (t - me.left > line.time * 3) hand[1] += Math.sin(t * 1.3 + a[0]) * 0.12;
      pen.rod(pivot, hand, 0.24, rope);
      var dx = hand[0] - pivot[0], dy = hand[1] - pivot[1], dz = hand[2] - pivot[2], n = Math.hypot(dx, dy, dz) || 1;
      var tail = [hand[0] + dx / n * 2.2, hand[1] + dy / n * 2.2, hand[2] + dz / n * 2.2];
      pen.rod(hand, tail, 0.24, rope);
      var knot = frame(hand, heading, 1);
      pen.part(knot, 'sph', [0, 0.1, 0], [0.6, 0.6, 0.6], '#a88858');
      if (pen.near) {
        pen.part(frame(tail, heading, 1), 'torus', [0, -0.4, 0], [1.0, 0.6, 1.0], rope, { rx: Math.PI / 2 });
        pen.part(knot, 'box', [0.3, -0.5, 0], [0.5, 1.0, 0.06], c, { rz: 0.2 * Math.sin(t * 4) });
      }
    }

    function drawMortar(pen, t) {
      var age = t - me.left, f = frame(a, heading, 1), beat = 0.5 + 0.5 * Math.sin(t * 5);
      pen.part(f, 'torus', [0, 0.1, 0], [r * 2.5, 1.6, r * 2.5], '#8a6a2a', { m: 'metal' });
      pen.part(f, 'torus', [0, 0.22, 0], [r * 2.0, 0.3, r * 2.0], c, { m: 'neon', a: 0.4 + 0.4 * beat });
      if (pen.near) {
        // the fuse at the breech, spitting while it waits
        var s = point(f, [0, -0.6, -r * 1.5]);
        pen.part(frame(s, 0, 1), 'cyl', [0, 0.3, 0], [0.16, 0.9, 0.16], '#d8c8a0', { rx: -0.5 });
        pen.part(frame(s, t * 9, 1), 'star', [0, 0.85, -0.2], [0.7 + 0.3 * beat, 0.7 + 0.3 * beat, 0.1], '#ffe08a', { m: 'neon', a: 0.9 });
      }
      if (age < 0.5) {
        var z = age / 0.5;
        pen.part(f, 'sph', [0, 1 + z * 4, 0], [r * (2 + z * 3), r * (2 + z * 3), r * (2 + z * 3)], '#ffd890', { m: 'neon', a: 0.75 * (1 - z) });
        pen.part(f, 'torus', [0, 0.4 + z, 0], [r * (2 + z * 5), 0.7, r * (2 + z * 5)], '#ffffff', { m: 'neon', a: 0.7 * (1 - z) });
      }
    }

    function drawRaft(pen, t) {
      var tau = along(t), at = line.at(tau).p, bob = Math.sin(t * 1.7 + a[0]) * 0.08;
      var f = child(frame([at[0], at[1] + bob, at[2]], heading, 1), [0, 0, 0], Math.sin(t * 1.1) * 0.02, 0, Math.sin(t * 1.4) * 0.025);
      for (var k = 0; k < 6; k++) pen.part(f, 'box', [-2.75 + k * 1.1, -0.1, 0], [1.02, 0.3, 6.4], k % 2 ? '#9a7a52' : '#8a6a44');
      for (var s = -1; s <= 1; s += 2) {
        pen.part(f, 'box', [0, 0.1, s * 2.7], [6.6, 0.16, 0.5], '#6a4a2e');
        pen.part(f, 'cyl', [-1.9, -0.8, s * 1.9], [1.5, 2.2, 1.5], '#7a5232', { rx: Math.PI / 2 });
        pen.part(f, 'cyl', [1.9, -0.8, s * 1.9], [1.5, 2.2, 1.5], '#7a5232', { rx: Math.PI / 2 });
        if (pen.near) pen.part(f, 'cyl', [s * 3.0, 1.6, -2.9], [0.3, 3.4, 0.3], '#6a4a2e');
      }
      var P = tau > 0 && tau < line.time && ctx && ctx.particles ? ctx.particles() : null;
      if (P && Math.random() < 0.5) {
        var w = point(f, [(Math.random() - 0.5) * 6, -0.7, -3.2]);
        P.spawn({ p: w, v: [(Math.random() - 0.5) * 2, 1.5, (Math.random() - 0.5) * 2], life: 0.7, size: 0.7, grow: 0.5,
          gravity: -6, spin: 1, blend: 'normal', shape: 'puff', colors: ['#ffffff', '#d0ecf4'] });
      }
    }

    var DRAW = { zip: drawZip, swing: drawSwing, mortar: drawMortar, raft: drawRaft };
    me.draw = function (pen, t) {
      drawPad(pen, t);
      if (DRAW[look]) DRAW[look](pen, t);
    };
    return me;
  });

  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('pb_ride_zip', function (vol) {
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 2600, dur: 1.5, gain: 0.14 * vol });
      this.tone({ type: 'sawtooth', freq: 170, freqEnd: 440, dur: 1.3, gain: 0.03 * vol });
    });
    GA.register('pb_ride_swing', function (vol) {
      this.tone({ type: 'triangle', freq: 210, freqEnd: 150, dur: 0.35, gain: 0.07 * vol });
      this.later(180, function () { this.noise({ filter: 'bandpass', freq: 420, freqEnd: 1300, dur: 0.9, gain: 0.16 * vol }); });
    });
    GA.register('pb_ride_mortar', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1500, freqEnd: 90, dur: 1.0, gain: 0.65 * vol });
      this.tone({ type: 'sine', freq: 95, freqEnd: 30, dur: 0.7, gain: 0.5 * vol });
      this.later(120, function () { this.tone({ type: 'sine', freq: 420, freqEnd: 1500, dur: 0.6, gain: 0.06 * vol }); });
    });
    GA.register('pb_ride_raft', function (vol) {
      this.noise({ filter: 'lowpass', freq: 700, freqEnd: 300, dur: 0.9, gain: 0.2 * vol });
      this.tone({ type: 'triangle', freq: 130, freqEnd: 96, dur: 0.5, gain: 0.08 * vol });
    });
  }
})(window);
