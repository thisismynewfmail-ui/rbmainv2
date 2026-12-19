/* Aurora Ice Palace (app/game/maps/events/sky_sprint/icepalace.py): an ice
   queen's palace of crystal under the northern lights.  This script carries
   the course's moving scenery, its arrival scene and its world-page
   picture:

     icepalace_penguin    a penguin footman at the gate, bowing to racers
     icepalace_lights     fairy lights strung along the bridge, twinkling
     icepalace_crystal    glints running over the frozen waterfall
     icepalace_chandelier a crystal chandelier turning slowly, sparkling
     icepalace_skaters    skaters circling the frozen pond far below
     icepalace_queen      the ice queen on her throne: she waves her wand,
                          breathes the deep freeze and crowns a winner
     icepalace_snowglobe  a snow globe with the palace in it -- stand by it
                          and the snow inside swirls up
     icepalace_stars      the stars
     icepalace_aurora     the northern lights: curtains of green and blue
                          and violet rippling across the sky
     icepalace_snow       snow falling
     icepalace_comet      shooting stars
     icepalace_fairies    frost fairies darting about, trailing sparkle
     icepalace_wolf       an ice wolf on a floe, howling at the aurora (and
                          at the deep freeze)
     icepalace_fountain   a fountain frozen in mid-spray, its jets growing
                          and shattering */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var ICE = '#cfeeff', ICE_L = '#eaf8ff', CRYSTAL = '#a8e0ff', SILVER = '#c8d8e8', INK = '#1a1a24';
  var AURORA = ['#5aff9a', '#3ad8ff', '#c85aff'];

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, point = Rigs.point;
    var near = function (ctx, at, radius, dy) {
      var best = null, bd = radius;
      var list = ctx && ctx.players ? ctx.players() : [];
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos;
        if (!q) continue;
        var d = Math.hypot(q[0] - at[0], q[2] - at[2]);
        if (d < bd && Math.abs(q[1] - at[1]) < (dy || 12)) { bd = d; best = list[i]; }
      }
      return best;
    };
    var twistOn = function (ctx) {
      var tw = ctx && ctx.twist ? ctx.twist() : null;
      return !!(tw && tw.on);
    };

    Rigs.register('icepalace_penguin', function (spec) {
      var bow = 0, seed = spec.seed || 0;
      return {
        radius: 40,
        update: function (dt, t, c) { bow = Rigs.approach(bow, near(c, spec.p, 10, 8) ? 1 : 0, 4, dt); },
        draw: function (pen, t) {
          var waddle = Math.sin(t * 3 + seed) * 0.08 * (1 - bow);
          var f = child(frame(spec.p, spec.yaw || 0, 1.1), [0, 0, 0], 0, 0, waddle);
          var body = child(f, [0, 0.4, 0], bow * 0.7, 0, 0);
          pen.part(body, 'sph', [0, 1.3, 0], [1.6, 2.6, 1.4], '#1a1a24');
          pen.part(body, 'sph', [0, 1.2, 0.35], [1.2, 2.2, 0.9], '#f8fcff');
          pen.part(body, 'box', [0, 1.9, 0.7], [0.5, 0.3, 0.1], '#c8302a');
          pen.part(body, 'box', [0, 1.72, 0.72], [0.16, 0.5, 0.06], '#c8302a');
          var h = child(body, [0, 2.8, 0], 0, Math.sin(t * 0.7 + seed) * 0.4 * (1 - bow), 0);
          pen.part(h, 'sph', [0, 0, 0], [1.1, 1.0, 1.0], '#1a1a24');
          pen.part(h, 'box', [-0.25, 0.1, 0.45], [0.14, 0.14, 0.06], '#ffffff');
          pen.part(h, 'box', [0.25, 0.1, 0.45], [0.14, 0.14, 0.06], '#ffffff');
          pen.part(h, 'cone', [0, -0.1, 0.6], [0.3, 0.5, 0.3], '#ffb43a', { rx: Math.PI / 2 });
          pen.part(h, 'cyl', [0, 0.55, 0], [0.9, 0.5, 0.9], '#1a1a24');
          for (var side = -1; side <= 1; side += 2) {
            pen.part(child(body, [side * 0.75, 1.6, 0], 0, 0, side * (0.2 + bow * 0.4)), 'box', [0, -0.5, 0], [0.2, 1.3, 0.6], '#1a1a24');
          }
          pen.part(f, 'box', [-0.35, 0.1, 0.3], [0.5, 0.2, 0.8], '#ffb43a');
          pen.part(f, 'box', [0.35, 0.1, 0.3], [0.5, 0.2, 0.8], '#ffb43a');
        }
      };
    });

    Rigs.register('icepalace_lights', function (spec) {
      var n = spec.n || 12, seed = spec.seed || 0, b = spec.b || [spec.p[0] + 20, spec.p[1], spec.p[2]];
      var cols = ['#ff5a6a', '#5aff9a', '#5ad8ff', '#ffd84a', '#c85aff'];
      return {
        radius: Math.hypot(b[0] - spec.p[0], b[2] - spec.p[2]) + 40,
        draw: function (pen, t) {
          var prev = spec.p;
          for (var i = 0; i <= n; i++) {
            var u = i / n, q = [spec.p[0] + (b[0] - spec.p[0]) * u, spec.p[1] + 0.8 - Math.sin(u * Math.PI * 4) * 0.3 * (1 - Math.abs(Math.cos(u * Math.PI * 4))),
                                spec.p[2] + (b[2] - spec.p[2]) * u];
            q[1] = spec.p[1] + 0.9 - Math.abs(Math.sin(u * Math.PI * 4)) * 0.6;
            if (i) pen.rod(prev, q, 0.05, '#3a4a5a');
            prev = q;
            if (i % 1 === 0 && i < n) {
              var on = Math.sin(t * 3 + i * 1.3 + seed) > -0.3;
              pen.part(frame([q[0], q[1] - 0.25, q[2]], 0, 1), 'sph', [0, 0, 0], [0.32, 0.4, 0.32], cols[(i + seed) % cols.length],
                       { m: on ? 'neon' : 'glass', a: on ? 1 : 0.5 });
            }
          }
        }
      };
    });

    Rigs.register('icepalace_crystal', function (spec) {
      var W = spec.w || 20, H = spec.h || 20, n = spec.n || 10;
      return {
        radius: Math.max(W, H) + 60,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var tw = Math.sin(t * (1.2 + hash(i) * 1.5) + i * 2.3);
            if (tw < 0.5) continue;
            var p = [spec.p[0] + (hash(i * 3.3) - 0.5) * W, spec.p[1] + (hash(i * 5.7) - 0.5) * H, spec.p[2] - 2.5];
            var s = (tw - 0.5) * 4;
            var f = frame(p, 0, 1);
            pen.part(f, 'box', [0, 0, 0], [s, 0.15, 0.1], '#ffffff', { m: 'neon' });
            pen.part(f, 'box', [0, 0, 0], [0.15, s, 0.1], '#ffffff', { m: 'neon' });
          }
          // meltwater dripping, freezing as it falls
          for (var d = 0; d < 5; d++) {
            var u = (t * 0.4 + d / 5) % 1;
            pen.part(frame([spec.p[0] + (d - 2) * 5, spec.p[1] + H / 2 - u * H, spec.p[2] - 2.2], 0, 1), 'sph', [0, 0, 0],
                     [0.4, 0.7, 0.4], '#dff4ff', { m: 'glass', a: 0.8 * (1 - u) });
          }
        }
      };
    });

    Rigs.register('icepalace_chandelier', function (spec) {
      var R = spec.r || 3, seed = spec.seed || 0;
      return {
        radius: 80,
        draw: function (pen, t) {
          var f = frame(spec.p, t * 0.15 + seed, 1);
          pen.part(f, 'cyl', [0, 3.0, 0], [0.2, 6.0, 0.2], SILVER, { m: 'metal' });
          pen.part(f, 'torus', [0, 0, 0], [R * 2, 0.3, R * 2], SILVER, { m: 'metal' });
          pen.part(f, 'torus', [0, -1.2, 0], [R * 1.3, 0.25, R * 1.3], SILVER, { m: 'metal' });
          for (var k = 0; k < 12; k++) {
            var a = k / 12 * TAU, rr = k % 2 ? R * 0.65 : R;
            pen.part(f, 'cone', [Math.cos(a) * rr, k % 2 ? -1.9 : -0.9, Math.sin(a) * rr], [0.5, 1.6, 0.5], CRYSTAL,
                     { rx: Math.PI, m: 'glass', a: 0.85 });
            pen.part(f, 'sph', [Math.cos(a) * rr, k % 2 ? -1.0 : 0.15, Math.sin(a) * rr], [0.35, 0.35, 0.35], '#fff4d8', { m: 'neon' });
          }
          pen.part(f, 'cone', [0, -2.8, 0], [1.0, 2.6, 1.0], ICE_L, { rx: Math.PI, m: 'glass' });
          if (pen.near) {
            for (var s = 0; s < 6; s++) {
              var tw = Math.sin(t * 3 + s * 2.1 + seed);
              if (tw < 0.6) continue;
              var a2 = s / 6 * TAU;
              pen.part(f, 'box', [Math.cos(a2) * R * 1.2, -0.5, Math.sin(a2) * R * 1.2], [tw, 0.08, 0.08], '#ffffff', { m: 'neon' });
            }
          }
        }
      };
    });

    /* Skaters going round the frozen pond far below: the maps' mannequins
       (static/js/game/mannequin.js, through SkySprintFolk) in bobble hats
       and scarves, blades on their boots, striding -- a push back with one
       foot while they glide on the other, the arms swinging against the
       legs -- and leaning into the circle. */
    Rigs.register('icepalace_skaters', function (spec) {
      var R = spec.r || 14, n = spec.n || 4;
      var cols = ['#c8302a', '#3a8ae8', '#2a8a5a', '#c85aff'];
      var KNEE = 0.32;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          var M = global.Mannequin, F = global.SkySprintFolk;
          if (!M || !F) return;
          var B = M.body();
          for (var i = 0; i < n; i++) {
            var a = t * (0.35 + i * 0.04) + i / n * TAU, rr = R * (0.55 + 0.35 * Math.sin(t * 0.3 + i));
            var p = [spec.p[0] + Math.cos(a) * rr, spec.p[1], spec.p[2] + Math.sin(a) * rr];
            var f = frame(p, Math.atan2(-Math.sin(a), Math.cos(a)), 1);
            // a stride each side every ~0.8 s: the pushing leg goes back
            // and straightens, the gliding one stays bent under the body
            var st = t * 3.9 + i * 1.7, sL = Math.max(0, Math.sin(st)), sR = Math.max(0, -Math.sin(st));
            var o = { ll: -KNEE + sL * 0.85, lk: 2 * KNEE * (1 - sL), rl: -KNEE + sR * 0.85, rk: 2 * KNEE * (1 - sR),
                      lean: 0.32, nod: -0.28, sway: 0.1 + Math.sin(st) * 0.08, twist: Math.sin(st) * 0.12,
                      la: Math.sin(st) * 0.75 - 0.2, ra: -Math.sin(st) * 0.75 - 0.2, lx: 0.25, rx: 0.25, t: t,
                      hat: 'beanie', hatColour: cols[i % cols.length], kit: [{ k: 'scarf', c: cols[(i + 1) % cols.length] }] };
            // down by what keeps the gliding blade on the ice
            var glide = sL > sR ? 'r' : 'l', gs = glide === 'l' ? o.ll : o.rl, gk = glide === 'l' ? o.lk : o.rk;
            o.bob = Math.cos(gs) * 1.0 + Math.cos(gs + gk) * (B.leg.size[1] - B.foot.size[1] / 2 - 1.0) + B.foot.size[1] / 2 - B.waist;
            var fr = F.person(pen, f, o);
            if (!fr || !pen.near) continue;
            F.feet(fr, o).forEach(function (ft) {
              pen.part(ft, 'box', [0, -B.foot.size[1] / 2 - 0.12, 0.12], [0.1, 0.24, 1.5], '#d8dce4', { m: 'metal' });
            });
          }
        }
      };
    });

    /* The ice queen on her throne (a mannequin, through SkySprintFolk): a
       crown of ice spires, her cape, her wand; sat forward on the edge of
       the seat, her feet on a stool of ice.  She waves the wand at the
       winners and, in the deep freeze, points it out over the course and
       breathes the frost. */
    Rigs.register('icepalace_queen', function (spec) {
      var waved = -9, breath = 0, S = 1.5;
      // the seat's front edge is 1.9 ahead of the rig, its back rest 2.0
      // behind: she sits with her knees just over the edge, her feet out
      // in front on the stool
      var SIT = 0.5, KNEE = -0.45;
      function wand(pen, h, o) {
        pen.part(h, 'cyl', [0, 0.75, 0.12], [0.12, 1.7, 0.12], SILVER, { m: 'metal' });
        pen.part(h, 'sph', [0, 1.62, 0.12], [0.42, 0.42, 0.42], '#ffffff', { m: 'neon' });
        for (var k = 0; k < 4; k++) {
          pen.part(h, 'cone', [Math.cos(k * Math.PI / 2) * 0.3, 1.62 + Math.sin(k * Math.PI / 2) * 0.3, 0.12],
                   [0.12, 0.3, 0.06], CRYSTAL, { m: 'neon', rz: -k * Math.PI / 2 + Math.PI / 2 });
        }
      }
      return {
        radius: 70,
        event: function (kind, msg) { if (kind === 'cp' && msg && msg.finish) waved = Rigs.clock(); },
        update: function (dt, t, c) { breath = Rigs.approach(breath, twistOn(c) ? 1 : 0, 2, dt); },
        draw: function (pen, t) {
          var base = frame(spec.p, spec.yaw || 0, 1);
          // the stool of ice under her feet, down to the dais
          pen.part(base, 'box', [0, -1.64, 2.75], [2.8, 1.92, 1.9], ICE_L, { m: 'glass', a: 0.9 });
          pen.part(base, 'box', [0, -0.65, 2.75], [2.9, 0.08, 2.0], CRYSTAL, { m: 'glass' });
          var M = global.Mannequin, F = global.SkySprintFolk;
          if (!M || !F) return;
          var f = child(base, [0, 0, SIT], 0, 0, 0);
          var age = t - waved, waving = age < 3;
          var o = M.merge(M.idle(t, 6), { sit: 'chair', seat: 0, scale: S, lean: -0.16, t: t, ll: 0, rl: 0,
                                          lk: KNEE, rk: KNEE, hat: F.HATS.crown, hold: wand, tip: 0 });
          // her left hand on the arm of the throne
          var arm = F.trunk([3.2 / S, 0.98 / S, (0.15 - SIT) / S], o);
          o.aimL = arm;
          if (waving) {
            var wv = M.wave(t * 1.4, -1);
            o.ra = -2.5; o.rx = wv.rx; o.tip = -0.3;
            o.nod = -0.12;
          } else if (breath > 0.05) {
            o.aimR = [-0.9, 1.95 + breath * 0.2, 2.2]; o.tip = -1.2 * breath;
            o.nod = 0.05; o.turn = 0;
          } else {
            // the wand stood up on the other arm of the throne
            o.aimR = F.trunk([-3.1 / S, 1.15 / S, (0.5 - SIT) / S], o);
          }
          var fr = F.person(pen, f, o);
          if (!fr) return;
          F.wear.cape(pen, fr, '#e8f8ff', 0.05, 0.8);
          var tipAt = point(fr.hand.r, [0, 1.62, 0.12]);
          if (waving || breath > 0.1) {
            for (var s = 0; s < 8; s++) {
              var u = (t * 0.8 + s / 8) % 1, a = s * 2.4;
              var p = [tipAt[0] + Math.cos(a) * u * 2, tipAt[1] - u * 2, tipAt[2] + Math.sin(a) * u * 2];
              pen.part(frame(p, t + s, 1), 'box', [0, 0, 0], [0.3, 0.3, 0.3], '#ffffff', { m: 'neon', a: 1 - u });
            }
          }
          // the deep freeze: a breath of frost rolling out over the course
          if (breath > 0.05) {
            var mouth = child(fr.head, [0, 0.35, 0.75], 0, 0, 0);
            for (var b = 0; b < 6; b++) {
              var v = (t * 0.3 + b / 6) % 1;
              pen.part(mouth, 'sph', [0, -v * 1.0, v * 9], [0.7 + v * 4, 0.7 + v * 2, 0.7 + v * 4], '#e8f8ff',
                       { a: 0.35 * breath * (1 - v), m: 'glass' });
            }
          }
        }
      };
    });

    Rigs.register('icepalace_snowglobe', function (spec) {
      var R = spec.r || 1.6, stir = 0;
      return {
        radius: 40,
        update: function (dt, t, c) { stir = Rigs.approach(stir, near(c, spec.p, 6, 6) ? 1 : 0, 1.5, dt); },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, R);
          pen.part(f, 'cyl', [0, 0.4, 0], [2.2, 0.8, 2.2], '#8a5a3a');
          pen.part(f, 'cyl', [0, 0.85, 0], [2.3, 0.1, 2.3], '#d8b050', { m: 'metal' });
          pen.part(f, 'sph', [0, 2.3, 0], [2.8, 2.8, 2.8], '#e8f8ff', { a: 0.3, m: 'glass' });
          // the palace in miniature inside it
          pen.part(f, 'cyl', [0, 1.05, 0], [1.6, 0.3, 1.6], '#f8fcff');
          pen.part(f, 'box', [0, 1.6, 0], [0.8, 0.8, 0.8], CRYSTAL, { m: 'glass' });
          for (var k = 0; k < 4; k++) {
            var a = k / 4 * TAU;
            pen.part(f, 'cone', [Math.cos(a) * 0.5, 2.0, Math.sin(a) * 0.5], [0.25, 0.9, 0.25], CRYSTAL, { m: 'glass' });
          }
          pen.part(f, 'cone', [0, 2.4, 0], [0.4, 1.2, 0.4], ICE_L, { m: 'glass' });
          for (var s = 0; s < 18; s++) {
            var a2 = hash(s * 2.1) * TAU + t * stir * 2, h = (hash(s * 3.7) + (stir > 0.1 ? t * 0.3 * stir : 0)) % 1;
            var rr = 0.3 + hash(s * 5.3) * 0.9;
            var y = stir > 0.1 ? 1.1 + h * 2.4 : 1.15;
            pen.part(f, 'box', [Math.cos(a2) * rr, y, Math.sin(a2) * rr], [0.08, 0.08, 0.08], '#ffffff');
          }
        }
      };
    });

    Rigs.register('icepalace_stars', function (spec) {
      var n = spec.n || 100, R = spec.r || 500;
      return {
        radius: R * 2 + 900,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = hash(i * 1.7) * TAU, el = 0.2 + hash(i * 3.1) * 0.7;
            var x = Math.cos(a) * Math.cos(el) * R, y = Math.sin(el) * R * 0.5, z = Math.sin(a) * Math.cos(el) * R;
            var tw = 0.5 + 0.5 * Math.sin(t * (0.7 + hash(i) * 2) + i), s = (1 + hash(i * 9.1) * 2.2) * tw;
            pen.part(frame([spec.p[0] + x, spec.p[1] + y, spec.p[2] + z], a, 1), 'box', [0, 0, 0], [s, s, s * 0.3], '#f4f8ff',
                     { m: 'neon', a: tw });
          }
        }
      };
    });

    Rigs.register('icepalace_aurora', function (spec) {
      var W = spec.w || 400, n = spec.n || 4, seed = spec.seed || 0;
      return {
        radius: W + 900,
        draw: function (pen, t, c) {
          var bright = twistOn(c) ? 1.5 : 1;
          var f = frame(spec.p, Math.atan2(-spec.p[0], -spec.p[2]) + Math.PI / 2, 1);
          for (var band = 0; band < n; band++) {
            var col = AURORA[(band + Math.floor(seed)) % AURORA.length], segs = 18;
            for (var k = 0; k < segs; k++) {
              var u = (k + 0.5) / segs - 0.5;
              var x = u * W, z = Math.sin(u * 5 + t * 0.15 + band * 1.3 + seed) * 40 + band * 26;
              var h = 60 + 30 * Math.sin(u * 7 + t * 0.4 + band);
              var a = (0.18 + 0.1 * Math.sin(t * 0.7 + k * 0.5 + band)) * bright;
              pen.part(f, 'box', [x, h / 2 + band * 12, z], [W / segs * 1.15, h, 0.4], col, { m: 'neon', a: Math.min(0.55, a) });
              pen.part(f, 'box', [x, h + band * 12 + 6, z], [W / segs * 1.15, 12, 0.4], '#ffffff', { m: 'neon', a: Math.min(0.2, a * 0.5) });
            }
          }
        }
      };
    });

    Rigs.register('icepalace_snow', function (spec) {
      var W = spec.w || 200, D = spec.d || 200, n = spec.n || 100;
      return {
        radius: Math.max(W, D) + 100,
        draw: function (pen, t, c) {
          var fall = twistOn(c) ? 2 : 1;
          for (var i = 0; i < n; i++) {
            var u = (t * 0.04 * fall * (0.7 + hash(i) * 0.6) + hash(i * 3.3)) % 1;
            var x = spec.p[0] + (hash(i * 5.1) - 0.5) * W + Math.sin(t * 0.5 + i) * 3;
            var z = spec.p[2] + (hash(i * 7.9) - 0.5) * D + Math.cos(t * 0.4 + i) * 3;
            var y = spec.p[1] + 70 - u * 90;
            pen.part(frame([x, y, z], t + i, 1), 'box', [0, 0, 0], [0.35, 0.35, 0.35], '#ffffff', { m: 'neon', a: 0.8 });
          }
        }
      };
    });

    Rigs.register('icepalace_comet', function (spec) {
      var R = spec.r || 400;
      return {
        radius: R + 900,
        draw: function (pen, t) {
          for (var k = 0; k < 2; k++) {
            var cyc = Math.floor((t + k * 7) / 14), u = ((t + k * 7) % 14) / 2.2;
            if (u > 1) continue;
            var a = hash(cyc * 3.1 + k) * TAU, el = hash(cyc * 5.7 + k) * 0.5;
            var dir = [Math.cos(a + 1.2), -0.35, Math.sin(a + 1.2)];
            var p0 = [spec.p[0] + Math.cos(a) * R * 0.8, spec.p[1] + el * 120, spec.p[2] + Math.sin(a) * R * 0.8];
            for (var s = 0; s < 8; s++) {
              var v = Math.max(0, u - s * 0.025);
              var p = [p0[0] + dir[0] * v * 260, p0[1] + dir[1] * v * 260, p0[2] + dir[2] * v * 260];
              pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [3 - s * 0.3, 3 - s * 0.3, 3 - s * 0.3], '#f4fbff', { m: 'neon', a: (1 - s / 8) * (1 - u) });
            }
          }
        }
      };
    });

    Rigs.register('icepalace_fairies', function (spec) {
      var R = spec.r || 16, n = spec.n || 8, seed = spec.seed || 0;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var k = i + seed * 9, a = t * (0.5 + hash(k) * 0.6) * (i % 2 ? 1 : -1) + hash(k * 2.2) * TAU;
            var p = [spec.p[0] + Math.cos(a) * R * (0.4 + 0.6 * hash(k * 3.3)), spec.p[1] + Math.sin(t * 1.7 + k) * 4,
                     spec.p[2] + Math.sin(a) * R * (0.4 + 0.6 * hash(k * 4.4))];
            var f = frame(p, a, 1), flap = Math.sin(t * 40 + k) * 0.6;
            pen.part(f, 'sph', [0, 0, 0], [0.4, 0.6, 0.4], '#e8f8ff', { m: 'neon' });
            pen.part(child(f, [0, 0.2, 0], 0, 0, flap), 'box', [0.4, 0, 0], [0.7, 0.05, 0.5], '#bfefff', { a: 0.6, m: 'glass' });
            pen.part(child(f, [0, 0.2, 0], 0, 0, -flap), 'box', [-0.4, 0, 0], [0.7, 0.05, 0.5], '#bfefff', { a: 0.6, m: 'glass' });
            for (var s = 1; s < 4; s++) {
              pen.part(frame([p[0] - Math.cos(a + Math.PI / 2) * s * 0.6, p[1] - s * 0.1, p[2] - Math.sin(a + Math.PI / 2) * s * 0.6], 0, 1),
                       'box', [0, 0, 0], [0.15, 0.15, 0.15], '#ffffff', { m: 'neon', a: 1 - s * 0.3 });
            }
          }
        }
      };
    });

    Rigs.register('icepalace_wolf', function (spec) {
      var howled = -9, wasOn = false, seed = spec.seed || 0;
      var howl = function (c, t) { howled = t; if (c && c.sound) c.sound('ss_icepalace_howl', spec.p, 0.7); };
      return {
        radius: 120,
        update: function (dt, t, c) {
          var on = twistOn(c);
          if (on && !wasOn) howl(c, t);
          wasOn = on;
          if (t - howled > 24 + seed * 5 && Math.sin(t * 0.11 + seed) > 0.995) howl(c, t);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1.8), age = t - howled, up = age < 3 ? Math.min(1, age * 3) * (1 - Math.max(0, age - 2.5) * 2) : 0;
          pen.part(f, 'box', [0, 2.0, 0], [1.6, 1.6, 3.4], '#dfeaf4');
          for (var k = 0; k < 4; k++) pen.part(f, 'box', [k % 2 ? 0.5 : -0.5, 0.7, k < 2 ? 1.2 : -1.2], [0.45, 1.4, 0.45], '#c8d8e8');
          pen.part(child(f, [0, 2.4, -1.7], -0.6 + Math.sin(t * 2) * 0.2, 0, 0), 'box', [0, 0, -0.8], [0.5, 0.5, 1.8], '#f4f8ff');
          var neck = child(f, [0, 2.6, 1.6], -0.5 - up * 0.7, 0, 0);
          pen.part(neck, 'box', [0, 0.5, 0.2], [1.0, 1.4, 1.0], '#dfeaf4');
          var h = child(neck, [0, 1.2, 0.5], -up * 0.3, 0, 0);
          pen.part(h, 'box', [0, 0, 0.3], [1.1, 1.0, 1.2], '#e8f0f8');
          pen.part(h, 'box', [0, -0.2, 1.1], [0.6, 0.5, 0.9], '#e8f0f8');
          pen.part(h, 'cone', [-0.35, 0.7, 0.1], [0.3, 0.6, 0.3], '#e8f0f8');
          pen.part(h, 'cone', [0.35, 0.7, 0.1], [0.3, 0.6, 0.3], '#e8f0f8');
          pen.part(h, 'box', [-0.28, 0.15, 0.9], [0.14, 0.1, 0.04], '#5ad8ff', { m: 'neon' });
          pen.part(h, 'box', [0.28, 0.15, 0.9], [0.14, 0.1, 0.04], '#5ad8ff', { m: 'neon' });
          if (up > 0.2 && pen.near) {
            for (var s = 0; s < 3; s++) {
              var u = (age * 0.8 + s / 3) % 1;
              pen.part(h, 'torus', [0, 0.4 + u * 3, 1.4 + u * 2], [1 + u * 4, 0.1, 1 + u * 4], '#bfefff', { rx: Math.PI / 2 - 0.6, a: 0.5 * (1 - u), m: 'neon' });
            }
          }
        }
      };
    });

    Rigs.register('icepalace_fountain', function (spec) {
      var R = spec.r || 5;
      return {
        radius: 80,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          pen.part(f, 'cyl', [0, 0.6, 0], [3.0, 1.2, 3.0], CRYSTAL, { m: 'glass' });
          pen.part(f, 'cyl', [0, 2.4, 0], [1.0, 3.0, 1.0], CRYSTAL, { m: 'glass' });
          // the jets: crystals growing along their arcs, shattering, growing again
          var grow = (t * 0.12) % 1;
          for (var j = 0; j < 6; j++) {
            var a = j / 6 * TAU;
            for (var k = 0; k < 8; k++) {
              var u = k / 8;
              if (u > grow) break;
              var p = [Math.cos(a) * u * R * 1.6, 4 + Math.sin(u * Math.PI) * R * 1.2 - u * 3, Math.sin(a) * u * R * 1.6];
              pen.part(f, 'sph', p, [0.7 - u * 0.3, 0.7 - u * 0.3, 0.7 - u * 0.3], ICE_L, { m: 'glass', a: 0.9 });
            }
          }
          if (grow > 0.92) {
            for (var s = 0; s < 10; s++) {
              var sa = s * 2.6;
              pen.part(f, 'box', [Math.cos(sa) * R, 2 + (grow - 0.92) * 40, Math.sin(sa) * R], [0.3, 0.3, 0.3], '#ffffff', { m: 'neon' });
            }
          }
        }
      };
    });
  }

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('ss_icepalace_howl', function (vol) {
      this.tone({ type: 'sine', freq: 300, freqEnd: 620, dur: 0.6, gain: 0.08 * vol });
      this.later(550, function () { this.tone({ type: 'sine', freq: 620, freqEnd: 360, dur: 1.6, gain: 0.08 * vol }); });
      this.later(550, function () { this.tone({ type: 'triangle', freq: 310, freqEnd: 180, dur: 1.6, gain: 0.03 * vol }); });
    });
    GA.register('ss_icepalace_chime', function (vol) {
      [2093, 2637, 3136, 2637].forEach(function (f, i) {
        this.later(i * 90, function () { this.tone({ type: 'sine', freq: f, dur: 0.6, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('ss_icepalace_crack', function (vol) {
      this.noise({ filter: 'highpass', freq: 1800, freqEnd: 600, dur: 0.25, gain: 0.25 * vol });
      this.tone({ type: 'square', freq: 90, freqEnd: 40, dur: 0.2, gain: 0.08 * vol });
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, lerp = K.lerp, outBack = K.outBack, between = K.between;
    var additive = K.additive, dot = K.dot, roundRect = K.roundRect, wobble = K.wobble;
    var SSI = global.SkySprintScenes || {};
    var racer = SSI.racer || function (ctx, x, y, s) {
      ctx.fillStyle = '#f5cd30'; ctx.fillRect(x - 10 * s, y - 100 * s, 20 * s, 20 * s);
      ctx.fillStyle = '#c4281c'; ctx.fillRect(x - 14 * s, y - 80 * s, 28 * s, 40 * s);
      ctx.fillStyle = '#0d69ac'; ctx.fillRect(x - 12 * s, y - 40 * s, 24 * s, 40 * s);
    };
    var titleText = SSI.titleText || function (ctx, text, x, y, max, size0, fill) {
      ctx.font = 'bold ' + (size0 || 90) + 'px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = fill; ctx.fillText(text, x, y); ctx.textAlign = 'left';
    };
    var spireGlyph = function (ctx, x, base, w, h, col) {
      ctx.fillStyle = col;
      ctx.fillRect(x - w / 2, base - h, w, h);
      ctx.beginPath(); ctx.moveTo(x - w * 0.7, base - h); ctx.lineTo(x, base - h - w * 2.6); ctx.lineTo(x + w * 0.7, base - h); ctx.fill();
    };

    Intro.register('ss_icepalace', {
      name: 'Aurora Ice Palace',
      tagline: 'Skate the ballroom, swing the chandeliers, ride the luge -- and keep your feet on the black ice.',
      accent: '#5ad8ff',
      cues: [[0.3, 'ss_icepalace_chime', 0.7], [1.2, 'ss_icepalace_howl', 0.5], [2.0, 'ss_icepalace_crack', 0.6],
             [2.8, 'ss_icepalace_chime', 0.6], [3.8, 'ss_twist_deep_freeze', 0.3]],
      shakes: [[2.0, 3, 0.25]],
      tagY: 640, tagAt: 3.3,
      setup: function (r) {
        var d = { stars: [], flakes: [] };
        for (var i = 0; i < 90; i++) d.stars.push([between(r, 0, VW), between(r, 0, 480), between(r, 1, 3), between(r, 0, 6)]);
        for (var f = 0; f < 70; f++) d.flakes.push([between(r, 0, VW), between(r, 0, VH), between(r, 1.5, 4), between(r, 0.5, 1.5)]);
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#020818'); sky.addColorStop(0.6, '#0e2a4a'); sky.addColorStop(1, '#2a5a7a');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        d.stars.forEach(function (s) {
          ctx.fillStyle = 'rgba(240,248,255,' + (0.4 + 0.6 * Math.abs(Math.sin(t * 1.4 + s[3]))) + ')';
          ctx.fillRect(s[0], s[1], s[2], s[2]);
        });
        // the aurora: ribbons of light rippling
        additive(ctx, function () {
          ['rgba(90,255,154,', 'rgba(58,216,255,', 'rgba(200,90,255,'].forEach(function (col, b) {
            for (var k = 0; k < 40; k++) {
              var x = k / 40 * VW, y = 120 + b * 60 + Math.sin(k * 0.3 + t * 0.8 + b) * 40;
              var h = 160 + Math.sin(k * 0.5 + t + b * 2) * 60;
              var g = ctx.createLinearGradient(x, y, x, y + h);
              g.addColorStop(0, col + '0)'); g.addColorStop(0.4, col + '0.35)'); g.addColorStop(1, col + '0)');
              ctx.fillStyle = g; ctx.fillRect(x, y, VW / 40 + 2, h);
            }
          });
        });
        // the palace: spires of ice on a floe
        ctx.fillStyle = '#bfe8ff'; ctx.globalAlpha = 0.9;
        [[900, 120, 26, 280], [980, 140, 34, 380], [1070, 120, 30, 320], [1160, 140, 24, 240], [1240, 120, 20, 200],
         [820, 140, 18, 180]].forEach(function (s, i) { spireGlyph(ctx, s[0], 700, s[2], s[3], i % 2 ? '#9ad8ff' : '#d8f4ff'); });
        ctx.globalAlpha = 1;
        ctx.fillStyle = '#e8f8ff'; ctx.fillRect(760, 690, 560, 40);
        ctx.fillStyle = '#8ac8f0'; ctx.beginPath(); ctx.moveTo(760, 730); ctx.lineTo(1320, 730); ctx.lineTo(1040, 800); ctx.fill();
        // the luge winding down, a racer riding it
        ctx.strokeStyle = 'rgba(200,240,255,0.9)'; ctx.lineWidth = 16;
        ctx.beginPath(); ctx.moveTo(1180, 360); ctx.bezierCurveTo(1400, 420, 1300, 560, 1060, 540);
        ctx.bezierCurveTo(800, 520, 720, 640, 600, 660); ctx.stroke();
        var u = seg(t, 0.8, 3.2), lu = u;
        var bx = function (a, b, c2, d2, s) { var m = 1 - s; return m * m * m * a + 3 * m * m * s * b + 3 * m * s * s * c2 + s * s * s * d2; };
        var rx, ry;
        if (lu < 0.5) { var s1 = lu * 2; rx = bx(1180, 1400, 1300, 1060, s1); ry = bx(360, 420, 560, 540, s1); }
        else { var s2 = (lu - 0.5) * 2; rx = bx(1060, 800, 720, 600, s2); ry = bx(540, 520, 640, 660, s2); }
        if (u > 0 && u < 1) racer(ctx, rx, ry, 0.6, t, 0, true);
        // a chandelier swinging in the foreground, a racer riding it
        var sw = Math.sin(t * 1.6) * 0.6;
        ctx.save(); ctx.translate(360, 60); ctx.rotate(sw);
        ctx.strokeStyle = '#c8d8e8'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 380); ctx.stroke();
        ctx.fillStyle = '#c8d8e8'; ctx.beginPath(); ctx.ellipse(0, 400, 110, 18, 0, 0, Math.PI * 2); ctx.fill();
        for (var k = 0; k < 9; k++) {
          ctx.fillStyle = k % 2 ? '#a8e0ff' : '#eaf8ff';
          ctx.beginPath(); ctx.moveTo(-96 + k * 24, 410); ctx.lineTo(-88 + k * 24, 460 + (k % 2) * 16); ctx.lineTo(-80 + k * 24, 410); ctx.fill();
        }
        racer(ctx, 0, 390, 0.7, t, 0, false);
        ctx.restore();
        // snow drifting down across it all
        ctx.fillStyle = 'rgba(255,255,255,0.85)';
        d.flakes.forEach(function (f) {
          var y = (f[1] + t * 60 * f[3]) % VH, x = f[0] + Math.sin(t + f[1]) * 20;
          ctx.fillRect(x, y, f[2], f[2]);
        });
      },
      title: function (ctx, t, d, run) {
        // a plaque of carved ice, frost round its edge
        var at = 1.1, k = outBack(seg(t, at, at + 0.5), 1.3);
        ctx.save();
        ctx.translate(800, 200 - (1 - k) * 400);
        ctx.rotate(wobble(t, at + 0.5, 0.02, 6, 2.0));
        ctx.globalAlpha = run.alpha;
        var g = ctx.createLinearGradient(0, -100, 0, 100);
        g.addColorStop(0, 'rgba(230,248,255,0.95)'); g.addColorStop(1, 'rgba(150,210,245,0.95)');
        ctx.fillStyle = g; roundRect(ctx, -560, -100, 1120, 200, 30); ctx.fill();
        ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 6; roundRect(ctx, -540, -82, 1080, 164, 22); ctx.stroke();
        for (var s = 0; s < 14; s++) {
          ctx.fillStyle = '#ffffff';
          var sx = -520 + s * 80;
          ctx.beginPath(); ctx.moveTo(sx, 100); ctx.lineTo(sx + 10, 130 + (s % 3) * 10); ctx.lineTo(sx + 20, 100); ctx.fill();
        }
        ctx.font = 'bold 26px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#2a6aa8'; ctx.fillText('SKY SPRINT', 0, -58);
        titleText(ctx, (run.info.name || 'Aurora Ice Palace').toUpperCase(), 0, 18, 960, 96, '#1a4a8a', '#ffffff', 8);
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
    Thumbs.registerWorld('ss_icepalace', {
      sky: { top: '#04102a', horizon: '#1a4a6a', sun: [0.3, 0.45, -0.7], clouds: 0.3, tint: '#d8f4ff' },
      camera: [[36, 20, 46], [-4, 10, -8], 54],
      build: function (parts, k) {
        for (var i = 0; i < 30; i++) {
          var a = Math.sin(i * 12.9898) * 43758.5453, f = a - Math.floor(a);
          var b2 = Math.sin(i * 78.233) * 12345.678, g = b2 - Math.floor(b2);
          k.shape('sph', [(f - 0.5) * 260, -18 + (i % 3), (g - 0.5) * 160 - 20], [24, 7, 18], i % 2 ? '#c8e0f4' : '#a8c8e4');
        }
        // the ballroom's ice, the swan, the pillars, a chandelier
        k.box([-4, -0.6, -6], [44, 1.2, 30], '#cfeeff', { m: 'glass' });
        k.box([-4, -2.6, -6], [42, 3, 28], '#8ac8f0');
        k.box([6, 1.0, -6], [4.4, 2.0, 4.4], '#8ac8f0', { m: 'glass' });
        k.shape('sph', [6, 3.4, -6], [3.6, 2.8, 5.0], '#eaf8ff', { m: 'glass' });
        for (var n = 0; n < 5; n++) k.box([6, 4.6 + n * 0.9, -4.2 - n * 0.15], [0.8, 0.9, 0.8], '#eaf8ff', { m: 'glass' });
        [[-22, -20], [14, -20], [-22, 8], [14, 8]].forEach(function (p) {
          k.shape('cyl', [p[0], 10, p[1]], [2.4, 20, 2.4], '#a8e0ff', { m: 'glass' });
          k.shape('cone', [p[0], 23, p[1]], [2.6, 6, 2.6], '#eaf8ff', { m: 'glass' });
        });
        k.shape('torus', [-6, 16, -6], [6, 0.3, 6], '#c8d8e8', { m: 'metal' });
        for (var c2 = 0; c2 < 10; c2++) {
          var ca = c2 / 10 * Math.PI * 2;
          k.shape('cone', [-6 + Math.cos(ca) * 3, 15, -6 + Math.sin(ca) * 3], [0.5, 1.6, 0.5], '#a8e0ff', { r: [Math.PI, 0, 0], m: 'glass' });
        }
        // spires behind, the aurora's green over them
        [[-30, -40, 30], [-10, -44, 40], [12, -40, 34], [30, -36, 24]].forEach(function (s) {
          k.shape('cyl', [s[0], s[2] / 2 - 4, s[1]], [5, s[2], 5], '#a8e0ff', { m: 'glass' });
          k.shape('cone', [s[0], s[2] - 4 + 6, s[1]], [5.4, 12, 5.4], '#eaf8ff', { m: 'glass' });
        });
        for (var b = 0; b < 8; b++) k.box([-40 + b * 11, 42 + Math.sin(b) * 4, -60], [11, 26, 0.4], b % 2 ? '#5aff9a' : '#3ad8ff', { a: 0.3, m: 'neon' });
        who(k, -8, -2, 1.9, 'red', { y: 0, anim: 'run', time: 0.3 });
        who(k, -16, -12, 1.4, 'blue', { y: 0, anim: 'jump', time: 0.5 });
        who(k, 18, 2, -1.8, 'red', { y: 0, anim: 'run', time: 0.6 });
      }
    });
  }
})(window);
