/* Jetway Terminal (Prop Panic): its sounds, its patterns and posters, its
   moving scenery, the client half of the security sweep, its arrival scene
   and its world-page picture.  The place is app/game/maps/events/prop_panic/
   airport.py (every rig below is one of its b.rig lines), the rules are
   app/game/worlds/area_rules/prop_panic/airport.py. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, PI = Math.PI;
  var ORANGE = '#f2722a', TURQ = '#1eb4ae', VIOLET = '#5a3a92', YELLOW = '#ffc83a', PINK = '#ff7ab0', WHITE = '#f6f3ef';
  var DARK = '#2c2e3a', STEEL = '#8c94a2', CHROME = '#cfd4dc', RED = '#e0342a', BLACK = '#16181f', WALNUT = '#7a4a2c';
  var CASES = ['#c8502a', '#2a6a8a', '#8a5a34', '#5a3a92', '#3a7a4a', '#d8a83a', '#a02a3a', '#4a4a5a', '#d8c8a8', '#1e9a94', '#b8703a', '#7a2a5a'];

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    // the tannoy: three bells going up, a click of the microphone
    GA.register('pp_ap_chime', function (vol) {
      [523, 659, 784].forEach(function (f, i) {
        this.later(i * 330, function () {
          this.tone({ type: 'sine', freq: f, freqEnd: f, dur: 1.1, gain: 0.11 * vol });
          this.tone({ type: 'triangle', freq: f * 2, freqEnd: f * 2, dur: 0.5, gain: 0.025 * vol });
        });
      }, this);
    });
    // the flaps of the board going over
    GA.register('pp_ap_flap', function (vol) {
      for (var i = 0; i < 14; i++) {
        this.later(i * 46 + (i % 3) * 9, function () { this.noise({ filter: 'bandpass', freq: 2600, freqEnd: 1700, dur: 0.03, gain: 0.07 * vol }); });
      }
    });
    // the curtain: a hum with an edge on it
    GA.register('pp_ap_hum', function (vol) {
      this.tone({ type: 'sawtooth', freq: 92, freqEnd: 96, dur: 1.5, gain: 0.05 * vol });
      this.tone({ type: 'square', freq: 184, freqEnd: 190, dur: 1.5, gain: 0.02 * vol });
      this.noise({ filter: 'bandpass', freq: 1800, freqEnd: 2400, dur: 1.4, gain: 0.03 * vol });
    });
    // somebody's bones: a rattle down a xylophone
    GA.register('pp_ap_bones', function (vol) {
      [1480, 1244, 1108, 880, 740, 622].forEach(function (f, i) {
        this.later(i * 62, function () { this.tone({ type: 'triangle', freq: f, freqEnd: f * 0.97, dur: 0.12, gain: 0.13 * vol }); });
      }, this);
      this.later(380, function () { this.noise({ filter: 'bandpass', freq: 1900, freqEnd: 700, dur: 0.18, gain: 0.12 * vol }); });
    });
    // through you and out of the other side: a flat, metallic no-comment
    GA.register('pp_ap_clunk', function (vol) {
      this.tone({ type: 'square', freq: 330, freqEnd: 318, dur: 0.16, gain: 0.05 * vol });
      this.tone({ type: 'triangle', freq: 1320, freqEnd: 1290, dur: 0.5, gain: 0.06 * vol });
    });
    GA.register('pp_ap_beep', function (vol) {
      for (var i = 0; i < 3; i++) this.later(i * 190, function () { this.tone({ type: 'square', freq: 1760, freqEnd: 1760, dur: 0.1, gain: 0.05 * vol }); });
    });
    // a jet getting up off the runway, a long way off
    GA.register('pp_ap_takeoff', function (vol) {
      this.noise({ filter: 'lowpass', freq: 160, freqEnd: 620, dur: 5.5, gain: 0.16 * vol });
      this.later(1600, function () { this.noise({ filter: 'bandpass', freq: 500, freqEnd: 180, dur: 5.5, gain: 0.1 * vol }); });
    });
    GA.register('pp_ap_rain', function (vol) { this.noise({ filter: 'highpass', freq: 2600, freqEnd: 3000, dur: 2.2, gain: 0.02 * vol }); });
    GA.register('pp_ap_emu', function (vol) {
      for (var i = 0; i < 4; i++) this.later(i * 210, function () { this.tone({ type: 'sine', freq: 96, freqEnd: 74, dur: 0.16, gain: 0.2 * vol }); });
    });
    GA.register('pp_ap_horn', function (vol) {
      this.tone({ type: 'square', freq: 392, freqEnd: 392, dur: 0.14, gain: 0.05 * vol });
      this.later(200, function () { this.tone({ type: 'square', freq: 392, freqEnd: 392, dur: 0.26, gain: 0.05 * vol }); });
    });
    GA.register('pp_ap_flapbird', function (vol) {
      for (var i = 0; i < 7; i++) this.later(i * 62, function () { this.noise({ filter: 'bandpass', freq: 900, freqEnd: 500, dur: 0.05, gain: 0.12 * vol }); });
    });
  }

  // =================================================== patterns and posters
  var T = global.Textures;
  // what the departures board can say; a letter is the same sign the map's own flap() makes of it, so they share a cell
  var GLYPHS = 'ABCDEFGHIKLMNOPRSTUVWXY0123456789:-/+.\'()', FLAP = '~#20222a~#fff3cf~0.60';
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    var disc = function (c, x, y, r) { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
    var ring = function (c, x, y, r, w) { c.lineWidth = w; c.beginPath(); c.arc(x, y, r, 0, TAU); c.stroke(); };
    var word = function (c, text, x, y, size, colour, font) {
      c.fillStyle = colour; c.font = 'bold ' + size + 'px ' + (font || 'Verdana, sans-serif');
      c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, x, y);
    };
    // ---- underfoot: laid over whatever colour the floor is
    // the lounge's carpet: circles in circles, half of them cut by the next
    paint('airport_carpet', function (c) {
      for (var j = 0; j < 4; j++) for (var i = 0; i < 4; i++) {
        var x = 16 + i * 32, y = 16 + j * 32, k = (i + j) % 2;
        c.fillStyle = k ? 'rgba(255,255,255,0.20)' : 'rgba(60,10,60,0.22)'; disc(c, x, y, 15);
        c.fillStyle = k ? 'rgba(90,20,60,0.24)' : 'rgba(255,235,190,0.26)'; disc(c, x, y, 9);
        c.fillStyle = k ? 'rgba(255,255,255,0.30)' : 'rgba(60,10,60,0.20)'; disc(c, x, y, 4);
      }
    });
    paint('airport_terrazzo', function (c) {
      var cs = ['rgba(242,114,42,0.75)', 'rgba(30,180,174,0.75)', 'rgba(110,80,160,0.6)', 'rgba(255,255,255,0.8)', 'rgba(120,110,120,0.5)', 'rgba(255,200,58,0.75)'];
      for (var i = 0; i < 150; i++) {
        var x = (i * 47.3) % 128, y = (i * 83.9 + i * i * 0.37) % 128, s = 1.4 + (i * 7 % 5) * 0.75;
        c.fillStyle = cs[i % 6]; c.save(); c.translate(x, y); c.rotate(i); c.fillRect(-s, -s * 0.6, s * 2, s * 1.2); c.restore();
      }
      c.strokeStyle = 'rgba(200,160,70,0.65)'; c.lineWidth = 2; c.strokeRect(0.5, 0.5, 127, 127);
    });
    paint('airport_boomerang', function (c) {
      var cs = ['rgba(255,255,255,0.45)', 'rgba(242,114,42,0.55)', 'rgba(30,180,174,0.55)', 'rgba(90,58,146,0.45)'];
      for (var i = 0; i < 13; i++) {
        var x = (i * 41) % 120 + 4, y = (i * 67) % 120 + 4;
        c.save(); c.translate(x, y); c.rotate(i * 1.7); c.strokeStyle = cs[i % 4]; c.lineWidth = 5; c.lineCap = 'round'; c.lineJoin = 'round';
        c.beginPath(); c.moveTo(-10, 6); c.quadraticCurveTo(-1, -9, 10, 5); c.stroke(); c.restore();
      }
    });
    paint('airport_tiles', function (c) {
      for (var j = 0; j < 4; j++) for (var i = 0; i < 4; i++) {
        c.fillStyle = (i + j) % 2 ? 'rgba(255,255,255,0.34)' : 'rgba(40,20,70,0.10)'; c.fillRect(i * 32 + 1, j * 32 + 1, 30, 30);
      }
      c.strokeStyle = 'rgba(70,50,90,0.35)'; c.lineWidth = 2;
      for (var k = 0; k <= 4; k++) { c.beginPath(); c.moveTo(k * 32, 0); c.lineTo(k * 32, 128); c.moveTo(0, k * 32); c.lineTo(128, k * 32); c.stroke(); }
    });
    // poured slabs: joints, patches of tar, rubber, a stain that is nobody's fault
    paint('airport_slab', function (c) {
      c.fillStyle = 'rgba(255,255,255,0.07)'; c.fillRect(0, 0, 64, 64); c.fillRect(64, 64, 64, 64);
      for (var i = 0; i < 60; i++) { c.fillStyle = i % 2 ? 'rgba(20,16,40,0.14)' : 'rgba(255,255,255,0.10)'; c.fillRect((i * 37) % 128, (i * 59) % 128, 2 + i % 3, 1 + i % 2); }
      c.strokeStyle = 'rgba(24,20,44,0.55)'; c.lineWidth = 3; c.strokeRect(1, 1, 126, 126); c.beginPath(); c.moveTo(64, 0); c.lineTo(64, 128); c.moveTo(0, 64); c.lineTo(128, 64); c.stroke();
      c.strokeStyle = 'rgba(20,16,34,0.5)'; c.lineWidth = 2; c.beginPath(); c.moveTo(10, 30); c.lineTo(26, 44); c.lineTo(22, 58); c.moveTo(90, 80); c.lineTo(104, 92); c.lineTo(122, 90); c.stroke();
      c.fillStyle = 'rgba(20,16,40,0.18)'; c.beginPath(); c.ellipse(92, 30, 18, 11, 0.4, 0, TAU); c.fill();
    });
    // ---- on the walls
    paint('airport_blocks', function (c) {
      for (var j = 0; j < 4; j++) for (var i = 0; i < 4; i++) {
        var x = i * 32, y = j * 32, g = c.createRadialGradient(x + 16, y + 16, 2, x + 16, y + 16, 22);
        g.addColorStop(0, 'rgba(255,255,255,0.75)'); g.addColorStop(0.6, 'rgba(255,255,255,0.22)'); g.addColorStop(1, 'rgba(30,0,70,0.35)');
        c.fillStyle = g; c.fillRect(x + 1, y + 1, 30, 30);
        c.strokeStyle = 'rgba(255,255,255,0.5)'; c.lineWidth = 2; c.strokeRect(x + 5, y + 5, 22, 22);
      }
      c.strokeStyle = 'rgba(30,10,60,0.7)'; c.lineWidth = 2;
      for (var k = 0; k <= 4; k++) { c.beginPath(); c.moveTo(k * 32, 0); c.lineTo(k * 32, 128); c.moveTo(0, k * 32); c.lineTo(128, k * 32); c.stroke(); }
    });
    // the side of a case: straps, a lock, corners, one good sticker
    paint('airport_case', function (c) {
      c.fillStyle = 'rgba(0,0,0,0.22)'; c.fillRect(22, 0, 12, 128); c.fillRect(94, 0, 12, 128);
      c.fillStyle = 'rgba(255,220,140,0.9)'; c.fillRect(20, 54, 16, 16); c.fillRect(92, 54, 16, 16); c.fillRect(54, 6, 20, 10);
      c.strokeStyle = 'rgba(0,0,0,0.4)'; c.lineWidth = 5; c.strokeRect(2, 2, 124, 124);
      c.fillStyle = 'rgba(255,255,255,0.85)'; c.save(); c.translate(64, 88); c.rotate(-0.2); c.fillRect(-20, -13, 40, 26); c.fillStyle = 'rgba(224,52,42,0.9)'; c.fillRect(-20, -4, 40, 8); c.restore();
    });
    paint('airport_sticker', function (c) {
      c.fillStyle = TURQ; c.fillRect(0, 0, 128, 128); c.fillStyle = '#ffe9b8'; disc(c, 64, 64, 54); c.fillStyle = ORANGE; disc(c, 64, 64, 40);
      c.fillStyle = '#ffe9b8'; c.beginPath(); c.moveTo(20, 76); c.quadraticCurveTo(50, 44, 64, 62); c.quadraticCurveTo(78, 44, 108, 76); c.quadraticCurveTo(76, 64, 64, 84); c.quadraticCurveTo(52, 64, 20, 76); c.fill();
      word(c, 'HERE', 64, 104, 15, '#3a2668');
    });
    // Marmalade Air's mark: a pair of wings that is also a slice of orange
    paint('airport_wings', function (c) {
      c.fillStyle = '#ffffff'; disc(c, 64, 60, 30); c.fillStyle = '#ffb02a'; disc(c, 64, 60, 25);
      c.strokeStyle = '#ffffff'; c.lineWidth = 3;
      for (var i = 0; i < 8; i++) { c.beginPath(); c.moveTo(64, 60); c.lineTo(64 + Math.cos(i * TAU / 8) * 24, 60 + Math.sin(i * TAU / 8) * 24); c.stroke(); }
      c.fillStyle = '#ffffff';
      [-1, 1].forEach(function (s) { c.beginPath(); c.moveTo(64 + s * 26, 50); c.lineTo(64 + s * 62, 34); c.lineTo(64 + s * 54, 48); c.lineTo(64 + s * 60, 50); c.lineTo(64 + s * 48, 60); c.lineTo(64 + s * 52, 64); c.lineTo(64 + s * 28, 72); c.closePath(); c.fill(); });
      word(c, 'MARMALADE AIR', 64, 106, 13, '#ffffff');
    });
    paint('airport_tail', function (c) {
      c.fillStyle = '#ffe9b8'; disc(c, 64, 64, 50); c.fillStyle = '#ff8a1a'; disc(c, 64, 64, 43); c.strokeStyle = '#ffe9b8'; c.lineWidth = 6;
      for (var i = 0; i < 10; i++) { c.beginPath(); c.moveTo(64, 64); c.lineTo(64 + Math.cos(i * TAU / 10 + 0.2) * 42, 64 + Math.sin(i * TAU / 10 + 0.2) * 42); c.stroke(); }
      c.fillStyle = '#ffe9b8'; disc(c, 64, 64, 8);
    });
    paint('airport_dial', function (c) {
      c.fillStyle = '#fbf7ec'; c.fillRect(0, 0, 128, 128); c.strokeStyle = DARK; ring(c, 64, 66, 52, 5);
      for (var i = 0; i < 21; i++) { var a = PI * 0.75 + i * PI * 1.5 / 20, r = i % 5 ? 42 : 36; c.lineWidth = i % 5 ? 2 : 4; c.beginPath(); c.moveTo(64 + Math.cos(a) * r, 66 + Math.sin(a) * r); c.lineTo(64 + Math.cos(a) * 48, 66 + Math.sin(a) * 48); c.stroke(); }
      word(c, 'TOO', 64, 88, 15, DARK); word(c, 'MUCH', 64, 103, 13, RED);
      c.strokeStyle = RED; c.lineWidth = 5; c.beginPath(); c.moveTo(64, 66); c.lineTo(94, 46); c.stroke(); c.fillStyle = DARK; disc(c, 64, 66, 7);
    });
    paint('airport_airmail', function (c) {
      c.fillStyle = '#f8f2e4'; c.fillRect(0, 0, 128, 128);
      for (var i = -2; i < 18; i++) { c.fillStyle = i % 2 ? RED : '#2a5ab0'; c.beginPath(); c.moveTo(i * 16, 0); c.lineTo(i * 16 + 8, 0); c.lineTo(i * 16 + 2, 14); c.lineTo(i * 16 - 6, 14); c.fill(); c.beginPath(); c.moveTo(i * 16, 114); c.lineTo(i * 16 + 8, 114); c.lineTo(i * 16 + 2, 128); c.lineTo(i * 16 - 6, 128); c.fill(); }
      word(c, 'PAR', 64, 46, 26, '#2a5ab0'); word(c, 'AVION', 64, 76, 26, '#2a5ab0');
    });
    paint('airport_trefoil', function (c) {
      c.fillStyle = YELLOW; c.fillRect(0, 0, 128, 128); c.strokeStyle = BLACK; c.lineWidth = 7; c.strokeRect(5, 5, 118, 118); c.fillStyle = BLACK; disc(c, 64, 62, 9);
      for (var i = 0; i < 3; i++) { var a = -PI / 2 + PI / 3 + i * TAU / 3; c.beginPath(); c.arc(64, 62, 42, a, a + PI / 3); c.arc(64, 62, 15, a + PI / 3, a, true); c.fill(); }
      word(c, 'LEAD', 64, 114, 13, BLACK);
    });
    // the seekers' blackboard
    paint('airport_brief', function (c) {
      c.fillStyle = '#24443a'; c.fillRect(0, 0, 128, 128); word(c, 'TODAY WE ARE LOOKING FOR', 64, 14, 8, '#f4f0e0'); word(c, 'THINGS THAT BREATHE', 64, 28, 10, '#ffd86a');
      c.strokeStyle = '#f4f0e0'; c.lineWidth = 2; c.strokeRect(12, 48, 26, 34); c.strokeRect(18, 42, 14, 6); c.strokeRect(54, 48, 26, 34); c.strokeRect(60, 42, 14, 6); c.beginPath(); c.arc(67, 62, 2, 0, TAU); c.moveTo(75, 62); c.arc(75, 62, 2, 0, TAU); c.moveTo(66, 72); c.quadraticCurveTo(70, 76, 76, 71); c.stroke();
      word(c, 'NO', 25, 94, 10, '#f4f0e0'); word(c, 'YES', 67, 94, 10, '#ffd86a'); c.strokeRect(94, 46, 24, 30); c.beginPath(); c.moveTo(94, 50); c.lineTo(118, 74); c.stroke(); word(c, 'VERY', 106, 88, 8, '#f4f0e0'); word(c, 'NO', 106, 98, 8, '#f4f0e0');
      word(c, 'METAL IS SUSPICIOUS TOO', 64, 116, 8, '#ff9a8a');
    });
    paint('airport_cloud', function (c) {
      var g = c.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, '#3a8ae0'); g.addColorStop(1, '#bfe6ff'); c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      c.fillStyle = '#ffffff'; [[34, 78, 17], [52, 70, 22], [74, 76, 18], [92, 84, 12], [100, 34, 9], [112, 36, 7], [24, 30, 8]].forEach(function (d) { disc(c, d[0], d[1], d[2]); }); c.fillRect(20, 78, 82, 14);
    });
    var poster = function (name, top, bottom, draw, head, foot, ink) {
      paint(name, function (c) {
        var g = c.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, top); g.addColorStop(1, bottom); c.fillStyle = g; c.fillRect(0, 0, 128, 128);
        draw(c); word(c, head, 64, 14, 13, ink || '#ffffff'); word(c, foot, 64, 118, 9, ink || '#ffffff'); c.strokeStyle = 'rgba(255,255,255,0.8)'; c.lineWidth = 3; c.strokeRect(3, 3, 122, 122);
      });
    };
    poster('airport_post_here', '#ff8a3a', '#ffd86a', function (c) {
      c.fillStyle = '#ffffff'; c.beginPath(); c.moveTo(8, 78); c.quadraticCurveTo(36, 30, 62, 56); c.quadraticCurveTo(90, 30, 120, 78); c.quadraticCurveTo(90, 56, 64, 74); c.quadraticCurveTo(38, 56, 8, 78); c.fill();
      c.fillStyle = TURQ; c.fillRect(0, 84, 128, 22); c.fillStyle = RED; c.beginPath(); c.moveTo(64, 96); c.lineTo(54, 74); c.arc(64, 70, 11, PI * 0.9, PI * 0.1); c.closePath(); c.fill(); c.fillStyle = '#ffffff'; disc(c, 64, 70, 5);
    }, 'VISIT HERE', 'YOU ARE ALREADY LATE');
    poster('airport_post_moon', '#1a1440', '#5a3a92', function (c) {
      c.fillStyle = '#ffffff'; for (var i = 0; i < 26; i++) c.fillRect((i * 47) % 124 + 2, (i * 31) % 84 + 22, 2, 2);
      c.fillStyle = '#fff2c0'; disc(c, 76, 64, 30); c.fillStyle = '#e8d490'; disc(c, 66, 56, 7); disc(c, 88, 72, 9); disc(c, 82, 48, 4);
      c.save(); c.translate(34, 84); c.rotate(0.7); c.fillStyle = ORANGE; c.fillRect(-5, -18, 10, 30); c.beginPath(); c.moveTo(-5, -18); c.lineTo(0, -28); c.lineTo(5, -18); c.fill(); c.fillStyle = '#ffffff'; c.fillRect(-12, 2, 24, 5); c.restore();
    }, 'THE MOON', 'MAYBE NEXT YEAR');
    poster('airport_post_paris', '#2a1e50', '#e88a6a', function (c) {
      c.strokeStyle = '#ffe0a0'; c.lineWidth = 4; c.beginPath(); c.moveTo(46, 104); c.quadraticCurveTo(62, 70, 64, 26); c.quadraticCurveTo(66, 70, 82, 104); c.moveTo(50, 92); c.lineTo(78, 92); c.moveTo(57, 68); c.lineTo(71, 68); c.stroke();
      c.fillStyle = '#ffffff'; disc(c, 26, 52, 9); disc(c, 36, 48, 11); disc(c, 46, 54, 8); c.fillStyle = '#c8402a'; c.fillRect(92, 84, 22, 20); c.fillStyle = '#ffffff'; c.fillRect(92, 84, 5, 20); c.fillRect(102, 84, 5, 20);
    }, 'DINE OUT', 'LE GRAND CHEF. BRING A COAT');
    poster('airport_post_reef', '#0a7a9a', '#4ad8c8', function (c) {
      c.fillStyle = '#ffd86a'; c.fillRect(0, 86, 128, 24); c.fillStyle = '#7a4a2a'; c.save(); c.translate(92, 88); c.rotate(-0.2); c.fillRect(-3, -44, 6, 46); c.restore();
      c.fillStyle = '#2a8a4a'; for (var i = 0; i < 5; i++) { c.save(); c.translate(84, 42); c.rotate(-0.4 + i * 1.15); c.beginPath(); c.ellipse(13, 0, 15, 5, 0, 0, TAU); c.fill(); c.restore(); }
      c.fillStyle = RED; c.beginPath(); c.arc(34, 84, 18, PI, 0); c.fill(); c.fillStyle = '#ffffff'; c.beginPath(); c.moveTo(34, 84); c.arc(34, 84, 18, PI * 1.33, PI * 1.66); c.fill(); c.fillRect(33, 84, 3, 16); c.fillStyle = '#ffffff'; disc(c, 104, 30, 9);
    }, 'PLUNDER BAY', 'RETURN FARES FROM ONE PARROT');
    paint('airport_smile', function (c) {
      c.fillStyle = '#ffb86a'; c.fillRect(0, 0, 128, 128); c.fillStyle = '#ffffff'; c.beginPath(); c.moveTo(20, 56); c.quadraticCurveTo(64, 70, 108, 56); c.quadraticCurveTo(98, 98, 64, 98); c.quadraticCurveTo(30, 98, 20, 56); c.fill();
      c.strokeStyle = RED; c.lineWidth = 6; c.stroke(); c.lineWidth = 2; c.strokeStyle = '#c8b8a8'; for (var i = 0; i < 7; i++) { c.beginPath(); c.moveTo(32 + i * 11, 62); c.lineTo(36 + i * 9.5, 94); c.stroke(); }
      word(c, 'SMILE', 64, 24, 24, '#3a2668'); word(c, 'THEY CAN SMELL FEAR', 64, 114, 9, '#3a2668');
    });
    // the Quiet Room's three windows
    [['#ffb02a', '#f2722a', 0], ['#1eb4ae', '#2a5ab0', 1], ['#ff7ab0', '#8a3ae0', 2]].forEach(function (w, n) {
      paint('airport_glass' + (n + 1), function (c) {
        var cs = [w[0], w[1], '#ffe9a8', '#c8f0ff', '#e0342a', '#7a5ad0', '#4ad86a'];
        for (var i = 0; i < 14; i++) for (var j = 0; j < 2; j++) { var a0 = i * TAU / 14, a1 = a0 + TAU / 14; c.fillStyle = cs[(i * (j + 1) + n * 2) % 7]; c.beginPath(); c.moveTo(64, 50); c.arc(64, 50, j ? 120 : 46, a0, a1); c.closePath(); c.globalCompositeOperation = j ? 'destination-over' : 'source-over'; c.fill(); }
        c.globalCompositeOperation = 'source-over'; c.fillStyle = '#fff6d8'; disc(c, 64, 50, 24);
        c.save(); c.translate(64, 52); c.rotate([0, -0.5, 0.5][n]); c.fillStyle = '#ffffff'; c.strokeStyle = BLACK; c.lineWidth = 3;
        c.beginPath(); c.moveTo(0, -34); c.lineTo(5, -14); c.lineTo(38, 8); c.lineTo(38, 15); c.lineTo(5, 6); c.lineTo(4, 24); c.lineTo(14, 32); c.lineTo(0, 30); c.lineTo(-14, 32); c.lineTo(-4, 24); c.lineTo(-5, 6); c.lineTo(-38, 15); c.lineTo(-38, 8); c.lineTo(-5, -14); c.closePath(); c.fill(); c.stroke(); c.restore();
        c.strokeStyle = BLACK; c.lineWidth = 3; for (var k = 0; k < 14; k++) { c.beginPath(); c.moveTo(64 + Math.cos(k * TAU / 14) * 46, 50 + Math.sin(k * TAU / 14) * 46); c.lineTo(64 + Math.cos(k * TAU / 14) * 130, 50 + Math.sin(k * TAU / 14) * 130); c.stroke(); }
        ring(c, 64, 50, 46, 3); c.lineWidth = 6; c.strokeRect(2, 2, 124, 124);
      });
    });
    paint('airport_doors', function (c) {
      c.fillStyle = 'rgba(90,58,146,0.25)'; for (var i = 0; i < 8; i++) c.fillRect(i * 16, 0, 7, 128); c.strokeStyle = 'rgba(40,20,70,0.6)'; c.lineWidth = 4; c.strokeRect(2, 2, 124, 124);
      c.fillStyle = YELLOW; c.fillRect(0, 100, 128, 14); c.fillStyle = BLACK; for (var k = 0; k < 9; k++) { c.beginPath(); c.moveTo(k * 16, 100); c.lineTo(k * 16 + 8, 100); c.lineTo(k * 16, 114); c.lineTo(k * 16 - 8, 114); c.fill(); }
      word(c, '1', 64, 50, 58, VIOLET);
    });
    // where Marmalade Air flies: everywhere else there is to play
    paint('airport_map', function (c) {
      c.fillStyle = '#2a6a9a'; c.fillRect(0, 0, 128, 128); c.fillStyle = '#ffd88a';
      [[[8, 26], [34, 18], [44, 34], [36, 56], [24, 60], [14, 44]], [[30, 70], [44, 72], [42, 96], [34, 108], [28, 90]], [[58, 24], [80, 18], [116, 26], [118, 44], [96, 56], [84, 48], [62, 44]], [[60, 52], [78, 54], [80, 78], [70, 92], [60, 72]], [[96, 82], [116, 78], [118, 94], [102, 98]]].forEach(function (pts) { c.beginPath(); pts.forEach(function (p, i) { c[i ? 'lineTo' : 'moveTo'](p[0], p[1]); }); c.closePath(); c.fill(); });
      c.strokeStyle = ORANGE; c.lineWidth = 2; [[26, 38, 70, 34], [70, 34, 108, 88], [26, 38, 36, 88], [70, 34, 68, 72], [70, 34, 106, 36]].forEach(function (l) { c.beginPath(); c.moveTo(l[0], l[1]); c.quadraticCurveTo((l[0] + l[2]) / 2, Math.min(l[1], l[3]) - 16, l[2], l[3]); c.stroke(); });
      c.fillStyle = '#ffffff'; [[26, 38], [70, 34], [108, 88], [36, 88], [68, 72], [106, 36]].forEach(function (p) { disc(c, p[0], p[1], 4); }); word(c, 'HERE', 84, 30, 9, RED); word(c, 'WE ALSO FLY TO WORK', 64, 118, 9, '#ffffff');
    });
    paint('airport_weather', function (c) {
      c.fillStyle = '#e8f4fb'; c.fillRect(0, 0, 128, 128); c.strokeStyle = '#5a8ab0'; c.lineWidth = 2; for (var i = 0; i < 5; i++) { c.beginPath(); c.ellipse(46, 54, 10 + i * 11, 7 + i * 9, 0.4, 0, TAU); c.stroke(); }
      word(c, 'LOW', 46, 54, 9, RED); word(c, 'LOWER', 96, 92, 9, RED); c.fillStyle = '#2a5ab0'; for (var k = 0; k < 6; k++) { c.beginPath(); c.moveTo(70 + k * 9, 26 + k * 3); c.lineTo(78 + k * 9, 29 + k * 3); c.lineTo(72 + k * 9, 36 + k * 3); c.fill(); } word(c, 'TODAY: WET. LATER: WET', 64, 117, 8, '#2a3a5a');
    });
    paint('airport_dials', function (c) {
      c.fillStyle = '#20242e'; c.fillRect(0, 0, 128, 128);
      for (var j = 0; j < 3; j++) for (var i = 0; i < 4; i++) { var x = 17 + i * 31, y = 20 + j * 42; c.fillStyle = '#0c0e14'; disc(c, x, y, 13); c.strokeStyle = ['#8affc8', '#ffd86a', '#ff8a6a', '#8ad8ff'][(i + j) % 4]; ring(c, x, y, 11, 2); c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(i * 2 + j) * 9, y + Math.sin(i * 2 + j) * 9); c.stroke(); c.fillStyle = ['#ff5a4a', '#4ad86a', '#ffc83a'][(i + j) % 3]; c.fillRect(x - 3, y + 17, 6, 4); }
    });
    paint('airport_paper', function (c) {
      c.fillStyle = '#f4efe2'; c.fillRect(0, 0, 128, 128); word(c, 'THE DAILY', 64, 14, 13, BLACK); word(c, 'DELAY', 64, 34, 24, BLACK); c.fillStyle = '#8a8478'; c.fillRect(10, 52, 50, 40); c.fillStyle = '#c8c0b0';
      for (var i = 0; i < 10; i++) { c.fillRect(66, 52 + i * 7, 52 - (i % 3) * 8, 3); if (i > 5) c.fillRect(10, 52 + i * 7, 50 - (i % 2) * 10, 3); } word(c, 'EMU STILL AT LARGE', 64, 46, 8, RED);
    });
    // towers by the airport road with somebody still in
    paint('airport_city', function (c) { for (var j = 0; j < 12; j++) for (var i = 0; i < 6; i++) if ((i * 7 + j * 11 + i * j) % 5 < 2) { c.fillStyle = (i + j) % 3 ? '#ffe0a0' : '#ffc070'; c.fillRect(i * 21 + 4, j * 10 + 3, 11, 5); } else { c.fillStyle = 'rgba(36,26,74,1)'; c.fillRect(i * 21 + 1, j * 10, 21, 10); } });
    // what the scanner sees in a bag: shoes, a toothbrush, a duck -- somebody
    [function (c) { c.fillRect(20, 76, 34, 14); c.fillRect(20, 58, 14, 20); c.fillRect(66, 76, 34, 14); c.fillRect(66, 58, 14, 20); },
     function (c) { c.save(); c.translate(64, 64); c.rotate(-0.5); c.fillRect(-46, -4, 84, 8); c.fillRect(-46, -14, 24, 12); c.restore(); c.fillRect(70, 84, 30, 18); },
     function (c) { disc(c, 58, 76, 24); disc(c, 82, 50, 15); c.fillRect(92, 48, 18, 7); },
     function (c) { disc(c, 64, 42, 17); c.fillRect(50, 60, 28, 30); c.fillRect(34, 82, 26, 12); c.fillRect(68, 82, 26, 12); c.fillRect(34, 62, 10, 22); c.fillRect(84, 62, 10, 22); c.fillStyle = '#eaffd8'; disc(c, 57, 40, 4); disc(c, 71, 40, 4); }].forEach(function (draw, n) {
      paint('airport_scan' + n, function (c) {
        c.fillStyle = n === 3 ? '#3a7a3a' : '#2a6a5a'; c.fillRect(0, 0, 128, 128); c.fillStyle = 'rgba(180,255,190,0.35)'; c.fillRect(8, 22, 112, 92); c.fillRect(44, 12, 40, 10); c.fillStyle = n === 3 ? '#f08a2a' : '#1a3aa0'; draw(c);
        c.fillStyle = 'rgba(0,0,0,0.16)'; for (var i = 0; i < 22; i++) c.fillRect(0, i * 6, 128, 2);
      });
    });
  }

  // =============================================================== helpers
  var Rigs = global.Rigs, PP = global.PPRigs;
  // the sweep's curtain as everybody's screen has it: where it is (the
  // world's x), which way it goes; rigs turn people to bones as it passes
  var SWEEP = { on: false, axis: 0, x: 0, dir: 1 };
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, wander = Rigs.wander, clamp = Rigs.clamp, point = Rigs.point;
    var MQ = function () { return global.Mannequin; };
    var seg = function (t, a, b) { return clamp((t - a) / (b - a), 0, 1); };
    var smooth = function (k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
    var lerp = function (a, b, k) { return a + (b - a) * k; };
    // is a world point close enough to the eye to be worth drawing?
    var nigh = function (pen, p, far) { return !pen.eye || pen.away(p) < far; };
    var sound = function (ctx, name, p, vol) { if (ctx && ctx.sound) ctx.sound(name, p, vol); };
    var twistPhase = function (ctx) { var w = ctx && ctx.twist ? ctx.twist() : null; return w && w.kind === 'xray' ? w.phase : ''; };

    /* A line through points to travel along: ``at(s)`` is where you are after
       ``s`` units, which way it goes there and how steeply. */
    var track = function (pts, loop) {
      var legs = [], total = 0;
      var n = loop ? pts.length : pts.length - 1;
      for (var i = 0; i < n; i++) {
        var a = pts[i], b = pts[(i + 1) % pts.length];
        var L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
        if (L < 1e-4) continue;
        legs.push({ a: a, b: b, L: L, at: total, yaw: Math.atan2(b[0] - a[0], b[2] - a[2]),
                    pitch: -Math.atan2(b[1] - a[1], Math.hypot(b[0] - a[0], b[2] - a[2])) });
        total += L;
      }
      return {
        length: total,
        at: function (s) {
          s = loop ? ((s % total) + total) % total : clamp(s, 0, total - 1e-3);
          var lo = 0, hi = legs.length - 1;
          while (lo < hi) { var m = (lo + hi + 1) >> 1; if (legs[m].at <= s) lo = m; else hi = m - 1; }
          var g = legs[lo], k = (s - g.at) / g.L, yaw = g.yaw;
          // round the corners rather than at them
          var turn = Math.min(2.2, g.L / 2), next = legs[lo + 1] || (loop ? legs[0] : null), prev = legs[lo - 1] || (loop ? legs[legs.length - 1] : null);
          var left = g.L - (s - g.at), gone = s - g.at;
          if (next && left < turn) yaw = Rigs.approachAngle(g.yaw, g.yaw + PP.wrap(next.yaw - g.yaw) / 2, 1, (1 - left / turn) * 4);
          else if (prev && gone < turn) yaw = Rigs.approachAngle(g.yaw, g.yaw + PP.wrap(prev.yaw - g.yaw) / 2, 1, (1 - gone / turn) * 4);
          return { p: [lerp(g.a[0], g.b[0], k), lerp(g.a[1], g.b[1], k), lerp(g.a[2], g.b[2], k)], yaw: yaw, pitch: g.pitch };
        }
      };
    };

    /* Somebody's bones, standing on the frame: what the curtain shows of a
       person.  ``look`` is the colour, ``a`` how solid, ``s`` the size. */
    var bones = function (pen, f, o) {
      o = o || {};
      var c = o.c || '#d8ffe0', a = o.a === undefined ? 0.95 : o.a, m = { m: 'neon', a: a }, t = o.t || 0;
      var g = o.s ? child(f, [0, 0, 0], 0, 0, 0, o.s) : f, w = o.walk || 0;
      var h = child(g, [0, 4.7, 0], 0, o.turn || 0, o.tilt || 0);
      pen.part(h, 'box', [0, 0.12, 0], [0.96, 0.9, 0.92], c, m);
      pen.part(h, 'box', [0, -0.46, 0.1], [0.66, 0.24, 0.7], c, m);
      pen.part(h, 'box', [-0.22, 0.12, 0.47], [0.26, 0.3, 0.06], '#0a2a18', { m: 'neon', a: a });
      pen.part(h, 'box', [0.22, 0.12, 0.47], [0.26, 0.3, 0.06], '#0a2a18', { m: 'neon', a: a });
      pen.part(h, 'box', [0, -0.2, 0.47], [0.5, 0.1, 0.06], '#0a2a18', { m: 'neon', a: a });
      pen.part(g, 'box', [0, 3.0, -0.1], [0.22, 2.3, 0.22], c, m);
      for (var i = 0; i < 4; i++) pen.part(g, 'box', [0, 3.72 - i * 0.36, 0], [1.66 - i * 0.16, 0.16, 0.66], c, m);
      pen.part(g, 'box', [0, 4.0, 0], [2.3, 0.18, 0.26], c, m);
      pen.part(g, 'box', [0, 2.0, 0], [1.2, 0.4, 0.5], c, m);
      [-1, 1].forEach(function (s) {
        var arm = child(g, [s * 1.2, 3.95, 0], (o.up ? -2.6 : 0) + Math.sin(w + (s > 0 ? PI : 0)) * 0.5, 0, s * (o.up ? 0.3 + Math.sin(t * 11) * 0.12 : 0.12));
        pen.part(arm, 'box', [0, -0.5, 0], [0.18, 0.9, 0.18], c, m); pen.part(arm, 'box', [0, -1.46, 0], [0.16, 0.86, 0.16], c, m); pen.part(arm, 'box', [0, -2.02, 0], [0.3, 0.26, 0.2], c, m);
        var leg = child(g, [s * 0.46, 1.9, 0], Math.sin(w + (s > 0 ? 0 : PI)) * 0.5, 0, 0);
        pen.part(leg, 'box', [0, -0.45, 0], [0.24, 0.84, 0.24], c, m); pen.part(leg, 'box', [0, -1.34, 0], [0.2, 0.8, 0.2], c, m); pen.part(leg, 'box', [0, -1.8, 0.14], [0.32, 0.16, 0.66], c, m);
      });
    };

    /* One of the map's mannequins -- or, for the moment the curtain is going
       through them, what is inside. */
    var folk = function (pen, f, o) {
      if (!MQ() || !PP) return null;
      if (SWEEP.on && Math.abs(f.p[SWEEP.axis || 0] - SWEEP.x) < 2.2) { bones(pen, f, { s: o.scale, a: 0.95 }); return null; }
      return PP.person(pen, f, o);
    };
    var idle = function (t, seed, more) { var M = MQ(); return M ? M.merge(M.idle(t, seed), { t: t, seed: seed }, more) : {}; };

    // hats and things the terminal's people have about them
    if (PP) {
      var peaked = function (c) { return function (pen, top) {
        pen.part(top, 'cyl', [0, -0.16, 0], [1.9, 0.4, 1.84], c); pen.part(top, 'cyl', [0, 0.16, -0.04], [2.16, 0.24, 2.1], c); pen.part(top, 'box', [0, -0.32, 0.98], [1.3, 0.1, 0.6], BLACK, { rx: 0.25 }); pen.part(top, 'box', [0, 0.0, 0.94], [0.44, 0.34, 0.08], '#e0b040', { m: 'metal' });
      }; };
      PP.HATS.ap_pilot = peaked('#24305a');
      PP.HATS.ap_officer = peaked('#3a4a6a');
      PP.HATS.ap_crew = function (pen, top, o) { pen.part(top, 'cyl', [0, 0.02, -0.1], [1.34, 0.5, 1.34], o.hatColour || ORANGE); pen.part(top, 'box', [0.4, 0.2, 0.44], [0.3, 0.3, 0.1], '#e0b040', { m: 'metal' }); };
      PP.HATS.ap_ears = function (pen, top) { [-1, 1].forEach(function (s) { pen.part(top, 'cyl', [s * 0.84, -0.7, 0], [0.8, 0.34, 0.8], YELLOW, { rz: PI / 2 }); }); pen.part(top, 'rbox', [0, 0.05, 0], [1.7, 0.14, 0.3], BLACK); };
      PP.PROPS.ap_wand = function (pen, h, o) { pen.part(h, 'cyl', [0, 0, 0.1], [0.24, 0.24, 0.7], BLACK, { rx: PI / 2 }); pen.part(h, 'box', [0, 0, 1.25], [0.3, 0.3, 1.7], o.propColour || '#ff6a2a', { m: 'neon' }); };
      PP.PROPS.ap_case = function (pen, h, o) { pen.part(h, 'rbox', [0, -1.0, 0.1], [0.56, 1.3, 1.9], o.propColour || ORANGE); pen.part(h, 'box', [0, -0.3, 0.1], [0.16, 0.2, 0.6], BLACK); };
      PP.PROPS.ap_roller = function (pen, h, o) { var g = child(h, [0, 0, 0], 0.5, 0, 0); pen.part(g, 'box', [0, -0.9, -0.1], [0.5, 1.8, 0.08], CHROME, { m: 'metal' }); pen.part(g, 'rbox', [0, -2.4, -0.1], [1.2, 1.7, 0.8], o.propColour || TURQ); };
      PP.PROPS.ap_net = function (pen, h) { pen.part(h, 'box', [0, 0.2, 1.4], [0.14, 0.14, 3.2], WALNUT, { rx: -0.3 }); pen.part(h, 'torus', [0, 1.0, 3.6], [2.0, 0.2, 2.0], STEEL, { m: 'metal' }); pen.part(h, 'cone', [0, 0.2, 3.6], [1.8, 1.6, 1.8], '#f4f0e0', { a: 0.6, rx: PI }); };
      PP.PROPS.ap_atomiser = function (pen, h) { pen.part(h, 'rbox', [0, 0.1, 0.2], [0.5, 0.7, 0.4], PINK); pen.part(h, 'cyl', [0, 0.55, 0.2], [0.24, 0.2, 0.24], '#e0b040', { m: 'metal' }); };
    }

    // one suitcase, by its number: two or three boxes, facing along the belt
    var bag = function (pen, f, n, fine) {
      var c = CASES[n % CASES.length], w = 1.5 + hash(n * 3.3) * 1.3, h = 1.0 + hash(n * 7.1) * 1.1, d = 2.0 + hash(n * 5.9) * 1.2, y = h / 2;
      var g = child(f, [0, 0, 0], 0, (hash(n * 1.7) - 0.5) * 0.5, 0);
      pen.part(g, 'box', [0, y, 0], [w, h, d], c);
      if (!fine) return;
      pen.part(g, 'box', [0, y, d * 0.24], [w + 0.06, h + 0.06, 0.2], n % 3 ? '#3a2a1c' : '#f4e8c8');
      pen.part(g, 'box', [0, y, -d * 0.24], [w + 0.06, h + 0.06, 0.2], n % 3 ? '#3a2a1c' : '#f4e8c8');
      pen.part(g, 'box', [w / 2 + 0.08, y, 0], [0.14, 0.2, 0.7], BLACK);
      if (n % 4 === 0) pen.part(g, 'box', [0, y * 2 + 0.03, 0.1], [0.6, 0.05, 0.6], '#ffffff', { dec: 'airport_sticker' });
    };

    // ============================================================ the board
    /* The split-flap board over the information desk: eight flights, every
       letter a flap of its own.  A row that changes clatters through the
       alphabet on its way; while security sweeps it says so instead. */
    var FLIGHTS = [
      ["18:05", "GRANDMA'S COTTAGE", 'MA 101', '14', 'MIND THE CAT'], ['18:10', 'LE GRAND CHEF', 'MA 212', '15', 'NOW EATING'], ['18:15', 'HERE', 'MA 000', '13', 'DELAYED'],
      ['18:20', 'STARLIGHT ORBITAL', 'MA 2001', '14', 'GOING UP'], ['18:30', 'NOWHERE IN PARTICULAR', 'MA 404', '13.5', 'BOARDING'], ['18:40', 'PLUNDER BAY', 'MA 7C', '15', 'HIGH TIDE'],
      ['18:45', 'THE GRAND MERIDIAN', 'MA 12', '14', 'ONE SHORT'], ["18:55", "DRAGON'S ROOST", 'MA 6', '15', 'SINGED'], ['19:00', 'RED CENTRE', 'MA 40C', '13', 'STILL WARM'],
      ['19:10', 'HOLLOWMERE', 'MA 9 3/4', '14', 'BY BROOM'], ['19:15', 'THE MOON', 'MA 69', '-', 'MAYBE NEXT YEAR'], ['19:25', 'BAYOU FIFOLET', 'MA 88', '15', 'IN THE FOG'],
      ['19:30', 'CANDY CLOUDS', 'MA 31', '14', 'STICKY'], ['19:40', 'HARROW MAIN STREET', 'MA 13', '13', 'NO RETURNS'], ['19:50', 'HERE (AGAIN)', 'MA 000', '13', 'DELAYED'], ['20:05', 'HOME', 'MA 1', 'ANY', 'WHENEVER YOU LIKE']];
    var COLS = [5, 21, 8, 4, 15], WIDE = 57;
    var flightLine = function (f) { var s = ''; for (var i = 0; i < 5; i++) { s += (f[i] + '                          ').slice(0, COLS[i]) + ' '; } return s; };
    var centred = function (s) { var pad = Math.floor((WIDE - s.length) / 2); return (new Array(pad + 1).join(' ') + s + new Array(WIDE).join(' ')).slice(0, WIDE); };
    Rigs.register('airport_board', function (spec, ctx) {
      var W = spec.w || 35, H = spec.h || 10, rows = 9, cw = W / WIDE, rh = H / rows;
      var said = [], was = [], turned = [], heard = 0;
      for (var r = 0; r < rows; r++) { said.push(''); was.push(''); turned.push(-9); }
      var text = function (row, t) {
        var phase = twistPhase(ctx);
        if (phase === 'warn' || phase === 'on') {
          return centred(['', '* * *  SECURITY SWEEP  * * *'.replace(/\*/g, '-'), '', phase === 'warn' ? 'PLEASE HAVE YOUR BELONGINGS READY' : 'THE GREEN LIGHT IS PERFECTLY SAFE', phase === 'warn' ? 'AND BE MADE OF METAL IF YOU CAN' : 'FOR LUGGAGE', '', 'ALL FLIGHTS ARE STILL LATE', '', ''][row]);
        }
        if (row === 0) return flightLine(['TIME', 'GOING TO', 'FLIGHT', 'GATE', 'OR SO THEY SAY']);
        return flightLine(FLIGHTS[(row - 1 + Math.floor(t / 11 + row * 0.13) * 3) % FLIGHTS.length]);
      };
      return {
        radius: 40,
        draw: function (pen, t) {
          // (it hangs with its back to security: from that side there is nothing to draw)
          if (!nigh(pen, spec.p, 120) || (pen.eye && pen.eye[2] < spec.p[2] - 1)) return;
          var f = frame(spec.p, spec.yaw || 0, 1), rolling = false;
          for (var r = 0; r < rows; r++) {
            var now = text(r, t);
            if (now !== said[r]) { was[r] = said[r]; said[r] = now; turned[r] = t; }
            var y = H / 2 - (r + 0.5) * rh, since = t - turned[r];
            pen.part(f, 'box', [0, y, 0.02], [W, rh * 0.88, 0.04], r ? '#0c0d12' : '#8a5a1a');
            pen.part(f, 'box', [0, y, 0.13], [W, 0.05, 0.02], '#0c0d12');
            for (var c = 0; c < WIDE; c++) {
              var ch = now.charAt(c), settle = 0.25 + c * 0.022 + hash(r * 57 + c) * 0.55, tilt = 0;
              if (since < settle) {
                rolling = true;
                if (ch === ' ' && (was[r].charAt(c) || ' ') === ' ' && hash(c * 3 + r) > 0.35) continue;
                var k = t * 17 + c * 0.37 + r;
                ch = GLYPHS.charAt(Math.floor(hash(Math.floor(k) + c * 13 + r * 7) * 33));
                tilt = (k % 1) * 0.9;
              }
              if (ch === ' ' || GLYPHS.indexOf(ch) < 0) continue;
              pen.part(f, 'box', [(c + 0.5) * cw - W / 2, y, 0.08], [cw * 0.9, rh * 0.84, 0.06], r === 0 ? YELLOW : '#20222a', { dec: 't~' + ch + FLAP, rx: tilt });
            }
          }
          if (rolling && t - heard > 0.7) { heard = t; sound(ctx, 'pp_ap_flap', spec.p, 0.55); }
        }
      };
    });

    // ============================================================ the globe
    /* A world on a stand, its land in blocks, three little planes going round
       it on their rings; ``water``: it stands in a fountain. */
    Rigs.register('airport_globe', function (spec) {
      var R = spec.r || 3.4, land = [];
      for (var i = 0; i < 26; i++) {
        var la = (hash(i * 2.7) - 0.5) * 2.1, lo = Math.floor(hash(i * 0.9) * 5) * 1.25 + hash(i * 5.3) * 0.9;
        land.push({ la: la, lo: lo, w: R * (0.34 + hash(i * 3.9) * 0.34), h: R * (0.26 + hash(i * 6.1) * 0.3), c: ['#4ab05a', '#5fc46a', '#e8c86a', '#3f9a50'][i % 4] });
      }
      return {
        radius: R + 14,
        draw: function (pen, t) {
          if (!nigh(pen, spec.p, 260)) return;
          var base = frame(spec.p, 0, 1), f = child(base, [0, R + 0.4, 0], 0, 0, 0.41), spin = child(f, [0, 0, 0], 0, t * 0.22, 0);
          pen.part(f, 'sph', [0, 0, 0], [R * 2, R * 2, R * 2], '#2a7ad8');
          for (var i = 0; i < land.length; i++) {
            var d = land[i], g = child(child(spin, [0, 0, 0], 0, d.lo, 0), [0, 0, 0], d.la, 0, 0);
            pen.part(g, 'box', [0, 0, R * 0.955], [d.w, d.h, R * 0.16], d.c);
          }
          pen.part(f, 'cyl', [0, 0, 0], [0.24, R * 2.5, 0.24], '#e0b040', { m: 'metal' });
          pen.part(base, 'torus', [0, R + 0.4, 0], [R * 2.5, R * 0.14, R * 2.5], '#e0b040', { m: 'metal', rx: PI / 2 });
          for (var p = 0; p < 3; p++) {
            var o = child(child(base, [0, R + 0.4, 0], 0.5 - p * 0.55, p * 2.1, 0), [0, 0, 0], 0, t * (0.5 + p * 0.13) + p * 2, 0), q = child(o, [R * 1.28 + p * 0.16, 0, 0], 0, 0, 0);
            pen.part(q, 'box', [0, 0, 0], [0.22, 0.22, 1.2], WHITE); pen.part(q, 'box', [0, 0, -0.06], [1.3, 0.06, 0.34], [ORANGE, TURQ, YELLOW][p]); pen.part(q, 'box', [0, 0.22, 0.5], [0.06, 0.4, 0.24], [ORANGE, TURQ, YELLOW][p]);
          }
          if (spec.water && pen.near) {
            for (var j = 0; j < 40; j++) {
              var a = (j % 8) * TAU / 8 + 0.2, k = (t * 0.8 + j * 0.137) % 1, d2 = 3.2 + k * 4.6, y = 1.6 + Math.sin(k * PI) * 4.4 - k * 1.6;
              pen.part(base, 'box', [Math.cos(a) * d2, y - 1.6, Math.sin(a) * d2], [0.22, 0.5, 0.22], '#c8ecff', { a: 0.75 * (1 - k * 0.5), m: 'glass' });
            }
          }
        }
      };
    });

    // ============================================================ the bags
    /* Cases riding a belt: along ``line_path`` (round and round with
       ``loop``), ``gap`` apart, ``v`` units a second. */
    Rigs.register('airport_bags', function (spec) {
      var line = track(spec.line_path, !!spec.loop), v = spec.v || 4, gap = spec.gap || 5, n = Math.max(1, Math.floor(line.length / gap));
      gap = line.length / n;
      return {
        radius: line.length / 2 + 10,
        draw: function (pen, t) {
          var went = t * v, first = Math.floor(went / gap), part = went - first * gap;
          for (var i = 0; i < n; i++) {
            var id = spec.loop ? i : first - i + 100000, s = spec.loop ? went + i * gap : part + i * gap;
            if (hash(id * 9.7 + (spec.seed || 0)) < (spec.miss || 0.16)) continue;
            var at = line.at(s);
            if (!nigh(pen, at.p, 130)) continue;
            bag(pen, child(frame(at.p, at.yaw, 1), [0, 0.1, 0], at.pitch, 0, 0), Math.floor(hash(id * 3.1 + (spec.seed || 0)) * 997), nigh(pen, at.p, 55));
          }
        }
      };
    });

    // ============================================================ security
    /* The arches' lamps: green to walk through, and round and round in red
       when one of them has beeped. */
    Rigs.register('airport_arches', function (spec, ctx) {
      var rung = -9;
      return {
        radius: 30,
        event: function (kind, msg) { if (kind === 'pp_beep') rung = Rigs.clock(); },
        draw: function (pen, t) {
          if (!nigh(pen, spec.p, 110)) return;
          var hot = t - rung < 2.4;
          (spec.at_xz || []).forEach(function (q, i) {
            var f = frame([q[0], spec.p[1], q[1]], 0, 1);
            [-1, 1].forEach(function (s) {
              for (var k = 0; k < 6; k++) {
                var lit = hot ? (Math.floor(t * 12) + k) % 3 === 0 : (Math.floor(t * 3 + i) + k) % 6 === 0;
                pen.part(f, 'box', [-3.7 + k * 1.48, 9.35, s * 1.24], [0.8, 0.5, 0.08], hot ? (lit ? '#ff4a3a' : '#5a1a14') : (lit ? '#8affa8' : '#1a5a34'), { m: 'neon' });
              }
            });
          });
        }
      };
    });
    /* The operators' screens: bag after bag in false colours, and every so
       often one with somebody in it, who looks at you. */
    Rigs.register('airport_scanner', function (spec) {
      return {
        radius: 12,
        draw: function (pen, t) {
          if (!nigh(pen, spec.p, 60)) return;
          var f = frame(spec.p, spec.yaw || 0, 1), n = spec.n || 3;
          for (var i = 0; i < n; i++) {
            var k = t * 0.32 + i * 0.37, id = Math.floor(k), u = k % 1, pic = hash(id * 5.1 + i) < 0.14 ? 3 : Math.floor(hash(id * 2.3 + i * 7) * 3);
            pen.part(f, 'box', [(i - (n - 1) / 2) * 2.8, 0, 0], [2.3, 1.9, 0.06], '#0c2a20', { m: 'neon' });
            var x = clamp((u - 0.5) * 5.2, -0.5, 0.5);
            pen.part(f, 'box', [(i - (n - 1) / 2) * 2.8 + (u < 0.12 ? -0.5 : u > 0.88 ? 0.5 : 0), 0, 0.05], [u < 0.12 || u > 0.88 ? 1.0 : 2.1, 1.7, 0.04], '#ffffff', { m: 'neon', dec: 'airport_scan' + pic });
          }
        }
      };
    });

    // ============================================================ the clocks
    Rigs.register('airport_clocks', function (spec) {
      var names = spec.names || [];
      return {
        radius: 20,
        draw: function (pen, t) {
          if (!nigh(pen, spec.p, 120)) return;
          var f = frame(spec.p, spec.yaw || 0, 1), gap = spec.gap || 3.8;
          names.forEach(function (n, i) {
            var g = child(f, [(i - (names.length - 1) / 2) * gap, 0.6, 0], 0, 0, 0), m = t / 60 + n[1] * 60, face = child(g, [0, 0, 0.1], 0, 0, 0);
            pen.part(g, 'cyl', [0, 0, 0], [3.0, 0.24, 3.0], WHITE, { rx: PI / 2 }); pen.part(g, 'cyl', [0, 0, 0.06], [2.6, 0.2, 2.6], '#20222a', { rx: PI / 2 });
            for (var k = 0; k < 12; k++) { var a = k * TAU / 12; pen.part(face, 'box', [Math.sin(a) * 1.1, Math.cos(a) * 1.1, 0.08], [0.09, 0.09, 0.03], '#fff3cf'); }
            // (one of them runs backwards, and one is only ever a minute to)
            var dir = n[2] || 1, hour = -(m / 720) * TAU * dir, min = n[2] === 0 ? PI / 30 : -(m / 60) * TAU * dir, sec = -Math.floor(t % 60) / 60 * TAU * (dir || 1);
            pen.part(child(face, [0, 0, 0.12], 0, 0, hour), 'box', [0, 0.32, 0], [0.16, 0.74, 0.04], '#fff3cf');
            pen.part(child(face, [0, 0, 0.15], 0, 0, min), 'box', [0, 0.48, 0], [0.11, 1.06, 0.04], '#fff3cf');
            pen.part(child(face, [0, 0, 0.18], 0, 0, sec), 'box', [0, 0.42, 0], [0.05, 1.2, 0.03], ORANGE, { m: 'neon' });
            pen.part(g, 'box', [0, -2.15, 0.02], [gap - 0.3, 0.9, 0.12], '#20222a', { dec: 't~' + n[0] + '~#20222a~#fff3cf~4.0' });
          });
        }
      };
    });

    // ============================================================ belts you stand on
    /* The moving walkways: treads going by between the glass, the rail going
       with them, and (in the lounge) three people being carried. */
    Rigs.register('airport_walkway', function (spec) {
      var r = spec.belt_rect, along = spec.along || 'x', v = spec.v || 5, len = along === 'x' ? r[1] - r[0] : r[3] - r[2], wide = along === 'x' ? r[3] - r[2] : r[1] - r[0];
      var mid = [(r[0] + r[1]) / 2, spec.p[1], (r[2] + r[3]) / 2], yaw = along === 'x' ? PI / 2 : 0, n = Math.floor(len / 2.4);
      return {
        radius: len / 2 + 6,
        draw: function (pen, t) {
          var f = frame(mid, yaw, 1), off = ((t * v) % 2.4 + 2.4) % 2.4;
          for (var i = 0; i < n; i++) {
            var z = -len / 2 + i * 2.4 + off, p = point(f, [0, 0, z]);
            if (!nigh(pen, p, 70)) continue;
            pen.part(f, 'box', [0, 0.05, z], [wide - 0.5, 0.05, 0.16], '#8a90a0', { m: 'metal' });
            if (i % 4 === 0) { pen.part(f, 'box', [0.35 * (v > 0 ? 1 : -1), 0.06, z + 0.8], [0.9, 0.04, 0.24], YELLOW, { ry: v > 0 ? 0.7 : -0.7 }); pen.part(f, 'box', [-0.35 * (v > 0 ? 1 : -1), 0.06, z + 0.8], [0.9, 0.04, 0.24], YELLOW, { ry: v > 0 ? -0.7 : 0.7 }); }
          }
          for (var k = 0; k < (spec.riders || 0); k++) {
            var s = ((t * v + k * len / spec.riders) % len + len) % len - len / 2, q = point(f, [(k % 2 - 0.5) * 0.9, 0.08, s]);
            if (!nigh(pen, q, 110)) continue;
            folk(pen, frame(q, yaw + (v > 0 ? 0 : PI) + (k === 1 ? 0.5 : 0), 1), idle(t, k * 3.3 + 1, [{ hold: 'ap_roller', holdColour: TURQ }, { holdL: 'newspaper', hold: 'ap_case', aimL: [0.5, 1.5, 1.5] }, { kit: ['backpack'], hat: 'sunhat' }][k % 3]));
          }
        }
      };
    });

    // ============================================================ the tunnel's light
    /* Tubes across the ceiling of the tunnel, every colour there is in a wave
       that runs the length of it, slowly one way and quickly the other. */
    var WHEEL = ['#ff3a5a', '#ff6a3a', '#ffb02a', '#ffe83a', '#a8f03a', '#3af07a', '#2af0d0', '#2ab8ff', '#4a6aff', '#8a4aff', '#d83aff', '#ff3ab8'];
    Rigs.register('airport_neon', function (spec) {
      var r = spec.roof_rect, y = spec.p[1], x0 = r[0], x1 = r[1], n = Math.floor((r[3] - r[2]) / 2.5), w = x1 - x0;
      return {
        radius: 70,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var z = r[2] + (i + 0.5) * (r[3] - r[2]) / n, f = frame([(x0 + x1) / 2, y, z], 0, 1);
            if (!nigh(pen, f.p, 105)) continue;
            var wave = Math.sin(t * 0.9 - i * 0.42), fast = Math.sin(t * 2.6 + i * 0.9) > 0.86;
            for (var k = 0; k < 5; k++) {
              var c = WHEEL[(((Math.floor(t * 1.2 - i * 0.5 + k * 0.8)) % 12) + 12) % 12], bend = Math.sin(i * 0.5 + k * 0.9 + t * 0.35);
              pen.part(f, 'box', [(k - 2) * w / 5, -0.55 - 0.45 * (1 + bend) * 0.9, 0], [w / 5 + 0.12, 0.2, 0.26], fast ? '#ffffff' : c, { m: 'neon', rz: Math.cos(i * 0.5 + k * 0.9 + t * 0.35) * 0.2, a: 0.999 });
            }
            if (i % 2 === 0) { pen.part(f, 'box', [-w / 2 + 0.3, -1.5 + wave * 0.4, 0], [0.16, 0.16, 1.9], '#ffffff', { m: 'neon' }); pen.part(f, 'box', [w / 2 - 0.3, -1.5 - wave * 0.4, 0], [0.16, 0.16, 1.9], '#ffffff', { m: 'neon' }); }
          }
        }
      };
    });

    // ============================================================ aeroplanes
    /* A jet seen from the deck: a tube, a tail in its airline's colour, its
       wings, its windows lit, its lamps. */
    var jet = function (pen, f, c, t, o) {
      o = o || {};
      pen.part(f, 'box', [0, 0, 0], [9, 9, 62], WHITE); pen.part(f, 'box', [0, 0.4, 32.5], [7, 6.4, 6], WHITE); pen.part(f, 'box', [0, 0.2, 36.4], [4.4, 4, 3], WHITE); pen.part(f, 'box', [0, 1.6, -35], [6, 5.4, 10], WHITE);
      pen.part(f, 'box', [0, -0.6, 0], [9.2, 1.4, 61], c); pen.part(f, 'box', [0, 1.5, 2], [9.24, 1.3, 50], '#ffe6a8', { m: 'neon' });
      pen.part(f, 'box', [0, 13, -33], [0.9, 18, 9], c, { rx: -0.45 }); pen.part(f, 'box', [0, 3.4, -36], [25, 0.8, 6], CHROME);
      pen.part(child(f, [4, -2.6, 6], 0, 0.5, 0.06), 'box', [17, 0, 0], [36, 1.0, 9], CHROME, { m: 'metal' }); pen.part(child(f, [-4, -2.6, 6], 0, -0.5, -0.06), 'box', [-17, 0, 0], [36, 1.0, 9], CHROME, { m: 'metal' });
      [-1, 1].forEach(function (s) { pen.part(f, 'box', [s * 14, -4.6, 6], [3.6, 3.6, 8], WHITE); pen.part(f, 'box', [s * 14, -4.6, 10.1], [3, 3, 0.3], BLACK); });
      if (o.gear) { pen.part(f, 'box', [0, -6, 26], [1, 4, 1], STEEL); pen.part(f, 'box', [-4, -6, -3], [1, 4, 3], STEEL); pen.part(f, 'box', [4, -6, -3], [1, 4, 3], STEEL); }
      var blink = (t * 1.1) % 1 < 0.12;
      if (blink) pen.part(f, 'box', [0, 5.2, 4], [1.6, 1.6, 1.6], '#ff3a2a', { m: 'neon' });
      if (o.lamps) { pen.part(f, 'box', [0, -1.6, 38], [3, 1.4, 0.6], '#fffbe0', { m: 'neon' }); pen.part(child(f, [0, -2, 40], 0.06, 0, 0), 'box', [0, -2, 34], [14, 5, 66], '#fff6c8', { m: 'neon', a: 0.07 }); }
    };
    /* The runway's evening: one taking off, one landing, one going home along
       the taxiway, and the lights that run ahead of them. */
    Rigs.register('airport_runway', function (spec, ctx) {
      var cx = spec.p[0], cz = spec.p[2], roared = -99;
      return {
        radius: 2000, at: spec.p,
        draw: function (pen, t) {
          // off to the east
          var u = t % 58, k = u / 24, x = -560 + 1150 * k * k, up = Math.max(0, x - 120);
          if (u < 26) {
            var climb = up > 0 ? Math.min(0.24, up / 700) : 0;
            jet(pen, child(frame([cx + x, 8.4 + up * up / 1700, cz], PI / 2, 1), [0, 0, 0], -climb, 0, 0), ORANGE, t, { lamps: 1, gear: up < 60 });
            if (up <= 20 && x > -480) for (var i = 0; i < 9; i++) { var q = (t * 1.3 + i / 9) % 1, s = 5 + q * 22; pen.r.pushRaw('box', cx + x - 30 - q * 70, 2 + q * 7, cz + (hash(i) - 0.5) * 20, 0, t + i, q, s, s * 0.5, s, Rigs.rgb('#e8dcf4'), 0.34 * (1 - q), 0, 0, 0, null); }
            if (x > -420 && t - roared > 30) { roared = t; if (ctx && ctx.sound2d) ctx.sound2d('pp_ap_takeoff', 0.5); }
          }
          // in from the west, lamps first
          var w = (t + 31) % 58;
          if (w < 30) { var lx = -900 + w * 46, ly = Math.max(0, (-60 - lx) * 0.11); jet(pen, child(frame([cx + lx, 8.4 + ly, cz], PI / 2, 1), [0, 0, 0], ly > 0 ? -0.07 : 0, 0, 0), TURQ, t, { lamps: 1, gear: 1 }); }
          // the taxiway
          var tx = 620 - ((t * 11) % 1240); jet(pen, frame([cx + tx, 8.4, cz + 68], -PI / 2, 1), VIOLET, t, { gear: 1, lamps: 1 });
          // edge lights, and the one that runs
          for (var e = 0; e < 34; e++) { var ex = cx - 660 + e * 40; pen.part(frame([ex, 0.7, cz + 26.4], 0, 1), 'box', [0, 0, 0], [1.1, 1.1, 1.1], '#fff3c8', { m: 'neon' }); pen.part(frame([ex, 0.7, cz - 26.4], 0, 1), 'box', [0, 0, 0], [1.1, 1.1, 1.1], '#fff3c8', { m: 'neon' }); pen.part(frame([ex + 20, 0.5, cz + 77.5], 0, 1), 'box', [0, 0, 0], [0.9, 0.9, 0.9], '#4a8aff', { m: 'neon' }); }
          var run = Math.floor((t * 22) % 30); for (var h = 0; h < 30; h++) if (h === run || h === run - 1) pen.part(frame([cx - 690 - (30 - h) * 13, 1.4, cz], 0, 1), 'box', [0, 0, 0], [3, 2.4, 3], '#ffffff', { m: 'neon' });
        }
      };
    });

    // ============================================================ the jumbo
    /* What moves on the jumbo: its four fans, the red lamp on its back, the
       wipers, and its eyebrows when somebody is on the deck to see them. */
    Rigs.register('airport_jumbo', function (spec) {
      return {
        radius: 110,
        draw: function (pen, t) {
          (spec.fans_path || []).forEach(function (p, i) {
            if (!nigh(pen, p, 170)) return;
            var f = child(frame(p, 0, 1), [0, 0, 0], 0, 0, t * (i % 2 ? 2.4 : -2.1));
            for (var k = 0; k < 9; k++) pen.part(child(f, [0, 0, 0], 0, 0, k * TAU / 9), 'box', [0, 1.6, 0.02], [0.66, 2.9, 0.14], '#9aa2b2', { m: 'metal', ry: 0.5 });
            pen.part(f, 'cyl', [0, 0, 0.2], [1.3, 0.5, 1.3], WHITE, { rx: PI / 2 }); pen.part(f, 'box', [0.3, 0.1, 0.48], [0.5, 0.16, 0.05], ORANGE);
          });
          var top = spec.lamp_p;
          if (top && (t * 1.05) % 1 < 0.16) { pen.part(frame(top, 0, 1), 'box', [0, 0, 0], [1.3, 0.9, 1.3], '#ff3a2a', { m: 'neon' }); pen.part(frame(top, 0, 1), 'box', [0, 0.1, 0], [5, 2.6, 5], '#ff5a3a', { m: 'neon', a: 0.16 }); }
          (spec.tips_path || []).forEach(function (p, i) { pen.part(frame(p, 0, 1), 'box', [0, 0, 0], [0.7, 0.7, 1.2], i ? '#4aff7a' : '#ff3a3a', { m: 'neon' }); });
          // the wipers, each on its own pane of the forehead
          var e = spec.eyes_p;
          if (e && nigh(pen, e, 130)) {
            [-1, 1].forEach(function (s) {
              var g = child(frame([e[0], e[1], e[2]], 0, 1), [s * 2.1, -1.3, 7.5], -0.28, s * 0.12, Math.sin(t * 2.4 + (s > 0 ? 0.5 : 0)) * 0.75);
              pen.part(g, 'box', [0, 1.2, 0.12], [0.14, 2.3, 0.12], BLACK); pen.part(g, 'box', [0, 1.5, 0.05], [0.24, 1.7, 0.06], '#3a3a44');
            });
          }
        }
      };
    });
    Rigs.register('airport_props', function (spec) {
      return {
        radius: 24,
        draw: function (pen, t) {
          if (!nigh(pen, spec.p, 170)) return;
          (spec.at_path || [spec.p]).forEach(function (p, i) {
            // it catches, runs for a while, thinks better of it
            var u = (t * 0.1 + i * 0.17) % 1, go = smooth(seg(u, 0.1, 0.3)) * (1 - smooth(seg(u, 0.7, 0.95))), f = child(frame(p, spec.yaw || 0, 1), [0, 0, 0], 0, 0, t * (1.2 + go * 26) + i);
            pen.part(f, 'box', [0, 0, 0], [0.5, spec.s || 5.4, 0.2], go > 0.6 ? '#b8b0c8' : '#3a2e28', go > 0.6 ? { a: 0.6 } : null); pen.part(f, 'box', [0, 0, 0], [spec.s || 5.4, 0.5, 0.2], go > 0.6 ? '#b8b0c8' : '#3a2e28', go > 0.6 ? { a: 0.6 } : null);
            pen.part(f, 'cyl', [0, 0, 0.2], [0.9, 0.7, 0.9], YELLOW, { rx: PI / 2 });
          });
        }
      };
    });

    // ============================================================ the tower
    /* The radar on the tower's mast, the beacon's two long arms of light
       (white, then green) over the whole airport, the sweep on the scope. */
    Rigs.register('airport_radar', function (spec) {
      return {
        radius: 400,
        draw: function (pen, t) {
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], 0, t * 0.9, 0), g = child(f, [0, 2.0, 0], 0.16, 0, 0);
          pen.part(f, 'box', [0, 0.6, 0], [1.8, 1.4, 1.8], DARK); pen.part(g, 'box', [0, 1.2, 0], [13, 3.4, 0.4], ORANGE); pen.part(g, 'box', [0, 1.2, 0.3], [12.2, 2.6, 0.2], WHITE); pen.part(g, 'box', [0, 1.2, 3.0], [0.4, 0.4, 5.4], STEEL); pen.part(g, 'box', [0, 1.2, 5.6], [1.6, 1.0, 0.6], DARK);
          for (var k = -2; k <= 2; k++) pen.part(g, 'box', [k * 2.6, 1.2, 0.44], [0.2, 2.6, 0.2], STEEL);
          var b = child(frame(spec.p, 0, 1), [0, -2.2, 0], 0, t * 0.42, 0);
          [['#fff8e0', 0], ['#7affa0', PI]].forEach(function (c) { var h = child(b, [0, 0, 0], 0.035, c[1], 0); pen.part(h, 'box', [0, 0, 3.4], [2.4, 1.8, 1.4], c[0], { m: 'neon' }); pen.part(h, 'box', [0, 0, 100], [9, 3.4, 190], c[0], { m: 'neon', a: 0.05 }); pen.part(h, 'box', [0, 0, 60], [4, 1.6, 110], c[0], { m: 'neon', a: 0.07 }); });
          var s = spec.scope_p;
          if (s && nigh(pen, s, 60)) {
            var d = frame(s, 0, 1); [6.4, 4.4, 2.2].forEach(function (r) { pen.part(d, 'torus', [0, 0.02, 0], [r, 0.1, r], '#2aff8a', { m: 'neon', a: 0.5 }); });
            pen.part(child(d, [0, 0.05, 0], 0, t * 1.5, 0), 'box', [0, 0, 1.6], [0.14, 0.05, 3.2], '#8affc0', { m: 'neon' });
            for (var i = 0; i < 5; i++) { var a = i * 1.37 + 0.4, age = ((t * 1.5 - a) % TAU + TAU) % TAU; pen.part(d, 'box', [Math.sin(a) * (1 + i * 0.5), 0.07, Math.cos(a) * (1 + i * 0.5)], [0.3, 0.06, 0.3], i === 3 ? '#ffb02a' : '#8affc0', { m: 'neon', a: Math.max(0.08, 1 - age / 5) }); }
          }
        }
      };
    });

    // ============================================================ on the apron
    /* A luggage train going round and round the stands: a tug with somebody at
       the wheel, three carts that follow in its track. */
    Rigs.register('airport_train', function (spec, ctx) {
      var line = track(spec.round_path, true), v = spec.v || 12, hooted = 0;
      return {
        radius: line.length / 3,
        draw: function (pen, t) {
          var s = t * v + (spec.start || 0);
          for (var i = 0; i < 4; i++) {
            var at = line.at(s - (i ? 2.4 + i * 7.2 : 0));
            if (!nigh(pen, at.p, 260)) continue;
            var f = frame(at.p, at.yaw, 1), bob = Math.sin(t * 13 + i) * 0.04;
            if (!i) {
              pen.part(f, 'box', [0, 1.5 + bob, 0], [3.8, 1.6, 6.2], spec.colour || TURQ); pen.part(f, 'box', [0, 2.8 + bob, 1.5], [3.4, 1.1, 2.8], spec.colour || TURQ); pen.part(f, 'box', [0, 0.7, 0], [4.0, 0.4, 6.4], BLACK);
              [-1, 1].forEach(function (q) { pen.part(f, 'box', [q * 1.1, 2.2, 3.14], [0.7, 0.5, 0.08], '#fff6c8', { m: 'neon' }); [-1, 1].forEach(function (z) { pen.part(child(f, [q * 1.7, 0.75, z * 1.9], s / 0.75, 0, 0), 'box', [0, 0, 0], [0.7, 1.4, 1.4], BLACK); }); });
              if ((t * 2) % 1 < 0.5) pen.part(f, 'box', [1.2, 3.7, -2.4], [0.5, 0.5, 0.5], '#ffb02a', { m: 'neon' });
              folk(pen, child(f, [0, 1.1, -1.4], 0, 0, 0), { sit: 'chair', seat: 1.2, aimL: [0.4, 1.2, 1.5], aimR: [-0.4, 1.2, 1.5], hat: 'ap_ears', t: t, turn: Math.sin(t * 0.6) * 0.3 });
              if (ctx && t - hooted > 13) { hooted = t; sound(ctx, 'pp_ap_horn', at.p, 0.4); }
            } else {
              pen.part(f, 'box', [0, 1.3 + bob, 0], [3.9, 0.3, 5.6], '#5a5e6c'); pen.part(f, 'box', [0, 2.2 + bob, -2.7], [3.9, 1.6, 0.2], YELLOW); pen.part(f, 'box', [0, 2.2 + bob, 2.7], [3.9, 1.6, 0.2], YELLOW); pen.part(f, 'box', [0, 1.0, 3.6], [0.2, 0.2, 1.8], BLACK);
              [-1, 1].forEach(function (q) { [-1, 1].forEach(function (z) { pen.part(child(f, [q * 1.5, 0.55, z * 1.7], s / 0.55, 0, 0), 'box', [0, 0, 0], [0.5, 1.0, 1.0], BLACK); }); });
              for (var b = 0; b < 4; b++) bag(pen, child(f, [(b % 2 - 0.5) * 1.7, 1.46 + bob + (b === 3 ? 0.02 : 0), (b < 2 ? -1.1 : 1.2)], 0, PI / 2, 0), i * 31 + b * 7 + (spec.seed || 0), nigh(pen, at.p, 70));
            }
          }
        }
      };
    });
    /* The marshaller with two lit wands, bringing in an aeroplane nobody else
       can see; the two loaders who throw one suitcase back and forth. */
    Rigs.register('airport_marshal', function (spec) {
      return { radius: 10, draw: function (pen, t) {
        if (!nigh(pen, spec.p, 170)) return;
        var beat = Math.floor(t / 7) % 3, w = Math.sin(t * 3.4), o = idle(t, 4, { hat: 'ap_ears', hold: 'ap_wand', holdL: 'ap_wand', kit: ['vest'] });
        if (beat === 0) { o.la = -2.3 + w * 0.5; o.ra = -2.3 + w * 0.5; o.lx = 0.3; o.rx = 0.3; } else if (beat === 1) { o.la = -1.55; o.lx = 0.1; o.ra = -2.4 + w * 0.6; o.rx = 0.4; } else { o.la = -2.9; o.ra = -2.9; o.lx = -0.28; o.rx = -0.28; }
        folk(pen, frame(spec.p, spec.yaw || 0, 1), o);
      } };
    });
    Rigs.register('airport_loaders', function (spec) {
      return { radius: 14, draw: function (pen, t) {
        if (!nigh(pen, spec.p, 130)) return;
        var q = spec.to_p, yaw = Math.atan2(q[0] - spec.p[0], q[2] - spec.p[2]), u = (t * 0.45) % 2, back = u >= 1, k = u % 1, fly = seg(k, 0.25, 0.8), n = Math.floor(t * 0.225);
        [[spec.p, yaw, back], [q, yaw + PI, !back]].forEach(function (w, i) {
          var throwing = !w[2], heave = throwing ? Math.sin(seg(k, 0, 0.35) * PI) : Math.sin(seg(k, 0.65, 1) * PI), miss = !throwing && hash(n * 3.3 + i) < 0.2;
          folk(pen, frame(w[0], w[1], 1), idle(t, i * 3 + 1, { aimL: [0.5, 0.9 + heave * 1.3, 1.5], aimR: [-0.5, 0.9 + heave * 1.3, 1.5], lean: 0.12 - heave * 0.25, hat: i ? 'hardhat' : 'ap_ears', kit: ['vest'], tilt: miss ? 0.3 : 0 }));
        });
        var a = back ? q : spec.p, b = back ? spec.p : q, p = [lerp(a[0], b[0], fly), a[1] + 2.6 + Math.sin(fly * PI) * 2.6, lerp(a[2], b[2], fly)];
        bag(pen, child(frame(p, yaw, 1), [0, 0, 0], fly * TAU, 0, 0), n * 3 + 1, true);
      } };
    });
    /* An aeroplane's worth of rain: rings opening in the puddles. */
    Rigs.register('airport_puddles', function (spec) {
      var at = spec.at_xz || [];
      return { radius: 260, draw: function (pen, t) {
        for (var i = 0; i < at.length; i++) {
          var q = at[i], y = q[2] === undefined ? spec.p[1] : q[2], p = [q[0], y, q[1]];
          if (!nigh(pen, p, 150)) continue;
          var f = frame(p, hash(i * 3.3) * 3, 1), s = 3 + hash(i * 7.7) * 4;
          pen.part(f, 'cyl', [0, 0.03, 0], [s * 1.5, 0.03, s], '#8a6ad0', { m: 'glass', a: 0.5 }); pen.part(f, 'cyl', [s * 0.5, 0.025, s * 0.2], [s * 0.9, 0.03, s * 0.7], '#8a6ad0', { m: 'glass', a: 0.45 });
          if (!nigh(pen, p, 60)) continue;
          for (var k = 0; k < 4; k++) { var u = (t * 1.1 + k * 0.25 + i * 0.13) % 1, n = Math.floor(t * 1.1 + k * 0.25 + i * 0.13), x = (hash(n * 3.3 + k + i) - 0.5) * s, z = (hash(n * 5.1 + k + i) - 0.5) * s * 0.6, r = 0.2 + u * 1.2; pen.part(f, 'torus', [x, 0.06, z], [r, 0.14, r], '#f0e8ff', { a: 0.6 * (1 - u) }); }
        }
      } };
    });
    // clouds' shadows crossing the concrete
    Rigs.register('airport_shade', function (spec) {
      return { radius: 300, draw: function (pen, t) {
        for (var i = 0; i < 5; i++) { var x = ((t * 7 + i * 97) % 460) - 230, z = spec.p[2] + (hash(i * 3.1) - 0.5) * 120, f = frame([spec.p[0] + x, spec.p[1] + 0.13 + i * 0.012, z], hash(i) * 0.6, 1), a = 0.13 * smooth(seg(x, -230, -170)) * (1 - smooth(seg(x, 170, 230))); pen.part(f, 'cyl', [0, 0, 0], [70 + i * 9, 0.02, 42], '#1a1040', { a: a }); pen.part(f, 'cyl', [22, 0.004, 12], [46, 0.02, 34], '#1a1040', { a: a }); }
      } };
    });
    // the windsock, and how hard it is blowing
    Rigs.register('airport_windsock', function (spec) {
      return { radius: 20, draw: function (pen, t) {
        if (!nigh(pen, spec.p, 240)) return;
        var h = spec.h || 16, f = frame(spec.p, 0, 1); pen.part(f, 'cyl', [0, h / 2, 0], [0.5, h, 0.5], WHITE);
        var g = child(f, [0, h - 0.6, 0], 0, 0.9 + wander(t * 0.6, 3) * 0.5, 0), sag = 0.25 - 0.2 * wander(t, 7);
        for (var i = 0; i < 6; i++) { g = child(g, [0, 0, i ? 1.5 : 0.3], sag * 0.35 + Math.sin(t * 6 - i) * 0.07, Math.sin(t * 4.4 - i * 0.9) * 0.08, 0); var s = 2.1 - i * 0.24; pen.part(g, 'box', [0, 0, 0.75], [s, s, 1.52], i % 2 ? WHITE : ORANGE); }
      } };
    });

    // ============================================================ people
    /* Behind the desks: eight clerks typing, stamping, looking at the clock;
       in front of two of them, the queue that has been there since lunch. */
    Rigs.register('airport_checkin', function (spec) {
      var at = spec.clerks_xz || [], q = spec.queue_xz || [];
      return { radius: 60, draw: function (pen, t) {
        at.forEach(function (c, i) {
          var p = [c[0], spec.p[1], c[1]]; if (!nigh(pen, p, 130)) return;
          var busy = Math.floor(t / 6 + i * 1.7) % 4, o = idle(t, i * 2.1, { hat: 'ap_crew', hatColour: i % 2 ? TURQ : ORANGE, kit: [{ k: 'neckerchief', c: i % 2 ? ORANGE : TURQ }] });
          if (busy < 2) { o.aimL = [0.5, 1.3 + Math.abs(Math.sin(t * 9 + i)) * 0.16, 1.5]; o.aimR = [-0.5, 1.3 + Math.abs(Math.cos(t * 9 + i)) * 0.16, 1.5]; o.nod = 0.12; } else if (busy === 2) { o.ra = -2.0 + Math.max(0, Math.sin(t * 5)) * 1.1; o.nod = 0.1; } else { o.turn = 0.7; o.la = -1.4; o.lx = 0.7; }
          folk(pen, frame(p, c[2] || 0, 1), o);
        });
        q.forEach(function (c, i) {
          var p = [c[0], spec.p[1], c[1]]; if (!nigh(pen, p, 130)) return;
          var step = Math.max(0, Math.sin(t * 0.33 - i * 0.5)), sh = smooth(step) * 0.8, yaw = c[2] || 0, hats = ['sunhat', 'bowler', null, 'beret', 'cap', 'bucket'], holds = ['ap_case', 'newspaper', 'phone', 'ap_case', 'camera', 'toast'];
          var o = idle(t, i * 4.7, { hat: hats[i % 6], hold: holds[i % 6], holdColour: CASES[(i * 3) % 12], kit: i % 3 === 2 ? ['backpack'] : ['scarf'] }); if (i % 3 === 1) o.aimR = [-0.3, 1.9, 1.6];
          folk(pen, frame([p[0] + Math.sin(yaw) * sh, p[1], p[2] + Math.cos(yaw) * sh], yaw, 1), o);
        });
      } };
    });
    /* Security's three: one waves a wand over whoever comes, one waves people
       on, one has seen something on a screen. */
    Rigs.register('airport_officers', function (spec, ctx) {
      var rung = -9;
      return { radius: 30, event: function (kind) { if (kind === 'pp_beep') rung = Rigs.clock(); }, draw: function (pen, t) {
        (spec.at_xz || []).forEach(function (c, i) {
          var p = [c[0], spec.p[1], c[1]]; if (!nigh(pen, p, 120)) return;
          var o = idle(t, i * 3.9, { hat: 'ap_officer', kit: ['tie', 'armband'] }), hot = t - rung < 3;
          if (i % 3 === 0) { o.hold = 'ap_wand'; o.holdColour = '#8affa8'; o.aimR = [-0.5 + Math.sin(t * 2.2) * 0.8, 1.2 + Math.cos(t * 1.1) * 0.9, 1.5]; } else if (i % 3 === 1) { o.la = -1.5; o.lx = 0.2; o.ra = -1.7 + Math.sin(t * 3) * 0.6; o.rx = -0.1; } else { o.lean = 0.2; o.aimL = [0.6, 1.2, 1.5]; o.aimR = [-0.6, 1.2, 1.5]; o.nod = 0.25 + Math.sin(t * 0.5) * 0.12; }
          if (hot) { o.ra = -1.57; o.rx = 0; o.aimR = null; o.la = -2.8; o.nod = -0.1; }
          folk(pen, frame(p, c[2] || 0, 1), o);
        });
      } };
    });
    /* Everybody who is only waiting: in the seats, reading, asleep, knitting,
       looking for their gate. */
    var WAITERS = [
      function (t, i) { return { aimL: [0.62, 1.5, 1.5], aimR: [-0.62, 1.5, 1.5], hold: 'newspaper', holdL: 'newspaper', nod: 0.1 + Math.sin(t * 0.4 + i) * 0.08, hat: 'bowler' }; },
      function (t, i) { return { nod: 0.5 + Math.sin(t * 1.1 + i) * 0.1, tilt: 0.3, la: -0.5, ra: -0.5, hat: 'beanie', kit: ['scarf'] }; },
      function (t, i) { return { aimL: [0.35, 0.9 + Math.sin(t * 7) * 0.1, 1.5], aimR: [-0.35, 0.9 - Math.sin(t * 7) * 0.1, 1.5], hold: 'needles', holdL: 'needles', nod: 0.25 }; },
      function (t, i) { return { aimR: [-0.3, 2.0, 1.4], hold: 'phone', nod: 0.15, hat: 'cap', kit: ['backpack'] }; },
      function (t, i) { var M = MQ(); return M.merge(M.sip(t, i), { hold: 'mug', hat: 'beret' }); },
      function (t, i) { return { turn: Math.sin(t * 0.5 + i) * 0.9, la: -1.0, ra: -1.0, hat: 'sunhat', kit: ['sunnies'] }; }];
    Rigs.register('airport_waiting', function (spec) {
      var at = spec.at_path || [];
      return { radius: 130, draw: function (pen, t) {
        at.forEach(function (p, i) {
          if (!nigh(pen, p, 120)) return;
          var M = MQ(), facing = (spec.yaws || [])[i] || 0, o = M.merge(M.idle(t, i * 2.3), WAITERS[(i * 5 + (spec.seed || 0)) % 6](t, i), { sit: 'chair', seat: (spec.seats || [])[i] || 1.74, t: t, bob: 0, ll: 0, rl: 0 });
          folk(pen, frame(p, facing, 1), o);
        });
      } };
    });
    /* Waiting since 1968: cobwebs from hat to armrest, a spider that lives
       there now, and a newspaper that says maybe next year about the moon. */
    Rigs.register('airport_sleeper', function (spec) {
      return { radius: 10, draw: function (pen, t) {
        if (!nigh(pen, spec.p, 90)) return;
        var f = frame(spec.p, spec.yaw || 0, 1), snore = Math.sin(t * 0.9);
        folk(pen, f, { sit: 'chair', seat: 1.74, hat: 'bowler', hatColour: '#6a6058', nod: 0.42 + snore * 0.07, tilt: 0.2, la: -0.3, ra: -0.3, lean: -0.06 + snore * 0.02, t: t });
        pen.part(f, 'box', [0, 2.5, 1.3], [1.9, 0.08, 1.5], '#e0d6b8', { rx: 0.3, dec: 'airport_paper', dw: 1 });
        [[1.5, 3.2, 0.1, 0.5, 0.2], [-1.5, 3.4, 0.3, -0.6, 0.1], [0.2, 4.9, -0.7, 0.1, 1.2], [1.2, 1.4, 1.0, 0.9, 0.4]].forEach(function (w) { pen.part(child(f, [w[0], w[1], w[2]], w[4], w[3], 0.3), 'box', [0, 0, 0], [2.6, 2.6, 0.04], '#e8e8f4', { a: -1, dec: 'cobweb' }); });
        var d = 1.3 + Math.sin(t * 0.35) * 1.2, q = child(f, [1.5, 6.6, 0.8], 0, 0, 0); pen.part(q, 'box', [0, -d / 2, 0], [0.03, d, 0.03], '#e8e8f4'); pen.part(q, 'box', [0, -d - 0.14, 0], [0.36, 0.3, 0.42], BLACK);
        for (var k = 0; k < 4; k++) [-1, 1].forEach(function (s) { pen.part(child(q, [s * 0.18, -d - 0.1, -0.15 + k * 0.1], 0, 0, s * (0.5 + Math.sin(t * 5 + k) * 0.15)), 'box', [s * 0.2, 0, 0], [0.4, 0.05, 0.05], BLACK); });
        for (var z = 0; z < 3; z++) { var u = (t * 0.28 + z / 3) % 1; pen.part(child(f, [0.5 + u * 1.5, 5.2 + u * 2.6, 0.3], 0, 0, Math.sin(t + z) * 0.3), 'box', [0, 0, 0], [0.3 + u * 0.7, 0.3 + u * 0.7, 0.05], WHITE, { a: -(1 - u), dec: 't~Z~#00000000~#ffffff~1.0' }); }
      } };
    });
    /* The pilot who is late: from the kerb to the gate at a run, hat in one
       hand, case in the other, one look at a wrist on the way, and aboard. */
    Rigs.register('airport_late', function (spec) {
      var line = track(spec.run_path, false), v = 13, run = line.length / v, all = run + 16;
      return { radius: 170, draw: function (pen, t) {
        var u = t % all; if (u > run) return;
        var s = u * v, at = line.at(s); if (!nigh(pen, at.p, 150)) return;
        var M = MQ(), stop = false, o = M.merge(M.run(s / (8 * Math.sin(0.85)) * TAU, 0.85), { hat: 'ap_pilot', hold: 'ap_case', holdColour: '#3a2a1c', kit: ['tie'], t: t });
        if (Math.sin(u * 0.9) > 0.7) { o.aimL = [0.2, 1.7, 1.5]; o.nod = 0.3; o.turn = 0.2; } else { o.la = -2.7; o.lx = 0.15; }
        folk(pen, frame(at.p, at.yaw, 1), o);
      } };
    });
    /* A crew crossing the terminal the way crews do: five abreast and a half,
       in step, cases rolling, nobody looking at anything. */
    Rigs.register('airport_crew', function (spec) {
      var line = track(spec.walk_path, false), v = 5.4, walk = line.length / v, all = walk + 9;
      return { radius: 170, draw: function (pen, t) {
        var u = t % all; if (u > walk) return;
        for (var i = 0; i < 5; i++) {
          var row = Math.floor((i + 1) / 2), side = i ? (i % 2 ? 1 : -1) : 0, s = u * v - row * 3.2; if (s < 0) continue;
          var at = line.at(s); if (!nigh(pen, at.p, 140)) continue;
          var f = child(frame(at.p, at.yaw, 1), [side * row * 1.7, 0, 0], 0, 0, 0), M = MQ(), o = M.merge(M.walk(u * v / (8 * Math.sin(0.5)) * TAU, 0.5), { hat: i ? 'ap_crew' : 'ap_pilot', hatColour: i % 2 ? TURQ : ORANGE, kit: i ? [{ k: 'neckerchief', c: i % 2 ? ORANGE : TURQ }] : ['tie'], t: t, turn: 0, nod: -0.08 });
          o.ra = 0.5; o.rx = 0.12; folk(pen, f, o);
          var c = child(f, [-1.5, 0, -2.0], 0.34, 0, 0); pen.part(c, 'box', [0, 1.3, 0], [1.3, 1.9, 0.8], i % 2 ? '#24305a' : ORANGE); pen.part(c, 'box', [0, 2.9, 0], [0.7, 0.12, 0.12], STEEL); pen.part(c, 'box', [-0.3, 2.6, 0], [0.08, 0.7, 0.08], STEEL); pen.part(c, 'box', [0.3, 2.6, 0], [0.08, 0.7, 0.08], STEEL); pen.part(c, 'box', [0, 0.16, 0], [1.1, 0.3, 0.4], BLACK);
        }
      } };
    });
    /* The floor polisher going round the pit with somebody holding on. */
    Rigs.register('airport_polisher', function (spec) {
      var line = track(spec.round_path, true), v = 3.2;
      return { radius: 40, draw: function (pen, t) {
        var s = t * v, at = line.at(s); if (!nigh(pen, at.p, 130)) return;
        var M = MQ(), f = frame(at.p, at.yaw + Math.sin(t * 1.2) * 0.18, 1);
        folk(pen, child(f, [0, 0, -3.0], 0, 0, 0), M.merge(M.walk(s / (8 * Math.sin(0.4)) * TAU, 0.4), { aimL: [0.5, 1.2, 1.6], aimR: [-0.5, 1.2, 1.6], lean: 0.18, hat: 'flatcap', kit: [{ k: 'apron', c: TURQ }], t: t }));
        pen.part(f, 'cyl', [0, 0.5, 0.4], [3.0, 0.7, 3.0], ORANGE); pen.part(child(f, [0, 0.16, 0.4], 0, t * 14, 0), 'box', [0, 0, 0], [2.4, 0.2, 2.4], WHITE); pen.part(f, 'box', [0, 1.3, 0.2], [1.3, 1.1, 1.3], CHROME, { m: 'metal' }); pen.part(child(f, [0, 1.6, -0.2], -0.5, 0, 0), 'box', [0, 1.3, 0], [0.2, 2.9, 0.2], STEEL); pen.part(f, 'box', [0, 3.3, -1.3], [1.5, 0.2, 0.2], BLACK);
        for (var i = 0; i < 5; i++) { var k = (t * 0.7 + i / 5) % 1, b = line.at(s - 3 - i * 2.4 - k); pen.part(frame(b.p, i, 1), 'box', [Math.sin(i * 7) * 1.0, 0.08, 0], [0.9 * (1 - k), 0.04, 0.12], '#ffffff', { m: 'neon', a: 0.5 * (1 - k) }); }
      } };
    });
    /* Two cooks in the noodle bar, one pulling a skein of dough as long as
       both arms and back again; a baker of doughnuts; people eating. */
    Rigs.register('airport_cooks', function (spec) {
      return { radius: 40, draw: function (pen, t) {
        if (!nigh(pen, spec.p, 120)) return;
        var f = frame(spec.p, spec.yaw || 0, 1), pull = Math.sin(t * 2.3), w = 1.0 + Math.abs(pull) * 0.9, drop = 0.5 + (1 - Math.abs(pull)) * 1.4;
        folk(pen, f, idle(t, 2, { aimL: [w, 1.7, 1.2], aimR: [-w, 1.7, 1.2], hat: 'bandana', hatColour: RED, kit: ['apron'] }));
        for (var i = 0; i < 9; i++) { var u = i / 8 * 2 - 1, y = 3.7 - drop * (1 - u * u) + Math.sin(t * 9 + i) * 0.05; for (var k = 0; k < 2; k++) pen.part(f, 'box', [u * w, y - k * 0.22, 1.35 + k * 0.16], [w * 0.28, 0.1, 0.1], '#f8e6b0', { rz: -u * drop * 0.55 }); }
        var b = spec.baker_p; if (b) folk(pen, frame(b, spec.bakeryaw || 0, 1), idle(t, 7, { hat: 'paper', kit: [{ k: 'apron', c: PINK }], aimR: [-0.6, 1.5 + Math.max(0, Math.sin(t * 2)) * 0.6, 1.5], la: -0.5 }));
        var c = spec.pot_p; if (c) for (var s = 0; s < 6; s++) { var q = (t * 0.33 + s / 6) % 1; PP.puff(pen, [c[0] + Math.sin(t + s) * 0.4 + (s % 2) * 3.4, c[1] + q * 4, c[2]], q, 2.2, '#ffffff', 0.34); }
      } };
    });
    /* The academy's four, doing the dance: exits here, here and here; the
       belt; the mask; the whistle; and a smile, all in time. */
    Rigs.register('airport_academy', function (spec) {
      var moves = [{ la: -1.57, ra: -1.57 }, { la: -1.57, ra: -1.57, lx: 1.4, rx: 1.4 }, { la: -3.0, ra: -3.0, lx: 0.5, rx: 0.5 }, { aimL: [0.3, 0.4, 1.3], aimR: [-0.3, 0.4, 1.3], nod: 0.3 }, { aimL: [0.3, 2.4, 1.1], aimR: [-0.3, 2.4, 1.1] }, { aimR: [-0.2, 2.5, 1.2], la: -0.2, lean: -0.1 }, { la: 0, ra: 0, lx: 0.5, rx: 0.5, nod: -0.1 }, { la: -2.4, ra: 0.3, lx: 0.6, rx: 0.3 }];
      return { radius: 30, draw: function (pen, t) {
        if (!nigh(pen, spec.p, 120)) return;
        for (var i = 0; i < (spec.n || 4); i++) {
          // (the last one is always half a beat behind)
          var b = (t - (i === (spec.n || 4) - 1 ? 0.55 : 0)) * 1.1, k = Math.floor(b) % moves.length, M = MQ(), hop = Math.abs(Math.sin(b * PI)) * 0.12;
          var f = child(frame(spec.p, spec.yaw || 0, 1), [(i - ((spec.n || 4) - 1) / 2) * 4.4, hop, 0], 0, 0, 0);
          folk(pen, f, M.merge({ t: t, hat: 'ap_crew', hatColour: i % 2 ? TURQ : ORANGE, kit: ['vest'], turn: k === 1 ? 0.3 : 0, sway: Math.sin(b * PI) * 0.06, bob: -hop }, moves[k]));
        }
      } };
    });
    /* The piano upstairs in the jumbo, and a couple who have not noticed they
       are still at the gate. */
    Rigs.register('airport_pianist', function (spec) {
      return { radius: 14, draw: function (pen, t) {
        if (!nigh(pen, spec.p, 70)) return;
        var f = frame(spec.p, spec.yaw || 0, 1), M = MQ();
        folk(pen, f, { sit: 'chair', seat: 3.4, aimL: [0.9 + Math.sin(t * 1.3) * 0.4, 0.5 + Math.abs(Math.sin(t * 7)) * 0.2, 1.5], aimR: [-0.5 + Math.sin(t * 1.9) * 0.6, 0.5 + Math.abs(Math.cos(t * 8)) * 0.2, 1.5], lean: 0.1, sway: Math.sin(t * 1.6) * 0.1, hat: 'bowler', wear: ['bowtie'], t: t });
        for (var i = 0; i < 4; i++) { var k = (t * 0.4 + i / 4) % 1, g = child(f, [1 + Math.sin(t + i) * 0.8, 4 + k * 3.4, 1.4], 0, t * 0.5, 0); pen.part(g, 'box', [0, 0, 0], [0.34, 0.26, 0.1], [ORANGE, PINK, TURQ, YELLOW][i], { m: 'neon', a: 1 - k }); pen.part(g, 'box', [0.14, 0.42, 0], [0.07, 0.8, 0.07], [ORANGE, PINK, TURQ, YELLOW][i], { m: 'neon', a: 1 - k }); }
        var d = spec.dance_p; if (d) { var a = t * 0.5; [0, PI].forEach(function (o, n) { folk(pen, child(frame(d, a, 1), [0, 0, n ? 0.85 : -0.85], 0, n ? PI : 0, 0), M.merge(M.walk(t * 2.1, 0.16), { aimL: [1.3, 1.9, 1.1], aimR: n ? [-1.3, 1.9, 1.1] : [-0.5, 1.3, 1.5], hat: n ? 'beret' : 'tophat', t: t })); }); }
      } };
    });
    /* The controllers in the cab: one with binoculars following whatever is
       moving, one on the line to somebody who is not listening. */
    Rigs.register('airport_controllers', function (spec) {
      return { radius: 24, draw: function (pen, t) {
        if (!nigh(pen, spec.p, 150)) return;
        folk(pen, frame(spec.p, spec.yaw + Math.sin(t * 0.23) * 0.8, 1), idle(t, 1, { hat: 'headset', hold: 'binoculars', aimR: [-0.24, 2.36, 1.3], aimL: [0.4, 2.3, 1.3], kit: ['tie'] }));
        var q = spec.desk_p; if (q) folk(pen, frame(q, spec.deskyaw || 0, 1), MQ().merge(MQ().talk(t, 5, 1), { sit: 'chair', seat: 3.4, hat: 'headset', aimR: [-0.5, 0.7 + Math.abs(Math.sin(t * 6)) * 0.2, 1.5], t: t }));
      } };
    });
    /* Up on the staging, two painters with rollers turning a brown aeroplane
       orange, a stripe every evening; the cat below with one orange paw. */
    Rigs.register('airport_painters', function (spec) {
      return { radius: 30, draw: function (pen, t) {
        (spec.at_path || []).forEach(function (p, i) {
          if (!nigh(pen, p, 140)) return;
          var k = Math.sin(t * 1.7 + i * 2), yaw = (spec.yaws || [])[i] || 0, o = idle(t, i * 3, { hat: 'paper', aimR: [-0.6, 1.5 + k * 1.1, 1.5], la: -0.4, kit: ['apron'], hold: 'ap_brush' });
          o.hold = function (pen2, h) { pen2.part(h, 'box', [0, 0.1, 0.6], [0.1, 0.1, 1.1], WALNUT); pen2.part(h, 'cyl', [0, 0.1, 1.3], [0.5, 1.3, 0.5], ORANGE, { rz: PI / 2 }); };
          folk(pen, frame(p, yaw, 1), o);
        });
      } };
    });
    /* Plane-spotters on the hill: three chairs, three flasks, every pair of
       binoculars up together when something rolls. */
    Rigs.register('airport_spotters', function (spec) {
      return { radius: 20, draw: function (pen, t) {
        var u = t % 58, up = smooth(seg(u, 4, 6)) * (1 - smooth(seg(u, 30, 32))), pan = lerp(-0.8, 1.1, seg(u, 4, 30));
        (spec.at_path || []).forEach(function (p, i) {
          if (!nigh(pen, p, 170)) return;
          var M = MQ(), o = M.merge(up > 0.5 ? null : M.sip(t, i * 2), { sit: 'chair', seat: 1.6, hat: ['bucket', 'beanie', 'cap'][i % 3], kit: ['scarf'], hold: up > 0.5 ? 'binoculars' : 'mug', t: t });
          if (up > 0.5) { o.aimR = [-0.24, 2.36, 1.3]; o.aimL = [0.4, 2.3, 1.3]; o.turn = pan; o.nod = -0.1; }
          folk(pen, frame(p, spec.yaw || 0, 1), o);
        });
      } };
    });
    /* Somebody in duty free with an atomiser and no mercy. */
    Rigs.register('airport_spritz', function (spec) {
      return { radius: 10, draw: function (pen, t) {
        if (!nigh(pen, spec.p, 90)) return;
        var f = frame(spec.p, (spec.yaw || 0) + Math.sin(t * 0.5) * 0.7, 1), k = (t * 0.6) % 1;
        folk(pen, f, idle(t, 3, { hold: 'ap_atomiser', aimR: [-0.4, 1.9, 1.6], la: -0.3, lean: 0.08, hat: 'tiara', wear: ['pearls'] }));
        if (k < 0.55) for (var i = 0; i < 7; i++) { var q = point(f, [-0.4 + (hash(i * 3) - 0.5) * k * 3, 4.5 + (hash(i * 5) - 0.4) * k * 2, 2.6 + k * 4 + hash(i) * 0.6]); PP.puff(pen, q, k, 1.1, PINK, 0.5); }
      } };
    });

    // ============================================================ animals
    /* The emu, all boxes: a haystack on two stilts, a neck like a question,
       an eye that has seen the cargo hold.  ``went``: the ground covered. */
    var emu = function (pen, f, went, t, o) {
      var step = went * 0.9, run = o.still ? 0 : 1, bob = run ? Math.abs(Math.sin(step)) * 0.3 : 0, g = child(f, [0, bob, 0], 0, 0, 0), c = '#6a5644', d = '#54432f';
      pen.part(g, 'box', [0, 3.7, 0], [1.9, 1.7, 3.0], c); pen.part(g, 'box', [0, 3.3, -1.5], [1.6, 1.6, 1.0], d); pen.part(g, 'box', [0, 4.6, 0.1], [1.5, 0.3, 2.5], d); pen.part(g, 'box', [0, 2.9, 0.2], [1.6, 0.5, 2.0], d);
      for (var i = 0; i < 5; i++) pen.part(child(g, [(i - 2) * 0.36, 3.2, -1.9], 0.5 + Math.sin(t * 7 + i) * 0.1, 0, 0), 'box', [0, -0.4, 0], [0.3, 1.2, 0.16], c);
      var n = child(g, [0, 4.2, 1.3], 0.18 + (run ? Math.sin(step * 2) * 0.08 : 0), (o.look || 0) * 0.4, 0); pen.part(n, 'box', [0, 0.9, 0.1], [0.62, 2.2, 0.62], '#8a94a8');
      var m = child(n, [0, 1.95, 0.1], -0.12, (o.look || 0) * 0.6, 0); pen.part(m, 'box', [0, 0.5, 0], [0.5, 1.3, 0.5], '#6a7a9a'); var h = child(m, [0, 1.2, 0.05], 0.1 + Math.sin(t * 2.2) * 0.08, 0, (o.look || 0) * 0.2);
      pen.part(h, 'box', [0, 0.2, 0.1], [0.72, 0.66, 0.9], '#4a4450'); pen.part(h, 'box', [0, 0.06, 0.78], [0.38, 0.2, 0.7], '#2c2a34'); pen.part(h, 'box', [0, 0.62, -0.1], [0.3, 0.36, 0.5], '#3a3440');
      [-1, 1].forEach(function (s) { pen.part(h, 'box', [s * 0.37, 0.28, 0.24], [0.06, 0.24, 0.24], '#ff9a2a', { m: 'neon' }); pen.part(h, 'box', [s * 0.4, 0.28, 0.27], [0.05, 0.12, 0.12], BLACK);
        var a = run ? Math.sin(step + (s > 0 ? PI : 0)) * 0.85 : 0, L = child(g, [s * 0.5, 2.9, 0], -a * 0.8, 0, 0); pen.part(L, 'box', [0, -0.5, 0], [0.5, 1.2, 0.6], d); var K = child(L, [0, -1.0, 0], run ? 0.3 + Math.max(0, a) * 0.9 : 0.12, 0, 0); pen.part(K, 'box', [0, -0.95, 0], [0.2, 2.0, 0.2], '#8a7a6a'); pen.part(K, 'box', [0, -1.94, 0.22], [0.5, 0.14, 0.8], '#8a7a6a'); });
    };
    Rigs.register('airport_emu', function (spec, ctx) {
      var line = track(spec.run_path, true), v = 15, thumped = 0;
      return { radius: 260, blocks: false, draw: function (pen, t) {
        // it runs, stops dead to look at somebody, runs again
        var lap = line.length / v + 12, u = t % lap, s = 0, still = false, cuts = [0.3, 0.62, 0.9], rest = 4, gone = u;
        for (var i = 0; i < 3; i++) { var at0 = cuts[i] * line.length / v; if (gone > at0 + rest) gone -= rest; else if (gone > at0) { gone = at0; still = true; break; } }
        s = gone * v; var at = line.at(s);
        if (nigh(pen, at.p, 190)) { pen.blocks = true; emu(pen, frame(at.p, at.yaw, 1), s, t, { still: still, look: still ? Math.sin(t * 2.4) * 1.3 : 0 }); pen.blocks = false; if (ctx && !still && t - thumped > 1.1 && nigh(pen, at.p, 60)) { thumped = t; sound(ctx, 'pp_ap_emu', at.p, 0.5); } }
        var s2 = s - (still ? 5.5 : 9 + Math.sin(t * 0.8) * 2), q = line.at(s2 < 0 ? 0 : s2), M = MQ();
        if (nigh(pen, q.p, 150)) { var o = still ? M.merge(M.walk(t * 2, 0.1), { lean: 0.3, aimR: [-0.5, 1.9, 1.6], aimL: [0.3, 1.6, 1.6] }) : M.merge(M.run(s2 / (8 * Math.sin(0.85)) * TAU, 0.85), { aimR: [-0.5, 2.6, 1.3] }); folk(pen, frame(q.p, q.yaw, 1), M.merge(o, { hold: 'ap_net', hat: 'ap_officer', kit: ['vest'], t: t })); }
      } };
    });
    /* Pigeons that live in the terminal; ducks in the court's pond; sheep on
       the grass between the runways, who have priority. */
    Rigs.register('airport_birds', function (spec, ctx) {
      if (!global.Fauna || !global.Fauna.Flock) return null;
      var rig = global.Fauna.Flock(spec, ctx, { kind: spec.bird || 'pigeon', mode: spec.mode || 'perch', n: spec.n || 7, r: spec.r || 9, alt: spec.alt || 8, shy: 7, perches: spec.perch_path || null, water: spec.water });
      rig.blocks = true; return rig;
    });
    Rigs.register('airport_sheep', function (spec, ctx) {
      if (!global.Fauna || !global.Fauna.Herd) return null;
      var rig = global.Fauna.Herd(spec, ctx, { kind: 'sheep', n: spec.n || 9, area: spec.field_rect, seed: 5, y: spec.p[1] }); rig.blocks = true; return rig;
    });

    // ============================================================ small machines
    /* The in-flight film: a hat, the wind, somebody who wants it back.  A
       reel of it lasts as long as a reel does. */
    Rigs.register('airport_cinema', function (spec) {
      return { radius: 20, draw: function (pen, t) {
        if (!nigh(pen, spec.p, 75)) return;
        var f = frame(spec.p, spec.yaw || 0, 1), u = t % 24, fl = 0.9 + 0.1 * hash(Math.floor(t * 12)), W = 5.0, H = 4.0, col = function (v) { var n = Math.round(v * fl * 255); return '#' + (0x1000000 + n * 0x10101).toString(16).slice(1); };
        pen.part(f, 'box', [0, 0, 0], [W, H, 0.06], col(0.82), { m: 'neon' });
        var box = function (x, y, w, h, v, z, rz) { pen.part(f, 'box', [x, y, 0.05 + (z || 0)], [w, h, 0.03], col(v), { m: 'neon', rz: rz || 0 }); };
        if (u < 4) { var n = 3 - Math.floor(u); pen.part(f, 'cyl', [0, 0, 0.06], [3, 0.04, 3], col(0.55), { rx: PI / 2, m: 'neon' }); box(0, 0, 0.1, 3.6, 0.2, 0.05, -u * TAU); pen.part(f, 'box', [0, 0, 0.14], [1.2, 1.5, 0.03], '#ffffff', { dec: 't~' + Math.max(1, n) + '~#d0d0d0~#202020~0.8', m: 'neon' }); return; }
        if (u > 21) { pen.part(f, 'box', [0, 0, 0.08], [3.8, 1.6, 0.03], '#ffffff', { dec: 't~THE END (OF PART 1)~#202020~#e8e8e8~2.4', m: 'neon' }); return; }
        var k = (u - 4) * 0.9; box(0, -1.5, W, 1.0, 0.45); for (var i = 0; i < 4; i++) { var hx = ((i * 1.7 - k * 1.1) % 6.4 + 6.4) % 6.4 - 3.2; if (Math.abs(hx) < 2.1) box(hx, -0.5, 0.7, 1.2 + (i % 2) * 0.5, 0.6, 0.01); }
        var x = Math.sin(k * 0.7) * 1.2 - 0.4, l = Math.sin(k * 8) * 0.5; box(x, -0.35, 0.34, 0.7, 0.16, 0.03); box(x, 0.16, 0.34, 0.3, 0.9, 0.04); box(x - 0.1, -0.9, 0.12, 0.6, 0.1, 0.03, l); box(x + 0.1, -0.9, 0.12, 0.6, 0.1, 0.03, -l); box(x + 0.3, 0, 0.5, 0.1, 0.16, 0.04, 0.4);
        var hx2 = x + 1.3 + Math.sin(k * 1.9) * 0.4; if (hx2 < 2.2) { box(hx2, -0.6 + Math.abs(Math.sin(k * 3)) * 0.9, 0.5, 0.07, 0.08, 0.04, k * 3); box(hx2, -0.48 + Math.abs(Math.sin(k * 3)) * 0.9, 0.28, 0.2, 0.08, 0.04, k * 3); }
      } };
    });
    /* The motel's sign over the road: a neon plane coming down onto a neon
       bed, four goes, then the word that is never quite lit. */
    Rigs.register('airport_motel', function (spec) {
      return { radius: 60, draw: function (pen, t) {
        var f = frame(spec.p, spec.yaw || 0, 1), k = Math.floor(t * 1.6) % 6, n = function (x, y, w, h, c, rz, on) { pen.part(f, 'box', [x, y, 0], [w, h, 0.3], on === false ? '#3a2a5a' : c, on === false ? null : { m: 'neon', rz: rz || 0 }); if (on === false && rz) return; };
        for (var i = 0; i < 4; i++) { var on = k === i || k > 4, x = -9 + i * 4.4, y = 4 - i * 1.3; n(x, y, 3.2, 0.5, YELLOW, -0.25, on); if (on) { n(x - 0.3, y + 0.5, 0.5, 1.6, YELLOW, 0.5); n(x - 1.5, y + 0.9, 0.4, 1.0, ORANGE, 0.2); } }
        n(7.4, -2.2, 7.0, 0.5, PINK); n(4.0, -1.2, 0.5, 3.0, PINK); n(10.8, -1.9, 0.5, 1.6, PINK); n(6.0, -1.4, 2.0, 0.8, '#ffffff');
        pen.part(f, 'box', [-4.4, -3.4, 0.1], [12, 2.6, 0.2], '#3a2668', { dec: 't~FLY-INN~#3a2668~#ffe08a~4.6' });
        var v = hash(Math.floor(t * 9)) > 0.25; pen.part(f, 'box', [7, 3.2, 0.1], [7, 1.3, 0.2], v ? '#ff5a8a' : '#4a2a4a', { m: v ? 'neon' : 'plastic', dec: 't~VACANT (STILL)~#00000000~#ffffff~5.4' });
        for (var b = 0; b < 26; b++) { var a = b / 26 * 2, px = a < 1 ? -12.4 + a * 24.8 : 12.4 - (a - 1) * 24.8, py = a < 1 ? 5.1 : -5.1, lit = (b + Math.floor(t * 8)) % 3 === 0; pen.part(f, 'box', [px, py, 0], [0.5, 0.5, 0.4], lit ? '#fff3b0' : '#7a6a3a', lit ? { m: 'neon' } : null); }
      } };
    });
    Rigs.register('airport_doughnut', function (spec) {
      return { radius: 10, draw: function (pen, t) {
        if (!nigh(pen, spec.p, 170)) return;
        var f = child(frame(spec.p, t * 0.6, 1), [0, Math.sin(t * 1.3) * 0.1, 0], PI / 2, 0, 0); pen.part(f, 'torus', [0, 0, 0], [5.4, 6.4, 5.4], '#d8a05a'); pen.part(f, 'torus', [0, 0.28, 0], [5.3, 5.6, 5.3], PINK); pen.part(f, 'torus', [0, -0.28, 0], [5.3, 5.6, 5.3], PINK);
        for (var i = 0; i < 22; i++) { var a = i * 2.4, r = 1.5 + hash(i) * 0.7, s = i % 2 ? 1 : -1; pen.part(child(f, [Math.cos(a) * r, s * 0.98, Math.sin(a) * r], 0, a * 3, 0), 'box', [0, 0, 0], [0.5, 0.14, 0.14], [WHITE, YELLOW, TURQ, ORANGE][i % 4], { m: 'neon' }); }
      } };
    });
    // the fans on the roof, each at its own opinion of the weather
    Rigs.register('airport_fans', function (spec) {
      return { radius: 90, draw: function (pen, t) {
        (spec.at_path || []).forEach(function (p, i) {
          if (!nigh(pen, p, 110)) return;
          var f = frame(p, 0, 1), g = child(f, [0, 0.22, 0], 0, t * (5 + (i * 37) % 5) * (i % 2 ? 1 : -1), 0); pen.part(f, 'cyl', [0, 0.06, 0], [3.8, 0.16, 3.8], DARK); pen.part(g, 'box', [0, 0, 0], [3.2, 0.1, 0.6], CHROME, { m: 'metal' }); pen.part(g, 'box', [0, 0, 0], [0.6, 0.1, 3.2], CHROME, { m: 'metal' }); pen.part(f, 'cyl', [0, 0.26, 0], [0.8, 0.3, 0.8], ORANGE);
        });
      } };
    });
    /* Rain running down the big windows, outside: drops that hang, give up
       and go. ``panes_path``: pairs of points, a low corner and a high one. */
    Rigs.register('airport_window', function (spec) {
      var ps = spec.panes_path || [];
      return { radius: 90, draw: function (pen, t) {
        for (var i = 0; i + 1 < ps.length; i += 2) {
          var a = ps[i], b = ps[i + 1], mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], wide = Math.max(Math.abs(b[0] - a[0]), Math.abs(b[2] - a[2])), n = Math.floor(wide * (spec.thick || 0.9));
          if (pen.eye && pen.away(mid) > 60 + wide / 2) continue;
          for (var k = 0; k < n; k++) {
            var life = 2.4 + hash(k * 3.7 + i) * 3, u = (t / life + hash(k * 9.1 + i)) % 1, run = u < 0.35 ? u * 0.12 : 0.042 + Math.pow((u - 0.35) / 0.65, 1.7) * 0.96, id = Math.floor(t / life + hash(k * 9.1 + i)), x = hash(k * 1.9 + id * 5.3 + i), y = lerp(b[1], a[1], run), len = u < 0.35 ? 0.3 : 1.6;
            pen.r.pushRaw('box', lerp(a[0], b[0], x), y, lerp(a[2], b[2], x), 0, 0, 0, a[0] === b[0] ? 0.05 : 0.13, len, a[2] === b[2] ? 0.05 : 0.13, Rigs.rgb('#f0f8ff'), 0.5, 0, 3, 0, null);
          }
        }
      } };
    });
    /* The hall's lamps: brass sputniks on long rods, turning a little. */
    Rigs.register('airport_sputnik', function (spec) {
      var s = spec.s || 1;
      return { radius: 12, draw: function (pen, t) {
        if (!nigh(pen, spec.p, 190)) return;
        var top = frame(spec.p, 0, 1), d = spec.drop || 12; pen.part(top, 'cyl', [0, -d / 2, 0], [0.14, d, 0.14], '#e0b040', { m: 'metal' });
        var f = child(top, [Math.sin(t * 0.5 + spec.p[0]) * 0.12, -d, 0], 0, t * 0.16 + spec.p[0], Math.sin(t * 0.7) * 0.03, s); pen.part(f, 'sph', [0, 0, 0], [1.5, 1.5, 1.5], '#e0b040', { m: 'metal' });
        for (var i = 0; i < 14; i++) { var y = 1 - (i + 0.5) / 7, r = Math.sqrt(Math.max(0, 1 - y * y)), a = i * 2.39996, L = 2.6 + (i % 3) * 0.5, v = [Math.cos(a) * r, y, Math.sin(a) * r], e = [v[0] * L, v[1] * L, v[2] * L]; pen.rod(point(f, [0, 0, 0]), point(f, e), 0.1 * s, '#e0b040', { m: 'metal' }); pen.part(f, 'sph', e, [0.62, 0.62, 0.62], (i + Math.floor(t * 0.8)) % 7 === 0 ? '#ffffff' : '#ffe6a0', { m: 'neon' }); }
      } };
    });
    // somebody's washing on the caravan's line, and somebody's fairy lights
    Rigs.register('airport_washing', function (spec) {
      return { radius: 20, draw: function (pen, t) {
        if (!nigh(pen, spec.p, 130)) return;
        var a = spec.p, b = spec.to_p, yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), L = Math.hypot(b[0] - a[0], b[2] - a[2]), f = frame(a, yaw, 1); pen.rod(a, b, 0.08, '#e8e4dc');
        for (var i = 0; i < 6; i++) { var g = child(f, [0, -0.05, L * (i + 0.7) / 6.6], 0, 0, Math.sin(t * 2.6 + i * 1.4) * 0.3 + 0.18), c = [ORANGE, WHITE, TURQ, PINK, YELLOW, VIOLET][i]; if (i % 3 === 0) { pen.part(g, 'box', [0, -0.9, -0.34], [0.1, 1.8, 0.5], c); pen.part(g, 'box', [0, -0.9, 0.34], [0.1, 1.8, 0.5], c); pen.part(g, 'box', [0, -0.2, 0], [0.12, 0.4, 1.2], c); } else if (i % 3 === 1) { pen.part(g, 'box', [0, -0.9, 0], [0.1, 1.8, 1.3], c); pen.part(g, 'box', [0, -0.3, 0], [0.12, 0.5, 2.2], c); } else pen.part(g, 'box', [0, -0.7, 0], [0.08, 1.4, 1.5], c); }
      } };
    });
  }

  // ================================================== the security sweep
  /* The client half of ``xray``.  Where the curtain is comes from the clock
     and the numbers the rules sent with the warning ({axis, a, b, back,
     across, rest}), so it stands in the same place on every screen; what it
     does to somebody the rules say (``bones``, ``through``). */
  if (Rigs && global.PPTwists) {
    var GREEN = '#5affa0', caught = {}, hummed = 0, flashed = 0, was = 0;
    var curtain = function (api) {
      var d = api.tw().msg || {};
      if (d.a === undefined) return null;
      var span = d.across || 24, rest = d.rest || 2, left = api.left();
      if (api.phase() === 'warn') return { k: d.axis, at: d.a, dir: d.b > d.a ? 1 : -1, up: 1 - clamp(left / 7, 0, 1), warn: true, d: d };
      if (api.phase() !== 'on') return null;
      var gone = (d.back ? span * 2 + rest : span) - left, dir = d.b > d.a ? 1 : -1;
      if (gone <= span) return { k: d.axis, at: lerp(d.a, d.b, clamp(gone / span, 0, 1)), dir: dir, up: 1, leg: 0, d: d };
      if (gone < span + rest) return null;
      return { k: d.axis, at: lerp(d.b, d.a, clamp((gone - span - rest) / span, 0, 1)), dir: -dir, up: 1, leg: 1, d: d };
    };
    // seconds until it is at a point, or -1 when it has been
    var due = function (api, p) {
      var d = api.tw().msg || {}, span = d.across || 24, rest = d.rest || 2;
      if (d.a === undefined) return -1;
      var f = (p[d.axis] - d.a) / (d.b - d.a), left = api.left();
      if (api.phase() === 'warn') return left + f * span;
      if (api.phase() !== 'on') return -1;
      var gone = (d.back ? span * 2 + rest : span) - left;
      if (f * span > gone) return f * span - gone;
      return d.back && span + rest + (1 - f) * span > gone ? span + rest + (1 - f) * span - gone : -1;
    };
    var metalMe = function (api) { var m = api.dis()[api.myId()], k = m && api.kind(m[0]); return !!(k && k.metal); };
    var inLead = function (api, p) {
      return (api.extra().lead || []).some(function (r) { return p[0] >= r.r[0] && p[0] <= r.r[1] && p[2] >= r.r[2] && p[2] <= r.r[3] && p[1] >= r.y[0] && p[1] <= r.y[1]; });
    };
    /* What is in things: little flat shapes that show against the light, by
       the thing's number (a sock, a duck, a key, a sandwich, another case). */
    var INSIDE = [
      [[-0.25, -0.1, 0.5, 0.2], [-0.42, 0.14, 0.16, 0.4]], [[0, -0.1, 0.5, 0.34], [0.2, 0.2, 0.24, 0.24], [0.38, 0.18, 0.14, 0.08]], [[-0.2, 0, 0.34, 0.34], [0.2, 0, 0.5, 0.1], [0.36, -0.1, 0.1, 0.14]],
      [[0, 0.1, 0.6, 0.12], [0, 0, 0.56, 0.06], [0, -0.1, 0.6, 0.12]], [[0, -0.05, 0.56, 0.44], [0, 0.22, 0.2, 0.1]], [[-0.1, 0, 0.7, 0.07], [-0.4, 0.07, 0.2, 0.1]]];
    var xrayed = function (api, pen, renderer, entry, k, q, p, a, seed) {
      var kind = api.kind(k); if (!kind) return;
      var parts = api.partsOf(k, q), s = kind.size, w = q % 2 ? s[2] : s[0], h = s[1], d = q % 2 ? s[0] : s[2], i, e = api.eye();
      if (kind.metal) {
        // it cannot see in: the thing itself, solid, white with cold
        for (i = 0; i < parts.length; i++) { var m = parts[i]; renderer.pushRaw(m.t, p[0] + m.p[0], p[1] + m.p[1], p[2] + m.p[2], m.r ? m.r[0] : 0, m.r ? m.r[1] : 0, m.r ? m.r[2] : 0, m.s[0] + 0.07, m.s[1] + 0.07, m.s[2] + 0.07, Rigs.rgb('#dffaf0'), 0.86 * a, 0, 2, 0, null); }
        return;
      }
      for (i = 0; i < parts.length; i++) { var c = parts[i]; renderer.pushRaw(c.t, p[0] + c.p[0], p[1] + c.p[1], p[2] + c.p[2], c.r ? c.r[0] : 0, c.r ? c.r[1] : 0, c.r ? c.r[2] : 0, c.s[0] + 0.06, c.s[1] + 0.06, c.s[2] + 0.06, Rigs.rgb('#2affa0'), 0.34 * a, 0, 2, 0, null); }
      // whatever is packed in it, on the side of it you are on
      var dx = e[0] - p[0], dz = e[2] - p[2], alongX = Math.abs(dx) / w > Math.abs(dz) / d, sg = (alongX ? dx : dz) > 0 ? 1 : -1, wide = (alongX ? d : w) * 0.9, set = INSIDE[seed % INSIDE.length];
      for (i = 0; i < set.length; i++) {
        var u = set[i][0] * wide, v = h * (0.48 + set[i][1]), su = set[i][2] * wide, sv = set[i][3] * Math.min(h, wide);
        renderer.pushRaw('box', p[0] + (alongX ? sg * (w / 2 + 0.07) : u), p[1] + v, p[2] + (alongX ? u : sg * (d / 2 + 0.07)), 0, 0, 0, alongX ? 0.05 : su, sv, alongX ? su : 0.05, Rigs.rgb('#06301c'), 0.9 * a, 0, 2, 0, null);
      }
    };
    global.PPTwists.register('xray', {
      reset: function () { caught = {}; SWEEP.on = false; hummed = flashed = was = 0; },
      warn: function (msg) {
        this.sound2d('pp_ap_chime', 1);
        var from = msg.side || 'the west';
        this.banner('SECURITY SWEEP', this.amHider() ? 'Be made of metal. It is coming from ' + from : 'It is coming from ' + from + '. Get behind it and watch', this.amHider() ? 'bad' : 'area', 3200);
      },
      on: function () { caught = {}; was = 0; this.sound2d('pp_ap_hum', 0.8); },
      off: function () { SWEEP.on = false; },
      messages: {
        bones: function (msg) {
          caught[msg.id] = { until: this.now() + (msg.secs || 4.5), at: this.now() };
          this.play('pp_ap_bones', msg.p, 1); this.burst(msg.p, GREEN, 14);
          if (this.isMe(msg.id)) this.flash('rgba(140,255,180,0.5)', 420);
        },
        through: function (msg) {
          this.sound2d('pp_ap_clunk', 0.9); this.flash('rgba(140,255,180,0.28)', 260);
          this.say(msg.how === 'lead' ? 'Lead. It did not even slow down.' : 'Solid metal. The X-ray has no further questions.', 'good');
        },
        beep: function (msg) { this.play('pp_ap_beep', msg.p, 1); },
        swept: function (msg) {
          var n = msg.bones, m = msg.solid;
          this.banner('ALL CLEAR', (n ? n + (n === 1 ? ' person' : ' people') + ' found in the luggage' : 'Nobody found in the luggage') + (m ? '. ' + m + (m === 1 ? ' thing' : ' things') + ' came out suspiciously solid' : ''), 'area', 3000);
        }
      },
      hud: function () {
        var p = this.posOf(this.myId()), hider = this.amHider() && this.amProp(), w = this.phase();
        if (!hider) {
          if (w === 'warn') return '<b>SWEEP IN ' + Math.ceil(this.left()) + 's</b> from ' + this.esc((this.tw().msg || {}).side || 'one side') + ': get behind it';
          return w === 'on' ? '<b>X-RAY:</b> anything soft shows its bones. Metal does not' : 'the X-ray cannot see into metal: you might have to';
        }
        var safe = inLead(this, p) ? 'behind LEAD' : metalMe(this) ? 'METAL' : '', say = safe ? '<b style="color:#9affc0">you are ' + safe + '</b>' : '<b style="color:#ff9a8a">you are NOT METAL</b>', s = due(this, p);
        if (w === 'idle') return 'when security sweeps, ' + (safe ? 'you are ' + safe : 'be something metal');
        return s >= 0 ? '<b>X-RAY IN ' + Math.ceil(s) + 's</b>: ' + say : 'it has gone through you: ' + say;
      },
      reveal: 'Everybody can see your bones!',
      sky: function () {
        var c = curtain(this); return c ? { top: '#3f8a80', horizon: '#c8f0b0', tint: '#d8ffd0' } : null;
      },
      // a light going up over whoever it has caught, and a label on it
      mark: function (renderer, pos, size, top, time) {
        this.rawBox(renderer, pos[0], pos[1] + 24, pos[2], 0.5, 44, 0.5, GREEN, { m: 2, a: 0.34 });
        this.rawBox(renderer, pos[0], pos[1] + 24, pos[2], 1.6 + Math.sin(time * 9) * 0.3, 44, 1.6, GREEN, { m: 2, a: 0.1 });
      },
      draw: function (renderer, dt, time) {
        var pen = this.pen(renderer), c = curtain(this), self = this, now = this.now(), e = this.eye();
        if (!pen) return;
        // whoever it has caught, standing up out of whatever they were
        Object.keys(caught).forEach(function (id) {
          var g = caught[id], p = self.posOf(id);
          if (!p || g.until < now) { delete caught[id]; return; }
          var k = smooth((now - g.at) / 0.35) * Math.min(1, (g.until - now) * 2), yaw = Math.atan2(e[0] - p[0], e[2] - p[2]);
          var f = frame([p[0], p[1] + 0.1, p[2]], yaw, Math.max(0.05, k));
          bones(pen, f, { t: time, up: true, a: 0.96, tilt: Math.sin(time * 5) * 0.15 });
          pen.part(frame([p[0], p[1] + 0.12, p[2]], 0, 1), 'torus', [0, 0, 0], [3 + Math.sin(time * 8) * 0.5, 0.3, 3 + Math.sin(time * 8) * 0.5], GREEN, { m: 'neon', a: 0.8 });
        });
        SWEEP.on = !!c && !c.warn;
        if (!c) return;
        var ext = this.extra().sweep || { x: [-194, 194], z: [-164, 164], y: [-14, 72] }, k = c.k;
        SWEEP.axis = k; SWEEP.x = c.at; SWEEP.dir = c.dir;
        var lo = k === 0 ? ext.z[0] : ext.x[0], hi = k === 0 ? ext.z[1] : ext.x[1], mid = (lo + hi) / 2, wide = hi - lo, y0 = ext.y[0], tall = (ext.y[1] - y0) * (c.warn ? smooth(c.up) : 1);
        var sheet = function (off, thick, y, h, w, m, col, a) {
          var at = c.at - c.dir * off;
          renderer.pushRaw('box', k === 0 ? at : m, y, k === 0 ? m : at, 0, 0, 0, k === 0 ? thick : w, h, k === 0 ? w : thick, Rigs.rgb(col), a, 0, 2, 0, null);
        };
        // the sheet of it, and the glow it drags behind
        sheet(0, 0.35, y0 + tall / 2, tall, wide, mid, '#8affc0', c.warn ? 0.14 : 0.2);
        for (var i = 1; i < 5; i++) sheet(i * 1.5, 0.3, y0 + tall / 2, tall, wide, mid, GREEN, (c.warn ? 0.03 : 0.085) * (1 - i * 0.18));
        // its edges: a bright line along the top, bars climbing it, threads
        sheet(0, 0.7, y0 + tall, 0.9, wide, mid, '#eafff2', 0.9);
        for (i = 0; i < 9; i++) { var y = y0 + ((time * 9 + i * (ext.y[1] - y0) / 9) % (ext.y[1] - y0)); if (y < y0 + tall) sheet(0, 0.5, y, 0.28, wide, mid, '#c8ffe0', 0.55); }
        for (i = 0; i < 46; i++) { var u = lo + ((hash(i * 3.7) * wide + time * (6 + i % 5) * (i % 2 ? 1 : -1)) % wide + wide) % wide; if (Math.abs(u - (k === 0 ? e[2] : e[0])) < 130) sheet(0, 0.42, y0 + tall / 2, tall, 0.16, u, '#eafff2', 0.4); }
        if (c.warn) return;
        // everything it is going through just now: see-through, or solid
        var decor = this.decor(), dis = this.dis(), band = 6.5;
        for (i = 0; i < decor.length; i++) {
          var d = decor[i], off = (c.at - d.p[k]) * c.dir;
          if (d.held || off < -1.5 || off > band || Math.hypot(d.p[0] - e[0], d.p[2] - e[2]) > 105) continue;
          xrayed(this, pen, renderer, d, d.k, d.q, d.p, off < 0 ? 1 + off / 1.5 : 1 - off / band, d.i);
        }
        Object.keys(dis).forEach(function (id) {
          var p = self.posOf(id), m = dis[id]; if (!p || !self.isHider(id)) return;
          var off = (c.at - p[k]) * c.dir; if (off < -1.5 || off > band || Math.hypot(p[0] - e[0], p[2] - e[2]) > 105) return;
          xrayed(self, pen, renderer, null, m[0], m[1], p, off < 0 ? 1 + off / 1.5 : 1 - off / band, Number(id) || 0);
        });
        // the hum of it going over, and the flash as it goes through you
        var mine = this.posOf(this.myId()), gap = (mine[k] - c.at) * c.dir, near = Math.abs(gap);
        if (now - hummed > 1.3 && near < 70) { hummed = now; this.sound2d('pp_ap_hum', 0.25 + 0.75 * (1 - near / 70)); }
        if (was > 0 && gap <= 0 && now - flashed > 1) { flashed = now; this.flash('rgba(120,255,170,0.34)', 300); }
        was = gap;
      }
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    Intro.register('pp_airport', {
      name: 'Jetway Terminal', tagline: 'Have your belongings ready. Be one of them.', accent: ORANGE,
      cues: [[0.4, 'pp_ap_chime', 0.8], [2.2, 'pp_ap_flap', 0.7]], shakes: [], tagAt: 3.4, tagY: 690,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var K = Intro.kit, VW = K.VW, VH = K.VH, g = ctx.createLinearGradient(0, 0, 0, VH);
        g.addColorStop(0, '#5a3ab0'); g.addColorStop(1, '#ff9a6a'); ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
        ctx.fillStyle = '#2c2440'; ctx.fillRect(0, 700, VW, VH - 700);
        var x = K.lerp(-500, VW + 300, K.seg(t, 0.4, 5.6)), y = 560 - K.inCubic(K.seg(t, 1.8, 5.6)) * 460;
        ctx.save(); ctx.translate(x, y); ctx.rotate(-K.seg(t, 2, 4) * 0.22);
        ctx.fillStyle = WHITE; ctx.fillRect(-230, -40, 440, 78); ctx.beginPath(); ctx.ellipse(210, -1, 70, 39, 0, 0, TAU); ctx.fill();
        ctx.fillStyle = ORANGE; ctx.fillRect(-230, 2, 470, 14); ctx.beginPath(); ctx.moveTo(-230, -40); ctx.lineTo(-290, -150); ctx.lineTo(-230, -150); ctx.lineTo(-150, -40); ctx.fill();
        ctx.restore();
      },
      title: function (ctx, t, d, run) {
        var K = Intro.kit, name = (run.info.name || 'Jetway Terminal').toUpperCase(), k = K.seg(t, 2.2, 3.0);
        if (k <= 0) return;
        ctx.save(); ctx.globalAlpha = k; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#16181f'; ctx.fillRect(250, 215, 1100, 150); ctx.fillStyle = '#fff3cf';
        ctx.font = 'bold ' + K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 100, 1040, 0.02) + 'px ' + K.HEAVY; ctx.fillText(name, 800, 292); ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pp_airport', {
      sky: { top: '#6a50c0', horizon: '#ff9e78', sun: [-0.5, 0.4, 0.6], clouds: 0.7, tint: '#ffb48a' },
      camera: [[16, 9, 22], [0, 4, 0], 44],
      build: function (parts, k) {
        k.box([0, -0.5, 0], [120, 1, 120], '#5c5c74'); k.box([0, 6, -6], [7, 7, 30], WHITE); k.box([0, 5.4, -6], [7.2, 1, 29], ORANGE); k.box([0, 15, -18], [0.8, 12, 6], ORANGE, { r: [-0.4, 0, 0] });
        k.box([0, 5, -8], [44, 0.7, 7], CHROME); k.box([-11, 1.4, 9], [2.2, 2.4, 1], ORANGE); k.box([-8, 1.2, 10], [1.6, 2.2, 1], TURQ); k.box([11, 1.8, 9], [2.4, 3.4, 2], STEEL);
      }
    });
  }
})(window);
