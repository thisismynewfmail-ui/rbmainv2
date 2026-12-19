/* Le Grand Chef (Prop Panic) -- the place's own client script: its moving
   scenery, its arrival scene and its world-page picture
   (app/game/maps/events/prop_panic/chef.py builds the restaurant).

   Rigs (all drawn, none solid):
     chef_eiffel     the tower across the river: its gold lights, its beacon,
                     and the sparkle at the top of every minute
     chef_brigade    the cooks on the line (tossing, stirring, tasting,
                     flipping), the commis at the island and the head chef
                     at the pass -- who stand to attention for the inspector
     chef_flambe     pans on the range that go up in flames now and then
     chef_rat        a little rat in a toque who lives behind the skirting
                     and cooks when nobody is about
     chef_waiters    waiters on their rounds of the dining room, trays high
     chef_diners     the diners: eating, toasting, jumping at a popper and
                     applauding a find
     chef_barman     the barman shaking, pouring and polishing
     chef_chandelier crystal drops and candles that tremble at a pop
     chef_pianist    the salon's pianist
     chef_bees       bees round the roof garden's hives (they follow you)
     chef_cat        a black cat on its rounds of the roof garden
     chef_washing    aprons and jackets on the line on the roof
     chef_baker      the boulangerie's baker, from counter to oven
     chef_kiosk      the newspaper seller ("EXTRA!" when somebody's found)
     chef_pigeons    pigeons pecking, until somebody comes too close
     chef_scooter    a scooter buzzing up and down the street (it swerves)
     chef_2cv        the inspector's little grey car, which flashes when he
                     is on his way
     chef_market     the market's traders, shoppers and strings of bulbs
     chef_clock      the market clock, which strikes when the seekers are out
     chef_mime       the mime in the bandstand (step into his box...)
     chef_carousel   the carousel's horses, its riders and its bulbs
     chef_petanque   three old men at boules, arguing about every throw
     chef_festoon    strings of bulbs over the terrace
     chef_accordion  the accordionist on the quay (dance for an encore)
     chef_painter    the painter at his easel (stand for a portrait...)
     chef_umbrellas  people walking the quay in the rain
     chef_lovers     two people under one umbrella
     chef_boats      the tour boats going by on the river
     chef_fish       fish jumping in the Seine
     chef_puddle     the rain on the puddles */
(function (global) {
  'use strict';
  var NAME = 'Le Grand Chef', ACCENT = '#e8b04a';
  var TAU = Math.PI * 2;
  var WHITE = '#f6f6f2', BLACK = '#1c1c20', CLARET = '#7a1a2a', BRASS = '#d0a048', GOLD = '#ffcc66';

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('pp_chef_rain', function (vol) {
      this.noise({ filter: 'highpass', freq: 2400, dur: 1.6, gain: 0.035 * vol });
      this.noise({ filter: 'bandpass', freq: 900, dur: 1.2, gain: 0.02 * vol });
    });
    GA.register('pp_chef_flambe', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1400, freqEnd: 300, dur: 0.9, gain: 0.22 * vol });
      this.tone({ type: 'sawtooth', freq: 90, freqEnd: 55, dur: 0.5, gain: 0.05 * vol });
    });
    GA.register('pp_chef_accordion', function (vol) {
      // a little waltz phrase, two reeds a hair apart
      [[392, 0], [440, 160], [494, 320], [523, 480], [494, 800], [440, 960], [392, 1120], [330, 1440]].forEach(function (n) {
        this.later(n[1], function () {
          this.tone({ type: 'square', freq: n[0], dur: 0.3, gain: 0.025 * vol });
          this.tone({ type: 'square', freq: n[0] * 1.006, dur: 0.3, gain: 0.02 * vol });
        });
      }, this);
      [0, 480, 960, 1440].forEach(function (at) {
        this.later(at, function () { this.tone({ type: 'triangle', freq: 98, dur: 0.25, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('pp_chef_piano', function (vol) {
      [262, 330, 392, 523, 659, 523, 392].forEach(function (f, i) {
        this.later(i * 140, function () { this.tone({ type: 'triangle', freq: f, dur: 0.9, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('pp_chef_clink', function (vol) {
      this.tone({ type: 'sine', freq: 2600, dur: 0.35, gain: 0.06 * vol });
      this.later(40, function () { this.tone({ type: 'sine', freq: 3100, dur: 0.3, gain: 0.05 * vol }); });
    });
    GA.register('pp_chef_squeak', function (vol) {
      this.tone({ type: 'sine', freq: 2200, freqEnd: 3200, dur: 0.12, gain: 0.07 * vol });
      this.later(140, function () { this.tone({ type: 'sine', freq: 2400, freqEnd: 3400, dur: 0.1, gain: 0.06 * vol }); });
    });
    GA.register('pp_chef_bell', function (vol) {
      // the pass's service bell
      this.tone({ type: 'sine', freq: 1975, dur: 0.9, gain: 0.08 * vol });
      this.tone({ type: 'sine', freq: 3950, dur: 0.4, gain: 0.03 * vol });
    });
    GA.register('pp_chef_clock', function (vol) {
      [0, 900, 1800].forEach(function (at) {
        this.later(at, function () {
          this.tone({ type: 'sine', freq: 196, dur: 1.6, gain: 0.16 * vol });
          this.tone({ type: 'triangle', freq: 392, dur: 0.9, gain: 0.05 * vol });
        });
      }, this);
    });
    GA.register('pp_chef_horn', function (vol) {
      this.tone({ type: 'sawtooth', freq: 110, dur: 1.4, gain: 0.08 * vol });
      this.tone({ type: 'sawtooth', freq: 138, dur: 1.4, gain: 0.06 * vol });
    });
    GA.register('pp_chef_honk', function (vol) {
      this.tone({ type: 'square', freq: 440, dur: 0.12, gain: 0.06 * vol });
      this.later(170, function () { this.tone({ type: 'square', freq: 440, dur: 0.16, gain: 0.06 * vol }); });
    });
    GA.register('pp_chef_scooter', function (vol) {
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 95, dur: 1.2, gain: 0.04 * vol });
      this.noise({ filter: 'bandpass', freq: 400, dur: 1.0, gain: 0.03 * vol });
    });
    GA.register('pp_chef_coo', function (vol) {
      this.tone({ type: 'sine', freq: 330, freqEnd: 260, dur: 0.25, gain: 0.05 * vol });
      this.later(300, function () { this.tone({ type: 'sine', freq: 300, freqEnd: 240, dur: 0.35, gain: 0.05 * vol }); });
    });
    GA.register('pp_chef_flap', function (vol) {
      for (var i = 0; i < 6; i++) {
        this.later(i * 60, function () { this.noise({ filter: 'bandpass', freq: 700, dur: 0.06, gain: 0.08 * vol }); });
      }
    });
    GA.register('pp_chef_cloche', function (vol) {
      this.tone({ type: 'sine', freq: 1568, dur: 1.2, gain: 0.08 * vol });
      this.tone({ type: 'sine', freq: 2349, dur: 0.8, gain: 0.04 * vol });
      this.noise({ filter: 'highpass', freq: 3000, dur: 0.5, gain: 0.05 * vol });
    });
    GA.register('pp_chef_star', function (vol) {
      this.tone({ type: 'triangle', freq: 1318, dur: 0.4, gain: 0.07 * vol });
      this.later(60, function () { this.tone({ type: 'sine', freq: 1976, dur: 0.5, gain: 0.05 * vol }); });
    });
    GA.register('pp_chef_carousel', function (vol) {
      // a fairground organ's oom-pah-pah
      [[523, 0], [659, 220], [784, 440], [659, 660], [698, 880], [880, 1100], [784, 1320], [659, 1540]].forEach(function (n) {
        this.later(n[1], function () {
          this.tone({ type: 'square', freq: n[0], dur: 0.18, gain: 0.025 * vol });
          this.tone({ type: 'triangle', freq: n[0] / 2, dur: 0.18, gain: 0.02 * vol });
        });
      }, this);
      [0, 440, 880, 1320].forEach(function (at) {
        this.later(at, function () { this.tone({ type: 'triangle', freq: 131, dur: 0.15, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('pp_chef_clack', function (vol) {
      this.tone({ type: 'square', freq: 1800, freqEnd: 1200, dur: 0.06, gain: 0.08 * vol });
      this.noise({ filter: 'highpass', freq: 2500, dur: 0.05, gain: 0.06 * vol });
    });
    GA.register('pp_chef_splash', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1800, freqEnd: 500, dur: 0.35, gain: 0.08 * vol });
    });
  }

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, hash = Rigs.hash;
    var approach = Rigs.approach, approachAngle = Rigs.approachAngle, wander = Rigs.wander;
    var PP = global.PPRigs || {};

    function twistNow(ctx) {
      var s = ctx && ctx.twist ? ctx.twist() : null;
      return s ? (s.phase || 'idle') : 'idle';
    }
    function people(ctx) { return ctx && ctx.players ? ctx.players() || [] : []; }
    /* The nearest player to ``p`` within ``far`` (on about the same level). */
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
       static/js/game/mannequin.js), saying who they are with a hat and a
       little kit and doing whatever the pose says. */
    function person(pen, f, o) { return PP.person ? PP.person(pen, f, o) : null; }
    function MQ() { return global.Mannequin; }
    function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
    function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
    function wrap(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }
    /* The way from a to b, as a yaw. */
    function facing(a, b) { return Math.atan2(b[0] - a[0], b[2] - a[2]); }
    /* Where somebody facing ``yaw`` from ``at`` turns the head to see ``q``
       (clamped to what a neck does). */
    function lookAt(at, yaw, q, most) { return clamp(wrap(facing(at, q) - yaw), -(most || 1.2), most || 1.2); }
    /* A cook on the line: the toque, the apron, a neckerchief. */
    function cookKit(scarf) { return { hat: 'chef', kit: ['apron', { k: 'neckerchief', c: scarf || '#2a4a9a' }] }; }
    /* A waiter: the long waist apron and a black bow tie. */
    var WAITER = { wear: ['waistapron', 'bowtie'] };
    function heart(pen, p, s, colour, a) {
      var f = frame(p, 0, s);
      pen.part(f, 'sph', [-0.28, 0.1, 0], [0.62, 0.62, 0.3], colour || '#ff5a8a', { m: 'neon', a: a });
      pen.part(f, 'sph', [0.28, 0.1, 0], [0.62, 0.62, 0.3], colour || '#ff5a8a', { m: 'neon', a: a });
      pen.part(f, 'cone', [0, -0.3, 0], [0.86, 0.7, 0.3], colour || '#ff5a8a', { m: 'neon', a: a, rx: Math.PI });
    }
    function note(pen, p, s, colour, a) {
      var f = frame(p, 0, s);
      pen.part(f, 'sph', [0, 0, 0], [0.5, 0.36, 0.2], colour, { m: 'neon', a: a });
      pen.part(f, 'box', [0.22, 0.55, 0], [0.08, 1.1, 0.08], colour, { m: 'neon', a: a });
      pen.part(f, 'box', [0.38, 1.0, 0], [0.34, 0.12, 0.08], colour, { m: 'neon', a: a, rz: -0.5 });
    }
    /* An umbrella held at ``f`` (the hand), its shaft up the frame's y. */
    function umbrella(pen, f, colour, open) {
      var w = 5.2 * (open || 1);
      pen.part(f, 'cyl', [0, 1.9, 0], [0.12, 3.8, 0.12], '#2a2a2a');
      pen.part(f, 'box', [0, -0.1, 0.25], [0.12, 0.12, 0.6], '#3a2a1a');
      pen.part(f, 'hemi', [0, 3.6, 0], [w, 1.6, w], colour);
      pen.part(f, 'cyl', [0, 5.3, 0], [0.12, 0.4, 0.12], '#2a2a2a');
      for (var k = 0; k < 8; k++) {
        var a = k / 8 * TAU;
        pen.part(f, 'sph', [Math.cos(a) * w * 0.48, 3.62, Math.sin(a) * w * 0.48], [0.14, 0.14, 0.14], '#2a2a2a');
      }
    }
    /* Where along a polyline loop of ``pts`` a walker is at time ``t``:
       ``speed`` units a second, ``pause`` seconds at every corner. */
    function patrol(pts, t, speed, pause) {
      var legs = [], total = 0;
      for (var i = 0; i < pts.length; i++) {
        var a = pts[i], b = pts[(i + 1) % pts.length];
        var len = Math.hypot(b[0] - a[0], b[2] - a[2]);
        legs.push({ a: a, b: b, d: len / speed });
        total += len / speed + pause;
      }
      var k = ((t % total) + total) % total;
      for (var j = 0; j < legs.length; j++) {
        var L = legs[j];
        var yaw = Math.atan2(L.b[0] - L.a[0], L.b[2] - L.a[2]);
        if (k < L.d) {
          var u = k / L.d;
          return { p: [L.a[0] + (L.b[0] - L.a[0]) * u, L.a[1] + (L.b[1] - L.a[1]) * u, L.a[2] + (L.b[2] - L.a[2]) * u],
                   yaw: yaw, moving: true, leg: j };
        }
        k -= L.d;
        if (k < pause) return { p: L.b.slice(), yaw: yaw, moving: false, leg: j, wait: k };
        k -= pause;
      }
      return { p: pts[0].slice(), yaw: 0, moving: false, leg: 0 };
    }

    // ------------------------------------------------ the Eiffel Tower
    Rigs.register('chef_eiffel', function (spec) {
      var base = spec.p, dots = [];
      function half(h) {
        if (h < 52) return 14.6 - h * 0.15;
        if (h < 108) return 6.4 - (h - 52) * 0.02;
        if (h < 192) return 3.4 - (h - 108) * 0.012;
        return Math.max(0.2, 2.2 - (h - 192) * 0.12);
      }
      for (var h = 2; h < 206; h += (h < 52 ? 3.4 : 4.2)) {
        var w = half(h);
        for (var c = 0; c < 4; c++) {
          var sx = c % 2 ? 1 : -1, sz = c < 2 ? 1 : -1;
          dots.push([base[0] + sx * w, base[1] + h, base[2] + sz * w]);
        }
        if (h < 110) {
          for (var e = 0; e < 4; e++) {
            var t = e < 2 ? 1 : -1;
            dots.push(e % 2 ? [base[0] + t * w, base[1] + h, base[2]] : [base[0], base[1] + h, base[2] + t * w]);
          }
        }
      }
      // the arch under the first platform, the platforms' rims
      for (var k = 0; k <= 12; k++) {
        var a = k / 12 * Math.PI, ax = Math.cos(a) * 10.0, ay = 28.6 + Math.sin(a) * 21.4;
        dots.push([base[0] + ax, base[1] + ay, base[2] + 12.2]);
        dots.push([base[0] + ax, base[1] + ay, base[2] - 12.2]);
      }
      return {
        radius: 320,
        at: [base[0], base[1] + 100, base[2]],
        draw: function (pen, t) {
          var sparkle = (t % 60) < 10;
          for (var i = 0; i < dots.length; i++) {
            var d = dots[i];
            pen.r.pushRaw('box', d[0], d[1], d[2], 0, 0, 0, 1.1, 1.1, 1.1, Rigs.rgb(GOLD), 1, 0, 2, 0, null);
            if (sparkle && hash(i * 7.3 + Math.floor(t * 9)) > 0.72) {
              pen.r.pushRaw('box', d[0] + 0.6, d[1] + 0.8, d[2] + 0.6, 0, 0, 0, 1.6, 1.6, 1.6,
                            Rigs.rgb('#ffffff'), 1, 0, 2, 0, null);
            }
          }
          // the beacon at the top, sweeping round
          var top = [base[0], base[1] + 196, base[2]];
          pen.part(frame(top, 0, 1), 'sph', [0, 0, 0], [3, 3, 3], '#fff4c8', { m: 'neon' });
          for (var b = 0; b < 2; b++) {
            var ang = t * 0.45 + b * Math.PI;
            var far = [top[0] + Math.sin(ang) * 300, top[1] - 8, top[2] + Math.cos(ang) * 300];
            pen.rod(top, far, 5, '#fff4c8', { m: 'neon', a: 0.1 });
          }
        }
      };
    });

    // ------------------------------------------------ the brigade
    /* The cooks stand at the range (it is in front of them, 1.1 off),
       each at a job: a sauté pan tossed over the flame, a pot stirred, a
       sauce tasted off a spoon, crêpes flipped.  The commis chops at the
       island; the head chef walks the pass, plating, calling the orders
       and ringing the bell.  When the inspector comes into the kitchen
       they all stand to attention, and they cheer a find. */
    Rigs.register('chef_brigade', function (spec, ctx) {
      var p = spec.p;
      var line = [
        { dx: -12, job: 'toss', scarf: '#2a4a9a' },
        { dx: -6, job: 'stir', scarf: '#b8342a' },
        { dx: 0, job: 'taste', scarf: '#2a2a2a' },
        { dx: 6, job: 'crepe', scarf: '#d8a830' },
        { dx: 12, job: 'stir', scarf: '#3a7a3a' }];
      var attention = 0, cheer = 0, rang = -1;
      return {
        radius: 60,
        event: function (kind, msg) {
          if (kind === 'pp_insp_room' && /kitchen/.test((msg && msg.room) || '')) attention = 6;
          if (kind === 'pp_found') cheer = 2.5;
        },
        update: function (dt) { attention = Math.max(0, attention - dt); cheer = Math.max(0, cheer - dt); },
        draw: function (pen, t) {
          var M = MQ();
          if (!M) return;
          var phase = twistNow(ctx);
          var hurry = phase === 'on' ? 2.0 : (phase === 'warn' ? 1.5 : 1.0);
          var still = attention > 0;
          for (var i = 0; i < line.length; i++) {
            var c = line[i], s = t * hurry + i * 1.7, seed = i * 3.1;
            var f = frame([p[0] + c.dx, p[1], p[2] - 0.8], Math.PI, 1);
            var o = M.merge(M.idle(t, seed), cookKit(c.scarf), { t: t, seed: seed });
            if (still) {
              o.turn = Math.sin(t * 2 + i) * 0.3; o.nod = -0.05; o.la = 0.02; o.ra = -0.02;
              person(pen, f, o);
              continue;
            }
            if (cheer > 0) { person(pen, f, M.merge(o, M.cheer(t, seed))); continue; }
            o.aimL = [0.85, 1.15, 1.55];                 // the other hand on the range's rail
            o.nod = 0.22; o.lean = 0.06;
            if (c.job === 'toss') {
              // the pan out over the flame and a flick of the wrist up
              var jerk = Math.pow(Math.max(0, Math.sin(s * 3.2)), 3);
              o.aimR = [-0.75, 1.5 + jerk * 0.35, 1.7]; o.hold = 'pan'; o.tip = -jerk * 0.3;
              var fr = person(pen, f, o);
              if (fr) {
                for (var k = 0; k < 4; k++) {
                  var hop = Math.max(0, Math.sin(s * 3.2 - 0.4 - k * 0.15)) * (0.9 + k * 0.2);
                  pen.part(fr.hand.r, 'box', [(k - 1.5) * 0.25, 0.25 + hop, 1.4 + (k % 2) * 0.2], [0.24, 0.24, 0.24],
                           ['#e8a838', '#5a8a2a', '#c84a2a', '#f0d070'][k], { rx: s * 4 + k });
                }
              }
            } else if (c.job === 'stir') {
              // the spoon going round the pot
              o.aimR = [-0.55 + Math.cos(s * 4) * 0.22, 1.55, 1.75 + Math.sin(s * 4) * 0.22]; o.hold = 'spoon';
              person(pen, f, o);
            } else if (c.job === 'taste') {
              // a spoonful up to the mouth now and then, a thoughtful nod
              var up = smooth((Math.sin(s * 0.9) - 0.45) * 4);
              o.aimR = [-0.55 + up * 0.32, 1.5 + up * 1.05, 1.75 - up * 0.8]; o.hold = 'taster';
              o.nod = 0.22 - up * 0.3 + (up > 0.9 ? Math.sin(t * 6) * 0.06 : 0);
              person(pen, f, o);
            } else {
              // a crêpe flipped high off the pan and caught
              var flip = (s * 0.5) % 3, air = flip < 0.8 ? Math.sin(flip / 0.8 * Math.PI) * 2.2 : 0;
              o.aimR = [-0.7, 1.45 + (flip < 0.15 ? 0.3 : 0), 1.7]; o.hold = 'crepe';
              var fc = person(pen, f, o);
              if (fc) pen.part(fc.hand.r, 'cyl', [0, 0.12 + air, 1.5], [1.3, 0.06, 1.3], '#f0c070',
                               { rx: flip < 0.8 ? flip / 0.8 * TAU : 0 });
            }
          }
          // the commis at the island, chopping
          if (spec.island_p) {
            var ip = spec.island_p, g = frame([ip[0], ip[1], ip[2] + 0.6], 0, 1);
            var co = M.merge(M.idle(t, 9), cookKit('#a01e2e'), { t: t });
            if (!still && cheer <= 0) {
              var chop = Math.abs(Math.sin(t * 9 * hurry));
              co.aimR = [-0.45, 1.3 + chop * 0.45, 1.85]; co.hold = 'knife'; co.tip = 0.5 - chop * 0.4;
              co.aimL = [0.45, 1.22, 1.85]; co.nod = 0.4; co.lean = 0.1;
            } else if (cheer > 0) co = M.merge(co, M.cheer(t, 9));
            person(pen, g, co);
          }
          // the head chef walking the pass: plates up, calls them, rings the bell
          if (spec.pass_p) {
            var pp = spec.pass_p;
            var ho = { hat: 'toque', kit: ['apron', { k: 'neckerchief', c: '#1a3a8a' }], t: t };
            var hf;
            if (still) {
              hf = frame(pp, Math.PI, 1);
              ho = M.merge(M.idle(t, 5), ho, { la: 0.02, ra: -0.02, nod: -0.05 });
            } else {
              var at = PP.tour([{ p: [pp[0] - 8, pp[1], pp[2]], face: 0, dwell: 3.4 },
                                { p: [pp[0], pp[1], pp[2]], face: 0, dwell: 4.2 },
                                { p: [pp[0] + 8, pp[1], pp[2]], face: 0, dwell: 3.4 }], t, 2.4);
              hf = frame(at.p, at.yaw, 1);
              if (at.moving) ho = M.merge(PP.stride(at.s), ho);
              else {
                ho = M.merge(M.idle(t, 5), at.turning ? M.walk(at.wait * 9, 0.14) : null, ho);
                var call = at.wait > 0.9 && at.wait < 2.0;
                if (call) {
                  // calling the order: a hand up, the head back
                  ho.la = -2.55 + Math.sin(t * 7) * 0.12; ho.lx = 0.25; ho.nod = -0.2; ho.turn = 0.35;
                } else if (at.left > 0.6 && at.wait > 0.5) {
                  // plating: both hands at the bench
                  ho.aimL = [0.45, 1.25 + Math.sin(t * 3) * 0.05, 1.9]; ho.aimR = [-0.45, 1.25 - Math.sin(t * 3) * 0.05, 1.9];
                  ho.nod = 0.35; ho.lean = 0.08;
                }
              }
            }
            if (cheer > 0 && !still) ho = M.merge(ho, M.cheer(t, 5));
            person(pen, hf, ho);
            var cyc = Math.floor(t / 9);
            if (!still && cyc !== rang && (t % 9) < 0.3) {
              rang = cyc;
              sound(ctx, 'pp_chef_bell', [pp[0], pp[1] + 3, pp[2] + 3], 0.5);
            }
          }
        }
      };
    });

    // ------------------------------------------------ flambes on the range
    Rigs.register('chef_flambe', function (spec, ctx) {
      var spots = spec.spots_xz || [[spec.p[0], spec.p[2]]], last = [];
      return {
        radius: 40,
        draw: function (pen, t) {
          for (var i = 0; i < spots.length; i++) {
            var x = spots[i][0], z = spots[i][1], y = spec.p[1];
            var f = frame([x, y, z], 0, 1);
            pen.part(f, 'cyl', [0, 0.25, 0], [2.0, 0.5, 2.0], '#3a3a40', { m: 'metal' });
            pen.part(f, 'cyl', [0, 0.52, 0], [1.7, 0.06, 1.7], '#7a4a2a');
            pen.part(f, 'box', [0, 0.4, 1.7], [0.26, 0.2, 1.6], '#2a2a2e');
            var period = 11, off = i * 5.3;
            var k = (t + off) % period, n = Math.floor((t + off) / period);
            if (k < 1.6) {
              if (last[i] !== n) { last[i] = n; sound(ctx, 'pp_chef_flambe', [x, y + 2, z], 0.7); }
              var h = Math.sin(k / 1.6 * Math.PI) * 4.2;
              var g = frame([x, y + 0.5, z], 0, 1);
              var wob = 1 + 0.15 * Math.sin(t * 25 + i);
              pen.part(g, 'cone', [0, h * 0.5, 0], [2.2 * wob, h, 2.2 * wob], '#ff6a1a', { m: 'neon', a: 0.85 });
              pen.part(g, 'cone', [0.1, h * 0.4, 0], [1.5, h * 0.8, 1.5], '#ffb43a', { m: 'neon', a: 0.9 });
              pen.part(g, 'cone', [0, h * 0.25, 0], [0.8, h * 0.5, 0.8], '#fff2a8', { m: 'neon' });
            } else {
              // the gas under the pan, a ring of blue
              pen.part(f, 'cyl', [0, 0.02, 0], [1.6, 0.06, 1.6], '#4a7aff', { m: 'neon', a: 0.7 });
            }
          }
        }
      };
    });

    // ------------------------------------------------ the little chef
    Rigs.register('chef_rat', function (spec, ctx) {
      var hole = spec.p, crumb = spec.crumb_p || [hole[0] + 3, hole[1], hole[2] + 6];
      var state = 'in', since = 0, pos = hole.slice(), yaw = 0, scared = 0, squeaked = false;
      return {
        radius: 30,
        update: function (dt, t) {
          var n = nearest(ctx, pos, 8, 4);
          since += dt;
          if (n && state !== 'in' && state !== 'flee') { state = 'flee'; since = 0; squeaked = false; }
          if (n) scared = 5;
          else scared = Math.max(0, scared - dt);
          var target = null, speed = 6;
          if (state === 'in') { if (scared <= 0 && since > 4) { state = 'peek'; since = 0; } }
          else if (state === 'peek') { if (since > 2) { state = 'out'; since = 0; } }
          else if (state === 'out') { target = crumb; if (Math.hypot(crumb[0] - pos[0], crumb[2] - pos[2]) < 0.3) { state = 'cook'; since = 0; } }
          else if (state === 'cook') { if (since > 8) { state = 'home'; since = 0; } }
          else if (state === 'home') { target = hole; if (Math.hypot(hole[0] - pos[0], hole[2] - pos[2]) < 0.3) { state = 'in'; since = 0; } }
          else if (state === 'flee') {
            target = hole; speed = 14;
            if (!squeaked) { squeaked = true; sound(ctx, 'pp_chef_squeak', pos, 0.8); }
            if (Math.hypot(hole[0] - pos[0], hole[2] - pos[2]) < 0.3) { state = 'in'; since = 0; }
          }
          if (target) {
            var dx = target[0] - pos[0], dz = target[2] - pos[2], d = Math.hypot(dx, dz);
            if (d > 0.01) {
              var step = Math.min(d, speed * dt);
              pos[0] += dx / d * step; pos[2] += dz / d * step;
              yaw = approachAngle(yaw, Math.atan2(dx, dz), 12, dt);
            }
          }
        },
        draw: function (pen, t) {
          // the mouse hole in the skirting: a dark arch, a tiny sign
          var hf = frame([hole[0], hole[1], hole[2] + 0.03], 0, 1);
          pen.part(hf, 'cyl', [0, 0, 0], [1.3, 0.04, 1.3], '#120c0a', { rx: Math.PI / 2 });
          pen.part(hf, 'box', [1.3, 1.2, 0.02], [0.9, 0.5, 0.04], '#c8a070');
          pen.part(hf, 'box', [1.3, 0.75, 0.02], [0.08, 0.5, 0.04], '#8a6a44');
          if (!pen.near) return;
          var show = state !== 'in';
          if (!show) {
            // two eyes glinting in the dark
            if (Math.sin(t * 0.7) > -0.2) {
              pen.part(hf, 'sph', [-0.12, 0.28, 0.04], [0.08, 0.08, 0.04], '#ffe08a', { m: 'neon' });
              pen.part(hf, 'sph', [0.12, 0.28, 0.04], [0.08, 0.08, 0.04], '#ffe08a', { m: 'neon' });
            }
            return;
          }
          var at = state === 'peek' ? [hole[0], hole[1], hole[2] + 0.2 + Math.sin(t * 3) * 0.1] : pos;
          var f = frame(at, state === 'peek' ? 0 : yaw, 1);
          var run = (state === 'out' || state === 'home' || state === 'flee');
          var bob = run ? Math.abs(Math.sin(t * 22)) * 0.12 : 0;
          var grey = '#8a8088';
          pen.part(f, 'sph', [0, 0.32 + bob, 0], [0.62, 0.5, 0.9], grey);
          var head = child(f, [0, 0.42 + bob, 0.5], state === 'cook' ? 0.3 + Math.sin(t * 6) * 0.15 : 0, 0, 0);
          pen.part(head, 'sph', [0, 0, 0.12], [0.44, 0.4, 0.5], grey);
          pen.part(head, 'sph', [0, -0.02, 0.4], [0.1, 0.1, 0.1], '#e88a9a');
          pen.part(head, 'cyl', [-0.18, 0.22, 0], [0.26, 0.04, 0.26], '#d8a0a8', { rx: Math.PI / 2 });
          pen.part(head, 'cyl', [0.18, 0.22, 0], [0.26, 0.04, 0.26], '#d8a0a8', { rx: Math.PI / 2 });
          pen.part(head, 'sph', [-0.1, 0.06, 0.32], [0.07, 0.07, 0.04], '#1a1a1a');
          pen.part(head, 'sph', [0.1, 0.06, 0.32], [0.07, 0.07, 0.04], '#1a1a1a');
          // his toque
          pen.part(head, 'cyl', [0, 0.32, 0], [0.26, 0.24, 0.26], '#ffffff');
          pen.part(head, 'sph', [0, 0.48, 0], [0.34, 0.18, 0.34], '#ffffff');
          // the tail, in three wiggling pieces
          var tail = child(f, [0, 0.25 + bob, -0.42], 0.2, Math.sin(t * 8) * 0.4, 0);
          for (var k = 0; k < 3; k++) {
            pen.part(tail, 'box', [0, 0, -0.25], [0.06, 0.06, 0.5], '#d8a0a8');
            tail = child(tail, [0, 0, -0.5], -0.25, Math.sin(t * 8 + k) * 0.4, 0);
          }
          if (state === 'cook') {
            // a thimble of a pot on a match-stick fire, and a stirring spoon
            var pf = frame([crumb[0] + Math.sin(yaw) * 0.6, crumb[1], crumb[2] + Math.cos(yaw) * 0.6], 0, 1);
            pen.part(pf, 'cyl', [0, 0.22, 0], [0.44, 0.36, 0.44], '#b8662a', { m: 'metal' });
            pen.part(pf, 'box', [Math.sin(t * 5) * 0.1, 0.5, Math.cos(t * 5) * 0.1], [0.03, 0.5, 0.03], '#c8a070');
            if (PP.puff) PP.puff(pen, [pf.p[0], pf.p[1] + 0.5 + (t % 1) * 0.8, pf.p[2]], t % 1, 0.4, '#f0f0f0', 0.4);
          }
        }
      };
    });

    // ------------------------------------------------ the waiters
    /* Round the dining room, a tray up on the fingertips (one with a
       cloche, one with champagne), a pause at every table; quicker while
       the twist is on (their round's clock runs faster then, rather than
       the whole round jumping ahead). */
    Rigs.register('chef_waiters', function (spec, ctx) {
      var pts = spec.route_path || [spec.p, spec.p];
      var stops = pts.map(function (q) { return { p: q, face: null, dwell: 1.6 }; });
      var crew = [{ ph: 0, load: 'cloche' }, { ph: 23, load: 'glasses' }];
      var clock = null;
      return {
        radius: 60,
        update: function (dt, t) {
          var phase = twistNow(ctx);
          clock = clock === null ? t : clock + dt * (phase === 'on' ? 6.5 / 4.2 : 1);
        },
        draw: function (pen, t) {
          var M = MQ();
          if (!M) return;
          var now = clock === null ? t : clock;
          for (var i = 0; i < crew.length; i++) {
            var w = crew[i];
            var at = PP.tour(stops, now + w.ph, 4.2, true);
            var o = at.moving ? PP.stride(at.s) : M.merge(M.idle(t, i * 5), at.turning ? M.walk(at.wait * 9, 0.14) : null);
            o = M.merge(o, WAITER, { t: t, hold: w.load, aimR: [-1.2, 3.72, 0.6], tip: 0 });
            if (!at.moving) o.turn = Math.sin(t * 0.7 + i) * 0.35;
            person(pen, frame(at.p, at.yaw, 1), o);
          }
        }
      };
    });

    // ------------------------------------------------ the diners
    var GUESTS = [
      { wear: ['bowtie'] },
      { wear: ['pearls'] },
      { kit: [{ k: 'tie', c: '#2a3a6a' }] },
      { wear: ['pearls'], kit: [{ k: 'scarf', c: '#c8a050' }] },
      { wear: ['specs'], kit: [{ k: 'tie', c: '#5a3a5a' }], paper: true },
      { wear: [{ k: 'pearls', c: '#f8e8f0' }], hat: 'tiara', hatColour: '#d8d8e0' },
      { wear: ['bowtie', 'specs'] },
      { kit: [{ k: 'scarf', c: '#6a2a4a' }] }];
    /* Seated at the round tables, a chair each (drawn here): eating,
       toasting the table every so often, one behind his paper; they jump
       at a popper going off nearby and look at it, and applaud a find. */
    Rigs.register('chef_diners', function (spec, ctx) {
      var seats = spec.seats_xz || [];
      var jump = 0, toward = null, clap = 0, clinked = -1;
      var SEAT = 1.55;
      return {
        radius: 50,
        event: function (kind, msg) {
          if (kind === 'pp_shot' && msg && msg.b) {
            var d = Math.hypot(msg.b[0] - spec.p[0], msg.b[2] - spec.p[2]);
            if (d < 40) { jump = 1.4; toward = msg.b; }
          }
          if (kind === 'pp_found') clap = 3;
        },
        update: function (dt) { jump = Math.max(0, jump - dt); clap = Math.max(0, clap - dt); },
        draw: function (pen, t) {
          var M = MQ();
          var toast = (t % 24) < 2.2, tc = Math.floor(t / 24);
          if (toast && tc !== clinked && (t % 24) > 1.0) { clinked = tc; sound(ctx, 'pp_chef_clink', spec.p, 0.5); }
          for (var i = 0; i < seats.length; i++) {
            var s = seats[i], who = GUESTS[i % GUESTS.length];
            var p = [s[0], spec.p[1], s[1]];
            var yaw = s[2] || 0;
            var hop = jump > 0 ? Math.max(0, Math.sin((1.4 - jump) * 9)) * 0.7 * (jump / 1.4) : 0;
            var f = frame([p[0], p[1] + hop, p[2]], yaw, 1);
            // the chair under them
            pen.part(f, 'box', [0, 1.45, -0.1], [2.0, 0.2, 2.0], '#3a2a1a');
            pen.part(f, 'box', [0, 2.8, -1.05], [2.0, 2.6, 0.2], '#3a2a1a');
            [[-0.85, 0.75], [0.85, 0.75], [-0.85, -0.95], [0.85, -0.95]].forEach(function (l) {
              pen.part(f, 'box', [l[0], 0.7, l[1]], [0.2, 1.4, 0.2], '#2a1a10');
            });
            if (!M) continue;
            var seed = i * 2.3;
            var o = M.merge(M.idle(t, seed), who, PP.seated(SEAT), { t: t, seed: seed });
            o.ll = 0; o.rl = 0;
            if (jump > 0 && toward) {
              o.turn = lookAt(p, yaw, toward, 1.1); o.twist = o.turn * 0.3;
            } else {
              o.turn = toast ? 0 : Math.sin(t * 0.5 + i) * 0.25;
            }
            if (clap > 0) {
              o = M.merge(o, M.clap(t, seed));
            } else if (toast) {
              // glasses up to the middle of the table
              o.hold = 'wine'; o.holdColour = i % 2 ? '#8a1a2a' : '#f0d070';
              o.aimR = [-0.55, 2.3, 1.75]; o.tip = -0.1; o.nod = -0.08;
              o.aimL = [0.9, 0.95, 1.4];
            } else if (who.paper) {
              // behind his paper, held open in both hands
              o.aimR = [-0.62, 1.5, 1.6]; o.aimL = [0.62, 1.5, 1.6]; o.nod = 0.35;
            } else {
              // a forkful up to the mouth now and then, the glass by the plate
              var bite = smooth((Math.sin(t * 1.4 + i * 2.3) - 0.55) * 5);
              o.hold = 'wine'; o.holdColour = i % 2 ? '#8a1a2a' : '#f0d070';
              o.aimR = [-0.75, 1.08, 1.75];
              o.holdL = 'fork';
              o.aimL = [0.75 - bite * 0.5, 1.1 + bite * 1.4, 1.75 - bite * 0.85]; o.nod = 0.15 - bite * 0.1;
            }
            var fr = person(pen, child(f, [0, 0, -0.2], 0, 0, 0), o);
            if (fr && who.paper && clap <= 0 && !toast) {
              // the paper spread between the hands
              var mid = Rigs.point(fr.hand.r, [0.62, 0.42, 0.18]);
              var pf = frame(mid, yaw, 1);
              pen.part(pf, 'box', [0, 0, 0], [2.2, 1.6, 0.05], '#ece8dc', { rx: -0.2 });
              pen.part(pf, 'box', [0, 0.5, 0.04], [1.9, 0.26, 0.02], '#2a2a2a', { rx: -0.2 });
            }
          }
        }
      };
    });

    // ------------------------------------------------ the barman
    /* Behind the bar: shaking a cocktail high by the shoulder, pouring it
       into the glass on the counter, then polishing a glass while he looks
       round the room. */
    Rigs.register('chef_barman', function (spec, ctx) {
      return {
        radius: 40,
        draw: function (pen, t) {
          // (to one side of the magnum on the counter, so he can be seen)
          var k = t % 15, f = child(frame(spec.p, spec.yaw || 0, 1), [-2.2, 0, 0], 0, 0, 0);
          var M = MQ();
          if (M) {
            var o = M.merge(M.idle(t, 3), { t: t, wear: ['bowtie', { k: 'waistapron', c: CLARET }] });
            if (k < 5) {
              var sh = Math.sin(t * 22) * 0.22;
              o.aimR = [-0.95, 2.75 + sh, 0.85]; o.hold = 'shaker';
              o.aimL = [-0.35, 3.0 + sh, 0.95]; o.nod = -0.05;
            } else if (k < 8) {
              o.aimR = [-0.55, 2.55, 1.9]; o.hold = function (pn, h) {
                var pour = child(h, [0, 0, 0.2], 0, 0, 1.2);
                pn.part(pour, 'cyl', [0, 0.3, 0], [0.6, 1.2, 0.6], '#d8dce2', { m: 'metal' });
                pn.part(pour, 'cone', [0, 1.1, 0], [0.5, 0.45, 0.5], '#d8dce2', { m: 'metal' });
                var lip = Rigs.point(pour, [0, 1.3, 0]);
                pn.rod(lip, [lip[0], spec.p[1] + 4.6, lip[2]], 0.1, '#f0a83a', { m: 'glass', a: 0.8 });
              };
              o.aimL = [0.6, 1.4, 1.6]; o.nod = 0.3;
            } else {
              // (held up over the counter, which is chest-high on him)
              var rub = Math.sin(t * 5);
              o.aimR = PP.handAt(-1, -0.35, 2.45); o.hold = function (pn, h) {
                pn.part(h, 'cyl', [0, 0.25, 0.2], [0.5, 0.7, 0.5], '#e8f4ff', { m: 'glass', a: 0.6 });
              };
              o.aimL = PP.handAt(1, 0.12 + rub * 0.08, 2.6 + Math.cos(t * 5) * 0.08); o.holdL = 'rag';
              o.nod = 0.15;
              if (k > 8 && k < 10) o.turn = 0.6;
            }
            person(pen, child(f, [0, 0, 0.5], 0, 0, 0), o);
          }
          // the cocktail glass on the counter in front of him
          var g = child(f, [-0.6, 3.75, 2.4], 0, 0, 0);
          pen.part(g, 'cyl', [0, 0.25, 0], [0.08, 0.5, 0.08], '#e8f4ff', { m: 'glass', a: 0.6 });
          pen.part(g, 'cone', [0, 0.8, 0], [0.7, 0.55, 0.7], '#e8f4ff', { m: 'glass', a: 0.45, rx: Math.PI });
          if (k > 6) pen.part(g, 'cone', [0, 0.75, 0], [0.5, 0.35, 0.5], '#f0a83a', { m: 'glass', a: 0.9, rx: Math.PI });
          pen.part(g, 'sph', [0.18, 1.1, 0], [0.16, 0.16, 0.16], '#c8342a');
        }
      };
    });

    // ------------------------------------------------ the chandeliers
    Rigs.register('chef_chandelier', function (spec, ctx) {
      var kick = 0;
      return {
        radius: 40,
        event: function (kind, msg) {
          if (kind === 'pp_shot' || kind === 'pp_creak' || kind === 'pp_found' || kind === 'pp_insp_room') kick = 1.0;
        },
        update: function (dt) { kick = Math.max(0, kick - dt * 0.4); },
        draw: function (pen, t) {
          var p = spec.p;
          var sway = 0.03 * Math.sin(t * 1.1) + kick * 0.2 * Math.sin(t * 7);
          var f = frame(p, t * 0.05, 1);
          for (var i = 0; i < 16; i++) {
            var a = i / 16 * TAU, r = i % 2 ? 2.25 : 1.5;
            var hang = child(f, [Math.cos(a) * r, -0.25, Math.sin(a) * r], sway * Math.cos(a + 1), 0, sway * Math.sin(a));
            var len = i % 2 ? 0.9 : 1.4;
            pen.part(hang, 'box', [0, -len / 2, 0], [0.04, len, 0.04], '#f4f0e8', { m: 'glass', a: 0.7 });
            pen.part(hang, 'box', [0, -len - 0.2, 0], [0.28, 0.4, 0.28], '#f8fbff', { m: 'glass', a: 0.75, ry: 0.785, rx: 0.3 });
          }
          for (var c = 0; c < 8; c++) {
            var b = c / 8 * TAU + 0.2;
            var cp = [Math.cos(b) * 2.1, 0.25, Math.sin(b) * 2.1];
            pen.part(f, 'cyl', cp, [0.22, 0.5, 0.22], '#f4ecd8');
            var k = 1 + 0.25 * Math.sin(t * 13 + c * 2.2) + kick * 0.6 * Math.sin(t * 30 + c);
            pen.part(f, 'cone', [cp[0], 0.62 + 0.1 * k, cp[2]], [0.16, 0.28 * k, 0.16], '#ffd27a', { m: 'neon' });
          }
        }
      };
    });

    // ------------------------------------------------ the pianist
    /* At the grand piano in the salon, on his bench (drawn here): both
       hands moving along the keys, swaying with the tune. */
    Rigs.register('chef_pianist', function (spec, ctx) {
      var played = -1;
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 1.3, -0.1], [2.6, 0.3, 1.6], '#1a1a1a');
          [[-1.1, 0.5], [1.1, 0.5], [-1.1, -0.7], [1.1, -0.7]].forEach(function (l) { pen.part(f, 'box', [l[0], 0.6, l[1]], [0.2, 1.2, 0.2], '#1a1a1a'); });
          var M = MQ();
          if (M) {
            var run = Math.sin(t * 0.9) * 0.35;
            person(pen, child(f, [0, 0, -0.25], 0, 0, 0), M.merge(PP.seated(1.45), {
              t: t, wear: ['bowtie', 'specs'],
              aimL: [0.55 + run + Math.sin(t * 7) * 0.12, 1.38 + Math.abs(Math.sin(t * 9)) * 0.08, 1.75],
              aimR: [-0.55 + run + Math.sin(t * 7 + 2) * 0.12, 1.38 + Math.abs(Math.sin(t * 8 + 1)) * 0.08, 1.75],
              nod: 0.22 + Math.sin(t * 2.1) * 0.1, tilt: Math.sin(t * 0.6) * 0.12, sway: Math.sin(t * 1.05) * 0.05,
              lean: 0.08 }));
          }
          var cyc = Math.floor(t / 8);
          if (cyc !== played && (t % 8) < 0.3) { played = cyc; sound(ctx, 'pp_chef_piano', spec.p, 0.45); }
          if (pen.near) {
            for (var n = 0; n < 2; n++) {
              var k = (t * 0.4 + n * 0.5) % 1;
              note(pen, [spec.p[0] + Math.sin(t + n) * 1.5, spec.p[1] + 6 + k * 4, spec.p[2] + 1.5], 0.8, '#ffe08a', 1 - k);
            }
          }
        }
      };
    });

    // ------------------------------------------------ the bees
    Rigs.register('chef_bees', function (spec, ctx) {
      var n = spec.n || 14, chase = null;
      return {
        radius: 30,
        update: function () { var q = nearest(ctx, spec.p, 9, 8); chase = q ? q.p : null; },
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var follow = chase && i % 2 === 0;
            var c = follow ? [chase[0], chase[1] + 5.2, chase[2]] : spec.p;
            var r = follow ? 1.4 : 2.0 + hash(i) * 2.2;
            var a = t * (2.0 + hash(i * 3) * 2.5) + i;
            var p = [c[0] + Math.cos(a) * r + (follow ? 0 : Math.sin(i) * 3.0), c[1] + Math.sin(t * 3 + i) * 0.8 + hash(i * 5) * 1.2,
                     c[2] + Math.sin(a * 1.3) * r];
            var f = frame(p, -a, 1);
            pen.part(f, 'sph', [0, 0, 0], [0.32, 0.26, 0.42], '#f2c230');
            pen.part(f, 'box', [0, 0, -0.04], [0.34, 0.28, 0.1], '#1a1a1a');
            var w = Math.sin(t * 60 + i) * 0.6;
            pen.part(child(f, [0, 0.12, 0], 0, 0, w), 'box', [0.22, 0, 0], [0.36, 0.02, 0.24], '#e8f4ff', { m: 'glass', a: 0.5 });
            pen.part(child(f, [0, 0.12, 0], 0, 0, -w), 'box', [-0.22, 0, 0], [0.36, 0.02, 0.24], '#e8f4ff', { m: 'glass', a: 0.5 });
          }
        }
      };
    });

    // ------------------------------------------------ the roof cat
    Rigs.register('chef_cat', function (spec, ctx) {
      var pts = spec.route_path || [spec.p, spec.p], clock = hash(spec.p[0]) * 40, watching = null, at = null;
      return {
        radius: 40,
        update: function (dt) {
          var here = at ? at.p : spec.p;
          watching = nearest(ctx, here, 9, 6);
          if (!watching) clock += dt;
          at = patrol(pts, clock, 2.6, 4.0);
        },
        draw: function (pen, t) {
          if (!at) at = patrol(pts, clock, 2.6, 4.0);
          var p = at.p, sitting = !at.moving || !!watching;
          var yaw = watching ? Math.atan2(watching.p[0] - p[0], watching.p[2] - p[2]) : at.yaw;
          var f = frame(p, yaw, 1);
          var black = '#1e1c22', step = sitting ? 0 : t * 9;
          if (sitting) {
            pen.part(f, 'sph', [0, 0.75, -0.2], [0.9, 1.3, 1.2], black);
            pen.part(f, 'box', [-0.22, 0.35, 0.35], [0.2, 0.7, 0.2], black);
            pen.part(f, 'box', [0.22, 0.35, 0.35], [0.2, 0.7, 0.2], black);
          } else {
            pen.part(f, 'sph', [0, 0.9, 0], [0.8, 0.75, 1.7], black);
            for (var l = 0; l < 4; l++) {
              var lx = l % 2 ? 0.25 : -0.25, lz = l < 2 ? 0.55 : -0.55;
              pen.part(child(f, [lx, 0.8, lz], Math.sin(step + l * 1.6) * 0.5, 0, 0), 'box', [0, -0.4, 0], [0.2, 0.8, 0.2], black);
            }
          }
          var hy = sitting ? 1.55 : 1.25, hz = sitting ? 0.25 : 0.9;
          var lick = !watching && !at.moving && (at.wait || 0) > 1.5 && (at.wait || 0) < 3;
          var head = child(f, [0, hy, hz], lick ? 0.6 : 0, watching ? Math.sin(t * 0.8) * 0.2 : 0, 0);
          pen.part(head, 'sph', [0, 0, 0], [0.62, 0.55, 0.55], black);
          pen.part(head, 'cone', [-0.18, 0.32, 0], [0.2, 0.3, 0.14], black);
          pen.part(head, 'cone', [0.18, 0.32, 0], [0.2, 0.3, 0.14], black);
          pen.part(head, 'sph', [-0.12, 0.05, 0.25], [0.1, 0.12, 0.06], '#8aff6a', { m: 'neon' });
          pen.part(head, 'sph', [0.12, 0.05, 0.25], [0.1, 0.12, 0.06], '#8aff6a', { m: 'neon' });
          var tail = child(f, [0, sitting ? 0.3 : 1.0, sitting ? -0.75 : -0.85], sitting ? -1.2 : -0.6, Math.sin(t * 2.2) * 0.6, 0);
          for (var k = 0; k < 4; k++) {
            pen.part(tail, 'box', [0, 0, -0.22], [0.14, 0.14, 0.44], black);
            tail = child(tail, [0, 0, -0.44], -0.25, Math.sin(t * 2.2 + k * 0.6) * 0.25, 0);
          }
        }
      };
    });

    // ------------------------------------------------ the washing line
    Rigs.register('chef_washing', function (spec) {
      var w = spec.w || 24, items = [];
      for (var i = 0; i < 7; i++) items.push({ u: (i + 0.8) / 7.6, k: i % 3, ph: hash(i) * 6 });
      return {
        radius: 40,
        draw: function (pen, t) {
          var p = spec.p, y = p[1] + 7.0;
          var a = [p[0] - w / 2, y, p[2]], b = [p[0] + w / 2, y, p[2]];
          pen.part(frame([a[0], p[1], a[2]], 0, 1), 'box', [0, 3.6, 0], [0.3, 7.2, 0.3], '#8a8f96', { m: 'metal' });
          pen.part(frame([b[0], p[1], b[2]], 0, 1), 'box', [0, 3.6, 0], [0.3, 7.2, 0.3], '#8a8f96', { m: 'metal' });
          var prev = a;
          for (var s = 1; s <= 10; s++) {
            var u = s / 10, sag = Math.sin(u * Math.PI) * 0.9;
            var q = [a[0] + (b[0] - a[0]) * u, y - sag, p[2]];
            pen.rod(prev, q, 0.06, '#e8e8e8');
            prev = q;
          }
          for (var j = 0; j < items.length; j++) {
            var it = items[j], x = a[0] + (b[0] - a[0]) * it.u, sg = Math.sin(it.u * Math.PI) * 0.9;
            var swing = 0.25 * Math.sin(t * 2.1 + it.ph) + 0.12 * Math.sin(t * 5.3 + it.ph);
            var f = child(frame([x, y - sg, p[2]], 0, 1), [0, 0, 0], swing, 0, 0);
            pen.part(f, 'box', [0, -0.08, 0], [0.12, 0.3, 0.12], '#c8a070');
            if (it.k === 0) {
              // a chef's jacket, double-breasted
              pen.part(f, 'box', [0, -1.4, 0], [2.4, 2.6, 0.1], '#f8f8f4');
              pen.part(f, 'box', [-1.6, -1.0, 0], [0.9, 1.8, 0.1], '#f8f8f4');
              pen.part(f, 'box', [1.6, -1.0, 0], [0.9, 1.8, 0.1], '#f8f8f4');
              for (var bt = 0; bt < 3; bt++) pen.part(f, 'box', [0.4, -0.6 - bt * 0.6, 0.06], [0.14, 0.14, 0.04], '#c8c8c8');
            } else if (it.k === 1) {
              pen.part(f, 'box', [0, -1.6, 0], [2.0, 3.0, 0.08], '#f0ece4');
              pen.part(f, 'box', [0, -0.2, 0.05], [0.6, 0.2, 0.04], '#c8c0b0');
            } else {
              pen.part(f, 'box', [0, -1.1, 0], [1.6, 2.0, 0.08], '#f4f0e8');
              for (var st = 0; st < 3; st++) pen.part(f, 'box', [0, -0.5 - st * 0.6, 0.05], [1.62, 0.2, 0.02], '#b8342a');
            }
          }
        }
      };
    });

    // ------------------------------------------------ the baker
    /* From the counter to the oven and back: shaping loaves on the
       counter, the long peel carried to the oven and the bread slid in, out
       again golden, and a loaf handed over the counter to the customer
       waiting there with her basket and her little dog. */
    function peel(loaded, push) {
      return function (pn, h) {
        var g = child(h, [0.3, 0.05, 0], 0, 0, 0);
        pn.part(g, 'box', [0, 0, 1.4 + push], [0.2, 0.2, 4.4], '#a07a52');
        pn.part(g, 'box', [0, 0, 4.0 + push], [1.4, 0.08, 1.4], '#c8a070');
        if (loaded) pn.part(g, 'capsule', [0, 0.25, 4.0 + push], [0.5, 1.2, 0.5], '#c8862a', { rx: Math.PI / 2 });
      };
    }
    Rigs.register('chef_baker', function (spec, ctx) {
      var counter = spec.p, oven = spec.oven_p || [spec.p[0] + 12, spec.p[1], spec.p[2] - 8];
      var stops = [{ p: counter, face: 0, dwell: 7.5 }, { p: oven, face: Math.PI / 2, dwell: 5.5 }];
      return {
        radius: 40,
        draw: function (pen, t) {
          var M = MQ(), k = t % 26;
          var at = PP.tour(stops, t, 3.6, true);
          var atOven = !at.moving && at.at === stops[1], atCounter = !at.moving && at.at === stops[0];
          // the bread is in the oven from the push until it comes out
          var baking = atOven && at.wait > 1.4 && at.wait < 4.1;
          if (M) {
            var o = M.merge(at.moving ? PP.stride(at.s) : M.idle(t, 4), at.turning ? M.walk(at.wait * 9, 0.14) : null,
                            { t: t, hat: 'chef', kit: [{ k: 'apron', c: '#3a5a8a' }, { k: 'neckerchief', c: '#f4f0e8' }] });
            if (atCounter && at.left > 2.2) {
              // shaping dough: both hands pressing on the counter in turn
              var kn = Math.sin(t * 6);
              o.aimL = [0.42, 1.25 + Math.max(0, kn) * 0.18, 1.9]; o.aimR = [-0.42, 1.25 + Math.max(0, -kn) * 0.18, 1.9];
              o.nod = 0.4; o.lean = 0.12;
            } else if (atCounter) {
              // a baguette held out over the counter to the customer
              o.aimR = [-0.6, 2.0, 1.85]; o.hold = 'baguette'; o.aimL = [0.9, 1.1, 1.4]; o.turn = -0.2;
            } else {
              // the peel in both hands: in at the oven, carried flat between
              var push = atOven && at.wait > 0.7 && at.wait < 1.8 ? smooth((at.wait - 0.7) / 0.5) * (1 - smooth((at.wait - 1.4) / 0.4)) * 1.6
                : (atOven && at.wait > 3.6 && at.wait < 4.6 ? Math.sin((at.wait - 3.6) / 1.0 * Math.PI) * 1.6 : 0);
              o.aimR = PP.handAt(-1, -0.42, 1.25); o.aimL = PP.handAt(1, 0.08, 1.45);
              o.hold = peel(!baking, push);
              o.nod = 0.1;
            }
            person(pen, frame(at.p, at.yaw, 1), o);
          }
          if (k < 7 && atCounter && PP.puff && (t % 2) < 1) PP.puff(pen, [counter[0], counter[1] + 3.6 + (t % 1), counter[2] + 1.8], t % 1, 0.8, '#ffffff', 0.4);
          // the oven's mouth, glowing harder while the bread is in
          var glow = 0.5 + 0.3 * Math.sin(t * 3) + (baking ? 0.4 : 0);
          var of = frame([oven[0] + 2.85, oven[1] + 2.4, oven[2]], 0, 1);
          pen.part(of, 'box', [0, 0, 0], [0.1, 1.6, 2.6], '#ff8a3a', { m: 'neon', a: Math.min(1, glow) });
          // a customer waiting with her little dog
          var cp = [counter[0] - 2.0, counter[1], counter[2] + 7.6];
          var cf = frame(cp, Math.PI, 1);
          if (M) {
            var co = M.merge(M.idle(t, 8), { t: t, hat: 'beret', hatColour: '#5a7a4a', kit: [{ k: 'scarf', c: '#c8a050' }],
                                            holdL: 'basket', aimL: [1.5, 0.55, 0.45] });
            // she watches the baker come and go, and the dog at her feet
            co.turn = clamp(lookAt(cp, Math.PI, at.p, 1.0) * 0.8, -1, 1);
            if (Math.sin(t * 0.4) > 0.75) { co.turn = -0.6; co.nod = 0.4; }
            person(pen, cf, co);
          }
          var dog = frame([counter[0] - 0.4, counter[1], counter[2] + 8.6], Math.PI + Math.sin(t * 0.7) * 0.6, 1);
          pen.part(dog, 'sph', [0, 0.9, 0], [0.9, 0.8, 1.4], '#f4f0f0');
          pen.part(dog, 'sph', [0, 1.4, 0.7], [0.7, 0.7, 0.7], '#f4f0f0');
          pen.part(dog, 'sph', [0, 1.95, 0.6], [0.5, 0.4, 0.5], '#f4f0f0');
          pen.part(dog, 'sph', [0, 1.3, 1.1], [0.16, 0.16, 0.16], '#1a1a1a');
          for (var l = 0; l < 4; l++) pen.part(dog, 'box', [l % 2 ? 0.25 : -0.25, 0.3, l < 2 ? 0.45 : -0.45], [0.16, 0.6, 0.16], '#f4f0f0');
          pen.part(child(dog, [0, 1.1, -0.7], -0.8, Math.sin(t * 10) * 0.6, 0), 'sph', [0, 0, -0.3], [0.3, 0.3, 0.5], '#f4f0f0');
        }
      };
    });

    // ------------------------------------------------ the kiosk's paper seller
    /* In his flat cap with the day's papers under his arm, one held up and
       waved ("EXTRA!") -- harder when somebody has just been found. */
    Rigs.register('chef_kiosk', function (spec, ctx) {
      var extra = 0;
      return {
        radius: 30,
        event: function (kind) { if (kind === 'pp_found') extra = 4; },
        update: function (dt) { extra = Math.max(0, extra - dt); },
        draw: function (pen, t) {
          var M = MQ();
          if (!M) return;
          var f = frame(spec.p, spec.yaw || 0, 1);
          var up = extra > 0 || Math.sin(t * 0.5) > 0.3;
          var wave = extra > 0 ? Math.sin(t * 14) * 0.25 : Math.sin(t * 1.6) * 0.12;
          var o = M.merge(M.idle(t, 6), { t: t, hat: 'flatcap', hatColour: '#5a5040', kit: ['satchel'],
                                         holdL: 'papers', aimL: [1.45, 0.75, 0.5], hold: 'newspaper' });
          if (up) { o.aimR = [-1.05 + wave, 3.85, 0.7]; o.nod = -0.15; o.turn = Math.sin(t * 0.6) * 0.5; }
          else { o.aimR = PP.handAt(-1, -0.6, 1.5); o.nod = 0.1; o.turn = Math.sin(t * 0.6) * 0.5; }
          person(pen, f, o);
        }
      };
    });

    // ------------------------------------------------ pigeons
    Rigs.register('chef_pigeons', function (spec, ctx) {
      var n = spec.n || 8, flown = 0, cooed = 0;
      var birds = [];
      for (var i = 0; i < n; i++) birds.push({ x: (hash(i * 3.1 + spec.p[0]) - 0.5) * 9, z: (hash(i * 5.7 + spec.p[2]) - 0.5) * 9, ph: hash(i) * 6 });
      return {
        radius: 40,
        event: function (kind, msg) {
          if (kind === 'pp_shot' || kind === 'pp_taunt' || kind === 'pp_found') {
            var at = (msg && (msg.b || msg.p)) || spec.p;
            if (Math.hypot(at[0] - spec.p[0], at[2] - spec.p[2]) < 50) flown = Math.max(flown, 9);
          }
        },
        update: function (dt) {
          var q = nearest(ctx, spec.p, 8, 6);
          if (q && flown <= 0) { flown = 9; sound(ctx, 'pp_chef_flap', spec.p, 0.6); }
          flown = q ? Math.max(flown, 3) : Math.max(0, flown - dt);
          cooed -= dt;
          if (flown <= 0 && cooed <= 0) { cooed = 6 + Math.random() * 6; sound(ctx, 'pp_chef_coo', spec.p, 0.35); }
        },
        draw: function (pen, t) {
          var up = Math.min(1, flown > 7 ? (9 - flown) / 2 : (flown > 0 ? 1 : 0));
          if (flown > 0 && flown < 2) up = flown / 2;
          for (var i = 0; i < birds.length; i++) {
            var b = birds[i], p, yaw, flap = null;
            if (up > 0.02) {
              var a = t * 1.4 + i * TAU / birds.length;
              var r = 6 + (i % 3) * 2;
              p = [spec.p[0] + b.x * (1 - up) + Math.cos(a) * r * up, spec.p[1] + 0.3 + up * (10 + (i % 4) * 1.5),
                   spec.p[2] + b.z * (1 - up) + Math.sin(a) * r * up];
              yaw = -a; flap = t * 18 + i;
            } else {
              var wx = Math.sin(t * 0.3 + b.ph) * 1.2, wz = Math.cos(t * 0.23 + b.ph) * 1.2;
              p = [spec.p[0] + b.x + wx, spec.p[1] + 0.45, spec.p[2] + b.z + wz];
              yaw = t * 0.3 + b.ph + (Math.sin(t * 2 + b.ph) > 0.7 ? 0.8 : 0);
            }
            var f = frame(p, yaw, 1);
            var peck = flap === null && Math.sin(t * 5 + b.ph * 3) > 0.6;
            var g = peck ? child(f, [0, 0, 0.3], 0.6, 0, 0) : f;
            if (PP.bird) PP.bird(pen, g, flap, '#8a8f9a', { head: '#5a6070', wing: '#7a808c', beak: '#d8a0a0', s: 0.85 });
          }
        }
      };
    });

    // ------------------------------------------------ the scooter
    Rigs.register('chef_scooter', function (spec, ctx) {
      var span = spec.span || 120, w = TAU / 52, swerve = 0, honked = 0, buzzed = 0;
      return {
        radius: span + 20,
        update: function (dt, t) {
          var x = spec.p[0] + span * Math.sin(w * t);
          var z = spec.p[2] + 3 * Math.cos(w * t);
          var q = nearest(ctx, [x, spec.p[1], z], 6, 5);
          swerve = approach(swerve, q ? (q.p[2] > z ? -3.5 : 3.5) : 0, 3, dt);
          honked -= dt; buzzed -= dt;
          if (q && honked <= 0) { honked = 4; sound(ctx, 'pp_chef_honk', [x, spec.p[1], z], 0.7); }
          if (buzzed <= 0 && heard(ctx, [x, spec.p[1], z], 40)) { buzzed = 2.4; sound(ctx, 'pp_chef_scooter', [x, spec.p[1], z], 0.5); }
        },
        draw: function (pen, t) {
          var x = spec.p[0] + span * Math.sin(w * t);
          var z = spec.p[2] + 3 * Math.cos(w * t) + swerve;
          var dx = span * w * Math.cos(w * t), dz = -3 * w * Math.sin(w * t);
          var yaw = Math.atan2(dx, dz);
          var lean = Math.max(-0.35, Math.min(0.35, -Math.sin(w * t) * 0.35));
          var f = child(frame([x, spec.p[1], z], yaw, 1), [0, 0, 0], 0, 0, lean);
          var red = '#b8342a';
          // wheels, floorboard, the cowl, the leg shield, the bars
          pen.part(f, 'cyl', [0, 0.7, 2.0], [1.4, 0.5, 1.4], '#1a1a1a', { rz: Math.PI / 2 });
          pen.part(f, 'cyl', [0, 0.7, -1.8], [1.4, 0.5, 1.4], '#1a1a1a', { rz: Math.PI / 2 });
          pen.part(f, 'box', [0, 1.0, 0.2], [1.2, 0.3, 3.4], '#2a2a2a');
          pen.part(f, 'sph', [0, 1.6, -1.5], [1.6, 1.4, 2.4], red);
          pen.part(f, 'box', [0, 2.3, -1.2], [1.2, 0.3, 1.8], '#3a2a1a');
          pen.part(f, 'box', [0, 2.2, 1.9], [1.4, 2.6, 0.3], red, { rx: -0.2 });
          pen.part(f, 'box', [0, 3.6, 1.6], [2.4, 0.2, 0.2], '#c8ccd2', { m: 'metal' });
          pen.part(f, 'sph', [0, 3.4, 2.0], [0.5, 0.5, 0.3], '#fff8d8', { m: 'neon' });
          pen.rod([x, spec.p[1] + 3.4, z], [x + Math.sin(yaw) * 14, spec.p[1] + 0.5, z + Math.cos(yaw) * 14], 3.5, '#fff8d8', { m: 'neon', a: 0.08 });
          // the rider on the saddle, both hands on the bars, leaning into the
          // turns with the scooter; a baguette in the basket behind
          var M = MQ();
          if (M) {
            var rf = child(f, [0, 0, -0.55], 0, 0, 0);
            var ro = PP.seated(2.45, { t: t, hat: 'beret', hatColour: '#1a1a1a', kit: ['sunnies', { k: 'scarf', c: '#c8342a' }],
                                       lean: 0.28, nod: -0.2, turn: clamp(-swerve * 0.12, -0.5, 0.5) });
            ro.aimL = PP.reach(rf, ro, Rigs.point(f, [0.95, 3.62, 1.55]));
            ro.aimR = PP.reach(rf, ro, Rigs.point(f, [-0.95, 3.62, 1.55]));
            ro.lk = -0.35; ro.rk = -0.35;
            person(pen, rf, ro);
          }
          pen.part(f, 'box', [0, 2.6, -3.0], [1.4, 0.9, 1.0], '#a07a52');
          pen.part(f, 'capsule', [0.3, 3.4, -3.0], [0.4, 2.6, 0.4], '#c8862a', { rx: 0.4 });
        }
      };
    });

    // ------------------------------------------------ the inspector's car
    Rigs.register('chef_2cv', function (spec, ctx) {
      var honked = '';
      return {
        radius: 40,
        draw: function (pen, t) {
          var phase = twistNow(ctx);
          if (phase !== honked) {
            if (phase === 'warn' || (honked === 'on' && phase === 'idle')) sound(ctx, 'pp_chef_honk', spec.p, 0.8);
            honked = phase;
          }
          var f = frame(spec.p, (spec.yaw || 0) + Math.PI / 2, 1);
          var grey = '#9aa0a6', dark = '#3a3e44';
          [[-2.2, 3.0], [2.2, 3.0], [-2.2, -3.0], [2.2, -3.0]].forEach(function (wh) {
            pen.part(f, 'cyl', [wh[0], 0.9, wh[1]], [1.8, 0.7, 1.8], '#1a1a1a', { rz: Math.PI / 2 });
            pen.part(f, 'cyl', [wh[0] * 1.02, 0.9, wh[1]], [0.9, 0.72, 0.9], '#c8ccd2', { rz: Math.PI / 2, m: 'metal' });
          });
          pen.part(f, 'box', [0, 1.9, 0], [4.4, 1.6, 9.0], grey, { m: 'metal' });
          pen.part(f, 'sph', [0, 2.6, 3.6], [4.2, 1.8, 2.8], grey, { m: 'metal' });
          pen.part(f, 'hemi', [0, 2.7, -0.6], [4.3, 3.2, 6.4], grey, { m: 'metal' });
          pen.part(f, 'box', [0, 4.1, -0.6], [3.4, 0.4, 4.4], dark);
          pen.part(f, 'box', [0, 3.5, 1.8], [3.4, 1.4, 0.1], '#a8c8d8', { m: 'glass', a: 0.6, rx: -0.5 });
          [-1.4, 1.4].forEach(function (sx) {
            pen.part(f, 'box', [sx * 1.55, 3.4, -0.4], [0.06, 1.2, 3.2], '#a8c8d8', { m: 'glass', a: 0.6 });
          });
          var flash = phase === 'warn' ? (Math.sin(t * 12) > 0 ? 1 : 0.2) : (phase === 'on' ? 0.9 : 0.25);
          [-1.4, 1.4].forEach(function (sx) {
            pen.part(f, 'sph', [sx, 2.9, 4.9], [0.8, 0.8, 0.3], flash > 0.5 ? '#fff4c8' : '#c8c0a0', { m: flash > 0.5 ? 'neon' : 'metal' });
          });
          if (flash > 0.5) {
            var tip = point(f, [0, 1.0, 22]);
            pen.rod(point(f, [0, 2.9, 5]), tip, 6, '#fff4c8', { m: 'neon', a: 0.1 * flash });
          }
          pen.part(f, 'box', [0, 1.4, 4.85], [3.4, 0.5, 0.2], '#c8ccd2', { m: 'metal' });
          pen.part(f, 'box', [0, 1.4, -4.55], [3.4, 0.5, 0.2], '#c8ccd2', { m: 'metal' });
          // the door hangs open while he is inside
          if (phase === 'on') pen.part(child(f, [2.2, 2.6, 1.2], 0, 1.1, 0), 'box', [0, 0, -1.3], [0.12, 2.2, 2.6], grey, { m: 'metal' });
          // a parking ticket on his own windscreen, to be fair
          pen.part(f, 'box', [0.8, 3.7, 1.86], [0.7, 0.4, 0.04], '#f4e8a8', { rx: -0.5 });
        }
      };
    });

    // ------------------------------------------------ the market's people
    /* The traders behind their stalls -- calling their wares, weighing
       out, a fishmonger tossing a fish -- and shoppers going down the two
       aisles with their baskets, stopping at a stall or two to look. */
    Rigs.register('chef_market', function (spec, ctx) {
      var y = spec.p[1], cx = spec.p[0], cz = spec.p[2];
      // each behind a stall (the stalls are in chef.py: rows at z -128, -114
      // and -100); the fishmongers, whose lobster tanks fill the space behind
      // their counters, stand out at the end of the stall by the aisle
      var traders = [
        { x: -40, z: -128, q: 0, job: 'call', hat: 'flatcap', hc: '#5a6a3a' },
        { x: 0, z: -128, q: 0, job: 'weigh', hat: 'beret', hc: '#2a2a2a' },
        { x: -40, z: -114, q: 0, job: 'fish', dx: 5.4, back: -1.6, hat: 'cap', hc: '#2a4a8a' },
        { x: 20, z: -114, q: 0, job: 'call', hat: 'chef', hc: '#f6f6f2' },
        { x: -20, z: -100, q: 2, job: 'weigh', hat: 'chef', hc: '#f6f6f2' },
        { x: 20, z: -100, q: 2, job: 'fish', dx: -5.4, back: 1.6, hat: 'cap', hc: '#2a4a8a' },
        { x: 40, z: -100, q: 2, job: 'call', hat: 'beret', hc: '#5a2a2a' }];
      function S(x, z, face, dwell) { return { p: [cx + x, y, cz + (z + 114)], face: face, dwell: dwell || 0 }; }
      var shoppers = [
        { ph: 0, stops: [S(-46, -121.4), S(-40, -124.6, Math.PI, 4.5), S(0, -124.6, Math.PI, 3.5), S(46, -121.4, null, 1)],
          hat: 'beret', hc: '#8a3a5a', kit: [{ k: 'scarf', c: '#c8a050' }] },
        { ph: 13, stops: [S(-46, -107), S(-20, -103.2, 0, 4), S(20, -110.8, Math.PI, 3.5), S(46, -107, null, 1)],
          hat: 'bowler', hc: '#2a2a2a', kit: [] },
        { ph: 37, stops: [S(-46, -121.4), S(20, -124.6, Math.PI, 3.5), S(46, -121.4, null, 1)],
          hat: 'sunhat', hc: '#e8d49a', kit: [] },
        { ph: 51, stops: [S(-46, -107), S(-40, -110.8, Math.PI, 3.5), S(40, -103.2, 0, 4), S(46, -107, null, 1)],
          hat: 'flatcap', hc: '#4a4a5a', kit: [{ k: 'scarf', c: '#2a4a8a' }] }];
      return {
        radius: 70,
        draw: function (pen, t) {
          var M = MQ();
          for (var i = 0; M && i < traders.length; i++) {
            var tr = traders[i], back = tr.back !== undefined ? tr.back : (tr.q === 0 ? -2.9 : 2.9);
            var tp = [cx + tr.x + (tr.dx || 0), y, cz + (tr.z - (-114)) + back];
            var f = frame(tp, tr.q === 0 ? 0 : Math.PI, 1);
            var s = t + i * 1.3;
            var o = M.merge(M.idle(t, i * 1.7), { t: t, hat: tr.hat, hatColour: tr.hc, wear: ['waistapron'] });
            if (tr.job === 'call') {
              // a hand up by the mouth, calling out the price, then the
              // arm out over the goods
              var calling = Math.sin(s * 0.8) > 0.2;
              if (calling) { o.aimL = [0.62, 2.62, 0.95]; o.nod = -0.12; o.turn = Math.sin(s * 0.9) * 0.5; }
              else { o.aimR = PP.handAt(-1, -0.9, 1.5); o.aimL = PP.handAt(1, 0.9, 1.3); }
            } else if (tr.job === 'weigh') {
              // weighing out at the scales on the counter
              var wb = Math.sin(s * 1.5) * 0.06;
              o.aimR = PP.handAt(-1, -0.5, 1.25 + wb); o.aimL = PP.handAt(1, 0.55, 1.25 - wb); o.nod = 0.35;
            } else {
              // a fish tossed up and caught again
              var air = Math.max(0, Math.sin(s * 2.4));
              o.aimR = PP.handAt(-1, -0.7, 1.35 + air * 0.6); o.aimL = PP.handAt(1, 0.7, 1.25);
              o.nod = 0.1 - air * 0.4;
              o.hold = function (pn, h) {
                pn.part(h, 'sph', [0, 0.3 + air * air * 2.5, 0.4], [0.5, 0.5, 1.6], '#9ab0c0', { m: 'metal', rx: s * 5 * (air > 0.05 ? 1 : 0) });
              };
            }
            person(pen, f, o);
          }
          for (var j = 0; M && j < shoppers.length; j++) {
            var sh = shoppers[j], at = PP.tour(sh.stops, t + sh.ph, 2.6);
            var so = at.moving ? PP.stride(at.s) : M.merge(M.idle(t, j * 3.3), at.turning ? M.walk(at.wait * 9, 0.14) : null);
            so = M.merge(so, { t: t, hat: sh.hat, hatColour: sh.hc, kit: sh.kit, holdL: 'basket', aimL: [1.48, 0.62, 0.42] });
            if (!at.moving && at.left > 1 && at.wait > 0.8) {
              // looking over the stall, a hand out to the goods
              so.nod = 0.35; so.turn = Math.sin(t * 0.7 + j) * 0.35;
              if (Math.sin(t * 1.1 + j * 2) > 0.2) so.aimR = PP.handAt(-1, -0.6, 1.4);
            }
            person(pen, frame(at.p, at.yaw, 1), so);
          }
          // strings of bulbs along the aisles, swaying
          for (var a = 0; a < 2; a++) {
            var zz = cz + (a ? 7.0 : -7.4), yy = y + 15.2, prev = null;
            for (var b = 0; b <= 20; b++) {
              var u = b / 20, sag = Math.sin((u * 5 % 1) * Math.PI) * 1.4;
              var q = [cx - 50 + u * 100, yy - sag, zz + Math.sin(t * 0.9 + b * 0.3 + a) * 0.25];
              if (prev) pen.rod(prev, q, 0.08, '#2a2a2a');
              pen.part(frame([q[0], q[1] - 0.35, q[2]], 0, 1), 'sph', [0, 0, 0], [0.55, 0.65, 0.55], '#ffe0a0', { m: 'neon' });
              prev = q;
            }
          }
        }
      };
    });

    // ------------------------------------------------ the market clock
    Rigs.register('chef_clock', function (spec, ctx) {
      var swing = 0;
      return {
        radius: 60,
        event: function (kind) {
          if (kind === 'pp_release') { swing = 1; sound(ctx, 'pp_chef_clock', spec.p, 0.8); }
        },
        update: function (dt) { swing = Math.max(0, swing - dt * 0.25); },
        draw: function (pen, t) {
          var p = spec.p;
          pen.part(frame([p[0], p[1] + 2.6, p[2]], 0, 1), 'box', [0, 0, 0], [0.4, 1.6, 0.4], '#2a4a3a', { m: 'metal' });
          var f = child(frame(p, 0, 1), [0, 2.0, 0], swing * 0.08 * Math.sin(t * 5), 0, 0);
          var body = child(f, [0, -2.0, 0], 0, 0, 0);
          pen.part(body, 'cyl', [0, 0, 0], [4.8, 1.0, 4.8], '#2a4a3a', { m: 'metal', rx: Math.PI / 2 });
          var hours = (t / 3600 + 1) % 12, mins = (t / 60) % 60;
          [0.52, -0.52].forEach(function (zf) {
            var face = child(body, [0, 0, zf], 0, zf > 0 ? 0 : Math.PI, 0);
            pen.part(face, 'cyl', [0, 0, 0.01], [4.1, 0.04, 4.1], '#f4f0e0', { rx: Math.PI / 2 });
            for (var h = 0; h < 12; h++) {
              var a = h / 12 * TAU;
              pen.part(face, 'box', [Math.sin(a) * 1.75, Math.cos(a) * 1.75, 0.05], [0.14, h % 3 ? 0.3 : 0.5, 0.04], '#1a1a1a', { rz: -a });
            }
            var ha = hours / 12 * TAU, ma = mins / 60 * TAU;
            pen.part(child(face, [0, 0, 0.08], 0, 0, -ha), 'box', [0, 0.55, 0], [0.18, 1.1, 0.04], '#1a1a1a');
            pen.part(child(face, [0, 0, 0.1], 0, 0, -ma), 'box', [0, 0.8, 0], [0.12, 1.6, 0.04], '#1a1a1a');
            pen.part(face, 'cyl', [0, 0, 0.12], [0.3, 0.04, 0.3], BRASS, { m: 'metal', rx: Math.PI / 2 });
          });
        }
      };
    });

    // ------------------------------------------------ the mime
    /* In the bandstand in his beret, neckerchief and white gloves: trapped
       behind an invisible wall, hauling on an invisible rope, walking into
       a gale (his feet going, getting nowhere, his beret trying to blow
       away) -- and stand by him long enough and he offers you a rose. */
    Rigs.register('chef_mime', function (spec, ctx) {
      var close = 0, gift = 0;
      return {
        radius: 40,
        update: function (dt) {
          var q = nearest(ctx, spec.p, 3.6, 4);
          close = q ? close + dt : 0;
          if (close > 2 && gift <= 0) { gift = 6; close = -8; }
          gift = Math.max(0, gift - dt);
        },
        draw: function (pen, t) {
          var M = MQ();
          if (!M) return;
          var routine = Math.floor(t / 12) % 3;
          var f = frame(spec.p, spec.yaw || 0, 1);
          var o = M.merge(M.idle(t, 2), { t: t, hat: 'beret', hatColour: BLACK, kit: [{ k: 'neckerchief', c: '#d8202a' }],
                                         wear: ['mitts'] });
          if (gift > 0) {
            o.aimR = PP.handAt(-1, -0.55, 1.75); o.hold = 'rose'; o.aimL = [1.0, 2.2, 0.6]; o.nod = 0.15; o.tilt = 0.2;
          } else if (routine === 0) {
            // the wall: flat palms feeling along it
            var slide = Math.sin(t * 0.8) * 0.45;
            o.aimL = PP.handAt(1, 0.55 + slide, 2.2 + Math.sin(t * 1.3) * 0.45);
            o.aimR = PP.handAt(-1, -0.55 + slide, 2.2 + Math.sin(t * 1.3 + 1.6) * 0.45);
            o.turn = slide * 0.6; o.nod = 0.05;
          } else if (routine === 1) {
            // the rope, hand over hand
            var pull = Math.sin(t * 3);
            o.aimL = PP.handAt(1, 0.12, 2.3 + pull * 0.55); o.aimR = PP.handAt(-1, -0.12, 2.3 - pull * 0.55);
            o.lean = -0.2; o.nod = -0.1;
          } else {
            // the gale: walking hard and getting nowhere, the hat going
            o = M.merge(o, M.walk(t * 5, 0.38), { lean: 0.34, la: 0.55, ra: 0.5, lx: 0.3, rx: 0.3, nod: 0.2, hat: null });
            var lift = Math.abs(Math.sin(t * 3));
            pen.part(child(f, [0.2, 6.0 + lift * 0.6, -1.0 - lift * 0.5], -0.5 + Math.sin(t * 5) * 0.25, 0, 0.3), 'sph',
                     [0, 0, 0], [1.98, 0.5, 1.9], BLACK);
          }
          person(pen, f, o);
          if (gift > 0) {
            var u = (6 - gift) / 6;
            heart(pen, [spec.p[0], spec.p[1] + 6.5 + u * 4, spec.p[2]], 1.0 + u, '#ff5a8a', 1 - u * 0.8);
          }
        }
      };
    });

    // ------------------------------------------------ the carousel
    var MANES = ['#f4f0e8', '#3a2a1a', '#c8a050', '#1a1a1a', '#e8e0d0'];
    var SADDLES = ['#a01e2e', '#2a4a9a', '#2a7a3a', '#f2c230', '#8a3a8a', '#e86a2a'];
    function horse(pen, f, i, gallop) {
      var coat = i % 3 === 0 ? '#f4f0e8' : (i % 3 === 1 ? '#8a5a3a' : '#e8e0d0');
      var mane = MANES[i % MANES.length], saddle = SADDLES[i % SADDLES.length];
      pen.part(f, 'box', [0, 0, 0], [1.1, 1.3, 3.0], coat);
      pen.part(child(f, [0, 0.5, 1.3], -0.7, 0, 0), 'box', [0, 0.7, 0], [0.8, 1.6, 0.9], coat);
      var head = child(f, [0, 1.8, 2.0], 0.35, 0, 0);
      pen.part(head, 'box', [0, 0, 0.3], [0.7, 0.7, 1.4], coat);
      pen.part(head, 'box', [-0.25, 0.5, -0.2], [0.16, 0.5, 0.16], coat);
      pen.part(head, 'box', [0.25, 0.5, -0.2], [0.16, 0.5, 0.16], coat);
      pen.part(head, 'box', [0, 0.2, -0.3], [0.2, 0.9, 0.9], mane);
      pen.part(head, 'box', [-0.36, 0.1, 0.5], [0.04, 0.14, 0.14], '#1a1a1a');
      pen.part(head, 'box', [0.36, 0.1, 0.5], [0.04, 0.14, 0.14], '#1a1a1a');
      pen.part(f, 'box', [0, 0.72, 0.1], [1.2, 0.2, 1.2], saddle);
      pen.part(f, 'box', [-0.62, 0.2, 0.1], [0.06, 0.9, 1.0], saddle);
      pen.part(f, 'box', [0.62, 0.2, 0.1], [0.06, 0.9, 1.0], saddle);
      pen.part(child(f, [0, 0.3, -1.5], 0.6, 0, 0), 'box', [0, -0.5, 0], [0.24, 1.2, 0.3], mane);
      var lift = Math.sin(gallop) * 0.4;
      [[-0.35, 1.1, -0.9 - lift], [0.35, 1.1, -0.9 + lift], [-0.35, -1.1, 0.6 + lift], [0.35, -1.1, 0.6 - lift]].forEach(function (L) {
        pen.part(child(f, [L[0], -0.4, L[1]], L[2], 0, 0), 'box', [0, -0.7, 0], [0.26, 1.4, 0.26], coat);
      });
    }
    Rigs.register('chef_carousel', function (spec, ctx) {
      var played = -1;
      var rides = [];
      for (var i = 0; i < 10; i++) rides.push({ r: 10.0, a: i / 10 * TAU, ph: i * 1.3, kid: i % 4 === 1 });
      for (var j = 0; j < 6; j++) rides.push({ r: 6.2, a: j / 6 * TAU + 0.3, ph: j * 2.1 + 0.7, kid: j === 2 });
      return {
        radius: 40,
        draw: function (pen, t) {
          var p = spec.p, spin = t * 0.32;
          var cyc = Math.floor(t / 9);
          if (cyc !== played) { played = cyc; sound(ctx, 'pp_chef_carousel', p, 0.5); }
          for (var i = 0; i < rides.length; i++) {
            var rd = rides[i], a = rd.a + spin;
            var x = p[0] + Math.cos(a) * rd.r, z = p[2] + Math.sin(a) * rd.r;
            var bob = Math.sin(t * 2.2 + rd.ph) * 0.7;
            // the brass pole from the deck to the canopy, the horse on it
            pen.part(frame([x, p[1], z], 0, 1), 'cyl', [0, 5.9, 0], [0.22, 11.8, 0.22], '#d8b048', { m: 'metal' });
            if (!pen.near && i % 2) continue;
            var f = frame([x, p[1] + 3.6 + bob, z], -a, 1);
            horse(pen, f, i, t * 3 + rd.ph);
            if (rd.kid) {
              // a child astride, behind the pole, both hands on it
              var M = MQ();
              if (M) {
                var kf = child(f, [0, 0.82, -0.62], 0, 0, 0);
                var ko = { sit: 'astride', seat: 0, scale: 0.78, t: t, hat: ['cap', 'beret', 'bucket', 'sunhat'][i % 4],
                           hatColour: SADDLES[(i + 2) % SADDLES.length], nod: Math.sin(t * 2.2 + rd.ph) * 0.06,
                           turn: Math.sin(t * 0.4 + i) * 0.5 };
                ko.aimL = PP.reach(kf, ko, Rigs.point(f, [0.08, 2.3, 0]));
                ko.aimR = PP.reach(kf, ko, Rigs.point(f, [-0.08, 2.0, 0]));
                person(pen, kf, ko);
              }
            }
          }
          // the bulbs round the canopy's rim, chasing
          for (var b = 0; b < 28; b++) {
            var ba = b / 28 * TAU + spin, on = (b + Math.floor(t * 6)) % 3 === 0;
            pen.part(frame([p[0] + Math.cos(ba) * 14.55, p[1] + 11.8 + 0.8, p[2] + Math.sin(ba) * 14.55], 0, 1), 'sph',
                     [0, 0, 0], [0.5, 0.5, 0.5], on ? '#fff4c8' : '#e8a848', { m: on ? 'neon' : 'metal' });
          }
          // the painted panels round the top of the column, turning
          for (var k = 0; k < 8; k++) {
            var ka = k / 8 * TAU + spin;
            pen.part(frame([p[0] + Math.cos(ka) * 2.05, p[1] + 10.2, p[2] + Math.sin(ka) * 2.05], -ka + Math.PI / 2, 1),
                     'box', [0, 0, 0], [1.4, 2.2, 0.1], k % 2 ? '#c8342a' : '#2a4a9a');
          }
        }
      };
    });

    // ------------------------------------------------ the boules players
    Rigs.register('chef_petanque', function (spec, ctx) {
      var clacked = -1;
      // the thrower at the circle, his two friends either side of him,
      // all three looking down the pitch to the jack
      var men = [{ dx: -14, dz: 0, yaw: Math.PI / 2, hat: 'beret', hc: BLACK },
                 { dx: -10, dz: 5.5, yaw: Math.PI * 0.72, hat: 'beret', hc: '#3a2a2a' },
                 { dx: -11, dz: -5.5, yaw: Math.PI * 0.28, hat: 'flatcap', hc: '#8a8070' }];
      return {
        radius: 40,
        draw: function (pen, t) {
          var p = spec.p, k = t % 11, n = Math.floor(t / 11);
          var jack = [p[0] + 11, p[1] + 0.25, p[2] + (hash(n * 0.7) - 0.5) * 6];
          pen.part(frame(jack, 0, 1), 'sph', [0, 0, 0], [0.5, 0.5, 0.5], '#d8342a');
          // the boules already thrown this end
          for (var bI = 0; bI < 4; bI++) {
            var bx = jack[0] + (hash(n * 3.1 + bI) - 0.5) * 6, bz = jack[2] + (hash(n * 5.3 + bI) - 0.5) * 6;
            pen.part(frame([bx, p[1] + 0.45, bz], 0, 1), 'sph', [0, 0, 0], [0.9, 0.9, 0.9], '#a8acb2', { m: 'metal' });
          }
          var M = MQ();
          for (var i = 0; M && i < men.length; i++) {
            var m = men[i], mp = [p[0] + m.dx, p[1], p[2] + m.dz];
            var f = frame(mp, m.yaw, 1);
            var o = M.merge(M.idle(t, i * 2.9), { t: t, hat: m.hat, hatColour: m.hc, kit: [{ k: 'scarf', c: ['#8a2a2a', '#2a4a3a', '#4a3a6a'][i] }] });
            if (i === 0) {
              // down into a crouch, the boule swung back underarm and let go
              var dip = k < 2.2 ? smooth(k / 0.8) : (k < 3.0 ? 1 - smooth((k - 2.2) / 0.8) : 0);
              o.ll = -0.6 * dip; o.rl = -0.6 * dip; o.lk = 1.2 * dip; o.rk = 1.2 * dip;
              o.bob = -0.35 * dip; o.lean = 0.35 * dip; o.nod = -0.25 * dip;
              if (k < 2.2) o.ra = 0.2 + 0.7 * smooth((k - 0.8) / 1.2);
              else if (k < 3.0) o.ra = 0.9 - smooth((k - 2.2) / 0.6) * 2.5;
              else o.ra = -0.1;
              if (k < 2.75) o.hold = function (pn, h) { pn.part(h, 'sph', [0, -0.1, 0.25], [0.9, 0.9, 0.9], '#a8acb2', { m: 'metal' }); };
              o.la = -0.5 * dip; o.lx = 0.3;
            } else if (k > 4 && k < 7.5) {
              // and where it landed is argued about, hands going
              var argue = Math.sin(t * 5 + i * 2);
              o = M.merge(o, M.talk(t * 1.6, i * 3, argue > 0 ? -1 : 1));
              if (argue > 0) { o.la = -1.9 + Math.sin(t * 7) * 0.3; o.lx = 0.35; } else { o.ra = -1.9 + Math.sin(t * 7) * 0.3; o.rx = 0.35; }
              o.turn = i === 1 ? 0.7 : -0.7;
            } else {
              // watching the jack, hands behind the back
              o.turn = lookAt(mp, m.yaw, jack, 1.2); o.nod = 0.12;
              o.aimL = [0.45, 0.65, -1.2]; o.aimR = [-0.45, 0.65, -1.2];
            }
            person(pen, f, o);
          }
          // the boule in the air, from his hand to the jack
          if (k >= 2.8 && k < 4.6) {
            var u = Math.min(1, (k - 2.8) / 1.4);
            var from = [p[0] - 12.5, p[1] + 3.0, p[2]], to = [jack[0] - 1.5, p[1] + 0.45, jack[2] + 1.2];
            var x = from[0] + (to[0] - from[0]) * u, z = from[2] + (to[2] - from[2]) * u;
            var y = from[1] + (to[1] - from[1]) * u + Math.sin(u * Math.PI) * 6;
            pen.part(frame([x, y, z], 0, 1), 'sph', [0, 0, 0], [0.9, 0.9, 0.9], '#a8acb2', { m: 'metal' });
            if (u >= 1 && clacked !== n) { clacked = n; sound(ctx, 'pp_chef_clack', to, 0.7); }
          }
        }
      };
    });

    // ------------------------------------------------ strings of bulbs
    Rigs.register('chef_festoon', function (spec) {
      var ends = spec.ends_path || [spec.p, [spec.p[0], spec.p[1], spec.p[2] + 10]];
      var a = ends[0], pole = ends[1], top = [pole[0], pole[1] + 8.4, pole[2]];
      return {
        radius: 30,
        draw: function (pen, t) {
          pen.part(frame(pole, 0, 1), 'box', [0, 4.3, 0], [0.3, 8.6, 0.3], '#2a3a34', { m: 'metal' });
          pen.part(frame(top, 0, 1), 'sph', [0, 0.3, 0], [0.5, 0.5, 0.5], '#2a3a34', { m: 'metal' });
          var prev = a;
          for (var i = 1; i <= 9; i++) {
            var u = i / 9, sag = Math.sin(u * Math.PI) * 1.3 + Math.sin(t * 1.3 + spec.p[0]) * 0.1 * Math.sin(u * Math.PI);
            var q = [a[0] + (top[0] - a[0]) * u, a[1] + (top[1] - a[1]) * u - sag, a[2] + (top[2] - a[2]) * u];
            pen.rod(prev, q, 0.07, '#1a1a1a');
            if (i < 9) {
              var on = 0.85 + 0.15 * Math.sin(t * 3 + i * 1.7);
              pen.part(frame([q[0], q[1] - 0.4, q[2]], 0, 1), 'sph', [0, 0, 0], [0.5, 0.62, 0.5], i % 3 ? '#ffe0a0' : '#ffc070', { m: 'neon', a: on });
            }
            prev = q;
          }
        }
      };
    });

    // ------------------------------------------------ the accordionist
    Rigs.register('chef_accordion', function (spec, ctx) {
      var audience = 0, played = -1;
      return {
        radius: 40,
        update: function (dt) {
          var q = nearest(ctx, spec.p, 6.5, 5);
          audience = q ? Math.min(6, audience + dt) : Math.max(0, audience - dt * 2);
        },
        draw: function (pen, t) {
          var encore = audience > 3, tempo = encore ? 2.0 : 1.0;
          var cyc = Math.floor(t / (encore ? 3 : 6));
          if (cyc !== played) { played = cyc; sound(ctx, 'pp_chef_accordion', spec.p, encore ? 0.7 : 0.45); }
          var f = frame(spec.p, (spec.yaw || 0) + (encore ? Math.sin(t * 3) * 0.3 : 0), 1);
          var bel = 0.5 + 0.5 * Math.sin(t * 2.2 * tempo);
          var M = MQ();
          if (M) {
            // the right hand on the keys, the left working the bellows in
            // and out; the hat is on the ground for the coins
            var o = M.merge(M.idle(t, 7), {
              t: t, hat: 'beret', hatColour: BLACK, kit: [{ k: 'neckerchief', c: '#c8342a' }],
              aimR: PP.handAt(-1, -0.42, 1.2), aimL: PP.handAt(1, 0.32 + bel * 0.42, 1.12),
              nod: Math.sin(t * 2.2 * tempo) * 0.1 + 0.08, tilt: Math.sin(t * 1.1 * tempo) * 0.12,
              turn: Math.sin(t * 0.7) * 0.3 });
            if (encore) o.bob = Math.max(0, Math.sin(t * 6)) * 0.15;
            var fr = person(pen, f, o);
            if (fr) {
              // the keyboard end at the right hand, the bellows to the left
              var kb = child(fr.hand.r, [0.12, 0.05, 0.1], 0, 0, 0), hl = Rigs.point(fr.hand.l, [-0.12, 0.05, 0.1]);
              var lp = Rigs.local(kb, [hl[0] - kb.p[0], hl[1] - kb.p[1], hl[2] - kb.p[2]]);
              var w = Math.max(0.6, lp[0]);
              pen.part(kb, 'box', [0, 0.2, 0], [0.42, 1.9, 1.1], '#b8202a');
              pen.part(kb, 'box', [-0.22, 0.2, 0.1], [0.04, 1.6, 0.7], '#f4f0e8');
              for (var b2 = 0; b2 < 6; b2++) {
                pen.part(kb, 'box', [0.21 + (b2 + 0.5) * w / 6, 0.2 + lp[1] * (b2 + 0.5) / 6, lp[2] * (b2 + 0.5) / 6],
                         [w / 6 - 0.04, 1.8, 1.04], b2 % 2 ? '#1a1a1a' : '#f4f0e8');
              }
              pen.part(kb, 'box', [0.21 + w + 0.2, 0.2 + lp[1], lp[2]], [0.42, 1.9, 1.1], '#b8202a');
            }
          }
          // the hat on the ground, a few coins in it
          var hatF = frame([spec.p[0] + Math.sin((spec.yaw || 0)) * 3, spec.p[1], spec.p[2] + Math.cos((spec.yaw || 0)) * 3], 0, 1);
          pen.part(hatF, 'cyl', [0, 0.15, 0], [1.6, 0.3, 1.6], BLACK);
          for (var c = 0; c < 4; c++) pen.part(hatF, 'cyl', [Math.cos(c * 1.7) * 0.4, 0.32, Math.sin(c * 1.7) * 0.4], [0.24, 0.04, 0.24], '#e8c050', { m: 'metal' });
          if (pen.near) {
            for (var n = 0; n < 4; n++) {
              var u = (t * 0.35 * tempo + n * 0.25) % 1;
              var at = [spec.p[0] + Math.sin(t * 0.8 + n * 2) * 2.2, spec.p[1] + 5.5 + u * 5, spec.p[2] + Math.cos(t * 0.7 + n) * 1.5];
              if (encore) heart(pen, at, 0.7, '#ff6a9a', 1 - u);
              else note(pen, at, 0.8, n % 2 ? '#ffe08a' : '#a8d8ff', 1 - u);
            }
          }
        }
      };
    });

    // ------------------------------------------------ the painter
    Rigs.register('chef_painter', function (spec, ctx) {
      var posing = 0, sitter = null, sat = -1;
      return {
        radius: 40,
        update: function (dt, t) {
          var yaw = spec.yaw || 0, fx = Math.sin(yaw), fz = Math.cos(yaw);
          var q = null, list = people(ctx);
          for (var i = 0; i < list.length; i++) {
            var pp = list[i].pos;
            if (!pp || Math.abs(pp[1] - spec.p[1]) > 5) continue;
            var dx = pp[0] - spec.p[0], dz = pp[2] - spec.p[2];
            var ahead = dx * fx + dz * fz, side = Math.abs(dx * fz - dz * fx);
            if (ahead > 3 && ahead < 14 && side < 5) { q = list[i]; break; }
          }
          posing = q ? posing + dt : 0;
          var cycle = Math.floor(t / 60);
          if (cycle !== sat) { sat = cycle; sitter = null; }
          if (posing > 3 && !sitter && q) sitter = { team: q.team, at: (t % 60) };
        },
        draw: function (pen, t) {
          var yaw = spec.yaw || 0, f = frame(spec.p, yaw, 1);
          var k = (t % 60) / 60;
          var M = MQ();
          if (M) {
            // the palette on his left hand, the brush going to the canvas
            // in short dabs, a step back now and then to look at it
            var dab = Math.max(0, Math.sin(t * 3)), look = Math.sin(t * 0.21) > 0.7;
            var o = M.merge(M.idle(t, 11), { t: t, hat: 'beret', hatColour: '#8a1a2a', kit: [{ k: 'neckerchief', c: '#2a4a8a' }],
                                            holdL: 'palette', aimL: PP.handAt(1, 0.75, 1.2), hold: 'brush',
                                            holdColour: ['#c8342a', '#2a6ab8', '#f2c230'][Math.floor(t / 7) % 3] });
            if (look) { o.aimR = PP.handAt(-1, -1.0, 1.0); o.lean = -0.08; o.tilt = 0.2; o.nod = 0.05; }
            else {
              o.aimR = PP.handAt(-1, -0.55 + Math.sin(t * 0.7) * 0.25, 1.85 + Math.sin(t * 0.43) * 0.3 + dab * 0.1);
              o.lean = 0.06; o.nod = 0.1;
            }
            o.turn = (posing > 0 ? 0.35 : 0) + Math.sin(t * 0.5) * 0.15;
            person(pen, f, o);
          }
          // the easel and the canvas, its face toward him
          var e = child(f, [0, 0, 2.6], 0, 0, 0);
          pen.part(e, 'box', [-1.0, 2.6, 0.3], [0.16, 5.4, 0.16], '#8a6a44', { rz: 0.12 });
          pen.part(e, 'box', [1.0, 2.6, 0.3], [0.16, 5.4, 0.16], '#8a6a44', { rz: -0.12 });
          pen.part(e, 'box', [0, 2.4, 1.2], [0.16, 5.0, 0.16], '#8a6a44', { rx: -0.35 });
          pen.part(e, 'box', [0, 2.1, 0.1], [2.8, 0.16, 0.5], '#8a6a44');
          var c = child(e, [0, 3.7, 0.05], -0.08, 0, 0);
          pen.part(c, 'box', [0, 0, 0.04], [3.4, 2.8, 0.1], '#f4ecd8');
          // the picture, coming along stroke by stroke over the minute
          var marks = [
            [0, 0.8, 3.2, 1.0, '#3a3a6a'], [0, 0.25, 3.2, 0.5, '#c8866a'], [0, -0.8, 3.2, 0.9, '#2a4a6a'],
            [0.6, -0.1, 0.4, 1.8, '#5a3a2a'], [0.6, 0.6, 0.18, 1.0, '#5a3a2a'], [0.6, -0.65, 1.1, 0.12, '#5a3a2a'],
            [0.6, -0.95, 1.4, 0.3, '#5a3a2a'], [-1.0, -0.5, 1.0, 0.4, '#d8ccb4'], [-0.4, -0.6, 0.3, 0.6, '#d8ccb4'],
            [0.6, 0.0, 0.5, 0.06, '#ffcc66'], [0.6, 0.4, 0.3, 0.06, '#ffcc66'], [0.6, -0.4, 0.8, 0.06, '#ffcc66'],
            [-1.2, 0.9, 0.2, 0.2, '#f4f0dc'], [0.0, -0.95, 1.5, 0.08, '#ffcc66']];
          var n = Math.floor(k * (marks.length + 2));
          for (var i = 0; i < Math.min(n, marks.length); i++) {
            var m = marks[i];
            pen.part(c, 'box', [-m[0], m[1], -0.02 - i * 0.002], [m[2], m[3], 0.02], m[4]);
          }
          if (sitter) {
            var col = sitter.team === 'red' ? '#e85a7a' : (sitter.team === 'blue' ? '#3a8ad8' : '#f2c230');
            pen.part(c, 'box', [0.9, -0.5, -0.06], [0.3, 0.4, 0.02], col);
            pen.part(c, 'box', [0.9, -0.2, -0.06], [0.2, 0.2, 0.02], '#f0d0b0');
            pen.part(c, 'box', [0.9, -0.8, -0.06], [0.24, 0.3, 0.02], '#2a2a3a');
          }
        }
      };
    });

    // ------------------------------------------------ walkers in the rain
    /* Up and down the quay under their umbrellas, turning at the ends of
       their walks; one with a dog on a lead.  Hats and scarves against the
       weather. */
    var STROLL = [
      { um: '#1a1a1a', z: 106, x0: -160, x1: 160, ph: 0, speed: 3.0, hat: 'bowler', kit: [{ k: 'scarf', c: '#5a5a6a' }] },
      { um: '#c8342a', z: 109, x0: -140, x1: 120, ph: 30, speed: 2.6, hat: 'beret', hc: '#a01e2e', kit: [{ k: 'scarf', c: '#e8d8c0' }] },
      { um: '#2a4a8a', z: 103, x0: -100, x1: 150, ph: 61, speed: 3.4, dog: true, hat: 'flatcap', hc: '#3a4a3a', kit: [] },
      { um: '#f2c230', z: 108, x0: -160, x1: 60, ph: 15, speed: 2.8, hat: 'bucket', hc: '#c8b890', kit: [{ k: 'scarf', c: '#8a2a2a' }] },
      { um: '#e8e8e8', z: 104, x0: -60, x1: 160, ph: 44, speed: 3.1, hat: 'beret', hc: '#3a2a4a', kit: ['satchel'] },
      { um: '#3a7a3a', z: 110, x0: -150, x1: 150, ph: 77, speed: 2.4, hat: 'tophat', hc: '#1a1a20', kit: [] }];
    /* An umbrella open in the hand, the shaft leaning back so the canopy is
       over the head. */
    function brolly(colour, open) {
      return function (pn, h) { umbrella(pn, child(child(h, [0, 0, 0], -0.34, 0, 0), [0, -1.25, 0], 0, 0, 0), colour, open || 1); };
    }
    Rigs.register('chef_umbrellas', function (spec, ctx) {
      var n = Math.min(STROLL.length, spec.n || 5);
      return {
        radius: 200,
        draw: function (pen, t) {
          var M = MQ();
          if (!M) return;
          for (var i = 0; i < n; i++) {
            var w = STROLL[i], z = spec.p[2] + (w.z - 106);
            var at = PP.tour([{ p: [w.x0, spec.p[1], z], dwell: 0.9 }, { p: [w.x1, spec.p[1], z], dwell: 0.9 }], t + w.ph * 3, w.speed);
            var f = frame(at.p, at.yaw, 1);
            var o = at.moving ? PP.stride(at.s, 0.45) : M.merge(M.idle(t, i), M.walk(at.wait * 8, 0.14));
            o = M.merge(o, { t: t, hat: w.hat, hatColour: w.hc, kit: w.kit, hold: brolly(w.um), aimR: PP.handAt(-1, -0.45, 2.55) });
            o.turn = Math.sin(t * 0.3 + i * 2) * 0.3;
            if (w.dog) { o.aimL = [1.5, 0.9, 0.7]; }
            var fr = person(pen, f, o);
            if (w.dog) {
              // trotting at his left side, a little ahead
              var yaw = at.yaw;
              var d = frame([at.p[0] + Math.cos(yaw) * 1.9 + Math.sin(yaw) * 0.8, spec.p[1],
                             at.p[2] - Math.sin(yaw) * 1.9 + Math.cos(yaw) * 0.8], yaw, 1);
              var step = at.moving ? at.s * 2.2 : 0;
              pen.part(d, 'sph', [0, 0.8, 0], [0.9, 0.8, 1.6], '#1a1a1a');
              pen.part(d, 'sph', [0, 1.3, 0.85], [0.75, 0.7, 0.8], '#1a1a1a');
              pen.part(d, 'sph', [0, 1.9, 0.75], [0.6, 0.45, 0.6], '#1a1a1a');
              for (var l = 0; l < 4; l++) {
                pen.part(child(d, [l % 2 ? 0.25 : -0.25, 0.6, l < 2 ? 0.5 : -0.5], at.moving ? Math.sin(step + l * 1.6) * 0.5 : 0, 0, 0), 'box', [0, -0.3, 0], [0.16, 0.6, 0.16], '#1a1a1a');
              }
              pen.part(d, 'sph', [0, 1.1, -0.95], [0.4, 0.4, 0.4], '#1a1a1a');
              if (fr) pen.rod(Rigs.point(fr.hand.l, [0, 0, 0.1]), Rigs.point(d, [0, 1.2, 1.0]), 0.05, '#c8342a');
            }
          }
        }
      };
    });

    // ------------------------------------------------ the lovers
    /* Two under one umbrella on the quay, side by side looking out at the
       river; every so often they turn to each other for a kiss -- unless
       somebody is standing about watching, when they look at you instead. */
    Rigs.register('chef_lovers', function (spec, ctx) {
      var shy = 0, q = null;
      return {
        radius: 40,
        update: function (dt) { q = nearest(ctx, spec.p, 6, 5); shy = q ? Math.min(1, shy + dt * 2) : Math.max(0, shy - dt); },
        draw: function (pen, t) {
          var M = MQ();
          if (!M) return;
          var k = t % 16, kiss = k > 10 && k < 14 && shy < 0.5;
          var turn = kiss ? Math.min(1, (k - 10) * 2, (14 - k) * 2) : 0;
          turn = smooth(turn);
          var look = 0;
          if (shy > 0 && q) look = lookAt(spec.p, spec.yaw || 0, q.p, 1.2) * shy;
          var yaw = spec.yaw || 0;
          var A = [spec.p[0] - Math.cos(yaw) * 1.25, spec.p[1], spec.p[2] + Math.sin(yaw) * 1.25];
          var B = [spec.p[0] + Math.cos(yaw) * 1.25, spec.p[1], spec.p[2] - Math.sin(yaw) * 1.25];
          var a = frame(A, yaw + turn * 1.25, 1), b = frame(B, yaw - turn * 1.25, 1);
          // he holds the umbrella over the two of them; her arm through his
          var oa = M.merge(M.idle(t, 1), { t: t, hat: 'beret', hatColour: '#1a1a1a', kit: [{ k: 'scarf', c: '#2a3a5a' }],
                                          turn: look, lean: turn * 0.14, nod: turn * 0.12,
                                          holdL: brolly('#c8342a', 1.15), aimL: PP.handAt(1, 0.95, 2.75),
                                          aimR: [-0.6, 0.9, 1.3] });
          var ob = M.merge(M.idle(t, 4), { t: t, scale: 0.95, kit: [{ k: 'neckerchief', c: '#c8342a' }], wear: ['pearls'],
                                          turn: look, lean: turn * 0.16, nod: turn * 0.16 - 0.05,
                                          hold: 'rose', aimR: [-1.05, 1.0, 1.0], aimL: [0.6, 1.0, 1.1] });
          person(pen, a, oa);
          person(pen, b, ob);
          if (kiss) {
            var u = (k - 10) / 4;
            heart(pen, [spec.p[0], spec.p[1] + 7.5 + u * 3.5, spec.p[2]], 0.8 + u * 0.4, '#ff5a8a', 1 - u * 0.7);
          }
        }
      };
    });

    // ------------------------------------------------ tour boats
    Rigs.register('chef_boats', function (spec, ctx) {
      var horn = [-1, -1];
      function boat(pen, x, z, dir, t, i) {
        var f = frame([x, spec.p[1], z], dir > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
        pen.part(f, 'box', [0, 0.6, 0], [8.0, 2.4, 34], '#f4f4f4');
        pen.part(f, 'box', [0, 1.3, 0], [8.1, 0.5, 34.1], '#1a2a5a');
        pen.part(f, 'wedge', [0, 0.6, 18.5], [8.0, 2.4, 3.0], '#f4f4f4');
        pen.part(f, 'box', [0, 2.0, -1.0], [7.0, 0.3, 28], '#8a6a44');
        pen.part(f, 'box', [0, 3.6, -2.0], [6.6, 3.0, 22], '#d8f0ff', { m: 'glass', a: 0.35 });
        pen.part(f, 'box', [0, 5.2, -2.0], [6.8, 0.2, 22.4], '#e8e8e8');
        // the passengers in the glass saloon, sat along both sides on the
        // deck, turned to the windows: pointing things out, taking
        // pictures, a wave to the quay
        var M = MQ();
        for (var r = 0; M && r < 10; r++) {
          for (var s = -1; s <= 1; s += 2) {
            if (hash(r * 7 + s + i * 31) < 0.3) continue;
            if (!pen.near && (r + (s > 0 ? 1 : 0)) % 2) continue;
            var seed = r * 3 + s + i * 17, act = Math.floor(hash(seed * 1.3) * 4);
            var pf = child(f, [s * 1.7, 2.15, -11.5 + r * 2.2], 0, s * Math.PI / 2, 0);
            var o = M.merge(M.idle(t, seed), PP.seated(0, { scale: 0.74, t: t, hat: ['sunhat', 'cap', 'bucket', null][act],
                                                            hatColour: ['#e8d49a', '#c8342a', '#f2f0e8', null][act],
                                                            kit: act === 1 ? ['sunnies'] : [] }));
            if (act === 0) { o.aimR = [-0.2, 2.72, 1.4]; o.aimL = [0.2, 2.72, 1.4]; o.hold = 'camera'; }
            else if (act === 1 && Math.sin(t * 0.5 + seed) > 0.3) { o.aimL = [1.6, 2.6, 1.9]; }
            else if (act === 2 && Math.sin(t * 0.4 + seed) > 0.5) { var wv = M.wave(t, -1); o.ra = wv.ra; o.rx = wv.rx; }
            o.turn = Math.sin(t * 0.3 + seed) * 0.4;
            person(pen, pf, o);
          }
        }
        for (var l = 0; l < 12; l++) pen.part(f, 'box', [4.06, 1.8, -15 + l * 2.7], [0.04, 0.3, 0.6], '#fff4c8', { m: 'neon' });
        for (var m = 0; m < 12; m++) pen.part(f, 'box', [-4.06, 1.8, -15 + m * 2.7], [0.04, 0.3, 0.6], '#fff4c8', { m: 'neon' });
        pen.part(f, 'box', [0, 6.8, -15], [0.1, 3.0, 0.1], '#2a2a2a');
        pen.part(f, 'box', [0, 7.6, -15.8], [0.04, 1.2, 1.6], '#2a4a9a');
        pen.part(f, 'box', [0, 7.6, -17.4], [0.04, 1.2, 1.6], '#f4f4f4');
        // the wake
        for (var w = 0; w < 4; w++) {
          var k = (t * 0.8 + w * 0.25) % 1;
          pen.part(f, 'box', [0, 0.05, -18 - k * 14], [8 + k * 10, 0.05, 1.2], '#e8f4ff', { a: 0.4 * (1 - k) });
        }
      }
      return {
        radius: 400,
        draw: function (pen, t) {
          var period = 150;
          for (var i = 0; i < 2; i++) {
            var k = ((t + i * 75) % period) / period;
            var dir = i === 0 ? 1 : -1, x = spec.p[0] + dir * (-270 + k * 540);
            var z = spec.p[2] + (i === 0 ? 2.5 : -4.0);
            boat(pen, x, z, dir, t, i);
            var pass = Math.floor((t + i * 75) / period);
            if (Math.abs(x - spec.p[0]) < 30 && horn[i] !== pass) { horn[i] = pass; sound(ctx, 'pp_chef_horn', [x, spec.p[1], z], 0.6); }
          }
        }
      };
    });

    // ------------------------------------------------ fish
    Rigs.register('chef_fish', function (spec, ctx) {
      var splashed = -1;
      return {
        radius: 220,
        draw: function (pen, t) {
          var period = 5.5, n = Math.floor(t / period), k = (t % period) / 1.3;
          var x = spec.p[0] + (hash(n * 1.7) - 0.5) * 300, z = spec.p[2] + (hash(n * 2.9) - 0.5) * 22;
          var dir = hash(n * 4.1) > 0.5 ? 1 : -1, y = spec.p[1];
          if (k < 1) {
            if (splashed !== n) { splashed = n; sound(ctx, 'pp_chef_splash', [x, y, z], 0.5); }
            var h = Math.sin(k * Math.PI) * 3.2, along = (k - 0.5) * 5 * dir;
            var f = frame([x + along, y + h, z], dir * Math.PI / 2, 1);
            var g = child(f, [0, 0, 0], -Math.cos(k * Math.PI) * 1.1, 0, 0);
            pen.part(g, 'sph', [0, 0, 0], [0.6, 0.8, 1.8], '#9ab0c0', { m: 'metal' });
            pen.part(g, 'box', [0, 0, -1.1], [0.1, 0.8, 0.6], '#7a90a0', { m: 'metal' });
          }
          for (var r = 0; r < 2; r++) {
            var kk = k - r * 0.9;
            if (kk < 0 || kk > 2.2) continue;
            var s = 1 + kk * 3;
            pen.part(frame([x + (r ? 2.5 : -2.5) * dir, y + 0.05, z], 0, 1), 'torus', [0, 0, 0], [s, 0.3, s], '#e8f4ff', { a: 0.5 * (1 - kk / 2.2) });
          }
        }
      };
    });

    // ------------------------------------------------ rain on the puddles
    Rigs.register('chef_puddle', function (spec) {
      var seed = hash(spec.p[0] * 0.37 + spec.p[2] * 0.11) * 10;
      return {
        radius: 12,
        draw: function (pen, t) {
          var f = frame(spec.p, seed, 1);
          pen.part(f, 'cyl', [0, 0, 0], [4.2, 0.04, 3.0], '#3a4250', { m: 'glass', a: 0.55 });
          if (!pen.near) return;
          for (var i = 0; i < 4; i++) {
            var k = (t * 0.9 + i * 0.25 + seed) % 1;
            var n = Math.floor(t * 0.9 + i * 0.25 + seed);
            var x = (hash(n * 3.3 + i) - 0.5) * 2.8, z = (hash(n * 5.1 + i) - 0.5) * 1.8;
            var s = 0.3 + k * 1.4;
            pen.part(f, 'torus', [x, 0.04, z], [s, 0.2, s], '#c8d8e8', { a: 0.6 * (1 - k) });
          }
        }
      };
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, seg = K.seg, lerp = K.lerp, outCubic = K.outCubic, outBack = K.outBack;
    var dot = K.dot, additive = K.additive, fitSize = K.fitSize, between = K.between, rgba = K.rgba;

    function tower(ctx, t, d) {
      // the Eiffel Tower in lattice silhouette, then its lights
      var bx = 1270, base = 640, top = 90;
      ctx.fillStyle = '#20182e';
      ctx.beginPath();
      ctx.moveTo(bx - 120, base); ctx.quadraticCurveTo(bx - 50, 470, bx - 34, 420);
      ctx.lineTo(bx - 22, 300); ctx.lineTo(bx - 8, 130); ctx.lineTo(bx, top);
      ctx.lineTo(bx + 8, 130); ctx.lineTo(bx + 22, 300); ctx.lineTo(bx + 34, 420);
      ctx.quadraticCurveTo(bx + 50, 470, bx + 120, base); ctx.lineTo(bx + 70, base);
      ctx.quadraticCurveTo(bx, 520, bx - 70, base); ctx.closePath(); ctx.fill();
      ctx.fillRect(bx - 52, 418, 104, 12);
      ctx.fillRect(bx - 30, 296, 60, 9);
      // the gold of its lighting, and the sparkle
      var sparkle = t > 1.0 && t < 3.0;
      d.lights.forEach(function (L, i) {
        var tw = sparkle && Math.sin(t * 40 + i * 7.7) > 0.6;
        additive(ctx, function () { dot(ctx, tw ? '#ffffff' : '#ffcc66', L[0], L[1], tw ? 9 : 5, tw ? 0.9 : 0.55); });
      });
      // the beacon sweeping the clouds
      additive(ctx, function () {
        var a = t * 0.9;
        for (var b = 0; b < 2; b++) {
          var ang = a + b * Math.PI, len = 900 * Math.abs(Math.cos(ang));
          var dir = Math.sin(ang) > 0 ? 1 : -1;
          var g = ctx.createLinearGradient(bx, top, bx + dir * len, top - 30);
          g.addColorStop(0, 'rgba(255,244,200,0.35)'); g.addColorStop(1, 'rgba(255,244,200,0)');
          ctx.fillStyle = g;
          ctx.beginPath(); ctx.moveTo(bx, top); ctx.lineTo(bx + dir * len, top - 70); ctx.lineTo(bx + dir * len, top + 10); ctx.closePath(); ctx.fill();
        }
        dot(ctx, '#fff4c8', bx, top, 30, 0.8);
      });
    }

    function facade(ctx, t, d) {
      var x0 = 120, x1 = 900, y0 = 300, y1 = 720;
      // the mansard, its dormers and chimneys
      ctx.fillStyle = '#3a4250';
      ctx.beginPath(); ctx.moveTo(x0 - 10, y0); ctx.lineTo(x0 + 40, y0 - 90); ctx.lineTo(x1 - 40, y0 - 90); ctx.lineTo(x1 + 10, y0); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#9a6a52';
      [180, 420, 700, 840].forEach(function (cx) { ctx.fillRect(cx, y0 - 140, 34, 60); });
      for (var dm = 0; dm < 5; dm++) {
        var dx = 200 + dm * 140;
        ctx.fillStyle = '#d8ccb4'; ctx.fillRect(dx, y0 - 76, 56, 60);
        ctx.beginPath(); ctx.moveTo(dx - 6, y0 - 76); ctx.lineTo(dx + 28, y0 - 104); ctx.lineTo(dx + 62, y0 - 76); ctx.fill();
        ctx.fillStyle = rgba('#ffd890', 0.85 * seg(t, 0.4 + dm * 0.15, 0.7 + dm * 0.15));
        ctx.fillRect(dx + 12, y0 - 66, 32, 42);
      }
      // the stone front
      var stone = ctx.createLinearGradient(0, y0, 0, y1);
      stone.addColorStop(0, '#cfc2a8'); stone.addColorStop(1, '#a89a80');
      ctx.fillStyle = stone; ctx.fillRect(x0, y0, x1 - x0, y1 - y0);
      ctx.fillStyle = '#b8ac94'; ctx.fillRect(x0 - 8, y0 - 6, x1 - x0 + 16, 12); ctx.fillRect(x0 - 6, 470, x1 - x0 + 12, 10);
      // two rows of tall windows, lighting up, iron balconies
      d.windows.forEach(function (w) {
        var on = seg(t, w.at, w.at + 0.3);
        ctx.fillStyle = '#2a2a3a'; ctx.fillRect(w.x, w.y, w.w, w.h);
        if (on > 0) {
          var k = on * (0.85 + 0.15 * Math.sin(t * 4 + w.at * 9));
          var g = ctx.createLinearGradient(0, w.y, 0, w.y + w.h);
          g.addColorStop(0, rgba('#ffe0a0', k)); g.addColorStop(1, rgba('#ffb060', k));
          ctx.fillStyle = g; ctx.fillRect(w.x, w.y, w.w, w.h);
          additive(ctx, function () { dot(ctx, '#ffb84a', w.x + w.w / 2, w.y + w.h / 2, 60, 0.18 * k); });
        }
        ctx.fillStyle = '#e8dcc4'; ctx.fillRect(w.x + w.w / 2 - 2, w.y, 4, w.h); ctx.fillRect(w.x, w.y + w.h * 0.4, w.w, 4);
        if (w.row === 0) {
          ctx.strokeStyle = '#1a1a1a'; ctx.lineWidth = 3;
          ctx.strokeRect(w.x - 8, w.y + w.h - 26, w.w + 16, 26);
          for (var b = 0; b < 6; b++) { ctx.beginPath(); ctx.moveTo(w.x - 8 + b * (w.w + 16) / 5, w.y + w.h - 26); ctx.lineTo(w.x - 8 + b * (w.w + 16) / 5, w.y + w.h); ctx.stroke(); }
        }
      });
      // the claret awning over the ground floor, scalloped, three gold stars
      ctx.fillStyle = '#7a1a2a';
      ctx.beginPath(); ctx.moveTo(x0 - 20, 520); ctx.lineTo(x1 + 20, 520); ctx.lineTo(x1 + 50, 580); ctx.lineTo(x0 - 50, 580); ctx.closePath(); ctx.fill();
      for (var s = 0; s < 22; s++) { ctx.beginPath(); ctx.arc(x0 - 50 + s * 40 + 20, 580, 20, 0, Math.PI); ctx.fill(); }
      ctx.fillStyle = '#5a1020'; ctx.fillRect(x0 - 50, 576, x1 - x0 + 100, 6);
      // the ground floor's windows, the diners' silhouettes in them
      for (var g2 = 0; g2 < 5; g2++) {
        var gx = x0 + 40 + g2 * 150;
        var gk = seg(t, 0.2 + g2 * 0.1, 0.6 + g2 * 0.1);
        var gg = ctx.createLinearGradient(0, 600, 0, 710);
        gg.addColorStop(0, rgba('#ffd890', gk)); gg.addColorStop(1, rgba('#ff9a50', gk));
        ctx.fillStyle = '#1a1a24'; ctx.fillRect(gx, 600, 110, 110);
        ctx.fillStyle = gg; ctx.fillRect(gx, 600, 110, 110);
        ctx.fillStyle = rgba('#3a1a10', 0.7 * gk);
        ctx.beginPath(); ctx.arc(gx + 30, 650, 14, 0, TAU); ctx.fill(); ctx.fillRect(gx + 16, 662, 28, 40);
        ctx.beginPath(); ctx.arc(gx + 80, 654, 13, 0, TAU); ctx.fill(); ctx.fillRect(gx + 67, 666, 26, 36);
        ctx.fillRect(gx + 40, 680, 30, 6);
        // chandeliers inside
        additive(ctx, function () { dot(ctx, '#fff0c0', gx + 55, 615, 30, 0.5 * gk); });
      }
    }

    Intro.register('pp_chef', {
      name: NAME,
      tagline: 'Three stars, two floors, one inspector. Be where you belong.',
      accent: ACCENT,
      cues: [[0.0, 'pp_chef_rain', 0.8], [0.3, 'pp_chef_accordion', 0.6], [1.4, 'pp_chef_rain', 0.6],
             [2.5, 'pp_chef_cloche', 0.9], [3.15, 'pp_chef_star', 0.7], [3.4, 'pp_chef_star', 0.7],
             [3.65, 'pp_chef_star', 0.8], [4.5, 'pp_hmm', 0.8]],
      shakes: [[2.5, 2, 0.2]],
      tagY: 640, tagAt: 4.8,
      setup: function (r) {
        var d = { rain: [], windows: [], lights: [], lamps: [], roofs: [], steam: [], ripples: [] };
        for (var i = 0; i < 260; i++) d.rain.push({ x: between(r, -200, VW + 200), y: between(r, -100, VH), v: between(r, 900, 1400), l: between(r, 14, 30) });
        for (var row = 0; row < 2; row++) {
          for (var c = 0; c < 7; c++) d.windows.push({ x: 160 + c * 104, y: row ? 380 : 318, w: 46, h: row ? 80 : 64, row: row, at: between(r, 0.2, 2.2) });
        }
        // lights up the tower's legs, its body and its spire
        for (var h = 0; h < 46; h++) {
          var y = 640 - h * 12, k = h / 46;
          var w = h < 18 ? lerp(120, 34, h / 18) : (h < 28 ? lerp(34, 22, (h - 18) / 10) : lerp(22, 2, (h - 28) / 18));
          d.lights.push([1270 - w, y], [1270 + w, y]);
        }
        for (var a = 0; a <= 10; a++) {
          var ang = a / 10 * Math.PI;
          d.lights.push([1270 + Math.cos(ang) * 70, 640 - Math.sin(ang) * 120]);
        }
        for (var rf = 0; rf < 24; rf++) d.roofs.push({ x: rf * 70 - 20, w: between(r, 50, 110), h: between(r, 30, 90), ch: r() > 0.4 });
        for (var lp = 0; lp < 5; lp++) d.lamps.push({ x: 60 + lp * 260 + (lp > 2 ? 140 : 0) });
        for (var s = 0; s < 14; s++) d.steam.push({ a: between(r, -0.6, 0.6), v: between(r, 50, 110), p: between(r, 0, 1), s: between(r, 20, 50) });
        for (var rp = 0; rp < 10; rp++) d.ripples.push({ x: between(r, 0, VW), y: between(r, 760, 890), p: between(r, 0, 1) });
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#121830'); sky.addColorStop(0.45, '#3a3254'); sky.addColorStop(0.72, '#8a6070');
        sky.addColorStop(1, '#2a2a40');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        // low cloud drifting, lit from below by the city
        for (var c = 0; c < 7; c++) {
          var cx = ((c * 260 + t * 18) % (VW + 400)) - 200;
          var cg = ctx.createRadialGradient(cx, 120 + (c % 3) * 40, 20, cx, 120 + (c % 3) * 40, 260);
          cg.addColorStop(0, 'rgba(120,100,130,0.35)'); cg.addColorStop(1, 'rgba(120,100,130,0)');
          ctx.fillStyle = cg; ctx.fillRect(cx - 260, 0, 520, 360);
        }
        // the city's roofs far off, then the tower
        ctx.fillStyle = '#2a2a40';
        d.roofs.forEach(function (rf) {
          ctx.fillRect(rf.x, 640 - rf.h, rf.w, rf.h + 40);
          ctx.beginPath(); ctx.moveTo(rf.x - 4, 640 - rf.h); ctx.lineTo(rf.x + rf.w / 2, 640 - rf.h - 22); ctx.lineTo(rf.x + rf.w + 4, 640 - rf.h); ctx.fill();
          if (rf.ch) ctx.fillRect(rf.x + rf.w * 0.7, 640 - rf.h - 34, 10, 20);
        });
        tower(ctx, t, d);
        // the Seine, with the lights drawn down it
        var river = ctx.createLinearGradient(0, 720, 0, VH);
        river.addColorStop(0, '#1a2440'); river.addColorStop(1, '#0a1020');
        ctx.fillStyle = river; ctx.fillRect(0, 720, VW, VH - 720);
        additive(ctx, function () {
          for (var i = 0; i < 14; i++) {
            var wob = Math.sin(t * 2.2 + i) * 14;
            ctx.fillStyle = rgba('#ffcc66', 0.32 - i * 0.02);
            ctx.fillRect(1250 + wob - (40 - i * 2), 730 + i * 11, 80 - i * 4, 4);
            ctx.fillStyle = rgba('#ffb060', 0.22 - i * 0.014);
            ctx.fillRect(420 + wob * 1.5 - (160 - i * 6), 730 + i * 11, 320 - i * 12, 3);
          }
        });
        d.ripples.forEach(function (rp) {
          var k = (t * 0.8 + rp.p) % 1;
          ctx.strokeStyle = rgba('#c8d8e8', 0.4 * (1 - k)); ctx.lineWidth = 1.5;
          ctx.beginPath(); ctx.ellipse(rp.x, rp.y, 4 + k * 26, 1 + k * 5, 0, 0, TAU); ctx.stroke();
        });
        // a tour boat gliding across
        var bxp = lerp(1700, -300, (t / 7.1));
        ctx.fillStyle = '#e8e8e8'; ctx.fillRect(bxp, 742, 260, 22);
        ctx.fillStyle = rgba('#d8f0ff', 0.5); ctx.fillRect(bxp + 30, 724, 190, 18);
        ctx.fillStyle = '#ffe8b0';
        for (var bw = 0; bw < 10; bw++) ctx.fillRect(bxp + 36 + bw * 18, 728, 8, 10);
        facade(ctx, t, d);
        // the quay's lamps and their haloes in the rain
        d.lamps.forEach(function (L) {
          ctx.fillStyle = '#1a1a1a'; ctx.fillRect(L.x - 3, 560, 6, 160);
          ctx.fillRect(L.x - 14, 556, 28, 6);
          ctx.fillStyle = '#ffe8b0'; ctx.fillRect(L.x - 10, 530, 20, 26);
          additive(ctx, function () { dot(ctx, '#ffd890', L.x, 543, 90, 0.35); });
        });
        // the rain over all of it
        ctx.strokeStyle = 'rgba(200,210,230,0.28)'; ctx.lineWidth = 1.4;
        ctx.beginPath();
        d.rain.forEach(function (r) {
          var y = (r.y + t * r.v) % (VH + 100) - 50, x = r.x - (y * 0.18);
          ctx.moveTo(x, y); ctx.lineTo(x - r.l * 0.18, y + r.l);
        });
        ctx.stroke();
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase();
        // the waiter walks in with the cloche, stops, and lifts it
        var walk = outCubic(seg(t, 0.4, 2.2));
        var wx = lerp(-120, 1020, walk), wy = 720;
        var lift = seg(t, 2.4, 2.9);
        ctx.save();
        ctx.translate(wx, wy);
        var step = walk < 1 ? Math.sin(t * 9) * 8 : 0;
        // legs, apron, waistcoat, arms, head
        ctx.fillStyle = '#1c1c20';
        ctx.fillRect(-26, -10 - Math.max(0, step), 20, 70); ctx.fillRect(6, -10 - Math.max(0, -step), 20, 70);
        ctx.fillStyle = '#f6f6f2'; ctx.fillRect(-30, -40, 60, 90);
        ctx.fillStyle = '#1c1c20'; ctx.fillRect(-30, -120, 60, 84);
        ctx.fillStyle = '#f6f6f2'; ctx.fillRect(-8, -120, 16, 40);
        ctx.fillStyle = '#1c1c20'; ctx.fillRect(-12, -118, 24, 7);
        ctx.fillStyle = '#e8c8a0'; ctx.fillRect(-22, -170, 44, 46);
        ctx.fillStyle = '#2a1a10'; ctx.fillRect(-24, -176, 48, 14);
        ctx.fillStyle = '#1a1a1a'; ctx.fillRect(-10, -152, 6, 7); ctx.fillRect(6, -152, 6, 7);
        ctx.fillRect(-12, -138, 24, 4);
        // the arm up, the tray, the cloche
        ctx.fillStyle = '#f6f6f2'; ctx.fillRect(30, -190, 18, 80);
        ctx.fillStyle = '#c8ccd2'; ctx.fillRect(-10, -200, 120, 10);
        if (lift < 1) {
          var ly = -200 - lift * 200, lx = 50 + lift * 120;
          ctx.fillStyle = '#e0e4ea';
          ctx.beginPath(); ctx.ellipse(lx, ly, 56, 48, 0, Math.PI, TAU); ctx.fill();
          ctx.fillStyle = '#ffffff'; ctx.fillRect(lx - 30, ly - 30, 12, 20);
          ctx.beginPath(); ctx.arc(lx, ly - 52, 8, 0, TAU); ctx.fill();
        }
        ctx.restore();
        if (lift > 0) {
          // light and steam pour off the plate, and the name rises out of it
          var ox = wx + 50, oy = wy - 210;
          additive(ctx, function () {
            dot(ctx, '#fff0c0', ox, oy, 260 * lift, 0.7 * (1 - seg(t, 4.0, 5.6) * 0.6));
            for (var s = 0; s < d.steam.length; s++) {
              var st = d.steam[s], k = (t * 0.6 + st.p) % 1;
              dot(ctx, '#ffffff', ox + Math.sin(st.a + t) * 30 + st.a * k * 160, oy - k * st.v * 3, st.s * (0.5 + k), 0.18 * (1 - k) * lift);
            }
          });
          var rise = outBack(seg(t, 2.6, 3.4), 1.3);
          var cardW = 1000, cardH = 200, cy = lerp(oy, 300, rise), cx = lerp(ox, 800, rise), sc = lerp(0.1, 1, rise);
          ctx.save();
          ctx.translate(cx, cy); ctx.scale(sc, sc);
          ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.fillRect(-cardW / 2 + 10, -cardH / 2 + 14, cardW, cardH);
          ctx.fillStyle = '#f6efdc'; ctx.fillRect(-cardW / 2, -cardH / 2, cardW, cardH);
          ctx.strokeStyle = '#b8862a'; ctx.lineWidth = 6; ctx.strokeRect(-cardW / 2 + 14, -cardH / 2 + 14, cardW - 28, cardH - 28);
          ctx.lineWidth = 2; ctx.strokeRect(-cardW / 2 + 26, -cardH / 2 + 26, cardW - 52, cardH - 52);
          var size = fitSize(ctx, name, 'bold #px Georgia, serif', 104, cardW - 140, 0.05);
          ctx.font = 'bold ' + size + 'px Georgia, serif';
          ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillStyle = 'rgba(80,20,30,0.25)'; ctx.fillText(name, 3, 6);
          var gold = ctx.createLinearGradient(-cardW / 2, 0, cardW / 2, 0);
          gold.addColorStop(0, '#7a1a2a'); gold.addColorStop(0.5, '#a8242e'); gold.addColorStop(1, '#7a1a2a');
          ctx.fillStyle = gold; ctx.fillText(name, 0, 6);
          ctx.restore();
          // three stars pop in over the card, one at a time
          for (var k2 = 0; k2 < 3; k2++) {
            var pop = outBack(seg(t, 3.1 + k2 * 0.25, 3.45 + k2 * 0.25), 2.2);
            if (pop <= 0) continue;
            var sx = 800 + (k2 - 1) * 90, sy = 300 - 152;
            ctx.save(); ctx.translate(sx, sy); ctx.scale(pop, pop); ctx.rotate((1 - pop) * 2);
            ctx.fillStyle = '#f2c230'; ctx.beginPath();
            for (var p = 0; p < 10; p++) {
              var rr = p % 2 ? 16 : 38, ang = p / 10 * TAU - Math.PI / 2;
              if (p === 0) ctx.moveTo(Math.cos(ang) * rr, Math.sin(ang) * rr); else ctx.lineTo(Math.cos(ang) * rr, Math.sin(ang) * rr);
            }
            ctx.closePath(); ctx.fill();
            ctx.strokeStyle = '#a8782a'; ctx.lineWidth = 3; ctx.stroke();
            ctx.restore();
            additive(ctx, function () { dot(ctx, '#fff2b0', sx, sy, 60 * pop, 0.4); });
          }
        }
        // the inspector peers in from the right, clipboard first
        var peek = outCubic(seg(t, 4.2, 4.9)) - outCubic(seg(t, 5.6, 6.2));
        if (peek > 0) {
          var ix = lerp(1720, 1430, peek), iy = 720;
          ctx.save(); ctx.translate(ix, iy);
          ctx.fillStyle = '#5a4a32';
          ctx.beginPath(); ctx.moveTo(-60, 60); ctx.lineTo(-48, -150); ctx.lineTo(48, -150); ctx.lineTo(64, 60); ctx.closePath(); ctx.fill();
          ctx.fillStyle = '#e8c8a0'; ctx.fillRect(-24, -200, 48, 52);
          ctx.fillStyle = '#3a3026'; ctx.fillRect(-46, -214, 92, 12); ctx.fillRect(-28, -246, 56, 34);
          ctx.fillStyle = '#1a1a1a'; ctx.fillRect(-14, -182, 8, 8); ctx.fillRect(6, -182, 8, 8);
          ctx.fillStyle = '#4a3a2a'; ctx.fillRect(-16, -164, 32, 6);
          ctx.fillStyle = '#8a6a44'; ctx.fillRect(-110, -120, 64, 84);
          ctx.fillStyle = '#f4f0e0'; ctx.fillRect(-104, -110, 52, 70);
          ctx.fillStyle = '#c8342a';
          for (var ln = 0; ln < 4; ln++) ctx.fillRect(-98, -100 + ln * 16, 40, 3);
          ctx.strokeStyle = '#c8ccd2'; ctx.lineWidth = 6;
          ctx.beginPath(); ctx.arc(-120, -170, 22, 0, TAU); ctx.stroke();
          ctx.fillStyle = 'rgba(200,230,255,0.35)'; ctx.beginPath(); ctx.arc(-120, -170, 19, 0, TAU); ctx.fill();
          ctx.restore();
        }
      }
    });
  }

  // ======================================================= world page
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var POPPER = { data: { parts: [
      { t: 'box', p: [0, 0, 0.5], s: [0.4, 0.5, 1.4], c: '#3a8ad8' },
      { t: 'cyl', p: [0, 0.05, 1.3], s: [0.34, 0.5, 0.34], c: '#f2c230', r: [Math.PI / 2, 0, 0] },
      { t: 'sph', p: [0, 0.38, 0.3], s: [0.4, 0.4, 0.4], c: '#f07aa8' }] } };
    function eyes(h, front, gap) {
      gap = gap || 0.4;
      return [{ t: 'sph', p: [-gap, h, front], s: [0.5, 0.5, 0.2], c: '#ffffff' },
              { t: 'sph', p: [gap, h, front], s: [0.5, 0.5, 0.2], c: '#ffffff' },
              { t: 'sph', p: [-gap + 0.08, h - 0.05, front + 0.1], s: [0.22, 0.22, 0.1], c: '#1a1a1a' },
              { t: 'sph', p: [gap + 0.08, h - 0.05, front + 0.1], s: [0.22, 0.22, 0.1], c: '#1a1a1a' }];
    }
    function pan(k, x, y, z, hider, copper) {
      var c = copper ? '#c8733a' : '#3a3a40';
      var parts = [{ t: 'cyl', p: [0, 0.35, 0], s: [1.8, 0.7, 1.8], c: c, m: 'metal' },
                   { t: 'cyl', p: [0, 0.72, 0], s: [1.86, 0.06, 1.86], c: '#e8a868', m: 'metal' },
                   { t: 'box', p: [0, 0.5, 1.6], s: [0.24, 0.16, 1.6], c: '#2a2a2e' }];
      if (hider) parts = parts.concat(eyes(0.45, 0.92, 0.36));
      k.attach(x, y, z, 0, parts);
    }
    Thumbs.registerWorld('pp_chef', {
      sky: { top: '#1c2438', horizon: '#7a6a80', sun: [0.4, 0.5, 0.6], clouds: 0.6, tint: '#ffd8b0' },
      camera: [[9, 10.5, 17], [-5, 4.2, -10], 52],
      build: function (parts, k) {
        k.box([0, -0.25, 0], [60, 0.5, 50], '#c8ccc8', { dec: 'tiles', dw: 1 });
        k.box([0, 12, -21], [60, 24, 1.2], '#eef0ee');
        k.box([-29, 12, 0], [1.2, 24, 50], '#e4e8e4');
        // a band of tiles behind the range
        k.box([-6, 6.2, -20.3], [32, 6.4, 0.2], '#ffffff', { dec: 'tiles' });
        k.box([0, 24.2, 0], [60, 0.4, 50], '#d8dcd8');
        // the range along the back wall: ovens, the steel shelf, the hood
        k.box([-6, 1.5, -18.6], [30, 3.0, 3.6], '#3a3a40', { m: 'metal' });
        k.box([-6, 3.1, -18.6], [30, 0.2, 3.6], '#2a2a2e', { m: 'metal' });
        for (var o = 0; o < 6; o++) {
          k.box([-18.5 + o * 5, 1.3, -16.76], [4.2, 1.6, 0.06], '#5a5a62', { m: 'metal' });
          k.box([-18.5 + o * 5, 2.4, -16.7], [3.6, 0.16, 0.14], '#c8ccd2', { m: 'metal' });
        }
        k.box([-6, 9.6, -18.4], [32, 2.4, 4.6], '#b8bcc2', { m: 'metal' });
        k.box([-6, 6.4, -20.0], [30, 0.2, 1.0], '#c8ccd2', { m: 'metal' });
        // copper pans hanging from the rail
        for (var h = 0; h < 7; h++) {
          k.shape('cyl', [-16 + h * 3.4, 7.8, -19.6], [0.06, 1.6, 0.06], '#2a2a2a');
          k.shape('cyl', [-16 + h * 3.4, 6.6, -19.4], [1.6 + (h % 3) * 0.4, 0.2, 1.6 + (h % 3) * 0.4], '#c8733a', { m: 'metal', r: [1.4, 0, 0] });
        }
        // pans on the range, flames under one; one pan is looking at you
        pan(k, -14, 3.2, -18.6, false, true);
        pan(k, -8, 3.2, -18.6, false, false);
        pan(k, -2, 3.2, -18.6, true, true);
        pan(k, 4, 3.2, -18.6, false, true);
        k.shape('cone', [-8, 5.4, -18.6], [1.8, 2.8, 1.8], '#ff7a2a', { m: 'neon' });
        k.shape('cone', [-8, 5.1, -18.6], [1.1, 2.0, 1.1], '#ffd23a', { m: 'neon' });
        // the pastry bench to one side: a gateau, macarons, a croquembouche
        k.box([11, 2.9, 1], [9, 0.3, 4], '#c8ccd2', { m: 'metal' });
        [7, 15].forEach(function (lx) { k.box([lx, 1.4, 1], [0.4, 2.8, 3.6], '#a8acb2', { m: 'metal' }); });
        k.attach(8.4, 3.05, 1, 0, [{ t: 'cyl', p: [0, 0.6, 0], s: [2.2, 1.2, 2.2], c: '#f4e0e8' },
                                   { t: 'cyl', p: [0, 1.5, 0], s: [1.5, 0.8, 1.5], c: '#f8f0f4' },
                                   { t: 'sph', p: [0, 2.1, 0], s: [0.5, 0.5, 0.5], c: '#c8243a' }]);
        k.attach(12.2, 3.05, 1.4, 0, [{ t: 'cone', p: [0, 1.6, 0], s: [2.2, 3.2, 2.2], c: '#d89a4a' },
                                      { t: 'sph', p: [0, 3.3, 0], s: [0.4, 0.4, 0.4], c: '#f4ecd8' }]);
        ['#f4a8c0', '#a8e0b0', '#f8e08a', '#c8a8f0', '#f4a8c0', '#a8e0b0'].forEach(function (c, i) {
          k.shape('cyl', [13.6 + (i % 3) * 0.7, 3.25 + Math.floor(i / 3) * 0.5, 0.4 + Math.floor(i / 3) * 0.3], [0.7, 0.45, 0.7], c);
        });
        // a cook at the range, toque high
        k.player(-11, -14.5, Math.PI, { anim: 'idle', time: 0.2, holding: null,
                                        wear: [{ t: 'box', p: [0, 3, 0], s: [2.1, 2.1, 1.1], c: '#f6f6f2' },
                                               { t: 'cyl', p: [0, 6.2, 0], s: [1.3, 1.3, 1.3], c: '#ffffff' },
                                               { t: 'sph', p: [0, 7.0, 0], s: [1.7, 0.9, 1.7], c: '#ffffff' }] });
        // a seeker squints at the wrong pan; the inspector checks his list
        k.player(-3, 8, 0.4, { anim: 'idle', time: 0.3, holding: POPPER, pitch: -0.3,
                               wear: [{ t: 'box', p: [0, 5.3, 0], s: [2.32, 0.5, 2.32], c: '#3a8ad8' }] });
        k.player(9, 6, -0.7, { anim: 'idle', time: 0.8, holding: null,
                               wear: [{ t: 'box', p: [0, 2.6, 0], s: [2.3, 3.4, 1.3], c: '#8a6a44' },
                                      { t: 'cyl', p: [0, 5.75, 0], s: [2.4, 0.16, 2.4], c: '#3a3026' },
                                      { t: 'cyl', p: [0, 6.2, 0], s: [1.4, 0.8, 1.4], c: '#3a3026' },
                                      { t: 'box', p: [-1.2, 3.2, 1.0], s: [1.2, 1.6, 0.1], c: '#f4f0e0' }] });
      }
    });
  }
})(window);
