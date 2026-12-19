/* Harrowshire Faire -- Last Light's Renaissance faire: its sounds, its moving
   scenery, its arrival scene and its world-page picture
   (app/game/maps/lastlight/renfaire.py builds the place and names the rigs).

   What moves: the maypole's ribbons plaiting round it; two knights still
   riding their passes down the lists, lances splintering on every one; the
   banners and pennants on every tower, pavilion and gate; the portcullis
   rattling in its slot; the parade dragon's head, smoking at the nostrils
   and breathing fire for the fanfare; the trebuchet, which throws a flaming
   pumpkin at the pond every couple of minutes; the forge's fire, its hammer
   and its sparks; the puppets in their booth, walloping each other; the
   fool stuck in the stocks; the fortune teller's crystal ball; the sword in
   the stone, lit from above; a ghostly knight hopping its L-shaped way
   round the chess board; the mud show's mud; torches and braziers; bunting
   over the lanes; horses, sheep and goats; rooks round the castle; a juggler
   on the market cross that nobody hired; the dunk tank's seat; something in
   the end privy; the castle's salute cannon; the heralds' trumpets. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    GA.register('ll_renfaire_fanfare', function (vol) {
      // the heralds' fanfare off the royal box, and the castle's salute
      var notes = [[0, 392], [160, 392], [320, 392], [480, 523], [880, 392], [1040, 523], [1200, 659],
                   [1600, 784]];
      notes.forEach(function (n, i) {
        this.later(n[0], function () {
          var long = i === notes.length - 1 ? 0.9 : 0.18;
          this.tone({ type: 'sawtooth', freq: n[1], dur: long, gain: 0.06 * vol });
          this.tone({ type: 'sawtooth', freq: n[1] * 1.5, dur: long, gain: 0.03 * vol });
          this.tone({ type: 'square', freq: n[1] / 2, dur: long, gain: 0.02 * vol });
        });
      }, this);
      this.later(2700, function () {
        this.tone({ type: 'sine', freq: 70, freqEnd: 30, dur: 1.2, gain: 0.24 * vol });
        this.noise({ filter: 'lowpass', freq: 900, freqEnd: 120, dur: 1.3, gain: 0.2 * vol });
      });
    });
    GA.register('ll_renfaire_clash', function (vol) {
      this.noise({ filter: 'highpass', freq: 1800, dur: 0.12, gain: 0.16 * vol });
      this.tone({ type: 'square', freq: 220, freqEnd: 90, dur: 0.14, gain: 0.08 * vol });
      this.later(90, function () { this.noise({ filter: 'bandpass', freq: 900, dur: 0.35, gain: 0.08 * vol }); });
    });
    GA.register('ll_renfaire_hooves', function (vol) {
      for (var i = 0; i < 8; i++) {
        this.later(i * 140 + (i % 2) * 40, function () {
          this.noise({ filter: 'lowpass', freq: 380, freqEnd: 140, dur: 0.07, gain: 0.08 * vol });
        });
      }
    });
    GA.register('ll_renfaire_anvil', function (vol) {
      this.tone({ type: 'triangle', freq: 1760, freqEnd: 1700, dur: 0.5, gain: 0.05 * vol });
      this.tone({ type: 'sine', freq: 2900, dur: 0.25, gain: 0.025 * vol });
      this.noise({ filter: 'highpass', freq: 3000, dur: 0.05, gain: 0.05 * vol });
    });
    GA.register('ll_renfaire_trebuchet', function (vol) {
      this.tone({ type: 'sawtooth', freq: 120, freqEnd: 200, dur: 0.5, gain: 0.04 * vol });
      this.later(300, function () { this.noise({ filter: 'bandpass', freq: 600, freqEnd: 1400, dur: 0.8, gain: 0.05 * vol }); });
    });
    GA.register('ll_renfaire_cannon', function (vol) {
      this.tone({ type: 'sine', freq: 64, freqEnd: 28, dur: 1.1, gain: 0.26 * vol });
      this.noise({ filter: 'lowpass', freq: 1100, freqEnd: 100, dur: 1.2, gain: 0.22 * vol });
    });
    GA.register('ll_renfaire_lute', function (vol) {
      [392, 494, 587, 494, 440, 392, 330, 392].forEach(function (f, i) {
        this.later(i * 190, function () {
          this.tone({ type: 'triangle', freq: f, freqEnd: f * 0.995, dur: 0.35, gain: 0.04 * vol });
          this.tone({ type: 'sine', freq: f * 2, dur: 0.15, gain: 0.012 * vol });
        });
      }, this);
    });
    GA.register('ll_renfaire_splash', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1600, freqEnd: 240, dur: 0.8, gain: 0.14 * vol });
    });
    GA.register('ll_renfaire_knock', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 200, function () { this.tone({ type: 'square', freq: 130, freqEnd: 80, dur: 0.08, gain: 0.1 * vol }); });
      }
    });
    GA.register('ll_renfaire_creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 210, freqEnd: 160, dur: 0.6, gain: 0.03 * vol });
      this.later(500, function () { this.tone({ type: 'sawtooth', freq: 180, freqEnd: 230, dur: 0.5, gain: 0.025 * vol }); });
    });
    GA.register('ll_renfaire_squeal', function (vol) {
      this.tone({ type: 'square', freq: 1400, freqEnd: 2600, dur: 0.18, gain: 0.05 * vol });
      this.later(160, function () { this.noise({ filter: 'bandpass', freq: 700, freqEnd: 300, dur: 0.4, gain: 0.1 * vol }); });
    });
    GA.register('ll_renfaire_thunk', function (vol) {
      this.tone({ type: 'triangle', freq: 180, freqEnd: 90, dur: 0.12, gain: 0.12 * vol });
      this.noise({ filter: 'lowpass', freq: 900, dur: 0.08, gain: 0.08 * vol });
    });
    GA.register('ll_renfaire_groan', function (vol) {
      this.tone({ type: 'sawtooth', freq: 150, freqEnd: 95, dur: 1.0, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 300, dur: 0.9, gain: 0.03 * vol });
    });
  }

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var hash = Rigs.hash, wander = Rigs.wander, clamp = Rigs.clamp, approach = Rigs.approach;
    var RED = '#c42b2a', BLUE = '#2a5ab8', GOLD = '#e8b83a', WHITE = '#f4f2ea', GREEN = '#2a8a4a';
    var LURE = 16;

    function viewerNear(ctx, p, d) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[2] - p[2]) < d);
    }
    function anyoneNear(ctx, p, d) {
      var list = ctx.players ? ctx.players() : [];
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos;
        if (q && Math.hypot(q[0] - p[0], q[2] - p[2]) < d) return true;
      }
      return false;
    }

    /* A knight on a blocky horse, ``f`` at the horse's feet facing +z;
       ``gallop`` the stride phase, ``lance`` lowered 0..1.  The knight is
       one of the maps' mannequins (static/js/game/mannequin.js, through
       LastLightFolk in last_light_rigs.js): a great helm crested in his
       colour (look.c), his surcoat, a kite shield on the left arm and the
       lance in the right hand -- held up, or couched under the arm and laid
       across the horse's neck at the man coming the other way on his left.
       He sits a saddle, his legs down round the horse's broad barrel. */
    function knight(pen, f, t, gallop, look, lance, unhorsed) {
      var colour = look.c;
      var bob = Math.abs(Math.sin(gallop)) * 0.5;
      var body = child(f, [0, 3.6 + bob, 0], Math.sin(gallop * 2) * 0.05, 0, 0);
      pen.part(body, 'box', [0, 0, 0], [3.0, 2.6, 7.0], colour);
      pen.part(body, 'box', [0, -0.6, 0], [3.1, 1.4, 7.1], WHITE, { a: 0.9 });
      var neck = child(body, [0, 1.2, 3.0], -0.5 + Math.sin(gallop) * 0.1, 0, 0);
      pen.part(neck, 'box', [0, 1.2, 0.6], [1.6, 3.2, 2.0], '#6a4a2a');
      pen.part(neck, 'box', [0, 2.6, 1.8], [1.4, 1.4, 2.6], '#6a4a2a');
      for (var l = 0; l < 4; l++) {
        var lx = l % 2 ? 1.0 : -1.0, lz = l < 2 ? 2.6 : -2.6;
        var swing = Math.sin(gallop + (l === 0 || l === 3 ? 0 : Math.PI)) * 0.6;
        pen.part(child(body, [lx, -1.2, lz], swing, 0, 0), 'box', [0, -1.4, 0], [0.7, 2.8, 0.7], '#5a3a22');
      }
      pen.part(body, 'box', [0, 0.4, -3.8], [0.4, 0.4, 2.0], '#3a2a1a', { rx: 0.6 + Math.sin(t * 6) * 0.2 });
      // the saddle (empty, with its stirrups hanging, once he is down)
      pen.part(body, 'box', [0, 1.48, -0.4], [1.9, 0.36, 2.4], '#4a2e18');
      if (unhorsed > 0) return;
      var M = global.Mannequin, F = global.LastLightFolk;
      if (!M || !F) return;
      var o = { sit: 'astride', spread: 1.0, ll: 0.1, rl: 0.1, t: t, bob: -bob * 0.25,
                lean: 0.08 + lance * 0.12, nod: -0.06 - lance * 0.1, hat: F.HATS.helm, band: look.plume || colour,
                aimL: [0.45, 0.25, 1.55], aimR: [-0.8, 0.4 - lance * 0.1, 1.35 + lance * 0.15] };
      // the lance: up, or laid across to the left at the other rider
      o.hold = function (pen2, h) {
        var g = child(h, [0, 0, 0], -1.25 + lance * 1.3, lance * 0.13, 0);
        pen2.part(g, 'box', [0, 0, 3.75], [0.36, 0.36, 10.5], WHITE);
        pen2.part(g, 'box', [0, 0, 8.3], [0.4, 0.4, 0.8], colour);
        pen2.part(g, 'cone', [0, 0, 0.6], [1.1, 0.9, 1.1], colour, { rx: Math.PI / 2 });
      };
      var fr = F.person(pen, child(body, [0, 1.66, -0.4], 0, 0, 0), o);
      if (!fr) return;
      F.wear.tabard(pen, fr, colour, look.cross);
      // the kite shield on the left forearm, its face out to the side
      var sh = child(fr.arm.l, [0.62, -1.25, 0.1], 0, Math.PI / 2, 0);
      M.place(pen, sh, 'shield', [0, 0, 0], [1.7, 2.1, 1.2], colour, null);
      if (look.cross && pen.near) {
        pen.part(sh, 'box', [0, 0.1, 0.1], [0.2, 1.4, 0.05], look.cross);
        pen.part(sh, 'box', [0, 0.35, 0.1], [1.0, 0.2, 0.05], look.cross);
      }
    }

    /* The maypole: ribbons from the crown to a ring of dancers' anchors,
       winding and unwinding round it (faster when a wave is cleared), and
       the crown of flowers turning at the top. */
    Rigs.register('renfaire_maypole', function (spec) {
      var top = spec.p, n = spec.n || 12, R = spec.r || 12, base = spec.base !== undefined ? spec.base : top[1] - 30;
      var COLS = ['#c42b2a', '#f4f2ea', '#2a5ab8', '#e8b83a', '#2a8a4a', '#c86ae8'];
      var st = { clear: -100 };
      return {
        radius: 60,
        event: function (kind) { if (kind === 'cleared') st.clear = Rigs.clock(); },
        draw: function (pen, t) {
          var fast = t - st.clear < 12 ? 1.0 : 0.25;
          var turn = t * fast;
          for (var i = 0; i < n; i++) {
            var dir = i % 2 ? 1 : -1;
            var a = i / n * TAU + dir * turn;
            var foot = [top[0] + Math.cos(a) * R, base + 2.6, top[2] + Math.sin(a) * R];
            var mid = [top[0] + Math.cos(a - dir * 0.6) * R * 0.45, (top[1] + base) / 2 + 4, top[2] + Math.sin(a - dir * 0.6) * R * 0.45];
            pen.rod([top[0], top[1] - 1, top[2]], mid, 0.35, COLS[i % COLS.length], {}, 'box');
            pen.rod(mid, foot, 0.35, COLS[i % COLS.length], {}, 'box');
            pen.part(frame(foot, a), 'box', [0, -0.4, 0], [0.6, 0.8, 0.6], COLS[(i + 2) % COLS.length]);
          }
          var crown = frame([top[0], top[1] - 0.6, top[2]], t * 0.4);
          for (var k = 0; k < 10; k++) {
            var b2 = k / 10 * TAU;
            pen.part(crown, 'sph', [Math.cos(b2) * 1.9, 0, Math.sin(b2) * 1.9], [0.8, 0.8, 0.8], COLS[k % COLS.length]);
          }
        }
      };
    });

    /* The joust: two knights at the ends of the tilt, one in red, one in
       blue (his surcoat has gone black at the edges: the Black Knight).
       They charge, lances drop, the lances meet and splinter, they ride
       through, wheel and walk back to their ends, and go again.  Each rides
       with the tilt on his left, so his lance crosses his horse's neck at
       the other; when the Black Knight is unhorsed he lands on his back in
       the sand on his own side of it, legs going.  The gallop's stride is
       wound on as it goes, so it never jumps as the pace changes. */
    var LOOKS = [{ c: RED, cross: WHITE, plume: WHITE }, { c: '#2a2a3a', cross: '#5a5a6a', plume: '#2a2a3a' }];
    Rigs.register('renfaire_joust', function (spec) {
      var x0 = spec.x0, x1 = spec.x1, y = spec.p[1], z = spec.p[2], lane = spec.lane || 5;
      var CYC = 26, CHARGE = 5;
      var st = { heard: -1, clang: -1, gallop: [0, 0], last: null };
      return {
        radius: (x1 - x0) / 2 + 40,
        update: function (dt, t, ctx) {
          var cyc = Math.floor(t / CYC), u = t - cyc * CYC;
          if (u > 1 && u < 1.2 && st.heard !== cyc && ctx.sound && viewerNear(ctx, spec.p, 140)) {
            st.heard = cyc;
            ctx.sound('ll_renfaire_hooves', spec.p, 0.8);
          }
          if (u > 1 + CHARGE / 2 && st.clang !== cyc && ctx.sound) {
            st.clang = cyc;
            if (viewerNear(ctx, spec.p, 200)) ctx.sound('ll_renfaire_clash', spec.p, 1.0);
          }
        },
        draw: function (pen, t) {
          var cyc = Math.floor(t / CYC), u = t - cyc * CYC;
          var dt = st.last === null ? 0 : clamp(t - st.last, 0, 0.1);
          if (st.last === null) st.gallop = [t * 2, t * 2 + 1];
          st.last = t;
          var mid = (x0 + x1) / 2;
          for (var s = 0; s < 2; s++) {
            var sign = s ? -1 : 1, start = s ? x1 : x0, end = s ? x0 + 20 : x1 - 20;
            var x, yaw, rate, lance = 0, unhorsed = 0;
            if (u < 1) { x = start; yaw = sign > 0 ? Math.PI / 2 : -Math.PI / 2; rate = 2; }
            else if (u < 1 + CHARGE) {
              var k = (u - 1) / CHARGE, e = k * k * (3 - 2 * k);
              x = start + (end - start) * e;
              yaw = sign > 0 ? Math.PI / 2 : -Math.PI / 2;
              rate = 9;
              lance = Math.min(1, k * 3);
            } else if (u < 1 + CHARGE + 3) {
              x = end; yaw = (sign > 0 ? Math.PI / 2 : -Math.PI / 2) + (u - 1 - CHARGE) / 3 * Math.PI;
              rate = 4;
            } else {
              var k2 = (u - 4 - CHARGE) / (CYC - 4 - CHARGE);
              x = end + (start - end) * k2;
              yaw = sign > 0 ? -Math.PI / 2 : Math.PI / 2;
              rate = 3;
            }
            st.gallop[s] += rate * dt;
            if (s === 1 && hash(cyc) < 0.35 && u > 1 + CHARGE / 2 && u < 1 + CHARGE + 3) unhorsed = 1;
            // the tilt on each rider's left: the red to its north, the black to its south
            var zz = z + (s ? -lane : lane);
            knight(pen, frame([x, y, zz], yaw), t, st.gallop[s], LOOKS[s], lance, unhorsed);
            if (unhorsed) {
              // the Black Knight on his back in the sand, sliding to a stop
              var M = global.Mannequin, F = global.LastLightFolk;
              var since = u - 1 - CHARGE / 2, slide = Math.min(since, 1.2);
              var down = frame([mid - 4 - slide * 3.5, y, zz - 2.6], -Math.PI / 2 + 0.4);
              if (M && F) {
                var kick = Math.sin(t * 5), wave = Math.sin(t * 3.3);
                var o = { t: t, hat: F.HATS.helm, band: LOOKS[1].plume, nod: 0.3 + Math.sin(t * 1.7) * 0.1,
                          ll: -0.35 - Math.max(0, kick) * 0.6, lk: Math.max(0, kick) * 0.9,
                          rl: -0.35 - Math.max(0, -kick) * 0.6, rk: Math.max(0, -kick) * 0.9,
                          la: -0.3 + wave * 0.3, lx: 1.1, ra: -0.3 - wave * 0.3, rx: 1.1, spread: 0.18 };
                var fr = F.person(pen, child(down, [0, 0.62, 0], -Math.PI / 2, 0, 0), o);
                if (fr) F.wear.tabard(pen, fr, LOOKS[1].c, LOOKS[1].cross);
              }
            }
          }
          // the splinters where the lances meet
          var hit = u - (1 + CHARGE / 2);
          if (hit > 0 && hit < 1.4) {
            for (var i = 0; i < 12; i++) {
              var a = i / 12 * TAU, sp = 6 + hash(i + cyc) * 8;
              pen.part(frame([mid + Math.cos(a) * sp * hit, y + 6 + Math.sin(a) * sp * hit * 0.6 - hit * hit * 9,
                              z + Math.sin(a * 3) * sp * hit * 0.4], a + t * 6), 'box', [0, 0, 0], [0.3, 0.3, 1.6],
                       WHITE, { a: 1 - hit / 1.4 });
            }
          }
        }
      };
    });

    /* Banners and pennants on every staff in the faire. */
    Rigs.register('renfaire_banners', function (spec) {
      var pts = spec.points || [], cols = spec.colours || [];
      return {
        radius: 400,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i];
            if (pen.away(p) > 420) continue;
            var col = cols[i % Math.max(1, cols.length)] || RED;
            var n = pen.near ? 6 : 3;
            for (var k = 0; k < n; k++) {
              var u = (k + 0.5) / n;
              var wave = Math.sin(t * 4.4 + k * 0.9 + i) * 0.7 * u;
              var h = 2.4 * (1 - u * 0.75);
              pen.part(frame([p[0] + u * 6.0, p[1] - h / 2 - 0.2, p[2] + wave], 0), 'box', [0, 0, 0],
                       [6.0 / n + 0.05, h, 0.12], col, { ry: Math.cos(t * 4.4 + k) * 0.25 });
            }
            pen.part(frame(p, 0), 'box', [0, -1.2, 0], [0.25, 2.8, 0.25], '#4a3222');
          }
        }
      };
    });

    /* The portcullis in the castle gate: raised, rattling in its grooves,
       and dropping to half when a wave starts (it is plywood too). */
    Rigs.register('renfaire_portcullis', function (spec) {
      var p = spec.p, w = spec.w || 14, h = spec.h || 12;
      var st = { wave: -100, lift: 0.85 };
      return {
        radius: 30,
        event: function (kind) { if (kind === 'wave') st.wave = Rigs.clock(); },
        update: function (dt, t) {
          var want = t - st.wave < 8 ? 0.55 : 0.85;
          st.lift = approach(st.lift, want, t - st.wave < 1 ? 6 : 0.5, dt);
        },
        draw: function (pen, t) {
          // p is the top of the gateway: the grille shows below it and runs
          // up into its slot above
          var bottom = p[1] - h * (1 - st.lift) + Math.sin(t * 30) * 0.03;
          var top = p[1] + 0.2, len = top - bottom;
          if (len < 0.1) return;
          for (var k = 0; k <= 6; k++) {
            var x = p[0] - w / 2 + 1 + k * (w - 2) / 6;
            pen.part(frame([x, bottom + len / 2, p[2]], 0), 'box', [0, 0, 0], [0.5, len, 0.5], '#3a3a40', { m: 'metal' });
            pen.part(frame([x, bottom - 0.4, p[2]], 0), 'cone', [0, 0, 0], [0.7, 0.8, 0.7], '#3a3a40', { m: 'metal', rx: Math.PI });
          }
          for (var r = 0; r < 5; r++) {
            var ry = bottom + 1 + r * (h - 2) / 4;
            if (ry > top - 0.3) break;
            pen.part(frame([p[0], ry, p[2]], 0), 'box', [0, 0, 0], [w - 1, 0.5, 0.5], '#3a3a40', { m: 'metal' });
          }
        }
      };
    });

    /* The parade dragon's head on its long neck: swaying, the jaw working,
       smoke from the nostrils and the eyes alight; when the fanfare sounds
       it rears up and breathes fire over the King's Road. */
    Rigs.register('renfaire_dragon', function (spec) {
      var p = spec.p, yaw0 = spec.yaw || 0;
      var st = { lure: -100 };
      return {
        radius: 40,
        event: function (kind) { if (kind === 'lure' || kind === 'roar') st.lure = Rigs.clock(); },
        draw: function (pen, t) {
          var fire = t - st.lure < 6;
          var rear = fire ? Math.min(1, (t - st.lure) * 2) : 0;
          var f = child(frame(p, yaw0 + Math.sin(t * 0.4) * 0.4), [0, 0, 0], -0.2 - rear * 0.5 + Math.sin(t * 0.7) * 0.06, 0, 0);
          pen.part(f, 'box', [0, 2.2, 0], [3.0, 4.4, 3.0], '#3a8a3a');
          var head = child(f, [0, 4.6, 0.6], 0.2 + rear * 0.3, 0, 0);
          pen.part(head, 'box', [0, 0.6, 1.6], [3.6, 2.6, 5.0], '#3a8a3a');
          pen.part(head, 'box', [0, 1.9, 1.0], [3.0, 0.6, 3.4], '#2a6a2a');
          for (var side = -1; side <= 1; side += 2) {
            pen.part(head, 'cone', [side * 1.2, 2.6, -0.2], [0.8, 1.8, 0.8], '#e8c83a', { rx: -0.5 });
            pen.part(head, 'box', [side * 1.0, 1.4, 3.2], [0.6, 0.5, 0.2], fire ? '#ff3a1a' : '#ffd84a', { m: 'neon' });
          }
          var jaw = child(head, [0, -0.2, 0.0], 0.15 + Math.max(0, Math.sin(t * 1.3)) * 0.25 + rear * 0.4, 0, 0);
          pen.part(jaw, 'box', [0, -0.5, 1.8], [3.0, 0.8, 4.4], '#2a6a2a');
          for (var tk = -1; tk <= 1; tk += 2) pen.part(jaw, 'box', [tk * 1.0, 0.0, 3.6], [0.3, 0.5, 0.3], WHITE);
          var snout = point(head, [0, 1.0, 4.4]);
          for (var s = 0; s < 5; s++) {
            var u = (t * 0.6 + s / 5) % 1;
            pen.part(frame([snout[0], snout[1] + u * 5, snout[2] + u * 2], 0), 'sph', [0, 0, 0],
                     [0.6 + u * 2.4, 0.6 + u * 2.4, 0.6 + u * 2.4], '#d8d8d8', { a: 0.5 * (1 - u) });
          }
          if (fire) {
            var mouth = point(head, [0, 0.0, 4.6]);
            var aim = point(head, [0, -4, 20]);
            for (var fl = 0; fl < 8; fl++) {
              var q = (t * 2.4 + fl / 8) % 1;
              var at = [mouth[0] + (aim[0] - mouth[0]) * q, mouth[1] + (aim[1] - mouth[1]) * q, mouth[2] + (aim[2] - mouth[2]) * q];
              pen.part(frame(at, 0), 'sph', [0, 0, 0], [1 + q * 5, 1 + q * 5, 1 + q * 5], q < 0.4 ? '#ffe08a' : '#ff7a2a',
                       { m: 'neon', a: 0.85 * (1 - q) });
            }
          }
          // the wings on the float's back, beating slowly
          var wings = child(frame(p, yaw0), [0, -6, -16], 0, 0, 0);
          for (var w = -1; w <= 1; w += 2) {
            var wf = child(wings, [w * 2.0, 0, 0], 0, 0, w * (0.4 + Math.sin(t * 0.9) * 0.35));
            pen.part(wf, 'box', [w * 4.0, 0, 0], [8.0, 0.4, 7.0], '#5aaa4a');
            pen.part(wf, 'box', [w * 7.6, 0.2, -2.4], [0.4, 0.5, 8.0], '#2a6a2a');
          }
        }
      };
    });

    /* The trebuchet: the arm winds down, the counterweight drops, the sling
       whips round and a flaming pumpkin goes up over the greenwood to land in
       the pond with a splash -- every hundred seconds, and at the fanfare. */
    Rigs.register('renfaire_trebuchet', function (spec) {
      var p = spec.p, target = spec.target_p || [p[0] - 60, 0, p[2] - 60];
      var CYC = 100, st = { lure: -100, heard: -1, splashed: -1 };
      function phaseOf(t) {
        if (t - st.lure < 9) return t - st.lure;
        return (t % CYC) - (CYC - 9);
      }
      return {
        radius: 140,
        event: function (kind) { if (kind === 'lure') st.lure = Rigs.clock() + 1; },
        update: function (dt, t, ctx) {
          var u = phaseOf(t), tag = Math.floor((t - (t - st.lure < 9 ? st.lure : 0)) / CYC) + (t - st.lure < 9 ? 1e6 : 0);
          if (u > 3 && u < 3.2 && st.heard !== tag && ctx.sound) { st.heard = tag; ctx.sound('ll_renfaire_trebuchet', p, 0.9); }
          if (u > 6.2 && u < 6.4 && st.splashed !== tag && ctx.sound) { st.splashed = tag; ctx.sound('ll_renfaire_splash', target, 1.0); }
        },
        draw: function (pen, t) {
          var u = phaseOf(t);
          // the arm: cocked low at the back, swings over at u = 3..3.6
          var ang = u < 0 || u > 8 ? -0.9 : (u < 3 ? -0.9 - u * 0.05 : (u < 3.6 ? -1.05 + (u - 3) / 0.6 * 2.6 : 1.55 - (u - 3.6) * 0.2));
          var f = child(frame(p, Math.atan2(target[0] - p[0], target[2] - p[2])), [0, 0, 0], ang, 0, 0);
          pen.part(f, 'box', [0, 0, 4.0], [1.0, 1.0, 22.0], '#5a3a22');
          pen.part(f, 'box', [0, -2.4, -7.0], [4.0, 4.4, 4.0], '#4a4a50', { m: 'metal' });
          pen.part(f, 'cyl', [0, 0, 0], [1.6, 9.6, 1.6], '#3a2a1a', { rz: Math.PI / 2 });
          var tip = point(f, [0, 0, 15]);
          if (u < 3.4) {
            var pump = point(f, [0, -2.6, 15]);
            pen.rod(tip, pump, 0.2, '#8a7a5a');
            pen.part(frame(pump, 0), 'sph', [0, 0, 0], [2.2, 1.8, 2.2], '#e87a2a');
          }
          if (u >= 3.4 && u < 6.3) {
            var k = (u - 3.4) / 2.9;
            var at = [tip[0] + (target[0] - tip[0]) * k, tip[1] + (target[1] - tip[1]) * k + Math.sin(k * Math.PI) * 60,
                      tip[2] + (target[2] - tip[2]) * k];
            pen.part(frame(at, t * 5), 'sph', [0, 0, 0], [2.2, 1.8, 2.2], '#e87a2a');
            for (var fl = 0; fl < 5; fl++) {
              pen.part(frame([at[0] - (target[0] - tip[0]) * 0.012 * fl, at[1] + fl * 0.5, at[2] - (target[2] - tip[2]) * 0.012 * fl], 0),
                       'sph', [0, 0, 0], [1.4 - fl * 0.2, 1.4 - fl * 0.2, 1.4 - fl * 0.2], fl < 2 ? '#ffd84a' : '#ff7a2a',
                       { m: 'neon', a: 0.8 - fl * 0.14 });
            }
          }
          if (u >= 6.3 && u < 8.5) {
            var q = (u - 6.3) / 2.2;
            for (var s = 0; s < 10; s++) {
              var a = s / 10 * TAU;
              pen.part(frame([target[0] + Math.cos(a) * q * 6, target[1] + 1 + Math.sin(q * Math.PI) * (3 + (s % 3) * 2),
                              target[2] + Math.sin(a) * q * 6], 0), 'sph', [0, 0, 0], [0.8, 1.2, 0.8], '#cfe6f2', { a: 1 - q });
            }
            pen.part(frame([target[0], target[1] + 0.05, target[2]], 0), 'cyl', [0, 0, 0], [2 + q * 14, 0.08, 2 + q * 14],
                     '#e8f2f6', { a: 0.5 * (1 - q) });
          }
        }
      };
    });

    /* The forge: the smith nobody can see swings his hammer on the anvil,
       sparks fly off it; the bellows breathe on the fire. */
    Rigs.register('renfaire_forge', function (spec) {
      var anvil = spec.anvil_p || spec.p, st = { heard: 0 };
      return {
        radius: 30,
        update: function (dt, t, ctx) {
          var beat = Math.floor(t * 1.4);
          if (beat !== st.heard && ctx.sound && viewerNear(ctx, anvil, 50)) { st.heard = beat; ctx.sound('ll_renfaire_anvil', anvil, 0.7); }
        },
        draw: function (pen, t) {
          var ph = (t * 1.4) % 1;
          var swing = ph < 0.3 ? -1.2 + ph / 0.3 * 1.6 : 0.4 - (ph - 0.3) / 0.7 * 1.6;
          var hf = child(frame([anvil[0] - 1.6, anvil[1] + 2.6, anvil[2]], Math.PI / 2), [0, 0, 0], swing, 0, 0);
          pen.part(hf, 'box', [0, 0, 1.4], [0.3, 0.3, 2.8], '#6a4a2a');
          pen.part(hf, 'box', [0, 0, 2.8], [0.9, 0.9, 1.5], '#3a3a40', { m: 'metal' });
          pen.part(frame([anvil[0], anvil[1] + 0.2, anvil[2]], 0), 'box', [0, 0, 0], [1.6, 0.3, 0.6], '#ff8a3a', { m: 'neon' });
          if (ph < 0.25) {
            for (var s = 0; s < 8; s++) {
              var a = s / 8 * TAU, r = ph * 14;
              pen.part(frame([anvil[0] + Math.cos(a) * r, anvil[1] + 0.6 + Math.sin(ph * 12) * 1.4, anvil[2] + Math.sin(a) * r], 0),
                       'sph', [0, 0, 0], [0.2, 0.2, 0.2], '#ffd84a', { m: 'neon' });
            }
          }
          var glow = 0.6 + 0.4 * Math.sin(t * 3.3);
          pen.part(frame(spec.p, 0), 'box', [0, 0.2, 0], [4.2, 0.4, 3.0], '#ff6a1a', { m: 'neon', a: glow });
        }
      };
    });

    /* The puppet booth: two puppets in the window, one with a slapstick,
       the other ducking -- the oldest show at any faire. */
    Rigs.register('renfaire_puppets', function (spec) {
      var p = spec.p;
      return {
        radius: 20,
        draw: function (pen, t) {
          if (!pen.near) return;
          var ph = (t * 1.1) % 1;
          var hit = ph > 0.5 && ph < 0.6;
          var a = frame([p[0] - 2.2 + Math.sin(t * 1.1 * TAU) * 0.8, p[1] - 1.5 + Math.abs(Math.sin(t * 5)) * 0.6, p[2]], 0.3);
          pen.part(a, 'box', [0, 0, 0], [1.4, 2.0, 0.8], RED);
          pen.part(a, 'box', [0, 1.6, 0], [1.2, 1.2, 1.2], '#f2c8a8');
          pen.part(a, 'cone', [0, 2.6, 0], [1.2, 1.2, 1.2], GOLD);
          pen.part(child(a, [0.8, 0.6, 0], 0, 0, -1.2 + Math.sin(ph * TAU) * 1.4), 'box', [0, 1.0, 0], [0.3, 2.2, 0.3], '#8a5a2a');
          var b2 = frame([p[0] + 2.2, p[1] - 1.5 - (hit ? 0.8 : 0) + Math.abs(Math.sin(t * 4 + 1)) * 0.4, p[2]], -0.3);
          pen.part(b2, 'box', [0, 0, 0], [1.4, 2.0, 0.8], BLUE);
          pen.part(b2, 'box', [0, 1.6, 0], [1.2, 1.2, 1.2], '#f2c8a8');
          pen.part(b2, 'box', [0, 2.4, 0], [1.4, 0.4, 1.4], '#3a3a3a');
        }
      };
    });

    /* The fool in the stocks: one of the infected, locked in by the neck and
       the wrists, wriggling -- and groaning at whoever comes close. */
    Rigs.register('renfaire_stocks', function (spec) {
      var p = spec.p, st = { groan: 0 };
      return {
        radius: 20,
        update: function (dt, t, ctx) {
          if (t - st.groan > 6 && ctx.sound && anyoneNear(ctx, p, 12)) { st.groan = t; ctx.sound('ll_renfaire_groan', p, 0.8); }
        },
        draw: function (pen, t) {
          var f = frame([p[0], p[1], p[2] + 1.4], Math.PI);
          var w = Math.sin(t * 3) * 0.2;
          pen.part(child(f, [0, 0, 0], 0.5, 0, w * 0.3), 'box', [0, 1.6, 0.4], [2.0, 3.2, 1.2], '#8a5a3a');
          pen.part(f, 'box', [-0.6, 0.6, 1.4], [0.8, 1.2, 2.6], '#3f63a8');
          pen.part(f, 'box', [0.6, 0.6, 1.4], [0.8, 1.2, 2.6], '#3f63a8');
          pen.part(frame([p[0], p[1] + 3.4, p[2] - 0.9], Math.PI + w), 'box', [0, 0, 0], [1.4, 1.4, 1.4], '#6fae55');
          pen.part(frame([p[0] - 1.8, p[1] + 3.4, p[2] - 0.9], w), 'box', [0, 0, 0], [0.7, 0.7, 0.7], '#6fae55');
          pen.part(frame([p[0] + 1.8, p[1] + 3.4, p[2] - 0.9], -w), 'box', [0, 0, 0], [0.7, 0.7, 0.7], '#6fae55');
          pen.part(frame([p[0], p[1] + 3.6, p[2] - 1.62], Math.PI), 'box', [0, 0, 0], [0.9, 0.2, 0.05], '#141414');
          pen.part(frame([p[0] + 0.3, p[1] + 4.0, p[2] - 0.7], 0), 'cone', [0, 0, 0], [0.9, 1.4, 0.9], RED, { rz: 0.3 });
        }
      };
    });

    /* The fortune teller's crystal ball: smoke turning in it, and when
       somebody steps up to the wagon it goes red. */
    Rigs.register('renfaire_crystal', function (spec) {
      var p = spec.p, st = { warn: 0 };
      return {
        radius: 20,
        update: function (dt, t, ctx) { st.warn = approach(st.warn, anyoneNear(ctx, p, 14) ? 1 : 0, 1.5, dt); },
        draw: function (pen, t) {
          var col = st.warn > 0.5 ? '#ff4a4a' : '#8a6aff';
          pen.part(frame(p, 0), 'sph', [0, 0, 0], [1.8, 1.8, 1.8], col, { m: 'neon', a: 0.45 });
          for (var k = 0; k < 4; k++) {
            var a = t * 1.3 + k * 1.6;
            pen.part(frame([p[0] + Math.cos(a) * 0.4, p[1] + Math.sin(t * 2 + k) * 0.3, p[2] + Math.sin(a) * 0.4], 0), 'sph',
                     [0, 0, 0], [0.5, 0.5, 0.5], '#f2f2ff', { m: 'neon', a: 0.4 });
          }
          pen.part(frame([p[0], p[1] - 1.1, p[2]], 0), 'cyl', [0, 0, 0], [1.4, 0.4, 1.4], '#c8a83a', { m: 'metal' });
        }
      };
    });

    /* The sword in the stone: a shaft of light comes down on it out of a
       clear sky, motes turning in the beam -- brighter the closer you get.
       (It does not come out.) */
    Rigs.register('renfaire_sword', function (spec) {
      var p = spec.p, st = { near: 0 };
      return {
        radius: 60,
        update: function (dt, t, ctx) { st.near = approach(st.near, anyoneNear(ctx, p, 18) ? 1 : 0, 1, dt); },
        draw: function (pen, t) {
          var a = 0.08 + st.near * 0.12 + Math.sin(t * 1.3) * 0.02;
          pen.part(frame([p[0], p[1] + 25, p[2]], 0), 'cyl', [0, 0, 0], [5, 50, 5], '#fff6c8', { m: 'neon', a: a });
          for (var k = 0; k < 8; k++) {
            var u = (t * 0.1 + k / 8) % 1;
            pen.part(frame([p[0] + Math.sin(k * 2.3 + t) * 2, p[1] - 4 + u * 30, p[2] + Math.cos(k * 1.7 + t) * 2], 0), 'sph',
                     [0, 0, 0], [0.3, 0.3, 0.3], '#fff2a8', { m: 'neon', a: 1 - u });
          }
          pen.part(frame([p[0], p[1] + 0.1, p[2]], 0), 'box', [0, 0, 0], [0.7, 0.7, 3.2], '#ffe8a0', { m: 'neon', a: 0.3 + st.near * 0.4 });
        }
      };
    });

    /* A ghost knight on the chess board: a pale chessman hopping its L from
       square to square, the game nobody else is playing. */
    Rigs.register('renfaire_ghost_knight', function (spec) {
      var area = spec.area, sq = (area[1] - area[0]) / 8, y = spec.p[1];
      var MOVES = [[1, 2], [2, 1], [2, -1], [1, -2], [-1, -2], [-2, -1], [-2, 1], [-1, 2]];
      function squareAt(n) {
        var i = 3, j = 3;
        for (var k = 0; k < n; k++) {
          var m = MOVES[Math.floor(hash(k * 7 + 3) * 8)];
          var ni = i + m[0], nj = j + m[1];
          if (ni < 0 || ni > 7 || nj < 0 || nj > 7) { ni = i - m[0]; nj = j - m[1]; }
          if (ni >= 0 && ni <= 7 && nj >= 0 && nj <= 7) { i = ni; j = nj; }
        }
        return [i, j];
      }
      var cache = { n: -1, from: null, to: null };
      return {
        radius: 60,
        draw: function (pen, t) {
          var n = Math.floor(t / 9) % 400, u = (t % 9) / 9;
          if (cache.n !== n) { cache.n = n; cache.from = squareAt(n); cache.to = squareAt(n + 1); }
          var a = cache.from, b2 = cache.to, k = u < 0.8 ? 0 : (u - 0.8) / 0.2;
          var x = area[0] + sq * (a[0] + 0.5 + (b2[0] - a[0]) * k), z = area[2] + sq * (a[1] + 0.5 + (b2[1] - a[1]) * k);
          var hop = Math.sin(k * Math.PI) * 6;
          var f = frame([x, y + hop, z], Math.atan2(b2[0] - a[0], b2[1] - a[1]));
          var col = '#cfeaff';
          pen.part(f, 'box', [0, 0.6, 0], [5.0, 1.2, 5.0], col, { m: 'neon', a: 0.3 });
          pen.part(f, 'box', [0, 4.2, 0], [3.0, 6.0, 3.6], col, { m: 'neon', a: 0.3 });
          pen.part(f, 'box', [0, 8.6, 1.4], [3.0, 2.8, 5.0], col, { m: 'neon', a: 0.3 });
          pen.part(f, 'box', [0, 10.6, -0.4], [1.2, 1.2, 1.4], col, { m: 'neon', a: 0.4 });
        }
      };
    });

    /* The mud show's pit: the mud heaving, bubbles coming up and popping. */
    Rigs.register('renfaire_mud', function (spec) {
      var area = spec.area, y = spec.p[1];
      return {
        radius: 50,
        draw: function (pen, t) {
          for (var i = 0; i < 12; i++) {
            var u = (t * (0.4 + hash(i) * 0.4) + hash(i * 3)) % 1;
            var x = area[0] + 4 + hash(i * 5 + Math.floor(t * 0.4 + hash(i * 3))) * (area[1] - area[0] - 8);
            var z = area[2] + 4 + hash(i * 7 + Math.floor(t * 0.4 + hash(i * 3))) * (area[3] - area[2] - 8);
            var s = u < 0.8 ? 0.4 + u * 1.6 : 1.7 + (u - 0.8) * 8;
            pen.part(frame([x, y + 0.05, z], 0), 'sph', [0, 0, 0], [s, s * 0.5, s], '#6a5038', { a: u < 0.8 ? 0.9 : 1 - (u - 0.8) * 5 });
          }
        }
      };
    });

    /* Torches and braziers along the lanes, the mead hall's hearth, the
       forge: tongues of flame and their sparks. */
    Rigs.register('renfaire_flames', function (spec) {
      var pts = (spec.points || []).slice();
      if (spec.hearth_p) pts.push(spec.hearth_p);
      return {
        radius: 400,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i];
            if (pen.away(p) > 260) continue;
            for (var k = 0; k < 4; k++) {
              var h = 1.4 + Math.sin(t * 9 + i * 2 + k * 1.7) * 0.5;
              pen.part(frame([p[0] + Math.sin(k * 2.1) * 0.3, p[1] + h / 2, p[2] + Math.cos(k * 1.7) * 0.3], 0), 'cone',
                       [0, 0, 0], [0.9, h, 0.9], k % 2 ? '#ff8a2a' : '#ffd84a', { m: 'neon', a: 0.85 });
            }
            if (!pen.near) continue;
            for (var e = 0; e < 3; e++) {
              var u = (t * 0.7 + e / 3 + i * 0.13) % 1;
              pen.part(frame([p[0] + Math.sin(e * 3 + t) * u, p[1] + 1 + u * 6, p[2] + Math.cos(e * 2 + t) * u], 0), 'box',
                       [0, 0, 0], [0.15, 0.15, 0.15], '#ffb84a', { m: 'neon', a: 1 - u });
            }
          }
        }
      };
    });

    /* Bunting across the lanes: strings of pennants in the faire's colours,
       sagging between the eaves and flapping. */
    Rigs.register('renfaire_bunting', function (spec) {
      var runs = spec.runs || [], h = spec.h || 12;
      var COLS = ['#c42b2a', '#f4f2ea', '#2a5ab8', '#e8b83a', '#2a8a4a'];
      return {
        radius: 400,
        draw: function (pen, t) {
          for (var r = 0; r < runs.length; r++) {
            var a = [runs[r][0], h, runs[r][1]], b2 = [runs[r][2], h, runs[r][3]];
            var mid = [(a[0] + b2[0]) / 2, h, (a[2] + b2[2]) / 2];
            if (pen.away(mid) > 300) continue;
            var len = Math.hypot(b2[0] - a[0], b2[2] - a[2]), n = Math.max(6, Math.round(len / 4));
            var yaw = Math.atan2(b2[0] - a[0], b2[2] - a[2]);
            var sag = Math.min(4, len * 0.04);
            var last = a;
            for (var i = 1; i <= n; i++) {
              var u = i / n;
              var pt = [a[0] + (b2[0] - a[0]) * u, h - Math.sin(u * Math.PI) * sag, a[2] + (b2[2] - a[2]) * u];
              pen.rod(last, pt, 0.08, '#e8e2d4');
              var c = [(last[0] + pt[0]) / 2, (last[1] + pt[1]) / 2, (last[2] + pt[2]) / 2];
              var f = child(frame(c, yaw), [0, 0, 0], 0, 0, Math.sin(t * 3 + i + r) * 0.35);
              pen.part(f, 'cone', [0, -0.8, 0], [1.3, 1.6, 0.12], COLS[(i + r) % COLS.length], { rx: Math.PI });
              last = pt;
            }
          }
        }
      };
    });

    Rigs.register('renfaire_horses', function (spec, ctx) {
      return global.Fauna.Herd(spec, ctx, { kind: 'horse', n: spec.n || 4, area: spec.area, margin: 4 });
    });
    Rigs.register('renfaire_flock', function (spec, ctx) {
      return global.Fauna.Herd(spec, ctx, { kind: 'sheep', n: spec.n || 6, area: spec.area, margin: 2 });
    });
    Rigs.register('renfaire_goats', function (spec, ctx) {
      return global.Fauna.Herd(spec, ctx, { kind: 'goat', n: spec.n || 4, area: spec.area, margin: 2 });
    });
    Rigs.register('renfaire_rooks', function (spec, ctx) {
      return global.Fauna.Flock(spec, ctx, { kind: 'crow', mode: 'soar', n: spec.n || 8, r: spec.r || 40 });
    });

    /* A juggler on the market cross that nobody booked: a mannequin
       (through LastLightFolk) in the cap and bells, pale and see-through --
       three balls up and round, the hands going under them -- who fades
       when anybody gets close. */
    Rigs.register('renfaire_jester', function (spec) {
      var p = spec.p, st = { show: 1, heard: 0 };
      return {
        radius: 30,
        update: function (dt, t, ctx) {
          st.show = approach(st.show, anyoneNear(ctx, p, 16) ? 0 : 1, 1.2, dt);
          if (st.show > 0.6 && t - st.heard > 4 && ctx.sound && viewerNear(ctx, p, 40)) { st.heard = t; ctx.sound('ll_renfaire_lute', p, 0.5); }
        },
        draw: function (pen, t) {
          if (st.show < 0.03) return;
          var a = 0.35 * st.show, f = frame(p, Math.sin(t * 0.3) * 0.5);
          var F = global.LastLightFolk, M = global.Mannequin;
          if (F && M) {
            // the hands each going round under the balls, half a turn apart
            var w = t * 1.3 * TAU;
            var o = M.merge(M.idle(t, 3), { t: t, hat: F.HATS.jester, ll: 0, rl: 0, nod: -0.32,
                                            aimR: [-0.62 + Math.cos(w) * 0.25, 0.75 + Math.sin(w) * 0.3, 1.55],
                                            aimL: [0.62 - Math.cos(w) * 0.25, 0.75 - Math.sin(w) * 0.3, 1.55],
                                            bob: Math.abs(Math.sin(w)) * 0.03 });
            F.person(F.ghost(pen, a), f, o);
          }
          // three balls in a cascade, from hand to hand over the head
          for (var k = 0; k < 3; k++) {
            var ph = (t * 1.3 + k / 3) % 1;
            var bx = Math.cos(ph * TAU) * 1.0, by = 3.0 + Math.sin(ph * Math.PI) * 3.2;
            pen.part(f, 'sph', [bx, by, 1.55], [0.5, 0.5, 0.5], ['#ff3a3a', '#3aff7a', '#3a8aff'][k], { m: 'neon', a: 0.8 * st.show });
          }
        }
      };
    });

    /* The dunk tank: the knave on his seat (one of the infected, in motley)
       jeering; now and then the target is hit by nobody, the seat drops and
       in he goes -- and climbs back up, still jeering. */
    Rigs.register('renfaire_dunk', function (spec) {
      // p is the seat's hinge on the post; the seat runs +x over the water
      var p = spec.p, target = spec.target_p || [p[0] + 16, p[1], p[2]], CYC = 37, st = { heard: -1 };
      var water = p[1] - 3.8;
      return {
        radius: 40,
        update: function (dt, t, ctx) {
          var n = Math.floor(t / CYC), u = t - n * CYC;
          if (u > 0.4 && u < 0.6 && st.heard !== n && ctx.sound && viewerNear(ctx, p, 60)) {
            st.heard = n;
            ctx.sound('ll_renfaire_splash', [p[0] + 6, water, p[2]], 0.8);
          }
        },
        draw: function (pen, t) {
          var u = t % CYC;
          var drop = u < 0.4 ? 0 : (u < 6 ? 1 : Math.max(0, 1 - (u - 6) / 1.5));
          var seat = child(frame(p, 0), [0, 0, 0], 0, 0, -drop * 1.2);
          pen.part(seat, 'box', [3.0, 0, 0], [6.0, 0.4, 3.0], '#f4f2ea');
          // the knave: on the seat, in the water, climbing back
          var inWater = u > 0.6 && u < 8.0, climbing = u >= 8.0 && u < 9.5;
          var kx = p[0] + 4.0, ky;
          if (inWater) ky = water - 2.2 + Math.abs(Math.sin(t * 2.2)) * 0.5;
          else if (climbing) ky = water - 2.2 + (u - 8.0) / 1.5 * (p[1] + 0.2 - water + 2.2);
          else ky = p[1] + 0.2;
          var kf = frame([kx, ky, p[2]], -Math.PI / 2 + Math.sin(t * 1.7) * 0.3);
          var flail = inWater ? Math.sin(t * 9) * 1.2 : Math.sin(t * 3) * 0.4;
          pen.part(kf, 'box', [0, 1.6, 0], [1.8, 2.4, 1.0], '#7a3aa8');
          pen.part(kf, 'box', [0, 0.4, 0.8], [1.6, 0.8, 1.8], '#e8b83a');
          pen.part(kf, 'box', [0, 3.5, 0], [1.4, 1.4, 1.4], '#6fae55');
          pen.part(kf, 'box', [0, 3.6, 0.71], [0.9, 0.18, 0.05], '#141414');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(child(kf, [s * 1.2, 2.6, 0], -1.4 + flail * s, 0, s * 0.3), 'box', [0, -1.0, 0], [0.6, 2.0, 0.6], '#6fae55');
            pen.part(kf, 'cone', [s * 0.6, 4.6, 0], [0.5, 1.4, 0.5], s < 0 ? '#c42b2a' : '#2a8a4a', { rz: -s * 0.6 });
          }
          // the target on its arm, struck
          var hit = u < 0.4 ? Math.sin(u / 0.4 * Math.PI) : 0;
          var tf = frame([target[0] - hit * 1.0, target[1], target[2]], 0);
          pen.part(tf, 'cyl', [0, 0, 0], [3.0, 0.4, 3.0], '#c42b2a', { rz: Math.PI / 2 });
          pen.part(tf, 'cyl', [-0.21, 0, 0], [1.6, 0.1, 1.6], '#f4f2ea', { rz: Math.PI / 2 });
          pen.part(tf, 'cyl', [-0.27, 0, 0], [0.7, 0.1, 0.7], '#ffd84a', { rz: Math.PI / 2, m: 'neon', a: 0.5 + hit * 0.5 });
          if (u > 0.4 && u < 2.4) {
            var q = (u - 0.4) / 2;
            for (var k = 0; k < 12; k++) {
              var a = k / 12 * TAU;
              pen.part(frame([kx + Math.cos(a) * q * 4.5, water + Math.sin(q * Math.PI) * 6, p[2] + Math.sin(a) * q * 4.5], 0),
                       'sph', [0, 0, 0], [0.7, 1.0, 0.7], '#cfe6f2', { a: 1 - q });
            }
          }
        }
      };
    });
    /* The end privy: occupied.  The door rattles and something knocks --
       louder if you knock back (stand there long enough). */
    Rigs.register('renfaire_privy', function (spec) {
      var p = spec.p, st = { knock: 0, rattle: 0 };
      return {
        radius: 20,
        update: function (dt, t, ctx) {
          var near = anyoneNear(ctx, p, 10);
          if (t - st.knock > (near ? 2.5 : 15) && ctx.sound && viewerNear(ctx, p, 40)) {
            st.knock = t; st.rattle = t;
            ctx.sound('ll_renfaire_knock', p, near ? 1.0 : 0.5);
          }
        },
        draw: function (pen, t) {
          var shake = t - st.rattle < 0.6 ? Math.sin(t * 60) * 0.12 : 0;
          var f = child(frame([p[0] - 2.4, p[1], p[2] + 0.1], 0), [0, 0, 0], 0, shake, 0);
          pen.part(f, 'box', [2.4, 3.6, 0], [4.6, 7.0, 0.2], '#2a5a8a');
          pen.part(f, 'box', [2.4, 6.0, 0.12], [0.9, 0.5, 0.06], '#f2d86a');
        }
      };
    });

    /* The salute cannon on the tower: a puff and a flash when a wave starts,
       a broadside of them when the fanfare sounds. */
    Rigs.register('renfaire_cannon', function (spec) {
      var p = spec.p, st = { at: -100, n: 0, heard: 0 };
      return {
        radius: 80,
        event: function (kind) {
          if (kind === 'wave') { st.at = Rigs.clock(); st.n = 1; st.heard = 0; }
          else if (kind === 'lure') { st.at = Rigs.clock() + 2.6; st.n = 3; st.heard = 0; }
        },
        update: function (dt, t, ctx) {
          var u = t - st.at, shot = Math.floor(u / 1.2);
          if (u >= 0 && shot < st.n && shot >= st.heard && ctx.sound) { st.heard = shot + 1; ctx.sound('ll_renfaire_cannon', p, 1.0); }
        },
        draw: function (pen, t) {
          var f = frame(p, Math.PI);
          var u = t - st.at, local = u >= 0 ? u % 1.2 : 9, recoil = u >= 0 && u < st.n * 1.2 && local < 0.3 ? (0.3 - local) * 2 : 0;
          pen.part(f, 'cyl', [0, 0.6, 1.4 - recoil], [1.2, 4.0, 1.2], '#2a2a2e', { m: 'metal', rx: Math.PI / 2 - 0.15 });
          pen.part(f, 'box', [0, 0, 0], [2.4, 0.8, 3.0], '#5a3a22');
          if (u >= 0 && u < st.n * 1.2 + 3) {
            var mouth = point(f, [0, 1.0, 3.6]);
            for (var s = 0; s < 6; s++) {
              var q = Math.min(1, local * 0.8 + s * 0.08);
              pen.part(frame([mouth[0], mouth[1] + q * 4, mouth[2] - q * 6], 0), 'sph', [0, 0, 0], [1 + q * 6, 1 + q * 5, 1 + q * 6],
                       q < 0.15 ? '#ffe08a' : '#d8d8d8', { m: q < 0.15 ? 'neon' : '', a: 0.6 * (1 - q) });
            }
          }
        }
      };
    });

    /* The heralds' trumpets on the royal box's rail: raised and blowing (the
       banners hanging off them swinging) while the fanfare sounds. */
    Rigs.register('renfaire_heralds', function (spec) {
      var p = spec.p, st = { lure: -100 };
      return {
        radius: 30,
        event: function (kind) { if (kind === 'lure') st.lure = Rigs.clock(); },
        draw: function (pen, t) {
          var up = t - st.lure < 5 ? 1 : 0;
          for (var s = -1; s <= 1; s += 2) {
            var f = child(frame([p[0] + s * 5, p[1] + 3.6, p[2] - 1.6], 0), [0, 0, 0], -0.2 - up * 0.5, s * 0.25, 0);
            pen.part(f, 'cyl', [0, 0, 2.6], [0.3, 5.2, 0.3], GOLD, { m: 'metal', rx: Math.PI / 2 });
            pen.part(f, 'cone', [0, 0, 5.4], [1.2, 1.0, 1.2], GOLD, { m: 'metal', rx: Math.PI / 2 });
            var bf = child(f, [0, -0.2, 3.0], -(-0.2 - up * 0.5) + Math.sin(t * 3 + s) * 0.08, 0, 0);
            pen.part(bf, 'box', [0, -1.2, 0], [0.1, 2.2, 2.4], s < 0 ? RED : BLUE);
            pen.part(bf, 'box', [0.06, -1.2, 0], [0.05, 0.9, 0.9], GOLD);
          }
        }
      };
    });

    /* Da Vinci's wondrous wheel: twin rims and their spokes turning slowly
       on the axle, four gondolas hanging plumb between them and swinging a
       little on their hooks. */
    Rigs.register('renfaire_davinci', function (spec) {
      var p = spec.p, R = spec.r || 11, n = spec.n || 4;
      var COLS = [RED, BLUE, GOLD, GREEN];
      var SEG = 16, chord = 2 * R * Math.sin(Math.PI / SEG) + 0.4, inR = R * Math.cos(Math.PI / SEG);
      return {
        radius: R + 40,
        draw: function (pen, t) {
          var ang = t * 0.2;
          var wheel = child(frame(p, 0), [0, 0, 0], 0, 0, ang);
          for (var side = -1; side <= 1; side += 2) {
            var rim = child(wheel, [0, 0, side * 2.6], 0, 0, 0);
            for (var k = 0; k < SEG; k++) {
              var a = (k + 0.5) / SEG * TAU;
              pen.part(child(rim, [Math.cos(a) * inR, Math.sin(a) * inR, 0], 0, 0, a + Math.PI / 2), 'box',
                       [0, 0, 0], [chord, 0.6, 0.6], '#6a4a2a');
            }
            for (var s = 0; s < 4; s++) {
              pen.part(child(rim, [0, 0, 0], 0, 0, s * Math.PI / 4), 'box', [0, 0, 0], [R * 2, 0.4, 0.4], '#5a3a22');
            }
          }
          for (var g = 0; g < n; g++) {
            var ga = ang + g / n * TAU;
            var gp = [p[0] + Math.cos(ga) * R, p[1] + Math.sin(ga) * R, p[2]];
            pen.part(frame(gp, 0), 'box', [0, 0, 0], [0.4, 0.4, 5.6], '#3a3a3a', { m: 'metal' });
            var gf = child(frame(gp, 0), [0, 0, 0], Math.sin(t * 1.1 + g * 1.7) * 0.06, 0, 0);
            pen.part(gf, 'box', [0, -1.2, 0], [0.3, 2.4, 0.3], '#3a3a3a', { m: 'metal' });
            pen.part(gf, 'box', [0, -3.4, 0], [3.4, 2.0, 3.0], COLS[g % 4]);
            pen.part(gf, 'box', [0, -2.3, 0], [3.6, 0.3, 3.2], GOLD);
            pen.part(gf, 'box', [0, -4.5, 0], [3.0, 0.3, 2.6], '#4a3222');
          }
          pen.part(frame(p, 0), 'cyl', [0, 0, 0], [3.0, 6.4, 3.0], GOLD, { rx: Math.PI / 2, m: 'metal' });
        }
      };
    });

    /* The beasts' carousel: unicorns, dragons and swans going round on their
       gilded poles, rising and falling, lamps winking round the canopy --
       and spinning up when a wave is beaten. */
    Rigs.register('renfaire_carousel', function (spec) {
      var p = spec.p, R = spec.r || 8, n = spec.n || 8;
      var COLS = ['#f4f2ea', '#e8b8d8', '#8ac8e8', '#e8c83a', '#c42b2a', '#2a8a4a'];
      var st = { clear: -100, spin: 0 };
      function unicorn(pen, f, col, t) {
        pen.part(f, 'box', [0, 0, 0], [1.4, 1.6, 3.4], col);
        var nk = child(f, [0, 0.9, 1.3], -0.5, 0, 0);
        pen.part(nk, 'box', [0, 0.8, 0], [1.0, 1.8, 1.0], col);
        pen.part(nk, 'box', [0, 1.6, 0.7], [0.9, 0.9, 1.6], col);
        pen.part(nk, 'cone', [0, 2.3, 1.2], [0.3, 1.4, 0.3], GOLD, { rx: 0.9, m: 'metal' });
        pen.part(nk, 'box', [0, 1.2, -0.6], [0.3, 2.0, 0.6], GOLD);
        for (var l = 0; l < 4; l++) {
          var lx = l % 2 ? 0.45 : -0.45, lz = l < 2 ? 1.2 : -1.2;
          pen.part(child(f, [lx, -0.7, lz], (l < 2 ? -0.6 : 0.5) + Math.sin(t * 2 + l) * 0.1, 0, 0), 'box', [0, -0.8, 0],
                   [0.4, 1.6, 0.4], col);
        }
        pen.part(child(f, [0, 0.3, -1.7], 0.8, 0, 0), 'box', [0, 0, -0.6], [0.3, 0.4, 1.4], GOLD);
        pen.part(f, 'box', [0, 0.85, 0], [1.5, 0.2, 1.6], RED);
      }
      function dragon(pen, f, col, t) {
        pen.part(f, 'box', [0, 0, 0], [1.6, 1.4, 3.6], '#3a8a3a');
        pen.part(f, 'box', [0, 0.9, 2.0], [1.2, 1.0, 1.8], '#3a8a3a');
        pen.part(f, 'box', [0, 0.6, 2.8], [0.9, 0.5, 1.0], '#2a6a2a');
        pen.part(f, 'box', [0, 0.1, -2.6], [0.6, 0.6, 2.4], '#2a6a2a');
        for (var s = -1; s <= 1; s += 2) {
          pen.part(child(f, [s * 0.8, 0.6, 0.2], 0, 0, s * (0.5 + Math.sin(t * 3) * 0.2)), 'box', [s * 1.2, 0, 0],
                   [2.4, 0.15, 1.6], '#5aaa4a');
          pen.part(f, 'cone', [s * 0.4, 1.6, 1.8], [0.3, 0.7, 0.3], GOLD, { rx: -0.4 });
        }
        pen.part(f, 'box', [0, 0.75, 0], [1.7, 0.2, 1.6], col);
      }
      function swan(pen, f, col) {
        pen.part(f, 'box', [0, 0, 0], [2.4, 1.4, 3.2], '#f4f2ea');
        pen.part(f, 'box', [0, 0.9, -0.6], [2.2, 0.6, 1.6], col);
        pen.part(f, 'box', [0, 1.4, 1.6], [0.5, 2.6, 0.5], '#f4f2ea');
        pen.part(f, 'box', [0, 2.7, 1.9], [0.6, 0.6, 1.0], '#f4f2ea');
        pen.part(f, 'box', [0, 2.6, 2.6], [0.3, 0.3, 0.6], '#e87a2a');
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.3, 0.4, -0.4], [0.2, 1.4, 2.4], '#e8e2d4');
      }
      return {
        radius: 70,
        event: function (kind) { if (kind === 'cleared') st.clear = Rigs.clock(); },
        update: function (dt, t) { st.spin += dt * (t - st.clear < 15 ? 0.9 : 0.3); },
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = st.spin + i / n * TAU;
            var bob = Math.sin(st.spin * 3 + i * 1.3) * 0.9;
            var x = p[0] + Math.cos(a) * R, z = p[2] + Math.sin(a) * R;
            pen.part(frame([x, p[1] + 7, z], 0), 'cyl', [0, 0, 0], [0.3, 14, 0.3], GOLD, { m: 'metal' });
            var f = frame([x, p[1] + 3.4 + bob, z], -a);
            var col = COLS[i % COLS.length];
            if (i % 3 === 0) unicorn(pen, f, col, t);
            else if (i % 3 === 1) dragon(pen, f, col, t);
            else swan(pen, f, col);
          }
          // lamps winking round the rim of the canopy
          if (!pen.near) return;
          for (var k = 0; k < 18; k++) {
            var b2 = k / 18 * TAU + st.spin * 0.25;
            var on = (Math.floor(t * 4) + k) % 3 !== 0;
            pen.part(frame([p[0] + Math.cos(b2) * 11.6, p[1] + 14.4, p[2] + Math.sin(b2) * 11.6], 0), 'sph', [0, 0, 0],
                     [0.5, 0.5, 0.5], on ? '#ffe8a8' : '#8a7a5a', { m: on ? 'neon' : '' });
          }
        }
      };
    });

    /* The quintain at the end of the tiltyard: the Saracen on his post with
       a shield on one arm and a sandbag on the other.  Every so often a lance
       nobody is holding strikes the shield and the arm whips round. */
    Rigs.register('renfaire_quintain', function (spec) {
      var p = spec.p, CYC = 14, st = { heard: -1 };
      return {
        radius: 40,
        update: function (dt, t, ctx) {
          var n = Math.floor(t / CYC), u = t - n * CYC;
          if (u < 0.25 && st.heard !== n && ctx.sound && viewerNear(ctx, p, 70)) { st.heard = n; ctx.sound('ll_renfaire_clash', p, 0.6); }
        },
        draw: function (pen, t) {
          var u = t % CYC;
          var spin = u < 3.2 ? (1 - Math.pow(1 - u / 3.2, 2)) * TAU * 2 : Math.sin((u - 3.2) * 3) * 0.06 * Math.max(0, 1 - (u - 3.2) / 3);
          var arm = frame([p[0], p[1] + 0.5, p[2]], Math.PI / 2 + spin);
          pen.part(arm, 'box', [0, 0, 0], [9.0, 0.5, 0.5], '#5a3a22');
          pen.part(arm, 'box', [4.6, 0, 0], [0.3, 3.2, 2.6], RED);
          pen.part(arm, 'box', [4.8, 0, 0], [0.1, 1.2, 1.2], GOLD);
          pen.rod(point(arm, [-4.4, 0, 0]), point(arm, [-4.4 - Math.sin(spin) * 0.6, -1.2, 0]), 0.1, '#3a2a1a');
          pen.part(arm, 'box', [-4.4 - Math.sin(spin) * 0.6, -2.4, 0], [1.4, 2.4, 1.4], '#c8b070');
          // the Saracen's head on the post: a turban, a painted scowl
          var head = frame([p[0], p[1] + 1.8, p[2]], Math.PI / 2 + spin * 0.15);
          pen.part(head, 'box', [0, 0, 0], [1.6, 1.8, 1.6], '#c8a070');
          pen.part(head, 'sph', [0, 1.2, 0], [2.0, 1.2, 2.0], '#f4f2ea');
          pen.part(head, 'box', [0.81, 0.1, 0], [0.05, 0.2, 1.0], '#1a1a1a');
          pen.part(head, 'box', [0.81, -0.4, 0], [0.05, 0.5, 0.6], '#1a1a1a');
          // the lance that hits it, nobody on the other end
          if (u < 0.6) {
            var k = u / 0.6;
            var tip = point(arm, [4.6, 0, 0]);
            pen.rod([tip[0] - 14 + k * 4, tip[1] - 0.6, tip[2]], [tip[0] - 0.4 - (1 - k) * 2, tip[1], tip[2]], 0.4, '#f4f2ea',
                    { a: 0.6 * (1 - k) }, 'box');
          }
        }
      };
    });

    /* The falcon off the falconer's knoll: up from its perch, out over the
       tiltyard in widening circles, a stoop at something in the grass, and
       home again to the perch to mantle. */
    Rigs.register('renfaire_falcon', function (spec) {
      var p = spec.p, R = spec.r || 34, CYC = 46;
      function at(s) {
        var r = R * Math.sin(Math.PI * s), th = s * TAU * 2.5;
        var y = p[1] + 26 * Math.sin(Math.PI * s) - 22 * Math.exp(-Math.pow((s - 0.62) / 0.035, 2));
        return [p[0] + Math.cos(th) * r - r * 0.0, Math.max(p[1] - 6, y), p[2] + Math.sin(th) * r];
      }
      function bird(pen, f, flap) {
        var col = '#6a5038';
        pen.part(f, 'box', [0, 0, 0], [0.8, 0.7, 1.8], col);
        pen.part(f, 'box', [0, 0.25, 1.1], [0.6, 0.6, 0.6], '#4a3a2a');
        pen.part(f, 'cone', [0, 0.15, 1.5], [0.25, 0.4, 0.25], '#e8c83a', { rx: Math.PI / 2 });
        pen.part(f, 'box', [0, 0, -1.3], [0.7, 0.15, 1.0], col);
        for (var s = -1; s <= 1; s += 2) {
          var w = child(f, [s * 0.4, 0.2, 0.1], 0, 0, s * flap);
          pen.part(w, 'box', [s * 1.4, 0, 0], [2.8, 0.12, 1.1], col);
        }
      }
      return {
        radius: R + 60,
        draw: function (pen, t) {
          var u = t % CYC, fly0 = 5, fly1 = CYC - 4;
          if (u < fly0 || u > fly1) {
            var mantle = (u > fly0 - 1.0 && u < fly0) ? Math.sin(t * 24) * 0.9 : 0.25;
            bird(pen, child(frame([p[0], p[1] + 0.9, p[2]], Math.sin(t * 0.4) * 0.8), [0, 0, 0], -1.1, 0, 0), mantle);
            return;
          }
          var s = (u - fly0) / (fly1 - fly0);
          var a = at(s), b2 = at(Math.min(1, s + 0.004));
          var yaw = Math.atan2(b2[0] - a[0], b2[2] - a[2]);
          var climb = Math.atan2(b2[1] - a[1], Math.hypot(b2[0] - a[0], b2[2] - a[2]) + 1e-4);
          var flap = Math.abs(climb) > 0.15 || s < 0.08 || s > 0.92 ? Math.sin(t * 16) * 0.9 : 0.15 + Math.sin(t * 2) * 0.1;
          bird(pen, child(frame(a, yaw), [0, 0, 0], -climb, 0, Math.sin(s * TAU * 2.5) * 0.3), flap);
        }
      };
    });

    /* The post mill: the whole body turning slowly on its post into the
       wind, the four sails going round on the front of it, the tail pole and
       its ladder sweeping round behind. */
    Rigs.register('renfaire_postmill', function (spec) {
      var p = spec.p;
      var st = { yaw: 0.6 };
      return {
        radius: 90,
        update: function (dt, t) { st.yaw = Rigs.approachAngle(st.yaw, 0.6 + wander(t * 0.02, 4) * 1.2, 0.05, dt); },
        draw: function (pen, t) {
          var body = frame(p, st.yaw);
          pen.part(body, 'box', [0, 5.0, 0], [9.0, 10.0, 11.0], '#e8e2d0');
          pen.part(body, 'box', [0, 10.6, 0], [9.6, 1.2, 11.8], '#5a4a3a');
          pen.part(body, 'box', [0, 11.8, 0], [7.0, 1.2, 11.8], '#5a4a3a');
          pen.part(body, 'box', [0, 13.0, 0], [4.0, 1.2, 11.8], '#5a4a3a');
          for (var k = 0; k < 5; k++) {
            pen.part(body, 'box', [4.52, 1.0 + k * 2.0, 0], [0.06, 0.2, 11.0], '#c8c0aa');
            pen.part(body, 'box', [-4.52, 1.0 + k * 2.0, 0], [0.06, 0.2, 11.0], '#c8c0aa');
          }
          pen.part(body, 'box', [0, 2.8, -5.55], [2.6, 5.0, 0.1], '#4a3222');
          pen.part(body, 'box', [0, 7.0, 5.55], [1.6, 1.6, 0.1], '#3a5a6a');
          // the tail pole and the ladder down to the hill
          var foot = point(body, [0, -8.6, -14.0]);
          pen.rod(point(body, [0, 1.0, -5.5]), foot, 0.6, '#4a3222', null, 'box');
          for (var r = 0; r < 2; r++) {
            var sx = r ? 1.1 : -1.1;
            pen.rod(point(body, [sx, 0.2, -5.5]), point(body, [sx, -8.6, -12.0]), 0.3, '#5a3a22', null, 'box');
          }
          for (var g = 1; g < 6; g++) {
            var q = g / 6;
            pen.rod(point(body, [-1.1, 0.2 - 8.8 * q, -5.5 - 6.5 * q]), point(body, [1.1, 0.2 - 8.8 * q, -5.5 - 6.5 * q]), 0.2,
                    '#5a3a22', null, 'box');
          }
          // the sails on the windshaft at the front
          var shaft = child(body, [0, 9.0, 6.0], 0, 0, 0);
          pen.part(shaft, 'cyl', [0, 0, 0], [1.6, 1.6, 1.6], '#3a2a1a', { rx: Math.PI / 2 });
          var hub = child(shaft, [0, 0, 0.8], 0, 0, t * 0.7);
          for (var s = 0; s < 4; s++) {
            var arm = child(hub, [0, 0, 0], 0, 0, s * Math.PI / 2);
            pen.part(arm, 'box', [0, 7.5, 0], [0.5, 15.0, 0.4], '#4a3222');
            pen.part(arm, 'box', [1.4, 8.8, 0.15], [2.4, 11.0, 0.1], '#f2ecd8', { a: 0.92 });
            for (var r2 = 0; r2 < 6; r2++) pen.part(arm, 'box', [1.4, 3.6 + r2 * 2.0, -0.05], [2.8, 0.15, 0.2], '#4a3222');
          }
        }
      };
    });

    /* Mother Grimm's cauldron: green brew heaving, bubbles rising and
       popping, a green steam going up, the fire licking round the pot. */
    Rigs.register('renfaire_cauldron', function (spec) {
      var p = spec.p, bar = spec.bar || p[1] + 2.6;
      return {
        radius: 50,
        draw: function (pen, t) {
          pen.part(frame([p[0], p[1] - 0.15, p[2]], 0), 'cyl', [0, 0, 0], [3.0, 0.2, 3.0], '#5aff6a',
                   { m: 'neon', a: 0.8 + Math.sin(t * 3) * 0.15 });
          for (var i = 0; i < 7; i++) {
            var u = (t * 0.8 + i / 7) % 1;
            var a = i * 2.4, r = 0.4 + (i % 3) * 0.35;
            var sz = 0.4 + u * 0.4;
            pen.part(frame([p[0] + Math.cos(a) * r, p[1] + u * 0.9, p[2] + Math.sin(a) * r], 0), 'sph', [0, 0, 0],
                     [sz, sz, sz], '#8aff7a', { m: 'neon', a: 0.8 * (1 - u) });
          }
          for (var s = 0; s < 5; s++) {
            var q = (t * 0.22 + s / 5) % 1;
            var sq = 0.8 + q * 2.4;
            pen.part(frame([p[0] + Math.sin(t * 0.5 + s) * q * 1.5, p[1] + 0.6 + q * 8, p[2] + Math.cos(t * 0.4 + s) * q * 1.5], 0),
                     'sph', [0, 0, 0], [sq, sq, sq], '#7ae88a', { a: 0.32 * (1 - q) });
          }
          pen.rod([p[0], bar, p[2]], [p[0], p[1] + 0.2, p[2]], 0.15, '#2a2a2a', { m: 'metal' });
          for (var k = 0; k < 6; k++) {
            var b2 = k / 6 * TAU + t * 0.3;
            var h = 1.2 + Math.sin(t * 9 + k * 2) * 0.4;
            pen.part(frame([p[0] + Math.cos(b2) * 1.9, 0.6 + h / 2, p[2] + Math.sin(b2) * 1.9], 0), 'cone', [0, 0, 0],
                     [0.8, h, 0.8], k % 2 ? '#ff8a2a' : '#ffd84a', { m: 'neon', a: 0.85 });
          }
        }
      };
    });

    /* Jack-o'-lanterns: carved pumpkins with candles in them, the grins
       flickering -- and going red when the infected come near. */
    Rigs.register('renfaire_pumpkins', function (spec) {
      var pts = spec.points || [];
      var st = { hot: [] };
      return {
        radius: 400,
        update: function (dt, t, ctx) {
          var zs = ctx.zombies ? ctx.zombies() : [];
          for (var i = 0; i < pts.length; i++) {
            var near = false;
            for (var j = 0; j < zs.length && !near; j++) {
              var q = zs[j].pos || zs[j].p;
              if (q && Math.hypot(q[0] - pts[i][0], q[2] - pts[i][2]) < 16) near = true;
            }
            st.hot[i] = approach(st.hot[i] || 0, near ? 1 : 0, 2, dt);
          }
        },
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i];
            if (pen.away(p) > 160) continue;
            var f = frame(p, hash(i + 3) * TAU);
            pen.part(f, 'box', [0, 1.1, 0], [2.8, 2.2, 2.6], '#e8762a');
            pen.part(f, 'box', [0, 1.1, 0], [2.2, 2.3, 2.0], '#d8662a');
            pen.part(f, 'box', [0, 2.5, 0], [0.4, 0.6, 0.4], '#3a5a22');
            var fl = 0.65 + 0.35 * Math.sin(t * 13 + i * 3) * Math.sin(t * 7.7 + i);
            var c = (st.hot[i] || 0) > 0.5 ? '#ff3a2a' : '#ffd84a';
            pen.part(f, 'box', [-0.6, 1.5, 1.31], [0.5, 0.4, 0.06], c, { m: 'neon', a: fl });
            pen.part(f, 'box', [0.6, 1.5, 1.31], [0.5, 0.4, 0.06], c, { m: 'neon', a: fl });
            pen.part(f, 'box', [0, 0.8, 1.31], [1.4, 0.3, 0.06], c, { m: 'neon', a: fl });
            pen.part(f, 'box', [-0.45, 0.95, 1.31], [0.3, 0.25, 0.06], c, { m: 'neon', a: fl });
            pen.part(f, 'box', [0.45, 0.95, 1.31], [0.3, 0.25, 0.06], c, { m: 'neon', a: fl });
          }
        }
      };
    });

    /* The scarecrow at the heart of the maze: crows come and go on his arms,
       and his head turns to follow you -- but only while you are not looking
       at him. */
    Rigs.register('renfaire_scarecrow', function (spec) {
      var p = spec.p, st = { yaw: 0 };
      function crow(pen, f, flap) {
        pen.part(f, 'box', [0, 0, 0], [0.6, 0.6, 1.3], '#1a1a1e');
        pen.part(f, 'box', [0, 0.3, 0.8], [0.5, 0.5, 0.5], '#1a1a1e');
        pen.part(f, 'cone', [0, 0.25, 1.2], [0.2, 0.4, 0.2], '#4a4a4a', { rx: Math.PI / 2 });
        for (var s = -1; s <= 1; s += 2) {
          pen.part(child(f, [s * 0.3, 0.15, 0], 0, 0, s * flap), 'box', [s * 0.9, 0, 0], [1.8, 0.1, 0.8], '#1a1a1e');
        }
      }
      return {
        radius: 60,
        update: function (dt, t, ctx) {
          var v = ctx.viewer ? ctx.viewer() : null;
          if (!v || !v.eye) return;
          var want = Math.atan2(v.eye[0] - p[0], v.eye[2] - p[2]);
          var looking = false;
          if (v.dir) {
            var dx = p[0] - v.eye[0], dz = p[2] - v.eye[2], d = Math.hypot(dx, dz) || 1;
            looking = (dx * v.dir[0] + dz * v.dir[2]) / d > 0.85;
          }
          if (!looking) st.yaw = Rigs.approachAngle(st.yaw, want, 3, dt);
        },
        draw: function (pen, t) {
          var bar = p[1] + 7.4;
          pen.part(frame([p[0], bar - 1.8, p[2]], 0), 'box', [0, 0, 0], [2.6, 3.4, 1.4], '#8a6a3a');
          pen.part(frame([p[0], bar - 1.0, p[2] + 0.72], 0), 'box', [0, 0, 0], [1.0, 1.0, 0.05], '#a83a2a');
          pen.part(frame([p[0], bar, p[2]], 0), 'box', [0, 0, 0], [6.6, 1.1, 1.1], '#a83a2a');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(frame([p[0] + s * 3.6, bar - 0.4, p[2]], 0), 'cone', [0, 0, 0], [0.9, 1.4, 0.9], '#e8c870', { rx: Math.PI });
          }
          pen.part(frame([p[0], bar - 4.2, p[2]], 0), 'cone', [0, 0, 0], [2.4, 1.6, 1.6], '#e8c870', { rx: Math.PI });
          var head = frame([p[0], bar + 1.9, p[2]], st.yaw);
          pen.part(head, 'box', [0, 0, 0], [2.0, 2.0, 2.0], '#d8b878');
          pen.part(head, 'box', [-0.45, 0.2, 1.01], [0.4, 0.4, 0.05], '#1a1a1a');
          pen.part(head, 'box', [0.45, 0.2, 1.01], [0.4, 0.4, 0.05], '#1a1a1a');
          pen.part(head, 'box', [0, -0.45, 1.01], [1.2, 0.15, 0.05], '#1a1a1a');
          pen.part(head, 'cyl', [0, 1.1, 0], [3.4, 0.2, 3.4], '#8a7a4a');
          pen.part(head, 'cyl', [0, 1.6, 0], [1.8, 1.0, 1.8], '#8a7a4a');
          // three crows, each in its own time: perched, off round the maze, back
          for (var c = 0; c < 3; c++) {
            var CYC = 17 + c * 5, u = (t + c * 7) % CYC;
            var perch = [p[0] + (c - 1) * 2.4, bar + 0.85, p[2]];
            if (u < CYC * 0.6) {
              crow(pen, frame(perch, (c - 1) * 0.9 + Math.sin(t * 0.7 + c) * 0.5), u % 3 < 0.3 ? 0.8 : 0.1);
            } else {
              var s2 = (u - CYC * 0.6) / (CYC * 0.4);
              var r = 22 * Math.sin(Math.PI * s2), th = s2 * TAU + c;
              var at = [perch[0] + Math.cos(th) * r, perch[1] + 9 * Math.sin(Math.PI * s2), perch[2] + Math.sin(th) * r];
              crow(pen, frame(at, th + Math.PI), Math.sin(t * 14 + c) * 0.9);
            }
          }
        }
      };
    });

    /* The gibbet's cage, swinging on its chain with a skeleton slumped in
       it; the chain creaks. */
    Rigs.register('renfaire_gibbet', function (spec) {
      var p = spec.p, st = { heard: 0 };
      var IRON = '#2a2a2e', BONE = '#e8e2d0';
      return {
        radius: 40,
        update: function (dt, t, ctx) {
          if (t - st.heard > 9 && ctx.sound && viewerNear(ctx, p, 40)) { st.heard = t; ctx.sound('ll_renfaire_creak', p, 0.5); }
        },
        draw: function (pen, t) {
          var sw = Math.sin(t * 0.9) * 0.16 + wander(t * 0.3, 2) * 0.06;
          var f = child(frame(p, Math.sin(t * 0.21) * 0.5), [0, 0, 0], sw, 0, sw * 0.5);
          pen.part(f, 'box', [0, -1.0, 0], [0.2, 2.0, 0.2], IRON, { m: 'metal' });
          pen.part(f, 'box', [0, -2.1, 0], [2.6, 0.25, 2.6], IRON, { m: 'metal' });
          pen.part(f, 'box', [0, -8.0, 0], [2.6, 0.25, 2.6], IRON, { m: 'metal' });
          pen.part(f, 'box', [0, -5.0, 0], [2.7, 0.2, 2.7], IRON, { m: 'metal' });
          for (var k = 0; k < 8; k++) {
            var a = k / 8 * TAU;
            pen.part(f, 'box', [Math.cos(a) * 1.25, -5.05, Math.sin(a) * 1.25], [0.15, 5.9, 0.15], IRON, { m: 'metal' });
          }
          pen.part(f, 'box', [0.1, -3.5, 0.1], [1.0, 1.0, 1.0], BONE);
          pen.part(f, 'box', [-0.15, -3.4, 0.61], [0.25, 0.25, 0.05], '#1a1a1a');
          pen.part(f, 'box', [0.35, -3.4, 0.61], [0.25, 0.25, 0.05], '#1a1a1a');
          pen.part(f, 'box', [0, -4.8, 0], [0.3, 1.6, 0.3], BONE);
          for (var r = 0; r < 3; r++) pen.part(f, 'box', [0, -4.3 - r * 0.45, 0.1], [1.2, 0.15, 0.7], BONE);
          pen.part(f, 'box', [0.5, -5.8, 0.3], [0.25, 0.25, 1.6], BONE);
          pen.part(f, 'box', [-0.5, -5.8, 0.3], [0.25, 0.25, 1.6], BONE);
          pen.part(f, 'box', [0.8, -6.6, -0.2], [0.25, 2.4, 0.25], BONE);
        }
      };
    });

    /* The Black Knight on the footbridge (a mannequin, through
       LastLightFolk, in a black great helm and surcoat): his arms are on the
       boards -- only the stumps left at his shoulders -- and he hops from
       foot to foot, barring the way; he hops at anybody who comes onto the
       bridge, the slit of his helm burning.  The arms lie where they fell:
       one on the bridge (arm_p), one in the grass past it (arm2_p). */
    Rigs.register('renfaire_black_knight', function (spec) {
      var p = spec.p, yaw = spec.yaw || 0, st = { anger: 0, heard: 0 };
      var BLACK = '#1e1e24';
      return {
        radius: 40,
        update: function (dt, t, ctx) {
          var near = anyoneNear(ctx, p, 12);
          st.anger = approach(st.anger, near ? 1 : 0, 2, dt);
          if (near && t - st.heard > 5 && ctx.sound) { st.heard = t; ctx.sound('ll_renfaire_clash', p, 0.5); }
        },
        draw: function (pen, t) {
          var M = global.Mannequin, F = global.LastLightFolk;
          if (!M || !F) return;
          var B = M.body();
          // the arms where they fell, each lying along the way it dropped
          [[spec.arm_p, 0], [spec.arm2_p, Math.PI / 2 + 0.2]].forEach(function (a) {
            if (!a[0]) return;
            var g = child(frame(a[0], a[1]), [0, B.arm.size[2] / 2, 0], 0, 0, Math.PI / 2);
            pen.part(g, 'rlimb', [0, 0, 0], B.arm.size, M.SKIN);
          });
          var rate = 2 + st.anger * 4, ph = Math.sin(t * rate);
          var hop = Math.abs(ph) * (0.3 + st.anger * 0.9);
          var f = frame(p, yaw + Math.sin(t * 1.3) * 0.3 * st.anger);
          // up off one foot, the other tucked up under him, then the other
          var upL = Math.max(0, ph), upR = Math.max(0, -ph);
          var o = { t: t, bob: hop, hat: F.HATS.helm, hatColour: BLACK, band: null,
                    ll: -0.55 * upL, lk: 1.0 * upL, rl: -0.55 * upR, rk: 1.0 * upR,
                    lean: 0.04 + st.anger * 0.08, nod: -0.05, sway: ph * 0.05 };
          var fr = F.person(F.armless(pen), f, o);
          if (!fr) return;
          F.wear.stumps(pen, fr);
          F.wear.tabard(pen, fr, BLACK, '#2e2e34');
          pen.part(fr.top, 'box', [0, -0.5, 0.84], [1.24, 0.11, 0.03], '#c42b2a', { m: 'neon', a: 0.35 + st.anger * 0.65 });
        }
      };
    });

    /* Something white at the barrow's mouth: a rabbit, nibbling, hopping
       about.  Come close and it goes for your throat -- a white blur, a
       spray of red -- then it is back on the grass as if nothing happened. */
    Rigs.register('renfaire_rabbit', function (spec) {
      var p = spec.p, area = spec.area || [p[0] - 6, p[0] + 6, p[2] - 4, p[2] + 4];
      var st = { x: p[0], z: p[2], y: p[1], yaw: 0, hop: 0, lunge: 0, fx: p[0], fz: p[2], tx: p[0], tz: p[2],
                 next: 0, rest: 0 };
      return {
        radius: 40,
        update: function (dt, t, ctx) {
          if (st.lunge > 0) {
            st.lunge -= dt;
            var k = 1 - Math.max(0, st.lunge) / 0.9;
            st.x = st.fx + (st.tx - st.fx) * Math.min(1, k * 1.6);
            st.z = st.fz + (st.tz - st.fz) * Math.min(1, k * 1.6);
            st.y = p[1] + Math.sin(Math.min(1, k * 1.6) * Math.PI) * 4.5;
            if (st.lunge <= 0) { st.rest = t + 4; st.y = p[1]; }
            return;
          }
          var list = ctx.players ? ctx.players() : [];
          for (var i = 0; i < list.length; i++) {
            var q = list[i].pos;
            if (q && t > st.rest && Math.hypot(q[0] - st.x, q[2] - st.z) < 9) {
              st.lunge = 0.9; st.fx = st.x; st.fz = st.z; st.tx = q[0]; st.tz = q[2];
              st.yaw = Math.atan2(q[0] - st.x, q[2] - st.z);
              if (ctx.sound) ctx.sound('ll_renfaire_squeal', [st.x, p[1], st.z], 1.0);
              return;
            }
          }
          if (t > st.next) {
            st.next = t + 2.5 + hash(Math.floor(t)) * 3;
            st.fx = st.x; st.fz = st.z;
            st.tx = area[0] + 1 + hash(Math.floor(t) * 3.1) * (area[1] - area[0] - 2);
            st.tz = area[2] + 1 + hash(Math.floor(t) * 7.7) * (area[3] - area[2] - 2);
            st.yaw = Math.atan2(st.tx - st.x, st.tz - st.z);
            st.hop = t;
          }
          var hk = Math.min(1, (t - st.hop) / 1.2);
          st.x = st.fx + (st.tx - st.fx) * hk;
          st.z = st.fz + (st.tz - st.fz) * hk;
          st.y = p[1] + (hk < 1 ? Math.abs(Math.sin(hk * Math.PI * 3)) * 0.6 : 0);
        },
        draw: function (pen, t) {
          var f = frame([st.x, st.y, st.z], st.yaw);
          var W = '#f6f6f2';
          pen.part(f, 'box', [0, 0.6, 0], [1.0, 1.0, 1.4], W);
          pen.part(f, 'box', [0, 1.2, 0.7], [0.8, 0.8, 0.8], W);
          var twitch = Math.sin(t * 6) > 0.9 ? 0.2 : 0;
          pen.part(f, 'box', [-0.2, 2.0, 0.6], [0.2, 1.0, 0.3], W, { rz: 0.1 + twitch });
          pen.part(f, 'box', [0.2, 2.0, 0.6], [0.2, 1.0, 0.3], W, { rz: -0.1 });
          pen.part(f, 'box', [0, 0.8, -0.75], [0.4, 0.4, 0.3], W);
          var red = st.lunge > 0 || t < st.rest - 2;
          pen.part(f, 'box', [-0.22, 1.35, 1.11], [0.14, 0.14, 0.04], red ? '#ff2020' : '#c83a5a', red ? { m: 'neon' } : null);
          pen.part(f, 'box', [0.22, 1.35, 1.11], [0.14, 0.14, 0.04], red ? '#ff2020' : '#c83a5a', red ? { m: 'neon' } : null);
          if (t < st.rest && t > st.rest - 3.4) {
            var q = (t - (st.rest - 3.4)) / 3.4;
            for (var k = 0; k < 9; k++) {
              var a = k / 9 * TAU;
              pen.part(frame([st.tx + Math.cos(a) * q * 3, p[1] + 2.5 + Math.sin(q * Math.PI) * 2 - q * 2,
                              st.tz + Math.sin(a) * q * 3], 0), 'box', [0, 0, 0], [0.3, 0.3, 0.3], '#a8141a', { a: 1 - q });
            }
          }
        }
      };
    });

    /* The pig on the spit outside the mead tent, turning over the coals, the
       fat spitting, the smoke going up. */
    Rigs.register('renfaire_spit', function (spec) {
      var p = spec.p;
      return {
        radius: 40,
        draw: function (pen, t) {
          pen.part(frame(p, 0), 'cyl', [0, 0, 0], [0.3, 7.6, 0.3], '#4a4a52', { rz: Math.PI / 2, m: 'metal' });
          var pig = child(frame(p, Math.PI / 2), [0, 0, 0], 0, 0, t * 0.8);
          var C = '#b8642a', D = '#8a4a1e';
          pen.part(pig, 'box', [0, 0, 0], [2.2, 2.0, 4.2], C);
          pen.part(pig, 'box', [0, 0.1, 2.5], [1.6, 1.5, 1.2], C);
          pen.part(pig, 'box', [0, -0.1, 3.2], [0.9, 0.8, 0.4], D);
          pen.part(pig, 'sph', [0, -0.2, 3.55], [0.7, 0.7, 0.7], '#c42b2a');
          for (var l = 0; l < 4; l++) {
            pen.part(pig, 'box', [l % 2 ? 0.6 : -0.6, -1.2, l < 2 ? 1.6 : -1.6], [0.4, 0.9, 0.4], D, { rx: l < 2 ? -0.7 : 0.7 });
          }
          pen.part(pig, 'box', [0, 0.4, -2.3], [0.2, 0.2, 0.6], D, { rx: -0.6 });
          // the crank handle at one end
          var crank = child(frame([p[0] + 3.8, p[1], p[2]], Math.PI / 2), [0, 0, 0], 0, 0, t * 0.8);
          pen.part(crank, 'box', [0, 0.6, 0], [0.2, 1.2, 0.2], '#3a3a3a', { m: 'metal' });
          // fat spitting into the coals, the smoke going up
          for (var k = 0; k < 6; k++) {
            var u = (t * 0.35 + k / 6) % 1;
            var sz = 0.8 + u * 3.2;
            pen.part(frame([p[0] + Math.sin(k * 2.3) * 1.5, p[1] + u * 10, p[2] + Math.cos(k * 1.7) * 0.8 + u * 2], 0), 'sph',
                     [0, 0, 0], [sz, sz, sz], '#c8c0b4', { a: 0.4 * (1 - u) });
          }
          if (pen.near) {
            for (var d = 0; d < 3; d++) {
              var v = (t * 1.6 + d / 3) % 1;
              pen.part(frame([p[0] - 1.2 + d * 1.2, p[1] - 1.4 - v * 3.4, p[2]], 0), 'box', [0, 0, 0], [0.15, 0.3, 0.15],
                       '#ffd84a', { m: 'neon', a: 1 - v });
            }
          }
        }
      };
    });

    /* The pony ring: three ponies plodding round on their leads from the
       sweep on the centre post, heads nodding, tails swishing. */
    Rigs.register('renfaire_ponies', function (spec) {
      var p = spec.p, R = spec.r || 7, n = spec.n || 3;
      var COLS = ['#8a6a4a', '#e8e2d4', '#3a2a1e'];
      var SADDLE = ['#c42b2a', '#2a5ab8', '#e8b83a'];
      return {
        radius: 50,
        draw: function (pen, t) {
          var a0 = t * 0.16;
          var hub = [p[0], p[1] + 8.4, p[2]];
          for (var i = 0; i < n; i++) {
            var a = a0 + i / n * TAU;
            var x = p[0] + Math.cos(a) * R, z = p[2] + Math.sin(a) * R;
            var f = frame([x, p[1], z], -a);
            var col = COLS[i % COLS.length], step = t * 3.4 + i * 2;
            var body = child(f, [0, 2.5 + Math.abs(Math.sin(step)) * 0.15, 0], 0, 0, 0);
            pen.part(body, 'box', [0, 0, 0], [1.6, 1.6, 3.2], col);
            pen.part(body, 'box', [0, 0.85, 0], [1.7, 0.3, 1.6], SADDLE[i % 3]);
            var nk = child(body, [0, 0.6, 1.4], -0.6 + Math.sin(step * 0.5) * 0.12, 0, 0);
            pen.part(nk, 'box', [0, 0.8, 0], [0.9, 1.8, 1.0], col);
            pen.part(nk, 'box', [0, 1.5, 0.7], [0.8, 0.8, 1.4], col);
            pen.part(nk, 'box', [0, 1.1, -0.4], [0.3, 1.6, 0.5], '#2a1e14');
            for (var l = 0; l < 4; l++) {
              var lx = l % 2 ? 0.5 : -0.5, lz = l < 2 ? 1.1 : -1.1;
              var sw = Math.sin(step + (l === 0 || l === 3 ? 0 : Math.PI)) * 0.35;
              pen.part(child(body, [lx, -0.6, lz], sw, 0, 0), 'box', [0, -0.9, 0], [0.4, 1.8, 0.4], col);
            }
            pen.part(child(body, [0, 0.4, -1.6], 0.5, Math.sin(t * 2 + i) * 0.4, 0), 'box', [0, -0.6, -0.2],
                     [0.3, 1.4, 0.3], '#2a1e14');
            var muzzle = point(nk, [0, 1.5, 1.3]);
            pen.rod(hub, [x + (muzzle[0] - x) * 0.6, p[1] + 5.4, z + (muzzle[2] - z) * 0.6], 0.25, '#4a3222');
            pen.rod([x + (muzzle[0] - x) * 0.6, p[1] + 5.4, z + (muzzle[2] - z) * 0.6], muzzle, 0.08, '#2a2a2a');
          }
        }
      };
    });

    /* Chimney smoke: the hall's hearth, the forge, the witch's fire (it
       comes out green), the fortune teller's stove. */
    Rigs.register('renfaire_smoke', function (spec) {
      var pts = spec.points || [];
      return {
        radius: 400,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i];
            if (pen.away(p) > 320) continue;
            for (var k = 0; k < 7; k++) {
              var u = (t * 0.1 + k / 7 + i * 0.37) % 1;
              var s = 1.2 + u * 5;
              pen.part(frame([p[0] + u * 7 + Math.sin(t * 0.6 + k) * u, p[1] + u * 20, p[2] + u * 3], 0), 'sph',
                       [0, 0, 0], [s, s, s], i === 2 ? '#9ad89a' : '#c8c4bc', { a: 0.42 * (1 - u) });
            }
          }
        }
      };
    });

    /* The axe-throwing lanes: an axe flies end over end from the line and
       thunks into a target; it stays there a while, then it's gone. */
    Rigs.register('renfaire_axes', function (spec) {
      var pts = spec.points || [], line = spec.p, CYC = 5.5;
      var st = { heard: [] };
      function axe(pen, f) {
        pen.part(f, 'box', [0, 0, 0], [0.25, 2.4, 0.25], '#8a6a3a');
        pen.part(f, 'box', [0, 1.0, 0.45], [0.15, 0.9, 1.0], '#8a8e96', { m: 'metal' });
      }
      return {
        radius: 90,
        update: function (dt, t, ctx) {
          for (var i = 0; i < pts.length; i++) {
            var tt = t + i * 1.37, n = Math.floor(tt / CYC), u = tt - n * CYC;
            if (u > 0.8 && st.heard[i] !== n) {
              st.heard[i] = n;
              if (ctx.sound && viewerNear(ctx, pts[i], 60)) ctx.sound('ll_renfaire_thunk', pts[i], 0.7);
            }
          }
        },
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var tg = pts[i];
            var tt = t + i * 1.37, n = Math.floor(tt / CYC), u = tt - n * CYC;
            var from = [tg[0] + (hash(n * 3 + i) - 0.5) * 2, 5.2, line[2]];
            var to = [tg[0] + (hash(n * 5 + i) - 0.5) * 2.4, tg[1] + (hash(n * 7 + i) - 0.5) * 2.4, tg[2] + 1.2];
            if (u < 0.8) {
              var k = u / 0.8;
              var at = [from[0] + (to[0] - from[0]) * k, from[1] + (to[1] - from[1]) * k + Math.sin(k * Math.PI) * 2.0,
                        from[2] + (to[2] - from[2]) * k];
              axe(pen, child(frame(at, Math.PI), [0, 0, 0], k * TAU * 2.5, 0, 0));
            } else if (u < CYC - 0.6) {
              axe(pen, child(frame(to, Math.PI), [0, 0, 0], 1.3, 0, 0));
            }
          }
        }
      };
    });

    /* The archery butts: an arrow every few seconds from the shooting line,
       thudding into the straw -- the archers are not there. */
    Rigs.register('renfaire_arrows', function (spec) {
      var pts = spec.points || [], line = spec.p, CYC = 4.2;
      var st = { heard: [] };
      return {
        radius: 100,
        update: function (dt, t, ctx) {
          for (var i = 0; i < pts.length; i++) {
            var tt = t + i * 1.9, n = Math.floor(tt / CYC), u = tt - n * CYC;
            if (u > 0.9 && st.heard[i] !== n) {
              st.heard[i] = n;
              if (ctx.sound && viewerNear(ctx, pts[i], 50)) ctx.sound('ll_renfaire_thunk', pts[i], 0.5);
            }
          }
        },
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var tg = pts[i];
            var tt = t + i * 1.9, n = Math.floor(tt / CYC), u = tt - n * CYC;
            var from = [tg[0] + (hash(n + i * 11) - 0.5) * 3, 5.6, line[2]];
            var to = [tg[0] + (hash(n * 3 + i) - 0.5) * 3.2, tg[1] + (hash(n * 5 + i) - 0.5) * 3.2, tg[2]];
            var k = Math.min(1, u / 0.9);
            var at = [from[0] + (to[0] - from[0]) * k, from[1] + (to[1] - from[1]) * k + Math.sin(k * Math.PI) * 4,
                      from[2] + (to[2] - from[2]) * k];
            var pitch = k < 1 ? -Math.cos(k * Math.PI) * 0.15 : 0;
            var f = child(frame(at, 0), [0, 0, 0], pitch, 0, 0);
            pen.part(f, 'box', [0, 0, -1.0], [0.12, 0.12, 2.6], '#e8e2d4');
            pen.part(f, 'box', [0, 0, -2.1], [0.05, 0.35, 0.6], '#c42b2a');
            pen.part(f, 'box', [0, 0, -2.1], [0.35, 0.05, 0.6], '#c42b2a');
          }
        }
      };
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, HEAVY = K.HEAVY, FONT = K.FONT;
    var seg = K.seg, lerp = K.lerp, outCubic = K.outCubic, outBack = K.outBack, between = K.between;
    var dot = K.dot, additive = K.additive, roundRect = K.roundRect, fitSize = K.fitSize;
    var rgba = K.rgba, spaced = K.spaced, wobble = K.wobble;

    function sideKnight(ctx, x, y, s, t, dir, colour, lance, tumble) {
      ctx.save();
      ctx.translate(x, y);
      ctx.scale(s * dir, s);
      var gal = Math.sin(t * 18);
      // the horse in its caparison
      ctx.fillStyle = '#4a3220';
      for (var l = 0; l < 4; l++) {
        ctx.save(); ctx.translate(-36 + l * 22, -30); ctx.rotate(Math.sin(t * 18 + l * 1.7) * 0.5);
        ctx.fillRect(-4, 0, 8, 30); ctx.restore();
      }
      ctx.fillStyle = colour;
      ctx.fillRect(-52, -66 + gal * 2, 100, 40);
      ctx.fillStyle = '#f4f2ea';
      for (var k = 0; k < 5; k++) ctx.fillRect(-48 + k * 20, -32 + gal * 2, 10, 8);
      ctx.fillStyle = '#4a3220';
      ctx.save(); ctx.translate(44, -64 + gal * 2); ctx.rotate(-0.6);
      ctx.fillRect(0, -14, 18, 34); ctx.fillRect(12, -24, 22, 14); ctx.restore();
      if (!tumble) {
        // the knight, his shield, the lance couched
        ctx.fillStyle = '#a8acb4';
        ctx.fillRect(-8, -112 + gal * 2, 24, 48);
        ctx.fillRect(-6, -132 + gal * 2, 20, 20);
        ctx.fillStyle = '#1a1a1e'; ctx.fillRect(-2, -125 + gal * 2, 14, 3);
        ctx.fillStyle = colour;
        ctx.beginPath(); ctx.arc(4, -140 + gal * 2, 7, 0, Math.PI * 2); ctx.fill();
        ctx.fillRect(-20, -104 + gal * 2, 12, 30);
        ctx.save(); ctx.translate(16, -92 + gal * 2); ctx.rotate(-0.5 + lance * 0.45);
        ctx.fillStyle = '#f4f2ea'; ctx.fillRect(0, -3, 170, 6);
        ctx.fillStyle = colour; ctx.fillRect(0, -9, 14, 18);
        ctx.restore();
      }
      ctx.restore();
    }

    Intro.register('renfaire', {
      tagline: 'Huzzah! The last joust of the season. The crowd has turned.',
      accent: '#e8b83a',
      cues: [[0.2, 'll_renfaire_fanfare', 0.8], [0.8, 'll_renfaire_hooves', 0.9], [1.65, 'll_renfaire_clash', 1.0],
             [2.6, 'll_clunk', 0.9]],
      shakes: [[1.65, 10, 0.4], [2.6, 7, 0.3]],
      tagY: 836, tagAt: 3.0,
      setup: function (r) {
        var d = { leaves: [], clouds: [], tents: [], zeds: [], splinters: [], trees: [] };
        for (var i = 0; i < 70; i++) d.leaves.push({ x: r() * VW, y: r() * VH, v: between(r, 60, 160), s: between(r, 5, 11), p: r() * 6,
                                                  c: ['#d8742a', '#e8a83a', '#b83a2a', '#c8b03a'][i % 4] });
        for (i = 0; i < 7; i++) d.clouds.push({ x: r() * VW, y: between(r, 60, 260), w: between(r, 140, 260), v: between(r, 8, 20) });
        for (i = 0; i < 9; i++) d.tents.push({ x: 80 + i * 190 + between(r, -30, 30), w: between(r, 90, 130), h: between(r, 70, 110),
                                             c: [['#c42b2a', '#f4f2ea'], ['#2a5ab8', '#e8b83a'], ['#2a8a4a', '#f4f2ea'], ['#7a3aa8', '#e8b83a']][i % 4] });
        for (i = 0; i < 22; i++) d.trees.push({ x: i * 76 + between(r, -20, 20), y: between(r, 470, 500), s: between(r, 40, 70),
                                              c: ['#d8742a', '#e8a83a', '#b83a2a', '#c8b03a', '#a85a2a'][i % 5] });
        for (i = 0; i < 18; i++) d.splinters.push({ a: r() * Math.PI * 2, v: between(r, 160, 420), s: between(r, 8, 22), p: r() * 6 });
        var looks = [['#a8acb4', '#8a8e96', '#6fae55'], ['#c42b2a', '#e8b83a', '#7fb069'], ['#3a7a4a', '#3a7a4a', '#86b86a'],
                     ['#5a4028', '#5a4028', '#5f9a4c'], ['#f4f2ea', '#a83a2a', '#6c9f68'], ['#2a5ab8', '#e8b83a', '#79a84e']];
        var xs = [120, 250, 380, 1220, 1350, 1480];
        for (i = 0; i < 6; i++) d.zeds.push({ x: xs[i] + between(r, -16, 16), at: 1.9 + i * 0.16, p: r() * 6, look: looks[i], dir: xs[i] < 800 ? 1 : -1 });
        return d;
      },
      draw: function (ctx, t, d) {
        // a clear October sky, clouds drifting
        var g = ctx.createLinearGradient(0, 0, 0, 520);
        g.addColorStop(0, '#2a6ad0'); g.addColorStop(0.7, '#8ac0ec'); g.addColorStop(1, '#dceaf2');
        ctx.fillStyle = g; ctx.fillRect(0, 0, VW, 520);
        ctx.fillStyle = 'rgba(255,255,255,0.85)';
        d.clouds.forEach(function (c) {
          var x = (c.x + t * c.v) % (VW + 300) - 150;
          ctx.beginPath(); ctx.ellipse(x, c.y, c.w * 0.5, c.w * 0.18, 0, 0, Math.PI * 2); ctx.fill();
          ctx.beginPath(); ctx.ellipse(x + c.w * 0.2, c.y - c.w * 0.1, c.w * 0.28, c.w * 0.16, 0, 0, Math.PI * 2); ctx.fill();
        });
        // the castle on its hill, towers and pennants
        ctx.fillStyle = '#5a8a3a';
        ctx.beginPath(); ctx.ellipse(800, 520, 520, 120, 0, Math.PI, 0); ctx.fill();
        ctx.fillStyle = '#8a8880';
        ctx.fillRect(560, 330, 480, 110);
        for (var m = 0; m < 16; m++) ctx.fillRect(560 + m * 31, 316, 18, 16);
        [[530, '#2a5ab8'], [1010, '#c42b2a'], [770, '#e8b83a']].forEach(function (tw, i) {
          var w = i === 2 ? 80 : 60, top = i === 2 ? 250 : 270;
          ctx.fillStyle = '#9a9890'; ctx.fillRect(tw[0], top, w, 440 - top);
          ctx.fillStyle = tw[1];
          ctx.beginPath(); ctx.moveTo(tw[0] - 8, top); ctx.lineTo(tw[0] + w / 2, top - 70); ctx.lineTo(tw[0] + w + 8, top); ctx.closePath(); ctx.fill();
          var fx = tw[0] + w / 2, fy = top - 70;
          ctx.fillStyle = '#4a3222'; ctx.fillRect(fx - 2, fy - 36, 4, 36);
          ctx.fillStyle = tw[1];
          ctx.beginPath(); ctx.moveTo(fx + 2, fy - 36);
          for (var q = 0; q <= 8; q++) ctx.lineTo(fx + 2 + q * 7, fy - 30 + Math.sin(t * 5 + q * 0.8 + i) * 4 * q / 8 + q * 0.4);
          ctx.lineTo(fx + 2, fy - 22); ctx.closePath(); ctx.fill();
        });
        ctx.fillStyle = '#2a2a2e'; ctx.fillRect(775, 380, 70, 60);
        // autumn trees round the foot of the hill
        d.trees.forEach(function (tr) {
          ctx.fillStyle = '#5a4028'; ctx.fillRect(tr.x - 5, tr.y - 10, 10, 30);
          ctx.fillStyle = tr.c;
          ctx.beginPath(); ctx.ellipse(tr.x, tr.y - tr.s * 0.6, tr.s * 0.8, tr.s * 0.65, 0, 0, Math.PI * 2); ctx.fill();
        });
        // the tents of the market, striped
        d.tents.forEach(function (tn) {
          var y = 560;
          for (var k = 0; k < 6; k++) {
            ctx.fillStyle = tn.c[k % 2];
            ctx.fillRect(tn.x - tn.w / 2 + k * tn.w / 6, y - tn.h * 0.55, tn.w / 6 + 1, tn.h * 0.55);
          }
          ctx.fillStyle = tn.c[0];
          ctx.beginPath(); ctx.moveTo(tn.x - tn.w / 2 - 8, y - tn.h * 0.55); ctx.lineTo(tn.x, y - tn.h); ctx.lineTo(tn.x + tn.w / 2 + 8, y - tn.h * 0.55);
          ctx.closePath(); ctx.fill();
          ctx.fillStyle = tn.c[1]; ctx.fillRect(tn.x - 2, y - tn.h - 22, 4, 22);
        });
        // the lists: the sand, the tilt barrier in red and white
        ctx.fillStyle = '#d8c08a'; ctx.fillRect(0, 560, VW, 340);
        for (var b = 0; b < 20; b++) {
          ctx.fillStyle = b % 2 ? '#c42b2a' : '#f4f2ea';
          ctx.fillRect(b * 80, 700, 80, 26);
        }
        ctx.fillStyle = '#4a3222'; ctx.fillRect(0, 726, VW, 8);
        // the two knights charging, meeting at the middle
        var k1 = seg(t, 0.7, 1.65), k2 = seg(t, 1.65, 3.5);
        var lx = t < 1.65 ? lerp(-200, 700, k1 * k1) : lerp(700, 1900, k2);
        var rx = t < 1.65 ? lerp(1800, 900, k1 * k1) : 900 + (t - 1.65) * 20;
        var lance = seg(t, 0.8, 1.3);
        sideKnight(ctx, lx, 696, 1.35, t, 1, '#c42b2a', lance, false);
        var down = t > 1.65;
        if (!down) sideKnight(ctx, rx, 696, 1.35, t, -1, '#2a2a3a', lance, false);
        else {
          sideKnight(ctx, rx + (t - 1.65) * 260, 696, 1.35, t, -1, '#2a2a3a', 0, true);
          // the Black Knight in the sand
          ctx.save(); ctx.translate(880, 650 + Math.min(1, (t - 1.65) * 3) * 40); ctx.rotate(-1.2 + Math.min(1, (t - 1.65) * 2) * 0.9);
          ctx.fillStyle = '#a8acb4'; ctx.fillRect(-12, -40, 26, 50); ctx.fillRect(-10, -62, 22, 22);
          ctx.fillStyle = '#6fae55'; ctx.fillRect(-4, -56, 8, 3);
          ctx.restore();
        }
        // the splinters at the crack
        if (t > 1.65 && t < 3.2) {
          var u = t - 1.65;
          d.splinters.forEach(function (s) {
            var x = 800 + Math.cos(s.a) * s.v * u, y = 580 + Math.sin(s.a) * s.v * u * 0.6 + u * u * 300;
            ctx.save(); ctx.translate(x, y); ctx.rotate(s.p + u * 9);
            ctx.fillStyle = 'rgba(244,242,234,' + (1 - u / 1.55).toFixed(3) + ')';
            ctx.fillRect(-s.s / 2, -2, s.s, 4); ctx.restore();
          });
          additive(ctx, function () { dot(ctx, '#fff6d8', 800, 590, 160 * (1 - u / 1.6), 0.6 * (1 - u / 1.6)); });
        }
        // the crowd turned: the infected in their costumes, coming on
        var L = global.LastLightScenes;
        d.zeds.forEach(function (z) {
          var kz = seg(t, z.at, z.at + 0.5);
          if (kz <= 0) return;
          ctx.save(); ctx.globalAlpha = kz;
          if (L && L.shambler) L.shambler(ctx, z.x + z.dir * (t - z.at) * 22, 860, 2.7, t, z.look, z.dir, z.p);
          ctx.restore();
        });
        // bunting across the top, leaves blowing through
        ctx.strokeStyle = '#e8e2d4'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(0, 40);
        for (var bx = 0; bx <= VW; bx += 40) ctx.lineTo(bx, 40 + Math.sin(bx / VW * Math.PI) * 40);
        ctx.stroke();
        for (var p = 0; p < 40; p++) {
          var px = p * 40 + 20, py = 40 + Math.sin(px / VW * Math.PI) * 40;
          ctx.fillStyle = ['#c42b2a', '#f4f2ea', '#2a5ab8', '#e8b83a', '#2a8a4a'][p % 5];
          ctx.save(); ctx.translate(px, py); ctx.rotate(Math.sin(t * 3 + p) * 0.25);
          ctx.beginPath(); ctx.moveTo(-12, 0); ctx.lineTo(12, 0); ctx.lineTo(0, 28); ctx.closePath(); ctx.fill(); ctx.restore();
        }
        d.leaves.forEach(function (lf) {
          var x = (lf.x + t * lf.v * 1.4) % (VW + 40) - 20, y = (lf.y + t * lf.v * 0.6) % (VH + 40) - 20;
          ctx.save(); ctx.translate(x, y); ctx.rotate(t * 2 + lf.p);
          ctx.fillStyle = lf.c; ctx.fillRect(-lf.s / 2, -lf.s / 4, lf.s, lf.s / 2); ctx.restore();
        });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'Harrowshire Faire').toUpperCase();
        var k = outCubic(seg(t, 0.3, 1.1));
        if (k <= 0) return;
        ctx.save();
        ctx.translate(800, 104);
        ctx.scale(0.92, 0.92);
        // the proclamation: a parchment scroll unrolling downwards
        var full = 250, h = full * k;
        ctx.fillStyle = '#f2e6c4';
        ctx.fillRect(-430, 0, 860, h);
        ctx.fillStyle = 'rgba(120,80,30,0.18)';
        for (var s = 0; s < 6; s++) ctx.fillRect(-430 + s * 150 + 40, 0, 3, h);
        ctx.fillStyle = '#c8a870';
        roundRect(ctx, -450, -14, 900, 28, 14); ctx.fill();
        roundRect(ctx, -450, h - 14, 900, 28, 14); ctx.fill();
        ctx.fillStyle = '#8a6a3a';
        ctx.fillRect(-462, -8, 12, 16); ctx.fillRect(450, -8, 12, 16);
        ctx.fillRect(-462, h - 8, 12, 16); ctx.fillRect(450, h - 8, 12, 16);
        if (k > 0.85) {
          ctx.save();
          ctx.beginPath(); ctx.rect(-430, 0, 860, h); ctx.clip();
          ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.font = 'bold 22px ' + HEAVY; ctx.fillStyle = '#8a2a1a';
          spaced(ctx, 'HEAR YE  ·  HEAR YE  ·  HEAR YE', 0, 40, 6);
          // the illuminated capital
          ctx.fillStyle = '#2a5ab8'; ctx.fillRect(-392, 66, 92, 92);
          ctx.strokeStyle = '#e8b83a'; ctx.lineWidth = 5; ctx.strokeRect(-392, 66, 92, 92);
          ctx.font = '900 78px ' + HEAVY; ctx.fillStyle = '#e8b83a';
          ctx.fillText(name.charAt(0), -346, 114);
          var rest = name.slice(1);
          var size = fitSize(ctx, rest, '900 #px ' + HEAVY, 76, 640, 0.05);
          ctx.font = '900 ' + size + 'px ' + HEAVY; ctx.textAlign = 'left';
          ctx.fillStyle = '#c8a870'; ctx.fillText(rest, -286, 117);
          ctx.fillStyle = '#3a2412'; ctx.fillText(rest, -288, 113);
          ctx.textAlign = 'center';
          ctx.font = 'bold 19px ' + HEAVY; ctx.fillStyle = '#5a3a1a';
          spaced(ctx, 'A DAY OF JOUSTING  ·  MEAD  ·  MERRIMENT  ·  ALL WELCOME', 0, 186, 4);
          ctx.restore();
        }
        // the king's seal, pressed on at the end
        var ks = seg(t, 2.45, 2.6);
        if (ks > 0) {
          ctx.save();
          ctx.translate(330, 196);
          ctx.rotate(-0.2);
          ctx.scale(lerp(2.4, 1, ks), lerp(2.4, 1, ks));
          ctx.globalAlpha *= ks;
          ctx.fillStyle = '#a81e1e';
          ctx.beginPath();
          for (var a = 0; a < 16; a++) {
            var rr = a % 2 ? 52 : 58, ang = a / 16 * Math.PI * 2;
            ctx.lineTo(Math.cos(ang) * rr, Math.sin(ang) * rr);
          }
          ctx.closePath(); ctx.fill();
          ctx.fillStyle = '#7a1414';
          ctx.beginPath(); ctx.arc(0, 0, 40, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = '#e8b83a';
          ctx.beginPath(); ctx.moveTo(-22, 8); ctx.lineTo(-22, -12); ctx.lineTo(-11, -2); ctx.lineTo(0, -16); ctx.lineTo(11, -2);
          ctx.lineTo(22, -12); ctx.lineTo(22, 8); ctx.closePath(); ctx.fill();
          ctx.font = 'bold 13px ' + HEAVY; ctx.textAlign = 'center'; ctx.fillStyle = '#f2d8b0';
          ctx.fillText('CLOSED', 0, 24);
          ctx.restore();
        }
        ctx.restore();
      }
    });
  }

  // ===================================================== world-page picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    /* The lists at Harrowshire: the tilt down the sand, the royal box with
       the team firing from it, the dead on the field, a knight still riding,
       striped pavilions, the castle on its hill behind. */
    Thumbs.registerWorld('ll_renfaire', {
      camera: [[30, 21, 52], [8, 7, -40], 60],
      sky: { top: '#3a7ad0', horizon: '#dceaf2', sun: [-0.55, 0.52, 0.42], clouds: 0.6, tint: '#fff0d6' },
      build: function (parts, k) {
        var RED = '#c42b2a', BLUE = '#2a5ab8', GOLD = '#e8b83a', WHITE = '#f4f2ea', SAND = '#d8c08a';
        var AUT = ['#d8742a', '#e8a83a', '#b83a2a', '#c8b03a', '#a85a2a'];
        k.box([0, -0.5, -40], [360, 1, 320], '#6a9a3a', { st: 1 });
        // the field of the lists and its tilt
        k.box([10, 0.15, -18], [130, 0.3, 50], SAND, { st: 1 });
        for (var b = 0; b < 12; b++) k.box([-44 + b * 8, 2.3, -18], [8, 4, 1], b % 2 ? RED : WHITE);
        // the royal box the team is firing from: its rail, its posts, its canopy edge
        k.box([30, 4, 30], [40, 8, 16], '#543923', { st: 1 });
        k.box([30, 9.3, 22.3], [26, 2.6, 0.6], GOLD);
        k.box([12.5, 14, 22.6], [1, 12, 1], GOLD);
        k.box([30, 20.2, 24], [44, 1.2, 6], RED);
        k.survivor(22, 26, Math.PI + 0.2, 0, 8);
        k.survivor(30, 26.5, Math.PI, 1, 8);
        k.survivor(38, 26, Math.PI - 0.3, 2, 8);
        // the far bleachers, the pavilions at the ends
        for (var t = 0; t < 4; t++) k.box([10, 1 + t * 2, -56 - t * 4], [110 - t * 4, 2 + t * 4, 16 - t * 4], t % 2 ? '#7a5335' : '#a07a52', { st: 1 });
        [[-62, -18, RED], [80, -18, BLUE]].forEach(function (pv) {
          for (var s = 0; s < 6; s++) k.box([pv[0] - 7.5 + s * 3, 4.5, pv[1]], [3, 9, 16], s % 2 ? WHITE : pv[2]);
          k.shape('cone', [pv[0], 15, pv[1]], [18, 12, 18], pv[2]);
          k.box([pv[0], 23, pv[1]], [0.4, 4, 0.4], GOLD);
          k.box([pv[0] + 2, 24, pv[1]], [4, 1.6, 0.2], pv[2] === RED ? GOLD : RED);
        });
        // the crowd turned, coming over the tilt; a knight still riding at them
        k.horde(12, -30, -30, 40, -6, 0.1, 'renfaire', 12);
        k.zombie('common', 18, 2, 0.4, 1, 'renfaire', 2);
        k.zombie('common', 4, 6, -0.3, 2, 'renfaire', 4);
        k.zombie('brute', -8, -8, 0.5, 0, 'renfaire', 0);
        k.zombie('common', 30, 4, 0.0, 3, 'renfaire', 5);
        k.box([50, 3.6, -30], [3, 2.6, 7], '#2a2a3a');
        k.box([50, 2.2, -30], [3.1, 1.2, 7.1], WHITE);
        k.box([50, 6.4, -30], [1.8, 3, 1.2], '#a8acb4', { m: 'metal' });
        k.box([50, 8.4, -30], [1.4, 1.4, 1.4], '#8a8e96', { m: 'metal' });
        k.box([50.9, 6.8, -25.5], [0.4, 0.4, 10], WHITE);
        for (var l = 0; l < 4; l++) k.box([49 + (l % 2) * 2, 1.2, -32.6 + (l < 2 ? 0 : 5.2)], [0.6, 2.4, 0.6], '#5a3a22');
        // the castle on its hill behind, its towers and their pennants
        k.box([-10, 3, -140], [190, 6, 50], '#6a9a3a', { st: 1 });
        k.box([-10, 8, -134], [160, 4, 36], '#78a842', { st: 1 });
        k.box([-10, 21, -124], [110, 22, 4], '#a8a69e');
        for (var m = 0; m < 12; m++) k.box([-62 + m * 9.5, 33.2, -122.6], [4, 3, 1.4], '#a8a69e');
        k.box([-10, 15, -121.9], [12, 14, 0.3], '#2a2a2e');
        [-68, 48].forEach(function (x, i) {
          k.box([x, 24, -124], [14, 34, 14], '#9a9890');
          k.shape('cone', [x, 48, -124], [15, 14, 15], i ? RED : BLUE);
          k.box([x, 57, -124], [0.4, 4, 0.4], GOLD);
          k.box([x + 2.4, 58, -124], [4.4, 1.8, 0.2], i ? GOLD : RED);
        });
        // autumn trees round the field, and the maypole beyond the market
        [[-90, -60], [-80, 10], [100, -70], [110, 14], [-40, -96], [70, -100], [96, 40]].forEach(function (tr, i) {
          k.shape('cyl', [tr[0], 4, tr[1]], [2.4, 8, 2.4], '#5a4028');
          k.shape('sph', [tr[0], 13, tr[1]], [15, 11, 15], AUT[i % 5]);
        });
        k.shape('cyl', [-120, 18, 40], [1.2, 36, 1.2], WHITE);
        // bunting over the field from the royal box
        for (var q = 0; q < 14; q++) {
          var u = q / 13;
          k.shape('cone', [8 + u * 44, 19.2 - Math.sin(u * Math.PI) * 2.4, 21.6], [1.4, 1.8, 0.2], [RED, WHITE, BLUE, GOLD][q % 4], { r: [Math.PI, 0, 0] });
        }
      }
    });
  }
})(window);
