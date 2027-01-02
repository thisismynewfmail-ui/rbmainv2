/* The Hundred-Year Inn (Prop Panic): its painted screens and signs, its
   moving scenery, the client half of the Hour of the Old Things, its arrival
   scene and its world-page picture
   (app/game/maps/events/prop_panic/yokai.py builds the inn,
   app/game/worlds/area_rules/prop_panic/yokai.py runs the hour).

   Rigs (all drawn, none solid):
     yokai_inn        the inn's own face: its round windows open and look at
                      you, its brows go up, its door curtain is a tongue
     yokai_moon       the moon, and the rabbit pounding rice cakes on it
     yokai_drum       the great drum on the hill, the log that strikes it and
                      the eye in its skin
     yokai_wheel      the water wheel, its flume and its splash
     yokai_river      the river in the gorge and the lanterns drifting down it
     yokai_falls      the falls, their spray
     yokai_lanterns   strings of paper lanterns swaying
     yokai_koi        the carp in the pond (they come to be fed)
     yokai_deerscarer the bamboo pipe that fills, tips and knocks
     yokai_cat        the innkeeper's cat on the desk: two tails
     yokai_cinders    the cinder crew stoking the boiler
     yokai_boiler     the boiler: its fire, its gauges, its pipes
     yokai_umbrellas  the umbrella room's ceiling, opening and turning
     yokai_shadows    shadows on the paper screens, some of them of nobody
     yokai_people     the innkeeper, the bathers, the cooks, the musicians...
     yokai_monkeys    the monkeys in the open-air bath
     yokai_tales      a hundred candles for a hundred ghost stories
     yokai_parade     the small parade that crosses the covered bridge
     yokai_carps      carp streamers over the court
     yokai_foxfire    cold little flames along the hundred gates
     yokai_foxes      the shrine's stone foxes, who watch
     yokai_pot        the giant rice pot and the noodle vats
     yokai_hells      the boiling springs and the geyser
     yokai_noren      door curtains
     yokai_pinwheels  the stone children's pinwheels
     yokai_glow       the spring cave's light, the bamboo that is lit inside
     yokai_cranes     a flight of folded paper
     yokai_room100    a room number that will not make up its mind
     yokai_phone      a telephone being told how long it has to go
     yokai_foxrain    a shower out of a clear sky
     yokai_stars      the stars
     yokai_steam      steam wherever there is hot water */
(function (global) {
  'use strict';
  var NAME = 'The Hundred-Year Inn', ACCENT = '#ff9a3a';
  var TAU = Math.PI * 2;
  var CEDAR = '#7c4a2c', CEDAR_DK = '#4c2c1c', HINOKI = '#d2a468', PAPER = '#ffdf9c', VERM = '#e2452a', GOLD = '#f0c040';
  var INK = '#1e1c26', INDIGO = '#33479a', STONE = '#9298a4', SPRING = '#46d8cc';

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    // the great drum: one beat, felt more than heard
    GA.register('pp_yk_drum', function (vol) {
      this.tone({ type: 'sine', freq: 92, freqEnd: 44, dur: 0.9, gain: 0.34 * vol });
      this.noise({ filter: 'lowpass', freq: 420, freqEnd: 90, dur: 0.35, gain: 0.26 * vol });
      this.later(230, function () { this.tone({ type: 'sine', freq: 66, freqEnd: 40, dur: 0.8, gain: 0.12 * vol }); });
    });
    // a wooden knock: the deer-scarer, a clog on a step, a thing hopping
    GA.register('pp_yk_tok', function (vol) {
      this.tone({ type: 'triangle', freq: 880, freqEnd: 520, dur: 0.07, gain: 0.14 * vol });
      this.noise({ filter: 'bandpass', freq: 1300, dur: 0.05, gain: 0.12 * vol });
    });
    // an eye opening
    GA.register('pp_yk_blink', function (vol) {
      this.tone({ type: 'sine', freq: 300, freqEnd: 760, dur: 0.12, gain: 0.08 * vol });
      this.later(70, function () { this.tone({ type: 'sine', freq: 980, dur: 0.05, gain: 0.05 * vol }); });
    });
    // old things talking among themselves
    GA.register('pp_yk_whisper', function (vol) {
      for (var i = 0; i < 7; i++) {
        (function (k) {
          this.later(k * 95 + (k % 3) * 25, function () { this.noise({ filter: 'bandpass', freq: 1700 + (k * 577) % 1500, dur: 0.07, gain: 0.05 * vol }); });
        }).call(this, i);
      }
    });
    // the hour begins: a gong, and everything on the shelves rattling
    GA.register('pp_yk_hour', function (vol) {
      [110, 164.8, 219.4, 331].forEach(function (f, i) {
        this.tone({ type: i ? 'sine' : 'triangle', freq: f, freqEnd: f * 0.985, dur: 2.6 - i * 0.4, gain: (0.13 - i * 0.025) * vol });
      }, this);
      for (var i = 0; i < 9; i++) this.later(150 + i * 70, function () { this.tone({ type: 'triangle', freq: 1500 + (i * 331) % 900, dur: 0.04, gain: 0.03 * vol }); });
    });
    // and is over: a cock a long way off
    GA.register('pp_yk_dawn', function (vol) {
      [[520, 0, 0.16], [660, 170, 0.14], [780, 320, 0.5]].forEach(function (n) {
        this.later(n[1], function () { this.tone({ type: 'sawtooth', freq: n[0], freqEnd: n[0] * (n[2] > 0.3 ? 0.72 : 1.1), dur: n[2], gain: 0.045 * vol }); });
      }, this);
    });
    // somebody snoring where nothing should be asleep
    GA.register('pp_yk_snore', function (vol) {
      this.noise({ filter: 'lowpass', freq: 260, freqEnd: 420, dur: 0.6, gain: 0.16 * vol });
      this.later(720, function () { this.tone({ type: 'sine', freq: 640, freqEnd: 420, dur: 0.5, gain: 0.05 * vol }); });
    });
    GA.register('pp_yk_bow', function (vol) {
      [784, 988, 1175].forEach(function (f, i) { this.later(i * 90, function () { this.tone({ type: 'sine', freq: f, dur: 0.5, gain: 0.05 * vol }); }); }, this);
    });
    GA.register('pp_yk_koto', function (vol) {
      [293.7, 311.1, 392, 440, 587.3, 440, 392, 311.1].forEach(function (f, i) {
        this.later(i * 210 + (i % 2) * 40, function () { this.tone({ type: 'triangle', freq: f, freqEnd: f * 0.994, dur: 0.9, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('pp_yk_meow', function (vol) {
      this.tone({ type: 'sawtooth', freq: 480, freqEnd: 720, dur: 0.18, gain: 0.05 * vol });
      this.later(170, function () { this.tone({ type: 'sawtooth', freq: 720, freqEnd: 390, dur: 0.34, gain: 0.05 * vol }); });
    });
    GA.register('pp_yk_geyser', function (vol) {
      this.noise({ filter: 'highpass', freq: 900, freqEnd: 2600, dur: 1.8, gain: 0.12 * vol });
      this.noise({ filter: 'lowpass', freq: 240, dur: 1.4, gain: 0.14 * vol });
    });
    GA.register('pp_yk_chime', function (vol) {
      [2093, 2637, 3136].forEach(function (f, i) { this.later(i * 130, function () { this.tone({ type: 'sine', freq: f, dur: 0.7, gain: 0.03 * vol }); }); }, this);
    });
    GA.register('pp_yk_creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 150, freqEnd: 210, dur: 0.5, gain: 0.03 * vol });
      this.later(420, function () { this.tone({ type: 'sawtooth', freq: 190, freqEnd: 130, dur: 0.5, gain: 0.03 * vol }); });
    });
  }

  // ============================================================== pictures
  var T = global.Textures;
  function seeded(n) { var s = n * 7919 % 2147483647 || 1; return function () { s = s * 16807 % 2147483647; return (s - 1) / 2147483646; }; }
  /* A picture drawn in the units of the board it goes on (``w`` by ``h``), so
     a circle on a long scroll comes out round. */
  function picture(name, w, h, fn) {
    if (!T || !T.registerPainter) return;
    T.registerPainter(name, function (c) {
      var S = T.CELL || 128;
      c.save(); c.scale(S / w, S / h); c.lineCap = 'round'; c.lineJoin = 'round';
      fn(c, w, h);
      c.restore();
    });
  }
  function box(c, x, y, w, h, fill) { c.fillStyle = fill; c.fillRect(x, y, w, h); }
  function dot(c, x, y, r, fill) { c.fillStyle = fill; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); }
  function line(c, pts, w, stroke) {
    c.strokeStyle = stroke; c.lineWidth = w; c.beginPath();
    pts.forEach(function (p, i) { c[i ? 'lineTo' : 'moveTo'](p[0], p[1]); });
    c.stroke();
  }
  function shape(c, pts, fill) {
    c.fillStyle = fill; c.beginPath();
    pts.forEach(function (p, i) { c[i ? 'lineTo' : 'moveTo'](p[0], p[1]); });
    c.closePath(); c.fill();
  }
  /* "A hundred", in five strokes of the brush: the inn's mark. */
  function hundred(c, x, y, s, ink) {
    line(c, [[x - 0.46 * s, y - 0.44 * s], [x + 0.46 * s, y - 0.44 * s]], 0.12 * s, ink);
    line(c, [[x + 0.02 * s, y - 0.42 * s], [x - 0.1 * s, y - 0.18 * s]], 0.1 * s, ink);
    line(c, [[x - 0.3 * s, y - 0.16 * s], [x - 0.3 * s, y + 0.46 * s]], 0.11 * s, ink);
    line(c, [[x - 0.3 * s, y - 0.16 * s], [x + 0.3 * s, y - 0.16 * s], [x + 0.3 * s, y + 0.46 * s]], 0.11 * s, ink);
    line(c, [[x - 0.28 * s, y + 0.14 * s], [x + 0.28 * s, y + 0.14 * s]], 0.08 * s, ink);
    line(c, [[x - 0.3 * s, y + 0.44 * s], [x + 0.3 * s, y + 0.44 * s]], 0.1 * s, ink);
  }
  /* The hot-water sign every bath house hangs out: a tub and three breaths of steam. */
  function onsen(c, x, y, s, ink) {
    c.strokeStyle = ink; c.lineWidth = 0.11 * s;
    c.beginPath(); c.ellipse(x, y + 0.16 * s, 0.44 * s, 0.27 * s, 0, -0.5, Math.PI + 0.5); c.stroke();
    [-0.2, 0, 0.2].forEach(function (dx, i) {
      var top = i === 1 ? -0.56 : -0.42;
      c.beginPath(); c.moveTo(x + dx * s, y + 0.14 * s);
      c.bezierCurveTo(x + (dx - 0.12) * s, y - 0.06 * s, x + (dx + 0.12) * s, y - 0.2 * s, x + dx * s, y + top * s); c.stroke();
    });
  }
  function leafShape(c, x, y, r, a, fill) {
    c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = fill; c.beginPath();
    for (var k = 0; k < 14; k++) {
      var q = k / 14 * TAU, rr = k % 2 ? r * 0.42 : r * (k === 7 ? 0.5 : 1);
      c[k ? 'lineTo' : 'moveTo'](Math.sin(q) * rr, -Math.cos(q) * rr);
    }
    c.closePath(); c.fill(); c.fillRect(-r * 0.05, 0, r * 0.1, r * 1.3); c.restore();
  }
  function crane(c, x, y, s, flip, body) {
    c.save(); c.translate(x, y); c.scale(flip ? -s : s, s);
    shape(c, [[0, 0], [-1.3, -0.9], [-0.3, -0.25]], body); shape(c, [[0.1, 0], [1.1, -1.1], [0.5, -0.1]], body);
    c.fillStyle = body; c.beginPath(); c.ellipse(0.1, 0, 0.55, 0.2, 0.1, 0, TAU); c.fill();
    line(c, [[0.55, 0], [1.15, -0.24]], 0.1, body); dot(c, 1.2, -0.27, 0.1, '#d8302a');
    line(c, [[1.24, -0.26], [1.5, -0.2]], 0.05, INK);
    shape(c, [[-1.3, -0.9], [-1.0, -0.5], [-0.8, -0.62]], INK); shape(c, [[1.1, -1.1], [0.85, -0.62], [0.72, -0.76]], INK);
    line(c, [[-0.4, 0.05], [-1.1, 0.3]], 0.06, INK);
    c.restore();
  }
  function pineBranch(c, x, y, s, flip) {
    var d = flip ? -1 : 1;
    line(c, [[x, y], [x + d * 0.9 * s, y + 0.25 * s], [x + d * 1.7 * s, y + 0.1 * s]], 0.12 * s, '#5e4030');
    [[0.5, 0.0, 0.5], [1.05, 0.08, 0.6], [1.7, -0.05, 0.46]].forEach(function (p, i) {
      c.fillStyle = i % 2 ? '#2f7a4a' : '#256a42';
      c.beginPath(); c.ellipse(x + d * p[0] * s, y + p[1] * s, p[2] * s, 0.2 * s, 0, 0, TAU); c.fill();
      c.fillStyle = 'rgba(160,220,140,0.4)'; c.beginPath(); c.ellipse(x + d * p[0] * s, y + (p[1] - 0.06) * s, p[2] * 0.7 * s, 0.09 * s, 0, 0, TAU); c.fill();
    });
  }
  function waves(c, x0, x1, y, r, ink, paper) {
    for (var x = x0; x < x1 + r; x += r * 1.5) {
      [1, 0.7, 0.4].forEach(function (k, i) { dot(c, x, y, r * k, i % 2 ? paper : ink); });
    }
  }

  // ---- screens, floors, tiles
  picture('yk_shoji', 4.6, 6.2, function (c, w, h) {
    c.fillStyle = 'rgba(255,196,110,0.25)'; c.fillRect(0, h * 0.55, w, h * 0.45);
    for (var i = 1; i < 4; i++) box(c, i * w / 4 - 0.05, 0, 0.1, h, CEDAR_DK);
    for (var j = 1; j < 6; j++) box(c, 0, j * h / 6 - 0.05, w, 0.1, CEDAR_DK);
    box(c, 0, 0, w, 0.22, CEDAR_DK); box(c, 0, h - 0.24, w, 0.24, CEDAR_DK); box(c, 0, 0, 0.2, h, CEDAR_DK); box(c, w - 0.2, 0, 0.2, h, CEDAR_DK);
  });
  picture('yk_moonwin', 9.2, 9.2, function (c, w) {
    for (var i = 1; i < 6; i++) { box(c, i * w / 6 - 0.08, 0, 0.16, w, CEDAR_DK); box(c, 0, i * w / 6 - 0.08, w, 0.16, CEDAR_DK); }
    pineBranch(c, 0.6, 6.4, 3.2, false);
  });
  picture('yk_ribs', 8, 8, function (c) {
    for (var i = 0; i < 9; i++) { box(c, 0, i * 0.92 + 0.1, 8, 0.12, 'rgba(120,40,10,0.35)'); box(c, 0, i * 0.92 + 0.26, 8, 0.2, 'rgba(255,255,220,0.22)'); }
  });
  picture('yk_chochin', 6.4, 2.4, function (c) {
    for (var i = 0; i < 9; i++) box(c, 0, i * 0.28 + 0.02, 6.4, 0.05, 'rgba(110,20,10,0.45)');
    [0.8, 2.4, 4.0, 5.6].forEach(function (x) { hundred(c, x, 1.2, 1.2, '#2a0e0a'); });
    box(c, 0, 0, 6.4, 0.18, 'rgba(60,10,5,0.5)'); box(c, 0, 2.22, 6.4, 0.18, 'rgba(60,10,5,0.5)');
  });
  picture('yk_wagasa', 10, 4, function (c) {
    box(c, 0, 1.35, 10, 0.75, '#fff2d4');
    box(c, 0, 1.28, 10, 0.08, 'rgba(0,0,0,0.35)'); box(c, 0, 2.08, 10, 0.08, 'rgba(0,0,0,0.35)');
    for (var i = 0; i < 24; i++) box(c, i * 10 / 24, 0, 0.07, 4, 'rgba(20,8,4,0.4)');
    box(c, 0, 3.72, 10, 0.28, '#fff2d4'); box(c, 0, 0, 10, 0.4, INK);
  });
  picture('yk_tatami', 7, 7, function (c) {
    for (var i = 0; i < 56; i++) box(c, i * 0.125, 0, 0.05, 7, i % 2 ? 'rgba(90,110,50,0.28)' : 'rgba(255,255,220,0.18)');
    for (var j = 0; j < 28; j++) box(c, 0, j * 0.25, 7, 0.03, 'rgba(90,100,40,0.16)');
    [[0, 0.26], [3.24, 0.52], [6.74, 0.26]].forEach(function (q) { box(c, q[0], 0, q[1], 7, '#2f5a48'); });
    [0.13, 3.37, 3.63, 6.87].forEach(function (x) { for (var k = 0; k < 14; k++) dot(c, x, k * 0.5 + 0.25, 0.05, '#e0c878'); });
    box(c, 0, 0, 7, 0.06, 'rgba(0,0,0,0.3)');
  });
  picture('yk_namako', 8, 8, function (c) {
    box(c, 0, 0, 8, 8, '#3a4258');
    c.strokeStyle = '#f4f0e6'; c.lineWidth = 0.42;
    for (var i = -8; i <= 16; i += 4) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i + 8, 8); c.stroke(); c.beginPath(); c.moveTo(i + 8, 0); c.lineTo(i, 8); c.stroke(); }
    c.strokeStyle = 'rgba(0,0,0,0.18)'; c.lineWidth = 0.1;
    for (i = -8; i <= 16; i += 4) { c.beginPath(); c.moveTo(i + 0.3, 0); c.lineTo(i + 8.3, 8); c.stroke(); }
  });
  picture('yk_leaves', 8, 8, function (c) {
    var r = seeded(5);
    for (var i = 0; i < 46; i++) leafShape(c, r() * 8, r() * 8, 0.5 + r() * 0.5, r() * TAU, ['rgba(255,224,120,0.45)', 'rgba(110,10,0,0.28)', 'rgba(255,150,60,0.4)'][i % 3]);
  });
  picture('yk_bamboo', 2.7, 16, function (c) {
    for (var i = 0; i < 8; i++) {
      box(c, 0, i * 2, 2.7, 0.16, 'rgba(30,60,20,0.6)'); box(c, 0, i * 2 + 0.16, 2.7, 0.2, 'rgba(240,255,200,0.4)');
      box(c, 0, i * 2 + 1.2, 2.7, 0.8, 'rgba(30,70,20,0.12)');
    }
  });
  picture('yk_gravel', 7, 7, function (c) {
    for (var i = 0; i < 14; i++) {
      var y = i * 0.5 + 0.25;
      c.strokeStyle = 'rgba(90,84,70,0.34)'; c.lineWidth = 0.13; c.beginPath(); c.moveTo(0, y);
      c.bezierCurveTo(1.75, y - 0.16, 1.75, y - 0.16, 3.5, y); c.bezierCurveTo(5.25, y + 0.16, 5.25, y + 0.16, 7, y); c.stroke();
      c.strokeStyle = 'rgba(255,255,255,0.4)'; c.lineWidth = 0.1; c.beginPath(); c.moveTo(0, y + 0.13);
      c.bezierCurveTo(1.75, y - 0.03, 1.75, y - 0.03, 3.5, y + 0.13); c.bezierCurveTo(5.25, y + 0.29, 5.25, y + 0.29, 7, y + 0.13); c.stroke();
    }
  });
  picture('yk_rings', 12, 12, function (c) {
    for (var i = 1; i < 11; i++) {
      c.strokeStyle = i % 2 ? 'rgba(90,84,70,0.4)' : 'rgba(255,255,255,0.5)'; c.lineWidth = 0.2;
      c.beginPath(); c.arc(6, 6, i * 0.58, 0, TAU); c.stroke();
    }
  });
  picture('yk_rope', 8, 1, function (c) {
    for (var i = -1; i < 17; i++) shape(c, [[i * 0.5, 1], [i * 0.5 + 0.24, 1], [i * 0.5 + 0.66, 0], [i * 0.5 + 0.42, 0]], 'rgba(90,60,20,0.45)');
  });

  // ---- patterns on cloth, clay and wood
  picture('yk_waves', 8, 8, function (c) {
    for (var row = 0; row < 9; row++) {
      for (var k = -1; k < 6; k++) {
        var x = k * 2 + (row % 2 ? 1 : 0), y = row + 0.4;
        [1, 0.68, 0.36].forEach(function (r) { c.strokeStyle = 'rgba(255,255,255,0.75)'; c.lineWidth = 0.12; c.beginPath(); c.arc(x, y, r, Math.PI, TAU); c.stroke(); });
      }
    }
  });
  picture('yk_asanoha', 8, 8, function (c) {
    c.strokeStyle = 'rgba(255,255,255,0.6)'; c.lineWidth = 0.1;
    for (var i = 0; i < 4; i++) {
      for (var j = 0; j < 4; j++) {
        var x = i * 2 + 1, y = j * 2 + 1;
        for (var k = 0; k < 6; k++) {
          var a = k * TAU / 6;
          c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * 1.05, y + Math.sin(a) * 1.05); c.stroke();
          c.beginPath(); c.moveTo(x + Math.cos(a) * 1.05, y + Math.sin(a) * 1.05); c.lineTo(x + Math.cos(a + TAU / 12) * 0.5, y + Math.sin(a + TAU / 12) * 0.5);
          c.lineTo(x + Math.cos(a + TAU / 6) * 1.05, y + Math.sin(a + TAU / 6) * 1.05); c.stroke();
        }
      }
    }
  });
  picture('yk_kokeshi', 3.6, 1.7, function (c) {
    [0.45, 1.35, 2.25, 3.15].forEach(function (x, i) {
      for (var k = 0; k < 8; k++) { var a = k * TAU / 8; c.fillStyle = i % 2 ? '#d8302a' : '#c83a7a'; c.beginPath(); c.ellipse(x + Math.cos(a) * 0.2, 0.75 + Math.sin(a) * 0.2, 0.17, 0.09, a, 0, TAU); c.fill(); }
      dot(c, x, 0.75, 0.09, GOLD); line(c, [[x, 1.0], [x - 0.12, 1.4]], 0.06, '#3a8a42'); line(c, [[x, 1.1], [x + 0.18, 1.3]], 0.06, '#3a8a42');
    });
    box(c, 0, 0.12, 3.6, 0.12, '#d8302a'); box(c, 0, 1.52, 3.6, 0.1, '#d8302a');
  });
  picture('yk_tomoe', 2.3, 2.3, function (c) {
    for (var k = 0; k < 20; k++) dot(c, 1.15 + Math.cos(k * TAU / 20) * 1.04, 1.15 + Math.sin(k * TAU / 20) * 1.04, 0.055, INK);
    for (k = 0; k < 3; k++) {
      var a = k * TAU / 3, x = 1.15 + Math.cos(a) * 0.36, y = 1.15 + Math.sin(a) * 0.36;
      dot(c, x, y, 0.24, INK);
      c.strokeStyle = INK; c.lineWidth = 0.17; c.beginPath(); c.arc(1.15, 1.15, 0.62, a + 0.1, a + 1.5); c.stroke();
    }
  });
  picture('yk_scales', 6, 6, function (c) {
    for (var row = 0; row < 9; row++) {
      for (var k = -1; k < 8; k++) {
        c.strokeStyle = 'rgba(255,255,255,0.8)'; c.lineWidth = 0.14; c.beginPath();
        c.arc(k * 0.9 + (row % 2 ? 0.45 : 0), row * 0.68, 0.45, 0, Math.PI); c.stroke();
      }
    }
  });
  picture('yk_go', 2.1, 2.1, function (c) {
    for (var i = 0; i < 11; i++) { box(c, 0.1 + i * 0.19, 0.1, 0.02, 1.9, '#3a2410'); box(c, 0.1, 0.1 + i * 0.19, 1.9, 0.02, '#3a2410'); }
    var r = seeded(9);
    for (i = 0; i < 16; i++) dot(c, 0.1 + Math.floor(r() * 11) * 0.19, 0.1 + Math.floor(r() * 11) * 0.19, 0.08, i % 2 ? INK : '#fdfaf2');
  });
  picture('yk_barrel', 7.2, 2.4, function (c) {
    for (var i = 0; i < 48; i++) box(c, i * 0.15, 0, 0.05, 2.4, 'rgba(120,80,20,0.25)');
    [1.8, 5.4].forEach(function (x) { dot(c, x, 1.2, 0.78, '#d8302a'); hundred(c, x, 1.2, 1.05, '#fff8e4'); });
    [0, 3.6, 7.2].forEach(function (x) { onsen(c, x, 1.25, 0.9, '#2a4a9a'); });
  });
  picture('yk_teachest', 2.3, 1.8, function (c) {
    for (var i = 1; i < 4; i++) box(c, 0, i * 0.45, 2.3, 0.03, 'rgba(60,30,10,0.5)');
    box(c, 0.4, 0.4, 1.5, 0.95, '#fbf2d8'); c.strokeStyle = '#b02a22'; c.lineWidth = 0.05; c.strokeRect(0.46, 0.46, 1.38, 0.83);
    c.fillStyle = '#b02a22'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = 'bold 0.4px Georgia, serif'; c.fillText('TEA', 1.15, 0.72);
    c.fillStyle = '#4a2a1a'; c.font = 'bold 0.19px Georgia, serif'; c.fillText('AGED 100 YEARS', 1.15, 1.08);
  });
  picture('yk_kite', 2.6, 2.9, function (c) {
    box(c, 0, 0, 2.6, 2.9, '#fff2d0'); dot(c, 1.3, 1.5, 1.02, '#d8302a');
    line(c, [[0.55, 1.0], [1.05, 1.18]], 0.17, INK); line(c, [[2.05, 1.0], [1.55, 1.18]], 0.17, INK);
    [0.82, 1.78].forEach(function (x) { dot(c, x, 1.42, 0.24, '#ffffff'); dot(c, x + 0.03, 1.45, 0.1, INK); });
    dot(c, 1.3, 1.72, 0.16, '#a81e1a');
    shape(c, [[0.7, 1.98], [1.9, 1.98], [1.62, 2.34], [0.98, 2.34]], INK); box(c, 0.84, 1.98, 0.92, 0.12, '#fffdf4');
    hundred(c, 1.3, 0.62, 0.5, '#fff2d0');
    c.strokeStyle = INDIGO; c.lineWidth = 0.12; c.strokeRect(0.08, 0.08, 2.44, 2.74);
  });
  picture('yk_fan', 3, 1.7, function (c) {
    dot(c, 1.5, 0.55, 0.42, '#fff2d0'); crane(c, 0.75, 0.75, 0.42, false, '#ffffff');
    for (var i = 0; i < 14; i++) { var a = Math.PI + (i + 0.5) * Math.PI / 14; line(c, [[1.5, 1.7], [1.5 + Math.cos(a) * 1.7, 1.7 + Math.sin(a) * 1.7]], 0.025, 'rgba(60,10,5,0.45)'); }
  });
  picture('yk_drawers', 2.3, 2.4, function (c) {
    c.strokeStyle = CEDAR_DK; c.lineWidth = 0.14; c.strokeRect(0.12, 0.12, 2.06, 2.16);
    for (var i = 0; i < 6; i++) box(c, 0.2, 0.3 + i * 0.34, 1.9, 0.04, 'rgba(40,20,8,0.22)');
    [[0.12, 0.12], [1.88, 0.12], [0.12, 1.98], [1.88, 1.98]].forEach(function (p) { box(c, p[0], p[1], 0.3, 0.3, '#2a2a32'); });
    box(c, 0.72, 1.0, 0.86, 0.24, '#2a2a32');
    c.strokeStyle = '#d8b05a'; c.lineWidth = 0.09; c.beginPath(); c.arc(1.15, 1.22, 0.3, 0.1, Math.PI - 0.1); c.stroke();
  });
  // the cut ends of firewood, stacked
  picture('yk_logs', 6, 4.6, function (c) {
    var r = seeded(53);
    box(c, 0, 0, 6, 4.6, '#4a2c1c');
    for (var j = 0; j < 5; j++) for (var i = 0; i < 7; i++) {
      var x = 0.44 + i * 0.9 - (j % 2) * 0.42, y = 0.46 + j * 0.92, q = 0.4 + r() * 0.07;
      dot(c, x, y, q + 0.05, '#6a4226'); dot(c, x, y, q - 0.03, r() > 0.5 ? '#dcae72' : '#cc9a5e');
      c.strokeStyle = 'rgba(120,72,32,0.55)'; c.lineWidth = 0.035;
      [0.28, 0.17, 0.07].forEach(function (k) { c.beginPath(); c.arc(x + (r() - 0.5) * 0.04, y, k, 0, TAU); c.stroke(); });
      line(c, [[x, y], [x + (r() - 0.5) * 0.6, y + (r() - 0.5) * 0.6]], 0.03, 'rgba(90,50,20,0.7)');
    }
  });
  // the lit box of a stone lantern: four stone posts, a pane each side with the moon cut in it
  picture('yk_stonelamp', 1.3, 1, function (c) {
    box(c, 0, 0, 0.26, 1, '#868c9a'); box(c, 1.04, 0, 0.26, 1, '#868c9a'); box(c, 0, 0, 1.3, 0.09, '#6a7080'); box(c, 0, 0.91, 1.3, 0.09, '#6a7080');
    c.strokeStyle = 'rgba(120,60,20,0.55)'; c.lineWidth = 0.035; c.beginPath(); c.arc(0.65, 0.5, 0.25, 0, TAU); c.stroke();
    line(c, [[0.65, 0.09], [0.65, 0.91]], 0.035, 'rgba(120,60,20,0.55)');
  });
  picture('yk_crest', 4, 4, function (c) {
    dot(c, 2, 2, 1.86, '#3a1a12'); dot(c, 2, 2, 1.62, GOLD); hundred(c, 2, 2, 2.1, '#3a1a12');
  });
  picture('yk_yu', 3, 4, function (c) {
    c.strokeStyle = '#fff6e0'; c.lineWidth = 0.34;
    c.beginPath(); c.moveTo(0.75, 1.05); c.bezierCurveTo(0.6, 2.0, 0.62, 2.5, 0.85, 2.72); c.bezierCurveTo(0.95, 1.7, 1.5, 1.15, 2.0, 1.4);
    c.bezierCurveTo(2.55, 1.7, 2.35, 2.7, 1.45, 2.55); c.stroke();
    c.beginPath(); c.moveTo(1.55, 0.72); c.bezierCurveTo(1.78, 1.7, 1.75, 2.7, 1.2, 3.3); c.stroke();
  });
  picture('yk_100', 3, 4, function (c) { hundred(c, 1.5, 2, 2.1, '#fff6e0'); });
  picture('yk_onsen', 4, 4, function (c) { onsen(c, 2, 2.2, 3.2, '#ffffff'); });
  picture('yk_ember', 3, 3, function (c) {
    var r = seeded(3); box(c, 0, 0, 3, 3, 'rgba(20,16,20,0.4)');
    for (var i = 0; i < 9; i++) { var x = r() * 3, y = r() * 3; line(c, [[x, y], [x + r() - 0.5, y + 0.5], [x + r() * 1.2 - 0.6, y + 1.1]], 0.13, '#ff7a1e'); line(c, [[x, y], [x + 0.1, y + 0.4]], 0.06, '#ffe08a'); }
  });
  picture('yk_koi', 3, 3, function (c) {
    dot(c, 0.8, 0.9, 0.6, '#f0602a'); dot(c, 1.2, 1.2, 0.4, '#f0602a'); dot(c, 2.3, 2.2, 0.55, '#f0602a'); dot(c, 2.4, 0.7, 0.28, INK); dot(c, 0.7, 2.5, 0.22, INK);
  });
  picture('yk_calico', 3, 3, function (c) {
    dot(c, 0.7, 0.7, 0.62, '#f09a3a'); dot(c, 1.1, 0.4, 0.4, '#f09a3a'); dot(c, 2.4, 1.9, 0.6, '#3a3038'); dot(c, 2.0, 2.4, 0.4, '#3a3038'); dot(c, 0.5, 2.5, 0.36, '#f09a3a');
  });
  picture('yk_iris', 4, 4, function (c) {
    box(c, 0, 0, 4, 4, '#ffb03a');
    for (var i = 0; i < 40; i++) { var a = i * TAU / 40; line(c, [[2 + Math.cos(a) * 0.9, 2 + Math.sin(a) * 0.9], [2 + Math.cos(a) * 1.95, 2 + Math.sin(a) * 1.95]], 0.07, i % 2 ? '#c8501a' : '#ffe08a'); }
    dot(c, 2, 2, 0.95, '#1a0e0a'); dot(c, 1.6, 1.5, 0.3, '#ffffff');
  });

  // ---- pictures on walls
  /* The bath house mural: one mountain over a bay, painted across four boards. */
  function mural(c) {
    var g = c.createLinearGradient(0, 0, 0, 10.5); g.addColorStop(0, '#2a7ac0'); g.addColorStop(0.55, '#9ad8f0'); g.addColorStop(1, '#e8f8f4');
    c.fillStyle = g; c.fillRect(0, 0, 28, 10.5);
    dot(c, 23.4, 2.4, 1.2, '#f0503a');
    [[4, 2.0, 2.2], [9, 1.2, 1.5], [20, 3.4, 1.8]].forEach(function (p) { c.fillStyle = 'rgba(255,255,255,0.85)'; [-0.9, 0, 0.9].forEach(function (d, i) { c.beginPath(); c.ellipse(p[0] + d * p[2] * 0.6, p[1] - (i === 1 ? 0.3 : 0), p[2] * 0.7, 0.42, 0, 0, TAU); c.fill(); }); });
    shape(c, [[2.5, 8], [10.8, 2.5], [12.2, 1.5], [14.8, 1.5], [16.2, 2.5], [25, 8]], '#3a68a8');
    shape(c, [[9.4, 3.45], [10.8, 2.5], [12.2, 1.5], [14.8, 1.5], [16.2, 2.5], [17.8, 3.5], [16.4, 3.3], [15.6, 4.3], [14.4, 3.2], [13.2, 4.6], [12.0, 3.2], [11.0, 4.0]], '#ffffff');
    shape(c, [[0, 8.2], [5, 7.2], [9, 7.9], [14, 7.4], [20, 8.0], [28, 7.0], [28, 9], [0, 9]], '#3f9a5e');
    c.fillStyle = '#2a8ac8'; c.fillRect(0, 8.5, 28, 2); waves(c, 0, 28, 10.6, 0.7, '#ffffff', '#2a8ac8');
    [[6.5, 8.75], [18.5, 9.0]].forEach(function (p) { shape(c, [[p[0], p[1]], [p[0], p[1] - 1.3], [p[0] + 0.9, p[1] - 0.2]], '#fff6e4'); shape(c, [[p[0] - 0.7, p[1]], [p[0] + 1.1, p[1]], [p[0] + 0.8, p[1] + 0.3], [p[0] - 0.4, p[1] + 0.3]], '#7a3a22'); });
    pineBranch(c, 0, 4.6, 2.2, false); pineBranch(c, 28, 5.2, 2.4, true);
    crane(c, 6.8, 4.4, 1.0, false, '#ffffff'); crane(c, 20.6, 5.2, 0.8, true, '#ffffff');
  }
  [0, 1, 2, 3].forEach(function (k) { picture('yk_mural' + k, 7, 10.5, function (c) { c.translate(-7 * k, 0); mural(c); }); });
  /* The folding screen: gold leaf, a pine, a crane and the moon over waves. */
  function byobu(c) {
    box(c, 0, 0, 3.5, 4.4, '#f2c64a');
    for (var i = 0; i < 4; i++) for (var j = 0; j < 5; j++) { c.strokeStyle = 'rgba(160,100,20,0.35)'; c.lineWidth = 0.03; c.strokeRect(i * 0.9, j * 0.9, 0.9, 0.9); }
    dot(c, 2.7, 0.9, 0.42, '#fff6e0'); pineBranch(c, 0, 1.2, 0.8, false); pineBranch(c, 0, 2.2, 0.6, false); crane(c, 1.7, 1.9, 0.62, false, '#ffffff');
    box(c, 0, 3.7, 3.5, 0.7, '#2a6ab0'); waves(c, 0, 3.5, 3.8, 0.3, '#ffffff', '#2a6ab0'); waves(c, 0.2, 3.5, 4.15, 0.34, '#dff0fa', '#2a6ab0');
  }
  ['l', 'm', 'r'].forEach(function (n, k) { picture('yk_byobu_' + n, 1.16, 4.4, function (c) { c.translate(-1.17 * k, 0); byobu(c); }); });
  // sliding doors
  function door(name, fn) { picture(name, 4.4, 9, function (c) { fn(c); c.strokeStyle = '#2a1a16'; c.lineWidth = 0.26; c.strokeRect(0.13, 0.13, 4.14, 8.74); dot(c, 3.7, 5.0, 0.26, '#2a1a16'); dot(c, 3.7, 5.0, 0.16, GOLD); }); }
  door('yk_fusuma_pine', function (c) { box(c, 0, 0, 4.4, 9, '#f0cc62'); [[0, 2.2, 2.3, 0], [4.4, 4.4, 2.0, 1], [0, 6.6, 1.8, 0]].forEach(function (p) { pineBranch(c, p[0], p[1], p[2], p[3]); }); c.fillStyle = 'rgba(255,250,230,0.8)'; [[1, 0.9], [3, 3.2], [1.4, 8]].forEach(function (p) { c.beginPath(); c.ellipse(p[0], p[1], 1.5, 0.3, 0, 0, TAU); c.fill(); }); });
  door('yk_fusuma_crane', function (c) { box(c, 0, 0, 4.4, 9, '#e4eef0'); dot(c, 3.0, 1.9, 1.0, '#f0705a'); crane(c, 1.6, 2.9, 1.3, false, '#ffffff'); crane(c, 2.9, 5.1, 1.0, true, '#ffffff'); box(c, 0, 7.6, 4.4, 1.4, '#3a7ab8'); waves(c, 0, 4.4, 7.7, 0.5, '#ffffff', '#3a7ab8'); waves(c, 0.4, 4.4, 8.4, 0.5, '#dcecf6', '#3a7ab8'); });
  door('yk_fusuma_maple', function (c) { box(c, 0, 0, 4.4, 9, '#f8ecd0'); line(c, [[0, 1.2], [1.6, 2.0], [3.6, 1.6]], 0.2, '#5e4030'); line(c, [[1.6, 2.0], [2.4, 3.4]], 0.14, '#5e4030'); var r = seeded(12); for (var i = 0; i < 34; i++) leafShape(c, r() * 4.4, i < 20 ? 0.7 + r() * 3 : 3.5 + r() * 5, 0.26 + r() * 0.16, r() * TAU, ['#e2452a', '#f08a2a', '#d8302a', '#f2b63a'][i % 4]); });
  door('yk_fusuma_moon', function (c) { box(c, 0, 0, 4.4, 9, '#2a3a78'); dot(c, 2.4, 2.4, 1.25, '#fff2c8'); c.fillStyle = 'rgba(160,190,230,0.45)'; [[1.2, 3.2], [3.2, 2.0]].forEach(function (p) { c.beginPath(); c.ellipse(p[0], p[1], 1.6, 0.24, 0, 0, TAU); c.fill(); }); for (var i = 0; i < 16; i++) { var x = 0.3 + i * 0.27; line(c, [[x, 9], [x + 0.3, 6.6 - (i % 4) * 0.4]], 0.05, '#c8d08a'); c.fillStyle = '#e8dcae'; c.beginPath(); c.ellipse(x + 0.34, 6.4 - (i % 4) * 0.4, 0.09, 0.42, 0.2, 0, TAU); c.fill(); } });
  // the pine at the back of the banquet hall's stage, across three boards
  function stagePine(c) {
    box(c, 0, 0, 21, 9, '#f0cc62');
    line(c, [[8, 9], [9.4, 6.6], [8.6, 4.6], [10.8, 2.8]], 0.95, '#6a4632'); line(c, [[9.2, 6.4], [13.4, 5.0], [16.6, 5.4]], 0.6, '#6a4632'); line(c, [[8.8, 5.0], [5.4, 4.0], [2.8, 4.6]], 0.5, '#6a4632');
    [[10.6, 2.2, 3.0], [16.2, 4.7, 2.7], [13.0, 4.2, 2.0], [3.0, 4.0, 2.4], [6.0, 3.4, 1.8], [9.0, 3.6, 1.6]].forEach(function (p, i) {
      c.fillStyle = i % 2 ? '#2f7a4a' : '#256a42'; c.beginPath(); c.ellipse(p[0], p[1], p[2], 0.8, 0, 0, TAU); c.fill();
      c.fillStyle = 'rgba(170,220,140,0.45)'; c.beginPath(); c.ellipse(p[0], p[1] - 0.25, p[2] * 0.75, 0.34, 0, 0, TAU); c.fill();
    });
  }
  [0, 1, 2].forEach(function (k) { picture('yk_stage' + k, 7, 9, function (c) { c.translate(-7 * k, 0); stagePine(c); }); });
  // hanging scrolls
  function scroll(name, fn) { picture(name, 2.4, 6, function (c) { box(c, 0, 0, 2.4, 6, '#4a6a5a'); box(c, 0.25, 1.0, 1.9, 4.0, '#f8f0da'); fn(c); box(c, 0, 0, 2.4, 0.2, INK); box(c, 0, 5.8, 2.4, 0.2, INK); }); }
  scroll('yk_scroll_ring', function (c) { c.strokeStyle = INK; c.lineWidth = 0.26; c.beginPath(); c.arc(1.2, 2.6, 0.66, 0.5, 6.2); c.stroke(); line(c, [[0.8, 4.2], [1.6, 4.2]], 0.1, INK); box(c, 1.6, 4.5, 0.26, 0.26, '#c8302a'); });
  scroll('yk_scroll_hill', function (c) { dot(c, 1.6, 1.8, 0.34, '#f0705a'); shape(c, [[0.3, 3.9], [1.1, 2.4], [1.5, 3.1], [1.8, 2.8], [2.1, 3.9]], '#4a5a6a'); shape(c, [[0.85, 2.85], [1.1, 2.4], [1.3, 2.75]], '#ffffff'); for (var i = 0; i < 4; i++) line(c, [[0.4 + i * 0.2, 4.4 + i * 0.1], [1.2 + i * 0.2, 4.4 + i * 0.1]], 0.04, '#6a8a9a'); });
  scroll('yk_scroll_carp', function (c) { c.save(); c.translate(1.2, 3.0); c.rotate(-0.5); c.fillStyle = '#e2502a'; c.beginPath(); c.ellipse(0, 0, 0.32, 0.95, 0, 0, TAU); c.fill(); shape(c, [[0, 0.8], [-0.4, 1.5], [0.4, 1.5]], '#e2502a'); dot(c, 0.1, -0.4, 0.16, '#ffffff'); dot(c, -0.1, 0.3, 0.2, '#ffffff'); c.restore(); waves(c, 0.4, 2.0, 4.7, 0.24, '#4a7ab0', '#f8f0da'); });
  // the wall of keys, the wishes at the shrine, the kitchen's menu, the guest book
  picture('yk_keys', 4, 4, function (c) {
    box(c, 0, 0, 4, 4, '#6a3a22');
    for (var i = 0; i < 5; i++) {
      for (var j = 0; j < 4; j++) {
        var x = 0.4 + i * 0.8, y = 0.3 + j;
        dot(c, x, y, 0.07, '#2a1810');
        if ((i * 3 + j * 5) % 7 === 0) continue;                   // (that room is let)
        line(c, [[x, y], [x, y + 0.32]], 0.06, '#e8c050'); dot(c, x, y + 0.14, 0.1, '#e8c050'); box(c, x, y + 0.26, 0.12, 0.06, '#e8c050');
        box(c, x - 0.13, y + 0.42, 0.26, 0.36, (i + j) % 3 ? '#fbf2d8' : '#e2452a');
      }
    }
  });
  picture('yk_wishes', 6, 4, function (c) {
    box(c, 0, 0, 6, 4, '#8a5a34'); var r = seeded(21);
    for (var i = 0; i < 15; i++) {
      var x = 0.65 + (i % 5) * 1.17, y = 0.75 + Math.floor(i / 5) * 1.2 + r() * 0.1;
      shape(c, [[x - 0.48, y - 0.2], [x, y - 0.46], [x + 0.48, y - 0.2], [x + 0.48, y + 0.36], [x - 0.48, y + 0.36]], ['#f0d8a4', '#e8c88c', '#f6e2b8'][i % 3]);
      for (var k = 0; k < 3; k++) line(c, [[x - 0.32, y - 0.08 + k * 0.15], [x + 0.1 + r() * 0.22, y - 0.08 + k * 0.15]], 0.045, '#5a3420');
      if (i % 4 === 1) { c.strokeStyle = '#c8302a'; c.lineWidth = 0.05; c.beginPath(); c.arc(x + 0.28, y + 0.18, 0.1, 0, TAU); c.stroke(); }
    }
  });
  picture('yk_menu', 6, 4, function (c) {
    var items = ['NOODLES', 'DUMPLINGS', 'RICE', 'EEL', 'MORE RICE', 'TEA'];
    for (var i = 0; i < 6; i++) {
      box(c, 0.12 + i * 0.98, 0.15, 0.82, 3.7, i % 2 ? '#fff6dc' : '#f8e4b4'); c.save(); c.translate(0.53 + i * 0.98, 2.0); c.rotate(Math.PI / 2);
      c.fillStyle = i === 4 ? '#c8302a' : INK; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = 'bold 0.5px Georgia, serif'; c.fillText(items[i], 0, 0, 3.3); c.restore();
    }
  });
  picture('yk_guestbook', 3, 2, function (c) {
    box(c, 0, 0, 3, 2, '#fbf6e4'); box(c, 1.48, 0, 0.04, 2, 'rgba(60,40,20,0.5)');
    c.fillStyle = '#3a2a5a'; c.textBaseline = 'middle'; c.textAlign = 'left'; c.font = 'italic 0.19px Georgia, serif';
    ['Lovely stay. The teapot stared.', 'Nice bath. A. Kettle', 'Is room 100 always there?', 'I have a new umbrella now.'].forEach(function (s, i) { c.fillText(s, 0.1, 0.3 + i * 0.42, 1.3); });
    shape(c, [[1.62, 1.25], [2.05, 0.35], [2.2, 0.55], [2.34, 0.4], [2.86, 1.25]], '#2a4a7a'); shape(c, [[1.9, 0.68], [2.05, 0.35], [2.2, 0.55], [2.34, 0.4], [2.5, 0.68], [2.3, 0.6], [2.2, 0.76], [2.05, 0.62]], '#ffffff');
    c.fillStyle = '#c8302a'; c.font = 'bold 0.2px Georgia, serif'; c.textAlign = 'center'; c.fillText('- the mountain', 2.24, 1.6, 1.3);
  });
  picture('yk_phone', 1, 2, function (c) {
    box(c, 0, 0, 1, 2, '#101828'); box(c, 0.06, 0.1, 0.88, 1.8, '#2a5a9a');
    dot(c, 0.32, 0.72, 0.09, '#ffffff'); dot(c, 0.68, 0.72, 0.09, '#ffffff'); c.strokeStyle = '#ffffff'; c.lineWidth = 0.06; c.beginPath(); c.arc(0.5, 1.22, 0.17, Math.PI + 0.3, TAU - 0.3); c.stroke();
    c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.font = 'bold 0.19px Verdana, sans-serif'; c.fillText('AGE 3', 0.5, 1.66, 0.8); c.fillText('100%', 0.5, 0.34, 0.8);
  });

  // ================================================================= rigs
  var Rigs = global.Rigs;
  var RG = Rigs || {};                        // (a page without the game has none, and draws none of this)
  var frame = RG.frame, child = RG.child, point = RG.point, hash = RG.hash, approach = RG.approach;
  var approachAngle = RG.approachAngle, wander = RG.wander;
  var PP = global.PPRigs || {};
  var FLAT = Math.PI / 2;                   // a cylinder turned to show its end to +z
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function wrap(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }
  function MQ() { return global.Mannequin; }
  function person(pen, f, o) { return PP.person ? PP.person(pen, f, o) : null; }
  function people(ctx) { return ctx && ctx.players ? ctx.players() || [] : []; }
  function eyeOf(ctx) { var v = ctx && ctx.viewer ? ctx.viewer() : null; return v && v.eye ? v.eye : null; }
  function nearest(ctx, p, far, dy) {
    var best = null, bd = far || 1e9;
    people(ctx).forEach(function (who) {
      var q = who.pos;
      if (!q || Math.abs(q[1] - p[1]) > (dy || 10)) return;
      var d = Math.hypot(q[0] - p[0], q[2] - p[2]);
      if (d < bd) { bd = d; best = { p: q, d: d }; }
    });
    return best;
  }
  function heard(ctx, p, far) { var e = eyeOf(ctx); return !!e && Math.hypot(e[0] - p[0], e[1] - p[1], e[2] - p[2]) < far; }
  function sound(ctx, name, p, vol, far) { if (ctx && ctx.sound && heard(ctx, p, far || 70)) ctx.sound(name, p, vol || 1); }
  /* Where the Hour of the Old Things has got to: 'idle', 'warn' or 'on'. */
  function hour(ctx) { var s = ctx && ctx.twist ? ctx.twist() : null; return s && s.phase || 'idle'; }
  function facing(a, b) { return Math.atan2(b[0] - a[0], b[2] - a[2]); }

  /* An eye, looking out along ``f``'s +z: ``r`` big, ``open`` 0 shut to 1
     wide, the pupil turned (lx, ly) of the way to its corners. */
  function eye(pen, f, r, open, lx, ly, o) {
    o = o || {};
    var h = Math.max(0.04, open);
    pen.part(f, 'cyl', [0, 0, 0], [r * 2.12, 0.1 * r, r * 2.12], o.lid || '#8a4a34', { rx: FLAT });
    pen.part(f, 'cyl', [0, 0, 0.06 * r], [r * 2, 0.1 * r, r * 2 * h], open > 0.08 ? '#fffaf0' : INK, { rx: FLAT, m: open > 0.08 ? 'neon' : undefined });
    if (open < 0.12) return;
    var ir = r * 0.58, ih = Math.min(ir, r * h * 0.96);
    pen.part(f, 'cyl', [lx * r * 0.36, clamp(ly * r * 0.36, -r * h + ih, r * h - ih), 0.12 * r], [ir * 2, 0.08 * r, ih * 2], o.iris || '#ffb03a',
             { rx: FLAT, dec: pen.near && !o.plain ? 'yk_iris' : undefined, dw: 1, m: 'neon' });
    if (o.plain || !pen.near) pen.part(f, 'cyl', [lx * r * 0.4, clamp(ly * r * 0.4, -r * h + ih * 0.5, r * h - ih * 0.5), 0.17 * r], [ir * 0.95, 0.08 * r, Math.min(ir * 0.95, ih * 1.4)], INK, { rx: FLAT });
  }
  /* Which way a thing at ``f`` has to look to see ``q``: (-1..1, -1..1). */
  function glance(f, q) {
    if (!q) return [0, 0];
    var l = Rigs.local(f, [q[0] - f.p[0], q[1] - f.p[1], q[2] - f.p[2]]), d = Math.hypot(l[0], l[1], l[2]) || 1;
    return [clamp(l[0] / d * 1.5, -1, 1), clamp(l[1] / d * 1.5, -1, 1)];
  }
  /* A blink now and then, the same on every screen. */
  function blink(t, seed) { var k = (t * 0.27 + hash(seed) * 7) % 1; return k > 0.965 ? Math.abs(k - 0.9825) / 0.0175 : 1; }
  function along(pts, u) {
    var n = pts.length - 1, k = clamp(u, 0, 1) * n, i = Math.min(n - 1, Math.floor(k)), f = k - i;
    return [lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f), lerp(pts[i][2], pts[i + 1][2], f)];
  }
  function puff(pen, p, k, s, c, a) { if (PP.puff) PP.puff(pen, p, k, s, c, a); }

  if (Rigs) {
    // ------------------------------------------------ the inn's face
    Rigs.register('yokai_inn', function (spec, ctx) {
      var k = 0, look = [0, 0], eyes = spec.eyes_path || [], R = spec.r || 4.6;
      return {
        radius: 260,
        update: function (dt) { k = approach(k, hour(ctx) === 'on' ? 1 : 0, hour(ctx) === 'on' ? 1.6 : 2.4, dt); },
        draw: function (pen, t) {
          if (k < 0.02) return;
          var e = pen.eye || [0, 10, 100];
          eyes.forEach(function (p, i) {
            var f = frame([p[0], p[1], p[2]], 0, 1), g = glance(f, e);
            look[i] = g;
            eye(pen, f, R, k * blink(t, 3), g[0], g[1], { lid: CEDAR });
            // a brow of roof tile over each
            var up = k * (1.0 + 0.5 * Math.sin(t * 0.9 + i)), tilt = (i ? -1 : 1) * (0.1 + 0.12 * Math.sin(t * 0.7));
            pen.part(child(f, [0, R + 1.5 + up, 0.7], 0, 0, tilt), 'box', [0, 0, 0], [R * 2.3, 1.3, 1.3], '#2f4384');
            pen.part(child(f, [0, R + 1.5 + up, 0.7], 0, 0, tilt), 'box', [0, 0.75, 0.1], [R * 2.1, 0.3, 1.3], '#5068b4');
          });
          // the tongue: out over the threshold, down the step, along the path, and curled up at its end
          var d = spec.door_p, n = 11, L = 25 * k, w = 6.4;
          for (var i = 0; i < n; i++) {
            var z0 = L * i / n, z = z0 + L / n / 2, y = d[1] + (z < 11.0 ? 0.1 : -0.42), curl = i >= n - 2 ? (i - n + 3) * 0.55 * k : 0;
            var wave = 0.05 * Math.sin(t * 5 - i * 0.8);
            pen.part(child(frame([d[0], y + wave + curl * 0.8, d[2] + z], 0, 1), [0, 0, 0], -curl * 0.8, 0, 0), 'box', [0, 0, 0], [w * (i === n - 1 ? 0.72 : 1), 0.24, L / n + 0.12], i % 2 ? '#e8526e' : '#f0607a');
            if (i < n - 1) pen.part(frame([d[0], y + wave + 0.13, d[2] + z], 0, 1), 'box', [0, 0, 0], [0.4, 0.06, L / n], '#b83450');
          }
        }
      };
    });

    // ------------------------------------------------ the moon and its rabbits
    Rigs.register('yokai_moon', function (spec) {
      var s = spec.s || 104, yaw = facing(spec.p, [0, 0, 0]);
      return {
        radius: 5000,
        draw: function (pen, t) {
          var f = frame(spec.p, yaw, 1), tilt = child(f, [0, 0, 0], spec.pitch || 0.36, 0, 0);
          pen.part(tilt, 'cyl', [0, 0, 0], [s, 2, s], '#fff4d0', { rx: FLAT, m: 'neon' });
          pen.part(tilt, 'cyl', [0, 0, -3], [s * 1.32, 1, s * 1.32], '#bfe0ff', { rx: FLAT, m: 'neon', a: 0.16 });
          pen.part(tilt, 'cyl', [0, 0, -5], [s * 1.8, 1, s * 1.8], '#9cc8f0', { rx: FLAT, m: 'neon', a: 0.08 });
          var c = '#dcc48c', q = child(tilt, [0, -s * 0.12, 1.4], 0, 0, 0, s / 104);
          function b(x, y, w, h, rz) { pen.part(q, 'box', [x, y, 0], [w, h, 1], c, { m: 'neon', rz: rz || 0 }); }
          // the mortar, waisted, and the dough in it
          b(0, -14, 20, 10); b(0, -7, 14, 6); b(0, -1, 20, 7);
          var beat = (t * 0.7) % 1, up = beat < 0.72 ? smooth(beat / 0.72) : 1 - smooth((beat - 0.72) / 0.12);
          pen.part(q, 'cyl', [0, 3.6 + up * 1.4, 0.4], [14, 1, 5 + up * 2], '#fffdf0', { rx: FLAT, m: 'neon' });
          // the one with the mallet
          b(-27, -9, 14, 18); b(-25, 6, 11, 10); b(-28, 17, 3.4, 13, 0.16 + Math.sin(t * 1.7) * 0.06); b(-22.4, 17, 3.4, 13, -0.1); b(-35, -14, 6, 6);
          var arm = child(q, [-22, 0, 0.2], 0, 0, -0.25 + up * 1.2);
          pen.part(arm, 'box', [12, 0, 0], [24, 2.6, 1], c, { m: 'neon' }); pen.part(arm, 'box', [23, 0, 0], [8, 13, 1.2], c, { m: 'neon' });
          // the one who turns the dough (and has never yet been hit)
          var duck = up > 0.5 ? 1 : 0, dd = smooth(clamp((up - 0.35) * 4, 0, 1));
          b(27 - dd * 3, -10, 13, 16); b(24 - dd * 4, 3 - dd, 11, 9.4); b(26, 13 - dd, 3.2, 12, 0.1); b(21.4 - dd * 3, 13 - dd, 3.2, 12, -0.18 - dd * 0.2); b(14 - duck * 0.001 - dd * 4, -1 + dd * 2, 12, 3, -0.1);
        }
      };
    });

    // ------------------------------------------------ the great drum
    Rigs.register('yokai_drum', function (spec, ctx) {
      var k = 0, hit = 0, beats = -1, last = 0, R = spec.r || 8;
      function strike(p, vol) { hit = 1; sound(ctx, 'pp_yk_drum', p, vol, 130); }
      return {
        radius: 60,
        event: function (kind, msg) { if (kind === 'pp_tw' && msg && msg.phase === 'warn') beats = 0; },
        update: function (dt, t) {
          k = approach(k, hour(ctx) === 'on' ? 1 : 0, 1.8, dt);
          hit = Math.max(0, hit - dt * 1.6);
          var n = hour(ctx) === 'warn' ? Math.floor(t) : Math.floor(t / 24) * 24;
          if (n !== last) { if (last) strike(spec.p, hour(ctx) === 'warn' ? 0.9 : 0.35); last = n; }
        },
        draw: function (pen, t) {
          var c = spec.p, warn = hour(ctx) === 'warn', shake = hit * Math.sin(t * 60) * 0.1;
          // the log that strikes it, slung from the roof
          var ph = warn ? (t % 1) : ((t % 24) / 24 > 0.955 ? ((t % 24) / 24 - 0.955) / 0.045 : -1);
          var back = ph < 0 ? 0.6 + 0.2 * Math.sin(t * 0.8) : 4.6 * (ph < 0.12 ? ph / 0.12 : 1 - Math.pow((ph - 0.12) / 0.88, 3));
          var z = c[2] - 6.6 - back;
          pen.part(frame([c[0], c[1], z - 6.2], 0, 1), 'cyl', [0, 0, 0], [2.4, 12, 2.4], '#a8744a', { rx: FLAT });
          pen.part(frame([c[0], c[1], z - 0.4], 0, 1), 'cyl', [0, 0, 0], [2.6, 0.8, 2.6], GOLD, { rx: FLAT, m: 'metal' });
          [-3, -9.6].forEach(function (dz) {
            [-1.3, 1.3].forEach(function (dx) { pen.rod([c[0] + dx, c[1] + 0.8, z + dz], [c[0] + dx * 1.6, c[1] + 9.4, c[2] - 9.4 + dz * 0.9 + 3], 0.22, '#d8c088'); });
          });
          // rings of sound going out from its skin
          if (hit > 0.02) {
            for (var i = 0; i < 3; i++) {
              var q = (1 - hit) * 1.4 - i * 0.16;
              if (q > 0 && q < 1.2) pen.part(frame([c[0], c[1], c[2] + 7 + q * 26], 0, 1), 'torus', [0, 0, 0], [R * (1.6 + q * 3), 1.2, R * (1.6 + q * 3)], '#ffd890', { rx: FLAT, m: 'neon', a: 0.4 * (1.2 - q) });
            }
          }
          // the eye in its skin: a line of lashes while it sleeps
          var f = frame([c[0] + shake, c[1], c[2] + 6.45], 0, 1), g = glance(f, pen.eye);
          if (k > 0.04) eye(pen, f, R * 0.6, k * blink(t, 9), g[0], g[1], { lid: '#e0b088' });
          else {
            for (i = -3; i <= 3; i++) {
              pen.part(f, 'box', [i * 1.35, -1.2 + i * i * 0.13, 0.05], [1.5, 0.34, 0.12], INK, { rz: i * 0.17 });
              if (i % 2 === 0) pen.part(f, 'box', [i * 1.45, -1.9 + i * i * 0.13, 0.05], [0.22, 1.0, 0.12], INK, { rz: i * 0.12 });
            }
          }
        }
      };
    });

    // ------------------------------------------------ water
    Rigs.register('yokai_wheel', function (spec, ctx) {
      var R = spec.r || 10, last = 0;
      return {
        radius: 60,
        draw: function (pen, t) {
          var c = spec.p, a0 = -t * 0.42, n = 16, i, a;
          var f = frame(c, 0, 1);
          for (i = 0; i < n; i++) {
            a = a0 + i * TAU / n;
            var g = child(f, [0, Math.cos(a) * (R - 1.1), Math.sin(a) * (R - 1.1)], a, 0, 0);
            pen.part(g, 'box', [0, 0, 0], [4.4, 2.0, 0.34], i % 2 ? '#8a5a38' : '#a06a42');
            pen.part(g, 'box', [0, 0.9, 1.7], [4.4, 0.3, 3.2], '#7c4a2c');
            [-2.35, 2.35].forEach(function (x) {
              pen.part(g, 'box', [x, 0.4, 1.9], [0.4, 1.3, R * TAU / n * 0.98], CEDAR_DK);
              if (i % 2 === 0) pen.part(child(f, [x, 0, 0], a, 0, 0), 'box', [0, R * 0.46, 0], [0.34, R * 0.9, 0.7], '#8a5a38');
            });
          }
          pen.part(f, 'cyl', [0, 0, 0], [2.6, 5.4, 2.6], CEDAR_DK, { rz: FLAT });
          pen.part(f, 'cyl', [0, 0, 0], [1.2, 9.4, 1.2], '#6a7080', { rz: FLAT, m: 'metal' });
          // off the end of the flume, over the wheel, into the pit
          for (i = 0; i < 12; i++) {
            var k = (t * 1.5 + i / 12) % 1, z = -6.6 + k * 2.2, y = R + 2.6 - k * 3.2;
            pen.part(f, 'box', [(i % 4 - 1.5) * 0.7, y, z], [0.66, 0.9, 0.5], '#dff8ff', { a: 0.75, rx: 0.5 });
          }
          for (i = 0; i < 14; i++) {
            k = (t * 1.1 + i / 14) % 1;
            pen.part(f, 'box', [(hash(i) - 0.5) * 4.6, -R + 1.2 + Math.sin(k * Math.PI) * 2.6, 3 + (hash(i * 3) - 0.3) * 6 + k * 2], [0.4, 0.4, 0.4], '#e8fbff', { a: 0.8 * (1 - k) });
            if (i % 3 === 0) puff(pen, [c[0] + (hash(i) - 0.5) * 5, c[1] - R + 1 + k * 3, c[2] + 4 + k * 2], k, 3, '#dff4f8', 0.28);
          }
          // the hammers it drives, up and down in turn
          (spec.hammers_path || []).forEach(function (h, j) {
            var q = (t * 0.42 + j * 0.5) % 1, lift = q < 0.7 ? smooth(q / 0.7) : 1 - smooth((q - 0.7) / 0.08);
            var g2 = child(frame(h, 0, 1), [-6.0, 1.6, 0], 0, 0, lift * 0.42);
            pen.part(g2, 'box', [3.0, 0, 0], [7.4, 0.7, 0.7], '#a8744a'); pen.part(g2, 'box', [6.0, -0.9, 0], [1.1, 2.6, 1.1], HINOKI); pen.part(g2, 'box', [6.0, -2.1, 0], [1.3, 0.3, 1.3], '#6a7080');
            pen.part(frame(h, 0, 1), 'box', [-3.4, 0.8, 0], [0.7, 2.6, 2.0], CEDAR_DK);
          });
          var beat = Math.floor(t * 0.84);
          if (beat !== last) { last = beat; sound(ctx, 'pp_yk_tok', c, 0.4, 44); }
        }
      };
    });

    Rigs.register('yokai_river', function (spec) {
      var x0 = spec.p[0], x1 = spec.x1, z = spec.p[2], y = spec.p[1], span = x1 - x0, w = spec.w || 14, n = spec.n || 34;
      return {
        radius: 170,
        at: [(x0 + x1) / 2, y, z],
        draw: function (pen, t) {
          var i, x, zz, k;
          for (i = 0; i < 54; i++) {                            // the current
            k = (hash(i) + t * (0.026 + hash(i * 3.3) * 0.014)) % 1; x = x0 + k * span; zz = z + (hash(i * 7.1) - 0.5) * w;
            if (pen.away([x, y, zz]) > 150) continue;
            pen.part(frame([x, y + 0.03, zz + Math.sin(x * 0.2 + i) * 0.5], 0, 1), 'box', [0, 0, 0], [3 + hash(i * 5) * 4, 0.04, 0.22], '#d8f4fa', { a: 0.55 * Math.min(1, k * 8, (1 - k) * 8) });
          }
          for (i = 0; i < n; i++) {                             // the lanterns, one for everything that has ever been thrown away
            k = (hash(i * 1.7) + t * 0.0125) % 1; x = x0 + 4 + k * span;
            zz = z + Math.sin(k * 21 + i * 2) * w * 0.3 + (hash(i * 9.1) - 0.5) * 4;
            if (pen.away([x, y, zz]) > 190) continue;
            var f = child(frame([x, y + 0.1 + Math.sin(t * 1.3 + i) * 0.06, zz], t * 0.12 + i, 1), [0, 0, 0], Math.sin(t * 1.1 + i) * 0.05, 0, Math.cos(t * 0.9 + i) * 0.05);
            pen.part(f, 'box', [0, 0.05, 0], [1.9, 0.18, 1.9], CEDAR_DK);
            pen.part(f, 'box', [0, 0.85, 0], [1.3, 1.4, 1.3], ['#ffb04a', '#ff8a4a', '#ffd27a', '#ff9a8a'][i % 4], { m: 'neon', dec: pen.away(f.p) < 60 ? 'yk_shoji' : undefined, dw: 1 });
            pen.part(f, 'cyl', [0, 0.0, 0], [4.6, 0.03, 4.6], '#ffb45a', { m: 'neon', a: 0.2 });
          }
        }
      };
    });

    Rigs.register('yokai_falls', function (spec) {
      var h = spec.h || 55, w = spec.w || 11;
      return {
        radius: 90,
        draw: function (pen, t) {
          var p = spec.p, i, k;
          for (i = 0; i < 46; i++) {
            k = (t * (0.5 + hash(i) * 0.2) + hash(i * 3.7)) % 1;
            pen.part(frame([p[0] + 0.5 + hash(i * 5.1) * 0.5, p[1] - k * k * h, p[2] + (hash(i * 2.3) - 0.5) * w], 0, 1), 'box', [0, 0, 0], [0.16, 3 + k * 7, 0.3 + hash(i) * 0.5], '#f4feff', { a: 0.7 });
          }
          for (i = 0; i < 20; i++) {
            k = (t * 0.22 + i / 20) % 1;
            puff(pen, [p[0] + 1 + k * 13, p[1] - h + 1 + k * 6, p[2] + (hash(i * 3) - 0.5) * (w + k * 8)], k, 8, '#dff4f8', 0.3);
          }
        }
      };
    });

    Rigs.register('yokai_steam', function (spec) {
      var vents = spec.vents_path || [spec.p], n = spec.n || 5, size = spec.size || 4, rise = spec.rise || 1.6, c = spec.colour || '#dff6f4', a = spec.a || 0.3;
      return {
        radius: spec.reach || 60,
        draw: function (pen, t) {
          vents.forEach(function (v, j) {
            if (pen.away(v) > 120) return;
            for (var i = 0; i < n; i++) {
              var life = 5 + (j % 3), k = ((t + j * 1.7) / life + i / n) % 1;
              puff(pen, [v[0] + Math.sin(t * 0.4 + i * 2 + j) * 0.9 + k * (spec.drift || 1), v[1] + k * life * rise, v[2] + Math.cos(t * 0.3 + i + j) * 0.8], k, size, c, a);
            }
          });
        }
      };
    });

    Rigs.register('yokai_hells', function (spec, ctx) {
      var pools = spec.pools_xz || [], g = spec.geyser_p, blew = 0;
      return {
        radius: 50,
        draw: function (pen, t) {
          pools.forEach(function (q, j) {
            for (var i = 0; i < 9; i++) {
              var T0 = 1.4 + hash(i + j * 9) * 1.4, k = ((t + hash(i * 3 + j) * 9) / T0) % 1, cyc = Math.floor((t + hash(i * 3 + j) * 9) / T0);
              var x = q[0] + (hash(cyc * 1.3 + i) - 0.5) * q[2], z = q[1] + (hash(cyc * 2.9 + i) - 0.5) * q[3], s = 0.4 + k * (1.0 + hash(i) * 0.9);
              if (k < 0.86) pen.part(frame([x, q[4] + s * 0.12, z], 0, 1), 'hemi', [0, s * 0.2, 0], [s, s * 0.5, s], q[5], { m: 'neon', a: 0.85 });
              else pen.part(frame([x, q[4] + 0.05, z], 0, 1), 'cyl', [0, 0, 0], [s * 1.8 * k, 0.04, s * 1.8 * k], '#ffffff', { a: 0.4 });
            }
          });
          if (!g) return;
          var cyc2 = t % 38, up = cyc2 < 5 ? Math.sin(Math.min(1, cyc2 / 1.2) * FLAT) * (1 - smooth((cyc2 - 3) / 2)) : 0, n = Math.floor(t / 38);
          if (cyc2 < 1 && n !== blew) { if (blew) sound(ctx, 'pp_yk_geyser', g, 0.8, 90); blew = n; }
          if (up > 0.02) {
            var h = 19 * up;
            pen.part(frame(g, 0, 1), 'cyl', [0, h / 2, 0], [1.3, h, 1.3], '#eafcff', { a: 0.75 }); pen.part(frame(g, 0, 1), 'cyl', [0, h * 0.42, 0], [2.2, h * 0.84, 2.2], '#cfeef4', { a: 0.4 });
            for (var i = 0; i < 26; i++) {
              var k = (t * 0.8 + i / 26) % 1, a = i * 2.4, r = k * (2.4 + 2.4 * hash(i));
              pen.part(frame([g[0] + Math.cos(a) * r, g[1] + h * (1 - k * k * 0.9), g[2] + Math.sin(a) * r], 0, 1), 'box', [0, 0, 0], [0.4, 0.5, 0.4], '#f4feff', { a: 0.8 });
              if (i % 3 === 0) puff(pen, [g[0] + Math.cos(a) * r * 1.4, g[1] + h * (1 - k * 0.4), g[2] + Math.sin(a) * r * 1.4], k, 5, '#eef8fa', 0.4);
            }
          }
        }
      };
    });

    Rigs.register('yokai_deerscarer', function (spec, ctx) {
      var knocked = 0;
      return {
        radius: 14,
        draw: function (pen, t) {
          var p = spec.p, cyc = t % 9, n = Math.floor(t / 9), a;
          // it fills for seven seconds, tips, empties, and swings back on to its stone
          if (cyc < 7) a = 0.32; else if (cyc < 7.5) a = lerp(0.32, -0.5, smooth((cyc - 7) / 0.5)); else if (cyc < 8.3) a = -0.5; else a = lerp(-0.5, 0.32, Math.min(1, (cyc - 8.3) / 0.35));
          var f = child(frame(p, 0, 1), [0, 0, 0], 0, 0, a);
          pen.part(f, 'cyl', [0.2, 0, 0], [0.62, 5.2, 0.62], '#86bc52', { rz: FLAT }); pen.part(f, 'cyl', [-1.0, 0, 0], [0.7, 0.14, 0.7], '#5a8a3a', { rz: FLAT }); pen.part(f, 'cyl', [1.4, 0, 0], [0.7, 0.14, 0.7], '#5a8a3a', { rz: FLAT });
          pen.part(frame(p, 0, 1), 'box', [-2.3, -1.6, 0], [1.2, 1.2, 1.4], '#6a7080');
          pen.rod([p[0] + 3.6, p[1] + 2.4, p[2] - 3.0], [p[0] + 2.5, p[1] + 1.7, p[2] - 0.2], 0.3, '#74b04a');
          pen.part(frame(p, 0, 1), 'box', [2.45, 0.9 + (cyc < 7 ? 0 : -0.8), 0], [0.12, cyc < 7 ? 1.4 : 3.0, 0.12], '#bff0ff', { a: 0.8 });
          if (cyc > 7.3 && cyc < 8.3) pen.part(frame(p, 0, 1), 'box', [2.5, -1.4, 0], [0.4, 1.8, 0.4], '#bff0ff', { a: 0.8 });
          if (cyc > 8.6 && n !== knocked) { knocked = n; sound(ctx, 'pp_yk_tok', p, 1, 70); }
        }
      };
    });

    // ------------------------------------------------ light
    Rigs.register('yokai_lanterns', function (spec, ctx) {
      var ends = spec.ends_path || [], per = spec.n || 6, sag = spec.sag === undefined ? 1.6 : spec.sag, s = spec.s || 1, k = 0;
      var tints = spec.tints || ['#ff6a3a', '#ffb04a', '#ff8a3a'], list = [];
      for (var i = 0; i + 1 < ends.length; i += 2) {
        for (var j = 0; j < per; j++) {
          var u = (j + 0.5) / per, a = ends[i], b = ends[i + 1];
          list.push({ p: [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - Math.sin(u * Math.PI) * sag, lerp(a[2], b[2], u)], c: tints[(i / 2 + j) % tints.length], n: i * 7 + j });
        }
      }
      return {
        radius: spec.reach || 90,
        update: function (dt) { k = approach(k, hour(ctx) === 'idle' ? 0 : 1, 3, dt); },
        draw: function (pen, t) {
          for (var i = 0; i + 1 < ends.length && sag > 0; i += 2) {
            for (var m = 0; m < 6; m++) {
              var ua = m / 6, ub = (m + 1) / 6, A = ends[i], B = ends[i + 1];
              pen.rod([lerp(A[0], B[0], ua), lerp(A[1], B[1], ua) - Math.sin(ua * Math.PI) * sag, lerp(A[2], B[2], ua)],
                      [lerp(A[0], B[0], ub), lerp(A[1], B[1], ub) - Math.sin(ub * Math.PI) * sag, lerp(A[2], B[2], ub)], 0.09, '#2a2028', null, 'box');
            }
          }
          list.forEach(function (l) {
            var away = pen.away(l.p);
            if (away > 260) return;
            var f = child(frame(l.p, l.n, s), [0, 0, 0], Math.sin(t * 1.2 + l.n) * 0.1, 0, Math.cos(t * 0.9 + l.n * 1.3) * 0.12);
            var c = k > 0.5 ? '#ff8a1e' : l.c, big = 1 + k * 0.1 * Math.sin(t * 6 + l.n);
            pen.part(f, 'cask', [0, -1.35, 0], [1.7 * big, 1.9 * big, 1.7 * big], c, { m: 'neon', dec: away < 70 ? 'yk_ribs' : undefined, dw: 1 });
            if (away > 110) return;
            pen.part(f, 'cyl', [0, -0.35, 0], [0.8, 0.26, 0.8], INK); pen.part(f, 'cyl', [0, -2.36, 0], [0.8, 0.22, 0.8], INK); pen.part(f, 'box', [0, -2.9, 0], [0.12, 0.8, 0.12], '#e2452a');
            if (k > 0.5 && away < 50 && pen.eye) {              // they have had birthdays too
              var g = frame(point(f, [0, -1.35, 0]), facing(l.p, pen.eye), s);
              eye(pen, child(g, [0, 0.1, 0.84], 0, 0, 0), 0.42, k * blink(t, l.n), 0, 0, { plain: true, lid: '#c84a1e' });
            }
          });
        }
      };
    });

    Rigs.register('yokai_foxfire', function (spec) {
      var pts = spec.points_path || [], shy = {};
      return {
        radius: spec.reach || 90,
        draw: function (pen, t, ctx) {
          pts.forEach(function (p, i) {
            if (pen.away(p) > 200) return;
            var near = nearest(ctx, p, 9, 8);
            shy[i] = approach(shy[i] === undefined ? 1 : shy[i], near ? 0 : 1, 3, 1 / 60);
            var k = shy[i];
            if (k < 0.05) return;
            var q = [p[0] + Math.sin(t * 0.7 + i * 2) * 0.7, p[1] + Math.sin(t * 1.1 + i) * 0.5, p[2] + Math.cos(t * 0.6 + i) * 0.7], f = frame(q, 0, k * (0.9 + 0.2 * Math.sin(t * 9 + i)));
            pen.part(f, 'cone', [0, 0.75, 0], [0.9, 1.9, 0.9], '#4ad8f0', { m: 'neon', a: 0.75 }); pen.part(f, 'cone', [0, 0.5, 0], [0.5, 1.2, 0.5], '#e8ffff', { m: 'neon' }); pen.part(f, 'sph', [0, 0.1, 0], [0.8, 0.7, 0.8], '#7af0ff', { m: 'neon', a: 0.6 });
          });
        }
      };
    });

    Rigs.register('yokai_glow', function (spec) {
      var r = spec.area_rect, y0 = spec.p[1], h = spec.h || 10, n = spec.n || 40, c = spec.colours || ['#8affea', '#c8fff6', '#9ab0ff'];
      return {
        radius: spec.reach || 70,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var k = (hash(i * 1.9) + t * 0.018 * (0.6 + hash(i))) % 1;
            var p = [lerp(r[0], r[1], hash(i * 3.1)) + Math.sin(t * 0.4 + i) * 1.4, y0 + k * h, lerp(r[2], r[3], hash(i * 5.7)) + Math.cos(t * 0.33 + i) * 1.4], s = 0.13 + 0.09 * Math.sin(t * 2 + i * 1.7);
            pen.part(frame(p, t + i, 1), 'box', [0, 0, 0], [s, s, s], c[i % c.length], { m: 'neon', a: Math.min(1, k * 6, (1 - k) * 5) });
          }
        }
      };
    });

    Rigs.register('yokai_tales', function (spec, ctx) {
      var r = spec.area_rect, tops = spec.tops || [2.2, 3.4, 4.6], list = [];
      for (var i = 0; i < 100; i++) {
        var row = i < 34 ? 0 : (i < 67 ? 1 : 2), k = row === 0 ? i : (row === 1 ? i - 34 : i - 67), n = row === 0 ? 34 : 33;
        list.push([lerp(r[0] + 0.4, r[1] - 0.4, (k + 0.5) / n), spec.p[1] + tops[row], lerp(r[2], r[3], row === 0 ? 0.84 : row === 1 ? 0.5 : 0.17)]);
      }
      return {
        radius: 24,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 62) return;
          var on = hour(ctx) === 'on', lit = on ? 100 : 100 - Math.floor((t % 312) / 3.12);
          list.forEach(function (p, i) {
            var f = frame(p, 0, 1), h = 0.34 + hash(i) * 0.36;
            pen.part(f, 'box', [0, h / 2, 0], [0.2, h, 0.2], '#fbf4e0');
            if ((i * 37) % 100 < lit) {
              var fl = 0.8 + 0.3 * Math.sin(t * 11 + i * 1.9);
              pen.part(f, 'cone', [0, h + 0.17 * fl, 0], [0.16, 0.36 * fl, 0.16], on ? '#5ab8ff' : '#ffb03a', { m: 'neon' });
            } else if ((i * 37) % 100 === lit) {
              for (var q = 0; q < 3; q++) { var kk = ((t % 3.12) / 3.12 + q * 0.12) % 1; puff(pen, [p[0], p[1] + h + kk * 2.2, p[2]], kk, 0.5, '#e8e4dc', 0.4); }
            }
          });
        }
      };
    });

    // ------------------------------------------------ cloth, paper
    Rigs.register('yokai_noren', function (spec, ctx) {
      var n = spec.n || 5, w = spec.w || 8, h = spec.h || 3.4, part = 0;
      return {
        radius: 20,
        update: function (dt) { var q = nearest(ctx, spec.p, 3.4, 9); part = approach(part, q ? 1 : 0, q ? 9 : 3, dt); },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 170) return;
          var f = frame(spec.p, spec.yaw || 0, 1), sw = w / n;
          pen.part(f, 'box', [0, 0.1, 0], [w + 0.9, 0.22, 0.22], CEDAR_DK);
          for (var i = 0; i < n; i++) {
            var x = -w / 2 + (i + 0.5) * sw, side = (i + 0.5) / n - 0.5, a = Math.sin(t * 1.4 + i * 0.9) * 0.07 + part * 0.9;
            var g = child(f, [x + part * side * 1.4, 0, 0], a, 0, 0);
            pen.part(g, 'box', [0, -h / 2, 0], [sw * 0.95, h, 0.07], spec.colour || INDIGO, spec.dec && pen.away(spec.p) < 90 ? { dec: spec.dec } : null);
          }
        }
      };
    });

    Rigs.register('yokai_carps', function (spec) {
      var fish = [[8.6, 1.5, '#2a2a3a'], [7.0, 1.25, '#e2452a'], [5.6, 1.05, '#3a6ad0'], [4.4, 0.85, '#3aa05a']];
      return {
        radius: 30,
        draw: function (pen, t) {
          var p = spec.p, yaw = (spec.yaw || 1.2) + Math.sin(t * 0.11) * 0.35, y = p[1];
          // the pinwheel at the top, the streamers of five colours, then the family
          var w = child(frame([p[0], y, p[2]], yaw, 1), [0, 0, 0.6], 0, 0, t * 3.2);
          for (var k = 0; k < 6; k++) pen.part(child(w, [0, 0, 0], 0, 0, k * TAU / 6), 'box', [0, 0.9, 0], [0.5, 1.4, 0.1], k % 2 ? GOLD : '#e2452a');
          y -= 2.6;
          for (var i = 0; i < fish.length; i++) {
            var L = fish[i][0], r = fish[i][1], c = fish[i][2], n = 7, seg = L / n, gust = 0.72 + 0.28 * Math.sin(t * 0.5 + i);
            var g = child(frame([p[0], y, p[2]], yaw, 1), [0, 0, 0.5], 0.42 * (1 - gust), 0, 0);
            for (var j = 0; j < n; j++) {
              g = child(g, [0, 0, j ? seg : 0], Math.sin(t * 3.4 - j * 0.9 + i) * 0.13, Math.sin(t * 2.6 - j * 0.8 + i * 2) * 0.12, 0);
              var rr = r * (j === 0 ? 0.92 : 1 - Math.pow(j / n, 2) * 0.55);
              pen.part(g, 'box', [0, 0, seg / 2], [rr * 1.5, rr * 1.9, seg + 0.06], j === 0 ? '#fdf6e6' : c, pen.near && j > 0 ? { dec: 'yk_scales', dw: 1 } : null);
              if (j === 1) [-1, 1].forEach(function (s) { pen.part(g, 'box', [s * rr * 0.78, rr * 0.36, 0.1], [0.08, 0.62, 0.62], '#ffffff'); pen.part(g, 'box', [s * rr * 0.82, rr * 0.36, 0.1], [0.08, 0.3, 0.3], INK); });
              if (j === 2) [-1, 1].forEach(function (s) { pen.part(child(g, [s * rr * 0.76, -rr * 0.5, 0.3], 0, 0, s * (0.7 + 0.2 * Math.sin(t * 4 + i))), 'box', [0, -0.4, 0], [0.1, 0.9, 1.0], '#fdf6e6'); });
              if (j === n - 1) [-1, 1].forEach(function (s) { pen.part(child(g, [0, 0, seg], s * 0.4, 0, 0), 'box', [0, 0, 0.7], [rr * 0.5, rr * 0.8, 1.6], c); });
            }
            y -= r * 2.6 + 0.7;
          }
        }
      };
    });

    Rigs.register('yokai_umbrellas', function (spec, ctx) {
      var r = spec.area_rect, n = spec.n || 36, k = 0, hues = ['#e2452a', '#33479a', '#f0a030', '#2a9a94', '#7a4a94', '#e8708a', '#fdf2dc', '#3f9a4a'], list = [];
      for (var i = 0; i < n; i++) {
        var gx = i % 6, gz = Math.floor(i / 6);
        var ux = lerp(r[0], r[1], (gx + 0.5 + (hash(i) - 0.5) * 0.6) / 6), uz = lerp(r[2], r[3], (gz + 0.5 + (hash(i * 3) - 0.5) * 0.6) / Math.ceil(n / 6));
        if (spec.giant_p && Math.hypot(ux - spec.giant_p[0], uz - spec.giant_p[2]) < 11.5) continue;       // (the giant one is in the way)
        list.push({ x: ux, z: uz, y: spec.p[1] - 1.5 - hash(i * 7) * (spec.drop || 9), s: 3.4 + hash(i * 5) * 2.2, c: hues[i % hues.length] });
      }
      return {
        radius: 45,
        update: function (dt) { k = approach(k, hour(ctx) === 'on' ? 1 : 0, 2, dt); },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 100) return;
          list.forEach(function (u, i) {
            var open = 0.62 + 0.38 * smooth(0.5 + 0.9 * Math.sin(t * 0.23 + i * 1.7)), spin = t * (i % 2 ? 0.25 : -0.2) + i, bob = Math.sin(t * 0.8 + i) * 0.25 + k * Math.abs(Math.sin(t * 4 + i)) * 0.7;
            var f = child(frame([u.x, u.y + bob, u.z], spin, 1), [0, 0, 0], 0.16 * Math.sin(i * 2.3), 0, 0.16 * Math.cos(i * 1.9));
            pen.part(frame([u.x, 0, u.z], 0, 1), 'box', [0, (u.y + bob + spec.p[1]) / 2 + 0.6, 0], [0.06, Math.max(0.1, spec.p[1] - u.y - bob), 0.06], INK);
            pen.part(f, 'cone', [0, 0, 0], [u.s * open, u.s * (0.75 - 0.34 * open), u.s * open], u.c, { dec: 'yk_wagasa', dw: 1 });
            pen.part(f, 'cyl', [0, -u.s * 0.42, 0], [0.16, u.s * 0.9, 0.16], HINOKI); pen.part(f, 'cyl', [0, u.s * 0.2, 0], [0.24, 0.4, 0.24], INK);
            if (k > 0.1 && pen.eye) {                           // one eye, one tongue, no manners
              var g = frame([u.x, u.y + bob, u.z], facing([u.x, 0, u.z], pen.eye), 1);
              eye(pen, child(g, [0, -0.1, u.s * open * 0.36], 0.6, 0, 0), u.s * 0.13, k * blink(t, i + 40), 0, -0.4, { plain: true, lid: u.c });
              pen.part(child(g, [0, -u.s * 0.18, u.s * open * 0.44], 0.2 + 0.2 * Math.sin(t * 3 + i), 0, 0), 'box', [0, -u.s * 0.12 * k, 0.1], [u.s * 0.12, u.s * 0.28 * k, 0.1], '#f0607a');
            }
          });
        }
      };
    });

    Rigs.register('yokai_pinwheels', function (spec) {
      var pts = spec.points_path || [];
      return {
        radius: spec.reach || 70,
        draw: function (pen, t) {
          pts.forEach(function (p, i) {
            if (pen.away(p) > 90) return;
            var gust = t * 2 + 3.4 * Math.sin(t * 0.35 - p[0] * 0.05) + i, f = frame([p[0], p[1] + 2.7, p[2] + 0.2], 0, 1);
            pen.part(frame(p, 0, 1), 'box', [0, 1.35, 0], [0.1, 2.7, 0.1], HINOKI);
            for (var k = 0; k < 4; k++) pen.part(child(f, [0, 0, 0.1], 0, 0, gust * 2 + k * FLAT), 'box', [0.36, 0.2, 0], [0.62, 0.42, 0.07], ['#e2452a', '#f0c040', '#e8708a', '#2a9a94'][(i + k) % 4], { rz: 0.4 });
            pen.part(f, 'box', [0, 0, 0.18], [0.18, 0.18, 0.12], '#ffffff');
          });
        }
      };
    });

    Rigs.register('yokai_cranes', function (spec) {
      var n = spec.n || 9, R = spec.r || 60;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var u = t * 0.07 + i * 0.085 + (i % 2) * 0.03, wob = Math.sin(t * 0.5 + i * 2);
            var p = [spec.p[0] + Math.sin(u) * R * (1 + 0.1 * wob), spec.p[1] + Math.sin(u * 2.3 + i) * 6 + wob, spec.p[2] + Math.cos(u) * R * 0.72];
            if (pen.away(p) > 240) continue;
            var yaw = Math.atan2(Math.cos(u) * R, -Math.sin(u) * R * 0.72), flap = Math.sin(t * 5 + i * 1.3) * 0.55, f = child(frame(p, yaw, 1.3), [0, 0, 0], 0, 0, 0.2);
            var c = ['#fffaf0', '#ffd8c8', '#d8e8ff', '#fff0b8'][i % 4];
            pen.part(f, 'box', [0, 0, 0], [0.5, 0.5, 1.6], c); pen.part(child(f, [0, 0.2, 0.8], -0.7, 0, 0), 'box', [0, 0, 0.6], [0.16, 0.24, 1.3], c); pen.part(f, 'box', [0, 1.05, 1.9], [0.16, 0.2, 0.7], '#e2452a');
            pen.part(child(f, [0, 0.2, -0.8], 0.6, 0, 0), 'box', [0, 0, -0.6], [0.2, 0.2, 1.4], c);
            [-1, 1].forEach(function (s) { var g = child(f, [s * 0.2, 0.2, 0], 0, 0, s * (0.35 + flap)); pen.part(g, 'box', [s * 0.8, 0, 0], [1.6, 0.08, 1.2], c); pen.part(child(g, [s * 1.6, 0, 0], 0, 0, s * flap * 0.6), 'box', [s * 0.6, 0, -0.1], [1.2, 0.07, 0.8], c); });
          }
        }
      };
    });

    // ------------------------------------------------ on the paper screens
    /* Shadows: somebody indoors between the lamp and the window.  Not all of
       them are guests, and one of them has a very long neck. */
    Rigs.register('yokai_shadows', function (spec, ctx) {
      var w = spec.w || 12, h = spec.h || 7, kind = spec.scene || 'dance', C = '#5a3418';
      return {
        radius: 30,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 210) return;
          var f = frame(spec.p, spec.yaw || 0, 1), on = hour(ctx) === 'on';
          function b(x, y, bw, bh, rz, a) { if (Math.abs(x) < w / 2 - bw * 0.3) pen.part(f, 'box', [clamp(x, -w / 2 + bw / 2, w / 2 - bw / 2), clamp(y, -h / 2 + bh * 0.4, h / 2 - 0.4), 0], [bw, bh, 0.05], C, { a: a || 0.62, rz: rz || 0 }); }
          var g = -h / 2;
          function body(x, lean, arm, arm2, hat) {
            b(x, g + 1.5, 1.5, 3.0, lean); b(x - lean * 2.2, g + 3.5, 1.05, 1.1, lean); b(x - 0.9, g + 2.3 + arm * 0.6, 0.4, 1.9, 0.6 + arm); b(x + 0.9, g + 2.3 + arm2 * 0.6, 0.4, 1.9, -0.6 - arm2);
            if (hat) b(x - lean * 2.6, g + 4.15, 1.9, 0.24, lean);
          }
          if (kind === 'dance') {
            var x = Math.sin(t * 0.8) * w * 0.26;
            body(x, Math.sin(t * 1.6) * 0.16, Math.sin(t * 1.6) * 1.1 + 0.9, Math.sin(t * 1.6 + 1) * 1.1 + 0.9); b(x + 1.7 + Math.sin(t * 1.6 + 1) * 0.4, g + 3.6 + Math.sin(t * 1.6 + 1) * 0.8, 1.3, 0.8, Math.sin(t * 3) * 0.4);
            body(-x * 0.8 + w * 0.2, -Math.sin(t * 1.6) * 0.14, 1.0 - Math.sin(t * 1.6) * 0.8, 0.4, true);
          } else if (kind === 'neck') {
            var up = smooth((Math.sin(t * 0.21) - 0.2) * 1.6), n = 7;
            b(-w * 0.12, g + 1.4, 1.9, 2.8); b(-w * 0.12 + 1.1, g + 1.6, 0.4, 1.7, -0.7);
            var px = -w * 0.12, py = g + 2.9;
            for (var i = 0; i < n; i++) { var a = Math.sin(t * 0.9 + i * 0.8) * 0.7 * up; px += Math.sin(a) * 0.6 * up; py += 0.12 + 0.5 * up; b(px, py, 0.42, 0.7, -a); }
            b(px, py + 0.7, 1.1, 1.2); b(px + 0.1, py + 1.4, 1.3, 0.5); b(w * 0.26, g + 0.7, 2.6, 0.24); b(w * 0.26, g + 1.0, 0.5, 0.6);
          } else if (kind === 'cat') {
            var s = on ? 1 : smooth((Math.sin(t * 0.17 + 2) - 0.1) * 2), cx = Math.sin(t * 0.3) * w * 0.2;
            if (s > 0.5) { b(cx, g + 1.8, 1.4, 3.2, Math.sin(t * 3) * 0.1); b(cx, g + 3.9, 1.5, 1.2); b(cx - 0.5, g + 4.7, 0.4, 0.6, 0.2); b(cx + 0.5, g + 4.7, 0.4, 0.6, -0.2); b(cx - 1.0, g + 2.9, 0.4, 1.5, 0.9 + Math.sin(t * 3)); b(cx + 1.0, g + 2.9, 0.4, 1.5, -0.9 + Math.sin(t * 3)); }
            else { b(cx, g + 0.9, 2.8, 1.4); b(cx + 1.6, g + 1.8, 1.2, 1.1); b(cx + 1.2, g + 2.5, 0.35, 0.5); b(cx + 1.9, g + 2.5, 0.35, 0.5); }
            b(cx - 1.5, g + 2.4 + Math.sin(t * 2) * 0.2, 0.3, 2.2, 0.4 + Math.sin(t * 2) * 0.3); b(cx - 1.2, g + 2.4, 0.3, 2.0, -0.1 + Math.sin(t * 2.3) * 0.3);
          } else if (kind === 'umbrella') {
            var hx = ((t * 1.3) % (w + 4)) - w / 2 - 2, hop = Math.abs(Math.sin(t * 5.2)) * 1.1;
            b(hx, g + 0.9 + hop, 0.35, 1.8); b(hx + 0.2, g + 0.15 + hop, 1.0, 0.26); b(hx, g + 2.2 + hop, 3.2, 0.7); b(hx, g + 2.9 + hop, 2.3, 0.7); b(hx, g + 3.6 + hop, 1.2, 0.7); b(hx, g + 4.2 + hop, 0.3, 0.6);
            b(hx + 1.1, g + 1.5 + hop, 0.36, 1.1, 0.3);
          } else {
            var bow = smooth(0.5 + Math.sin(t * 0.9)), bow2 = smooth(0.5 + Math.sin(t * 0.9 + 1.5));
            body(-w * 0.2, -bow * 0.6, 0.1, 0.1); body(w * 0.2, bow2 * 0.6, 0.1, 0.1, true);
          }
        }
      };
    });

    // ------------------------------------------------ creatures (boxes, every one)
    function koi(pen, f, t, seed, c, s) {
      var g = child(f, [0, 0, 0], 0, 0, 0, s), w = Math.sin(t * 5 + seed) * 0.22;
      pen.part(g, 'box', [0, 0, 0.2], [0.8, 0.62, 1.7], c, { dec: 'yk_koi', dw: 1 }); pen.part(g, 'box', [0, 0.02, 1.25], [0.66, 0.5, 0.5], c); pen.part(g, 'box', [0, 0.42, 0.0], [0.12, 0.3, 0.9], c);
      var h = child(g, [0, 0, -0.65], 0, w, 0);
      pen.part(h, 'box', [0, 0, -0.4], [0.5, 0.42, 0.9], c); pen.part(child(h, [0, 0, -0.8], 0, w * 1.5, 0), 'box', [0, 0, -0.45], [0.12, 0.8, 0.9], c);
      [-1, 1].forEach(function (q) { pen.part(child(g, [q * 0.4, -0.15, 0.6], 0, q * 0.5, q * (0.3 + w)), 'box', [q * 0.3, 0, -0.1], [0.6, 0.07, 0.4], c); pen.part(g, 'box', [q * 0.32, 0.12, 1.36], [0.08, 0.14, 0.14], INK); });
    }
    Rigs.register('yokai_koi', function (spec, ctx) {
      var n = spec.n || 9, rx = spec.rx || 17, rz = spec.rz || 11, drawn = 0, come = null, old = spec.old, cs = ['#fdf6ee', '#ffffff', '#f4b03a', '#fdf6ee', '#e8e4f0'];
      return {
        radius: 40, blocks: true,
        update: function (dt) { var q = nearest(ctx, spec.p, Math.max(rx, rz) + 9, 7); if (q) come = q.p.slice(); drawn = approach(drawn, q ? 1 : 0, 0.8, dt); },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 110) return;
          for (var i = 0; i < n; i++) {
            var v = old ? 0.045 : 0.09 + hash(i) * 0.07, u = t * v * (i % 2 ? 1 : -1) + i * TAU / n * 1.7, r = old ? 1 : 0.86 + 0.2 * Math.sin(t * 0.21 + i * 2);
            var x = spec.p[0] + Math.cos(u) * rx * r, z = spec.p[2] + Math.sin(u) * rz * r, dir = i % 2 ? 1 : -1;
            var yaw = Math.atan2(-Math.sin(u) * rx * dir, Math.cos(u) * rz * dir);
            if (come && drawn > 0.02 && !old) {                 // everybody to the rail: it might be bread
              var a = i * 2.4 + t * 0.3, d = 3.4 + (i % 3) * 1.1, dx = come[0] - spec.p[0], dz = come[2] - spec.p[2], q = Math.min(1, 1 / Math.max(1e-3, Math.hypot(dx / (rx + 1.2), dz / (rz + 1.2))));
              var tx = spec.p[0] + dx * q + Math.cos(a) * d * 0.6, tz = spec.p[2] + dz * q + Math.sin(a) * d * 0.5;
              x = lerp(x, tx, drawn); z = lerp(z, tz, drawn); yaw = Rigs.approachAngle(yaw, facing([x, 0, z], come), 40 * drawn, 0.05);
            }
            koi(pen, frame([x, spec.p[1] + Math.sin(t * 0.8 + i) * 0.1, z], yaw, 1), t, i * 2, old ? '#f8f0d8' : cs[i % cs.length], old ? 3.6 : 1 + hash(i * 3) * 0.6);
            if (old) {                                          // its whiskers, and the moss of a hundred years on its back
              var f = frame([x, spec.p[1], z], yaw, 3.6);
              [-1, 1].forEach(function (q) { pen.part(child(f, [q * 0.3, -0.1, 1.45], 0.3 + Math.sin(t + q) * 0.1, q * 0.7, 0), 'box', [0, 0, 0.35], [0.06, 0.06, 0.8], '#f0c040'); });
              pen.part(f, 'box', [0, 0.36, 0.3], [0.5, 0.14, 0.9], '#4f9a44'); pen.part(f, 'box', [0.1, 0.42, -0.1], [0.3, 0.12, 0.4], '#6cb854');
            }
          }
        }
      };
    });

    Rigs.register('yokai_cat', function (spec, ctx) {
      var look = 0, up = 0, k = 0, said = 0;
      return {
        radius: 12, blocks: true,
        update: function (dt, t) {
          var q = nearest(ctx, spec.p, 11, 7);
          up = approach(up, q ? 1 : 0, 2.4, dt); k = approach(k, hour(ctx) === 'on' ? 1 : 0, 2.5, dt);
          look = approachAngle(look, q ? clamp(wrap(facing(spec.p, q.p) - (spec.yaw || 0)), -1.3, 1.3) : 0, 4, dt);
          if (q && q.d < 5 && t - said > 14) { said = t; sound(ctx, 'pp_yk_meow', spec.p, 0.7, 30); }
        },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 80) return;
          var F = frame(spec.p, spec.yaw || 0, 1), w = '#fdfaf2', dance = k > 0.5, breathe = Math.sin(t * 1.6) * 0.03;
          pen.part(F, 'box', [0, 0.12, 0], [2.4, 0.24, 2.0], '#7a4a94'); pen.part(F, 'box', [0, 0.16, 0], [2.0, 0.24, 1.6], '#b888d0');
          var b = dance ? child(F, [Math.sin(t * 3) * 0.16, 0.3 + Math.abs(Math.sin(t * 6)) * 0.14, 0], 0, Math.sin(t * 1.5) * 0.4, Math.sin(t * 3) * 0.1) : child(F, [0, 0.28, 0], 0, 0, 0);
          var tail = [-0.3, 0.3], head;
          if (dance) {                                          // up on its hind legs with a towel on its head, as the old ones do
            pen.part(b, 'box', [0, 1.1, 0], [1.1, 1.6, 0.9], w, { dec: 'yk_calico', dw: 1 }); [-0.3, 0.3].forEach(function (x) { pen.part(b, 'box', [x, 0.16, 0.1], [0.36, 0.4, 0.6], w); });
            [-1, 1].forEach(function (s) { pen.part(child(b, [s * 0.5, 1.7, 0], -0.4, 0, s * (1.6 + Math.sin(t * 3 + s) * 0.7)), 'box', [0, -0.5, 0], [0.3, 1.1, 0.34], w); });
            head = child(b, [0, 2.3, 0.05], 0, look * 0.5, Math.sin(t * 3) * 0.15);
          } else {
            pen.part(b, 'box', [0, 0.52 + breathe, 0], [1.9, 0.96 + breathe * 2, 1.2], w, { dec: 'yk_calico', dw: 1 });
            [-0.5, 0.5].forEach(function (x) { pen.part(b, 'box', [x + 0.2, 0.14, 0.62], [0.36, 0.28, 0.5], w); });
            head = child(b, [0.62, 1.0 + up * 0.55, 0.3], (1 - up) * 0.4, look, (1 - up) * -0.25);
          }
          pen.part(head, 'box', [0, 0.3, 0.1], [0.96, 0.8, 0.8], w); pen.part(head, 'box', [0.3, 0.52, 0.1], [0.4, 0.42, 0.82], '#f09a3a'); pen.part(head, 'box', [0, 0.14, 0.52], [0.42, 0.3, 0.12], '#ffffff'); pen.part(head, 'box', [0, 0.26, 0.58], [0.14, 0.1, 0.08], '#e8708a');
          [-0.32, 0.32].forEach(function (x, i) {
            pen.part(head, 'box', [x, 0.82, 0.05], [0.28, 0.34, 0.16], i ? '#f09a3a' : '#3a3038'); pen.part(head, 'box', [x, 0.8, 0.14], [0.14, 0.2, 0.04], '#f0a0b0');
            var open = (dance ? 1 : up) * blink(t, i * 0 + 17);
            pen.part(head, 'box', [x * 0.72, 0.42, 0.51], [0.2, 0.04 + 0.2 * open, 0.05], open > 0.3 ? '#f0d040' : INK); if (open > 0.3) pen.part(head, 'box', [x * 0.72, 0.42, 0.54], [0.07, 0.2 * open, 0.05], INK);
          });
          if (dance) { pen.part(head, 'box', [0, 0.92, 0.05], [1.1, 0.16, 0.96], '#ffffff'); pen.part(head, 'box', [0, 0.94, 0.05], [0.3, 0.18, 0.98], INDIGO); }
          tail.forEach(function (x, i) {                        // one tail for every fifty years
            var g = child(b, dance ? [x, 0.5, -0.45] : [-0.92, 0.5, x], dance ? -0.9 : 0, dance ? 0 : -FLAT, 0);
            for (var j = 0; j < 5; j++) { g = child(g, [0, 0, j ? 0.42 : 0], -0.34 + Math.sin(t * 1.5 + i * 2.2 - j * 0.7) * 0.3, Math.sin(t * 1.1 + i * 3 - j * 0.6) * 0.34, 0); pen.part(g, 'box', [0, 0, 0.21], [0.26, 0.26, 0.46], j > 2 ? (i ? '#f09a3a' : '#3a3038') : w); }
          });
        }
      };
    });

    Rigs.register('yokai_monkeys', function (spec, ctx) {
      var list = spec.seats_path || [], turn = {};
      return {
        radius: 40, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 110) return;
          list.forEach(function (p, i) {
            var q = nearest(ctx, p, 16, 8), home = facing(p, spec.p), want = q ? facing(p, q.p) : home + Math.sin(t * 0.2 + i * 2) * 0.5;
            turn[i] = approachAngle(turn[i] === undefined ? home : turn[i], want, 2, 1 / 60);
            var s = i === 1 ? 0.7 : 1.05, f = frame([p[0], p[1] + Math.sin(t * 0.9 + i) * 0.06, p[2]], home, s), fur = ['#b89a78', '#c8ac88', '#a88a68', '#bca080'][i % 4], up = hour(ctx) === 'on' ? Math.abs(Math.sin(t * 5 + i)) * 0.5 : 0;
            pen.part(f, 'box', [0, 0.5 + up, 0], [1.7, 1.9, 1.3], fur); pen.part(f, 'box', [0, 0.5 + up, 0.6], [1.1, 1.5, 0.2], '#d8c4a4');
            var cyc = (t * 0.12 + i * 0.27) % 1, scratch = cyc < 0.16;
            pen.part(child(f, [-0.95, 1.2 + up, 0.1], scratch ? -2.4 + Math.sin(t * 16) * 0.2 : -0.7, 0, 0.12), 'box', [0, -0.7, 0], [0.42, 1.5, 0.46], fur); pen.part(child(f, [0.95, 1.2 + up, 0.1], -0.7 + Math.sin(t * 0.8 + i) * 0.1, 0, -0.12), 'box', [0, -0.7, 0], [0.42, 1.5, 0.46], fur);
            var h = child(f, [0, 1.55 + up, 0.05], i === 2 && !q ? 0.3 + Math.sin(t * 0.7) * 0.12 : 0, wrap(turn[i] - home), 0);
            pen.part(h, 'box', [0, 0.65, 0], [1.4, 1.3, 1.2], fur); pen.part(h, 'box', [0, 0.55, 0.6], [1.0, 0.95, 0.16], '#e87a6a'); pen.part(h, 'box', [0, 0.3, 0.76], [0.6, 0.42, 0.3], '#f09a88');
            [-0.26, 0.26].forEach(function (x) { var o = i === 2 && !q ? 0.05 : 0.2 * blink(t, i + 60); pen.part(h, 'box', [x, 0.76, 0.7], [0.18, Math.max(0.05, o), 0.06], INK); pen.part(h, 'box', [x * 3.1, 0.6, 0.05], [0.2, 0.44, 0.34], '#e87a6a'); });
            pen.part(h, 'box', [0, 1.42, 0], [1.3, 0.28, 0.9], '#ffffff'); pen.part(h, 'box', [0, 1.6, 0], [0.8, 0.16, 0.7], '#dff0f4');
          });
        }
      };
    });

    Rigs.register('yokai_foxes', function (spec, ctx) {
      var pts = spec.points_path || [], yaw = {}, k = 0;
      return {
        radius: 40, blocks: true,
        update: function (dt) {
          k = approach(k, hour(ctx) === 'on' ? 1 : 0, 2, dt);
          pts.forEach(function (p, i) { var q = nearest(ctx, p, 40, 14); yaw[i] = approachAngle(yaw[i] || 0, q ? clamp(facing(p, q.p), -1.9, 1.9) : 0, 0.9, dt); });
        },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 140) return;
          pts.forEach(function (p, i) {
            var h = frame(p, yaw[i] || 0, 1), c = '#b8bcc6';
            pen.part(h, 'box', [0, 0.9, 0.1], [2.0, 1.8, 1.8], c); pen.part(h, 'box', [0, 0.6, 1.4], [0.9, 0.8, 1.2], c); pen.part(h, 'box', [0, 0.9, 2.0], [0.4, 0.3, 0.2], INK);
            [-0.66, 0.66].forEach(function (x) { pen.part(h, 'box', [x, 2.3, -0.1], [0.56, 1.3, 0.4], c); pen.part(h, 'box', [x, 2.3, 0.14], [0.28, 0.8, 0.06], '#d86a5a'); pen.part(h, 'box', [x * 0.8, 1.2, 1.02], [0.44, 0.16 + 0.2 * k, 0.06], k > 0.2 ? '#7af0ff' : INK, k > 0.2 ? { m: 'neon' } : null); });
            pen.part(frame(p, 0, 1), 'box', [0, -0.3, 0.1], [2.3, 0.7, 2.0], '#e03a2a');
          });
        }
      };
    });

    /* The cinder crew: lumps of charcoal, still warm, in headbands. */
    function cinder(pen, f, t, seed, o) {
      var g = child(f, [0, (o.hop || 0), 0], 0, 0, Math.sin((o.step || 0) * 3) * 0.1, o.s || 1), w = Math.sin((o.step || 0) * 3.2);
      pen.part(g, 'box', [0, 0.95, 0], [1.15, 1.15, 0.95], '#34303c', { dec: 'yk_ember', dw: 1 }); pen.part(g, 'box', [0, 1.36, 0], [1.24, 0.2, 1.04], '#fbf6ea'); pen.part(g, 'box', [0, 1.36, 0.53], [0.22, 0.22, 0.04], '#e2452a');
      [-1, 1].forEach(function (s) {
        pen.part(g, 'box', [s * 0.28, 0.98, 0.49], [0.26, 0.28 * blink(t, seed), 0.05], '#ffffff', { m: 'neon' }); pen.part(g, 'box', [s * 0.28 + (o.look || 0) * 0.05, 0.97, 0.52], [0.12, 0.16, 0.04], INK);
        pen.part(g, 'box', [s * 0.3, 0.2, s * w * 0.28], [0.26, 0.42, 0.34], '#26222c'); pen.part(child(g, [s * 0.62, 1.0, 0], o.arm === undefined ? s * w * 0.6 : o.arm, 0, s * 0.2), 'box', [0, -0.28, 0], [0.2, 0.6, 0.22], '#26222c');
      });
      return g;
    }
    Rigs.register('yokai_cinders', function (spec, ctx) {
      var route = spec.route_path, fires = spec.fires_path || [], n = spec.n || 6;
      return {
        radius: 46, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 80) return;
          var L = 0, legs = [], i;
          for (i = 0; i + 1 < route.length; i++) { var d = Math.hypot(route[i + 1][0] - route[i][0], route[i + 1][2] - route[i][2]); legs.push(d); L += d; }
          for (i = 0; i < n; i++) {                             // two to a lump of coal, there; empty-handed, back
            var s = (t * 3.4 + i * 2 * L / n) % (2 * L), out = s < L, k = out ? s : 2 * L - s, j = 0;
            while (j < legs.length - 1 && k > legs[j]) { k -= legs[j]; j++; }
            var u = clamp(k / legs[j], 0, 1), a = route[j], b = route[j + 1], p = [lerp(a[0], b[0], u), a[1], lerp(a[2], b[2], u) + (out ? 0 : 2.2)], yaw = facing(a, b) + (out ? 0 : Math.PI);
            var q = nearest(ctx, p, 5, 6), stop = q ? 1 : 0, f = frame(p, stop ? facing(p, q.p) : yaw, 1);
            if (out) {
              var f1 = child(f, [0, 0, 1.2], 0, 0, 0), f2 = child(f, [0, 0, -1.2], 0, 0, 0);
              cinder(pen, f1, t, i, { step: s, arm: 2.6 }); cinder(pen, f2, t, i + 30, { step: s + 1, arm: 2.6 });
              pen.part(f, 'box', [0, 1.78, 0], [0.2, 0.16, 3.6], HINOKI); pen.part(f, 'box', [0, 2.3 + Math.abs(Math.sin(s * 3.2)) * 0.1, 0], [1.3, 0.9, 1.3], '#22222c', { ry: 0.3 });
            } else { cinder(pen, child(f, [0, 0, 0.9], 0, 0, 0), t, i, { step: s }); cinder(pen, child(f, [0.3, 0, -0.9], 0, 0, 0), t, i + 30, { step: s + 2 }); }
          }
          // the stokers at the fires, throwing it in; the foreman beating time on a saucepan
          fires.forEach(function (p, m) {
            var c = (t * 0.62 + m * 0.33) % 1, th = c < 0.3 ? smooth(c / 0.3) : 1 - smooth((c - 0.3) / 0.4), f = frame(p, Math.PI, 1);
            cinder(pen, f, t, m + 50, { arm: -0.6 - th * 1.9, hop: th * 0.3, step: 0 });
            if (c > 0.24 && c < 0.55) { var v = (c - 0.24) / 0.31; pen.part(frame([p[0], p[1] + 1.8 + Math.sin(v * Math.PI) * 1.4, p[2] - 0.8 - v * 2.6], t * 5, 1), 'box', [0, 0, 0], [0.6, 0.5, 0.6], '#2a2a36'); }
            var fl = 0.85 + 0.25 * Math.sin(t * 13 + m) + (c > 0.5 && c < 0.7 ? 0.5 : 0);
            pen.part(frame([p[0], p[1] + 1.4, p[2] - 3.1], 0, 1), 'cone', [0, 0.6 * fl, 0], [2.2, 2.0 * fl, 0.5], '#ff9a2a', { m: 'neon', a: 0.85 }); pen.part(frame([p[0] + 0.4, p[1] + 1.3, p[2] - 3.0], 0, 1), 'cone', [0, 0.4 * fl, 0], [1.2, 1.4 * fl, 0.5], '#ffe08a', { m: 'neon' });
          });
          var bp = spec.boss_p;
          if (bp) {
            var fb = frame(bp, spec.boss_yaw || 0, 1.25), beat = Math.sin(t * 6.8);
            pen.part(frame(bp, 0, 1), 'box', [0, 0.5, 0], [1.8, 1.0, 1.8], HINOKI, { dec: 'planks' });
            cinder(pen, child(fb, [0, 0.8, 0], 0, 0, 0), t, 77, { arm: -1.1 + beat * 0.5, step: 0 }); pen.part(fb, 'box', [0, 1.5, 0.9], [0.9, 0.3, 0.7], '#c87a3a', { m: 'metal' });
          }
        }
      };
    });

    // ------------------------------------------------ hot things
    Rigs.register('yokai_boiler', function (spec, ctx) {
      var gauges = spec.gauges_path || [], valves = spec.valves_path || [];
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          var on = hour(ctx) === 'on';
          gauges.forEach(function (p, i) {
            var a = Math.sin(t * 0.6 + i * 2) * 0.8 + (on ? Math.sin(t * 22 + i) * 0.5 + 0.6 : 0) + 0.05 * Math.sin(t * 9 + i), f = frame(p, 0, 1);
            pen.part(child(f, [0, 0, 0], 0, 0, -a), 'box', [0, 0.3, 0], [0.1, 0.72, 0.06], '#d8302a'); pen.part(f, 'box', [0, 0, 0.02], [0.2, 0.2, 0.08], INK);
            if (i === 2) { pen.part(f, 'box', [-0.3, -0.34, 0.04], [0.5, 0.16, 0.05], INK, { rz: 0.3 }); pen.part(f, 'box', [0.3, -0.34, 0.04], [0.5, 0.16, 0.05], INK, { rz: -0.3 }); }
          });
          valves.forEach(function (p, i) {
            var c = (t * 0.2 + i * 0.37) % 1, blow = c < 0.22 || on;
            for (var j = 0; blow && j < 6; j++) { var k = (t * 1.6 + j / 6) % 1; puff(pen, [p[0] + k * 1.2, p[1] + k * 2.4, p[2] + 0.6 + k * 2.8], k, 2.4, '#eef6f6', 0.5); }
            pen.part(child(frame(p, 0, 1), [0, 0, 0.3], 0, 0, t * (blow ? 3 : 0.2)), 'torus', [0, 0, 0], [1.3, 0.8, 1.3], '#d8302a', { rx: FLAT });
          });
        }
      };
    });

    Rigs.register('yokai_pot', function (spec, ctx) {
      var vats = spec.vats_path || [], last = 0;
      return {
        radius: 30,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 90) return;
          var p = spec.p, w = spec.w || 8.4, on = hour(ctx) === 'on', r = Math.max(0, Math.sin(t * 1.1)) * Math.abs(Math.sin(t * 17)) * (on ? 1.4 : 0.5);
          var f = child(frame([p[0], p[1] + r, p[2]], 0, 1), [0, 0, 0], Math.sin(t * 15) * 0.03 * r, 0, Math.cos(t * 13) * 0.05 * r);
          pen.part(f, 'cyl', [0, 0.45, 0], [w, 0.9, w], HINOKI, { dec: 'planks', dw: 1 }); [-1.6, 1.6].forEach(function (x) { pen.part(f, 'box', [x, 1.3, 0], [0.8, 0.9, w * 0.8], CEDAR); });
          for (var i = 0; i < 10; i++) { var k = (t * 0.45 + i / 10) % 1, a = i * 2.1; puff(pen, [p[0] + Math.cos(a) * w * (0.46 + k * 0.1), p[1] + k * 4.4, p[2] + Math.sin(a) * w * (0.46 + k * 0.1)], k, 3.2, '#fbfbf4', 0.42); }
          if (on) { var g = frame([p[0], p[1] - 2.4, p[2] + w * 0.47], 0, 1), q = glance(g, pen.eye); eye(pen, g, 1.3, blink(t, 71), q[0], q[1], { lid: '#4a4e58' }); }
          vats.forEach(function (v, j) {
            for (var m = 0; m < 7; m++) { var a2 = t * (j ? -1.1 : 0.9) + m * 0.9; pen.part(child(frame(v, 0, 1), [Math.cos(a2) * (0.5 + (m % 3) * 0.5), 0.14 + 0.06 * Math.sin(t * 5 + m), Math.sin(a2) * (0.5 + (m % 3) * 0.5)], 0, -a2, 0), 'box', [0, 0, 0], [0.18, 0.18, 1.4], '#fbeec0'); }
            for (m = 0; m < 4; m++) { k = (t * 0.4 + m / 4 + j * 0.2) % 1; puff(pen, [v[0], v[1] + k * 4, v[2]], k, 3, '#fbfbf4', 0.4); }
          });
          var n = Math.floor(t * 2.2);
          if (r > 0.3 && n !== last) { last = n; sound(ctx, 'pp_yk_tok', p, 0.25, 26); }
        }
      };
    });

    // ------------------------------------------------ people
    /* Everybody who is staying, working or waiting here: mannequins, each in
       a pose out of ``cast``: [what they are doing, x, y, z, yaw]. */
    function towel(pen, top) { pen.part(top, 'box', [0, 0.1, 0], [1.3, 0.3, 1.0], '#ffffff'); pen.part(top, 'box', [0, 0.28, 0], [0.8, 0.14, 0.8], '#cfe8f0'); }
    function chopsticks(pen, h) { pen.part(h, 'box', [0.05, 0.2, 0.3], [0.06, 0.06, 1.1], CEDAR_DK, { rx: 0.3 }); pen.part(h, 'box', [-0.08, 0.2, 0.3], [0.06, 0.06, 1.1], CEDAR_DK, { rx: 0.26 }); }
    function paperFan(c) { return function (pen, h) { pen.part(h, 'fan', [0, 0.5, 0.1], [1.7, 1.0, 0.1], c); }; }
    function stick(L, c, tip) { return function (pen, h) { pen.part(h, 'box', [0, L / 2 - 0.6, 0.1], [0.12, L, 0.12], c); if (tip) pen.part(h, 'box', [0, L - 0.6, 0.1], tip[0], tip[1]); }; }
    var DO = {
      bow: function (t, i) { var k = smooth(0.5 + 1.1 * Math.sin(t * 0.7 + i)); return { lean: k * 0.75, nod: k * 0.3, la: -k * 0.5, ra: -k * 0.5, kit: [{ k: 'apron', c: '#33479a' }] }; },
      sit: function (t, i) { return Object.assign({ sit: 'ground', seat: 0.1 }, MQ().idle(t, i)); },
      tell: function (t, i) { return { sit: 'ground', seat: 0.1, aimL: [0.9 + Math.sin(t * 1.7) * 0.4, 2.6 + Math.sin(t * 2.3) * 0.4, 1.0], aimR: [-0.8, 2.2 + Math.cos(t * 1.9) * 0.6, 1.1], lean: 0.15 + Math.sin(t * 0.6) * 0.1, turn: Math.sin(t * 0.5) * 0.7, nod: 0.05, kit: [{ k: 'scarf', c: '#e2452a' }] }; },
      gasp: function (t, i) { var k = Math.sin(t * 0.6 + i) > 0.86 ? 1 : 0; return { sit: 'ground', seat: 0.1, aimL: k ? [0.3, 2.7, 0.8] : [0.6, 0.6, 1.4], aimR: k ? [-0.3, 2.7, 0.8] : [-0.6, 0.6, 1.4], lean: k ? -0.15 : 0.08, turn: Math.sin(t * 0.4 + i) * 0.25 }; },
      soak: function (t, i) { return { sit: 'ground', hat: towel, nod: 0.05 + Math.sin(t * 0.5 + i) * 0.06, aimL: [1.8, 1.6 + Math.sin(t * 0.7 + i) * 0.1, 0.5], aimR: [-1.8, 1.6, 0.5], turn: Math.sin(t * 0.3 + i) * 0.4 }; },
      cook: function (t, i) { return { hat: 'bandana', kit: [{ k: 'apron', c: '#f6f0e0' }], aimL: [0.7, 1.1, 1.5], aimR: [-0.5 + Math.cos(t * 2.4) * 0.35, 1.3, 1.45 + Math.sin(t * 2.4) * 0.25], hold: stick(2.6, HINOKI, [[0.6, 0.4, 0.5], HINOKI]), tip: 2.6, lean: 0.12 + Math.sin(t * 2.4) * 0.04, nod: 0.25 }; },
      chop: function (t, i) { var c = Math.abs(Math.sin(t * 7 + i)); return { hat: 'bandana', kit: [{ k: 'apron', c: '#f6f0e0' }], aimL: [0.4, 1.3, 1.5], aimR: [-0.4, 1.45 + c * 0.6, 1.5], hold: function (pen, h) { pen.part(h, 'box', [0, 0.1, 0.4], [0.08, 0.5, 1.0], '#dfe6ee', { m: 'metal' }); }, nod: 0.35, lean: 0.1 }; },
      koto: function (t, i) { return { sit: 'ground', seat: 0.1, aimL: [0.7 + Math.sin(t * 1.3) * 0.4, 0.75 + Math.abs(Math.sin(t * 5)) * 0.12, 1.5], aimR: [-0.6 + Math.sin(t * 1.9) * 0.5, 0.75 + Math.abs(Math.cos(t * 6)) * 0.12, 1.5], nod: 0.3 + Math.sin(t * 1.3) * 0.08, turn: Math.sin(t * 0.7) * 0.15 }; },
      drum: function (t, i) { var a = Math.max(0, Math.sin(t * 4.2 + i)), b = Math.max(0, -Math.sin(t * 4.2 + i)); return { hat: 'bandana', aimL: [0.7, 1.7 + a * 1.4, 1.5 - a * 0.6], aimR: [-0.7, 1.7 + b * 1.4, 1.5 - b * 0.6], hold: stick(1.6, HINOKI), holdL: stick(1.6, HINOKI), spread: 0.25, bob: -0.1, tip: 1.2, tipL: 1.2 }; },
      dance: function (t, i) { var a = Math.sin(t * 1.4 + i * 1.5); return Object.assign(MQ().walk(t * 1.4 + i, 0.18), { aimL: [1.3 + a * 0.3, 2.7 + a * 0.5, 1.0], aimR: [-1.4, 1.9 - a * 0.7, 1.0], turn: a * 0.5, lean: 0.06, sway: a * 0.1, hold: paperFan('#f0c040'), holdL: paperFan('#e2452a') }); },
      feast: function (t, i) { var up = (t * 0.23 + i * 0.37) % 1 < 0.2; return { sit: 'ground', seat: 0.1, aimR: up ? [-0.7, 3.0, 1.1] : [-0.5, 1.0, 1.45], aimL: [0.7, 0.8, 1.4], hold: function (pen, h) { pen.part(h, 'cyl', [0, 0.1, 0.1], [0.44, 0.34, 0.44], i % 2 ? '#f6f4ee' : '#33479a'); }, turn: Math.sin(t * 0.6 + i * 2) * 0.7, nod: up ? -0.25 : 0.1 }; },
      think: function (t, i) { var mv = (t * 0.07 + i * 0.5) % 1 < 0.12; return { sit: 'ground', seat: 0.1, aimR: mv ? [-0.2, 0.7, 1.8] : [-0.2, 2.5, 0.9], aimL: [0.6, 0.6, 1.3], nod: 0.35, lean: 0.12 }; },
      doze: function (t, i) { return { sit: 'ground', seat: 0.1, nod: 0.5 + Math.sin(t * 0.9 + i) * 0.1, lean: 0.12, aimL: [0.5, 0.6, 1.3], aimR: [-0.5, 0.6, 1.3], tilt: 0.2 }; },
      wait: function (t, i) { return { sit: 'chair', seat: 1.5, hat: 'bowler', nod: 0.42 + Math.sin(t * 0.8) * 0.08, tilt: 0.24, aimL: [0.4, 0.5, 1.4], aimR: [-0.4, 0.5, 1.4], kit: ['tie'] }; },
      noodles: function (t, i) { var k = (t * 0.5 + i * 0.4) % 1, up = k < 0.5 ? smooth(k * 2) : 1 - smooth(k * 2 - 1); return { sit: 'chair', seat: 1.8, aimR: [-0.3, 1.3 + up * 1.2, 1.35 - up * 0.3], aimL: [0.5, 1.2, 1.4], hold: chopsticks, lean: 0.25 - up * 0.1, nod: 0.3 - up * 0.2, hat: i % 3 === 1 ? 'flatcap' : undefined }; },
      paint: function (t, i) { return { aimR: [-0.5 + Math.sin(t * 1.2) * 0.4, 1.9 + Math.cos(t * 0.9) * 0.5, 1.5], aimL: [0.7, 1.4, 1.2], hold: stick(1.8, BAMBOO_, [[0.24, 0.5, 0.24], INK]), tip: 0.6, kit: [{ k: 'apron', c: '#6a7a9a' }], nod: 0.05, turn: Math.sin(t * 0.5) * 0.2 }; },
      rake: function (t, i) { var a = Math.sin(t * 0.9); return { hat: 'sunhat', aimR: [-0.5, 1.5, 1.4 + a * 0.3], aimL: [0.4, 1.0, 1.4 + a * 0.3], hold: function (pen, h) { pen.part(h, 'box', [0, -0.4, 1.4], [0.14, 0.14, 5.0], HINOKI, { rx: 0.5 }); pen.part(h, 'box', [0, -1.7, 3.6], [2.0, 0.24, 0.2], CEDAR_DK); }, lean: 0.12, nod: 0.3 }; },
      tea: function (t, i) { return { sit: 'ground', seat: 0.1, aimR: [-0.3 + Math.cos(t * 6) * 0.12, 1.0, 1.5 + Math.sin(t * 6) * 0.12], aimL: [0.4, 1.0, 1.5], nod: 0.36, lean: 0.12, kit: [{ k: 'scarf', c: '#4f9a44' }] }; },
      puller: function (t, i) { return { sit: 'ground', seat: 0.1, hat: 'sunhat', nod: 0.3 + Math.sin(t * 0.8) * 0.06, aimL: [0.6, 1.5, 1.0], aimR: [-0.6 + Math.sin(t * 4) * 0.2, 2.5, 1.0], hold: paperFan('#fdf6e6') }; },
      launch: function (t, i) { var k = smooth(0.5 + Math.sin(t * 0.5 + i)); return { lean: 0.3 + k * 0.45, aimL: [0.5, 0.9, 1.6], aimR: [-0.5, 0.9, 1.6], lk: 0.5 * k, rk: 0.5 * k, ll: -0.4 * k, rl: -0.4 * k, bob: -0.3 * k, hold: function (pen, h) { pen.part(h, 'box', [0.5, 0.5, 0.2], [1.1, 1.2, 1.1], '#ffb04a', { m: 'neon', dec: 'yk_shoji', dw: 1 }); } }; },
      gaze: function (t, i) { return Object.assign(MQ().idle(t, i), { nod: -0.22, turn: Math.sin(t * 0.2 + i) * 0.3 }); },
      snore: function () { return null; }
    };
    var BAMBOO_ = '#74b04a';
    Rigs.register('yokai_people', function (spec, ctx) {
      var cast = spec.cast || [], strum = 0;
      return {
        radius: spec.reach || 26,
        draw: function (pen, t) {
          if (pen.away(spec.p) > (spec.far || 110) || !MQ()) return;
          cast.forEach(function (c, i) {
            var p = [spec.p[0] + c[1], spec.p[1] + c[2], spec.p[2] + c[3]], f = frame(p, c[4] || 0, 1);
            if (c[0] === 'snore') {                             // somebody asleep under a quilt: a head on a pillow, a hill that goes up and down
              var br = Math.sin(t * 1.1 + i * 2);
              pen.part(f, 'rbox', [0, 0.95 + br * 0.06, 0.8], [2.5, 1.0 + br * 0.14, 4.6], ['#33479a', '#c83a5a', '#2a9a94'][i % 3], { dec: 'yk_asanoha', dw: 1 }); pen.part(f, 'rhead', [0, 1.15, -2.7], [1.4, 1.2, 1.4], '#e8d9b8');
              if (br > 0.2) pen.part(frame([p[0] + 1.2, p[1] + 1.8 + br * 1.2, p[2]], 0, br), 'sph', [0, 0, 0], [0.5, 0.5, 0.5], '#cfe8ff', { a: 0.4 });
              return;
            }
            var o = DO[c[0]] ? DO[c[0]](t, i) : MQ().idle(t, i);
            o.t = t;
            var q = nearest(ctx, p, 7, 5);
            if (q && !o.hold) o.turn = clamp(wrap(facing(p, q.p) - (c[4] || 0)), -1.1, 1.1);
            person(pen, f, o);
          });
          if (spec.music && t - strum > 7) { strum = t; sound(ctx, spec.music, spec.p, 0.5, 46); }
        }
      };
    });

    // ------------------------------------------------ the small parade
    /* A dozen things that are not supposed to be able to walk, walking: over
       the covered bridge while the hour lasts, and along the ridge now and
       then when they think nobody is looking. */
    function marcher(pen, f, t, i) {
      var st = t * 7 + i * 1.3, hop = Math.abs(Math.sin(st)) * 0.24, g = child(f, [0, hop, 0], 0, 0, Math.sin(st) * 0.08);
      [-0.24, 0.24].forEach(function (x, n) { pen.part(g, 'box', [x, 0.24 - hop * 0.6, Math.sin(st + n * Math.PI) * 0.26], [0.18, 0.55, 0.2], '#e8c8a0'); pen.part(g, 'box', [x, 0.0 - hop * 0.4, Math.sin(st + n * Math.PI) * 0.26 + 0.08], [0.26, 0.1, 0.42], CEDAR_DK); });
      var k = i % 6, e = [0, 1.2, 0.5], b = child(g, [0, 0.5, 0], 0, 0, 0);
      if (k === 0) { pen.part(b, 'cask', [0, 0.95, 0], [1.4, 1.7, 1.4], '#ff8a3a', { m: 'neon', dec: 'yk_ribs', dw: 1 }); pen.part(b, 'cyl', [0, 1.85, 0], [0.7, 0.2, 0.7], INK); e = [0, 1.0, 0.68]; }
      else if (k === 1) { pen.part(b, 'sph', [0, 0.7, 0], [1.6, 1.3, 1.6], '#33363f', { m: 'metal' }); pen.part(b, 'box', [0, 1.75, 0], [1.3, 0.14, 0.14], '#33363f'); [-0.6, 0.6].forEach(function (x) { pen.part(b, 'box', [x, 1.4, 0], [0.12, 0.7, 0.14], '#33363f'); }); pen.part(b, 'box', [0.8, 0.8, 0], [0.4, 0.22, 0.22], '#33363f'); e = [0, 0.8, 0.76]; }
      else if (k === 2) { pen.part(b, 'cone', [0, 1.5, 0], [1.9, 2.1, 1.9], VERM, { dec: 'yk_wagasa', dw: 1 }); pen.part(b, 'cyl', [0, 0.3, 0], [0.2, 0.8, 0.2], HINOKI); e = [0, 1.2, 0.62]; }
      else if (k === 3) { pen.part(b, 'box', [0, 0.8, 0], [1.1, 1.5, 0.3], '#d8b868', { dec: 'straw', dw: 1 }); pen.part(b, 'box', [0, 1.0, 0.18], [1.2, 0.24, 0.1], VERM); e = [0, 0.6, 0.18]; }
      else if (k === 4) { pen.part(b, 'box', [0, 0.9, 0], [1.3, 1.6, 1.0], '#8a5a38', { dec: 'yk_drawers' }); e = [0, 1.3, 0.54]; }
      else { pen.part(b, 'cyl', [0, 0.8, 0], [0.8, 1.5, 0.8], '#f6f4ee'); pen.part(b, 'cyl', [0, 1.7, 0], [0.3, 0.5, 0.3], '#f6f4ee'); pen.part(b, 'cyl', [0, 0.7, 0], [0.84, 0.3, 0.84], INDIGO); e = [0, 1.05, 0.38]; }
      eye(pen, child(b, e, 0, 0, 0), 0.3, blink(t, i + 90), Math.sin(t + i) * 0.6, 0, { plain: true, lid: '#a05a40' });
      if (i % 3 === 0) { pen.part(b, 'box', [0.95, 1.2, 0.3], [0.08, 2.4, 0.08], HINOKI); pen.part(b, 'box', [0.95, 2.2, 0.55], [0.5, 0.6, 0.5], '#ffb04a', { m: 'neon' }); }
    }
    Rigs.register('yokai_parade', function (spec, ctx) {
      var path = spec.route_path, n = spec.n || 12, began = 0, was = 'idle', L = 0;
      for (var i = 0; i + 1 < path.length; i++) L += Math.hypot(path[i + 1][0] - path[i][0], path[i + 1][2] - path[i][2]);
      return {
        radius: spec.reach || 80,
        at: along(path, 0.5),
        update: function (dt, t) { var h = hour(ctx); if (h === 'on' && was !== 'on') began = t; was = h; },
        draw: function (pen, t) {
          var s0;
          if (spec.every) { s0 = (t % spec.every) * (spec.v || 4) - 4; if (s0 > L + n * 2.8 || (nearest(ctx, along(path, 0.5), 30, 20))) return; } else { if (was !== 'on') return; s0 = (t - began) * (spec.v || 4.6); }
          for (var i = 0; i < n; i++) {
            var s = s0 - i * 2.6;
            if (s < 0 || s > L) continue;
            var p = along(path, s / L), q = along(path, Math.min(1, s / L + 0.01)), edge = Math.min(1, s / 3, (L - s) / 3);
            if (pen.away(p) < 180) marcher(pen, frame(p, facing(p, q), edge * (0.9 + (i % 4) * 0.12)), t, i);
          }
        }
      };
    });

    // ------------------------------------------------ odds and ends
    Rigs.register('yokai_room100', function (spec) {
      var names = ['100', '99', '101', '100', '99 1/2', '100', '?', '100', 'NOT 100'];
      return {
        radius: 10,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 60) return;
          var T0 = 6, k = (t % T0) / T0, n = Math.floor(t / T0) % names.length, flip = k > 0.93 ? (k - 0.93) / 0.07 * Math.PI : 0;
          var f = child(frame(spec.p, spec.yaw || 0, 1), [0, 0, 0.1], flip, 0, 0);
          pen.part(f, 'box', [0, 0, 0], [3.4, 1.7, 0.14], GOLD, { m: 'metal', dec: 't~' + names[n] + '~#3a1a12~#ffd66a~2.00' });
        }
      };
    });
    Rigs.register('yokai_phone', function (spec) {
      var says = ['WHY?', 'ARE WE OLD YET?', 'BUZZ', 'WHAT IS A STAIR?', 'I AM AT 100%'];
      return {
        radius: 10,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 50) return;
          var n = Math.floor(t / 5), k = (t % 5) / 5, buzz = n % says.length === 2 ? Math.sin(t * 50) * 0.04 : 0, up = Math.min(1, k * 8, (1 - k) * 8);
          var f = frame([spec.p[0] + buzz, spec.p[1], spec.p[2]], 0, up);
          if (up > 0.05) { pen.part(f, 'box', [0, 1.9, 0], [3.4, 1.0, 0.1], '#ffffff', { dec: 't~' + says[n % says.length] + '~#ffffff~#1b2a35~3.40' }); pen.part(f, 'box', [0, 1.3, 0], [0.3, 0.3, 0.1], '#ffffff', { rz: 0.78 }); }
        }
      };
    });
    Rigs.register('yokai_stars', function (spec) {
      var n = spec.n || 170, R = 700, list = [];
      for (var i = 0; i < n; i++) {
        var a = hash(i * 1.3) * TAU, e = 0.16 + Math.pow(hash(i * 2.7), 1.4) * 1.2, band = i % 3 === 0;
        if (band) { a = hash(i * 1.3) * 2.4 + 2.4; e = 0.3 + (a - 2.4) * 0.3 + (hash(i * 9) - 0.5) * 0.24; }
        list.push([Math.sin(a) * Math.cos(e) * R, Math.sin(e) * R, Math.cos(a) * Math.cos(e) * R, 1.2 + hash(i * 5) * 1.9, ['#ffffff', '#ffe8c0', '#cfe4ff'][i % 3]]);
      }
      return {
        radius: 6000,
        draw: function (pen, t) {
          var e = pen.eye || [0, 0, 0];
          for (var i = 0; i < n; i++) { var s = list[i], w = s[3] * (0.75 + 0.35 * Math.sin(t * 1.4 + i * 2)); pen.part(frame([e[0] + s[0], e[1] * 0.4 + s[1], e[2] + s[2]], i, 1), 'box', [0, 0, 0], [w, w, w], s[4], { m: 'neon' }); }
        }
      };
    });
    /* A fox's wedding: rain out of a clear sky, half a minute of it, now and then. */
    Rigs.register('yokai_foxrain', function (spec, ctx) {
      var rain = Rigs.has('pp_weather') ? Rigs.build({ markers: { extra: { rigs: [{ kind: 'pp_weather', weather: 'drizzle', p: spec.p, wind: [0.5, 0.3] }] } } }, ctx)[0] : null;
      function falling(t) { return t % 236 < 27; }
      return {
        radius: 1e6,
        update: function (dt, t) { if (rain && falling(t)) rain.update(dt, t, ctx); },
        draw: function (pen, t) { if (rain && falling(t)) rain.draw(pen, t, ctx); }
      };
    });
  }

  // ============================================ the Hour of the Old Things
  /* The client's half of it: everything real opens an eye (the live props hop
     as well, and hop from place to place as the rules move them), and so does
     every hider that has pressed E.  A hider that has not has no eye, and
     that is all there is to see. */
  var PPT = global.PPTwists;
  if (PPT && Rigs) {
    /* Where a thing's eye goes, in its own space (front to +z): x, y, z, how
       big.  Anything not named here gets one worked out from its parts. */
    var SPOT = {
      umbrella: [0, 3.5, 0.98, 0.42], umbrella_blue: [0, 3.5, 0.98, 0.42], chochin: [0, 1.5, 1.02, 0.44], andon: [0, 1.6, 0.66, 0.36], kite: [0, 2.3, 0.1, 0.5], crane: [0, 1.72, 1.32, 0.16],
      scrolls: [0, 0.95, 0.88, 0.26], kettle: [0, 0.86, 0.82, 0.34], rice_pot: [0, 0.75, 0.97, 0.34], sake_set: [-0.35, 0.9, 0.42, 0.24], sake_barrel: [0, 1.3, 1.18, 0.5], bento_tower: [0, 0.95, 1.0, 0.34], ladle_rack: [0, 0.85, 0.36, 0.22],
      rice_bale: [0, 1.05, 0.98, 0.46], mortar: [0, 1.2, 1.18, 0.42], tubs: [0, 1.5, 0.78, 0.34], geta_rack: [0, 1.5, 0.66, 0.34], sandals: [-0.5, 0.56, 0.5, 0.2], folding_screen: [0, 3.1, -0.2, 0.42], futon_pile: [0, 1.6, 1.24, 0.4],
      cushions: [0, 1.2, 1.1, 0.34], koto: [0, 0.72, 0.58, 0.18], shamisen: [0, 0.95, 0.36, 0.38], taiko: [0, 2.1, 1.1, 0.62], daruma: [0.27, 1.34, 0.92, 0.22], kokeshi: [0, 2.16, 0.72, 0.26], lucky_cat: [-0.3, 2.08, 0.66, 0.2], bonsai: [0, 0.36, 0.64, 0.2],
      hibachi: [0, 0.9, 1.18, 0.36], tea_chest: [0, 1.5, 0.98, 0.26], step_chest: [1.12, 3.5, 0.84, 0.34], mirror_stand: [0, 2.9, -0.1, 0.5], fan_stand: [0, 1.2, 0.12, 0.34], mask_stand: [-0.28, 3.06, 0.5, 0.2], go_board: [0, 0.9, 1.12, 0.24],
      stone_lantern: [0, 2.96, 0.58, 0.36], broom: [0, 1.3, 0.36, 0.3], chime_stand: [0, 2.0, 0.06, 0.24], carp_streamer: [0, 3.9, 0.98, 0.3], tanuki: [0.36, 2.64, 0.74, 0.26], fox_statue: [0, 2.9, 0.72, 0.24]
    };
    var spots = {}, awake = {}, woke = {}, tells = [], trail = {}, steps = {}, beat = -1, began = 0, nextSay = 0, lastTok = 0;
    function bare(k) { return String(k || '').replace(/^yokai_/, ''); }
    function spotOf(api, k) {
      if (spots[k]) return spots[k];
      if (SPOT[bare(k)]) return (spots[k] = SPOT[bare(k)]);
      var kind = api.kind(k), best = null, top = -1e9;
      if (!kind) return [0, 1, 0.5, 0.3];
      kind.parts.forEach(function (p) {
        var w = p.s[0], h = p.s[1], round = p.t !== 'box' && p.t !== 'rbox';
        if (w * h < 0.1 || Math.abs(p.p[0]) > kind.size[0] * 0.3) return;
        var score = Math.min(w, 1.4) * Math.min(h, 1.4) + (p.p[2] + p.s[2] / 2) / kind.size[2] * 1.2 - Math.abs(p.p[1] - kind.size[1] * 0.62) / kind.size[1] * 1.6;
        if (score > top) { top = score; best = [p.p[0], p.p[1] + (round ? 0 : h * 0.12), p.p[2] + p.s[2] / 2 + 0.03, Math.max(0.15, Math.min(0.5, Math.min(w, h) * 0.34))]; }
      });
      return (spots[k] = best || [0, kind.size[1] * 0.6, kind.size[2] / 2, 0.3]);
    }
    function seedOf(id) { var s = 0, str = String(id); for (var i = 0; i < str.length; i++) s = (s * 31 + str.charCodeAt(i)) % 9973; return s; }

    /* One eye and, now and then, a tongue, on a thing of kind ``k`` standing at
       ``p`` turned ``yaw``; given to ``put`` part by part, in the world. */
    function face(api, put, k, p, yaw, t, seed, open, look, near) {
      var s = spotOf(api, k), f = child(frame(p, yaw, 1), [s[0], s[1], s[2]], 0, 0, 0), r = s[3], g = look || [Math.sin(t * 0.7 + seed) * 0.7, Math.sin(t * 0.43 + seed * 2) * 0.3], h = Math.max(0.05, open);
      function disc(x, y, z, w, hh, c, m) {
        var q = point(f, [x, y, z]), e = Rigs.euler(Rigs.mul(f.r, Rigs.rot(FLAT, 0, 0)));
        put({ t: 'cyl', p: q, s: [w, 0.05, hh], c: c, r: e, m: m });
      }
      disc(0, 0, 0, r * 2.3, r * 2.3, '#3a2420');
      disc(0, 0, 0.03, r * 2.0, r * 2.0 * h, open > 0.1 ? '#fffaf0' : '#8a5a48', open > 0.1 ? 'neon' : undefined);
      if (open > 0.14) {
        disc(g[0] * r * 0.42, Rigs.clamp(g[1] * r * 0.4, -r * h * 0.5, r * h * 0.5), 0.06, r * 0.98, Math.min(r * 0.98, r * 1.7 * h), INK);
        if (near) disc(g[0] * r * 0.42 + r * 0.16, Rigs.clamp(g[1] * r * 0.4, -r * h * 0.5, r * h * 0.5) + r * 0.2 * h, 0.09, r * 0.28, r * 0.28 * h, '#ffffff', 'neon');
      }
      var lick = (t * 0.31 + hash(seed) * 5) % 1;
      if (near && open > 0.5 && lick < 0.3) {                   // manners are for people
        var L = Math.sin(lick / 0.3 * Math.PI) * r * 2.6, tq = child(f, [0, -r * 1.25, 0.06], 0.25 + 0.12 * Math.sin(t * 9), 0, 0), c = point(tq, [0, -L / 2, 0.06]), e2 = Rigs.euler(tq.r);
        put({ t: 'box', p: c, s: [r * 0.72, L, 0.08], c: '#f0607a', r: e2 });
      }
    }
    /* How wide an eye is at ``t``: none of them opens at quite the same time. */
    function openness(since, seed, t) {
      var k = (t - since - hash(seed * 1.7) * 2.4) / 0.35;
      return clamp(k, 0, 1) * blink(t, seed);
    }
    /* A hop on the spot: height and lean, in its own time. */
    function hopping(t, seed, big) {
      var T0 = 1.5 + hash(seed) * 1.7, k = ((t + hash(seed * 3) * 9) % T0) / T0;
      if (k > 0.34) return { y: 0, lean: Math.sin(t * 2 + seed) * 0.02, roll: Math.sin(t * 1.6 + seed) * 0.03, down: k < 0.38 };
      var u = k / 0.34;
      return { y: Math.sin(u * Math.PI) * big, lean: Math.sin(u * TAU) * 0.1, roll: Math.sin(u * Math.PI) * (hash(seed * 5) - 0.5) * 0.24, down: false };
    }
    function leg(put, p, lift) {                                // and one leg, in one clog, to do it with
      if (lift < 0.12) return;
      put({ t: 'box', p: [p[0], p[1] + lift / 2 + 0.06, p[2]], s: [0.24, lift, 0.24], c: '#f0cda4' });
      put({ t: 'box', p: [p[0], p[1] + 0.13, p[2] + 0.06], s: [0.5, 0.12, 0.72], c: CEDAR });
      put({ t: 'box', p: [p[0], p[1] + 0.04, p[2] + 0.2], s: [0.5, 0.08, 0.12], c: CEDAR_DK });
      put({ t: 'box', p: [p[0], p[1] + 0.04, p[2] - 0.12], s: [0.5, 0.08, 0.12], c: CEDAR_DK });
    }
    function bigness(api, k) { var kd = api.kind(k), h = kd ? kd.size[1] : 2, w = kd ? kd.size[0] : 2; return h * w > 9 ? 0.32 : h > 3.4 ? 0.5 : 0.8; }
    function zed(pen, p, yaw, s, a) {
      var f = frame(p, yaw, s);
      pen.part(f, 'box', [0, 0.5, 0], [0.9, 0.2, 0.16], '#ffffff', { m: 'neon', a: a }); pen.part(f, 'box', [0, -0.5, 0], [0.9, 0.2, 0.16], '#ffffff', { m: 'neon', a: a }); pen.part(f, 'box', [0, 0, 0], [0.2, 1.15, 0.16], '#ffffff', { m: 'neon', a: a, rz: -0.66 });
    }

    PPT.register('hundred', {
      reset: function () { awake = {}; woke = {}; tells = []; trail = {}; beat = -1; began = 0; },
      warn: function () {
        beat = -1;
        this.banner('THE DRUM!', 'Everything old in the house is about to have a birthday', 'area', 2600);
      },
      on: function () {
        began = this.now(); awake = {}; woke = {}; tells = [];
        this.play('pp_yk_hour', null, 1);
        if (this.amHider()) this.banner('THE HOUR OF THE OLD THINGS', 'Press E: open your eye with them!', 'bad', 2800);
        else this.banner('THE HOUR OF THE OLD THINGS', 'Everything has an eye open. What is still asleep?', 'good', 2800);
      },
      off: function () { awake = {}; tells = []; this.play('pp_yk_dawn', null, 0.8); this.say('The hour is over. Everything goes back to being furniture.'); },
      snapshot: function (data) {
        var now = {}, t = this.now();
        ((data && data.a) || []).forEach(function (id) { now[id] = 1; if (!woke[id]) woke[id] = t; });
        awake = now;
      },
      messages: {
        wink: function (msg) { woke[msg.id] = this.now(); this.play('pp_yk_blink', msg.p, msg.late ? 1 : 0.45); },
        snore: function (msg) { this.play('pp_yk_snore', msg.p, 1); },
        bowed: function (msg) { this.play('pp_yk_bow', msg.p, 0.8); },
        glance: function (msg) {
          var what = this.kindName(msg.k);
          if (msg.none) this.say('The ' + what.toLowerCase() + ' does not stir. It is fast asleep.', 'good');
          else if (msg.shrug) this.say('The ' + what.toLowerCase() + ' has not seen anybody.');
          else {
            this.say('The ' + what.toLowerCase() + ' glances that way' + (msg.up > 0 ? ', and up.' : msg.up < 0 ? ', and down.' : '.'), 'good');
            tells.push({ p: msg.p, a: msg.a, up: msg.up || 0, i: msg.i, id: msg.id, t: this.now() });
          }
        }
      },
      sky: function (tw) {
        if (tw.phase === 'on') return { top: '#3a1c66', horizon: '#d47a4e', tint: '#ffb45e', clouds: 0.5 };
        if (tw.phase === 'warn') return { top: '#2a1e6a', horizon: '#8a7a8e', tint: '#ffc878', clouds: 0.45 };
        return null;
      },
      ambient: function (tw) { return tw.phase === 'on' ? '#d89a6a' : null; },
      veil: function () {
        if (this.phase() !== 'warn') return null;
        var left = this.left(), n = Math.min(6, Math.floor(6 - left) + 1), k = 1 - (left - Math.floor(left)), a = Math.max(0, 1 - Math.abs(k) * 1.1);
        if (n !== beat) { beat = n; this.play('pp_yk_drum', null, 0.8); }
        return { bg: 'radial-gradient(ellipse at 50% 50%, rgba(255,140,40,0) 55%, rgba(255,120,30,' + (0.1 + 0.28 * a).toFixed(2) + ') 100%)', a: 1,
                 html: '<div style="position:absolute;left:0;right:0;top:17%;text-align:center;font:900 92px Georgia,serif;color:#ffe2a8;text-shadow:0 4px 0 #6a1e10,0 0 30px rgba(255,120,30,.9);opacity:' +
                   (0.25 + 0.75 * a).toFixed(2) + '">' + (94 + n) + '</div>' };
      },
      hud: function (st) {
        var mine = this.me(), ph = this.phase();
        if (ph === 'warn') return 'the drum is beating -- <b>' + (this.amHider() ? 'get ready to open an eye (E)' : 'everything is about to wake') + '</b>';
        if (ph !== 'on') return this.amHider() ? 'when the drum beats, open your eye with the old things' : 'the old things wake when the drum beats';
        if (this.amHider()) return mine.eye ? '<b>ONE EYE OPEN</b> hop along, slowly' : '<b>OPEN YOUR EYE! (E)</b> ' + (mine.nap ? mine.nap + 's' : 'you are the only thing asleep');
        var n = (st && st.asleep) || 0;
        return '<b>' + (n ? n + (n === 1 ? ' thing is' : ' things are') + ' still asleep' : 'everything is awake') + '</b>' + (mine.bow ? '' : ' &bull; bow to an old thing (E)');
      },
      reveal: 'You are the only thing asleep in the room, and somebody has noticed!',
      mark: function (renderer, pos, size, top, time) {
        var pen = this.pen(renderer), e = this.eye(), yaw = facing(pos, e);
        for (var i = 0; i < 3; i++) { var k = (time * 0.5 + i / 3) % 1; zed(pen, [pos[0] + Math.cos(yaw) * (0.3 + k * 1.5), top - 0.4 + k * 3.4, pos[2] - Math.sin(yaw) * (0.3 + k * 1.5)], yaw, 0.5 + k * 1.0, Math.min(1, (1 - k) * 2)); }
      },
      /* The live props: hopping on the spot, and hopping over from wherever
         they stood when the rules stood them somewhere else. */
      prop: function (d, time) {
        var r = trail[d.i], t = this.now(), on = this.phase() === 'on';
        if (!r) r = trail[d.i] = { p: d.p.slice(), from: null, at: -9 };
        if (Math.hypot(d.p[0] - r.p[0], d.p[2] - r.p[2]) > 0.05 || Math.abs(d.p[1] - r.p[1]) > 0.05) {
          r.from = Math.hypot(d.p[0] - r.p[0], d.p[2] - r.p[2]) < 12 ? r.p : null; r.p = d.p.slice(); r.at = t;
        }
        var u = (t - r.at) / 0.55, out = null;
        if (r.from && u < 1) { var v = smooth(u); out = { x: (r.from[0] - d.p[0]) * (1 - v), y: Math.sin(clamp(u, 0, 1) * Math.PI) * 1.1 + (r.from[1] - d.p[1]) * (1 - v), z: (r.from[2] - d.p[2]) * (1 - v), lean: Math.sin(u * TAU) * 0.12, roll: 0 }; r.hop = out; return out; }
        if (!on || openness(began, d.i, t) < 0.5) { r.hop = null; return null; }
        out = hopping(time, d.i, bigness(this, d.k)); out.x = 0; out.z = 0; r.hop = out;
        return out;
      },
      /* Hiders with an eye open look like everything else; the rest do not. */
      pose: function (id, parts, pos, hider) {
        if (!hider || !awake[id] || this.phase() !== 'on') return parts;
        var d = this.dis()[id], t = this.now(), self = this;
        if (!d) return parts;
        var k = d[0], yaw = (d[1] || 0) * FLAT, seed = seedOf(id) + 300, by = d[2] || 1, mover = this.client.players[id], v = this.isMe(id) ? this.client.local.vel : null;
        var going = v ? Math.hypot(v[0], v[2]) > 1 : !!mover && (mover.anim === 'walk' || mover.anim === 'run');
        var up = going ? Math.abs(Math.sin(t * 6.4 + seed)) * 0.75 : hash(Math.floor(t / 2.4) + seed) > 0.55 ? hopping(t, seed, bigness(this, k) * 0.8).y : 0;
        var step = Math.floor((t * 6.4 + seed) / Math.PI), out = parts;
        if (going && step !== steps[id] && this.near(pos, 24)) this.play('pp_yk_tok', pos, 0.35);          // (it knocks like the rest of them)
        steps[id] = step;
        if (up > 0.01) out = parts.map(function (p) { var c = {}; for (var n in p) c[n] = p[n]; c.p = [p.p[0], p.p[1] + up, p.p[2]]; return c; });
        else out = parts.slice();
        if (by === 1) face(self, function (p) { out.push(p); }, k, [pos[0], pos[1] + up, pos[2]], yaw, t, seed, openness((woke[id] || t) - hash(seed * 1.7) * 2.4, seed, t), null, this.near(pos, 30));
        leg(function (p) { out.push(p); }, pos, up);
        return out;
      },
      draw: function (renderer, dt, time) {
        var self = this, t = this.now(), e = this.eye(), put = function (p) { renderer.push(p); };
        if (this.phase() === 'on') {
          // every real thing near enough to see, nearest first if there are too many
          var near = [], all = this.decor();
          for (var i = 0; i < all.length; i++) {
            var d = all[i], dx = d.p[0] - e[0], dy = d.p[1] - e[1], dz = d.p[2] - e[2], dd = Math.hypot(dx, dz);
            if (d.held || dd > 62 || Math.abs(dy) > 16) continue;
            near.push([dd + Math.abs(dy), d]);
          }
          if (near.length > 110) { near.sort(function (a, b) { return a[0] - b[0]; }); near.length = 110; }
          near.forEach(function (n) {
            var d = n[1], r = trail[d.i], h = d.live && r ? r.hop : null, p = h ? [d.p[0] + (h.x || 0), d.p[1] + (h.y || 0), d.p[2] + (h.z || 0)] : d.p, told = null;
            tells.forEach(function (q) { if (q.i === d.i && t - q.t < 4) told = q; });
            var yaw = (d.q || 0) * FLAT, look = told ? [clamp(Math.sin(told.a - yaw) * 1.2, -1, 1), told.up * 0.6] : n[0] < 11 ? glance(frame([d.p[0], d.p[1] + 1, d.p[2]], yaw, 1), e) : null;
            face(self, put, d.k, p, yaw, t, d.i, openness(began, d.i, t), look, n[0] < 26);
            if (h) { leg(put, [p[0], d.p[1], p[2]], h.y || 0); if (h.down && n[0] < 24 && t - lastTok > 0.16) { lastTok = t; self.play('pp_yk_tok', d.p, 0.35); } }
          });
          if (t > nextSay && near.length) { nextSay = t + 2.2 + hash(Math.floor(t)) * 2.5; self.play('pp_yk_whisper', near[Math.floor(hash(t) * near.length)][1].p, 0.6); }
        }
        // where an old thing looked when it was bowed to: strokes of a brush, going that way
        tells = tells.filter(function (q) { return t - q.t < 4.2; });
        if (tells.length) {
          var pen = this.pen(renderer);
          tells.forEach(function (q) {
            var age = t - q.t;
            for (var k = 0; k < 7; k++) {
              var on = clamp((age - k * 0.1) * 5, 0, 1) * clamp((4.2 - age) * 1.4, 0, 1), s = 2.2 + k * 1.5;
              if (on <= 0) continue;
              var f = frame([q.p[0] + Math.sin(q.a) * s, q.p[1] + 2.2 + q.up * k * 0.5 + Math.sin(age * 4 - k) * 0.12, q.p[2] + Math.cos(q.a) * s], q.a, 1);
              pen.part(f, 'box', [0, 0, 0], [0.34 - k * 0.02, 0.34 - k * 0.02, 1.0], k % 2 ? '#ffe2a0' : '#ff9a3a', { m: 'neon', a: on });
              if (k === 6) [-1, 1].forEach(function (w) { pen.part(child(f, [w * 0.34, 0, 0.3], 0, w * -0.8, 0), 'box', [0, 0, 0], [0.26, 0.26, 1.0], '#ff9a3a', { m: 'neon', a: on }); });
            }
          });
        }
      }
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, seg = K.seg;
    Intro.register('pp_yokai', {
      name: NAME, tagline: 'Ninety-seven. Ninety-eight. Ninety-nine.', accent: ACCENT,
      cues: [[0.8, 'pp_yk_drum', 0.7], [1.6, 'pp_yk_drum', 0.8], [2.4, 'pp_yk_drum', 1.0], [3.3, 'pp_yk_hour', 0.8]], shakes: [[2.4, 4, 0.3]], tagY: 700, tagAt: 3.9,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        ctx.fillStyle = '#f4ead4'; ctx.fillRect(0, 0, VW, VH);
        var k = K.outCubic(seg(t, 0.2, 2.4)), blinked = seg(t, 2.5, 2.8);
        ctx.strokeStyle = '#1e1c26'; ctx.lineWidth = 22; ctx.lineCap = 'round';
        ctx.beginPath(); ctx.ellipse(VW / 2, 430, 230, 190, 0, -Math.PI / 2, -Math.PI / 2 + k * Math.PI * 2); ctx.stroke();
        if (k > 0.8) { ctx.beginPath(); ctx.arc(VW / 2, 240, 150, Math.PI, Math.PI * 2); ctx.stroke(); ctx.beginPath(); ctx.moveTo(VW / 2 + 220, 400); ctx.lineTo(VW / 2 + 320, 340); ctx.stroke(); }
        if (blinked > 0) {
          ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.ellipse(VW / 2, 430, 90, 90 * blinked, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
          ctx.fillStyle = '#1e1c26'; ctx.beginPath(); ctx.arc(VW / 2 + Math.sin(t * 3) * 24, 430, 40 * blinked, 0, Math.PI * 2); ctx.fill();
        }
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || NAME).toUpperCase(), k = K.outBack(seg(t, 3.3, 3.8), 1.4);
        if (k <= 0) return;
        ctx.save(); ctx.translate(VW / 2, 130); ctx.scale(k, k);
        var size = K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 88, 1180, 0.04);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#e2452a'; ctx.fillText(name, 0, 0);
        ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pp_yokai', {
      sky: { top: '#15206a', horizon: '#4f8ca6', sun: [0.42, 0.44, 0.79], clouds: 0.3, tint: '#ffe6bc' },
      camera: [[10, 6, 17], [0, 4, 0], 46],
      build: function (parts, k) {
        k.box([0, -0.3, 0], [90, 0.6, 70], '#4f9a44'); k.box([0, 6, -9], [26, 12, 8], '#f4ead4'); k.box([0, 12.8, -9], [32, 1.6, 13], '#2f4384'); k.box([0, 14.2, -9], [24, 1.4, 8], '#2f4384');
        [-7.5, 7.5].forEach(function (x) { k.attach(x, 0, -4.8, 0, [{ t: 'cyl', p: [0, 8, 0], s: [5, 0.3, 5], c: '#fffaf0', r: [Math.PI / 2, 0, 0], m: 'neon' }, { t: 'cyl', p: [0.5, 8, 0.2], s: [2.4, 0.3, 2.4], c: '#1e1c26', r: [Math.PI / 2, 0, 0] }]); });
        k.attach(2.4, 0, 5, -0.3, [{ t: 'cyl', p: [0, 1.7, 0], s: [0.24, 3.2, 0.24], c: '#d2a468' }, { t: 'cone', p: [0, 3.7, 0], s: [3.4, 1.5, 3.4], c: '#e2452a' }, { t: 'sph', p: [0, 3.5, 1.0], s: [0.9, 0.9, 0.3], c: '#ffffff' }, { t: 'sph', p: [0, 3.5, 1.16], s: [0.4, 0.4, 0.2], c: '#1e1c26' }]);
      }
    });
  }
})(window);
