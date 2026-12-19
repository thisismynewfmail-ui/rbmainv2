/* Hollowmere Academy (Prop Panic) -- the place's own client script: its
   moving scenery, its arrival scene and its world-page picture
   (app/game/maps/events/prop_panic/academy.py builds the castle).

   Rigs (all drawn, none solid):
     academy_candles    floating candles over the great hall; they swirl
                        while a transfiguration holds
     academy_hourglass  the house points glasses: gems trickle, and the
                        seekers' and hiders' houses gain a handful at every
                        find and every taunt
     academy_portrait   painted people who watch you, wave, doze -- and one
                        who visits the frame next door
     academy_ghost      a ghost drifting through the walls on its rounds
     academy_books      a flock of books flapping round the library
     academy_cauldron   brews that bubble and steam (purple and foaming in a
                        transfiguration)
     academy_brushes    the kitchen's enchanted brush, spoon and knife
     academy_feathers   the charms class's floating feathers, and a pineapple
                        that dances on the desk
     academy_firebird   the headmaster's firebird: preens, burns, is reborn
     academy_chess      a chess set playing itself in the common room
     academy_bell       the bell in the bell tower, swinging; it tolls when
                        the spell is coming
     academy_orrery     the brass orrery on the astronomy deck
     academy_owl        owls on their rounds of the towers and the grounds
     academy_brooms     broom riders chasing a ball round the pitch
     academy_willow     the grumbling willow: its boughs lash at anyone close
     academy_wisps      will-o'-the-wisps in the wood, shy of people
     academy_stones     the standing stones' runes; stand at the centre...
     academy_serpent    something long in the loch
     academy_moonpath   the moon's glints on the water
     academy_boats      the rowing boats at the jetty */
(function (global) {
  'use strict';
  var NAME = 'Hollowmere Academy', ACCENT = '#b48aff';
  var GOLD = '#d8b048', VIOLET = '#5a3a8a', HOUSES = ['#2a4a9a', '#b8342a', '#3a7a3a', '#d8a830'];
  var TAU = Math.PI * 2;

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('pp_academy_hoot', function (vol) {
      this.tone({ type: 'sine', freq: 420, freqEnd: 380, dur: 0.32, gain: 0.1 * vol });
      this.later(420, function () { this.tone({ type: 'sine', freq: 400, freqEnd: 360, dur: 0.5, gain: 0.1 * vol }); });
    });
    GA.register('pp_academy_bong', function (vol) {
      this.tone({ type: 'sine', freq: 147, dur: 2.2, gain: 0.2 * vol });
      this.tone({ type: 'triangle', freq: 294, freqEnd: 290, dur: 1.4, gain: 0.08 * vol });
      this.tone({ type: 'sine', freq: 440, dur: 0.8, gain: 0.04 * vol });
    });
    GA.register('pp_academy_whoosh', function (vol) {
      this.noise({ filter: 'bandpass', freq: 300, freqEnd: 1400, dur: 0.6, gain: 0.12 * vol });
    });
    GA.register('pp_academy_rune', function (vol) {
      [523, 659, 784, 1047, 1319].forEach(function (f, i) {
        this.later(i * 90, function () { this.tone({ type: 'sine', freq: f, dur: 0.5, gain: 0.06 * vol }); });
      }, this);
    });
    GA.register('pp_academy_flame', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 200, dur: 0.9, gain: 0.2 * vol });
      this.tone({ type: 'sawtooth', freq: 110, freqEnd: 60, dur: 0.6, gain: 0.06 * vol });
    });
    GA.register('pp_academy_seal', function (vol) {
      this.noise({ filter: 'highpass', freq: 2000, dur: 0.08, gain: 0.2 * vol });
      [784, 988, 1175].forEach(function (f, i) {
        this.later(60 + i * 70, function () { this.tone({ type: 'triangle', freq: f, dur: 0.35, gain: 0.07 * vol }); });
      }, this);
    });
  }

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, wander = Rigs.wander;
    var approach = Rigs.approach;
    var PP = global.PPRigs || {};

    function twistOn(ctx) {
      var tw = ctx && ctx.twist ? ctx.twist() : null;
      return !!(tw && tw.phase === 'on');
    }
    function nearest(ctx, p, far) {
      var list = ctx && ctx.players ? ctx.players() : [];
      var best = null, bd = far || 1e9;
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos;
        var d = Math.hypot(q[0] - p[0], q[2] - p[2]);
        if (d < bd && Math.abs(q[1] - p[1]) < 14) { bd = d; best = list[i]; }
      }
      return best ? { p: best.pos, d: bd } : null;
    }
    /* A point on a closed Catmull-Rom loop through ``pts`` at u (0..1). */
    function loop(pts, u) {
      var n = pts.length, f = ((u % 1) + 1) % 1 * n, i = Math.floor(f), k = f - i;
      var p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
      var out = [];
      for (var a = 0; a < 3; a++) {
        out.push(0.5 * ((2 * p1[a]) + (-p0[a] + p2[a]) * k + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * k * k +
                        (-p0[a] + 3 * p1[a] - 3 * p2[a] + p3[a]) * k * k * k));
      }
      return out;
    }
    function loopLength(pts) {
      var len = 0;
      for (var i = 0; i < pts.length; i++) {
        var a = pts[i], b = pts[(i + 1) % pts.length];
        len += Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
      }
      return len;
    }

    // ------------------------------------------------ floating candles
    Rigs.register('academy_candles', function (spec, ctx) {
      var r = spec.area_rect, n = spec.n || 40, list = [];
      for (var i = 0; i < n; i++) {
        list.push({ x: r[0] + hash(i * 3.7 + 1) * (r[1] - r[0]), z: r[2] + hash(i * 5.3 + 2) * (r[3] - r[2]),
                    y: spec.p[1] + (hash(i * 7.1) - 0.5) * 3.0, s: 0.8 + hash(i * 1.3) * 0.5, ph: hash(i) * TAU });
      }
      var swirl = 0;
      var cx = (r[0] + r[1]) / 2, cz = (r[2] + r[3]) / 2;
      return {
        radius: Math.max(r[1] - r[0], r[3] - r[2]),
        at: [cx, spec.p[1], cz],
        update: function (dt) { swirl = approach(swirl, twistOn(ctx) ? 1 : 0, 1.2, dt); },
        draw: function (pen, t) {
          for (var i = 0; i < list.length; i++) {
            var c = list[i];
            var x = c.x, z = c.z;
            if (swirl > 0.01) {
              var a = Math.atan2(z - cz, x - cx) + swirl * t * 0.9, rr = Math.hypot(x - cx, z - cz);
              x = cx + Math.cos(a) * rr * (1 - swirl * 0.3);
              z = cz + Math.sin(a) * rr * (1 - swirl * 0.3);
            }
            var y = c.y + Math.sin(t * 0.8 + c.ph) * 0.6 + swirl * Math.sin(t * 2 + c.ph) * 2;
            var f = frame([x, y, z], 0, c.s);
            pen.part(f, 'cyl', [0, 0, 0], [0.32, 1.3, 0.32], '#f4ecd8');
            pen.part(f, 'cyl', [0, -0.66, 0], [0.42, 0.06, 0.42], '#e8dcc0');
            var k = 1 + 0.2 * Math.sin(t * 14 + c.ph * 3);
            pen.part(f, 'cone', [0, 0.85 + 0.12 * k, 0], [0.24, 0.36 * k, 0.24], swirl > 0.5 ? '#d8b4ff' : '#ffd27a', { m: 'neon' });
            if (pen.near) pen.part(f, 'sph', [0, 0.9, 0], [0.9, 0.9, 0.9], '#ffd27a', { m: 'neon', a: 0.12 });
          }
        }
      };
    });

    // ------------------------------------------------ house points
    Rigs.register('academy_hourglass', function (spec, ctx) {
      var level = 0.25 + hash(spec.p[0]) * 0.3, target = level, falling = [];
      function gain(k) {
        target = Math.min(0.95, target + k);
        for (var i = 0; i < 8; i++) falling.push({ y: 7.6, v: -2 - Math.random() * 3, x: (Math.random() - 0.5) * 0.6, z: (Math.random() - 0.5) * 0.6 });
      }
      return {
        radius: 20,
        event: function (kind, msg) {
          var round = ctx.round ? ctx.round() : null;
          var hiders = round ? round.hiders : 'red';
          var seekers = hiders === 'red' ? 'blue' : 'red';
          if (kind === 'pp_found' && spec.team === seekers) gain(0.05);
          if (kind === 'pp_taunt' && msg.why === 'taunt' && spec.team === hiders) gain(0.02);
          if (kind === 'phase' && msg.phase === 'setup') { target = 0.15; level = 0.15; }
        },
        update: function (dt, t) {
          level = approach(level, target, 0.6, dt);
          if (!spec.team && Math.random() < dt * 0.05) target = Math.min(0.9, target + 0.01);
          for (var i = falling.length - 1; i >= 0; i--) {
            var g = falling[i];
            g.v -= 18 * dt; g.y += g.v * dt;
            if (g.y < 0.6 + level * 3.0) falling.splice(i, 1);
          }
        },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          // the gems heaped in the lower bulb, a trickle from the top
          var h = 0.4 + level * 3.2;
          pen.part(f, 'box', [0, h / 2, 0], [2.6, h, 1.6], spec.colour, { m: 'glass', a: 0.9 });
          pen.part(f, 'box', [0, 6.4 - (1 - level) * 0.8, 0], [2.2, 1.6 * (1 - level) + 0.2, 1.2], spec.colour, { m: 'glass', a: 0.85 });
          for (var k = 0; k < 4; k++) {
            var yy = 4.6 - ((t * 3 + k * 0.4) % 1.4) * (4.4 - h) / 1.4;
            pen.part(f, 'sph', [Math.sin(k) * 0.1, yy, 0], [0.22, 0.22, 0.22], spec.colour, { m: 'neon' });
          }
          falling.forEach(function (g) {
            pen.part(f, 'sph', [g.x, g.y, g.z], [0.3, 0.3, 0.3], spec.colour, { m: 'neon' });
          });
        }
      };
    });

    // ------------------------------------------------ living portraits
    /* The sitters: little mannequins (static/js/game/mannequin.js) standing
       in their frames, told apart by their headgear -- a wizard's hat, a
       crown, a witch's hat, a bonnet. */
    var SITTERS = [
      { hat: 'wizard', hatColour: '#5a2a7a', band: GOLD }, { hat: 'crown' },
      { hat: 'beret', hatColour: '#8a2a2a', kit: [{ k: 'scarf', c: '#8a2a2a' }] }, { hat: 'witch' },
      { hat: 'wizard', hatColour: '#3a2a1a', band: '#8a6a3a', wear: ['specs'] }, { hat: 'bonnet', hatColour: '#f4f0e8', band: '#6a4a1a' }
    ];
    Rigs.register('academy_portrait', function (spec, ctx) {
      var who = SITTERS[(spec.who || 0) % SITTERS.length];
      var look = 0, nod = 0, away = 0;
      var seed = (spec.who || 0) * 13.7;
      return {
        radius: 30,
        update: function (dt, t) {
          var n = nearest(ctx, spec.p, 30);
          var want = 0;
          if (n) {
            var dx = n.p[0] - spec.p[0], dz = n.p[2] - spec.p[2];
            var c = Math.cos(spec.yaw || 0), s = Math.sin(spec.yaw || 0);
            want = Math.max(-0.7, Math.min(0.7, Math.atan2(dx * c - dz * s, dx * s + dz * c) * 0.6));
          }
          look = approach(look, want, 3, dt);
          nod = approach(nod, n ? 0 : 0.35 + 0.1 * Math.sin(t * 0.8), 1.5, dt);
          // one sitter wanders off to visit: the frame is empty for a while
          var cyc = (t + seed) % 90;
          away = approach(away, spec.who === 2 && cyc > 70 ? 1 : 0, 1.0, dt);
        },
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (away > 0.95 || !M) return;
          // standing in the picture (its canvas 3.6 by 4.6 behind), just
          // proud of the paint; walking out of the side of the frame to visit
          var f = frame(spec.p, spec.yaw || 0, 0.55);
          var g = child(f, [away * 7, -3.1, 0.62], 0, away > 0.02 ? Math.PI / 2 * Math.min(1, away * 6) : 0, 0);
          var n = nearest(ctx, spec.p, 14);
          var wave = n && Math.sin(t * 0.7 + seed) > 0.3;
          var o = M.merge(away > 0.02 ? PP.stride(away * 7, 0.4) : M.idle(t, seed), who, { t: t, turn: look, nod: nod });
          if (wave && away < 0.02) { var wv = M.wave(t, -1); o.ra = wv.ra; o.rx = wv.rx; }
          else if (away < 0.02) { o.aimL = [0.35, 0.95, 1.0]; o.aimR = [-0.35, 0.95, 1.0]; }
          PP.person(pen, g, o);
        }
      };
    });

    // ------------------------------------------------ the ghost
    Rigs.register('academy_ghost', function (spec) {
      var pts = spec.route_path, len = loopLength(pts), tint = spec.tint || '#e8f4ff';
      return {
        radius: len,
        at: pts[0],
        draw: function (pen, t) {
          var u = (t * 2.2 / len) % 1;
          var p = loop(pts, u), q = loop(pts, u + 0.01);
          var yaw = Math.atan2(q[0] - p[0], q[2] - p[2]);
          var fade = 0.35 + 0.15 * Math.sin(t * 0.9);
          p[1] += Math.sin(t * 1.4) * 0.6;
          var f = frame(p, yaw, 1);
          var o = { a: fade, m: 'glass' };
          pen.part(f, 'box', [0, 2.6, 0], [2.0, 2.2, 1.0], tint, o);
          pen.part(f, 'cone', [0, 0.9, -0.3], [1.8, 1.8, 1.0], tint, { a: fade * 0.7, m: 'glass', rx: Math.PI });
          pen.part(f, 'cyl', [0, 4.3, 0], [1.2, 1.2, 1.2], tint, o);
          pen.part(child(f, [-1.4, 3.4, 0.2], -1.2 + Math.sin(t * 2) * 0.3, 0, 0.3), 'box', [0, -0.9, 0], [0.8, 1.8, 0.8], tint, o);
          pen.part(child(f, [1.4, 3.4, 0.2], -1.2 - Math.sin(t * 2) * 0.3, 0, -0.3), 'box', [0, -0.9, 0], [0.8, 1.8, 0.8], tint, o);
          pen.part(f, 'box', [-0.25, 4.45, 0.6], [0.16, 0.22, 0.04], '#3a4a6a', { a: fade + 0.2 });
          pen.part(f, 'box', [0.25, 4.45, 0.6], [0.16, 0.22, 0.04], '#3a4a6a', { a: fade + 0.2 });
          pen.part(f, 'cone', [0, 5.3, 0], [1.0, 1.0, 1.0], tint, o);
        }
      };
    });

    // ------------------------------------------------ flying books
    Rigs.register('academy_books', function (spec) {
      var n = spec.n || 10, r = spec.r || 6, cols = ['#7a2a2a', '#2a4a6a', '#2a6a3a', '#c8a040', '#6a3a6a', '#3a3a3a'];
      return {
        radius: r + 10,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = t * 0.45 + i * TAU / n;
            var rr = r * (0.7 + 0.3 * Math.sin(i * 2.1 + t * 0.3));
            var p = [spec.p[0] + Math.cos(a) * rr, spec.p[1] + Math.sin(t * 0.9 + i) * 1.6 + (i % 3) * 0.8,
                     spec.p[2] + Math.sin(a) * rr];
            var f = frame(p, -a, 1);
            var flap = 0.4 + Math.sin(t * 7 + i) * 0.35;
            var c = cols[i % cols.length];
            pen.part(f, 'box', [0, 0, 0], [0.2, 0.25, 1.3], '#f4ecd8');
            pen.part(child(f, [-0.1, 0, 0], 0, 0, flap), 'box', [-0.5, 0, 0], [1.0, 0.08, 1.4], c);
            pen.part(child(f, [0.1, 0, 0], 0, 0, -flap), 'box', [0.5, 0, 0], [1.0, 0.08, 1.4], c);
          }
        }
      };
    });

    // ------------------------------------------------ cauldron brews
    Rigs.register('academy_cauldron', function (spec, ctx) {
      var seed = hash(spec.p[0] * 3.1 + spec.p[2]);
      return {
        radius: 12,
        draw: function (pen, t) {
          var spell = twistOn(ctx);
          var brew = spell ? '#b46aff' : (spec.brew || '#6ae07a');
          for (var i = 0; i < 5; i++) {
            var k = (t * (spell ? 1.4 : 0.7) + i / 5 + seed) % 1;
            var a = i * 2.4 + seed * 9;
            var s = 0.25 + k * 0.4;
            pen.r.pushRaw('sph', spec.p[0] + Math.cos(a) * 0.45, spec.p[1] + k * (spell ? 2.2 : 0.9), spec.p[2] + Math.sin(a) * 0.45,
                          0, 0, 0, s, s, s, Rigs.rgb(brew), 1 - k, 0, 2, 0, null);
          }
          if (PP.puff) {
            for (var j = 0; j < 3; j++) {
              var kk = (t * 0.35 + j / 3 + seed) % 1;
              PP.puff(pen, [spec.p[0] + Math.sin(t + j) * 0.4, spec.p[1] + 0.6 + kk * 4, spec.p[2]], kk, 1.6, spell ? '#e0c8ff' : '#e8f4e8', 0.35);
            }
          }
        }
      };
    });

    // ------------------------------------------------ the enchanted kitchen
    Rigs.register('academy_brushes', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var y = spec.p[1];
          // a brush scrubbing a pot on the first table
          var f = frame([spec.p[0] - 4.0, y + 3.0, spec.p[2] - 7.0], 0, 1);
          pen.part(f, 'cyl', [0, 0.5, 0], [1.6, 1.0, 1.6], '#6a6a72', { m: 'metal' });
          var b = child(f, [Math.sin(t * 6) * 0.5, 1.3 + Math.abs(Math.sin(t * 6)) * 0.2, Math.cos(t * 6) * 0.3], 0, t * 6 * 0.2, 0.3);
          pen.part(b, 'box', [0, 0, 0], [1.2, 0.3, 0.6], '#a07a52');
          pen.part(b, 'box', [0, -0.2, 0], [1.1, 0.16, 0.5], '#e8d8a0');
          // a spoon stirring the hearth's pot
          var s = frame([spec.p[0], y + 2.2, spec.p[2] - 16.4], t * 1.6, 1);
          pen.part(child(s, [0.4, 0, 0], 0.3, 0, 0), 'box', [0, 1.2, 0], [0.16, 2.6, 0.16], '#8a6a44');
          // a knife chopping on the second table, carrots hopping
          var kf = frame([spec.p[0] + 3.0, y + 3.0, spec.p[2] + 7.0], 0, 1);
          var chop = Math.max(0, Math.sin(t * 9));
          pen.part(kf, 'box', [0, 0.05, 0], [2.4, 0.1, 1.4], '#c8a070');
          pen.part(child(kf, [0, 0.4 + chop * 0.6, 0], 0, 0, 0), 'box', [0, 0, 0], [1.4, 0.4, 0.06], '#d8dce0', { m: 'metal' });
          for (var i = 0; i < 4; i++) {
            pen.part(kf, 'cyl', [-0.9 + i * 0.25, 0.15 + (i === Math.floor(t * 3) % 4 ? chop * 0.3 : 0), 0.3], [0.2, 0.12, 0.2], '#f08a2a');
          }
        }
      };
    });

    // ------------------------------------------------ floating feathers
    Rigs.register('academy_feathers', function (spec, ctx) {
      return {
        radius: 30,
        draw: function (pen, t) {
          for (var i = 0; i < 5; i++) {
            var p = [spec.p[0] - 14 + i * 4, spec.p[1] + Math.sin(t * 0.9 + i) * 1.2 + (twistOn(ctx) ? 2 : 0),
                     spec.p[2] + Math.cos(t * 0.6 + i * 1.7) * 3];
            var f = frame(p, t * 0.3 + i, 1);
            pen.part(child(f, [0, 0, 0], Math.sin(t * 2 + i) * 0.5, 0, Math.cos(t * 1.7 + i) * 0.4), 'box', [0, 0, 0], [0.1, 0.12, 1.6], '#f8f6f0');
            pen.part(f, 'box', [0, 0, -0.6], [0.04, 0.04, 0.6], '#c8c0b0');
          }
          // the dancing pineapple on the professor's desk
          var d = frame([spec.p[0] + 15.0, spec.p[1] - 3.1 + Math.abs(Math.sin(t * 5)) * 0.4, spec.p[2] + 1.4], Math.sin(t * 2.5) * 0.8, 1);
          pen.part(d, 'sph', [0, 0.5, 0], [0.8, 1.0, 0.8], '#d8a830');
          pen.part(d, 'cone', [0, 1.3, 0], [0.5, 0.7, 0.5], '#3a8a3a');
          pen.part(child(d, [-0.3, 0.1, 0], 0, 0, Math.sin(t * 10) * 0.6), 'box', [0, -0.2, 0], [0.1, 0.4, 0.1], '#8a6a2a');
          pen.part(child(d, [0.3, 0.1, 0], 0, 0, -Math.sin(t * 10) * 0.6), 'box', [0, -0.2, 0], [0.1, 0.4, 0.1], '#8a6a2a');
        }
      };
    });

    // ------------------------------------------------ the firebird
    Rigs.register('academy_firebird', function (spec, ctx) {
      var said = -1;
      return {
        radius: 30,
        draw: function (pen, t) {
          var cyc = t % 60, burn = cyc > 50 ? (cyc - 50) / 4 : 0, reborn = cyc > 54 ? (cyc - 54) / 6 : 1;
          var slot = Math.floor(t / 60);
          if (cyc > 50 && said !== slot) {
            said = slot;
            if (ctx.sound) ctx.sound('pp_academy_flame', spec.p, 0.6);
          }
          var f = frame(spec.p, (spec.yaw || 0) + Math.sin(t * 0.4) * 0.3, cyc > 54 ? 0.4 + reborn * 0.6 : 1);
          if (cyc < 54) {
            var flap = twistOn(ctx) ? Math.sin(t * 10) * 0.8 : Math.sin(t * 0.7) * 0.1;
            pen.part(f, 'sph', [0, 0.9, 0], [1.0, 1.2, 1.6], '#d8402a');
            pen.part(f, 'sph', [0, 1.7, 0.5], [0.7, 0.7, 0.7], '#e8682a');
            pen.part(f, 'cone', [0, 1.65, 0.95], [0.2, 0.4, 0.2], GOLD, { rx: Math.PI / 2 });
            pen.part(f, 'cone', [0, 2.2, 0.4], [0.3, 0.6, 0.2], GOLD);
            pen.part(child(f, [-0.5, 1.1, 0], 0, 0, flap - 0.2), 'box', [-0.4, 0, 0], [0.9, 0.12, 1.2], '#c8302a');
            pen.part(child(f, [0.5, 1.1, 0], 0, 0, -flap + 0.2), 'box', [0.4, 0, 0], [0.9, 0.12, 1.2], '#c8302a');
            pen.part(child(f, [0, 0.6, -0.7], -0.6 + Math.sin(t) * 0.1, 0, 0), 'box', [0, 0, -1.2], [0.5, 0.1, 2.4], GOLD);
          } else {
            pen.part(f, 'sph', [0, 0.5, 0], [0.8, 0.8, 0.8], '#8a8a8a');
            pen.part(f, 'sph', [0, 1.1, 0.2], [0.5, 0.5, 0.5], '#e8682a');
          }
          if (burn > 0 && burn < 1.2 && PP.flame) {
            for (var i = 0; i < 4; i++) PP.flame(pen, [spec.p[0] + Math.cos(i * 1.6) * 0.5, spec.p[1] + 0.2, spec.p[2] + Math.sin(i * 1.6) * 0.5], t, 1.6 + burn, i);
          }
        }
      };
    });

    // ------------------------------------------------ the chess set
    Rigs.register('academy_chess', function (spec) {
      var cell = 0.5;
      var pieces = [[0, 0, 0, 'r'], [7, 0, 0, 'r'], [3, 0, 0, 'k'], [4, 0, 0, 'q'], [1, 1, 0, 'p'], [5, 1, 0, 'p'],
                    [0, 7, 1, 'r'], [6, 7, 1, 'r'], [4, 7, 1, 'k'], [3, 6, 1, 'q'], [2, 6, 1, 'p'], [6, 6, 1, 'p']];
      return {
        radius: 20,
        draw: function (pen, t) {
          var turn = Math.floor(t / 4), k = Math.min(1, (t % 4) / 1.2);
          var f = frame(spec.p, 0, 1);
          pieces.forEach(function (pc, i) {
            var mover = i === turn % pieces.length;
            var dx = mover ? Math.round(hash(turn * 3 + i) * 2 - 1) : 0, dz = mover ? (pc[2] ? -1 : 1) : 0;
            var x = pc[0] + dx * k, z = pc[1] + dz * k;
            x = Math.max(0, Math.min(7, x)); z = Math.max(0, Math.min(7, z));
            var hop = mover ? Math.sin(k * Math.PI) * 0.4 : 0;
            var c = pc[2] ? '#2a2a32' : '#f4f0e8';
            var h = { r: 0.5, k: 0.8, q: 0.7, p: 0.36 }[pc[3]];
            var p = [(x - 3.5) * cell, hop, (z - 3.5) * cell];
            pen.part(f, 'cyl', [p[0], p[1] + h / 2, p[2]], [0.3, h, 0.3], c);
            pen.part(f, 'sph', [p[0], p[1] + h + 0.08, p[2]], [0.22, 0.22, 0.22], pc[3] === 'k' ? GOLD : c);
          });
        }
      };
    });

    // ------------------------------------------------ the bell
    Rigs.register('academy_bell', function (spec, ctx) {
      var swing = 0, push = 0;
      return {
        radius: 80,
        event: function (kind, msg) {
          if (kind === 'pp_tw' && msg.phase === 'warn') {
            push = 1;
            if (ctx.sound) ctx.sound('pp_academy_bong', spec.p, 1);
          }
        },
        update: function (dt, t) {
          push = Math.max(0, push - dt * 0.15);
          swing = 0.08 * Math.sin(t * 0.9) + push * 0.7 * Math.sin(t * 2.6);
        },
        draw: function (pen) {
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'box', [0, 6.5, 0], [12, 1.0, 1.0], '#4a2e1a');
          var b = child(f, [0, 6.0, 0], swing, 0, 0);
          pen.part(b, 'bell', [0, -3.4, 0], [6.0, 6.0, 6.0], '#b8863a', { m: 'metal' });
          pen.part(child(b, [0, -4.4, 0], -swing * 0.6, 0, 0), 'sph', [0, -2.4, 0], [1.2, 1.2, 1.2], '#5a4a2a', { m: 'metal' });
        }
      };
    });

    // ------------------------------------------------ the orrery
    Rigs.register('academy_orrery', function (spec) {
      var planets = [[2.2, 0.5, '#c8a878', 1.4], [3.4, 0.7, '#3a7ad8', 0.9], [4.6, 0.6, '#c8502a', 0.6], [6.0, 1.1, '#d8a868', 0.35], [7.2, 0.9, '#8ad8e8', 0.22]];
      return {
        radius: 20,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'cyl', [0, 0.3, 0], [3.0, 0.6, 3.0], '#4a2e1a');
          pen.part(f, 'cyl', [0, 2.2, 0], [0.4, 3.4, 0.4], GOLD, { m: 'metal' });
          pen.part(f, 'sph', [0, 4.6, 0], [1.6, 1.6, 1.6], '#ffd86a', { m: 'neon' });
          planets.forEach(function (pl, i) {
            var arm = child(f, [0, 3.9 - i * 0.15, 0], 0, t * pl[3] + i, 0);
            pen.part(arm, 'box', [pl[0] / 2, 0, 0], [pl[0], 0.1, 0.1], GOLD, { m: 'metal' });
            pen.part(arm, 'box', [pl[0], 0.35, 0], [0.1, 0.7, 0.1], GOLD, { m: 'metal' });
            pen.part(arm, 'sph', [pl[0], 0.7 + pl[1] / 2, 0], [pl[1], pl[1], pl[1]], pl[2]);
            if (i === 1) pen.part(child(arm, [pl[0], 0.7 + pl[1] / 2, 0], 0, t * 3, 0), 'sph', [0.7, 0, 0], [0.25, 0.25, 0.25], '#e8e8e8');
            if (i === 3) pen.part(child(arm, [pl[0], 0.7 + pl[1] / 2, 0], 0.4, 0, 0.2), 'torus', [0, 0, 0], [2.0, 0.1, 2.0], '#e8d8a8');
          });
        }
      };
    });

    // ------------------------------------------------ owls on their rounds
    Rigs.register('academy_owl', function (spec, ctx) {
      var pts = spec.route_path, len = loopLength(pts), seed = spec.seed || 0, hooted = -1;
      return {
        radius: len,
        at: pts[0],
        draw: function (pen, t) {
          var u = ((t + seed * 17) * 9 / len) % 1;
          var p = loop(pts, u), q = loop(pts, u + 0.005);
          var yaw = Math.atan2(q[0] - p[0], q[2] - p[2]);
          var glide = Math.sin(t * 0.5 + seed) > 0.2;
          var f = frame(p, yaw, 1.4);
          if (PP.bird) PP.bird(pen, f, glide ? 0.2 : t * 6 + seed, seed % 2 ? '#f4f0e8' : '#8a6a4a',
                               { head: seed % 2 ? '#f8f6f0' : '#a8865a', beak: '#e8c83a', wing: seed % 2 ? '#e8e4d8' : '#7a5a3a' });
          var slot = Math.floor(t / 23 + seed);
          if (slot !== hooted && hash(slot) < 0.3 && ctx.sound) {
            hooted = slot;
            ctx.sound('pp_academy_hoot', p, 0.7);
          }
        }
      };
    });

    // ------------------------------------------------ broom riders
    Rigs.register('academy_brooms', function (spec) {
      var n = spec.n || 4, rx = spec.rx || 30, rz = spec.rz || 16;
      return {
        radius: rx + 20,
        draw: function (pen, t) {
          // the ball they chase, zipping about
          var bu = t * 0.33;
          var ball = [spec.p[0] + Math.cos(bu) * rx * 0.9 + Math.sin(t * 1.3) * 4, spec.p[1] + 4 + Math.sin(t * 1.7) * 3,
                      spec.p[2] + Math.sin(bu * 1.4) * rz * 0.9];
          pen.r.pushRaw('sph', ball[0], ball[1], ball[2], 0, 0, 0, 1.1, 1.1, 1.1, Rigs.rgb('#c8302a'), 1, 0, 0, 0, null);
          for (var i = 0; i < n; i++) {
            var u = t * 0.33 - 0.25 - i * 0.18;
            var p = [spec.p[0] + Math.cos(u) * rx * (0.9 - i * 0.04) + Math.sin(t + i) * 2, spec.p[1] + Math.sin(t * 1.2 + i * 1.7) * 3 + i,
                     spec.p[2] + Math.sin(u * 1.4) * rz * (0.9 - i * 0.04)];
            var q = [spec.p[0] + Math.cos(u + 0.02) * rx * (0.9 - i * 0.04), p[1], spec.p[2] + Math.sin((u + 0.02) * 1.4) * rz * (0.9 - i * 0.04)];
            var f = frame(p, Math.atan2(q[0] - p[0], q[2] - p[2]), 0.7);
            var roll = Math.sin(t * 1.2 + i) * 0.3;
            var g = child(f, [0, 0, 0], 0, 0, roll);
            pen.part(g, 'box', [0, 0, 0], [0.3, 0.3, 6.0], '#8a6a44');
            pen.part(g, 'cone', [0, 0, -3.6], [1.4, 1.6, 1.4], '#c8a050', { rx: -Math.PI / 2 });
            // the rider astride the handle, leaning in over it, both hands on
            // it ahead, the house scarf on
            var M = global.Mannequin;
            if (M) {
              var rf = child(g, [0, 0.15, -0.9], 0, 0, 0);
              var ro = { sit: 'astride', seat: 0, scale: 0.78, t: t, lean: 0.35, nod: -0.25, kit: [{ k: 'scarf', c: HOUSES[i % 4] }],
                         hat: i % 2 ? 'wizard' : null, hatColour: '#2a2a3a', band: HOUSES[i % 4] };
              ro.aimL = PP.reach(rf, ro, Rigs.point(g, [0.1, 0.1, 1.1]));
              ro.aimR = PP.reach(rf, ro, Rigs.point(g, [-0.1, 0.1, 0.75]));
              PP.person(pen, rf, ro);
            }
          }
        }
      };
    });

    // ------------------------------------------------ the grumbling willow
    Rigs.register('academy_willow', function (spec, ctx) {
      var anger = 0;
      return {
        radius: 30,
        update: function (dt) {
          var n = nearest(ctx, spec.p, 14);
          anger = approach(anger, n ? 1 : 0, n ? 2.5 : 0.6, dt);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          for (var i = 0; i < 9; i++) {
            var a = i * TAU / 9;
            var lash = Math.sin(t * (1 + anger * 4) + i * 1.3) * (0.15 + anger * 0.7);
            var bough = child(f, [Math.cos(a) * 2.4, 0.6, Math.sin(a) * 2.4], 0, -a + Math.PI / 2, 0);
            var b1 = child(bough, [0, 0, 0], -0.5 + lash * 0.3, 0, 0);
            pen.part(b1, 'box', [0, 0, 2.2], [0.6, 0.6, 4.4], '#4a3a28');
            var b2 = child(b1, [0, 0, 4.4], 0.9 + lash, 0, 0);
            pen.part(b2, 'box', [0, 0, 2.0], [0.4, 0.4, 4.0], '#4a3a28');
            pen.part(b2, 'sph', [0, 0, 3.6], [2.2, 1.6, 2.2], '#4a6a32');
          }
        }
      };
    });

    // ------------------------------------------------ will-o'-the-wisps
    Rigs.register('academy_wisps', function (spec, ctx) {
      var n = spec.n || 6, spread = spec.spread || 30, list = [];
      for (var i = 0; i < n; i++) list.push({ x: (hash(i * 2.3 + spec.p[2]) - 0.5) * spread, z: (hash(i * 4.1 + spec.p[0]) - 0.5) * spread, ph: hash(i) * TAU, dx: 0, dz: 0 });
      return {
        radius: spread + 20,
        update: function (dt) {
          var players = ctx.players ? ctx.players() : [];
          list.forEach(function (w) {
            var wx = spec.p[0] + w.x + w.dx, wz = spec.p[2] + w.z + w.dz, fx = 0, fz = 0;
            players.forEach(function (pl) {
              var d = Math.hypot(pl.pos[0] - wx, pl.pos[2] - wz);
              if (d < 10 && d > 0.1) { fx -= (pl.pos[0] - wx) / d * (10 - d); fz -= (pl.pos[2] - wz) / d * (10 - d); }
            });
            w.dx = approach(w.dx, Math.max(-14, Math.min(14, w.dx + fx)), 1.2, dt);
            w.dz = approach(w.dz, Math.max(-14, Math.min(14, w.dz + fz)), 1.2, dt);
          });
        },
        draw: function (pen, t) {
          list.forEach(function (w, i) {
            var p = [spec.p[0] + w.x + w.dx + Math.sin(t * 0.5 + w.ph) * 3, spec.p[1] + 1.5 + Math.sin(t * 1.1 + w.ph) * 1.2,
                     spec.p[2] + w.z + w.dz + Math.cos(t * 0.4 + w.ph) * 3];
            var k = 0.7 + 0.3 * Math.sin(t * 3 + w.ph);
            pen.r.pushRaw('sph', p[0], p[1], p[2], 0, 0, 0, 0.6, 0.6, 0.6, Rigs.rgb('#bfefff'), k, 0, 2, 0, null);
            pen.r.pushRaw('sph', p[0], p[1], p[2], 0, 0, 0, 2.2, 2.2, 2.2, Rigs.rgb('#8ad8ff'), 0.16 * k, 0, 2, 0, null);
            for (var j = 1; j < 4; j++) {
              pen.r.pushRaw('sph', p[0] - Math.sin(t * 0.5 + w.ph) * j * 0.5, p[1] - j * 0.2, p[2] - Math.cos(t * 0.4 + w.ph) * j * 0.5,
                            0, 0, 0, 0.4 - j * 0.08, 0.4 - j * 0.08, 0.4 - j * 0.08, Rigs.rgb('#bfefff'), (0.5 - j * 0.12) * k, 0, 2, 0, null);
            }
          });
        }
      };
    });

    // ------------------------------------------------ the standing stones
    Rigs.register('academy_stones', function (spec, ctx) {
      var r = spec.r || 13, glow = 0, rang = false;
      return {
        radius: r + 30,
        update: function (dt) {
          var n = nearest(ctx, spec.p, 3.5);
          glow = approach(glow, n ? 1 : 0, n ? 0.8 : 0.5, dt);
          if (glow > 0.9 && !rang) { rang = true; if (ctx.sound) ctx.sound('pp_academy_rune', spec.p, 0.9); }
          if (glow < 0.2) rang = false;
        },
        draw: function (pen, t) {
          for (var k = 0; k < 9; k++) {
            var a = k * TAU / 9;
            var lit = Math.max(glow, Math.max(0, Math.sin(t * 0.8 - k * 0.7)) * 0.6);
            var p = [spec.p[0] + Math.sin(a) * (r - 1.05), spec.p[1] + 3.6, spec.p[2] + Math.cos(a) * (r - 1.05)];
            var f = frame(p, a + Math.PI, 1);
            pen.part(f, 'box', [0, 0, 0], [0.9, 2.2, 0.08], '#8ad8ff', { m: 'neon', a: 0.25 + lit * 0.75 });
            pen.part(f, 'box', [0, 0.4, 0], [1.4, 0.2, 0.09], '#8ad8ff', { m: 'neon', a: 0.25 + lit * 0.75 });
          }
          if (glow > 0.05) {
            pen.r.pushRaw('cyl', spec.p[0], spec.p[1] + 40, spec.p[2], 0, t, 0, 2.4 * glow, 80, 2.4 * glow, Rigs.rgb('#bfefff'), 0.35 * glow, 0, 2, 0, null);
          }
        }
      };
    });

    // ------------------------------------------------ the loch serpent
    Rigs.register('academy_serpent', function (spec, ctx) {
      return {
        radius: 120,
        draw: function (pen, t) {
          var cx = spec.p[0], cz = spec.p[2], y = spec.p[1];
          var u = t * 0.05;
          for (var i = 0; i < 4; i++) {
            var a = u - i * 0.12;
            var x = cx + Math.cos(a) * 46, z = cz + Math.sin(a) * 12;
            var rise = Math.max(0, Math.sin(t * 0.6 - i * 1.1));
            var f = frame([x, y - 1.2 + rise * 1.6, z], -a, 1);
            pen.part(f, 'torus', [0, 0, 0], [5.0, 1.6, 5.0], '#2a5a4a', { rx: Math.PI / 2 });
            pen.part(f, 'box', [0, 1.7, 0], [0.4, 0.8, 1.0], '#3a7a5a');
          }
          // now and then the head comes up and has a look round
          var cyc = t % 50, up = cyc > 40 ? Math.sin((cyc - 40) / 10 * Math.PI) : 0;
          if (up > 0.02) {
            var ha = u + 0.1;
            var hp = [cx + Math.cos(ha) * 46, y - 3 + up * 9, cz + Math.sin(ha) * 12];
            var hf = frame(hp, Math.sin(t * 0.7) * 0.8, 1);
            pen.part(hf, 'box', [0, -2.5, 0], [1.6, 5.0, 1.6], '#2a5a4a');
            pen.part(hf, 'box', [0, 0.6, 0.6], [2.0, 1.6, 3.0], '#2a5a4a');
            pen.part(hf, 'box', [-0.7, 1.2, 1.5], [0.3, 0.3, 0.2], '#e8ff6a', { m: 'neon' });
            pen.part(hf, 'box', [0.7, 1.2, 1.5], [0.3, 0.3, 0.2], '#e8ff6a', { m: 'neon' });
            pen.part(hf, 'cone', [0, 1.8, -0.5], [0.4, 1.0, 1.2], '#3a7a5a');
          }
        }
      };
    });

    // ------------------------------------------------ the moon on the loch
    /* A path of glints on the water from the shore towards the moon,
       shimmering, with ripples drifting along it. */
    Rigs.register('academy_moonpath', function (spec) {
      // ``toward`` is the moon's bearing (dx, dz) from the water, not a place
      var to = spec.toward || [0, 1];
      var len = Math.hypot(to[0], to[1]) || 1, ux = to[0] / len, uz = to[1] / len;
      var slant = ux / Math.max(0.2, uz);
      return {
        radius: 200,
        draw: function (pen, t) {
          // opaque glints: a translucent one would be washed out by the water
          for (var i = 0; i < 56; i++) {
            var lz = -20 + (i % 28) / 27 * 42;
            var row = i < 28 ? 0 : 1;
            var x = spec.p[0] + lz * slant * 0.6 + (row ? 3.5 : -3.5) * hash(i * 1.7) + Math.sin(t * 0.7 + i * 1.7) * 2.2;
            var z = spec.p[2] + lz + Math.sin(t * 0.4 + i) * 0.5;
            var k = Math.max(0, Math.sin(t * 2.1 + i * 2.7));
            if (k < 0.15) continue;
            var w = (1.4 + 3 * hash(i * 3.3)) * (0.5 + 0.5 * k);
            pen.r.pushRaw('box', x, spec.p[1], z, 0, 0, 0, w, 0.04, 0.22 + 0.12 * k,
                          Rigs.rgb(k > 0.75 ? '#f4f2e8' : '#aebedd'), 1, 0, 2, 0, null);
          }
        }
      };
    });

    // ------------------------------------------------ rowing boats
    Rigs.register('academy_boats', function (spec) {
      var spots = spec.spots_xz || [];
      return {
        radius: 60,
        draw: function (pen, t) {
          spots.forEach(function (s, i) {
            var f = frame([s[0], spec.p[1] - 0.2 + Math.sin(t * 1.1 + i) * 0.2, s[1]], 0.3 * i + Math.sin(t * 0.2 + i) * 0.2, 1);
            var g = child(f, [0, 0, 0], Math.sin(t * 0.9 + i) * 0.05, 0, Math.sin(t * 1.3 + i * 2) * 0.06);
            pen.part(g, 'box', [0, 0.3, 0], [3.2, 0.8, 7.0], '#6a4428');
            pen.part(g, 'box', [0, 0.72, 0], [2.6, 0.1, 6.4], '#3a2414');
            pen.part(g, 'cone', [0, 0.3, 4.0], [3.2, 1.2, 0.8], '#6a4428', { rx: Math.PI / 2 });
            pen.part(g, 'box', [0, 0.8, 0], [2.8, 0.2, 0.8], '#8a6a44');
            pen.part(child(g, [-1.6, 0.9, 0], 0, 0.4, 0.5), 'box', [-1.6, 0, 0], [3.4, 0.12, 0.2], '#a07a52');
            pen.part(child(g, [1.6, 0.9, 0], 0, -0.4, -0.5), 'box', [1.6, 0, 0], [3.4, 0.12, 0.2], '#a07a52');
          });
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

    function castle(ctx, t, d) {
      var ink = '#120c26';
      ctx.fillStyle = ink;
      // the crag
      ctx.beginPath(); ctx.moveTo(180, 900); ctx.lineTo(260, 640); ctx.lineTo(420, 600); ctx.lineTo(1180, 590);
      ctx.lineTo(1330, 640); ctx.lineTo(1420, 900); ctx.closePath(); ctx.fill();
      // the main block, battlements, the great hall's roof
      ctx.fillRect(470, 430, 660, 180);
      for (var m = 0; m < 22; m++) ctx.fillRect(470 + m * 30, 414, 18, 18);
      ctx.beginPath(); ctx.moveTo(620, 430); ctx.lineTo(800, 330); ctx.lineTo(980, 430); ctx.fill();
      // the great tower and its deck, the bell tower and its spire
      ctx.fillRect(1100, 300, 110, 310);
      for (var n = 0; n < 4; n++) ctx.fillRect(1100 + n * 30, 284, 18, 18);
      ctx.fillRect(380, 330, 100, 280);
      ctx.beginPath(); ctx.moveTo(370, 334); ctx.lineTo(430, 170); ctx.lineTo(490, 334); ctx.fill();
      ctx.beginPath(); ctx.moveTo(780, 360); ctx.lineTo(800, 250); ctx.lineTo(820, 360); ctx.fill();
      // turrets on the main block's corners, the great hall's roof ridge
      [[478, 380], [1092, 380]].forEach(function (tt) {
        ctx.fillRect(tt[0] - 16, tt[1], 32, 50);
        ctx.beginPath(); ctx.moveTo(tt[0] - 22, tt[1] + 2); ctx.lineTo(tt[0], tt[1] - 70); ctx.lineTo(tt[0] + 22, tt[1] + 2); ctx.fill();
      });
      ctx.fillRect(1146, 200, 36, 100);
      ctx.beginPath(); ctx.moveTo(1138, 204); ctx.lineTo(1164, 120); ctx.lineTo(1190, 204); ctx.fill();
      // the owlery on its pinnacle
      ctx.fillRect(200, 520, 50, 120);
      ctx.beginPath(); ctx.moveTo(190, 524); ctx.lineTo(225, 430); ctx.lineTo(260, 524); ctx.fill();
      // windows lighting up one by one
      d.windows.forEach(function (w) {
        var on = seg(t, w.at, w.at + 0.25);
        if (on <= 0) return;
        var k = on * (0.8 + 0.2 * Math.sin(t * 3 + w.at * 9));
        ctx.fillStyle = rgba('#ffcf7a', k);
        ctx.fillRect(w.x, w.y, w.w, w.h);
        additive(ctx, function () { dot(ctx, '#ffb84a', w.x + w.w / 2, w.y + w.h / 2, 22, 0.25 * k); });
      });
    }

    Intro.register('pp_academy', {
      name: NAME,
      tagline: 'Lessons are over. Some of the furniture is still in class.',
      accent: ACCENT,
      cues: [[0.3, 'pp_academy_hoot', 0.6], [1.3, 'pp_academy_bong', 0.7], [2.2, 'pp_academy_whoosh', 0.7],
             [3.0, 'pp_academy_seal', 0.9], [3.2, 'pp_zap', 0.5]],
      shakes: [[3.0, 3, 0.25]],
      tagY: 650, tagAt: 4.2,
      setup: function (r) {
        var d = { stars: [], windows: [], candles: [], owls: [], mist: [] };
        for (var i = 0; i < 150; i++) d.stars.push({ x: between(r, 0, VW), y: between(r, 0, 520), s: between(r, 0.6, 2.2), p: between(r, 0, 6) });
        // the windows, in their rows: the main block's two floors, the
        // great tower's column, the bell tower's, the owlery's
        for (var row = 0; row < 2; row++) {
          for (var col = 0; col < 13; col++) {
            if (col === 6 && row === 0) continue;
            d.windows.push({ x: 494 + col * 48, y: 456 + row * 74, w: 12, h: 26, at: between(r, 0.3, 2.6) });
          }
        }
        for (var g = 0; g < 4; g++) {
          d.windows.push({ x: 1122, y: 322 + g * 66, w: 12, h: 24, at: between(r, 0.3, 2.6) });
          d.windows.push({ x: 1176, y: 322 + g * 66, w: 12, h: 24, at: between(r, 0.3, 2.6) });
        }
        for (var bt = 0; bt < 3; bt++) d.windows.push({ x: 424, y: 360 + bt * 70, w: 12, h: 24, at: between(r, 0.3, 2.6) });
        d.windows.push({ x: 219, y: 560, w: 12, h: 22, at: between(r, 0.3, 2.6) });
        d.windows.push({ x: 772, y: 524, w: 56, h: 80, at: 1.0, door: true });
        for (var c = 0; c < 26; c++) d.candles.push({ x: between(r, 80, VW - 80), y0: between(r, 760, 1100), v: between(r, 50, 110), p: between(r, 0, 6), s: between(r, 0.7, 1.3) });
        for (var o = 0; o < 3; o++) d.owls.push({ y: between(r, 160, 300), v: between(r, 220, 330), at: between(r, 0.0, 1.8), s: between(r, 0.6, 1.0) });
        for (var m = 0; m < 6; m++) d.mist.push({ y: between(r, 620, 800), x: between(r, 0, VW), v: between(r, 10, 30), w: between(r, 300, 600) });
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#07051a'); sky.addColorStop(0.55, '#2a1e52'); sky.addColorStop(1, '#4a3a72');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        d.stars.forEach(function (s) {
          ctx.fillStyle = rgba('#ffffff', 0.4 + 0.5 * Math.abs(Math.sin(t * 1.5 + s.p)));
          ctx.fillRect(s.x, s.y, s.s, s.s);
        });
        // aurora ribbons
        additive(ctx, function () {
          for (var i = 0; i < 3; i++) {
            ctx.beginPath();
            for (var x = 0; x <= VW; x += 40) {
              var y = 150 + i * 50 + Math.sin(x * 0.004 + t * 0.6 + i) * 40;
              if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
            }
            ctx.strokeStyle = rgba(i % 2 ? '#6affc8' : '#b48aff', 0.12);
            ctx.lineWidth = 50; ctx.stroke();
          }
        });
        // the moon and its glow
        additive(ctx, function () { dot(ctx, '#c8c0ff', 1260, 230, 260, 0.35); });
        ctx.fillStyle = '#f4f0dc'; ctx.beginPath(); ctx.arc(1260, 230, 110, 0, TAU); ctx.fill();
        ctx.fillStyle = '#dcd4bc';
        [[1230, 200, 26], [1300, 260, 18], [1280, 190, 12], [1222, 268, 14]].forEach(function (c) { ctx.beginPath(); ctx.arc(c[0], c[1], c[2], 0, TAU); ctx.fill(); });
        // owls across the moon
        d.owls.forEach(function (o) {
          var x = -100 + (t - o.at) * o.v;
          if (x < -100 || x > VW + 100) return;
          var y = o.y + Math.sin(t * 2 + o.at) * 12, flap = Math.sin(t * 9 + o.at) * 18 * o.s;
          ctx.fillStyle = '#0a0818';
          ctx.beginPath(); ctx.ellipse(x, y, 16 * o.s, 10 * o.s, 0, 0, TAU); ctx.fill();
          ctx.beginPath(); ctx.moveTo(x - 4, y); ctx.lineTo(x - 40 * o.s, y - flap); ctx.lineTo(x - 10, y + 4); ctx.fill();
          ctx.beginPath(); ctx.moveTo(x + 4, y); ctx.lineTo(x + 40 * o.s, y - flap); ctx.lineTo(x + 10, y + 4); ctx.fill();
        });
        // the loch with the moon in it
        var loch = ctx.createLinearGradient(0, 690, 0, VH);
        loch.addColorStop(0, '#1e2e5a'); loch.addColorStop(1, '#0c1430');
        ctx.fillStyle = loch; ctx.fillRect(0, 690, VW, 210);
        for (var i = 0; i < 12; i++) {
          ctx.fillStyle = rgba('#f4f0dc', 0.5 - i * 0.035);
          var wob = Math.sin(t * 2 + i) * 16;
          ctx.fillRect(1200 + wob - (60 - i * 3), 700 + i * 16, 120 - i * 6, 4);
        }
        castle(ctx, t, d);
        // mist over the water and round the crag's foot
        d.mist.forEach(function (m) {
          var x = (m.x + t * m.v) % (VW + m.w) - m.w / 2;
          var g = ctx.createRadialGradient(x, m.y, 10, x, m.y, m.w / 2);
          g.addColorStop(0, 'rgba(200,190,240,0.22)'); g.addColorStop(1, 'rgba(200,190,240,0)');
          ctx.fillStyle = g; ctx.fillRect(x - m.w / 2, m.y - m.w / 4, m.w, m.w / 2);
        });
        // floating candles rising past
        d.candles.forEach(function (c) {
          var y = c.y0 - t * c.v, x = c.x + Math.sin(t + c.p) * 12;
          if (y < -40) return;
          ctx.fillStyle = '#f4ecd8'; ctx.fillRect(x - 5 * c.s, y, 10 * c.s, 34 * c.s);
          additive(ctx, function () { dot(ctx, '#ffd27a', x, y - 8 * c.s, 26 * c.s, 0.6); });
          ctx.fillStyle = '#fff2b0'; ctx.beginPath(); ctx.ellipse(x, y - 7 * c.s, 4 * c.s, 8 * c.s, 0, 0, TAU); ctx.fill();
        });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase();
        // the letter flies in, spinning, from far away
        var fly = outCubic(seg(t, 1.9, 2.9));
        var open = seg(t, 3.0, 3.6);
        ctx.save();
        ctx.translate(800, 250);
        if (open < 0.05) {
          var s = lerp(0.1, 1.0, fly);
          ctx.translate(lerp(520, 0, fly), lerp(-160, 0, fly));
          ctx.rotate((1 - fly) * 6);
          ctx.scale(s, s);
          ctx.fillStyle = '#e8dcb8'; ctx.fillRect(-170, -100, 340, 200);
          ctx.strokeStyle = '#b8a888'; ctx.lineWidth = 4;
          ctx.beginPath(); ctx.moveTo(-170, -100); ctx.lineTo(0, 10); ctx.lineTo(170, -100); ctx.stroke();
          ctx.fillStyle = '#6a2a8a'; ctx.beginPath(); ctx.arc(0, 10, 30, 0, TAU); ctx.fill();
          ctx.fillStyle = '#d8b048'; ctx.font = 'bold 30px Georgia, serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillText('H', 0, 12);
        } else {
          // the seal cracks, the parchment unrolls, the name writes itself in gold
          var w = lerp(340, 1180, outBack(open, 1.2)), h = lerp(200, 210, open);
          ctx.fillStyle = '#efe3c2';
          ctx.fillRect(-w / 2, -h / 2, w, h);
          ctx.fillStyle = '#d8c8a0';
          ctx.fillRect(-w / 2 - 18, -h / 2 - 10, 18, h + 20); ctx.fillRect(w / 2, -h / 2 - 10, 18, h + 20);
          ctx.strokeStyle = 'rgba(106,42,138,0.6)'; ctx.lineWidth = 3;
          ctx.strokeRect(-w / 2 + 16, -h / 2 + 14, w - 32, h - 28);
          var write = seg(t, 3.4, 4.6);
          var size = fitSize(ctx, name, 'bold #px Georgia, serif', 96, Math.max(10, w - 140), 0.04);
          ctx.font = 'bold ' + size + 'px Georgia, serif';
          ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          var full = ctx.measureText(name).width;
          ctx.save();
          ctx.beginPath(); ctx.rect(-full / 2 - 10, -h / 2, (full + 20) * write, h); ctx.clip();
          ctx.fillStyle = 'rgba(60,30,10,0.25)'; ctx.fillText(name, 3, 4);
          var gold = ctx.createLinearGradient(-full / 2, 0, full / 2, 0);
          gold.addColorStop(0, '#a8782a'); gold.addColorStop(0.5, '#f4d878'); gold.addColorStop(1, '#a8782a');
          ctx.fillStyle = gold; ctx.fillText(name, 0, 0);
          ctx.restore();
          // the nib's sparkle where the ink is running
          if (write > 0 && write < 1) {
            var nx = -full / 2 + full * write;
            additive(ctx, function () {
              dot(ctx, '#fff2b0', nx, 0, 40, 0.9);
              for (var k = 0; k < 6; k++) dot(ctx, '#d8b4ff', nx + Math.cos(t * 9 + k) * 30, Math.sin(t * 7 + k) * 30, 6, 0.8);
            });
          }
          // the broken seal's halves falling away
          var fall = seg(t, 3.0, 3.9);
          if (fall < 1) {
            ctx.fillStyle = rgba('#6a2a8a', 1 - fall);
            ctx.beginPath(); ctx.arc(-24 - fall * 120, 60 + fall * 300, 16, 0, Math.PI); ctx.fill();
            ctx.beginPath(); ctx.arc(24 + fall * 140, 70 + fall * 320, 16, Math.PI, TAU); ctx.fill();
          }
        }
        ctx.restore();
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
    function cauldron(k, x, z, hider) {
      var parts = [{ t: 'sph', p: [0, 1.0, 0], s: [2.2, 1.55, 2.2], c: '#26242c', m: 'metal' },
                   { t: 'cyl', p: [0, 1.6, 0], s: [1.76, 0.3, 1.76], c: '#34323c', m: 'metal' },
                   { t: 'cyl', p: [0, 1.7, 0], s: [1.5, 0.16, 1.5], c: '#6ae07a', m: 'neon' },
                   { t: 'sph', p: [0.3, 1.85, -0.2], s: [0.42, 0.32, 0.42], c: '#a8ffb4', m: 'neon' }];
      if (hider) parts = parts.concat(eyes(1.1, 1.05));
      k.attach(x, 0, z, 0, parts);
    }
    Thumbs.registerWorld('pp_academy', {
      sky: { top: '#0d0a24', horizon: '#4a3a72', sun: [-0.3, 0.6, 0.5], clouds: 0.2, tint: '#c8b8ff' },
      camera: [[13, 9.5, 20], [-3, 5.5, -8], 50],
      build: function (parts, k) {
        k.box([0, -0.25, 0], [60, 0.5, 50], '#8a8490', { dec: 'tiles', dw: 1 });
        k.box([0, 14, -21], [60, 28, 1.2], '#bcb4c8');
        k.box([-29, 14, 0], [1.2, 28, 50], '#b0a8bc');
        // the tall windows and the night beyond them, the banners between
        [-20, -4, 12].forEach(function (x, i) {
          k.box([x, 14, -20.35], [6.4, 16.4, 0.5], '#d8d2dc');
          k.box([x, 14, -20.05], [5, 15, 0.2], '#2a3a6a', { m: 'glass' });
          k.box([x, 14, -19.9], [0.3, 15, 0.2], '#d8d2dc');
          k.box([x, 16, -19.9], [5, 0.3, 0.2], '#d8d2dc');
          k.box([x + 8, 17, -20.3], [3.4, 9, 0.2], ['#2a4a9a', '#b8342a', '#3a7a3a'][i], { dec: i % 2 ? 'banner_red' : 'banner_blue' });
        });
        k.box([0, 28.2, -2], [60, 0.4, 46], '#0d0a24', { dec: 'starfield', dw: 1 });
        // two house tables and their benches, laid for the feast
        [-14, 2].forEach(function (tx, n) {
          k.box([tx, 2.85, -6], [4, 0.3, 26], '#6a4428');
          [[-1.4, -18], [1.4, -18], [-1.4, 6], [1.4, 6]].forEach(function (l) { k.box([tx + l[0], 1.35, l[1]], [0.5, 2.7, 0.5], '#4a2e1a'); });
          [-3.3, 3.3].forEach(function (bx) { k.box([tx + bx, 1.65, -6], [1.8, 0.3, 24], '#4a2e1a'); });
          [-16, -10, -4, 2].forEach(function (z, j) {
            if ((j + n) % 2) k.attach(tx, 3.0, z, 0, [{ t: 'cyl', p: [0, 0.06, 0], s: [0.8, 0.12, 0.8], c: '#d8b040', m: 'metal' },
                                                     { t: 'cyl', p: [0, 0.45, 0], s: [0.2, 0.6, 0.2], c: '#d8b040', m: 'metal' },
                                                     { t: 'cyl', p: [0, 1.1, 0], s: [0.86, 0.6, 0.86], c: '#d8b040', m: 'metal' }]);
            else k.attach(tx, 3.0, z, 0, [{ t: 'sph', p: [0, 0.5, 0], s: [1.5, 0.9, 1.1], c: '#b8662a' },
                                         { t: 'cyl', p: [0, 0.07, 0], s: [2.2, 0.14, 1.6], c: '#c8ccd2', m: 'metal' }]);
          });
        });
        // floating candles over everything
        for (var i = 0; i < 34; i++) {
          var x = -24 + (i * 7.3) % 44, z = -18 + (i * 5.1) % 30, y = 15 + (i % 4) * 1.4;
          k.shape('cyl', [x, y, z], [0.4, 1.4, 0.4], '#f4ecd8');
          k.shape('cone', [x, y + 0.95, z], [0.3, 0.45, 0.3], '#ffd27a', { m: 'neon' });
        }
        // the cauldrons in the foreground: one of them is looking at you
        cauldron(k, 8, 3, false);
        cauldron(k, 4.6, 6.2, true);
        cauldron(k, 9.4, 8.6, false);
        // an owl on its perch, a candelabra
        k.attach(10, 0, -6, -0.6, [{ t: 'cyl', p: [0, 1.4, 0], s: [0.26, 2.8, 0.26], c: '#6a4428' },
                                   { t: 'box', p: [0, 2.9, 0], s: [1.9, 0.2, 0.24], c: '#6a4428' },
                                   { t: 'sph', p: [0, 3.5, 0], s: [1.0, 1.1, 0.9], c: '#8a6a4a' },
                                   { t: 'sph', p: [0, 4.2, 0.05], s: [0.9, 0.8, 0.8], c: '#8a6a4a' },
                                   { t: 'sph', p: [-0.2, 4.3, 0.4], s: [0.3, 0.3, 0.1], c: '#f2c230' },
                                   { t: 'sph', p: [0.2, 4.3, 0.4], s: [0.3, 0.3, 0.1], c: '#f2c230' }]);
        // a seeker lines up on the wrong cauldron; a hider in a wizard's hat watches
        k.player(-3, 9, 0.75, { anim: 'idle', time: 0.3, holding: POPPER, pitch: -0.25,
                                wear: [{ t: 'box', p: [0, 5.3, 0], s: [2.32, 0.5, 2.32], c: '#3a8ad8' }] });
        k.player(-8, 2, 2.4, { anim: 'walk', time: 0.6, holding: null,
                               wear: [{ t: 'cyl', p: [0, 6.0, 0], s: [2.4, 0.2, 2.4], c: '#3a2a6a' },
                                      { t: 'cone', p: [0, 7.2, 0], s: [1.4, 2.2, 1.4], c: '#3a2a6a' }] });
      }
    });
  }
})(window);
