/* Fire Station No. 9 (Prop Panic) -- the place's own client script: its
   moving scenery, its arrival scene and its world-page picture
   (app/game/maps/events/prop_panic/firehouse.py builds the station; the
   engine that rolls out on a call is drawn by the world's plugin).

   Rigs (all drawn, none solid):
     fire_crew       the crew in the bay: washing the ladder truck, polishing
                     the rescue truck's chrome, coiling hose -- until the bell
     fire_pole       a firefighter down the pole now and then; at the bell,
                     three in a row
     fire_dog        the station Dalmatian (pet her...)
     fire_cook       the cook at the stove with the chili (stand and wait...)
     fire_mess       the crew at the mess table, who drop everything at the bell
     fire_watch      the dispatcher at the alarm board
     fire_rec        a game of pool, a game on the sofa
     fire_bunks      sleepers in the bunks, who sit up at the bell
     fire_gym        somebody at the bench press
     fire_hoses      the hoses hung to dry in the hose tower
     fire_bell       the bell in its cupola on the roof: it swings at a call
     fire_siren      the siren on the roof: it spins and wails at a call
     fire_beacons    red beacons in the bay that turn at a call
     fire_deli       the deli's owner behind his counter
     fire_cablecar   the cable car up and down the hill (it waits for you)
     fire_kids       kids in the spray of an opened hydrant
     fire_hoops      two shooting hoops in the upper yard
     fire_drill      a drill on the tower: a rappel, a ladder climb
     fire_kitten     a kitten up a tree (stand under it...)
     fire_sailboats  sailboats and a ferry on the bay
     fire_bridge     the traffic on the red bridge
     fire_seals      sea lions on a raft, barking */
(function (global) {
  'use strict';
  var NAME = 'Fire Station No. 9', ACCENT = '#e8402a';
  var TAU = Math.PI * 2;
  var RED = '#c8241e', NAVY = '#24304a', TURNOUT = '#c8a050', REFLECT = '#e8f0a0', CHROME = '#d8dce2';

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('pp_fire_bark', function (vol) {
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 400, dur: 0.14, gain: 0.16 * vol });
      this.tone({ type: 'sawtooth', freq: 320, freqEnd: 200, dur: 0.12, gain: 0.06 * vol });
      this.later(220, function () {
        this.noise({ filter: 'bandpass', freq: 760, freqEnd: 420, dur: 0.14, gain: 0.16 * vol });
        this.tone({ type: 'sawtooth', freq: 340, freqEnd: 210, dur: 0.12, gain: 0.06 * vol });
      });
    });
    GA.register('pp_fire_clang', function (vol) {
      this.tone({ type: 'triangle', freq: 1320, dur: 0.5, gain: 0.08 * vol });
      this.later(180, function () { this.tone({ type: 'triangle', freq: 1320, dur: 0.4, gain: 0.07 * vol }); });
    });
    GA.register('pp_fire_bong', function (vol) {
      this.tone({ type: 'sine', freq: 392, dur: 1.4, gain: 0.14 * vol });
      this.tone({ type: 'triangle', freq: 784, dur: 0.7, gain: 0.05 * vol });
    });
    GA.register('pp_fire_meow', function (vol) {
      this.tone({ type: 'sine', freq: 780, freqEnd: 1040, dur: 0.18, gain: 0.06 * vol });
      this.later(180, function () { this.tone({ type: 'sine', freq: 1040, freqEnd: 680, dur: 0.3, gain: 0.06 * vol }); });
    });
    GA.register('pp_fire_seal', function (vol) {
      [0, 260, 520].forEach(function (at) {
        this.later(at, function () { this.tone({ type: 'sawtooth', freq: 240, freqEnd: 190, dur: 0.18, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('pp_fire_swish', function (vol) {
      this.noise({ filter: 'highpass', freq: 1800, dur: 0.25, gain: 0.08 * vol });
    });
    GA.register('pp_fire_pole', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1200, freqEnd: 400, dur: 0.8, gain: 0.05 * vol });
      this.later(800, function () { this.noise({ filter: 'lowpass', freq: 300, dur: 0.15, gain: 0.15 * vol }); });
    });
    GA.register('pp_fire_horn', function (vol) {
      this.tone({ type: 'sawtooth', freq: 150, dur: 1.0, gain: 0.08 * vol });
      this.tone({ type: 'sawtooth', freq: 189, dur: 1.0, gain: 0.06 * vol });
    });
    GA.register('pp_fire_splash', function (vol) {
      this.noise({ filter: 'bandpass', freq: 2400, dur: 0.7, gain: 0.05 * vol });
    });
    GA.register('pp_fire_yum', function (vol) {
      [523, 659, 784].forEach(function (f, i) {
        this.later(i * 100, function () { this.tone({ type: 'triangle', freq: f, dur: 0.3, gain: 0.06 * vol }); });
      }, this);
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
       static/js/game/mannequin.js) -- the crew say who they are with their
       kit: about the station, the navy station cap and the red braces of
       their turnout trousers; in full gear, the helmet and the air tank. */
    function person(pen, f, o) { return PP.person ? PP.person(pen, f, o) : null; }
    function MQ() { return global.Mannequin; }
    function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
    function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
    function crew(o, full) {
      var M = MQ(), kit = full ? { hat: 'fire', wear: ['airtank'] } : { hat: 'station', wear: ['braces'] };
      return M.merge(kit, o);
    }
    /* A firefighter in full gear climbing a ladder whose rungs are at
       ``rungAt(k)`` (world points, 1.5 apart): the hands on the rungs above,
       the legs stepping, every move keyed to the height climbed ``h`` so
       hands and feet stay on the rungs.  ``holding``: one arm round
       something carried to the chest. */
    function climb(pen, f, h, rungAt, going, holding, t) {
      var M = MQ();
      if (!M) return null;
      var ph = h / 1.5 * Math.PI, s = Math.sin(ph), side = Math.cos(ph) > 0 ? 1 : 0;
      var o = crew({ t: t || 0, nod: -0.15, lean: 0.06 }, true);
      var base = Math.floor(h / 1.5);
      var lift = Math.max(0, s), drop = Math.max(0, -s);
      o.ll = -0.75 * lift; o.lk = 1.3 * lift; o.rl = -0.75 * drop; o.rk = 1.3 * drop;
      // the hands take turns on the two rungs above the shoulders' height
      var a1 = rungAt(base + 2 + side), a2 = rungAt(base + 3 - side);
      var L = Rigs.point(f, [0.55, 0, 0]), R = Rigs.point(f, [-0.55, 0, 0]);
      o.aimL = PP.reach(f, o, [a1[0] + (L[0] - f.p[0]), a1[1], a1[2] + (L[2] - f.p[2])]);
      o.aimR = PP.reach(f, o, [a2[0] + (R[0] - f.p[0]), a2[1], a2[2] + (R[2] - f.p[2])]);
      if (holding) { o.aimR = PP.handAt(-1, -0.25, 1.55); }
      if (!going && !holding) { o.ll = 0; o.rl = 0; o.lk = 0; o.rk = 0; }
      return person(pen, f, o);
    }
    function heart(pen, p, s, colour, a) {
      var f = frame(p, 0, s);
      pen.part(f, 'sph', [-0.28, 0.1, 0], [0.62, 0.62, 0.3], colour || '#ff5a8a', { m: 'neon', a: a });
      pen.part(f, 'sph', [0.28, 0.1, 0], [0.62, 0.62, 0.3], colour || '#ff5a8a', { m: 'neon', a: a });
      pen.part(f, 'cone', [0, -0.3, 0], [0.86, 0.7, 0.3], colour || '#ff5a8a', { m: 'neon', a: a, rx: Math.PI });
    }
    function zed(pen, p, s, a) {
      var f = frame(p, 0, s);
      pen.part(f, 'box', [0, 0.4, 0], [0.8, 0.14, 0.1], '#e8f0ff', { m: 'neon', a: a });
      pen.part(f, 'box', [0, -0.4, 0], [0.8, 0.14, 0.1], '#e8f0ff', { m: 'neon', a: a });
      pen.part(f, 'box', [0, 0, 0], [0.14, 0.95, 0.1], '#e8f0ff', { m: 'neon', a: a, rz: -0.9 });
    }
    function patrol(pts, t, speed, pause) {
      var legs = [], total = 0;
      for (var i = 0; i < pts.length - 1; i++) {
        var a = pts[i], b = pts[i + 1];
        var len = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
        legs.push({ a: a, b: b, d: len / speed });
        total += len / speed;
      }
      return { legs: legs, total: total };
    }
    /* Where on a ping-pong run of ``pts`` (up and back) a walker is. */
    function pingpong(pts, t, speed, pause) {
      var run = patrol(pts, t, speed, pause);
      var cycle = (run.total + pause) * 2;
      var k = ((t % cycle) + cycle) % cycle, back = false;
      if (k >= run.total + pause) { k -= run.total + pause; back = true; }
      if (k >= run.total) return { p: (back ? pts[0] : pts[pts.length - 1]).slice(), moving: false, back: back, yaw: null, wait: k - run.total };
      if (back) k = run.total - k;
      for (var i = 0; i < run.legs.length; i++) {
        var L = run.legs[i];
        if (k <= L.d || i === run.legs.length - 1) {
          var u = Math.min(1, k / Math.max(L.d, 1e-6));
          return { p: [L.a[0] + (L.b[0] - L.a[0]) * u, L.a[1] + (L.b[1] - L.a[1]) * u, L.a[2] + (L.b[2] - L.a[2]) * u],
                   moving: true, back: back, yaw: Math.atan2(L.b[0] - L.a[0], L.b[2] - L.a[2]) + (back ? Math.PI : 0) };
        }
        k -= L.d;
      }
      return { p: pts[0].slice(), moving: false, back: back, yaw: 0 };
    }

    // ------------------------------------------------ the crew in the bay
    Rigs.register('fire_crew', function (spec, ctx) {
      var gone = 0;
      return {
        radius: 60,
        update: function (dt) { var ph = twistNow(ctx); gone = approach(gone, ph === 'idle' ? 0 : 1, 3, dt); },
        draw: function (pen, t) {
          if (gone > 0.9) return;
          var M = MQ();
          if (!M) return;
          // washing the ladder truck's side with a sponge, a bucket at his feet
          if (spec.wash_p) {
            var w = spec.wash_p, f = frame([w[0] + 5.0, w[1], w[2]], -Math.PI / 2, 1);
            var scrub = Math.sin(t * 5);
            var wo = crew(M.merge(M.idle(t, 1), { t: t, hold: 'sponge', nod: -0.1, lean: 0.05 }));
            wo.aimR = PP.reach(f, wo, [w[0] + 3.7, w[1] + 4.2 + Math.cos(t * 5) * 0.35, w[2] - 0.4 + scrub * 0.7]);
            wo.aimL = [1.0, 1.3, 1.1];
            person(pen, f, wo);
            pen.part(frame([w[0] + 6.0, w[1], w[2] + 1.6], 0, 1), 'cyl', [0, 0.6, 0], [1.2, 1.2, 1.2], '#3a6ab8');
            pen.part(frame([w[0] + 6.0, w[1], w[2] + 1.6], 0, 1), 'cyl', [0, 1.15, 0], [1.0, 0.1, 1.0], '#f4f8ff', { m: 'glass', a: 0.8 });
            for (var b = 0; b < 4; b++) {
              var k = (t * 0.7 + b * 0.25) % 1;
              pen.part(frame([w[0] + 3.85, w[1] + 3.2 + k * 1.5, w[2] + (b - 1.5) * 0.8], 0, 1), 'sph', [0, 0, 0],
                       [0.3, 0.3, 0.3], '#f4f8ff', { m: 'glass', a: 0.6 * (1 - k) });
            }
          }
          // polishing the rescue truck's chrome
          if (spec.polish_p) {
            var q = spec.polish_p, g = frame([q[0] - 4.8, q[1], q[2]], Math.PI / 2, 1);
            var rub = Math.sin(t * 7);
            var po = crew(M.merge(M.idle(t, 2), { t: t, hold: 'rag', backwards: true }));
            po.aimR = PP.reach(g, po, [q[0] - 3.7, q[1] + 3.4 + Math.cos(t * 7) * 0.25, q[2] + rub * 0.45]);
            po.aimL = PP.reach(g, po, [q[0] - 3.7, q[1] + 3.8, q[2] + 1.2]);
            po.nod = 0.1;
            person(pen, g, po);
          }
          // coiling a hose at the back of the bay, bent over it
          if (spec.coil_p) {
            var c = spec.coil_p, h = frame(c, 0, 1);
            var roll = (t * 0.25) % 1;
            var co = crew(M.merge(M.idle(t, 3), { t: t, lean: 0.72, nod: 0.3, spread: 0.12 }));
            var turnK = Math.sin(t * 3);
            co.aimL = PP.reach(h, co, [c[0] + 0.55, c[1] + 0.8 + turnK * 0.1, c[2] + 2.1]);
            co.aimR = PP.reach(h, co, [c[0] - 0.55, c[1] + 0.8 - turnK * 0.1, c[2] + 2.1]);
            person(pen, h, co);
            pen.part(h, 'cyl', [0, 0.3, 2.6], [1.4 + roll * 1.0, 0.6, 1.4 + roll * 1.0], '#e8dcc0');
            pen.part(h, 'box', [0, 0.15, 6.0 - roll * 3.0], [0.6, 0.3, 6.0 - roll * 6.0 + 0.2], '#e8dcc0');
          }
        }
      };
    });

    // ------------------------------------------------ down the pole
    Rigs.register('fire_pole', function (spec, ctx) {
      var top = spec.top || 28, rush = -99, last = 'idle', slid = -1;
      return {
        radius: 40,
        update: function (dt, t) {
          var ph = twistNow(ctx);
          if (ph === 'warn' && last !== 'warn') rush = t;
          last = ph;
        },
        draw: function (pen, t) {
          var riders = [];
          var period = 19, k = (t + spec.p[0] * 0.3) % period;
          if (k < 1.4) riders.push(k / 1.4);
          for (var i = 0; i < 3; i++) {
            var u = (t - rush - i * 0.9) / 1.2;
            if (u >= 0 && u < 1.6) riders.push(Math.min(1, u));
          }
          var M = MQ();
          for (var r = 0; M && r < riders.length; r++) {
            var u2 = riders[r];
            var y = spec.p[1] + (1 - u2 * u2) * (top - 6.0);
            // hands up on the pole in front, a leg hooked round it; on the
            // floor, a step back off it
            var f = frame([spec.p[0], y, spec.p[2] + 1.0], Math.PI, 1);
            var po = crew(M.merge({ t: t }), true);
            var land = u2 >= 1;
            po.aimL = PP.reach(f, po, [spec.p[0] + 0.1, y + 4.9, spec.p[2] + 0.1]);
            po.aimR = PP.reach(f, po, [spec.p[0] - 0.1, y + 4.2, spec.p[2] + 0.1]);
            if (!land) { po.rl = -0.45; po.rk = 0.9; po.ll = -0.15; po.nod = -0.2; po.lean = -0.05; }
            else { po.nod = 0.1; }
            person(pen, f, po);
          }
          var n = Math.floor((t + spec.p[0] * 0.3) / period);
          if (k < 0.2 && this._n !== n) { this._n = n; sound(ctx, 'pp_fire_pole', spec.p, 0.6); }
        }
      };
    });

    // ------------------------------------------------ the Dalmatian
    Rigs.register('fire_dog', function (spec, ctx) {
      var bed = spec.p, pos = bed.slice(), yaw = 0, petted = 0, near = 0, barked = 0;
      var apron = [bed[0] - 2, bed[1] - 0.6, bed[2] + 16];
      return {
        radius: 50,
        update: function (dt, t) {
          var ph = twistNow(ctx);
          var target = ph === 'idle' ? bed : apron;
          var dx = target[0] - pos[0], dz = target[2] - pos[2], d = Math.hypot(dx, dz);
          if (d > 0.2) {
            var step = Math.min(d, (ph === 'idle' ? 4 : 12) * dt);
            pos[0] += dx / d * step; pos[2] += dz / d * step;
            pos[1] = approach(pos[1], target[1], 6, dt);
            yaw = approachAngle(yaw, Math.atan2(dx, dz), 8, dt);
          } else if (ph === 'idle') yaw = approachAngle(yaw, 0.6, 2, dt);
          var q = nearest(ctx, pos, 3.2, 4);
          near = q ? near + dt : 0;
          if (near > 2 && petted <= 0) { petted = 4; sound(ctx, 'pp_fire_bark', pos, 0.4); }
          petted = Math.max(0, petted - dt);
          barked -= dt;
          if (ph !== 'idle' && barked <= 0) { barked = 1.6; sound(ctx, 'pp_fire_bark', pos, 0.8); }
          this._moving = d > 0.2; this._ph = ph;
        },
        draw: function (pen, t) {
          var lying = !this._moving && this._ph === 'idle' && petted <= 0;
          var f = frame(pos, yaw, 1);
          var white = '#f6f6f4', spots = [[0.3, 1.2, -0.4], [-0.35, 1.1, 0.3], [0.2, 1.3, 0.6], [-0.2, 1.0, -0.8]];
          var step = this._moving ? t * 14 : 0;
          var by = lying ? -0.6 : 0;
          pen.part(f, 'sph', [0, 1.3 + by, 0], [1.2, 1.1, 2.4], white);
          spots.forEach(function (s) { pen.part(f, 'sph', [s[0], s[1] + 0.2 + by, s[2]], [0.34, 0.34, 0.34], '#1a1a1a'); });
          if (!lying) {
            for (var l = 0; l < 4; l++) {
              pen.part(child(f, [l % 2 ? 0.35 : -0.35, 1.0, l < 2 ? 0.8 : -0.8], Math.sin(step + l * 1.6) * 0.6, 0, 0),
                       'box', [0, -0.5, 0], [0.26, 1.0, 0.26], white);
            }
          }
          var head = child(f, [0, 2.0 + by * 0.8, 1.2], lying ? 0.5 : (petted > 0 ? -0.3 : 0), Math.sin(t * 0.7) * 0.2, 0);
          pen.part(head, 'sph', [0, 0, 0.1], [0.9, 0.85, 1.0], white);
          pen.part(head, 'box', [0, -0.15, 0.62], [0.5, 0.4, 0.5], white);
          pen.part(head, 'sph', [0, -0.05, 0.9], [0.2, 0.18, 0.18], '#1a1a1a');
          pen.part(head, 'box', [-0.5, 0.0, -0.05], [0.12, 0.7, 0.5], '#1a1a1a', { rz: 0.3 });
          pen.part(head, 'box', [0.5, 0.0, -0.05], [0.12, 0.7, 0.5], '#1a1a1a', { rz: -0.3 });
          pen.part(head, 'sph', [-0.22, 0.2, 0.5], [0.12, 0.12, 0.08], '#1a1a1a');
          pen.part(head, 'sph', [0.22, 0.2, 0.5], [0.12, 0.12, 0.08], '#1a1a1a');
          pen.part(head, 'box', [0, -0.45, 0.3], [0.7, 0.18, 0.2], RED);
          var wag = petted > 0 || this._ph !== 'idle' ? Math.sin(t * 20) * 0.8 : Math.sin(t * 2) * 0.2;
          pen.part(child(f, [0, 1.6 + by, -1.15], -0.6, wag, 0), 'box', [0, 0, -0.5], [0.16, 0.16, 1.0], white);
          if (petted > 0) heart(pen, [pos[0], pos[1] + 4.2 + (4 - petted) * 0.6, pos[2]], 0.9, '#ff5a8a', petted / 4);
        }
      };
    });

    // ------------------------------------------------ the cook
    Rigs.register('fire_cook', function (spec, ctx) {
      var wait = 0, offer = 0;
      return {
        radius: 40,
        update: function (dt) {
          var q = nearest(ctx, spec.p, 4.5, 4);
          wait = q ? wait + dt : 0;
          if (wait > 3 && offer <= 0) { offer = 6; wait = -6; sound(ctx, 'pp_fire_yum', spec.p, 0.6); }
          offer = Math.max(0, offer - dt);
        },
        draw: function (pen, t) {
          var M = MQ();
          var turn = offer > 0 ? Math.PI : 0;
          // at the stove (it is in front of him, 0.9 off), stirring the chili;
          // wait by him and he turns round with a bowl of it for you
          var f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, 0.9], 0, turn, 0);
          if (M) {
            var stir = t * 3;
            var o = crew(M.merge(M.idle(t, 4), { t: t, backwards: true, kit: ['apron'] }));
            if (offer > 0) {
              o.aimR = PP.handAt(-1, -0.45, 1.45); o.aimL = PP.handAt(1, 0.45, 1.45); o.hold = 'bowl'; o.nod = 0.1;
            } else {
              o.aimR = [-0.5 + Math.cos(stir) * 0.2, 1.45, 1.8 + Math.sin(stir) * 0.2]; o.hold = 'spoon';
              o.aimL = PP.handAt(1, 0.85, 1.25); o.nod = 0.3; o.turn = Math.sin(t * 0.4) * 0.3;
            }
            person(pen, f, o);
          }
          if (offer > 0) heart(pen, [spec.p[0], spec.p[1] + 7.0 + (6 - offer) * 0.4, spec.p[2]], 0.7, '#ff7a3a', offer / 6);
          if (PP.puff) {
            for (var k = 0; k < 3; k++) {
              var u = (t * 0.4 + k / 3) % 1;
              PP.puff(pen, [spec.p[0] + Math.sin(t + k) * 0.3, spec.p[1] + 5.2 + u * 3, spec.p[2] - 3.6], u, 1.2, '#f4f4f4', 0.3);
            }
          }
        }
      };
    });

    // ------------------------------------------------ the mess table
    Rigs.register('fire_mess', function (spec, ctx) {
      var away = 0;
      // on the benches either side of the long table (their seats 1.8 up)
      var seats = [[-5, -3.2, 0], [1, -3.2, 0], [-2, 3.2, Math.PI], [4, 3.2, Math.PI]];
      return {
        radius: 40,
        update: function (dt) { var ph = twistNow(ctx); away = approach(away, ph === 'idle' ? 0 : 1, ph === 'idle' ? 0.5 : 2.5, dt); },
        draw: function (pen, t) {
          if (away > 0.95) return;
          var M = MQ();
          for (var i = 0; M && i < seats.length; i++) {
            var s = seats[i];
            // at the bell they get up and run for the pole: the run is the
            // distance covered, so the stride keeps pace with it
            var up = away, run = up * 10 * (i % 2 ? 1 : 1.3);
            var sitK = clamp(1 - up * 8, 0, 1);
            var p = [spec.p[0] + s[0] - run, spec.p[1], spec.p[2] + s[1]];
            var f = frame(p, s[2] + (up > 0.1 ? -Math.PI / 2 * (s[2] ? -1 : 1) : 0), 1);
            var o = crew(M.merge(M.idle(t, i * 2), { t: t }));
            if (up < 0.1) {
              o = M.merge(o, PP.seated(1.8), { ll: 0, rl: 0, sitK: sitK });
              var eat = smooth((Math.sin(t * 1.3 + i * 2.1) - 0.5) * 4);
              o.turn = Math.sin(t * 0.6 + i) * 0.4;
              if (i === 2) {
                // the paper, folded, in one hand; a mug in the other
                o.aimL = PP.handAt(1, 0.55, 1.35); o.holdL = 'newspaper'; o.nod = 0.3;
                o.aimR = PP.handAt(-1, -0.8, 1.15); o.hold = 'tankard'; o.holdColour = '#c8241e';
              } else {
                o.hold = 'fork';
                o.aimR = [-0.7 + eat * 0.45, 1.1 + eat * 1.45, 1.6 - eat * 0.65];
                o.aimL = PP.handAt(1, 0.75, 1.05);
              }
            } else {
              o = M.merge(o, M.run(run / 5.15 * TAU, 0.7));
            }
            person(pen, f, o);
          }
        }
      };
    });

    // ------------------------------------------------ the dispatcher
    Rigs.register('fire_watch', function (spec, ctx) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var ph = twistNow(ctx), alarm = ph !== 'idle';
          var f = frame(spec.p, spec.yaw || 0, 1);
          var M = MQ();
          if (!alarm) {
            pen.part(f, 'box', [0, 1.45, -0.1], [2.2, 0.3, 2.0], '#2a2a2a');
            [[-0.9, 0.7], [0.9, 0.7], [-0.9, -0.9], [0.9, -0.9]].forEach(function (l) { pen.part(f, 'box', [l[0], 0.7, l[1]], [0.2, 1.4, 0.2], '#3a3a3a'); });
          }
          if (M) {
            // at the desk in a headset, typing; at a call, up on his feet,
            // pointing at the board and calling it out
            var o = M.merge(M.idle(t, 5), { t: t, hat: 'headset', wear: ['braces'] });
            if (!alarm) {
              var ty = Math.sin(t * 9) * 0.05;
              o = M.merge(o, PP.seated(1.6), { ll: 0, rl: 0, nod: 0.2, turn: Math.sin(t * 0.5) * 0.2 });
              o.aimL = PP.handAt(1, 0.5, 1.25 + ty); o.aimR = PP.handAt(-1, -0.5, 1.25 - ty);
            } else {
              o.aimL = [1.0, 3.6, 1.2]; o.lx = 0; o.nod = -0.25; o.turn = 0.1;
              o.aimR = [-0.6, 2.62, 0.95];
            }
            person(pen, f, o);
          }
          // the alarm board's lamps all red at a call
          if (alarm) {
            var on = Math.sin(t * 12) > 0;
            for (var k = 0; k < 5; k++) {
              pen.part(frame([spec.p[0] - 2.4 + k * 1.2, spec.p[1] + 7.2, spec.p[2] - 2.9], 0, 1), 'box', [0, 0, 0], [0.6, 0.6, 0.1],
                       on === (k % 2 === 0) ? '#ff2a2a' : '#5a0a0a', { m: 'neon' });
            }
          }
        }
      };
    });

    // ------------------------------------------------ the rec room
    Rigs.register('fire_rec', function (spec, ctx) {
      var balls = [];
      for (var i = 0; i < 7; i++) balls.push({ x: (hash(i * 3.1) - 0.5) * 7, z: (hash(i * 5.7) - 0.5) * 3.4, c: ['#f2c230', '#2a4ab8', '#c8241e', '#6a2a8a', '#e8742a', '#2a8a3a', '#1a1a1a'][i] });
      return {
        radius: 40,
        draw: function (pen, t) {
          var p = spec.p, k = t % 8;
          var table = p[1] + 3.1;
          // the balls, one rolling after the shot
          for (var i = 0; i < balls.length; i++) {
            var b = balls[i], bx = b.x, bz = b.z;
            if (i === 0 && k > 3 && k < 5) { var u = (k - 3) / 2; bx = b.x + u * 3.0; bz = b.z - u * 0.6; }
            pen.part(frame([p[0] + bx, table + 0.3, p[2] + bz], 0, 1), 'sph', [0, 0, 0], [0.55, 0.55, 0.55], b.c);
          }
          pen.part(frame([p[0] - 2.4 + (k > 2.6 && k < 3.2 ? 0.8 : 0), table + 0.3, p[2] + 0.4], 0, 1), 'sph', [0, 0, 0], [0.55, 0.55, 0.55], '#f8f8f4');
          var M = MQ();
          if (!M) return;
          // the player bent over the table's end, sighting down the cue
          // (his left hand on the cloth as the bridge), the stroke back and through
          var stroke = k < 3 ? Math.sin(t * 4) * 0.3 : (k < 3.2 ? 0.6 : 0);
          var f = frame([p[0] - 6.0, p[1], p[2] + 0.4], Math.PI / 2, 1);
          var po = crew(M.merge({ t: t, backwards: true, lean: 0.62, nod: -0.45, rl: 0.25, ll: -0.1 }));
          var tip = [p[0] - 2.7 + stroke, table + 0.35, p[2] + 0.4], butt = [p[0] - 6.0 + stroke - 0.5, table + 0.95, p[2] + 0.4];
          po.aimL = PP.reach(f, po, [p[0] - 3.9, table + 0.42, p[2] + 0.4]);
          po.aimR = PP.reach(f, po, [butt[0] + 0.3, butt[1] - 0.05, p[2] + 0.1]);
          person(pen, f, po);
          pen.rod(butt, tip, 0.12, '#c8a060');
          // his opponent waiting, leaning on his cue, watching the shot
          var gp = [p[0] + 6.0, p[1], p[2] - 3.6], g = frame(gp, -Math.PI / 2 - 0.4, 1);
          var oo = crew(M.merge(M.idle(t, 6), { t: t, turn: Math.sin(t * 0.5) * 0.3 }));
          oo.aimL = PP.reach(g, oo, [p[0] + 5.8, p[1] + 5.4, p[2] - 3.0]);
          oo.aimR = PP.reach(g, oo, [p[0] + 5.85, p[1] + 4.9, p[2] - 3.05]);
          person(pen, g, oo);
          pen.rod([p[0] + 6.6, p[1] + 0.2, p[2] - 3.2], [p[0] + 5.8, p[1] + 6.4, p[2] - 3.0], 0.12, '#c8a060');
          // on the sofa with a game controller, and a lot of shouting
          var sf = frame([p[0] + 18.0, p[1], p[2] + 0.4], Math.PI, 1);
          var jolt = Math.sin(t * 7) > 0.8 ? 1 : 0;
          var so = crew(M.merge(PP.seated(2.1), { t: t, backwards: true, hold: 'controller', lean: 0.12 + jolt * 0.1, nod: 0.05 }));
          so.aimR = PP.handAt(-1, -0.3, 1.35 + jolt * 0.35); so.aimL = PP.handAt(1, 0.3, 1.35 + jolt * 0.35);
          if (jolt) so.bob = 0.1;
          person(pen, sf, so);
        }
      };
    });

    // ------------------------------------------------ the bunks
    Rigs.register('fire_bunks', function (spec, ctx) {
      var beds = spec.beds_xz || [];
      return {
        radius: 40,
        draw: function (pen, t) {
          var ph = twistNow(ctx), up = ph !== 'idle';
          var M = MQ();
          for (var i = 0; i < beds.length; i++) {
            var b = beds[i], y = spec.p[1] + 1.9;
            var f = frame([b[0], y, b[1]], b[2] || 0, 1);
            if (up) {
              // out of bed at the bell, beside it: a stretch, then the turnouts
              if (M) {
                var sf = child(f, [2.7, -1.9, 0.6], 0, Math.PI / 2, 0);
                var so = crew(M.merge(M.idle(t, i), { t: t, hat: null, turn: Math.sin(t * 3 + i) * 0.5 }));
                var str = Math.sin(t * 1.3 + i);
                if (str > 0) { so.la = -2.8 + Math.sin(t * 8) * 0.1; so.lx = 0.2; so.ra = -2.6; so.rx = 0.25; so.nod = -0.25; }
                else { so.aimL = PP.handAt(1, 0.45, 1.3); so.aimR = PP.handAt(-1, -0.45, 1.3); so.nod = 0.3; }
                person(pen, sf, so);
              }
              continue;
            }
            // asleep on his back, his head on the pillow, under the blanket
            var breathe = 1 + Math.sin(t * 1.3 + i) * 0.04;
            if (M) {
              var lf = child(f, [0, 0.53, 2.06], -Math.PI / 2, 0, 0);
              person(pen, lf, { t: t, nod: -0.05, tilt: Math.sin(t * 0.2 + i) * 0.15, la: 0.02, ra: 0.02, lx: 0.02, rx: 0.02 });
            }
            pen.part(f, 'rbox', [0, 0.56, 0.6], [2.5, 1.2 * breathe, 4.4], '#3a5a8a');
            if (pen.near) {
              for (var z = 0; z < 3; z++) {
                var u = (t * 0.3 + z / 3 + i * 0.37) % 1;
                zed(pen, [b[0] + u * 1.4 * Math.sin(i), y + 1.8 + u * 3.6, b[1] - Math.cos(b[2] || 0) * 2.4], 0.5 + u * 0.5, 1 - u);
              }
            }
          }
        }
      };
    });

    // ------------------------------------------------ the gym
    Rigs.register('fire_gym', function (spec, ctx) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var p = spec.p, lift = smooth((Math.sin(t * 1.6) + 1) / 2);
          // on his back on the bench, the bar over his chest: down to it and
          // pressed up to the lock-out
          var by = p[1] + 3.65 + lift * 0.95;
          var M = MQ();
          if (M) {
            var lf = child(frame([p[0], p[1] + 2.2 + 0.53, p[2] + 1.75], 0, 1), [0, 0, 0], -Math.PI / 2, 0, 0);
            var o = { t: t, hat: 'headband', hatColour: '#c8241e', wear: ['wristbands'], ll: 0.9, rl: 0.9, lk: 0.67, rk: 0.67,
                      spread: 0.12, nod: -0.1 };
            o.aimL = PP.reach(lf, o, [p[0] + 1.05, by, p[2] - 1.6]);
            o.aimR = PP.reach(lf, o, [p[0] - 1.05, by, p[2] - 1.6]);
            person(pen, lf, o);
          }
          pen.part(frame([p[0], by, p[2] - 1.6], 0, 1), 'box', [0, 0, 0], [6.0, 0.2, 0.2], CHROME, { m: 'metal' });
          [-2.6, 2.6].forEach(function (x) { pen.part(frame([p[0] + x, by, p[2] - 1.6], 0, 1), 'cyl', [0, 0, 0], [1.4, 0.4, 1.4], '#2a2a2a', { rz: Math.PI / 2 }); });
        }
      };
    });

    // ------------------------------------------------ the hose tower
    Rigs.register('fire_hoses', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          for (var i = 0; i < 6; i++) {
            var x = spec.p[0] - 5 + i * 2.0, z = spec.p[2] + (i % 2 ? 1.2 : -1.2);
            var len = 22 + (i % 3) * 5, sway = Math.sin(t * 0.6 + i) * 0.05;
            var top = [x, spec.p[1], z], bottom = [x + Math.sin(sway) * len, spec.p[1] - len, z + Math.cos(t * 0.5 + i) * 0.4];
            pen.rod(top, bottom, 0.6, i % 2 ? '#e8dcc0' : '#d8c8a0');
            pen.part(frame(bottom, 0, 1), 'cyl', [0, -0.4, 0], [0.7, 0.8, 0.7], CHROME, { m: 'metal' });
            var k = (t * 1.1 + i * 0.3) % 1;
            pen.part(frame([bottom[0], bottom[1] - 1 - k * 10, bottom[2]], 0, 1), 'sph', [0, 0, 0], [0.18, 0.3, 0.18], '#9ad0f0', { m: 'glass', a: 0.8 });
          }
        }
      };
    });

    // ------------------------------------------------ the roof bell, the siren, the beacons
    Rigs.register('fire_bell', function (spec, ctx) {
      var swing = 0, rang = -1;
      return {
        radius: 80,
        update: function (dt, t) {
          var ph = twistNow(ctx);
          swing = approach(swing, ph === 'warn' ? 1 : 0, 3, dt);
          if (ph === 'warn') {
            var n = Math.floor(t / 0.6);
            if (n !== rang) { rang = n; sound(ctx, 'pp_fire_bong', spec.p, 0.8); }
          }
        },
        draw: function (pen, t) {
          var a = swing * Math.sin(t * 10.5) * 0.8;
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], a, 0, 0);
          pen.part(f, 'box', [0, -0.3, 0], [0.3, 0.6, 0.3], '#3a3a3a');
          pen.part(f, 'bell', [0, -2.6, 0], [2.6, 2.4, 2.6], '#d0a048', { m: 'metal' });
          pen.part(f, 'sph', [0, -2.9, 0], [0.6, 0.6, 0.6], '#8a6a2a', { m: 'metal' });
        }
      };
    });
    Rigs.register('fire_siren', function (spec, ctx) {
      var spin = 0, wailed = -1;
      return {
        radius: 80,
        update: function (dt, t) {
          var ph = twistNow(ctx);
          spin += dt * (ph === 'idle' ? 0 : 9);
          if (ph === 'on') {
            var n = Math.floor(t / 2.2);
            if (n !== wailed) { wailed = n; sound(ctx, 'pp_siren', spec.p, 0.7); }
          }
          this._on = ph !== 'idle';
        },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'cyl', [0, 3.0, 0], [0.4, 6.0, 0.4], '#5a5a62', { m: 'metal' });
          var h = child(f, [0, 6.6, 0], 0, spin, 0);
          pen.part(h, 'cyl', [0, 0, 0], [1.8, 1.4, 1.8], '#c8241e', { m: 'metal' });
          pen.part(h, 'cone', [0, 1.1, 0], [1.6, 0.8, 1.6], '#a01a14', { m: 'metal' });
          pen.part(h, 'box', [1.0, 0, 0], [0.3, 1.0, 1.0], this._on ? '#ff6a4a' : '#3a3a3a', { m: this._on ? 'neon' : 'metal' });
          pen.part(h, 'box', [-1.0, 0, 0], [0.3, 1.0, 1.0], this._on ? '#ff6a4a' : '#3a3a3a', { m: this._on ? 'neon' : 'metal' });
        }
      };
    });
    Rigs.register('fire_beacons', function (spec, ctx) {
      var spots = spec.spots_xz || [];
      return {
        radius: 60,
        draw: function (pen, t) {
          var on = twistNow(ctx) !== 'idle';
          for (var i = 0; i < spots.length; i++) {
            var f = frame([spots[i][0], spec.p[1], spots[i][1]], t * (on ? 6 : 0) + i, 1);
            pen.part(f, 'cyl', [0, 0, 0], [1.2, 0.8, 1.2], on ? '#ff2a2a' : '#7a1a14', { m: on ? 'neon' : 'plastic' });
            if (on) {
              var a = point(f, [0, -0.2, 0]), b = point(f, [0, -9, 9]);
              pen.rod(a, b, 4, '#ff4a3a', { m: 'neon', a: 0.12 });
            }
          }
        }
      };
    });

    // ------------------------------------------------ the deli's owner
    Rigs.register('fire_deli', function (spec, ctx) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var q = nearest(ctx, spec.p, 14, 4);
          var look = 0;
          if (q) look = Math.max(-1, Math.min(1, Math.atan2(q.p[0] - spec.p[0], q.p[2] - spec.p[2])));
          var f = frame(spec.p, spec.yaw || 0, 1);
          var M = MQ();
          if (M) {
            // behind his counter in his paper hat and apron, an eye on the
            // shop; a wave for whoever comes in
            var o = M.merge(M.idle(t, 7), { t: t, hat: 'paper', band: '#2a6a4a', kit: [{ k: 'apron', c: '#2a6a4a' }], turn: look * 0.85 });
            if (q && q.d < 8) { var wv = M.wave(t, -1); o.ra = wv.ra; o.rx = wv.rx; o.aimL = PP.handAt(1, 0.6, 1.25); }
            else { o.aimL = PP.handAt(1, 0.55, 1.25 + Math.sin(t * 2) * 0.05); o.aimR = PP.handAt(-1, -0.55, 1.25); o.hold = 'knife'; }
            person(pen, f, o);
          }
        }
      };
    });

    // ------------------------------------------------ the cable car
    Rigs.register('fire_cablecar', function (spec, ctx) {
      var pts = spec.route_path || [spec.p, spec.p], stop = spec.stop_p, clang = -1, waiting = 0, hold = 0, clock = 0;
      return {
        radius: 220,
        update: function (dt, t) {
          var q = stop ? nearest(ctx, stop, 7, 5) : null;
          waiting = q ? waiting + dt : 0;
          var at = pingpong(pts, clock, 7.0, 6.0);
          if (waiting > 1.5 && at.moving && at.back && Math.hypot(at.p[0] - pts[0][0], at.p[2] - pts[0][2]) < 30) hold = 1;
          if (hold > 0 && !at.moving) hold = 0;
          clock += dt * (hold > 0 ? 1.6 : 1.0);
          this._at = pingpong(pts, clock, 7.0, 6.0);
          var n = Math.floor(clock / 9);
          if (n !== clang) { clang = n; sound(ctx, 'pp_fire_clang', this._at.p, 0.6); }
        },
        draw: function (pen, t) {
          var at = this._at || pingpong(pts, 0, 7.0, 6.0);
          var yaw = at.yaw === null ? 0 : at.yaw;
          var f = frame(at.p, yaw, 1);
          var maroon = '#7a1a24', cream = '#f0e4c8';
          pen.part(f, 'box', [0, 1.0, 0], [6.0, 1.2, 20.0], '#2a2a2a');
          pen.part(f, 'box', [0, 3.0, 0], [6.6, 2.6, 20.0], maroon);
          pen.part(f, 'box', [0, 6.0, 0], [6.4, 3.4, 12.0], cream);
          pen.part(f, 'box', [0, 6.0, 0], [6.5, 2.0, 11.6], '#9ac8e0', { m: 'glass', a: 0.6 });
          pen.part(f, 'box', [0, 8.0, 0], [6.8, 0.6, 20.4], maroon);
          pen.part(f, 'box', [0, 8.6, 0], [5.4, 0.6, 18.0], '#3a3a3a');
          pen.part(f, 'box', [0, 3.0, 10.05], [5.6, 1.2, 0.1], '#f2c230');
          [[-2.2, 7], [2.2, 7], [-2.2, -7], [2.2, -7]].forEach(function (w) { pen.part(f, 'cyl', [w[0], 0.8, w[1]], [0.6, 1.6, 1.6], '#2a2a2a', { rz: Math.PI / 2 }); });
          // the passengers out on the running boards, each with a hand on a
          // grab pole, looking out at the view; the gripman at his lever
          var M = MQ();
          for (var i = 0; i < 4; i++) {
            var side = i % 2 ? 1 : -1, z = i < 2 ? 7.5 : -7.5;
            pen.part(f, 'cyl', [side * 3.4, 4.4, z + 0.9], [0.14, 5.6, 0.14], '#d0a048', { m: 'metal' });
            if (!M) continue;
            var g = child(f, [side * 3.7, 1.6, z], 0, side * Math.PI / 2, 0);
            var o = M.merge(M.idle(t, i * 3), { t: t, hat: ['sunhat', 'cap', 'bucket', 'beret'][i], hatColour: ['#e8d49a', '#2a6ab8', '#f2f0e8', '#c8342a'][i],
                                               kit: i % 2 ? ['sunnies'] : ['backpack'], turn: Math.sin(t * 0.4 + i) * 0.5 });
            // the hand on the car's side holds the pole; the other is free
            o[side > 0 ? 'aimL' : 'aimR'] = PP.reach(g, o, Rigs.point(f, [side * 3.4, 6.0, z + 0.9]));
            if (i === 0) { o.aimL = [0.2, 2.72, 1.4]; o.holdL = 'camera'; o.nod = 0; }
            else if (i === 3 && Math.sin(t * 0.7) > 0.4) { var wv = M.wave(t, -1); o.ra = wv.ra; o.rx = wv.rx; }
            person(pen, g, o);
          }
          var gm = child(f, [0, 1.6, 0], 0, 0, 0);
          pen.part(gm, 'box', [1.2, 2.6, 1.0], [0.2, 3.0, 0.2], '#8a6a44', { rx: 0.3 });
          if (M) {
            var go = M.merge(M.idle(t, 9), { t: t, hat: 'peaked', hatColour: '#2a2a3a', badge: '#d8b84a', nod: 0.05 });
            var pull = at.moving ? 0 : 0.25;
            go.aimL = PP.reach(gm, go, Rigs.point(gm, [1.2, 4.0, 1.45 - pull]));
            go.aimR = PP.reach(gm, go, Rigs.point(gm, [1.15, 3.6, 1.35 - pull]));
            person(pen, gm, go);
          }
        }
      };
    });

    // ------------------------------------------------ kids in the hydrant's spray
    Rigs.register('fire_kids', function (spec, ctx) {
      var splashed = -1;
      return {
        radius: 50,
        draw: function (pen, t) {
          var p = spec.p;
          for (var d = 0; d < 26; d++) {
            var k = ((t * 1.2) + d / 26) % 1;
            var x = p[0] + 0.8 + k * 9, y = p[1] + 1.4 + Math.sin(k * Math.PI) * 4.5, z = p[2] + Math.sin(d * 2.3) * 0.6;
            pen.part(frame([x, y, z], 0, 1), 'sph', [0, 0, 0], [0.4, 0.4, 0.4], '#bfe6ff', { m: 'glass', a: 0.7 });
          }
          if (pen.near) {
            for (var r = 0; r < 2; r++) {
              var kk = (t * 0.8 + r * 0.5) % 1, s = 1 + kk * 4;
              pen.part(frame([p[0] + 9.4, p[1] + 0.05, p[2]], 0, 1), 'torus', [0, 0, 0], [s, 0.2, s], '#e8f6ff', { a: 0.5 * (1 - kk) });
            }
          }
          var n = Math.floor(t / 3.2);
          if (n !== splashed) { splashed = n; sound(ctx, 'pp_fire_splash', p, 0.4); }
          // three kids running back and forth through the spray, shrieking,
          // arms up as they go through it
          var M = MQ();
          for (var i = 0; M && i < 3; i++) {
            var lane = p[2] + (i - 1) * 3.0;
            var at = PP.tour([{ p: [p[0] + 2, p[1], lane], dwell: 0.7 }, { p: [p[0] + 16, p[1], lane], dwell: 0.7 }], t + i * 2.3, 3.6);
            var wet = at.p[0] > p[0] + 1 && at.p[0] < p[0] + 10;
            var o = at.moving ? M.run(at.s / 5.15 * TAU, 0.7) : M.merge(M.idle(t, i), M.walk(at.wait * 9, 0.2));
            o = M.merge(o, { t: t, scale: 0.78, hat: ['cap', 'bucket', 'sunhat'][i], hatColour: ['#f2c230', '#e85a7a', '#3ab0e8'][i],
                             kit: i === 1 ? ['sunnies'] : [] });
            if (wet || !at.moving) { o.la = -2.7 + Math.sin(t * 9 + i) * 0.2; o.ra = -2.7 - Math.sin(t * 9 + i) * 0.2; o.lx = 0.35; o.rx = 0.35; o.nod = -0.2; }
            person(pen, frame(at.p, at.yaw, 1), o);
          }
        }
      };
    });

    // ------------------------------------------------ hoops in the upper yard
    Rigs.register('fire_hoops', function (spec, ctx) {
      var swished = -1;
      return {
        radius: 50,
        draw: function (pen, t) {
          var p = spec.p, k = t % 6, n = Math.floor(t / 6);
          var hoop = [p[0], p[1] + 9.8, p[2] - 7.4];
          var sp = [p[0] + Math.sin(n * 2.1) * 6, p[1], p[2] + 6];
          var shooter = frame(sp, Math.PI + Math.sin(n * 2.1) * 0.4, 1);
          var up = k > 2.2 && k < 2.8;
          var M = MQ();
          var ball, bounce = Math.abs(Math.sin(t * 4));
          var so = M ? crew(M.merge(M.idle(t, n), { t: t, hat: 'headband', hatColour: '#2a4a8a', wear: ['braces', 'wristbands'] })) : null;
          if (k < 2.2) {
            // dribbling: the ball between the hand and the ground
            ball = Rigs.point(shooter, [-0.95, 0.55 + bounce * 2.0, 1.25]);
            if (so) { so.aimR = PP.reach(shooter, so, [ball[0], ball[1] + 0.6, ball[2]]); so.lean = 0.12; so.nod = 0.2; so.ll = -0.2; so.rl = 0.15; }
          } else if (k < 3.6) {
            var u = Math.min(1, (k - 2.2) / 1.2), from = point(shooter, [0, 7.2, 0.6]);
            ball = [from[0] + (hoop[0] - from[0]) * u, from[1] + (hoop[1] + 0.6 - from[1]) * u + Math.sin(u * Math.PI) * 5, from[2] + (hoop[2] - from[2]) * u];
            if (u >= 1 && swished !== n) { swished = n; sound(ctx, 'pp_fire_swish', hoop, 0.5); }
            if (so) {
              if (up) { so.aimL = [0.35, 4.0, 0.5]; so.aimR = [-0.35, 3.95, 0.55]; so.bob = Math.sin((k - 2.2) / 0.6 * Math.PI) * 0.6; so.nod = -0.35; }
              else so.nod = -0.3;
            }
          } else {
            var v = Math.min(1, (k - 3.6) / 1.0);
            ball = [hoop[0], hoop[1] - v * 9.2 + Math.abs(Math.sin(v * 9)) * (1 - v) * 2, hoop[2] + v * 2];
          }
          if (so) person(pen, shooter, so);
          pen.part(frame(ball, t * 4, 1), 'sph', [0, 0, 0], [1.1, 1.1, 1.1], '#e8742a');
          // his mate, guarding him, arms up
          if (M) {
            var gp = [sp[0] + 2.0, p[1], p[2] + 3.0], g = frame(gp, Math.atan2(sp[0] - gp[0], sp[2] - gp[2]), 1);
            var go = crew(M.merge(M.idle(t, n + 3), { t: t, backwards: true, spread: 0.15,
                                                       la: -2.4 + Math.sin(t * 5) * 0.3, ra: -2.4 - Math.sin(t * 5) * 0.3, lx: 0.35, rx: 0.35 }));
            go.bob = Math.abs(Math.sin(t * 2.5)) * 0.12;
            person(pen, g, go);
          }
        }
      };
    });

    // ------------------------------------------------ the drill tower
    Rigs.register('fire_drill', function (spec, ctx) {
      var half = spec.half || 11, top = spec.top || 30;
      return {
        radius: 70,
        draw: function (pen, t) {
          var p = spec.p;
          // a rappel down the south face, in bounds
          var k = (t % 14) / 14, y = p[1] + top - k * (top - 2) + Math.abs(Math.sin(k * 40)) * 0.6;
          var rz = p[2] + half + 1.2;
          pen.rod([p[0] - 4, p[1] + top + 1, p[2] + half - 0.5], [p[0] - 4, y + 5.2, rz], 0.14, '#e8742a');
          var M = MQ();
          // the rappeller: leaning back off the wall on the line, feet on
          // the wall, the guide hand up on the rope and the brake hand low
          var f = frame([p[0] - 4, y, p[2] + half + 0.78], Math.PI, 1);
          var g = child(f, [0, 0, 0], -0.45, 0, 0);
          if (M) {
            var ro = crew({ t: t, nod: 0.25, spread: 0.18, ll: -0.25, rl: -0.05, lk: 0.3 }, true);
            var rope = function (h) { return [p[0] - 4, y + h, rz - 0.2 + (h - 5.2) * 0.02]; };
            ro.aimL = PP.reach(g, ro, rope(4.8));
            ro.aimR = PP.reach(g, ro, [p[0] - 4.3, y + 2.2, rz + 0.9]);
            person(pen, g, ro);
          }
          // a ladder against the west face, one on it climbing up and back down
          var lx = p[0] - half - 1.6;
          pen.part(frame([lx, p[1], p[2] - 2], 0, 1), 'box', [0, 9, -1.1], [0.3, 18, 0.3], CHROME, { m: 'metal', rz: 0.08 });
          pen.part(frame([lx, p[1], p[2] - 2], 0, 1), 'box', [0, 9, 1.1], [0.3, 18, 0.3], CHROME, { m: 'metal', rz: 0.08 });
          for (var r = 0; r < 12; r++) pen.part(frame([lx + 0.05 * r * 0.1, p[1] + 1 + r * 1.5, p[2] - 2], 0, 1), 'box', [0, 0, 0], [0.2, 0.2, 2.4], CHROME, { m: 'metal' });
          if (M) {
            var cu = (t * 0.1) % 2, c = cu < 1 ? cu : 2 - cu, cy = p[1] + 1 + smooth(c) * 13.5;
            var h = frame([lx - 1.05, cy, p[2] - 2], Math.PI / 2, 1);
            climb(pen, h, cy - p[1] - 1, function (k) { return [lx - 0.05, p[1] + 1 + k * 1.5, p[2] - 2]; }, true, false, t);
          }
        }
      };
    });

    // ------------------------------------------------ the kitten up the tree
    Rigs.register('fire_kitten', function (spec, ctx) {
      var under = 0, rescue = -1, mewed = 0;
      return {
        radius: 40,
        update: function (dt, t) {
          var q = nearest(ctx, spec.p, 4.5, 5);
          under = q ? under + dt : 0;
          if (under > 3 && rescue < 0) { rescue = 0; under = 0; }
          if (rescue >= 0) { rescue += dt; if (rescue > 22) rescue = -1; }
          mewed -= dt;
          if (rescue < 0 && mewed <= 0) { mewed = 5 + Math.random() * 4; sound(ctx, 'pp_fire_meow', [spec.p[0], spec.p[1] + 10, spec.p[2]], 0.5); }
        },
        draw: function (pen, t) {
          var p = spec.p, perch = [p[0] + 2.0, p[1] + 10.5, p[2] + 1.0];
          var kit = perch;
          if (rescue >= 0) {
            // the ladder up against the tree, a firefighter up it and down with the kitten
            pen.rod([p[0] + 6, p[1], p[2] + 1], [p[0] + 2.6, p[1] + 10, p[2] + 1], 0.3, CHROME, { m: 'metal' });
            var phase = rescue < 6 ? rescue / 6 : (rescue < 9 ? 1 : Math.max(0, 1 - (rescue - 9) / 6));
            var fy = p[1] + phase * 7.5, fx = p[0] + 6 - phase * 3.0;
            var f = frame([fx + 1.0, fy, p[2] + 1], -Math.PI / 2, 1);
            var M = MQ();
            if (M) {
              // up the ladder (rung by rung, the stride going with the
              // climb), the kitten held to the chest coming down
              var fr = climb(pen, f, fy - p[1], function (k) {
                var hh = k * 1.5 + 0.6, u = hh / 10;
                return [p[0] + 6 - 3.4 * u, p[1] + hh, p[2] + 1];
              }, rescue <= 6 || (rescue > 9 && phase > 0), rescue > 6, t);
              if (rescue > 6 && fr) kit = Rigs.point(fr.hand.r, [0.55, -0.6, 0.35]);
            }
            if (rescue > 15) {
              kit = [p[0] + 6 + (rescue - 15) * 2, p[1], p[2] + 3];
              heart(pen, [p[0] + 6, p[1] + 7.5 + (rescue - 15) * 0.5, p[2] + 1], 1, '#ff5a8a', Math.max(0, 1 - (rescue - 15) / 7));
            }
          }
          var g = frame(kit, rescue > 15 ? Math.PI / 2 : 0.4, 0.55);
          var orange = '#e8943a';
          pen.part(g, 'sph', [0, 0.75, -0.2], [0.9, 1.3, 1.2], orange);
          var head = child(g, [0, 1.55, 0.25], 0, Math.sin(t * 1.3) * 0.3, 0);
          pen.part(head, 'sph', [0, 0, 0], [0.7, 0.62, 0.62], orange);
          pen.part(head, 'cone', [-0.2, 0.36, 0], [0.24, 0.34, 0.16], orange);
          pen.part(head, 'cone', [0.2, 0.36, 0], [0.24, 0.34, 0.16], orange);
          pen.part(head, 'sph', [-0.14, 0.06, 0.28], [0.12, 0.14, 0.06], '#2a8a3a');
          pen.part(head, 'sph', [0.14, 0.06, 0.28], [0.12, 0.14, 0.06], '#2a8a3a');
          pen.part(child(g, [0, 0.4, -0.75], -0.8, Math.sin(t * 3) * 0.5, 0), 'box', [0, 0, -0.5], [0.16, 0.16, 1.0], orange);
        }
      };
    });

    // ------------------------------------------------ the bay
    Rigs.register('fire_sailboats', function (spec, ctx) {
      var n = spec.n || 6, horned = -1;
      return {
        radius: 500,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var period = 160 + i * 23, k = ((t + i * 41) % period) / period;
            var x = spec.p[0] - 400 + k * 800, z = spec.p[2] + (i - n / 2) * 26 + Math.sin(t * 0.1 + i) * 6;
            var f = frame([x, spec.p[1], z], Math.PI / 2, 1);
            var heel = 0.12 + Math.sin(t * 0.8 + i) * 0.04;
            pen.part(f, 'box', [0, 0.4, 0], [3.0, 1.4, 12.0], i % 3 ? '#f4f4f4' : '#2a4a8a');
            var m = child(f, [0, 1.0, 0.4], 0, 0, heel);
            pen.part(m, 'box', [0, 6.0, 0], [0.3, 12.0, 0.3], '#c8c8c8');
            pen.part(m, 'wedge', [0, 6.0, -2.4], [0.1, 10.0, 4.6], i % 2 ? '#f8f8f4' : '#f2c230');
            pen.part(m, 'wedge', [0, 5.0, 2.2], [0.1, 8.0, 3.6], '#f8f8f4', { ry: Math.PI });
          }
          // the ferry, crossing the other way
          var fk = (t % 220) / 220, fx = spec.p[0] + 400 - fk * 800;
          var fe = frame([fx, spec.p[1], spec.p[2] - 60], -Math.PI / 2, 1);
          pen.part(fe, 'box', [0, 1.2, 0], [12.0, 3.0, 40.0], '#f4f4f4');
          pen.part(fe, 'box', [0, 4.4, 0], [10.0, 3.4, 30.0], '#e8e4dc');
          pen.part(fe, 'box', [0, 4.4, 0], [10.1, 1.4, 28.0], '#3a5a7a', { m: 'glass', a: 0.7 });
          pen.part(fe, 'box', [0, 7.0, 4.0], [3.0, 3.0, 3.0], '#2a6a4a');
          var pass = Math.floor(t / 220);
          if (fk > 0.48 && fk < 0.52 && horned !== pass) { horned = pass; sound(ctx, 'pp_fire_horn', [fx, 10, spec.p[2]], 0.6); }
        }
      };
    });
    Rigs.register('fire_bridge', function (spec) {
      var span = spec.span || 400;
      return {
        radius: 400,
        draw: function (pen, t) {
          for (var i = 0; i < 14; i++) {
            var dir = i % 2 ? 1 : -1, k = ((t * 0.04 * (1 + (i % 3) * 0.2) + i / 14) % 1);
            var x = spec.p[0] - span / 2 + (dir > 0 ? k : 1 - k) * span;
            var f = frame([x, spec.p[1] + 0.6, spec.p[2] + dir * 3], 0, 1);
            pen.part(f, 'box', [0, 0, 0], [5.0, 1.6, 2.2], ['#c8342a', '#f4f4f4', '#2a4ab8', '#2a2a2a', '#f2c230'][i % 5]);
            pen.part(f, 'box', [dir * 2.6, 0, 0], [0.1, 0.4, 1.6], dir > 0 ? '#fff4c8' : '#ff3a2a', { m: 'neon' });
          }
        }
      };
    });
    Rigs.register('fire_seals', function (spec, ctx) {
      var barked = 0;
      return {
        radius: 300,
        update: function (dt) {
          barked -= dt;
          if (barked <= 0) { barked = 4 + Math.random() * 5; sound(ctx, 'pp_fire_seal', spec.p, 0.5); }
        },
        draw: function (pen, t) {
          var p = spec.p, bob = Math.sin(t * 0.8) * 0.2;
          var f = frame([p[0], p[1] + bob, p[2]], 0.3, 1);
          pen.part(f, 'box', [0, 0.3, 0], [16.0, 0.8, 10.0], '#8a6a44', { dec: 'planks' });
          for (var i = 0; i < 6; i++) {
            var sx = -6 + i * 2.4, sz = (i % 2 ? 2 : -2), up = Math.max(0, Math.sin(t * 1.5 + i * 1.7)) * 0.6;
            var g = frame(point(f, [sx, 0.7, sz]), i * 0.7, 1);
            pen.part(g, 'sph', [0, 0.6, 0], [1.4, 1.2, 3.4], '#5a4a3a');
            pen.part(child(g, [0, 1.0, 1.4], -up, 0, 0), 'sph', [0, 0.6, 0.2], [0.9, 1.0, 1.0], '#5a4a3a');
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

    function houses(ctx, d) {
      // painted houses climbing the hill on either side, the bay behind
      d.houses.forEach(function (h) {
        ctx.fillStyle = h.c;
        ctx.fillRect(h.x, h.y, h.w, h.h);
        ctx.beginPath(); ctx.moveTo(h.x - 6, h.y); ctx.lineTo(h.x + h.w / 2, h.y - h.w * 0.4); ctx.lineTo(h.x + h.w + 6, h.y); ctx.closePath();
        ctx.fillStyle = '#5a5a62'; ctx.fill();
        ctx.fillStyle = h.t;
        ctx.fillRect(h.x, h.y + 6, h.w, 6); ctx.fillRect(h.x, h.y + h.h * 0.5, h.w, 5);
        ctx.fillStyle = '#3a4a5a';
        ctx.fillRect(h.x + h.w * 0.15, h.y + 20, h.w * 0.25, h.h * 0.25);
        ctx.fillRect(h.x + h.w * 0.6, h.y + 20, h.w * 0.25, h.h * 0.25);
      });
    }

    function station(ctx, t, d, doors) {
      var x0 = 470, x1 = 1130, y0 = 250, y1 = 700;
      ctx.fillStyle = '#a8402e'; ctx.fillRect(x0, y0, x1 - x0, y1 - y0);
      ctx.fillStyle = 'rgba(0,0,0,0.12)';
      for (var r = 0; r < 26; r++) ctx.fillRect(x0, y0 + r * 18, x1 - x0, 2);
      ctx.fillStyle = '#d8d0c0';
      ctx.fillRect(x0 - 10, y0 - 14, x1 - x0 + 20, 18); ctx.fillRect(x0 - 6, 430, x1 - x0 + 12, 10);
      // the upstairs windows
      for (var w = 0; w < 6; w++) {
        ctx.fillStyle = '#d8d0c0'; ctx.fillRect(x0 + 40 + w * 104, y0 + 40, 62, 90);
        ctx.fillStyle = '#5a7a9a'; ctx.fillRect(x0 + 46 + w * 104, y0 + 46, 50, 78);
      }
      // the three arched bays; the middle door rolls up
      for (var b = 0; b < 3; b++) {
        var bx = x0 + 60 + b * 200, bw = 140, by = 470;
        ctx.fillStyle = '#d8d0c0';
        ctx.beginPath(); ctx.moveTo(bx - 10, 700); ctx.lineTo(bx - 10, by); ctx.arc(bx + bw / 2, by, bw / 2 + 10, Math.PI, 0); ctx.lineTo(bx + bw + 10, 700); ctx.fill();
        ctx.fillStyle = '#1a1414';
        ctx.beginPath(); ctx.moveTo(bx, 700); ctx.lineTo(bx, by); ctx.arc(bx + bw / 2, by, bw / 2, Math.PI, 0); ctx.lineTo(bx + bw, 700); ctx.fill();
        var up = b === 1 ? doors : 0;
        ctx.fillStyle = '#c8241e';
        var dh = (700 - by + 20) * (1 - up);
        ctx.fillRect(bx, 700 - dh, bw, dh);
        ctx.fillStyle = 'rgba(0,0,0,0.25)';
        for (var s = 0; s < dh; s += 14) ctx.fillRect(bx, 700 - dh + s, bw, 3);
        if (b !== 1 || up < 1) {
          ctx.fillStyle = 'rgba(160,200,230,0.6)';
          for (var p = 0; p < 4; p++) if (700 - dh + 30 < 700) ctx.fillRect(bx + 10 + p * 32, 700 - dh + 24, 24, 16);
        }
      }
      // the station number in a medallion
      ctx.fillStyle = '#d8d0c0'; ctx.beginPath(); ctx.arc(800, 205, 40, 0, TAU); ctx.fill();
      ctx.fillStyle = '#7e2e22'; ctx.font = 'bold 48px Georgia, serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('9', 800, 207);
      ctx.fillStyle = '#5a5a62';
      ctx.beginPath(); ctx.moveTo(x0 - 20, y0 - 14); ctx.lineTo(800, 150); ctx.lineTo(x1 + 20, y0 - 14); ctx.closePath(); ctx.fill();
      // the bell in its cupola, swinging
      var sw = Math.sin(t * 9) * 0.5 * seg(t, 0.2, 0.5) * (1 - seg(t, 2.4, 3.0));
      ctx.save(); ctx.translate(800, 110); ctx.rotate(sw);
      ctx.fillStyle = '#d0a048'; ctx.beginPath(); ctx.moveTo(-22, 26); ctx.quadraticCurveTo(-18, -6, 0, -8); ctx.quadraticCurveTo(18, -6, 22, 26); ctx.closePath(); ctx.fill();
      ctx.restore();
      ctx.fillStyle = '#d8d0c0'; ctx.fillRect(760, 70, 80, 12); ctx.fillRect(762, 82, 8, 56); ctx.fillRect(830, 82, 8, 56);
    }

    function engine(ctx, t, d) {
      // the engine rolling out of the middle bay and down at us
      var k = seg(t, 1.6, 4.4), s = lerp(0.45, 2.4, k * k), cx = 800 + Math.sin(k * 2) * 40, cy = lerp(640, 900, k * k);
      if (k <= 0) return;
      ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s);
      ctx.fillStyle = '#1a1a1a';
      ctx.fillRect(-120, -14, 50, 28); ctx.fillRect(70, -14, 50, 28);
      ctx.fillStyle = '#c8241e'; ctx.fillRect(-130, -150, 260, 140);
      ctx.fillStyle = '#9ad0e8'; ctx.fillRect(-110, -138, 220, 52);
      ctx.fillStyle = '#f4f4f4'; ctx.fillRect(-130, -78, 260, 10);
      ctx.fillStyle = '#d8dce2'; ctx.fillRect(-136, -22, 272, 16);
      ctx.fillStyle = '#2a2a2a';
      for (var g = 0; g < 9; g++) ctx.fillRect(-60 + g * 14, -64, 6, 36);
      // the crew in the cab, helmets on
      [-60, 60].forEach(function (hx) {
        ctx.fillStyle = '#f5cd30'; ctx.fillRect(hx - 16, -132, 32, 34);
        ctx.fillStyle = '#1a1a1a'; ctx.beginPath(); ctx.ellipse(hx, -136, 24, 10, 0, 0, TAU); ctx.fill();
      });
      var flip = Math.sin(t * 22) > 0;
      ctx.fillStyle = flip ? '#ff2a2a' : '#5a0a0a'; ctx.fillRect(-100, -170, 80, 20);
      ctx.fillStyle = flip ? '#5a0a0a' : '#ff2a2a'; ctx.fillRect(20, -170, 80, 20);
      ctx.fillStyle = '#fff4c8'; ctx.fillRect(-120, -60, 30, 22); ctx.fillRect(90, -60, 30, 22);
      ctx.restore();
      additive(ctx, function () {
        dot(ctx, flip ? '#ff3a2a' : '#ff8a6a', cx - 30 * s, cy - 160 * s, 120 * s, 0.4);
        dot(ctx, '#fff4c8', cx - 105 * s, cy - 50 * s, 90 * s, 0.5);
        dot(ctx, '#fff4c8', cx + 105 * s, cy - 50 * s, 90 * s, 0.5);
      });
      // the Dalmatian bounding alongside
      var dx = cx + 200 * s, dy = cy - 4 * s, ds = s * 0.6, run = Math.sin(t * 18);
      ctx.save(); ctx.translate(dx, dy); ctx.scale(ds, ds);
      ctx.fillStyle = '#f6f6f4';
      ctx.beginPath(); ctx.ellipse(0, -50, 60, 26, 0, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.ellipse(-62, -78, 22, 18, 0, 0, TAU); ctx.fill();
      ctx.fillRect(30 + run * 10, -36, 10, 36); ctx.fillRect(-40 - run * 10, -36, 10, 36);
      ctx.fillStyle = '#1a1a1a';
      [[-10, -56], [20, -44], [34, -60], [-30, -42], [-62, -82]].forEach(function (sp) { ctx.beginPath(); ctx.arc(sp[0], sp[1], 7, 0, TAU); ctx.fill(); });
      ctx.restore();
    }

    Intro.register('pp_firehouse', {
      name: NAME,
      tagline: 'When the bell goes down, get out of the road.',
      accent: ACCENT,
      cues: [[0.2, 'pp_firebell', 0.9], [1.4, 'pp_fire_bark', 0.6], [1.8, 'pp_siren', 0.8], [3.4, 'pp_siren', 0.8],
             [4.3, 'pp_fire_horn', 0.9], [4.4, 'pp_thud', 0.8]],
      shakes: [[4.4, 6, 0.4]],
      tagY: 640, tagAt: 4.9,
      setup: function (r) {
        var d = { houses: [], clouds: [], gulls: [], boats: [] };
        var cols = [['#e88a9a', '#f4f0e8'], ['#6ab0c8', '#f4ecd8'], ['#f2c85a', '#2a4a6a'], ['#9ac86a', '#f4f0e8'],
                    ['#c88ad8', '#f4e8a0'], ['#f4a85a', '#3a5a8a'], ['#7ac8b8', '#e85a6a']];
        for (var i = 0; i < 7; i++) {
          var c = cols[i % cols.length];
          d.houses.push({ x: 20 + i * 64, y: 360 + i * 34, w: 62, h: 360, c: c[0], t: c[1] });
          var c2 = cols[(i + 3) % cols.length];
          d.houses.push({ x: 1520 - i * 64 - 62, y: 360 + i * 34, w: 62, h: 360, c: c2[0], t: c2[1] });
        }
        for (var k = 0; k < 6; k++) d.clouds.push({ x: between(r, 0, VW), y: between(r, 40, 200), w: between(r, 160, 320), v: between(r, 10, 30) });
        for (var g = 0; g < 5; g++) d.gulls.push({ x: between(r, 0, VW), y: between(r, 80, 260), v: between(r, 40, 90), p: between(r, 0, 6) });
        for (var b = 0; b < 4; b++) d.boats.push({ x: between(r, 0, VW), v: between(r, 8, 20), s: between(r, 0.6, 1.1) });
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#3a78d0'); sky.addColorStop(0.5, '#9ac8ec'); sky.addColorStop(1, '#e8f0f4');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        additive(ctx, function () { dot(ctx, '#fff6d8', 1380, 120, 220, 0.5); });
        d.clouds.forEach(function (c) {
          var x = (c.x + t * c.v) % (VW + 400) - 200;
          ctx.fillStyle = 'rgba(255,255,255,0.85)';
          ctx.beginPath(); ctx.ellipse(x, c.y, c.w / 2, c.w / 7, 0, 0, TAU); ctx.fill();
          ctx.beginPath(); ctx.ellipse(x + c.w * 0.2, c.y - c.w * 0.08, c.w / 4, c.w / 8, 0, 0, TAU); ctx.fill();
        });
        // the bay, the red bridge far off, a sail or two
        ctx.fillStyle = '#3a6a9a'; ctx.fillRect(0, 300, VW, 120);
        ctx.strokeStyle = '#c8402a'; ctx.lineWidth = 6;
        ctx.beginPath(); ctx.moveTo(80, 330); ctx.lineTo(560, 330); ctx.stroke();
        ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(200, 330); ctx.lineTo(200, 220); ctx.moveTo(440, 330); ctx.lineTo(440, 220); ctx.stroke();
        ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(80, 320); ctx.quadraticCurveTo(200, 210, 320, 312); ctx.quadraticCurveTo(440, 210, 560, 320); ctx.stroke();
        d.boats.forEach(function (b) {
          var x = (b.x + t * b.v) % VW;
          ctx.fillStyle = '#f4f4f4'; ctx.beginPath(); ctx.moveTo(x, 360); ctx.lineTo(x, 360 - 46 * b.s); ctx.lineTo(x + 26 * b.s, 360); ctx.fill();
        });
        d.gulls.forEach(function (g) {
          var x = (g.x + t * g.v) % (VW + 100), y = g.y + Math.sin(t * 2 + g.p) * 10, f = Math.sin(t * 8 + g.p) * 8;
          ctx.strokeStyle = '#f4f4f4'; ctx.lineWidth = 3;
          ctx.beginPath(); ctx.moveTo(x - 16, y - f); ctx.quadraticCurveTo(x - 6, y - 8, x, y); ctx.quadraticCurveTo(x + 6, y - 8, x + 16, y - f); ctx.stroke();
        });
        houses(ctx, d);
        // the hill street running down to us
        ctx.fillStyle = '#4a4a50';
        ctx.beginPath(); ctx.moveTo(560, 700); ctx.lineTo(1040, 700); ctx.lineTo(1400, VH); ctx.lineTo(200, VH); ctx.closePath(); ctx.fill();
        ctx.fillStyle = '#f2c230';
        for (var s = 0; s < 6; s++) { var yy = 712 + s * 32; ctx.fillRect(796 - s * 2, yy, 8 + s * 4, 16 + s * 3); }
        station(ctx, t, d, seg(t, 0.8, 1.7));
        // the bay's red light spilling out of the open door
        additive(ctx, function () { dot(ctx, '#ff3a2a', 800, 610, 160 * seg(t, 1.0, 1.6), 0.25 + 0.15 * Math.sin(t * 20)); });
        engine(ctx, t, d);
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase();
        // a brass plaque drops on its chains and swings to rest
        var drop = outBack(seg(t, 4.3, 5.0), 1.6);
        if (drop <= 0) return;
        var y = lerp(-200, 240, drop), sw = Math.sin(t * 6) * 0.06 * (1 - seg(t, 5.0, 6.0));
        ctx.save(); ctx.translate(800, y); ctx.rotate(sw);
        ctx.strokeStyle = '#5a4a2a'; ctx.lineWidth = 4;
        ctx.beginPath(); ctx.moveTo(-380, -90); ctx.lineTo(-300, -260); ctx.moveTo(380, -90); ctx.lineTo(300, -260); ctx.stroke();
        var w = 900, h = 170;
        var g = ctx.createLinearGradient(0, -h / 2, 0, h / 2);
        g.addColorStop(0, '#f2d878'); g.addColorStop(0.5, '#c8962a'); g.addColorStop(1, '#8a6018');
        ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.fillRect(-w / 2 + 10, -h / 2 + 12, w, h);
        ctx.fillStyle = g; ctx.fillRect(-w / 2, -h / 2, w, h);
        ctx.strokeStyle = '#7a5418'; ctx.lineWidth = 6; ctx.strokeRect(-w / 2 + 12, -h / 2 + 12, w - 24, h - 24);
        ctx.fillStyle = '#7a5418';
        [[-w / 2 + 26, -h / 2 + 26], [w / 2 - 26, -h / 2 + 26], [-w / 2 + 26, h / 2 - 26], [w / 2 - 26, h / 2 - 26]].forEach(function (c) { ctx.beginPath(); ctx.arc(c[0], c[1], 7, 0, TAU); ctx.fill(); });
        var size = fitSize(ctx, name, 'bold #px Georgia, serif', 84, w - 140, 0.05);
        ctx.font = 'bold ' + size + 'px Georgia, serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = 'rgba(255,240,200,0.6)'; ctx.fillText(name, 2, 4);
        ctx.fillStyle = '#5a3a0a'; ctx.fillText(name, 0, 2);
        ctx.restore();
        additive(ctx, function () {
          var k = seg(t, 4.9, 5.6);
          if (k > 0 && k < 1) dot(ctx, '#fff8e0', 800 - 420 + k * 840, y - 40, 60, 0.6 * (1 - Math.abs(k - 0.5) * 2));
        });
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
    Thumbs.registerWorld('pp_firehouse', {
      sky: { top: '#3a78d0', horizon: '#d8e8f4', sun: [0.5, 0.7, 0.3], clouds: 0.4, tint: '#fff2d8' },
      camera: [[12, 9, 20], [-2, 4.5, -6], 52],
      build: function (parts, k) {
        k.box([0, -0.25, 0], [60, 0.5, 50], '#8a8a86');
        k.box([0, 12, -21], [60, 24, 1.2], '#e8dcc8');
        k.box([-29, 12, 0], [1.2, 24, 50], '#ddd0bc');
        k.box([0, 24.2, 0], [60, 0.4, 50], '#d8d0c0');
        // the engine, nose to us, lights going
        k.attach(-8, 0, -6, 0, [
          { t: 'box', p: [0, 1.0, 0], s: [6.4, 0.8, 16], c: '#2a2a2a' },
          { t: 'box', p: [0, 3.4, -2], s: [6.8, 4, 12], c: '#c8241e', m: 'metal' },
          { t: 'box', p: [0, 4.2, 6.2], s: [6.8, 5.6, 4.4], c: '#c8241e', m: 'metal' },
          { t: 'box', p: [0, 5.6, 8.42], s: [6, 2.2, 0.1], c: '#9ad0e8', m: 'glass' },
          { t: 'box', p: [0, 2.6, 8.45], s: [6.9, 0.5, 0.1], c: '#f4f4f4' },
          { t: 'box', p: [0, 1.6, 8.6], s: [6.8, 1, 0.5], c: '#d8dce2', m: 'metal' },
          { t: 'box', p: [-1.6, 7.25, 6.6], s: [2.6, 0.5, 0.9], c: '#ff2a2a', m: 'neon' },
          { t: 'box', p: [1.6, 7.25, 6.6], s: [2.6, 0.5, 0.9], c: '#ff8a7a', m: 'neon' },
          { t: 'box', p: [0, 5.7, -2], s: [3.4, 0.3, 13], c: '#d8dce2', m: 'metal' },
          { t: 'cyl', p: [-3.0, 1.3, 5.6], s: [2.6, 1.0, 2.6], c: '#1a1a1a', r: [0, 0, Math.PI / 2] },
          { t: 'cyl', p: [3.0, 1.3, 5.6], s: [2.6, 1.0, 2.6], c: '#1a1a1a', r: [0, 0, Math.PI / 2] }]);
        // the brass pole, turnout gear on its pegs, a hydrant with eyes
        k.shape('cyl', [6, 12, -12], [0.5, 24, 0.5], '#d0a048', { m: 'metal' });
        [-18, -14, -10].forEach(function (x) {
          k.attach(x, 0, -19.6, 0, [{ t: 'box', p: [0, 2.1, 0.2], s: [1.8, 1.4, 1.0], c: '#c8a050' },
                                    { t: 'box', p: [0, 3.8, 0.15], s: [2.2, 2.4, 1.1], c: '#c8a050' },
                                    { t: 'box', p: [0, 4.1, 0.72], s: [2.22, 0.24, 0.02], c: '#e8f0a0' },
                                    { t: 'sph', p: [0, 5.5, 0.1], s: [1.3, 0.8, 1.2], c: '#1a1a1a' },
                                    { t: 'cyl', p: [-0.45, 0.7, 0.2], s: [0.8, 1.4, 0.8], c: '#1a1a1a' },
                                    { t: 'cyl', p: [0.45, 0.7, 0.2], s: [0.8, 1.4, 0.8], c: '#1a1a1a' }]);
        });
        k.attach(7, 0, 4, 0, [{ t: 'cyl', p: [0, 0.15, 0], s: [1.5, 0.3, 1.5], c: '#c8241e', m: 'metal' },
                              { t: 'cyl', p: [0, 1.2, 0], s: [1.0, 1.8, 1.0], c: '#c8241e', m: 'metal' },
                              { t: 'sph', p: [0, 2.3, 0], s: [1.0, 0.7, 1.0], c: '#c8241e', m: 'metal' },
                              { t: 'box', p: [0.75, 1.5, 0], s: [0.3, 0.5, 0.5], c: '#d8dce2', m: 'metal' }].concat(eyes(1.6, 0.5, 0.3)));
        // the Dalmatian on her bed
        k.attach(2, 0, 7, 0.6, [{ t: 'cyl', p: [0, 0.3, 0], s: [4.4, 0.6, 3.4], c: '#8a2a24' },
                                { t: 'sph', p: [0, 1.2, 0], s: [1.2, 1.0, 2.4], c: '#f6f6f4' },
                                { t: 'sph', p: [0, 1.8, 1.3], s: [0.9, 0.85, 1.0], c: '#f6f6f4' },
                                { t: 'sph', p: [0.3, 1.5, -0.3], s: [0.34, 0.34, 0.34], c: '#1a1a1a' },
                                { t: 'sph', p: [-0.3, 1.4, 0.4], s: [0.34, 0.34, 0.34], c: '#1a1a1a' },
                                { t: 'box', p: [0.5, 1.8, 1.2], s: [0.12, 0.7, 0.5], c: '#1a1a1a' },
                                { t: 'box', p: [-0.5, 1.8, 1.2], s: [0.12, 0.7, 0.5], c: '#1a1a1a' }]);
        // a seeker by the pole; a firefighter in turnouts
        k.player(0, 9, 0.6, { anim: 'idle', time: 0.3, holding: POPPER, pitch: -0.25,
                              wear: [{ t: 'box', p: [0, 5.3, 0], s: [2.32, 0.5, 2.32], c: '#3a8ad8' }] });
        k.player(-14, 4, 0.3, { anim: 'idle', time: 0.7, holding: null,
                                wear: [{ t: 'box', p: [0, 3, 0], s: [2.2, 2.2, 1.2], c: '#c8a050' },
                                       { t: 'cyl', p: [0, 6.0, -0.1], s: [1.8, 0.14, 2.2], c: '#1a1a1a' },
                                       { t: 'sph', p: [0, 6.3, 0], s: [1.4, 1.0, 1.5], c: '#1a1a1a' }] });
      }
    });
  }
})(window);
