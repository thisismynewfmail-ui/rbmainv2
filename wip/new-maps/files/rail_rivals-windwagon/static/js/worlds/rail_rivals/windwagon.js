/* Rail Rivals -- Windwagon Flats (app/game/maps/events/rail_rivals/windwagon.py).

   One script for the line, loaded with the game after the world's own and
   on the world page for its picture:

   * its shapes: the six-sided plates of the salt crust and the ridge round
     each, a bellied sail, a flying flag (meshes of this file's own, beside
     the engine's box and cylinder);
   * its painted signs, flags, murals and crests;
   * the MIRROR: the flat lies under a finger of water and the whole world is
     drawn in it, upside down, every frame -- a real reflection, not a copy
     of the map built underneath.  And because it is drawn on its own, the
     water does not have to tell the truth: see Mirror.ghost and
     Mirror.dry.  In it you see yourself, even in the first person; you see
     the wind that is coming rather than the one that blows; and you see a
     train that nobody has ever caught;
   * the sky over it, the wind, and the race's twist as the Game View draws
     it (RailTwists.sails, for the plugin in rail_rivals.js): the masts and
     the canvas of both carts, the streaks of wind, the wind rose on the
     screen;
   * its sounds: the harps, canvas, the great whistle, the bell;
   * its moving scenery (rigs, all named ww_...);
   * its arrival scene and its world-page picture, at the end. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function wrap(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }
  function h1(n) { var s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }
  function rgb3(hex) {
    var n = parseInt(String(hex).slice(1), 16);
    return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
  }
  function seeded(seed) {
    var s = seed % 2147483647;
    if (s <= 0) s += 2147483646;
    return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
  }

  // ============================================================= meshes
  var Geo = global.Geometry;
  function meshOf(p, n, u, idx) {
    // wound counter-clockwise from outside, as the engine culls
    for (var t = 0; t < idx.length; t += 3) {
      var a = idx[t] * 3, b = idx[t + 1] * 3, c = idx[t + 2] * 3;
      var e1 = [p[b] - p[a], p[b + 1] - p[a + 1], p[b + 2] - p[a + 2]];
      var e2 = [p[c] - p[a], p[c + 1] - p[a + 1], p[c + 2] - p[a + 2]];
      var f = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]];
      var d = f[0] * (n[a] + n[b] + n[c]) + f[1] * (n[a + 1] + n[b + 1] + n[c + 1]) + f[2] * (n[a + 2] + n[b + 2] + n[c + 2]);
      if (d < 0) { var s = idx[t + 1]; idx[t + 1] = idx[t + 2]; idx[t + 2] = s; }
    }
    return { positions: new Float32Array(p), normals: new Float32Array(n), uvs: new Float32Array(u), indices: new Uint16Array(idx) };
  }
  var HEX = [];
  for (var hk = 0; hk < 6; hk++) HEX.push([Math.cos(hk * Math.PI / 3) * 0.5, Math.sin(hk * Math.PI / 3) * 0.5 / (Math.sqrt(3) / 2)]);
  function hexMesh() {
    // a prism: x across the points, z across the flats, a unit each way
    var p = [], n = [], u = [], idx = [], k, a, b, base;
    for (k = 0; k < 6; k++) {
      a = HEX[k]; b = HEX[(k + 1) % 6];
      var ang = (k + 0.5) * Math.PI / 3, nx = Math.cos(ang), nz = Math.sin(ang);
      base = p.length / 3;
      p.push(a[0], -0.5, a[1], b[0], -0.5, b[1], b[0], 0.5, b[1], a[0], 0.5, a[1]);
      for (var q = 0; q < 4; q++) n.push(nx, 0, nz);
      u.push(0, 0, 1, 0, 1, 1, 0, 1);
      idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
    }
    [0.5, -0.5].forEach(function (y) {
      base = p.length / 3;
      p.push(0, y, 0); n.push(0, y > 0 ? 1 : -1, 0); u.push(0.5, 0.5);
      for (k = 0; k < 6; k++) { p.push(HEX[k][0], y, HEX[k][1]); n.push(0, y > 0 ? 1 : -1, 0); u.push(HEX[k][0] + 0.5, HEX[k][1] + 0.5); }
      for (k = 0; k < 6; k++) idx.push(base, base + 1 + k, base + 1 + (k + 1) % 6);
    });
    return meshOf(p, n, u, idx);
  }
  function rimMesh(inner) {
    // the ridge of salt round a plate: a flat-topped frame, its inside
    // edge sloping down to the plate
    var p = [], n = [], u = [], idx = [], k, a, b, base;
    var mid = 1 - (1 - inner) * 0.55;
    function quad(v, nrm) {
      base = p.length / 3;
      for (var q = 0; q < 4; q++) { p.push(v[q][0], v[q][1], v[q][2]); n.push(nrm[0], nrm[1], nrm[2]); u.push(q === 1 || q === 2 ? 1 : 0, q > 1 ? 1 : 0); }
      idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
    }
    for (k = 0; k < 6; k++) {
      a = HEX[k]; b = HEX[(k + 1) % 6];
      var ang = (k + 0.5) * Math.PI / 3, nx = Math.cos(ang), nz = Math.sin(ang);
      quad([[a[0], 0.5, a[1]], [b[0], 0.5, b[1]], [b[0] * mid, 0.5, b[1] * mid], [a[0] * mid, 0.5, a[1] * mid]], [0, 1, 0]);
      quad([[a[0] * mid, 0.5, a[1] * mid], [b[0] * mid, 0.5, b[1] * mid], [b[0] * inner, -0.5, b[1] * inner], [a[0] * inner, -0.5, a[1] * inner]],
           [-nx * 0.5, 0.86, -nz * 0.5]);
      quad([[a[0], -0.5, a[1]], [b[0], -0.5, b[1]], [b[0], 0.5, b[1]], [a[0], 0.5, a[1]]], [nx, 0, nz]);
    }
    return meshOf(p, n, u, idx);
  }
  /* Cloth: a sheet a unit wide (x) and a unit high (y) whose depth is
     ``z(u, v)``, both sides of it, its picture the right way round on each. */
  function clothMesh(nu, nv, z) {
    var p = [], n = [], uv = [], idx = [];
    [1, -1].forEach(function (side) {
      var base = p.length / 3, e = 0.01;
      for (var j = 0; j <= nv; j++) {
        for (var i = 0; i <= nu; i++) {
          var a = i / nu, b = j / nv;
          p.push(a - 0.5, b - 0.5, z(a, b));
          var gx = (z(Math.min(1, a + e), b) - z(Math.max(0, a - e), b)) / (2 * e);
          var gy = (z(a, Math.min(1, b + e)) - z(a, Math.max(0, b - e))) / (2 * e);
          var l = Math.sqrt(gx * gx + gy * gy + 1);
          n.push(-gx / l * side, -gy / l * side, side / l);
          uv.push(side > 0 ? a : 1 - a, b);
        }
      }
      for (j = 0; j < nv; j++) {
        for (i = 0; i < nu; i++) {
          var c = base + j * (nu + 1) + i;
          idx.push(c, c + 1, c + nu + 2, c, c + nu + 2, c + nu + 1);
        }
      }
    });
    return meshOf(p, n, uv, idx);
  }
  if (Geo && Geo.register) {
    Geo.register('ww_hex', hexMesh());
    Geo.register('ww_rim', rimMesh(0.9));
    // a square sail full of wind: bellied most below its middle, held along
    // the yard at its head and by its two lower corners
    Geo.register('ww_sail', clothMesh(8, 7, function (u, v) {
      var side = Math.sin(Math.PI * u), foot = 1 - v;
      return Math.pow(side, 0.75) * Math.sin(Math.min(1, foot * 1.18 + 0.02) * Math.PI * 0.62) * (0.82 + 0.18 * foot);
    }));
    // a flag from its pole (u = 0) out: four pictures of one wave
    for (var fp = 0; fp < 4; fp++) {
      (function (phase) {
        Geo.register('ww_flag' + phase, clothMesh(7, 1, function (u) { return Math.sin(u * 7.5 - phase * TAU / 4) * 0.5 * Math.min(1, u * 1.6); }));
      })(fp);
    }
  }

  // ============================================================= decals
  /* The flat's painted faces, drawn once into the atlas the first time
     anything asks for them (a map part names them in its "dec").  What is
     left clear shows the part's own colour, so one drawing of a cracked
     plate or a flag's device does for every colour of plate and flag. */
  var T = global.Textures;
  var S = (T && T.CELL) || 128;
  function painter(name, fn) { if (T && T.registerPainter) T.registerPainter(name, fn); }
  function words(c, text, x, y, size, colour, max, font) {
    c.fillStyle = colour; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.font = 'bold ' + size + 'px ' + (font || '"Trebuchet MS", Verdana, sans-serif');
    if (max && c.measureText(text).width > max) {
      c.save(); c.translate(x, y); c.scale(max / c.measureText(text).width, 1); c.fillText(text, 0, 0); c.restore();
    } else c.fillText(text, x, y);
  }
  function star(c, x, y, n, r0, r1, turn) {
    c.beginPath();
    for (var i = 0; i < n * 2; i++) {
      var a = i / (n * 2) * TAU + (turn || 0) - Math.PI / 2, r = i % 2 ? r1 : r0;
      if (i) c.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); else c.moveTo(x + Math.cos(a) * r, y + Math.sin(a) * r);
    }
    c.closePath(); c.fill();
  }

  // ---- the crust: hair cracks and crystals; and coral, turned to stone
  function crust(seed, cracks, specks, ink) {
    return function (c) {
      var rnd = seeded(seed);
      c.clearRect(0, 0, S, S);
      for (var i = 0; i < specks; i++) {
        var x = rnd() * S, y = rnd() * S, r = 0.8 + rnd() * 2.4;
        c.fillStyle = rnd() < 0.55 ? 'rgba(255,255,255,0.55)' : ink + '0.16)';
        c.save(); c.translate(x, y); c.rotate(rnd() * 3); c.fillRect(-r, -r, r * 2, r * 2); c.restore();
      }
      c.lineCap = 'round';
      for (i = 0; i < cracks; i++) {
        var px = S * (0.2 + rnd() * 0.6), py = S * (0.2 + rnd() * 0.6), a = rnd() * TAU;
        c.strokeStyle = ink + (0.20 + rnd() * 0.16).toFixed(2) + ')'; c.lineWidth = 1 + rnd() * 1.2;
        c.beginPath(); c.moveTo(px, py);
        for (var k = 0; k < 6; k++) { a += (rnd() - 0.5) * 1.3; px += Math.cos(a) * 9; py += Math.sin(a) * 9; c.lineTo(px, py); }
        c.stroke();
      }
    };
  }
  painter('ww_salt1', crust(11, 5, 70, 'rgba(120,150,180,'));
  painter('ww_salt2', crust(23, 9, 34, 'rgba(150,140,140,'));
  painter('ww_salt3', function (c) {
    // a plate somebody has raked: curved furrows, like a garden of sand
    c.clearRect(0, 0, S, S);
    for (var i = 0; i < 13; i++) {
      c.strokeStyle = i % 2 ? 'rgba(130,150,175,0.22)' : 'rgba(255,255,255,0.5)'; c.lineWidth = 2.6;
      c.beginPath(); c.arc(-14, S + 10, 22 + i * 12, -Math.PI / 2, 0); c.stroke();
    }
  });
  painter('ww_rock', crust(41, 7, 60, 'rgba(70,40,18,'));
  painter('ww_fossil1', function (c) {
    // brain coral
    var rnd = seeded(7);
    c.clearRect(0, 0, S, S);
    c.lineCap = 'round';
    for (var n = 0; n < 9; n++) {
      var x = rnd() * S, y = rnd() * S, r = 9 + rnd() * 9;
      for (var k = 0; k < 11; k++) {
        var a = k / 11 * TAU;
        c.strokeStyle = 'rgba(70,40,20,0.30)'; c.lineWidth = 2.2;
        c.beginPath(); c.moveTo(x + Math.cos(a) * 3, y + Math.sin(a) * 3);
        c.quadraticCurveTo(x + Math.cos(a + 0.4) * r * 0.6, y + Math.sin(a + 0.4) * r * 0.6, x + Math.cos(a) * r, y + Math.sin(a) * r); c.stroke();
      }
      c.strokeStyle = 'rgba(255,226,170,0.42)'; c.lineWidth = 1.8;
      c.beginPath(); c.arc(x, y, r + 2, 0, TAU); c.stroke();
    }
  });
  painter('ww_fossil2', function (c) {
    // shells and a sea star, from when all this was a sea
    var rnd = seeded(19);
    c.clearRect(0, 0, S, S);
    for (var n = 0; n < 60; n++) { c.fillStyle = rnd() < 0.5 ? 'rgba(70,40,20,0.22)' : 'rgba(255,230,180,0.30)'; c.fillRect(rnd() * S, rnd() * S, 2 + rnd() * 4, 2 + rnd() * 3); }
    [[34, 40, 15], [92, 84, 19]].forEach(function (q) {
      c.strokeStyle = 'rgba(255,232,190,0.62)'; c.lineWidth = 2.4;
      c.beginPath();
      for (var a = 0; a < 15; a += 0.25) { var r = q[2] * a / 15; c.lineTo(q[0] + Math.cos(a) * r, q[1] + Math.sin(a) * r); }
      c.stroke();
      c.strokeStyle = 'rgba(80,45,22,0.35)'; c.lineWidth = 1.4;
      for (var k = 0; k < 12; k++) { var b = k / 12 * TAU; c.beginPath(); c.moveTo(q[0] + Math.cos(b) * q[2] * 0.55, q[1] + Math.sin(b) * q[2] * 0.55); c.lineTo(q[0] + Math.cos(b) * q[2], q[1] + Math.sin(b) * q[2]); c.stroke(); }
    });
    c.fillStyle = 'rgba(255,226,170,0.5)'; star(c, 92, 30, 5, 17, 6, 0.4);
  });
  painter('ww_stain', function (c) {
    // rust run down into the salt
    var rnd = seeded(31);
    c.clearRect(0, 0, S, S);
    for (var n = 0; n < 9; n++) {
      var x = rnd() * S, y = rnd() * S, r = 10 + rnd() * 24, g = c.createRadialGradient(x, y, 1, x, y, r);
      g.addColorStop(0, 'rgba(176,84,40,0.42)'); g.addColorStop(1, 'rgba(176,84,40,0)');
      c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2);
    }
  });

  // ---- the companies' canvas
  function crest(cloth, dark, draw) {
    return function (c) {
      c.fillStyle = cloth; c.fillRect(0, 0, S, S);
      // cloths sewn edge to edge, two of them pale
      c.fillStyle = '#fff3d6'; c.fillRect(0, 0, 14, S); c.fillRect(S - 14, 0, 14, S);
      c.fillStyle = 'rgba(0,0,0,0.13)';
      for (var i = 1; i < 8; i++) c.fillRect(i * 16 - 1, 0, 2, S);
      c.fillRect(0, 40, S, 2); c.fillRect(0, 82, S, 2);
      c.fillStyle = 'rgba(255,255,255,0.5)';
      for (i = 0; i < 16; i++) c.fillRect(i * 8 + 2, 5, 3, 3);
      c.fillStyle = '#ffe9b8'; c.beginPath(); c.arc(64, 62, 37, 0, TAU); c.fill();
      c.strokeStyle = dark; c.lineWidth = 4; c.beginPath(); c.arc(64, 62, 32, 0, TAU); c.stroke();
      draw(c, dark);
    };
  }
  painter('ww_crest_red', crest('#d8362a', '#8a1a12', function (c, dark) {
    // the Crimson Line: a sun coming up over a rail
    c.fillStyle = '#c4281c'; star(c, 64, 60, 12, 26, 15);
    c.fillStyle = '#ffe9b8'; c.beginPath(); c.arc(64, 60, 11, 0, TAU); c.fill();
    c.fillStyle = dark; c.fillRect(38, 74, 52, 5);
    for (var i = 0; i < 6; i++) c.fillRect(41 + i * 9, 79, 4, 5);
  }));
  painter('ww_crest_blue', crest('#3f86cc', '#1d4876', function (c, dark) {
    // the Bluebird Express: a bluebird, going like the wind
    c.fillStyle = '#2f6aa8';
    c.beginPath(); c.moveTo(38, 66); c.quadraticCurveTo(56, 48, 78, 56); c.lineTo(92, 50); c.lineTo(84, 62); c.quadraticCurveTo(74, 78, 54, 76); c.closePath(); c.fill();
    c.beginPath(); c.moveTo(56, 60); c.quadraticCurveTo(48, 34, 70, 32); c.quadraticCurveTo(64, 48, 74, 60); c.closePath(); c.fill();
    c.fillStyle = '#f0a05a'; c.beginPath(); c.moveTo(60, 74); c.quadraticCurveTo(72, 74, 82, 64); c.quadraticCurveTo(74, 80, 60, 74); c.fill();
    c.fillStyle = dark; c.beginPath(); c.moveTo(38, 66); c.lineTo(22 + 10, 60); c.lineTo(40, 70); c.fill();
    c.fillStyle = '#ffffff'; c.beginPath(); c.arc(82, 57, 2.4, 0, TAU); c.fill();
  }));

  // ---- signs
  function plaque(text, flip) {
    return function (c) {
      c.save();
      if (flip) { c.translate(0, S); c.scale(1, -1); }
      c.fillStyle = '#1d3a5c'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#e8b23a'; c.fillRect(0, 0, S, 9); c.fillRect(0, S - 9, S, 9);
      c.save(); c.translate(64, 68); c.scale(1, 2.6);
      words(c, text, 0, 0, 30, '#fff6de', 118, 'Georgia, serif');
      c.restore(); c.restore();
    };
  }
  painter('ww_sign_m', plaque('MIRROR', false));
  painter('ww_sign_s', plaque('STATION', false));
  painter('ww_sign_mw', plaque('MIRROR', true));
  painter('ww_sign_sw', plaque('STATION', true));
  painter('ww_tides', function (c) {
    c.fillStyle = '#fdf6e2'; c.fillRect(0, 0, S, S);
    c.strokeStyle = '#1d3a5c'; c.lineWidth = 4; c.strokeRect(4, 4, S - 8, S - 8);
    words(c, 'TIDE TABLE', 64, 20, 16, '#1d3a5c', 112);
    c.fillStyle = '#1d3a5c'; c.fillRect(12, 31, 104, 2);
    [['MON', '1 INCH'], ['TUE', '1 INCH'], ['WED', '1 INCH'], ['THU', '2 (RAIN)'], ['FRI', '1 INCH'], ['SAT', '1 INCH']].forEach(function (r, i) {
      words(c, r[0], 34, 42 + i * 14, 12, '#1d3a5c', 40); words(c, r[1], 84, 42 + i * 14, 12, i === 3 ? '#c4281c' : '#3a5a7c', 60);
    });
  });

  painter('ww_coralhall', function (c) {
    c.fillStyle = '#7a4e2c'; c.fillRect(0, 0, S, S);
    c.save(); c.translate(64, 66); c.scale(1, 5.2); words(c, 'THE CORAL HALL', 0, 0, 17, '#ffe2ac', 116, 'Georgia, serif'); c.restore();
  });
  painter('ww_ammonite', function (c) {
    // the biggest thing in the wall: an ammonite as wide as a wagon
    c.fillStyle = '#8a5a34'; c.fillRect(0, 0, S, S);
    var rnd = seeded(3), i, a, r;
    for (i = 0; i < 90; i++) { c.fillStyle = rnd() < 0.5 ? 'rgba(60,34,16,0.25)' : 'rgba(240,206,150,0.18)'; c.fillRect(rnd() * S, rnd() * S, 3, 3); }
    c.save(); c.translate(60, 66); c.scale(1, 1.32);
    c.strokeStyle = '#e8c48c'; c.lineWidth = 9; c.lineCap = 'round';
    c.beginPath();
    for (a = 0; a < 17; a += 0.12) { r = 1.5 + 2.55 * a; if (r > 42) break; c.lineTo(Math.cos(a) * r, Math.sin(a) * r); }
    c.stroke();
    c.strokeStyle = '#8a5a34'; c.lineWidth = 1.6;
    for (a = 1; a < 17; a += 0.2) { r = 1.5 + 2.55 * a; if (r > 42) break; c.beginPath(); c.moveTo(Math.cos(a) * (r - 4), Math.sin(a) * (r - 4)); c.lineTo(Math.cos(a - 0.1) * (r + 4), Math.sin(a - 0.1) * (r + 4)); c.stroke(); }
    c.restore();
  });
  // ---- what the painters did to the dead engines
  painter('ww_mural1', function (c) {
    // an eye, wide awake
    c.fillStyle = '#18b0a6'; c.fillRect(0, 0, S, S);
    for (var i = 0; i < 14; i++) { c.fillStyle = ['#f2a62e', '#ee6a50', '#ffe9b8'][i % 3]; c.save(); c.translate(64, 64); c.rotate(i / 14 * TAU); c.fillRect(46, -5, 40, 10); c.restore(); }
    c.fillStyle = '#fffaf0'; c.beginPath(); c.moveTo(8, 64); c.quadraticCurveTo(64, 8, 120, 64); c.quadraticCurveTo(64, 120, 8, 64); c.fill();
    c.fillStyle = '#2f6aa8'; c.beginPath(); c.arc(64, 64, 26, 0, TAU); c.fill();
    c.fillStyle = '#14202e'; c.beginPath(); c.arc(64, 64, 13, 0, TAU); c.fill();
    c.fillStyle = '#ffffff'; c.beginPath(); c.arc(56, 55, 6, 0, TAU); c.fill();
  });
  painter('ww_mural2', function (c) {
    // flowers as big as wheels
    c.fillStyle = '#2a4a8a'; c.fillRect(0, 0, S, S);
    [[28, 36, '#f08fa8', '#ffd95e'], [92, 30, '#f2a62e', '#c4281c'], [60, 92, '#fdfcf8', '#f2a62e'], [112, 98, '#ee6a50', '#ffe9b8'], [10, 100, '#8a6ad8', '#ffe9b8']].forEach(function (f) {
      c.fillStyle = f[2];
      for (var k = 0; k < 7; k++) { var a = k / 7 * TAU; c.beginPath(); c.ellipse(f[0] + Math.cos(a) * 14, f[1] + Math.sin(a) * 14, 11, 7, a, 0, TAU); c.fill(); }
      c.fillStyle = f[3]; c.beginPath(); c.arc(f[0], f[1], 8, 0, TAU); c.fill();
    });
    c.strokeStyle = '#4ac07a'; c.lineWidth = 4; c.beginPath(); c.moveTo(60, 110); c.quadraticCurveTo(40, 124, 20, 128); c.moveTo(28, 52); c.quadraticCurveTo(24, 80, 36, 128); c.stroke();
  });
  painter('ww_mural3', function (c) {
    // a flamingo in a hurry
    c.fillStyle = '#ffd95e'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#ee6a50'; c.beginPath(); c.arc(100, 26, 18, 0, TAU); c.fill();
    c.fillStyle = '#e8447a'; c.beginPath(); c.ellipse(56, 70, 30, 18, -0.15, 0, TAU); c.fill();
    c.strokeStyle = '#e8447a'; c.lineWidth = 9; c.lineCap = 'round'; c.beginPath(); c.moveTo(78, 60); c.quadraticCurveTo(112, 58, 92, 34); c.stroke();
    c.beginPath(); c.arc(91, 31, 8, 0, TAU); c.fill(); c.fillStyle = '#1a1a1e'; c.fillRect(94, 32, 14, 6);
    c.lineWidth = 4; c.beginPath(); c.moveTo(50, 86); c.lineTo(28, 106); c.lineTo(40, 124); c.moveTo(62, 86); c.lineTo(86, 100); c.lineTo(106, 96); c.stroke();
    c.fillStyle = '#ffffff'; for (var i = 0; i < 4; i++) c.fillRect(4, 40 + i * 14, 22 - i * 4, 4);
  });
  painter('ww_mural4', function (c) {
    // waves, for the sea that was
    ['#0f4a7a', '#1a6aa8', '#2c92c8', '#58b4ea', '#9ad8f2'].forEach(function (col, i) {
      c.fillStyle = col; c.beginPath(); c.moveTo(0, S);
      for (var x = 0; x <= S; x += 4) c.lineTo(x, 112 - i * 22 + Math.sin(x / 13 + i * 1.7) * 9);
      c.lineTo(S, S); c.fill();
    });
    c.globalCompositeOperation = 'destination-over'; c.fillStyle = '#ffe2c0'; c.fillRect(0, 0, S, S); c.globalCompositeOperation = 'source-over';
    c.fillStyle = '#fdfcf8'; c.beginPath(); c.moveTo(60, 40); c.lineTo(60, 8); c.lineTo(86, 36); c.closePath(); c.fill();
    c.fillStyle = '#c4281c'; c.beginPath(); c.moveTo(44, 42); c.lineTo(92, 42); c.lineTo(82, 54); c.lineTo(54, 54); c.closePath(); c.fill();
  });
  painter('ww_mural5', function (c) {
    c.fillStyle = '#fdfcf8'; c.fillRect(0, 0, S, S);
    for (var i = 0; i < 26; i++) { c.fillStyle = ['#ee6a50', '#18b0a6', '#f2a62e', '#8a6ad8', '#e8447a'][i % 5]; c.beginPath(); c.arc(h1(i) * S, h1(i + 50) * S, 3 + h1(i + 9) * 9, 0, TAU); c.fill(); }
    c.save(); c.translate(64, 64); c.rotate(-0.08); c.scale(1, 1.9);
    words(c, 'SOMEBODY', 0, -15, 22, '#14202e', 116, 'Impact, "Arial Black", sans-serif'); words(c, 'OIL ME', 0, 13, 32, '#c4281c', 116, 'Impact, "Arial Black", sans-serif');
    c.restore();
  });

  // ---- the Grand Saline
  painter('ww_rose', function (c) {
    // the rose window: a wind rose in glass
    c.fillStyle = '#fdf3dc'; c.fillRect(0, 0, S, S);
    c.save(); c.translate(64, 64);
    var ring = ['#2cc4c0', '#f2a62e', '#ee6a50', '#58b4ea', '#f08fa8', '#8a6ad8'], i;
    for (i = 0; i < 16; i++) { c.fillStyle = ring[i % 6]; c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, 60, i / 16 * TAU, (i + 1) / 16 * TAU); c.fill(); }
    c.fillStyle = '#1d3a5c'; c.beginPath(); c.arc(0, 0, 40, 0, TAU); c.fill();
    for (i = 0; i < 8; i++) { c.save(); c.rotate(i / 8 * TAU); c.fillStyle = i % 2 ? '#ffd95e' : '#fdfcf8'; c.beginPath(); c.moveTo(0, -38); c.lineTo(7, -8); c.lineTo(-7, -8); c.fill(); c.restore(); }
    c.fillStyle = '#ee6a50'; c.beginPath(); c.arc(0, 0, 9, 0, TAU); c.fill();
    c.strokeStyle = '#8a5a34'; c.lineWidth = 3;
    [60, 40].forEach(function (r) { c.beginPath(); c.arc(0, 0, r, 0, TAU); c.stroke(); });
    for (i = 0; i < 16; i++) { c.beginPath(); c.moveTo(Math.cos(i / 16 * TAU) * 40, Math.sin(i / 16 * TAU) * 40); c.lineTo(Math.cos(i / 16 * TAU) * 60, Math.sin(i / 16 * TAU) * 60); c.stroke(); }
    c.restore();
  });
  painter('ww_banner', function (c) {
    c.fillStyle = '#c4281c'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#ffd95e'; c.fillRect(8, 0, 6, S); c.fillRect(S - 14, 0, 6, S);
    c.save(); c.translate(64, 30); c.scale(1, 0.36); star(c, 0, 0, 8, 38, 17); c.restore();
    c.save(); c.translate(64, 78); c.scale(1, 0.42); words(c, 'SALT', 0, -26, 34, '#fff6de', 84, 'Georgia, serif'); words(c, 'BEDS', 0, 14, 34, '#fff6de', 84, 'Georgia, serif'); c.restore();
    c.save(); c.translate(64, 108); c.scale(1, 0.4); words(c, '* * *', 0, 0, 30, '#ffd95e', 84); c.restore();
  });
  painter('ww_clock', function (c) {
    c.fillStyle = '#2cc4c0'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#fdfcf8'; c.beginPath(); c.arc(64, 64, 58, 0, TAU); c.fill();
    c.strokeStyle = '#e8b23a'; c.lineWidth = 6; c.beginPath(); c.arc(64, 64, 56, 0, TAU); c.stroke();
    ['XII', 'III', 'VI', 'IX'].forEach(function (t, i) { var a = i * Math.PI / 2 - Math.PI / 2; words(c, t, 64 + Math.cos(a) * 40, 64 + Math.sin(a) * 40, 17, '#1d3a5c', 30, 'Georgia, serif'); });
    c.fillStyle = '#1d3a5c';
    for (var i = 0; i < 12; i++) if (i % 3) { c.save(); c.translate(64, 64); c.rotate(i / 12 * TAU); c.fillRect(-2, -50, 4, 12); c.restore(); }
  });
  painter('ww_keys', function (c) {
    c.fillStyle = '#6a4630'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#4a2e1c'; c.fillRect(4, 4, S - 8, S - 8);
    for (var r = 0; r < 4; r++) for (var k = 0; k < 7; k++) {
      var x = 10 + k * 16, y = 12 + r * 28;
      c.fillStyle = '#7a5236'; c.fillRect(x, y, 13, 22);
      if (h1(r * 7 + k) > 0.25) { c.fillStyle = '#e8b23a'; c.beginPath(); c.arc(x + 6, y + 6, 3, 0, TAU); c.fill(); c.fillRect(x + 5, y + 8, 2, 9); c.fillRect(x + 7, y + 13, 3, 2); }
      if (h1(r * 5 + k + 40) > 0.7) { c.fillStyle = '#fdf6e2'; c.fillRect(x + 2, y + 12, 8, 7); }
    }
  });
  painter('ww_licked', function (c) {
    var g = c.createRadialGradient(64, 66, 4, 64, 66, 60);
    c.clearRect(0, 0, S, S);
    g.addColorStop(0, 'rgba(120,150,175,0.75)'); g.addColorStop(0.7, 'rgba(170,195,214,0.55)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = g; c.beginPath(); c.ellipse(64, 66, 58, 50, 0, 0, TAU); c.fill();
    c.strokeStyle = 'rgba(255,255,255,0.8)'; c.lineWidth = 4;
    for (var i = 0; i < 6; i++) { c.beginPath(); c.moveTo(24 + i * 15, 104 - i * 3); c.quadraticCurveTo(30 + i * 15, 64, 40 + i * 13, 30 + i * 3); c.stroke(); }
  });
  function woven(seed, colours) {
    return function (c) {
      var rnd = seeded(seed);
      c.fillStyle = colours[0]; c.fillRect(0, 0, S, S);
      var y = 0;
      while (y < S) {
        var h = 4 + Math.floor(rnd() * 3) * 4, col = colours[1 + Math.floor(rnd() * (colours.length - 1))], kind = Math.floor(rnd() * 4), x;
        c.fillStyle = col;
        if (kind === 0) c.fillRect(0, y, S, h);
        else if (kind === 1) for (x = 0; x < S; x += 16) { c.beginPath(); c.moveTo(x, y + h); c.lineTo(x + 8, y); c.lineTo(x + 16, y + h); c.fill(); }
        else if (kind === 2) for (x = 4; x < S; x += 16) { c.save(); c.translate(x + 4, y + h / 2); c.rotate(Math.PI / 4); c.fillRect(-h * 0.35, -h * 0.35, h * 0.7, h * 0.7); c.restore(); }
        else for (x = 0; x < S; x += 12) c.fillRect(x, y, 7, h);
        y += h + 2;
      }
    };
  }
  painter('ww_rug', woven(5, ['#8a1a2a', '#ffd95e', '#fdfcf8', '#18b0a6', '#f2a62e', '#e8447a']));
  painter('ww_rug2', woven(14, ['#1d4876', '#fdfcf8', '#f08fa8', '#f2a62e', '#58b4ea', '#ee6a50']));
  painter('ww_rug3', woven(27, ['#2f7a4a', '#ffd95e', '#c4281c', '#fdfcf8', '#8a6ad8', '#f2a62e']));
  painter('ww_barometer', function (c) {
    c.fillStyle = '#7a5236'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#e8b23a'; c.beginPath(); c.arc(64, 64, 60, 0, TAU); c.fill();
    c.fillStyle = '#fdf6e2'; c.beginPath(); c.arc(64, 64, 53, 0, TAU); c.fill();
    [['BLOWY', -2.5], ['BREEZY', -1.95], ['FAIR', -1.2], ['LICK A FINGER', -0.6]].forEach(function (w) {
      c.save(); c.translate(64 + Math.cos(w[1]) * 36, 64 + Math.sin(w[1]) * 36); c.rotate(w[1] + Math.PI / 2); words(c, w[0], 0, 0, 9, '#1d3a5c', 34); c.restore();
    });
    c.strokeStyle = '#1d3a5c'; c.lineWidth = 2;
    for (var i = 0; i < 31; i++) { var a = -Math.PI + i / 30 * Math.PI; c.beginPath(); c.moveTo(64 + Math.cos(a) * 52, 64 + Math.sin(a) * 52); c.lineTo(64 + Math.cos(a) * (i % 5 ? 47 : 43), 64 + Math.sin(a) * (i % 5 ? 47 : 43)); c.stroke(); }
    c.save(); c.translate(64, 64); c.rotate(-0.7); c.fillStyle = '#c4281c'; c.beginPath(); c.moveTo(-3, 12); c.lineTo(0, -44); c.lineTo(3, 12); c.fill(); c.restore();
    c.fillStyle = '#1d3a5c'; c.beginPath(); c.arc(64, 64, 5, 0, TAU); c.fill();
    words(c, 'MOSTLY WIND', 64, 92, 12, '#1d3a5c', 76);
  });
  painter('ww_sun', function (c) {
    c.fillStyle = '#2f6aa8'; c.fillRect(0, 0, S, S);
    for (var i = 0; i < 24; i++) { c.save(); c.translate(64, 64); c.rotate(i / 24 * TAU); c.fillStyle = ['#ffd95e', '#f2a62e', '#ffe9b8'][i % 3]; c.beginPath(); c.moveTo(-6, -26); c.lineTo(0, i % 2 ? -52 : -62); c.lineTo(6, -26); c.fill(); c.restore(); }
    c.fillStyle = '#ffd95e'; c.beginPath(); c.arc(64, 64, 29, 0, TAU); c.fill();
    c.strokeStyle = '#c87a1e'; c.lineWidth = 3; c.beginPath(); c.arc(64, 64, 24, 0, TAU); c.stroke();
    c.beginPath(); c.arc(55, 61, 4, Math.PI, 0); c.arc(75, 61, 4, Math.PI, 0); c.stroke();
    c.beginPath(); c.arc(64, 68, 10, 0.3, Math.PI - 0.3); c.stroke();
  });
  function monogram(t, ink, back) {
    return function (c) {
      c.fillStyle = back; c.fillRect(0, 0, S, S);
      c.strokeStyle = ink; c.lineWidth = 5; c.beginPath(); c.arc(64, 64, 54, 0, TAU); c.stroke();
      words(c, t, 64, 70, 92, ink, 90, 'Georgia, serif');
    };
  }
  painter('ww_s', monogram('S', '#1d3a5c', '#eef6fa'));
  painter('ww_p', monogram('P', '#ffe9b8', '#6a4630'));
  painter('ww_heart', function (c) {
    c.fillStyle = '#c4281c'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#fff3d6'; c.beginPath(); c.moveTo(64, 104); c.bezierCurveTo(0, 62, 26, 16, 64, 42); c.bezierCurveTo(102, 16, 128, 62, 64, 104); c.fill();
    c.fillStyle = '#18b0a6'; [[24, 104], [104, 104], [16, 20], [112, 20]].forEach(function (p) { star(c, p[0], p[1], 6, 13, 6); });
  });
  painter('ww_chart', function (c) {
    // the captain's chart of the flat, with everything on it
    c.fillStyle = '#f6e8c4'; c.fillRect(0, 0, S, S);
    c.strokeStyle = '#b89a62'; c.lineWidth = 1;
    for (var i = 0; i < 9; i++) { c.beginPath(); c.moveTo(i * 16, 0); c.lineTo(i * 16, S); c.moveTo(0, i * 16); c.lineTo(S, i * 16); c.stroke(); }
    words(c, 'NOTHING', 40, 34, 13, '#7a5236', 60, 'Georgia, serif'); words(c, 'MORE OF IT', 86, 66, 11, '#7a5236', 70, 'Georgia, serif'); words(c, 'US', 42, 92, 11, '#c4281c', 30, 'Georgia, serif');
    c.strokeStyle = '#c4281c'; c.lineWidth = 3; c.beginPath(); c.moveTo(24, 100); c.lineTo(34, 110); c.moveTo(34, 100); c.lineTo(24, 110); c.stroke();
    c.fillStyle = '#1d3a5c'; star(c, 104, 102, 4, 18, 5); star(c, 104, 102, 4, 11, 4, 0.78);
    words(c, 'HERE BE HORIZON', 64, 12, 10, '#1d3a5c', 116, 'Georgia, serif');
  });

  // ---- the Flag Garden: devices on a clear field, so that the cloth's own
  // colour shows behind
  function device(fn) { return function (c) { c.clearRect(0, 0, S, S); fn(c); c.fillStyle = 'rgba(0,0,0,0.10)'; c.fillRect(0, 0, 5, S); }; }
  painter('ww_flag0', device(function (c) { c.fillStyle = '#fdfcf8'; c.fillRect(0, 44, S, 40); c.fillStyle = '#ffd95e'; star(c, 64, 64, 5, 17, 7); }));
  painter('ww_flag1', device(function (c) { c.fillStyle = '#ffd95e'; c.beginPath(); c.arc(64, 64, 34, 0, TAU); c.fill(); c.fillStyle = '#14202e'; c.fillRect(48, 52, 7, 14); c.fillRect(73, 52, 7, 14); c.fillRect(46, 78, 36, 6); }));
  painter('ww_flag2', device(function (c) { c.fillStyle = '#fdfcf8'; c.save(); c.translate(64, 64); c.rotate(-0.78); c.fillRect(-90, -11, 180, 22); c.restore(); c.fillStyle = '#ffd95e'; star(c, 26, 28, 8, 15, 7); star(c, 100, 100, 8, 15, 7); }));
  painter('ww_flag3', device(function (c) {      // the Duchy of Socks
    c.fillStyle = '#fdfcf8'; c.fillRect(54, 18, 26, 62); c.fillRect(54, 62, 52, 26); c.beginPath(); c.arc(104, 75, 13, 0, TAU); c.fill();
    c.fillStyle = '#c4281c'; c.fillRect(54, 28, 26, 8); c.fillRect(54, 44, 26, 8);
  }));
  painter('ww_flag4', device(function (c) { for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) if ((i + j) % 2) { c.fillStyle = '#fdfcf8'; c.fillRect(i * 32, j * 32, 32, 32); } }));
  painter('ww_flag5', device(function (c) {      // Greater Gravy
    c.fillStyle = '#fdfcf8'; c.fillRect(0, 0, S, 26); c.fillRect(0, S - 26, S, 26);
    c.fillStyle = '#6a4630'; c.beginPath(); c.ellipse(62, 70, 34, 15, 0, 0, Math.PI); c.fill(); c.fillRect(28, 62, 68, 8); c.beginPath(); c.moveTo(92, 62); c.lineTo(112, 54); c.lineTo(96, 74); c.fill();
  }));
  painter('ww_flag6', device(function (c) { c.fillStyle = '#fdfcf8'; c.beginPath(); c.moveTo(0, 0); c.lineTo(58, 64); c.lineTo(0, S); c.fill(); c.fillStyle = '#ffd95e'; for (var i = 0; i < 3; i++) star(c, 86, 28 + i * 36, 5, 12, 5); }));
  painter('ww_flag7', device(function (c) {      // the United Puddles
    c.fillStyle = '#9ad8f2'; c.beginPath(); c.ellipse(64, 84, 44, 15, 0, 0, TAU); c.fill();
    c.strokeStyle = '#fdfcf8'; c.lineWidth = 4; c.beginPath(); c.ellipse(64, 84, 26, 8, 0, 0, TAU); c.stroke();
    c.fillStyle = '#fdfcf8'; [[40, 34], [66, 22], [90, 38]].forEach(function (p) { c.beginPath(); c.moveTo(p[0], p[1] - 13); c.quadraticCurveTo(p[0] + 11, p[1] + 6, p[0], p[1] + 9); c.quadraticCurveTo(p[0] - 11, p[1] + 6, p[0], p[1] - 13); c.fill(); });
  }));
  painter('ww_scales', function (c) {           // the dinosaur's hide
    c.clearRect(0, 0, S, S);
    for (var j = 0; j < 9; j++) for (var i = 0; i < 9; i++) { c.fillStyle = (i * 3 + j * 5) % 4 ? 'rgba(20,70,20,0.16)' : 'rgba(255,255,160,0.22)'; c.beginPath(); c.arc(i * 16 + (j % 2) * 8, j * 16, 6, 0, TAU); c.fill(); }
  });
  painter('ww_vicuna', function (c) {
    var rnd = seeded(61);
    c.clearRect(0, 0, S, S);
    c.fillStyle = 'rgba(255,248,230,0.85)'; c.fillRect(0, 88, S, 40);
    for (var i = 0; i < 260; i++) { c.fillStyle = rnd() < 0.5 ? 'rgba(120,70,30,0.16)' : 'rgba(255,240,210,0.22)'; c.fillRect(rnd() * S, rnd() * S, 2, 5); }
  });
  painter('ww_feather', function (c) {
    c.clearRect(0, 0, S, S);
    for (var j = 0; j < 8; j++) for (var i = 0; i < 8; i++) { c.strokeStyle = 'rgba(190,40,90,0.24)'; c.lineWidth = 2; c.beginPath(); c.arc(i * 16 + (j % 2) * 8, j * 16, 8, 0.2, Math.PI - 0.2); c.stroke(); }
  });
  painter('ww_crest_ship', crest('#d8362a', '#8a1a12', function (c, dark) {
    // the Windwagon's own: a salt cellar under a crown, and what came out of it
    c.fillStyle = '#2f6aa8'; c.beginPath(); c.arc(64, 62, 27, 0, TAU); c.fill();
    c.fillStyle = '#fdfcf8'; c.beginPath(); c.moveTo(52, 78); c.lineTo(55, 52); c.lineTo(73, 52); c.lineTo(76, 78); c.fill();
    c.fillStyle = '#c8d4dc'; c.fillRect(54, 45, 20, 8);
    c.fillStyle = dark; for (var i = 0; i < 3; i++) { c.beginPath(); c.arc(59 + i * 5, 49, 1.3, 0, TAU); c.fill(); }
    c.fillStyle = '#f2c03a'; c.beginPath(); c.moveTo(50, 43); c.lineTo(48, 32); c.lineTo(56, 38); c.lineTo(64, 29); c.lineTo(72, 38); c.lineTo(80, 32); c.lineTo(78, 43); c.fill();
    c.fillStyle = '#ffffff'; [[44, 60], [48, 70], [84, 60], [80, 70], [42, 72], [86, 72]].forEach(function (p) { c.fillRect(p[0] - 1.5, p[1] - 1.5, 3, 3); });
  }));

  // ========================================================== the mirror
  /* Once a frame, before the world is drawn, the renderer draws it upside
     down -- the same batches through a camera reflected in the water,
     clipped at the waterline -- and a copy is kept; then the sky, the right
     way up, over what is above the horizon, and the water over what is
     below it: the picture, its ripples, the salt bed's honeycomb showing
     through where you look straight down, the sun's glitter, the rings
     round everybody's feet.  The world itself goes on top.  Each half of
     the screen is painted once, so it costs one more pass over the map's
     batches and little else; on a machine that cannot keep up (or with
     effects switched off in the settings) the water keeps the sky and lets
     go of the rest.

     All of it hangs on the renderer's own sky pass for as long as the map's
     rig keeps asking for it, and takes itself off again after -- the light
     too, which is brighter here than anywhere: the salt throws it all back. */
  var NOISE = [
    'float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }',
    'float noise(vec2 p) {',
    '  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);',
    '  return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);',
    '}',
    'float fbm(vec2 p) { float v = 0.0, a = 0.5; for (int i = 0; i < 4; i++) { v += a * noise(p); p = p * 2.03 + 1.7; a *= 0.5; } return v; }'].join('\n');
  var SEE = [
    'precision highp float;', 'attribute vec2 aQuad;', 'uniform mat4 uInvViewProj;', 'varying vec3 vRay;',
    'void main() {',
    '  vec4 near = uInvViewProj * vec4(aQuad, -1.0, 1.0);',
    '  vec4 far = uInvViewProj * vec4(aQuad, 1.0, 1.0);',
    '  vRay = (far.xyz / far.w) - (near.xyz / near.w);',
    '  gl_Position = vec4(aQuad, 0.999999, 1.0);',
    '}'].join('\n');
  // nine in the morning: blush along the rim, turquoise, then deep blue; a
  // low sun with the ring round it that ice (or salt) in the air makes, and
  // its two false suns; fair-weather cloud in rows down to the horizon
  var SKYF = [
    'precision highp float;', 'varying vec3 vRay;', 'uniform vec3 uTop;', 'uniform vec3 uSunDir;', 'uniform vec3 uTint;',
    'uniform vec2 uDrift;', NOISE,
    'void main() {',
    '  vec3 d = normalize(vRay);',
    '  float h = clamp(d.y, 0.0, 1.0);',
    '  vec3 sun = normalize(uSunDir);',
    '  float toward = dot(normalize(d.xz + 1e-5), normalize(sun.xz)) * 0.5 + 0.5;',
    '  vec3 rim = mix(vec3(0.98, 0.84, 0.86), vec3(1.0, 0.95, 0.86), toward);',
    '  vec3 c = mix(rim, vec3(0.76, 0.91, 0.97), smoothstep(0.0, 0.10, h));',
    '  c = mix(c, vec3(0.38, 0.70, 0.96), smoothstep(0.04, 0.34, h));',
    '  c = mix(c, uTop, smoothstep(0.24, 0.92, h));',
    '  float s = max(dot(d, sun), 0.0), a = acos(min(1.0, s));',
    '  c += uTint * (pow(s, 7.0) * 0.16 + pow(s, 48.0) * 0.30);',
    // the ring at twenty-two degrees, red inside, and the false suns on it
    '  float ring = a - 0.384;',
    '  vec3 halo = vec3(exp(-pow((ring + 0.010) / 0.012, 2.0)), exp(-pow(ring / 0.013, 2.0)), exp(-pow((ring - 0.010) / 0.016, 2.0)));',
    '  c += halo * 0.055;',
    '  float level = exp(-pow((d.y - sun.y) / 0.035, 2.0));',
    '  c += (halo * 0.50 + 0.10 * exp(-pow((a - 0.44) / 0.06, 2.0))) * level;',
    // the clouds
    '  if (d.y > 0.004) {',
    '    vec2 uv = d.xz / (d.y + 0.075);',
    '    float thin = fbm(vec2(uv.x * 0.32 + uv.y * 0.10, uv.y * 1.05) + uDrift * 0.5 + 9.0);',
    '    c = mix(c, vec3(1.0, 0.99, 0.98), smoothstep(0.50, 0.92, thin) * 0.42 * smoothstep(0.05, 0.35, d.y));',
    '    vec2 q = uv * 0.62 + uDrift;',
    '    float m = fbm(q) + 0.16 * noise(q * 0.31 + 4.0) - 0.05;',
    '    float body = smoothstep(0.515, 0.66, m);',
    '    float lit = clamp(0.62 + (m - fbm(q + sun.xz * 0.16)) * 2.6, 0.0, 1.0);',
    '    vec3 puff = mix(vec3(0.66, 0.75, 0.88), vec3(1.0, 0.985, 0.96), lit);',
    '    puff += uTint * pow(s, 6.0) * 0.18;',
    '    c = mix(c, puff, body * smoothstep(0.004, 0.09, d.y) * 0.94);',
    '  }',
    '  c = mix(c, vec3(1.0, 0.995, 0.96), smoothstep(0.99905, 0.99945, s));',
    '  gl_FragColor = vec4(c, 1.0);',
    '}'].join('\n');
  var WATER = [
    'precision highp float;', 'varying vec3 vRay;',
    'uniform vec3 uEye;', 'uniform float uPlane;', 'uniform float uTime;', 'uniform sampler2D uRefl;',
    'uniform vec2 uSize;', 'uniform vec3 uSunDir;', 'uniform vec3 uTint;', 'uniform vec3 uHaze;',
    'uniform vec2 uDrift;', 'uniform vec2 uWind;', 'uniform float uGust;', 'uniform vec2 uOrigin;', 'uniform vec4 uStep[16];',
    'uniform vec4 uBrine[6];', 'uniform vec3 uBrineC[6];', NOISE,
    // how far inside its own hexagon a point is (0 at the ridge), side 1
    'float ridge(vec2 p) {',
    '  vec2 r = vec2(3.0, 1.7320508), h = r * 0.5;',
    '  vec2 a = mod(p, r) - h, b = mod(p - h, r) - h;',
    '  vec2 g = abs(dot(a, a) < dot(b, b) ? a : b);',
    '  return 0.8660254 - max(g.y, g.y * 0.5 + g.x * 0.8660254);',
    '}',
    'void main() {',
    '  vec3 dir = normalize(vRay);',
    '  if (dir.y > -0.0004) discard;',
    '  float d = (uPlane - uEye.y) / dir.y;',
    '  vec2 P = uEye.xz + dir.xz * d;',
    '  vec2 L = P - uOrigin;',
    '  float down = -dir.y;',
    '  float near = 1.0 / (1.0 + d * 0.012);',
    // the breeze on the water: two sheets of ripples running down the wind,
    // and the dark paws a gust sets down as it goes over
    '  vec2 side = vec2(-uWind.y, uWind.x);',
    '  vec2 W = vec2(dot(L, uWind), dot(L, side) );',
    '  vec2 run = L - uDrift;',
    '  float n1 = noise(run * 0.42) - 0.5, n2 = noise(run * 1.15 - uDrift * 0.7 + vec2(3.7, 1.9)) - 0.5;',
    '  float swell = noise(run * 0.045);',
    '  float paw = smoothstep(0.52, 0.80, noise(vec2(W.x * 0.016 - uTime * 0.42, W.y * 0.045) + 5.0)) * (0.55 + 0.45 * noise(L * 0.21)) * uGust * smoothstep(520.0, 120.0, d);',
    '  vec2 slope = vec2(n1 + n2 * 0.6, n2 - n1 * 0.5) * (0.30 + swell * 0.8 + paw * 3.2);',
    '  float ring = 0.0;',
    '  for (int i = 0; i < 16; i++) {',
    '    vec4 s = uStep[i];',
    '    if (s.w <= 0.0) continue;',
    '    float q = distance(P, s.xy);',
    '    float k = s.w * exp(-q * 0.36) * step(0.6, q);',
    '    ring += sin(q * 3.1 - uTime * 9.0) * k;',
    '    slope += normalize(P - s.xy + 0.001) * cos(q * 3.1 - uTime * 9.0) * k * 1.6;',
    '  }',
    '  vec2 off = vec2(slope.x * 0.55, slope.y) * 0.011 * near;',
    '  vec2 uv = clamp(gl_FragCoord.xy / uSize + off, vec2(0.001), vec2(0.999));',
    '  vec3 refl = texture2D(uRefl, uv).rgb;',
    // the salt bed, seen straight down through the water
    '  float e = ridge(L / 12.0) * 12.0;',
    '  float px = d * 0.0016 / max(down, 0.04);',
    '  float line = 1.0 - smoothstep(0.30, 0.62 + px, e);',
    '  float shade = 1.0 - smoothstep(0.62, 1.7 + px, e);',
    '  float mott = noise(L * 0.16) * 0.6 + noise(L * 0.7) * 0.4;',
    '  vec3 bed = mix(vec3(0.74, 0.88, 0.94), vec3(0.93, 0.96, 0.96), mott);',
    '  bed = mix(bed, vec3(0.99, 0.88, 0.87), 0.40 * noise(L * 0.02 + 7.0));',
    '  vec3 stain = vec3(1.0);',
    '  for (int i = 0; i < 6; i++) {',
    '    if (uBrine[i].z <= 0.0) continue;',
    '    float q = distance(L, uBrine[i].xy) + (noise(L * 0.05) - 0.5) * 26.0;',
    '    float k = smoothstep(uBrine[i].z, uBrine[i].z * 0.45, q);',
    '    bed = mix(bed, uBrineC[i] * (0.86 + 0.22 * mott), k * 0.9);',
    '    stain = mix(stain, uBrineC[i] * 0.45 + 0.55, k * 0.75);',
    '  }',
    '  bed = mix(bed, bed * 0.86, shade * (1.0 - line) * 0.8);',
    '  bed = mix(bed, vec3(1.0, 0.995, 0.98), line * 0.9);',
    '  bed += ring * 0.05;',
    // the flatter you look, the better the mirror
    '  float R = mix(0.40, 0.985, pow(1.0 - clamp(down, 0.0, 1.0), 1.7));',
    '  R = mix(R, R * 0.70, line * near);',
    '  vec3 col = mix(bed, refl * stain * vec3(0.965, 0.985, 1.0), clamp(R, 0.0, 1.0));',
    '  col *= 1.0 - paw * 0.11;',
    // the sun, broken up on the ripples
    '  vec3 up = normalize(vec3(dir.x + slope.x * 0.10, -dir.y, dir.z + slope.y * 0.10));',
    '  float sun = pow(max(dot(up, normalize(uSunDir)), 0.0), 160.0);',
    '  col += uTint * sun * 0.30;',
    '  vec2 gc = floor(L * 0.9);',
    '  float tw = hash(gc + floor(uTime * 2.0 + hash(gc) * 7.0));',
    '  float wide = pow(max(dot(vec3(dir.x, -dir.y, dir.z), normalize(uSunDir)), 0.0), 9.0);',
    '  vec2 gp = fract(L * 0.9) - 0.5;',
    '  float glint = step(0.93, tw) * (1.0 - smoothstep(0.02, 0.11 + px * 0.6, max(abs(gp.x), abs(gp.y)))) * wide;',
    '  col += uTint * glint * 0.8 * smoothstep(400.0, 60.0, d);',
    '  col = mix(col, uHaze, 0.16 * smoothstep(700.0, 5000.0, d));',
    '  gl_FragColor = vec4(col, 1.0);',
    '}'].join('\n');
  var SHEET_V = 'attribute vec3 aAt; uniform mat4 uViewProj; void main() { gl_Position = uViewProj * vec4(aAt, 1.0); }';
  var SHEET_F = 'precision mediump float; void main() { gl_FragColor = vec4(1.0); }';

  /* The light on the flat: warm from the low sun, blue from above, and
     nearly as much again from underfoot. */
  var LIGHT = { sun: [1.12, 1.01, 0.86], sky: [0.41, 0.48, 0.60], ground: [0.43, 0.43, 0.46], far: 2400 };

  var Mirror = {
    steps: [],            // whose feet are making rings: [x, z, strength]
    drift: [0, 0], wind: [1, 0], gust: 0, time: 0,
    plane: 0, origin: [0, 0], sheets: null, brine: [], armed: false,
    ghosts: [],           // functions that draw this frame, in the water only
    hidden: [],           // stretches of the dynamic batches the water leaves out
    me: null,             // the first person's own body, for the water
    level: 2, slow: 0, last: 0
  };

  /* What ``fn`` pushes is in the world and not in the water. */
  Mirror.dry = function (r, fn) {
    var before = [];
    ['dynamic', 'dynamicGlass'].forEach(function (set) {
      Object.keys(r[set]).forEach(function (kind) { before.push([r[set][kind], r[set][kind].count]); });
    });
    fn();
    before.forEach(function (row) { if (row[0].count > row[1]) Mirror.hidden.push([row[0], row[1], row[0].count]); });
  };
  /* What ``fn(pen, t)`` draws is in the water and not in the world. */
  Mirror.ghost = function (fn) { Mirror.ghosts.push(fn); };

  function multiply(a, b) { return global.GLX.mat.multiply(new Float32Array(16), a, b); }

  /* The camera reflected in the water, its near plane laid along the
     surface so that nothing below it (a gallery) is ever drawn standing on
     its head above it. */
  function reflected(r, h) {
    var S = new Float32Array([1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 0, 2 * h, 0, 1]);
    var view = multiply(r.view, S);
    // the waterline as the reflected eye sees it
    var up = [view[4], view[5], view[6]];
    var at = [view[4] * h + view[12], view[5] * h + view[13], view[6] * h + view[14]];
    var c = [up[0], up[1], up[2], -(up[0] * at[0] + up[1] * at[1] + up[2] * at[2])];
    var P = new Float32Array(r.proj);
    var q = [((c[0] > 0 ? 1 : c[0] < 0 ? -1 : 0) + P[8]) / P[0], ((c[1] > 0 ? 1 : c[1] < 0 ? -1 : 0) + P[9]) / P[5], -1, (1 + P[10]) / P[14]];
    var dot = c[0] * q[0] + c[1] * q[1] + c[2] * q[2] + c[3] * q[3];
    if (Math.abs(dot) > 1e-6) {
      var s = 2 / dot;
      P[2] = c[0] * s; P[6] = c[1] * s; P[10] = c[2] * s + 1; P[14] = c[3] * s;
    }
    return { viewProj: multiply(P, view), sky: multiply(r.proj, view) };
  }

  function sheetMesh(gl, sheets, h) {
    var v = [];
    sheets.forEach(function (s) {
      v.push(s[0], h, s[2], s[1], h, s[3], s[1], h, s[2], s[0], h, s[2], s[0], h, s[3], s[1], h, s[3]);
    });
    var buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STATIC_DRAW);
    return { buf: buf, n: v.length / 3 };
  }

  function quad(r, p) {
    var gl = r.gl;
    gl.bindBuffer(gl.ARRAY_BUFFER, r.quadBuffer);
    gl.enableVertexAttribArray(p.attribs.aQuad);
    gl.vertexAttribDivisor(p.attribs.aQuad, 0);
    gl.vertexAttribPointer(p.attribs.aQuad, 2, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }

  function skyOver(r, st, inv) {
    var gl = r.gl, p = st.skyp, u = p.uniforms, hex = global.GLX.mat.hexToRgb;
    gl.useProgram(p);
    gl.disable(gl.DEPTH_TEST); gl.depthMask(false); gl.disable(gl.BLEND);
    gl.uniformMatrix4fv(u.uInvViewProj, false, inv);
    gl.uniform3fv(u.uTop, hex(r.sky.top));
    gl.uniform3fv(u.uSunDir, r.sky.sun);
    gl.uniform3fv(u.uTint, hex(r.sky.tint));
    gl.uniform2f(u.uDrift, 40 + r.time * 0.0052, 11 + r.time * 0.0021);
    quad(r, p);
    gl.enable(gl.DEPTH_TEST); gl.depthMask(true);
  }

  /* The row of the screen the horizon is on (the camera never rolls). */
  function horizon(r) {
    var f = r.forward || [0, 0, 1], l = Math.hypot(f[0], f[2]), H = r.height, m = r.viewProj;
    if (l < 1e-3) return f[1] < 0 ? H : 0;
    var x = r.eye[0] + f[0] / l * 1e4, y = r.eye[1], z = r.eye[2] + f[2] / l * 1e4;
    var cy = m[1] * x + m[5] * y + m[9] * z + m[13], cw = m[3] * x + m[7] * y + m[11] * z + m[15];
    if (cw <= 1e-3) return f[1] < 0 ? H : 0;
    return clamp(Math.round((cy / cw * 0.5 + 0.5) * H), 0, H);
  }

  /* Leave stretches of a batch out of a pass: their scales go to nothing
     and come back after. */
  var STRIDE = 28, SCALES = [0, 1, 2, 4, 5, 6, 8, 9, 10];
  function vanish(list) {
    return list.map(function (row) {
      var batch = row[0], n = (row[2] - row[1]) * 9, kept = new Float32Array(n), k = 0;
      for (var i = row[1]; i < row[2]; i++) {
        for (var s = 0; s < 9; s++) { var at = i * STRIDE + SCALES[s]; kept[k++] = batch.data[at]; batch.data[at] = 0; }
      }
      batch.dirty = true;
      return [batch, row[1], row[2], kept];
    });
  }
  function reappear(kept) {
    kept.forEach(function (row) {
      var k = 0;
      for (var i = row[1]; i < row[2]; i++) for (var s = 0; s < 9; s++) row[0].data[i * STRIDE + SCALES[s]] = row[3][k++];
      row[0].dirty = true;
    });
  }
  /* The gun and the hands held up to the first person's eye. */
  function viewModel(r) {
    var out = [], e = r.eye;
    ['dynamic', 'dynamicGlass'].forEach(function (set) {
      Object.keys(r[set]).forEach(function (kind) {
        var b = r[set][kind], from = -1;
        for (var i = 0; i <= b.count; i++) {
          var o = i * STRIDE, near = i < b.count && Math.abs(b.data[o + 12] - e[0]) < 3.2 && Math.abs(b.data[o + 13] - e[1]) < 3.2 &&
            Math.abs(b.data[o + 14] - e[2]) < 3.2;
          if (near && from < 0) from = i;
          if (!near && from >= 0) { out.push([b, from, i]); from = -1; }
        }
      });
    });
    return out;
  }

  function reflectedWorld(r, m, h, eye) {
    var kept = null, counts = [], gl = r.gl;
    try {
      var list = Mirror.hidden.slice();
      if (Mirror.me) list = list.concat(viewModel(r));
      if (list.length) kept = vanish(list);
      if (Mirror.me || Mirror.ghosts.length) {
        ['dynamic', 'dynamicGlass'].forEach(function (set) {
          Object.keys(r[set]).forEach(function (kind) { counts.push([r[set][kind], r[set][kind].count]); });
        });
        if (Mirror.me) Mirror.me(r);
        if (Mirror.ghosts.length && global.Rigs) {
          var pen = new global.Rigs.Pen(r);
          pen.eye = eye; pen.near = true;
          Mirror.ghosts.forEach(function (fn) { fn(pen, Mirror.time); });
        }
      }
    } catch (err) {
      if (global.console) console.error('in the mirror:', err);
      Mirror.me = null; Mirror.ghosts = [];
    }
    var viewProj = r.viewProj;
    r.viewProj = m.viewProj;
    r.eye = [eye[0], 2 * h - eye[1], eye[2]];
    gl.frontFace(gl.CW);
    r.drawScene();
    gl.frontFace(gl.CCW);
    r.viewProj = viewProj; r.eye = eye;
    counts.forEach(function (row) { if (row[0].count !== row[1]) { row[0].count = row[1]; row[0].dirty = true; } });
    if (kept) reappear(kept);
  }

  function pass(r, st, sky) {
    var gl = r.gl, h = Mirror.plane, G = global.GLX, i, s;
    if (!st.water) {
      st.skyp = G.compile(gl, SEE, SKYF, 'windwagon sky');
      st.water = G.compile(gl, SEE, WATER, 'windwagon water');
      st.sheet = G.compile(gl, SHEET_V, SHEET_F, 'windwagon sheet');
      if (!st.water || !st.sheet || !st.skyp) { st.dead = true; sky.call(r); return; }
      st.steps = new Float32Array(64); st.brine = new Float32Array(24); st.brineC = new Float32Array(18);
    }
    var eye = r.eye, viewProj = r.viewProj, inv = r.invViewProj, W = r.width, H = r.height;
    if (!(eye[1] > h + 0.05)) { skyOver(r, st, inv); return; }        // down in the galleries
    var row = horizon(r), low = Math.min(H, row + Math.ceil(H * 0.03)), high = Math.max(0, row - 2);
    var m = reflected(r, h);
    gl.enable(gl.SCISSOR_TEST);
    if (row > 0) {
      gl.scissor(0, 0, W, low);
      skyOver(r, st, G.mat.invert(new Float32Array(16), m.sky));
      if (Mirror.level > 1) reflectedWorld(r, m, h, eye);
      // take the picture
      gl.activeTexture(gl.TEXTURE1);
      if (!st.tex || st.w !== W || st.h !== H) {
        if (!st.tex) st.tex = gl.createTexture();
        gl.bindTexture(gl.TEXTURE_2D, st.tex);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        gl.copyTexImage2D(gl.TEXTURE_2D, 0, gl.RGB, 0, 0, W, H, 0);
        st.w = W; st.h = H;
      } else {
        gl.bindTexture(gl.TEXTURE_2D, st.tex);
        gl.copyTexSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 0, 0, W, low);
      }
    }
    // the sky over the horizon, the water under it
    gl.scissor(0, high, W, H - high);
    skyOver(r, st, inv);
    if (row > 0) {
      gl.scissor(0, 0, W, Math.min(H, row + 2));
      var p = st.water, u = p.uniforms;
      gl.useProgram(p);
      gl.disable(gl.DEPTH_TEST); gl.depthMask(false); gl.disable(gl.BLEND);
      gl.uniformMatrix4fv(u.uInvViewProj, false, inv);
      gl.uniform3fv(u.uEye, eye);
      gl.uniform1f(u.uPlane, h);
      gl.uniform1f(u.uTime, r.time % 1000);
      gl.uniform1i(u.uRefl, 1);
      gl.uniform2f(u.uSize, W, H);
      gl.uniform3fv(u.uSunDir, r.sky.sun);
      gl.uniform3fv(u.uTint, G.mat.hexToRgb(r.sky.tint));
      gl.uniform3fv(u.uHaze, r.fogColor);
      gl.uniform2f(u.uDrift, Mirror.drift[0], Mirror.drift[1]);
      gl.uniform2f(u.uWind, Mirror.wind[0], Mirror.wind[1]);
      gl.uniform1f(u.uGust, Mirror.gust);
      gl.uniform2f(u.uOrigin, Mirror.origin[0], Mirror.origin[1]);
      for (i = 0; i < 16; i++) {
        s = Mirror.steps[i];
        st.steps[i * 4] = s ? s[0] : 0; st.steps[i * 4 + 1] = s ? s[1] : 0;
        st.steps[i * 4 + 2] = 0; st.steps[i * 4 + 3] = s ? s[2] : 0;
      }
      gl.uniform4fv(u.uStep, st.steps);
      for (i = 0; i < 6; i++) {
        s = Mirror.brine[i];
        st.brine[i * 4] = s ? s[0] : 0; st.brine[i * 4 + 1] = s ? s[1] : 0; st.brine[i * 4 + 2] = s ? s[2] : 0;
        var c = s ? rgb3(s[3]) : [1, 1, 1];
        st.brineC[i * 3] = c[0]; st.brineC[i * 3 + 1] = c[1]; st.brineC[i * 3 + 2] = c[2];
      }
      gl.uniform4fv(u.uBrine, st.brine);
      gl.uniform3fv(u.uBrineC, st.brineC);
      quad(r, p);
    }
    gl.disable(gl.SCISSOR_TEST);
    gl.activeTexture(gl.TEXTURE0);
    // and the depth of the water alone, so whatever is sunk in it stays sunk
    gl.enable(gl.DEPTH_TEST); gl.depthMask(true);
    gl.clear(gl.DEPTH_BUFFER_BIT);
    if (Mirror.sheets && Mirror.sheets.length) {
      if (!st.mesh || st.sheets !== Mirror.sheets) { st.mesh = sheetMesh(gl, Mirror.sheets, h - 0.02); st.sheets = Mirror.sheets; }
      gl.useProgram(st.sheet);
      gl.colorMask(false, false, false, false);
      gl.disable(gl.CULL_FACE);
      gl.bindBuffer(gl.ARRAY_BUFFER, st.mesh.buf);
      gl.enableVertexAttribArray(st.sheet.attribs.aAt);
      gl.vertexAttribDivisor(st.sheet.attribs.aAt, 0);
      gl.vertexAttribPointer(st.sheet.attribs.aAt, 3, gl.FLOAT, false, 0, 0);
      gl.uniformMatrix4fv(st.sheet.uniforms.uViewProj, false, viewProj);
      gl.drawArrays(gl.TRIANGLES, 0, st.mesh.n);
      gl.colorMask(true, true, true, true);
    }
  }

  /* The map's solid cells are boxes nobody is meant to see (the plates are
     what is seen): out of the picture altogether, once, so that they cost
     nothing. */
  function sweep(r, st) {
    var b = r.transparent && r.transparent.box;
    if (!b || st.swept === b.count) return;
    var to = 0;
    for (var i = 0; i < b.count; i++) {
      if (b.data[i * STRIDE + 19] <= 0.001 && b.data[i * STRIDE + 26] === 0) continue;
      if (to !== i) b.data.copyWithin(to * STRIDE, i * STRIDE, (i + 1) * STRIDE);
      to++;
    }
    b.count = to; b.dirty = true; st.swept = to;
  }

  /* Is this machine keeping up?  Under about twenty frames a second for a
     few seconds together and the water lets go of everything but the sky. */
  function pace() {
    var now = global.performance ? performance.now() : 0, dt = now - Mirror.last;
    Mirror.last = now;
    if (dt > 0 && dt < 400) Mirror.slow = clamp(Mirror.slow + (dt > 48 ? dt : -dt * 0.5), 0, 6000);
    var off = global.Settings && global.Settings.particles === false;
    if (off || Mirror.slow >= 6000) Mirror.level = 1;
    else if (Mirror.slow <= 0) Mirror.level = 2;
  }

  function hang(r) {
    if (!r || !r.gl || !r.drawSky || !r.drawScene || !r.quadBuffer || r.transparentBackground) return;
    Mirror.armed = true;
    var st = r.wwMirror;
    if (!st) {
      st = r.wwMirror = { was: { sun: r.sunColor, far: r.far } };
      var sky = r.drawSky;
      r.drawSky = function () {
        if (!Mirror.armed) {                       // the map has gone: so do we
          delete r.drawSky; delete r.wwMirror;
          r.sunColor = st.was.sun;
          if (r.far === LIGHT.far) r.far = st.was.far;
          return r.drawSky();
        }
        Mirror.armed = false;
        if (st.dead) { sky.call(this); return; }
        try { pass(this, st, sky); } catch (err) {
          st.dead = true;
          this.gl.disable(this.gl.SCISSOR_TEST);
          if (global.console) console.error('the mirror:', err);
          sky.call(this);
        }
        Mirror.me = null;
      };
    }
    if (r.far !== LIGHT.far) { st.was.far = r.far; r.far = LIGHT.far; }
    r.sunColor = LIGHT.sun; r.skyAmbient = LIGHT.sky; r.groundAmbient = LIGHT.ground;
    sweep(r, st);
    pace();
  }
  // (for whoever paints this map's picture somewhere else: hand it a
  // renderer every frame before it renders)
  global.SaltMirror = { state: Mirror, hang: hang };

  // ============================================================= sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    // the harps: a chord run up as the wind comes round, each string left
    // ringing over the next
    GA.register('rr_ww_harp', function (vol) {
      [392, 494, 587, 740, 880, 988, 1175].forEach(function (f, i) {
        this.later(i * 130, function () {
          this.tone({ type: 'sine', freq: f, freqEnd: f * 1.004, dur: 2.2, gain: 0.045 * vol });
          this.tone({ type: 'triangle', freq: f * 2.001, dur: 0.9, gain: 0.012 * vol });
        });
      }, this);
    });
    GA.register('rr_ww_hum', function (vol) {
      this.tone({ type: 'sine', freq: 196, freqEnd: 198, dur: 2.8, gain: 0.030 * vol });
      this.tone({ type: 'sine', freq: 294, freqEnd: 293, dur: 2.8, gain: 0.022 * vol });
      this.tone({ type: 'sine', freq: 587, freqEnd: 590, dur: 2.0, gain: 0.010 * vol });
    });
    // the wind itself, swinging round
    GA.register('rr_ww_gust', function (vol) {
      this.noise({ filter: 'bandpass', freq: 320, freqEnd: 900, dur: 1.3, gain: 0.13 * vol });
      this.later(500, function () { this.noise({ filter: 'bandpass', freq: 900, freqEnd: 260, dur: 1.6, gain: 0.11 * vol }); });
    });
    // canvas dropping from its yard and filling with a clap
    GA.register('rr_ww_set', function (vol) {
      this.noise({ filter: 'highpass', freq: 1200, freqEnd: 2600, dur: 0.35, gain: 0.08 * vol });
      this.later(320, function () {
        this.noise({ filter: 'lowpass', freq: 700, freqEnd: 120, dur: 0.24, gain: 0.32 * vol });
        this.tone({ type: 'sine', freq: 110, freqEnd: 60, dur: 0.2, gain: 0.16 * vol });
      });
    });
    GA.register('rr_ww_furl', function (vol) {
      for (var i = 0; i < 4; i++) {
        this.later(i * 90, function () { this.noise({ filter: 'bandpass', freq: 1700, freqEnd: 700, dur: 0.09, gain: 0.11 * vol }); });
      }
      this.later(400, function () { this.tone({ type: 'triangle', freq: 220, freqEnd: 160, dur: 0.12, gain: 0.08 * vol }); });
    });
    // the Great Whistle: pipes of salt, let go one after another
    GA.register('rr_ww_whistle', function (vol) {
      [262, 330, 392, 523, 659].forEach(function (f, i) {
        this.later(i * 90, function () {
          this.tone({ type: 'triangle', freq: f * 0.98, freqEnd: f, dur: 1.5 - i * 0.1, gain: 0.06 * vol });
          this.noise({ filter: 'bandpass', freq: f * 2, dur: 0.5, gain: 0.03 * vol });
        });
      }, this);
    });
    GA.register('rr_ww_bell', function (vol) {
      [0, 620].forEach(function (ms, i) {
        this.later(ms, function () {
          this.tone({ type: 'sine', freq: 523 - i * 60, freqEnd: 520 - i * 60, dur: 1.8, gain: 0.08 * vol });
          this.tone({ type: 'sine', freq: 1310 - i * 150, dur: 0.8, gain: 0.03 * vol });
          this.tone({ type: 'triangle', freq: 1960 - i * 220, dur: 0.3, gain: 0.015 * vol });
        });
      }, this);
    });
    // glass drops on a chandelier; a quiet cough; a wet tongue on a wall
    GA.register('rr_ww_tinkle', function (vol) {
      [2093, 2637, 3136, 2349, 2794].forEach(function (f, i) {
        this.later(i * 75 + (i % 2) * 30, function () { this.tone({ type: 'sine', freq: f, dur: 0.35, gain: 0.014 * vol }); });
      }, this);
    });
    GA.register('rr_ww_ahem', function (vol) {
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 350, dur: 0.14, gain: 0.2 * vol });
      this.later(230, function () { this.noise({ filter: 'bandpass', freq: 460, freqEnd: 240, dur: 0.22, gain: 0.24 * vol }); });
    });
    GA.register('rr_ww_shutter', function (vol) {
      this.noise({ filter: 'highpass', freq: 3200, dur: 0.03, gain: 0.2 * vol });
      this.later(70, function () { this.noise({ filter: 'highpass', freq: 2400, dur: 0.05, gain: 0.16 * vol }); });
    });
    // the train that is only in the water: far off, and the wrong way up
    GA.register('rr_ww_ghost', function (vol) {
      this.tone({ type: 'sine', freq: 370, freqEnd: 392, dur: 1.6, gain: 0.03 * vol });
      this.tone({ type: 'sine', freq: 466, freqEnd: 494, dur: 1.6, gain: 0.024 * vol });
      for (var i = 0; i < 7; i++) {
        this.later(300 + i * 230, function () { this.noise({ filter: 'lowpass', freq: 420, freqEnd: 160, dur: 0.12, gain: 0.05 * vol }); });
      }
    });
    GA.register('rr_ww_quack', function (vol) {
      this.tone({ type: 'square', freq: 700, freqEnd: 420, dur: 0.12, gain: 0.07 * vol });
      this.later(130, function () { this.tone({ type: 'square', freq: 640, freqEnd: 380, dur: 0.16, gain: 0.06 * vol }); });
    });
    GA.register('rr_ww_splash', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1400, freqEnd: 300, dur: 0.35, gain: 0.14 * vol });
    });
    GA.register('rr_ww_whoosh', function (vol) {
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 1500, dur: 0.6, gain: 0.12 * vol });
      this.later(420, function () { this.noise({ filter: 'bandpass', freq: 1400, freqEnd: 300, dur: 0.9, gain: 0.10 * vol }); });
    });
  }

  // =============================================================== wind
  /* One wind for everything that moves in it.  A race says where it blows
     (RailTwists.sails keeps it told); with no race to ask -- a picture of
     the place, the world page -- it swings by the clock. */
  var Wind = { yaw: Math.PI / 2, next: Math.PI * 0.75, shown: Math.PI / 2, gustLeft: 0, gust: 0, warn: 0, told: -99, turn: 0, t: 0, seen: -1 };
  function realNow() { return global.performance ? performance.now() / 1000 : 0; }
  Wind.live = function () { return realNow() - Wind.told < 3; };
  Wind.tick = function (dt, t) {
    if (Wind.seen === t) return;
    Wind.seen = t; Wind.t = t;
    if (!Wind.live()) {
      var k = Math.floor(t / 34), into = t - k * 34;
      Wind.yaw = Math.floor(h1(k * 3.7) * 8) * Math.PI / 4;
      Wind.next = Math.floor(h1((k + 1) * 3.7) * 8) * Math.PI / 4;
      Wind.warn = into > 28 ? 1 : 0;
      Wind.gustLeft = (into % 11) < 3 ? 1 : 0;
    } else if (Wind.gustLeft > 0) {
      Wind.gustLeft -= dt;
    }
    var before = Wind.shown;
    Wind.shown = global.Rigs ? global.Rigs.approachAngle(Wind.shown, Wind.yaw, 1.1, dt) : Wind.yaw;
    if (dt > 0.5) Wind.shown = Wind.yaw;
    Wind.turn = Math.abs(wrap(Wind.yaw - Wind.shown));
    Wind.gust += ((Wind.gustLeft > 0 ? 1 : 0) - Wind.gust) * Math.min(1, dt * 2.2);
    var v = 2.6 + Wind.gust * 6.5 + Math.min(1, Wind.turn) * 3;
    Mirror.drift[0] += Math.sin(Wind.shown) * v * dt; Mirror.drift[1] += Math.cos(Wind.shown) * v * dt;
    Mirror.wind = [Math.sin(Wind.shown), Math.cos(Wind.shown)];
    Mirror.gust = clamp(Wind.gust + Wind.turn * 0.5, 0, 1);
    return before;
  };
  /* How hard cloth is flapping here and now, 0..1. */
  Wind.flap = function (t, seed) {
    return clamp(0.55 + 0.25 * Math.sin(t * 1.7 + seed * 2.3) + 0.16 * Math.sin(t * 4.1 + seed) + Wind.gust * 0.35, 0, 1.2);
  };

  // ========================================================= the twist
  /* The sails, drawn on the carts from the race's state: a mast stepped
     behind the boiler, its yard braced round to the wind, the canvas
     bellied hard when it draws, pressed back on the mast when it is taken
     aback, slatting when the wind is across, rolled up on the yard when it
     is furled.  Streaks of wind blow by; a wind rose on the screen says
     what the wind is doing to your cart, and what to do about it. */
  var TEAMS = { red: { dark: '#8a1a12', cloth: '#d8362a', trim: '#ffe9b8' }, blue: { dark: '#1d4876', cloth: '#3f86cc', trim: '#ffe9b8' } };
  var Twists = global.RailTwists || (global.RailTwists = {});
  Twists.sails = function (ctx) {
    var SAIL_R = 8.0, WHISTLE_R = 4.8, BITE = 0.34;
    var st = null, stAt = 0, whistles = [], view = {}, rose = null, roseAt = 0, harpAt = -99, pose = {}, helped = false;

    function since() { return realNow() - stAt; }
    function load(map) {
      var mk = (map && map.markers) || {}, pts = mk.points || {};
      whistles = (pts.whistle || []).map(function (m) { return m.p; });
      view = {}; st = null; drop();
    }
    function drop() { if (rose && rose.parentNode) rose.parentNode.removeChild(rose); rose = null; }
    function apply(tw) {
      if (!tw.wind) return;
      st = tw.wind; stAt = realNow();
      Wind.told = stAt; Wind.yaw = st.yaw; Wind.next = st.next; Wind.warn = st.warn; Wind.gustLeft = st.gust || 0;
    }
    function cartYaw(team) { var at = ctx.cartPos(team); return at ? at[2] : null; }
    function along(team, yaw) {
      var h = cartYaw(team);
      if (h === null || !st) return 0;
      var c = Math.cos((yaw === undefined ? st.yaw : yaw) - h);
      return Math.abs(c) >= BITE ? c : 0;
    }
    function isSet(team) { return !!(st && st.sails && st.sails[team] && st.sails[team].set); }
    function wrong(team) { var c = along(team); return (c > 0 && !isSet(team)) || (c < 0 && isSet(team)); }

    // -------------------------------------------------------- the canvas
    function rig(r, team, time, dt) {
      var at = ctx.cartPos(team);
      if (!at) return;
      var c = TEAMS[team], v = view[team] || (view[team] = { open: isSet(team) ? 1 : 0, belly: 0, brace: 0 });
      var local = ctx.local, base = [at[0], at[3] + 0.44, at[1], at[4]], yaw = at[2];
      v.open += ((isSet(team) ? 1 : 0) - v.open) * Math.min(1, dt * 3.4);
      // the wind in the cart's own frame: x across it, z along it
      var rel = wrap(Wind.shown - yaw), fore = Math.cos(rel), beam = Math.sin(rel);
      var brace = clamp(Math.atan2(beam, Math.abs(fore) + 0.25), -0.75, 0.75) * (fore < 0 ? -1 : 1);
      v.brace += (brace - v.brace) * Math.min(1, dt * 2.4);
      var full = Math.abs(fore) >= BITE ? (fore > 0 ? 1 : -0.62) : 0.15 * Math.sin(time * 9);
      full *= 0.82 + 0.10 * Math.sin(time * 2.3 + (team === 'red' ? 0 : 2)) + Wind.gust * 0.34;
      if (Math.abs(fore) < BITE) full += 0.16 * Math.sin(time * 13 + 1);
      v.belly += (full - v.belly) * Math.min(1, dt * 5);
      // mast, its bands, the top and its pennon
      local(r, 'cyl', base, yaw, [0, 6.9, 0.3], [0.5, 11.2, 0.5], '#a87a4c');
      local(r, 'cyl', base, yaw, [0, 2.2, 0.3], [1.0, 0.6, 1.0], '#2a2826', { m: 1 });
      local(r, 'cyl', base, yaw, [0, 12.6, 0.3], [0.8, 0.3, 0.8], '#e8b23a', { m: 1 });
      // the yard, braced round
      var fx = Math.cos(v.brace), fz = -Math.sin(v.brace), HEAD = 11.7, W = 9.0;
      local(r, 'box', base, yaw, [0, HEAD, 0.65], [W + 1.0, 0.34, 0.34], '#8a5a34', { r: [0, v.brace, 0] });
      local(r, 'sph', base, yaw, [fx * (W / 2 + 0.6), HEAD, 0.65 + fz * (W / 2 + 0.6)], [0.6, 0.6, 0.6], '#e8b23a', { m: 1 });
      local(r, 'sph', base, yaw, [-fx * (W / 2 + 0.6), HEAD, 0.65 - fz * (W / 2 + 0.6)], [0.6, 0.6, 0.6], '#e8b23a', { m: 1 });
      var foot = HEAD - 6.4;
      if (v.open > 0.04) {
        // the sail itself, dropped from the yard as far as it is open
        var h = 6.3 * v.open, dec = global.Textures ? global.Textures.decal(team === 'red' ? 'ww_crest_red' : 'ww_crest_blue') : null;
        var depth = 3.4 * v.belly * v.open;
        if (Math.abs(depth) < 0.08) depth = 0.08;
        sheet(r, base, yaw, [0, HEAD - 0.15 - h / 2, 0.75], [W, h, depth], v.brace, dec, c.cloth);
        // sheets from its corners down to the frame, shrouds from the mast
        for (var s = -1; s <= 1; s += 2) {
          rope(r, base, yaw, [s * fx * W / 2, HEAD - 0.2 - h, 0.75 + s * fz * W / 2], [s * 2.0, 1.9, -3.5], '#efe2c0');
        }
      }
      if (v.open < 0.96) {
        // what is furled lies along the yard in a roll, tied every so often
        var fat = 0.35 + 0.75 * (1 - v.open);
        local(r, 'box', base, yaw, [0, HEAD - 0.1, 0.75], [W * 0.94, fat, fat], c.cloth, { r: [0, v.brace, 0] });
        for (var k = -2; k <= 2; k++) {
          local(r, 'box', base, yaw, [fx * k * 1.9, HEAD - 0.1, 0.75 + fz * k * 1.9], [0.22, fat + 0.16, fat + 0.16], c.trim, { r: [0, v.brace, 0] });
        }
      }
      for (var q = -1; q <= 1; q += 2) {
        rope(r, base, yaw, [0, 12.2, 0.3], [q * 2.1, 1.8, 2.0], '#d8c8a0');
        rope(r, base, yaw, [0, 12.2, 0.3], [q * 2.1, 1.8, -3.0], '#d8c8a0');
      }
      // the pennon at the masthead, out along the wind
      pennon(r, [at[0], at[3] + 0.44 + 13.2, at[1]], time, c.cloth, 3.2, 1.0, team === 'red' ? 0 : 3);
      // whoever is near enough is shown whose lines can be worked
      var me = ctx.client.myTeam, p = ctx.client.local.pos;
      if (me && wrong(team) === (team === me) && along(team) !== 0 && Math.hypot(p[0] - at[0], p[2] - at[1]) < 70) {
        var glow = 0.5 + 0.5 * Math.sin(time * 5);
        r.pushRaw('torus', at[0], at[3] + 14.8 + Math.sin(time * 2.4) * 0.4, at[1], 0, time, 0, 4.2, 1.6, 4.2,
                  team === me ? [0.45, 1, 0.55] : [1, 0.72, 0.25], 0.35 + 0.35 * glow, 0, 2, 0.6, null);
      }
    }
    /* The curved canvas in the cart's own frame, its crest printed over all of it. */
    function sheet(r, base, yaw, lp, size, brace, dec, colour) {
      var c = Math.cos(yaw), s = Math.sin(yaw), pitch = base[3] || 0;
      var cp = Math.cos(pitch), sp = Math.sin(pitch), ly = lp[1] * cp + lp[2] * sp, lz = lp[2] * cp - lp[1] * sp;
      r.pushRaw('ww_sail', base[0] + lp[0] * c + lz * s, base[1] + ly, base[2] - lp[0] * s + lz * c, -pitch, yaw + brace, 0,
                size[0], size[1], size[2], rgb3(colour), 1, 0, 0, 0, dec, true);
    }
    function rope(r, base, yaw, a, b, colour) {
      var c = Math.cos(yaw), s = Math.sin(yaw);
      function w(p) { return [base[0] + p[0] * c + p[2] * s, base[1] + p[1], base[2] - p[0] * s + p[2] * c]; }
      rod(r, w(a), w(b), 0.09, rgb3(colour));
    }

    // -------------------------------------------------------- the air
    /* Streaks of wind going by, more and faster in a gust. */
    function streaks(r, time) {
      var eye = ctx.eye(), wx = Math.sin(Wind.shown), wz = Math.cos(Wind.shown), n = 16 + Math.round(Wind.gust * 26);
      if (eye[1] < -1) return;
      for (var i = 0; i < n; i++) {
        var v = 34 + h1(i * 1.3) * 26 + Wind.gust * 40, u = ((time * v / 120 + h1(i * 7.7)) % 1), k = Math.floor(time * v / 120 + h1(i * 7.7));
        var side = (h1(i * 3.1 + k) - 0.5) * 110, y = Math.max(0.9, eye[1] - 7 + h1(i * 5.9 + k * 1.7) * 19), go = (u - 0.5) * 120;
        var fade = Math.sin(u * Math.PI), len = 5 + h1(i + 0.4) * 7 + Wind.gust * 7;
        r.pushRaw('box', eye[0] + wx * go - wz * side, y + Math.sin(u * 7 + i) * 0.5, eye[2] + wz * go + wx * side, 0, Wind.shown, 0,
                  0.07, 0.07, len, [1, 1, 1], (0.16 + Wind.gust * 0.22) * fade, 0, 2, 0.8, null);
      }
    }

    function draw(renderer, time, dt) {
      if (!st) return;
      Wind.told = realNow();                      // (a race is still on: keep asking it)
      rig(renderer, 'red', time, dt);
      rig(renderer, 'blue', time, dt);
      streaks(renderer, time);
      var c = ctx.client;
      // looking down, the first person sees themselves in the water
      if (!c.thirdPerson && c.local.alive && global.Avatar && !(c.arena && c.arena.forcesThird && c.arena.forcesThird()) && c.local.pos[1] < 26) {
        Mirror.me = function (r) {
          var hold = c.currentWeapon ? c.currentWeapon() : null, A = global.Avatar;
          var parts = A.build(c.avatar, { position: c.local.pos, yaw: c.local.yaw, pitch: c.local.pitch, time: c.time, holding: hold,
                                          pose: A.smoothPose(pose, c.local.anim, c.time, 0, c.avatar, dt) });
          if (c.arena && c.arena.avatarParts) {
            parts = c.arena.avatarParts({ id: c.myId, pos: c.local.pos, yaw: c.local.yaw, team: c.myTeam, avatar: c.avatar, alive: true }, parts, true);
          }
          parts.forEach(function (part) { r.push(part); });
        };
      }
      if (Wind.warn && time - harpAt > 3.2) { harpAt = time; ctx.client.audio.play('rr_ww_hum', { volume: 0.5 }); }
      drawRose(time);
    }

    // ------------------------------------------------------- the wind rose
    /* On the screen's right: an arrow the wind blows along, turned with
       your eyes, the little arrow of the next one, your own cart's heading,
       and one word about your sail. */
    function drawRose(time) {
      var now = realNow();
      if (now - roseAt < 0.08) return;
      roseAt = now;
      var doc = global.document, c = ctx.client, me = c.myTeam, mode = ctx.arena && ctx.arena.phase;
      if (!doc) return;
      if (!me || mode !== 'active') { if (rose) rose.style.display = 'none'; return; }
      if (!rose) {
        rose = doc.createElement('div');
        rose.id = 'ww-rose';
        rose.style.cssText = 'position:absolute;right:18px;top:38%;width:118px;text-align:center;pointer-events:none;color:#fff;' +
          'font:bold 11px Verdana,sans-serif;text-shadow:0 1px 3px rgba(0,20,40,.9);z-index:4';
        rose.innerHTML = '<svg viewBox="-60 -60 120 120" width="96" height="96" style="display:block;margin:0 auto">' +
          '<circle r="52" fill="rgba(12,40,66,.42)" stroke="#ffffff" stroke-opacity=".75" stroke-width="2.5"/>' +
          '<g class="card"><path d="M0-50v8M0 42v8M-50 0h8M42 0h8" stroke="#ffffff" stroke-width="3" stroke-linecap="round"/>' +
          '<g class="cart"><rect x="-6" y="-13" width="12" height="26" rx="3" fill="#e8b23a" stroke="#4a3010" stroke-width="2"/>' +
          '<path d="M-6-13L0-22L6-13z" fill="#e8b23a" stroke="#4a3010" stroke-width="2"/></g>' +
          '<g class="next" opacity=".9"><path d="M0-50l7 13h-14z" fill="#ffd95e"/></g>' +
          '<g class="wind"><path d="M0-44L13-22H5V34H-5V-22H-13z" fill="#7fe0ff" stroke="#0c2842" stroke-width="2" class="arrow"/></g></g></svg>' +
          '<div class="say" style="margin-top:3px;padding:3px 6px;border-radius:9px;background:rgba(12,40,66,.62);line-height:1.25"></div>';
        (doc.querySelector('#game-root .hud') || doc.body).appendChild(rose);
      }
      rose.style.display = '';
      // the way the wind blows, seen from behind your own eyes: up is ahead
      var look = c.local.yaw || 0;
      function turn(y) { return -(y - look) * 180 / Math.PI; }
      rose.querySelector('.wind').setAttribute('transform', 'rotate(' + turn(Wind.shown).toFixed(1) + ')');
      var nx = rose.querySelector('.next');
      nx.setAttribute('transform', 'rotate(' + turn(st.next).toFixed(1) + ')');
      nx.setAttribute('opacity', st.warn ? (0.5 + 0.5 * Math.sin(time * 9)).toFixed(2) : '0');
      var h = cartYaw(me);
      if (h !== null) rose.querySelector('.cart').setAttribute('transform', 'rotate(' + turn(h).toFixed(1) + ') scale(.8)');
      var a = along(me), up = isSet(me), text, col;
      if (a > 0) { text = up ? 'FAIR WIND<br>SAIL DRAWING' : 'FAIR WIND<br>SET THE SAIL'; col = up ? '#8dffa8' : '#ffd95e'; }
      else if (a < 0) { text = up ? 'HEADWIND<br>FURL THE SAIL' : 'HEADWIND<br>SAIL FURLED'; col = up ? '#ff8a7a' : '#cfe8ff'; }
      else { text = 'WIND ACROSS<br>SAIL ' + (up ? 'SET' : 'FURLED'); col = '#cfe8ff'; }
      if (st.warn) { text += '<br><span style="color:#ffd95e">TURNING...</span>'; }
      var say = rose.querySelector('.say');
      if (say._t !== text) { say.innerHTML = text; say._t = text; }
      say.style.color = col;
      say.style.opacity = wrong(me) ? (0.65 + 0.35 * Math.sin(time * 7)).toFixed(2) : '1';
      rose.querySelector('.arrow').setAttribute('fill', a > 0 ? '#8dffa8' : a < 0 ? '#ff9a8a' : '#7fe0ff');
      clearTimeout(rose._off);
      rose._off = setTimeout(drop, 2500);          // (no race drawing it any more: it goes)
    }

    // ------------------------------------------------------- what E does
    function here(p) {
      if (!st) return null;
      var me = ctx.client.myTeam, i;
      for (i = 0; i < whistles.length; i++) {
        if (flat(p, whistles[i]) > WHISTLE_R || Math.abs(p[1] - whistles[i][1]) > 4) continue;
        var rest = Math.max(0, st.whistle - since());
        if (st.warn) return { k: 'x', text: 'The wind is already turning' };
        return rest > 0.5 ? { k: 'x', text: 'Out of breath for another ' + Math.ceil(rest) + 's' }
          : { k: 'whistle', text: 'Hold <b>E</b> to whistle up a wind that suits your own cart' };
      }
      if (ctx.me().coal) return null;
      var teams = [me, me === 'red' ? 'blue' : 'red'];
      for (i = 0; i < 2; i++) {
        var at = ctx.cartPos(teams[i]);
        if (!at || Math.hypot(at[0] - p[0], at[1] - p[2]) > SAIL_R || Math.abs(at[3] - p[1]) > 6) continue;
        var up = isSet(teams[i]), a = along(teams[i]);
        if (i === 0) {
          if (wrong(me)) return { k: 'sail', text: up ? '<b>HEADWIND!</b> Hold <b>E</b> to furl your sail' : '<b>FAIR WIND!</b> Hold <b>E</b> to set your sail' };
          return { k: 'sail', text: (up ? 'Sail set' : 'Sail furled') + (a > 0 ? ', a fair wind behind it' : a < 0 ? ', the wind ahead' : ', the wind across') + ' &bull; <b>E</b> changes it' };
        }
        var fast = Math.max(0, (st.sails[teams[i]].fast || 0) - since());
        if (fast > 0.4) return { k: 'x', text: 'Their lines are made fast (' + Math.ceil(fast) + 's)' };
        if (a !== 0 && !wrong(teams[i])) return { k: 'unsail', text: up ? 'Hold <b>E</b> to take in their sail' : 'Hold <b>E</b> to set their sail into the wind' };
        return { k: 'x', text: a === 0 ? 'The wind is across: their sail is no use to anybody' : 'Their sail is all wrong already. Leave it' };
      }
      return null;
    }

    function hud() {
      if (!st) return '';
      var me = ctx.client.myTeam, left = Math.max(0, st.left - since()), a = me ? along(me) : 0;
      var turn = st.warn ? '<b>The harps are singing</b>: the wind goes round to the ' + st.then + ' in ' + Math.ceil(left) + 's'
        : 'a ' + st.from + ' wind';
      if (!me) return turn;
      return turn + ' &bull; ' + (a > 0 ? 'behind your cart' : a < 0 ? 'ahead of your cart' : 'across your cart') +
        (wrong(me) ? ' &bull; <b>' + (isSet(me) ? 'FURL THE SAIL' : 'SET THE SAIL') + '</b>' : '');
    }

    function message(msg) {
      var me = ctx.client.myTeam, c = ctx.client;
      if (msg.k === 'wind') {
        if (msg.state === 'warn') {
          harpAt = c.time;
          c.audio.play('rr_ww_harp', { volume: 0.55 });
          var good = me ? along(me, msg.next) : 0;
          if (msg.by) {
            ctx.say('wind', msg.team === me ? 'YOUR WIND IS COMING' : 'THEY CALLED THE WIND', msg.team === me ? 'go' : 'bad', null,
                    ctx.esc(msg.by) + ' whistled it up &bull; ' + (good > 0 ? 'get your sail set' : good < 0 ? 'furl your sail' : 'it will blow across you'));
          }
        } else if (msg.state === 'shift') {
          c.audio.play('rr_ww_gust', { volume: 0.55 });
          Wind.yaw = msg.yaw; Wind.warn = 0;
          if (st) { st.yaw = msg.yaw; st.from = msg.from; st.warn = 0; }
          var f = msg.fair && me ? msg.fair[me] : 0;
          if (me && (f > 0 && !isSet(me) || f < 0 && isSet(me))) {
            ctx.say('wind', f > 0 ? 'FAIR WIND!' : 'HEADWIND!', f > 0 ? 'go' : 'bad', null, f > 0 ? 'Set your sail: hold E by the cart' : 'Furl your sail: hold E by the cart');
          }
        } else if (msg.state === 'gust') {
          Wind.gustLeft = msg['for'] || 3;
          c.audio.play('rr_ww_gust', { volume: 0.28 });
        }
        return true;
      }
      if (msg.k === 'sail') {
        var at = ctx.cartPos(msg.team), near = at ? Math.max(0.15, 1 - Math.hypot(at[0] - c.local.pos[0], at[1] - c.local.pos[2]) / 190) : 0.3;
        c.audio.play(msg.set ? 'rr_ww_set' : 'rr_ww_furl', { volume: 0.7 * near });
        if (st && st.sails && st.sails[msg.team]) st.sails[msg.team].set = msg.set;
        if (msg.by_team !== msg.team) {
          if (msg.team === me) ctx.say('sail', msg.set ? 'THEY SET YOUR SAIL!' : 'THEY FURLED YOUR SAIL!', 'bad', null, ctx.esc(msg.by) + ' has been at your ropes');
          else if (msg.good < 0) ctx.say('sail', 'THEIR SAIL IS ALL WRONG', 'go', null, ctx.esc(msg.by) + ' saw to that');
        }
        return true;
      }
      if (msg.k === 'whistle') { c.audio.play('rr_ww_whistle', { volume: 0.6 }); return true; }
      return false;
    }

    return {
      load: load, apply: apply, draw: draw, here: here, hud: hud, message: message,
      held: function () { return ''; },
      labels: { sail: 'Working the sail', unsail: 'At their ropes', whistle: 'Whistling up a wind' },
      carryName: function (kind) { return kind; }
    };
  };

  /* A rod between two points of the world, straight into the renderer. */
  function rod(r, a, b, w, colour, alpha, material) {
    var dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], len = Math.sqrt(dx * dx + dy * dy + dz * dz);
    if (len < 1e-3) return;
    r.pushRaw('box', (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, Math.atan2(Math.hypot(dx, dz), dy), Math.atan2(dx, dz), 0,
              w, len, w, colour, alpha === undefined ? 1 : alpha, 0, material || 0, 0, null);
  }
  /* A pennon streaming from a point: four lengths of cloth, each swung a
     little later than the one before. */
  function pennon(r, at, time, colour, len, wide, seed) {
    var p = at.slice(), c = typeof colour === 'string' ? rgb3(colour) : colour, n = 4, seg = len / n;
    for (var i = 0; i < n; i++) {
      var y = Wind.shown + Math.sin(time * (5 + Wind.gust * 3) - i * 1.1 + seed) * (0.10 + 0.09 * i), w = wide * (1 - i / (n + 0.6));
      var q = [p[0] + Math.sin(y) * seg, p[1] - 0.05 * i + Math.sin(time * 4 - i + seed) * 0.04, p[2] + Math.cos(y) * seg];
      r.pushRaw('box', (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2, 0, y, 0, 0.06, w, seg + 0.08, c, 1, 0, 0, 0, null);
      p = q;
    }
  }

  // =============================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, hash = Rigs.hash;

    function players(ctx) { return ctx && ctx.players ? ctx.players() : []; }
    function nearest(ctx, at) {
      var best = null, bd = 1e9;
      players(ctx).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - at[0], pl.pos[2] - at[2]);
        if (d < bd && Math.abs(pl.pos[1] - at[1]) < 14) { bd = d; best = pl; }
      });
      return { p: best, d: bd };
    }
    function person(pen, f, o) { return global.Mannequin ? global.Mannequin.draw(pen, f, o) : null; }
    function pose() { return global.Mannequin ? global.Mannequin.merge.apply(null, arguments) : null; }
    function M() { return global.Mannequin; }
    function snd(ctx, name, at, vol) { if (ctx && ctx.sound) ctx.sound(name, at, vol); }
    function facing(a, b) { return Math.atan2(b[0] - a[0], b[2] - a[2]); }
    function shade(hex, k) { return global.Fauna ? global.Fauna.shade(hex, k) : hex; }
    /* A kind that draws a list of small things, each on its own and only
       when the eye is within ``far`` of it (each row starts x, y, z). */
    var View = { eye: null, dir: null };
    function seen(at, r) {
      // (looking about level, what is well behind you is in neither half of
      // the picture, the world nor the water)
      if (!View.dir) return true;
      if (Math.abs(View.dir[1]) > 0.62) return View.eye[1] > -1.5 || at[1] < -1.5;
      var dx = at[0] - View.eye[0], dz = at[2] - View.eye[2], l = Math.hypot(dx, dz);
      if (l < 26 + (r || 0)) return true;
      // (and there is a floor of salt between the flat and the galleries)
      if (View.eye[1] < -1.5 ? at[1] > -1.5 && l > 44 : at[1] < -2.5 && l > 70) return false;
      return (dx * View.dir[0] + dz * View.dir[2]) / (l * Math.hypot(View.dir[0], View.dir[2])) > 0.22 - (r || 0) / l;
    }
    function many(kind, far, fn) {
      Rigs.register(kind, function (spec, ctx) {
        var rows = spec.list || [], live = rows.map(function () { return {}; });
        return {
          radius: 1e5,
          draw: function (pen, t) {
            for (var i = 0; i < rows.length; i++) {
              var d = pen.away(rows[i]);
              if (d < far && seen(rows[i], 12)) fn(pen, rows[i], t, d, i, live[i], ctx);
            }
          }
        };
      });
    }
    function cloth(pen, f, kind, at, size, colour, dec, o) {
      o = o || {};
      if (dec) { o.dec = dec; o.dw = 1; }
      pen.part(f, kind, at, size, colour, o);
    }

    /* The water, the light and the wind: always there, always drawn. */
    Rigs.register('ww_mirror', function (spec, ctx) {
      Mirror.plane = spec.plane || 0;
      Mirror.origin = [spec.p[0], spec.p[2]];
      Mirror.sheets = spec.sheets || null;
      Mirror.brine = spec.tints || [];
      Mirror.steps = []; Mirror.ghosts = []; Mirror.hidden = []; Mirror.me = null; Mirror.wakes = [];
      return {
        radius: 1e6,
        update: function (dt, t) { Wind.tick(dt, t); },
        draw: function (pen, t) {
          Mirror.time = t;
          // (first of the rigs: what the others leave out of the water, or
          // draw only there, is counted afresh every frame)
          Mirror.ghosts = []; Mirror.hidden = [];
          var v = ctx.viewer ? ctx.viewer() : null;
          View.eye = pen.eye; View.dir = v && v.dir && v.eye && pen.eye && Math.hypot(v.eye[0] - pen.eye[0], v.eye[2] - pen.eye[2]) < 30 ? v.dir : null;
          var ps = players(ctx), near = Mirror.wakes;
          Mirror.wakes = [];
          for (var i = 0; i < ps.length; i++) {
            var q = ps[i].pos;
            if (q && q[1] < Mirror.plane + 0.7 && q[1] > Mirror.plane - 1) near.push([q[0], q[2], 1]);
          }
          near.forEach(function (n) { n[3] = pen.eye ? Math.hypot(n[0] - pen.eye[0], n[1] - pen.eye[2]) : 0; });
          near.sort(function (a, b) { return a[3] - b[3]; });
          Mirror.steps = near.slice(0, 16);
          hang(pen.r);
        },
        event: function (kind, msg) {
          // (a race tells the wind through RailTwists; a picture can too)
          if (kind === 'wind' && msg && msg.state === 'gust') Wind.gustLeft = msg['for'] || 3;
        }
      };
    });

    // ------------------------------------------------- things in the wind
    /* The Great Vane on the crown of the globe: a ship in full sail on a
       gilded arrow, nine paces long.  Over the water it points the way the
       wind blows.  In the water it points the way the next one will. */
    function vane(pen, at, yaw) {
      var f = frame(at, yaw), G = '#f2c03a', D = '#c8922a', me = { m: 'metal' };
      pen.part(f, 'cyl', [0, -0.6, 0], [1.6, 1.6, 1.6], D, me);
      pen.part(f, 'box', [0, 0, -1.0], [0.55, 0.55, 26], G, me);
      for (var k = 0; k < 4; k++) pen.part(f, 'box', [0, 0, 12.4 + k * 1.1], [0.5, 4.4 - k * 1.15, 1.15], G, me);
      for (k = 0; k < 3; k++) {
        pen.part(f, 'box', [0, 1.1, -12.6 + k * 2.0], [0.36, 3.0, 1.0], D, { m: 'metal', rx: 0.5 });
        pen.part(f, 'box', [0, -1.1, -12.6 + k * 2.0], [0.36, 3.0, 1.0], D, { m: 'metal', rx: -0.5 });
      }
      pen.part(f, 'box', [0, 1.4, 0], [1.6, 1.6, 9.0], G, me);
      pen.part(f, 'box', [0, 2.3, 4.6], [1.4, 1.4, 2.4], G, { m: 'metal', rx: -0.5 });
      pen.part(f, 'box', [0, 2.7, -4.0], [1.5, 1.5, 2.0], D, me);
      [-2.6, 0.4, 3.2].forEach(function (z, i) {
        var h = [6.0, 7.6, 5.6][i];
        pen.part(f, 'box', [0, 2.0 + h / 2, z], [0.3, h, 0.3], D, me);
        pen.part(f, 'ww_sail', [0, 2.6 + h * 0.62, z + 0.3], [3.8 - i * 0.3, h * 0.36, 1.2], '#fff3c8');
        pen.part(f, 'ww_sail', [0, 2.6 + h * 0.26, z + 0.3], [4.6 - i * 0.3, h * 0.36, 1.5], '#fff3c8');
      });
    }
    Rigs.register('ww_vane', function (spec) {
      var at = spec.p, ahead = null;
      return {
        radius: 60,
        update: function (dt) { ahead = ahead === null ? Wind.next : Rigs.approachAngle(ahead, Wind.next, 1.0, dt); },
        draw: function (pen, t) {
          Mirror.dry(pen.r, function () { vane(pen, at, Wind.shown + Math.sin(t * 1.9) * 0.05 + Math.sin(t * 0.7) * 0.04); });
          Mirror.ghost(function (p2, t2) { vane(p2, at, ahead + Math.sin(t2 * 1.6) * 0.05); });
        }
      };
    });

    /* A windsock on its pole: x, y, z, the pole's height, colour. */
    many('ww_socks', 420, function (pen, r, t, d, i) {
      var p = [r[0], r[1] + r[3] - 0.4, r[2]], full = Wind.flap(t, i), n = d < 150 ? 6 : 3, seg = 6.4 / n;
      pen.rod([p[0], p[1] + 0.6, p[2]], [p[0], p[1] - 0.6, p[2]], 0.5, '#e8b23a', { m: 'metal' }, 'box');
      var y = Wind.shown + Math.sin(t * 1.3 + i) * 0.12, droop = 0.95 - 0.85 * clamp(full, 0, 1);
      for (var k = 0; k < n; k++) {
        var b = droop * (0.4 + k / n) + Math.sin(t * (6 + i % 3) - k * 1.1 + i) * 0.10, yk = y + Math.sin(t * 5 - k + i * 2) * 0.05 * k;
        var q = [p[0] + Math.sin(yk) * Math.cos(b) * seg, p[1] - Math.sin(b) * seg, p[2] + Math.cos(yk) * Math.cos(b) * seg];
        var w = 1.7 - 0.95 * (k + 0.5) / n, f = { p: [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2], r: Rigs.rot(b, yk, 0), s: 1 };
        pen.part(f, 'box', [0, 0, 0], [w, w, seg + 0.06], k % 2 ? '#fdfcf8' : r[4]);
        p = q;
      }
    });

    /* Flags: x, y, z (the top of the hoist), width, height, device, colour. */
    many('ww_flags', 460, function (pen, r, t, d, i) {
      var yaw = Wind.shown + Math.sin(t * 0.9 + i * 1.7) * 0.16, ph = Math.floor(t * (7 + Wind.gust * 4) + i * 1.3) % 4;
      var f = frame([r[0], r[1], r[2]], yaw - Math.PI / 2);
      cloth(pen, f, 'ww_flag' + ph, [r[3] / 2 + 0.2, -r[4] / 2 + 0.4 - (1 - clamp(Wind.flap(t, i), 0, 1)) * 0.5, 0], [r[3], r[4], 0.9], r[6],
            d < 260 ? 'ww_flag' + r[5] : null, { rz: -0.16 * (1 - clamp(Wind.flap(t, i), 0, 1)) });
    });

    /* A long banner hung down a wall: x, y, z, length, width, which way it faces along x, its picture. */
    many('ww_banners', 380, function (pen, r, t, d, i) {
      var f = frame([r[0], r[1], r[2]], r[5] > 0 ? Math.PI / 2 : -Math.PI / 2), sw = Math.sin(t * 1.4 + i) * 0.035 + Wind.gust * 0.05 * Math.sin(t * 5 + i);
      pen.part(f, 'box', [0, 0.1, 0.2], [r[4] + 1.0, 0.3, 0.3], '#e8b23a', { m: 'metal' });
      var g = child(f, [0, 0, 0.35], -Math.abs(sw) - 0.02, 0, sw * 0.5);
      pen.part(g, 'box', [0, -r[3] / 2, 0], [r[4], r[3], 0.08], '#c4281c', { dec: r[6] });
      pen.part(g, 'box', [0, -r[3], 0], [r[4] + 0.3, 0.24, 0.24], '#e8b23a', { m: 'metal' });
    });

    /* The seven harps' strings: still, stirred by any breeze, and lit from
       end to end when the wind is about to turn. */
    var NECK = [[0.2, 15.0], [2.0, 18.4], [3.6, 17.0], [5.6, 15.2], [8.0, 14.8], [10.6, 16.4]];
    function neckAt(u) {
      for (var i = 1; i < NECK.length; i++) if (u <= NECK[i][0]) return lerp(NECK[i - 1][1], NECK[i][1], (u - NECK[i - 1][0]) / (NECK[i][0] - NECK[i - 1][0]));
      return NECK[NECK.length - 1][1];
    }
    many('ww_harps', 330, function (pen, r, t, d, i, live, ctx) {
      var x = r[0], y = r[1], z = r[2], s = r[4], ux = Math.sin(r[3]), uz = Math.cos(r[3]);
      var sing = Wind.warn ? 1 : 0;
      live.k = (live.k || 0) + (sing - (live.k || 0)) * 0.06;
      function at(u, h, side) { return [x + ux * (u - 5) * s + uz * (side || 0), y + h * s, z + uz * (u - 5) * s - ux * (side || 0)]; }
      var n = d < 170 ? 12 : 6, glow = live.k;
      for (var q = 0; q < n; q++) {
        var f = (q + 0.8) / (n + 0.6), u = 0.2 + 10.4 * f, h0 = 1.6 + 15.0 * f, h1y = neckAt(u);
        if (h1y - h0 < 0.4) continue;
        var amp = (0.03 + 0.05 * Wind.gust + 0.17 * glow) * Math.sin(t * (17 + q * 1.7) + q * 2.1);
        var lit = glow > 0.05 && ((t * 3.1 + q * 0.21 + i * 0.4) % 1) < 0.5 ? 1 : 0.35;
        var c = glow > 0.05 ? r[5] : '#f8f4e6', o = glow > 0.05 ? { m: 'neon', a: 0.55 + 0.45 * lit } : null;
        pen.rod(at(u, h0), at(u, (h0 + h1y) / 2, amp), 0.10 + 0.07 * glow, c, o, 'box');
        pen.rod(at(u, (h0 + h1y) / 2, amp), at(u, h1y), 0.10 + 0.07 * glow, c, o, 'box');
      }
      if (glow > 0.2 && d < 240) {
        for (var k = 0; k < 5; k++) {
          var v = (t * 0.45 + k / 5 + i * 0.13) % 1, a = k * 2.4 + i;
          var p = at(5 + Math.sin(a) * 4, 12 + v * 16, Math.cos(a + v * 5) * 2.6), f2 = frame(p, t + k);
          pen.part(f2, 'box', [0, 0, 0], [0.9, 0.7, 0.5], r[5], { m: 'neon', a: glow * (1 - v) });
          pen.part(f2, 'box', [0.42, 1.1, 0], [0.16, 2.2, 0.16], r[5], { m: 'neon', a: glow * (1 - v) });
        }
      }
    });

    /* A field of paper windmills, all of them face to the wind. */
    var PIN = ['#ee6a50', '#18b0a6', '#f2a62e', '#58b4ea', '#f08fa8', '#8a6ad8', '#c4281c'];
    many('ww_pinwheels', 300, function (pen, r, t, d, i) {
      var top = [r[0], r[1] + r[3], r[2]], spin = t * (3.4 + (i % 5) * 0.5) + Mirror.drift[0] * 0.35 * (i % 2 ? 1 : -1) + i;
      pen.rod([r[0], r[1], r[2]], top, 0.16, '#fdfcf8', null, 'box');
      var f = child(frame(top, Wind.shown + Math.PI + Math.sin(t + i) * 0.1), [0, 0, 0.25], 0, 0, spin), c = PIN[i % 7];
      if (d > 150) { pen.part(f, 'box', [0, 0, 0], [2.3, 0.7, 0.08], c); pen.part(f, 'box', [0, 0, 0], [0.7, 2.3, 0.08], PIN[(i + 3) % 7]); return; }
      for (var k = 0; k < 4; k++) {
        var g = child(f, [0, 0, 0], 0, 0, k * Math.PI / 2);
        pen.part(g, 'box', [0.62, 0.24, 0.05], [1.1, 0.62, 0.05], k % 2 ? c : PIN[(i + 3) % 7], { ry: -0.42 });
        pen.part(g, 'box', [0.34, 0.08, 0.12], [0.6, 0.3, 0.05], '#fdfcf8', { ry: -0.42 });
      }
      pen.part(f, 'box', [0, 0, 0.12], [0.26, 0.26, 0.26], '#e8b23a');
    });

    /* The Great Whistle: the wheel, the bellows, the steam off the pipes --
       all of it going when somebody lets it go. */
    Rigs.register('ww_organ', function (spec) {
      var pipes = spec.pipes || [], bellows = spec.bellows || [], w = spec.wheel, blown = -99, turn = 0;
      return {
        radius: 60, at: w,
        event: function (kind) { if (kind === 'whistle') blown = Rigs.clock(); },
        update: function (dt, t) { turn += dt * (t - blown < 3.5 ? 7 * (1 - (t - blown) / 3.5) : 0.25); },
        draw: function (pen, t) {
          var on = clamp(1 - (t - blown) / 4, 0, 1), f = child(frame(w, 0), [0, 0, 0], 0, turn, 0);
          pen.part(f, 'torus', [0, 0, 0], [3.4, 2.2, 3.4], '#e8b23a', { m: 'metal' });
          for (var k = 0; k < 3; k++) pen.part(f, 'box', [0, 0, 0], [3.0, 0.22, 0.24], '#c8922a', { m: 'metal', ry: k * Math.PI / 3 });
          for (k = 0; k < 6; k++) pen.part(f, 'cyl', [Math.sin(k * Math.PI / 3) * 1.55, 0.4, Math.cos(k * Math.PI / 3) * 1.55], [0.26, 0.7, 0.26], '#7a5236');
          bellows.forEach(function (b, i) {
            var open = 0.5 + 0.5 * Math.sin(t * (on > 0 ? 7 : 0.8) + i * Math.PI), h = 0.7 + open * 2.1, g = frame(b, 0);
            for (var q = 0; q < 5; q++) pen.part(g, 'box', [0, h * (q + 0.5) / 5, 0], [3.4 - (q % 2) * 0.5, h / 5 * 0.96, 6.0 - (q % 2) * 0.5], q % 2 ? '#8a1a12' : '#c4281c');
            pen.part(g, 'box', [0, h + 0.2, 0], [3.7, 0.4, 6.3], '#d8b487');
          });
          pipes.forEach(function (p, i) {
            var rise = on > 0 ? on : (((t * 0.23 + i * 0.31) % 3) < 0.6 ? 0.35 : 0);
            if (!rise) return;
            for (var q = 0; q < (on > 0 ? 4 : 2); q++) {
              var v = (t * (on > 0 ? 1.7 : 0.7) + q / 4 + i * 0.37) % 1, g2 = frame([p[0] + Math.sin(Wind.shown) * v * v * 6, p[1] + v * (on > 0 ? 11 : 4), p[2] + Math.cos(Wind.shown) * v * v * 6], q);
              pen.part(g2, 'box', [0, 0, 0], [0.8 + v * 2, 0.8 + v * 1.6, 0.8 + v * 2], '#fdfcf8', { a: 0.6 * rise * (1 - v), ry: v * 3 });
            }
          });
        }
      };
    });

    // --------------------------------------------------- sails and wheels
    /* The Windwagon's own canvas, trimmed to whatever is blowing. */
    Rigs.register('ww_shipsails', function (spec) {
      var ox = spec.p[0], oz = spec.p[2];
      var MASTS = [[184, 23, 66, [[34, 15, 17], [50, 12, 13]]], [208, 23, 74, [[36, 18, 19], [54, 13.5, 15], [67, 9, 9]]], [242, 34, 58, [[43, 13, 12], [54, 9, 8]]]];
      var brace = 0, belly = 1;
      return {
        radius: 90, at: [ox + 206, 40, oz],
        update: function (dt) {
          // she heads west: the wind on her is the wind less that
          var rel = wrap(Wind.shown + Math.PI / 2), want = clamp(Math.sin(rel) * 0.62, -0.62, 0.62) * (Math.cos(rel) < 0 ? -1 : 1);
          brace = Rigs.approach(brace, want, 0.8, dt);
          belly = Rigs.approach(belly, (Math.cos(rel) >= 0 ? 1 : -1) * (0.72 + Wind.gust * 0.4), 1.2, dt);
        },
        draw: function (pen, t) {
          MASTS.forEach(function (m, i) {
            m[3].forEach(function (s, j) {
              var f = child(frame([ox + m[0], s[0], oz], -Math.PI / 2), [0, 0, 1.4], 0, brace * (1 - j * 0.08), 0), w = s[2], h = s[1];
              var b = belly * (0.94 + 0.08 * Math.sin(t * 1.7 + i * 2 + j)) * h * 0.34;
              pen.part(f, 'box', [0, h / 2, -0.2], [w + 2.2, 0.6, 0.6], '#7a5236');
              cloth(pen, f, 'ww_sail', [0, 0, 0.1], [w, h - 0.6, b], j % 2 ? '#fdf3dc' : (i === 1 ? '#d8362a' : '#fdf6e6'), i === 1 && j === 0 ? 'ww_crest_ship' : null);
              for (var e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * (w / 2 + 1.2), h / 2, -0.2], [0.9, 0.9, 0.9], '#e8b23a', { m: 'metal' });
              if (pen.near) for (e = -1; e <= 1; e += 2) pen.rod(point(f, [e * w / 2, -h / 2 + 0.3, 0.2]), [ox + m[0] + 6, m[1] + 3.2 + j * 6, oz + e * 11.5], 0.12, '#d8c8a0', null, 'box');
            });
            // shrouds, and a pennon as long as the deck
            for (var e2 = -1; e2 <= 1; e2 += 2) for (var q = 0; q < 3; q++) {
              pen.rod([ox + m[0], m[2] - 6, oz + e2 * 1.0], [ox + m[0] + 3 + q * 2.4, m[1] + 3.0, oz + e2 * 12.6], 0.12, '#5a4632', null, 'box');
            }
            pennon(pen.r, [ox + m[0], m[2] + 1.2, oz], t, i === 1 ? '#f2a62e' : '#c4281c', 11, 1.6, i * 2);
            pen.part(frame([ox + m[0], m[2] + 0.4, oz], 0), 'box', [0, 0, 0], [1.4, 1.4, 1.4], '#e8b23a', { m: 'metal' });
          });
          pen.rod([ox + 141, 32.2, oz], [ox + 184, 60, oz], 0.14, '#5a4632', null, 'box');
          // a jib on the forestay, sheeted to whichever side is away from the wind
          var side = Math.sin(wrap(Wind.shown + Math.PI / 2)) >= 0 ? 1 : -1;
          for (var k = 0; k < 7; k++) {
            var u = (k + 0.5) / 7, x = 146 + u * 32, top = 35 + u * 21, low = 27.5 + u * 2.4, h2 = top - low, bow = Math.sin(u * Math.PI) * 2.4 * side * (0.8 + Wind.gust * 0.3);
            pen.part(frame([ox + x, (top + low) / 2, oz - bow], 0), 'box', [0, 0, 0], [4.7, h2 * 0.94, 0.12], k % 2 ? '#fdf6e6' : '#f7e9cc', { ry: 0.1 * side * Math.cos(u * Math.PI) });
          }
        }
      };
    });

    /* A land yacht's sail, drawn up and slatting: x, y, z, its bow (+1 or -1 along x), colour, number. */
    function yachtSail(pen, f, colour, t, i, sheet, h) {
      // a tall three-cornered sail in five cloths on a boom, let out by ``sheet``
      var g = child(f, [0, 0, 0], 0, sheet, 0), n = 5;
      pen.part(g, 'box', [0, 0.5, -3.0], [0.26, 0.26, 6.2], '#8a5a34');
      for (var k = 0; k < n; k++) {
        var y = 0.8 + (k + 0.5) * h / n, w = 5.9 * (1 - (k + 0.35) / (n + 0.2)), bow = Math.sin(t * 5 + k * 0.8 + i) * 0.10 * (1.2 - Math.min(1, Math.abs(sheet) * 1.6)) + (sheet > 0 ? 1 : -1) * 0.12;
        pen.part(g, 'box', [bow * 1.4, y, -w / 2 - 0.1], [0.08, h / n + 0.03, w], k % 2 ? '#fdfcf8' : colour, { ry: bow });
      }
    }
    many('ww_yachtsails', 380, function (pen, r, t, d, i) {
      var yaw = r[3] > 0 ? Math.PI / 2 : -Math.PI / 2, rel = wrap(Wind.shown - yaw);
      yachtSail(pen, frame([r[0], r[1], r[2]], yaw), r[4], t, i, clamp(wrap(rel - Math.PI), -1.2, 1.2) + Math.sin(t * 1.3 + i) * 0.12, 11);
      pennon(pen.r, [r[0], r[1] + 12.6, r[2]], t, r[4], 2.6, 0.7, i);
    });

    /* The mill: four lattice sails, a cloth on each, all of it going round
       as hard as it blows; and under it the running stone. */
    var millAt = 0;
    Rigs.register('ww_millsails', function (spec) {
      var at = spec.p, R = spec.r || 23;
      return {
        radius: R + 20,
        update: function (dt) { millAt += dt * (0.55 + Wind.gust * 0.7); },
        draw: function (pen, t) {
          var f = child(frame(at, -Math.PI / 2), [0, 0, 0], 0, 0, millAt);
          pen.part(f, 'cyl', [0, 0, 0.4], [3.4, 2.2, 3.4], '#c4281c', { rx: Math.PI / 2 });
          pen.part(f, 'cyl', [0, 0, 1.7], [1.5, 0.8, 1.5], '#e8b23a', { rx: Math.PI / 2, m: 'metal' });
          for (var k = 0; k < 4; k++) {
            var g = child(f, [0, 0, 0.6], 0, 0, k * Math.PI / 2), h = child(g, [0, 0, 0], 0, 0.16, 0);
            pen.part(g, 'box', [0, R / 2, 0], [0.8, R, 0.6], '#7a5236');
            for (var q = 0; q < 7; q++) pen.part(h, 'box', [2.3, 4.6 + q * (R - 6) / 6.4, 0.1], [4.8, 0.3, 0.24], '#a87a4c');
            pen.part(h, 'box', [4.6, R / 2 + 1.6, 0.1], [0.3, R - 5, 0.24], '#a87a4c');
            for (q = 0; q < 3; q++) {
              cloth(pen, h, 'ww_sail', [2.35, 7.2 + q * 5.6, 0.2], [4.3, 5.3, 0.8 + 0.25 * Math.sin(t * 3 + q + k)], (k + q) % 2 ? '#fdfcf8' : '#d8362a');
            }
          }
        }
      };
    });
    many('ww_stones', 120, function (pen, r, t) {
      var f = frame([r[0], r[1], r[2]], millAt * 1.6);
      pen.part(f, 'cyl', [0, 0.8, 0], [10.2, 1.5, 10.2], '#d8d2c6');
      for (var k = 0; k < 6; k++) pen.part(f, 'box', [0, 1.58, 0], [0.24, 0.06, 9.6], '#a8a294', { ry: k * Math.PI / 6 });
      pen.part(f, 'cyl', [0, 1.7, 0], [1.6, 0.6, 1.6], '#7a5236');
      for (k = 0; k < 8; k++) {
        var a = k / 8 * TAU, u = (t * 0.7 + k / 8) % 1;
        pen.part(f, 'box', [Math.sin(a) * (5.2 + u * 0.7), 0.4 - u * 1.4, Math.cos(a) * (5.2 + u * 0.7)], [0.7, 0.5, 0.7], '#ffffff', { a: 1 - u * 0.6 });
      }
    });
    /* The belt up into the hopper: x, y, z of its foot, then of its head. */
    many('ww_belts', 330, function (pen, r, t) {
      for (var k = 0; k < 12; k++) {
        var u = (millAt * 0.10 + k / 12) % 1, p = [lerp(r[0], r[3], u), lerp(r[1], r[4], u) + 0.7, lerp(r[2], r[5], u)];
        var f = frame(p, 0);
        pen.part(f, 'box', [0, 0, 0], [1.7, 1.1, 2.0], '#ffffff', { rz: -0.97, ry: 0 });
        pen.part(f, 'box', [0.1, 0.6, 0.2], [1.0, 0.8, 1.1], '#fbeee8', { rz: -0.97 });
      }
      for (k = 0; k < 24; k++) {
        u = (millAt * 0.10 + k / 24) % 1;
        pen.part(frame([lerp(r[0], r[3], u), lerp(r[1], r[4], u) + 0.12, lerp(r[2], r[5], u)], 0), 'box', [0, 0, 0], [0.24, 0.24, 3.2], '#26364a', { rz: -0.97 });
      }
    });
    many('ww_pitwheels', 420, function (pen, r, t, d, i) {
      // x, y, z, across, colour
      var f = child(frame([r[0], r[1], r[2]], 0), [0, 0, 0], t * (i % 2 ? 0.8 : -0.6), 0, 0), w = r[3];
      var n = d < 200 ? 12 : 8;
      for (var k = 0; k < n; k++) {
        var a = k / n * TAU;
        pen.part(f, 'box', [0, Math.sin(a) * w * 0.46, Math.cos(a) * w * 0.46], [0.7, 0.5, w * TAU * 0.46 / n + 0.3], r[4], { rx: -a + Math.PI / 2 });
      }
      for (k = 0; k < 3; k++) pen.part(f, 'box', [0, 0, 0], [0.34, w * 0.9, 0.34], '#fdfcf8', { rx: k * Math.PI / 3 });
      pen.part(frame([r[0], r[1], r[2]], 0), 'box', [0, 0, 0], [3.4, 0.7, 0.7], '#5a6470', { m: 'metal' });
    });

    /* A chandelier of salt crystals on a chain, stirring in the draught. */
    function chandelier(pen, at, t, i, s, drop, tiers) {
      var sw = Math.sin(t * 0.9 + i * 1.7) * (0.02 + Wind.gust * 0.04), f = child(frame(at, 0), [0, 0, 0], sw, 0, Math.cos(t * 0.7 + i) * 0.02);
      pen.part(f, 'box', [0, -drop / 2, 0], [0.2, drop, 0.2], '#e8b23a', { m: 'metal' });
      var g = child(f, [0, -drop, 0], 0, t * 0.05 + i, 0);
      for (var k = 0; k < tiers; k++) {
        var r = (2.0 + (tiers - 1 - k) * 1.7) * s, y = -k * 1.7 * s, n = pen.near ? 10 - k * 2 : 6;
        for (var q = 0; q < n; q++) {
          var a = q / n * TAU + k * 0.3, x = Math.sin(a) * r, z = Math.cos(a) * r, tw = (t * 1.3 + q * 0.37 + k) % 3 < 0.12;
          pen.part(g, 'box', [x, y, z], [r * TAU / n * 0.98, 0.24 * s, 0.24 * s], '#e8b23a', { m: 'metal', ry: a });
          pen.part(g, 'box', [x, y - 0.9 * s, z], [0.34 * s, 1.4 * s, 0.34 * s], tw ? '#ffffff' : ['#dff4ff', '#ffe6ee', '#fff6dc'][q % 3], { m: tw ? 'neon' : 'glass', a: tw ? 1 : 0.8, ry: 0.7 });
          if (q % 2 === 0) pen.part(g, 'box', [x, y + 0.5 * s, z], [0.3 * s, 0.7 * s, 0.3 * s], '#ffe6a8', { m: 'neon' });
        }
      }
      pen.part(g, 'box', [0, -tiers * 1.7 * s, 0], [0.9 * s, 1.6 * s, 0.9 * s], '#dff4ff', { m: 'glass', a: 0.85, ry: 0.78 });
    }
    Rigs.register('ww_chandeliers', function (spec, ctx) {
      var rows = spec.list || [], rung = -9;
      return {
        radius: 1e5,
        draw: function (pen, t) {
          rows.forEach(function (r, i) { if (pen.away(r) < 190) chandelier(pen, r, t, i, r[3], r[4], r[5]); });
          if (t - rung > 7 && rows.length && nearest(ctx, rows[0]).d < 60) { rung = t; snd(ctx, 'rr_ww_tinkle', rows[0], 0.5); }
        }
      };
    });

    // ------------------------------------------------------------ people
    /* Somebody carved from salt: a mannequin's build, all one white, in
       whatever attitude they are remembered for. */
    function saltFigure(pen, f, o, c) {
      var B = M() ? M().body() : null;
      if (!B) return null;
      c = c || '#f8f6f0';
      var g = o.scale ? child(f, [0, 0, 0], 0, 0, 0, o.scale) : f, bob = o.bob || 0;
      var T = child(g, [0, B.waist + bob, 0], o.lean || 0, o.twist || 0, o.sway || 0), H = child(T, [0, B.headPivot, 0], o.nod || 0, o.turn || 0, o.tilt || 0);
      for (var s = 0; s < B.torso.length; s++) pen.part(T, 'rbox', [0, B.torso[s].y, 0], B.torso[s].size, c);
      pen.part(T, 'rbox', [0, B.hips.y, 0], B.hips.size, c);
      pen.part(H, B.head.mesh, [0, B.head.y, 0], B.head.size, c);
      [[1, o.la, o.lx], [-1, o.ra, o.rx]].forEach(function (a) {
        pen.part(child(T, [a[0] * B.arm.x, B.arm.y, 0], a[1] || 0, 0, a[0] * (a[2] === undefined ? 0.07 : a[2])), 'rlimb', [0, -B.arm.size[1] / 2, 0], B.arm.size, c);
      });
      [[1, o.ll], [-1, o.rl]].forEach(function (l) {
        pen.part(child(g, [l[0] * B.leg.x, B.waist + bob, 0], l[1] || 0, 0, l[0] * 0.04), 'rlimb', [0, -B.leg.size[1] / 2, 0], B.leg.size, c);
      });
      return { trunk: T, head: H };
    }
    var ATTITUDES = [
      { ra: -2.6, rx: 0.3, la: -2.6, lx: 0.3, nod: -0.3 }, { ll: -0.7, rl: 0.5, la: 0.8, ra: -0.9, lean: 0.2 }, { la: -1.4, ra: -1.4, lx: -0.2, rx: -0.2, nod: 0.1 },
      { la: 0.2, ra: 0.2, lx: 0.5, rx: 0.5, tilt: 0.3, sway: 0.1 }, { ra: -2.2, rx: -0.1, nod: 0.15, turn: 0.5 }];
    many('ww_statues', 150, function (pen, r, t, d, i) {
      var f = frame([r[0], r[1], r[2]], r[3]), k = r[4];
      var fr = saltFigure(pen, f, ATTITUDES[k % 5]);
      if (!fr) return;
      if (k === 0) pen.part(fr.head, 'rbox', [0, 1.5, 0], [1.7, 0.4, 1.3], '#ffffff');           // a nightcap
      if (k === 1) pen.part(f, 'box', [0, 4.2, -1.6], [0.2, 5, 3.0], '#ffffff', { rx: -0.2 });     // a kite of salt
      if (k === 2) { pen.part(f, 'box', [0, 3.0, 2.0], [1.3, 1.6, 0.3], '#ffffff'); }
      if (k === 4) pen.part(f, 'box', [-0.6, 5.2, 2.0], [0.4, 0.4, 1.8], '#ffffff');               // a telescope
    });

    /* The Pillar of Salt.  She turned round to look.  She still does: take
       your eyes off her and she has moved by the time you look back, a
       little more round to you every time. */
    Rigs.register('ww_pillar', function (spec, ctx) {
      var at = spec.p, seenAt = -9, unseen = 0, k = 0, yaw = 0;
      return {
        radius: 30,
        update: function (dt, t) {
          var v = ctx.viewer ? ctx.viewer() : null, looked = false;
          if (v && v.eye) {
            var dx = at[0] - v.eye[0], dy = at[1] + 3 - v.eye[1], dz = at[2] - v.eye[2], l = Math.hypot(dx, dy, dz) || 1;
            looked = (dx * v.dir[0] + dy * v.dir[1] + dz * v.dir[2]) / l > 0.55 && l < 120;
            if (!looked) {
              unseen += dt;
              if (unseen > 1.1 && l < 120 && t - seenAt < 60) { k++; unseen = -2.5; yaw = facing(at, v.eye); }
            } else { unseen = Math.min(unseen, 0) + (unseen > 0 ? -unseen : dt); seenAt = t; }
          }
        },
        draw: function (pen, t) {
          var p = [{ la: 0.1, ra: 0.1, turn: 0.0 }, { la: -0.3, ra: 0.2, turn: 0.9, twist: 0.4 }, { la: -1.2, ra: 0.1, turn: 0.2, twist: 0.2 },
                   { la: -1.5, ra: -1.5, lx: 0.1, rx: 0.1, lean: 0.12 }, { ra: -2.7, rx: 0.3, tilt: 0.2 }][k % 5];
          saltFigure(pen, frame(at, k ? yaw : Math.PI), p, '#fbfaf6');
          if (pen.near) for (var q = 0; q < 6; q++) pen.part(frame([at[0] + Math.sin(q * 2.1) * 1.5, at[1] + 0.12, at[2] + Math.cos(q * 1.7) * 1.4], q), 'box', [0, 0, 0], [0.7, 0.24, 0.6], '#ffffff');
        }
      };
    });

    /* People at their work, one kind to a job: x, y, z, the way they face,
       and what the job wants. */
    var HATSET = ['sunhat', 'bowler', 'boater', 'cap', 'bucket', 'beanie', 'akubra', 'tophat'];
    var CLOTHS = ['#c4281c', '#18b0a6', '#f2a62e', '#8a6ad8', '#2f6aa8', '#ee6a50', '#e8447a'];
    var JOBS = {
      // behind a market stall, crying their goods
      seller: function (pen, f, t, i, r, ctx) {
        var near = nearest(ctx, r), call = near.d < 26;
        person(pen, f, pose(M().idle(t, i), call ? M().wave(t, i % 2 ? 1 : -1) : M().talk(t, i, i % 2 ? 1 : -1), { hat: ['bowler', 'sunhat', 'tophat', 'boater', 'bowler'][i % 5], hatColour: ['#4a2e1e', '#e8d49a', '#1a1a1e', '#e8d49a', '#6a2a3a'][i % 5],
          kit: [{ k: i % 2 ? 'apron' : 'scarf', c: CLOTHS[i % 7] }], t: t }));
      },
      dj: function (pen, f, t, i, r) {
        var beat = Math.sin(t * 8);
        person(pen, f, pose(M().idle(t, 4), { nod: 0.14 * beat, bob: -0.05 * Math.abs(beat), la: -1.3, ra: -1.2 + 0.16 * beat, lx: -0.05, rx: 0.1, hat: function (p2, top) {
          p2.part(top, 'box', [0, 0.05, 0], [1.7, 0.22, 0.36], '#26364a'); p2.part(top, 'box', [0.86, -0.6, 0], [0.3, 0.8, 0.8], '#c4281c'); p2.part(top, 'box', [-0.86, -0.6, 0], [0.3, 0.8, 0.8], '#c4281c');
        } }));
        var g = child(f, [0.4, 3.1, 1.9], 0, t * 3.4, 0);
        pen.part(g, 'cyl', [0, 0, 0], [1.7, 0.10, 1.7], '#1a1a1e'); pen.part(g, 'box', [0.45, 0.07, 0], [0.5, 0.04, 0.12], '#fdfcf8'); pen.part(g, 'cyl', [0, 0.06, 0], [0.6, 0.06, 0.6], '#f2a62e');
        for (var k = 0; k < 4; k++) {
          var v = (t * 0.3 + k / 4) % 1, n = child(f, [Math.sin(k * 2 + v * 4) * 1.2, 5.6 + v * 6, 1 + v * 7], 0, v * 4, 0);
          pen.part(n, 'box', [0, 0, 0], [0.5, 0.36, 0.3], CLOTHS[(k + Math.floor(t * 0.3 + k / 4)) % 7], { m: 'neon', a: 1 - v });
          pen.part(n, 'box', [0.2, 0.6, 0], [0.09, 1.2, 0.09], '#26364a', { a: 1 - v });
        }
      },
      pianist: function (pen, f, t, i) {
        person(pen, f, pose({ sit: 'chair', seat: 1.7, aimL: [0.55 + 0.5 * Math.sin(t * 2.1), 1.05 + 0.12 * Math.abs(Math.sin(t * 9)), 1.7], aimR: [-0.55 + 0.5 * Math.sin(t * 1.7 + 1), 1.05 + 0.12 * Math.abs(Math.sin(t * 9 + 1.4)), 1.7],
          nod: 0.12 + 0.08 * Math.sin(t * 2.2), sway: 0.05 * Math.sin(t * 1.1), hat: 'bowler', kit: ['tie'] }));
        pen.part(f, 'cyl', [0, 0.85, 0], [1.7, 1.7, 1.7], '#fdfcf8');
      },
      clerk: function (pen, f, t, i, r, ctx) {
        var d = nearest(ctx, r).d;
        person(pen, f, pose(M().idle(t, 9), d < 16 ? pose(M().wave(t, -1), { nod: 0.2 }) : { la: -1.25, ra: -1.25, lx: -0.2, rx: -0.2 }, { hat: 'peaked', hatColour: '#1d3a5c', kit: ['tie'] }));
      },
      licker: function (pen, f, t, i, r, ctx) {
        // at it again, until somebody comes; then very interested in the ceiling
        var near = nearest(ctx, r), caught = near.d < 20;
        if (caught && !this.was) { snd(ctx, 'rr_ww_ahem', r, 0.8); }
        this.was = caught;
        var up = (Math.sin(t * 1.5) + 1) * 0.5;
        person(pen, caught ? child(f, [0, 0, 0], 0, 2.4, 0) : f, caught ? { nod: -0.35 + 0.05 * Math.sin(t), la: 0.4, ra: 0.4, lx: -0.25, rx: -0.25, sway: 0.03 * Math.sin(t * 2), hat: 'sunhat', kit: ['lanyard', 'backpack'] }
          : { lean: 0.22, nod: 0.25 - up * 0.45, la: -1.3, ra: -1.3, lx: 0.3, rx: 0.3, ll: 0.12, rl: -0.18, hat: 'sunhat', kit: ['lanyard', 'backpack'] });
        if (!caught) pen.part(f, 'box', [0, 4.35 + up * 0.7, 1.55], [0.4, 0.12, 0.7], '#f08fa8');
      },
      sleeper: function (pen, f, t) {
        // in the Mirror Suite, asleep on the ceiling
        var g = child(f, [0, 0, 0], Math.PI, 0, 0), b = Math.sin(t * 1.2) * 0.05;
        pen.part(g, 'rhead', [0, 0.9, 3.9], [1.46, 1.3, 1.28], M() ? M().SKIN : '#e8d9b8', { rx: -Math.PI / 2 });
        pen.part(g, 'rbox', [0, 0.75 + b, 0.2], [2.9, 1.2 + b, 5.6], '#f2a62e');
        pen.part(g, 'rbox', [0, 0.95 + b, 2.7], [3.0, 1.0, 0.9], '#fdfcf8');
        for (var k = 0; k < 3; k++) { var v = (t * 0.35 + k / 3) % 1; pen.part(child(g, [1.2 + v * 1.5, 1.6 + v * 3.4, 3.6], 0, 0, 0.2), 'box', [0, 0, 0], [0.5 + v * 0.5, 0.12, 0.12], '#58b4ea', { a: 1 - v }); }
      },
      waiting: function (pen, f, t) {
        // on the other platform, the right way up for him
        var g = child(f, [0, 0, 0], Math.PI, Math.PI, 0);
        person(pen, g, pose({ sit: 'chair', seat: 1.5, la: -0.9, ra: -0.9, nod: 0.1 + 0.05 * Math.sin(t * 0.7), turn: Math.sin(t * 0.31) * 0.7, hat: 'bowler', kit: ['scarf'] }));
        pen.part(g, 'rbox', [2.3, 0.8, 0.4], [0.8, 1.6, 2.2], '#7a4a2a'); pen.part(g, 'box', [2.3, 1.8, 0.4], [0.2, 0.3, 0.7], '#3a2414');
      },
      miner: function (pen, f, t) {
        var u = (t * 0.8) % 1, sw = u < 0.6 ? lerp(-0.6, -2.7, smooth(u / 0.6)) : lerp(-2.7, -0.6, smooth((u - 0.6) / 0.16));
        person(pen, f, { ra: sw, la: sw + 0.15, rx: -0.15, lx: -0.15, lean: 0.10 + (sw + 0.6) * -0.05, hat: 'hardhat', hold: function (p2, h) {
          p2.part(h, 'cyl', [0, 0.2, 1.1], [0.16, 2.8, 0.16], '#7a5236', { rx: Math.PI / 2 }); p2.part(h, 'box', [0, 0.2, 2.4], [0.24, 1.9, 0.3], '#5a6470', { m: 'metal' });
        } });
        if (u > 0.7 && u < 0.95) for (var k = 0; k < 5; k++) { var v = (u - 0.7) * 4; pen.part(child(f, [Math.sin(k * 2.2) * v * 1.6, 4 + Math.cos(k) * v * 1.4 - v * v * 3, 3.0 - v], v * 5, k, 0), 'box', [0, 0, 0], [0.4, 0.3, 0.4], k % 2 ? '#cfe6f4' : '#66a6dc'); }
      },
      gondolier: function (pen, f, t) {
        var s = Math.sin(t * 1.1);
        person(pen, child(f, [0, 0, 0], 0, -Math.PI / 2, s * 0.02), { aimR: [-0.6, 1.8 + s * 0.3, 1.0], aimL: [0.7, 1.0 + s * 0.2, 1.3], lean: 0.1 + s * 0.06, ll: 0.2, rl: -0.2, hat: 'boater', kit: [{ k: 'neckerchief', c: '#c4281c' }],
          hold: function (p2, h) { p2.part(h, 'cyl', [0, -0.8, 0.7], [0.16, 8.4, 0.16], '#7a5236', { rx: 0.35 }); } });
      },
      artist: function (pen, f, t) {
        var a = Math.sin(t * 2.3) * 0.5, b = Math.sin(t * 1.1) * 0.35;
        person(pen, f, { aimR: [-0.5 + a, 1.7 + b, 1.9], la: -0.9, lx: 0.1, nod: -0.05 + b * 0.2, turn: a * 0.3, sway: a * 0.05, hat: 'beret', kit: [{ k: 'apron', c: '#fdfcf8' }],
          hold: function (p2, h) { p2.part(h, 'box', [0, 0.1, 0.5], [0.12, 0.12, 1.0], '#7a5236'); p2.part(h, 'box', [0, 0.1, 1.05], [0.3, 0.2, 0.3], CLOTHS[Math.floor(t / 3) % 7]); },
          holdL: function (p2, h) { p2.part(h, 'cyl', [0, 0.1, 0.5], [1.3, 0.1, 1.1], '#d8b487'); for (var k = 0; k < 4; k++) p2.part(h, 'box', [Math.sin(k * 1.6) * 0.36, 0.2, 0.5 + Math.cos(k * 1.6) * 0.3], [0.24, 0.1, 0.24], CLOTHS[k]); } });
        for (var k = 0; k < 3; k++) { pen.part(f, 'cyl', [-2.0 - k * 0.9, 0.45, 0.8 + (k % 2) * 0.7], [0.8, 0.9, 0.8], CLOTHS[k + 1]); }
      },
      sewer: function (pen, f, t) {
        person(pen, f, { sit: 'chair', seat: 1.5, aimL: [0.5, 1.15, 1.8 + 0.12 * Math.sin(t * 6)], aimR: [-0.5, 1.15, 1.8 + 0.12 * Math.sin(t * 6 + 1)], nod: 0.34, hat: 'bandana', kit: ['apron'] });
        pen.part(f, 'cyl', [0, 0.75, 0], [1.6, 1.5, 1.6], '#7a5236');
        var g = child(f, [0, 2.8, 2.0], 0, 0, 0);
        pen.part(g, 'box', [0.9, 0.9, 0], [0.5, 1.8, 0.6], '#26364a'); pen.part(g, 'box', [0.1, 1.6, 0], [2.0, 0.5, 0.6], '#26364a');
        pen.part(g, 'box', [-0.8, 0.9 + 0.35 * Math.abs(Math.sin(t * 14)), 0], [0.12, 1.1, 0.12], '#d8dde2', { m: 'metal' });
        pen.part(g, 'cyl', [1.3, 1.2, 0], [1.2, 0.24, 1.2], '#e8b23a', { rz: Math.PI / 2, rx: t * 6, m: 'metal' });
        pen.part(g, 'box', [-0.6, 0.12, 1.4], [2.4, 0.12, 2.6], '#d8362a');
      },
      raker: function (pen, f, t, i) {
        var cyc = (t * 0.55 + i * 0.37) % 1, pull = cyc < 0.6 ? smooth(cyc / 0.6) : 1 - smooth((cyc - 0.6) / 0.4), z = 2.4 - pull * 1.3;
        person(pen, f, { aimR: [-0.35, 1.2, z], aimL: [0.4, 0.7, z + 0.6], lean: 0.24 - pull * 0.16, ll: -0.2, rl: 0.25, hat: ['sunhat', 'bucket'][i % 2], kit: [{ k: 'neckerchief', c: CLOTHS[i % 7] }] });
        pen.rod(point(f, [0, 3.1, 1.2 - pull]), point(f, [0, 0.35, 6.2 - pull * 2.2]), 0.16, '#8a5a34', null, 'box');
        pen.part(f, 'box', [0, 0.35, 6.2 - pull * 2.2], [2.4, 0.5, 0.2], '#7a5236');
        pen.part(f, 'box', [0, 0.25, 5.6 - pull * 2.2], [2.2, 0.4, 0.9], '#ffffff');
      },
      camper: function (pen, f, t) {
        pen.part(f, 'box', [0, 1.0, 0], [2.4, 0.2, 2.2], '#18b0a6'); pen.part(f, 'box', [0, 2.0, -1.2], [2.4, 2.2, 0.2], '#18b0a6', { rx: -0.3 });
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.2, 0.8, 0], [0.16, 1.7, 2.4], '#7a5236', { rx: 0.4 });
        person(pen, f, pose({ sit: 'chair', seat: 1.1, lean: -0.25 }, M().sip(t, 3, -1), { hat: 'akubra', hold: 'mug', kit: ['sunnies'] }));
      },
      photographer: function (pen, f, t, i, r) {
        // flat on the ground for the angle, waving somebody left, right, left
        var g = child(f, [0, 0.55, 0], Math.PI / 2, 0, 0), s = Math.sin(t * 1.4);
        person(pen, child(g, [0, -3.0, 0], 0, 0, 0), { nod: -1.25, aimR: [-0.3, 3.4, 0.4], aimL: s > 0.2 ? [1.7, 3.3, 0.6] : [0.4, 3.4, 0.5], ll: 0.05, rl: -0.05, hat: 'cap', backwards: true, hold: 'camera' });
      },
      tiny: function (pen, f, t) {
        // on the end of its nose, arms out, being enormous
        person(pen, f, pose(M().idle(t, 2), { scale: 0.42, la: -1.4 + 0.2 * Math.sin(t * 3), ra: -1.4 - 0.2 * Math.sin(t * 3), lx: 1.3, rx: 1.3, sway: 0.12 * Math.sin(t * 2.2), hat: 'sunhat', kit: ['scarf'] }));
      },
      keeper: function (pen, f, t, i, r, ctx) {
        // watering cacti that have not asked for it
        person(pen, f, { aimR: [-0.6, 1.4 + 0.1 * Math.sin(t), 1.7], la: 0.2, nod: 0.24, hat: 'akubra', kit: ['vest', 'neckerchief'].slice(1), hold: function (p2, h) {
          p2.part(h, 'cyl', [0, -0.3, 0.4], [0.9, 0.9, 0.9], '#18b0a6'); p2.part(h, 'cyl', [0, 0.1, 1.3], [0.16, 1.3, 0.16], '#18b0a6', { rx: 1.0 });
          for (var k = 0; k < 4; k++) { var v = (t * 1.6 + k / 4) % 1; p2.part(h, 'box', [0, 0.4 - v * v * 3.2, 1.9 + v * 1.0], [0.1, 0.22, 0.1], '#58b4ea', { a: 0.8 }); }
        } });
      },
      bellhop: function (pen, f, t, i, r, ctx) {
        var d = nearest(ctx, r).d;
        person(pen, f, pose(M().idle(t, 9), d < 14 ? { ra: -2.55, rx: 0.32, nod: 0.05 } : { la: 0.25, ra: 0.25 }, { kit: ['tie', { k: 'armband', c: '#e8b23a' }], hat: function (p2, top) {
          p2.part(top, 'cyl', [0, 0.25, 0], [1.15, 0.7, 1.15], '#c4281c'); p2.part(top, 'cyl', [0, 0.0, 0], [1.2, 0.2, 1.2], '#e8b23a');
        } }));
        pen.part(f, 'rbox', [1.9, 1.0, 0.3], [0.9, 2.0, 2.6], '#3a6a5a'); pen.part(f, 'rbox', [1.9, 2.7, 0.3], [0.8, 1.3, 1.9], '#c4281c');
      },
      captain: function (pen, f, t, i, r, ctx) {
        var s = Math.sin(t * 0.5) * 0.5;
        person(pen, f, { aimL: [0.7 + s * 0.4, 1.7 + s * 0.5, 1.7], aimR: [-0.7 + s * 0.4, 1.7 - s * 0.5, 1.7], lean: 0.05, turn: s * 0.5, ll: 0.06, rl: -0.06, hat: function (p2, top) {
          p2.part(top, 'box', [0, 0.25, 0], [2.5, 0.8, 0.6], '#1d3a5c'); p2.part(top, 'box', [0, 0.75, 0], [1.6, 0.6, 0.6], '#1d3a5c'); p2.part(top, 'box', [0, 0.4, 0.33], [0.5, 0.5, 0.1], '#e8b23a');
        }, kit: [{ k: 'scarf', c: '#c4281c' }] });
        pen.part(f, 'box', [0.0, 3.6, -0.72], [1.9, 2.4, 0.2], '#1d3a5c'); pen.part(f, 'box', [0, 1.9, -0.8], [1.7, 1.9, 0.16], '#1d3a5c', { rx: 0.1 + Math.sin(t * 2) * 0.05 });
      },
      suns: function (pen, f, t, i, r) {
        // flat out on a lounger, head on the raised end
        var k = Math.round(r[4] || 0), g = child(f, [0, 0.55, -1.2], -1.36, 0, 0);
        person(pen, child(g, [0, -2.3, 0], 0, 0, 0), { la: k % 2 ? -2.7 : 0.1, ra: k % 3 ? 0.1 : -2.7, lx: 0.2, rx: 0.2, ll: 0.02, rl: -0.03, bob: 0.02 * Math.sin(t * 1.1), hat: ['sunhat', null, 'bucket'][k % 3], kit: ['sunnies'] });
      },
      // standing about: waiting for something, drinking tea, looking at the view
      waits: function (pen, f, t, i, r, ctx) {
        var k = r[4] || 0, o = [
          function () { return pose(M().idle(t, i), { hat: HATSET[i % 8], kit: [{ k: 'satchel' }] }); },
          function () { return pose(M().idle(t, i), M().sip(t, i, -1), { hold: 'mug', hat: HATSET[(i + 3) % 8], kit: [{ k: 'scarf', c: CLOTHS[i % 7] }] }); },
          function () { return pose(M().idle(t, i), M().talk(t, i, i % 2 ? 1 : -1), { hat: HATSET[(i + 5) % 8], kit: [{ k: 'neckerchief', c: CLOTHS[i % 7] }] }); },
          function () { return pose({ sit: 'chair', seat: r[5] || 1.5, la: -0.8, ra: -0.8, nod: 0.28, turn: Math.sin(t * 0.3 + i) * 0.4 }, { hat: HATSET[(i + 1) % 8], kit: [{ k: 'scarf', c: CLOTHS[(i + 2) % 7] }] }); },
          function () { return pose(M().idle(t, i), { aimR: [-0.35, 2.55, 0.95], aimL: [0.35, 2.55, 0.95], nod: -0.05, turn: Math.sin(t * 0.5 + i) * 0.4, hold: 'binoculars', hat: 'cap', kit: ['backpack'] }); },
          function () { return pose(M().cheer(t, i), { hat: HATSET[(i + 2) % 8], hold: 'flag', holdColour: CLOTHS[i % 2 ? 0 : 4], t: t, seed: i }); }];
        person(pen, f, o[k % 6]());
      }
    };
    Rigs.register('ww_people', function (spec, ctx) {
      var rows = spec.list || [], live = rows.map(function () { return {}; });
      return {
        radius: 1e5,
        draw: function (pen, t) {
          if (!M()) return;
          for (var i = 0; i < rows.length; i++) {
            var r = rows[i], d = pen.away(r), job = JOBS[r[3]];
            if (d > 240 || !job || !seen(r, 6)) continue;
            pen.near = d < 90;
            job.call(live[i], pen, frame([r[0], r[1], r[2]], r[4] || 0), t, i, r.slice(0, 3).concat(r.slice(5 - 1)), ctx);
          }
          pen.near = true;
        }
      };
    });

    /* The two in the Weather House, on their beam: a parasol out in front
       while the wind means to stay, an umbrella when it does not. */
    Rigs.register('ww_weatherfolk', function (spec) {
      var at = spec.p, a = 0;
      return {
        radius: 30,
        update: function (dt) { a = Rigs.approach(a, Wind.warn ? 1 : 0, 1.6, dt); },
        draw: function (pen, t) {
          var g = child(frame([at[0], at[1] + 0.5, at[2]], 0), [0, 0, 0], 0, (a - 0.5) * 1.5, 0);
          pen.part(g, 'box', [0, 0.1, 0], [15.0, 0.4, 1.0], '#7a5236');
          for (var s = -1; s <= 1; s += 2) {
            var f = child(g, [s * 6.4, 0.3, 0.4], 0, -(a - 0.5) * 1.5, 0), out = s < 0 ? a : 1 - a;
            pen.part(f, 'cyl', [0, 0, 0], [2.6, 0.24, 2.6], '#4a9a4e');
            if (M()) {
              person(pen, child(f, [0, 0.1, 0], 0, 0, 0), { la: 0.1, aimR: [-0.9, 2.2, 0.9], sway: 0.03 * Math.sin(t * 2 + s), hat: s < 0 ? 'bowler' : 'sunhat', kit: [{ k: 'scarf', c: s < 0 ? '#2f6aa8' : '#f2a62e' }],
                hold: (function (side) { return function (p2, h) {
                  p2.part(h, 'cyl', [0, 1.6, 0], [0.12, 4.4, 0.12], '#4a2e1e');
                  p2.part(h, 'cone', [0, 3.9, 0], [4.8, 1.3, 4.8], side < 0 ? '#26364a' : '#ee6a50'); p2.part(h, 'cone', [0, 4.2, 0], [3.0, 1.0, 3.0], side < 0 ? '#3a5070' : '#ffe9b8');
                }; })(s) });
            }
            if (out > 0.6 && s < 0) for (var k = 0; k < 4; k++) { var v = (t * 1.4 + k / 4) % 1; pen.part(f, 'box', [Math.sin(k * 1.9) * 2.6, 7.6 - v * 7.4, Math.cos(k * 2.3) * 2.0], [0.08, 0.5, 0.08], '#58b4ea', { a: 0.7 }); }
          }
        }
      };
    });

    // ------------------------------------------------------ odds and ends
    many('ww_cogs', 90, function (pen, r, t, d, i) {
      var w = r[3], f = child(frame([r[0], r[1], r[2]], 0), [0, 0, 0], 0, 0, (i % 2 ? 1.6 : -1) * t * 0.5), n = Math.round(w * 3);
      pen.part(f, 'cyl', [0, 0, 0], [w * 1.7, 0.5, w * 1.7], '#c8963a', { rx: Math.PI / 2, m: 'metal' });
      pen.part(f, 'cyl', [0, 0, 0.2], [w * 0.6, 0.5, w * 0.6], '#7a5236', { rx: Math.PI / 2 });
      for (var k = 0; k < n; k++) pen.part(child(f, [0, 0, 0], 0, 0, k / n * TAU), 'box', [0, w * 0.92, 0], [w * 0.22, w * 0.24, 0.46], '#c8963a', { m: 'metal' });
    });
    Rigs.register('ww_bell', function (spec, ctx) {
      var at = spec.p, rung = -99;
      return {
        radius: 30,
        event: function (kind, msg) { if (kind === 'whistle' && msg && msg.i === 1) { rung = Rigs.clock(); snd(ctx, 'rr_ww_bell', at, 1); } },
        draw: function (pen, t) {
          var on = Math.max(clamp(1 - (t - rung) / 7, 0, 1), Wind.warn ? 0.35 : 0.06), a = Math.sin(t * 3.2) * 0.85 * on;
          var f = child(frame(at, 0), [0, 0, 0], a, 0, 0);
          pen.part(f, 'box', [0, 0, 0], [6.0, 0.7, 0.8], '#7a5236');
          pen.part(f, 'cyl', [0, -1.2, 0], [1.7, 1.2, 1.7], '#c8963a', { m: 'metal' });
          pen.part(f, 'cyl', [0, -2.6, 0], [2.6, 1.8, 2.6], '#c8963a', { m: 'metal' });
          pen.part(f, 'cyl', [0, -3.6, 0], [3.4, 0.5, 3.4], '#e8b23a', { m: 'metal' });
          pen.part(child(f, [0, -2.2, 0], -a * 1.4, 0, 0), 'cyl', [0, -1.0, 0], [0.5, 2.0, 0.5], '#5a4632');
        }
      };
    });
    many('ww_smokes', 420, function (pen, r, t, d, i) {
      for (var k = 0; k < 6; k++) {
        var u = (t * 0.22 + k / 6 + i * 0.3) % 1, w = 0.9 + u * 3.4;
        var f = frame([r[0] + Math.sin(Wind.shown) * u * u * 16, r[1] + u * 9 * (1 - u * 0.35), r[2] + Math.cos(Wind.shown) * u * u * 16], u * 3 + k);
        pen.part(f, 'box', [0, 0, 0], [w, w * 0.8, w], '#f4f0ea', { a: 0.55 * (1 - u) });
      }
    });
    many('ww_looms', 100, function (pen, r, t, d, i) {
      var f = frame([r[0], r[1], r[2]], Math.PI / 2), beat = Math.sin(t * 2.6), rise = (t * 0.03) % 1;
      for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 4.0, 3.6, 0], [0.5, 7.2, 0.6], '#7a5236'); pen.part(f, 'box', [s * 4.0, 0.3, 0], [0.6, 0.6, 4.4], '#7a5236'); }
      pen.part(f, 'cyl', [0, 7.0, 0], [0.7, 8.6, 0.7], '#a87a4c', { rz: Math.PI / 2 }); pen.part(f, 'cyl', [0, 1.1, 0], [0.9, 8.4, 0.9], '#a87a4c', { rz: Math.PI / 2, rx: t * 0.05 });
      for (var k = 0; k < 15; k++) pen.part(f, 'box', [-3.3 + k * 0.47, 5.2, 0.12 * (k % 2 ? 1 : -1) * beat], [0.07, 3.6, 0.07], '#fdf6e2');
      pen.part(f, 'box', [0, 2.4, 0], [6.8, 2.1 + rise * 0.4, 0.14], '#fdfcf8', { dec: 'ww_rug3' }); pen.part(f, 'box', [0, 2.4, -0.1], [6.8, 2.1 + rise * 0.4, 0.1], '#c4281c');
      pen.part(f, 'box', [0, 3.8 + 0.4 * Math.abs(beat), 0.3], [7.4, 0.3, 0.3], '#d8b487');
      pen.part(f, 'box', [3.4 * Math.sin(t * 2.6 + 0.6), 3.6, 0.35], [1.3, 0.3, 0.3], '#18b0a6');
      if (M()) person(pen, child(f, [0, 0, 3.2], 0, Math.PI, 0), { sit: 'chair', seat: 1.5, aimL: [0.9 + beat * 0.7, 1.4, 1.8], aimR: [-0.9 + beat * 0.7, 1.4, 1.8], nod: 0.2, turn: beat * 0.2, hat: 'bowler', hatColour: '#4a2e1e', kit: [{ k: 'scarf', c: '#e8447a' }] });
      pen.part(f, 'box', [0, 0.75, 3.2], [2.4, 1.5, 1.4], '#7a5236');
    });
    many('ww_aerials', 900, function (pen, r, t) {
      var on = (t % 1.6) < 0.8, f = frame([r[0], r[1], r[2]], 0);
      pen.part(f, 'box', [0, 0.6, 0], [1.3, 1.3, 1.3], on ? '#ff3a2a' : '#5a1410', { m: on ? 'neon' : undefined });
      for (var k = 0; k < 3; k++) { var u = (t * 0.6 + k / 3) % 1; pen.part(f, 'torus', [0, 0.6, 0], [2 + u * 15, 0.8, 2 + u * 15], '#fdfcf8', { a: 0.5 * (1 - u), m: 'neon' }); }
    });
    many('ww_globes', 90, function (pen, r, t, d, i) {
      var f = child(frame([r[0], r[1], r[2]], 0), [0, 0, 0], 0.4, 0, 0), g = child(f, [0, 0, 0], 0, t * 0.5, 0), w = r[3];
      pen.part(g, 'sph', [0, 0, 0], [w, w, w], '#fdfcf8');
      for (var k = 0; k < 6; k++) pen.part(child(g, [0, 0, 0], (k % 3 - 1) * 0.6, k * 1.05, 0), 'box', [0, 0, w * 0.46], [w * 0.34, w * 0.3, w * 0.12], k % 2 ? '#f08fa8' : '#58b4ea');
      pen.part(f, 'torus', [0, 0, 0], [w * 1.3, w * 0.7, w * 1.3], '#e8b23a', { rz: Math.PI / 2, m: 'metal' });
    });
    many('ww_helms', 160, function (pen, r, t) {
      var f = child(frame([r[0], r[1], r[2]], -Math.PI / 2), [0, 0, 0], 0, 0, Math.sin(t * 0.5) * 0.8 + Wind.shown);
      pen.part(f, 'torus', [0, 0, 0], [3.4, 1.4, 3.4], '#7a5236', { rx: Math.PI / 2 });
      for (var k = 0; k < 4; k++) pen.part(f, 'box', [0, 0, 0], [0.3, 4.6, 0.3], '#a87a4c', { rz: k * Math.PI / 4 });
      pen.part(f, 'cyl', [0, 0, 0.1], [0.9, 0.6, 0.9], '#e8b23a', { rx: Math.PI / 2, m: 'metal' });
    });
    many('ww_hands', 420, function (pen, r, t) {
      // x, y, z, facing, how long: the time, wherever the watcher is
      var now = new Date(t * 1000), m = now.getMinutes() + now.getSeconds() / 60, h = (now.getHours() % 12) + m / 60, f = child(frame([r[0], r[1], r[2]], r[3]), [0, 0, 0.12], 0, 0, 0);
      pen.part(child(f, [0, 0, 0], 0, 0, -h / 12 * TAU), 'box', [0, r[4] * 0.28, 0.05], [r[4] * 0.13, r[4] * 0.62, 0.08], '#1d3a5c');
      pen.part(child(f, [0, 0, 0], 0, 0, -m / 60 * TAU), 'box', [0, r[4] * 0.42, 0.12], [r[4] * 0.08, r[4] * 0.92, 0.08], '#1d3a5c');
      pen.part(f, 'box', [0, 0, 0.18], [r[4] * 0.16, r[4] * 0.16, 0.1], '#c4281c');
    });
    many('ww_signals', 300, function (pen, r, t) {
      var f = frame([r[0], r[1], r[2]], 0), on = (t % 2) < 1;
      pen.part(f, 'box', [0, 0, 0], [2.2, 4.4, 1.2], '#26364a');
      pen.part(f, 'cyl', [0, 1.1, 0.65], [1.4, 0.2, 1.4], on ? '#ff4a3a' : '#5a1a14', { rx: Math.PI / 2, m: on ? 'neon' : undefined });
      pen.part(f, 'cyl', [0, -1.1, 0.65], [1.4, 0.2, 1.4], '#1c3a24', { rx: Math.PI / 2 });
    });
    many('ww_hooks', 300, function (pen, r, t) {
      var a = Math.sin(t * 0.8) * (0.05 + Wind.gust * 0.07), f = child(frame([r[0], r[1], r[2]], 0), [0, 0, 0], a, 0, Math.sin(t * 0.63) * 0.04);
      pen.part(f, 'box', [0, -2.4, 0], [0.2, 4.8, 0.2], '#26364a');
      pen.part(f, 'box', [0, -5.0, 0], [1.0, 1.0, 0.8], '#f2c230');
      pen.part(f, 'cyl', [0, -7.6, 0], [4.6, 0.7, 4.6], '#a8552e', { rx: Math.PI / 2, m: 'metal' }); pen.part(f, 'cyl', [0, -7.6, 0], [3.6, 0.8, 3.6], '#5a2c1a', { rx: Math.PI / 2 });
      for (var k = 0; k < 4; k++) pen.part(f, 'box', [0, -7.6, 0], [3.9, 0.3, 0.9], '#a8552e', { rz: k * Math.PI / 4 });
    });
    many('ww_beacons', 900, function (pen, r, t, d, i) {
      var f = child(frame([r[0], r[1], r[2]], 0), [0, 0, 0], 0, t * 1.1 + i, 0);
      pen.part(f, 'box', [0, 0, 0], [2.0, 2.6, 2.0], '#fff3c0', { m: 'neon' });
      for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [0, 0, s * 24], [2.4, 1.6, 44], '#fff3c0', { m: 'neon', a: 0.10 });
    });
    many('ww_scales', 110, function (pen, r, t) {
      var a = Math.sin(t * 0.8) * 0.16, f = child(frame([r[0], r[1], r[2]], 0), [0, 0, 0], 0, 0, a);
      pen.part(f, 'box', [0, 0, 0], [13, 0.5, 0.6], '#c8963a', { m: 'metal' }); pen.part(f, 'box', [0, 0.6, 0], [1.2, 1.4, 1.0], '#e8b23a', { m: 'metal' });
      for (var s = -1; s <= 1; s += 2) {
        var p = point(f, [s * 6.2, 0, 0]), g = frame(p, 0);
        for (var k = 0; k < 4; k++) pen.rod(p, [p[0] + Math.sin(k * Math.PI / 2 + 0.78) * 1.9, p[1] - 4.6, p[2] + Math.cos(k * Math.PI / 2 + 0.78) * 1.9], 0.08, '#c8963a', null, 'box');
        pen.part(g, 'cyl', [0, -4.7, 0], [4.6, 0.4, 4.6], '#c8963a', { m: 'metal' });
        if (s < 0) { pen.part(g, 'cone', [0, -3.4, 0], [3.8, 2.4, 3.8], '#ffffff'); } else { pen.part(g, 'box', [0, -4.0, 0], [1.2, 1.2, 1.2], '#26364a', { m: 'metal' }); pen.part(g, 'box', [0.9, -4.2, 0.7], [0.8, 0.8, 0.8], '#26364a', { m: 'metal' }); }
      }
    });
    many('ww_hungsails', 120, function (pen, r, t, d, i) {
      var f = child(frame([r[0], r[1], r[2]], 0), [0, 0, 0], Math.sin(t * 0.7 + i) * 0.03, 0, 0);
      pen.part(f, 'box', [0, 0, 0], [7.6, 0.4, 0.4], '#7a5236');
      cloth(pen, f, 'ww_sail', [0, -3.6, 0.2], [7.0, 7.0, 0.8 + 0.2 * Math.sin(t + i)], r[3]);
    });
    many('ww_candles', 90, function (pen, r, t) {
      for (var k = 0; k < 5; k++) {
        var f = frame([r[0] - 2 + k, r[1], r[2] + 0.5], 0), h = 0.7 + (k % 3) * 0.3;
        pen.part(f, 'box', [0, h / 2, 0], [0.26, h, 0.26], '#fdf6e2');
        pen.part(f, 'box', [0, h + 0.22, 0], [0.16, 0.36 + 0.08 * Math.sin(t * 11 + k), 0.16], '#ffc04a', { m: 'neon' });
      }
    });
    many('ww_ducks', 60, function (pen, r, t, d, i, live, ctx) {
      var n = nearest(ctx, r);
      if (n.d < 5 && !live.q) { live.q = 1; live.at = t; snd(ctx, 'rr_ww_quack', r, 0.9); }
      if (n.d > 9) live.q = 0;
      var hop = live.at && t - live.at < 0.6 ? Math.sin((t - live.at) / 0.6 * Math.PI) * 1.2 : 0;
      var f = child(frame([r[0] + Math.sin(t * 0.3) * 2.4, r[1] + 0.2 + Math.sin(t * 1.9) * 0.08 + hop, r[2] + Math.cos(t * 0.23) * 1.8], t * 0.25), [0, 0, 0], 0, 0, Math.sin(t * 1.6) * 0.08);
      pen.part(f, 'box', [0, 0.4, 0], [1.2, 0.9, 1.8], '#ffd01e'); pen.part(f, 'box', [0, 0.75, -1.0], [0.8, 0.5, 0.5], '#ffd01e', { rx: 0.4 });
      pen.part(f, 'box', [0, 1.35, 0.55], [1.0, 1.0, 1.0], '#ffd01e'); pen.part(f, 'box', [0, 1.22, 1.2], [0.7, 0.24, 0.5], '#ee7a1e');
      for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.51, 1.55, 0.72], [0.06, 0.22, 0.22], '#1a1a1e');
    });
    many('ww_deskbells', 60, function (pen, r, t, d, i, live, ctx) {
      var n = nearest(ctx, r).d < 5;
      if (n && !live.on) { live.at = t; snd(ctx, 'rr_ww_tinkle', r, 0.9); }
      live.on = n;
      var k = live.at ? clamp(1 - (t - live.at) * 3, 0, 1) : 0;
      pen.part(frame([r[0], r[1], r[2]], 0), 'hemi', [0, 0.3 - k * 0.12, 0], [1.1, 0.7, 1.1], '#e8b23a', { m: 'metal' });
      pen.part(frame([r[0], r[1], r[2]], 0), 'box', [0, 0.74 - k * 0.2, 0], [0.2, 0.2, 0.2], '#c8963a', { m: 'metal' });
    });
    many('ww_sculptures', 120, function (pen, r, t) {
      // a swan of salt, being worn away by the draught, one lick at a time
      var f = frame([r[0], r[1], r[2]], t * 0.12), W = '#ffffff';
      pen.part(f, 'box', [0, 1.0, 0], [2.0, 1.5, 3.2], W); pen.part(f, 'box', [0, 1.7, -1.7], [1.2, 1.0, 1.0], W, { rx: 0.5 });
      pen.part(f, 'box', [0, 2.2, 1.6], [0.6, 2.0, 0.6], W, { rx: 0.35 }); pen.part(f, 'box', [0, 3.6, 1.6], [0.55, 1.6, 0.55], W, { rx: -0.3 });
      pen.part(f, 'box', [0, 4.4, 1.9], [0.7, 0.7, 1.0], W); pen.part(f, 'box', [0, 4.3, 2.6], [0.4, 0.3, 0.6], '#f2a62e');
      for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.15, 1.7, -0.3], [0.3, 1.6, 2.6], W, { rz: -s * 0.4 });
    });
    many('ww_steams', 110, function (pen, r, t, d, i) {
      for (var k = 0; k < 7; k++) {
        var u = (t * 0.16 + k / 7 + i * 0.21) % 1, a = k * 2.4 + i, w = 1.4 + u * 2.6;
        pen.part(frame([r[0] + Math.sin(a) * r[3], r[1] + u * 7, r[2] + Math.cos(a * 1.3) * r[3] * 0.8], a + u), 'box', [0, 0, 0], [w, w * 0.7, w], '#ffffff', { a: 0.20 * Math.sin(u * Math.PI) });
      }
    });
    many('ww_glitters', 150, function (pen, r, t, d, i) {
      for (var k = 0; k < 9; k++) {
        var on = (t * 0.7 + h1(k * 3 + i)) % 1;
        if (on > 0.22) continue;
        var e = Math.floor(t * 0.7 + h1(k * 3 + i)), s = Math.sin(on / 0.22 * Math.PI) * 0.7;
        var f = frame([r[0] + (h1(e + k * 7) - 0.5) * 8, r[1] + (h1(e + k * 11) - 0.5) * 9, r[2] + (h1(e + k * 5) - 0.5) * 8], 0.6);
        pen.part(f, 'box', [0, 0, 0], [s * 1.4, s * 0.2, s * 0.2], '#ffffff', { m: 'neon' }); pen.part(f, 'box', [0, 0, 0], [s * 0.2, s * 1.4, s * 0.2], '#ffffff', { m: 'neon' });
      }
    });
    /* Daylight down through a thin place: x, y, z of the roof, the floor. */
    many('ww_shafts', 170, function (pen, r, t, d, i) {
      var h = r[1] - r[3], f = frame([r[0], (r[1] + r[3]) / 2, r[2]], 0);
      pen.part(f, 'box', [0, 0, 0], [5.4, h, 4.8], '#eafaff', { a: 0.10, m: 'neon' }); pen.part(f, 'box', [0, 0, 0], [3.4, h, 3.0], '#eafaff', { a: 0.10, m: 'neon' });
      if (d < 70) for (var k = 0; k < 8; k++) { var u = (t * 0.05 + k / 8) % 1; pen.part(f, 'box', [Math.sin(k * 2.2 + t * 0.2) * 2, (u - 0.5) * h, Math.cos(k * 1.6 + t * 0.17) * 1.8], [0.12, 0.12, 0.12], '#ffffff', { m: 'neon', a: 0.8 }); }
    });
    many('ww_brines', 200, function (pen, r, t) {
      // light running along the canal: x0, y, z, x1, width
      for (var k = 0; k < 26; k++) {
        var u = (t * 0.035 + h1(k * 2.3)) % 1, x = lerp(r[0], r[3], u);
        if (Math.abs(x - (pen.eye ? pen.eye[0] : x)) > 90) continue;
        pen.part(frame([x, r[1] + 0.02, r[2] + (h1(k) - 0.5) * r[4] * 0.8], 0), 'box', [0, 0, 0], [2.2 + h1(k * 5) * 2, 0.05, 0.16], '#eaffff', { m: 'neon', a: 0.8 });
      }
    });
    many('ww_bottles', 70, function (pen, r, t) {
      for (var k = 0; k < 7; k++) {
        var e = Math.floor(t * 0.4 + k * 0.37), a = Math.sin(t * 34) * (Math.sin(t * 0.4 * TAU + k) > 0.6 ? 0.2 : 0), x = (h1(e + k * 9) - 0.5) * r[3], y = Math.floor(h1(e + k * 4) * 4) * 2.6 - 3.0;
        var f = child(frame([r[0] + x, r[1] + y, r[2]], 0), [0, 0, 0], 0, 0, a);
        for (var q = 0; q < 3; q++) pen.part(f, 'box', [Math.sin(t * 7 + q * 2) * 0.3, -0.2 + q * 0.3, Math.cos(t * 7 + q * 2) * 0.3], [0.18, 0.10, 0.18], '#ffffff', { m: 'neon', a: 0.9 });
      }
    });
    many('ww_tornados', 90, function (pen, r, t) {
      var n = 13, h = r[3];
      for (var k = 0; k < n; k++) {
        var u = k / (n - 1), w = 0.35 + u * u * 3.4, x = Math.sin(t * 1.7 + u * 3) * 0.35 * u, z = Math.cos(t * 1.4 + u * 3) * 0.35 * u;
        pen.part(child(frame([r[0] + x, r[1] + 0.2 + u * h, r[2] + z], 0), [0, 0, 0], 0.08, t * (9 - u * 4) + k, 0), 'box', [0, 0, 0], [w, h / n * 0.8, w * 0.72], k % 3 ? '#8aa4b8' : '#b8ccd8', { a: 0.62 });
      }
      // a very small cow; a very small house
      var a = t * 3.1, f = child(frame([r[0] + Math.sin(a) * 1.7, r[1] + 3.1 + Math.sin(t) * 0.8, r[2] + Math.cos(a) * 1.7], a), [0, 0, 0], t * 2, 0, t);
      pen.part(f, 'box', [0, 0, 0], [0.4, 0.4, 0.8], '#fdfcf8'); pen.part(f, 'box', [0, 0.12, 0.52], [0.3, 0.3, 0.32], '#26364a'); pen.part(f, 'box', [0.05, 0.05, -0.1], [0.42, 0.3, 0.3], '#26364a');
      for (k = 0; k < 4; k++) pen.part(f, 'box', [(k % 2 - 0.5) * 0.26, -0.3, (k < 2 ? 0.28 : -0.28)], [0.1, 0.3, 0.1], '#fdfcf8');
      var g = child(frame([r[0] - Math.sin(a) * 1.4, r[1] + 1.7 + Math.cos(t * 0.8) * 0.5, r[2] - Math.cos(a) * 1.4], -a), [0, 0, 0], 0, 0, t * 1.3);
      pen.part(g, 'box', [0, 0, 0], [0.6, 0.5, 0.6], '#c4281c'); pen.part(g, 'box', [0, 0.36, 0], [0.7, 0.24, 0.7], '#7a5236');
    });

    // ------------------------------------------------------------- beasts
    var Fn = global.Fauna;
    if (Fn && Fn.QUAD && !Fn.QUAD.ww_vicuna) {
      Fn.QUAD.ww_vicuna = Object.assign({}, Fn.QUAD.goat, {
        k: [1.0, 1.14], walk: 2.6, trot: 6.4, run: 14, flee: 15, alert: 32, body: [1.55, 1.65, 2.9], bodyY: 3.5, legTop: 3.0, legX: 0.44, frontZ: 1.0, hindZ: -1.0, legW: 0.26, hoof: 0.18,
        neck: { at: [0, 0.45, 1.15], len: 2.3, w: 0.62, tilt: 0.24 }, head: { len: 1.15, w: 0.58, h: 0.66 }, ears: 'up', earLen: 0.62, tail: 'flag', beard: false,
        coats: ['#d8955a', '#c8844a', '#e0a46a', '#cf8e55'], decal: 'ww_vicuna', horns: null, call: null, graze: 0.5, lie: 0.16
      });
    }
    /* One animal to a plate of crust (the steps between them are for people). */
    Rigs.register('ww_vicunas', function (spec, ctx) {
      var rows = spec.list || [];
      if (!Fn || !rows.length) return { radius: 1, draw: function () {} };
      var cx = 0, cz = 0;
      rows.forEach(function (r) { cx += r[0] / rows.length; cz += r[2] / rows.length; });
      var herd = Fn.Herd({ p: [cx, 0, cz], seed: 5 }, ctx, { kinds: rows.map(function (r, i) { return i === 2 ? 'goat' : 'ww_vicuna'; }), n: rows.length,
        anchors: rows.map(function (r) { return [r[0], r[2]]; }), ys: rows.map(function (r) { return r[1]; }), roam: 5, margin: 0,
        area: [cx - 400, cx + 400, cz - 400, cz + 400] });
      var drawn = herd.draw;
      herd.draw = function (pen, t, c) { if (!pen.eye || pen.eye[1] > -1.5) drawn(pen, t, c); };
      herd.radius = 1e5; herd.blocks = true;
      return herd;
    });
    /* Flamingos in the rose lagoon: x, z, how many, how far they wade. */
    Rigs.register('ww_flamingos', function (spec, ctx) {
      var rows = spec.list || [];
      var flocks = !Fn ? [] : rows.map(function (r, i) {
        return Fn.Flock({ p: [r[0], 0, r[1]], seed: i * 9 }, ctx, { kind: 'flamingo', n: r[2], area: [r[0] - r[3], r[0] + r[3], r[1] - r[3], r[1] + r[3]], y: 0.02, alt: 20, r: 26, shy: 11 });
      });
      return {
        radius: 1e5,
        update: function (dt, t, c) { flocks.forEach(function (f) { if (f.update) f.update(dt, t, c || ctx); }); },
        blocks: true,
        draw: function (pen, t) { flocks.forEach(function (f, i) { var at = [rows[i][0], 0, rows[i][1]]; if (pen.away(at) < 260 && seen(at, 30)) f.draw(pen, t, ctx); }); }
      };
    });
    Rigs.register('ww_gulls', function (spec, ctx) {
      var rows = spec.list || [];
      var flocks = !Fn ? [] : rows.map(function (r, i) {
        return Fn.Flock({ p: [r[0], r[1], r[2]], seed: 40 + i }, ctx, { kind: 'gull', n: r[4], mode: 'soar', centre: [r[0], r[1], r[2]], r: r[3] });
      });
      return {
        radius: 1e5,
        update: function (dt, t, c) { flocks.forEach(function (f) { f.update(dt, t, c || ctx); }); },
        blocks: true,
        draw: function (pen, t) { flocks.forEach(function (f, i) { if (pen.away(rows[i]) < 360 && seen(rows[i], 50)) f.draw(pen, t, ctx); }); }
      };
    });

    /* The dinosaur.  In the world it is a big plastic toy with a key in its
       side.  In the water it is not a toy. */
    function dino(pen, at, t, alive, look) {
      var f = frame(at, Math.PI / 2), G = '#4fae3c', D = '#38872c', B = '#c8e08a', O = '#f2a62e';
      var step = alive ? Math.sin(t * 2.2) : 0, roar = alive ? clamp(Math.sin(t * 0.7) * 3 - 1.8, 0, 1) : 0.25, sw = alive ? Math.sin(t * 1.9) * 0.22 : 0;
      for (var s = -1; s <= 1; s += 2) {
        var l = child(f, [s * 1.6, 5.0, 0.2], s * step * 0.34, 0, 0);
        pen.part(l, 'box', [0, -1.2, 0], [1.7, 3.4, 2.6], G, { dec: 'ww_scales' }); pen.part(l, 'box', [0, -3.3, -0.5], [1.3, 2.2, 1.4], D);
        pen.part(l, 'box', [0, -4.6, 0.3], [1.7, 0.8, 2.8], D);
        for (var k = -1; k <= 1; k++) pen.part(l, 'box', [k * 0.55, -4.75, 1.85], [0.36, 0.5, 0.5], '#fff8e0');
      }
      var b = child(f, [0, 6.6 + Math.abs(step) * 0.2, 0], 0.18 - roar * 0.14, 0, 0);
      pen.part(b, 'box', [0, 0, 0], [4.4, 4.8, 5.4], G, { dec: 'ww_scales' }); pen.part(b, 'box', [0, -0.9, 0.9], [3.6, 3.3, 4.1], B);
      pen.part(b, 'box', [0, 2.3, 2.6], [3.0, 3.8, 2.4], G, { rx: -0.5, dec: 'ww_scales' });
      for (s = -1; s <= 1; s += 2) {
        var a = child(b, [s * 2.2, 0.9, 2.5], -0.7 + (alive ? Math.sin(t * 5 + s) * 0.3 : 0), 0, 0);
        pen.part(a, 'box', [0, -0.5, 0.2], [0.6, 1.6, 0.7], D); pen.part(a, 'box', [0, -1.3, 0.6], [0.5, 0.5, 0.9], D);
      }
      var h = child(b, [0, 4.4, 3.5], -0.22 - roar * 0.3, alive ? look : 0, 0);
      pen.part(h, 'box', [0, 0.5, 1.0], [3.3, 2.0, 4.4], G, { dec: 'ww_scales' }); pen.part(h, 'box', [0, 1.6, -0.2], [2.9, 0.9, 1.8], G);
      var j = child(h, [0, -0.5, -0.6], 0.16 + roar * 0.5, 0, 0);
      pen.part(j, 'box', [0, -0.45, 1.5], [2.9, 0.8, 3.9], D); pen.part(j, 'box', [0, 0.0, 1.4], [1.7, 0.16, 2.9], '#ee6a7a');
      for (k = 0; k < 6; k++) for (s = -1; s <= 1; s += 2) pen.part(h, 'box', [s * 1.36, -0.66, 0.2 + k * 0.56], [0.24, 0.42, 0.28], '#fffdf2');
      for (k = -1; k <= 1; k++) pen.part(h, 'box', [k * 0.9, -0.66, 3.04], [0.3, 0.46, 0.24], '#fffdf2');
      for (s = -1; s <= 1; s += 2) {
        pen.part(h, 'box', [s * 1.5, 1.75, 0.5], [0.4, 0.9, 0.9], '#fffdf2'); pen.part(h, 'box', [s * 1.72, 1.75, 0.66], [0.1, 0.5, 0.5], alive ? '#c4281c' : '#1a1a1e', alive ? { m: 'neon' } : null);
        pen.part(h, 'box', [s * 0.7, 1.4, 3.1], [0.4, 0.3, 0.3], D);
      }
      var g = child(b, [0, -0.2, -2.5], 0.1, sw, 0);
      for (k = 0; k < 5; k++) {
        var w = 3.2 - k * 0.56;
        pen.part(g, 'box', [0, 0, -1.0], [w, w, 2.3], k % 2 ? D : G, { dec: 'ww_scales' });
        pen.part(g, 'box', [0, w / 2 + 0.4, -1.0], [0.4, 1.0, 1.1], O);
        g = child(g, [0, -0.1, -2.0], -0.05 + (k === 0 ? 0.06 : 0), sw * 0.9, 0);
      }
      for (k = 0; k < 4; k++) pen.part(b, 'box', [0, 2.8 + k * 0.5, -1.8 + k * 1.3], [0.5, 1.3, 1.1], O);
      if (!alive) {
        // the key it is wound with
        var q = child(b, [2.3, 0.4, -0.8], 0, 0, 0);
        pen.part(q, 'cyl', [0.9, 0, 0], [0.4, 1.6, 0.4], '#d8dde2', { rz: Math.PI / 2, m: 'metal' });
        pen.part(q, 'box', [1.8, 0, 0], [0.3, 1.0, 2.8], '#d8dde2', { rx: t * 0.4, m: 'metal' });
      }
    }
    Rigs.register('ww_dinosaur', function (spec, ctx) {
      var at = spec.p, look = 0;
      return {
        radius: 30,
        update: function (dt) {
          var v = ctx.viewer ? ctx.viewer() : null;
          if (v && v.eye) look = Rigs.approachAngle(look, clamp(wrap(facing(at, v.eye) - Math.PI / 2), -0.9, 0.9), 1.6, dt);
        },
        draw: function (pen, t) {
          Mirror.dry(pen.r, function () { dino(pen, at, t, false, 0); });
          Mirror.ghost(function (p2, t2) { dino(p2, at, t2, true, look); });
        }
      };
    });
    /* The Windwagon's figurehead: a flamingo, for reasons lost to history. */
    Rigs.register('ww_figurehead', function (spec) {
      var at = spec.p;
      return {
        radius: 14,
        draw: function (pen) {
          var f = frame(at, -Math.PI / 2), P = '#f27a9a', Q = '#e85a84', o = { dec: 'ww_feather' };
          pen.part(f, 'box', [0, 0, 0.4], [3.0, 3.4, 5.4], P, { rx: -0.35, dec: 'ww_feather' }); pen.part(f, 'box', [0, -1.6, -1.6], [2.4, 2.0, 3.4], Q, { rx: -0.35 });
          for (var s = -1; s <= 1; s += 2) for (var k = 0; k < 4; k++) pen.part(f, 'box', [s * (1.8 + k * 0.34), 0.5 - k * 0.7, -0.8 - k * 0.9], [0.5, 2.2 - k * 0.2, 5.2 - k * 0.7], k % 2 ? Q : P, { rx: -0.2, ry: s * 0.24 });
          [[0, 2.2, 2.6, 2.6, -0.5], [0, 4.4, 3.4, 2.6, 0.0], [0, 6.4, 3.0, 2.2, 0.5], [0, 7.9, 3.5, 1.7, 1.2]].forEach(function (n, i) { pen.part(f, 'box', [n[0], n[1], n[2]], [1.5 - i * 0.14, n[3], 1.5 - i * 0.14], i % 2 ? Q : P, { rx: n[4] }); });
          pen.part(f, 'box', [0, 8.1, 4.9], [1.7, 1.7, 2.1], P, o); pen.part(f, 'box', [0, 7.7, 6.4], [1.0, 0.9, 1.5], '#fff3e0'); pen.part(f, 'box', [0, 7.0, 7.1], [0.9, 1.3, 0.8], '#1a1a1e', { rx: 0.3 });
          for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.88, 8.4, 5.3], [0.1, 0.5, 0.5], '#ffd95e');
          pen.part(f, 'box', [0, 9.3, 4.6], [2.0, 0.6, 2.0], '#e8b23a', { m: 'metal' });
          for (s = -1; s <= 1; s++) pen.part(f, 'box', [s * 0.7, 9.9, 4.6], [0.4, 0.9, 0.4], '#e8b23a', { m: 'metal' });
        }
      };
    });

    // ------------------------------------------------------------- horizons
    function sheetFor(rel) { return clamp(wrap(rel - Math.PI), -1.2, 1.2); }
    function yacht(pen, f, c, t, i, rel, lean, far) {
      var g = child(f, [0, lean * 1.4, 0], 0, 0, -lean * (sheetFor(rel) > 0 ? 1 : -1));
      pen.part(g, 'box', [0, 1.7, 0], [2.0, 1.0, 7.6], c); pen.part(g, 'box', [0, 1.6, 4.5], [1.4, 0.8, 1.9], '#fdfcf8', { ry: 0.0 }); pen.part(g, 'box', [0, 2.3, 0.2], [2.1, 0.2, 7.7], '#fdfcf8');
      pen.part(g, 'box', [0, 1.3, -1.6], [9.4, 0.36, 0.6], '#26364a'); pen.part(g, 'box', [0, 8.6, 0.8], [0.34, 13.0, 0.34], '#a87a4c');
      for (var s = -1; s <= 1; s += 2) pen.part(g, 'cyl', [s * 4.8, 1.3, -1.6], [2.6, 0.5, 2.6], '#26364a', { rz: Math.PI / 2, rx: t * 9 });
      pen.part(g, 'cyl', [0, 1.1, 5.6], [2.0, 0.5, 2.0], '#26364a', { rz: Math.PI / 2, rx: t * 9 });
      yachtSail(pen, child(g, [0, 2.6, 0.8], 0, 0, 0), c, t, i, sheetFor(rel), 11.6);
      if (!far && M()) {
        var w = sheetFor(rel) > 0 ? -1 : 1;
        person(pen, child(g, [w * 1.7, 2.3, -1.4], 0, w * 1.3, 0, 0.92), { sit: 'ground', lean: -0.5, aimL: [0.3, 1.6, 1.9], aimR: [-0.3, 1.6, 1.9], hat: ['headband', 'cap', 'bandana'][i % 3], kit: ['sunnies', { k: 'scarf', c: c }] });
      }
      if (lean > 0.04) for (var k = 0; k < (far ? 2 : 5); k++) {
        var v = (t * 1.8 + k / 5) % 1;
        pen.part(f, 'box', [(k % 2 ? 1 : -1) * (4.6 + v * 1.6), 0.5 + Math.sin(v * Math.PI) * 1.6, -2.2 - v * 7], [0.9 + v, 0.5 + v * 0.5, 1.2 + v], '#ffffff', { a: 0.7 * (1 - v) });
      }
    }
    /* The regatta: land yachts round and round outside the ropes, slow into
       the wind and flying away from it, a wheel up. */
    Rigs.register('ww_regatta', function (spec) {
      var A = spec.rx, B = spec.rz, ox = spec.p[0], oz = spec.p[2], COL = ['#c4281c', '#2f6aa8', '#f2a62e', '#18b0a6', '#8a6ad8', '#ee6a50'];
      var boats = [];
      for (var i = 0; i < 6; i++) boats.push({ u: i / 6 * TAU, v: 20, w: 1, lean: 0 });
      function at(u, w) { // a rounded oblong course: x, z
        var c = Math.cos(u), s = Math.sin(u), k = 1 / Math.pow(Math.pow(Math.abs(c), 4) + Math.pow(Math.abs(s), 4), 0.25);
        return [ox + c * k * (A + w), 0, oz + s * k * (B + w)];
      }
      return {
        radius: 1e5,
        update: function (dt) {
          boats.forEach(function (b, i) {
            var p = at(b.u, i % 3 * 12), q = at(b.u + 0.01, i % 3 * 12);
            b.yaw = Math.atan2(q[0] - p[0], q[2] - p[2]);
            b.rel = wrap(Wind.shown - b.yaw);
            var pull = Math.cos(b.rel), want = 17 + 15 * (0.55 + 0.45 * pull) + Wind.gust * 12 + (i % 3) * 1.6;
            b.v += (want - b.v) * Math.min(1, dt * 0.5);
            b.u += dt * b.v / Math.hypot(q[0] - p[0], q[2] - p[2]) * 0.01;
            b.lean = Rigs.approach(b.lean, Math.abs(Math.sin(b.rel)) * (0.12 + Wind.gust * 0.14), 1.4, dt);
            b.p = p;
          });
        },
        draw: function (pen, t) {
          boats.forEach(function (b, i) {
            if (!b.p) return;
            var d = pen.away(b.p);
            if (d > 900 || !seen(b.p, 20)) return;
            yacht(pen, frame(b.p, b.yaw, 1.25), COL[i], t, i, b.rel, b.lean, d > 180);
            if (d < 120) Mirror.wakes.push([b.p[0], b.p[2], 1]);
          });
        }
      };
    });

    function train(pen, f, t, o) {
      // one engine and its cars, along -z behind it
      var c = o.c, d = o.d, al = o.a === undefined ? 1 : o.a, k, s;
      function p(kind, at, size, col, e) { e = e || {}; if (al < 1) e.a = al; if (o.m) e.m = o.m; pen.part(f, kind, at, size, col, e); }
      p('box', [0, 2.2, 0], [5.0, 1.2, 17], d); p('cyl', [0, 5.0, 2.0], [4.2, 11, 4.2], c, { rx: Math.PI / 2 }); p('box', [0, 6.2, -5.6], [5.4, 6.6, 5.2], c); p('box', [0, 9.8, -5.6], [6.2, 0.6, 6.2], d);
      p('cyl', [0, 8.6, 5.6], [1.3, 3.6, 1.3], d); p('cyl', [0, 10.6, 5.6], [2.0, 0.7, 2.0], d); p('box', [0, 7.6, 1.6], [1.4, 1.4, 1.4], o.g);
      p('box', [0, 1.6, 9.0], [5.0, 1.6, 1.6], d, { rx: 0.5 }); p('box', [0, 5.0, 7.9], [1.6, 1.6, 0.8], o.g);
      for (s = -1; s <= 1; s += 2) { for (k = 0; k < 3; k++) p('cyl', [s * 2.6, 1.9, 4.6 - k * 4.2], [3.4, 0.5, 3.4], d, { rz: Math.PI / 2, rx: t * 3 }); }
      for (var q = 0; q < o.cars; q++) {
        var z = -18.5 - q * 19.5;
        p('box', [0, 2.2, z], [5.2, 1.0, 17.6], d); p('box', [0, 6.2, z], [5.6, 7.0, 17.0], q % 2 ? c : o.g); p('box', [0, 10.0, z], [6.0, 0.7, 17.6], d);
        for (s = -1; s <= 1; s += 2) {
          for (k = 0; k < 5; k++) p('box', [s * 2.86, 7.0, z - 6.4 + k * 3.2], [0.1, 2.2, 2.0], o.w);
          for (k = 0; k < 2; k++) p('cyl', [s * 2.6, 1.3, z - 5.6 + k * 11.2], [2.4, 0.5, 2.4], d, { rz: Math.PI / 2 });
        }
      }
      for (k = 0; k < (o.puffs || 0); k++) {
        var v = (t * 0.5 + k / o.puffs) % 1, w = 2 + v * 6;
        p('box', [Math.sin(k * 2) * v * 2, 11.5 + v * 9, 5.6 - v * 30], [w, w * 0.8, w], '#ffffff', { ry: v * 2 + k, a: (al < 1 ? al : 1) * 0.6 * (1 - v) });
      }
    }
    /* A train that is only in the water.  Nothing runs along there; nothing
       ever has. */
    Rigs.register('ww_ghosttrain', function (spec, ctx) {
      var ox = spec.p[0], oz = spec.p[2], heard = -99;
      function where(t) {
        var T = 52, k = Math.floor(t / T), u = t / T - k, side = k % 2 ? 1 : -1;
        return { p: [ox + side * (620 - 1240 * u), 0.2, oz + side * spec.off], yaw: -side * Math.PI / 2, u: u };
      }
      return {
        radius: 1e5,
        update: function (dt, t) {
          var w = where(t), v = ctx.viewer ? ctx.viewer() : null;
          if (v && v.eye && v.eye[1] < 16 && Math.hypot(v.eye[0] - w.p[0], v.eye[2] - w.p[2]) < 60 && t - heard > 20) { heard = t; snd(ctx, 'rr_ww_ghost', [v.eye[0], 0, v.eye[2]], 0.5); }
        },
        draw: function (pen) {
          if (pen.eye && pen.eye[1] < -1) return;
          Mirror.ghost(function (p2, t2) {
            var w = where(t2);
            train(p2, frame(w.p, w.yaw), t2, { c: '#2f6aa8', d: '#1d3a5c', g: '#e8b23a', w: '#ffeab0', cars: 4, puffs: 7 });
            for (var k = -6; k < 7; k++) p2.part(frame([w.p[0] + k * 14, 0.1, w.p[2]], Math.PI / 2), 'box', [0, 0, 0], [4.4, 0.2, 14.2], '#7a5236', { a: 0.5 });
          });
        }
      };
    });
    /* Somebody waiting on the platform -- on the other one. */
    Rigs.register('ww_otherside', function (spec) {
      var rows = spec.list || [];
      return {
        radius: 1e5,
        draw: function (pen) {
          rows.forEach(function (r, i) {
            if (pen.away(r) > 130) return;
            Mirror.ghost(function (p2, t2) {
              if (!M()) return;
              var f = frame([r[0], r[1], r[2]], r[3]);
              person(p2, f, i % 2 ? pose(M().idle(t2, i), { aimL: [0.2, 2.0, 1.4], nod: 0.3 * (Math.sin(t2 * 0.5) > 0.4 ? 1 : 0), hat: 'bowler', kit: ['tie', 'satchel'] })
                : pose(M().idle(t2, i), M().wave(t2, 1), { hat: 'sunhat', kit: [{ k: 'scarf', c: '#e8447a' }] }));
              p2.part(f, 'rbox', [-2.0, 0.9, 0.2], [0.9, 1.8, 2.4], '#7a4a2a');
            });
          });
        }
      };
    });
    /* A train on the horizon, and the same train standing on its own head
       above it.  Walk towards it as long as you like. */
    Rigs.register('ww_mirage', function () {
      return {
        radius: 1e6,
        draw: function (pen, t) {
          if (!pen.eye || pen.eye[1] < -1) return;
          [[t * 0.0042 + 2.3, 880, 1, '#9cc0de', '#86aed0', '#aecbe2'], [-t * 0.0031 + 5.0, 1040, -1, '#b4b4d8', '#a0a2cc', '#c2c2e0']].forEach(function (m, i) {
            var a = m[0], R = m[1], p = [pen.eye[0] + Math.sin(a) * R, 9 + Math.sin(t * 0.3 + i) * 2, pen.eye[2] + Math.cos(a) * R];
            if (!seen(p, 60)) return;
            var f = frame(p, a + m[2] * Math.PI / 2, 2.4), sh = 0.72 + 0.12 * Math.sin(t * 2.1 + i);
            train(pen, f, t, { c: m[3], d: m[4], g: m[5], w: '#e6f2fa', cars: 5, a: sh });
            train(pen, child(child(f, [0, 30, 0], 0, 0, 0), [0, 0, 0], 0, 0, Math.PI), t, { c: m[3], d: m[4], g: m[5], w: '#e6f2fa', cars: 5, a: sh * 0.55 });
            for (var k = 0; k < 9; k++) pen.part(f, 'box', [0, 14.4 + Math.sin(t * 1.4 + k * 0.9) * 2.2, 4 - k * 12], [2, 0.7, 14], '#e6f2fa', { a: 0.45 });
          });
        }
      };
    });
    /* The far shore: a chain of blue mountains, one of them not quite out. */
    Rigs.register('ww_far', function (spec) {
      var HILLS = [], i;
      for (i = 0; i < 26; i++) {
        var a = i / 26 * TAU + (h1(i * 2.7) - 0.5) * 0.2, big = i % 9 === 3;
        HILLS.push([a, 1500 + h1(i * 3.3) * 420, 420 + h1(i * 5.1) * 380 + (big ? 200 : 0), 70 + h1(i * 7.9) * 110 + (big ? 130 : 0), i % 3, big]);
      }
      var C = [['#8fb2dc', '#eef6fc'], ['#a4bfe2', '#f6fafd'], ['#9fb0dc', '#f4f4fc']];
      return {
        radius: 1e6,
        draw: function (pen, t) {
          HILLS.forEach(function (h, i) {
            var p = [spec.p[0] + Math.sin(h[0]) * h[1], 0, spec.p[2] + Math.cos(h[0]) * h[1]];
            if (!seen(p, 500)) return;
            var f = frame(p, h[0]), c = C[h[4]];
            pen.part(f, 'cone', [0, h[3] / 2 - 6, 0], [h[2], h[3], h[2] * 0.7], c[0]);
            pen.part(f, 'cone', [h[2] * 0.28, h[3] * 0.3 - 6, -20], [h[2] * 0.7, h[3] * 0.6, h[2] * 0.5], c[0]);
            if (h[3] > 110) pen.part(f, 'cone', [0, h[3] * 0.84 - 5, -1], [h[2] * 0.335, h[3] * 0.33, h[2] * 0.242], c[1]);
            if (i === 12 || i === 21) for (var k = 0; k < 7; k++) {
              var v = (t * 0.018 + k / 7) % 1, w = 26 + v * 90;
              pen.part(f, 'box', [v * 170 + Math.sin(k * 2) * 8, h[3] + v * 70, 0], [w, w * 0.55, w], '#ffffff', { a: 0.55 * (1 - v), ry: k });
            }
          });
        }
      };
    });
    /* Salt devils: thin white whirls that wander the open water. */
    Rigs.register('ww_devils', function (spec, ctx) {
      var rows = spec.list || [], heard = [];
      function where(r, i, t) { return [r[0] + Math.sin(t * 0.05 + i * 2.1) * r[2] + Math.sin(t * 0.021 + i) * r[2] * 0.3, 0, r[1] + Math.sin(t * 0.073 + i * 1.3) * r[3]]; }
      return {
        radius: 1e5,
        update: function (dt, t) {
          rows.forEach(function (r, i) {
            var p = where(r, i, t), v = ctx.viewer ? ctx.viewer() : null;
            if (v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[2] - p[2]) < 26 && !(t - heard[i] < 7)) { heard[i] = t; snd(ctx, 'rr_ww_whoosh', p, 0.8); }
          });
        },
        draw: function (pen, t) {
          rows.forEach(function (r, i) {
            var p = where(r, i, t), d = pen.away(p);
            if (d > 520 || !seen(p, 12)) return;
            var life = smooth(clamp(Math.sin(t * 0.06 + i * 1.9) * 2 + 1.3, 0, 1)), n = d < 200 ? 16 : 8, h = (26 + i % 3 * 7) * life;
            if (h < 2) return;
            for (var k = 0; k < n; k++) {
              var u = k / n, w = (1.3 + u * u * 6.5) * life, lx = Math.sin(t * 1.3 + u * 4 + i) * u * 2.4 + Math.sin(Wind.shown) * u * u * 5, lz = Math.cos(t * 1.1 + u * 4 + i) * u * 2.4 + Math.cos(Wind.shown) * u * u * 5;
              pen.part(frame([p[0] + lx, 0.6 + u * h, p[2] + lz], t * (7 - u * 3) + k * 0.9), 'box', [0, 0, 0], [w, h / n * 1.3, w * 0.7], '#ffffff', { a: 0.34 * (1 - u * 0.7) * life });
            }
            for (k = 0; k < 10; k++) {
              var a = t * 4 + k * 0.63, q = (t * 0.4 + k / 10) % 1, rr = 2 + q * 5;
              pen.part(frame([p[0] + Math.sin(a) * rr, 0.3 + q * h * 0.7, p[2] + Math.cos(a) * rr], a), 'box', [0, 0, 0], [0.3, 0.3, 0.3], '#ffffff', { a: 1 - q });
            }
            if (d < 90) Mirror.wakes.push([p[0], p[2], 1]);
          });
        }
      };
    });
    /* A kite and whoever has hold of it: x, y, z, colour, what shape. */
    many('ww_kites', 420, function (pen, r, t, d, i) {
      var yaw = Wind.shown + Math.sin(t * 0.37 + i) * 0.22, out = 24 + (i % 3) * 6, up = 27 + (i % 4) * 5 + Math.sin(t * 0.8 + i) * 2.5 + Wind.gust * 3;
      var p = [r[0] + Math.sin(yaw) * out, r[1] + up, r[2] + Math.cos(yaw) * out], hand = [r[0] + Math.sin(Wind.shown) * 1.1, r[1] + 4.2, r[2] + Math.cos(Wind.shown) * 1.1];
      if (M() && d < 200) person(pen, frame([r[0], r[1], r[2]], Wind.shown, 0.86), { aimL: [0.3, 2.4 + 0.15 * Math.sin(t * 2 + i), 1.3], aimR: [-0.3, 2.1 - 0.15 * Math.sin(t * 2 + i), 1.4], lean: -0.14, nod: -0.3, hat: HATSET[i % 8], kit: [{ k: 'scarf', c: CLOTHS[(i + 3) % 7] }] });
      var mid = [(p[0] + hand[0]) / 2, (p[1] + hand[1]) / 2 - 2.2, (p[2] + hand[2]) / 2];
      pen.rod(hand, mid, 0.05, '#ffffff', null, 'box'); pen.rod(mid, p, 0.05, '#ffffff', null, 'box');
      var f = child(frame(p, yaw), [0, 0, 0], 0.55, 0, Math.sin(t * 1.3 + i) * 0.16), c = r[3], c2 = CLOTHS[(i + 2) % 7];
      if (r[4] === 1) {             // a fish
        pen.part(f, 'box', [0, 0, 0], [0.5, 2.8, 5.0], c); pen.part(f, 'box', [0, 0.3, 2.9], [0.4, 1.7, 1.2], c2); pen.part(f, 'box', [0, 1.7, 0], [0.3, 1.2, 2.4], c2); pen.part(f, 'box', [0, 0.5, 2.6], [0.6, 0.5, 0.5], '#ffffff');
        for (var q = 0; q < 2; q++) pen.part(child(f, [0, 0, -2.4 - q * 1.2], 0, Math.sin(t * 7 - q) * 0.35, 0), 'box', [0, 0, -0.7], [0.2, 1.4 + q * 1.4, 1.5], q ? c : c2);
      } else if (r[4] === 2) {      // a box kite
        for (q = -1; q <= 1; q += 2) { for (var e = 0; e < 4; e++) pen.part(child(f, [0, 0, q * 1.5], 0, 0, e * Math.PI / 2), 'box', [1.3, 0, 0], [0.1, 2.6, 1.3], e % 2 ? c : c2); }
        for (e = 0; e < 4; e++) pen.part(f, 'box', [(e % 2 ? 1 : -1) * 1.3, (e < 2 ? 1 : -1) * 1.3, 0], [0.14, 0.14, 4.4], '#7a5236');
      } else {
        pen.part(f, 'box', [0, 0, 0], [3.0, 3.0, 0.12], c, { rz: Math.PI / 4 }); pen.part(f, 'box', [0, 0, 0.08], [0.16, 4.4, 0.1], '#fdfcf8'); pen.part(f, 'box', [0, 0, 0.08], [4.4, 0.16, 0.1], '#fdfcf8');
        pen.part(f, 'box', [0, 0, -0.1], [1.5, 1.5, 0.1], c2, { rz: Math.PI / 4 }); pen.part(f, 'box', [0, 0, 0.1], [1.5, 1.5, 0.1], c2, { rz: Math.PI / 4 });
      }
      var tail = point(f, [0, r[4] ? 0 : -2.1, r[4] ? -4 : 0]);
      for (q = 0; q < 6; q++) {
        var n = [tail[0] + Math.sin(yaw + Math.sin(t * 3 - q + i) * 0.5) * 0.7, tail[1] - 0.9, tail[2] + Math.cos(yaw + Math.sin(t * 3 - q + i) * 0.5) * 0.7];
        pen.rod(tail, n, 0.06, '#ffffff', null, 'box'); pen.part(frame(n, yaw + Math.sin(t * 4 - q) * 0.6), 'box', [0, 0, 0], [1.1, 0.4, 0.1], q % 2 ? c : c2);
        tail = n;
      }
    });

    // ------------------------------------------------------------ the station
    /* Under the globe: the sun, and what goes round it. */
    Rigs.register('ww_orrery', function (spec) {
      var at = spec.p, P = [[6.0, 1.5, '#d8b487', 1.9, 0], [8.4, 2.2, '#ee6a50', 1.3, 0], [11.2, 2.6, '#2f8ad8', 1.0, 1], [14.2, 1.9, '#c4281c', 0.75, 0], [17.6, 4.0, '#f2c08a', 0.45, 2], [21.0, 3.2, '#8ae0d8', 0.3, 0]];
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(at, 0), g = child(f, [0, 0, 0], 0.16, 0, 0.1), G = '#e8b23a', me = { m: 'metal' };
          for (var q = 0; q < 3; q++) pen.part(g, 'box', [0, 0, 0], [3.5, 3.5, 3.5], '#ffd95e', { rx: t * 0.3 + q * 0.9, ry: t * 0.4 + q * 1.1, m: 'neon' });
          for (q = 0; q < 12; q++) { var a = q / 12 * TAU + t * 0.1; pen.part(child(g, [0, 0, 0], 0, a, 0), 'box', [0, 0, 3.4 + (q % 2) * 0.5], [0.5, 0.3, 1.6], q % 2 ? '#f2a62e' : '#ffe9a0', { m: 'neon' }); }
          pen.part(f, 'box', [0, 8.6, 0], [0.5, 13.0, 0.5], G, me);
          P.forEach(function (p, i) {
            var b = t * 0.22 * p[3] + i * 2.2, h = child(g, [0, 0, 0], 0, b, 0), w = p[1];
            pen.part(h, 'box', [0, 1.9 + i * 0.34, p[0] / 2], [0.26, 0.26, p[0]], G, me); pen.part(h, 'box', [0, (1.9 + i * 0.34) / 2, p[0]], [0.2, 1.9 + i * 0.34, 0.2], G, me);
            pen.part(h, 'sph', [0, 0, p[0]], [w, w, w], p[2]);
            if (p[4] === 1) { var m = child(h, [0, 0, p[0]], 0.3, t * 1.7, 0); pen.part(m, 'sph', [0, 0, 2.1], [0.7, 0.7, 0.7], '#f4f4f0'); pen.part(h, 'box', [0, 0.1, p[0] + w * 0.42], [1.1, 0.8, 0.5], '#4fae3c'); }
            if (p[4] === 2) { pen.part(h, 'torus', [0, 0, p[0]], [w * 1.9, 0.5, w * 1.9], '#fdf3dc', { rx: 0.4 }); }
          });
          for (q = 0; q < 2; q++) pen.part(g, 'torus', [0, 0, 0], [22.6 + q * 12.6, 0.6, 22.6 + q * 12.6], G, me);
          // a comet on a long string, that comes round when the wind is about to
          var u = t * 0.5, c = child(g, [0, 0, 0], 0, u, 0);
          pen.part(c, 'box', [0, 3.6, 9 + 7 * Math.sin(u * 1.0)], [0.8, 0.8, 0.8], '#ffffff', { m: 'neon', rx: t, ry: t });
          for (q = 1; q < 5; q++) pen.part(child(g, [0, 0, 0], 0, u - q * 0.10, 0), 'box', [0, 3.6, 9 + 7 * Math.sin(u - q * 0.10)], [0.6 - q * 0.1, 0.6 - q * 0.1, 0.9], '#bfe8ff', { m: 'neon', a: 1 - q * 0.22 });
        }
      };
    });
    /* The station clock: a face on each side, and the time on both. */
    many('ww_clocks', 200, function (pen, r, t) {
      var now = new Date(t * 1000), mi = now.getMinutes() + now.getSeconds() / 60, ho = (now.getHours() % 12) + mi / 60;
      var f = frame([r[0], r[1], r[2]], r[3]), w = r[4];
      pen.part(f, 'cyl', [0, 0, 0], [w * 1.16, 1.0, w * 1.16], '#e8b23a', { rx: Math.PI / 2, m: 'metal' }); pen.part(f, 'cyl', [0, 0, 0], [w, 1.1, w], '#fdfcf4', { rx: Math.PI / 2 });
      for (var s = 0; s < 2; s++) {
        var g = child(f, [0, 0, 0], 0, s * Math.PI, 0);
        for (var k = 0; k < 12; k++) { var a = k / 12 * TAU; pen.part(g, 'box', [Math.sin(a) * w * 0.42, Math.cos(a) * w * 0.42, 0.56], [k % 3 ? 0.1 : 0.2, 0.5, 0.06], '#1d3a5c', { rz: -a }); }
        pen.part(child(g, [0, 0, 0.62], 0, 0, -ho / 12 * TAU), 'box', [0, w * 0.13, 0], [0.34, w * 0.3, 0.06], '#1d3a5c');
        pen.part(child(g, [0, 0, 0.68], 0, 0, -mi / 60 * TAU), 'box', [0, w * 0.19, 0], [0.22, w * 0.42, 0.06], '#1d3a5c');
        pen.part(child(g, [0, 0, 0.74], 0, 0, -Math.floor(now.getSeconds()) / 60 * TAU), 'box', [0, w * 0.17, 0], [0.1, w * 0.46, 0.04], '#c4281c');
      }
    });

    // ------------------------------------------------------------ water
    /* One pool running over into the next: x, z, top, foot, width, colour. */
    many('ww_spills', 260, function (pen, r, t, d, i) {
      var h = r[2] - r[3], f = frame([r[0], r[3], r[1] - 0.35], 0), n = d < 110 ? 7 : 3;
      pen.part(f, 'box', [0, h / 2, 0], [r[4], h, 0.3], r[5], { a: 0.62, m: 'glass' }); pen.part(f, 'box', [0, h + 0.06, 0.5], [r[4] + 0.3, 0.14, 1.5], '#eafffc', { a: 0.8 });
      for (var k = 0; k < n; k++) {
        var v = (t * (0.9 + h1(k + i) * 0.5) + h1(k * 3 + i)) % 1, w = 0.24 + h1(k * 7 + i) * 0.5;
        pen.part(f, 'box', [(h1(k * 5 + i) - 0.5) * (r[4] - 0.6), h * (1 - v), -0.2], [w, h * 0.28, 0.1], '#ffffff', { a: 0.75 * Math.sin(v * Math.PI) });
      }
      for (k = 0; k < (d < 110 ? 5 : 2); k++) { var q = (t * 1.3 + k / 5 + i * 0.3) % 1; pen.part(f, 'box', [(h1(k * 11 + i) - 0.5) * r[4], 0.1 + Math.sin(q * Math.PI) * 0.7, -0.5 - q], [0.6 + q * 0.6, 0.3, 0.5 + q * 0.5], '#ffffff', { a: 0.8 * (1 - q) }); }
    });
    /* Warm springs: a bubble, a wisp, and every so often the whole kettle. */
    many('ww_springs', 300, function (pen, r, t, d, i, live, ctx) {
      var T = 23, k = Math.floor((t + i * 11) / T), u = (t + i * 11) - k * T, jet = u < 5 ? Math.sin(Math.min(1, u / 5) * Math.PI) : 0;
      if (u < 0.2 && live.k !== k) { live.k = k; snd(ctx, 'rr_ww_splash', r, 0.8); }
      for (var q = 0; q < 5; q++) { var v = (t * 1.6 + q / 5) % 1; pen.part(frame([r[0] + Math.sin(q * 2.4) * 1.3, r[1] + 0.05 + v * 0.3, r[2] + Math.cos(q * 2.4) * 1.2], 0), 'box', [0, 0, 0], [0.5 * v + 0.1, 0.24, 0.5 * v + 0.1], '#eaffff'); }
      if (jet > 0.02) {
        for (q = 0; q < 6; q++) pen.part(frame([r[0], r[1] + jet * (1.4 + q * 2.6), r[2]], t * 3 + q), 'box', [0, 0, 0], [1.5 - q * 0.16, jet * 2.8, 1.5 - q * 0.16], '#d8fbff', { a: 0.8 });
        for (q = 0; q < 12; q++) { v = (t * 0.9 + q / 12) % 1; var a = q * 2.4; pen.part(frame([r[0] + Math.sin(a) * v * 5, r[1] + jet * 16 * (1 - v * v), r[2] + Math.cos(a) * v * 5], a), 'box', [0, 0, 0], [0.4, 0.6, 0.4], '#ffffff', { a: 1 - v * 0.6 }); }
      }
      for (q = 0; q < 6; q++) { v = (t * 0.2 + q / 6) % 1; var w = 1.6 + v * 4; pen.part(frame([r[0] + Math.sin(Wind.shown) * v * 7 + Math.sin(q * 3) * 1.4, r[1] + 1 + v * 11, r[2] + Math.cos(Wind.shown) * v * 7 + Math.cos(q * 2) * 1.4], q + v), 'box', [0, 0, 0], [w, w * 0.8, w], '#ffffff', { a: 0.26 * Math.sin(v * Math.PI) }); }
    });
    /* The pennons on the course buoys. */
    many('ww_buoys', 300, function (pen, r, t, d, i) { pennon(pen.r, [r[0], r[1] + 6.4, r[2]], t, i % 2 ? '#ee6a50' : '#18b0a6', 2.6, 0.9, i); });
  }

  // ==== arrival and picture ====
  // (short stand-ins: the arrival scene and the world page's picture are
  // made on their own)
  var Intro = global.AreaIntro;
  if (Intro && Intro.register) {
    Intro.register('rr_windwagon', {
      name: 'Windwagon Flats',
      tagline: 'Sky above, sky below. Mind the wind.',
      accent: '#4ac0f0',
      cues: [[0.3, 'rr_ww_harp', 0.6], [2.2, 'rr_ww_set', 0.6]],
      tagY: 430, tagAt: 2.8,
      draw: function (ctx, t) {
        var K = Intro.kit, W = K.VW, H = K.VH, g = ctx.createLinearGradient(0, 0, 0, H);
        g.addColorStop(0, '#2a7fe0'); g.addColorStop(0.48, '#e6f1f8'); g.addColorStop(0.52, '#dceaf4'); g.addColorStop(1, '#2a78d4');
        ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
        var x = K.lerp(-200, 1100, K.inOut(K.seg(t, 0.2, 5.5)));
        [1, -1].forEach(function (s) {
          ctx.save(); ctx.translate(x, H / 2); ctx.scale(1, s); ctx.globalAlpha = s > 0 ? 1 : 0.6;
          ctx.fillStyle = '#c4281c'; ctx.beginPath(); ctx.moveTo(0, -40); ctx.lineTo(0, -330); ctx.quadraticCurveTo(170, -190, 120, -40); ctx.fill();
          ctx.fillStyle = '#5a3a22'; ctx.fillRect(-70, -36, 220, 22);
          ctx.restore();
        });
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('rr_windwagon', {
      sky: { top: '#2a7fe0', horizon: '#e6f1f8', sun: [0.6, 0.36, 0.2], clouds: 0.8, tint: '#fff0d8' },
      camera: [[-34, 16, 40], [0, 9, 0], 52],
      build: function (parts, k) {
        k.box([0, -0.3, 0], [400, 0.6, 400], '#cfe8f6');
        k.box([0, 0.8, 0], [14, 1.6, 200], '#f3eadb', { st: 1, r: [0, 0.6, 0] });
        k.box([0, 5, 0], [4.4, 3, 8], '#c4281c', { r: [0, 0.6, 0] });
        k.box([0, 12, 0], [0.6, 16, 0.6], '#a87a4c');
        k.box([0.6, 13, 0.8], [10, 8, 0.4], '#d8362a', { r: [0, 0.6, 0] });
      }
    });
  }
})(window);
