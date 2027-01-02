/* Big Things Park -- Last Light's bankrupt roadside park (work in progress). */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    /* A voice out of a chest the size of a barn: every syllable a low buzz
       with a mouth round it (a second, higher note where the vowel is). */
    var speak = function (audio, vol, syllables) {
      syllables.forEach(function (s) {
        audio.later(s[0], function () {
          this.tone({ type: 'sawtooth', freq: s[1], freqEnd: s[2], dur: s[3], gain: 0.13 * vol });
          this.tone({ type: 'square', freq: s[1] * 0.5, freqEnd: s[2] * 0.5, dur: s[3], gain: 0.06 * vol });
          this.tone({ type: 'triangle', freq: s[1] * s[4], freqEnd: s[2] * s[5], dur: s[3] * 0.9, gain: 0.07 * vol });
          this.noise({ filter: 'bandpass', freq: 700, dur: 0.05, gain: 0.05 * vol });
        });
      });
    };
    GA.register('ll_bigthings_howdy', function (vol) {
      // "HOW-DY, FOLKS! ... COME ON IN!"
      speak(this, vol, [[0, 98, 130, 0.36, 5, 3], [330, 116, 92, 0.34, 3, 7], [860, 110, 82, 0.62, 4, 3],
                        [1900, 92, 110, 0.24, 3, 3], [2120, 116, 116, 0.22, 4, 4], [2330, 138, 98, 0.6, 7, 6]]);
      this.later(1500, function () { this.noise({ filter: 'highpass', freq: 3000, dur: 0.3, gain: 0.03 * vol }); });
    });
    GA.register('ll_bigthings_chop', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 90, dur: 0.5, gain: 0.34 * vol });
      this.tone({ type: 'square', freq: 120, freqEnd: 42, dur: 0.34, gain: 0.2 * vol });
      this.tone({ type: 'triangle', freq: 740, freqEnd: 300, dur: 0.12, gain: 0.12 * vol });
      this.later(120, function () { this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 500, dur: 0.5, gain: 0.07 * vol }); });
    });
    GA.register('ll_bigthings_heart', function (vol) {
      this.tone({ type: 'sine', freq: 62, freqEnd: 40, dur: 0.16, gain: 0.24 * vol });
      this.later(190, function () { this.tone({ type: 'sine', freq: 52, freqEnd: 36, dur: 0.2, gain: 0.18 * vol }); });
    });
    GA.register('ll_bigthings_tea', function (vol) {
      this.noise({ filter: 'bandpass', freq: 640, freqEnd: 760, dur: 2.2, gain: 0.03 * vol });
      for (var i = 0; i < 5; i++) {
        this.later(i * 410 + 60, function () { this.tone({ type: 'sine', freq: 420, freqEnd: 900, dur: 0.07, gain: 0.02 * vol }); });
      }
    });
    GA.register('ll_bigthings_juke', function (vol) {
      // twelve bars squeezed into two, on a record with a scratch in it
      [[0, 262], [180, 330], [360, 392], [540, 440], [720, 466], [900, 440], [1080, 392], [1260, 330],
       [1440, 349], [1620, 440], [1800, 523], [1980, 587], [2160, 622], [2340, 587], [2520, 523], [2700, 392]].forEach(function (n) {
        this.later(n[0], function () {
          this.tone({ type: 'square', freq: n[1] / 2, dur: 0.15, gain: 0.022 * vol });
          this.tone({ type: 'triangle', freq: n[1], dur: 0.12, gain: 0.03 * vol });
        });
      }, this);
      for (var k = 0; k < 8; k++) {
        this.later(k * 360 + 180, function () { this.noise({ filter: 'highpass', freq: 5000, dur: 0.05, gain: 0.03 * vol }); });
      }
    });
    // the piano, a note at a time (five of them: it was only ever tuned for those)
    [262, 294, 330, 392, 440].forEach(function (hz, i) {
      GA.register('ll_bigthings_note' + i, function (vol) {
        this.tone({ type: 'triangle', freq: hz, dur: 0.5, gain: 0.07 * vol });
        this.tone({ type: 'sine', freq: hz * 2.01, dur: 0.24, gain: 0.03 * vol });
        this.tone({ type: 'sine', freq: hz / 2, dur: 0.6, gain: 0.05 * vol });
      });
    });
    GA.register('ll_bigthings_snap', function (vol) {
      this.noise({ filter: 'highpass', freq: 1400, dur: 0.07, gain: 0.3 * vol });
      this.tone({ type: 'square', freq: 320, freqEnd: 90, dur: 0.16, gain: 0.14 * vol });
      this.later(90, function () { this.tone({ type: 'sawtooth', freq: 190, freqEnd: 170, dur: 0.5, gain: 0.03 * vol }); });
    });
    GA.register('ll_bigthings_tick', function (vol) {
      this.tone({ type: 'square', freq: 1300, freqEnd: 800, dur: 0.03, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 1900, dur: 0.03, gain: 0.05 * vol });
    });
    GA.register('ll_bigthings_dino', function (vol) {
      this.tone({ type: 'sawtooth', freq: 74, freqEnd: 128, dur: 0.7, gain: 0.12 * vol });
      this.later(620, function () { this.tone({ type: 'sawtooth', freq: 132, freqEnd: 52, dur: 1.3, gain: 0.13 * vol }); });
      this.noise({ filter: 'bandpass', freq: 420, freqEnd: 180, dur: 1.9, gain: 0.12 * vol });
      this.later(1500, function () { this.noise({ filter: 'highpass', freq: 2600, dur: 0.9, gain: 0.05 * vol }); });
    });
    GA.register('ll_bigthings_squeak', function (vol) {
      this.tone({ type: 'sine', freq: 620, freqEnd: 1250, dur: 0.12, gain: 0.07 * vol });
      this.later(170, function () { this.tone({ type: 'sine', freq: 1180, freqEnd: 560, dur: 0.18, gain: 0.07 * vol }); });
    });
    GA.register('ll_bigthings_wheel', function (vol) {
      this.tone({ type: 'triangle', freq: 210, freqEnd: 150, dur: 0.06, gain: 0.06 * vol });
      this.noise({ filter: 'bandpass', freq: 900, dur: 0.04, gain: 0.04 * vol });
    });
    GA.register('ll_bigthings_cluck', function (vol) {
      [[0, 420, 700, 0.09], [130, 440, 690, 0.09], [270, 430, 720, 0.1], [430, 500, 1050, 0.34], [800, 460, 660, 0.12]].forEach(function (n) {
        this.later(n[0], function () {
          this.tone({ type: 'sawtooth', freq: n[1], freqEnd: n[2], dur: n[3], gain: 0.06 * vol });
          this.tone({ type: 'square', freq: n[1] / 2, freqEnd: n[2] / 2, dur: n[3], gain: 0.03 * vol });
        });
      }, this);
    });
    GA.register('ll_bigthings_reed', function (vol) {
      // a chord drawn, and the same one blown
      [[0, [196, 247, 294, 392]], [1300, [220, 262, 330, 440]]].forEach(function (c) {
        this.later(c[0], function () {
          c[1].forEach(function (hz) {
            this.tone({ type: 'sawtooth', freq: hz * 0.985, freqEnd: hz, dur: 1.2, gain: 0.014 * vol });
            this.tone({ type: 'square', freq: hz * 1.006, dur: 1.1, gain: 0.008 * vol });
          }, this);
        });
      }, this);
    });
  }

  // ================================================================ paint
  /* Every pattern, poster and piece of signwriting on the place: a square of
     128 each, stretched over whatever it is printed on. */
  var T = global.Textures;
  if (T && T.registerPainter) {
    var C = 128;
    var paint = function (name, fn) { T.registerPainter('bt_' + name, fn); };
    var seeded = function (seed) {
      var s = seed * 7919 % 2147483647 || 1;
      return function () { s = s * 16807 % 2147483647; return (s - 1) / 2147483646; };
    };

    // buffalo check: one square of it, dark where the two stripes cross
    paint('plaid', function (c) {
      c.fillStyle = 'rgba(18,10,20,0.62)';
      c.fillRect(0, 0, 64, C); c.fillRect(0, 0, C, 64);
      c.fillStyle = 'rgba(18,10,20,0.5)'; c.fillRect(0, 0, 64, 64);
      c.fillStyle = 'rgba(255,255,255,0.05)';
      for (var k = 0; k < C; k += 8) { c.fillRect(k, 0, 2, C); c.fillRect(0, k, C, 2); }
    });

    // a quarter of the stump's rings, in four squares: (u, v) out from the heart
    [0, 1].forEach(function (u) {
      [0, 1].forEach(function (v) {
        paint('rings' + u + v, function (c) {
          var r = seeded(11), per = C / 28;
          c.save();
          c.translate(-u * C, -v * C);
          c.lineCap = 'butt';
          var at = 1.4;
          while (at < 55) {
            var w = 0.35 + r() * 0.9, dark = 0.16 + r() * 0.3;
            c.strokeStyle = 'rgba(122,66,30,' + dark.toFixed(2) + ')';
            c.lineWidth = w * per;
            c.beginPath();
            for (var a = 0; a <= 24; a++) {
              // each ring goes round again exactly at the quarter, so the four quarters meet
              var th = a / 24 * Math.PI / 2, rr = (at + 0.5 * Math.sin(th * 4 + at) * Math.min(1, at / 12)) * per;
              c[a ? 'lineTo' : 'moveTo'](Math.cos(th) * rr, Math.sin(th) * rr);
            }
            c.stroke();
            at += 1.3 + r() * 1.9;
          }
          // the heartwood darker, and a crack running out from it
          var g = c.createRadialGradient(0, 0, 0, 0, 0, 30 * per);
          g.addColorStop(0, 'rgba(170,84,34,0.42)'); g.addColorStop(1, 'rgba(170,84,34,0)');
          c.fillStyle = g; c.fillRect(0, 0, 2 * C, 2 * C);
          c.strokeStyle = 'rgba(74,36,20,0.7)'; c.lineWidth = 0.7 * per;
          c.beginPath(); c.moveTo(2 * per, 1.6 * per);
          c.lineTo(11 * per, 12 * per); c.lineTo(17 * per, 16 * per); c.lineTo(31 * per, 34 * per); c.stroke();
          c.restore();
        });
      });
    });

    // ---------------------------------------------------------- signwriting
    var FACE = "'Arial Black', 'Arial Bold', Impact, Verdana, sans-serif";
    function words(c, text, x, y, size, fill, line) {
      c.font = 'bold ' + size + 'px ' + FACE;
      c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round';
      if (line) { c.strokeStyle = line; c.lineWidth = Math.max(2, size * 0.18); c.strokeText(text, x, y); }
      c.fillStyle = fill; c.fillText(text, x, y);
    }
    function star(c, x, y, r, fill) {
      c.beginPath();
      for (var k = 0; k < 10; k++) {
        var a = -Math.PI / 2 + k * Math.PI / 5, q = k % 2 ? r * 0.42 : r;
        c[k ? 'lineTo' : 'moveTo'](x + Math.cos(a) * q, y + Math.sin(a) * q);
      }
      c.closePath(); c.fillStyle = fill; c.fill();
    }

    // the park's badge: a gold star on cherry, with a border of bulbs
    paint('star', function (c) {
      c.fillStyle = '#fbf6ea'; c.beginPath(); c.arc(64, 64, 62, 0, TAU); c.fill();
      c.fillStyle = '#e0263c'; c.beginPath(); c.arc(64, 64, 55, 0, TAU); c.fill();
      for (var k = 0; k < 16; k++) {
        c.fillStyle = '#ffd23a'; c.beginPath();
        c.arc(64 + Math.cos(k * TAU / 16) * 49, 64 + Math.sin(k * TAU / 16) * 49, 3, 0, TAU); c.fill();
      }
      star(c, 64, 66, 40, '#8c1f33'); star(c, 64, 63, 38, '#ffd23a');
    });

    /* YOU ARE HERE: the park from above, everything on it bigger than it is,
       and an arrow that has never once been right. */
    paint('map', function (c) {
      c.fillStyle = '#fff0d8'; c.fillRect(0, 0, C, C);
      c.fillStyle = '#b4c05a'; c.fillRect(5, 16, 118, 107);
      c.fillStyle = '#eec084'; c.fillRect(5, 40, 118, 9);
      c.strokeStyle = '#c55f36'; c.lineWidth = 2; c.strokeRect(5, 40, 118, 9);
      c.fillStyle = '#514a56'; c.fillRect(5, 106, 118, 9);
      c.fillStyle = '#ffd23a'; for (var k = 0; k < 9; k++) c.fillRect(8 + k * 13, 110, 7, 1.4);
      c.strokeStyle = '#f0d2a0'; c.lineWidth = 4;
      c.beginPath(); c.moveTo(64, 104); c.lineTo(64, 78); c.lineTo(24, 70); c.moveTo(64, 78); c.lineTo(104, 72);
      c.moveTo(64, 60); c.lineTo(64, 36); c.stroke();
      c.fillStyle = '#efc483'; c.beginPath(); c.arc(64, 70, 13, 0, TAU); c.fill();
      c.strokeStyle = '#8a5430'; c.lineWidth = 1.4; [4, 8, 12].forEach(function (r) { c.beginPath(); c.arc(64, 70, r, 0, TAU); c.stroke(); });
      c.fillStyle = '#22b8b2'; c.beginPath(); c.arc(64, 95, 8, 0, TAU); c.fill();
      c.fillStyle = '#e0263c'; c.fillRect(57, 48, 14, 9); c.fillStyle = '#3568b8'; c.fillRect(59, 57, 10, 4);
      c.fillStyle = '#8a4fd0'; c.fillRect(82, 62, 9, 14); c.fillStyle = '#a9592c'; c.fillRect(38, 60, 6, 22);
      c.fillStyle = '#5fbf4a'; c.fillRect(16, 66, 18, 8); c.fillRect(30, 68, 9, 3); c.fillStyle = '#f58ab6'; c.fillRect(18, 90, 13, 9);
      c.fillStyle = '#e2bd7a'; c.beginPath(); c.arc(106, 70, 8, 0, TAU); c.fill();
      c.fillStyle = '#f4b62c'; c.beginPath(); c.arc(90, 96, 5, 0, TAU); c.fill(); c.fillRect(96, 94, 20, 5);
      c.fillStyle = '#fbf6ea'; c.fillRect(100, 24, 10, 9); c.fillStyle = '#b79ad8'; c.fillRect(62, 24, 10, 9);
      c.fillStyle = '#d9a566'; c.fillRect(22, 24, 9, 10);
      words(c, 'YOU ARE HERE*', 64, 9, 12, '#e0263c');
      words(c, '*GIVE OR TAKE', 92, 119.5, 6, '#231c28');
      c.fillStyle = '#e0263c'; c.beginPath(); c.moveTo(47, 33); c.lineTo(38, 20); c.lineTo(44, 21); c.lineTo(46, 14); c.lineTo(50, 14);
      c.lineTo(51, 21); c.lineTo(56, 20); c.closePath(); c.fill();
    });

    // two pages of a march for a very large left hand
    [0, 1].forEach(function (page) {
      paint('music' + page, function (c) {
        var r = seeded(31 + page * 17);
        c.fillStyle = '#fffaf0'; c.fillRect(0, 0, C, C);
        if (!page) { words(c, 'THE BIG THINGS RAG', 64, 9, 8.5, '#231c28'); } else words(c, '(LOUDER)', 64, 9, 8, '#e0263c');
        for (var s = 0; s < 4; s++) {
          var y = 24 + s * 27;
          c.strokeStyle = '#3a3240'; c.lineWidth = 0.9;
          for (var l = 0; l < 5; l++) { c.beginPath(); c.moveTo(6, y + l * 3.4); c.lineTo(122, y + l * 3.4); c.stroke(); }
          for (var b = 0; b < 5; b++) { c.beginPath(); c.moveTo(6 + b * 29, y); c.lineTo(6 + b * 29, y + 13.6); c.stroke(); }
          for (var n = 0; n < 12; n++) {
            var x = 14 + n * 9.3, h = y + 1.7 * Math.floor(r() * 8);
            c.fillStyle = '#231c28'; c.beginPath(); c.ellipse(x, h, 3, 2.2, -0.35, 0, TAU); c.fill();
            c.lineWidth = 1.2; c.beginPath(); c.moveTo(x + 2.6, h); c.lineTo(x + 2.6, h - 11); c.stroke();
            if (n % 3 !== 2) { c.lineWidth = 2.2; c.beginPath(); c.moveTo(x + 2.6, h - 11); c.lineTo(x + 7, h - 9); c.stroke(); }
          }
        }
      });
    });

    // the family that owns the piano: everybody in it the same photograph
    paint('family', function (c) {
      var g = c.createLinearGradient(0, 0, 0, C);
      g.addColorStop(0, '#7fc4e8'); g.addColorStop(0.62, '#ffe2b8'); g.addColorStop(0.63, '#b4b43c'); g.addColorStop(1, '#8f9a34');
      c.fillStyle = g; c.fillRect(0, 0, C, C);
      [[26, 0.92, '#e0263c'], [52, 1.12, '#e0263c'], [80, 0.8, '#e0263c'], [102, 0.6, '#e0263c']].forEach(function (p) {
        var s = p[1], x = p[0], y = 112;
        c.fillStyle = '#3a3d42'; c.fillRect(x - 7 * s, y - 24 * s, 6 * s, 24 * s); c.fillRect(x + 1 * s, y - 24 * s, 6 * s, 24 * s);
        c.fillStyle = p[2]; c.fillRect(x - 9 * s, y - 50 * s, 18 * s, 27 * s);
        c.fillStyle = '#e8d9b8'; c.fillRect(x - 13 * s, y - 49 * s, 4 * s, 20 * s); c.fillRect(x + 9 * s, y - 49 * s, 4 * s, 20 * s);
        c.fillRect(x - 6 * s, y - 64 * s, 12 * s, 13 * s);
        c.fillStyle = '#fff'; c.fillRect(x - 6 * s, y - 44 * s, 12 * s, 7 * s);
        c.fillStyle = '#fff0d8'; c.fillRect(x - 8 * s, y - 67 * s, 16 * s, 4 * s);
      });
      words(c, 'WISH YOU WERE BIGGER', 64, 14, 8.6, '#ffffff', '#8c1f33');
    });

    paint('duck', function (c) {
      c.fillStyle = '#8fdcec'; c.fillRect(0, 0, C, C);
      c.fillStyle = '#f4b62c'; c.fillRect(28, 62, 66, 34); c.fillRect(66, 34, 32, 34); c.fillRect(20, 54, 18, 16);
      c.fillStyle = '#ff7a2a'; c.fillRect(98, 48, 16, 10); c.fillStyle = '#231c28'; c.fillRect(84, 42, 7, 7);
      c.fillStyle = '#4fb8d0'; c.fillRect(0, 94, C, 34);
      words(c, 'NO DIVING', 64, 112, 17, '#ffffff', '#1f5f78');
    });

    /* The tunnel at the end of the road, done by somebody with a big brush
       and a grudge: the road, the dark, the light at the far end -- and the
       outline of the last one who believed it. */
    paint('tunnel', function (c) {
      c.fillStyle = '#b9553f'; c.fillRect(0, 0, C, C);
      c.fillStyle = '#8a7f86'; c.beginPath(); c.moveTo(6, C); c.lineTo(6, 58); c.arc(64, 58, 58, Math.PI, 0); c.lineTo(122, C); c.closePath(); c.fill();
      for (var k = 0; k < 15; k++) {
        var a = Math.PI + k * Math.PI / 14;
        c.strokeStyle = '#5a5058'; c.lineWidth = 2; c.beginPath();
        c.moveTo(64 + Math.cos(a) * 47, 58 + Math.sin(a) * 47); c.lineTo(64 + Math.cos(a) * 58, 58 + Math.sin(a) * 58); c.stroke();
      }
      c.fillStyle = '#1c1722'; c.beginPath(); c.moveTo(17, C); c.lineTo(17, 58); c.arc(64, 58, 47, Math.PI, 0); c.lineTo(111, C); c.closePath(); c.fill();
      c.fillStyle = '#514a56'; c.beginPath(); c.moveTo(17, C); c.lineTo(58, 68); c.lineTo(70, 68); c.lineTo(111, C); c.closePath(); c.fill();
      c.fillStyle = '#ffd23a';
      [[66, 72, 1], [73, 80, 1.6], [83, 93, 2.6], [98, 114, 4]].forEach(function (d) {
        c.beginPath(); c.moveTo(64 - d[2] / 2, d[0]); c.lineTo(64 + d[2] / 2, d[0]); c.lineTo(64 + d[2] * 0.8, d[1]); c.lineTo(64 - d[2] * 0.8, d[1]); c.fill();
      });
      var g = c.createRadialGradient(64, 62, 1, 64, 62, 13);
      g.addColorStop(0, '#ffffff'); g.addColorStop(0.4, '#ffe9a8'); g.addColorStop(1, 'rgba(255,200,110,0)');
      c.fillStyle = g; c.beginPath(); c.arc(64, 62, 13, 0, TAU); c.fill();
      // where the coyote went in, or did not
      c.strokeStyle = '#fbf6ea'; c.lineWidth = 2.6; c.setLineDash([5, 3]);
      c.strokeRect(28, 86, 30, 20); c.strokeRect(34, 76, 18, 10); c.setLineDash([]);
      words(c, 'WAY OUT', 64, 22, 11, '#ffd23a', '#231c28');
    });

    /* The drive to THE THING?, for a wall: morning, noon, sundown, night. */
    [['#9fd8f0', '#fff0c8', '#e3c25a', '#c8923e', 0], ['#5aa8e0', '#cfe8f4', '#d8b84a', '#c55f36', 0],
     ['#6d4aa8', '#ff9a5a', '#a86a3a', '#7a2f3a', 0], ['#141a44', '#3a2a6a', '#3a3a5a', '#2a2240', 1]].forEach(function (h, i) {
      paint('road' + i, function (c) {
        var r = seeded(50 + i * 7), g = c.createLinearGradient(0, 0, 0, 78);
        g.addColorStop(0, h[0]); g.addColorStop(1, h[1]);
        c.fillStyle = g; c.fillRect(0, 0, C, 80);
        if (h[4]) { for (var s = 0; s < 40; s++) { c.fillStyle = 'rgba(255,255,255,' + (0.4 + r() * 0.6) + ')'; c.fillRect(r() * C, r() * 60, 1.6, 1.6); } }
        else { c.fillStyle = i === 2 ? '#ffd98a' : '#ffffff'; c.beginPath(); c.arc(28 + i * 34, i === 2 ? 74 : 20, i === 2 ? 15 : 9, 0, TAU); c.fill(); }
        c.fillStyle = h[3];
        for (var m = 0; m < 5; m++) { var x = m * 30 - 8 + r() * 10, w = 16 + r() * 16, t = 40 + r() * 22; c.fillRect(x, t, w, 82 - t); c.fillRect(x + 4, t - 7, w * 0.4, 9); }
        c.fillStyle = h[2]; c.fillRect(0, 78, C, 50);
        c.fillStyle = 'rgba(40,20,30,0.18)'; for (var b = 0; b < 26; b++) c.fillRect(r() * C, 82 + r() * 20, 6, 2);
        c.fillStyle = '#514a56'; c.fillRect(0, 106, C, 17);
        c.fillStyle = '#ffd23a'; for (var q = 0; q < 6; q++) c.fillRect(4 + q * 22, 113.6, 12, 2);
        // a cactus, a pole, and the odd one who is walking it
        c.fillStyle = i === 3 ? '#22343a' : '#3f8f4a'; var cx = 20 + i * 22; c.fillRect(cx, 74, 5, 28); c.fillRect(cx - 7, 82, 4, 10); c.fillRect(cx - 7, 89, 8, 4);
        c.fillRect(cx + 8, 78, 4, 9); c.fillRect(cx + 4, 84, 8, 4);
        c.fillStyle = '#4a2f28'; c.fillRect(104 - i * 12, 52, 3, 54); c.fillRect(96 - i * 12, 58, 19, 2.4);
      });
    });

    // what eight long cars look like after everybody has had a turn with a can
    [0, 1].forEach(function (v) {
      paint('graffiti' + v, function (c) {
        var r = seeded(83 + v * 41), inks = ['#ffd23a', '#5affea', '#ff5a9a', '#ffffff', '#7dff6a', '#ff8a2a', '#8a4fd0'];
        for (var k = 0; k < 22; k++) {
          c.strokeStyle = inks[Math.floor(r() * 7)]; c.lineWidth = 2 + r() * 6; c.lineCap = 'round';
          var x = r() * C, y = r() * C;
          c.beginPath(); c.moveTo(x, y); c.bezierCurveTo(x + r() * 60 - 30, y + r() * 60 - 30, x + r() * 80 - 40, y + r() * 60 - 30, x + r() * 70 - 35, y + r() * 60 - 30);
          c.stroke();
        }
        words(c, v ? 'BIG' : 'DOT', 38 + v * 20, 34, 30, inks[v], '#231c28');
        words(c, v ? 'WOZ' : '4EVER', 80 - v * 20, 66, 26, inks[3 + v], '#231c28');
        words(c, v ? 'HERE' : 'STU', 58, 100, 30, inks[1 + v * 4], '#231c28');
      });
    });
  }

  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var hash = Rigs.hash, wander = Rigs.wander, approach = Rigs.approach, clamp = Rigs.clamp;

    /* The day going: the sun is over the badlands when the first wave comes
       and by the fifth there is nothing left but the neon.  The light goes
       with it -- gold on whatever looks west, blue in the shade -- which the
       renderer takes from its sun's own colour; that is lent for the length
       of the frame and handed straight back, so nowhere else is lit by it. */
    var HOURS = [
      { top: [0.36, 0.50, 0.84], low: [1.0, 0.80, 0.55], tint: [1.0, 0.84, 0.66], sun: [-0.62, 0.42, -0.50],
        ray: [1.62, 1.24, 0.80], sky: [0.42, 0.45, 0.60], soil: [0.40, 0.32, 0.30], clouds: 0.5 },
      { top: [0.40, 0.38, 0.74], low: [1.0, 0.66, 0.46], tint: [1.0, 0.72, 0.60], sun: [-0.68, 0.32, -0.48],
        ray: [1.62, 1.06, 0.62], sky: [0.42, 0.40, 0.60], soil: [0.40, 0.30, 0.32], clouds: 0.55 },
      { top: [0.32, 0.25, 0.60], low: [1.0, 0.48, 0.48], tint: [1.0, 0.56, 0.62], sun: [-0.72, 0.22, -0.46],
        ray: [1.45, 0.82, 0.62], sky: [0.40, 0.35, 0.60], soil: [0.38, 0.27, 0.34], clouds: 0.6 },
      { top: [0.18, 0.18, 0.46], low: [0.80, 0.36, 0.58], tint: [0.86, 0.50, 0.76], sun: [-0.70, 0.30, -0.44],
        ray: [0.92, 0.62, 0.86], sky: [0.38, 0.36, 0.62], soil: [0.34, 0.27, 0.40], clouds: 0.5 },
      { top: [0.07, 0.09, 0.28], low: [0.34, 0.24, 0.56], tint: [0.44, 0.46, 0.86], sun: [-0.46, 0.62, -0.42],
        ray: [0.62, 0.68, 1.06], sky: [0.33, 0.36, 0.62], soil: [0.32, 0.28, 0.44], clouds: 0.35 }
    ];
    function hex(c) {
      var n = 0;
      for (var i = 0; i < 3; i++) n = n * 256 + Math.round(clamp(c[i], 0, 1) * 255);
      return '#' + (0x1000000 + n).toString(16).slice(1);
    }
    function between(a, b, k) {
      var out = [];
      for (var i = 0; i < a.length; i++) out.push(a[i] + (b[i] - a[i]) * k);
      return out;
    }
    Rigs.register('bigthings_sunset', function () {
      var st = { h: -1, sent: '' };
      return {
        radius: 5000,
        update: function (dt, t, ctx) {
          var w = ctx.wave ? ctx.wave() : null;
          var want = clamp(((w && w.wave) || 1) - 1, 0, HOURS.length - 1);
          st.h = st.h < 0 ? want : approach(st.h, want, 0.12, dt);
        },
        draw: function (pen) {
          var r = pen.r, k = Math.min(HOURS.length - 1.0001, Math.max(0, st.h)), n = Math.floor(k), f = k - n;
          if (!r || !r.setSky) return;
          var a = HOURS[n], b = HOURS[n + 1];
          var top = hex(between(a.top, b.top, f)), low = hex(between(a.low, b.low, f));
          if (top + low !== st.sent) {
            st.sent = top + low;
            r.setSky({ top: top, horizon: low, sun: between(a.sun, b.sun, f), tint: hex(between(a.tint, b.tint, f)),
                       clouds: a.clouds + (b.clouds - a.clouds) * f });
          }
          var kept = [r.sunColor, r.skyAmbient, r.groundAmbient];
          r.sunColor = between(a.ray, b.ray, f);
          r.skyAmbient = between(a.sky, b.sky, f);
          r.groundAmbient = between(a.soil, b.soil, f);
          Promise.resolve().then(function () { r.sunColor = kept[0]; r.skyAmbient = kept[1]; r.groundAmbient = kept[2]; });
        }
      };
    });

    // ------------------------------------------------------------- shared
    var CHERRY = '#e0263c', TURQ = '#22b8b2', GOLD = '#f4b62c', CREAM = '#fff0d8', WHITE = '#fbf6ea', INK = '#231c28';
    var SKIN = '#f3b78c', SHIRT = '#d42a34', BEARD = '#6b3a22', STEEL = '#aeb4bd';
    var LURE = 16;

    function viewer(ctx) { var v = ctx.viewer ? ctx.viewer() : null; return v && v.eye ? v.eye : null; }
    function viewerNear(ctx, p, d) {
      var e = viewer(ctx);
      return !!(e && Math.hypot(e[0] - p[0], e[2] - p[2]) < d);
    }
    function waveOf(ctx) { return ctx.wave ? ctx.wave() : null; }
    function lureOn(ctx) { var w = waveOf(ctx); return !!(w && w.lure); }
    /* How far the day has gone: 0 while the sun is up, 1 once it is dark
       (the neon and the lamps come up with it). */
    function dusk(ctx) {
      var w = waveOf(ctx);
      return clamp((((w && w.wave) || 1) - 1) / 3, 0, 1);
    }
    function ease(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
    function mixHex(a, b, k) {
      var x = Rigs.rgb(a), y = Rigs.rgb(b);
      return hex([x[0] + (y[0] - x[0]) * k, x[1] + (y[1] - x[1]) * k, x[2] + (y[2] - x[2]) * k]);
    }
    var mixes = {};
    /* (the same, a few steps between the two, so the colour table stays small) */
    function blend(a, b, k) {
      var n = Math.round(clamp(k, 0, 1) * 8), key = a + b + n;
      return mixes[key] || (mixes[key] = mixHex(a, b, n / 8));
    }

    // --------------------------------------------------------------- neon
    /* The signwriter's alphabet: every letter as bent glass, strokes from
       point to point ("xy" pairs on a grid four wide and six high). */
    var GLYPH = {
      A: '00 04 26 44 40;02 42', B: '00 06 36 45 44 33 03;33 42 41 30 00', C: '45 36 16 05 01 10 30 41',
      D: '00 06 26 44 42 20 00', E: '46 06 00 40;03 33', F: '46 06 00;03 33', G: '45 36 16 05 01 10 30 41 43 23',
      H: '00 06;40 46;03 43', I: '10 16', J: '01 10 30 41 46', K: '00 06;46 03 40', L: '06 00 40',
      M: '00 06 23 46 40', N: '00 06 40 46', O: '10 01 05 16 36 45 41 30 10', P: '00 06 36 45 44 33 03',
      Q: '10 01 05 16 36 45 41 30 10;22 40', R: '00 06 36 45 44 33 03;23 40', S: '45 36 16 05 04 13 33 42 41 30 10 01',
      T: '06 46;26 20', U: '06 01 10 30 41 46', V: '06 20 46', W: '06 10 23 30 46', X: '00 46;06 40',
      Y: '06 23 46;23 20', Z: '06 46 00 40', 0: '10 01 05 16 36 45 41 30 10', 1: '15 26 20', 2: '05 16 36 45 44 00 40',
      3: '05 16 36 45 44 33 42 41 30 10 01;13 33', 4: '30 36 02 42', 5: '46 06 03 33 42 41 30 10 01',
      6: '45 36 16 05 01 10 30 41 42 33 03', 7: '06 46 20', 8: '13 04 05 16 36 45 44 33 13 02 01 10 30 41 42 33',
      9: '01 10 30 41 45 36 16 05 04 13 43', '!': '16 12;11 10', '?': '05 16 36 45 44 23 22;21 20', "'": '16 14',
      '.': '10 11', ',': '11 00', '-': '13 33', '>': '05 43 01', '<': '45 03 41', '+': '13 33;25 21'
    };
    var WIDE = { I: 2, '!': 2, "'": 2, '.': 2, ',': 2, ' ': 2.4, '1': 3.2 };
    /* A line of lettering as strokes: [letter's number, x, y, length, turn]. */
    var lines = {};
    function strokes(text) {
      if (lines[text]) return lines[text];
      var out = { bars: [], w: 0, n: 0 }, x = 0;
      text.split('').forEach(function (ch) {
        var g = GLYPH[ch];
        if (g) {
          g.split(';').forEach(function (run) {
            var pts = run.split(' ');
            for (var i = 0; i + 1 < pts.length; i++) {
              var ax = +pts[i][0], ay = +pts[i][1], bx = +pts[i + 1][0], by = +pts[i + 1][1];
              out.bars.push([out.n, x + (ax + bx) / 2, (ay + by) / 2 - 3, Math.hypot(bx - ax, by - ay),
                             Math.atan2(by - ay, bx - ax)]);
            }
          });
          out.n++;
        }
        x += (WIDE[ch] || 4) + 1.5;
      });
      out.w = Math.max(0, x - 1.5);
      lines[text] = out;
      return out;
    }
    /* ``text`` in ``f`` (its middle at the origin, read from f's +z), letters
       ``size`` high; ``lit(letter)`` how bright each one is, 0..1. */
    function lettering(pen, f, text, size, colour, lit, thick) {
      var s = strokes(text), k = size / 6, w = (thick || 0.13) * size;
      for (var i = 0; i < s.bars.length; i++) {
        var b = s.bars[i], on = lit ? lit(b[0], s.n) : 1;
        var x = (b[1] - s.w / 2) * k, y = b[2] * k, len = b[3] * k + w;
        if (on > 0.05) {
          pen.part(f, 'box', [x, y, 0], [len, w, w], on > 0.6 ? colour : blend('#4a3a46', colour, on), { rz: b[4], m: 'neon' });
          if (pen.near && on > 0.5) {
            pen.part(f, 'box', [x, y, -0.05], [len + w * 1.6, w * 2.8, 0.05], colour, { rz: b[4], m: 'neon', a: 0.22 * on });
          }
        } else {
          pen.part(f, 'box', [x, y, 0], [len, w * 0.8, w * 0.8], '#5a4a56', { rz: b[4] });
        }
      }
    }
    /* What a sign is doing: ``mode`` 'sign' comes on in the dusk with a
       stutter and buzzes now and then; 'write' a letter at a time, then the
       whole of it twice; 'chase' a gap running along it; 'dead' hardly ever. */
    function sparkle(mode, t, seed, n) {
      if (mode === 'write') {
        var len = n * 0.22 + 3.2, u = t % len;
        return function (i) {
          if (u < n * 0.22) return i <= u / 0.22 ? 1 : 0;
          var v = u - n * 0.22;
          return v > 2.8 ? 0 : (v % 0.7 < 0.45 || v > 1.4 ? 1 : 0);
        };
      }
      if (mode === 'chase') return function (i) { return (i + 60 - Math.floor(t * 5) % 60) % 5 ? 1 : 0.15; };
      if (mode === 'dead') {
        return function (i) {
          var q = hash(Math.floor(t * 9) + i * 31 + seed);
          return hash(Math.floor(t / 7) + i * 7 + seed) > 0.72 ? (q > 0.35 ? 1 : 0.1) : 0;
        };
      }
      return function (i) {
        if (hash(i * 13 + seed) < 0.86) return 1;                      // (one letter in seven is on its way out)
        return hash(Math.floor(t * 14) + i + seed) > 0.12 + 0.3 * (wander(t * 0.9, i + seed) > 0.3 ? 1 : 0) ? 1 : 0.1;
      };
    }
    Rigs.register('bigthings_neon', function (spec) {
      var f = frame(spec.p, spec.yaw), size = spec.size || 3, n = strokes(spec.text).n;
      var seed = Math.abs(Math.round(spec.p[0] * 3 + spec.p[2] * 7)) % 97;
      return {
        radius: 30 + size * 6,
        draw: function (pen, t) {
          lettering(pen, f, spec.text, size, spec.colour || '#ff5a7a', sparkle(spec.mode, t, seed, n), spec.thick);
        }
      };
    });

    // ---------------------------------------------------- the Lumberjack
    /* What the Lumberjack says, written up in the air in lights: for the
       string, for the waves, and now and then to nobody at all. */
    var HOWDY = ['HOWDY, FOLKS!', 'WELCOME TO', 'BIG THINGS PARK!', 'NOTHING SMALL', 'ABOUT IT!', 'MIND THE AXE!'];
    var ASIDES = ['NICE HATS.', 'IS IT ME OR', 'ARE THEY SHORT?', 'STILL OPEN!', 'KIDS GO FREE.', 'MY FEET ARE TICKET OFFICES.',
                  'TIMBER...', 'LOOK, NO HANDS. ONE HAND.', 'I USED TO BE A TREE.'];
    Rigs.register('bigthings_head', function (spec) {
      var p = spec.p, st = { yaw: 0, nod: 0, said: null, at: -100, want: 0, look: 0, lure: -100, beat: -100 };
      var words = { wave: 'HERE THEY COME!', cleared: 'TIMBER!', roar: "NOW THAT'S BIG.", wipe: 'DRIVE SAFE NOW.' };
      function say(text, t) { st.said = text; st.at = t; }
      return {
        radius: 90,
        event: function (kind) {
          var t = Rigs.clock();
          if (kind === 'lure') { st.lure = t; st.beat = t; }
          else if (words[kind] && t - st.lure > LURE) say(words[kind], t);
        },
        update: function (dt, t, ctx) {
          // the head follows whoever is nearest the stump, slowly: it weighs a ton
          st.look -= dt;
          if (st.look <= 0) {
            st.look = 0.8;
            var zs = ctx.zombies ? ctx.zombies() : [], best = 170, seen = null;
            for (var i = 0; i < zs.length; i++) {
              var q = zs[i].pos, d = q ? Math.hypot(q[0] - p[0], q[2] - p[2] + 40) : 1e9;
              if (d < best) { best = d; seen = q; }
            }
            st.want = seen ? clamp(-Math.atan2(seen[0] - p[0], -(seen[2] - p[2])), -1.15, 1.15) : wander(t * 0.12, 3) * 0.8;
          }
          if (t - st.lure < LURE) st.want = Math.sin(t * 0.7) * 0.35;
          st.yaw = approach(st.yaw, st.want, 1.1, dt);
          if (t - st.lure < LURE && t - st.beat > 3.9 && ctx.sound) { st.beat = t; ctx.sound('ll_bigthings_howdy', p, 1); }
        },
        draw: function (pen, t, ctx) {
          var lure = t - st.lure, talking = lure >= 0 && lure < LURE, text = null, age = 0;
          if (talking) { var k = Math.floor(lure / 2.6); text = HOWDY[k % HOWDY.length]; age = lure - k * 2.6; }
          else if (st.said && t - st.at < 3.2) { text = st.said; age = t - st.at; }
          else {
            var slot = Math.floor(t / 41), at = slot * 41 + hash(slot) * 30;
            if (t > at && t - at < 3 && hash(slot + 0.5) > 0.4) {
              text = ASIDES[Math.floor(hash(slot + 9) * ASIDES.length)]; age = t - at;
            }
          }
          var open = text && age < 2.2 ? Math.abs(Math.sin(age * 11)) * (0.4 + 0.6 * hash(Math.floor(age * 6))) : 0;
          var base = frame(p, Math.PI), f = child(base, [0, 0, 0], open * 0.05, st.yaw, 0);
          // the head, faceless under all that hair
          pen.part(f, 'rbox', [0, 14, 0], [29, 27, 25], SKIN);
          pen.part(f, 'box', [-15.4, 15.5, -1], [3, 6.4, 5.4], SKIN);
          pen.part(f, 'box', [15.4, 15.5, -1], [3, 6.4, 5.4], SKIN);
          var jaw = child(f, [0, 8.4, 0], open * 0.16, 0, 0);
          pen.part(jaw, 'box', [0, -3.4, 8.4], [31, 9, 12], BEARD, { st: 1 });
          pen.part(jaw, 'box', [0, -9.0, 9.4], [25, 5, 11], '#5c3020');
          pen.part(jaw, 'box', [0, -12.8, 10.4], [16, 4, 9], '#4e281a');
          pen.part(f, 'box', [-14.6, 11, 4], [4, 13, 13], BEARD);
          pen.part(f, 'box', [14.6, 11, 4], [4, 13, 13], BEARD);
          pen.part(f, 'box', [-5.9, 12.2 + open, 14.4], [12.4, 4.4, 4.6], '#8a4e2c', { rz: 0.2 });
          pen.part(f, 'box', [5.9, 12.2 + open, 14.4], [12.4, 4.4, 4.6], '#8a4e2c', { rz: -0.2 });
          var brow = open * 1.6 + (text && age < 0.5 ? 1.4 : 0);
          pen.part(f, 'box', [-7.2, 20.4 + brow, 13.2], [10, 2.8, 3.4], '#5c3020', { rz: -0.12 - open * 0.1 });
          pen.part(f, 'box', [7.2, 20.4 + brow, 13.2], [10, 2.8, 3.4], '#5c3020', { rz: 0.12 + open * 0.1 });
          // the knitted cap, and the lights round it
          pen.part(f, 'box', [0, 27.0, -0.4], [33, 6.4, 29], CREAM, { st: 1 });
          pen.part(f, 'box', [0, 33.4, -0.6], [30, 6.4, 26], CHERRY);
          pen.part(f, 'box', [0, 38.4, -0.8], [24, 3.8, 20], CHERRY);
          pen.part(f, 'box', [0, 43.4, -0.8], [10, 7, 10], WHITE, { rx: talking ? Math.sin(t * 9) * 0.12 : 0 });
          var dark = dusk(ctx), run = Math.floor(t * (talking ? 12 : 3));
          for (var i = 0; i < 28; i++) {
            var side = i < 8 ? 0 : (i < 14 ? 1 : (i < 22 ? 2 : 3));
            var u = side === 0 ? -14 + 4 * i : (side === 1 ? 10 - 4 * (i - 8) : (side === 2 ? 14 - 4 * (i - 14) : -10.4 + 4 * (i - 22)));
            var at2 = side === 0 ? [u, 27, 14.4] : (side === 1 ? [16.8, 27, u] : (side === 2 ? [u, 27, -15.2] : [-16.8, 27, u]));
            var on = talking ? (i + run) % 3 !== 0 : ((i + run) % 7 === 0 || dark > 0.5);
            pen.part(f, 'sph', at2, [1.9, 1.9, 1.9], on ? (i % 2 ? '#fff2b0' : '#ff9a4a') : '#8a6a4a', on ? { m: 'neon' } : null);
          }
          // and the words, in lights across the jeans, big enough to read from
          // the highway (for whoever is in front: from behind they are noises)
          if (text && !(pen.eye && pen.eye[2] > p[2] + 4)) {
            var pop = age < 0.25 ? ease(age / 0.25) * 1.12 : (age < 0.35 ? 1.12 - (age - 0.25) * 1.2 : 1);
            if (talking ? age < 2.35 : age < 2.8) {
              var wide = strokes(text).w / 6, sz = Math.min(talking ? 12 : 8, 104 / wide) * pop;
              var g = child(base, [0, -63 + Math.sin(t * 2) * 0.6, 27], 0.12, 0, 0);
              lettering(pen, g, text, sz, talking ? (Math.floor(lure / 2.6) % 2 ? '#5affea' : '#ffd23a') : '#ffb05a', null, 0.16);
              lettering(pen, child(g, [0.1 * sz, -0.1 * sz, -0.9], 0, 0, 0), text, sz, '#8c1f33', null, 0.2);
            }
          }
        }
      };
    });

    /* The axe arm.  At rest the axe is over the shoulder; for the string it
       comes down on the stump again and again, and the chips fly. */
    var SWING = [[0, -0.3, -1.75, -0.45], [1.1, -2.45, -0.75, -0.5], [1.35, -2.55, -0.7, -0.4], [1.7, -0.78, -0.05, 0.22],
                 [1.8, -0.82, -0.05, 0.22], [2.3, -0.78, -0.05, 0.22], [3.5, -0.3, -1.75, -0.45]];
    function keyed(table, u) {
      for (var i = 1; i < table.length; i++) {
        if (u <= table[i][0]) {
          var a = table[i - 1], b = table[i], k = ease((u - a[0]) / (b[0] - a[0])), out = [];
          for (var j = 1; j < a.length; j++) out.push(a[j] + (b[j] - a[j]) * k);
          return out;
        }
      }
      return table[table.length - 1].slice(1);
    }
    Rigs.register('bigthings_axe', function (spec) {
      var p = spec.p, foot = spec.foot_p || [p[0], 3, p[2] - 56], st = { lure: -100, one: -100, hit: -100 };
      return {
        radius: 130,
        event: function (kind) {
          var t = Rigs.clock();
          if (kind === 'lure') st.lure = t;
          else if (kind === 'wave') st.one = t;
        },
        update: function (dt, t, ctx) {
          var u = t - st.lure < LURE ? (t - st.lure) % 4 : (t - st.one < 4 ? t - st.one : -1);
          if (u >= 1.62 && u < 2 && t - st.hit > 1.5) {
            st.hit = t;
            if (ctx.sound) ctx.sound('ll_bigthings_chop', foot, 1);
          }
        },
        draw: function (pen, t) {
          var u = t - st.lure < LURE ? (t - st.lure) % 4 : (t - st.one < 4 ? t - st.one : -1);
          var k = u >= 0 ? keyed(SWING, u) : [-0.3 + Math.sin(t * 0.8) * 0.02, -1.75, -0.45 + Math.sin(t * 0.8) * 0.02];
          var f = frame(p, Math.PI);
          var upper = child(f, [0, 0, 0], k[0], 0, 0);
          pen.part(upper, 'box', [0, -11, 0], [15, 24, 15], SHIRT, { dec: 'bt_plaid', dw: 1 });
          var fore = child(upper, [0, -23, 0], k[1], 0, 0);
          pen.part(fore, 'box', [0, 0, 0], [14.6, 11, 14.6], SHIRT, { dec: 'bt_plaid', dw: 1 });
          pen.part(fore, 'box', [0, -10, 0], [13, 18, 13], SHIRT, { dec: 'bt_plaid', dw: 1 });
          pen.part(fore, 'box', [0, -20, 0], [15, 4, 15], '#f2e4d0');
          var hand = child(fore, [0, -25.5, 0], k[2], 0, 0);
          pen.part(hand, 'box', [0, 0, 0], [13, 9, 12], SKIN);
          for (var i = 0; i < 4; i++) pen.part(hand, 'box', [-4.8 + i * 3.2, -0.4, 6.4], [2.9, 7.4, 2.4], '#e8a87c');
          // the axe: hickory, and a head of painted steel
          pen.part(hand, 'box', [0, -20, 1.2], [3.6, 66, 4.6], '#c98f55');
          pen.part(hand, 'box', [0, 13, 1.2], [4.4, 3, 6], '#8a5a30');
          pen.part(hand, 'box', [0, -50, 1.2], [6.4, 11, 10], STEEL, { m: 'metal' });
          pen.part(hand, 'box', [0, -50, 9.4], [4.6, 15, 8], CHERRY);
          pen.part(hand, 'box', [0, -50, 15.6], [2.4, 19, 5], '#eef2f6', { m: 'metal' });
          pen.part(hand, 'box', [0, -50, -6.4], [6, 9, 6], STEEL, { m: 'metal' });
          // chips off the stump
          var h = t - st.hit;
          if (h >= 0 && h < 1.5) {
            for (var c = 0; c < (pen.near ? 26 : 12); c++) {
              var a = hash(c + 1) * TAU, v = 14 + hash(c + 40) * 26, up = 26 + hash(c + 80) * 26;
              var y = foot[1] + up * h - 31 * h * h;
              if (y < foot[1]) continue;
              var s = 1 + hash(c + 7) * 1.8;
              pen.part(frame([foot[0] + Math.sin(a) * v * h, y, foot[2] + Math.cos(a) * v * h], a + h * 7), 'box', [0, 0, 0],
                       [s * 1.6, s * 0.4, s], c % 3 ? '#efc483' : '#8a5430', { rx: h * (4 + c % 5) });
            }
            pen.part(frame([foot[0], foot[1] + 0.3, foot[2]], 0), 'cyl', [0, 0, 0], [10 + h * 50, 0.3, 10 + h * 50], '#f3d9ae',
                     { a: Math.max(0, 0.4 - h * 0.3) });
          }
        }
      };
    });

    /* The string: a ring the size of a cartwheel on a cord.  Pulled, it goes
       reeling back up into the shirt while the voice runs, and comes down
       again after. */
    Rigs.register('bigthings_string', function (spec) {
      var p = spec.p, foot = spec.foot || 6, st = { lure: -100 };
      return {
        radius: 60,
        event: function (kind) { if (kind === 'lure') st.lure = Rigs.clock(); },
        draw: function (pen, t) {
          var u = t - st.lure, y = foot;
          if (u >= 0 && u < 0.35) y = foot - 2.2 * ease(u / 0.35);
          else if (u < LURE) y = foot - 2.2 + (p[1] - foot - 4) * ease((u - 0.35) / (LURE - 1));
          else if (u < LURE + 5) y = p[1] - 6 + (foot - p[1] + 6) * ease((u - LURE) / 5);
          var sway = 0.02 + 0.05 * Math.max(0, 1 - Math.abs(u - 0.6));
          var f = child(frame(p, 0), [0, 0, 0], 0, 0, Math.sin(t * 1.3) * sway);
          var len = p[1] - y - 2.6;
          pen.part(f, 'cyl', [0, -len / 2, 0], [0.5, len, 0.5], WHITE);
          pen.part(f, 'torus', [0, -len - 2.4, 0], [6.4, 7, 6.4], GOLD, { m: 'metal', rx: Math.PI / 2 });
          if (pen.near && u > LURE + 5) {
            pen.part(f, 'torus', [0, -len - 2.4, 0], [7.4 + Math.sin(t * 4) * 0.5, 5, 7.4 + Math.sin(t * 4) * 0.5], '#fff2b0',
                     { m: 'neon', a: 0.3, rx: Math.PI / 2 });
          }
        }
      };
    });

    /* The heart, on its chains in the chest: it beats, faster when there is
       a wave on.  All heart, and most of it is that. */
    var HEART = ['.##.##.', '#######', '#######', '.#####.', '..###..', '...#...'];
    Rigs.register('bigthings_heart', function (spec) {
      var p = spec.p, top = spec.top || p[1] + 14, st = { phase: 0, rate: 1 };
      return {
        radius: 24,
        update: function (dt, t, ctx) {
          var w = waveOf(ctx);
          st.rate = approach(st.rate, lureOn(ctx) ? 2.6 : (w && w.phase === 'active' ? 1.5 : 0.9), 0.8, dt);
          st.phase += dt * st.rate;
          if (Math.floor(st.phase) !== st.beat) {
            st.beat = Math.floor(st.phase);
            if (ctx.sound && viewerNear(ctx, p, 46)) ctx.sound('ll_bigthings_heart', p, 0.5);
          }
        },
        draw: function (pen, t) {
          var u = st.phase % 1, k = 1 + 0.13 * Math.exp(-u * 9) + 0.08 * Math.exp(-Math.abs(u - 0.28) * 14);
          var f = frame([p[0], p[1] + Math.sin(t) * 0.2, p[2]], Math.sin(t * 0.3) * 0.25, k);
          for (var r = 0; r < HEART.length; r++) {
            for (var c = 0; c < 7; c++) {
              if (HEART[r][c] !== '#') continue;
              var edge = r === 0 || c === 0 || c === 6 || r >= 3;
              pen.part(f, 'box', [(c - 3) * 1.9, (2.5 - r) * 1.9, 0], [1.9, 1.9, edge ? 3.2 : 4.6],
                       r === 1 && c === 1 ? '#ffb0b8' : (edge ? '#c81e34' : '#f0364a'), { m: 'neon' });
            }
          }
          pen.part(f, 'box', [0, 0, 0], [17, 15, 0.1], '#ff4a5a', { m: 'neon', a: 0.12 * k });
          for (var s = -1; s <= 1; s += 2) pen.rod(point(f, [s * 3.8, 5.6, 0]), [p[0] + s * 6, top, p[2]], 0.4, '#8d8a96', { m: 'metal' });
        }
      };
    });

    /* The voice: a tape deck with reels like dustbin lids and a needle. */
    Rigs.register('bigthings_reels', function (spec) {
      var f = frame(spec.p, Math.PI), st = { a: 0, v: 0.4 };
      return {
        radius: 16,
        update: function (dt, t, ctx) { st.v = approach(st.v, lureOn(ctx) ? 7 : 0.5, 2, dt); st.a += dt * st.v; },
        draw: function (pen, t, ctx) {
          var on = lureOn(ctx);
          for (var s = -1; s <= 1; s += 2) {
            var r = child(f, [s * 3.9, 0.6, 0.1], 0, 0, -st.a);
            pen.part(r, 'cyl', [0, 0, 0], [6.4, 0.3, 6.4], '#6a4a34', { rx: Math.PI / 2 });
            for (var k = 0; k < 3; k++) pen.part(r, 'box', [0, 0, 0.24], [6.8, 1.0, 0.2], STEEL, { rz: k * Math.PI / 3, m: 'metal' });
            pen.part(r, 'cyl', [0, 0, 0.3], [1.6, 0.4, 1.6], CHERRY, { rx: Math.PI / 2 });
          }
          var needle = on ? -0.6 + Math.abs(Math.sin(t * 9)) * 1.3 : -0.8 + 0.1 * Math.sin(t * 2);
          pen.part(f, 'box', [0, -3.6, 0.1], [3.6, 1.7, 0.2], '#fff2c8', { m: 'neon' });
          pen.part(child(f, [0, -4.3, 0.24], 0, 0, -needle), 'box', [0, 0.7, 0], [0.14, 1.5, 0.08], INK);
          pen.part(f, 'sph', [6.2, -3.6, 0.2], [0.9, 0.9, 0.9], on || t % 2 < 1 ? '#ff3a3a' : '#5a2a2a', { m: 'neon' });
        }
      };
    });

    // -------------------------------------------------------- the teapot
    /* Tea, for ever: from the spout in one long amber rope into the cup. */
    Rigs.register('bigthings_pour', function (spec) {
      var a = spec.p, b = spec.to_p, st = { heard: 0 };
      return {
        radius: 60,
        update: function (dt, t, ctx) {
          if (t - st.heard > 2.2 && ctx.sound && viewerNear(ctx, b, 40)) { st.heard = t; ctx.sound('ll_bigthings_tea', b, 0.5); }
        },
        draw: function (pen, t) {
          var n = pen.near ? 11 : 6, last = null;
          for (var i = 0; i <= n; i++) {
            var u = i / n, q = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u * u, a[2] + (b[2] - a[2]) * u];
            if (last) pen.rod(last, q, 2.6 - u * 0.9 + 0.2 * Math.sin(t * 14 - i * 1.7), '#b8622a', { m: 'glass', a: 0.86 });
            last = q;
          }
          for (var r = 0; r < 3; r++) {
            var v = (t * 0.6 + r / 3) % 1;
            pen.part(frame([b[0], b[1] + 0.3, b[2]], 0), 'cyl', [0, 0, 0], [3 + v * 14, 0.08, 3 + v * 14], '#ffd9a0', { a: 0.4 * (1 - v) });
          }
          for (var s = 0; s < 6; s++) {
            var w = (t * 0.22 + s / 6) % 1;
            pen.part(frame([b[0] + wander(t * 0.4, s) * 8, b[1] + 2 + w * 22, b[2] + wander(t * 0.4, s + 9) * 8], 0), 'sph', [0, 0, 0],
                     [3 + w * 6, 3 + w * 6, 3 + w * 6], '#fff6ea', { a: 0.2 * (1 - w) });
          }
        }
      };
    });

    /* The jukebox: bubbles up its sides, its records changing by the wave. */
    Rigs.register('bigthings_jukebox', function (spec) {
      var f = frame(spec.p, spec.yaw), st = { heard: -30 };
      return {
        radius: 10,
        update: function (dt, t, ctx) {
          var w = waveOf(ctx);
          if (t - st.heard > 13 && ctx.sound && viewerNear(ctx, spec.p, 26) && !(w && w.phase === 'active')) {
            st.heard = t; ctx.sound('ll_bigthings_juke', spec.p, 0.6);
          }
        },
        draw: function (pen, t) {
          var hop = Math.abs(Math.sin(t * 4)) * 0.06;
          pen.part(f, 'box', [0, 2.2, 0], [3.4, 4.4, 2.4], CHERRY);
          pen.part(f, 'box', [0, 4.8, 0], [2.8, 1.0, 2.2], GOLD);
          pen.part(f, 'box', [0, 5.6, 0], [1.8, 0.8, 1.8], CREAM);
          pen.part(f, 'box', [0, 3.3, 1.22], [2.3, 1.5, 0.12], '#8ff0ea', { m: 'neon' });
          pen.part(child(f, [0, 3.3, 1.34], 0, 0, -t * 2.2), 'cyl', [0, 0, 0], [1.3, 0.08, 1.3], INK, { rx: Math.PI / 2 });
          for (var k = 0; k < 3; k++) pen.part(f, 'box', [0, 0.7 + 0.5 * k, 1.25], [2.2 - 0.3 * k, 0.22, 0.12], CREAM);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 1.45, 2.4 + hop, 1.2], [0.4, 3.8, 0.3], ['#ff5a7a', '#ffd23a', '#5affea'][Math.floor(t * 1.6 + (s > 0 ? 1 : 0)) % 3],
                     { m: 'neon' });
            for (var b = 0; b < 3; b++) {
              pen.part(f, 'sph', [s * 1.45, 0.8 + ((t * 0.8 + b / 3) % 1) * 3.2, 1.4], [0.26, 0.26, 0.26], WHITE, { m: 'neon' });
            }
          }
        }
      };
    });

    // ---------------------------------------------------- around the park
    /* Smoke from a chimney, in square puffs. */
    Rigs.register('bigthings_smoke', function (spec) {
      var p = spec.p;
      return {
        radius: 40,
        draw: function (pen, t) {
          for (var i = 0; i < 7; i++) {
            var u = (t * 0.14 + i / 7) % 1, s = 1.6 + u * 5;
            pen.part(frame([p[0] + u * u * 14, p[1] + u * 20, p[2] + wander(t * 0.3, i) * 3 * u], t * 0.3 + i), 'box', [0, 0, 0],
                     [s, s * 0.8, s], '#f0e2d8', { a: 0.5 * (1 - u) });
          }
        }
      };
    });

    /* Washing day at the shoe: eight very odd socks on one line. */
    Rigs.register('bigthings_washing', function (spec) {
      var a = spec.p, b = spec.to_p, hues = [CHERRY, WHITE, GOLD, TURQ, '#ff9ac0', WHITE, '#8a4fd0', CHERRY];
      var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) - Math.PI / 2;
      return {
        radius: 24,
        draw: function (pen, t) {
          pen.rod(a, b, 0.14, '#e2d2b8');
          for (var k = 0; k < 8; k++) {
            var u = (k + 0.7) / 8.4, sag = Math.sin(u * Math.PI) * 0.5;
            var f = child(frame([a[0] + (b[0] - a[0]) * u, a[1] - sag, a[2] + (b[2] - a[2]) * u], yaw), [0, 0, 0],
                          0.25 + 0.35 * Math.sin(t * 2.1 + k) + 0.2 * wander(t, k), 0, 0);
            pen.part(f, 'box', [0, -1.3, 0], [1.1, 2.6, 0.24], hues[k]);
            pen.part(f, 'box', [0.45, -2.8, 0], [1.9, 0.9, 0.26], hues[k]);
            pen.part(f, 'box', [0, -0.5, 0], [1.16, 0.4, 0.28], hues[(k + 3) % 8]);
          }
        }
      };
    });

    // ----------------------------------------------------------- the piano
    /* The keys play themselves: a light runs along them, each going down as
       it passes, to a tune the roll above has punched in it. */
    var RAG = [4, 7, 9, 11, 9, 7, 4, 2, 0, 2, 4, 7, 6, 4, 2, 4, 11, 14, 12, 11, 9, 7, 9, 4, 5, 7, 5, 4, 2, 0, 2, 4];
    var NOTES = ['#ff5a7a', '#ffd23a', '#5affea', '#b8ff9a', '#c9a0ff'];
    Rigs.register('bigthings_keys', function (spec) {
      var p = spec.p, n = spec.n, w = spec.wide, x1 = spec.x1, heard = -1;
      function note(i) { return RAG[((i % RAG.length) + RAG.length) % RAG.length] + 4; }
      return {
        at: [p[0] + 9, p[1], p[2] + n * w / 2],
        radius: 60,
        update: function (dt, t, ctx) {
          var i = Math.floor(t * 3.2);
          if (i === heard) return;
          heard = i;
          if (ctx.sound && viewerNear(ctx, [p[0] + 8, 0, p[2] + n * w / 2], 62) && i % 2 === 0) {
            ctx.sound('ll_bigthings_note' + (note(i) % 5), [p[0], p[1], p[2] + note(i) * w], 0.35);
          }
        },
        draw: function (pen, t) {
          var i = Math.floor(t * 3.2), u = t * 3.2 - i;
          for (var k = 0; k < 6; k++) {
            var q = note(i - k), on = k ? Math.max(0, 1 - (k + u) / 5) : 1;
            if (on <= 0) continue;
            var z = p[2] + (q % n + 0.5) * w, c = NOTES[q % 5];
            pen.part(frame([(p[0] + x1) / 2 - 4.6, p[1] + 0.07, z], 0), 'box', [0, 0, 0], [8.6, 0.06, w - 0.3], c, { m: 'neon', a: 0.75 * on });
            pen.part(frame([p[0] - 0.12, p[1] - 1.0, z], 0), 'box', [0, 0, 0], [0.12, 1.9, w - 0.3], c, { m: 'neon', a: 0.9 * on });
            if (k < 5) {
              // the note itself, floating off
              var up = (k + u) * 2.6, f = child(frame([x1 - 3 + wander(t, q) * 1.5, p[1] + 6 + up, z], -Math.PI / 2), [0, 0, 0], 0, 0, Math.sin(t * 3 + q) * 0.2);
              pen.part(f, 'box', [0, 0, 0], [1.7, 1.2, 0.4], c, { m: 'neon', a: on });
              pen.part(f, 'box', [0.7, 1.9, 0], [0.3, 3.4, 0.3], c, { m: 'neon', a: on });
              pen.part(f, 'box', [1.3, 3.2, 0], [1.3, 0.6, 0.3], c, { m: 'neon', a: on });
            }
          }
        }
      };
    });

    /* The roll in its window, winding down, punched with holes. */
    Rigs.register('bigthings_roll', function (spec) {
      var f = frame(spec.p, spec.yaw);
      return {
        radius: 24,
        draw: function (pen, t) {
          pen.part(f, 'box', [0, 0, 0.1], [13.4, 9.6, 0.2], '#fff6e0');
          for (var r = 0; r < 12; r++) {
            var v = (t * 0.16 + r / 12) % 1, i = Math.floor(t * 0.16 + r / 12) * 12 - r;
            for (var h = 0; h < 2; h++) {
              pen.part(f, 'box', [-5.6 + 11.2 * hash(i * 3 + h), 4.4 - v * 8.8, 0.24], [0.8, 0.4 + 0.5 * hash(i + h * 9), 0.1], INK);
            }
          }
          for (var s = -1; s <= 1; s += 2) {
            pen.part(child(f, [0, s * 4.9, 0.6], t * 1.2, 0, 0), 'box', [0, 0, 0], [15, 1.3, 1.3], GOLD, { m: 'metal' });
          }
        }
      };
    });

    /* Strings: a fan of them, ringing when a hammer has been by. */
    Rigs.register('bigthings_strings', function (spec) {
      var p = spec.p, z1 = spec.z1, n = spec.n, h = spec.high;
      return {
        at: [p[0], p[1] + h / 2, (p[2] + z1) / 2], radius: 40,
        draw: function (pen, t) {
          var hit = Math.floor(t * 3.2);
          for (var k = 0; k < n; k++) {
            var u = k / (n - 1), ring = (hash(hit + k * 7) > 0.8 ? Math.sin(t * 70) * 0.09 * (1 - (t * 3.2) % 1) : 0);
            pen.part(frame([p[0] + ring, p[1] + h / 2, p[2] + (z1 - p[2]) * u], 0), 'box', [0, 0, 0], [0.16 + 0.12 * (1 - u), h, 0.16 + 0.12 * (1 - u)],
                     ring ? '#fff2b0' : '#d8dde2', { m: ring ? 'neon' : 'metal' });
          }
        }
      };
    });

    /* Hammers over your head, felt noses nodding in time. */
    Rigs.register('bigthings_hammers', function (spec) {
      var p = spec.p, z1 = spec.z1, n = spec.n;
      return {
        at: [p[0], p[1], (p[2] + z1) / 2], radius: 40,
        draw: function (pen, t) {
          for (var k = 0; k < n; k++) {
            var z = p[2] + (z1 - p[2]) * k / (n - 1), i = Math.floor(t * 3.2), on = RAG[i % RAG.length] % n === k ? 1 - (t * 3.2) % 1 : 0;
            var f = child(frame([p[0], p[1], z], -Math.PI / 2), [0, 0, 0], -0.5 - on * 0.9, 0, 0);
            pen.part(f, 'box', [0, 3.2, 0], [0.7, 6.4, 0.7], '#c98f55');
            pen.part(f, 'box', [0, 6.6, 0.6], [2.2, 2.0, 3.4], '#fbe6c4');
            pen.part(f, 'box', [0, 6.6, 2.6], [2.0, 1.8, 0.9], CHERRY);
          }
        }
      };
    });

    Rigs.register('bigthings_metronome', function (spec) {
      var f = frame(spec.p, spec.yaw), last = 0;
      return {
        radius: 24,
        update: function (dt, t, ctx) {
          var s = Math.sin(t * Math.PI * 1.1) > 0 ? 1 : -1;
          if (s !== last) { last = s; if (ctx.sound && viewerNear(ctx, spec.p, 34)) ctx.sound('ll_bigthings_tick', spec.p, 0.5); }
        },
        draw: function (pen, t) {
          var g = child(f, [0, 0, 0.9], 0, 0, Math.sin(t * Math.PI * 1.1) * 0.52);
          pen.part(g, 'box', [0, 9, 0], [0.6, 18, 0.4], '#e8eef2', { m: 'metal' });
          pen.part(g, 'box', [0, 12.6, 0.2], [2.6, 2.4, 1.0], CHERRY);
        }
      };
    });

    /* Three daisies in a vase, heads together, looking down on everybody. */
    Rigs.register('bigthings_daisies', function (spec) {
      var p = spec.p;
      return {
        radius: 30,
        draw: function (pen, t) {
          for (var k = 0; k < 3; k++) {
            var a = k * 2.2 + 0.6, sway = Math.sin(t * 0.9 + k * 1.7) * 0.07;
            var f = child(frame(p, a), [0, 0, 0], 0.32 + 0.1 * k + sway, 0, 0), h = 13 - k * 2;
            pen.part(f, 'box', [0, h / 2, 0], [0.8, h, 0.8], '#4e9a4a');
            pen.part(f, 'box', [1.4, h * 0.45, 0], [2.6, 0.4, 1.3], '#5fb84e', { rz: 0.5 });
            var g = child(f, [0, h, 0], 0.75 + sway * 2, 0, 0);
            for (var i = 0; i < 4; i++) pen.part(g, 'box', [0, 0.1 * (i % 2), 0], [9.4, 0.5, 2.3], WHITE, { ry: i * Math.PI / 4 });
            pen.part(g, 'box', [0, 0.5, 0], [3.2, 1.3, 3.2], GOLD);
          }
        }
      };
    });

    // -------------------------------------------------------- the menagerie
    /* The dinosaur: eyes that come up in the dusk and wink, breath out of
       its nose, and a bellow of steam whenever a wave starts. */
    Rigs.register('bigthings_dino', function (spec) {
      var f = frame(spec.p, spec.yaw), eyes = spec.eyes_path || [], st = { roar: -100 };
      return {
        radius: 60,
        event: function (kind, msg, ctx) {
          if (kind !== 'wave' && kind !== 'roar') return;
          st.roar = Rigs.clock();
          if (ctx && ctx.sound) ctx.sound('ll_bigthings_dino', spec.p, 1);
        },
        draw: function (pen, t, ctx) {
          var glow = Math.max(dusk(ctx), t - st.roar < 5 ? 1 : 0);
          for (var e = 0; e < eyes.length; e++) {
            var shut = (t + e * 0.3) % 6.3 < 0.18 || (e === 1 && (t + 2) % 23 < 0.5);
            var side = e ? 1 : -1;
            if (shut) pen.part(frame([eyes[e][0] + 0.8, eyes[e][1], eyes[e][2] + side * 0.15], 0), 'box', [0, 0, 0], [5.4, 4.4, 0.5], '#5fbf4a');
            else if (glow > 0.1) {
              pen.part(frame([eyes[e][0], eyes[e][1], eyes[e][2] + side * 0.3], 0), 'box', [0, 0, 0], [2.1, 3.1, 0.3], '#ffb02a', { m: 'neon' });
              pen.part(frame([eyes[e][0], eyes[e][1], eyes[e][2] + side * 0.6], 0), 'box', [0, 0, 0], [6.4, 5.4, 0.2], '#ffb02a', { m: 'neon', a: 0.22 * glow });
            }
          }
          var hot = t - st.roar < 3.4, n = hot ? 14 : 5;
          for (var k = 0; k < n; k++) {
            var u = (t * (hot ? 1.1 : 0.4) + k / n) % 1, s = (hot ? 2.4 : 1) + u * (hot ? 7 : 2.4);
            pen.part(f, 'box', [(k % 2 ? 5 : -5) + wander(t, k) * 2 * u, 0.6 + u * (hot ? 6 : 2.4), 1.5 + u * (hot ? 26 : 7)], [s, s, s], '#fff4ea',
                     { a: (hot ? 0.5 : 0.35) * (1 - u) });
          }
        }
      };
    });

    /* The elephant's ears: barn doors, fanning. */
    Rigs.register('bigthings_ears', function (spec) {
      var p = spec.p, r = spec.reach;
      return {
        radius: 50,
        event: function (kind) { if (kind === 'roar' || kind === 'wave') this.flap = Rigs.clock(); },
        draw: function (pen, t) {
          var fast = t - (this.flap || -99) < 4;
          for (var s = -1; s <= 1; s += 2) {
            var a = 0.5 + Math.sin(t * (fast ? 7 : 1.1) + s * 0.3) * (fast ? 0.34 : 0.16);
            // (hinged at the head: out along the frame's own x, away from it)
            var f = child(frame([p[0], p[1], p[2] + s * r], s > 0 ? -Math.PI / 2 : Math.PI / 2), [0, 0, 0], 0, s > 0 ? a : -a, 0);
            pen.part(f, 'box', [9, -7, 0], [18, 19, 1.6], '#f58ab6');
            pen.part(f, 'box', [10, -18, 0], [12, 5, 1.6], '#f58ab6');
            pen.part(f, 'box', [19, -6, 0], [3, 13, 1.6], '#f58ab6');
            pen.part(f, 'box', [9.4, -7, s > 0 ? 0.9 : -0.9], [13, 14, 0.4], '#d9659a');
          }
        }
      };
    });

    Rigs.register('bigthings_tail', function (spec) {
      var p = spec.p;
      return {
        radius: 24,
        draw: function (pen, t) {
          var f = child(frame(p, Math.PI / 2), [0, 0, 0], -0.25, 0, Math.sin(t * 1.6) * 0.35);
          pen.part(f, 'box', [0, -2.6, 0], [1.5, 5.2, 1.5], '#f58ab6');
          var g = child(f, [0, -5.2, 0], 0, 0, Math.sin(t * 1.6 - 0.7) * 0.4);
          pen.part(g, 'box', [0, -2.2, 0], [1.2, 4.4, 1.2], '#f58ab6');
          pen.part(g, 'box', [0, -5.2, 0], [2.4, 2.6, 2.4], '#8c3a68');
        }
      };
    });

    /* Four cabinets nobody has beaten: attract mode, for ever. */
    Rigs.register('bigthings_arcade', function (spec) {
      var f = frame(spec.p, spec.yaw), n = spec.n, gap = spec.gap;
      return {
        radius: 24,
        draw: function (pen, t) {
          for (var k = 0; k < n; k++) {
            var x = (k - (n - 1) / 2) * gap, c = NOTES[k];
            pen.part(f, 'box', [x, 0, 0], [2.8, 2.4, 0.16], '#141026');
            for (var i = 0; i < 6; i++) {
              var u = (t * (0.4 + 0.1 * k) + i / 6) % 1;
              pen.part(f, 'box', [x - 1.1 + 2.2 * hash(i + k * 9 + Math.floor(t * 0.4 + i / 6)), 1.0 - u * 2.0, 0.12], [0.26, 0.26, 0.06], i % 2 ? c : '#ffffff', { m: 'neon' });
            }
            pen.part(f, 'box', [x + Math.sin(t * 1.7 + k) * 0.9, -0.95, 0.12], [0.6, 0.24, 0.06], '#5affea', { m: 'neon' });
            pen.part(f, 'box', [x, 1.65, 0.1], [3.0, 0.7, 0.3], (Math.floor(t * 3) + k) % 4 ? c : '#5a4a56', { m: 'neon' });
          }
        }
      };
    });

    /* The World's Largest Ball of Twine, coming round once in five minutes:
       a ball, and forty turns of string round it every way there is. */
    Rigs.register('bigthings_twine', function (spec) {
      var p = spec.p, r = spec.r, bands = [];
      for (var k = 0; k < 26; k++) bands.push([hash(k) * Math.PI, hash(k + 40) * Math.PI, 0.9 + 0.1 * hash(k + 80), ['#e2bd7a', '#c39a55', '#d6ad66', '#efd09a'][k % 4]]);
      return {
        radius: r + 6,
        draw: function (pen, t) {
          var f = child(frame(p, t * 0.021), [0, 0, 0], t * 0.013, 0, 0);
          pen.part(f, 'sph', [0, 0, 0], [2 * r, 2 * r, 2 * r], '#cfa560');
          for (var i = 0; i < bands.length; i++) {
            var b = bands[i], d = 2 * r * 1.012;
            pen.part(f, 'torus', [0, 0, 0], [d, r * 0.26, d], b[3], { rx: b[0], rz: b[1] });
          }
          // the loose end
          pen.part(f, 'box', [r * 0.72, r * 0.72, 0], [0.7, 5.6, 0.7], '#efd09a', { rz: -0.5 });
        }
      };
    });

    /* The duck: as big as a van, unsinkable, and slowly turning. */
    Rigs.register('bigthings_duck', function (spec) {
      var p = spec.p, st = { heard: 0 };
      return {
        radius: 20, blocks: true,
        update: function (dt, t, ctx) {
          if (t - st.heard > 17 && ctx.sound && viewerNear(ctx, p, 40)) { st.heard = t; ctx.sound('ll_bigthings_squeak', p, 0.6); }
        },
        draw: function (pen, t) {
          var f = child(frame([p[0], p[1] + Math.sin(t * 1.4) * 0.35, p[2]], Math.sin(t * 0.13) * 0.7 + 0.6), [0, 0, 0], Math.sin(t * 1.1) * 0.05, 0, Math.sin(t * 1.4 + 1) * 0.06);
          pen.part(f, 'box', [0, 2.4, -0.6], [9, 6, 11], '#ffd23a');
          pen.part(f, 'box', [0, 3.6, -6.8], [5, 3.4, 3], '#ffd23a');
          pen.part(f, 'box', [0, 5.4, -8.2], [3.6, 2, 2.4], '#ffc01e');
          pen.part(f, 'box', [4.9, 3.4, -1], [1.2, 3.6, 6.4], '#ffc01e');
          pen.part(f, 'box', [-4.9, 3.4, -1], [1.2, 3.6, 6.4], '#ffc01e');
          var h = child(f, [0, 6, 3.2], 0, Math.sin(t * 0.5) * 0.35, 0);
          pen.part(h, 'box', [0, 2.6, 0], [6.4, 6, 6.2], '#ffd23a');
          pen.part(h, 'box', [0, 2.0, 4.2], [4.4, 1.3, 3], '#ff7a2a');
          pen.part(h, 'box', [0, 0.9, 3.8], [3.6, 0.8, 2.2], '#e8641a');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(h, 'box', [s * 3.25, 3.8, 1.2], [0.3, 1.8, 1.6], INK);
            pen.part(h, 'box', [s * 3.35, 4.3, 1.6], [0.3, 0.6, 0.6], WHITE);
          }
          for (var r = 0; r < 2; r++) {
            var v = (t * 0.3 + r / 2) % 1;
            pen.part(frame([p[0], p[1] + 0.06, p[2]], 0), 'cyl', [0, 0, 0], [13 + v * 9, 0.05, 13 + v * 9], '#d8fbff', { a: 0.35 * (1 - v) });
          }
        }
      };
    });

    /* Gerald.  He runs the whole park, and he runs faster when it matters. */
    Rigs.register('bigthings_hamster', function (spec) {
      var p = spec.p, r = spec.r, w = spec.wide, st = { a: 0, v: 1, step: 0 };
      return {
        radius: r + 16, blocks: false,
        update: function (dt, t, ctx) {
          var wv = waveOf(ctx), want = lureOn(ctx) ? 2.3 : (wv && wv.phase === 'active' ? 1.25 : 0.55);
          st.v = approach(st.v, want, 0.7, dt);
          st.a += st.v * dt * 0.62;
          st.step += st.v * dt * 7.4;
          if (Math.floor(st.a * 10 / TAU * 2) !== st.k) {
            st.k = Math.floor(st.a * 10 / TAU * 2);
            if (ctx.sound && viewerNear(ctx, p, 60)) ctx.sound('ll_bigthings_wheel', p, 0.35);
          }
        },
        draw: function (pen, t) {
          var n = 20, wheel = child(frame(p, 0), [0, 0, 0], st.a, 0, 0);
          for (var k = 0; k < n; k++) {
            var arm = child(wheel, [0, 0, 0], k / n * TAU, 0, 0);
            pen.part(arm, 'box', [0, r, 0], [w + 1.2, 0.8, 1.6], k % 2 ? '#c98f55' : '#e2b06a');
            for (var s = -1; s <= 1; s += 2) pen.part(arm, 'box', [s * w / 2, r, 0], [1.0, 1.3, TAU * r / n + 0.5], k % 2 ? CHERRY : CREAM);
            if (k % 4 === 0) pen.part(arm, 'box', [w / 2, r / 2, 0], [0.7, r, 1.0], CHERRY);
            if (k % 4 === 0) pen.part(arm, 'box', [-w / 2, r / 2, 0], [0.7, r, 1.0], CHERRY);
            var lit = (k + Math.floor(t * 4)) % 4 === 0;
            pen.part(arm, 'box', [w / 2 + 0.7, r + 0.1, 0], [0.5, 1.2, 1.2], lit ? '#fff2b0' : '#c9a04a', lit ? { m: 'neon' } : null);
          }
          pen.part(wheel, 'cyl', [0, 0, 0], [3.4, w + 8, 3.4], '#8d8a96', { rz: Math.PI / 2, m: 'metal' });
          // him
          var bob = Math.abs(Math.sin(st.step)) * 0.8;
          var f = child(frame([p[0], p[1] - r + 0.8, p[2] - 1.5], Math.PI), [0, 0, 0], -0.12, 0, 0);
          pen.part(f, 'box', [0, 5.4 + bob, -1], [8.4, 7.4, 12], '#e8a24a');
          pen.part(f, 'box', [0, 3.0 + bob, -1], [7.2, 3.4, 10.6], '#fff0d8');
          pen.part(f, 'box', [0, 7.0 + bob, -6.6], [6.8, 5.6, 3], '#d98f38');
          var h = child(f, [0, 7.0 + bob, 6], Math.sin(st.step * 2) * 0.06, Math.sin(t * 0.8) * 0.14, 0);
          pen.part(h, 'box', [0, 0.6, 2], [7.4, 6.4, 6.4], '#e8a24a');
          pen.part(h, 'box', [0, -0.9, 5.4], [5.4, 3, 1.6], '#fff0d8');
          pen.part(h, 'box', [0, 0.2, 6.3], [1.2, 0.9, 0.6], '#ff7a9a');
          pen.part(h, 'box', [0, -2.2, 5.6], [1.5, 1.4, 0.5], WHITE);
          for (var e = -1; e <= 1; e += 2) {
            pen.part(h, 'box', [e * 3.4, -0.8, 3.4], [1.6, 3.2, 3.4], '#fff0d8');
            pen.part(h, 'box', [e * 2.5, 1.9, 5.0], [1.3, 1.5, 0.6], INK);
            pen.part(h, 'box', [e * 2.2, 2.3, 5.2], [0.5, 0.5, 0.5], WHITE);
            pen.part(h, 'box', [e * 2.9, 4.6, 0.4], [2.2, 2.4, 1.0], '#d98f38');
            for (var q = 0; q < 2; q++) {
              var a = Math.sin(st.step + (e > 0 ? 0 : Math.PI) + q * 2.2) * 0.8;
              pen.part(child(f, [e * 3.0, 3.0 + bob * 0.5, q ? 3.4 : -4.6], a, 0, 0), 'box', [0, -1.6, 0], [1.7, 3.4, 2.1], '#ff9aa8');
            }
          }
          pen.part(f, 'box', [0, 6.2 + bob, -8.4], [1.4, 1.4, 1.4], '#ff9aa8');
        }
      };
    });

    Rigs.register('bigthings_dynamo', function (spec) {
      var f = frame(spec.p, 0), st = { a: 0 };
      return {
        radius: 14,
        update: function (dt, t, ctx) { st.a += dt * (lureOn(ctx) ? 9 : 3); },
        draw: function (pen, t) {
          var g = child(f, [0, 0, 0], 0, 0, st.a);
          for (var k = 0; k < 3; k++) pen.part(g, 'box', [0, 0, 0.6], [8.6, 1.2, 0.5], CHERRY, { rz: k * Math.PI / 3 });
          pen.part(g, 'cyl', [0, 0, 0.9], [2.4, 0.8, 2.4], GOLD, { rx: Math.PI / 2, m: 'metal' });
          if (pen.near && hash(Math.floor(t * 6)) > 0.7) {
            var a = hash(Math.floor(t * 6) + 3) * TAU;
            pen.part(f, 'box', [Math.cos(a) * 5, Math.sin(a) * 5, 0.8], [1.8, 0.2, 0.2], '#c8f4ff', { m: 'neon', rz: a * 3 });
          }
        }
      };
    });

    /* The board: needles, lamps, and one light that says SNACK. */
    Rigs.register('bigthings_gauges', function (spec) {
      var f = frame(spec.p, 0);
      return {
        radius: 12,
        draw: function (pen, t, ctx) {
          var load = lureOn(ctx) ? 0.9 : 0.4;
          for (var k = 0; k < 4; k++) {
            var x = -4.2 + 2.8 * k;
            pen.part(f, 'cyl', [x, 2.4, 0], [2.3, 0.2, 2.3], '#fff6e0', { rx: Math.PI / 2 });
            pen.part(child(f, [x, 2.0, 0.16], 0, 0, 0.9 - 1.8 * clamp(load + 0.1 * Math.sin(t * 7 + k * 2), 0, 1)), 'box', [0, 0.5, 0], [0.14, 1.1, 0.08], CHERRY);
          }
          for (var i = 0; i < 14; i++) {
            var on = hash(i * 5 + Math.floor(t * 1.7 + i * 0.3)) > 0.4;
            pen.part(f, 'box', [-4.8 + 1.6 * (i % 7), -0.4 - 1.3 * Math.floor(i / 7), 0.05], [0.8, 0.6, 0.2], on ? NOTES[i % 5] : '#4a5a62', on ? { m: 'neon' } : null);
          }
          lettering(pen, child(f, [0, -3.6, 0.1], 0, 0, 0), 'SNACK', 1.1, '#ff5a5a', function () { return t % 3 < 1.5 ? 1 : 0.1; });
        }
      };
    });

    /* The Giant Chicken's head, which sees you, and her wings.  At the start
       of a wave she has something to say about it. */
    Rigs.register('bigthings_hen', function (spec) {
      var p = spec.p, wings = spec.wing_path, st = { yaw: 0, want: 0, look: 0, cluck: -100, peck: -100 };
      return {
        radius: 60, blocks: true,
        event: function (kind, msg, ctx) {
          if (kind !== 'wave' && kind !== 'cleared' && kind !== 'roar') return;
          st.cluck = Rigs.clock();
          if (ctx && ctx.sound) ctx.sound('ll_bigthings_cluck', p, 0.9);
        },
        update: function (dt, t, ctx) {
          st.look -= dt;
          if (st.look <= 0) {
            // a hen does not turn her head: it is somewhere else, and then it is there
            st.look = 0.7 + hash(Math.floor(t * 3)) * 2.2;
            var v = viewer(ctx);
            st.want = v && Math.hypot(v[0] - p[0], v[2] - p[2]) < 90 && hash(Math.floor(t)) > 0.35 ?
              clamp(Math.PI + Math.atan2(v[0] - p[0], v[2] - p[2]) - TAU * Math.round((Math.PI + Math.atan2(v[0] - p[0], v[2] - p[2])) / TAU), -1.3, 1.3)
              : (hash(Math.floor(t * 0.9) + 7) - 0.5) * 2;
          }
          st.yaw = approach(st.yaw, st.want, 14, dt);
        },
        draw: function (pen, t) {
          var c = t - st.cluck, loud = c < 3.2, open = loud ? Math.abs(Math.sin(c * 13)) : 0;
          var f = child(frame([p[0], p[1], p[2]], Math.PI), [0, 0, loud ? Math.sin(c * 13) * 1.2 : 0], loud ? -0.12 : 0.04 * Math.sin(t * 0.7), st.yaw, 0);
          pen.part(f, 'box', [0, 4.2, 0], [10.4, 9, 9.6], '#fbf3e4');
          pen.part(f, 'box', [0, 9.8, -0.8], [2.4, 3.4, 7.2], CHERRY);
          pen.part(f, 'box', [0, 12.0, 0.8], [2.2, 2.4, 2.0], CHERRY); pen.part(f, 'box', [0, 11.8, -2.6], [2.2, 2.2, 2.0], CHERRY);
          pen.part(child(f, [0, 4.4, 4.6], -open * 0.25, 0, 0), 'box', [0, 0.6, 2.4], [4.2, 1.8, 5], '#ff9a2a');
          pen.part(child(f, [0, 3.6, 4.6], open * 0.4, 0, 0), 'box', [0, -0.6, 1.9], [3.6, 1.2, 3.8], '#e8801a');
          pen.part(f, 'box', [0, 0.4 - open, 5.4], [2.6, 3.6, 1.6], CHERRY);
          for (var s = -1; s <= 1; s += 2) {
            var blink = (t + s) % 5.1 < 0.14;
            pen.part(f, 'box', [s * 5.25, 5.6, 1.4], [0.4, 2.8, 2.8], blink ? '#e6d6c0' : '#ffb02a');
            if (!blink) pen.part(f, 'box', [s * 5.5, 5.6, 1.6], [0.3, 1.5, 1.5], INK);
          }
          for (var w = 0; w < wings.length; w++) {
            var side = w ? 1 : -1, flap = loud ? 0.5 + Math.sin(c * 22) * 0.5 : 0.05 + 0.04 * Math.sin(t * 0.9);
            var g = child(frame(wings[w], 0), [0, 0, 0], 0, 0, side * flap);
            pen.part(g, 'box', [side * 0.8, -4.6, 0], [2.0, 10, 20], '#f2e6d2');
            pen.part(g, 'box', [side * 1.2, -6.6, 4], [1.8, 9, 16], '#e6d6c0');
            pen.part(g, 'box', [side * 1.0, -5.6, 13], [1.8, 6, 6], '#fbf3e4');
          }
        }
      };
    });

    /* The jackalope's ears: one of them is always listening. */
    Rigs.register('bigthings_hareears', function (spec) {
      var f = frame(spec.p, spec.yaw);
      return {
        radius: 40, blocks: true,
        draw: function (pen, t) {
          for (var s = -1; s <= 1; s += 2) {
            var tw = Math.pow(Math.max(0, Math.sin(t * 0.7 + s * 2)), 12) * Math.sin(t * 22) * 0.12;
            var g = child(f, [s * 5.2, 0, 0], -0.22, s * (0.3 + 0.35 * Math.sin(t * 0.33 + s)), -s * 0.3 + tw);
            pen.part(g, 'box', [0, 9, 0], [4.6, 18, 2.4], '#d9a566');
            pen.part(g, 'box', [0, 19, 0], [3.2, 4, 2.2], '#b47d42');
            pen.part(g, 'box', [0, 9, 1.3], [2.6, 15, 0.4], '#f2a8a0');
          }
        }
      };
    });

    // ------------------------------------------------------ roadside giants
    /* The giants on the plinth: mannequins twenty-two feet high, in the hats
       they were cast in, each with what he was selling. */
    Rigs.register('bigthings_giant', function (spec) {
      var f = frame(spec.p, spec.yaw, 4.1), k = spec.k || 0, who = spec.who;
      var hatc = { cowboy: '#c98f55', chef: '#fbf6ea', hardhat: GOLD, tophat: '#3a2a5a' }[who];
      return {
        radius: 40,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M) return;
          var o = M.merge ? M.merge(M.idle(t * 0.4, k * 7)) : {};
          o.t = t; o.hat = who; o.hatColour = hatc; o.spread = 0.12;
          if (who === 'cowboy') { o.kit = [{ k: 'neckerchief', c: CHERRY }]; o.ra = -1.35 + 0.05 * Math.sin(t); o.la = -1.35 - 0.05 * Math.sin(t); }
          if (who === 'chef') { o.kit = [{ k: 'apron', c: WHITE }]; o.ra = -1.9 + 0.1 * Math.sin(t * 0.9); o.la = -0.5; }
          if (who === 'hardhat') { o.kit = [{ k: 'neckerchief', c: '#3568b8' }]; o.ra = -1.5; o.la = -1.5; }
          if (who === 'tophat') { o.kit = [{ k: 'tie', c: CHERRY }]; o.ra = -2.4 + 0.3 * Math.sin(t * 1.3); o.la = -1.2; }
          var fr = M.draw(pen, f, o);
          // what each is holding, and has been since the sixties
          var h = fr && fr.hand ? fr.hand : null;
          if (!h) return;
          var a = h.r.p, b = h.l.p, mid = { p: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], r: f.r, s: 4.1 };
          if (who === 'cowboy') {
            pen.part(mid, 'box', [0, 0.2, 0.3], [4.6, 0.8, 1.1], '#e8b066'); pen.part(mid, 'box', [0, 0.55, 0.3], [5.2, 0.6, 0.6], '#c2452a');
            pen.part(mid, 'box', [0, 0.9, 0.3], [4.2, 0.12, 0.2], '#ffd23a');
          } else if (who === 'chef') {
            var g = { p: a, r: f.r, s: 4.1 };
            pen.part(g, 'cyl', [0, 0.3, 0.4], [2.6, 0.2, 2.6], '#d8dde2', { m: 'metal' });
            pen.part(g, 'cyl', [0, 0.7, 0.4], [2.0, 0.5, 2.0], '#e8b066'); pen.part(g, 'cyl', [0, 1.0, 0.4], [2.2, 0.24, 2.2], '#5fb84e');
            pen.part(g, 'cyl', [0, 1.25, 0.4], [2.0, 0.3, 2.0], '#7a4428'); pen.part(g, 'cyl', [0, 1.65, 0.4], [2.0, 0.6, 2.0], '#d99a4a');
          } else if (who === 'hardhat') {
            pen.part(mid, 'cyl', [0, 0.3, 0.3], [1.3, 3.2, 1.3], '#8d8a96', { rz: Math.PI / 2, m: 'metal' });
            pen.part(mid, 'cyl', [0, 0.3, 0.3], [0.6, 5.4, 0.6], '#5a5660', { rz: Math.PI / 2, m: 'metal' });
          } else {
            var w = { p: a, r: f.r, s: 4.1 };
            pen.part(w, 'box', [0, 0.9, 0.3], [0.16, 2.2, 0.16], INK); pen.part(w, 'box', [0, 2.0, 0.3], [0.2, 0.4, 0.2], WHITE);
            for (var i = 0; i < 6; i++) {
              var u = (t * 0.7 + i / 6) % 1, q = i * 1.05 + t;
              pen.part(w, 'box', [Math.cos(q) * u * 1.6, 2.2 + u * 1.4, 0.3 + Math.sin(q) * u], [0.2, 0.2, 0.2], NOTES[i % 5], { m: 'neon', a: 1 - u, rz: t * 3 });
            }
          }
        }
      };
    });

    /* An arrow the length of a bus, bulbs running down it to the way in. */
    Rigs.register('bigthings_arrow', function (spec) {
      var f = frame(spec.p, spec.yaw), way = [[0, 0], [8, 5], [16, 3.4], [21, -4], [21.6, -14], [18, -25], [10, -32]];
      return {
        radius: 60,
        draw: function (pen, t) {
          var run = Math.floor(t * 9), n = 0;
          for (var i = 0; i + 1 < way.length; i++) {
            var a = way[i], b = way[i + 1], len = Math.hypot(b[0] - a[0], b[1] - a[1]), ang = Math.atan2(b[1] - a[1], b[0] - a[0]);
            pen.part(f, 'box', [-(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0], [len + 2.4, 4.4, 1.0], CHERRY, { rz: -ang });
            for (var k = 0; k < 4; k++, n++) {
              var u = (k + 0.5) / 4, on = (n - run + 6000) % 4 === 0;
              pen.part(f, 'sph', [-(a[0] + (b[0] - a[0]) * u), a[1] + (b[1] - a[1]) * u, 0.8], [1.5, 1.5, 1.5], on ? '#fff2b0' : '#a8843a', on ? { m: 'neon' } : null);
            }
          }
          pen.part(f, 'box', [-5.6, -31.4, 0], [10, 3.6, 1.2], CHERRY, { rz: 1.15 });
          pen.part(f, 'box', [-7.8, -36.8, 0], [10, 3.6, 1.2], CHERRY, { rz: -0.35 });
          pen.part(f, 'box', [-3.4, -34.8, 0.7], [2.2, 2.2, 0.4], t % 1 < 0.5 ? '#fff2b0' : '#a8843a', { m: 'neon', rz: Math.PI / 4 });
        }
      };
    });

    /* The thermometer: a mark a wave, and what wave it is in lights. */
    Rigs.register('bigthings_thermometer', function (spec) {
      var p = spec.p, high = spec.high, st = { h: 0 };
      return {
        radius: 40,
        update: function (dt, t, ctx) { var w = waveOf(ctx); st.h = approach(st.h, clamp(((w && w.wave) || 1) / 20, 0.03, 1), 0.8, dt); },
        draw: function (pen, t, ctx) {
          var w = waveOf(ctx), n = (w && w.wave) || 1;
          for (var s = -1; s <= 1; s += 2) {
            var f = frame([p[0], p[1], p[2] + s * 0.84], s > 0 ? 0 : Math.PI);
            pen.part(f, 'box', [-1.6, high * 0.42, 0.06], [2.0, high * 0.8, 0.12], '#e6dccb');
            pen.part(f, 'box', [-1.6, st.h * high * 0.4 + 0.4, 0.14], [1.3, st.h * high * 0.8 + 0.8, 0.16], '#ff2f45', { m: 'neon' });
            pen.part(f, 'sph', [-1.6, 0.4, 0.1], [3.4, 3.4, 0.9], '#ff2f45', { m: 'neon' });
            for (var k = 1; k <= 20; k++) pen.part(f, 'box', [0.4 + (k % 5 ? 0 : 0.5), k / 20 * high * 0.8, 0.08], [k % 5 ? 1.0 : 2.0, 0.2, 0.1], INK);
            lettering(pen, child(f, [0.4, high * 0.93, 0.3], 0, 0, 0), String(n), 3.0, '#ff2f45');
          }
        }
      };
    });

    /* A hoarding of three slats that turn over together, a line of the joke
       to a slat: three jokes to a board. */
    var BOARDS = [
      [['THE THING?', '200 MILES', 'BACK'], ['WHAT IS IT?', 'WHERE IS IT?', 'BEHIND YOU'], ['TURN ROUND', 'YOU MISSED', 'EVERYTHING']],
      [['SOMEBODY ATE', 'HERE. SO DID', 'SOMETHING'], ['IF YOU LIVED', 'HERE YOU WOULD', 'BE LUNCH'], ['EAT BIGGER', 'SHOUT LOUDER', 'RUN FASTER']],
      [['LAST GAS', 'FOR A VERY', 'LONG TIME'], ['BIG THINGS', 'ARE COMING', 'RUN'], ['THIS SPACE', 'TO LET', '(IT IS HUGE)']]
    ];
    var BACKS = [[GOLD, '#231c28'], [TURQ, '#fff6e0'], ['#fff0d8', '#c21e34']];
    Rigs.register('bigthings_billboard', function (spec) {
      var f = frame(spec.p, spec.yaw), set = BOARDS[(spec.seed || 0) % 3], st = { heard: 0 };
      set = set.map(function (row) { return row.map(function (l) { return l.replace(/[()]/g, ''); }); });
      return {
        radius: 60,
        draw: function (pen, t) {
          var u = (t + (spec.seed || 0) * 2.3) / 7, turn = Math.floor(u), v = u - turn;
          for (var row = 0; row < 3; row++) {
            var k = turn + ease((v - 0.8 - row * 0.03) / 0.14);
            var g = child(f, [0, 5.6 - 5.6 * row, 1.3], -k * TAU / 3, 0, 0);
            for (var face = 0; face < 3; face++) {
              var h = child(g, [0, 0, 0], face * TAU / 3, 0, 0);
              if (h.r[8] * f.r[8] + h.r[2] * f.r[2] < 0.05) continue;                 // (turned away)
              pen.part(h, 'box', [0, 0, 1.55], [37, 5.5, 0.14], BACKS[face][0]);
              if (pen.near !== false || pen.away(spec.p) < 420) {
                var text = set[face][row], size = Math.min(3.6, 33 / Math.max(1, strokes(text).w) * 6);
                var s = strokes(text), q = size / 6, w = size * 0.17;
                for (var i = 0; i < s.bars.length; i++) {
                  var b = s.bars[i];
                  pen.part(h, 'box', [(b[1] - s.w / 2) * q, b[2] * q, 1.68], [b[3] * q + w, w, 0.14], BACKS[face][1], { rz: b[4] });
                }
              }
            }
          }
        }
      };
    });

    /* The World's Largest Doughnut, turning, with a bite out of it. */
    Rigs.register('bigthings_doughnut', function (spec) {
      var p = spec.p, hues = ['#ffffff', '#5affea', '#ffd23a', '#8a4fd0', '#7dff6a', '#ff5a5a'];
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = child(frame(p, t * 0.32), [0, 0, 0], 0, 0, 0), n = 18, R0 = 10;
          for (var k = 0; k < n; k++) {
            if (k === 3 || k === 4) continue;                                       // (somebody has started)
            var a = k / n * TAU, g = child(f, [0, 0, 0], 0, 0, a), l = TAU * R0 / n;
            pen.part(g, 'box', [R0, 0, 0], [7.4, l + 1.5, 7.0], '#d99a4a');
            pen.part(g, 'box', [R0, 0, 0], [5.4, l + 1.3, 8.4], '#e8b066');
            pen.part(g, 'box', [R0, 0, 3.4], [6.6, l + 1.6, 2.4], '#ff7fae');
            pen.part(g, 'box', [R0 + 3.2, 0, 2.4], [1.8, l + 1.4, 2.6], '#ff7fae');
            pen.part(g, 'box', [R0 - 3.2, 0, 2.4], [1.8, l * 0.72, 2.6], '#ff7fae');
            for (var s = 0; s < 3; s++) {
              pen.part(g, 'box', [R0 - 2.4 + 2.2 * s + hash(k + s) * 0.8, (hash(k * 3 + s) - 0.5) * l, 4.7], [0.5, 1.6, 0.4], hues[(k + s * 2) % 6], { rz: hash(k * 7 + s) * 3 });
            }
          }
          for (var c = 0; c < 2; c++) pen.part(child(f, [0, 0, 0], 0, 0, (c ? 5 : 3) / n * TAU - TAU / n / 2 * (c ? 1 : 1)), 'box', [R0, 0, 0], [6.4, 0.6, 6.4], '#f6d8a8');
        }
      };
    });

    /* The question mark on the kiosk: everybody's favourite exhibit. */
    Rigs.register('bigthings_question', function (spec) {
      var p = spec.p;
      return {
        radius: 24,
        draw: function (pen, t) {
          var f = frame([p[0], p[1] + Math.sin(t * 1.4) * 0.8, p[2]], t * 0.7);
          var cells = [[-1, 3], [0, 3.8], [1, 3], [1, 2], [0, 1.1], [0, 0], [0, -1.7]];
          for (var i = 0; i < cells.length; i++) {
            var on = (Math.floor(t * 5) + i) % 7 !== 0;
            pen.part(f, 'box', [cells[i][0] * 3, cells[i][1] * 3 - 3, 0], [3, 3, 3], on ? '#ffd23a' : '#c9851a', on ? { m: 'neon' } : null);
          }
          pen.rod([p[0], p[1] - 13, p[2]], [p[0], p[1] - 8, p[2]], 0.9, '#8d8a96', { m: 'metal' });
        }
      };
    });

    // ------------------------------------------------- the crooked hillside
    /* Water, running up. */
    Rigs.register('bigthings_uphill', function (spec) {
      var a = spec.low_p, b = spec.high_p, st = { heard: 0 };
      var len = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), pitch = -Math.asin((b[1] - a[1]) / len);
      var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
      return {
        at: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], radius: 40,
        update: function (dt, t, ctx) { if (t - st.heard > 2.3 && ctx.sound && viewerNear(ctx, a, 34)) { st.heard = t; ctx.sound('ll_bigthings_tea', a, 0.4); } },
        draw: function (pen, t) {
          var f = child(frame(a, yaw), [0, 0, 0], pitch, 0, 0);
          pen.part(f, 'box', [0, -0.5, len / 2], [5.0, 0.6, len], '#8f6a4e');
          for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 2.3, 0.4, len / 2], [0.5, 1.6, len], '#a57b58');
          pen.part(f, 'box', [0, 0.1, len / 2], [4.2, 0.6, len], '#4fc6e0', { m: 'glass', a: 0.85 });
          for (var k = 0; k < 14; k++) {
            var u = (t * 0.22 + k / 14) % 1;
            pen.part(f, 'box', [-1.2 + 2.4 * hash(k), 0.46, u * len], [0.7 + hash(k + 5), 0.08, 2.6], '#e8fbff', { a: 0.7 });
          }
          // at the top it falls up
          for (var d = 0; d < 9; d++) {
            var v = (t * 0.7 + d / 9) % 1;
            pen.part(frame([b[0] + (hash(d) - 0.5) * 3, b[1] + 0.4 + v * 8, b[2] + 0.6 + v], 0), 'box', [0, 0, 0], [0.5, 0.9, 0.5], '#8fe4f4', { a: 0.9 * (1 - v) });
          }
          // a duck, a small one, going with it
          var q = (t * 0.045) % 1, g = child(f, [0, 0.5, q * len], 0, 0, Math.sin(t * 3) * 0.12);
          pen.part(g, 'box', [0, 0.5, 0], [1.1, 0.9, 1.5], '#ffd23a'); pen.part(g, 'box', [0, 1.3, 0.5], [0.8, 0.8, 0.8], '#ffd23a');
          pen.part(g, 'box', [0, 1.2, 1.1], [0.5, 0.25, 0.5], '#ff7a2a');
        }
      };
    });

    /* A plumb line, which hangs at the angle the house does. */
    Rigs.register('bigthings_plumb', function (spec) {
      var f = frame(spec.p, 0);
      return {
        radius: 12,
        draw: function (pen, t) {
          var g = child(f, [0, 0, 0], Math.sin(t * 1.1) * 0.05, 0, spec.lean + Math.sin(t * 1.4) * 0.05);
          pen.part(g, 'box', [0, -spec.drop / 2, 0], [0.12, spec.drop, 0.12], '#e2d2b8');
          pen.part(g, 'cone', [0, -spec.drop - 0.7, 0], [1.4, 1.8, 1.4], GOLD, { m: 'metal', rx: Math.PI });
        }
      };
    });

    /* A ball that rolls up its board, thinks about it, and rolls up again. */
    Rigs.register('bigthings_uproll', function (spec) {
      var f = frame(spec.p, 0);
      return {
        radius: 12,
        draw: function (pen, t) {
          var g = child(f, [0, 0.4, 0], 0, 0, 0.2);
          pen.part(g, 'box', [0, 0, 0], [8.4, 0.3, 2.2], '#c98f55');
          for (var s = -1; s <= 1; s += 2) pen.part(g, 'box', [0, 0.3, s * 1.0], [8.4, 0.5, 0.2], '#8f6a4e');
          var u = (t * 0.28) % 1.25, x = -3.6 + 7.2 * Math.min(1, u * u * 1.0 + u * 0.0);
          pen.part(g, 'sph', [x, 0.85, 0], [1.4, 1.4, 1.4], CHERRY); pen.part(child(g, [x, 0.85, 0], 0, 0, -x * 1.4), 'box', [0, 0, 0], [0.3, 1.46, 0.3], WHITE);
        }
      };
    });

    /* Somebody sits reading, straight out from the wall. */
    Rigs.register('bigthings_wallpeople', function (spec) {
      var base = frame(spec.p, spec.yaw);
      return {
        radius: 20,
        draw: function (pen, t) {
          var M = global.Mannequin;
          // the wall is their floor: up is out from it, and over by as much as the house is
          var f = child(base, [0, 6.4, 1.9 + 0.4], Math.PI / 2 - spec.lean, 0, 0);
          pen.part(f, 'box', [0, 1.0, 0], [2.2, 0.4, 2.2], CHERRY); pen.part(f, 'box', [0, 2.6, -1.0], [2.2, 3.0, 0.4], CHERRY);
          for (var a = -1; a <= 1; a += 2) for (var b = -1; b <= 1; b += 2) pen.part(f, 'box', [a * 0.9, 0.4, b * 0.9], [0.3, 0.8, 0.3], '#6d3f25');
          if (!M) return;
          var o = M.merge(M.idle(t, 4), { sit: 'chair', seat: 1.2, ra: -1.0, la: -1.0, nod: 0.3, hat: 'bowler' });
          M.draw(pen, f, o);
          pen.part(f, 'box', [0, 2.7, 1.5], [1.7, 1.2, 0.1], WHITE, { rx: -0.6 });
        }
      };
    });

    /* Dinner upstairs, on the ceiling: a table laid for three, and the three
       of them.  The soup stays in. */
    Rigs.register('bigthings_ceiling', function (spec) {
      var f = child(frame(spec.p, 0.4), [0, 0, 0], 0, 0, Math.PI);
      return {
        radius: 24,
        draw: function (pen, t) {
          var M = global.Mannequin;
          pen.part(f, 'box', [0, 0.05, 0], [11, 0.1, 8], '#8c1f33');
          pen.part(f, 'box', [0, 2.6, 0], [6, 0.4, 3.4], WHITE); pen.part(f, 'box', [0, 1.3, 0], [0.9, 2.4, 0.9], '#6d3f25');
          var seats = [[-4.0, 0, Math.PI / 2, 'tophat'], [4.0, 0, -Math.PI / 2, 'sunhat'], [0, -2.9, 0, 'cap']];
          for (var k = 0; k < 3; k++) {
            var s = seats[k], g = child(f, [s[0], 0, s[1]], 0, s[2], 0);
            pen.part(g, 'box', [0, 1.3, 0], [1.9, 0.3, 1.9], '#a57b58'); pen.part(g, 'box', [0, 2.7, -0.9], [1.9, 2.8, 0.3], '#a57b58');
            pen.part(g, 'cyl', [0, 2.9, 2.0], [1.1, 0.2, 1.1], CREAM); pen.part(g, 'cyl', [0, 3.0, 2.0], [0.8, 0.1, 0.8], '#ff9a3a');
            if (M) M.draw(pen, g, M.merge(M.idle(t, k * 5), k === 1 ? M.talk(t, 3, 1) : M.sip(t, k, 1), { sit: 'chair', seat: 1.45, hat: s[3], t: t }));
          }
          pen.part(f, 'box', [0, 3.2, 0], [0.3, 0.9, 0.3], WHITE);
          pen.part(f, 'box', [0, 3.9, 0], [0.24, 0.5 + 0.1 * Math.sin(t * 9), 0.24], '#ffb84a', { m: 'neon' });
        }
      };
    });

    // ----------------------------------------------------------- odds, ends
    Rigs.register('bigthings_flag', function (spec) {
      var p = spec.p;
      return {
        radius: 14,
        draw: function (pen, t) {
          pen.part(frame(p, 0), 'box', [0, 4.6, 0], [0.24, 9.2, 0.24], WHITE);
          for (var k = 0; k < 4; k++) {
            pen.part(frame([p[0], p[1] + 8.0, p[2]], 0.6 + Math.sin(t * 3 - k * 0.8) * 0.12), 'box', [0.5 + k * 0.72, Math.sin(t * 4 - k) * 0.1, 0],
                     [0.74, 1.9 - k * 0.34, 0.1], CHERRY);
          }
          lettering(pen, frame([p[0] + 0.9, p[1] + 8.0, p[2]], 0.6), String(spec.n), 1.0, WHITE);
        }
      };
    });

    Rigs.register('bigthings_sails', function (spec) {
      var f = frame(spec.p, spec.yaw), r = spec.r;
      return {
        radius: r + 6,
        draw: function (pen, t) {
          pen.part(f, 'cyl', [0, 0, 0.2], [2.6, 3, 2.6], GOLD, { rx: Math.PI / 2 });
          for (var k = 0; k < 4; k++) {
            var g = child(f, [0, 0, 1.6], 0, 0, t * 0.55 + k * Math.PI / 2);
            pen.part(g, 'box', [0, r / 2, 0], [0.7, r, 0.5], '#8a5a30');
            pen.part(g, 'box', [1.7, r * 0.58, 0], [3.2, r * 0.72, 0.24], k % 2 ? CHERRY : WHITE);
            for (var i = 0; i < 3; i++) pen.part(g, 'box', [1.7, r * (0.32 + 0.24 * i), 0.2], [3.3, 0.3, 0.2], '#8a5a30');
          }
        }
      };
    });

    Rigs.register('bigthings_chandelier', function (spec) {
      var p = spec.p;
      return {
        radius: 24,
        draw: function (pen, t) {
          var f = child(frame(p, 0), [0, 0, 0], Math.sin(t * 0.8) * 0.03, 0, Math.sin(t * 0.63) * 0.03), d = spec.drop;
          pen.part(f, 'box', [0, -d / 2, 0], [0.4, d, 0.4], GOLD, { m: 'metal' });
          pen.part(f, 'cyl', [0, -d, 0], [9, 0.7, 9], GOLD, { m: 'metal' });
          for (var k = 0; k < 8; k++) {
            var a = k / 8 * TAU;
            pen.part(f, 'box', [Math.cos(a) * 4.2, -d + 1.1, Math.sin(a) * 4.2], [0.9, 1.5, 0.9], (Math.floor(t * 2) + k) % 8 ? '#fff2b0' : '#ffb84a', { m: 'neon' });
            pen.part(f, 'box', [Math.cos(a) * 3.4, -d - 1.2, Math.sin(a) * 3.4], [0.5, 1.6, 0.5], '#ffe28a', { m: 'glass', a: 0.8 });
          }
        }
      };
    });

    /* The harmonica: wind through it, a chord at a time, lights in the reeds. */
    Rigs.register('bigthings_harmonica', function (spec) {
      var p = spec.p, st = { heard: 0 };
      return {
        radius: 40,
        update: function (dt, t, ctx) {
          if (t - st.heard > 6.5 && ctx.sound && viewerNear(ctx, p, 44)) { st.heard = t; ctx.sound('ll_bigthings_reed', p, 0.6); }
        },
        draw: function (pen, t) {
          var i = Math.floor(t * 1.3);
          for (var k = 0; k < 12; k++) {
            var on = hash(i + k * 3) > 0.66;
            if (!on) continue;
            for (var s = -1; s <= 1; s += 2) pen.part(frame([p[0] + s * 4.75, p[1] - 0.3, p[2] - 22.4 + 4.07 * k], 0), 'box', [0, 0, 0], [0.12, 1.4, 1.8], NOTES[k % 5], { m: 'neon' });
          }
          for (var w = 0; w < 5; w++) {
            var u = (t * 0.3 + w / 5) % 1;
            pen.part(frame([p[0] - 5 - u * 14, p[1] - 0.3 + wander(t, w), p[2] - 18 + 9 * w], 0), 'box', [0, 0, 0], [3 + u * 3, 0.1, 0.3], '#ffffff', { a: 0.35 * (1 - u) });
          }
        }
      };
    });

    /* A magnifying glass the size of a cartwheel, going over and over the
       same spot. */
    Rigs.register('bigthings_magnifier', function (spec) {
      var p = spec.p;
      return {
        radius: 14,
        draw: function (pen, t) {
          var f = child(frame([p[0] + Math.sin(t * 0.7) * 1.1, p[1] + 1.6 + Math.sin(t * 1.1) * 0.3, p[2]], Math.sin(t * 0.4) * 0.5), [0, 0, 0], 0.5, 0, 0);
          pen.part(f, 'torus', [0, 0, 0], [6.4, 4, 6.4], GOLD, { m: 'metal' });
          pen.part(f, 'cyl', [0, 0, 0], [5.4, 0.2, 5.4], '#cfeef2', { m: 'glass', a: 0.35 });
          pen.part(f, 'box', [4.9, 0, 0], [4.4, 0.9, 0.9], '#6d3f25');
          pen.part(f, 'box', [0, -0.3, 0], [2.4, 0.05, 2.4], '#ff4a5a', { a: 0.35, m: 'neon' });
        }
      };
    });

    /* What works the Lumberjack: cogs in the wall, faster for the string. */
    Rigs.register('bigthings_gears', function (spec) {
      var f = frame(spec.p, spec.yaw), st = { a: 0, v: 0.4 };
      var cogs = [[-6, 1, 5.0, 12, 1], [1.2, -1.2, 3.8, 9, -12 / 9], [7.2, 1.6, 3.4, 8, 12 / 8]];
      return {
        radius: 24,
        update: function (dt, t, ctx) { st.v = approach(st.v, lureOn(ctx) ? 2.6 : 0.4, 1.4, dt); st.a += dt * st.v; },
        draw: function (pen, t) {
          for (var c = 0; c < 3; c++) {
            var g = cogs[c], h = child(f, [g[0], g[1], 0.6 + c * 0.35], 0, 0, st.a * g[4]);
            pen.part(h, 'cyl', [0, 0, 0], [g[2] * 2, 0.8, g[2] * 2], ['#c98f3a', '#8d8a96', '#b8553a'][c], { rx: Math.PI / 2, m: 'metal' });
            for (var k = 0; k < g[3] / 2; k++) pen.part(h, 'box', [0, 0, 0], [g[2] * 2 + 1.6, 1.0, 0.8], ['#c98f3a', '#8d8a96', '#b8553a'][c], { rz: k * TAU / g[3], m: 'metal' });
            pen.part(h, 'cyl', [0, 0, 0.6], [1.6, 0.6, 1.6], INK, { rx: Math.PI / 2 });
          }
          var up = Math.sin(st.a * 2) * 2.2;
          pen.part(f, 'box', [11.4, up, 0.8], [1.8, 6, 1.6], STEEL, { m: 'metal' });
          pen.part(f, 'box', [-12.4, -up, 0.8], [1.8, 6, 1.6], STEEL, { m: 'metal' });
        }
      };
    });

    /* The World's Largest Ants, at the World's Largest Picnic: a file of
       them, going round, each with its bit of somebody's lunch. */
    Rigs.register('bigthings_ants', function (spec) {
      var way = spec.way_path, n = 9, lens = [0], total = 0, loads = ['#e8c48a', '#5fb84e', CHERRY, GOLD];
      for (var i = 0; i < way.length; i++) {
        var b = way[(i + 1) % way.length];
        total += Math.hypot(b[0] - way[i][0], b[2] - way[i][2]); lens.push(total);
      }
      function at(s) {
        s = ((s % total) + total) % total;
        for (var k = 1; k < lens.length; k++) {
          if (s <= lens[k]) {
            var u = (s - lens[k - 1]) / (lens[k] - lens[k - 1]), a = way[k - 1], b = way[k % way.length];
            return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
          }
        }
        return way[0];
      }
      return {
        radius: 50, blocks: true,
        draw: function (pen, t) {
          for (var k = 0; k < n; k++) {
            var s = t * 3.4 + k * 6.4, p = at(s), q = at(s + 1.5), yaw = Math.atan2(q[0] - p[0], q[2] - p[2]);
            var f = frame([p[0], p[1] + 0.9 + 0.06 * Math.sin(t * 16 + k), p[2]], yaw);
            pen.part(f, 'box', [0, 0.25, -1.7], [1.5, 1.3, 2.0], '#3a2026'); pen.part(f, 'box', [0, 0.1, -0.1], [0.9, 0.8, 1.2], '#54303a');
            pen.part(f, 'box', [0, 0.3, 1.2], [1.3, 1.1, 1.1], '#3a2026');
            for (var e = -1; e <= 1; e += 2) {
              pen.part(f, 'box', [e * 0.45, 0.5, 1.78], [0.3, 0.3, 0.1], WHITE);
              pen.part(f, 'box', [e * 0.4, 1.1, 1.7], [0.1, 0.8, 0.1], '#3a2026', { rx: 0.5, rz: -e * 0.3 });
              for (var l = 0; l < 3; l++) {
                var a = Math.sin(t * 16 + k + l * 2.1 + (e > 0 ? Math.PI : 0)) * 0.35;
                pen.part(child(f, [e * 0.45, 0, 0.5 - l * 0.6], 0, a, e * 0.9), 'box', [e * 0.7, 0, 0], [1.5, 0.16, 0.16], '#3a2026');
              }
            }
            if (k % 2) pen.part(f, 'box', [0, 1.6, 0.4], [1.9, 1.1, 1.6], loads[(k >> 1) % 4], { rz: 0.1 * Math.sin(t * 8 + k) });
          }
        }
      };
    });

    /* The mousetrap: bang, when a wave comes, and then the slow business of
       setting it again. */
    Rigs.register('bigthings_snap', function (spec) {
      var p = spec.p, st = { bang: -100 };
      return {
        radius: 30,
        event: function (kind, msg, ctx) {
          if (kind !== 'wave' && kind !== 'lure') return;
          st.bang = Rigs.clock() + (kind === 'lure' ? 0.5 : 0);
          if (ctx && ctx.sound) ctx.sound('ll_bigthings_snap', p, 0.9);
        },
        draw: function (pen, t) {
          var u = t - st.bang, a = -1.5;                                          // set: laid back over the board
          if (u >= 0 && u < 0.12) a = -1.5 + 3.0 * u / 0.12;
          else if (u >= 0 && u < 5) a = 1.5 + (u < 0.6 ? Math.sin(u * 60) * 0.06 * (1 - u / 0.6) : 0);
          else if (u >= 0 && u < 9) a = 1.5 - 3.0 * ease((u - 5) / 4);
          var f = child(frame(p, 0), [0, 0.3, 0], 0, 0, -a);
          for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [0, 6.2, s * 6.2], [0.7, 12.4, 0.7], '#aeb4bd', { m: 'metal' });
          pen.part(f, 'box', [0, 12.2, 0], [0.8, 0.8, 13.1], '#aeb4bd', { m: 'metal' });
          for (var k = 0; k < 6; k++) pen.part(frame(p, 0), 'torus', [0, 0.4, -4.4 + k * 1.76], [2.4, 2.6, 2.4], '#8d8a96', { rx: Math.PI / 2, m: 'metal' });
          pen.part(frame(p, 0), 'box', [5.2, 0.5, 0], [9.6, 0.3, 0.4], '#aeb4bd', { m: 'metal', rz: a < 0 ? 0.12 : -0.05 });
        }
      };
    });

    /* Two small dinosaurs on springs, still going. */
    Rigs.register('bigthings_springers', function (spec) {
      var p = spec.p;
      return {
        radius: 20, blocks: true,
        draw: function (pen, t) {
          for (var k = 0; k < 2; k++) {
            var c = k ? '#ff8a3a' : '#5fbf4a', f = frame([p[0] - 2 + k * 8, p[1], p[2]], 0);
            for (var s = 0; s < 4; s++) pen.part(f, 'box', [0.16 * (s % 2 ? 1 : -1), 0.35 + s * 0.5, 0], [1.3, 0.2, 1.3], '#8d8a96', { m: 'metal', ry: s });
            var g = child(f, [0, 2.2, 0], Math.sin(t * 2.3 + k * 2) * 0.2, 0, Math.sin(t * 1.7 + k) * 0.08);
            pen.part(g, 'box', [0, 1.0, 0], [1.9, 1.9, 3.6], c); pen.part(g, 'box', [0, 2.6, 1.9], [1.1, 2.6, 1.1], c);
            pen.part(g, 'box', [0, 3.7, 2.5], [1.5, 1.2, 2.2], c); pen.part(g, 'box', [0, 1.1, -2.3], [0.9, 0.8, 1.6], c);
            for (var e = -1; e <= 1; e += 2) {
              pen.part(g, 'box', [e * 0.78, 3.9, 2.7], [0.1, 0.5, 0.5], INK); pen.part(g, 'box', [e * 1.2, 2.9, 1.7], [1.0, 0.3, 0.3], '#d8dde2', { m: 'metal' });
            }
            pen.part(g, 'box', [0, 2.05, -0.3], [1.5, 0.3, 1.6], CHERRY);
          }
        }
      };
    });

    /* The Lumberjack's belt: the news goes round it in lights. */
    Rigs.register('bigthings_ticker', function (spec) {
      var f = frame(spec.p, Math.PI), half = spec.half || 33, hide = spec.hide || 8;
      return {
        radius: 60,
        draw: function (pen, t, ctx) {
          var w = waveOf(ctx), n = (w && w.wave) || 1, left = (w && w.zleft) || 0, on = lureOn(ctx);
          var text = on ? 'HOWDY!   HOWDY!   HOWDY!   HOWDY!' : 'WAVE ' + n + '   ' + (w && w.phase === 'active' ? left + ' TO GO' : 'TAKE A BREATH') +
            '   WELCOME TO BIG THINGS PARK   MIND THE AXE';
          var s = strokes(text), q = 3.7 / 6, run = (t * (on ? 16 : 9)) % (s.w * q + half * 2), c = on ? '#5affea' : '#ffb02a';
          for (var i = 0; i < s.bars.length; i++) {
            var b = s.bars[i], x = half - run + b[1] * q;
            if (x < -half || x > half || Math.abs(x) < hide) continue;
            pen.part(f, 'box', [x, b[2] * q, 0], [b[3] * q + 0.5, 0.5, 0.3], c, { rz: b[4], m: 'neon' });
          }
        }
      };
    });

    // ------------------------------------------------------- sky and prairie
    /* Tumbleweeds, bowling along whatever way they were given. */
    Rigs.register('bigthings_weed', function (spec) {
      var way = spec.way_path, lens = [0], total = 0, v = spec.v || 9, r = spec.r || 2.4;
      for (var i = 1; i < way.length; i++) {
        total += Math.hypot(way[i][0] - way[i - 1][0], way[i][2] - way[i - 1][2]);
        lens.push(total);
      }
      function at(s) {
        for (var k = 1; k < way.length; k++) {
          if (s <= lens[k]) {
            var u = (s - lens[k - 1]) / (lens[k] - lens[k - 1]), a = way[k - 1], b = way[k];
            return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
          }
        }
        return way[way.length - 1];
      }
      return {
        radius: 5000,
        draw: function (pen, t) {
          for (var n = 0; n < (spec.n || 2); n++) {
            var s = (t * v + total * n / (spec.n || 2) + 14 * wander(t * 0.2, n)) % total;
            if (s < 0) s += total;
            var q = at(s), hop = Math.abs(Math.sin(t * 2.3 + n * 2)) * 2.2 * (0.4 + 0.6 * hash(Math.floor(t * 0.73 + n)));
            if (pen.away(q) > 420) continue;
            var f = child(frame([q[0] + 0, q[1] + r + hop, q[2] + wander(t * 0.3, n) * 2], Math.atan2(at(Math.min(total, s + 1))[0] - q[0], at(Math.min(total, s + 1))[2] - q[2])),
                          [0, 0, 0], t * v / r * 0.8 + n, 0, 0);
            for (var k = 0; k < 6; k++) {
              pen.part(f, 'box', [0, 0, 0], [r * 1.9, 0.28, r * 1.3], k % 2 ? '#b98a4a' : '#d9ae6a', { rx: k * 0.52, ry: k * 1.1, rz: k * 0.7 });
              pen.part(f, 'box', [0, 0, 0], [0.24, r * 2, 0.24], '#8a6434', { rx: k * 1.1, rz: k * 0.8 + 0.3 });
            }
          }
        }
      };
    });

    /* By day, two buzzards with nothing but time; by night, the bats. */
    Rigs.register('bigthings_wings', function (spec) {
      var p = spec.p;
      return {
        radius: 5000, blocks: true,
        draw: function (pen, t, ctx) {
          var dark = dusk(ctx), k, a, f, w, s;
          if (dark < 0.7) {
            for (k = 0; k < 3; k++) {
              a = t * 0.12 + k * 2.1;
              f = child(frame([p[0] + Math.cos(a) * (60 + 12 * k), p[1] + 34 + 9 * k + Math.sin(t * 0.4 + k) * 5, p[2] + Math.sin(a) * (60 + 12 * k)], -a), [0, 0, 0], 0, 0, 0.3);
              w = 0.16 + 0.1 * Math.sin(t * 1.1 + k);
              pen.part(f, 'box', [0, 0, 0], [1.8, 1.4, 5], '#3a2a2a'); pen.part(f, 'box', [0, 0.3, 3.2], [1.2, 1.2, 1.6], '#c45a4a');
              for (s = -1; s <= 1; s += 2) {
                var g = child(f, [s * 0.9, 0.4, 0], 0, 0, s * w);
                pen.part(g, 'box', [s * 3.4, 0, 0], [6.8, 0.3, 2.8], '#3a2a2a'); pen.part(g, 'box', [s * 8, 0.3, -0.3], [3.4, 0.3, 1.8], '#5a4038', { rz: s * 0.2 });
              }
            }
          }
          if (dark > 0.4) {
            for (k = 0; k < 16; k++) {
              a = t * (0.5 + 0.2 * hash(k)) + k * 1.7;
              var r = 40 + 50 * hash(k + 3);
              f = frame([p[0] * 0.2 + Math.cos(a) * r + wander(t * 1.4, k) * 9, 34 + 30 * hash(k + 9) + wander(t * 1.9, k + 5) * 6, p[2] * 0.2 + Math.sin(a * 1.3) * r], -a);
              w = Math.sin(t * 15 + k) * 0.8;
              pen.part(f, 'box', [0, 0, 0], [0.7, 0.7, 1.4], '#2a2038');
              for (s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.3, 0.2, 0], 0, 0, s * w), 'box', [s * 1.2, 0, 0], [2.4, 0.12, 1.3], '#3a2a50');
            }
          }
        }
      };
    });

    /* THE THING? is out.  This is where it is: two eyes in a dark corner,
       somewhere else every quarter of a minute, gone if you go and look. */
    Rigs.register('bigthings_eyes', function (spec) {
      var spots = spec.spots_path;
      return {
        radius: 5000,
        draw: function (pen, t, ctx) {
          var slot = Math.floor(t / 14), u = t - slot * 14, p = spots[Math.floor(hash(slot * 1.7) * spots.length) % spots.length];
          var e = viewer(ctx) || pen.eye;
          if (!e || pen.away(p) > 200 || Math.hypot(e[0] - p[0], e[2] - p[2]) < 11 || u > 12.6) return;
          var up = ease(u / 0.8) * (u > 12 ? 1 - ease((u - 12) / 0.6) : 1), blink = (u % 3.7 < 0.16 || (u > 6 && u < 6.12)) ? 0.08 : 1;
          var f = frame([p[0], p[1] + up * 1.2 - 1.2, p[2]], Math.atan2(e[0] - p[0], e[2] - p[2]));
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 0.62, 0, 0], [0.74, 0.9 * blink * up, 0.2], '#9dff7a', { m: 'neon', rz: s * 0.2 });
            if (blink > 0.5) pen.part(f, 'box', [s * 0.62 + 0.12 * Math.sin(t * 0.9), -0.05, 0.12], [0.16, 0.6 * up, 0.1], '#12301a');
            pen.part(f, 'box', [s * 0.62, 0, -0.1], [1.5, 1.6 * up, 0.05], '#9dff7a', { m: 'neon', a: 0.18 * up });
          }
        }
      };
    });

    /* The loose end of the World's Largest Ball of Twine, and who has it. */
    Rigs.register('bigthings_cat', function (spec) {
      var way = spec.way_path, p = spec.p, yaw = spec.yaw || 0;
      return {
        radius: 60, blocks: true,
        draw: function (pen, t) {
          var tug = Math.pow(Math.max(0, Math.sin(t * 0.8)), 6), f = child(frame(p, yaw), [0, 0, 0], 0, 0, 0);
          for (var i = 0; i + 1 < way.length; i++) pen.rod(way[i], way[i + 1], 0.42, '#e2bd7a', null, 'box');
          pen.rod(way[way.length - 1], point(f, [0.5, 1.3 + tug * 1.6, 3.2]), 0.42, '#e2bd7a', null, 'box');
          pen.part(f, 'box', [0, 2.0, -0.6], [2.8, 3.4, 3.6], '#f2a24a'); pen.part(f, 'box', [0, 1.8, 1.2], [2.2, 2.4, 0.5], WHITE);
          pen.part(f, 'box', [-0.8, 0.7, 1.7], [0.8, 1.4, 1.2], WHITE);
          pen.part(child(f, [0.8, 1.6, 1.4], -0.6 - tug * 1.3, 0, 0), 'box', [0, -0.7, 0.2], [0.8, 1.8, 0.8], WHITE);
          for (var b = 0; b < 3; b++) pen.part(f, 'box', [0, 3.0 - b * 0.9, -0.7], [2.9, 0.34, 3.3], '#c9742a');
          var h = child(f, [0, 4.3, 0.7], 0.18 * tug, 0.3 * Math.sin(t * 0.6), 0.1 * Math.sin(t * 0.8));
          pen.part(h, 'box', [0, 0.3, 0.2], [2.6, 2.2, 2.2], '#f2a24a'); pen.part(h, 'box', [0, -0.2, 1.4], [1.4, 1.0, 0.4], WHITE);
          pen.part(h, 'box', [0, 0.15, 1.65], [0.4, 0.3, 0.2], '#ff7a9a');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(h, 'box', [s * 0.9, 1.7, 0.1], [0.7, 0.9, 0.4], '#c9742a');
            pen.part(h, 'box', [s * 0.7, 0.75, 1.32], [0.5, 0.6 * (t % 4.3 < 0.12 ? 0.1 : 1), 0.12], '#3f9a44');
          }
          var tl = child(f, [0, 0.6, -2.2], 0, 0.6 * Math.sin(t * 1.7), 0);
          pen.part(tl, 'box', [0, 0, -1.2], [0.6, 0.6, 2.8], '#f2a24a'); pen.part(tl, 'box', [0, 0.7, -2.6], [0.6, 1.8, 0.6], '#c9742a');
        }
      };
    });

    /* Bulbs on a line from post to post round the stump: they come on in the
       dusk, run while a wave is on, and dance for the string. */
    Rigs.register('bigthings_bulbs', function (spec) {
      var pts = spec.posts_path, sag = spec.sag || 3.4, hues = ['#ff5a5a', '#ffd23a', '#5affea', '#ff9ac0', '#b8ff9a'];
      return {
        radius: 100,
        draw: function (pen, t, ctx) {
          var on = lureOn(ctx), w = waveOf(ctx), live = w && w.phase === 'active', run = Math.floor(t * (on ? 9 : 2)), dark = dusk(ctx), n = 0;
          for (var i = 0; i < pts.length; i++) {
            var a = pts[i], b = pts[(i + 1) % pts.length];
            if (spec.open && spec.open.indexOf(i) >= 0) continue;
            var last = a, m = 7;
            for (var k = 1; k <= m; k++, n++) {
              var u = k / m, q = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - Math.sin(u * Math.PI) * sag, a[2] + (b[2] - a[2]) * u + Math.sin(t * 1.2 + i) * 0.16 * Math.sin(u * Math.PI)];
              pen.rod(last, q, 0.14, '#3a3240', null, 'box');
              last = q;
              if (k === m) continue;
              var lit = on ? (n + run) % 2 === 0 : (live ? (n + run) % 5 !== 0 : dark > 0.2 || (n + run) % 9 === 0), c = hues[n % 5];
              pen.part(frame([q[0], q[1] - 0.8, q[2]], 0), 'sph', [0, 0, 0], [1.2, 1.4, 1.2], lit ? c : '#7a6a72', lit ? { m: 'neon' } : null);
              if (lit && dark > 0.5 && pen.near) pen.part(frame([q[0], q[1] - 0.8, q[2]], 0), 'sph', [0, 0, 0], [3.4, 3.4, 3.4], c, { m: 'neon', a: 0.13 });
            }
          }
        }
      };
    });
  }

  // ============================================================ the infected
  /* Who had come to see the Big Things, and has stayed. */
  var Zombies = global.Zombies;
  if (Zombies && Zombies.wardrobe) {
    var D = Zombies.dress, CLASSIC = D.CLASSIC;
    var shirt = D.shirt, pants = D.pants, hat = D.hat, hair = D.hair;
    Zombies.wardrobe('bigthings', [
      CLASSIC,
      // the tourist: flowers on the shirt, a sun visor, a camera on a strap
      { shirt: shirt('#22b8b2', '#22b8b2', { decal: 'flowers', sleeves: 0.45 }), pants: pants('#e8d8a8', { length: 0.5, cuff: '#fbf6ea' }),
        hat: hat([{ t: 'cyl', p: [0, 0.05, 0], s: [1.66, 0.24, 1.66], c: '#fbf6ea' },
                  { t: 'box', p: [0, 0.02, 1.0], s: [1.5, 0.08, 0.8], c: '#e0263c' },
                  { t: 'box', p: [0, -2.0, 0.78], s: [0.8, 0.55, 0.4], c: '#2a2a30' },
                  { t: 'cyl', p: [0, -2.0, 1.02], s: [0.36, 0.24, 0.36], c: '#8fb8c8', r: [1.57, 0, 0] }]) },
      // the park ranger: the flat-brimmed hat, the badge
      { shirt: shirt('#c9b27a', '#c9b27a', { sleeves: 0.6 }), pants: pants('#4e5a34', { cuff: '#4a2f28' }),
        hat: hat([{ t: 'cyl', p: [0, 0.06, 0], s: [2.7, 0.1, 2.7], c: '#8a6a40' },
                  { t: 'cyl', p: [0, 0.42, 0], s: [1.4, 0.7, 1.4], c: '#8a6a40' },
                  { t: 'box', p: [0.42, -1.7, 0.58], s: [0.3, 0.34, 0.06], c: '#f4b62c', m: 'metal' }]) },
      // the waitress off the counter: pink gingham, an apron, a paper cap
      { shirt: shirt('#f583ac', '#f583ac', { sleeves: 0.35 }), pants: pants('#f583ac', { cuff: '#fbf6ea' }),
        hat: hat([{ t: 'box', p: [0, 0.2, 0.3], s: [1.3, 0.44, 0.7], c: '#fbf6ea' },
                  { t: 'box', p: [0, 0.12, 0.66], s: [1.34, 0.14, 0.06], c: '#e0263c' },
                  { t: 'box', p: [0, -2.7, 0.62], s: [1.4, 1.5, 0.08], c: '#fbf6ea' }]),
        hair: hair([{ p: [0, 0.32, -0.12], s: [1.16, 0.5, 1.14], c: '#c2452a' },
                    { p: [0, 0.1, -0.62], s: [0.7, 0.7, 0.4], c: '#c2452a' }]) },
      // the singer from the motel lounge: white jumpsuit, gold belt, a great deal of hair
      { shirt: shirt('#fbf6ea', '#fbf6ea', { stripe: '#f4b62c' }), pants: pants('#fbf6ea', { stripe: '#f4b62c', cuff: '#fbf6ea' }),
        hat: hat([{ t: 'box', p: [0, -0.62, 0.8], s: [1.4, 0.36, 0.1], c: '#2a2a30' },
                  { t: 'box', p: [0, -1.3, -0.5], s: [1.7, 0.9, 0.2], c: '#fbf6ea' },
                  { t: 'cyl', p: [0, -1.5, 0.6], s: [0.6, 0.1, 0.6], c: '#f4b62c', m: 'metal', r: [1.57, 0, 0] }]),
        hair: hair([{ p: [0, 0.52, 0.14], s: [1.1, 0.5, 1.2], c: '#1c1720' },
                    { p: [0, 0.0, -0.42], s: [1.12, 0.9, 0.4], c: '#1c1720' }]) },
      // the biker who only stopped for a photograph
      { shirt: shirt('#2a2630', '#e8d9b8', { sleeves: 0.1, weave: 'leather' }), pants: pants('#33466a', { weave: 'denim', cuff: '#1c1720' }),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [1.64, 0.5, 1.64], c: '#e0263c' },
                  { t: 'box', p: [0, -0.62, 0.8], s: [1.4, 0.3, 0.1], c: '#1c1720' },
                  { t: 'box', p: [0, -1.15, 0.72], s: [1.1, 0.7, 0.3], c: '#8a8078' }]) },
      // one of the family in matching shirts: there are four more somewhere
      { shirt: shirt('#e0263c', '#e0263c', { decal: 'bt_star', sleeves: 0.4 }), pants: pants('#3568b8', { weave: 'denim', length: 0.55, cuff: '#fbf6ea' }),
        hat: hat([{ t: 'cyl', p: [0, 0.16, 0], s: [1.66, 0.5, 1.66], c: '#f4b62c' },
                  { t: 'box', p: [0, 0.0, 1.0], s: [1.3, 0.1, 0.8], c: '#e0263c' }]) },
      // the mascot, Dolly the Doughnut, still in the top half
      { shirt: shirt('#ff7fae', '#ff7fae', { stripes: 3, stripe: '#fbf6ea' }), pants: pants('#d99a4a', { cuff: '#8c1f33' }),
        hat: hat([{ t: 'cyl', p: [0, 0.3, 0], s: [2.7, 0.7, 2.7], c: '#d99a4a' },
                  { t: 'cyl', p: [0, 0.66, 0], s: [2.5, 0.24, 2.5], c: '#ff7fae' },
                  { t: 'cyl', p: [0, 0.74, 0], s: [0.9, 0.14, 0.9], c: '#8a4a2a' },
                  { t: 'box', p: [0.8, 0.82, 0.3], s: [0.4, 0.1, 0.12], c: '#5affea', r: [0, 0.6, 0] },
                  { t: 'box', p: [-0.6, 0.82, 0.6], s: [0.4, 0.1, 0.12], c: '#ffd23a', r: [0, -0.4, 0] },
                  { t: 'box', p: [0.1, 0.82, -0.8], s: [0.4, 0.1, 0.12], c: '#fbf6ea', r: [0, 0.2, 0] }]) }
    ]);
  }

  // ==== arrival and picture ====
  /* (short ones, to be going on with) */
  var Intro = global.AreaIntro;
  if (Intro && Intro.register) {
    Intro.register('bigthings', {
      tagline: 'Everything here is the largest in the world. Including the trouble.',
      accent: '#ffd23a',
      cues: [[1.4, 'll_bigthings_howdy', 0.8]],
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var g = ctx.createLinearGradient(0, 0, 0, 900);
        g.addColorStop(0, '#4a3a8a'); g.addColorStop(0.6, '#ff9a6a'); g.addColorStop(1, '#ffd9a0');
        ctx.fillStyle = g; ctx.fillRect(0, 0, 1600, 900);
        ctx.fillStyle = '#7a3a2a'; ctx.fillRect(0, 700, 1600, 200);
        ctx.fillStyle = '#d42a34'; ctx.fillRect(640, 260 + Math.max(0, 1.2 - t) * 400, 320, 500);
      },
      title: function (ctx, t) {
        ctx.save();
        ctx.textAlign = 'center'; ctx.font = "bold 110px 'Arial Black', Impact, sans-serif";
        ctx.fillStyle = '#fff0d8'; ctx.globalAlpha = Math.min(1, Math.max(0, t - 1.6));
        ctx.fillText('BIG THINGS PARK', 800, 480);
        ctx.restore();
      }
    });
  }

  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('ll_bigthings', {
      camera: [[0, 26, -70], [0, 26, 20], 58],
      sky: { top: '#6d5bb0', horizon: '#ffb088', sun: [-0.62, 0.36, -0.5], clouds: 0.5, tint: '#ffc4a4' },
      build: function (parts, k) {
        k.box([0, -0.5, 20], [300, 1, 300], '#c2ad48', { st: 1 });
        k.box([-7, 8, 40], [10, 16, 10], '#3568b8'); k.box([7, 8, 40], [10, 16, 10], '#3568b8');
        k.box([0, 26, 40], [28, 20, 14], '#d42a34'); k.box([0, 44, 40], [14, 14, 12], '#f3b78c');
        k.box([0, 38, 33], [15, 8, 4], '#6b3a22'); k.box([0, 53, 40], [15, 6, 13], '#e0263c');
      }
    });
  }
})(window);
