/* Prop Panic's places: every map is a building, so every set is the building
   as a cutaway -- the room the round is in, the building's own walls rising
   round it on the far sides (windows lit, a roofline, a chimney) and the
   street, the garden or the car park outside, out to the horizon. */
(function (global) {
  'use strict';
  var SR = global.SetRecipes = global.SetRecipes || {};

  /* The building's outer walls round the room on the sides away from the
     camera, taller than the room, with windows and a cornice. */
  function shell(o) {
    return function (K, B, S, at) {
      var b = at.base, c = b.centre, hx = b.half[0] + 1.2, hz = b.half[1] + 1.2;
      var eye = S.camera.eye, H = o.h || 22, wall = o.wall || '#c8b89a', r = at.r;
      var sz = eye[2] > c[2] ? -1 : 1, sx = eye[0] > c[0] ? -1 : 1;
      function face(x, z, yaw, len) {
        B.at(x, at.y, z, yaw, 1);
        B.box(0, 0, 0, len, H, 1.4, wall);
        B.box(0, H, 0.3, len + 1.6, 0.9, 2.2, o.trim || K.shade(wall, -0.25));
        var n = Math.max(2, Math.round(len / 7));
        for (var i = 0; i < n; i++) {
          var px = -len / 2 + (i + 0.5) * len / n;
          [H * 0.5, H * 0.78].forEach(function (wy) {
            var lit = o.lit && r() < o.lit;
            B.box(px, wy, 0.75, 2.6, 3.2, 0.2, lit ? '#ffd98a' : '#3a4a6a', lit ? { m: 'neon', glow: 0.3 } : { m: 'glass' });
          });
        }
        if (o.roof !== false) {
          B.add('wedge', 0, H + 3.6, -2.5, len + 2, 6, 5, o.roofCol || '#5a3a30', { r: [0, Math.PI, 0] });
        }
      }
      face(c[0], c[2] + sz * hz, sz > 0 ? Math.PI : 0, hx * 2 + 2.8);
      face(c[0] + sx * hx, c[2], sx > 0 ? -Math.PI / 2 : Math.PI / 2, hz * 2 + 2.8);
      if (o.chimney) B.box(c[0] + sx * hx * 0.5, at.y + H, c[2] + sz * hz, 3, 8, 3, '#7a4a3a');
      if (o.extra) o.extra(K, B, S, at);
    };
  }
  global.SetShell = shell;

  SR.prop_panic = {
    card: {
      ground: '#5a9a3a', patches: ['#4e8e30', '#6aa848'],
      layers: [
        { kind: 'townhouse', dist: [30, 60], count: 5, k: 1, opt: { floors: 2, wall: '#e8d8b8' }, space: 10 },
        { kind: 'oak', dist: [50, 140], count: 12, k: 1.6, space: 10 },
        { kind: 'hill', dist: [160, 320], count: 5, k: 3, opt: { col: '#4a8a3a' }, space: 40 }],
      dress: ['plant', 'armchair', 'floorLamp', 'plant', 'sofa'], density: 0.5, birds: 4, expansive: false,
      sig: shell({ wall: '#efe2c8', roofCol: '#a84a3a', chimney: true, lit: 0.3 }),
      sky: { top: '#f0b8a8', horizon: '#ffe8c8', sun: [0.4, 0.7, 0.5], clouds: 0.3, tint: '#fff2dc' },
      fog: { color: '#ffe8d8', start: 80, end: 520, max: 0.3 }
    },
    grandma: {
      ground: '#5a9a3a', patches: ['#4e8e30', '#6aa848'],
      layers: [
        { kind: 'oak', dist: [8, 20], count: 4, wings: true, k: 1.2 },
        { kind: 'townhouse', dist: [30, 60], count: 4, k: 1, opt: { floors: 2, wall: '#f4e8d0', roofCol: '#7a4a3a' }, space: 10 },
        { kind: 'oak', dist: [40, 120], count: 10, k: 1.6, space: 10 }],
      dress: ['flowers', 'flowers', 'bush', 'mushroom', 'fence'], dressOpt: { col: '#c8302a' }, density: 1.2, birds: 5,
      sky: { top: '#5f9fdc', horizon: '#dcefff', sun: [0.45, 0.78, 0.3], clouds: 0.55, tint: '#fff2dc' },
      fog: { color: '#e8f0f8', start: 90, end: 600, max: 0.3 }
    },
    toyshop: {
      ground: '#8a8f96', patches: ['#7e838a', '#969ba2'],
      layers: [
        { kind: 'townhouse', dist: [6, 16], count: 4, wings: true, opt: { floors: 3, lit: 0.5 } },
        { kind: 'townhouse', dist: [20, 50], count: 10, k: 1, opt: { floors: 3, lit: 0.5 }, space: 8 },
        { kind: 'clockTower', dist: [50, 90], count: 1, k: 1.2 }],
      dress: ['streetlamp', 'bench', 'flowers', 'car'], dressOpt: { lit: true }, density: 0.9, weather: 'snow',
      sig: shell({ wall: '#c84a5a', roofCol: '#3a3a52', lit: 0.6 }),
      sky: { top: '#3a2a5a', horizon: '#8a6aa8', sun: [0.3, 0.8, 0.4], clouds: 0.2, tint: '#ffe8d0' },
      fog: { color: '#6a5a7a', start: 50, end: 400, max: 0.4 }
    },
    megamart: {
      ground: '#4a4e56', patches: ['#e8e8e8', '#3e424a'],
      layers: [
        { kind: 'car', dist: [6, 14], count: 4, wings: true, k: 1.1 },
        { kind: 'car', dist: [14, 40], count: 12, k: 1, space: 5 },
        { kind: 'streetlamp', dist: [10, 40], count: 6, k: 1.2 },
        { kind: 'oak', dist: [50, 140], count: 10, k: 1.6, space: 12 }],
      dress: ['car', 'cone', 'flowers', 'bush', 'crates'], density: 1,
      sig: shell({ wall: '#e8ecf0', roof: false, trim: '#c4281c', h: 18 }),
      sky: { top: '#8fc4ef', horizon: '#e8f4f8', sun: [0.3, 0.8, 0.4], clouds: 0.4, tint: '#ffffff' },
      fog: { color: '#e8f4f8', start: 90, end: 600, max: 0.3 }
    },
    museum: {
      ground: '#4a6a3a', patches: ['#c8c0b0', '#3e5e30'], night: true,
      layers: [
        { kind: 'columns', dist: [8, 20], count: 2, wings: true, opt: { n: 2, gap: 8, h: 18, col: '#e8e0d0' } },
        { kind: 'bush', dist: [14, 40], count: 14, k: 2, opt: { col: '#2a5a2a' }, space: 4 },
        { kind: 'oak', dist: [50, 140], count: 10, k: 1.8, opt: { col: '#24402a' }, space: 12 },
        { kind: 'tower', dist: [140, 300], count: 10, k: 1.6, opt: { lit: 0.5 }, grow: true, space: 20 }],
      dress: ['bush', 'streetlamp', 'bench', 'flowers'], dressOpt: { lit: true }, density: 1,
      sig: shell({ wall: '#e8e0d0', roofCol: '#4a5a6a', lit: 0.5, h: 26 }),
      sky: { top: '#0c1020', horizon: '#3a4a6a', sun: [0.2, 0.8, 0.3], clouds: 0.1, tint: '#c8d8ff' }, stars: 70,
      fog: { color: '#1e2a40', start: 50, end: 420, max: 0.45 }
    },
    academy: {
      ground: '#5a6a5a', patches: ['#4e5e4e', '#6a7a6a'], water: { col: '#2a3a5a', y: -14 }, night: true,
      layers: [
        { kind: 'tower', dist: [8, 20], count: 2, wings: true, opt: { h: 40, wall: '#8a8a90', lit: 0.5 } },
        { kind: 'conifer', dist: [20, 60], count: 12, k: 1.4, opt: { col: '#1e3a2a' }, space: 7 },
        { kind: 'tower', dist: [40, 80], count: 3, k: 1, opt: { h: 50, wall: '#7a7a82', lit: 0.4 }, space: 18 },
        { kind: 'mountain', dist: [160, 360], count: 6, k: 4, opt: { col: '#3a4250' }, grow: true, space: 60 }],
      dress: ['conifer', 'rock', 'lantern', 'bush'], dressOpt: { col: '#ffd98a' }, density: 0.9, weather: 'sparkle',
      moon: { side: 0.3, h: 200, k: 6 }, stars: 80,
      sig: shell({ wall: '#8a8a92', roofCol: '#2a2e3a', lit: 0.6, h: 30 }),
      sky: { top: '#0d0a24', horizon: '#4a3a72', sun: [-0.3, 0.6, 0.5], clouds: 0.2, tint: '#c8b8ff' },
      fog: { color: '#2a2448', start: 40, end: 360, max: 0.55 }
    },
    chef: {
      ground: '#4a4e56', patches: ['#3e424a', '#565a62'], night: true,
      layers: [
        { kind: 'townhouse', dist: [6, 16], count: 4, wings: true, opt: { floors: 4, wall: '#e8dcc0', lit: 0.6, roofCol: '#4a5260' } },
        { kind: 'townhouse', dist: [20, 50], count: 10, k: 1, opt: { floors: 4, wall: '#e0d4b8', lit: 0.6, roofCol: '#4a5260' }, space: 8 },
        { kind: 'tower', dist: [120, 260], count: 1, k: 1.2, opt: { h: 80, w: 6, d: 6, wall: '#6a5a4a', lit: 0.2 } }],
      dress: ['streetlamp', 'bench', 'car', 'flowers'], dressOpt: { lit: true }, density: 0.9, weather: 'rain',
      sig: shell({ wall: '#e8dcc0', roofCol: '#4a5260', lit: 0.7, h: 26 }),
      sky: { top: '#1c2438', horizon: '#7a6a80', sun: [0.4, 0.5, 0.6], clouds: 0.6, tint: '#ffd8b0' },
      fog: { color: '#4a4a5a', start: 40, end: 360, max: 0.5 }
    },
    firehouse: {
      ground: '#8a8f96', patches: ['#7e838a', '#969ba2'], water: { col: '#2a7ac8', y: -24 },
      layers: [
        { kind: 'townhouse', dist: [6, 16], count: 4, wings: true, opt: { floors: 3 } },
        { kind: 'townhouse', dist: [20, 60], count: 12, k: 1, opt: { floors: 3 }, space: 8 },
        { kind: 'tower', dist: [100, 240], count: 8, k: 1.4, grow: true, space: 18 }],
      dress: ['car', 'streetlamp', 'cone', 'bench'], density: 0.9, birds: 5,
      sig: shell({ wall: '#a84a3a', roofCol: '#3a3a40', h: 24 }),
      sky: { top: '#3a78d0', horizon: '#d8e8f4', sun: [0.5, 0.7, 0.3], clouds: 0.4, tint: '#fff2d8' },
      fog: { color: '#d8e4f0', start: 90, end: 600, max: 0.32 }
    },
    orbital: {
      ground: false, studs: false, night: true,
      dress: [], stars: 260, starCol: '#ffffff',
      sig: function (K, B, S, at) {
        var c = at.centre;
        // the Earth turning below the windows, the Moon beyond
        B.parts.push({ t: 'sph', p: [c[0] + 40, -340, c[2] - 160], s: [620, 620, 620], c: '#2a6ad8', glow: 0.2, noShadow: 1, set: 1 });
        B.parts.push({ t: 'sph', p: [c[0] + 30, -330, c[2] - 150], s: [626, 626, 626], c: '#8ac8ff', a: 0.25, m: 'glass', noShadow: 1, set: 1 });
        for (var i = 0; i < 14; i++) {
          var r = at.r, a = r() * Math.PI * 2;
          B.parts.push({ t: 'sph', p: [c[0] + 40 + Math.cos(a) * 250 * r(), -32 + r() * 6, c[2] - 160 + Math.sin(a) * 200 * r()], s: [40 + r() * 60, 4, 30 + r() * 40], c: '#f4f8ff', a: 0.7, noShadow: 1, set: 1 });
        }
        K.moon(B, c[0] - 200, 120, c[2] - 500, 4, '#e8e8e0');
      },
      sky: { top: '#01020a', horizon: '#0a1638', sun: [0.5, 0.3, 0.6], clouds: 0, tint: '#ffe8c8' },
      fog: { color: '#0a1638', start: 200, end: 1600, max: 0.2 }
    },
    lanes: {
      ground: '#b89a6a', patches: ['#a88a5a', '#c8aa7a'], night: true,
      layers: [
        { kind: 'car', dist: [6, 14], count: 4, wings: true, k: 1.1 },
        { kind: 'billboard', dist: [30, 60], count: 1, k: 2.2, opt: { text: 'BOWL', bg: '#1a1a2e', fg: '#ff4a8a' } },
        { kind: 'cactus', dist: [20, 80], count: 10, k: 1.3, space: 7 },
        { kind: 'mesa', dist: [160, 340], count: 6, k: 3, col: '#3a2a3a', grow: true, space: 40 }],
      dress: ['car', 'cactus', 'tumbleweed', 'rock'], density: 0.8, stars: 140,
      sig: shell({ wall: '#e8dcc8', trim: '#2fbfb0', roof: false, lit: 0.7, h: 16 }),
      sky: { top: '#0a0a26', horizon: '#4a2a5a', sun: [-0.4, 0.25, 0.85], clouds: 0.1, tint: '#ffd0a0' },
      fog: { color: '#2a1a3a', start: 60, end: 460, max: 0.42 }
    },
    curio: {
      ground: '#5a5a62', patches: ['#4e4e56', '#66666e'], night: true, exposure: 1.3,
      layers: [
        { kind: 'townhouse', dist: [6, 16], count: 4, wings: true, opt: { floors: 3, wall: '#5a3a30', lit: 0.6 } },
        { kind: 'townhouse', dist: [18, 50], count: 10, k: 1, opt: { floors: 3, wall: '#6a4a3a', lit: 0.5 }, space: 8 },
        { kind: 'clockTower', dist: [60, 120], count: 1, k: 1.6, opt: { wall: '#a8987a' } }],
      dress: ['streetlamp', 'barrel', 'crates', 'bench'], dressOpt: { lit: true }, density: 0.9,
      sig: shell({ wall: '#4a3a34', roofCol: '#2a2a30', lit: 0.7, chimney: true }),
      sky: { top: '#141824', horizon: '#4a4c58', sun: [0.3, 0.4, -0.8], clouds: 0.5, tint: '#c8c0a8' },
      fog: { color: '#5a5a5a', start: 20, end: 220, max: 0.65 }
    },
    theatre: {
      ground: '#4a4a52', patches: ['#3e3e46', '#56565e'], night: true,
      layers: [
        { kind: 'townhouse', dist: [6, 16], count: 4, wings: true, opt: { floors: 3, lit: 0.6 } },
        { kind: 'billboard', dist: [24, 44], count: 1, k: 1.6, opt: { text: 'HAMLET', bg: '#5a1428', fg: '#f2c230' } },
        { kind: 'townhouse', dist: [20, 50], count: 10, k: 1, opt: { floors: 3, lit: 0.5 }, space: 8 }],
      dress: ['streetlamp', 'car', 'bench', 'flowers'], dressOpt: { lit: true }, density: 0.9,
      sig: shell({ wall: '#8a2a3a', roofCol: '#2a2a30', lit: 0.7, h: 26 }),
      sky: { top: '#141a3a', horizon: '#c8705a', sun: [-0.6, 0.12, 0.7], clouds: 0.3, tint: '#ffc890' },
      fog: { color: '#4a3a4a', start: 40, end: 380, max: 0.45 }
    },
    farm: {
      ground: '#8a8a4a', patches: ['#d8b050', '#7a7a3e'],
      layers: [
        { kind: 'hay', dist: [6, 16], count: 6, wings: true, k: 1.2 },
        { kind: 'silo', dist: [20, 40], count: 2, k: 1.3, opt: { col: '#c8c0b0' } },
        { kind: 'windmill', dist: [30, 60], count: 1, k: 1.3 },
        { kind: 'hay', dist: [30, 90], count: 12, k: 1.4, space: 6 },
        { kind: 'hill', dist: [160, 320], count: 5, k: 3, opt: { col: '#8a8a4a' }, space: 40 }],
      dress: ['hay', 'fence', 'barrel', 'crates', 'wagon', 'grass'], density: 1.1, weather: 'leaves',
      sig: shell({ wall: '#b8302a', roofCol: '#4a3a30', trim: '#f4efe4', h: 24 }),
      sky: { top: '#3a4648', horizon: '#9aa888', sun: [0.4, 0.35, -0.6], clouds: 0.85, tint: '#d0dcb8' },
      fog: { color: '#9aa088', start: 60, end: 460, max: 0.45 }
    }
  };
})(window);
