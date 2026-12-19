/* Tock & Sons Curiosities (Prop Panic) -- the place's own client script:
   its moving scenery, its arrival scene and its world-page picture
   (app/game/maps/events/prop_panic/curio.py builds the shop; the cuckoo
   clocks' pointing birds are drawn by the world's plugin).

   Rigs (all drawn, none solid):
     curio_cuckoos     the shop's cuckoo clocks: pendulums, and the birds out
                       when they strike
     curio_tower       the great clock on the tower, its hands going round
     curio_pendulums   the grandfather clocks' pendulums swinging
     curio_tock        old Mr Tock at his bench with his loupe
     curio_shoppers    a lady and a gentleman browsing the shop floor
     curio_orrery      the brass orrery turning in the showroom
     curio_pub         the landlord and the regulars singing in the Crooked Spoon
     curio_cab         the cab horse stamping, its breath in the cold
     curio_street      the constable on his beat, a newsboy, the chestnut brazier
     curio_lamps       the gas lamps' flames
     curio_horse       the old horse in the stable
     curio_automaton   the chess-playing automaton in the attic (sit with it...)
     curio_raven       a raven on the tower (it has things to say)
     curio_cat         the shop cat asleep on the counter (stroke her...)
     curio_ballerina   the music box ballerina (open the lid by standing close)
     curio_ghost       somebody in the attic who is not there */
(function (global) {
  'use strict';
  var NAME = 'Tock & Sons Curiosities', ACCENT = '#c8a048';
  var TAU = Math.PI * 2;
  var BRASS = '#c8a048', WOOD = '#5a3a24', CREAM = '#e8e0c8', SOOT = '#2a2a2e', GAS = '#ffd890';
  var PORCELAIN = '#f0d0b0';     // the music box's dancer

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('pp_cu_chime', function (vol) {
      var notes = [659, 523, 587, 392, 392, 587, 659, 523];
      for (var i = 0; i < notes.length; i++) {
        (function (f, k) { this.later(k * 360, function () { this.tone({ type: 'sine', freq: f, dur: 0.7, gain: 0.06 * vol }); }); }).call(this, notes[i], i);
      }
    });
    GA.register('pp_cu_purr', function (vol) {
      for (var i = 0; i < 4; i++) this.later(i * 260, function () { this.noise({ filter: 'lowpass', freq: 150, dur: 0.22, gain: 0.12 * vol }); });
    });
    GA.register('pp_cu_box', function (vol) {
      var notes = [1047, 1319, 1568, 1319, 1175, 988, 1047];
      for (var i = 0; i < notes.length; i++) {
        (function (f, k) { this.later(k * 230, function () { this.tone({ type: 'sine', freq: f, dur: 0.3, gain: 0.04 * vol }); }); }).call(this, notes[i], i);
      }
    });
    GA.register('pp_cu_croak', function (vol) {
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 420, dur: 0.35, gain: 0.18 * vol });
      this.tone({ type: 'sawtooth', freq: 180, freqEnd: 120, dur: 0.3, gain: 0.04 * vol });
    });
    GA.register('pp_cu_whinny', function (vol) {
      this.tone({ type: 'sawtooth', freq: 600, freqEnd: 900, dur: 0.25, gain: 0.04 * vol });
      this.later(250, function () { this.tone({ type: 'sawtooth', freq: 880, freqEnd: 500, dur: 0.6, gain: 0.04 * vol }); });
    });
    GA.register('pp_cu_check', function (vol) {
      this.noise({ filter: 'bandpass', freq: 2200, dur: 0.05, gain: 0.15 * vol });
      this.later(400, function () { this.tone({ type: 'square', freq: 220, freqEnd: 180, dur: 0.4, gain: 0.03 * vol }); });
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
    /* Somebody in a scene: one of the map's mannequins (PPRigs.person,
       static/js/game/mannequin.js) -- a Victorian street says who everybody
       is with hats: a top hat, a bonnet, a constable's helmet, a cap. */
    function person(pen, f, o) { return PP.person ? PP.person(pen, f, o) : null; }
    function MQ() { return global.Mannequin; }
    function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
    function stool(pen, f, h) {
      pen.part(f, 'cyl', [0, h - 0.15, -0.1], [1.5, 0.3, 1.5], WOOD);
      for (var k = 0; k < 3; k++) {
        var a = k / 3 * TAU;
        pen.part(f, 'box', [Math.sin(a) * 0.5, (h - 0.3) / 2, -0.1 + Math.cos(a) * 0.5], [0.16, h - 0.3, 0.16], '#3a2414');
      }
    }
    var FACING = [0, Math.PI / 2, Math.PI, -Math.PI / 2];

    // ------------------------------------------------ the cuckoo clocks
    Rigs.register('curio_cuckoos', function (spec, ctx) {
      var clocks = spec.clocks_xz || [], out = 0, rang = -1;
      return {
        radius: 160,
        update: function (dt) {
          var ph = twist(ctx);
          out = approach(out, ph === 'on' ? 1 : 0, ph === 'on' ? 4 : 1.5, dt);
          if (ph === 'warn' && rang !== 1 && clocks.length) { rang = 1; sound(ctx, 'pp_cu_chime', [clocks[0][0], clocks[0][3], clocks[0][1]], 0.8, 200); }
          if (ph === 'idle') rang = -1;
        },
        draw: function (pen, t) {
          for (var i = 0; i < clocks.length; i++) {
            var C = clocks[i], f = frame([C[0], C[3], C[1]], FACING[C[2] || 0], 1);
            if (!pen.near && pen.away && pen.away([C[0], C[3], C[1]]) > 70) continue;
            var sw = Math.sin(t * 3.1 + i) * 0.35;
            var pend = child(f, [0, 0.2, 0.75], 0, 0, sw);
            pen.part(pend, 'box', [0, -1.0, 0], [0.08, 2.0, 0.06], BRASS, { m: 'metal' });
            pen.part(pend, 'cyl', [0, -2.1, 0], [0.5, 0.06, 0.5], BRASS, { m: 'metal', rx: Math.PI / 2 });
            if (out > 0.02) {
              var bird = child(f, [0, 2.6, 0.6 + out * 1.4], Math.sin(t * 12) * 0.2 * out, 0, 0);
              pen.part(bird, 'box', [0, 0, 0.6], [0.1, 0.1, 1.2], WOOD);
              pen.part(bird, 'sph', [0, 0.2, 1.3], [0.7, 0.6, 0.9], '#f2c230');
              pen.part(bird, 'cone', [0, 0.25, 1.85], [0.25, 0.4, 0.25], '#f08a2a', { rx: Math.PI / 2 });
              pen.part(bird, 'box', [0, 0.45, 1.1], [0.6, 0.15, 0.5], '#d8a020', { rz: Math.sin(t * 20) * 0.6 });
            }
          }
        }
      };
    });

    // ------------------------------------------------ the tower clock
    Rigs.register('curio_tower', function (spec) {
      return {
        radius: 120,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          var now = new Date(), hrs = (now.getHours() % 12) + now.getMinutes() / 60, mins = now.getMinutes() + now.getSeconds() / 60;
          var h = child(f, [0, 0, 0.1], 0, 0, -hrs / 12 * TAU), m = child(f, [0, 0, 0.2], 0, 0, -mins / 60 * TAU);
          pen.part(h, 'box', [0, 1.6, 0], [0.5, 3.2, 0.1], SOOT);
          pen.part(m, 'box', [0, 2.3, 0], [0.35, 4.6, 0.1], SOOT);
          pen.part(f, 'cyl', [0, 0, 0.3], [0.6, 0.1, 0.6], BRASS, { m: 'metal', rx: Math.PI / 2 });
          pen.part(f, 'cyl', [0, 0, -0.05], [11.6, 0.05, 11.6], '#fff4c8', { m: 'neon', a: 0.25 + 0.05 * Math.sin(t), rx: Math.PI / 2 });
        }
      };
    });

    // ------------------------------------------------ the grandfather clocks
    Rigs.register('curio_pendulums', function (spec) {
      var clocks = spec.clocks_xz || [];
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < clocks.length; i++) {
            var C = clocks[i], f = frame([C[0], spec.p[1] + 6.0, C[1]], C[2] || 0, 1);
            var p = child(f, [0, 0, 0.12], 0, 0, Math.sin(t * 2.2 + i * 0.7) * 0.22);
            pen.part(p, 'box', [0, -2.0, 0], [0.08, 4.0, 0.05], BRASS, { m: 'metal' });
            pen.part(p, 'cyl', [0, -4.1, 0], [0.9, 0.06, 0.9], BRASS, { m: 'metal', rx: Math.PI / 2 });
          }
        }
      };
    });

    // ------------------------------------------------ Mr Tock
    Rigs.register('curio_tock', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          // at the workbench's side (the bench, 3.6 across, is in front of
          // him), on a stool, his loupe screwed in: tinkering with a clock,
          // and now and then sitting back to look at it
          var M = MQ();
          var look = Math.sin(t * 0.4) > 0.6 ? 1 : 0;
          var f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, -3.4], 0, 0, 0);
          stool(pen, f, 1.4);
          if (M) {
            var o = M.merge(M.idle(t, 2), PP.seated(1.4, { t: t, wear: ['eyeglass'], kit: [{ k: 'apron', c: '#6a4a2a' }], ll: 0, rl: 0,
                                                           nod: look ? 0.0 : 0.42, lean: look ? -0.05 : 0.18 }));
            if (look) { o.aimL = PP.handAt(1, 0.4, 1.4); o.aimR = PP.handAt(-1, -0.6, 1.2); o.hold = 'screwdriver'; o.turn = 0.2; }
            else {
              o.aimL = PP.handAt(1, 0.3, 1.15);
              o.aimR = PP.handAt(-1, -0.3 + Math.sin(t * 6) * 0.06, 1.2 + Math.abs(Math.sin(t * 6)) * 0.05); o.hold = 'screwdriver';
            }
            person(pen, f, o);
          }
          pen.part(frame([spec.p[0] + 0.6, spec.p[1] + 3.05, spec.p[2] + (look ? 0.4 : 0)], 0, 1), 'cyl', [0, 0, 0], [1.0, 0.1, 1.0], BRASS, { m: 'metal' });
        }
      };
    });

    // ------------------------------------------------ shoppers
    Rigs.register('curio_shoppers', function (spec) {
      var pts = spec.route_path || [], n = spec.n || 2;
      function along(s) {
        var total = 0, legs = [], i;
        for (i = 0; i < pts.length - 1; i++) { var L = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][2] - pts[i][2]); legs.push(L); total += L; }
        var k = ((s % total) + total) % total;
        for (i = 0; i < legs.length; i++) {
          if (k <= legs[i]) { var u = k / legs[i]; return { p: [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1], pts[i][2] + (pts[i + 1][2] - pts[i][2]) * u], yaw: Math.atan2(pts[i + 1][0] - pts[i][0], pts[i + 1][2] - pts[i][2]), total: total }; }
          k -= legs[i];
        }
        return { p: pts[0], yaw: 0, total: total };
      }
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!pen.near || pts.length < 2) return;
          // round the shop floor, stopping at each corner of their round to
          // look over the displays there
          var M = MQ();
          if (!M) return;
          var stops = pts.slice(0, pts.length - 1).map(function (q) { return { p: q, face: null, dwell: 3.2 }; });
          for (var i = 0; i < n; i++) {
            var at = PP.tour(stops, t + i * 31, 1.6, true);
            var o = at.moving ? PP.stride(at.s, 0.4) : M.merge(M.idle(t, i * 3), at.turning ? M.walk(at.wait * 8, 0.14) : null);
            if (!at.moving && at.wait > 0.7 && at.left > 0.6) { o.turn = Math.sin(t * 0.5 + i) * 0.7 + (i % 2 ? 0.6 : -0.6); o.nod = 0.2; }
            if (i % 2) o = M.merge(o, { t: t, hat: 'bonnet', hatColour: '#e8d0d8', band: '#6a2a3a', kit: [{ k: 'scarf', c: '#6a2a3a' }],
                                        holdL: 'basket', aimL: [1.48, 0.62, 0.42] });
            else {
              o = M.merge(o, { t: t, hat: 'tophat', kit: [{ k: 'tie', c: '#2a2a3a' }] });
              if (!at.moving) { o.aimR = [-0.45, 0.7, -1.2]; o.aimL = [0.45, 0.7, -1.2]; }
            }
            person(pen, frame(at.p, at.yaw, 1), o);
          }
        }
      };
    });

    // ------------------------------------------------ the orrery
    Rigs.register('curio_orrery', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'sph', [0, 0, 0], [1.2, 1.2, 1.2], '#ffd23a', { m: 'neon' });
          var orbits = [[1.6, 1.0, '#a8a8a8'], [2.4, 0.6, '#e8c890'], [3.3, 0.45, '#3a7ad8'], [4.2, 0.3, '#c8603a']];
          for (var i = 0; i < orbits.length; i++) {
            var arm = child(f, [0, -0.2 - i * 0.12, 0], 0, t * orbits[i][1], 0);
            pen.part(arm, 'box', [orbits[i][0] / 2, 0, 0], [orbits[i][0], 0.06, 0.06], BRASS, { m: 'metal' });
            pen.part(arm, 'sph', [orbits[i][0], 0.3, 0], [0.45, 0.45, 0.45], orbits[i][2]);
          }
        }
      };
    });

    // ------------------------------------------------ the Crooked Spoon
    Rigs.register('curio_pub', function (spec, ctx) {
      var seats = spec.singers_xz || [];
      return {
        radius: 50,
        draw: function (pen, t) {
          if (!pen.near) return;
          var M = MQ();
          if (!M) return;
          // the landlord behind his bar (between the counter and the shelves),
          // conducting the singing with a cloth, and the regulars on their
          // stools at the tables, swaying, tankards up on the chorus
          var lf = frame([spec.p[0], spec.p[1], spec.p[2] + 6.6], Math.PI, 1);
          var beat = Math.sin(t * 2.2);
          person(pen, lf, M.merge(M.idle(t, 1), { t: t, kit: ['apron'], wear: ['bowtie'], holdL: 'rag',
                                                  la: -1.2 - Math.max(0, Math.sin(t * 1.5)) * 1.0, lx: 0.3,
                                                  aimR: PP.handAt(-1, -0.6, 1.3), nod: beat * 0.06 }));
          for (var i = 0; i < seats.length; i++) {
            var S = seats[i], sway = Math.sin(t * 2.2 + i) * 0.2;
            var sf = frame([S[0], spec.p[1], S[1]], S[2] || 0, 1);
            stool(pen, child(sf, [0, 0, -0.3], 0, 0, 0), 1.5);
            var up = Math.max(0, Math.sin(t * 2.2 + i));
            var o = M.merge(PP.seated(1.5, { t: t, hat: i % 2 ? 'tophat' : (i ? 'bowler' : 'flatcap'), hatColour: i % 2 ? '#3a3a3a' : null,
                                             sway: sway, nod: -0.15 + beat * 0.08, tilt: sway * 0.5, hold: 'tankard', ll: 0, rl: 0 }));
            o.aimR = [-0.6 - up * 0.2, 1.3 + up * 1.3, 1.4 - up * 0.3];
            o.aimL = i === 1 ? [0.9, 2.6, 1.0] : PP.handAt(1, 0.6, 1.1);
            person(pen, child(sf, [0, 0, -0.3], 0, 0, 0), o);
          }
        }
      };
    });

    // ------------------------------------------------ the cab horse
    Rigs.register('curio_cab', function (spec, ctx) {
      var last = -1;
      return {
        radius: 80,
        draw: function (pen, t) {
          var f = frame([spec.p[0] + 10.0, 0, spec.p[2]], Math.PI / 2, 1);
          var nod = Math.sin(t * 1.2) * 0.25, stamp = Math.max(0, Math.sin(t * 0.7)) * 0.6;
          var neck = child(f, [0, 4.2, 2.6], -0.5 + nod, 0, 0);
          pen.part(neck, 'box', [0, 1.0, 0.6], [1.0, 2.4, 1.2], '#4a3a2a');
          pen.part(neck, 'box', [0, 2.2, 1.4], [0.9, 0.9, 2.0], '#4a3a2a');
          pen.part(neck, 'box', [0, 2.6, 0.4], [0.2, 0.8, 1.6], '#1a1a1a');
          pen.part(f, 'box', [0.6, stamp, 2.0], [0.5, 0.5, 0.5], '#2a2a2a');
          for (var k = 0; k < 3; k++) {
            var u = ((t * 0.5 + k / 3) % 1);
            pen.r.pushRaw('sph', spec.p[0] + 10.0 + 4.6 + u * 2, 5.0 + u * 1.5, spec.p[2], 0, 0, 0, 0.6 + u, 0.6 + u, 0.6 + u, Rigs.rgb('#e8e8e8'), 0.35 * (1 - u), 0, 3, 0, null);
          }
          // the cabbie high on his seat at the back of the hansom, the reins
          // in one hand out to the horse, the whip in the other
          var M = MQ();
          if (M) {
            var cf = frame([spec.p[0] - 2.0, 7.6, spec.p[2]], Math.PI / 2, 1);
            var co = PP.seated(0, { t: t, hat: 'tophat', hatColour: '#2a2a2a', kit: [{ k: 'scarf', c: '#5a2a1a' }], ll: 0, rl: 0,
                                    nod: 0.1, turn: Math.sin(t * 0.3) * 0.4 });
            co.aimL = PP.handAt(1, 0.35, 1.15);
            co.aimR = PP.handAt(-1, -0.7, 1.55 + Math.max(0, Math.sin(t * 0.8)) * 0.4);
            co.hold = function (pn, h) { pn.part(child(h, [0, 0, 0], -0.9, 0, 0), 'box', [0, 1.4, 0], [0.05, 2.8, 0.05], '#2a1a10'); };
            var fr = person(pen, cf, co);
            if (fr) pen.rod(Rigs.point(fr.hand.l, [0, 0, 0.2]), Rigs.point(neck, [0, 2.2, 1.6]), 0.05, '#3a2a1a');
          }
          if (Math.floor(t / 30) !== last && (t % 30) < 0.2) { last = Math.floor(t / 30); sound(ctx, 'pp_cu_whinny', spec.p, 0.7, 70); }
        }
      };
    });

    // ------------------------------------------------ the street
    Rigs.register('curio_street', function (spec, ctx) {
      var beat = spec.beat_path || [];
      return {
        radius: 160,
        draw: function (pen, t) {
          if (beat.length === 2) {
            var span = beat[1][0] - beat[0][0], k = ((t * 1.6) % (span * 2)) / span, back = k > 1;
            var x = beat[0][0] + span * (back ? 2 - k : k);
            var f = frame([x, beat[0][1], beat[0][2]], back ? -Math.PI / 2 : Math.PI / 2, 1), M = MQ();
            // the constable on his beat, his lantern low in one hand, the
            // other behind his back; the stride kept to his pace
            if (M) person(pen, f, M.merge(PP.stride(t * 1.6, 0.4), { t: t, hat: 'bobby', wear: ['badge'], holdL: 'lantern',
                                                                     aimL: [1.5, 0.65, 0.55], aimR: [-0.45, 0.7, -1.2],
                                                                     turn: Math.sin(t * 0.37) * 0.4 }));
          }
          var bp = spec.boy_p, shout = Math.sin(t * 0.8) > 0.7;
          if (bp && pen.near !== false && MQ()) {
            // the newsboy with his bundle, a paper waved up as he cries it
            var bf = frame(bp, Math.PI, 1), Mb = MQ();
            var bo = Mb.merge(Mb.idle(t, 5), { t: t, scale: 0.78, hat: 'flatcap', hatColour: '#4a4a3a', kit: ['satchel'],
                                              holdL: 'papers', aimL: [1.45, 0.8, 0.5], hold: 'newspaper' });
            if (shout) { bo.aimR = [-1.0, 3.9, 0.8]; bo.nod = -0.25; bo.bob = Math.abs(Math.sin(t * 6)) * 0.15; }
            else { bo.aimR = PP.handAt(-1, -0.6, 1.5); bo.turn = Math.sin(t * 0.6) * 0.5; }
            person(pen, bf, bo);
          }
          var br = spec.brazier_p;
          if (br) {
            for (var e = 0; e < 5; e++) {
              var u = ((t * 0.9 + e / 5) % 1);
              pen.r.pushRaw('box', br[0] + Math.sin(e * 3 + t) * 0.4, br[1] + 0.6 + u * 3, br[2] + Math.cos(e * 2 + t) * 0.4, t, e, 0,
                            0.15, 0.15, 0.15, Rigs.rgb('#ff8a2a'), 1 - u, 0, 2, 0, null);
            }
            pen.part(frame([br[0], br[1] + 0.4, br[2]], 0, 1), 'cyl', [0, 0, 0], [1.6, 0.3, 1.6], '#ff6a1a', { m: 'neon' });
          }
        }
      };
    });

    // ------------------------------------------------ gas lamps
    Rigs.register('curio_lamps', function (spec) {
      var lamps = spec.lamps_xz || [];
      return {
        radius: 160,
        draw: function (pen, t) {
          for (var i = 0; i < lamps.length; i++) {
            var fl = 0.8 + 0.2 * Math.sin(t * 9 + i * 1.7) * Math.sin(t * 3.3 + i);
            pen.r.pushRaw('sph', lamps[i][0], spec.p[1] + 11.6, lamps[i][1], 0, 0, 0, 3.2 * fl, 3.2 * fl, 3.2 * fl,
                          Rigs.rgb('#ffd890'), 0.12, 0, 2, 0, null);
          }
        }
      };
    });

    // ------------------------------------------------ the stable horse
    Rigs.register('curio_horse', function (spec, ctx) {
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, Math.PI, 1), c = '#7a5a3a';
          pen.part(f, 'box', [0, 4.0, 0], [2.6, 2.6, 6.0], c);
          for (var l = 0; l < 4; l++) pen.part(f, 'box', [l < 2 ? -0.8 : 0.8, 1.4, l % 2 ? 2.2 : -2.2], [0.6, 2.8, 0.6], '#5a3a2a');
          var nod = Math.sin(t * 0.8) * 0.3;
          var neck = child(f, [0, 5.0, 2.6], -0.4 + nod, Math.sin(t * 0.3) * 0.3, 0);
          pen.part(neck, 'box', [0, 1.0, 0.4], [1.0, 2.4, 1.2], c);
          pen.part(neck, 'box', [0, 2.0, 1.4], [0.9, 0.9, 2.2], c);
          pen.part(child(f, [0, 4.6, -3.0], 0.6 + Math.sin(t * 2) * 0.3, 0, Math.sin(t * 1.7) * 0.3), 'box', [0, -0.8, 0], [0.4, 2.0, 0.4], '#3a2a1a');
          var q = nearest(ctx, spec.p, 6, 6);
          if (q && Math.sin(t * 2) > 0.95) sound(ctx, 'pp_cu_whinny', spec.p, 0.5, 30);
        }
      };
    });

    // ------------------------------------------------ the automaton (easter egg)
    Rigs.register('curio_automaton', function (spec, ctx) {
      var moved = -99, moves = 0;
      return {
        radius: 40,
        update: function (dt, t) {
          var q = nearest(ctx, spec.p, 5, 4);
          if (q && t - moved > 4) { moved = t; moves++; sound(ctx, 'pp_cu_check', spec.p, 1, 30); }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, Math.PI / 2, 1);
          pen.part(f, 'box', [0, 1.4, 0], [5.0, 2.8, 3.0], '#3a2416');
          pen.part(f, 'box', [0, 2.85, 0.4], [2.8, 0.1, 2.0], '#e8e0c8', { dec: 'harlequin' });
          var reach = t - moved < 1.5 ? Math.sin((t - moved) / 1.5 * Math.PI) : 0;
          // (an automaton, not a person: its old wooden body)
          if (PP.blocky) PP.blocky(pen, child(f, [0, 2.8, -1.6], 0, 0, 0), { shirt: '#2a5a3a', legs: '#2a5a3a', skin: '#c8a888', sit: true,
            arms: [-1.0 - reach * 0.9, -0.8],
            hat: function (pen2, hd) { pen2.part(hd, 'cyl', [0, 1.4, 0], [1.6, 0.9, 1.6], '#c84a2a'); pen2.part(hd, 'box', [0, 0.5, 0.62], [0.9, 0.2, 0.06], '#1a1a1a'); } });
          for (var k = 0; k < 6; k++) {
            var px = -0.9 + (k % 3) * 0.9 + (k === moves % 6 ? reach * 0.4 : 0), pz = 0.0 + Math.floor(k / 3) * 1.2;
            pen.part(f, 'cyl', [px, 3.1, pz], [0.4, 0.5 + (k % 2) * 0.3, 0.4], k < 3 ? '#f4f0e8' : '#1a1a1a');
          }
        }
      };
    });

    // ------------------------------------------------ the raven (easter egg)
    Rigs.register('curio_raven', function (spec, ctx) {
      var last = -1;
      return {
        radius: 160,
        draw: function (pen, t) {
          var k = (t % 25) / 25, caw = k > 0.8 && k < 0.85;
          if (caw && last !== Math.floor(t / 25)) { last = Math.floor(t / 25); sound(ctx, 'pp_cu_croak', spec.p, 1, 120); }
          var f = frame(spec.p, Math.sin(t * 0.2) * 1.2, 1.2), c = '#141418';
          pen.part(f, 'sph', [0, 0.8, 0], [1.2, 1.2, 1.8], c);
          pen.part(f, 'sph', [0, 1.6, 0.8], [0.9, 0.9, 0.9], c);
          pen.part(f, 'cone', [0, 1.6, 1.5], [0.3, caw ? 0.9 : 0.7, 0.3], '#2a2a2a', { rx: Math.PI / 2 });
          pen.part(f, 'box', [0, 0.6, -1.1], [0.6, 0.15, 1.0], c);
          pen.part(f, 'box', [-0.25, 1.75, 1.15], [0.15, 0.15, 0.05], '#ffd23a', { m: 'neon' });
          pen.part(f, 'box', [0.25, 1.75, 1.15], [0.15, 0.15, 0.05], '#ffd23a', { m: 'neon' });
          if (caw) { pen.part(f, 'box', [-0.9, 1.0, 0], [1.2, 0.1, 0.8], c, { rz: 0.6 }); pen.part(f, 'box', [0.9, 1.0, 0], [1.2, 0.1, 0.8], c, { rz: -0.6 }); }
        }
      };
    });

    // ------------------------------------------------ the shop cat (easter egg)
    Rigs.register('curio_cat', function (spec, ctx) {
      var purr = -99;
      return {
        radius: 30,
        update: function (dt, t) {
          var q = nearest(ctx, spec.p, 4, 5);
          if (q && t - purr > 3) { purr = t; sound(ctx, 'pp_cu_purr', spec.p, 0.9, 20); }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var happy = t - purr < 3;
          var f = frame(spec.p, 0.4, 1), c = '#1a1a1e';
          var breathe = 1 + Math.sin(t * 1.4) * 0.04;
          pen.part(f, 'sph', [0, -0.6, 0], [1.6 * breathe, 1.0 * breathe, 2.4], c);
          var head = child(f, [0, -0.4, 1.2], happy ? -0.3 : 0.1, 0, 0);
          pen.part(head, 'sph', [0, 0.2, 0.2], [1.1, 0.9, 1.0], c);
          pen.part(head, 'cone', [-0.3, 0.7, 0.1], [0.3, 0.5, 0.3], c);
          pen.part(head, 'cone', [0.3, 0.7, 0.1], [0.3, 0.5, 0.3], c);
          if (happy) { pen.part(head, 'box', [-0.22, 0.3, 0.68], [0.2, 0.05, 0.05], '#6aff6a', { m: 'neon' }); pen.part(head, 'box', [0.22, 0.3, 0.68], [0.2, 0.05, 0.05], '#6aff6a', { m: 'neon' }); }
          pen.part(child(f, [0, -0.7, -1.1], 0, Math.sin(t * (happy ? 4 : 1)) * 0.5, 0), 'box', [0, 0, -0.8], [0.25, 0.25, 1.6], c);
        }
      };
    });

    // ------------------------------------------------ the ballerina (easter egg)
    Rigs.register('curio_ballerina', function (spec, ctx) {
      var open = 0, played = -99;
      return {
        radius: 30,
        update: function (dt, t) {
          var q = nearest(ctx, spec.p, 4, 5);
          open = approach(open, q ? 1 : 0, 1.2, dt);
          if (q && t - played > 6) { played = t; sound(ctx, 'pp_cu_box', spec.p, 0.8, 20); }
        },
        draw: function (pen, t) {
          if (!pen.near || open < 0.02) return;
          var f = frame([spec.p[0], spec.p[1] - 0.6 + open * 0.8, spec.p[2]], t * 2 * open, 0.5);
          pen.part(f, 'cone', [0, 0.6, 0], [1.4, 0.6, 1.4], '#f8d8e4');
          pen.part(f, 'box', [0, 1.4, 0], [0.4, 1.0, 0.3], '#f8d8e4');
          pen.part(f, 'sph', [0, 2.1, 0], [0.4, 0.4, 0.4], PORCELAIN);
          pen.part(f, 'box', [0, 1.8, 0], [1.6, 0.12, 0.12], PORCELAIN, { rz: Math.sin(t * 2) * 0.3 });
          pen.part(f, 'box', [0.1, 0.0, 0], [0.12, 0.8, 0.12], PORCELAIN);
        }
      };
    });

    // ------------------------------------------------ the attic ghost
    Rigs.register('curio_ghost', function (spec, ctx) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var k = (t % 45) / 45;
          if (k > 0.25 || !pen.near) return;
          var q = nearest(ctx, spec.p, 30, 8);
          var fade = Math.min(1, k / 0.04, (0.25 - k) / 0.04) * (q && q.d < 8 ? 0.2 : 1);
          var x = spec.p[0] + Math.sin(t * 0.3) * 20, z = spec.p[2] + Math.cos(t * 0.23) * 14;
          var f = frame([x, spec.p[1] + 0.6 + Math.sin(t * 2) * 0.3, z], t * 0.3, 1);
          pen.part(f, 'cone', [0, 2.6, 0], [3.0, 5.2, 3.0], '#dfe8ff', { m: 'neon', a: 0.25 * fade });
          pen.part(f, 'sph', [0, 5.6, 0], [1.6, 1.8, 1.6], '#dfe8ff', { m: 'neon', a: 0.3 * fade });
          pen.part(f, 'box', [-0.3, 5.8, 0.75], [0.2, 0.3, 0.05], '#1a1a2a', { a: 0.6 * fade });
          pen.part(f, 'box', [0.3, 5.8, 0.75], [0.2, 0.3, 0.05], '#1a1a2a', { a: 0.6 * fade });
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

    function clockFace(ctx, x, y, r, t, hand) {
      ctx.fillStyle = '#f4ecd0'; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill();
      ctx.strokeStyle = '#c8a048'; ctx.lineWidth = r * 0.08; ctx.stroke();
      ctx.fillStyle = '#2a2a2e';
      for (var k = 0; k < 12; k++) { var a = k * TAU / 12; ctx.fillRect(x + Math.sin(a) * r * 0.8 - 2, y - Math.cos(a) * r * 0.8 - 2, 4, 4); }
      ctx.strokeStyle = '#2a2a2e'; ctx.lineCap = 'round';
      ctx.lineWidth = r * 0.07; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.sin(hand * 0.08) * r * 0.5, y - Math.cos(hand * 0.08) * r * 0.5); ctx.stroke();
      ctx.lineWidth = r * 0.04; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.sin(hand) * r * 0.75, y - Math.cos(hand) * r * 0.75); ctx.stroke();
    }

    Intro.register('pp_curio', {
      name: NAME,
      tagline: 'Every clock in the shop is watching. When they strike, be somewhere else.',
      accent: ACCENT,
      cues: [[0.3, 'pp_ticktock', 0.8], [2.6, 'pp_cu_chime', 0.8], [4.2, 'pp_cuckoo', 1]],
      shakes: [[4.2, 3, 0.2]],
      tagY: 650, tagAt: 4.9,
      setup: function (r) {
        var d = { fog: [], windows: [] };
        for (var i = 0; i < 8; i++) d.fog.push({ x: between(r, 0, VW), y: between(r, 500, 860), w: between(r, 300, 600), v: between(r, 10, 30) });
        for (var w = 0; w < 14; w++) d.windows.push({ x: 40 + w * 110, lit: r() > 0.5 });
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#141824'); sky.addColorStop(1, '#4a4c58');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        ctx.fillStyle = '#e8e4d0'; ctx.beginPath(); ctx.arc(1300, 140, 50, 0, TAU); ctx.fill();
        additive(ctx, function () { dot(ctx, '#a8a8c0', 1300, 140, 160, 0.3); });
        // terraces either side, their windows lit
        ctx.fillStyle = '#2a2224'; ctx.fillRect(0, 260, 380, 640); ctx.fillRect(1220, 260, 380, 640);
        d.windows.forEach(function (w, i) {
          var x = i < 7 ? 30 + (i % 3) * 110 : 1250 + (i % 3) * 110, y = 300 + Math.floor((i % 7) / 3) * 140;
          ctx.fillStyle = w.lit ? '#ffd890' : '#1a1a24'; ctx.fillRect(x, y, 50, 80);
        });
        // the shop: brick, the green shopfront, bay windows glowing, the tower and its clock
        ctx.fillStyle = '#7a3a2a'; ctx.fillRect(400, 280, 800, 620);
        ctx.fillStyle = '#2a4a3a'; ctx.fillRect(400, 560, 800, 50);
        ctx.fillStyle = '#c8a048'; ctx.font = 'bold 34px Georgia, serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText('TOCK & SONS  CURIOSITIES', 800, 586);
        [[440, 620], [940, 620]].forEach(function (b) {
          ctx.fillStyle = '#ffd890'; ctx.fillRect(b[0], b[1], 220, 200);
          ctx.strokeStyle = '#e8e0c8'; ctx.lineWidth = 6; ctx.strokeRect(b[0], b[1], 220, 200);
          ctx.fillStyle = 'rgba(60,40,20,0.6)';
          for (var c = 0; c < 4; c++) ctx.fillRect(b[0] + 20 + c * 50, b[1] + 60 + (c % 2) * 30, 30, 120 - (c % 2) * 30);
        });
        ctx.fillStyle = '#3a2416'; ctx.fillRect(720, 640, 160, 260);
        ctx.fillStyle = '#7a3a2a'; ctx.fillRect(700, 60, 200, 240);
        ctx.fillStyle = '#2a4a3a'; ctx.beginPath(); ctx.moveTo(690, 60); ctx.lineTo(800, -40); ctx.lineTo(910, 60); ctx.fill();
        var spin = seg(t, 0, 4.2);
        clockFace(ctx, 800, 170, 80, t, -Math.PI * 0.2 + spin * TAU * 1.5);
        // the cuckoo: out of a little door at the stroke
        var ck = outBack(seg(t, 4.2, 4.6), 2);
        if (ck > 0) {
          ctx.fillStyle = '#3a2416'; ctx.fillRect(770, 230, 60, 40);
          ctx.fillStyle = '#f2c230'; ctx.beginPath(); ctx.ellipse(800, 250 + ck * 60, 26, 18, 0, 0, TAU); ctx.fill();
          ctx.fillStyle = '#f08a2a'; ctx.beginPath(); ctx.moveTo(822, 248 + ck * 60); ctx.lineTo(846, 252 + ck * 60); ctx.lineTo(822, 258 + ck * 60); ctx.fill();
        }
        // the cab, the lamps, the fog drifting
        ctx.fillStyle = '#1a1a1a'; ctx.fillRect(160, 760, 180, 100);
        ctx.fillStyle = '#4a3a2a'; ctx.fillRect(40, 780, 110, 50);
        [480, 1120].forEach(function (x) { ctx.fillStyle = '#2a2a2e'; ctx.fillRect(x, 520, 10, 380); additive(ctx, function () { dot(ctx, '#ffd890', x + 5, 515, 70, 0.5 + 0.1 * Math.sin(t * 8)); }); });
        d.fog.forEach(function (f) {
          var x = (f.x + t * f.v) % (VW + f.w) - f.w / 2;
          ctx.fillStyle = 'rgba(200,200,210,0.18)'; ctx.beginPath(); ctx.ellipse(x, f.y, f.w, 60, 0, 0, TAU); ctx.fill();
        });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase();
        var k = outBack(seg(t, 4.5, 5.2), 1.3);
        if (k <= 0) return;
        ctx.save(); ctx.translate(800, 420); ctx.scale(k, k);
        var size = fitSize(ctx, name, 'bold #px Georgia, serif', 84, 1000, 0.05);
        ctx.fillStyle = 'rgba(20,14,10,0.85)'; ctx.fillRect(-560, -size * 0.85, 1120, size * 1.7);
        ctx.strokeStyle = '#c8a048'; ctx.lineWidth = 5; ctx.strokeRect(-548, -size * 0.85 + 12, 1096, size * 1.7 - 24);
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
    Thumbs.registerWorld('pp_curio', {
      sky: { top: '#141824', horizon: '#4a4c58', sun: [0.3, 0.4, -0.8], clouds: 0.5, tint: '#c8c0a8' },
      camera: [[12, 9, 20], [-2, 4.5, -6], 52],
      build: function (parts, k) {
        k.box([0, -0.25, 0], [60, 0.5, 50], '#6a4a34');
        k.box([0, 12, -21], [60, 24, 1.2], '#3a5a4a');
        k.box([-29, 12, 0], [1.2, 24, 50], '#34503f');
        k.box([0, 24.2, 0], [60, 0.4, 50], '#3a2a1e');
        [-14, -8, -2].forEach(function (x, i) {
          k.attach(x, 0, -19, 0, [{ t: 'box', p: [0, 0.4, 0], s: [2.6, 0.8, 1.8], c: '#5a3a24' }, { t: 'box', p: [0, 3.9, 0], s: [2.0, 6.2, 1.4], c: '#5a3a24' },
                                  { t: 'box', p: [0, 8.2, 0], s: [2.6, 2.4, 1.8], c: '#5a3a24' }, { t: 'cyl', p: [0, 8.2, 0.95], s: [1.8, 0.1, 1.8], c: '#e8e0c8', r: [Math.PI / 2, 0, 0] },
                                  { t: 'box', p: [0, 3.0, 0.75], s: [0.1, 3.0, 0.06], c: '#c8a048', m: 'metal' }]);
        });
        k.attach(8, 12, -20.2, 0, [{ t: 'box', p: [0, 1.5, 0], s: [2.8, 3.0, 1.2], c: '#5a3a24' }, { t: 'box', p: [0, 3.3, 0], s: [3.4, 0.5, 1.4], c: '#3a2416' },
                                   { t: 'cyl', p: [0, 0.8, 0.62], s: [1.6, 0.06, 1.6], c: '#e8e0c8', r: [Math.PI / 2, 0, 0] },
                                   { t: 'sph', p: [0, 2.6, 1.4], s: [0.8, 0.7, 1.0], c: '#f2c230' }, { t: 'cone', p: [0, 2.7, 2.0], s: [0.3, 0.4, 0.3], c: '#f08a2a', r: [Math.PI / 2, 0, 0] }]);
        k.attach(4, 0, 2, 0.3, [{ t: 'box', p: [0, 0.15, 0], s: [2.2, 0.3, 1.2], c: '#5a3a24' }, { t: 'box', p: [0, 0.9, 0], s: [1.8, 1.2, 1.0], c: '#6a4a2a' },
                                { t: 'sph', p: [0, 1.6, 0], s: [1.8, 1.1, 1.0], c: '#6a4a2a' }, { t: 'cyl', p: [0, 0.9, 0.52], s: [1.2, 0.06, 1.2], c: '#e8e0c8', r: [Math.PI / 2, 0, 0] }].concat(eyes(1.65, 0.5, 0.3)));
        k.attach(-6, 0, 6, -0.4, [{ t: 'cyl', p: [0, 0.2, 0], s: [2.0, 0.5, 2.0], c: '#c8a048', m: 'metal' }, { t: 'sph', p: [0, 1.3, 0], s: [1.9, 2.0, 1.9], c: '#c88a3a', m: 'metal' },
                                  { t: 'cyl', p: [0, 1.4, 0.85], s: [0.9, 0.9, 0.2], c: '#2a3a4a', m: 'glass', r: [Math.PI / 2, 0, 0] }]);
      }
    });
  }
})(window);
