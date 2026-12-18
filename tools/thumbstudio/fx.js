/* The thumbnail studio's effects: the round caught mid-moment.

   Each is the game's own effect, frozen: the tracer a shot leaves (the
   game's pale gold streak, client.js), the muzzle's flame, the sparks and
   puff where it lands, an explosion's fireball, smoke and shock ring
   (particles.js), a rocket in flight with its smoke behind it, Sky Sprint's
   lasers, a cannonball's arc, confetti, glitter, coins, dust kicked up by a
   sprint.  Built from the engine's own meshes; lit from within (neon, and a
   little extra glow where something is white-hot) so they bloom, and kept
   out of the world's dimming so they read.  None of them throws a shadow. */
(function (global) {
  'use strict';
  var R = global.Rig;
  var add = R.add, sub = R.sub, scale = R.scale, norm = R.norm, cross = R.cross;

  function rng(seed) {
    var s = (seed >>> 0) || 1;
    return function () {
      s = (s + 0x6D2B79F5) >>> 0;
      var t = s;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function fx(part) {
    part.layer = 1; part.rim = 0; part.noShadow = true;
    return part;
  }
  /* the pitch and yaw that turn +z onto ``d`` */
  function orient(d) {
    d = norm(d);
    return [-Math.asin(Math.max(-1, Math.min(1, d[1]))), Math.atan2(d[0], d[2]), 0];
  }
  /* a box from ``a`` to ``b``, ``w`` thick */
  function segment(a, b, w, c, extra) {
    var d = sub(b, a), l = R.len3(d);
    var q = fx({ t: 'box', p: scale(add(a, b), 0.5), s: [w, w, l], c: c, r: orient(d) });
    if (extra) Object.keys(extra).forEach(function (k) { q[k] = extra[k]; });
    return q;
  }
  function randUnit(r) {
    var u = r() * 2 - 1, th = r() * Math.PI * 2, s = Math.sqrt(1 - u * u);
    return [Math.cos(th) * s, u, Math.sin(th) * s];
  }
  /* a direction within ``spread`` of ``axis`` */
  function cone(axis, spread, r) {
    axis = norm(axis);
    var t = Math.abs(axis[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0];
    var u = norm(cross(t, axis)), v = cross(axis, u);
    var a = r() * Math.PI * 2, k = Math.tan(spread * Math.sqrt(r()));
    return norm(add(axis, add(scale(u, Math.cos(a) * k), scale(v, Math.sin(a) * k))));
  }

  var FX = {};

  /* A shot in flight: the streak from just past the muzzle toward where it
     lands -- the game's own pale gold, or the world's (a popper's yellow, a
     musket's cream). */
  FX.tracer = function (from, to, opt) {
    opt = opt || {};
    var c = opt.color || '#ffed99';
    var d = sub(to, from), L = R.len3(d), u = norm(d);
    var a = add(from, scale(u, Math.min(L * 0.12, 1.4)));
    var b = add(from, scale(u, L * (opt.reach || 0.86)));
    var w = opt.width || 0.13;
    return [
      segment(a, b, w, c, { m: 'neon', glow: 0.6 }),
      segment(add(a, scale(u, L * 0.25)), b, w * 3.2, c, { m: 'neon', a: 0.2 })
    ];
  };

  /* The muzzle's flame: a bright core, a cone of flame forward, sparks. */
  FX.muzzle = function (at, dir, opt) {
    opt = opt || {};
    var k = opt.size || 1, r = rng(opt.seed || 7), u = norm(dir);
    var out = [
      fx({ t: 'sph', p: add(at, scale(u, 0.2 * k)), s: [0.75 * k, 0.75 * k, 0.75 * k], c: '#fff6d0', m: 'neon', glow: 2.2 }),
      fx({ t: 'cone', p: add(at, scale(u, 0.75 * k)), s: [0.8 * k, 1.5 * k, 0.8 * k], c: '#ffb347', m: 'neon', glow: 1.2,
           r: R.matrixEuler(R.mul(R.eulerMatrix(orient(u)), R.rot(0, Math.PI / 2, 0))), a: 0.9 }),
      fx({ t: 'cone', p: add(at, scale(u, 0.55 * k)), s: [0.45 * k, 0.9 * k, 0.45 * k], c: '#fff3b0', m: 'neon', glow: 2,
           r: R.matrixEuler(R.mul(R.eulerMatrix(orient(u)), R.rot(0, Math.PI / 2, 0))) })
    ];
    for (var i = 0; i < 5; i++) {
      var d = cone(u, 0.7, r), l = (0.5 + r() * 0.7) * k;
      var a = add(at, scale(u, 0.3 * k));
      out.push(segment(a, add(a, scale(d, l)), 0.07 * k, i % 2 ? '#ff6b1a' : '#ffd24a', { m: 'neon', glow: 1 }));
    }
    return out;
  };

  /* Where a shot lands: sparks off the surface and a puff of dust. */
  FX.impact = function (at, normal, opt) {
    opt = opt || {};
    var k = opt.size || 1, r = rng(opt.seed || 11), n = norm(normal || [0, 1, 0]);
    var out = [fx({ t: 'sph', p: add(at, scale(n, 0.3 * k)), s: [1.1 * k, 0.9 * k, 1.1 * k], c: opt.puff || '#e8e8e8', a: 0.55 }),
               fx({ t: 'sph', p: at, s: [0.42 * k, 0.42 * k, 0.42 * k], c: '#fff3c0', m: 'neon', glow: 1.6 })];
    for (var i = 0; i < 8; i++) {
      var d = cone(n, 1.1, r), l = (0.5 + r() * 0.9) * k;
      out.push(segment(add(at, scale(d, 0.15)), add(at, scale(d, l)), 0.06 * k, i % 3 ? '#ffe08a' : '#c8cbcd', { m: 'neon' }));
    }
    return out;
  };

  /* An explosion at its height: a white-hot heart, the fireball rolling out
     round it, dark smoke climbing off the top, a shock ring along the ground,
     debris and embers thrown clear, sparks streaking out. */
  FX.explosion = function (at, opt) {
    opt = opt || {};
    var rad = opt.radius || 4, r = rng(opt.seed || 3), out = [];
    var ground = opt.ground === undefined ? at[1] - rad * 0.4 : opt.ground;
    out.push(fx({ t: 'sph', p: at, s: [rad * 0.9, rad * 0.85, rad * 0.9], c: '#fffbe8', m: 'neon', glow: 3 }));
    var fire = ['#ffd24a', '#ffb347', '#ff8c1a', '#ff6b1a', '#ffe58a'];
    for (var i = 0; i < 16; i++) {
      var d = randUnit(r);
      d[1] = Math.abs(d[1]) * 0.8 + 0.1;
      var dist = rad * (0.25 + r() * 0.5), s = rad * (0.45 + r() * 0.45);
      out.push(fx({ t: 'sph', p: add(at, scale(norm(d), dist)), s: [s, s * (0.85 + r() * 0.3), s],
                    c: fire[i % fire.length], m: 'neon', glow: 0.8 + r() * 1.2 }));
    }
    for (var j = 0; j < 8; j++) {
      var e = randUnit(r);
      e[1] = Math.abs(e[1]) * 0.6;
      var es = rad * (0.35 + r() * 0.3);
      out.push(fx({ t: 'sph', p: add(at, scale(norm(e), rad * (0.7 + r() * 0.25))), s: [es, es, es],
                    c: j % 2 ? '#c8400e' : '#a8300a', m: 'neon', glow: 0.3 }));
    }
    // smoke, climbing and leaning off with the wind
    var lean = opt.wind || [0.3, 0, -0.2];
    for (var m = 0; m < (opt.smoke === undefined ? 9 : opt.smoke); m++) {
      var h = rad * (0.7 + m * 0.2 + r() * 0.3);
      var p = add(at, [lean[0] * h * 0.5 + (r() - 0.5) * rad * 1.2, h, lean[2] * h * 0.5 + (r() - 0.5) * rad * 1.2]);
      var ss = rad * (0.5 + r() * 0.45) * (1 + m * 0.06);
      out.push(fx({ t: 'sph', p: p, s: [ss, ss * 0.85, ss], c: m % 3 ? '#3a3a3c' : '#5a5856', a: 0.6 + r() * 0.15 }));
    }
    // the shock ring, along the ground
    out.push(fx({ t: 'torus', p: [at[0], ground + 0.15, at[2]], s: [rad * 3.2, 0.35, rad * 3.2], c: '#fff3b0', m: 'neon', a: 0.55 }));
    out.push(fx({ t: 'torus', p: [at[0], ground + 0.12, at[2]], s: [rad * 2.5, 0.5, rad * 2.5], c: '#ff8c1a', m: 'neon', a: 0.35 }));
    out.push(fx({ t: 'cyl', p: [at[0], ground + 0.05, at[2]], s: [rad * 2.2, 0.06, rad * 2.2], c: '#151210', a: 0.6 }));
    // debris and embers
    for (var n = 0; n < 12; n++) {
      var dd = randUnit(r);
      dd[1] = Math.abs(dd[1]) * 0.9 + 0.2;
      var bp = add(at, scale(norm(dd), rad * (1.1 + r() * 1.3)));
      var bs = rad * (0.08 + r() * 0.12);
      var deb = fx({ t: 'box', p: bp, s: [bs, bs * 0.7, bs * 1.2], c: opt.debris || (n % 2 ? '#4a4038' : '#6a5a48'),
                     r: [r() * 6, r() * 6, r() * 6] });
      if (n % 3 === 0) { deb.c = '#ffb347'; deb.m = 'neon'; deb.glow = 1; }
      out.push(deb);
    }
    // sparks streaking out
    for (var q = 0; q < 14; q++) {
      var sd = randUnit(r);
      sd[1] = Math.abs(sd[1]) * 0.9;
      sd = norm(sd);
      var sa = add(at, scale(sd, rad * 0.8)), sb = add(at, scale(sd, rad * (1.6 + r() * 1.2)));
      out.push(segment(sa, sb, rad * 0.035, q % 2 ? '#ffd24a' : '#fff3b0', { m: 'neon', glow: 1.2 }));
    }
    return out;
  };

  /* A rocket in flight: its body, the flame out of the back, the smoke trail. */
  FX.rocket = function (from, to, opt) {
    opt = opt || {};
    var r = rng(opt.seed || 5), u = norm(sub(to, from)), L = R.len3(sub(to, from));
    var head = add(from, scale(u, L * (opt.at || 0.62)));
    var out = [
      fx({ t: 'cyl', p: head, s: [0.8, 2.2, 0.8], c: '#9aa0a6', m: 'metal',
           r: R.matrixEuler(R.mul(R.eulerMatrix(orient(u)), R.rot(0, Math.PI / 2, 0))) }),
      fx({ t: 'cone', p: add(head, scale(u, 1.4)), s: [0.8, 0.8, 0.8], c: '#c4281c',
           r: R.matrixEuler(R.mul(R.eulerMatrix(orient(u)), R.rot(0, Math.PI / 2, 0))) }),
      fx({ t: 'sph', p: add(head, scale(u, -1.4)), s: [1.3, 1.3, 1.3], c: '#ffb347', m: 'neon', glow: 1.6, a: 0.9 }),
      fx({ t: 'sph', p: add(head, scale(u, -1.25)), s: [0.7, 0.7, 0.7], c: '#fff3c0', m: 'neon', glow: 2.4 })
    ];
    // the trail: puffs that overlap, small and dense at the rocket, swelling
    // and thinning out behind it
    var back = Math.min(R.len3(sub(head, from)), 26), d = 1.6;
    while (d < back) {
      var f = d / back;
      var s = 0.7 + f * 2.2;
      var p = add(head, scale(u, -d));
      out.push(fx({ t: 'sph', p: add(p, [(r() - 0.5) * f * 0.8, (r() - 0.3) * f * 0.8, (r() - 0.5) * f * 0.8]), s: [s, s, s],
                    c: r() < 0.5 ? '#ececec' : '#d4d4d4', a: 0.42 * (1 - f * 0.75) }));
      d += s * 0.45;
    }
    return out;
  };

  /* A beam of light: Sky Sprint's lasers, a ray gun's shot. */
  FX.laser = function (a, b, opt) {
    opt = opt || {};
    return [segment(a, b, opt.width || 0.22, opt.color || '#ff2a4a', { m: 'neon', glow: 1.2 }),
            segment(a, b, (opt.width || 0.22) * 3.2, opt.glowColor || '#ff4a6a', { m: 'neon', a: 0.25 })];
  };

  /* A column of light: a clue, a dropped item, a checkpoint's beacon. */
  FX.beam = function (at, opt) {
    opt = opt || {};
    var h = opt.height || 18, w = opt.width || 1.6, c = opt.color || '#ffd27a';
    return [fx({ t: 'cyl', p: [at[0], at[1] + h / 2, at[2]], s: [w, h, w], c: c, m: 'neon', a: 0.22 }),
            fx({ t: 'cyl', p: [at[0], at[1] + h / 2, at[2]], s: [w * 0.35, h, w * 0.35], c: c, m: 'neon', a: 0.55 })];
  };

  /* A ring of light on the ground: a push ring, a hold, a home disc. */
  FX.ring = function (at, radius, color, opt) {
    opt = opt || {};
    return [fx({ t: 'torus', p: [at[0], at[1] + 0.12, at[2]], s: [radius * 2, opt.thick || 0.3, radius * 2], c: color, m: 'neon', a: opt.a || 0.8 }),
            fx({ t: 'cyl', p: [at[0], at[1] + 0.06, at[2]], s: [radius * 2, 0.05, radius * 2], c: color, m: 'neon', a: opt.fill || 0.16 })];
  };

  /* A cannonball on its arc, smoke streaming off it. */
  FX.cannonball = function (from, to, opt) {
    opt = opt || {};
    var t = opt.at || 0.6, r = rng(opt.seed || 9), arc = opt.arc || 8;
    function along(f) {
      var p = R.lerp3(from, to, f);
      p[1] += Math.sin(f * Math.PI) * arc;
      return p;
    }
    var out = [fx({ t: 'sph', p: along(t), s: [1.3, 1.3, 1.3], c: '#22262b', m: 'metal' })];
    for (var i = 1; i < 10; i++) {
      var f = t - i * 0.035;
      if (f <= 0) break;
      var s = 0.7 + i * 0.25;
      out.push(fx({ t: 'sph', p: add(along(f), [(r() - 0.5) * 0.6, (r() - 0.5) * 0.6, (r() - 0.5) * 0.6]), s: [s, s, s],
                    c: '#d8d8d8', a: 0.5 * (1 - i / 11) }));
    }
    return out;
  };

  /* Smoke off a muzzle or a stack: a few soft puffs. */
  FX.smoke = function (at, opt) {
    opt = opt || {};
    var r = rng(opt.seed || 13), out = [], n = opt.count || 6, k = opt.size || 1;
    var dir = opt.dir || [0, 1, 0];
    for (var i = 0; i < n; i++) {
      var s = k * (0.8 + i * 0.3 + r() * 0.4);
      var p = add(at, add(scale(norm(dir), k * i * 0.8), [(r() - 0.5) * k, (r() - 0.5) * k * 0.5, (r() - 0.5) * k]));
      out.push(fx({ t: 'sph', p: p, s: [s, s, s], c: opt.color || '#e8e8e8', a: (opt.a || 0.55) * (1 - i / (n + 2)) }));
    }
    return out;
  };

  /* Dust kicked up behind a runner's heels. */
  FX.dust = function (at, back, opt) {
    opt = opt || {};
    var r = rng(opt.seed || 17), out = [], b = norm(back || [0, 0, -1]);
    for (var i = 0; i < 4; i++) {
      var s = 0.6 + i * 0.35 + r() * 0.3;
      var p = add(at, add(scale(b, 0.6 + i * 0.7), [(r() - 0.5) * 0.8, 0.25 + i * 0.12, (r() - 0.5) * 0.8]));
      out.push(fx({ t: 'sph', p: p, s: [s, s * 0.7, s], c: opt.color || '#d8c8a8', a: 0.5 - i * 0.08 }));
    }
    return out;
  };

  /* Confetti in the air: little flat squares in party colours. */
  FX.confetti = function (at, opt) {
    opt = opt || {};
    var r = rng(opt.seed || 19), out = [], n = opt.count || 40, rad = opt.radius || 4;
    var cols = opt.colors || ['#ff4f86', '#ffd23a', '#3cc8ff', '#7dff9a', '#b26bff', '#ff8c1a'];
    for (var i = 0; i < n; i++) {
      var d = randUnit(r);
      d[1] = Math.abs(d[1]) * 0.7 + 0.1;
      var p = add(at, scale(norm(d), rad * Math.cbrt(r())));
      out.push(fx({ t: 'box', p: p, s: [0.32, 0.05, 0.22], c: cols[i % cols.length], m: 'bright',
                    r: [r() * 6, r() * 6, r() * 6] }));
    }
    return out;
  };

  /* Glitter: Prop Panic's glitter bomb going off -- pink, gold and blue stars. */
  FX.glitter = function (at, opt) {
    opt = opt || {};
    var r = rng(opt.seed || 23), out = [], n = opt.count || 40, rad = opt.radius || 3;
    var cols = ['#ff7ad8', '#ffd23a', '#7ad8ff'];
    for (var i = 0; i < n; i++) {
      var p = add(at, scale(randUnit(r), rad * Math.cbrt(r())));
      var s = 0.18 + r() * 0.26;
      out.push(fx({ t: 'star', p: p, s: [s, s, s * 0.3], c: cols[i % 3], m: 'neon', glow: 0.8, r: [r() * 6, r() * 6, r() * 6] }));
    }
    return out;
  };

  /* Coins and gems spilling: a burst of loot. */
  FX.coins = function (at, opt) {
    opt = opt || {};
    var r = rng(opt.seed || 29), out = [], n = opt.count || 14, rad = opt.radius || 2;
    for (var i = 0; i < n; i++) {
      var d = randUnit(r);
      d[1] = Math.abs(d[1]) + 0.2;
      var p = add(at, scale(norm(d), rad * (0.3 + r())));
      if (i % 5 === 4) {
        var gem = ['#ff3a5a', '#3ae08a', '#3a8aff', '#c05aff'][i % 4];
        out.push(fx({ t: 'sph', p: p, s: [0.45, 0.55, 0.45], c: gem, m: 'glass', glow: 0.5 }));
      } else {
        out.push(fx({ t: 'cyl', p: p, s: [0.55, 0.1, 0.55], c: '#ffc830', m: 'metal', glow: 0.25, r: [r() * 6, r() * 6, r() * 6] }));
      }
    }
    return out;
  };

  /* Sparkles: a pickup, a heal, a checkpoint passed. */
  FX.sparkle = function (at, opt) {
    opt = opt || {};
    var r = rng(opt.seed || 31), out = [], n = opt.count || 8, rad = opt.radius || 1.6;
    for (var i = 0; i < n; i++) {
      var p = add(at, [(r() - 0.5) * rad * 2, r() * rad * 1.6, (r() - 0.5) * rad * 2]);
      var s = 0.25 + r() * 0.3;
      out.push(fx({ t: 'star', p: p, s: [s, s, s * 0.3], c: opt.color || '#fff3b0', m: 'neon', glow: 1, r: [0, r() * 6, 0] }));
    }
    return out;
  };

  /* Blackout Relay: a flag being run home.  The game floats it over its
     carrier (world_extras.js): the cloth in the flag's colour high over
     their head, and a beacon in the carrier's own colour -- five glowing
     blocks climbing into the sky -- with a disc on the ground round them. */
  FX.carriedFlag = function (at, flagColor, carrierColor, opt) {
    opt = opt || {};
    var out = [], wave = opt.wave === undefined ? 0.12 : opt.wave, yaw = opt.yaw || 0;
    out.push(fx({ t: 'box', p: [at[0], at[1] + 10.6, at[2]], s: [3.4, 2.2, 0.16], c: flagColor, r: [wave, yaw, 0], glow: 0.25 }));
    out.push(fx({ t: 'box', p: [at[0] + Math.cos(yaw) * 0.01, at[1] + 10.6, at[2] - Math.sin(yaw) * 0.01], s: [1.2, 1.2, 0.22], c: '#ffffff', r: [wave, yaw, 0], glow: 0.4 }));
    // (a still shows the beacon quieter than the game does: on a still it
    // would stand in front of everybody behind it)
    for (var i = 0; i < 5; i++) {
      out.push(fx({ t: 'box', p: [at[0], at[1] + 13 + i * 7, at[2]], s: [1.9 - i * 0.25, 6.4, 1.9 - i * 0.25], c: carrierColor,
                    m: 'neon', a: 0.16 - i * 0.025, r: [0, yaw + i * 0.4, 0] }));
    }
    out.push(fx({ t: 'torus', p: [at[0], at[1] + 0.2, at[2]], s: [9, 0.25, 9], c: carrierColor, m: 'neon', a: 0.55 }));
    out.push(fx({ t: 'cyl', p: [at[0], at[1] + 0.12, at[2]], s: [9, 0.1, 9], c: carrierColor, m: 'neon', a: 0.12 }));
    return out;
  };

  /* A flag at home on its pedestal: the pole, the cloth, the home disc. */
  FX.homeFlag = function (at, color, opt) {
    opt = opt || {};
    var wave = opt.wave === undefined ? -0.1 : opt.wave;
    return [fx({ t: 'cyl', p: [at[0], at[1] + 2.4, at[2]], s: [0.4, 7, 0.4], c: '#d8dde2', m: 'metal' }),
            fx({ t: 'box', p: [at[0], at[1] + 5, at[2]], s: [3.4, 2.2, 0.16], c: color, r: [wave, opt.yaw || 0, 0], glow: 0.25 }),
            fx({ t: 'box', p: [at[0], at[1] + 5, at[2]], s: [1.2, 1.2, 0.22], c: '#ffffff', r: [wave, opt.yaw || 0, 0] }),
            fx({ t: 'cyl', p: [at[0], at[1] - 1.0, at[2]], s: [13, 0.3, 13], c: color, m: 'neon', a: 0.45 })];
  };

  FX.rng = rng;
  FX.segment = segment;
  FX.orient = orient;
  FX.mark = fx;
  global.FX = FX;
})(window);
