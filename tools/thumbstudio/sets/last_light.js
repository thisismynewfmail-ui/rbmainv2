/* Last Light's places: the county the night the dead walked, each map's own
   set built out into the town, the hills, the harbour or the forest round
   it -- abandoned cars, fires burning, the lights still on in windows,
   fog coming in -- at dusk or in the dark. */
(function (global) {
  'use strict';
  var SR = global.SetRecipes = global.SetRecipes || {};
  var DUSK = { top: '#2c2748', horizon: '#d9805a', sun: [0.62, 0.22, -0.55], clouds: 0.5, tint: '#ffb27a' };
  var NIGHT = { top: '#0a111d', horizon: '#3c4c5a', sun: [0.45, 0.45, -0.62], clouds: 0.5, tint: '#b8c8d8' };
  var WRECK = ['car', 'barricade', 'crates', 'barrel', 'cone', 'campfire', 'rock', 'bush'];
  function town(o) {
    return Object.assign({
      ground: '#4a4e48', patches: ['#3e423e', '#565a52'], night: true,
      layers: [
        { kind: 'townhouse', dist: [6, 16], count: 6, wings: true, opt: { floors: 2, lit: 0.5 } },
        { kind: 'townhouse', dist: [18, 40], count: 9, k: 1.05, opt: { floors: 2, lit: 0.45 }, space: 8 },
        { kind: 'church', dist: [40, 70], count: 1, k: 1.2 },
        { kind: 'conifer', dist: [40, 90], count: 10, k: 1.3, opt: { col: '#2a4430' }, space: 9 },
        { kind: 'hill', dist: [140, 300], count: 6, k: 3, opt: { col: '#2a3a2e' }, grow: true, space: 40 }
      ],
      dress: WRECK, density: 1, weather: 'ash', birds: 5, birdCol: '#1a1a1e',
      sky: DUSK, fog: { color: '#7a5a5a', start: 50, end: 440, max: 0.5 }
    }, o || {});
  }

  SR.last_light = {
    card: town({ density: 1.1, layers: [
      { kind: 'townhouse', dist: [6, 16], count: 6, wings: true, opt: { floors: 2, lit: 0.5 } },
      { kind: 'townhouse', dist: [16, 36], count: 10, k: 1.05, opt: { floors: 2, lit: 0.5 }, space: 8 },
      { kind: 'church', dist: [36, 60], count: 1, k: 1.25 },
      { kind: 'waterTower', dist: [44, 70], count: 1, k: 1.3 },
      { kind: 'conifer', dist: [40, 100], count: 12, k: 1.3, opt: { col: '#2a4430' }, space: 9 },
      { kind: 'hill', dist: [140, 300], count: 6, k: 3, opt: { col: '#2a3428' }, grow: true, space: 40 }] }),
    town: town(),
    hospital: town({
      layers: [
        { kind: 'tower', dist: [6, 16], count: 4, wings: true, opt: { h: 30, lit: 0.45, wall: '#d8dde2' } },
        { kind: 'tower', dist: [20, 50], count: 6, k: 1, opt: { h: 36, lit: 0.4 }, space: 14 },
        { kind: 'truck', dist: [10, 30], count: 3, k: 1.1, opt: { col: '#4a5a3a' } },
        { kind: 'tower', dist: [80, 200], count: 12, k: 1.4, opt: { lit: 0.35 }, grow: true, space: 18 }],
      dress: ['car', 'barricade', 'cone', 'crates', 'truck', 'barrel'],
      sky: { top: '#0f1a2c', horizon: '#4a6478', sun: [-0.35, 0.55, 0.6], clouds: 0.45, tint: '#c8d8ff' },
      fog: { color: '#3a4a5a', start: 40, end: 380, max: 0.55 } }),
    docks: {
      ground: '#4a4e56', patches: ['#3e424a', '#565a62'], water: { col: '#1a3a4a', y: -1.5 }, night: true,
      layers: [
        { kind: 'containers', dist: [6, 16], count: 4, wings: true, k: 1 },
        { kind: 'crane', dist: [24, 50], count: 3, k: 1.2, space: 14 },
        { kind: 'factory', dist: [30, 60], count: 2, k: 1.1, opt: { wall: '#5a5e66', lit: 0.3 } },
        { kind: 'lighthouse', dist: [80, 140], count: 1, k: 1.5, opt: { lit: true } },
        { kind: 'galleon', dist: [60, 120], count: 1, k: 1.3, y: -1.5, opt: { hull: '#2a2e36', sail: '#4a4e56', lit: true } }],
      dress: ['crates', 'barrel', 'containers', 'barricade', 'cone'], density: 0.9, weather: 'ash',
      sky: NIGHT, fog: { color: '#3a4a5a', start: 30, end: 300, max: 0.62 }
    },
    camp: {
      ground: '#3a5a30', patches: ['#2e4e28', '#4a6a3a'], water: { col: '#2a4a6a', y: -0.9 }, night: true,
      layers: [
        { kind: 'pine', dist: [6, 16], count: 6, wings: true, k: 1.2 },
        { kind: 'townhouse', dist: [16, 34], count: 4, k: 0.8, opt: { floors: 1, wall: '#8a5a3a', roofCol: '#3a3a2a', lit: 0.6 }, space: 9 },
        { kind: 'pine', dist: [30, 90], count: 18, k: 1.6, space: 6 },
        { kind: 'conifer', dist: [100, 240], count: 18, k: 2.2, opt: { col: '#1e3a26' }, space: 12 },
        { kind: 'hill', dist: [200, 400], count: 5, k: 3.2, opt: { col: '#24382a' }, space: 50 }],
      dress: ['campfire', 'pine', 'rock', 'bush', 'crates', 'barrel'], density: 1, weather: 'fireflies',
      sky: { top: '#35366a', horizon: '#f0a060', sun: [-0.55, 0.16, 0.62], clouds: 0.38, tint: '#ffc080' },
      fog: { color: '#6a5a6a', start: 50, end: 420, max: 0.45 }
    },
    drivein: town({
      layers: [
        { kind: 'car', dist: [6, 14], count: 4, wings: true, k: 1.1 },
        { kind: 'billboard', dist: [30, 60], count: 1, k: 2.4, opt: { text: 'THE END', bg: '#1a1a1e', fg: '#ff5a3a' } },
        { kind: 'car', dist: [14, 40], count: 10, k: 1, space: 6 },
        { kind: 'powerPole', dist: [30, 60], count: 4, k: 1 },
        { kind: 'pine', dist: [60, 160], count: 16, k: 1.8, space: 9 }],
      dress: ['car', 'cone', 'barrel', 'campfire', 'crates'], stars: 80,
      sky: { top: '#03061a', horizon: '#2a3060', sun: [0.3, 0.5, 0.6], clouds: 0.1, tint: '#9aa8e8' },
      fog: { color: '#2a2a4a', start: 50, end: 420, max: 0.45 } }),
    zoo: town({
      ground: '#4a6a3a', patches: ['#3e5e30', '#5a7a48'],
      layers: [
        { kind: 'oak', dist: [6, 16], count: 5, wings: true, k: 1.2 },
        { kind: 'stall', dist: [14, 30], count: 3, k: 1 },
        { kind: 'rock', dist: [16, 40], count: 8, k: 2.4, opt: { col: '#8a7a6a' }, space: 6 },
        { kind: 'palm', dist: [30, 70], count: 8, k: 1.4, space: 8 },
        { kind: 'oak', dist: [70, 180], count: 14, k: 2, opt: { col: '#3a5a2a' }, grow: true, space: 12 }],
      dress: ['bush', 'rock', 'bench', 'crates', 'barricade', 'flowers'],
      sky: { top: '#3a4a8a', horizon: '#f2a868', sun: [0.6, 0.22, 0.7], clouds: 0.3, tint: '#ffd0a0' } }),
    aquarium: {
      ground: '#4a5a52', patches: ['#3e4e46', '#5a6a5e'], night: true, keepCamera: true,
      layers: [
        { kind: 'rock', dist: [6, 16], count: 5, wings: true, k: 2, opt: { col: '#5a6058' } },
        { kind: 'cliff', dist: [40, 80], count: 3, k: 1.5, opt: { col: '#5a5e58' }, space: 26 },
        { kind: 'lighthouse', dist: [60, 110], count: 1, k: 1.4, opt: { lit: true } },
        { kind: 'seaStack', dist: [80, 200], count: 6, k: 1.8, space: 20, y: -2 }],
      dress: ['rock', 'bush', 'barricade', 'crates', 'car'], density: 0.8, weather: 'rain',
      sky: { top: '#0a2a4a', horizon: '#1a5a7a', sun: [0.2, 0.8, 0.2], clouds: 0.9, tint: '#7ad8f8' },
      fog: { color: '#2a4a5a', start: 30, end: 300, max: 0.6 }
    },
    backlot: town({
      ground: '#7a6a52', patches: ['#6a5a44', '#8a7a60'],
      layers: [
        { kind: 'falseFront', dist: [6, 16], count: 6, wings: true, opt: { sign: 'STAGE 4', lit: true } },
        { kind: 'falseFront', dist: [18, 36], count: 6, k: 1.1, space: 9, opt: { sign: 'SALOON', lit: true } },
        { kind: 'factory', dist: [40, 70], count: 2, k: 1.1, opt: { wall: '#c8c0b0', lit: 0.4 } },
        { kind: 'billboard', dist: [50, 90], count: 1, k: 2, opt: { text: 'SILVER SCREEN', bg: '#2a2a40', fg: '#f2c230' } },
        { kind: 'hill', dist: [140, 300], count: 5, k: 3, opt: { col: '#3a3a30' }, space: 40 }],
      dress: ['crates', 'barrel', 'wagon', 'cone', 'streetlamp', 'car'],
      sky: { top: '#050814', horizon: '#2a2a4a', sun: [0.4, 0.5, 0.6], clouds: 0.15, tint: '#a8a8e0' } }),
    fair: town({
      ground: '#5a6a3a', patches: ['#4e5e30', '#7a6a4a'],
      layers: [
        { kind: 'stall', dist: [5, 14], count: 6, wings: true, opt: { cols: ['#c4281c', '#f4efe4'] } },
        { kind: 'tent', dist: [18, 40], count: 5, k: 1.2, space: 10 },
        { kind: 'ferris', dist: [40, 70], count: 1, k: 1.1 },
        { kind: 'pine', dist: [70, 160], count: 14, k: 1.8, space: 10 }],
      dress: ['hay', 'stall', 'barrel', 'crates', 'lantern', 'campfire'], dressOpt: { col: '#ffb347' },
      sig: function (K, B, S, at) {
        var c = at.centre;
        K.stringLights(B.parts, [c[0] - 30, 9, c[2] - 20], [c[0] + 30, 9, c[2] - 20], 2.5, ['#ffe6a8', '#ff8a5a', '#8ad8ff']);
      } }),
    bogs: {
      ground: '#3a4a2a', patches: ['#2e3e24', '#4a5a34'], water: { col: '#9a1a24', y: -0.6, a: 0.92 }, night: true,
      layers: [
        { kind: 'deadTree', dist: [6, 16], count: 4, wings: true, k: 1.3 },
        { kind: 'townhouse', dist: [24, 44], count: 2, k: 1, opt: { floors: 1, wall: '#8a6a4a', lit: 0.6 } },
        { kind: 'pine', dist: [40, 120], count: 16, k: 1.8, opt: { cols: ['#1e3a24', '#24402a'] }, space: 9 },
        { kind: 'hill', dist: [160, 320], count: 5, k: 3, opt: { col: '#1e2e24' }, space: 50 }],
      dress: ['reeds', 'reeds', 'deadTree', 'crates', 'barrel', 'lantern'], dressOpt: { col: '#ffb347' }, density: 1,
      weather: 'fireflies', moon: { side: -0.2, h: 150, k: 5 }, stars: 50,
      sky: { top: '#070b1c', horizon: '#4a2c48', sun: [0.2, 0.35, 0.9], clouds: 0.2, tint: '#b8c0e8' },
      fog: { color: '#2a1e2a', start: 40, end: 340, max: 0.55 }
    },
    mill: town({
      ground: '#5a4a34', patches: ['#4e3e2c', '#6a5a40'],
      layers: [
        { kind: 'autumn', dist: [6, 16], count: 6, wings: true, k: 1.2 },
        { kind: 'factory', dist: [24, 50], count: 1, k: 1.2, opt: { wall: '#8a4a3a', lit: 0.5 } },
        { kind: 'townhouse', dist: [20, 50], count: 7, k: 1, opt: { floors: 2, lit: 0.5 }, space: 8 },
        { kind: 'cliff', dist: [60, 120], count: 5, k: 1.8, opt: { col: '#6a5a4a', h: 40 }, space: 24 },
        { kind: 'autumn', dist: [100, 220], count: 14, k: 2.2, grow: true, space: 14 }],
      dress: ['autumn', 'rock', 'crates', 'barrel', 'car', 'bush'], weather: 'leaves' }),
    launchpad: {
      ground: '#4a5248', patches: ['#3e463e', '#5a6258'], night: true,
      layers: [
        { kind: 'antenna', dist: [8, 20], count: 3, wings: true, k: 1.1 },
        { kind: 'tank', dist: [20, 44], count: 3, k: 1.1, space: 12 },
        { kind: 'factory', dist: [30, 60], count: 1, k: 1, opt: { wall: '#d8dde2', smoke: false, lit: 0.5 } },
        { kind: 'pine', dist: [60, 160], count: 12, k: 1.8, space: 10 },
        { kind: 'hill', dist: [180, 360], count: 4, k: 3, opt: { col: '#1e2a24' }, space: 50 }],
      dress: ['crates', 'barrel', 'truck', 'barricade', 'cone'], density: 0.9, stars: 90,
      sky: { top: '#04081a', horizon: '#1a2a4a', sun: [0.3, 0.6, 0.6], clouds: 0.1, tint: '#a8b8e8' },
      fog: { color: '#1a2a3a', start: 60, end: 460, max: 0.45 }
    },
    cistern: {
      ground: '#3a3e44', patches: ['#2e3238', '#464a50'], night: true, studs: false, keepCamera: true,
      layers: [
        { kind: 'columns', dist: [8, 30], count: 4, k: 1, opt: { n: 3, gap: 12, h: 26, col: '#5a5e66' }, space: 16 },
        { kind: 'cliff', dist: [40, 80], count: 4, k: 1.6, opt: { col: '#2a2e34', h: 40 }, space: 24 }],
      dress: ['crates', 'barrel', 'rock', 'torch'], density: 0.7, weather: 'ash',
      sky: { top: '#05060a', horizon: '#14161c', sun: [0.2, 0.9, 0.3], clouds: 0, tint: '#8a9ab8' },
      fog: { color: '#0e1218', start: 30, end: 200, max: 0.6 }
    },
    rooftops: {
      ground: '#3a3e48', patches: ['#30343e', '#444852'], night: true, studs: false,
      layers: [
        { kind: 'tower', dist: [6, 16], count: 4, wings: true, opt: { h: 24, lit: 0.5 } },
        { kind: 'tower', dist: [20, 60], count: 10, k: 1, opt: { lit: 0.5 }, space: 14 },
        { kind: 'crane', dist: [40, 80], count: 1, k: 1.2 },
        { kind: 'tower', dist: [80, 220], count: 16, k: 1.5, opt: { lit: 0.55 }, grow: true, space: 18 }],
      dress: ['crates', 'barrel', 'cone', 'barricade'], density: 0.7, weather: 'snow',
      sky: { top: '#0a0e1e', horizon: '#3a3a52', sun: [0.2, 0.5, -0.6], clouds: 0.6, tint: '#c8d0f0' },
      fog: { color: '#2a2e40', start: 40, end: 360, max: 0.5 }
    },
    gardens: {
      ground: '#3a5a3a', patches: ['#2e4e30', '#4a6a44'], night: true,
      layers: [
        { kind: 'palm', dist: [6, 16], count: 5, wings: true, k: 1.2 },
        { kind: 'dome', dist: [30, 60], count: 1, k: 2.2, opt: { lit: true } },
        { kind: 'oak', dist: [20, 60], count: 10, k: 1.3, space: 8 },
        { kind: 'palm', dist: [40, 100], count: 8, k: 1.6, space: 9 },
        { kind: 'oak', dist: [100, 220], count: 12, k: 2.2, opt: { col: '#1e3a24' }, grow: true, space: 14 }],
      dress: ['flowers', 'bush', 'plant', 'bench', 'streetlamp', 'flowers'], dressOpt: { lit: true }, density: 1.1,
      weather: 'fireflies',
      sky: { top: '#081018', horizon: '#2a3a3a', sun: [-0.3, 0.55, 0.6], clouds: 0.3, tint: '#a8c8c0' },
      fog: { color: '#1e2e2e', start: 40, end: 360, max: 0.5 }
    },
    fireworks: town({
      ground: '#5a5a3a', patches: ['#4e4e30', '#6a6a48'],
      layers: [
        { kind: 'hill', dist: [8, 20], count: 4, wings: true, k: 0.4, opt: { col: '#4a6a3a' } },
        { kind: 'factory', dist: [24, 50], count: 2, k: 0.9, opt: { wall: '#c8b8a0', lit: 0.3, smoke: false } },
        { kind: 'hill', dist: [30, 60], count: 5, k: 0.6, opt: { col: '#4a6a3a' }, space: 16 },
        { kind: 'pine', dist: [60, 160], count: 14, k: 1.8, space: 10 }],
      dress: ['crates', 'barrel', 'cone', 'barricade', 'hay'],
      sig: function (K, B, S, at) {
        // fireworks bursting over the works
        var c = at.centre, r = at.r;
        [[-40, 70, -120, '#ff4a6a'], [30, 85, -150, '#7ad8ff'], [70, 60, -110, '#ffd23a']].forEach(function (f) {
          for (var i = 0; i < 26; i++) {
            var a = i / 26 * Math.PI * 2, e = (r() - 0.5) * 1.4;
            B.parts.push({ t: 'sph', p: [c[0] + f[0] + Math.cos(a) * Math.cos(e) * 9, f[1] + Math.sin(e) * 9, c[2] + f[2] + Math.sin(a) * Math.cos(e) * 9],
                           s: [0.9, 0.9, 0.9], c: f[3], m: 'neon', glow: 1.6, noShadow: 1, set: 1 });
          }
        });
      },
      sky: { top: '#070a1c', horizon: '#3a2238', sun: [0.3, 0.42, 0.7], clouds: 0.25, tint: '#d0b8d8' } }),
    mount: {
      ground: '#7a7468', patches: ['#6a645a', '#8a8478'], water: { col: '#2a4a5a', y: -1 }, night: true,
      layers: [
        { kind: 'townhouse', dist: [6, 16], count: 5, wings: true, opt: { floors: 2, wall: '#a8a090', lit: 0.5 } },
        { kind: 'townhouse', dist: [18, 40], count: 8, k: 1, opt: { floors: 3, wall: '#b8b0a0', lit: 0.5 }, space: 8 },
        { kind: 'church', dist: [40, 70], count: 1, k: 1.6, opt: { wall: '#c8c0b0' } },
        { kind: 'seaStack', dist: [100, 220], count: 5, k: 1.8, y: -1, space: 24 }],
      dress: ['crates', 'barrel', 'rock', 'barricade', 'rowboat'], density: 0.8, weather: 'rain',
      sky: { top: '#0a1018', horizon: '#3a4a58', sun: [-0.4, 0.3, 0.8], clouds: 0.6, tint: '#b8c8d0' },
      fog: { color: '#2a3440', start: 40, end: 360, max: 0.55 }
    },
    waterpark: {
      ground: '#5a8a8a', patches: ['#4a7a7a', '#6a9a9a'], night: true,
      layers: [
        { kind: 'palm', dist: [6, 16], count: 5, wings: true, k: 1.1 },
        { kind: 'tower', dist: [24, 50], count: 2, k: 0.7, opt: { h: 20, wall: '#e8b23a', lit: 0.3 } },
        { kind: 'tent', dist: [16, 36], count: 4, k: 1, opt: { cols: ['#2f9ae0', '#f4efe4'] } },
        { kind: 'pine', dist: [60, 160], count: 14, k: 1.8, space: 10 }],
      dress: ['bench', 'palm', 'barrel', 'cone', 'crates', 'flowers'], density: 0.9, weather: 'ash',
      sky: { top: '#081420', horizon: '#2a4a5a', sun: [0.2, 0.35, 0.8], clouds: 0.4, tint: '#b0d0d8' },
      fog: { color: '#a8c0c8', start: 30, end: 300, max: 0.5 }
    },
    caverns: {
      ground: '#3a3a3e', patches: ['#2e2e32', '#46464a'], night: true, studs: false,
      sig: function (K, B, S, at) {
        // the light show's beams, long cones of colour, would cross the
        // whole frame; the pillar keeps its colours, a little quieter
        var P = S.env.parts;
        for (var i = P.length - 1; i >= 0; i--) {
          var q = P[i];
          if (q.set) continue;
          if (q.m === 'neon' && q.a !== undefined && q.a < 0.3 && ((q.t === 'cone' && Math.abs(q.s[1]) > 20) || (q.t === 'sph' && q.s[0] >= 20))) P.splice(i, 1);
        }
        // the colours on the pillar as bands of light round it instead
        [[12, '#c83aff'], [19, '#3a8aff'], [26, '#ff3a9a'], [33, '#c83aff']].forEach(function (b) {
          B.add('cyl', 40, b[0], 200, 23.4, 0.9, 23.4, b[1], { m: 'neon', glow: 0.6 });
        });
      },
      layers: [
        { kind: 'cliff', dist: [6, 16], count: 4, wings: true, k: 1.2, opt: { col: '#3a3a40', h: 34 } },
        { kind: 'crystals', dist: [10, 30], count: 10, k: 1.8, opt: { col: '#b06aff' }, space: 5 },
        { kind: 'cliff', dist: [30, 70], count: 6, k: 1.6, opt: { col: '#2e2e34', h: 40 }, space: 22 }],
      dress: ['crystals', 'mushroom', 'boulders', 'torch', 'crates'], dressOpt: { col: '#7affd8', glow: true }, density: 1,
      sky: { top: '#020304', horizon: '#0a0c10', sun: [0.1, 0.95, 0.2], clouds: 0, tint: '#7a8aa8' },
      fog: { color: '#0a0e14', start: 30, end: 180, max: 0.6 }
    },
    riverboat: town({
      ground: '#6a5a44', patches: ['#5a4a36', '#7a6a52'], water: { col: '#4a5a3a', y: -1.2 },
      layers: [
        { kind: 'oak', dist: [6, 16], count: 4, wings: true, k: 1.2, opt: { col: '#3a4a2a' } },
        { kind: 'falseFront', dist: [18, 36], count: 4, k: 1, opt: { sign: 'PACKET OFFICE', lit: true } },
        { kind: 'oak', dist: [40, 120], count: 14, k: 1.8, opt: { col: '#2e3e24' }, space: 10 },
        { kind: 'hill', dist: [160, 320], count: 5, k: 3, opt: { col: '#2a3424' }, space: 50 }],
      dress: ['barrel', 'crates', 'lantern', 'rowboat', 'reeds'], dressOpt: { col: '#ffb347' },
      sky: { top: '#2a2a58', horizon: '#ff9a52', sun: [-0.55, 0.15, -0.72], clouds: 0.4, tint: '#ffc294' } }),
    renfaire: {
      ground: '#5a8a3a', patches: ['#4e7e30', '#c8a870'],
      layers: [
        { kind: 'tent', dist: [6, 16], count: 4, wings: true, k: 1 },
        { kind: 'tent', dist: [18, 40], count: 6, k: 1.2, space: 10 },
        { kind: 'stall', dist: [14, 30], count: 4, k: 1 },
        { kind: 'oak', dist: [40, 100], count: 12, k: 1.6, space: 9 },
        { kind: 'hill', dist: [120, 260], count: 6, k: 3, opt: { col: '#4a7a34' }, space: 40 }],
      dress: ['hay', 'barrel', 'crates', 'flowers', 'torch', 'wagon'], density: 1, birds: 5,
      sig: function (K, B, S, at) {
        var c = at.centre;
        K.bunting(B.parts, [c[0] - 26, 8, c[2] - 18], [c[0] + 26, 8, c[2] - 18], 2.2);
      },
      sky: { top: '#3a7ad0', horizon: '#dceaf2', sun: [-0.55, 0.52, 0.42], clouds: 0.6, tint: '#fff0d6' },
      fog: { color: '#d8e4ec', start: 90, end: 620, max: 0.32 }
    },
    tvstation: town({
      ground: '#3a4a3a', patches: ['#2e3e30', '#4a5a48'],
      layers: [
        { kind: 'antenna', dist: [10, 24], count: 2, wings: true, k: 1.4 },
        { kind: 'tower', dist: [24, 50], count: 2, k: 0.8, opt: { h: 22, lit: 0.5, beacon: true } },
        { kind: 'truck', dist: [14, 30], count: 2, k: 1, opt: { col: '#d8d8d0' } },
        { kind: 'tower', dist: [120, 260], count: 14, k: 1.6, opt: { lit: 0.5 }, grow: true, space: 18 }],
      dress: ['car', 'truck', 'barricade', 'crates', 'cone'], weather: 'rain',
      sky: { top: '#0c1020', horizon: '#2a3246', sun: [0.35, 0.5, -0.6], clouds: 0.95, tint: '#8a98b8' },
      fog: { color: '#2a3040', start: 40, end: 360, max: 0.55 } })
  };
})(window);
