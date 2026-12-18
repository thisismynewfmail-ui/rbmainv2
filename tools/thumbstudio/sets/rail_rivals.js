/* Rail Rivals' places, built out round each map's own set (sets/expand.js).
   Each recipe is the map's world-page description made into a set: what
   flanks the track, what stands beyond it, what lies about, the sky. */
(function (global) {
  'use strict';
  var SR = global.SetRecipes = global.SetRecipes || {};
  var GOLD_SKY = { top: '#3a5f9a', horizon: '#f2b06a', sun: [0.62, 0.32, -0.45], clouds: 0.3, tint: '#ffd8a0' };
  var WEST = ['cactus', 'barrel', 'crates', 'hay', 'tumbleweed', 'rock', 'wagon', 'bush'];

  /* The set's canyon rocks are single boxes; out here they become buttes,
     banded and capped on their own talus, where the boxes stood. */
  function buttes(K, B, S, at) {
    var P = S.env.parts, ROCK = { '#9a5a3a': 1, '#7a442c': 1, '#a8603e': 1 }, bases = [];
    for (var i = P.length - 1; i >= 0; i--) {
      var q = P[i];
      if (q.set || q.t !== 'box' || !ROCK[q.c] || q.s[0] < 12) continue;
      if (q.p[1] < q.s[1] * 0.6) bases.push(q);
      P.splice(i, 1);
    }
    bases.forEach(function (q) { K.butte(B, q.p[0], at.y, q.p[2], q.s[0] * 1.25, q.s[1] / 0.7 * 0.8, q.s[2] * 1.35, at.r, q.c); });
  }

  SR.rail_rivals = {
    // the card: two lines meeting at the junction in a red canyon town
    card: {
      ground: '#b98d5a', patches: ['#a8784a', '#c89a68'],
      layers: [
        { kind: 'falseFront', dist: [6, 16], count: 4, wings: true, k: 0.9, opt: { sign: 'SALOON' } },
        { kind: 'waterTower', dist: [18, 30], count: 1, k: 1.2 },
        { kind: 'falseFront', dist: [22, 40], count: 6, k: 1.05, space: 9, opt: { sign: 'GENERAL STORE' } },
        { kind: 'windmill', dist: [40, 70], count: 2, k: 1.3 },
        { kind: 'mesa', dist: [220, 320], count: 6, k: 2.4, col: '#b0583a', space: 40 },
        { kind: 'mesa', dist: [380, 560], count: 6, k: 3.2, col: '#9a4a36', space: 50 }
      ],
      dress: WEST, density: 1.1, crowd: 3, weather: 'dust', birds: 4, sig: buttes,
      sky: GOLD_SKY, fog: { color: '#e8a878', start: 70, end: 480, max: 0.55 }
    },
    dustbowl: {
      ground: '#b07a4a', patches: ['#a06a3a', '#c08a5a'],
      layers: [
        { kind: 'falseFront', dist: [6, 16], count: 6, wings: true, opt: { sign: 'ASSAY OFFICE' } },
        { kind: 'falseFront', dist: [18, 34], count: 7, k: 1.1, space: 9, opt: { sign: 'GENERAL STORE' } },
        { kind: 'waterTower', dist: [26, 40], count: 1, k: 1.2 },
        { kind: 'windmill', dist: [44, 70], count: 2, k: 1.3 },
        { kind: 'mesa', dist: [200, 300], count: 6, k: 2.4, col: '#a0522d', space: 40 },
        { kind: 'mesa', dist: [360, 540], count: 7, k: 3.2, col: '#8a4430', space: 50 }
      ],
      dress: WEST, density: 1.1, weather: 'dust', birds: 3, sig: buttes,
      sky: GOLD_SKY, fog: { color: '#e0a070', start: 70, end: 520, max: 0.45 }
    },
    silverpine: {
      ground: '#eef3f8', patches: ['#dfe8f2', '#f8fbff'], studs: false,
      layers: [
        { kind: 'snowpine', dist: [5, 14], count: 8, wings: true, k: 1.2 },
        { kind: 'snowpine', dist: [16, 40], count: 14, k: 1.3, space: 5 },
        { kind: 'snowpine', dist: [45, 90], count: 14, k: 1.8, space: 7, grow: true },
        { kind: 'mountain', dist: [140, 260], count: 5, k: 3.2, opt: { col: '#8a96a8', snow: true }, grow: true, space: 50 },
        { kind: 'mountain', dist: [300, 480], count: 5, k: 4.6, opt: { col: '#9aa6b8', snow: true }, grow: true, space: 60 }
      ],
      dress: ['snowpine', 'rock', 'drift', 'drift', 'crates', 'barrel'], dressOpt: { col: '#d8dee6' }, density: 0.9,
      weather: 'snow', sky: { top: '#4f78b0', horizon: '#dfe8f2', sun: [0.35, 0.42, 0.55], clouds: 0.5, tint: '#eaf2ff' },
      fog: { color: '#dfe8f2', start: 60, end: 480, max: 0.5 }
    },
    redrock: {
      ground: '#b0583a', patches: ['#9a4a30', '#c06a48'],
      layers: [
        { kind: 'boulders', dist: [6, 16], count: 4, wings: true, k: 1.6, opt: { col: '#a85a3a' } },
        { kind: 'mesa', dist: [60, 110], count: 5, k: 1.8, col: '#a84e34', space: 26 },
        { kind: 'mesa', dist: [130, 260], count: 7, k: 3.4, col: '#93432e', grow: true, space: 34 },
        { kind: 'mesa', dist: [300, 480], count: 6, k: 4.8, col: '#7e3a2a', grow: true, space: 44 }
      ],
      dress: ['rock', 'boulders', 'cactus', 'bush', 'crates', 'barrel', 'tumbleweed'], dressOpt: { col: '#a05a40' }, density: 1,
      weather: 'dust', birds: 4,
      sky: { top: '#35305e', horizon: '#ff8a50', sun: [0.82, 0.14, 0.3], clouds: 0.4, tint: '#ffb888' },
      fog: { color: '#e08a60', start: 70, end: 560, max: 0.42 }
    },
    lantern: {
      ground: '#3a2a24', patches: ['#2a1e1a', '#4a3a2e'], studs: false, night: true,
      layers: [
        { kind: 'cliff', dist: [6, 16], count: 4, wings: true, k: 1.1, opt: { col: '#4a3a32', h: 30 }, space: 16 },
        { kind: 'crystals', dist: [10, 30], count: 10, k: 1.6, opt: { col: '#7ad8ff' }, space: 5 },
        { kind: 'cliff', dist: [34, 70], count: 6, k: 1.6, opt: { col: '#3a2e28', h: 36 }, space: 20 },
        { kind: 'mushroom', dist: [12, 40], count: 8, k: 1.4, opt: { col: '#7affd8', glow: true }, space: 5 }
      ],
      dress: ['crystals', 'mushroom', 'boulders', 'crates', 'barrel', 'torch'], dressOpt: { col: '#b06aff', glow: true }, density: 1,
      weather: 'embers', sky: { top: '#0a0806', horizon: '#2a1408', sun: [0.25, 0.9, 0.35], clouds: 0, tint: '#ffb070' },
      fog: { color: '#1a0e08', start: 30, end: 180, max: 0.65 }
    },
    goldspike: {
      ground: '#b8a070', patches: ['#a89060', '#c8b080'],
      layers: [
        { kind: 'conifer', dist: [6, 16], count: 6, wings: true, k: 1.1, opt: { col: '#3a5a3a' } },
        { kind: 'conifer', dist: [24, 60], count: 12, k: 1.3, opt: { col: '#3f6040' }, space: 6 },
        { kind: 'hill', dist: [80, 160], count: 5, k: 2.6, opt: { col: '#8a8a5a' }, space: 40 },
        { kind: 'mountain', dist: [200, 400], count: 6, k: 4.2, opt: { col: '#7a8aa0', snow: true }, grow: true, space: 60 }
      ],
      dress: ['bush', 'rock', 'crates', 'barrel', 'wagon', 'bush'], dressOpt: { col: '#8a9a6a' }, density: 1, birds: 4,
      sky: { top: '#3a6ab8', horizon: '#f2e6c8', sun: [0.3, 0.9, -0.25], clouds: 0.35, tint: '#fff2d8' },
      fog: { color: '#e8e0d0', start: 90, end: 620, max: 0.35 }
    },
    union: {
      ground: '#4a4a50', patches: ['#3e3e44', '#56565c'], night: true,
      layers: [
        { kind: 'tower', dist: [6, 14], count: 4, wings: true, k: 0.9, opt: { h: 30, lit: 0.5 }, space: 14 },
        { kind: 'factory', dist: [24, 48], count: 2, k: 1.1, opt: { lit: 0.4 }, space: 20 },
        { kind: 'townhouse', dist: [20, 40], count: 6, k: 1.1, opt: { floors: 3, lit: 0.5 }, space: 8 },
        { kind: 'tower', dist: [60, 140], count: 12, k: 1.3, opt: { lit: 0.55 }, grow: true, space: 14 },
        { kind: 'tower', dist: [160, 320], count: 12, k: 1.9, opt: { lit: 0.6 }, grow: true, space: 20 }
      ],
      dress: ['crates', 'barrel', 'containers', 'signal', 'streetlamp', 'cone'], dressOpt: { lit: true }, density: 0.9,
      sky: { top: '#1a2448', horizon: '#e8865a', sun: [0.18, 0.12, -0.96], clouds: 0.4, tint: '#ffb88a' },
      fog: { color: '#6a4a5a', start: 60, end: 520, max: 0.4 }
    },
    thunder: {
      ground: '#6a8a4a', patches: ['#5a7a3e', '#7a9a58'],
      layers: [
        { kind: 'powerPole', dist: [6, 18], count: 4, wings: true, k: 1 },
        { kind: 'silo', dist: [24, 44], count: 3, k: 1.3, opt: { col: '#c8c0b0' }, space: 8 },
        { kind: 'townhouse', dist: [26, 50], count: 5, k: 1, opt: { floors: 1 }, space: 9 },
        { kind: 'windmill', dist: [40, 80], count: 3, k: 1.2 },
        { kind: 'hill', dist: [120, 260], count: 6, k: 2.8, opt: { col: '#5a7a44' }, space: 40 }
      ],
      dress: ['grass', 'hay', 'barrel', 'crates', 'bush', 'grass'], density: 1, weather: 'rain',
      sky: { top: '#1e242e', horizon: '#c8b888', sun: [-0.7, 0.16, 0.4], clouds: 0.95, tint: '#c8ccc0' },
      fog: { color: '#8a8a7a', start: 50, end: 420, max: 0.5 }
    },
    sidewinder: {
      ground: '#d8b878', patches: ['#c8a868', '#e8c888'], studs: false,
      layers: [
        { kind: 'dune', dist: [8, 22], count: 4, wings: true, k: 0.9, opt: { col: '#d8b070' }, space: 14 },
        { kind: 'factory', dist: [36, 60], count: 1, k: 1, opt: { wall: '#c8b8a0' } },
        { kind: 'wagon', dist: [20, 40], count: 2, k: 1.2 },
        { kind: 'dune', dist: [60, 140], count: 8, k: 1.8, opt: { col: '#d0a868' }, space: 24 },
        { kind: 'dune', dist: [160, 360], count: 8, k: 3, opt: { col: '#c89c60' }, grow: true, space: 36 }
      ],
      dress: ['tumbleweed', 'rock', 'cactus', 'barrel', 'crates'], density: 0.8, weather: 'dust',
      sky: { top: '#7a9ec4', horizon: '#f0d6a6', sun: [0.42, 0.62, -0.4], clouds: 0.3, tint: '#ffe8c4' },
      fog: { color: '#e8c898', start: 50, end: 360, max: 0.6 }
    },
    gusher: {
      ground: '#6a5a40', patches: ['#5a4a32', '#7a6a4c'],
      layers: [
        { kind: 'derrick', dist: [6, 18], count: 4, wings: true, k: 1.1 },
        { kind: 'derrick', dist: [22, 60], count: 10, k: 1.3, space: 7 },
        { kind: 'tank', dist: [30, 60], count: 3, k: 1.2, space: 12 },
        { kind: 'factory', dist: [60, 100], count: 1, k: 1.3 },
        { kind: 'tent', dist: [20, 40], count: 3, k: 0.9 },
        { kind: 'hill', dist: [140, 300], count: 6, k: 3, opt: { col: '#6a5a44' }, space: 40 }
      ],
      dress: ['barrel', 'crates', 'wagon', 'tumbleweed', 'rock'], density: 1,
      sky: { top: '#2e3a7a', horizon: '#ff9448', sun: [0.62, 0.2, -0.55], clouds: 0.55, tint: '#ffc488' },
      fog: { color: '#d87a48', start: 70, end: 520, max: 0.42 }
    },
    pelican: {
      ground: '#6a9a5a', patches: ['#5a8a4e', '#d8c898'], water: { col: '#2a8ad0', y: -0.8 },
      layers: [
        { kind: 'townhouse', dist: [6, 16], count: 5, wings: true, opt: { wall: '#f4c8d0' } },
        { kind: 'townhouse', dist: [24, 50], count: 9, k: 1, space: 8 },
        { kind: 'lighthouse', dist: [60, 100], count: 1, k: 1.4 },
        { kind: 'rowboat', dist: [40, 90], count: 4, k: 1.2, y: -0.6 },
        { kind: 'hill', dist: [120, 240], count: 5, k: 2.6, opt: { col: '#5a8a4a' }, space: 40 }
      ],
      dress: ['flowers', 'bench', 'streetlamp', 'barrel', 'crates', 'bush'], density: 0.9, birds: 6,
      sky: { top: '#2a7ad0', horizon: '#cfeaf8', sun: [0.4, 0.7, -0.45], clouds: 0.35, tint: '#fff8ec' },
      fog: { color: '#cfe6f6', start: 90, end: 640, max: 0.32 }
    },
    longhorn: {
      ground: '#a8885a', patches: ['#98784a', '#b8986a'],
      layers: [
        { kind: 'falseFront', dist: [6, 16], count: 5, wings: true, opt: { sign: 'AUCTION BARN' } },
        { kind: 'waterTower', dist: [24, 40], count: 1, k: 1.2 },
        { kind: 'windmill', dist: [30, 60], count: 2, k: 1.2 },
        { kind: 'falseFront', dist: [30, 50], count: 5, k: 1.1, space: 9 },
        { kind: 'mesa', dist: [130, 300], count: 6, k: 3, col: '#a8683a', grow: true, space: 36 }
      ],
      dress: ['hay', 'barrel', 'wagon', 'cactus', 'tumbleweed', 'crates'], density: 1, weather: 'dust',
      sky: { top: '#2a3a7a', horizon: '#ffb060', sun: [-0.6, 0.22, -0.5], clouds: 0.35, tint: '#ffd8a0' },
      fog: { color: '#e8a868', start: 70, end: 520, max: 0.42 }
    },
    zigzag: {
      ground: '#5a8a3a', patches: ['#4a7a30', '#6a9a48'],
      layers: [
        { kind: 'bush', dist: [6, 20], count: 10, wings: true, k: 1.4, opt: { col: '#2f6a2a' }, space: 4 },
        { kind: 'pagoda', dist: [40, 80], count: 1, k: 1.3, opt: { col: '#c8a040' } },
        { kind: 'hill', dist: [50, 120], count: 6, k: 2.2, opt: { col: '#4a7a36' }, space: 30 },
        { kind: 'mountain', dist: [180, 380], count: 6, k: 4.6, opt: { col: '#8a7a9a', snow: true }, grow: true, space: 60 }
      ],
      dress: ['bush', 'bush', 'flowers', 'rock', 'grass'], dressOpt: { col: '#2f6a2a' }, density: 1.1, clouds: 8, cloudY: 20, cloudK: 4,
      sky: { top: '#4f6cc0', horizon: '#ffd0b4', sun: [0.7, 0.2, -0.5], clouds: 0.8, tint: '#ffe8d8' },
      fog: { color: '#f0d0c8', start: 60, end: 480, max: 0.45 }
    },
    redcentre: {
      ground: '#b8582a', patches: ['#a84a20', '#c8683a'],
      layers: [
        { kind: 'oak', dist: [6, 16], count: 4, wings: true, opt: { col: '#8a9a6a' } },
        { kind: 'mesa', dist: [80, 160], count: 2, k: 3.4, col: '#c0502a', space: 60 },
        { kind: 'deadTree', dist: [20, 60], count: 6, k: 1.4, opt: { col: '#e8e0d0' }, space: 8 },
        { kind: 'falseFront', dist: [26, 44], count: 2, k: 1, opt: { sign: 'PUB', wall: '#e8d8b8' } },
        { kind: 'dune', dist: [200, 400], count: 6, k: 3, opt: { col: '#b8582a' }, grow: true, space: 40 }
      ],
      dress: ['grass', 'rock', 'bush', 'barrel', 'grass'], dressOpt: { col: '#c8a050' }, density: 1, weather: 'dust',
      sky: { top: '#4a58a8', horizon: '#ffa45a', sun: [-0.6, 0.18, -0.6], clouds: 0.3, tint: '#ffd8b0' },
      fog: { color: '#e89860', start: 80, end: 560, max: 0.4 }
    },
    bayou: {
      ground: '#3a5a3a', patches: ['#2e4e30', '#4a6a44'], water: { col: '#2a4a5a', y: -0.7 }, night: true,
      layers: [
        { kind: 'oak', dist: [6, 16], count: 5, wings: true, k: 1.2, opt: { col: '#2a4a2a' } },
        { kind: 'townhouse', dist: [20, 40], count: 4, k: 1, opt: { floors: 2, wall: '#d8c8a8', lit: 0.6 }, space: 9 },
        { kind: 'deadTree', dist: [24, 70], count: 10, k: 1.6, opt: { col: '#3a3a2a' }, space: 7 },
        { kind: 'oak', dist: [80, 200], count: 12, k: 2.4, opt: { col: '#24402a' }, grow: true, space: 20 }
      ],
      dress: ['reeds', 'reeds', 'lantern', 'barrel', 'crates', 'bush'], dressOpt: { col: '#ffb347' }, density: 1,
      weather: 'fireflies', moon: { side: 0.3, h: 160, k: 5 }, stars: 60,
      sky: { top: '#26306c', horizon: '#e8909a', sun: [-0.7, 0.08, -0.5], clouds: 0.4, tint: '#c8c8f0' },
      fog: { color: '#4a4a7a', start: 40, end: 360, max: 0.5 }
    },
    firemountain: {
      ground: '#5aa03a', patches: ['#4a9030', '#6ab048'], water: { col: '#2a9ae0', y: -0.8 },
      layers: [
        { kind: 'palm', dist: [6, 16], count: 6, wings: true, k: 1.1 },
        { kind: 'factory', dist: [30, 60], count: 1, k: 1.2, opt: { wall: '#c8b8a0' } },
        { kind: 'palm', dist: [24, 70], count: 10, k: 1.2, space: 6 },
        { kind: 'mountain', dist: [140, 240], count: 1, k: 5.5, opt: { col: '#5a5a52' }, space: 80 },
        { kind: 'hill', dist: [90, 200], count: 5, k: 3, opt: { col: '#4a8a34' }, space: 40 }
      ],
      dress: ['grass', 'grass', 'palm', 'rock', 'crates', 'barrel', 'bush'], dressOpt: { col: '#8ab84a' }, density: 1.1, birds: 5,
      sky: { top: '#2f6ad0', horizon: '#d8eef8', sun: [0.4, 0.6, -0.5], clouds: 0.6, tint: '#fff4e0' },
      fog: { color: '#d8eef8', start: 100, end: 700, max: 0.3 }
    },
    nightmarket: {
      ground: '#3a3a44', patches: ['#2e2e38', '#46464e'], night: true,
      layers: [
        { kind: 'stall', dist: [5, 14], count: 6, wings: true, k: 1.1, opt: { cols: ['#c4281c', '#f2c230'] } },
        { kind: 'tower', dist: [20, 50], count: 8, k: 0.9, opt: { lit: 0.75, litCol: '#ff7ad8', h: 34 }, space: 14 },
        { kind: 'pagoda', dist: [50, 90], count: 1, k: 1.4 },
        { kind: 'tower', dist: [80, 200], count: 14, k: 1.4, opt: { lit: 0.7, litCol: '#7ad8ff' }, grow: true, space: 16 }
      ],
      dress: ['stall', 'lantern', 'crates', 'barrel', 'lantern'], dressOpt: { col: '#ff3a2a' }, density: 1.1,
      weather: 'sparkle', stars: 30,
      sky: { top: '#060a24', horizon: '#5a2a5a', sun: [-0.3, 0.6, 0.5], clouds: 0.2, tint: '#a0a8ff' },
      fog: { color: '#3a1a3a', start: 50, end: 380, max: 0.45 }
    },
    highland: {
      ground: '#6a8a5a', patches: ['#7a6a8a', '#5a7a4e'],
      layers: [
        { kind: 'rock', dist: [6, 16], count: 6, wings: true, k: 1.6, opt: { col: '#8a8a88' } },
        { kind: 'townhouse', dist: [26, 50], count: 4, k: 0.9, opt: { floors: 1, wall: '#f4f2ea', roofCol: '#3a3a40' }, space: 9 },
        { kind: 'hill', dist: [50, 120], count: 7, k: 2.4, opt: { col: '#6a5a7a' }, space: 30 },
        { kind: 'mountain', dist: [160, 360], count: 6, k: 4.2, opt: { col: '#6a7480' }, grow: true, space: 60 }
      ],
      dress: ['rock', 'bush', 'flowers', 'grass', 'bush'], dressOpt: { col: '#7a5a8a', cols: ['#a87ac8', '#c89ae8', '#ffffff'] }, density: 1,
      weather: 'rain', sig: function (K, B, S, at) { K.rainbow(B, at.centre[0] - 60, at.y, at.centre[2] - 220, 0.3, 4); },
      sky: { top: '#56708e', horizon: '#e2dacb', sun: [-0.6, 0.4, 0.5], clouds: 1, tint: '#fff0dc' },
      fog: { color: '#c8ccd0', start: 50, end: 420, max: 0.55 }
    }
  };
})(window);
