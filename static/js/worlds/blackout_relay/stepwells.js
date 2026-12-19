/* Patang Stepwells -- kite day over the blue town: its moving scenery, its
   painted stonework, its arrival scene and its world-page picture.

   Rigs (app/game/maps/relay/stepwells.py places them)
     stepwells_sky        the sky full of kites, high over the town
     stepwells_kites      somebody on a roof or the kite ground flying one
     stepwells_duel       the red kite and the blue kite fighting over the
                          palace; a capture cuts the loser's string and it
                          tumbles away down the wind ("kai po che!")
     stepwells_rahat      the Persian wheel at the back of each well, its
                          ox plodding round and the pots coming up full
     stepwells_peacock    a peacock on the cenotaphs: struts, pecks, and
                          fans its tail at a capture
     stepwells_camel      camels chewing, nodding, kneeling, getting up
     stepwells_caravan    a caravan crossing the dunes outside the wall
     stepwells_cobra      the snake charmer on the kite ground; his cobra
                          sways to the pungi -- and turns to watch whoever
                          is carrying a flag, hood spread
     stepwells_laundry    saris and washing flapping on a line
     stepwells_sparkle    the sun glinting on the well's green pool
     stepwells_lanterns   sky lanterns going up in overtime and sudden death
     stepwells_sleeper    an old man asleep on his charpai who sits bolt
                          upright at gunfire, grumbles and lies back down
     stepwells_golden_kite  the lucky golden kite on the hidden roof shrine
     stepwells_bell       the hill temple's bell, rung for a capture
     stepwells_pigeons    the pigeons round the kabutar khana
     stepwells_chai       the chaiwala pouring tea from arm's length
     stepwells_monkeys    langurs running the parapets
     stepwells_bunting    marigold garlands and pennants over the street */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var RED = '#c4281c', BLUE = '#0d69ac', RED_NEON = '#ff6a54', BLUE_NEON = '#63c0ff';
  var KITE_COLOURS = ['#ff2a7a', '#ffd21a', '#2ad46a', '#ff7a1a', '#8a3aff', '#1ab8ff', '#ff3a3a',
                      '#ffffff', '#3a3aff', '#ff9ad8'];

  // ================================================================ decals
  var T = global.Textures;
  if (T && T.registerPainter) {
    // a stone lattice screen: rows of eight-pointed stars cut through
    T.registerPainter('stepwells_jali', function (ctx) {
      ctx.fillStyle = 'rgba(70,40,30,0.0)'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = 'rgba(60,30,20,0.55)';
      for (var y = 0; y < 4; y++) {
        for (var x = 0; x < 4; x++) {
          var cx = 16 + x * 32, cy = 16 + y * 32;
          ctx.beginPath();
          for (var k = 0; k < 16; k++) {
            var a = k * Math.PI / 8, r = k % 2 ? 6 : 12;
            ctx.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r);
          }
          ctx.closePath(); ctx.fill();
        }
      }
      ctx.strokeStyle = 'rgba(255,240,220,0.5)'; ctx.lineWidth = 3;
      ctx.strokeRect(2, 2, 124, 124);
    });
    // an arched niche in white, the palace's arcade
    T.registerPainter('stepwells_arch', function (ctx) {
      ctx.fillStyle = 'rgba(255,255,255,0.0)'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = 'rgba(120,50,50,0.42)';
      ctx.beginPath(); ctx.moveTo(24, 124); ctx.lineTo(24, 56);
      ctx.quadraticCurveTo(24, 22, 64, 8); ctx.quadraticCurveTo(104, 22, 104, 56);
      ctx.lineTo(104, 124); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = 'rgba(255,250,240,0.95)'; ctx.lineWidth = 6; ctx.stroke();
      ctx.fillStyle = 'rgba(255,214,120,0.85)';
      ctx.beginPath(); ctx.arc(64, 70, 7, 0, TAU); ctx.fill();
    });
    // the stepwell's criss-cross: little flights of steps in a zig-zag,
    // drawn for a face twice as wide as it is high
    T.registerPainter('stepwells_zigzag', function (ctx) {
      ctx.fillStyle = 'rgba(0,0,0,0)'; ctx.fillRect(0, 0, 128, 128);
      for (var v = 0; v < 2; v++) {
        var x0 = v * 64;
        for (var s = 0; s < 5; s++) {
          var w = 6, h = 22;
          // left flight going up to the middle, right flight coming down
          var lx = x0 + 4 + s * w, ly = 116 - s * h;
          ctx.fillStyle = 'rgba(90,50,20,0.38)'; ctx.fillRect(lx, ly - h, w, h);
          ctx.fillStyle = 'rgba(255,236,200,0.55)'; ctx.fillRect(lx, ly - h, w, 4);
          var rx = x0 + 58 - (s + 1) * w;
          ctx.fillStyle = 'rgba(90,50,20,0.30)'; ctx.fillRect(rx, ly - h, w, h);
          ctx.fillStyle = 'rgba(255,236,200,0.5)'; ctx.fillRect(rx, ly - h, w, 4);
        }
      }
      ctx.fillStyle = 'rgba(80,40,10,0.35)'; ctx.fillRect(0, 124, 128, 4);
    });
    // a lamp niche with a little idol in it
    T.registerPainter('stepwells_niche', function (ctx) {
      ctx.fillStyle = '#f8e0c0'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#7a3a2a';
      ctx.beginPath(); ctx.moveTo(28, 124); ctx.lineTo(28, 50); ctx.quadraticCurveTo(64, 0, 100, 50);
      ctx.lineTo(100, 124); ctx.fill();
      ctx.fillStyle = '#ff8a2a';
      ctx.beginPath(); ctx.ellipse(64, 84, 16, 22, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#ffd24a'; ctx.beginPath(); ctx.arc(64, 64, 10, 0, TAU); ctx.fill();
      ctx.fillStyle = '#ffe890'; ctx.beginPath(); ctx.ellipse(64, 114, 7, 9, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#c83a1a'; ctx.fillRect(40, 118, 48, 8);
    });
    // the cusped head of an arch
    T.registerPainter('stepwells_cusp', function (ctx) {
      ctx.fillStyle = 'rgba(0,0,0,0)'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = 'rgba(110,60,30,0.45)';
      for (var i = 0; i < 5; i++) {
        ctx.beginPath(); ctx.arc(16 + i * 24, 128, 14, Math.PI, 0); ctx.fill();
      }
      ctx.strokeStyle = 'rgba(255,240,210,0.85)'; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.moveTo(0, 100); ctx.quadraticCurveTo(64, -10, 128, 100); ctx.stroke();
    });
    // a painted door: two leaves, studs, a pointed head
    T.registerPainter('stepwells_door', function (ctx) {
      ctx.fillStyle = 'rgba(0,0,0,0)'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = 'rgba(40,20,10,0.35)'; ctx.fillRect(62, 20, 4, 108);
      ctx.strokeStyle = 'rgba(255,250,235,0.9)'; ctx.lineWidth = 8;
      ctx.beginPath(); ctx.moveTo(6, 128); ctx.lineTo(6, 30); ctx.quadraticCurveTo(64, -12, 122, 30);
      ctx.lineTo(122, 128); ctx.stroke();
      ctx.fillStyle = 'rgba(255,214,90,0.95)';
      for (var y = 40; y < 124; y += 16) {
        for (var x = 22; x < 120; x += 24) { ctx.beginPath(); ctx.arc(x, y, 3.2, 0, TAU); ctx.fill(); }
      }
      ctx.fillStyle = 'rgba(30,16,8,0.6)'; ctx.fillRect(52, 70, 6, 6); ctx.fillRect(70, 70, 6, 6);
    });
    // a window with its shutters open and a lattice
    T.registerPainter('stepwells_window', function (ctx) {
      ctx.fillStyle = '#f6f1e6'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#1e2a4a'; ctx.fillRect(28, 26, 72, 90);
      ctx.fillStyle = '#2fb5b0'; ctx.fillRect(4, 26, 22, 90); ctx.fillRect(102, 26, 22, 90);
      ctx.strokeStyle = 'rgba(255,255,255,0.7)'; ctx.lineWidth = 3;
      for (var i = 1; i < 4; i++) {
        ctx.beginPath(); ctx.moveTo(28 + i * 18, 26); ctx.lineTo(28 + i * 18, 116); ctx.stroke();
      }
      ctx.beginPath(); ctx.moveTo(28, 70); ctx.lineTo(100, 70); ctx.stroke();
      ctx.fillStyle = '#e8a03a';
      ctx.beginPath(); ctx.moveTo(20, 24); ctx.quadraticCurveTo(64, -4, 108, 24); ctx.fill();
    });
    // a striped awning
    T.registerPainter('stepwells_awning', function (ctx) {
      ctx.fillStyle = 'rgba(0,0,0,0)'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = 'rgba(255,255,255,0.55)';
      for (var i = 0; i < 8; i += 2) ctx.fillRect(i * 16, 0, 16, 128);
      ctx.fillStyle = 'rgba(255,220,90,0.7)';
      for (var k = 0; k < 8; k++) { ctx.beginPath(); ctx.arc(8 + k * 16, 124, 7, Math.PI, 0); ctx.fill(); }
    });
    // elephants in procession, painted over the gate
    function elephant(ctx, x, y, s, col) {
      ctx.fillStyle = col;
      ctx.fillRect(x - 20 * s, y - 14 * s, 40 * s, 22 * s);
      ctx.fillRect(x + 14 * s, y - 20 * s, 14 * s, 16 * s);
      ctx.fillRect(x + 24 * s, y - 8 * s, 5 * s, 20 * s);
      for (var l = 0; l < 4; l++) ctx.fillRect(x - 18 * s + l * 11 * s, y + 6 * s, 6 * s, 10 * s);
      ctx.fillStyle = '#c83a3a'; ctx.fillRect(x - 12 * s, y - 18 * s, 22 * s, 8 * s);
      ctx.fillStyle = '#ffd24a'; ctx.fillRect(x - 12 * s, y - 11 * s, 22 * s, 3 * s);
    }
    T.registerPainter('stepwells_elephants', function (ctx) {
      ctx.fillStyle = '#f2d8b0'; ctx.fillRect(0, 0, 128, 128);
      elephant(ctx, 32, 78, 0.9, '#8a8aa0');
      elephant(ctx, 92, 78, 0.9, '#8a8aa0');
      ctx.fillStyle = '#2a6aa8'; ctx.fillRect(0, 0, 128, 10); ctx.fillRect(0, 118, 128, 10);
    });
    T.registerPainter('stepwells_elephant', function (ctx) {
      ctx.fillStyle = '#f2d8b0'; ctx.fillRect(0, 0, 128, 128);
      elephant(ctx, 58, 80, 1.6, '#7a7a92');
      ctx.strokeStyle = '#c83a3a'; ctx.lineWidth = 6; ctx.strokeRect(4, 4, 120, 120);
    });
    // a marigold garland, swagged
    T.registerPainter('stepwells_garland', function (ctx) {
      ctx.fillStyle = 'rgba(0,0,0,0)'; ctx.fillRect(0, 0, 128, 128);
      for (var sw = 0; sw < 4; sw++) {
        for (var k = 0; k <= 10; k++) {
          var u = k / 10, x = sw * 32 + u * 32, y = 30 + Math.sin(u * Math.PI) * 50;
          ctx.fillStyle = k % 2 ? '#ff9a1a' : '#ffd21a';
          ctx.beginPath(); ctx.arc(x, y, 7, 0, TAU); ctx.fill();
        }
      }
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    GA.register('br_stepwells_kaipoche', function (vol) {
      // the roof-top shout when a string is cut: "kai po che!"
      [[0, 520, 700], [150, 660, 520], [300, 780, 980]].forEach(function (n) {
        this.later(n[0], function () {
          this.tone({ type: 'sawtooth', freq: n[1], freqEnd: n[2], dur: 0.16, gain: 0.05 * vol });
          this.noise({ filter: 'bandpass', freq: 1800, dur: 0.12, gain: 0.03 * vol });
        });
      }, this);
      this.later(520, function () { this.noise({ filter: 'highpass', freq: 2400, freqEnd: 1200, dur: 0.6, gain: 0.04 * vol }); });
    });
    GA.register('br_stepwells_pungi', function (vol) {
      [622, 698, 622, 587, 554, 587].forEach(function (f, i) {
        this.later(i * 210, function () {
          this.tone({ type: 'square', freq: f, freqEnd: f * 1.01, dur: 0.24, gain: 0.018 * vol });
          this.tone({ type: 'sawtooth', freq: 311, dur: 0.24, gain: 0.01 * vol });
        });
      }, this);
    });
    GA.register('br_stepwells_peacock', function (vol) {
      this.tone({ type: 'sawtooth', freq: 820, freqEnd: 1320, dur: 0.22, gain: 0.05 * vol });
      this.later(240, function () { this.tone({ type: 'sawtooth', freq: 1300, freqEnd: 760, dur: 0.34, gain: 0.05 * vol }); });
    });
    GA.register('br_stepwells_ting', function (vol) {
      [1880, 2820, 3760].forEach(function (f, i) {
        this.tone({ type: 'sine', freq: f, dur: 1.4 - i * 0.3, gain: (0.05 - i * 0.012) * vol });
      }, this);
    });
    GA.register('br_stepwells_snort', function (vol) {
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 200, dur: 0.35, gain: 0.08 * vol });
      this.tone({ type: 'sawtooth', freq: 120, freqEnd: 80, dur: 0.3, gain: 0.03 * vol });
    });
    GA.register('br_stepwells_grumble', function (vol) {
      [190, 170, 200, 160].forEach(function (f, i) {
        this.later(i * 120, function () { this.tone({ type: 'triangle', freq: f, freqEnd: f * 0.9, dur: 0.12, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('br_stepwells_creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 90, freqEnd: 130, dur: 0.5, gain: 0.025 * vol });
      this.noise({ filter: 'bandpass', freq: 700, dur: 0.4, gain: 0.02 * vol });
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var child = Rigs.child, point = Rigs.point, clamp = Rigs.clamp, hash = Rigs.hash;
    var wander = Rigs.wander, approach = Rigs.approach;

    var dist = function (a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); };
    var carrierNear = function (ctx, at, range) {
      var best = null, bd = range;
      (ctx.flagSpots ? ctx.flagSpots() : []).forEach(function (f) {
        if (f.state === 'carried' && f.pos) {
          var d = dist(f.pos, at);
          if (d < bd) { bd = d; best = f; }
        }
      });
      return best;
    };

    /* The town's people -- the kite flyers on the roofs and the kite
       ground, the two in the duel, the snake charmer, the old man on his
       charpai, the chaiwala, the caravan's driver -- are the shared
       mannequins (static/js/game/mannequin.js, through RelayFolk in
       blackout_relay_rigs.js), in turbans and caps. */
    var folk = function () { return global.Mannequin && global.RelayFolk ? global.RelayFolk : null; };
    var person = function (pen, f, o, fine) { var F = folk(); return F ? F.person(pen, f, o, fine) : null; };
    var turban = function (o, c) {
      var F = folk();
      o.hat = F ? F.HATS.turban : 'bandana';
      o.hatColour = c;
      return o;
    };
    /* A kite flyer: stood facing their kite, the string up in the right
       hand (a tug now and then), the spool held in the left. */
    var flyer = function (pen, f, kitePos, tug, o) {
      var F = folk(), M = global.Mannequin;
      if (!F) return null;
      var kp = F.inFrame(f, kitePos);
      kp[1] -= tug * 12;
      o.aimR = F.trunk(kp, o);
      o.aimL = [0.35, 0.95 + tug * 0.2, 1.05];
      o.holdL = F.PROPS.spool;
      return person(pen, f, o);
    };

    /* A fighter kite: a diamond on a bowed spine, a little tail flap. */
    var kite = function (pen, at, yaw, tilt, roll, colour, s, trim) {
      var f = child(Rigs.frame(at, yaw, s || 1), [0, 0, 0], tilt, 0, roll);
      pen.part(f, 'box', [0, 0, 0], [3.2, 3.2, 0.12], colour, { rz: Math.PI / 4 });
      if (trim) pen.part(f, 'box', [0, -1.15, 0.03], [2.0, 1.0, 0.1], trim, { rz: Math.PI / 4 });
      if (pen.near) {
        pen.part(f, 'box', [0, 0, 0.1], [0.12, 4.5, 0.08], '#6a4a2a');
        pen.part(f, 'box', [0, 0.55, 0.1], [4.2, 0.1, 0.08], '#6a4a2a', { rz: 0 });
      }
      pen.part(f, 'box', [0, -2.6, 0], [0.9, 0.7, 0.08], trim || '#ffffff', { rz: Math.PI / 4 });
      return f;
    };
    var sagLine = function (pen, a, b, sag, colour, n) {
      n = n || 4;
      var prev = a;
      for (var i = 1; i <= n; i++) {
        var u = i / n;
        var p = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - Math.sin(u * Math.PI) * sag,
                 a[2] + (b[2] - a[2]) * u];
        pen.rod(prev, p, 0.07, colour || '#f4f0e8');
        prev = p;
      }
    };

    // ------------------------------------------------- the sky of kites
    Rigs.register('stepwells_sky', function (spec) {
      var n = spec.n || 36, R = spec.r || 260, seed = spec.seed || 1;
      var list = [];
      for (var i = 0; i < n; i++) {
        list.push({ x: (hash(i * 3.1 + seed) - 0.5) * 2 * R, z: (hash(i * 7.3 + seed) - 0.5) * 2 * R * 0.8,
                    y: 50 + hash(i * 1.9 + seed) * 70, c: KITE_COLOURS[i % KITE_COLOURS.length],
                    t: KITE_COLOURS[(i * 3 + 2) % KITE_COLOURS.length], s: 1.4 + hash(i * 5.5) * 1.6,
                    ph: hash(i * 9.7) * 20 });
      }
      var me = { radius: R + 200, at: spec.p, kind: 'stepwells_sky' };
      me.draw = function (pen, t) {
        for (var i = 0; i < list.length; i++) {
          var k = list[i];
          var dx = wander(t * 0.35 + k.ph, i) * 8, dy = wander(t * 0.5 + k.ph, i + 4) * 5;
          var at = [spec.p[0] + k.x + dx, spec.p[1] + k.y + dy, spec.p[2] + k.z + wander(t * 0.3, i + 9) * 6];
          kite(pen, at, 0.5 + Math.sin(t * 0.2 + i) * 0.4, -0.4 + Math.sin(t * 1.3 + k.ph) * 0.25,
               Math.sin(t * 1.7 + k.ph) * 0.5, k.c, k.s, k.t);
        }
      };
      return me;
    });

    // ------------------------------------------- one kite and its flyer
    Rigs.register('stepwells_kites', function (spec, ctx) {
      var n = spec.n || 1, seed = spec.seed || 0, kid = !!spec.kid;
      // a few kids on the kite ground stand apart in a loose group; a flyer
      // on a roof stands where the map put them
      var SPOTS = [[-3.5, -2.0], [2.6, -2.6], [0.2, 2.6]];
      var flyers = [];
      for (var i = 0; i < n; i++) {
        var sp = n > 1 ? SPOTS[i % SPOTS.length] : [0, 0];
        flyers.push({ dx: sp[0], dz: sp[1],
                      c: KITE_COLOURS[Math.floor(hash(seed * 3 + i) * KITE_COLOURS.length)],
                      t: KITE_COLOURS[Math.floor(hash(seed * 5 + i * 2) * KITE_COLOURS.length)],
                      hat: ['#e83a3a', '#2a8ad8', '#f2c21e', '#2ab84a', '#ff7ab8'][Math.floor(hash(seed + i) * 5)],
                      ph: hash(seed * 1.3 + i) * 30, high: 34 + hash(seed + i * 2.2) * 22 });
      }
      var me = { radius: 90, at: spec.p, kind: 'stepwells_kites' };
      me.draw = function (pen, t) {
        var M = global.Mannequin;
        for (var i = 0; i < flyers.length; i++) {
          var fl = flyers[i];
          var base = [spec.p[0] + fl.dx, spec.p[1], spec.p[2] + fl.dz];
          var tug = Math.sin(t * 3 + fl.ph) > 0.6 ? 1 : 0;
          var kx = base[0] + 22 + wander(t * 0.45 + fl.ph, i) * 12;
          var ky = base[1] + fl.high + wander(t * 0.7 + fl.ph, i + 3) * 7 + tug * 2;
          var kz = base[2] + 18 + wander(t * 0.38 + fl.ph, i + 6) * 12;
          var yaw = Math.atan2(kx - base[0], kz - base[2]) + Math.sin(t * 0.31 + fl.ph) * 0.15;
          var f = Rigs.frame(base, yaw, 1);
          var hand = point(f, [-0.9, 5.6, 1.0]);
          if (M) {
            var o = M.merge(M.idle(t, fl.ph), { t: t, nod: -0.4, lean: -0.04 - tug * 0.06 });
            if (kid) { o.scale = 0.74; o.hat = 'cap'; o.hatColour = fl.hat; o.backwards = i % 2 === 1; }
            else turban(o, fl.hat);
            var fr = flyer(pen, f, [kx, ky, kz], tug, o);
            if (fr) hand = fr.hand.r.p;
          }
          var kf = kite(pen, [kx, ky, kz], 0.9, -0.5 + Math.sin(t * 2.1 + fl.ph) * 0.3,
                        Math.sin(t * 2.7 + fl.ph) * 0.7, fl.c, 1.3, fl.t);
          sagLine(pen, hand, point(kf, [0, -0.4, 0]), 3.5, '#f8f4ec', 5);
        }
      };
      return me;
    });

    // ------------------------------------------------------ the duel
    Rigs.register('stepwells_duel', function (spec, ctx) {
      var me = { radius: 400, at: spec.p, kind: 'stepwells_duel', cut: { red: -100, blue: -100 } };
      var anchors = { red: spec.red_p || [spec.p[0] - 40, spec.p[1], spec.p[2]],
                      blue: spec.blue_p || [spec.p[0] + 40, spec.p[1], spec.p[2]] };
      me.event = function (kind, msg) {
        if (kind !== 'flag_capture' || !msg) return;
        // the capturing team wins the fight: the other kite is cut
        var loser = msg.team === 'red' ? 'blue' : 'red';
        me.cut[loser] = Rigs.clock();
        me.cutAt = Rigs.clock();
        if (ctx.sound) ctx.sound('br_stepwells_kaipoche', spec.p, 2.5);
      };
      function kitePos(team, t) {
        var s = team === 'red' ? -1 : 1;
        var a = t * 0.9 + (team === 'red' ? 0 : Math.PI);
        return [spec.p[0] + s * 6 + Math.cos(a) * 12, spec.p[1] + 58 + Math.sin(a * 1.6) * 7,
                spec.p[2] + Math.sin(a) * 10];
      }
      me.draw = function (pen, t) {
        ['red', 'blue'].forEach(function (team) {
          var col = team === 'red' ? RED : BLUE, neon = team === 'red' ? RED_NEON : BLUE_NEON;
          var age = t - me.cut[team];
          var anchor = anchors[team];
          var fl = Rigs.frame(anchor, team === 'red' ? 1.2 : -1.2, 1);
          // the flyer, in a turban of the team's colour, playing the string
          // toward the fight -- winding in hard once the kite is cut
          var hand = point(fl, [-0.9, 5.6, 1.0]);
          var M = global.Mannequin;
          if (M) {
            var cutNow = age >= 0 && age < 16;
            var aimAt = cutNow ? point(fl, [0, 8 + Math.sin(t * 9) * 1.5, 10]) :
              [spec.p[0], spec.p[1] + 44 + Math.sin(t * 0.9) * 3, spec.p[2] + Math.sin(t * 0.7) * 4];
            var o = turban(M.merge(M.idle(t, team === 'red' ? 2 : 5), { t: t, nod: -0.35 }), neon);
            if (cutNow && age < 12) { o.twist = Math.sin(t * 9) * 0.25; o.lean = -0.1; }
            var fr = flyer(pen, fl, aimAt, 0, o);
            if (fr) hand = fr.hand.r.p;
          }
          if (age >= 0 && age < 16) {
            // cut: the kite tumbles off down the wind, a string trailing;
            // the flyer winds in the slack, then sends up a new one
            var k = age;
            var start = kitePos(team, me.cut[team]);
            var at = [start[0] + k * 9, start[1] - k * 2.2 + Math.sin(k * 2) * 3, start[2] + k * 4];
            if (k < 11) {
              kite(pen, at, k * 2.2, k * 1.7, k * 3.1, col, 1.8, '#ffffff');
              pen.rod(at, [at[0] - 6, at[1] - 10, at[2] - 3], 0.06, '#f8f4ec');
            }
            if (k > 12) {
              var rise = (k - 12) / 4;
              var p = kitePos(team, t);
              var q = [hand[0] + (p[0] - hand[0]) * rise, hand[1] + (p[1] - hand[1]) * rise,
                       hand[2] + (p[2] - hand[2]) * rise];
              kite(pen, q, 0.4, -0.6, Math.sin(t * 3) * 0.5, col, 1.8, '#ffffff');
              sagLine(pen, hand, q, 2, '#f8f4ec', 4);
            }
            return;
          }
          var p2 = kitePos(team, t);
          var kf = kite(pen, p2, team === 'red' ? 0.6 : -0.6, -0.5 + Math.sin(t * 2.4) * 0.2,
                        Math.sin(t * 3.1 + (team === 'red' ? 0 : 2)) * 0.6, col, 1.8, '#ffffff');
          // the strings cross where the fight is
          var mid = [spec.p[0], spec.p[1] + 44 + Math.sin(t * 0.9) * 3, spec.p[2] + Math.sin(t * 0.7) * 4];
          sagLine(pen, hand, mid, 4, '#f8f4ec', 4);
          pen.rod(mid, point(kf, [0, -0.3, 0]), 0.07, '#f8f4ec');
          if (pen.near) pen.part(Rigs.frame(mid, 0, 1), 'sph', [0, 0, 0], [0.6, 0.6, 0.6], '#ffe8a0', { m: 'neon', a: 0.5 + 0.5 * Math.sin(t * 9) });
        });
      };
      return me;
    });

    // ------------------------------------------------ the Persian wheel
    Rigs.register('stepwells_rahat', function (spec, ctx) {
      var R = spec.r || 7, ox = spec.ox_p || [spec.p[0] + 12, 0, spec.p[2]];
      var me = { radius: 40, at: spec.p, kind: 'stepwells_rahat', creak: 0 };
      me.update = function (dt, t) {
        var v = ctx.viewer ? ctx.viewer() : null;
        if (v && dist(v.eye, spec.p) < 50 && t - me.creak > 3.2) {
          me.creak = t;
          if (ctx.sound) ctx.sound('br_stepwells_creak', spec.p, 1.2);
        }
      };
      me.draw = function (pen, t) {
        var turn = t * 0.5;
        // the ox, plodding round the capstan
        var oa = turn;
        var opos = [ox[0] + Math.cos(oa) * 6, ox[1], ox[2] + Math.sin(oa) * 6];
        var heading = Math.atan2(-Math.sin(oa), Math.cos(oa));
        var of = Rigs.frame(opos, heading + Math.PI, 1);
        var step = Math.sin(t * 3.2);
        pen.part(of, 'rbox', [0, 3.0, 0], [2.6, 2.4, 5.2], '#f2ece0');
        pen.part(of, 'rbox', [0, 4.2, 1.2], [1.8, 1.0, 1.8], '#ece4d4');
        pen.part(of, 'rbox', [0, 3.2, 3.2], [1.3, 1.4, 1.8], '#f2ece0');
        pen.part(of, 'cone', [0.6, 4.4, 3.0], [0.35, 1.2, 0.35], '#3a3a3a', { rz: -0.4 });
        pen.part(of, 'cone', [-0.6, 4.4, 3.0], [0.35, 1.2, 0.35], '#3a3a3a', { rz: 0.4 });
        for (var l = 0; l < 4; l++) {
          var lx = l % 2 ? 0.8 : -0.8, lz = l < 2 ? 1.8 : -1.8;
          var sw = (l === 0 || l === 3 ? step : -step) * 0.35;
          var leg = child(of, [lx, 2.0, lz], sw, 0, 0);
          pen.part(leg, 'box', [0, -1.0, 0], [0.5, 2.0, 0.5], '#e8e0d0');
        }
        if (pen.near) {
          pen.part(of, 'box', [0, 3.0, 2.0], [2.8, 0.4, 0.4], '#c83a3a');
          pen.part(of, 'box', [0, 4.25, 0], [2.7, 0.2, 2.0], '#c83a3a');
        }
        // the sweep from the ox to the capstan, the capstan's gear
        pen.rod([opos[0], 4, opos[2]], [ox[0], 4, ox[2]], 0.4, '#6a4a2a', null, 'box');
        var cap = child(Rigs.frame([ox[0], ox[1], ox[2]], -turn, 1), [0, 0, 0], 0, 0, 0);
        pen.part(cap, 'cyl', [0, 4.6, 0], [4.4, 0.6, 4.4], '#7a5a3a');
        for (var c = 0; c < 8; c++) pen.part(child(cap, [0, 4.6, 0], 0, c * TAU / 8, 0), 'box', [0, 0.5, 2.0], [0.4, 0.6, 0.6], '#5a3a22');
        // the drive shaft to the wheel
        pen.rod([ox[0], 4.6, ox[2]], [spec.p[0], spec.p[1] + R * 0.5, spec.p[2]], 0.5, '#6a4a2a', null, 'box');
        // the wheel, upright, turning over the well, its pots
        var wf = child(Rigs.frame(spec.p, spec.yaw || 0, 1), [0, R * 0.2, 0], turn * 1.4, 0, 0);
        pen.part(wf, 'torus', [0, 0, 0], [R * 2, 0.6, R * 2], '#7a5a3a', { rz: Math.PI / 2 });
        for (var s2 = 0; s2 < 8; s2++) {
          pen.part(child(wf, [0, 0, 0], s2 * TAU / 8, 0, 0), 'box', [0, R / 2, 0], [0.4, R, 0.4], '#6a4a2a');
        }
        pen.part(wf, 'cyl', [0, 0, 0], [1.2, 1.6, 1.2], '#4a3a2a', { rz: Math.PI / 2 });
        var n = 12;
        for (var p = 0; p < n; p++) {
          var a = p * TAU / n + turn * 1.4;
          var py = Math.cos(a) * (R + 0.6), pz = Math.sin(a) * (R + 0.6);
          var pf = Rigs.frame(point(child(Rigs.frame(spec.p, spec.yaw || 0, 1), [0, R * 0.2, 0], 0, 0, 0), [0, py, pz]), 0, 1);
          pen.part(pf, 'sph', [0, -0.3, 0], [1.1, 1.2, 1.1], '#b85a2a');
          if (pz > 0 && py > 0 && pen.near) {
            pen.part(pf, 'box', [0, -0.8 - hash(p + Math.floor(t * 3)) * 0.6, 0], [0.3, 0.9, 0.3], '#7ad8e8', { a: 0.7 });
          }
        }
      };
      return me;
    });

    // --------------------------------------------------------- peacock
    Rigs.register('stepwells_peacock', function (spec, ctx) {
      var seed = spec.seed || 0;
      var me = { radius: 40, at: spec.p, kind: 'stepwells_peacock', fan: 0, fanAt: -100, callAt: -100 };
      me.event = function (kind) {
        if (kind === 'flag_capture' || kind === 'flag_take') {
          me.fanAt = Rigs.clock();
          if (ctx.sound) ctx.sound('br_stepwells_peacock', spec.p, 2);
        }
      };
      me.update = function (dt, t) {
        var slot = Math.floor((t + seed * 7) / 23);
        var showing = hash(slot + seed) < 0.35 && ((t + seed * 7) % 23) < 9;
        var fanning = showing || t - me.fanAt < 8;
        me.fan = approach(me.fan, fanning ? 1 : 0, 2.2, dt);
        if (showing && t - me.callAt > 23) { me.callAt = t; if (ctx.sound) ctx.sound('br_stepwells_peacock', spec.p, 1); }
      };
      me.draw = function (pen, t) {
        var walk = Math.sin(t * 0.15 + seed) * 12 * (1 - me.fan);
        var at = [spec.p[0] + walk, spec.p[1], spec.p[2]];
        var dir = Math.cos(t * 0.15 + seed) > 0 ? Math.PI / 2 : -Math.PI / 2;
        if (me.fan > 0.5) dir = 0;
        var f = Rigs.frame(at, dir, 1.2);
        var bob = Math.abs(Math.sin(t * 4)) * 0.15 * (1 - me.fan);
        pen.part(f, 'sph', [0, 1.6 + bob, 0], [1.2, 1.3, 2.0], '#1a5ad8');
        var neck = child(f, [0, 2.1 + bob, 0.7], -0.3 + Math.sin(t * 2.3) * 0.2 * (1 - me.fan), 0, 0);
        pen.part(neck, 'box', [0, 0.7, 0], [0.45, 1.5, 0.45], '#1a6ae8');
        pen.part(neck, 'sph', [0, 1.5, 0.15], [0.6, 0.6, 0.7], '#1a6ae8');
        pen.part(neck, 'cone', [0, 1.6, 0.6], [0.2, 0.5, 0.2], '#d8c8a0', { rx: Math.PI / 2 });
        if (pen.near) for (var c = -1; c <= 1; c++) pen.part(neck, 'box', [c * 0.15, 2.0, 0], [0.06, 0.5, 0.06], '#1a6ae8');
        for (var lg = -1; lg <= 1; lg += 2) pen.part(f, 'box', [lg * 0.3, 0.55, 0], [0.15, 1.1, 0.15], '#8a7a6a');
        // the train: folded and trailing, or raised in a shivering fan --
        // every feather a rod from the rump to a tip that swings from
        // behind the bird up into a half-wheel over its back
        var n = 13, base = point(f, [0, 1.7, -0.9]);
        for (var i = 0; i < n; i++) {
          var u = i / (n - 1) - 0.5;
          var a = u * 2.8 + Math.sin(t * 28 + i) * 0.02 * me.fan;
          var fold = [u * 0.5, -0.25, -1], open = [Math.sin(a), Math.cos(a), -0.3];
          var dv = [fold[0] + (open[0] - fold[0]) * me.fan, fold[1] + (open[1] - fold[1]) * me.fan,
                    fold[2] + (open[2] - fold[2]) * me.fan];
          var len = Math.hypot(dv[0], dv[1], dv[2]) || 1, L = 4.0 + me.fan * 1.4;
          var tipLocal = [dv[0] / len * L, 1.7 + dv[1] / len * L, -0.9 + dv[2] / len * L];
          var tip = point(f, tipLocal);
          pen.rod(base, tip, 0.55 + me.fan * 0.35, '#2a8a4a', null, 'box');
          pen.part(Rigs.frame(tip, 0, 1), 'sph', [0, 0, 0], [0.85, 0.85, 0.85], '#1a3aa8');
          if (pen.near) pen.part(Rigs.frame(tip, 0, 1), 'sph', [0, 0, 0.05], [0.4, 0.4, 0.4], '#f2c21e');
        }
      };
      return me;
    });

    // ----------------------------------------------------------- camels
    function camel(pen, f, t, seed, kneel, chew, saddle) {
      var C = '#c89a5a', D = '#b8884a';
      var k = kneel;
      var bodyY = 6.2 - k * 3.6;
      pen.part(f, 'rbox', [0, bodyY, 0], [2.4, 2.4, 5.6], C);
      pen.part(f, 'sph', [0, bodyY + 1.6, -0.3], [2.2, 2.0, 2.6], C);
      if (saddle) {
        pen.part(f, 'box', [0, bodyY + 1.1, -0.3], [2.6, 1.6, 2.4], saddle);
        if (pen.near) for (var tsl = -1; tsl <= 1; tsl += 2) pen.part(f, 'box', [tsl * 1.35, bodyY - 0.1, -0.3], [0.1, 0.8, 2.2], '#ffd21a');
      }
      for (var l = 0; l < 4; l++) {
        var lx = l % 2 ? 0.75 : -0.75, lz = l < 2 ? 2.1 : -2.1;
        var leg = child(f, [lx, bodyY - 0.8, lz], -k * 1.5, 0, 0);
        pen.part(leg, 'box', [0, -1.6 + k * 0.8, 0], [0.5, 3.2 - k * 1.6, 0.5], D);
        if (k < 0.5) pen.part(leg, 'box', [0, -3.6, 0.1], [0.6, 0.8, 0.7], D);
      }
      var nod = Math.sin(t * 0.8 + seed) * 0.12;
      var neck = child(f, [0, bodyY + 0.4, 2.6], -0.9 + nod, Math.sin(t * 0.3 + seed) * 0.4, 0);
      pen.part(neck, 'box', [0, 1.4, 0], [0.8, 3.0, 0.9], C);
      var head = child(neck, [0, 2.9, 0.2], 1.1 - nod, 0, 0);
      pen.part(head, 'rbox', [0, 0, 0.6], [0.9, 0.95, 2.0], C);
      pen.part(head, 'box', [0, -0.25 - (chew ? Math.abs(Math.sin(t * 5)) * 0.15 : 0), 1.4], [0.8, 0.35, 0.8], D);
      if (pen.near) {
        pen.part(head, 'box', [0.46, 0.2, 0.4], [0.06, 0.18, 0.2], '#1b1b1b');
        pen.part(head, 'box', [-0.46, 0.2, 0.4], [0.06, 0.18, 0.2], '#1b1b1b');
        pen.part(head, 'cone', [0.35, 0.6, -0.1], [0.2, 0.4, 0.2], D);
        pen.part(head, 'cone', [-0.35, 0.6, -0.1], [0.2, 0.4, 0.2], D);
      }
      var tail = child(f, [0, bodyY + 0.6, -2.8], 0.3 + Math.sin(t * 2 + seed) * 0.3, 0, 0);
      pen.part(tail, 'box', [0, -0.8, 0], [0.2, 1.6, 0.2], D);
    }
    Rigs.register('stepwells_camel', function (spec, ctx) {
      var seed = spec.seed || 0;
      var me = { radius: 30, at: spec.p, kind: 'stepwells_camel', blocks: true, snortAt: -10 };
      var saddle = ['#c83a3a', '#2a6ad8', '#e8a020', '#8a3ab8'][Math.floor(hash(seed) * 4)];
      me.update = function (dt, t) {
        var v = ctx.viewer ? ctx.viewer() : null;
        if (v && dist(v.eye, spec.p) < 30 && t - me.snortAt > 9 && hash(Math.floor(t / 9) + seed) < 0.5) {
          me.snortAt = t;
          if (ctx.sound) ctx.sound('br_stepwells_snort', spec.p, 1.3);
        }
      };
      me.draw = function (pen, t) {
        var cyc = (t + seed * 13) % 60;
        var kneel = cyc < 20 ? 0 : (cyc < 23 ? (cyc - 20) / 3 : (cyc < 50 ? 1 : (cyc < 53 ? 1 - (cyc - 50) / 3 : 0)));
        var yaw = (spec.yaw || 0) + seed + Math.sin(t * 0.05 + seed) * 0.6;
        camel(pen, Rigs.frame(spec.p, yaw, 1), t, seed, kneel, true, saddle);
      };
      return me;
    });

    Rigs.register('stepwells_caravan', function (spec) {
      var L = spec.len || 800, seed = spec.seed || 0;
      var me = { radius: L, at: spec.p, kind: 'stepwells_caravan', blocks: true };
      me.draw = function (pen, t) {
        var lead = ((t * 3 + seed * 97) % (L + 120)) - L / 2 - 60;
        for (var i = 0; i < 7; i++) {
          var x = lead - i * 9;
          if (Math.abs(x) > L / 2) continue;
          var at = [spec.p[0] + x, spec.p[1] + Math.sin(x * 0.01 + seed) * 4, spec.p[2]];
          var f = Rigs.frame(at, Math.PI / 2, 1.6);
          camel(pen, f, t + i, i, 0, false, i % 2 ? '#c83a3a' : '#2a6ad8');
          if (i === 0 && global.Mannequin) {
            // the driver in his turban walking ahead of the first camel at
            // its pace, the lead rope up to its head
            var M = global.Mannequin;
            var df = Rigs.frame([at[0] + 6.5, at[1], at[2] - 3.4], Math.PI / 2, 1.6);
            var walked = t * 3 + seed * 97;
            var o = turban(M.merge(M.walk(walked / (3.8 * 1.6) * TAU, 0.5), { t: t }), '#ff7a2a');
            var nose = point(f, [0, 8.4, 4.4]);
            var F = folk();
            if (F) o.aimL = F.trunk(F.inFrame(df, nose), o);
            var fr = person(pen, df, o, pen.away(at) < 200);
            if (fr) pen.rod(fr.hand.l.p, nose, 0.12, '#6a4a2a');
          }
        }
      };
      return me;
    });

    // ------------------------------------------------- the snake charmer
    Rigs.register('stepwells_cobra', function (spec, ctx) {
      var me = { radius: 40, at: spec.p, kind: 'stepwells_cobra', look: 0, hood: 0, rise: 1, scareAt: -100, tuneAt: -10 };
      var basket = [spec.p[0], spec.p[1], spec.p[2] + 2.6];
      me.event = function (kind, msg) {
        if (kind === 'shot' && msg && msg.from && dist(msg.from, spec.p) < 60) me.scareAt = Rigs.clock();
      };
      me.update = function (dt, t) {
        var c = carrierNear(ctx, spec.p, 90);
        var target = Math.sin(t * 1.3) * 0.5;
        if (c) target = Math.atan2(c.pos[0] - basket[0], c.pos[2] - basket[2]);
        me.look = Rigs.approachAngle(me.look, target, c ? 3 : 1.5, dt);
        var scared = t - me.scareAt < 2.5;
        me.hood = approach(me.hood, c || scared ? 1 : 0.35, 4, dt);
        me.rise = approach(me.rise, scared ? 0.3 : 1, 3, dt);
        var v = ctx.viewer ? ctx.viewer() : null;
        if (v && dist(v.eye, spec.p) < 40 && t - me.tuneAt > 1.3) { me.tuneAt = t; if (ctx.sound) ctx.sound('br_stepwells_pungi', spec.p, 1.2); }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        // the charmer sat on the ground in his turban, legs out round the
        // basket, both hands on the gourd at his mouth, swaying to the tune
        var M = global.Mannequin, F = folk();
        if (F) {
          var sway2 = Math.sin(t * 1.6) * 0.1;
          var o = turban({ sit: 'ground', seat: 0, spread: 0.35, lean: 0.08, sway: sway2, nod: 0.05 + Math.sin(t * 2.6) * 0.06, t: t }, '#e8302a');
          var mouth = [0, 3.0, 0.95];
          o.aimL = F.trunk([mouth[0] + 0.32, mouth[1] - 0.25, mouth[2] + 0.55], o);
          o.aimR = F.trunk([mouth[0] - 0.32, mouth[1] - 0.3, mouth[2] + 0.5], o);
          var fr = person(pen, f, o);
          if (fr) {
            // the pungi: the gourd at the lips, the pipes on out
            var g = child(fr.head, [0, 0.28, 0.7], 0.35, 0, 0);
            pen.part(g, 'sph', [0, -0.1, 0.35], [0.8, 0.9, 0.8], '#c8a04a');
            pen.part(g, 'cyl', [-0.12, -0.3, 1.05], [0.18, 1.0, 0.18], '#8a5a2a', { rx: Math.PI / 2 + 0.3 });
            pen.part(g, 'cyl', [0.12, -0.3, 1.05], [0.18, 1.0, 0.18], '#8a5a2a', { rx: Math.PI / 2 + 0.3 });
          }
        }
        // the basket and the cobra coming up out of it
        var bf = Rigs.frame(basket, 0, 1);
        pen.part(bf, 'cyl', [0, 0.7, 0], [2.4, 1.4, 2.4], '#c8a05a', { dec: 'wicker', dw: 1 });
        var sway = Math.sin(t * 1.6) * 0.35;
        var seg = child(bf, [0, 1.2, 0], 0, me.look, 0);
        var n = 7;
        for (var i = 0; i < n; i++) {
          var bend = (i < 3 ? 0 : sway * (i - 2) * 0.12) + (i === n - 1 ? 0.2 : 0);
          seg = child(seg, [0, i === 0 ? 0 : 0.55 * me.rise, 0], -0.05 + Math.sin(t * 1.6 + i * 0.6) * 0.08, 0, bend);
          pen.part(seg, 'box', [0, 0.28, 0], [0.42 + (i < 2 ? 0.1 : 0), 0.62, 0.42], i % 2 ? '#3a3a2a' : '#4a4a32');
        }
        var hood = child(seg, [0, 0.5, 0], 0, 0, 0);
        pen.part(hood, 'box', [0, 0.1, -0.05], [0.6 + me.hood * 1.2, 1.0 + me.hood * 0.4, 0.12], '#4a4a32');
        if (pen.near) pen.part(hood, 'box', [0, 0.1, 0.02], [0.4 + me.hood * 0.6, 0.6, 0.06], '#d8c890');
        pen.part(hood, 'box', [0, 0.55, 0.25], [0.4, 0.3, 0.6], '#3a3a2a');
        pen.part(hood, 'box', [0.12, 0.62, 0.52], [0.06, 0.06, 0.06], '#ff3a2a', { m: 'neon' });
        pen.part(hood, 'box', [-0.12, 0.62, 0.52], [0.06, 0.06, 0.06], '#ff3a2a', { m: 'neon' });
        if (Math.sin(t * 7) > 0.6) pen.part(hood, 'box', [0, 0.5, 0.7], [0.05, 0.04, 0.4], '#e83a3a');
      };
      return me;
    });

    // ---------------------------------------------------------- laundry
    Rigs.register('stepwells_laundry', function (spec) {
      var W = spec.w || 16, seed = spec.seed || 0;
      var cloths = [];
      for (var i = 0; i < Math.floor(W / 3); i++) {
        cloths.push({ u: (i + 0.5) / Math.floor(W / 3), c: ['#ff2a7a', '#ffd21a', '#2ab8d8', '#ff7a1a', '#8a3aff', '#2ad46a', '#ffffff'][Math.floor(hash(seed + i) * 7)],
                      long: hash(seed * 2 + i) < 0.5, ph: hash(seed + i * 3) * 6 });
      }
      var me = { radius: W + 10, at: spec.p, kind: 'stepwells_laundry' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        var a = point(f, [-W / 2, 6.8, 0]), b = point(f, [W / 2, 6.8, 0]);
        sagLine(pen, a, b, 0.6, '#e8e0d0', 3);
        for (var i = 0; i < cloths.length; i++) {
          var c = cloths[i];
          var x = -W / 2 + c.u * W;
          var gust = Math.sin(t * 2.2 + c.ph) * 0.35 + Math.sin(t * 5.1 + c.ph) * 0.12;
          var cf = child(f, [x, 6.8 - Math.sin(c.u * Math.PI) * 0.6, 0], gust, 0, 0);
          var L = c.long ? 4.2 : 2.2;
          pen.part(cf, 'box', [0, -L / 2, 0], [2.4, L, 0.08], c.c);
          if (c.long && pen.near) pen.part(cf, 'box', [0, -L + 0.3, 0.05], [2.4, 0.4, 0.06], '#ffd21a');
        }
      };
      return me;
    });

    // ------------------------------------------------- sun on the pool
    Rigs.register('stepwells_sparkle', function (spec) {
      var area = spec.area || [spec.p[0] - 16, spec.p[0] + 16, spec.p[2] - 18, spec.p[2] + 18];
      var me = { radius: 50, at: spec.p, kind: 'stepwells_sparkle' };
      me.draw = function (pen, t) {
        for (var i = 0; i < 22; i++) {
          var slot = Math.floor(t * 1.5 + i * 0.37);
          var u = hash(slot * 3.1 + i), v = hash(slot * 7.7 + i * 2);
          var x = area[0] + u * (area[1] - area[0]), z = area[2] + v * (area[3] - area[2]);
          var ph = (t * 1.5 + i * 0.37) % 1;
          var s = Math.sin(ph * Math.PI);
          if (Math.abs(x - spec.p[0]) < 13.5 && Math.abs(z - spec.p[2]) < 13.5) continue;
          pen.part(Rigs.frame([x, spec.p[1] + 0.05, z], i, 1), 'box', [0, 0, 0], [1.4 * s, 0.05, 0.25], '#fffbe0', { m: 'neon', a: 0.8 * s });
        }
        for (var r = 0; r < 3; r++) {
          var ph2 = (t * 0.4 + r / 3) % 1;
          var rx = area[0] + 3 + hash(Math.floor(t * 0.4 + r / 3) + r) * 4, rz = area[2] + 6 + r * 12;
          pen.part(Rigs.frame([rx, spec.p[1] + 0.04, rz], 0, 1), 'torus', [0, 0, 0], [ph2 * 6, 0.08, ph2 * 6], '#e8fff8', { a: 0.5 * (1 - ph2) });
        }
      };
      return me;
    });

    // ---------------------------------------------- sky lanterns at night
    Rigs.register('stepwells_lanterns', function (spec, ctx) {
      var me = { radius: 1e5, at: spec.p, kind: 'stepwells_lanterns', on: 0 };
      me.update = function (dt) {
        var st = ctx.round ? ctx.round() : null;
        me.on = approach(me.on, st && (st.sudden || st.overtime) ? 1 : 0, 0.3, dt);
      };
      me.draw = function (pen, t) {
        if (me.on < 0.02) return;
        var n = Math.floor(40 * me.on);
        for (var i = 0; i < n; i++) {
          var ph = (t * 0.035 + hash(i * 1.7)) % 1;
          var x = spec.p[0] + (hash(i * 3.3) - 0.5) * 560 + Math.sin(t * 0.3 + i) * 6;
          var z = spec.p[2] + (hash(i * 5.9) - 0.5) * 380;
          var y = spec.p[1] + 6 + ph * 160;
          var f = Rigs.frame([x, y, z], 0, 1);
          pen.part(f, 'box', [0, 0, 0], [1.6, 2.2, 1.6], '#ffb04a', { m: 'neon', a: 0.85 * (1 - ph * 0.6) });
          pen.part(f, 'sph', [0, -0.6, 0], [3.6, 3.6, 3.6], '#ff8a2a', { m: 'neon', a: 0.12 * (1 - ph) });
        }
      };
      return me;
    });

    // -------------------------------------------- the old man asleep
    Rigs.register('stepwells_sleeper', function (spec, ctx) {
      var me = { radius: 40, at: spec.p, kind: 'stepwells_sleeper', up: 0, wokeAt: -100 };
      me.event = function (kind, msg) {
        if (kind === 'shot' && msg && msg.from && dist(msg.from, spec.p) < 70) {
          if (Rigs.clock() - me.wokeAt > 5 && ctx.sound) ctx.sound('br_stepwells_grumble', spec.p, 1.8);
          me.wokeAt = Rigs.clock();
        }
      };
      me.update = function (dt, t) { me.up = approach(me.up, t - me.wokeAt < 6 ? 1 : 0, t - me.wokeAt < 6 ? 9 : 1.2, dt); };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        var lie = 1 - me.up;
        // flat on his back along the bed in his white turban, hands on his
        // chest; at a shot, bolt upright with a fist up, glaring round
        var M = global.Mannequin, F = folk();
        var head = point(f, [0, 0.6, -2.4]);
        if (F) {
          var up = me.up;
          var o = turban({ sit: 'ground', seat: 0, lean: -(Math.PI / 2 - 0.06) * lie - 0.05 * up + Math.sin(t * 0.8) * 0.02 * lie,
                           nod: 0.15 * lie, turn: Math.sin(t * 2.4) * 0.8 * up, t: t }, '#f4f2ea');
          if (up > 0.5) {
            o.la = -2.5 + Math.sin(t * 6) * 0.3; o.lx = 0.25;
            o.aimR = [-1.1, -1.3, -0.6];
          } else {
            o.aimL = [0.35, 1.15, 0.85]; o.aimR = [-0.4, 0.95, 0.9];
          }
          var fr = person(pen, child(f, [0, 0, 0.9], 0, 0, 0), o);
          if (fr) head = point(fr.top, [0, 0.2, 0]);
        }
        if (lie > 0.8) {
          var zz = (t * 0.6) % 1;
          var at = [head[0] + zz * 0.8, head[1] + 0.8 + zz * 3, head[2]];
          pen.part(Rigs.frame(at, 0, 0.5 + zz), 'box', [0, 0, 0], [1.0, 0.18, 0.1], '#ffffff', { a: 1 - zz });
          pen.part(Rigs.frame(at, 0, 0.5 + zz), 'box', [0, -0.8, 0], [1.0, 0.18, 0.1], '#ffffff', { a: 1 - zz });
          pen.part(Rigs.frame(at, 0, 0.5 + zz), 'box', [0, -0.4, 0], [1.1, 0.16, 0.1], '#ffffff', { a: 1 - zz, rz: 0.7 });
        }
      };
      return me;
    });

    // ------------------------------------------------ the golden kite
    Rigs.register('stepwells_golden_kite', function (spec) {
      var me = { radius: 60, at: spec.p, kind: 'stepwells_golden_kite' };
      me.draw = function (pen, t) {
        var at = [spec.p[0] + 6 + Math.sin(t * 0.7) * 3, spec.p[1] + 16 + Math.sin(t * 1.1) * 2, spec.p[2] + 4 + Math.cos(t * 0.5) * 3];
        var kf = kite(pen, at, 0.5, -0.5, Math.sin(t * 2) * 0.4, '#ffd23a', 1.4, '#ffffff');
        pen.part(kf, 'box', [0, 0, -0.06], [3.4, 3.4, 0.05], '#fff2a0', { m: 'neon', a: 0.35 + 0.25 * Math.sin(t * 5), rz: Math.PI / 4 });
        sagLine(pen, [spec.p[0], spec.p[1] + 0.2, spec.p[2]], point(kf, [0, -0.3, 0]), 1.5, '#ffe080', 4);
        for (var i = 0; i < 4; i++) {
          var ph = (t * 0.8 + i / 4) % 1;
          pen.part(Rigs.frame([at[0] + Math.sin(i * 2.1) * 2, at[1] - ph * 5, at[2] + Math.cos(i * 1.3) * 2], 0, 1), 'box', [0, 0, 0], [0.25, 0.25, 0.25], '#fff8c0', { m: 'neon', a: 1 - ph });
        }
      };
      return me;
    });

    // --------------------------------------------------- the temple bell
    Rigs.register('stepwells_bell', function (spec, ctx) {
      var me = { radius: 30, at: spec.p, kind: 'stepwells_bell', rung: -100, beat: -1 };
      me.event = function (kind) { if (kind === 'flag_capture') me.rung = Rigs.clock(); };
      me.update = function (dt, t) {
        var age = t - me.rung, beat = Math.floor(age / 0.7);
        if (age >= 0 && age < 3.5 && beat !== me.beat) { me.beat = beat; if (ctx.sound) ctx.sound('br_stepwells_ting', spec.p, 1.4); }
      };
      me.draw = function (pen, t) {
        var age = t - me.rung;
        var swing = age >= 0 && age < 5 ? Math.sin(age * 9) * 0.6 * (1 - age / 5) : Math.sin(t * 0.8) * 0.03;
        var f = child(Rigs.frame(spec.p, spec.yaw || 0, 1), [0, 0, 0], swing, 0, 0);
        pen.part(f, 'box', [0, -0.4, 0], [0.12, 0.8, 0.12], '#4a3a2a');
        pen.part(f, 'bell', [0, -1.6, 0], [1.6, 1.6, 1.6], '#d8a830', { m: 'metal' });
        pen.part(f, 'sph', [0, -2.4, 0], [0.4, 0.4, 0.4], '#8a6a2a', { m: 'metal' });
        if (pen.near) pen.part(f, 'box', [0, -3.6, 0], [0.08, 1.8, 0.08], '#c83a3a');
      };
      return me;
    });

    // ----------------------------------------------------- the pigeons
    Rigs.register('stepwells_pigeons', function (spec, ctx) {
      if (!global.Fauna) return null;
      return global.Fauna.Flock(spec, ctx, { kind: 'pigeon', n: spec.n || 12, mode: 'soar', r: spec.r || 30, alt: 10 });
    });

    // ------------------------------------------ cattle in the dry nullah
    Rigs.register('stepwells_cattle', function (spec, ctx) {
      if (!global.Fauna) return null;
      return global.Fauna.Herd(spec, ctx, { kind: 'cow', n: spec.n || 4, seed: spec.seed || 0,
                                            area: spec.area, margin: 2.0, spread: 8 });
    });

    // --------------------------------------------------------- chaiwala
    Rigs.register('stepwells_chai', function (spec) {
      var me = { radius: 30, at: spec.p, kind: 'stepwells_chai' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        var pour = Math.max(0, Math.sin(t * 0.9));
        // the chaiwala in his turban pouring from arm's length: the pot
        // going up high in the left hand, the glass held low in the right,
        // the tea falling in a long stream between
        var high = point(f, [1.2, 4.2 + pour * 2.6, 0.9]), low = point(f, [-1.0, 2.2, 1.2]);
        var M = global.Mannequin, F = folk();
        var pot = function (pn, h) { pn.part(h, 'cyl', [0, 0.25, 0.25], [0.7, 0.9, 0.7], '#c8c8c8', { m: 'metal' }); };
        var glass = function (pn, h) { pn.part(h, 'cyl', [0, 0.2, 0.25], [0.5, 0.7, 0.5], '#c8c8c8', { m: 'metal' }); };
        if (F) {
          var o = turban(M.merge(M.idle(t, 3), { t: t, nod: 0.15 - pour * 0.2, hold: glass, holdL: pot }), '#3a6ad8');
          o.aimL = [0.75, 1.5 + pour * 2.3, 1.2 - pour * 0.6];
          o.aimR = [-0.55, 0.6, 1.25];
          var fr = person(pen, f, o);
          if (fr) { high = point(fr.hand.l, [0, 0.5, 0.35]); low = point(fr.hand.r, [0, 0.55, 0.25]); }
        }
        if (pour > 0.3) pen.rod(high, low, 0.18, '#c88a4a', { a: 0.9 });
        var stove = point(f, [0, 2.4, 3.3]);
        pen.part(Rigs.frame(stove, 0, 1), 'cyl', [0, 0.6, 0], [1.4, 1.2, 1.4], '#6a6a6a', { m: 'metal' });
        for (var i = 0; i < 4; i++) {
          var ph = (t * 0.5 + i / 4) % 1;
          pen.part(Rigs.frame([stove[0] + Math.sin(i + t) * 0.3, stove[1] + 1.4 + ph * 4, stove[2]], 0, 1), 'sph', [0, 0, 0], [0.8 + ph, 0.8 + ph, 0.8 + ph], '#f4f0ea', { a: 0.35 * (1 - ph) });
        }
      };
      return me;
    });

    // --------------------------------------------------------- langurs
    Rigs.register('stepwells_monkeys', function (spec) {
      var pts = spec.points || [spec.p];
      var me = { radius: 80, at: spec.p, kind: 'stepwells_monkeys', blocks: true };
      me.draw = function (pen, t) {
        for (var m = 0; m < Math.min(3, pts.length); m++) {
          var cyc = (t * 0.12 + m * 0.37) % 1 * pts.length;
          var i = Math.floor(cyc), u = cyc - i;
          var a = pts[i], b = pts[(i + 1) % pts.length];
          var hop = u > 0.7 ? (u - 0.7) / 0.3 : 0;
          var at = hop > 0 ? [a[0] + (b[0] - a[0]) * hop, a[1] + (b[1] - a[1]) * hop + Math.sin(hop * Math.PI) * 5, a[2] + (b[2] - a[2]) * hop] : a.slice();
          var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
          var f = Rigs.frame(at, hop > 0 ? yaw : yaw + Math.sin(t + m) * 1.5, 1);
          var sitting = hop === 0;
          pen.part(f, 'box', [0, sitting ? 1.2 : 1.5, 0], [1.1, sitting ? 1.6 : 1.0, sitting ? 1.0 : 2.0], '#c8c8c0');
          pen.part(f, 'box', [0, sitting ? 2.3 : 1.9, sitting ? 0.2 : 1.1], [0.8, 0.8, 0.7], '#c8c8c0');
          pen.part(f, 'box', [0, sitting ? 2.25 : 1.85, sitting ? 0.56 : 1.46], [0.6, 0.55, 0.06], '#1b1b1b');
          var tail = child(f, [0, 1.2, -0.6], -0.6 + Math.sin(t * 2 + m) * 0.3, 0, 0);
          pen.part(tail, 'box', [0, 1.4, -0.4], [0.2, 3.0, 0.2], '#b8b8b0', { rx: -0.6 });
          for (var l = -1; l <= 1; l += 2) pen.part(f, 'box', [l * 0.4, 0.4, sitting ? 0.3 : 0], [0.3, 0.8, 0.3], '#a8a8a0');
        }
      };
      return me;
    });

    // ---------------------------------------- garlands over the street
    Rigs.register('stepwells_bunting', function (spec) {
      var a = spec.p, b = spec.q || [spec.p[0], spec.p[1], spec.p[2] + 20];
      var me = { radius: dist(a, b) / 2 + 10, at: [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2], kind: 'stepwells_bunting' };
      var seed = spec.seed || 0;
      me.draw = function (pen, t) {
        var n = Math.max(6, Math.floor(dist(a, b) / 1.6));
        var sag = spec.sag || 2.2;
        var prev = a;
        for (var i = 1; i <= n; i++) {
          var u = i / n, sway = Math.sin(t * 1.6 + seed) * 0.4 * Math.sin(u * Math.PI);
          var p = [a[0] + (b[0] - a[0]) * u + sway, a[1] + (b[1] - a[1]) * u - Math.sin(u * Math.PI) * sag, a[2] + (b[2] - a[2]) * u];
          pen.rod(prev, p, 0.08, '#e8d8b0');
          if (spec.marigold) {
            pen.part(Rigs.frame(p, 0, 1), 'sph', [0, 0, 0], [0.7, 0.7, 0.7], i % 2 ? '#ff9a1a' : '#ffd21a');
          } else if (i % 2 === 0) {
            var pf = child(Rigs.frame(p, Math.atan2(b[0] - a[0], b[2] - a[2]) + Math.PI / 2, 1), [0, 0, 0], Math.sin(t * 3 + i) * 0.3, 0, 0);
            pen.part(pf, 'cone', [0, -0.7, 0], [1.2, 1.4, 0.06], KITE_COLOURS[(i + Math.floor(seed)) % KITE_COLOURS.length], { rx: Math.PI });
          }
          prev = p;
        }
      };
      return me;
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, S = global.BlackoutRelayScenes || {};
    var VW = K.VW, VH = K.VH;
    var seg = K.seg, lerp = K.lerp, outCubic = K.outCubic, outBack = K.outBack, inOut = K.inOut;
    var dot = K.dot, additive = K.additive, fitSize = K.fitSize, between = K.between;

    var drawKite = function (ctx, x, y, s, rot, col, tail, trim) {
      ctx.save();
      ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
      ctx.fillStyle = col;
      ctx.beginPath(); ctx.moveTo(0, -22); ctx.lineTo(18, 0); ctx.lineTo(0, 24); ctx.lineTo(-18, 0); ctx.closePath(); ctx.fill();
      if (trim) {
        ctx.fillStyle = trim;
        ctx.beginPath(); ctx.moveTo(0, 6); ctx.lineTo(9, 15); ctx.lineTo(0, 24); ctx.lineTo(-9, 15); ctx.closePath(); ctx.fill();
      }
      ctx.strokeStyle = 'rgba(60,30,10,0.6)'; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(0, -22); ctx.lineTo(0, 24); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-18, 0); ctx.quadraticCurveTo(0, -12, 18, 0); ctx.stroke();
      if (tail) {
        ctx.fillStyle = tail;
        ctx.beginPath(); ctx.moveTo(0, 22); ctx.lineTo(7, 32); ctx.lineTo(-7, 32); ctx.closePath(); ctx.fill();
      }
      ctx.restore();
    };

    Intro.register('br_stepwells', {
      tagline: 'Every string gets cut. Every step goes down.',
      accent: '#ff9a3c',
      cues: [[0.2, 'br_wind', 0.5], [1.2, 'br_stepwells_ting', 0.4], [2.35, 'br_stepwells_kaipoche', 0.8],
             [3.5, 'br_wind', 0.35], [4.0, 'br_stepwells_ting', 0.5]],
      tagY: 846, tagAt: 4.1,
      setup: function (r) {
        var d = { far: [], mid: [], houses: [], birds: [] };
        var cols = KITE_COLOURS;
        for (var i = 0; i < 70; i++) d.far.push({ x: r() * VW, y: r() * 1500 - 300, s: between(r, 0.25, 0.55), c: cols[i % cols.length], t: cols[(i + 3) % cols.length], ph: r() * 6, v: between(r, 4, 14) });
        for (i = 0; i < 16; i++) d.mid.push({ x: r() * VW, y: r() * 1300 - 200, s: between(r, 0.8, 1.4), c: cols[(i * 3) % cols.length], t: cols[(i * 7 + 1) % cols.length], ph: r() * 6 });
        var x = -40;
        while (x < VW + 60) {
          var w = between(r, 90, 170);
          d.houses.push({ x: x, w: w, h: between(r, 120, 260), c: ['#3a6fd8', '#4f86e8', '#79a8f0', '#2c58b8', '#5a90e0'][Math.floor(r() * 5)], win: Math.floor(between(r, 1, 3)) });
          x += w + between(r, -6, 10);
        }
        for (i = 0; i < 9; i++) d.birds.push({ x: between(r, -200, VW), y: between(r, 100, 500), ph: r() * 6, v: between(r, 120, 200) });
        return d;
      },
      draw: function (ctx, t, d) {
        // the camera tilts down from the kites to the town and the well
        var tilt = inOut(seg(t, 2.7, 4.6));
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#5d8fe0'); sky.addColorStop(0.45, '#f2a6a0'); sky.addColorStop(0.8, '#ffcf96'); sky.addColorStop(1, '#ffe2b0');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        var sunY = 640 - tilt * 260, sunX = 430;
        additive(ctx, function () { dot(ctx, '#ffc070', sunX, sunY, 340, 0.7); dot(ctx, '#fff0c0', sunX, sunY, 120, 0.9); });
        ctx.fillStyle = '#fff8e0'; ctx.beginPath(); ctx.arc(sunX, sunY, 58, 0, K.TAU); ctx.fill();
        ctx.fillStyle = 'rgba(255,170,110,0.45)'; ctx.fillRect(sunX - 70, sunY + 14, 140, 6); ctx.fillRect(sunX - 50, sunY + 32, 100, 5);
        var lift = tilt * 740;
        // far kites drifting, then mid kites dancing
        d.far.forEach(function (k) {
          var y = k.y - lift * 0.4 + Math.sin(t * 1.3 + k.ph) * 6;
          if (y < -40 || y > VH + 40) return;
          drawKite(ctx, k.x + Math.sin(t * 0.6 + k.ph) * k.v, y, k.s, Math.sin(t * 1.5 + k.ph) * 0.3, k.c, k.t);
        });
        d.mid.forEach(function (k) {
          var y = k.y - lift * 0.7 + Math.sin(t * 1.8 + k.ph) * 10;
          if (y < -60 || y > VH + 60) return;
          drawKite(ctx, k.x + Math.sin(t * 0.9 + k.ph) * 30, y, k.s, Math.sin(t * 2.1 + k.ph) * 0.45, k.c, k.t, '#ffffff');
        });
        // the duel: red and blue strings come up from the bottom corners,
        // cross, saw -- and blue's is cut
        var cut = 2.35;
        var dy = -lift;
        var rk = [760 + Math.sin(t * 2.3) * 60, 300 + Math.cos(t * 1.7) * 40 + dy];
        var bk = [860 + Math.sin(t * 2.0 + 2) * 60, 280 + Math.cos(t * 1.9 + 1) * 40 + dy];
        var cross = [810 + Math.sin(t * 6) * 8, 470 + dy];
        ctx.strokeStyle = 'rgba(255,250,240,0.9)'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(-20, VH + 40 + dy); ctx.quadraticCurveTo(500, 700 + dy, cross[0], cross[1]); ctx.lineTo(rk[0], rk[1] + 20); ctx.stroke();
        if (t < cut) {
          ctx.beginPath(); ctx.moveTo(VW + 20, VH + 40 + dy); ctx.quadraticCurveTo(1100, 700 + dy, cross[0], cross[1]); ctx.lineTo(bk[0], bk[1] + 20); ctx.stroke();
          if (t > 1.4) additive(ctx, function () { dot(ctx, '#ffe8a0', cross[0], cross[1], 26 + Math.sin(t * 30) * 8, 0.6); });
        } else {
          var k = t - cut;
          ctx.beginPath(); ctx.moveTo(VW + 20, VH + 40 + dy); ctx.quadraticCurveTo(1100, 760 + dy + k * 80, cross[0] + 40, cross[1] + k * 160); ctx.stroke();
          bk = [860 + k * 320, 280 + k * 120 + Math.sin(k * 5) * 30 + dy];
          additive(ctx, function () { dot(ctx, '#fff6c0', cross[0], cross[1], 80 * Math.max(0, 1 - k * 2), 0.8); });
        }
        drawKite(ctx, rk[0], rk[1], 2.6, Math.sin(t * 2.6) * 0.35, '#c4281c', '#ffffff', '#ffffff');
        drawKite(ctx, bk[0], bk[1], 2.6, t < cut ? Math.sin(t * 2.2) * 0.35 : (t - cut) * 4, '#0d69ac', '#ffffff', '#ffffff');
        // birds crossing
        ctx.fillStyle = '#3a3040';
        d.birds.forEach(function (b) {
          var x = (b.x + t * b.v) % (VW + 300) - 150, y = b.y - lift * 0.8;
          var flap = Math.sin(t * 9 + b.ph) * 6;
          ctx.beginPath(); ctx.moveTo(x - 10, y - flap); ctx.lineTo(x, y); ctx.lineTo(x + 10, y - flap); ctx.lineTo(x, y + 3); ctx.fill();
        });
        // the town comes up from below: blue houses, white parapets, people
        // on the roofs with their strings up -- and in front of them the
        // ground, and the zig-zag of a stepwell cut into it
        var ground = VH + 300 - lift;
        d.houses.forEach(function (hs, i) {
          var top = ground - hs.h;
          ctx.fillStyle = hs.c; ctx.fillRect(hs.x, top, hs.w, VH + 400);
          ctx.fillStyle = '#f6f1e6'; ctx.fillRect(hs.x - 2, top - 10, hs.w + 4, 12);
          ctx.fillStyle = 'rgba(20,30,60,0.55)';
          for (var w = 0; w < hs.win; w++) ctx.fillRect(hs.x + 18 + w * 40, top + 40, 16, 26);
          if (i % 3 === 0) { ctx.fillStyle = '#2a2a2a'; ctx.fillRect(hs.x + hs.w - 40, top - 34, 24, 24); }
          if (i % 2 === 1) {
            // a flyer on the roof, string up into the sky
            var fx = hs.x + hs.w * 0.4, fy = top - 10;
            ctx.fillStyle = '#2a3050'; ctx.fillRect(fx - 5, fy - 22, 10, 22);
            ctx.fillStyle = ['#e83a3a', '#f2c21e', '#2ab84a'][i % 3]; ctx.fillRect(fx - 7, fy - 40, 14, 18);
            ctx.fillStyle = '#f5cd30'; ctx.fillRect(fx - 5, fy - 52, 10, 10);
            ctx.strokeStyle = 'rgba(255,250,240,0.7)'; ctx.lineWidth = 1.2;
            ctx.beginPath(); ctx.moveTo(fx + 6, fy - 44); ctx.quadraticCurveTo(fx + 60, fy - 200, fx + 120 + Math.sin(t + i) * 20, fy - 380); ctx.stroke();
          }
        });
        var wy = ground + 10, wx = 800;
        if (wy < VH + 40) {
          ctx.fillStyle = '#ddb87e'; ctx.fillRect(0, wy, VW, VH + 400);
          ctx.fillStyle = '#e8cc98'; ctx.fillRect(0, wy, VW, 8);
          var tiers = 6, th = 30;
          for (var s2 = 0; s2 < tiers; s2++) {
            var w2 = 900 - s2 * 120, y2 = wy + 12 + s2 * th;
            ctx.fillStyle = s2 % 2 ? '#c98a4b' : '#e8bc84';
            ctx.fillRect(wx - w2 / 2, y2, w2, th);
            ctx.fillStyle = 'rgba(90,50,20,0.45)';
            for (var z = 0; z < w2 / 30; z++) {
              var zx = wx - w2 / 2 + z * 30;
              ctx.beginPath(); ctx.moveTo(zx, y2 + th); ctx.lineTo(zx + 15, y2 + 3); ctx.lineTo(zx + 30, y2 + th);
              ctx.lineTo(zx + 25, y2 + th); ctx.lineTo(zx + 15, y2 + 11); ctx.lineTo(zx + 5, y2 + th); ctx.fill();
            }
          }
          var py = wy + 12 + tiers * th;
          ctx.fillStyle = '#2fb5b0'; ctx.fillRect(wx - 180, py, 360, 34);
          additive(ctx, function () { for (var g = 0; g < 8; g++) dot(ctx, '#ffffe0', wx - 150 + g * 42, py + 14 + Math.sin(t * 4 + g) * 4, 10, 0.5 + 0.4 * Math.sin(t * 6 + g)); });
          ctx.fillStyle = '#f2ede4'; ctx.fillRect(wx - 40, py - 6, 80, 14);
          ctx.fillStyle = '#c4281c'; ctx.fillRect(wx - 2, py - 60, 4, 56);
          ctx.beginPath(); ctx.moveTo(wx + 2, py - 60); ctx.lineTo(wx + 36, py - 52 + Math.sin(t * 6) * 4); ctx.lineTo(wx + 2, py - 42); ctx.fill();
          // the gallery's pavilion along the rim, domes on its roof
          ctx.fillStyle = '#d9a066'; ctx.fillRect(wx - 300, wy - 70, 600, 14);
          for (var c = 0; c <= 12; c++) ctx.fillRect(wx - 296 + c * 49, wy - 56, 8, 56);
          ctx.fillStyle = '#f2ede4';
          [[-260, 26], [260, 26], [0, 36]].forEach(function (dm) {
            ctx.beginPath(); ctx.arc(wx + dm[0], wy - 70, dm[1], Math.PI, 0); ctx.fill();
          });
        }
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'Patang Stepwells').toUpperCase();
        // a marigold garland drops in on its strings and bounces; a tile
        // for every letter hangs from it, each a little mirror-work flag
        var k = outBack(seg(t, 3.0, 3.75), 1.6);
        if (k <= 0) return;
        var y0 = lerp(-160, 300, k);
        var size = fitSize(ctx, name, 'bold #px ' + K.HEAVY, 70, 1300, 0.5);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        var lay = K.layout(ctx, name, size * 0.5);
        var left = 800 - lay.width / 2;
        // the garland itself
        for (var i = 0; i <= 60; i++) {
          var u = i / 60, x = left - 60 + u * (lay.width + 120);
          var y = y0 + Math.sin(u * Math.PI) * 50 + K.wobble(t, 3.75, 8, 9, 2.5) * Math.sin(u * Math.PI);
          ctx.fillStyle = i % 2 ? '#ff9a1a' : '#ffd21a';
          ctx.beginPath(); ctx.arc(x, y, 10, 0, K.TAU); ctx.fill();
        }
        lay.chars.forEach(function (c, j) {
          if (c.ch === ' ') return;
          var cx = left + c.x + c.w / 2;
          var u = (cx - (left - 60)) / (lay.width + 120);
          var gy = y0 + Math.sin(u * Math.PI) * 50 + K.wobble(t, 3.75, 8, 9, 2.5) * Math.sin(u * Math.PI);
          var sw = Math.sin(t * 2.4 + j * 0.8) * 0.06;
          ctx.save();
          ctx.translate(cx, gy + 8); ctx.rotate(sw);
          var w = size * 0.95, h = size * 1.25;
          ctx.fillStyle = ['#c83a3a', '#2a6ad8', '#e8a020', '#2a9a4a', '#8a3ab8'][j % 5];
          ctx.fillRect(-w / 2, 6, w, h);
          ctx.beginPath(); ctx.moveTo(-w / 2, 6 + h); ctx.lineTo(0, 6 + h + w * 0.35); ctx.lineTo(w / 2, 6 + h); ctx.fill();
          ctx.strokeStyle = '#ffd24a'; ctx.lineWidth = 3; ctx.strokeRect(-w / 2 + 4, 10, w - 8, h - 8);
          ctx.fillStyle = '#ffffff';
          ctx.fillText(c.ch, 0, 6 + h / 2 + 2);
          additive(ctx, function () { dot(ctx, '#ffffff', w * 0.28, 16, 6, 0.6 + 0.4 * Math.sin(t * 7 + j)); });
          ctx.restore();
        });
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
    Thumbs.registerWorld('br_stepwells', {
      camera: [[52, 40, 60], [0, -6, -8], 46],
      sky: { top: '#5d8fe0', horizon: '#ffcf96', sun: [-0.6, 0.4, 0.5], clouds: 0.2, tint: '#ffe2b8' },
      build: function (parts, k) {
        var SAND = '#ddb87e', S1 = '#e8bc84', S2 = '#d9a066', S3 = '#c98a4b';
        // the ground round the well (the pit is 60 x 44, 16 deep)
        k.box([0, -8, -46], [160, 16, 48], SAND, { st: 1 });
        k.box([0, -8, 46], [160, 16, 48], SAND, { st: 1 });
        k.box([-55, -8, 0], [50, 16, 44], SAND, { st: 1 });
        k.box([55, -8, 0], [50, 16, 44], SAND, { st: 1 });
        // four terraces, each a solid ring stepping down to the floor
        for (var s = 0; s < 4; s++) {
          var hw = 30 - s * 5, hd = 22 - s * 5, top = -4 * (s + 1), hgt = 16 + top;
          var y = -16 + hgt / 2, col = s % 2 ? S1 : S2;
          if (hgt <= 0) continue;
          k.box([0, y, -hd + 2.5], [hw * 2, hgt, 5], col, { st: 1 });
          k.box([0, y, hd - 2.5], [hw * 2, hgt, 5], col, { st: 1 });
          k.box([-hw + 2.5, y, 0], [5, hgt, hd * 2 - 10], col, { st: 1 });
          k.box([hw - 2.5, y, 0], [5, hgt, hd * 2 - 10], col, { st: 1 });
          // the zig-zag of little steps on each riser
          for (var z = 0; z < 6; z++) {
            k.box([-hw + 8 + z * (hw - 4) / 3, top - 2, hd - 5.06], [2.2, 3.6, 0.1], S3);
          }
        }
        k.box([0, -16.5, 0], [40, 1, 24], S3, { st: 1 });
        k.box([0, -16.2, 0], [26, 0.4, 16], '#2fb5b0', { m: 'glass', a: 0.75 });
        k.box([0, -15.4, 0], [10, 1.2, 10], '#f2ede4', { st: 1 });
        k.box([0, -14.3, 0], [6, 1.0, 6], '#c4281c', { st: 1 });
        k.shape('cyl', [0, -13.75, 0], [4.4, 0.12, 4.4], '#ff6a54', { m: 'neon' });
        // the grand stair down the near side
        for (var st = 0; st < 8; st++) k.box([10, -1 - st * 2, 22 - st * 2.2 - 1.1], [8, 2, 2.2], S3, { st: 1 });
        // the gallery's pavilion on the far rim, domes on its roof
        for (var c = -5; c <= 5; c++) k.box([c * 5.6, 4.5, -24], [1.2, 9, 1.2], S1);
        k.box([0, 9.6, -25], [64, 1.2, 8], S2, { st: 1 });
        [-24, 24].forEach(function (x) { k.shape('hemi', [x, 12.2, -25], [6, 4, 6], '#f2ede4'); });
        k.shape('hemi', [0, 12.6, -25], [8, 5, 8], '#f2ede4');
        // blue houses beyond, white parapets
        [[-62, -50, 14, '#3a6fd8'], [-44, -56, 20, '#4f86e8'], [40, -54, 16, '#2c58b8'], [60, -46, 12, '#79a8f0'],
         [-64, 6, 12, '#4f86e8'], [-60, 30, 16, '#2c58b8'], [64, 14, 18, '#3a6fd8']].forEach(function (hs) {
          k.box([hs[0], hs[2] / 2, hs[1]], [16, hs[2], 14], hs[3], { st: 1 });
          k.box([hs[0], hs[2] + 0.6, hs[1]], [16.4, 1.2, 14.4], '#f6f1e6');
        });
        // a marble chhatri on the near corner
        for (var px = -1; px <= 1; px += 2) for (var pz = -1; pz <= 1; pz += 2) k.box([38 + px * 3.4, 4, 30 + pz * 3.4], [0.9, 8, 0.9], '#f2ede4');
        k.box([38, 8.4, 30], [9, 0.8, 9], '#f2ede4');
        k.shape('hemi', [38, 11, 30], [7.4, 4.6, 7.4], '#f2ede4');
        // kites overhead, and the red and the blue at it
        var cols = ['#ff2a7a', '#ffd21a', '#2ad46a', '#ff7a1a', '#8a3aff', '#1ab8ff'];
        for (var i = 0; i < 12; i++) {
          k.box([-44 + i * 8, 20 + (i % 3) * 5, -34 - (i % 4) * 5], [3.4, 3.4, 0.15], cols[i % 6], { r: [0.2, 0.3, Math.PI / 4] });
        }
        k.box([-4, 26, -10], [5, 5, 0.15], '#c4281c', { r: [0.1, 0.5, Math.PI / 4] });
        k.box([6, 27, -12], [5, 5, 0.15], '#0d69ac', { r: [0.1, -0.4, Math.PI / 4] });
        // a blue carrier coming up the stair with red's flag, red after him
        k.player(10, 14, 3.0, { y: -7, anim: 'run', time: 0.3, holding: flagItem('#c4281c'), wear: cap('#0d69ac') });
        k.player(26, 30, -2.4, { anim: 'run', time: 0.7, wear: cap('#c4281c') });
        k.tracer([25.4, 4.6, 29.4], [10.4, -3.0, 14.6]);
      }
    });
  }
})(window);
