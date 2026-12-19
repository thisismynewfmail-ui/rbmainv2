/* Rail Rivals -- Neon Night Market (app/game/maps/events/rail_rivals/nightmarket.py).

   One script for the line, loaded with the game after the world's own and
   on the world page for its picture:

   * its sounds: the dance drums and cymbals, the gong, firecrackers, the
     temple bell, woks sizzling, the opera's erhu, songbirds, the lucky
     cat's coins, the arcade's bleeps, scooters;
   * its painted faces (decals): the tenements' lit windows, the
     shopfronts, the neon blade signs and rooftop signs, the arcade's
     screen, the opera's scenery, the pagoda's lattices, the hotel lobby;
   * its twist's look (Twists.sweepLooks.dragon, which the world's sweep
     draws with): the dragon dance itself -- the pearl out in front on its
     pole, the great head tossing, twenty-odd lengths of gold and scarlet
     body weaving and rising on the dancers' poles, the drum cart behind,
     firecrackers going off, confetti -- and the red and gold barriers;
   * its moving scenery (rigs): lantern strings swaying, steam, woks
     flaring, lamps and lit eaves, air-conditioners, washing on its poles,
     the incense coil, the gongs, claw machines, fish in their tanks, the
     opera, the temple bell, the arcade's screen, a neon dragon climbing
     the hotel, koi, songbirds, fireworks, sky lanterns, scooters on the
     avenue, people everywhere -- and the lucky cat that waves at you, the
     moon gate that lights for whoever stands in it, and the lion dancers
     practising up a back street;
   * its arrival scene and its world-page picture. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function h1(n) { var s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
  function seeded(n) {
    var x = (n * 2654435761) % 4294967296;
    return function () { x = (x * 1664525 + 1013904223) % 4294967296; return x / 4294967296; };
  }

  // ============================================================= sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('rr_nm_drum', function (vol) {
      this.tone({ type: 'sine', freq: 90, freqEnd: 48, dur: 0.26, gain: 0.22 * vol });
      this.noise({ filter: 'lowpass', freq: 300, dur: 0.12, gain: 0.12 * vol });
      this.later(210, function () { this.tone({ type: 'sine', freq: 140, freqEnd: 70, dur: 0.14, gain: 0.12 * vol }); });
    });
    GA.register('rr_nm_gong', function (vol) {
      this.tone({ type: 'sine', freq: 196, freqEnd: 188, dur: 2.6, gain: 0.12 * vol });
      this.tone({ type: 'sine', freq: 293, freqEnd: 281, dur: 2.2, gain: 0.06 * vol });
      this.tone({ type: 'triangle', freq: 523, freqEnd: 500, dur: 1.4, gain: 0.03 * vol });
      this.noise({ filter: 'bandpass', freq: 1200, dur: 0.4, gain: 0.05 * vol });
    });
    GA.register('rr_nm_cymbal', function (vol) {
      this.noise({ filter: 'highpass', freq: 4200, dur: 0.8, gain: 0.1 * vol });
      this.noise({ filter: 'bandpass', freq: 7000, dur: 0.3, gain: 0.06 * vol });
    });
    GA.register('rr_nm_crackers', function (vol) {
      for (var i = 0; i < 12; i++) {
        this.later(i * 55 + Math.random() * 30, function () {
          this.noise({ filter: 'bandpass', freq: 1800 + Math.random() * 1600, dur: 0.05, gain: 0.16 * vol });
        });
      }
    });
    GA.register('rr_nm_bell', function (vol) {
      this.tone({ type: 'sine', freq: 110, freqEnd: 108, dur: 4.0, gain: 0.16 * vol });
      this.tone({ type: 'sine', freq: 233, freqEnd: 230, dur: 3.0, gain: 0.06 * vol });
      this.noise({ filter: 'lowpass', freq: 400, dur: 0.3, gain: 0.08 * vol });
    });
    GA.register('rr_nm_sizzle', function (vol) {
      this.noise({ filter: 'highpass', freq: 3000, dur: 0.9, gain: 0.07 * vol });
      this.noise({ filter: 'bandpass', freq: 600, dur: 0.3, gain: 0.05 * vol });
    });
    GA.register('rr_nm_erhu', function (vol) {
      [659, 587, 523, 587, 659, 784].forEach(function (f, i) {
        this.later(i * 300, function () { this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 1.01, dur: 0.32, gain: 0.025 * vol }); });
      }, this);
    });
    GA.register('rr_nm_birds', function (vol) {
      [0, 120, 260, 520, 640].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'sine', freq: 2400 + i * 300, freqEnd: 3200 - i * 100, dur: 0.07, gain: 0.03 * vol }); });
      }, this);
    });
    GA.register('rr_nm_coins', function (vol) {
      [0, 90, 170, 260].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'triangle', freq: 1800 + i * 220, dur: 0.12, gain: 0.04 * vol }); });
      }, this);
    });
    GA.register('rr_nm_bleep', function (vol) {
      [880, 1320, 990, 1760].forEach(function (f, i) {
        this.later(i * 80, function () { this.tone({ type: 'square', freq: f, dur: 0.07, gain: 0.02 * vol }); });
      }, this);
    });
    GA.register('rr_nm_scooter', function (vol) {
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 120, dur: 1.2, gain: 0.03 * vol });
    });
    GA.register('rr_nm_firework', function (vol) {
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 120, dur: 0.6, gain: 0.12 * vol });
      for (var i = 0; i < 5; i++) {
        this.later(300 + i * 70, function () { this.noise({ filter: 'highpass', freq: 3000, dur: 0.05, gain: 0.03 * vol }); });
      }
    });
  }

  // ============================================================= decals
  /* The city's painted faces, drawn once into the atlas the first time
     anything asks for them (a map part names them in its "dec"). */
  var T = global.Textures;
  var S = (T && T.CELL) || 128;
  function painter(name, fn) { if (T && T.registerPainter) T.registerPainter(name, fn); }

  // a glyph after the look of a character: a frame, bars, a stroke or
  // two -- built from a few of the shapes characters are made of, never a
  // bare cross
  var GLYPHS = [
    [[0.15, 0.15, 0.85, 0.15], [0.15, 0.15, 0.15, 0.85], [0.85, 0.15, 0.85, 0.85], [0.15, 0.85, 0.85, 0.85], [0.15, 0.5, 0.85, 0.5]],
    [[0.1, 0.2, 0.9, 0.2], [0.2, 0.5, 0.8, 0.5], [0.1, 0.85, 0.9, 0.85], [0.5, 0.2, 0.5, 0.85]],
    [[0.2, 0.15, 0.2, 0.85], [0.5, 0.1, 0.5, 0.9], [0.8, 0.15, 0.8, 0.85]],
    [[0.15, 0.3, 0.85, 0.3], [0.15, 0.3, 0.15, 0.85], [0.85, 0.3, 0.85, 0.85], [0.15, 0.85, 0.85, 0.85], [0.5, 0.05, 0.5, 0.95]],
    [[0.1, 0.25, 0.9, 0.25], [0.3, 0.25, 0.15, 0.9], [0.6, 0.25, 0.6, 0.9], [0.6, 0.9, 0.9, 0.75]],
    [[0.2, 0.15, 0.8, 0.15], [0.2, 0.15, 0.2, 0.5], [0.8, 0.15, 0.8, 0.5], [0.2, 0.5, 0.8, 0.5], [0.1, 0.7, 0.9, 0.7], [0.3, 0.7, 0.2, 0.95], [0.7, 0.7, 0.8, 0.95]],
    [[0.15, 0.15, 0.85, 0.15], [0.15, 0.15, 0.15, 0.85], [0.85, 0.15, 0.85, 0.85], [0.15, 0.85, 0.85, 0.85], [0.5, 0.15, 0.5, 0.85], [0.15, 0.5, 0.85, 0.5]],
    [[0.1, 0.35, 0.9, 0.35], [0.1, 0.65, 0.9, 0.65], [0.35, 0.1, 0.35, 0.9], [0.65, 0.1, 0.65, 0.9]]
  ];
  function glyph(c, x, y, w, h, rnd, colour, lw) {
    c.strokeStyle = colour; c.lineWidth = lw; c.lineCap = 'square';
    var g = GLYPHS[Math.floor(rnd() * GLYPHS.length)];
    c.beginPath();
    g.forEach(function (st) { c.moveTo(x + w * st[0], y + h * st[1]); c.lineTo(x + w * st[2], y + h * st[3]); });
    if (rnd() < 0.4) { var dx = x + w * (0.2 + rnd() * 0.6), dy = y + h * (0.1 + rnd() * 0.2); c.moveTo(dx, dy); c.lineTo(dx + w * 0.1, dy + h * 0.1); }
    c.stroke();
  }
  function windows(seed, wall, lit) {
    return function (c) {
      var rnd = seeded(seed);
      c.fillStyle = wall; c.fillRect(0, 0, S, S);
      var cols = 5, rows = 7, gw = (S - 8) / cols, gh = (S - 8) / rows;
      for (var r = 0; r < rows; r++) {
        c.fillStyle = 'rgba(0,0,0,0.25)'; c.fillRect(0, 4 + r * gh + gh - 3, S, 2);
        for (var q = 0; q < cols; q++) {
          var x = 4 + q * gw + 2, y = 4 + r * gh + 2, w = gw - 5, h = gh - 7, v = rnd();
          c.fillStyle = v < 0.3 ? '#22222e' : lit[Math.floor(rnd() * lit.length)];
          c.fillRect(x, y, w, h);
          if (v >= 0.3 && rnd() < 0.35) { c.fillStyle = 'rgba(40,10,30,0.45)'; c.fillRect(x, y, w * 0.4, h); }
          if (v >= 0.3 && rnd() < 0.2) { c.fillStyle = 'rgba(0,0,0,0.5)'; c.fillRect(x + w * 0.55, y + h * 0.3, 2, h * 0.7); }
          if (rnd() < 0.2) { c.fillStyle = '#8a8a94'; c.fillRect(x + w * 0.2, y + h + 1, w * 0.6, 3); }
          if (rnd() < 0.12) {
            c.fillStyle = ['#e83a5a', '#3a8ae8', '#f2f2ee', '#f2c42a'][Math.floor(rnd() * 4)];
            c.fillRect(x + 1, y + h - 4, 3, 4); c.fillRect(x + 6, y + h - 4, 3, 3);
          }
        }
      }
      if (seed % 3 === 0) {
        c.fillStyle = lit[0]; c.fillRect(S - 6, 0, 3, S);
      }
    };
  }
  painter('nm_win1', windows(11, '#2c2a36', ['#ffd88a', '#ffe8b0', '#ffc070']));
  painter('nm_win2', windows(23, '#26303a', ['#cfe8ff', '#a8d0ff', '#ffd88a', '#7aa8ff']));
  painter('nm_win3', windows(37, '#30263a', ['#ffb0d8', '#ffd88a', '#c8a8ff', '#ff8ab8']));
  painter('nm_win4', windows(42, '#2e2e2a', ['#ffd88a', '#cfe8ff', '#ffb0d8', '#a8ffc8', '#6a9aff']));

  function shop(seed, band, light, goods) {
    return function (c) {
      var rnd = seeded(seed);
      c.fillStyle = '#1a1820'; c.fillRect(0, 0, S, S);
      c.fillStyle = band; c.fillRect(0, 0, S, 30);
      for (var g = 0; g < 4; g++) glyph(c, 8 + g * 30, 4, 22, 22, rnd, '#fff2d0', 3);
      c.fillStyle = light; c.fillRect(6, 34, S - 12, S - 40);
      for (var r = 0; r < 3; r++) {
        c.fillStyle = 'rgba(60,30,10,0.35)'; c.fillRect(8, 48 + r * 24, S - 16, 3);
        for (var k = 0; k < 9; k++) {
          c.fillStyle = goods[Math.floor(rnd() * goods.length)];
          c.fillRect(10 + k * 12 + rnd() * 3, 38 + r * 24, 8, 9);
        }
      }
      c.fillStyle = 'rgba(30,20,10,0.6)'; c.fillRect(6, S - 22, S - 12, 16);
      c.fillStyle = '#3a2a2a'; c.beginPath(); c.arc(S * 0.62, S - 34, 7, 0, TAU); c.fill();
      c.fillRect(S * 0.62 - 7, S - 28, 14, 12);
      c.fillStyle = '#6a6a72'; c.fillRect(0, 30, S, 4);
    };
  }
  painter('nm_shop1', shop(3, '#c8282a', '#ffe0a0', ['#e8c858', '#f2f2e8', '#d84a3a', '#c88a4a']));
  painter('nm_shop2', shop(5, '#2a7a5a', '#d8f8e8', ['#3ac85a', '#f2f2ee', '#e8a62a', '#7a5a3a']));
  painter('nm_shop3', shop(7, '#e8a62a', '#fff0c8', ['#c8302a', '#3a5aa8', '#f2c42a', '#a83a7a']));
  painter('nm_shop4', shop(9, '#3a5aa8', '#e0f0ff', ['#2a2a3a', '#c8c8d0', '#3af0ff', '#ff3a8a']));
  painter('nm_shop5', shop(13, '#a83a7a', '#ffd8e8', ['#ff8ab8', '#f2f2ee', '#c8a8ff', '#e8c858']));
  painter('nm_shop6', shop(17, '#d8642a', '#ffe8c0', ['#8a5a2a', '#e8c858', '#6a3a2a', '#d84a3a']));

  function blade(seed, colour) {
    return function (c) {
      var rnd = seeded(seed);
      c.fillStyle = '#120e18'; c.fillRect(0, 0, S, S);
      c.save();
      c.shadowColor = colour; c.shadowBlur = 8;
      c.strokeStyle = colour; c.lineWidth = 4; c.strokeRect(6, 6, S - 12, S - 12);
      for (var g = 0; g < 3; g++) glyph(c, S * 0.2, 14 + g * 36, S * 0.6, 30, rnd, '#ffffff', 6);
      for (g = 0; g < 3; g++) glyph(c, S * 0.2, 14 + g * 36, S * 0.6, 30, seeded(seed + g), colour, 3);
      c.restore();
    };
  }
  painter('nm_glyph1', blade(101, '#ff3a8a'));
  painter('nm_glyph2', blade(103, '#3af0ff'));
  painter('nm_glyph3', blade(107, '#ffe23a'));
  painter('nm_glyph4', blade(109, '#7aff5a'));
  painter('nm_glyph5', blade(113, '#ff6a2a'));
  painter('nm_glyph6', blade(127, '#c84aff'));

  function roofsign(seed, colour, back) {
    return function (c) {
      var rnd = seeded(seed);
      c.fillStyle = back; c.fillRect(0, 0, S, S);
      c.save();
      c.shadowColor = colour; c.shadowBlur = 10;
      c.strokeStyle = colour; c.lineWidth = 5; c.strokeRect(5, 5, S - 10, S - 10);
      for (var g = 0; g < 3; g++) glyph(c, 12 + g * 36, S * 0.22, 30, S * 0.56, rnd, colour, 7);
      c.restore();
    };
  }
  painter('nm_roofsign1', roofsign(201, '#ff3a8a', '#1a0a14'));
  painter('nm_roofsign2', roofsign(203, '#3af0ff', '#08141a'));
  painter('nm_roofsign3', roofsign(207, '#ffe23a', '#18140a'));
  painter('nm_roofsign4', roofsign(209, '#7aff5a', '#0a180c'));

  painter('nm_screen', function (c) {
    var g = c.createLinearGradient(0, 0, S, S);
    g.addColorStop(0, '#ff3a8a'); g.addColorStop(1, '#5a2ae8');
    c.fillStyle = g; c.fillRect(0, 0, S, S);
    // a cartoon cat waving a bubble tea
    c.fillStyle = '#fff4e8';
    c.beginPath(); c.arc(44, 70, 30, 0, TAU); c.fill();
    c.beginPath(); c.moveTo(18, 54); c.lineTo(22, 26); c.lineTo(40, 44); c.fill();
    c.beginPath(); c.moveTo(70, 54); c.lineTo(66, 26); c.lineTo(48, 44); c.fill();
    c.fillStyle = '#2a1a2a';
    c.beginPath(); c.arc(34, 66, 4, 0, TAU); c.arc(54, 66, 4, 0, TAU); c.fill();
    c.fillStyle = '#ff7aa8'; c.beginPath(); c.arc(44, 76, 3, 0, TAU); c.fill();
    c.fillStyle = '#f2d8a8'; c.fillRect(84, 50, 24, 40);
    c.fillStyle = '#5a3a2a'; for (var i = 0; i < 5; i++) { c.beginPath(); c.arc(88 + i * 4, 84, 2.4, 0, TAU); c.fill(); }
    c.fillStyle = '#ffffff'; c.fillRect(94, 36, 4, 18);
    c.save(); c.shadowColor = '#ffffff'; c.shadowBlur = 6;
    c.fillStyle = '#ffffff'; c.font = 'bold 15px sans-serif'; c.textAlign = 'center'; c.fillText('BOBA!', 96, 112);
    c.restore();
  });
  painter('nm_scenery', function (c) {
    var g = c.createLinearGradient(0, 0, 0, S);
    g.addColorStop(0, '#1a2a5a'); g.addColorStop(1, '#4a6a9a');
    c.fillStyle = g; c.fillRect(0, 0, S, S);
    c.fillStyle = '#fff4d0'; c.beginPath(); c.arc(92, 30, 14, 0, TAU); c.fill();
    c.fillStyle = '#2a3a5a';
    c.beginPath(); c.moveTo(0, 96); c.lineTo(30, 52); c.lineTo(52, 78); c.lineTo(80, 44); c.lineTo(128, 90); c.lineTo(128, 128);
    c.lineTo(0, 128); c.fill();
    c.fillStyle = '#1a2a3a';
    c.beginPath(); c.moveTo(0, 110); c.lineTo(40, 84); c.lineTo(70, 100); c.lineTo(100, 80); c.lineTo(128, 104); c.lineTo(128, 128);
    c.lineTo(0, 128); c.fill();
    c.fillStyle = 'rgba(255,255,255,0.5)';
    c.beginPath(); c.ellipse(36, 40, 20, 5, 0, 0, TAU); c.ellipse(100, 64, 16, 4, 0, 0, TAU); c.fill();
  });
  painter('nm_pagoda', function (c) {
    c.fillStyle = '#8a1a1e'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#e8b23a'; c.fillRect(0, 0, S, 10);
    c.fillStyle = '#ffd88a'; c.fillRect(34, 24, 60, 90);
    c.strokeStyle = '#8a1a1e'; c.lineWidth = 4;
    for (var i = 1; i < 4; i++) { c.beginPath(); c.moveTo(34 + i * 15, 24); c.lineTo(34 + i * 15, 114); c.stroke(); }
    for (i = 1; i < 6; i++) { c.beginPath(); c.moveTo(34, 24 + i * 15); c.lineTo(94, 24 + i * 15); c.stroke(); }
    c.fillStyle = '#5a1014'; c.fillRect(0, S - 8, S, 8);
  });
  painter('nm_lobby', function (c) {
    c.fillStyle = '#ffe8b8'; c.fillRect(0, 0, S, S);
    c.fillStyle = '#e8b23a'; c.fillRect(0, 0, S, 12); c.fillRect(0, 0, 6, S); c.fillRect(S - 6, 0, 6, S);
    c.fillStyle = 'rgba(80,50,20,0.35)';
    for (var i = 0; i < 4; i++) c.fillRect(12 + i * 28, 16, 2, S - 16);
    c.fillStyle = '#a8182a'; c.fillRect(40, S - 16, 48, 16);
    c.fillStyle = '#2a2a3a'; c.fillRect(96, 70, 10, 38);
    c.beginPath(); c.arc(101, 64, 6, 0, TAU); c.fill();
  });

  // ========================================================= the dragon
  /* The dragon dance, as the world's sweep draws it for this line (its
     server side is the sweep, style "dragon"): drawn along Dragon Avenue
     from where the server says its head has got to. */
  var Twists = global.RailTwists || (global.RailTwists = {});
  Twists.sweepLooks = Twists.sweepLooks || {};

  /* Somebody in the pen's frame: one of the map's mannequins
     (static/js/game/mannequin.js), in whatever hat and kit ``o`` says and
     doing whatever its pose says.  Without that module there is nobody to
     draw, rather than somebody drawn wrong. */
  function person(pen, f, o) {
    var M = global.Mannequin;
    return M && o ? M.draw(pen, f, o) : null;
  }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function ease(v, want, rate, dt) { return v + (want - v) * (1 - Math.exp(-rate * dt)); }
  function mix(a, b, k) { return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; }
  function midOf(a, b) { return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]; }
  function facing(a, b) { return Math.atan2(b[0] - a[0], b[2] - a[2]); }
  function wrap(a) {
    while (a > Math.PI) a -= TAU;
    while (a < -Math.PI) a += TAU;
    return a;
  }
  /* The trunk frame a mannequin drawn in ``f`` with pose ``o`` will have,
     so a hand can be aimed at something in the world. */
  function trunkOf(f, o) {
    var Rg = global.Rigs, B = global.Mannequin.body();
    var g = o.scale && o.scale !== 1 ? Rg.child(f, [0, 0, 0], 0, 0, 0, o.scale) : f;
    var waist = o.sit === 'chair' ? (o.seat === undefined ? 1.2 : o.seat) + B.leg.size[2] / 2 : B.waist + (o.bob || 0);
    var P = Rg.child(g, [0, waist, 0], 0, o.hipTurn || 0, 0);
    return Rg.child(P, [0, 0, 0], o.lean || 0, o.twist || 0, o.sway || 0);
  }
  function inFrame(F, w) {
    var l = global.Rigs.local(F, [w[0] - F.p[0], w[1] - F.p[1], w[2] - F.p[2]]);
    return [l[0] / F.s, l[1] / F.s, l[2] / F.s];
  }
  /* Where on the line from world point a to b a straight arm from the
     ``side`` shoulder (1 left, -1 right) of trunk T reaches (the point
     nearer b), in T's own coords: what aimL / aimR take. */
  function reachOn(T, side, a, b) {
    var B = global.Mannequin.body(), R = B.arm.size[1] - 0.12;
    var A = inFrame(T, a), C = inFrame(T, b), S = [side * B.arm.x, B.arm.y, 0];
    var d = [C[0] - A[0], C[1] - A[1], C[2] - A[2]], m = [A[0] - S[0], A[1] - S[1], A[2] - S[2]];
    var qa = d[0] * d[0] + d[1] * d[1] + d[2] * d[2], qb = 2 * (d[0] * m[0] + d[1] * m[1] + d[2] * m[2]);
    var qc = m[0] * m[0] + m[1] * m[1] + m[2] * m[2] - R * R, disc = qb * qb - 4 * qa * qc;
    var u = clamp(disc < 0 ? -qb / (2 * qa) : (-qb + Math.sqrt(disc)) / (2 * qa), 0, 1);
    return [A[0] + d[0] * u, A[1] + d[1] * u, A[2] + d[2] * u];
  }
  function crouch(k) { return { ll: -k, rl: -k, lk: 2 * k, rk: 2 * k, bob: -2.0 * (1 - Math.cos(k)) }; }
  /* A rod through two world points, carried on past each end. */
  function through(pen, a, b, back, on, w, colour) {
    var d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(d[0], d[1], d[2]) || 1;
    var e = [b[0] + d[0] / l * on, b[1] + d[1] / l * on, b[2] + d[2] / l * on];
    pen.rod([a[0] - d[0] / l * back, a[1] - d[1] / l * back, a[2] - d[2] / l * back], e, w, colour);
    return e;
  }

  // ---- what the night market's people wear and carry
  /* An open-face scooter helmet. */
  function helmet(pen, top, o) {
    var M = global.Mannequin, c = o.hatColour || '#e83a3a';
    M.place(pen, top, 'hemi', [0, -0.42, 0], [1.9, 2.0, 1.86], c, [0, 0, 0]);
    pen.part(top, 'rbox', [0, -0.55, 0], [1.62, 0.22, 1.56], M.shade(c, -0.25));
  }
  /* The White Snake's phoenix crown: gold, a pompom or two, the long
     pheasant plumes swaying up and back. */
  function phoenix(pen, top, o) {
    var t = o.t || 0;
    pen.part(top, 'rbox', [0, -0.2, 0], [1.6, 0.42, 1.54], '#e8b23a', { m: 'metal' });
    pen.part(top, 'sph', [0, 0.14, 0.5], [0.42, 0.42, 0.42], '#ff3a8a');
    pen.part(top, 'sph', [0.6, -0.05, 0.42], [0.28, 0.28, 0.28], '#f2f2f8');
    pen.part(top, 'sph', [-0.6, -0.05, 0.42], [0.28, 0.28, 0.28], '#f2f2f8');
    if (pen.near === false) return;
    for (var s = -1; s <= 1; s += 2) {
      var pl = global.Rigs.child(top, [s * 0.35, 0.1, -0.1], -0.55 + Math.sin(t * 1.7 + s) * 0.12, 0, s * 0.35);
      pen.part(pl, 'box', [0, 1.6, 0], [0.1, 3.2, 0.1], '#c8a050');
    }
  }
  /* The scholar's black hat, its two wings out at the back. */
  function scholar(pen, top) {
    pen.part(top, 'rbox', [0, 0.02, 0], [1.6, 0.62, 1.54], '#1a1a2a');
    pen.part(top, 'rbox', [0, 0.42, -0.2], [1.2, 0.42, 0.9], '#1a1a2a');
    for (var s = -1; s <= 1; s += 2) pen.part(top, 'box', [s * 1.15, 0.2, -0.55], [1.0, 0.16, 0.05], '#1a1a2a', { rz: s * 0.15 });
  }
  /* Water sleeves: the opera's long white silk falling from the hand,
     flicked out and drifting down. */
  function sleeve(colour) {
    return function (pen, h, o, side) {
      var t = o.t || 0, fl = Math.sin(t * 1.3 + side) * 0.5;
      var g = global.Rigs.child(h, [0, 0, 0], 0.3 + fl * 0.6, 0, side * (0.2 + fl * 0.3));
      pen.part(g, 'box', [0, -0.9, 0.1], [0.5, 1.9, 0.06], colour, { a: 0.95 });
    };
  }
  var GEAR = {
    // a bowl of noodles and the chopsticks in it
    bowl: function (pen, h) {
      pen.part(h, 'cyl', [0, 0.12, 0.35], [0.7, 0.34, 0.7], '#f2f2ee');
      pen.part(h, 'cyl', [0, 0.27, 0.35], [0.62, 0.04, 0.62], '#e8c858');
      pen.part(h, 'box', [0.12, 0.6, 0.35], [0.04, 0.8, 0.04], '#c8a060', { rz: 0.3 });
    },
    chopsticks: function (pen, h) {
      pen.part(h, 'box', [0.04, 0.05, 0.6], [0.04, 0.04, 1.0], '#c8a060', { rx: 0.25 });
      pen.part(h, 'box', [-0.04, 0.05, 0.6], [0.04, 0.04, 1.0], '#c8a060', { rx: 0.35 });
    },
    // a bubble tea in its tall cup, the fat straw
    bubbletea: function (pen, h, o) {
      pen.part(h, 'cyl', [0, 0.25, 0.3], [0.4, 0.8, 0.4], o.propColour || '#e8c858', { a: 0.9 });
      pen.part(h, 'cyl', [0, 0.02, 0.3], [0.36, 0.2, 0.36], '#2a1a1a');
      pen.part(h, 'cyl', [0.06, 0.82, 0.3], [0.1, 0.5, 0.1], '#f2f2ee');
    },
    // a skewer of something off the grill
    skewer: function (pen, h) {
      pen.part(h, 'cyl', [0, 0.45, 0.3], [0.05, 1.1, 0.05], '#c8a060');
      for (var k = 0; k < 3; k++) pen.part(h, 'sph', [0, 0.45 + k * 0.25, 0.3], [0.24, 0.22, 0.24], '#a8542a');
    },
    // a paper shopping bag in a market colour
    bag: function (pen, h, o) {
      pen.part(h, 'box', [0, -0.62, 0.1], [0.8, 0.9, 0.5], o.propColour || '#e83a3a');
      pen.part(h, 'box', [0, -0.13, 0.1], [0.06, 0.2, 0.3], '#2a2a2a');
    },
    // a wok ladle
    ladle: function (pen, h) {
      pen.part(h, 'cyl', [0, -0.1, 0.55], [0.07, 1.1, 0.07], '#8a8a8a', { m: 'metal', rx: Math.PI / 2 + 0.5 });
      pen.part(h, 'sph', [0, -0.42, 1.05], [0.36, 0.2, 0.36], '#9a9a9a', { m: 'metal' });
    },
    // a drumstick
    stick: function (pen, h) {
      pen.part(h, 'cyl', [0, 0.05, 0.5], [0.08, 1.0, 0.08], '#c8a060', { rx: Math.PI / 2 - 0.3 });
    },
    // a cymbal, held flat to the other
    cymbal: function (pen, h, o, side) {
      pen.part(h, 'cyl', [-side * 0.25, 0.1, 0.3], [1.5, 0.1, 1.5], '#e8b23a', { m: 'metal', rz: side * 1.35 });
    },
    // a songbird's bamboo cage, out for an airing
    cage: function (pen, h) {
      pen.part(h, 'box', [0, -0.2, 0.25], [0.05, 0.4, 0.05], '#6a4a2a');
      pen.part(h, 'cyl', [0, -1.0, 0.25], [1.0, 1.2, 1.0], '#c8a060', { a: 0.5 });
      pen.part(h, 'cyl', [0, -1.62, 0.25], [1.06, 0.1, 1.06], '#6a4a2a');
      pen.part(h, 'cone', [0, -0.32, 0.25], [1.06, 0.4, 1.06], '#6a4a2a');
      pen.part(h, 'sph', [0, -1.1, 0.25], [0.3, 0.26, 0.4], '#f2c42a');
    },
    // a walking stick
    cane: function (pen, h) {
      pen.part(h, 'cyl', [0, -0.95, 0.2], [0.1, 2.0, 0.1], '#5a3a22');
    }
  };

  var DRAGON_TEXT = {
    busy: 'The dragon is dancing on the avenue', call: 'Hold <b>E</b> to strike the gong &mdash; start the dragon dance now',
    due: 'The dragon dances in ', wire: 'The drummers are getting their breath &bull; try again in a moment',
    clearing: 'The dragon is dancing off down the avenue',
    by: '<b>The dragon is dancing by</b> &bull; both crossings shut',
    coming: '<b>DRAGON DANCE</b> &bull; crossings shut &bull; get off Dragon Avenue',
    next: 'The dragon dances in ', open: ' &bull; the gongs are ready',
    calledUs: 'DRAGON DANCE ON THEM', calledThem: 'THEY STRUCK THE GONG',
    calledBy: ' struck the gong', loose: 'DRAGON DANCE!',
    looseSub: 'The crossings are shut &bull; get off Dragon Avenue',
    beat: 'OUTDANCED THE DRAGON!', beatThem: 'THEY OUTDANCED THE DRAGON', held: 'HELD FOR THE DRAGON',
    label: 'Striking the gong'
  };

  Twists.sweepLooks.dragon = (function () {
    var N = 20, GAPS = 3.0;
    var sparks = [], puffs = [], bits = [], crackAt = 0, cymAt = 0, roarAt = 0, bitAt = 0;
    var COLS = ['#e8b23a', '#d8282a', '#e8b23a', '#2a9a5a', '#d8282a'];

    function place(api, back, lat, flip) {
      var main = api.main(), show = api.show();
      var s = api.travel(api.head() - back);
      if (s < show[0] - 4 || s > show[1] + 4) return null;
      var at = main.at(s), l = lat * (flip ? -1 : 1);
      return { x: at[0] + Math.cos(at[2]) * l, y: at[3] || 0, z: at[1] - Math.sin(at[2]) * l, yaw: at[2] + (flip ? Math.PI : 0) };
    }

    function particles(r, dt) {
      sparks = sparks.filter(function (q) {
        q.t += dt;
        if (q.t > q.life) return false;
        q.vy -= 18 * dt; q.x += q.vx * dt; q.y += q.vy * dt; q.z += q.vz * dt;
        r.pushRaw('box', q.x, q.y, q.z, 0, q.t * 9, 0, 0.35, 0.35, 0.35, q.c, 1, 0, 2, 1, null);
        return true;
      });
      puffs = puffs.filter(function (q) {
        q.t += dt;
        if (q.t > 2.4) return false;
        var k = q.t / 2.4, size = q.s * (1 + k * 2.2);
        r.pushRaw('sph', q.x, q.y + q.t * 2.2, q.z, 0, 0, 0, size, size * 0.8, size, [0.75, 0.72, 0.8], 0.55 * (1 - k), 0, 0, 0, null);
        return true;
      });
      bits = bits.filter(function (q) {
        q.t += dt;
        if (q.t > 4) return false;
        q.y -= dt * 1.6; q.x += Math.sin(q.t * 3 + q.ph) * dt * 1.2;
        r.pushRaw('box', q.x, q.y, q.z, q.t * 4, q.t * 3, 0, 0.4, 0.05, 0.3, q.c, 1, 0, 2, 0.6, null);
        return true;
      });
      if (sparks.length > 400) sparks.splice(0, sparks.length - 400);
      if (puffs.length > 120) puffs.splice(0, puffs.length - 120);
      if (bits.length > 300) bits.splice(0, bits.length - 300);
    }

    function crackers(x, y, z) {
      for (var i = 0; i < 14; i++) {
        var a = Math.random() * TAU, v = 3 + Math.random() * 5;
        sparks.push({ x: x, y: y, z: z, vx: Math.cos(a) * v, vy: 4 + Math.random() * 6, vz: Math.sin(a) * v, t: 0,
                      life: 0.4 + Math.random() * 0.5, c: Math.random() < 0.5 ? [1, 0.85, 0.3] : [1, 0.3, 0.2] });
      }
      puffs.push({ x: x, y: y + 0.5, z: z, t: 0, s: 1.6 + Math.random() });
    }

    function draw(r, time, dt, api) {
      var st = api.state();
      particles(r, dt);
      if (st.phase !== 'run' || !api.main() || !global.Rigs) return;
      var Rg = global.Rigs, frame = Rg.frame, child = Rg.child;
      var flip = (st.dir || 1) < 0;
      var ctx = api.ctx, cam = ctx.client.cameraPosition ? ctx.client.cameraPosition() : null;
      var eye = cam && cam.eye ? cam.eye : ctx.client.local.pos;
      var pen = new Rg.Pen(r);
      pen.eye = eye;
      // the body's line: each length's lift and sway
      var pts = [];
      for (var i = 0; i <= N; i++) {
        var back = 4.0 + i * GAPS, sway = Math.sin(time * 2.1 - i * 0.42) * 2.6;
        var p = place(api, back, sway, flip);
        if (p) p.y += 4.8 + Math.sin(time * 3.0 - i * 0.55) * 1.4 - (i > N - 3 ? (i - N + 3) * 0.4 : 0);
        pts.push(p);
      }
      /* A dancer under a pole of the dragon: running with it, both hands
         up the pole, the arms going up and down with the body's wave. */
      function poleDancer(f, top, back, colour, w) {
        if (!M || !near(top)) { pen.rod(Rg.point(f, [0, 6.0, 0]), top, w, '#6a4a2a'); return; }
        var o = M.merge(M.run(stride(back), 0.7), { hat: 'headband', hatColour: colour, t: time, nod: -0.3 });
        var T = trunkOf(f, o), foot = [top[0], f.p[1] + 1.5, top[2]];
        o.aimL = reachOn(T, 1, foot, top); o.aimR = reachOn(T, -1, foot, top);
        var fr = person(pen, f, o);
        if (fr) pen.rod(midOf(fr.hand.l.p, fr.hand.r.p), top, w, '#6a4a2a');
      }
      // the pearl out in front, swung on its pole, the dancer chasing it
      // the dancers run with the dragon: each one's stride matched to the
      // ground it covers (the avenue at the dragon's own speed), in
      // headbands of the dragon's colours
      var M = global.Mannequin, h0 = api.head();
      function stride(back) { return (h0 - back) / 5.15 * TAU; }
      function near(p) { pen.near = Math.hypot(p[0] - eye[0], p[2] - eye[2]) < 160; return pen.near; }
      /* A dancer under a pole of the dragon: running with it, both hands
         up the pole, the arms going up and down with the body's wave. */
      function poleDancer(f, top, back, colour, w) {
        if (!M || !near(top)) { pen.rod(Rg.point(f, [0, 6.0, 0]), top, w, '#6a4a2a'); return; }
        var o = M.merge(M.run(stride(back), 0.7), { hat: 'headband', hatColour: colour, t: time, nod: -0.3 });
        var T = trunkOf(f, o), foot = [top[0], f.p[1] + 1.5, top[2]];
        o.aimL = reachOn(T, 1, foot, top); o.aimR = reachOn(T, -1, foot, top);
        var fr = person(pen, f, o);
        if (fr) pen.rod(midOf(fr.hand.l.p, fr.hand.r.p), top, w, '#6a4a2a');
      }
      // the pearl out in front, swung on its pole, the dancer chasing it
      var lead = place(api, -6.0, Math.sin(time * 1.7) * 1.5, flip);
      if (lead) {
        var lf = frame([lead.x, lead.y, lead.z], lead.yaw);
        var pearl = [lead.x + Math.sin(time * 3.2) * 2.2, lead.y + 8.2 + Math.cos(time * 3.2) * 1.2, lead.z + Math.cos(lead.yaw) * 2.0];
        if (M) {
          near(pearl);
          var o = M.merge(M.run(stride(-6.0), 0.7), { hat: 'headband', hatColour: '#c8282a', t: time, nod: -0.35 });
          var T = trunkOf(lf, o), butt = Rg.point(lf, [0.3, 1.2, 0.2]);
          o.aimR = reachOn(T, -1, butt, pearl); o.aimL = reachOn(T, 1, butt, pearl);
          var fr = person(pen, lf, o);
          if (fr) through(pen, fr.hand.r.p, pearl, 0.6, 0, 0.16, '#8a6a3a');
        } else {
          pen.rod(Rg.point(lf, [1.0, 6.0, 0.3]), pearl, 0.16, '#8a6a3a');
        }
        pen.part(frame(pearl, time), 'sph', [0, 0, 0], [1.7, 1.7, 1.7], '#fff2c8', { m: 'neon' });
        pen.part(frame(pearl, 0), 'sph', [0, 0, 0], [3.4, 3.4, 3.4], '#ffe08a', { m: 'neon', a: 0.25 });
      }
      // the head
      var hp = pts[0], nx = pts[1];
      if (hp) {
        var hyaw = nx ? Math.atan2(hp.x - nx.x, hp.z - nx.z) : hp.yaw;
        var hf = child(frame([hp.x, hp.y, hp.z], hyaw), [0, 0, 0], -0.15 + Math.sin(time * 4) * 0.18, Math.sin(time * 2.3) * 0.3, 0);
        pen.part(hf, 'box', [0, 0, 0.6], [3.4, 2.6, 4.2], '#d8282a');
        pen.part(hf, 'box', [0, 1.4, 0.2], [3.0, 0.6, 3.6], '#e8b23a');
        pen.part(hf, 'box', [0, -0.3, 2.9], [2.8, 1.6, 1.6], '#e8b23a');
        var jaw = child(hf, [0, -1.0, 1.6], 0.25 + Math.abs(Math.sin(time * 5)) * 0.4, 0, 0);
        pen.part(jaw, 'box', [0, -0.3, 1.1], [2.6, 0.6, 2.6], '#d8282a');
        for (var tth = -1; tth <= 1; tth += 2) pen.part(jaw, 'box', [tth * 0.9, 0.2, 2.2], [0.3, 0.5, 0.3], '#ffffff');
        pen.part(hf, 'box', [0, -1.1, 2.4], [2.4, 0.3, 1.2], '#ff6a8a');
        for (var e = -1; e <= 1; e += 2) {
          pen.part(hf, 'sph', [e * 1.1, 0.6, 2.4], [0.9, 0.9, 0.9], '#ffffff', { m: 'neon' });
          pen.part(hf, 'sph', [e * 1.15, 0.6, 2.75], [0.45, 0.45, 0.45], '#1a1a1a');
          pen.part(child(hf, [e * 0.9, 1.6, -0.6], -0.9, 0, e * 0.35), 'box', [0, 1.4, 0], [0.4, 2.8, 0.4], '#e8b23a');
          pen.rod(Rg.point(hf, [e * 1.4, -0.3, 3.4]), Rg.point(hf, [e * (3.6 + Math.sin(time * 3 + e) * 0.5), -1.6, 4.2]), 0.12, '#ffe08a');
          for (var m = 0; m < 3; m++) pen.part(hf, 'box', [e * 1.9, 0.4 - m * 0.8, -0.8 - m * 0.4], [0.5, 1.0, 1.4], m % 2 ? '#ff6a2a' : '#e8b23a');
        }
        pen.part(hf, 'box', [0, -2.0, 0.6], [1.0, 1.4, 0.6], '#f2f2ee');
        // the head's dancer, carrying it high
        var hd = place(api, 4.0, 0, flip);
        if (hd) {
          var df = frame([hp.x - Math.sin(hd.yaw) * 1.1, hd.y, hp.z - Math.cos(hd.yaw) * 1.1], hd.yaw);
          poleDancer(df, [hp.x, hp.y - 1.0, hp.z], 4.0, '#e8b23a', 0.2);
        }
      }
      // the body: length on length of scales, a fin along the spine, a
      // fringe below; a dancer under every pole
      for (i = 1; i <= N; i++) {
        var a = pts[i - 1], b2 = pts[i];
        if (!a || !b2) continue;
        var col = COLS[i % COLS.length], w = i > N - 4 ? 2.4 - (i - N + 4) * 0.45 : 2.4;
        pen.rod([a.x, a.y, a.z], [b2.x, b2.y, b2.z], w, col);
        var mid = [(a.x + b2.x) / 2, (a.y + b2.y) / 2, (a.z + b2.z) / 2], syaw = Math.atan2(a.x - b2.x, a.z - b2.z);
        var sf = frame(mid, syaw);
        pen.part(sf, 'box', [0, w * 0.55, 0], [0.3, 0.9, 1.6], '#d8282a');
        if (pen.near || Math.hypot(mid[0] - eye[0], mid[2] - eye[2]) < 120) {
          pen.part(sf, 'box', [0, -w * 0.5, 0], [w * 0.9, 0.5, GAPS * 0.8], '#f2f2ee', { a: 0.9 });
          pen.part(sf, 'box', [w * 0.46, 0, 0], [0.1, w * 0.5, GAPS * 0.6], i % 2 ? '#ffe08a' : '#2a9a5a', { m: 'neon' });
          pen.part(sf, 'box', [-w * 0.46, 0, 0], [0.1, w * 0.5, GAPS * 0.6], i % 2 ? '#ffe08a' : '#2a9a5a', { m: 'neon' });
        }
        if (i % 2 === 0 || i === N) {
          var gnd = place(api, 4.0 + i * GAPS, 0, flip);
          if (gnd) {
            // a pace behind the pole, so it is out in front of the face
            var pf = frame([b2.x - Math.sin(gnd.yaw) * 0.9, gnd.y, b2.z - Math.cos(gnd.yaw) * 0.9], gnd.yaw);
            poleDancer(pf, [b2.x, b2.y - w * 0.4, b2.z], 4.0 + i * GAPS, i % 4 ? '#d8282a' : '#e8b23a', 0.18);
          }
        }
      }
      // the tail's tuft
      var tl = pts[N];
      if (tl) {
        for (var q = 0; q < 4; q++) {
          pen.part(frame([tl.x, tl.y, tl.z], time * 2 + q), 'box', [0, 0, -1.2], [0.3, 1.4, 2.4], q % 2 ? '#e8b23a' : '#d8282a', { rz: q * 0.8 });
        }
      }
      // the drum cart and its band behind
      var cart = place(api, 4.0 + N * GAPS + 8.0, 0, flip);
      if (cart) {
        var cf = frame([cart.x, cart.y, cart.z], cart.yaw);
        pen.part(cf, 'box', [0, 1.4, 0], [3.6, 1.2, 5.0], '#a8182a');
        for (var wx = -1; wx <= 1; wx += 2) for (var wz = -1; wz <= 1; wz += 2) {
          pen.part(cf, 'cyl', [wx * 1.9, 0.8, wz * 1.8], [1.6, 0.3, 1.6], '#2a2a2a', { rz: Math.PI / 2 });
        }
        pen.part(cf, 'cyl', [0, 3.6, 0.4], [3.4, 3.0, 3.4], '#c8282a', { rx: Math.PI / 2 });
        pen.part(cf, 'cyl', [0, 3.6, 2.0], [3.0, 0.1, 3.0], '#f2e8d0', { rx: Math.PI / 2 });
        // the drummer up on the cart behind the big drum, a stick in each
        // hand coming down on its head in turn
        var beatL = Math.max(0, Math.sin(time * 7.4)), beatR = Math.max(0, -Math.sin(time * 7.4));
        if (M && near([cart.x, 0, cart.z])) {
          person(pen, child(cf, [0, 2.0, -1.95], 0, 0, 0), {
            hat: 'headband', hatColour: '#d8282a', t: time, hold: GEAR.stick, holdL: GEAR.stick, nod: 0.15, lean: 0.06,
            aimL: [0.5, 0.25 + beatL * 1.1, 0.95 - beatL * 0.4], aimR: [-0.5, 0.25 + beatR * 1.1, 0.95 - beatR * 0.4],
            tip: 0.6 - beatR * 0.8, tipL: 0.6 - beatL * 0.8
          });
        }
        // the cymbals, walking alongside the cart and crashing together
        var cym = place(api, 4.0 + N * GAPS + 14.0, 3.0, flip);
        if (cym && M && near([cym.x, 0, cym.z])) {
          var yf = frame([cym.x, cym.y, cym.z], cym.yaw), clash = Math.abs(Math.sin(time * 3.7));
          var oc = M.merge(M.run(stride(4.0 + N * GAPS + 14.0), 0.7), { hat: 'headband', hatColour: '#e8b23a', t: time,
                                                                          hold: GEAR.cymbal, holdL: GEAR.cymbal });
          oc.aimL = [0.42 + clash * 0.8, 1.7, 1.55 - clash * 0.3]; oc.aimR = [-0.42 - clash * 0.8, 1.7, 1.55 - clash * 0.3];
          person(pen, yf, oc);
        }
      }
      // firecrackers going off along the way, confetti behind
      crackAt -= dt;
      if (crackAt <= 0 && hp && Math.hypot(hp.x - eye[0], hp.z - eye[2]) < 220) {
        crackAt = 0.35 + Math.random() * 0.5;
        var side = Math.random() < 0.5 ? -1 : 1;
        var cp = place(api, 2.0 + Math.random() * 20, side * (5.5 + Math.random() * 2), flip);
        if (cp) crackers(cp.x, cp.y + 0.6, cp.z);
      }
      bitAt -= dt;
      while (bitAt <= 0 && cart) {
        bitAt += 0.05;
        bits.push({ x: cart.x + (Math.random() - 0.5) * 10, y: cart.y + 9 + Math.random() * 4, z: cart.z + (Math.random() - 0.5) * 10,
                    t: 0, ph: Math.random() * 6, c: [[1, 0.3, 0.4], [1, 0.85, 0.3], [0.3, 0.9, 1], [0.6, 1, 0.4]][Math.floor(Math.random() * 4)] });
      }
    }

    function sounds(time, api) {
      var st = api.state();
      if (st.phase !== 'run' || !api.main()) return;
      var ctx = api.ctx, audio = ctx.client.audio, me = ctx.client.local.pos;
      var flip = (st.dir || 1) < 0, hp = place(api, 4.0, 0, flip);
      if (!hp) return;
      var d = Math.hypot(hp.x - me[0], hp.z - me[2]);
      if (d < 200 && time - cymAt > 1.7) { cymAt = time; audio.play('rr_nm_cymbal', { volume: Math.max(0.1, 0.6 * (1 - d / 200)) }); }
      if (d < 160 && time - crackAt > 0 && Math.random() < 0.02) audio.play('rr_nm_crackers', { volume: Math.max(0.1, 0.7 * (1 - d / 160)) });
      if (d < 260 && time - roarAt > 6) { roarAt = time; audio.play('rr_nm_gong', { volume: Math.max(0.1, 0.5 * (1 - d / 260)) }); }
    }

    return { draw: draw, sounds: sounds, text: DRAGON_TEXT, held: 'dragon', bell: ['rr_nm_drum', 0.42],
             alarm: 'rr_nm_gong', beat: 'rr_nm_crackers', stripes: [[0.85, 0.1, 0.1], [0.95, 0.78, 0.2]] };
  })();

  // ============================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash;

    function players(ctx) { return ctx.players ? ctx.players() : []; }
    function nearest(ctx, at) {
      var best = null, bd = 1e9;
      players(ctx).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - at[0], pl.pos[2] - at[2]);
        if (d < bd) { bd = d; best = pl; }
      });
      return { p: best, d: bd };
    }
    function sweepState(ctx) {
      var tw = ctx.twist ? ctx.twist() : null;
      return (tw && tw.sweep) || { phase: 'idle' };
    }
    function far(pen, p, d) { return pen.eye && Math.hypot(p[0] - pen.eye[0], p[2] - pen.eye[2]) > d; }

    // ---- strings of red lanterns, swaying, slung between two points
    Rigs.register('nm_lanterns', function (spec) {
      var a = spec.p, b = spec.q || spec.p, n = spec.n || 8, L = Math.hypot(b[0] - a[0], b[2] - a[2]);
      return {
        radius: L / 2 + 60, at: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2],
        draw: function (pen, t) {
          var prev = a;
          for (var i = 1; i <= n; i++) {
            var u = i / (n + 1), sag = Math.sin(u * Math.PI) * (1.0 + L * 0.03);
            var p = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - sag, a[2] + (b[2] - a[2]) * u];
            if (pen.near) pen.rod(prev, p, 0.06, '#2a2a2a');
            prev = p;
            var sw = Math.sin(t * 1.4 + i * 0.9 + a[0] * 0.1) * 0.18;
            var f = child(frame(p, 0), [0, 0, 0], sw, 0, sw * 0.6);
            pen.part(f, 'box', [0, -0.5, 0], [0.12, 0.9, 0.12], '#2a2a2a');
            pen.part(f, 'sph', [0, -1.6, 0], [1.2, 1.4, 1.2], i % 5 === 2 ? '#ffc83a' : '#ff2a2a', { m: 'neon' });
            pen.part(f, 'cyl', [0, -0.85, 0], [0.8, 0.2, 0.8], '#e8b23a', { m: 'metal' });
            pen.part(f, 'cyl', [0, -2.35, 0], [0.8, 0.2, 0.8], '#e8b23a', { m: 'metal' });
            if (pen.near) pen.part(f, 'box', [0, -2.9, 0], [0.12, 0.8, 0.12], '#ffc83a');
          }
          if (pen.near) pen.rod(prev, b, 0.06, '#2a2a2a');
        }
      };
    });

    // ---- steam off the steamers and the soup pots
    Rigs.register('nm_steam', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 60,
        draw: function (pen, t) {
          if (far(pen, spec.p, 140)) return;
          for (var i = 0; i < 5; i++) {
            var u = (t * 0.45 + i / 5 + seed * 0.17) % 1, p = spec.p;
            pen.part(frame([p[0] + Math.sin(i * 2.3 + t * 0.6) * 0.6 + u * 1.2, p[1] + 0.5 + u * 6, p[2] + Math.cos(i * 1.7) * 0.6], 0),
                     'sph', [0, 0, 0], [0.8 + u * 2.4, 0.7 + u * 2, 0.8 + u * 2.4], '#f2f2f6', { a: 0.5 * (1 - u) });
          }
        }
      };
    });

    // ---- a cook at a wok: tossing, and now and then the oil catching
    // and the flames roaring up out of it -- the cook behind the counter
    // (where the map puts him), the wok's handle in his left hand, the
    // ladle going in his right
    Rigs.register('nm_wok', function (spec, ctx) {
      var seed = spec.seed || 0, heard = -10, off = spec.cook || [0, -2.0];
      var p0 = spec.p, cookAt = [p0[0] + off[0], spec.floor === undefined ? p0[1] - 1.2 : spec.floor, p0[2] + off[1]];
      var yaw = facing(cookAt, p0);
      return {
        radius: 60,
        draw: function (pen, t) {
          if (far(pen, spec.p, 150)) return;
          var p = spec.p, toss = Math.max(0, Math.sin(t * 3.4 + seed));
          var f = frame(p, yaw);
          pen.part(f, 'cyl', [0, -0.2, 0], [1.6, 0.6, 1.6], '#2a2a2a', { m: 'metal' });
          var wf = child(f, [0, 0.3 + toss * 0.3, 0], -toss * 0.35, 0, 0);
          pen.part(wf, 'cyl', [0, 0, 0], [2.4, 0.4, 2.4], '#1a1a1a', { m: 'metal' });
          pen.part(wf, 'box', [0, 0.1, -1.8], [0.2, 0.2, 1.6], '#6a4a2a');
          for (var k = 0; k < 4; k++) {
            var u = (t * 2.2 + k / 4) % 1;
            pen.part(frame([p[0] + Math.sin(k * 2 + t) * 0.5, p[1] + 0.8 + toss * 1.6 * (1 - u) + u * 0.4, p[2] + Math.cos(k * 1.4) * 0.5], t + k),
                     'box', [0, 0, 0], [0.3, 0.3, 0.3], ['#e8c858', '#d84a3a', '#7ac84a', '#f2f2e8'][k], {});
          }
          var flare = (t * 0.23 + seed * 0.31) % 1;
          if (flare < 0.12) {
            var k2 = flare / 0.12;
            for (var j = 0; j < 4; j++) {
              pen.part(frame([p[0] + Math.sin(j * 1.6) * 0.5, p[1] + 0.8 + k2 * 2.6 + j * 0.4, p[2] + Math.cos(j * 2.1) * 0.5], 0), 'cone',
                       [0, 0, 0], [1.4 - j * 0.25, 1.8, 1.4 - j * 0.25], j % 2 ? '#ffb02a' : '#ff5a12', { m: 'neon', a: 0.9 * (1 - k2 * 0.6) });
            }
            if (t - heard > 2 && ctx.sound && pen.eye && Math.hypot(p[0] - pen.eye[0], p[2] - pen.eye[2]) < 40) {
              heard = t; ctx.sound('rr_nm_sizzle', p, 0.7);
            }
          }
          var M = global.Mannequin;
          if (!M) return;
          var cf = frame(cookAt, yaw);
          var o = M.merge(M.idle(t, seed), { hat: seed % 2 ? 'chef' : 'bandana', hatColour: '#f2f2ee', kit: ['apron'], t: t,
                                              hold: GEAR.ladle, lean: 0.28, nod: 0.35 });
          // and back from the flare when it goes up
          if (flare < 0.12) { o.lean = -0.1; o.nod = -0.15; }
          var T = trunkOf(cf, o);
          o.aimL = inFrame(T, Rigs.point(wf, [0, 0.12, -2.45]));
          var st = t * 4 + seed;
          o.aimR = inFrame(T, Rigs.point(wf, [Math.sin(st) * 0.5 - 0.3, 0.9, Math.cos(st) * 0.4 - 0.2]));
          o.tip = -0.5;
          person(pen, cf, o);
        }
      };
    });

    // ---- the lamps and lights by the hundred: lamp-post lanterns with
    // moths, the pagoda's eave lights, arcade cabinets flashing, stone
    // lanterns glowing
    Rigs.register('nm_glows', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i], kind = q[3];
            if (far(pen, q, kind === 'eave' ? 700 : 260)) continue;
            if (kind === 'lamp') {
              for (var s = -1; s <= 1; s += 2) {
                var lp = [q[0] + s * 1.5, q[1] - 0.2, q[2]];
                pen.part(frame(lp, 0), 'sph', [0, -0.9, 0], [1.3, 1.6, 1.3], '#ff2a2a', { m: 'neon' });
                pen.part(frame(lp, 0), 'box', [0, -0.2, 0], [0.1, 0.4, 0.1], '#2a2a2a');
                if (pen.near) {
                  for (var m = 0; m < 3; m++) {
                    var a = t * (3 + m) + m * 2;
                    pen.part(frame([lp[0] + Math.cos(a) * 1.4, lp[1] - 0.9 + Math.sin(a * 1.7) * 0.6, lp[2] + Math.sin(a) * 1.4], a), 'box',
                             [0, 0, 0], [0.25, 0.05, 0.18], '#f2f0e8');
                  }
                }
              }
            } else if (kind === 'eave') {
              pen.part(frame(q, 0), 'sph', [0, 0, 0], [0.7, 0.7, 0.7], '#ffd88a', { m: 'neon' });
            } else if (kind === 'cabinet') {
              var c = ['#ff3a8a', '#3af0ff', '#ffe23a', '#7aff5a'][Math.floor(t * 2 + i) % 4];
              pen.part(frame(q, Math.PI / 2), 'box', [0, 0, 0], [1.6, 1.2, 0.1], c, { m: 'neon' });
            } else {
              pen.part(frame(q, 0), 'box', [0, 0, 0], [0.5, 0.7, 0.5], '#ffd27a', { m: 'neon', a: 0.85 + 0.15 * Math.sin(t * 2 + i) });
            }
          }
        }
      };
    });

    // ---- air-conditioners on the walls, fans whirring, the odd drip
    Rigs.register('nm_acs', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i];
            if (far(pen, q, 120)) continue;
            var yaw = { 'z+': 0, 'z-': Math.PI, 'x+': Math.PI / 2, 'x-': -Math.PI / 2 }[q[3]] || 0;
            var f = frame(q, yaw);
            pen.part(f, 'box', [0, 0, 0], [2.0, 1.2, 1.4], '#c8c8c4');
            pen.part(child(f, [0.3, 0, 0.71], 0, 0, t * 9 + i), 'box', [0, 0, 0], [0.9, 0.1, 0.05], '#4a4a4a');
            pen.part(child(f, [0.3, 0, 0.71], 0, 0, t * 9 + i + 1.57), 'box', [0, 0, 0], [0.9, 0.1, 0.05], '#4a4a4a');
            var drip = (t * 0.6 + i * 0.37) % 1;
            pen.part(f, 'box', [-0.6, -0.8 - drip * 6, 0.4], [0.08, 0.2, 0.08], '#9ad0f0', { a: 0.8 * (1 - drip) });
          }
        }
      };
    });

    // ---- washing hung out on poles from the windows, flapping
    Rigs.register('nm_washing', function (spec) {
      var pts = spec.pts || [];
      var cols = ['#e83a5a', '#f2f2ee', '#3a8ae8', '#f2c42a', '#7ac84a', '#a83ae8'];
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i], w = q[3] || 8;
            if (far(pen, q, 200)) continue;
            pen.rod([q[0] - w / 2, q[1], q[2]], [q[0] + w / 2, q[1], q[2]], 0.12, '#6a6a6a');
            var n = Math.floor(w / 1.6);
            for (var k = 0; k < n; k++) {
              var x = q[0] - w / 2 + (k + 0.5) * w / n, flap = Math.sin(t * 3 + k * 1.3 + i) * 0.3;
              pen.part(child(frame([x, q[1], q[2]], 0), [0, 0, 0], flap, 0, 0), 'box', [0, -0.8, 0],
                       [w / n * 0.8, 1.6 - (k % 2) * 0.4, 0.06], cols[(k + i) % cols.length]);
            }
          }
        }
      };
    });

    // ---- the temple's incense coil, smouldering
    Rigs.register('nm_incense', function (spec) {
      return {
        radius: 120,
        draw: function (pen, t) {
          var p = spec.p;
          for (var k = 0; k < 8; k++) {
            var u = (t * 0.12 + k / 8) % 1;
            pen.part(frame([p[0] + Math.sin(u * 9 + k) * (1 + u * 2), p[1] + u * 16, p[2] + Math.cos(u * 7) * u * 2], 0), 'sph', [0, 0, 0],
                     [1 + u * 3, 1 + u * 2, 1 + u * 3], '#c8c4d0', { a: 0.4 * (1 - u) });
          }
          for (var j = 0; j < 6; j++) {
            pen.part(frame([p[0] + Math.cos(j * 1.05) * 1.4, p[1] + 0.3, p[2] + Math.sin(j * 1.05) * 1.4], 0), 'box', [0, 0.6, 0],
                     [0.12, 1.2, 0.12], '#c8282a');
            pen.part(frame([p[0] + Math.cos(j * 1.05) * 1.4, p[1] + 1.5, p[2] + Math.sin(j * 1.05) * 1.4], 0), 'box', [0, 0, 0],
                     [0.16, 0.16, 0.16], '#ff6a2a', { m: 'neon' });
          }
        }
      };
    });

    // ---- the festival gongs: the bronze disc in its frame, trembling and
    // booming when somebody strikes it (or the dance starts)
    Rigs.register('nm_gong', function (spec, ctx) {
      var last = 'idle', struck = -10;
      return {
        radius: 160,
        draw: function (pen, t) {
          var sw = sweepState(ctx);
          if (sw.phase === 'run' && last !== 'run') struck = t;
          last = sw.phase;
          var ago = t - struck, k = ago < 3 ? (1 - ago / 3) : 0;
          var shake = Math.sin(ago * 30) * 0.06 * k;
          var f = child(frame(spec.p, 0), [0, 0, 0], shake, 0, shake);
          pen.part(f, 'cyl', [0, 0, 0], [4.6, 0.4, 4.6], '#c8902a', { m: 'metal', rz: Math.PI / 2 });
          pen.part(f, 'cyl', [0.25, 0, 0], [1.4, 0.4, 1.4], '#a8701a', { m: 'metal', rz: Math.PI / 2 });
          if (k > 0) pen.part(f, 'cyl', [0, 0, 0], [5.4 + k, 0.1, 5.4 + k], '#ffe08a', { m: 'neon', a: 0.3 * k, rz: Math.PI / 2 });
          for (var s = -1; s <= 1; s += 2) pen.rod([spec.p[0], spec.p[1] + 2.3, spec.p[2] + s * 1.6], [spec.p[0], spec.p[1] + 3.0, spec.p[2] + s * 2.2], 0.1, '#2a2a2a');
          var open = sw.phase !== 'run' && sw.call;
          if (open) pen.part(frame([spec.p[0] + 1.4, spec.p[1] - 1.6 + Math.sin(t * 3) * 0.2, spec.p[2]], 0), 'cyl', [0, 0, 0],
                             [0.6, 2.4, 0.6], '#6a4a2a', { rz: 0.4 });
        }
      };
    });

    // ---- the claw machines: the claw roaming, dropping, now and then
    // coming up with a plush
    Rigs.register('nm_claw', function (spec, ctx) {
      var seed = spec.seed || 0;
      return {
        radius: 60,
        draw: function (pen, t) {
          if (far(pen, spec.p, 80)) return;
          var cyc = 9, u = ((t + seed * 3) % cyc) / cyc, p = spec.p;
          var x = Math.sin(u * TAU * 2 + seed) * 0.9, z = Math.cos(u * TAU + seed) * 0.9;
          var drop = u > 0.55 && u < 0.85 ? Math.sin((u - 0.55) / 0.3 * Math.PI) * 1.6 : 0;
          var cp = [p[0] + x, p[1] - drop, p[2] + z];
          pen.rod([cp[0], p[1] + 1.0, cp[2]], cp, 0.08, '#c8c8c8');
          for (var k = 0; k < 3; k++) {
            pen.part(child(frame(cp, k * 2.09), [0, 0, 0], drop > 1.2 ? 0.2 : 0.6, 0, 0), 'box', [0, -0.3, 0.2], [0.12, 0.6, 0.12], '#d8d8d8', { m: 'metal' });
          }
          for (var j = 0; j < 6; j++) {
            pen.part(frame([p[0] - 1 + (j % 3) * 1, p[1] - 2.2, p[2] - 0.6 + Math.floor(j / 3) * 1.2], j), 'box', [0, 0, 0], [0.7, 0.6, 0.7],
                     ['#ff8ab8', '#8ad0ff', '#ffe08a', '#a8ff8a', '#c8a8ff', '#ffb08a'][j]);
          }
        }
      };
    });

    // ---- fish going round their tanks
    Rigs.register('nm_fish', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 40,
        draw: function (pen, t) {
          if (far(pen, spec.p, 60)) return;
          for (var k = 0; k < 4; k++) {
            var a = t * (0.6 + k * 0.15) + k * 1.7 + seed, p = spec.p;
            pen.part(frame([p[0] + Math.sin(a) * 2.8, p[1] - 0.4 + (k % 2) * 0.6, p[2] + Math.cos(a) * 0.7], a + Math.PI / 2), 'box', [0, 0, 0],
                     [0.3, 0.5, 1.2], ['#e8742a', '#c8c8d0', '#e83a3a', '#3a6a9a'][(k + seed) % 4]);
          }
        }
      };
    });

    // ---- the lucky cat on the dumpling house counter: its paw beckoning,
    // faster and faster as you come to the window, coins glinting
    Rigs.register('nm_luckycat', function (spec, ctx) {
      var rang = -20;
      return {
        radius: 60,
        draw: function (pen, t) {
          var nr = nearest(ctx, spec.p), close = nr.d < 9;
          var p = spec.p, f = frame(p, 0);
          pen.part(f, 'box', [0, 0.7, 0], [1.4, 1.4, 1.1], '#f2c42a', { m: 'metal' });
          pen.part(f, 'box', [0, 1.9, 0.05], [1.4, 1.1, 1.1], '#f2c42a', { m: 'metal' });
          for (var e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * 0.45, 2.6, 0.05], [0.35, 0.4, 0.3], '#f2c42a', { m: 'metal', rz: e * 0.3 });
          pen.part(f, 'box', [0, 1.9, 0.62], [0.9, 0.12, 0.05], '#c8282a');
          pen.part(f, 'box', [0, 1.1, 0.6], [0.7, 0.7, 0.1], '#e83a3a');
          var speed = close ? 12 : 3, wave = Math.sin(t * speed) * 0.5;
          pen.part(child(f, [0.6, 1.6, 0.2], -1.6 + wave, 0, 0), 'box', [0, 0.45, 0], [0.4, 0.9, 0.4], '#f2c42a', { m: 'metal' });
          if (close) {
            for (var k = 0; k < 5; k++) {
              var u = (t * 0.8 + k / 5) % 1;
              pen.part(frame([p[0] + Math.sin(k * 2.4) * 1.2, p[1] + 1 + u * 2.4, p[2] + 0.8], t * 4 + k), 'cyl', [0, 0, 0], [0.4, 0.06, 0.4],
                       '#ffe08a', { m: 'neon', a: 1 - u });
            }
            if (t - rang > 6 && ctx.sound) { rang = t; ctx.sound('rr_nm_coins', p, 0.8); }
          }
        }
      };
    });

    // ---- the opera: the White Snake in her phoenix crown, her water
    // sleeves flung out and drifting down, stepping about the stage; the
    // scholar in his black hat, pleading; the erhu player at the side of
    // the stage on his stool, bowing
    Rigs.register('nm_opera', function (spec, ctx) {
      var heard = -20;
      return {
        radius: 120,
        draw: function (pen, t) {
          if (far(pen, spec.p, 200)) return;
          var p = spec.p, M = global.Mannequin;
          if (M) {
            var a = Math.sin(t * 0.7) * 0.8, sx = Math.sin(t * 0.4) * 2;
            // small steps for the drift across the stage
            var o1 = M.merge(M.walk(sx / 1.2 * TAU, 0.16), {
              hat: phoenix, t: t, hold: sleeve('#ffffff'), holdL: sleeve('#ffffff'),
              la: -1.6 + Math.sin(t * 1.3) * 1.0, lx: 0.5 + Math.sin(t * 1.3) * 0.3,
              ra: -0.7 - Math.sin(t * 1.3) * 0.8, rx: 0.4, tilt: Math.sin(t * 0.9) * 0.12, nod: -0.05
            });
            person(pen, frame([p[0] - 3 + sx, p[1], p[2]], Math.PI + a), o1);
            var o2 = M.merge(M.idle(t, 3), {
              hat: scholar, t: t, hold: sleeve('#e8f0ff'), holdL: sleeve('#e8f0ff'),
              aimL: [0.5 + Math.cos(t * 1.1) * 0.3, 2.0 + Math.cos(t * 1.1) * 0.4, 1.8], ra: -0.4, rx: 0.2,
              turn: -a * 0.5, nod: 0.08
            });
            person(pen, frame([p[0] + 3, p[1], p[2] + 0.5], Math.PI - a * 0.6), o2);
            // the erhu: upright on his left thigh, the left hand up its
            // neck, the bow drawn to and fro across it
            var mf = frame([p[0] + 9.5, p[1], p[2] - 1.5], -Math.PI / 2 - 0.4);
            pen.part(mf, 'box', [0, 0.25, -0.2], [1.6, 0.5, 1.3], '#4a2a1a');
            var bow = Math.sin(t * 3);
            var fr = person(pen, mf, { sit: 'chair', seat: 0.5, t: t, nod: 0.2, tilt: 0.12,
                                        aimL: [0.42, 1.55, 1.35], aimR: [-0.35 + bow * 0.45, 0.45, 1.55 - Math.abs(bow) * 0.2] });
            if (fr) {
              var Tm = fr.trunk, base = Rigs.point(Tm, [0.45, 0.62, 0.95]), top = Rigs.point(Tm, [0.48, 2.55, 1.2]);
              pen.part(frame(base, -Math.PI / 2 - 0.4), 'cyl', [0, 0, 0], [0.5, 0.45, 0.5], '#5a2a1a');
              pen.rod(base, top, 0.1, '#2a1a10');
              through(pen, fr.hand.r.p, Rigs.point(Tm, [0.45, 0.72, 0.95]), 0.2, 0.9, 0.05, '#c8a060');
            }
          }
          if (t - heard > 8 && ctx.sound && pen.eye && Math.hypot(p[0] - pen.eye[0], p[2] - pen.eye[2]) < 70) {
            heard = t; ctx.sound('rr_nm_erhu', p, 0.8);
          }
        }
      };
    });

    // ---- the fortune teller in her booth on the plaza: come close and
    // the crystal ball clouds with colour, her hands passing over it, and
    // a fortune slip curls up out of her fingers
    Rigs.register('nm_fortune', function (spec, ctx) {
      var glow = 0, told = -30, look = 0, last = null;
      return {
        radius: 60,
        update: function (dt, t) {
          var nr = nearest(ctx, spec.p);
          glow = clamp(glow + (nr.d < 4.5 ? 1.0 : -0.6) * dt, 0, 1);
          if (glow > 0.9 && t - told > 12) { told = t; if (ctx.sound) ctx.sound('rr_nm_coins', spec.p, 0.6); }
        },
        draw: function (pen, t) {
          var p = spec.p, M = global.Mannequin;
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1);
          last = t;
          var ball = [p[0], p[1] + 0.5, p[2]];
          if (M) {
            // standing behind her table, between it and the booth's back
            var f = frame([p[0], p[1] - 1.4, p[2] - (spec.back || 1.6)], 0);
            var n = nearest(ctx, p);
            look = ease(look, n.p && n.d < 14 ? clamp(wrap(facing(p, n.p.pos)), -0.9, 0.9) : Math.sin(t * 0.3) * 0.3, 2, dt);
            var pass = Math.sin(t * 1.5) * (0.2 + glow * 0.5);
            var o = M.merge(M.idle(t, 8), { hat: 'bandana', hatColour: '#7a2a6a', kit: [{ k: 'scarf', c: '#e8b23a' }], t: t,
                                            turn: look, nod: 0.3 - glow * 0.2, lean: 0.12 });
            var T = trunkOf(f, o);
            o.aimL = inFrame(T, [ball[0] + 0.75 + pass * 0.4, ball[1] + 0.35 + Math.cos(t * 1.5) * 0.25 * glow, ball[2] - 0.1]);
            o.aimR = inFrame(T, [ball[0] - 0.75 + pass * 0.4, ball[1] + 0.35 - Math.cos(t * 1.5) * 0.25 * glow, ball[2] - 0.1]);
            person(pen, f, o);
          }
          var c = glow > 0.05 ? ['#ff8ad8', '#8ad0ff', '#c8a8ff', '#a8ffd8'][Math.floor(t * 3) % 4] : '#c8d8e8';
          pen.part(frame(ball, t), 'sph', [0, 0, 0], [1.0, 1.0, 1.0], c, { m: glow > 0.05 ? 'neon' : 'glass', a: 0.9 });
          pen.part(frame([p[0], p[1] - 0.05, p[2]], 0), 'cyl', [0, 0, 0], [0.7, 0.2, 0.7], '#e8b23a', { m: 'metal' });
          if (glow > 0.05) {
            pen.part(frame(ball, 0), 'sph', [0, 0, 0], [2.4, 2.4, 2.4], c, { m: 'neon', a: 0.2 * glow });
            var u = ((t - told) % 12) / 12;
            if (u < 0.5) pen.part(frame([p[0] + 0.6, p[1] + 0.6 + u * 3, p[2] - 0.3], t), 'box', [0, 0, 0], [0.8, 0.5, 0.05], '#f8f4e8', { a: 1 - u * 1.6 });
          }
        }
      };
    });

    // ---- the temple bell, struck by its swinging log now and then
    Rigs.register('nm_bell', function (spec, ctx) {
      var tolled = -100;
      return {
        radius: 160,
        draw: function (pen, t) {
          var cyc = 46, u = t % cyc, swing = u < 2.4 ? Math.sin(u / 2.4 * Math.PI) : 0;
          if (u < 1.3 && u > 1.1 && t - tolled > 10) { tolled = t; if (ctx.sound) ctx.sound('rr_nm_bell', spec.p, 1.0); }
          var p = spec.p, f = frame(p, 0);
          pen.part(f, 'cyl', [0, -2.0, 0], [3.2, 3.6, 3.2], '#5a6a4a', { m: 'metal' });
          pen.part(f, 'cyl', [0, -0.1, 0], [1.4, 0.4, 1.4], '#3a4a3a', { m: 'metal' });
          var log = child(frame([p[0] + 3.2, p[1] - 1.6, p[2]], 0), [0, 0, 0], 0, 0, -swing * 0.5);
          pen.part(log, 'cyl', [0, 0, 0], [0.8, 3.4, 0.8], '#8a6a4a', { rz: Math.PI / 2 });
          pen.rod([p[0] + 2.0, p[1] + 0.3, p[2]], [p[0] + 2.0 - swing * 0.6, p[1] - 1.6, p[2]], 0.08, '#c8b890');
        }
      };
    });

    // ---- the arcade's giant screen: scan bars sliding, sparkles
    Rigs.register('nm_screen', function (spec) {
      return {
        radius: 400,
        draw: function (pen, t) {
          var p = spec.p;
          for (var k = 0; k < 3; k++) {
            var u = (t * 0.25 + k / 3) % 1;
            pen.part(frame([p[0] - 0.3, p[1] - 5 + u * 10, p[2]], -Math.PI / 2), 'box', [0, 0, 0], [40, 0.4, 0.05], '#ffffff', { m: 'neon', a: 0.25 });
          }
          for (var j = 0; j < 6; j++) {
            var v = (t * 0.9 + j * 0.37) % 1;
            pen.part(frame([p[0] - 0.4, p[1] - 3 + h1(j + Math.floor(t * 0.9 + j * 0.37)) * 7, p[2] - 18 + h1(j * 3 + Math.floor(t * 0.9)) * 36], t * 3),
                     'box', [0, 0, 0], [0.1, 0.8 * (1 - v), 0.8 * (1 - v)], '#ffffff', { m: 'neon' });
          }
        }
      };
    });

    // ---- a dragon in neon tubing climbing the hotel's face
    Rigs.register('nm_hoteldragon', function (spec) {
      var H = spec.h || 50;
      function pt(u, t) {
        return [spec.p[0] - 0.5, spec.p[1] + u * H, spec.p[2] + Math.sin(u * TAU * 1.6 + t * 0.6) * 15];
      }
      return {
        radius: 900,
        draw: function (pen, t) {
          // a serpent of neon tube writhing up the face, its head at the top
          // of the climb, scales flickering on in a wave
          var n = 34, prev = null;
          for (var i = 0; i <= n; i++) {
            var u = i / n, p = pt(u * 0.92, t);
            if (prev) {
              var on = (Math.floor(t * 6) - i + 1000) % 12 > 1;
              pen.rod(prev, p, 1.1 - u * 0.3, on ? (i % 4 < 2 ? '#ffd23a' : '#ff4a2a') : '#5a2a1a', { m: on ? 'neon' : '' });
              if (i % 3 === 0) pen.part(frame(p, 0), 'box', [-0.2, 0.6, 0], [0.2, 1.4, 0.5], '#ff2a2a', { m: 'neon' });
            }
            prev = p;
          }
          var head = pt(0.95, t), f = frame(head, 0);
          pen.part(f, 'box', [-0.3, 0.4, 0], [0.4, 3.0, 4.0], '#ff3a2a', { m: 'neon' });
          pen.part(f, 'box', [-0.35, 1.4, 1.3], [0.4, 0.8, 0.8], '#ffffff', { m: 'neon' });
          pen.part(f, 'box', [-0.3, 3.0, -1.0], [0.3, 2.2, 0.5], '#ffd23a', { m: 'neon', rx: -0.5 });
          pen.part(f, 'box', [-0.3, 3.0, 0.4], [0.3, 2.2, 0.5], '#ffd23a', { m: 'neon', rx: -0.5 });
          var pearl = [head[0] - 0.4, head[1] + 4 + Math.sin(t * 2) * 1.5, head[2] + 5];
          pen.part(frame(pearl, 0), 'sph', [0, 0, 0], [2.4, 2.4, 2.4], '#fff2c8', { m: 'neon' });
        }
      };
    });

    // ---- the red beacon on the hotel's mast
    Rigs.register('nm_beacon', function (spec) {
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          var on = (t % 1.6) < 0.5;
          pen.part(frame(spec.p, 0), 'sph', [0, 0, 0], [1.2, 1.2, 1.2], on ? '#ff2a2a' : '#4a1010', { m: on ? 'neon' : '' });
          if (on) pen.part(frame(spec.p, 0), 'sph', [0, 0, 0], [4, 4, 4], '#ff2a2a', { m: 'neon', a: 0.2 });
        }
      };
    });

    // ---- koi in the lotus pond: drifting round -- and if anybody stands
    // in the moon gate, they all come to the near edge to see
    Rigs.register('nm_koi', function (spec, ctx) {
      var RX = spec.rx || 20, RZ = spec.rz || 12, gate = null, fish = [];
      for (var i = 0; i < 9; i++) fish.push({ x: spec.p[0], z: spec.p[2], a: h1(i) * TAU, r: 0.4 + h1(i * 3) * 0.6, c: ['#ff7a2a', '#f8f4ee', '#ffd23a', '#e83a2a'][i % 4] });
      return {
        radius: 120,
        update: function (dt, t) {
          var nr = nearest(ctx, [spec.p[0], 0, spec.p[2] - RZ - 12]);
          gate = nr.d < 6 && nr.p ? nr.p.pos : null;
          fish.forEach(function (f, i) {
            var tx, tz;
            if (gate) { tx = spec.p[0] + (h1(i) - 0.5) * 8; tz = spec.p[2] - RZ + 1 + h1(i * 7) * 2; }
            else { var a = t * 0.15 * (i % 2 ? 1 : -1) + f.a; tx = spec.p[0] + Math.cos(a) * RX * f.r; tz = spec.p[2] + Math.sin(a) * RZ * f.r; }
            f.x += (tx - f.x) * Math.min(1, dt * 0.8); f.z += (tz - f.z) * Math.min(1, dt * 0.8);
            f.h = Math.atan2(tx - f.x, tz - f.z);
          });
        },
        draw: function (pen, t) {
          fish.forEach(function (f, i) {
            var fr = frame([f.x, spec.p[1], f.z], f.h);
            pen.part(fr, 'box', [0, 0, 0], [0.6, 0.3, 1.6], f.c);
            pen.part(child(fr, [0, 0, -0.8], 0, Math.sin(t * 6 + i) * 0.5, 0), 'box', [0, 0, -0.4], [0.7, 0.1, 0.8], f.c);
            if (i % 3 === 0) pen.part(fr, 'box', [0, 0.16, 0.2], [0.4, 0.05, 0.5], '#e83a2a');
          });
        }
      };
    });

    // ---- the moon gate: whoever stands in it, the ring lights silver
    // and fireflies rise round it
    Rigs.register('nm_moongate', function (spec, ctx) {
      var glow = 0;
      return {
        radius: 80,
        update: function (dt) {
          var nr = nearest(ctx, spec.p);
          glow = clamp(glow + (nr.d < 3.4 ? 1.2 : -0.8) * dt, 0, 1);
        },
        draw: function (pen, t) {
          if (glow <= 0.01) return;
          var p = spec.p;
          for (var k = 0; k < 14; k++) {
            var a = (k + 0.5) / 14 * Math.PI;
            pen.part(frame([p[0] + Math.cos(a) * 4.7, p[1] + 4.6 + Math.sin(a) * 4.0, p[2]], 0), 'box', [0, 0, 0], [0.5, 0.5, 1.4], '#e8f0ff',
                     { m: 'neon', a: glow * (0.6 + 0.4 * Math.sin(t * 3 + k)) });
          }
          for (var j = 0; j < 12; j++) {
            var u = (t * 0.2 + j / 12) % 1;
            pen.part(frame([p[0] + Math.sin(j * 2.3 + t * 0.4) * 6, p[1] + 1 + u * 8, p[2] + 3 + Math.cos(j * 1.9) * 4], 0), 'sph', [0, 0, 0],
                     [0.3, 0.3, 0.3], '#d8ff8a', { m: 'neon', a: glow * (1 - u) });
          }
        }
      };
    });

    // ---- up a back street: two lion dancers practising -- the lions'
    // great heads blinking and snapping, rearing up, shaking their manes
    Rigs.register('nm_lions', function (spec, ctx) {
      var beat = -10;
      return {
        radius: 70,
        draw: function (pen, t) {
          if (far(pen, spec.p, 110)) return;
          var p = spec.p;
          for (var k = 0; k < 2; k++) {
            var ph = t * 1.4 + k * 2.2, rear = Math.max(0, Math.sin(ph * 0.7)) * 1.6;
            var x = p[0] + (k ? 4 : -4) + Math.sin(ph * 0.5) * 2, z = p[2] + Math.cos(ph * 0.4) * 2;
            var f = frame([x, p[1], z], Math.sin(ph * 0.3) * 1.2 + (k ? Math.PI : 0));
            var col = k ? '#e8b23a' : '#d8282a', trim = k ? '#2a9a5a' : '#f2f2ee';
            // the back legs and the body cloth
            for (var s = -1; s <= 1; s += 2) {
              pen.part(child(f, [s * 0.6, 1.5, -2.6], Math.sin(t * 8 + s) * 0.4, 0, 0), 'box', [0, -0.7, 0], [0.7, 1.5, 0.7], col);
              pen.part(child(f, [s * 0.6, 1.5, 0.6], Math.sin(t * 8 + s + 1) * 0.4 - rear * 0.3, 0, 0), 'box', [0, -0.7, 0], [0.7, 1.5, 0.7], col);
            }
            pen.part(f, 'box', [0, 2.6, -1.0], [2.4, 1.6, 4.6], col);
            pen.part(f, 'box', [0, 3.5, -1.0], [2.0, 0.4, 4.2], trim);
            // the head, rearing and snapping
            var hf = child(f, [0, 3.2 + rear, 1.6], -rear * 0.3 + Math.sin(t * 5) * 0.1, Math.sin(t * 2 + k) * 0.4, 0);
            pen.part(hf, 'box', [0, 0.4, 0.6], [2.8, 2.4, 2.0], col);
            pen.part(hf, 'box', [0, 1.8, 0.4], [1.0, 0.8, 0.8], trim);
            var blink = (t * 0.5 + k) % 3 < 0.15;
            for (var e = -1; e <= 1; e += 2) {
              pen.part(hf, 'box', [e * 0.7, 0.9, 1.62], [0.7, blink ? 0.1 : 0.5, 0.1], '#ffffff', { m: 'neon' });
              for (var m = 0; m < 3; m++) pen.part(hf, 'box', [e * 1.5, 0.4 - m * 0.5, 0.2 + m * 0.2], [0.4, 0.5, 0.8], trim);
            }
            var jaw = child(hf, [0, -0.6, 1.0], 0.2 + Math.abs(Math.sin(t * 4 + k)) * 0.5, 0, 0);
            pen.part(jaw, 'box', [0, -0.2, 0.4], [2.4, 0.5, 1.4], col);
          }
          if (t - beat > 3 && ctx.sound && pen.eye && Math.hypot(p[0] - pen.eye[0], p[2] - pen.eye[2]) < 50) {
            beat = t; ctx.sound('rr_nm_drum', p, 0.8);
          }
        }
      };
    });

    // ---- songbirds in their cages, hopping, singing when you come by
    Rigs.register('nm_cages', function (spec, ctx) {
      var cages = spec.cages || [], sang = -10;
      return {
        radius: 80,
        draw: function (pen, t) {
          if (far(pen, spec.p, 120)) return;
          cages.forEach(function (c, i) {
            var sw = Math.sin(t * 1.1 + i) * 0.08, f = child(frame(c, 0), [0, 0, 0], sw, 0, sw);
            pen.part(f, 'box', [0, 0.6, 0], [0.08, 0.8, 0.08], '#5a3a22');
            pen.part(f, 'cyl', [0, -1.2, 0], [1.6, 0.12, 1.6], '#c8a868');
            pen.part(f, 'cyl', [0, 0.2, 0], [1.4, 0.12, 1.4], '#c8a868');
            for (var k = 0; k < 6; k++) {
              var a = k / 6 * TAU;
              pen.part(f, 'box', [Math.cos(a) * 0.72, -0.5, Math.sin(a) * 0.72], [0.06, 1.4, 0.06], '#c8a868');
            }
            var hop = Math.abs(Math.sin(t * 4 + i * 1.7)) * 0.3;
            pen.part(f, 'box', [Math.sin(t * 0.8 + i) * 0.3, -0.85 + hop, 0], [0.3, 0.3, 0.5], ['#f2c42a', '#3a8ae8', '#e83a5a', '#7ac84a'][i % 4]);
          });
          if (t - sang > 5 && ctx.sound && pen.eye && Math.hypot(spec.p[0] - pen.eye[0], spec.p[2] - pen.eye[2]) < 40) {
            sang = t; ctx.sound('rr_nm_birds', spec.p, 0.8);
          }
        }
      };
    });

    // ---- fireworks over the city: a rocket's trail, the burst, the
    // sparks falling and fading
    Rigs.register('nm_fireworks', function (spec, ctx) {
      var half = spec.half || 400, bangs = {};
      var cols = ['#ff3a8a', '#3af0ff', '#ffe23a', '#7aff5a', '#ff6a2a', '#c84aff', '#ffffff'];
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          for (var k = 0; k < 4; k++) {
            var cyc = 5.5 + k * 1.3, n = Math.floor((t + k * 2.1) / cyc), u = ((t + k * 2.1) % cyc) / cyc;
            var x = spec.p[0] + (h1(n * 7 + k) - 0.5) * half * 1.6, z = spec.p[2] + (h1(n * 13 + k) - 0.5) * 300;
            var top = spec.p[1] + h1(n * 3 + k) * 60, c = cols[(n + k) % cols.length];
            if (u < 0.2) {
              var r = u / 0.2;
              pen.part(frame([x, spec.p[1] - 60 + r * (top - spec.p[1] + 60), z], 0), 'box', [0, 0, 0], [0.8, 3, 0.8], '#ffe8b0', { m: 'neon' });
            } else if (u < 0.75) {
              var v = (u - 0.2) / 0.55, R = 6 + v * 28;
              if (!bangs[k + ':' + n]) {
                bangs[k + ':' + n] = 1;
                if (ctx.sound && pen.eye && Math.hypot(x - pen.eye[0], z - pen.eye[2]) < 600) ctx.sound('rr_nm_firework', [x, top, z], 0.35);
              }
              for (var j = 0; j < 18; j++) {
                var a = j / 18 * TAU, b = (j % 3 - 1) * 0.6;
                pen.part(frame([x + Math.cos(a) * Math.cos(b) * R, top + Math.sin(b) * R - v * v * 12, z + Math.sin(a) * Math.cos(b) * R], 0), 'box',
                         [0, 0, 0], [1.6, 1.6, 1.6], c, { m: 'neon', a: 1 - v * v });
              }
            }
          }
        }
      };
    });

    // ---- sky lanterns floating up from the garden and away on the wind
    Rigs.register('nm_skylanterns', function (spec) {
      var n = spec.n || 12;
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var u = (t * 0.012 + i / n) % 1;
            var x = spec.p[0] + (h1(i) - 0.5) * 220 + u * 160, z = spec.p[2] + (h1(i * 5) - 0.5) * 220 - u * 90;
            var y = spec.p[1] + u * 260 + Math.sin(t * 0.7 + i) * 2;
            pen.part(frame([x, y, z], t * 0.2 + i), 'box', [0, 0, 0], [1.6, 2.0, 1.6], '#ffb04a', { m: 'neon', a: 0.95 - u * 0.6 });
          }
        }
      };
    });

    // ---- scooters buzzing up and down Dragon Avenue -- off it, sharp,
    // when the drums start
    Rigs.register('nm_scooters', function (spec, ctx) {
      var path = spec.path || [], L = 0, cum = [0], heard = -10;
      for (var i = 1; i < path.length; i++) { L += Math.hypot(path[i][0] - path[i - 1][0], path[i][2] - path[i - 1][2]); cum.push(L); }
      function at(d) {
        d = clamp(d, 0, L);
        var j = 0;
        while (j < cum.length - 2 && cum[j + 1] < d) j++;
        var a = path[j], b = path[j + 1] || a, seg = cum[j + 1] - cum[j], f = seg > 0 ? (d - cum[j]) / seg : 0;
        return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f];
      }
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          if (!path.length || sweepState(ctx).phase === 'run') return;
          for (var k = 0; k < 5; k++) {
            var dir = k % 2 ? 1 : -1, u = ((t * 0.035 + k / 5) % 1);
            var d = dir > 0 ? u * L : (1 - u) * L, p = at(d), lane = dir * 4.2;
            var x = p[0] + lane, z = p[2];
            if (far(pen, [x, 0, z], 300)) continue;
            var f = frame([x, p[1], z], dir > 0 ? 0 : Math.PI);
            pen.part(f, 'box', [0, 1.0, 0], [0.8, 0.9, 3.0], ['#e83a3a', '#3a8ae8', '#f2f2ee', '#f2c42a', '#3ac85a'][k]);
            pen.part(f, 'cyl', [0, 0.5, 1.2], [1.0, 0.3, 1.0], '#1a1a1a', { rz: Math.PI / 2 });
            pen.part(f, 'cyl', [0, 0.5, -1.2], [1.0, 0.3, 1.0], '#1a1a1a', { rz: Math.PI / 2 });
            pen.part(f, 'box', [0, 2.2, 1.3], [1.4, 0.2, 0.2], '#2a2a2a');
            pen.part(f, 'sph', [0, 1.8, 1.6], [0.5, 0.5, 0.3], '#fff2c8', { m: 'neon' });
            // the rider on the seat, feet on the boards, both hands on the
            // bars, a helmet on, looking ahead (and round at what goes by)
            var M = global.Mannequin;
            if (M && !far(pen, [x, 0, z], 160)) {
              var rf = child(f, [0, 0.55, -0.55], 0, 0, 0);
              var ro = { sit: 'chair', seat: 0.9, hat: helmet, hatColour: ['#e83a3a', '#f2f2ee', '#3a8ae8', '#f2c42a', '#2a2a2a'][k],
                         t: t, lean: 0.12, turn: Math.sin(t * 0.5 + k * 2) * 0.35, spread: 0.12 };
              var RT = trunkOf(rf, ro);
              ro.aimL = inFrame(RT, Rigs.point(f, [0.62, 2.2, 1.3])); ro.aimR = inFrame(RT, Rigs.point(f, [-0.62, 2.2, 1.3]));
              person(pen, rf, ro);
            }
            if (t - heard > 4 && ctx.sound && pen.eye && Math.hypot(x - pen.eye[0], z - pen.eye[2]) < 25) {
              heard = t; ctx.sound('rr_nm_scooter', [x, p[1], z], 0.6);
            }
          }
        }
      };
    });

    // ---- the people of the night market: shoppers with their bags,
    // diners at the dumpling house's tables, the opera's audience, mahjong
    // in the tea house, queues at the stalls, gamers at the claw machines,
    // noodle eaters at the alley counters, old men airing their songbirds
    var BAGS = ['#e83a3a', '#f2f2ee', '#f2c42a', '#3a8ae8'];
    var SHOP = [{ hat: 'cap', hatColour: '#2a2a3a' }, { hat: null, kit: [{ k: 'scarf', c: '#e83a5a' }] },
                { hat: 'beanie', hatColour: '#3ac8a8' }, { hat: 'bucket', hatColour: '#f2f2ee' },
                { hat: 'cap', hatColour: '#e83a3a', backwards: true }, { hat: null, kit: ['backpack'] }];
    var SAT = [{ hat: 'cap', hatColour: '#3a8ae8' }, { hat: null, kit: [{ k: 'scarf', c: '#a83ae8' }] },
               { hat: 'beanie', hatColour: '#e83a5a' }, { hat: 'visor', hatColour: '#f2c42a' }, { hat: 'bucket', hatColour: '#2a2a3a' },
               { hat: null }, { hat: 'cap', hatColour: '#3ac8a8', backwards: true }];
    Rigs.register('nm_folk', function (spec, ctx) {
      var a = spec.p, b = spec.q || spec.p, role = spec.role || 'shoppers', seed = spec.seed || 0, face = spec.face || 0;
      function at(f) { return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f]; }
      var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), len = Math.hypot(b[0] - a[0], b[2] - a[2]);
      var side = [Math.cos(yaw), -Math.sin(yaw)];
      var spots = spec.spots || null, looks = [], last = null;
      function turnTo(i, want, rate, dt) { looks[i] = ease(looks[i] || 0, want, rate, dt); return looks[i]; }
      var centre = at(0.5);
      return {
        radius: 70, at: centre,
        draw: function (pen, t) {
          if (far(pen, centre, 180)) return;
          var M = global.Mannequin;
          if (!M) return;
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1);
          last = t;
          if (role === 'diners') diners(pen, t, M);
          else if (role === 'eaters') eaters(pen, t, M);
          else if (role === 'audience') audience(pen, t, dt, M);
          else if (role === 'mahjong') mahjong(pen, t, M);
          else if (role === 'queue2') queue(pen, t, M);
          else if (role === 'gamers') gamers(pen, t, M);
          else if (role === 'elders') elders(pen, t, M);
          else shoppers(pen, t, M);
        }
      };

      /* Eating from a bowl held up in the left hand, the chopsticks going
         from it to the mouth now and then. */
      function eating(o, M, t, k) {
        var sp = M.sip(t * 1.4, k, -1), up = sp.tip > 0.3;
        o.holdL = GEAR.bowl; o.aimL = [0.45, 1.15, 1.45];
        o.hold = GEAR.chopsticks; o.aimR = up ? sp.aimR : [0.05, 1.35, 1.6]; o.tip = up ? sp.tip : 0.2;
        o.nod = (o.nod || 0) + 0.18 + (up ? sp.nod : 0);
        return o;
      }

      // round the table on the stools, eating
      function diners(pen, t, M) {
        for (var i = 0; i < 3; i++) {
          var th = i * 2.0944, k = seed * 5 + i;
          var p = [centre[0] + Math.sin(th) * 2.62, centre[1], centre[2] + Math.cos(th) * 2.62];
          var o = M.merge(M.idle(t, k), SAT[(i + seed) % SAT.length], { sit: 'chair', seat: 0, t: t, seed: k });
          if (i === 1) { var tk = M.talk(t, k, 1); o.la = tk.la; o.lx = tk.lx; o.hold = GEAR.chopsticks; o.ra = -0.6; o.nod = tk.nod; }
          else eating(o, M, t, k);
          person(pen, frame(p, th + Math.PI), o);
        }
      }

      // at the noodle counter: sat side on to it on the stools, turned to
      // it and to each other, bowls up, talking over their noodles
      function eaters(pen, t, M) {
        for (var i = 0; i < 3; i++) {
          var p = at(i / 2), k = seed * 7 + i, sideOn = i === 2 ? -1 : 1;
          var o = M.merge(M.idle(t, k), SAT[(i + seed * 2) % SAT.length], { sit: 'chair', seat: 0, t: t, seed: k,
                                                                             twist: -sideOn * 0.45, turn: -sideOn * 0.35 });
          eating(o, M, t, k);
          if (i === 1 && Math.sin(t * 0.4 + seed) > 0.3) { var tk = M.talk(t, k, -1); o.aimR = null; o.ra = tk.ra; o.rx = tk.rx; o.hold = null; o.turn = 0.6; }
          person(pen, frame([p[0], p[1], p[2]], face + sideOn * Math.PI / 2), o);
        }
      }

      // the opera's audience on the benches: rapt, heads following the
      // White Snake about the stage, a clap now and then, a snack
      function audience(pen, t, dt, M) {
        var star = spec.stage_p ? [spec.stage_p[0] - 3 + Math.sin(t * 0.4) * 2, 0, spec.stage_p[2]] : null;
        for (var i = 0; i < 5; i++) {
          var p = at(i / 4), k = seed * 11 + i, ph = t * 1.5 + i * 2.1 + seed;
          var o = M.merge(M.idle(t, k), SAT[(i + seed) % SAT.length], { sit: 'chair', seat: 0, t: t, seed: k });
          if (Math.sin(ph * 0.3) > 0.85) o = M.merge(o, M.clap(t, k), { sit: 'chair', seat: 0 });
          else if (i % 3 === 1) { var sp = M.sip(t, k, -1); o.hold = GEAR.bubbletea; o.holdColour = BAGS[i % 4]; o.aimR = sp.aimR; o.tip = sp.tip; o.nod = sp.nod; }
          else { o.aimL = [0.5, 0.2, 0.95]; o.aimR = [-0.5, 0.2, 0.95]; }
          if (star) o.turn = turnTo(i, clamp(wrap(facing(p, star) - face), -1.0, 1.0), 2, dt);
          person(pen, frame([p[0], p[1], p[2] - Math.cos(face) * 0.15], face), o);
        }
      }

      // four at the table, reaching in for tiles, one slapped down now and
      // then, heads down over the game
      function mahjong(pen, t, M) {
        for (var i = 0; i < 4; i++) {
          var ang = i * Math.PI / 2, k = seed * 3 + i;
          var p = [centre[0] + Math.sin(ang) * 2.5, centre[1] - 0.5, centre[2] + Math.cos(ang) * 2.5];
          var play = Math.sin(t * 2 + i * 1.6), reach = play > 0.6 ? smooth((play - 0.6) / 0.4) : 0;
          var o = M.merge(M.idle(t, k), SAT[(i + 2) % SAT.length], { sit: 'chair', seat: 0.5, t: t, seed: k, lean: 0.15 + reach * 0.15,
                                                                      nod: 0.35, aimL: [0.5, 0.78, 1.65], aimR: [-0.4, 0.78 + (1 - reach) * 0.4, 1.7 + reach * 0.3] });
          person(pen, frame(p, ang + Math.PI), o);
        }
        for (var j = 0; j < 8; j++) pen.part(frame([centre[0] - 1.4 + (j % 4) * 0.9, centre[1] + 1.45, centre[2] + (j < 4 ? -1.1 : 1.1)], 0), 'box',
                                             [0, 0, 0], [0.6, 0.4, 0.3], '#f2f0e8');
      }

      // at a stall: two at the counter being served, one waiting behind
      // them -- the drink or the skewer handed over every few seconds
      function queue(pen, t, M) {
        var c = at(0.5);
        var places = [[c[0] - 1.65, c[2]], [c[0] + 1.65, c[2]], [c[0] - Math.sin(face) * 2.3 + 0.4, c[2] - Math.cos(face) * 2.3]];
        for (var i = 0; i < 3; i++) {
          var k = seed * 13 + i, o = M.merge(M.idle(t, k), SHOP[(i + seed) % SHOP.length], { t: t, seed: k });
          var serve = ((t + i * 2.3 + seed) % 6) / 6;
          if (i < 2) {
            if (serve > 0.55) {
              o.hold = (seed + i) % 2 ? GEAR.bubbletea : GEAR.skewer; o.holdColour = BAGS[(i + seed) % 4];
              var sp = M.sip(t, k, -1); o.aimR = serve > 0.7 ? sp.aimR : [-0.4, 1.35, 1.75]; o.tip = sp.tip;
            } else { o.aimR = [-0.3, 0.7, 1.8]; o.nod = 0.25; }
            o.turn = (i ? -1 : 1) * Math.max(0, Math.sin(t * 0.5 + i)) * 0.6;
          } else {
            o.turn = Math.sin(t * 0.6 + seed) * 0.6; o.holdL = GEAR.bag; o.holdColourL = BAGS[seed % 4];
          }
          person(pen, frame([places[i][0], c[1], places[i][1]], face), o);
        }
      }

      // at the claw machines, a hand on the stick and one on the button,
      // leaning in to watch the claw come down
      function gamers(pen, t, M) {
        var g = spots || [0, 1, 2].map(function (i) { var p = at(i / 2); return [p[0], p[1], p[2], Math.PI / 2]; });
        g.forEach(function (sp, i) {
          var k = seed * 3 + i, wig = Math.sin(t * 6 + i * 2) * 0.12;
          var o = M.merge(M.idle(t, k), SAT[(i + 4) % SAT.length], { t: t, seed: k, lean: 0.18, nod: 0.05,
                                                                      aimL: [0.4 + wig, 0.2, 1.65], aimR: [-0.45, 0.2 - Math.max(0, Math.sin(t * 2.2 + i)) * 0.15, 1.65] });
          if (Math.sin(t * 0.3 + i * 2.1) > 0.8) o = M.merge(o, M.cheer(t, k));
          person(pen, frame([sp[0], sp[1], sp[2]], sp[3]), o);
        });
      }

      // the old men at the bird market: two holding up their own birds in
      // their cages for the airing, the third at his tai chi
      function elders(pen, t, M) {
        for (var i = 0; i < 3; i++) {
          var p = at(i / 2), k = seed * 5 + i, f = frame(p, yaw + Math.PI / 2);
          var o = M.merge(M.idle(t, k), { hat: i === 1 ? 'beret' : 'cap', hatColour: i === 1 ? '#3a3a3a' : '#4a4a52', t: t });
          if (i === 1) {
            // tai chi: weight shifting, the arms circling slow
            var tc = t * 0.8, sh = Math.sin(tc);
            o = M.merge(o, crouch(0.25), { sway: sh * 0.06, twist: sh * 0.35, turn: sh * 0.3,
                                            aimL: [0.9 + sh * 0.7, 1.6 + Math.cos(tc) * 0.5, 1.5], aimR: [-0.9 + sh * 0.7, 1.4 - Math.cos(tc) * 0.5, 1.5] });
          } else {
            o.holdL = GEAR.cage; o.aimL = [0.55, 2.9 + Math.sin(t * 0.7 + i) * 0.15, 1.2]; o.nod = -0.3;
            o.hold = GEAR.cane; o.aimR = [-1.55, 0.25, 0.65];
          }
          person(pen, f, o);
        }
      }

      // shoppers with their bags, each on a line of their own, to and fro
      // with a stop at each end to look at the stalls
      function shoppers(pen, t, M) {
        for (var i = 0; i < 3; i++) {
          var k = seed * 7 + i, v = 2.5 + (i % 2) * 0.3, dwell = 2.6, walkT = len / v, cyc = 2 * (walkT + dwell);
          var tm = ((t + i * 11.3 + seed * 5.1) % cyc + cyc) % cyc, bk = tm >= walkT + dwell, lt = bk ? tm - walkT - dwell : tm;
          var d, body, o;
          if (lt < walkT) {
            d = lt * v; o = M.walk(d / 3.8 * TAU, 0.5); body = bk ? Math.PI : 0; d = bk ? len - d : d;
            o.ra *= 0.35;
          } else {
            var kk = smooth((lt - walkT) / dwell);
            d = bk ? 0 : len; body = (bk ? Math.PI : 0) + Math.PI * kk;
            o = M.merge(M.idle(t, k), M.walk((lt - walkT) * 7, 0.12), { turn: Math.sin(t * 0.8 + i) * 0.5 });
          }
          var lane = (i - 1) * 1.7, p = at(len ? d / len : 0.5);
          p = [p[0] + side[0] * lane, p[1], p[2] + side[1] * lane];
          o = M.merge(o, SHOP[(i + seed) % SHOP.length], { t: t, hold: GEAR.bag, holdColour: BAGS[(i + seed) % 4] });
          person(pen, frame(p, yaw + body), o);
        }
      }
    });
  }

  // ===================================================== arrival scene
  /* The festival night: a deep blue sky, the moon, fireworks; the city's
     towers in silhouette, window on window lit, neon stacked up them; red
     lanterns strung across the street -- and down it, through the frame,
     the dragon dance: the pearl, the head, the long gold body weaving on
     its poles, firecrackers going off. The name comes up in neon tubing,
     flickering on, letter by letter. */
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, lerp = K.lerp, outBack = K.outBack;
    var dot = K.dot, additive = K.additive, between = K.between, rgba = K.rgba, fitSize = K.fitSize;

    Intro.register('rr_nightmarket', {
      name: 'Neon Night Market',
      tagline: 'Strike the gong and send the dragon dancing across THEIR line.',
      accent: '#ff3a8a',
      cues: [[0.2, 'rr_nm_gong', 0.7], [0.8, 'rr_nm_drum', 0.8], [1.3, 'rr_nm_drum', 0.8], [1.6, 'rr_nm_firework', 0.6],
             [2.2, 'rr_nm_cymbal', 0.6], [2.6, 'rr_nm_crackers', 0.7], [3.4, 'rr_nm_drum', 0.8], [4.0, 'rr_nm_firework', 0.6],
             [4.6, 'rr_nm_gong', 0.9], [4.9, 'slam', 0.25]],
      shakes: [[4.9, 4, 0.25]],
      tagY: 470, tagAt: 5.1,
      setup: function (r) {
        var d = { towers: [], stars: [], bursts: [], lanterns: [], signs: [], sparks: [] };
        var x = -20;
        while (x < VW + 40) {
          var w = between(r, 70, 150), h = between(r, 200, 520);
          var win = [];
          for (var k = 0; k < 60; k++) win.push({ x: r(), y: r(), on: r() < 0.62, c: ['#ffd88a', '#cfe8ff', '#ffb0d8', '#ffe8b0'][Math.floor(r() * 4)] });
          d.towers.push({ x: x, w: w, h: h, c: ['#1c1a2a', '#221f32', '#1a2030', '#261c2c'][Math.floor(r() * 4)], win: win });
          if (r() < 0.6) d.signs.push({ x: x + w * between(r, 0.2, 0.8), y: 900 - h * between(r, 0.3, 0.8), h: between(r, 70, 140),
                                        c: ['#ff3a8a', '#3af0ff', '#ffe23a', '#7aff5a', '#ff6a2a', '#c84aff'][Math.floor(r() * 6)] });
          x += w + between(r, -10, 20);
        }
        for (var i = 0; i < 90; i++) d.stars.push({ x: r() * VW, y: r() * 320, s: between(r, 1, 2.6) });
        for (i = 0; i < 6; i++) d.bursts.push({ at: 0.6 + i * 0.75, x: between(r, 160, 1440), y: between(r, 120, 300),
                                                c: ['#ff3a8a', '#3af0ff', '#ffe23a', '#7aff5a', '#ff6a2a', '#c84aff'][i] });
        for (i = 0; i < 26; i++) d.lanterns.push({ x: i * 64 + 20, sw: r() * 6 });
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, 720);
        sky.addColorStop(0, '#060a24'); sky.addColorStop(0.65, '#2a1a4e'); sky.addColorStop(1, '#6a2a5a');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        d.stars.forEach(function (s, i) { ctx.fillStyle = rgba('#ffffff', 0.4 + 0.4 * Math.sin(t * 2 + i)); ctx.fillRect(s.x, s.y, s.s, s.s); });
        additive(ctx, function () { dot(ctx, '#fff4d0', 1280, 150, 90, 0.5); });
        ctx.fillStyle = '#fff6dc'; ctx.beginPath(); ctx.arc(1280, 150, 46, 0, K.TAU); ctx.fill();
        // fireworks
        d.bursts.forEach(function (bu) {
          var age = t - bu.at;
          if (age < 0 || age > 1.6) return;
          if (age < 0.3) { ctx.fillStyle = '#ffe8b0'; ctx.fillRect(bu.x - 2, bu.y + (0.3 - age) * 900, 4, 18); return; }
          var k = (age - 0.3) / 1.3;
          additive(ctx, function () {
            for (var j = 0; j < 24; j++) {
              var a = j / 24 * K.TAU, rr = 20 + k * 120;
              dot(ctx, bu.c, bu.x + Math.cos(a) * rr, bu.y + Math.sin(a) * rr + k * k * 60, 10, 1 - k);
            }
          });
        });
        // the towers, lit, signs up them
        d.towers.forEach(function (tw) {
          var top = 900 - tw.h;
          ctx.fillStyle = tw.c; ctx.fillRect(tw.x, top, tw.w, tw.h);
          tw.win.forEach(function (wn) {
            if (!wn.on) return;
            ctx.fillStyle = wn.c; ctx.fillRect(tw.x + 6 + wn.x * (tw.w - 18), top + 14 + wn.y * (tw.h - 40), 7, 9);
          });
        });
        d.signs.forEach(function (sg, i) {
          var on = Math.sin(t * 9 + i * 3) > -0.92;
          additive(ctx, function () { if (on) dot(ctx, sg.c, sg.x, sg.y + sg.h / 2, 40, 0.5, sg.h * 0.6); });
          ctx.fillStyle = '#100c16'; ctx.fillRect(sg.x - 14, sg.y, 28, sg.h);
          ctx.strokeStyle = on ? sg.c : '#3a2a3a'; ctx.lineWidth = 4; ctx.strokeRect(sg.x - 12, sg.y + 2, 24, sg.h - 4);
          var gr = seeded(i * 31 + 7);
          for (var g = 0; g < 3; g++) glyph(ctx, sg.x - 9, sg.y + 6 + g * (sg.h - 8) / 3, 18, (sg.h - 8) / 3 - 4, gr, on ? sg.c : '#3a2a3a', 3);
        });
        // the street, its lanterns across
        ctx.fillStyle = '#3a2a30'; ctx.fillRect(0, 700, VW, 200);
        ctx.fillStyle = 'rgba(255,90,140,0.08)'; ctx.fillRect(0, 700, VW, 200);
        ctx.strokeStyle = '#1a1a1a'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(0, 430); ctx.quadraticCurveTo(800, 500, VW, 430); ctx.stroke();
        d.lanterns.forEach(function (ln, i) {
          var u = ln.x / VW, y = 430 + Math.sin(u * Math.PI) * 52 + 26, sw = Math.sin(t * 1.6 + ln.sw) * 4;
          additive(ctx, function () { dot(ctx, '#ff3a2a', ln.x + sw, y, 26, 0.5); });
          ctx.fillStyle = i % 6 === 3 ? '#ffc83a' : '#e82a2a';
          ctx.beginPath(); ctx.ellipse(ln.x + sw, y, 12, 15, 0, 0, K.TAU); ctx.fill();
          ctx.fillStyle = '#e8b23a'; ctx.fillRect(ln.x + sw - 6, y - 16, 12, 3); ctx.fillRect(ln.x + sw - 6, y + 13, 12, 3);
        });
        // the dragon dance, weaving through the street from the right
        var head = lerp(1900, -260, seg(t, 0.6, 6.4));
        for (var i = 22; i >= 0; i--) {
          var x = head + i * 46, wv = Math.sin(t * 3 - i * 0.5);
          var y = 570 + wv * 30;
          if (x < -80 || x > VW + 80) continue;
          // the dancer under this length
          if (i % 2 === 0) {
            ctx.strokeStyle = '#6a4a2a'; ctx.lineWidth = 4;
            ctx.beginPath(); ctx.moveTo(x, y + 18); ctx.lineTo(x + 4, 700); ctx.stroke();
            ctx.fillStyle = i % 4 ? '#e8b23a' : '#d8282a'; ctx.fillRect(x - 9, 700, 18, 36);
            ctx.fillStyle = '#e8b88a'; ctx.fillRect(x - 6, 686, 12, 12);
            ctx.fillStyle = '#2a2a3a'; ctx.fillRect(x - 8, 736, 6, 30 + Math.sin(t * 9 + i) * 5); ctx.fillRect(x + 2, 736, 6, 30 - Math.sin(t * 9 + i) * 5);
          }
          var c = ['#e8b23a', '#d8282a', '#e8b23a', '#2a9a5a', '#d8282a'][i % 5];
          ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(x, y, 30, 24, wv * 0.4, 0, K.TAU); ctx.fill();
          ctx.fillStyle = '#f2f2ee'; ctx.fillRect(x - 24, y + 14, 48, 8);
          ctx.fillStyle = '#d8282a'; ctx.beginPath(); ctx.moveTo(x - 10, y - 22); ctx.lineTo(x, y - 40); ctx.lineTo(x + 10, y - 22); ctx.fill();
        }
        // the head and the pearl
        var hy = 560 + Math.sin(t * 3) * 30;
        ctx.save(); ctx.translate(head - 40, hy); ctx.rotate(Math.sin(t * 4) * 0.15);
        ctx.fillStyle = '#d8282a'; ctx.fillRect(-56, -40, 80, 64);
        ctx.fillStyle = '#e8b23a'; ctx.fillRect(-70, -6, 30, 32); ctx.fillRect(-50, -52, 60, 14);
        ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(-38, -20, 9, 0, K.TAU); ctx.fill();
        ctx.fillStyle = '#1a1a1a'; ctx.beginPath(); ctx.arc(-41, -20, 4, 0, K.TAU); ctx.fill();
        ctx.fillStyle = '#d8282a'; ctx.fillRect(-66, 24 + Math.abs(Math.sin(t * 5)) * 12, 56, 12);
        ctx.strokeStyle = '#e8b23a'; ctx.lineWidth = 6;
        ctx.beginPath(); ctx.moveTo(-10, -50); ctx.lineTo(16, -90); ctx.moveTo(6, -50); ctx.lineTo(34, -84); ctx.stroke();
        ctx.strokeStyle = '#ffe08a'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.moveTo(-66, 10); ctx.quadraticCurveTo(-110, 20, -130, 0 + Math.sin(t * 3) * 10); ctx.stroke();
        ctx.restore();
        var px = head - 170, py = 490 + Math.sin(t * 3.4) * 40;
        additive(ctx, function () { dot(ctx, '#fff0b0', px, py, 60, 0.8); });
        ctx.fillStyle = '#fff6dc'; ctx.beginPath(); ctx.arc(px, py, 16, 0, K.TAU); ctx.fill();
        ctx.strokeStyle = '#6a4a2a'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(px, py + 16); ctx.lineTo(px + 10, 700); ctx.stroke();
        ctx.fillStyle = '#e8b23a'; ctx.fillRect(px + 2, 700, 18, 36); ctx.fillStyle = '#e8b88a'; ctx.fillRect(px + 5, 686, 12, 12);
        ctx.fillStyle = '#2a2a3a'; ctx.fillRect(px + 3, 736, 6, 30); ctx.fillRect(px + 13, 736, 6, 30);
        // firecrackers
        if (seg(t, 2.6, 3.4) > 0 && seg(t, 2.6, 3.4) < 1) {
          additive(ctx, function () {
            for (var j = 0; j < 30; j++) {
              var a = h1(j) * K.TAU, rr = h1(j * 3) * 90 * seg(t, 2.6, 3.4);
              dot(ctx, j % 2 ? '#ffd23a' : '#ff4a2a', 360 + Math.cos(a) * rr, 730 + Math.sin(a) * rr * 0.6, 8, 1 - seg(t, 2.6, 3.4));
            }
          });
        }
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'Neon Night Market').toUpperCase();
        var k = seg(t, 4.5, 5.0);
        if (k <= 0) return;
        ctx.save();
        ctx.translate(800, 250);
        // a dark sign board on its brackets, the name in neon tubing
        // flickering on letter by letter
        var size = fitSize(ctx, name, 'bold #px ' + HEAVY, 92, 1120, 0.08);
        ctx.font = 'bold ' + size + 'px ' + HEAVY;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        var w = Math.min(1240, ctx.measureText(name).width + 140);
        ctx.fillStyle = 'rgba(10,6,18,0.88)'; ctx.fillRect(-w / 2, -82, w, 164);
        ctx.strokeStyle = '#3af0ff'; ctx.lineWidth = 6; ctx.shadowColor = '#3af0ff'; ctx.shadowBlur = 24 * k;
        ctx.strokeRect(-w / 2 + 10, -72, w - 20, 144);
        var shown = Math.floor(k * name.length + 0.5), flick = Math.sin(t * 40) > -0.3;
        var txt = name.slice(0, shown);
        ctx.shadowColor = '#ff3a8a'; ctx.shadowBlur = 30;
        ctx.fillStyle = flick || k >= 1 ? '#ffd8ec' : '#a85a7a';
        ctx.fillText(txt + ' '.repeat(Math.max(0, name.length - shown)), 0, 6);
        ctx.shadowBlur = 0;
        ctx.restore();
      }
    });
  }

  // ===================================================== world-page picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var RED = '#c4281c', BLUE = '#2f6aa8', GOLDC = '#e8b23a';
    function cap(colour) {
      return [{ t: 'box', p: [0, 6.15, -0.1], s: [2.3, 0.7, 2.3], c: colour },
              { t: 'box', p: [0, 5.95, 1.1], s: [2.2, 0.18, 1.1], c: '#2a2a2a' },
              { t: 'box', p: [0, 6.55, -0.1], s: [1.6, 0.18, 1.6], c: '#ffffff' }];
    }
    function cart(k, x, y, z, yaw, colour) {
      k.attach(x, y + 0.44, z, yaw, [
        { t: 'box', p: [0, 1.5, 0], s: [4.2, 0.6, 7.8], c: '#3a3632', m: 'metal' },
        { t: 'cyl', p: [0, 3.0, 2.0], s: [2.6, 3.4, 2.6], c: '#2e2c2a', r: [Math.PI / 2, 0, 0], m: 'metal' },
        { t: 'cyl', p: [0, 5.3, 2.6], s: [0.9, 2.2, 0.9], c: '#1e1c1a', m: 'metal' },
        { t: 'cyl', p: [0, 6.5, 2.6], s: [1.4, 0.4, 1.4], c: GOLDC, m: 'metal' },
        { t: 'box', p: [0, 3.2, -1.7], s: [4.6, 2.8, 4.0], c: colour },
        { t: 'box', p: [0, 4.85, -1.7], s: [4.0, 0.6, 3.4], c: GOLDC, m: 'metal' },
        { t: 'cyl', p: [-2.0, 0.85, 2.4], s: [1.7, 0.5, 1.7], c: '#2a2826', r: [0, 0, Math.PI / 2] },
        { t: 'cyl', p: [2.0, 0.85, 2.4], s: [1.7, 0.5, 1.7], c: '#2a2826', r: [0, 0, Math.PI / 2] },
        { t: 'cyl', p: [-2.0, 0.85, -2.4], s: [1.7, 0.5, 1.7], c: '#2a2826', r: [0, 0, Math.PI / 2] },
        { t: 'cyl', p: [2.0, 0.85, -2.4], s: [1.7, 0.5, 1.7], c: '#2a2826', r: [0, 0, Math.PI / 2] }
      ]);
    }
    Thumbs.registerWorld('rr_nightmarket', {
      sky: { top: '#060a24', horizon: '#5a2a5a', sun: [-0.3, 0.6, 0.5], clouds: 0.2, tint: '#a0a8ff' },
      camera: [[-1, 8.5, 38], [6, 7, -14], 62],
      build: function (parts, k) {
        var NEONS = ['#ff3a8a', '#3af0ff', '#ffe23a', '#7aff5a', '#ff6a2a', '#c84aff'];
        k.box([0, -0.3, 0], [240, 0.6, 220], '#3a3440', { st: 1 });
        // Dragon Avenue coming down to the crossing, the tram line across it
        k.box([6, 0.02, -30], [18, 0.06, 140], '#6a3a3a');
        k.box([0, 0.16, 12], [140, 0.3, 5.6], '#4a4a50');
        for (var rr = -1; rr <= 1; rr += 2) k.box([0, 0.4, 12 + rr * 0.75], [140, 0.2, 0.3], '#8a8a8a', { m: 'metal' });
        // our cart held at the barrier, its crew; theirs at the gong
        cart(k, -20, 0.1, 12, Math.PI / 2, RED);
        k.player(-25, 16, Math.PI / 2, { anim: 'run', time: 0.3, wear: cap(RED) });
        k.player(-23, 7, Math.PI / 2 + 0.3, { anim: 'idle', time: 0.2, wear: cap(RED) });
        k.player(20, 18, -2.4, { anim: 'idle', time: 0.6, wear: cap(BLUE) });
        k.box([20, 3.6, 22], [0.5, 7.0, 0.5], '#b8202a');
        k.shape('cyl', [20, 4.2, 20.6], [4.4, 0.4, 4.4], '#c8902a', { m: 'metal', r: [Math.PI / 2, 0, 0] });
        for (var g = 0; g < 4; g++) k.box([-9 + g * 2.2, 4.2, 9.2], [2.2, 0.4, 0.4], g % 2 ? '#e8b23a' : '#d8282a');
        k.box([-10.6, 2.1, 9.2], [0.6, 4.2, 0.6], '#e8e4dc');
        // the dragon, dancing down the avenue onto the crossing
        var prev = null;
        for (var i = 0; i < 14; i++) {
          var z = 6 - i * 3.4, x = 6 + Math.sin(i * 0.6) * 3.0, y = 6.0 + Math.sin(i * 0.8 + 0.6) * 1.2;
          if (prev) {
            var dx = x - prev[0], dy = y - prev[1], dz = z - prev[2], len = Math.sqrt(dx * dx + dy * dy + dz * dz);
            k.shape('cyl', [(x + prev[0]) / 2, (y + prev[1]) / 2, (z + prev[2]) / 2], [2.6, len + 0.4, 2.6],
                    ['#e8b23a', '#d8282a', '#e8b23a', '#2a9a5a'][i % 4],
                    { r: [Math.PI / 2 - Math.atan2(dy, Math.hypot(dx, dz)) * 0, Math.atan2(dx, dz), 0] });
            k.box([(x + prev[0]) / 2, (y + prev[1]) / 2 + 1.5, (z + prev[2]) / 2], [0.4, 1.0, 2.0], '#d8282a', { r: [0, Math.atan2(dx, dz), 0] });
          }
          if (i % 2 === 1) {
            k.box([x, y - 2.8, z], [0.2, 3.2, 0.2], '#6a4a2a');
            k.box([x, 1.0, z], [1.2, 2.0, 0.8], '#2a2a3a');
            k.box([x, 2.9, z], [1.6, 1.8, 0.9], i % 4 === 1 ? '#e8b23a' : '#d8282a');
            k.box([x, 4.1, z], [0.9, 0.9, 0.9], '#e8b88a');
          }
          prev = [x, y, z];
        }
        k.box([6, 6.6, 8.6], [3.6, 3.0, 4.2], '#d8282a');
        k.box([6, 6.0, 10.8], [3.0, 1.6, 1.4], '#e8b23a');
        k.box([6, 4.9, 10.2], [2.8, 0.6, 2.4], '#d8282a', { r: [0.4, 0, 0] });
        k.box([4.9, 7.4, 10.6], [0.8, 0.8, 0.4], '#ffffff', { m: 'neon' });
        k.box([7.1, 7.4, 10.6], [0.8, 0.8, 0.4], '#ffffff', { m: 'neon' });
        k.box([4.8, 9.2, 7.6], [0.4, 2.8, 0.4], '#e8b23a', { r: [-0.7, 0, 0.3] });
        k.box([7.2, 9.2, 7.6], [0.4, 2.8, 0.4], '#e8b23a', { r: [-0.7, 0, -0.3] });
        k.shape('sph', [6, 9.4, 16], [1.8, 1.8, 1.8], '#fff2c8', { m: 'neon' });
        k.box([6, 4.8, 17], [0.2, 7.0, 0.2], '#6a4a2a', { r: [0.2, 0, 0] });
        // the shops down both sides of the avenue, lit and signed
        for (var side = -1; side <= 1; side += 2) {
          for (var b2 = 0; b2 < 4; b2++) {
            var bx = 6 + side * 17, bz = -8 - b2 * 18, h = 22 + ((b2 + (side > 0 ? 1 : 0)) % 3) * 8;
            k.box([bx, h / 2, bz], [14, h, 16], ['#2c2a36', '#26303a', '#30263a'][(b2 + side + 3) % 3]);
            for (var r = 0; r < Math.floor((h - 6) / 4); r++) {
              for (var q = 0; q < 3; q++) {
                if ((b2 * 7 + r * 3 + q + side) % 5 === 0) continue;
                k.box([bx - side * 7.05, 7 + r * 4, bz - 5 + q * 5], [0.1, 2.2, 2.6], ['#ffd88a', '#cfe8ff', '#ffb0d8'][(b2 + r + q) % 3], { m: 'neon' });
              }
            }
            k.box([bx - side * 8.6, 13, bz + 6], [3.0, 10, 0.4], NEONS[(b2 * 2 + (side > 0 ? 1 : 0)) % NEONS.length], { m: 'neon' });
            k.box([bx - side * 7.1, 2.0, bz], [0.3, 3.4, 13], ['#ffe0a0', '#d8f8e8', '#ffd8e8'][b2 % 3], { m: 'neon' });
            k.box([bx - side * 8.0, 4.2, bz], [2.0, 0.3, 14], ['#c8282a', '#2a7a5a', '#e8a62a'][b2 % 3]);
          }
        }
        for (var ln = 0; ln < 3; ln++) {
          for (var l = 0; l < 7; l++) {
            k.shape('sph', [-6 + l * 4, 12 - Math.sin(l / 6 * Math.PI) * 1.4, -6 - ln * 16], [1.2, 1.5, 1.2], l % 5 === 2 ? '#ffc83a' : '#ff2a2a', { m: 'neon' });
          }
        }
        // the pagoda lit up on its hill beyond, the moon, a firework
        for (var p = 0; p < 6; p++) {
          k.box([18, 30 + p * 6, -130], [12 - p * 1.4, 4.6, 12 - p * 1.4], p % 2 ? '#f2dcc0' : '#f2e8d4');
          k.box([18, 32.6 + p * 6, -130], [16 - p * 1.6, 0.6, 16 - p * 1.6], '#2e6a4a');
        }
        k.shape('sph', [-40, 80, -170], [14, 14, 14], '#fff6dc', { m: 'neon' });
        for (var f = 0; f < 14; f++) {
          var a2 = f / 14 * Math.PI * 2;
          k.box([40 + Math.cos(a2) * 12, 64 + Math.sin(a2) * 12, -140], [1.6, 1.6, 1.6], NEONS[f % 3], { m: 'neon' });
        }
      }
    });
  }
})(window);
