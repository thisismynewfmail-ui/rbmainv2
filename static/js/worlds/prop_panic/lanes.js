/* Lucky Strike Lanes (Prop Panic) -- the place's own client script: its
   moving scenery, its arrival scene and its world-page picture
   (app/game/maps/events/prop_panic/lanes.py builds the alley; cosmic
   bowling itself -- the blacklights, the glowing footprints -- is drawn by
   the world's plugin).

   Rigs (all drawn, none solid):
     lanes_bowlers      a pair of lanes' bowlers: the run-up, the ball down
                        the lane, the pins flying, the sweep, the reset
     lanes_scores       the overhead score monitors (STRIKE!)
     lanes_pinsetters   the machines behind the masking, turning and sweeping
     lanes_mirrorball   the mirror ball over the lanes, spots wheeling in
                        the dark when the lights go cosmic
     lanes_sign         the great sign: its starburst turning, its arrow's
                        bulbs chasing to the door
     lanes_diner        the cook at the grill, the waitress on roller skates
     lanes_jukebox      the diner's jukebox (stand in front of it...)
     lanes_lounge       the crooner, the bartender, a game of pool
     lanes_cars         tail-finned cars cruising the car park
     lanes_windmill     the crazy-golf windmill's sails
     lanes_golfers      golfers putting (and missing)
     lanes_tumbleweeds  tumbleweeds bowling across the tarmac
     lanes_ghost        old Lucky himself, bowling a perfect game on lane 10
     lanes_ufo          a saucer out over the desert, and a cow
     lanes_coyote       a coyote on the mesa, howling at the moon
     lanes_neon         neon breathing on the signs */
(function (global) {
  'use strict';
  var NAME = 'Lucky Strike Lanes', ACCENT = '#ff4ad8';
  var TAU = Math.PI * 2;
  var CREAM = '#f4ecd8', CORAL = '#f0705a', TURQ = '#2ac8c0', MUSTARD = '#f2c230', CHROME = '#d8dce2';
  var NEONS = ['#ff4ad8', '#4af0ff', '#7aff4a', '#ffd23a', '#ff8a3a'];

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('pp_ln_roll', function (vol) {
      this.noise({ filter: 'lowpass', freq: 220, dur: 1.6, gain: 0.07 * vol });
    });
    GA.register('pp_ln_strike', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1800, freqEnd: 600, dur: 0.5, gain: 0.2 * vol });
      for (var i = 0; i < 4; i++) {
        this.later(40 + i * 60, function () { this.tone({ type: 'triangle', freq: 600 + Math.random() * 500, dur: 0.08, gain: 0.05 * vol }); });
      }
    });
    GA.register('pp_ln_jukebox', function (vol) {
      var tune = [392, 494, 587, 494, 392, 330, 392, 0, 440, 523, 659, 523, 440, 392];
      for (var i = 0; i < tune.length; i++) {
        if (!tune[i]) continue;
        (function (f, k) { this.later(k * 170, function () { this.tone({ type: 'square', freq: f, dur: 0.15, gain: 0.035 * vol }); }); }).call(this, tune[i], i);
      }
    });
    GA.register('pp_ln_howl', function (vol) {
      this.tone({ type: 'sine', freq: 420, freqEnd: 880, dur: 0.8, gain: 0.05 * vol });
      this.later(800, function () { this.tone({ type: 'sine', freq: 880, freqEnd: 520, dur: 1.2, gain: 0.05 * vol }); });
    });
    GA.register('pp_ln_whoosh', function (vol) {
      this.noise({ filter: 'highpass', freq: 800, freqEnd: 3000, dur: 0.6, gain: 0.08 * vol });
    });
    GA.register('pp_ln_beam', function (vol) {
      this.tone({ type: 'sine', freq: 220, freqEnd: 660, dur: 1.4, gain: 0.04 * vol });
      this.tone({ type: 'sine', freq: 223, freqEnd: 668, dur: 1.4, gain: 0.04 * vol });
    });
  }

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, approach = Rigs.approach;
    var PP = global.PPRigs || {};

    function twistOn(ctx) {
      var s = ctx && ctx.twist ? ctx.twist() : null;
      return !!(s && s.phase === 'on');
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
      return best ? { p: best.pos, d: bd } : null;
    }
    function heard(ctx, p, far) {
      var v = ctx && ctx.viewer ? ctx.viewer() : null, e = v && v.eye;
      return !!(e && Math.hypot(e[0] - p[0], e[1] - p[1], e[2] - p[2]) < far);
    }
    function sound(ctx, name, p, vol, far) {
      if (ctx && ctx.sound && heard(ctx, p, far || 90)) ctx.sound(name, p, vol || 1);
    }
    /* Somebody in a scene: one of the map's mannequins (PPRigs.person,
       static/js/game/mannequin.js), in the hat and kit of what they do. */
    function person(pen, f, o) { return PP.person ? PP.person(pen, f, o) : null; }
    function MQ() { return global.Mannequin; }
    function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
    function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
    // each lane's bowler: a cap, a visor, a sweatband...
    var BOWLERS = [{ hat: 'cap', hatColour: '#d8302a' }, { hat: 'visor', hatColour: '#2ac8c0' }, { hat: 'headband', hatColour: '#f2c230' },
                   { hat: 'cap', hatColour: '#f07aa8', backwards: true }, { hat: 'bucket', hatColour: '#5a8ad8' }, { kit: ['sunnies'] }];
    function pins(pen, x, y, z, fall, t, glow) {
      var rack = [[0, 0], [-0.9, -1.3], [0.9, -1.3], [-1.8, -2.6], [0, -2.6], [1.8, -2.6], [-2.7, -3.9], [-0.9, -3.9], [0.9, -3.9], [2.7, -3.9]];
      for (var i = 0; i < rack.length; i++) {
        var a = hash(i * 7.1) * TAU, d = fall * (1.5 + hash(i) * 3), up = Math.sin(Math.min(1, fall) * Math.PI) * (1 + hash(i + 3) * 2);
        var f = frame([x + rack[i][0] + Math.cos(a) * d, y + up, z + rack[i][1] + Math.sin(a) * d], a, 1);
        var g = fall > 0 ? child(f, [0, 0.4, 0], Math.min(1.5, fall * 3) * (hash(i + 9) > 0.5 ? 1 : -1), 0, fall * 2) : f;
        pen.part(g, 'sph', [0, 0.9, 0], [1.0, 1.4, 1.0], glow ? '#e8ffff' : '#f6f4ee', glow ? { m: 'neon' } : null);
        pen.part(g, 'cyl', [0, 1.85, 0], [0.5, 0.25, 0.5], '#d8302a');
        pen.part(g, 'sph', [0, 2.5, 0], [0.7, 1.0, 0.7], glow ? '#e8ffff' : '#f6f4ee', glow ? { m: 'neon' } : null);
      }
    }

    // ------------------------------------------------ the bowlers
    var PROP_LANES = { 0: 1, 3: 1, 6: 1, 9: 1 };
    /* One frame of a bowler's turn (``k`` seconds into the 13): the
       four-step approach from the ball return with the ball swung back and
       through, the slide and the release at the foul line (2.4 s), the
       follow-through, watching it go down, a cheer at the strike, then the
       walk back to the ball return for the next one. */
    function bowler(pen, x, y, z0, k, t, lane, colour, cosmic, s) {
      var M = MQ();
      if (!M) return;
      // each pair's ball return is between its two lanes: both bowlers stand
      // on its side of their lane
      var back = s ? 1 : -1, bx = x - back * 1.4;
      var ret = [x - back * 3.6, y, z0 + 4.0], z, yaw = Math.PI, o;
      var look = BOWLERS[lane % BOWLERS.length], ball = null;
      if (k < 2.4) {
        z = 5 - k * 2.2;
        o = PP.stride(k * 2.2, 0.45);
        var sw = k < 0.6 ? 0 : (k < 1.4 ? smooth((k - 0.6) / 0.8) * 1.05 : 1.05 - smooth((k - 1.4) / 1.0) * 1.75);
        if (k < 0.6) { o.aimR = PP.handAt(-1, -0.3, 1.45); o.aimL = PP.handAt(1, 0.1, 1.5); }
        else { o.ra = sw; o.rx = 0.08; o.la = -0.5 * smooth((k - 1.0) / 1.0); o.lx = 0.5 * smooth((k - 1.0) / 1.0); }
        var slide = smooth((k - 1.7) / 0.7);
        if (slide > 0) {
          o.ll = -0.55 * slide; o.lk = 0.9 * slide; o.rl = 0.7 * slide; o.rk = 0;
          o.bob = (o.bob || 0) * (1 - slide) - 0.32 * slide; o.lean = 0.05 + 0.38 * slide; o.nod = -0.2 * slide;
        }
        ball = true;
      } else if (k < 8.2) {
        z = -0.3;
        var rec = smooth((k - 2.6) / 1.0);
        o = M.merge(M.idle(t, lane), { ll: -0.55 * (1 - rec), lk: 0.9 * (1 - rec), rl: 0.7 * (1 - rec), bob: -0.32 * (1 - rec),
                                       lean: 0.43 * (1 - rec), ra: -1.9 + rec * 1.7, rx: 0.1, la: -0.5 * (1 - rec), lx: 0.5 * (1 - rec) });
        if (k > 5.8 && k < 7.6) o = M.merge(o, k < 6.6 ? M.cheer(t, lane) : { ra: -2.4 + Math.sin(t * 9) * 0.3, rx: 0.2, bob: 0 });
        else o.nod = -0.08;
      } else if (k < 11.6) {
        // back to the return, turning round on the way
        var u = clamp((k - 8.6) / 3.0, 0, 1);
        z = -0.3 + u * 5.3;
        yaw = k < 8.6 ? Math.PI - smooth((k - 8.2) / 0.4) * Math.PI : 0;
        o = k < 8.6 ? M.merge(M.idle(t, lane), M.walk((k - 8.2) * 9, 0.16)) : PP.stride(u * 5.3, 0.42);
      } else {
        // the next ball off the return, and round to face the lane again
        z = 5;
        var face = Math.atan2(ret[0] - bx, ret[2] - (z0 + z));
        var tk = k - 11.6;
        yaw = tk < 0.4 ? face * smooth(tk / 0.4) : (tk < 1.0 ? face : face + (Math.PI - face) * smooth((tk - 1.0) / 0.4));
        o = M.merge(M.idle(t, lane), (tk < 0.4 || tk > 1.0) ? M.walk(tk * 9, 0.16) : null);
        if (tk > 0.3 && tk < 1.0) { o.aimR = PP.handAt(-1, -0.5, 0.6); o.lean = 0.25; o.nod = 0.3; }
        ball = tk > 0.7;
        if (ball && tk >= 1.0) { o.aimR = PP.handAt(-1, -0.3, 1.45); o.aimL = PP.handAt(1, 0.1, 1.5); }
      }
      o = M.merge(o, look, { t: t, wear: ['wristbands'] });
      if (ball) { o.hold = 'bowlingball'; o.holdColour = colour; o.glow = cosmic; }
      person(pen, frame([bx, y, z0 + z], yaw, 1), o);
    }
    Rigs.register('lanes_bowlers', function (spec, ctx) {
      var CYC = 13, said = [-1, -1];
      return {
        radius: 70,
        draw: function (pen, t) {
          // (``top`` and the run-up are along the lanes from the rig's own
          // place: the area's z, not the world's)
          var cosmic = twistOn(ctx), z0 = spec.p[2], top = z0 + (spec.top || -52);
          for (var s = 0; s < 2; s++) {
            var lane = spec.pair * 2 + s, x = spec.p[0] + (s ? 5 : -5), y = spec.p[1];
            var k = ((t + lane * 3.7) % CYC + CYC) % CYC;
            // the run-up and release (0-2.4), the ball (2.4-5.6), the pins (5.6-8), the sweep and reset
            var bz, by = y + 0.8, fall = 0;
            bowler(pen, x, y, z0, k, t, lane, NEONS[lane % 5], cosmic, s);
            if (k >= 2.4 && k < 5.6) {
              var u = (k - 2.4) / 3.2;
              bz = z0 - 1 + (top - z0 + 2 + 1) * u;
              pen.part(frame([x + Math.sin(u * 3) * 1.4, by, bz], 0, 1), 'sph', [0, 0, 0], [1.6, 1.6, 1.6],
                       NEONS[lane % 5], cosmic ? { m: 'neon' } : { m: 'metal' });
              if (u < 0.05 && said[s] !== Math.floor(t / CYC)) { said[s] = Math.floor(t / CYC); sound(ctx, 'pp_ln_roll', [x, y, z0 - 20], 0.6, 70); }
            }
            if (k >= 5.6 && k < 8) fall = (k - 5.6) / 0.8;
            if (k >= 5.6 && k < 5.75) sound(ctx, 'pp_ln_strike', [x, y, top], 0.8, 90);
            if (PROP_LANES[lane]) continue;
            if (k < 8 || k > 10.4) pins(pen, x, y, top - 0.4, Math.min(fall, 1.2), t, cosmic);
            if (k >= 8 && k < 10.4) {
              var sw = (k - 8) / 2.4;
              pen.part(frame([x, y + 4 - Math.sin(sw * Math.PI) * 3.2, top - 2 - sw * 2], 0, 1), 'box', [0, 0, 0], [7.4, 0.5, 0.3], CHROME, { m: 'metal' });
            }
          }
        }
      };
    });

    // ------------------------------------------------ the score monitors
    Rigs.register('lanes_scores', function (spec, ctx) {
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var s = 0; s < 2; s++) {
            var lane = spec.pair * 2 + s, f = frame([spec.p[0] + (s ? 4 : -4), spec.p[1], spec.p[2] - 0.35], Math.PI, 1);
            var k = ((t + lane * 3.7) % 13 + 13) % 13, strike = k > 5.8 && k < 8.5;
            pen.part(f, 'box', [0, 0, 0], [7.2, 1.0, 0.06], '#0a0a1a');
            if (strike && Math.sin(t * 14) > -0.3) {
              pen.part(f, 'box', [0, 0, 0.05], [6.6, 0.8, 0.04], '#14141c', { dec: 't~STRIKE!~#14141c~' + NEONS[lane % 5] + '~6.00' });
            } else {
              for (var c = 0; c < 10; c++) {
                var mark = (c * 7 + lane * 3 + Math.floor(t / 13)) % 4;
                pen.part(f, 'box', [-3.2 + c * 0.71, 0.1, 0.05], [0.5, mark ? 0.25 : 0.5, 0.04], mark ? '#f4f0e0' : NEONS[(c + lane) % 5], { m: 'neon' });
              }
            }
          }
        }
      };
    });

    // ------------------------------------------------ behind the masking
    Rigs.register('lanes_pinsetters', function (spec) {
      var xs = spec.dxs || [];
      return {
        radius: 80,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < xs.length; i++) {
            var f = frame([spec.p[0] + xs[i], spec.p[1] + 8.6, spec.p[2] + 1], t * 0.6 + i, 1);
            for (var k = 0; k < 10; k++) {
              var a = k * TAU / 10;
              pen.part(f, 'box', [Math.cos(a) * 1.9, 0, Math.sin(a) * 1.9], [0.4, 0.5, 0.4], '#f6f4ee');
            }
            if (Math.sin(t * 2 + i) > 0.6) pen.part(frame([spec.p[0] + xs[i] + 3.4, spec.p[1] + 10, spec.p[2] + 5.2], 0, 1), 'sph', [0, 0, 0], [0.5, 0.5, 0.5], '#ff4a3a', { m: 'neon' });
          }
        }
      };
    });

    // ------------------------------------------------ the mirror ball
    Rigs.register('lanes_mirrorball', function (spec, ctx) {
      var glow = 0;
      return {
        radius: 120,
        update: function (dt) { glow = approach(glow, twistOn(ctx) ? 1 : 0, 1.5, dt); },
        draw: function (pen, t) {
          var y = spec.p[1] - 5, f = frame([spec.p[0], y, spec.p[2]], t * 0.6, 1);
          pen.part(frame([spec.p[0], spec.p[1] - 2.2, spec.p[2]], 0, 1), 'cyl', [0, 0, 0], [0.2, 4.4, 0.2], CHROME, { m: 'metal' });
          for (var r = 0; r < 4; r++) {
            for (var c = 0; c < 8; c++) {
              var a = c * TAU / 8 + r * 0.4, lat = (r - 1.5) * 0.45, rr = Math.cos(lat) * 1.9;
              pen.part(f, 'box', [Math.cos(a) * rr, Math.sin(lat) * 1.9, Math.sin(a) * rr], [0.6, 0.6, 0.6],
                       (r + c) % 3 ? '#e8ecf4' : '#a8b8e8', { m: 'metal', ry: -a });
            }
          }
          if (glow < 0.05) return;
          for (var s = 0; s < 18; s++) {
            var ang = t * 0.5 + s * 0.35, rad = 10 + (s % 5) * 9;
            var px = spec.p[0] + Math.cos(ang) * rad, pz = spec.p[2] + Math.sin(ang) * rad * 1.4;
            pen.r.pushRaw('box', px, 1.3, pz, 0, ang, 0, 1.4, 0.05, 1.4, Rigs.rgb(NEONS[s % 5]), 0.7 * glow, 0, 2, 0, null);
          }
        }
      };
    });

    // ------------------------------------------------ the great sign
    Rigs.register('lanes_sign', function (spec) {
      return {
        radius: 80,
        draw: function (pen, t) {
          var f = frame(spec.p, t * 0.4, 1);
          pen.part(f, 'sph', [0, 0, 0], [2.4, 2.4, 2.4], '#ffd23a', { m: 'neon' });
          for (var k = 0; k < 12; k++) {
            var a = k * TAU / 12, len = k % 2 ? 4 : 7;
            var spoke = child(f, [0, 0, 0], 0, 0, a);
            pen.part(spoke, 'box', [0, len / 2 + 1, 0], [0.25, len, 0.25], CHROME, { m: 'metal' });
            pen.part(spoke, 'sph', [0, len + 1.2, 0], [0.9, 0.9, 0.9], NEONS[k % 5], { m: 'neon' });
          }
          var ap = spec.arrow_p;
          if (ap) {
            var lead = Math.floor(t * 8) % 12;
            for (var b = 0; b < 12; b++) {
              var on = (b - lead + 12) % 12 < 3;
              pen.part(frame([ap[0] - 9 + b * 1.6, ap[1] + 1.2, ap[2]], 0, 1), 'sph', [0, 0, 0], [0.7, 0.7, 0.3],
                       on ? '#fff4c0' : '#8a6a30', on ? { m: 'neon' } : null);
            }
          }
        }
      };
    });

    // ------------------------------------------------ the diner
    Rigs.register('lanes_diner', function (spec, ctx) {
      var path = spec.skate_path || [];
      function along(pts, s) {
        var total = 0, i, legs = [];
        for (i = 0; i < pts.length - 1; i++) { var L = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][2] - pts[i][2]); legs.push(L); total += L; }
        var k = ((s % total) + total) % total;
        for (i = 0; i < legs.length; i++) {
          if (k <= legs[i]) {
            var u = k / legs[i], a = pts[i], b = pts[i + 1];
            return { p: [a[0] + (b[0] - a[0]) * u, a[1], a[2] + (b[2] - a[2]) * u], yaw: Math.atan2(b[0] - a[0], b[2] - a[2]) };
          }
          k -= legs[i];
        }
        return { p: pts[0], yaw: 0 };
      }
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          var M = MQ();
          if (!M) return;
          // the cook at the grill (it is in front of him), flipping burgers
          // high off the spatula
          var cp = spec.cook_p, flip = (t % 3) / 3;
          var cf = child(frame(cp, Math.PI, 1), [0, 0, 1.0], 0, 0, 0);
          var air = flip < 0.45 ? Math.sin(flip / 0.45 * Math.PI) * 2.2 : 0;
          var co = M.merge(M.idle(t, 2), { t: t, hat: 'paper', kit: ['apron'], hold: 'spatula', nod: 0.25 - air * 0.1 });
          co.aimR = PP.handAt(-1, -0.55, 1.35 + (flip < 0.12 ? 0.4 : 0));
          co.aimL = PP.handAt(1, 0.85, 1.2);
          var fr = person(pen, cf, co);
          if (fr) pen.part(child(fr.hand.r, [0, 0.12 + air, 1.3], flip < 0.45 ? flip / 0.45 * TAU : 0, 0, 0), 'cyl', [0, 0, 0], [0.9, 0.25, 0.9], '#5a3a24');
          if (path.length) {
            // the waitress on roller skates round the floor, a milkshake up
            // on her tray; gliding, a push now and then
            var at = along(path, t * 5.5);
            var g = frame(at.p, at.yaw, 1);
            var push = Math.sin(t * 3);
            var wo = { t: t, hat: 'waitress', kit: [{ k: 'apron', c: '#f8c8d8' }], lean: 0.14, sway: push * 0.06, twist: -push * 0.08,
                       ll: Math.max(0, push) * 0.35, rl: Math.max(0, -push) * 0.35, spread: 0.08,
                       aimR: [-1.2, 3.7, 0.6], hold: function (pn, h) {
                         pn.part(h, 'cyl', [0, 0.12, 0.2], [1.6, 0.12, 1.6], CHROME, { m: 'metal' });
                         pn.part(h, 'cyl', [0, 0.75, 0.2], [0.5, 1.2, 0.5], '#f8c8d8');
                       }, la: 0.3, lx: 0.4 };
            person(pen, g, wo);
            // the skates under her feet
            [[0.52, wo.ll], [-0.52, wo.rl]].forEach(function (L) {
              var sk = child(g, [L[0], 2.0, 0], L[1], 0, 0);
              pen.part(sk, 'box', [0, -1.96, 0.1], [0.62, 0.3, 1.4], '#f07aa8');
              pen.part(sk, 'cyl', [0, -2.12, 0.55], [0.3, 0.2, 0.3], '#f4f4f4', { rz: Math.PI / 2 });
              pen.part(sk, 'cyl', [0, -2.12, -0.35], [0.3, 0.2, 0.3], '#f4f4f4', { rz: Math.PI / 2 });
            });
          }
        }
      };
    });

    // ------------------------------------------------ the jukebox (easter egg)
    Rigs.register('lanes_jukebox', function (spec, ctx) {
      var playing = -99;
      return {
        radius: 40,
        update: function (dt, t) {
          var q = nearest(ctx, spec.p, 5, 4);
          if (q && t - playing > 8) { playing = t; sound(ctx, 'pp_ln_jukebox', spec.p, 1, 40); }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var on = t - playing < 8;
          var f = frame([spec.p[0] + 1.05, spec.p[1], spec.p[2]], Math.PI / 2, 1);
          for (var k = 0; k < 6; k++) {
            var u = ((t * (on ? 0.9 : 0.3) + k / 6) % 1);
            pen.part(f, 'sph', [-1.3, 0.6 + u * 3.2, 0.05], [0.3, 0.3, 0.3], NEONS[k % 5], { m: 'neon', a: 0.9 });
            pen.part(f, 'sph', [1.3, 0.6 + (1 - u) * 3.2, 0.05], [0.3, 0.3, 0.3], NEONS[(k + 2) % 5], { m: 'neon', a: 0.9 });
          }
          if (!on) return;
          for (var n = 0; n < 4; n++) {
            var v = ((t * 0.5 + n / 4) % 1);
            var nf = frame([spec.p[0] + 2 + v * 2, spec.p[1] + 5 + v * 4, spec.p[2] + Math.sin(t * 2 + n) * 1.5], 0, 1);
            pen.part(nf, 'sph', [0, 0, 0], [0.5, 0.4, 0.2], NEONS[n % 5], { m: 'neon', a: 1 - v });
            pen.part(nf, 'box', [0.22, 0.5, 0], [0.08, 1.0, 0.08], NEONS[n % 5], { m: 'neon', a: 1 - v });
          }
        }
      };
    });

    // ------------------------------------------------ the Atomic Lounge
    Rigs.register('lanes_lounge', function (spec, ctx) {
      return {
        radius: 70,
        draw: function (pen, t) {
          if (!pen.near) return;
          var M = MQ();
          if (!M) return;
          // the crooner on the stage at the microphone on its stand, one hand
          // on it, the other out to the room, swaying
          var cp = spec.crooner_p, sway = Math.sin(t * 1.4) * 0.15;
          var cf = frame(cp, Math.PI + sway, 1);
          var co = M.merge(M.idle(t, 1), { t: t, wear: ['bowtie'], sway: sway * 0.5, nod: Math.sin(t * 1.4) * 0.08 - 0.05,
                                          tilt: Math.sin(t * 0.7) * 0.12 });
          co.aimR = PP.reach(cf, co, [cp[0], cp[1] + 4.75, cp[2] - 1.5]);
          var reachOut = Math.max(0, Math.sin(t * 0.6));
          co.la = -0.5 - reachOut * 1.2; co.lx = 0.25 + reachOut * 0.5;
          person(pen, cf, co);
          // the bartender behind the bar, shaking a cocktail up by his shoulder
          var bp = spec.bar_p, bf = child(frame(bp, Math.PI, 1), [0, 0, 0.9], 0, 0, 0);
          var sh = Math.sin(t * 12) * 0.22;
          person(pen, bf, M.merge(M.idle(t, 4), { t: t, wear: ['bowtie', { k: 'waistapron', c: '#2a2a30' }], hold: 'shaker',
                                                  aimR: [-0.95, 2.75 + sh, 0.85], aimL: [-0.35, 3.0 + sh, 0.95] }));
          // and a game of pool on the near table: the player at its end,
          // bent over the cue, the cue ball off up the cloth into the rack
          var pp = spec.pool_p, shot = (t % 7) / 7;
          var poke = shot > 0.6 && shot < 0.7 ? 1 : 0;
          var stroke = shot < 0.6 ? Math.sin(t * 3) * 0.3 : poke * 0.5;
          var ptop = pp[1] + 3.0, pf = frame([pp[0] + 6.0, pp[1], pp[2]], -Math.PI / 2, 1);
          var po = M.merge({ t: t, hat: 'cap', hatColour: '#f2c230', backwards: true, lean: 0.62, nod: -0.45, rl: 0.25, ll: -0.1 });
          var tip = [pp[0] + 3.4 - stroke, ptop + 0.35, pp[2]], butt = [pp[0] + 6.7 - stroke, ptop + 0.95, pp[2]];
          po.aimL = PP.reach(pf, po, [pp[0] + 4.3, ptop + 0.4, pp[2]]);
          po.aimR = PP.reach(pf, po, [butt[0] - 0.3, butt[1] - 0.05, pp[2] + 0.3]);
          person(pen, pf, po);
          pen.rod(butt, tip, 0.12, '#c8a060');
          var bx = shot > 0.65 ? Math.min(1, (shot - 0.65) * 4) : 0;
          pen.part(frame([pp[0] + 3.0 - bx * 4.4, ptop + 0.23, pp[2]], 0, 1), 'sph', [0, 0, 0], [0.45, 0.45, 0.45], '#f4f4f4');
          for (var n = 0; n < 3; n++) {
            var v = ((t * 0.35 + n / 3) % 1);
            pen.part(frame([cp[0] - 1.5 - v * 2, cp[1] + 6 + v * 3, cp[2] - v], 0, 1), 'sph', [0, 0, 0], [0.5, 0.4, 0.2], NEONS[n], { m: 'neon', a: 1 - v });
          }
        }
      };
    });

    // ------------------------------------------------ cruising cars
    Rigs.register('lanes_cars', function (spec) {
      var pts = spec.route_path || [], delay = spec.delay || 0, colour = spec.colour || CORAL;
      return {
        radius: 140,
        draw: function (pen, t) {
          if (pts.length < 2) return;
          var total = 0, legs = [];
          for (var i = 0; i < pts.length - 1; i++) { var L = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][2] - pts[i][2]); legs.push(L); total += L; }
          var s = (((t + delay) * 9) % (total * 2) + total * 2) % (total * 2), back = s > total;
          if (back) s = total * 2 - s;
          var k = s, a = pts[0], b = pts[1], u = 0;
          for (var j = 0; j < legs.length; j++) {
            if (k <= legs[j] || j === legs.length - 1) { a = pts[j]; b = pts[j + 1]; u = Math.min(1, k / legs[j]); break; }
            k -= legs[j];
          }
          var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + (back ? Math.PI : 0);
          var f = frame([a[0] + (b[0] - a[0]) * u, 0, a[2] + (b[2] - a[2]) * u], yaw, 1);
          pen.part(f, 'box', [0, 1.5, 0], [5.2, 1.8, 12], colour);
          pen.part(f, 'box', [0, 3.2, -0.6], [4.6, 1.6, 6], colour);
          pen.part(f, 'box', [0, 3.3, -0.6], [4.7, 1.2, 5.6], '#9ad0f0', { m: 'glass', a: 0.6 });
          pen.part(f, 'box', [-2.0, 3.1, -5.4], [0.6, 1.4, 1.8], colour);
          pen.part(f, 'box', [2.0, 3.1, -5.4], [0.6, 1.4, 1.8], colour);
          pen.part(f, 'box', [-1.8, 1.7, 6.05], [0.8, 0.5, 0.1], '#fff4c0', { m: 'neon' });
          pen.part(f, 'box', [1.8, 1.7, 6.05], [0.8, 0.5, 0.1], '#fff4c0', { m: 'neon' });
          pen.part(f, 'cone', [0, 1.7, 14], [6, 16, 2.4], '#fff4c0', { m: 'neon', a: 0.08, rx: -Math.PI / 2 });
          for (var w = 0; w < 4; w++) pen.part(f, 'cyl', [w < 2 ? -2.6 : 2.6, 0.7, w % 2 ? 3.6 : -3.6], [1.4, 0.5, 1.4], '#1a1a1a', { rz: Math.PI / 2 });
        }
      };
    });

    // ------------------------------------------------ the windmill
    Rigs.register('lanes_windmill', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'cyl', [0, 0, 0.2], [1.2, 1.2, 0.6], '#3a2a1a', { rx: Math.PI / 2 });
          var hub = child(f, [0, 0, 0.6], 0, 0, t * 0.9);
          for (var k = 0; k < 4; k++) {
            var arm = child(hub, [0, 0, 0], 0, 0, k * Math.PI / 2);
            pen.part(arm, 'box', [0, 4.2, 0], [0.4, 8, 0.2], '#5a3a24');
            pen.part(arm, 'box', [0.9, 4.6, 0.05], [1.6, 6.4, 0.1], k % 2 ? CREAM : CORAL);
          }
        }
      };
    });

    // ------------------------------------------------ golfers
    Rigs.register('lanes_golfers', function (spec, ctx) {
      return {
        radius: 50,
        draw: function (pen, t) {
          if (!pen.near) return;
          var M = MQ();
          var hp = spec.hole_p, k = (t % 8) / 8, yaw = Math.atan2(hp[0] - spec.p[0], hp[2] - spec.p[2]);
          // stood side-on to the putt, the ball (at spec.p) in front of his
          // feet and the hole to his left; the putter back and through, his
          // head turning to follow the ball
          var face = yaw - Math.PI / 2;
          var gp = [spec.p[0] - Math.sin(face) * 1.5, spec.p[1], spec.p[2] - Math.cos(face) * 1.5];
          var f = frame(gp, face, 1);
          var sw = k < 0.3 ? -Math.sin(k / 0.3 * Math.PI) * 0.45 + (k > 0.15 ? Math.sin((k - 0.15) / 0.15 * Math.PI) * 0.7 : 0) : 0.25;
          if (M) {
            var o = { t: t, hat: Math.floor(spec.p[0]) & 1 ? 'visor' : 'cap', hatColour: Math.floor(spec.p[0]) & 1 ? '#f4f4f4' : '#2ac8c0',
                      kit: ['sunnies'], lean: 0.3, nod: 0.35, spread: 0.12 };
            if (k > 0.32) { o.turn = 0.9; o.nod = 0.15; }
            o.aimL = PP.handAt(1, 0.12 + sw * 0.9, 0.85); o.aimR = PP.handAt(-1, -0.12 + sw * 0.9, 0.7);
            o.hold = function (pn, h) {
              var g = child(h, [0, 0, 0], 0.38, 0, -sw * 0.4);
              pn.part(g, 'box', [0, -1.3, 0.1], [0.08, 2.6, 0.08], '#c8ccd2', { m: 'metal' });
              pn.part(g, 'box', [0.15, -2.6, 0.1], [0.5, 0.16, 0.22], '#3a3a40', { m: 'metal' });
            };
            person(pen, f, o);
          }
          var u = k < 0.3 ? 0 : Math.min(1, (k - 0.3) / 0.5), miss = Math.floor(t / 8) % 3 === 0;
          var bx = spec.p[0] + (hp[0] - spec.p[0]) * u + (miss ? Math.sin(u * 3) * 1.4 : 0);
          var bz = spec.p[2] + (hp[2] - spec.p[2]) * u;
          if (!(u >= 1 && !miss)) pen.part(frame([bx, spec.p[1] + 0.3, bz], 0, 1), 'sph', [0, 0, 0], [0.45, 0.45, 0.45], NEONS[3], { m: 'neon' });
          pen.part(frame([hp[0], hp[1] + 0.03, hp[2]], 0, 1), 'cyl', [0, 0, 0], [1.0, 0.06, 1.0], '#1a1a1a');
          pen.part(frame([hp[0], hp[1], hp[2]], 0, 1), 'cyl', [0, 2, 0], [0.12, 4, 0.12], '#f4f4f4');
          pen.part(frame([hp[0], hp[1], hp[2]], Math.sin(t * 2) * 0.3, 1), 'box', [0.6, 3.5, 0], [1.2, 0.8, 0.05], '#d8302a');
        }
      };
    });

    // ------------------------------------------------ tumbleweeds
    Rigs.register('lanes_tumbleweeds', function (spec) {
      var R = spec.area_rect, n = spec.n || 2;
      return {
        radius: 200,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var span = R[1] - R[0], cyc = span / 7, k = ((t + i * 23) % cyc) / cyc;
            var x = R[0] + span * k, z = R[2] + (R[3] - R[2]) * hash(i * 3.3 + Math.floor((t + i * 23) / cyc));
            var hop = Math.abs(Math.sin(t * 3 + i)) * 1.6;
            var f = frame([x, 1.6 + hop, z], 0, 1), g = child(f, [0, 0, 0], 0, 0, -t * 4);
            for (var b = 0; b < 5; b++) pen.part(child(g, [0, 0, 0], b * 0.7, b * 1.1, 0), 'torus', [0, 0, 0], [3.2, 0.4, 3.2], '#a8885a');
          }
        }
      };
    });

    // ------------------------------------------------ old Lucky (easter egg)
    Rigs.register('lanes_ghost', function (spec, ctx) {
      var gone = -99, said = -1;
      return {
        radius: 70,
        update: function (dt, t) {
          var visible = (t % 60) < 12 && t - gone > 30;
          var q = nearest(ctx, spec.p, 6, 6);
          if (visible && q) { gone = t; sound(ctx, 'pp_ln_whoosh', spec.p, 1, 40); }
        },
        draw: function (pen, t) {
          var k = t % 60;
          if (k >= 12 || t - gone < 30) return;
          var fade = Math.min(1, k / 1.5, (12 - k) / 1.5) * 0.55;
          var stepZ = spec.p[2] + 1 + (k < 3 ? 5 - k * 1.8 : -0.4);
          var f = frame([spec.p[0] + 1.4, spec.p[1] + 0.2, stepZ], Math.PI, 1);
          var tip = k > 9 ? 1 : 0;
          // (a ghost, not a person: the old blocky body, pale)
          if (PP.blocky) PP.blocky(pen, f, { shirt: '#bfe8ff', legs: '#bfe8ff', skin: '#e8f8ff', walk: k < 3 ? k * 9 : 0,
            arms: [tip ? -2.4 : 0.2, k < 3 ? Math.sin(k / 3 * Math.PI * 1.5) * 1.6 : -0.4],
            hat: function (pen2, hd) { pen2.part(hd, 'cyl', [0, 1.4 + tip * 0.4, 0], [1.6, 0.8, 1.6], '#bfe8ff', { a: fade }); } });
          if (k >= 3 && k < 6.5) {
            var u = (k - 3) / 3.5;
            pen.part(frame([spec.p[0], spec.p[1] + 0.8, spec.p[2] + 1 - 1 - 50 * u], 0, 1), 'sph', [0, 0, 0], [1.6, 1.6, 1.6], '#bfe8ff', { m: 'neon', a: 0.7 });
            if (u > 0.97 && said !== Math.floor(t / 60)) { said = Math.floor(t / 60); sound(ctx, 'pp_ln_strike', [spec.p[0], 1, spec.p[2] - 50], 1, 120); }
          }
        }
      };
    });

    // ------------------------------------------------ a saucer and a cow (easter egg)
    Rigs.register('lanes_ufo', function (spec, ctx) {
      var said = -1;
      return {
        radius: 600,
        draw: function (pen, t) {
          var k = (t % 48) / 48, a = t * 0.08;
          var beam = k > 0.4 && k < 0.75, low = beam ? 1 : 0;
          var p = [spec.p[0] + Math.cos(a) * 40, spec.p[1] - low * 30, spec.p[2] + Math.sin(a) * 40];
          var f = frame(p, t * 1.2, 1);
          pen.part(f, 'cyl', [0, 0, 0], [22, 2.4, 22], '#c8ccd4', { m: 'metal' });
          pen.part(f, 'sph', [0, 2.2, 0], [9, 6, 9], '#9ae8ff', { m: 'glass', a: 0.7 });
          for (var i = 0; i < 8; i++) {
            var b = i * TAU / 8;
            pen.part(f, 'sph', [Math.cos(b) * 10, -0.4, Math.sin(b) * 10], [1.4, 1.0, 1.4], NEONS[(i + Math.floor(t * 4)) % 5], { m: 'neon' });
          }
          var cow = [spec.p[0] + 20, 0, spec.p[2] + 10], lift = 0;
          if (beam) {
            var u = (k - 0.4) / 0.35;
            pen.part(frame([p[0], p[1] / 2, p[2]], 0, 1), 'cone', [0, 0, 0], [26, p[1], 26], '#bfffd8', { m: 'neon', a: 0.18 });
            lift = u < 0.5 ? u * 2 : 2 - u * 2;
            cow = [p[0], lift * (p[1] - 6), p[2]];
            if (u < 0.05 && said !== Math.floor(t / 48)) { said = Math.floor(t / 48); sound(ctx, 'pp_ln_beam', p, 1, 900); }
          }
          var cf = frame(cow, t * (beam ? 1 : 0.05), 1.6);
          pen.part(cf, 'box', [0, 2.2, 0], [2.2, 1.8, 4], '#f4f4f4');
          pen.part(cf, 'box', [0.5, 2.4, 0.5], [1.0, 1.0, 1.4], '#1a1a1a');
          pen.part(cf, 'box', [0, 2.8, 2.4], [1.4, 1.4, 1.2], '#f4f4f4');
          for (var l = 0; l < 4; l++) pen.part(cf, 'box', [l < 2 ? -0.7 : 0.7, 0.65, l % 2 ? 1.4 : -1.4], [0.5, 1.3, 0.5], '#f4f4f4');
        }
      };
    });

    // ------------------------------------------------ the coyote (easter egg)
    Rigs.register('lanes_coyote', function (spec, ctx) {
      var last = -1;
      return {
        radius: 300,
        draw: function (pen, t) {
          var k = (t % 20) / 20, howl = k > 0.7 && k < 0.9;
          if (howl && last !== Math.floor(t / 20)) { last = Math.floor(t / 20); sound(ctx, 'pp_ln_howl', spec.p, 1, 260); }
          var f = frame(spec.p, -Math.PI / 2, 1.4), c = '#3a2a2a';
          pen.part(f, 'box', [0, 2.2, 0], [1.4, 1.4, 3.6], c);
          for (var l = 0; l < 4; l++) pen.part(f, 'box', [l < 2 ? -0.5 : 0.5, 0.8, l % 2 ? 1.3 : -1.3], [0.4, 1.6, 0.4], c);
          var head = child(f, [0, 2.9, 1.8], howl ? -1.0 : -0.1, 0, 0);
          pen.part(head, 'box', [0, 0.4, 0.4], [1.0, 1.0, 1.2], c);
          pen.part(head, 'box', [0, 0.2, 1.3], [0.6, 0.5, 1.0], c);
          pen.part(head, 'box', [-0.3, 1.1, 0.2], [0.25, 0.6, 0.25], c);
          pen.part(head, 'box', [0.3, 1.1, 0.2], [0.25, 0.6, 0.25], c);
          pen.part(child(f, [0, 2.6, -1.8], 0.6 + Math.sin(t * 2) * 0.2, 0, 0), 'box', [0, 0, -0.8], [0.4, 0.4, 1.8], c);
        }
      };
    });

    // ------------------------------------------------ neon breathing
    Rigs.register('lanes_neon', function (spec, ctx) {
      var ph = hash(spec.p[0] * 0.3 + spec.p[2]) * TAU;
      return {
        radius: 80,
        draw: function (pen, t) {
          var k = 0.5 + 0.5 * Math.sin(t * 1.8 + ph), flick = hash(Math.floor(t * 6) + ph) > 0.97 ? 0.2 : 1;
          var boost = twistOn(ctx) ? 2 : 1;
          pen.part(frame(spec.p, 0, 1), 'sph', [0, 0, 0], [5 * boost, 3 * boost, 1.5], spec.colour || NEONS[0], { m: 'neon', a: 0.08 * (0.6 + k) * flick * boost });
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

    function neonText(ctx, text, x, y, size, colour, on) {
      ctx.font = 'bold italic ' + size + 'px Verdana, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      if (on > 0) {
        ctx.shadowColor = colour; ctx.shadowBlur = 24 * on;
        ctx.fillStyle = colour; ctx.globalAlpha = 0.3 + 0.7 * on; ctx.fillText(text, x, y);
        ctx.shadowBlur = 0; ctx.globalAlpha = 1;
      } else {
        ctx.fillStyle = '#3a2a4a'; ctx.fillText(text, x, y);
      }
    }

    Intro.register('pp_lanes', {
      name: NAME,
      tagline: 'Ten lanes, one diner -- and the lights go cosmic. Freeze, or leave a trail.',
      accent: ACCENT,
      cues: [[0.4, 'pp_ln_jukebox', 0.6], [2.2, 'pp_ln_roll', 0.9], [3.7, 'pp_ln_strike', 1], [4.4, 'pp_cosmic_on', 0.6]],
      shakes: [[3.7, 6, 0.3]],
      tagY: 650, tagAt: 4.9,
      setup: function (r) {
        var d = { stars: [], mesas: [] };
        for (var i = 0; i < 120; i++) d.stars.push({ x: between(r, 0, VW), y: between(r, 0, 380), s: between(r, 1, 2.5), p: between(r, 0, 6) });
        for (var m = 0; m < 6; m++) d.mesas.push({ x: m * 300 - 100 + between(r, -40, 40), w: between(r, 200, 320), h: between(r, 60, 140) });
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#0a0a26'); sky.addColorStop(0.55, '#4a2a5a'); sky.addColorStop(0.75, '#c86a4a'); sky.addColorStop(1, '#2a1a2a');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        d.stars.forEach(function (s) { ctx.fillStyle = 'rgba(255,255,255,' + (0.4 + 0.5 * Math.sin(t * 2 + s.p)).toFixed(2) + ')'; ctx.fillRect(s.x, s.y, s.s, s.s); });
        ctx.fillStyle = '#f8ecd0'; ctx.beginPath(); ctx.arc(1320, 170, 70, 0, TAU); ctx.fill();
        additive(ctx, function () { dot(ctx, '#ffc890', 1320, 170, 200, 0.3); });
        d.mesas.forEach(function (m) { ctx.fillStyle = '#5a2a3a'; ctx.fillRect(m.x, 520 - m.h, m.w, m.h + 10); ctx.fillStyle = '#7a3a3a'; ctx.fillRect(m.x - 10, 520 - m.h, m.w + 20, 10); });
        ctx.fillStyle = '#2a1a2a'; ctx.fillRect(0, 520, VW, VH - 520);
        // the alley: a low building under its boomerang roof, the door's glow
        ctx.fillStyle = '#f0705a'; ctx.fillRect(330, 470, 940, 160);
        ctx.fillStyle = '#2ac8c0';
        ctx.beginPath(); ctx.moveTo(300, 470); ctx.lineTo(1300, 470); ctx.lineTo(1340, 440); ctx.lineTo(800, 420); ctx.lineTo(260, 440); ctx.closePath(); ctx.fill();
        ctx.fillStyle = '#f4ecd8';
        ctx.beginPath(); ctx.moveTo(700, 470); ctx.lineTo(980, 400); ctx.lineTo(1060, 410); ctx.lineTo(860, 470); ctx.fill();
        for (var w = 0; w < 7; w++) { ctx.fillStyle = '#ffe6a0'; ctx.fillRect(360 + w * 120, 520, 70, 50); }
        ctx.fillStyle = '#ff4ad8'; ctx.fillRect(760, 540, 80, 90);
        additive(ctx, function () { dot(ctx, '#ff4ad8', 800, 580, 160, 0.35); });
        // the sign: a pylon, a starburst, the name lighting up a letter at a time
        ctx.fillStyle = '#f0705a'; ctx.fillRect(200, 140, 26, 480); ctx.fillRect(330, 140, 26, 480);
        ctx.fillStyle = '#3a2a6a'; ctx.fillRect(180, 250, 200, 170);
        var word = 'LUCKY STRIKE', lit = Math.floor(seg(t, 0.4, 2.0) * word.length);
        ctx.save(); ctx.translate(280, 300);
        for (var c = 0; c < word.length; c++) {
          if (word[c] === ' ') continue;
          var row = c < 5 ? 0 : 1, col = row ? c - 6 : c;
          neonText(ctx, word[c], (row ? -75 : -60) + col * 30, row * 60, 40, row ? '#4af0ff' : '#ff4ad8', c < lit ? 1 : 0);
        }
        ctx.restore();
        ctx.save(); ctx.translate(290, 130); ctx.rotate(t * 0.6);
        for (var k = 0; k < 12; k++) {
          ctx.rotate(TAU / 12);
          ctx.strokeStyle = '#d8dce2'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(0, 14); ctx.lineTo(0, k % 2 ? 50 : 80); ctx.stroke();
          ctx.fillStyle = NEONS[k % 5]; ctx.beginPath(); ctx.arc(0, k % 2 ? 56 : 88, 9, 0, TAU); ctx.fill();
        }
        ctx.restore();
        // a bowling ball rolls at us, then the pins go
        var bk = seg(t, 2.0, 3.7);
        if (bk > 0 && bk < 1) {
          var bs = lerp(20, 260, bk * bk);
          var g = ctx.createRadialGradient(800 - bs * 0.3, 760 - bs * 0.3, bs * 0.1, 800, 760, bs);
          g.addColorStop(0, '#c88aff'); g.addColorStop(1, '#3a1a7a');
          ctx.fillStyle = g; ctx.beginPath(); ctx.arc(800, lerp(640, 800, bk), bs, 0, TAU); ctx.fill();
        }
        var pk = seg(t, 3.7, 4.8);
        if (pk > 0) {
          for (var p = 0; p < 10; p++) {
            var a = hashI(p) * TAU, dist = pk * 600, x = 800 + Math.cos(a) * dist, y = 620 + Math.sin(a) * dist * 0.6 - Math.sin(pk * Math.PI) * 200;
            ctx.save(); ctx.translate(x, y); ctx.rotate(pk * 8 * (p % 2 ? 1 : -1));
            ctx.fillStyle = '#f6f4ee'; ctx.beginPath(); ctx.ellipse(0, 0, 18, 46, 0, 0, TAU); ctx.fill();
            ctx.fillStyle = '#d8302a'; ctx.fillRect(-14, -20, 28, 6);
            ctx.restore();
          }
          additive(ctx, function () { dot(ctx, '#ffd23a', 800, 600, 300 * pk, 0.5 * (1 - pk)); });
        }
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase();
        var k = outBack(seg(t, 4.3, 5.0), 1.4);
        if (k <= 0) return;
        ctx.save(); ctx.translate(800, 200); ctx.scale(k, k);
        var size = fitSize(ctx, name, 'bold italic #px Verdana, sans-serif', 100, 1100, 0.04);
        ctx.fillStyle = 'rgba(20,0,40,0.75)'; ctx.fillRect(-600, -size * 0.8, 1200, size * 1.6);
        ctx.strokeStyle = '#4af0ff'; ctx.lineWidth = 4; ctx.strokeRect(-600, -size * 0.8, 1200, size * 1.6);
        neonText(ctx, name, 0, 4, size, '#ff4ad8', 0.85 + 0.15 * Math.sin(t * 20));
        ctx.restore();
      }
    });
    function hashI(i) { var x = Math.sin(i * 12.9898) * 43758.5453; return x - Math.floor(x); }
  }

  // ======================================================= world page
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    function eyes(h, front, gap) {
      gap = gap || 0.4;
      return [{ t: 'sph', p: [-gap, h, front], s: [0.42, 0.42, 0.2], c: '#ffffff' },
              { t: 'sph', p: [gap, h, front], s: [0.42, 0.42, 0.2], c: '#ffffff' },
              { t: 'sph', p: [-gap + 0.06, h - 0.04, front + 0.1], s: [0.2, 0.2, 0.1], c: '#1a1a1a' },
              { t: 'sph', p: [gap + 0.06, h - 0.04, front + 0.1], s: [0.2, 0.2, 0.1], c: '#1a1a1a' }];
    }
    function pin(x, z, withEyes) {
      var parts = [{ t: 'sph', p: [0, 0.9, 0], s: [1.0, 1.4, 1.0], c: '#f6f4ee' },
                   { t: 'cyl', p: [0, 1.85, 0], s: [0.5, 0.25, 0.5], c: '#d8302a' },
                   { t: 'sph', p: [0, 2.5, 0], s: [0.7, 1.0, 0.7], c: '#f6f4ee' }];
      return { x: x, z: z, parts: withEyes ? parts.concat(eyes(1.0, 0.48, 0.22)) : parts };
    }
    Thumbs.registerWorld('pp_lanes', {
      sky: { top: '#0a0a26', horizon: '#4a2a5a', sun: [-0.4, 0.25, 0.85], clouds: 0.1, tint: '#ffd0a0' },
      camera: [[8, 7, 16], [-1, 2.5, -8], 52],
      build: function (parts, k) {
        k.box([0, -0.25, 0], [60, 0.5, 60], '#2a2a30');
        k.box([0, 0.02, -6], [9, 0.04, 40], '#e0c08a');
        k.box([-5.5, 0.3, -6], [1.2, 0.6, 40], '#d8dce2', { m: 'metal' });
        k.box([5.5, 0.3, -6], [1.2, 0.6, 40], '#d8dce2', { m: 'metal' });
        k.box([0, 10, -24], [40, 20, 1], '#2a1a4a');
        k.shape('cyl', [-3, 12, -23.4], [5, 0.3, 5], '#ff4ad8', { m: 'neon', r: [Math.PI / 2, 0, 0] });
        k.shape('torus', [-3, 12, -23.3], [8, 0.6, 8], '#4af0ff', { m: 'neon', r: [Math.PI / 2, 0.3, 0] });
        k.shape('sph', [5, 12, -23.4], [2, 2, 0.4], '#ffd23a', { m: 'neon' });
        [[0, -14], [-0.9, -15.3], [0.9, -15.3], [-1.8, -16.6], [0, -16.6], [1.8, -16.6]].forEach(function (pp, i) {
          var p = pin(pp[0], pp[1], i === 0);
          k.attach(p.x, 0, p.z, 0, p.parts);
        });
        k.shape('sph', [1.5, 0.8, 2], [1.6, 1.6, 1.6], '#6a2ad8', { m: 'metal' });
        for (var i = 0; i < 5; i++) k.box([-2.4 + i * 1.2, 0.06, -4 - Math.abs(i - 2) * 1.2], [0.5, 0.05, 0.9], NEONS[i], { m: 'neon' });
        k.attach(-9, 0, -4, 0.5, [
          { t: 'box', p: [0, 1.6, 0], s: [3.0, 3.2, 2.0], c: '#8a2a1a' },
          { t: 'sph', p: [0, 3.6, 0], s: [3.0, 2.6, 2.0], c: '#8a2a1a' },
          { t: 'box', p: [0, 1.6, 0.95], s: [2.2, 1.2, 0.2], c: '#f4d040', m: 'neon' },
          { t: 'box', p: [-1.3, 2.1, 0.95], s: [0.2, 3.4, 0.12], c: '#ff5aa8', m: 'neon' },
          { t: 'box', p: [1.3, 2.1, 0.95], s: [0.2, 3.4, 0.12], c: '#4af0ff', m: 'neon' }]);
      }
    });
  }
})(window);
