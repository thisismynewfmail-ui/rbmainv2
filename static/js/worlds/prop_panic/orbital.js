/* The Starlight Orbital (Prop Panic) -- the place's own client script: its
   moving scenery, its arrival scene and its world-page picture
   (app/game/maps/events/prop_panic/orbital.py builds the station; the
   gravity failure itself is drawn by the world's plugin).

   Rigs (all drawn, none solid):
     orbital_space       the stars all round, the Earth turning below the west
                         windows, a satellite going over, a shooting star
     orbital_wheel       the other hotel: a great wheel turning in the distance
     orbital_rocket      the passenger rocket from Earth, docking and leaving
     orbital_orrery      the solar system turning over the atrium
     orbital_fountain    the low-gravity fountain in the conversation pit
     orbital_bubbles     blobs of water wobbling up out of the zero-g pool
     orbital_lifts       the glass lifts up and down their tubes
     orbital_guests      guests in their best space-age clothes: walking,
                         sitting, sunbathing (and floating, when it goes)
     orbital_swimmers    swimmers doing slow lengths
     orbital_robot       the robot staff: a bellhop, a waiter, a cleaner, the
                         four-armed bartender, a croupier
     orbital_drones      service drones carrying cocktails
     orbital_reactor     the reactor's rings and its glow
     orbital_bridge      the captain, the crew, the holo-globe, the viewscreen
     orbital_garden      misters, the gardener robot, koi in the pond
     orbital_arcade      the screens' games, kids at the cabinets
     orbital_bar         the lounge singer, the dance floor, floating cocktails
     orbital_casino      the roulette wheels, the slot machines
     orbital_cinema      the picture (a rocket to the Moon...), the projector
     orbital_kids        kids bouncing on the moon-castle
     orbital_gym         runners, a boxer, a weightlifter
     orbital_spa         bubbles in the hot tubs, the robot masseur
     orbital_departures  the departures board, flapping
     orbital_shuttle     the seekers' shuttle: its pilot, its lights, its engines
     orbital_spacewalker a spacewalker outside the Orbit Room (stand at the
                         window and wait...)
     orbital_alien       something peeking out of a crawlway vent
     orbital_cat         the crew's cat, in a fishbowl helmet */
(function (global) {
  'use strict';
  var NAME = 'The Starlight Orbital', ACCENT = '#8af0ff';
  var TAU = Math.PI * 2;
  var WHITE = '#eef0f2', CHROME = '#d8dce2', ORANGE = '#f08a2a', TEAL = '#2ab0a8', NEON = '#8af0ff';

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('pp_orb_chime', function (vol) {
      this.tone({ type: 'sine', freq: 1046, dur: 0.5, gain: 0.07 * vol });
      this.later(160, function () { this.tone({ type: 'sine', freq: 1318, dur: 0.7, gain: 0.06 * vol }); });
    });
    GA.register('pp_orb_beep', function (vol) {
      this.tone({ type: 'square', freq: 880, dur: 0.06, gain: 0.03 * vol });
      this.later(90, function () { this.tone({ type: 'square', freq: 1320, dur: 0.06, gain: 0.03 * vol }); });
    });
    GA.register('pp_orb_purr', function (vol) {
      for (var i = 0; i < 4; i++) {
        this.later(i * 260, function () { this.noise({ filter: 'lowpass', freq: 160, dur: 0.22, gain: 0.12 * vol }); });
      }
    });
    GA.register('pp_orb_meow', function (vol) {
      this.tone({ type: 'sine', freq: 700, freqEnd: 1000, dur: 0.2, gain: 0.06 * vol });
      this.later(200, function () { this.tone({ type: 'sine', freq: 1000, freqEnd: 640, dur: 0.3, gain: 0.06 * vol }); });
    });
    GA.register('pp_orb_bloop', function (vol) {
      this.tone({ type: 'sine', freq: 300, freqEnd: 900, dur: 0.18, gain: 0.08 * vol });
      this.later(200, function () { this.tone({ type: 'sine', freq: 420, freqEnd: 1200, dur: 0.2, gain: 0.08 * vol }); });
    });
    GA.register('pp_orb_knock', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 220, function () {
          this.noise({ filter: 'bandpass', freq: 900, dur: 0.06, gain: 0.2 * vol });
          this.tone({ type: 'sine', freq: 180, dur: 0.08, gain: 0.08 * vol });
        });
      }
    });
    GA.register('pp_orb_whoosh', function (vol) {
      this.noise({ filter: 'lowpass', freq: 300, freqEnd: 1400, dur: 1.6, gain: 0.12 * vol });
    });
    GA.register('pp_orb_jackpot', function (vol) {
      var notes = [784, 988, 1175, 1568];
      for (var i = 0; i < notes.length; i++) {
        (function (f, k) { this.later(k * 110, function () { this.tone({ type: 'square', freq: f, dur: 0.12, gain: 0.04 * vol }); }); }).call(this, notes[i], i);
      }
    });
    GA.register('pp_orb_blip', function (vol) {
      this.tone({ type: 'square', freq: 440, freqEnd: 220, dur: 0.1, gain: 0.03 * vol });
    });
  }

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, hash = Rigs.hash;
    var approach = Rigs.approach, approachAngle = Rigs.approachAngle;
    var PP = global.PPRigs || {};

    function twistNow(ctx) {
      var s = ctx && ctx.twist ? ctx.twist() : null;
      return s ? (s.phase || 'idle') : 'idle';
    }
    /* How far into zero-g the station is (0 normally, 1 while the plates
       are down), eased by the caller with ``approach``. */
    function zeroG(ctx) {
      var s = ctx && ctx.twist ? ctx.twist() : null;
      return s && s.kind === 'gravity' && s.phase === 'on' ? 1 : 0;
    }
    function people(ctx) { return ctx && ctx.players ? ctx.players() || [] : []; }
    function nearest(ctx, p, far, dy) {
      var list = people(ctx), best = null, bd = far || 1e9;
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos;
        if (!q) continue;
        var d = Math.hypot(q[0] - p[0], q[2] - p[2]);
        if (d < bd && Math.abs(q[1] - p[1]) < (dy || 10)) { bd = d; best = list[i]; }
      }
      return best ? { p: best.pos, d: bd, who: best } : null;
    }
    function eyeOf(ctx) {
      var v = ctx && ctx.viewer ? ctx.viewer() : null;
      return v && v.eye ? v.eye : null;
    }
    function heard(ctx, p, far) {
      var e = eyeOf(ctx);
      return !!(e && Math.hypot(e[0] - p[0], e[1] - p[1], e[2] - p[2]) < far);
    }
    function sound(ctx, name, p, vol) {
      if (ctx && ctx.sound && heard(ctx, p, 90)) ctx.sound(name, p, vol || 1);
    }
    /* Somebody in a scene: one of the map's mannequins (PPRigs.person,
       static/js/game/mannequin.js).  The guests are told apart by their
       holiday kit -- a bubble helmet, sunnies and a visor, a scarf -- not
       by any outfit; the crew by their caps and headsets. */
    function person(pen, f, o) { return PP.person ? PP.person(pen, f, o) : null; }
    function MQ() { return global.Mannequin; }
    function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
    function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
    var GUESTS = [
      { hat: 'bubble' }, { hat: 'visor', hatColour: '#f08a2a', kit: ['sunnies'] }, { kit: [{ k: 'scarf', c: '#2ab0a8' }] },
      { hat: 'bubble', band: '#f07aa8' }, { hat: 'beret', hatColour: '#8a4ad0', kit: ['lanyard'] },
      { kit: ['sunnies', { k: 'neckerchief', c: '#f4d040' }] }, { hat: 'sunhat', hatColour: '#f4f4f4', band: '#2ab0a8' }];
    var SEAT_H = 1.1;            // the pods' and the chairs' seats
    function guestKit(k) { return GUESTS[((k % GUESTS.length) + GUESTS.length) % GUESTS.length]; }
    /* A guest drawn in pose ``o`` (Mannequin's), wearing guest ``k``'s kit. */
    function guest(pen, f, k, o) {
      var M = MQ();
      return M ? person(pen, f, M.merge(guestKit(k), o)) : null;
    }
    /* Afloat when the gravity goes: arms out, legs apart, drifting. */
    function floating(t, seed, lift) {
      var M = MQ();
      return { la: -1.4 * lift + Math.sin(t * 0.9 + seed) * 0.3, ra: -1.4 * lift - Math.sin(t * 0.8 + seed) * 0.3,
               lx: 0.5 * lift, rx: 0.5 * lift, ll: Math.sin(t * 0.7 + seed) * 0.4 * lift, rl: -Math.sin(t * 0.7 + seed) * 0.4 * lift,
               spread: 0.15 * lift, nod: -0.2 * lift, t: t };
    }
    /* A robot: a chrome barrel of a body on a wheel, a dome head with an
       aerial and two glowing eyes; arms as given ([pitch, pitch]). */
    function robot(pen, f, o) {
      o = o || {};
      var body = o.colour || CHROME, eye = o.eye || NEON;
      pen.part(f, 'sph', [0, 0.5, 0], [1.2, 1.0, 1.2], '#3a3a40');
      pen.part(f, 'cyl', [0, 2.3, 0], [2.2, 2.8, 2.2], body, { m: 'metal' });
      pen.part(f, 'cyl', [0, 3.75, 0], [2.4, 0.2, 2.4], o.trim || ORANGE);
      var head = child(f, [0, 4.4, 0], 0, o.look || 0, 0);
      pen.part(head, 'sph', [0, 0.4, 0], [1.9, 1.6, 1.9], body, { m: 'metal' });
      pen.part(head, 'box', [-0.4, 0.5, 0.85], [0.35, 0.25, 0.1], eye, { m: 'neon' });
      pen.part(head, 'box', [0.4, 0.5, 0.85], [0.35, 0.25, 0.1], eye, { m: 'neon' });
      pen.part(head, 'cyl', [0, 1.5, 0], [0.12, 0.8, 0.12], CHROME);
      pen.part(head, 'sph', [0, 2.0, 0], [0.4, 0.4, 0.4], o.blink ? '#ff3a3a' : '#5a1a1a', { m: 'neon' });
      var arms = o.arms || [0.3, 0.3];
      var hands = [];
      for (var s = 0; s < 2; s++) {
        var side = s ? 1 : -1;
        var sh = child(f, [side * 1.3, 3.3, 0], arms[s], 0, side * 0.15);
        pen.part(sh, 'box', [0, -0.8, 0], [0.35, 1.6, 0.35], CHROME, { m: 'metal' });
        pen.part(sh, 'sph', [0, -1.7, 0], [0.5, 0.5, 0.5], '#3a3a40');
        hands.push(child(sh, [0, -1.8, 0], 0, 0, 0));
      }
      return { head: head, hands: hands };
    }
    function heart(pen, p, s, colour, a) {
      var f = frame(p, 0, s);
      pen.part(f, 'sph', [-0.28, 0.1, 0], [0.62, 0.62, 0.3], colour || '#ff5a8a', { m: 'neon', a: a });
      pen.part(f, 'sph', [0.28, 0.1, 0], [0.62, 0.62, 0.3], colour || '#ff5a8a', { m: 'neon', a: a });
      pen.part(f, 'cone', [0, -0.3, 0], [0.86, 0.7, 0.3], colour || '#ff5a8a', { m: 'neon', a: a, rx: Math.PI });
    }
    function note(pen, p, s, colour, a) {
      var f = frame(p, 0, s);
      pen.part(f, 'sph', [0, 0, 0], [0.5, 0.4, 0.2], colour, { m: 'neon', a: a });
      pen.part(f, 'box', [0.22, 0.5, 0], [0.08, 1.0, 0.08], colour, { m: 'neon', a: a });
    }
    /* Where a walker is along a closed loop of points, ``s`` units round. */
    function along(pts, s) {
      var total = 0, legs = [];
      for (var i = 0; i < pts.length - 1; i++) {
        var a = pts[i], b = pts[i + 1], len = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
        legs.push([a, b, len]); total += len;
      }
      if (!total) return { p: pts[0].slice(), yaw: 0 };
      var k = ((s % total) + total) % total;
      for (var j = 0; j < legs.length; j++) {
        var L = legs[j];
        if (k <= L[2] || j === legs.length - 1) {
          var u = Math.min(1, k / Math.max(L[2], 1e-6));
          return { p: [L[0][0] + (L[1][0] - L[0][0]) * u, L[0][1] + (L[1][1] - L[0][1]) * u, L[0][2] + (L[1][2] - L[0][2]) * u],
                   yaw: Math.atan2(L[1][0] - L[0][0], L[1][2] - L[0][2]), total: total };
        }
        k -= L[2];
      }
      return { p: pts[0].slice(), yaw: 0, total: total };
    }

    // ------------------------------------------------ space all round
    Rigs.register('orbital_space', function (spec) {
      var stars = [], seed = 7;
      function rnd() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }
      for (var i = 0; i < 260; i++) {
        var u = rnd() * 2 - 1, a = rnd() * TAU, r = Math.sqrt(1 - u * u);
        stars.push({ d: [Math.cos(a) * r, u, Math.sin(a) * r], s: 1.2 + rnd() * 2.2, ph: rnd() * TAU,
                     c: ['#ffffff', '#cfe0ff', '#fff2c8', '#ffd8d0'][i % 4] });
      }
      var earth = spec.earth_p, R = spec.earth_r || 420;
      var lands = [], clouds = [];
      for (var k = 0; k < 9; k++) lands.push({ lat: rnd() * 1.6 - 0.8, lon: rnd() * TAU, w: R * (0.35 + rnd() * 0.45), c: k % 3 ? '#4a9a4a' : '#b89a5a' });
      for (var c = 0; c < 10; c++) clouds.push({ lat: rnd() * 2.2 - 1.1, lon: rnd() * TAU, w: R * (0.2 + rnd() * 0.35) });
      var shoot = { at: -99, from: [0, 0, 0], dir: [1, 0, 0] };
      return {
        radius: 6000,
        draw: function (pen, t) {
          var e = pen.eye || [0, 0, 0];
          for (var i = 0; i < stars.length; i++) {
            var st = stars[i], tw = 0.75 + 0.25 * Math.sin(t * 2.1 + st.ph);
            pen.r.pushRaw('box', e[0] + st.d[0] * 640, e[1] + st.d[1] * 640, e[2] + st.d[2] * 640, 0, st.ph, 0,
                          st.s * tw, st.s * tw, st.s * tw, Rigs.rgb(st.c), 1, 0, 2, 0, null);
          }
          // the Earth: a blue ball (three, turned, for a rounder edge), lands and clouds turning on it
          if (earth) {
            var f = frame(earth, 0, 1);
            var tilt = child(f, [0, 0, 0], 0.0, 0.0, 0.41);
            for (var q = 0; q < 3; q++) pen.part(child(tilt, [0, 0, 0], 0, q * 0.35, q * 0.2), 'sph', [0, 0, 0], [2 * R, 2 * R, 2 * R], '#2a62c8', { m: 'neon' });
            var spin = t * 0.012;
            for (var l = 0; l < lands.length; l++) {
              var L = lands[l];
              var g = child(child(tilt, [0, 0, 0], 0, L.lon + spin, 0), [0, 0, 0], -L.lat, 0, 0);
              pen.part(g, 'sph', [0, 0, R * 0.992], [L.w, L.w * 0.7, R * 0.05], L.c, { m: 'neon' });
            }
            for (var n = 0; n < clouds.length; n++) {
              var C = clouds[n];
              var h = child(child(tilt, [0, 0, 0], 0, C.lon + spin * 1.6, 0), [0, 0, 0], -C.lat, 0, 0);
              pen.part(h, 'sph', [0, 0, R * 1.006], [C.w, C.w * 0.45, R * 0.03], '#f4f8ff', { m: 'neon', a: 0.85 });
            }
            pen.part(f, 'sph', [0, 0, 0], [2 * R * 1.03, 2 * R * 1.03, 2 * R * 1.03], '#8ac8ff', { m: 'neon', a: 0.22 });
            pen.part(f, 'sph', [0, 0, 0], [2 * R * 1.08, 2 * R * 1.08, 2 * R * 1.08], '#4a8aff', { m: 'neon', a: 0.08 });
          }
          // a satellite going over, now and then a shooting star
          var sa = t * 0.03, sp = [spec.p[0] + Math.cos(sa) * 520, spec.p[1] + 160, spec.p[2] + Math.sin(sa) * 520];
          var sf = frame(sp, -sa, 3);
          pen.part(sf, 'box', [0, 0, 0], [1.2, 1.2, 2.2], '#e8e0c8', { m: 'metal' });
          pen.part(sf, 'box', [-2.6, 0, 0], [3.6, 0.1, 1.6], '#2a4a9a');
          pen.part(sf, 'box', [2.6, 0, 0], [3.6, 0.1, 1.6], '#2a4a9a');
          if (Math.sin(t * 3) > 0.6) pen.part(sf, 'sph', [0, 0.8, 0], [0.4, 0.4, 0.4], '#ff3a3a', { m: 'neon' });
          if (t - shoot.at > 14) {
            shoot.at = t; var a2 = (hash(Math.floor(t)) || 0.3) * TAU;
            shoot.from = [e[0] + Math.cos(a2) * 500, e[1] + 180, e[2] + Math.sin(a2) * 500];
            shoot.dir = [-Math.cos(a2 + 0.6), -0.25, -Math.sin(a2 + 0.6)];
          }
          var k2 = t - shoot.at;
          if (k2 < 1.2) {
            for (var j = 0; j < 6; j++) {
              var d = k2 * 300 - j * 7;
              pen.r.pushRaw('sph', shoot.from[0] + shoot.dir[0] * d, shoot.from[1] + shoot.dir[1] * d, shoot.from[2] + shoot.dir[2] * d,
                            0, 0, 0, 2.2 - j * 0.3, 2.2 - j * 0.3, 2.2 - j * 0.3, Rigs.rgb('#fff6d8'), 1 - j * 0.15, 0, 2, 0, null);
            }
          }
        }
      };
    });

    // ------------------------------------------------ the other hotel
    Rigs.register('orbital_wheel', function (spec) {
      var r = spec.r || 110;
      return {
        radius: 400,
        draw: function (pen, t) {
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], 0.35, 0.5, 0.15);
          var w = child(f, [0, 0, 0], 0, t * 0.05, 0);
          var n = 28;
          for (var i = 0; i < n; i++) {
            var a = i * TAU / n, c = Math.cos(a), s = Math.sin(a);
            var seg = child(w, [c * r, 0, s * r], 0, -a, 0);
            pen.part(seg, 'box', [0, 0, 0], [12, 9, 2 * r * Math.sin(Math.PI / n) + 1], i % 7 ? '#e8ecf0' : '#c8ccd4');
            pen.part(seg, 'box', [-6.05, 0, 0], [0.1, 2.2, 2 * r * Math.sin(Math.PI / n) - 4], i % 3 ? '#ffe6a0' : '#a8e0ff', { m: 'neon' });
          }
          for (var k = 0; k < 4; k++) {
            var sp = child(w, [0, 0, 0], 0, k * Math.PI / 2, 0);
            pen.part(sp, 'box', [r / 2, 0, 0], [r, 3, 3], '#c8ccd4');
          }
          pen.part(w, 'cyl', [0, 0, 0], [26, 18, 26], WHITE);
          pen.part(w, 'cyl', [0, 12, 0], [8, 10, 8], CHROME, { m: 'metal' });
          if (Math.sin(t * 2.5) > 0) pen.part(w, 'sph', [0, 17.5, 0], [2, 2, 2], '#ff3a3a', { m: 'neon' });
        }
      };
    });

    // ------------------------------------------------ the rocket from Earth
    Rigs.register('orbital_rocket', function (spec, ctx) {
      var CYCLE = 96, dock = spec.p;
      var said = -1;
      function rocket(pen, f, burn, retro, t) {
        pen.part(f, 'cyl', [0, 0, 0], [7, 22, 7], WHITE, { rx: Math.PI / 2 });
        pen.part(f, 'cyl', [0, 0, 4], [7.2, 2, 7.2], '#d8342a', { rx: Math.PI / 2 });
        pen.part(f, 'cone', [0, 0, -14.5], [7, 7, 7], '#d8342a', { rx: -Math.PI / 2 });
        for (var k = 0; k < 3; k++) {
          var fin = child(f, [0, 0, 8], 0, 0, k * TAU / 3);
          pen.part(fin, 'box', [0, 5.2, 0], [0.6, 4.4, 6], '#d8342a');
        }
        for (var w = 0; w < 4; w++) pen.part(f, 'sph', [0, 3.4, -6 + w * 4], [1.4, 1.4, 1.4], '#ffe6a0', { m: 'neon' });
        if (burn > 0.02) {
          var fl = burn * (1 + 0.2 * Math.sin(t * 40));
          pen.part(f, 'cone', [0, 0, 11 + 5 * fl], [5, 10 * fl, 5], '#ff8a2a', { m: 'neon', a: 0.85, rx: Math.PI / 2 });
          pen.part(f, 'cone', [0, 0, 11 + 3 * fl], [3, 6 * fl, 3], '#fff2a0', { m: 'neon', rx: Math.PI / 2 });
        }
        if (retro > 0.02) {
          for (var s = -1; s <= 1; s += 2) pen.part(f, 'sph', [s * 4, 0, -10], [2.4 * retro, 2.4 * retro, 2.4 * retro], '#f4f4f4', { m: 'neon', a: 0.5 });
        }
      }
      return {
        radius: 900,
        draw: function (pen, t) {
          var k = ((t % CYCLE) + CYCLE) % CYCLE, pos, yaw = 0, burn = 0, retro = 0;
          // arrive (0-24), docked (24-60), back off (60-70), turn (70-74), burn away (74-96)
          if (k < 24) {
            var u = k / 24, e = 1 - Math.pow(1 - u, 3);
            pos = [dock[0] - 180 * (1 - e), dock[1] + 40 * (1 - e), dock[2] + 480 * (1 - e)];
            burn = u < 0.7 ? 0.3 : 0; retro = u > 0.7 ? 1 - u : 0;
            yaw = 0;
          } else if (k < 60) {
            pos = dock.slice(); yaw = 0;
          } else if (k < 70) {
            var b = (k - 60) / 10;
            pos = [dock[0], dock[1], dock[2] + 60 * b * b]; retro = 0.6;
          } else if (k < 74) {
            pos = [dock[0], dock[1], dock[2] + 60]; yaw = Math.PI * (k - 70) / 4;
          } else {
            var v = (k - 74) / 22;
            pos = [dock[0] + 40 * v, dock[1] + 120 * v * v, dock[2] + 60 + 900 * v * v]; yaw = Math.PI; burn = 1;
            var n = Math.floor(t / CYCLE);
            if (v < 0.05 && said !== n && ctx) { said = n; sound(ctx, 'pp_orb_whoosh', dock, 0.8); }
          }
          var f = frame([pos[0], pos[1], pos[2] + 12], yaw, 1);
          rocket(pen, f, burn, retro, t);
          if (k >= 24 && k < 60 && Math.sin(t * 4) > 0) {
            pen.part(frame(dock, 0, 1), 'sph', [9, 0, -1], [1, 1, 1], '#3aff6a', { m: 'neon' });
            pen.part(frame(dock, 0, 1), 'sph', [-9, 0, -1], [1, 1, 1], '#ff3a3a', { m: 'neon' });
          }
        }
      };
    });

    // ------------------------------------------------ the orrery
    Rigs.register('orbital_orrery', function (spec, ctx) {
      var planets = [[6, 0.9, '#a8a8a8', 0.9], [9, 1.3, '#f4e0a0', 0.62], [12.5, 1.5, '#3a7ad8', 0.45],
                     [16, 1.2, '#d8603a', 0.33], [20.5, 3.4, '#e8b878', 0.18], [25, 2.8, '#f4d890', 0.12]];
      var lift = 0;
      return {
        radius: 40,
        update: function (dt) { lift = approach(lift, zeroG(ctx), 0.5, dt); },
        draw: function (pen, t) {
          var top = spec.top || 31.4, y = 21;
          var f = frame([spec.p[0], y, spec.p[2]], 0, 1);
          pen.part(f, 'cyl', [0, (top - y) / 2, 0], [0.5, top - y, 0.5], CHROME, { m: 'metal' });
          pen.part(f, 'sph', [0, 0, 0], [4.2, 4.2, 4.2], '#ffd23a', { m: 'neon' });
          pen.part(f, 'sph', [0, 0, 0], [6.4, 6.4, 6.4], '#ffb02a', { m: 'neon', a: 0.2 + 0.05 * Math.sin(t * 3) });
          for (var i = 0; i < planets.length; i++) {
            var P = planets[i], a = t * P[3] * 0.35 + i * 1.7;
            var arm = child(f, [0, -0.4, 0], 0, a, 0);
            var bob = lift * Math.sin(t * 0.8 + i) * 2.2;
            pen.part(arm, 'box', [P[0] / 2, 0, 0], [P[0], 0.18, 0.18], CHROME, { m: 'metal' });
            pen.part(arm, 'cyl', [P[0], -1 + bob / 2, 0], [0.12, 2 + Math.abs(bob), 0.12], CHROME);
            var pf = child(arm, [P[0], -2 - P[1] / 2 + bob, 0], 0, t * 0.6, 0);
            pen.part(pf, 'sph', [0, 0, 0], [P[1] * 2, P[1] * 2, P[1] * 2], P[2]);
            if (i === 4) {
              pen.part(pf, 'box', [0, 0.3, 0], [P[1] * 2.02, 0.3, P[1] * 2.02], '#c8803a');
              pen.part(pf, 'box', [0, -0.5, 0], [P[1] * 2.02, 0.3, P[1] * 2.02], '#c8803a');
            }
            if (i === 5) pen.part(pf, 'torus', [0, 0, 0], [P[1] * 4.2, 0.5, P[1] * 4.2], '#c8b080', { rx: 0.4 });
            if (i === 2) {
              var mf = child(pf, [0, 0, 0], 0, t * 1.4, 0);
              pen.part(mf, 'sph', [2.6, 0, 0], [0.7, 0.7, 0.7], '#d8d8d0');
            }
          }
        }
      };
    });

    // ------------------------------------------------ the fountain
    Rigs.register('orbital_fountain', function (spec, ctx) {
      var lift = 0;
      return {
        radius: 30,
        update: function (dt) { lift = approach(lift, zeroG(ctx), 0.6, dt); },
        draw: function (pen, t) {
          var base = [spec.p[0], spec.p[1] + 3.4, spec.p[2]];
          var g = 3.2 * (1 - lift * 0.85);
          for (var j = 0; j < 10; j++) {
            var a = j * TAU / 10 + 0.2;
            for (var k = 0; k < 7; k++) {
              var u = ((t * 0.18 + k / 7 + j * 0.013) % 1);
              var ts = u * 4.2, vx = 1.2, vy = 4.2;
              var x = Math.cos(a) * vx * ts, z = Math.sin(a) * vx * ts, y = vy * ts - g * ts * ts * 0.5;
              if (y < -1.6 && lift < 0.5) continue;
              y = Math.min(y, 6 + lift * 8);
              pen.r.pushRaw('sph', base[0] + x, base[1] + y, base[2] + z, 0, 0, 0, 0.55, 0.55, 0.55,
                            Rigs.rgb('#8ae8ff'), 0.75, 0, 3, 0, null);
            }
          }
          for (var c = 0; c < 6; c++) {
            var v = ((t * 0.25 + c / 6) % 1), h = v * (7 + lift * 6);
            pen.r.pushRaw('sph', base[0] + Math.sin(t + c) * 0.2, base[1] + h, base[2] + Math.cos(t + c) * 0.2, 0, 0, 0,
                          0.9 - v * 0.4, 0.9 - v * 0.4, 0.9 - v * 0.4, Rigs.rgb('#bff4ff'), 0.8, 0, 3, 0, null);
          }
        }
      };
    });

    // ------------------------------------------------ blobs over the pool
    Rigs.register('orbital_bubbles', function (spec, ctx) {
      var R = spec.area_rect, lift = 0;
      return {
        radius: 60,
        update: function (dt) { lift = approach(lift, zeroG(ctx), 0.5, dt); },
        draw: function (pen, t) {
          var n = 7 + Math.round(lift * 8);
          for (var i = 0; i < n; i++) {
            var life = 9 - lift * 3, u = ((t / life + i * 0.137) % 1);
            var x = R[0] + (hash(i * 7.3) * (R[1] - R[0])), z = R[2] + (hash(i * 3.1 + 1) * (R[3] - R[2]));
            var y = -0.6 + u * (12 + lift * 10), s = (1.4 + hash(i) * 1.8) * (u < 0.1 ? u * 10 : 1);
            var wob = 1 + 0.12 * Math.sin(t * 4 + i);
            pen.r.pushRaw('sph', x + Math.sin(t * 0.7 + i) * 1.5, y, z + Math.cos(t * 0.6 + i) * 1.5, 0, t * 0.3, 0,
                          s * wob, s / wob, s * wob, Rigs.rgb('#9ae8ff'), u > 0.92 ? (1 - u) * 6 : 0.55, 0, 3, 0, null);
          }
        }
      };
    });

    // ------------------------------------------------ the glass lifts
    Rigs.register('orbital_lifts', function (spec, ctx) {
      var tubes = spec.tubes_xz || [], top = spec.top || 31.4;
      var last = [];
      return {
        radius: 60,
        draw: function (pen, t) {
          for (var i = 0; i < tubes.length; i++) {
            var cyc = 20, k = ((t + i * 7) % cyc) / cyc, y;
            // wait below, rise, wait above, fall
            if (k < 0.25) y = 0; else if (k < 0.5) y = (k - 0.25) / 0.25; else if (k < 0.75) y = 1; else y = 1 - (k - 0.75) / 0.25;
            var e = y * y * (3 - 2 * y), at = 0.6 + e * 16;
            var stop = (k < 0.25 || (k >= 0.5 && k < 0.75)) ? 1 : 0;
            if (stop && !last[i]) sound(ctx, 'pp_orb_chime', [tubes[i][0], at, tubes[i][1]], 0.5);
            last[i] = stop;
            var f = frame([tubes[i][0], at, tubes[i][1]], 0, 1);
            pen.part(f, 'cyl', [0, 0, 0], [5.4, 0.5, 5.4], CHROME, { m: 'metal' });
            pen.part(f, 'cyl', [0, 6.2, 0], [5.4, 0.5, 5.4], CHROME, { m: 'metal' });
            pen.part(f, 'cyl', [0, 3.1, 0], [5.2, 5.6, 5.2], '#cfe8ff', { m: 'glass', a: 0.25 });
            pen.part(f, 'cyl', [0, 6.0, 0], [2, 0.1, 2], '#fff2c0', { m: 'neon' });
            if ((i + Math.floor(t / 20)) % 2 === 0) {
              // a guest riding up, looking out through the glass
              var M = MQ();
              if (M) guest(pen, child(f, [0, 0.25, 0], 0, t * 0.1, 0), i + 3, M.merge(M.idle(t, i), { t: t, nod: -0.1 + 0.2 * Math.sin(t * 0.3) }));
            }
          }
          void top;
        }
      };
    });

    // ------------------------------------------------ guests
    Rigs.register('orbital_guests', function (spec, ctx) {
      var path = spec.walk_path, seats = spec.seats_xz || [], lie = spec.lie_xz || [];
      var n = spec.n || 0, seed = spec.seed || 0, lift = 0;
      return {
        radius: path ? 120 : 40,
        update: function (dt) { lift = approach(lift, zeroG(ctx), 0.5, dt); },
        draw: function (pen, t) {
          if (!pen.near && !path) return;
          var fl = lift, M = MQ();
          if (!M) return;
          if (path) {
            // strolling round the gallery, the stride kept to the ground covered
            var loop = along(path, 0);
            for (var i = 0; i < n; i++) {
              var dist = t * 2.6 + i * loop.total / n;
              var at = along(path, dist);
              var f = frame([at.p[0], at.p[1] + fl * (1.5 + Math.sin(t + i) * 1.2), at.p[2]], at.yaw, 1);
              if (fl > 0.05) f = child(f, [0, 2.5, 0], Math.sin(t * 0.6 + i) * 0.5 * fl, 0, Math.cos(t * 0.5 + i) * 0.4 * fl);
              var o = fl > 0.5 ? floating(t, i, fl) : M.merge(PP.stride(dist, 0.45), { t: t, turn: Math.sin(t * 0.4 + i * 2) * 0.35 });
              if (i % 3 === 1 && fl <= 0.5) { o.aimR = [-0.4, 2.6, 1.0]; o.hold = 'cocktail'; o.holdColour = ['#ff5aa8', '#a8ff4a', '#ffd23a'][i % 3]; }
              guest(pen, fl > 0.05 ? child(f, [0, -2.5, 0], 0, 0, 0) : f, seed * 5 + i, o);
            }
          }
          for (var s = 0; s < seats.length; s++) {
            // in the pods and the chairs, chatting, a drink in hand
            var S = seats[s], y = spec.p[1] + fl * (1 + hash(s + seed) * 2);
            var g = frame([S[0], y, S[1]], S[2] || 0, 1);
            if (fl > 0.05) g = child(g, [0, 1.5, 0], 0, t * 0.2 * fl, Math.sin(t + s) * 0.3 * fl);
            var so = M.merge(M.idle(t, s + seed), PP.seated(spec.stool ? 2.7 : SEAT_H, { t: t, ll: 0, rl: 0 }));
            if (fl > 0.3) so = M.merge(so, floating(t, s, fl), { sit: 'chair', seat: spec.stool ? 2.7 : SEAT_H });
            else if ((s + seed) % 2) { var sp = M.sip(t, s + seed, -1); so.aimR = sp.aimR; so.tip = sp.tip; so.nod = sp.nod; so.hold = 'cocktail'; so.holdColour = ['#ff5aa8', '#a8ff4a', '#ffd23a'][s % 3]; }
            else { var tk = M.talk(t, s + seed, 1); so.la = tk.la; so.lx = tk.lx; so.nod = tk.nod; so.tilt = tk.tilt; }
            guest(pen, g, seed * 3 + s, so);
          }
          for (var l = 0; l < lie.length; l++) {
            // sunbathing on the loungers (their backs up 0.25): hands behind
            // the head, sunnies on
            var Lp = lie[l], h = frame([Lp[0], spec.p[1] + 1.3 + fl * 2.5, Lp[1]], Lp[2] || 0, 1);
            var down = child(h, [0, 0.53, 2.7], -Math.PI / 2 + 0.25 + fl * 0.5, 0, 0);
            guest(pen, down, seed * 7 + l, { t: t, kit: ['sunnies'], hat: null, aimL: [0.6, 3.1, -0.55], aimR: [-0.6, 3.1, -0.55],
                                             nod: -0.2, rl: 0.04, ll: -0.04, lk: l % 2 ? 0.5 : 0, rk: 0 });
            if (l === 0 && pen.near) pen.part(h, 'box', [0, 3.0, -1.6], [1.6, 0.1, 1.0], '#1a1a1a');
          }
        }
      };
    });

    // ------------------------------------------------ swimmers
    Rigs.register('orbital_swimmers', function (spec, ctx) {
      var R = spec.area_rect, n = spec.n || 3, lift = 0;
      return {
        radius: 60,
        update: function (dt) { lift = approach(lift, zeroG(ctx), 0.5, dt); },
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var lane = R[0] + (i + 0.5) * (R[1] - R[0]) / n, len = R[3] - R[2];
            var cyc = len * 2 / 3.2, k = ((t + i * 9) % cyc) / cyc, back = k > 0.5;
            var u = back ? (1 - k) * 2 : k * 2;
            var z = R[2] + u * len, y = spec.p[1] - 0.6 + lift * (3 + i * 1.5);
            var f = frame([lane, y, z], back ? Math.PI : 0, 1);
            // face down along the lane, the arms going over in the crawl,
            // the legs kicking; the cap and goggles on
            var body = child(f, [0, 0, 0], Math.PI / 2 - 0.1 + lift * 0.8, lift * t * 0.3, 0);
            var stroke = t * 2.2 + i * 1.3;
            person(pen, child(body, [0, -2.2, 0], 0, 0, 0), {
              t: t, hat: 'swimcap', hatColour: ['#f4d040', '#f07aa8', '#f4f4f4'][i % 3], wear: ['goggles'],
              la: -(stroke % TAU), ra: -((stroke + Math.PI) % TAU), lx: 0.12, rx: 0.12,
              ll: Math.sin(t * 9 + i) * 0.22, rl: -Math.sin(t * 9 + i) * 0.22, nod: -0.5, turn: Math.sin(stroke) * 0.5 });
            if (lift < 0.3) pen.r.pushRaw('sph', lane, spec.p[1] - 0.55, z + (back ? -3 : 3), 0, 0, 0, 2.6, 0.2, 1.4,
                                          Rigs.rgb('#f4ffff'), 0.5, 0, 3, 0, null);
          }
        }
      };
    });

    // ------------------------------------------------ the robot staff
    Rigs.register('orbital_robot', function (spec, ctx) {
      var role = spec.role || 'bellhop', lift = 0;
      return {
        radius: role === 'bartender' || role === 'croupier' ? 30 : 80,
        update: function (dt) { lift = approach(lift, zeroG(ctx), 0.5, dt); },
        draw: function (pen, t) {
          if (!pen.near) return;
          var bob = lift * (1.2 + Math.sin(t * 0.9) * 0.8);
          if (role === 'bartender') {
            var f = frame([spec.p[0], spec.p[1] + bob, spec.p[2]], t * 0.4, 1);
            pen.part(f, 'cyl', [0, 1.0, 0], [2.6, 2.0, 2.6], '#2a2a30', { m: 'metal' });
            var r = robot(pen, child(f, [0, 1.6, 0], 0, 0, 0), { colour: '#e0b040', trim: '#1a2448', arms: [-1.2 + Math.sin(t * 9) * 0.5, -1.0 - Math.sin(t * 9) * 0.5], look: Math.sin(t) * 0.4, blink: Math.sin(t * 3) > 0 });
            // a second pair of arms, shaking
            for (var s = -1; s <= 1; s += 2) {
              var arm = child(f, [s * 1.3, 4.0, 0.4], -1.6 + Math.sin(t * 14 + s) * 0.35, 0, s * 0.5);
              pen.part(arm, 'box', [0, -0.8, 0], [0.3, 1.6, 0.3], CHROME, { m: 'metal' });
              pen.part(arm, 'cyl', [0, -2.0, 0], [0.7, 1.2, 0.7], CHROME, { m: 'metal' });
            }
            pen.part(r.hands[0], 'cyl', [0, -0.4, 0], [0.6, 0.9, 0.6], '#cfe8ff', { m: 'glass', a: 0.5 });
            return;
          }
          if (role === 'croupier') {
            var g = frame([spec.p[0], spec.p[1], spec.p[2]], spec.yaw || 0, 1);
            var rr = robot(pen, g, { colour: '#2a2a30', trim: '#d8342a', arms: [-1.0 + Math.sin(t * 1.3) * 0.4, -0.6], look: Math.sin(t * 0.5) * 0.6 });
            pen.part(rr.head, 'box', [0, -0.6, 0.9], [1.0, 0.3, 0.2], '#d8342a');
            return;
          }
          var path = spec.route_path || [spec.p, spec.p];
          var speed = role === 'cleaner' ? 2.2 : 3.4;
          var at = along(path, t * speed);
          var h = frame([at.p[0], at.p[1] + bob, at.p[2]], at.yaw, 1);
          if (role === 'cleaner') {
            pen.part(h, 'cyl', [0, 0.5, 0], [3.0, 1.0, 3.0], '#e8e8ec', { m: 'metal' });
            pen.part(h, 'cyl', [0, 1.05, 0], [2.2, 0.1, 2.2], '#2ab0a8');
            pen.part(h, 'box', [0, 1.1, 1.1], [0.6, 0.2, 0.2], NEON, { m: 'neon' });
            var brush = child(h, [1.2, 0.1, 1.2], 0, t * 12, 0);
            pen.part(brush, 'box', [0, 0, 0], [1.4, 0.1, 0.2], '#3a3a40');
            return;
          }
          var rb = robot(pen, h, { arms: role === 'waiter' ? [-1.4, -1.4] : [-1.0, -1.0], blink: Math.sin(t * 2) > 0.5,
                                   colour: role === 'waiter' ? WHITE : CHROME, trim: role === 'waiter' ? '#1a1a1a' : ORANGE });
          if (role === 'waiter') {
            var tray = child(h, [0, 3.6, 1.6], 0, 0, 0);
            pen.part(tray, 'cyl', [0, 0, 0], [2.4, 0.15, 2.4], CHROME, { m: 'metal' });
            pen.part(tray, 'sph', [0, 0.5, 0], [1.4, 1.0, 1.4], CHROME, { m: 'metal' });
          } else {
            // the bellhop's cart of luggage, pushed ahead
            var cart = child(h, [0, 0, 2.8], 0, 0, 0);
            pen.part(cart, 'box', [0, 0.8, 0], [2.6, 0.2, 3.0], '#e0b040', { m: 'metal' });
            pen.part(cart, 'box', [0, 2.0, -1.4], [2.6, 2.6, 0.15], '#e0b040', { m: 'metal' });
            pen.part(cart, 'box', [0, 1.6, 0.2], [2.0, 1.4, 2.4], ['#c8402a', '#2a6ab0', '#f4d040'][Math.floor(t / 20) % 3]);
            pen.part(cart, 'box', [0.2, 2.8, 0.0], [1.4, 1.0, 1.6], '#6a4a2a');
            pen.part(rb.head, 'cyl', [0, 1.3, 0], [1.2, 0.6, 1.2], '#c8402a');
          }
        }
      };
    });

    // ------------------------------------------------ service drones
    Rigs.register('orbital_drones', function (spec, ctx) {
      var path = spec.loop_path || [], n = spec.n || 1, lift = 0;
      return {
        radius: 120,
        update: function (dt) { lift = approach(lift, zeroG(ctx), 0.5, dt); },
        draw: function (pen, t) {
          var total = along(path, 0).total || 1;
          for (var i = 0; i < n; i++) {
            var at = along(path, t * 5 + i * total / n);
            var wob = lift * Math.sin(t * 3 + i) * 1.5;
            var f = frame([at.p[0], at.p[1] + Math.sin(t * 2 + i) * 0.3 + wob, at.p[2]], at.yaw, 1);
            var tilt = child(f, [0, 0, 0], 0.15 + lift * Math.sin(t * 2) * 0.6, 0, lift * Math.cos(t * 2.3) * 0.6);
            pen.part(tilt, 'cyl', [0, 0, 0], [2.6, 0.5, 2.6], WHITE, { m: 'metal' });
            pen.part(tilt, 'sph', [0, 0.4, 0], [1.4, 0.8, 1.4], '#cfe8ff', { m: 'glass', a: 0.6 });
            pen.part(tilt, 'cyl', [0, -0.3, 0], [1.6, 0.12, 1.6], NEON, { m: 'neon' });
            pen.part(tilt, 'cyl', [0, -1.0, 0], [0.1, 1.2, 0.1], CHROME);
            pen.part(tilt, 'sph', [0, -1.8, 0], [0.8, 0.8, 0.8], ['#ff5aa8', '#4af0ff', '#a8ff4a'][i % 3], { m: 'neon', a: 0.8 });
          }
        }
      };
    });

    // ------------------------------------------------ the reactor
    Rigs.register('orbital_reactor', function (spec, ctx) {
      var alarm = 0, bang = -9;
      return {
        radius: 40,
        update: function (dt) { alarm = approach(alarm, twistNow(ctx) === 'idle' ? 0 : 1, 2, dt); },
        draw: function (pen, t) {
          var top = spec.top || 15.4, base = spec.p[1];
          var f = frame(spec.p, 0, 1);
          var glow = alarm > 0.5 ? '#ff4a3a' : '#4af0ff';
          for (var k = 0; k < 3; k++) {
            var ring = child(f, [0, 4 + k * 5, 0], 0.3 * Math.sin(t * 0.4 + k), t * (0.6 + k * 0.3) * (k % 2 ? -1 : 1), 0.25);
            pen.part(ring, 'torus', [0, 0, 0], [17 - k * 1.5, 1.6, 17 - k * 1.5], '#8a8e98', { m: 'metal' });
            pen.part(ring, 'box', [7.6 - k * 0.7, 0, 0], [1.2, 0.8, 1.2], glow, { m: 'neon' });
            pen.part(ring, 'box', [-7.6 + k * 0.7, 0, 0], [1.2, 0.8, 1.2], glow, { m: 'neon' });
          }
          var pulse = 0.5 + 0.5 * Math.sin(t * (alarm > 0.5 ? 9 : 2.4));
          pen.part(f, 'cyl', [0, (top - base) / 2 + 1, 0], [12.2, top - base - 2, 12.2], glow, { m: 'neon', a: 0.12 + 0.12 * pulse });
          for (var a = 0; a < 3; a++) {
            if (Math.sin(t * 13 + a * 2.1) < 0.6) continue;
            var ang = t * 2 + a * 2.1, y = 3 + ((t * 7 + a * 3) % 10);
            pen.part(f, 'box', [Math.cos(ang) * 7, y, Math.sin(ang) * 7], [3.2, 0.16, 0.16], '#e8ffff', { m: 'neon', ry: -ang, rz: Math.sin(t * 30 + a) });
          }
          // beacons on the catwalk's corners, turning
          var corners = [[-26, -26], [26, -26], [-26, 26], [26, 26]];
          for (var c = 0; c < 4; c++) {
            var bf = frame([spec.p[0] + corners[c][0] * 0.82, 6.6, spec.p[2] + corners[c][1] * 0.82], t * (2 + alarm * 6), 1);
            pen.part(bf, 'cyl', [0, 0.4, 0], [0.9, 0.8, 0.9], alarm > 0.5 ? '#ff3a2a' : '#ffa82a', { m: 'neon', a: 0.9 });
            pen.part(bf, 'box', [0.7, 0.4, 0], [1.4, 0.5, 0.1], '#fff4c0', { m: 'neon', a: 0.6 });
          }
          if (alarm > 0.5 && t - bang > 1.2) { bang = t; sound(ctx, 'pp_orb_beep', spec.p, 0.6); }
        }
      };
    });

    // ------------------------------------------------ the bridge
    Rigs.register('orbital_bridge', function (spec, ctx) {
      var crew = spec.crew_xz || [], lift = 0;
      return {
        radius: 70,
        update: function (dt) { lift = approach(lift, zeroG(ctx), 0.5, dt); },
        draw: function (pen, t) {
          if (!pen.near) return;
          var M = MQ();
          if (M) {
            // the captain in the big chair on the dais (its seat 1.0 up from
            // here), turning it to look about, hands on the arms; in the
            // weightlessness, holding on
            var cf = frame([spec.p[0] - 0.3, spec.p[1] + 2.8 + lift * 1.5, spec.p[2]], -Math.PI / 2 + Math.sin(t * 0.25) * 0.7, 1);
            var co = PP.seated(1.0, { t: t, hat: 'peaked', hatColour: '#f4f4f4', band: '#1a2448', ll: 0, rl: 0,
                                      turn: Math.sin(t * 0.4) * 0.3, nod: -0.05 });
            co.aimL = PP.handAt(1, 1.6, 0.55);
            co.aimR = lift > 0.3 ? PP.handAt(-1, -1.6, 0.6) : (Math.sin(t * 0.5) > 0.6 ? [-1.0, 2.9, 1.3] : PP.handAt(-1, -1.6, 0.55));
            person(pen, cf, co);
            for (var i = 0; i < crew.length; i++) {
              // the crew in headsets at the consoles: the two at the helm stand
              // up to it (their chairs behind them), working the controls
              var C = crew[i], y = (C[3] !== undefined ? C[3] : spec.p[1]) + lift * (1 + i * 0.4);
              var fwd = i < 2 ? 2.4 : 0;
              var g = frame([C[0] + Math.sin(C[2] || 0) * fwd, y, C[1] + Math.cos(C[2] || 0) * fwd], C[2] || 0, 1);
              var o = M.merge(M.idle(t, i * 2), { t: t, hat: 'headset', hatColour: ['#d8342a', '#2ab0a8', '#f4d040', '#d8342a'][i % 4],
                                                  nod: 0.3, lean: 0.06 });
              o.aimL = PP.handAt(1, 0.55 + Math.sin(t * 3 + i) * 0.12, 1.25 + Math.abs(Math.sin(t * 5 + i)) * 0.06);
              o.aimR = PP.handAt(-1, -0.55 + Math.cos(t * 2.6 + i) * 0.12, 1.25 + Math.abs(Math.sin(t * 4.3 + i)) * 0.06);
              if (lift > 0.3) o = M.merge(o, floating(t, i, lift), { hat: 'headset' });
              person(pen, g, o);
            }
          }
          // the holo-globe
          var h = frame(spec.holo_p, t * 0.5, 1);
          pen.part(h, 'sph', [0, 3, 0], [5, 5, 5], '#4af0ff', { m: 'neon', a: 0.18 });
          for (var r = 0; r < 3; r++) pen.part(child(h, [0, 3, 0], r * 1.05, 0, 0), 'torus', [0, 0, 0], [6.2, 0.15, 6.2], '#8af0ff', { m: 'neon', a: 0.7 });
          for (var d = 0; d < 5; d++) {
            var a = d * 1.3 + t * 0.3;
            if (Math.sin(t * 4 + d) > 0) pen.part(h, 'sph', [Math.cos(a) * 2.4, 3 + Math.sin(d) * 1.8, Math.sin(a) * 2.4], [0.4, 0.4, 0.4], '#ff5aa8', { m: 'neon' });
          }
          // the viewscreen's read-outs, across the window
          var s = frame(spec.screen_p, Math.PI / 2, 1);
          pen.part(s, 'box', [0, 0, 0.3], [6, 0.12, 0.05], '#8af0ff', { m: 'neon', a: 0.6 });
          pen.part(s, 'box', [0, 0, 0.3], [0.12, 6, 0.05], '#8af0ff', { m: 'neon', a: 0.6 });
          pen.part(s, 'torus', [0, 0, 0.3], [4, 0.1, 4], '#8af0ff', { m: 'neon', a: 0.5, rx: Math.PI / 2 });
          for (var b = 0; b < 4; b++) pen.part(s, 'box', [-24 + b * 1.6, -4 + ((t * 2 + b) % 3), 0.3], [1.0, 0.3, 0.05], '#a8ff4a', { m: 'neon', a: 0.7 });
          // console lights, winking
          var helm = spec.helm_p;
          for (var k = 0; helm && k < 12; k++) {
            if (Math.sin(t * (2 + k % 3) + k) < 0.2) continue;
            var cz = helm[2] + (k < 6 ? -10 : 10) + (k % 6 - 2.5) * 1.4;
            pen.part(frame([helm[0] + 0.5, helm[1], cz], 0, 1), 'box', [0, 0, 0], [0.4, 0.08, 0.4],
                     ['#ff4a3a', '#4aff6a', '#ffd23a', '#4ad8ff'][k % 4], { m: 'neon' });
          }
        }
      };
    });

    // ------------------------------------------------ hydroponics
    Rigs.register('orbital_garden', function (spec, ctx) {
      var misters = spec.misters_xz || [], pond = spec.pond_rect, path = spec.route_path || [];
      return {
        radius: 80,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var m = 0; m < misters.length; m++) {
            var M = misters[m];
            for (var k = 0; k < 8; k++) {
              var u = ((t * 0.3 + k / 8 + m * 0.21) % 1), z = M[1] - 12 + (k % 4) * 8;
              pen.r.pushRaw('sph', M[0] + Math.sin(k * 3.1 + t) * 0.8, 5.8 - u * 3.5, z, 0, 0, 0, 1 + u * 1.6, 0.6 + u, 1 + u * 1.6,
                            Rigs.rgb('#eaffff'), 0.25 * (1 - u), 0, 3, 0, null);
            }
          }
          if (path.length) {
            var at = along(path, t * 2.0);
            var f = frame(at.p, at.yaw, 0.8);
            var r = robot(pen, f, { colour: '#a8e0a8', trim: '#3a8a3a', arms: [-0.9, -0.2 + Math.sin(t * 2) * 0.2] });
            var can = child(r.hands[0], [0, -0.3, 0.4], 0.5, 0, 0);
            pen.part(can, 'cyl', [0, 0, 0], [0.9, 1.0, 0.9], '#3a8a3a');
            pen.part(can, 'box', [0, 0.3, 0.8], [0.15, 0.15, 1.2], '#3a8a3a');
            if (Math.sin(t * 1.5) > 0) pen.part(can, 'box', [0, -0.4, 1.6], [0.1, 1.2, 0.1], '#9ae8ff', { m: 'glass', a: 0.6 });
          }
          if (pond) {
            var cx = (pond[0] + pond[1]) / 2, cz = (pond[2] + pond[3]) / 2;
            for (var i = 0; i < 4; i++) {
              var a = t * (0.4 + i * 0.07) + i * 1.6, rx = (pond[1] - pond[0]) * 0.32, rz = (pond[3] - pond[2]) * 0.32;
              var ff = frame([cx + Math.cos(a) * rx, -1.0, cz + Math.sin(a) * rz], a + Math.PI, 1);
              pen.part(ff, 'sph', [0, 0, 0], [0.7, 0.5, 1.8], i % 2 ? '#ff8a3a' : '#f4f4f4');
              pen.part(ff, 'box', [0, 0, -1.1 + Math.sin(t * 8 + i) * 0.05], [0.1, 0.5, 0.6], '#ff8a3a', { ry: Math.sin(t * 8 + i) * 0.5 });
            }
          }
        }
      };
    });

    // ------------------------------------------------ the arcade
    Rigs.register('orbital_arcade', function (spec, ctx) {
      var screens = spec.screens_p || [], kids = spec.kids_xz || [], last = 0;
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < screens.length; i++) {
            var f = frame(screens[i], 0, 1), step = Math.floor(t * 2 + i) % 8;
            var dx = (step < 4 ? step : 8 - step) * 0.12 - 0.24;
            for (var r = 0; r < 3; r++) {
              for (var c = 0; c < 4; c++) {
                if ((r + c + i) % 5 === 4) continue;
                pen.part(f, 'box', [-0.6 + c * 0.4 + dx, 0.5 - r * 0.32, 0.05], [0.2, 0.14, 0.04], ['#a8ff4a', '#ff5aa8', '#4af0ff'][r], { m: 'neon' });
              }
            }
            var sx = Math.sin(t * 1.3 + i) * 0.7;
            pen.part(f, 'box', [sx, -0.7, 0.05], [0.3, 0.14, 0.04], '#ffffff', { m: 'neon' });
            if ((t * 3 + i) % 2 < 1) pen.part(f, 'box', [sx, -0.3 + ((t * 3) % 1), 0.05], [0.06, 0.2, 0.04], '#ffd23a', { m: 'neon' });
          }
          for (var k = 0; k < kids.length; k++) {
            // kids at the cabinets, both hands on the controls, bouncing
            var K = kids[k], g = frame([K[0], spec.p[1], K[1]], K[2] || 0, 1), M = MQ();
            if (M) guest(pen, g, k + 2, M.merge(M.idle(t, k), {
              t: t, scale: 0.78, nod: 0.1, bob: Math.abs(Math.sin(t * 4 + k)) * 0.08,
              aimL: PP.handAt(1, 0.4 + Math.sin(t * 12 + k) * 0.1, 1.3), aimR: PP.handAt(-1, -0.4, 1.3 + Math.abs(Math.sin(t * 11 + k)) * 0.15) }));
          }
          if (t - last > 6) { last = t; sound(ctx, 'pp_orb_blip', spec.p, 0.4); }
        }
      };
    });

    // ------------------------------------------------ the Martini Moon
    Rigs.register('orbital_bar', function (spec, ctx) {
      var R = spec.floor_rect, lift = 0;
      return {
        radius: 50,
        update: function (dt) { lift = approach(lift, zeroG(ctx), 0.5, dt); },
        draw: function (pen, t) {
          if (!pen.near) return;
          // the singer at the microphone on its stand (in orbital.py, 2 off
          // to her right and ahead: she stands up to it), a hand on the stand,
          // swaying, her other hand out to the dance floor
          var sp = spec.singer_p, sw = Math.sin(t * 1.6) * 0.15, M = MQ();
          var stand = [sp[0] - 2.0, sp[1] + lift, sp[2] - 2.0];
          var sf = frame([stand[0] + 1.35, stand[1], stand[2] + 0.25], -Math.PI / 2 + sw * 0.4, 1);
          if (M) {
            var so = M.merge(M.idle(t, 3), {
              t: t, hat: 'tiara', hatColour: '#d8d8e0', band: '#c8a8ff', wear: ['pearls'], kit: [{ k: 'scarf', c: '#c8a8ff' }],
              sway: sw * 0.5, tilt: Math.sin(t * 0.8) * 0.12, nod: 0.05,
              la: -0.9 - Math.max(0, Math.sin(t * 0.7)) * 0.9, lx: 0.45 });
            so.aimR = PP.reach(sf, so, [stand[0], stand[1] + 4.3, stand[2]]);
            person(pen, sf, so);
          }
          for (var n = 0; n < 3; n++) {
            var u = ((t * 0.3 + n / 3) % 1);
            note(pen, [sp[0] - 2 - u * 3, sp[1] + 6 + u * 4, sp[2] + Math.sin(t + n) * 2], 1, ['#ff5aa8', '#4af0ff', '#ffd23a'][n], 1 - u);
          }
          // the dance floor
          var nx = 6, nz = 6, w = (R[1] - R[0]) / nx, d = (R[3] - R[2]) / nz, beat = Math.floor(t * 2);
          for (var i = 0; i < nx; i++) {
            for (var j = 0; j < nz; j++) {
              var on = (i * 7 + j * 3 + beat) % 4;
              if (on === 0) continue;
              pen.r.pushRaw('box', R[0] + (i + 0.5) * w, spec.p[1] - 1.2 + 0.08, R[2] + (j + 0.5) * d, 0, 0, 0, w - 0.4, 0.04, d - 0.4,
                            Rigs.rgb(['#ff5aa8', '#4af0ff', '#ffd23a'][on - 1]), 0.85, 0, 2, 0, null);
            }
          }
          // cocktail orbs drifting over the bar
          for (var c = 0; c < 5; c++) {
            var a = t * 0.3 + c * 1.26, y = spec.p[1] + 5.4 + Math.sin(t * 0.8 + c) * 0.6 + lift * 3;
            pen.part(frame([spec.p[0] + Math.cos(a) * 3, y, spec.p[2] + Math.sin(a) * 3], 0, 1), 'sph', [0, 0, 0], [0.8, 0.8, 0.8],
                     ['#ff5aa8', '#a8ff4a', '#ffd23a', '#4af0ff', '#ff8a3a'][c], { m: 'neon', a: 0.8 });
          }
        }
      };
    });

    // ------------------------------------------------ the Crater Club
    Rigs.register('orbital_casino', function (spec, ctx) {
      var wheels = spec.wheels_p || [], slots = spec.slots_xz || [], jack = -99;
      return {
        radius: 50,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var w = 0; w < wheels.length; w++) {
            var f = frame(wheels[w], t * (1.2 + w * 0.3), 1);
            for (var k = 0; k < 12; k++) {
              var a = k * TAU / 12;
              pen.part(f, 'box', [Math.cos(a) * 1.4, 0.05, Math.sin(a) * 1.4], [0.6, 0.06, 0.6], k === 0 ? '#2a8a3a' : k % 2 ? '#d8342a' : '#1a1a1a', { ry: -a });
            }
            pen.part(f, 'cyl', [0, 0.15, 0], [0.8, 0.3, 0.8], '#e0b040', { m: 'metal' });
            var ba = -t * 3.1 + w;
            pen.part(frame(wheels[w], 0, 1), 'sph', [Math.cos(ba) * 1.75, 0.3, Math.sin(ba) * 1.75], [0.3, 0.3, 0.3], '#ffffff');
          }
          var win = (t - jack) < 3;
          for (var s = 0; s < slots.length; s++) {
            var S = slots[s], g = frame([S[0], 16 + 4.5, S[1]], Math.PI / 2, 1);
            for (var r = 0; r < 3; r++) {
              var spin = win ? 0 : Math.floor(t * 12 + r * 3 + s) % 4;
              pen.part(g, 'box', [-0.6 + r * 0.6, 0, 0.06], [0.45, 0.8, 0.04], ['#ffd23a', '#ff5aa8', '#4af0ff', '#a8ff4a'][win ? 0 : spin], { m: 'neon' });
            }
          }
          if (t - jack > 40) {
            jack = t;
            if (slots.length) sound(ctx, 'pp_orb_jackpot', [slots[0][0], 20, slots[0][1]], 0.7);
          }
          if (win && slots.length) {
            for (var c = 0; c < 10; c++) {
              var u = (t - jack) / 3;
              pen.part(frame([slots[0][0] + 1 + c * 0.3, 20 + u * 4 - (c % 3), slots[0][1] + Math.sin(c) * 2], t * 5 + c, 1), 'cyl', [0, 0, 0], [0.6, 0.12, 0.6], '#e0b040', { m: 'metal', rx: 1.2 });
            }
          }
        }
      };
    });

    // ------------------------------------------------ the picture house
    Rigs.register('orbital_cinema', function (spec, ctx) {
      var heads = spec.heads_xz || [], W = spec.w || 60, H = spec.h || 10;
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, -Math.PI / 2, 1);
          var k = (t % 24) / 24;
          // the sky of the film, the stars, the Moon with a face
          pen.part(f, 'box', [0, 0, 0.02], [W - 1, H - 1, 0.04], '#101830', { m: 'neon' });
          for (var s = 0; s < 14; s++) pen.part(f, 'box', [-W / 2 + 3 + (s * 7.3) % (W - 6), -H / 2 + 1 + (s * 3.7) % (H - 2), 0.06], [0.25, 0.25, 0.02], '#ffffff', { m: 'neon' });
          var mx = 14, my = 1.2, hit = k > 0.62;
          pen.part(f, 'cyl', [mx, my, 0.08], [6, 0.04, 6], '#f4f0d8', { m: 'neon', rx: Math.PI / 2 });
          pen.part(f, 'box', [mx - 1.2, my + 0.9, 0.12], [0.8, hit ? 0.2 : 0.6, 0.02], '#3a3a3a', { m: 'neon' });
          pen.part(f, 'box', [mx + 1.2, my + 0.9, 0.12], [0.8, 0.6, 0.02], '#3a3a3a', { m: 'neon' });
          pen.part(f, 'box', [mx, my - 1.3, 0.12], [hit ? 1.0 : 2.2, hit ? 1.0 : 0.3, 0.02], '#8a3a3a', { m: 'neon' });
          // the rocket, from the bottom left into the Moon's eye
          var u = Math.min(1, k / 0.62);
          var rx = -W / 2 + 4 + (mx - 1.2 + W / 2 - 4) * u, ry = -H / 2 + 1 + (my + 0.9 + H / 2 - 1) * u - Math.sin(u * Math.PI) * 1.5;
          pen.part(f, 'box', [rx, ry, 0.14], [2.4, 0.7, 0.02], '#e8e8ec', { m: 'neon', rz: 0.35 });
          pen.part(f, 'box', [rx + 1.2, ry + 0.45, 0.15], [0.7, 0.4, 0.02], '#d8342a', { m: 'neon', rz: 0.35 });
          if (!hit) pen.part(f, 'box', [rx - 1.6, ry - 0.55, 0.15], [1.2, 0.4, 0.02], '#ffa82a', { m: 'neon', rz: 0.35 });
          // the projector's beam, the audience's heads
          var b = spec.beam_p, len = spec.p[0] - b[0];
          pen.part(frame([b[0] + len / 2, b[1] + 0.5, b[2]], 0, 1), 'cone', [0, 0, 0], [H * 0.9, len, H * 0.9], '#fff8e0',
                   { m: 'neon', a: 0.06, rz: Math.PI / 2 });
          // the audience in the rows of seats (each row 1.4 up off its tier),
          // faces to the screen; a box of popcorn, a laugh when the rocket
          // hits the Moon in the eye
          var M = MQ();
          for (var h = 0; M && h < heads.length; h++) {
            var Hd = heads[h], tier = [1.2, 1.2, 2.4, 3.6][h % 4];
            var af = frame([Hd[0] - 0.8, tier, Hd[1]], Math.PI / 2, 1);
            var ao = M.merge(M.idle(t, h), PP.seated(1.4, { t: t, ll: 0, rl: 0, nod: -0.08, turn: Math.sin(t * 0.13 + h) * 0.15 }));
            if (h === 1) { ao.aimR = PP.handAt(-1, -0.5, 1.3); ao.hold = function (pn, hh) { pn.part(hh, 'box', [0.2, 0.3, 0.25], [0.7, 0.8, 0.5], '#e8e0d0'); pn.part(hh, 'sph', [0.2, 0.75, 0.25], [0.7, 0.3, 0.5], '#fff4c0'); }; }
            if (hit && k < 0.75) { ao.bob = 0; ao.lean = -0.1 + Math.abs(Math.sin(t * 9 + h)) * 0.08; ao.nod = -0.25; }
            person(pen, af, ao);
          }
        }
      };
    });

    // ------------------------------------------------ the kids' club
    Rigs.register('orbital_kids', function (spec, ctx) {
      var C = spec.castle_rect, P = spec.pit_rect, lift = 0;
      return {
        radius: 50,
        update: function (dt) { lift = approach(lift, zeroG(ctx), 0.5, dt); },
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 3; i++) {
            var ph = (t * 0.9 + i * 0.37) % 1, hop = Math.sin(ph * Math.PI) * (3.5 + lift * 6);
            var x = C[0] + 5 + i * 7, z = C[2] + 6 + (i % 2) * 7;
            // bouncing on the moon-castle, arms up at the top of each bounce,
            // knees bending as they come down into it
            var f = frame([x, spec.p[1] + hop, z], t * 0.4 + i, 1), M = MQ();
            var land = 1 - Math.sin(ph * Math.PI);
            if (M) guest(pen, f, i + 1, { t: t, scale: 0.78, la: -2.7 + land * 1.6, ra: -2.7 + land * 1.6, lx: 0.4, rx: 0.4,
                                         ll: -0.5 * land, rl: -0.5 * land, lk: 1.0 * land, rk: 1.0 * land, bob: -0.3 * land,
                                         nod: -0.2 + land * 0.3, spread: 0.1 });
          }
          for (var b = 0; b < 6; b++) {
            var u = (t * 0.7 + b * 0.31) % 1, bx = P[0] + 2 + (b * 2.3) % (P[1] - P[0] - 4), bz = P[2] + 2 + (b * 3.7) % (P[3] - P[2] - 4);
            var by = spec.p[1] - 1.6 + Math.sin(u * Math.PI) * (2.5 + lift * 4);
            pen.part(frame([bx, by + 0.4, bz], 0, 1), 'sph', [0, 0, 0], [0.8, 0.8, 0.8], ['#f07aa8', '#4ab0e0', '#f4d040', '#a8e04a'][b % 4]);
          }
        }
      };
    });

    // ------------------------------------------------ the gym
    Rigs.register('orbital_gym', function (spec, ctx) {
      var runners = spec.runners_xz || [];
      return {
        radius: 80,
        draw: function (pen, t) {
          if (!pen.near) return;
          var M = MQ();
          for (var i = 0; i < runners.length; i++) {
            // on the treadmills: a robot, and a guest running (the belt goes
            // under the feet, so here a stride in place is right)
            var R = runners[i], f = frame([R[0], 0.9, R[1]], Math.PI / 2, 1);
            if (i % 2) robot(pen, f, { arms: [Math.sin(t * 9) * 0.8, -Math.sin(t * 9) * 0.8], colour: '#4ab0e0' });
            else if (M) person(pen, f, M.merge(M.run(t * 8.5, 0.6), { t: t, hat: 'headband', hatColour: '#f07aa8', wear: ['wristbands'] }));
          }
          // the boxer, gloves up, bobbing on his toes and jabbing
          var bp = spec.boxer_p, jab = Math.pow(Math.max(0, Math.sin(t * 5)), 2), cross = Math.pow(Math.max(0, Math.sin(t * 5 + 2.2)), 2);
          var bf = frame(bp, Math.sin(t * 0.7) * 1.2, 1);
          if (M) person(pen, bf, M.merge(M.walk(t * 7, 0.12), {
            t: t, hat: 'headband', hatColour: '#d8342a', wear: [{ k: 'gloves', c: '#d8342a' }],
            aimL: [0.45 - jab * 0.1, 2.35, 0.9 + jab * 1.0], aimR: [-0.45 + cross * 0.1, 2.2, 0.75 + cross * 1.1],
            nod: 0.15, lean: 0.12, twist: (jab - cross) * 0.25, bob: Math.abs(Math.sin(t * 7)) * 0.1 }));
          // the weightlifter raising a barbell from out in front of him up
          // over his head and down (straight-armed, the hands at the bar)
          var lp = spec.lifter_p, up = smooth(0.5 + 0.5 * Math.sin(t * 0.8));
          var lf = frame(lp, Math.PI / 2, 1);
          var la = 0.2 + up * (Math.PI / 2 - 0.25), hy = 1.98 + 1.9 * Math.sin(la), hz = 1.9 * Math.cos(la);
          if (M) person(pen, lf, { t: t, wear: ['wristbands'], spread: 0.16, nod: -0.25 * up, lean: -0.05 * up,
                                   aimL: [1.36, hy, hz], aimR: [-1.36, hy, hz] });
          lf = child(lf, [0, 2.0 + hy + 0.1 - 6.6 - up * 1.2, hz], 0, 0, 0);
          var bar = child(lf, [0, 6.6 + up * 1.2, 0], 0, 0, 0);
          pen.part(bar, 'box', [0, 0, 0], [7, 0.3, 0.3], CHROME, { m: 'metal' });
          pen.part(bar, 'cyl', [-3.6, 0, 0], [2.6, 0.8, 2.6], '#1a1a1a', { rz: Math.PI / 2 });
          pen.part(bar, 'cyl', [3.6, 0, 0], [2.6, 0.8, 2.6], '#1a1a1a', { rz: Math.PI / 2 });
        }
      };
    });

    // ------------------------------------------------ the spa
    Rigs.register('orbital_spa', function (spec, ctx) {
      var tubs = spec.tubs_xz || [];
      return {
        radius: 70,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < tubs.length; i++) {
            for (var k = 0; k < 10; k++) {
              var u = (t * 0.8 + k * 0.17 + i * 0.4) % 1;
              pen.r.pushRaw('sph', tubs[i][0] + Math.sin(k * 2.3) * 3, 1.25 + u * 0.4, tubs[i][1] + Math.cos(k * 1.7) * 2.5, 0, 0, 0,
                            0.5, 0.5, 0.5, Rigs.rgb('#f4ffff'), 0.6 * (1 - u), 0, 3, 0, null);
            }
          }
          var m = frame(spec.masseur_p, -Math.PI / 2, 1);
          var r = robot(pen, m, { colour: '#e8e0f4', trim: '#b8a8e0', arms: [-1.3 + Math.sin(t * 6) * 0.3, -1.3 + Math.cos(t * 6) * 0.3] });
          void r;
        }
      };
    });

    // ------------------------------------------------ the departures board
    Rigs.register('orbital_departures', function (spec) {
      var boards = spec.boards || [], W = spec.w || 26, H = spec.h || 7;
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near || !boards.length) return;
          var rows = 4, rh = (H - 0.8) / rows, f = frame(spec.p, 0, 1);
          for (var r = 0; r < rows; r++) {
            var cyc = 6 + r * 1.7, k = t / cyc, idx = (Math.floor(k) + r * 2) % boards.length, flip = k % 1;
            var y = H - 0.6 - (r + 0.5) * rh;
            if (flip < 0.06) {
              var a = flip / 0.06 * Math.PI;
              pen.part(child(f, [0, y + rh / 4, 0.05], a, 0, 0), 'box', [0, -rh / 4, 0], [W - 1, rh / 2 - 0.05, 0.04], '#14141c');
              pen.part(f, 'box', [0, y - rh / 4, 0.03], [W - 1, rh / 2 - 0.05, 0.04], '#14141c', { dec: boards[(idx + boards.length - 1) % boards.length] });
            } else {
              pen.part(f, 'box', [0, y, 0.03], [W - 1, rh - 0.1, 0.04], '#14141c', { dec: boards[idx] });
            }
          }
        }
      };
    });

    // ------------------------------------------------ the seekers' shuttle
    Rigs.register('orbital_shuttle', function (spec, ctx) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var setup = ctx && ctx.round ? (ctx.round().phase === 'setup') : false;
          var tail = spec.tail_p, glow = setup ? 0.7 + 0.3 * Math.sin(t * 9) : 0.3 + 0.1 * Math.sin(t * 2);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(frame([tail[0] - 0.4, tail[1], tail[2] + s * 5], 0, 1), 'sph', [0, 0, 0], [3.4 * glow, 3.4 * glow, 3.4 * glow], '#ff8a3a', { m: 'neon', a: 0.4 + glow * 0.4 });
          }
          var nose = spec.nose_p;
          if (Math.sin(t * 3) > 0.3) {
            pen.part(frame([nose[0] + 8.0, 1.2, nose[2]], 0, 1), 'sph', [0, 0, 0], [0.8, 0.8, 0.8], '#ff3a3a', { m: 'neon' });
            pen.part(frame([tail[0] + 4, 2.3, tail[2] - 14.0], 0, 1), 'sph', [0, 0, 0], [0.8, 0.8, 0.8], '#3aff6a', { m: 'neon' });
            pen.part(frame([tail[0] + 4, 2.3, tail[2] + 14.0], 0, 1), 'sph', [0, 0, 0], [0.8, 0.8, 0.8], '#ff3a3a', { m: 'neon' });
          }
          if (!pen.near) return;
          // the pilot robot at the controls, waving now and then
          var wave = Math.sin(t * 0.4) > 0.8;
          var pf = frame([nose[0] - 6.0, spec.p[1] + 1.4, nose[2] - 6.0], Math.PI / 2, 0.8);
          robot(pen, pf, { colour: WHITE, arms: [wave ? -2.8 + Math.sin(t * 9) * 0.3 : -1.2, -1.2], blink: setup && Math.sin(t * 6) > 0 });
          for (var k = 0; k < 6; k++) {
            if (Math.sin(t * (3 + k) + k) < 0) continue;
            pen.part(frame([nose[0] - 2.6, spec.p[1] + 4.3, nose[2] - 3 + k * 1.2], 0, 1), 'box', [0, 0, 0], [0.4, 0.08, 0.4], ['#ff4a3a', '#4aff6a', '#ffd23a'][k % 3], { m: 'neon' });
          }
        }
      };
    });

    // ------------------------------------------------ the spacewalker (easter egg)
    Rigs.register('orbital_spacewalker', function (spec, ctx) {
      var win = spec.window_p, wait = 0, visit = -99, said = -99;
      return {
        radius: 80,
        update: function (dt, t) {
          var q = nearest(ctx, win, 16, 8);
          if (q && Math.abs(q.p[2] - win[2]) < 14) wait += dt; else wait = Math.max(0, wait - dt * 2);
          if (wait > 3 && t - visit > 20) { visit = t; wait = 0; }
        },
        draw: function (pen, t) {
          var k = t - visit, p;
          var drift = [spec.p[0] + Math.sin(t * 0.13) * 30, spec.p[1] + Math.sin(t * 0.21) * 4, spec.p[2] + 6 + Math.cos(t * 0.17) * 4];
          if (k < 10) {
            var u = k < 2 ? k / 2 : k > 8 ? (10 - k) / 2 : 1, e = u * u * (3 - 2 * u);
            p = [drift[0] + (win[0] - drift[0]) * e, drift[1] + (win[1] - 2 - drift[1]) * e, drift[2] + (win[2] + 3.4 - drift[2]) * e];
            if (k > 3 && k < 3.2 && said !== visit) { said = visit; sound(ctx, 'pp_orb_knock', win, 1); }
          } else p = drift;
          var f = frame(p, Math.PI + Math.sin(t * 0.3) * 0.3, 1.1);
          var tumble = k < 10 ? 0 : Math.sin(t * 0.2) * 0.4;
          var g = child(f, [0, 2.6, 0], tumble, 0, Math.cos(t * 0.15) * 0.3);
          var knock = k > 3 && k < 4.2 ? Math.abs(Math.sin((k - 3) * 8)) : 0;
          var wave = k > 4.5 && k < 7.5 ? Math.sin(t * 8) * 0.4 : 0;
          // the spacewalker in the suit's helmet and life-support pack:
          // drifting, coming up to the window to knock on it and wave
          person(pen, child(g, [0, -2.6, 0], 0, 0, 0), {
            t: t, hat: 'eva', kit: [{ k: 'backpack', c: '#e8e8ec' }], spread: 0.12, ll: 0.15, rl: -0.1,
            aimL: knock ? [0.6, 2.4 + knock * 0.2, 1.8] : null,
            la: wave ? -2.7 + wave : -0.5, lx: wave ? 0.3 : 0.35,
            ra: k > 7.5 && k < 9 ? -2.0 : -0.4, rx: 0.4 });
          // the tether back to the hull
          var hx = spec.p[0] + 18, hy = spec.p[1] - 8, hz = win[2] + 1.4;
          var dx = p[0] - hx, dy = p[1] + 2 - hy, dz = p[2] - hz, len = Math.hypot(dx, dy, dz);
          if (pen.r && len > 0.1) {
            var yaw = Math.atan2(dx, dz), pitch = Math.atan2(dy, Math.hypot(dx, dz));
            pen.part(child(frame([hx + dx / 2, hy + dy / 2, hz + dz / 2], yaw, 1), [0, 0, 0], -pitch, 0, 0), 'box', [0, 0, 0], [0.12, 0.12, len], '#f4d040');
          }
        }
      };
    });

    // ------------------------------------------------ something in the vents (easter egg)
    Rigs.register('orbital_alien', function (spec, ctx) {
      var out = 0, gone = -99, waved = -99, ducked = false;
      return {
        radius: 40,
        update: function (dt, t) {
          var q = nearest(ctx, spec.vent_p, 12, 6);
          if (t - gone < 30) { out = 0; return; }
          if (q && q.d < 4.5 && out > 0.5) {
            if (waved < 0) { waved = t; sound(ctx, 'pp_orb_bloop', spec.p, 1); }
          }
          if (waved > 0 && t - waved > 2.5) { gone = t; waved = -99; out = 0; return; }
          var want = waved > 0 ? 1 : q && q.d < 11 && q.d > 4.5 ? 0 : 1;
          if (want === 0 && !ducked && out > 0.6) { ducked = true; sound(ctx, 'pp_orb_bloop', spec.p, 0.5); }
          if (want === 1) ducked = false;
          out = approach(out, want, want ? 0.6 : 4, dt);
        },
        draw: function (pen, t) {
          if (out < 0.02 && t - gone > 1.5) return;
          var v = spec.vent_p, f = frame([v[0] - 3.2 + out * 2.6, v[1], v[2]], Math.PI / 2, 0.8);
          var peek = Math.sin(t * 1.3) * 0.2;
          pen.part(f, 'cyl', [0, 1.4, 0], [1.6, 2.8, 1.4], '#7ae04a');
          var head = child(f, [0, 3.4, 0], 0, peek, 0.2 * Math.sin(t * 0.9));
          pen.part(head, 'sph', [0, 0.6, 0], [2.6, 2.2, 2.2], '#8af05a');
          pen.part(head, 'sph', [-0.55, 0.7, 0.9], [0.8, 1.0, 0.4], '#0a0a0a', { m: 'glass' });
          pen.part(head, 'sph', [0.55, 0.7, 0.9], [0.8, 1.0, 0.4], '#0a0a0a', { m: 'glass' });
          pen.part(head, 'cyl', [-0.5, 1.9, 0], [0.1, 1.0, 0.1], '#7ae04a');
          pen.part(head, 'cyl', [0.5, 1.9, 0], [0.1, 1.0, 0.1], '#7ae04a');
          pen.part(head, 'sph', [-0.5, 2.5, 0], [0.4, 0.4, 0.4], '#ff5aa8', { m: 'neon' });
          pen.part(head, 'sph', [0.5, 2.5, 0], [0.4, 0.4, 0.4], '#ff5aa8', { m: 'neon' });
          if (waved > 0) {
            var arm = child(f, [0.9, 2.4, 0], -2.6 + Math.sin(t * 10) * 0.4, 0, 0.3);
            pen.part(arm, 'box', [0, -0.7, 0], [0.3, 1.4, 0.3], '#7ae04a');
          }
          var since = t - gone;
          if (since >= 0 && since < 1.5) {
            for (var s = 0; s < 8; s++) {
              var a = s * TAU / 8 + since * 3;
              pen.part(frame([v[0] - 0.6 + Math.cos(a) * since * 3, 3 + Math.sin(a) * since * 3, v[2]], 0, 1), 'box', [0, 0, 0], [0.4, 0.4, 0.4], '#a8ff4a', { m: 'neon', a: 1 - since / 1.5 });
            }
          }
        }
      };
    });

    // ------------------------------------------------ the crew's cat (easter egg)
    Rigs.register('orbital_cat', function (spec, ctx) {
      var pos = spec.p.slice(), friend = 0, lastPurr = -99, mew = -99;
      return {
        radius: 40,
        update: function (dt, t) {
          var q = nearest(ctx, spec.p, 14, 12);
          var home = [spec.p[0] + Math.sin(t * 0.07) * 10, spec.p[1] + Math.sin(t * 0.11) * 2, spec.p[2] + Math.cos(t * 0.09) * 8];
          var goal = home;
          if (q) {
            goal = [q.p[0] + 2, q.p[1] + 6, q.p[2] + 2];
            friend = approach(friend, 1, 0.5, dt);
            if (q.d < 6 && t - lastPurr > 4) { lastPurr = t; sound(ctx, 'pp_orb_purr', pos, 0.9); }
          } else {
            friend = approach(friend, 0, 0.3, dt);
            if (t - mew > 25) { mew = t; sound(ctx, 'pp_orb_meow', pos, 0.5); }
          }
          for (var i = 0; i < 3; i++) pos[i] += (goal[i] - pos[i]) * Math.min(1, dt * 0.35);
        },
        draw: function (pen, t) {
          var f = frame(pos, t * 0.25, 1);
          var g = child(f, [0, 0, 0], Math.sin(t * 0.3) * 0.5, 0, t * 0.18);
          pen.part(g, 'box', [0, 0, 0], [1.4, 1.2, 2.8], '#f08a2a');
          pen.part(g, 'box', [0, 0.65, -0.2], [1.2, 0.1, 2.2], '#c86a1a');
          for (var k = 0; k < 4; k++) {
            var px = k < 2 ? -0.5 : 0.5, pz = k % 2 ? 1.0 : -1.0;
            pen.part(child(g, [px, -0.5, pz], Math.sin(t * 3 + k) * 0.6, 0, 0), 'box', [0, -0.5, 0], [0.4, 1.0, 0.4], '#f08a2a');
          }
          var tail = child(g, [0, 0.3, -1.4], 0.6 + Math.sin(t * 2) * 0.4, 0, Math.sin(t * 1.4) * 0.5);
          pen.part(tail, 'box', [0, 0, -0.9], [0.3, 0.3, 1.8], '#c86a1a');
          var head = child(g, [0, 0.6, 1.6], 0, 0, 0);
          pen.part(head, 'box', [0, 0, 0], [1.3, 1.1, 1.1], '#f08a2a');
          pen.part(head, 'box', [-0.4, 0.7, 0], [0.3, 0.4, 0.3], '#f08a2a');
          pen.part(head, 'box', [0.4, 0.7, 0], [0.3, 0.4, 0.3], '#f08a2a');
          pen.part(head, 'box', [-0.3, 0.15, 0.56], [0.2, 0.2, 0.04], friend > 0.5 ? '#2a2a2a' : '#5ae05a', { m: friend > 0.5 ? '' : 'neon' });
          pen.part(head, 'box', [0.3, 0.15, 0.56], [0.2, 0.2, 0.04], friend > 0.5 ? '#2a2a2a' : '#5ae05a', { m: friend > 0.5 ? '' : 'neon' });
          pen.part(head, 'sph', [0, 0.2, 0.1], [2.6, 2.6, 2.6], '#cfe8ff', { m: 'glass', a: 0.28 });
          pen.part(head, 'cyl', [0, -1.0, 0.1], [2.0, 0.3, 2.0], CHROME, { m: 'metal' });
          if (friend > 0.6 && t - lastPurr < 2.4) heart(pen, [pos[0], pos[1] + 2.4 + (t - lastPurr), pos[2]], 0.8, '#ff5a8a', 1 - (t - lastPurr) / 2.4);
        }
      };
    });
  }

  // ================================================= the arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, seg = K.seg, lerp = K.lerp, outBack = K.outBack;
    var dot = K.dot, additive = K.additive, fitSize = K.fitSize, between = K.between;

    function earth(ctx, t, d) {
      var cx = 260, cy = 1460, r = 1020;
      additive(ctx, function () { dot(ctx, '#4a8aff', cx, cy, r + 120, 0.35); });
      var g = ctx.createRadialGradient(cx + 300, cy - 500, 100, cx, cy, r);
      g.addColorStop(0, '#5a9af0'); g.addColorStop(0.7, '#2a5ac0'); g.addColorStop(1, '#16307a');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, r, 0, TAU); ctx.fill();
      ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, r, 0, TAU); ctx.clip();
      var spin = t * 12;
      d.lands.forEach(function (l) {
        ctx.fillStyle = l.c;
        ctx.beginPath(); ctx.ellipse(l.x + spin, l.y, l.w, l.h, l.a, 0, TAU); ctx.fill();
      });
      ctx.fillStyle = 'rgba(255,255,255,0.75)';
      d.clouds.forEach(function (c) {
        ctx.beginPath(); ctx.ellipse(c.x + spin * 1.6, c.y, c.w, c.w * 0.25, c.a, 0, TAU); ctx.fill();
      });
      ctx.restore();
      ctx.strokeStyle = 'rgba(160,210,255,0.8)'; ctx.lineWidth = 6;
      ctx.beginPath(); ctx.arc(cx, cy, r + 2, Math.PI * 1.15, Math.PI * 1.98); ctx.stroke();
    }

    function station(ctx, t, s) {
      var x = 860, y = 400;
      ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
      // the wheel round it, turning (a highlight running round the ellipse)
      ctx.strokeStyle = '#c8ccd4'; ctx.lineWidth = 16;
      ctx.beginPath(); ctx.ellipse(0, 20, 420, 90, -0.06, 0, TAU); ctx.stroke();
      for (var k = 0; k < 18; k++) {
        var a = k * TAU / 18 + t * 0.3;
        ctx.fillStyle = Math.sin(a) > 0 ? '#ffe6a0' : '#8a8e98';
        ctx.fillRect(Math.cos(a) * 420 - 6, 20 + Math.sin(a) * 90 - 4 - Math.cos(a) * 25, 12, 8);
      }
      // the solar wings
      ctx.fillStyle = '#2a4a9a';
      for (var w = 0; w < 4; w++) { ctx.fillRect(-380 + w * 50, -60, 44, 70); ctx.fillRect(176 + w * 50, -60, 44, 70); }
      ctx.fillStyle = '#d8dce2'; ctx.fillRect(-380, -28, 760, 6);
      // the hull: two decks of windows, the glass roof, the name
      ctx.fillStyle = '#eef0f2'; ctx.beginPath();
      ctx.moveTo(-200, -70); ctx.lineTo(200, -70); ctx.quadraticCurveTo(250, -70, 250, -20); ctx.lineTo(250, 70);
      ctx.quadraticCurveTo(250, 110, 200, 110); ctx.lineTo(-200, 110); ctx.quadraticCurveTo(-250, 110, -250, 70);
      ctx.lineTo(-250, -20); ctx.quadraticCurveTo(-250, -70, -200, -70); ctx.fill();
      ctx.fillStyle = '#c8ccd4'; ctx.fillRect(-250, 18, 500, 6);
      for (var r = 0; r < 2; r++) {
        for (var c = 0; c < 14; c++) {
          var on = ((c * 7 + r * 3 + Math.floor(t * 2)) % 9) > 1;
          ctx.fillStyle = on ? '#ffe6a0' : '#3a4a6a';
          ctx.fillRect(-224 + c * 33, -44 + r * 74, 20, 26);
        }
      }
      var dome = ctx.createLinearGradient(0, -130, 0, -70);
      dome.addColorStop(0, 'rgba(160,220,255,0.9)'); dome.addColorStop(1, 'rgba(60,120,200,0.9)');
      ctx.fillStyle = dome; ctx.beginPath(); ctx.ellipse(0, -70, 120, 56, 0, Math.PI, TAU); ctx.fill();
      ctx.fillStyle = '#ffd23a'; ctx.beginPath(); ctx.arc(0, -96, 10, 0, TAU); ctx.fill();
      ctx.fillStyle = '#24305a'; ctx.fillRect(-120, -152, 240, 26);
      ctx.fillStyle = '#f4d878'; ctx.font = 'bold 18px Verdana, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('STARLIGHT ORBITAL', 0, -139);
      // the dock's doors, open, lights winking
      ctx.fillStyle = '#1a2040'; ctx.fillRect(-40, 70, 80, 40);
      if (Math.sin(t * 6) > 0) { ctx.fillStyle = '#3aff6a'; ctx.fillRect(48, 86, 8, 8); ctx.fillStyle = '#ff3a3a'; ctx.fillRect(-56, 86, 8, 8); }
      // masts and running lights
      ctx.strokeStyle = '#d8dce2'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(-160, -70); ctx.lineTo(-160, -150); ctx.moveTo(170, -70); ctx.lineTo(170, -170); ctx.stroke();
      if (Math.sin(t * 3) > 0) { ctx.fillStyle = '#ff3a3a'; ctx.fillRect(-163, -155, 6, 6); ctx.fillRect(167, -175, 6, 6); }
      ctx.restore();
    }

    function shuttle(ctx, t) {
      // in from the bottom right, banking, into the dock
      var k = seg(t, 0.6, 4.0), e = k * k * (3 - 2 * k);
      if (k <= 0 || k >= 1) return;
      var x = lerp(1500, 860, e), y = lerp(860, 470, e) + Math.sin(k * 3) * 30, s = lerp(1.6, 0.12, e);
      ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(lerp(-0.35, 0, e));
      additive(ctx, function () { dot(ctx, '#ff9a3a', 150, 0, 120, 0.7); });
      ctx.fillStyle = '#eef0f2'; ctx.beginPath();
      ctx.moveTo(-180, 0); ctx.quadraticCurveTo(-120, -56, 40, -50); ctx.lineTo(140, -36); ctx.lineTo(140, 36); ctx.lineTo(40, 50);
      ctx.quadraticCurveTo(-120, 56, -180, 0); ctx.fill();
      ctx.fillStyle = '#f08a2a'; ctx.fillRect(-120, -6, 250, 12);
      ctx.fillStyle = '#2a3a5a'; ctx.beginPath(); ctx.moveTo(-170, -4); ctx.quadraticCurveTo(-140, -36, -96, -30); ctx.lineTo(-96, -4); ctx.fill();
      ctx.fillStyle = '#d8dce2'; ctx.beginPath(); ctx.moveTo(40, -46); ctx.lineTo(120, -110); ctx.lineTo(150, -110); ctx.lineTo(120, -40); ctx.fill();
      ctx.fillStyle = '#ffe6a0';
      for (var w = 0; w < 4; w++) ctx.fillRect(-60 + w * 34, -26, 18, 14);
      ctx.restore();
    }

    Intro.register('pp_orbital', {
      name: NAME,
      tagline: 'Two decks, one pool, no gravity guaranteed. Stay under something.',
      accent: ACCENT,
      cues: [[0.2, 'pp_orb_chime', 0.8], [0.8, 'pp_orb_whoosh', 0.9], [3.2, 'pp_orb_beep', 0.7], [3.9, 'pp_orb_chime', 0.9]],
      shakes: [[3.95, 3, 0.25]],
      tagY: 640, tagAt: 4.9,
      setup: function (r) {
        var d = { stars: [], lands: [], clouds: [] };
        for (var i = 0; i < 160; i++) d.stars.push({ x: between(r, 0, VW), y: between(r, 0, VH), s: between(r, 1, 3), p: between(r, 0, 6) });
        for (var l = 0; l < 7; l++) d.lands.push({ x: between(r, -500, 900), y: between(r, 500, 900), w: between(r, 80, 220), h: between(r, 40, 120), a: between(r, -1, 1), c: l % 3 ? '#4a9a4a' : '#b89a5a' });
        for (var c = 0; c < 9; c++) d.clouds.push({ x: between(r, -600, 900), y: between(r, 460, 900), w: between(r, 80, 200), a: between(r, -0.4, 0.4) });
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#01020a'); sky.addColorStop(1, '#0a1638');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        d.stars.forEach(function (s) {
          ctx.fillStyle = 'rgba(255,255,255,' + (0.5 + 0.5 * Math.sin(t * 2 + s.p)).toFixed(2) + ')';
          ctx.fillRect(s.x, s.y, s.s, s.s);
        });
        // the Moon, up in the corner
        ctx.fillStyle = '#e8e4d8'; ctx.beginPath(); ctx.arc(1380, 150, 64, 0, TAU); ctx.fill();
        ctx.fillStyle = '#c8c4b8';
        [[1360, 130, 14], [1400, 170, 10], [1395, 120, 7], [1350, 175, 8]].forEach(function (c) { ctx.beginPath(); ctx.arc(c[0], c[1], c[2], 0, TAU); ctx.fill(); });
        additive(ctx, function () { dot(ctx, '#c8d4ff', 1380, 150, 160, 0.25); });
        earth(ctx, t, d);
        station(ctx, t, lerp(0.86, 1.0, seg(t, 0, 4)));
        shuttle(ctx, t);
        additive(ctx, function () {
          var k = seg(t, 3.9, 4.4);
          if (k > 0 && k < 1) dot(ctx, '#8af0ff', 860, 480, 260 * k, 0.5 * (1 - k));
        });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase();
        var k = outBack(seg(t, 4.2, 4.9), 1.4);
        if (k <= 0) return;
        ctx.save(); ctx.translate(800, 150); ctx.scale(k * 0.92, k * 0.92);
        // a sputnik starburst behind, an orbit round it with a moon going round
        ctx.strokeStyle = 'rgba(255,214,120,0.9)'; ctx.lineWidth = 4;
        for (var i = 0; i < 12; i++) {
          var a = i * TAU / 12 + t * 0.2, len = i % 2 ? 150 : 210;
          ctx.beginPath(); ctx.moveTo(Math.cos(a) * 70, Math.sin(a) * 70 * 0.5); ctx.lineTo(Math.cos(a) * len, Math.sin(a) * len * 0.5); ctx.stroke();
          ctx.fillStyle = '#ffd678'; ctx.beginPath(); ctx.arc(Math.cos(a) * len, Math.sin(a) * len * 0.5, 6, 0, TAU); ctx.fill();
        }
        ctx.strokeStyle = 'rgba(138,240,255,0.8)'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.ellipse(0, 0, 520, 90, -0.08, 0, TAU); ctx.stroke();
        var oa = t * 1.6;
        ctx.fillStyle = '#8af0ff'; ctx.beginPath(); ctx.arc(Math.cos(oa) * 520, Math.sin(oa) * 90 - Math.cos(oa) * 40, 12, 0, TAU); ctx.fill();
        var size = fitSize(ctx, name, 'bold italic #px Verdana, sans-serif', 96, 1100, 0.04);
        ctx.font = 'bold italic ' + size + 'px Verdana, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        var g = ctx.createLinearGradient(0, -size / 2, 0, size / 2);
        g.addColorStop(0, '#ffffff'); g.addColorStop(0.45, '#c8d4e4'); g.addColorStop(0.5, '#6a7a94'); g.addColorStop(1, '#e8eef8');
        ctx.fillStyle = 'rgba(0,10,40,0.8)'; ctx.fillText(name, 5, 6);
        ctx.fillStyle = g; ctx.fillText(name, 0, 0);
        ctx.strokeStyle = '#f08a2a'; ctx.lineWidth = 2; ctx.strokeText(name, 0, 0);
        ctx.restore();
      }
    });
  }

  // ======================================================= world page
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    function eyes(h, front, gap) {
      gap = gap || 0.4;
      return [{ t: 'sph', p: [-gap, h, front], s: [0.5, 0.5, 0.2], c: '#ffffff' },
              { t: 'sph', p: [gap, h, front], s: [0.5, 0.5, 0.2], c: '#ffffff' },
              { t: 'sph', p: [-gap + 0.08, h - 0.05, front + 0.1], s: [0.22, 0.22, 0.1], c: '#1a1a1a' },
              { t: 'sph', p: [gap + 0.08, h - 0.05, front + 0.1], s: [0.22, 0.22, 0.1], c: '#1a1a1a' }];
    }
    Thumbs.registerWorld('pp_orbital', {
      sky: { top: '#01020a', horizon: '#0a1638', sun: [0.5, 0.3, 0.6], clouds: 0, tint: '#b8a890' },
      camera: [[12, 9, 20], [-2, 5, -6], 52],
      build: function (parts, k) {
        k.box([0, -0.25, 0], [60, 0.5, 50], '#e8e4dc');
        k.box([0, 0.03, 0], [30, 0.06, 26], '#c8541e');
        k.box([0, 12, -21], [60, 24, 1.2], '#eef0f2');
        k.box([-29, 12, 0], [1.2, 24, 50], '#dde0e6');
        k.box([0, 24.2, 0], [60, 0.4, 50], '#c8ccd4');
        // the great round window, the Earth turning outside it
        k.shape('cyl', [-2, 12, -20.3], [16, 0.4, 16], '#0a1030', { r: [Math.PI / 2, 0, 0], m: 'neon' });
        k.shape('torus', [-2, 12, -20.2], [18, 2.4, 18], '#d8dce2', { r: [Math.PI / 2, 0, 0], m: 'metal' });
        k.shape('sph', [-3.5, 9.6, -20.05], [9, 9, 0.5], '#2a62c8', { m: 'neon' });
        k.shape('sph', [-5.0, 10.6, -19.85], [3.4, 2.2, 0.3], '#4a9a4a', { m: 'neon' });
        k.shape('sph', [-2.2, 8.2, -19.85], [2.4, 1.6, 0.3], '#b89a5a', { m: 'neon' });
        k.shape('sph', [-3.0, 12.4, -19.8], [4.2, 0.9, 0.3], '#f4f8ff', { m: 'neon' });
        k.shape('sph', [-1.0, 9.8, -19.8], [2.6, 0.7, 0.3], '#f4f8ff', { m: 'neon' });
        [[2, 16], [4, 13], [-1, 17], [3.5, 10], [0.5, 14.5], [-5.5, 15.5]].forEach(function (st) {
          k.box([st[0], st[1], -20.05], [0.25, 0.25, 0.1], '#ffffff', { m: 'neon' });
        });
        k.box([0, 6, -20.35], [60, 0.8, 0.1], '#f08a2a');
        k.box([-28.35, 6, 0], [0.1, 0.8, 50], '#f08a2a');
        // an egg chair, a lava lamp, a chrome robot, a space helmet with eyes
        k.attach(-14, 0, -6, 0.6, [
          { t: 'cyl', p: [0, 0.2, 0], s: [3.0, 0.4, 3.0], c: '#d8dce2', m: 'metal' },
          { t: 'sph', p: [0, 3.6, 0], s: [5.4, 6.0, 5.4], c: '#eef0f2' },
          { t: 'sph', p: [0, 3.6, 0.9], s: [4.0, 4.6, 4.0], c: '#f08a2a' }]);
        k.attach(8, 0, -14, 0, [
          { t: 'cone', p: [0, 0.8, 0], s: [1.8, 1.6, 1.8], c: '#d8dce2', m: 'metal' },
          { t: 'cyl', p: [0, 3.0, 0], s: [1.2, 3.0, 1.2], c: '#ff5aa8', m: 'glass', a: 0.7 },
          { t: 'sph', p: [0, 2.6, 0], s: [0.7, 0.9, 0.7], c: '#ffd23a', m: 'neon' },
          { t: 'cone', p: [0, 5.0, 0], s: [1.2, 1.0, 1.2], c: '#d8dce2', m: 'metal' }]);
        k.attach(12, 0, -4, -0.5, [
          { t: 'cyl', p: [0, 2.4, 0], s: [2.4, 3.0, 2.4], c: '#d8dce2', m: 'metal' },
          { t: 'cyl', p: [0, 4.0, 0], s: [2.6, 0.2, 2.6], c: '#f08a2a' },
          { t: 'sph', p: [0, 5.0, 0], s: [2.0, 1.7, 2.0], c: '#d8dce2', m: 'metal' },
          { t: 'box', p: [-0.4, 5.1, 0.9], s: [0.4, 0.25, 0.1], c: '#8af0ff', m: 'neon' },
          { t: 'box', p: [0.4, 5.1, 0.9], s: [0.4, 0.25, 0.1], c: '#8af0ff', m: 'neon' },
          { t: 'cyl', p: [0, 6.2, 0], s: [0.12, 0.8, 0.12], c: '#d8dce2' },
          { t: 'sph', p: [0, 6.7, 0], s: [0.4, 0.4, 0.4], c: '#ff3a3a', m: 'neon' }]);
        k.attach(2, 0, 4, 0.2, [
          { t: 'cyl', p: [0, 0.3, 0], s: [2.4, 0.6, 2.4], c: '#d8dce2', m: 'metal' },
          { t: 'sph', p: [0, 1.9, 0], s: [2.8, 2.8, 2.8], c: '#eef0f2' },
          { t: 'sph', p: [0, 2.0, 0.6], s: [2.0, 1.6, 1.8], c: '#e0a020', m: 'metal' }].concat(eyes(2.1, 1.55, 0.45)));
      }
    });
  }
})(window);
