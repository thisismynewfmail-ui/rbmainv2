/* Rail Rivals -- Glenmorrow Viaduct (app/game/maps/events/rail_rivals/highland.py).

   One script for the line, loaded with the game after the world's own and
   on the world page for its picture:

   * its sounds: the pipes, a coo lowing, the stag roaring, the kirk bell,
     an eagle's cry, the telephone ringing, a splash in the loch, the
     steamer's whistle, the caber landing, the crowd, the stones' hum, the
     anvil, the collie, the signal arm, and the haggis;
   * its twist's look (Twists.driftLooks.coo, which the world's drifts draw
     with): a herd of shaggy ginger Highland coos standing on the line,
     chewing, horns out, fringes over their eyes -- shuffling round as they
     are shooed, then trotting off;
   * its moving scenery (rigs): showers blowing through and a rainbow after
     them, the falls, the river running, the stills, the pipers, the
     dancers, the caber, the hammer, the tug of war, eagles, the stag on
     the ridge, the paddle steamer, the coos in their park, the collie and
     its sheep, the signals, the kirk bell and clock, rowing boats, the
     smiddy's forge, the pub's sign, midges, folk everywhere -- and Nessie,
     the wild haggis, the telephone box that rings, and the stone circle
     that hums if you stand in it long enough;
   * its arrival scene and its world-page picture. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function h1(n) { var s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }

  // the weather, the same on every screen: a shower blows through every
  // couple of minutes, and when it is passing the sun comes out behind it
  function rainAt(t) {
    var u = (t % 150) / 150;
    return smooth((u - 0.08) / 0.1) * (1 - smooth((u - 0.42) / 0.12));
  }
  function bowAt(t) {
    var u = (t % 150) / 150;
    return smooth((u - 0.4) / 0.08) * (1 - smooth((u - 0.82) / 0.1));
  }

  // ============================================================= sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('rr_hl_pipes', function (vol) {
      // the drones, and a strathspey's first bars on the chanter
      this.tone({ type: 'sawtooth', freq: 110, freqEnd: 110, dur: 2.8, gain: 0.03 * vol });
      this.tone({ type: 'sawtooth', freq: 220, freqEnd: 220, dur: 2.8, gain: 0.025 * vol });
      var notes = [880, 988, 1109, 988, 880, 740, 880, 1109, 1319, 1109];
      for (var i = 0; i < notes.length; i++) {
        (function (f, k) {
          this.later(k * 260, function () { this.tone({ type: 'square', freq: f, freqEnd: f, dur: 0.24, gain: 0.03 * vol }); });
        }).call(this, notes[i], i);
      }
    });
    GA.register('rr_hl_moo', function (vol) {
      this.tone({ type: 'sawtooth', freq: 118, freqEnd: 92, dur: 1.1, gain: 0.08 * vol });
      this.tone({ type: 'sine', freq: 236, freqEnd: 180, dur: 1.0, gain: 0.05 * vol });
      this.noise({ filter: 'lowpass', freq: 500, dur: 0.6, gain: 0.03 * vol });
    });
    GA.register('rr_hl_roar', function (vol) {
      this.tone({ type: 'sawtooth', freq: 160, freqEnd: 70, dur: 1.4, gain: 0.07 * vol });
      this.noise({ filter: 'bandpass', freq: 420, dur: 1.2, gain: 0.06 * vol });
    });
    GA.register('rr_hl_bell', function (vol) {
      this.tone({ type: 'sine', freq: 330, freqEnd: 326, dur: 2.4, gain: 0.09 * vol });
      this.tone({ type: 'sine', freq: 660, freqEnd: 652, dur: 1.6, gain: 0.04 * vol });
      this.tone({ type: 'triangle', freq: 990, freqEnd: 980, dur: 0.8, gain: 0.02 * vol });
    });
    GA.register('rr_hl_eagle', function (vol) {
      this.tone({ type: 'sine', freq: 2200, freqEnd: 1500, dur: 0.5, gain: 0.04 * vol });
      this.later(160, function () { this.tone({ type: 'sine', freq: 2000, freqEnd: 1300, dur: 0.4, gain: 0.03 * vol }); });
    });
    GA.register('rr_hl_ring', function (vol) {
      for (var i = 0; i < 2; i++) {
        this.later(i * 420, function () {
          this.tone({ type: 'square', freq: 400, freqEnd: 400, dur: 0.35, gain: 0.03 * vol });
          this.tone({ type: 'square', freq: 450, freqEnd: 450, dur: 0.35, gain: 0.03 * vol });
        });
      }
    });
    GA.register('rr_hl_splash', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, dur: 0.9, gain: 0.14 * vol });
      this.tone({ type: 'sine', freq: 90, freqEnd: 50, dur: 0.5, gain: 0.08 * vol });
    });
    GA.register('rr_hl_whistle', function (vol) {
      this.tone({ type: 'triangle', freq: 520, freqEnd: 520, dur: 1.4, gain: 0.05 * vol });
      this.tone({ type: 'triangle', freq: 655, freqEnd: 655, dur: 1.4, gain: 0.04 * vol });
    });
    GA.register('rr_hl_thud', function (vol) {
      this.tone({ type: 'sine', freq: 70, freqEnd: 40, dur: 0.4, gain: 0.16 * vol });
      this.noise({ filter: 'lowpass', freq: 400, dur: 0.25, gain: 0.08 * vol });
    });
    GA.register('rr_hl_cheer', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1400, dur: 1.4, gain: 0.07 * vol });
      this.noise({ filter: 'bandpass', freq: 800, dur: 1.2, gain: 0.05 * vol });
    });
    GA.register('rr_hl_hum', function (vol) {
      this.tone({ type: 'sine', freq: 55, freqEnd: 58, dur: 3.0, gain: 0.08 * vol });
      this.tone({ type: 'sine', freq: 110.5, freqEnd: 116, dur: 3.0, gain: 0.05 * vol });
      this.tone({ type: 'triangle', freq: 165, freqEnd: 172, dur: 2.6, gain: 0.02 * vol });
    });
    GA.register('rr_hl_clank', function (vol) {
      this.tone({ type: 'square', freq: 1800, freqEnd: 1500, dur: 0.12, gain: 0.04 * vol });
      this.noise({ filter: 'highpass', freq: 3000, dur: 0.1, gain: 0.05 * vol });
    });
    GA.register('rr_hl_bark', function (vol) {
      this.tone({ type: 'sawtooth', freq: 520, freqEnd: 300, dur: 0.12, gain: 0.06 * vol });
      this.later(180, function () { this.tone({ type: 'sawtooth', freq: 560, freqEnd: 320, dur: 0.1, gain: 0.05 * vol }); });
    });
    GA.register('rr_hl_clunk', function (vol) {
      this.noise({ filter: 'lowpass', freq: 600, dur: 0.15, gain: 0.1 * vol });
      this.tone({ type: 'square', freq: 220, freqEnd: 160, dur: 0.08, gain: 0.04 * vol });
    });
    GA.register('rr_hl_squeak', function (vol) {
      this.tone({ type: 'sine', freq: 1700, freqEnd: 2400, dur: 0.12, gain: 0.05 * vol });
      this.later(140, function () { this.tone({ type: 'sine', freq: 1900, freqEnd: 2600, dur: 0.1, gain: 0.04 * vol }); });
    });
  }

  // ======================================================= a Highland coo
  /* Drawn in its own frame, feet at y 0, facing +z: four short dark legs,
     a long low body under a shaggy ginger coat hanging in a skirt, the
     head low with a fringe over the eyes, the horns sweeping out and up,
     a tail. ``o``: coat, chew (phase), look (head turn), walk (0..1),
     step (leg phase), swish (tail phase). */
  var COATS = ['#c8642a', '#b8562a', '#d8803e', '#a84e26', '#e0a060'];
  function coo(pen, f, o) {
    var Rg = global.Rigs, child = Rg.child;
    var coat = o.coat || COATS[0];
    var walk = o.walk || 0, step = o.step || 0;
    for (var i = 0; i < 4; i++) {
      var lx = i % 2 ? 0.55 : -0.55, lz = i < 2 ? 1.05 : -1.05;
      var lg = child(f, [lx, 1.25, lz], Math.sin(step + (i === 1 || i === 2 ? Math.PI : 0)) * 0.45 * walk, 0, 0);
      pen.part(lg, 'box', [0, -0.6, 0], [0.44, 1.25, 0.44], '#3e2414');
    }
    pen.part(f, 'box', [0, 1.85, 0], [1.6, 1.2, 2.9], coat);
    pen.part(f, 'box', [0, 1.3, 0], [1.8, 0.55, 2.5], o.skirt || '#9a4a22');
    pen.part(f, 'box', [0, 2.5, -0.15], [1.35, 0.32, 2.3], o.top || '#e08a42');
    var tail = child(f, [0, 2.2, -1.45], 0.3, Math.sin(o.swish || 0) * 0.5, 0);
    pen.part(tail, 'box', [0, -0.55, 0], [0.18, 1.1, 0.18], coat);
    pen.part(tail, 'box', [0, -1.15, 0], [0.32, 0.35, 0.32], '#7a3a1a');
    var hd = child(f, [0, 2.05, 1.5], 0.25 + Math.sin(o.chew || 0) * 0.05, o.look || 0, 0);
    pen.part(hd, 'box', [0, -0.05, 0.45], [0.95, 0.9, 1.0], coat);
    pen.part(hd, 'box', [0, -0.3, 1.0], [0.7, 0.5, 0.35], '#4a2a1a');
    pen.part(hd, 'box', [0, 0.32, 0.72], [1.15, 0.5, 0.5], o.fringe || '#eaa050');
    pen.part(hd, 'box', [0, -0.5 + Math.sin(o.chew || 0) * 0.06, 0.9], [0.6, 0.18, 0.4], '#3a2014');
    for (var s = -1; s <= 1; s += 2) {
      var hn = child(hd, [s * 0.5, 0.35, 0.35], 0, 0, s * -0.25);
      pen.part(hn, 'box', [s * 0.55, 0, 0], [1.1, 0.2, 0.2], '#efe2c2');
      var tip = child(hn, [s * 1.05, 0, 0], 0, 0, s * 0.9);
      pen.part(tip, 'box', [s * 0.32, 0, 0], [0.7, 0.16, 0.16], '#f6eedc');
      pen.part(tip, 'box', [s * 0.62, 0, 0], [0.12, 0.12, 0.12], '#3a3028');
      pen.part(hd, 'box', [s * 0.62, 0.05, 0.3], [0.3, 0.22, 0.12], coat);
    }
  }

  // ========================================== the twist: coos on the line
  var Twists = global.RailTwists || (global.RailTwists = {});
  Twists.driftLooks = Twists.driftLooks || {};
  Twists.driftLooks.coo = (function () {
    var leaving = [];          // herds trotting off, after they are shooed
    var mooAt = 0;
    function herd(api) {
      // four or five beasts, standing about on the track and beside it,
      // laid out the same way on every screen for the same spot
      var n = 4 + Math.floor(h1(api.d) * 2), out = [];
      for (var i = 0; i < n; i++) {
        out.push({ along: (h1(api.d + i * 3.1) - 0.5) * 8.0, lat: (h1(api.d * 1.7 + i) - 0.5) * 5.0,
                   yaw: Math.PI / 2 + (h1(i * 7 + api.d) - 0.5) * 1.4 + (i % 2 ? Math.PI : 0),
                   coat: COATS[(i + Math.floor(api.d)) % COATS.length], ph: h1(i + api.d * 0.3) * TAU });
      }
      return out;
    }
    function spot(api, b) {
      var at = api.path.at(clamp(api.d + b.along, 0, 1e9));
      var yaw = at[2];
      return { x: at[0] + Math.cos(yaw) * b.lat, y: at[3] || 0, z: at[1] - Math.sin(yaw) * b.lat, yaw: yaw };
    }
    function draw(r, time, dt, api) {
      var Rg = global.Rigs;
      if (!Rg) return;
      var pen = new Rg.Pen(r), frame = Rg.frame;
      if (!api) {
        // the herds already shooed, trotting off the line and away
        leaving = leaving.filter(function (h) {
          h.t += dt;
          if (h.t > 6) return false;
          h.beasts.forEach(function (b) {
            var away = h.t * 3.4 * (b.lat >= 0 ? 1 : -1) + (b.lat >= 0 ? 1 : -1) * 2;
            var x = b.x + Math.cos(b.yaw) * away, z = b.z - Math.sin(b.yaw) * away;
            var sink = h.t > 4.5 ? (h.t - 4.5) * 1.6 : 0;
            coo(pen, frame([x, b.y - sink, z], b.yaw + (b.lat >= 0 ? Math.PI / 2 : -Math.PI / 2)),
                { coat: b.coat, walk: 1, step: time * 9 + b.ph, chew: 0, swish: time * 6 + b.ph });
          });
          return true;
        });
        return;
      }
      // shooing turns them: by the end they are all facing off the line
      var prog = clamp(1 - (api.k - 0.25) / 0.75, 0, 1);
      herd(api).forEach(function (b, i) {
        var p = spot(api, b);
        var off = b.lat >= 0 ? p.yaw + Math.PI / 2 : p.yaw - Math.PI / 2;
        var yaw = p.yaw + b.yaw + (off - (p.yaw + b.yaw)) * smooth(prog * 1.4 - i * 0.1);
        var shuffle = prog > 0.05 ? Math.sin(time * 5 + b.ph) * 0.15 * prog : 0;
        coo(pen, frame([p.x + shuffle, p.y, p.z], yaw),
            { coat: b.coat, chew: time * 4 + b.ph, look: Math.sin(time * 0.6 + b.ph) * 0.5 * (1 - prog),
              walk: prog > 0.05 ? 0.6 : 0, step: time * 7 + b.ph, swish: time * 2.4 + b.ph });
      });
      if (api.mine) {
        var at = api.at;
        r.pushRaw('cyl', at[0], (at[3] || 0) + 0.12, at[1], 0, 0, 0, api.R * 2, 0.06, api.R * 2,
                  [1, 0.7, 0.35], 0.2 + 0.1 * Math.sin(time * 4), 0, 2, 0.5, null);
      }
      if (time - mooAt > 7 + h1(Math.floor(time)) * 6) {
        mooAt = time;
        var cl = api.ctx && api.ctx.client;
        if (cl && cl.audio) {
          var where = [api.at[0], api.at[3] || 0, api.at[1]];
          cl.audio.play('rr_hl_moo', { volume: 0.8 * (cl.volumeAt ? cl.volumeAt(where) : 1) });
        }
      }
    }
    return {
      text: { ahead: 'COOS ON THE LINE', out: 'SHOOED OFF!', held: 'COOS ON THE LINE',
              hint: 'Hold <b>E</b> to shoo the coos off the line', on: 'Coos on', sound: 'rr_hl_moo' },
      weather: false,
      draw: draw,
      arrive: function (api) { mooAt = 0; },
      gone: function (api) {
        leaving.push({ t: 0, beasts: herd(api).map(function (b) {
          var p = spot(api, b);
          return { x: p.x, y: p.y, z: p.z, yaw: p.yaw, lat: b.lat, coat: b.coat, ph: b.ph };
        }) });
      }
    };
  })();

  // ============================================================= people
  var SKINS = ['#f5cd30', '#e8b88a', '#f8dcc8', '#d8a078'];
  var TOPS = ['#2a5a3a', '#3a4a6a', '#8a2a2a', '#5a4a3a', '#e8e0d0', '#2a3a5a', '#6a6a2a'];
  function person(pen, f, o) {
    var Rg = global.Rigs, child = Rg.child;
    var walk = o.walk || 0;
    for (var s = -1; s <= 1; s += 2) {
      var lg = child(f, [s * 0.45, 2.0, 0], Math.sin(walk) * 0.5 * s + (o.sit ? -1.4 : 0) + (o.kneel ? -0.7 : 0), 0, 0);
      pen.part(lg, 'box', [0, -1.0, 0], [0.8, 2.0, 0.8], o.legs || '#2a2a3a');
      if (o.skirt) pen.part(lg, 'box', [0, -1.75, 0], [0.82, 0.5, 0.82], o.hose || '#e8e0d0');
    }
    pen.part(f, 'box', [0, 3.1, 0], [1.9, 2.2, 1.0], o.top || '#2a5a3a');
    if (o.skirt) {
      pen.part(f, 'box', [0, 1.75, 0], [2.1, 1.3, 1.25], o.skirt);
      pen.part(f, 'box', [0, 1.8, 0.0], [2.14, 0.14, 1.29], o.stripe || '#e8c84a');
      pen.part(f, 'box', [0, 1.95, 0.66], [0.5, 0.6, 0.1], '#e8e0d0');
    }
    for (var a = -1; a <= 1; a += 2) {
      var sh = child(f, [a * 1.25, 4.0, 0], a > 0 ? (o.arm || 0) : (o.arm2 || 0), 0, a * (o.spread || 0.05));
      pen.part(sh, 'box', [0, -0.9, 0], [0.6, 1.9, 0.6], o.sleeve || o.top || '#2a5a3a');
      pen.part(sh, 'box', [0, -1.95, 0], [0.55, 0.35, 0.55], o.skin || '#f5cd30');
      if (a > 0 && o.hold) pen.part(sh, 'box', o.holdAt || [0, -2.3, -0.3], o.hold[0], o.hold[1], o.holdOpt);
    }
    var hd = child(f, [0, 4.85, 0], o.nod || 0, o.look || 0, 0);
    pen.part(hd, 'box', [0, 0.55, 0], [1.1, 1.1, 1.1], o.skin || '#f5cd30');
    if (o.hat) pen.part(hd, 'box', [0, 1.15, 0], [1.4, 0.35, 1.4], o.hat);
    if (o.bonnet) { pen.part(hd, 'box', [0, 1.2, 0], [1.3, 0.3, 1.3], o.bonnet); pen.part(hd, 'sph', [0, 1.45, 0], [0.4, 0.4, 0.4], '#c8202a'); }
    if (o.hair) pen.part(hd, 'box', [0, 0.95, -0.15], [1.2, 0.45, 1.0], o.hair);
    return hd;
  }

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
    function far(pen, p, d) { return pen.eye && Math.hypot(p[0] - pen.eye[0], p[2] - pen.eye[2]) > d; }
    function tartan(i) { return ['#b8302a', '#2a5a3a', '#2a3a6a', '#8a2a4a'][i % 4]; }

    // ---- showers blowing through: the rain comes and goes on a slow
    // cycle, the same everywhere, and keeps off whoever is under a roof
    Rigs.register('hl_showers', function (spec, ctx) {
      var drops = [], roofs = { at: -10, eye: [1e9, 0, 1e9], cells: {} }, clock = 0, step = 1 / 60;
      var wind = spec.wind || [0.8, 0.3];
      function roofAt(x, z) {
        var y = roofs.cells[Math.round((x - roofs.eye[0]) / 8) + ',' + Math.round((z - roofs.eye[2]) / 8)];
        return y === undefined ? -1e9 : y;
      }
      function updateRoofs(at) {
        if (clock - roofs.at < 0.4 && Math.hypot(at[0] - roofs.eye[0], at[2] - roofs.eye[2]) < 4) return;
        roofs.at = clock; roofs.eye = at.slice(); roofs.cells = {};
        var phys = ctx.physics ? ctx.physics() : null;
        if (!phys || !phys.rayDistance) return;
        for (var gx = -5; gx <= 5; gx++) {
          for (var gz = -5; gz <= 5; gz++) {
            var x = at[0] + gx * 8, z = at[2] + gz * 8, top = at[1] + 60;
            roofs.cells[gx + ',' + gz] = top - phys.rayDistance([x, top, z], [0, -1, 0], 160);
          }
        }
      }
      return {
        radius: 1e6, at: spec.p,
        update: function (dt) { clock += dt; step = Math.min(0.1, dt); },
        draw: function (pen, t) {
          var k = rainAt(t);
          if (k < 0.02) return;
          var r = pen.r, eye = pen.eye || spec.p, n = Math.floor(230 * k);
          while (drops.length < 230) drops.push({ o: [(Math.random() - 0.5) * 80, Math.random() * 46 - 14, (Math.random() - 0.5) * 80], s: 0.75 + Math.random() * 0.5 });
          updateRoofs(eye);
          for (var i = 0; i < n; i++) {
            var d = drops[i];
            d.o[1] -= 70 * d.s * step;
            d.o[0] += wind[0] * 9 * step; d.o[2] += wind[1] * 9 * step;
            if (d.o[1] < -16 || Math.abs(d.o[0]) > 40 || Math.abs(d.o[2]) > 40) d.o = [(Math.random() - 0.5) * 80, 28 + Math.random() * 6, (Math.random() - 0.5) * 80];
            var x = eye[0] + d.o[0], y = eye[1] + d.o[1], z = eye[2] + d.o[2];
            if (y < roofAt(x, z)) continue;
            r.pushRaw('box', x, y, z, -wind[1] * 0.12, 0, wind[0] * 0.12, 0.07, 2.4, 0.07, [0.74, 0.8, 0.88], 0.34, 0, 0, 0, null);
          }
          if (Math.random() < step * 0.5 * k && ctx.sound2d) ctx.sound2d('rr_rain', 0.45 * k);
        }
      };
    });

    // ---- the rainbow when the shower has passed: always where a rainbow
    // is, round the point straight away from the sun, wherever you stand
    Rigs.register('hl_rainbow', function (spec) {
      var BANDS = ['#ff4a4a', '#ff9a3a', '#ffe84a', '#5ad85a', '#4a9aff', '#5a5aff', '#a85aff'];
      var SUN = [-0.62, 0.36, 0.46], L = Math.hypot(SUN[0], SUN[1], SUN[2]);
      var d = [-SUN[0] / L, -SUN[1] / L, -SUN[2] / L];
      var ul = Math.hypot(d[2], d[0]), u = [-d[2] / ul, 0, d[0] / ul];
      var v = [-u[2] * d[1], u[2] * d[0] - u[0] * d[2], u[0] * d[1]];
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          var k = bowAt(t);
          if (k < 0.02) return;
          var eye = pen.eye || spec.p, D = 330, R = D * 0.9;
          var c = [eye[0] + d[0] * D, eye[1] + d[1] * D, eye[2] + d[2] * D];
          for (var b = 0; b < BANDS.length; b++) {
            var rr = R - b * 3.0, prev = null;
            for (var i = 0; i <= 30; i++) {
              var a = Math.PI * i / 30, ca = Math.cos(a) * rr, sa = Math.sin(a) * rr;
              var q = [c[0] + u[0] * ca + v[0] * sa, c[1] + u[1] * ca + v[1] * sa, c[2] + u[2] * ca + v[2] * sa];
              if (prev && q[1] > eye[1] + 2 && prev[1] > eye[1] + 2) pen.rod(prev, q, 3.0, BANDS[b], { m: 'neon', a: 0.14 * k }, 'box');
              prev = q;
            }
          }
        }
      };
    });

    // ---- the falls: the river coming over the lip of the corrie in
    // sheets, spray boiling up from the pool
    Rigs.register('hl_falls', function (spec) {
      var top = spec.top || spec.p[1] + 30;
      return {
        radius: 300, at: spec.p,
        draw: function (pen, t) {
          var p = spec.p, h = top - p[1];
          var f = frame([p[0], p[1], p[2] - 2.4], 0);
          pen.part(f, 'box', [0, h / 2, 0], [7.0, h, 0.6], '#cfe4ee', { a: 0.55, m: 'glass' });
          for (var i = 0; i < 9; i++) {
            var u = ((t * 0.9 + i / 9) % 1);
            pen.part(f, 'box', [(h1(i) - 0.5) * 6, h * (1 - u), 0.4], [1.0 + h1(i * 3), 2.6, 0.2], '#ffffff', { a: 0.6 * (1 - u * 0.5) });
          }
          for (var j = 0; j < 7; j++) {
            var w = (t * 0.7 + j / 7) % 1;
            pen.part(f, 'sph', [(h1(j + 9) - 0.5) * 8, 1 + w * 5, 2 + w * 3], [2 + w * 4, 1.6 + w * 3, 2 + w * 4], '#f2f6f8', { a: 0.45 * (1 - w) });
          }
        }
      };
    });

    // ---- the river running down its glen: glints and foam flowing
    Rigs.register('hl_river', function (spec) {
      var pts = spec.pts || [];
      var at = pts.length ? pts[Math.floor(pts.length / 2)] : spec.p;
      return {
        radius: 400, at: at,
        draw: function (pen, t) {
          if (pts.length < 2) return;
          var n = pts.length - 1;
          for (var i = 0; i < 26; i++) {
            var u = ((t * 0.035 + i / 26) % 1) * n, k = Math.floor(u), f = u - k;
            var a = pts[k], b = pts[Math.min(n, k + 1)];
            var x = a[0] + (b[0] - a[0]) * f + (h1(i) - 0.5) * 7, y = a[1] + (b[1] - a[1]) * f, z = a[2] + (b[2] - a[2]) * f;
            if (far(pen, [x, y, z], 160)) continue;
            pen.part(frame([x, y, z], 0), 'box', [0, 0, 0], [0.3, 0.05, 0.9 + h1(i * 5) * 0.8], '#e8f2f6', { a: 0.45 });
          }
        }
      };
    });

    // ---- the stills: the fires under them, the copper glowing, steam out
    // of the still house's vent
    Rigs.register('hl_stills', function (spec) {
      return {
        radius: 160, at: spec.p,
        draw: function (pen, t) {
          var p = spec.p;
          for (var i = 0; i < 4; i++) {
            var q = [p[0] + (i < 2 ? -3.4 : 4.0), p[1] + 0.5, p[2] + (i % 2 ? 3.8 : -3.8)];
            pen.part(frame(q, 0), 'box', [0, 0, 0], [2.2, 0.3, 2.2], '#ff8a2a', { m: 'neon', a: 0.6 + 0.3 * Math.sin(t * 7 + i) });
          }
          for (var j = 0; j < 5; j++) {
            var u = (t * 0.3 + j / 5) % 1;
            pen.part(frame([p[0] + u * 3, p[1] + 17 + u * 9, p[2] + u * 2], 0), 'sph', [0, 0, 0], [2 + u * 5, 2 + u * 4, 2 + u * 5],
                     '#f2f2ee', { a: 0.5 * (1 - u) });
          }
        }
      };
    });

    // ---- a piper: kilt and plaid, the bag under his arm, the drones over
    // his shoulder; at the games he plays for the dancers, on the castle
    // wall he paces up and down alone
    Rigs.register('hl_piper', function (spec, ctx) {
      var lone = spec.look === 'lone', nextTune = 2 + Math.random() * 4;
      return {
        radius: 140, at: spec.p,
        update: function (dt, t) {
          nextTune -= dt;
          if (nextTune <= 0) {
            nextTune = 3.0;
            var nr = nearest(ctx, spec.p);
            if (nr.d < 70 && ctx.sound) ctx.sound('rr_hl_pipes', spec.p, lone ? 0.7 : 0.85);
          }
        },
        draw: function (pen, t) {
          if (far(pen, spec.p, 220)) return;
          var pace = lone ? Math.sin(t * 0.25) * 5 : Math.sin(t * 0.4) * 1.2;
          var dir = Math.cos(t * (lone ? 0.25 : 0.4)) >= 0 ? 0 : Math.PI;
          var face = (spec.face || 0) + (lone ? dir : 0);
          var p = lone ? [spec.p[0], spec.p[1], spec.p[2] + pace] : [spec.p[0] + pace * 0.3, spec.p[1], spec.p[2]];
          var f = frame(p, face);
          person(pen, f, { walk: t * 5, skirt: '#2a5a3a', stripe: '#b8302a', top: '#1e2a3a', bonnet: '#1e2a3a',
                           skin: SKINS[1], arm: -1.5, arm2: -1.3, spread: 0.4, legs: '#e8d8c0' });
          pen.part(f, 'box', [0.5, 3.5, 0.7], [1.2, 1.0, 0.8], '#2a3a2a');
          for (var d = 0; d < 3; d++) {
            pen.part(child(f, [0.7, 3.9, 0.2], -0.5 - d * 0.18, 0, -0.35), 'box', [0, 1.1 + d * 0.15, 0], [0.16, 2.2 + d * 0.3, 0.16], '#2a2a2a');
          }
          pen.part(f, 'box', [0.0, 3.2, 1.1], [0.16, 1.4, 0.16], '#2a2a2a', { rx: 0.6 });
          pen.part(f, 'box', [-0.6, 4.6, -0.2], [0.8, 0.9, 0.3], '#b8302a', { rz: 0.3 });
        }
      };
    });

    // ---- the dancers on the stage: a Highland fling, jumping on the beat
    Rigs.register('hl_dancers', function (spec) {
      return {
        radius: 140, at: spec.p,
        draw: function (pen, t) {
          if (far(pen, spec.p, 200)) return;
          for (var i = 0; i < 3; i++) {
            var beat = t * 2.2 + i * 0.3, hop = Math.max(0, Math.sin(beat * Math.PI)) * 0.9;
            var f = frame([spec.p[0] - 3 + i * 3.0, spec.p[1] + hop, spec.p[2] + (i - 1) * 2.4], -Math.PI / 2 + Math.sin(t * 0.7 + i) * 0.4);
            person(pen, f, { walk: beat * 2, skirt: tartan(i + 1), stripe: '#e8e0d0', top: '#f2f2ee', skin: SKINS[(i + 2) % 4],
                             arm: -2.9, arm2: -2.6 + Math.sin(beat) * 0.3, spread: 0.3, legs: '#e8e0d0', hair: ['#c86a2a', '#3a2a1a', '#e8c86a'][i] });
          }
        }
      };
    });

    // ---- the caber: lifted, carried at a run, tossed end over end
    Rigs.register('hl_caber', function (spec, ctx) {
      var landed = -1;
      return {
        radius: 160, at: spec.p,
        draw: function (pen, t) {
          if (far(pen, spec.p, 220)) return;
          var cyc = 9.0, u = (t % cyc), round = Math.floor(t / cyc);
          var x = spec.p[0], y = spec.p[1], z = spec.p[2];
          var run = clamp((u - 2.0) / 2.0, 0, 1), toss = clamp((u - 4.0) / 1.4, 0, 1);
          var ax = x + run * 6;
          var f = frame([ax, y, z], Math.PI / 2);
          person(pen, f, { walk: u < 4 && u > 2 ? t * 9 : 0, skirt: '#2a3a6a', stripe: '#e8c84a', top: '#f2f2ee', skin: SKINS[0],
                           arm: u < 4.2 ? -2.6 : -1.0, arm2: u < 4.2 ? -2.6 : -0.8, spread: 0.1, legs: '#e8e0d0' });
          var len = 14, cx, cy, cz, pitch;
          if (u < 1.2) { cx = ax + 2; cy = y + len / 2 * (u / 1.2); cz = z; pitch = Math.PI / 2 * (1 - u / 1.2); }
          else if (u < 4.0) { cx = ax + 1.2; cy = y + len / 2 + 0.5; cz = z; pitch = 0.05; }
          else {
            pitch = Math.PI * toss;
            cx = ax + 1.2 + toss * 7; cy = y + len / 2 + 0.5 + Math.sin(toss * Math.PI) * 3 - toss * 0.5; cz = z;
            if (toss >= 1) { pitch = Math.PI; cx = ax + 8.2 + len / 2; cy = y + 0.5; }
          }
          if (toss >= 1 && landed !== round) { landed = round; if (ctx.sound) { ctx.sound('rr_hl_thud', spec.p, 0.8); ctx.sound('rr_hl_cheer', spec.p, 0.6); } }
          if (toss >= 1) pen.part(frame([cx, cy, cz], 0), 'cyl', [0, 0, 0], [1.0, len, 1.0], '#a8845a', { rz: Math.PI / 2 });
          else pen.part(child(frame([cx, cy - len / 2, cz], 0), [0, 0, 0], 0, 0, -pitch), 'cyl', [0, len / 2, 0], [1.0, len, 1.0], '#a8845a');
        }
      };
    });

    // ---- the hammer: spun round three times and let go
    Rigs.register('hl_hammer', function (spec) {
      return {
        radius: 140, at: spec.p,
        draw: function (pen, t) {
          if (far(pen, spec.p, 200)) return;
          var cyc = 7.0, u = t % cyc, spin = u < 3 ? u * u * 2.4 : 0;
          var f = frame(spec.p, spin);
          person(pen, f, { skirt: '#8a2a4a', stripe: '#2a5a3a', top: '#f2f2ee', skin: SKINS[3], arm: -1.6, arm2: -1.6, legs: '#e8e0d0' });
          if (u < 3) {
            var hx = Math.sin(spin) * 5, hz = Math.cos(spin) * 5;
            pen.rod([spec.p[0], spec.p[1] + 3.0, spec.p[2]], [spec.p[0] + hx, spec.p[1] + 2.0, spec.p[2] + hz], 0.12, '#6a5a3a');
            pen.part(frame([spec.p[0] + hx, spec.p[1] + 2.0, spec.p[2] + hz], 0), 'sph', [0, 0, 0], [1.0, 1.0, 1.0], '#3a3a40', { m: 'metal' });
          } else {
            var k = clamp((u - 3) / 1.6, 0, 1);
            pen.part(frame([spec.p[0] + 4 + k * 16, spec.p[1] + 2 + Math.sin(k * Math.PI) * 8 - (k >= 1 ? 1.5 : 0), spec.p[2] + 3], 0), 'sph',
                     [0, 0, 0], [1.0, 1.0, 1.0], '#3a3a40', { m: 'metal' });
          }
        }
      };
    });

    // ---- the tug of war: two teams heaving on the rope, the ribbon in
    // the middle swinging one way and the other
    Rigs.register('hl_tug', function (spec, ctx) {
      var cheer = 0;
      return {
        radius: 140, at: spec.p,
        update: function (dt, t) { cheer -= dt; if (cheer < 0) { cheer = 12; var nr = nearest(ctx, spec.p); if (nr.d < 60 && ctx.sound) ctx.sound('rr_hl_cheer', spec.p, 0.5); } },
        draw: function (pen, t) {
          if (far(pen, spec.p, 200)) return;
          var shift = Math.sin(t * 0.5) * 1.6 + Math.sin(t * 2.3) * 0.3;
          var p = spec.p;
          pen.rod([p[0] - 12 + shift, p[1] + 2.4, p[2]], [p[0] + 12 + shift, p[1] + 2.4, p[2]], 0.18, '#c8a86a');
          pen.part(frame([p[0] + shift, p[1] + 1.8, p[2]], 0), 'box', [0, 0, 0], [0.2, 1.0, 0.5], '#d82a2a');
          for (var side = -1; side <= 1; side += 2) {
            for (var i = 0; i < 4; i++) {
              var x = p[0] + shift + side * (3 + i * 2.2);
              person(pen, frame([x, p[1], p[2] + (i % 2 ? 0.6 : -0.6)], side < 0 ? Math.PI / 2 : -Math.PI / 2),
                     { top: side < 0 ? '#2a5a3a' : '#2a3a6a', skirt: tartan(side < 0 ? 1 : 2), stripe: '#e8e0d0', legs: '#e8e0d0',
                       skin: SKINS[(i + (side < 0 ? 0 : 2)) % 4], arm: -1.4, arm2: -1.4, nod: -0.3 });
            }
          }
        }
      };
    });

    // ---- a golden eagle, wheeling high over the bens
    Rigs.register('hl_eagle', function (spec, ctx) {
      var R = spec.r || 60, cry = 6 + Math.random() * 10;
      return {
        radius: 1e6, at: spec.p,
        update: function (dt) { cry -= dt; if (cry < 0) { cry = 18 + Math.random() * 14; if (ctx.sound) ctx.sound('rr_hl_eagle', spec.p, 0.6); } },
        draw: function (pen, t) {
          var a = t * 0.12 + (spec.p[0] * 0.01), p = spec.p;
          var x = p[0] + Math.cos(a) * R, z = p[2] + Math.sin(a) * R * 0.7, y = p[1] + Math.sin(t * 0.3) * 6;
          var f = frame([x, y, z], -a, 1);
          var flap = Math.sin(t * 1.6) * 0.15;
          pen.part(f, 'box', [0, 0, 0], [0.9, 0.7, 3.0], '#4a2e1a');
          pen.part(f, 'box', [0, 0.1, 1.7], [0.6, 0.6, 0.8], '#c8a050');
          pen.part(f, 'box', [0, -0.05, -1.9], [1.4, 0.2, 1.0], '#3a2414');
          for (var s = -1; s <= 1; s += 2) {
            var w = child(f, [s * 0.4, 0.1, 0.2], 0, 0, s * flap);
            pen.part(w, 'box', [s * 2.6, 0, 0], [5.2, 0.15, 1.6], '#4a2e1a');
            pen.part(w, 'box', [s * 5.4, 0, -0.2], [0.8, 0.12, 1.3], '#2a1a10');
          }
        }
      };
    });

    // ---- the stag on the ridge with his hinds; he lifts his head and
    // roars down the glen now and then
    Rigs.register('hl_stag', function (spec, ctx) {
      var roar = 8;
      function deer(pen, f, o) {
        for (var i = 0; i < 4; i++) {
          pen.part(f, 'box', [i % 2 ? 0.4 : -0.4, 0.85, i < 2 ? 1.1 : -1.0], [0.3, 1.7, 0.3], '#5a3a22');
        }
        pen.part(f, 'box', [0, 2.1, 0], [1.1, 1.0, 2.8], o.coat || '#8a4a26');
        pen.part(f, 'box', [0, 2.0, -1.45], [0.6, 0.5, 0.2], '#e8dcc8');
        var nk = child(f, [0, 2.4, 1.3], o.up ? -0.7 : 0.6, 0, 0);
        pen.part(nk, 'box', [0, 0.5, 0.2], [0.6, 1.4, 0.6], o.mane || o.coat || '#8a4a26');
        pen.part(nk, 'box', [0, 1.2, 0.6], [0.55, 0.55, 1.0], o.coat || '#8a4a26');
        if (o.antlers) {
          for (var s = -1; s <= 1; s += 2) {
            var an = child(nk, [s * 0.25, 1.5, 0.3], -0.3, 0, s * -0.5);
            pen.part(an, 'box', [0, 0.9, 0], [0.14, 1.8, 0.14], '#d8c8a8');
            pen.part(child(an, [0, 0.8, 0], 0.6, 0, 0), 'box', [0, 0.4, 0], [0.12, 0.8, 0.12], '#d8c8a8');
            pen.part(child(an, [0, 1.6, 0], -0.4, 0, s * -0.5), 'box', [0, 0.5, 0], [0.12, 1.0, 0.12], '#e8dcc0');
          }
        }
      }
      return {
        radius: 400, at: spec.p,
        update: function (dt) {
          roar -= dt;
          if (roar < 0) { roar = 20 + Math.random() * 12; if (ctx.sound) ctx.sound('rr_hl_roar', spec.p, 0.9); }
        },
        draw: function (pen, t) {
          var up = roar > 17;
          deer(pen, frame(spec.p, spec.face || 0), { antlers: true, up: up, mane: '#5a3218', coat: '#8a4626' });
          for (var i = 0; i < 2; i++) {
            var gz = Math.sin(t * 0.1 + i * 2) * 3;
            deer(pen, frame([spec.p[0] - 6 + i * 11, spec.p[1], spec.p[2] + 5 + gz], (spec.face || 0) + 1.2 + i), { coat: '#9a5a32', up: false });
          }
        }
      };
    });

    // ---- Nessie: now and then -- more often if someone is up on the
    // castle walls -- her humps and her long neck come up out of the loch,
    // she has a look round, and goes back under with a splash
    Rigs.register('hl_nessie', function (spec, ctx) {
      var showing = 0, wait = 30 + Math.random() * 30, splash = false, look = 0;
      return {
        radius: 900, at: spec.p,
        update: function (dt, t) {
          var nr = nearest(ctx, [spec.p[0] - 58, 0, spec.p[2] - 8]);
          var watcher = nr.p && nr.d < 26 && nr.p.pos[1] > 6;
          if (showing > 0) {
            showing -= dt;
            if (showing <= 0) { if (ctx.sound) ctx.sound('rr_hl_splash', spec.p, 1); wait = watcher ? 10 : 50 + Math.random() * 40; }
          } else {
            wait -= dt * (watcher ? 4 : 1);
            if (wait <= 0) { showing = 14; look = Math.random() * TAU; if (ctx.sound) ctx.sound('rr_hl_splash', spec.p, 0.8); }
          }
        },
        draw: function (pen, t) {
          if (showing <= 0) return;
          var rise = Math.min(1, (14 - showing) / 2.5) * Math.min(1, showing / 2.0);
          var p = spec.p, y = p[1] - 3 + rise * 3, dir = look + Math.sin(t * 0.15) * 0.3;
          var bx = p[0] + Math.sin(dir) * (14 - showing) * 0.8, bz = p[2] + Math.cos(dir) * (14 - showing) * 0.4;
          var f = frame([bx, y, bz], dir);
          for (var h = 0; h < 3; h++) pen.part(f, 'sph', [0, 0.2, -2.5 - h * 3.0], [2.6 - h * 0.4, 1.8 - h * 0.3, 2.6], '#2e4a3a');
          var nk = child(f, [0, 0.6, 0.4], -0.25 + Math.sin(t * 0.8) * 0.1, Math.sin(t * 0.5) * 0.5, 0);
          for (var s = 0; s < 6; s++) pen.part(nk, 'box', [0, 0.8 + s * 1.1, s * 0.25], [1.0 - s * 0.06, 1.2, 1.0 - s * 0.06], '#2e4a3a');
          var hd = child(nk, [0, 7.4, 1.6], 0.9, 0, 0);
          pen.part(hd, 'box', [0, 0, 0.4], [1.0, 0.9, 1.8], '#33503e');
          for (var e = -1; e <= 1; e += 2) pen.part(hd, 'box', [e * 0.45, 0.3, 0.6], [0.16, 0.2, 0.2], '#f2e8a0', { m: 'neon' });
          for (var w = 0; w < 4; w++) {
            var u = (t * 0.6 + w / 4) % 1;
            pen.part(frame([bx, p[1] + 0.05, bz], 0), 'cyl', [0, 0, 0], [6 + u * 14, 0.05, 6 + u * 14], '#e8f2f4', { a: 0.4 * (1 - u) * rise });
          }
        }
      };
    });

    // ---- the paddle steamer going up and down the loch, paddles turning,
    // smoke from her funnel, a whistle when she passes
    Rigs.register('hl_steamer', function (spec, ctx) {
      var half = spec.half || 360, puffs = [], puffAt = 0, lastDir = 0, dt = 1 / 60;
      return {
        radius: 1e6, at: spec.p,
        update: function (step) { dt = Math.min(0.1, step); },
        draw: function (pen, t) {
          var period = half * 4 / 7, u = (t % (2 * period)) / period, dir = u < 1 ? 1 : -1;
          var x = spec.p[0] - half + (u < 1 ? u : 2 - u) * 2 * half;
          if (dir !== lastDir) { lastDir = dir; if (ctx.sound) ctx.sound('rr_hl_whistle', [x, spec.p[1], spec.p[2]], 0.7); }
          var f = frame([x, spec.p[1], spec.p[2]], dir > 0 ? Math.PI / 2 : -Math.PI / 2);
          pen.part(f, 'box', [0, 0.6, 0], [7.0, 2.4, 30.0], '#1e1e22');
          pen.part(f, 'box', [0, 1.9, 0], [7.2, 0.4, 30.4], '#c8202a');
          pen.part(f, 'box', [0, 3.2, -1], [5.6, 2.2, 18.0], '#f2f0ea');
          pen.part(f, 'box', [0, 4.5, -1], [6.2, 0.3, 18.6], '#8a6a4a');
          pen.part(f, 'box', [0, 5.6, 6.5], [3.4, 1.8, 3.4], '#f2f0ea');
          pen.part(f, 'cyl', [0, 7.6, 1.5], [2.2, 5.0, 2.2], '#c8202a');
          pen.part(f, 'cyl', [0, 10.4, 1.5], [2.3, 0.8, 2.3], '#1e1e22');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 4.0, 1.8, 1.5], [1.4, 3.4, 6.4], '#1e1e22');
            var wh = child(f, [s * 4.2, 1.6, 1.5], -t * 2.4 * dir, 0, 0);
            for (var k = 0; k < 6; k++) pen.part(child(wh, [0, 0, 0], k * Math.PI / 6, 0, 0), 'box', [0, 0, 0], [0.5, 5.4, 0.4], '#c8202a');
          }
          puffAt -= dt;
          if (puffAt <= 0) { puffAt = 0.5; puffs.push({ x: x, y: spec.p[1] + 11, z: spec.p[2], t: 0 }); }
          puffs = puffs.filter(function (q) {
            q.t += dt;
            if (q.t > 5) return false;
            var k2 = q.t / 5;
            pen.part(frame([q.x - dir * q.t * 2, q.y + q.t * 2.4, q.z + q.t * 1.2], 0), 'sph', [0, 0, 0], [2 + k2 * 6, 2 + k2 * 5, 2 + k2 * 6],
                     '#e8e4dc', { a: 0.6 * (1 - k2) });
            return true;
          });
        }
      };
    });

    // ---- the wild haggis, running round its hill on legs shorter on the
    // uphill side -- and off like a shot if you get near it
    Rigs.register('hl_haggis', function (spec, ctx) {
      var R = spec.r || 12, ys = spec.ys || [], a = Math.random() * TAU, speed = 0.35, fright = 0, squeaked = 0;
      function yAt(ang) {
        if (!ys.length) return spec.p[1];
        var n = ys.length, u = (((ang % TAU) + TAU) % TAU) / TAU * n, k = Math.floor(u) % n;
        return ys[k] + (ys[(k + 1) % n] - ys[k]) * (u - Math.floor(u));
      }
      return {
        radius: 160, at: spec.p,
        update: function (dt, t) {
          var pos = [spec.p[0] + Math.cos(a) * R, 0, spec.p[2] + Math.sin(a) * R];
          var nr = nearest(ctx, pos);
          if (nr.d < 9) { if (fright <= 0 && ctx.sound) ctx.sound('rr_hl_squeak', pos, 0.9); fright = 3; }
          fright -= dt;
          a += dt * (fright > 0 ? 2.2 : speed);
        },
        draw: function (pen, t) {
          if (far(pen, spec.p, 160)) return;
          var x = spec.p[0] + Math.cos(a) * R, z = spec.p[2] + Math.sin(a) * R, y = yAt(a);
          var f = frame([x, y, z], -a);
          var bob = Math.abs(Math.sin(t * (fright > 0 ? 22 : 9))) * 0.25;
          pen.part(f, 'sph', [0, 1.0 + bob, 0], [1.6, 1.3, 2.0], '#8a5a32');
          pen.part(f, 'sph', [0, 1.5 + bob, 0.2], [1.3, 0.8, 1.6], '#a06a3a');
          pen.part(f, 'box', [0, 1.3 + bob, 1.05], [0.5, 0.4, 0.4], '#4a2a1a');
          for (var e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * 0.3, 1.55 + bob, 0.95], [0.14, 0.14, 0.1], '#1e1e1e');
          // the legs: long on the left, short on the right (it only ever goes round one way)
          for (var i = 0; i < 4; i++) {
            var left = i % 2 === 0, len = left ? 0.9 : 0.45;
            pen.part(f, 'box', [left ? -0.55 : 0.55, 0.55 + bob - len / 2 + (left ? 0 : 0.22), i < 2 ? 0.5 : -0.5], [0.2, len, 0.2], '#3a2414');
          }
          pen.part(f, 'box', [0, 2.1 + bob, -0.1], [1.0, 0.25, 0.7], '#b8302a');
        }
      };
    });

    // ---- the telephone box rings as you come up to it; step inside and
    // it stops (nobody there)
    Rigs.register('hl_phonebox', function (spec, ctx) {
      var ring = 0, lit = 0;
      return {
        radius: 120, at: spec.p,
        update: function (dt) {
          var nr = nearest(ctx, spec.p);
          lit = Math.max(0, lit - dt);
          if (nr.d < 9 && nr.d > 1.4) {
            ring -= dt;
            if (ring <= 0) { ring = 2.4; lit = 1.0; if (ctx.sound) ctx.sound('rr_hl_ring', spec.p, 0.9); }
          } else ring = 0.4;
        },
        draw: function (pen, t) {
          var p = spec.p;
          pen.part(frame([p[0], p[1] + 2.0, p[2]], 0), 'box', [0, 0, 0], [1.3, 2.6, 1.3], '#fff2c0', { m: 'neon', a: 0.25 + 0.5 * lit });
          pen.part(frame([p[0], p[1] + 3.6, p[2]], 0), 'box', [0, 0, 0], [0.5, 0.2, 0.5], '#fff2c0', { m: 'neon', a: 0.8 });
          if (lit > 0.5) pen.part(frame([p[0] + 0.3, p[1] + 2.4 + Math.sin(t * 60) * 0.03, p[2]], 0), 'box', [0, 0, 0], [0.5, 0.2, 0.2], '#1e1e1e');
        }
      };
    });

    // ---- the stone circle: stand by the middle stone a while and the
    // stones begin to hum, the light runs up them, motes rise
    Rigs.register('hl_stones', function (spec, ctx) {
      var stood = 0, glow = 0, hum = 0;
      return {
        radius: 220, at: spec.p,
        update: function (dt) {
          var nr = nearest(ctx, spec.p);
          stood = nr.d < 3.4 ? stood + dt : 0;
          if (stood > 3) glow = Math.min(1, glow + dt * 0.5); else glow = Math.max(0, glow - dt * 0.15);
          hum -= dt;
          if (glow > 0.2 && hum <= 0) { hum = 2.8; if (ctx.sound) ctx.sound('rr_hl_hum', spec.p, 0.9 * glow); }
        },
        draw: function (pen, t) {
          if (glow <= 0.01) return;
          var p = spec.p;
          for (var k = 0; k < 11; k++) {
            if (k === 7) continue;
            var a = k * TAU / 11 + 0.2, sx = p[0] + Math.cos(a) * 11, sz = p[2] + Math.sin(a) * 11;
            var up = 1 + 4 * ((t * 0.8 + k * 0.13) % 1);
            pen.part(frame([sx, p[1] + up, sz], -a), 'box', [0, 0, 0], [2.4, 0.3, 1.6], '#7af0ff', { m: 'neon', a: 0.6 * glow });
          }
          for (var m = 0; m < 16; m++) {
            var u = (t * 0.25 + m / 16) % 1, ang = m * 2.4 + t * 0.4;
            pen.part(frame([p[0] + Math.cos(ang) * (2 + u * 6), p[1] + 1 + u * 14, p[2] + Math.sin(ang) * (2 + u * 6)], 0), 'box', [0, 0, 0],
                     [0.3, 0.3, 0.3], '#c8f8ff', { m: 'neon', a: glow * (1 - u) });
          }
          pen.part(frame([p[0], p[1] + 0.08, p[2]], 0), 'cyl', [0, 0, 0], [24, 0.06, 24], '#7af0ff', { m: 'neon', a: 0.18 * glow });
        }
      };
    });

    // ---- the coos in their park, wandering from one spot to the next and
    // grazing (it is from here they get onto the railway)
    Rigs.register('hl_herd', function (spec, ctx) {
      var anchors = spec.anchors || [], ys = spec.ys || [], beasts = [];
      for (var i = 0; i < anchors.length; i++) beasts.push({ at: i, to: (i + 1) % anchors.length, u: h1(i) , ph: h1(i * 5) * TAU, coat: COATS[i % COATS.length], moo: 4 + h1(i * 2) * 20 });
      return {
        radius: 220, at: spec.p,
        update: function (dt, t) {
          beasts.forEach(function (b) {
            var graze = Math.sin(t * 0.08 + b.ph) > 0.2;
            if (!graze) b.u += dt * 0.025;
            if (b.u >= 1) { b.u = 0; b.at = b.to; b.to = Math.floor(h1(t + b.ph) * anchors.length) % anchors.length; if (b.to === b.at) b.to = (b.at + 1) % anchors.length; }
            b.moo -= dt;
            if (b.moo < 0) { b.moo = 18 + Math.random() * 25; if (ctx.sound) ctx.sound('rr_hl_moo', [anchors[b.at][0], ys[b.at] || spec.p[1], anchors[b.at][1]], 0.6); }
          });
        },
        draw: function (pen, t) {
          if (far(pen, spec.p, 260) || !anchors.length) return;
          beasts.forEach(function (b) {
            var a = anchors[b.at], c = anchors[b.to], k = smooth(b.u);
            var x = a[0] + (c[0] - a[0]) * k, z = a[1] + (c[1] - a[1]) * k, y = (ys[b.at] || 0) + ((ys[b.to] || 0) - (ys[b.at] || 0)) * k;
            var graze = Math.sin(t * 0.08 + b.ph) > 0.2;
            coo(pen, frame([x, y, z], Math.atan2(c[0] - a[0], c[1] - a[1])),
                { coat: b.coat, chew: t * 4 + b.ph, walk: graze ? 0 : 0.7, step: t * 5 + b.ph, look: graze ? 0 : Math.sin(t + b.ph) * 0.3,
                  swish: t * 2 + b.ph });
          });
        }
      };
    });

    // ---- the collie working the sheep at the fank, the shepherd with his
    // crook whistling it round
    Rigs.register('hl_collie', function (spec, ctx) {
      var fold = spec.fold || spec.p, bark = 6;
      return {
        radius: 160, at: spec.p,
        update: function (dt) { bark -= dt; if (bark < 0) { bark = 9 + Math.random() * 8; if (ctx.sound) ctx.sound('rr_hl_bark', spec.p, 0.6); } },
        draw: function (pen, t) {
          if (far(pen, spec.p, 200)) return;
          var a = t * 0.9, R = 9 + Math.sin(t * 0.4) * 3;
          var x = fold[0] + Math.cos(a) * R, z = fold[2] + Math.sin(a) * R;
          var f = frame([x, spec.p[1], z], -a + Math.PI);
          var run = Math.sin(t * 14) * 0.5;
          pen.part(f, 'box', [0, 1.0, 0], [0.7, 0.7, 2.0], '#1e1e1e');
          pen.part(f, 'box', [0, 1.0, 0.7], [0.72, 0.5, 0.6], '#f2f2ee');
          pen.part(f, 'box', [0, 1.35, 1.25], [0.6, 0.55, 0.7], '#1e1e1e');
          pen.part(f, 'box', [0, 1.2, 1.65], [0.3, 0.25, 0.4], '#f2f2ee');
          for (var i = 0; i < 4; i++) pen.part(child(f, [i % 2 ? 0.25 : -0.25, 0.7, i < 2 ? 0.7 : -0.7], run * (i % 2 ? 1 : -1), 0, 0), 'box', [0, -0.35, 0], [0.18, 0.7, 0.18], '#1e1e1e');
          pen.part(child(f, [0, 1.15, -1.0], 0.8, 0, Math.sin(t * 6) * 0.3), 'box', [0, 0, -0.4], [0.2, 0.2, 0.9], '#f2f2ee');
          person(pen, frame(spec.p, -Math.PI / 2 + Math.sin(t * 0.3) * 0.4), { top: '#5a5a3a', legs: '#3a3a2a', skin: SKINS[2], hat: '#4a4a3a',
                                                                          arm: -0.6, arm2: Math.sin(t * 2) > 0.8 ? -2.6 : -0.3, hold: [[0.14, 5.0, 0.14], '#6a4a2a'], holdAt: [0, -1.8, 0] });
        }
      };
    });

    // ---- a semaphore signal: its arm drops to let a train by now and
    // then, with a clunk, and comes back up
    Rigs.register('hl_semaphore', function (spec, ctx) {
      var last = -1;
      return {
        radius: 160, at: spec.p,
        draw: function (pen, t) {
          if (far(pen, spec.p, 220)) return;
          var slot = Math.floor((t + spec.p[0] * 0.1) / 20), u = ((t + spec.p[0] * 0.1) % 20) / 20;
          var off = u > 0.55 && u < 0.85;
          if (off !== (last === 1) && ctx.sound) { var nr = nearest(ctx, spec.p); if (nr.d < 40) ctx.sound('rr_hl_clunk', spec.p, 0.7); }
          last = off ? 1 : 0;
          var f = frame(spec.p, spec.face || 0);
          pen.part(f, 'box', [0, 6.0, 0], [0.5, 12.0, 0.5], '#e8e4dc');
          pen.part(f, 'box', [0, 12.2, 0], [0.7, 0.4, 0.7], '#2a2a2e');
          var arm = child(f, [0.4, 11.0, 0], 0, 0, off ? -0.7 : 0);
          pen.part(arm, 'box', [1.6, 0, 0], [3.2, 0.5, 0.15], '#c8202a');
          pen.part(arm, 'box', [2.4, 0, 0.09], [0.4, 0.5, 0.02], '#f2f2ee');
          pen.part(f, 'sph', [0.3, 10.2, 0.2], [0.4, 0.4, 0.4], off ? '#5aff7a' : '#ff4a3a', { m: 'neon' });
        }
      };
    });

    // ---- the kirk: its bell swings and rings the quarters, the clock's
    // hands go round
    Rigs.register('hl_bell', function (spec, ctx) {
      var rung = -1;
      return {
        radius: 300, at: spec.p,
        draw: function (pen, t) {
          var q = Math.floor(t / 45), u = t - q * 45, ringing = u < 5;
          if (ringing && Math.floor(u / 1.25) !== rung) { rung = Math.floor(u / 1.25); if (ctx.sound) ctx.sound('rr_hl_bell', spec.p, 0.8); }
          if (!ringing) rung = -1;
          var swing = ringing ? Math.sin(u * 5.0) * 0.6 : 0;
          var b = child(frame([spec.p[0], spec.p[1] + 1.2, spec.p[2]], 0), [0, 0, 0], swing, 0, 0);
          pen.part(b, 'cone', [0, -1.0, 0], [1.6, 1.8, 1.6], '#b8903a', { m: 'metal' });
          var c = spec.clock;
          if (c) {
            var mins = (t / 2) % 60, hrs = (t / 120) % 12;
            var f = frame(c, 0);
            pen.part(child(f, [0, 0, 0.06], 0, 0, -mins / 60 * TAU), 'box', [0, 0.6, 0], [0.14, 1.2, 0.06], '#1e1e1e');
            pen.part(child(f, [0, 0, 0.1], 0, 0, -hrs / 12 * TAU), 'box', [0, 0.4, 0], [0.18, 0.8, 0.06], '#1e1e1e');
          }
        }
      };
    });

    // ---- rowing boats at their moorings, bobbing
    Rigs.register('hl_boats', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          pts.forEach(function (q, i) {
            if (far(pen, q, 200)) return;
            var f = child(frame([q[0], q[1] + Math.sin(t * 1.2 + i) * 0.12, q[2]], q[3] || 0), [0, 0, 0], Math.sin(t * 0.9 + i) * 0.04, 0, Math.sin(t * 1.1 + i) * 0.05);
            pen.part(f, 'box', [0, 0.1, 0], [2.4, 0.9, 6.0], ['#2a5a7a', '#f2f0ea', '#8a2a2a', '#3a6a3a'][i % 4]);
            pen.part(f, 'box', [0, 0.5, 0], [2.0, 0.2, 5.4], '#8a6a4a');
            pen.part(f, 'box', [0, 0.65, 0.4], [2.0, 0.15, 0.6], '#6a4a2a');
            pen.part(f, 'box', [0, 0.9, 3.0], [0.5, 0.3, 0.6], ['#2a5a7a', '#f2f0ea', '#8a2a2a', '#3a6a3a'][i % 4]);
          });
        }
      };
    });

    // ---- the smiddy: the smith at his anvil, sparks off every blow
    Rigs.register('hl_forge', function (spec, ctx) {
      var sparks = [], hit = 0, dt = 1 / 60;
      return {
        radius: 120, at: spec.p,
        update: function (step) { dt = Math.min(0.1, step); },
        draw: function (pen, t) {
          if (far(pen, spec.p, 160)) return;
          var p = spec.p, u = (t * 1.4) % 1, down = u > 0.8;
          var f = frame([p[0] + 2.2, p[1] - 2.2, p[2]], -Math.PI / 2);
          person(pen, f, { top: '#3a3a3a', legs: '#2a2a2a', skin: SKINS[1], arm: down ? -0.6 : -2.6, arm2: -1.0,
                           hold: [[0.5, 0.5, 1.0], '#3a3a40'], holdAt: [0, -2.3, -0.4] });
          pen.part(frame([p[0], p[1] + 0.3, p[2]], 0), 'box', [0, 0, 0], [0.8, 0.12, 0.4], '#ff8a2a', { m: 'neon', a: 0.9 });
          if (down && hit !== Math.floor(t * 1.4)) {
            hit = Math.floor(t * 1.4);
            for (var i = 0; i < 8; i++) sparks.push({ x: p[0], y: p[1] + 0.4, z: p[2], vx: (Math.random() - 0.5) * 6, vy: 3 + Math.random() * 4, vz: (Math.random() - 0.5) * 6, t: 0 });
            var nr = nearest(ctx, p);
            if (nr.d < 40 && ctx.sound) ctx.sound('rr_hl_clank', p, 0.6);
          }
          var step = dt;
          sparks = sparks.filter(function (s) {
            s.t += step; s.vy -= 14 * step; s.x += s.vx * step; s.y += s.vy * step; s.z += s.vz * step;
            if (s.t > 0.7) return false;
            pen.part(frame([s.x, s.y, s.z], 0), 'box', [0, 0, 0], [0.16, 0.16, 0.16], '#ffd23a', { m: 'neon' });
            return true;
          });
        }
      };
    });

    // ---- the pub's sign, a coo on it, swinging on its bracket
    Rigs.register('hl_pubsign', function (spec) {
      return {
        radius: 120, at: spec.p,
        draw: function (pen, t) {
          if (far(pen, spec.p, 160)) return;
          var f = child(frame([spec.p[0], spec.p[1] + 1.1, spec.p[2]], Math.PI / 2), [0, 0, 0], 0, 0, Math.sin(t * 1.3) * 0.12);
          pen.part(f, 'box', [0, -1.2, 0], [2.6, 2.0, 0.16], '#5a2a1a');
          pen.part(f, 'box', [0, -1.2, 0.09], [2.2, 1.6, 0.04], '#e8dcc0');
          pen.part(f, 'box', [0, -1.3, 0.12], [1.2, 0.6, 0.04], '#c8642a');
          pen.part(f, 'box', [0.65, -1.05, 0.12], [0.4, 0.35, 0.04], '#c8642a');
          pen.part(f, 'box', [0.9, -0.85, 0.12], [0.6, 0.08, 0.04], '#f2e6c8');
          for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 1.0, 0.0, 0], [0.06, 0.5, 0.06], '#2a2420');
        }
      };
    });

    // ---- midges: a cloud of them round anybody down by the shore
    Rigs.register('hl_midges', function (spec, ctx) {
      return {
        radius: 1e6, at: spec.p,
        draw: function (pen, t) {
          players(ctx).forEach(function (pl, i) {
            if (pl.pos[2] < spec.p[2] - 30 || Math.abs(pl.pos[0] - spec.p[0]) > (spec.half || 300)) return;
            if (rainAt(t) > 0.5) return;
            for (var m = 0; m < 14; m++) {
              var a = t * (3 + h1(m) * 4) + m * 1.3;
              pen.part(frame([pl.pos[0] + Math.cos(a) * (1.2 + h1(m + 3) * 1.5), pl.pos[1] + 4.6 + Math.sin(a * 1.7) * 0.8,
                              pl.pos[2] + Math.sin(a) * (1.2 + h1(m + 7) * 1.5)], 0), 'box', [0, 0, 0], [0.09, 0.09, 0.09], '#1e1e1e');
            }
          });
        }
      };
    });

    // ---- folk about the place
    Rigs.register('hl_folk', function (spec, ctx) {
      var role = spec.role || 'villager', seed = spec.seed || 0, face = spec.face || 0;
      var start = spec.p.slice();
      return {
        radius: 90, at: spec.p,
        draw: function (pen, t) {
          if (far(pen, spec.p, 170)) return;
          var p = spec.p, ph = t + seed * 1.7;
          var base = { top: TOPS[seed % TOPS.length], legs: '#3a3a3a', skin: SKINS[seed % 4] };
          var o = {}, k;
          for (k in base) o[k] = base[k];
          if (role === 'cooper') {
            o.arm = (ph * 2) % 1 > 0.7 ? -0.8 : -2.4; o.hold = [[0.4, 0.4, 1.0], '#5a4a3a'];
            person(pen, frame(p, face), o);
            pen.part(frame([p[0], p[1], p[2] + 1.8], 0), 'cyl', [0, 1.0, 0], [1.7, 2.0, 1.7], '#7a5032');
          } else if (role === 'angler') {
            var cast = Math.sin(ph * 0.6);
            o.arm = -1.8 + cast * 0.8; o.hat = '#5a6a3a'; o.top = '#5a6a3a'; o.legs = '#3a4a3a';
            o.hold = [[0.1, 6.0, 0.1], '#3a2a1a'];
            person(pen, frame(p, face), o);
            var tip = [p[0] + Math.sin(face) * (6 + cast * 2), p[1] + 6 + cast * 2, p[2] + Math.cos(face) * (6 + cast * 2)];
            pen.rod(tip, [p[0] + Math.sin(face) * 11, p[1] - 0.9, p[2] + Math.cos(face) * 11], 0.04, '#e8e8e8');
          } else if (role === 'crofter') {
            var dig = (ph * 0.8) % 1;
            o.arm = -1.2 - dig * 0.8; o.arm2 = -1.0; o.nod = 0.4; o.hat = '#4a4a3a';
            o.hold = [[0.14, 4.0, 0.14], '#6a4a2a'];
            person(pen, frame(p, face), o);
            pen.part(frame([p[0] + 1.8, p[1] + 0.4, p[2]], face), 'box', [0, 0, 0], [0.9, 0.5, 1.6], '#3e2c20');
          } else if (role === 'drinker') {
            o.arm = Math.sin(ph * 0.5) > 0.6 ? -2.4 : -1.2; o.hold = [[0.4, 0.7, 0.4], '#c8902a'];
            o.look = Math.sin(ph * 0.3) * 0.4;
            person(pen, frame(p, face), o);
          } else if (role === 'fisher') {
            o.sit = true; o.arm = -1.4; o.hat = '#e8c84a'; o.top = '#e8c84a';
            o.hold = [[0.1, 5.0, 0.1], '#3a2a1a'];
            person(pen, frame([p[0], p[1] - 1.6, p[2]], face), o);
          } else if (role === 'minister') {
            o.top = '#1e1e22'; o.legs = '#1e1e22'; o.arm = -0.4; o.arm2 = -0.6; o.look = Math.sin(ph * 0.2) * 0.6;
            person(pen, frame(p, face), o);
            pen.part(frame([p[0], p[1] + 4.25, p[2]], face), 'box', [0, 0, 0.52], [0.4, 0.3, 0.05], '#f2f2ee');
          } else if (role === 'spectator') {
            var cheer = Math.sin(ph * 0.7 + seed) > 0.85;
            o.arm = cheer ? -2.9 : -0.4; o.arm2 = cheer ? -2.9 : -0.3; o.spread = cheer ? 0.4 : 0.05;
            if (seed % 3 === 0) { o.skirt = tartan(seed); o.legs = '#e8e0d0'; }
            if (seed % 4 === 1) o.hat = '#4a4a3a';
            person(pen, frame(p, face), o);
          } else if (role === 'walker') {
            var u = (t * 0.03 + seed * 0.2) % 2, back = u > 1, f2 = back ? 2 - u : u;
            var q = [start[0] + Math.sin(face) * f2 * 24, start[1], start[2] + Math.cos(face) * f2 * 24];
            o.walk = t * 5; o.top = ['#c8202a', '#2a6ab8', '#e8a82a'][seed % 3]; o.legs = '#3a3a3a'; o.hat = '#3a3a3a';
            o.hold = [[0.12, 4.2, 0.12], '#8a8a8a'];
            person(pen, frame(q, face + (back ? Math.PI : 0)), o);
            pen.part(frame(q, face + (back ? Math.PI : 0)), 'box', [0, 3.4, -0.85], [1.4, 2.0, 0.8], '#3a5a3a');
          } else {
            o.arm = Math.sin(ph * 1.3) > 0.5 ? -1.6 : -0.3; o.look = Math.sin(ph * 0.4) * 0.5;
            if (seed % 2) { o.skirt = '#5a3a6a'; o.legs = '#5a3a6a'; o.stripe = '#5a3a6a'; }
            person(pen, frame(p, face), o);
          }
        }
      };
    });
  }

  // ===================================================== arrival scene
  /* A wet Highland afternoon clearing: the bens in mist, a shower's streaks
     blowing through and the sun breaking out behind it, a rainbow coming
     up over the glen; the great viaduct striding across, a train on it
     under its smoke, the castle on its island in the loch -- and down in
     the heather a herd of Highland coos ambling onto the line. The name
     unrolls on a tartan band. */
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, lerp = K.lerp, outBack = K.outBack;
    var dot = K.dot, additive = K.additive, between = K.between, rgba = K.rgba, fitSize = K.fitSize;

    function cooSide(ctx, x, y, s, coat, t, ph, walking) {
      // a coo side-on, facing left, for the arrival scene
      ctx.save();
      ctx.translate(x, y); ctx.scale(s, s);
      var step = walking ? Math.sin(t * 6 + ph) * 6 : 0;
      ctx.fillStyle = '#3e2414';
      [[-34, step], [-18, -step], [20, step], [34, -step]].forEach(function (l) { ctx.fillRect(l[0] + l[1] * 0.3, 0, 9, 30); });
      ctx.fillStyle = coat;
      ctx.beginPath(); ctx.moveTo(-50, -4); ctx.lineTo(-46, -46); ctx.lineTo(44, -50); ctx.lineTo(52, -6);
      ctx.lineTo(40, 6); ctx.lineTo(-40, 8); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#9a4a22';
      for (var i = 0; i < 9; i++) ctx.fillRect(-46 + i * 10.6, -2, 8, 12 + (i % 2) * 5);
      ctx.fillStyle = '#e08a42'; ctx.fillRect(-44, -52, 86, 9);
      // the tail, swishing
      ctx.strokeStyle = coat; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(50, -40); ctx.quadraticCurveTo(62 + Math.sin(t * 3 + ph) * 6, -20, 58, 4); ctx.stroke();
      // the head, low, the fringe, the horns
      ctx.save(); ctx.translate(-50, -30); ctx.rotate(0.15 + Math.sin(t * 4 + ph) * 0.04);
      ctx.fillStyle = coat; ctx.fillRect(-26, -12, 30, 28);
      ctx.fillStyle = '#4a2a1a'; ctx.fillRect(-34, 4, 12, 14);
      ctx.fillStyle = '#eaa050'; ctx.fillRect(-28, -16, 30, 14);
      ctx.strokeStyle = '#f2e6c8'; ctx.lineWidth = 5; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(-12, -14); ctx.quadraticCurveTo(-46, -20, -50, -46); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-6, -14); ctx.quadraticCurveTo(18, -24, 22, -44); ctx.stroke();
      ctx.restore();
      ctx.restore();
    }

    Intro.register('rr_highland', {
      name: 'Glenmorrow Viaduct',
      tagline: 'Push it over the viaduct -- and shoo the coos off your line.',
      accent: '#c27ab8',
      cues: [[0.2, 'rr_hl_pipes', 0.8], [1.0, 'rr_hl_whistle', 0.7], [1.9, 'rr_hl_moo', 0.9], [2.7, 'rr_hl_eagle', 0.6],
             [3.3, 'rr_hl_pipes', 0.8], [3.7, 'rr_hl_moo', 0.8], [4.6, 'rr_hl_bell', 0.8], [4.9, 'slam', 0.25]],
      shakes: [[4.9, 4, 0.25]],
      tagY: 470, tagAt: 5.1,
      setup: function (r) {
        var d = { drops: [], heather: [], puffs: [], bens: [], gorse: [] };
        for (var i = 0; i < 160; i++) d.drops.push({ x: r() * (VW + 300), y: r() * VH, l: between(r, 14, 30) });
        for (i = 0; i < 140; i++) d.heather.push({ x: r() * VW, y: between(r, 770, 900), s: between(r, 6, 16),
                                                   c: ['#8a4a7a', '#a2649a', '#6a8a3e', '#7a3a6a'][Math.floor(r() * 4)] });
        for (i = 0; i < 7; i++) d.bens.push({ x: -100 + i * 300 + between(r, -40, 40), h: between(r, 220, 330), w: between(r, 280, 420) });
        return d;
      },
      draw: function (ctx, t, d) {
        var clear = seg(t, 1.0, 3.0);
        var sky = ctx.createLinearGradient(0, 0, 0, 640);
        sky.addColorStop(0, lerp(0, 1, clear) > 0.5 ? '#5a7290' : '#4a5a6e');
        sky.addColorStop(0.7, clear > 0.5 ? '#e8d8b8' : '#9aa4ac');
        sky.addColorStop(1, '#d8c8a8');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        // the sun breaking through, low in the west
        additive(ctx, function () { dot(ctx, '#fff0c0', 180, 210, 260, 0.5 * clear); dot(ctx, '#ffffff', 180, 210, 60, 0.6 * clear); });
        // the rainbow over the glen
        var bow = seg(t, 2.2, 3.4);
        if (bow > 0) {
          ['#ff4a4a', '#ff9a3a', '#ffe84a', '#5ad85a', '#4a9aff', '#7a5aff'].forEach(function (c, i) {
            ctx.strokeStyle = rgba(c, 0.32 * bow); ctx.lineWidth = 14;
            ctx.beginPath(); ctx.arc(1040, 760, 520 - i * 14, Math.PI * 1.05, Math.PI * 1.95); ctx.stroke();
          });
        }
        // the bens, in mist
        d.bens.forEach(function (bn, i) {
          ctx.fillStyle = i % 2 ? '#6a6e84' : '#5a6276';
          ctx.beginPath(); ctx.moveTo(bn.x - bn.w / 2, 560); ctx.lineTo(bn.x - bn.w * 0.1, 560 - bn.h); ctx.lineTo(bn.x + bn.w * 0.15, 560 - bn.h * 0.9);
          ctx.lineTo(bn.x + bn.w / 2, 560); ctx.closePath(); ctx.fill();
        });
        ctx.fillStyle = 'rgba(232,236,240,0.35)'; ctx.fillRect(0, 380 + Math.sin(t) * 6, VW, 60);
        // the loch, silver, the castle on its island
        ctx.fillStyle = '#8aa0b0'; ctx.fillRect(0, 560, VW, 70);
        ctx.fillStyle = 'rgba(255,255,255,0.25)';
        for (var w = 0; w < 12; w++) ctx.fillRect((w * 150 + t * 20) % VW, 580 + (w % 3) * 14, 60, 2);
        ctx.fillStyle = '#4a4a46'; ctx.fillRect(170, 548, 120, 18);
        ctx.fillStyle = '#6a665e'; ctx.fillRect(196, 470, 60, 80); ctx.fillRect(184, 500, 90, 50);
        for (var m = 0; m < 6; m++) ctx.fillRect(196 + m * 11, 462, 6, 8);
        ctx.fillRect(268, 486, 22, 64);
        // the far hillside and the viaduct across the glen
        ctx.fillStyle = '#5a7a3e';
        ctx.beginPath(); ctx.moveTo(0, 640); ctx.lineTo(0, 520); ctx.quadraticCurveTo(300, 470, 520, 520); ctx.lineTo(520, 640); ctx.fill();
        ctx.beginPath(); ctx.moveTo(VW, 640); ctx.lineTo(VW, 500); ctx.quadraticCurveTo(1300, 470, 1100, 520); ctx.lineTo(1100, 640); ctx.fill();
        var vy = 470, vx0 = 470, vx1 = 1160;
        ctx.fillStyle = '#a8a294';
        ctx.fillRect(vx0, vy, vx1 - vx0, 22);
        for (var a = 0; a < 9; a++) {
          var ax = vx0 + a * (vx1 - vx0) / 9;
          ctx.fillRect(ax, vy + 20, 14, 170);
        }
        ctx.fillStyle = '#c2bcae';
        for (a = 0; a < 9; a++) {
          var bx = vx0 + 14 + a * (vx1 - vx0) / 9, bw = (vx1 - vx0) / 9 - 14;
          ctx.beginPath(); ctx.moveTo(bx, vy + 22); ctx.lineTo(bx + bw, vy + 22); ctx.lineTo(bx + bw, vy + 60);
          ctx.arc(bx + bw / 2, vy + 60, bw / 2, 0, Math.PI, true); ctx.closePath();
          ctx.fillStyle = '#a8a294'; ctx.fill();
        }
        ctx.fillStyle = '#8a8478'; ctx.fillRect(vx0 - 6, vy - 6, vx1 - vx0 + 12, 8);
        // the train going over, under its smoke
        var tx = lerp(vx0 - 200, vx1 + 60, seg(t, 0.6, 4.6));
        ctx.fillStyle = '#2a2a2e'; ctx.fillRect(tx, vy - 34, 70, 28); ctx.fillRect(tx + 52, vy - 52, 12, 20);
        ctx.fillStyle = '#7a2a2a'; for (var c = 1; c < 4; c++) ctx.fillRect(tx - c * 62, vy - 30, 56, 24);
        for (var pf = 0; pf < 9; pf++) {
          var age = (t * 1.6 + pf * 0.37) % 3;
          ctx.fillStyle = rgba('#f2f0ea', 0.6 * (1 - age / 3));
          ctx.beginPath(); ctx.arc(tx + 58 - age * 60, vy - 60 - age * 40, 12 + age * 18, 0, K.TAU); ctx.fill();
        }
        // the near slope: heather and the line along it
        ctx.fillStyle = '#6a8a3e';
        ctx.beginPath(); ctx.moveTo(0, VH); ctx.lineTo(0, 720); ctx.quadraticCurveTo(800, 660, VW, 700); ctx.lineTo(VW, VH); ctx.fill();
        ctx.fillStyle = '#6a6460'; ctx.fillRect(0, 744, VW, 22);
        ctx.fillStyle = '#5a3a26'; for (var sl = 0; sl < 40; sl++) ctx.fillRect(sl * 42, 750, 16, 12);
        ctx.fillStyle = '#9a9aa2'; ctx.fillRect(0, 748, VW, 4); ctx.fillRect(0, 758, VW, 4);
        d.heather.forEach(function (h) { ctx.fillStyle = h.c; ctx.beginPath(); ctx.arc(h.x, h.y, h.s, 0, K.TAU); ctx.fill(); });
        // the coos, ambling on from the right and stopping on the line
        var coats = ['#c8642a', '#d8803e', '#b8562a', '#e0a060'];
        for (var i = 0; i < 4; i++) {
          var arrive = seg(t, 1.2 + i * 0.35, 2.6 + i * 0.35);
          var cx = lerp(VW + 160 + i * 90, 700 + i * 150, outBack(arrive));
          cooSide(ctx, cx, 742 + (i % 2) * 6, 0.95 + (i % 2) * 0.1, coats[i], t, i * 1.3, arrive > 0 && arrive < 1);
        }
        // the shower: streaks blowing through, thinning as it clears
        var rain = 1 - seg(t, 1.6, 3.2);
        if (rain > 0) {
          ctx.strokeStyle = rgba('#dce6ee', 0.5 * rain); ctx.lineWidth = 2;
          ctx.beginPath();
          d.drops.forEach(function (dr) {
            var y = (dr.y + t * 900) % VH, x = (dr.x - t * 200) % (VW + 300);
            ctx.moveTo(x, y); ctx.lineTo(x - dr.l * 0.3, y + dr.l);
          });
          ctx.stroke();
        }
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'Glenmorrow Viaduct').toUpperCase();
        var k = seg(t, 4.4, 5.0);
        if (k <= 0) return;
        ctx.save();
        ctx.translate(800, 250);
        var size = fitSize(ctx, name, 'bold #px ' + HEAVY, 88, 1080, 0.06);
        ctx.font = 'bold ' + size + 'px ' + HEAVY;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        var full = Math.min(1260, ctx.measureText(name).width + 160), w = full * outBack(k);
        // a band of tartan unrolling from the middle
        ctx.save();
        ctx.beginPath(); ctx.rect(-w / 2, -78, w, 156); ctx.clip();
        ctx.fillStyle = '#1e4a2e'; ctx.fillRect(-full / 2, -78, full, 156);
        for (var i = -20; i < 20; i++) {
          ctx.fillStyle = 'rgba(30,40,90,0.55)'; ctx.fillRect(i * 64, -78, 26, 156);
          ctx.fillStyle = 'rgba(184,48,42,0.6)'; ctx.fillRect(i * 64 + 36, -78, 5, 156);
        }
        for (var j = -2; j <= 2; j++) {
          ctx.fillStyle = 'rgba(30,40,90,0.45)'; ctx.fillRect(-full / 2, j * 52 - 12, full, 24);
          ctx.fillStyle = 'rgba(232,200,74,0.5)'; ctx.fillRect(-full / 2, j * 52 + 16, full, 3);
        }
        ctx.strokeStyle = '#e8c84a'; ctx.lineWidth = 6; ctx.strokeRect(-full / 2 + 8, -70, full - 16, 140);
        ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 12;
        ctx.fillStyle = '#f6eedc';
        ctx.fillText(name, 0, 6);
        ctx.restore();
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
    function cooAt(k, x, y, z, yaw, coat, turn) {
      var parts = [
        { t: 'box', p: [-0.55, 0.62, 1.05], s: [0.44, 1.25, 0.44], c: '#3e2414' },
        { t: 'box', p: [0.55, 0.62, 1.05], s: [0.44, 1.25, 0.44], c: '#3e2414' },
        { t: 'box', p: [-0.55, 0.62, -1.05], s: [0.44, 1.25, 0.44], c: '#3e2414' },
        { t: 'box', p: [0.55, 0.62, -1.05], s: [0.44, 1.25, 0.44], c: '#3e2414' },
        { t: 'box', p: [0, 1.85, 0], s: [1.6, 1.2, 2.9], c: coat },
        { t: 'box', p: [0, 1.3, 0], s: [1.8, 0.55, 2.5], c: '#9a4a22' },
        { t: 'box', p: [0, 2.5, -0.15], s: [1.35, 0.32, 2.3], c: '#e08a42' },
        { t: 'box', p: [0, 1.7, -1.55], s: [0.2, 1.1, 0.2], c: coat },
        { t: 'box', p: [turn * 0.3, 2.0, 1.95], s: [0.95, 0.9, 1.0], c: coat },
        { t: 'box', p: [turn * 0.45, 1.75, 2.5], s: [0.7, 0.5, 0.35], c: '#4a2a1a' },
        { t: 'box', p: [turn * 0.35, 2.35, 2.25], s: [1.15, 0.5, 0.5], c: '#eaa050' },
        { t: 'box', p: [turn * 0.3 - 0.95, 2.45, 1.85], s: [1.2, 0.2, 0.2], c: '#efe2c2', r: [0, 0, 0.25] },
        { t: 'box', p: [turn * 0.3 + 0.95, 2.45, 1.85], s: [1.2, 0.2, 0.2], c: '#efe2c2', r: [0, 0, -0.25] },
        { t: 'box', p: [turn * 0.3 - 1.55, 2.95, 1.85], s: [0.16, 0.8, 0.16], c: '#f6eedc', r: [0, 0, 0.3] },
        { t: 'box', p: [turn * 0.3 + 1.55, 2.95, 1.85], s: [0.16, 0.8, 0.16], c: '#f6eedc', r: [0, 0, -0.3] }
      ];
      k.attach(x, y, z, yaw, parts);
    }
    Thumbs.registerWorld('rr_highland', {
      sky: { top: '#56708e', horizon: '#e2dacb', sun: [-0.6, 0.4, 0.5], clouds: 1.0, tint: '#fff0dc' },
      camera: [[-16, 10, 26], [7, 1.0, -9], 52],
      build: function (parts, k) {
        // the near bank, the glen far below with its river, the far bank and the hills beyond
        k.box([0, -0.3, 82], [300, 0.6, 104], '#6a8a3e', { st: 1 });
        for (var st = 0; st < 5; st++) {
          k.box([0, -3.6 * st - 2.1, 28 - st * 3.0], [300, 3.6, 3.0], st % 2 ? '#7a7874' : '#6a8a4a');
          k.box([0, -3.6 * st - 2.1, -60 + st * 3.0], [300, 3.6, 3.0], st % 2 ? '#7a7874' : '#6a8a4a');
        }
        k.box([0, -18.3, -16], [300, 0.6, 76], '#5a9a3e', { st: 1 });
        k.box([0, -17.9, -14], [300, 0.2, 9], '#6a8a9a', { m: 'glass', a: 0.85 });
        k.box([0, -0.3, -112], [300, 0.6, 104], '#6a8a3e', { st: 1 });
        k.shape('sph', [90, -20, -170], [180, 120, 140], '#6a6478');
        k.shape('sph', [-40, -30, -190], [200, 110, 150], '#5e6a6a');
        k.shape('sph', [180, -30, -120], [160, 100, 160], '#74708a');
        // the viaduct striding over: deck, parapets, piers, arches
        var DY = 0;
        k.box([10, DY - 0.7, -20], [14, 1.4, 124], '#8a847a');
        k.box([3.6, DY + 0.65, -20], [0.8, 1.3, 124], '#9a948a');
        k.box([16.4, DY + 0.65, -20], [0.8, 1.3, 124], '#9a948a');
        for (var i = 0; i < 10; i++) {
          var z = 28 - i * 11.2;
          k.box([10, -9.3, z], [9.6, 18.6, 2.6], '#9a948a');
          if (i < 9) {
            k.box([10, -2.9, z - 5.6], [9.6, 3.0, 8.6], '#9a948a');
            for (var v = 0; v < 7; v++) {
              var th = Math.PI * (v + 0.5) / 7;
              k.box([10, -4.4 + Math.sin(th) * 4.6, z - 5.6 + Math.cos(th) * 4.6], [10.0, 0.6, 2.1], '#c2bcae', { r: [-th + Math.PI / 2, 0, 0] });
            }
          }
        }
        k.box([6, 0.2, -20], [5.6, 0.36, 124], '#6a6460');
        k.box([5.2, 0.5, -20], [0.36, 0.3, 124], '#9a9aa2', { m: 'metal' });
        k.box([6.8, 0.5, -20], [0.36, 0.3, 124], '#9a9aa2', { m: 'metal' });
        // our cart stopped on the viaduct, held by the coos on the line
        cart(k, 6, 0, 10, Math.PI, RED);
        cooAt(k, 6.4, 0, -5, Math.PI / 2 + 0.3, '#c8642a', 1);
        cooAt(k, 9.6, 0, -9.5, -Math.PI / 2 - 0.2, '#d8803e', -1);
        cooAt(k, 4.8, 0, -13, Math.PI / 2, '#b8562a', 0.6);
        cooAt(k, 11.8, 0, -3.0, Math.PI - 0.6, '#e0a060', 0);
        k.player(13.6, 1.5, Math.PI + 0.5, { anim: 'run', time: 0.3, wear: cap(RED) });
        k.player(8.6, 14.0, Math.PI, { anim: 'idle', time: 0.2, wear: cap(RED) });
        k.player(12.6, -14, 0.4, { anim: 'idle', time: 0.6, wear: cap(BLUE) });
        // heather on the near bank
        for (var h = 0; h < 10; h++) k.shape('sph', [-30 + h * 3.0, -0.2, 36 + (h % 3) * 2.5], [2.4, 1.0, 2.4], h % 2 ? '#7a4a6e' : '#8e5a84');
      }
    });
  }
})(window);
