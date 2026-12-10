/* Corniche Grand Prix -- being built (a placeholder until then): its arrival scene,
   its moving scenery and its world-page picture will live here. */
(function (global) {
  'use strict';
  var NAME = 'Corniche Grand Prix', ACCENT = '#ff3a3a';
  var Intro = global.AreaIntro;
  if (Intro) {
    Intro.register('br_corniche', {
      tagline: 'Coming soon.', accent: ACCENT, cues: [],
      setup: function () { return {}; },
      draw: function (ctx) { ctx.fillStyle = '#1a2230'; ctx.fillRect(0, 0, Intro.kit.VW, Intro.kit.VH); },
      title: function (ctx, t, d, run) {
        ctx.font = 'bold 96px ' + Intro.kit.HEAVY;
        ctx.textAlign = 'center';
        ctx.fillStyle = ACCENT;
        ctx.fillText((run.info.name || NAME).toUpperCase(), 800, 450);
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('br_corniche', {
      camera: [[30, 18, 40], [0, 5, -2], 46],
      build: function (parts, k) { k.box([0, -0.5, 0], [120, 1, 90], '#4b974b', { st: 1 }); }
    });
  }
})(window);
