/* The Boneyard -- Harrow Dry Lake Airpark at sundown, and Final Approach, the
   salvage town made of cut-up airliners: its light, its sounds, the badges on
   its tailfins, its moving scenery and what its infected died in
   (app/game/maps/lastlight/boneyard.py builds the place and names the rigs).

   What moves: the sun itself, sliding about in the heat at the end of Window
   Street; every engine fan on the field, turning over in the wind -- and Big
   Harriet's number two, which spools up, lights everything it has and blows
   the apron clean when somebody pulls the starter; the runway, whose lights
   still come on by themselves, and the 7.13, which still lands; the Duchess
   breathing in her shed, in the light through the doors; the baggage hall
   (two carousels, the belt overhead, the walkway to the silo); the shear and
   the crane in the wreckers' yard; the departures board and all it promises;
   the neon, the jukebox, the dance floor in the Black Box, the simulator,
   the pool; propellers in flower beds; St. Elmo's bell, its organ and the
   turbofan it has for a rose window; tumbleweed, a dust devil, bats out of
   the silo, coyotes on the mesa, buzzards over it, a satellite; the yeti; the
   other yeti; retired crash-test dummies, in their places; and somebody in
   13F who would still like some peanuts. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, HALF_PI = Math.PI / 2;

  // ============================================================== painters
  /* What was painted on the tails.  Each is a sticker: only what is drawn
     here shows. */
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    var disc = function (c, x, y, r, col) { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
    var poly = function (c, col, pts) {
      c.fillStyle = col; c.beginPath();
      for (var i = 0; i < pts.length; i += 2) { if (i) c.lineTo(pts[i], pts[i + 1]); else c.moveTo(pts[0], pts[1]); }
      c.closePath(); c.fill();
    };
    var line = function (c, col, w, pts) {
      c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath();
      for (var i = 0; i < pts.length; i += 2) { if (i) c.lineTo(pts[i], pts[i + 1]); else c.moveTo(pts[0], pts[1]); }
      c.stroke();
    };
    // Air Harrow: a gold sun behind an H with somewhere to be
    paint('by_harrow', function (c) {
      c.clearRect(0, 0, 128, 128);
      disc(c, 64, 64, 58, '#f2b52e'); disc(c, 64, 64, 49, '#fff4d8');
      poly(c, '#d8262e', [30, 100, 40, 28, 56, 28, 52, 56, 76, 56, 80, 28, 96, 28, 86, 100, 70, 100, 74, 71, 50, 71, 46, 100]);
      poly(c, '#d8262e', [84, 52, 122, 42, 90, 68]);
    });
    // Pan-Galactic: a planet, its ring, a star to steer by
    paint('by_galactic', function (c) {
      c.clearRect(0, 0, 128, 128);
      disc(c, 62, 68, 34, '#f2c83a'); disc(c, 52, 58, 9, '#ffe48a'); disc(c, 74, 80, 7, '#d8a21e');
      c.strokeStyle = '#ffffff'; c.lineWidth = 9; c.beginPath(); c.ellipse(62, 68, 56, 15, -0.35, 0, TAU); c.stroke();
      c.save(); c.beginPath(); c.rect(0, 0, 128, 66); c.clip(); disc(c, 62, 68, 34, '#f2c83a'); disc(c, 52, 58, 9, '#ffe48a'); c.restore();
      poly(c, '#ffffff', [102, 8, 107, 22, 122, 26, 107, 31, 102, 46, 97, 31, 82, 26, 97, 22]);
    });
    // Flamingo Air: one leg, as ever
    paint('by_flamingo', function (c) {
      c.clearRect(0, 0, 128, 128);
      disc(c, 64, 64, 60, '#ffffff');
      line(c, '#f2487f', 9, [62, 66, 88, 58, 92, 34, 74, 24, 62, 34]);
      c.fillStyle = '#f2487f'; c.beginPath(); c.ellipse(52, 70, 28, 17, -0.2, 0, TAU); c.fill();
      poly(c, '#f2487f', [26, 70, 8, 60, 22, 84]);
      line(c, '#f2487f', 5, [56, 84, 56, 118]); line(c, '#f2487f', 5, [56, 92, 74, 100, 58, 106]);
      poly(c, '#22242c', [58, 30, 48, 46, 66, 40]); disc(c, 72, 28, 3, '#22242c');
    });
    // Yeti Cargo: he has seen your parcel
    paint('by_yeti', function (c) {
      c.clearRect(0, 0, 128, 128);
      poly(c, '#ffffff', [64, 4, 78, 18, 96, 12, 100, 32, 118, 38, 110, 58, 122, 76, 104, 86, 100, 108, 80, 106, 64, 124, 48, 106, 28, 108, 24, 86, 6, 76, 18, 58, 10, 38, 28, 32, 32, 12, 50, 18]);
      c.fillStyle = '#58b6dd'; c.beginPath(); c.ellipse(64, 68, 34, 32, 0, 0, TAU); c.fill();
      disc(c, 50, 58, 10, '#ffffff'); disc(c, 78, 58, 10, '#ffffff'); disc(c, 53, 60, 5, '#1c2433'); disc(c, 75, 60, 5, '#1c2433');
      line(c, '#20588a', 6, [38, 44, 58, 49]); line(c, '#20588a', 6, [90, 44, 70, 49]);
      c.fillStyle = '#20588a'; c.fillRect(44, 78, 40, 11);
      poly(c, '#ffffff', [48, 78, 58, 78, 53, 92]); poly(c, '#ffffff', [70, 78, 80, 78, 75, 92]);
    });
    // Sunny Side Airways: an egg, up, in dark glasses
    paint('by_sunny', function (c) {
      c.clearRect(0, 0, 128, 128);
      c.fillStyle = '#ffffff'; c.beginPath();
      for (var a = 0; a <= 24; a++) {
        var r = 52 + Math.sin(a * 1.31 * 2) * 5 + Math.cos(a * 0.785) * 4, q = a / 24 * TAU;
        if (a) c.lineTo(64 + Math.cos(q) * r, 66 + Math.sin(q) * r); else c.moveTo(64 + r, 66);
      }
      c.fill();
      disc(c, 64, 66, 32, '#ff9f1a'); disc(c, 60, 62, 27, '#ffc21f');
      c.fillStyle = '#22242c'; c.fillRect(38, 52, 22, 15); c.fillRect(68, 52, 22, 15); c.fillRect(56, 54, 16, 4);
      line(c, '#c4561a', 5, [50, 78, 64, 86, 80, 76]);
    });
    // Night Owl Express
    paint('by_owl', function (c) {
      c.clearRect(0, 0, 128, 128);
      poly(c, '#ffd76a', [20, 14, 44, 30, 84, 30, 108, 14, 112, 70, 94, 110, 64, 124, 34, 110, 16, 70]);
      disc(c, 44, 60, 22, '#ffffff'); disc(c, 84, 60, 22, '#ffffff'); disc(c, 46, 60, 11, '#2c1a5a'); disc(c, 82, 60, 11, '#2c1a5a');
      disc(c, 50, 56, 4, '#ffffff'); disc(c, 86, 56, 4, '#ffffff');
      poly(c, '#f2701f', [56, 74, 72, 74, 64, 92]);
      for (var i = 0; i < 3; i++) line(c, '#d8a63a', 4, [46 + i * 14, 100, 53 + i * 14, 107, 60 + i * 14, 100]);
    });
    // Moo Air
    paint('by_moo', function (c) {
      c.clearRect(0, 0, 128, 128);
      poly(c, '#efe2c8', [20, 34, 6, 8, 34, 22]); poly(c, '#efe2c8', [108, 34, 122, 8, 94, 22]);
      poly(c, '#2c2a30', [6, 44, 30, 36, 30, 60]); poly(c, '#2c2a30', [122, 44, 98, 36, 98, 60]);
      poly(c, '#ffffff', [28, 26, 100, 26, 96, 80, 84, 116, 44, 116, 32, 80]);
      poly(c, '#2c2a30', [28, 26, 58, 26, 56, 66, 34, 72]);
      disc(c, 46, 54, 6, '#ffffff'); disc(c, 82, 54, 6, '#2c2a30'); disc(c, 47, 55, 3, '#2c2a30');
      c.fillStyle = '#ff9fb4'; c.beginPath(); c.ellipse(64, 98, 27, 18, 0, 0, TAU); c.fill();
      disc(c, 53, 96, 4, '#c4607a'); disc(c, 75, 96, 4, '#c4607a');
    });
    // Mothball
    paint('by_moth', function (c) {
      c.clearRect(0, 0, 128, 128);
      poly(c, '#f2d46a', [60, 50, 14, 14, 6, 50, 24, 74, 58, 72]); poly(c, '#f2d46a', [68, 50, 114, 14, 122, 50, 104, 74, 70, 72]);
      poly(c, '#ffffff', [58, 70, 26, 80, 34, 112, 60, 92]); poly(c, '#ffffff', [70, 70, 102, 80, 94, 112, 68, 92]);
      disc(c, 32, 44, 9, '#1f5f48'); disc(c, 96, 44, 9, '#1f5f48'); disc(c, 32, 44, 4, '#ffffff'); disc(c, 96, 44, 4, '#ffffff');
      c.fillStyle = '#1f5f48'; c.beginPath(); c.ellipse(64, 70, 7, 32, 0, 0, TAU); c.fill();
      line(c, '#1f5f48', 4, [62, 40, 50, 18]); line(c, '#1f5f48', 4, [66, 40, 78, 18]);
    });
    // Aero Fiesta: a pinata star, mid-swing
    paint('by_fiesta', function (c) {
      c.clearRect(0, 0, 128, 128);
      var cols = ['#e23a52', '#ffffff', '#16a27a', '#ffffff', '#ff7a2a', '#ffffff', '#1f8fd8', '#ffffff'];
      for (var i = 0; i < 8; i++) {
        var a0 = i / 8 * TAU, a1 = (i + 0.5) / 8 * TAU, a2 = (i + 1) / 8 * TAU;
        poly(c, cols[i], [64, 64, 64 + Math.cos(a0) * 30, 64 + Math.sin(a0) * 30, 64 + Math.cos(a1) * 60, 64 + Math.sin(a1) * 60, 64 + Math.cos(a2) * 30, 64 + Math.sin(a2) * 30]);
      }
      disc(c, 64, 64, 22, '#ffffff'); disc(c, 64, 64, 15, '#ffc21f');
    });
    // Zephyr & Sons: the west wind, cheeks and all
    paint('by_zephyr', function (c) {
      c.clearRect(0, 0, 128, 128);
      disc(c, 46, 64, 36, '#ffffff'); disc(c, 28, 40, 16, '#ffffff'); disc(c, 54, 32, 18, '#ffffff'); disc(c, 22, 78, 15, '#ffffff');
      disc(c, 40, 56, 5, '#0f6d7a'); disc(c, 62, 56, 5, '#0f6d7a'); disc(c, 68, 76, 11, '#ff9a8a'); disc(c, 84, 72, 6, '#0f6d7a');
      line(c, '#ffffff', 7, [92, 66, 120, 58]); line(c, '#ffffff', 7, [94, 74, 124, 76]); line(c, '#ffffff', 7, [92, 82, 116, 94]);
    });
    paint('by_arrow', function (c) {
      c.clearRect(0, 0, 128, 128);
      poly(c, '#f2b02e', [64, 8, 114, 62, 84, 62, 84, 120, 44, 120, 44, 62, 14, 62]);
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    GA.register('ll_boneyard_engine', function (vol) {
      // number two: the igniters ticking, a groan, the light-up, and then it climbs
      for (var i = 0; i < 6; i++) this.later(i * 110, function () { this.tone({ type: 'square', freq: 1900, dur: 0.02, gain: 0.07 * vol }); });
      this.tone({ type: 'sawtooth', freq: 34, freqEnd: 120, dur: 2.6, gain: 0.12 * vol });
      this.later(700, function () {
        this.noise({ filter: 'lowpass', freq: 260, freqEnd: 1700, dur: 4.6, gain: 0.34 * vol });
        this.tone({ type: 'sine', freq: 190, freqEnd: 2300, dur: 4.4, gain: 0.05 * vol });
      });
      this.later(1500, function () { this.noise({ filter: 'lowpass', freq: 500, freqEnd: 90, dur: 0.9, gain: 0.4 * vol }); });
      this.later(3400, function () { this.tone({ type: 'sine', freq: 2300, freqEnd: 2500, dur: 3.2, gain: 0.04 * vol }); });
    });
    GA.register('ll_boneyard_jet', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 1100, dur: 1.7, gain: 0.2 * vol });
      this.tone({ type: 'sine', freq: 2400, freqEnd: 2460, dur: 1.6, gain: 0.022 * vol });
      this.tone({ type: 'sawtooth', freq: 62, freqEnd: 58, dur: 1.6, gain: 0.07 * vol });
    });
    GA.register('ll_boneyard_chime', function (vol) {
      this.tone({ type: 'sine', freq: 784, dur: 0.6, gain: 0.07 * vol });
      this.later(260, function () { this.tone({ type: 'sine', freq: 587, dur: 0.9, gain: 0.07 * vol }); });
    });
    GA.register('ll_boneyard_flaps', function (vol) {
      for (var i = 0; i < 16; i++) this.later(i * 34 + (i * 7 % 5) * 6, function () { this.noise({ filter: 'bandpass', freq: 2600, freqEnd: 1500, dur: 0.02, gain: 0.07 * vol }); });
    });
    GA.register('ll_boneyard_shear', function (vol) {
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 2400, dur: 0.22, gain: 0.12 * vol });
      this.later(200, function () {
        this.tone({ type: 'sine', freq: 70, freqEnd: 32, dur: 0.8, gain: 0.3 * vol });
        this.noise({ filter: 'highpass', freq: 1800, dur: 0.4, gain: 0.16 * vol });
        this.tone({ type: 'triangle', freq: 640, freqEnd: 610, dur: 1.4, gain: 0.05 * vol });
      });
    });
    GA.register('ll_boneyard_clank', function (vol) {
      this.tone({ type: 'triangle', freq: 420, freqEnd: 380, dur: 0.3, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 1500, dur: 0.06, gain: 0.05 * vol });
    });
    GA.register('ll_boneyard_landing', function (vol) {
      // the 7.13, down the slope
      this.noise({ filter: 'lowpass', freq: 200, freqEnd: 900, dur: 6.0, gain: 0.16 * vol });
      this.tone({ type: 'sine', freq: 900, freqEnd: 640, dur: 6.0, gain: 0.02 * vol });
    });
    GA.register('ll_boneyard_squeal', function (vol) {
      this.noise({ filter: 'bandpass', freq: 2100, freqEnd: 1300, dur: 0.5, gain: 0.14 * vol });
      this.later(240, function () { this.noise({ filter: 'bandpass', freq: 1900, freqEnd: 1100, dur: 0.5, gain: 0.12 * vol }); });
      this.later(700, function () { this.noise({ filter: 'lowpass', freq: 1400, freqEnd: 200, dur: 3.4, gain: 0.2 * vol }); });
    });
    GA.register('ll_boneyard_howl', function (vol) {
      this.tone({ type: 'triangle', freq: 420, freqEnd: 760, dur: 0.5, gain: 0.05 * vol });
      this.later(460, function () { this.tone({ type: 'triangle', freq: 760, freqEnd: 700, dur: 1.1, gain: 0.055 * vol }); });
      this.later(1500, function () { this.tone({ type: 'triangle', freq: 700, freqEnd: 380, dur: 0.8, gain: 0.04 * vol }); });
    });
    GA.register('ll_boneyard_bats', function (vol) {
      for (var i = 0; i < 12; i++) {
        this.later(i * 90, function () { this.tone({ type: 'sine', freq: 4200 + (i % 4) * 500, freqEnd: 5200, dur: 0.05, gain: 0.018 * vol }); });
        this.later(i * 70 + 30, function () { this.noise({ filter: 'bandpass', freq: 700, dur: 0.05, gain: 0.03 * vol }); });
      }
    });
    GA.register('ll_boneyard_bell', function (vol) {
      [196, 392, 523, 784].forEach(function (f, i) { this.tone({ type: 'sine', freq: f, freqEnd: f * 0.995, dur: 3.2 - i * 0.6, gain: (0.12 - i * 0.025) * vol }); }, this);
      this.noise({ filter: 'bandpass', freq: 1800, dur: 0.05, gain: 0.08 * vol });
    });
    GA.register('ll_boneyard_organ', function (vol) {
      [[0, [196, 247, 294, 392]], [900, [175, 220, 262, 349]], [1800, [165, 196, 247, 330]], [2700, [196, 247, 294, 494]]].forEach(function (c) {
        this.later(c[0], function () {
          c[1].forEach(function (f) { this.tone({ type: 'square', freq: f, dur: 0.95, gain: 0.014 * vol }); this.tone({ type: 'triangle', freq: f / 2, dur: 0.95, gain: 0.02 * vol }); }, this);
        });
      }, this);
    });
    GA.register('ll_boneyard_juke', function (vol) {
      [330, 392, 494, 392, 587, 494, 392, 330].forEach(function (f, i) {
        this.later(i * 150, function () {
          this.tone({ type: 'square', freq: f, dur: 0.12, gain: 0.022 * vol });
          if (i % 2 === 0) this.tone({ type: 'triangle', freq: f / 4, dur: 0.14, gain: 0.05 * vol });
        });
      }, this);
    });
    GA.register('ll_boneyard_servo', function (vol) {
      this.tone({ type: 'sawtooth', freq: 130, freqEnd: 210, dur: 0.5, gain: 0.025 * vol });
      this.later(480, function () { this.noise({ filter: 'bandpass', freq: 900, freqEnd: 500, dur: 0.3, gain: 0.04 * vol }); });
    });
    GA.register('ll_boneyard_screech', function (vol) {
      this.tone({ type: 'sawtooth', freq: 1500, freqEnd: 700, dur: 0.7, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 2200, freqEnd: 900, dur: 0.6, gain: 0.05 * vol });
    });
    GA.register('ll_boneyard_strike', function (vol) {
      for (var i = 0; i < 5; i++) this.later(i * 60, function () { this.tone({ type: 'triangle', freq: 700 + i * 130, freqEnd: 500, dur: 0.12, gain: 0.05 * vol }); });
    });
  }

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var hash = Rigs.hash, wander = Rigs.wander, clamp = Rigs.clamp, approach = Rigs.approach;
    var LURE = 16;               // seconds the engine runs (LURE_SECONDS in app/game/worlds/last_light.py)
    var CHROME = '#dfe3ea', GUN = '#4b505a', RUBBER = '#26242a', WHITE = '#f7f3ea', RED = '#e2452f', TEAL = '#1f8f96', GOLD = '#f2b02e';
    var CASES = ['#c8412f', '#2f6fb0', '#f2b02e', '#3f9a5a', '#8a4ab8', '#e2722a', '#22a0a4', '#d85a8a', '#7a4a2a', '#e8dcc0', '#3a3a4a'];
    var NEON = { m: 'neon' }, METAL = { m: 'metal' };

    function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
    function txt(text, bg, fg, aspect) { return 't~' + text + '~' + bg + '~' + fg + '~' + aspect.toFixed(2); }
    function viewerNear(ctx, p, d) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[1] - p[1], v.eye[2] - p[2]) < d);
    }
    /* How hard the wind blows (it is always out of the sunset): a breeze
       that comes and goes, the same on every screen. */
    function wind(t) { return 1 + wander(t * 0.35, 4) * 0.5 + Math.max(0, wander(t * 0.16, 9)) * 0.8; }

    var GLYPH = {
      A: '01110 10001 10001 11111 10001 10001 10001', B: '11110 10001 10001 11110 10001 10001 11110', C: '01111 10000 10000 10000 10000 10000 01111', D: '11110 10001 10001 10001 10001 10001 11110',
      E: '11111 10000 10000 11110 10000 10000 11111', G: '01111 10000 10000 10011 10001 10001 01111', H: '10001 10001 10001 11111 10001 10001 10001', I: '111 010 010 010 010 010 111',
      K: '10001 10010 10100 11000 10100 10010 10001', L: '10000 10000 10000 10000 10000 10000 11111', M: '10001 11011 10101 10101 10001 10001 10001', N: '10001 11001 10101 10011 10001 10001 10001',
      P: '11110 10001 10001 11110 10000 10000 10000', O: '01110 10001 10001 10001 10001 10001 01110', R: '11110 10001 10001 11110 10100 10010 10001', T: '11111 00100 00100 00100 00100 00100 00100', V: '10001 10001 10001 10001 10001 01010 00100',
      X: '10001 01010 00100 00100 00100 01010 10001', Y: '10001 01010 00100 00100 00100 00100 00100'
    };

    // ---------------------------------------------------- the light, the sky
    /* The light of the hour.  Everywhere else the renderer's sun is white;
       here it is on the horizon, and whatever it looks at goes gold while
       the shade goes violet.  It is handed back the moment another sky is
       set. */
    var GOLDEN = [1.8, 1.16, 0.62], SKYLIGHT = [0.46, 0.48, 0.72], BOUNCE = [0.38, 0.37, 0.53];
    function goldenHour(r) {
      if (!r || !r.setSky || r.goldenHour) return;
      var white = r.sunColor;
      r.goldenHour = true;
      r.sunColor = GOLDEN;
      r.skyAmbient = SKYLIGHT;
      r.groundAmbient = BOUNCE;
      r.setSky = function (sky) {
        delete r.setSky;
        r.goldenHour = false;
        r.sunColor = white;
        r.setSky(sky);
      };
    }

    /* The sun: a great red disc standing on the horizon at the end of
       Window Street, built of bars that slide against each other in the
       heat.  It is always as far away as the eye can see, so nothing on
       the map is ever behind it. */
    Rigs.register('boneyard_sun', function (spec) {
      var tan = spec.tan || 0.25, N = 22;
      return {
        radius: 1e6,
        draw: function (pen, t) {
          goldenHour(pen.r);
          var eye = pen.eye || [0, 6, 0];
          var D = Math.min((pen.r && pen.r.far) || 900, 1400) * 0.93;
          var R = D * 0.17, cx = eye[0] - D, cy = eye[1] + D * tan * 0.86, cz = eye[2];
          var f = frame([cx, cy, cz], 0);
          for (var k = 0; k < N; k++) {
            var u = (k + 0.5) / N * 2 - 1;              // -1 at the foot, 1 at the top
            var w = Math.sqrt(1 - u * u) * R;
            var low = clamp(0.5 - u * 0.5, 0, 1);
            var slip = Math.sin(t * 1.7 + k * 1.3) * R * 0.02 * low * low + Math.sin(t * 0.6 + k * 0.5) * R * 0.012 * low;
            var c = u > 0.45 ? '#ff7a1e' : (u > 0.05 ? '#ff5614' : (u > -0.4 ? '#f23510' : '#d92310'));
            pen.part(f, 'box', [0, u * R, slip], [1, R * 2 / N + 0.6, w * 2], c, NEON);
          }
        }
      };
    });

    /* Over your shoulder, the night coming up: the first stars, a satellite
       on its rounds, and somebody else's flight, very high, still in the
       sun, drawing a line. */
    Rigs.register('boneyard_sky', function () {
      var stars = [];
      for (var i = 0; i < 46; i++) {
        var az = (hash(i * 3.1) - 0.5) * 2.7, el = 0.24 + hash(i * 5.7) * 1.0;
        stars.push([Math.cos(az) * Math.cos(el), Math.sin(el), Math.sin(az) * Math.cos(el), 0.6 + hash(i * 7.3) * 1.3, hash(i) * 20]);
      }
      return {
        radius: 1e6,
        draw: function (pen, t) {
          var eye = pen.eye || [0, 6, 0], D = Math.min((pen.r && pen.r.far) || 900, 1400) * 0.9, k = D / 800;
          for (var i = 0; i < stars.length; i++) {
            var s = stars[i], q = s[3] * k * (0.75 + 0.25 * Math.sin(t * 1.7 + s[4]));
            pen.part(frame([eye[0] + s[0] * D, eye[1] + s[1] * D, eye[2] + s[2] * D], 0), 'box', [0, 0, 0], [q, q, q], i % 5 ? '#fff2dc' : '#ffd2a0', NEON);
          }
          var u = (t / 46) % 1;                       // the satellite: north to south in a bit under a minute
          var a = u * Math.PI, sx = 0.35, sz = Math.cos(a), sy = Math.sin(a) * 0.9 + 0.05, n = Math.hypot(sx, sy, sz);
          var g = 2.4 * k * (0.7 + 0.5 * Math.pow(Math.max(0, Math.sin(t * 0.9)), 8));
          pen.part(frame([eye[0] + sx / n * D, eye[1] + sy / n * D, eye[2] + sz / n * D], 0), 'box', [0, 0, 0], [g, g, g], '#ffffff', NEON);
          var h = (t / 150) % 1, x0 = 0.75, z0 = -0.9, head = -1.0 + h * 2.4, last = null;
          for (var j = 0; j < 9; j++) {                 // the line: brightest at the head of it
            var w = head - j * 0.05;
            var v = [x0 - w * 0.55, 0.62 - w * w * 0.12, z0 + (w + 1) * 0.75], m = Math.hypot(v[0], v[1], v[2]);
            var p = [eye[0] + v[0] / m * D, eye[1] + v[1] / m * D, eye[2] + v[2] / m * D];
            if (last) pen.rod(last, p, (1.0 + j * 0.34) * k, '#ffcfa4', { m: 'neon', a: 0.85 * (1 - j / 9) }, 'box');
            last = p;
          }
        }
      };
    });

    // ----------------------------------------------------------- the engines
    /* The fan of an engine ``r`` across in frame ``f`` (it looks down +z),
       turned by ``a``: blades, the spinner, the white tick painted on it. */
    function fanFace(pen, f, r, a, n, colour) {
      for (var b = 0; b < n; b++) {
        pen.part(child(f, [0, 0, 0], 0, 0, a + b * TAU / n), 'box', [0, r * 0.55, 0], [r * 0.34, r * 0.86, 0.14], b % 2 ? colour : '#55505f', { ry: 0.5 });
      }
      pen.part(f, 'box', [0, 0, 0.1], [r * 0.4, r * 0.4, 0.5], '#8d939e', { rz: a, m: 'metal' });
      pen.part(child(f, [0, 0, 0], 0, 0, a), 'box', [r * 0.07, r * 0.09, 0.42], [r * 0.06, r * 0.2, 0.1], '#ffffff', { rz: 0.6 });
    }
    Rigs.register('boneyard_fans', function (spec) {
      var pts = spec.fans_path || [], r = spec.r || [], yaws = spec.yaws || [], st = { a: 0, at: -100 };
      return {
        radius: 420,
        event: function (kind) { if (kind === 'lure') st.at = Rigs.clock(); },
        update: function (dt, t) { st.a += dt * wind(t) * (t - st.at < LURE + 2 ? 4.5 : 1.3); },
        draw: function (pen) {
          for (var i = 0; i < pts.length; i++) {
            var d = pen.away(pts[i]);
            if (d > 320) continue;
            fanFace(pen, frame(pts[i], yaws[i]), r[i], st.a * (0.8 + hash(i) * 0.5) + i, d < 120 ? 10 : 6, '#3c3848');
          }
        }
      };
    });

    /* Big Harriet's number two.  Pull the starter and it ticks, coughs
       black, lights, and climbs until the blades are a blur: a tongue of
       flame, the apron's dust going away in sheets, the landing lights
       through it, the strobes on her tips.  Then it runs out of whatever
       it is running on. */
    Rigs.register('boneyard_harriet', function (spec) {
      var p = spec.p, r = spec.r || 3.9, low = p[1] - spec.ground, st = { at: -100, v: 0, a: 0, heard: 0 };
      var lamps = spec.lamps_path || [], tips = spec.tips_path || [], nose = spec.nose_p;
      return {
        radius: 160,
        event: function (kind) { if (kind === 'lure') { st.at = Rigs.clock(); st.heard = st.at + 4.2; } },
        update: function (dt, t, ctx) {
          var u = t - st.at, on = u > 1.4 && u < LURE;
          st.v = approach(st.v, on ? 1 : 0, on ? 0.75 : 0.5, dt);
          st.a += dt * (0.9 * wind(t) + st.v * 34);
          if (on && t > st.heard && ctx.sound) { st.heard = t + 1.5; ctx.sound('ll_boneyard_jet', p, 1); }
        },
        draw: function (pen, t) {
          var f = frame(p, spec.yaw), k = st.v, u = t - st.at, i, q, h;
          fanFace(pen, f, r, st.a, 12, '#3c3848');
          if (k > 0.35) pen.part(f, 'cyl', [0, 0, 0.25], [r * 1.9, 0.12, r * 1.9], '#c8c2d0', { rx: HALF_PI, a: 0.45 * k });
          if (u > 0 && u < 3.4) {                      // the cough
            for (i = 0; i < 9; i++) {
              q = u * 0.4 - i * 0.05;
              if (q > 0 && q < 1) pen.part(f, 'box', [Math.sin(i * 2.1) * 3 * q, q * 7 + Math.cos(i) * 1.5, -24 - q * 22 - i], [2 + q * 7, 2 + q * 6, 2 + q * 7], '#3a3440', { a: 0.6 * (1 - q), ry: i });
            }
          }
          if (k < 0.02) return;
          var glow = 0.75 + 0.25 * Math.sin(t * 40);
          pen.part(f, 'box', [0, 0, -23.4], [r * 0.7, r * 0.7, 0.8], '#ffd27a', NEON);
          for (i = 0; i < 9; i++) {                      // the flame
            q = (t * 3.1 + i / 9) % 1;
            h = 3.6 + q * 4.6;
            pen.part(f, 'box', [Math.sin(t * 23 + i) * q, Math.cos(t * 19 + i * 2) * q, -24 - q * 25], [h, h, 5], q < 0.25 ? '#fff4c0' : (q < 0.6 ? '#ffb04a' : '#ff6a2a'), { m: 'neon', a: 0.5 * (1 - q) * k * glow, rz: t * 6 + i });
          }
          for (i = 0; i < 26; i++) {                     // what it blows away
            q = (t * (0.9 + hash(i) * 0.6) + hash(i * 3)) % 1;
            h = 2 + q * 7;
            pen.part(f, 'box', [(hash(i * 5) - 0.5) * (8 + q * 34), -low + 0.8 + hash(i * 7) * (1 + q * 9), -26 - q * 120], [h * 1.6, h * 0.8, h * 2.2], i % 3 ? '#f4d3a2' : '#ffe6c0', { a: 0.34 * (1 - q) * k, ry: i });
          }
          var beam = function (at, yaw, tilt, s) {
            var g = child(frame(at, yaw), [0, 0, 0], tilt, 0, 0);
            pen.part(g, 'box', [0, 0, 0.3], [1.5 * s, 1.5 * s, 0.6], '#fff8e0', NEON);
            pen.part(g, 'box', [0, 0, 16], [3.4 * s, 3.0 * s, 32], '#fff0c4', { m: 'neon', a: 0.15 * k });
            pen.part(g, 'box', [0, 0, 32], [7.5 * s, 5.4 * s, 60], '#fff0c4', { m: 'neon', a: 0.09 * k });
            pen.part(g, 'box', [0, 0, 48], [13 * s, 8.4 * s, 86], '#ffe8b8', { m: 'neon', a: 0.05 * k });
          };
          for (i = 0; i < lamps.length; i++) beam(lamps[i], spec.yaw, 0.09, 1);
          if (nose) beam(nose, spec.yaw, 0.06, 0.8);
          var flash = (t * 1.1) % 1;
          for (i = 0; i < tips.length; i++) {
            if (flash < 0.05 || (flash > 0.12 && flash < 0.17)) pen.part(frame(tips[i], 0), 'box', [0, 0, 0], [2.4, 2.4, 2.4], '#ffffff', NEON);
          }
        }
      };
    });

    Rigs.register('boneyard_props', function (spec) {
      var pts = spec.props_path || [], r = spec.r || 6, st = { a: 0 };
      return {
        radius: 60,
        update: function (dt, t) { st.a += dt * wind(t) * 1.7; },
        draw: function (pen) {
          for (var i = 0; i < pts.length; i++) {
            var f = frame(pts[i], spec.yaw0);
            for (var b = 0; b < 4; b++) {
              var g = child(f, [0, 0, 0.3], 0, 0, st.a * (i % 2 ? 1 : 1.2) + i + b * HALF_PI);
              pen.part(g, 'box', [0, r * 0.5, 0], [1.2, r * 0.96, 0.22], '#3a3e48', { ry: 0.4 });
              pen.part(g, 'box', [0, r * 0.92, 0.02], [1.22, r * 0.14, 0.24], '#ffd24e', { ry: 0.4 });
            }
            pen.part(f, 'box', [0, 0, 0.8], [1.5, 1.5, 1.8], RED, { rz: st.a });
          }
        }
      };
    });

    // ------------------------------------------------------------ the runway
    /* The lights still come on by themselves, a pair at a time from the far
       end; the rabbit still runs down the approach. */
    Rigs.register('boneyard_runway', function (spec) {
      var p = spec.p, half = spec.half, gap = spec.xs || [0, 0], xs = [];
      for (var x = spec.x0; x <= spec.x1 + 1; x += 24) if (x < gap[0] || x > gap[1]) xs.push(x);
      return {
        radius: 700,
        draw: function (pen, t) {
          var cyc = t % 76, i, s;
          for (i = 0; i < xs.length; i++) {
            var lit = cyc > 5 + i * 0.13 && cyc < 66 + i * 0.1, d = pen.away([xs[i], p[1], p[2]]);
            for (s = -1; s <= 1; s += 2) {
              var f = frame([xs[i], p[1], p[2] + s * half], 0);
              if (d < 150) pen.part(f, 'box', [0, 0.2, 0], [1.0, 0.4, 1.0], GUN);
              pen.part(f, 'box', [0, 0.65, 0], [0.7, 0.5, 0.7], lit ? (i > xs.length - 5 ? '#ffc84a' : '#fff4d0') : '#6a6470', lit ? NEON : null);
              if (lit && d < 260) pen.part(f, 'box', [0, 0.7, 0], [2.4, 1.6, 2.4], '#ffe2a0', { m: 'neon', a: 0.16 });
            }
          }
          for (i = 0; i < 9; i++) {                      // the thresholds: green to come in over, red to stop at
            var z = p[2] - half + 3 + i * (half * 2 - 6) / 8;
            pen.part(frame([spec.x1 + 1.6, p[1], z], 0), 'box', [0, 0.4, 0], [0.8, 0.8, 1.2], '#3aff7a', NEON);
            pen.part(frame([spec.x0 - 1.6, p[1], z], 0), 'box', [0, 0.4, 0], [0.8, 0.8, 1.2], '#ff4a3a', NEON);
          }
          var run = (t * 1.5) % 1 * 15;
          for (i = 0; i < 10; i++) {
            var on = Math.abs(run - (9 - i)) < 0.9, bx = spec.x1 + 26 + i * 27;
            for (s = -1; s <= 1; s++) {
              pen.part(frame([bx, 0, p[2] + s * 7], 0), 'box', [0, 1.6 + i * 0.25, 0], [0.5, 3.2 + i * 0.5, 0.5], '#c86a2a');
              pen.part(frame([bx, 3.4 + i * 0.5, p[2] + s * 7], 0), 'box', [0, 0, 0], [1.2, 0.8, 1.2], on ? '#ffffff' : '#ffd8a0', NEON);
              if (on) pen.part(frame([bx, 3.4 + i * 0.5, p[2] + s * 7], 0), 'box', [0, 0, 0], [6, 5, 6], '#ffffff', { m: 'neon', a: 0.22 });
            }
          }
          for (i = 0; i < 4; i++) {                      // two red, two white: she is on the slope, whoever she is
            pen.part(frame([200, p[1], p[2] + half + 5 + i * 3.4], 0), 'box', [0, 0.9, 0], [1.6, 1.2, 2.0], '#e8e0d0');
            pen.part(frame([200.84, p[1], p[2] + half + 5 + i * 3.4], 0), 'box', [0, 1.0, 0], [0.1, 0.7, 1.5], i < 2 ? '#ff4a3a' : '#ffffff', NEON);
          }
        }
      };
    });

    /* The 7.13.  Every couple of minutes there are lights on the approach,
       then the shape of something between them; it touches down with two
       puffs of smoke, rolls out toward the sun, and is not there. */
    Rigs.register('boneyard_ghost', function (spec) {
      var p = spec.p, PERIOD = 126, st = { said: -1 };
      return {
        radius: 1e6,
        update: function (dt, t, ctx) {
          var u = t % PERIOD, n = Math.floor(t / PERIOD) * 2 + (u > 14 ? 1 : 0);
          if (u < 16 && n !== st.said && ctx.sound) {
            st.said = n;
            ctx.sound(u > 14 ? 'll_boneyard_squeal' : 'll_boneyard_landing', [p[0] + (u > 14 ? -40 : 120), 10, p[2]], 1);
          }
        },
        draw: function (pen, t) {
          var u = t % PERIOD;
          if (u > 27) return;
          var x, y, a = 1, k;
          if (u < 14) { k = 1 - u / 14; x = -40 + k * 700; y = p[1] + 96 * k * (0.75 + 0.25 * k); a = clamp(u / 3, 0, 1); } else {
            k = clamp((u - 14) / 12, 0, 1); x = -40 - 250 * (1 - (1 - k) * (1 - k)); y = p[1]; a = clamp(1 - (u - 21) / 5, 0, 1);
          }
          var f = child(frame([x, y, p[2]], -HALF_PI), [0, 0, 0], u < 14 ? -0.05 : 0, 0, 0), g = { m: 'neon', a: 0.2 * a }, C = '#dfeaff', s;
          pen.part(f, 'box', [0, 9.4, -4], [8, 7.6, 62], C, g);
          pen.part(f, 'box', [0, 9.0, 30], [6, 5.4, 7], C, g);
          pen.part(f, 'box', [0, 10.6, -38], [5, 4.6, 12], C, g);
          pen.part(f, 'box', [0, 18.6, -41], [1.0, 14, 11], C, g);
          pen.part(f, 'box', [0, 10.4, -3], [8.2, 1.4, 56], '#ffffff', { m: 'neon', a: 0.5 * a });
          for (s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 11, 6.8, 2], [15, 1.1, 15], C, g); pen.part(f, 'box', [s * 25, 7.8, -4], [14, 0.9, 10], C, g);
            pen.part(f, 'box', [s * 13, 4.8, 9], [4, 4, 10], C, g); pen.part(f, 'box', [s * 7, 12, -40], [11, 0.8, 7], C, g);
            pen.part(f, 'box', [s * 32.4, 8.4, -5], [1.2, 1.2, 1.2], s > 0 ? '#ff4a3a' : '#3aff7a', { m: 'neon', a: a * 0.99 });
          }
          for (s = -1; s <= 1; s++) {
            var L = [s * 9, s ? 6.8 : 4.0, s ? 10 : 26];
            pen.part(f, 'box', L, [1.8, 1.8, 0.8], '#ffffff', { m: 'neon', a: a * 0.99 });
            pen.part(f, 'box', L, [6, 6, 3], '#fff2d0', { m: 'neon', a: 0.3 * a });
            pen.part(f, 'box', [L[0], L[1] - 2.4, L[2] + 34], [7, 5, 66], '#fff2d0', { m: 'neon', a: 0.07 * a });
          }
          if (u > 14 && u < 17.5) {
            var q = (u - 14) / 3.5;
            for (s = 0; s < 8; s++) pen.part(frame([-40 + (s % 4) * 3 - q * 8, 1 + q * 7 + (s % 3), p[2] + (s < 4 ? -5 : 5)], s), 'box', [0, 0, 0], [3 + q * 9, 2 + q * 5, 3 + q * 9], '#eee4dc', { a: 0.6 * (1 - q) });
          }
        }
      };
    });

    // --------------------------------------------------------- the airship shed
    /* The Duchess of Harrow, a hundred feet of patched cotton with not
       quite enough in it, breathing. */
    Rigs.register('boneyard_blimp', function (spec) {
      var p = spec.p, SEG = [[126, 134, 6.0], [134, 142, 9.4], [142, 154, 12.2], [154, 170, 14.0], [170, 186, 14.0], [186, 200, 12.6], [200, 210, 9.6], [210, 220, 5.6]];
      var CREAM = '#fbe9c0', STRIPE = '#e2452f', st = { heard: 0 }, x0 = p[0] - 171;
      return {
        radius: 80,
        draw: function (pen, t) {
          var in_ = Math.sin(t * 0.55), i, s;
          for (i = 0; i < SEG.length; i++) {
            var g = SEG[i], b = 1 + (in_ * 0.022 + Math.sin(t * 0.55 - i * 0.7) * 0.016), r = g[2] * b;
            var sag = i > 4 ? (i - 4) * (0.55 - in_ * 0.2) : (i < 2 ? (2 - i) * 0.35 : 0);
            var f = frame([x0 + (g[0] + g[1]) / 2, p[1] - sag, p[2]], 0), L = g[1] - g[0], c = i % 2 ? STRIPE : CREAM, c2 = i % 2 ? '#cf3a28' : '#efd9a6';
            pen.part(f, 'box', [0, 0, 0], [L, r * 0.84, r * 2], c);
            pen.part(f, 'box', [0, 0, 0], [L - 0.24, r * 1.56, r * 1.48], c2);
            pen.part(f, 'box', [0, 0, 0], [L - 0.48, r * 2, r * 0.84], c);
            pen.part(f, 'box', [0, 0, 0], [L - 0.36, r * 1.8, r * 1.18], c2);
            pen.part(f, 'box', [-L / 2, 0, 0], [0.3, r * 1.5, r * 1.5], '#a8782a');
          }
          var nose = frame([x0 + 125.4, p[1] - 0.8, p[2]], 0);
          pen.part(nose, 'box', [0, 0, 0], [1.6, 6 + in_ * 0.2, 6 + in_ * 0.2], '#e0a83a', METAL);
          pen.part(nose, 'box', [-1.2, 0, 0], [1.2, 2.6, 2.6], '#e0a83a', METAL);
          // patches, one of which is somebody's shirt
          var P = [[150, 6.4, 12.7, 4, 3, '#8fb6b4'], [176, -2, 14.6, 5, 4, '#f2b02e'], [193, 5, 13, 3.6, 4, '#5b3ba2']];
          for (i = 0; i < P.length; i++) for (s = -1; s <= 1; s += 2) pen.part(frame([x0 + P[i][0], p[1] + P[i][1], p[2]], 0), 'box', [0, 0, s * (P[i][2] * (1 + in_ * 0.03))], [P[i][3], P[i][4], 0.5], P[i][5]);
          // the fins, the rudder that will not keep still
          var tail = frame([x0 + 211, p[1] - 1.9 + in_ * 0.3, p[2]], 0), rud = Math.sin(t * 0.8) * 0.16;
          for (s = -1; s <= 1; s += 2) {
            pen.part(tail, 'box', [0, s * 9.2, 0], [13, 8.6, 0.9], TEAL); pen.part(tail, 'box', [0, 0, s * 9.4], [13, 0.9, 9], TEAL);
            pen.part(child(tail, [6.6, s * 9.2, 0], 0, rud, 0), 'box', [2, 0, 0], [4, 7.4, 0.7], GOLD);
            pen.part(child(tail, [6.6, 0, s * 9.4], 0, 0, rud * 0.8), 'box', [2, 0, 0], [4, 0.7, 7.8], GOLD);
          }
          // the lines that hold her down, and the seam that lets go now and then
          var hold = [[124, -22], [124, 22], [220, -22], [220, 22]];
          for (i = 0; i < 4; i++) pen.rod([x0 + hold[i][0], spec.floor + 3.4, p[2] + hold[i][1]], [x0 + (i < 2 ? 146 : 200), p[1] - 7, p[2] + (hold[i][1] > 0 ? 9 : -9)], 0.22, '#c9a878', null, 'box');
          var puff = (t % 11) / 1.6;
          if (puff < 1) for (i = 0; i < 5; i++) pen.part(frame([x0 + 206 + puff * 7 + i, p[1] + 7 + puff * 5 + i * 0.6, p[2] - 5 - puff * 6], i), 'box', [0, 0, 0], [1 + puff * 2.4, 1 + puff * 2, 1 + puff * 2.4], '#ffffff', { a: 0.5 * (1 - puff) });
          var on = (t % 1.6) < 0.2;
          pen.part(frame([x0 + 171, p[1] + 14.3 + in_ * 0.3, p[2]], 0), 'box', [0, 0.4, 0], [1, 1, 1], on ? '#ff4a3a' : '#6a1f1a', on ? NEON : null);
        }
      };
    });

    /* The sun coming in at the doors: six blades of it, and the dust in them. */
    Rigs.register('boneyard_sunbeams', function (spec) {
      var p = spec.p, D = spec.d, tilt = -Math.atan(0.25);
      return {
        radius: 140,
        draw: function (pen, t) {
          for (var k = 0; k < 6; k++) {
            var z = p[2] - spec.w / 2 + (k + 0.5) * spec.w / 6, a = 0.05 + 0.02 * Math.sin(t * 0.4 + k * 1.9);
            var f = child(frame([p[0], p[1] + 27 - (k % 2) * 7, z], 0), [0, 0, 0], 0, 0, tilt);
            pen.part(f, 'box', [D * 0.42, 0, 0], [D * 0.84, 15 + (k % 3) * 3, 5.4], '#ffc878', { m: 'neon', a: a });
            pen.part(f, 'box', [D * 0.42, 0, 0], [D * 0.82, 7, 2.4], '#ffe0a8', { m: 'neon', a: a });
          }
          if (pen.away([p[0] + 60, 10, p[2]]) > 130) return;
          for (var i = 0; i < 34; i++) {
            var u = (hash(i) + t * 0.008 * (1 + hash(i * 3))) % 1;
            pen.part(frame([p[0] + 4 + u * 100, 5 + hash(i * 5) * 24 + Math.sin(t * 0.5 + i) * 1.2, p[2] + (hash(i * 7) - 0.5) * 66 + Math.sin(t * 0.3 + i * 2) * 2], 0), 'box', [0, 0, 0], [0.16, 0.16, 0.16], '#fff2c8', NEON);
          }
        }
      };
    });

    // ------------------------------------------------------------- the terminal
    /* The departures board.  Everything on it is delayed, except what is
       not worth catching. */
    Rigs.register('boneyard_board', function (spec) {
      var COLS = [
        { x: -10.4, w: 7.8, c: '#ffe9b0', s: ['NOWHERE', 'THE SUN', 'CLOUD 9', 'HOME', 'GATE 13', 'MONDAY'] },
        { x: -2.4, w: 4.8, c: '#f7f3ea', s: ['AH 13', 'PG 404', 'FL 713', 'YC 1', 'MO 2', 'SS 86'] },
        { x: 3.4, w: 3.0, c: '#f7f3ea', s: ['13', '?', '13', '0'] },
        { x: 10.2, w: 7.0, s: ['DELAYED', 'BOARDING', 'EATEN', 'SOON', 'LOST'], cs: ['#ffb03a', '#4aff8a', '#ff5a4a', '#ffe28a', '#8ab8ff'] }
      ], H = 1.36, st = { last: -1 }, head = tubes('DEPARTED'), f = frame(spec.p, spec.yaw);
      COLS.forEach(function (c) { c.d = c.s.map(function (s, i) { return txt(s, '#101116', c.cs ? c.cs[i] : c.c, c.w / H); }); });
      return {
        radius: 70,
        update: function (dt, t, ctx) {
          var n = Math.floor(t / 2.7);
          if (n !== st.last) { st.last = n; if (ctx.sound && viewerNear(ctx, spec.p, 34)) ctx.sound('ll_boneyard_flaps', spec.p, 0.6); }
        },
        draw: function (pen, t) {
          var i, j, k;
          if (pen.away(spec.p) > 130) return;
          pen.part(f, 'box', [0, 2.95, 0.05], [30, 1.2, 0.1], GOLD);
          for (i = 0; i < head.length; i++) pen.part(f, 'box', [-9.4 + head[i][0] * 0.95, 2.95 + head[i][1] * 0.95, 0.1], [head[i][2] * 0.95, head[i][3] * 0.95, 0.06], '#17181f');
          pen.part(f, 'box', [10.2, 2.95, 0.1], [5.4, 0.5, 0.06], (t % 1) < 0.5 ? '#ff4a3a' : '#7a1f1a', (t % 1) < 0.5 ? NEON : null);
          for (i = 0; i < 4; i++) {
            var y = 1.35 - i * 1.46, turn = t / 2.7 - i, n = Math.floor(turn / 4); k = (turn - n * 4) * 2.7;
            for (j = 0; j < 4; j++) {
              var c = COLS[j], q = c.d.length, late = k - j * 0.12;
              if (late < 0.55) {                         // turning over
                var m = Math.round(c.w / 1.1);
                for (var z = 0; z < m; z++) {
                  var h = Math.abs(Math.cos(late * 24 + z * 1.7));
                  pen.part(f, 'box', [c.x - c.w / 2 + (z + 0.5) * c.w / m, y, 0.07], [c.w / m - 0.1, H * h + 0.08, 0.08], (z + Math.floor(k * 18)) % 3 ? '#26272f' : '#d8c890');
                }
              } else pen.part(f, 'box', [c.x, y, 0.05], [c.w, H, 0.1], '#101116', { dec: c.d[((n * (j * 2 + 1) + i * (j + 3) + j) % q + q) % q] });
            }
          }
        }
      };
    });

    /* On the tower: the radar, going round for nobody; the beacon, green and
       white; and on the desk three scopes with something on them. */
    Rigs.register('boneyard_tower', function (spec) {
      var p = spec.p, sc = spec.scopes_path || [];
      return {
        radius: 160,
        draw: function (pen, t) {
          var f = frame(p, t * 1.1), i;
          pen.part(f, 'box', [0, 1.4, 0], [0.9, 2.8, 0.9], GUN, METAL);
          pen.part(f, 'box', [0, 3.8, 0.3], [11, 2.6, 0.5], '#e8e2d6'); pen.part(f, 'box', [0, 3.8, 0.7], [9, 1.7, 0.4], RED);
          pen.part(f, 'box', [0, 3.6, 1.9], [0.3, 0.3, 2.2], GUN); pen.part(f, 'box', [0, 3.6, 3.0], [1.1, 0.8, 0.5], GUN);
          var g = frame([p[0] - 11, p[1] - 3.4, p[2] - 11], t * 0.8);
          pen.part(g, 'box', [0, 0.6, 0], [1.6, 1.2, 1.6], GUN);
          for (i = 0; i < 2; i++) {
            var h = child(g, [0, 1.9, 0], 0, i * Math.PI, 0), c = i ? '#ffffff' : '#4aff8a';
            pen.part(h, 'box', [0, 0, 0.7], [1.3, 1.3, 0.5], c, NEON);
            pen.part(h, 'box', [0, 0, 24], [3, 2.4, 46], c, { m: 'neon', a: 0.08 }); pen.part(h, 'box', [0, 0, 50], [6, 4.4, 96], c, { m: 'neon', a: 0.045 });
          }
          if (pen.away(p) > 60) return;
          for (i = 0; i < sc.length; i++) {
            var q = frame(sc[i], 0);
            pen.part(q, 'cyl', [0, 0, 0], [3.0, 0.14, 3.0], '#0e2a1e'); pen.part(q, 'cyl', [0, 0.02, 0], [1.6, 0.14, 1.6], '#15402c');
            pen.part(child(q, [0, 0.12, 0], 0, t * 1.3 + i, 0), 'box', [0, 0, 0.7], [0.12, 0.06, 1.4], '#5affa0', NEON);
            for (var b = 0; b < 3; b++) {
              var a = hash(b + i * 4) * TAU + t * 0.05, ph = ((t * 1.3 + i - a) % TAU + TAU) % TAU;
              pen.part(q, 'box', [Math.sin(a) * (0.5 + b * 0.35), 0.12, Math.cos(a) * (0.5 + b * 0.35)], [0.16, 0.05, 0.16], ph < 2.4 ? '#c8ffd8' : '#1f6a44', NEON);
            }
          }
        }
      };
    });

    /* Flags on poles, streaming; harder when number two is running. */
    Rigs.register('boneyard_flags', function (spec) {
      var pts = spec.flags_path || [], cols = spec.colours || [RED], st = { at: -100 };
      return {
        radius: 120,
        event: function (kind) { if (kind === 'lure') st.at = Rigs.clock(); },
        draw: function (pen, t) {
          var w = wind(t) * (t - st.at < LURE ? 1.8 : 1);
          for (var i = 0; i < pts.length; i++) {
            var c = cols[i % cols.length], g = frame(pts[i], HALF_PI + wander(t * 0.3, i) * 0.25);
            for (var k = 0; k < 6; k++) {
              g = child(g, [0, 0, k ? 1.1 : 0.2], 0, Math.sin(t * 5 * w - k * 0.9 + i) * 0.16 * (0.4 + k * 0.2), 0);
              pen.part(g, 'box', [0, -0.05 * k, 0.55], [0.1, 3.6, 1.16], k % 2 ? c[1] : c[0]);
            }
          }
        }
      };
    });

    // --------------------------------------------------------- the baggage hall
    /* One piece of luggage in frame ``g`` (its base at the origin). */
    function bag(pen, g, i) {
      var c = CASES[i % CASES.length], w = 1.9 + hash(i) * 0.9, h = 1.3 + hash(i * 3) * 0.7, d = 1.5;
      if (i % 9 === 4) {                                 // a cat, in its box, not pleased
        pen.part(g, 'box', [0, 0.8, 0], [2.2, 1.6, 1.8], '#d8b070');
        pen.part(g, 'box', [0, 0.9, 0.92], [1.5, 0.9, 0.06], '#22242c');
        pen.part(g, 'box', [-0.3, 1.0, 0.96], [0.2, 0.16, 0.04], '#8aff5a', NEON); pen.part(g, 'box', [0.3, 1.0, 0.96], [0.2, 0.16, 0.04], '#8aff5a', NEON);
        return;
      }
      if (i % 9 === 7) {                                 // a surfboard, to a desert
        pen.part(g, 'box', [0, 0.3, 0], [1.4, 0.3, 6.0], '#ff8fb8'); pen.part(g, 'box', [0, 0.32, 0], [0.3, 0.32, 6.02], WHITE);
        return;
      }
      pen.part(g, 'box', [0, h / 2, 0], [w, h, d], c);
      pen.part(g, 'box', [w * 0.28, h / 2, 0], [0.24, h + 0.06, d + 0.06], '#2a2630'); pen.part(g, 'box', [-w * 0.28, h / 2, 0], [0.24, h + 0.06, d + 0.06], '#2a2630');
      pen.part(g, 'box', [0, h + 0.14, 0], [w * 0.3, 0.28, 0.24], '#2a2630');
    }
    Rigs.register('boneyard_carousel', function (spec) {
      var p = spec.p, w = spec.w, d = spec.d, per = 2 * (w + d), n = spec.n || 8;
      return {
        radius: 34,
        draw: function (pen, t) {
          if (pen.away(p) > 90) return;
          for (var i = 0; i < n; i++) {
            var s = ((i + 0.5 * hash(i)) / n * per + t * 2.4) % per, x, z, yaw;
            if (s < w) { x = -w / 2 + s; z = -d / 2; yaw = HALF_PI; } else if (s < w + d) { x = w / 2; z = -d / 2 + s - w; yaw = 0; } else if (s < 2 * w + d) { x = w / 2 - (s - w - d); z = d / 2; yaw = -HALF_PI; } else { x = -w / 2; z = d / 2 - (s - 2 * w - d); yaw = Math.PI; }
            bag(pen, frame([p[0] + x, p[1], p[2] + z], yaw + (hash(i * 5) - 0.5) * 0.5 + (i % 2 ? HALF_PI : 0)), i);
          }
          for (var k = 0; k < 12; k++) {                 // the plates of the belt, going by
            var q = (k / 12 * w + t * 2.4) % w;
            pen.part(frame([p[0] - w / 2 + q, p[1] + 0.03, p[2] - d / 2], 0), 'box', [0, 0, 0], [0.12, 0.05, 3.8], '#4a4a55');
            pen.part(frame([p[0] + w / 2 - q, p[1] + 0.03, p[2] + d / 2], 0), 'box', [0, 0, 0], [0.12, 0.05, 3.8], '#4a4a55');
          }
        }
      };
    });
    Rigs.register('boneyard_belt', function (spec) {
      var p = spec.p, L = spec.x1 - p[0];
      return {
        radius: L,
        draw: function (pen, t) {
          if (pen.away([p[0] + L / 2, p[1], p[2]]) > 90) return;
          for (var i = 0; i < 9; i++) {
            var s = (i / 9 * L + t * 3.4) % L, k = Math.min(1, s / 3, (L - s) / 3);
            bag(pen, child(frame([p[0] + s, p[1], p[2]], 0.3 * (hash(i) - 0.5)), [0, 0, 0], 0, 0, 0, Math.max(0.05, k)), i + 3 + Math.floor((i / 9 * L + t * 3.4) / L) * 9);
          }
        }
      };
    });
    Rigs.register('boneyard_walkway', function (spec) {
      var p = spec.p, L = spec.z1 - p[2];
      return {
        radius: L,
        draw: function (pen, t) {
          if (pen.away([p[0], p[1], p[2] + L / 2]) > 80) return;
          for (var i = 0; i < 12; i++) {
            var z = p[2] + ((i / 12 * L - t * 3.2) % L + L) % L;
            for (var s = -1; s <= 1; s += 2) pen.part(frame([p[0] + s * spec.w * 0.22, p[1], z], s * 0.7), 'box', [0, 0, 0], [spec.w * 0.52, 0.05, 0.5], i % 2 ? '#ffd24e' : '#ff9a4a', NEON);
          }
        }
      };
    });

    /* The flag of Lost Luggage: a pair of shorts. */
    Rigs.register('boneyard_islandflag', function (spec) {
      return {
        radius: 12,
        draw: function (pen, t) {
          var f = frame(spec.p, HALF_PI), a = Math.sin(t * 1.6) * 0.2;
          pen.part(child(f, [0, 0.8, 0.2], 0, a, 0), 'box', [0, 0, 1.4], [0.24, 1.0, 2.8], '#ff6f9f');
          for (var s = 0; s < 2; s++) pen.part(child(f, [0, 0.1, 0.2], 0, a * 1.3 + Math.sin(t * 2.3 + s) * 0.14, 0), 'box', [0, -0.5, 0.75 + s * 1.4], [0.22, 1.5, 1.2], s ? '#ffd76a' : '#ff6f9f');
        }
      };
    });

    // ------------------------------------------------------------ neon, letters
    /* A word as the bars it is bent from: [across, up, wide, tall], in
       letter heights, about its middle. */
    function tubes(word) {
      var out = [], at = 0, i, r, c;
      for (i = 0; i < word.length; i++) {
        var g = GLYPH[word[i]];
        if (!g) { at += 4; continue; }
        var rows = g.split(' '), n = rows[0].length, seen = {};
        for (c = 0; c < n; c++) for (r = 0; r < 7; r++) if (rows[r][c] === '1' && !(r && rows[r - 1][c] === '1')) {
          var h = 1; while (r + h < 7 && rows[r + h][c] === '1') h++;
          if (h > 1) { out.push([at + c + 0.5, 7 - r - h / 2, 0.8, h - 0.2]); for (var j = 0; j < h; j++) seen[(r + j) + ',' + c] = 1; }
        }
        for (r = 0; r < 7; r++) for (c = 0; c < n; c++) if (rows[r][c] === '1' && !(c && rows[r][c - 1] === '1')) {
          var w = 1; while (c + w < n && rows[r][c + w] === '1') w++;
          var need = false; for (var q = 0; q < w; q++) if (!seen[r + ',' + (c + q)]) need = true;
          if (need) out.push([at + c + w / 2, 7 - r - 0.5, w - 0.2, 0.8]);
        }
        at += n + 1;
      }
      var total = at - 1;
      return out.map(function (b) { return [(b[0] - total / 2) / 7, (b[1] - 3.5) / 7, b[2] / 7, b[3] / 7]; });
    }
    Rigs.register('boneyard_neon', function (spec) {
      var f = frame(spec.p, spec.yaw), bars = tubes(spec.word), under = spec.under ? tubes(spec.under) : null, seed = spec.word.length;
      var wide = 0;
      bars.forEach(function (b) { wide = Math.max(wide, Math.abs(b[0]) + b[2] / 2); });
      var H = Math.min(spec.h * 0.74, spec.w * 0.92 / (wide * 2));
      return {
        radius: 60,
        draw: function (pen, t) {
          var out = Math.sin(t * 0.7 + seed) > 0.94 && Math.sin(t * 37) > 0, far = pen.away(spec.p) > 300, i, b;
          for (i = 0; i < bars.length; i++) {
            b = bars[i];
            pen.part(f, 'box', [b[0] * H, b[1] * H, 0.2], [b[2] * H, b[3] * H, 0.24], out ? '#5a2a3a' : spec.c, out ? null : NEON);
          }
          if (!out && !far) pen.part(f, 'box', [0, 0, 0.12], [spec.w * 0.96, spec.h * 0.94, 0.06], spec.c, { m: 'neon', a: 0.14 });
          if (under && !far) {
            var no = Math.sin(t * 1.3) > -0.4;
            for (i = 0; i < under.length; i++) { b = under[i]; pen.part(f, 'box', [b[0] * 1.5, b[1] * 1.5 - 2.3, 0.2], [b[2] * 1.5, b[3] * 1.5, 0.2], no ? spec.c2 : '#4a2a4a', no ? NEON : null); }
          }
          if (spec.big && pen.away(spec.p) < 170) {                        // bulbs chasing round it, and the arrow that says in here
            var n = 34, per = 2 * (spec.w + spec.h);
            for (i = 0; i < n; i++) {
              var s = i / n * per, x, y;
              if (s < spec.w) { x = -spec.w / 2 + s; y = spec.h / 2; } else if (s < spec.w + spec.h) { x = spec.w / 2; y = spec.h / 2 - (s - spec.w); } else if (s < 2 * spec.w + spec.h) { x = spec.w / 2 - (s - spec.w - spec.h); y = -spec.h / 2; } else { x = -spec.w / 2; y = -spec.h / 2 + (s - 2 * spec.w - spec.h); }
              var lit = (i + Math.floor(t * 6)) % 3 === 0;
              pen.part(f, 'box', [x, y, 0.3], [0.42, 0.42, 0.42], lit ? '#fff2b0' : '#8a6a3a', lit ? NEON : null);
            }
          }
        }
      };
    });

    /* Bulbs on a wire, house to house. */
    Rigs.register('boneyard_bulbs', function (spec) {
      var pts = spec.runs_path || [], COL = ['#ffcf4a', '#ff6a5a', '#5ae0d0', '#ff8fd0', '#fff2c8'];
      return {
        radius: 70,
        draw: function (pen, t) {
          for (var r = 0; r + 1 < pts.length; r += 2) {
            var a = pts[r], b = pts[r + 1], last = null, d = pen.away(a), n = d < 60 ? 7 : 4;
            if (d > 150) continue;
            for (var i = 0; i <= n; i++) {
              var u = i / n, dip = Math.sin(u * Math.PI);
              var q = [a[0] + (b[0] - a[0]) * u + Math.sin(t * 1.1 + r + u * 3) * 0.35 * dip, a[1] + (b[1] - a[1]) * u - dip * 1.7, a[2] + (b[2] - a[2]) * u];
              if (last) pen.rod(last, q, 0.09, '#3a3440', null, 'box');
              if (i && i < n) {
                var dim = hash(i + r * 3) < 0.12 && Math.sin(t * 9 + i) > 0;
                pen.part(frame(q, 0), 'box', [0, -0.42, 0], [0.46, 0.56, 0.46], dim ? '#6a5a4a' : COL[(i + r) % 5], dim ? null : NEON);
              }
              last = q;
            }
          }
        }
      };
    });

    // ------------------------------------------------------ the town's interiors
    Rigs.register('boneyard_jukebox', function (spec) {
      var f = frame(spec.p, spec.yaw), st = { heard: 0 }, C = ['#ff4a6a', '#ffcf4a', '#4af0e0', '#c86aff'];
      return {
        radius: 24,
        update: function (dt, t, ctx) { if (t - st.heard > 9 && ctx.sound && viewerNear(ctx, spec.p, 22)) { st.heard = t; ctx.sound('ll_boneyard_juke', spec.p, 0.6); } },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 60) return;
          for (var k = 0; k < 4; k++) {
            var c = C[(k + Math.floor(t * 2)) % 4], w = 1.45 - k * 0.3, y = 0.9 - k * 0.12;
            for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * w, y - 0.9, 0.05 + k * 0.03], [0.2, 2.4 - k * 0.2, 0.1], c, NEON);
            pen.part(f, 'box', [0, y + 0.4, 0.05 + k * 0.03], [w * 2, 0.2, 0.1], c, NEON);
          }
          for (k = 0; k < 6; k++) pen.part(f, 'box', [-0.35 + (k % 2) * 0.7, -2.4 + ((t * 0.6 + k / 6) % 1) * 2.2, 0.12], [0.2, 0.2, 0.1], '#ffffff', NEON);
          pen.part(child(f, [0, 0.2, 0.14], 0, 0, t * 2.4), 'box', [0, 0, 0], [0.7, 0.7, 0.06], '#22242c'); pen.part(child(f, [0, 0.2, 0.18], 0, 0, t * 2.4), 'box', [0.2, 0, 0], [0.16, 0.16, 0.04], '#ffcf4a');
        }
      };
    });

    Rigs.register('boneyard_dancefloor', function (spec) {
      var p = spec.p, NX = 5, NZ = 4, C = ['#ff4ad0', '#58d8ff', '#ffd23e', '#8a5aff', '#4aff9a', '#ff6a3a'], tw = spec.w / NX, td = spec.d / NZ;
      return {
        radius: 24,
        draw: function (pen, t) {
          if (pen.away(p) > 110) return;
          var beat = Math.floor(t * 2.2), k = t * 2.2 - beat;
          for (var i = 0; i < NX; i++) for (var j = 0; j < NZ; j++) {
            var c = C[Math.floor(hash(i * 7 + j * 13 + beat * 3) * 6) % 6], on = hash(i * 3 + j * 5 + beat * 11) > 0.3;
            pen.part(frame([p[0] - spec.w / 2 + (i + 0.5) * tw, p[1], p[2] - spec.d / 2 + (j + 0.5) * td], 0), 'box', [0, 0, 0], [tw - 0.24, 0.06, td - 0.24], on ? c : '#3a2a5a', on ? { m: 'neon', a: 0.98 - k * 0.35 } : null);
          }
        }
      };
    });
    Rigs.register('boneyard_reels', function (spec) {
      var f = frame(spec.p, spec.yaw);
      return {
        radius: 24,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 80) return;
          for (var s = -1; s <= 1; s += 2) {
            var g = child(f, [s * 7, 0, 0], 0, 0, -t * (s > 0 ? 1.3 : 0.9));
            pen.part(g, 'cyl', [0, 0, 0], [8, 0.24, 8], '#dfe3ea', { rx: HALF_PI, m: 'metal' }); pen.part(g, 'cyl', [0, 0, 0.1], [s > 0 ? 6.6 : 4.6, 0.2, s > 0 ? 6.6 : 4.6], '#3a2418', { rx: HALF_PI });
            for (var k = 0; k < 3; k++) pen.part(child(g, [0, 0, 0.26], 0, 0, k * TAU / 3), 'box', [0, 2.2, 0], [1.3, 3.2, 0.1], '#dfe3ea');
            pen.part(g, 'cyl', [0, 0, 0.3], [1.6, 0.2, 1.6], '#ff7a1a', { rx: HALF_PI });
          }
          pen.rod(point(f, [-7, -3.4, 0.2]), point(f, [7, -3.6, 0.2]), 0.16, '#3a2418', null, 'box');
          for (k = 0; k < 9; k++) {                      // the level: how close to the ground the last words were
            var h = 0.4 + 2.2 * Math.abs(Math.sin(t * (3 + k * 0.37) + k * 2));
            pen.part(f, 'box', [-2 + k * 0.5, -1 + h / 2, 0.1], [0.36, h, 0.1], h > 1.9 ? '#ff4a3a' : '#4aff8a', NEON);
          }
        }
      };
    });
    Rigs.register('boneyard_mirrorball', function (spec) {
      var p = spec.p;
      return {
        radius: 30,
        draw: function (pen, t) {
          if (pen.away(p) > 90) return;
          var f = frame(p, t * 0.6), k;
          pen.rod([p[0], spec.top, p[2]], [p[0], p[1] + 1.4, p[2]], 0.14, GUN, null, 'box');
          for (k = 0; k < 3; k++) pen.part(f, 'box', [0, 0, 0], [2.4, 2.4, 2.4], k % 2 ? '#dfe3ea' : '#ffffff', { ry: k * 0.52, rx: k * 0.4, m: 'metal' });
          for (k = 0; k < 16; k++) {
            var a = t * 0.6 + k * 2.399, r = 5 + (k % 5) * 2.6, x = p[0] + Math.cos(a) * r, z = p[2] + Math.sin(a) * r;
            pen.part(frame([clamp(x, p[0] - 17, p[0] + 10), p[1] - 17.4, clamp(z, p[2] - 9, p[2] + 9)], a), 'box', [0, 0, 0], [0.9, 0.05, 0.6], ['#ffffff', '#ffb0f0', '#b0e8ff'][k % 3], { m: 'neon', a: 0.8 });
          }
        }
      };
    });
    Rigs.register('boneyard_telly', function (spec) {
      var f = frame(spec.p, spec.yaw), CARD = txt('WEATHER: ORANGE', '#e2452f', '#ffe9b0', 1.1);
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 50) return;
          var snow = (t % 9) < 4;
          pen.part(f, 'box', [0, 0, 0], [2.2, 2.0, 0.08], snow ? '#6a7080' : '#ffffff', snow ? NEON : { m: 'neon', dec: CARD });
          if (snow) for (var k = 0; k < 9; k++) pen.part(f, 'box', [(hash(k + Math.floor(t * 18)) - 0.5) * 2, (hash(k * 3 + Math.floor(t * 18)) - 0.5) * 1.8, 0.06], [0.5, 0.1, 0.04], '#f0f2f6', NEON);
        }
      };
    });

    /* The simulator: severe turbulence, on six rams, for ever. */
    Rigs.register('boneyard_simulator', function (spec) {
      var p = spec.p, st = { heard: 0 }, SIGN = txt('FLY IT YOURSELF 25c', '#f2b02e', '#26242c', 3);
      return {
        radius: 30,
        update: function (dt, t, ctx) { if (t - st.heard > 3.7 && ctx.sound && viewerNear(ctx, p, 26)) { st.heard = t; ctx.sound('ll_boneyard_servo', p, 0.5); } },
        draw: function (pen, t) {
          if (pen.away(p) > 260) return;
          var f = child(frame([p[0] + wander(t * 2.2, 1) * 0.5, p[1] + 6.6 + wander(t * 2.7, 2) * 0.8, p[2]], wander(t * 1.1, 3) * 0.1), [0, 0, 0], wander(t * 1.7, 5) * 0.16, 0, wander(t * 1.9, 6) * 0.2);
          for (var k = 0; k < 6; k++) {
            var a = k * TAU / 6, b = a + (k % 2 ? 0.5 : -0.5);
            var lo = [p[0] + Math.cos(a) * 4.8, p[1] + 0.2, p[2] + Math.sin(a) * 4.8], hi = point(f, [Math.cos(b) * 3.2, -2.4, Math.sin(b) * 3.2]), mid = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2];
            pen.rod(lo, mid, 0.8, RED, null, 'box'); pen.rod(mid, hi, 0.45, CHROME, METAL, 'box');
          }
          pen.part(f, 'box', [0, 0.6, 0], [8, 5.8, 9], WHITE); pen.part(f, 'box', [0, 3.7, 0], [6.4, 0.8, 7.4], '#d8262e');
          pen.part(f, 'box', [0, 0.4, 0], [8.1, 0.9, 9.1], '#d8262e');
          pen.part(f, 'box', [0, 1.9, 4.55], [6.6, 2.2, 0.12], ['#8ad0ff', '#8ad0ff', '#ffffff', '#3a4a7a'][Math.floor(t * 3) % 4], NEON);
          pen.part(f, 'box', [0, -1.2, 4.56], [6.6, 1.5, 0.1], GOLD, { dec: SIGN });
          pen.part(f, 'box', [0, 4.6, 0], [0.8, 1, 0.8], (t % 1) < 0.5 ? '#ff4a3a' : '#5a1a1a', (t % 1) < 0.5 ? NEON : null);
        }
      };
    });

    // ------------------------------------------------------------ the pool, the garden
    Rigs.register('boneyard_pool', function (spec) {
      var p = spec.p, w = spec.w, d = spec.d;
      function raft(pen, x, z, c, a, y) {
        var f = child(frame([p[0] + x, p[1] + y, p[2] + z], a), [0, 0, 0], Math.sin(a * 7) * 0.04, 0, 0);
        for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [0, 0.35, s * 2.2], [5.6, 0.9, 1.1], c); pen.part(f, 'box', [s * 2.4, 0.35, 0], [1.1, 0.9, 3.4], c); }
        pen.part(f, 'box', [0, 0.1, 0], [4.4, 0.3, 3.6], '#3a3a4a');
        return f;
      }
      return {
        radius: 26,
        draw: function (pen, t) {
          if (pen.away(p) > 240) return;
          for (var i = 0; i < 16; i++) {                 // the sun, in pieces
            var x = (((hash(i) + t * 0.012) % 1) - 0.5) * w, z = (hash(i * 3) - 0.5) * d, k = Math.max(0, Math.sin(t * 1.5 + i * 1.7));
            pen.part(frame([p[0] + x, p[1], p[2] + z], 0), 'box', [0, 0, 0], [1 + k * 2.4, 0.04, 0.22], '#fff6d8', { m: 'neon', a: 0.75 * k });
          }
          raft(pen, Math.sin(t * 0.11) * w * 0.26, Math.cos(t * 0.09) * d * 0.22, '#ffcf1f', t * 0.05, Math.sin(t * 1.2) * 0.1);
          var g = raft(pen, Math.sin(t * 0.08 + 3) * w * 0.3, Math.cos(t * 0.1 + 2) * d * 0.24, '#ff7a1a', -t * 0.04, Math.sin(t * 1.1 + 1) * 0.1);
          pen.part(g, 'box', [0, 2.0, 0], [0.16, 3.4, 0.16], CHROME); pen.part(g, 'box', [0.02, 3.0, 0.9], [0.1, 1.5, 1.8], '#ffffff', { ry: Math.sin(t * 2) * 0.2 });
          var u = frame([p[0] + Math.sin(t * 0.17 + 1) * w * 0.38, p[1] + 0.3 + Math.sin(t * 1.7) * 0.08, p[2] + Math.sin(t * 0.13) * d * 0.36], t * 0.2);
          pen.part(u, 'box', [0, 0.2, 0], [1.1, 0.8, 1.5], '#ffd83a'); pen.part(u, 'box', [0, 0.95, 0.4], [0.7, 0.7, 0.7], '#ffd83a'); pen.part(u, 'box', [0, 0.85, 0.85], [0.44, 0.2, 0.3], '#ff7a1a');
        }
      };
    });

    Rigs.register('boneyard_flowers', function (spec) {
      var pts = spec.flowers_path || [], PET = [['#ff5a7a', '#ff9ab0'], ['#ffcf3a', '#fff0a0'], ['#5ad0ff', '#c0f0ff'], ['#c87aff', '#ecc8ff'], ['#ff8a3a', '#ffd0a0']];
      return {
        radius: 40,
        draw: function (pen, t) {
          var d = pen.away(spec.p);
          if (d > 300) return;
          var w = wind(t);
          for (var i = 0; i < pts.length; i++) {
            var c = PET[(i * 3 + Math.floor(i / 5)) % 5], n = i % 3 ? 3 : 4, r = 1.9 + hash(i) * 1.1, lean = Math.sin(t * 1.1 + i) * 0.08 * w;
            var f = child(frame(pts[i], -HALF_PI + wander(t * 0.4, i) * 0.4), [0, 0, 0.3], -0.16 + lean, 0, 0), a = t * (1.2 + hash(i * 5) * 2.2) + i;
            for (var b = 0; b < n; b++) {
              var g = child(f, [0, 0, 0], 0, 0, a + b * TAU / n);
              pen.part(g, 'box', [0, r * 0.56, 0], [0.7, r, 0.14], c[0], { ry: 0.35 }); if (d < 90) pen.part(g, 'box', [0, r * 1.02, 0.02], [0.72, r * 0.18, 0.16], c[1], { ry: 0.35 });
            }
            pen.part(f, 'box', [0, 0, 0.15], [0.75, 0.75, 0.6], '#ffe28a', { rz: a });
          }
        }
      };
    });
    Rigs.register('boneyard_fountain', function (spec) {
      var p = spec.p;
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(p) > 160) return;
          pen.part(frame(p, 0), 'box', [0, 1.3, 0], [0.5, 2.6, 0.5], CHROME, METAL);
          for (var i = 0; i < 18; i++) {
            var u = (t * 0.8 + i / 18) % 1, a = i * 2.399, r = u * 2.7;
            pen.part(frame([p[0] + Math.cos(a) * r, p[1] + 2.8 + u * 3.2 - u * u * 6, p[2] + Math.sin(a) * r], a), 'box', [0, 0, 0], [0.24, 0.5, 0.24], '#d8f8ff', { m: 'neon', a: 0.85 });
          }
        }
      };
    });

    /* On the mast at the crossing: a biplane for a weathercock. */
    Rigs.register('boneyard_vane', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          var f = child(frame(spec.p, -HALF_PI + wander(t * 0.3, 2) * 0.7), [0, 0, 0], Math.sin(t * 1.3) * 0.06, 0, Math.sin(t * 0.9) * 0.1);
          pen.part(f, 'box', [0, 1.0, 0], [1.1, 1.2, 5.6], RED); pen.part(f, 'box', [0, 1.0, 3.0], [1.3, 1.4, 0.8], CHROME, METAL);
          pen.part(f, 'box', [0, 0.6, 0.9], [8.4, 0.2, 1.7], WHITE); pen.part(f, 'box', [0, 2.7, 1.1], [8.8, 0.2, 1.7], WHITE);
          for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 3, 1.65, 0.5], [0.12, 2, 0.12], '#7a4a2a'); pen.part(f, 'box', [s * 3, 1.65, 1.6], [0.12, 2, 0.12], '#7a4a2a'); }
          pen.part(f, 'box', [0, 1.2, -2.7], [3.2, 0.16, 1.1], WHITE); pen.part(f, 'box', [0, 2.0, -2.8], [0.16, 1.6, 1.1], GOLD);
          pen.part(child(f, [0, 1.0, 3.55], 0, 0, t * 15 * wind(t)), 'box', [0, 0, 0], [0.3, 3.4, 0.12], '#7a4a2a');
          pen.part(f, 'box', [0, 1.9, -0.3], [0.8, 0.6, 0.8], '#e8d9b8');
        }
      };
    });

    /* A line of washing: uniforms, mostly. */
    Rigs.register('boneyard_washing', function (spec) {
      var p = spec.p, L = spec.x1 - p[0], n = spec.n || 5, C = [['#d8262e', '#f2b52e'], ['#2b41b0', '#ffffff'], ['#ff8fb8', '#ffffff'], ['#f7f3ea', '#1c2433'], ['#5b3ba2', '#ffd76a'], ['#ffc21f', '#f28a1c']];
      return {
        radius: L,
        draw: function (pen, t) {
          if (pen.away([p[0] + L / 2, p[1], p[2]]) > 170) return;
          var last = null, i;
          for (i = 0; i <= 6; i++) { var q = [p[0] + L * i / 6, p[1] - Math.sin(i / 6 * Math.PI) * 0.7, p[2]]; if (last) pen.rod(last, q, 0.08, '#3a3440', null, 'box'); last = q; }
          var w = wind(t);
          for (i = 0; i < n; i++) {
            var u = (i + 0.7) / (n + 0.4), c = C[(i * 2 + n) % 6], a = Math.sin(t * 2.1 * w + i * 1.3) * 0.22 * w;
            var f = child(frame([p[0] + L * u, p[1] - Math.sin(u * Math.PI) * 0.7, p[2]], 0), [0, 0, 0], a, 0, 0);
            if (i % 3 === 2) { for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.42, -1.5, 0], [0.66, 2.8, 0.2], c[0]); pen.part(f, 'box', [0, -0.25, 0], [1.5, 0.5, 0.22], c[1]); } else {
              pen.part(f, 'box', [0, -1.1, 0], [1.5, 2.1, 0.22], c[0]); pen.part(f, 'box', [0, -1.1, 0.02], [0.16, 2.0, 0.24], c[1]);
              pen.part(f, 'box', [-1.0, -0.55, 0], [0.7, 0.9, 0.2], c[0]); pen.part(f, 'box', [1.0, -0.55, 0], [0.7, 0.9, 0.2], c[0]);
            }
          }
        }
      };
    });

    // --------------------------------------------------------------- St. Elmo's
    /* The bell is a jet's spinner.  It rings itself on the minute, and for
       every wave. */
    Rigs.register('boneyard_bell', function (spec) {
      var p = spec.p, st = { at: -100, n: -1 };
      function toll(ctx, t) { st.at = t; if (ctx && ctx.sound) ctx.sound('ll_boneyard_bell', p, 0.9); }
      return {
        radius: 40,
        event: function (kind, msg, ctx) { if (kind === 'wave') toll(ctx, Rigs.clock()); },
        update: function (dt, t, ctx) { var n = Math.floor(t / 60); if (n !== st.n) { if (st.n >= 0 && viewerNear(ctx, p, 150)) toll(ctx, t); st.n = n; } },
        draw: function (pen, t) {
          if (pen.away(p) > 90) return;
          var u = t - st.at, a = u < 9 ? Math.sin(u * 3.6) * 0.5 * Math.exp(-u * 0.35) : Math.sin(t * 0.8) * 0.02;
          var f = child(frame(p, 0), [0, 0, 0], a, 0, 0);
          pen.part(f, 'box', [0, -1, 0], [0.5, 2, 0.5], '#7a4a2a');
          [[3.0, 1.2, -2.4], [4.2, 1.4, -3.6], [5.2, 1.4, -5.0], [6.0, 0.8, -6.0]].forEach(function (s, i) { pen.part(f, 'box', [0, s[2], 0], [s[0], s[1], s[0]], i % 2 ? '#e0a83a' : '#f2c05a', METAL); });
          pen.part(child(f, [0, -4, 0], -a * 1.6, 0, 0), 'box', [0, -2.4, 0], [0.9, 1.2, 0.9], GUN);
        }
      };
    });

    /* The rose window: a turbofan with the light behind it, one blade a
       colour, and the colours going round on the floor. */
    Rigs.register('boneyard_rose', function (spec) {
      var p = spec.p, f = frame(p, spec.yaw), C = ['#ff5a3a', '#ffc21f', '#3ac8a8', '#58a8ff', '#c86aff', '#ff6fb0'];
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(p) > 90) return;
          var a = t * 0.16, b, g;
          pen.part(f, 'cyl', [0, 0, 0], [12.6, 0.2, 12.6], '#e0a83a', { rx: HALF_PI, m: 'metal' }); pen.part(f, 'cyl', [0, 0, 0.08], [11.6, 0.2, 11.6], '#2a1a3a', { rx: HALF_PI });
          for (b = 0; b < 12; b++) {
            g = child(f, [0, 0, 0.22], 0, 0, a + b * TAU / 12);
            pen.part(g, 'box', [0, 3.5, 0], [1.5, 3.9, 0.12], C[b % 6], NEON); pen.part(g, 'box', [0, 1.6, 0.02], [0.7, 1.6, 0.12], C[(b + 3) % 6], NEON);
          }
          pen.part(f, 'box', [0, 0, 0.3], [1.8, 1.8, 0.3], '#ffe6a0', { m: 'neon', rz: a });
          for (b = 0; b < 9; b++) {                      // and on the aisle
            var q = a * 1.4 + b * TAU / 9;
            pen.part(frame([p[0] + Math.cos(q) * (1.4 + b % 3), p[1] - 6.3, p[2] - 9 - Math.sin(q) * 3.6 - (b % 3) * 3], q), 'box', [0, 0, 0], [1.4, 0.05, 1.0], C[b % 6], { m: 'neon', a: 0.4 });
          }
        }
      };
    });
    Rigs.register('boneyard_organ', function (spec) {
      var p = spec.p, st = { at: -100, n: -1 };
      return {
        radius: 24,
        update: function (dt, t, ctx) { var n = Math.floor(t / 23); if (n !== st.n) { st.n = n; if (viewerNear(ctx, p, 34)) { st.at = t; if (ctx.sound) ctx.sound('ll_boneyard_organ', p, 0.8); } } },
        draw: function (pen, t) {
          if (pen.away(p) > 50) return;
          var u = t - st.at;
          for (var k = 0; k < (spec.n || 7); k++) {
            var h = 8.0 + (3 - Math.abs(k - 3)) * 1.7, on = u < 3.8 && (Math.floor(u / 0.9) + k) % 3 === 0;
            pen.part(frame([p[0], p[1] - 9 + h, p[2] + k * 1.7], 0), 'box', [0, 0.05, 0], [0.9, 0.1, 0.9], on ? '#ffe28a' : '#2a2430', on ? NEON : null);
            if (on) { var q = (u * 1.6 + k * 0.3) % 1; pen.part(frame([p[0], p[1] - 8.8 + h + q * 2.6, p[2] + k * 1.7], k), 'box', [0, 0, 0], [0.7 + q, 0.7, 0.7 + q], '#ffffff', { a: 0.4 * (1 - q) }); }
          }
        }
      };
    });

    // ---------------------------------------------------------- the wreckers' yard
    Rigs.register('boneyard_shear', function (spec) {
      var p = spec.p, w = spec.w, PERIOD = 15, st = { n: -1 };
      return {
        radius: 70,
        update: function (dt, t, ctx) { var u = t % PERIOD, n = Math.floor((t - 9.4) / PERIOD); if (n !== st.n) { st.n = n; if (ctx.sound && viewerNear(ctx, p, 190)) ctx.sound('ll_boneyard_shear', p, 1); } },
        draw: function (pen, t) {
          var u = t % PERIOD, k = u < 8.6 ? smooth(u / 7) : (u < 9 ? 1 + Math.sin((u - 8.6) * 30) * 0.004 : Math.max(0, 1 - (u - 9) * (u - 9) * 6.2));
          var y = spec.low + (spec.top - 11 - spec.low) * k, f = frame([p[0], y, p[2]], 0), i;
          pen.part(f, 'box', [0, 6.4, 0], [2.4, 8, w], '#5a6270', METAL);
          pen.part(f, 'box', [0, 1.6, 0], [1.4, 2.4, w], CHROME, METAL);
          for (i = 0; i < 9; i++) pen.part(f, 'box', [0, 0.4 + Math.abs(i - 4) * 0.12, -w / 2 + (i + 0.5) * w / 9], [0.7, 0.9, w / 9 - 0.1], '#ffffff', METAL);
          for (i = -2; i <= 2; i++) pen.part(f, 'box', [1.24, 6.4, i * w / 5], [0.1, 5, 2.2], i % 2 ? '#26242c' : GOLD, { rx: 0.5 });
          for (i = -1; i <= 1; i += 2) pen.rod([p[0], y + 10, p[2] + i * w * 0.3], [p[0], spec.top + 1, p[2] + i * w * 0.3], 0.9, CHROME, METAL, 'box');
          var s = u - 9.42;
          if (s > 0 && s < 0.8) for (i = 0; i < 22; i++) {
            var a = hash(i) * TAU, v = 6 + hash(i * 3) * 16;
            pen.part(frame([p[0] + Math.cos(a) * v * s, 2.4 + (6 + hash(i * 5) * 14) * s - 22 * s * s, p[2] + (hash(i * 7) - 0.5) * w], a), 'box', [0, 0, 0], [0.3, 0.3, 0.9], i % 2 ? '#fff2b0' : '#ffb03a', { m: 'neon', a: 1 - s * 1.2 });
          }
        }
      };
    });

    /* On the crane: a slice of Flamingo Air, going somewhere, slowly. */
    Rigs.register('boneyard_crane', function (spec) {
      var p = spec.p;
      return {
        radius: 90,
        draw: function (pen, t) {
          var x = p[0] + Math.sin(t * 0.07) * 13, len = 25 + Math.sin(t * 0.05 + 1) * 4, a = Math.sin(t * 0.75) * 0.075, b = Math.sin(t * 0.61 + 1) * 0.06, s;
          pen.part(frame([x, p[1] + 0.2, p[2]], 0), 'box', [0, 0, 0], [5, 1.6, 5.4], GUN, METAL);
          var f = child(frame([x, p[1] - 0.6, p[2]], 0), [0, 0, 0], a, 0, b);
          for (s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.8, -len / 2, 0], [0.24, len, 0.24], '#26242c');
          var g = child(f, [0, -len, 0], 0, t * 0.12, 0);
          pen.part(g, 'box', [0, 0.4, 0], [2.4, 1.8, 2.4], GOLD);
          for (s = -1; s <= 1; s += 2) { pen.rod(point(g, [0, -0.4, 0]), point(g, [s * 5, -5, 0]), 0.24, '#26242c', null, 'box'); }
          var h = child(g, [0, -13, 0], 0, 0, Math.sin(t * 0.5) * 0.05);
          for (s = -1; s <= 1; s += 2) {
            pen.part(h, 'box', [s * 8.6, -2.6, 0], [1.2, 4, 6], '#ffb7d0'); pen.part(h, 'box', [s * 8.6, 1.0, 0], [1.24, 3.2, 6.1], '#f2487f'); pen.part(h, 'box', [s * 8.6, 3.9, 0], [1.2, 2.6, 6], '#ff8fb8');
            pen.part(h, 'box', [s * 6.6, 6.2, 0], [3.4, 2, 5.9], '#ff8fb8'); pen.part(h, 'box', [s * 5.8, -4.0, 0], [4.4, 0.4, 5.8], '#c9607f');
          }
          pen.part(h, 'box', [0, 7.6, 0], [11.6, 1.2, 6], '#ff8fb8'); pen.part(h, 'box', [0, -4.8, 0], [16, 1.2, 6], '#c9cdd6', METAL);
          pen.part(h, 'box', [5.6, -2.9, 0.4], [3.6, 1.7, 2.7], '#19a8a0'); pen.part(h, 'box', [5.6, -1.4, -1.3], [3.6, 4.4, 1.0], '#148a84');
        }
      };
    });

    // ------------------------------------------------------------------ the yetis
    /* A yeti, in blocks, feet at the origin, facing +z, ten high at scale
       one: ``o`` is what it is doing (wave: 0..1, look: a yaw, blink). */
    function yeti(pen, f, o) {
      var FUR = '#ffffff', SH = '#dcecf6', FACE = '#58b6dd', DK = '#20588a', s, i;
      for (s = -1; s <= 1; s += 2) {
        pen.part(f, 'box', [s * 1.25, 1.3, 0], [1.9, 2.6, 2.0], SH); pen.part(f, 'box', [s * 1.3, 0.35, 0.6], [2.2, 0.7, 3.0], FACE);
      }
      var B = child(f, [0, 2.6, 0], o.lean || 0, 0, o.sway || 0);
      pen.part(B, 'box', [0, 2.0, 0], [5.0, 4.2, 3.2], FUR); pen.part(B, 'box', [0, 1.6, 1.62], [3.0, 2.8, 0.12], SH);
      for (i = 0; i < 4; i++) pen.part(B, 'box', [-1.8 + i * 1.2, -0.25, 0], [1.0, 0.7 + (i % 2) * 0.3, 3.24], SH);
      var up = o.wave || 0;
      var L = child(B, [2.7, 3.6, 0], 0, 0, 0.2 + 2.3 * up + Math.sin(o.t * 6) * 0.35 * up), R = child(B, [-2.7, 3.6, 0], Math.sin(o.t * 1.3) * 0.15, 0, -0.18);
      [L, R].forEach(function (a) { pen.part(a, 'box', [0, -1.8, 0], [1.6, 4.2, 1.8], FUR); pen.part(a, 'box', [0, -4.2, 0], [1.7, 1.1, 1.7], FACE); });
      var H = child(B, [0, 4.1, 0.2], o.nod || 0, o.look || 0, 0);
      pen.part(H, 'box', [0, 1.5, 0], [4.0, 3.2, 3.2], FUR); pen.part(H, 'box', [0, 3.3, 0], [2.8, 0.8, 2.4], SH);
      pen.part(H, 'box', [0, 1.3, 1.64], [2.9, 2.2, 0.16], FACE);
      for (s = -1; s <= 1; s += 2) {
        if (!o.blink) { pen.part(H, 'box', [s * 0.72, 1.85, 1.76], [0.75, 0.75, 0.1], '#ffffff', o.glow ? NEON : null); pen.part(H, 'box', [s * 0.72 + (o.eye || 0), 1.8, 1.83], [0.34, 0.4, 0.08], '#1c2433'); }
        pen.part(H, 'box', [s * 0.78, 2.45, 1.8], [1.0, 0.24, 0.16], DK, { rz: -s * 0.18 }); pen.part(H, 'box', [s * 0.62, 0.45, 1.8], [0.3, 0.5, 0.12], '#ffffff');
      }
      pen.part(H, 'box', [0, 0.65, 1.76], [1.8, 0.5, 0.1], DK);
      if (o.cap) { pen.part(H, 'box', [0, 3.9, 0], [3.0, 0.9, 2.8], DK); pen.part(H, 'box', [0, 3.6, 1.9], [2.8, 0.24, 1.3], DK); pen.part(H, 'box', [0, 3.95, 1.45], [0.9, 0.6, 0.1], GOLD); }
      if (o.scarf) { pen.part(B, 'box', [0, 4.2, 0.1], [4.2, 0.7, 3.4], RED); pen.part(child(B, [1.2, 4.1, 1.8], 0.1, 0, Math.sin(o.t * 2) * 0.2), 'box', [0, -1.2, 0], [0.9, 2.4, 0.2], RED); }
    }
    Rigs.register('boneyard_yeti', function (spec) {
      return {
        radius: 24, blocks: true,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 420) return;
          yeti(pen, child(frame(spec.p, spec.yaw), [0, 0, 0], 0, 0, 0, 1.02), { t: t, wave: smooth(Math.sin(t * 0.6) * 2 + 0.9), sway: Math.sin(t * 1.2) * 0.05, look: Math.sin(t * 0.4) * 0.4, blink: (t % 4.3) < 0.14, cap: true, scarf: true });
        }
      };
    });
    /* The one in the ice.  It only looks at you when you look at it. */
    Rigs.register('boneyard_iceyeti', function (spec) {
      var st = { look: 0 };
      return {
        radius: 14, blocks: true,
        update: function (dt, t, ctx) {
          var v = ctx.viewer ? ctx.viewer() : null, want = 0;
          if (v && v.eye) { want = Math.atan2(v.eye[0] - spec.p[0], v.eye[2] - spec.p[2]) - spec.yaw; while (want > Math.PI) want -= TAU; while (want < -Math.PI) want += TAU; }
          st.look = approach(st.look, clamp(want, -1, 1), 1.2, dt);
        },
        draw: function (pen, t) {
          if (pen.away(spec.p) > 60) return;
          yeti(pen, child(frame(spec.p, spec.yaw), [0, 0, 0], 0, 0, 0, 0.74), { t: 0, wave: 0, look: st.look * 0.25, eye: st.look * 0.2, blink: (t % 6.1) < 0.18, glow: true });
          for (var i = 0; i < 6; i++) { var u = (t * 0.16 + hash(i)) % 1; pen.part(frame([spec.p[0] + (hash(i * 3) - 0.5) * 8, spec.p[1] + 8.2 + u * 2.6, spec.p[2] + (hash(i * 5) - 0.5) * 8], i), 'box', [0, 0, 0], [1.4 + u, 0.5, 1.4 + u], '#ffffff', { a: 0.25 * (1 - u) }); }
        }
      };
    });

    // ------------------------------------------------------------- odds and ends
    Rigs.register('boneyard_scope', function (spec) {
      return {
        radius: 10,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 140) return;
          var f = child(frame([spec.p[0], spec.p[1] + 3.4, spec.p[2]], spec.yaw + Math.sin(t * 0.23) * 0.5), [0, 0, 0], Math.sin(t * 0.31) * 0.1, 0, 0);
          pen.part(f, 'box', [0, 1.1, 0], [1.7, 1.7, 2.2], TEAL, METAL);
          for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.42, 1.25, 1.4], [0.6, 0.6, 0.9], CHROME, METAL); pen.part(f, 'box', [s * 0.42, 1.25, 1.87], [0.4, 0.4, 0.06], '#ffb060', NEON); }
          pen.part(f, 'box', [0, 0.5, -1.15], [0.7, 0.5, 0.1], GOLD);
        }
      };
    });
    Rigs.register('boneyard_dish', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 240) return;
          var g = Math.floor(t / 13), k = smooth((t / 13 - g) * 4), yaw = hash(g) * TAU * (1 - k) + hash(g + 1) * TAU * k;
          pen.part(frame(spec.p, 0), 'box', [0, 0.9, 0], [0.8, 1.8, 0.8], GUN);
          var f = child(frame(spec.p, yaw), [0, 2.6, 0], -0.6, 0, 0);
          pen.part(f, 'box', [0, 0, 0], [5.6, 4, 0.4], '#efe6d6'); pen.part(f, 'box', [0, 0, 0.04], [4, 5.6, 0.4], '#efe6d6'); pen.part(f, 'box', [0, 0, 1.4], [0.2, 0.2, 2.6], GUN); pen.part(f, 'box', [0, 0, 2.7], [0.8, 0.8, 0.5], RED);
        }
      };
    });
    /* The mills behind the shed: a wing to a blade. */
    Rigs.register('boneyard_windmills', function (spec) {
      var pts = spec.mills_path || [], r = spec.r || 18, st = { a: 0 }, C = ['#d8262e', '#2b41b0', '#f2487f', '#1aa7b4', '#ffc21f', '#5b3ba2', '#16a27a', '#ff7a2a', '#f7f3ea'];
      return {
        radius: 400,
        update: function (dt, t) { st.a += dt * wind(t) * 0.42; },
        draw: function (pen) {
          for (var i = 0; i < pts.length; i++) {
            var f = frame(pts[i], -HALF_PI), far = pen.away(pts[i]) > 420;
            pen.part(f, 'box', [0, 0, 0.5], [2.6, 2.6, 2.2], RED, { rz: st.a });
            for (var b = 0; b < 3; b++) {
              var g = child(f, [0, 0, 0.9], 0, 0, st.a * (1 + i * 0.07) + i * 0.7 + b * TAU / 3);
              pen.part(g, 'box', [0.2, r * 0.24, 0], [2.9, r * 0.42, 0.5], '#c9cdd6', { m: 'metal', ry: 0.16 });
              pen.part(g, 'box', [0.5, r * 0.6, 0.04], [2.2, r * 0.34, 0.4], '#dfe3ea', { m: 'metal', ry: 0.16 });
              pen.part(g, 'box', [0.8, r * 0.88, 0.08], [1.6, r * 0.24, 0.32], C[(i * 3 + b) % 9], { ry: 0.16 });
              if (!far) pen.part(g, 'box', [-1.1, r * 0.5, 0.02], [0.5, r * 0.8, 0.56], C[(i * 3 + b) % 9], { ry: 0.16 });
            }
          }
        }
      };
    });
    /* The mail beacon, and the fire somebody left. */
    Rigs.register('boneyard_beacon', function (spec) {
      return {
        radius: 300,
        draw: function (pen, t) {
          var f = frame(spec.p, t * 0.9);
          pen.part(f, 'box', [0, 0.4, 0], [1.8, 2.2, 1.8], GUN);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [0, 0.6, s * 1.1], [1.5, 1.5, 0.6], s > 0 ? '#fff4d0' : '#ff5a3a', NEON);
            pen.part(f, 'box', [0, 0.6, s * 26], [3.4, 2.6, 50], s > 0 ? '#fff4d0' : '#ff5a3a', { m: 'neon', a: 0.1 }); pen.part(f, 'box', [0, 0.6, s * 56], [7, 5, 108], s > 0 ? '#fff4d0' : '#ff5a3a', { m: 'neon', a: 0.05 });
          }
        }
      };
    });
    Rigs.register('boneyard_campfire', function (spec) {
      var p = spec.p;
      return {
        radius: 20,
        draw: function (pen, t) {
          if (pen.away(p) > 260) return;
          for (var i = 0; i < 9; i++) {
            var u = (t * 1.3 + i / 9) % 1, a = i * 2.4;
            pen.part(frame([p[0] + Math.cos(a) * 0.7 * (1 - u), p[1] + 0.3 + u * 3.4, p[2] + Math.sin(a) * 0.7 * (1 - u)], a + t), 'box', [0, 0, 0], [1.2 * (1 - u) + 0.1, 0.9, 1.2 * (1 - u) + 0.1], u < 0.35 ? '#fff0a0' : (u < 0.7 ? '#ffa03a' : '#ff5a2a'), { m: 'neon', a: 0.9 * (1 - u * 0.6) });
          }
          for (i = 0; i < 6; i++) { var q = (t * 0.4 + hash(i)) % 1; pen.part(frame([p[0] + Math.sin(t + i * 2) * q * 2 + q * 3, p[1] + 2 + q * 9, p[2] + Math.cos(t * 1.1 + i) * q * 2], i), 'box', [0, 0, 0], [0.14, 0.14, 0.14], '#ffc24a', NEON); }
        }
      };
    });
    /* One wheel, ten extinguishers, no winner. */
    Rigs.register('boneyard_bowling', function (spec) {
      var p = spec.p, L = spec.z1 - p[2], st = { n: -1 };
      return {
        radius: 24,
        update: function (dt, t, ctx) { var n = Math.floor((t - 2.6) / 13); if (n !== st.n) { st.n = n; if (ctx.sound && viewerNear(ctx, p, 60)) ctx.sound('ll_boneyard_strike', [p[0], p[1], spec.z1], 0.7); } },
        draw: function (pen, t) {
          if (pen.away(p) > 180) return;
          var u = t % 13, k = u < 2.6 ? u / 2.6 : (u < 7 ? 1 - smooth((u - 2.6) / 4.4) * 0.98 : 0.02), z = p[2] + L * k;
          var f = child(frame([p[0] + Math.sin(k * 5) * 0.8, p[1] + 1.5, z], 0), [0, 0, 0], k * L / 1.5, 0, 0);
          pen.part(f, 'cyl', [0, 0, 0], [3.0, 1.3, 3.0], RUBBER, { rz: HALF_PI }); pen.part(f, 'cyl', [0, 0, 0], [1.6, 1.4, 1.6], CHROME, { rz: HALF_PI, m: 'metal' }); pen.part(f, 'box', [0, 0.5, 0], [1.5, 0.3, 0.3], RED);
        }
      };
    });
    Rigs.register('boneyard_barrier', function (spec) {
      return {
        radius: 24,
        draw: function (pen, t) {
          if (pen.away(spec.p) > 240) return;
          var u = t % 19, a = -1.35 * (u < 6 ? smooth(u / 2) : (u < 8 ? 1 : 1 - smooth((u - 8) / 1.4))), f = child(frame(spec.p, 0), [0, 0, 0], a, 0, 0);
          pen.part(frame(spec.p, 0), 'box', [0, -1.5, 0], [1.4, 3.8, 1.4], GOLD);
          for (var k = 0; k < 7; k++) pen.part(f, 'box', [0, 0, (k + 0.5) * spec.length / 7], [0.4, 0.6, spec.length / 7], k % 2 ? WHITE : RED);
          pen.part(f, 'box', [0, 0, -1.6], [1.0, 1.4, 1.8], GUN);
        }
      };
    });

    /* The Thunderbird's head.  It does not turn often. */
    Rigs.register('boneyard_thunderbird', function (spec) {
      var p = spec.p, st = { at: -100, look: 0 };
      return {
        radius: 34, blocks: true,
        event: function (kind, msg, ctx) { if (kind === 'lure' || kind === 'wave') { st.at = Rigs.clock(); if (ctx && ctx.sound) ctx.sound('ll_boneyard_screech', p, 0.8); } },
        update: function (dt, t, ctx) {
          var v = ctx.viewer ? ctx.viewer() : null, want = Math.floor(t / 17) % 2 ? 0.5 : -0.4;
          if (v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[2] - p[2]) < 70) { want = Math.atan2(v.eye[0] - p[0], v.eye[2] - p[2]) - spec.yaw; while (want > Math.PI) want -= TAU; while (want < -Math.PI) want += TAU; want = clamp(want, -1.3, 1.3); }
          st.look = approach(st.look, want, 0.9, dt);
        },
        draw: function (pen, t) {
          if (pen.away(p) > 420) return;
          var u = t - st.at, open = u < 1.2 ? Math.sin(u / 1.2 * Math.PI) * 0.5 : 0, hot = u < 5;
          var f = child(frame(p, spec.yaw), [0, 0, 0], u < 1.2 ? -0.3 : 0, st.look, 0), s;
          pen.part(f, 'box', [0, 1.4, 0], [3.4, 3.0, 3.6], RED); pen.part(f, 'box', [0, 1.9, 1.9], [2.6, 1.3, 0.3], TEAL);
          pen.part(f, 'box', [0, 1.1, 2.9], [1.5, 0.9, 2.2], GOLD); pen.part(f, 'box', [0, 0.7, 4.1], [1.0, 1.3, 0.7], GOLD); pen.part(child(f, [0, 0.55, 1.8], open, 0, 0), 'box', [0, -0.1, 0.9], [1.2, 0.4, 1.8], '#d8901a');
          for (s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.8, 2.0, 2.1], [0.7, 0.7, 0.14], hot ? '#fff2a0' : '#ffb03a', NEON); pen.part(f, 'box', [s * 0.8, 2.55, 2.14], [1.0, 0.26, 0.2], '#26242c', { rz: s * 0.3 }); }
          for (s = 0; s < 4; s++) pen.part(child(f, [0, 2.8, -0.2 - s * 0.6], -0.5 - s * 0.24, 0, 0), 'box', [0, 1.1, 0], [0.7, 2.4 - s * 0.3, 0.4], [GOLD, TEAL, WHITE, RED][s]);
        }
      };
    });

    // ------------------------------------------------------------ out in the open
    Rigs.register('boneyard_tumbleweeds', function (spec) {
      var L = spec.lanes_path || [], n = L.length / 2;
      return {
        radius: 500,
        draw: function (pen, t) {
          for (var i = 0; i < n * 2; i++) {
            var a = L[(i % n) * 2], b = L[(i % n) * 2 + 1], len = b[0] - a[0], v = 11 + hash(i) * 7, r = 1.3 + hash(i * 3) * 0.9;
            var s = (t * v + hash(i * 5) * len * 1.7) % (len * 1.3);
            if (s > len) continue;
            var x = a[0] + s, z = a[2] + Math.sin(s * 0.05 + i) * 1.6, y = a[1] + r * 0.85 + Math.abs(Math.sin(s * 0.17 + i)) * 1.9;
            if (pen.away([x, y, z]) > 260) continue;
            var f = child(frame([x, y, z], i), [0, 0, 0], 0, 0, -s / r);
            for (var k = 0; k < 5; k++) pen.part(child(f, [0, 0, 0], k * 1.1, k * 0.7, k * 0.5), 'box', [0, 0, 0], [r * 1.7, r * 1.7, 0.16], k % 2 ? '#b08a4a' : '#8f6c38', { a: 0.92 });
          }
        }
      };
    });

    /* A dust devil, out for a walk among the wheels. */
    Rigs.register('boneyard_devil', function (spec) {
      var p = spec.p;
      return {
        radius: 140,
        draw: function (pen, t) {
          var life = Math.sin(t * 0.09) * 0.5 + 0.5;
          if (life < 0.15) return;
          var x = p[0] + wander(t * 0.11, 3) * 80, z = p[2] + wander(t * 0.09, 8) * 26 + 4;
          if (pen.away([x, 6, z]) > 330) return;
          for (var i = 0; i < 34; i++) {
            var u = (i / 34 + t * 0.14) % 1, a = t * (5 - u * 2.6) + i * 2.4, r = 0.8 + u * u * 6.6, y = p[1] + u * 24;
            pen.part(frame([x + Math.cos(a) * r + Math.sin(t + u * 4) * u * 2.4, y, z + Math.sin(a) * r], -a), 'box', [0, 0, 0], [1.4 + u * 3.4, 1.0 + u * 1.4, 1.0 + u * 1.6], i % 3 ? '#f0cc98' : '#ffe6c0', { a: 0.4 * (1 - u * 0.8) * life });
          }
          for (i = 0; i < 5; i++) {                      // and it has somebody's boarding card
            var q = t * 4 + i * 1.3, h = 4 + i * 3.4 + Math.sin(t * 1.3 + i) * 2;
            pen.part(frame([x + Math.cos(q) * (3 + i * 0.8), p[1] + h, z + Math.sin(q) * (3 + i * 0.8)], q), 'box', [0, 0, 0], [1.0, 0.06, 0.5], WHITE, { rx: t * 3 + i });
          }
        }
      };
    });

    /* Dusk: the silo lets the bats out. */
    Rigs.register('boneyard_bats', function (spec) {
      var p = spec.p, N = 44, PERIOD = 48, st = { n: -1 };
      function at(s, i) {                                // s: seconds since this one let go
        var a = s * 2.1 + i * 0.9, k = Math.min(1, s / 4);
        if (s < 4) return [p[0] + Math.cos(a) * (9 + (i % 5)), p[1] + k * k * 34, p[2] + Math.sin(a) * (9 + (i % 4))];
        var v = s - 4;
        return [p[0] + Math.cos(a) * (10 + v * 2) - v * v * 0.9, p[1] + 34 + v * 7.4 + Math.sin(v * 1.7 + i) * 3, p[2] + Math.sin(a) * (9 + v * 2) + v * 9];
      }
      return {
        radius: 500, blocks: true,
        update: function (dt, t, ctx) { var n = Math.floor(t / PERIOD); if (n !== st.n) { st.n = n; if (ctx.sound && viewerNear(ctx, p, 140)) ctx.sound('ll_boneyard_bats', p, 0.9); } },
        draw: function (pen, t) {
          var u = t % PERIOD;
          for (var i = 0; i < N; i++) {
            var s = u - i * 0.3 - hash(i) * 0.4;
            if (s < 0 || s > 15) continue;
            var q = at(s, i), r = at(s + 0.1, i), yaw = Math.atan2(r[0] - q[0], r[2] - q[2]), f = frame(q, yaw), w = Math.sin(t * 19 + i * 2) * 0.8;
            pen.part(f, 'box', [0, 0, 0], [0.5, 0.45, 0.9], '#2a1c34'); pen.part(f, 'box', [0, 0.35, 0.4], [0.4, 0.3, 0.3], '#2a1c34');
            for (var m = -1; m <= 1; m += 2) pen.part(child(f, [m * 0.2, 0.1, 0], 0, 0, m * w), 'box', [m * 0.8, 0, 0], [1.6, 0.08, 0.8], '#46304e');
          }
        }
      };
    });

    /* Coyotes, on the edge of the mesa, with opinions about the sun. */
    Rigs.register('boneyard_coyotes', function (spec) {
      var dogs = spec.dogs_path || [], st = { n: -1 };
      return {
        radius: 420, blocks: true,
        update: function (dt, t, ctx) {
          var n = Math.floor(t / 21);
          if (n !== st.n) { st.n = n; var d = dogs[n % dogs.length]; if (ctx.sound && d) ctx.sound('ll_boneyard_howl', d, viewerNear(ctx, d, 260) ? 0.8 : 0.3); }
        },
        draw: function (pen, t) {
          var n = Math.floor(t / 21), u = t - n * 21;
          for (var i = 0; i < dogs.length; i++) {
            if (pen.away(dogs[i]) > 460) continue;
            var howl = n % dogs.length === i && u < 2.8 ? Math.sin(u / 2.8 * Math.PI) : 0, f = child(frame(dogs[i], -HALF_PI + (i ? 0.7 : -0.2)), [0, 0, 0], 0, 0, 0, 1.15);
            var C = i ? '#b98a5a' : '#a87848', D = '#7a5230', s;
            for (s = -1; s <= 1; s += 2) {
              pen.part(f, 'box', [s * 0.55, 1.0, 1.4], [0.5, 2.0, 0.55], D);
              if (i) pen.part(f, 'box', [s * 0.55, 1.0, -1.4], [0.5, 2.0, 0.55], D); else { pen.part(f, 'box', [s * 0.8, 0.6, -1.0], [0.6, 1.2, 1.7], D); pen.part(f, 'box', [s * 0.8, 0.2, 0.1], [0.5, 0.4, 1.2], D); }
            }
            var B = child(f, [0, i ? 2.5 : 1.9, 0], i ? 0 : -0.5, 0, 0);
            pen.part(B, 'box', [0, 0, 0], [1.7, 1.5, 3.8], C); pen.part(B, 'box', [0, -0.5, 0.6], [1.4, 0.7, 2.0], '#ecd2a4');
            pen.part(child(B, [0, 0.2, -1.9], 0.7 + Math.sin(t * 1.4 + i) * 0.1, Math.sin(t * 2.2 + i) * 0.4, 0), 'box', [0, 0, -1.1], [0.7, 0.7, 2.2], C);
            var H = child(B, [0, 0.7, 1.9], (i ? 0 : 0.5) - howl * 0.95, howl ? 0 : Math.sin(t * 0.5 + i * 2) * 0.5, 0);
            pen.part(H, 'box', [0, 0.5, 0.1], [1.0, 1.2, 0.9], C); pen.part(H, 'box', [0, 1.1, 0.5], [1.5, 1.3, 1.4], C); pen.part(H, 'box', [0, 0.9, 1.6], [0.7, 0.6, 1.2], '#ecd2a4'); pen.part(H, 'box', [0, 1.1, 2.2], [0.36, 0.3, 0.2], '#26242c');
            pen.part(child(H, [0, 0.62, 1.1], howl * 0.5, 0, 0), 'box', [0, -0.06, 0.4], [0.6, 0.2, 0.9], D);
            for (s = -1; s <= 1; s += 2) { pen.part(H, 'box', [s * 0.5, 2.0, 0.2], [0.44, 0.9, 0.3], D); pen.part(H, 'box', [s * 0.4, 1.3, 1.22], [0.2, 0.2, 0.06], '#ffcf4a', NEON); }
          }
        }
      };
    });

    Rigs.register('boneyard_buzzards', function (spec, ctx) {
      return global.Fauna && global.Fauna.Flock ? global.Fauna.Flock(spec, ctx, { kind: 'vulture', n: 5, area: spec.area, alt: 66 }) : null;
    });

    Rigs.register('boneyard_socks', function (spec) {
      var pts = spec.socks_path || [], st = { at: -100 };
      return {
        radius: 420,
        event: function (kind) { if (kind === 'lure') st.at = Rigs.clock(); },
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            if (pen.away(pts[i]) > 330) continue;
            var w = wind(t) * (t - st.at < LURE ? 1.6 : 1), f = frame(pts[i], HALF_PI + wander(t * 0.35, i) * 0.45), droop = clamp(0.75 - w * 0.5, 0, 0.8);
            pen.part(f, 'box', [0, 0, 0.7], [0.3, 0.3, 1.4], GUN);
            var g = child(f, [0, 0, 1.4], droop * 0.4, 0, 0);
            for (var k = 0; k < 6; k++) {
              var s = 2.0 - k * 0.2;
              g = child(g, [0, 0, k ? 1.7 : 0], droop * 0.28 + Math.sin(t * 6 * w + k) * 0.05, Math.sin(t * 4 + k * 0.8) * 0.07, 0);
              pen.part(g, 'box', [0, 0, 0.85], [s, s, 1.72], k % 2 ? WHITE : '#ff6a1a');
            }
          }
        }
      };
    });

    /* A sheet of skin that has worked loose, and bangs. */
    Rigs.register('boneyard_panels', function (spec) {
      var pts = spec.at_path || [], yaws = spec.yaws || [], st = { n: [] };
      return {
        radius: 300,
        update: function (dt, t, ctx) {
          for (var i = 0; i < pts.length; i++) { var n = Math.floor((t + i * 1.7) / (2.9 + i * 0.6)); if (n !== st.n[i]) { st.n[i] = n; if (ctx.sound && viewerNear(ctx, pts[i], 42)) ctx.sound('ll_boneyard_clank', pts[i], 0.6); } }
        },
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            if (pen.away(pts[i]) > 200) continue;
            var k = ((t + i * 1.7) / (2.9 + i * 0.6)) % 1, a = Math.abs(Math.sin(k * Math.PI * 3)) * (1 - k) * 0.7 * wind(t);
            var f = child(frame(pts[i], yaws[i]), [0, 1.6, 0], -a, 0, 0);
            pen.part(f, 'box', [0, -1.6, 0.05], [4.4, 3.2, 0.1], '#c9cdd6', METAL); pen.part(f, 'box', [0, -1.6, -0.02], [4.0, 2.8, 0.06], '#3a3440');
          }
        }
      };
    });

    // --------------------------------------------------------------- the residents
    /* Crash-test dummies, retired: the maps' mannequins (LastLightFolk,
       last_light_rigs.js) with a tester's targets on head and chest. */
    function targets(pen, body, fr) {
      var B = global.Mannequin.body(), z = B.torso[0].size[2] / 2 + 0.05, k;
      for (k = 0; k < 4; k++) pen.part(fr.trunk, 'box', [(k % 2 ? 0.24 : -0.24), 1.35 + (k > 1 ? 0.24 : -0.24), z], [0.48, 0.48, 0.05], (k === 0 || k === 3) ? '#26242c' : '#ffd23e');
      for (var s = -1; s <= 1; s += 2) for (k = 0; k < 4; k++) pen.part(fr.head, 'box', [s * 0.76, 0.72 + (k > 1 ? 0.18 : -0.18), (k % 2 ? 0.18 : -0.18)], [0.05, 0.36, 0.36], (k === 0 || k === 3) ? '#26242c' : '#ffd23e');
    }
    function wand(pen, h) { pen.part(h, 'box', [0, 0.2, 0.3], [0.24, 0.24, 0.8], '#26242c'); pen.part(h, 'box', [0, 0.2, 1.5], [0.34, 0.34, 1.8], '#ff6a2a', NEON); pen.part(h, 'box', [0, 0.2, 1.5], [0.8, 0.8, 2.2], '#ff8a4a', { m: 'neon', a: 0.25 }); }
    Rigs.register('boneyard_marshal', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          var F = global.LastLightFolk;
          if (!F || pen.away(spec.p) > 220) return;
          var a = -2.2 + Math.sin(t * 2.4) * 0.75;        // come on, come on, come on
          F.person(pen, frame(spec.p, spec.yaw), { t: t, la: a, ra: a, lx: 0.32, rx: 0.32, spread: 0.1, sway: Math.sin(t * 1.2) * 0.04, turn: Math.sin(t * 0.5) * 0.3, hat: 'hardhat', hatColour: '#ffd23e', kit: [{ k: 'vest', c: '#ff7a1a' }, targets], hold: wand, holdL: wand });
        }
      };
    });
    Rigs.register('boneyard_dummies', function (spec) {
      var pts = spec.at_path || [], does = spec.does || [], yaws = spec.yaws || [];
      function cup(pen, h) { pen.part(h, 'box', [0, 0.1, 0.2], [0.4, 0.5, 0.4], WHITE); }
      var POSE = {
        stool: function (t, M) { return M.merge({ sit: 'chair', seat: 2.86, hold: cup, hat: null }, M.sip(t * 0.6, 3)); },
        lounge: function (t) { return { sit: 'ground', lean: -0.5, la: 0.5, ra: 0.5, lx: 0.3, rx: 0.3, nod: 0.1 + Math.sin(t * 0.4) * 0.05, kit: ['sunnies', targets] }; },
        tower: function (t) { return { la: -1.2, ra: -0.25 + Math.sin(t * 0.7) * 0.1, turn: Math.sin(t * 0.35) * 0.6, lean: 0.08, spread: 0.06 }; },
        bench: function (t) { return { sit: 'chair', seat: 1.7, la: -0.5, ra: -0.5, nod: 0.1, turn: Math.sin(t * 0.3) * 0.5, tilt: Math.sin(t * 0.2) * 0.08 }; },
        desk: function (t, M) { return M.merge({ spread: 0.04 }, M.wave(t * 0.5, -1)); },
        pew: function (t) { return { sit: 'chair', seat: 1.7, la: -0.9, ra: -0.9, lx: -0.12, rx: -0.12, nod: 0.35 + Math.sin(t * 0.6) * 0.04 }; }
      };
      return {
        radius: 260,
        draw: function (pen, t) {
          var F = global.LastLightFolk, M = global.Mannequin;
          if (!F || !M) return;
          for (var i = 0; i < pts.length; i++) {
            if (pen.away(pts[i]) > 90) continue;
            var o = (POSE[does[i]] || POSE.bench)(t + i * 3, M);
            o.t = t; o.kit = o.kit || [targets];
            F.person(pen, frame(pts[i], yaws[i]), o);
          }
        }
      };
    });

    /* 13F: the call light, and whoever pressed it. */
    Rigs.register('boneyard_13f', function (spec) {
      var p = spec.p, f = frame(p, spec.yaw), st = { n: -1 }, B = '#f6f0e0', TAG = txt('13F', '#f7f3ea', '#d8262e', 1.4);
      return {
        radius: 14,
        update: function (dt, t, ctx) { var n = Math.floor(t / 11); if (n !== st.n) { st.n = n; if (ctx.sound && viewerNear(ctx, p, 24)) ctx.sound('ll_boneyard_chime', p, 0.8); } },
        draw: function (pen, t) {
          if (pen.away(p) > 50) return;
          var on = (t % 11) < 6, s, k;
          pen.part(f, 'box', [0, 7.2, 0.6], [0.9, 0.3, 0.9], on ? '#ffcf4a' : '#8a7a5a', on ? NEON : null);
          pen.part(f, 'box', [0, 3.75, -0.78], [1.3, 0.9, 0.05], WHITE, { dec: TAG });
          var H = child(f, [0, 4.4, -0.1], 0.1 + Math.sin(t * 0.7) * 0.06, Math.sin(t * 0.33) * 0.7, 0);
          pen.part(H, 'box', [0, 0.6, 0], [1.2, 1.1, 1.2], B); pen.part(H, 'box', [0, -0.12, 0.12], [0.86, 0.34, 0.9], B);
          for (s = -1; s <= 1; s += 2) pen.part(H, 'box', [s * 0.28, 0.62, 0.6], [0.32, 0.34, 0.06], '#26242c');
          pen.part(H, 'box', [0, 0.28, 0.6], [0.14, 0.2, 0.06], '#26242c');
          pen.part(f, 'box', [0, 3.0, -0.2], [0.24, 2.6, 0.24], B);
          for (k = 0; k < 4; k++) pen.part(f, 'box', [0, 2.5 + k * 0.45, 0], [1.4 - k * 0.06, 0.2, 0.7], B);
          pen.part(f, 'box', [0, 1.85, 0], [1.2, 0.4, 0.6], B);
          for (s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.4, 1.85, 0.9], [0.26, 0.26, 1.6], B); pen.part(f, 'box', [s * 0.4, 1.0, 1.7], [0.26, 1.6, 0.26], B); pen.part(f, 'box', [s * 0.8, 3.0, 0.2], [0.24, 1.4, 0.24], B, { rx: -0.2 }); }
          for (k = 0; k < 3; k++) pen.part(f, 'box', [0.7 + k * 0.16, 2.42 + Math.max(0, Math.sin(t * 7 - k * 0.7)) * 0.2, 1.3], [0.1, 0.1, 0.5], B);
          pen.part(f, 'box', [0.8, 2.3, 0.7], [0.22, 0.22, 1.2], B); pen.part(f, 'box', [-0.8, 2.3, 0.7], [0.22, 0.22, 1.2], B);
          pen.part(f, 'box', [0, 2.05, 1.6], [2.0, 0.12, 1.4], '#e8dcc4');
        }
      };
    });

    /* The masks came down.  Nobody has put them back. */
    Rigs.register('boneyard_masks', function (spec) {
      var c = spec.cabins_path || [];
      return {
        radius: 330,
        draw: function (pen, t) {
          var e = pen.eye;
          for (var i = 0; i + 1 < c.length; i += 2) {
            var a = c[i], b = c[i + 1];
            if (e && (e[0] < a[0] - 40 || e[0] > b[0] + 40 || Math.abs(e[2] - a[2]) > 40)) continue;
            for (var x = a[0], k = 0; x <= b[0]; x += 6, k++) for (var s = -1; s <= 1; s += 2) {
              if (hash(k * 2 + s + i) < 0.25) continue;
              var len = 1.6 + hash(k + s * 3) * 1.2, f = child(frame([x, a[1], a[2] + s * 6.2], 0), [0, 0, 0], Math.sin(t * 1.1 + k) * 0.12, 0, Math.sin(t * 0.9 + k * 2) * 0.12);
              pen.part(f, 'box', [0, -len / 2, 0], [0.07, len, 0.07], '#e8e4da'); pen.part(f, 'box', [0, -len - 0.2, 0], [0.55, 0.5, 0.55], '#ffd23e'); pen.part(f, 'box', [0, -len - 0.7, 0], [0.4, 0.6, 0.3], '#ffffff', { a: 0.7 });
            }
          }
        }
      };
    });
  }

  // ============================================== what the infected died in
  var Zombies = global.Zombies;
  if (Zombies && Zombies.wardrobe) {
    var D = Zombies.dress, CLASSIC = D.CLASSIC;
    var shirt = D.shirt, pants = D.pants, hat = D.hat, hair = D.hair;
    Zombies.wardrobe('boneyard', [
      CLASSIC,
      // Flamingo Air cabin crew: the pink jacket, the teal scarf, the pillbox hat at the angle it says in the manual
      { shirt: shirt('#ff6f9f', '#ff6f9f', { sleeves: 0.75, stripe: '#ffffff' }), pants: pants('#f2487f', { length: 0.55 }),
        hat: hat([{ t: 'cyl', p: [0.2, 0.12, 0], s: [1.1, 0.42, 1.1], c: '#f2487f', r: [0, 0, -0.16] }, { t: 'box', p: [0.2, 0.16, 0.5], s: [0.36, 0.2, 0.12], c: '#ffe06a' },
                  { t: 'box', p: [0, -1.42, 0.5], s: [1.0, 0.36, 0.5], c: '#19a8a0' }, { t: 'box', p: [0.42, -1.7, 0.66], s: [0.3, 0.6, 0.12], c: '#19a8a0' }]) },
      // ramp crew: orange, reflective, ear defenders still on
      { shirt: shirt('#ff7a1a', '#ff7a1a', { weave: 'hivis' }), pants: pants('#2c3340', { stripe: '#ffd23e' }),
        hat: hat([{ t: 'box', p: [0, 0.06, 0], s: [1.5, 0.14, 0.3], c: '#26242c' }, { t: 'box', p: [0.82, -0.62, 0], s: [0.24, 0.62, 0.56], c: '#ffd23e' }, { t: 'box', p: [-0.82, -0.62, 0], s: [0.24, 0.62, 0.56], c: '#ffd23e' }]) },
      // a passenger, all the way through: the neck pillow, the holiday shirt, the hat bought at the airport
      { shirt: shirt('#1aa7b4', '#1aa7b4', { sleeves: 0.4, decal: 'flowers' }), pants: pants('#e8d3a4', { length: 0.6 }),
        hat: hat([{ t: 'box', p: [0, -1.36, -0.16], s: [2.0, 0.5, 1.5], c: '#8a5ad8' }, { t: 'box', p: [0.72, -1.36, 0.6], s: [0.5, 0.48, 0.6], c: '#8a5ad8' }, { t: 'box', p: [-0.72, -1.36, 0.6], s: [0.5, 0.48, 0.6], c: '#8a5ad8' },
                  { t: 'cyl', p: [0, 0.02, 0], s: [2.5, 0.12, 2.5], c: '#f2d9a0' }, { t: 'cyl', p: [0, 0.3, 0], s: [1.4, 0.56, 1.4], c: '#f2d9a0' }, { t: 'cyl', p: [0, 0.14, 0], s: [1.44, 0.18, 1.44], c: '#e2452f' }]) },
      // the captain, four stripes, cap straight to the last
      { shirt: shirt('#f7f3ea', '#f7f3ea', { sleeves: 1, stripe: '#1c2433', decal: 'tux' }), pants: pants('#1c2433', { stripe: '#f2b52e' }),
        hat: hat([{ t: 'cyl', p: [0, 0.18, 0], s: [1.7, 0.42, 1.7], c: '#1c2433' }, { t: 'cyl', p: [0, -0.04, 0], s: [1.5, 0.2, 1.5], c: '#f2b52e' }, { t: 'box', p: [0, -0.12, 0.82], s: [1.2, 0.1, 0.5], c: '#101218' }, { t: 'box', p: [0, 0.2, 0.86], s: [0.5, 0.3, 0.08], c: '#f2b52e', m: 'metal' }]) },
      // the Yeti Cargo mascot, most of the way out of the suit
      { shirt: shirt('#f4fbff', '#f4fbff', { weave: 'fur' }), pants: pants('#f4fbff', { weave: 'fur' }),
        hat: hat([{ t: 'box', p: [0, -0.2, -0.36], s: [2.1, 1.7, 1.3], c: '#ffffff' }, { t: 'box', p: [0, 0.6, 0.1], s: [1.8, 0.5, 1.8], c: '#dcecf6' }, { t: 'box', p: [-0.9, 0.98, 0.1], s: [0.3, 0.6, 0.3], c: '#58b6dd' }, { t: 'box', p: [0.9, 0.98, 0.1], s: [0.3, 0.6, 0.3], c: '#58b6dd' },
                  { t: 'box', p: [0.4, 0.36, 1.02], s: [0.26, 0.5, 0.1], c: '#ffffff' }, { t: 'box', p: [-0.4, 0.36, 1.02], s: [0.26, 0.5, 0.1], c: '#ffffff' }]) },
      // a mechanic: overalls the colour of whatever was leaking, a cap on backwards, goggles up
      { shirt: shirt('#3f6fa8', '#d8d0c0', { sleeves: 0.5, weave: 'denim' }), pants: pants('#3f6fa8', { weave: 'denim', cuff: '#26242c' }),
        hat: hat([{ t: 'cyl', p: [0, 0.16, 0], s: [1.6, 0.5, 1.6], c: '#e2452f' }, { t: 'box', p: [0, 0.0, -0.9], s: [1.1, 0.1, 0.7], c: '#e2452f' }, { t: 'box', p: [0, 0.14, 0.78], s: [1.3, 0.42, 0.2], c: '#26242c' }, { t: 'box', p: [0.32, 0.14, 0.9], s: [0.46, 0.3, 0.06], c: '#8ae0ff', m: 'glass' }, { t: 'box', p: [-0.32, 0.14, 0.9], s: [0.46, 0.3, 0.06], c: '#8ae0ff', m: 'glass' }]) },
      // Pan-Galactic crew, dressed for a future that was cancelled: silver, blue, the bubble hat
      { shirt: shirt('#e8ecf6', '#3a55c8', { stripes: 3, stripe: '#2b41b0' }), pants: pants('#e8ecf6', { length: 0.5, stripe: '#2b41b0' }),
        hat: hat([{ t: 'sph', p: [0, -0.1, -0.06], s: [1.9, 1.7, 1.8], c: '#f2f0f6' }, { t: 'cyl', p: [0, -0.52, 0], s: [1.86, 0.2, 1.8], c: '#2b41b0' }, { t: 'box', p: [0, 0.1, 0.84], s: [0.4, 0.4, 0.1], c: '#f2c83a', m: 'neon' }]) }
    ]);
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH;
    Intro.register('boneyard', {
      tagline: 'Hundreds of them, parked nose to tail. One of them still starts.',
      accent: '#ff9a4a',
      cues: [[0.3, 'll_boneyard_chime', 0.9], [2.4, 'll_clunk', 0.8]],
      shakes: [[2.4, 6, 0.3]],
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var g = ctx.createLinearGradient(0, 0, 0, VH);
        g.addColorStop(0, '#5a3a8a'); g.addColorStop(0.62, '#ff9450'); g.addColorStop(1, '#8a4a5a');
        ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
        ctx.fillStyle = '#ff5614'; ctx.beginPath(); ctx.arc(VW / 2, 520 + t * 8, 210, 0, TAU); ctx.fill();
        ctx.fillStyle = '#2c1242'; ctx.fillRect(0, 640, VW, VH - 640);
        for (var i = 0; i < 9; i++) {
          var x = (i * 210 - t * 26) % (VW + 300) - 60;
          ctx.fillRect(x, 610, 170, 26); ctx.beginPath(); ctx.moveTo(x + 6, 612); ctx.lineTo(x - 16, 548); ctx.lineTo(x + 12, 548); ctx.lineTo(x + 44, 612); ctx.fill();
        }
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('ll_boneyard', {
      camera: [[34, 16, 52], [-10, 12, 0], 58],
      sky: { top: '#6a4496', horizon: '#ff9450', sun: [-0.8, 0.3, 0.5], clouds: 0.5, tint: '#ffb482' },
      build: function (parts, k) {
        k.box([0, -1, 0], [260, 2, 260], '#ffdc9e', { st: 1 });
        k.box([-24, 13, -10], [70, 9, 13], '#f7f3ea'); k.box([-24, 13.4, -10], [70.4, 2.4, 13.4], '#d8262e'); k.box([16, 12.4, -10], [12, 7, 9], '#f7f3ea'); k.box([-54, 27, -10], [12, 22, 1.6], '#d8262e');
        k.box([-26, 9, 10], [16, 1.4, 30], '#c9cdd6'); k.box([-10, 4, -10], [2, 9, 2], '#26242a'); k.box([-40, 4, -6], [2, 9, 2], '#26242a');
        k.survivor(20, 18, Math.PI, 0, 0); k.survivor(26, 14, Math.PI + 0.3, 1, 0);
        [[4, 6], [-4, 12], [10, 2], [-14, 18], [2, 20], [-22, 8]].forEach(function (z, i) { k.zombie('common', z[0], z[1], 0.6 + i * 0.1, i % 4, 'boneyard', i, 0); });
      }
    });
  }
})(window);
