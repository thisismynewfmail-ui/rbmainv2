/* Yuletown, U.S.A. -- Last Light's Christmas park, in the middle of a July
   heatwave: its sounds, its moving scenery, what its infected died in and
   the pictures printed on its walls (app/game/maps/lastlight/yuletown.py
   builds the place and names the rigs).

   What moves: the sleigh and its nine plywood reindeer, which stand on the
   Dispatch's roof until somebody pulls the lever and then go round over the
   square; Old Tannenbob, the tree, who turns to look at you and sings; the
   toy train round the balconies; the two nutcrackers' heads; the Workshop's
   belts, arms and drummers; the days till Christmas, going down one a
   minute; the advent calendar's doors; the coaster, the chairlift, the
   rubber rings, the Bauble Wheel, the cups of cocoa; a car park of
   inflatable snowmen that slump and get up again; the barber's pole at the
   North Pole; the blizzard in the snow globe; the mill; heat lightning; and
   the twelve days of Christmas, all of them, somewhere:

     1 a partridge in a palm tree (the tree lot)    7 swans (the pond)
     2 turtles, dressed as doves (the bridge)       8 maids (the barn)
     3 French hens (behind the barn)                9 ladies (the theatre)
     4 calling birds (outside the post office)     10 lords (the slope)
     5 gold rings (Tinsel & Sons: a dollar)        11 pipers (the plant)
     6 geese (the mill's loft)                     12 drummers (the Workshop) */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) (function () {
    function bell(self, f, d, g) {
      self.tone({ type: 'sine', freq: f, dur: d, gain: g });
      self.tone({ type: 'sine', freq: f * 2.76, dur: d * 0.4, gain: g * 0.35 });
    }
    // a string of notes for the music box: [beat, semitones above C5]
    function box(self, notes, beat, vol, from) {
      notes.forEach(function (n) {
        self.later((from || 0) + n[0] * beat, function () { bell(this, 523.25 * Math.pow(2, n[1] / 12), 0.9, 0.05 * vol); });
      });
    }
    var TUNE = [[0, 7], [1, 4], [1.5, 5], [2, 7], [3, 12], [4, 11], [5, 9], [5.5, 7], [6, 9], [8, 5], [9, 2], [9.5, 4], [10, 5], [11, 9],
                [12, 7], [13, 4], [13.5, 2], [14, 4], [16, 7], [17, 4], [17.5, 5], [18, 7], [19, 12], [20, 14], [21, 12], [21.5, 11], [22, 9],
                [23, 5], [24, 7], [25, 11], [26, 9], [27, 11], [28, 12], [30, 24]];
    GA.register('ll_yuletown_sleigh', function (vol) {
      // sixteen seconds of it: the clunk of the lever, a whinny of the winch,
      // sleigh bells on every beat, the park's own jingle over the top
      this.tone({ type: 'square', freq: 90, freqEnd: 50, dur: 0.2, gain: 0.12 * vol });
      this.tone({ type: 'sawtooth', freq: 120, freqEnd: 420, dur: 1.5, gain: 0.035 * vol });
      for (var k = 0; k < 56; k++) {
        this.later(900 + k * 260, function () {
          this.noise({ filter: 'highpass', freq: 6200, dur: 0.07, gain: 0.05 * vol });
          this.tone({ type: 'triangle', freq: 3300, freqEnd: 3150, dur: 0.06, gain: 0.018 * vol });
        });
      }
      box(this, TUNE, 440, 1.2 * vol, 1500);
      this.later(1500, function () { this.tone({ type: 'sawtooth', freq: 262, dur: 0.5, gain: 0.03 * vol }); });
    });
    GA.register('ll_yuletown_carol', function (vol) {
      // the tree, singing: one line of it, round and woody
      [[0, 0], [1, 4], [2, 7], [3, 5], [4, 4], [5, 2], [6, 0], [7, 7]].forEach(function (n) {
        this.later(n[0] * 330, function () {
          var f = 130.8 * Math.pow(2, n[1] / 12);
          this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 0.99, dur: 0.3, gain: 0.035 * vol });
          this.tone({ type: 'triangle', freq: f * 1.5, dur: 0.3, gain: 0.03 * vol });
        });
      }, this);
    });
    GA.register('ll_yuletown_box', function (vol) { box(this, TUNE.slice(0, 9), 300, 0.7 * vol); });
    GA.register('ll_yuletown_clack', function (vol) {
      this.tone({ type: 'square', freq: 240, freqEnd: 110, dur: 0.05, gain: 0.1 * vol });
      this.noise({ filter: 'bandpass', freq: 1900, dur: 0.05, gain: 0.09 * vol });
    });
    GA.register('ll_yuletown_chain', function (vol) {
      for (var i = 0; i < 6; i++) this.later(i * 150, function () { this.noise({ filter: 'bandpass', freq: 1100, dur: 0.05, gain: 0.07 * vol }); });
    });
    GA.register('ll_yuletown_whoosh', function (vol) {
      this.noise({ filter: 'bandpass', freq: 400, freqEnd: 1500, dur: 0.9, gain: 0.09 * vol });
      this.later(500, function () { this.noise({ filter: 'bandpass', freq: 1300, freqEnd: 300, dur: 0.9, gain: 0.07 * vol }); });
    });
    GA.register('ll_yuletown_toot', function (vol) {
      this.tone({ type: 'triangle', freq: 880, dur: 0.18, gain: 0.05 * vol });
      this.tone({ type: 'triangle', freq: 1108, dur: 0.18, gain: 0.04 * vol });
      this.later(260, function () { this.tone({ type: 'triangle', freq: 880, dur: 0.4, gain: 0.05 * vol }); this.tone({ type: 'triangle', freq: 1108, dur: 0.4, gain: 0.04 * vol }); });
    });
    GA.register('ll_yuletown_phone', function (vol) {
      for (var i = 0; i < 10; i++) this.later(i * 48, function () { bell(this, i % 2 ? 1480 : 1760, 0.09, 0.03 * vol); });
    });
    GA.register('ll_yuletown_drum', function (vol) {
      [0, 90, 180, 360, 450, 540, 720].forEach(function (at) {
        this.later(at, function () { this.noise({ filter: 'bandpass', freq: 900, freqEnd: 420, dur: 0.06, gain: 0.08 * vol }); });
      }, this);
    });
    GA.register('ll_yuletown_pipe', function (vol) {
      var f = [392, 440, 494, 523, 587, 659, 698, 784, 880, 988, 1047][Math.floor(Date.now() / 1000 * 2) % 11];
      this.tone({ type: 'triangle', freq: f, dur: 0.35, gain: 0.05 * vol });
      this.noise({ filter: 'highpass', freq: 4000, dur: 0.3, gain: 0.03 * vol });
    });
    GA.register('ll_yuletown_deflate', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1400, freqEnd: 260, dur: 1.6, gain: 0.06 * vol });
      this.tone({ type: 'sawtooth', freq: 320, freqEnd: 70, dur: 1.5, gain: 0.015 * vol });
    });
    GA.register('ll_yuletown_boing', function (vol) { this.tone({ type: 'sine', freq: 170, freqEnd: 420, dur: 0.22, gain: 0.08 * vol }); });
    GA.register('ll_yuletown_honk', function (vol) {
      this.tone({ type: 'square', freq: 330, freqEnd: 250, dur: 0.16, gain: 0.04 * vol });
      this.later(200, function () { this.tone({ type: 'square', freq: 300, freqEnd: 230, dur: 0.2, gain: 0.04 * vol }); });
    });
    GA.register('ll_yuletown_snort', function (vol) { this.noise({ filter: 'lowpass', freq: 700, freqEnd: 180, dur: 0.5, gain: 0.12 * vol }); });
    GA.register('ll_yuletown_rumble', function (vol) { this.noise({ filter: 'lowpass', freq: 160, freqEnd: 50, dur: 2.6, gain: 0.11 * vol }); });
    GA.register('ll_yuletown_flat', function (vol) {
      // the music box running down: slower, and lower, and stop
      [7, 4, 5, 7, 12, 11, 9].forEach(function (n, i) {
        this.later(i * 190 + i * i * 34, function () {
          var f = 523.25 * Math.pow(2, n / 12) * (1 - i * 0.045);
          this.tone({ type: 'sine', freq: f, freqEnd: f * (1 - i * 0.012), dur: 0.8, gain: 0.05 * vol });
        });
      }, this);
    });
  })();
  // ============================================================== painters
  /* Everything printed on something: the stripes round a candy pole, lit
     windows with somebody at them, wrapping paper, the park map, the elves'
     union board, the naughty list.  Each draws into a 128 x 128 cell; what
     it leaves clear shows the part's own colour. */
  var T = global.Textures;
  if (T && T.registerPainter) (function () {
    var S = T.CELL || 128;
    function P(name, fn) { T.registerPainter('yule_' + name, fn); }
    function seeded(n) {
      var s = n % 2147483647;
      if (s <= 0) s += 2147483646;
      return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
    }
    function fill(c, style, x, y, w, h) { c.fillStyle = style; c.fillRect(x, y, w, h); }
    function text(c, s, x, y, size, style, font, align) {
      c.fillStyle = style;
      c.font = (font || 'bold') + ' ' + size + 'px Verdana, sans-serif';
      c.textAlign = align || 'center';
      c.textBaseline = 'middle';
      c.fillText(s, x, y);
    }
    function disc(c, style, x, y, r) { c.fillStyle = style; c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fill(); }
    function poly(c, style, pts) {
      c.fillStyle = style; c.beginPath();
      pts.forEach(function (p, i) { c[i ? 'lineTo' : 'moveTo'](p[0], p[1]); });
      c.closePath(); c.fill();
    }

    // a candy pole: white bands climbing round it (the seam meets itself)
    P('candypole', function (c) {
      c.fillStyle = '#fbf7f2';
      for (var k = -2; k < 8; k++) {
        var y = k * 25.6;
        c.beginPath(); c.moveTo(0, y); c.lineTo(S, y - 25.6); c.lineTo(S, y - 25.6 + 12.8); c.lineTo(0, y + 12.8);
        c.closePath(); c.fill();
      }
    });
    // kerbs: blocks of red and white, for a kerb that runs away from you and one across
    P('kerb', function (c) { for (var k = 0; k < 4; k += 2) fill(c, '#d8202e', 0, k * 32, S, 32); });
    P('kerb_x', function (c) { for (var k = 0; k < 8; k += 2) fill(c, '#d8202e', k * 16, 0, 16, S); });
    P('sleepers', function (c) { for (var k = 0; k < 12; k++) fill(c, '#7a5a3a', 6, k * 10.67 + 2, S - 12, 5); });
    P('sleepers_x', function (c) { for (var k = 0; k < 12; k++) fill(c, '#7a5a3a', k * 10.67 + 2, 6, 5, S - 12); });
    P('checker', function (c) {
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) if ((i + j) % 2) fill(c, '#e2505c', i * 32, j * 32, 32, 32);
      c.strokeStyle = 'rgba(120,40,50,0.25)'; c.lineWidth = 1;
      for (var k = 0; k <= 4; k++) { c.beginPath(); c.moveTo(k * 32, 0); c.lineTo(k * 32, S); c.moveTo(0, k * 32); c.lineTo(S, k * 32); c.stroke(); }
    });

    // one six-armed flake
    function flake(c, x, y, r, w, style) {
      c.strokeStyle = style; c.lineWidth = w; c.lineCap = 'round';
      for (var k = 0; k < 6; k++) {
        c.save(); c.translate(x, y); c.rotate(k * Math.PI / 3);
        c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -r);
        c.moveTo(0, -r * 0.55); c.lineTo(-r * 0.26, -r * 0.82); c.moveTo(0, -r * 0.55); c.lineTo(r * 0.26, -r * 0.82);
        c.moveTo(0, -r * 0.3); c.lineTo(-r * 0.18, -r * 0.48); c.moveTo(0, -r * 0.3); c.lineTo(r * 0.18, -r * 0.48);
        c.stroke(); c.restore();
      }
    }
    P('flake', function (c) { flake(c, 64, 64, 56, 7, 'rgba(255,255,255,0.92)'); });
    // a quarter of a peppermint, its middle in the corner: four make the whole
    P('mint', function (c) {
      c.fillStyle = '#fbf7f4'; c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, 126, 0, Math.PI / 2); c.closePath(); c.fill();
      c.fillStyle = '#d8202e';
      for (var k = -3; k < 3; k++) {
        var a0 = k * Math.PI / 4 + 0.1, n = 14, i, r, a;
        c.beginPath(); c.moveTo(0, 0);
        for (i = 0; i <= n; i++) { r = i / n * 118; a = a0 + i / n * 0.95; c.lineTo(Math.cos(a) * r, Math.sin(a) * r); }
        for (i = n; i >= 0; i--) { r = i / n * 118; a = a0 + Math.PI / 8 + i / n * 0.95; c.lineTo(Math.cos(a) * r, Math.sin(a) * r); }
        c.closePath(); c.fill();
      }
      c.strokeStyle = '#d8202e'; c.lineWidth = 5; c.beginPath(); c.arc(0, 0, 123, 0, Math.PI / 2); c.stroke();
    });
    // polyester snow: puffs of wadding, a glint here and there, a stitched seam
    P('snow', function (c) {
      var r = seeded(41);
      for (var k = 0; k < 60; k++) disc(c, r() < 0.5 ? 'rgba(255,255,255,0.5)' : 'rgba(170,180,220,0.16)', r() * S, r() * S, 4 + r() * 11);
      for (k = 0; k < 14; k++) fill(c, 'rgba(255,255,255,0.95)', r() * S, r() * S, 2, 2);
    });
    // brown paper, printed paper
    P('wrap_star', function (c) {
      for (var j = 0; j < 4; j++) for (var i = 0; i < 4; i++) {
        var x = i * 32 + (j % 2 ? 24 : 8), y = j * 32 + 16, pts = [];
        for (var k = 0; k < 10; k++) { var a = k / 10 * Math.PI * 2 - Math.PI / 2, q = k % 2 ? 4 : 10; pts.push([x + Math.cos(a) * q, y + Math.sin(a) * q]); }
        poly(c, '#ffe08a', pts);
      }
    });
    P('wrap_stripe', function (c) {
      c.strokeStyle = 'rgba(255,255,255,0.92)'; c.lineWidth = 9;
      for (var k = -S; k < S * 2; k += 32) { c.beginPath(); c.moveTo(k, S); c.lineTo(k + S, 0); c.stroke(); }
    });
    P('wrap_dot', function (c) {
      for (var j = 0; j < 5; j++) for (var i = 0; i < 5; i++) disc(c, 'rgba(255,255,255,0.92)', i * 26 + (j % 2 ? 22 : 9), j * 26 + 12, 6);
    });

    // ------------------------------------------------------------- windows
    function pane(c, glow, dusk) {
      var g = c.createLinearGradient(0, 0, 0, S);
      g.addColorStop(0, glow); g.addColorStop(1, dusk);
      c.fillStyle = g; c.fillRect(0, 0, S, S);
    }
    function curtains(c, style) {
      poly(c, style, [[0, 0], [52, 0], [30, 40], [14, 92], [0, 96]]);
      poly(c, style, [[S, 0], [76, 0], [98, 40], [114, 92], [S, 96]]);
      fill(c, 'rgba(0,0,0,0.12)', 0, 0, S, 7);
    }
    function bars(c, style) {
      fill(c, style, 60, 0, 8, S); fill(c, style, 0, 60, S, 7);
      c.strokeStyle = style; c.lineWidth = 9; c.strokeRect(2, 2, S - 4, S - 4);
    }
    P('win_warm', function (c) {
      pane(c, '#ffd98a', '#ffb45a'); disc(c, 'rgba(255,246,214,0.85)', 64, 30, 26);
      curtains(c, '#d84a4a'); fill(c, '#8a4a2a', 0, 112, S, 16);
      disc(c, '#e84a5a', 28, 108, 9); disc(c, '#4aa85a', 98, 108, 9); bars(c, '#fbf7f0');
    });
    P('win_tree', function (c) {
      pane(c, '#ffe0a0', '#ffbe6a');
      for (var k = 0; k < 4; k++) poly(c, k % 2 ? '#1f7a44' : '#186a3a', [[64, 14 + k * 22], [64 - 16 - k * 9, 48 + k * 22], [64 + 16 + k * 9, 48 + k * 22]]);
      [[56, 44, '#ff4a4a'], [74, 58, '#ffe04a'], [50, 76, '#4ab4ff'], [80, 86, '#ff7ad0'], [60, 100, '#ffe04a'], [40, 102, '#ff4a4a']]
        .forEach(function (b) { disc(c, b[2], b[0], b[1], 5); });
      poly(c, '#ffd23a', [[64, 2], [69, 13], [80, 14], [71, 21], [74, 32], [64, 25], [54, 32], [57, 21], [48, 14], [59, 13]]);
      bars(c, '#fbf7f0');
    });
    // somebody at the window: a pointed hat, two ears, looking out at you
    P('win_elf', function (c) {
      pane(c, '#ffd98a', '#ffa84a');
      poly(c, '#2a1626', [[40, 74], [64, 10], [90, 74]]);
      poly(c, '#2a1626', [[28, 80], [44, 72], [44, 92]]); poly(c, '#2a1626', [[102, 80], [84, 72], [84, 92]]);
      c.fillStyle = '#2a1626'; c.beginPath(); c.ellipse(64, 86, 22, 22, 0, 0, Math.PI * 2); c.fill();
      fill(c, '#2a1626', 34, 106, 60, 22); disc(c, '#2a1626', 64, 9, 6);
      fill(c, 'rgba(190,255,140,0.9)', 53, 82, 5, 5); fill(c, 'rgba(190,255,140,0.9)', 70, 82, 5, 5);
      bars(c, '#fbf7f0');
    });
    P('win_cold', function (c) {
      pane(c, '#bfe6ff', '#7ab8f0'); flake(c, 64, 60, 34, 4, 'rgba(255,255,255,0.8)');
      for (var k = 0; k < 9; k++) disc(c, 'rgba(255,255,255,0.7)', k * 16, 124 - (k % 3) * 3, 12);
      bars(c, '#fbf7f0');
    });
    // a chalet's gable: dark timbers over whatever colour the plaster is
    P('timber', function (c) {
      c.strokeStyle = '#5c3524'; c.lineWidth = 11;
      c.strokeRect(5, 5, S - 10, S - 10);
      c.beginPath(); c.moveTo(6, 122); c.lineTo(62, 6); c.moveTo(122, 122); c.lineTo(66, 6); c.moveTo(64, 0); c.lineTo(64, S); c.stroke();
      c.fillStyle = 'rgba(0,0,0,0.12)'; c.fillRect(0, 118, S, 3);
    });
    P('shingle', function (c) {
      for (var j = 0; j < 6; j++) for (var i = -1; i < 7; i++) {
        var x = i * 21.33 + (j % 2 ? 10.67 : 0), y = j * 21.33;
        c.strokeStyle = 'rgba(40,10,30,0.34)'; c.lineWidth = 2.4;
        c.beginPath(); c.moveTo(x, y); c.lineTo(x, y + 11); c.arc(x + 10.67, y + 11, 10.67, Math.PI, 0, true); c.lineTo(x + 21.33, y); c.stroke();
        c.fillStyle = 'rgba(255,255,255,0.10)'; c.fillRect(x + 3, y + 2, 15, 4);
      }
    });
    // red planks with white battens, for the barn and the works
    P('planks', function (c) {
      for (var k = 0; k < 8; k++) { fill(c, 'rgba(0,0,0,0.22)', k * 16, 0, 2, S); fill(c, k % 2 ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)', k * 16 + 2, 0, 14, S); }
      for (k = 0; k < 8; k++) { fill(c, 'rgba(0,0,0,0.35)', k * 16 + 8, 8, 2, 2); fill(c, 'rgba(0,0,0,0.35)', k * 16 + 8, 118, 2, 2); }
    });
    // plaster rock and refrigerated ice
    P('ice', function (c) {
      var r = seeded(77);
      var g = c.createLinearGradient(0, 0, S, S);
      g.addColorStop(0, 'rgba(255,255,255,0.42)'); g.addColorStop(0.5, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(90,170,240,0.24)');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      for (var k = 0; k < 7; k++) {
        var x = r() * S, y = r() * S, w = 12 + r() * 26;
        poly(c, k % 2 ? 'rgba(255,255,255,0.32)' : 'rgba(120,190,245,0.24)', [[x, y], [x + w, y + 8 - r() * 16], [x + w * 0.7, y + w * 0.8], [x - 6, y + w * 0.5]]);
      }
      c.strokeStyle = 'rgba(255,255,255,0.75)'; c.lineWidth = 1.6;
      for (k = 0; k < 5; k++) { x = r() * S; y = r() * S; c.beginPath(); c.moveTo(x, y); for (var q = 0; q < 3; q++) { x += (r() - 0.4) * 40; y += (r() - 0.4) * 40; c.lineTo(x, y); } c.stroke(); }
    });

    // --------------------------------------------------- paper and notices
    function paper(c, bg) { fill(c, bg || '#f6eedc', 0, 0, S, S); c.strokeStyle = 'rgba(90,60,30,0.35)'; c.lineWidth = 3; c.strokeRect(2, 2, S - 4, S - 4); }
    P('map', function (c) {
      paper(c, '#f4ecd2');
      fill(c, '#c8dca0', 8, 24, 112, 92); fill(c, '#e8e0f0', 34, 46, 56, 40); fill(c, '#f6f8ff', 40, 26, 44, 20);
      fill(c, '#7ac4e8', 28, 26, 5, 82); fill(c, '#c86a5a', 96, 40, 7, 52); disc(c, '#cfeaff', 108, 34, 9); disc(c, '#9ad8f8', 18, 66, 8);
      fill(c, '#1f7a44', 60, 58, 8, 8); fill(c, '#d8202e', 38, 56, 12, 14); fill(c, '#7a3ab8', 76, 56, 12, 14);
      for (var k = 0; k < 4; k++) fill(c, ['#f58fb4', '#93e6c4', '#7fc4f2', '#f8dc72'][k], 48 + (k % 2) * 18, 74 + (k >> 1) * 7, 14, 5);
      c.strokeStyle = '#8a5a3a'; c.lineWidth = 2; c.strokeRect(8, 24, 112, 92);
      text(c, 'YULETOWN, U.S.A.', 64, 13, 11, '#b01828'); disc(c, '#d8202e', 58, 104, 5); text(c, 'YOU ARE HERE', 64, 121, 8, '#5a3a2a');
      text(c, '(SORRY)', 86, 105, 7, '#d8202e');
    });
    P('naughty', function (c) {
      paper(c, '#f8efd6');
      text(c, 'NAUGHTY', 64, 13, 17, '#b01828');
      ['Harrow Main St.', 'Blackwater Docks', 'Cedar Pines Camp', 'The Delta Belle', 'Harrowshire Faire', 'Splash Kingdom', 'Kettle Falls Mill', 'Channel 6'].forEach(function (n, i) {
        text(c, n, 10, 31 + i * 11.4, 8.6, '#3a2a2a', 'normal', 'left');
        c.strokeStyle = '#1f9a4a'; c.lineWidth = 2; c.beginPath(); c.moveTo(106, 31 + i * 11.4); c.lineTo(110, 35 + i * 11.4); c.lineTo(118, 26 + i * 11.4); c.stroke();
      });
      text(c, 'checked it twice', 64, 121, 7.5, '#8a6a5a', 'italic');
    });
    P('union', function (c) {
      fill(c, '#b98a5a', 0, 0, S, S);
      var r = seeded(9);
      for (var k = 0; k < 90; k++) fill(c, 'rgba(80,50,20,0.25)', r() * S, r() * S, 2, 2);
      fill(c, '#1f7a44', 6, 5, 116, 20); text(c, 'ELVES UNITED LOCAL 1225', 64, 15, 7.6, '#ffe9b0');
      function note(x, y, w, h, bg, lines, col) {
        fill(c, 'rgba(0,0,0,0.25)', x + 2, y + 2, w, h); fill(c, bg, x, y, w, h); disc(c, '#d8202e', x + w / 2, y + 2, 2.6);
        lines.forEach(function (l, i) { text(c, l, x + w / 2, y + 11 + i * 8.4, 6.4, col || '#2a2a2a'); });
      }
      note(6, 31, 56, 42, '#fff6c8', ['WE DEMAND:', '1. SHORTS', '2. SHADE', '3. JUNE OFF']);
      note(68, 31, 54, 30, '#ffd0dc', ['BELLS ON', 'SHOES ARE', 'NOT PPE']);
      note(68, 67, 54, 28, '#c8f0ff', ['LOST: MY', 'WILL TO JINGLE']);
      note(6, 79, 56, 44, '#ffffff', ['TIPS JAR', 'FOR A FAN', '$4.12 SO FAR', '(thx Gary)']);
      note(68, 101, 54, 22, '#d8ffc8', ['STRIKE: 25/12', 'who is in?']);
    });
    P('poster_nut', function (c) {
      var g = c.createLinearGradient(0, 0, 0, S); g.addColorStop(0, '#2a1456'); g.addColorStop(1, '#8a1a4a');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      for (var k = 0; k < 18; k++) disc(c, 'rgba(255,240,200,0.8)', (k * 37) % S, (k * 53) % 70, 1.4);
      fill(c, '#d8202e', 48, 58, 32, 36); fill(c, '#f2d2b0', 50, 36, 28, 24); fill(c, '#141018', 46, 18, 36, 20);
      fill(c, '#ffffff', 52, 50, 24, 9); fill(c, '#141018', 55, 42, 5, 5); fill(c, '#141018', 68, 42, 5, 5);
      fill(c, '#ffd23a', 46, 34, 36, 4); fill(c, '#f5b92c', 61, 60, 6, 34);
      text(c, 'THE NUTCRACKER', 64, 9, 11, '#ffe9b0'); text(c, 'TONIGHT', 64, 104, 15, '#ffd23a'); text(c, 'and every night since 1987', 64, 119, 7, '#ffd0dc');
    });
    P('poster_heat', function (c) {
      fill(c, '#ffb03a', 0, 0, S, S); c.strokeStyle = '#b01828'; c.lineWidth = 6; c.strokeRect(3, 3, S - 6, S - 6);
      disc(c, '#ffe06a', 104, 26, 16); text(c, 'HEAT', 46, 24, 25, '#b01828'); text(c, 'ADVISORY', 64, 47, 16, '#b01828');
      text(c, 'ELVES MAY REMOVE', 64, 68, 9.4, '#3a1a1a'); text(c, 'ONE (1) HAT', 64, 84, 14, '#3a1a1a');
      text(c, 'Santa may not.', 64, 104, 9, '#7a2a1a', 'italic'); text(c, 'the management', 64, 116, 7, '#7a2a1a');
    });
    P('poster_snow', function (c) {
      paper(c, '#ffffff'); text(c, 'MISSING', 64, 18, 22, '#d8202e'); fill(c, '#dfe6fa', 26, 32, 76, 52); flake(c, 64, 58, 22, 3.4, '#8aa8e0');
      text(c, 'SNOW', 64, 95, 15, '#1b2a55'); text(c, 'last seen: 1987', 64, 109, 8, '#4a4a5a'); text(c, 'answers to nothing', 64, 119, 7.4, '#4a4a5a');
    });
    P('eotm', function (c) {
      fill(c, '#7a4a2a', 0, 0, S, S); text(c, 'ELF OF THE MONTH', 64, 9, 9.6, '#ffe9b0');
      ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'].forEach(function (m, i) {
        var x = 6 + (i % 4) * 30, y = 18 + Math.floor(i / 4) * 36;
        fill(c, i === 11 ? '#d8d0c0' : '#c8f0ff', x, y, 26, 24);
        if (i !== 11) { poly(c, '#1f9a4a', [[x + 6, y + 11], [x + 13, y + 1], [x + 20, y + 11]]); disc(c, '#e8d9b8', x + 13, y + 14, 6); fill(c, '#1f9a4a', x + 6, y + 19, 14, 5); }
        else text(c, '?', x + 13, y + 12, 16, '#8a7a6a');
        fill(c, '#f5d88a', x, y + 24, 26, 8); text(c, m, x + 13, y + 28.4, 7, '#4a2a1a');
      });
    });
    P('pigeon', function (c) {
      fill(c, '#8a5a34', 0, 0, S, S); var r = seeded(23);
      for (var j = 0; j < 6; j++) for (var i = 0; i < 6; i++) {
        var x = i * 21.3 + 2, y = j * 21.3 + 2; fill(c, '#4a2c18', x, y, 18, 18);
        var n = Math.floor(r() * 5);
        for (var k = 0; k < n; k++) { fill(c, ['#ffffff', '#ffd0dc', '#fff0b8', '#d0ecff'][k % 4], x + 2 + k * 3, y + 4 + r() * 4, 2.4, 13); }
        if (r() < 0.3) { fill(c, '#ffffff', x + 3, y + 7, 13, 9); fill(c, '#d8202e', x + 12, y + 8, 3, 3); }
      }
    });
    P('letters', function (c) {
      var r = seeded(31);
      for (var k = 0; k < 34; k++) {
        c.save(); c.translate(r() * S, r() * S); c.rotate((r() - 0.5) * 2.4);
        fill(c, 'rgba(0,0,0,0.18)', -14, -8, 30, 20); fill(c, ['#ffffff', '#fff0c8', '#ffd8e4', '#dff2ff', '#e8ffd8'][k % 5], -15, -10, 30, 20);
        c.strokeStyle = 'rgba(60,50,80,0.35)'; c.lineWidth = 1; c.beginPath(); c.moveTo(-15, -10); c.lineTo(0, 2); c.lineTo(15, -10); c.stroke();
        fill(c, ['#d8202e', '#1f9a4a', '#2450b0'][k % 3], 8, 3, 5, 5); c.restore();
      }
    });
    P('menu', function (c) {
      fill(c, '#20302a', 0, 0, S, S); c.strokeStyle = '#c88a4a'; c.lineWidth = 7; c.strokeRect(3, 3, S - 6, S - 6);
      text(c, "TODAY'S SPECIALS", 64, 17, 10, '#ffd489');
      [['TURKEY DINNER', '4.95'], ['TURKEY DINNER', '4.95'], ['PIE (CHERRY)', '1.50'], ['PIE (THE ROOF)', 'ask'], ['COCOA, ICED', '.75'], ['ICE', '3.00']].forEach(function (m, i) {
        text(c, m[0], 12, 34 + i * 14.5, 8.6, '#f4f0e6', 'normal', 'left'); text(c, m[1], 116, 34 + i * 14.5, 8.6, '#ff9a9a', 'normal', 'right');
      });
      text(c, 'please do not feed the elves', 64, 119, 6.6, '#9ac8a8', 'italic');
    });
    P('panel', function (c) {
      fill(c, '#4a5058', 0, 0, S, S); c.strokeStyle = 'rgba(0,0,0,0.5)'; c.lineWidth = 3; c.strokeRect(2, 2, S - 4, S - 4);
      for (var k = 0; k < 3; k++) {
        disc(c, '#e8ecf0', 24 + k * 40, 26, 15); c.strokeStyle = '#d8202e'; c.lineWidth = 2.6;
        c.beginPath(); c.moveTo(24 + k * 40, 26); c.lineTo(24 + k * 40 + Math.cos(-0.6 - k) * 12, 26 + Math.sin(-0.6 - k) * 12); c.stroke();
      }
      for (var j = 0; j < 3; j++) for (var i = 0; i < 8; i++) disc(c, ['#ff4a4a', '#4aff7a', '#ffd23a', '#2a3036', '#4ab4ff'][(i * 3 + j * 5) % 5], 13 + i * 14.6, 56 + j * 14, 4.6);
      fill(c, '#1a1e22', 10, 98, 108, 20); text(c, 'NORTH POLE  14F  OK', 64, 108, 8.4, '#7affc0');
    });
    P('world', function (c) {
      fill(c, '#12305a', 0, 0, S, S); c.strokeStyle = 'rgba(120,200,255,0.3)'; c.lineWidth = 1;
      for (var k = 1; k < 8; k++) { c.beginPath(); c.moveTo(k * 16, 0); c.lineTo(k * 16, S); c.moveTo(0, k * 16); c.lineTo(S, k * 16); c.stroke(); }
      [[[8, 30], [40, 24], [44, 42], [30, 56], [22, 52]], [[34, 62], [48, 66], [44, 100], [36, 96]], [[58, 30], [78, 24], [80, 42], [64, 48]],
       [[60, 52], [82, 50], [84, 78], [72, 96], [62, 74]], [[82, 22], [120, 26], [116, 52], [96, 60], [86, 44]], [[100, 80], [118, 78], [116, 94], [102, 94]]]
        .forEach(function (p) { poly(c, '#4ac88a', p); });
      c.strokeStyle = '#ff5a6a'; c.lineWidth = 2.4; c.setLineDash([5, 4]); c.beginPath(); c.moveTo(64, 8); c.quadraticCurveTo(110, 40, 74, 62); c.quadraticCurveTo(20, 70, 28, 40); c.stroke(); c.setLineDash([]);
      text(c, 'HE IS NOT ANYWHERE', 64, 119, 8.6, '#ffd23a');
    });
    // the drop behind the ballet: the Land of Sweets
    P('drop', function (c) {
      var g = c.createLinearGradient(0, 0, 0, S); g.addColorStop(0, '#5a2aa0'); g.addColorStop(0.6, '#f58fb4'); g.addColorStop(1, '#ffe0a0');
      c.fillStyle = g; c.fillRect(0, 0, S, S); disc(c, 'rgba(255,246,214,0.9)', 96, 26, 13);
      for (var k = 0; k < 20; k++) disc(c, 'rgba(255,255,255,0.8)', (k * 41) % S, (k * 29) % 60, 1.6);
      poly(c, '#d0f4ff', [[0, 86], [24, 50], [46, 86]]); poly(c, '#ffffff', [[14, 66], [24, 50], [33, 66], [24, 62]]);
      poly(c, '#ffd0e4', [[36, 90], [66, 40], [98, 90]]); poly(c, '#ffffff', [[54, 60], [66, 40], [79, 60], [66, 55]]);
      fill(c, '#f8f5f0', 86, 62, 8, 34); fill(c, '#f8f5f0', 104, 56, 9, 40); poly(c, '#d8202e', [[82, 62], [90, 44], [98, 62]]); poly(c, '#1f9a4a', [[99, 56], [108.5, 36], [118, 56]]); fill(c, '#f8f5f0', 86, 74, 27, 24);
      fill(c, '#93e6c4', 0, 96, S, 32); for (k = 0; k < 8; k++) disc(c, ['#ff5a6a', '#ffd23a', '#7a5ae0', '#4ab4ff'][k % 4], k * 17 + 6, 100 + (k % 3) * 9, 6);
    });
    // faces: the nutcracker's, a snowman's, the clock's
    P('nutface', function (c) {
      fill(c, '#f0c8a0', 0, 0, S, S);
      disc(c, '#ffffff', 40, 44, 14); disc(c, '#ffffff', 88, 44, 14); disc(c, '#1a4aa0', 42, 46, 8); disc(c, '#1a4aa0', 86, 46, 8); disc(c, '#0a0a14', 42, 46, 4); disc(c, '#0a0a14', 86, 46, 4);
      c.strokeStyle = '#1c1218'; c.lineWidth = 7; c.beginPath(); c.moveTo(22, 28); c.lineTo(54, 24); c.moveTo(106, 28); c.lineTo(74, 24); c.stroke();
      disc(c, 'rgba(230,80,90,0.55)', 20, 72, 12); disc(c, 'rgba(230,80,90,0.55)', 108, 72, 12); fill(c, '#e0a878', 57, 46, 14, 26);
      c.fillStyle = '#1c1218'; c.beginPath(); c.moveTo(64, 78); c.quadraticCurveTo(36, 72, 18, 92); c.quadraticCurveTo(42, 102, 64, 90); c.quadraticCurveTo(86, 102, 110, 92); c.quadraticCurveTo(92, 72, 64, 78); c.fill();
      fill(c, '#ffffff', 34, 104, 60, 16); for (var k = 0; k < 6; k++) fill(c, '#6a5a5a', 34 + k * 10, 104, 1.6, 16); fill(c, '#1c1218', 34, 111, 60, 2);
    });
    P('snowface', function (c) {
      disc(c, '#16161c', 42, 44, 9); disc(c, '#16161c', 86, 44, 9); disc(c, 'rgba(255,255,255,0.8)', 39, 41, 3); disc(c, 'rgba(255,255,255,0.8)', 83, 41, 3);
      poly(c, '#ff8a2a', [[56, 56], [72, 56], [66, 78], [62, 78]]);
      [[30, 80], [40, 92], [54, 99], [70, 100], [86, 94], [97, 82]].forEach(function (p) { disc(c, '#16161c', p[0], p[1], 5); });
      disc(c, 'rgba(255,90,120,0.4)', 22, 66, 10); disc(c, 'rgba(255,90,120,0.4)', 106, 66, 10);
    });
    P('clock', function (c) {
      disc(c, '#fbf7ea', 64, 64, 60); c.strokeStyle = '#d8202e'; c.lineWidth = 8; c.beginPath(); c.arc(64, 64, 58, 0, Math.PI * 2); c.stroke();
      for (var k = 0; k < 12; k++) {
        var a = k / 12 * Math.PI * 2 - Math.PI / 2;
        text(c, k ? String(25) : '25', 64 + Math.cos(a) * 43, 64 + Math.sin(a) * 43, 13, k % 3 ? '#1f7a44' : '#b01828');
      }
    });
    // plywood reindeer, cut out with a jigsaw: only the deer is there
    function deer(c, coat, half) {
      c.save();
      c.fillStyle = coat; c.strokeStyle = '#3a2414'; c.lineWidth = 2.6; c.lineJoin = 'round';
      function shape(pts) { c.beginPath(); pts.forEach(function (p, i) { c[i ? 'lineTo' : 'moveTo'](p[0], p[1]); }); c.closePath(); c.fill(); c.stroke(); }
      c.strokeStyle = '#7a4a22'; c.lineWidth = 4.4; c.lineCap = 'round';
      [[[92, 34], [96, 18], [90, 6]], [[96, 18], [106, 10]], [[95, 24], [84, 14]], [[98, 34], [108, 20], [120, 14]], [[106, 23], [104, 8]]].forEach(function (l) {
        c.beginPath(); l.forEach(function (p, i) { c[i ? 'lineTo' : 'moveTo'](p[0], p[1]); }); c.stroke();
      });
      c.strokeStyle = '#3a2414'; c.lineWidth = 2.6;
      shape([[20, 58], [34, 52], [66, 54], [80, 46], [86, 34], [98, 32], [112, 42], [124, 50], [122, 57], [106, 57], [98, 60], [90, 76], [84, 86],
             [104, 92], [112, 108], [104, 110], [94, 100], [76, 94], [58, 88], [40, 90], [30, 100], [14, 116], [7, 110], [18, 94], [20, 80], [12, 70], [10, 60]]);
      shape([[80, 88], [98, 104], [92, 118], [85, 114], [87, 106], [70, 94]]); shape([[34, 88], [28, 108], [38, 122], [31, 125], [18, 108], [22, 86]]);
      if (half) { c.globalCompositeOperation = 'source-atop'; fill(c, '#d8b98a', 0, 0, 62, S); c.globalCompositeOperation = 'source-over'; }
      else {
        c.globalCompositeOperation = 'source-atop'; c.fillStyle = 'rgba(255,240,215,0.7)'; c.beginPath(); c.ellipse(56, 88, 32, 10, 0, 0, Math.PI * 2); c.fill();
        c.globalCompositeOperation = 'source-over'; fill(c, '#d8202e', 78, 58, 6, 26); fill(c, '#ffd23a', 78, 76, 7, 7);
      }
      disc(c, '#141018', 101, 43, 2.8); disc(c, '#2a1810', 122, 52, 4); c.restore();
    }
    function redDeer(c) { deer(c, '#a8642e', false); disc(c, '#ff2a3a', 121, 51, 8); disc(c, 'rgba(255,220,200,0.9)', 118, 48, 2.6); }
    function flipped(fn) { return function (c) { c.save(); c.translate(S, 0); c.scale(-1, 1); fn(c); c.restore(); }; }
    P('deer', function (c) { deer(c, '#a8642e', false); });
    P('deer_red', redDeer);
    // (and as seen from behind the board)
    P('deer_l', flipped(function (c) { deer(c, '#a8642e', false); }));
    P('deer_red_l', flipped(redDeer));
    P('deer_half', function (c) { deer(c, '#a8642e', true); });
    // costumes on a rail, seen from the front
    P('rail', function (c) {
      var cols = [['#1f9a4a', '#d8202e'], ['#d8202e', '#f8f5f0'], ['#1f9a4a', '#f5b92c'], ['#8a5a34', '#f3e6cc'], ['#d8202e', '#1f9a4a'], ['#2450b0', '#f5b92c']];
      cols.forEach(function (k, i) {
        var x = i * 21.3 + 1; fill(c, k[0], x, 16, 19, 74); fill(c, k[1], x, 50, 19, 7); fill(c, k[1], x, 84, 19, 6); fill(c, k[0], x + 2, 90, 6, 30); fill(c, k[0], x + 11, 90, 6, 30);
        c.strokeStyle = '#c8ccd4'; c.lineWidth = 2; c.beginPath(); c.moveTo(x + 9, 16); c.lineTo(x + 9, 4); c.stroke();
        fill(c, 'rgba(0,0,0,0.16)', x + 16, 16, 3, 74);
      });
    });
    // safe-deposit boxes, one of them open and empty
    P('boxes', function (c) {
      fill(c, '#5a6470', 0, 0, S, S);
      for (var j = 0; j < 5; j++) for (var i = 0; i < 4; i++) {
        var x = i * 32 + 2, y = j * 25.6 + 2, open = i === 2 && j === 3;
        fill(c, open ? '#1c2026' : ((i + j) % 2 ? '#c8ccd6' : '#b4bac6'), x, y, 28, 21.6);
        if (open) { fill(c, '#e8ecf2', x - 2, y, 4, 21.6); continue; }
        fill(c, 'rgba(255,255,255,0.5)', x, y, 28, 2); fill(c, 'rgba(0,0,0,0.25)', x, y + 19.6, 28, 2);
        disc(c, '#f5b92c', x + 20, y + 11, 3.4); disc(c, '#3a2a10', x + 20, y + 11, 1.2); fill(c, '#d8202e', x + 4, y + 7, 9, 7); fill(c, '#ffffff', x + 7.6, y + 7, 1.8, 7);
      }
    });
    // the Workshop's pegboard: saws, hammers, doll's arms, wheels, eyes by the dozen
    P('tools', function (c) {
      fill(c, '#d8b27a', 0, 0, S, S);
      for (var j = 0; j < 12; j++) for (var i = 0; i < 12; i++) disc(c, 'rgba(90,55,20,0.45)', i * 11 + 4, j * 11 + 4, 1.1);
      fill(c, '#8a4a2a', 10, 12, 6, 34); fill(c, '#5a626c', 4, 8, 18, 9); fill(c, '#8a4a2a', 32, 8, 12, 12); poly(c, '#c8ced8', [[34, 20], [42, 20], [47, 58], [30, 58]]);
      fill(c, '#d8202e', 58, 10, 7, 22); fill(c, '#c8ced8', 60, 32, 3, 20); fill(c, '#1f9a4a', 72, 10, 7, 22); fill(c, '#c8ced8', 74, 32, 3, 24);
      [[98, 20, '#26222c'], [114, 20, '#26222c'], [98, 38, '#d8202e'], [114, 38, '#2450b0']].forEach(function (w) { disc(c, w[2], w[0], w[1], 7.4); disc(c, '#f5d88a', w[0], w[1], 2.8); });
      for (i = 0; i < 6; i++) { disc(c, '#ffffff', 12 + i * 13, 74, 5.2); disc(c, ['#2450b0', '#1f9a4a', '#8a4a2a'][i % 3], 12 + i * 13, 75, 2.8); disc(c, '#101018', 12 + i * 13, 75, 1.3); }
      for (i = 0; i < 3; i++) { fill(c, '#f0c8a0', 94 + i * 11, 56, 6, 24); disc(c, '#f0c8a0', 97 + i * 11, 82, 4.4); }
      fill(c, '#8a5a34', 4, 92, 120, 5); ['#d8202e', '#f5b92c', '#1f9a4a', '#7fc4f2', '#f58fb4', '#7a3ab8', '#f8f5f0'].forEach(function (k, n) { fill(c, k, 8 + n * 17, 100, 12, 18); fill(c, '#c8ced8', 7 + n * 17, 97, 14, 4); });
    });
    P('brickart', function (c) {
      // the first ten metres of the utilidor: hills, a sun in a Santa hat, elves
      var g = c.createLinearGradient(0, 0, 0, S); g.addColorStop(0, '#8adcff'); g.addColorStop(1, '#e8fbff'); c.fillStyle = g; c.fillRect(0, 0, S, S);
      disc(c, '#ffd23a', 98, 32, 17); poly(c, '#d8202e', [[84, 20], [106, 2], [112, 22]]); disc(c, '#ffffff', 106, 3, 5);
      c.fillStyle = '#ffffff'; c.beginPath(); c.arc(28, 116, 40, Math.PI, 0); c.fill(); c.fillStyle = '#dff6ff'; c.beginPath(); c.arc(92, 122, 46, Math.PI, 0); c.fill();
      [18, 48, 82, 108].forEach(function (x, i) { poly(c, '#1f9a4a', [[x, 84], [x + 7, 68], [x + 14, 84]]); disc(c, '#e8d9b8', x + 7, 88, 6); fill(c, i % 2 ? '#d8202e' : '#1f9a4a', x + 1, 94, 12, 14); });
      text(c, 'SMILE!', 38, 24, 15, '#d8202e');
    });
    P('carpet', function (c) {
      fill(c, '#7a1a2a', 0, 0, S, S);
      for (var j = 0; j < 4; j++) for (var i = 0; i < 4; i++) { var x = i * 32 + 16, y = j * 32 + 16; poly(c, (i + j) % 2 ? '#f5b92c' : '#1f7a44', [[x, y - 11], [x + 11, y], [x, y + 11], [x - 11, y]]); disc(c, '#7a1a2a', x, y, 4); }
    });
    // the coaster's rails and ties, nothing between them
    P('track', function (c) {
      for (var k = 0; k < 4; k++) fill(c, '#d8202e', 8, k * 32 + 10, S - 16, 10);
      fill(c, '#f8f5f0', 6, 0, 16, S); fill(c, '#f8f5f0', S - 22, 0, 16, S); fill(c, '#b8b0c8', 6, 0, 4, S); fill(c, '#b8b0c8', S - 22, 0, 4, S);
    });
    P('lattice', function (c) {
      fill(c, '#c4183a', 0, 0, S, S); c.strokeStyle = '#e0a452'; c.lineWidth = 12;
      for (var k = -S; k < S * 2; k += 32) { c.beginPath(); c.moveTo(k, 0); c.lineTo(k + S, S); c.moveTo(k, S); c.lineTo(k + S, 0); c.stroke(); }
    });
  })();

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) (function () {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point, rgb = Rigs.rgb;
    var hash = Rigs.hash, wander = Rigs.wander, clamp = Rigs.clamp, approach = Rigs.approach, turnTo = Rigs.approachAngle;
    var RED = '#d8202e', RED_DK = '#9c1622', GREEN = '#1f9a4a', GREEN_DK = '#14663a', WHITE = '#f8f5f0', GOLD = '#f5b92c';
    var SNOW = '#f3f5ff', SKYB = '#7fc4f2', PINK = '#f58fb4', PINE = '#1d7040', PINE_HI = '#2a8a50', TIMBER = '#5c3524';
    var BULBS = ['#ff3b3b', '#3aff6e', '#ffd23a', '#4aa8ff', '#ff7adf'];
    var TOYS = [RED, GOLD, GREEN, SKYB, PINK, '#7a3ab8', '#ff8a3a'];
    var LURE = 16;                      // how long the server says the sleigh is out

    function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
    function eyeNear(ctx, p, d) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[1] - p[1], v.eye[2] - p[2]) < d);
    }
    /* Whoever is nearest to ``p`` within ``d``: a point, or null. */
    function closest(ctx, p, d) {
      var list = ctx.players ? ctx.players() : [], best = null;
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos, l = q ? Math.hypot(q[0] - p[0], q[2] - p[2]) : 1e9;
        if (l < d) { d = l; best = q; }
      }
      return best;
    }
    /* A lamp the size of a sweet, straight into the batch: there are a
       thousand of them, and none of them turns. */
    function bulb(pen, x, y, z, s, colour, a) {
      pen.r.pushRaw('box', x, y, z, 0, 0, 0, s, s, s, rgb(colour), a === undefined ? 1 : a, 0, 2, 0, null, false);
      pen.count++;
    }
    function puff(pen, x, y, z, s, colour, a) {
      pen.r.pushRaw('sph', x, y, z, 0, 0, 0, s, s, s, rgb(colour), a, 0, 0, 0, null, false);
      pen.count++;
    }
    function person(pen, f, o) { return global.LastLightFolk ? global.LastLightFolk.person(pen, f, o) : null; }

    /* A kind that need not be drawn from further off than ``far``: what is
       indoors, or too small to see across the park. */
    function within(far, make) {
      return function (spec, ctx) {
        var rig = make(spec, ctx), draw = rig && rig.draw;
        if (rig) rig.draw = function (pen, t, c) { if (pen.away(rig.at || spec.p) < far + (rig.radius || 40) * 0.5) draw.call(rig, pen, t, c); };
        return rig;
      };
    }

    /* A line through points, measured: at(s) is [x, y, z, yaw, pitch]. */
    function Line(pts, closed) {
      var n = pts.length, cum = [0], i;
      for (i = 1; i < n + (closed ? 1 : 0); i++) {
        var a = pts[i - 1], b = pts[i % n];
        cum.push(cum[i - 1] + Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]));
      }
      this.pts = pts; this.cum = cum; this.length = cum[cum.length - 1]; this.closed = closed; this.k = 0;
    }
    Line.prototype.where = function (s) {
      var L = this.length, c = this.cum, n = this.pts.length;
      if (this.closed) s = ((s % L) + L) % L; else s = clamp(s, 0, L - 1e-3);
      var lo = 0, hi = c.length - 2;
      while (lo < hi) { var m = (lo + hi + 1) >> 1; if (c[m] <= s) lo = m; else hi = m - 1; }
      var a = this.pts[lo], b = this.pts[(lo + 1) % n], u = (s - c[lo]) / Math.max(1e-6, c[lo + 1] - c[lo]);
      return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
    };
    /* The frame of something ``len`` long riding the line at ``s``. */
    Line.prototype.ride = function (s, len, up) {
      var a = this.where(s - len / 2), b = this.where(s + len / 2);
      var dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
      var f = { p: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2],
                r: Rigs.rot(-Math.atan2(dy, Math.hypot(dx, dz)), Math.atan2(dx, dz), 0), s: 1 };
      return up ? child(f, [0, up, 0], 0, 0, 0) : f;
    };

    // ------------------------------------------------------------ the sleigh
    /* A plywood reindeer: the same picture on both sides of a board. */
    function plydeer(pen, f, size, red) {
      var h = size;
      pen.part(f, 'box', [-0.12, h * 0.5, 0], [h, h, 0.05], WHITE, { ry: -Math.PI / 2, a: -1, dec: red ? 'yule_deer_red' : 'yule_deer' });
      pen.part(f, 'box', [0.12, h * 0.5, 0], [h, h, 0.05], WHITE, { ry: Math.PI / 2, a: -1, dec: red ? 'yule_deer_red_l' : 'yule_deer_l' });
    }
    /* The Santa in the sleigh is a machine too: he waves, and nods. */
    function clockworkSanta(pen, f, t, wild) {
      pen.part(f, 'box', [0, 2.0, 0], [4.4, 4.2, 3.4], RED);
      pen.part(f, 'box', [0, 0.9, 0], [4.7, 0.9, 3.7], '#1c1a22');
      pen.part(f, 'box', [0, 0.9, 1.9], [1.1, 1.1, 0.2], GOLD, { m: 'metal' });
      pen.part(f, 'box', [0, 2.6, 1.74], [0.9, 3.0, 0.1], WHITE);
      var h = child(f, [0, 4.2, 0], Math.sin(t * (wild ? 7 : 1.3)) * 0.12, Math.sin(t * 0.6) * 0.3, 0);
      pen.part(h, 'box', [0, 1.3, 0], [2.6, 2.6, 2.5], '#e8d9b8');
      pen.part(h, 'box', [0, 0.5, 0.7], [2.9, 2.2, 1.6], WHITE);
      pen.part(h, 'box', [0, 2.7, 0], [3.0, 0.8, 2.9], WHITE);
      pen.part(h, 'box', [0, 3.6, -0.1], [2.4, 1.4, 2.3], RED);
      pen.part(h, 'box', [0.5, 4.5, -0.3], [1.5, 1.0, 1.4], RED);
      pen.part(h, 'box', [1.2, 4.6, -0.6], [0.8, 0.8, 0.8], WHITE);
      for (var s = -1; s <= 1; s += 2) {
        var up = wild ? -2.5 + Math.sin(t * 9 + s) * 0.35 : (s > 0 ? -2.3 + Math.sin(t * 2.6) * 0.3 : -0.7);
        var arm = child(f, [s * 2.6, 3.4, 0], up, 0, s * 0.25);
        pen.part(arm, 'box', [0, -1.4, 0], [1.3, 3.0, 1.4], RED);
        pen.part(arm, 'box', [0, -3.0, 0], [1.6, 0.6, 1.7], WHITE);
        pen.part(arm, 'box', [0, -3.7, 0], [1.2, 1.0, 1.2], '#1c1a22');
      }
    }

    /* The sleigh and nine plywood reindeer: they stand on the roof, rocking a
       little on their springs, until the lever goes over; then they rear up,
       dive off it, go round over the square and climb home the back way. */
    Rigs.register('yule_sleigh', function (spec) {
      var line = new Line(spec.trip_path, false), L = line.length, lever = spec.lever_p;
      var st = { lure: -100, dir: spec.p };
      var TEAM = [[9.5, 1], [9.5, -1], [17, 1], [17, -1], [24.5, 1], [24.5, -1], [32, 1], [32, -1], [40, 0]];
      function along(t) {
        var u = t - st.lure;
        if (u < 0 || u > LURE) return { s: 0, go: 0, rear: 0, v: 0 };
        var rear = u < 1.7 ? Math.sin(clamp(u / 1.7, 0, 1) * Math.PI) : 0;
        var k = clamp((u - 1.4) / (LURE - 2.2), 0, 1);
        var e = k < 0.12 ? k * k / 0.24 : (k > 0.88 ? 0.88 - 0 + (1 - Math.pow((1 - k) / 0.12, 2)) * 0.06 : 0.06 + (k - 0.12) / 0.76 * 0.82);
        return { s: L * clamp(e / 0.94, 0, 1), go: k > 0 && k < 1 ? 1 : 0, rear: rear, v: k > 0 && k < 1 ? 1 : 0 };
      }
      function place(s, len) { return line.ride(s > L ? s - L : s, len, 0); }
      return {
        radius: spec.radius || 170,
        event: function (kind) { if (kind === 'lure') st.lure = Rigs.clock(); },
        draw: function (pen, t) {
          var m = along(t), run = m.go, gallop = t * (run ? 11 : 1.5);
          // the lever: over, while they are out
          var pull = t - st.lure < LURE ? Math.min(1, (t - st.lure) * 5) : 0;
          var lf = child(frame(lever, Math.PI), [0, -0.2, 0], -0.55 + pull * 1.1, 0, 0);
          pen.part(lf, 'box', [0, 1.4, 0], [0.4, 2.8, 0.4], '#c8ccd4', { m: 'metal' });
          pen.part(lf, 'sph', [0, 3.0, 0], [1.1, 1.1, 1.1], pull ? '#3aff6e' : '#ff3a4e', { m: 'neon' });
          // the sleigh itself
          var f = child(place(m.s, 9), [0, 0.2, 0], -m.rear * 0.22 + Math.sin(gallop * 0.5) * (run ? 0.03 : 0.006), 0, run ? Math.sin(t * 5) * 0.03 : 0);
          [-1, 1].forEach(function (s) {
            pen.part(f, 'box', [s * 2.6, 0.5, 0.6], [0.5, 0.5, 15], GOLD, { m: 'metal' });
            pen.part(f, 'box', [s * 2.6, 1.5, 7.9], [0.5, 2.4, 0.5], GOLD, { m: 'metal', rx: 0.5 });
            pen.part(f, 'box', [s * 2.6, 1.5, -4.0], [0.4, 1.8, 0.4], GOLD, { m: 'metal' });
            pen.part(f, 'box', [s * 2.6, 1.5, 3.0], [0.4, 1.8, 0.4], GOLD, { m: 'metal' });
            pen.part(f, 'box', [s * 3.3, 4.2, -1.0], [0.5, 3.6, 11.0], RED);
            pen.part(f, 'box', [s * 3.3, 6.2, -1.6], [0.7, 0.5, 11.6], GOLD, { m: 'metal' });
            pen.part(f, 'box', [s * 3.32, 4.4, -0.8], [0.52, 1.2, 8.0], WHITE);
          });
          pen.part(f, 'box', [0, 2.7, -0.6], [6.6, 0.7, 12.0], RED_DK);
          pen.part(f, 'box', [0, 4.6, 4.8], [6.6, 3.0, 0.6], RED, { rx: 0.35 });
          pen.part(f, 'box', [0, 5.4, -6.4], [6.8, 5.6, 0.7], RED, { rx: -0.18 });
          pen.part(f, 'box', [0, 3.6, -0.2], [6.0, 1.4, 2.6], RED_DK);
          // the sack, and what is coming out of it
          pen.part(f, 'box', [0, 5.8, -3.9], [5.4, 5.6, 4.2], '#8a5a34');
          pen.part(f, 'box', [-1.2, 8.9, -3.7], [2.2, 1.8, 2.2], SKYB, { rz: 0.2, ry: 0.4 });
          pen.part(f, 'box', [1.3, 9.0, -4.0], [2.0, 2.2, 2.0], GREEN, { rz: -0.25, dec: 'yule_wrap_stripe', dw: 1 });
          pen.part(f, 'box', [0.2, 9.3, -2.8], [1.6, 1.6, 1.6], GOLD, { ry: 0.7 });
          clockworkSanta(pen, child(f, [0, 3.4, 1.2], 0, 0, 0), t, run || m.rear > 0);
          // the team, on their poles
          var last = [point(f, [-2.4, 4.6, 5.2]), point(f, [2.4, 4.6, 5.2])];
          for (var i = 0; i < TEAM.length; i++) {
            var d = TEAM[i][0], side = TEAM[i][1], ph = gallop + i * 1.1;
            var g = place(m.s + d, 4);
            var hop = run ? Math.abs(Math.sin(ph)) * 1.0 : Math.sin(ph) * 0.12;
            var df = child(g, [side * 2.3, 0.6 + hop, 0], -m.rear * (0.75 + (i % 3) * 0.08) + (run ? Math.sin(ph) * 0.2 : Math.sin(ph) * 0.03), 0, 0);
            pen.rod(point(g, [side * 2.3, -0.4, 0]), point(df, [0, 3.0, 0.4]), 0.32, GOLD, { m: 'metal' });
            plydeer(pen, df, side ? 7.0 : 7.8, !side);
            if (!side) {
              var nose = point(df, [0, 7.8 * 0.6, 7.8 * 0.44]);
              puff(pen, nose[0], nose[1], nose[2], 1.7 + Math.sin(t * 4) * 0.3, '#ff2a3a', 0.35);
            }
            // the reins, deer to deer
            var bit = point(df, [0, 4.0, 0.6]);
            if (side) { pen.rod(last[side < 0 ? 0 : 1], bit, 0.14, RED_DK); last[side < 0 ? 0 : 1] = bit; }
            else { pen.rod(last[0], bit, 0.14, RED_DK); pen.rod(last[1], bit, 0.14, RED_DK); }
          }
          if (run) {
            // what it leaves behind it: a wake of stars, coming down like snow
            for (var k = 0; k < 40; k++) {
              var w = line.where(Math.max(0, m.s - 6 - k * 2.1)), a = k / 40, fall = a * a * 11;
              bulb(pen, w[0] + Math.sin(k * 2.4 + t) * (1 + a * 3), w[1] - fall + 3, w[2] + Math.cos(k * 1.9 + t) * (1 + a * 3), 0.55 * (1 - a) + 0.12,
                   BULBS[k % 5], 1 - a * 0.8);
            }
          }
        }
      };
    });

    // -------------------------------------------------------- Old Tannenbob
    /* The tree in the square, who is a person of a kind: he turns to see who
       is about, his eyes follow them, he sings a line now and then, and when
       the dead come he does not care for it at all. */
    Rigs.register('yule_tree', function (spec) {
      var p = spec.p, st = { yaw: spec.yaw || 0, look: [0, 0], sing: 0, next: 12, scare: 0, glad: -100, blink: 0 };
      var TIERS = [[27, 5.2], [23, 5.0], [19, 4.8], [15, 4.6], [11, 4.4], [7, 4.2]];
      return {
        radius: 70,
        event: function (kind) {
          if (kind === 'wave') st.scareAt = Rigs.clock();
          if (kind === 'cleared') st.glad = Rigs.clock();
        },
        update: function (dt, t, ctx) {
          var who = closest(ctx, p, 60);
          var want = who ? Math.atan2(who[0] - p[0], who[2] - p[2]) : (spec.yaw || 0) + Math.sin(t * 0.13) * 0.9;
          st.yaw = turnTo(st.yaw, want, who ? 0.9 : 0.5, dt);
          st.near = approach(st.near || 0, who ? 1 : 0, 2, dt);
          st.scare = approach(st.scare, t - (st.scareAt || -100) < 7 ? 1 : 0, 3, dt);
          if (t % 46 < dt * 2 + 0.05 && st.sang !== Math.floor(t / 46)) {
            st.sang = Math.floor(t / 46); st.sing = t;
            if (ctx.sound && eyeNear(ctx, p, 90)) ctx.sound('ll_yuletown_carol', p, 1.0);
          }
        },
        draw: function (pen, t) {
          var singing = t - st.sing < 2.9, sway = Math.sin(t * (t - st.glad < 10 ? 4 : 0.8)) * (t - st.glad < 10 ? 0.06 : 0.018);
          var F = child(frame(p, st.yaw), [st.scare * Math.sin(t * 31) * 0.12, 0, 0], 0, 0, sway), y = 0;
          for (var k = 0; k < TIERS.length; k++) {
            var w = TIERS[k][0], h = TIERS[k][1], f = child(F, [0, y, 0], 0, k % 2 ? Math.PI / 4 : 0, Math.sin(t * 1.1 + k) * 0.012 * k);
            pen.part(f, 'box', [0, h * 0.34, 0], [w * (k % 2 ? 0.86 : 1), h * 0.68, w * (k % 2 ? 0.86 : 1)], k % 2 ? PINE : PINE_HI);
            pen.part(f, 'box', [0, h * 0.8, 0], [w * 0.7, h * 0.42, w * 0.7], PINE);
            pen.part(f, 'box', [0, h * 0.7, 0], [w * (k % 2 ? 0.8 : 0.93), 0.4, w * (k % 2 ? 0.8 : 0.93)], SNOW);
            // baubles at the corners and the middles
            for (var c = 0; c < 8; c++) {
              var a = c / 8 * TAU + Math.PI / 4, r = w * (c % 2 ? 0.5 : 0.64) * (k % 2 ? 0.86 : 1);
              if (c % 2 === 0 || pen.near) pen.part(f, 'sph', [Math.sin(a) * r, 0.1, Math.cos(a) * r], [1.7, 1.7, 1.7], TOYS[(c + k * 3) % 7], { m: 'metal' });
            }
            y += h * 0.92;
          }
          // the lights: three garlands winding up him, running
          for (var g = 0; g < 120; g++) {
            var u = g / 120, ga = u * TAU * 5, gr = 15.2 * (1 - u) + 1.6, q = point(F, [Math.sin(ga) * gr, 1.4 + u * (y - 1.6), Math.cos(ga) * gr]);
            var on = (g + Math.floor(t * 5)) % 4;
            bulb(pen, q[0], q[1], q[2], on ? 0.42 : 0.7, BULBS[(g >> 2) % 5], on ? 0.85 : 0.999);
          }
          // the star
          var s = child(F, [0, y + 1.6, 0], 0, t * 0.8, 0);
          pen.part(s, 'box', [0, 0, 0], [3.4, 3.4, 0.9], '#ffd84a', { m: 'neon', rz: Math.PI / 4 });
          pen.part(s, 'box', [0, 0, 0], [3.4, 3.4, 0.8], '#ffe88a', { m: 'neon' });
          // the face, on his third tier: eyes, brows, a nose like a doorknob, a mouth
          var face = child(F, [0, 6.6, 11.7], -0.1, 0, 0), wide = 1 + st.scare * 0.35, bl = (t % 5.3) < 0.14 ? 0.1 : 1;
          for (var e = -1; e <= 1; e += 2) {
            pen.part(face, 'box', [e * 3.0, 2.6, 0.2], [3.2, 3.2 * bl * wide, 0.8], WHITE);
            pen.part(face, 'box', [e * 3.0 + Math.sin(t * 0.7) * 0.4 * (1 - (st.near || 0)), 2.4, 0.64], [1.3, 1.5 * bl, 0.3], '#1a1420');
            pen.part(face, 'box', [e * 3.1, 4.9 + st.scare * 0.9 + (singing ? 0.5 : 0), 0.3], [3.6, 0.8, 1.2], SNOW, { rz: e * (0.18 - st.scare * 0.55) });
          }
          pen.part(face, 'box', [0, 0.6, 1.1], [1.9, 1.7, 2.0], RED, { m: 'metal' });
          var open = singing ? 0.5 + Math.abs(Math.sin(t * 9.5)) * 1.6 : (st.scare > 0.2 ? 1.8 : 0.35);
          pen.part(face, 'box', [0, -2.2, 0.3], [5.4 - st.scare * 1.6, 0.7 + open, 0.8], '#3a1420');
          pen.part(face, 'box', [0, -1.7 + open * 0.3, 0.5], [4.6 - st.scare * 1.6, 0.5, 0.8], WHITE);
          pen.part(face, 'box', [0, -3.0 - open, 0.4], [6.4, 0.9, 1.4], PINE_HI);
        }
      };
    });

    // ------------------------------------------------------ the toy train
    Rigs.register('yule_train', within(300, function (spec) {
      var line = new Line(spec.loop_path, true), st = { heard: -1 }, V = 8.5;
      return {
        radius: spec.radius || 90,
        update: function (dt, t, ctx) {
          var k = Math.floor(t / 23);
          if (k !== st.heard) { st.heard = k; var w = line.where(t * V); if (ctx.sound && eyeNear(ctx, w, 60)) ctx.sound('ll_yuletown_toot', w, 0.7); }
        },
        draw: function (pen, t) {
          var s = t * V;
          for (var c = 0; c < 6; c++) {
            var f = line.ride(s - c * 5.0 - (c ? 0.6 : 0), 2.4, 0.1);
            if (pen.away(f.p) > 230) continue;
            pen.part(f, 'box', [0, 0.45, 0], [1.9, 0.5, 4.2], '#26222c');
            for (var w2 = -1; w2 <= 1; w2 += 2) for (var x = -1; x <= 1; x += 2) {
              pen.part(f, 'cyl', [x * 0.95, 0.42, w2 * 1.3], [0.84, 0.25, 0.84], c ? GOLD : RED, { rz: Math.PI / 2 });
            }
            if (!c) {
              pen.part(f, 'cyl', [0, 1.55, 0.7], [1.7, 2.6, 1.7], GREEN, { rx: Math.PI / 2 });
              pen.part(f, 'box', [0, 1.9, -1.3], [2.1, 2.4, 1.6], RED);
              pen.part(f, 'box', [0, 3.2, -1.3], [2.5, 0.3, 2.1], GOLD);
              pen.part(f, 'cyl', [0, 2.8, 1.4], [0.6, 1.2, 0.6], '#26222c');
              pen.part(f, 'cyl', [0, 3.4, 1.4], [0.95, 0.35, 0.95], GOLD);
              pen.part(f, 'sph', [0, 1.55, 2.1], [0.9, 0.9, 0.5], '#ffe9b0', { m: 'neon' });
              var st2 = point(f, [0, 3.6, 1.4]);
              for (var q = 0; q < 6; q++) {
                var u = (t * 0.8 + q / 6) % 1, b = line.where(s - u * V * 1.2 + 1);
                puff(pen, b[0], st2[1] + u * 3.4, b[2], 0.5 + u * 1.6, WHITE, 0.6 * (1 - u));
              }
            } else {
              pen.part(f, 'box', [0, 1.1, 0], [2.0, 0.9, 4.0], TOYS[(c * 2) % 7]);
              for (var g = -1; g <= 1; g++) pen.part(f, 'box', [(g % 2) * 0.2, 2.0 + (g ? 0 : 0.2), g * 1.2], [1.2, 1.1 + (g ? 0 : 0.5), 1.0], TOYS[(c + g * 2 + 7) % 7], { ry: g * 0.3 });
            }
          }
        }
      };
    }));

    // --------------------------------------------------- the nutcrackers
    /* Their heads: they turn to watch the nearest of you, all the way to the
       door, and the jaw comes down when you are close. */
    Rigs.register('yule_nutheads', within(260, function (spec) {
      var pts = spec.points, base = spec.yaw || 0, st = pts.map(function () { return { yaw: 0, jaw: 0, clack: 0 }; });
      return {
        radius: 40,
        update: function (dt, t, ctx) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], who = closest(ctx, p, 46), s = st[i], want = 0;
            if (who) {
              want = Math.atan2(who[0] - p[0], who[2] - p[2]) - base;
              while (want > Math.PI) want -= TAU;
              while (want < -Math.PI) want += TAU;
              want = clamp(want, -1.9, 1.9);
            } else want = Math.sin(t * 0.21 + i * 2) * 0.5;
            s.yaw = approach(s.yaw, want, 3.2, dt);
            var d = who ? Math.hypot(who[0] - p[0], who[2] - p[2]) : 99;
            var open = d < 16 && (t * 0.9 + i * 0.5) % 1 < 0.5 ? 1 : 0;
            if (open && s.jaw < 0.2 && t - s.clack > 0.9) { s.clack = t; if (ctx.sound) ctx.sound('ll_yuletown_clack', p, 0.7); }
            s.jaw = approach(s.jaw, open, 16, dt);
          }
        },
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var f = frame(pts[i], base + st[i].yaw), j = st[i].jaw;
            pen.part(f, 'box', [0, 0.3, 0], [2.6, 0.8, 2.6], GOLD);
            pen.part(f, 'box', [0, 3.0, 0], [4.8, 4.4, 4.4], '#f0c8a0', { dec: 'yule_nutface' });
            pen.part(f, 'box', [0, 3.2, -1.2], [5.6, 4.0, 2.8], WHITE);
            pen.part(f, 'box', [0, 0.5 - j * 1.0, 1.0], [2.8, 1.5, 2.9], '#f0c8a0');
            pen.part(f, 'box', [0, 0.1 - j * 1.0, 2.5], [2.2, 2.4, 0.5], WHITE);
            pen.part(f, 'box', [0, 5.5, 0], [5.4, 0.7, 5.0], GOLD, { m: 'metal' });
            pen.part(f, 'box', [0, 7.9, 0], [4.8, 4.2, 4.6], i ? '#1a2a6a' : '#1c1a22');
            pen.part(f, 'box', [0, 10.2, 0], [5.2, 0.6, 5.0], GOLD, { m: 'metal' });
            pen.part(f, 'box', [0, 7.6, 2.4], [1.6, 2.0, 0.3], GOLD, { m: 'metal', rz: Math.PI / 4 });
            pen.part(f, 'box', [0, 11.8, 1.4], [0.9, 2.8, 0.9], RED, { rx: Math.sin(t * 1.4 + i) * 0.1 });
          }
        }
      };
    }));

    // ---------------------------------------------------------- the lights
    /* Strings of bulbs, and the edges of buildings picked out in them.
       ``lines_path`` is pairs of points; mode 0 the old five colours, each
       winking in its own time; 1 a chase; 2 a theatre's marquee, white and
       gold; 3 a slow pink wave. */
    Rigs.register('yule_bulbs', function (spec) {
      var pts = spec.lines_path || [], step = spec.step || 2, sag = spec.sag || 0, mode = spec.mode || 0;
      var lamps = [], wires = [], n = 0;
      for (var i = 0; i + 1 < pts.length; i += 2) {
        var a = pts[i], b = pts[i + 1], len = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), m = Math.max(2, Math.round(len / step));
        var last = a;
        for (var k = 0; k <= m; k++) {
          var u = k / m, q = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - Math.sin(u * Math.PI) * sag, a[2] + (b[2] - a[2]) * u];
          if (sag && k) wires.push([last, q]);
          last = q;
          lamps.push([q[0], q[1] - (sag ? 0.45 : 0), q[2], n++, hash(n * 1.7 + a[0])]);
        }
      }
      return {
        radius: spec.radius || 80,
        draw: function (pen, t) {
          var e = pen.eye || spec.p, beat = Math.floor(t * 7), surge = 0;
          for (var i = 0; i < lamps.length; i++) {
            var l = lamps[i], d = Math.abs(l[0] - e[0]) + Math.abs(l[1] - e[1]) + Math.abs(l[2] - e[2]);
            if (d > 420 && l[3] % 2) continue;
            var c, s = 0.46, big = d > 220 ? 1.5 : 1;
            if (mode === 0) {
              var on = Math.sin(t * (1.4 + l[4]) + l[4] * 40) > -0.55;
              c = on ? BULBS[l[3] % 5] : '#4a3444'; if (!on) s = 0.36;
            } else if (mode === 1) {
              var r = ((l[3] - beat) % 6 + 6) % 6; c = r === 0 ? '#fff6d8' : (r < 3 ? '#ff3b3b' : '#3aff6e'); if (r === 0) s = 0.66;
            } else if (mode === 2) {
              var w = ((l[3] + beat) % 3 + 3) % 3; c = w === 0 ? '#ffffff' : (w === 1 ? '#ffd23a' : '#8a5a1a'); if (!w) s = 0.6;
            } else {
              var v = Math.sin(t * 2.2 + l[3] * 0.5); c = v > 0.2 ? '#ff7ad0' : (v > -0.5 ? '#ffc0e4' : '#ffffff'); s = 0.42 + v * 0.1;
            }
            bulb(pen, l[0], l[1], l[2], s * big, c);
          }
          if (sag && pen.near) for (var k = 0; k < wires.length; k++) pen.rod(wires[k][0], wires[k][1], 0.09, '#123a24', null, 'box');
        }
      };
    });

    // ------------------------------------------------- the store's windows
    /* The two Christmas windows under the terrace: a pair of bears on a
       see-saw, and two elves who will never finish the same toy. */
    Rigs.register('yule_window', within(130, function (spec) {
      var p = spec.p, show = spec.show || 0;
      return {
        radius: 24,
        draw: function (pen, t) {
          var f = frame(p, spec.yaw || 0), i;
          if (!show) {
            var a = Math.sin(t * 1.4) * 0.3;
            pen.part(f, 'box', [0, 0.8, 0], [1.0, 1.6, 1.4], RED);
            var see = child(f, [0, 1.7, 0], 0, 0, a);
            pen.part(see, 'box', [0, 0, 0], [10.4, 0.4, 1.3], GOLD);
            for (i = -1; i <= 1; i += 2) {
              var b = child(see, [i * 4.2, 0.2, 0], 0, -i * 0.7, 0), fur = i < 0 ? '#c08a4a' : SNOW;
              pen.part(b, 'box', [0, 0.8, 0], [1.5, 1.6, 1.3], fur);
              pen.part(b, 'box', [0, 2.1, 0.1], [1.4, 1.2, 1.2], fur);
              pen.part(b, 'box', [0, 1.9, 0.8], [0.7, 0.5, 0.4], '#e6c08a');
              pen.part(b, 'box', [-0.5, 2.8, 0], [0.5, 0.5, 0.4], fur); pen.part(b, 'box', [0.5, 2.8, 0], [0.5, 0.5, 0.4], fur);
              pen.part(b, 'box', [0, 1.5, 0.1], [1.6, 0.3, 1.4], i < 0 ? RED : GREEN);
              pen.part(child(b, [i * 0.8, 1.3, 0.2], -1.0 - Math.abs(a) * 3, 0, 0), 'box', [0, -0.5, 0], [0.4, 1.1, 0.4], fur);
            }
          } else {
            pen.part(f, 'box', [0, 0.9, 0.2], [5.0, 1.8, 1.8], '#8a5a34');
            var turn = child(f, [0, 1.8, 0.2], 0, t * 0.7, 0);
            pen.part(turn, 'box', [0, 0.5, 0], [1.2, 0.9, 1.2], SKYB); pen.part(turn, 'box', [0, 1.2, 0], [0.8, 0.6, 0.8], RED);
            for (i = -1; i <= 1; i += 2) {
              var hit = Math.max(0, Math.sin(t * 5 + (i > 0 ? Math.PI : 0)));
              person(pen, child(f, [i * 4.4, 0, 0], 0, -i * 1.2, 0, 0.72), { hat: elfHat, t: t, ra: -1.3 - hit * 1.3, la: -0.9, nod: 0.25,
                hold: function (pen2, h) { pen2.part(h, 'box', [0, 0.1, 0.7], [0.2, 0.2, 1.5], '#8a5a34'); pen2.part(h, 'box', [0, 0.1, 1.4], [0.9, 0.5, 0.5], '#5a6068'); } });
            }
          }
          // paper flakes turning on their threads
          for (i = 0; i < 6; i++) {
            var x = -6.2 + i * 2.5, y = 5.2 - (i % 3) * 0.6;
            pen.part(child(f, [x, y, 0.4 + (i % 2) * 0.5], 0, t * (0.6 + i * 0.13), 0), 'box', [0, 0, 0], [0.9, 0.9, 0.06], WHITE, { dec: 'yule_flake', dw: 1 });
          }
        }
      };
    }));
    /* An elf's hat, for any mannequin who has to wear one. */
    function elfHat(pen, f, o) {
      var c = o.hatColour || GREEN, c2 = o.band || RED;
      pen.part(f, 'rbox', [0, -0.2, 0], [1.72, 0.36, 1.66], c2);
      pen.part(f, 'cone', [0, 0.75, -0.05], [1.6, 1.7, 1.55], c, { rx: -0.12 });
      pen.part(f, 'sph', [0, 1.62, -0.18], [0.42, 0.42, 0.42], GOLD, { m: 'metal' });
      for (var s = -1; s <= 1; s += 2) pen.part(f, 'cone', [s * 0.92, -0.62, 0], [0.3, 0.7, 0.24], '#e8d9b8', { rz: -s * 1.25 });
    }

    // -------------------------------------------------------- the Workshop
    /* A belt of toys.  On the first line each one starts as a block of wood,
       is a robot after the press, has a colour after the paint and is a
       present after the wrapper; on the other they are ducks and trucks. */
    Rigs.register('yule_belt', within(120, function (spec) {
      var p = spec.p, x0 = spec.x0, x1 = spec.x1, n = spec.n || 8, xs = spec.xs || [], dir = x1 > x0 ? 1 : -1, len = Math.abs(x1 - x0);
      return {
        radius: len / 2 + 14,
        draw: function (pen, t) {
          var s = t * 2.6;
          for (var i = 0; i < n; i++) {
            var raw = s / len + i / n, lap = Math.floor(raw), u = raw - lap, x = x0 + dir * u * len, id = lap * 7 + i, c = TOYS[((id % 7) + 7) % 7];
            var f = frame([x, p[1] + 0.05, p[2]], dir > 0 ? Math.PI / 2 : -Math.PI / 2), stage = 0;
            for (var k = 0; k < xs.length; k++) if ((x - xs[k]) * dir > 0) stage++;
            if (spec.line === 0) {
              if (stage === 0) pen.part(f, 'box', [0, 0.9, 0], [1.7, 1.8, 1.7], '#c9a878');
              else if (stage < 3) {
                var b = stage > 1 ? c : '#b9b0a4', g = stage > 1 ? GOLD : '#a89f94';
                pen.part(f, 'box', [0, 1.3, 0], [1.6, 1.5, 1.1], b);
                pen.part(f, 'box', [0, 2.6, 0], [1.2, 1.0, 1.0], b);
                pen.part(f, 'box', [-0.45, 0.3, 0], [0.5, 0.6, 0.8], g); pen.part(f, 'box', [0.45, 0.3, 0], [0.5, 0.6, 0.8], g);
                pen.part(f, 'box', [-1.05, 1.4, 0], [0.4, 1.3, 0.6], g); pen.part(f, 'box', [1.05, 1.4, 0], [0.4, 1.3, 0.6], g);
                if (stage > 1) { pen.part(f, 'box', [-0.28, 2.7, 0.52], [0.24, 0.24, 0.1], '#ffffff', { m: 'neon' }); pen.part(f, 'box', [0.28, 2.7, 0.52], [0.24, 0.24, 0.1], '#ffffff', { m: 'neon' }); }
                pen.part(f, 'cyl', [0, 3.3, 0], [0.12, 0.6, 0.12], g);
              } else {
                pen.part(f, 'box', [0, 1.3, 0], [2.4, 2.6, 2.4], c, { dec: ['yule_wrap_star', 'yule_wrap_stripe', 'yule_wrap_dot'][((id % 3) + 3) % 3], dw: 1 });
                pen.part(f, 'box', [0, 1.32, 0], [0.5, 2.68, 2.5], WHITE); pen.part(f, 'box', [0, 1.31, 0], [2.5, 2.66, 0.5], WHITE);
                pen.part(f, 'box', [0, 2.9, 0], [1.2, 0.5, 0.5], WHITE, { ry: 0.6 });
              }
            } else if ((id % 2 + 2) % 2) {
              pen.part(f, 'box', [0, 0.8, 0], [1.3, 1.1, 2.0], GOLD); pen.part(f, 'box', [0, 1.8, 0.7], [1.0, 1.0, 1.0], GOLD);
              pen.part(f, 'box', [0, 1.7, 1.35], [0.7, 0.3, 0.5], '#ff8a3a'); pen.part(f, 'box', [0, 1.1, -1.0], [0.8, 0.5, 0.5], GOLD, { rx: 0.5 });
            } else {
              pen.part(f, 'box', [0, 0.9, -0.3], [1.5, 1.0, 2.0], c); pen.part(f, 'box', [0, 1.2, 1.0], [1.4, 1.5, 0.9], WHITE);
              for (var w = 0; w < 4; w++) pen.part(f, 'cyl', [w % 2 ? 0.8 : -0.8, 0.4, w < 2 ? 0.9 : -0.9], [0.8, 0.3, 0.8], '#26222c', { rz: Math.PI / 2 });
            }
          }
          // the lamps over the machines, when something is in them
          for (k = 0; k < xs.length; k++) {
            var hot = Math.sin(t * 3.1 + k * 2) > 0.2;
            pen.part(frame([xs[k], p[1] + 7.6, p[2] + 4.0], 0), 'sph', [0, 0, 0], [1.1, 1.1, 1.1], hot ? '#ffd23a' : '#6a4a1a', hot ? { m: 'neon' } : null);
            if (hot) for (var q = 0; q < 3; q++) { var v = (t * 1.3 + q / 3) % 1; puff(pen, xs[k] + 2.4 * 1, p[1] + 10.4 + v * 4, p[2] + 1.6, 0.7 + v * 1.8, WHITE, 0.5 * (1 - v)); }
          }
        }
      };
    }));

    /* The two arms that put eyes on things. */
    Rigs.register('yule_arms', within(95, function (spec) {
      var pts = spec.points, belt = spec.belt_p;
      return {
        radius: 30,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], c = (t * 0.55 + i * 0.5) % 1, swing = smooth(c < 0.5 ? c * 2 : 2 - c * 2), dip = Math.pow(Math.sin(c * TAU), 2);
            var hand = [p[0] + (swing - 0.5) * 6.4, belt[1] + 1.6 + dip * 2.6, belt[2] + 0.4 + (1 - Math.abs(swing - 0.5)) * 0.8];
            var root = [p[0], p[1] + 0.6, p[2]], mid = [(root[0] + hand[0]) / 2, Math.max(root[1], hand[1]) + 3.6, (root[2] + hand[2]) / 2 + 0.8];
            pen.part(frame(root, 0), 'sph', [0, 0, 0], [2.2, 2.2, 2.2], GOLD);
            pen.rod(root, mid, 1.0, i ? GOLD : RED, null, 'box'); pen.rod(mid, hand, 0.8, i ? GOLD : RED, null, 'box');
            pen.part(frame(mid, 0), 'sph', [0, 0, 0], [1.4, 1.4, 1.4], '#3a4048', { m: 'metal' });
            var g = frame(hand, t * 0.8);
            pen.part(g, 'box', [0, -0.2, 0], [1.2, 0.5, 1.2], '#3a4048', { m: 'metal' });
            pen.part(g, 'box', [0.5, -0.8, 0], [0.25, 0.9, 0.6], '#c8ccd4', { m: 'metal' }); pen.part(g, 'box', [-0.5, -0.8, 0], [0.25, 0.9, 0.6], '#c8ccd4', { m: 'metal' });
          }
        }
      };
    }));

    /* Day twelve: a dozen drummers on their shelf, a roll running along
       the row of them. */
    Rigs.register('yule_drummers', within(110, function (spec) {
      var p = spec.p, n = spec.n || 12, gap = spec.gap || 2.5, st = { heard: -1 };
      return {
        radius: 36,
        update: function (dt, t, ctx) {
          var k = Math.floor(t / 9);
          if (k !== st.heard) { st.heard = k; if (ctx.sound && eyeNear(ctx, p, 44)) ctx.sound('ll_yuletown_drum', p, 0.7); }
        },
        draw: function (pen, t) {
          var F = frame(p, spec.yaw || 0), roll = (t % 9) < 1.4 ? 1 : 0;
          for (var i = 0; i < n; i++) {
            var f = child(F, [(i - (n - 1) / 2) * gap, 0, 0], 0, Math.sin(t * 0.7 + i) * 0.1, 0), c = i % 2 ? RED : '#2450b0';
            pen.part(f, 'box', [-0.3, 0.45, 0], [0.45, 0.9, 0.5], '#1c1a22'); pen.part(f, 'box', [0.3, 0.45, 0], [0.45, 0.9, 0.5], '#1c1a22');
            pen.part(f, 'box', [0, 1.4, 0], [1.2, 1.1, 0.8], c); pen.part(f, 'box', [0, 2.3, 0], [0.8, 0.8, 0.8], '#f0c8a0');
            pen.part(f, 'box', [0, 3.1, 0], [0.9, 0.9, 0.9], '#1c1a22'); pen.part(f, 'box', [0, 2.7, 0.05], [1.0, 0.15, 1.0], GOLD);
            pen.part(f, 'cyl', [0, 1.1, 0.8], [1.0, 0.7, 1.0], GOLD); pen.part(f, 'cyl', [0, 1.47, 0.8], [0.9, 0.08, 0.9], WHITE);
            for (var s = -1; s <= 1; s += 2) {
              var beat = roll ? Math.max(0, Math.sin(t * 22 + i * 0.9 + (s > 0 ? Math.PI : 0))) : Math.max(0, Math.sin(t * 2.6 + i * 0.52 + (s > 0 ? Math.PI : 0)));
              var a = child(f, [s * 0.75, 1.8, 0.1], -0.9 - beat * 0.8, 0, 0);
              pen.part(a, 'box', [0, -0.4, 0], [0.34, 0.9, 0.36], c); if (pen.near) pen.part(a, 'box', [-s * 0.15, -0.9, 0.35], [0.1, 0.1, 0.9], TIMBER);
            }
          }
        }
      };
    }));

    /* How long there is to go: 159 days, and it takes one off every minute.
       When it gets to nothing it thinks about it, and starts again. */
    Rigs.register('yule_days', within(300, function (spec) {
      var p = spec.p;
      return {
        radius: 60,
        draw: function (pen, t) {
          var n = 159 - Math.floor(t / 60) % 160, flip = (t / 60) % 1, text = ('00' + n).slice(-3), f = frame(p, spec.yaw || 0);
          for (var i = 0; i < 3; i++) {
            var d = text.charAt(i), roll = flip < 0.012 && (i === 2 || flip < 0.006) ? Math.sin(flip * 260) * 0.8 : 0;
            pen.part(child(f, [(i - 1) * 5.0, roll * 0.3, 0], 0, 0, 0), 'box', [0, 0, 0], [3.7, 4.6 * (1 - Math.abs(roll) * 0.4), 0.2], '#14102a',
                     { dec: 't~' + d + '~#14102a~' + (n < 1 ? '#ffd23a' : '#ff3a4e') + '~0.80', m: 'neon' });
          }
          var lit = Math.floor(t * 2) % 2;
          pen.part(f, 'box', [11.0, 0, 0], [1.2, 1.2, 0.3], lit ? '#ff3a4e' : '#4a1420', lit ? { m: 'neon', rz: Math.PI / 4 } : { rz: Math.PI / 4 });
          pen.part(f, 'box', [-11.0, 0, 0], [1.2, 1.2, 0.3], lit ? '#4a1420' : '#3aff6e', lit ? { rz: Math.PI / 4 } : { m: 'neon', rz: Math.PI / 4 });
        }
      };
    }));

    // -------------------------------------------------------- the Dispatch
    /* On the turrets: a clock on which it is always the twenty-fifth, and a
       thermometer nobody wants to look at. */
    Rigs.register('yule_dials', within(320, function (spec) {
      var c = spec.clock_p, h = spec.heat_p, yaw = spec.yaw || 0;
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(c, yaw), d = new Date(t * 1000), m = d.getUTCMinutes() + d.getUTCSeconds() / 60, hr = (d.getUTCHours() % 12) + m / 60;
          pen.part(f, 'box', [0, 0, 0], [8.4, 8.4, 0.12], WHITE, { dec: 'yule_clock', a: -1 });
          pen.part(child(f, [0, 0, 0.16], 0, 0, -m / 60 * TAU), 'box', [0, 1.6, 0], [0.4, 3.8, 0.1], '#1c1a22');
          pen.part(child(f, [0, 0, 0.24], 0, 0, -hr / 12 * TAU), 'box', [0, 1.1, 0], [0.55, 2.8, 0.1], RED);
          pen.part(f, 'cyl', [0, 0, 0.3], [0.8, 0.2, 0.8], GOLD, { rx: Math.PI / 2, m: 'metal' });
          var g = frame(h, yaw), rise = 0.86 + Math.sin(t * 0.3) * 0.03 + Math.max(0, Math.sin(t * 7)) * 0.01;
          pen.part(g, 'box', [0, 0.6, 0.05], [2.2, 7.4, 0.2], WHITE);
          pen.part(g, 'box', [0, -2.6 + 3.1 * rise, 0.18], [0.9, 6.2 * rise, 0.16], '#ff2a3a', { m: 'neon' });
          pen.part(g, 'sph', [0, -3.0, 0.2], [2.4, 2.4, 0.9], '#ff2a3a', { m: 'neon' });
          for (var k = 0; k < 6; k++) pen.part(g, 'box', [0.85, -1.4 + k * 1.0, 0.18], [0.5, 0.14, 0.1], '#1c1a22');
          pen.part(g, 'box', [2.9, 2.6, 0.1], [3.0, 1.5, 0.16], '#ffb03a', { dec: 't~104F~#ffb03a~#b01828~2.00' });
        }
      };
    }));

    /* The desk's radar: the sweep goes round, and he is not on it.  (Then,
       for a moment, there is something.) */
    Rigs.register('yule_radar', within(60, function (spec) {
      var p = spec.p;
      return {
        radius: 24,
        draw: function (pen, t) {
          var f = frame(p, 0), a = t * 1.5;
          pen.part(f, 'cyl', [0, 0.05, 0], [3.6, 0.12, 3.6], '#0a2a18');
          pen.part(f, 'cyl', [0, 0.12, 0], [3.2, 0.06, 3.2], '#1a6a3a', { m: 'neon', a: 0.7 });
          for (var k = 0; k < 7; k++) pen.part(child(f, [0, 0.17, 0], 0, -a + k * 0.07 + Math.PI, 0), 'box', [0, 0, 0.78], [0.12, 0.04, 1.56], '#8affb0', { m: 'neon', a: 0.9 - k * 0.12 });
          var ghost = (t % 37) < 3.5 ? 1 : 0;
          if (ghost) for (k = 0; k < 9; k++) pen.part(f, 'box', [-1.0 + (t % 37) * 0.5 - k * 0.12, 0.2, -0.4 + Math.sin(k) * 0.05], [0.1, 0.05, 0.1], k ? '#ffffff' : '#ff3a4e', { m: 'neon' });
          pen.part(frame([p[0] - 6.0, p[1] + 1.2, p[2] + 0.6], 0), 'sph', [0, 0, 0], [0.8, 0.8, 0.8], (Math.floor(t * 3) % 2) ? '#ff3a4e' : '#5a1a1a', (Math.floor(t * 3) % 2) ? { m: 'neon' } : null);
        }
      };
    }));

    // ------------------------------------------------------------ the post
    /* The advent calendar: twenty-four doors, one after another; when the
       dead come they all rattle. */
    Rigs.register('yule_advent', within(230, function (spec) {
      var p = spec.p, st = { wave: -100 };
      return {
        radius: 40,
        event: function (kind) { if (kind === 'wave') st.wave = Rigs.clock(); },
        draw: function (pen, t) {
          var F = frame(p, spec.yaw || 0), slot = Math.floor(t / 3.2), u = (t / 3.2) - slot, all = t - st.wave < 5;
          for (var i = 0; i < 24; i++) {
            var r = Math.floor(i / 6), k = i % 6, x = (k - 2.5) * 4.56, y = 4.35 - r * 2.85 - 0.075;
            var turn = i === ((slot * 7) % 24) ? Math.sin(clamp(u * 1.15, 0, 1) * Math.PI) : (all ? Math.abs(Math.sin(t * 13 + i * 1.7)) * 0.4 : 0);
            var c = ['#d8202e', '#1f9a4a', '#2450b0', '#e8a01a'][(k + r) % 4];
            if (turn > 0.03) {
              var g = child(F, [x, y, 0.1], 0, 0, 0), o = i % 6;
              pen.part(g, 'box', [0, 0, 0], [3.5, 2.2, 0.08], '#fff2c0', { m: 'neon' });
              if (o === 0) { pen.part(g, 'box', [0, 0.3, 0.12], [1.3, 1.0, 0.1], PINE); pen.part(g, 'box', [0, -0.4, 0.12], [1.8, 0.7, 0.1], PINE); }
              else if (o === 1) { pen.part(g, 'box', [0, 0, 0.12], [1.3, 1.3, 0.1], RED); pen.part(g, 'box', [0, 0, 0.18], [0.3, 1.32, 0.1], GOLD); }
              else if (o === 2) pen.part(g, 'box', [0, 0, 0.12], [1.3, 1.3, 0.1], '#ffc83a', { rz: Math.PI / 4 });
              else if (o === 3) { pen.part(g, 'sph', [0, -0.3, 0.12], [1.3, 1.3, 0.3], WHITE); pen.part(g, 'sph', [0, 0.5, 0.12], [0.9, 0.9, 0.3], WHITE); }
              else if (o === 4) { pen.part(g, 'box', [0, -0.1, 0.12], [0.4, 1.5, 0.1], RED); pen.part(g, 'box', [0.35, 0.65, 0.12], [0.9, 0.35, 0.1], RED); }
              else { pen.part(g, 'box', [0, 0, 0.12], [1.6, 0.6, 0.1], '#8a5a34'); pen.part(g, 'box', [0.7, 0.4, 0.12], [0.6, 0.6, 0.1], '#8a5a34'); }
            }
            var door = child(F, [x + 1.85, y, 0.16], 0, turn * 2.0, 0);
            pen.part(door, 'box', [-1.85, 0, 0], [3.7, 2.35, 0.12], c);
            var num = String(i + 1);
            for (var q = 0; q < num.length; q++) pen.part(door, 'box', [-1.85 + (q - (num.length - 1) / 2) * 1.0, 0, 0.08], [0.95, 1.3, 0.06], '#14102a', { dec: 't~' + num.charAt(q) + '~#14102a~#ff3a4e~0.80' });
          }
        }
      };
    }));

    /* Day four: four calling birds, each in a telephone box of its own; the
       telephones go one after another and nobody picks up. */
    Rigs.register('yule_callers', within(140, function (spec) {
      var pts = spec.points, st = { heard: -1 }, C = [['#ffd23a', '#d8a01a'], ['#4ab4ff', '#2a6ac0'], ['#ff5a6a', '#b01828'], ['#4ad87a', '#1f8a44']];
      return {
        radius: 30,
        update: function (dt, t, ctx) {
          var k = Math.floor(t / 5);
          if (k !== st.heard) { st.heard = k; var p = pts[k % pts.length]; if (ctx.sound && eyeNear(ctx, p, 34)) ctx.sound('ll_yuletown_phone', p, 0.6); }
        },
        draw: function (pen, t) {
          var k = Math.floor(t / 5) % pts.length, u = t % 5;
          for (var i = 0; i < pts.length; i++) {
            var ring = i === k && u < 1.6, hop = ring ? Math.abs(Math.sin(t * 16)) * 0.5 : Math.max(0, Math.sin(t * 2 + i * 2) - 0.92) * 3;
            var f = frame([pts[i][0], pts[i][1] + hop, pts[i][2]], (spec.yaw || 0) + Math.sin(t * 0.8 + i) * 0.4), c = C[i % 4];
            pen.part(f, 'box', [0, 0.7, 0], [1.1, 1.3, 1.5], c[0]); pen.part(f, 'box', [0, 1.7, 0.4], [0.95, 0.95, 0.95], c[0]);
            pen.part(f, 'box', [0, 1.6, 1.0], [0.4, 0.3 + (ring ? 0.25 : 0), 0.5], '#ff8a3a');
            pen.part(f, 'box', [-0.35, 1.9, 0.86], [0.2, 0.22, 0.1], '#141018'); pen.part(f, 'box', [0.35, 1.9, 0.86], [0.2, 0.22, 0.1], '#141018');
            pen.part(f, 'box', [0, 0.6, -1.1], [0.6, 0.3, 1.1], c[1], { rx: 0.4 }); pen.part(f, 'box', [0, 2.4, 0.3], [0.2, 0.5, 0.5], c[1]);
            for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.6, 1.1, 0], 0, 0, s * (ring ? 0.8 + Math.sin(t * 24) * 0.5 : 0.1)), 'box', [s * 0.1, -0.35, -0.1], [0.24, 0.9, 1.1], c[1]);
            var lamp = [pts[i][0], pts[i][1] + 3.0, pts[i][2] + 0.4]; if (ring) bulb(pen, lamp[0], lamp[1] + 0.4, lamp[2], 0.7, '#ff3b3b');
          }
        }
      };
    }));

    /* Letters: up the tube under the ceiling, out over the chute and down it
       in a spin to the heap underneath. */
    Rigs.register('yule_post', within(100, function (spec) {
      var tube = new Line(spec.tube_path, false), top = spec.p, foot = spec.foot_p;
      return {
        radius: 50,
        draw: function (pen, t) {
          var pts = spec.tube_path, i;
          for (i = 1; i < pts.length; i++) pen.rod(pts[i - 1], pts[i], 1.5, '#bfe6ff', { a: 0.26, m: 'glass' });
          for (i = 0; i < 7; i++) {
            var f = tube.ride(((t * 11 + i * tube.length / 7) % tube.length), 1.6, 0);
            pen.part(f, 'cyl', [0, 0, 0], [0.9, 1.7, 0.9], TOYS[i], { rx: Math.PI / 2 }); pen.part(f, 'box', [0, 0, 0], [0.5, 0.5, 1.9], WHITE);
          }
          for (i = 0; i < 16; i++) {
            var u = (t * 0.32 + i / 16 + hash(i) * 0.05) % 1, a = i * 2.4 + t * (1.4 + hash(i)), r = 1.2 + Math.sin(u * Math.PI) * 1.8;
            var y = top[1] + 8.4 + (foot[1] - top[1] - 8.4) * u;
            var g = child(frame([top[0] + Math.cos(a) * r, y, top[2] + Math.sin(a) * r], a), [0, 0, 0], t * 3 + i, 0, Math.sin(t * 2 + i));
            pen.part(g, 'box', [0, 0, 0], [1.4, 0.05, 0.9], ['#ffffff', '#fff0c8', '#ffd8e4', '#dff2ff'][i % 4]);
            pen.part(g, 'box', [0.45, 0.03, 0.2], [0.3, 0.05, 0.3], RED);
          }
        }
      };
    }));

    // --------------------------------------------------------- the theatre
    /* Day nine: nine ladies dancing, on a turntable, to a music box. */
    function tutu(c) {
      return function (pen, B, fr) {
        pen.part(fr.pelvis, 'cyl', [0, 0.1, 0], [4.0, 0.16, 4.0], c); pen.part(fr.pelvis, 'cyl', [0, 0.26, 0], [3.2, 0.2, 3.2], WHITE);
        pen.part(fr.trunk, 'rbox', [0, 1.15, 0], [2.08, 1.3, 1.16], c);
      };
    }
    function bun(pen, f, o) { pen.part(f, 'sph', [0, 0.25, -0.35], [0.8, 0.8, 0.8], TIMBER); pen.part(f, 'rbox', [0, -0.05, 0.1], [1.2, 0.22, 1.0], o.band || GOLD, { m: 'metal' }); }
    Rigs.register('yule_ballet', within(150, function (spec) {
      var p = spec.p, n = spec.n || 9, R = spec.r || 4.4, st = { heard: -1 }, kit = [tutu(PINK), tutu(SKYB), tutu('#c3a2ea')];
      return {
        radius: 40,
        update: function (dt, t, ctx) {
          var k = Math.floor(t / 14);
          if (k !== st.heard) { st.heard = k; if (ctx.sound && eyeNear(ctx, p, 52)) ctx.sound('ll_yuletown_box', p, 0.8); }
        },
        draw: function (pen, t) {
          var turn = t * 0.35;
          for (var i = 0; i < n; i++) {
            var solo = i === 0, a = turn + i / (n - 1) * TAU, r = solo ? 0 : R, ph = t * 2.0 + i * 0.8;
            var f = frame([p[0] + Math.cos(a) * r, p[1], p[2] + Math.sin(a) * r], solo ? t * 2.6 : -a + Math.PI / 2 + Math.sin(t * 0.5) * 0.4);
            var lift = Math.max(0, Math.sin(ph)) * 0.25;
            person(pen, child(f, [0, 0.05, 0], 0, 0, 0, solo ? 0.92 : 0.8), { t: t, hat: bun, band: solo ? GOLD : RED, kit: [kit[i % 3]], bob: lift,
              la: -2.7 + Math.sin(ph) * 0.25, lx: 0.35, ra: solo ? -2.7 - Math.sin(ph) * 0.25 : -1.2, rx: solo ? 0.35 : 1.1,
              ll: 0, rl: solo ? -0.9 : 0.7 + Math.sin(ph) * 0.35, rk: solo ? 1.5 : 0.1 });
          }
          // the follow-spot
          var spot = [p[0] + Math.cos(t * 0.4) * 2.4, p[1] + 0.03, p[2] + Math.sin(t * 0.55) * 5];
          pen.part(frame(spot, 0), 'cyl', [0, 0, 0], [7.0, 0.05, 7.0], '#fff2c0', { m: 'neon', a: 0.24 });
        }
      };
    }));

    // ----------------------------------------------------------- the rides
    /* The Tilt-a-Cocoa: six mugs round a pot, each turning on its saucer. */
    Rigs.register('yule_cups', within(240, function (spec) {
      var p = spec.p, n = spec.n || 6, R = spec.r || 10;
      return {
        radius: 40,
        draw: function (pen, t) {
          var a0 = t * 0.34;
          for (var i = 0; i < n; i++) {
            var a = a0 + i / n * TAU, f = frame([p[0] + Math.cos(a) * R, p[1], p[2] + Math.sin(a) * R], t * (i % 2 ? 1.1 : -1.3) + i);
            var c = [RED, GREEN, '#2450b0', PINK, GOLD, '#7a3ab8'][i % 6], g = child(f, [0, 0.4, 0], Math.sin(t * 1.3 + i) * 0.05, 0, Math.cos(t * 1.1 + i) * 0.05);
            pen.part(f, 'cyl', [0, 0.25, 0], [7.4, 0.4, 7.4], WHITE);
            pen.part(g, 'cyl', [0, 1.9, 0], [5.4, 3.4, 5.4], c); pen.part(g, 'cyl', [0, 3.6, 0], [5.6, 0.3, 5.6], WHITE);
            pen.part(g, 'cyl', [0, 3.62, 0], [4.8, 0.32, 4.8], '#4a2a18');
            pen.part(g, 'torus', [3.0, 2.0, 0], [2.6, 1.6, 2.6], c, { rx: Math.PI / 2 });
            for (var k = 0; k < 3; k++) pen.part(g, 'box', [Math.cos(k * 2.1) * 1.2, 3.95, Math.sin(k * 2.1) * 1.2], [1.0, 0.7, 1.0], WHITE, { ry: k + 0.4, rz: 0.2 });
          }
          for (k = 0; k < 6; k++) { var u = (t * 0.25 + k / 6) % 1; puff(pen, p[0] + Math.sin(k * 2 + t) * 0.8, p[1] + 9.6 + u * 7, p[2] + Math.cos(k * 3) * 0.8, 1 + u * 3, WHITE, 0.4 * (1 - u)); }
        }
      };
    }));

    /* The Bauble Wheel: ten glass baubles, each with a lamp in it. */
    Rigs.register('yule_wheel', function (spec) {
      var p = spec.p, R = spec.r || 18, n = spec.n || 10;
      return {
        radius: R + 30,
        draw: function (pen, t) {
          var a0 = t * 0.12, segs = 20, i, s;
          for (s = -1; s <= 1; s += 2) {
            var z = p[2] + s * 3.0, last = null;
            for (i = 0; i <= segs; i++) {
              var a = a0 + i / segs * TAU, q = [p[0] + Math.cos(a) * R, p[1] + Math.sin(a) * R, z];
              if (last) pen.rod(last, q, 0.6, i % 2 ? RED : WHITE, null, 'box');
              last = q;
              if (i < segs) { pen.rod([p[0], p[1], z], q, 0.26, i % 2 ? '#d8dde6' : GOLD, null, 'box'); }
            }
          }
          for (i = 0; i < 40; i++) {
            var b = a0 + i / 40 * TAU, on = ((i - Math.floor(t * 9)) % 5 + 5) % 5 === 0;
            bulb(pen, p[0] + Math.cos(b) * (R + 0.6), p[1] + Math.sin(b) * (R + 0.6), p[2] - 3.2, on ? 0.9 : 0.55, on ? '#ffffff' : BULBS[i % 5]);
            bulb(pen, p[0] + Math.cos(b) * (R + 0.6), p[1] + Math.sin(b) * (R + 0.6), p[2] + 3.2, on ? 0.9 : 0.55, on ? '#ffffff' : BULBS[(i + 2) % 5]);
          }
          for (i = 0; i < n; i++) {
            var g = a0 + i / n * TAU, at = [p[0] + Math.cos(g) * R, p[1] + Math.sin(g) * R, p[2]], c = [RED, GOLD, GREEN, '#4aa8ff', PINK][i % 5];
            var f = child(frame(at, 0), [0, 0, 0], 0, 0, Math.sin(t * 1.1 + i) * 0.08);
            pen.part(f, 'box', [0, 0, 0], [0.5, 0.5, 6.4], '#c8ccd4', { m: 'metal' });
            pen.part(f, 'cyl', [0, -0.9, 0], [1.6, 1.0, 1.6], GOLD, { m: 'metal' });
            pen.part(f, 'sph', [0, -3.5, 0], [5.0, 5.0, 5.0], c, { m: 'glass', a: 0.62 });
            pen.part(f, 'sph', [0, -3.5, 0], [1.9, 1.9, 1.9], '#fff2c0', { m: 'neon' });
            pen.part(f, 'box', [0, -5.0, 0], [3.0, 0.6, 2.4], c);
          }
          pen.part(frame(p, 0), 'cyl', [0, 0, 0], [5.0, 7.0, 5.0], RED, { rx: Math.PI / 2 });
          pen.part(child(frame(p, 0), [0, 0, -3.8], 0, 0, a0 * 3), 'box', [0, 0, 0], [4.6, 4.6, 0.4], GOLD, { m: 'neon', rz: Math.PI / 4 });
          pen.part(child(frame(p, 0), [0, 0, 3.8], 0, 0, a0 * 3), 'box', [0, 0, 0], [4.6, 4.6, 0.4], GOLD, { m: 'neon', rz: Math.PI / 4 });
        }
      };
    });

    /* Blitzen's Drop: five sleighs up the chain, over the crest and round.
       It goes as fast as the hill lets it, so the times are worked out once. */
    Rigs.register('yule_coaster', function (spec) {
      var line = new Line(spec.track_path, true), L = line.length, N = 240, times = [0], top = -1e9, k;
      for (k = 0; k < N; k++) top = Math.max(top, line.where(k / N * L)[1]);
      for (k = 0; k < N; k++) {
        var a = line.where(k / N * L), b = line.where((k + 1) / N * L), up = b[1] - a[1], s = k / N * L;
        var chain = up > 0.6 && a[1] < top - 1.5 && s < L * 0.4;
        var v = chain || s < 34 ? 7.5 : Math.max(9, Math.sqrt(Math.max(0, 2 * 22 * (top + 1.2 - a[1]))));
        times.push(times[k] + L / N / v);
      }
      var RUN = times[N], STOP = 7, st = { chain: -1, drop: -1 };
      function at(t) {
        var u = t % (RUN + STOP);
        if (u > RUN) return 0;
        var lo = 0, hi = N - 1;
        while (lo < hi) { var m = (lo + hi + 1) >> 1; if (times[m] <= u) lo = m; else hi = m - 1; }
        return (lo + (u - times[lo]) / (times[lo + 1] - times[lo])) / N * L;
      }
      return {
        radius: spec.radius || 110,
        update: function (dt, t, ctx) {
          var s = at(t), w = line.where(s), lap = Math.floor(t / (RUN + STOP)), beat = Math.floor(t);
          if (s > 40 && s < L * 0.25 && st.chain !== beat) { st.chain = beat; if (ctx.sound && eyeNear(ctx, w, 60)) ctx.sound('ll_yuletown_chain', w, 0.6); }
          if (s > L * 0.3 && st.drop !== lap) { st.drop = lap; if (ctx.sound && eyeNear(ctx, w, 140)) ctx.sound('ll_yuletown_whoosh', w, 1.0); }
        },
        draw: function (pen, t) {
          var s = at(t);
          for (var c = 0; c < 5; c++) {
            var f = line.ride(s + 14 - c * 6.2, 4.4, 0.4), col = [RED, GREEN, RED, GREEN, RED][c];
            pen.part(f, 'box', [0, 0.5, 0], [3.0, 0.7, 5.2], '#26222c');
            pen.part(f, 'box', [0, 1.4, 0], [3.4, 1.4, 5.0], col);
            pen.part(f, 'box', [0, 2.5, 2.2], [3.4, 1.4, 0.6], col, { rx: 0.4 }); pen.part(f, 'box', [0, 2.9, -2.3], [3.4, 2.4, 0.5], col, { rx: -0.2 });
            pen.part(f, 'box', [1.75, 2.1, 0], [0.2, 0.4, 5.2], GOLD, { m: 'metal' }); pen.part(f, 'box', [-1.75, 2.1, 0], [0.2, 0.4, 5.2], GOLD, { m: 'metal' });
            if (!c) { pen.part(f, 'box', [0, 2.2, 3.6], [1.2, 1.2, 1.2], '#a8642e'); pen.part(f, 'sph', [0, 2.2, 4.5], [1.0, 1.0, 1.0], '#ff2a3a', { m: 'neon' });
              pen.part(f, 'box', [0.7, 3.6, 3.4], [0.25, 1.8, 0.25], TIMBER, { rz: -0.4 }); pen.part(f, 'box', [-0.7, 3.6, 3.4], [0.25, 1.8, 0.25], TIMBER, { rz: 0.4 }); }
            else if (c === 2 || c === 3) person(pen, child(f, [0.1, 1.2, -0.8], 0, 0, 0, 0.9), { sit: 'chair', seat: 0.5, t: t, hat: elfHat, hatColour: c === 2 ? GREEN : RED, band: WHITE,
              la: -2.6 + Math.sin(t * 7) * 0.2, ra: -2.6 - Math.sin(t * 7 + 1) * 0.2 });
          }
        }
      };
    });

    /* The chairlift: up the left, empty; down the right, empty. */
    Rigs.register('yule_lift', within(330, function (spec) {
      var mid = spec.line_path, n = spec.n || 8, loop = [], i, D = 3.6;
      for (i = 0; i < mid.length; i++) loop.push([mid[i][0] - D, mid[i][1], mid[i][2]]);
      for (i = mid.length - 1; i >= 0; i--) loop.push([mid[i][0] + D, mid[i][1], mid[i][2]]);
      var line = new Line(loop, true);
      return {
        radius: spec.radius || 70,
        draw: function (pen, t) {
          for (i = 0; i < loop.length; i++) pen.rod(loop[i], loop[(i + 1) % loop.length], 0.22, '#2a2632', null, 'box');
          for (i = 0; i < 2; i++) {
            var e = mid[i ? mid.length - 1 : 0];
            pen.part(frame([e[0], e[1] + 0.2, e[2]], t * 0.9), 'cyl', [0, 0, 0], [8.4, 0.4, 8.4], GOLD, { m: 'metal' });
            pen.part(frame([e[0], e[1] + 0.45, e[2]], t * 0.9), 'box', [0, 0, 0], [7.6, 0.3, 0.8], RED);
          }
          for (i = 0; i < n; i++) {
            var w = line.where(t * 3.2 + i / n * line.length), f = child(frame(w, 0), [0, 0, 0], Math.sin(t * 0.9 + i * 1.7) * 0.08, 0, Math.sin(t * 0.7 + i) * 0.05);
            pen.part(f, 'box', [0, -2.2, -0.9], [0.2, 4.4, 0.2], '#c8ccd4'); pen.part(f, 'box', [0, -4.6, 0], [4.4, 0.4, 1.8], i % 2 ? RED : GREEN);
            pen.part(f, 'box', [0, -3.4, -0.9], [4.4, 2.2, 0.3], i % 2 ? RED : GREEN); pen.part(f, 'box', [0, -4.0, 0.9], [4.4, 0.2, 0.2], GOLD);
            if (i === 3) { pen.part(f, 'box', [0.8, -3.6, 0], [1.4, 1.6, 1.2], '#c08a4a'); pen.part(f, 'box', [0.8, -2.3, 0], [1.2, 1.1, 1.1], '#c08a4a'); pen.part(f, 'box', [0.8, -1.6, 0], [1.4, 0.4, 1.3], RED); }
          }
        }
      };
    }));

    /* Rubber rings, coming down the lanes with nobody in them, a hop at
       every terrace. */
    Rigs.register('yule_rings', within(260, function (spec) {
      var o = spec.o_p, Z = spec.starts, H = spec.tops, lanes = spec.lanes;
      function drop(z) {                  // the height of the lane, a hop where it steps
        for (var k = H.length - 1; k >= 0; k--) {
          if (z >= Z[k]) return H[k];
          if (z > Z[k] - 4.6 && k > 0) { var u = (Z[k] - z) / 4.6; return H[k] - (H[k] - H[k - 1]) * u * u + Math.sin(u * Math.PI) * 0.9; }
        }
        return H[0];
      }
      return {
        radius: spec.radius || 70,
        draw: function (pen, t) {
          for (var i = 0; i < 6; i++) {
            var lane = i % 3, u = (t * 0.085 + i * 0.391 + lane * 0.13) % 1, z = 236 - Math.pow(u, 1.25) * 80, y = drop(z);
            var f = frame([o[0] + lanes[lane] + Math.sin(t * 1.7 + i) * 0.7, y + 0.75, o[2] + z], t * (i % 2 ? 1.5 : -1.2));
            pen.part(f, 'torus', [0, 0, 0], [5.0, 4.4, 5.0], TOYS[(i * 2 + 1) % 7]);
            pen.part(f, 'box', [0, 0.1, 2.0], [0.9, 0.9, 0.5], WHITE); pen.part(f, 'box', [0, 0.1, -2.0], [0.9, 0.9, 0.5], WHITE);
          }
        }
      };
    }));

    /* Day ten: ten lords a-leaping, on ten trampolines. */
    function tails(pen, B, fr) {
      pen.part(fr.trunk, 'rbox', [0, 1.1, 0], [2.1, 2.1, 1.16], '#1c1a26'); pen.part(fr.trunk, 'box', [0, 1.3, 0.6], [0.7, 1.4, 0.06], WHITE);
      pen.part(fr.pelvis, 'box', [0.45, -0.7, -0.6], [0.7, 1.7, 0.12], '#1c1a26'); pen.part(fr.pelvis, 'box', [-0.45, -0.7, -0.6], [0.7, 1.7, 0.12], '#1c1a26');
      pen.part(fr.trunk, 'box', [0, 1.85, 0.64], [0.7, 0.24, 0.1], RED);
    }
    Rigs.register('yule_lords', within(260, function (spec) {
      var p = spec.p, n = spec.n || 10, gap = spec.gap || 9, st = { b: -1 };
      return {
        radius: spec.radius || 60,
        update: function (dt, t, ctx) {
          var k = Math.floor(t * 0.62 * 2);
          if (k !== st.b) { st.b = k; var q = [p[0] + ((k % n) - 4.5) * gap, p[1], p[2]]; if (ctx.sound && eyeNear(ctx, q, 34)) ctx.sound('ll_yuletown_boing', q, 0.5); }
        },
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var u = (t * 0.62 + i * 0.1) % 1, h = 4 * u * (1 - u) * 8.4, air = h / 8.4, x = p[0] + (i - (n - 1) / 2) * gap;
            pen.part(frame([x, p[1] - 0.05 - (1 - air) * 0.25 * (h < 0.8 ? 1 : 0), p[2]], 0), 'cyl', [0, 0.05, 0], [4.2, 0.08, 4.2], '#2a2438');
            person(pen, frame([x, p[1] + h, p[2]], (spec.yaw || 0) + (i % 3 === 0 ? smooth(u) * TAU : 0)), { t: t, hat: 'tophat', band: i % 2 ? RED : GREEN, kit: [tails],
              la: -0.3 - air * 2.3, ra: -0.3 - air * 2.3, lx: 0.3 + air * 0.8, rx: 0.3 + air * 0.8, ll: air * (i % 2 ? -1.1 : 0.7), rl: air * (i % 2 ? 0.7 : -1.1),
              lk: (1 - air) * 0.5, rk: (1 - air) * 0.5, spread: air * 0.2 });
          }
        }
      };
    }));

    /* The snow machines: they cough, and what comes out is soap. */
    Rigs.register('yule_snowguns', within(300, function (spec) {
      var pts = spec.points;
      return {
        radius: spec.radius || 90,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], aim = Math.atan2(-p[0] + spec.p[0], -40), sweep = aim + Math.sin(t * 0.4 + i) * 0.5, f = child(frame(p, sweep), [0, 0, 0], -0.35, 0, 0);
            var cough = Math.sin(t * 0.9 + i * 1.7) > -0.2;
            pen.part(f, 'cyl', [0, 0, 1.6], [4.0, 3.0, 4.0], '#2450b0', { rx: Math.PI / 2 }); pen.part(f, 'cyl', [0, 0, 3.2], [4.4, 0.5, 4.4], GOLD, { rx: Math.PI / 2 });
            pen.part(child(f, [0, 0, 2.9], 0, 0, t * (cough ? 14 : 3)), 'box', [0, 0, 0], [3.4, 0.6, 0.2], '#c8ccd4'); pen.part(child(f, [0, 0, 2.95], 0, 0, t * (cough ? 14 : 3) + 1.57), 'box', [0, 0, 0], [3.4, 0.6, 0.2], '#c8ccd4');
            for (var k = 0; k < 26; k++) {
              var u = (t * 0.42 + k / 26 + hash(k + i * 9) * 0.03) % 1;
              if (!cough && u < 0.25) continue;
              var d = 3 + u * 26, w = point(f, [(hash(k * 3 + i) - 0.5) * d * 0.55, (hash(k * 5 + i) - 0.5) * d * 0.4 - u * u * 13, d]);
              var s = 0.35 + u * 1.1;
              pen.r.pushRaw('box', w[0], w[1], w[2], k, t + k, 0, s, s, s, rgb('#ffffff'), 0.85 * (1 - u * u), 0, 0, 0.5, null, false); pen.count++;
            }
          }
        }
      };
    }));

    // ------------------------------------------------- the pie and the ice
    Rigs.register('yule_pie', within(300, function (spec) {
      var p = spec.p, r = spec.r || 11;
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(p, t * 0.16);
          pen.part(f, 'cyl', [0, 0.1, 0], [r * 2, 0.5, r * 2], '#e0a452', { dec: 'yule_lattice', dw: 1 });
          for (var k = 0; k < 16; k++) { var a = k / 16 * TAU; pen.part(f, 'sph', [Math.cos(a) * r, 0.4, Math.sin(a) * r], [3.6, 1.7, 3.6], '#e8b468'); }
          pen.part(f, 'sph', [0, 1.6, 0], [3.0, 3.0, 3.0], RED); pen.part(f, 'box', [0.5, 3.6, 0], [0.24, 1.8, 0.24], '#3a7a3a', { rz: -0.3 });
          for (k = 0; k < 14; k++) {
            var u = (t * 0.11 + k / 14) % 1, w = 2 + u * 6;
            puff(pen, p[0] + Math.sin(k * 2.4) * 6 + Math.sin(t * 0.6 + k) * u * 3, p[1] + 1 + u * 19, p[2] + Math.cos(k * 1.9) * 6, w, '#fff0e4', 0.32 * (1 - u));
          }
        }
      };
    }));

    /* The ice sculpture: a snowman, once.  It takes eight minutes to go, and
       then there is another. */
    Rigs.register('yule_melting', within(150, function (spec) {
      var p = spec.p;
      return {
        radius: 24,
        draw: function (pen, t) {
          var u = (t % 480) / 480, k = 1 - u * 0.72, f = frame(p, 0.2 + Math.PI), ice = { m: 'glass', a: 0.72 };
          pen.part(f, 'cyl', [0, 0.05, 0], [6 + u * 5.4, 0.1, 5.2 + u * 3.4], '#7ac8f0', { a: 0.7, m: 'glass' });
          pen.part(f, 'sph', [0, 1.6 * k, 0], [4.4 * (1 + u * 0.24), 3.9 * k, 4.2], '#cdeeff', ice);
          pen.part(f, 'sph', [0.2 * u, 4.0 * k, 0], [3.1, 3.0 * k, 3.0], '#d8f2ff', ice);
          var h = child(f, [0.6 * u, 5.9 * k, 0], u * 0.3, 0, -u * 0.5);
          pen.part(h, 'sph', [0, 0, 0], [2.2, 2.1 * (0.6 + 0.4 * k), 2.1], '#e2f6ff', ice);
          pen.part(h, 'box', [0, -0.1 - u * 0.5, 1.2], [0.4, 0.4, 1.3], '#ff8a2a', { rx: 0.2 + u * 0.9 });
          pen.part(h, 'box', [-0.4, 0.3 - u * 0.2, 0.95], [0.28, 0.28, 0.2], '#16161c'); pen.part(h, 'box', [0.4, 0.3 - u * 0.4, 0.95], [0.28, 0.28, 0.2], '#16161c');
          pen.part(h, 'cyl', [0, 1.0, 0], [2.4, 0.2, 2.4], '#1c1a26'); pen.part(h, 'cyl', [0, 1.7, 0], [1.6, 1.3, 1.6], '#1c1a26'); pen.part(h, 'cyl', [0, 1.3, 0], [1.7, 0.3, 1.7], RED);
          for (var d = 0; d < 9; d++) {
            var v = (t * 1.1 + d / 9 + hash(d)) % 1, a = d * 0.7, r = 1.5 + hash(d * 3) * 0.7;
            pen.part(f, 'box', [Math.cos(a) * r, 3.6 * k * (1 - v * v), Math.sin(a) * r], [0.16, 0.34, 0.16], '#e8faff');
          }
          for (var s = -1; s <= 1; s += 2) pen.part(child(frame([p[0] + s * 10.7, p[1] + 1.0, p[2]], 0), [0, 0, 0], t * 16, 0, 0), 'box', [0, 0, 0], [0.2, 3.6, 0.6], '#c8ccd4');
        }
      };
    }));

    // ------------------------------------------------------------- animals
    /* Gary.  He was here before the park and he will be here after it; he
       walks a few steps, he chews, he looks at you, he looks away. */
    Rigs.register('yule_gary', within(220, function (spec) {
      var F = global.Fauna, A, S, area = spec.area, st = { at: null, to: null, wait: 0, snort: 0 };
      if (F) { A = F.quad('deer', 25, { scale: 1.32, coat: '#6a5a4c' }); S = F.state(spec.p, 0.6, 25); }
      return {
        blocks: true, radius: 40,
        update: function (dt, t, ctx) {
          if (!F) return;
          var leg = Math.floor(t / 19), goal = [area[0] + hash(leg * 3 + 1) * (area[1] - area[0]), spec.p[1], area[2] + hash(leg * 5 + 2) * (area[3] - area[2])];
          if (!st.at) st.at = goal.slice();
          var dx = goal[0] - st.at[0], dz = goal[2] - st.at[2], d = Math.hypot(dx, dz), v = d > 0.4 ? Math.min(2.1, d) : 0;
          if (v) { st.at[0] += dx / d * v * dt; st.at[2] += dz / d * v * dt; }
          var who = closest(ctx, st.at, 26), stare = who && (t % 11) < 6;
          F.drive(A, S, st.at, dt, t, { graze: v ? 0 : (stare ? 0 : 0.7), alert: 0, look: stare ? who : null, face: null });
          if (stare && t - st.snort > 14) { st.snort = t; if (ctx.sound) ctx.sound('ll_yuletown_snort', st.at, 0.7); }
        },
        draw: function (pen, t) { var lod = F && st.at ? F.lod(pen, S.pos) : -1; if (lod >= 0) F.draw(pen, A, S, t, lod); }
      };
    }));

    /* Day three: French hens, in berets; one has the newspaper. */
    Rigs.register('yule_hens', within(140, function (spec) {
      var area = spec.area, n = spec.n || 3, y = spec.p[1], st = { cluck: 0 };
      function spot(i, k) { return [area[0] + hash(i * 7 + k * 3) * (area[1] - area[0]), area[2] + hash(i * 5 + k * 11) * (area[3] - area[2])]; }
      return {
        blocks: true, radius: 24,
        update: function (dt, t, ctx) { if (t - st.cluck > 9 && closest(ctx, spec.p, 16)) { st.cluck = t; if (ctx.sound) ctx.sound('fa_cluck', spec.p, 0.6); } },
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var T0 = 7 + i, raw = t / T0 + i * 0.37, k = Math.floor(raw), u = raw - k, a = spot(i, k), b = spot(i, k + 1), w = smooth(u / 0.45), walk = u < 0.45;
            var x = a[0] + (b[0] - a[0]) * w, z = a[1] + (b[1] - a[1]) * w, peck = walk ? 0 : Math.max(0, Math.sin(t * 5 + i)) * (Math.sin(t * 0.9 + i * 2) > 0 ? 1 : 0);
            var f = frame([x, y, z], Math.atan2(b[0] - a[0], b[1] - a[1])), c = ['#f2ece0', '#c8763a', '#3a3040'][i % 3];
            for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.35, 0.9, 0], walk ? Math.sin(t * 9 + (s > 0 ? Math.PI : 0)) * 0.6 : 0, 0, 0), 'box', [0, -0.45, 0.05], [0.16, 0.9, 0.2], '#e8b83a');
            pen.part(f, 'box', [0, 1.6, 0], [1.5, 1.4, 2.0], c, { dec: 'fa_feather', dw: 1 }); pen.part(f, 'box', [0, 2.2, -1.1], [0.9, 1.2, 0.5], c, { rx: -0.4 });
            pen.part(f, 'box', [0.8, 1.7, -0.1], [0.2, 0.9, 1.3], c); pen.part(f, 'box', [-0.8, 1.7, -0.1], [0.2, 0.9, 1.3], c);
            var h = child(f, [0, 2.0, 0.8], peck * 1.5 + (walk ? Math.sin(t * 9) * 0.15 : 0), Math.sin(t * 0.8 + i) * 0.4 * (1 - peck), 0);
            pen.part(h, 'box', [0, 0.7, 0.1], [0.7, 1.4, 0.7], c); pen.part(h, 'box', [0, 1.6, 0.2], [0.9, 0.9, 0.9], c);
            pen.part(h, 'box', [0, 1.5, 0.85], [0.35, 0.3, 0.5], '#e8a01a'); pen.part(h, 'box', [0, 1.15, 0.7], [0.3, 0.5, 0.2], RED);
            pen.part(h, 'box', [0.46, 1.7, 0.35], [0.06, 0.2, 0.2], '#141018'); pen.part(h, 'box', [-0.46, 1.7, 0.35], [0.06, 0.2, 0.2], '#141018');
            pen.part(h, 'box', [0.1, 2.15, 0.15], [1.4, 0.3, 1.4], ['#1a1a2e', RED, '#2450b0'][i % 3]); pen.part(h, 'box', [0.1, 2.4, 0.15], [0.2, 0.25, 0.2], '#1a1a2e');
            if (!i) { pen.part(h, 'box', [0, 0.95, 1.15], [1.7, 1.2, 0.08], WHITE, { rx: -0.3 }); pen.part(h, 'box', [0, 1.3, 1.24], [1.3, 0.25, 0.04], '#26222c', { rx: -0.3 }); }
          }
        }
      };
    }));

    /* Day eight: eight maids a-milking.  The cows are plywood; it has not
       stopped them. */
    function bonnet(pen, f) {
      pen.part(f, 'rbox', [0, -0.35, -0.12], [1.72, 1.2, 1.5], WHITE); pen.part(f, 'rbox', [0, -0.1, 0.62], [1.9, 0.7, 0.4], WHITE, { rx: -0.35 });
    }
    Rigs.register('yule_maids', within(95, function (spec) {
      var pts = spec.points, mx = spec.p[0];
      return {
        radius: 50,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], out = p[0] < mx - 30 ? -Math.PI / 2 : (p[0] > mx - 4 ? Math.PI / 2 : 0), f = frame(p, out), ph = t * 4.4 + i * 1.9;
            pen.part(f, 'cyl', [0, 0.6, 0], [1.5, 1.2, 1.5], TIMBER);
            person(pen, child(f, [0, 0, 0], 0, 0, 0, 0.94), { sit: 'chair', seat: 1.15, t: t, hat: bonnet, kit: [{ k: 'apron', c: '#dff2ff' }], lean: 0.24, nod: 0.12 + Math.sin(t * 0.8 + i) * 0.08,
              aimL: [0.5, 0.5 + Math.sin(ph) * 0.35, 1.5], aimR: [-0.5, 0.5 - Math.sin(ph) * 0.35, 1.5], spread: 0.3 });
            pen.part(f, 'cyl', [0, 0.75, 2.3], [1.5, 1.5, 1.5], '#c8d0da', { m: 'metal' }); pen.part(f, 'cyl', [0, 1.52, 2.3], [1.3, 0.06, 1.3], WHITE);
            // the cow: a board with a cow on it, and a rubber glove
            pen.part(f, 'box', [0, 3.4, 3.4], [4.6, 2.8, 0.24], WHITE); pen.part(f, 'box', [2.7, 4.6, 3.4], [1.5, 1.4, 0.26], WHITE); pen.part(f, 'box', [3.2, 4.2, 3.4], [0.8, 0.7, 0.3], PINK);
            pen.part(f, 'box', [0.6, 3.7, 3.26], [1.5, 1.1, 0.06], '#26222c'); pen.part(f, 'box', [-1.4, 3.1, 3.26], [1.1, 1.3, 0.06], '#26222c'); pen.part(f, 'box', [2.6, 5.4, 3.4], [0.5, 0.5, 0.2], '#26222c');
            pen.part(f, 'box', [-1.8, 1.1, 3.4], [0.5, 2.2, 0.24], WHITE); pen.part(f, 'box', [1.8, 1.1, 3.4], [0.5, 2.2, 0.24], WHITE);
            pen.part(f, 'box', [0, 2.0, 3.0], [1.2, 0.6, 0.7], PINK);
            for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.3, 1.6 - Math.max(0, Math.sin(ph) * s) * 0.25, 2.9], [0.24, 0.6, 0.24], PINK);
          }
        }
      };
    }));

    /* Day six: six geese a-laying.  They take turns; the eggs are gold. */
    Rigs.register('yule_geese', within(95, function (spec) {
      var p = spec.p, n = spec.n || 6, x0 = spec.x0, gap = spec.gap || 5, st = { honk: -1 };
      return {
        blocks: true, radius: 34,
        update: function (dt, t, ctx) {
          var k = Math.floor(t / 6);
          if (k !== st.honk) { st.honk = k; var q = [x0 + (k % n) * gap, p[1], p[2]]; if (ctx.sound && eyeNear(ctx, q, 30)) ctx.sound('ll_yuletown_honk', q, 0.6); }
        },
        draw: function (pen, t) {
          var k = Math.floor(t / 6) % n, u = (t % 6) / 6;
          for (var i = 0; i < n; i++) {
            var up = i === k ? Math.sin(clamp(u * 1.6, 0, 1) * Math.PI) : 0, f = frame([x0 + i * gap, p[1] + 0.1 + up * 1.1, p[2]], (spec.yaw || 0) + Math.sin(t * 0.3 + i) * 0.2);
            pen.part(f, 'box', [0, 0.9, -0.1], [2.0, 1.7, 2.8], WHITE, { dec: 'fa_feather', dw: 1 }); pen.part(f, 'box', [0, 1.4, -1.7], [1.1, 0.7, 0.9], WHITE, { rx: 0.5 });
            for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 1.0, 1.4, 0], 0, 0, s * up * (0.9 + Math.sin(t * 18) * 0.4)), 'box', [s * 0.1, -0.4, -0.2], [0.3, 1.2, 2.2], '#e6e2da');
            var nk = child(f, [0, 1.3, 1.1], 0.12 - up * 0.3, Math.sin(t * 0.9 + i * 2) * 0.6, 0);
            pen.part(nk, 'box', [0, 1.1, 0], [0.6, 2.4, 0.6], WHITE); pen.part(nk, 'box', [0, 2.5, 0.2], [0.8, 0.8, 1.0], WHITE);
            pen.part(nk, 'box', [0, 2.35, 0.95], [0.5, 0.34, 0.8], '#ff8a2a', { rx: up * 0.3 }); pen.part(nk, 'box', [0.42, 2.65, 0.4], [0.05, 0.2, 0.2], '#141018'); pen.part(nk, 'box', [-0.42, 2.65, 0.4], [0.05, 0.2, 0.2], '#141018');
            if (i === k && u > 0.35) { var roll = clamp((u - 0.35) / 0.6, 0, 1); pen.part(child(f, [0, 0.35 - up * 1.1 - (roll > 0.25 ? 0.9 : 0), 1.6 + roll * 3.6], roll * 12, 0, 0), 'box', [0, 0, 0], [0.8, 0.8, 1.0], GOLD, { m: 'metal' }); }
          }
        }
      };
    }));

    /* Day two: two turtle doves. */
    Rigs.register('yule_doves', within(150, function (spec) {
      var pts = spec.points;
      return {
        blocks: true, radius: 24,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var f = frame(pts[i], i ? -0.9 : 0.9 + Math.PI * 0), step = Math.sin(t * 1.4 + i), g = child(f, [0, 0, 0], 0, i ? 0.2 : -0.2, 0);
            pen.part(g, 'box', [0, 0.7, 0], [1.8, 0.5, 2.1], '#7ac86a'); pen.part(g, 'box', [0, 1.2, 0], [1.6, 0.7, 1.8], i ? '#8a6a3a' : '#5a7a3a'); pen.part(g, 'box', [0, 1.65, 0], [1.0, 0.3, 1.2], i ? '#a8844a' : '#7a9a4a');
            for (var l = 0; l < 4; l++) pen.part(g, 'box', [l % 2 ? 0.9 : -0.9, 0.3, (l < 2 ? 0.7 : -0.7) + (l === 0 || l === 3 ? step : -step) * 0.12], [0.5, 0.6, 0.5], '#6ab85a');
            var h = child(g, [0, 0.9, 1.1 + Math.sin(t * 0.7 + i * 2) * 0.15], -0.25, Math.sin(t * 0.5 + i * 3) * 0.4, 0);
            pen.part(h, 'box', [0, 0.35, 0.4], [0.8, 0.8, 0.9], '#7ac86a'); pen.part(h, 'box', [0.42, 0.5, 0.5], [0.06, 0.24, 0.2], '#141018'); pen.part(h, 'box', [-0.42, 0.5, 0.5], [0.06, 0.24, 0.2], '#141018');
            pen.part(h, 'box', [0, 0.25, 0.95], [0.4, 0.3, 0.3], '#ffb03a');
            for (var s = -1; s <= 1; s += 2) pen.part(child(g, [s * 0.7, 1.5, -0.1], 0, 0, s * (0.5 + Math.max(0, Math.sin(t * 6 + i)) * 0.7)), 'box', [s * 0.7, 0, 0], [1.5, 0.14, 1.1], WHITE, { dec: 'fa_feather', dw: 1 });
          }
          var m = [(pts[0][0] + pts[1][0]) / 2, pts[0][1] + 3.4 + Math.sin(t * 2) * 0.2, pts[0][2]], b = 0.8 + Math.max(0, Math.sin(t * 5)) * 0.2;
          pen.part(frame(m, 0), 'box', [0, 0, 0], [0.9 * b, 0.9 * b, 0.3], '#ff5a8a', { m: 'neon', rz: Math.PI / 4 });
        }
      };
    }));

    /* Day one: a partridge in a palm tree, minding a pear. */
    Rigs.register('yule_partridge', within(190, function (spec) {
      var p = spec.p;
      return {
        blocks: true, radius: 30,
        draw: function (pen, t) {
          var f = frame([p[0], p[1] + 0.9, p[2]], Math.sin(t * 0.23) * 2.6), nod = Math.max(0, Math.sin(t * 1.9)) * 0.2;
          pen.part(f, 'box', [0, 0.9, 0], [1.6, 1.5, 2.2], '#8a6242', { dec: 'fa_feather', dw: 1 }); pen.part(f, 'box', [0, 0.8, 0.7], [1.4, 1.3, 1.0], '#c8a884'); pen.part(f, 'box', [0, 1.3, -1.4], [0.8, 0.4, 1.2], '#5a3a26', { rx: 0.3 });
          pen.part(f, 'box', [0.85, 1.0, -0.1], [0.2, 0.9, 1.5], '#6a4830'); pen.part(f, 'box', [-0.85, 1.0, -0.1], [0.2, 0.9, 1.5], '#6a4830');
          var h = child(f, [0, 1.7, 0.7], nod, Math.sin(t * 0.9) * 0.7, 0);
          pen.part(h, 'box', [0, 0.5, 0.1], [0.9, 1.0, 0.9], '#d8703a'); pen.part(h, 'box', [0, 0.45, 0.72], [0.34, 0.3, 0.4], '#e8b83a'); pen.part(h, 'box', [0.47, 0.6, 0.3], [0.05, 0.2, 0.2], '#141018'); pen.part(h, 'box', [-0.47, 0.6, 0.3], [0.05, 0.2, 0.2], '#141018');
          pen.part(h, 'box', [0, 1.15, 0], [1.0, 0.25, 1.0], WHITE); pen.part(h, 'box', [0, 1.5, -0.05], [0.7, 0.6, 0.7], RED); pen.part(h, 'box', [0.2, 1.95, -0.15], [0.35, 0.35, 0.35], WHITE);
          var pear = frame([p[0] + 1.6, p[1] + 0.7, p[2] + 1.4], 0.4);
          pen.part(pear, 'box', [0, 0.4, 0], [1.0, 0.9, 1.0], '#c8d84a'); pen.part(pear, 'box', [0, 1.0, 0], [0.6, 0.6, 0.6], '#c8d84a'); pen.part(pear, 'box', [0.05, 1.5, 0], [0.12, 0.5, 0.12], TIMBER);
        }
      };
    }));

    Rigs.register('yule_swans', within(240, function (spec, ctx) {
      if (!global.Fauna) return null;
      return global.Fauna.Flock(spec, ctx, { kind: 'swan', mode: 'swim', n: spec.n || 7, area: spec.area, y: spec.p[1], water: spec.p[1] });
    }));

    // ------------------------------------------------- water, wind, weather
    /* The mill: the wheel in the stream, the stone it turns, the plaster
       cascade at the head of the water. */
    Rigs.register('yule_mill', within(260, function (spec) {
      var p = spec.p, R = spec.r || 9, stone = spec.stone_p, sp = spec.spill_p;
      return {
        radius: 90,
        draw: function (pen, t) {
          var a0 = -t * 0.42, i, s;
          for (s = -1; s <= 1; s += 2) {
            var last = null;
            for (i = 0; i <= 12; i++) {
              var a = a0 + i / 12 * TAU, q = [p[0] + s * 1.7, p[1] + Math.sin(a) * R, p[2] + Math.cos(a) * R];
              if (last) pen.rod(last, q, 0.8, TIMBER, null, 'box');
              if (i % 2 === 0 && i < 12) pen.rod([p[0] + s * 1.7, p[1], p[2]], q, 0.5, '#7a4a30', null, 'box');
              last = q;
            }
          }
          for (i = 0; i < 12; i++) {
            var b = a0 + i / 12 * TAU, f = child(frame([p[0], p[1] + Math.sin(b) * R, p[2] + Math.cos(b) * R], 0), [0, 0, 0], -b, 0, 0);
            pen.part(f, 'box', [0, 0, 0], [3.6, 0.3, 2.6], i % 3 ? '#8a5a38' : RED);
            var low = Math.sin(b);
            if (low < -0.2) for (s = 0; s < 2; s++) { var d = (t * 1.7 + i * 0.3 + s * 0.5) % 1; pen.part(frame([p[0] - 1 + s * 2, p[1] + Math.sin(b) * R - d * 1.6, p[2] + Math.cos(b) * R], 0), 'box', [0, 0, 0], [0.2, 0.6, 0.2], '#bfeaff', { a: 0.8 - d * 0.7 }); }
          }
          pen.part(frame(p, 0), 'cyl', [0, 0, 0], [2.4, 4.4, 2.4], '#26222c', { rz: Math.PI / 2 });
          for (i = 0; i < 7; i++) { var u = (t * 0.6 + i / 7) % 1; puff(pen, p[0] - 1.4 + (i % 3) * 1.4, p[1] - R + 1.2 + u * 0.6, p[2] + 3 + u * 5, 0.7 + u, '#e8f8ff', 0.6 * (1 - u)); }
          // the stone, and sugar coming off the edge of it
          var g = frame(stone, -t * 0.7);
          pen.part(g, 'cyl', [0, 0.35, 0], [8.8, 0.7, 8.8], '#c8c0d0');
          for (i = 0; i < 4; i++) pen.part(child(g, [0, 0.72, 0], 0, i * Math.PI / 4, 0), 'box', [0, 0, 0], [8.4, 0.06, 0.3], '#8a8296');
          if (pen.near) for (i = 0; i < 12; i++) { var v = (t * 0.9 + i / 12) % 1, sa = i * 2.1; pen.part(frame([stone[0] + Math.cos(sa) * (4.6 + v * 0.6), stone[1] - v * 1.6, stone[2] + Math.sin(sa) * (4.6 + v * 0.6)], 0), 'box', [0, 0, 0], [0.16, 0.16, 0.16], '#ffffff', { a: 1 - v }); }
          // the cascade
          for (i = 0; i < 6; i++) {
            var x = sp[0] - 5.4 + i * 2.16;
            for (s = 0; s < 4; s++) { var w = (t * 0.9 + s / 4 + hash(i) * 0.7) % 1; pen.part(frame([x, sp[1] - w * 11.6, sp[2] - 0.2 - w * 0.5], 0), 'box', [0, 0, 0], [1.9, 3.1, 0.2], s % 2 ? '#8adcff' : '#c8f0ff', { a: 0.55 }); }
            pen.part(frame([x, sp[1] - 5.6, sp[2] - 0.05], 0), 'box', [0, 0, 0], [2.1, 11.4, 0.12], '#58c4e8', { a: 0.75 });
          }
          for (i = 0; i < 9; i++) { var z = (t * 0.8 + i / 9) % 1; puff(pen, sp[0] - 6 + (i * 3.7) % 12, sp[1] - 11.6 + z * 1.4, sp[2] - 1.4 - z * 2.4, 1.0 + z * 1.6, WHITE, 0.5 * (1 - z)); }
        }
      };
    }));

    /* The snow globe: a blizzard, shaken up now and then, and the key that
       winds the drum. */
    Rigs.register('yule_globe', function (spec) {
      var p = spec.p, R = spec.r || 28, key = spec.key_p, N = 110;
      return {
        radius: R + 50,
        draw: function (pen, t) {
          var shake = Math.pow(Math.max(0, Math.sin(t * 0.12)), 6), n = pen.near ? N : N / 2;
          for (var i = 0; i < n; i++) {
            var u = (t * (0.05 + hash(i) * 0.05 + shake * 0.12) + hash(i * 3)) % 1, h = shake > 0.3 ? (Math.sin(u * TAU) * 0.5 + 0.5) : 1 - u;
            var y = 1 + h * (R - 3), rr = Math.sqrt(Math.max(0, (R - 1.4) * (R - 1.4) - y * y)) * Math.sqrt(hash(i * 7));
            var a = hash(i * 11) * TAU + t * (0.16 + hash(i * 5) * 0.2 + shake);
            var s = 0.34 + hash(i * 13) * 0.3;
            pen.r.pushRaw('box', p[0] + Math.cos(a) * rr, p[1] + y, p[2] + Math.sin(a) * rr, t + i, i, 0, s, s, s, rgb('#ffffff'), 1, 0, 2, 0, null, false); pen.count++;
          }
          var f = child(frame(key, -Math.PI / 2), [0, 0, 0], 0, 0, t * 0.5);
          pen.part(f, 'cyl', [0, 0, 0.4], [1.4, 4.6, 1.4], GOLD, { rx: Math.PI / 2, m: 'metal' });
          pen.part(f, 'box', [2.6, 0, 2.6], [4.2, 5.6, 0.9], GOLD, { m: 'metal' }); pen.part(f, 'box', [-2.6, 0, 2.6], [4.2, 5.6, 0.9], GOLD, { m: 'metal' });
          pen.part(f, 'box', [2.7, 0, 2.6], [2.0, 3.0, 1.0], RED_DK); pen.part(f, 'box', [-2.7, 0, 2.6], [2.0, 3.0, 1.0], RED_DK);
        }
      };
    });

    /* The North Pole itself: a barber's pole twenty-eight feet high, turning,
       a lamp on top of it and two beams going round. */
    Rigs.register('yule_pole', function (spec) {
      var p = spec.p, H = spec.h || 28;
      return {
        radius: spec.radius || 160,
        draw: function (pen, t) {
          var f = frame(p, t * 1.3), i;
          for (i = 0; i < 3; i++) pen.part(f, 'cyl', [0, H * (i + 0.5) / 3, 0], [3.6, H / 3, 3.6], RED, { dec: 'yule_candypole', dw: 1 });
          pen.part(f, 'cyl', [0, H + 0.4, 0], [4.8, 0.9, 4.8], GOLD, { m: 'metal' });
          pen.part(f, 'sph', [0, H + 3.4, 0], [6.0, 6.0, 6.0], '#ff4a5a', { m: 'neon' });
          puff(pen, p[0], p[1] + H + 3.4, p[2], 9.4 + Math.sin(t * 2) * 0.6, '#ff8a9a', 0.2);
          for (i = 0; i < 2; i++) {
            var a = t * 0.35 + i * Math.PI, d = [Math.sin(a), -0.07, Math.cos(a)], o = [p[0], p[1] + H + 3.4, p[2]];
            for (var k = 0; k < 4; k++) pen.rod([o[0] + d[0] * (3 + k * 22), o[1] + d[1] * (3 + k * 22), o[2] + d[2] * (3 + k * 22)],
              [o[0] + d[0] * (25 + k * 22), o[1] + d[1] * (25 + k * 22), o[2] + d[2] * (25 + k * 22)], 2.4 + k * 2.4, '#ffd8dc', { m: 'neon', a: 0.13 - k * 0.028 });
          }
        }
      };
    });

    /* The car park's inflatable snowmen.  Each has a mind of its own about
       when to lie down; the fan gets them up again. */
    Rigs.register('yule_snowmen', function (spec) {
      var pts = spec.points, sizes = spec.sizes || [], st = { hiss: -1 };
      function air(i, t) {                    // 1 standing, 0 a puddle
        var T0 = 34 + hash(i * 3) * 26, u = (t / T0 + hash(i * 7)) % 1;
        if (u < 0.62) return 1;
        if (u < 0.72) return 1 - smooth((u - 0.62) / 0.1) * 0.9;
        if (u < 0.84) return 0.1;
        return 0.1 + smooth((u - 0.84) / 0.16) * 0.9 + Math.sin((u - 0.84) / 0.16 * Math.PI) * 0.06;
      }
      return {
        radius: spec.radius || 190,
        update: function (dt, t, ctx) {
          var k = Math.floor(t / 4);
          if (k === st.hiss) return;
          st.hiss = k;
          for (var i = 0; i < pts.length; i++) if (air(i, t) < 0.95 && air(i, t) > 0.5 && ctx.sound && eyeNear(ctx, pts[i], 34)) { ctx.sound('ll_yuletown_deflate', pts[i], 0.6); break; }
        },
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], far = pen.away(p);
            if (far > 330) continue;
            var s = sizes[i] || 1, k = air(i, t), sw = Math.sin(t * 1.5 + i * 1.9) * 0.09 * k + Math.sin(t * 7 + i) * 0.012;
            var f = child(frame(p, hash(i * 5) * TAU, s), [0, -0.4, 0], (1 - k) * 0.7 + Math.sin(t * 1.1 + i) * 0.05, 0, sw + (1 - k) * 0.5);
            var fat = 1 + (1 - k) * 0.5, y = 0;
            pen.part(f, 'sph', [0, 2.3 * k, 0], [6.0 * fat, 5.0 * k + 0.4, 5.6 * fat], SNOW);
            var m = child(f, [0, 4.3 * k, 0.2 * (1 - k)], (1 - k) * 0.5, 0, sw);
            pen.part(m, 'sph', [0, 1.3 * k, (1 - k) * 1.2], [4.4 * fat, 3.8 * k + 0.3, 4.2 * fat], SNOW);
            pen.part(m, 'cyl', [0, 2.9 * k, (1 - k) * 1.8], [3.3 * fat, 0.7, 3.2 * fat], [RED, GREEN, '#2450b0'][i % 3]);
            var h = child(m, [0, 3.0 * k, (1 - k) * 2.4], (1 - k) * 0.9, Math.sin(t * 0.8 + i) * 0.2, sw);
            pen.part(h, 'sph', [0, 1.5 * k, 0], [3.3, 3.1 * k + 0.3, 3.1], SNOW);
            if (far < 190 && k > 0.4) pen.part(h, 'box', [0, 1.5 * k, 1.46], [2.6, 2.6 * k, 0.1], WHITE, { dec: 'yule_snowface', a: -1 });
            if (k > 0.4) pen.part(h, 'cone', [0, 1.35 * k, 2.1], [0.6, 1.5, 0.6], '#ff8a2a', { rx: Math.PI / 2 });
            pen.part(h, 'cyl', [0, 3.0 * k, 0], [3.6, 0.3, 3.6], '#1c1a26'); pen.part(h, 'cyl', [0, 3.9 * k, 0], [2.4, 1.8 * k + 0.2, 2.4], '#1c1a26');
            if (far < 190) for (var e = -1; e <= 1; e += 2) { pen.part(m, 'box', [e * 2.6 * fat, 1.6 * k, 0], [2.6, 0.5, 0.5], TIMBER, { rz: e * (0.5 * k - 0.3) }); pen.part(m, 'box', [0, 0.8 * k + (e > 0 ? 1.0 * k : 0), 2.0 * fat], [0.5, 0.5, 0.4], '#1c1a26'); }
          }
        }
      };
    });

    /* Tights on the line behind the break room. */
    Rigs.register('yule_tights', within(170, function (spec) {
      var L = spec.lines_path;
      return {
        radius: 40,
        draw: function (pen, t) {
          for (var i = 0; i + 1 < L.length; i += 2) {
            var a = L[i], b = L[i + 1], n = 9, last = a;
            for (var k = 1; k <= 12; k++) { var u = k / 12, q = [a[0] + (b[0] - a[0]) * u, a[1] - Math.sin(u * Math.PI) * 0.8, a[2]]; pen.rod(last, q, 0.08, '#e8e2d4', null, 'box'); last = q; }
            for (k = 0; k < n; k++) {
              var v = (k + 0.7) / (n + 0.4), x = a[0] + (b[0] - a[0]) * v, y = a[1] - Math.sin(v * Math.PI) * 0.8, sw = Math.sin(t * 1.9 + k * 0.7 + i) * 0.22, f = child(frame([x, y, a[2]], 0), [0, 0, 0], sw, 0, 0), c = k % 3 ? (k % 2 ? GREEN : RED) : WHITE;
              if (k % 4 === 3) { pen.part(f, 'box', [0, -1.2, 0], [2.0, 2.0, 0.2], GREEN); pen.part(f, 'box', [0, -1.9, 0], [2.04, 0.4, 0.24], RED); continue; }
              for (var s = -1; s <= 1; s += 2) for (var j = 0; j < 4; j++) pen.part(f, 'box', [s * 0.42, -0.5 - j * 0.9, Math.sin(t * 1.9 + k + j * 0.5) * 0.06 * j], [0.62, 0.9, 0.22], j % 2 ? WHITE : c);
              pen.part(f, 'box', [0.42, -3.8, 0.3], [0.62, 0.4, 0.8], c); pen.part(f, 'box', [-0.42, -3.8, 0.3], [0.62, 0.4, 0.8], c);
            }
          }
        }
      };
    }));

    /* Under the square: the machine that works the tree.  What he does up
       there, it does down here. */
    Rigs.register('yule_works', within(80, function (spec) {
      var p = spec.p;
      return {
        radius: 26,
        draw: function (pen, t) {
          var f = frame([p[0], p[1] + 0.95, p[2]], Math.sin(t * 0.13) * 0.9), i;
          for (i = 0; i < 12; i++) pen.part(child(f, [0, 0, 0], 0, i / 12 * TAU, 0), 'box', [0, 0, 5.2], [1.1, 0.7, 1.4], i % 2 ? GOLD : '#c8ccd4', { m: 'metal' });
          var g = frame([p[0] + 7.4, p[1] + 0.95, p[2] - 2.2], -Math.sin(t * 0.13) * 2.2);
          pen.part(g, 'cyl', [0, 0, 0], [3.4, 0.6, 3.4], RED); pen.part(g, 'cyl', [0, -1.0, 0], [0.9, 2.0, 0.9], '#3a4048');
          for (i = 0; i < 6; i++) pen.part(child(g, [0, 0, 0], 0, i / 6 * TAU, 0), 'box', [0, 0, 1.9], [0.8, 0.6, 0.9], RED);
          for (i = 0; i < 4; i++) {
            var a = Math.PI / 4 + i * Math.PI / 2, h = 5.4 + Math.sin(t * 1.4 + i * 1.6) * 1.1;
            pen.part(frame([p[0] + Math.sin(a) * 4.6, p[1] + h, p[2] + Math.cos(a) * 4.6], a), 'box', [0, 0, 0], [1.3, 0.7, 1.3], GOLD, { m: 'metal' });
            bulb(pen, p[0] + Math.sin(a) * 4.6, p[1] + 5.4, p[2] + Math.cos(a) * 4.6 + 0.9, 0.4, Math.sin(t * 1.4 + i * 1.6) > 0 ? '#3aff6e' : '#ff3b3b');
          }
          for (i = 0; i < 5; i++) { var u = (t * 0.5 + i / 5) % 1; puff(pen, p[0] - 3.4 + Math.sin(i * 3) * 0.5, p[1] + 1.4 + u * 6, p[2] + 3.6, 0.6 + u * 2, WHITE, 0.4 * (1 - u)); }
        }
      };
    }));

    /* Day eleven: eleven pipers piping.  They are pipes. */
    Rigs.register('yule_pipers', within(80, function (spec) {
      var p = spec.p, n = spec.n || 11, z0 = spec.z0, gap = spec.gap || 1.9, st = { k: -1 };
      var SONG = [0, 4, 7, 4, 2, 5, 9, 5, 4, 7, 10, 7, 6, 8, 10, 3, 1, 0];
      return {
        radius: 34,
        update: function (dt, t, ctx) {
          var k = Math.floor(t * 2);
          if (k !== st.k) { st.k = k; if (k % 24 < 18 && ctx.sound && eyeNear(ctx, [p[0], p[1], z0 + 9], 30)) ctx.sound('ll_yuletown_pipe', p, 0.5); }
        },
        draw: function (pen, t) {
          var k = Math.floor(t * 2) % 24, on = k < 18 ? SONG[k] : -1, u = (t * 2) % 1;
          for (var i = 0; i < n; i++) {
            var y = p[1] + 3.4 + 0.42 * i + 0.4, z = z0 + i * gap, up = i === on ? 1 - u : 0;
            pen.part(frame([p[0], y + 0.3 + up * 0.8, z], 0), 'cyl', [0, 0, 0], [1.5, 0.3, 1.5], RED);
            if (up) for (var q = 0; q < 4; q++) puff(pen, p[0] + Math.sin(q * 2) * 0.3, y + 1.4 + (u + q * 0.2) * 3, z, 0.8 + u * 1.6, WHITE, 0.6 * (1 - u));
          }
          for (i = 0; i < 2; i++) for (q = 0; q < 6; q++) { var v = (t * 0.2 + q / 6) % 1, a = q * 1.1 + i; puff(pen, p[0] - 27.6 + i * 20 + Math.cos(a) * 5.6, p[1] + 1.2 - v * 0.6, p[2] + 20.1 + Math.sin(a) * 5.6, 1.6 + v * 2.4, '#dff4ff', 0.3 * (1 - v)); }
        }
      };
    }));

    Rigs.register('yule_smoke', function (spec) {
      var pts = spec.points;
      return {
        radius: spec.radius || 320,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i];
            if (pen.away(p) > 340) continue;
            for (var k = 0; k < 7; k++) { var u = (t * 0.09 + k / 7 + i * 0.29) % 1; puff(pen, p[0] + u * 6 + Math.sin(t * 0.7 + k) * u * 1.4, p[1] + u * 17, p[2] + u * 3, 1.5 + u * 5, i === 2 ? '#ffd0e4' : '#e8dcf0', 0.4 * (1 - u)); }
          }
        }
      };
    });

    /* Heat lightning: no rain, no thunder to speak of, just the sky going
       pink behind the plywood; and the lights of the highway beyond it. */
    Rigs.register('yule_heat', function (spec) {
      var c = spec.p, st = { slot: -1 };
      return {
        radius: spec.radius || 900,
        update: function (dt, t, ctx) {
          var k = Math.floor(t / 6.5);
          if (k !== st.slot) { st.slot = k; if (hash(k) < 0.3 && ctx.sound && ctx.viewer) { var v = ctx.viewer(); if (v) ctx.sound('ll_yuletown_rumble', v.eye, 0.5); } }
        },
        draw: function (pen, t) {
          var k = Math.floor(t / 6.5), u = (t / 6.5 - k) * 6.5;
          if (hash(k * 3) < 0.7 && u < 0.9) {
            var a = hash(k * 7) * TAU, lit = (u < 0.1 ? 1 : (u < 0.18 ? 0.25 : (u < 0.32 ? 0.85 : Math.max(0, 0.85 - (u - 0.32) * 1.5))));
            for (var i = 0; i < 4; i++) {
              var b = a + (i - 1.5) * 0.16;
              pen.part(frame([c[0] + Math.sin(b) * 470, 40 + hash(k + i) * 40, c[2] + Math.cos(b) * 470], 0), 'sph', [0, 0, 0], [150 - i * 14, 90 - i * 10, 150 - i * 14], i % 2 ? '#ffd0f0' : '#ffb0c8', { m: 'neon', a: 0.24 * lit });
            }
          }
          for (i = 0; i < 6; i++) {
            var x = ((t * (i % 2 ? 26 : -22) + i * 140) % 760 + 760) % 760 - 380, w = [c[0] + x, 23.4, c[2] - 330 - (i % 2) * 6], front = i % 2 === 1;
            bulb(pen, w[0], w[1], w[2], 1.4, front ? '#fff2c8' : '#ff4a3a'); bulb(pen, w[0] + 2.6, w[1], w[2], 1.4, front ? '#fff2c8' : '#ff4a3a');
          }
        }
      };
    });

    /* The motel's sign: a chase round it, an arrow, and NO, which has a bad
       connection. */
    Rigs.register('yule_sign', within(330, function (spec) {
      var p = spec.p;
      return {
        radius: 60,
        draw: function (pen, t) {
          var W = 11.4, H = 7.4, per = 4 * (W + H), n = 44, beat = Math.floor(t * 8);
          for (var i = 0; i < n; i++) {
            var s = i / n * per, y, z;
            if (s < 2 * W) { z = -W + s; y = H; } else if (s < 2 * W + 2 * H) { z = W; y = H - (s - 2 * W); } else if (s < 4 * W + 2 * H) { z = W - (s - 2 * W - 2 * H); y = -H; } else { z = -W; y = -H + (s - 4 * W - 2 * H); }
            var on = ((i - beat) % 4 + 4) % 4 < 2;
            bulb(pen, p[0] + 1.3, p[1] + y, p[2] + z, 0.8, on ? '#fff0a8' : '#7a3a5a'); bulb(pen, p[0] - 1.3, p[1] + y, p[2] - z, 0.8, on ? '#fff0a8' : '#7a3a5a');
          }
          var bad = Math.sin(t * 3.7) + Math.sin(t * 9.1) * 0.6 > 0.7;
          if (bad) for (s = -1; s <= 1; s += 2) pen.part(frame([p[0] + s * 1.78, p[1] - 10.6, p[2] + s * 4.2], 0), 'box', [0, 0, 0], [0.1, 2.8, 4.2], '#241a4a');
          for (i = 0; i < 5; i++) { var lit = i === beat % 5; bulb(pen, p[0], p[1] - 14.4 - i * 0.2, p[2] + 9 + i * 1.6, lit ? 1.1 : 0.7, lit ? '#ff7ad0' : '#6a2a5a'); }
        }
      };
    }));

    Rigs.register('yule_flies', function (spec) {
      var pts = spec.points;
      return {
        radius: spec.radius || 400,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            if (pen.away(pts[i]) > 150) continue;
            for (var k = 0; k < 14; k++) {
              var on = Math.sin(t * (1 + hash(k)) + k * 2.7);
              if (on < 0) continue;
              bulb(pen, pts[i][0] + wander(t * 0.4, k + i * 9) * 26, pts[i][1] + 2.4 + wander(t * 0.5, k * 3 + i) * 2, pts[i][2] + wander(t * 0.36, k * 7 + i * 5) * 26, 0.24, '#d8ff7a', on);
            }
          }
        }
      };
    });
  })();

  // =============================================================== clothes
  /* What they were wearing: elves mostly.  Seven looks after the classic. */
  var Z = global.Zombies;
  if (Z && Z.wardrobe && Z.dress) {
    var D = Z.dress, CLASSIC = D.CLASSIC;
    var shirt = D.shirt, pants = D.pants, hat = D.hat;
    var elf = function (c, c2) {
      return [{ t: 'cyl', p: [0, 0.12, 0], s: [1.66, 0.34, 1.6], c: c2 }, { t: 'cone', p: [0, 0.95, -0.08], s: [1.5, 1.5, 1.46], c: c, r: [-0.14, 0, 0] },
              { t: 'sph', p: [0, 1.72, -0.24], s: [0.4, 0.4, 0.4], c: '#f5b92c', m: 'metal' },
              { t: 'cone', p: [0.94, -0.5, 0], s: [0.3, 0.7, 0.26], c: '#6fae55', r: [0, 0, -1.2] }, { t: 'cone', p: [-0.94, -0.5, 0], s: [0.3, 0.7, 0.26], c: '#6fae55', r: [0, 0, 1.2] }];
    };
    var santa = [{ t: 'cyl', p: [0, 0.12, 0], s: [1.72, 0.42, 1.66], c: '#f8f5f0' }, { t: 'cone', p: [0.12, 0.9, -0.08], s: [1.5, 1.4, 1.46], c: '#d8202e', r: [-0.1, 0, -0.22] },
                 { t: 'sph', p: [0.5, 1.5, -0.18], s: [0.44, 0.44, 0.44], c: '#f8f5f0' }];
    var beard = [{ t: 'box', p: [0, -1.12, 0.66], s: [1.3, 0.8, 0.34], c: '#f8f5f0' }, { t: 'box', p: [0, -1.62, 0.6], s: [0.8, 0.4, 0.3], c: '#f8f5f0' }];
    Z.wardrobe('yuletown', [
      CLASSIC,
      // an elf, in the green, with the bell still on it
      { shirt: shirt('#1f9a4a', '#1f9a4a', { stripe: '#d8202e', sleeves: 0.9 }), pants: pants('#d8202e', { stripe: '#f8f5f0' }), hat: hat(elf('#1f9a4a', '#d8202e')) },
      // one of several Santas
      { shirt: shirt('#d8202e', '#d8202e', { stripe: '#1c1a22' }), pants: pants('#d8202e', { cuff: '#1c1a22' }), hat: hat(santa.concat(beard)) },
      // an elf in the red; there was a rota
      { shirt: shirt('#d8202e', '#f8f5f0', { stripes: 4, stripe: '#f8f5f0' }), pants: pants('#1f9a4a', { length: 0.6 }), hat: hat(elf('#d8202e', '#1f9a4a')) },
      // a tourist: a loud shirt, shorts, the hat from the gift shop
      { shirt: shirt('#7fd4e8', '#7fd4e8', { decal: 'flowers', sleeves: 0.4 }), pants: pants('#e8d8a8', { length: 0.5 }), hat: hat(santa) },
      // a gingerbread person, iced
      { shirt: shirt('#a8642e', '#a8642e', { stripe: '#fff6ee', weave: 'felt' }), pants: pants('#a8642e', { cuff: '#fff6ee', weave: 'felt' }),
        hat: hat([{ t: 'box', p: [0, 0.1, 0], s: [1.6, 0.2, 1.54], c: '#fff6ee' }, { t: 'sph', p: [0, 0.4, 0], s: [0.5, 0.5, 0.5], c: '#d8202e' },
                  { t: 'sph', p: [0, -1.9, 0.6], s: [0.3, 0.3, 0.2], c: '#d8202e' }, { t: 'sph', p: [0, -2.5, 0.6], s: [0.3, 0.3, 0.2], c: '#1f9a4a' }]) },
      // a nutcracker off the parade
      { shirt: shirt('#2450b0', '#2450b0', { decal: 'chevron', stripe: '#f5b92c' }), pants: pants('#f8f5f0', { cuff: '#1c1a22' }),
        hat: hat([{ t: 'cyl', p: [0, 0.75, 0], s: [1.5, 1.5, 1.46], c: '#1c1a22' }, { t: 'cyl', p: [0, 0.1, 0], s: [1.62, 0.24, 1.58], c: '#f5b92c' },
                  { t: 'box', p: [0, 0.8, 0.76], s: [0.5, 0.6, 0.1], c: '#f5b92c', m: 'metal' }, { t: 'box', p: [0, 1.75, 0.3], s: [0.3, 0.7, 0.3], c: '#d8202e' }]) },
      // a carol singer: the scarf, the bonnet, the songbook round their neck
      { shirt: shirt('#7a2a4a', '#7a2a4a', { weave: 'knit' }), pants: pants('#3a2a4a'),
        hat: hat([{ t: 'cyl', p: [0, 0.1, -0.1], s: [1.8, 0.5, 1.7], c: '#e8d9b8' }, { t: 'box', p: [0, 0.0, 0.8], s: [1.7, 0.3, 0.5], c: '#e8d9b8', r: [-0.4, 0, 0] },
                  { t: 'cyl', p: [0, -1.42, 0], s: [1.5, 0.4, 1.4], c: '#1f9a4a' }, { t: 'box', p: [0, -2.2, 0.68], s: [0.9, 0.7, 0.12], c: '#f8f5f0' }]) }
    ]);
  }

  // ==== arrival and picture ====
  // (short stand-ins: the arrival scene and the world-page picture go here)
  var Intro = global.AreaIntro;
  if (Intro) {
    Intro.register('yuletown', {
      tagline: 'It is the middle of July. They all want to see Santa.',
      accent: '#ff5a5a',
      cues: [[0.2, 'll_yuletown_flat', 0.9]],
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var K = Intro.kit, g = ctx.createLinearGradient(0, 0, 0, K.VH);
        g.addColorStop(0, '#33228a'); g.addColorStop(1, '#b23f78');
        ctx.fillStyle = g; ctx.fillRect(0, 0, K.VW, K.VH);
        for (var i = 0; i < 40; i++) {
          ctx.fillStyle = 'rgba(255,255,255,0.8)';
          ctx.fillRect((i * 197) % K.VW, (i * 83 + t * 60 * (1 + i % 3)) % K.VH, 6, 6);
        }
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('ll_yuletown', {
      camera: [[26, 18, 44], [0, 9, -10], 60],
      sky: { top: '#33228a', horizon: '#b23f78', sun: [-0.4, 0.8, -0.45], clouds: 0.3, tint: '#ffc49a' },
      build: function (parts, k) {
        k.box([0, -0.5, 0], [260, 1, 260], '#cfc3d6', { st: 1 });
        for (var i = 0; i < 5; i++) k.box([0, 4 + i * 5, -14], [22 - i * 4, 4, 22 - i * 4], i % 2 ? '#1d7040' : '#2a8a50');
        k.horde(8, -20, 0, 20, 14, 0.2, 'yuletown', 12);
      }
    });
  }
})(window);
