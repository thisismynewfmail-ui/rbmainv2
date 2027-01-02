/* The Clay House (app/game/maps/events/whodunit/MYPLACE.py): what is painted on
   it, what moves in it, its golem's client half, its arrival and its picture. */
(function (global) {
  'use strict';
  var CLAY = '#a8744a', DARK = '#8a5a3a';

  // ============================================================ painters
  // (a decal is a 128 x 128 picture; ``decal="MYPLACE_sign"`` on a part of the map prints it)
  var T = global.Textures;
  if (T && T.registerPainter) {
    T.registerPainter('MYPLACE_sign', function (ctx) {
      ctx.fillStyle = '#f2e6c8'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#4a2c1a'; ctx.font = 'bold 40px Georgia'; ctx.textAlign = 'center';
      ctx.fillText('POTS', 64, 58); ctx.fillText('& JARS', 64, 100);
    });
  }

  // ================================================================ rigs
  var Rigs = global.Rigs, W = global.WdRig;
  if (Rigs && W) {
    // a lamp swinging over the well, higher when the golem is about
    Rigs.register('MYPLACE_lamp', function (spec, ctx) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var out = ctx.twist && ctx.twist().on ? 1 : 0;
          var f = Rigs.child(Rigs.frame(spec.p, 0, 1), [0, 4, 0], 0, 0, Math.sin(t * 1.7) * (0.1 + 0.3 * out));
          pen.part(f, 'cyl', [0, -2, 0], [0.12, 4, 0.12], '#2a2a30');
          pen.part(f, 'rbox', [0, -4.4, 0], [1.1, 1.3, 1.1], '#ffc860', { m: 'neon' });
        }
      };
    });
  }

  // ============================================================ the twist
  if (global.WdTwists) global.WdTwists.register('MYTWIST', function (api) {
    var golem = api.movers();
    function giant(pen, m) {               // clay, in steps matched to the ground it covers
      var f = Rigs.frame(m.p, m.yaw, 1), k = Math.sin(m.walked * 0.45) * 0.5;
      pen.part(f, 'rbox', [0, 7.6, 0], [5, 5.4, 3], CLAY);
      pen.part(f, 'rbox', [0, 11.6, 0.3], [2.8, 2.6, 2.8], CLAY);
      pen.part(f, 'box', [0, 11.9, 1.72], [1.7, 0.3, 0.1], '#ffb347', { m: 'neon' });
      [-1, 1].forEach(function (s) {
        pen.part(Rigs.child(f, [s * 1.35, 5, 0], s * k, 0, 0), 'rbox', [0, -2.5, 0], [1.9, 5, 2.2], DARK);
        var up = m.more[0] ? -2.2 : -s * k;            // (its arms out, when they are full)
        pen.part(Rigs.child(f, [s * 3.3, 9.8, 0], up, 0, 0), 'rbox', [0, -2.8, 0], [1.6, 5.8, 1.8], CLAY);
      });
    }
    return {
      text: { warn: 'CLAY ON THE COBBLES', warnSub: 'Something heavy is out in the lane',
              on: 'THE GOLEM WALKS', onSub: 'It takes hold of whoever runs -- so walk', off: 'It is only clay again',
              colour: '#e8a060', chip: 'THE GOLEM', warnSound: 'wd_MYPLACE_step', onSound: 'wd_MYPLACE_wake' },
      reset: function () { golem.sync([]); },
      data: function (tw) { golem.sync(tw && tw.g ? [tw.g] : []); },
      hud: function (tw) { return tw.held ? 'it has <b>' + api.esc(api.nameOf(tw.held)) + '</b>' : ''; },
      message: function (msg) {
        if (msg.what !== 'grab') return;
        api.play('wd_MYPLACE_wake', api.playerPos(msg.id), 1);
        if (msg.id === api.client.myId) api.arena.banner('IT HAS YOU', 'Next time, walk (hold Shift)', 'red', 2400);
      },
      step: function () { return api.on() ? { dark: 0.35 } : null; },
      draw: function (renderer, dt, time) {
        golem.step(dt);
        var pen = api.pen(renderer);
        golem.each(function (m) {
          giant(pen, m);
          var beat = Math.floor(m.walked * 0.45 / Math.PI);
          if (beat === m.beat) return;     // a foot comes down
          m.beat = beat;
          api.play('wd_MYPLACE_step', m.p, 0.9);
          api.ring(m.p, { to: 9, colour: '#d8b890', a: 0.5 });
          api.burst(m.p, { n: 6, colours: [CLAY, DARK], size: 0.3, speed: 5, up: 4, floor: 0 });
        });
      },
      jolt: function () {                  // and the ground shakes, close by
        var by = 0, me = api.eye();
        golem.each(function (m) { by = Math.max(by, 1 - Math.hypot(m.p[0] - me[0], m.p[2] - me[2]) / 40); });
        return by > 0 ? [0, Math.sin(api.now() * 21) * 0.06 * by, 0, 0] : null;
      },
      // how each solid (or each of a group) is seen to come and go
      solids: { doors: { move: 'rise', secs: 1.2 }, traps: { move: 'flap', axis: 'x', secs: 0.4 } }
    };
  });

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('wd_MYPLACE_step', function (vol) {
      this.noise({ filter: 'lowpass', freq: 220, freqEnd: 60, dur: 0.35, gain: 0.35 * vol });
    });
    GA.register('wd_MYPLACE_wake', function (vol) {
      this.tone({ type: 'sawtooth', freq: 62, freqEnd: 48, dur: 1.1, gain: 0.08 * vol });
      this.later(200, function () { this.noise({ filter: 'lowpass', freq: 400, freqEnd: 120, dur: 0.9, gain: 0.2 * vol }); });
    });
  }

  // ======================================================= arrival scene
  // drawn on a 2D canvas 1600 x 900 (K.VW x K.VH); t in seconds; about seven of them
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, seg = K.seg;
    Intro.register('wd_MYPLACE', {
      name: 'The Clay House', tagline: 'Prague, 1590: walk, and it will let you by.', accent: CLAY,
      cues: [[0.4, 'wd_MYPLACE_step', 0.8], [1.4, 'wd_MYPLACE_step', 0.9], [2.6, 'wd_MYPLACE_wake', 0.8]],
      shakes: [[0.4, 3, 0.3], [1.4, 4, 0.3]],           // [at, how hard, how long]
      tagY: 300, tagAt: 3.8,
      setup: function (r) { return { stars: K.makeStars(r, 90, 0, 420) }; },
      draw: function (ctx, t, d) {
        ctx.fillStyle = '#141a30'; ctx.fillRect(0, 0, K.VW, K.VH);
        K.stars(ctx, d.stars, t, 0.8);
        var up = K.outBack(seg(t, 0.2, 2.4), 1.2);
        ctx.fillStyle = CLAY; ctx.fillRect(620, 900 - 560 * up, 360, 620);
        ctx.fillStyle = K.rgba('#ffb347', seg(t, 2.5, 2.8)); ctx.fillRect(690, 520, 80, 26); ctx.fillRect(830, 520, 80, 26);
      },
      title: function (ctx, t, d, run) {
        ctx.globalAlpha = run.alpha * seg(t, 3.0, 3.6);
        ctx.fillStyle = '#f2e6c8'; ctx.textAlign = 'center';
        ctx.font = 'bold ' + K.fitSize(ctx, run.info.name || '', 'bold #px Georgia', 96, 1300, 0.04) + 'px Georgia';
        ctx.fillText(run.info.name || 'The Clay House', 800, 230);
        ctx.textAlign = 'left'; ctx.globalAlpha = 1;
      }
    });
  }

  // ========================================================= the picture
  // a little set of parts for the world page, seen from ``camera`` ([eye, target, fov])
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('wd_MYPLACE', {
      sky: { top: '#141a30', horizon: '#4a4a6a', sun: [0.4, 0.5, -0.3], clouds: 0.5, tint: '#c8c8ff' },
      camera: [[16, 9, 18], [0, 5, 0], 50],
      build: function (parts, k) {
        k.box([0, -0.5, 0], [60, 1, 60], '#6a6458');
        k.shape('rbox', [0, 7.6, -4], [5, 5.4, 3], CLAY); k.shape('rbox', [0, 11.6, -3.7], [2.8, 2.6, 2.8], CLAY);
        k.box([0, 11.9, -2.28], [1.7, 0.3, 0.1], '#ffb347', { m: 'neon' });
        k.box([-1.4, 2.5, -4], [1.9, 5, 2.2], DARK); k.box([1.4, 2.5, -4], [1.9, 5, 2.2], DARK);
        k.player(-6, 4, 0.8, { anim: 'run', time: 0.3 }); k.player(6, 6, -2.4, { anim: 'idle', time: 0.4 });
      }
    });
  }
})(window);
