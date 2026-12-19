/* Airship Armada (app/game/maps/events/sky_sprint/airships.py): the Royal
   Sky Fleet at anchor over the clouds.  This script carries the course's
   moving scenery, its arrival scene and its world-page picture:

     airships_fleet      the rest of the fleet cruising round, far off
     airships_prop       a ship's great propeller ticking over
     airships_crew       a deckhand at a job -- swabbing, hauling, semaphore,
                         saluting -- who stops to wave at a racer going by
     airships_admiral    the Admiral on top of the flagship's bag, telescope
                         to his eye on whoever is leading
     airships_signal     a signal lamp flashing its shutters
     airships_bell       a ship's bell swinging (and ringing a racer home)
     airships_anchor     an anchor swinging on its chain under a hull
     airships_ropes      a cable slung between two points, ropes hanging off
     airships_wheel      a ship's wheel turning this way and that
     airships_windsock   the mooring mast's windsock
     airships_pigeons    carrier pigeons wheeling between the ships
     airships_kite       a box kite flown off a stern on its line
     airships_cat        the ship's cat in the crow's nest (it hisses)
     airships_stowaway   somebody hiding in a barrel, who pops up to look
     airships_rival      the Black Squadron's broadside: flashes and smoke
                         along its gun ports while the twist is on */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var SKIN = '#f5cd30';      // (the arrival scene's stand-in racer, drawn flat)

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, point = Rigs.point;

    /* The crew are the maps' mannequins (static/js/game/mannequin.js,
       through SkySprintFolk in sky_sprint_rigs.js): a rating's white cap
       and navy neckerchief, the Admiral's bicorne and epaulettes, the
       stowaway's beanie. */
    var Folk = function () { return global.SkySprintFolk; };
    // where along the line h -> q a rigid arm from the shoulder sh (all in
    // the trunk) puts its hand: the root of |h + (q - h) u - sh| = 2.02
    // nearest ``want`` (or the nearest point, if the line is out of reach)
    var onLine = function (sh, h, q, want) {
      var d = [q[0] - h[0], q[1] - h[1], q[2] - h[2]], m = [h[0] - sh[0], h[1] - sh[1], h[2] - sh[2]];
      var A = d[0] * d[0] + d[1] * d[1] + d[2] * d[2], Bq = 2 * (m[0] * d[0] + m[1] * d[1] + m[2] * d[2]);
      var C = m[0] * m[0] + m[1] * m[1] + m[2] * m[2] - 2.02 * 2.02, disc = Bq * Bq - 4 * A * C;
      var u = -Bq / (2 * A);
      if (disc >= 0) {
        var r1 = (-Bq - Math.sqrt(disc)) / (2 * A), r2 = (-Bq + Math.sqrt(disc)) / (2 * A);
        u = Math.abs(r1 - want) < Math.abs(r2 - want) ? r1 : r2;
      }
      return [h[0] + d[0] * u, h[1] + d[1] * u, h[2] + d[2] * u];
    };
    var near = function (ctx, at, radius) {
      var best = null, bd = radius;
      var list = ctx && ctx.players ? ctx.players() : [];
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos;
        if (!q) continue;
        var d = Math.hypot(q[0] - at[0], q[2] - at[2]);
        if (d < bd && Math.abs(q[1] - at[1]) < 12) { bd = d; best = list[i]; }
      }
      return best;
    };
    var twistOn = function (ctx) {
      var tw = ctx && ctx.twist ? ctx.twist() : null;
      return !!(tw && tw.on);
    };

    /* An airship, drawn at f: a banded bag, a gondola under it on struts,
       its propeller turning; ``c`` its two colours. */
    var ship = function (pen, f, L, c, t, seed) {
      var W = L * 0.32;
      pen.part(f, 'sph', [0, 0, 0], [W, W * 0.9, L], c[0]);
      pen.part(f, 'cyl', [0, 0, 0], [W * 1.02, L * 0.08, W * 0.92], c[1], { rx: Math.PI / 2 });
      pen.part(f, 'box', [0, -W * 0.72, L * 0.05], [W * 0.32, W * 0.22, L * 0.4], '#8a5a2a');
      for (var e = -1; e <= 1; e += 2) {
        pen.part(f, 'box', [e * W * 0.12, -W * 0.55, L * 0.05], [0.3, W * 0.3, 0.3], '#3a3e46');
      }
      pen.part(f, 'box', [0, W * 0.42, -L * 0.44], [0.4, W * 0.5, L * 0.16], c[1]);
      pen.part(f, 'box', [0, 0, -L * 0.44], [W * 0.9, 0.4, L * 0.16], c[1]);
      var prop = child(f, [0, 0, -L * 0.54], 0, 0, t * 9 + seed);
      for (var b = 0; b < 3; b++) pen.part(child(prop, [0, 0, 0], 0, 0, b * TAU / 3), 'box', [0, W * 0.16, 0], [0.6, W * 0.32, 0.2], '#d8a838');
    };

    Rigs.register('airships_fleet', function (spec) {
      var n = spec.n || 6, R = spec.r || 320;
      var cols = [['#f4ecd8', '#c8302a'], ['#3a6ab8', '#ffffff'], ['#d8c8a0', '#1e3a6a'], ['#e8e0d0', '#2a8a5a'],
                  ['#c8302a', '#f4ecd8'], ['#5a6a7a', '#d8a838']];
      return {
        radius: R + 600,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var sp = 0.006 + hash(i * 3.3) * 0.006, a = t * sp * (i % 2 ? 1 : -1) + i * TAU / n;
            var rr = R * (0.85 + hash(i * 7.1) * 0.35);
            var p = [spec.p[0] + Math.cos(a) * rr, spec.p[1] + 30 + hash(i * 2.9) * 70 + Math.sin(t * 0.2 + i) * 3,
                     spec.p[2] + Math.sin(a) * rr];
            var yaw = Math.atan2(-Math.sin(a), Math.cos(a)) * (i % 2 ? 1 : -1);
            ship(pen, frame(p, yaw + (i % 2 ? 0 : Math.PI), 1), 40 + hash(i * 5.5) * 30, cols[i % cols.length], t, i);
          }
        }
      };
    });

    Rigs.register('airships_prop', function (spec) {
      var R = spec.r || 5, col = spec.colour || '#d8a838';
      return {
        radius: R + 60,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'cyl', [0, 0, 0], [R * 0.36, 1.6, R * 0.36], '#3a3e46', { rx: Math.PI / 2, m: 'metal' });
          pen.part(f, 'sph', [0, 0, 0.9], [R * 0.3, R * 0.3, R * 0.4], col, { m: 'metal' });
          var spin = child(f, [0, 0, 0.6], 0, 0, t * 7 + (spec.p[0] + spec.p[2]) * 0.1);
          for (var b = 0; b < 4; b++) {
            var blade = child(spin, [0, 0, 0], 0, 0, b * TAU / 4);
            pen.part(blade, 'box', [0, R * 0.5, 0], [R * 0.24, R * 0.9, 0.25], col, { ry: 0.35, m: 'metal' });
            pen.part(blade, 'box', [0, R * 0.92, 0], [R * 0.25, R * 0.12, 0.27], '#c8302a', { ry: 0.35 });
          }
          if (pen.near) pen.part(f, 'cyl', [0, 0, 0.7], [R * 2.1, 0.05, R * 2.1], '#ffffff', { rx: Math.PI / 2, a: 0.12, m: 'glass' });
        }
      };
    });

    /* A rating at a job: swabbing the deck, hauling on a line, signalling
       with the semaphore flags, or stood to attention saluting -- and
       giving whoever runs by a wave with the left hand. */
    var SEMAPHORE = [[135, 0], [90, 45], [45, 135], [180, 0], [0, 90], [90, 90], [135, 45], [45, 180], [0, 135]];
    Rigs.register('airships_crew', function (spec, ctx) {
      var job = spec.job || 'swab', wave = 0, seed = (spec.p[0] * 3.1 + spec.p[2]) % 10;
      var SR = [-1.36, 1.98, 0], SL = [1.36, 1.98, 0];
      return {
        radius: 70,
        update: function (dt, t, c) {
          var who = near(c, spec.p, 10);
          wave = Rigs.approach(wave, who ? 1 : 0, 4, dt);
        },
        draw: function (pen, t) {
          var M = global.Mannequin, F = Folk();
          if (!M || !F) return;
          var f = frame(spec.p, spec.yaw || 0, 1);
          var o = M.merge(M.idle(t, seed), { t: t, hat: F.HATS.sailor, kit: [{ k: 'neckerchief', c: '#1e3a6a' }] });
          var waving = wave > 0.05, tool = null;
          if (job === 'swab') {
            // the mop pushed out over the planks and drawn back, both hands
            // on its handle, leaning into it
            var push = Math.sin(t * 2.2 + seed);
            o.lean = 0.12 + push * 0.06; o.twist = push * 0.08; o.nod = 0.3;
            var mop = [0.25, 0.25, 2.7 + push * 0.65], top = [-0.25, 3.7, 0.55 + push * 0.3];
            var h = F.trunk(mop, o), q = F.trunk(top, o);
            o.aimR = onLine(SR, h, q, 0.45);
            if (!waving) o.aimL = onLine(SL, h, q, 0.85);
            tool = { mop: mop, top: top };
          } else if (job === 'haul') {
            // hand over hand on the line up into the rigging, leaning back on it
            var pull = Math.sin(t * 1.6 + seed);
            o.lean = -0.12 - Math.abs(pull) * 0.06; o.nod = -0.35;
            o.ra = -2.2 + pull * 0.6; o.rx = 0.12;
            if (!waving) { o.la = -2.2 - pull * 0.6; o.lx = 0.12; }
            tool = { rope: [0, 12.0, 4.0] };
          } else if (job === 'semaphore') {
            // a word in flags, letter by letter, the arms out to the sides
            var k = Math.floor(t * 0.8 + seed) % SEMAPHORE.length, pose = SEMAPHORE[k];
            o.ra = -0.12; o.rx = pose[0] * Math.PI / 180;
            o.la = -0.12; o.lx = pose[1] * Math.PI / 180;
            o.turn = 0; o.nod = 0;
          } else if (job === 'salute') {
            // to attention: heels together, the hand at the brow
            o.aimR = [-0.35, 3.15, 0.95]; o.la = 0; o.lx = 0.04; o.turn = 0; o.ll = 0; o.rl = 0; o.sway = 0;
          }
          if (waving) {
            // the left hand up and going for whoever it is
            var from = o.aimL ? M.aim(1, o.aimL) : { swing: o.la || 0, roll: o.lx || 0.07 };
            o.aimL = null;
            o.la = from.swing * (1 - wave) - 2.65 * wave;
            o.lx = from.roll * (1 - wave) + (0.3 + Math.sin(t * 7) * 0.35) * wave;
          }
          var fr = F.person(pen, f, o);
          if (!fr) return;
          if (tool && tool.mop) {
            // the handle through both hands (or the one), the mop on the deck
            var head = point(f, tool.mop), hr = fr.hand.r.p;
            var up = waving ? point(f, tool.top) : fr.hand.l.p;
            var dx = up[0] - head[0], dy = up[1] - head[1], dz = up[2] - head[2], L = Math.hypot(dx, dy, dz) || 1;
            var end = [up[0] + dx / L * 0.4, up[1] + dy / L * 0.4, up[2] + dz / L * 0.4];
            if (waving) end = [hr[0] + (hr[0] - head[0]) * 0.35, hr[1] + (hr[1] - head[1]) * 0.35, hr[2] + (hr[2] - head[2]) * 0.35];
            pen.rod(head, end, 0.16, '#c8a070');
            var mf = frame([head[0], spec.p[1] + 0.2, head[2]], (spec.yaw || 0) + Math.sin(t * 2.2 + seed) * 0.3, 1);
            pen.part(mf, 'box', [0, 0, 0], [1.4, 0.4, 0.5], '#e8e0d0');
            if (pen.near) for (var st = -2; st <= 2; st++) pen.part(mf, 'box', [st * 0.3, -0.12, 0.32], [0.14, 0.14, 0.4], '#d8d0b8');
          } else if (tool && tool.rope) {
            // the line down from aloft through the hands, its tail on the deck
            var aloft = point(f, tool.rope), a1 = fr.hand.r.p, a2 = waving ? null : fr.hand.l.p;
            var hi = a2 && a2[1] > a1[1] ? a2 : a1, lo = hi === a1 ? a2 : a1;
            pen.rod(aloft, hi, 0.2, '#d8c8a8');
            var tail = point(f, [0.4, 0.15, 0.9]);
            if (lo) { pen.rod(hi, lo, 0.2, '#d8c8a8'); pen.rod(lo, tail, 0.2, '#d8c8a8'); } else pen.rod(hi, tail, 0.2, '#d8c8a8');
            pen.part(frame(tail, 0, 1), 'torus', [0, 0, 0], [1.4, 0.4, 1.4], '#d8c8a8');
          } else if (job === 'semaphore') {
            // the flags on their staffs, carrying on from the hands
            // (red and yellow, split, flying out from the staff in the
            // plane the arms swing in, so whoever reads them sees them flat)
            ['l', 'r'].forEach(function (sd) {
              var arm = fr.arm[sd], out = sd === 'l' ? 1 : -1;
              pen.part(arm, 'cyl', [0, -2.5, 0], [0.1, 1.4, 0.1], '#3a3a3a');
              pen.part(arm, 'box', [out * 0.26, -2.85, 0], [0.44, 0.86, 0.05], '#c8302a');
              pen.part(arm, 'box', [out * 0.7, -2.85, 0], [0.44, 0.86, 0.05], '#ffd23a');
            });
          }
        }
      };
    });

    /* The Admiral on top of the flagship's bag, the glass to his eye on
       whoever is leading -- he turns to follow them -- and a salute for
       every racer home. */
    Rigs.register('airships_admiral', function (spec, ctx) {
      var look = 0, salute = -9;
      var SR = [-1.36, 1.98, 0], SL = [1.36, 1.98, 0];
      // the glass at his left eye, the right hand at the eyepiece and the
      // left out along the barrel
      var EYE = [0.3, 2.86, 0.72], FAR = [0.3, 2.84, 3.2];
      return {
        radius: 80,
        update: function (dt, t, c) {
          var list = c && c.players ? c.players() : [], best = null, by = -1e9;
          for (var i = 0; i < list.length; i++) {
            var q = list[i].pos;
            if (q && q[1] > by) { by = q[1]; best = q; }
          }
          if (best) look = Rigs.approachAngle(look, Math.atan2(best[0] - spec.p[0], best[2] - spec.p[2]), 1.5, dt);
          else look += dt * 0.15;
        },
        event: function (kind, msg) {
          if (kind === 'cp' && msg.finish) salute = Rigs.clock();
        },
        draw: function (pen, t) {
          var M = global.Mannequin, F = Folk();
          if (!M || !F) return;
          var f = frame(spec.p, look, 1), saluting = t - salute < 2.5;
          var o = { t: t, hat: F.HATS.bicorne, ll: 0, rl: 0, bob: Math.sin(t * 1.3) * 0.012 };
          if (saluting) {
            o.aimR = [-0.35, 3.15, 0.95]; o.aimL = [1.5, 0.1, 0.5];
          } else {
            o.aimR = onLine(SR, EYE, FAR, 0.05); o.aimL = onLine(SL, EYE, FAR, 0.8);
          }
          var fr = F.person(pen, f, o);
          if (!fr) return;
          F.wear.epaulettes(pen, fr);
          var T = fr.trunk;
          if (saluting) {
            // the glass shut and tucked under his left arm
            pen.part(fr.hand.l, 'cyl', [0, 0.1, 0.3], [0.32, 1.3, 0.32], '#c8a040', { rx: Math.PI / 2 - 0.3, m: 'metal' });
          } else {
            var e = [EYE[0], EYE[1], EYE[2] - 0.02];
            var g = child(T, e, 0, 0, 0);
            pen.part(g, 'cyl', [0, 0, 0.5], [0.3, 1.0, 0.3], '#3a2a1a', { rx: Math.PI / 2 });
            pen.part(g, 'cyl', [0, 0, 1.4], [0.38, 1.0, 0.38], '#c8a040', { rx: Math.PI / 2, m: 'metal' });
            pen.part(g, 'cyl', [0, 0, 2.15], [0.46, 0.6, 0.46], '#c8a040', { rx: Math.PI / 2, m: 'metal' });
            pen.part(g, 'cyl', [0, 0, 2.46], [0.4, 0.04, 0.4], '#8ab8e8', { rx: Math.PI / 2, m: 'glass' });
          }
        }
      };
    });

    Rigs.register('airships_signal', function (spec) {
      var col = spec.colour || '#ffe08a', every = spec.every || 3;
      var code = [1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 1, 0, 0];
      return {
        radius: 140,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 0, 0], [1.4, 1.4, 1.6], '#3a3e46', { m: 'metal' });
          var lit = code[Math.floor(t * 4 / every * 3) % code.length];
          for (var s = 0; s < 3; s++) {
            pen.part(f, 'box', [0, -0.45 + s * 0.45, 0.82], [1.2, 0.36, 0.06], '#2a2a2e', { rx: lit ? 1.2 : 0 });
          }
          if (lit) {
            pen.part(f, 'box', [0, 0, 0.78], [1.0, 1.0, 0.04], col, { m: 'neon' });
            pen.part(f, 'cone', [0, 0, 8.0], [3.0, 14.0, 3.0], col, { rx: -Math.PI / 2, a: 0.12, m: 'neon' });
          }
        }
      };
    });

    Rigs.register('airships_bell', function (spec, ctx) {
      var s = spec.s || 1, last = 0, rung = -9;
      return {
        radius: 60,
        update: function (dt, t, c) {
          if (t - last > 9 + (spec.p[0] % 3)) {
            last = t;
            rung = t;
            if (c && c.sound) c.sound('ss_airships_bell', spec.p, 0.4);
          }
        },
        event: function (kind, msg) { if (kind === 'cp') rung = Rigs.clock(); },
        draw: function (pen, t) {
          var age = t - rung, swing = age < 3 ? Math.sin(age * 9) * 0.5 * Math.exp(-age * 1.2) : Math.sin(t * 0.8) * 0.04;
          var f = child(frame(spec.p, 0, s), [0, 0, 0], swing, 0, 0);
          pen.part(f, 'cyl', [0, 0.1, 0], [0.3, 0.3, 0.3], '#3a3e46');
          pen.part(f, 'cone', [0, -0.9, 0], [1.5, 1.6, 1.5], '#d8a838', { m: 'metal' });
          pen.part(f, 'cyl', [0, -1.7, 0], [1.7, 0.2, 1.7], '#c8902a', { m: 'metal' });
          pen.part(child(f, [0, -0.6, 0], swing * -1.6, 0, 0), 'sph', [0, -1.0, 0], [0.4, 0.4, 0.4], '#3a3e46');
        }
      };
    });

    Rigs.register('airships_anchor', function (spec) {
      var L = spec.chain || 8;
      return {
        radius: L + 40,
        draw: function (pen, t) {
          var sw = Math.sin(t * 0.7 + spec.p[0]) * 0.18;
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], sw, 0, sw * 0.5);
          var links = Math.round(L / 0.9);
          for (var k = 0; k < links; k++) {
            pen.part(f, 'torus', [0, -0.5 - k * 0.9, 0], [0.7, 0.18, 0.5], '#3a3e46', { rx: Math.PI / 2, ry: k % 2 ? Math.PI / 2 : 0, m: 'metal' });
          }
          var a = child(f, [0, -L - 0.4, 0], 0, 0, 0);
          pen.part(a, 'box', [0, -1.6, 0], [0.5, 3.2, 0.5], '#2a2e36', { m: 'metal' });
          pen.part(a, 'box', [0, -0.3, 0], [2.0, 0.4, 0.4], '#2a2e36', { m: 'metal' });
          pen.part(a, 'torus', [0, -3.0, 0], [3.0, 0.4, 3.0], '#2a2e36', { rx: Math.PI / 2, m: 'metal' });
          pen.part(a, 'cone', [-1.5, -2.6, 0], [0.7, 1.2, 0.5], '#2a2e36', { rz: 0.6 });
          pen.part(a, 'cone', [1.5, -2.6, 0], [0.7, 1.2, 0.5], '#2a2e36', { rz: -0.6 });
        }
      };
    });

    Rigs.register('airships_ropes', function (spec) {
      var a = spec.p, b = spec.q || spec.p, drops = spec.drops || [], sag = spec.sag || 1.5;
      function at(u, t) {
        return [a[0] + (b[0] - a[0]) * u + Math.sin(t * 1.1 + u * 4) * 0.12, a[1] + (b[1] - a[1]) * u - Math.sin(u * Math.PI) * sag,
                a[2] + (b[2] - a[2]) * u];
      }
      return {
        radius: Math.hypot(b[0] - a[0], b[2] - a[2]) + 50,
        at: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2],
        draw: function (pen, t) {
          var n = 10, prev = at(0, t);
          for (var k = 1; k <= n; k++) {
            var q = at(k / n, t);
            pen.rod(prev, q, 0.16, '#d8c8a8');
            prev = q;
          }
          drops.forEach(function (d) {
            var dx = b[0] - a[0], len = Math.hypot(dx, b[2] - a[2]) || 1;
            var u = Math.max(0, Math.min(1, ((d[0] - a[0]) * dx + (d[2] - a[2]) * (b[2] - a[2])) / (len * len)));
            var top = at(u, t);
            for (var e = -1; e <= 1; e += 2) pen.rod(top, [d[0] + e * 2.6, d[1], d[2]], 0.12, '#c8b48a');
          });
        }
      };
    });

    Rigs.register('airships_wheel', function (spec) {
      var s = spec.s || 1;
      return {
        radius: 50,
        draw: function (pen, t) {
          var f = child(frame(spec.p, spec.yaw || 0, s), [0, 0, 0], 0, 0, Math.sin(t * 0.5 + spec.p[0]) * 1.6);
          pen.part(f, 'torus', [0, 0, 0], [2.6, 0.3, 2.6], '#8a5a2a', { rx: Math.PI / 2 });
          pen.part(f, 'cyl', [0, 0, 0], [0.7, 0.5, 0.7], '#d8a838', { rx: Math.PI / 2, m: 'metal' });
          for (var k = 0; k < 8; k++) {
            var sp = child(f, [0, 0, 0], 0, 0, k * TAU / 8);
            pen.part(sp, 'box', [0, 1.0, 0], [0.16, 2.0, 0.16], '#8a5a2a');
            pen.part(sp, 'cyl', [0, 1.95, 0], [0.24, 0.6, 0.24], '#a8763a');
          }
        }
      };
    });

    Rigs.register('airships_windsock', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var yaw = 0.6 + Math.sin(t * 0.3) * 0.5, f = frame(spec.p, yaw, 1);
          for (var k = 0; k < 5; k++) {
            var droop = k * 0.12 + Math.sin(t * 3 + k) * 0.05;
            pen.part(f, 'cyl', [0, -droop * k, 0.8 + k * 1.1], [1.1 - k * 0.12, 1.1, 1.1 - k * 0.12], k % 2 ? '#ffffff' : (spec.colour || '#ff7a2a'),
                     { rx: Math.PI / 2 - droop });
          }
        }
      };
    });

    Rigs.register('airships_pigeons', function (spec) {
      var n = spec.n || 6, R = spec.r || 40, seed = spec.seed || 0;
      return {
        radius: R + 80,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = t * (0.25 + hash(i + seed) * 0.15) + i * TAU / n;
            var p = [spec.p[0] + Math.cos(a) * R * (0.7 + hash(i * 3 + seed) * 0.3), spec.p[1] + Math.sin(t * 0.6 + i) * 4,
                     spec.p[2] + Math.sin(a) * R * (0.7 + hash(i * 3 + seed) * 0.3)];
            var f = frame(p, -a, 1), flap = Math.sin(t * 14 + i) * 0.7;
            pen.part(f, 'sph', [0, 0, 0], [0.8, 0.7, 1.4], '#c8ccd4');
            pen.part(f, 'sph', [0, 0.3, 0.7], [0.55, 0.55, 0.55], '#8a96a8');
            pen.part(child(f, [0.3, 0.1, 0], 0, 0, -flap), 'box', [0.9, 0, 0], [1.8, 0.08, 0.8], '#e8ecf0');
            pen.part(child(f, [-0.3, 0.1, 0], 0, 0, flap), 'box', [-0.9, 0, 0], [1.8, 0.08, 0.8], '#e8ecf0');
            if (i % 3 === 0) pen.part(f, 'box', [0, -0.5, 0.1], [0.4, 0.3, 0.5], '#c8302a');
          }
        }
      };
    });

    Rigs.register('airships_kite', function (spec) {
      var q = spec.q || [spec.p[0], spec.p[1] + 30, spec.p[2]];
      return {
        radius: 160,
        at: q,
        draw: function (pen, t) {
          var k = [q[0] + Math.sin(t * 0.7) * 3, q[1] + Math.sin(t * 1.1) * 2, q[2] + Math.cos(t * 0.5) * 3];
          pen.rod(spec.p, k, 0.08, '#f4f4f8');
          var f = child(frame(k, t * 0.1, 1), [0, 0, 0], 0.3 + Math.sin(t * 1.3) * 0.15, 0, Math.sin(t * 0.9) * 0.2);
          pen.part(f, 'box', [0, 1.4, 0], [2.4, 1.6, 2.4], '#c8302a', { a: 0.95 });
          pen.part(f, 'box', [0, -1.4, 0], [2.4, 1.6, 2.4], '#ffffff', { a: 0.95 });
          for (var e = 0; e < 4; e++) {
            pen.part(f, 'box', [(e % 2 ? 1 : -1) * 1.2, 0, (e < 2 ? 1 : -1) * 1.2], [0.12, 4.6, 0.12], '#8a5a2a');
          }
          for (var tl = 0; tl < 4; tl++) {
            pen.part(f, 'box', [Math.sin(t * 3 + tl) * 0.4, -3.6 - tl * 1.0, 0], [0.5, 0.3, 0.06], tl % 2 ? '#ffd23a' : '#1e3a6a');
          }
        }
      };
    });

    Rigs.register('airships_cat', function (spec, ctx) {
      var arch = 0, said = -9;
      return {
        radius: 50,
        update: function (dt, t, c) {
          var who = near(c, spec.p, 7);
          arch = Rigs.approach(arch, who ? 1 : 0, 6, dt);
          if (who && t - said > 6 && c && c.sound) { said = t; c.sound('ss_airships_hiss', spec.p, 0.5); }
        },
        draw: function (pen, t) {
          var f = frame(spec.p, Math.PI + Math.sin(t * 0.3) * 0.4, 0.7);
          pen.part(f, 'box', [0, 0.7 + arch * 0.5, 0], [1.0, 0.9 + arch * 0.4, 2.0], '#3a3a42');
          pen.part(f, 'box', [0, 1.4 + arch * 0.4, 1.1], [1.0, 0.9, 0.9], '#3a3a42');
          pen.part(f, 'box', [-0.3, 2.0 + arch * 0.4, 1.2], [0.3, 0.4, 0.2], '#3a3a42');
          pen.part(f, 'box', [0.3, 2.0 + arch * 0.4, 1.2], [0.3, 0.4, 0.2], '#3a3a42');
          pen.part(f, 'box', [-0.22, 1.5 + arch * 0.4, 1.56], [0.16, 0.14, 0.04], '#7aff5a', { m: 'neon' });
          pen.part(f, 'box', [0.22, 1.5 + arch * 0.4, 1.56], [0.16, 0.14, 0.04], '#7aff5a', { m: 'neon' });
          for (var lg = 0; lg < 4; lg++) {
            pen.part(f, 'box', [(lg % 2 ? 0.35 : -0.35), 0.25, lg < 2 ? 0.7 : -0.7], [0.25, 0.5 + arch * 0.5, 0.25], '#3a3a42');
          }
          var tail = child(f, [0, 1.0 + arch * 0.4, -1.0], -0.6 - arch * 0.9 + Math.sin(t * 3) * 0.3, 0, Math.sin(t * 2) * 0.4);
          pen.part(tail, 'box', [0, 0.8, 0], [0.22, 1.6 + arch * 0.6, 0.22], '#3a3a42');
          if (arch > 0.3) pen.part(f, 'box', [0, 1.62 + arch * 0.4, 1.0], [1.2, 0.12, 0.6], '#ffffff', { a: 0.6 });
        }
      };
    });

    /* The stowaway: a youngster in a beanie hiding in a barrel on the fore
       well, who ducks down as a racer comes past and pops up for a look
       round once they have gone, hands on the rim. */
    Rigs.register('airships_stowaway', function (spec, ctx) {
      var up = 0, peek = 0, S = 0.65;
      var rim = spec.p[1] - 0.06, floor = spec.p[1] - 2.4;
      return {
        radius: 50,
        update: function (dt, t, c) {
          var who = near(c, spec.p, 9);
          // ducks down as a racer comes past, pops up for a look once they have gone
          var want = who ? 0 : (Math.sin(t * 0.4) > 0.2 ? 1 : 0);
          up = Rigs.approach(up, want, who ? 14 : 3, dt);
          peek = Math.sin(t * 1.5) * 0.6;
        },
        draw: function (pen, t) {
          if (up < 0.04) {
            pen.part(frame(spec.p, 0, 1), 'cyl', [0, 0.06, 0], [1.9, 0.12, 1.9], '#6a4422');
            return;
          }
          var M = global.Mannequin, F = Folk();
          if (M && F) {
            // stood on the barrel's floor when right up: the eyes over the rim
            var base = floor - (1 - up) * 2.3;
            var f = frame([spec.p[0], base, spec.p[2]], 0, 1);
            var r = (rim - base) / S - 2.0;
            var o = { scale: S, t: t, hat: 'beanie', hatColour: '#2a6ae8', kit: [{ k: 'neckerchief', c: '#c8302a' }],
                      turn: peek * up, nod: 0.1 * up, ll: 0, rl: 0,
                      aimL: [0.85, r, 1.5], aimR: [-0.85, r, 1.5] };
            F.person(pen, f, o);
          }
          pen.part(frame([spec.p[0], spec.p[1] + 0.1 + up * 0.8, spec.p[2] + 0.2], 0.4, 1), 'cyl', [0, 0, 0], [1.9, 0.14, 1.9],
                   '#6a4422', { rx: -0.6 * up });
        }
      };
    });

    /* The mail packet's wire down to the Gullwing: a trolley of mailbags
       running down it, and back up empty. */
    Rigs.register('airships_mailbag', function (spec) {
      var a = spec.p, b = spec.q || spec.p;
      return {
        radius: Math.hypot(b[0] - a[0], b[2] - a[2]) + 60,
        at: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2],
        draw: function (pen, t) {
          pen.rod(a, b, 0.14, '#3a3e46');
          var x = (t * 0.12) % 2, u = x < 1 ? x * x * (3 - 2 * x) : 1 - (x - 1) * (x - 1) * (3 - 2 * (x - 1));
          var p = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
          var f = frame(p, Math.atan2(b[0] - a[0], b[2] - a[2]), 1);
          pen.part(f, 'cyl', [0, 0.2, 0], [0.7, 0.4, 0.7], '#d8a838', { rz: Math.PI / 2, m: 'metal' });
          pen.part(f, 'box', [0, -0.8, 0], [0.2, 1.6, 0.2], '#3a3e46');
          if (x < 1) {
            for (var k = 0; k < 3; k++) {
              pen.part(f, 'box', [(k - 1) * 0.9, -2.0 + Math.sin(t * 3 + k) * 0.06, 0], [0.8, 1.2, 0.8], k % 2 ? '#c8b48a' : '#a8946a');
              pen.part(f, 'box', [(k - 1) * 0.9, -1.35, 0], [0.5, 0.2, 0.5], '#c8302a');
            }
          }
        }
      };
    });

    Rigs.register('airships_rival', function (spec, ctx) {
      var a = spec.p, b = spec.q || spec.p, n = spec.n || 10;
      return {
        radius: Math.hypot(b[0] - a[0], b[2] - a[2]) + 300,
        at: [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2],
        draw: function (pen, t, c) {
          var on = twistOn(c);
          for (var k = 0; k < n; k++) {
            var u = (k + 0.5) / n, p = [a[0] + (b[0] - a[0]) * u, a[1], a[2] + (b[2] - a[2]) * u];
            var cyc = (t * 0.9 + hash(k * 4.3)) % 1;
            if (on && cyc < 0.25) {
              var g = 1 - cyc / 0.25;
              pen.part(frame([p[0], p[1], p[2] - 2.0 - (1 - g) * 3], 0, 1), 'sph', [0, 0, 0], [3 + g * 3, 3 + g * 3, 4 + g * 5],
                       '#ffb84a', { a: 0.85 * g, m: 'neon' });
            }
            if (on) {
              for (var s = 0; s < 3; s++) {
                var su = (t * 0.5 + k * 0.17 + s / 3) % 1;
                pen.part(frame([p[0] + Math.sin(k + s) * 1.5, p[1] + su * 8, p[2] - 3 - su * 10], 0, 1), 'sph', [0, 0, 0],
                         [2 + su * 5, 2 + su * 5, 2 + su * 5], '#c8c4bc', { a: 0.5 * (1 - su), m: 'glass' });
              }
            }
          }
        }
      };
    });
  }

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('ss_airships_bell', function (vol) {
      [[880, 0.12], [1318, 0.05], [1760, 0.03]].forEach(function (p) {
        this.tone({ type: 'sine', freq: p[0], freqEnd: p[0] * 0.995, dur: 1.6, gain: p[1] * vol });
      }, this);
    });
    GA.register('ss_airships_hiss', function (vol) {
      this.noise({ filter: 'highpass', freq: 3800, freqEnd: 2600, dur: 0.5, gain: 0.12 * vol });
    });
    GA.register('ss_airships_horn', function (vol) {
      this.tone({ type: 'sawtooth', freq: 110, dur: 1.4, gain: 0.09 * vol });
      this.tone({ type: 'sawtooth', freq: 138, dur: 1.4, gain: 0.07 * vol });
      this.noise({ filter: 'bandpass', freq: 500, dur: 1.4, gain: 0.08 * vol });
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, lerp = K.lerp, outBack = K.outBack, outCubic = K.outCubic, between = K.between;
    var additive = K.additive, dot = K.dot, roundRect = K.roundRect, wobble = K.wobble, fitSize = K.fitSize;
    var SS = global.SkySprintScenes || {};
    var racer = SS.racer || function (ctx, x, y, s) {
      ctx.fillStyle = SKIN; ctx.fillRect(x - 10 * s, y - 100 * s, 20 * s, 20 * s);
      ctx.fillStyle = '#c4281c'; ctx.fillRect(x - 14 * s, y - 80 * s, 28 * s, 40 * s);
      ctx.fillStyle = '#0d69ac'; ctx.fillRect(x - 12 * s, y - 40 * s, 24 * s, 40 * s);
    };
    var titleText = SS.titleText || function (ctx, text, x, y, max, size0, fill) {
      ctx.font = 'bold ' + (size0 || 90) + 'px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = fill; ctx.fillText(text, x, y); ctx.textAlign = 'left';
    };

    /* An airship in profile: a banded bag, the gondola under it, the fins
       and a propeller spinning at its tail; (x, y) the bag's middle. */
    var blimp = function (ctx, x, y, L, c1, c2, t, dir, guns) {
      ctx.save();
      ctx.translate(x, y);
      ctx.scale(dir, 1);
      var H = L * 0.3;
      ctx.fillStyle = '#5a5e66';
      for (var s = -1; s <= 1; s += 2) ctx.fillRect(s * L * 0.18 - 3, H * 0.4, 6, H * 0.55);
      ctx.fillStyle = '#8a5a2a';
      roundRect(ctx, -L * 0.3, H * 0.9, L * 0.6, H * 0.36, 8); ctx.fill();
      ctx.fillStyle = '#ffe8a0';
      for (var w = 0; w < 6; w++) ctx.fillRect(-L * 0.26 + w * L * 0.09, H * 0.98, L * 0.05, H * 0.12);
      if (guns) {
        ctx.fillStyle = '#1e1e24';
        for (var g = 0; g < 5; g++) ctx.fillRect(-L * 0.24 + g * L * 0.11, H * 1.15, 10, 8);
      }
      ctx.fillStyle = c1;
      ctx.beginPath(); ctx.ellipse(0, 0, L / 2, H / 2 * 1.6, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = c2;
      ctx.fillRect(-L * 0.46, -H * 0.12, L * 0.92, H * 0.24);
      ctx.fillStyle = 'rgba(255,255,255,0.25)';
      ctx.beginPath(); ctx.ellipse(-L * 0.08, -H * 0.42, L * 0.32, H * 0.18, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = c2;
      ctx.beginPath(); ctx.moveTo(-L * 0.42, -H * 0.2); ctx.lineTo(-L * 0.6, -H * 0.9); ctx.lineTo(-L * 0.5, -H * 0.1); ctx.fill();
      ctx.beginPath(); ctx.moveTo(-L * 0.42, H * 0.2); ctx.lineTo(-L * 0.6, H * 0.9); ctx.lineTo(-L * 0.5, H * 0.1); ctx.fill();
      ctx.save(); ctx.translate(-L * 0.53, 0);
      var bl = Math.abs(Math.sin(t * 30)) * H * 0.7;
      ctx.fillStyle = '#d8a838';
      ctx.fillRect(-4, -bl, 8, bl * 2);
      ctx.restore();
      ctx.restore();
    };
    var cloud = function (ctx, x, y, s, col) {
      ctx.fillStyle = col;
      ctx.beginPath();
      ctx.arc(x, y, 60 * s, 0, Math.PI * 2); ctx.arc(x + 70 * s, y + 10 * s, 50 * s, 0, Math.PI * 2);
      ctx.arc(x - 70 * s, y + 14 * s, 46 * s, 0, Math.PI * 2); ctx.arc(x + 30 * s, y - 34 * s, 44 * s, 0, Math.PI * 2);
      ctx.fill();
    };

    Intro.register('ss_airships', {
      name: 'Airship Armada',
      tagline: 'Swing the cargo, ride the zipline, climb into the cannon -- and mind the broadside.',
      accent: '#d8a838',
      cues: [[0.3, 'ss_airships_horn', 0.5], [0.8, 'ss_zip', 0.4], [1.65, 'ss_cannon', 0.9], [2.9, 'ss_airships_bell', 0.6],
             [3.9, 'ss_twist_broadside', 0.3]],
      shakes: [[1.65, 7, 0.45]],
      tagY: 610, tagAt: 3.4,
      setup: function (r) {
        var d = { clouds: [], puffs: [], far: [], birds: [] };
        for (var i = 0; i < 26; i++) d.clouds.push([between(r, -200, VW + 200), between(r, 640, 900), between(r, 0.8, 1.9), Math.floor(between(r, 0, 3))]);
        for (var p = 0; p < 16; p++) d.puffs.push([between(r, -1, 1), between(r, -1, 1), between(r, 12, 40)]);
        for (var f = 0; f < 5; f++) d.far.push([between(r, 0, VW), between(r, 120, 300), between(r, 90, 160), between(r, 0, 1)]);
        for (var b = 0; b < 10; b++) d.birds.push([between(r, 0, VW), between(r, 80, 380), between(r, 0, Math.PI * 2)]);
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#2a64d8'); sky.addColorStop(0.6, '#8ab8f0'); sky.addColorStop(1, '#e8f2ff');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        additive(ctx, function () { dot(ctx, '#fff6d8', 1320, 130, 260, 0.55); });
        // the fleet far off, drifting
        d.far.forEach(function (f, i) {
          blimp(ctx, (f[0] + t * (10 + f[3] * 10)) % (VW + 300) - 150, f[1], f[2], i % 2 ? '#c8d4e8' : '#d8dce8', '#a8b4c8', t, i % 2 ? 1 : -1);
        });
        // the cloud sea, rolling past underneath
        d.clouds.forEach(function (c) {
          var x = ((c[0] - t * 40 * c[2]) % (VW + 400) + VW + 400) % (VW + 400) - 200;
          cloud(ctx, x, c[1], c[2], ['#ffffff', '#f2f6ff', '#e4ecf8'][c[3]]);
        });
        // the zipline across the background, a racer riding it down
        ctx.strokeStyle = '#8a7a5a'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.moveTo(140, 200); ctx.quadraticCurveTo(560, 380, 980, 330); ctx.stroke();
        var zu = Math.min(1, Math.max(0, (t - 0.6) / 2.4));
        var zx = (1 - zu) * (1 - zu) * 140 + 2 * (1 - zu) * zu * 560 + zu * zu * 980;
        var zy = (1 - zu) * (1 - zu) * 200 + 2 * (1 - zu) * zu * 380 + zu * zu * 330;
        ctx.fillStyle = '#3a3e46'; ctx.fillRect(zx - 10, zy - 6, 20, 10);
        racer(ctx, zx, zy + 84, 0.7, t, 0, true);
        // the frigate below left, the flagship right, the bow chaser between
        blimp(ctx, lerp(260, 300, seg(t, 0, 6)), 520, 520, '#3a6ab8', '#ffffff', t, 1, true);
        blimp(ctx, lerp(1340, 1300, seg(t, 0, 6)), 400, 620, '#f4ecd8', '#c8302a', t, -1, true);
        var aim = -0.62 + Math.sin(t * 1.4) * 0.12;
        if (t > 1.65) aim = -0.62 + Math.sin(1.65 * 1.4) * 0.12;
        ctx.save(); ctx.translate(520, 640); ctx.rotate(aim);
        var kick = t > 1.65 && t < 2.0 ? (1 - (t - 1.65) / 0.35) * 14 : 0;
        ctx.fillStyle = '#c8a040'; roundRect(ctx, -10 - kick, -16, 130, 32, 10); ctx.fill();
        ctx.fillStyle = '#8a6a2a'; ctx.fillRect(100 - kick, -20, 16, 40); ctx.fillRect(30 - kick, -18, 10, 36);
        ctx.restore();
        ctx.fillStyle = '#7a3a22'; ctx.fillRect(490, 630, 60, 24);
        // the human cannonball: out of the bow chaser, over to the flagship
        var fu = seg(t, 1.65, 2.9);
        if (t > 1.65 && fu < 1) {
          var fx = lerp(620, 1180, fu), fy = 600 - Math.sin(fu * Math.PI) * 250 + fu * 10;
          for (var s = 1; s < 8; s++) {
            var su = Math.max(0, fu - s * 0.03), sx = lerp(620, 1180, su), sy = 600 - Math.sin(su * Math.PI) * 250 + su * 10;
            ctx.fillStyle = 'rgba(240,236,228,' + (0.5 - s * 0.06) + ')';
            ctx.beginPath(); ctx.arc(sx, sy - 40, 10 + s * 3, 0, Math.PI * 2); ctx.fill();
          }
          ctx.save(); ctx.translate(fx, fy); ctx.rotate(fu * 6.5); racer(ctx, 0, 50, 0.75, t, 0, true); ctx.restore();
        } else if (t >= 2.9) {
          racer(ctx, 1180 + (t - 2.9) * 40, 610, 0.75, t, 0, false);
        }
        if (t > 1.65 && t < 2.6) {
          var age = t - 1.65;
          d.puffs.forEach(function (p) {
            ctx.fillStyle = 'rgba(244,240,232,' + Math.max(0, 0.8 - age) + ')';
            ctx.beginPath(); ctx.arc(640 + p[0] * 70 * age + age * 60, 560 + p[1] * 50 * age - age * 40, p[2] * (0.6 + age * 1.4), 0, Math.PI * 2); ctx.fill();
          });
          additive(ctx, function () { dot(ctx, '#ffb84a', 640, 570, 160 * (1 - age), 0.8 * (1 - age)); });
        }
        // pigeons
        ctx.fillStyle = '#e8ecf0';
        d.birds.forEach(function (b, i) {
          var x = (b[0] + t * 70) % VW, y = b[1] + Math.sin(t * 2 + b[2]) * 14, w = Math.sin(t * 12 + i) * 8;
          ctx.beginPath(); ctx.moveTo(x - 12, y - w); ctx.lineTo(x, y); ctx.lineTo(x + 12, y - w); ctx.lineWidth = 4; ctx.strokeStyle = '#e8ecf0'; ctx.stroke();
        });
      },
      title: function (ctx, t, d, run) {
        // a brass nameboard hoisted up on two ropes, bunting over it
        var at = 1.0, k = outBack(seg(t, at, at + 0.45), 1.3);
        ctx.save();
        ctx.translate(800, 200 + (1 - k) * 560);
        ctx.rotate(wobble(t, at + 0.45, 0.03, 8, 2.2));
        ctx.globalAlpha = run.alpha;
        ctx.strokeStyle = '#c8b48a'; ctx.lineWidth = 5;
        ctx.beginPath(); ctx.moveTo(-470, -110); ctx.lineTo(-420, -900); ctx.moveTo(470, -110); ctx.lineTo(420, -900); ctx.stroke();
        ctx.fillStyle = '#6a3a1a'; roundRect(ctx, -560, -110, 1120, 220, 26); ctx.fill();
        ctx.fillStyle = '#8a5a2a'; roundRect(ctx, -540, -92, 1080, 184, 20); ctx.fill();
        ctx.strokeStyle = '#d8a838'; ctx.lineWidth = 8; roundRect(ctx, -524, -78, 1048, 156, 14); ctx.stroke();
        [-1, 1].forEach(function (s) {
          ctx.fillStyle = '#d8a838';
          ctx.beginPath(); ctx.arc(s * 560, 0, 46, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = '#a87a28';
          ctx.beginPath(); ctx.arc(s * 560, 0, 28, 0, Math.PI * 2); ctx.fill();
        });
        var cols = ['#c8302a', '#ffffff', '#1e3a6a', '#d8a838', '#3a8ae8'];
        for (var f = 0; f < 16; f++) {
          var fx = -520 + f * 69, sagY = -112 + Math.sin(f / 15 * Math.PI) * 26;
          ctx.fillStyle = cols[f % cols.length];
          ctx.beginPath(); ctx.moveTo(fx, sagY); ctx.lineTo(fx + 50, sagY + 2); ctx.lineTo(fx + 25, sagY + 40 + Math.sin(t * 6 + f) * 3); ctx.fill();
        }
        ctx.font = 'bold 26px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#f4dc8a'; ctx.fillText('SKY SPRINT', 0, -46);
        titleText(ctx, (run.info.name || 'Airship Armada').toUpperCase(), 0, 22, 940, 100, '#f4dc8a', '#3a1e0a', 10);
        ctx.restore();
      }
    });
  }

  // ================================================== world-page picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var H = Math.PI / 2;
    var GLOVE = { data: { parts: [
      { t: 'cyl', p: [0, 0, -0.37], s: [1.22, 0.5, 1.22], c: '#f4f1ea', r: [H, 0, 0] },
      { t: 'torus', p: [0, 0, -0.66], s: [1.2, 0.22, 1.2], c: '#2a6fd6', r: [H, 0, 0] },
      { t: 'sph', p: [0, 0.06, 0.42], s: [1.48, 1.34, 1.48], c: '#e5352c', m: 'glass' },
      { t: 'sph', p: [0, 0.18, 0.9], s: [1.22, 0.9, 0.66], c: '#e5352c', m: 'glass' }] } };
    var cap = function (colour) {
      return [{ t: 'cyl', p: [0, 6.0, 0], s: [2.1, 0.5, 2.1], c: colour },
              { t: 'sph', p: [0, 6.25, 0], s: [1.9, 0.6, 1.9], c: colour },
              { t: 'box', p: [0, 5.8, 1.2], s: [1.7, 0.12, 0.9], c: colour }];
    };
    var who = function (k, x, z, yaw, team, o) {
      o = o || {};
      k.player(x, z, yaw, { y: o.y || 0, anim: o.anim || 'run', time: o.time === undefined ? 0.3 : o.time,
                            holding: GLOVE, wear: cap(team === 'blue' ? '#3a8ae8' : '#e8463a') });
    };
    var bagT = function (k, x, y, z, L, W, H2, c1, c2) {
      for (var i = 0; i < 6; i++) {
        var m = (i + 0.5) / 6 * 2 - 1, f = Math.max(0.35, Math.sqrt(1 - m * m));
        k.box([x, y + (i + 0.5) * H2 / 6, z], [L * f, H2 / 6, W * f], i === 3 ? c2 : c1);
      }
    };
    Thumbs.registerWorld('ss_airships', {
      sky: { top: '#2a64d8', horizon: '#dcecff', sun: [0.4, 0.8, 0.3], clouds: 0.7, tint: '#fffaf0' },
      camera: [[34, 20, 50], [-2, 14, -6], 52],
      build: function (parts, k) {
        for (var i = 0; i < 40; i++) {
          var a = Math.sin(i * 12.9898) * 43758.5453, f = a - Math.floor(a);
          var b2 = Math.sin(i * 78.233) * 12345.678, g = b2 - Math.floor(b2);
          k.shape('sph', [(f - 0.5) * 260, -18 + (i % 3), (g - 0.5) * 160 - 20], [24, 7, 18], i % 2 ? '#ffffff' : '#eef4ff');
        }
        // the frigate's foredeck, the bow chaser on its swivel, a gun run out
        k.box([0, -0.6, 8], [30, 1.2, 18], '#b8864a', { st: 1 });
        k.box([0, -3.5, 8], [28, 5, 16], '#1e3a6a');
        k.box([0, -6.4, 8], [28.4, 1.0, 16.4], '#d8a838', { m: 'metal' });
        k.box([0, 0.8, 16.7], [30, 1.6, 0.6], '#8a5a2a');
        k.shape('cyl', [6, 0.25, 4], [5.6, 0.5, 5.6], '#5a5e66', { m: 'metal' });
        k.box([6, 1.8, 4], [3.4, 3.0, 2.6], '#7a3a22');
        k.shape('cyl', [6, 4.6, 1.4], [2.4, 6.4, 2.4], '#c8a040', { r: [H - 0.8, 0, 0], m: 'metal' });
        k.shape('torus', [6, 6.9, -0.9], [3.0, 0.7, 3.0], '#8a6a2a', { r: [H - 0.8, 0, 0], m: 'metal' });
        // the cannonball racer in flight toward the flagship, smoke behind
        for (var s = 0; s < 6; s++) k.shape('sph', [6 - s * 0.3, 9 + s * 2.4, -2 - s * 3.2], [2 + s * 0.5, 2 + s * 0.5, 2 + s * 0.5], '#f0ece4', { a: 0.75 - s * 0.1 });
        who(k, 5, -24, 3.1, 'red', { y: 25, anim: 'jump', time: 0.6 });
        who(k, -6, 10, -0.6, 'blue', { y: 0, anim: 'run', time: 0.2 });
        who(k, -1, 4, 2.9, 'red', { y: 0, anim: 'idle', time: 0.4 });
        // the flagship ahead: her deck, her lion, her bag
        k.box([-2, 14, -46], [40, 1.2, 22], '#b8864a', { st: 1 });
        k.box([-2, 11, -46], [38, 5, 20], '#f4ecd8');
        k.box([-2, 8.2, -46], [38.4, 1.0, 20.4], '#c8302a');
        bagT(k, -2, 30, -46, 56, 26, 22, '#f4ecd8', '#c8302a');
        [-18, 14].forEach(function (x) { k.box([x, 22, -36], [0.6, 16, 0.6], '#3a3e46', { m: 'metal' }); });
        // the frigate's own bag overhead, the zipline down to her
        bagT(k, -6, 24, 14, 50, 22, 16, '#3a6ab8', '#ffffff');
        k.box([-22, 26, -8], [0.24, 0.24, 46], '#c8b08a', { r: [0.34, 0.5, 0] });
        k.box([-18, 17.8, -2.5], [0.3, 1.2, 1.4], '#3a3e46', { m: 'metal' });
        who(k, -18, -2.5, 2.3, 'blue', { y: 10.4, anim: 'jump', time: 0.1 });
        // a far ship in the clouds
        bagT(k, 70, 20, -80, 40, 16, 14, '#d8c8a0', '#c8302a');
        k.box([70, 15, -80], [12, 2, 5], '#8a5a2a');
      }
    });
  }
})(window);
