/* Sky Sprint's places: obstacle courses hung in the sky.  No ground: each
   map's own course with the rest of its sky built round it -- floating
   islands, clouds below and beyond, balloons and airships, and whatever
   the course is made of out to the horizon (gears, candy, neon, ice). */
(function (global) {
  'use strict';
  var SR = global.SetRecipes = global.SetRecipes || {};
  var DAY = { top: '#3a8ae0', horizon: '#e0f2ff', sun: [0.4, 0.7, 0.3], clouds: 0.55, tint: '#ffffff' };
  function sky(o) {
    var day = !(o && o.sky);
    return Object.assign({
      ground: false,
      layers: [
        { kind: 'skyIsland', dist: [30, 80], count: 5, k: 1.4, yRel: -6, yJitter: 30, space: 20 },
        { kind: 'skyIsland', dist: [100, 220], count: 6, k: 2.2, yRel: -10, yJitter: 60, space: 30, grow: true }],
      clouds: 16, cloudY: -40, cloudSpread: 40, cloudK: 5, balloons: 3, birds: 4,
      // a long haze: the open sky below fades into the horizon, no seam
      sky: DAY, fog: day ? { color: '#d4e8fb', start: 90, end: 1500, max: 0.9 } : { color: '#e0f0ff', start: 80, end: 700, max: 0.4 },
      // the open sky below the course: deep blue by day
      abyss: day ? { col: '#1f74dc' } : false
    }, o || {});
  }

  SR.sky_sprint = {
    card: sky({ balloons: 5, sig: function (K, B, S, at) { K.airship(B, at.centre[0] + 60, at.y + 50, at.centre[2] - 160, 0.6, 2.2); } }),
    foundry: sky({
      layers: [
        { kind: 'factory', dist: [40, 90], count: 3, k: 1.4, yRel: -30, opt: { wall: '#3a2a24', lit: 0.4 }, space: 30 },
        { kind: 'gear', dist: [30, 70], count: 4, k: 1.2, yRel: 4, yJitter: 20, opt: { col: '#6a5a4a' }, space: 16 }],
      clouds: 0, balloons: 0, weather: 'embers',
      sig: function (K, B, S, at) {
        var c = at.centre;
        B.parts.push({ t: 'box', p: [c[0], at.y - 40, c[2]], s: [2400, 1, 2400], c: '#ff6a1a', m: 'neon', glow: 0.8, set: 1 });
      },
      sky: { top: '#1a0c08', horizon: '#c8602a', sun: [0.5, 0.3, -0.5], clouds: 0.6, tint: '#ffb070' },
      fog: { color: '#8a3a1a', start: 40, end: 400, max: 0.55 } }),
    candy: sky({
      layers: [
        { kind: 'lollipop', dist: [20, 60], count: 6, k: 1.4, yRel: -4, yJitter: 16, space: 10 },
        { kind: 'gumdrop', dist: [20, 70], count: 8, k: 1.6, yRel: -2, yJitter: 20, space: 8 },
        { kind: 'skyIsland', dist: [60, 180], count: 6, k: 2, yRel: -10, yJitter: 40, opt: { top: '#ffb3d8', rock: '#8a5a3a', leaf: '#ff8ac8' }, space: 30 }],
      cloudCol: '#ffd6f0', weather: 'sparkle', balloons: 4, abyss: { col: '#d0609e' },
      sky: { top: '#ff9ad0', horizon: '#fff0d8', sun: [0.3, 0.7, 0.5], clouds: 0.5, tint: '#fff0f6' },
      fog: { color: '#ffe0f0', start: 90, end: 1500, max: 0.88 } }),
    neon: sky({
      layers: [
        { kind: 'tower', dist: [30, 90], count: 10, k: 1.1, yRel: -40, opt: { wall: '#1a1028', lit: 0.7, litCol: '#ff3a8a' }, space: 16 },
        { kind: 'tower', dist: [100, 260], count: 16, k: 1.6, yRel: -40, opt: { wall: '#140c22', lit: 0.6, litCol: '#3ad8ff' }, grow: true, space: 20 }],
      clouds: 0, balloons: 0, birds: 0, stars: 120, night: true,
      sig: function (K, B, S, at) {
        var c = at.centre;
        B.parts.push({ t: 'cyl', p: [c[0], at.y + 40, c[2] - 400], s: [180, 0.5, 180], c: '#ff4a8a', m: 'neon', glow: 0.6, r: [Math.PI / 2, 0, 0], noShadow: 1, set: 1 });
        for (var i = 0; i < 6; i++) B.parts.push({ t: 'box', p: [c[0], at.y + 10 + i * 9, c[2] - 398], s: [190, 2.4, 1], c: '#0a0420', noShadow: 1, set: 1 });
      },
      sky: { top: '#0a0420', horizon: '#ff3a8a', sun: [0, 0.25, -0.9], clouds: 0.15, tint: '#d8a8ff' },
      fog: { color: '#3a1040', start: 60, end: 500, max: 0.45 } }),
    jade: sky({
      layers: [
        { kind: 'skyIsland', dist: [24, 70], count: 6, k: 1.4, yRel: -6, yJitter: 30, opt: { top: '#4a9a5a', rock: '#8a8a7a', leaf: '#3a8a4a' }, space: 18 },
        { kind: 'pagoda', dist: [60, 120], count: 2, k: 1.2, yRel: -8, space: 40 },
        { kind: 'mountain', dist: [200, 400], count: 4, k: 5, yRel: -80, opt: { col: '#3a6a5a' }, space: 60 }],
      sky: { top: '#e8b860', horizon: '#ffe8c8', sun: [0.6, 0.35, -0.5], clouds: 0.55, tint: '#ffe0b0' },
      fog: { color: '#ffe8c8', start: 70, end: 600, max: 0.4 } }),
    pinball: sky({ layers: [], clouds: 0, balloons: 0, birds: 0, stars: 220, night: true,
      sig: function (K, B, S, at) { var c = at.centre; K.planet(B, c[0] - 120, at.y + 60, c[2] - 300, 1.6, '#b26bff', '#ffd23a'); K.planet(B, c[0] + 160, at.y - 20, c[2] - 260, 0.8, '#3ad8ff'); },
      sky: { top: '#0a0620', horizon: '#3a0a5a', sun: [0.3, 0.6, 0.5], clouds: 0.1, tint: '#d8b0ff' },
      fog: { color: '#1a0a2a', start: 80, end: 700, max: 0.3 } }),
    clockwork: sky({
      layers: [
        { kind: 'gear', dist: [20, 60], count: 8, k: 1.6, yRel: 0, yJitter: 30, opt: { col: '#b8902a' }, space: 14 },
        { kind: 'gear', dist: [70, 160], count: 8, k: 2.6, yRel: 0, yJitter: 60, opt: { col: '#8a6a2a' }, space: 24 }],
      clouds: 8, balloons: 0,
      sky: { top: '#2a1a30', horizon: '#c8804a', sun: [0.4, 0.4, -0.6], clouds: 0.4, tint: '#ffd8a0' },
      fog: { color: '#8a5a4a', start: 60, end: 500, max: 0.45 } }),
    balloons: sky({ layers: [
        { kind: 'mesa', dist: [80, 200], count: 6, k: 3, yRel: -120, col: '#c8683a', space: 40 },
        { kind: 'mesa', dist: [220, 400], count: 6, k: 4.4, yRel: -120, col: '#a8583a', space: 50 }],
      balloons: 14, clouds: 6,
      sky: { top: '#5a6ad0', horizon: '#ffb07a', sun: [-0.5, 0.25, -0.6], clouds: 0.3, tint: '#ffd0a0' },
      fog: { color: '#f0b090', start: 80, end: 640, max: 0.42 } }),
    moonbase: { ground: '#9a9aa2', patches: ['#8a8a92', '#aaaab2'], studs: false, night: true,
      layers: [
        { kind: 'dome', dist: [20, 50], count: 3, k: 1.2, opt: { lit: true }, space: 20 },
        { kind: 'antenna', dist: [20, 60], count: 3, k: 1.2, space: 14 },
        { kind: 'crater', dist: [30, 120], count: 8, k: 1.6, space: 20 },
        { kind: 'mountain', dist: [160, 360], count: 6, k: 3, opt: { col: '#6a6a72' }, space: 50 }],
      dress: ['rock', 'crates', 'crater'], dressOpt: { col: '#8a8a92' }, density: 0.6, stars: 200,
      sig: function (K, B, S, at) { var c = at.centre; K.planet(B, c[0] + 80, at.y + 120, c[2] - 400, 1.6, '#3a6ad8'); },
      sky: { top: '#000004', horizon: '#0a1020', sun: [0.6, 0.4, -0.4], clouds: 0, tint: '#d8e4ff' },
      fog: { color: '#0a1020', start: 120, end: 800, max: 0.25 } },
    suntemple: sky({ layers: [
        { kind: 'pyramid', dist: [60, 120], count: 1, k: 1.6, yRel: -30 },
        { kind: 'oak', dist: [30, 140], count: 20, k: 2.4, yRel: -40, opt: { col: '#2e7a30' }, space: 14 },
        { kind: 'palm', dist: [20, 60], count: 6, k: 1.4, yRel: -30, space: 10 }],
      clouds: 10, balloons: 0, birds: 6, abyss: { col: '#1a5cc0' }, fog: { color: '#d4e8fb', start: 90, end: 1500, max: 0.9 },
      sky: { top: '#2a7ae8', horizon: '#d8f0ff', sun: [0.1, 0.6, -0.8], clouds: 0.4, tint: '#fff8e0' } }),
    dragonroost: sky({ layers: [
        { kind: 'seaStack', dist: [30, 80], count: 6, k: 3, yRel: -40, opt: { col: '#4a3a44' }, space: 24 },
        { kind: 'seaStack', dist: [100, 240], count: 8, k: 4.4, yRel: -60, opt: { col: '#3a2a34' }, grow: true, space: 34 }],
      clouds: 10, cloudCol: '#ffb8a0', balloons: 0, weather: 'embers',
      sig: function (K, B, S, at) { var c = at.centre; B.parts.push({ t: 'box', p: [c[0], at.y - 70, c[2]], s: [2400, 1, 2400], c: '#ff5a1a', m: 'neon', glow: 0.5, set: 1 }); },
      sky: { top: '#24124a', horizon: '#ff8a5a', sun: [-0.7, 0.2, -0.6], clouds: 0.5, tint: '#ffd0e0' },
      fog: { color: '#8a4a5a', start: 50, end: 500, max: 0.5 } }),
    timberfalls: { ground: '#3a6a3a', patches: ['#2e5e30', '#4a7a44'], water: { col: '#3a7ab8', y: -30 },
      layers: [
        { kind: 'autumn', dist: [8, 20], count: 5, wings: true, k: 1.2 },
        { kind: 'cliff', dist: [30, 70], count: 6, k: 1.6, yRel: -30, opt: { col: '#7a6a5a', h: 50 }, space: 24 },
        { kind: 'autumn', dist: [30, 120], count: 18, k: 1.8, space: 10 },
        { kind: 'conifer', dist: [120, 260], count: 16, k: 2.4, opt: { col: '#2a4a2a' }, space: 16 }],
      dress: ['autumn', 'rock', 'crates'], density: 0.6, weather: 'leaves',
      sky: { top: '#3a7ad8', horizon: '#ffe2b8', sun: [0.4, 0.55, -0.6], clouds: 0.35, tint: '#fff0d8' },
      fog: { color: '#f0e0c8', start: 70, end: 560, max: 0.38 } },
    snowball: { ground: '#eef3f8', patches: ['#dfe8f2', '#f8fbff'], studs: false,
      layers: [
        { kind: 'snowpine', dist: [8, 20], count: 6, wings: true, k: 1.2 },
        { kind: 'snowpine', dist: [24, 90], count: 18, k: 1.6, space: 6 },
        { kind: 'mountain', dist: [120, 280], count: 5, k: 4, opt: { col: '#8a96a8', snow: true }, grow: true, space: 50 }],
      dress: ['snowpine', 'snowman', 'drift', 'rock'], density: 0.8, weather: 'snow',
      sky: { top: '#3a7ae8', horizon: '#e8f4ff', sun: [0.3, 0.5, 0.6], clouds: 0.3, tint: '#f0f8ff' },
      fog: { color: '#e8f0f8', start: 70, end: 560, max: 0.4 } },
    airships: sky({ layers: [
        { kind: 'airship', dist: [40, 100], count: 4, k: 1.4, yRel: 10, yJitter: 30, opt: { col: '#c8c0b0' }, space: 30 },
        { kind: 'galleon', dist: [60, 160], count: 3, k: 1.6, yRel: -10, yJitter: 30, opt: { hull: '#5a3a22' }, space: 40 }],
      clouds: 20, balloons: 2 }),
    musicbox: sky({ layers: [
        { kind: 'note', dist: [20, 70], count: 14, k: 1.4, yRel: 4, yJitter: 30, space: 6 },
        { kind: 'skyIsland', dist: [60, 180], count: 5, k: 2, yRel: -10, yJitter: 40, opt: { top: '#e88ac8' }, space: 30 }],
      cloudCol: '#ffd6e8', weather: 'sparkle',
      sky: { top: '#24185a', horizon: '#ff9ac0', sun: [-0.5, 0.3, 0.6], clouds: 0.5, tint: '#ffe4f0' },
      fog: { color: '#a86aa8', start: 70, end: 560, max: 0.42 } }),
    spookspire: sky({ layers: [
        { kind: 'skyIsland', dist: [24, 70], count: 5, k: 1.4, yRel: -6, yJitter: 30, opt: { top: '#3a3a4a', rock: '#2a2a34', tree: false }, space: 18 },
        { kind: 'bat', dist: [10, 50], count: 10, k: 1.2, yRel: 10, yJitter: 30, space: 4 },
        { kind: 'deadTree', dist: [20, 70], count: 6, k: 1.4, yRel: -2, space: 10 }],
      cloudCol: '#5a4a6a', balloons: 0, birds: 0, night: true, moon: { side: 0.2, h: 120, k: 6, col: '#f4e8c8' }, stars: 80,
      sky: { top: '#0a0a24', horizon: '#4a2a6a', sun: [0.45, 0.35, -0.6], clouds: 0.4, tint: '#c8c0ff' },
      fog: { color: '#2a1a40', start: 50, end: 480, max: 0.5 } }),
    icepalace: sky({ layers: [
        { kind: 'crystals', dist: [20, 70], count: 10, k: 3, yRel: -4, yJitter: 10, opt: { col: '#bfe8ff' }, space: 10 },
        { kind: 'iceberg', dist: [60, 200], count: 8, k: 2.4, yRel: -20, yJitter: 30, space: 24 }],
      cloudCol: '#dfe8ff', balloons: 0, birds: 0, weather: 'snow', stars: 120, night: true,
      sig: function (K, B, S, at) {
        var c = at.centre;
        for (var i = 0; i < 26; i++) B.parts.push({ t: 'box', p: [c[0] - 160 + i * 13, at.y + 90 + Math.sin(i * 0.6) * 16, c[2] - 300], s: [13, 46, 1], c: i % 3 ? '#3dffb0' : '#b26bff', m: 'neon', a: 0.2, noShadow: 1, set: 1 });
      },
      sky: { top: '#04102a', horizon: '#1a4a6a', sun: [0.3, 0.45, -0.7], clouds: 0.3, tint: '#d8f4ff' },
      fog: { color: '#1a3a5a', start: 60, end: 520, max: 0.42 } }),
    honeycomb: sky({ layers: [
        { kind: 'skyIsland', dist: [24, 80], count: 6, k: 1.5, yRel: -6, yJitter: 30, opt: { top: '#6ab84a', leaf: '#4aa83a' }, space: 18 },
        { kind: 'flowers', dist: [20, 60], count: 8, k: 4, yRel: -2, yJitter: 12, opt: { cols: ['#ffd23a', '#ff8ac8', '#ffffff'] }, space: 8 }],
      abyss: { col: '#1a64c8' }, fog: { color: '#d4e8fb', start: 90, end: 1500, max: 0.9 },
      sky: { top: '#2a8ae8', horizon: '#d8f4ff', sun: [0.5, 0.8, 0.3], clouds: 0.7, tint: '#fffae8' } }),
    gamenight: sky({ layers: [
        { kind: 'chessPiece', dist: [20, 70], count: 8, k: 1.6, yRel: -2, yJitter: 16, space: 10 },
        { kind: 'dice', dist: [20, 80], count: 6, k: 1.6, yRel: 0, yJitter: 30, space: 10 }],
      clouds: 10, balloons: 0,
      sky: { top: '#2a2a6a', horizon: '#f0a070', sun: [-0.4, 0.35, 0.5], clouds: 0.55, tint: '#fff0dc' },
      fog: { color: '#c89078', start: 70, end: 560, max: 0.42 } }),
    beanstalk: sky({ layers: [
        { kind: 'beanstalk', dist: [30, 70], count: 2, k: 1.4, yRel: -60, space: 30 },
        { kind: 'tower', dist: [80, 160], count: 2, k: 1.2, yRel: 0, opt: { h: 40, wall: '#a8a8b0' }, space: 30 }],
      clouds: 24, cloudY: -20, cloudSpread: 20 }),
    weatherworks: sky({ layers: [
        { kind: 'factory', dist: [40, 100], count: 2, k: 1.2, yRel: -4, opt: { wall: '#c8d8e8', smoke: false }, space: 40 }],
      clouds: 22, cloudY: -30, cloudSpread: 50, balloons: 4,
      sig: function (K, B, S, at) { K.rainbow(B, at.centre[0] + 40, at.y - 30, at.centre[2] - 180, -0.3, 3); },
      abyss: { col: '#2268c4' }, fog: { color: '#d4e8fb', start: 90, end: 1500, max: 0.9 },
      sky: { top: '#3a9ae8', horizon: '#f0f8ff', sun: [0.3, 0.9, 0.2], clouds: 0.9, tint: '#fffcf4' } })
  };
})(window);
