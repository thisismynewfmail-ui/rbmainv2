/* Kapok Canopy -- the sounds, moving scenery, arrival scene and world-page
   picture of the Blackout Relay's rainforest map
   (app/game/maps/relay/canopy.py).

   The rig kinds:
     canopy_waterfall  the falls pouring off the cliff's lip, streaks
                       running down the curtain, foam and spray at its foot
     canopy_river      leaves and foam drifting south down the river and
                       round the island's arms
     canopy_canoe      a fisherman's dugout drifting down the river
     canopy_station    the station's instruments on the crown deck, and the
                       researcher with the binoculars
     canopy_jaguar     the jaguar on the kapok's bough: it prowls, and when
                       a flag is carried it stops dead and watches the
                       carrier, tail lashing (easter egg)
     canopy_macaws     macaws wheeling between the giants
     canopy_monkeys    howler monkeys swinging through the trees, roaring
     canopy_toucan     a toucan on a branch, its bill clacking
     canopy_sloth      a sloth hanging from a bough, barely moving
     canopy_morphos    blue morpho butterflies over the floor
     canopy_mist       mist lying on the forest floor
     canopy_sunbeams   the dawn coming down through the canopy in shafts
     canopy_frogs      poison-dart frogs on a log, throats pulsing
     canopy_fish       a fish leaping in the river
     canopy_lianas     lianas swaying over the walkways
     canopy_head       the stone head: its eyes kindle when you come close
                       (easter egg)
     canopy_hammock    a researcher asleep in a hammock, who sits bolt
                       upright at a capture (easter egg)
     canopy_lodge      a pair of macaws in the team's colours on the lodge's
                       ridge, squawking when the flag is taken; lanterns
     canopy_glow       fungus and glowworms in the cave
     canopy_drips      water dripping from the cave's roof
     canopy_bats       bats in the cave, scattering at a shot
     canopy_zipline    a researcher zipping down from the crown deck
     canopy_leaves     leaves twirling down out of the canopy */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var TEAM = { red: '#c4281c', blue: '#0d69ac' };
  var LEAVES = ['#2f8a4a', '#1f6a3a', '#4aa85a', '#8aa83a', '#c8a83a'];

  // ================================================================ decals
  var T = global.Textures;
  if (T && T.registerPainter) {
    var planks = function (ctx, n) {
      ctx.fillStyle = '#9a7448'; ctx.fillRect(0, 0, 128, 128);
      var w = 128 / n;
      for (var i = 0; i < n; i++) {
        ctx.fillStyle = ['#a07a4a', '#946c40', '#a8844e', '#8c663c'][i % 4];
        ctx.fillRect(i * w + 0.5, 0, w - 1, 128);
        ctx.strokeStyle = 'rgba(60,36,16,0.35)'; ctx.lineWidth = 1;
        for (var g = 0; g < 3; g++) {
          ctx.beginPath(); ctx.moveTo(i * w + 2 + g * (w - 4) / 3, 0);
          ctx.bezierCurveTo(i * w + w * 0.2 + g * 2, 40, i * w + w * 0.7 - g, 90, i * w + 3 + g * (w - 4) / 3, 128); ctx.stroke();
        }
        ctx.fillStyle = 'rgba(40,24,10,0.6)';
        ctx.fillRect(i * w + w / 2 - 1, 10, 2, 2); ctx.fillRect(i * w + w / 2 - 1, 116, 2, 2);
      }
      ctx.fillStyle = '#6a4a26'; ctx.fillRect(0, 0, 128, 6); ctx.fillRect(0, 122, 128, 6);
    };
    T.registerPainter('canopy_planks', function (ctx) { planks(ctx, 10); });
    T.registerPainter('canopy_window', function (ctx) {
      planks(ctx, 10);
      [[18, 40], [74, 40]].forEach(function (w) {
        ctx.fillStyle = '#4a3a22'; ctx.fillRect(w[0] - 4, w[1] - 4, 44, 40);
        ctx.fillStyle = '#ffd890'; ctx.fillRect(w[0], w[1], 36, 32);
        ctx.fillStyle = '#4a3a22'; ctx.fillRect(w[0] + 16, w[1], 4, 32); ctx.fillRect(w[0], w[1] + 14, 36, 4);
        ctx.fillStyle = '#5a8a3a'; ctx.fillRect(w[0] - 4, w[1] + 36, 44, 8);
        ctx.fillStyle = '#d86ac8'; for (var f = 0; f < 4; f++) ctx.fillRect(w[0] + 2 + f * 10, w[1] + 34, 4, 4);
      });
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    GA.register('br_canopy_macaw', function (vol) {
      this.tone({ type: 'sawtooth', freq: 1300, freqEnd: 900, dur: 0.22, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 2200, dur: 0.18, gain: 0.04 * vol });
      this.later(240, function () { this.tone({ type: 'sawtooth', freq: 1200, freqEnd: 800, dur: 0.26, gain: 0.045 * vol }); });
    });
    GA.register('br_canopy_howl', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 420, function () {
          this.tone({ type: 'sawtooth', freq: 140, freqEnd: 190, dur: 0.38, gain: 0.05 * vol });
          this.noise({ filter: 'lowpass', freq: 600, dur: 0.38, gain: 0.05 * vol });
        });
      }
    });
    GA.register('br_canopy_growl', function (vol) {
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 55, dur: 1.1, gain: 0.07 * vol });
      this.noise({ filter: 'lowpass', freq: 400, freqEnd: 200, dur: 1.1, gain: 0.07 * vol });
    });
    GA.register('br_canopy_splash', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1200, freqEnd: 400, dur: 0.35, gain: 0.07 * vol });
    });
    GA.register('br_canopy_falls', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, dur: 3.2, gain: 0.06 * vol });
      this.noise({ filter: 'bandpass', freq: 2400, dur: 3.2, gain: 0.02 * vol });
    });
    GA.register('br_canopy_frog', function (vol) {
      for (var i = 0; i < 5; i++) {
        this.later(i * 70, function () { this.tone({ type: 'square', freq: 2600, freqEnd: 2400, dur: 0.04, gain: 0.02 * vol }); });
      }
    });
    GA.register('br_canopy_snore', function (vol) {
      this.noise({ filter: 'lowpass', freq: 300, freqEnd: 500, dur: 1.2, gain: 0.04 * vol });
      this.later(1400, function () { this.noise({ filter: 'highpass', freq: 1500, freqEnd: 900, dur: 0.9, gain: 0.015 * vol }); });
    });
    GA.register('br_canopy_rumble', function (vol) {
      this.tone({ type: 'sine', freq: 48, freqEnd: 36, dur: 2.0, gain: 0.1 * vol });
      this.noise({ filter: 'lowpass', freq: 200, dur: 2.0, gain: 0.05 * vol });
    });
    GA.register('br_canopy_zip', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1800, freqEnd: 2600, dur: 1.4, gain: 0.03 * vol });
      this.later(1500, function () { this.tone({ type: 'triangle', freq: 700, freqEnd: 500, dur: 0.3, gain: 0.03 * vol }); });
    });
    GA.register('br_canopy_bats', function (vol) {
      for (var i = 0; i < 6; i++) {
        this.later(i * 60, function () { this.tone({ type: 'sine', freq: 3800 + Math.random() * 800, dur: 0.03, gain: 0.02 * vol }); });
      }
    });
    GA.register('br_canopy_birdsong', function (vol) {
      [2200, 2600, 2400, 3000].forEach(function (f, i) {
        this.later(i * 130, function () { this.tone({ type: 'sine', freq: f, freqEnd: f * 1.15, dur: 0.1, gain: 0.025 * vol }); });
      }, this);
    });
    GA.register('br_canopy_creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 180, freqEnd: 140, dur: 0.5, gain: 0.02 * vol });
      this.noise({ filter: 'bandpass', freq: 700, dur: 0.5, gain: 0.02 * vol });
    });
    GA.register('br_canopy_sign', function (vol) {
      this.tone({ type: 'triangle', freq: 220, freqEnd: 150, dur: 0.4, gain: 0.07 * vol });
      this.noise({ filter: 'lowpass', freq: 800, dur: 0.3, gain: 0.05 * vol });
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var child = Rigs.child, point = Rigs.point, hash = Rigs.hash, approach = Rigs.approach;
    var dist = function (a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); };
    var flat = function (a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); };
    var near = function (ctx, p, r) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return v && v.eye && dist(v.eye, p) < r;
    };
    var smooth = function (x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };
    var nearest = function (ctx, p, range) {
      var list = ctx.players ? ctx.players() : [];
      var best = null, bd = range;
      for (var i = 0; i < list.length; i++) {
        if (!list[i].pos) continue;
        var d = dist(list[i].pos, p);
        if (d < bd) { bd = d; best = list[i]; }
      }
      return best;
    };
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
    /* The canopy's people -- the fisherman in his dugout, the researchers
       at the station, on the zip line and in the hammock -- are the shared
       mannequins (static/js/game/mannequin.js, through RelayFolk in
       blackout_relay_rigs.js): nobody is drawn without them. */
    var folk = function () { return global.Mannequin && global.RelayFolk ? global.RelayFolk : null; };
    var person = function (pen, f, o) { var F = folk(); return F ? F.person(pen, f, o) : null; };
    var wrap = function (a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; };
    /* A paddle (or any pole) through two hands, run on past the lower one
       to a blade of ``blade`` length. */
    var paddle = function (pen, top, low, len, blade, s) {
      var d = [low[0] - top[0], low[1] - top[1], low[2] - top[2]];
      var l = Math.hypot(d[0], d[1], d[2]) || 1;
      d = [d[0] / l, d[1] / l, d[2] / l];
      var a = [top[0] - d[0] * 0.4 * s, top[1] - d[1] * 0.4 * s, top[2] - d[2] * 0.4 * s];
      var b = [a[0] + d[0] * len, a[1] + d[1] * len, a[2] + d[2] * len];
      pen.rod(a, b, 0.16 * s, '#8a6a3a');
      var yaw = Math.atan2(d[0], d[2]), pitch = Math.atan2(Math.hypot(d[0], d[2]), d[1]);
      var m = [b[0] - d[0] * blade / 2, b[1] - d[1] * blade / 2, b[2] - d[2] * blade / 2];
      pen.part({ p: m, r: Rigs.rot(pitch, yaw, 0), s: 1 }, 'box', [0, 0, 0], [0.7 * s, blade, 0.12 * s], '#8a6a3a');
    };
    // a bird by hand: body, head, bill, wings beating, a long tail
    var bird = function (pen, f, cols, flap, bill, tail) {
      pen.part(f, 'sph', [0, 0, 0], [0.9, 0.9, 1.8], cols[0]);
      pen.part(f, 'sph', [0, 0.3, 0.95], [0.75, 0.75, 0.75], cols[1] || cols[0]);
      pen.part(f, 'cone', [0, 0.25, 1.5], [0.32, bill || 0.7, 0.32], cols[3] || '#e8e0d0', { rx: Math.PI / 2 });
      pen.part(f, 'box', [0, -0.1, -1.0 - (tail || 1.2) / 2], [0.4, 0.1, tail || 1.2], cols[2] || cols[0]);
      for (var s = -1; s <= 1; s += 2) {
        var w = child(f, [s * 0.4, 0.15, 0], 0, 0, s * flap);
        pen.part(w, 'box', [s * 1.0, 0, 0], [2.0, 0.08, 0.8], cols[2] || cols[0]);
      }
    };

    // ------------------------------------------------------- water
    Rigs.register('canopy_waterfall', function (spec, ctx) {
      var W = spec.w || 20, D = spec.drop || 36;
      var me = { radius: 400, at: spec.p, kind: 'canopy_waterfall', heard: -10 };
      me.update = function (dt, t) {
        if (t - me.heard > 3 && near(ctx, spec.p, 110) && ctx.sound) { me.heard = t; ctx.sound('br_canopy_falls', spec.p, 1.2); }
      };
      me.draw = function (pen, t) {
        var top = spec.p, f = Rigs.frame(top, 0, 1);
        pen.part(f, 'cyl', [0, -0.4, -0.4], [1.6, W, 1.6], '#e8f8ff', { rz: Math.PI / 2, a: 0.75 });
        pen.part(f, 'box', [0, -D / 2, -0.6], [W, D, 1.0], '#cfeef0', { a: 0.5 });
        pen.part(f, 'box', [0, -D / 2, -1.2], [W * 0.8, D, 0.4], '#f4ffff', { a: 0.35 });
        for (var i = 0; i < 18; i++) {
          var x = -W / 2 + W * (i + 0.5) / 18 + Math.sin(i * 7.1) * 0.4;
          var ph = (t * (1.4 + hash(i) * 0.6) + hash(i * 3.3)) % 1;
          var y = -ph * D;
          var len = 4 + hash(i * 1.7) * 5;
          pen.part(f, 'box', [x, y - len / 2, -1.25], [0.5, len, 0.2], '#ffffff', { a: 0.7 });
        }
        var foot = -D;
        for (var k = 0; k < 10; k++) {
          var ph2 = (t * 0.7 + k / 10) % 1;
          var s = 3 + ph2 * 6;
          pen.part(f, 'sph', [(hash(k * 2.3) - 0.5) * W, foot + 0.5 + ph2 * 5, -3 - ph2 * 6], [s, s * 0.7, s], '#f4ffff', { a: (1 - ph2) * 0.4 });
        }
        pen.part(f, 'sph', [0, foot + 0.2, -3], [W * 1.1, 1.2, 8], '#ffffff', { a: 0.6 });
      };
      return me;
    });

    Rigs.register('canopy_river', function (spec) {
      var A = spec.area, isle = spec.isle_z || 44, arm = spec.arm || 30;
      var cz = (A[2] + A[3]) / 2;
      var me = { radius: 1e5, at: spec.p, kind: 'canopy_river' };
      me.draw = function (pen, t) {
        var L = A[3] - A[2];
        for (var i = 0; i < 40; i++) {
          var u = hash(i * 1.9) * 2 - 1;
          var z = A[3] - ((t * (2.2 + hash(i) * 1.2) + hash(i * 3.1) * L) % L);
          var rz = z - spec.p[2];
          var x = Math.abs(rz) < isle ? (u < 0 ? -1 : 1) * (13 + Math.abs(u) * (arm - 15)) : u * 17;
          var at = [spec.p[0] + x, spec.p[1] + 0.05, z];
          if (pen.away(at) > 160) continue;
          var foam = i % 3 === 0;
          pen.part(Rigs.frame(at, t * 0.3 + i, 1), foam ? 'sph' : 'box', [0, 0, 0], foam ? [1.4, 0.1, 1.0] : [0.9, 0.06, 0.5],
                   foam ? '#f4fff8' : LEAVES[i % LEAVES.length], foam ? { a: 0.6 } : null);
        }
        void cz;
      };
      return me;
    });

    Rigs.register('canopy_canoe', function (spec) {
      var z0 = spec.z0, z1 = spec.z1;
      var me = { radius: 1e5, at: spec.p, kind: 'canopy_canoe' };
      me.draw = function (pen, t) {
        var T = 140, u = (t % T) / T;
        var z = z0 + (z1 - z0) * u;
        var rz = z - spec.p[2];
        var x = Math.abs(rz) < 50 ? -21 + Math.sin(t * 0.3) * 1.5 : Math.sin(t * 0.13) * 8;
        var at = [spec.p[0] + x, spec.p[1] + 0.1, z];
        if (pen.away(at) > 260) return;
        var f = Rigs.frame(at, Math.PI + Math.sin(t * 0.4) * 0.12, 1);
        var bob = child(f, [0, Math.sin(t * 1.6) * 0.08, 0], Math.sin(t * 1.3) * 0.03, 0, Math.sin(t * 1.1) * 0.04);
        pen.part(bob, 'capsule', [0, 0.2, 0], [2.0, 9.0, 1.4], '#7a4a26', { rx: Math.PI / 2 });
        pen.part(bob, 'box', [0, 0.75, 0], [1.4, 0.1, 7.6], '#4a2a16');
        // the fisherman sat low in the hull in his straw hat, paddling a
        // stroke on one side and the next on the other: the blade in at the
        // front, drawn back past his hip, lifted out and swung forward
        var F = folk(), M = global.Mannequin;
        if (!F) return;
        var man = child(bob, [0, 0.8, -1.6], 0, 0, 0);
        var ph = t * 0.7, k = Math.floor(ph), u = ph - k, side = k % 2 ? 1 : -1;
        var pull = u < 0.7 ? u / 0.7 : 1 - (u - 0.7) / 0.3, lift = u < 0.7 ? 0 : Math.sin((u - 0.7) / 0.3 * Math.PI);
        var o = M.merge(M.idle(t, 3), { sit: 'ground', scale: 0.8, hat: F.HATS.straw, hatColour: '#d8c890', band: '#6a4a2a',
                                         lean: 0.12 + 0.12 * (1 - pull), twist: side * (0.25 - pull * 0.45), t: t });
        var lowHand = [side * 1.3, 1.05 + lift * 0.8, 1.3 - pull * 1.7];
        var upHand = [-side * 0.15, 3.3, 1.15 - pull * 0.6];
        o[side < 0 ? 'aimR' : 'aimL'] = F.trunk([lowHand[0] * 0.8, lowHand[1] * 0.8, lowHand[2] * 0.8], o);
        o[side < 0 ? 'aimL' : 'aimR'] = F.trunk([upHand[0] * 0.8, upHand[1] * 0.8, upHand[2] * 0.8], o);
        var fr = person(pen, man, o);
        if (fr) {
          var lo = side < 0 ? fr.hand.r.p : fr.hand.l.p, hi = side < 0 ? fr.hand.l.p : fr.hand.r.p;
          paddle(pen, hi, lo, 4.4, 1.1, 0.8);
        }
      };
      return me;
    });

    Rigs.register('canopy_fish', function (spec, ctx) {
      var me = { radius: 120, at: spec.p, kind: 'canopy_fish', last: -1 };
      me.update = function (dt, t) {
        var slot = Math.floor(t / 7);
        if (slot !== me.last) { me.last = slot; if (near(ctx, spec.p, 50) && ctx.sound) ctx.sound('br_canopy_splash', spec.p, 0.7); }
      };
      me.draw = function (pen, t) {
        var slot = Math.floor(t / 7), k = (t - slot * 7) / 1.1;
        if (k > 1) return;
        var dz = (hash(slot) - 0.5) * 40, dx = (hash(slot * 2.1) - 0.5) * 10;
        var at = [spec.p[0] + dx, spec.p[1] + Math.sin(k * Math.PI) * 3.2, spec.p[2] + dz + (k - 0.5) * 4];
        var f = child(Rigs.frame(at, 0, 1), [0, 0, 0], -Math.cos(k * Math.PI) * 1.1, 0, 0);
        pen.part(f, 'sph', [0, 0, 0], [0.7, 0.9, 2.2], '#c8b070');
        pen.part(f, 'box', [0, 0, -1.3], [0.08, 0.8, 0.7], '#a89050');
        if (k < 0.15 || k > 0.85) {
          pen.part(Rigs.frame([at[0], spec.p[1] + 0.1, at[2]], 0, 1), 'sph', [0, 0, 0], [2.4, 0.5, 2.4], '#f4fff8', { a: 0.6 });
        }
      };
      return me;
    });

    // ------------------------------------------------------- the station
    Rigs.register('canopy_station', function (spec, ctx) {
      var me = { radius: 160, at: spec.p, kind: 'canopy_station', look: 0 };
      me.update = function (dt, t) {
        var c = carrier(ctx, spec.p, 220);
        var want = c ? Math.atan2(c[0] - spec.p[0], c[2] - (spec.p[2] + 16)) : Math.sin(t * 0.2) * 1.4;
        me.look = Rigs.approachAngle(me.look, want, 0.8, dt);
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1);
        // the anemometer and the vane, east; the radio mast, west
        var an = child(f, [15.5, 0, 14], 0, 0, 0);
        pen.part(an, 'box', [0, 4, 0], [0.3, 8, 0.3], '#8a8f96', { m: 'metal' });
        var cups = child(an, [0, 8.2, 0], 0, t * 5, 0);
        for (var k = 0; k < 3; k++) {
          var arm = child(cups, [0, 0, 0], 0, k * TAU / 3, 0);
          pen.part(arm, 'box', [0.8, 0, 0], [1.6, 0.1, 0.1], '#c8ccd2', { m: 'metal' });
          pen.part(arm, 'hemi', [1.6, 0, 0], [0.6, 0.5, 0.6], '#e8ecf0', { rz: Math.PI / 2 });
        }
        var vane = child(an, [0, 6.4, 0], 0, Math.sin(t * 0.3) * 0.6 + 0.8, 0);
        pen.part(vane, 'box', [0, 0, 0.6], [0.05, 0.6, 1.8], '#c8a040', { m: 'metal' });
        pen.part(vane, 'cone', [0, 0, -0.5], [0.3, 0.6, 0.3], '#c8a040', { rx: -Math.PI / 2, m: 'metal' });
        var mast = child(f, [-15.5, 0, 14], 0, 0, 0);
        pen.part(mast, 'box', [0, 6, 0], [0.4, 12, 0.4], '#8a8f96', { m: 'metal' });
        for (var y = 2; y < 12; y += 3) pen.part(mast, 'box', [0, y, 0], [1.6, 0.1, 0.1], '#8a8f96', { m: 'metal' });
        var blink = (t % 1.5) < 0.3;
        pen.part(mast, 'sph', [0, 12.3, 0], [0.6, 0.6, 0.6], blink ? '#ff3a2a' : '#5a1410', blink ? { m: 'neon' } : null);
        // the researcher with binoculars at the rail, a table with charts
        var F = folk(), M = global.Mannequin;
        if (F) {
          // binoculars up on the forest (on the carrier, when there is
          // one); down now and then for a look at the charts
          var at = point(f, [0, 0, 16.2]);
          var man = Rigs.frame(at, me.look, 1);
          var up = F.smooth(Math.sin(t * 0.23) * 3 + 2);
          var chart = point(f, [6, 0, 17]);
          var toChart = Math.max(-1.3, Math.min(1.3, wrap(Math.atan2(chart[0] - at[0], chart[2] - at[2]) - me.look)));
          var o = M.merge(M.idle(t, 9), { hat: F.HATS.pith, hatColour: '#c8b48a', kit: ['satchel'], t: t });
          o.aimL = [0.18 + (1 - up) * 1.0, 2.78 - (1 - up) * 2.2, 1.3 - (1 - up) * 0.4];
          o.aimR = [-0.18 - (1 - up) * 1.0, 2.78 - (1 - up) * 2.2, 1.3 - (1 - up) * 0.4];
          o.hold = 'binoculars';
          o.tip = -up * 0.1;
          o.nod = up > 0.5 ? -0.05 : 0.3;
          o.turn = up > 0.5 ? 0 : toChart;
          person(pen, man, o);
        }
        pen.part(f, 'box', [6, 1.6, 17], [3.0, 0.2, 2.0], '#7a5a36');
        pen.part(f, 'box', [6, 0.8, 17], [0.3, 1.6, 0.3], '#4a3e2a');
        pen.part(f, 'box', [6, 1.72, 17], [2.4, 0.04, 1.6], '#f2ead8');
      };
      return me;
    });

    Rigs.register('canopy_zipline', function (spec, ctx) {
      var a = spec.p, b = spec.b_p;
      var me = { radius: 200, at: a, kind: 'canopy_zipline', heard: -10 };
      var T = 46;
      me.update = function (dt, t) {
        var k = t % T;
        if (k < 0.3 && t - me.heard > 10 && near(ctx, a, 90) && ctx.sound) { me.heard = t; ctx.sound('br_canopy_zip', a, 1.0); }
      };
      me.draw = function (pen, t) {
        pen.rod(a, b, 0.12, '#3a3a3a');
        pen.part(Rigs.frame([a[0], a[1] - 3, a[2]], 0, 1), 'box', [0, 0, 0], [0.5, 6, 0.5], '#4a3e2a');
        pen.part(Rigs.frame([b[0], b[1] - 3.5, b[2]], 0, 1), 'box', [0, 0, 0], [0.5, 7, 0.5], '#4a3e2a');
        var k = t % T, u;
        if (k < 5) u = smooth(k / 5);
        else if (k < 23) u = 1;
        else if (k < 30) u = 1 - smooth((k - 23) / 7);
        else u = 0;
        var at = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - 0.4, a[2] + (b[2] - a[2]) * u];
        var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
        var sway = (k < 5 || (k > 23 && k < 30)) ? Math.sin(t * 6) * 0.15 : 0;
        // the trolley on the cable, a short strap down to the bar
        var hang = child(Rigs.frame(at, yaw, 1), [0, 0, 0], sway, 0, 0);
        pen.part(hang, 'cyl', [0, 0, 0], [0.6, 0.6, 0.6], '#8a8f96', { rz: Math.PI / 2, m: 'metal' });
        var bar = point(hang, [0, -0.45, 0]);
        pen.rod(at, bar, 0.1, '#3a3a3a');
        pen.part(child(hang, [0, -0.45, 0], 0, 0, 0), 'box', [0, 0, 0], [1.3, 0.14, 0.14], '#3a3a3a');
        var F = folk(), M = global.Mannequin;
        if (!F) return;
        /* The researcher, in a helmet: stood on the deck at either end with
           the bar in both hands, and out on the line hung from it at arm's
           length, knees tucked up and swinging. */
        var lift = smooth(Math.min(u, 1 - u) / 0.06);
        var dir = [Math.sin(yaw), 0, Math.cos(yaw)];
        var top = u < 0.5;
        var stand = top ? [a[0] - dir[0] * 1.1, a[1] - 6, a[2] - dir[2] * 1.1] : [b[0] - dir[0] * 0.3, b[1] - 7, b[2] - dir[2] * 0.3];
        var hung = point(hang, [0, -0.45 - 5.88, 0]);
        var feet = [stand[0] + (hung[0] - stand[0]) * lift, stand[1] + (hung[1] - stand[1]) * lift,
                    stand[2] + (hung[2] - stand[2]) * lift];
        var man = child(Rigs.frame(feet, yaw, 1), [0, 0, 0], sway * lift, 0, 0);
        var o = M.merge(M.idle(t, 4), { hat: F.HATS.helmet, hatColour: '#ff6a2a', kit: [{ k: 'vest', c: '#f2a83a' }], t: t,
                                         ll: -1.1 * lift, rl: -0.9 * lift, lk: 1.2 * lift, rk: 1.0 * lift,
                                         nod: -0.15 * lift });
        var grip = F.inFrame(man, bar);
        o.aimL = F.trunk([grip[0] + 0.45, grip[1], grip[2]], o);
        o.aimR = F.trunk([grip[0] - 0.45, grip[1], grip[2]], o);
        person(pen, man, o);
      };
      return me;
    });

    // ------------------------------------------------------- creatures
    Rigs.register('canopy_jaguar', function (spec, ctx) {
      var A = spec.a_p, B = spec.b_p;
      var me = { radius: 260, at: spec.p, kind: 'canopy_jaguar', u: 0.5, dir: 1, look: 0, watch: 0, growled: -100 };
      var heading = Math.atan2(B[0] - A[0], B[2] - A[2]);
      me.update = function (dt, t) {
        var here = [A[0] + (B[0] - A[0]) * me.u, A[1] + (B[1] - A[1]) * me.u, A[2] + (B[2] - A[2]) * me.u];
        var c = carrier(ctx, here, 160);
        me.watch = approach(me.watch, c ? 1 : 0, 2, dt);
        if (c) {
          var want = Math.atan2(c[0] - here[0], c[2] - here[2]) - (me.dir > 0 ? heading : heading + Math.PI);
          while (want > Math.PI) want -= TAU;
          while (want < -Math.PI) want += TAU;
          me.look = approach(me.look, Math.max(-1.3, Math.min(1.3, want)), 2, dt);
          if (t - me.growled > 12 && ctx.sound) { me.growled = t; ctx.sound('br_canopy_growl', here, 1.4); }
        } else {
          me.look = approach(me.look, Math.sin(t * 0.4) * 0.3, 1, dt);
          me.u += me.dir * dt * 0.05;
          if (me.u > 1) { me.u = 1; me.dir = -1; }
          if (me.u < 0) { me.u = 0; me.dir = 1; }
        }
      };
      me.draw = function (pen, t) {
        var at = [A[0] + (B[0] - A[0]) * me.u, A[1] + (B[1] - A[1]) * me.u, A[2] + (B[2] - A[2]) * me.u];
        var f = Rigs.frame(at, me.dir > 0 ? heading : heading + Math.PI, 1);
        var walking = me.watch < 0.5;
        var gait = walking ? t * 5 : 0;
        var crouch = me.watch * 0.4;
        var body = child(f, [0, 1.9 - crouch, 0], 0, 0, 0);
        pen.part(body, 'rbox', [0, 0, 0], [1.7, 1.5, 4.6], '#e0a63a');
        pen.part(body, 'rbox', [0, -0.45, 0], [1.5, 0.6, 4.2], '#f2e0b8');
        for (var r = 0; r < 9; r++) {
          pen.part(body, 'sph', [(hash(r) - 0.5) * 1.5, 0.55 + hash(r * 2) * 0.2, -2 + r * 0.5], [0.45, 0.12, 0.45], '#3a2a1a');
        }
        for (var l = 0; l < 4; l++) {
          var lx = l % 2 ? 0.6 : -0.6, lz = l < 2 ? 1.6 : -1.6;
          var swing = Math.sin(gait + (l === 0 || l === 3 ? 0 : Math.PI)) * 0.5;
          pen.part(child(body, [lx, -0.5, lz], swing, 0, 0), 'box', [0, -0.75, 0], [0.45, 1.5, 0.45], '#d8983a');
        }
        var head = child(body, [0, 0.55 + me.watch * 0.2, 2.6], 0, me.look, 0);
        pen.part(head, 'rhead', [0, 0, 0.3], [1.4, 1.2, 1.4], '#e0a63a');
        pen.part(head, 'box', [0, -0.25, 0.95], [0.8, 0.5, 0.5], '#f2e0b8');
        for (var s = -1; s <= 1; s += 2) {
          pen.part(head, 'cone', [s * 0.45, 0.7, 0.1], [0.4, 0.4, 0.3], '#c8882a');
          pen.part(head, 'sph', [s * 0.32, 0.2, 0.95], [0.22, 0.2, 0.1], me.watch > 0.5 ? '#ffe83a' : '#c8b02a', me.watch > 0.5 ? { m: 'neon' } : null);
        }
        var lash = me.watch > 0.5 ? Math.sin(t * 7) * 0.7 : Math.sin(t * 1.5) * 0.3;
        var tail = child(body, [0, 0.2, -2.3], -0.3, lash * 0.6, 0);
        for (var k = 0; k < 5; k++) {
          pen.part(tail, 'box', [0, -k * 0.12, -0.5 - k * 0.6], [0.3, 0.3, 0.65], k > 2 ? '#3a2a1a' : '#e0a63a');
        }
      };
      return me;
    });

    Rigs.register('canopy_macaws', function (spec, ctx) {
      var F = global.Fauna;
      if (F && F.Flock) {
        var flock = F.Flock(spec, ctx, { kind: 'parrot', n: spec.n || 4, mode: 'soar', r: spec.r || 100, alt: 10 });
        if (flock) return flock;
      }
      var R = spec.r || 100, n = spec.n || 4;
      var me = { radius: R + 80, at: spec.p, kind: 'canopy_macaws' };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var a = t * 0.12 + i * 0.5;
          var p = [spec.p[0] + Math.sin(a) * R * 0.6, spec.p[1] + Math.sin(a * 2.1) * 4, spec.p[2] + Math.cos(a) * R];
          var f = Rigs.frame(p, a + Math.PI / 2, 1.4);
          bird(pen, f, i % 2 ? ['#2a9ad8', '#f2c83a', '#1a5aa8', '#2a2a2a'] : ['#d8282a', '#e83a2a', '#2a6ad8', '#e8e0d0'],
               Math.sin(t * 6 + i) * 0.6, 0.8, 2.4);
        }
      };
      return me;
    });

    Rigs.register('canopy_monkeys', function (spec, ctx) {
      var x0 = spec.x0, x1 = spec.x1, n = spec.n || 3;
      var span = Math.abs(x1 - x0), dir = x1 > x0 ? 1 : -1;
      var me = { radius: span / 2 + 80, at: [(x0 + x1) / 2, spec.p[1], spec.p[2]], kind: 'canopy_monkeys', howled: -100 };
      me.event = function (kind) {
        if (kind === 'flag_take' && ctx.sound) { me.howled = Rigs.clock(); ctx.sound('br_canopy_howl', me.at, 1.4); }
      };
      me.update = function (dt, t) {
        if (t - me.howled > 25 && near(ctx, me.at, 70) && ctx.sound) { me.howled = t; ctx.sound('br_canopy_howl', me.at, 1.0); }
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var L = span * 2;
          var s = ((t * 3.5 + i * 22) % L + L) % L;
          var going = s < span, u = going ? s / span : 2 - s / span;
          var x = x0 + dir * span * u;
          var swingPh = (s / 9) % 1;
          var y = spec.p[1] - Math.sin(swingPh * Math.PI) * 4;
          var at = [x, y, spec.p[2] + (i - 1) * 6];
          if (pen.away(at) > 200) continue;
          var f = Rigs.frame(at, (going ? dir : -dir) > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
          var reach = Math.sin(swingPh * TAU);
          pen.rod([at[0], y + 9, at[2]], [at[0] + reach * 1.2, y + 2.6, at[2]], 0.15, '#4a6a2a');
          var body = child(f, [0, 0, 0], 0.2 + reach * 0.3, 0, 0);
          pen.part(body, 'sph', [0, 0.4, 0], [1.4, 2.0, 1.2], '#3a2418');
          pen.part(body, 'sph', [0, 1.8, 0.2], [1.0, 1.0, 1.0], '#2a1a10');
          pen.part(body, 'sph', [0, 1.7, 0.65], [0.5, 0.4, 0.3], '#4a3424');
          pen.part(child(body, [0.4, 1.4, 0], 0, 0, 2.6 + reach * 0.3), 'box', [0, -1.0, 0], [0.3, 2.0, 0.3], '#3a2418');
          pen.part(child(body, [-0.4, 1.4, 0], 0, 0, -0.4), 'box', [0, -0.8, 0], [0.3, 1.6, 0.3], '#3a2418');
          pen.part(child(body, [0, -0.4, -0.4], -0.8 + Math.sin(t * 2 + i) * 0.3, 0, 0), 'box', [0, -1.2, 0], [0.22, 2.4, 0.22], '#3a2418');
        }
      };
      return me;
    });

    Rigs.register('canopy_toucan', function (spec, ctx) {
      var me = { radius: 90, at: spec.p, kind: 'canopy_toucan', hop: -100, look: 0 };
      me.update = function (dt, t) {
        var who = nearest(ctx, spec.p, 30);
        me.look = approach(me.look, who ? Math.sin(t * 2) * 0.8 : Math.sin(t * 0.7) * 0.5, 2, dt);
        if ((t % 13) < dt * 1.5) me.hop = t;
      };
      me.draw = function (pen, t) {
        var yaw = spec.yaw || 0;
        var f = Rigs.frame(spec.p, yaw, 1);
        pen.part(f, 'box', [0, -0.3, 1.0], [0.5, 0.5, 6.0], '#4a3e2a');
        var age = t - me.hop;
        var hy = age < 0.4 ? Math.sin(age / 0.4 * Math.PI) * 0.8 : 0;
        var b = child(f, [0, 0.9 + hy, 1.4], 0.25, me.look, 0, 1.2);
        pen.part(b, 'sph', [0, 0, 0], [0.9, 1.2, 1.0], '#1a1a1e');
        pen.part(b, 'sph', [0, 0.2, 0.42], [0.6, 0.6, 0.2], '#f2e8a8');
        pen.part(b, 'sph', [0, 0.65, 0.2], [0.65, 0.6, 0.65], '#1a1a1e');
        var clack = Math.sin(t * 9) > 0.95 ? 0.15 : 0;
        pen.part(child(b, [0, 0.65, 0.5], -clack, 0, 0), 'sph', [0, 0, 0.9], [0.4, 0.45, 1.6], '#ff9a2a');
        pen.part(b, 'sph', [0, 0.5, 1.3], [0.36, 0.3, 1.0], '#3a7a2a');
        pen.part(b, 'box', [0, -0.5, -0.8], [0.4, 0.15, 1.0], '#1a1a1e');
      };
      return me;
    });

    Rigs.register('canopy_sloth', function (spec) {
      var me = { radius: 90, at: spec.p, kind: 'canopy_sloth' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0.3, 1);
        pen.part(f, 'box', [0, 0.4, 2], [0.7, 0.7, 10], '#4a3e2a');
        var creep = Math.sin(t * 0.05) * 1.2;
        var body = child(f, [0, -1.6, creep], 0, 0, Math.sin(t * 0.2) * 0.05);
        pen.part(body, 'sph', [0, 0, 0], [1.6, 1.4, 2.8], '#8a7a5a');
        var head = child(body, [0, -0.2, 1.6], 0, Math.sin(t * 0.08) * 0.5, 0);
        pen.part(head, 'sph', [0, 0, 0], [1.1, 1.0, 1.0], '#a89a78');
        pen.part(head, 'box', [0, 0, 0.5], [0.9, 0.3, 0.05], '#3a2a1a');
        for (var l = 0; l < 4; l++) {
          var lz = l < 2 ? 0.9 : -0.9, lx = l % 2 ? 0.5 : -0.5;
          var reach = l === 0 ? Math.max(0, Math.sin(t * 0.15)) * 0.4 : 0;
          pen.rod(point(body, [lx, 0.3, lz]), point(f, [lx * 0.6, 0.1, creep + lz * 1.2 + reach]), 0.35, '#7a6a4a');
        }
      };
      return me;
    });

    Rigs.register('canopy_morphos', function (spec) {
      var R = spec.r || 20, n = spec.n || 4;
      var me = { radius: R + 60, at: spec.p, kind: 'canopy_morphos' };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var tt = t * 0.25 + i * 3.1;
          var at = [spec.p[0] + Math.sin(tt * 1.3 + i) * R, spec.p[1] + 1.5 + Math.sin(tt * 2.7) * 1.5, spec.p[2] + Math.cos(tt * 0.9 + i * 2) * R];
          if (pen.away(at) > 90) continue;
          var f = Rigs.frame(at, tt * 2, 1);
          var flap = Math.sin(t * 14 + i) * 0.9;
          pen.part(f, 'box', [0, 0, 0], [0.15, 0.15, 0.7], '#1a1a1e');
          for (var s = -1; s <= 1; s += 2) {
            var w = child(f, [s * 0.05, 0, 0], 0, 0, s * flap);
            pen.part(w, 'box', [s * 0.6, 0, 0.1], [1.2, 0.04, 1.0], '#3a8aff', { m: 'neon', a: 0.95 });
            pen.part(w, 'box', [s * 0.65, -0.01, 0.1], [1.25, 0.03, 1.05], '#1a1a3a');
          }
        }
      };
      return me;
    });

    Rigs.register('canopy_frogs', function (spec, ctx) {
      var n = spec.n || 2;
      var me = { radius: 50, at: spec.p, kind: 'canopy_frogs', heard: -10 };
      me.update = function (dt, t) {
        if (t - me.heard > 6 && near(ctx, spec.p, 22) && ctx.sound) { me.heard = t; ctx.sound('br_canopy_frog', spec.p, 0.8); }
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var slot = Math.floor(t / 5 + i * 0.37), k = (t / 5 + i * 0.37) - slot;
          var x = (hash(slot + i * 7) - 0.5) * 8, x2 = (hash(slot + 1 + i * 7) - 0.5) * 8;
          var hopping = k > 0.85;
          var u = hopping ? (k - 0.85) / 0.15 : 0;
          var at = [spec.p[0] + x + (x2 - x) * u, spec.p[1] + Math.sin(u * Math.PI) * 0.8, spec.p[2] + (i - (n - 1) / 2) * 0.6];
          var f = Rigs.frame(at, x2 > x ? Math.PI / 2 : -Math.PI / 2, 1);
          var col = ['#2a6aff', '#ffd23a', '#e83a2a'][i % 3];
          pen.part(f, 'sph', [0, 0.2, 0], [0.5, 0.35, 0.6], col);
          pen.part(f, 'sph', [0, 0.3, 0.3], [0.42, 0.3, 0.35], col);
          pen.part(f, 'sph', [0, 0.12, 0.25], [0.3, 0.14 + Math.max(0, Math.sin(t * 9 + i)) * 0.1, 0.3], '#f2f2e8');
          for (var s = -1; s <= 1; s += 2) pen.part(f, 'sph', [s * 0.15, 0.42, 0.35], [0.12, 0.12, 0.12], '#1a1a1e');
        }
      };
      return me;
    });

    // ------------------------------------------------------- the forest
    Rigs.register('canopy_mist', function (spec) {
      var n = spec.n || 8, R = spec.r || 100;
      var me = { radius: R + 100, at: spec.p, kind: 'canopy_mist' };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var x = spec.p[0] + ((((hash(i) * 2 - 1) * R + t * 1.1) % (2 * R)) + 2 * R) % (2 * R) - R;
          var p = [x, spec.p[1] + hash(i * 1.3) * 1.6, spec.p[2] + (hash(i * 2.7) - 0.5) * R * 2.4];
          pen.part(Rigs.frame(p, 0, 1), 'sph', [0, 0, 0], [30 + hash(i) * 26, 4 + hash(i * 5) * 2, 20 + hash(i * 3) * 16], '#f4f2ea', { a: 0.13 });
        }
      };
      return me;
    });

    Rigs.register('canopy_sunbeams', function (spec) {
      var n = spec.n || 8, HX = spec.hx || 200, HZ = spec.hz || 160;
      var me = { radius: 1e5, at: spec.p, kind: 'canopy_sunbeams' };
      var list = [];
      for (var i = 0; i < n; i++) list.push({ x: (hash(i * 1.3) * 2 - 1) * HX, z: (hash(i * 2.9) * 2 - 1) * HZ, w: 5 + hash(i * 4.1) * 6 });
      me.draw = function (pen, t) {
        for (var i = 0; i < list.length; i++) {
          var s = list[i];
          var top = [spec.p[0] + s.x, spec.p[1] - 20, spec.p[2] + s.z];
          var foot = [top[0] - 26, 0, top[2] + 30];
          var a = 0.07 + 0.035 * Math.sin(t * 0.25 + i * 1.7);
          pen.rod(top, foot, s.w, '#ffe2a0', { a: a, m: 'neon' }, 'box');
          if (!pen.near || pen.away(foot) > 120) continue;
          for (var k = 0; k < 8; k++) {
            var u = (hash(k + i * 11) + t * 0.008 * (1 + hash(k))) % 1;
            var p = [top[0] + (foot[0] - top[0]) * u + Math.sin(t * 0.6 + k) * 1.2, top[1] + (foot[1] - top[1]) * u,
                     top[2] + (foot[2] - top[2]) * u + Math.cos(t * 0.5 + k) * 1.2];
            pen.part(Rigs.frame(p, 0, 1), 'sph', [0, 0, 0], [0.22, 0.22, 0.22], '#fff2c8', { m: 'neon', a: 0.7 });
          }
        }
      };
      return me;
    });

    Rigs.register('canopy_lianas', function (spec) {
      var xs = spec.xs || [spec.p[0]], zs = spec.zs || [0], seed = spec.seed || 0;
      var me = { radius: 200, at: spec.p, kind: 'canopy_lianas' };
      me.draw = function (pen, t) {
        for (var i = 0; i < xs.length; i++) {
          var top = [xs[i], spec.p[1], spec.p[2] + (zs[i % zs.length] || 0)];
          if (pen.away(top) > 160) continue;
          var prev = top;
          for (var k = 1; k <= 6; k++) {
            var sw = Math.sin(t * 0.8 + i * 1.3 + seed) * k * 0.35;
            var p = [top[0] + sw, top[1] - k * 2.8, top[2] + Math.cos(t * 0.6 + i) * k * 0.2];
            pen.rod(prev, p, 0.3, '#4a6a2a');
            if (k % 2 === 0) pen.part(Rigs.frame(p, k + i, 1), 'leaf', [0, 0, 0], [0.8, 1.6, 0.1], '#3a8a3a', { rx: 0.5 });
            prev = p;
          }
        }
      };
      return me;
    });

    Rigs.register('canopy_leaves', function (spec) {
      var n = spec.n || 20, R = spec.r || 100;
      var me = { radius: 1e5, at: spec.p, kind: 'canopy_leaves' };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var per = 22 + hash(i) * 10, k = ((t + hash(i * 3) * per) % per) / per;
          var x = spec.p[0] + (hash(i * 2.3) * 2 - 1) * R * 2.2 + Math.sin(t * 0.9 + i) * 3;
          var z = spec.p[2] + (hash(i * 4.1) * 2 - 1) * R * 1.6 + Math.cos(t * 0.7 + i) * 3;
          var at = [x, spec.p[1] * (1 - k), z];
          if (pen.away(at) > 120) continue;
          pen.part(Rigs.frame(at, t * 2 + i, 1), 'leaf', [0, 0, 0], [0.7, 1.2, 0.05], LEAVES[i % LEAVES.length],
                   { rx: Math.sin(t * 3 + i) * 1.2 });
        }
      };
      return me;
    });

    // ------------------------------------------------------- easter eggs
    Rigs.register('canopy_head', function (spec, ctx) {
      var me = { radius: 120, at: spec.p, kind: 'canopy_head', glow: 0, rumbled: -100, flash: -100 };
      me.event = function (kind) { if (kind === 'flag_capture') me.flash = Rigs.clock(); };
      me.update = function (dt, t) {
        var who = nearest(ctx, spec.p, 14);
        me.glow = approach(me.glow, who ? 1 : 0, who ? 0.6 : 1.5, dt);
        if (who && me.glow > 0.8 && t - me.rumbled > 20 && ctx.sound) { me.rumbled = t; ctx.sound('br_canopy_rumble', spec.p, 1.4); }
      };
      me.draw = function (pen, t) {
        var g = Math.max(me.glow, t - me.flash < 2 ? 1 - (t - me.flash) / 2 : 0);
        if (g < 0.02) return;
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        for (var s = -1; s <= 1; s += 2) {
          pen.part(f, 'sph', [s * 2.2, -0.4, 0.15], [1.4, 0.8, 0.2], '#7af0c8', { m: 'neon', a: g });
          pen.part(f, 'sph', [s * 2.2, -0.4, 0.4], [3.0, 2.0, 0.6], '#7af0c8', { m: 'neon', a: g * 0.2 });
        }
        for (var k = 0; k < 5; k++) {
          var ph = (t * 0.4 + k / 5) % 1;
          pen.part(f, 'sph', [(hash(k) - 0.5) * 6, -2 + ph * 6, 1.5 + ph * 2], [0.3, 0.3, 0.3], '#a8ffe0', { m: 'neon', a: g * (1 - ph) });
        }
      };
      return me;
    });

    Rigs.register('canopy_hammock', function (spec, ctx) {
      var me = { radius: 90, at: spec.p, kind: 'canopy_hammock', woke: -100, snored: -10 };
      me.event = function (kind) { if (kind === 'flag_capture') me.woke = Rigs.clock(); };
      me.update = function (dt, t) {
        if (t - me.snored > 5 && t - me.woke > 6 && near(ctx, spec.p, 22) && ctx.sound) { me.snored = t; ctx.sound('br_canopy_snore', spec.p, 0.8); }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        var swing = Math.sin(t * 0.7) * 0.12;
        var awake = t - me.woke < 6;
        var ends = [point(f, [-8, 4.6, 0]), point(f, [8, 4.6, 0])];
        var prev = ends[0];
        for (var k = 1; k <= 8; k++) {
          var u = k / 8, sag = Math.sin(u * Math.PI) * 2.4;
          var p = point(f, [-8 + 16 * u, 4.6 - sag, Math.sin(u * Math.PI) * swing * 6]);
          pen.rod(prev, p, k === 1 || k === 8 ? 0.15 : 1.6, k === 1 || k === 8 ? '#c8b48a' : '#e86a3a');
          prev = p;
        }
        var mid = point(f, [0, 2.6, swing * 6]);
        var F = folk(), M = global.Mannequin;
        if (!F) return;
        /* Asleep in it, sunk in the cloth, hat on, hands folded on the
           chest, breathing slow; at a capture, bolt upright and looking
           round for whatever that was, then back down by degrees. */
        var age = t - me.woke;
        var up = awake ? F.smooth(Math.min(age * 4, (6 - age) / 2.5)) : 0;
        var hip = point(f, [0.8, 2.3, swing * 6]);
        var man = Rigs.frame(hip, (spec.yaw || 0) + Math.PI / 2, 1);
        var breath = Math.sin(t * 0.9) * 0.03;
        var o = { sit: 'ground', seat: 0, scale: 0.85, lean: -1.25 * (1 - up) - 0.08 * up + breath,
                  ll: -0.18 * (1 - up), rl: -0.12 * (1 - up), nod: 0.3 * (1 - up) - 0.1 * up,
                  turn: up * Math.sin(t * 2.6) * 0.9, hat: F.HATS.pith, hatColour: '#c8b48a', t: t };
        if (up < 0.5) {
          o.aimL = [0.35, 1.2, 0.8];
          o.aimR = [-0.4, 1.0, 0.85];
        } else {
          o.la = -0.6; o.lx = 0.5; o.ra = -0.6; o.rx = 0.5;
        }
        var fr = person(pen, man, o);
        var head = fr ? point(fr.top, [0, 0.4, 0]) : [mid[0], mid[1] + 3, mid[2]];
        if (!awake) {
          for (var z = 0; z < 3; z++) {
            var ph = (t * 0.5 + z / 3) % 1;
            pen.part(Rigs.frame([head[0] + ph * 1.5, head[1] + 0.6 + ph * 3, head[2]], 0, 0.5 + ph * 0.5), 'box', [0, 0, 0], [1.0, 0.2, 0.1], '#f2f2f2', { a: 1 - ph });
          }
        } else {
          pen.part(Rigs.frame([head[0], head[1] + 1.2, head[2]], 0, 1), 'sph', [0, 0, 0], [0.8, 0.8, 0.2], '#ffd23a', { m: 'neon' });
        }
      };
      return me;
    });

    Rigs.register('canopy_lodge', function (spec, ctx) {
      var team = spec.team || 'red';
      var me = { radius: 140, at: spec.p, kind: 'canopy_lodge', alarm: 0, squawked: -100 };
      var cols = team === 'red' ? ['#d8282a', '#e83a2a', '#2a6ad8', '#e8e0d0'] : ['#2a9ad8', '#f2c83a', '#1a5aa8', '#2a2a2a'];
      me.update = function (dt, t) {
        var mine = ctx.flagSpots ? ctx.flagSpots().filter(function (f) { return f.team === team; })[0] : null;
        var gone = mine && mine.state !== 'home';
        if (gone && me.alarm < 0.5 && t - me.squawked > 4 && ctx.sound) { me.squawked = t; ctx.sound('br_canopy_macaw', spec.p, 1.4); }
        me.alarm = approach(me.alarm, gone ? 1 : 0, 2, dt);
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < 2; i++) {
          var lift = me.alarm > 0.5 ? 2 + Math.sin(t * 3 + i) * 1.5 : 0;
          var at = [spec.p[0] + (i ? 4 : -4), spec.p[1] + 17.2 + lift, spec.p[2] + Math.sin(t * 0.2 + i) * 0.5];
          var f = Rigs.frame(at, i ? 0.6 : -2.4, 1.2);
          var flap = me.alarm > 0.5 ? Math.sin(t * 12 + i) * 0.9 : (Math.sin(t * 0.5 + i * 2) > 0.97 ? 0.8 : -0.2);
          bird(pen, child(f, [0, 0, 0], -0.5, 0, 0), cols, flap, 0.7, 2.2);
        }
        for (var l = 0; l < 6; l++) {
          var a = l * TAU / 6;
          var lp = [spec.p[0] + Math.cos(a) * 21, spec.p[1] + 11.8, spec.p[2] + Math.sin(a) * 15];
          var fl = 0.8 + 0.2 * Math.sin(t * 9 + l * 2.3);
          pen.part(Rigs.frame(lp, 0, 1), 'sph', [0, 0, 0], [0.9 * fl, 1.1 * fl, 0.9 * fl], '#ffcf70', { m: 'neon', a: 0.95 });
        }
      };
      return me;
    });

    // ------------------------------------------------------- the cave
    Rigs.register('canopy_glow', function (spec) {
      var x0 = spec.x0, x1 = spec.x1, span = Math.abs(x1 - x0), dir = x1 > x0 ? 1 : -1;
      var me = { radius: span / 2 + 40, at: [(x0 + x1) / 2, spec.p[1], spec.p[2]], kind: 'canopy_glow' };
      me.draw = function (pen, t) {
        for (var i = 0; i < 40; i++) {
          var x = x0 + dir * span * hash(i * 1.7);
          var at = [x, spec.p[1] + 8.6, spec.p[2] + (hash(i * 3.3) - 0.5) * 7];
          if (pen.away(at) > 70) continue;
          var tw = 0.4 + 0.6 * Math.max(0, Math.sin(t * (0.8 + hash(i) * 0.6) + i));
          pen.part(Rigs.frame(at, 0, 1), 'sph', [0, 0, 0], [0.25, 0.25, 0.25], '#9affe8', { m: 'neon', a: tw });
          if (i % 4 === 0) pen.rod(at, [at[0], at[1] - 1.5 - hash(i) * 2, at[2]], 0.04, '#9affe8', { m: 'neon', a: tw * 0.6 });
        }
        for (var k = 0; k < 8; k++) {
          var px = x0 + dir * span * (k + 0.5) / 8;
          var pulse = 0.35 + 0.25 * Math.sin(t * 1.2 + k);
          pen.part(Rigs.frame([px, spec.p[1] + 0.05, spec.p[2]], 0, 1), 'sph', [0, 0, 0], [6, 0.1, 4], '#3affb0', { m: 'neon', a: pulse * 0.25 });
        }
      };
      return me;
    });

    Rigs.register('canopy_drips', function (spec) {
      var z0 = spec.z0, z1 = spec.z1;
      var me = { radius: Math.abs(z1 - z0) / 2 + 30, at: [spec.p[0], spec.p[1], (z0 + z1) / 2], kind: 'canopy_drips' };
      me.draw = function (pen, t) {
        for (var i = 0; i < 14; i++) {
          var z = z0 + (z1 - z0) * hash(i * 2.7 + 1);
          var ph = ((t + hash(i) * 5) % 1.6) / 1.6;
          var at = [spec.p[0] + (hash(i * 1.7) - 0.5) * 6, spec.p[1] - ph * ph * 8.8, z];
          if (pen.away(at) > 60) continue;
          pen.part(Rigs.frame(at, 0, 1), 'sph', [0, 0, 0], [0.2, 0.4, 0.2], '#bfeef4', { a: 0.8 });
        }
      };
      return me;
    });

    Rigs.register('canopy_bats', function (spec, ctx) {
      var x0 = spec.x0, x1 = spec.x1;
      var me = { radius: 1e5, at: spec.p, kind: 'canopy_bats', scared: -100 };
      me.event = function (kind, msg) {
        if (kind === 'shot' && msg && msg.from && Math.abs(msg.from[1] - spec.p[1]) < 12 && Math.abs(msg.from[2] - spec.p[2]) < 20) {
          me.scared = Rigs.clock();
          if (ctx.sound) ctx.sound('br_canopy_bats', msg.from, 1.0);
        }
      };
      me.draw = function (pen, t) {
        var scared = t - me.scared < 4;
        for (var i = 0; i < 8; i++) {
          var base = x0 + (x1 - x0) * hash(i * 2.1);
          var sp = scared ? 3 : 1;
          var at = [base + Math.sin(t * 0.7 * sp + i) * 14, spec.p[1] + Math.sin(t * 2.3 * sp + i) * 1.2, spec.p[2] + Math.cos(t * 0.9 * sp + i * 2) * 2.5];
          if (pen.away(at) > 60) continue;
          var f = Rigs.frame(at, Math.cos(t * 0.7 * sp + i) > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
          var flap = Math.sin(t * 22 + i) * 0.8;
          pen.part(f, 'sph', [0, 0, 0], [0.4, 0.4, 0.6], '#2a2420');
          for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.2, 0, 0], 0, 0, s * flap), 'bat', [s * 0.6, 0, 0], [1.2, 0.6, 0.05], '#1a1614', { rx: Math.PI / 2 });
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
    var seg = K.seg, lerp = K.lerp, outCubic = K.outCubic;
    var dot = K.dot, additive = K.additive, fitSize = K.fitSize, between = K.between;

    var LAYERS = [
      { c: '#8aa878', y: 420, s: 0.15, h: 180, n: 9 },
      { c: '#5f8a5a', y: 470, s: 0.3, h: 230, n: 8 },
      { c: '#3a6a42', y: 540, s: 0.55, h: 290, n: 7 },
      { c: '#24482c', y: 640, s: 0.9, h: 360, n: 6 },
      { c: '#11261a', y: 780, s: 1.4, h: 460, n: 5 }
    ];

    Intro.register('br_canopy', {
      tagline: 'The higher you climb, the further you fall.',
      accent: '#7ae05a',
      cues: [[0.2, 'br_canopy_birdsong', 0.8], [1.5, 'br_canopy_macaw', 0.9], [2.4, 'br_canopy_howl', 0.6],
             [3.1, 'br_canopy_creak', 0.9], [3.5, 'br_canopy_sign', 1.0]],
      shakes: [],
      tagY: 760, tagAt: 4.0,
      setup: function (r) {
        var d = { trees: [], motes: [], leaves: [] };
        LAYERS.forEach(function (L, li) {
          var row = [];
          for (var i = 0; i < L.n + 3; i++) row.push({ x: i * (VW + 400) / L.n - 200 + between(r, -60, 60), w: between(r, 120, 260), k: r() });
          d.trees.push(row);
        });
        for (var m = 0; m < 70; m++) d.motes.push({ x: r() * VW, y: r() * VH, s: between(r, 1, 2.5), ph: r() * 6 });
        for (var l = 0; l < 14; l++) d.leaves.push({ x: r() * VW, y: r() * VH * 0.5, s: between(r, 8, 16), ph: r() * 6, c: ['#3a8a3a', '#8aa83a', '#c8a83a'][l % 3] });
        return d;
      },
      draw: function (ctx, t, d) {
        // the dawn sky behind it all, the sun low and gold
        var sky = ctx.createLinearGradient(0, 0, 0, VH);
        sky.addColorStop(0, '#5a78a8'); sky.addColorStop(0.45, '#f2c88a'); sky.addColorStop(0.7, '#f8dca8'); sky.addColorStop(1, '#c8d8b0');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        var sunX = 1060, sunY = 380 - t * 10;
        additive(ctx, function () { dot(ctx, '#fff0c0', sunX, sunY, 320, 0.55); dot(ctx, '#ffffff', sunX, sunY, 70, 0.9); });
        var rise = outCubic(Math.min(1, t / 4.5));
        // the layers of the forest, nearest last, sliding past as we climb
        LAYERS.forEach(function (L, li) {
          var dy = rise * 160 * L.s, dx = -t * 30 * L.s;
          ctx.fillStyle = L.c;
          d.trees[li].forEach(function (tr) {
            var x = ((tr.x + dx) % (VW + 400) + VW + 400) % (VW + 400) - 200;
            var base = L.y + dy;
            ctx.fillRect(x - tr.w * 0.06, base - L.h * 0.9, tr.w * 0.12, L.h * 0.9 + 400);
            ctx.beginPath();
            for (var b = 0; b < 4; b++) {
              var bx = x + (b - 1.5) * tr.w * 0.32, by = base - L.h * (0.8 + 0.12 * Math.sin(b + tr.k * 6));
              ctx.moveTo(bx + tr.w * 0.32, by);
              ctx.ellipse(bx, by, tr.w * 0.34, L.h * 0.22, 0, 0, TAU);
            }
            ctx.fill();
          });
          ctx.fillRect(0, L.y + dy + 40, VW, VH);
          // mist between the layers
          var mist = ctx.createLinearGradient(0, L.y + dy - 40, 0, L.y + dy + 80);
          mist.addColorStop(0, 'rgba(250,240,220,0)'); mist.addColorStop(0.5, 'rgba(250,240,220,' + (0.22 - li * 0.03) + ')'); mist.addColorStop(1, 'rgba(250,240,220,0)');
          ctx.fillStyle = mist; ctx.fillRect(0, L.y + dy - 40, VW, 120);
          ctx.fillStyle = L.c;
        });
        // shafts of light
        ctx.save(); ctx.globalCompositeOperation = 'lighter';
        for (var s = 0; s < 6; s++) {
          var x0 = 200 + s * 230 + Math.sin(t * 0.3 + s) * 20;
          var g = ctx.createLinearGradient(x0, 0, x0 - 300, VH);
          g.addColorStop(0, 'rgba(255,230,170,0.16)'); g.addColorStop(1, 'rgba(255,230,170,0)');
          ctx.fillStyle = g;
          ctx.beginPath(); ctx.moveTo(x0, 0); ctx.lineTo(x0 + 70, 0); ctx.lineTo(x0 - 230, VH); ctx.lineTo(x0 - 380, VH); ctx.fill();
        }
        ctx.restore();
        // the macaw across the screen
        var mk = seg(t, 1.3, 3.1);
        if (mk > 0 && mk < 1) {
          var bx = lerp(-120, VW + 120, mk), by = 300 + Math.sin(mk * 7) * 30 - mk * 60;
          var flap = Math.sin(t * 18);
          ctx.save(); ctx.translate(bx, by); ctx.rotate(-0.15);
          ctx.fillStyle = '#1a5aa8';
          ctx.beginPath(); ctx.moveTo(-10, 0); ctx.lineTo(-60, -40 * flap); ctx.lineTo(-24, 6); ctx.fill();
          ctx.fillStyle = '#d8282a';
          ctx.beginPath(); ctx.ellipse(0, 0, 34, 12, 0, 0, TAU); ctx.fill();
          ctx.beginPath(); ctx.moveTo(-30, 2); ctx.lineTo(-110, 14); ctx.lineTo(-30, 10); ctx.fill();
          ctx.fillStyle = '#f2c83a';
          ctx.beginPath(); ctx.moveTo(4, -2); ctx.lineTo(-20, -48 * flap); ctx.lineTo(16, 2); ctx.fill();
          ctx.fillStyle = '#e8e0d0'; ctx.beginPath(); ctx.arc(34, -2, 7, 0, TAU); ctx.fill();
          ctx.fillStyle = '#1a1a1a'; ctx.beginPath(); ctx.arc(37, -4, 2, 0, TAU); ctx.fill();
          ctx.restore();
        }
        // leaves twirling down, motes in the light
        d.leaves.forEach(function (lf) {
          var y = (lf.y + t * 60) % VH, x = lf.x + Math.sin(t + lf.ph) * 40;
          ctx.save(); ctx.translate(x, y); ctx.rotate(t * 2 + lf.ph);
          ctx.fillStyle = lf.c; ctx.beginPath(); ctx.ellipse(0, 0, lf.s, lf.s * 0.45, 0, 0, TAU); ctx.fill();
          ctx.restore();
        });
        additive(ctx, function () {
          d.motes.forEach(function (p) { dot(ctx, '#fff2c8', p.x + Math.sin(t + p.ph) * 10, (p.y - t * 12 + VH) % VH, p.s * 3, 0.3); });
        });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'Kapok Canopy').toUpperCase();
        var s0 = seg(t, 3.0, 3.6);
        if (s0 <= 0) return;
        // the carved board swinging in on its lianas
        var drop = outCubic(s0);
        var age = Math.max(0, t - 3.4);
        var swing = Math.sin(age * 4) * 0.12 * Math.exp(-age * 1.3) + (1 - drop) * 0.3;
        var W = 820, H = 170;
        ctx.save();
        ctx.translate(800, -120);
        ctx.rotate(swing);
        var hang = lerp(0, 560, drop);
        ctx.strokeStyle = '#4a6a2a'; ctx.lineWidth = 10;
        ctx.beginPath(); ctx.moveTo(-W * 0.38, 0); ctx.lineTo(-W * 0.38, hang - H / 2); ctx.moveTo(W * 0.38, 0); ctx.lineTo(W * 0.38, hang - H / 2); ctx.stroke();
        ctx.fillStyle = '#3a8a3a';
        for (var lf = 0; lf < 8; lf++) {
          var ly = hang * (lf + 1) / 9 - H / 2, side = lf % 2 ? 1 : -1;
          ctx.beginPath(); ctx.ellipse(side * W * 0.38 + side * 14, ly, 16, 7, side * 0.6, 0, TAU); ctx.fill();
        }
        ctx.translate(0, hang);
        ctx.fillStyle = '#6a4a26';
        ctx.beginPath(); ctx.moveTo(-W / 2, -H / 2 + 14); ctx.lineTo(-W / 2 + 14, -H / 2); ctx.lineTo(W / 2 - 14, -H / 2);
        ctx.lineTo(W / 2, -H / 2 + 14); ctx.lineTo(W / 2, H / 2 - 14); ctx.lineTo(W / 2 - 14, H / 2); ctx.lineTo(-W / 2 + 14, H / 2);
        ctx.lineTo(-W / 2, H / 2 - 14); ctx.closePath(); ctx.fill();
        ctx.strokeStyle = 'rgba(40,24,10,0.5)'; ctx.lineWidth = 3;
        for (var g = 0; g < 7; g++) {
          ctx.beginPath(); ctx.moveTo(-W / 2 + 20, -H / 2 + 22 + g * 21);
          ctx.bezierCurveTo(-W / 6, -H / 2 + 14 + g * 21, W / 6, -H / 2 + 30 + g * 21, W / 2 - 20, -H / 2 + 20 + g * 21); ctx.stroke();
        }
        var size = fitSize(ctx, name, 'bold #px ' + K.HEAVY, 92, W - 120, 0.08);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#c8a070'; K.spaced(ctx, name, 2, 4, size * 0.08);
        ctx.fillStyle = '#2a180a'; K.spaced(ctx, name, 0, 0, size * 0.08);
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
    Thumbs.registerWorld('br_canopy', {
      camera: [[-30, 27, 22], [16, 22, -10], 62],
      sky: { top: '#56709e', horizon: '#f4c48a', sun: [0.62, 0.32, -0.35], clouds: 0.4, tint: '#fff0d8' },
      build: function (parts, k) {
        var leaf = ['#2f8a4a', '#1f6a3a', '#4aa85a', '#3a7a3a'];
        k.box([0, -0.5, 0], [260, 1, 220], '#3e5a2a', { st: 1, m: 'grass' });
        k.box([30, 0.02, 20], [24, 0.06, 180], '#4a7a5a', { a: 0.85 });
        // the giants: trunks with their buttresses, crowns low over the walkways
        var trees = [[14, -8, 8, 0], [-34, -26, 7, 1], [44, -36, 8, 2], [-48, 16, 6, 3], [34, 26, 6, 1],
                     [70, 0, 8, 0], [-12, -52, 7, 2], [6, 36, 5, 3]];
        trees.forEach(function (tr, i) {
          k.shape('cyl', [tr[0], 22, tr[1]], [tr[2], 44, tr[2]], '#6a5a3a');
          k.box([tr[0], 3, tr[1]], [tr[2] * 2.2, 6, 1], '#4a3e2a');
          k.box([tr[0], 3, tr[1]], [1, 6, tr[2] * 2.2], '#4a3e2a');
          for (var c = 0; c < 5; c++) {
            var a = c * Math.PI * 2 / 5 + i;
            k.shape('sph', [tr[0] + Math.cos(a) * 11, 38 + (c % 3) * 3, tr[1] + Math.sin(a) * 11], [24, 11, 24], leaf[(i + c) % 4]);
          }
        });
        // bushes and tree ferns down on the floor
        for (var bsh = 0; bsh < 22; bsh++) {
          var bx = -60 + (bsh * 37) % 130, bz = -40 + (bsh * 53) % 90;
          k.shape('sph', [bx, 2, bz], [8, 5, 8], leaf[bsh % 4]);
        }
        // the walkway with its rope rails, out to the platform round the big tree
        k.box([-19, 21.7, 6], [42, 0.6, 8], '#a07a4a', { st: 1 });
        [2.2, 9.8].forEach(function (z) {
          k.box([-19, 23.2, z], [42, 0.2, 0.2], '#c8b48a');
          k.box([-19, 22.6, z], [42, 0.2, 0.2], '#c8b48a');
          for (var p = 0; p < 6; p++) k.box([-38 + p * 7.5, 22.8, z], [0.4, 1.6, 0.4], '#4a3e2a');
        });
        k.box([14, 21.6, -8], [24, 0.8, 24], '#a07a4a', { st: 1 });
        [-19.8, 3.8].forEach(function (z) { k.box([14, 23.2, z], [24, 0.2, 0.2], '#c8b48a'); });
        // the lodge on its platform beyond, its thatch, its windows
        k.box([46, 25.6, -36], [30, 0.8, 26], '#a07a4a', { st: 1 });
        k.box([46, 30.5, -36], [20, 9, 14], '#a07a4a');
        k.box([46, 35.5, -36], [22, 1, 16], '#7a5a36');
        k.box([46, 36.6, -36], [20, 1.2, 12], '#b8984a');
        k.box([46, 37.8, -36], [18, 1.2, 8], '#b8984a');
        k.box([46, 39.0, -36], [16, 1.2, 4], '#b8984a');
        k.box([40, 30, -28.9], [4, 3, 0.1], '#ffd890');
        k.box([50, 30, -28.9], [4, 3, 0.1], '#ffd890');
        k.box([56, 32, -26], [0.4, 14, 0.4], '#3a3a3a');
        k.box([57.8, 34, -26], [3.4, 4, 0.12], '#c4281c');
        // lianas, a macaw, sunbeams, mist
        for (var l = 0; l < 7; l++) k.box([-30 + l * 11, 31, -6 + (l % 3) * 9], [0.3, 12, 0.3], '#4a6a2a');
        k.shape('sph', [-2, 30, -14], [1.4, 1.4, 2.6], '#d8282a');
        k.box([-2, 30.2, -16], [0.4, 0.1, 2.4], '#2a6ad8');
        k.box([-3.8, 30.4, -14], [3.0, 0.1, 1.1], '#2a6ad8', { r: [0, 0, 0.5] });
        k.box([-0.2, 30.4, -14], [3.0, 0.1, 1.1], '#f2c83a', { r: [0, 0, -0.5] });
        for (var s = 0; s < 4; s++) k.box([-26 + s * 22, 24, -36 + s * 8], [5, 60, 5], '#ffe2a0', { a: 0.12, m: 'neon', r: [0.4, 0, 0.3] });
        k.box([0, 5, 0], [260, 3, 220], '#f4f2ea', { a: 0.18 });
        // a red runner on the walkway with blue's flag, a blue defender on the platform
        k.player(-16, 6, 1.6, { anim: 'run', time: 0.3, y: 22, holding: flagItem('#0d69ac'), wear: cap('#c4281c') });
        k.player(8, -1, -2.4, { anim: 'run', time: 0.7, y: 22, wear: cap('#0d69ac') });
        k.tracer([7.6, 26.2, -0.2], [-15.4, 25.8, 5.6]);
      }
    });
  }
})(window);
