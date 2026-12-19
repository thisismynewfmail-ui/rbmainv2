/* Music Box Symphony (app/game/maps/events/sky_sprint/musicbox.py): a
   music box the size of a cathedral, open in the twilight.  This script
   carries the course's moving scenery, its arrival scene and its
   world-page picture:

     musicbox_conductor  a conductor beating time on the beat clock -- the
                         one by the note floor points his baton at the
                         note he is calling, in its colour
     musicbox_candle     candle flames flickering on the candlestick
     musicbox_strings    the piano's strings, ringing when a hammer strikes
     musicbox_monkey     the cymbal monkey on the piano (clashes when a
                         racer comes by, or gets punched off the keys)
     musicbox_tick       the metronome's scale: a needle and a tick at each
                         end of the swing
     musicbox_glint      the light sweeping across the lid's mirror
     musicbox_comb       the comb's teeth ringing as the cylinder's pins
                         pluck them
     musicbox_gears      a gear train turning (on a wall, or lying flat)
     musicbox_fan        the governor's air brake whirring
     musicbox_watch      a pocket watch keeping real time
     musicbox_dancers    porcelain couples waltzing round on a turntable
     musicbox_key        the winding key turning in the box's end
     musicbox_ballerina  the ballerina pirouetting, her ribbon (the sweeper)
                         twirled from her hand
     musicbox_cymbal     a hi-hat on its stand, crashing for checkpoints
     musicbox_pipes      the bandstand's organ pipes breathing a chord
     musicbox_gramophone a gramophone playing the winners home
     musicbox_bird       a clockwork songbird in her cage: she sings to
                         whoever stands by her
     musicbox_stars      the first stars
     musicbox_moon       a sleepy crescent moon in a nightcap (the twist
                         wakes him)
     musicbox_notes      notes drifting up out of the music
     musicbox_pages      sheets of music blowing round the sky
     musicbox_staff      a staff of gold lines curling through the sky,
                         notes riding along it
     musicbox_harp       a harp playing itself
     musicbox_violin     a violin playing itself
     musicbox_horn       a trumpet that sounds the crescendo
     musicbox_spot       a spotlight on a player of the piece */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var SKIN = '#f5cd30';      // (the arrival scene's stand-in racer, drawn flat)
  var GOLD = '#e8c060', INK = '#1a1a24', PINK = '#ff8ab8', ROSE = '#7a2a1c', IVORY = '#f8f0dc';
  var NOTE_COLOURS = ['#e8303a', '#ffc83a', '#3a9ae8', '#9a5ae8'];

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, point = Rigs.point;
    var SS = function () { return global.SkySprintScenes || {}; };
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
    var clocks = function (ctx) {
      return (ctx && ctx.clocks ? ctx.clocks() : null) || { ht: Rigs.clock(), hc: Rigs.clock(), lc: Rigs.clock(), bt: Rigs.clock() };
    };
    var extra = function (ctx) { return (ctx && ctx.extra ? ctx.extra() : null) || {}; };

    /* A music note in frame f: a squashed head, a stem, a flag or two. */
    var note = function (pen, f, col, two, a) {
      var o = a === undefined ? null : { a: a };
      pen.part(f, 'sph', [0, 0, 0], [1.3, 1.0, 0.7], col, o);
      pen.part(f, 'box', [0.55, 1.5, 0], [0.18, 3.0, 0.18], col, o);
      pen.part(f, 'box', [0.95, 2.7, 0], [0.8, 0.3, 0.16], col, o);
      if (two) {
        pen.part(f, 'box', [1.9, 2.75, 0], [1.9, 0.3, 0.16], col, o);
        pen.part(f, 'sph', [2.75, 0.1, 0], [1.3, 1.0, 0.7], col, o);
        pen.part(f, 'box', [3.3, 1.5, 0], [0.18, 3.0, 0.18], col, o);
      }
    };

    /* The conductors are the maps' mannequins (static/js/game/mannequin.js,
       through SkySprintFolk): a bow tie and the baton say who they are. */
    var Folk = function () { return global.SkySprintFolk; };

    // -------------------------------------------------------- the overture
    /* A conductor on his box beating time on the beat clock -- down, in,
       out, up, the baton hand going through the pattern, the left hand
       shaping the phrase -- and the one by the note floor raises the baton
       at the note he is calling, its tip lit in its colour. */
    Rigs.register('musicbox_conductor', function (spec) {
      var s = spec.big ? 1.6 : 1.25, called = -1, flare = 0;
      // where the baton hand goes on each beat of the bar (in the trunk)
      var BEATS = [[-0.35, 0.85, 1.65], [0.45, 1.3, 1.6], [-1.45, 1.45, 1.45], [-0.55, 2.55, 1.25]];
      return {
        radius: 60,
        update: function (dt, t, c) {
          var cf = (extra(c).colours || [])[0], fn = SS().colourState;
          var st = cf && fn ? fn(cf, clocks(c).bt) : null;
          called = st && st.s > 0 && !spec.big ? st.c : -1;
          flare = Rigs.approach(flare, called >= 0 ? 1 : 0, 6, dt);
        },
        draw: function (pen, t, c) {
          var M = global.Mannequin, F = Folk();
          if (!M || !F) return;
          var f = frame(spec.p, spec.yaw || 0, 1), bt = clocks(c).bt;
          var beat = bt * 2.0, ph = beat % 1, which = Math.floor(beat) % 4;
          var a0 = BEATS[which], a1 = BEATS[(which + 1) % 4], e = ph * ph * (3 - 2 * ph);
          var hand = [a0[0] + (a1[0] - a0[0]) * e, a0[1] + (a1[1] - a0[1]) * e, a0[2] + (a1[2] - a0[2]) * e];
          // raised high at the note he is calling
          var up = [-0.8, 3.7, 1.1];
          hand = [hand[0] + (up[0] - hand[0]) * flare, hand[1] + (up[1] - hand[1]) * flare, hand[2] + (up[2] - hand[2]) * flare];
          var lift = Math.sin(bt * Math.PI * 0.5);
          var o = { scale: s, t: t, ll: 0, rl: 0, aimR: hand, aimL: [1.2, 1.25 + lift * 0.35, 1.5],
                    nod: Math.sin(beat * Math.PI) * 0.07 - 0.04 - flare * 0.15, turn: Math.sin(bt * 0.37) * 0.25 * (1 - flare),
                    lean: 0.05 + Math.max(0, Math.sin(beat * Math.PI * 2)) * 0.03 };
          var fr = F.person(pen, f, o);
          if (!fr) return;
          F.wear.bowtie(pen, fr);
          // the baton, carrying on from his fingers
          var arm = fr.arm.r;
          pen.part(arm, 'cyl', [0, -2.8, 0.06], [0.08, 1.5, 0.08], '#ffffff');
          pen.part(arm, 'cyl', [0, -2.05, 0.04], [0.16, 0.3, 0.16], '#e8d8b0');
          if (called >= 0) {
            var col = NOTE_COLOURS[called % NOTE_COLOURS.length];
            pen.part(arm, 'sph', [0, -3.55, 0.06], [0.5, 0.5, 0.5], col, { m: 'neon' });
            pen.part(arm, 'sph', [0, -3.55, 0.06], [1.5, 1.5, 1.5], col, { a: 0.25 * flare, m: 'neon' });
          }
        }
      };
    });

    Rigs.register('musicbox_candle', function (spec) {
      var n = spec.n || 1, gap = spec.gap || 3;
      return {
        radius: 30,
        draw: function (pen, t) {
          var base = frame(spec.p, spec.yaw || 0, 1);
          for (var i = 0; i < n; i++) {
            var x = (i - (n - 1) / 2) * gap;
            var fl = 0.85 + 0.12 * Math.sin(t * 13 + i * 2.1) + 0.06 * Math.sin(t * 31 + i * 5);
            var f = child(base, [x, 0, 0], 0, 0, 0);
            var lean = child(f, [0, 0, 0], Math.sin(t * 3 + i) * 0.08, 0, Math.sin(t * 2.3 + i) * 0.06);
            pen.part(f, 'box', [0, -0.15, 0], [0.08, 0.3, 0.08], '#2a1a10');
            pen.part(lean, 'cone', [0, 0.55 * fl, 0], [0.55, 1.2 * fl, 0.55], '#ffb43a', { m: 'neon' });
            pen.part(lean, 'cone', [0, 0.38 * fl, 0], [0.28, 0.65 * fl, 0.28], '#fff4c8', { m: 'neon' });
            if (pen.near) pen.part(f, 'sph', [0, 0.6, 0], [2.4 * fl, 2.4 * fl, 2.4 * fl], '#ffcc6a', { a: 0.13, m: 'neon' });
          }
        }
      };
    });

    // --------------------------------------------------------- the piano
    Rigs.register('musicbox_strings', function (spec) {
      var w = spec.w || 16, d = spec.d || 50, n = 26, ring = 0;
      return {
        radius: d / 2 + 30,
        update: function (dt, t, c) {
          var pus = extra(c).punchers || [], fn = SS().puncherExt, hc = clocks(c).hc, hit = 0;
          for (var i = 0; fn && i < pus.length; i++) {
            if (pus[i].look === 'hammer' && fn(pus[i], hc) > 0.6) hit = 1;
          }
          ring = Math.max(ring - dt * 1.6, hit);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          for (var i = 0; i < n; i++) {
            var x = -w / 2 + (i + 0.5) * w / n;
            var wob = ring * Math.sin(t * 70 + i * 1.3) * 0.08;
            pen.part(f, 'box', [x, wob, 0], [0.09, 0.09, d * (0.55 + 0.45 * (i / n))], i % 3 ? '#e8c878' : '#c8d0dc', { m: 'metal' });
            if (ring > 0.05 && pen.near && i % 2 === 0) {
              pen.part(f, 'box', [x, 0, 0], [0.4, 0.24, d * 0.5], '#fff4c8', { a: 0.18 * ring, m: 'neon' });
            }
          }
          // the dampers: felt blocks lifting off the strings when they ring
          for (var k = 0; k < 9; k++) {
            pen.part(f, 'box', [-w / 2 + (k + 0.5) * w / 9, 0.4 + ring * 0.8, -d / 2 + 2.2], [1.4, 0.6, 1.4], '#2a2228');
          }
        }
      };
    });

    Rigs.register('musicbox_monkey', function (spec) {
      var clash = -9, lastNear = -9;
      var bang = function (c, t) {
        clash = t;
        if (c && c.sound) c.sound('ss_musicbox_cymbal', spec.p, 0.4);
      };
      return {
        radius: 40,
        update: function (dt, t, c) {
          if (near(c, spec.p, 24, 16) && t - lastNear > 2.2) { lastNear = t; bang(c, t); }
        },
        event: function (kind, msg, c) { if (kind === 'punch') bang(c, Rigs.clock()); },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1.1), age = t - clash;
          var shut = age < 0.25 ? 1 - age / 0.25 : 0, open = 1 - shut;
          var bob = Math.sin(t * 3) * 0.05 + shut * 0.15;
          // body, vest, fez
          pen.part(f, 'box', [0, 1.1 + bob, 0], [1.6, 1.8, 1.2], '#8a5a2a');
          pen.part(f, 'box', [0, 1.2 + bob, 0.05], [1.66, 1.2, 1.26], '#c8302a');
          pen.part(f, 'box', [-0.45, 0.25, 0], [0.6, 0.6, 0.8], '#6a4220');
          pen.part(f, 'box', [0.45, 0.25, 0], [0.6, 0.6, 0.8], '#6a4220');
          var h = child(f, [0, 2.6 + bob, 0], 0, Math.sin(t * 1.4) * 0.3, shut * 0.1);
          pen.part(h, 'sph', [0, 0, 0], [1.5, 1.4, 1.3], '#8a5a2a');
          pen.part(h, 'sph', [0, -0.15, 0.45], [1.0, 0.9, 0.6], '#f0d8b0');
          var eye = 0.22 + shut * 0.12;
          pen.part(h, 'sph', [-0.28, 0.12, 0.72], [eye, eye, eye], '#ffffff');
          pen.part(h, 'sph', [0.28, 0.12, 0.72], [eye, eye, eye], '#ffffff');
          pen.part(h, 'box', [-0.28, 0.12, 0.8], [0.08, 0.08, 0.04], '#1a1a1a');
          pen.part(h, 'box', [0.28, 0.12, 0.8], [0.08, 0.08, 0.04], '#1a1a1a');
          pen.part(h, 'box', [0, -0.42, 0.74], [0.4, 0.08 + shut * 0.15, 0.04], '#5a1a1a');
          pen.part(h, 'sph', [-0.8, 0.1, 0], [0.5, 0.5, 0.3], '#f0d8b0');
          pen.part(h, 'sph', [0.8, 0.1, 0], [0.5, 0.5, 0.3], '#f0d8b0');
          pen.part(h, 'cyl', [0, 0.82, 0], [0.8, 0.5, 0.8], '#c8302a');
          pen.part(h, 'box', [0.3, 0.9, 0], [0.06, 0.4, 0.06], '#1a1a1a');
          // the arms, the cymbals clapping together
          for (var side = -1; side <= 1; side += 2) {
            var arm = child(f, [side * 1.0, 1.7 + bob, 0.2], -1.1, 0, side * (0.2 + open * 0.55));
            pen.part(arm, 'box', [0, -0.55, 0], [0.45, 1.2, 0.45], '#8a5a2a');
            pen.part(arm, 'cyl', [-side * 0.3, -1.25, 0], [1.1, 0.1, 1.1], GOLD, { rz: side * 1.4, m: 'metal' });
          }
          if (age < 0.3 && pen.near) pen.part(f, 'sph', [0, 1.9, 0.9], [2.2, 2.2, 2.2], '#fff4c8', { a: 0.4 * (1 - age / 0.3), m: 'neon' });
        }
      };
    });

    // ------------------------------------------------------ the metronome
    Rigs.register('musicbox_tick', function (spec) {
      var last = 0, flash = -9;
      var metro = function (c) {
        var list = extra(c).carriers || [];
        for (var i = 0; i < list.length; i++) if (list[i].look === 'metronome') return list[i];
        return null;
      };
      return {
        radius: 60,
        update: function (dt, t, c) {
          var cr = metro(c), fn = SS().phaseOf;
          if (!cr || !fn) return;
          var x = fn(clocks(c).hc, cr.period, cr.ph), side = Math.sin(TAU * x) > 0 ? 1 : -1;
          if (side !== last) {
            if (last !== 0) { flash = t; if (c && c.sound) c.sound('ss_musicbox_tick', spec.p, 0.6); }
            last = side;
          }
        },
        draw: function (pen, t, c) {
          var cr = metro(c), fn = SS().phaseOf, th = 0;
          if (cr && fn) th = Math.sin(TAU * fn(clocks(c).hc, cr.period, cr.ph)) * 0.6;
          var f = frame(spec.p, 0, 1);
          var needle = child(f, [-0.06, -2.4, 0], th, 0, 0);
          pen.part(needle, 'box', [0, 2.2, 0], [0.06, 4.4, 0.18], '#c8302a');
          pen.part(f, 'cyl', [-0.08, -2.4, 0], [0.5, 0.1, 0.5], GOLD, { rz: Math.PI / 2, m: 'metal' });
          var age = t - flash;
          if (age < 0.3) pen.part(f, 'sph', [0, 2.6, 0], [1.2, 1.2, 1.2], '#fff0a0', { a: 1 - age / 0.3, m: 'neon' });
        }
      };
    });

    // ----------------------------------------------------- the music box
    Rigs.register('musicbox_glint', function (spec) {
      var W = spec.w || 100, H = spec.h || 50;
      return {
        radius: W / 2 + 120,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          var u = ((t * 0.09) % 1.4) - 0.2;
          if (u > 0 && u < 1) {
            var x = -W / 2 + u * W;
            pen.part(f, 'box', [x, 0, 0], [6, H * 1.1, 0.05], '#ffffff', { rz: 0.5, a: 0.16 * Math.sin(u * Math.PI), m: 'neon' });
            pen.part(f, 'box', [x + 5, 0, 0], [1.6, H * 1.1, 0.05], '#ffffff', { rz: 0.5, a: 0.12 * Math.sin(u * Math.PI), m: 'neon' });
          }
          for (var k = 0; k < 9; k++) {
            var tw = Math.max(0, Math.sin(t * 1.3 + k * 2.7));
            if (tw < 0.6) continue;
            var sx = (hash(k * 3.1) - 0.5) * W * 0.9, sy = (hash(k * 5.7) - 0.5) * H * 0.9;
            pen.part(f, 'box', [sx, sy, 0.06], [2.2 * tw, 0.18, 0.04], '#ffffff', { m: 'neon', a: tw });
            pen.part(f, 'box', [sx, sy, 0.06], [0.18, 2.2 * tw, 0.04], '#ffffff', { m: 'neon', a: tw });
          }
        }
      };
    });

    Rigs.register('musicbox_comb', function (spec) {
      var n = spec.n || 18, pitch = spec.pitch || 2.1, plinked = -9;
      return {
        radius: 60,
        update: function (dt, t, c) {
          if (t - plinked > 0.45 && near(c, [spec.p[0] + n * pitch / 2, spec.p[1], spec.p[2]], 30, 14)) {
            plinked = t;
            if (c && c.sound) c.sound('ss_musicbox_plink', spec.p, 0.25);
          }
        },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          for (var k = 0; k < n; k++) {
            // a tune: each tooth plucked in its turn, ringing a while
            var at = (t * 3.2 + hash(k * 7.7) * 16) % 16, ring = at < 1.2 ? 1 - at / 1.2 : 0;
            var y = ring * Math.sin(t * 60 + k) * 0.25;
            pen.part(f, 'box', [k * pitch, y, 0.4], [1.2, 0.3, 1.0], '#eef2fa', { m: 'metal' });
            if (ring > 0.2 && pen.near) pen.part(f, 'sph', [k * pitch, 0.2, 0.2], [1.0, 1.0, 1.0], '#fff8d8', { a: 0.45 * ring, m: 'neon' });
          }
        }
      };
    });

    /* A gear in frame f, turning by ``a``, radius R, its teeth round it. */
    var gear = function (pen, f, R, a, col, flat) {
      var g = flat ? child(f, [0, 0, 0], 0, a, 0) : child(f, [0, 0, 0], 0, 0, a);
      var rx = flat ? 0 : Math.PI / 2;
      pen.part(g, 'cyl', [0, 0, 0], [R * 2, 0.6, R * 2], col, { rx: flat ? 0 : 0, rz: flat ? 0 : Math.PI / 2, m: 'metal' });
      pen.part(g, 'cyl', [0, 0, 0], [R * 0.5, 0.9, R * 0.5], '#8a6a2a', { rz: flat ? 0 : Math.PI / 2, m: 'metal' });
      var teeth = Math.max(8, Math.round(R * 4));
      for (var k = 0; k < teeth; k++) {
        var ang = k / teeth * TAU;
        if (flat) {
          pen.part(g, 'box', [Math.cos(ang) * (R + 0.3), 0, Math.sin(ang) * (R + 0.3)], [0.6, 0.6, 0.6], col, { ry: -ang, m: 'metal' });
        } else {
          pen.part(g, 'box', [0, Math.cos(ang) * (R + 0.3), Math.sin(ang) * (R + 0.3)], [0.6, 0.6, 0.6], col, { rx: ang, m: 'metal' });
        }
      }
      for (var s = 0; s < 4; s++) {
        var sa = s / 4 * TAU;
        if (flat) pen.part(g, 'box', [Math.cos(sa) * R * 0.5, 0.1, Math.sin(sa) * R * 0.5], [R * 0.9, 0.3, 0.4], '#a8802a', { ry: -sa, m: 'metal' });
        else pen.part(g, 'box', [0.1, Math.cos(sa) * R * 0.5, Math.sin(sa) * R * 0.5], [0.3, R * 0.9, 0.4], '#a8802a', { rx: sa, m: 'metal' });
      }
      return rx;
    };
    Rigs.register('musicbox_gears', function (spec) {
      var n = spec.n || 4, R = spec.r || 5, flat = !!spec.up;
      return {
        radius: R * n * 2 + 40,
        draw: function (pen, t, c) {
          var f = frame(spec.p, spec.yaw || 0, 1), speed = twistOn(c) ? 1.6 : 1;
          var at = 0;
          for (var i = 0; i < n; i++) {
            var r = R * (i % 2 ? 0.6 : 1.0);
            var off = flat ? [Math.cos(i * 1.3) * at, 0.3, Math.sin(i * 1.3) * at] : [0, (i % 2 ? 4 : -2) + i * 1.5, -at];
            var dir = i % 2 ? -1 : 1, a = dir * t * 0.6 * speed * R / r + i * 0.3;
            gear(pen, child(f, off, 0, 0, 0), r, a, i % 2 ? '#d8a838' : '#c8902a', flat);
            at += r + R * (i % 2 ? 1.0 : 0.6) + 0.4;
          }
        }
      };
    });

    Rigs.register('musicbox_fan', function (spec) {
      var R = spec.r || 4;
      return {
        radius: 40,
        draw: function (pen, t, c) {
          var f = frame(spec.p, 0, 1), spin = child(f, [0, 0, 0], 0, t * (twistOn(c) ? 22 : 13), 0);
          pen.part(f, 'cyl', [0, 0, 0], [0.5, R * 2.4, 0.5], '#c8ccd8', { m: 'metal' });
          for (var k = 0; k < 2; k++) {
            pen.part(spin, 'box', [k ? R * 0.55 : -R * 0.55, 0, 0], [R, R * 1.4, 0.12], '#d8a838', { m: 'metal' });
          }
          pen.part(f, 'cyl', [0, R * 1.2, 0], [1.4, 0.4, 1.4], '#b8902a', { m: 'metal' });
        }
      };
    });

    Rigs.register('musicbox_watch', function (spec) {
      var R = spec.r || 2;
      return {
        radius: 30,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), now = new Date();
          var sec = now.getSeconds(), min = now.getMinutes() + sec / 60, hr = (now.getHours() % 12) + min / 60;
          for (var k = 0; k < 12; k++) {
            var a = k / 12 * TAU;
            pen.part(f, 'box', [Math.sin(a) * R * 0.86, 0.02, Math.cos(a) * R * 0.86], [k % 3 ? 0.08 : 0.16, 0.04, 0.32], INK, { ry: a });
          }
          var hand = function (ang, len, w, col) {
            var hf = child(f, [0, 0.05, 0], 0, ang, 0);
            pen.part(hf, 'box', [0, 0, len / 2], [w, 0.05, len], col);
          };
          hand(hr / 12 * TAU, R * 0.5, 0.18, INK);
          hand(min / 60 * TAU, R * 0.75, 0.12, INK);
          hand(sec / 60 * TAU, R * 0.8, 0.05, '#c8302a');
          pen.part(f, 'cyl', [0, 0.08, 0], [0.24, 0.1, 0.24], GOLD, { m: 'metal' });
        }
      };
    });

    /* Porcelain couples waltzing round on a turntable: little mannequins
       (through SkySprintFolk), the gentleman in a bow tie, the lady in a
       tiara and a frill of skirt; face to face in the closed hold -- his
       right hand at her back, her left on his shoulder, the other two hands
       joined and held out -- turning round each other as the turntable
       turns, rising and falling through the three beats of the bar.  The
       turning is wound on frame by frame, so the twist speeding it up does
       not throw them across the table. */
    var WALTZ = {
      // (in the dancer's own trunk; the partner 1.2 ahead, facing back)
      him: { aimR: [-0.55, 1.4, 1.73], aimL: [3.2, 2.38, 0.6] },
      her: { aimL: [1.2, 2.4, 2.0], aimR: [-3.2, 2.38, 0.6] }
    };
    Rigs.register('musicbox_dancers', function (spec) {
      var n = spec.n || 2, R = spec.r || 1.6, seed = spec.seed || 0;
      var dresses = ['#ffb0d0', '#b8d8ff', '#fff0a0', '#c8f0c8'];
      var turn = seed, spin = 0, last = null, D = 0.45, K = 0.75;
      return {
        radius: 30,
        draw: function (pen, t, c) {
          var speed = twistOn(c) ? 1.8 : 1;
          var dt = last === null ? 0 : Math.min(0.1, Math.max(0, t - last));
          // (begun from the clock, so every screen starts them in step)
          if (last === null) { turn = t * 0.5 + seed; spin = t * 2.2; }
          last = t;
          turn += 0.5 * speed * dt;
          spin += 2.2 * speed * dt;
          var base = frame(spec.p, turn, 0.62);
          pen.part(base, 'cyl', [0, 0.06, 0], [R * 3.4, 0.12, R * 3.4], '#ffe8f0');
          var M = global.Mannequin, F = Folk();
          if (!M || !F) return;
          // the three beats of the bar: down on one, up through two and three
          var bar = spin / Math.PI * 1.5, beat = bar % 3, rise = beat < 1 ? -0.06 * Math.sin(beat * Math.PI) : 0.09 * Math.sin((beat - 1) / 2 * Math.PI);
          // the feet stepping round with the turn (each dancer D from the middle)
          var step = M.walk(spin * D / K / 3.8 * TAU, 0.22);
          for (var i = 0; i < n; i++) {
            var a = i / n * TAU;
            var pair = child(base, [Math.cos(a) * R * 1.6, 0.12, Math.sin(a) * R * 1.6], 0, -spin + a, 0);
            var col = dresses[(i + seed) % dresses.length];
            var him = M.merge(step, WALTZ.him, { scale: K, t: t, bob: step.bob + rise, la: 0, ra: 0, lean: 0.02, sway: 0, twist: 0,
                                                 turn: 0.5, nod: -0.05 });
            var fr = F.person(pen, child(pair, [0, 0, D], 0, Math.PI, 0), him);
            if (fr) F.wear.bowtie(pen, fr);
            var her = M.merge(step, WALTZ.her, { scale: K * 0.96, t: t, bob: step.bob + rise, la: 0, ra: 0, lean: -0.06, sway: 0,
                                                 twist: 0, turn: 0.5, nod: -0.12, hat: F.HATS.tiara, band: col,
                                                 ll: step.rl, rl: step.ll });
            var fs = F.person(pen, child(pair, [0, 0, -D], 0, 0, 0), her);
            if (fs) F.wear.tutu(pen, fs, col);
          }
        }
      };
    });

    Rigs.register('musicbox_key', function (spec) {
      var s = spec.s || 1;
      return {
        radius: 40,
        draw: function (pen, t, c) {
          var f = frame(spec.p, 0, s), turn = child(f, [0, 0, 0], t * (twistOn(c) ? 1.2 : 0.4), 0, 0);
          pen.part(f, 'cyl', [0, 0, 0], [0.8, 2.4, 0.8], GOLD, { rz: Math.PI / 2, m: 'metal' });
          pen.part(turn, 'box', [1.4, 0, 0], [0.6, 1.0, 1.0], GOLD, { m: 'metal' });
          for (var side = -1; side <= 1; side += 2) {
            pen.part(turn, 'cyl', [1.6, side * 1.7, 0], [2.6, 0.4, 2.6], GOLD, { rz: Math.PI / 2, m: 'metal' });
            pen.part(turn, 'cyl', [1.62, side * 1.7, 0], [1.2, 0.42, 1.2], '#b8902a', { rz: Math.PI / 2, m: 'metal' });
          }
        }
      };
    });

    // --------------------------------------------- the ballerina's stage
    /* The ballerina (a mannequin through SkySprintFolk, in a tiara and a
       tutu) turning on her pedestal in an arabesque: up on the standing
       foot, the other leg stretched out behind, both arms up over her head
       -- and the ribbon (the sweeper) twirled from her raised hand. */
    Rigs.register('musicbox_ballerina', function (spec) {
      var S = 1.55;
      return {
        radius: 50,
        draw: function (pen, t, c) {
          var ht = clocks(c).ht, a = (spec.ph || 0) + (spec.w || 1.7) * ht;
          // she turns with her ribbon: it sweeps out along (cos a, sin a),
          // and she faces it, her other leg stretched out behind her
          var dir = Math.atan2(Math.cos(a), Math.sin(a));
          var f = frame([spec.p[0], spec.p[1] + Math.sin(t * 6) * 0.06, spec.p[2]], dir, 1);
          pen.part(f, 'cyl', [0, 0.114, 0], [2.66, 0.228, 2.66], GOLD, { m: 'metal' });
          var M = global.Mannequin, F = Folk();
          var hand = null;
          if (M && F) {
            var breath = Math.sin(t * 2) * 0.04;
            // (up on the disc: the soles on its top)
            var o = { scale: S, t: t, ll: 0, lk: 0, rl: 1.42, rk: 0.06, bob: 0.228 / S, lean: 0.24, nod: -0.32,
                      aimL: [0.32, 4.05, 0.3 + breath], aimR: [-0.32, 4.05, 0.3 - breath], tilt: 0.06,
                      hat: F.HATS.tiara, band: PINK };
            var fr = F.person(pen, f, o);
            if (fr) {
              F.wear.tutu(pen, fr, '#ffc8dc');
              hand = point(fr.hand.l, [0, 0.1, 0]);
            }
          }
          if (!hand) hand = [spec.p[0], spec.p[1] + 8.5, spec.p[2]];
          // the ribbon: from her raised hand, twice round her, down to the
          // stage where it sweeps out (the sweeper is the rest of it)
          var prev = hand, n = 16, low = spec.p[1] - 3.5;
          for (var k = 1; k <= n; k++) {
            var u = k / n, ra = a + (1 - u) * Math.PI * 4, rr = 1.4 + (1 - u) * 2.2 + Math.sin(u * Math.PI) * 1.2;
            var q = [spec.p[0] + Math.cos(ra) * rr, hand[1] + (low - hand[1]) * u + Math.sin(t * 5 + k) * 0.15,
                     spec.p[2] + Math.sin(ra) * rr];
            pen.rod(prev, q, 0.26, k % 2 ? '#ff8ab8' : '#ffb0d0', null, 'box');
            prev = q;
          }
        }
      };
    });

    // ------------------------------------------------- drums, bandstand
    Rigs.register('musicbox_cymbal', function (spec) {
      var crash = -9;
      return {
        radius: 40,
        event: function (kind, msg, c) {
          if (kind === 'cp') { crash = Rigs.clock(); if (c && c.sound) c.sound('ss_musicbox_cymbal', spec.p, 0.5); }
        },
        draw: function (pen, t, c) {
          var f = frame(spec.p, 0, 1), age = t - crash, bt = clocks(c).bt;
          var tilt = age < 1.5 ? Math.sin(age * 22) * 0.3 * Math.exp(-age * 2.5) : 0;
          var shut = Math.max(0, Math.cos((bt * 2) % 1 * TAU)) * 0.25;
          for (var k = 0; k < 3; k++) {
            var a = k / 3 * TAU;
            pen.rod(point(f, [0, 3.0, 0]), point(f, [Math.cos(a) * 1.6, 0.05, Math.sin(a) * 1.6]), 0.18, '#c8ccd8', { m: 'metal' });
          }
          pen.part(f, 'cyl', [0, 5.5, 0], [0.22, 5.0, 0.22], '#c8ccd8', { m: 'metal' });
          var top = child(f, [0, 8.0 + shut, 0], tilt, 0, tilt * 0.6);
          pen.part(top, 'cone', [0, 0.15, 0], [3.6, 0.5, 3.6], GOLD, { m: 'metal' });
          pen.part(child(f, [0, 7.6, 0], 0, 0, 0), 'cone', [0, 0.15, 0], [3.6, 0.5, 3.6], '#d8b050', { rx: Math.PI, m: 'metal' });
          if (age < 0.4 && pen.near) pen.part(f, 'sph', [0, 8.0, 0], [5, 5, 5], '#fff8d8', { a: 0.35 * (1 - age / 0.4), m: 'neon' });
        }
      };
    });

    Rigs.register('musicbox_pipes', function (spec) {
      var n = spec.n || 13, R = spec.r || 10.6, swell = 0;
      return {
        radius: 80,
        event: function (kind, msg, c) {
          if (kind === 'cp' && msg && msg.finish) { swell = 1; if (c && c.sound) c.sound('ss_musicbox_chord', spec.p, 0.6); }
        },
        update: function (dt) { swell = Math.max(0, swell - dt * 0.4); },
        draw: function (pen, t, c) {
          var bt = clocks(c).bt;
          for (var k = 0; k < n; k++) {
            var a = Math.PI + 0.25 + k / (n - 1) * (Math.PI - 0.5);
            var h = 8 + 14 * Math.sin(Math.PI * k / (n - 1));
            var x = spec.p[0] + Math.cos(a) * R, z = spec.p[2] + Math.sin(a) * R;
            var on = Math.max(swell, Math.max(0, Math.sin(bt * 1.4 + k * 0.7)) * 0.5);
            var f = frame([x, spec.p[1], z], 0, 1);
            pen.part(f, 'box', [-Math.cos(a) * 1.3, 3.0, -Math.sin(a) * 1.3], [0.7, 0.9, 0.7], '#fff0a0', { a: 0.3 + 0.6 * on, m: 'neon' });
            // puffs rising from the open tops
            for (var s = 0; s < 2; s++) {
              var u = (t * 0.5 + hash(k * 3.3 + s) ) % 1;
              pen.part(f, 'sph', [Math.sin(t + k + s) * 0.4, h + 0.6 + u * 5, 0], [1.2 + u * 1.6, 1.2 + u * 1.6, 1.2 + u * 1.6], '#fff4f8', { a: 0.25 * (1 - u) * (0.4 + on), m: 'glass' });
            }
          }
        }
      };
    });

    Rigs.register('musicbox_gramophone', function (spec) {
      var played = -9;
      return {
        radius: 60,
        event: function (kind, msg, c) {
          if (kind === 'cp' && msg && msg.finish) { played = Rigs.clock(); if (c && c.sound) c.sound('ss_musicbox_fanfare', spec.p, 0.7); }
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1.6);
          pen.part(f, 'box', [0, 0.9, 0], [3.4, 1.8, 3.4], '#7a3a1c');
          pen.part(f, 'box', [0, 1.85, 0], [3.5, 0.1, 3.5], GOLD, { m: 'metal' });
          var rec = child(f, [0, 1.95, 0], 0, t * 3.5, 0);
          pen.part(rec, 'cyl', [0, 0, 0], [3.0, 0.08, 3.0], '#1a1a1e');
          pen.part(rec, 'cyl', [0, 0.02, 0], [1.0, 0.08, 1.0], '#c8302a');
          pen.part(rec, 'box', [0.8, 0.06, 0], [0.4, 0.02, 0.1], '#fff0a0');
          pen.rod(point(f, [1.4, 2.4, 1.2]), point(f, [0.4, 2.05, 0.2]), 0.16, GOLD, { m: 'metal' });
          // the horn flaring up and out
          var horn = child(f, [1.2, 2.6, 1.0], -0.9, 0, 0);
          for (var k = 0; k < 7; k++) {
            var w = 0.5 + k * k * 0.12;
            pen.part(horn, 'cyl', [0, k * 0.7, 0], [w, 0.75, w], k === 6 ? '#ffe090' : GOLD, { m: 'metal' });
          }
          pen.part(horn, 'cone', [0, 5.6, 0], [6.6, 2.6, 6.6], '#e8c060', { rx: Math.PI, m: 'metal' });
          pen.part(horn, 'cyl', [0, 6.85, 0], [6.7, 0.15, 6.7], '#b8902a', { m: 'metal' });
          var age = t - played, rate = age < 6 ? 4 : 1.2;
          for (var n2 = 0; n2 < 4; n2++) {
            var u = (t * 0.25 * rate + n2 / 4) % 1;
            var p = point(horn, [Math.sin(t + n2) * 1.5, 4.8 + u * 9, u * 2]);
            note(pen, frame(p, (spec.yaw || 0) + Math.PI, 0.5), n2 % 2 ? GOLD : INK, n2 % 3 === 0, 1 - u);
          }
        }
      };
    });

    Rigs.register('musicbox_bird', function (spec) {
      var sang = -9;
      return {
        radius: 40,
        update: function (dt, t, c) {
          if (t - sang > 4.5 && near(c, spec.p, 8, 6)) {
            sang = t;
            if (c && c.sound) c.sound('ss_musicbox_bird', spec.p, 0.7);
          }
        },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          // the cage: a gilt dome on bars round a perch
          pen.part(f, 'cyl', [0, 0.15, 0], [4.0, 0.3, 4.0], GOLD, { m: 'metal' });
          for (var k = 0; k < 12; k++) {
            var a = k / 12 * TAU;
            pen.part(f, 'box', [Math.cos(a) * 1.9, 2.6, Math.sin(a) * 1.9], [0.1, 4.8, 0.1], GOLD, { m: 'metal' });
          }
          pen.part(f, 'sph', [0, 5.0, 0], [3.9, 2.0, 3.9], GOLD, { a: 0.45, m: 'metal' });
          pen.part(f, 'cyl', [0, 5.0, 0], [4.0, 0.2, 4.0], GOLD, { m: 'metal' });
          pen.part(f, 'torus', [0, 6.3, 0], [0.8, 0.12, 0.8], GOLD, { rx: Math.PI / 2, m: 'metal' });
          pen.part(f, 'box', [0, 2.0, 0], [3.4, 0.14, 0.14], '#b8902a');
          // the bird: hops, looks about, and sings (beak open, notes out)
          var age = t - sang, singing = age < 2.6;
          var hop = Math.max(0, Math.sin(t * 2.4)) > 0.96 ? 0.25 : 0;
          var b = child(f, [Math.sin(t * 0.7) * 0.8, 2.3 + hop, 0], 0, Math.sin(t * 1.1) * 1.2, 0);
          pen.part(b, 'sph', [0, 0.45, 0], [0.9, 0.8, 1.2], '#3ac8e8');
          pen.part(b, 'sph', [0, 0.95, 0.35], [0.65, 0.65, 0.65], '#3ac8e8');
          pen.part(b, 'sph', [0, 0.35, 0.3], [0.6, 0.5, 0.5], '#ffd23a');
          pen.part(b, 'cone', [0, 0.95 + (singing ? 0.06 * Math.sin(t * 40) : 0), 0.82], [0.22, 0.4, 0.22], '#ff8a2a', { rx: Math.PI / 2 });
          pen.part(b, 'box', [-0.2, 1.05, 0.62], [0.08, 0.08, 0.04], '#1a1a1a');
          pen.part(b, 'box', [0.2, 1.05, 0.62], [0.08, 0.08, 0.04], '#1a1a1a');
          var flap = singing ? Math.sin(t * 30) * 0.6 : 0.1;
          pen.part(child(b, [-0.45, 0.5, 0], 0, 0, flap), 'box', [-0.2, 0, 0], [0.4, 0.1, 0.8], '#2a98c8');
          pen.part(child(b, [0.45, 0.5, 0], 0, 0, -flap), 'box', [0.2, 0, 0], [0.4, 0.1, 0.8], '#2a98c8');
          pen.part(b, 'box', [0, 0.45, -0.75], [0.4, 0.1, 0.6], '#2a98c8', { rx: -0.4 });
          pen.part(b, 'cyl', [0.5, 0.6, -0.2], [0.3, 0.1, 0.3], GOLD, { rz: Math.PI / 2, m: 'metal' });
          if (singing) {
            for (var n2 = 0; n2 < 3; n2++) {
              var u = (age * 0.8 + n2 / 3) % 1;
              note(pen, frame(point(b, [Math.sin(u * 6 + n2) * 0.8, 1.6 + u * 4, 1.0]), 0, 0.35), NOTE_COLOURS[n2 % 4], false, 1 - u);
            }
          }
        }
      };
    });

    // ------------------------------------------------------------ the sky
    Rigs.register('musicbox_stars', function (spec) {
      var n = spec.n || 90, R = spec.r || 500;
      return {
        radius: R * 2 + 900,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = hash(i * 1.7) * TAU, el = 0.25 + hash(i * 3.1) * 0.65;
            var x = Math.cos(a) * Math.cos(el) * R, y = Math.sin(el) * R * 0.5, z = Math.sin(a) * Math.cos(el) * R;
            var tw = 0.55 + 0.45 * Math.sin(t * (0.8 + hash(i) * 2) + i);
            var s = (1.2 + hash(i * 9.1) * 2.2) * tw;
            var f = frame([spec.p[0] + x, spec.p[1] + y, spec.p[2] + z], a, 1);
            pen.part(f, 'box', [0, 0, 0], [s, s * 0.25, s * 0.25], '#fff8e8', { m: 'neon', a: tw });
            pen.part(f, 'box', [0, 0, 0], [s * 0.25, s, s * 0.25], '#fff8e8', { m: 'neon', a: tw });
          }
        }
      };
    });

    Rigs.register('musicbox_moon', function (spec) {
      var R = spec.r || 40, awake = 0;
      return {
        radius: R * 3 + 900,
        update: function (dt, t, c) { awake = Rigs.approach(awake, twistOn(c) ? 1 : 0, 3, dt); },
        draw: function (pen, t) {
          var f = frame([spec.p[0], spec.p[1] + Math.sin(t * 0.2) * 4, spec.p[2]], Math.PI / 4, 1);
          var g = child(f, [0, 0, 0], 0, 0, Math.sin(t * 0.3) * 0.06 - 0.25);
          // the crescent: balls along an arc, thinning to its horns
          for (var k = 0; k <= 12; k++) {
            var u = k / 12, ang = -1.25 + u * 2.5, w = R * (0.22 + 0.5 * Math.cos((u - 0.5) * Math.PI) * 0.9);
            pen.part(g, 'sph', [Math.cos(ang) * R * 0.8 - R * 0.3, Math.sin(ang) * R * 0.8, 0], [w, w, w * 0.8], '#fff4d0', { m: 'neon' });
          }
          // a sleepy face on the inner curve; the twist pops its eye open
          var eyeH = 0.5 + awake * 4;
          pen.part(g, 'box', [R * 0.32, R * 0.12, R * 0.3], [R * 0.16, eyeH, 1], '#3a3050');
          pen.part(g, 'box', [R * 0.38, -R * 0.12, R * 0.3], [R * 0.08, R * 0.04, 1], '#e8a0a0');
          pen.part(g, 'box', [R * 0.3, -R * 0.3, R * 0.28], [R * 0.14, 0.8 + awake * 2, 1], '#3a3050');
          // the nightcap, its pompom drooping and bouncing
          pen.part(g, 'cone', [-R * 0.05, R * 0.95, 0], [R * 0.6, R * 0.7, R * 0.5], '#c83a4a', { rz: -0.9 });
          pen.part(g, 'sph', [R * 0.4, R * 1.05 + Math.sin(t * 4) * awake * 3, 0], [R * 0.2, R * 0.2, R * 0.2], '#ffffff');
          // and z-z-z while it sleeps
          if (awake < 0.5) {
            for (var zz = 0; zz < 3; zz++) {
              var uz = (t * 0.15 + zz / 3) % 1;
              pen.part(f, 'box', [R * 0.9 + uz * R, R * 0.4 + uz * R * 0.9, 0], [R * 0.2 * (0.5 + uz), R * 0.05, 1], '#ffffff', { a: 1 - uz, m: 'neon', rz: 0.4 });
            }
          }
        }
      };
    });

    Rigs.register('musicbox_notes', function (spec) {
      var n = spec.n || 10, R = spec.r || 40, seed = spec.seed || 0;
      return {
        radius: R + 120,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var k = i + seed * 17, u = (t * (0.05 + hash(k) * 0.05) + hash(k * 3.1)) % 1;
            var a = hash(k * 5.3) * TAU + t * 0.05, rr = R * (0.3 + 0.7 * hash(k * 7.7));
            var p = [spec.p[0] + Math.cos(a) * rr + Math.sin(t + k) * 2, spec.p[1] + u * 40, spec.p[2] + Math.sin(a) * rr];
            var fade = Math.sin(u * Math.PI);
            note(pen, frame(p, t * 0.6 + k, 0.9 + hash(k * 2.2)), i % 3 ? INK : (i % 2 ? GOLD : PINK), i % 4 === 1, fade);
          }
        }
      };
    });

    Rigs.register('musicbox_pages', function (spec) {
      var n = spec.n || 8, R = spec.r || 80, seed = spec.seed || 0;
      return {
        radius: R + 100,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var k = i + seed * 13, a = t * (0.06 + hash(k) * 0.05) + hash(k * 2.3) * TAU;
            var p = [spec.p[0] + Math.cos(a) * R * (0.5 + hash(k * 4.1) * 0.5), spec.p[1] + Math.sin(t * 0.3 + k) * 14,
                     spec.p[2] + Math.sin(a) * R * (0.5 + hash(k * 6.1) * 0.5)];
            var f = frame(p, a, 1);
            var g = child(f, [0, 0, 0], Math.sin(t * 1.3 + k) * 0.8, 0, Math.sin(t * 0.9 + k * 2) * 1.2);
            pen.part(g, 'box', [0, 0, 0], [3.6, 0.06, 4.8], '#fffaf0');
            for (var l = 0; l < 5; l++) pen.part(g, 'box', [0, 0.04, -1.6 + l * 0.5], [3.0, 0.02, 0.08], INK);
            pen.part(g, 'box', [-0.6, 0.05, 1.2], [0.5, 0.03, 0.35], INK);
            pen.part(g, 'box', [0.6, 0.05, 1.0], [0.5, 0.03, 0.35], INK);
          }
        }
      };
    });

    Rigs.register('musicbox_staff', function (spec) {
      var L = spec.len || 120, seed = spec.seed || 0;
      return {
        radius: L + 120,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), segs = 24;
          var at = function (s, line) {
            return point(f, [s - L / 2, Math.sin(s * 0.05 + t * 0.4 + seed) * 8 + line * 1.4, Math.cos(s * 0.03 + seed) * 10]);
          };
          for (var line = 0; line < 5; line++) {
            for (var k = 0; k < segs; k++) {
              pen.rod(at(k * L / segs, line), at((k + 1) * L / segs, line), 0.22, GOLD, { m: 'metal' });
            }
          }
          for (var j = 0; j < 10; j++) {
            var s = ((t * 6 + hash(j + seed * 9) * L) % L);
            var line2 = Math.floor(hash(j * 3.3 + seed) * 5) - 0.5 * (j % 2);
            note(pen, frame(at(s, line2), (spec.yaw || 0), 1.2), j % 3 ? '#fff0c8' : PINK, j % 4 === 0);
          }
        }
      };
    });

    Rigs.register('musicbox_harp', function (spec) {
      var s = spec.s || 1;
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame([spec.p[0], spec.p[1] + Math.sin(t * 0.6) * 1.2, spec.p[2]], spec.yaw || 0, s);
          pen.part(f, 'cyl', [-3.0, 5.0, 0], [0.9, 10.0, 0.9], GOLD, { m: 'metal' });
          pen.part(f, 'cyl', [-3.0, 10.4, 0], [1.4, 0.8, 1.4], GOLD, { m: 'metal' });
          pen.part(f, 'box', [0.4, 4.6, 0], [1.0, 9.6, 1.4], '#c8902a', { rz: -0.42 });
          for (var k = 0; k < 7; k++) {
            pen.part(f, 'box', [-2.4 + k * 0.85, 10.1 + Math.sin(k * 0.8) * 0.6, 0], [0.9, 0.7, 0.8], GOLD, { m: 'metal' });
          }
          pen.part(f, 'box', [-0.6, 0.2, 0], [5.4, 0.5, 1.6], '#b8802a');
          for (var j = 0; j < 12; j++) {
            var x = -2.5 + j * 0.42, top = 9.8 + Math.sin(j * 0.55) * 0.6, bot = 0.6 + j * 0.62;
            var pl = (t * 4 + hash(j * 3.1) * 12) % 12, ring = pl < 0.8 ? 1 - pl / 0.8 : 0;
            var mid = (top + bot) / 2;
            pen.part(f, 'box', [x + Math.sin(t * 50 + j) * 0.05 * ring, mid, 0], [0.06, top - bot, 0.06], ring > 0.1 ? '#fff4c8' : '#f0e0b0', { m: ring > 0.1 ? 'neon' : 'metal' });
          }
        }
      };
    });

    Rigs.register('musicbox_violin', function (spec) {
      var s = spec.s || 1, seed = spec.seed || 0;
      return {
        radius: 60,
        draw: function (pen, t) {
          var bob = Math.sin(t * 0.8 + seed) * 1.0;
          var f = frame([spec.p[0], spec.p[1] + bob, spec.p[2]], spec.yaw || 0, s);
          var g = child(f, [0, 0, 0], 0.2, 0, -0.6 + Math.sin(t * 1.6 + seed) * 0.05);
          pen.part(g, 'sph', [0, -1.0, 0], [2.6, 2.4, 0.8], '#b8501c');
          pen.part(g, 'sph', [0, 1.0, 0], [2.1, 2.0, 0.8], '#b8501c');
          pen.part(g, 'box', [0, 0, 0], [1.6, 1.0, 0.75], '#a8461a');
          pen.part(g, 'box', [-0.45, -0.2, 0.42], [0.1, 1.0, 0.02], INK);
          pen.part(g, 'box', [0.45, -0.2, 0.42], [0.1, 1.0, 0.02], INK);
          pen.part(g, 'box', [0, 3.6, 0.1], [0.45, 3.6, 0.35], '#1a1a1a');
          pen.part(g, 'sph', [0, 5.6, 0.1], [0.6, 0.8, 0.5], '#8a3a14');
          pen.part(g, 'box', [0, -0.6, 0.45], [0.8, 0.12, 0.1], '#1a1a1a');
          for (var k = 0; k < 4; k++) pen.part(g, 'box', [-0.18 + k * 0.12, 1.8, 0.46], [0.03, 5.0, 0.03], '#f0f0f0');
          // the bow sawing back and forth across the strings
          var saw = Math.sin(t * 2.6 + seed) * 2.2;
          var bow = child(g, [saw, 0.3, 0.9], 0, 0, 1.35);
          pen.part(bow, 'box', [0, 0, 0], [0.14, 7.0, 0.14], '#5a2a10');
          pen.part(bow, 'box', [0, 0, 0.18], [0.04, 6.6, 0.04], '#f8f4ec');
          pen.part(bow, 'box', [0, -3.3, 0.1], [0.3, 0.5, 0.4], INK);
        }
      };
    });

    Rigs.register('musicbox_horn', function (spec) {
      var s = spec.s || 1, seed = spec.seed || 0, blast = -9, wasOn = false;
      return {
        radius: 80,
        update: function (dt, t, c) {
          var on = twistOn(c);
          if (on && !wasOn) {
            blast = t;
            if (c && c.sound) c.sound('ss_musicbox_horn', spec.p, 0.6);
          }
          wasOn = on;
          if (t - blast > 14 + seed * 3 && Math.sin(t * 0.37 + seed) > 0.995) blast = t;
        },
        draw: function (pen, t) {
          var f = frame([spec.p[0], spec.p[1] + Math.sin(t * 0.7 + seed) * 1.4, spec.p[2]], spec.yaw || 0, s);
          var age = t - blast, kick = age < 0.4 ? Math.sin(age / 0.4 * Math.PI) * 0.15 : 0;
          var g = child(f, [0, 0, 0], -0.25 - kick, 0, Math.sin(t * 0.5 + seed) * 0.08);
          pen.part(g, 'cyl', [0, 0, 0], [0.5, 8.0, 0.5], GOLD, { rx: Math.PI / 2, m: 'metal' });
          pen.part(g, 'cyl', [0, -1.1, -0.6], [0.45, 5.0, 0.45], GOLD, { rx: Math.PI / 2, m: 'metal' });
          for (var k = 0; k < 3; k++) pen.part(g, 'cyl', [-0.6 + k * 0.6, 0.7, -0.8], [0.3, 1.0, 0.3], '#d8b050', { m: 'metal' });
          for (var b = 0; b < 3; b++) {
            pen.part(g, 'cyl', [0, 0, 3.8 + b * 0.5], [0.7 + b * 0.25, 0.55, 0.7 + b * 0.25], GOLD, { rx: Math.PI / 2, m: 'metal' });
          }
          pen.part(g, 'cone', [0, 0, 6.2], [4.2, 2.6, 4.2], GOLD, { rx: -Math.PI / 2, m: 'metal' });
          pen.part(g, 'cyl', [0, 0, 7.5], [4.3, 0.12, 4.3], '#ffe8a0', { rx: Math.PI / 2, m: 'metal' });
          pen.part(g, 'cyl', [0, 0, -4.2], [0.8, 0.6, 0.8], '#b8902a', { rx: Math.PI / 2, m: 'metal' });
          if (age < 3) {
            for (var n2 = 0; n2 < 5; n2++) {
              var u = (age * 0.6 + n2 / 5) % 1;
              note(pen, frame(point(g, [Math.sin(u * 7 + n2) * 2, Math.cos(u * 5) * 1.5, 7 + u * 16]), (spec.yaw || 0) + Math.PI, 0.8), n2 % 2 ? PINK : GOLD, n2 % 2 === 0, 1 - u);
            }
          }
        }
      };
    });

    Rigs.register('musicbox_spot', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 160,
        draw: function (pen, t) {
          var q = spec.q || [spec.p[0], spec.p[1] - 40, spec.p[2] + 20];
          var aim = [q[0] + Math.sin(t * 0.4 + seed) * 4, q[1], q[2] + Math.cos(t * 0.33 + seed) * 4];
          var dx = aim[0] - spec.p[0], dy = aim[1] - spec.p[1], dz = aim[2] - spec.p[2];
          var len = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1;
          var yaw = Math.atan2(dx, dz), pitch = Math.atan2(Math.sqrt(dx * dx + dz * dz), dy);
          var f = { p: spec.p.slice(), r: Rigs.rot(pitch, yaw, 0), s: 1 };
          pen.part(f, 'cyl', [0, -0.6, 0], [2.6, 3.2, 2.6], '#2a2228', { m: 'metal' });
          pen.part(f, 'cyl', [0, 1.1, 0], [2.4, 0.2, 2.4], '#fff8d8', { m: 'neon' });
          pen.part(f, 'cone', [0, len / 2 + 1.2, 0], [len * 0.22, len, len * 0.22], '#fff4d0', { rx: Math.PI, a: 0.07, m: 'neon' });
          pen.part(frame(aim, 0, 1), 'cyl', [0, 0.08, 0], [len * 0.2, 0.05, len * 0.2], '#fff8e0', { a: 0.12, m: 'neon' });
        }
      };
    });
  }

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    var SCALE = [523.3, 587.3, 659.3, 784.0, 880.0, 1046.5, 1174.7, 1318.5];
    GA.register('ss_musicbox_plink', function (vol) {
      var f = SCALE[Math.floor(Math.random() * SCALE.length)];
      this.tone({ type: 'sine', freq: f, dur: 1.1, gain: 0.07 * vol });
      this.tone({ type: 'sine', freq: f * 4.02, dur: 0.25, gain: 0.02 * vol });
    });
    GA.register('ss_musicbox_tick', function (vol) {
      this.noise({ filter: 'highpass', freq: 4200, dur: 0.03, gain: 0.16 * vol });
      this.tone({ type: 'square', freq: 1900, freqEnd: 1500, dur: 0.03, gain: 0.03 * vol });
    });
    GA.register('ss_musicbox_cymbal', function (vol) {
      this.noise({ filter: 'highpass', freq: 6800, freqEnd: 3200, dur: 0.9, gain: 0.16 * vol });
      this.noise({ filter: 'bandpass', freq: 4200, dur: 0.3, gain: 0.08 * vol });
    });
    GA.register('ss_musicbox_bird', function (vol) {
      [0, 90, 170, 260, 330, 520, 600, 690].forEach(function (ms, i) {
        this.later(ms, function () {
          var f = 2400 + (i % 3) * 420 + Math.random() * 200;
          this.tone({ type: 'sine', freq: f, freqEnd: f * (i % 2 ? 1.3 : 0.8), dur: 0.08, gain: 0.07 * vol });
        });
      }, this);
    });
    GA.register('ss_musicbox_fanfare', function (vol) {
      [[392.0, 0], [523.3, 160], [659.3, 320], [784.0, 480], [659.3, 700], [784.0, 860]].forEach(function (p, i) {
        this.later(p[1], function () {
          this.tone({ type: 'sawtooth', freq: p[0], dur: i === 5 ? 0.9 : 0.2, gain: 0.07 * vol });
          this.tone({ type: 'square', freq: p[0] / 2, dur: i === 5 ? 0.9 : 0.2, gain: 0.03 * vol });
        });
      }, this);
    });
    GA.register('ss_musicbox_chord', function (vol) {
      [261.6, 329.6, 392.0, 523.3, 130.8].forEach(function (f) {
        this.tone({ type: 'sine', freq: f, dur: 2.4, gain: 0.06 * vol });
        this.tone({ type: 'triangle', freq: f * 2, dur: 2.0, gain: 0.02 * vol });
      }, this);
    });
    GA.register('ss_musicbox_horn', function (vol) {
      [[523.3, 0], [523.3, 140], [784.0, 280]].forEach(function (p, i) {
        this.later(p[1], function () {
          this.tone({ type: 'sawtooth', freq: p[0], dur: i === 2 ? 0.8 : 0.12, gain: 0.08 * vol });
          this.tone({ type: 'square', freq: p[0] * 0.5, dur: i === 2 ? 0.8 : 0.12, gain: 0.03 * vol });
        });
      }, this);
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, lerp = K.lerp, outBack = K.outBack, outCubic = K.outCubic, between = K.between;
    var additive = K.additive, dot = K.dot, roundRect = K.roundRect, wobble = K.wobble;
    var SSI = global.SkySprintScenes || {};
    var racer = SSI.racer || function (ctx, x, y, s) {
      ctx.fillStyle = SKIN; ctx.fillRect(x - 10 * s, y - 100 * s, 20 * s, 20 * s);
      ctx.fillStyle = '#c4281c'; ctx.fillRect(x - 14 * s, y - 80 * s, 28 * s, 40 * s);
      ctx.fillStyle = '#0d69ac'; ctx.fillRect(x - 12 * s, y - 40 * s, 24 * s, 40 * s);
    };
    var titleText = SSI.titleText || function (ctx, text, x, y, max, size0, fill) {
      ctx.font = 'bold ' + (size0 || 90) + 'px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = fill; ctx.fillText(text, x, y); ctx.textAlign = 'left';
    };
    var noteGlyph = function (ctx, x, y, s, col, two) {
      ctx.fillStyle = col; ctx.strokeStyle = col; ctx.lineWidth = 5 * s;
      ctx.beginPath(); ctx.ellipse(x, y, 13 * s, 9 * s, -0.4, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.moveTo(x + 11 * s, y - 2 * s); ctx.lineTo(x + 11 * s, y - 52 * s); ctx.stroke();
      if (two) {
        ctx.beginPath(); ctx.ellipse(x + 40 * s, y - 8 * s, 13 * s, 9 * s, -0.4, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.moveTo(x + 51 * s, y - 10 * s); ctx.lineTo(x + 51 * s, y - 60 * s); ctx.stroke();
        ctx.lineWidth = 9 * s; ctx.beginPath(); ctx.moveTo(x + 11 * s, y - 50 * s); ctx.lineTo(x + 51 * s, y - 58 * s); ctx.stroke();
      } else {
        ctx.beginPath(); ctx.moveTo(x + 11 * s, y - 52 * s); ctx.quadraticCurveTo(x + 34 * s, y - 36 * s, x + 26 * s, y - 16 * s); ctx.stroke();
      }
    };

    Intro.register('ss_musicbox', {
      name: 'Music Box Symphony',
      tagline: 'Dodge the hammers, ride the metronome, dance the note floor -- and stand on the note he calls.',
      accent: '#ff7ac8',
      cues: [[0.2, 'ss_musicbox_plink', 0.8], [0.55, 'ss_musicbox_plink', 0.8], [0.9, 'ss_musicbox_chord', 0.6],
             [1.5, 'ss_musicbox_tick', 0.9], [2.1, 'ss_musicbox_tick', 0.9], [2.9, 'ss_musicbox_fanfare', 0.6],
             [3.8, 'ss_twist_crescendo', 0.3]],
      shakes: [[0.9, 4, 0.3]],
      tagY: 620, tagAt: 3.3,
      setup: function (r) {
        var d = { stars: [], notes: [], clouds: [] };
        for (var i = 0; i < 70; i++) d.stars.push([between(r, 0, VW), between(r, 0, 420), between(r, 1, 3), between(r, 0, 6)]);
        for (var n = 0; n < 18; n++) d.notes.push([between(r, -1, 1), between(r, 0, 1), between(r, 0.6, 1.4), Math.floor(between(r, 0, 4))]);
        for (var c = 0; c < 14; c++) d.clouds.push([between(r, -200, VW + 200), between(r, 760, 900), between(r, 0.8, 1.8)]);
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#1a1048'); sky.addColorStop(0.55, '#7a4aa8'); sky.addColorStop(1, '#ffa8c8');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        d.stars.forEach(function (s) {
          var tw = 0.5 + 0.5 * Math.sin(t * 2 + s[3]);
          ctx.fillStyle = 'rgba(255,248,232,' + tw + ')'; ctx.fillRect(s[0], s[1], s[2], s[2]);
        });
        // the moon in its nightcap
        ctx.fillStyle = '#fff4d0';
        ctx.beginPath(); ctx.arc(1380, 300, 70, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#5a3a98';
        ctx.beginPath(); ctx.arc(1410, 280, 62, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#c83a4a';
        ctx.beginPath(); ctx.moveTo(1318, 262); ctx.lineTo(1372, 236); ctx.lineTo(1300, 200); ctx.fill();
        ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(1296, 198, 12, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#3a3050'; ctx.fillRect(1338, 296, 20, 4);
        ctx.font = 'bold 28px ' + HEAVY; ctx.fillStyle = 'rgba(255,255,255,' + (0.5 + 0.5 * Math.sin(t * 2)) + ')';
        ctx.fillText('z', 1460, 240 - (t * 20) % 40); ctx.fillText('z', 1490, 210 - (t * 20 + 20) % 40);
        // pink clouds rolling past below
        d.clouds.forEach(function (c) {
          var x = ((c[0] - t * 30 * c[2]) % (VW + 400) + VW + 400) % (VW + 400) - 200;
          ctx.fillStyle = 'rgba(255,216,232,0.9)';
          ctx.beginPath(); ctx.arc(x, c[1], 60 * c[2], 0, Math.PI * 2); ctx.arc(x + 70 * c[2], c[1] + 10, 46 * c[2], 0, Math.PI * 2);
          ctx.arc(x - 64 * c[2], c[1] + 14, 44 * c[2], 0, Math.PI * 2); ctx.fill();
        });
        // the music box: its body, the inlay, the lid swinging open
        var bx = 520, by = 640, bw = 640, bh = 190;
        ctx.fillStyle = '#4a160e'; ctx.fillRect(bx - bw / 2 - 10, by + bh - 10, bw + 20, 26);
        ctx.fillStyle = '#7a2a1c'; ctx.fillRect(bx - bw / 2, by, bw, bh);
        ctx.strokeStyle = '#e8c060'; ctx.lineWidth = 6;
        for (var p = 0; p < 3; p++) { roundRect(ctx, bx - bw / 2 + 30 + p * 200, by + 30, 180, bh - 60, 10); ctx.stroke(); }
        ctx.fillStyle = '#ece4f4';
        for (var p2 = 0; p2 < 3; p2++) {
          var cx = bx - bw / 2 + 120 + p2 * 200, cy = by + bh / 2;
          ctx.beginPath(); ctx.moveTo(cx, cy - 34); ctx.lineTo(cx + 34, cy); ctx.lineTo(cx, cy + 34); ctx.lineTo(cx - 34, cy); ctx.fill();
        }
        var open = outBack(seg(t, 0.3, 1.1), 1.4);
        ctx.save(); ctx.translate(bx - bw / 2, by); ctx.rotate(-open * 1.75);
        ctx.fillStyle = '#7a2a1c'; ctx.fillRect(0, -26, bw, 26);
        ctx.fillStyle = '#dce6f2'; ctx.fillRect(30, -24, bw - 60, 20);
        ctx.restore();
        // the ballerina rising out of it and turning
        var rise = outCubic(seg(t, 0.8, 1.6));
        if (rise > 0) {
          var spin = Math.cos(t * 5), x0 = bx + 60, y0 = by - rise * 150;
          ctx.fillStyle = '#e8c060'; ctx.fillRect(x0 - 4, y0 + 40, 8, by - y0 - 40);
          ctx.fillStyle = '#ffd8e4'; ctx.fillRect(x0 - 5, y0 - 10, 10, 50);
          ctx.fillStyle = '#ffc8dc';
          ctx.beginPath(); ctx.ellipse(x0, y0 - 10, 46 * Math.abs(spin) + 14, 12, 0, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = '#ff8ab8'; ctx.fillRect(x0 - 12, y0 - 52, 24, 42);
          ctx.fillStyle = '#ffd8e4'; ctx.fillRect(x0 - 40 * spin - 4, y0 - 90, 8, 40); ctx.fillRect(x0 + 40 * spin - 4, y0 - 90, 8, 40);
          ctx.fillStyle = '#fbe8e0'; ctx.beginPath(); ctx.arc(x0, y0 - 66, 14, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = '#5a3a1a'; ctx.beginPath(); ctx.arc(x0, y0 - 80, 8, 0, Math.PI * 2); ctx.fill();
          // her ribbon
          ctx.strokeStyle = '#ff8ab8'; ctx.lineWidth = 6; ctx.beginPath();
          for (var k = 0; k <= 20; k++) {
            var u = k / 20, rx = x0 + Math.cos(t * 5 - u * 4) * (20 + u * 120), ry = y0 - 90 + u * 120 + Math.sin(u * 9 + t * 6) * 8;
            if (k === 0) ctx.moveTo(rx, ry); else ctx.lineTo(rx, ry);
          }
          ctx.stroke();
        }
        // notes bursting out of the box
        d.notes.forEach(function (n, i) {
          var u = seg(t, 0.9 + i * 0.05, 3.2 + i * 0.05);
          if (u <= 0 || u >= 1) return;
          var x = bx + n[0] * 420 * u, y = by - 30 - u * 520 * n[1] - Math.sin(u * Math.PI) * 80;
          noteGlyph(ctx, x, y, n[2], ['#e8303a', '#ffc83a', '#3a9ae8', '#9a5ae8'][n[3]], i % 3 === 0);
        });
        // the keyboard climbing at the right, a racer running up it as the
        // hammers punch, and the metronome ticking beside it
        for (var key = 0; key < 14; key++) {
          var kx = 1080 + key * 40, ky = 820 - key * 16;
          ctx.fillStyle = '#f8f0dc'; ctx.fillRect(kx, ky, 38, 30);
          ctx.fillStyle = '#2a1a14'; ctx.fillRect(kx, ky + 30, 38, 900 - ky);
          if (key % 7 !== 2 && key % 7 !== 6) { ctx.fillStyle = '#1a1418'; ctx.fillRect(kx + 26, ky - 12, 22, 14); }
        }
        // the piano's case over the keys, its hammers swinging down at them
        ctx.fillStyle = '#1a1418';
        ctx.beginPath(); ctx.moveTo(1080, 640); ctx.lineTo(1660, 410); ctx.lineTo(1660, 330); ctx.lineTo(1080, 560); ctx.fill();
        for (var h = 0; h < 3; h++) {
          var hx = 1180 + h * 160, hy = 600 - h * 64, swing = Math.max(0, Math.sin(t * 5 - h * 1.3)) * 0.9;
          ctx.save(); ctx.translate(hx + 40, hy - 70); ctx.rotate(0.3 + swing);
          ctx.fillStyle = '#c8a070'; ctx.fillRect(-4, 0, 8, 70);
          ctx.fillStyle = '#f4ecd8'; roundRect(ctx, -18, 62, 36, 26, 8); ctx.fill();
          ctx.fillStyle = '#8a5a2a'; ctx.fillRect(-18, 70, 36, 8);
          ctx.restore();
        }
        var ru = seg(t, 0.4, 3.6);
        racer(ctx, lerp(1090, 1580, ru), lerp(820, 600, ru) - Math.abs(Math.sin(t * 7)) * 30, 0.8, t, 0, true);
        ctx.save(); ctx.translate(940, 860);
        ctx.fillStyle = '#7a2a1c';
        ctx.beginPath(); ctx.moveTo(-70, 0); ctx.lineTo(70, 0); ctx.lineTo(24, -260); ctx.lineTo(-24, -260); ctx.fill();
        ctx.fillStyle = '#f8f0dc'; ctx.fillRect(-26, -200, 52, 150);
        ctx.rotate(Math.sin(t * Math.PI / 0.6) * 0.5);
        ctx.fillStyle = '#e8c060'; ctx.fillRect(-5, -300, 10, 290);
        ctx.fillRect(-18, -250, 36, 30);
        ctx.restore();
        additive(ctx, function () { dot(ctx, '#ffd8f0', bx + 60, by - 150 * rise, 220 * rise, 0.35 * rise); });
      },
      title: function (ctx, t, d, run) {
        // a sheet of music unrolled on gold rods, the name written on its staff
        var at = 1.2, k = outBack(seg(t, at, at + 0.5), 1.3);
        ctx.save();
        ctx.translate(800, 210 - (1 - k) * 400);
        ctx.rotate(wobble(t, at + 0.5, 0.025, 7, 2.4));
        ctx.globalAlpha = run.alpha;
        ctx.fillStyle = '#fffaf0'; roundRect(ctx, -560, -105, 1120, 210, 18); ctx.fill();
        ctx.strokeStyle = 'rgba(26,26,36,0.35)'; ctx.lineWidth = 3;
        for (var l = 0; l < 5; l++) { ctx.beginPath(); ctx.moveTo(-520, -50 + l * 25); ctx.lineTo(520, -50 + l * 25); ctx.stroke(); }
        ctx.fillStyle = '#e8c060';
        [-1, 1].forEach(function (s) {
          ctx.fillRect(s * 560 - 16, -125, 32, 250);
          ctx.beginPath(); ctx.arc(s * 560, -125, 24, 0, Math.PI * 2); ctx.arc(s * 560, 125, 24, 0, Math.PI * 2); ctx.fill();
        });
        noteGlyph(ctx, -500, 30, 1.2, '#1a1a24', false);
        noteGlyph(ctx, 450, 10, 1.2, '#1a1a24', true);
        ctx.font = 'bold 26px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#a01e44'; ctx.fillText('SKY SPRINT', 0, -74);
        titleText(ctx, (run.info.name || 'Music Box Symphony').toUpperCase(), 0, 16, 880, 96, '#a01e44', '#ffe8f0', 8);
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
    Thumbs.registerWorld('ss_musicbox', {
      sky: { top: '#24185a', horizon: '#ff9ac0', sun: [-0.5, 0.3, 0.6], clouds: 0.5, tint: '#ffe4f0' },
      camera: [[38, 22, 46], [-4, 10, -8], 52],
      build: function (parts, k) {
        for (var i = 0; i < 36; i++) {
          var a = Math.sin(i * 12.9898) * 43758.5453, f = a - Math.floor(a);
          var b2 = Math.sin(i * 78.233) * 12345.678, g = b2 - Math.floor(b2);
          k.shape('sph', [(f - 0.5) * 260, -18 + (i % 3), (g - 0.5) * 160 - 20], [24, 7, 18], i % 2 ? '#ffd8e8' : '#f0c8e0');
        }
        // the music box: rosewood, gold inlay, the jewel tray's velvet
        k.box([-6, -4, -14], [44, 12, 24], '#7a2a1c');
        k.box([-6, 2.1, -14], [44, 0.4, 24], '#a01e44', { st: 1 });
        k.box([-6, -10.6, -14], [45, 1.2, 25], '#e8c060', { m: 'metal' });
        for (var p = 0; p < 3; p++) {
          k.box([-20 + p * 14, -4, -1.9], [10, 7, 0.2], '#e8c060', { m: 'metal' });
          k.box([-20 + p * 14, -4, -1.75], [8.6, 5.6, 0.2], '#7a2a1c');
          k.shape('box', [-20 + p * 14, -4, -1.6], [2.6, 2.6, 0.2], '#ece4f4', { r: [0, 0, Math.PI / 4] });
        }
        // the lid standing open, its mirror catching the light
        k.box([-6, 16, -26.6], [44, 28, 1.2], '#7a2a1c');
        k.box([-6, 16, -25.9], [40, 24, 0.2], '#dce6f2', { m: 'metal' });
        // the turning cylinder, its pins, and the comb
        k.shape('cyl', [-14, 3.4, -10], [3.4, 16, 3.4], '#d8a838', { r: [0, 0, H], m: 'metal' });
        for (var q = 0; q < 14; q++) k.box([-21 + q, 5.2 - (q % 3) * 0.3, -10 + (q % 4) * 0.5], [0.25, 0.4, 0.25], '#eef2fa', { m: 'metal' });
        // the ballerina on her turntable in the tray
        k.shape('cyl', [8, 2.5, -16], [8, 0.3, 8], '#fbe0ea');
        k.shape('cyl', [8, 3.6, -16], [1.4, 2.0, 1.4], '#e8c060', { m: 'metal' });
        k.box([8, 6.2, -16], [0.4, 3.2, 0.4], '#ffd8e4');
        k.shape('cyl', [8, 7.8, -16], [3.6, 0.3, 3.6], '#ffc8dc');
        k.box([8, 8.7, -16], [1.0, 1.4, 0.6], '#ff8ab8');
        k.shape('sph', [8, 10.0, -16], [0.9, 0.9, 0.9], '#fbe8e0');
        k.box([8.3, 6.8, -14], [0.36, 0.36, 3.0], '#ffd8e4', { r: [0.3, 0, 0] });
        // the piano keys climbing in front, a hammer punching out
        for (var key = 0; key < 9; key++) {
          k.box([24, -2 + key * 0.7, 10 - key * 3], [10, 1.2, 2.9], '#f8f0dc', { st: 1 });
          if (key % 7 !== 2 && key % 7 !== 6) k.box([27, -0.7 + key * 0.7, 8.5 - key * 3], [4, 1.4, 1.4], '#1a1418');
        }
        k.box([30, 4, -2], [2, 14, 28], '#1a1418');
        k.box([25.5, 2.6, -3], [8, 3, 3.4], '#c8302a');
        // the metronome
        k.box([-34, -2, 12], [8, 14, 6], '#7a2a1c');
        k.box([-30, 6, 12], [0.6, 18, 0.6], '#e8c060', { r: [0, 0, 0.4], m: 'metal' });
        k.box([-33.5, 13, 12], [3, 1.4, 3], '#e8c060', { m: 'metal' });
        // notes in the air, the note floor's colours
        var cols = ['#e8303a', '#ffc83a', '#3a9ae8', '#9a5ae8'];
        for (var n = 0; n < 7; n++) {
          k.shape('sph', [-18 + n * 7, 20 + (n % 3) * 3, 6 - n * 2], [1.6, 1.2, 0.8], cols[n % 4]);
          k.box([-17.3 + n * 7, 22 + (n % 3) * 3, 6 - n * 2], [0.25, 4, 0.25], cols[n % 4]);
        }
        who(k, 24, 4, 3.1, 'red', { y: 2.2, anim: 'run', time: 0.2 });
        who(k, -14, -10, 1.6, 'blue', { y: 5.2, anim: 'run', time: 0.5 });
        who(k, -30, 10, 0.6, 'red', { y: 15, anim: 'jump', time: 0.4 });
      }
    });
  }
})(window);
