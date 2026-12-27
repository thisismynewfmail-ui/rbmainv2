/* FAIR SHARE -- the noises.  FS.tune(sound) teaches them to the mixer once.

   The one that matters is 'voices': the two halves sing.  Equal halves sing
   the same note, nearly equal ones wobble against each other, bad ones are
   sour, so a cut can be judged with the eyes shut.  What comes before it (the
   hum of a taut string) never changes with the line: a sound must not give
   the answer away.  Notes are written in C and come out in the map's key. */
(function (global) {
  'use strict';
  var PK = global.PK, FS = PK.FairShare = PK.FairShare || {};

  /* what a dish is made of, heard when it is cut and when it lands */
  var SNIP = {
    crumb: function (s) { s.hit('crunch', { vol: 0.34, rate: 1.25 }).hit('gravel', { at: 0.02, vol: 0.2, rate: 1.5 }); },
    wet: function (s) { s.hit('wet', { vol: 0.42, rate: 1.1 }).tone({ f: 260, to: 620, dur: 0.1, a: 0.01, vol: 0.1 }); },
    ice: function (s) { s.hit('glass', { vol: 0.3, rate: 0.95 }).note('glock', 96, { vol: 0.16 }).note('glock', 103, { at: 0.03, vol: 0.1 }); },
    wool: function (s) { s.hit('zip', { vol: 0.26, rate: 1.5 }).noise({ f: [2600, 1100], q: 0.7, dur: 0.14, a: 0.02, vol: 0.2 }); },
    paper: function (s) { s.hit('paper', { vol: 0.5, rate: 1.4 }); },
    corn: function (s) { s.hit('grass', { vol: 0.5, rate: 0.9 }).hit('grass', { at: 0.04, vol: 0.4, rate: 1.2 }); },
    jelly: function (s) { s.hit('wet', { vol: 0.3, rate: 0.8 }).tone({ f: 190, to: 330, dur: 0.16, a: 0.01, vol: 0.16, vib: [21, 160, 0.1] }); }
  };

  var BANK = {
    // ------------------------------------------------------- the string
    pin: [function (s) { s.hit('block_lo', { vol: 0.55, rate: 1.12 }).hit('anvil', { vol: 0.05, rate: 2.5 }).hit('kick_soft', { vol: 0.14, rate: 1.9 }); }],
    string: [function (s) { s.note('twang', 55, { vol: 0.34, dur: 0.16, bend: -7, bt: 0.05 }).noise({ f: [800, 4200], q: 0.8, a: 0.015, dur: 0.09, vol: 0.14 }); }],
    square: [function (s) { s.hit('stick', { vol: 0.26, rate: 1.7 }).hit('click', { vol: 0.16, rate: 1.5 }); }, { gap: 0.09 }],
    twang: [function (s) { s.note('twang', 50, { vol: 0.5, dur: 0.24, bend: 4, bt: 0.12 }).tone({ f: 190, to: 120, dur: 0.24, vol: 0.12, type: 'triangle', vib: [23, 210, 0.1] }); }],
    // --------------------------------------------------------- the cut
    dash: [function (s) {
      s.tone({ f: 420, to: 1500, type: 'sawtooth', bp: [900, 3200], q: 1.6, dur: 0.17, a: 0.01, hold: 0.1, vol: 0.2, vib: [46, 90] }).noise({ f: [1200, 5200], q: 0.7, a: 0.03, dur: 0.18, vol: 0.2 });
      for (var i = 0; i < 6; i++) s.hit('stick', { at: i * 0.026, vol: 0.16, rate: 1.3 + i * 0.07, wob: 0.06 });
    }],
    snip: [function (s, o) {
      s.noise({ kind: 'hp', f: [2400, 8200], a: 0.004, dur: 0.1, vol: 0.26 }).hit('latch', { vol: 0.42, rate: 1.7 }).tone({ f: 3200, to: 4700, dur: 0.12, a: 0.005, vol: 0.05 });
      (SNIP[o && o.tone] || SNIP.crumb)(s);
    }, { duck: [0.25, 0.25] }],
    whish: [function (s) { s.noise({ f: [[0, 500], [0.14, 1900], [0.32, 800]], q: 0.8, a: 0.1, dur: 0.33, vol: 0.26 }); }],
    thump: [function (s) { s.hit('kick_soft', { vol: 0.62, rate: 0.95 }).hit('tin', { vol: 0.16, rate: 0.62, dur: 0.2 }).note('timp', 43, { vol: 0.5 }).hit('latch', { at: 0.03, vol: 0.14, rate: 0.7 }); }, { gap: 0.03 }],
    // ------------------------------------------------- the two halves sing
    /* Two throats on one note, the second sharp by 26 e^1.35 cents: half a
       point is a slow swell, two a rough buzz, four and over a squabble.  They
       are plain tones, not a choir's, because only plain ones beat cleanly. */
    voices: [function (s, o) {
      var e = o && o.e !== undefined ? o.e : 1, sec = o && o.sec || 0.7, from = Math.max(e, o && o.from !== undefined ? o.from : 4), len = sec + (e < 2.05 ? 0.55 : 0.32);
      function sharp(x) { return Math.min(4.6, 0.26 * Math.pow(x, 1.35)); }
      function throat(n, start, vol) {
        [[0, 1], [12, 0.34], [19, 0.16]].forEach(function (h) {
          s.tone({ n: n + h[0] + start, up: n - (n + start) || 0.0001, glide: sec, type: 'triangle', a: 0.05, hold: len - 0.3, dur: len, vol: 0.2 * vol * h[1], vib: [5.2, 7] });
        });
        s.tone({ n: n + start, up: -start || 0.0001, glide: sec, type: 'sawtooth', bp: 820, q: 1.3, a: 0.07, hold: len - 0.3, dur: len, vol: 0.13 * vol, vib: [5.2, 7] });
      }
      throat(60, 0, 1); throat(60 + sharp(e), sharp(from) - sharp(e), 1);
      if (e > 4) throat(60 + sharp(e) * 0.5, 0, 0.45);
    }, { tuned: true, wet: 0.2, max: 1 }],
    roll_up: [function (s, o) { s.hit('roll', { vol: 0.42, wob: 0, rate: 1 / Math.max(0.55, o && o.sec || 0.75) }); }, { max: 1, duck: [0.86, 1.1] }],
    count: [function (s) { s.hit('block_hi', { vol: 0.24 + 0.02 * Math.min(12, s.step), rate: 0.9 + 0.035 * Math.min(14, s.step), wob: 0 }).hit('snare_brush', { vol: 0.12 }); }, { own: true, gap: 0.03 }],
    swing: [function (s) { s.hit('creak', { vol: 0.2, rate: 1.1 }).noise({ f: [300, 900], a: 0.12, dur: 0.4, vol: 0.2 }); }],
    slam: [function (s) { s.hit('anvil', { vol: 0.42, rate: 0.62 }).hit('tin', { vol: 0.32, rate: 0.6 }).hit('kick', { vol: 0.42 }).noise({ f: [500, 1600], a: 0.1, dur: 0.16, vol: 0.2 }); }, { wet: 0.15, duck: [0.4, 0.4] }],
    // --------------------------------------------------------- the verdict
    perfect: [function (s) {
      // the shutter, then the map's own chord, a rung higher every time
      s.hit('latch', { vol: 0.5, rate: 1.3 }).noise({ kind: 'hp', f: 3400, dur: 0.05, vol: 0.16 });
      s.run('choir', [60, 64, 67, 72], { at: 0.09, gap: 0, dur: 0.75, vol: 0.34, rel: 0.3 }).run('glock', [84, 88, 91, 96, 100], { at: 0.09, gap: 0.045, vol: 0.4 });
      s.run('brass', [60, 67, 76], { at: 0.09, gap: 0, dur: 0.3, vol: 0.24 }).note('timp', 48, { at: 0.09, vol: 0.55 }).hit('crash', { at: 0.09, vol: 0.3 }).hit('applause_small', { at: 0.2, vol: 0.26 });
    }, { tuned: true, wet: 0.35, max: 2, duck: [0.55, 0.8] }],
    even: [function (s) {
      s.hit('glass', { vol: 0.3, rate: 1.25, v: 0 }).note('halo', 84, { dur: 0.5, vol: 0.22 }).hit('triangle', { at: 0.3, vol: 0.2 });
      s.run('choir', [48, 55, 60, 64, 67, 72, 76], { at: 0.42, gap: 0, dur: 1.5, vol: 0.32, rel: 0.6 }).run('harp', [60, 64, 67, 72, 76, 79, 84, 88, 91, 96], { at: 0.42, gap: 0.04, vol: 0.42 });
      s.run('glock', [96, 100, 103, 108], { at: 0.62, gap: 0.08, vol: 0.34 }).run('brass', [60, 67, 72, 76], { at: 0.42, gap: 0, dur: 0.9, vol: 0.26 });
      s.note('timp', 48, { at: 0.42, vol: 0.7 }).hit('crash', { at: 0.42, vol: 0.4 }).hit('cheer', { at: 0.5, vol: 0.4 });
    }, { tuned: true, wet: 0.5, max: 1, duck: [0.85, 1.9] }],
    fair: [function (s) { s.note('marimba', 72, { vol: 0.55 }).note('marimba', 79, { at: 0.06, vol: 0.55 }).note('glock', 91, { at: 0.06, vol: 0.2 }).hit('clap', { at: 0.06, vol: 0.1 }); }, { tuned: true, wet: 0.12 }],
    near: [function (s) { s.note('marimba', 72, { vol: 0.5 }).note('marimba', 74, { at: 0.07, vol: 0.4 }); }, { tuned: true }],
    hmm: [function (s) { s.note('bassoon', 55, { vol: 0.42, dur: 0.12 }).note('bassoon', 54, { at: 0.15, vol: 0.45, dur: 0.24, bend: 1, bt: 0.12 }); }, { tuned: true }],
    no: [function (s) { s.note('tuba', 43, { vol: 0.55, dur: 0.16 }).note('tuba', 38, { at: 0.18, vol: 0.6, dur: 0.36, bend: 2, bt: 0.2 }).hit('boo', { at: 0.12, vol: 0.16 }); }, { tuned: true }],
    // ------------------------------------------------------------ the chain
    peace: [function (s) { var r = [60, 64, 67, 72, 76]; s.run('pluck', r.map(function (n) { return n + [0, 2, 4, 7, 9][Math.min(4, s.step)]; }), { gap: 0.045, vol: 0.4 }).note('glock', 96, { at: 0.2, vol: 0.2 }); }, { tuned: true, own: true, wet: 0.15 }],
    sulk: [function (s) { s.note('twang', 45, { vol: 0.42, dur: 0.3, bend: 8, bt: 0.1 }).tone({ f: 240, to: 130, dur: 0.3, vol: 0.14, type: 'triangle', vib: [17, 260, 0.1] }); }],
    // ------------------------------------------------------------- the dish
    fall: [function (s) { s.tone({ f: 1050, to: 330, dur: 0.33, a: 0.05, vol: 0.09, type: 'triangle' }).noise({ f: [2600, 600], a: 0.12, dur: 0.33, vol: 0.12 }); }],
    land: [function (s) { s.hit('kick_soft', { vol: 0.7, rate: 0.85 }).hit('rubble', { vol: 0.3, rate: 1.35 }).hit('plank', { vol: 0.35, rate: 0.8 }).noise({ kind: 'lp', f: [900, 200], dur: 0.14, vol: 0.4 }); }],
    munch: [function (s) { for (var i = 0; i < 4; i++) s.hit('crunch', { at: i * 0.105, vol: 0.3 - i * 0.04, rate: 0.9 + (i % 2) * 0.22, wob: 0.06 }); }],
    // ------------------------------------------------------------- the goat
    gulp: [function (s) {
      var k = Math.pow(2, Math.min(14, s.step) / 12);
      s.tone({ f: 330 * k, path: [[0.045, 190 * k], [0.10, 520 * k]], dur: 0.11, vol: 0.34 }).hit('wet', { at: 0.01, vol: 0.09, rate: 1.2 });
    }, { own: true, gap: 0.02 }],
    notch: [function (s) { s.hit('latch', { vol: 0.5, rate: 0.8 }).hit('creak', { vol: 0.12, rate: 2.2, dur: 0.12 }).hit('tin', { at: 0.05, vol: 0.2, rate: 1.7 }); }],
    rumble: [function (s) { s.tone({ f: 92, path: [[0.12, 70], [0.3, 118], [0.5, 60]], type: 'sawtooth', lp: [420, 220], a: 0.04, hold: 0.3, dur: 0.6, vol: 0.34, vib: [19, 160] }).tone({ at: 0.1, f: 210, path: [[0.12, 330], [0.3, 180]], dur: 0.4, a: 0.05, vol: 0.09, vib: [11, 200] }); }],
    meh: [function (s) {
      var k = s.rnd(0.94, 1.06), d = 0.5;
      s.tone({ f: 330 * k, to: 285 * k, type: 'sawtooth', bp: 950, q: 1.4, a: 0.03, hold: d * 0.6, dur: d, vol: 0.42, vib: [15, 120] }).tone({ f: 330 * k, to: 285 * k, type: 'sawtooth', bp: 2100, q: 2.2, a: 0.03, hold: d * 0.5, dur: d, vol: 0.2, vib: [15, 120] });
    }],
    bell: [function (s) { s.hit('cowbell', { vol: 0.2, rate: 1.5 }).hit('cowbell', { at: 0.11, vol: 0.16, rate: 1.42 }).hit('triangle_mute', { at: 0.11, vol: 0.1 }); }],
    nibble: [function (s) { s.hit('crunch', { vol: 0.32, rate: 1.4, wob: 0.1 }).hit('stick', { vol: 0.14, rate: 1.6 }); }],
    burp: [function (s) {
      s.tone({ f: 104, path: [[0.35, 78], [0.9, 96], [1.7, 52]], type: 'sawtooth', lp: [[0, 500], [0.5, 1150], [1.7, 260]], a: 0.05, hold: 1.1, dur: 1.8, vol: 0.5, vib: [26, 330] }).noise({ kind: 'lp', f: [700, 240], a: 0.1, hold: 0.8, dur: 1.6, vol: 0.12 });
    }, { wet: 0.3 }],
    ping: [function (s) { s.hit('anvil', { vol: 0.35, rate: 2.1 }).note('glock', 103, { vol: 0.5 }).tone({ f: 1500, to: 4200, dur: 0.25, vol: 0.06 }); }, { wet: 0.3, duck: [0.8, 1.6] }],
    ting: [function (s) { s.note('glock', [98, 95, 91][Math.min(2, s.step)], { vol: 0.5 }).hit('anvil', { vol: 0.16, rate: 1.9 - 0.3 * s.step }).hit(['glass', 'tin', 'gong'][Math.min(2, s.step)], { vol: 0.2, rate: 1.3 }); }, { own: true, wet: 0.3 }],
    // -------------------------------------------------------- poking about
    clip: [function (s) { s.hit('latch', { vol: 0.55, rate: 1.5 }).hit('latch', { at: 0.06, vol: 0.4, rate: 1.9 }).noise({ kind: 'hp', f: [3000, 8000], dur: 0.06, vol: 0.14 }); }],
    roll: [function (s) { s.hit('stomp', { vol: 0.26, rate: 1.3 }).hit('stick', { vol: 0.14, rate: 1.1 }); }],
    // ------------------------------------------------------- the last scene
    bite: [function (s) { s.hit('crunch', { vol: 0.5, rate: 0.9 }).hit('kick_soft', { vol: 0.4 }).note('marimba', [60, 64, 67, 72, 76][Math.min(4, s.step)], { vol: 0.5 }); }, { own: true, tuned: true }],
    hatch: [function (s) { s.tone({ f: 260, to: 900, dur: 0.14, vol: 0.24 }).hit('wet', { vol: 0.24, rate: 1.4 }).run('kalimba', [72, 79, 84], { at: 0.06, gap: 0.04, vol: 0.4 }); }, { tuned: true }]
  };
  /* what brings each to the loudness it should have beside the platform's own */
  var LEVEL = { pin: 2.2, string: 1.6, square: 3.4, dash: 2, snip: 2.5, whish: 2, count: 4, roll_up: 1.7, gulp: 3, notch: 1.5, bell: 2.4, nibble: 1.6, ping: 2.6, ting: 2, clip: 1.8, roll: 1.5, hmm: 1.3, burp: 0.8, rumble: 0.6, sulk: 1.5, fall: 1.7, munch: 1.2 };
  FS.BANK = BANK;

  FS.tune = function (sound) {
    if (!sound || !sound.register) return;
    for (var k in BANK) { var o = BANK[k][1] || {}; if (LEVEL[k]) o.vol = LEVEL[k]; sound.register('fs_' + k, BANK[k][0], o); }
  };
})(typeof window !== 'undefined' ? window : globalThis);
