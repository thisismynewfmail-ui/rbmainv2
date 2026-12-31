/* A trial set for the Renaissance fair (sets/last_light/renfaire.js), not in the repo: an example of a map with a set file of its own. */
(function (global) {
  'use strict';
  var SR = global.SetRecipes = global.SetRecipes || {};
  SR.last_light = SR.last_light || {};
  var RED = '#c42b2a', BLUE = '#2a5ab8', GOLD = '#e8b83a', WHITE = '#f4f2ea';

  SR.last_light.renfaire = {
    ground: '#5a8a3a', patches: ['#4e7e30', '#6a9a42'],
    layers: [
      { kind: 'tent', dist: [6, 14], count: 2, wings: true, k: 1.1, opt: { cols: [RED, WHITE] } },
      { kind: 'autumn', dist: [60, 110], count: 12, k: 1.8, space: 9 },
      { kind: 'hill', dist: [140, 280], count: 6, k: 3, opt: { col: '#4a7a34' }, space: 40 }
    ],
    dress: ['flowers', 'grass', 'hay'], density: 0.6, birds: 6,
    sky: { top: '#3a7ad0', horizon: '#dceaf2', sun: [-0.55, 0.42, 0.42], clouds: 0.6, tint: '#ffe8c0' },
    fog: { color: '#d8e4ec', start: 110, end: 700, max: 0.3 },
    shot: {
      centre: [8, 0.3, -4], skip: [0, 1, 2], rocket: false, blast: false,
      slots: [{ at: [1, 0.3, 3], yaw: 3.0 }, { at: [8, 0.3, 6], yaw: 3.2 }, { at: [15, 0.3, 2], yaw: 3.4 }],
      camera: { az: 22, elevExact: 20, fit: true, swing: 14, margin: 0.06 }
    },
    sig: function (K, B, S, at) {
      // the diorama's royal box and its canopy stood between the lens and the field
      var P = S.env.parts;
      for (var i = P.length - 1; i >= 0; i--) {
        if (!P[i].set && P[i].p[2] > 18 && P[i].p[2] < 34 && P[i].p[0] > 5 && P[i].p[0] < 56) P.splice(i, 1);
      }
      // the joust, at the clash: the map's own rig, caught mid-charge
      S.rig('renfaire_joust', { p: [8, 0.3, -18], x0: -26, x1: 42, lane: 5 }, { t: 26 * 38 + 3.2 });
      S.rig('renfaire_dragon', { p: [-34, 4, -40], yaw: 0.7 }, { events: [[2, 'lure']] });
      S.rig('renfaire_banners', { p: [0, 0, 0], points: [[-30, 15, -48], [-10, 15, -48], [10, 15, -48], [30, 15, -48], [50, 15, -48]],
                                  colours: [RED, GOLD, BLUE] });
      // the stands, full: mannequins on every step, cheering
      S.pen(function (pen, t) {
        for (var row = 0; row < 3; row++) {
          for (var n = 0; n < 17; n++) {
            var seed = row * 20 + n;
            Mannequin.draw(pen, Rigs.frame([-38 + n * 6 + (row % 2) * 3, 3 + row * 4, -49.5 - row * 4], (at.r() - 0.5) * 0.4),
                           Mannequin.merge({ t: t, hat: ['sunhat', 'cap', ''][seed % 3] || undefined }, Mannequin.cheer(t + seed * 0.37, seed)));
          }
        }
      });
    },
    finish: function (K, B, S, at) {
      // straw knocked up where the lances met, clear of every face
      S.add(FX.confetti([8, 6, -18], { count: 40, radius: 5, seed: 5, colors: [GOLD, '#d8b050', WHITE] }));
    }
  };
})(window);
