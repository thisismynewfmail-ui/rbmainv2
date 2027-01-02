/* Plunder Bay -- Hundred Lamps Key (app/game/maps/events/plunder_bay/lamps.py).

   The island's own moving scenery, the client half of its twist (the
   merchantman), its sounds and the things painted on its walls.

   It is a map made of light, so most of this is light: every lamp the map
   lists gets a glow that turns to face you, every lighthouse a beam that
   goes round, and what moves about in the dark is painted with the light
   that falls where it is (``spec.lt``, worked out with the map).

     lamps_sky        stars, the Milky Way, shooting stars, the moon over the sea
                      and the road of light under it
     lamps_glows      the glow of every lamp on the key, flickering
     lamps_fires      the fire in every brazier
     lamps_fire       the great fire in the hand (in the colour of whoever lit it)
     lamps_moths      moths round the lamps
     lamps_beam       a lighthouse's beam sweeping round -- in a crew's colour once
                      its Great Lamp is lit, and pointing at the Prudence as she
                      comes in
     lamps_wheel      the wheel of lamps turning in the Pharos's hall */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function wrap(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }

  /* The glows, by the letter the map calls them by (GLOWS in the map). */
  var GLOW = { g: [255, 196, 104], a: [255, 150, 48], w: [255, 232, 190], r: [255, 70, 56], n: [80, 255, 140],
               b: [96, 150, 255], c: [70, 240, 255], v: [190, 110, 255], p: [255, 130, 180] };
  var CREW = { red: 'r', blue: 'b' };

  // ================================================================ painters
  var T = global.Textures;
  // (what shines is drawn a quarter brighter than it is painted)
  function rgba(c, a) { return 'rgba(' + Math.round(c[0] * 0.8) + ',' + Math.round(c[1] * 0.8) + ',' + Math.round(c[2] * 0.8) + ',' + a + ')'; }
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    Object.keys(GLOW).forEach(function (key) {
      var c = GLOW[key];
      // the pool of light a lamp lays on the floor under it
      paint('hl_pool_' + key, function (ctx) {
        var g = ctx.createRadialGradient(64, 64, 2, 64, 64, 62);
        g.addColorStop(0, rgba(c, 0.5)); g.addColorStop(0.25, rgba(c, 0.33)); g.addColorStop(0.6, rgba(c, 0.12));
        g.addColorStop(1, rgba(c, 0));
        ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      });
      // the glow in the air round it
      paint('hl_glow_' + key, function (ctx) {
        var g = ctx.createRadialGradient(64, 64, 1, 64, 64, 62);
        g.addColorStop(0, 'rgba(255,255,255,0.9)'); g.addColorStop(0.07, rgba([lerp(c[0], 255, 0.6), lerp(c[1], 255, 0.6), lerp(c[2], 255, 0.6)].map(Math.round), 0.8));
        g.addColorStop(0.18, rgba(c, 0.48)); g.addColorStop(0.42, rgba(c, 0.17)); g.addColorStop(0.72, rgba(c, 0.05)); g.addColorStop(1, rgba(c, 0));
        ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      });
    });
    [['a', '#fff6c8', '#ffc040', '#ff7a18'], ['r', '#ffe0d0', '#ff5a48', '#c81820'], ['b', '#e8f4ff', '#6ab0ff', '#2450d8']].forEach(function (f) {
      paint('hl_flame_' + f[0], function (ctx) {
        function tongue(w, h, y, col, a) {
          ctx.globalAlpha = a; ctx.fillStyle = col;
          ctx.beginPath(); ctx.moveTo(64, y - h);
          ctx.bezierCurveTo(64 + w * 0.2, y - h * 0.7, 64 + w, y - h * 0.5, 64 + w * 0.8, y - h * 0.18);
          ctx.bezierCurveTo(64 + w * 0.6, y, 64 - w * 0.6, y, 64 - w * 0.8, y - h * 0.18);
          ctx.bezierCurveTo(64 - w * 1.05, y - h * 0.45, 64 - w * 0.35, y - h * 0.6, 64, y - h);
          ctx.fill();
        }
        for (var i = 0; i < 6; i++) tongue(46 - i * 3, 116 - i * 6, 122, f[3], 0.16);
        tongue(34, 92, 120, f[3], 0.7); tongue(26, 70, 119, f[2], 0.9); tongue(15, 44, 117, f[1], 0.95);
        ctx.globalAlpha = 1;
      });
    });
    // leaded glass, for the parlour lamps' shades: petals and lozenges
    paint('hl_leaded', function (ctx) {
      var cols = ['#ff8a5a', '#ffd070', '#8ad8a0', '#6ab0f0', '#f08ab0', '#ffe0a0'];
      ctx.fillStyle = '#ffd890'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 4; r++) {
        for (var i = 0; i < 8; i++) {
          ctx.fillStyle = cols[(i * 2 + r) % cols.length];
          ctx.beginPath(); ctx.ellipse(i * 16 + 8 + (r % 2) * 8, r * 32 + 16, 7, 14, 0, 0, TAU); ctx.fill();
        }
      }
      ctx.strokeStyle = '#3a2a1a'; ctx.lineWidth = 2.4;
      for (var r2 = 0; r2 < 4; r2++) {
        for (var j = -1; j < 9; j++) { ctx.beginPath(); ctx.ellipse(j * 16 + 8 + (r2 % 2) * 8, r2 * 32 + 16, 7, 14, 0, 0, TAU); ctx.stroke(); }
        ctx.beginPath(); ctx.moveTo(0, r2 * 32); ctx.lineTo(128, r2 * 32); ctx.stroke();
      }
    });
    paint('hl_moon', function (ctx) {
      var g = ctx.createRadialGradient(64, 64, 52, 64, 64, 63);
      g.addColorStop(0, 'rgba(214,226,255,0.5)'); g.addColorStop(1, 'rgba(214,226,255,0)');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#c2c9de'; ctx.beginPath(); ctx.arc(64, 64, 54, 0, TAU); ctx.fill();
      ctx.save(); ctx.beginPath(); ctx.arc(64, 64, 54, 0, TAU); ctx.clip();
      ctx.fillStyle = '#97a2c6';
      [[44, 42, 16, 12], [66, 36, 12, 9], [80, 58, 15, 18], [50, 74, 20, 13], [84, 88, 10, 7], [34, 62, 8, 10], [62, 98, 14, 6]].forEach(function (m) {
        ctx.beginPath(); ctx.ellipse(m[0], m[1], m[2], m[3], 0.4, 0, TAU); ctx.fill();
      });
      ctx.fillStyle = '#a9b3d2';
      [[56, 30, 7, 5], [96, 76, 6, 8], [30, 78, 7, 5], [70, 60, 6, 6]].forEach(function (m) { ctx.beginPath(); ctx.ellipse(m[0], m[1], m[2], m[3], -0.5, 0, TAU); ctx.fill(); });
      ctx.fillStyle = '#d6dbec';
      [[58, 58, 3], [40, 88, 4], [92, 42, 3], [72, 80, 2.5], [30, 46, 2.5]].forEach(function (m) { ctx.beginPath(); ctx.arc(m[0], m[1], m[2], 0, TAU); ctx.fill(); });
      var sh = ctx.createRadialGradient(50, 50, 30, 50, 50, 78);
      sh.addColorStop(0, 'rgba(30,40,90,0)'); sh.addColorStop(1, 'rgba(30,40,90,0.42)');
      ctx.fillStyle = sh; ctx.fillRect(0, 0, 128, 128);
      ctx.restore();
    });
    paint('hl_milky', function (ctx) {
      for (var i = 0; i < 46; i++) {
        var u = hash(i * 3.1), v = 0.5 + (hash(i * 7.7) - 0.5) * (0.5 + 0.3 * Math.sin(u * 9));
        var r = 10 + hash(i * 5.3) * 20, e = Math.min(1, Math.min(u, 1 - u) * 6);
        var g = ctx.createRadialGradient(u * 128, v * 128, 1, u * 128, v * 128, r);
        g.addColorStop(0, i % 3 ? 'rgba(150,170,255,' + 0.085 * e + ')' : 'rgba(230,180,255,' + 0.07 * e + ')'); g.addColorStop(1, 'rgba(150,170,255,0)');
        ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      }
      // nothing of it may reach the edge of the print
      ctx.globalCompositeOperation = 'destination-in';
      ctx.save(); ctx.translate(64, 64); ctx.scale(1, 0.74);
      var m = ctx.createRadialGradient(0, 0, 18, 0, 0, 62);
      m.addColorStop(0, 'rgba(0,0,0,1)'); m.addColorStop(0.6, 'rgba(0,0,0,0.55)'); m.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = m; ctx.fillRect(-64, -87, 128, 174);
      ctx.restore();
      ctx.globalCompositeOperation = 'source-over';
    });
    // a beam seen from the side: narrow and white-hot at the lamp (left),
    // wide and gone at the far end
    [['w', [255, 240, 200]], ['r', [255, 78, 66]], ['b', [88, 150, 255]]].forEach(function (f) {
      paint('hl_beam_' + f[0], function (ctx) {
        for (var x = 0; x < 128; x++) {
          var u = x / 127, half = 5 + u * 54, a = Math.pow(1 - u, 1.35) * 0.62 + 0.02 * (1 - u);
          var g = ctx.createLinearGradient(0, 64 - half, 0, 64 + half);
          g.addColorStop(0, rgba(f[1], 0)); g.addColorStop(0.3, rgba(f[1], a * 0.45)); g.addColorStop(0.5, rgba(f[1], a));
          g.addColorStop(0.7, rgba(f[1], a * 0.45)); g.addColorStop(1, rgba(f[1], 0));
          ctx.fillStyle = g; ctx.fillRect(x, 64 - half, 1.2, half * 2);
        }
      });
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (!Rigs) return;
  var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
  var WHITE = [1, 1, 1];
  function slot(name) { return T && T.decal ? T.decal(name) : null; }

  /* A sprite: a decal on nothing, turned to face the eye, ``pull`` units
     nearer to it than where it is (so a lamp's glow is not inside the lamp). */
  function sprite(pen, x, y, z, w, h, dec, pull, roll) {
    var e = pen.eye;
    if (!e) return;
    var dx = e[0] - x, dy = e[1] - y, dz = e[2] - z, flat = Math.hypot(dx, dz), d = Math.hypot(flat, dy) || 1;
    if (pull) { var k = Math.min(pull, d * 0.5) / d; x += dx * k; y += dy * k; z += dz * k; }
    var s = slot(dec);
    if (s) pen.r.pushRaw('box', x, y, z, -Math.atan2(dy, flat), Math.atan2(dx, dz), roll || 0, w, h, 0.02, WHITE, -1, 0, 2, 0, s, false);
  }
  /* A long sprite from a to b (its picture's left end at a), turned about its
     own length to face the eye: a beam. */
  function streak(pen, a, b, w, dec) {
    var e = pen.eye, s = slot(dec);
    if (!e || !s) return;
    var ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], L = Math.hypot(ux, uy, uz) || 1;
    ux /= L; uy /= L; uz /= L;
    var mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, mz = (a[2] + b[2]) / 2;
    var vx = e[0] - mx, vy = e[1] - my, vz = e[2] - mz, along = vx * ux + vy * uy + vz * uz;
    var zx = vx - ux * along, zy = vy - uy * along, zz = vz - uz * along, zl = Math.hypot(zx, zy, zz);
    if (zl < 0.4) return;
    zx /= zl; zy /= zl; zz /= zl;
    // x along the beam, z at the eye, y the other way across
    var yx = zy * uz - zz * uy, yy = zz * ux - zx * uz, yz = zx * uy - zy * ux;
    var ang = Rigs.euler([ux, yx, zx, uy, yy, zy, uz, yz, zz]);
    pen.r.pushRaw('box', mx, my, mz, ang[0], ang[1], ang[2], L, w, 0.02, WHITE, -1, 0, 2, 0, s, false);
  }
  /* The light that falls somewhere, on whatever is drawn there: a pen that
     paints everything (but what shines by itself) with ``lt``. */
  var dimmed = {};
  function dim(hex, lt) {
    var key = hex + lt[0] + ',' + lt[1] + ',' + lt[2];
    var got = dimmed[key];
    if (got) return got;
    var n = parseInt(String(hex).slice(1), 16);
    var c = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map(function (v, i) { return Math.min(255, Math.round(v * lt[i])); });
    return (dimmed[key] = '#' + c.map(function (v) { return (v < 16 ? '0' : '') + v.toString(16); }).join(''));
  }
  function lit(pen, lt) {
    if (!lt) return pen;
    var P = Object.create(pen);
    P.part = function (f, kind, off, size, colour, o) {
      P.near = pen.near;
      Rigs.Pen.prototype.part.call(P, f, kind, off, size, o && o.m === 'neon' ? colour : dim(colour, lt), o);
    };
    return P;
  }
  function seen(ctx, p, r) {
    var v = ctx && ctx.viewer ? ctx.viewer() : null;
    return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[2] - p[2]) < r);
  }

  /* How the merchantman stands (the twist's client half keeps this): which
     Great Lamps burn in whose colour, where she is, and what she is doing. */
  var STATE = global.PBLamps = global.PBLamps || { on: false, lamps: [], ship: null };
  function lampOf(i) { return i === undefined || i === null ? '' : (STATE.lamps[i] || ''); }

  // ---------------------------------------------------------------- the sky
  var MOON = (function () { var v = [0.2, 0.40, 0.89], n = Math.hypot(v[0], v[1], v[2]); return [v[0] / n, v[1] / n, v[2] / n]; })();
  Rigs.register('lamps_sky', function (spec) {
    var stars = [], n = 520, band = [];
    for (var b0 = 0; b0 < 6; b0++) {
      var a0 = 0.5 + b0 * 0.42, q0 = [Math.cos(a0) * 0.9, Math.sin(a0) * 0.62 + 0.16, -Math.cos(a0) * 0.35 - Math.sin(a0) * 0.6];
      var l0 = Math.hypot(q0[0], q0[1], q0[2]);
      band.push([q0[0] / l0, q0[1] / l0, q0[2] / l0, (a0 - Math.PI / 2) * 0.75]);
    }
    for (var i = 0; i < n; i++) {
      var v, big = hash(i * 5.17);
      if (i < 280) {
        var az = hash(i * 1.37) * TAU, up = 0.05 + Math.pow(hash(i * 2.71), 1.4) * 0.95, h = Math.sqrt(1 - up * up);
        v = [Math.sin(az) * h, up, Math.cos(az) * h];
      } else {
        // the small ones crowd into the Milky Way
        var u = hash(i * 1.71) * 5, j = Math.floor(u), k = u - j, A = band[j], B = band[j + 1];
        v = [0, 1, 2].map(function (c) { return lerp(A[c], B[c], k) + (hash(i * 3.1 + c * 7.7) + hash(i * 6.3 + c * 2.9) - 1) * 0.17; });
        var l = Math.hypot(v[0], v[1], v[2]);
        v = [v[0] / l, v[1] / l, v[2] / l];
        big *= 0.62;
        if (v[1] < 0.04) v[1] = 0.04 + hash(i) * 0.2;
      }
      stars.push([v[0], v[1], v[2], 0.0015 + 0.0036 * big * big * big, 0.8 + hash(i * 3.3) * 3,
                  ['#ffffff', '#dfe8ff', '#bcd0ff', '#ffe9c8', '#ffd2b0'][Math.floor(hash(i * 9.1) * 5)]]);
    }
    return {
      radius: 4000,
      draw: function (pen, t) {
        var e = pen.eye;
        if (!e) return;
        var R = Math.min(640, ((pen.r && pen.r.far) || 900) * 0.62), i;
        // the Milky Way, arching over from the west to the north-east
        for (i = 0; i < band.length; i++) {
          var q = band[i];
          sprite(pen, e[0] + q[0] * R * 0.99, e[1] + q[1] * R * 0.99, e[2] + q[2] * R * 0.99, R * 0.66, R * 0.46, 'hl_milky', 0, q[3]);
        }
        for (i = 0; i < n; i++) {
          var s = stars[i], tw = 0.72 + 0.28 * Math.sin(t * s[4] + i);
          var d = s[3] * R * tw;
          pen.r.pushRaw('box', e[0] + s[0] * R, e[1] + s[1] * R, e[2] + s[2] * R, 0.6, 0.78, 0, d, d, d, Rigs.rgb(s[5]), 1, 0, 2, 0, null);
        }
        // the moon, its halo, and the road it lays on the sea
        var mx = e[0] + MOON[0] * R * 0.96, my = e[1] + MOON[1] * R * 0.96, mz = e[2] + MOON[2] * R * 0.96;
        sprite(pen, mx, my, mz, R * 0.62, R * 0.62, 'hl_glow_b', 0);
        sprite(pen, mx, my, mz, R * 0.112, R * 0.112, 'hl_moon', 2);
        var az2 = Math.atan2(MOON[0], MOON[2]), ca = Math.cos(az2), sa = Math.sin(az2);
        var ox = spec.p[0], oz = spec.p[2];
        for (i = 0; i < 90; i++) {
          var u = hash(i * 1.93), far = 118 + u * u * 460, ph = t * (0.8 + hash(i * 4.1)) + i * 1.7, cyc = Math.floor(ph / TAU);
          var wob = (hash(i * 7.3 + cyc * 13.1) - 0.5) * (10 + far * 0.14), g = Math.max(0, Math.sin(ph));
          if (g < 0.1) continue;
          var gx = e[0] + sa * far + ca * wob, gz = e[2] + ca * far - sa * wob;
          if (gz - oz < 116 && Math.abs(gx - ox) < 116) continue;
          pen.r.pushRaw('box', gx, -0.86, gz, 0, az2, 0, (2.2 + far * 0.022) * g, 0.04, 0.5 + far * 0.004, Rigs.rgb(i % 4 ? '#c8d8ff' : '#ffffff'), 0.5 + 0.4 * g, 0, 2, 0, null);
        }
        // now and then a star falls
        var every = 7.5, c = Math.floor(t / every), k = (t / every - c) * every;
        if (k < 1.1 && hash(c * 3.7) > 0.3) {
          var fa = hash(c * 1.9) * TAU, fu = 0.45 + hash(c * 2.3) * 0.4, hh = Math.sqrt(1 - fu * fu);
          var from = [e[0] + Math.sin(fa) * hh * R * 0.97, e[1] + fu * R * 0.97, e[2] + Math.cos(fa) * hh * R * 0.97];
          var dir = [Math.cos(fa + 0.6), -0.55, -Math.sin(fa + 0.6)], run = k / 1.1 * R * 0.5, tail = Math.min(run, R * 0.16) * (k < 0.8 ? 1 : (1.1 - k) / 0.3);
          var hd = [from[0] + dir[0] * run, from[1] + dir[1] * run, from[2] + dir[2] * run];
          streak(pen, hd, [hd[0] - dir[0] * tail, hd[1] - dir[1] * tail, hd[2] - dir[2] * tail], R * 0.006, 'hl_beam_w');
          sprite(pen, hd[0], hd[1], hd[2], R * 0.02, R * 0.02, 'hl_glow_w', 0);
        }
      }
    };
  });

  // -------------------------------------------------------------- the lamps
  Rigs.register('lamps_glows', function (spec) {
    var o = spec.p, list = spec.h || [];
    return {
      radius: 900,
      draw: function (pen, t) {
        var e = pen.eye;
        if (!e) return;
        for (var i = 0; i < list.length; i++) {
          var h = list[i], x = o[0] + h[0], y = h[1], z = o[2] + h[2];
          var d = Math.hypot(e[0] - x, e[1] - y, e[2] - z);
          var f = 1 + 0.05 * Math.sin(t * 7.1 + i * 2.3) + 0.04 * Math.sin(t * 13.7 + i * 5.1);
          var s = h[4] * f * (1 + clamp((d - 70) / 200, 0, 1) * 0.9);
          sprite(pen, x, y, z, s, s, 'hl_glow_' + h[3], 0.9);
        }
      }
    };
  });

  function flames(pen, x, y, z, s, t, seed, kind) {
    for (var i = 0; i < 4; i++) {
      var ph = t * (5.2 + i) + seed * 3.7 + i * 1.9;
      var w = s * (1.5 - i * 0.14) * (1 + 0.12 * Math.sin(ph)), h = s * (2.5 - i * 0.2) * (1 + 0.16 * Math.sin(ph * 1.3 + 1));
      var ox = Math.sin(ph * 0.7) * 0.16 * s + (i - 1.5) * 0.34 * s, oz = Math.cos(ph * 0.6 + i) * 0.3 * s;
      sprite(pen, x + ox, y + h * 0.42, z + oz, w, h, 'hl_flame_' + kind, 0.2, Math.sin(ph) * 0.07);
    }
    // sparks going up
    for (var k = 0; k < 5; k++) {
      var c = (t * (0.5 + hash(k + seed) * 0.4) + hash(k * 3.3 + seed)) % 1;
      pen.r.pushRaw('box', x + Math.sin(c * 9 + k) * s * 0.7, y + s * 1.4 + c * s * 4.2, z + Math.cos(c * 7 + k * 2) * s * 0.7, c * 6, c * 5, 0,
                    0.09 * s * (1 - c) + 0.03, 0.09 * s * (1 - c) + 0.03, 0.09 * s * (1 - c) + 0.03, Rigs.rgb(kind === 'b' ? '#a8d0ff' : kind === 'r' ? '#ff9080' : '#ffd070'), 1, 0, 2, 0, null);
    }
  }
  Rigs.register('lamps_fires', function (spec) {
    var o = spec.p, list = spec.f || [];
    return {
      radius: 700,
      draw: function (pen, t) {
        for (var i = 0; i < list.length; i++) {
          var f = list[i];
          if (pen.away([o[0] + f[0], f[1], o[2] + f[2]]) > 330) continue;
          flames(pen, o[0] + f[0], f[1] - 0.5 * f[3], o[2] + f[2], f[3], t, i * 1.7, 'a');
        }
      }
    };
  });
  Rigs.register('lamps_fire', function (spec) {
    var s = spec.s || 4, p = spec.p;
    return {
      radius: 500,
      draw: function (pen, t) {
        var who = lampOf(spec.great), kind = who ? CREW[who] : 'a';
        flames(pen, p[0], p[1], p[2], s, t, 0.4, kind);
        flames(pen, p[0] + 0.6, p[1], p[2] - 0.8, s * 0.8, t * 1.1, 2.9, kind);
        var b = 1 + 0.05 * Math.sin(t * 6.3) + 0.04 * Math.sin(t * 11.1);
        sprite(pen, p[0], p[1] + s * 1.3, p[2], s * 9 * b, s * 9 * b, 'hl_glow_' + kind, 1.5);
      }
    };
  });

  /* The wheel of lamps: an iron ring on chains, a lantern at every spoke,
     turning; the lamps burn every colour in turn. */
  Rigs.register('lamps_wheel', function (spec) {
    var r = spec.r || 6, n = spec.n || 12, hues = 'gawgpgagwgvg';
    return {
      radius: 60,
      draw: function (pen, t) {
        if (!pen.near) return;
        var f = frame(spec.p, t * 0.12, 1), P = lit(pen, [1.1, 0.95, 0.8]);
        pen.part(f, 'torus', [0, 0, 0], [r * 2, 1.6, r * 2], '#3a3228', { m: 'metal' });
        P.part(f, 'torus', [0, 0.1, 0], [r * 1.2, 1.0, r * 1.2], '#8a6a2a', { m: 'metal' });
        for (var i = 0; i < n; i++) {
          var a = i / n * TAU, x = Math.sin(a) * r, z = Math.cos(a) * r, g = hues[i % hues.length], c = GLOW[g];
          if (i % 2 === 0) P.part(f, 'box', [x / 2, 0, z / 2], [0.16, 0.16, r], '#6a5020', { ry: a, m: 'metal' });
          if (i % 3 === 0) pen.rod(point(f, [x, 0.1, z]), point(f, [0, 3.2, 0]), 0.09, '#2a2620');
          P.part(f, 'box', [x, -0.5, z], [0.9, 0.16, 0.9], '#3a3228');
          pen.part(f, 'box', [x, -1.1, z], [0.62, 1.05, 0.62], '#' + c.map(function (v) { return ('0' + Math.round(lerp(v, 255, 0.35)).toString(16)).slice(-2); }).join(''), { m: 'neon' });
          P.part(f, 'box', [x, -1.7, z], [0.8, 0.14, 0.8], '#3a3228');
          var q = point(f, [x, -1.1, z]);
          sprite(pen, q[0], q[1], q[2], 4.4, 4.4, 'hl_glow_' + g, 0.6);
        }
      }
    };
  });

  // ======================================================== what is painted
  if (T && T.registerPainter) {
    var ink = T.registerPainter;
    var star = function (ctx, x, y, r, n, inner, rot) {
      ctx.beginPath();
      for (var i = 0; i < n * 2; i++) {
        var a = i / (n * 2) * TAU + (rot || 0), q = i % 2 ? inner * r : r;
        ctx[i ? 'lineTo' : 'moveTo'](x + Math.sin(a) * q, y - Math.cos(a) * q);
      }
      ctx.closePath(); ctx.fill();
    };
    // the Pharos's frieze: ships coming home to a hand that holds a fire
    ink('hl_frieze', function (ctx) {
      ctx.fillStyle = '#5a3c2a'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#a8662e'; ctx.fillRect(0, 10, 128, 108);
      ctx.fillStyle = '#2a4a6a';
      for (var i = -1; i < 9; i++) { ctx.beginPath(); ctx.moveTo(i * 16, 104); ctx.quadraticCurveTo(i * 16 + 8, 88, i * 16 + 16, 104); ctx.lineTo(i * 16 + 16, 118); ctx.lineTo(i * 16, 118); ctx.fill(); }
      ctx.fillStyle = '#2a1a14';
      ctx.fillRect(58, 58, 12, 46); ctx.fillRect(52, 50, 24, 10);
      [52, 58, 65, 71].forEach(function (x, k) { ctx.fillRect(x, 30 + (k === 0 || k === 3 ? 6 : 0), 5, 24); });
      ctx.fillStyle = '#ffc050'; ctx.beginPath(); ctx.moveTo(64, 14); ctx.quadraticCurveTo(76, 34, 64, 50); ctx.quadraticCurveTo(52, 34, 64, 14); ctx.fill();
      ctx.strokeStyle = '#e8a040'; ctx.lineWidth = 2;
      for (var r = 0; r < 9; r++) { var a = -Math.PI + r * Math.PI / 8; ctx.beginPath(); ctx.moveTo(64 + Math.cos(a) * 22, 34 + Math.sin(a) * 20); ctx.lineTo(64 + Math.cos(a) * 32, 34 + Math.sin(a) * 26); ctx.stroke(); }
      [[20, 1], [106, -1]].forEach(function (s) {
        ctx.fillStyle = '#2a1a14'; ctx.beginPath(); ctx.moveTo(s[0] - 15, 86); ctx.lineTo(s[0] + 15, 86); ctx.lineTo(s[0] + 9, 98); ctx.lineTo(s[0] - 9, 98); ctx.fill();
        ctx.fillRect(s[0] - 1, 54, 2.4, 32);
        ctx.fillStyle = '#d8c8a0'; ctx.beginPath(); ctx.moveTo(s[0] + s[1] * 2, 56); ctx.quadraticCurveTo(s[0] + s[1] * 20, 70, s[0] + s[1] * 3, 82); ctx.fill();
      });
      ctx.fillStyle = '#3a261a';
      for (var k = 0; k < 16; k++) { ctx.fillRect(k * 8, (k % 2) * 4, 8, 4); ctx.fillRect(k * 8, 120 + (k % 2) * 4, 8, 4); }
    });
    // a matchbox's label
    ink('hl_matchbox', function (ctx) {
      ctx.fillStyle = '#c8a050'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#8a1e1c'; ctx.fillRect(5, 5, 118, 118);
      ctx.strokeStyle = '#d8b060'; ctx.lineWidth = 2; ctx.strokeRect(9, 9, 110, 110);
      ctx.fillStyle = '#d8b060'; star(ctx, 64, 66, 33, 16, 0.72);
      ctx.fillStyle = '#1c2a4a'; ctx.beginPath(); ctx.arc(64, 66, 23, 0, TAU); ctx.fill();
      ctx.fillStyle = '#d8d0b8'; ctx.beginPath(); ctx.moveTo(57, 84); ctx.lineTo(60, 56); ctx.lineTo(68, 56); ctx.lineTo(71, 84); ctx.fill();
      ctx.fillStyle = '#b02a24'; ctx.fillRect(58.6, 64, 10.8, 5); ctx.fillRect(57.6, 74, 12.8, 5);
      ctx.fillStyle = '#ffd060'; ctx.fillRect(60, 48, 8, 7);
      ctx.beginPath(); ctx.moveTo(60, 51); ctx.lineTo(42, 44); ctx.lineTo(42, 58); ctx.fill(); ctx.beginPath(); ctx.moveTo(68, 51); ctx.lineTo(86, 44); ctx.lineTo(86, 58); ctx.fill();
      ctx.fillStyle = '#e8d8a8'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.font = 'bold 13px Georgia, serif'; ctx.fillText("KEEPERS' FRIEND", 64, 22);
      ctx.font = 'bold 10px Georgia, serif'; ctx.fillText('SAFETY MATCHES', 64, 104); ctx.font = '8px Georgia, serif'; ctx.fillText('(FAIRLY SAFE)', 64, 114);
    });
    // willow pattern, with a lighthouse in it; and the samovar's chasing
    ink('hl_willow', function (ctx) {
      ctx.fillStyle = '#a89c88'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#28468c'; ctx.strokeStyle = '#28468c'; ctx.lineWidth = 2;
      for (var i = 0; i < 32; i++) { ctx.fillRect(i * 4, 0, 2, 9); ctx.fillRect(i * 4 + 2, 119, 2, 9); }
      for (var q = 0; q < 2; q++) {
        var x = q * 64;
        ctx.beginPath(); ctx.moveTo(x + 8, 108); ctx.quadraticCurveTo(x + 26, 88, x + 48, 108); ctx.fill();
        ctx.fillRect(x + 24, 56, 7, 40); ctx.fillRect(x + 21, 52, 13, 5); ctx.beginPath(); ctx.moveTo(x + 20, 50); ctx.lineTo(x + 27.5, 38); ctx.lineTo(x + 35, 50); ctx.fill();
        for (var w = 0; w < 5; w++) { ctx.beginPath(); ctx.moveTo(x + 52, 48); ctx.quadraticCurveTo(x + 42 + w * 5, 60, x + 40 + w * 6, 88 - (w % 2) * 8); ctx.stroke(); }
        ctx.beginPath(); ctx.arc(x + 52, 46, 7, 0, TAU); ctx.fill();
        [[8, 26], [44, 22]].forEach(function (b) { ctx.beginPath(); ctx.moveTo(x + b[0], b[1]); ctx.quadraticCurveTo(x + b[0] + 5, b[1] - 6, x + b[0] + 9, b[1]); ctx.quadraticCurveTo(x + b[0] + 13, b[1] - 6, x + b[0] + 18, b[1]); ctx.stroke(); });
      }
    });
    ink('hl_chased', function (ctx) {
      ctx.fillStyle = '#8a5e20'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#d8a44c'; ctx.lineWidth = 3;
      for (var i = 0; i < 8; i++) { ctx.beginPath(); ctx.arc(i * 16 + 8, 64, 20, Math.PI, TAU); ctx.stroke(); ctx.beginPath(); ctx.arc(i * 16, 64, 20, 0, Math.PI); ctx.stroke(); }
      ctx.fillStyle = '#d8a44c'; ctx.fillRect(0, 6, 128, 6); ctx.fillRect(0, 116, 128, 6);
      for (var j = 0; j < 16; j++) { ctx.beginPath(); ctx.arc(j * 8 + 4, 24, 2.4, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.arc(j * 8 + 4, 104, 2.4, 0, TAU); ctx.fill(); }
    });
    // a Fresnel lens, face on: the bull's eye and the rings of prisms round it
    ink('hl_fresnel', function (ctx) {
      ctx.beginPath(); ctx.arc(64, 64, 63, 0, TAU); ctx.clip();
      for (var r = 62; r > 14; r -= 6) {
        var g = ctx.createRadialGradient(64, 64, r - 6, 64, 64, r);
        g.addColorStop(0, 'rgba(120,200,235,0.10)'); g.addColorStop(0.55, 'rgba(200,240,255,0.34)'); g.addColorStop(0.9, 'rgba(255,255,255,0.75)'); g.addColorStop(1, 'rgba(60,120,170,0.55)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(64, 64, r, 0, TAU); ctx.arc(64, 64, r - 6, 0, TAU, true); ctx.fill();
      }
      var b = ctx.createRadialGradient(58, 56, 2, 64, 64, 15);
      b.addColorStop(0, 'rgba(255,255,255,0.95)'); b.addColorStop(0.5, 'rgba(190,232,250,0.6)'); b.addColorStop(1, 'rgba(110,180,220,0.4)');
      ctx.fillStyle = b; ctx.beginPath(); ctx.arc(64, 64, 14, 0, TAU); ctx.fill();
      ctx.strokeStyle = 'rgba(150,110,40,0.9)'; ctx.lineWidth = 2;
      for (var k = 0; k < 8; k++) { var a = k * TAU / 8; ctx.beginPath(); ctx.moveTo(64 + Math.cos(a) * 15, 64 + Math.sin(a) * 15); ctx.lineTo(64 + Math.cos(a) * 62, 64 + Math.sin(a) * 62); ctx.stroke(); }
    });
    // what comes out of the other side of it
    ink('hl_rainbow', function (ctx) {
      var cols = [[255, 60, 60], [255, 150, 40], [255, 230, 70], [70, 230, 110], [60, 170, 255], [120, 90, 255], [210, 90, 240]];
      cols.forEach(function (c, i) {
        var g = ctx.createLinearGradient(0, 0, 128, 0);
        g.addColorStop(0, rgba(c, 0)); g.addColorStop(0.3, rgba(c, 0.6)); g.addColorStop(0.7, rgba(c, 0.6)); g.addColorStop(1, rgba(c, 0));
        ctx.fillStyle = g; ctx.fillRect(0, 22 + i * 12, 128, 12.6);
      });
    });
    // the chapel's glass: a lamp in a storm, a foghorn in glory; and its rose
    [0, 1].forEach(function (which) {
      ink('hl_glass_' + which, function (ctx) {
        var bg = which ? ['#23508c', '#2f6aa8', '#3f86bc', '#23508c'] : ['#4a2a78', '#6a3a92', '#2a3f8c', '#8a3a6a'];
        for (var y = 0; y < 8; y++) for (var x = 0; x < 4; x++) { ctx.fillStyle = bg[(x * 3 + y * 5) % 4]; ctx.fillRect(x * 32, y * 16, 32, 16); }
        if (which) {
          ctx.fillStyle = '#d89a30'; ctx.beginPath(); ctx.moveTo(26, 88); ctx.lineTo(74, 78); ctx.lineTo(112, 58); ctx.lineTo(112, 108); ctx.lineTo(74, 92); ctx.fill();
          ctx.fillStyle = '#f0c050'; ctx.beginPath(); ctx.ellipse(112, 83, 9, 26, 0, 0, TAU); ctx.fill();
          ctx.strokeStyle = '#f0e0a0'; ctx.lineWidth = 5; [18, 30, 42].forEach(function (r) { ctx.beginPath(); ctx.arc(64, 44, r, Math.PI * 1.15, Math.PI * 1.85); ctx.stroke(); });
        } else {
          ctx.fillStyle = '#e8d8b0'; ctx.fillRect(50, 58, 28, 50); ctx.fillStyle = '#c03a30'; ctx.fillRect(50, 70, 28, 9); ctx.fillRect(50, 90, 28, 9);
          ctx.fillStyle = '#ffcc50'; ctx.fillRect(53, 40, 22, 17); ctx.fillStyle = 'rgba(255,214,96,0.75)';
          ctx.beginPath(); ctx.moveTo(53, 48); ctx.lineTo(0, 24); ctx.lineTo(0, 66); ctx.fill(); ctx.beginPath(); ctx.moveTo(75, 48); ctx.lineTo(128, 24); ctx.lineTo(128, 66); ctx.fill();
          ctx.fillStyle = '#3aa8a8'; for (var i = 0; i < 4; i++) { ctx.beginPath(); ctx.arc(i * 34 + 12, 122, 20, Math.PI, TAU); ctx.fill(); }
        }
        ctx.strokeStyle = '#14121c'; ctx.lineWidth = 3;
        for (var k = 0; k <= 4; k++) { ctx.beginPath(); ctx.moveTo(k * 32, 0); ctx.lineTo(k * 32, 128); ctx.stroke(); }
        for (var j = 0; j <= 8; j += 2) { ctx.beginPath(); ctx.moveTo(0, j * 16); ctx.lineTo(128, j * 16); ctx.stroke(); }
      });
    });
    ink('hl_rose', function (ctx) {
      ctx.fillStyle = '#141826'; ctx.fillRect(0, 0, 128, 128);
      var cols = ['#c83a4a', '#d8a030', '#3a7ac8', '#7a4ac8', '#2fa07a'];
      for (var ring = 0; ring < 3; ring++) for (var i = 0; i < 12; i++) {
        ctx.fillStyle = cols[(i * 2 + ring) % 5]; ctx.beginPath();
        var a0 = i / 12 * TAU + ring * 0.13, a1 = a0 + TAU / 12 - 0.06, r0 = 14 + ring * 16, r1 = r0 + 14;
        ctx.arc(64, 64, r1, a0, a1); ctx.arc(64, 64, r0, a1, a0, true); ctx.fill();
      }
      ctx.fillStyle = '#ffd060'; ctx.beginPath(); ctx.arc(64, 64, 11, 0, TAU); ctx.fill(); ctx.fillStyle = '#d8582a'; star(ctx, 64, 64, 9, 8, 0.5);
    });
    // the Cuckoo's face: every hour on it is lighting-up time
    ink('hl_clock', function (ctx) {
      ctx.fillStyle = '#6a3e20'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#a4977c'; ctx.beginPath(); ctx.arc(64, 64, 58, 0, TAU); ctx.fill();
      ctx.strokeStyle = '#3a2416'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(64, 64, 56, 0, TAU); ctx.stroke();
      ctx.lineWidth = 1.4; ctx.beginPath(); ctx.arc(64, 64, 38, 0, TAU); ctx.stroke();
      ctx.fillStyle = '#3a2416'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.font = 'bold 12px Georgia, serif';
      ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'].forEach(function (s, i) { var a = i / 12 * TAU; ctx.fillText(s, 64 + Math.sin(a) * 47, 64 - Math.cos(a) * 47); });
      ctx.font = 'bold 7px Georgia, serif'; ctx.fillText('LIGHTING-UP', 64, 82); ctx.fillText('TIME', 64, 90);
      ctx.fillStyle = '#b8862c'; star(ctx, 64, 46, 7, 5, 0.45);
    });
    // a barber's pole goes round: three stripes to the turn, three to the storey
    ink('hl_barber', function (ctx) {
      ctx.fillStyle = '#9a9cae'; ctx.fillRect(0, 0, 128, 128);
      for (var i = -4; i < 8; i++) {
        ctx.fillStyle = i % 2 ? '#8e2028' : '#28408c';
        ctx.beginPath(); ctx.moveTo(i * 32, 0); ctx.lineTo(i * 32 + 16, 0); ctx.lineTo(i * 32 + 16 + 64, 128); ctx.lineTo(i * 32 + 64, 128); ctx.fill();
      }
    });
    // moth wings: the Queen's (eyes and all), and any moth's
    ink('hl_wing', function (ctx) {
      ctx.fillStyle = '#b89868'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 7; i++) { ctx.strokeStyle = i % 2 ? '#7a5838' : '#d8c094'; ctx.lineWidth = 7; ctx.beginPath(); ctx.arc(0, 128, 30 + i * 18, -Math.PI / 2, 0); ctx.stroke(); }
      [[78, 50, 19], [40, 92, 12]].forEach(function (e) {
        [['#2a1c18', 1], ['#d8a83c', 0.78], ['#2f7f9a', 0.52], ['#120e14', 0.3]].forEach(function (c) { ctx.fillStyle = c[0]; ctx.beginPath(); ctx.arc(e[0], e[1], e[2] * c[1], 0, TAU); ctx.fill(); });
        ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(e[0] - e[2] * 0.2, e[1] - e[2] * 0.25, 2.2, 0, TAU); ctx.fill();
      });
      ctx.fillStyle = '#5a3c28'; ctx.fillRect(0, 0, 128, 7); ctx.fillRect(121, 0, 7, 128);
    });
    // the Prudence's stern: her windows, her name
    ink('hl_stern', function (ctx) {
      ctx.fillStyle = '#2c2030'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#b08430'; ctx.fillRect(0, 0, 128, 7); ctx.fillRect(0, 60, 128, 5); ctx.fillRect(0, 121, 128, 7);
      for (var i = 0; i < 5; i++) {
        ctx.fillStyle = '#d8963c'; ctx.fillRect(8 + i * 23, 14, 18, 40);
        ctx.fillStyle = '#2c2030'; ctx.fillRect(16 + i * 23, 14, 2, 40); ctx.fillRect(8 + i * 23, 32, 18, 2);
      }
      ctx.fillStyle = '#d8b04c'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.font = 'bold 21px Georgia, serif'; ctx.fillText('PRUDENCE', 64, 84); ctx.font = '11px Georgia, serif'; ctx.fillText('OF NOWHERE NEAR HERE', 64, 106, 116);
    });
  }

  // ================================================================ people
  /* The keepers and the wreckers are the map's mannequins (static/js/game/
     mannequin.js), painted with the light where they stand. */
  function folk(pen, f, o) { var M = global.Mannequin; return M ? M.draw(pen, f, o) : null; }
  function hats(name) { var F = global.PBFolk; return F && F.HATS[name] ? F.HATS[name] : name; }
  function M() { return global.Mannequin; }
  /* Where a spot of a rig's is: they are given from the rig itself. */
  function spotAt(spec, s) { return [spec.p[0] + s[0], spec.p[1] + s[1], spec.p[2] + s[2]]; }
  /* A lantern in somebody's hand, alight. */
  function lanternProp(glow, bright) {
    return function (pen, hand) {
      var c = GLOW[glow || 'g'];
      pen.part(hand, 'box', [0, -0.18, 0.1], [0.06, 0.36, 0.06], '#3a3c44');
      pen.part(hand, 'box', [0, -0.42, 0.1], [0.52, 0.12, 0.52], '#3a3c44', { m: 'metal' });
      pen.part(hand, 'box', [0, -0.8, 0.1], [0.4, 0.62, 0.4], '#' + c.map(function (v) { return ('0' + Math.round(v * 0.85).toString(16)).slice(-2); }).join(''), { m: 'neon' });
      pen.part(hand, 'box', [0, -1.16, 0.1], [0.56, 0.12, 0.56], '#3a3c44', { m: 'metal' });
      var q = point(hand, [0, -0.8, 0.1]);
      sprite(pen, q[0], q[1], q[2], (bright || 4.4), (bright || 4.4), 'hl_glow_' + (glow || 'g'), 0.5);
    };
  }
  var KEEPERS = [{ hat: 'sou', hatColour: '#e8b830' }, { hat: 'peaked', hatColour: '#1f2f4a' }, { hat: 'flatcap', hatColour: '#5a5a62', kit: ['neckerchief'] },
                 { hat: 'bowler' }, { hat: 'beanie', hatColour: '#b8443a' }];
  function dressed(look, more) {
    var o = {}, k;
    for (k in look) if (look.hasOwnProperty(k)) o[k] = look[k];
    if (typeof o.hat === 'string') o.hat = hats(o.hat);
    for (k in more) if (more.hasOwnProperty(k)) o[k] = more[k];
    return o;
  }

  /* A keeper on the rounds: down one flight, along, up the next, a lamp in
     the hand -- there and back, stopping to look at each lamp. */
  Rigs.register('lamps_keeper', function (spec) {
    var path = (spec.spots || []).map(function (s) { return spotAt(spec, s); }), legs = [], total = 0, seed = spec.seed || 0;
    for (var i = 0; i + 1 < path.length; i++) {
      var L = Math.hypot(path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1], path[i + 1][2] - path[i][2]);
      legs.push(L); total += L;
    }
    var speed = 5.2, rest = 3.5, lap = (total / speed + rest) * 2;
    return {
      radius: 90,
      draw: function (pen, t) {
        if (!pen.near || path.length < 2) return;
        var c = (t + seed * 13.7) % lap, back = c > lap / 2;
        if (back) c -= lap / 2;
        var d = clamp((c - rest) * speed, 0, total), go = d > 0 && d < total, w = back ? total - d : d, k = 0;
        while (k < legs.length - 1 && w > legs[k]) { w -= legs[k]; k++; }
        var a = path[k], b = path[k + 1], u = legs[k] ? w / legs[k] : 0;
        var p = [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
        var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + (back ? Math.PI : 0);
        // up the stairs a tread at a time
        if (Math.abs(b[1] - a[1]) > 1) p[1] = a[1] + Math.ceil((b[1] - a[1]) * u / 0.8 - 0.02) * 0.8;
        var o = dressed(KEEPERS[seed % KEEPERS.length], { t: t, seed: seed });
        o = M() ? M().merge(go ? M().walk(d * 1.15, 0.42) : M().idle(t, seed), o) : o;
        o.ra = -1.15; o.hold = lanternProp('g', 6);
        o.holdL = function (pn, h) { pn.part(h, 'cyl', [0, -0.35, 0.05], [0.6, 0.6, 0.6], '#d07a40', { m: 'metal' }); pn.part(h, 'cone', [0, 0.1, 0.05], [0.6, 0.4, 0.6], '#d07a40', { m: 'metal' }); };
        folk(lit(pen, [0.95, 0.72, 0.46]), frame(p, yaw, 1), o);
      }
    };
  });

  /* Standing or sitting about, by what each spot says they are doing. */
  function company(kind, looks) {
    Rigs.register(kind, function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 34,
        draw: function (pen, t) {
          if (!pen.near || !M()) return;
          var P = lit(pen, spec.lt);
          (spec.spots || []).forEach(function (s, i) {
            var k = seed * 3.1 + i * 1.7, o = dressed(looks[(i + seed) % looks.length], { t: t, seed: k }), what = s[4];
            var f = frame(spotAt(spec, s), s[3], 1), m = M().idle(t, k);
            if (what === 'sit' || what === 'stool') {
              m = M().merge(m, M().sip(t, k), { sit: 'chair', seat: what === 'stool' ? 1.95 : 1.55, hold: 'mug' });
              if (i % 2) m = M().merge(m, M().talk(t, k, 1));
            } else if (what === 'log') {
              m = M().merge(m, { sit: 'chair', seat: 0 }, i % 2 ? M().talk(t, k, 1) : M().sip(t, k), i % 2 ? {} : { hold: 'mug' });
              f = frame([f.p[0], f.p[1] - 1.2, f.p[2]], s[3], 1); m.seat = 1.2;
            } else if (what === 'glass') {
              m = M().merge(m, { aimR: [-0.12, 2.76, 1.4], aimL: [0.12, 2.74, 1.4], turn: Math.sin(t * 0.4) * 0.5 });
            } else if (what === 'bar') {
              m = M().merge(m, { aimR: [-0.3, 1.0 + Math.sin(t * 5) * 0.06, 1.5], aimL: [0.4, 1.0, 1.4], hold: 'mug', nod: 0.25, twist: Math.sin(t * 2.4) * 0.12 });
            } else if (what === 'table') {
              m = M().merge(m, { aimR: [-0.9 + Math.sin(t * 0.9) * 0.5, 0.75, 1.5], lean: 0.22, nod: 0.3 });
            } else if (what === 'lamp') {
              m = M().merge(m, { ra: -1.5 + Math.sin(t * 1.1) * 0.06, hold: lanternProp('g', 5.5), turn: Math.sin(t * 0.6) * 0.6 });
            } else if (what === 'hold') {
              m = M().merge(m, { ra: -1.7 + Math.sin(t * 1.4) * 0.12, rx: 0.2, hold: lanternProp('gpcvn'.charAt(Math.floor(t / 4) % 5), 5.5) });
            } else {
              m = M().merge(m, M().talk(t, k, 1));
            }
            var fr = folk(P, f, M().merge(m, o));
            if (fr && what === 'glass') P.rod(point(fr.trunk, [-0.02, 2.74, 0.78]), point(fr.trunk, [-0.1, 2.84, 2.4]), 0.24, '#c8a040', { m: 'metal' });
          });
        }
      };
    });
  }
  company('lamps_drinkers', [KEEPERS[2], KEEPERS[1], KEEPERS[4], KEEPERS[3], { hat: 'bandana', hatColour: '#2a6a5a', kit: ['apron'] }]);
  company('lamps_seller', [{ hat: 'straw' }, { hat: 'beret', hatColour: '#6a2a5a', kit: [{ k: 'scarf', c: '#d8a040' }] }, { hat: 'tophat', band: '#d8a040' }]);
  company('lamps_wreckers', [{ hat: 'tricorn', band: '#d8b040' }, { hat: 'bandana', hatColour: '#8a2a2a', kit: ['neckerchief'] }, { hat: 'beanie', hatColour: '#3a4a6a' }, { hat: 'tricorn', hatColour: '#4a2e1e' }]);
  company('lamps_smugglers', [{ hat: 'tricorn' }, { hat: 'beanie', hatColour: '#5a6a3a', kit: ['neckerchief'] }]);

  /* The lamplighter in the yard, filling cans and carrying them across. */
  Rigs.register('lamps_lighter', function (spec) {
    var w = spec.w || 3, seed = spec.seed || 0;
    return {
      radius: 24,
      draw: function (pen, t) {
        if (!pen.near || !M()) return;
        var c = (t * 0.16 + seed * 0.4) % 2, side = c < 1 ? 1 : -1, u = c % 1, k = smooth((u - 0.3) / 0.7), x = lerp(-w, w, side > 0 ? k : 1 - k), walking = u > 0.3;
        var f = frame([spec.p[0] + x, spec.p[1], spec.p[2]], walking ? side * Math.PI / 2 : 0.2, 1);
        var o = M().merge(walking ? M().walk(k * w * 2 * 1.15, 0.45) : M().merge(M().idle(t, seed), { lean: 0.5, aimR: [-0.4, 0.4, 1.4], aimL: [0.4, 0.4, 1.4] }),
                          dressed(KEEPERS[(seed + 1) % 5], { t: t }));
        if (walking) { o.ra = -0.1; o.hold = function (pn, h) { pn.part(h, 'cyl', [0, -0.5, 0], [0.9, 0.9, 0.9], '#d07a40', { m: 'metal' }); }; }
        folk(lit(pen, spec.lt), f, o);
      }
    };
  });

  /* The keeper who is afraid of the dark: a heap of blanket that shakes, two
     hands and the top of a nightcap; now and then a look out. */
  Rigs.register('lamps_afraid', function (spec) {
    return {
      radius: 16,
      draw: function (pen, t) {
        if (!pen.near) return;
        var P = lit(pen, spec.lt), shake = Math.sin(t * 31) * 0.03, look = smooth((Math.sin(t * 0.5) - 0.72) * 6);
        var f = frame([spec.p[0] + shake, spec.p[1], spec.p[2]], 0, 1);
        P.part(f, 'box', [0, 0.35, 0.5], [3.3, 0.9 + 0.04 * Math.sin(t * 2.2), 4.6], '#6a7ac8');
        P.part(f, 'box', [0, 0.95, -0.4], [2.4, 0.7, 2.4], '#7484d0');
        P.part(f, 'box', [0, 0.5, -2.0], [3.0, 0.6, 0.5], '#e8e4da');
        [-0.7, 0.7].forEach(function (x) { P.part(f, 'box', [x, 0.86, -2.0], [0.5, 0.34, 0.34], '#e8d9b8'); });
        P.part(f, 'rhead', [0, 0.55 + look * 0.8, -2.5], [1.2, 1.1, 1.1], '#e8d9b8');
        P.part(f, 'cone', [0, 1.3 + look * 0.8, -2.5], [1.2, 1.1, 1.2], '#c84a4a', { rx: -0.3 });
        P.part(f, 'sph', [0, 1.8 + look * 0.8, -2.72], [0.3, 0.3, 0.3], '#f4f0e6');
      }
    };
  });

  /* The storekeeper, going along the racks with a ladder on the shoulder. */
  Rigs.register('lamps_storekeeper', function (spec) {
    var w = spec.w || 10;
    return {
      radius: 30,
      draw: function (pen, t) {
        if (!pen.near || !M()) return;
        var c = (t * 0.075) % 2, dir = c < 1 ? 1 : -1, u = c % 1, k = clamp((u - 0.12) / 0.76, 0, 1), x = lerp(-w, w, dir > 0 ? k : 1 - k);
        var go = k > 0 && k < 1, f = frame([spec.p[0] + x, spec.p[1], spec.p[2]], dir * Math.PI / 2, 1);
        var o = M().merge(go ? M().walk(k * w * 2 * 1.15, 0.4) : M().idle(t, 4), dressed(KEEPERS[3], { t: t, la: -1.2, holdL: lanternProp('v', 5), ra: -2.4 }));
        var P = lit(pen, spec.lt);
        folk(P, f, o);
        for (var s = -1; s <= 1; s += 2) P.part(f, 'box', [-1.3 + s * 0.35, 4.7, -0.4], [0.16, 0.16, 7.4], '#a67c52');
        for (var i = 0; i < 7; i++) P.part(f, 'box', [-1.3, 4.7, -3.6 + i * 1.06], [0.7, 0.12, 0.16], '#8b633e');
      }
    };
  });

  // ============================================================== the lights
  /* A lighthouse's beam: a long sprite going round, a second one behind it
     (n: 2), and a flash when it comes past your eye.  Once its Great Lamp is
     lit it burns in that crew's colour; while the Prudence is steering in,
     every one that is lit swings round and points at her. */
  Rigs.register('lamps_beam', function (spec) {
    var n = spec.n || 1, L = spec.len || 180, sp = spec.sp || 0.4, seed = spec.seed || 0, wide = spec.w || L * 0.17;
    var held = null, aim = 0;
    return {
      radius: L + 40,
      draw: function (pen, t) {
        var who = lampOf(spec.great), hue = who ? CREW[who] : (spec.hue || 'w'), p = spec.p;
        var a = t * sp + seed * 1.9, dt = held === null ? 0 : clamp(t - held, 0, 0.1), target = STATE.aim;
        held = t;
        aim = clamp(aim + (target && who ? dt : -dt) * 0.9, 0, 1);
        if (aim > 0 && target) {
          var to = Math.atan2(target[0] - p[0], target[2] - p[2]);
          a = a + wrap(to - a) * smooth(aim);
        }
        var drop = (spec.tilt || -0.03) - (aim > 0 && target ? aim * clamp((p[1] - target[1]) / Math.max(40, Math.hypot(target[0] - p[0], target[2] - p[2])), 0, 0.6) : 0);
        var e = pen.eye, flash = 0;
        for (var i = 0; i < n; i++) {
          var b = a + i * TAU / n, c = Math.cos(drop), fade = i ? 1 - smooth(aim) : 1;
          if (fade < 0.05) continue;
          var d = [Math.sin(b) * c, Math.sin(drop), Math.cos(b) * c], far = L * (0.35 + 0.65 * fade);
          streak(pen, p, [p[0] + d[0] * far, p[1] + d[1] * far, p[2] + d[2] * far], wide, 'hl_beam_' + (hue === 'r' || hue === 'b' ? hue : 'w'));
          if (e) {
            var ex = e[0] - p[0], ey = e[1] - p[1], ez = e[2] - p[2], el = Math.hypot(ex, ey, ez) || 1;
            flash = Math.max(flash, Math.pow(Math.max(0, (ex * d[0] + ey * d[1] + ez * d[2]) / el), 50));
          }
        }
        var s = (spec.w ? 3 : 15) * (1 + flash * 2.2) * (1 + 0.03 * Math.sin(t * 9 + seed));
        sprite(pen, p[0], p[1], p[2], s, s, 'hl_glow_' + (hue === 'w' ? 'w' : hue), 2.5);
        if (flash > 0.1) sprite(pen, p[0], p[1], p[2], s * 1.7 * flash, s * 1.7 * flash, 'hl_glow_w', 3);
      }
    };
  });

  /* A Great Lamp: on its stand a lens that is clear and only just alight
     until somebody lights it, and then burns red or blue.  While the
     merchantman is in sight a ring on the ground shows where to stand, and a
     thread of light over it where to run. */
  Rigs.register('lamps_great', function (spec) {
    var i = spec.i;
    return {
      radius: 120,
      draw: function (pen, t) {
        var who = lampOf(i), p = spec.p, f = frame(p, 0, 1), c = who ? CREW[who] : 'w', col = who === 'red' ? '#d83428' : who === 'blue' ? '#3468d8' : '#a89468';
        pen.part(f, 'cyl', [0, 0.12, 0], [1.5, 0.24, 1.5], '#b8862c', { m: 'metal' });
        pen.part(f, 'hexprism', [0, 1.0, 0], [1.34, 1.6, 1.34], who ? col : '#8ab8c8', { m: who ? 'neon' : 'glass', a: who ? 1 : 0.5, ry: t * 0.5 });
        if (!who) pen.part(f, 'teardrop', [0, 0.9 + 0.03 * Math.sin(t * 8 + i), 0], [0.4, 0.8, 0.4], '#d8a040', { m: 'neon' });
        pen.part(f, 'cone', [0, 2.1, 0], [1.7, 0.7, 1.7], '#b8862c', { m: 'metal' });
        pen.part(f, 'torus', [0, 2.6, 0], [0.6, 0.5, 0.6], '#3a3c44', { m: 'metal', rx: Math.PI / 2 });
        // the lever: up, or thrown
        var lev = child(f, [0.95, -0.5, 0.2], who ? 0.7 : -0.5, 0, 0);
        pen.part(lev, 'box', [0, 0.6, 0], [0.16, 1.2, 0.16], '#3a3c44', { m: 'metal' });
        pen.part(lev, 'sph', [0, 1.25, 0], [0.4, 0.4, 0.4], '#b02a24');
        var g = (who ? 9 : 4) * (1 + 0.05 * Math.sin(t * 6 + i));
        sprite(pen, p[0], p[1] + 1.0, p[2], g, g, 'hl_glow_' + c, 1.1);
        if (!STATE.on) return;
        var at = [p[0] + (spec.dx || 0), p[1] + (spec.floor || -2.9), p[2] + (spec.dz || 0)], mine = STATE.team && who === STATE.team;
        var ring = frame(at, t * 0.8, 1), pulse = 0.5 + 0.5 * Math.sin(t * 5 + i), rc = who ? col : '#d8b060';
        pen.part(ring, 'torus', [0, 0.14, 0], [6.4 + (mine ? 0 : pulse * 0.5), 1.0, 6.4 + (mine ? 0 : pulse * 0.5)], rc, { m: 'neon', a: mine ? 0.45 : 0.9 });
        if (!mine) {
          for (var k = 0; k < 3; k++) pen.part(ring, 'box', [Math.sin(k * TAU / 3) * 2.6, 0.12, Math.cos(k * TAU / 3) * 2.6], [0.5, 0.06, 1.2], rc, { m: 'neon', a: 0.8, ry: k * TAU / 3 });
        }
        var hold = (STATE.hold || {})[i];
        if (hold) {
          for (var q = 0; q < 16; q++) if (q / 16 < hold.k) pen.part(ring, 'box', [Math.sin(q / 16 * TAU) * 3.2, 0.5, Math.cos(q / 16 * TAU) * 3.2], [0.5, 0.5, 0.5], hold.team === 'red' ? '#ff5040' : '#4a8aff', { m: 'neon' });
        }
        pen.part(frame(at, 0, 1), 'cyl', [0, 30, 0], [0.9, 60, 0.9], rc, { m: 'neon', a: mine ? 0.06 : 0.14 + 0.08 * pulse });
      }
    };
  });

  /* Little lanterns on a line over the street. */
  Rigs.register('lamps_string', function (spec) {
    var a = spec.p, b = spec.q, hues = spec.hues || 'gagag', n = hues.length * 2, sag = spec.sag || 2;
    return {
      radius: 30,
      draw: function (pen, t) {
        if (!pen.near) return;
        var prev = null;
        for (var i = 0; i <= n; i++) {
          var u = i / n, sw = Math.sin(t * 1.1 + a[0] * 0.3 + u * 2) * 0.35 * Math.sin(u * Math.PI);
          var q = [lerp(a[0], b[0], u) + sw, lerp(a[1], b[1], u) - Math.sin(u * Math.PI) * sag, lerp(a[2], b[2], u)];
          if (prev) pen.rod(prev, q, 0.07, '#2a2620', null, 'box');
          if (i % 2) {
            var g = hues[(i - 1) / 2], c = GLOW[g], f = child(frame(q, 0, 1), [0, 0, 0], Math.sin(t * 1.9 + i) * 0.14, 0, sw * 0.5);
            pen.part(f, 'box', [0, -0.35, 0], [0.06, 0.5, 0.06], '#2a2620');
            pen.part(f, i % 4 === 1 ? 'sph' : 'cyl', [0, -1.1, 0], [0.95, 1.1, 0.95], rgbHex(c, 0.84), { m: 'neon' });
            pen.part(f, 'cyl', [0, -0.55, 0], [0.5, 0.12, 0.5], '#4a3a20');
            var w = point(f, [0, -1.1, 0]);
            sprite(pen, w[0], w[1], w[2], 4.2, 4.2, 'hl_glow_' + g, 0.6);
          }
          prev = q;
        }
      }
    };
  });
  function rgbHex(c, k) { return '#' + c.map(function (v) { return ('0' + Math.round(v * k).toString(16)).slice(-2); }).join(''); }

  /* Points that wink: the lanterns on the racks, the heap under the glass. */
  Rigs.register('lamps_twinkle', function (spec) {
    var n = spec.n || 16, w = spec.w || 5, h = spec.h || 3, d = spec.d || 1, seed = spec.seed || 0, hues = 'gwapcvbn';
    return {
      radius: w + 30,
      draw: function (pen, t) {
        if (!pen.near || pen.away(spec.p) > 75) return;
        for (var i = 0; i < n; i++) {
          var ph = t * (0.5 + hash(i + seed) * 0.7) + hash(i * 3.3 + seed) * 9, c = Math.floor(ph), k = Math.sin((ph - c) * Math.PI);
          if (k < 0.25) continue;
          var x = (hash(i * 1.7 + c * 2.9 + seed) - 0.5) * 2 * w, y = (hash(i * 4.1 + c * 1.3 + seed) - 0.5) * 2 * h, z = (hash(i * 2.3 + c * 5.9 + seed) - 0.5) * 2 * d;
          sprite(pen, spec.p[0] + x, spec.p[1] + y, spec.p[2] + z, 1.7 * k, 1.7 * k, 'hl_glow_' + hues[(i + c) % 8], 0.9);
        }
      }
    };
  });

  /* Moths: two wings and a body each, no lamp without some. */
  Rigs.register('lamps_moths', function (spec) {
    var o = spec.p, list = spec.m || [];
    return {
      radius: 900,
      blocks: true,
      draw: function (pen, t) {
        for (var i = 0; i < list.length; i++) {
          var m = list[i], at = [o[0] + m[0], m[1], o[2] + m[2]], d = pen.away(at);
          if (d > 62) continue;
          for (var k = 0; k < (d < 30 ? 4 : 2); k++) {
            var s = i * 3.7 + k * 2.1, a = t * (1.3 + 0.5 * hash(s)) * (k % 2 ? 1 : -1) + s, r = 1.5 + 0.9 * Math.sin(t * 2.3 + s) + 0.5 * hash(s * 3);
            var p = [at[0] + Math.sin(a) * r, at[1] + 0.3 + Math.sin(t * 3.1 + s * 2) * 0.8, at[2] + Math.cos(a) * r];
            var f = frame(p, a + Math.PI / 2 * (k % 2 ? 1 : -1), 1), flap = Math.sin(t * 34 + s) * 0.9, c = ['#e8d8b0', '#c8b898', '#d8c8e0', '#b8a888'][(i + k) % 4];
            pen.part(f, 'box', [0, 0, 0], [0.09, 0.09, 0.34], '#8a7656');
            for (var e = -1; e <= 1; e += 2) pen.part(child(f, [e * 0.04, 0.03, 0], 0, 0, e * flap), 'box', [e * 0.2, 0, 0], [0.38, 0.03, 0.34], c, { m: 'neon' });
          }
        }
      }
    };
  });

  /* The Queen: as wide as a cart, her eyes on her wings, going slowly round
     the one lamp that is big enough, or sat on it. */
  Rigs.register('lamps_queen', function (spec) {
    var seed = spec.seed || 0;
    return {
      radius: 40,
      blocks: true,
      draw: function (pen, t) {
        var c = (t + seed * 9) % 46, sat = c > 30, k = sat ? smooth((c - 30) / 3) * (1 - smooth((c - 43) / 3)) : 0;
        var a = t * 0.55 + seed, r = lerp(7.5 + Math.sin(t * 0.7) * 1.6, 1.9, k), p = spec.p;
        var at = [p[0] + Math.sin(a * (1 - k) + k * 2.4) * r, p[1] + lerp(0.6 + Math.sin(t * 0.9) * 2.0, 0.4, k), p[2] + Math.cos(a * (1 - k) + k * 2.4) * r];
        var yaw = k > 0.5 ? 2.4 + Math.PI : a + Math.PI / 2, f = frame(at, yaw, 1.15), flap = lerp(Math.sin(t * 5.2) * 0.75, 0.18 + Math.sin(t * 0.9) * 0.16, k);
        if (k > 0) f = child(f, [0, 0, 0], -1.15 * k, 0, 0);
        pen.part(f, 'box', [0, 0, 0.9], [1.0, 1.0, 1.1], '#d8c0a0');
        pen.part(f, 'box', [0, 0, -0.5], [1.15, 1.1, 1.8], '#b89a74');
        for (var i = 0; i < 4; i++) pen.part(f, 'box', [0, -0.05, -1.7 - i * 0.62], [1.0 - i * 0.17, 0.9 - i * 0.14, 0.62], i % 2 ? '#e0cca8' : '#8a6a4a');
        for (var e = -1; e <= 1; e += 2) {
          pen.part(f, 'box', [e * 0.42, 0.2, 1.5], [0.32, 0.36, 0.2], '#1a1418');
          pen.part(child(f, [e * 0.3, 0.5, 1.4], -0.7, e * 0.5, 0), 'box', [0, 0.1, 0.9], [0.3, 0.06, 1.8], '#e8d8b8');
          var fore = child(f, [e * 0.5, 0.35, 0.2], 0, e * 0.22, e * flap), hind = child(f, [e * 0.5, 0.25, -1.0], 0, e * 0.55, e * flap * 0.8);
          pen.part(fore, 'box', [e * 2.7, 0, 0.1], [5.2, 0.12, 3.4], '#b89868', { dec: 'hl_wing', dw: true, m: 'neon' });
          pen.part(hind, 'box', [e * 1.9, 0, -0.9], [3.6, 0.1, 3.0], '#a88858', { dec: 'hl_wing', dw: true, m: 'neon' });
        }
        // dust off her wings
        for (var q = 0; q < 7; q++) {
          var u = (t * 0.25 + hash(q * 3.1 + seed)) % 1;
          sprite(pen, at[0] + Math.sin(q * 2.4 + t * 0.3) * (1.5 + u * 3), at[1] - u * 7, at[2] + Math.cos(q * 1.9 + t * 0.2) * (1.5 + u * 3), 0.7 * (1 - u), 0.7 * (1 - u), 'hl_glow_g', 0);
        }
      }
    };
  });

  // ============================================================ the machines
  /* Steam out of a spout (with the lamp's light in it), smoke from a stack. */
  function puffs(name, colour, glow) {
    Rigs.register(name, function (spec) {
      var s = spec.s || 1, seed = spec.seed || 0, lt = spec.lt || [0.9, 0.85, 0.8];
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var P = lit(pen, glow ? [1, 0.95, 0.85] : lt);
          for (var i = 0; i < 8; i++) {
            var u = (t * 0.16 + i / 8 + hash(i + seed) * 0.05) % 1, r = (0.6 + u * 2.6) * s;
            var x = Math.sin(i * 2.1 + seed + t * 0.15) * u * 1.6 * s + u * u * 5 * s, z = Math.cos(i * 1.7 + seed) * u * 1.4 * s;
            P.part(frame([spec.p[0] + x, spec.p[1] + u * 9 * s, spec.p[2] + z], i, 1), 'sph', [0, 0, 0], [r, r * 0.85, r], colour, { a: 0.34 * (1 - u) * Math.min(1, u * 8) });
          }
          if (spec.glow) sprite(pen, spec.p[0], spec.p[1], spec.p[2], 5, 5, 'hl_glow_g', 0.5);
        }
      };
    });
  }
  puffs('lamps_steam', '#f4f2ee', true);
  puffs('lamps_smoke', '#9a98a4', false);

  /* The funicular: two cars on one rope, a keeper in each with the oil. */
  Rigs.register('lamps_funicular', function (spec) {
    var a = spec.p, b = spec.q, pitch = Math.atan2(b[1] - a[1], Math.hypot(b[0] - a[0], b[2] - a[2])), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
    return {
      radius: 40,
      draw: function (pen, t) {
        if (!pen.near) return;
        var c = (t * 0.045 + (spec.up ? 0.5 : 0)) % 1, k = c < 0.5 ? smooth((c - 0.08) / 0.34) : 1 - smooth((c - 0.58) / 0.34);
        var p = [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)], P = lit(pen, [0.8, 0.72, 0.7]), f = frame(p, yaw, 1);
        var tilt = child(f, [0, 0.2, 0], -pitch, 0, 0), col = spec.up ? '#3a6ab8' : '#b83a34';
        P.part(tilt, 'box', [0, 0, 0], [4.6, 0.4, 3.4], '#3a3c44', { m: 'metal' });
        for (var w = -1; w <= 1; w += 2) for (var z = -1; z <= 1; z += 2) P.part(tilt, 'cyl', [w * 1.8, -0.35, z * 1.1], [0.9, 0.3, 0.9], '#5a5c64', { m: 'metal', rz: Math.PI / 2 });
        P.part(f, 'box', [0, 1.3, 0], [4.2, 0.4, 3.0], '#6a4a30');
        P.part(f, 'box', [0, 2.3, 1.45], [4.2, 1.8, 0.2], col); P.part(f, 'box', [0, 2.3, -1.45], [4.2, 1.8, 0.2], col);
        P.part(f, 'box', [2.0, 2.3, 0], [0.2, 1.8, 2.8], col); P.part(f, 'box', [-2.0, 2.3, 0], [0.2, 1.8, 2.8], col);
        for (w = -1; w <= 1; w += 2) for (z = -1; z <= 1; z += 2) P.part(f, 'box', [w * 1.95, 4.9, z * 1.4], [0.2, 5.2, 0.2], '#c89a3a', { m: 'metal' });
        P.part(f, 'box', [0, 7.6, 0], [4.8, 0.3, 3.6], col); P.part(f, 'box', [0, 7.95, 0], [3.6, 0.4, 2.4], '#e8dcc0');
        pen.part(f, 'box', [0, 6.9, 0], [0.7, 0.8, 0.7], '#dcae68', { m: 'neon' });
        var q = point(f, [0, 6.9, 0]);
        sprite(pen, q[0], q[1], q[2], 7, 7, 'hl_glow_g', 0.8);
        folk(lit(pen, [1, 0.8, 0.55]), child(f, [-0.8, 1.5, 0], 0, 0, 0), dressed(KEEPERS[spec.up ? 1 : 0], M() ? M().merge(M().idle(t, 3), { t: t, ra: k > 0.02 && k < 0.98 ? -2.4 : -0.2, rx: 0.3 + Math.sin(t * 6) * 0.2 }) : {}));
        for (var i = 0; i < 3; i++) P.part(f, 'cyl', [1.1, 2.1 + (i > 1 ? 1.1 : 0), (i - 0.5) * 1.0 * (i > 1 ? 0 : 1)], [0.9, 1.1, 0.9], '#d07a40', { m: 'metal' });
        P.rod([p[0], p[1] + 0.6, p[2]], [b[0], b[1] + 1.6, b[2]], 0.12, '#2a2a30');
      }
    };
  });

  /* A well of light: drops of it going up instead of down. */
  Rigs.register('lamps_fountain', function (spec) {
    return {
      radius: 20,
      draw: function (pen, t) {
        if (!pen.near) return;
        for (var i = 0; i < 26; i++) {
          var u = (t * (0.28 + 0.12 * hash(i)) + hash(i * 3.7)) % 1, a = i * 2.4 + t * 0.4, r = 0.4 + 1.7 * Math.sin(u * Math.PI) * hash(i * 1.9);
          var p = [spec.p[0] + Math.sin(a) * r, spec.p[1] + u * 7.5, spec.p[2] + Math.cos(a) * r], s = 1.1 * (1 - u) + 0.2;
          sprite(pen, p[0], p[1], p[2], s, s, 'hl_glow_' + (i % 5 ? 'c' : 'w'), 0);
        }
        sprite(pen, spec.p[0], spec.p[1] + 0.8, spec.p[2], 9, 6, 'hl_glow_c', 0);
      }
    };
  });

  /* A wisp out of the spout: he has left a note, and one eye on the shop. */
  Rigs.register('lamps_genie', function (spec) {
    return {
      radius: 20,
      draw: function (pen, t) {
        if (!pen.near) return;
        for (var i = 0; i < 12; i++) {
          var u = (t * 0.13 + i / 12) % 1, r = 0.5 + u * 1.6;
          sprite(pen, spec.p[0] + 0.3 + Math.sin(u * 7 + t * 0.7) * u * 1.3, spec.p[1] + u * 5.2, spec.p[2] + Math.cos(u * 5 + t * 0.5) * u * 0.6, r * (1.1 - u * 0.6), r * (1.1 - u * 0.6), 'hl_glow_v', 0);
        }
        var c = t % 13;
        if (c < 2.4) {
          var k = smooth(c / 0.5) * (1 - smooth((c - 1.9) / 0.5)), e = pen.eye || spec.p, yaw = Math.atan2(e[0] - spec.p[0], e[2] - spec.p[2]);
          var f = frame([spec.p[0] + 0.5, spec.p[1] + 4.2, spec.p[2]], yaw, k);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'sph', [s * 0.55, 0, 0], [0.8, c > 1.1 && c < 1.3 && s > 0 ? 0.1 : 0.9, 0.5], '#d8c8f0', { m: 'neon' });
            pen.part(f, 'sph', [s * 0.55 + Math.sin(t * 2) * 0.1, -0.05, 0.22], [0.34, c > 1.1 && c < 1.3 && s > 0 ? 0.05 : 0.42, 0.2], '#2a1440');
          }
        }
      }
    };
  });

  /* The organ of horns: one after another they breathe in, shake, and let go
     a note you can see. */
  Rigs.register('lamps_horns', function (spec, ctx) {
    var hs = spec.horns || [], blown = -1;
    return {
      radius: 34,
      update: function (dt, t) {
        var c = Math.floor(t / 7);
        if (c !== blown) { blown = c; if (seen(ctx, spec.p, 46) && ctx.sound) ctx.sound('pb_lamps_horn', spec.p, 0.34); }
      },
      draw: function (pen, t) {
        if (!pen.near) return;
        var P = lit(pen, spec.lt), c = Math.floor(t / 7), u = (t / 7 - c) * 7, which = c % hs.length;
        hs.forEach(function (h, i) {
          var on = i === which ? smooth(u / 0.3) * (1 - smooth((u - 2.2) / 0.5)) : 0, sh = on * Math.sin(t * 60) * 0.05, d = h[2];
          var f = frame([spec.p[0] + h[0] + sh, spec.p[1] + h[1], spec.p[2] - 0.4], 0, 1 + on * 0.04);
          P.part(f, 'sph', [0, 0, 0], [1.3, 1.3, 1.3], '#c89a34', { m: 'metal' });
          P.part(f, 'cyl', [0, 0.05, 0.8], [0.9, 1.6, 0.9], '#e2b040', { m: 'metal', rx: Math.PI / 2 });
          P.part(f, 'cone', [0, 0.05, 2.0], [d, 2.6, d], '#e2b040', { m: 'metal', rx: -Math.PI / 2 });
          P.part(f, 'torus', [0, 0.05, 3.25], [d * 1.06, 1.4, d * 1.06], '#f0c860', { m: 'metal', rx: Math.PI / 2 });
          P.part(f, 'cyl', [0, 0.05, 3.2], [d * 0.9, 0.06, d * 0.9], '#1a1210', { rx: Math.PI / 2 });
          if (on > 0.02) for (var k = 0; k < 4; k++) {
            var v = ((t * 0.9 + k / 4) % 1), r = d * (0.5 + v * 1.2);
            pen.part(f, 'sph', [Math.sin(k * 3) * v, 0.1 + v * 1.4, 3.6 + v * 6], [r, r, r], '#e8e4f0', { a: 0.3 * (1 - v) * on });
          }
        });
      }
    };
  });

  /* What a lens does with a lamp: bands of colour sliding over the floor. */
  Rigs.register('lamps_rainbow', function (spec) {
    var w = spec.w || 7, seed = spec.seed || 0;
    return {
      radius: 20,
      draw: function (pen, t) {
        if (!pen.near) return;
        var s = slot('hl_rainbow');
        if (!s) return;
        for (var e = -1; e <= 1; e += 2) {
          var x = spec.p[0] + e * (2.9 + Math.sin(t * 0.31 + seed) * 0.8), turn = Math.sin(t * 0.23 + seed * 1.7 + e) * 0.35;
          pen.r.pushRaw('box', x, spec.p[1] + 0.02 * (seed % 4) + (e > 0 ? 0.01 : 0), spec.p[2], -Math.PI / 2, turn, 0, 5.4, w, 0.02, WHITE, -1, 0, 2, 0, s, false);
        }
      }
    };
  });

  /* The best lens they ever ground, going round on its stand. */
  Rigs.register('lamps_lens', function (spec) {
    return {
      radius: 26,
      draw: function (pen, t) {
        if (!pen.near) return;
        var f = frame(spec.p, t * 0.35, 1), i, a;
        pen.part(f, 'cyl', [0, 3.4, 0], [1.1, 2.4, 1.1], '#d8caa8', { m: 'neon' });
        for (i = 0; i < 8; i++) {
          a = i / 8 * TAU;
          var g = child(f, [Math.sin(a) * 2.15, 0, Math.cos(a) * 2.15], 0, a, 0);
          pen.part(g, 'box', [0.9, 3.4, 0], [0.16, 6.8, 0.3], '#c89a34', { m: 'metal' });
          for (var k = -3; k <= 3; k++) pen.part(g, 'box', [0, 3.4 + k * 0.92, -Math.abs(k) * 0.28], [1.64, 0.74, 0.34], k ? '#a8d8ec' : '#e8f6ff', { m: 'glass', a: k ? 0.34 : 0.6, rx: -k * 0.2 });
        }
        pen.part(f, 'cyl', [0, 0.15, 0], [4.9, 0.3, 4.9], '#c89a34', { m: 'metal' });
        pen.part(f, 'cyl', [0, 6.9, 0], [3.4, 0.3, 3.4], '#c89a34', { m: 'metal' });
        pen.part(f, 'sph', [0, 7.3, 0], [0.9, 0.9, 0.9], '#c89a34', { m: 'metal' });
        // what it throws: eight short beams, and colours on the wall behind
        for (i = 0; i < 8; i += 2) {
          a = i / 8 * TAU + t * 0.35;
          streak(pen, [spec.p[0] + Math.sin(a) * 2, spec.p[1] + 3.4, spec.p[2] + Math.cos(a) * 2], [spec.p[0] + Math.sin(a) * 15, spec.p[1] + 3.0, spec.p[2] + Math.cos(a) * 15], 3.6, 'hl_beam_w');
        }
      }
    };
  });

  Rigs.register('lamps_grinder', function (spec) {
    return {
      radius: 16,
      draw: function (pen, t) {
        if (!pen.near || !M()) return;
        var P = lit(pen, spec.lt), f = frame(spec.p, 0, 1);
        P.part(f, 'box', [0, 1.0, 0], [0.5, 2.0, 1.6], '#6a4a30');
        P.part(f, 'cyl', [0, 2.5, 0], [2.6, 0.6, 2.6], '#8a8690', { rz: Math.PI / 2, rx: t * 7 });
        P.part(f, 'box', [0, 2.5, 0], [0.64, 0.2, 2.2], '#6a6672', { rx: t * 7 });
        folk(P, child(f, [0, 0, 2.6], 0, Math.PI, 0), dressed({ hat: 'visor', kit: ['apron'] }, M().merge(M().idle(t, 2), { t: t, lean: 0.2, nod: 0.3, aimR: [-0.3, 0.95 + Math.sin(t * 7) * 0.03, 1.5], aimL: [0.3, 0.95, 1.5] })));
        for (var i = 0; i < 6; i++) {
          var u = (t * 2.2 + i / 6) % 1;
          pen.part(frame([spec.p[0] + Math.sin(i * 4) * u * 1.2, spec.p[1] + 2.9 + u * 1.6 - u * u * 3, spec.p[2] + 1.2 + u * 1.4], i, 1), 'box', [0, 0, 0], [0.1, 0.1, 0.1], '#e8d8a0', { m: 'neon' });
        }
      }
    };
  });

  // --------------------------------------------------------- the lighthouses
  /* The Barber's Pole goes round, so its stripes climb it all night. */
  Rigs.register('lamps_barber', function (spec) {
    var ds = spec.ds || [12], h = spec.seg || 4.4;
    return {
      radius: 90,
      draw: function (pen, t) {
        for (var i = 0; i < ds.length; i++) {
          pen.part(frame([spec.p[0], spec.p[1] + (i + 0.5) * h, spec.p[2]], t * 0.5, 1), 'cyl', [0, 0, 0], [ds[i], h, ds[i]], '#9a9cae', { dec: 'hl_barber', dw: true });
        }
      }
    };
  });

  /* The Bumblebee: wings that are never still, feelers with a lamp on each. */
  Rigs.register('lamps_bee', function (spec, ctx) {
    var hum = 0;
    return {
      radius: 110,
      update: function (dt, t) { if (t > hum) { hum = t + 2.6; if (seen(ctx, spec.p, 44) && ctx.sound) ctx.sound('pb_lamps_buzz', spec.p, 0.2); } },
      draw: function (pen, t) {
        var y = spec.p[1] + 26, f = frame([spec.p[0], y, spec.p[2]], 0, 1);
        for (var e = -1; e <= 1; e += 2) {
          for (var k = 0; k < 2; k++) {
            var flap = Math.sin(t * 26 + k) * 0.13, w = child(f, [e * 4.6, k * -5.0, -1.4], 0, e * (0.35 + flap), e * (0.42 - k * 0.7));
            pen.part(w, 'sph', [e * (k ? 5.2 : 7.0), 0, 0], [k ? 10.5 : 14.5, k ? 5.0 : 6.6, 0.4], '#a8c8e8', { m: 'glass', a: 0.34 });
            for (var q = 0; q < 3; q++) pen.part(w, 'box', [e * (k ? 5.0 : 6.6), (q - 1) * 1.2, 0], [k ? 8.6 : 12.0, 0.12, 0.44], '#3a3a48', { rz: e * (q - 1) * 0.16 });
          }
          var top = spec.top || 40, r = child(frame([spec.p[0], spec.p[1] + top + 11.6, spec.p[2]], 0, 1), [e * 1.6, 0, 1.2], 0.5 + Math.sin(t * 2.1 + e) * 0.08, 0, e * -0.35);
          pen.part(r, 'box', [0, 2.4, 0], [0.3, 4.8, 0.3], '#26252e');
          pen.part(r, 'sph', [0, 5.0, 0], [1.1, 1.1, 1.1], '#d8402e', { m: 'neon' });
          var b = point(r, [0, 5.0, 0]);
          sprite(pen, b[0], b[1], b[2], 6, 6, 'hl_glow_r', 1);
        }
        // a face, looking over the promenade
        var g = frame([spec.p[0], spec.p[1] + (spec.top || 40) - 7.0, spec.p[2]], 0, 1), blink = (t % 5.3) < 0.14 ? 0.1 : 1;
        for (var s = -1; s <= 1; s += 2) {
          pen.part(g, 'sph', [s * 1.9, 0, 4.0], [2.3, 2.8 * blink, 1.6], '#e8e8f0', { m: 'neon' });
          pen.part(g, 'sph', [s * 1.9 + Math.sin(t * 0.7) * 0.4, -0.1, 4.62], [1.1, 1.5 * blink, 0.8], '#16141c');
        }
      }
    };
  });

  Rigs.register('lamps_sails', function (spec) {
    var r = spec.r || 12;
    return {
      radius: r + 30,
      draw: function (pen, t) {
        var f = child(frame(spec.p, 0, 1), [0, 0, 0], 0, 0, -t * 0.55), P = lit(pen, [0.95, 0.85, 0.75]);
        P.part(f, 'cyl', [0, 0, 0], [1.6, 1.6, 1.6], '#3a2a20', { rx: Math.PI / 2 });
        for (var i = 0; i < 4; i++) {
          var a = child(f, [0, 0, 0.3], 0, 0, i * Math.PI / 2);
          P.part(a, 'box', [0, r / 2, 0], [0.4, r, 0.4], '#6a4a30');
          P.part(a, 'box', [1.15, r * 0.58, 0.12], [1.9, r * 0.78, 0.1], i % 2 ? '#e8ddc4' : '#c8443c', { ry: 0.14 });
          for (var k = 0; k < 6; k++) P.part(a, 'box', [1.1, r * 0.22 + k * r * 0.145, 0.16], [2.1, 0.14, 0.14], '#6a4a30');
          var q = point(a, [0, r, 0.2]);
          sprite(pen, q[0], q[1], q[2], 3.6, 3.6, 'hl_glow_' + 'rnab'[i], 0.3);
          pen.part(a, 'box', [0, r + 0.1, 0.1], [0.5, 0.5, 0.5], rgbHex(GLOW['rnab'[i]], 0.85), { m: 'neon' });
        }
      }
    };
  });

  /* The Cuckoo: hands stuck at lighting-up time, a pendulum and two fir
     cones -- and when it is time, out she comes with a lantern. */
  Rigs.register('lamps_cuckoo', function (spec, ctx) {
    var called = -1;
    return {
      radius: 40,
      blocks: false,
      update: function (dt, t) {
        var c = Math.floor(t / 20), u = t - c * 20, n = Math.floor((u - 0.5) / 1.5);
        if (n < 0 || n > 2 || c * 3 + n === called) return;
        called = c * 3 + n;
        if (seen(ctx, spec.p, 60) && ctx.sound) ctx.sound('pb_lamps_cuckoo', spec.p, 0.6);
      },
      draw: function (pen, t) {
        if (!pen.near) return;
        var f = frame(spec.p, 0, 1), P = lit(pen, [1.0, 0.8, 0.55]);
        [[2.3, 0.34, 3.66 + Math.sin(t * 2.1) * 0.02], [3.0, 0.24, 0]].forEach(function (h) { pen.part(child(f, [0, 0, 0.1], 0, 0, -h[2]), 'box', [0, h[0] / 2 - 0.3, 0], [h[1], h[0], 0.1], '#2a1a12'); });
        pen.part(f, 'cyl', [0, 0, 0.14], [0.6, 0.1, 0.6], '#b8862c', { m: 'metal', rx: Math.PI / 2 });
        var pend = child(f, [0, -4.4, 0.5], 0, 0, Math.sin(t * 2.4) * 0.3);
        P.part(pend, 'box', [0, -1.9, 0], [0.16, 3.8, 0.1], '#c89a34', { m: 'metal' }); P.part(pend, 'cyl', [0, -4.0, 0], [1.5, 0.2, 1.5], '#e2b040', { m: 'metal', rx: Math.PI / 2 });
        [-1, 1].forEach(function (s) {
          var y = -5.4 - (Math.sin(t * 0.06 + s) + 1) * 0.9;
          P.part(f, 'box', [s * 2.2, (y - 4.4) / 2, 0.5], [0.08, -4.4 - y, 0.08], '#c89a34');
          for (var k = 0; k < 4; k++) P.part(f, 'box', [s * 2.2, y - 0.2 - k * 0.42, 0.5], [0.9 - Math.abs(k - 1.2) * 0.16, 0.34, 0.9 - Math.abs(k - 1.2) * 0.16], k % 2 ? '#6a4226' : '#7e5230');
        });
        // the bird: out, three calls and a bow to each, and in again
        var c = t % 20, out = smooth((c - 0.1) / 0.3) * (1 - smooth((c - 5.2) / 0.5)), nod = Math.max(0, Math.sin(((c - 0.5) % 1.5) / 1.5 * TAU)) * out, d = spec.door || 5.4;
        for (var s = -1; s <= 1; s += 2) P.part(child(f, [s * 1.6, d, 0.02], 0, s * (0.05 + out * 1.9), 0), 'box', [-s * 0.78, 0, 0.06], [1.5, 2.8, 0.12], '#5a8a46');
        if (out > 0.02) {
          var b = child(f, [0, d - 0.5, -1.2 + out * 3.4], nod * 0.7, 0, 0);
          pen.part(b, 'box', [0, -0.9, -1.0], [0.3, 0.2, 3.0], '#6a4226');
          P.part(b, 'box', [0, 0, 0], [1.0, 1.0, 1.7], '#5a7ab8'); P.part(b, 'box', [0, -0.16, 0.3], [0.9, 0.7, 1.2], '#e8dcc8');
          P.part(b, 'box', [0, 0.75, 0.75], [0.8, 0.8, 0.8], '#5a7ab8'); P.part(b, 'box', [0, 0.7, 1.35], [0.26, 0.2 + nod * 0.2, 0.5], '#e8a030');
          P.part(b, 'box', [0, 0.1, -1.1], [0.7, 0.16, 1.0], '#40609a');
          for (s = -1; s <= 1; s += 2) { pen.part(b, 'box', [s * 0.42, 0.85, 0.85], [0.06, 0.2, 0.2], '#14121a'); P.part(child(b, [s * 0.5, 0.2, 0], 0, 0, s * (0.3 + nod * 0.8)), 'box', [s * 0.3, 0, -0.2], [0.7, 0.1, 1.2], '#40609a'); }
          pen.part(b, 'box', [0, 0.15, 1.5], [0.05, 0.8, 0.05], '#2a2620'); pen.part(b, 'box', [0, -0.6, 1.5], [0.5, 0.7, 0.5], '#dcae68', { m: 'neon' });
          var q = point(b, [0, -0.6, 1.5]);
          sprite(pen, q[0], q[1], q[2], 8 * out, 8 * out, 'hl_glow_g', 0.5);
        }
      }
    };
  });

  /* The lamp on the works' chimney.  It has been signalling the same thing
     all night, and nobody has looked it up. */
  var MORSE = { A: '.-', B: '-...', C: '-.-.', D: '-..', E: '.', F: '..-.', G: '--.', H: '....', I: '..', J: '.---', K: '-.-', L: '.-..', M: '--', N: '-.', O: '---',
                P: '.--.', Q: '--.-', R: '.-.', S: '...', T: '-', U: '..-', V: '...-', W: '.--', X: '-..-', Y: '-.--', Z: '--..' };
  function morse(text) {
    var out = [];
    text.split('').forEach(function (ch) {
      if (ch === ' ') { out.push(0, 0, 0, 0); return; }
      MORSE[ch].split('').forEach(function (s) { out.push(1); if (s === '-') out.push(1, 1); out.push(0); });
      out.push(0, 0);
    });
    return out.concat([0, 0, 0, 0, 0, 0, 0, 0, 0, 0]);
  }
  Rigs.register('lamps_morse', function (spec) {
    var code = morse((spec.seed || 1) > 2 ? 'WHO HAS GOT MY LADDER' : 'PLEASE SEND MORE BISCUITS');
    return {
      radius: 200,
      draw: function (pen, t) {
        var on = code[Math.floor(t / 0.22) % code.length], f = frame(spec.p, 0, 1);
        pen.part(f, 'box', [0, 0.1, 0], [1.2, 0.3, 1.2], '#3a3c44', { m: 'metal' });
        pen.part(f, 'cyl', [0, 0.9, 0], [0.8, 1.3, 0.8], on ? '#d8402e' : '#3a1414', { m: on ? 'neon' : 'glass' });
        pen.part(f, 'cone', [0, 1.9, 0], [1.3, 0.7, 1.3], '#3a3c44', { m: 'metal' });
        if (on) sprite(pen, spec.p[0], spec.p[1] + 0.9, spec.p[2], 11, 11, 'hl_glow_r', 1.2);
      }
    };
  });

  // ------------------------------------------------------------ the oil works
  Rigs.register('lamps_engine', function (spec, ctx) {
    var beat = 0;
    return {
      radius: 20,
      update: function (dt, t) { if (t > beat) { beat = t + 1.256; if (seen(ctx, spec.p, 26) && ctx.sound) ctx.sound('pb_lamps_chuff', spec.p, 0.3); } },
      draw: function (pen, t) {
        if (!pen.near) return;
        var P = lit(pen, spec.lt), a = t * 5, p = spec.p, q = spec.q, f = frame(p, 0, 1), i;
        P.part(f, 'cyl', [0, 0, 0], [0.6, 3.0, 0.6], '#8a8c94', { m: 'metal', rx: Math.PI / 2 });
        for (i = 0; i < 20; i++) {
          var b = i / 20 * TAU + a;
          P.part(f, 'box', [Math.cos(b) * 2.6, Math.sin(b) * 2.6, 0], [0.5, 0.9, 0.7], '#c8443c', { rz: b });
        }
        for (i = 0; i < 3; i++) P.part(f, 'box', [0, 0, 0], [0.3, 5.0, 0.4], '#3a3c44', { m: 'metal', rz: a + i * Math.PI / 3 });
        var pin = [p[0] + Math.cos(a) * 1.3, p[1] + Math.sin(a) * 1.3, p[2] - 1.3], head = [q[0], q[1] + 2.2 + Math.sin(a + 0.6) * 1.1, p[2] - 1.3];
        P.rod(pin, head, 0.34, '#b8bac4', { m: 'metal' });
        P.rod([q[0], q[1], p[2]], [q[0], head[1], p[2]], 0.5, '#d8dae4', { m: 'metal' });
        P.part(frame([q[0], head[1], p[2] - 0.6], 0, 1), 'box', [0, 0, 0], [0.9, 0.7, 1.8], '#c89a34', { m: 'metal' });
        for (i = 0; i < 4; i++) {
          var u = (t * 0.8 + i / 4) % 1;
          pen.part(frame([q[0] + 1.5 + u, q[1] - 1 + u * 4, q[2] + 1.2], 0, 1), 'sph', [0, 0, 0], [0.5 + u * 1.6, 0.5 + u * 1.6, 0.5 + u * 1.6], '#e8e0d4', { a: 0.3 * (1 - u) });
        }
      }
    };
  });

  /* Lamps going down the line: empty, filled, lit. */
  Rigs.register('lamps_filling', function (spec) {
    var run = spec.run || 12, n = 7;
    return {
      radius: 20,
      draw: function (pen, t) {
        if (!pen.near) return;
        var P = lit(pen, spec.lt);
        for (var i = 0; i < n; i++) {
          var k = (t * 0.06 + i / n), u = k % 1, step = u * n, z = (Math.floor(step) + smooth((step % 1 - 0.55) / 0.45)) / n * run;
          var f = frame([spec.p[0], spec.p[1], spec.p[2] + z], 0, 1), full = clamp((z - run * 0.44) / 0.8, 0, 1), alight = z > run * 0.62;
          P.part(f, 'cyl', [0, 0.15, 0], [1.1, 0.3, 1.1], '#c89a34', { m: 'metal' });
          pen.part(f, 'cyl', [0, 0.95, 0], [0.95, 1.3, 0.95], '#a8dcea', { m: 'glass', a: 0.34 });
          if (full > 0.02) pen.part(f, 'cyl', [0, 0.35 + full * 0.35, 0], [0.8, full * 0.7, 0.8], '#b86a1c', { m: 'neon' });
          P.part(f, 'cone', [0, 1.8, 0], [1.0, 0.5, 1.0], '#c89a34', { m: 'metal' });
          if (alight) { pen.part(f, 'teardrop', [0, 1.2, 0], [0.3, 0.6, 0.3], '#dcae68', { m: 'neon' }); var q = point(f, [0, 1.2, 0]); sprite(pen, q[0], q[1], q[2], 3.6, 3.6, 'hl_glow_g', 0.5); }
        }
        // the spout: a thread of oil while there is one under it
        var s = (t * 0.06 * n) % 1;
        if (s < 0.5) pen.part(frame([spec.p[0], spec.p[1] + 2.6, spec.p[2] + run * 0.5], 0, 1), 'box', [0, 0, 0], [0.16, 2.4, 0.16], '#c87a1c', { m: 'neon' });
      }
    };
  });

  Rigs.register('lamps_oil', function (spec) {
    var w = spec.w || 10, d = spec.d || 9, seed = spec.seed || 0;
    return {
      radius: 24,
      draw: function (pen, t) {
        if (!pen.near || pen.away(spec.p) > 70) return;
        for (var i = 0; i < 18; i++) {
          var ph = t * 0.3 + hash(i + seed) * 7, c = Math.floor(ph), u = ph - c, x = (hash(i * 1.9 + c) - 0.5) * 2 * (w - 1), z = (hash(i * 2.7 + c) - 0.5) * 2 * (d - 3.6);
          z += z > 0 ? 3.4 : -3.4;
          var r = 0.5 + u * 2.2, f = frame([spec.p[0] + x, spec.p[1], spec.p[2] + z], 0, 1);
          pen.part(f, 'torus', [0, 0, 0], [r, 0.16, r], '#d89a3c', { m: 'neon', a: 0.5 * (1 - u) });
          if (u < 0.2) pen.part(f, 'sph', [0, 0.05, 0], [0.5, 0.4, 0.5], '#c87a1c', { m: 'neon' });
        }
      }
    };
  });

  // ---------------------------------------------------------- small creatures
  /* The shrimp who keeps the Shrimp Light, on the rounds with a lantern. */
  Rigs.register('lamps_shrimp', function (spec) {
    return {
      radius: 14,
      blocks: true,
      draw: function (pen, t) {
        if (!pen.near || pen.away(spec.p) > 60) return;
        var a = t * 0.5, wait = Math.sin(t * 0.37) > 0.55, P = lit(pen, [1.0, 0.75, 0.7]);
        var p = [spec.p[0] + Math.sin(a) * 1.55, spec.p[1] + 0.34, spec.p[2] + Math.cos(a) * 1.55], f = frame(p, a + Math.PI / 2, 0.62);
        for (var i = 0; i < 6; i++) P.part(child(f, [0, 0.5 + Math.sin(i * 0.7) * 0.5, 0.9 - i * 0.42], i * 0.34 - 0.5, 0, 0), 'box', [0, 0, 0], [0.7 - i * 0.07, 0.72 - i * 0.07, 0.48], i % 2 ? '#f0a090' : '#e8806a');
        P.part(f, 'box', [0, 1.05, 1.25], [0.62, 0.6, 0.5], '#f0a090');
        P.part(f, 'box', [0, 1.5, 1.2], [0.8, 0.16, 0.8], '#1f2f4a'); P.part(f, 'box', [0, 1.66, 1.1], [0.62, 0.26, 0.6], '#1f2f4a');
        for (var e = -1; e <= 1; e += 2) {
          pen.part(f, 'box', [e * 0.34, 1.14, 1.5], [0.18, 0.2, 0.12], '#14121a');
          P.part(child(f, [e * 0.2, 1.25, 1.5], -0.9 + Math.sin(t * 2 + e) * 0.2, e * 0.5, 0), 'box', [0, 0, 0.9], [0.05, 0.05, 1.8], '#e8806a');
          for (var k = 0; k < 4; k++) P.part(child(f, [e * 0.3, 0.4, 0.8 - k * 0.4], Math.sin(t * 9 + k * 1.3) * (wait ? 0.05 : 0.5), 0, e * 0.4), 'box', [0, -0.3, 0], [0.1, 0.6, 0.1], '#d8705c');
        }
        P.part(f, 'box', [0, 0.1, -1.6], [1.0, 0.1, 0.6], '#d8705c');
        pen.part(f, 'box', [0.5, 0.9, 1.9], [0.26, 0.34, 0.26], '#dcae68', { m: 'neon' });
        var q = point(f, [0.5, 0.9, 1.9]);
        sprite(pen, q[0], q[1], q[2], 1.7, 1.7, 'hl_glow_g', 0.2);
      }
    };
  });

  /* A cat, boxes all of her: p where her feet are, go how fast she is going
     (0..1), crouch before a pounce. */
  function cat(pen, f, t, go, crouch, colour, dark) {
    var ph = t * 13, low = crouch * 0.45;
    pen.part(f, 'box', [0, 1.15 - low, 0], [0.8, 0.8, 1.9], colour);
    pen.part(f, 'box', [0, 1.3 - low, -0.5], [0.84, 0.56, 0.34], dark); pen.part(f, 'box', [0, 1.3 - low, 0.2], [0.84, 0.56, 0.3], dark);
    var h = child(f, [0, 1.65 - low, 1.1], crouch * 0.25 + Math.sin(t * 1.3) * 0.06, Math.sin(t * 0.9) * 0.15, 0);
    pen.part(h, 'box', [0, 0.1, 0.12], [0.86, 0.74, 0.74], colour); pen.part(h, 'box', [0, -0.06, 0.52], [0.4, 0.3, 0.14], '#f0e6d8');
    for (var e = -1; e <= 1; e += 2) {
      pen.part(h, 'box', [e * 0.28, 0.56, 0.05], [0.24, 0.32, 0.14], dark);
      pen.part(h, 'box', [e * 0.22, 0.18, 0.5], [0.17, 0.18, 0.05], '#9ad84a', { m: 'neon' });
      for (var z = -1; z <= 1; z += 2) pen.part(child(f, [e * 0.27, 0.85 - low * 0.6, z * 0.68], Math.sin(ph + (e * z > 0 ? 0 : Math.PI)) * 0.8 * go, 0, 0), 'box', [0, -0.4 + low * 0.3, 0], [0.24, 0.85 - low * 0.6, 0.26], z > 0 ? '#f0e6d8' : colour);
    }
    var tail = child(f, [0, 1.4 - low, -0.95], -0.7 - crouch * 0.6, 0, 0);
    for (var i = 0; i < 4; i++) {
      pen.part(tail, 'box', [0, 0, -0.24], [0.2, 0.2, 0.52], i % 2 ? dark : colour);
      tail = child(tail, [0, 0, -0.46], 0.28 - crouch * 0.1, Math.sin(t * (crouch ? 9 : 2.4) - i * 0.8) * 0.3, 0);
    }
  }
  /* The street's cat, and the spot of light nobody has told her about. */
  Rigs.register('lamps_cat', function (spec) {
    var seed = spec.seed || 0;
    function spot(t) {
      // it stays, it slides away, it stays
      var c = Math.floor(t / 3.1), u = t / 3.1 - c, k = smooth((u - 0.5) / 0.3);
      var at = function (i) { return [(hash(i * 3.3 + seed) - 0.5) * 17, (hash(i * 5.9 + seed) - 0.5) * 6]; };
      var a = at(c), b = at(c + 1);
      return [spec.p[0] + lerp(a[0], b[0], k) + Math.sin(t * 7) * 0.12, spec.p[2] + lerp(a[1], b[1], k) + Math.cos(t * 6) * 0.12];
    }
    return {
      radius: 30,
      blocks: true,
      draw: function (pen, t) {
        if (!pen.near) return;
        var s = spot(t), a = spot(t - 0.75), b = spot(t - 0.68), dx = b[0] - a[0], dz = b[1] - a[1], go = clamp(Math.hypot(dx, dz) / 0.07 / 9, 0, 1);
        var yaw = go > 0.08 ? Math.atan2(dx, dz) : Math.atan2(s[0] - a[0], s[1] - a[1] + 0.01), u = (t / 3.1) % 1, leap = u > 0.86 ? Math.sin((u - 0.86) / 0.14 * Math.PI) : 0;
        var d = slot('hl_pool_w');
        if (d) pen.r.pushRaw('box', s[0], spec.p[1] + 0.09, s[1], -Math.PI / 2, 0, 0, 3.0, 3.0, 0.02, WHITE, -1, 0, 2, 0, d, false);
        sprite(pen, s[0], spec.p[1] + 0.3, s[1], 2.2, 2.2, 'hl_glow_w', 0);
        cat(lit(pen, [0.95, 0.8, 0.62]), frame([a[0], spec.p[1] + leap * 1.5, a[1]], yaw, 0.92), t, Math.max(go, leap), go < 0.08 && u < 0.5 ? 1 : 0,
            seed % 2 ? '#d88a3a' : '#5a5a68', seed % 2 ? '#a85e22' : '#34343e');
      }
    };
  });

  /* The false light with legs: a donkey with a lantern on, walked up and down
     the sand so that it looks like a ship at anchor. */
  Rigs.register('lamps_donkey', function (spec) {
    var a = spec.p, b = spec.q, L = Math.hypot(b[0] - a[0], b[2] - a[2]), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), v = 2.3, lap = L / v + 4;
    return {
      radius: L + 12,
      blocks: true,
      draw: function (pen, t) {
        if (!pen.near) return;
        var c = (t + (spec.seed || 0) * 11) % (lap * 2), back = c > lap, u = clamp(((back ? c - lap : c) - 2) * v / L, 0, 1), k = back ? 1 - u : u, go = u > 0 && u < 1 ? 1 : 0;
        var f = frame([lerp(a[0], b[0], k), a[1], lerp(a[2], b[2], k)], yaw + (back ? Math.PI : 0), 1.25), P = lit(pen, [0.72, 0.62, 0.62]), ph = t * 5.2, e, z;
        P.part(f, 'box', [0, 2.75, 0], [1.5, 1.5, 3.3], '#8a8490'); P.part(f, 'box', [0, 2.1, 0], [1.3, 0.5, 2.9], '#c8c2c8');
        for (e = -1; e <= 1; e += 2) for (z = -1; z <= 1; z += 2) {
          var leg = child(f, [e * 0.5, 2.1, z * 1.2], Math.sin(ph + (e * z > 0 ? 0 : Math.PI)) * 0.4 * go, 0, 0);
          P.part(leg, 'box', [0, -0.95, 0], [0.42, 1.9, 0.44], '#8a8490'); P.part(leg, 'box', [0, -1.9, 0.04], [0.46, 0.36, 0.5], '#2e2a30');
        }
        var n = child(f, [0, 3.2, 1.5], -0.6 + Math.sin(ph) * 0.05 * go + Math.sin(t * 0.7) * 0.06, 0, 0);
        P.part(n, 'box', [0, 0.2, 0.9], [0.8, 0.9, 2.0], '#8a8490'); P.part(n, 'box', [0, 0.75, 0.8], [0.22, 0.4, 2.0], '#3a3440');
        var h = child(n, [0, 0.35, 1.8], 1.05, Math.sin(t * 0.5) * 0.25, 0);
        P.part(h, 'box', [0, 0, 0.5], [0.8, 0.85, 1.5], '#8a8490'); P.part(h, 'box', [0, -0.12, 1.4], [0.72, 0.62, 0.5], '#d8d2d6');
        for (e = -1; e <= 1; e += 2) { P.part(child(h, [e * 0.3, 0.4, 0], -0.2 + Math.sin(t * 1.7 + e) * 0.15, 0, e * -0.35), 'box', [0, 0.65, 0], [0.26, 1.3, 0.16], '#7a7480'); pen.part(h, 'box', [e * 0.42, 0.14, 0.7], [0.05, 0.2, 0.2], '#14121a'); }
        P.part(child(f, [0, 3.0, -1.65], 0.3 + Math.sin(t * 2.3) * 0.15, 0, Math.sin(t * 1.9) * 0.3), 'box', [0, -0.8, 0], [0.2, 1.6, 0.2], '#3a3440');
        // the lamp, on a pole on the saddle
        P.part(f, 'box', [0, 3.6, 0], [1.66, 0.24, 1.5], '#a83a30'); P.part(f, 'box', [0, 5.2, 0], [0.18, 3.0, 0.18], '#6a4a30');
        pen.part(f, 'box', [0, 7.0, 0], [0.8, 1.0, 0.8], '#dcae68', { m: 'neon' }); P.part(f, 'box', [0, 7.62, 0], [1.1, 0.24, 1.1], '#3a3c44'); P.part(f, 'box', [0, 6.44, 0], [1.1, 0.16, 1.1], '#3a3c44');
        var q = point(f, [0, 7.0, 0]);
        sprite(pen, q[0], q[1], q[2], 11, 11, 'hl_glow_g', 1);
        var w = slot('hl_pool_g');
        if (w) pen.r.pushRaw('box', f.p[0], spec.p[1] + 0.08, f.p[2], -Math.PI / 2, 0, 0, 13, 13, 0.02, WHITE, -1, 0, 2, 0, w, false);
      }
    };
  });

  /* Signal flags on the washing line, with the washing.  They spell nothing;
     the long johns have been answered twice. */
  Rigs.register('lamps_flags', function (spec) {
    var a = spec.p, b = spec.q, n = 12, looks = [['#c8302a', '#f4f0e6'], ['#f0c030', '#2a5aa8'], ['#2a5aa8', '#f4f0e6'], ['#f4f0e6', '#c8302a'], ['#1a1a22', '#f0c030'], ['#3a8a4a', '#f4f0e6']];
    return {
      radius: 20,
      draw: function (pen, t) {
        if (!pen.near) return;
        var P = lit(pen, [0.85, 0.78, 0.8]), prev = null, yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + Math.PI / 2;
        for (var i = 0; i <= n; i++) {
          var u = i / n, q = [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - Math.sin(u * Math.PI) * 1.1, lerp(a[2], b[2], u)];
          if (prev) P.rod(prev, q, 0.07, '#c8b088', null, 'box');
          if (i && i < n) {
            var f = child(frame(q, yaw, 1), [0, 0, 0], Math.sin(t * 3.1 + i * 0.9) * 0.3, 0, 0);
            if (i === 5) { P.part(f, 'box', [0, -0.5, 0], [1.3, 1.0, 0.1], '#e8dcd0'); P.part(f, 'box', [-0.36, -1.7, 0.05], [0.5, 1.6, 0.1], '#e8dcd0'); P.part(f, 'box', [0.36, -1.7, -0.05], [0.5, 1.6, 0.1], '#e8dcd0'); }
            else if (i === 8) { P.part(f, 'box', [0, -0.7, 0], [0.4, 1.3, 0.14], '#c84a5a'); P.part(f, 'box', [0.2, -1.4, 0], [0.8, 0.34, 0.14], '#c84a5a'); }
            else { var c = looks[(i * 5 + (spec.seed || 0)) % 6]; P.part(f, 'box', [0, -0.55, 0], [0.9, 1.1, 0.08], c[0]); P.part(f, 'box', [0, -0.55, 0], i % 2 ? [0.4, 0.5, 0.1] : [0.9, 0.36, 0.1], c[1]); }
          }
          prev = q;
        }
      }
    };
  });

  // ------------------------------------------------------------------ the sea
  Rigs.register('lamps_buoy', function (spec, ctx) {
    var g = spec.g || 'r', seed = spec.seed || 0, rung = 0;
    return {
      radius: 260,
      update: function (dt, t) { if (t > rung) { rung = t + 4 + hash(Math.floor(t) + seed) * 5; if (seen(ctx, spec.p, 90) && ctx.sound) ctx.sound('pb_lamps_bell', spec.p, 0.22); } },
      draw: function (pen, t) {
        var f = child(frame([spec.p[0], spec.p[1] + Math.sin(t * 1.1 + seed) * 0.35, spec.p[2]], seed, 1), [0, 0, 0], Math.sin(t * 0.9 + seed) * 0.16, 0, Math.cos(t * 0.8 + seed) * 0.16), P = lit(pen, [0.6, 0.55, 0.75]);
        P.part(f, 'cyl', [0, 0.2, 0], [4.4, 1.5, 4.4], g === 'n' ? '#3a8a5a' : '#c8443c');
        for (var i = 0; i < 4; i++) P.part(child(f, [Math.sin(i * 1.57) * 1.4, 0.9, Math.cos(i * 1.57) * 1.4], -Math.cos(i * 1.57) * 0.22, 0, Math.sin(i * 1.57) * 0.22), 'box', [0, 2.1, 0], [0.24, 4.2, 0.24], '#4a4c56');
        P.part(f, 'cyl', [0, 5.0, 0], [1.7, 0.3, 1.7], '#4a4c56');
        P.part(child(f, [0, 4.6, 0], Math.sin(t * 2.3 + seed) * 0.5, 0, 0), 'bell', [0, -0.8, 0], [1.3, 1.3, 1.3], '#c89a34', { m: 'metal' });
        var on = (t * 0.55 + seed * 0.37) % 1 < 0.45, q = point(f, [0, 5.8, 0]);
        pen.part(f, 'cyl', [0, 5.8, 0], [0.9, 1.3, 0.9], on ? rgbHex(GLOW[g], 0.84) : '#2a2430', { m: on ? 'neon' : 'plastic' });
        if (on) { sprite(pen, q[0], q[1], q[2], 15, 15, 'hl_glow_' + g, 1); var w = slot('hl_pool_' + g); if (w) pen.r.pushRaw('box', spec.p[0], spec.p[1] + 0.1, spec.p[2], -Math.PI / 2, 0, 0, 20, 20, 0.02, WHITE, -1, 0, 2, 0, w, false); }
      }
    };
  });

  /* The surf, alight: each wave comes in as a line of plankton, breaks and
     goes out. */
  Rigs.register('lamps_surf', function (spec) {
    var w = spec.w || 80, side = spec.side, n = Math.round(w / 5);
    return {
      radius: w / 2 + 40,
      draw: function (pen, t) {
        for (var k = 0; k < 3; k++) {
          var u = (t * 0.09 + k / 3) % 1, run = (1 - smooth(u)) * (side ? 5 : 11), a = Math.sin(u * Math.PI);
          if (a < 0.06) continue;
          for (var i = 0; i < n; i++) {
            var x = (i - n / 2 + 0.5) * 5, y = run + Math.sin(i * 0.9 + k * 2 + t * 0.5) * 0.9, h = hash(i * 3.1 + k + Math.floor(t * 0.09 + k / 3) * 7);
            var p = side ? [spec.p[0] + y * (side > 0 ? 1 : -1), spec.p[1], spec.p[2] + x] : [spec.p[0] + x, spec.p[1], spec.p[2] + y];
            pen.r.pushRaw('box', p[0], p[1], p[2], 0, (side ? Math.PI / 2 : 0) + Math.sin(i + k) * 0.12, 0, 5.3, 0.1, 0.34 + a * 0.5 * h, Rigs.rgb(h > 0.6 ? '#a8f0f4' : '#38b8cc'), 0.25 + 0.6 * a * (0.4 + 0.6 * h), 0, 2, 0, null);
          }
        }
      }
    };
  });

  Rigs.register('lamps_plankton', function (spec) {
    var w = spec.w || 5, d = spec.d || 5, seed = spec.seed || 0, n = Math.min(70, Math.round(w * d * 0.5) + 14);
    return {
      radius: w + d + 20,
      draw: function (pen, t) {
        if (!pen.near) return;
        for (var i = 0; i < n; i++) {
          var ph = t * (0.24 + hash(i + seed) * 0.3) + hash(i * 2.9 + seed) * 8, c = Math.floor(ph), k = Math.sin((ph - c) * Math.PI);
          if (k < 0.2) continue;
          var x = (hash(i * 1.3 + c * 3.1 + seed) - 0.5) * 2 * w + Math.sin(t * 0.3 + i) * 0.5, z = (hash(i * 4.7 + c * 1.9 + seed) - 0.5) * 2 * d;
          sprite(pen, spec.p[0] + x, spec.p[1] + 0.06, spec.p[2] + z, 1.3 * k, 1.3 * k, 'hl_glow_c', 0.1);
        }
      }
    };
  });

  /* Flying fish, with their lights on. */
  Rigs.register('lamps_fish', function (spec) {
    var seed = spec.seed || 0;
    return {
      radius: 90,
      blocks: true,
      draw: function (pen, t) {
        for (var i = 0; i < 5; i++) {
          var T = 6.5 + i * 1.3, c = Math.floor((t + i * 2.2) / T), u = (t + i * 2.2) - c * T;
          if (u > 1.9) continue;
          var x0 = (hash(c * 3.1 + i + seed) - 0.5) * 70, z0 = (hash(c * 1.7 + i) - 0.3) * 26, dir = hash(c * 2.3 + i) > 0.5 ? 1 : -1, k = u / 1.9;
          var p = [spec.p[0] + x0 + dir * k * 17, spec.p[1] + Math.sin(k * Math.PI) * 4.2, spec.p[2] + z0], f = child(frame(p, dir * Math.PI / 2, 1), [0, 0, 0], (k - 0.5) * 1.5, 0, 0);
          pen.part(f, 'box', [0, 0, 0], [0.5, 0.7, 1.9], '#7ab8d8', { m: 'neon' }); pen.part(f, 'box', [0, 0.05, -1.2], [0.1, 0.9, 0.5], '#4a90b8', { m: 'neon' });
          for (var e = -1; e <= 1; e += 2) pen.part(child(f, [e * 0.25, 0.2, 0.3], 0, e * 0.3, e * (0.35 + Math.sin(t * 30) * 0.25)), 'box', [e * 0.8, 0, -0.1], [1.6, 0.06, 0.8], '#a8e0f0', { m: 'neon', a: 0.8 });
          for (var s = 0; s < 5; s++) { var q = k - s * 0.05; if (q > 0) sprite(pen, spec.p[0] + x0 + dir * q * 17, spec.p[1] + Math.sin(q * Math.PI) * 4.2, p[2], 1.8 - s * 0.3, 1.8 - s * 0.3, 'hl_glow_c', 0); }
        }
      }
    };
  });

  /* The roof of the grotto: a sky of its own. */
  Rigs.register('lamps_glowworms', function (spec) {
    var w = spec.w || 14, d = spec.d || 8, n = 150;
    return {
      radius: 34,
      draw: function (pen, t) {
        if (!pen.near || pen.away(spec.p) > 80) return;
        for (var i = 0; i < n; i++) {
          var x = (hash(i * 1.37) - 0.5) * 2 * w, z = (hash(i * 2.91) - 0.5) * 2 * d, k = 0.55 + 0.45 * Math.sin(t * (0.4 + hash(i) * 0.9) + i), L = 0.3 + hash(i * 4.3) * 1.5;
          var p = [spec.p[0] + x, spec.p[1], spec.p[2] + z];
          if (i % 3 === 0) pen.r.pushRaw('box', p[0], p[1] - L / 2, p[2], 0, 0, 0, 0.03, L, 0.03, Rigs.rgb('#3a8a98'), 0.5, 0, 2, 0, null);
          pen.r.pushRaw('box', p[0], p[1] - (i % 3 ? 0.06 : L), p[2], 0.6, i, 0, 0.13, 0.13, 0.13, Rigs.rgb(i % 7 ? '#58d8c8' : '#a8e8ff'), 1, 0, 2, 0, null);
          if (i % 2 === 0) sprite(pen, p[0], p[1] - (i % 3 ? 0.1 : L), p[2], 1.5 * k, 1.5 * k, 'hl_glow_c', 0.1);
        }
      }
    };
  });

  // ========================================================== the merchantman
  /* The Prudence, steered by the clock: where she is, which way she is
     heading and how she lies, ``s`` seconds into a phase of the twist
     (app/game/worlds/area_rules/plunder_bay/lamps.py), in the map's own
     coordinates.  She is nine-tenths of a minute coming up from the horizon;
     then she makes for one reef or the other, or bears away. */
  var REEF = [58, 121], SIGHT = 6, LOOK = 30, STEER = 7;
  function bezier(a, b, c, d, u) { var v = 1 - u; return v * v * v * a + 3 * v * v * u * b + 3 * v * u * u * c + u * u * u * d; }
  function course(phase, s, side) {
    function at(ph, q) {
      if (ph === 'sighted' || ph === 'lamps') {
        var u = clamp((q + (ph === 'lamps' ? SIGHT : 0)) / (SIGHT + LOOK), 0, 1);
        return [lerp(-120, 0, 1 - (1 - u) * (1 - u)), lerp(600, 205, u)];
      }
      if (ph === 'steer') {
        var k = clamp(q / STEER, 0, 1);
        if (side) return [bezier(0, 2, side * REEF[0], side * REEF[0], k), bezier(205, 174, 168, REEF[1], k)];
        return [bezier(0, 2, 50, 118, k), bezier(205, 174, 158, 158, k)];
      }
      return [118 + q * 17, 158 + q * 1.5];
    }
    var p, yaw = Math.PI, roll = Math.sin(s * 0.9) * 0.05, pitch = Math.sin(s * 1.3) * 0.03, y = Math.sin(s * 1.1) * 0.25, out = { sail: 1, dip: 0, fade: 1 };
    if (phase === 'hulk' || phase === 'sunk') {
      var hit = phase === 'hulk' ? Math.min(1, s / 0.35) : 1, shake = phase === 'hulk' ? Math.exp(-s * 2.2) * Math.sin(s * 26) : 0, down = phase === 'sunk' ? smooth(s / 6) : 0;
      p = [side * REEF[0], REEF[1] + down * 16];
      roll = side * (0.16 * hit + down * 0.5) + shake * 0.06 + Math.sin(s * 0.7) * 0.012; pitch = -0.055 * hit + shake * 0.05 + down * 0.22; y = 0.5 * hit - down * 17;
      out.sail = 1 - 0.62 * smooth(s / 2.5) * (phase === 'hulk' ? 1 : 0) - (phase === 'sunk' ? 0.62 : 0); out.fade = 1 - smooth((s - 4.5) / 1.5) * (phase === 'sunk' ? 1 : 0);
    } else {
      p = at(phase, s);
      var q = at(phase, s + 0.2), b = at(phase, s - 0.2);
      yaw = Math.hypot(q[0] - b[0], q[1] - b[1]) > 1e-3 ? Math.atan2(q[0] - b[0], q[1] - b[1]) : Math.PI;
      if (phase === 'steer' && side && s > STEER - 1.6) yaw = yaw + wrap(Math.PI - yaw) * smooth((s - STEER + 1.6) / 1.6);
      if (phase === 'steer' && !side) out.dip = smooth((s - 4) / 1.5);
      if (phase === 'pass') { out.dip = 1 - smooth((s - 5) / 2); out.fade = 1 - smooth((s - 11) / 4); }
    }
    out.p = [p[0], y, p[1]]; out.yaw = yaw; out.roll = roll; out.pitch = pitch;
    return out;
  }

  var SHIPS_CREW = [{ hat: 'tricorn', hatColour: '#2a3a5a', band: '#d8b040' }, { hat: 'beanie', hatColour: '#b8443a' }, { hat: 'straw' }, { hat: 'bandana', hatColour: '#2a5aa8' }, { hat: 'peaked', hatColour: '#1f2f4a' }];
  function drawPrudence(pen, o, t, phase, s, lt) {
    var P = lit(pen, lt || [0.62, 0.6, 0.78]), W = lit(pen, [1, 0.8, 0.55]), i, e;
    var f = child(frame(o.p, o.yaw, 1), [0, 0, 0], o.pitch, 0, o.roll);
    // the hull, her side to you: dark below, a pale band, a gold wale, ports alight
    P.part(f, 'box', [0, 0.2, -3], [9.6, 4.0, 28], '#2e2420'); P.part(f, 'box', [0, 3.9, -3], [10.6, 3.5, 28], '#5a3c2c');
    P.part(f, 'box', [0, 2.9, -3], [10.74, 0.8, 28.1], '#d8c8a8'); P.part(f, 'box', [0, 5.1, -3], [10.84, 0.4, 28.1], '#d8a838', { m: 'metal' });
    P.part(f, 'box', [0, 5.66, -3], [10.0, 0.16, 27.6], '#b08a5c');
    for (e = -1; e <= 1; e += 2) {
      P.part(f, 'box', [e * 5.05, 6.6, -1], [0.36, 2.0, 24], '#5a3c2c'); P.part(f, 'box', [e * 5.05, 7.66, -1], [0.6, 0.24, 24], '#d8a838', { m: 'metal' });
      for (i = 0; i < 7; i++) W.part(f, 'box', [e * 5.34, 3.95, 8 - i * 3.2], [0.16, 0.9, 1.0], i % 3 === 1 ? '#3a2a20' : '#d89a3c', { m: i % 3 === 1 ? 'plastic' : 'neon' });
    }
    P.part(f, 'box', [0, 2.4, 13.1], [7.0, 8.0, 4.4], '#5a3c2c'); P.part(f, 'box', [0, 3.0, 16.2], [3.0, 8.4, 2.2], '#4a3024'); P.part(f, 'box', [0, 6.6, 13.1], [7.3, 0.4, 4.6], '#d8a838', { m: 'metal' });
    // her figurehead: Prudence herself, a lamp held out to see by
    W.part(f, 'box', [0, 4.6, 17.8], [1.1, 2.4, 0.9], '#d8a838', { m: 'metal' }); W.part(f, 'box', [0, 6.3, 18.0], [0.8, 0.9, 0.8], '#d8a838', { m: 'metal' }); W.part(f, 'box', [0.5, 5.6, 18.9], [0.3, 0.3, 1.6], '#d8a838', { m: 'metal' });
    pen.part(f, 'box', [0.5, 5.1, 19.6], [0.5, 0.7, 0.5], '#dcae68', { m: 'neon' });
    P.rod(point(f, [0, 7, 16.5]), point(f, [0, 12, 26]), 0.6, '#8a6442');
    // the castle aft, her name on it, three great lanterns
    P.part(f, 'box', [0, 7.9, -13], [10.4, 4.3, 8], '#5a3c2c'); P.part(f, 'box', [0, 10.1, -13], [10.8, 0.4, 8.4], '#d8a838', { m: 'metal' });
    pen.part(f, 'box', [0, 6.2, -17.12], [10.2, 8.0, 0.12], '#2c2030', { ry: Math.PI, dec: 'hl_stern', m: 'neon' });
    for (i = 0; i < 4; i++) for (e = -1; e <= 1; e += 2) W.part(f, 'box', [e * 5.26, 8.0, -10.4 - i * 1.8], [0.12, 1.5, 1.1], '#d89a3c', { m: 'neon' });
    [-3.8, 0, 3.8].forEach(function (x, k) {
      P.part(f, 'box', [x, 11.2, -17.0], [0.24, 2.0, 0.24], '#3a3c44'); pen.part(f, 'hexprism', [x, 13.1, -17.0], [1.4, 1.9, 1.4], '#dcae68', { m: 'neon' }); P.part(f, 'cone', [x, 14.5, -17.0], [1.7, 0.9, 1.7], '#3a3c44');
      var q = point(f, [x, 13.1, -17.0]);
      sprite(pen, q[0], q[1], q[2], k === 1 ? 13 : 10, k === 1 ? 13 : 10, 'hl_glow_g', 1);
    });
    // masts, yards, sails -- bellied with the wind, then hanging in rags
    [[6.2, 31, 17], [-2.0, 35, 18], [-11.6, 27, 13]].forEach(function (m, k) {
      var z = m[0], h = m[1], w = m[2], base = k === 2 ? 10 : 5.6;
      P.part(f, 'cyl', [0, base + h / 2, z], [1.2, h, 1.2], '#8a6442');
      P.part(f, 'cyl', [0, base + h * 0.62, z], [3.4, 0.5, 3.4], '#6a4a30');
      for (i = 0; i < 3; i++) {
        var y = base + h * (0.36 + i * 0.27), ww = w * (1 - i * 0.2), hh = h * (0.25 - i * 0.03) * Math.max(0.3, o.sail), torn = o.sail < 0.9;
        P.part(f, 'cyl', [0, y, z + 0.5], [0.44, ww, 0.44], '#6a4a30', { rz: Math.PI / 2 + (torn ? 0.14 * (i % 2 ? 1 : -1) : 0) });
        for (var c = -1; c <= 1; c++) P.part(f, 'box', [c * ww * 0.31, y - hh / 2 - 0.2 - (torn ? Math.abs(c) * 1.1 : 0), z + 0.9 + (1 - Math.abs(c)) * (torn ? 0.1 : 0.8) + Math.sin(t * 1.7 + k + i) * 0.1], [ww * 0.32, hh, 0.22], (c + i) % 2 ? '#d8cdb4' : '#e8dec6', { ry: -c * (torn ? 0 : 0.24), rz: torn ? c * 0.12 : 0 });
      }
      pen.part(f, 'box', [0, base + 5.2, z + 1.2], [0.6, 0.9, 0.6], '#dcae68', { m: 'neon' });
      var g = point(f, [0, base + 5.2, z + 1.2]);
      sprite(pen, g[0], g[1], g[2], 9, 9, 'hl_glow_g', 0.8);
    });
    for (e = -1; e <= 1; e += 2) [6.2, -2.0].forEach(function (z) { P.rod(point(f, [e * 5.0, 7.6, z - 1]), point(f, [0, 26, z]), 0.12, '#c8b088', null, 'box'); });
    // port and starboard; the ensign, which she dips if she is safe
    [[1, 'r'], [-1, 'n']].forEach(function (l) { var q = point(f, [l[0] * 5.4, 8.6, 9]); pen.part(f, 'box', [l[0] * 5.3, 8.6, 9], [0.5, 0.7, 0.5], rgbHex(GLOW[l[1]], 0.84), { m: 'neon' }); sprite(pen, q[0], q[1], q[2], 7, 7, 'hl_glow_' + l[1], 0.6); });
    P.rod(point(f, [0, 10.2, -17.4]), point(f, [0, 20, -20]), 0.3, '#8a6442');
    for (i = 0; i < 7; i++) { var u = (i + 0.5) / 7; P.part(f, 'box', [Math.sin(t * 5 - u * 5) * u * 0.7, 18.2 - o.dip * 5.4 - u * 0.5, -20.2 - u * 5], [0.1, 3.0, 0.76], i < 3 ? '#2a4a8a' : (i % 2 ? '#e8e0d0' : '#c8302a')); }
    // the crew: pleased with themselves, until they are not
    if (pen.away(o.p) < 170 && M()) {
      var wrecked = phase === 'hulk';
      [[-2.6, 11.4, 2.9], [3.4, 2.4, 1.3], [-3.6, 3.4, -1.4], [2.2, -6.4, 0.4], [0, -12.6, 0]].forEach(function (c, k) {
        var deck = k === 0 ? 6.5 : k === 4 ? 10.3 : 5.75, m = M().idle(t, k);
        if (wrecked && s < 7) m = M().merge(m, M().cheer(t * 1.4, k), { turn: Math.sin(t * 5 + k) * 0.8 });
        else if (wrecked) m = M().merge(m, M().sip(t, k), { sit: 'ground', hold: 'mug' });
        else if (k === 0) m = M().merge(m, { ra: -1.5, rx: 0.1 });
        else if (k < 3) m = M().merge(m, M().wave(t + k, k === 1 ? 1 : -1));
        folk(W, child(f, [c[0], deck, c[1]], 0, wrecked ? c[2] + Math.sin(t * 0.3 + k) : (k === 4 || k === 0 ? 0 : c[2]), 0), dressed(SHIPS_CREW[k], M().merge(m, { t: t })));
      });
    }
    // the sea at her forefoot, and the light she lays on it
    if (phase !== 'hulk' && phase !== 'sunk') {
      for (i = 0; i < 9; i++) for (e = -1; e <= 1; e += 2) {
        var v = (t * 0.7 + i / 9) % 1, r = 1 + v * 3.4, q2 = point(frame(o.p, o.yaw, 1), [e * (1.2 + v * 9), 0, 17 - v * 26]);
        pen.r.pushRaw('box', q2[0], -0.9, q2[2], 0, o.yaw + e * 0.3, 0, r, 0.1, r * 1.5, Rigs.rgb(i % 2 ? '#8ae0e8' : '#d8f0f8'), 0.5 * (1 - v), 0, 2, 0, null);
      }
    }
    var wl = slot('hl_pool_g');
    if (wl) pen.r.pushRaw('box', o.p[0], -0.84, o.p[2], -Math.PI / 2, 0, 0, 46, 46, 0.02, WHITE, -1, 0, 2, 0, wl, false);
  }

  /* What she is doing now: the twist's client half says (or a picture's job
     does, through the rig's events). */
  function shipNow(t) {
    var s = STATE.ship;
    if (!s || !s.phase) return null;
    var since = t - s.t0;
    if (s.phase === 'pass' && since > 15) { STATE.ship = null; return null; }
    return { phase: s.phase, since: since, side: s.side, o: course(s.phase, since, s.side) };
  }
  Rigs.register('lamps_prudence', function (spec) {
    return {
      radius: 2000,
      event: function (kind, msg) {
        if (kind !== 'lamps_state') return;
        var now = { phase: msg.phase, side: msg.side || 0, t0: Rigs.clock() - (msg.since || 0) };
        STATE.ship = msg.phase && msg.phase !== 'sunk' ? now : null;
        STATE.sunk = msg.phase === 'sunk' ? now : null;
        if (msg.lamps) STATE.lamps = msg.lamps;
        STATE.on = msg.phase === 'lamps'; STATE.team = msg.team || '';
      },
      draw: function (pen, t) {
        var n = shipNow(t), old = STATE.sunk;
        STATE.aim = null;
        // the last one, going down as the next is sighted
        if (old) {
          var w = course('sunk', t - old.t0, old.side);
          if (w.fade <= 0.02) STATE.sunk = null;
          else { w.p = [w.p[0] + spec.p[0], spec.p[1] + w.p[1], w.p[2] + spec.p[2]]; drawPrudence(pen, w, t, 'sunk', t - old.t0, null); }
        }
        if (!n) return;
        var o = n.o;
        o.p = [o.p[0] + spec.p[0], spec.p[1] + o.p[1], o.p[2] + spec.p[2]];
        if (n.phase === 'steer') STATE.aim = [o.p[0], 12, o.p[2]];
        if (o.fade > 0.05) drawPrudence(pen, o, t, n.phase, n.since, null);
        if (n.phase === 'hulk') {
          // her crates, tumbled down her side: the way up (they are solid,
          // and where the map has them)
          var in1 = n.side > 0 ? -1 : 1, P = lit(pen, [0.72, 0.64, 0.66]), up = smooth((n.since - 0.1) / 0.5);
          [[7.4, -13.4, 0.6, 3.5], [7.2, -9.7, 3.0, 3.5]].forEach(function (c, k) {
            var h = (c[2] + 3) * up, q = frame([o.p[0] + in1 * c[0], -3 + h / 2, o.p[2] + c[1]], 0, 1);
            P.part(q, 'box', [0, 0, 0], [c[3], h, c[3]], k ? '#a87c50' : '#96693f');
            for (var e = -1; e <= 1; e += 2) { P.part(q, 'box', [e * (c[3] / 2 - 0.2), 0, 0], [0.46, h + 0.08, c[3] + 0.1], '#6a4a30'); P.part(q, 'box', [0, e * (h / 2 - 0.2), 0], [c[3] + 0.1, 0.44, c[3] + 0.06], '#6a4a30'); }
          });
          // the sea breaking over her, alight
          for (var i = 0; i < 16; i++) {
            var u = (t * 0.55 + i / 16) % 1, a = i * 2.39, r = 7 + u * 5;
            pen.part(frame([o.p[0] + Math.sin(a) * r * 0.8, -0.6 + Math.sin(u * Math.PI) * 3.4 * hash(i + Math.floor(t * 0.55 + i / 16)), o.p[2] + Math.cos(a) * r * 2], i, 1), 'sph', [0, 0, 0], [2.6 * (1 - u) + 0.5, 2.0 * (1 - u) + 0.4, 2.6 * (1 - u) + 0.5], i % 3 ? '#a8d8e8' : '#58c8d8', { a: 0.34 * (1 - u), m: 'neon' });
          }
        }
      }
    };
  });

  // ================================================== the twist's client half
  var EXT = global.PBTwists = global.PBTwists || { kinds: {}, register: function (kind, def) { this.kinds[kind] = def; } };
  var NAMES = { red: 'SCARLET', blue: 'AZURE' }, INKS = { red: '#ff7a6a', blue: '#7ab8ff', '': '#8a7a5a' };
  var hudNode = null, hudTimer = 0, hudText = '', holding = false;

  function clockNow() { return Rigs.clock(); }
  function spots(api) { var ph = api.arena && api.arena.markers && api.arena.markers.points; return (ph && ph.lamp || []).slice().sort(function (a, b) { return a.i - b.i; }); }
  function phase() { return STATE.ship ? STATE.ship.phase : ''; }
  function since() { return STATE.ship ? clockNow() - STATE.ship.t0 : 0; }
  function capital(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
  function tally() { var r = 0, b = 0; STATE.lamps.forEach(function (c) { if (c === 'red') r++; else if (c === 'blue') b++; }); return [r, b]; }
  function decode(text) { return String(text || '').split('').map(function (c) { return c === 'r' ? 'red' : c === 'b' ? 'blue' : ''; }); }
  function nearLamp(api) {
    var me = api.myPos(), best = null, d0 = 4.6;
    spots(api).forEach(function (m) { var d = Math.hypot(m.p[0] - me[0], m.p[2] - me[2]); if (d < d0 && Math.abs(m.p[1] - me[1]) < 3.2) { best = m; d0 = d; } });
    return best;
  }

  /* Over the chase: nine lamps in a row in the colours they burn in, the
     count, and how far off she is. */
  function showHud(api) {
    var ph = phase(), host = document.querySelector('#game-root .hud');
    if (!host) return;
    if (!hudNode || !hudNode.parentNode) {
      hudNode = document.createElement('div');
      hudNode.id = 'pb-lamps';
      hudNode.style.cssText = 'position:absolute;left:50%;top:132px;transform:translateX(-50%);padding:6px 14px 7px;border-radius:12px;background:rgba(8,12,34,.66);' +
        'border:1px solid rgba(255,194,74,.4);color:#ffe6b0;font:700 13px/1.35 Georgia,serif;text-align:center;letter-spacing:.03em;pointer-events:none;display:none;white-space:nowrap';
      host.appendChild(hudNode);
      hudText = '';
    }
    var n = tally(), html = '', left;
    if (ph === 'sighted') html = 'A SAIL TO THE SOUTH &mdash; get to a Great Lamp!';
    else if (ph === 'lamps') {
      left = Math.max(0, Math.ceil(LOOK - since()));
      html = '<span style="color:' + INKS.red + ';font-size:17px">' + n[0] + '</span> &nbsp;' + spots(api).map(function (m, i) {
        var c = STATE.lamps[i] || '';
        return '<span title="' + api.esc(m.name) + '" style="display:inline-block;width:11px;height:14px;margin:0 2px;border-radius:5px 5px 3px 3px;vertical-align:-2px;border:1px solid ' + INKS[c] +
          ';background:' + (c ? INKS[c] : 'transparent') + (c ? ';box-shadow:0 0 8px ' + INKS[c] : '') + '"></span>';
      }).join('') + '&nbsp; <span style="color:' + INKS.blue + ';font-size:17px">' + n[1] + '</span><br>the Prudence, ' + Math.round(Math.max(0, course('lamps', since(), 0).p[2] - 100) / 2) * 2 + ' studs off, makes up her mind in <b>' + left + '</b>';
    } else if (ph === 'steer') {
      var side = STATE.ship.side;
      html = side ? 'SHE IS STEERING FOR THE <span style="color:' + INKS[side < 0 ? 'red' : 'blue'] + '">' + NAMES[side < 0 ? 'red' : 'blue'] + '</span> BEACH &nbsp;' + n[0] + ' &ndash; ' + n[1]
        : 'THE LAMPS ARE EVEN &mdash; SHE BEARS AWAY';
    } else if (ph === 'hulk') {
      html = 'AGROUND ON THE <span style="color:' + INKS[STATE.ship.side < 0 ? 'red' : 'blue'] + '">' + NAMES[STATE.ship.side < 0 ? 'red' : 'blue'] + '</span> BEACH &mdash; the sea has her in <b>' + Math.max(0, Math.ceil(24 - since())) + '</b>';
    }
    if (html !== hudText) { hudNode.innerHTML = html; hudText = html; hudNode.style.display = html ? 'block' : 'none'; }
    clearTimeout(hudTimer);
    hudTimer = setTimeout(function () { if (hudNode) hudNode.style.display = 'none'; hudText = ''; }, 900);
  }

  function setPhase(ph, side, at) {
    STATE.ship = ph ? { phase: ph, side: side || 0, t0: clockNow() - (at || 0) } : null;
    STATE.on = ph === 'lamps' || ph === 'sighted';
  }
  function sidePoint(api, side) { var c = api.centre(); return [c[0] + side * REEF[0], 0, c[2] + REEF[1] - 16]; }

  EXT.register('merchantman', {
    text: { warn: 'A SAIL TO THE SOUTH!', warnSub: 'The merchantman Prudence, steering by the lights...',
            on: 'LIGHT THE GREAT LAMPS!', onSub: 'Hold E at one -- she runs aground for the crew with the most of them burning',
            off: 'The Great Lamps burn down', colour: '#ffc24a', chip: 'MERCHANTMAN' },
    map: function () { STATE.lamps = []; STATE.hold = {}; STATE.sunk = null; setPhase('', 0); },
    reset: function (api) { STATE.lamps = []; STATE.hold = {}; STATE.sunk = null; setPhase('', 0); STATE.team = api.myTeam(); },
    message: function (msg, api) {
      var me = api.client.myId, mine = api.myTeam();
      if (msg.k === 'tw_lamp') {
        STATE.lamps[msg.i] = msg.team;
        var m = spots(api)[msg.i];
        if (m) {
          api.playAt('pb_lamps_light', m.p, msg.by === me ? 1 : 0.7);
          var parts = api.particles();
          if (parts) for (var i = 0; i < 16; i++) {
            parts.spawn({ p: [m.p[0] + (Math.random() - 0.5), m.p[1] + 4, m.p[2] + (Math.random() - 0.5) - 2.6], v: [(Math.random() - 0.5) * 7, 4 + Math.random() * 6, (Math.random() - 0.5) * 7], life: 0.9, size: 0.5,
              grow: -0.4, gravity: -12, spin: 4, blend: 'add', shape: 'spark', colors: msg.team === 'red' ? ['#ffe0d0', '#ff5a48'] : ['#e0f0ff', '#5a9aff'] });
          }
          if (msg.by === me) api.banner('YOU LIT ' + api.esc(String(m.name || 'A LAMP').toUpperCase()), 'It burns ' + (msg.team === 'red' ? 'scarlet' : 'azure') + ' &bull; ' + msg.n[0] + ' &ndash; ' + msg.n[1], 'good', 1700);
          else if (msg.team !== mine) api.toast(api.esc(api.nameOf(msg.by)) + ' lit ' + api.esc(m.name || 'a lamp') + ' for the ' + api.esc(api.arena.teamName(msg.team)), 'bad');
        }
        return;
      }
      if (msg.k !== 'tw_ship') return;
      if (msg.s === 'hit') {
        if (msg.who === me) { api.banner('RUN DOWN BY THE PRUDENCE!', 'Never stand on the reef when she is coming in', 'bad', 1800); api.shake(1, 0.8); }
        return;
      }
      var was = phase();
      if (msg.s === '' && was === 'hulk') {
        STATE.sunk = { side: STATE.ship.side, t0: clockNow() };
        setPhase('', 0);
        api.playAt('pb_lamps_creak', sidePoint(api, STATE.sunk.side), 0.8);
        api.toast('The sea has the Prudence off -- she will be back');
        return;
      }
      if (msg.s === '' && was === 'pass') return;              // (she sails out of sight by herself)
      if (msg.s === 'sighted' || msg.s === 'lamps' && !msg.late && was !== 'sighted') STATE.lamps = [];
      setPhase(msg.s, msg.side, msg.late ? msg.at : 0);
      if (msg.late) return;
      if (msg.s === 'sighted') {
        api.client.audio.play('pb_lamps_bells', { volume: 0.7 });
      } else if (msg.s === 'steer') {
        if (msg.side) api.banner('SHE IS COMING IN', 'on the ' + (msg.side < 0 ? 'Scarlet' : 'Azure') + ' beach &bull; ' + Math.max(msg.n[0], msg.n[1]) + ' lamps to ' + Math.min(msg.n[0], msg.n[1]), (msg.side < 0 ? 'red' : 'blue') === mine ? 'good' : 'bad', 2600);
        else api.banner('THE LAMPS ARE EVEN', 'The Prudence bears away, and dips her ensign', 'area', 3000);
        api.client.audio.play('pb_lamps_horn', { volume: 0.6 });
      } else if (msg.s === 'hulk') {
        var ours = (msg.side < 0 ? 'red' : 'blue') === mine, at = sidePoint(api, msg.side), you = api.myPos(), d = Math.hypot(you[0] - at[0], you[2] - at[2]);
        api.banner(ours ? 'SHE IS OURS!' : 'THEY HAVE THE PRUDENCE!', ours ? 'Aground on our beach -- her gold is all over the sand' : 'Her gold is all over their beach -- get there first', ours ? 'good' : 'bad', 3600);
        api.client.audio.play('pb_lamps_crash', { volume: clamp(1 - d / 340, 0.3, 1) });
        if (d < 130) api.shake(1.1 * (1 - d / 130), 1.2);
        var ps = api.particles();
        if (ps) for (var k = 0; k < 46; k++) {
          ps.spawn({ p: [at[0] + (Math.random() - 0.5) * 10, 1 + Math.random() * 4, at[2] + (Math.random() - 0.5) * 8], v: [(Math.random() - 0.5) * 30, 10 + Math.random() * 18, -Math.random() * 20], life: 1.7, size: 1.2,
            grow: 0.4, gravity: -34, spin: 5, blend: 'normal', shape: 'spark', colors: k % 3 ? ['#ffffff', '#bfe8f0', '#78c8d8'] : ['#8a6442', '#5a3c2c', '#c89a34'] });
        }
      }
    },
    draw: function (r, dt, time, api) {
      var tw = (api.ax() || {}).tw, me = api.client.myId, mineHold = null;
      STATE.team = api.myTeam();
      STATE.hold = {};
      if (tw && tw.l) {
        STATE.lamps = decode(tw.l);
        if (tw.ph !== phase() && tw.ph !== 'sighted') setPhase(tw.ph, tw.s, tw.t);
        (tw.h || []).forEach(function (h) { STATE.hold[h[0]] = { team: h[1] ? 'blue' : 'red', k: h[2] }; if (h[3] === me) mineHold = h; });
      }
      if (!phase() && STATE.lamps.length && !tw) STATE.lamps = [];
      if (mineHold) {
        var m = spots(api)[mineHold[0]];
        api.arena.setHold(mineHold[2], 'LIGHTING ' + api.esc(String((m && m.name) || 'the lamp').toUpperCase()));
        holding = true;
      } else if (holding) { api.arena.setHold(null); holding = false; }
      if (phase() && api.arena.phase === 'active') showHud(api);
      // a name over each Great Lamp that is not ours yet, while they are in play
      if (STATE.on && r.queueTag) {
        var you = api.myPos();
        spots(api).forEach(function (s, i) {
          var c = STATE.lamps[i] || '';
          if (c && c === STATE.team) return;
          var d = Math.hypot(s.p[0] - you[0], s.p[1] - you[1], s.p[2] - you[2]);
          if (d > 14) r.queueTag('pb_lamp' + i, String(s.name || 'lamp').toUpperCase(), c ? INKS[c] : '#ffd98a', Math.round(d) + ' studs', [s.p[0], s.p[1] + 9, s.p[2] - 2.6], d > 90 ? 1.5 : 1.05);
        });
      }
    },
    use: function (api) {
      if (phase() !== 'lamps') return false;
      var m = nearLamp(api);
      return !!m && STATE.lamps[m.i] !== api.myTeam();
    },
    prompt: function (api) {
      var ph = phase();
      if (ph === 'steer' && STATE.ship.side) {
        var at = sidePoint(api, STATE.ship.side), me = api.myPos();
        if (Math.abs(me[0] - at[0]) < 9 && me[2] > at[2] - 6) return 'GET OFF THE REEF -- SHE IS COMING IN!';
      }
      if (ph !== 'lamps' && ph !== 'sighted') return '';
      var m = nearLamp(api);
      if (!m) return '';
      var c = STATE.lamps[m.i] || '';
      if (ph === 'sighted') return 'Wait for it... ' + (m.name || 'the lamp') + ' can be lit when the bells stop';
      if (c === api.myTeam()) return capital(m.name || 'this lamp') + ' burns for us -- keep them off it';
      if (api.carrying() === 'chest' || api.carrying() === 'idol') return 'It takes a free hand to light a lamp -- R tosses what you carry';
      return 'Hold E to ' + (c ? 'take over ' : 'light ') + (m.name || 'the lamp');
    }
  });

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    var bell = function (self, ms, f, vol, dur) {
      self.later(ms, function () {
        this.tone({ type: 'sine', freq: f, freqEnd: f * 0.995, dur: dur, gain: 0.16 * vol }); this.tone({ type: 'sine', freq: f * 2.76, freqEnd: f * 2.74, dur: dur * 0.5, gain: 0.06 * vol });
        this.tone({ type: 'triangle', freq: f * 5.4, freqEnd: f * 5.3, dur: 0.12, gain: 0.04 * vol });
      });
    };
    GA.register('pb_lamps_bells', function (vol) { for (var i = 0; i < 8; i++) bell(this, i * 330 + (i % 2) * 40, i % 2 ? 620 : 784, vol, 1.3); });
    GA.register('pb_twist_merchantman', function (vol) {
      for (var i = 0; i < 4; i++) bell(this, i * 420, 523, vol, 1.5);
      this.tone({ type: 'sawtooth', freq: 98, freqEnd: 92, dur: 2.2, gain: 0.05 * vol });
    });
    GA.register('pb_lamps_bell', function (vol) { bell(this, 0, 440, vol, 1.8); });
    GA.register('pb_lamps_light', function (vol) {
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 2600, dur: 0.35, gain: 0.3 * vol });
      bell(this, 120, 880, vol * 0.8, 0.9); bell(this, 210, 1318, vol * 0.7, 1.1);
    });
    GA.register('pb_lamps_horn', function (vol) {
      this.tone({ type: 'sawtooth', freq: 82, freqEnd: 78, dur: 1.9, gain: 0.12 * vol }); this.tone({ type: 'sawtooth', freq: 123, freqEnd: 117, dur: 1.9, gain: 0.07 * vol });
      this.noise({ filter: 'lowpass', freq: 260, freqEnd: 180, dur: 1.9, gain: 0.14 * vol });
    });
    GA.register('pb_lamps_crash', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1500, freqEnd: 90, dur: 2.6, gain: 0.8 * vol }); this.tone({ type: 'sine', freq: 64, freqEnd: 28, dur: 1.5, gain: 0.35 * vol });
      for (var i = 0; i < 7; i++) this.later(90 + i * 150, function () { this.noise({ filter: 'bandpass', freq: 500 + Math.random() * 900, freqEnd: 240, dur: 0.12, gain: 0.5 * vol }); });
      bell(this, 500, 392, vol * 0.7, 1.6); bell(this, 980, 370, vol * 0.6, 1.8);
    });
    GA.register('pb_lamps_creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 90, freqEnd: 150, dur: 0.9, gain: 0.05 * vol }); this.later(700, function () { this.tone({ type: 'sawtooth', freq: 140, freqEnd: 70, dur: 1.2, gain: 0.05 * vol }); });
      this.later(900, function () { this.noise({ filter: 'lowpass', freq: 700, freqEnd: 120, dur: 2.2, gain: 0.4 * vol }); });
    });
    GA.register('pb_lamps_cuckoo', function (vol) {
      this.tone({ type: 'triangle', freq: 660, freqEnd: 655, dur: 0.22, gain: 0.16 * vol }); this.later(300, function () { this.tone({ type: 'triangle', freq: 523, freqEnd: 518, dur: 0.34, gain: 0.16 * vol }); });
    });
    GA.register('pb_lamps_buzz', function (vol) { this.tone({ type: 'sawtooth', freq: 112, freqEnd: 124, dur: 2.5, gain: 0.03 * vol }); this.tone({ type: 'sawtooth', freq: 115, freqEnd: 121, dur: 2.5, gain: 0.03 * vol }); });
    GA.register('pb_lamps_chuff', function (vol) { this.noise({ filter: 'bandpass', freq: 420, freqEnd: 200, dur: 0.24, gain: 0.3 * vol }); this.later(560, function () { this.noise({ filter: 'bandpass', freq: 320, freqEnd: 180, dur: 0.2, gain: 0.2 * vol }); }); });
  }

  // ==== arrival and picture ====
  // (short and plain for now)
  var Intro = global.AreaIntro;
  if (Intro && Intro.register) {
    var K = Intro.kit;
    Intro.register('pb_lamps', {
      tagline: 'Ninety-nine are lit tonight.',
      accent: '#ffc24a',
      cues: [[0.4, 'pb_lamps_bell', 0.9], [2.9, 'pb_lamps_light', 0.9]],
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var g = ctx.createLinearGradient(0, 0, 0, K.VH), i, lit = K.seg(t, 0.5, 3.0) * 15;
        g.addColorStop(0, '#0a1238'); g.addColorStop(1, '#2c4a8c');
        ctx.fillStyle = g; ctx.fillRect(0, 0, K.VW, K.VH);
        for (i = 0; i < 15; i++) {
          var x = 60 + i * 106, h = 150 + 130 * Math.abs(Math.sin(i * 1.9)), w = 30 + 12 * Math.sin(i * 2.7);
          ctx.fillStyle = i % 2 ? '#16204a' : '#1c2858';
          ctx.fillRect(x - w / 2, 720 - h, w, h);
          if (i < lit) { K.dot(ctx, '#ffc24a', x, 712 - h, 90, 0.8); ctx.fillStyle = '#fff0c0'; ctx.fillRect(x - 9, 700 - h, 18, 22); }
        }
        ctx.fillStyle = '#0c1638'; ctx.fillRect(0, 715, K.VW, K.VH - 715);
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'Hundred Lamps Key').toUpperCase(), k = K.seg(t, 3.0, 3.6);
        if (k <= 0) return;
        ctx.save();
        ctx.globalAlpha *= k;
        var size = K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 110, 1300, 0.06);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#ffd98a';
        K.spaced(ctx, name, K.VW / 2, 320, size * 0.06);
        ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pb_lamps', {
      camera: [[-22, 12, 46], [0, 15, 0], 54],
      sky: { top: '#0a1238', horizon: '#3a5aa0', sun: [-0.4, 0.7, 0.5], clouds: 0.2, tint: '#9ab0f0' },
      build: function (parts, k) {
        k.box([0, -0.5, 0], [200, 1, 200], '#3a4a86', { st: 1 });
        [[0, -6, 34, '#8a7ab0'], [-20, -22, 24, '#c86a6a'], [20, -20, 27, '#5a9ab0'], [-38, -40, 30, '#8a7ab0'], [38, -42, 22, '#c8a05a']].forEach(function (l) {
          k.shape('cyl', [l[0], l[2] / 2, l[1]], [9, l[2], 9], l[3]);
          k.shape('cyl', [l[0], l[2] + 0.4, l[1]], [12, 0.8, 12], '#e8d8b0');
          k.shape('cyl', [l[0], l[2] + 3, l[1]], [5, 5, 5], '#ffcf6a', { m: 'neon' });
          k.shape('cone', [l[0], l[2] + 7, l[1]], [9, 4, 9], '#3a4470');
        });
        for (var i = 0; i < 8; i++) {
          var x = (i % 2 ? 1 : -1) * 9, z = 22 - Math.floor(i / 2) * 9;
          k.box([x, 3, z], [0.5, 6, 0.5], '#2a2c3a');
          k.box([x, 6.6, z], [1.2, 1.5, 1.2], ['#ffb84a', '#ff6a8a', '#6ad8e8', '#b08aff'][i % 4], { m: 'neon' });
        }
        k.player(-4, 22, 0.3, { anim: 'run', time: 0.3 });
        k.player(5, 15, -0.3, { anim: 'run', time: 0.7 });
      }
    });
  }
})(window);
