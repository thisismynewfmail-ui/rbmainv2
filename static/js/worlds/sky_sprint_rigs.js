/* Sky Sprint's moving scenery ("rigs": static/js/game/rigs.js).

   A course names what moves round it in markers.extra.rigs
   (ArenaArea.rig()); the plugin (sky_sprint.js) builds and draws them every
   frame.  Nothing here collides or reaches the server.  Plunder Bay's and
   Rail Rivals' rigs are loaded alongside (the gulls, flags, smoke, falls,
   bunting, fireworks...); these are the courses' own:

     ss_balloons   hot-air balloons drifting round, their burners flaring
     ss_dragon     a dragon flying its loop round the peak, breathing fire
     ss_earth      the Earth hanging in a black sky, turning, clouds and all
     ss_chairlift  chairs going up and down a cable between two stations
     ss_skiers     skiers zig-zagging down a slope, over and over
     ss_sunrays    the sun, its rays turning slowly behind the temple
     ss_orbiter    a satellite going round, its panels catching the light
     ss_chase      bulbs chasing along a path (a lane, a marquee's edge)
     ss_gear       a great gear turning in a wall, its teeth and spokes
     ss_torch      a torch's or a brazier's fire, sparks off the top, no smoke
     ss_cloudsea   a floor of cloud drifting under the course, wrapping round
     ss_snowfall   snow coming down round a spot, flakes swaying as they fall */
(function (global) {
  'use strict';
  var Rigs = global.Rigs;
  if (!Rigs) return;
  var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, point = Rigs.point;
  var TAU = Math.PI * 2;

  /* Hot-air balloons drifting round a wide loop at their own heights, each
     striped in two colours, a basket under it on its ropes, and now and
     then its burner flaring. */
  Rigs.register('ss_balloons', function (spec) {
    var n = spec.n || 8, R = spec.r || 160, h0 = spec.h0 || 40, h1 = spec.h1 || 120, seed = spec.seed || 0;
    var pairs = [['#e8302a', '#ffd84a'], ['#2a8ae8', '#f4f0e8'], ['#3ac85a', '#ffd84a'], ['#ff5ab8', '#ffffff'],
                 ['#ff8a2a', '#2a3a8a'], ['#8a3ac8', '#ffd84a'], ['#2ac8c8', '#e8302a'], ['#f4f0e8', '#e8302a']];
    return {
      radius: R + 300,
      draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var a = t * (0.01 + hash(i + seed) * 0.012) + i * TAU / n;
          var rr = R * (0.6 + 0.4 * hash(i * 3.1 + seed));
          var x = spec.p[0] + Math.cos(a) * rr, z = spec.p[2] + Math.sin(a) * rr;
          var y = spec.p[1] + h0 + (h1 - h0) * hash(i * 7.7 + seed) + Math.sin(t * 0.3 + i) * 3;
          var D = 12 + hash(i * 2.2) * 6, col = pairs[i % pairs.length];
          var f = frame([x, y, z], t * 0.05 + i, 1);
          pen.part(f, 'sph', [0, 0, 0], [D, D * 1.15, D], col[0]);
          for (var b = 0; b < 3; b++) {
            pen.part(f, 'cyl', [0, -D * 0.25 + b * D * 0.25, 0], [D * (b === 1 ? 1.01 : 0.9), D * 0.08, D * (b === 1 ? 1.01 : 0.9)], col[1]);
          }
          pen.part(f, 'cone', [0, -D * 0.62, 0], [D * 0.55, D * 0.3, D * 0.55], col[0], { rx: Math.PI });
          for (var k = 0; k < 4; k++) {
            var ra = k * TAU / 4 + 0.785;
            pen.part(f, 'box', [Math.cos(ra) * D * 0.18, -D * 0.82, Math.sin(ra) * D * 0.18], [0.12, D * 0.3, 0.12], '#4a3a2a');
          }
          pen.part(f, 'box', [0, -D * 1.0, 0], [D * 0.3, D * 0.16, D * 0.3], '#8a5a2a');
          var burn = Math.max(0, Math.sin(t * 0.9 + i * 2.1) - 0.7) * 3.3;
          if (burn > 0) {
            pen.part(f, 'flame', [0, -D * 0.82 + burn * 0.8, 0], [1.4, 2.4 * burn, 1.4], '#ffb84a', { m: 'neon', a: 0.9 });
          }
        }
      }
    };
  });

  /* A dragon flying a slow loop round the peak at ``r``, its body following
     its head, wings beating, tail streaming -- and every so often it turns
     its head and breathes a gout of fire. */
  Rigs.register('ss_dragon', function (spec, ctx) {
    var R = spec.r || 110, H = spec.h || 60, speed = spec.speed || 0.09, col = spec.colour || '#8a2a5a';
    var belly = spec.belly || '#e8b830', wing = spec.wing || '#5a1a3a', last = -10;
    function at(s) {
      var a = s * speed;
      return [spec.p[0] + Math.cos(a) * R, spec.p[1] + H + Math.sin(a * 2.3) * 10, spec.p[2] + Math.sin(a) * R * 0.8];
    }
    return {
      radius: R + 400,
      update: function (dt, t) {
        var fire = Math.sin(t * 0.21) > 0.93;
        if (fire && t - last > 6 && ctx && ctx.sound) { last = t; ctx.sound('ss_burn', at(t), 0.6); }
      },
      draw: function (pen, t) {
        var segs = 14;
        var prev = at(t);
        for (var k = 0; k < segs; k++) {
          var p = at(t - k * 0.55), q = at(t - k * 0.55 - 0.3);
          var size = k < 2 ? 5.2 : 5.2 * (1 - (k - 2) / (segs + 2));
          var yaw = Math.atan2(prev[0] - p[0], prev[2] - p[2]);
          var f = frame(p, yaw, 1);
          pen.part(f, 'sph', [0, 0, 0], [size, size * 0.9, size * 1.5], k % 2 ? col : '#9a3a6a');
          pen.part(f, 'sph', [0, -size * 0.25, 0], [size * 0.8, size * 0.5, size * 1.3], belly);
          if (k > 1 && k % 2 === 0) pen.part(f, 'cone', [0, size * 0.5, 0], [size * 0.3, size * 0.5, size * 0.3], belly);
          if (k === 0) {
            pen.part(f, 'box', [0, 0.6, 3.6], [3.2, 2.4, 4.0], col);
            pen.part(f, 'box', [0, -0.2, 5.4], [2.6, 1.4, 2.2], col);
            for (var e = -1; e <= 1; e += 2) {
              pen.part(f, 'cone', [e * 1.1, 2.4, 2.6], [0.6, 2.4, 0.6], belly, { rx: -0.6 });
              pen.part(f, 'sph', [e * 1.0, 1.2, 4.8], [0.6, 0.6, 0.6], '#ffe84a', { m: 'neon' });
            }
            if (Math.sin(t * 0.21) > 0.93) {
              for (var fl = 0; fl < 6; fl++) {
                var u = (t * 3 + fl / 6) % 1;
                pen.part(f, 'sph', [0, -0.4 - u * 2, 7 + u * 16], [2 + u * 5, 2 + u * 5, 2 + u * 5], fl % 2 ? '#ffb84a' : '#ff5a1a',
                         { m: 'neon', a: 0.8 * (1 - u) });
              }
            }
          }
          if (k === 3) {
            var beat = Math.sin(t * 2.6) * 0.7;
            for (var side = -1; side <= 1; side += 2) {
              var wf = child(f, [side * size * 0.4, size * 0.3, 0], 0, 0, side * beat);
              pen.part(wf, 'box', [side * 9, 0, 0], [18, 0.4, 9], wing);
              for (var rb = 0; rb < 4; rb++) pen.part(wf, 'box', [side * (3 + rb * 4.5), 0.3, 0], [0.4, 0.5, 9.4], col);
            }
          }
          prev = p;
        }
      }
    };
  });

  /* The Earth hanging in a black sky: blue seas, green and sand continents,
     white cloud drifting over them, the thin blue of its air round it. */
  Rigs.register('ss_earth', function (spec) {
    var R = spec.r || 60, conts = [];
    for (var i = 0; i < 14; i++) conts.push([hash(i * 1.7) * TAU, (hash(i * 3.3) - 0.5) * 2.4, 0.25 + hash(i * 5.1) * 0.35]);
    return {
      radius: R + 2000,
      draw: function (pen, t) {
        var spin = t * 0.02;
        var f = frame(spec.p, spin, 1);
        pen.part(f, 'sph', [0, 0, 0], [R * 2, R * 2, R * 2], '#2a6ac8', { m: 'neon', a: 1 });
        conts.forEach(function (c, i) {
          var lat = c[1] * 0.5, lon = c[0];
          var x = Math.cos(lat) * Math.cos(lon) * R * 0.97, y = Math.sin(lat) * R * 0.97, z = Math.cos(lat) * Math.sin(lon) * R * 0.97;
          pen.part(f, 'sph', [x, y, z], [R * c[2], R * c[2] * 0.8, R * c[2]], i % 3 ? '#3a9a4a' : '#c8b070', { m: 'neon' });
        });
        for (var k = 0; k < 10; k++) {
          var lon2 = hash(k * 9.1) * TAU + t * 0.01, lat2 = (hash(k * 4.4) - 0.5) * 1.8;
          pen.part(f, 'sph', [Math.cos(lat2) * Math.cos(lon2) * R * 1.01, Math.sin(lat2) * R * 1.01, Math.cos(lat2) * Math.sin(lon2) * R * 1.01],
                   [R * 0.5, R * 0.12, R * 0.3], '#ffffff', { m: 'neon', a: 0.8 });
        }
        pen.part(frame(spec.p, 0, 1), 'sph', [0, 0, 0], [R * 2.12, R * 2.12, R * 2.12], '#8ad8ff', { m: 'neon', a: 0.18 });
      }
    };
  });

  /* A chairlift: chairs going round a cable loop between ``p`` (the bottom
     station) and ``q`` (the top), up one side and down the other, riders
     in some of them, legs dangling. */
  Rigs.register('ss_chairlift', function (spec) {
    var a = spec.p, b = spec.q || spec.p, n = spec.n || 12, gap = spec.gap || 2.2;
    var len = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
    var dx = (b[0] - a[0]) / len, dz = (b[2] - a[2]) / len, sx = -dz * gap, sz = dx * gap;
    var yaw = Math.atan2(dx, dz);
    return {
      radius: len / 2 + 120,
      draw: function (pen, t) {
        for (var side = -1; side <= 1; side += 2) {
          var o = [sx * side, 0, sz * side];
          pen.rod([a[0] + o[0], a[1], a[2] + o[2]], [b[0] + o[0], b[1], b[2] + o[2]], 0.12, '#2a2a32');
        }
        for (var i = 0; i < n; i++) {
          var u = (t * 0.02 + i / n) % 1, up = u < 0.5, v = up ? u * 2 : 2 - u * 2;
          var side2 = up ? 1 : -1;
          var x = a[0] + (b[0] - a[0]) * v + sx * side2, y = a[1] + (b[1] - a[1]) * v, z = a[2] + (b[2] - a[2]) * v + sz * side2;
          var f = child(frame([x, y, z], yaw + (up ? 0 : Math.PI), 1), [0, 0, 0], Math.sin(t * 1.3 + i) * 0.05, 0, 0);
          pen.part(f, 'box', [0, -1.4, 0], [0.12, 2.8, 0.12], '#4a4a52');
          pen.part(f, 'box', [0, -2.9, 0], [2.6, 0.25, 1.2], '#e8302a');
          pen.part(f, 'box', [0, -2.3, -0.55], [2.6, 1.2, 0.2], '#e8302a');
          if (i % 3 !== 1) {
            pen.part(f, 'box', [-0.6, -2.3, 0], [0.8, 1.0, 0.6], i % 2 ? '#2a8ae8' : '#ffd84a');
            pen.part(f, 'box', [-0.6, -1.5, 0], [0.55, 0.55, 0.55], '#f5cd30');
            pen.part(f, 'box', [-0.6, -1.15, 0], [0.62, 0.22, 0.62], i % 2 ? '#e8302a' : '#3ac85a');
            pen.part(f, 'box', [-0.6, -3.3, 0.5], [0.6, 0.8, 0.3], '#2a3a6a');
          }
        }
      }
    };
  });

  /* Skiers zig-zagging down a slope from ``p`` to ``q``, scarves streaming,
     a spray of snow at every turn; each gone at the bottom comes back at
     the top. */
  Rigs.register('ss_skiers', function (spec) {
    var a = spec.p, b = spec.q || spec.p, n = spec.n || 4, W = spec.w || 20;
    var len = Math.hypot(b[0] - a[0], b[2] - a[2]);
    var fx = (b[0] - a[0]) / len, fz = (b[2] - a[2]) / len, rx = -fz, rz = fx;
    var cols = ['#e8302a', '#2a8ae8', '#ffd84a', '#3ac85a', '#ff5ab8'];
    return {
      radius: len / 2 + 80,
      draw: function (pen, t) {
        if (!pen.near) return;
        for (var i = 0; i < n; i++) {
          var life = 9 + hash(i) * 4, u = ((t + i * life / n) % life) / life;
          var swing = Math.sin(u * TAU * 4 + i) * W / 2;
          var x = a[0] + (b[0] - a[0]) * u + rx * swing, y = a[1] + (b[1] - a[1]) * u, z = a[2] + (b[2] - a[2]) * u + rz * swing;
          var lean = Math.cos(u * TAU * 4 + i) * 0.4;
          var yaw = Math.atan2(fx + rx * Math.cos(u * TAU * 4 + i) * 0.8, fz + rz * Math.cos(u * TAU * 4 + i) * 0.8);
          var f = child(frame([x, y, z], yaw, 1), [0, 0, 0], 0.3, 0, lean);
          pen.part(f, 'box', [0, 0.1, 0], [1.6, 0.1, 0.25], '#2a2a32', { ry: Math.PI / 2 });
          pen.part(f, 'box', [0, 1.0, 0], [0.9, 1.5, 0.6], cols[i % cols.length]);
          pen.part(f, 'box', [0, 2.0, 0], [0.6, 0.6, 0.6], '#f5cd30');
          pen.part(f, 'box', [0, 2.35, 0], [0.66, 0.3, 0.66], cols[(i + 2) % cols.length]);
          pen.part(f, 'box', [0, 1.6, -0.6], [0.3, 0.2, 1.0], cols[(i + 1) % cols.length], { rx: 0.3 });
          if (Math.abs(Math.cos(u * TAU * 4 + i)) < 0.2) {
            pen.part(frame([x, y + 0.4, z], 0, 1), 'sph', [0, 0, 0], [2.2, 1.2, 2.2], '#ffffff', { a: 0.5 });
          }
        }
      }
    };
  });

  /* The sun behind the temple: a hot disc, its rays turning slowly round it
     in two rings, a halo breathing. */
  Rigs.register('ss_sunrays', function (spec) {
    var R = spec.r || 40, n = spec.n || 16, yaw = spec.yaw || 0;
    return {
      radius: R * 4 + 2000,
      draw: function (pen, t) {
        var f = frame(spec.p, yaw, 1);
        pen.part(f, 'cyl', [0, 0, 0], [R * 2, 0.6, R * 2], '#fff0a0', { rx: Math.PI / 2, m: 'neon' });
        pen.part(f, 'cyl', [0, 0, -0.4], [R * 2.6, 0.4, R * 2.6], '#ffc84a', { rx: Math.PI / 2, m: 'neon', a: 0.5 + 0.15 * Math.sin(t * 0.8) });
        for (var ring = 0; ring < 2; ring++) {
          var spin = t * (ring ? -0.04 : 0.06);
          for (var k = 0; k < n; k++) {
            var a = spin + (k + ring * 0.5) * TAU / n, L = R * (ring ? 0.9 : 1.4);
            pen.part(f, 'tri', [Math.cos(a) * (R * 1.3 + L / 2), Math.sin(a) * (R * 1.3 + L / 2), -0.8 - ring * 0.3],
                     [R * 0.36, L, 0.4], ring ? '#ffb84a' : '#ffd86a', { rz: a - Math.PI / 2, m: 'neon', a: 0.85 });
          }
        }
      }
    };
  });

  /* A satellite going round ``p`` at ``r``, turning as it goes, its solar
     wings catching the light, a light winking on its mast. */
  Rigs.register('ss_orbiter', function (spec) {
    var R = spec.r || 120, speed = spec.speed || 0.05, tilt = spec.tilt || 0.3, seed = spec.seed || 0;
    return {
      radius: R + 400,
      draw: function (pen, t) {
        var a = t * speed + seed;
        var x = spec.p[0] + Math.cos(a) * R, y = spec.p[1] + Math.sin(a) * R * tilt, z = spec.p[2] + Math.sin(a) * R;
        var f = child(frame([x, y, z], a, 1), [0, 0, 0], t * 0.1, 0, 0.2);
        pen.part(f, 'box', [0, 0, 0], [2.4, 2.4, 3.6], '#d8dce4', { m: 'metal' });
        pen.part(f, 'box', [0, 0, 1.9], [1.6, 1.6, 0.3], '#c8a040', { m: 'metal' });
        for (var e = -1; e <= 1; e += 2) {
          pen.part(f, 'box', [e * 5.4, 0, 0], [7.6, 0.1, 2.8], '#2a4a9a', { m: 'metal' });
          pen.part(f, 'box', [e * 1.6, 0, 0], [0.8, 0.2, 0.2], '#a8acb4');
        }
        pen.part(f, 'bowl', [0, 1.8, -0.6], [2.2, 1.0, 2.2], '#f4f6f8', { rx: -0.6 });
        pen.part(f, 'sph', [0, 2.6, 1.0], [0.4, 0.4, 0.4], Math.sin(t * 4) > 0 ? '#ff3a3a' : '#5a1a1a', { m: 'neon' });
      }
    };
  });

  /* Bulbs chasing along a path: ``path`` offsets from ``p`` (``loop``
     closes it), ``n`` bulbs a stretch, every third lit and the lit ones
     running along it. */
  Rigs.register('ss_chase', function (spec) {
    var pts = (spec.path || []).map(function (o) { return [spec.p[0] + o[0], spec.p[1] + o[1], spec.p[2] + o[2]]; });
    if (spec.loop && pts.length) pts.push(pts[0]);
    var cols = spec.colours || ['#fff0a0', '#ff4ad8', '#3ad8ff'], size = spec.size || 0.5, every = spec.every || 1.6;
    var bulbs = [];
    for (var k = 1; k < pts.length; k++) {
      var a = pts[k - 1], b = pts[k], len = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
      var m = Math.max(1, Math.round(len / every));
      for (var j = 0; j < m; j++) {
        var u = j / m;
        bulbs.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]);
      }
    }
    var span = 0;
    bulbs.forEach(function (q) { span = Math.max(span, Math.hypot(q[0] - spec.p[0], q[2] - spec.p[2])); });
    return {
      radius: span + 60,
      draw: function (pen, t) {
        var step = Math.floor(t * (spec.speed || 8));
        bulbs.forEach(function (q, i) {
          var lit = (i + step) % 3 === 0;
          pen.part(frame(q, 0, 1), 'sph', [0, 0, 0], [size, size, size], lit ? cols[Math.floor(i / 3) % cols.length] : '#5a4a3a',
                   { m: lit ? 'neon' : 'plastic' });
        });
      }
    };
  });

  /* A great gear turning in a wall (``yaw`` faces it; ``r`` its radius,
     ``w`` how fast): the rim with its teeth, the spokes and the hub. */
  Rigs.register('ss_gear', function (spec) {
    var R = spec.r || 12, w = spec.w || 0.2, teeth = spec.teeth || Math.round(R * 2.2), col = spec.colour || '#c8a040';
    var dark = spec.dark || '#7a5a22', th = spec.t || 1.2;
    return {
      radius: R + 200,
      draw: function (pen, t) {
        var f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, 0], 0, 0, t * w + (spec.ph || 0));
        pen.part(f, 'torus', [0, 0, 0], [R * 2, th * 1.6, R * 2], col, { rx: Math.PI / 2, m: 'metal' });
        for (var k = 0; k < teeth; k++) {
          var a = k * TAU / teeth;
          pen.part(f, 'box', [Math.cos(a) * (R + 0.5), Math.sin(a) * (R + 0.5), 0], [1.4, 1.2, th], col, { rz: a, m: 'metal' });
        }
        for (var s = 0; s < 6; s++) {
          var b = s * TAU / 6;
          pen.part(f, 'box', [Math.cos(b) * R * 0.5, Math.sin(b) * R * 0.5, 0], [R, th * 0.7, th * 0.7], dark, { rz: b, m: 'metal' });
        }
        pen.part(f, 'cyl', [0, 0, 0], [R * 0.4, th * 1.4, R * 0.4], dark, { rx: Math.PI / 2, m: 'metal' });
      }
    };
  });
  /* A torch's or a brazier's fire: tongues of flame licking up and leaning
     with the breeze, sparks spiralling off the top.  Clean oil -- no black
     plume, unlike a flare stack.  ``colour`` and ``core`` re-tint it (a
     dragon's blue fire, a witch's green). */
  Rigs.register('ss_torch', function (spec) {
    var s0 = spec.s || 1, wind = spec.wind || [0.3, 0.1];
    var hot = spec.colour || '#ff8a2a', core = spec.core || '#fff0a0', spark = spec.spark || '#ffd84a';
    return {
      radius: 90,
      draw: function (pen, t) {
        for (var i = 0; i < 6; i++) {
          var u = ((t * 1.9 + i / 6) % 1);
          var lean = u * u * 2.2 * s0;
          var f = frame([spec.p[0] + wind[0] * lean + Math.sin(t * 9 + i) * 0.25 * s0, spec.p[1] + u * 3.6 * s0,
                         spec.p[2] + wind[1] * lean + Math.cos(t * 7 + i) * 0.2 * s0], t * 3 + i, 1);
          var w = (1.5 - u * 1.1) * s0;
          pen.part(f, 'cone', [0, 0, 0], [w * 1.5, (2.2 - u) * s0, w * 1.5], u < 0.35 ? core : hot,
                   { m: 'neon', a: 0.92 - u * 0.55 });
        }
        for (var j = 0; j < 4; j++) {
          var v = ((t * 0.7 + j / 4) % 1), a = t * 2 + j * 1.7;
          pen.part(frame([spec.p[0] + Math.cos(a) * 0.6 * s0 + wind[0] * v * 4 * s0, spec.p[1] + (2 + v * 6) * s0,
                          spec.p[2] + Math.sin(a) * 0.6 * s0 + wind[1] * v * 4 * s0], 0),
                   'sph', [0, 0, 0], [0.22 * s0, 0.22 * s0, 0.22 * s0], spark, { m: 'neon', a: 1 - v });
        }
      }
    };
  });

  /* A sea of cloud drifting under the course: puffs of three spheres each
     sliding slowly downwind across a ``w`` by ``d`` box round ``p`` and
     wrapping round, thinning away at its edges, so the course floats over
     a moving white floor with the world below showing through the gaps. */
  Rigs.register('ss_cloudsea', function (spec) {
    var n = spec.n || 40, W = spec.w || 600, D = spec.d || 600, wind = spec.wind || [3, 1];
    var colour = spec.colour || '#ffffff', shade = spec.shade || '#e4ecf4', big = spec.size || 1;
    var puffs = [];
    for (var i = 0; i < n; i++) {
      puffs.push({ x: hash(i * 3.7 + 0.3) * W, z: hash(i * 5.3 + 1.1) * D, s: (14 + hash(i * 7.1) * 26) * big,
                   y: (hash(i * 2.3 + 4.0) - 0.5) * 10 });
    }
    return {
      radius: Math.max(W, D) + 600,
      draw: function (pen, t) {
        for (var i = 0; i < n; i++) {
          var q = puffs[i];
          var x = ((q.x + wind[0] * t) % W + W) % W - W / 2, z = ((q.z + wind[1] * t) % D + D) % D - D / 2;
          var edge = Math.min(W / 2 - Math.abs(x), D / 2 - Math.abs(z));
          var a = Math.max(0, Math.min(1, edge / 90));
          if (a <= 0.02) continue;
          var f = frame([spec.p[0] + x, spec.p[1] + q.y, spec.p[2] + z], hash(i * 1.3) * TAU);
          pen.part(f, 'sph', [0, 0, 0], [q.s * 1.6, q.s * 0.5, q.s], colour, { a: a });
          pen.part(f, 'sph', [q.s * 0.5, q.s * 0.12, q.s * 0.2], [q.s, q.s * 0.45, q.s * 0.8], colour, { a: a });
          pen.part(f, 'sph', [-q.s * 0.45, -q.s * 0.05, -q.s * 0.15], [q.s * 1.1, q.s * 0.38, q.s * 0.9], shade, { a: a });
        }
      }
    };
  });
  /* Snow falling: flakes drifting down through a ``w`` by ``h`` column
     round ``p``, swaying as they fall and blown along by ``wind``, each
     wrapping back to the top when it reaches the bottom. */
  Rigs.register('ss_snowfall', function (spec) {
    var n = spec.n || 60, W = spec.w || 60, H = spec.h || 40, wind = spec.wind || [1.5, 0.5];
    var flakes = [];
    for (var i = 0; i < n; i++) {
      flakes.push([hash(i * 1.7 + 0.2), hash(i * 2.9 + 1.3), hash(i * 4.1 + 2.7), 0.6 + hash(i * 5.3 + 0.9) * 0.8]);
    }
    return {
      radius: W + H + 60,
      draw: function (pen, t) {
        if (!pen.near) return;
        for (var i = 0; i < n; i++) {
          var q = flakes[i];
          var v = ((q[1] - t * 2.4 * q[3] / H) % 1 + 1) % 1;
          var x = ((q[0] * W + wind[0] * t + Math.sin(t * 0.9 + i) * 1.2) % W + W) % W - W / 2;
          var z = ((q[2] * W + wind[1] * t + Math.cos(t * 0.7 + i) * 1.2) % W + W) % W - W / 2;
          var sz = 0.12 + 0.2 * q[3];
          pen.part(frame([spec.p[0] + x, spec.p[1] + v * H - H / 2, spec.p[2] + z], 0), 'sph', [0, 0, 0],
                   [sz, sz, sz], '#ffffff', { m: 'neon', a: 0.9 });
        }
      }
    };
  });
})(window);
