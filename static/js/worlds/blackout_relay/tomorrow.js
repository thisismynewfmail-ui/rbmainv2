/* The Tomorrow Fair -- the decals, sounds, moving scenery, arrival scene and
   world-page picture of the Blackout Relay's world's-fair-at-night map
   (app/game/maps/relay/tomorrow.py).

   The rig kinds:
     tomorrow_progress     the carousel of progress turning in the saucer's
                           ring, a scene a stop, the chime as it moves on
     tomorrow_antenna      the radar dish turning on the saucer's roof
     tomorrow_restaurant   the needle's turning restaurant, its lift
                           capsules running up and down the shaft
     tomorrow_globe        the steel globe in its pool, its three orbits
     tomorrow_jets         dancing fountain jets in a ring, changing step
     tomorrow_lagoon       the Lagoon of Nations' fountain show -- and its
                           finale, in the scorer's colour, for a capture
     tomorrow_band         the band in the bandshell, the light show
     tomorrow_darkride     the dark ride's pods gliding down the tunnel
     tomorrow_monorail     the trains round the monorail's loop
     tomorrow_skyride      the skyride's gondolas on their cables
     tomorrow_mover        the people mover's cars shuttling along its rail
     tomorrow_searchlight  searchlights raking the night
     tomorrow_fireworks    fireworks -- and a barrage in the team's colour
                           for a capture
     tomorrow_jetpack      the jetpack man, looping over the fair, who now
                           and then lands on the saucer's roof to wave
                           (easter egg)
     tomorrow_tomo         Tomo the robot, who turns to look at you, waves,
                           and salutes a capture (easter egg)
     tomorrow_picturephone the picturephone on the booths' roof: a face
                           that watches you, rings, smiles and waves
                           (easter egg)
     tomorrow_capsule      the time capsule: stand on its plaque and it
                           rises, opens and shows you what 1964 packed for
                           the year 6939 (easter egg)
     tomorrow_lander       the lunar module, whose top half lifts off now
                           and then and comes back down (easter egg)
     tomorrow_starburst    a spinning starburst sign, its bulbs chasing
     tomorrow_atom         the atom wheeling over its pavilion
     tomorrow_planet       Mars or Neptune hung over its pavilion, pulsing
                           when the flag under it is gone
     tomorrow_orbiter      the Astro-Orbiter's rockets wheeling
     tomorrow_tyre         the giant tyre turning, its gondolas
     tomorrow_beam         the Tower of Light's beam into the night
     tomorrow_orrery       the planetarium garden's orrery
     tomorrow_turntable    the car of tomorrow turning on its table
     tomorrow_nations      the nations' flags along the avenue
     tomorrow_balloons     the balloon man, and the balloon that gets away
     tomorrow_crowd        fairgoers strolling */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var TURQ = '#2ad4c8', ORANGE = '#ff8a2a', PINK = '#ff5aa8', YELLOW = '#ffd23a';
  var CHROME = '#c8d0d8', WHITE = '#f4f6f8', NAVY = '#18204a';
  var NEONS = [TURQ, PINK, YELLOW, ORANGE];
  var TEAM = { red: '#c4281c', blue: '#0d69ac' };
  var TEAM_NEON = { red: '#ff6a54', blue: '#63c0ff' };

  // ================================================================ decals
  var T = global.Textures;
  if (T && T.registerPainter) {
    // the dark ride's dioramas: the city of tomorrow at night
    T.registerPainter('tomorrow_city', function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, '#0a0e30'); g.addColorStop(0.7, '#2a1e5a'); g.addColorStop(1, '#4a2a6a');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#fff6e0';
      for (var s = 0; s < 30; s++) ctx.fillRect((s * 37) % 128, (s * 23) % 50, 1.5, 1.5);
      ctx.fillStyle = '#e8ecf0'; ctx.beginPath(); ctx.arc(100, 22, 9, 0, Math.PI * 2); ctx.fill();
      var towers = [[4, 60, 14], [20, 38, 12], [34, 70, 16], [52, 30, 10], [64, 52, 14], [80, 44, 12], [94, 66, 16], [110, 36, 14]];
      towers.forEach(function (tw, i) {
        ctx.fillStyle = ['#1e2a5a', '#26306a', '#1a2450'][i % 3];
        ctx.fillRect(tw[0], tw[1], tw[2], 128 - tw[1]);
        ctx.fillStyle = ['#2ad4c8', '#ff5aa8', '#ffd23a', '#ff8a2a'][i % 4];
        ctx.fillRect(tw[0] - 1, tw[1] - 3, tw[2] + 2, 3);
        ctx.fillStyle = '#ffe8a0';
        for (var y = tw[1] + 5; y < 120; y += 7) {
          for (var x = tw[0] + 2; x < tw[0] + tw[2] - 2; x += 4) if (((x * 7 + y * 3) % 5) < 3) ctx.fillRect(x, y, 2, 3);
        }
      });
      // a saucer house on a stalk, a monorail, flying cars
      ctx.fillStyle = '#e8ecf0'; ctx.fillRect(70, 26, 2, 30);
      ctx.beginPath(); ctx.ellipse(71, 26, 12, 4, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#2ad4c8'; ctx.fillRect(59, 26, 24, 1.5);
      ctx.fillStyle = '#c8d0d8'; ctx.fillRect(0, 84, 128, 3);
      ctx.fillStyle = '#f4f6f8'; ctx.fillRect(30, 78, 40, 6);
      ctx.fillStyle = '#5ad8ff'; ctx.fillRect(32, 79, 36, 2);
      [[16, 50, '#ff5aa8'], [96, 58, '#ffd23a'], [46, 20, '#2ad4c8']].forEach(function (c) {
        ctx.fillStyle = c[2]; ctx.beginPath(); ctx.ellipse(c[0], c[1], 5, 2, -0.2, 0, Math.PI * 2); ctx.fill();
      });
      ctx.fillStyle = '#ffd23a'; ctx.fillRect(0, 120, 128, 8);
      ctx.fillStyle = '#18204a'; for (var k = 0; k < 128; k += 16) ctx.fillRect(k, 122, 8, 4);
    });
    // the towers of the city round the fair: lit windows
    T.registerPainter('tomorrow_windows', function (ctx) {
      ctx.fillStyle = '#20284a'; ctx.fillRect(0, 0, 128, 128);
      for (var y = 4; y < 128; y += 8) {
        for (var x = 4; x < 128; x += 8) {
          var on = ((x * 13 + y * 7) % 11) < 4;
          ctx.fillStyle = on ? (((x + y) % 3) ? '#ffe6a0' : '#a8e8ff') : '#151a32';
          ctx.fillRect(x, y, 4, 5);
        }
      }
    });
    // the clock of tomorrow: a starburst face
    T.registerPainter('tomorrow_clock', function (ctx) {
      ctx.fillStyle = '#f2f2f6'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#18204a'; ctx.beginPath(); ctx.arc(64, 64, 58, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#ffd23a'; ctx.lineWidth = 4;
      for (var k = 0; k < 12; k++) {
        var a = k * Math.PI / 6;
        ctx.beginPath(); ctx.moveTo(64 + Math.cos(a) * 38, 64 + Math.sin(a) * 38);
        ctx.lineTo(64 + Math.cos(a) * 54, 64 + Math.sin(a) * 54); ctx.stroke();
      }
      ctx.strokeStyle = '#2ad4c8'; ctx.lineWidth = 6;
      ctx.beginPath(); ctx.moveTo(64, 64); ctx.lineTo(64, 26); ctx.stroke();
      ctx.strokeStyle = '#ff5aa8';
      ctx.beginPath(); ctx.moveTo(64, 64); ctx.lineTo(92, 74); ctx.stroke();
      ctx.fillStyle = '#ffd23a'; ctx.beginPath(); ctx.arc(64, 64, 6, 0, Math.PI * 2); ctx.fill();
    });
    // the pavilions' murals
    var mural = function (ctx, planet, ring, sky, word) {
      var g = ctx.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, sky[0]); g.addColorStop(1, sky[1]);
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#fff6e0';
      for (var s = 0; s < 24; s++) ctx.fillRect((s * 41) % 128, (s * 29) % 128, 1.5, 1.5);
      ctx.fillStyle = planet[0]; ctx.beginPath(); ctx.arc(40, 58, 30, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = planet[1];
      ctx.beginPath(); ctx.ellipse(32, 50, 12, 5, 0.3, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.ellipse(50, 70, 9, 4, -0.2, 0, Math.PI * 2); ctx.fill();
      if (ring) {
        ctx.strokeStyle = ring; ctx.lineWidth = 2.5;
        ctx.beginPath(); ctx.ellipse(40, 58, 46, 9, -0.25, 0, Math.PI * 2); ctx.stroke();
      }
      // a rocket climbing away on its flame
      ctx.save(); ctx.translate(96, 52); ctx.rotate(0.5);
      ctx.fillStyle = '#ffd23a'; ctx.beginPath(); ctx.moveTo(-4, 16); ctx.lineTo(0, 34); ctx.lineTo(4, 16); ctx.fill();
      ctx.fillStyle = '#f4f6f8'; ctx.fillRect(-5, -12, 10, 28);
      ctx.fillStyle = '#ff5aa8'; ctx.beginPath(); ctx.moveTo(-5, -12); ctx.lineTo(0, -24); ctx.lineTo(5, -12); ctx.fill();
      ctx.fillRect(-9, 8, 4, 8); ctx.fillRect(5, 8, 4, 8);
      ctx.restore();
      ctx.fillStyle = '#f4f6f8'; ctx.font = 'bold 16px Verdana, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(word, 64, 118);
      ctx.strokeStyle = '#ffd23a'; ctx.lineWidth = 4; ctx.strokeRect(2, 2, 124, 124);
    };
    T.registerPainter('tomorrow_mars', function (ctx) {
      mural(ctx, ['#c8502a', '#8a2a1a'], '', ['#2a0e1a', '#6a2a1a'], 'MARS');
    });
    T.registerPainter('tomorrow_neptune', function (ctx) {
      mural(ctx, ['#3a6ad8', '#2a3a8a'], '#9fd8ff', ['#081a3a', '#1a4a7a'], 'NEPTUNE');
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    GA.register('br_tomorrow_chime', function (vol) {
      [784, 988, 1175, 1568].forEach(function (f, i) {
        this.later(i * 130, function () { this.tone({ type: 'sine', freq: f, dur: 0.6, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('br_tomorrow_whoosh', function (vol) {
      this.noise({ filter: 'bandpass', freq: 400, freqEnd: 1800, dur: 0.5, gain: 0.08 * vol });
      this.later(300, function () { this.noise({ filter: 'bandpass', freq: 1800, freqEnd: 300, dur: 0.7, gain: 0.07 * vol }); });
      this.tone({ type: 'sawtooth', freq: 90, freqEnd: 140, dur: 1.0, gain: 0.02 * vol });
    });
    GA.register('br_tomorrow_beep', function (vol) {
      this.tone({ type: 'square', freq: 880, dur: 0.08, gain: 0.03 * vol });
      this.later(110, function () { this.tone({ type: 'square', freq: 1320, dur: 0.1, gain: 0.03 * vol }); });
      this.later(240, function () { this.tone({ type: 'square', freq: 990, dur: 0.12, gain: 0.025 * vol }); });
    });
    GA.register('br_tomorrow_fanfare', function (vol) {
      [523, 659, 784, 1047].forEach(function (f, i) {
        this.later(i * 120, function () {
          this.tone({ type: 'sawtooth', freq: f, dur: i === 3 ? 0.7 : 0.16, gain: 0.04 * vol });
          this.tone({ type: 'square', freq: f / 2, dur: i === 3 ? 0.7 : 0.16, gain: 0.015 * vol });
        });
      }, this);
    });
    GA.register('br_tomorrow_boom', function (vol) {
      this.noise({ filter: 'lowpass', freq: 400, freqEnd: 90, dur: 0.9, gain: 0.12 * vol });
      this.tone({ type: 'sine', freq: 70, freqEnd: 40, dur: 0.6, gain: 0.08 * vol });
      this.later(250, function () {
        for (var i = 0; i < 6; i++) {
          this.later(i * 70, function () { this.noise({ filter: 'highpass', freq: 3000, dur: 0.05, gain: 0.03 * vol }); });
        }
      });
    });
    GA.register('br_tomorrow_jet', function (vol) {
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 900, dur: 1.2, gain: 0.05 * vol });
      this.tone({ type: 'sawtooth', freq: 110, freqEnd: 130, dur: 1.2, gain: 0.015 * vol });
    });
    GA.register('br_tomorrow_ring', function (vol) {
      for (var i = 0; i < 2; i++) {
        this.later(i * 450, function () {
          this.tone({ type: 'square', freq: 1400, dur: 0.3, gain: 0.025 * vol });
          this.tone({ type: 'square', freq: 1750, dur: 0.3, gain: 0.02 * vol });
        });
      }
    });
    GA.register('br_tomorrow_splash', function (vol) {
      this.noise({ filter: 'highpass', freq: 1800, freqEnd: 1200, dur: 1.2, gain: 0.025 * vol });
    });
    GA.register('br_tomorrow_band', function (vol) {
      var notes = [392, 494, 587, 523, 494, 440, 392];
      notes.forEach(function (f, i) {
        this.later(i * 160, function () {
          this.tone({ type: 'triangle', freq: f, dur: 0.18, gain: 0.04 * vol });
          this.tone({ type: 'sine', freq: f / 2, dur: 0.18, gain: 0.03 * vol });
        });
      }, this);
      this.noise({ filter: 'highpass', freq: 6000, dur: 0.05, gain: 0.02 * vol });
    });
    GA.register('br_tomorrow_launch', function (vol) {
      this.noise({ filter: 'lowpass', freq: 600, freqEnd: 1200, dur: 2.0, gain: 0.08 * vol });
      this.tone({ type: 'sawtooth', freq: 60, freqEnd: 90, dur: 2.0, gain: 0.03 * vol });
    });
    GA.register('br_tomorrow_projector', function (vol) {
      for (var i = 0; i < 10; i++) {
        this.later(i * 80, function () { this.noise({ filter: 'bandpass', freq: 2200, dur: 0.03, gain: 0.03 * vol }); });
      }
      this.tone({ type: 'sine', freq: 1000, dur: 0.12, gain: 0.03 * vol });
    });
    GA.register('br_tomorrow_swoosh', function (vol) {
      this.noise({ filter: 'bandpass', freq: 300, freqEnd: 3000, dur: 0.45, gain: 0.09 * vol });
    });
    GA.register('br_tomorrow_neon', function (vol) {
      this.tone({ type: 'sawtooth', freq: 120, dur: 0.5, gain: 0.03 * vol });
      this.noise({ filter: 'highpass', freq: 5000, dur: 0.08, gain: 0.04 * vol });
      this.later(140, function () { this.noise({ filter: 'highpass', freq: 5000, dur: 0.05, gain: 0.03 * vol }); });
    });
    GA.register('br_tomorrow_theremin', function (vol) {
      this.tone({ type: 'sine', freq: 520, freqEnd: 880, dur: 0.9, gain: 0.06 * vol });
      this.later(800, function () { this.tone({ type: 'sine', freq: 880, freqEnd: 660, dur: 0.9, gain: 0.05 * vol }); });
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
    var nearest = function (ctx, p, range) {
      var list = ctx.players ? ctx.players() : [];
      var best = null, bd = range;
      for (var i = 0; i < list.length; i++) {
        if (!list[i].pos) continue;
        var d = dist(list[i].pos, p);
        if (d < bd) { bd = d; best = list[i]; }
      }
      return best;
    };
    /* The fair's people -- the families in the carousel of progress, the
       band, the riders in the dark ride, the skyride and the people mover,
       the jetpack man, the balloon seller, the fairgoers strolling the
       avenue -- are the shared mannequins (static/js/game/mannequin.js,
       through RelayFolk in blackout_relay_rigs.js), in the hats of 1964. */
    var folk = function () { return global.Mannequin && global.RelayFolk ? global.RelayFolk : null; };
    var person = function (pen, f, o, fine) { var F = folk(); return F ? F.person(pen, f, o, fine) : null; };
    // a balloon on its string, held up from the hand
    var balloon = function (c) {
      return function (pen, h, o) {
        var sway = Math.sin((o.t || 0) * 1.3 + (o.seed || 0)) * 0.3;
        pen.part(h, 'cyl', [sway * 0.5, 1.6, 0.2], [0.05, 3.2, 0.05], '#e8e8e8', { rz: -sway * 0.3 });
        pen.part(h, 'balloon', [sway, 3.9, 0.2], [1.6, 2.0, 1.6], c);
      };
    };
    // a ring of rods in f's x-z plane
    var ring = function (pen, f, R, n, w, c, o) {
      var prev = point(f, [R, 0, 0]);
      for (var i = 1; i <= n; i++) {
        var a = i * TAU / n;
        var p = point(f, [Math.cos(a) * R, 0, Math.sin(a) * R]);
        pen.rod(prev, p, w, c, o);
        prev = p;
      }
    };

    // ------------------------------------------------ the saucer's rigs
    Rigs.register('tomorrow_antenna', function (spec) {
      var me = { radius: 260, at: spec.p, kind: 'tomorrow_antenna' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        pen.part(f, 'cyl', [0, 1.5, 0], [0.9, 3.0, 0.9], CHROME, { m: 'metal' });
        var head = child(f, [0, 3.2, 0], 0, t * 0.6, 0);
        pen.part(head, 'box', [0, 0, 0], [1.8, 0.7, 1.8], '#8a929c', { m: 'metal' });
        var dish = child(head, [0, 1.2, 0.3], 1.0, 0, 0);
        pen.part(dish, 'bowl', [0, 0, 0], [5.4, 1.5, 5.4], '#e8ecf0', { m: 'metal' });
        pen.rod(point(dish, [0, 0.3, 0]), point(dish, [0, 2.8, 0]), 0.18, CHROME);
        pen.part(dish, 'sph', [0, 2.9, 0], [0.5, 0.5, 0.5], TURQ, { m: 'neon' });
        var blink = (t % 1.6) < 0.25;
        pen.part(f, 'sph', [2.0, 0.5, 2.0], [0.7, 0.7, 0.7], blink ? '#ff3a2a' : '#4a1410', blink ? { m: 'neon' } : null);
        pen.part(f, 'sph', [-2.0, 0.5, -2.0], [0.7, 0.7, 0.7], !blink ? '#ff3a2a' : '#4a1410', !blink ? { m: 'neon' } : null);
      };
      return me;
    });

    var ERAS = [
      { wall: '#8a5a3a', floor: '#6a4a2a', glow: '#ffd890', prop: 'lamp' },
      { wall: '#7a8a5a', floor: '#5a6a3a', glow: '#ffe8b0', prop: 'radio' },
      { wall: '#5a7a9a', floor: '#3a5a7a', glow: '#a8e8ff', prop: 'tv' },
      { wall: '#e8a0b8', floor: '#b86a8a', glow: '#ff5aa8', prop: 'kitchen' },
      { wall: '#4ac8c0', floor: '#2a8a86', glow: '#2ad4c8', prop: 'robot' },
      { wall: '#2a2a5a', floor: '#1a1a3a', glow: '#ffd23a', prop: 'stars' }
    ];
    var ERA_FOLK = [{ hat: 'bowler', c: '#2a2420' }, { hat: 'boater', c: '#e8d49a' }, { hat: 'fedora', c: '#4a4038' },
                    { hat: null, kit: [{ k: 'apron', c: '#ff9ac8' }] }, { hat: 'cap', c: '#2ad4c8' },
                    { hat: function (pen, top, o) { var F = folk(); if (F) F.HATS.bubble(pen, top, o); }, c: '#c8d0d8' }];
    Rigs.register('tomorrow_progress', function (spec, ctx) {
      var R = spec.r || 12;
      var me = { radius: 120, at: spec.p, kind: 'tomorrow_progress', stop: -1 };
      var turn = function (t) {
        var k = Math.floor(t / 20), into = t - k * 20;
        return (k + smooth(into / 4)) * TAU / 6;
      };
      me.update = function (dt, t) {
        var k = Math.floor(t / 20);
        if (k !== me.stop) {
          me.stop = k;
          if (near(ctx, spec.p, 50) && ctx.sound) ctx.sound('br_tomorrow_chime', spec.p, 0.6);
        }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        pen.part(f, 'cyl', [0, 0.2, 0], [R * 2, 0.4, R * 2], '#3a4058');
        var drum = child(f, [0, 0, 0], 0, turn(t), 0);
        for (var k = 0; k < 6; k++) {
          var e = ERAS[k];
          var s = child(drum, [0, 0, 0], 0, k * TAU / 6, 0);
          pen.part(s, 'box', [0, 0.7, R * 0.6], [R * 0.95, 0.6, R * 0.72], e.floor);
          pen.part(child(s, [0, 0, 0], 0, TAU / 12, 0), 'box', [0, 4.2, R * 0.58], [0.3, 7.0, R * 0.8], WHITE);
          pen.part(s, 'box', [0, 4.2, R * 0.2], [R * 0.9, 7.0, 0.3], e.wall);
          pen.part(s, 'box', [0, 5.0, R * 0.22], [2.4, 1.8, 0.1], e.glow, { m: 'neon', a: 0.85 });
          if (!pen.near) continue;
          // the family man of each era, talking to us across his parlour,
          // a hand going, turning now and then to the thing he is proud of
          var F = folk(), M = global.Mannequin;
          if (F) {
            var fam = child(s, [-1.4, 1.0, R * 0.62], 0, 0.15, 0);
            var era = ERA_FOLK[k];
            var o = M.merge(M.idle(t, k), M.talk(t, k, 1), { scale: 0.7, hat: era.hat, hatColour: era.c, kit: era.kit || [], t: t });
            if (Math.sin(t * 0.5 + k * 1.7) > 0.6) o.turn = 0.7;
            person(pen, fam, o);
          }
          var pf = child(s, [2.2, 1.0, R * 0.55], 0, 0, 0);
          if (e.prop === 'lamp') {
            pen.part(pf, 'cyl', [0, 1.6, 0], [0.3, 3.2, 0.3], '#3a3a3a');
            pen.part(pf, 'sph', [0, 3.4, 0], [0.9, 0.9, 0.9], '#ffe0a0', { m: 'neon' });
          } else if (e.prop === 'radio') {
            pen.part(pf, 'box', [0, 1.0, 0], [1.4, 2.0, 0.9], '#6a4a2a');
            pen.part(pf, 'sph', [0, 1.3, 0.46], [0.6, 0.6, 0.1], '#ffd890', { m: 'neon' });
          } else if (e.prop === 'tv') {
            pen.part(pf, 'box', [0, 1.2, 0], [1.6, 1.4, 1.2], '#5a4a3a');
            pen.part(pf, 'box', [0, 1.3, 0.61], [1.2, 0.9, 0.04], Math.sin(t * 9) > 0 ? '#c8e8ff' : '#a8d0f0', { m: 'neon' });
          } else if (e.prop === 'kitchen') {
            pen.part(pf, 'box', [0, 0.8, 0], [2.0, 1.6, 1.0], '#f4f6f8');
            pen.part(pf, 'hemi', [0, 1.6, 0], [1.4, 0.8, 1.0], '#e8ecf0');
            for (var b = 0; b < 3; b++) pen.part(pf, 'box', [-0.6 + b * 0.6, 1.2, 0.51], [0.3, 0.3, 0.04], NEONS[(b + Math.floor(t * 2)) % 4], { m: 'neon' });
          } else if (e.prop === 'robot') {
            pen.part(pf, 'box', [0, 1.2, 0], [1.2, 1.6, 0.9], CHROME, { m: 'metal' });
            pen.part(pf, 'hemi', [0, 2.0, 0], [1.0, 0.8, 1.0], '#a8e8ff', { a: 0.6 });
            pen.part(pf, 'sph', [0, 2.2, 0], [0.4, 0.4, 0.4], Math.sin(t * 5) > 0 ? '#ff3a2a' : '#ffd23a', { m: 'neon' });
          } else {
            for (var st = 0; st < 5; st++) pen.part(pf, 'sph', [hash(st) * 3 - 1.5, 2 + hash(st * 3) * 3, -1], [0.3, 0.3, 0.3], '#fff6e0', { m: 'neon' });
          }
        }
        // the hub, the marquee ring, its chasing bulbs
        pen.part(f, 'cyl', [0, 5.0, 0], [5.0, 9.0, 5.0], WHITE);
        pen.part(f, 'cyl', [0, 9.6, 0], [5.6, 0.5, 5.6], PINK, { m: 'neon' });
        pen.part(f, 'cyl', [0, 9.0, 0], [R * 2 + 0.6, 0.6, R * 2 + 0.6], '#e8ecf0');
        for (var i = 0; i < 24; i++) {
          var a = i * TAU / 24;
          var on = (i + Math.floor(t * 8)) % 4 === 0;
          pen.part(f, 'sph', [Math.cos(a) * (R + 0.4), 8.5, Math.sin(a) * (R + 0.4)], [0.45, 0.45, 0.45], on ? YELLOW : '#8a7a40', on ? { m: 'neon' } : null);
        }
      };
      return me;
    });

    Rigs.register('tomorrow_restaurant', function (spec) {
      var R = spec.r || 14;
      var me = { radius: 400, at: spec.p, kind: 'tomorrow_restaurant' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        var top = child(f, [0, 0, 0], 0, t * 0.05, 0);
        pen.part(f, 'hemi', [0, -2.4, 0], [R * 1.7, 4.8, R * 1.7], '#e8ecf0', { rx: Math.PI });
        pen.part(f, 'cyl', [0, -0.3, 0], [R * 2.06, 0.5, R * 2.06], TURQ, { m: 'neon' });
        pen.part(top, 'cyl', [0, 1.0, 0], [R * 2, 2.0, R * 2], WHITE);
        pen.part(top, 'cyl', [0, 3.6, 0], [R * 1.92, 3.2, R * 1.92], '#8ad8ff', { a: 0.55, m: 'glass' });
        for (var k = 0; k < 16; k++) {
          var a = k * TAU / 16;
          pen.part(top, 'box', [Math.cos(a) * R * 0.97, 3.6, Math.sin(a) * R * 0.97], [0.4, 3.2, 0.4], CHROME, { ry: -a, m: 'metal' });
          if (pen.near && k % 2 === 0) pen.part(top, 'sph', [Math.cos(a) * R * 0.7, 3.0, Math.sin(a) * R * 0.7], [1.2, 1.2, 1.2], '#ffe8b0', { m: 'neon', a: 0.6 });
        }
        pen.part(top, 'cyl', [0, 5.7, 0], [R * 2.2, 1.0, R * 2.2], '#e8ecf0');
        pen.part(top, 'cyl', [0, 5.3, 0], [R * 2.26, 0.3, R * 2.26], PINK, { m: 'neon' });
        pen.part(top, 'cone', [0, 9.2, 0], [R * 1.0, 6.0, R * 1.0], '#e8ecf0');
        pen.rod(point(f, [0, 12, 0]), point(f, [0, 24, 0]), 0.5, CHROME);
        var blink = (t % 1.4) < 0.3;
        pen.part(f, 'sph', [0, 24.4, 0], [1.6, 1.6, 1.6], blink ? '#ff3a2a' : '#5a1410', blink ? { m: 'neon' } : null);
        // the lift capsules on the shaft
        for (var c = 0; c < 2; c++) {
          var u = Math.sin(t * 0.12 + c * Math.PI) * 0.5 + 0.5;
          var y = -66 + smooth(u) * 60;
          var side = c ? -3.3 : 3.3;
          pen.part(f, 'capsule', [side, y, 0], [2.4, 3.8, 2.4], YELLOW);
          pen.part(f, 'box', [side * 1.12, y + 0.4, 0], [0.4, 1.4, 1.6], '#a8e8ff', { m: 'neon', a: 0.8 });
        }
      };
      return me;
    });

    Rigs.register('tomorrow_globe', function (spec) {
      var R = spec.r || 16;
      var me = { radius: 400, at: spec.p, kind: 'tomorrow_globe' };
      var LAND = [[0.3, 0.2, 0.3], [0.9, 0.5, 0.25], [1.8, -0.1, 0.35], [2.6, 0.4, 0.2], [3.4, -0.4, 0.3],
                  [4.3, 0.1, 0.32], [5.2, 0.6, 0.22], [5.8, -0.6, 0.2], [1.2, -0.7, 0.18], [4.0, 0.8, 0.2]];
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        // the tripod up from the pedestal
        for (var k = 0; k < 3; k++) {
          var a = k * TAU / 3;
          pen.rod([spec.p[0] + Math.cos(a) * 2.6, spec.p[1] - 21, spec.p[2] + Math.sin(a) * 2.6],
                  [spec.p[0] + Math.cos(a) * 4.0, spec.p[1] - R + 1.2, spec.p[2] + Math.sin(a) * 4.0], 0.9, CHROME, { m: 'metal' });
        }
        var tilt = child(f, [0, 0, 0], 0.4, 0, 0);
        var g = child(tilt, [0, 0, 0], 0, t * 0.08, 0);
        pen.part(g, 'sph', [0, 0, 0], [R * 1.94, R * 1.94, R * 1.94], '#2a5a8a', { a: 0.25 });
        var segs = pen.away(spec.p) < 260 ? 20 : 12;
        for (var m = 0; m < 4; m++) ring(pen, child(g, [0, 0, 0], Math.PI / 2, m * Math.PI / 4, 0), R, segs, 0.35, CHROME, { m: 'metal' });
        for (var pl = -1; pl <= 1; pl++) {
          var lat = pl * 0.55;
          ring(pen, child(g, [0, Math.sin(lat) * R, 0], 0, 0, 0), Math.cos(lat) * R, segs, 0.35, CHROME, { m: 'metal' });
        }
        for (var l = 0; l < LAND.length; l++) {
          var L = LAND[l];
          var dir = [Math.cos(L[1]) * Math.cos(L[0]), Math.sin(L[1]), Math.cos(L[1]) * Math.sin(L[0])];
          var lf = child(child(g, [dir[0] * R, dir[1] * R, dir[2] * R], 0, Math.PI / 2 - L[0], 0), [0, 0, 0], -L[1], 0, 0);
          var w = L[2] * R;
          pen.part(lf, 'sph', [0, 0, 0], [w * 1.2, w * 0.9, 0.7], '#aab8b0', { m: 'metal' });
          pen.part(lf, 'sph', [w * 0.45, w * 0.3, 0], [w * 0.8, w * 0.6, 0.7], '#aab8b0', { m: 'metal' });
          pen.part(lf, 'sph', [-w * 0.35, -w * 0.35, 0], [w * 0.6, w * 0.7, 0.7], '#aab8b0', { m: 'metal' });
        }
        // three orbits with their satellites
        for (var o = 0; o < 3; o++) {
          var of = child(f, [0, 0, 0], 0.5 + o * 0.35, o * 2.1, 0.3 * o);
          ring(pen, of, R * (1.25 + o * 0.08), segs, 0.3, CHROME, { m: 'metal' });
          var sa = t * (0.4 + o * 0.15) + o * 2;
          var sp = point(of, [Math.cos(sa) * R * (1.25 + o * 0.08), 0, Math.sin(sa) * R * (1.25 + o * 0.08)]);
          pen.part(Rigs.frame(sp, 0, 1), 'sph', [0, 0, 0], [1.6, 1.6, 1.6], NEONS[o], { m: 'neon' });
        }
      };
      return me;
    });

    // ------------------------------------------------------- water
    Rigs.register('tomorrow_jets', function (spec, ctx) {
      var n = spec.n || 12, R = spec.r || 10, H = spec.h || 6, rz = spec.rz || 1;
      var me = { radius: R + 80, at: spec.p, kind: 'tomorrow_jets', heard: -10 };
      me.update = function (dt, t) {
        if (t - me.heard > 4 && near(ctx, spec.p, R + 25) && ctx.sound) { me.heard = t; ctx.sound('br_tomorrow_splash', spec.p, 0.8); }
      };
      me.draw = function (pen, t) {
        var step = Math.floor(t / 12) % 4;
        for (var i = 0; i < n; i++) {
          var a = i * TAU / n;
          var x = spec.p[0] + Math.cos(a) * R, z = spec.p[2] + Math.sin(a) * R * rz;
          var k;
          if (step === 0) k = 0.5 + 0.5 * Math.sin(t * 2 - i * 0.8);
          else if (step === 1) k = (i % 2) === (Math.floor(t * 1.5) % 2) ? 1 : 0.3;
          else if (step === 2) k = 0.25 + 0.75 * Math.max(0, Math.cos(a - t * 1.6));
          else k = 0.6 + 0.4 * Math.sin(t * 3);
          var hgt = H * (0.2 + 0.8 * k);
          var c = NEONS[(i + Math.floor(t / 3)) % 4];
          var lean = step === 2 ? 0.25 : 0;
          var top = [x - Math.cos(a) * hgt * lean, spec.p[1] + hgt, z - Math.sin(a) * hgt * lean * rz];
          pen.rod([x, spec.p[1], z], top, 0.55, c, { a: 0.5, m: 'neon' });
          pen.part(Rigs.frame(top, 0, 1), 'sph', [0, 0, 0], [1.4, 1.0, 1.4], '#e8f8ff', { a: 0.6 });
          if (!pen.near) continue;
          for (var d = 0; d < 2; d++) {
            var ph = (t * 1.3 + d * 0.5 + i * 0.13) % 1;
            pen.part(Rigs.frame([top[0] + Math.cos(a) * ph * 1.5, top[1] - ph * ph * hgt, top[2] + Math.sin(a) * ph * 1.5], 0, 1),
                     'sph', [0, 0, 0], [0.4, 0.5, 0.4], '#d8f4ff', { a: 0.7 });
          }
        }
      };
      return me;
    });

    Rigs.register('tomorrow_lagoon', function (spec, ctx) {
      var A = spec.area, isle = spec.isle_p || spec.p;
      var me = { radius: 200, at: spec.p, kind: 'tomorrow_lagoon', finale: -100, team: 'red', heard: -10 };
      me.event = function (kind, msg) {
        if (kind === 'flag_capture') { me.finale = Rigs.clock(); me.team = (msg && msg.team) || 'red'; }
      };
      me.update = function (dt, t) {
        if (t - me.heard > 5 && near(ctx, spec.p, 90) && ctx.sound) { me.heard = t; ctx.sound('br_tomorrow_splash', spec.p, 1.0); }
      };
      me.draw = function (pen, t) {
        var fin = t - me.finale < 14;
        var step = fin ? 4 : Math.floor(t / 10) % 4;
        var y = spec.p[1];
        var cx = (A[0] + A[1]) / 2, cz = (A[2] + A[3]) / 2, hx = (A[1] - A[0]) / 2, hz = (A[3] - A[2]) / 2;
        var colour = function (i) { return fin ? TEAM_NEON[me.team] : NEONS[(i + Math.floor(t / 2.5)) % 4]; };
        var jet = function (x, z, hgt, c, lean) {
          var top = [x + (lean ? lean[0] : 0), y + hgt, z + (lean ? lean[1] : 0)];
          pen.rod([x, y, z], top, 0.7, c, { a: 0.5, m: 'neon' });
          pen.part(Rigs.frame(top, 0, 1), 'sph', [0, 0, 0], [2.0, 1.4, 2.0], '#eaf8ff', { a: 0.55 });
        };
        var i, x, z;
        if (step === 0 || step === 4) {
          for (i = 0; i < 14; i++) {
            x = A[0] + 4 + (hx * 2 - 8) * i / 13;
            if (Math.abs(x - isle[0]) < 8) continue;
            jet(x, cz, (fin ? 16 : 6) + (fin ? 6 : 8) * (0.5 + 0.5 * Math.sin(t * 2.2 - i * 0.5)), colour(i));
          }
        }
        if (step === 1 || step === 4) {
          for (i = 0; i < 10; i++) {
            x = A[0] + 6 + (hx * 2 - 12) * i / 9;
            for (var s = -1; s <= 1; s += 2) {
              var hi = ((i + (s > 0 ? 1 : 0) + Math.floor(t * 1.2)) % 2) ? 12 : 4;
              jet(x, cz + s * hz * 0.6, fin ? 14 : hi, colour(i + s));
            }
          }
        }
        if (step === 2 || step === 4) {
          for (i = 0; i < 12; i++) {
            var a = i * TAU / 12 + t * 0.2;
            x = isle[0] + Math.cos(a) * 12; z = isle[2] + Math.sin(a) * 12;
            jet(x, z, 10 + 3 * Math.sin(t * 3 + i), colour(i), [-Math.cos(a) * 6, -Math.sin(a) * 6]);
          }
        }
        if (step === 3) {
          for (i = 0; i < 20; i++) {
            x = A[0] + 3 + (hx * 2 - 6) * hash(i * 1.7);
            z = A[2] + 3 + (hz * 2 - 6) * hash(i * 3.3);
            var ph = ((t * 0.7 + hash(i * 5.1) * 3) % 3) / 3;
            jet(x, z, 14 * Math.sin(ph * Math.PI), colour(i));
          }
        }
        // the lights under the water
        for (var l = 0; l < 5; l++) {
          var lx = A[0] + hx * 2 * (l + 0.5) / 5;
          pen.part(Rigs.frame([lx, y + 0.05, cz], 0, 1), 'sph', [0, 0, 0], [14, 0.2, hz * 1.4],
                   colour(l + 7), { m: 'neon', a: 0.18 + 0.08 * Math.sin(t * 2 + l) });
        }
        if (fin) {
          pen.part(Rigs.frame([cx, y + 10, cz], 0, 1), 'sph', [0, 0, 0], [hx * 2, 16, hz * 2], TEAM_NEON[me.team], { a: 0.12 });
        }
      };
      return me;
    });

    // ------------------------------------------------------- shows
    Rigs.register('tomorrow_band', function (spec, ctx) {
      var me = { radius: 160, at: spec.p, kind: 'tomorrow_band', heard: -10 };
      me.update = function (dt, t) {
        if (t - me.heard > 7 && near(ctx, spec.p, 70) && ctx.sound) { me.heard = t; ctx.sound('br_tomorrow_band', spec.p, 0.9); }
      };
      /* The band on the stage in boaters and bow ties, the leader out in
         front of them with his baton, back to the seats: trumpet, drums
         (sat on a stool), the upright bass, the sax, the vibes, each played
         with the hands on it, swaying on the beat. */
      var KIT = ['trumpet', 'drums', 'bass', 'sax', 'vibes'];
      var AT = [[-10, 1.5], [-5, -0.5], [0, -1.5], [5, -0.5], [10, 1.5]];
      var trumpet = function (pen, h) {
        pen.part(h, 'trumpet', [0.0, 0.0, 0.9], [0.8, 2.2, 0.8], '#e8c050', { rx: Math.PI / 2, m: 'metal' });
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, Math.PI, 1);
        var beat = Math.sin(t * 7.5);
        var F = folk(), M = global.Mannequin;
        // the leader out in front with his baton
        if (F) {
          var lead = child(f, [0, 0, 4.4], 0, Math.PI, 0);
          var lo = M.merge(M.idle(t, 1), { hold: F.PROPS.baton, t: t, nod: -0.05 + beat * 0.04, sway: Math.sin(t * 3.75) * 0.05 });
          lo.aimR = [-0.7 + Math.sin(t * 3.75) * 0.45, 1.9 + beat * 0.35, 1.3];
          lo.aimL = [0.9 + Math.sin(t * 1.9) * 0.2, 1.4 + Math.sin(t * 1.3) * 0.4, 1.2];
          F.wear(pen, person(pen, lead, lo), 'bowtie', '#1a1a1e');
        }
        // the players in a curve behind him
        for (var i = 0; i < KIT.length; i++) {
          var p = child(f, [AT[i][0], 0, AT[i][1]], 0, 0, 0);
          var inst = KIT[i];
          if (inst === 'drums') {
            pen.part(p, 'cyl', [0, 1.4, 2.6], [2.4, 1.6, 2.4], '#f4f6f8', { rx: Math.PI / 2 });
            pen.part(p, 'cyl', [1.3, 2.3, 1.6], [1.4, 0.7, 1.4], '#c4281c');
            pen.part(p, 'cyl', [1.3, 1.1, 1.6], [0.12, 2.2, 0.12], '#c8d0d8', { m: 'metal' });
            pen.part(p, 'cyl', [-1.6, 3.4 + Math.max(0, beat) * 0.2, 1.4], [1.8, 0.1, 1.8], '#e8c050', { m: 'metal' });
            pen.part(p, 'cyl', [-1.6, 1.7, 1.4], [0.12, 3.4, 0.12], '#c8d0d8', { m: 'metal' });
            pen.part(p, 'cyl', [0, 0.28, 0], [1.2, 0.55, 1.2], '#2a2a2e');
          } else if (inst === 'bass') {
            pen.part(p, 'box', [0.3, 2.6, 1.6], [1.6, 3.6, 0.8], '#8a4a2a');
            pen.rod(point(p, [0.3, 4.4, 1.6]), point(p, [0.3, 7.0, 1.6]), 0.2, '#2a1a10');
          } else if (inst === 'vibes') {
            pen.part(p, 'box', [0, 2.2, 1.9], [4.0, 0.4, 1.6], '#6a4a2a');
            for (var b = 0; b < 6; b++) pen.part(p, 'box', [-1.6 + b * 0.64, 2.5, 1.9], [0.5, 0.12, 1.4], CHROME, { m: 'metal' });
            for (var lg = -1; lg <= 1; lg += 2) pen.part(p, 'box', [lg * 1.8, 1.0, 1.9], [0.15, 2.0, 0.15], '#3a3a3a');
          }
          if (!F) continue;
          var o = M.merge(M.idle(t, i + 3), { hat: 'boater', hatColour: '#e8d49a', band: ['#c4281c', '#2a6ad8', '#2a8a4a', '#ff8a2a', '#8a5ad8'][i],
                                               t: t, nod: beat * 0.04, sway: Math.sin(t * 3.75 + i) * 0.04 });
          if (inst === 'trumpet') {
            var blow = Math.sin(t * 0.6 + i) * 0.15;
            o.lean = -0.05 - blow; o.nod = -0.1 - blow;
            o.hold = trumpet;
            o.aimR = [-0.12, 2.5, 1.35]; o.aimL = [0.22, 2.4, 1.5];
          } else if (inst === 'drums') {
            o.sit = 'chair'; o.seat = 0.55; o.lean = 0.12; o.spread = 0.15;
            o.hold = F.PROPS.stick; o.holdL = F.PROPS.stick;
            var hit = Math.max(0, beat), hit2 = Math.max(0, -beat);
            o.aimL = F.trunk([1.3, 2.5 + hit * 0.6, 1.5], o);
            o.aimR = F.trunk([-1.4, 3.3 + hit2 * 0.6, 1.4], o);
          } else if (inst === 'bass') {
            o.aimL = F.trunk([0.3, 4.6 + Math.sin(t * 1.7) * 0.3, 1.6], o);
            o.aimR = F.trunk([-0.1, 2.6 + Math.abs(beat) * 0.15, 1.15], o);
            o.turn = 0.25; o.tilt = 0.1;
          } else if (inst === 'sax') {
            var sx = function (pn, h) { pn.part(h, 'horn', [0.1, 0.1, 0.3], [0.9, 2.0, 0.9], '#e8c050', { m: 'metal', rx: -0.3 }); };
            o.hold = sx; o.tip = 0.2;
            o.aimR = [-0.1, 0.95, 1.05]; o.aimL = [0.12, 1.75, 1.0];
            o.lean = 0.08 + Math.sin(t * 0.8) * 0.06; o.nod = 0.1;
          } else {
            o.hold = F.PROPS.mallet; o.holdL = F.PROPS.mallet;
            var run = Math.sin(t * 5.5 + i);
            o.aimL = F.trunk([0.4 + run * 0.9, 2.95 + Math.max(0, beat) * 0.3, 1.45], o);
            o.aimR = F.trunk([-0.4 + run * 0.9, 2.95 + Math.max(0, -beat) * 0.3, 1.45], o);
            o.nod = 0.35;
          }
          F.wear(pen, person(pen, p, o), 'bowtie', '#1a1a1e');
        }
        // the light show: spots sweeping from the arch, lamps pulsing on it
        for (var s = 0; s < 4; s++) {
          var sa = (s - 1.5) * 0.5 + Math.sin(t * 0.7 + s) * 0.4;
          var from = point(f, [Math.sin(sa) * 20, 18 + s % 2 * 3, -4]);
          var to = point(f, [Math.sin(sa + Math.sin(t * 0.5 + s)) * 26, -3, 10 + Math.cos(t * 0.4 + s) * 4]);
          pen.rod(from, to, 2.2, NEONS[(s + Math.floor(t)) % 4], { a: 0.14, m: 'neon' });
        }
        for (var l = 0; l < 14; l++) {
          var la = Math.PI * (l + 0.5) / 14;
          var on = Math.floor(t * 4 + l) % 3 === 0;
          pen.part(f, 'sph', [Math.cos(la) * 25.2, -3 + Math.sin(la) * 25.2, -1.2], [1.0, 1.0, 1.0], on ? NEONS[l % 4] : '#5a5a6a', on ? { m: 'neon' } : null);
        }
      };
      return me;
    });

    Rigs.register('tomorrow_darkride', function (spec) {
      var x0 = spec.x0, x1 = spec.x1, span = Math.abs(x1 - x0), dir = x1 > x0 ? 1 : -1;
      var me = { radius: span / 2 + 40, at: [(x0 + x1) / 2, spec.p[1], spec.p[2]], kind: 'tomorrow_darkride' };
      me.draw = function (pen, t) {
        var n = 7;
        for (var i = 0; i < n; i++) {
          var u = ((t * 5 + i * span / n) % span + span) % span;
          var x = x0 + dir * u;
          var at = [x, spec.p[1] + 1.4, spec.p[2]];
          if (pen.away(at) > 160) continue;
          var f = Rigs.frame(at, dir > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
          var look = child(f, [0, 0, 0], 0, Math.sin(t * 0.4 + i) * 0.7, 0);
          pen.part(look, 'bowl', [0, 0, 0], [4.4, 2.6, 4.0], ['#e8ecf0', '#ff5aa8', '#2ad4c8'][i % 3]);
          pen.part(look, 'hemi', [0, 1.2, -1.2], [4.0, 2.4, 2.0], '#2a2e4a', { rx: -0.6 });
          pen.part(look, 'cyl', [0, 1.3, 0], [4.5, 0.15, 4.1], NEONS[i % 4], { m: 'neon' });
          // two riders sat side by side in the pod, a grown-up and a child,
          // looking about at the dioramas, one pointing now and then
          var F = folk(), M = global.Mannequin;
          if (F) {
            for (var rr = 0; rr < 2; rr++) {
              var sc = rr ? 0.52 : 0.64;
              var ro = M.merge(M.idle(t, i * 2 + rr), { sit: 'chair', seat: rr ? 0.9 : 0.5, scale: sc, t: t,
                                                         hat: rr ? 'cap' : 'pillbox', hatColour: rr ? NEONS[(i + 1) % 4] : PINK,
                                                         turn: Math.sin(t * 0.5 + i + rr * 2) * 0.9, nod: -0.15 });
              if (Math.sin(t * 0.37 + i * 1.3 + rr) > 0.7) { ro.aimL = [1.4, 2.6, 1.4]; ro.turn = 0.8; }
              else { ro.aimL = [0.45, 0.75, 1.15]; ro.aimR = [-0.45, 0.75, 1.15]; }
              person(pen, child(look, [rr ? 0.95 : -1.05, -0.95, 0.1], 0, 0, 0), ro);
            }
          }
        }
        // stars twinkling in the vault over the track
        for (var s = 0; s < 24; s++) {
          var sx = x0 + dir * span * hash(s * 2.3);
          var st = [sx, spec.p[1] + 8.4, spec.p[2] + (hash(s * 5.1) - 0.5) * 6];
          if (pen.away(st) > 120) continue;
          var tw = 0.5 + 0.5 * Math.sin(t * 3 + s);
          pen.part(Rigs.frame(st, 0, 1), 'sph', [0, 0, 0], [0.35, 0.35, 0.35], '#fff6e0', { m: 'neon', a: 0.4 + 0.6 * tw });
        }
      };
      return me;
    });

    // ------------------------------------------------------- transport
    Rigs.register('tomorrow_monorail', function (spec, ctx) {
      var hx = spec.hx || 280, hz = spec.hz || 180, rc = 16, n = spec.n || 2;
      var A = 2 * (hx - rc), B = 2 * (hz - rc), arc = Math.PI / 2 * rc;
      var segs = [
        { len: A, s: [-hx + rc, hz], d: [1, 0] }, { len: arc, c: [hx - rc, hz - rc], a0: Math.PI / 2, da: -1 },
        { len: B, s: [hx, hz - rc], d: [0, -1] }, { len: arc, c: [hx - rc, -hz + rc], a0: 0, da: -1 },
        { len: A, s: [hx - rc, -hz], d: [-1, 0] }, { len: arc, c: [-hx + rc, -hz + rc], a0: -Math.PI / 2, da: -1 },
        { len: B, s: [-hx, -hz + rc], d: [0, 1] }, { len: arc, c: [-hx + rc, hz - rc], a0: Math.PI, da: -1 }
      ];
      var L = 0;
      segs.forEach(function (s) { L += s.len; });
      var where = function (s) {
        s = ((s % L) + L) % L;
        for (var i = 0; i < segs.length; i++) {
          var g = segs[i];
          if (s <= g.len) {
            if (g.d) return { x: g.s[0] + g.d[0] * s, z: g.s[1] + g.d[1] * s, yaw: Math.atan2(g.d[0], g.d[1]) };
            var a = g.a0 + g.da * s / rc;
            // moving clockwise round the centre: the heading is the tangent
            var tx = Math.sin(a), tz = -Math.cos(a);
            return { x: g.c[0] + Math.cos(a) * rc, z: g.c[1] + Math.sin(a) * rc, yaw: Math.atan2(tx, tz) };
          }
          s -= g.len;
        }
        return { x: 0, z: 0, yaw: 0 };
      };
      var me = { radius: 1e5, at: spec.p, kind: 'tomorrow_monorail', heard: {} };
      var speed = 24;
      me.update = function (dt, t) {
        for (var k = 0; k < n; k++) {
          var w = where(t * speed + k * L / n);
          var at = [spec.p[0] + w.x, spec.p[1], spec.p[2] + w.z];
          if ((!me.heard[k] || t - me.heard[k] > 4) && near(ctx, at, 45) && ctx.sound) { me.heard[k] = t; ctx.sound('br_tomorrow_whoosh', at, 1.0); }
        }
      };
      me.draw = function (pen, t) {
        for (var k = 0; k < n; k++) {
          var head = t * speed + k * L / n;
          var stripe = k % 2 ? TURQ : '#d8402a';
          for (var c = 0; c < 4; c++) {
            var w = where(head - c * 9.6);
            var at = [spec.p[0] + w.x, spec.p[1] + 1.2, spec.p[2] + w.z];
            if (pen.away(at) > 700) continue;
            var f = Rigs.frame(at, w.yaw, 1);
            pen.part(f, 'rbox', [0, 0.6, 0], [3.4, 3.2, 9.0], WHITE);
            pen.part(f, 'box', [0, -1.3, 0], [3.0, 1.4, 8.8], '#b8c0c8');
            pen.part(f, 'box', [0, 0.0, 0], [3.5, 0.5, 9.0], stripe);
            pen.part(f, 'box', [0, 1.2, 0], [3.52, 1.0, 8.4], '#a8e8ff', { m: 'neon', a: 0.75 });
            if (c === 0) {
              pen.part(f, 'sph', [0, 0.6, 4.4], [3.4, 3.2, 4.0], WHITE);
              pen.part(f, 'sph', [0, 1.3, 5.6], [2.2, 1.2, 1.4], '#a8e8ff', { m: 'neon', a: 0.8 });
              pen.part(f, 'sph', [0, -0.2, 6.2], [0.8, 0.8, 0.6], '#fff6c0', { m: 'neon' });
            }
            if (c === 3) pen.part(f, 'sph', [0, 0.6, -4.4], [3.4, 3.2, 3.0], WHITE);
          }
        }
      };
      return me;
    });

    Rigs.register('tomorrow_skyride', function (spec) {
      var x0 = spec.x0, x1 = spec.x1, tower = spec.tower || 110, n = spec.n || 8;
      var span = x1 - x0;
      var cable = function (x) {
        var ax = Math.abs(x);
        if (ax >= tower) return 37 - (ax - tower) / (Math.abs(x1) - tower) * 11 - Math.sin((ax - tower) / (Math.abs(x1) - tower) * Math.PI) * 1.5;
        return 37 - Math.cos(ax / tower * Math.PI / 2) * 4;
      };
      var me = { radius: 1e5, at: spec.p, kind: 'tomorrow_skyride' };
      me.draw = function (pen, t) {
        for (var side = -1; side <= 1; side += 2) {
          var prev = null;
          for (var i = 0; i <= 24; i++) {
            var x = x0 + span * i / 24;
            var p = [x, spec.p[1] + cable(x), spec.p[2] + side * 1.6];
            if (prev) pen.rod(prev, p, 0.14, '#2a2a30');
            prev = p;
          }
        }
        for (var g = 0; g < n; g++) {
          var side2 = g % 2 ? 1 : -1;
          var u = ((t * 6 + g * span * 2 / n) % span + span) % span;
          var gx = side2 > 0 ? x0 + u : x1 - u;
          var top = [gx, spec.p[1] + cable(gx), spec.p[2] + side2 * 1.6];
          if (pen.away(top) > 400) continue;
          var sway = Math.sin(t * 1.3 + g) * 0.06;
          var f = child(Rigs.frame(top, 0, 1), [0, 0, 0], sway, 0, 0);
          pen.part(f, 'box', [0, -1.6, 0], [0.2, 3.2, 0.2], CHROME, { m: 'metal' });
          // an open gondola: a tub, the roof on four posts, and somebody sat
          // in it looking out over the fair
          pen.part(f, 'rbox', [0, -4.9, 0], [2.6, 1.4, 3.2], NEONS[g % 4]);
          for (var cx = -1; cx <= 1; cx += 2) for (var cz = -1; cz <= 1; cz += 2) {
            pen.part(f, 'box', [cx * 1.15, -3.65, cz * 1.45], [0.14, 1.1, 0.14], CHROME, { m: 'metal' });
          }
          pen.part(f, 'hemi', [0, -3.1, 0], [3.0, 1.2, 3.6], WHITE);
          var F = folk(), M = global.Mannequin;
          if (F) {
            var so = M.merge(M.idle(t, g), { sit: 'chair', seat: 0.45, scale: 0.55, t: t,
                                              hat: g % 3 === 0 ? 'fedora' : (g % 3 === 1 ? 'pillbox' : 'cap'),
                                              hatColour: g % 3 === 1 ? PINK : (g % 3 === 0 ? '#3a3228' : NEONS[(g + 2) % 4]),
                                              turn: Math.sin(t * 0.3 + g * 1.9) * 1.1, nod: 0.15 });
            so.aimL = [0.6, 1.05, 1.0]; so.aimR = [-0.6, 1.05, 1.0];
            if (Math.sin(t * 0.21 + g * 2.3) > 0.8) { so.aimR = null; so.ra = -2.6; so.rx = 0.3 + Math.sin(t * 7) * 0.3; }
            person(pen, child(f, [0, -5.6, -0.2], 0, 0, 0), so, pen.away(top) < 120);
          }
        }
        for (var e = -1; e <= 1; e += 2) {
          var wf = Rigs.frame([e * Math.abs(x1), spec.p[1] + cable(x1) + 0.4, spec.p[2]], 0, 1);
          pen.part(child(wf, [0, 0, 0], 0, t * 0.6, 0), 'cyl', [0, 0, 0], [4.2, 0.5, 4.2], '#5a6070');
        }
      };
      return me;
    });

    Rigs.register('tomorrow_mover', function (spec) {
      var x0 = spec.x0, x1 = spec.x1, span = Math.abs(x1 - x0), dir = x1 > x0 ? 1 : -1;
      var me = { radius: span / 2 + 40, at: [(x0 + x1) / 2, spec.p[1], spec.p[2]], kind: 'tomorrow_mover' };
      var T = span / 6 + 6;
      me.draw = function (pen, t) {
        var k = (t % (2 * T)) / T;
        var u = k < 1 ? smooth(k) : 1 - smooth(k - 1);
        var lead = x0 + dir * (span - 24) * u + dir * 22;
        for (var c = 0; c < 5; c++) {
          var x = lead - dir * c * 4.6;
          var f = Rigs.frame([x, spec.p[1], spec.p[2]], Math.PI / 2, 1);
          pen.part(f, 'rbox', [0, 0.6, 0], [2.4, 1.2, 4.2], c % 2 ? PINK : WHITE);
          pen.part(f, 'box', [0, 2.9, 0], [2.4, 0.2, 4.0], c % 2 ? WHITE : TURQ);
          pen.part(f, 'box', [0, 1.8, 1.9], [2.2, 2.2, 0.15], '#a8e8ff', { a: 0.4 });
          // a rider sat in each car, hands on the sill, looking out
          var F = folk(), M = global.Mannequin;
          if (F) {
            var mo = M.merge(M.idle(t, c + 3), { sit: 'chair', seat: 0.5, scale: 0.52, t: t,
                                                  hat: ['fedora', 'pillbox', 'cap', 'boater', 'bowler'][c],
                                                  hatColour: ['#3a3228', PINK, TURQ, '#e8d49a', '#2a2420'][c],
                                                  turn: -0.9 + Math.sin(t * 0.4 + c) * 0.5 });
            mo.aimL = [0.9, 1.05, 0.7]; mo.aimR = [-0.9, 1.05, 0.7];
            person(pen, child(f, [0, 0.3, 0.1], 0, 0, 0), mo);
          }
          pen.part(f, 'box', [0, 0.1, 0], [2.6, 0.2, 4.4], NEONS[c % 4], { m: 'neon' });
        }
      };
      return me;
    });

    // ------------------------------------------------------- the sky
    Rigs.register('tomorrow_searchlight', function (spec) {
      var seed = spec.seed || 0;
      var me = { radius: 1e5, at: spec.p, kind: 'tomorrow_searchlight' };
      me.draw = function (pen, t) {
        var az = seed * 7 + Math.sin(t * 0.13 + seed * 3) * 1.4 + t * 0.05;
        var el = 1.0 + 0.3 * Math.sin(t * 0.21 + seed);
        var dir = [Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az)];
        var lamp = [spec.p[0], spec.p[1] + 2.6, spec.p[2]];
        pen.part(Rigs.frame(spec.p, az, 1), 'box', [0, 1.0, 0], [2.6, 2.0, 1.0], '#3a3e48');
        pen.rod([lamp[0] - dir[0] * 1.4, lamp[1] - dir[1] * 1.4, lamp[2] - dir[2] * 1.4],
                [lamp[0] + dir[0] * 1.4, lamp[1] + dir[1] * 1.4, lamp[2] + dir[2] * 1.4], 3.0, '#4a4e58', { m: 'metal' });
        var lens = [lamp[0] + dir[0] * 1.5, lamp[1] + dir[1] * 1.5, lamp[2] + dir[2] * 1.5];
        pen.rod(lens, [lens[0] + dir[0] * 0.15, lens[1] + dir[1] * 0.15, lens[2] + dir[2] * 0.15], 2.8, '#fffbe8', { m: 'neon' });
        pen.rod(lens, [lens[0] + dir[0] * 520, lens[1] + dir[1] * 520, lens[2] + dir[2] * 520], 5, '#e8eeff', { m: 'neon', a: 0.08 });
        pen.rod(lens, [lens[0] + dir[0] * 420, lens[1] + dir[1] * 420, lens[2] + dir[2] * 420], 12, '#c8d8ff', { m: 'neon', a: 0.03 });
      };
      return me;
    });

    Rigs.register('tomorrow_fireworks', function (spec, ctx) {
      var me = { radius: 1e5, at: spec.p, kind: 'tomorrow_fireworks', finale: -100, team: 'red', last: -1 };
      var EVERY = 5;
      var burst = function (slot, fin) {
        var side = fin ? (me.team === 'red' ? -1 : 1) : (hash(slot * 1.3) < 0.5 ? -1 : 1);
        return {
          x: spec.p[0] + side * (40 + hash(slot * 2.1) * 220),
          y: spec.p[1] + 90 + hash(slot * 3.7) * 70,
          z: spec.p[2] + (hash(slot * 5.9) - 0.5) * 420,
          c: fin ? TEAM_NEON[me.team] : NEONS[Math.floor(hash(slot * 7.3) * 4)],
          c2: fin ? '#ffffff' : NEONS[Math.floor(hash(slot * 9.1) * 4)],
          r: 18 + hash(slot * 4.4) * 14
        };
      };
      me.event = function (kind, msg) {
        if (kind === 'flag_capture') { me.finale = Rigs.clock(); me.team = (msg && msg.team) || 'red'; }
      };
      me.update = function (dt, t) {
        var slot = Math.floor(t / EVERY);
        if (slot !== me.last) {
          me.last = slot;
          var b = burst(slot, false);
          if (ctx.sound) ctx.sound('br_tomorrow_boom', [b.x, b.y, b.z], 0.8);
        }
        var age = t - me.finale;
        if (age >= 0 && age < 6) {
          var k = Math.floor(age / 0.6);
          if (k !== me.lastFin) {
            me.lastFin = k;
            var fb = burst(1000 + k, true);
            if (ctx.sound) ctx.sound('br_tomorrow_boom', [fb.x, fb.y, fb.z], 1.2);
          }
        }
      };
      var draw = function (pen, b, age) {
        if (age < 0 || age > 2.6) return;
        if (age < 0.7) {
          var u = age / 0.7;
          pen.part(Rigs.frame([b.x, b.y - (1 - u) * 60, b.z], 0, 1), 'sph', [0, 0, 0], [1.6, 3.0, 1.6], '#fff2c0', { m: 'neon' });
          return;
        }
        var a = (age - 0.7) / 1.9;
        var R = b.r * (1 - Math.pow(1 - Math.min(1, a * 1.6), 3));
        var drop = a * a * 14;
        var alpha = 1 - a;
        for (var i = 0; i < 22; i++) {
          var th = i * 2.39996, ph = Math.acos(1 - 2 * (i + 0.5) / 22);
          var d = [Math.sin(ph) * Math.cos(th), Math.cos(ph), Math.sin(ph) * Math.sin(th)];
          var p = [b.x + d[0] * R, b.y + d[1] * R - drop, b.z + d[2] * R];
          pen.part(Rigs.frame(p, 0, 1), 'sph', [0, 0, 0], [2.2, 2.2, 2.2], i % 3 ? b.c : b.c2, { m: 'neon', a: alpha });
        }
        pen.part(Rigs.frame([b.x, b.y - drop, b.z], 0, 1), 'sph', [0, 0, 0], [R * 1.6, R * 1.6, R * 1.6], b.c, { m: 'neon', a: 0.06 * alpha });
      };
      me.draw = function (pen, t) {
        var slot = Math.floor(t / EVERY);
        for (var s = slot - 1; s <= slot; s++) draw(pen, burst(s, false), t - s * EVERY);
        var age = t - me.finale;
        if (age >= 0 && age < 9) {
          for (var k = 0; k < 10; k++) draw(pen, burst(1000 + k, true), age - k * 0.6);
        }
      };
      return me;
    });

    // ------------------------------------------------------- characters
    Rigs.register('tomorrow_jetpack', function (spec, ctx) {
      var R = spec.r || 70;
      var me = { radius: 1e5, at: spec.p, kind: 'tomorrow_jetpack', heard: -10 };
      var ROOF = [0, 4.0, -12];
      var fly = function (t) {
        return [spec.p[0] + Math.sin(t * 0.11) * R * 2.6, spec.p[1] + 18 + Math.sin(t * 0.3) * 10, spec.p[2] + Math.sin(t * 0.22) * R];
      };
      var where = function (t) {
        var cyc = 130, k = t % cyc, base = t - k;
        if (k < 108) return { p: fly(t), mode: 'fly', t: t };
        var out = fly(base + 108), back = fly(base + cyc);
        var roof = [spec.p[0] + ROOF[0], spec.p[1] + ROOF[1], spec.p[2] + ROOF[2]];
        if (k < 114) {
          var u = smooth((k - 108) / 6);
          return { p: [out[0] + (roof[0] - out[0]) * u, out[1] + (roof[1] - out[1]) * u + Math.sin(u * Math.PI) * 6, out[2] + (roof[2] - out[2]) * u], mode: 'land' };
        }
        if (k < 124) return { p: roof, mode: 'wave' };
        var v = smooth((k - 124) / 6);
        return { p: [roof[0] + (back[0] - roof[0]) * v, roof[1] + (back[1] - roof[1]) * v + Math.sin(v * Math.PI) * 6, roof[2] + (back[2] - roof[2]) * v], mode: 'up' };
      };
      me.update = function (dt, t) {
        var w = where(t);
        if (w.mode !== 'wave' && t - me.heard > 1.1 && near(ctx, w.p, 40) && ctx.sound) { me.heard = t; ctx.sound('br_tomorrow_jet', w.p, 1.0); }
      };
      me.draw = function (pen, t) {
        var w = where(t), w2 = where(t + 0.2);
        var yaw = Math.atan2(w2.p[0] - w.p[0], w2.p[2] - w.p[2]);
        var flying = w.mode !== 'wave';
        var f = child(Rigs.frame(w.p, w.mode === 'wave' ? Math.PI : yaw, 1), [0, 0, 0], flying ? 0.45 : 0, 0, 0);
        // the jetpack man in his glass bubble, the pack on his back: flying,
        // legs together trailing, hands on the pack's control arms; landed,
        // stood on the roof waving to the fair
        var F = folk(), M = global.Mannequin;
        if (!F) return;
        var o = { hat: F.HATS.bubble, hatColour: CHROME, t: t };
        if (flying) {
          o = M.merge(o, { ll: 0.25, rl: 0.2, lk: 0.2, rk: 0.25, aimL: [1.2, 0.6, 0.9], aimR: [-1.2, 0.6, 0.9],
                           nod: -0.35, sway: Math.sin(t * 1.3) * 0.08 });
        } else {
          o = M.merge(o, M.idle(t, 6), M.wave(t, -1));
          o.la = 0.15;
        }
        var fr = person(pen, f, o);
        F.wear(pen, fr, 'jetpack', CHROME);
        if (flying && fr) {
          var back = -global.Mannequin.body().torso[0].size[2] / 2 - 0.4;
          for (var s = -1; s <= 1; s += 2) {
            var fl = 1.4 + Math.sin(t * 30 + s) * 0.4;
            pen.part(fr.trunk, 'cone', [s * 0.42, -0.35 - fl / 2, back], [0.6, fl, 0.6], s > 0 ? ORANGE : YELLOW, { m: 'neon', rx: Math.PI });
          }
          for (var p = 1; p <= 4; p++) {
            var pp = where(t - p * 0.15).p;
            pen.part(Rigs.frame([pp[0], pp[1] + 2.0, pp[2]], 0, 1), 'sph', [0, 0, 0], [0.8 + p * 0.5, 0.8 + p * 0.5, 0.8 + p * 0.5], '#e8ecf4', { a: 0.3 - p * 0.06 });
          }
        }
      };
      return me;
    });

    Rigs.register('tomorrow_tomo', function (spec, ctx) {
      var me = { radius: 90, at: spec.p, kind: 'tomorrow_tomo', yaw: spec.yaw || 0, salute: -100, team: 'red', beeped: -10, wide: -100, wave: 0 };
      me.event = function (kind, msg) {
        if (kind === 'flag_capture') {
          me.salute = Rigs.clock(); me.team = (msg && msg.team) || 'red';
          if (ctx.sound) ctx.sound('br_tomorrow_fanfare', spec.p, 1.4);
        } else if (kind === 'shot' && msg && msg.from && dist(msg.from, spec.p) < 30) {
          me.wide = Rigs.clock();
        }
      };
      me.update = function (dt, t) {
        var who = nearest(ctx, spec.p, 40);
        var want = who ? Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) : (spec.yaw || 0);
        me.yaw = Rigs.approachAngle(me.yaw, want, 1.5, dt);
        var close = who && flat(who.pos, spec.p) < 16;
        me.wave = approach(me.wave, close ? 1 : 0, 2, dt);
        if (close && t - me.beeped > 6 && ctx.sound) { me.beeped = t; ctx.sound('br_tomorrow_beep', spec.p, 1.0); }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, me.yaw, 1.3);
        var saluting = t - me.salute < 5;
        var startled = t - me.wide < 2;
        pen.part(f, 'box', [-1.1, 0.6, 0], [0.9, 1.2, 3.0], '#3a3e48');
        pen.part(f, 'box', [1.1, 0.6, 0], [0.9, 1.2, 3.0], '#3a3e48');
        pen.part(f, 'box', [0, 1.4, 0], [2.0, 0.6, 2.0], CHROME, { m: 'metal' });
        pen.part(f, 'rbox', [0, 3.2, 0], [3.0, 3.0, 2.2], WHITE);
        for (var b = 0; b < 4; b++) {
          var on = (Math.floor(t * 4) + b) % 3 === 0;
          pen.part(f, 'box', [-0.9 + b * 0.6, 3.6, 1.12], [0.35, 0.35, 0.05], on ? NEONS[b] : '#4a4e58', on ? { m: 'neon' } : null);
        }
        pen.part(f, 'box', [0, 2.6, 1.12], [1.6, 0.6, 0.05], '#2a2e3a');
        var head = child(f, [0, 4.9, 0], 0, Math.sin(t * 0.7) * 0.15, 0);
        pen.part(head, 'box', [0, 0.5, 0], [2.0, 1.2, 1.8], CHROME, { m: 'metal' });
        pen.part(head, 'hemi', [0, 1.1, 0], [2.0, 1.2, 1.8], '#a8e8ff', { a: 0.5 });
        var eye = saluting ? TEAM_NEON[me.team] : TURQ;
        var es = startled ? 0.9 : 0.6;
        pen.part(head, 'sph', [-0.5, 0.6, 0.92], [es, es, 0.2], eye, { m: 'neon' });
        pen.part(head, 'sph', [0.5, 0.6, 0.92], [es, es, 0.2], eye, { m: 'neon' });
        pen.part(head, 'box', [0, 0.1, 0.92], [0.9, 0.15, 0.05], '#2a2e3a');
        pen.rod(point(head, [0, 1.6, 0]), point(head, [0, 3.0, 0]), 0.12, CHROME);
        var blink = Math.sin(t * (startled ? 20 : 4)) > 0;
        pen.part(head, 'sph', [0, 3.1, 0], [0.5, 0.5, 0.5], blink ? '#ff3a2a' : '#6a1a10', blink ? { m: 'neon' } : null);
        for (var s = -1; s <= 1; s += 2) {
          var rx = 0, rz = s * 0.15;
          if (saluting && s > 0) { rx = -2.2; rz = 0.9; } else if (s > 0 && me.wave > 0.05) { rx = -2.6 * me.wave; rz = 0.3 + Math.sin(t * 7) * 0.4 * me.wave; }
          var arm = child(f, [s * 1.7, 4.2, 0], rx, 0, rz);
          for (var seg = 0; seg < 3; seg++) pen.part(arm, 'cyl', [0, -0.4 - seg * 0.6, 0], [0.7, 0.5, 0.7], seg % 2 ? '#8a929c' : CHROME, { m: 'metal' });
          pen.part(arm, 'box', [0, -2.2, 0], [0.8, 0.5, 0.5], '#5a6070');
        }
      };
      return me;
    });

    Rigs.register('tomorrow_picturephone', function (spec, ctx) {
      var me = { radius: 90, at: spec.p, kind: 'tomorrow_picturephone', yaw: 0, look: [0, 0], rang: -100, smile: 0, stay: 0 };
      me.update = function (dt, t) {
        var who = nearest(ctx, spec.p, 50);
        var want = who ? Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) : Math.sin(t * 0.1) * 0.8;
        me.yaw = Rigs.approachAngle(me.yaw, want, 0.6, dt);
        if (who) {
          var dx = who.pos[0] - spec.p[0], dz = who.pos[2] - spec.p[2];
          var rel = Math.atan2(dx, dz) - me.yaw;
          me.look[0] = approach(me.look[0], Math.max(-1, Math.min(1, Math.sin(rel) * 3)), 3, dt);
          me.look[1] = approach(me.look[1], who.pos[1] > spec.p[1] ? 0.5 : -0.6, 3, dt);
          me.stay += dt;
        } else {
          me.stay = 0;
          me.look[0] = approach(me.look[0], Math.sin(t * 0.5), 1, dt);
        }
        me.smile = approach(me.smile, me.stay > 3 ? 1 : 0, 1.5, dt);
        var slot = Math.floor(t / 37);
        if (slot !== me.slot) {
          me.slot = slot;
          me.rang = t;
          if (near(ctx, spec.p, 60) && ctx.sound) ctx.sound('br_tomorrow_ring', spec.p, 1.0);
        }
      };
      me.draw = function (pen, t) {
        var base = Rigs.frame(spec.p, 0, 1);
        pen.part(base, 'cyl', [0, 0.4, 0], [3.2, 0.8, 3.2], '#5a6070');
        pen.part(base, 'cyl', [0, 2.2, 0], [0.8, 3.0, 0.8], CHROME, { m: 'metal' });
        var f = Rigs.frame([spec.p[0], spec.p[1] + 6.4, spec.p[2]], me.yaw, 1);
        var ringing = t - me.rang < 3;
        pen.part(f, 'rbox', [0, 0, -0.4], [8.0, 6.0, 1.6], ringing && Math.sin(t * 20) > 0 ? YELLOW : '#e8ecf0');
        pen.part(f, 'box', [0, 0, 0.42], [6.8, 4.8, 0.1], '#9ad0e8', { m: 'neon', a: 0.85 });
        pen.part(f, 'box', [0, 3.4, -0.4], [5.0, 0.8, 1.0], NAVY);
        pen.part(f, 'box', [0, 3.4, 0.12], [4.6, 0.4, 0.05], PINK, { m: 'neon' });
        /* Whoever is calling, on the screen: a mannequin's head and
           shoulders in its own colours and faceless -- the picture leans and
           turns its head toward you, nods along when you stay, and waves. */
        var M = global.Mannequin;
        var SK = M ? M.SKIN : '#e8d9b8', TP = M ? M.TOP : '#6a5a48';
        var nodding = me.stay > 0 ? Math.sin(t * 4.5) * 0.08 : 0;
        var bust = child(f, [me.look[0] * 0.35, -2.4, 0.5], 0, 0, -me.look[0] * 0.06);
        pen.part(bust, 'rbox', [0, 0.0, 0], [5.2, 1.6, 0.1], TP);
        pen.part(bust, 'box', [0, 1.05, 0], [1.2, 0.6, 0.1], SK);
        var hd = child(bust, [me.look[0] * 0.25, 1.3, 0.02], 0, 0, -me.look[0] * 0.1 + nodding);
        pen.part(hd, 'rhead', [0, 1.45 + me.look[1] * 0.15, 0], [2.8, 2.5, 0.1], SK);
        if (me.smile > 0.05) {
          var hand = child(f, [2.4, -2.4 + me.smile * 1.6, 0.6], 0, 0, Math.sin(t * 8) * 0.4);
          pen.part(hand, 'rbox', [0, -0.5, 0], [0.9, 1.9, 0.05], SK);
        }
      };
      return me;
    });

    Rigs.register('tomorrow_capsule', function (spec, ctx) {
      var plaque = spec.plaque_p || spec.p;
      var me = { radius: 80, at: spec.p, kind: 'tomorrow_capsule', start: -100 };
      me.update = function (dt, t) {
        if (t - me.start < 24) return;
        var list = ctx.players ? ctx.players() : [];
        for (var i = 0; i < list.length; i++) {
          var p = list[i].pos;
          if (p && flat(p, plaque) < 2.6 && Math.abs(p[1] - plaque[1]) < 3) {
            me.start = t;
            if (ctx.sound) ctx.sound('br_tomorrow_chime', spec.p, 1.2);
            break;
          }
        }
      };
      me.draw = function (pen, t) {
        var age = t - me.start;
        var up = age < 13 ? smooth(age / 2) - smooth((age - 11) / 2) : 0;
        var open = age < 13 ? smooth((age - 2) / 1) - smooth((age - 10) / 1) : 0;
        var f = Rigs.frame([spec.p[0], spec.p[1] + 1.4 + up * 6, spec.p[2]], 0, 1);
        var body = child(f, [0, 0, 0], 0, 0, Math.PI / 2 * (1 - up));
        pen.part(body, 'capsule', [0, 0, 0], [1.6, 6.4, 1.6], '#b8bcc4', { m: 'metal' });
        pen.part(body, 'cyl', [0, 1.2, 0], [1.7, 0.3, 1.7], '#c8a040', { m: 'metal' });
        pen.part(body, 'cone', [0, 3.6 + open * 2.4, 0], [1.6, 1.2, 1.6], '#b8bcc4', { m: 'metal', rx: open * 0.6 });
        var glow = 0.2 + 0.1 * Math.sin(t * 2) + open * 0.5;
        pen.part(Rigs.frame([spec.p[0], spec.p[1] + 1.6, spec.p[2]], 0, 1), 'sph', [0, 0, 0], [9, 3.4, 5], '#a8e8ff', { m: 'neon', a: glow * 0.25 });
        if (open > 0.05) {
          var c = point(body, [0, 3.6, 0]);
          pen.rod(c, [c[0], c[1] + 30, c[2]], 1.6, '#fff6d0', { m: 'neon', a: 0.25 * open });
          var items = ['letter', 'slinky', 'rocket', 'record', 'robot'];
          for (var i = 0; i < items.length; i++) {
            var a = i * TAU / items.length + age * 0.6;
            var p = [c[0] + Math.cos(a) * 3.2 * open, c[1] + 1.5 + Math.sin(age * 2 + i) * 0.6, c[2] + Math.sin(a) * 3.2 * open];
            var g = child(Rigs.frame(p, a * 2, 1), [0, 0, 0], 0.3, 0, 0);
            if (items[i] === 'letter') pen.part(g, 'box', [0, 0, 0], [1.2, 0.8, 0.05], '#f8f4e8');
            else if (items[i] === 'slinky') for (var r = 0; r < 4; r++) pen.part(g, 'torus', [0, r * 0.2, 0], [1.0, 0.8, 1.0], '#c8ccd2', { m: 'metal' });
            else if (items[i] === 'rocket') pen.part(g, 'rocket', [0, 0, 0], [0.6, 1.6, 0.6], '#ff5aa8');
            else if (items[i] === 'record') pen.part(g, 'cyl', [0, 0, 0], [1.4, 0.05, 1.4], '#1a1a1a');
            else { pen.part(g, 'box', [0, 0, 0], [0.6, 0.8, 0.5], CHROME, { m: 'metal' }); pen.part(g, 'sph', [0, 0.6, 0], [0.4, 0.4, 0.4], TURQ, { m: 'neon' }); }
          }
        }
      };
      return me;
    });

    Rigs.register('tomorrow_lander', function (spec, ctx) {
      var me = { radius: 160, at: spec.p, kind: 'tomorrow_lander', heard: -100 };
      var lift = function (t) {
        var k = t % 95;
        if (k < 70) return { y: 0, burn: 0 };
        k -= 70;
        if (k < 8) return { y: smooth(k / 8) * 34, burn: 1 };
        if (k < 12) return { y: 34 + Math.sin((k - 8) * 1.5) * 0.6, burn: 0.4 };
        return { y: 34 * (1 - smooth((k - 12) / 13)), burn: 0.6 };
      };
      me.update = function (dt, t) {
        var k = t % 95;
        if (k > 70 && k < 71 && t - me.heard > 20 && near(ctx, spec.p, 90) && ctx.sound) { me.heard = t; ctx.sound('br_tomorrow_launch', spec.p, 1.0); }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0.4, 1);
        for (var k = 0; k < 4; k++) {
          var a = k * TAU / 4 + Math.PI / 4;
          pen.rod(point(f, [Math.cos(a) * 1.6, 2.4, Math.sin(a) * 1.6]), point(f, [Math.cos(a) * 3.6, 0.3, Math.sin(a) * 3.6]), 0.3, '#c8ccd2');
          pen.part(f, 'cyl', [Math.cos(a) * 3.7, 0.15, Math.sin(a) * 3.7], [1.2, 0.3, 1.2], '#c8ccd2');
        }
        pen.part(f, 'hexprism', [0, 2.6, 0], [4.4, 2.2, 4.4], '#d8b040', { m: 'metal' });
        pen.part(f, 'cone', [0, 1.2, 0], [1.4, 1.0, 1.4], '#5a5a60', { rx: Math.PI });
        var L = lift(t);
        var up = child(f, [0, 3.7 + L.y, 0], 0, 0, 0);
        pen.part(up, 'box', [0, 1.3, 0], [3.4, 2.6, 3.0], '#c8ccd2', { m: 'metal' });
        pen.part(up, 'box', [0, 1.2, 1.5], [1.6, 1.0, 0.1], '#1a1a2a');
        pen.part(up, 'box', [0.5, 1.6, 1.52], [0.5, 0.4, 0.05], '#a8e8ff', { m: 'neon', a: 0.7 });
        pen.part(up, 'bowl', [1.2, 3.0, -0.6], [1.2, 0.4, 1.2], '#e8ecf0', { rx: 0.8 });
        pen.rod(point(up, [-1.2, 2.6, 0]), point(up, [-1.2, 4.6, 0]), 0.1, '#c8ccd2');
        if (L.burn > 0) {
          var fl = 2.4 + Math.sin(t * 40) * 0.5;
          pen.part(up, 'cone', [0, -fl / 2, 0], [1.4 * L.burn, fl * L.burn, 1.4 * L.burn], ORANGE, { m: 'neon', rx: Math.PI, a: 0.85 });
          pen.part(up, 'cone', [0, -fl / 3, 0], [0.7 * L.burn, fl * 0.6 * L.burn, 0.7 * L.burn], YELLOW, { m: 'neon', rx: Math.PI });
        }
        pen.rod(point(f, [4.6, 0, -1.0]), point(f, [4.6, 5.0, -1.0]), 0.12, '#e8ecf0');
        pen.part(f, 'box', [5.5, 4.3, -1.0], [1.8, 1.1, 0.05], WHITE);
        pen.part(f, 'star', [5.0, 4.3, -0.97], [0.6, 0.6, 0.1], NAVY);
      };
      return me;
    });

    // ------------------------------------------------------- signs & models
    Rigs.register('tomorrow_starburst', function (spec) {
      var S = spec.s || 6;
      var me = { radius: 200, at: spec.p, kind: 'tomorrow_starburst' };
      me.draw = function (pen, t) {
        var f = child(Rigs.frame(spec.p, t * 0.8, 1), [0, 0, 0], 0, 0, t * 0.3);
        pen.part(f, 'sph', [0, 0, 0], [S * 0.3, S * 0.3, S * 0.3], WHITE, { m: 'neon' });
        var n = 12;
        for (var i = 0; i < n; i++) {
          var a = i * TAU / n;
          var len = (i % 2 ? 0.32 : 0.5) * S;
          var tip = point(f, [Math.cos(a) * len, Math.sin(a) * len, 0]);
          pen.rod(point(f, [0, 0, 0]), tip, 0.35, NEONS[(i + Math.floor(t * 2)) % 4], { m: 'neon' });
          var on = (i + Math.floor(t * 6)) % n < 3;
          pen.part(Rigs.frame(tip, 0, 1), 'sph', [0, 0, 0], [0.7, 0.7, 0.7], on ? '#ffffff' : YELLOW, { m: 'neon' });
        }
      };
      return me;
    });

    Rigs.register('tomorrow_atom', function (spec) {
      var R = spec.r || 7;
      var me = { radius: 220, at: spec.p, kind: 'tomorrow_atom' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, t * 0.3, 1);
        for (var k = 0; k < 7; k++) {
          var a = k * 2.4 + t * 0.5;
          pen.part(f, 'sph', [Math.cos(a) * 0.9 * (k ? 1 : 0), Math.sin(k * 1.7) * 0.8, Math.sin(a) * 0.9 * (k ? 1 : 0)], [1.5, 1.5, 1.5], k % 2 ? '#ff5a3a' : WHITE, k % 2 ? { m: 'neon' } : null);
        }
        pen.part(f, 'sph', [0, 0, 0], [5, 5, 5], '#ffb080', { m: 'neon', a: 0.12 });
        for (var o = 0; o < 3; o++) {
          var of = child(f, [0, 0, 0], 1.1, o * TAU / 3, 0);
          var segs = 18, prev = null;
          for (var i = 0; i <= segs; i++) {
            var a2 = i * TAU / segs;
            var p = point(of, [Math.cos(a2) * R, 0, Math.sin(a2) * R * 0.42]);
            if (prev) pen.rod(prev, p, 0.3, TURQ, { m: 'neon', a: 0.85 });
            prev = p;
          }
          for (var e = 0; e < 3; e++) {
            var ea = t * (2.2 + o * 0.4) + o - e * 0.25;
            var ep = point(of, [Math.cos(ea) * R, 0, Math.sin(ea) * R * 0.42]);
            pen.part(Rigs.frame(ep, 0, 1), 'sph', [0, 0, 0], [1.3 - e * 0.35, 1.3 - e * 0.35, 1.3 - e * 0.35], e ? '#a8f0ff' : '#ffffff', { m: 'neon', a: 1 - e * 0.3 });
          }
        }
      };
      return me;
    });

    Rigs.register('tomorrow_planet', function (spec, ctx) {
      var R = spec.r || 11, team = spec.team || 'red';
      var mars = team === 'red';
      var me = { radius: 500, at: spec.p, kind: 'tomorrow_planet', alarm: 0 };
      me.update = function (dt) {
        var mine = ctx.flagSpots ? ctx.flagSpots().filter(function (f) { return f.team === team; })[0] : null;
        me.alarm = approach(me.alarm, mine && mine.state !== 'home' ? 1 : 0, 1.5, dt);
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        pen.rod(point(f, [0, -17, 0]), point(f, [0, -R + 0.5, 0]), 0.8, CHROME, { m: 'metal' });
        var spin = child(f, [0, 0, 0], mars ? 0.4 : 0.5, t * (0.1 + me.alarm * 0.6), 0);
        pen.part(spin, 'sph', [0, 0, 0], [R * 2, R * 2, R * 2], mars ? '#c8502a' : '#3a6ad8');
        var patches = mars ? [[0.4, 0.2, '#8a2a1a'], [2.2, -0.3, '#9a3a20'], [4.0, 0.5, '#8a2a1a'], [5.3, -0.1, '#a0402a']]
                           : [[0.0, 0.25, '#5a8ae8'], [0.0, -0.3, '#2a4aa8'], [0.0, 0.6, '#7aa8f0']];
        for (var i = 0; i < patches.length; i++) {
          var P = patches[i];
          if (mars) {
            var d = [Math.cos(P[1]) * Math.cos(P[0]), Math.sin(P[1]), Math.cos(P[1]) * Math.sin(P[0])];
            pen.part(spin, 'sph', [d[0] * R * 0.9, d[1] * R * 0.9, d[2] * R * 0.9], [R * 0.9, R * 0.6, R * 0.9], P[2]);
          } else {
            pen.part(spin, 'sph', [0, Math.sin(P[1]) * R, 0], [R * 2.02 * Math.cos(P[1]), R * 0.25, R * 2.02 * Math.cos(P[1])], P[2]);
          }
        }
        if (mars) {
          pen.part(spin, 'hemi', [0, R * 0.82, 0], [R * 0.9, R * 0.3, R * 0.9], '#f4f6f8');
        } else {
          pen.part(spin, 'sph', [R * 0.6, -R * 0.3, R * 0.62], [R * 0.4, R * 0.25, R * 0.2], '#1a2a6a');
          ring(pen, child(f, [0, 0, 0], 0.35, 0, 0.2), R * 1.7, 28, 0.25, '#9fd8ff', { m: 'neon', a: 0.5 });
        }
        var moons = mars ? [[R * 1.6, 1.3, 1.4], [R * 2.1, 0.8, 1.0]] : [[R * 2.0, 0.5, 1.8]];
        for (var m = 0; m < moons.length; m++) {
          var ma = t * moons[m][1] * 0.6 + m * 2;
          pen.part(f, 'sph', [Math.cos(ma) * moons[m][0], Math.sin(ma * 0.7) * 2, Math.sin(ma) * moons[m][0]], [moons[m][2] * 2, moons[m][2] * 2, moons[m][2] * 2], '#b8b4ac');
        }
        var halo = mars ? '#ff8a6a' : '#8ac8ff';
        pen.part(f, 'sph', [0, 0, 0], [R * 2.3, R * 2.3, R * 2.3], me.alarm > 0.05 && Math.sin(t * 6) > 0 ? TEAM_NEON[team] : halo,
                 { m: 'neon', a: 0.1 + me.alarm * 0.25 });
      };
      return me;
    });

    Rigs.register('tomorrow_orbiter', function (spec) {
      var R = spec.r || 9;
      var me = { radius: 200, at: spec.p, kind: 'tomorrow_orbiter' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        var hub = child(f, [0, 0, 0], 0, t * 0.7, 0);
        pen.part(hub, 'cyl', [0, 0.6, 0], [3.4, 1.2, 3.4], '#5a6070', { m: 'metal' });
        for (var k = 0; k < 6; k++) {
          var arm = child(hub, [0, 0.6, 0], 0, k * TAU / 6, 0);
          var lift = 1.5 + Math.sin(t * 0.9 + k * 1.3) * 2.5;
          var tip = point(arm, [R, lift, 0]);
          pen.rod(point(arm, [1.6, 0, 0]), tip, 0.4, CHROME, { m: 'metal' });
          var rk = child(arm, [R, lift, 0], 0, 0, 0);
          pen.part(rk, 'rocket', [0, 0, 0], [1.8, 4.6, 1.8], NEONS[k % 4], { rx: Math.PI / 2 });
          pen.part(rk, 'cone', [0, 0, -2.8], [0.9, 1.4, 0.9], YELLOW, { m: 'neon', rx: -Math.PI / 2, a: 0.8 });
          pen.part(rk, 'hemi', [0, 0.6, 0.4], [1.0, 0.6, 1.4], '#a8e8ff', { a: 0.6 });
        }
        for (var p = 0; p < 6; p++) {
          var pa = p * TAU / 6 - t * 0.5;
          pen.part(f, 'sph', [Math.cos(pa) * 3.2, 4.2, Math.sin(pa) * 3.2], [1.2, 1.2, 1.2], NEONS[(p + 1) % 4], { m: 'neon' });
        }
        pen.part(f, 'cyl', [0, 3.0, 0], [0.8, 3.0, 0.8], CHROME, { m: 'metal' });
        pen.part(f, 'sph', [0, 4.6, 0], [1.6, 1.6, 1.6], YELLOW, { m: 'neon' });
      };
      return me;
    });

    Rigs.register('tomorrow_tyre', function (spec) {
      var R = spec.r || 19;
      var me = { radius: 400, at: spec.p, kind: 'tomorrow_tyre' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        var a0 = t * 0.08;
        var wheel = child(f, [0, 0, 0], 0, 0, a0);
        var n = 28;
        for (var i = 0; i < n; i++) {
          var a = i * TAU / n;
          var seg = child(wheel, [Math.cos(a) * R, Math.sin(a) * R, 0], 0, 0, a);
          pen.part(seg, 'box', [0, 0, 0], [3.4, 2 * R * Math.sin(Math.PI / n) + 0.4, 6.0], i % 2 ? '#1a1a1e' : '#26262c');
          if (pen.near) pen.part(seg, 'box', [1.8, 0, 0], [0.3, 1.6, 5.0], '#3a3a40');
        }
        for (var s = -1; s <= 1; s += 2) ring(pen, child(wheel, [0, 0, s * 3.05], Math.PI / 2, 0, 0), R - 1.0, 28, 0.5, '#f2f2f2');
        pen.part(f, 'cyl', [0, 0, 0], [5, 7, 5], CHROME, { rx: Math.PI / 2, m: 'metal' });
        for (var k = 0; k < 12; k++) {
          var ka = a0 + k * TAU / 12;
          pen.rod(point(f, [0, 0, 0]), point(f, [Math.cos(ka) * (R - 1.6), Math.sin(ka) * (R - 1.6), 0]), 0.5, CHROME, { m: 'metal' });
          var piv = point(f, [Math.cos(ka) * (R - 3.5), Math.sin(ka) * (R - 3.5), 0]);
          var gf = Rigs.frame(piv, 0, 1);
          pen.part(gf, 'box', [0, -1.0, 0], [0.2, 2.0, 0.2], CHROME);
          pen.part(gf, 'rbox', [0, -2.8, 0], [2.4, 2.0, 2.8], NEONS[k % 4]);
          pen.part(gf, 'hemi', [0, -1.6, 0], [2.8, 0.8, 3.2], WHITE);
        }
      };
      return me;
    });

    Rigs.register('tomorrow_beam', function (spec) {
      var seed = spec.seed || 0;
      var me = { radius: 1e5, at: spec.p, kind: 'tomorrow_beam' };
      me.draw = function (pen, t) {
        var top = [spec.p[0], spec.p[1] + 420, spec.p[2]];
        var pulse = 0.5 + 0.5 * Math.sin(t * 0.8 + seed);
        var c = ['#e8f0ff', '#c8e8ff', '#fff2d8'][Math.floor(t / 7 + (seed > 0 ? 1 : 0)) % 3];
        pen.rod(spec.p, top, 2.2, c, { m: 'neon', a: 0.3 + pulse * 0.15 });
        pen.rod(spec.p, top, 6.0, c, { m: 'neon', a: 0.07 + pulse * 0.04 });
        var f = Rigs.frame(spec.p, t * 0.9, 1);
        for (var k = 0; k < 6; k++) {
          var a = k * TAU / 6;
          pen.part(f, 'sph', [Math.cos(a) * 1.6, 0.3, Math.sin(a) * 1.6], [0.6, 0.6, 0.6], NEONS[k % 4], { m: 'neon' });
        }
      };
      return me;
    });

    Rigs.register('tomorrow_orrery', function (spec) {
      var R = spec.r || 7;
      var me = { radius: 120, at: spec.p, kind: 'tomorrow_orrery' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        pen.part(f, 'sph', [0, 1.4, 0], [2.6, 2.6, 2.6], YELLOW, { m: 'neon' });
        pen.part(f, 'sph', [0, 1.4, 0], [4.4, 4.4, 4.4], '#ffd890', { m: 'neon', a: 0.15 });
        var PL = [[0.35, 1.6, 0.7, '#b8a088'], [0.55, 1.1, 1.0, '#e8c070'], [0.75, 0.8, 1.1, '#3a8ad8'], [1.0, 0.45, 2.0, '#d8b880']];
        for (var i = 0; i < PL.length; i++) {
          var arm = child(f, [0, 0.2 + i * 0.3, 0], 0, t * PL[i][1] * 0.5 + i * 1.7, 0);
          var r = R * PL[i][0];
          pen.part(arm, 'box', [r / 2, 0, 0], [r, 0.2, 0.2], '#c8a040', { m: 'metal' });
          pen.part(arm, 'box', [r, 0.6, 0], [0.15, 1.2, 0.15], '#c8a040', { m: 'metal' });
          pen.part(arm, 'sph', [r, 1.5, 0], [PL[i][2], PL[i][2], PL[i][2]], PL[i][3]);
          if (i === 3) pen.part(arm, 'torus', [r, 1.5, 0], [PL[i][2] * 2.2, 0.6, PL[i][2] * 2.2], '#e8d8b0', { rx: 0.4 });
        }
        pen.part(child(f, [0, -0.2, 0], 0, t * 0.2, 0), 'cog', [0, 0, 0], [3.4, 3.4, 0.6], '#c8a040', { rx: Math.PI / 2, m: 'metal' });
      };
      return me;
    });

    Rigs.register('tomorrow_turntable', function (spec) {
      var R = spec.r || 8;
      var me = { radius: 120, at: spec.p, kind: 'tomorrow_turntable' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        var tt = child(f, [0, 0, 0], 0, t * 0.25, 0);
        pen.part(tt, 'cyl', [0, 0.2, 0], [R * 2, 0.4, R * 2], '#2a2e44');
        for (var k = 0; k < 8; k++) pen.part(child(tt, [0, 0, 0], 0, k * TAU / 8, 0), 'box', [0, 0.42, R * 0.6], [0.3, 0.05, R * 0.7], NEONS[k % 4], { m: 'neon' });
        var car = child(tt, [0, 0.4, 0], 0, 0, 0);
        pen.part(car, 'rbox', [0, 0.9, 0], [3.6, 1.2, 9.4], TURQ);
        pen.part(car, 'box', [0, 0.5, 0], [3.7, 0.3, 9.5], CHROME, { m: 'metal' });
        pen.part(car, 'hemi', [0, 1.5, 0.6], [2.8, 1.6, 3.4], '#a8e8ff', { a: 0.6 });
        for (var s = -1; s <= 1; s += 2) {
          pen.part(car, 'box', [s * 1.5, 2.0, -3.8], [0.2, 1.8, 2.0], TURQ, { rx: -0.3 });
          pen.part(car, 'sph', [s * 1.2, 0.9, -4.75], [0.6, 0.6, 0.3], '#ff3a2a', { m: 'neon' });
          pen.part(car, 'sph', [s * 1.2, 0.9, 4.75], [0.7, 0.5, 0.3], '#fff6d0', { m: 'neon' });
        }
        pen.part(car, 'cone', [0, 0.9, -5.4], [1.2, 1.4, 1.2], ORANGE, { m: 'neon', rx: -Math.PI / 2, a: 0.7 + 0.3 * Math.sin(t * 20) });
        for (var l = -1; l <= 1; l += 2) {
          pen.rod(point(f, [l * R * 1.2, 14, -R]), point(f, [0, 0.5, 0]), 3.0, '#fff6d8', { m: 'neon', a: 0.08 });
        }
      };
      return me;
    });

    // ------------------------------------------------------- people & flags
    var FLAGS = [['#c4281c', '#f4f6f8', '#2a6ad8'], ['#2a8a4a', '#f4f6f8', '#ff8a2a'], ['#ffd23a', '#18204a', '#ffd23a'],
                 ['#f4f6f8', '#c4281c', '#f4f6f8'], ['#2a6ad8', '#ffd23a', '#2a6ad8'], ['#18204a', '#2ad4c8', '#ff5aa8'],
                 ['#e8402a', '#ffd23a', '#2a8a4a'], ['#8a5ad8', '#f4f6f8', '#8a5ad8']];
    Rigs.register('tomorrow_nations', function (spec) {
      var xs = spec.xs || [spec.p[0]], seed = spec.seed || 0;
      var lo = Math.min.apply(null, xs), hi = Math.max.apply(null, xs);
      var me = { radius: (hi - lo) / 2 + 60, at: [(lo + hi) / 2, spec.p[1], spec.p[2]], kind: 'tomorrow_nations' };
      me.draw = function (pen, t) {
        for (var i = 0; i < xs.length; i++) {
          var at = [xs[i], spec.p[1], spec.p[2]];
          var far = pen.away(at) > 180;
          var cols = FLAGS[(i + (seed > 0 ? 3 : 0)) % FLAGS.length];
          var style = Math.floor(hash(i * 1.9 + seed) * 3);
          var n = far ? 3 : 6;
          for (var k = 0; k < n; k++) {
            var u = (k + 0.5) / n;
            var wave = Math.sin(t * 4 - k * 0.9 + i) * 0.35 * u;
            var p = [at[0] + 0.3 + u * 4.2, at[1], at[2] + wave];
            var f = Rigs.frame(p, 0, 1);
            var w = 4.2 / n + 0.02;
            if (style === 0) {
              pen.part(f, 'box', [0, 0, 0], [w, 2.6, 0.1], cols[Math.min(2, Math.floor(u * 3))]);
            } else {
              for (var b = 0; b < 3; b++) pen.part(f, 'box', [0, 0.87 - b * 0.87, 0], [w, 0.88, 0.1], cols[b]);
              if (style === 2 && k === 0 && !far) pen.part(f, 'star', [0.1, 0, 0.08], [0.8, 0.8, 0.1], cols[1] === '#f4f6f8' ? '#ffd23a' : '#f4f6f8');
            }
          }
        }
      };
      return me;
    });

    Rigs.register('tomorrow_balloons', function (spec) {
      var n = spec.n || 6;
      var me = { radius: 160, at: spec.p, kind: 'tomorrow_balloons' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0.6, 1);
        pen.part(f, 'box', [2.6, 1.6, 0], [3.0, 2.0, 2.0], '#e83a6a');
        for (var w = -1; w <= 1; w += 2) pen.part(f, 'cyl', [2.6 + w * 1.0, 0.5, 1.1], [1.0, 1.0, 0.2], '#2a2a2a', { rx: Math.PI / 2 });
        var hand = point(f, [0.9, 4.4, 0.3]);
        var slot = Math.floor(t / 45), into = t - slot * 45;
        // the balloon man by his cart in a boater and a red bow tie, the
        // bunch held up in his left hand; when one gets away he looks up
        // after it, reaching too late
        var F = folk(), M = global.Mannequin;
        if (F) {
          var gone = into < 25;
          var bo = M.merge(M.idle(t, 5), { hat: 'boater', hatColour: '#e8d49a', band: '#c4281c', t: t });
          bo.aimL = [1.05, 2.75, 0.55];
          if (gone && into < 4) {
            bo.ra = -2.7 * Math.min(1, into * 2) * (1 - Math.max(0, into - 3)); bo.rx = 0.2;
            bo.nod = -0.6 * Math.min(1, into); bo.turn = 0.3;
          } else {
            var call = M.talk(t, 5, -1);
            bo.ra = call.ra; bo.rx = call.rx;
          }
          var fr = person(pen, f, bo);
          F.wear(pen, fr, 'bowtie', '#c4281c');
          if (fr) hand = point(fr.hand.l, [0, 0.1, 0.2]);
        }
        for (var i = 0; i < n; i++) {
          var a = i * TAU / n;
          var bob = Math.sin(t * 1.4 + i) * 0.5;
          var p = [hand[0] + Math.cos(a) * 1.8, hand[1] + 6 + (i % 2) * 1.6 + bob, hand[2] + Math.sin(a) * 1.8];
          var free = i === (slot % n) && into < 25;
          if (free) {
            var up = into * 6;
            p = [p[0] + into * 1.2 + Math.sin(into) * 2, p[1] + up, p[2] + into * 0.6];
          } else {
            pen.rod(hand, [p[0], p[1] - 1.4, p[2]], 0.06, '#e8e8e8');
          }
          pen.part(Rigs.frame(p, 0, 1), 'balloon', [0, 0, 0], [2.0, 2.6, 2.0], NEONS[i % 4]);
        }
      };
      return me;
    });

    /* Fairgoers strolling, in the hats of the day -- fedoras, pillboxes,
       boaters -- with an ice cream, a balloon, a camera.  Along the avenue
       they keep to their side like traffic: out along one side, round at
       the end, back along the other, each on a lane of their own so nobody
       walks through anybody; on the plaza (``ring``) they stroll round and
       round the Fountain of Planets.  The stride matches the ground they
       cover. */
    var VISITOR_HATS = [['fedora', '#3a3228'], ['pillbox', '#c43a6a'], ['boater', '#e8d49a'], ['fedora', '#5a4a3a'],
                        ['pillbox', '#2ad4c8'], ['bowler', '#2a2420'], ['cap', '#ff8a2a'], ['sunhat', '#e8d49a']];
    Rigs.register('tomorrow_crowd', function (spec) {
      var x0 = spec.x0, x1 = spec.x1, n = spec.n || 8, seed = spec.seed || 0;
      var ring = spec.ring || 0;
      var lo = Math.min(x0 || 0, x1 || 0), hi = Math.max(x0 || 0, x1 || 0);
      var me = { radius: ring ? ring + 40 : (hi - lo) / 2 + 40, at: ring ? spec.p : [(lo + hi) / 2, spec.p[1], spec.p[2]],
                 kind: 'tomorrow_crowd' };
      // the tracks: on the avenue three nested loops (lanes 3.6 apart either
      // side of the middle), round the fountain one ring
      var LANES = [9.0, 5.4, 1.8];
      var tracks = [];
      if (ring) {
        tracks.push({ len: TAU * ring, v: 2.4 });
      } else {
        var straight = hi - lo - 2 * LANES[0];
        for (var k = 0; k < LANES.length; k++) {
          tracks.push({ r: LANES[k], len: 2 * straight + TAU * LANES[k], straight: straight, v: 2.3 + k * 0.35 });
        }
      }
      var folks = [];
      for (var i = 0; i < n; i++) {
        var tk = i % tracks.length, onTrack = Math.floor(i / tracks.length), per = Math.ceil((n - tk) / tracks.length);
        var hat = VISITOR_HATS[Math.floor(hash(i * 3.3 + seed) * VISITOR_HATS.length)];
        folks.push({ track: tk, off: (onTrack + hash(i * 1.9 + seed) * 0.3) / per, hat: hat,
                     carry: ['cone', 'balloon', 'camera', null, null][Math.floor(hash(i * 5.1 + seed) * 5)],
                     c: NEONS[i % 4], string: balloon(NEONS[i % 4]), kit: hash(i * 7.7 + seed) < 0.3 ? ['sunnies'] : [] });
      }
      /* [x, z, heading] at distance d round track k. */
      function where(k, d) {
        var tr = tracks[k];
        d = ((d % tr.len) + tr.len) % tr.len;
        if (ring) {
          var a = d / ring;
          return [spec.p[0] + Math.cos(a) * ring, spec.p[2] + Math.sin(a) * ring, Math.atan2(-Math.sin(a), Math.cos(a))];
        }
        var r = tr.r, cxA = lo + LANES[0], cxB = hi - LANES[0], z = spec.p[2];
        if (d < tr.straight) return [cxA + d, z + r, Math.PI / 2];
        d -= tr.straight;
        var arc = Math.PI * r;
        if (d < arc) { var th = d / r; return [cxB + Math.sin(th) * r, z + Math.cos(th) * r, Math.PI / 2 + th]; }
        d -= arc;
        if (d < tr.straight) return [cxB - d, z - r, -Math.PI / 2];
        d -= tr.straight;
        var th2 = d / r;
        return [cxA - Math.sin(th2) * r, z - Math.cos(th2) * r, -Math.PI / 2 + th2];
      }
      me.draw = function (pen, t) {
        var F = folk(), M = global.Mannequin;
        if (!F) return;
        for (var i = 0; i < folks.length; i++) {
          var fk = folks[i], tr = tracks[fk.track];
          var d = t * tr.v + fk.off * tr.len;
          var w = where(fk.track, d);
          var at = [w[0], spec.p[1], w[1]];
          var away = pen.away(at);
          if (away > 170) continue;
          var o = M.merge(M.walk(d / 3.8 * TAU, 0.5), { hat: fk.hat[0], hatColour: fk.hat[1], kit: fk.kit, t: t, seed: i,
                                                         turn: Math.sin(t * 0.3 + i * 2.1) * 0.4 });
          if (fk.carry === 'cone') {
            o.hold = F.PROPS.cone; o.holdColour = fk.c;
            var lick = Math.sin(t * 0.4 + i) > 0.7;
            o.aimR = lick ? [-0.3, 2.55, 0.9] : [-0.7, 1.2, 1.0];
          } else if (fk.carry === 'balloon') {
            o.holdL = fk.string; o.la = -0.5; o.lx = 0.15;
          } else if (fk.carry === 'camera') {
            o.hold = 'camera'; o.ra = -0.3;
          }
          person(pen, Rigs.frame(at, w[2], 1), o, away < 60);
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

    var star = function (ctx, x, y, r0, r1, n, rot) {
      ctx.beginPath();
      for (var i = 0; i < n * 2; i++) {
        var a = rot + i * Math.PI / n;
        var r = i % 2 ? r0 : r1;
        ctx.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r);
      }
      ctx.closePath();
    };

    Intro.register('br_tomorrow', {
      tagline: 'The future was supposed to be peaceful.',
      accent: '#2ad4c8',
      cues: [[0.05, 'br_tomorrow_projector', 0.8], [0.85, 'br_tomorrow_swoosh', 0.9], [1.2, 'br_tomorrow_fanfare', 0.8],
             [2.25, 'br_tomorrow_whoosh', 1.0], [2.6, 'br_tomorrow_boom', 0.6], [2.95, 'br_tomorrow_boom', 0.5],
             [3.15, 'br_tomorrow_neon', 0.9], [3.4, 'br_tomorrow_theremin', 0.7]],
      shakes: [[2.3, 4, 0.3]],
      tagY: 780, tagAt: 4.0,
      setup: function (r) {
        var d = { stars: [], grain: [], bursts: [] };
        for (var i = 0; i < 140; i++) d.stars.push({ x: r() * VW, y: r() * VH * 0.6, s: between(r, 0.8, 2.4), ph: r() * 6 });
        for (var g = 0; g < 160; g++) d.grain.push({ x: r() * VW, y: r() * VH, s: between(r, 1, 3) });
        var cols = ['#2ad4c8', '#ff5aa8', '#ffd23a', '#ff8a2a'];
        for (var b = 0; b < 6; b++) d.bursts.push({ x: between(r, 200, 1400), y: between(r, 90, 330), at: 2.5 + b * 0.32, c: cols[b % 4], r: between(r, 90, 150) });
        return d;
      },
      draw: function (ctx, t, d) {
        // the fair at night under it all
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#060a22'); sky.addColorStop(0.62, '#2a3064'); sky.addColorStop(0.63, '#141a32'); sky.addColorStop(1, '#0c1024');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        additive(ctx, function () {
          d.stars.forEach(function (s) { dot(ctx, '#fff6e0', s.x, s.y, s.s * 2.2, 0.4 + 0.4 * Math.sin(t * 2 + s.ph)); });
        });
        // searchlights crossing
        ctx.save();
        ctx.globalCompositeOperation = 'lighter';
        for (var sl = 0; sl < 4; sl++) {
          var sa = -Math.PI / 2 + Math.sin(t * 0.6 + sl * 1.7) * 0.5;
          var sx = 200 + sl * 400;
          var g = ctx.createLinearGradient(sx, 560, sx + Math.cos(sa) * 700, 560 + Math.sin(sa) * 700);
          g.addColorStop(0, 'rgba(220,230,255,0.22)'); g.addColorStop(1, 'rgba(220,230,255,0)');
          ctx.fillStyle = g;
          ctx.beginPath(); ctx.moveTo(sx, 560);
          ctx.lineTo(sx + Math.cos(sa - 0.04) * 900, 560 + Math.sin(sa - 0.04) * 900);
          ctx.lineTo(sx + Math.cos(sa + 0.04) * 900, 560 + Math.sin(sa + 0.04) * 900); ctx.fill();
        }
        ctx.restore();
        // fireworks
        additive(ctx, function () {
          d.bursts.forEach(function (b) {
            var a = t - b.at;
            if (a < 0 || a > 1.6) return;
            var R = b.r * outCubic(Math.min(1, a / 0.7));
            for (var i = 0; i < 26; i++) {
              var ang = i * TAU / 26;
              dot(ctx, b.c, b.x + Math.cos(ang) * R, b.y + Math.sin(ang) * R + a * a * 30, 7, 1 - a / 1.6);
            }
            dot(ctx, '#ffffff', b.x, b.y, R * 0.5, 0.2 * (1 - a / 1.6));
          });
        });
        // the skyline: the needle, the saucer on its legs, the globe, a dome
        var floor = ctx.createLinearGradient(0, 560, 0, VH);
        floor.addColorStop(0, '#1c2244'); floor.addColorStop(1, '#0a0e20');
        ctx.fillStyle = floor; ctx.fillRect(0, 560, VW, VH - 560);
        ctx.fillStyle = '#2e386c';
        ctx.fillRect(386, 210, 14, 360);
        ctx.beginPath(); ctx.ellipse(393, 214, 70, 20, 0, 0, TAU); ctx.fill();
        ctx.fillStyle = '#2ad4c8'; ctx.fillRect(323, 212, 140, 4);
        additive(ctx, function () {
          for (var w = 0; w < 9; w++) dot(ctx, '#ffe8b0', 340 + w * 13, 220, 5, 0.7);
          dot(ctx, '#ff3a2a', 393, 186, 10, (t % 1.4) < 0.3 ? 1 : 0.2);
        });
        ctx.strokeStyle = '#2e386c'; ctx.lineWidth = 14;
        for (var lg = -1; lg <= 1; lg += 2) {
          ctx.beginPath(); ctx.moveTo(800 + lg * 120, 570); ctx.lineTo(800 + lg * 90, 420); ctx.stroke();
        }
        ctx.fillStyle = '#343f7a';
        ctx.beginPath(); ctx.ellipse(800, 410, 230, 46, 0, 0, TAU); ctx.fill();
        ctx.fillStyle = '#3c488a';
        ctx.beginPath(); ctx.ellipse(800, 376, 110, 30, 0, Math.PI, TAU); ctx.fill();
        ctx.fillStyle = '#2ad4c8'; ctx.fillRect(570, 408, 460, 5);
        ctx.fillStyle = '#ff5aa8'; ctx.fillRect(690, 374, 220, 4);
        additive(ctx, function () {
          for (var rb = 0; rb < 22; rb++) {
            var on = (rb + Math.floor(t * 10)) % 4 === 0;
            dot(ctx, on ? '#ffffff' : '#ffd23a', 590 + rb * 20, 418, on ? 9 : 5, on ? 1 : 0.6);
          }
          dot(ctx, '#2ad4c8', 800, 470, 220, 0.12);
        });
        ctx.strokeStyle = '#4a5590'; ctx.lineWidth = 5;
        ctx.beginPath(); ctx.arc(1240, 430, 95, 0, TAU); ctx.stroke();
        ctx.beginPath(); ctx.ellipse(1240, 430, 40, 95, 0, 0, TAU); ctx.stroke();
        ctx.beginPath(); ctx.ellipse(1240, 430, 95, 30, 0, 0, TAU); ctx.stroke();
        ctx.fillStyle = '#28305e';
        ctx.beginPath(); ctx.ellipse(1480, 570, 110, 90, 0, Math.PI, TAU); ctx.fill();
        ctx.beginPath(); ctx.ellipse(130, 570, 90, 60, 0, Math.PI, TAU); ctx.fill();
        // the neon doubled in the wet terrazzo, and the crowd's heads
        ctx.save(); ctx.globalAlpha = 0.25;
        ctx.fillStyle = '#2ad4c8'; ctx.fillRect(570, 640, 460, 4);
        ctx.fillStyle = '#ff5aa8'; ctx.fillRect(690, 668, 220, 3);
        ctx.restore();
        ctx.fillStyle = '#0a0e20';
        for (var hd = 0; hd < 40; hd++) {
          var hx = (hd * 97) % VW, hy = 700 + (hd % 3) * 14;
          ctx.beginPath(); ctx.arc(hx, hy, 14, 0, TAU); ctx.fill();
          ctx.fillRect(hx - 18, hy + 10, 36, 60);
        }
        // palm-poles along the front
        for (var pp = 0; pp < 9; pp++) {
          var px = 90 + pp * 180;
          ctx.fillStyle = '#2a3058'; ctx.fillRect(px - 3, 470, 6, 110);
          additive(ctx, function () {
            for (var fr = 0; fr < 6; fr++) {
              var fa = -Math.PI / 2 + (fr - 2.5) * 0.45;
              ctx.strokeStyle = ['#2ad4c8', '#ff5aa8', '#ffd23a', '#ff8a2a'][(pp + fr) % 4]; ctx.lineWidth = 4;
              ctx.beginPath(); ctx.moveTo(px, 470); ctx.lineTo(px + Math.cos(fa) * 40, 470 + Math.sin(fa) * 26 + 18); ctx.stroke();
            }
          });
        }
        // the monorail beam, and the train swooshing across it
        ctx.fillStyle = '#c8d0d8'; ctx.fillRect(0, 300, VW, 10);
        var tk = seg(t, 2.2, 2.95);
        if (tk > 0 && tk < 1) {
          var tx = lerp(-700, VW + 100, tk);
          ctx.fillStyle = 'rgba(244,246,248,0.25)'; ctx.fillRect(tx - 500, 262, 500, 34);
          ctx.fillStyle = '#f4f6f8';
          K.roundRect(ctx, tx, 258, 600, 42, 20); ctx.fill();
          ctx.fillStyle = '#d8402a'; ctx.fillRect(tx + 10, 284, 570, 6);
          ctx.fillStyle = '#a8e8ff';
          for (var wn = 0; wn < 12; wn++) ctx.fillRect(tx + 30 + wn * 46, 266, 34, 12);
        }
        // the newsreel's leader, then the starburst wipe that tears it away
        var wipe = seg(t, 0.85, 1.3);
        if (wipe < 1) {
          ctx.save();
          if (wipe > 0) {
            ctx.beginPath(); ctx.rect(0, 0, VW, VH);
            star(ctx, 800, 450, 60 + wipe * 900, 160 + wipe * 1500, 12, t);
            ctx.clip('evenodd');
          }
          var flick = 0.85 + 0.15 * Math.sin(t * 60);
          ctx.fillStyle = 'rgba(' + Math.round(70 * flick) + ',' + Math.round(62 * flick) + ',' + Math.round(52 * flick) + ',1)';
          ctx.fillRect(0, 0, VW, VH);
          ctx.strokeStyle = '#d8d0c0'; ctx.lineWidth = 6;
          ctx.beginPath(); ctx.arc(800, 450, 220, 0, TAU); ctx.stroke();
          ctx.beginPath(); ctx.arc(800, 450, 180, 0, TAU); ctx.stroke();
          ctx.beginPath(); ctx.moveTo(500, 450); ctx.lineTo(1100, 450); ctx.moveTo(800, 150); ctx.lineTo(800, 750); ctx.stroke();
          var sweep = (t * 3.4) % 1;
          ctx.fillStyle = 'rgba(30,26,22,0.5)';
          ctx.beginPath(); ctx.moveTo(800, 450); ctx.arc(800, 450, 218, -Math.PI / 2, -Math.PI / 2 + sweep * TAU); ctx.fill();
          ctx.fillStyle = '#f0e8d8'; ctx.font = 'bold 220px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillText(String(Math.max(1, 3 - Math.floor(t / 0.3))), 800, 460);
          ctx.fillStyle = 'rgba(255,255,255,0.18)';
          d.grain.forEach(function (gr, i) { if ((i + Math.floor(t * 24)) % 3 === 0) ctx.fillRect(gr.x, gr.y, gr.s, gr.s); });
          ctx.fillStyle = 'rgba(255,255,255,0.12)';
          for (var sc = 0; sc < 3; sc++) ctx.fillRect((Math.floor(t * 24) * 97 + sc * 431) % VW, 0, 2, VH);
          ctx.restore();
          if (wipe > 0) {
            ctx.save(); ctx.globalCompositeOperation = 'lighter';
            ctx.strokeStyle = '#2ad4c8'; ctx.lineWidth = 10;
            star(ctx, 800, 450, 60 + wipe * 900, 160 + wipe * 1500, 12, t); ctx.stroke();
            ctx.restore();
          }
        }
        // TOMORROW, TODAY! -- the card that flies in and away
        var cin = seg(t, 1.15, 1.55), cout = seg(t, 2.05, 2.35);
        if (cin > 0 && cout < 1) {
          ctx.save();
          var sc2 = cin < 1 ? outBack(cin) : 1;
          ctx.translate(800 + cout * 1400, 430 - cout * 200);
          ctx.rotate(-0.12 + cout * 0.4);
          ctx.scale(sc2, sc2);
          ctx.fillStyle = '#ff5aa8';
          ctx.beginPath(); ctx.moveTo(-560, 40); ctx.quadraticCurveTo(-80, -200, 560, -60); ctx.lineTo(540, 40); ctx.quadraticCurveTo(-60, -70, -520, 130); ctx.closePath(); ctx.fill();
          ctx.fillStyle = '#ffd23a';
          star(ctx, -470, -60, 26, 70, 8, t * 2); ctx.fill();
          star(ctx, 480, 90, 18, 50, 8, -t * 2); ctx.fill();
          ctx.font = 'italic bold 112px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillStyle = '#18204a'; ctx.fillText('TOMORROW,', 8, -28);
          ctx.fillStyle = '#2ad4c8'; ctx.fillText('TOMORROW,', 0, -36);
          ctx.fillStyle = '#18204a'; ctx.fillText('TODAY!', 128, 84);
          ctx.fillStyle = '#f4f6f8'; ctx.fillText('TODAY!', 120, 76);
          ctx.restore();
        }
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'The Tomorrow Fair').toUpperCase();
        var s0 = seg(t, 3.05, 3.5);
        if (s0 <= 0) return;
        var drop = outBack(s0);
        var on = sputter(t, 3.15, 3);
        ctx.save();
        ctx.translate(800, lerp(-200, 590, Math.min(1, drop)) + (drop > 1 ? (drop - 1) * 80 : 0));
        // the googie sign: a boomerang board on a slanted pylon
        ctx.fillStyle = '#c8d0d8'; ctx.fillRect(-14, 60, 28, 300);
        ctx.fillStyle = '#18204a';
        ctx.beginPath(); ctx.moveTo(-460, -150); ctx.lineTo(420, -190); ctx.lineTo(480, 30); ctx.lineTo(-420, 80); ctx.closePath(); ctx.fill();
        ctx.strokeStyle = '#f4f6f8'; ctx.lineWidth = 8; ctx.stroke();
        // chasing bulbs round its edge
        var corners = [[-460, -150], [420, -190], [480, 30], [-420, 80]];
        var total = 0, lens = [];
        for (var c = 0; c < 4; c++) {
          var a = corners[c], b = corners[(c + 1) % 4];
          lens.push(Math.hypot(b[0] - a[0], b[1] - a[1])); total += lens[c];
        }
        var bulbs = 56;
        additive(ctx, function () {
          for (var i = 0; i < bulbs; i++) {
            var s = i * total / bulbs, k = 0;
            while (s > lens[k]) { s -= lens[k]; k++; }
            var A = corners[k], B = corners[(k + 1) % 4], u = s / lens[k];
            var lit = (i + Math.floor(t * 12)) % 3 === 0;
            dot(ctx, lit ? '#fff2c0' : '#ffd23a', A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u, lit ? 18 : 9, (lit ? 1 : 0.5) * on);
          }
        });
        ctx.fillStyle = '#ff8a2a';
        star(ctx, 450, -170, 30, 80, 10, t * 1.5); ctx.fill();
        var size = fitSize(ctx, name, 'italic bold #px ' + K.HEAVY, 108, 780, 0.06);
        ctx.font = 'italic bold ' + size + 'px ' + K.HEAVY;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.save(); ctx.rotate(-0.05);
        ctx.shadowColor = '#2ad4c8'; ctx.shadowBlur = 30 * on;
        ctx.fillStyle = on > 0.5 ? '#eafffc' : '#4a5a6a';
        K.spaced(ctx, name, 0, -55, size * 0.06);
        ctx.restore();
        ctx.font = 'bold 30px ' + K.HEAVY;
        ctx.fillStyle = on > 0.5 ? '#ff5aa8' : '#4a3a4a';
        K.spaced(ctx, 'A WORLD’S FAIR OF THE FUTURE', 0, 40, 6);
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
    Thumbs.registerWorld('br_tomorrow', {
      camera: [[-34, 9, 30], [12, 14, -14], 60],
      sky: { top: '#060a22', horizon: '#3a3a78', sun: [0.25, 0.7, 0.4], clouds: 0.1, tint: '#c8d4ff' },
      build: function (parts, k) {
        var neons = ['#2ad4c8', '#ff5aa8', '#ffd23a', '#ff8a2a'];
        k.box([0, -0.5, 0], [220, 1, 180], '#cfc8bc', { st: 1 });
        // lawns either side, the plaza a step up, the avenue's stripes
        k.box([-30, 0.3, 30], [70, 0.6, 22], '#2f6a44', { st: 1, m: 'grass' });
        k.box([40, 0.3, -48], [90, 0.6, 30], '#2f6a44', { st: 1, m: 'grass' });
        k.box([10, 1, -20], [120, 2, 12], '#ddd5c9', { st: 1 });
        k.box([10, 0.03, 4], [160, 0.06, 2.4], '#ff5aa8');
        k.box([10, 0.03, -2], [160, 0.06, 0.6], '#2ad4c8');
        k.box([10, 0.03, 10], [160, 0.06, 0.6], '#2ad4c8');
        // the saucer on its legs, its escalator
        var sx = 24, sz = -12;
        for (var a = -1; a <= 1; a += 2) {
          for (var b = -1; b <= 1; b += 2) k.box([sx + a * 9, 7, sz + b * 11], [1.6, 14, 1.6], '#c8d0d8', { m: 'metal' });
        }
        k.shape('hemi', [sx, 11, sz], [40, 6, 40], '#c8d0d8', { r: [Math.PI, 0, 0], m: 'metal' });
        k.shape('cyl', [sx, 14.6, sz], [40, 1.4, 40], '#f4f6f8', { st: 1 });
        k.shape('cyl', [sx, 14.2, sz], [40.6, 0.5, 40.6], '#2ad4c8', { m: 'neon' });
        k.shape('cyl', [sx, 21, sz], [22, 1.2, 22], '#e0e4ec');
        k.shape('cyl', [sx, 20.5, sz], [22.6, 0.4, 22.6], '#ff5aa8', { m: 'neon' });
        for (var c = 0; c < 6; c++) {
          var ca = c * Math.PI / 3 + 0.3;
          k.shape('cyl', [sx + Math.cos(ca) * 9, 17.8, sz + Math.sin(ca) * 9], [0.8, 5.2, 0.8], '#c8d0d8', { m: 'metal' });
        }
        k.shape('bowl', [sx, 23.5, sz], [4, 1.2, 4], '#e8ecf0', { r: [0.9, 0, 0], m: 'metal' });
        // the moon dome on its stepped base, nearer
        k.shape('cyl', [40, 0.8, 26], [26, 1.6, 26], '#d0d4dc', { st: 1 });
        k.shape('cyl', [40, 2.2, 26], [22, 1.2, 22], '#e0e4ea', { st: 1 });
        k.shape('cyl', [40, 6.2, 26], [18, 7, 18], '#f4f6f8');
        k.shape('cyl', [40, 8.4, 26], [18.3, 0.6, 18.3], '#2ad4c8', { m: 'neon' });
        k.shape('hemi', [40, 14.2, 26], [19, 9, 19], '#e8ecf4');
        k.shape('hemi', [40, 19, 26], [3, 1, 3], '#ffd23a', { m: 'neon' });
        // the needle with its restaurant behind
        k.shape('cyl', [-8, 20, -50], [2.4, 40, 2.4], '#c8d0d8', { m: 'metal' });
        k.shape('cyl', [-8, 41, -50], [15, 1.8, 15], '#f4f6f8');
        k.shape('cyl', [-8, 42.8, -50], [14.4, 1.8, 14.4], '#8ad8ff', { a: 0.6 });
        k.shape('cyl', [-8, 40.2, -50], [15.4, 0.4, 15.4], '#2ad4c8', { m: 'neon' });
        k.shape('cone', [-8, 46.4, -50], [8, 4, 8], '#e8ecf0');
        k.shape('sph', [-8, 49, -50], [1.2, 1.2, 1.2], '#ff3a2a', { m: 'neon' });
        // the monorail beam far behind, a train on it
        k.box([10, 28, -78], [240, 1.4, 2], '#e8ecf0');
        for (var pl = -3; pl <= 4; pl++) k.box([pl * 32, 14, -78], [1.6, 28, 1.6], '#c8d0d8', { m: 'metal' });
        k.box([30, 30.2, -78], [34, 2.8, 2.6], '#f4f6f8');
        k.box([30, 30.8, -76.6], [32, 0.9, 0.1], '#a8e8ff', { m: 'neon' });
        k.box([30, 29.4, -76.6], [34, 0.4, 0.1], '#d8402a');
        // palm-poles down the avenue, their neon fronds; lollipop trees
        for (var p = 0; p < 5; p++) {
          for (var side = 0; side < 2; side++) {
            var px = -26 + p * 15 + side * 7, pz = side ? -9 : 15;
            k.shape('cyl', [px, 5, pz], [0.4, 10, 0.4], '#c8d0d8', { m: 'metal' });
            for (var f = 0; f < 6; f++) {
              var fa = f * Math.PI / 3;
              k.box([px + Math.cos(fa) * 1.3, 9.6, pz + Math.sin(fa) * 1.3], [2.8, 0.25, 0.25], neons[(p + f + side) % 4],
                    { m: 'neon', r: [0, -fa, -0.35] });
            }
            k.shape('sph', [px, 10.2, pz], [0.9, 0.9, 0.9], '#fff6e0', { m: 'neon' });
          }
        }
        for (var tr = 0; tr < 5; tr++) {
          var tx = -46 + tr * 15, tz = -22 - (tr % 2) * 3;
          k.shape('cyl', [tx, 5.0, tz], [0.7, 6, 0.7], '#5a4a3e');
          k.shape('sph', [tx, 9.4, tz], [5, 4.4, 5], ['#2e6a46', '#3a7a4a'][tr % 2]);
        }
        k.shape('star', [-4, 14, 18], [5, 5, 1], '#ffd23a', { m: 'neon' });
        k.shape('cyl', [-4, 6.5, 18], [0.3, 13, 0.3], '#c8d0d8', { m: 'metal' });
        // a red runner home with blue's flag, a blue defender firing
        k.player(-14, 8, 1.5, { anim: 'run', time: 0.3, holding: flagItem('#0d69ac'), wear: cap('#c4281c') });
        k.player(10, 2, -1.9, { anim: 'run', time: 0.7, wear: cap('#0d69ac') });
        k.tracer([9.3, 4.2, 2.4], [-13.4, 3.8, 8.2]);
        // fireworks and the moon
        for (var fw = 0; fw < 16; fw++) {
          var fwa = fw * Math.PI * 2 / 16;
          k.shape('sph', [50 + Math.cos(fwa) * 7, 46 + Math.sin(fwa) * 7, -60], [1.1, 1.1, 1.1], '#ff5aa8', { m: 'neon' });
          k.shape('sph', [-30 + Math.cos(fwa) * 6, 40 + Math.sin(fwa) * 6, -70], [1, 1, 1], '#2ad4c8', { m: 'neon' });
        }
        k.shape('sph', [78, 56, -90], [9, 9, 9], '#f2eedc', { m: 'neon' });
      }
    });
  }
})(window);
