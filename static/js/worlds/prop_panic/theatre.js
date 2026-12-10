/* The Theatre Royal (Prop Panic) -- the place's own client script: its
   moving scenery, its arrival scene and its world-page picture
   (app/game/maps/events/prop_panic/theatre.py builds the theatre; the
   scene changes themselves are run by the world's plugin).

   Rigs (all drawn, none solid):
     theatre_curtain      the house tabs: they come in at a scene change and
                          fly out again for the curtain-up
     theatre_chandelier   crystal glittering on the great chandelier
     theatre_actors       Hamlet and Laertes at the duel; Yorick's skull;
                          the King and Queen on their thrones
     theatre_ghostking    the Ghost walking the battlements
     theatre_pit          the orchestra: strings bowing, the conductor
     theatre_audience     the first-night audience in their seats
     theatre_spots        the follow spots from the circle front
     theatre_flys         painted cloths flying in for a scene change
     theatre_marquee      the canopy's chaser bulbs
     theatre_stagehands   stagehands in blacks carrying flats and boxes
     theatre_dresser      dressers sewing and pinning, actors making up
     theatre_patrons      the bar crowds, the barmen, the salon pianist
     theatre_boxoffice    the cashier and the queue for returns
     theatre_street       a motor cab, the flower seller, the newsboy, the
                          commissionaire at the doors
     theatre_lamps        the gas lamps' flames
     theatre_wind         the wind machine and the thunder sheet (a storm
                          for every scene change)
     theatre_footlights   the footlights' glow
     theatre_ropes        the lines on the pin rail, their sandbags
     theatre_painter      the scene painter on the paint bridge
     theatre_fountain     the fountain in the park
     theatre_pigeons      pigeons on the lawn (they fly from you)
     theatre_searchlights two first-night searchlights sweeping the sky
     theatre_trap         the star trap (stand by it...)
     theatre_greylady     the theatre's ghost, in the circle (if you're quiet)
     theatre_rabbit       the conjuror's top hat on the props table (look in)
     theatre_applause     take a bow at centre stage
     theatre_cat          Gus, the theatre cat, asleep on the prompt desk */
(function (global) {
  'use strict';
  var NAME = 'The Theatre Royal', ACCENT = '#e0b040';
  var TAU = Math.PI * 2;
  var GILT = '#e0b040', VELVET = '#8a1a2a', VELVET_DK = '#5e0e1c', CREAM = '#f0e4c8', BLACK = '#1a1418';
  var GAS = '#ffd890', WHITE = '#f4f0e8';
  var SKINS = ['#f0d0b0', '#e8c8a0', '#c89070', '#8a5a3a', '#d8a878'];
  var GOWNS = ['#8a1a2a', '#2a3a6a', '#3a5a3a', '#5a2a4a', '#c8a048', '#e8e0c8', '#4a2a6a'];
  var applauseAt = -1e9;

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('pp_th_applause', function (vol) {
      for (var i = 0; i < 26; i++) {
        this.later(i * 90 + (i % 3) * 20, function () { this.noise({ filter: 'bandpass', freq: 1800, dur: 0.06, gain: 0.12 * vol }); });
      }
      this.noise({ filter: 'lowpass', freq: 900, dur: 2.6, gain: 0.08 * vol });
    });
    GA.register('pp_th_sword', function (vol) {
      this.noise({ filter: 'bandpass', freq: 4200, dur: 0.08, gain: 0.16 * vol });
      this.tone({ type: 'triangle', freq: 2400, freqEnd: 1800, dur: 0.25, gain: 0.03 * vol });
    });
    GA.register('pp_th_boo', function (vol) {
      var notes = [220, 196, 175, 147];
      for (var i = 0; i < notes.length; i++) {
        (function (f, k) { this.later(k * 180, function () { this.tone({ type: 'sawtooth', freq: f, dur: 0.22, gain: 0.05 * vol }); }); }).call(this, notes[i], i);
      }
      this.noise({ filter: 'lowpass', freq: 300, dur: 0.8, gain: 0.1 * vol });
    });
    GA.register('pp_th_wind', function (vol) {
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 1400, dur: 1.6, gain: 0.08 * vol });
      this.later(800, function () { this.noise({ filter: 'bandpass', freq: 1300, freqEnd: 400, dur: 1.6, gain: 0.07 * vol }); });
    });
    GA.register('pp_th_thunder', function (vol) {
      this.noise({ filter: 'lowpass', freq: 220, freqEnd: 60, dur: 2.2, gain: 0.2 * vol });
      this.later(120, function () { this.noise({ filter: 'lowpass', freq: 500, dur: 0.3, gain: 0.12 * vol }); });
    });
    GA.register('pp_th_purr', function (vol) {
      for (var i = 0; i < 4; i++) this.later(i * 260, function () { this.noise({ filter: 'lowpass', freq: 150, dur: 0.22, gain: 0.12 * vol }); });
    });
    GA.register('pp_th_sigh', function (vol) {
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 300, dur: 1.4, gain: 0.07 * vol });
      this.tone({ type: 'sine', freq: 330, freqEnd: 220, dur: 1.4, gain: 0.02 * vol });
    });
    GA.register('pp_th_fanfare', function (vol) {
      var notes = [523, 659, 784, 1047, 784, 1047];
      for (var i = 0; i < notes.length; i++) {
        (function (f, k) { this.later(k * 150, function () { this.tone({ type: 'square', freq: f, dur: k === 5 ? 0.7 : 0.16, gain: 0.04 * vol }); }); }).call(this, notes[i], i);
      }
    });
    GA.register('pp_th_tuning', function (vol) {
      var fs = [440, 441.5, 438.5, 220, 659];
      for (var i = 0; i < fs.length; i++) {
        (function (f, k) { this.later(k * 140, function () { this.tone({ type: k % 2 ? 'sawtooth' : 'triangle', freq: f, dur: 1.6, gain: 0.025 * vol }); }); }).call(this, fs[i], i);
      }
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
    function person(pen, f, o) { return PP.figure ? PP.figure(pen, f, o) : null; }
    function topHat(c) { return function (pen, hd) { pen.part(hd, 'cyl', [0, 1.7, 0], [1.1, 1.4, 1.1], c || '#1a1a1a'); pen.part(hd, 'cyl', [0, 1.05, 0], [1.7, 0.12, 1.7], c || '#1a1a1a'); }; }
    function tiara(pen, hd) { pen.part(hd, 'box', [0, 1.25, 0.1], [1.0, 0.25, 0.1], GILT, { m: 'metal' }); }
    function crown(pen, hd) {
      pen.part(hd, 'cyl', [0, 1.35, 0], [1.3, 0.5, 1.3], GILT, { m: 'metal' });
      for (var k = 0; k < 4; k++) pen.part(hd, 'cone', [Math.sin(k * TAU / 4) * 0.5, 1.8, Math.cos(k * TAU / 4) * 0.5], [0.3, 0.4, 0.3], GILT, { m: 'metal' });
    }
    // a gentleman in black tie or a lady in a gown, standing (o.walk) or seated
    function patron(pen, f, seed, o) {
      o = o || {};
      var lady = seed % 2 === 1, skin = SKINS[seed % SKINS.length];
      if (lady) {
        var gown = GOWNS[seed % GOWNS.length];
        var hd = person(pen, f, { shirt: gown, legs: gown, skin: skin, walk: o.walk, sit: o.sit, arms: o.arms, hat: seed % 3 ? tiara : null });
        if (!o.sit) pen.part(f, 'box', [0, 1.1, 0], [2.2, 2.2, 1.4], gown);
        return hd;
      }
      var head = person(pen, f, { shirt: '#1a1a1a', legs: '#1a1a1a', skin: skin, walk: o.walk, sit: o.sit, arms: o.arms,
                                  hat: seed % 4 === 0 ? topHat() : null });
      pen.part(f, 'box', [0, (o.sit ? 1.6 : 2.0) + 1.3, 0.52], [0.6, 1.2, 0.06], WHITE);
      pen.part(f, 'box', [0, (o.sit ? 1.6 : 2.0) + 1.85, 0.55], [0.5, 0.2, 0.06], '#1a1a1a');
      return head;
    }
    function glass(pen, f, side, lift) {
      var g = child(f, [side * 1.5, 2.0 + lift, 0.9], 0, 0, 0);
      pen.part(g, 'cyl', [0, 0, 0], [0.12, 0.6, 0.12], '#e8f4ff', { a: 0.6 });
      pen.part(g, 'cone', [0, 0.55, 0], [0.4, 0.5, 0.4], '#f8e8a0', { a: 0.7, rx: Math.PI });
    }
    function along(pts, s) {
      var total = 0, legs = [], i;
      for (i = 0; i < pts.length - 1; i++) { var L = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][2] - pts[i][2]); legs.push(L); total += L; }
      var k = ((s % total) + total) % total;
      for (i = 0; i < legs.length; i++) {
        if (k <= legs[i]) {
          var u = legs[i] ? k / legs[i] : 0;
          return { p: [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1], pts[i][2] + (pts[i + 1][2] - pts[i][2]) * u],
                   yaw: Math.atan2(pts[i + 1][0] - pts[i][0], pts[i + 1][2] - pts[i][2]), total: total };
        }
        k -= legs[i];
      }
      return { p: pts[0], yaw: 0, total: total };
    }
    // a beam from a to b (a cylinder ``r`` across), lit
    function beam(pen, a, b, r, colour, alpha) {
      var dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], h = Math.hypot(dx, dz), L = Math.hypot(h, dy);
      var f = child(frame(a, Math.atan2(dx, dz), 1), [0, 0, 0], Math.atan2(-dy, h), 0, 0);
      pen.part(f, 'cyl', [0, 0, L / 2], [r, L, r], colour, { m: 'neon', a: alpha, rx: Math.PI / 2 });
    }

    // ------------------------------------------------ the house tabs
    Rigs.register('theatre_curtain', function (spec, ctx) {
      var w = spec.w || 60, h = spec.h || 24, shut = 0;
      return {
        radius: 220,
        update: function (dt) {
          var ph = twist(ctx);
          shut = approach(shut, ph === 'warn' ? 1 : 0, ph === 'warn' ? 0.45 : 0.6, dt);
        },
        draw: function (pen, t) {
          var half = w / 2, reach = 5 + (half - 5) * shut, n = 9;
          for (var side = -1; side <= 1; side += 2) {
            var f = frame([spec.p[0] + side * half, spec.p[1], spec.p[2]], 0, 1);
            var fw = reach / n;
            for (var k = 0; k < n; k++) {
              var x = -side * (fw * (k + 0.5)), wob = Math.sin(t * 0.8 + k * 1.7 + side) * 0.12 * (0.3 + shut);
              pen.part(f, 'box', [x, h / 2, wob + (k % 2) * 0.25], [fw * 1.08, h, 0.5], k % 2 ? VELVET : VELVET_DK);
              pen.part(f, 'box', [x, 0.3, wob + (k % 2) * 0.25 + 0.05], [fw * 1.08, 0.6, 0.55], GILT);
            }
            if (shut < 0.5) pen.part(f, 'box', [-side * reach * 0.6, h * 0.42, 0.6], [reach * 1.0, 0.5, 0.3], GILT, { m: 'metal' });
          }
        }
      };
    });

    // ------------------------------------------------ the chandeliers
    Rigs.register('theatre_chandelier', function (spec) {
      var r = spec.r || 4;
      return {
        radius: 160,
        draw: function (pen, t) {
          var f = frame(spec.p, t * 0.05, 1), sw = Math.sin(t * 0.4) * 0.02;
          var g = child(f, [0, 0, 0], sw, 0, sw);
          for (var k = 0; k < 16; k++) {
            var a = k * TAU / 16, rr = r * (k % 2 ? 0.7 : 1.05);
            pen.part(g, 'sph', [Math.cos(a) * rr, -1.4 - (k % 2) * 0.8, Math.sin(a) * rr], [0.35, 0.9, 0.35], '#eaf4ff', { m: 'glass', a: 0.75 });
            if (PP.twinkle && pen.near) PP.twinkle(pen, [spec.p[0] + Math.cos(a + t * 0.05) * rr, spec.p[1] - 1.4, spec.p[2] + Math.sin(a + t * 0.05) * rr], t, k + r, '#fff8e0', 0.25);
          }
          pen.part(g, 'sph', [0, -2.2, 0], [r * 0.5, 1.6, r * 0.5], '#fff2c8', { m: 'neon', a: 0.35 });
        }
      };
    });

    // ------------------------------------------------ the players
    Rigs.register('theatre_actors', function (spec, ctx) {
      var lastClash = 0;
      return {
        radius: 130,
        draw: function (pen, t) {
          var P = spec.p, cyc = t % 42, ph = twist(ctx);
          var hold = ph === 'warn';
          // the King and Queen on their thrones, watching
          [[-17, '#5a1a2a', crown], [17, '#2a3a6a', tiara]].forEach(function (k, i) {
            var f = frame([P[0] + k[0], P[1] - 1.0, P[2] + 13.6], 0, 1);
            person(pen, f, { shirt: k[1], legs: k[1], skin: SKINS[i], sit: true, hat: k[2], look: Math.sin(t * 0.3 + i) * 0.4, arms: [-0.6, -0.6] });
          });
          if (cyc < 30 || hold) {
            var u = hold ? 0 : Math.sin(t * 1.3), lunge = hold ? 0 : Math.max(0, Math.sin(t * 2.6));
            var hx = P[0] - 3.2 + u * 1.6, lx = P[0] + 3.2 + u * 1.6;
            var fh = frame([hx, P[1], P[2]], Math.PI / 2, 1), fl = frame([lx, P[1], P[2]], -Math.PI / 2, 1);
            person(pen, fh, { shirt: '#1a1a1a', legs: '#1a1a1a', skin: SKINS[0], walk: hold ? 0 : t * 3, arms: [-1.4 - lunge * 0.3, 0.2] });
            person(pen, fl, { shirt: '#5a2a4a', legs: '#2a1a2a', skin: SKINS[4], walk: hold ? 0 : t * 3 + 1, arms: [-1.4 - (1 - lunge) * 0.3, 0.2] });
            [fh, fl].forEach(function (f, i) {
              var arm = child(f, [-1.5, 3.9, 0], -1.4 - (i ? 1 - lunge : lunge) * 0.3, 0, 0);
              pen.part(arm, 'box', [0, -2.0, 1.6], [0.12, 0.12, 3.4], '#d8d8e0', { m: 'metal' });
              pen.part(arm, 'box', [0, -2.0, 0], [0.7, 0.2, 0.2], GILT, { m: 'metal' });
            });
            if (!hold && lunge > 0.97 && t - lastClash > 1.2) { lastClash = t; sound(ctx, 'pp_th_sword', P, 0.7, 70); }
          } else {
            // alas, poor Yorick
            var f = frame([P[0], P[1], P[2] + 5.0], 0, 1);
            person(pen, f, { shirt: '#1a1a1a', legs: '#1a1a1a', skin: SKINS[0], arms: [-1.6, 0], look: Math.sin(t) * 0.2 });
            var hand = child(f, [-1.5, 3.9, 0], -1.6, 0, 0);
            pen.part(hand, 'sph', [0, -2.1, 0.4], [1.0, 1.1, 1.0], '#f0ead8');
            pen.part(hand, 'box', [-0.2, -1.9, 0.92], [0.22, 0.22, 0.06], '#1a1a1a');
            pen.part(hand, 'box', [0.2, -1.9, 0.92], [0.22, 0.22, 0.06], '#1a1a1a');
          }
        }
      };
    });

    Rigs.register('theatre_ghostking', function (spec) {
      return {
        radius: 140,
        draw: function (pen, t) {
          var k = (Math.sin(t * 0.12) + 1) / 2, x = spec.p[0] - 20 + k * 40;
          var dir = Math.cos(t * 0.12) >= 0 ? Math.PI / 2 : -Math.PI / 2;
          var f = frame([x, spec.p[1], spec.p[2]], dir, 1);
          var glow = 0.3 + 0.1 * Math.sin(t * 2);
          pen.part(f, 'box', [0, 1.0, 0], [2.2, 2.0, 1.2], '#c8e0ff', { m: 'neon', a: glow });
          pen.part(f, 'box', [0, 3.0, 0], [2.4, 2.2, 1.3], '#c8e0ff', { m: 'neon', a: glow });
          pen.part(f, 'cyl', [0, 4.7, 0], [1.3, 1.3, 1.3], '#e0f0ff', { m: 'neon', a: glow + 0.1 });
          pen.part(f, 'cone', [0, 5.7, 0], [1.4, 0.9, 1.4], '#c8e0ff', { m: 'neon', a: glow });
          pen.part(f, 'box', [0, 2.2, -0.8], [2.8, 4.2, 0.2], '#a8c0e8', { m: 'neon', a: glow * 0.7, rx: Math.sin(t * 1.5) * 0.1 });
        }
      };
    });

    // ------------------------------------------------ the orchestra
    Rigs.register('theatre_pit', function (spec, ctx) {
      var players = spec.players_xz || [], tuned = 0;
      return {
        radius: 90,
        draw: function (pen, t) {
          if (!pen.near) return;
          var y = spec.p[1];
          players.forEach(function (pl, i) {
            var f = frame([pl[0], y, pl[1]], pl[2] || 0, 1);
            person(pen, f, { shirt: '#1a1a1a', legs: '#1a1a1a', skin: SKINS[i % SKINS.length], sit: true, arms: [-1.2, -0.9 + Math.sin(t * 6 + i) * 0.25] });
            if (i % 3 === 2) {
              pen.part(f, 'box', [0, 1.6, 1.3], [1.2, 3.4, 0.6], '#8a4a2a');
              pen.part(child(f, [1.4, 2.4, 1.2], 0, 0, Math.sin(t * 4 + i) * 0.4), 'box', [-1.2, 0, 0], [2.6, 0.08, 0.08], '#c8b890');
            } else {
              pen.part(f, 'box', [-0.9, 4.1, 0.6], [0.6, 0.3, 1.6], '#8a4a2a');
              pen.part(child(f, [1.0, 3.9, 0.7], 0, Math.sin(t * 5 + i) * 0.5, 0), 'box', [-1.0, 0, 0.2], [2.4, 0.08, 0.08], '#c8b890');
            }
          });
          if (spec.conductor_p) {
            var cf = frame(spec.conductor_p, Math.PI, 1), beat = Math.sin(t * 4.2);
            person(pen, cf, { shirt: '#1a1a1a', legs: '#1a1a1a', skin: '#e8d0b8', arms: [-1.8 - beat * 0.6, -0.8 + beat * 0.3],
                              hat: function (pn, hd) { pn.part(hd, 'sph', [0, 1.1, -0.1], [1.4, 0.7, 1.4], '#e8e8e8'); } });
            pen.part(child(cf, [1.5, 3.9, 0], -1.8 - beat * 0.6, 0, 0), 'box', [0, -2.4, 0.8], [0.06, 0.06, 1.6], WHITE);
          }
          if (spec.pianist_p) {
            person(pen, frame(spec.pianist_p, -Math.PI / 2, 1), { shirt: '#1a1a1a', legs: '#1a1a1a', skin: SKINS[2], sit: true,
                                                                   arms: [-1.3 + Math.sin(t * 9) * 0.15, -1.3 + Math.cos(t * 8) * 0.15] });
          }
          if (t - tuned > 50) { tuned = t; sound(ctx, 'pp_th_tuning', spec.p, 0.5, 60); }
        }
      };
    });

    Rigs.register('theatre_audience', function (spec) {
      var seats = spec.seats_path || [];
      return {
        radius: 110,
        draw: function (pen, t) {
          if (!pen.near) return;
          var cheer = (performance.now() / 1000 - applauseAt) < 6;
          for (var i = 0; i < seats.length; i++) {
            var S = seats[i], seed = hash(i * 7 + Math.round(S[0])) * 1000 | 0;
            var f = frame(S, Math.PI, 1), lady = seed % 2;
            var body = lady ? GOWNS[seed % GOWNS.length] : '#1a1a1a', skin = SKINS[seed % SKINS.length];
            pen.part(f, 'box', [0, 2.6, 0], [1.9, 2.0, 1.0], body);
            var clap = cheer ? Math.abs(Math.sin(t * 14 + i)) * 0.5 : 0;
            pen.part(f, 'box', [-0.6 + clap * 0.3, 3.0, 0.7], [0.5, 0.5, 0.9], skin);
            pen.part(f, 'box', [0.6 - clap * 0.3, 3.0, 0.7], [0.5, 0.5, 0.9], skin);
            var hd = child(f, [0, 3.6, 0], 0, Math.sin(t * 0.3 + seed) * 0.3 * (seed % 3 === 0 ? 1 : 0), 0);
            pen.part(hd, 'cyl', [0, 0.6, 0], [1.2, 1.2, 1.2], skin);
            if (lady && seed % 3 === 0) pen.part(hd, 'sph', [0, 1.2, -0.2], [1.3, 0.8, 1.2], '#4a2a1a');
            if (!lady) pen.part(f, 'box', [0, 2.9, 0.52], [0.5, 1.2, 0.06], WHITE);
            if (lady && seed % 5 === 1) pen.part(child(f, [0.8, 3.4, 0.8], 0, 0, Math.sin(t * 7 + i) * 0.5), 'box', [0, 0.4, 0], [1.2, 0.9, 0.08], GOWNS[(seed + 2) % GOWNS.length]);
          }
        }
      };
    });

    Rigs.register('theatre_spots', function (spec, ctx) {
      var from = spec.from_path || [];
      return {
        radius: 160,
        draw: function (pen, t) {
          var ph = twist(ctx);
          if (ph === 'warn') return;
          var to = spec.to_p || spec.p;
          for (var i = 0; i < from.length; i++) {
            var tgt = [to[0] + Math.sin(t * 1.3) * 1.6 + (i ? 3 : -3) * 0.4, to[1] + 3, to[2] + Math.sin(t * 0.4 + i) * 0.6];
            beam(pen, from[i], tgt, 1.6, '#fff4d0', 0.1);
            pen.part(frame([tgt[0], to[1] + 0.06, tgt[2]], 0, 1), 'cyl', [0, 0, 0], [7, 0.05, 7], '#fff8e0', { m: 'neon', a: 0.25 });
            pen.part(frame(from[i], 0, 1), 'cyl', [0, 0, 0], [1.4, 1.6, 1.4], '#2a2a2e');
          }
        }
      };
    });

    Rigs.register('theatre_flys', function (spec, ctx) {
      var bars = spec.bars_xz || [], drop = [], decs = ['harvest_moon', 'bricks', 'starfield'];
      for (var i = 0; i < bars.length; i++) drop.push(0);
      return {
        radius: 160,
        update: function (dt) {
          var ph = twist(ctx);
          for (var i = 0; i < drop.length; i++) drop[i] = approach(drop[i], ph === 'warn' ? 1 : 0, 0.35 + i * 0.05, dt);
        },
        draw: function (pen) {
          var y0 = spec.p[1];
          for (var i = 0; i < bars.length; i++) {
            var B = bars[i], bottom = y0 + 25.0 - drop[i] * 24.4, top = bottom + 14.0;
            var f = frame([B[0], 0, B[1]], 0, 1);
            pen.part(f, 'box', [0, (bottom + top) / 2, 0], [56, top - bottom, 0.2], B[2] || '#2a2a4a', { dec: decs[i % decs.length] });
            pen.part(f, 'box', [0, top + 0.2, 0], [58, 0.4, 0.4], '#1a1a1a');
            for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 20, (top + 0.4 + 44) / 2, 0], [0.08, 44 - top - 0.4, 0.08], '#8a8a8a');
          }
        }
      };
    });

    Rigs.register('theatre_marquee', function (spec) {
      var w = spec.w || 56, h = spec.h || 3.6;
      return {
        radius: 220,
        draw: function (pen, t) {
          var f = frame([spec.p[0], spec.p[1], spec.p[2] + 0.4], 0, 1), step = Math.floor(t * 8), n = Math.floor(w / 1.4);
          for (var k = 0; k <= n; k++) {
            var x = -w / 2 + k * w / n;
            for (var e = 0; e < 2; e++) {
              var on = (k + step + e) % 3 === 0;
              pen.part(f, 'sph', [x, e ? h / 2 + 0.4 : -h / 2 - 0.4, 0], [0.5, 0.5, 0.3], on ? '#fff8c0' : '#8a7040', { m: on ? 'neon' : '' });
            }
          }
          pen.part(f, 'box', [0, 0, -0.1], [w * 0.5, h * 0.8, 0.05], '#ffd890', { m: 'neon', a: 0.12 + 0.05 * Math.sin(t * 3) });
        }
      };
    });

    // ------------------------------------------------ backstage
    Rigs.register('theatre_stagehands', function (spec) {
      var pts = spec.route_path || [], carry = spec.carry || 'none';
      return {
        radius: 70,
        draw: function (pen, t) {
          if (!pen.near || pts.length < 2) return;
          var at = along(pts, t * 2.2 + hash(pts[0][0]) * 40);
          var f = frame(at.p, at.yaw, 1);
          person(pen, f, { shirt: '#1a1a1a', legs: '#1a1a1a', skin: SKINS[(pts.length + 1) % SKINS.length], walk: t * 5,
                           arms: carry === 'none' ? undefined : [-2.6, -2.6] });
          if (carry === 'flat') pen.part(f, 'box', [0, 7.5, 0], [0.3, 6, 7], '#c8b890');
          else if (carry === 'box') pen.part(f, 'box', [0, 5.6, 0.6], [2.2, 1.6, 1.6], '#8a6a40');
          else pen.part(f, 'box', [1.6, 3.0, 0.6], [0.8, 1.1, 0.1], WHITE);
        }
      };
    });

    Rigs.register('theatre_dresser', function (spec) {
      var job = spec.job || 'sew';
      return {
        radius: 50,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, spec.yaw || 0, 1), seed = hash(spec.p[0] + spec.p[2]) * 100 | 0;
          if (job === 'sew') {
            person(pen, f, { shirt: '#6a5a7a', legs: '#3a3a4a', skin: SKINS[seed % 5], sit: true, arms: [-1.2 + Math.sin(t * 7) * 0.1, -1.2],
                             hat: function (pn, hd) { pn.part(hd, 'sph', [0, 1.1, -0.2], [1.3, 0.8, 1.2], '#8a8a8a'); } });
            pen.part(frame([spec.p[0], spec.p[1] + 3.0 + 1.55 + Math.abs(Math.sin(t * 18)) * 0.3, spec.p[2] - 2.0], 0, 1), 'box', [0, 0, 0], [0.06, 0.6, 0.06], '#d8d8e0');
          } else if (job === 'pin' || job === 'brush') {
            person(pen, f, { shirt: job === 'pin' ? '#3a4a6a' : '#5a3a2a', legs: '#2a2a2a', skin: SKINS[(seed + 1) % 5],
                             arms: [-1.6 + Math.sin(t * (job === 'pin' ? 2 : 5)) * 0.4, -0.3] });
          } else {
            var hd = person(pen, f, { shirt: '#e8e0d8', legs: '#3a2a4a', skin: SKINS[(seed + 3) % 5], sit: true,
                                      arms: [-2.2 + Math.sin(t * 3) * 0.3, -0.6] });
            if (hd) pen.part(hd, 'sph', [0, 0.8, 0], [1.3, 1.0, 1.3], '#f8f0f0', { a: 0.25 });
          }
        }
      };
    });

    Rigs.register('theatre_patrons', function (spec) {
      var crowd = spec.people_xz || [], barman = (spec.barman_xz || [])[0], pianist = (spec.pianist_xz || [])[0];
      return {
        radius: 80,
        draw: function (pen, t) {
          if (!pen.near) return;
          var y = spec.p[1];
          crowd.forEach(function (c, i) {
            var seed = i * 3 + (Math.round(c[0]) & 7), sip = Math.max(0, Math.sin(t * 0.5 + i * 1.7) - 0.7) * 3;
            var f = frame([c[0], y, c[1]], (c[2] || 0) + Math.sin(t * 0.2 + i) * 0.2, 1);
            patron(pen, f, seed, { arms: [-0.2, -1.2 - sip * 0.6] });
            glass(pen, f, 1, 1.8 + sip * 0.8);
          });
          if (barman) {
            var bf = frame([barman[0], y, barman[1]], barman[2] || 0, 1), shake = Math.sin(t * 16) * 0.3;
            person(pen, bf, { shirt: WHITE, legs: '#1a1a1a', skin: SKINS[3], arms: [-2.6 + shake, -2.4 - shake] });
            pen.part(bf, 'box', [0, 3.4, 0.55], [0.8, 0.5, 0.06], '#1a1a1a');
            pen.part(child(bf, [0, 5.4 + shake, 0.4], 0.4, 0, 0), 'cyl', [0, 0, 0], [0.6, 1.2, 0.6], '#d8d8e0', { m: 'metal' });
          }
          if (pianist) {
            var pf = frame([pianist[0], y, pianist[1]], pianist[2] || 0, 1);
            person(pen, pf, { shirt: '#1a1a1a', legs: '#1a1a1a', skin: SKINS[1], sit: true, arms: [-1.3 + Math.sin(t * 8) * 0.15, -1.3 + Math.cos(t * 7) * 0.15] });
            if (PP.twinkle) PP.twinkle(pen, [pianist[0] - 3, y + 7 + Math.sin(t) * 0.5, pianist[1]], t, 3, '#ffe8a0', 0.4);
          }
        }
      };
    });

    Rigs.register('theatre_boxoffice', function (spec) {
      var queue = spec.queue_xz || [];
      return {
        radius: 70,
        draw: function (pen, t) {
          if (!pen.near) return;
          person(pen, frame(spec.p, spec.yaw || 0, 1), { shirt: '#3a2a4a', legs: '#2a2a2a', skin: SKINS[0], arms: [-1.0 + Math.sin(t * 2) * 0.3, -0.4],
                                                          hat: function (pn, hd) { pn.part(hd, 'cyl', [0, 1.3, 0], [1.4, 0.3, 1.4], '#3a8a5a'); } });
          var shuffle = (t * 0.1) % 1;
          queue.forEach(function (q, i) {
            var f = frame([q[0] - (shuffle < 0.2 ? shuffle * 5 : 0) * 0.8, spec.p[1], q[1]], -Math.PI / 2 + Math.sin(t * 0.3 + i) * 0.3, 1);
            patron(pen, f, i + 5, { walk: shuffle < 0.2 ? t * 4 : 0 });
          });
        }
      };
    });

    // ------------------------------------------------ the street
    Rigs.register('theatre_street', function (spec, ctx) {
      return {
        radius: 220,
        draw: function (pen, t) {
          var z = spec.p[2], cyc = t % 36, x;
          if (cyc < 12) x = -130 + (cyc / 12) * 130;
          else if (cyc < 18) x = 0;
          else x = ((cyc - 18) / 18) * 130;
          var car = frame([spec.p[0] + x, spec.p[1], z + 3], Math.PI / 2, 1);
          pen.part(car, 'box', [0, 2.7, 0], [4.0, 3.0, 9.0], '#5a1a2a');
          pen.part(car, 'box', [0, 5.5, -1.0], [3.8, 2.6, 4.4], '#1a1a1a');
          pen.part(car, 'box', [0, 5.9, 1.25], [3.6, 1.8, 0.1], '#9ab8d8', { m: 'glass', a: 0.6 });
          pen.part(car, 'sph', [-1.3, 2.6, 4.5], [0.8, 0.8, 0.4], GAS, { m: 'neon' });
          pen.part(car, 'sph', [1.3, 2.6, 4.5], [0.8, 0.8, 0.4], GAS, { m: 'neon' });
          for (var w = 0; w < 4; w++) {
            var wf = child(car, [w < 2 ? -2.15 : 2.15, 1.2, w % 2 ? 3 : -3], (cyc >= 12 && cyc < 18) ? 0 : t * 6, 0, 0);
            pen.part(wf, 'cyl', [0, 0, 0], [2.4, 0.3, 2.4], '#1a1a1a', { rz: Math.PI / 2 });
          }
          if (!pen.near) return;
          if (spec.seller_p) {
            var sf = frame(spec.seller_p, Math.PI, 1);
            person(pen, sf, { shirt: '#6a4a3a', legs: '#4a3a2a', skin: SKINS[1], arms: [-2.4 + Math.sin(t * 2) * 0.4, -0.3],
                              hat: function (pn, hd) { pn.part(hd, 'cyl', [0, 1.3, 0], [1.9, 0.3, 1.9], '#8a6a3a'); pn.part(hd, 'sph', [0.5, 1.5, 0], [0.5, 0.5, 0.5], '#d8243a'); } });
            pen.part(sf, 'box', [0, 1.1, 0], [2.4, 2.2, 1.6], '#5a3a2a');
          }
          if (spec.boy_p) {
            person(pen, frame(spec.boy_p, Math.PI + Math.sin(t * 0.5) * 0.6, 0.8), { shirt: '#5a5a6a', legs: '#3a3a4a', skin: SKINS[4],
              arms: [-2.8 + Math.abs(Math.sin(t * 3)) * 0.5, -0.4], hat: function (pn, hd) { pn.part(hd, 'cyl', [0, 1.3, 0.2], [1.4, 0.4, 1.6], '#4a4a5a'); } });
          }
          if (spec.doorman_p) {
            var df = frame(spec.doorman_p, Math.PI, 1);
            person(pen, df, { shirt: '#6a1a2a', legs: '#1a1a1a', skin: SKINS[0], arms: [cyc >= 12 && cyc < 18 ? -1.6 : -0.1, 0],
                              hat: topHat('#6a1a2a') });
            pen.part(df, 'box', [0, 3.2, 0.52], [0.3, 1.6, 0.06], GILT, { m: 'metal' });
          }
        }
      };
    });

    Rigs.register('theatre_lamps', function (spec) {
      var lamps = spec.lamps_xz || [];
      return {
        radius: 200,
        draw: function (pen, t) {
          for (var i = 0; i < lamps.length; i++) {
            var p = [lamps[i][0], spec.p[1] + 11.6, lamps[i][1]];
            if (PP.flame && pen.near) PP.flame(pen, p, t, 0.6, i, ['#ffb050', '#ffe08a', '#fff8d0']);
            pen.part(frame(p, 0, 1), 'sph', [0, 0.6, 0], [3.2, 3.2, 3.2], '#ffe0a0', { m: 'neon', a: 0.1 + 0.03 * Math.sin(t * 9 + i) });
          }
        }
      };
    });

    Rigs.register('theatre_searchlights', function (spec) {
      var from = spec.from_path || [];
      return {
        radius: 900,
        draw: function (pen, t) {
          for (var i = 0; i < from.length; i++) {
            var a = t * 0.25 + i * 2.1, lean = 0.45 + 0.15 * Math.sin(t * 0.17 + i);
            var top = [from[i][0] + Math.sin(a) * 260 * lean, from[i][1] + 300, from[i][2] + Math.cos(a) * 260 * lean];
            beam(pen, [from[i][0], from[i][1] + 2.6, from[i][2]], top, 4.0, '#fff8e0', 0.07);
            var base = frame(from[i], 0, 1);
            pen.part(base, 'box', [0, 0.8, 0], [3, 1.6, 3], '#3a3a40');
            pen.part(base, 'cyl', [0, 2.6, 0], [2.6, 2.0, 2.6], '#5a5a60', { m: 'metal' });
          }
        }
      };
    });

    // ------------------------------------------------ the storm and the lights
    Rigs.register('theatre_wind', function (spec, ctx) {
      var spin = 0, rate = 0.2, was = 'idle';
      return {
        radius: 80,
        update: function (dt) {
          var ph = twist(ctx);
          rate = approach(rate, ph === 'warn' ? 9 : 0.2, 4, dt);
          spin += rate * dt;
          if (ph === 'warn' && was !== 'warn') { sound(ctx, 'pp_th_wind', spec.p, 0.9, 140); sound(ctx, 'pp_th_thunder', spec.p, 1, 160); }
          was = ph;
        },
        draw: function (pen, t) {
          var drum = child(frame([spec.p[0], spec.p[1] + 3.2, spec.p[2]], 0, 1), [0, 0, 0], spin, 0, 0);
          for (var k = 0; k < 8; k++) {
            var a = k * TAU / 8;
            pen.part(drum, 'box', [0, Math.cos(a) * 1.4, Math.sin(a) * 1.4], [3.0, 0.3, 0.5], '#8a6a40');
          }
          pen.part(drum, 'cyl', [0, 0, 0], [0.3, 3.4, 0.3], '#2a2a2a', { rz: Math.PI / 2 });
          if (spec.sheet_p) {
            var wob = rate > 1 ? Math.sin(t * 30) * 0.08 * Math.min(1, rate / 9) : 0;
            pen.part(child(frame([spec.sheet_p[0], spec.sheet_p[1] + 5, spec.sheet_p[2]], 0, 1), [0, 0, 0], 0, 0, wob), 'box', [0, -5, 0], [0.12, 10, 4], '#9a9aa0', { m: 'metal' });
          }
        }
      };
    });

    Rigs.register('theatre_footlights', function (spec, ctx) {
      var lit = 1;
      return {
        radius: 140,
        update: function (dt) { lit = approach(lit, twist(ctx) === 'warn' ? 0.15 : 1, 1.5, dt); },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), w = spec.w || 50;
          pen.part(f, 'box', [0, 1.6, -0.6], [w, 3.2, 0.1], '#ffe8a8', { m: 'neon', a: 0.08 * lit });
          for (var k = 0; k < 14; k++) pen.part(f, 'sph', [-w / 2 + (k + 0.5) * w / 14, 0.25, 0], [0.7, 0.4, 0.4], '#fff4c0', { m: 'neon', a: lit * (0.8 + 0.2 * Math.sin(t * 7 + k)) });
        }
      };
    });

    Rigs.register('theatre_ropes', function (spec, ctx) {
      var n = spec.n || 16, lift = 0;
      return {
        radius: 70,
        update: function (dt) { lift = approach(lift, twist(ctx) === 'warn' ? 1 : 0, 0.4, dt); },
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var k = 0; k < n; k += 3) {
            var y = spec.p[1] + 4 + ((k / 3) % 2 ? lift : 1 - lift) * 8;
            pen.part(frame([spec.p[0] + 0.6, y, spec.p[2] - 8.5 + k], 0, 1), 'box', [0, 0, 0], [0.9, 1.4, 0.9], '#8a7a5a');
          }
        }
      };
    });

    Rigs.register('theatre_painter', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          var x = spec.p[0] + Math.sin(t * 0.1) * 14;
          var f = frame([x, spec.p[1], spec.p[2]], Math.PI, 1), stroke = Math.sin(t * 2.2);
          person(pen, f, { shirt: '#e8e0d0', legs: '#6a6a7a', skin: SKINS[2], arms: [-2.4 + stroke * 0.5, -0.4], walk: Math.abs(Math.cos(t * 0.1)) > 0.3 ? t * 3 : 0,
                           hat: function (pn, hd) { pn.part(hd, 'cyl', [0, 1.25, 0.1], [1.4, 0.3, 1.5], '#e8e0d0'); } });
          var arm = child(f, [-1.5, 3.9, 0], -2.4 + stroke * 0.5, 0, 0);
          pen.part(arm, 'box', [0, -4.0, 0], [0.15, 6.0, 0.15], '#8a6a40');
          pen.part(arm, 'box', [0, -7.2, 0], [0.6, 0.6, 0.3], ['#3a6a9a', '#c84a3a', '#4a8a4a'][Math.floor(t / 9) % 3]);
        }
      };
    });

    // ------------------------------------------------ the park
    Rigs.register('theatre_fountain', function (spec) {
      return {
        radius: 90,
        draw: function (pen, t) {
          for (var k = 0; k < 10; k++) {
            var a = k * TAU / 10, u = ((t * 0.8 + k * 0.1) % 1);
            var r = u * 3.4, y = spec.p[1] + 0.6 + u * 2.6 - u * u * 3.4;
            pen.part(frame([spec.p[0] + Math.cos(a) * r, y, spec.p[2] + Math.sin(a) * r], 0, 1), 'sph', [0, 0, 0], [0.35, 0.5, 0.35], '#cfe8ff', { a: 0.6 });
          }
          pen.part(frame(spec.p, 0, 1), 'cyl', [0, 1.0 + Math.sin(t * 6) * 0.1, 0], [0.5, 2.0, 0.5], '#e0f0ff', { a: 0.5 });
        }
      };
    });

    Rigs.register('theatre_pigeons', function (spec, ctx) {
      var up = 0;
      return {
        radius: 80,
        update: function (dt) {
          var q = nearest(ctx, spec.p, 9, 6);
          up = approach(up, q ? 1 : 0, q ? 1.2 : 0.15, dt);
        },
        draw: function (pen, t) {
          if (!pen.near || !PP.bird) return;
          for (var i = 0; i < 7; i++) {
            var seed = hash(i + 3), x = spec.p[0] + (seed - 0.5) * 14, z = spec.p[2] + (hash(i + 11) - 0.5) * 14;
            var y = spec.p[1] + 0.35 + up * (8 + i * 1.5), peck = up > 0.05 ? 0 : Math.max(0, Math.sin(t * 3 + i * 2)) * 0.4;
            var f = child(frame([x + up * i * 2, y, z - up * 6], seed * TAU + (up > 0.05 ? 0 : Math.sin(t * 0.4 + i)), 0.6), [0, 0, 0], peck, 0, 0);
            PP.bird(pen, f, up > 0.05 ? t * 10 + i : null, '#8a909a', { head: '#5a7a8a', beak: '#3a3a3a' });
          }
        }
      };
    });

    // ------------------------------------------------ the easter eggs
    Rigs.register('theatre_trap', function (spec, ctx) {
      var rise = 0, until = 0, rest = 0;
      return {
        radius: 70,
        update: function (dt, t) {
          var q = nearest(ctx, spec.p, 6, 4);
          if (q && t > rest && rise < 0.01) { until = t + 6; rest = t + 30; sound(ctx, 'pp_th_boo', spec.p, 1, 60); }
          rise = approach(rise, t < until ? 1 : 0, t < until ? 1.6 : 0.8, dt);
        },
        draw: function (pen, t) {
          if (rise < 0.01) return;
          var y = spec.p[1] - 6.6 + rise * 6.6, f = frame([spec.p[0], y, spec.p[2]], Math.PI + Math.sin(t * 2) * 0.4, 1);
          pen.part(f, 'box', [0, -0.15, 0], [3.9, 0.3, 3.9], '#3a2a1e');
          person(pen, f, { shirt: '#c81a1a', legs: '#5a0a0a', skin: '#e85a3a', arms: [-2.6, -2.6],
                           hat: function (pn, hd) { pn.part(hd, 'cone', [-0.45, 1.4, 0], [0.35, 0.8, 0.35], '#1a1a1a'); pn.part(hd, 'cone', [0.45, 1.4, 0], [0.35, 0.8, 0.35], '#1a1a1a'); } });
          pen.part(f, 'box', [0, 3.2, -0.7], [3.4, 4.6, 0.2], '#1a1a1a', { rx: 0.2 });
          if (PP.puff) for (var k = 0; k < 5; k++) PP.puff(pen, [spec.p[0] + Math.sin(k * 2.4) * 2, spec.p[1] + 0.5 + ((t * 0.7 + k * 0.2) % 1) * 4, spec.p[2] + Math.cos(k * 2.4) * 2], (t * 0.7 + k * 0.2) % 1, 2.2, '#e83a2a', 0.5);
        }
      };
    });

    Rigs.register('theatre_greylady', function (spec, ctx) {
      var seen = 0, sighed = 0;
      return {
        radius: 120,
        update: function (dt, t) {
          var x = spec.p[0] + Math.sin(t * 0.05) * (spec.span || 40), q = nearest(ctx, [x, spec.p[1], spec.p[2]], 10, 5);
          seen = approach(seen, q ? 0 : 1, q ? 2 : 0.3, dt);
          if (q && seen > 0.5 && t - sighed > 20) { sighed = t; sound(ctx, 'pp_th_sigh', [x, spec.p[1], spec.p[2]], 0.8, 40); }
        },
        draw: function (pen, t) {
          var vis = Math.max(0, Math.sin(t * 0.07)) * seen;
          if (vis < 0.05) return;
          var x = spec.p[0] + Math.sin(t * 0.05) * (spec.span || 40);
          var f = frame([x, spec.p[1] + 0.3 + Math.sin(t) * 0.2, spec.p[2]], Math.cos(t * 0.05) > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
          pen.part(f, 'cone', [0, 2.2, 0], [3.0, 4.4, 2.4], '#c8c8d8', { m: 'neon', a: 0.3 * vis });
          pen.part(f, 'box', [0, 4.4, 0], [1.6, 1.6, 1.0], '#c8c8d8', { m: 'neon', a: 0.35 * vis });
          pen.part(f, 'cyl', [0, 5.8, 0], [1.1, 1.2, 1.1], '#e0e0ee', { m: 'neon', a: 0.4 * vis });
          pen.part(f, 'sph', [0, 6.6, -0.3], [1.4, 1.0, 1.3], '#a8a8b8', { m: 'neon', a: 0.3 * vis });
        }
      };
    });

    Rigs.register('theatre_rabbit', function (spec, ctx) {
      var out = 0, until = 0, rest = 0;
      return {
        radius: 40,
        update: function (dt, t) {
          var q = nearest(ctx, spec.p, 4.5, 6);
          if (q && t > rest) { until = t + 3.5; rest = t + 12; }
          out = approach(out, t < until ? 1 : 0, 3, dt);
        },
        draw: function (pen, t) {
          if (out < 0.02) return;
          var f = frame([spec.p[0], spec.p[1] + 1.0 + out * 1.0, spec.p[2]], Math.sin(t) * 0.5, 1);
          pen.part(f, 'sph', [0, 0.2, 0], [0.9, 0.9, 0.9], '#f8f8f8');
          pen.part(f, 'box', [-0.2, 0.9, 0], [0.18, 0.9 + Math.sin(t * 9) * 0.05, 0.12], '#f8f8f8');
          pen.part(f, 'box', [0.2, 0.9, 0], [0.18, 0.9, 0.12], '#f8f8f8');
          pen.part(f, 'sph', [0, 0.25, 0.45], [0.16, 0.12 + Math.abs(Math.sin(t * 14)) * 0.04, 0.1], '#f0a0b0');
          pen.part(f, 'box', [-0.18, 0.4, 0.42], [0.1, 0.12, 0.04], '#1a1a1a');
          pen.part(f, 'box', [0.18, 0.4, 0.42], [0.1, 0.12, 0.04], '#1a1a1a');
        }
      };
    });

    Rigs.register('theatre_applause', function (spec, ctx) {
      var rest = 0, at = -1e9;
      return {
        radius: 160,
        update: function (dt, t) {
          var q = nearest(ctx, spec.p, 4, 2);
          if (q && t > rest) {
            rest = t + 20; at = t; applauseAt = performance.now() / 1000;
            sound(ctx, 'pp_th_applause', spec.p, 1, 200);
          }
        },
        draw: function (pen, t) {
          var k = t - at;
          if (k > 6 || k < 0) return;
          for (var i = 0; i < 9; i++) {
            var u = Math.min(1, k / (1.6 + (i % 3) * 0.3)), sx = (hash(i) - 0.5) * 50, sz = 34 + hash(i + 4) * 10;
            var x = sx + (spec.p[0] + (hash(i + 9) - 0.5) * 8 - sx) * u, z = sz + (spec.p[2] - 2 - sz) * u;
            var y = 20 + (spec.p[1] + 0.2 - 20) * u + Math.sin(u * Math.PI) * 10;
            var f = frame([x, y, z], k * 5 + i, 1);
            pen.part(f, 'cone', [0, 0, 0], [0.6, 0.9, 0.6], '#d8243a');
            pen.part(f, 'box', [0, -0.8, 0], [0.12, 1.2, 0.12], '#3a7a3a');
          }
          var drop = Math.min(1, k / 1.2);
          pen.part(frame([spec.p[0], spec.p[1] + 26 - drop * 12, spec.p[2] - 4], 0, 1), 'box', [0, 0, 0], [16, 3.2, 0.2], GILT,
                   { dec: 't~BRAVO!~#8a1a2a~#f2d878~5.0' });
        }
      };
    });

    Rigs.register('theatre_cat', function (spec, ctx) {
      var awake = 0, purred = 0;
      return {
        radius: 40,
        update: function (dt, t) {
          var q = nearest(ctx, spec.p, 5, 6);
          awake = approach(awake, q ? 1 : 0, 1.5, dt);
          if (q && q.d < 3 && t - purred > 6) { purred = t; sound(ctx, 'pp_th_purr', spec.p, 0.8, 20); }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0.4, 1), c = '#d8a060', breathe = 1 + Math.sin(t * 2) * 0.04;
          pen.part(f, 'sph', [0, 0.45, 0], [1.6 * breathe, 0.9, 1.0], c);
          var hd = child(f, [0.75, 0.55 + awake * 0.35, 0.1], 0, awake * 0.5, 0);
          pen.part(hd, 'sph', [0, 0, 0], [0.8, 0.7, 0.7], c);
          pen.part(hd, 'cone', [-0.05, 0.42, -0.2], [0.25, 0.35, 0.2], c);
          pen.part(hd, 'cone', [-0.05, 0.42, 0.2], [0.25, 0.35, 0.2], c);
          if (awake > 0.3) {
            pen.part(hd, 'box', [0.36, 0.1, -0.15], [0.05, 0.12, 0.12], '#3a8a3a', { m: 'neon' });
            pen.part(hd, 'box', [0.36, 0.1, 0.15], [0.05, 0.12, 0.12], '#3a8a3a', { m: 'neon' });
          }
          pen.part(child(f, [-0.8, 0.4, 0], 0, Math.sin(t * (1 + awake * 3)) * 0.6, 0), 'box', [-0.7, 0, 0], [1.4, 0.2, 0.2], c);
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

    Intro.register('pp_theatre', {
      name: NAME,
      tagline: 'Scene change! Be someone else before the curtain goes up.',
      accent: ACCENT,
      cues: [[0.2, 'pp_th_tuning', 0.7], [1.2, 'pp_curtain', 0.9], [3.4, 'pp_th_fanfare', 0.9], [4.6, 'pp_th_applause', 0.8]],
      shakes: [[3.4, 2, 0.15]],
      tagY: 660, tagAt: 4.9,
      setup: function (r) {
        var d = { heads: [], stars: [] };
        for (var i = 0; i < 34; i++) d.heads.push({ x: between(r, -20, VW + 20), y: between(r, 790, 900), s: between(r, 26, 40) });
        for (var s = 0; s < 40; s++) d.stars.push({ x: between(r, 420, 1180), y: between(r, 200, 420), k: r() });
        return d;
      },
      draw: function (ctx, t, d) {
        ctx.fillStyle = '#140a10'; ctx.fillRect(0, 0, VW, VH);
        // the stage behind the arch: a night sky, the battlements, the spot
        var open = seg(t, 1.2, 3.2);
        var sky = ctx.createLinearGradient(0, 180, 0, 640);
        sky.addColorStop(0, '#0e1838'); sky.addColorStop(1, '#2a3a6a');
        ctx.fillStyle = sky; ctx.fillRect(400, 180, 800, 470);
        d.stars.forEach(function (s) { ctx.fillStyle = 'rgba(255,248,220,' + (0.4 + 0.6 * Math.abs(Math.sin(t * 2 + s.k * 9))) + ')'; ctx.fillRect(s.x, s.y, 3, 3); });
        ctx.fillStyle = '#f4ecd0'; ctx.beginPath(); ctx.arc(1040, 260, 40, 0, TAU); ctx.fill();
        ctx.fillStyle = '#4a4a52'; ctx.fillRect(400, 470, 800, 180);
        for (var c = 0; c < 10; c++) ctx.fillRect(410 + c * 80, 440, 46, 40);
        ctx.fillStyle = '#0e0a0e'; ctx.fillRect(760, 540, 80, 110);
        ctx.fillStyle = '#3a2a1e'; ctx.fillRect(400, 640, 800, 30);
        if (open > 0.6) {
          additive(ctx, function () { dot(ctx, '#fff4d0', 800, 600, 160 + 20 * Math.sin(t * 3), 0.55 * seg(t, 2.6, 3.4)); });
          ctx.fillStyle = '#1a1a1a';
          ctx.fillRect(784, 540, 32, 70); ctx.beginPath(); ctx.arc(800, 528, 16, 0, TAU); ctx.fill();
          ctx.fillStyle = '#f0ead8'; ctx.beginPath(); ctx.arc(836, 528, 11, 0, TAU); ctx.fill();
        }
        // the curtains part
        var half = 400 * (1 - open * 0.88);
        for (var side = 0; side < 2; side++) {
          for (var k = 0; k < 8; k++) {
            var w = half / 8, x = side ? 1200 - (k + 1) * w : 400 + k * w;
            ctx.fillStyle = k % 2 ? '#8a1a2a' : '#5e0e1c'; ctx.fillRect(x, 180, w + 1, 490);
          }
          ctx.fillStyle = '#e0b040'; ctx.fillRect(side ? 1200 - half : 400, 650, half, 16);
        }
        // the proscenium, gilt; the pelmet; the footlights
        ctx.fillStyle = '#e8d8b0'; ctx.fillRect(330, 120, 70, 560); ctx.fillRect(1200, 120, 70, 560); ctx.fillRect(330, 100, 940, 80);
        ctx.strokeStyle = '#e0b040'; ctx.lineWidth = 10; ctx.strokeRect(396, 176, 808, 498);
        ctx.fillStyle = '#8a1a2a'; ctx.fillRect(400, 180, 800, 46);
        ctx.fillStyle = '#e0b040'; for (var f = 0; f < 20; f++) ctx.fillRect(404 + f * 40, 222, 22, 10);
        for (var l = 0; l < 16; l++) additive(ctx, function () { dot(ctx, '#ffe8a0', 420 + l * 51, 676, 26, 0.5); });
        // boxes either side, the audience's heads in the foreground
        [[150, 300], [1450, 300]].forEach(function (b) {
          ctx.fillStyle = '#5e0e1c'; ctx.fillRect(b[0] - 110, b[1], 220, 160);
          ctx.fillStyle = '#e0b040'; ctx.fillRect(b[0] - 120, b[1] + 150, 240, 16);
          ctx.fillStyle = '#2a1a1a'; ctx.beginPath(); ctx.arc(b[0] - 30, b[1] + 120, 22, 0, TAU); ctx.arc(b[0] + 40, b[1] + 116, 20, 0, TAU); ctx.fill();
        });
        d.heads.forEach(function (h, i) {
          ctx.fillStyle = '#0a0608'; ctx.beginPath(); ctx.arc(h.x + Math.sin(t + i) * 2, h.y, h.s, 0, TAU); ctx.fill();
          ctx.fillRect(h.x - h.s * 1.3, h.y + h.s * 0.7, h.s * 2.6, 140);
        });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase();
        var k = outBack(seg(t, 4.5, 5.2), 1.3);
        if (k <= 0) return;
        ctx.save(); ctx.translate(800, 380); ctx.scale(k, k);
        var size = fitSize(ctx, name, 'bold #px Georgia, serif', 86, 980, 0.06);
        ctx.fillStyle = 'rgba(40,8,16,0.88)'; ctx.fillRect(-560, -size * 0.9, 1120, size * 1.8);
        ctx.strokeStyle = '#e0b040'; ctx.lineWidth = 6; ctx.strokeRect(-546, -size * 0.9 + 12, 1092, size * 1.8 - 24);
        ctx.font = 'bold ' + size + 'px Georgia, serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#f2d878'; ctx.fillText(name, 0, 4);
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
    Thumbs.registerWorld('pp_theatre', {
      sky: { top: '#141a3a', horizon: '#c8705a', sun: [-0.6, 0.12, 0.7], clouds: 0.3, tint: '#ffc890' },
      camera: [[5, 4.6, 11], [0, 2.4, -4], 50],
      build: function (parts, k) {
        k.box([0, -0.25, 0], [60, 0.5, 40], '#4a3424');
        k.box([-17, 10, 4], [1.2, 20, 24], '#2a1418'); k.box([17, 10, 4], [1.2, 20, 24], '#2a1418');
        k.box([0, 10, -14], [60, 20, 0.6], '#1a2a5a');
        k.box([-15, 11, -8], [2.4, 22, 1.2], '#e8d8b0'); k.box([15, 11, -8], [2.4, 22, 1.2], '#e8d8b0');
        k.box([0, 20.5, -8], [32, 3, 1.2], '#e8d8b0'); k.box([0, 18.6, -7.2], [28, 1.0, 0.3], '#e0b040');
        for (var i = 0; i < 6; i++) {
          k.box([-13.2 + i * 0.7, 9, -7.6], [0.75, 18, 0.5], i % 2 ? '#8a1a2a' : '#5e0e1c');
          k.box([13.2 - i * 0.7, 9, -7.6], [0.75, 18, 0.5], i % 2 ? '#8a1a2a' : '#5e0e1c');
        }
        k.box([0, 2, -11], [20, 4, 4], '#5a5048');
        for (var c = -4; c <= 4; c++) k.box([c * 2.2, 9, -12.6], [1.2, 1.2, 0.8], '#8a8478');
        k.box([0, 6, -12.6], [20, 6, 0.8], '#8a8478');
        k.shape('cyl', [0, 0.05, -2], [9, 0.1, 9], '#fff4d0');
        k.attach(-3, 0, 0, 0.3, [{ t: 'cyl', p: [0, 0.06, 0], s: [1.6, 0.12, 1.6], c: '#1a1a1a' }, { t: 'cyl', p: [0, 0.8, 0], s: [1.1, 1.4, 1.1], c: '#1a1a1a' },
                                 { t: 'cyl', p: [0, 0.45, 0], s: [1.12, 0.25, 1.12], c: '#8a1a2a' }].concat(eyes(1.0, 0.56, 0.26)));
        k.attach(2.5, 0, 1, -0.3, [{ t: 'box', p: [0, 0.2, 0], s: [1.6, 0.4, 1.6], c: '#8a1a2a' }, { t: 'sph', p: [0, 0.85, 0], s: [1.0, 0.9, 1.1], c: '#f0ead8' },
                                   { t: 'box', p: [-0.22, 0.95, 0.5], s: [0.22, 0.22, 0.06], c: '#1a1a1a' }, { t: 'box', p: [0.22, 0.95, 0.5], s: [0.22, 0.22, 0.06], c: '#1a1a1a' }]);
        k.attach(6, 0, -1, 0, [{ t: 'box', p: [0, 0.1, 0], s: [1.4, 0.2, 1.4], c: '#8a1a2a' }, { t: 'cyl', p: [0, 0.45, 0], s: [1.1, 0.5, 1.1], c: '#e0b040', m: 'metal' },
                               { t: 'cone', p: [-0.4, 0.9, 0], s: [0.3, 0.4, 0.3], c: '#e0b040', m: 'metal' }, { t: 'cone', p: [0.4, 0.9, 0], s: [0.3, 0.4, 0.3], c: '#e0b040', m: 'metal' }].concat(eyes(0.45, 0.58, 0.25)));
        for (var f = 0; f < 10; f++) k.shape('sph', [-9 + f * 2, 0.3, 4], [0.5, 0.4, 0.4], '#fff4c0');
      }
    });
  }
})(window);
