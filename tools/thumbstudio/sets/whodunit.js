/* Whodunit's places: a dozen grand old venues on the night of a murder --
   each map's own set (the room, the deck, the hall) with the building
   rising round it and the night outside: storm, snow, ice, the Alps at
   sunset, the bottom of the sea. */
(function (global) {
  'use strict';
  var SR = global.SetRecipes = global.SetRecipes || {};
  var shell = global.SetShell;
  function lightning(K, B, S, at, spots) {
    var c = at.centre, r = at.r;
    (spots || [[-60, -160], [70, -200]]).forEach(function (l) {
      var x = c[0] + l[0], z = c[2] + l[1], y = 130;
      for (var i = 0; i < 10; i++) {
        var nx = x + (r() - 0.5) * 16, ny = y - 12;
        var L = Math.hypot(nx - x, ny - y);
        B.parts.push({ t: 'box', p: [(x + nx) / 2, (y + ny) / 2, z], s: [0.8, L, 0.8], c: '#eef4ff', m: 'neon', glow: 2,
                       r: [0, 0, Math.atan2(-(nx - x), -(ny - y))], noShadow: 1, set: 1 });
        x = nx; y = ny;
      }
    });
  }
  // the set's own beams of light (a clue column, a spotlight): tall see-through
  // shafts that would stand across the middle of a wide shot
  function noShafts(S) {
    var P = S.env.parts;
    for (var i = P.length - 1; i >= 0; i--) {
      var q = P[i];
      if (!q.set && (q.t === 'cyl' || q.t === 'cone') && q.a !== undefined && q.a < 0.7 && Math.abs(q.s[1]) > 6) P.splice(i, 1);
    }
  }
  var STORM = { top: '#0e1220', horizon: '#3a3a52', sun: [-0.3, 0.55, 0.4], clouds: 0.85, tint: '#c8d0ff' };

  SR.whodunit = {
    card: {
      ground: '#2e3e2e', patches: ['#243424', '#384838'], night: true,
      layers: [
        { kind: 'oak', dist: [50, 140], count: 10, k: 2, opt: { col: '#1a2a1e' }, space: 14 }],
      dress: ['plant', 'armchair', 'floorLamp', 'plant', 'sofa'], dressOpt: { col: '#5a2a3a' }, density: 0.5, expansive: false,
      sig: function (K, B, S, at) {
        // the set's own clue column stood across the middle of the room
        noShafts(S);
        shell({ wall: '#5a4a40', roofCol: '#1e1e26', lit: 0.6, h: 28, chimney: true })(K, B, S, at);
      },
      sky: STORM, fog: { color: '#1e2232', start: 40, end: 360, max: 0.55 }
    },
    manor: {
      ground: '#2e3e2e', patches: ['#243424', '#c8c0b0'], night: true,
      layers: [
        { kind: 'conifer', dist: [8, 20], count: 4, wings: true, k: 1.3, opt: { col: '#1e2e24' } },
        { kind: 'bush', dist: [14, 40], count: 16, k: 2, opt: { col: '#1e3a24' }, space: 4 },
        { kind: 'church', dist: [60, 100], count: 1, k: 1.2, opt: { wall: '#6a6a70' } },
        { kind: 'oak', dist: [60, 160], count: 12, k: 2, opt: { col: '#1a2a1e' }, space: 14 }],
      dress: ['bush', 'streetlamp', 'grave', 'rock'], dressOpt: { lit: true }, density: 0.9, weather: 'rain',
      sig: lightning, sky: STORM, fog: { color: '#1e2232', start: 40, end: 380, max: 0.55 }
    },
    express: {
      ground: '#e8eef4', patches: ['#d8e0ea', '#f4f8fc'], studs: false, night: true,
      layers: [
        { kind: 'snowpine', dist: [8, 20], count: 6, wings: true, k: 1.3 },
        { kind: 'snowpine', dist: [24, 80], count: 16, k: 1.6, space: 6 },
        { kind: 'mountain', dist: [120, 260], count: 5, k: 3.6, opt: { col: '#4a5464', snow: true }, grow: true, space: 50 },
        { kind: 'mountain', dist: [300, 500], count: 5, k: 5, opt: { col: '#5a6474', snow: true }, grow: true, space: 60 }],
      dress: ['snowpine', 'rock', 'drift'], density: 0.8, weather: 'snow', moon: { side: -0.3, h: 200, k: 6 }, stars: 60,
      sky: { top: '#0a1020', horizon: '#2a3450', sun: [0.3, 0.6, -0.4], clouds: 0.3, tint: '#c8d0ff' },
      fog: { color: '#2a3450', start: 50, end: 420, max: 0.45 }
    },
    hotel: {
      ground: '#3a3a42', patches: ['#30303a', '#46464e'], night: true,
      layers: [
        { kind: 'tower', dist: [6, 16], count: 4, wings: true, opt: { h: 40, lit: 0.6 } },
        { kind: 'tower', dist: [24, 70], count: 12, k: 1.1, opt: { lit: 0.6 }, space: 14 },
        { kind: 'car', dist: [8, 24], count: 4, k: 1 },
        { kind: 'tower', dist: [90, 240], count: 16, k: 1.7, opt: { lit: 0.6 }, grow: true, space: 20 }],
      dress: ['streetlamp', 'car', 'bench', 'plant'], dressOpt: { lit: true }, density: 0.9, stars: 30,
      sig: shell({ wall: '#d8c8a8', roof: false, lit: 0.8, h: 34 }),
      sky: { top: '#0a0c1c', horizon: '#3a2a4a', sun: [0.25, 0.6, 0.45], clouds: 0.25, tint: '#e0c8ff' },
      fog: { color: '#2a2034', start: 50, end: 420, max: 0.45 }
    },
    liner: {
      ground: false, water: { col: '#0e2a4a', y: -2 }, night: true,
      layers: [
        { kind: 'iceberg', dist: [30, 80], count: 4, k: 2, y: -2, space: 24 },
        { kind: 'iceberg', dist: [100, 260], count: 8, k: 3.4, y: -2, grow: true, space: 34 }],
      dress: [], stars: 140, moon: { side: 0.2, h: 160, k: 5 },
      sky: { top: '#060a18', horizon: '#1a2a40', sun: [-0.4, 0.5, -0.3], clouds: 0.3, tint: '#c0d0ff' },
      fog: { color: '#1a2a40', start: 60, end: 460, max: 0.4 }
    },
    opera: {
      // inside the house: the set is the auditorium itself (stage, stalls,
      // gilt boxes, the red walls) -- shot from the stalls, no weather
      ground: false, night: true, expansive: false, layers: [], dress: [], exposure: 1.45,
      sig: function (K, B, S, at) { noShafts(S); },
      sky: { top: '#0a0e22', horizon: '#3e4262', sun: [0.2, 0.7, 0.5], clouds: 0.2, tint: '#ffe0c0' },
      fog: { color: '#2a0e14', start: 60, end: 300, max: 0.3 }
    },
    airship: {
      ground: false, studs: false,
      layers: [
        { kind: 'mountain', dist: [80, 180], count: 5, k: 3.4, y: -90, opt: { col: '#6a6e80', snow: true }, grow: true, space: 50 },
        { kind: 'mountain', dist: [220, 440], count: 6, k: 5, y: -90, opt: { col: '#7a7e90', snow: true }, grow: true, space: 70 }],
      dress: [], clouds: 22, cloudY: -50, cloudSpread: 30, cloudK: 7, cloudCol: '#ffe8d8',
      sky: { top: '#2a3470', horizon: '#ffb27a', sun: [-0.7, 0.2, 0.5], clouds: 0.4, tint: '#ffdcc0' },
      fog: { color: '#e8b8a0', start: 80, end: 640, max: 0.4 }
    },
    speakeasy: {
      ground: '#2e3036', patches: ['#26282e', '#3a3c42'], night: true,
      layers: [
        { kind: 'townhouse', dist: [6, 16], count: 4, wings: true, opt: { floors: 4, wall: '#6a3a2e', lit: 0.5, roof: 'flat' } },
        { kind: 'townhouse', dist: [20, 50], count: 10, k: 1, opt: { floors: 4, wall: '#5a3a30', lit: 0.5, roof: 'flat' }, space: 8 },
        { kind: 'car', dist: [8, 24], count: 4, k: 1, opt: { col: '#1a1a1e' } },
        { kind: 'tower', dist: [80, 220], count: 12, k: 1.6, opt: { lit: 0.45 }, grow: true, space: 18 }],
      dress: ['streetlamp', 'car', 'barrel', 'crates'], dressOpt: { lit: true }, density: 0.9, weather: 'rain',
      sig: shell({ wall: '#6a3a30', roof: false, lit: 0.6, h: 26 }),
      sky: { top: '#06080f', horizon: '#1e2236', sun: [0.3, 0.5, -0.4], clouds: 0.6, tint: '#ffd8a8' },
      fog: { color: '#1e2232', start: 30, end: 300, max: 0.55 }
    },
    villa: {
      ground: '#6a8a5a', patches: ['#5a7a4e', '#c8b898'], water: { col: '#2a6a9a', y: -3 },
      // the lake below the terrace: islands, boats, a lighthouse, the Alps
      layers: [
        { kind: 'rowboat', dist: [30, 90], count: 3, k: 1.2, y: -2.8, space: 12 },
        { kind: 'island', dist: [70, 200], count: 4, k: 1.5, y: -3, space: 40 },
        { kind: 'lighthouse', dist: [90, 150], count: 1, k: 1.3, y: -2.8 },
        { kind: 'seaStack', dist: [80, 180], count: 3, k: 1.4, y: -3, opt: { col: '#7a6a5a' }, space: 30 },
        { kind: 'mountain', dist: [280, 500], count: 6, k: 5, y: -3, opt: { col: '#6a7a8a', snow: true }, grow: true, space: 60 }],
      dress: ['flowers', 'bush', 'plant', 'bench', 'columnRuin'], density: 1, birds: 4,
      sig: function (K, B, S, at) {
        // the set's three great cones of mountain, steep and close, give way
        // to the range built out across the lake
        var P = S.env.parts;
        for (var i = P.length - 1; i >= 0; i--) if (!P[i].set && P[i].t === 'cone' && P[i].s[0] >= 100) P.splice(i, 1);
      },
      sky: { top: '#1e2a5a', horizon: '#ffb87a', sun: [0.8, 0.18, 0.4], clouds: 0.3, tint: '#ffd8c0' },
      fog: { color: '#e8b8a0', start: 80, end: 560, max: 0.38 }
    },
    station: {
      ground: '#c8b888', patches: ['#b8a878', '#d8c898'], studs: false,
      layers: [
        { kind: 'reeds', dist: [6, 16], count: 8, wings: true, k: 3 },
        { kind: 'crystals', dist: [10, 40], count: 12, k: 2, opt: { col: '#ff8a7a' }, space: 6 },
        { kind: 'rock', dist: [20, 80], count: 12, k: 3, opt: { col: '#6a7a7a' }, space: 8 },
        { kind: 'reeds', dist: [30, 100], count: 16, k: 4, space: 6 }],
      dress: ['crystals', 'reeds', 'rock', 'crates'], dressOpt: { col: '#ffb3d8' }, density: 1, weather: 'sparkle',
      sky: { top: '#021018', horizon: '#0a4a6a', sun: [0.2, 0.9, 0.3], clouds: 0, tint: '#7ad8ff' },
      fog: { color: '#0a3a5a', start: 20, end: 220, max: 0.7 }
    },
    hacienda: {
      ground: '#b8906a', patches: ['#a8805a', '#c8a07a'], night: true,
      layers: [
        { kind: 'cactus', dist: [6, 16], count: 6, wings: true, k: 1.2 },
        { kind: 'townhouse', dist: [20, 50], count: 6, k: 1, opt: { floors: 1, wall: '#e8a87a', roofCol: '#b8502a', lit: 0.7 }, space: 9 },
        { kind: 'cactus', dist: [30, 120], count: 20, k: 1.4, space: 6 },
        { kind: 'hill', dist: [160, 320], count: 5, k: 3, opt: { col: '#5a4a5a' }, space: 40 }],
      dress: ['cactus', 'lantern', 'barrel', 'flowers'], dressOpt: { col: '#ff8c1a', cols: ['#ff8c1a', '#ffd23a', '#ff4a6a'] }, density: 1,
      sig: function (K, B, S, at) {
        var c = at.centre;
        K.stringLights(B.parts, [c[0] - 28, 9, c[2] - 20], [c[0] + 28, 9, c[2] - 20], 2.2, ['#ff8c1a', '#ffd23a', '#ff4a6a', '#b26bff']);
        K.stringLights(B.parts, [c[0] - 24, 8, c[2] - 6], [c[0] + 24, 8, c[2] - 30], 2, ['#ff8c1a', '#ffd23a']);
      },
      stars: 60, sky: { top: '#101432', horizon: '#d8604a', sun: [0.75, 0.04, -0.3], clouds: 0.2, tint: '#ffc0a0' },
      fog: { color: '#5a3044', start: 50, end: 400, max: 0.42 }
    },
    riad: {
      ground: '#c8906a', patches: ['#b8805a', '#d8a07a'],
      layers: [
        { kind: 'blueHouse', dist: [6, 16], count: 4, wings: true, k: 1.2 },
        { kind: 'townhouse', dist: [20, 60], count: 12, k: 1, opt: { floors: 2, wall: '#d8905a', roof: 'flat' }, space: 8 },
        { kind: 'tower', dist: [70, 120], count: 1, k: 1, opt: { h: 40, w: 6, d: 6, wall: '#c8805a', lit: 0 } },
        { kind: 'palm', dist: [30, 120], count: 10, k: 1.6, space: 10 }],
      dress: ['palm', 'lantern', 'plant', 'barrel', 'crates'], dressOpt: { col: '#ffb347' }, density: 0.9,
      sky: { top: '#5a3a2a', horizon: '#d8a060', sun: [-0.7, 0.08, 0.4], clouds: 0.6, tint: '#ffc890' },
      fog: { color: '#c88a5a', start: 60, end: 460, max: 0.42 }
    },
    tomb: {
      ground: '#d8b880', patches: ['#c8a870', '#e8c890'],
      layers: [
        { kind: 'tent', dist: [8, 20], count: 3, wings: true, k: 1, opt: { cols: ['#e8dcc0', '#c8b898'] } },
        { kind: 'cliff', dist: [30, 80], count: 6, k: 1.8, opt: { col: '#c8a070', h: 36 }, space: 24 },
        { kind: 'cliff', dist: [120, 260], count: 6, k: 2.6, opt: { col: '#b8906a', h: 44 }, grow: true, space: 34 }],
      dress: ['crates', 'barrel', 'rock', 'tent', 'boulders'], density: 0.9, weather: 'dust',
      sky: { top: '#5a8ad8', horizon: '#f2dca8', sun: [0.2, 0.9, 0.2], clouds: 0.1, tint: '#fff0d0' },
      fog: { color: '#f0d8a8', start: 70, end: 520, max: 0.38 }
    }
  };
})(window);
