/* Plunder Bay's places: islands, harbours and reefs on an open sea.  Each
   map's own island with the ocean carried out to the horizon round it, the
   crews' galleons riding at anchor offshore, more islands and sea stacks
   beyond, gulls, the weather of the place. */
(function (global) {
  'use strict';
  var SR = global.SetRecipes = global.SetRecipes || {};
  var RED = { hull: '#5a2a1e', stripe: '#c8302a', sail: '#b8282a', flag: '#c8302a' };
  var BLUE = { hull: '#2a3a5a', stripe: '#2a6ab8', sail: '#2a5aa8', flag: '#2a6ab8' };
  var SUN = { top: '#3f86d4', horizon: '#f4dcb0', sun: [0.55, 0.42, 0.3], clouds: 0.5, tint: '#fff2dc' };
  function sea(o) {
    var base = {
      ground: false, water: { col: '#2a8ac8', y: -0.8 },
      layers: [
        { kind: 'galleon', dist: [40, 90], count: 1, k: 1.3, y: -1, opt: RED, jitter: 1.2 },
        { kind: 'galleon', dist: [50, 110], count: 1, k: 1.3, y: -1, opt: BLUE, jitter: 1.2 },
        { kind: 'island', dist: [120, 260], count: 4, k: 1.6, y: -1, space: 40 },
        { kind: 'rowboat', dist: [20, 70], count: 3, k: 1.1, y: -0.8, space: 8 },
        { kind: 'seaStack', dist: [80, 200], count: 4, k: 1.6, y: -1, space: 26 }],
      dress: ['palm', 'barrel', 'crates', 'chest', 'cannon', 'rock'], density: 0.9, birds: 6,
      sky: SUN, fog: { color: '#e8e0c8', start: 90, end: 640, max: 0.34 }
    };
    return Object.assign(base, o || {});
  }

  SR.plunder_bay = {
    card: sea({ density: 1.1 }),
    skullcove: sea({
      sig: function (K, B, S, at) {
        // the skull rock over the lagoon, a cave in its mouth
        var c = at.centre;
        B.parts.push({ t: 'sph', p: [c[0] - 30, 14, c[2] - 90], s: [44, 40, 34], c: '#c8c0b0', set: 1 });
        B.parts.push({ t: 'sph', p: [c[0] - 38, 20, c[2] - 74], s: [9, 9, 4], c: '#1a1410', set: 1 });
        B.parts.push({ t: 'sph', p: [c[0] - 22, 20, c[2] - 74], s: [9, 9, 4], c: '#1a1410', set: 1 });
        B.parts.push({ t: 'sph', p: [c[0] - 30, 6, c[2] - 73], s: [14, 8, 4], c: '#1a1410', set: 1 });
      },
      sky: { top: '#2a3a7a', horizon: '#ffb07a', sun: [0.6, 0.25, -0.4], clouds: 0.5, tint: '#ffd8b0' },
      fog: { color: '#e8a888', start: 80, end: 600, max: 0.38 } }),
    reef: sea({ water: { col: '#3ac8e0', y: -0.8 },
      layers: [
        { kind: 'lighthouse', dist: [50, 90], count: 1, k: 1.3, y: -0.8 },
        { kind: 'galleon', dist: [40, 80], count: 1, k: 1.4, y: -2, opt: { hull: '#6a5a44', sail: '#c8b898' }, turn: 0.5 },
        { kind: 'island', dist: [80, 220], count: 6, k: 1.2, y: -1, space: 30 }] }),
    royale: sea({ water: { col: '#2a7ab8', y: -1.5 },
      layers: [
        { kind: 'townhouse', dist: [6, 16], count: 4, wings: true, opt: { floors: 3, wall: '#e8d8b8', roofCol: '#a84a3a' } },
        { kind: 'townhouse', dist: [20, 50], count: 10, k: 1, opt: { floors: 3 }, space: 8 },
        { kind: 'church', dist: [50, 80], count: 1, k: 1.3 },
        { kind: 'galleon', dist: [60, 120], count: 2, k: 1.4, y: -1.5, opt: RED, space: 40 }],
      dress: ['barrel', 'crates', 'cannon', 'streetlamp', 'stall'] }),
    doubloon: sea({ water: { col: '#1a4a6a', y: -0.8 },
      layers: [
        { kind: 'palm', dist: [8, 20], count: 5, wings: true, k: 1.1 },
        { kind: 'pyramid', dist: [50, 90], count: 1, k: 1.2 },
        { kind: 'mountain', dist: [120, 220], count: 1, k: 4.4, opt: { col: '#2a2420' } },
        { kind: 'palm', dist: [20, 80], count: 10, k: 1.3, space: 8 }],
      weather: 'embers', sky: { top: '#1a0e1e', horizon: '#c85a2a', sun: [0.5, 0.3, -0.5], clouds: 0.55, tint: '#ffb070' },
      fog: { color: '#8a3a2a', start: 60, end: 500, max: 0.45 } }),
    whalebone: sea({ water: { col: '#3ac8d8', y: -0.8 }, birds: 8 }),
    thunderhead: sea({ water: { col: '#2a4a5a', y: -1 },
      layers: [
        { kind: 'seaStack', dist: [20, 60], count: 6, k: 1.8, y: -1, opt: { col: '#2a2a30' }, space: 16 },
        { kind: 'lighthouse', dist: [40, 80], count: 1, k: 1.4, opt: { lit: true } },
        { kind: 'galleon', dist: [70, 140], count: 2, k: 1.4, y: -1, opt: BLUE, space: 40 }],
      weather: 'rain', sky: { top: '#28243e', horizon: '#8e88a8', sun: [0.25, 0.45, -0.5], clouds: 0.95, tint: '#ccc6ea' },
      fog: { color: '#6a6a7a', start: 40, end: 420, max: 0.55 } }),
    sulphur: sea({ water: { col: '#3ad8d0', y: -0.8 },
      layers: [
        { kind: 'columnRuin', dist: [20, 60], count: 6, k: 1.4, space: 10, opt: { col: '#f4f0e8' } },
        { kind: 'hill', dist: [60, 160], count: 5, k: 2.4, opt: { col: '#f4ecd8' }, space: 30 }],
      weather: 'dust', sky: { top: '#3a8ad0', horizon: '#f4e8c8', sun: [0.5, 0.62, 0.3], clouds: 0.45, tint: '#fff4e0' } }),
    ghostfleet: sea({ water: { col: '#14243a', y: -1 }, night: true,
      layers: [
        { kind: 'galleon', dist: [30, 80], count: 3, k: 1.4, y: -3, opt: { hull: '#2a2e3a', sail: '#6a7a8a', lit: false }, turn: 0.8, space: 30 },
        { kind: 'grave', dist: [10, 40], count: 10, k: 1.2, space: 4 },
        { kind: 'galleon', dist: [100, 220], count: 4, k: 1.8, y: -4, opt: { hull: '#1e222c', sail: '#4a5a6a' }, space: 40 }],
      dress: ['grave', 'deadTree', 'barrel', 'lantern'], dressOpt: { col: '#7affd8' }, moon: { side: 0.25, h: 160, k: 6 }, stars: 80,
      sky: { top: '#081028', horizon: '#34486e', sun: [-0.35, 0.55, -0.55], clouds: 0.4, tint: '#a8c0f0' },
      fog: { color: '#2a3a5a', start: 40, end: 420, max: 0.55 } }),
    glowtide: sea({ water: { col: '#1a3a8a', y: -0.8 }, night: true, weather: 'fireflies',
      layers: [
        { kind: 'pyramid', dist: [50, 90], count: 1, k: 1, opt: { col: '#8a8aa8' } },
        { kind: 'galleon', dist: [50, 110], count: 2, k: 1.3, y: -1, opt: RED, space: 40 }],
      sky: { top: '#121848', horizon: '#e08a8a', sun: [0.2, 0.42, 0.72], clouds: 0.5, tint: '#c8c0f0' },
      fog: { color: '#3a3a7a', start: 60, end: 480, max: 0.45 } }),
    frostfang: sea({ water: { col: '#4a7a9a', y: -1 },
      layers: [
        { kind: 'iceberg', dist: [20, 70], count: 6, k: 2, y: -1, space: 18 },
        { kind: 'galleon', dist: [40, 90], count: 1, k: 1.4, y: -1, opt: BLUE },
        { kind: 'mountain', dist: [140, 300], count: 5, k: 3.6, opt: { col: '#c8d8e8', snow: true }, space: 50 }],
      dress: ['iceberg', 'drift', 'rock', 'barrel'], weather: 'snow',
      sky: { top: '#3a8ae0', horizon: '#e8f4ff', sun: [0.5, 0.42, -0.35], clouds: 0.3, tint: '#f4faff' },
      fog: { color: '#e0ecf4', start: 60, end: 520, max: 0.42 } }),
    monsoon: sea({ water: { col: '#3a6a6a', y: -1.5 },
      layers: [
        { kind: 'townhouse', dist: [6, 16], count: 4, wings: true, opt: { floors: 2, wall: '#e8c8a0', roofCol: '#c8603a' } },
        { kind: 'townhouse', dist: [20, 60], count: 10, k: 1, opt: { floors: 2, wall: '#f0d8b0', roofCol: '#b8502a' }, space: 8 },
        { kind: 'clockTower', dist: [40, 80], count: 1, k: 1.2, opt: { wall: '#f4f0e8' } },
        { kind: 'palm', dist: [20, 80], count: 8, k: 1.4, space: 10 }],
      dress: ['stall', 'barrel', 'crates', 'lantern', 'palm'], dressOpt: { col: '#ffb347' }, weather: 'rain',
      sky: { top: '#5a6a80', horizon: '#dcdccc', sun: [0.3, 0.6, 0.4], clouds: 0.9, tint: '#f4f0e4' },
      fog: { color: '#a8b0b0', start: 50, end: 440, max: 0.5 } }),
    jollyroger: sea({ water: { col: '#2a5a8a', y: -1 },
      layers: [
        { kind: 'tent', dist: [10, 24], count: 3, wings: true, k: 1.1 },
        { kind: 'ferris', dist: [40, 70], count: 1, k: 1.1 },
        { kind: 'stall', dist: [14, 40], count: 5, k: 1, space: 9 },
        { kind: 'galleon', dist: [70, 140], count: 2, k: 1.4, y: -1, opt: RED, space: 40 }],
      dress: ['stall', 'barrel', 'lantern', 'crates', 'flowers'], dressOpt: { col: '#ffb347' },
      sig: function (K, B, S, at) { var c = at.centre; K.stringLights(B.parts, [c[0] - 30, 10, c[2] - 22], [c[0] + 30, 10, c[2] - 22], 2.4, ['#ffe6a8', '#ff6a5a', '#8ad8ff']); },
      sky: { top: '#2a2a6a', horizon: '#ff9a6a', sun: [0.6, 0.2, 0.7], clouds: 0.4, tint: '#ffe0c8' },
      fog: { color: '#a86a7a', start: 70, end: 520, max: 0.4 } }),
    islarex: sea({ water: { col: '#3a7a6a', y: -1 },
      layers: [
        { kind: 'palm', dist: [8, 20], count: 6, wings: true, k: 1.2 },
        { kind: 'cliff', dist: [40, 80], count: 4, k: 1.8, opt: { col: '#5a6a4a', h: 40 }, space: 26 },
        { kind: 'oak', dist: [30, 120], count: 16, k: 2, opt: { col: '#2e6a2a' }, space: 12 }],
      dress: ['palm', 'bush', 'rock', 'boulders', 'flowers'], weather: 'dust',
      sky: { top: '#3a86c4', horizon: '#e8efb4', sun: [0.5, 0.6, 0.4], clouds: 0.6, tint: '#fff2cc' },
      fog: { color: '#d8e0c0', start: 50, end: 460, max: 0.48 } }),
    crabcay: sea({ water: { col: '#2a9ad0', y: -0.8 },
      sky: { top: '#4a5aa0', horizon: '#ffb070', sun: [-0.7, 0.25, 0.4], clouds: 0.5, tint: '#ffe0c0' },
      fog: { color: '#f0b890', start: 80, end: 600, max: 0.38 } }),
    monkeytemple: sea({ ground: '#4a7a3a', water: { col: '#3a8a7a', y: -1 },
      layers: [
        { kind: 'palm', dist: [8, 20], count: 5, wings: true, k: 1.1 },
        { kind: 'pyramid', dist: [60, 110], count: 1, k: 1.3, opt: { col: '#9a9a7a' } },
        { kind: 'columnRuin', dist: [20, 60], count: 8, k: 1.3, opt: { col: '#a8a888' }, space: 8 },
        { kind: 'oak', dist: [40, 160], count: 16, k: 2, opt: { col: '#2e6a3a' }, space: 12 }],
      dress: ['columnRuin', 'bush', 'palm', 'rock', 'flowers'], clouds: 8, cloudY: 8, cloudCol: '#f4f0ec',
      sky: { top: '#7a90c0', horizon: '#f8d4b8', sun: [0.7, 0.2, -0.4], clouds: 0.7, tint: '#ffe8d8' },
      fog: { color: '#f0e0d0', start: 40, end: 400, max: 0.55 } }),
    sirenreef: sea({ water: { col: '#2a5a7a', y: -1 },
      layers: [
        { kind: 'seaStack', dist: [16, 50], count: 6, k: 1.6, y: -1, opt: { col: '#2a2a30' }, space: 14 },
        { kind: 'galleon', dist: [50, 100], count: 1, k: 1.5, y: -2, opt: { hull: '#4a3a2a', sail: '#c8b898' }, turn: 1.2 }],
      sky: { top: '#3e4c70', horizon: '#f2c49e', sun: [-0.75, 0.1, -0.6], clouds: 0.85, tint: '#ffe2cc' },
      fog: { color: '#b8a8a8', start: 50, end: 480, max: 0.45 } }),
    typhoon: sea({ water: { col: '#3a5a5a', y: -1 },
      layers: [
        { kind: 'townhouse', dist: [20, 60], count: 8, k: 0.8, y: 2, opt: { floors: 1, wall: '#8a7a64', roofCol: '#6a7a7a' }, space: 9 },
        { kind: 'palm', dist: [20, 80], count: 8, k: 1.3, space: 10 }],
      weather: 'rain', sky: { top: '#1e2a28', horizon: '#7a9084', sun: [0.3, 0.4, 0.5], clouds: 1, tint: '#c8d8cc' },
      fog: { color: '#5a6a64', start: 30, end: 360, max: 0.6 } }),
    starfall: sea({ water: { col: '#0e1430', y: -1 }, night: true,
      layers: [
        { kind: 'cliff', dist: [30, 70], count: 6, k: 1.4, opt: { col: '#3a3a4a', h: 26 }, space: 22 },
        { kind: 'crystals', dist: [10, 40], count: 8, k: 2, opt: { col: '#b0c8ff' }, space: 6 }],
      dress: ['crystals', 'rock', 'crates', 'barrel'], dressOpt: { col: '#c8b0ff' }, stars: 160, weather: 'sparkle',
      sky: { top: '#060a20', horizon: '#4a2a6a', sun: [0.4, 0.5, -0.6], clouds: 0.1, tint: '#c0ccff' },
      fog: { color: '#1a1a3a', start: 50, end: 440, max: 0.45 } }),
    shoals: sea({ water: { col: '#4ad8e0', y: -0.6, a: 0.8 },
      layers: [
        { kind: 'galleon', dist: [30, 70], count: 2, k: 1.4, y: -3, opt: { hull: '#6a5a44', sail: '#d8c8a8' }, turn: 0.9, space: 30 },
        { kind: 'island', dist: [80, 220], count: 6, k: 1, y: -1, opt: { palms: false }, space: 30 }],
      sky: { top: '#4f8fd6', horizon: '#eef2ec', sun: [0.3, 0.9, 0.3], clouds: 0.5, tint: '#fff6e2' } }),
    slip: sea({ ground: '#c8a878', water: { col: '#2a7ab8', y: -1.5 },
      layers: [
        { kind: 'crane', dist: [20, 50], count: 2, k: 1, space: 20 },
        { kind: 'factory', dist: [30, 60], count: 1, k: 1, opt: { wall: '#8a6a4a' } },
        { kind: 'townhouse', dist: [40, 90], count: 8, k: 0.9, opt: { floors: 2 }, space: 9 },
        { kind: 'galleon', dist: [60, 130], count: 2, k: 1.4, y: -1.5, opt: BLUE, space: 40 }],
      dress: ['crates', 'barrel', 'cannon', 'hay'],
      sig: function (K, B, S, at) { var c = at.centre; K.bunting(B.parts, [c[0] - 30, 12, c[2] - 24], [c[0] + 30, 12, c[2] - 24], 2.6); } })
  };
})(window);
