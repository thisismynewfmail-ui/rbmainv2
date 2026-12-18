/* Blackout Relay's places: twenty-four maps as different as a valley at
   dusk, a city in a blackout, a back garden seen from the size of a toy and
   a motherboard -- each map's set built out to its horizon. */
(function (global) {
  'use strict';
  var SR = global.SetRecipes = global.SetRecipes || {};
  var SOLDIER = ['crates', 'barrel', 'barricade', 'rock', 'bush', 'cone'];

  var ironvale = {
    ground: '#3a6a44', patches: ['#2e5e38', '#4a7a50'], night: true,
    layers: [
      { kind: 'pine', dist: [6, 16], count: 6, wings: true, k: 1.2, opt: { cols: ['#1f3d2a', '#24462f'] } },
      { kind: 'streetlamp', dist: [8, 30], count: 4, k: 1, opt: { lit: true } },
      { kind: 'factory', dist: [40, 80], count: 1, k: 1.1, opt: { wall: '#8b9198', lit: 0.6 } },
      { kind: 'pine', dist: [30, 100], count: 18, k: 1.6, opt: { cols: ['#1f3d2a', '#24462f'] }, space: 7 },
      { kind: 'hill', dist: [140, 320], count: 6, k: 3.2, opt: { col: '#24403a' }, grow: true, space: 40 }
    ],
    dress: SOLDIER, density: 1, birds: 4,
    sky: { top: '#1d3463', horizon: '#e0875a', sun: [0.78, 0.17, -0.5], clouds: 0.5, tint: '#ffbf8a' },
    fog: { color: '#8a6a6a', start: 60, end: 520, max: 0.42 }
  };

  SR.blackout_relay = {
    card: ironvale,
    ironvale: ironvale,
    substation: {
      ground: '#3a3e46', patches: ['#30343c', '#46464e'], night: true,
      layers: [
        { kind: 'tower', dist: [6, 16], count: 4, wings: true, opt: { h: 34, lit: 0.08 } },
        { kind: 'tower', dist: [20, 60], count: 10, k: 1.1, opt: { lit: 0.06 }, space: 14 },
        { kind: 'powerPole', dist: [10, 30], count: 4, k: 1.1 },
        { kind: 'tower', dist: [80, 220], count: 16, k: 1.6, opt: { lit: 0.04 }, grow: true, space: 18 }],
      dress: ['car', 'barricade', 'cone', 'crates', 'streetlamp'], density: 0.9, weather: 'rain',
      sky: { top: '#070a14', horizon: '#2a3446', sun: [0.3, 0.55, -0.6], clouds: 0.8, tint: '#8aa0c8' },
      fog: { color: '#1e2634', start: 40, end: 360, max: 0.55 }
    },
    thimble: {
      // the back garden, seen from the size of a toy: grass blades taller
      // than you, flowers like trees, the fence and the house far off
      ground: '#4a8a3a', patches: ['#3e7e30', '#5a9a48'],
      layers: [
        { kind: 'grass', dist: [4, 12], count: 8, wings: true, k: 5, opt: { col: '#4a9a3a' } },
        { kind: 'flowers', dist: [14, 40], count: 8, k: 5, opt: { cols: ['#ff5a8a', '#ffd23a', '#ffffff', '#b48cff'] }, space: 8 },
        { kind: 'grass', dist: [14, 50], count: 14, k: 6, opt: { col: '#3e8a34' }, space: 6 },
        { kind: 'townhouse', dist: [200, 300], count: 1, k: 9, opt: { floors: 2, wall: '#d8c8a8', w: 14 } },
        { kind: 'oak', dist: [150, 320], count: 4, k: 7, space: 60 }],
      dress: ['grass', 'flowers', 'rock', 'grass'], dressK: 2.2, density: 1.1, birds: 2,
      sig: function (K, B, S, at) {
        var c = at.centre;
        K.fence(B, c[0], at.y, c[2] - 170, 0, 600, { h: 40, gap: 9, col: '#efe6d6', k: 1 });
      },
      sky: { top: '#5a8ad8', horizon: '#ffd08a', sun: [0.55, 0.25, -0.5], clouds: 0.45, tint: '#ffe0a8' },
      fog: { color: '#f0d8a8', start: 80, end: 520, max: 0.32 }
    },
    orrery: {
      ground: '#5a4a3a', patches: ['#4e3e30', '#6a5a46'], night: true,
      layers: [
        { kind: 'columns', dist: [8, 20], count: 2, wings: true, opt: { n: 2, gap: 8, h: 16, col: '#c9a227' } },
        { kind: 'clockTower', dist: [40, 70], count: 1, k: 1.4, opt: { wall: '#b8a070' } },
        { kind: 'oak', dist: [24, 80], count: 10, k: 1.4, opt: { col: '#3a5a3a' }, space: 9 },
        { kind: 'hill', dist: [140, 300], count: 5, k: 3, opt: { col: '#2e2a3e' }, space: 40 }],
      dress: ['bush', 'flowers', 'bench', 'streetlamp', 'rock'], dressOpt: { lit: true }, density: 0.9, stars: 60,
      sig: function (K, B, S, at) {
        var c = at.centre;
        [[-40, 50, -90, 9, '#c86a3a'], [30, 64, -110, 6, '#5a8ad8'], [80, 44, -80, 4, '#d8c060']].forEach(function (p) {
          B.parts.push({ t: 'sph', p: [c[0] + p[0], p[1], c[2] + p[2]], s: [p[3], p[3], p[3]], c: p[4], m: 'metal', set: 1 });
          B.parts.push({ t: 'torus', p: [c[0] + p[0], p[1], c[2] + p[2]], s: [p[3] * 2.4, 0.4, p[3] * 2.4], c: '#c9a227', m: 'metal', r: [0.3, 0, 0.2], set: 1 });
        });
      },
      sky: { top: '#2a2458', horizon: '#e08a7a', sun: [-0.4, 0.12, 0.6], clouds: 0.35, tint: '#ffc8a8' },
      fog: { color: '#6a4a6a', start: 60, end: 460, max: 0.45 }
    },
    saltglass: {
      ground: '#e8e4dc', patches: ['#d8d4cc', '#f4f2ec'], studs: false, night: true,
      layers: [
        { kind: 'mesa', dist: [40, 90], count: 4, k: 1.6, col: '#8a7a8a', space: 26 },
        { kind: 'mesa', dist: [140, 300], count: 6, k: 3, col: '#5a4a6a', grow: true, space: 40 }],
      dress: ['rock', 'crystals', 'barrel', 'crates'], dressOpt: { col: '#bfe8ff' }, density: 0.6, stars: 70,
      sig: function (K, B, S, at) {
        // lightning forking down onto the flats
        var c = at.centre, r = at.r;
        [[-60, -140], [50, -180]].forEach(function (l) {
          var x = c[0] + l[0], z = c[2] + l[1], y = 120;
          for (var i = 0; i < 9; i++) {
            var nx = x + (r() - 0.5) * 14, ny = y - 13;
            var d = [nx - x, ny - y, 0], L = Math.hypot(d[0], d[1]);
            B.parts.push({ t: 'box', p: [(x + nx) / 2, (y + ny) / 2, z], s: [0.7, L, 0.7], c: '#e8f0ff', m: 'neon', glow: 2,
                           r: [0, 0, Math.atan2(-(nx - x), -(ny - y))], noShadow: 1, set: 1 });
            x = nx; y = ny;
          }
        });
      },
      sky: { top: '#120e24', horizon: '#4a3a5a', sun: [0.2, 0.4, 0.7], clouds: 0.9, tint: '#b8a8e8' },
      fog: { color: '#3a3050', start: 60, end: 420, max: 0.45 }
    },
    drawdown: {
      ground: '#9a8a6a', patches: ['#8a7a5a', '#aa9a7a'],
      layers: [
        { kind: 'townhouse', dist: [6, 16], count: 5, wings: true, opt: { floors: 2, wall: '#a89a84', roofCol: '#6a6258' } },
        { kind: 'church', dist: [30, 60], count: 1, k: 1.3, opt: { wall: '#b8ac98' } },
        { kind: 'townhouse', dist: [20, 50], count: 6, k: 1, opt: { floors: 2, wall: '#9a8e7a' }, space: 8 },
        { kind: 'cliff', dist: [110, 180], count: 6, k: 1.5, opt: { col: '#8a7a64', h: 18 }, space: 26 },
        { kind: 'hill', dist: [200, 400], count: 5, k: 3.4, opt: { col: '#6a7a5a' }, space: 50 }],
      dress: ['rock', 'deadTree', 'crates', 'barrel', 'rowboat'], density: 0.9, weather: 'dust',
      sky: { top: '#7e868e', horizon: '#cfc8b8', sun: [0.3, 0.6, 0.5], clouds: 0.95, tint: '#e8e0d0' },
      fog: { color: '#c8c0b0', start: 60, end: 460, max: 0.45 }
    },
    lantern: {
      ground: '#3a5a34', patches: ['#2e4e2c', '#4a6a40'], water: { col: '#2a4a5a', y: -0.8 }, night: true,
      layers: [
        { kind: 'bush', dist: [6, 18], count: 8, wings: true, k: 1.4, opt: { col: '#2a5a2a' } },
        { kind: 'pagoda', dist: [30, 60], count: 2, k: 1.1, space: 30 },
        { kind: 'hill', dist: [40, 120], count: 6, k: 2, opt: { col: '#2a4a2a' }, space: 26 },
        { kind: 'mountain', dist: [200, 400], count: 5, k: 4, opt: { col: '#1e2a3a' }, space: 60 }],
      dress: ['lantern', 'lantern', 'bush', 'reeds', 'flowers'], dressOpt: { col: '#ff5a2a' }, density: 1.1,
      weather: 'fireflies', sig: function (K, B, S, at) {
        var c = at.centre, r = at.r;
        for (var i = 0; i < 40; i++) {
          var a = r() * Math.PI * 2, d = 20 + r() * 100;
          K.lantern(B, c[0] + Math.sin(a) * d, 18 + r() * 40, c[2] - 30 + Math.cos(a) * d * 0.6, 1.2, r() < 0.5 ? '#ff6a2a' : '#ffb347');
        }
      },
      sky: { top: '#08112a', horizon: '#3a2a4a', sun: [0.2, 0.45, 0.8], clouds: 0.25, tint: '#ffd8a8' },
      fog: { color: '#2a1e2e', start: 40, end: 380, max: 0.45 }
    },
    meteora: {
      ground: '#7a8a5a', patches: ['#6a7a4e', '#8a9a68'],
      layers: [
        { kind: 'oak', dist: [6, 16], count: 5, wings: true, k: 1.1 },
        { kind: 'seaStack', dist: [30, 80], count: 5, k: 2.6, opt: { col: '#a89a88' }, space: 24 },
        { kind: 'seaStack', dist: [100, 220], count: 6, k: 3.6, opt: { col: '#988a78' }, grow: true, space: 36 }],
      dress: ['oak', 'bush', 'rock', 'flowers', 'crates'], density: 1, clouds: 10, cloudY: 10, cloudK: 4, cloudCol: '#f4f2ee',
      sky: { top: '#7aa8d8', horizon: '#f2e2c8', sun: [0.55, 0.18, -0.6], clouds: 0.5, tint: '#fff0d8' },
      fog: { color: '#f0e8dc', start: 40, end: 380, max: 0.55 }
    },
    circuit: {
      // a motherboard, from the size of a transistor
      ground: '#1e5a3a', patches: ['#1a4e32', '#24663e'], studs: false, night: true,
      layers: [
        { kind: 'tower', dist: [10, 30], count: 4, wings: true, k: 0.6, opt: { h: 10, wall: '#2a2a30', lit: 0.3, litCol: '#19f0d8' } },
        { kind: 'tank', dist: [24, 60], count: 6, k: 0.8, opt: { col: '#2a3a8a' }, space: 10 },
        { kind: 'tower', dist: [60, 160], count: 10, k: 1.2, opt: { h: 14, wall: '#1a1a20', lit: 0.25, litCol: '#ffd23a' }, space: 20 }],
      dress: ['tank', 'crates', 'barrel', 'crates'], dressOpt: { col: '#d8a040' }, density: 0.8,
      sig: function (K, B, S, at) {
        var c = at.centre, r = at.r;
        for (var i = 0; i < 16; i++) {
          var x = c[0] - 120 + r() * 240, z = c[2] - 160 + r() * 140, len = 30 + r() * 90;
          B.parts.push({ t: 'box', p: [x, at.y + 0.08, z], s: i % 2 ? [len, 0.12, 0.8] : [0.8, 0.12, len], c: '#d8a040', m: 'metal', set: 1 });
        }
      },
      sky: { top: '#05060c', horizon: '#1a2a4a', sun: [0.3, 0.7, 0.4], clouds: 0.1, tint: '#9ab8e8' },
      fog: { color: '#0e1a2a', start: 40, end: 300, max: 0.5 }
    },
    snowglobe: {
      ground: '#eef3f8', patches: ['#dfe8f2', '#f8fbff'], studs: false,
      layers: [
        { kind: 'snowpine', dist: [6, 16], count: 6, wings: true, k: 1.1 },
        { kind: 'townhouse', dist: [18, 40], count: 8, k: 0.9, opt: { floors: 2, roofCol: '#7a3a2a', lit: 0.6 }, space: 8 },
        { kind: 'clockTower', dist: [30, 60], count: 1, k: 1.1 },
        { kind: 'snowpine', dist: [40, 100], count: 14, k: 1.5, space: 7 }],
      dress: ['snowpine', 'snowman', 'drift', 'streetlamp', 'bench'], dressOpt: { lit: true }, density: 1, weather: 'snow',
      sig: function (K, B, S, at) {
        // the globe's glass rim on the mantelpiece, far round the village
        var c = at.centre;
        B.parts.push({ t: 'torus', p: [c[0], at.y - 0.4, c[2]], s: [260, 3, 260], c: '#dff0ff', m: 'glass', a: 0.5, noShadow: 1, set: 1 });
        B.parts.push({ t: 'cyl', p: [c[0], at.y - 6, c[2]], s: [270, 10, 270], c: '#5a3a22', set: 1 });
      },
      sky: { top: '#3a3048', horizon: '#c89a7a', sun: [0.3, 0.6, 0.5], clouds: 0.2, tint: '#ffe8d0' },
      fog: { color: '#d8c8c0', start: 60, end: 380, max: 0.4 }
    },
    bigear: {
      ground: '#9a7a5a', patches: ['#8a6a4e', '#aa8a68'], night: true,
      layers: [
        { kind: 'antenna', dist: [14, 28], count: 2, k: 1.2 },
        { kind: 'antenna', dist: [26, 70], count: 8, k: 1.8, space: 14 },
        { kind: 'mesa', dist: [140, 320], count: 6, k: 3, col: '#4a3a4a', grow: true, space: 40 }],
      dress: ['rock', 'cactus', 'crates', 'barrel', 'truck'], density: 0.8, stars: 110,
      sky: { top: '#04050c', horizon: '#26244a', sun: [-0.35, 0.55, 0.3], clouds: 0.08, tint: '#a8b8ff' },
      fog: { color: '#1e1e3a', start: 60, end: 420, max: 0.45 }
    },
    polder: {
      ground: '#5a9a3a', patches: ['#e84a5a', '#f2c230', '#4a8a30'], water: { col: '#3a7ab8', y: -0.8 },
      layers: [
        { kind: 'windmill', dist: [10, 24], count: 2, wings: true, k: 1.4 },
        { kind: 'windmill', dist: [30, 80], count: 4, k: 1.8, space: 20 },
        { kind: 'townhouse', dist: [24, 50], count: 5, k: 0.9, opt: { floors: 2, wall: '#a84a3a' }, space: 8 },
        { kind: 'oak', dist: [60, 160], count: 10, k: 1.8, space: 14 }],
      dress: ['flowers', 'flowers', 'bush', 'fence', 'barrel'], dressOpt: { cols: ['#e84a5a', '#f2c230', '#ff8ac8', '#ffffff'] }, density: 1.2,
      birds: 5, sky: { top: '#4a8ae8', horizon: '#e8f2fa', sun: [0.45, 0.75, 0.35], clouds: 0.75, tint: '#fff8e8' },
      fog: { color: '#e0ecf4', start: 90, end: 640, max: 0.3 }
    },
    leviathan: {
      ground: '#c89a6a', patches: ['#b88a5a', '#d8aa7a'],
      layers: [
        { kind: 'boulders', dist: [8, 20], count: 4, wings: true, k: 1.6, opt: { col: '#c8865a' } },
        { kind: 'cliff', dist: [90, 160], count: 6, k: 1.4, opt: { col: '#b8764a', h: 22 }, space: 28 },
        { kind: 'mesa', dist: [160, 320], count: 5, k: 3, col: '#a86a44', space: 40 }],
      dress: ['rock', 'boulders', 'crates', 'barrel', 'truck'], density: 0.9, weather: 'dust',
      sky: { top: '#3a2a5a', horizon: '#ff9a5a', sun: [0.55, 0.16, -0.35], clouds: 0.55, tint: '#ffc8a0' },
      fog: { color: '#e09a6a', start: 60, end: 460, max: 0.42 }
    },
    stacks: {
      ground: '#6a4a32', patches: ['#5a3e2a', '#7a5a3e'], studs: false, night: true,
      layers: [
        { kind: 'bookshelf', dist: [6, 16], count: 6, wings: true, k: 2.2 },
        { kind: 'bookshelf', dist: [18, 50], count: 12, k: 2.6, space: 9 },
        { kind: 'columns', dist: [40, 80], count: 3, k: 1.4, opt: { n: 3, gap: 14, h: 40, col: '#d8c8a0' }, space: 30 },
        { kind: 'bookshelf', dist: [60, 140], count: 14, k: 3.4, space: 14 }],
      dress: ['bookshelf', 'floorLamp', 'armchair', 'plant', 'crates'], density: 0.8,
      sky: { top: '#2a1e14', horizon: '#6a4a2a', sun: [0.3, 0.85, 0.2], clouds: 0, tint: '#ffe0b0' },
      fog: { color: '#3a2a1e', start: 40, end: 260, max: 0.5 }
    },
    steamworks: {
      ground: '#4a4440', patches: ['#3e3834', '#5a5450'], water: { col: '#5a8a9a', y: -1 }, night: true,
      layers: [
        { kind: 'pipes', dist: [8, 20], count: 2, wings: true },
        { kind: 'factory', dist: [24, 50], count: 2, k: 1.1, opt: { wall: '#6a6a72', lit: 0.5 } },
        { kind: 'cliff', dist: [60, 140], count: 8, k: 2.4, opt: { col: '#3a3230', h: 50 }, space: 30 }],
      dress: ['pipes', 'crates', 'barrel', 'rock', 'tank'], density: 0.8, weather: 'embers',
      sky: { top: '#2a2a4a', horizon: '#e87a5a', sun: [-0.5, 0.12, 0.4], clouds: 0.45, tint: '#ffb890' },
      fog: { color: '#8a6a6a', start: 40, end: 360, max: 0.55 }
    },
    saddleback: {
      ground: '#e8eef4', patches: ['#d8e0ea', '#f4f8fc'], studs: false, night: true,
      layers: [
        { kind: 'rock', dist: [6, 16], count: 5, wings: true, k: 2, opt: { col: '#6a7080' } },
        { kind: 'dome', dist: [40, 80], count: 2, k: 1.6, opt: { lit: true }, onFloor: true, space: 40 },
        { kind: 'mountain', dist: [80, 200], count: 6, k: 3.6, opt: { col: '#5a6474', snow: true }, grow: true, space: 50 }],
      dress: ['rock', 'drift', 'crates', 'snowpine'], density: 0.7, weather: 'snow', stars: 90, starCol: '#cfe8ff',
      sig: function (K, B, S, at) {
        // the aurora: ribbons of green light over the summits
        var c = at.centre;
        for (var i = 0; i < 26; i++) {
          B.parts.push({ t: 'box', p: [c[0] - 160 + i * 13, 140 + Math.sin(i * 0.6) * 18, c[2] - 300], s: [13, 50, 1],
                         c: i % 3 ? '#3dffb0' : '#7ad8ff', m: 'neon', a: 0.22, noShadow: 1, set: 1, r: [0, 0, Math.sin(i * 0.4) * 0.2] });
        }
      },
      sky: { top: '#04060f', horizon: '#1a2a48', sun: [0.2, 0.6, -0.5], clouds: 0.1, tint: '#a8c8ff' },
      fog: { color: '#1a2a40', start: 60, end: 420, max: 0.45 }
    },
    stepwells: {
      ground: '#d8a868', patches: ['#c89858', '#e8b878'],
      layers: [
        { kind: 'blueHouse', dist: [6, 16], count: 6, wings: true, k: 1.1 },
        { kind: 'blueHouse', dist: [18, 60], count: 18, k: 1.2, space: 6 },
        { kind: 'tower', dist: [40, 80], count: 1, k: 1, opt: { h: 30, wall: '#e87a9a', lit: 0 } },
        { kind: 'blueHouse', dist: [70, 180], count: 20, k: 1.8, grow: true, space: 10 }],
      dress: ['crates', 'barrel', 'stall', 'bush'], density: 0.9,
      sig: function (K, B, S, at) {
        var c = at.centre, r = at.r;
        // the sky so full of kites you could walk on them
        for (var i = 0; i < 60; i++) {
          var x = c[0] - 140 + r() * 280, y = 30 + r() * 70, z = c[2] - 40 - r() * 200;
          B.parts.push({ t: 'box', p: [x, y, z], s: [2.6, 2.6, 0.12], c: K.pick(r, ['#ff3a6a', '#ffd23a', '#3ab0ff', '#7dff9a', '#ff8c1a', '#b26bff']),
                         r: [0.4, r() * 6, 0.785], noShadow: 1, set: 1 });
        }
      },
      sky: { top: '#5d8fe0', horizon: '#ffcf96', sun: [-0.6, 0.4, 0.5], clouds: 0.2, tint: '#ffe2b8' },
      fog: { color: '#f0d0a8', start: 80, end: 560, max: 0.35 }
    },
    shellback: {
      ground: '#7a9a5a', patches: ['#6a8a4e', '#8aaa68'], water: { col: '#2a7ac8', y: -6 },
      layers: [
        { kind: 'townhouse', dist: [6, 16], count: 5, wings: true, opt: { floors: 2, wall: '#f4e8d8' } },
        { kind: 'townhouse', dist: [18, 50], count: 10, k: 1, opt: { floors: 2 }, space: 8 },
        { kind: 'lighthouse', dist: [40, 80], count: 1, k: 1.2 },
        { kind: 'rowboat', dist: [80, 200], count: 5, k: 1.6, y: -6 }],
      dress: ['crates', 'barrel', 'flowers', 'bench', 'bush'], density: 1, birds: 7,
      sig: function (K, B, S, at) {
        // the turtle's head, rising out of the ocean past the rim
        var c = at.centre;
        B.parts.push({ t: 'sph', p: [c[0] + 40, 10, c[2] - 180], s: [60, 46, 70], c: '#6a8a5a', set: 1 });
        B.parts.push({ t: 'sph', p: [c[0] + 30, 26, c[2] - 150], s: [4, 4, 2], c: '#1a1a1a', set: 1 });
      },
      sky: { top: '#3a9ae8', horizon: '#dcf4ff', sun: [0.35, 0.72, 0.45], clouds: 0.5, tint: '#ffffff' },
      fog: { color: '#d8eef8', start: 90, end: 640, max: 0.3 }
    },
    corniche: {
      ground: '#6a6a72', patches: ['#5e5e66', '#7a7a82'], water: { col: '#2a7ad8', y: -10 },
      layers: [
        { kind: 'townhouse', dist: [6, 16], count: 5, wings: true, opt: { floors: 3, wall: '#f2c8a0' } },
        { kind: 'townhouse', dist: [18, 50], count: 10, k: 1, opt: { floors: 3 }, space: 8 },
        { kind: 'car', dist: [10, 30], count: 4, k: 1.1, space: 6 },
        { kind: 'cliff', dist: [60, 140], count: 5, k: 2, opt: { col: '#a8987a', h: 40 }, space: 26 }],
      dress: ['car', 'streetlamp', 'flowers', 'bench', 'barricade'], density: 1,
      sig: function (K, B, S, at) {
        var c = at.centre;
        K.bunting(B.parts, [c[0] - 30, 10, c[2] - 26], [c[0] + 30, 10, c[2] - 26], 2, ['#c4281c', '#f4f4f4', '#2f6aa8']);
      },
      sky: { top: '#2f86e0', horizon: '#c8ecff', sun: [0.3, 0.8, 0.5], clouds: 0.25, tint: '#ffffff' },
      fog: { color: '#d0e8f8', start: 90, end: 640, max: 0.3 }
    },
    lavande: {
      ground: '#7a5aa8', patches: ['#6a4a98', '#8a6ab8', '#d8b040'],
      layers: [
        { kind: 'flowers', dist: [4, 12], count: 8, wings: true, k: 1.6, opt: { cols: ['#8a5ac8', '#a87ad8', '#6a4aa8'] } },
        { kind: 'townhouse', dist: [24, 50], count: 4, k: 1, opt: { floors: 2, wall: '#e8d8b0', roofCol: '#c8603a' }, space: 9 },
        { kind: 'oak', dist: [30, 80], count: 8, k: 1.4, opt: { col: '#5a7a3a' }, space: 10 },
        { kind: 'hill', dist: [100, 240], count: 6, k: 3, opt: { col: '#6a4a8a' }, space: 40 }],
      dress: ['flowers', 'flowers', 'bush', 'hay'], dressOpt: { cols: ['#8a5ac8', '#a87ad8', '#f2c230'] }, density: 1.3, birds: 4,
      sky: { top: '#5c58b4', horizon: '#ffc496', sun: [-0.5, 0.6, 0.45], clouds: 0.3, tint: '#fff0e4' },
      fog: { color: '#e8c8b0', start: 80, end: 560, max: 0.35 }
    },
    claylegion: {
      ground: '#b8865a', patches: ['#a8764a', '#c8966a'], studs: false,
      layers: [
        { kind: 'columns', dist: [8, 20], count: 2, wings: true, opt: { n: 2, gap: 9, h: 24, col: '#8a8f96' } },
        { kind: 'cliff', dist: [70, 120], count: 6, k: 1.2, opt: { col: '#a8764a', h: 16 }, space: 24 }],
      dress: ['crates', 'barrel', 'rock', 'floorLamp'], density: 0.8, weather: 'dust',
      sky: { top: '#3a4a78', horizon: '#f2b48a', sun: [-0.6, 0.45, 0.35], clouds: 0.3, tint: '#fff0e0' },
      fog: { color: '#d8a880', start: 50, end: 360, max: 0.45 }
    },
    tomorrow: {
      ground: '#4a4a5a', patches: ['#3e3e4e', '#565666'], water: { col: '#1a2a5a', y: -0.8 }, night: true,
      layers: [
        { kind: 'tower', dist: [6, 16], count: 3, wings: true, opt: { h: 22, wall: '#e8ecf0', lit: 0.6, litCol: '#ff7ad8' } },
        { kind: 'dome', dist: [30, 70], count: 2, k: 1.8, opt: { lit: true }, space: 30 },
        { kind: 'tower', dist: [60, 180], count: 10, k: 1.4, opt: { lit: 0.6, litCol: '#7ad8ff' }, space: 18 }],
      dress: ['streetlamp', 'bench', 'flowers', 'stall'], dressOpt: { lit: true }, density: 1, stars: 60,
      sig: function (K, B, S, at) {
        var c = at.centre, r = at.r;
        // searchlights, and fireworks over the lagoon
        [[-50, '#7ad8ff'], [40, '#ff7ad8']].forEach(function (s) {
          B.parts.push({ t: 'cyl', p: [c[0] + s[0], 60, c[2] - 150], s: [6, 130, 6], c: s[1], m: 'neon', a: 0.12, r: [0.3, 0, s[0] > 0 ? 0.3 : -0.3], noShadow: 1, set: 1 });
        });
        for (var i = 0; i < 30; i++) {
          var a = i / 30 * Math.PI * 2;
          B.parts.push({ t: 'sph', p: [c[0] + 10 + Math.cos(a) * 10, 80 + Math.sin(a) * 10, c[2] - 160], s: [1, 1, 1], c: '#ffd23a', m: 'neon', glow: 1.6, noShadow: 1, set: 1 });
        }
      },
      sky: { top: '#060a22', horizon: '#3a3a78', sun: [0.25, 0.7, 0.4], clouds: 0.1, tint: '#c8d4ff' },
      fog: { color: '#1e1e4a', start: 50, end: 400, max: 0.45 }
    },
    canopy: {
      ground: '#3a5a2a', patches: ['#2e4e24', '#4a6a34'],
      layers: [
        { kind: 'palm', dist: [16, 40], count: 10, k: 1.3, space: 6 },
        { kind: 'oak', dist: [30, 90], count: 16, k: 2.2, opt: { col: '#2e7a30' }, space: 10 },
        { kind: 'oak', dist: [100, 240], count: 16, k: 3.2, opt: { col: '#245a2a' }, grow: true, space: 18 }],
      dress: ['bush', 'flowers', 'mushroom', 'rock', 'reeds'], dressOpt: { cols: ['#ff5a8a', '#ffd23a', '#ff8c1a'] }, density: 1.3,
      birds: 6, birdCol: '#c4281c',
      sky: { top: '#56709e', horizon: '#f4c48a', sun: [0.62, 0.32, -0.35], clouds: 0.4, tint: '#fff0d8' },
      fog: { color: '#d8e8c8', start: 40, end: 360, max: 0.5 }
    },
    breakers: {
      ground: '#c8a878', patches: ['#b89868', '#d8b888'], water: { col: '#4a7a9a', y: -1 },
      layers: [
        { kind: 'galleon', dist: [50, 90], count: 2, k: 1.6, opt: { hull: '#5a4a44', sail: '#8a7a6a' }, space: 30 },
        { kind: 'crane', dist: [20, 50], count: 2, k: 1.1, space: 20 },
        { kind: 'galleon', dist: [70, 160], count: 3, k: 2.2, opt: { hull: '#4a4a52', sail: '#6a6a70' }, space: 40 }],
      dress: ['crates', 'barrel', 'containers', 'rock', 'truck'], density: 0.9, weather: 'dust',
      sky: { top: '#5a4a7a', horizon: '#ff9a62', sun: [-0.25, 0.14, -0.96], clouds: 0.5, tint: '#ffdcc0' },
      fog: { color: '#e8a888', start: 50, end: 420, max: 0.5 }
    }
  };
})(window);
