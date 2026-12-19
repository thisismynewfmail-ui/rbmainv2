/* Sainte-Lavande -- the decals, sounds, moving scenery, arrival scene and
   world-page picture of the Blackout Relay's Provence map
   (app/game/maps/relay/lavande.py).

   The rig kinds:
     lavande_cypress     the cypresses, leaning in the mistral
     lavande_wheel       the distillery's overshot wheel turning under its
                         sluice, water spilling off its paddles
     lavande_bundles     lavender hung up to dry in bunches from the beams
     lavande_drips       water dripping in the buried aqueduct channel
     lavande_bees        bees working the lavender, buzzing as you pass
     lavande_butterflies butterflies over the fields
     lavande_harvester   the harvester straddling a row, cutting its way
                         up and down the abbey's field
     lavande_peloton     the race coming through on the road outside the
                         south wall: the yellow jersey, the bunch, the car
     lavande_bell        the abbey bell: it tolls now and then, and rings
                         out for a capture
     lavande_swallows    swallows skimming the fields
     lavande_doves       white doves round the dovecotes
     lavande_sheep       a flock in the garrigue, its bells clonking
     lavande_balloon     a hot-air balloon drifting over the valley
     lavande_cicadas     the cicadas in the olives (heard more than seen)
     lavande_painter     a painter in a straw hat at his easel: the canvas
                         keeps the score, a stroke for each capture in the
                         capturer's colour (easter egg)
     lavande_pig         the truffle pig rooting under the oak on the hill,
                         and now and then he finds one (easter egg)
     lavande_sunflowers  three giant sunflowers that turn their heads to
                         whoever is carrying a flag (easter egg)
     lavande_boules      the old men at their game of boules
     lavande_laundry     washing across the village lane
     lavande_monks       the brothers walking the cloister
     lavande_cat         a cat asleep on a roof who sits up at gunfire
     lavande_candles     the altar candles flickering */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var RED = '#c4281c', BLUE = '#0d69ac';
  var LAV = ['#8a6ad8', '#a88ae8', '#7a5ac8', '#9a7ae0'];

  // ================================================================ decals
  var T = global.Textures;
  if (T && T.registerPainter) {
    var stoneBlocks = function (ctx, base, dark) {
      ctx.fillStyle = base; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = dark; ctx.lineWidth = 2;
      for (var y = 0; y < 128; y += 16) {
        ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(128, y); ctx.stroke();
        for (var x = (y / 16) % 2 ? 0 : 16; x < 128; x += 32) {
          ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y + 16); ctx.stroke();
        }
      }
    };
    var cutArch = function (ctx, cx, cy, rx, ry, ring) {
      // clear the opening, then the voussoirs round it
      ctx.save();
      ctx.globalCompositeOperation = 'destination-out';
      ctx.beginPath(); ctx.ellipse(cx, cy, rx, ry, 0, 0, TAU); ctx.fill();
      ctx.restore();
      ctx.strokeStyle = ring; ctx.lineWidth = 7;
      ctx.beginPath(); ctx.ellipse(cx, cy, rx + 3.5, ry + 3.5, 0, Math.PI, TAU); ctx.stroke();
      ctx.strokeStyle = 'rgba(80,60,30,0.5)'; ctx.lineWidth = 1.5;
      for (var i = 1; i < 12; i++) {
        var a = Math.PI + i * Math.PI / 12;
        ctx.beginPath();
        ctx.moveTo(cx + Math.cos(a) * rx, cy + Math.sin(a) * ry);
        ctx.lineTo(cx + Math.cos(a) * (rx + 7), cy + Math.sin(a) * (ry + 7));
        ctx.stroke();
      }
    };
    T.registerPainter('lavande_arch', function (ctx) {
      stoneBlocks(ctx, '#e0c890', 'rgba(120,96,56,0.35)');
      cutArch(ctx, 64, 128, 56, 112, '#d0b478');
    });
    T.registerPainter('lavande_bridge', function (ctx) {
      stoneBlocks(ctx, '#bdb2a0', 'rgba(80,72,60,0.35)');
      cutArch(ctx, 64, 150, 56, 118, '#a89c88');
    });
    T.registerPainter('lavande_arcade', function (ctx) {
      stoneBlocks(ctx, '#ecd8a8', 'rgba(120,96,56,0.3)');
      cutArch(ctx, 64, 128, 54, 100, '#d8c090');
    });
    T.registerPainter('lavande_belfry', function (ctx) {
      stoneBlocks(ctx, '#e0c890', 'rgba(120,96,56,0.35)');
      ctx.fillStyle = '#2a2420';
      for (var s = 0; s < 2; s++) {
        var x = 18 + s * 56;
        ctx.fillRect(x, 50, 36, 78);
        ctx.beginPath(); ctx.arc(x + 18, 50, 18, Math.PI, TAU); ctx.fill();
      }
      ctx.fillStyle = '#ecd8a8'; ctx.fillRect(60, 40, 8, 88);
    });
    T.registerPainter('lavande_portal', function (ctx) {
      // the archivolts over the abbey's door, the rest clear
      ctx.clearRect(0, 0, 128, 128);
      var cols = ['#d0b478', '#ecd8a8', '#c0a068', '#e0c890'];
      for (var i = 0; i < 4; i++) {
        ctx.fillStyle = cols[i];
        ctx.beginPath(); ctx.ellipse(64, 128, 64 - i * 8, 128 - i * 22, 0, Math.PI, TAU); ctx.fill();
      }
      ctx.fillStyle = '#c8b078';
      ctx.beginPath(); ctx.ellipse(64, 128, 32, 40, 0, Math.PI, TAU); ctx.fill();
      ctx.fillStyle = '#8a6ad8';
      for (var k = 0; k < 5; k++) { ctx.beginPath(); ctx.arc(44 + k * 10, 112, 3, 0, TAU); ctx.fill(); }
    });
    T.registerPainter('lavande_rose', function (ctx) {
      ctx.fillStyle = '#e0c890'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#2a3a6a'; ctx.beginPath(); ctx.arc(64, 64, 56, 0, TAU); ctx.fill();
      var cols = ['#a88ae8', '#ffd23a', '#e85a4a', '#5a9ae8'];
      for (var i = 0; i < 8; i++) {
        var a = i * TAU / 8;
        ctx.fillStyle = cols[i % 4];
        ctx.beginPath(); ctx.arc(64 + Math.cos(a) * 34, 64 + Math.sin(a) * 34, 13, 0, TAU); ctx.fill();
      }
      ctx.fillStyle = '#ffe080'; ctx.beginPath(); ctx.arc(64, 64, 14, 0, TAU); ctx.fill();
      ctx.strokeStyle = '#d0b478'; ctx.lineWidth = 6;
      ctx.beginPath(); ctx.arc(64, 64, 56, 0, TAU); ctx.stroke();
      for (var j = 0; j < 8; j++) {
        var b = j * TAU / 8 + TAU / 16;
        ctx.beginPath(); ctx.moveTo(64 + Math.cos(b) * 14, 64 + Math.sin(b) * 14);
        ctx.lineTo(64 + Math.cos(b) * 56, 64 + Math.sin(b) * 56); ctx.stroke();
      }
    });
    T.registerPainter('lavande_lintel', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      ctx.fillStyle = '#d0b478';
      ctx.beginPath(); ctx.ellipse(64, 128, 62, 124, 0, Math.PI, TAU); ctx.fill();
      ctx.save(); ctx.globalCompositeOperation = 'destination-out';
      ctx.beginPath(); ctx.ellipse(64, 128, 52, 104, 0, 0, TAU); ctx.fill();
      ctx.restore();
    });
    T.registerPainter('lavande_slit', function (ctx) {
      ctx.fillStyle = '#e0c890'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#2a2420';
      ctx.fillRect(40, 36, 48, 92); ctx.beginPath(); ctx.arc(64, 36, 24, Math.PI, TAU); ctx.fill();
      ctx.strokeStyle = '#c8b078'; ctx.lineWidth = 8;
      ctx.beginPath(); ctx.moveTo(32, 128); ctx.lineTo(32, 36); ctx.arc(64, 36, 32, Math.PI, TAU); ctx.lineTo(96, 128); ctx.stroke();
    });
    T.registerPainter('lavande_sunflower', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      for (var i = 0; i < 22; i++) {
        var a = i * TAU / 22;
        ctx.fillStyle = i % 2 ? '#f2c21e' : '#ffd84a';
        ctx.save(); ctx.translate(64, 64); ctx.rotate(a);
        ctx.beginPath(); ctx.ellipse(0, -40, 10, 24, 0, 0, TAU); ctx.fill();
        ctx.restore();
      }
      ctx.fillStyle = '#5a3a1a'; ctx.beginPath(); ctx.arc(64, 64, 28, 0, TAU); ctx.fill();
      ctx.fillStyle = '#3a2410';
      for (var j = 0; j < 40; j++) {
        var r = Math.sqrt(j / 40) * 24, b = j * 2.4;
        ctx.fillRect(64 + Math.cos(b) * r - 1.5, 64 + Math.sin(b) * r - 1.5, 3, 3);
      }
    });
    T.registerPainter('lavande_shutter', function (ctx) {
      // a window with its painted shutters open (the shutters take the
      // part's colour), geraniums in the box under it
      ctx.clearRect(0, 0, 128, 128);
      ctx.fillStyle = 'rgba(0,0,0,0.18)';
      for (var y = 8; y < 108; y += 9) { ctx.fillRect(4, y, 30, 3); ctx.fillRect(94, y, 30, 3); }
      ctx.fillStyle = '#f4f0e8'; ctx.fillRect(36, 4, 56, 104);
      ctx.fillStyle = '#3a4a5a'; ctx.fillRect(42, 10, 44, 92);
      ctx.fillStyle = '#f4f0e8'; ctx.fillRect(62, 10, 4, 92); ctx.fillRect(42, 52, 44, 4);
      ctx.fillStyle = 'rgba(255,255,255,0.25)'; ctx.fillRect(46, 14, 12, 34);
      ctx.fillStyle = '#a84e2e'; ctx.fillRect(30, 108, 68, 20);
      ctx.fillStyle = '#e83a4a';
      for (var f = 0; f < 6; f++) { ctx.beginPath(); ctx.arc(38 + f * 10, 106, 6, 0, TAU); ctx.fill(); }
      ctx.fillStyle = '#4a8a3a';
      for (var g = 0; g < 5; g++) ctx.fillRect(42 + g * 10, 102, 4, 6);
    });
    T.registerPainter('lavande_door', function (ctx) {
      ctx.fillStyle = '#e0c890'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#6a4a2a';
      ctx.fillRect(14, 30, 100, 98); ctx.beginPath(); ctx.arc(64, 30, 50, Math.PI, TAU); ctx.fill();
      ctx.strokeStyle = '#4a3018'; ctx.lineWidth = 3;
      for (var x = 30; x < 114; x += 17) { ctx.beginPath(); ctx.moveTo(x, 4); ctx.lineTo(x, 128); ctx.stroke(); }
      ctx.fillStyle = '#2a2a2a';
      for (var k = 0; k < 4; k++) for (var j = 0; j < 2; j++) ctx.fillRect(24 + k * 26, 50 + j * 46, 5, 5);
      ctx.fillStyle = '#c8a040'; ctx.beginPath(); ctx.arc(98, 86, 5, 0, TAU); ctx.fill();
    });
    T.registerPainter('lavande_pigeonholes', function (ctx) {
      stoneBlocks(ctx, '#e0c890', 'rgba(120,96,56,0.3)');
      for (var r = 0; r < 3; r++) {
        ctx.fillStyle = '#d8c8a0'; ctx.fillRect(0, 34 + r * 38, 128, 6);
        for (var c = 0; c < 6; c++) {
          var x = 10 + c * 20, y = 12 + r * 38;
          ctx.fillStyle = '#2a2420';
          ctx.fillRect(x, y + 6, 10, 16); ctx.beginPath(); ctx.arc(x + 5, y + 6, 5, Math.PI, TAU); ctx.fill();
        }
      }
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    GA.register('br_lavande_bell', function (vol) {
      // the abbey bell: a deep strike and its hum dying away
      this.tone({ type: 'sine', freq: 196, dur: 3.2, gain: 0.12 * vol });
      this.tone({ type: 'sine', freq: 392, dur: 2.2, gain: 0.05 * vol });
      this.tone({ type: 'sine', freq: 466, dur: 1.6, gain: 0.03 * vol });
      this.tone({ type: 'triangle', freq: 587, dur: 0.8, gain: 0.03 * vol });
    });
    GA.register('br_lavande_cicada', function (vol) {
      for (var i = 0; i < 14; i++) {
        this.later(i * 90, function () { this.noise({ filter: 'bandpass', freq: 5200, dur: 0.07, gain: 0.03 * vol }); });
      }
    });
    GA.register('br_lavande_bikebell', function (vol) {
      this.tone({ type: 'sine', freq: 2400, freqEnd: 2350, dur: 0.35, gain: 0.05 * vol });
      this.later(180, function () { this.tone({ type: 'sine', freq: 2400, freqEnd: 2350, dur: 0.4, gain: 0.05 * vol }); });
    });
    GA.register('br_lavande_sheepbell', function (vol) {
      this.tone({ type: 'triangle', freq: 640, freqEnd: 620, dur: 0.3, gain: 0.04 * vol });
      this.tone({ type: 'sine', freq: 1580, dur: 0.18, gain: 0.015 * vol });
    });
    GA.register('br_lavande_buzz', function (vol) {
      this.tone({ type: 'sawtooth', freq: 230, freqEnd: 250, dur: 0.9, gain: 0.012 * vol });
      this.tone({ type: 'sawtooth', freq: 236, freqEnd: 222, dur: 0.9, gain: 0.010 * vol });
    });
    GA.register('br_lavande_splash', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 400, dur: 0.7, gain: 0.05 * vol });
    });
    GA.register('br_lavande_clack', function (vol) {
      this.tone({ type: 'square', freq: 1700, freqEnd: 900, dur: 0.05, gain: 0.05 * vol });
      this.noise({ filter: 'highpass', freq: 2500, dur: 0.05, gain: 0.04 * vol });
    });
    GA.register('br_lavande_meow', function (vol) {
      this.tone({ type: 'triangle', freq: 640, freqEnd: 900, dur: 0.18, gain: 0.04 * vol });
      this.later(160, function () { this.tone({ type: 'triangle', freq: 900, freqEnd: 520, dur: 0.3, gain: 0.04 * vol }); });
    });
    GA.register('br_lavande_grunt', function (vol) {
      this.tone({ type: 'sawtooth', freq: 110, freqEnd: 80, dur: 0.25, gain: 0.05 * vol });
      this.noise({ filter: 'lowpass', freq: 500, dur: 0.2, gain: 0.03 * vol });
    });
    GA.register('br_lavande_chime', function (vol) {
      // the bicycle bell's cousin for the arrival: a bright little two-note
      this.tone({ type: 'sine', freq: 1568, dur: 0.6, gain: 0.04 * vol });
      this.later(140, function () { this.tone({ type: 'sine', freq: 2093, dur: 0.8, gain: 0.04 * vol }); });
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var child = Rigs.child, point = Rigs.point, hash = Rigs.hash, approach = Rigs.approach;
    var dist = function (a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); };
    var near = function (ctx, p, r) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return v && dist(v.eye, p) < r;
    };
    /* The valley's people -- the harvester's driver, the peloton, the
       balloonist, the painter, the old men at boules, the brothers in the
       cloister -- are the shared mannequins (static/js/game/mannequin.js,
       through RelayFolk in blackout_relay_rigs.js). */
    var folk = function () { return global.Mannequin && global.RelayFolk ? global.RelayFolk : null; };
    var person = function (pen, f, o, fine) { var F = folk(); return F ? F.person(pen, f, o, fine) : null; };
    var smooth = function (x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };
    var carrier = function (ctx, from, range) {
      var spots = ctx.flagSpots ? ctx.flagSpots() : [];
      var best = null, bd = range;
      for (var i = 0; i < spots.length; i++) {
        var s = spots[i];
        if (s.state !== 'carried' || !s.pos) continue;
        var d = dist(s.pos, from);
        if (d < bd) { bd = d; best = s.pos; }
      }
      return best;
    };

    // ------------------------------------------------------ cypresses
    Rigs.register('lavande_cypress', function (spec) {
      var S = spec.s || 1, seed = spec.seed || 0;
      var me = { radius: 30, at: spec.p, kind: 'lavande_cypress' };
      me.draw = function (pen, t) {
        var gust = Math.sin(t * 0.31 + seed) * 0.5 + 0.5;
        var lean = 0.03 + gust * 0.05 + Math.sin(t * 1.7 + seed * 3) * 0.012;
        var f = child(Rigs.frame(spec.p, seed, S), [0, 0, 0], 0, 0, -lean);
        pen.part(f, 'cone', [0, 6.5, 0], [3.4, 13.0, 3.4], '#2a4a2a');
        pen.part(f, 'cone', [0.3, 5.5, 0.4], [2.8, 10.0, 2.8], '#355a32');
        pen.part(f, 'sph', [0, 1.6, 0], [3.2, 3.6, 3.2], '#2a4a2a');
      };
      return me;
    });

    // --------------------------------------------------- the mill wheel
    Rigs.register('lavande_wheel', function (spec, ctx) {
      var R = spec.r || 6, W = spec.w || 4;
      var me = { radius: 60, at: spec.p, kind: 'lavande_wheel', last: -10 };
      me.update = function (dt, t) {
        if (t - me.last > 2.4 && near(ctx, spec.p, 45)) { me.last = t; if (ctx.sound) ctx.sound('br_lavande_splash', spec.p, 1.0); }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        var w = child(f, [0, 0, 0], -t * 0.7, 0, 0);
        pen.part(w, 'cyl', [0, 0, 0], [W + 1.2, 1.2, 1.2], '#5a4030', { rz: Math.PI / 2 });
        for (var i = 0; i < 16; i++) {
          var a = i * TAU / 16;
          var c = Math.cos(a), s = Math.sin(a);
          for (var side = -1; side <= 1; side += 2) {
            pen.part(w, 'box', [side * W / 2, c * R, s * R], [0.4, 0.5, 2.5], '#6a4a2a', { rx: a });
          }
          pen.part(w, 'box', [0, c * (R - 0.6), s * (R - 0.6)], [W, 1.4, 0.3], '#7a5a3a', { rx: a });
          if (i % 2 === 0) {
            for (var side2 = -1; side2 <= 1; side2 += 2) {
              pen.part(w, 'box', [side2 * W / 2, c * R / 2, s * R / 2], [0.3, R, 0.3], '#5a4030', { rx: a });
            }
          }
        }
        // the water: the sluice pouring onto the wheel's top, the spill
        for (var k = 0; k < 6; k++) {
          var ph = (t * 1.6 + k / 6) % 1;
          pen.part(f, 'box', [0, R + 6 - ph * 3, -1.5 + ph * 1.5], [W * 0.8, 1.4, 0.6], '#bfe4f4', { a: 0.55 });
          var ph2 = (t * 1.3 + k / 6) % 1;
          pen.part(f, 'sph', [(hash(k) - 0.5) * W, -R * 0.6 - ph2 * 2, R * 0.7 + ph2 * 1.5], [0.8, 0.8, 0.8], '#e8f6ff', { a: 0.6 * (1 - ph2) });
        }
      };
      return me;
    });

    // ------------------------------------------------- drying lavender
    Rigs.register('lavande_bundles', function (spec) {
      var A = spec.area || [spec.p[0] - 10, spec.p[0] + 10, spec.p[2] - 10, spec.p[2] + 10];
      var n = spec.n || 20, list = [];
      for (var i = 0; i < n; i++) {
        list.push({ x: A[0] + (A[1] - A[0]) * hash(i * 3.1 + 0.2), z: A[2] + (A[3] - A[2]) * hash(i * 7.7 + 0.5),
                    drop: 1.0 + hash(i * 1.3) * 1.6, c: LAV[i % LAV.length], ph: hash(i * 5.3) * 6 });
      }
      var me = { radius: 50, at: spec.p, kind: 'lavande_bundles' };
      me.draw = function (pen, t) {
        if (!pen.near && pen.away(spec.p) > 160) return;
        for (var i = 0; i < list.length; i++) {
          var b = list[i];
          var f = child(Rigs.frame([b.x, spec.p[1], b.z], b.ph, 1), [0, 0, 0], Math.sin(t * 1.1 + b.ph) * 0.06, 0, 0);
          pen.part(f, 'box', [0, -b.drop / 2, 0], [0.06, b.drop, 0.06], '#d8c8a0');
          pen.part(f, 'box', [0, -b.drop - 0.5, 0], [0.5, 1.0, 0.5], '#6a8a4a');
          pen.part(f, 'cone', [0, -b.drop - 1.8, 0], [1.1, 1.8, 1.1], b.c, { rx: Math.PI });
        }
      };
      return me;
    });

    Rigs.register('lavande_drips', function (spec, ctx) {
      var x0 = spec.x0, x1 = spec.x1;
      var me = { radius: Math.abs(x1 - x0) / 2 + 20, at: [(x0 + x1) / 2, spec.p[1], spec.p[2]], kind: 'lavande_drips' };
      me.draw = function (pen, t) {
        for (var i = 0; i < 12; i++) {
          var x = x0 + (x1 - x0) * hash(i * 2.7 + 1);
          var ph = ((t + hash(i) * 5) % 2.2) / 2.2;
          var y = spec.p[1] - ph * ph * 5.4;
          pen.part(Rigs.frame([x, y, spec.p[2] + (hash(i * 1.7) - 0.5) * 6], 0, 1), 'sph', [0, 0, 0], [0.22, 0.4, 0.22], '#bfe4f4', { a: 0.8 });
        }
      };
      return me;
    });

    // ------------------------------------------- bees and butterflies
    Rigs.register('lavande_bees', function (spec, ctx) {
      var n = spec.n || 12, R = spec.r || 20;
      var me = { radius: R + 20, at: spec.p, kind: 'lavande_bees', last: -10 };
      me.update = function (dt, t) {
        if (t - me.last > 1.0 && near(ctx, spec.p, Math.min(R, 18))) { me.last = t; if (ctx.sound) ctx.sound('br_lavande_buzz', spec.p, 0.8); }
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 120) return;
        for (var i = 0; i < n; i++) {
          var a = t * (0.6 + hash(i) * 0.5) + i * 2.1;
          var rr = R * (0.3 + 0.7 * hash(i * 3.3));
          var p = [spec.p[0] + Math.cos(a) * rr + Math.sin(t * 3.1 + i) * 1.4,
                   spec.p[1] + 0.8 + Math.abs(Math.sin(t * 2.3 + i)) * 1.6,
                   spec.p[2] + Math.sin(a * 1.3) * rr * 0.7 + Math.cos(t * 2.7 + i) * 1.4];
          var f = Rigs.frame(p, a + Math.PI / 2, 1);
          pen.part(f, 'box', [0, 0, 0], [0.3, 0.3, 0.5], '#f2c21e');
          pen.part(f, 'box', [0, 0, -0.12], [0.32, 0.32, 0.12], '#1a1a1a');
          var flap = Math.sin(t * 60 + i) * 0.6;
          pen.part(child(f, [0.15, 0.18, 0], 0, 0, flap), 'box', [0.25, 0, 0], [0.5, 0.04, 0.3], '#ffffff', { a: 0.6 });
          pen.part(child(f, [-0.15, 0.18, 0], 0, 0, -flap), 'box', [-0.25, 0, 0], [0.5, 0.04, 0.3], '#ffffff', { a: 0.6 });
        }
      };
      return me;
    });

    Rigs.register('lavande_butterflies', function (spec) {
      var n = spec.n || 6, R = spec.r || 20;
      var cols = ['#ffffff', '#ffd23a', '#ff9a3a', '#8ab8ff', '#e8a0e8'];
      var me = { radius: R + 20, at: spec.p, kind: 'lavande_butterflies' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 140) return;
        for (var i = 0; i < n; i++) {
          var a = t * 0.25 * (hash(i) > 0.5 ? 1 : -1) + i * 1.7;
          var p = [spec.p[0] + Math.cos(a) * R * (0.4 + 0.6 * hash(i * 2.2)), spec.p[1] + Math.sin(t * 1.4 + i) * 1.5 + 1,
                   spec.p[2] + Math.sin(a * 0.8) * R * 0.6];
          var f = Rigs.frame(p, a, 1);
          var flap = 0.2 + Math.abs(Math.sin(t * 9 + i)) * 1.1;
          var c = cols[i % cols.length];
          pen.part(child(f, [0.05, 0, 0], 0, 0, flap), 'box', [0.5, 0, 0], [1.0, 0.04, 0.9], c);
          pen.part(child(f, [-0.05, 0, 0], 0, 0, -flap), 'box', [-0.5, 0, 0], [1.0, 0.04, 0.9], c);
          pen.part(f, 'box', [0, 0, 0], [0.12, 0.12, 0.7], '#2a2a2a');
        }
      };
      return me;
    });

    // ------------------------------------------------- the harvester
    Rigs.register('lavande_harvester', function (spec) {
      var x0 = spec.x0, x1 = spec.x1, span = Math.abs(x1 - x0);
      var me = { radius: span / 2 + 40, at: [(x0 + x1) / 2, spec.p[1], spec.p[2]], kind: 'lavande_harvester' };
      me.draw = function (pen, t) {
        var k = (t * 2.2 / span) % 2, u = k < 1 ? k : 2 - k;
        var x = x0 + (x1 - x0) * u;
        var dir = (k < 1) === (x1 > x0) ? 1 : -1;
        var f = Rigs.frame([x, spec.p[1], spec.p[2]], dir > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
        // a straddle harvester: legs either side of the row, the cab high
        for (var s = -1; s <= 1; s += 2) {
          pen.part(f, 'box', [s * 2.0, 2.4, 0], [0.6, 3.6, 5.0], '#2a6ad8');
          for (var w = -1; w <= 1; w += 2) {
            pen.part(child(f, [s * 2.0, 0.9, w * 1.8], t * 2 * dir, 0, 0), 'cyl', [0, 0, 0], [1.8, 0.7, 1.8], '#1a1a1e', { rz: Math.PI / 2 });
          }
        }
        pen.part(f, 'box', [0, 4.6, 0], [4.8, 1.0, 5.6], '#2a6ad8');
        // the cab, tall enough for its driver sat in it
        pen.part(f, 'box', [0, 6.7, -0.8], [2.6, 3.2, 2.6], '#cfe8ff', { m: 'glass', a: 0.6 });
        pen.part(f, 'box', [0, 8.4, -0.8], [3.0, 0.3, 3.0], '#ffd23a');
        pen.part(f, 'box', [0, 1.8, 3.0], [3.2, 1.2, 1.2], '#c8c8c8', { m: 'metal' });
        // the driver in a beret, hands on the wheel, looking down at the row
        var F = folk(), M = global.Mannequin;
        if (F) {
          var drv = child(f, [0, 5.1, -1.55], 0, 0, 0);
          var o = M.merge(M.idle(t, 2), { sit: 'chair', seat: 0.32, scale: 0.7, lean: 0.16, nod: 0.25,
                                           turn: Math.sin(t * 0.3) * 0.3, hat: 'beret', hatColour: '#2a3a5a', t: t });
          var wheel = [0, 1.75, 1.25];
          o.aimL = F.trunk([0.45, wheel[1], wheel[2]], o);
          o.aimR = F.trunk([-0.45, wheel[1], wheel[2] - 0.05], o);
          person(pen, drv, o);
          pen.part(child(drv, [0, wheel[1] - 0.05, wheel[2] + 0.1], -0.7, 0, 0), 'torus', [0, 0, 0], [0.9, 0.5, 0.9], '#1a1a1e');
        }
        // cut lavender flying out behind
        for (var i = 0; i < 6; i++) {
          var ph = (t * 1.5 + i / 6) % 1;
          pen.part(f, 'box', [(hash(i) - 0.5) * 2, 2.6 + ph * 2, -3 - ph * 4], [0.4, 0.06, 0.3], LAV[i % 4], { a: 1 - ph, rx: t * 4 + i });
        }
      };
      return me;
    });

    // --------------------------------------------- the race goes by
    Rigs.register('lavande_peloton', function (spec, ctx) {
      var x0 = spec.x0, x1 = spec.x1, span = Math.abs(x1 - x0), dir = x1 > x0 ? 1 : -1;
      var me = { radius: 1e5, at: spec.p, kind: 'lavande_peloton', rang: -100 };
      /* The yellow jersey away on his own (a yellow vest over the
         mannequin, a yellow helmet), then the bunch in threes, wheel to
         wheel, in their teams' helmets. */
      var TEAMS = ['#e83a2a', '#2a6ad8', '#2ab84a', '#f2f2f2', '#ff8a2a', '#8a3aff', '#1a1a1a', '#e85aa8'];
      var riders = [{ back: 0, lane: 0.6, c: '#ffd23a', lead: true }];
      for (var i = 0; i < 15; i++) {
        var row = Math.floor(i / 3), col = i % 3;
        riders.push({ back: 12 + row * 6.6 + hash(i * 1.7) * 0.8,
                      lane: (col - 1) * 3.9 + (row % 2 ? 0.6 : -0.4) + (hash(i * 3.1) - 0.5) * 0.4,
                      c: TEAMS[Math.floor(hash(i * 5.7) * TEAMS.length)] });
      }
      function lead(t) { return ((t * 24) % (span + 900)) - 450; }
      me.update = function (dt, t) {
        var s = lead(t);
        if (s < 0 || s > span) return;
        var at = [x0 + dir * s, spec.p[1], spec.p[2]];
        var v = ctx.viewer ? ctx.viewer() : null;
        if (v && Math.abs(v.eye[0] - at[0]) < 60 && Math.abs(v.eye[2] - at[2]) < 120 && t - me.rang > 6) {
          me.rang = t;
          if (ctx.sound) ctx.sound('br_lavande_bikebell', at, 1.6);
        }
      };
      me.draw = function (pen, t) {
        var s0 = lead(t);
        for (var i = 0; i < riders.length + 2; i++) {
          var r = riders[i] || { back: i === riders.length ? 80 : -24, lane: 0, c: '#ffffff' };
          var s = s0 - r.back;
          if (s < -20 || s > span + 20) continue;
          var at = [x0 + dir * s, spec.p[1], spec.p[2] + r.lane];
          if (pen.away(at) > 700) continue;
          var f = Rigs.frame(at, dir > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
          if (i === riders.length) {
            // the team car, spare bikes on its roof
            pen.part(f, 'box', [0, 1.2, 0], [3.4, 1.6, 7.0], '#f2f2f2');
            pen.part(f, 'box', [0, 2.4, -0.6], [3.0, 1.0, 3.6], '#1a2a3a', { m: 'glass' });
            pen.part(f, 'box', [0, 3.6, 0], [0.2, 1.4, 4.0], '#e83a2a');
            for (var w = -1; w <= 1; w += 2) for (var z = -1; z <= 1; z += 2) {
              pen.part(f, 'cyl', [w * 1.6, 0.5, z * 2.4], [1.0, 0.5, 1.0], '#1a1a1e', { rz: Math.PI / 2 });
            }
            continue;
          }
          var F = folk(), M = global.Mannequin;
          if (!F) continue;
          var fine = pen.away(at) < 90;
          if (i === riders.length + 1) {
            // the camera motorbike ahead of the race: the rider, and the
            // cameraman sat behind him facing back, the camera on his shoulder
            for (var e = -1; e <= 1; e += 2) {
              pen.part(child(f, [0, 0.75, e * 1.5], s / 0.75, 0, 0), 'cyl', [0, 0, 0], [1.5, 0.45, 1.5], '#1a1a1e', { rz: Math.PI / 2 });
            }
            pen.part(f, 'rbox', [0, 1.4, 0.2], [1.0, 1.0, 3.2], '#2a2a2a');
            pen.part(f, 'rbox', [0, 1.95, -0.6], [0.9, 0.3, 2.4], '#1a1a1e');
            pen.part(f, 'box', [0, 2.7, 1.25], [1.6, 0.12, 0.12], '#9aa0a8', { m: 'metal' });
            var peg = F.leg(1.15 - 2.6, 0.55);
            var ro = { sit: 'chair', seat: 2.1, ll: peg.s + Math.PI / 2, rl: peg.s + Math.PI / 2, lk: peg.k - Math.PI / 2,
                       rk: peg.k - Math.PI / 2, spread: 0.1, lean: 0.25, hat: F.HATS.helmet, hatColour: '#1a1a1a', visor: true, t: t };
            ro.aimL = F.trunk([0.8, 2.7, 1.25 - 0.1], ro);
            ro.aimR = F.trunk([-0.8, 2.7, 1.25 - 0.1], ro);
            person(pen, child(f, [0, 0, 0.1], 0, 0, 0), ro, fine);
            var co = { sit: 'chair', seat: 2.15, ll: peg.s + Math.PI / 2 + 0.2, rl: peg.s + Math.PI / 2 + 0.2,
                       lk: peg.k - Math.PI / 2, rk: peg.k - Math.PI / 2, spread: 0.15, lean: 0.05, hat: 'cap',
                       hatColour: '#2a6ad8', backwards: true, t: t, turn: -0.2 };
            co.aimR = [-0.75, 2.45, 0.5];
            co.aimL = [0.6, 2.2, 1.2];
            var cf = person(pen, child(f, [0, 0, -1.45], 0, Math.PI, 0), co, fine);
            if (cf) pen.part(child(cf.trunk, [-0.95, 2.6, 0.45], 0, -0.2, 0), 'box', [0, 0, 0.3], [0.6, 0.7, 1.4], '#1a1a1a');
            continue;
          }
          var crank = s / 16 * TAU + i * 1.3;
          F.bike(pen, f, { colour: r.c === '#ffd23a' ? '#1a1a1a' : r.c, race: true, spin: s / F.BIKE.wheel, crank: crank });
          var o = M.merge(F.ride(crank, { race: true }), { hat: F.HATS.helmet, hatColour: r.c, band: '#1a1a1a', t: t,
                                                            turn: Math.sin(t * 0.4 + i) * 0.15 });
          if (r.lead) o.kit = [{ k: 'vest', c: '#ffd23a' }];
          person(pen, f, o, fine);
        }
      };
      return me;
    });

    // ------------------------------------------------- the abbey bell
    Rigs.register('lavande_bell', function (spec, ctx) {
      var me = { radius: 400, at: spec.p, kind: 'lavande_bell', swing: 0, ring: -100, toll: 0 };
      me.event = function (kind) {
        if (kind === 'flag_capture') {
          me.ring = Rigs.clock();
          if (ctx.sound) {
            ctx.sound('br_lavande_bell', spec.p, 4.0);
            setTimeout(function () { ctx.sound('br_lavande_bell', spec.p, 3.5); }, 900);
            setTimeout(function () { ctx.sound('br_lavande_bell', spec.p, 3.0); }, 1800);
          }
        }
      };
      me.update = function (dt, t) {
        var period = 75 + (spec.p[0] > 0 ? 9 : 0);
        var k = t % period;
        if (k < dt * 1.5 && t - me.toll > 10) { me.toll = t; if (ctx.sound && near(ctx, spec.p, 260)) ctx.sound('br_lavande_bell', spec.p, 2.0); }
      };
      me.draw = function (pen, t) {
        var ringing = t - me.ring < 6;
        var amp = ringing ? 0.9 : (t % 75 < 4 ? 0.35 : 0.04);
        var f = child(Rigs.frame(spec.p, 0, 1), [0, 2.2, 0], Math.sin(t * 3.2) * amp, 0, 0);
        pen.part(Rigs.frame(spec.p, 0, 1), 'box', [0, 2.4, 0], [6.4, 0.6, 0.8], '#4a3020');
        pen.part(f, 'bell', [0, -1.6, 0], [3.2, 3.2, 3.2], '#b08840', { m: 'metal' });
        pen.part(f, 'sph', [0, -3.2 + Math.sin(t * 3.2 + 1) * 0.2, 0], [0.6, 0.6, 0.6], '#5a4020');
      };
      return me;
    });

    // ------------------------------------------------- birds and beasts
    Rigs.register('lavande_swallows', function (spec) {
      var n = spec.n || 6, R = spec.r || 60;
      var me = { radius: R + 60, at: spec.p, kind: 'lavande_swallows' };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var a = t * (0.5 + hash(i) * 0.4) + i * 1.3;
          var p = [spec.p[0] + Math.sin(a) * R * (0.5 + 0.5 * hash(i * 2.1)), spec.p[1] + Math.sin(a * 2.3 + i) * 10,
                   spec.p[2] + Math.cos(a * 0.7) * R * 0.6];
          var dx = Math.cos(a), dz = -Math.sin(a * 0.7) * 0.7 * 0.7;
          var f = Rigs.frame(p, Math.atan2(dx, dz), 1);
          var flap = Math.sin(t * 14 + i) * 0.5;
          pen.part(f, 'box', [0, 0, 0], [0.4, 0.35, 1.2], '#1a1a3a');
          pen.part(f, 'box', [0, -0.1, 0.4], [0.3, 0.2, 0.3], '#e8d8c8');
          pen.part(child(f, [0.15, 0.1, 0], 0, 0, flap - 0.3), 'box', [0.9, 0, -0.2], [1.8, 0.05, 0.5], '#1a1a3a', { ry: -0.4 });
          pen.part(child(f, [-0.15, 0.1, 0], 0, 0, -flap + 0.3), 'box', [-0.9, 0, -0.2], [1.8, 0.05, 0.5], '#1a1a3a', { ry: 0.4 });
          pen.part(f, 'box', [0, 0, -0.9], [0.5, 0.05, 0.8], '#1a1a3a');
        }
      };
      return me;
    });

    Rigs.register('lavande_doves', function (spec, ctx) {
      if (!global.Fauna) return null;
      return global.Fauna.Flock(spec, ctx, { kind: 'pigeon', n: spec.n || 6, mode: 'soar', r: spec.r || 20, alt: 6,
        look: function () { return { body: '#f4f4f0', wing: '#ececea', tip: '#c8c8c8', belly: '#ffffff', head: '#f4f4f0' }; } });
    });

    Rigs.register('lavande_sheep', function (spec, ctx) {
      if (!global.Fauna) return null;
      var herd = global.Fauna.Herd(spec, ctx, { kind: 'sheep', n: spec.n || 6, area: spec.area });
      if (!herd) return null;
      var last = -10;
      var update = herd.update;
      herd.update = function (dt, t, c) {
        if (update) update.call(herd, dt, t, c);
        if (t - last > 3.5 && near(ctx, spec.p, 60)) { last = t; if (ctx.sound) ctx.sound('br_lavande_sheepbell', spec.p, 1.0); }
      };
      return herd;
    });

    Rigs.register('lavande_balloon', function (spec) {
      var R = spec.r || 200;
      var me = { radius: 1e5, at: spec.p, kind: 'lavande_balloon' };
      var stripes = ['#e83a2a', '#ffd23a', '#8a6ad8', '#2ab84a', '#ff8a2a', '#2a6ad8'];
      me.draw = function (pen, t) {
        var a = t * 0.012;
        var at = [spec.p[0] + Math.sin(a) * R, spec.p[1] + Math.sin(t * 0.07) * 14, spec.p[2] + Math.cos(a) * R * 0.6];
        if (pen.away(at) > 1500) return;
        var f = Rigs.frame(at, t * 0.05, 1);
        for (var i = 0; i < 6; i++) {
          pen.part(child(f, [0, 0, 0], 0, i * Math.PI / 6, 0), 'sph', [0, 14, 0], [2.6, 26, 22], stripes[i]);
        }
        pen.part(f, 'cone', [0, 2.6, 0], [10, 6, 10], stripes[0], { rx: Math.PI });
        for (var s = 0; s < 4; s++) {
          var q = s * TAU / 4 + 0.4;
          pen.rod(point(f, [Math.cos(q) * 4.0, 0, Math.sin(q) * 4.0]), point(f, [Math.cos(q) * 1.4, -5.6, Math.sin(q) * 1.4]), 0.1, '#3a3a3a');
        }
        pen.part(f, 'box', [0, -6.6, 0], [3.0, 2.0, 3.0], '#8a6a42');
        var burn = Math.sin(t * 0.9) > 0.6;
        if (burn) pen.part(f, 'flame', [0, -3.6, 0], [1.2, 2.4, 1.2], '#ffb040', { m: 'neon' });
        // the balloonist stood in the basket, a hand up on the burner's
        // valve, looking out over the valley
        var F = folk(), M = global.Mannequin;
        if (F) {
          var bf = child(f, [0.3, -7.55, 0.2], 0, -t * 0.05 + Math.sin(t * 0.13) * 0.8, 0);
          var o = M.merge(M.idle(t, 8), { scale: 0.6, hat: 'cap', hatColour: '#2a6ad8', t: t });
          o.aimL = F.trunk(F.inFrame(bf, point(f, [0, -4.6, 0])), o);
          if (!burn) o.aimL = null;
          person(pen, bf, o);
        }
      };
      return me;
    });

    Rigs.register('lavande_cicadas', function (spec, ctx) {
      var me = { radius: 80, at: spec.p, kind: 'lavande_cicadas', last: -10 };
      me.update = function (dt, t) {
        if (t - me.last > 4.5 && near(ctx, spec.p, 70)) { me.last = t; if (ctx.sound) ctx.sound('br_lavande_cicada', spec.p, 1.0); }
      };
      me.draw = function (pen, t) {
        if (!pen.near) return;
        for (var i = 0; i < (spec.n || 2); i++) {
          var f = Rigs.frame([spec.p[0] + i * 3.1, spec.p[1] + (i % 2) * 1.2, spec.p[2] + i * 1.7], i, 1);
          pen.part(f, 'box', [0, 0, 0], [0.3, 0.25, 0.7], '#4a5a3a');
          pen.part(f, 'box', [0, 0.14, -0.1], [0.5, 0.04, 0.8], '#cfe8e0', { a: 0.6 });
        }
      };
      return me;
    });

    // ------------------------------------- the painter (easter egg)
    Rigs.register('lavande_painter', function (spec, ctx) {
      var strokes = [], tally = { red: 0, blue: 0 };
      var me = { radius: 70, at: spec.p, kind: 'lavande_painter', tip: -10 };
      me.event = function (kind, msg) {
        if (kind === 'flag_capture' && msg && tally[msg.team] !== undefined) {
          tally[msg.team] += 1;
          strokes.push(msg.team);
          if (strokes.length > 20) strokes.shift();
          me.tip = Rigs.clock();
        }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        var e = child(f, [1.6, 0, 2.4], 0, 0, 0);
        pen.rod(point(e, [-1.2, 0, -0.6]), point(e, [-0.9, 6.2, 0]), 0.18, '#8a6a42');
        pen.rod(point(e, [1.2, 0, -0.6]), point(e, [0.9, 6.2, 0]), 0.18, '#8a6a42');
        pen.rod(point(e, [0, 0, 1.4]), point(e, [0, 6.0, 0.1]), 0.18, '#8a6a42');
        // the canvas: the abbey in its lavender, and the score in strokes
        var cv = child(e, [0, 4.4, -0.2], -0.12, 0, 0);
        pen.part(cv, 'box', [0, 0, 0], [4.4, 3.4, 0.12], '#f6f0e0');
        pen.part(cv, 'box', [0, 0.9, -0.08], [4.2, 1.5, 0.04], '#ffc496');
        pen.part(cv, 'box', [0, -0.75, -0.08], [4.2, 1.8, 0.04], '#8a6ad8');
        pen.part(cv, 'box', [0.4, 0.4, -0.1], [1.4, 0.9, 0.04], '#e0c890');
        pen.part(cv, 'box', [0.9, 1.0, -0.1], [0.4, 0.8, 0.04], '#e0c890');
        var nr = 0, nb = 0;
        for (var i = 0; i < strokes.length; i++) {
          var red = strokes[i] === 'red';
          var k = red ? nr++ : nb++;
          pen.part(cv, 'box', [(red ? -1.6 : 1.0) + (k % 6) * 0.22, -1.1 + Math.floor(k / 6) * 0.5, -0.12], [0.1, 0.42, 0.04], red ? RED : BLUE);
        }
        // the painter in his straw hat, stood to the right of the easel: the
        // brush going at the canvas, the palette held out in the left hand,
        // a step back now and then to look; the hat tipped for a capture
        var F = folk(), M = global.Mannequin;
        if (!F) return;
        var tipped = t - me.tip < 1.6;
        var back = smooth(Math.sin(t * 0.17) * 3 - 2.2);
        var pf = child(f, [2.6, 0, 0.45 - back * 1.2], 0, -0.25, 0);
        var palette = function (pn, h) {
          pn.part(h, 'box', [0.1, 0.05, 0.4], [1.2, 0.08, 0.9], '#c89a5a', { rz: 0.2 });
          if (pn.near !== false) for (var d = 0; d < 4; d++) pn.part(h, 'box', [-0.2 + d * 0.25, 0.12, 0.25 + (d % 2) * 0.3], [0.18, 0.06, 0.18], [RED, BLUE, '#8a6ad8', '#ffd23a'][d]);
        };
        var brush = function (pn, h) {
          pn.part(h, 'cyl', [0, 0.1, 0.45], [0.08, 1.1, 0.08], '#8a6a42', { rx: 1.2 });
          pn.part(h, 'cyl', [0, 0.32, 0.95], [0.12, 0.2, 0.12], '#4a3a8a', { rx: 1.2 });
        };
        var o = M.merge(M.idle(t, 4), { hat: F.HATS.straw, hatColour: '#e8d08a', hatTip: tipped ? 0.6 : 0,
                                         kit: [{ k: 'neckerchief', c: '#c84a3a' }], hold: brush, holdL: palette, t: t });
        var stroke = [Math.sin(t * 2.6) * 0.5, Math.sin(t * 1.9) * 0.4, 0];
        var target = F.inFrame(pf, point(cv, [stroke[0], stroke[1], -0.2]));
        if (back < 0.5) o.aimR = F.trunk(target, o);
        else { o.ra = -0.3; o.rx = 0.12; o.nod = -0.08; }
        o.aimL = [1.2, 1.2, 1.0];
        if (tipped) { o.nod = 0.3; o.turn = 0.4; }
        person(pen, pf, o);
      };
      return me;
    });

    // ---------------------------------------- the truffle pig (egg)
    Rigs.register('lavande_pig', function (spec, ctx) {
      var R = spec.r || 5;
      var me = { radius: 50, at: spec.p, kind: 'lavande_pig', last: -10 };
      me.update = function (dt, t) {
        var cyc = t % 22;
        if (cyc > 14 && cyc < 14.2 && t - me.last > 5 && near(ctx, spec.p, 40)) { me.last = t; if (ctx.sound) ctx.sound('br_lavande_grunt', spec.p, 1.0); }
      };
      me.draw = function (pen, t) {
        var cyc = t % 22, digging = cyc > 11 && cyc < 16;
        var a = digging ? 11 * 0.35 : Math.min(cyc, 11) * 0.35;
        var at = [spec.p[0] + Math.sin(a) * R, spec.p[1], spec.p[2] + Math.cos(a) * R];
        var f = Rigs.frame(at, a + Math.PI / 2, 1);
        var nose = digging ? 0.5 + Math.sin(t * 12) * 0.12 : 0.1;
        pen.part(f, 'rbox', [0, 1.3, 0], [1.9, 1.7, 3.0], '#f0a8a0');
        pen.part(child(f, [0, 1.5, 1.4], nose, 0, 0), 'rbox', [0, 0, 0.5], [1.4, 1.3, 1.2], '#f0a8a0');
        pen.part(child(f, [0, 1.5, 1.4], nose, 0, 0), 'box', [0, -0.15, 1.15], [0.8, 0.6, 0.2], '#e08880');
        for (var s = -1; s <= 1; s += 2) {
          pen.part(child(f, [s * 0.5, 2.2, 1.6], 0, 0, s * 0.5), 'box', [0, 0.2, 0], [0.4, 0.5, 0.1], '#e08880');
          for (var z = -1; z <= 1; z += 2) pen.part(f, 'box', [s * 0.6, 0.3, z * 0.9], [0.4, 0.6, 0.4], '#d88880');
        }
        pen.part(f, 'box', [0, 1.7, -1.6], [0.12, 0.12, 0.4], '#e08880', { rx: Math.sin(t * 8) });
        if (cyc > 14 && cyc < 19) {
          var up = Math.min(1, (cyc - 14) * 2);
          pen.part(Rigs.frame(point(f, [0, 0.2 + up * 0.6, 3.0]), 0, 1), 'sph', [0, 0, 0], [0.8, 0.7, 0.8], '#2a1a14');
        }
      };
      return me;
    });

    // ------------------------- sunflowers that watch the flag (egg)
    Rigs.register('lavande_sunflowers', function (spec, ctx) {
      var n = spec.n || 3;
      var me = { radius: 90, at: spec.p, kind: 'lavande_sunflowers', yaw: [], pitch: [] };
      for (var i = 0; i < n; i++) { me.yaw.push(Math.PI); me.pitch.push(0.2); }
      me.update = function (dt, t) {
        var target = carrier(ctx, spec.p, 140);
        for (var i = 0; i < n; i++) {
          var base = [spec.p[0] + (i - 1) * 4.2, spec.p[1] + 11 + i, spec.p[2] - i * 1.5];
          var want = target ? Math.atan2(target[0] - base[0], target[2] - base[2]) : -2.4 + Math.sin(t * 0.05) * 0.2;
          var wp = target ? Math.atan2(base[1] - target[1], Math.hypot(target[0] - base[0], target[2] - base[2])) * 0.6 : 0.25;
          me.yaw[i] = Rigs.approachAngle(me.yaw[i], want, target ? 1.6 : 0.3, dt);
          me.pitch[i] = approach(me.pitch[i], wp, 0.8, dt);
        }
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var hgt = 11 + i;
          var base = [spec.p[0] + (i - 1) * 4.2, spec.p[1], spec.p[2] - i * 1.5];
          var f = Rigs.frame(base, 0, 1);
          pen.part(f, 'cyl', [0, hgt / 2, 0], [0.7, hgt, 0.7], '#4a7a2a');
          pen.part(child(f, [0, hgt * 0.45, 0], 0, 0.6 * i, 0.8), 'leaf', [0, 0, 0.9], [1.4, 0.1, 2.2], '#5a8a3a');
          var hf = child(Rigs.frame([base[0], base[1] + hgt, base[2]], me.yaw[i], 1), [0, 0, 0], me.pitch[i] + Math.sin(t * 0.8 + i) * 0.04, 0, 0);
          pen.part(hf, 'cyl', [0, 0, 0.4], [4.4, 0.5, 4.4], '#f2c21e', { rx: Math.PI / 2 });
          pen.part(hf, 'cyl', [0, 0, 0.7], [2.4, 0.3, 2.4], '#5a3a1a', { rx: Math.PI / 2 });
          for (var k = 0; k < 12; k++) {
            var a = k * TAU / 12;
            pen.part(child(hf, [Math.cos(a) * 2.4, Math.sin(a) * 2.4, 0.4], 0, 0, a), 'box', [0, 0, 0], [1.4, 0.7, 0.12], '#ffd84a');
          }
        }
      };
      return me;
    });

    // ---------------------------------------------------- boules
    Rigs.register('lavande_boules', function (spec, ctx) {
      var R = spec.r || 20;
      var me = { radius: R + 40, at: spec.p, kind: 'lavande_boules', clacked: -10 };
      var men = [[-14, 6, '#e8e0d0', '#3a3a4a'], [-18, -4, '#9ac8f0', '#4a4a3a'], [10, 10, '#f2ece0', '#6a5a4a'], [14, -8, '#e8c8a0', '#3a4a5a']];
      var jack = [spec.p[0] + 6, spec.p[1] + 0.4, spec.p[2] - 2];
      me.update = function (dt, t) {
        var cyc = t % 9;
        if (cyc > 3.0 && cyc < 3.1 && t - me.clacked > 4 && near(ctx, spec.p, 60)) { me.clacked = t; if (ctx.sound) ctx.sound('br_lavande_clack', jack, 1.0); }
      };
      /* The old men in their berets round the jack: the one whose turn it
         is steps up, swings the boule back and lobs it underarm; the rest
         stand watching it fly, and look at each other as it lands. */
      me.draw = function (pen, t) {
        var cyc = t % 9, thrower = Math.floor(t / 9) % 4;
        var F = folk(), M = global.Mannequin;
        for (var i = 0; i < men.length; i++) {
          var m = men[i];
          var at = [spec.p[0] + m[0], spec.p[1], spec.p[2] + m[1]];
          var face = Math.atan2(jack[0] - at[0], jack[2] - at[2]);
          var throwing = i === thrower && cyc < 2.2;
          if (!F) continue;
          var o = M.merge(M.idle(t, i * 2 + 1), { hat: 'beret', hatColour: ['#1a1a2a', '#2a2a3a', '#3a2a2a', '#1a2a2a'][i], t: t });
          if (throwing) {
            // the swing: back to 0.9, then through and up to -1.4 at the
            // release, a step and a lean into it
            var u = cyc / 1.0;
            var arm = u < 0.55 ? 0.9 * smooth(u / 0.55) : 0.9 - 2.3 * smooth((u - 0.55) / 0.45);
            o.ra = Math.max(-1.4, arm); o.rx = 0.08;
            o.rl = -0.35 * smooth(u); o.ll = 0.15 * smooth(u); o.lean = 0.22 * smooth(u); o.nod = -0.15;
            if (cyc < 1.0) o.hold = F.PROPS.boule;
          } else {
            // watching the boule in the air, or the man throwing
            var watch = cyc > 1.0 && cyc < 3.2 ? 0.5 : 0;
            o.turn = (o.turn || 0) * 0.3 + Math.sin(t * 0.3 + i * 2.1) * 0.25;
            o.nod = 0.12 - watch * 0.4;
            o.la = 0.1; o.ra = 0.1;
          }
          var fr = person(pen, Rigs.frame(at, face, 1), o);
          // the boule leaves from where his hand let go of it
          if (i === thrower && fr && cyc < 1.0) { me.from = point(fr.hand.r, [0, 0.05, 0.25]); me.fromBy = Math.floor(t / 9); }
        }
        // the jack and the boules round it; one in flight
        pen.part(Rigs.frame(jack, 0, 1), 'sph', [0, 0, 0], [0.5, 0.5, 0.5], '#e8c050');
        for (var b = 0; b < 5; b++) {
          var bp = [jack[0] + Math.cos(b * 1.9) * (1.2 + b * 0.5), spec.p[1] + 0.45, jack[2] + Math.sin(b * 1.9) * (1.2 + b * 0.5)];
          pen.part(Rigs.frame(bp, 0, 1), 'sph', [0, 0, 0], [0.9, 0.9, 0.9], '#9aa0a8', { m: 'metal' });
        }
        if (cyc > 1.0 && cyc < 3.0) {
          var m2 = men[thrower];
          var k = (cyc - 1.0) / 2.0;
          var from = (me.fromBy === Math.floor(t / 9) && me.from) || [spec.p[0] + m2[0], spec.p[1] + 1.4, spec.p[2] + m2[1]];
          var land = [jack[0] + Math.cos(thrower * 2.3) * 1.6, spec.p[1] + 0.45, jack[2] + Math.sin(thrower * 2.3) * 1.6];
          var p = [from[0] + (land[0] - from[0]) * k, from[1] + (land[1] - from[1]) * k + Math.sin(k * Math.PI) * 6,
                   from[2] + (land[2] - from[2]) * k];
          pen.part(Rigs.frame(p, t * 6, 1), 'sph', [0, 0, 0], [0.9, 0.9, 0.9], '#9aa0a8', { m: 'metal' });
        }
      };
      return me;
    });

    // ------------------------------------------- washing, monks, cat
    Rigs.register('lavande_laundry', function (spec) {
      var a = spec.p, b = spec.q || [spec.p[0], spec.p[1], spec.p[2] + 10];
      var me = { radius: dist(a, b) / 2 + 20, at: a, kind: 'lavande_laundry' };
      var cols = ['#f4f0e8', '#8ab8e8', '#e8a0a0', '#f2d36a', '#f4f0e8', '#a88ae8'];
      me.draw = function (pen, t) {
        var n = 6, prev = a;
        for (var i = 1; i <= n; i++) {
          var u = i / n;
          var p = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - Math.sin(u * Math.PI) * 0.8, a[2] + (b[2] - a[2]) * u];
          pen.rod(prev, p, 0.06, '#e8e0d0');
          prev = p;
          if (i < n) {
            var f = child(Rigs.frame(p, Math.atan2(b[0] - a[0], b[2] - a[2]) + Math.PI / 2, 1), [0, 0, 0], Math.sin(t * 2.6 + i * (spec.seed || 1)) * 0.3, 0, 0);
            pen.part(f, 'box', [0, -1.1, 0], [1.4, 2.2, 0.06], cols[i % cols.length]);
          }
        }
      };
      return me;
    });

    Rigs.register('lavande_monks', function (spec, ctx) {
      var A = spec.area;
      var me = { radius: 60, at: spec.p, kind: 'lavande_monks' };
      var w = Math.abs(A[1] - A[0]), d = Math.abs(A[3] - A[2]), L = 2 * (w + d);
      var xa = Math.min(A[0], A[1]), za = Math.min(A[2], A[3]);
      function at(s) {
        s = ((s % L) + L) % L;
        if (s < w) return [xa + s, za, Math.PI / 2];
        s -= w;
        if (s < d) return [xa + w, za + s, 0];
        s -= d;
        if (s < w) return [xa + w - s, za + d, -Math.PI / 2];
        s -= w;
        return [xa, za + d - s, Math.PI];
      }
      /* Three brothers in their cowls, a cord at the waist, hands folded
         (the last with his book open), heads bowed, pacing the loop at a
         slow shuffle one behind the other, rounding the corners. */
      var STEP = 3.8 * 0.35 / 0.5;
      me.draw = function (pen, t) {
        var F = folk(), M = global.Mannequin;
        if (!F) return;
        for (var i = 0; i < 3; i++) {
          var s = t * 2.2 - i * 9;
          var p = at(s), a = at(s - 1.2), b = at(s + 1.2);
          var yaw = Math.atan2(b[0] - a[0], b[1] - a[1]);
          var o = M.merge(M.walk(s / STEP * TAU, 0.35), { hat: F.HATS.hood, hatColour: '#5a3a20', nod: 0.28,
                                                          turn: Math.sin(t * 0.2 + i * 2) * 0.15, t: t });
          if (i === 2) {
            o.holdL = F.PROPS.book; o.aimL = [0.3, 1.25, 1.1]; o.aimR = [-0.35, 1.2, 1.1];
          } else {
            o.aimL = [0.28, 1.05, 0.95]; o.aimR = [-0.28, 1.05, 0.95];
          }
          var fr = person(pen, Rigs.frame([p[0], spec.p[1], p[1]], yaw, 1), o);
          F.wear(pen, fr, 'cord', '#d8c8a0');
        }
      };
      return me;
    });

    Rigs.register('lavande_cat', function (spec, ctx) {
      var me = { radius: 50, at: spec.p, kind: 'lavande_cat', woke: -100 };
      me.event = function (kind, msg) {
        if (kind === 'shot' && msg && msg.from && dist(msg.from, spec.p) < 45) {
          if (Rigs.clock() - me.woke > 6 && ctx.sound) ctx.sound('br_lavande_meow', spec.p, 1.0);
          me.woke = Rigs.clock();
        }
      };
      me.draw = function (pen, t) {
        var up = t - me.woke < 5;
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        var c = '#e8a050';
        if (up) {
          pen.part(f, 'rbox', [0, 0.9, 0], [0.9, 1.6, 1.0], c);
          pen.part(f, 'rhead', [0, 2.0, 0.3], [0.9, 0.8, 0.8], c);
        } else {
          pen.part(f, 'rbox', [0, 0.4, 0], [1.3, 0.8, 1.0], c);
          pen.part(f, 'rhead', [0.7, 0.5, 0.1], [0.8, 0.7, 0.7], c);
        }
        var head = up ? [0, 2.4, 0.3] : [0.7, 0.85, 0.1];
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'cone', [head[0] + s * 0.25, head[1], head[2]], [0.3, 0.4, 0.2], c);
        pen.part(child(f, [-0.6, 0.4, 0], 0, Math.sin(t * 1.4) * 0.6, 0), 'box', [-0.6, 0, 0], [1.2, 0.2, 0.2], '#d88a40');
      };
      return me;
    });

    Rigs.register('lavande_candles', function (spec) {
      var n = spec.n || 5;
      var me = { radius: 40, at: spec.p, kind: 'lavande_candles' };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var f = Rigs.frame([spec.p[0], spec.p[1], spec.p[2] + (i - (n - 1) / 2) * 1.2], 0, 1);
          var hgt = 1.0 + (i % 3) * 0.4;
          pen.part(f, 'cyl', [0, hgt / 2, 0], [0.3, hgt, 0.3], '#f4f0e0');
          var fl = 0.8 + Math.sin(t * 13 + i * 2.3) * 0.2;
          pen.part(f, 'flame', [0, hgt + 0.25, 0], [0.25, 0.5 * fl, 0.25], '#ffb040', { m: 'neon' });
        }
      };
      return me;
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH;
    var seg = K.seg, lerp = K.lerp, outCubic = K.outCubic, outBack = K.outBack;
    var dot = K.dot, additive = K.additive, fitSize = K.fitSize, between = K.between;
    var HOR = 470, VX = 800;

    Intro.register('br_lavande', {
      tagline: 'Pretty fields. Ugly fights.',
      accent: '#a88ae8',
      cues: [[0.2, 'br_lavande_cicada', 0.6], [1.6, 'br_lavande_buzz', 0.7], [2.4, 'br_lavande_bikebell', 0.8],
             [3.7, 'br_lavande_bell', 0.8], [4.0, 'br_lavande_chime', 0.6]],
      tagY: 846, tagAt: 4.4,
      setup: function (r) {
        var d = { bees: [], hills: [], cyp: [], specks: [] };
        for (var i = 0; i < 9; i++) d.bees.push({ y: between(r, 300, 700), s: between(r, 0.7, 1.3), ph: r() * 6, dir: r() < 0.5 ? -1 : 1, at: between(r, 1.2, 3.0) });
        for (i = 0; i < 3; i++) {
          var pts = [];
          for (var x = -40; x <= VW + 40; x += 40) pts.push([x, HOR - 30 - i * 26 - Math.sin(x * 0.004 + i * 2 + r() * 0.4) * (30 + i * 12)]);
          d.hills.push(pts);
        }
        for (i = 0; i < 8; i++) d.cyp.push({ x: between(r, 60, VW - 60), h: between(r, 50, 90) });
        for (i = 0; i < 60; i++) d.specks.push({ x: r() * VW, y: between(r, 100, 800), ph: r() * 6, s: between(r, 2, 5) });
        return d;
      },
      draw: function (ctx, t, d) {
        // the evening sky: violet to peach, the sun low
        var sky = ctx.createLinearGradient(0, 0, 0, HOR);
        sky.addColorStop(0, '#4a3a9a'); sky.addColorStop(0.55, '#b07ab8'); sky.addColorStop(1, '#ffc496');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, HOR + 2);
        additive(ctx, function () { dot(ctx, '#ffd890', 1180, HOR - 70, 260, 0.55); dot(ctx, '#fff0c8', 1180, HOR - 70, 70, 0.9); });
        // the hills, the abbey on the last ridge, cypresses
        var hcol = ['#8a6aa8', '#7a5a98', '#6a4a88'];
        d.hills.forEach(function (pts, i) {
          ctx.fillStyle = hcol[i];
          ctx.beginPath(); ctx.moveTo(0, HOR + 2);
          pts.forEach(function (p) { ctx.lineTo(p[0], p[1] + i * 18); });
          ctx.lineTo(VW, HOR + 2); ctx.fill();
        });
        var ax = 800 + Math.sin(t * 0.2) * 6, ay = HOR - 8;
        ctx.fillStyle = '#5a3a78';
        ctx.fillRect(ax - 150, ay - 60, 300, 60);
        ctx.beginPath(); ctx.moveTo(ax - 160, ay - 60); ctx.lineTo(ax, ay - 110); ctx.lineTo(ax + 160, ay - 60); ctx.fill();
        ctx.fillRect(ax + 40, ay - 150, 46, 100);
        ctx.beginPath(); ctx.moveTo(ax + 34, ay - 150); ctx.lineTo(ax + 63, ay - 185); ctx.lineTo(ax + 92, ay - 150); ctx.fill();
        ctx.fillRect(ax - 210, ay - 40, 60, 40);
        d.cyp.forEach(function (c) {
          ctx.fillStyle = '#3a2a5a';
          ctx.beginPath(); ctx.ellipse(c.x, HOR - c.h / 2, 9, c.h / 2, 0, 0, Math.PI * 2); ctx.fill();
        });
        // the lavender rows rushing at you: stripes converging on the abbey
        var ground = ctx.createLinearGradient(0, HOR, 0, VH);
        ground.addColorStop(0, '#6a5a98'); ground.addColorStop(1, '#4a3a78');
        ctx.fillStyle = ground; ctx.fillRect(0, HOR, VW, VH - HOR);
        var speed = 0.6 + seg(t, 0, 3.4) * 1.2;
        var travel = t * speed;
        for (var row = -40; row <= 40; row++) {
          var xb0 = VX + (row - 0.36) * 150, xb1 = VX + (row + 0.36) * 150;
          ctx.fillStyle = row % 2 ? '#8a6ad8' : '#9a7ae0';
          ctx.beginPath(); ctx.moveTo(VX + (row - 0.36) * 6, HOR); ctx.lineTo(VX + (row + 0.36) * 6, HOR);
          ctx.lineTo(xb1, VH); ctx.lineTo(xb0, VH); ctx.fill();
          ctx.fillStyle = '#7a9a5a';
          ctx.beginPath(); ctx.moveTo(VX + (row + 0.36) * 6, HOR); ctx.lineTo(VX + (row + 0.64) * 6, HOR);
          ctx.lineTo(VX + (row + 0.64) * 150, VH); ctx.lineTo(xb1, VH); ctx.fill();
          if (Math.abs(row) > 16) continue;
          // bushes along the row, coming at you
          for (var k = 0; k < 9; k++) {
            var u = ((k / 9 + travel) % 1);
            var depth = u * u;
            var y = HOR + (VH - HOR) * depth;
            var x = VX + row * (6 + 144 * depth);
            ctx.fillStyle = (k + row) % 2 ? '#a88ae8' : '#6a4ab8';
            ctx.beginPath(); ctx.ellipse(x, y - 4 * depth * 10, 4 + 60 * depth, 2 + 18 * depth, 0, 0, Math.PI * 2); ctx.fill();
          }
        }
        // the evening's motes
        additive(ctx, function () {
          d.specks.forEach(function (s) { dot(ctx, '#ffe6b0', s.x + Math.sin(t + s.ph) * 20, s.y + Math.cos(t * 0.7 + s.ph) * 10, s.s * 3, 0.35); });
        });
        // bees crossing in front of you
        d.bees.forEach(function (b) {
          if (t < b.at) return;
          var k = (t - b.at) * 380 * b.s;
          var x = b.dir > 0 ? -60 + k : VW + 60 - k;
          var y = b.y + Math.sin(t * 7 + b.ph) * 14;
          if (x < -80 || x > VW + 80) return;
          ctx.save(); ctx.translate(x, y); ctx.scale(b.s, b.s);
          ctx.fillStyle = '#f2c21e'; ctx.beginPath(); ctx.ellipse(0, 0, 16, 11, 0, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = '#1a1a1a'; ctx.fillRect(-6, -11, 5, 22); ctx.fillRect(4, -11, 5, 22);
          ctx.fillStyle = 'rgba(255,255,255,0.7)';
          var fl = Math.sin(t * 60 + b.ph) * 6;
          ctx.beginPath(); ctx.ellipse(-2, -14 - fl, 9, 12, -0.4, 0, Math.PI * 2); ctx.fill();
          ctx.beginPath(); ctx.ellipse(6, -14 + fl, 8, 11, 0.4, 0, Math.PI * 2); ctx.fill();
          ctx.restore();
        });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'Sainte-Lavande').toUpperCase();
        var s0 = seg(t, 3.6, 4.2);
        if (s0 <= 0) return;
        var k = outBack(s0);
        var W = 980, H = 190, cx = 800, cy = 330;
        ctx.save();
        ctx.translate(cx, cy + (1 - k) * -220);
        ctx.rotate((1 - Math.min(1, k)) * -0.08);
        // the stone plaque, its chiselled bevel
        ctx.fillStyle = 'rgba(0,0,0,0.3)'; K.roundRect(ctx, -W / 2 + 10, -H / 2 + 14, W, H, 22); ctx.fill();
        var g = ctx.createLinearGradient(0, -H / 2, 0, H / 2);
        g.addColorStop(0, '#ecd8a8'); g.addColorStop(1, '#c8b078');
        ctx.fillStyle = g; K.roundRect(ctx, -W / 2, -H / 2, W, H, 22); ctx.fill();
        ctx.strokeStyle = '#a8905a'; ctx.lineWidth = 6; K.roundRect(ctx, -W / 2 + 14, -H / 2 + 14, W - 28, H - 28, 14); ctx.stroke();
        var size = fitSize(ctx, name, 'bold #px ' + K.HEAVY, 90, W - 140, 0.08);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = 'rgba(255,248,230,0.8)'; K.spaced(ctx, name, 2, 4, size * 0.08);
        ctx.fillStyle = '#6a5030'; K.spaced(ctx, name, 0, 0, size * 0.08);
        // a sprig of lavender laid across its corner
        ctx.strokeStyle = '#5a7a3a'; ctx.lineWidth = 5;
        ctx.beginPath(); ctx.moveTo(W / 2 - 250, H / 2 + 20); ctx.quadraticCurveTo(W / 2 - 120, H / 2 - 40, W / 2 + 10, -H / 2 + 6); ctx.stroke();
        for (var i = 0; i < 14; i++) {
          var u = 0.45 + i * 0.04;
          var px = lerp(W / 2 - 250, W / 2 + 10, u), py = lerp(H / 2 + 20, -H / 2 + 6, u) - Math.sin(u * Math.PI) * 30;
          ctx.fillStyle = i % 2 ? '#8a6ad8' : '#a88ae8';
          ctx.beginPath(); ctx.ellipse(px + 7, py, 8, 6, -0.6, 0, Math.PI * 2); ctx.fill();
          ctx.beginPath(); ctx.ellipse(px - 7, py + 2, 8, 6, 0.6, 0, Math.PI * 2); ctx.fill();
        }
        ctx.restore();
      }
    });
  }

  // ===================================================== world-page picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var flagItem = function (colour) {
      return { parts: [
        { t: 'cyl', p: [0, 2.4, 0], s: [0.25, 5.4, 0.25], c: '#d8dce0', m: 'metal' },
        { t: 'box', p: [0, 4.3, 1.3], s: [0.12, 1.6, 2.6], c: colour }
      ] };
    };
    var cap = function (colour) { return [{ t: 'box', p: [0, 6.0, 0], s: [2.2, 0.5, 2.2], c: colour }]; };
    Thumbs.registerWorld('br_lavande', {
      camera: [[-30, 18, 44], [24, 10, -16], 52],
      sky: { top: '#5c58b4', horizon: '#ffc496', sun: [-0.5, 0.6, 0.45], clouds: 0.3, tint: '#fff0e4' },
      build: function (parts, k) {
        k.box([0, -0.5, 0], [200, 1, 160], '#9aa86a', { st: 1 });
        // the lavender rows running at the abbey
        for (var i = 0; i < 14; i++) {
          var z = -26 + i * 5;
          k.box([-6, 0.8, z], [96, 1.6, 2.4], ['#8a6ad8', '#a88ae8', '#7a5ac8', '#9a7ae0'][i % 4], { st: 1 });
        }
        // the abbey: church, tower, the cloister's range, its stone roofs
        k.box([58, 2, -10], [40, 4, 56], '#d8c8a8', { st: 1 });
        k.box([56, 13, -26], [36, 22, 16], '#e0c890');
        k.box([56, 25, -26], [37, 2, 17], '#a49a88', { st: 1 });
        k.box([56, 27, -26], [37, 2, 11], '#bdb2a0', { st: 1 });
        k.box([62, 31, -26], [9, 10, 9], '#e0c890');
        k.box([62, 37, -26], [10, 1.6, 10], '#bdb2a0');
        k.box([62, 38.6, -26], [7, 1.6, 7], '#a49a88');
        k.box([62, 40.2, -26], [4, 1.6, 4], '#bdb2a0');
        k.box([42, 10, 2], [8, 16, 28], '#e0c890');
        k.box([42, 18.6, 2], [9, 1.2, 29], '#a49a88', { st: 1 });
        k.box([37.9, 8, 2], [0.2, 7, 6], '#3a3028');
        // cypresses and a sunflower patch
        [[34, -12], [34, 16], [26, -6], [26, 10]].forEach(function (p) {
          k.shape('cyl', [p[0], 1, p[1]], [0.9, 2, 0.9], '#6a5a48');
          k.shape('cone', [p[0], 8, p[1]], [3.2, 12, 3.2], '#2a4a2a');
        });
        for (var s = 0; s < 5; s++) {
          k.box([-40 + s * 3.2, 3, 26], [1.2, 6, 1.2], '#5a8a3a');
          k.shape('cyl', [-40 + s * 3.2, 6.6, 25.2], [2.8, 0.4, 2.8], '#f2c21e', { r: [Math.PI / 2, 0, 0] });
        }
        // the hills beyond, striped with more lavender
        k.shape('sph', [-60, -14, -190], [300, 70, 110], '#9a8ac8');
        k.shape('sph', [90, -14, -200], [260, 60, 110], '#8aa070');
        k.shape('sph', [10, -14, -240], [260, 96, 100], '#a89ad0');
        // the distillery's roofs and chimney off to the left
        k.box([-64, 6, -34], [30, 12, 20], '#e0c890');
        k.box([-64, 12.6, -34], [32, 1.2, 22], '#c4603a', { st: 1 });
        k.shape('cyl', [-64, 18, -30], [3, 12, 3], '#a85a3a');
        // a red runner through the rows with blue's flag, blue behind
        k.player(-4, 6, 1.5, { anim: 'run', time: 0.3, holding: flagItem('#0d69ac'), wear: cap('#c4281c') });
        k.player(18, 2, 1.7, { anim: 'run', time: 0.8, wear: cap('#0d69ac') });
        k.tracer([17.4, 4.6, 1.6], [-3.4, 3.6, 5.6]);
      }
    });
  }
})(window);
