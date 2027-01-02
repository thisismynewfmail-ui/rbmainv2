/* The thumbnail studio's set builder: each map's diorama grown into a whole
   place, the way the key art's square was built -- for the camera, and all
   of what it sees.

   Two passes round the cast (director.js):

   ground (before the cast): the map's own ground carried out to the
   horizon, so there is no edge of the world to see; patches and paths
   breaking it up; the sea where the map is an island; the set's signature
   pieces (a recipe's ``sig``).

   world (after the camera is framed): backdrop layers that fill exactly the
   arc the lens sees -- a street's buildings flanking the frame, a town
   beyond, hills and mountains or a skyline or the open sea behind that,
   fading into the haze; dressing scattered over the ground the camera can
   see, in clusters, small things near the lens and tall things only
   behind the action or at the edges, never across the line between the
   camera and anybody in the cast; players in the background, out of
   focus, mid-round; the sky's own things (a moon, stars, clouds, balloons,
   birds); and the weather, falling between the camera and the action.

   A recipe (sets/<world>.js) says what this place is:
     ground  colour (and patches, path, studs, water: {y, col})
     layers  [{kind, dist: [near, far], count, k, wings, y, opt}] backdrop
     dress   [kinds] scattered over the ground, density
     crowd   how many background players
     sky     the set's sky (top, horizon, sun, clouds, tint)
     fog     {color, start, end, max}
     weather 'rain' | 'snow' | 'embers' | 'fireflies' | 'dust' | 'leaves' | 'sparkle'
     night   lit windows and lamps in the backdrop
     sig     function (K, B, S, at) for the hand-built signature pieces
     finish  the same, run last: everybody in place, the camera framed
     shot    this map's own direction (centre, skip, slots, camera, count,
             blast: Scene.direct); direct: function (S, shot, opts) in place
             of the world's altogether
     look    {worldLight, worldSaturation, aperture, cfg} for the render
     seed    any other number deals the cast and the dressing again
     abyss   {col, y}: open sky far below a course hung in the sky
     clouds, cloudY, cloudSpread, cloudK, cloudCol, balloons, birds, moon,
     stars   the sky's own things
     centre  where the action is; expansive: false for a tight interior;
     keepCamera to shoot from the set's own camera; exposure to lift an
     interior lit only by its own lamps (see tools/thumbstudio/README.md) */
(function (global) {
  'use strict';
  var K = global.SetKit, R = global.Rig;

  // -------------------------------------------------------------- the kinds
  /* every backdrop / dressing kind as (B, x, y, z, yaw, k, r, o) */
  var KINDS = {
    pine: function (B, x, y, z, yaw, k, r, o) { K.pine(B, x, y, z, k, r, o.cols); },
    conifer: function (B, x, y, z, yaw, k, r, o) { K.conifer(B, x, y, z, k, r, o.col, o.snow); },
    snowpine: function (B, x, y, z, yaw, k, r, o) { K.conifer(B, x, y, z, k, r, '#2a5a3a', true); },
    oak: function (B, x, y, z, yaw, k, r, o) { K.oak(B, x, y, z, k, r, o.col); },
    autumn: function (B, x, y, z, yaw, k, r) { K.autumnTree(B, x, y, z, k, r); },
    palm: function (B, x, y, z, yaw, k, r) { K.palm(B, x, y, z, k, r); },
    deadTree: function (B, x, y, z, yaw, k, r, o) { K.deadTree(B, x, y, z, k, r, o.col); },
    bush: function (B, x, y, z, yaw, k, r, o) { K.bush(B, x, y, z, k, r, o.col); },
    rock: function (B, x, y, z, yaw, k, r, o) { K.rock(B, x, y, z, k, r, o.col); },
    boulders: function (B, x, y, z, yaw, k, r, o) { K.boulders(B, x, y, z, k, r, o.col); },
    grass: function (B, x, y, z, yaw, k, r, o) { K.grass(B, x, y, z, k, r, o.col); },
    flowers: function (B, x, y, z, yaw, k, r, o) { K.flowers(B, x, y, z, k, r, o.cols); },
    reeds: function (B, x, y, z, yaw, k, r) { K.reeds(B, x, y, z, k, r); },
    cactus: function (B, x, y, z, yaw, k, r) { K.cactus(B, x, y, z, k, r); },
    mushroom: function (B, x, y, z, yaw, k, r, o) { K.mushroom(B, x, y, z, k, r, o.col, o.glow); },
    crystals: function (B, x, y, z, yaw, k, r, o) { K.crystals(B, x, y, z, k, r, o.col); },
    hill: function (B, x, y, z, yaw, k, r, o) { K.hill(B, x, y, z, k, o.col); },
    mountain: function (B, x, y, z, yaw, k, r, o) { K.mountain(B, x, y, z, k, o.col, o.snow); },
    mesa: function (B, x, y, z, yaw, k, r, o) { K.mesa(B, x, y, z, k, r, o.col); },
    dune: function (B, x, y, z, yaw, k, r, o) { K.dune(B, x, y, z, k, o.col); },
    cliff: function (B, x, y, z, yaw, k, r, o) { K.cliff(B, x, y, z, yaw, k, o.col, o.h); },
    iceberg: function (B, x, y, z, yaw, k, r) { K.iceberg(B, x, y, z, k, r); },
    townhouse: function (B, x, y, z, yaw, k, r, o) { K.townhouse(B, x, y, z, yaw, k, r, o); },
    tower: function (B, x, y, z, yaw, k, r, o) { K.tower(B, x, y, z, yaw, k, r, o); },
    church: function (B, x, y, z, yaw, k, r, o) { K.church(B, x, y, z, yaw, k, r, o.wall); },
    clockTower: function (B, x, y, z, yaw, k, r, o) { K.clockTower(B, x, y, z, yaw, k, o.wall); },
    streetlamp: function (B, x, y, z, yaw, k, r, o) { K.streetlamp(B, x, y, z, yaw, k, o.lit); },
    powerPole: function (B, x, y, z, yaw, k) { K.powerPole(B, x, y, z, yaw, k); },
    car: function (B, x, y, z, yaw, k, r, o) { K.car(B, x, y, z, yaw, k, r, o.col); },
    truck: function (B, x, y, z, yaw, k, r, o) { K.truck(B, x, y, z, yaw, k, r, o.col); },
    barricade: function (B, x, y, z, yaw, k) { K.barricade(B, x, y, z, yaw, k); },
    cone: function (B, x, y, z, yaw, k) { K.cone(B, x, y, z, k); },
    bench: function (B, x, y, z, yaw) { K.bench(B, x, y, z, yaw); },
    billboard: function (B, x, y, z, yaw, k, r, o) { K.billboard(B, x, y, z, yaw, k, o.text, o.bg, o.fg); },
    falseFront: function (B, x, y, z, yaw, k, r, o) { K.falseFront(B, x, y, z, yaw, k, r, o); },
    windmill: function (B, x, y, z, yaw, k) { K.windmill(B, x, y, z, yaw, k); },
    waterTower: function (B, x, y, z, yaw, k) { K.waterTower(B, x, y, z, k); },
    wagon: function (B, x, y, z, yaw, k) { K.wagon(B, x, y, z, yaw, k); },
    hay: function (B, x, y, z, yaw, k) { K.hayBale(B, x, y, z, yaw, k); },
    barrel: function (B, x, y, z, yaw, k, r, o) { K.barrel(B, x, y, z, k, r, o.col); },
    crate: function (B, x, y, z, yaw, k, r, o) { K.crate(B, x, y, z, k, r, o.col); },
    crates: function (B, x, y, z, yaw, k, r, o) { K.crates(B, x, y, z, k, r, o.col); },
    tumbleweed: function (B, x, y, z, yaw, k, r) { K.tumbleweed(B, x, y, z, k, r); },
    signal: function (B, x, y, z, yaw, k, r, o) { K.signal(B, x, y, z, yaw, k, o.col); },
    factory: function (B, x, y, z, yaw, k, r, o) {
      var stacks = K.factory(B, x, y, z, yaw, k, r, o);
      if (o.smoke !== false) stacks.forEach(function (p) { smokeColumn(B.parts, p, k, r); });
    },
    silo: function (B, x, y, z, yaw, k, r, o) { K.silo(B, x, y, z, k, o.col); },
    tank: function (B, x, y, z, yaw, k, r, o) { K.tank(B, x, y, z, k, o.col); },
    derrick: function (B, x, y, z, yaw, k) { K.derrick(B, x, y, z, k); },
    crane: function (B, x, y, z, yaw, k) { K.crane(B, x, y, z, yaw, k); },
    containers: function (B, x, y, z, yaw, k, r) { K.containers(B, x, y, z, yaw, k, r); },
    galleon: function (B, x, y, z, yaw, k, r, o) { K.galleon(B, x, y, z, yaw, k, r, o); },
    rowboat: function (B, x, y, z, yaw, k, r, o) { K.rowboat(B, x, y, z, yaw, k, o.col); },
    lighthouse: function (B, x, y, z, yaw, k, r, o) { K.lighthouse(B, x, y, z, k, o.lit); },
    island: function (B, x, y, z, yaw, k, r, o) { K.island(B, x, y, z, k, r, o); },
    seaStack: function (B, x, y, z, yaw, k, r, o) { K.seaStack(B, x, y, z, k, r, o.col); },
    cannon: function (B, x, y, z, yaw, k) { K.cannon(B, x, y, z, yaw, k); },
    chest: function (B, x, y, z, yaw, k) { K.chest(B, x, y, z, yaw, k, true); },
    skyIsland: function (B, x, y, z, yaw, k, r, o) { K.skyIsland(B, x, y, z, k, r, o); },
    cloud: function (B, x, y, z, yaw, k, r, o) { K.cloud(B, x, y, z, k, r, o.col); },
    balloon: function (B, x, y, z, yaw, k, r) { K.balloon(B, x, y, z, k, r); },
    airship: function (B, x, y, z, yaw, k, r, o) { K.airship(B, x, y, z, yaw, k, o.col); },
    tent: function (B, x, y, z, yaw, k, r, o) { K.tent(B, x, y, z, k, r, o.cols); },
    stall: function (B, x, y, z, yaw, k, r, o) { K.stall(B, x, y, z, yaw, k, r, o.cols); },
    ferris: function (B, x, y, z, yaw, k) { K.ferris(B, x, y, z, yaw, k); },
    torch: function (B, x, y, z, yaw, k) { K.torch(B, x, y, z, k); },
    campfire: function (B, x, y, z, yaw, k) { K.campfire(B, x, y, z, k); },
    lantern: function (B, x, y, z, yaw, k, r, o) { K.lantern(B, x, y + 4 * k, z, k, o.col); },
    grave: function (B, x, y, z, yaw, k, r) { K.grave(B, x, y, z, yaw, k, r); },
    pumpkin: function (B, x, y, z, yaw, k, r, o) { K.pumpkin(B, x, y, z, k, r, o.lit); },
    crater: function (B, x, y, z, yaw, k, r, o) { K.crater(B, x, y, z, k, o.col); },
    dome: function (B, x, y, z, yaw, k, r, o) { K.dome(B, x, y, z, k, o.lit); },
    antenna: function (B, x, y, z, yaw, k) { K.antenna(B, x, y, z, yaw, k); },
    pagoda: function (B, x, y, z, yaw, k, r, o) { K.pagoda(B, x, y, z, yaw, k, r, o.col); },
    columnRuin: function (B, x, y, z, yaw, k, r, o) { K.columnRuin(B, x, y, z, k, r, o.col); },
    pyramid: function (B, x, y, z, yaw, k, r, o) { K.stepPyramid(B, x, y, z, yaw, k, o.col); },
    blueHouse: function (B, x, y, z, yaw, k, r) { K.blueHouse(B, x, y, z, yaw, k, r); },
    snowman: function (B, x, y, z, yaw, k) { K.snowman(B, x, y, z, k); },
    drift: function (B, x, y, z, yaw, k) { K.snowDrift(B, x, y, z, k); },
    lilypad: function (B, x, y, z, yaw, k, r) { K.lilypad(B, x, y, z, k, r); },
    plant: function (B, x, y, z, yaw, k, r) { K.plant(B, x, y, z, k, r); },
    floorLamp: function (B, x, y, z, yaw, k) { K.floorLamp(B, x, y, z, k, true); },
    armchair: function (B, x, y, z, yaw, k, r, o) { K.armchair(B, x, y, z, yaw, k, o.col); },
    sofa: function (B, x, y, z, yaw, k, r, o) { K.sofa(B, x, y, z, yaw, k, o.col); },
    bookshelf: function (B, x, y, z, yaw, k, r) { K.bookshelf(B, x, y, z, yaw, k, r); },
    shelves: function (B, x, y, z, yaw, k, r) { K.shelfGoods(B, x, y, z, yaw, 8, r); },
    columns: function (B, x, y, z, yaw, k, r, o) { K.columns(B, x, y, z, yaw, o.n || 4, o.gap || 7, o.h || 14, o.col); },
    lollipop: function (B, x, y, z, yaw, k, r) {
      B.at(x, y, z, yaw, k);
      B.add('cyl', 0, 5, 0, 0.5, 10, 0.5, '#f4f4f4');
      B.add('cyl', 0, 11, 0, 6, 1.2, 6, K.pick(r, ['#ff4a8a', '#7ad8ff', '#ffd23a', '#7dff9a']), { r: [Math.PI / 2, 0, 0] });
    },
    gumdrop: function (B, x, y, z, yaw, k, r) { B.at(x, y, z, yaw, k); B.add('hemi', 0, 0, 0, 3, 2.6, 3, K.pick(r, ['#ff4a8a', '#ffd23a', '#7dff9a', '#b26bff']), { a: 0.9, m: 'glass' }); },
    gear: function (B, x, y, z, yaw, k, r, o) {
      B.at(x, y, z, yaw, k);
      var col = o.col || '#b8902a';
      B.add('cyl', 0, 0, 0, 12, 1.4, 12, col, { m: 'metal', r: [Math.PI / 2, 0, 0] });
      for (var i = 0; i < 12; i++) { var a = i / 12 * Math.PI * 2; B.add('box', Math.sin(a) * 6.6, Math.cos(a) * 6.6, 0, 1.6, 2.2, 1.4, col, { m: 'metal', r: [0, 0, -a] }); }
      B.add('cyl', 0, 0, 0, 3, 1.8, 3, K.shade(col, -0.3), { m: 'metal', r: [Math.PI / 2, 0, 0] });
    },
    chessPiece: function (B, x, y, z, yaw, k, r) {
      B.at(x, y, z, yaw, k);
      var col = r() < 0.5 ? '#f4efe4' : '#2a2a30';
      B.add('cyl', 0, 0.6, 0, 4, 1.2, 4, col); B.add('cone', 0, 4, 0, 2.6, 6, 2.6, col); B.add('sph', 0, 7.6, 0, 2.4, 2.4, 2.4, col);
    },
    dice: function (B, x, y, z, yaw, k, r) { B.at(x, y, z, r() * 6, k); B.add('rbox', 0, 2, 0, 4, 4, 4, '#f4f4f4', { r: [0.3, 0, 0.2] }); },
    beanstalk: function (B, x, y, z, yaw, k) {
      B.at(x, y, z, yaw, k);
      for (var i = 0; i < 10; i++) {
        B.add('cyl', Math.sin(i * 0.7) * 3, i * 9 + 4.5, Math.cos(i * 0.7) * 3, 3, 10, 3, '#3a8a2a', { r: [Math.cos(i * 0.7) * 0.3, 0, -Math.sin(i * 0.7) * 0.3] });
        B.add('leaf', Math.sin(i * 0.7) * 3 + 4, i * 9 + 5, Math.cos(i * 0.7) * 3, 7, 1, 4, '#4aa83a', { r: [0, i, 0.3] });
      }
    },
    bat: function (B, x, y, z, yaw, k) { B.at(x, y, z, yaw, k); B.add('bat', 0, 0, 0, 3, 1.4, 0.4, '#1a1420', { noShadow: 1 }); },
    note: function (B, x, y, z, yaw, k, r) {
      B.at(x, y, z, yaw, k);
      var col = K.pick(r, ['#ff6ad5', '#7ad8ff', '#ffd23a']);
      B.add('sph', 0, 0, 0, 2.4, 1.8, 1, col, { m: 'neon', glow: 0.4 }); B.add('box', 1.1, 3, 0, 0.4, 6, 0.4, col, { m: 'neon', glow: 0.4 });
    },
    fence: function (B, x, y, z, yaw, k, r, o) { K.fence(B, x, y, z, yaw + Math.PI / 2, 10 * k, { col: o.fenceCol || '#efe6d6', k: 1 }); },
    pipes: function (B, x, y, z, yaw, k) { K.pipes(B, x, y, z, yaw, 30, k); },
    rug: function (B, x, y, z, yaw, k, r, o) { K.rug(B, x, y, z, yaw, 8 * k, 6 * k, o.col, o.col2); },
    table: function (B, x, y, z, yaw, k, r, o) { K.table(B, x, y, z, yaw, 5 * k, 3 * k, 2.6, o.tableCol, o.cloth); },
    chair: function (B, x, y, z, yaw, k, r, o) { K.chair(B, x, y, z, yaw, o.chairCol); }
  };
  // how tall each kind stands (so tall things never stand between the lens
  // and the cast, and the near ground only gets small things)
  var TALL = { pine: 9, conifer: 10, snowpine: 10, oak: 10, autumn: 10, palm: 11, deadTree: 7, cactus: 6, mushroom: 4,
               townhouse: 12, tower: 40, church: 24, clockTower: 30, streetlamp: 8, powerPole: 13, truck: 6, billboard: 14,
               falseFront: 12, windmill: 17, waterTower: 18, wagon: 6, factory: 30, silo: 20, tank: 9, derrick: 18,
               crane: 30, containers: 8, galleon: 30, lighthouse: 22, seaStack: 15, ferris: 38, tent: 12, stall: 7,
               pagoda: 28, columnRuin: 12, pyramid: 22, blueHouse: 10, dome: 7, antenna: 12, signal: 9, balloon: 16,
               bookshelf: 8, shelves: 6, columns: 14, crystals: 5, iceberg: 10, mesa: 24, mountain: 36, hill: 10,
               cliff: 24, island: 8, skyIsland: 8, cloud: 6, airship: 10 };
  K.KINDS = KINDS;

  function smokeColumn(parts, p, k, r) {
    for (var i = 0; i < 7; i++) {
      var s = (2.4 + i * 1.1) * k;
      parts.push({ t: 'sph', p: [p[0] + i * 1.2 * k + (r() - 0.5) * k, p[1] + i * 2.4 * k, p[2] + (r() - 0.5) * k],
                   s: [s, s * 0.8, s], c: i % 2 ? '#8a8a8e' : '#a8a8ac', a: 0.5 - i * 0.05, noShadow: 1, set: 1 });
    }
  }

  // -------------------------------------------------------------- geometry
  function lowestBase(S) {
    // the set's base: the biggest flat thing at the bottom of it
    var best = null, bestA = 0;
    S.env.parts.forEach(function (q) {
      if (!q.p || !q.s || q.set) return;
      if (q.t !== 'box' && q.t !== 'rbox' && q.t !== 'cyl') return;
      var r = q.r || [0, 0, 0];
      if (Math.abs(r[0]) > 0.05 || Math.abs(r[2]) > 0.05) return;
      var area = Math.abs(q.s[0] * q.s[2]);
      if (area > bestA && Math.abs(q.s[1]) < Math.min(Math.abs(q.s[0]), Math.abs(q.s[2]))) { bestA = area; best = q; }
    });
    if (!best) return { y: 0, col: '#5aa84f', centre: [0, 0, 0], half: [40, 40], st: 1 };
    return { y: best.p[1] + Math.abs(best.s[1]) / 2, col: best.c, st: best.st, centre: best.p.slice(),
             half: [Math.abs(best.s[0]) / 2, Math.abs(best.s[2]) / 2], part: best };
  }

  /* where the ray through (u, v) of the frame meets the plane y = gy */
  function groundAt(S, u, v, gy) {
    var cam = S.camera, M = GLX.mat;
    var view = M.lookAt(new Float32Array(16), cam.eye, cam.target, [0, 1, 0]);
    var proj = M.perspective(new Float32Array(16), cam.fov * Math.PI / 180, 16 / 9, 0.5, 2000);
    if (cam.shiftY) proj[9] += cam.shiftY;
    var vp = M.multiply(new Float32Array(16), proj, view), inv = M.invert(new Float32Array(16), vp);
    function unproj(x, y, z) {
      var o = [0, 0, 0, 0];
      for (var row = 0; row < 4; row++) o[row] = inv[row] * x + inv[4 + row] * y + inv[8 + row] * z + inv[12 + row];
      return [o[0] / o[3], o[1] / o[3], o[2] / o[3]];
    }
    var nx = u * 2 - 1, ny = 1 - v * 2;
    var a = unproj(nx, ny, -1), b = unproj(nx, ny, 1);
    var d = R.sub(b, a);
    if (Math.abs(d[1]) < 1e-6) return null;
    var t = (gy - a[1]) / d[1];
    if (t < 0) return null;
    return R.add(a, R.scale(d, t));
  }

  function addSolids(S, from) {
    // what was just built counts for floors, room and sight lines from now on
    var fresh = S.env.parts.slice(from);
    global.Shoot.solidsOf(fresh).forEach(function (b) { S.solids.push(b); });
    global.Shoot.volumesOf(fresh).forEach(function (b) { S.volumes.push(b); });
  }

  /* whether a box (lo, hi) stands between the lens and anybody in the cast */
  function blocksCast(S, lo, hi) {
    var eye = S.camera.eye;
    return S.people.some(function (o) {
      if (!o.key) return false;
      var targets = [o.parts.headCentre || R.add(o.at, [0, 4.6, 0]), R.add(o.at, [0, 2, 0])];
      return targets.some(function (p) {
        var d = R.sub(p, eye), L = R.len3(d), u = R.scale(d, 1 / L), t0 = 0, t1 = L;
        for (var k = 0; k < 3; k++) {
          if (Math.abs(u[k]) < 1e-6) { if (eye[k] < lo[k] || eye[k] > hi[k]) return false; continue; }
          var ta = (lo[k] - eye[k]) / u[k], tb = (hi[k] - eye[k]) / u[k];
          if (ta > tb) { var t = ta; ta = tb; tb = t; }
          t0 = Math.max(t0, ta); t1 = Math.min(t1, tb);
          if (t0 > t1) return false;
        }
        return true;
      });
    });
  }

  function partsBounds(list) {
    var lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    list.forEach(function (q) {
      for (var k = 0; k < 3; k++) {
        var e = Math.max(Math.abs(q.s[0]), Math.abs(q.s[1]), Math.abs(q.s[2])) * 0.5;
        lo[k] = Math.min(lo[k], q.p[k] - e); hi[k] = Math.max(hi[k], q.p[k] + e);
      }
    });
    return { lo: lo, hi: hi };
  }

  // -------------------------------------------------------------- pass 1
  /* The ground, out to the horizon (and the sea), patches, paths, and the
     recipe's signature pieces -- before the cast is placed, so they count. */
  function ground(S, rc) {
    var base = lowestBase(S);
    S.base = base;
    var gy = rc.groundY !== undefined ? rc.groundY : base.y;
    var c = S.camera.target;
    var r = K.rng(S.seed || 1);
    var parts = S.env.parts, from = parts.length;
    if (rc.water) {
      K.water(parts, c[0], rc.water.y !== undefined ? rc.water.y : gy - 0.6, c[2], 2400, 2400, rc.water.col || '#2a7ab8', rc.water);
    }
    // the land, out to the horizon -- unless the map is at sea (its water
    // carries out instead) or hung in the sky (ground: false).  A hair under
    // the set's own floor, so the two never fight
    if (rc.ground !== false && !rc.water) {
      var col = rc.ground || base.col || '#5aa84f';
      parts.push({ t: 'box', p: [c[0], gy - 0.62, c[2]], s: [2400, 1, 2400], c: col, st: rc.studs === false ? 0 : (base.st ? 1 : 0), set: 1,
                   gy: gy });
      // patches and paths break the plain of it up
      var B = new K.Builder(parts);
      (rc.patches || [K.shade(col, -0.1), K.shade(col, 0.08)]).forEach(function (pc, i) {
        for (var n = 0; n < 10; n++) {
          var a = r() * Math.PI * 2, d = 30 + r() * 260;
          B.at(c[0] + Math.sin(a) * d, gy - 0.07, c[2] + Math.cos(a) * d, r() * 3, 1);
          B.add('cyl', 0, 0, 0, 20 + r() * 50, 0.04, 14 + r() * 30, pc);
        }
      });
    }
    if (rc.sig) rc.sig(K, new K.Builder(parts), S, { centre: (S.heroCentre || c).slice(), y: gy, base: base, r: r });
    addSolids(S, from);
    // a sky course's depths: open sky far below, lit from within so it stays
    // a deep blue under the haze instead of the pale horizon (not a floor:
    // nothing stands on it, so it is left out of the solids)
    if (rc.abyss) {
      var ab = rc.abyss === true ? {} : rc.abyss;
      parts.push({ t: 'box', p: [c[0], gy + (ab.y === undefined ? -240 : ab.y), c[2]], s: [4000, 1, 4000],
                   c: ab.col || '#1d5fc0', m: 'neon', noShadow: 1, set: 1 });
    }
    return gy;
  }

  // -------------------------------------------------------------- pass 2
  function world(S, rc) {
    var r = K.rng((S.seed || 1) + 77);
    var parts = S.env.parts, from = parts.length;
    var B = new K.Builder(parts);
    var cam = S.camera;
    var gy = S.groundY !== undefined ? S.groundY : (S.base ? S.base.y : 0);
    var centre = S.heroCentre || cam.target;
    var eye = cam.eye;
    var look = R.norm([cam.target[0] - eye[0], 0, cam.target[2] - eye[2]]);
    var az = Math.atan2(look[0], look[2]);
    var hfov = 2 * Math.atan(Math.tan(cam.fov * Math.PI / 360) * 16 / 9);
    var dC = Math.hypot(centre[0] - eye[0], centre[2] - eye[2]);
    var placed = [];
    function free(x, z, rad) {
      for (var i = 0; i < placed.length; i++) if (Math.hypot(placed[i][0] - x, placed[i][1] - z) < placed[i][2] + rad) return false;
      return true;
    }
    function build(kind, x, y, z, yaw, k, opt) {
      var fn = KINDS[kind];
      if (!fn) { console.log('! no kind ' + kind); return; }
      var before = parts.length;
      fn(B, x, y, z, yaw, k, r, opt || {});
      return parts.slice(before);
    }
    // ---- the backdrop: layer by layer, across exactly what the lens sees
    (rc.layers || []).forEach(function (L) {
      var n = L.count || 6, opt = Object.assign({ lit: rc.night ? 0.55 : 0 }, L.opt || {}, L.col ? { col: L.col } : {});
      var span = hfov + (L.wings ? 0 : 0.5);
      for (var j = 0; j < n; j++) {
        for (var tries = 0; tries < 4; tries++) {
          var t = (j + 0.5 + (r() - 0.5) * (0.7 + tries * 0.2)) / n;
          var a = az - span / 2 + span * Math.max(0, Math.min(1, t));
          var dist = dC + (L.dist[0] + r() * (L.dist[1] - L.dist[0]));
          if (L.wings) {
            // flanking the frame: nearer, half out of it at its sides
            var side = j % 2 ? 1 : -1;
            a = az + side * (hfov / 2 + 0.02 + r() * 0.12);
            dist = dC * (0.75 + r() * 0.5) + L.dist[0] * 0.3;
          }
          var x = eye[0] + Math.sin(a) * dist, z = eye[2] + Math.cos(a) * dist;
          var k = (L.k || 1) * (L.grow ? 1 + (dist - dC) / 140 : 1) * (0.85 + r() * 0.3) * (L.wings ? 0.85 : 1);
          var rad = (L.space || 8) * k;
          if (!free(x, z, rad)) continue;
          var y = L.y !== undefined ? L.y : gy + (L.yRel || 0) + (L.yJitter ? (r() - 0.5) * L.yJitter : 0);
          if (L.onFloor) { var fy = S.floor(x, z, y + 30, 40); if (fy !== null) y = fy; }
          var yaw = Math.atan2(eye[0] - x, eye[2] - z) + (L.turn || 0) + (r() - 0.5) * (L.jitter === undefined ? 0.4 : L.jitter);
          var made = build(L.kind, x, y, z, yaw, k, opt);
          if (made && made.length) {
            var bb = partsBounds(made);
            if (blocksCast(S, bb.lo, bb.hi)) { parts.splice(parts.length - made.length, made.length); continue; }
          }
          placed.push([x, z, rad]);
          break;
        }
      }
    });
    // ---- dressing: over the ground the camera sees
    var kinds = rc.dress || [];
    if (kinds.length) {
      var density = rc.density === undefined ? 1 : rc.density;
      for (var gv = 0.38; gv <= 1.0; gv += 0.045) {
        for (var gu = 0.0; gu <= 1.0; gu += 0.045) {
          if (r() > 0.34 * density) continue;
          var p = groundAt(S, gu + (r() - 0.5) * 0.04, gv + (r() - 0.5) * 0.04, gy);
          if (!p) continue;
          var dEye = Math.hypot(p[0] - eye[0], p[2] - eye[2]);
          if (dEye > dC + 160) continue;
          // keep the action clear
          var nearCast = S.people.some(function (o) { return o.key && Math.hypot(o.at[0] - p[0], o.at[2] - p[2]) < 5.5; });
          if (nearCast) continue;
          var kind = K.pick(r, kinds);
          var tall = TALL[kind] || 2.5;
          var behind = dEye > dC + 4;
          var edge = gu < 0.14 || gu > 0.86;
          if (tall > 4 && !behind && !edge) continue;
          var fy = S.floor(p[0], p[2], gy + 0.5, 1);
          if (fy === null || Math.abs(fy - gy) > 0.6) continue;   // only on open ground
          var k = (rc.dressK || 1) * (0.75 + r() * 0.5);
          if (!free(p[0], p[2], 2.2 * k)) continue;
          if (!S.room([p[0], gy, p[2]], 1.4 * k, Math.min(tall, 6))) continue;
          var made = build(kind, p[0], gy, p[2], r() * 6.28, k, rc.dressOpt || {});
          if (made && made.length) {
            var bb = partsBounds(made);
            if (blocksCast(S, bb.lo, bb.hi)) { parts.splice(parts.length - made.length, made.length); continue; }
          }
          placed.push([p[0], p[2], 2.2 * k]);
        }
      }
    }
    // ---- players further off, mid-round, out of focus: the world's own
    // (each world's direction says how they dress and what they carry)
    var crowd = rc.crowd === undefined ? 3 : rc.crowd;
    var cw = S.crowdSpec;
    for (var cn = 0, tries = 0; cw && cn < crowd && tries < 60; tries++) {
      var cu = 0.12 + r() * 0.76, cv = 0.36 + r() * 0.22;
      var cp = groundAt(S, cu, cv, gy);
      if (!cp) continue;
      var de = Math.hypot(cp[0] - eye[0], cp[2] - eye[2]);
      if (de < dC + 10 || de > dC + 70) continue;
      var cfy = S.floor(cp[0], cp[2], gy + 0.5, 1);
      if (cfy === null || Math.abs(cfy - gy) > 0.6 || !S.room([cp[0], gy, cp[2]], 1.2, 5)) continue;
      if (!free(cp[0], cp[2], 2)) continue;
      var role = cw(S, [cp[0], gy, cp[2]], cn, r);
      if (!role) continue;
      role.key = false;
      role.pet = null;
      S.actor(role);
      placed.push([cp[0], cp[2], 2]);
      cn++;
    }
    // ---- the sky's own things
    if (rc.moon) K.moon(B, eye[0] + Math.sin(az + (rc.moon.side || 0.25)) * 900, gy + (rc.moon.h || 260), eye[2] + Math.cos(az + (rc.moon.side || 0.25)) * 900, rc.moon.k || 6, rc.moon.col);
    if (rc.stars) K.stars(parts, [eye[0] + look[0] * 400, gy, eye[2] + look[2] * 400], 900, rc.stars, r, rc.starCol);
    if (rc.clouds) {
      for (var cl = 0; cl < rc.clouds; cl++) {
        var ca = az + (r() - 0.5) * (hfov + 0.4), cd = dC + 120 + r() * 380;
        var cy = gy + (rc.cloudY === undefined ? 60 : rc.cloudY) + r() * (rc.cloudSpread === undefined ? 60 : rc.cloudSpread);
        K.cloud(B, eye[0] + Math.sin(ca) * cd, cy, eye[2] + Math.cos(ca) * cd, (rc.cloudK || 3) * (0.7 + r() * 0.8), r, rc.cloudCol);
      }
    }
    if (rc.balloons) {
      for (var bl = 0; bl < rc.balloons; bl++) {
        var ba = az + (r() - 0.5) * hfov, bd = dC + 60 + r() * 220;
        K.balloon(B, eye[0] + Math.sin(ba) * bd, gy + 30 + r() * 60, eye[2] + Math.cos(ba) * bd, 1.4 + r(), r);
      }
    }
    if (rc.birds) {
      for (var bi = 0; bi < rc.birds; bi++) {
        var bA = az + (r() - 0.5) * hfov * 0.8, bD = dC + 20 + r() * 80;
        var bp = [eye[0] + Math.sin(bA) * bD, gy + 18 + r() * 25, eye[2] + Math.cos(bA) * bD];
        parts.push({ t: 'chevron', p: bp, s: [1.6, 0.6, 0.4], c: rc.birdCol || '#2a2a30', r: [0, bA, 0], noShadow: 1, set: 1 });
      }
    }
    addSolids(S, from);
    // ---- weather, between the lens and the action
    if (rc.weather) weather(S, rc.weather, r, gy);
  }

  /* The recipe's finishing touches, with everybody in place and the camera
     framed: whatever has to know where the faces are (S.blastSpot,
     S.clearOf, S.inFrame), one more thing in the sky. */
  function finish(S, rc) {
    rc.finish(K, new K.Builder(S.env.parts), S,
              { centre: (S.heroCentre || S.camera.target).slice(), y: S.groundY, base: S.base, r: K.rng((S.seed || 1) + 155) });
  }

  function weather(S, kind, r, gy) {
    var cam = S.camera, eye = cam.eye;
    var fwd = R.norm(R.sub(cam.target, eye));
    var right = R.norm(R.cross(fwd, [0, 1, 0])), up = R.cross(right, fwd);
    var tanV = Math.tan(cam.fov * Math.PI / 360), tanH = tanV * 16 / 9;
    var n = { rain: 170, snow: 170, embers: 80, fireflies: 60, dust: 36, leaves: 50, sparkle: 40, ash: 100 }[kind] || 0;
    for (var i = 0; i < n; i++) {
      var d = 8 + r() * 70;
      var x = (r() * 2 - 1) * tanH * d, y = (r() * 2 - 1) * tanV * d;
      var p = R.add(eye, R.add(R.scale(fwd, d), R.add(R.scale(right, x), R.scale(up, y))));
      if (p[1] < gy + 0.2) continue;
      var q;
      if (kind === 'rain') q = { t: 'box', p: p, s: [0.035, 1.8, 0.035], c: '#dfe8ff', a: 0.18, r: [0.16, 0, 0.1] };
      else if (kind === 'snow') { var s = 0.18 + r() * 0.24; q = { t: 'sph', p: p, s: [s, s, s], c: '#ffffff', a: 0.85 }; }
      else if (kind === 'ash') { var s2 = 0.18 + r() * 0.2; q = { t: 'sph', p: p, s: [s2, s2, s2], c: '#c8c0b8', a: 0.7 }; }
      else if (kind === 'embers') { var e = 0.16 + r() * 0.18; q = { t: 'sph', p: p, s: [e, e, e], c: r() < 0.5 ? '#ff8c1a' : '#ffd24a', m: 'neon', glow: 1.4 }; }
      else if (kind === 'fireflies') { var f = 0.18 + r() * 0.14; q = { t: 'sph', p: p, s: [f, f, f], c: '#e8ff7a', m: 'neon', glow: 1.6 }; }
      else if (kind === 'dust') { var u = 1.5 + r() * 2.5; q = { t: 'sph', p: [p[0], gy + 0.5 + r() * 2, p[2]], s: [u, u * 0.5, u], c: '#e0c8a0', a: 0.22 }; }
      else if (kind === 'leaves') q = { t: 'leaf', p: p, s: [0.6, 0.6, 0.2], c: K.pick(r, ['#d8641e', '#e8a030', '#b83a1e']), r: [r() * 6, r() * 6, r() * 6] };
      else if (kind === 'sparkle') { var g = 0.3 + r() * 0.3; q = { t: 'star', p: p, s: [g, g, g * 0.3], c: K.pick(r, ['#fff3b0', '#ffd6f0', '#bfe8ff']), m: 'neon', glow: 1, r: [0, r() * 6, 0] }; }
      if (!q) continue;
      q.noShadow = 1; q.layer = 1; q.rim = 0; q.set = 1;
      S.fx.push(q);
    }
  }

  global.SetExpand = { ground: ground, world: world, finish: finish, groundAt: groundAt, lowestBase: lowestBase, KINDS: KINDS, TALL: TALL };
})(window);
