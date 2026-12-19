/* Rail Rivals -- Fire Mountain (app/game/maps/events/rail_rivals/firemountain.py).

   One script for the line, loaded with the game after the world's own and
   on the world page for its picture:

   * its sounds: the mountain's rumble, the lava's hiss, the diverter's
     gate and bell, the cane train's whistle, the luau's drums and
     ukulele, the whale, the chickens, the surf;
   * its twist as the Game View draws it (RailTwists.lava, for the plugin
     in rail_rivals.js): the lava running down its channel to the
     diverter and on down whichever branch the gate sends it -- molten and
     glowing at its head, crusting black behind -- the gate swinging
     across the fork, the wheel spinning, the rings and the beacon at the
     wheel, the pools steaming;
   * its moving scenery (rigs): the volcano's plume and its lava fall,
     palms in the trade wind, the surf, surfers and an outrigger canoe, a
     whale breaching offshore, the luau's hula dancers and drummers, the
     cane train round its loop, the mill's cane carrier, the wharf crane,
     the light, a passing shower and its rainbow, nene and chickens, the
     seismograph scribbling at the observatory -- and a honu that slips
     away into the surf, and a tiki whose eyes light up when you stand
     before it;
   * its arrival scene and its world-page picture. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function hex3(r, g, b) {
    function c(v) { var n = Math.round(clamp(v, 0, 1) * 255).toString(16); return n.length < 2 ? '0' + n : n; }
    return '#' + c(r) + c(g) + c(b);
  }
  function h1(n) { var s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
  function groundAt(g, x, z, fallback) {
    if (!g || !g.h) return fallback;
    var fx = clamp((x - g.x0) / g.s, 0, g.nx - 1.001), fz = clamp((z - g.z0) / g.s, 0, g.nz - 1.001);
    var i = Math.floor(fx), j = Math.floor(fz), u = fx - i, v = fz - j;
    var a = g.h[j * g.nx + i], b = g.h[j * g.nx + i + 1], c = g.h[(j + 1) * g.nx + i], d = g.h[(j + 1) * g.nx + i + 1];
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
  }

  // ============================================================= sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('rr_fm_rumble', function (vol) {
      this.noise({ filter: 'lowpass', freq: 160, dur: 2.6, gain: 0.22 * vol });
      this.tone({ type: 'sine', freq: 34, freqEnd: 28, dur: 2.4, gain: 0.14 * vol });
    });
    GA.register('rr_fm_hiss', function (vol) {
      this.noise({ filter: 'highpass', freq: 2200, dur: 1.2, gain: 0.07 * vol });
      for (var i = 0; i < 3; i++) {
        this.later(150 + i * 230, function () { this.noise({ filter: 'bandpass', freq: 500, freqEnd: 200, dur: 0.12, gain: 0.08 * vol }); });
      }
    });
    GA.register('rr_fm_clank', function (vol) {
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 300, dur: 0.5, gain: 0.18 * vol });
      this.tone({ type: 'square', freq: 110, freqEnd: 70, dur: 0.4, gain: 0.1 * vol });
    });
    GA.register('rr_fm_bell', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 380, function () {
          this.tone({ type: 'triangle', freq: 660, freqEnd: 650, dur: 0.6, gain: 0.08 * vol });
          this.tone({ type: 'sine', freq: 1320, dur: 0.3, gain: 0.02 * vol });
        });
      }
    });
    GA.register('rr_fm_whistle', function (vol) {
      this.tone({ type: 'square', freq: 880, freqEnd: 900, dur: 0.5, gain: 0.04 * vol });
      this.tone({ type: 'square', freq: 1108, freqEnd: 1120, dur: 0.5, gain: 0.03 * vol });
    });
    GA.register('rr_fm_drums', function (vol) {
      [0, 240, 480, 600, 720, 960].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'sine', freq: i % 3 ? 120 : 80, freqEnd: 50, dur: 0.22, gain: 0.12 * vol }); });
      }, this);
      [523, 659, 784, 659].forEach(function (f, i) {
        this.later(i * 240, function () { this.tone({ type: 'triangle', freq: f, dur: 0.2, gain: 0.03 * vol }); });
      }, this);
    });
    GA.register('rr_fm_whale', function (vol) {
      this.tone({ type: 'sine', freq: 220, freqEnd: 440, dur: 1.4, gain: 0.05 * vol });
      this.later(1500, function () { this.tone({ type: 'sine', freq: 400, freqEnd: 180, dur: 1.6, gain: 0.05 * vol }); });
    });
    GA.register('rr_fm_splash', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 200, dur: 1.2, gain: 0.2 * vol });
    });
    GA.register('rr_fm_chicken', function (vol) {
      [0, 140, 280, 560].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'sawtooth', freq: i === 3 ? 900 : 700, freqEnd: i === 3 ? 600 : 760, dur: i === 3 ? 0.4 : 0.08, gain: 0.03 * vol }); });
      }, this);
    });
    GA.register('rr_fm_giggle', function (vol) {
      [0, 110, 220, 330, 470].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'sine', freq: 900 + (i % 2) * 260, freqEnd: 1100 + (i % 2) * 200, dur: 0.08, gain: 0.05 * vol }); });
      }, this);
    });
    GA.register('rr_fm_mill', function (vol) {
      this.tone({ type: 'sawtooth', freq: 392, freqEnd: 386, dur: 2.0, gain: 0.035 * vol });
      this.tone({ type: 'sawtooth', freq: 494, freqEnd: 488, dur: 2.0, gain: 0.03 * vol });
      this.tone({ type: 'sawtooth', freq: 587, freqEnd: 580, dur: 2.0, gain: 0.025 * vol });
      this.noise({ filter: 'highpass', freq: 3000, dur: 2.0, gain: 0.03 * vol });
    });
    GA.register('rr_fm_bat', function (vol) {
      this.noise({ filter: 'bandpass', freq: 2400, freqEnd: 1200, dur: 0.08, gain: 0.3 * vol });
      this.tone({ type: 'triangle', freq: 900, freqEnd: 500, dur: 0.06, gain: 0.08 * vol });
    });
    GA.register('rr_fm_cheer', function (vol) {
      this.noise({ filter: 'bandpass', freq: 900, dur: 1.6, gain: 0.12 * vol });
      this.noise({ filter: 'bandpass', freq: 1800, freqEnd: 1500, dur: 1.2, gain: 0.06 * vol });
    });
    GA.register('rr_fm_honk', function (vol) {
      this.tone({ type: 'sawtooth', freq: 330, freqEnd: 300, dur: 0.18, gain: 0.04 * vol });
      this.later(240, function () { this.tone({ type: 'sawtooth', freq: 330, freqEnd: 290, dur: 0.2, gain: 0.04 * vol }); });
    });
  }

  // ========================================================= the twist
  /* The lava, drawn from the race's state: down the main channel from
     the vent and on down whichever branch the gate fed it, molten and
     bright at its head, darkening and crusting behind until it cools; the
     gate across the fork, swinging; the wheel turning; the pools at the
     branches' ends glowing and steaming when the lava gets there. */
  var Twists = global.RailTwists || (global.RailTwists = {});
  Twists.lava = function (ctx) {
    var V = 13.0, FLOW = 26.0, HOT = 9.0, GATE_R = 4.6;
    var GATE_YAW = 2.59;       // the gate's heading (from +z) closing the east branch; -this closes the west
    var main = null, branches = [], half = 5, gateP = null, forkP = null, pools = [];
    var st = { phase: 'idle', gate: 0, rest: 0, next: 0, left: 0, t: 0, feeds: [] }, stAt = 0;
    var swing = 0, wheel = 0, rumbleAt = -10, hissAt = -10;

    function now() { return performance.now() / 1000; }
    function load(map) {
      var lv = (((map && map.markers) || {}).extra || {}).lava || {};
      main = lv.main ? { band: new ctx.Lane(lv.main), path: lv.main } : null;
      branches = (lv.branches || []).map(function (b, i) { return { i: i, band: new ctx.Lane(b.path), path: b.path, lane: b.lane, name: b.name }; });
      half = lv.half || 5; gateP = lv.gate || null; forkP = lv.fork || null; pools = lv.pools || [];
      swing = 0;
    }
    function apply(tw) {
      var lv = tw.lava;
      if (!lv) return;
      st = { phase: lv.phase, gate: lv.gate, rest: lv.rest || 0, next: lv.next || 0, left: lv.left || 0, t: lv.t || 0,
             feeds: lv.feeds || [] };
      stAt = now();
    }
    function since() { return now() - stAt; }
    function tFlow() { return st.phase === 'flow' ? st.t + since() : -1e9; }
    function moltenMain(s, t) { return st.phase === 'flow' && s / V <= t && t <= FLOW + s / V + HOT; }
    function ageMain(s, t) { return t - s / V; }
    function moltenBranch(i, s, t) {
      var fs = st.feeds[i] || [];
      for (var k = 0; k < fs.length; k++) {
        var ta = fs[k][0], tb = fs[k][1] < 0 ? t : fs[k][1];
        if (ta + s / V <= t && t <= tb + s / V + HOT) return { age: t - (ta + s / V), cool: Math.max(0, t - (tb + s / V)) };
      }
      return null;
    }
    function teamName(lane) { return ctx.esc(ctx.arena.teamName(ctx.teamOfLane(lane))); }

    function blob(r, x, y, z, yaw, w, len, age, cool, time, seed) {
      // a length of molten lava: bright and running, crusting as it ages
      var hot = clamp(1 - cool / HOT, 0, 1);
      var c = hot > 0.6 ? [1, 0.42 + 0.2 * Math.sin(time * 4 + seed), 0.08] : [0.6 + 0.4 * hot, 0.16 + 0.2 * hot, 0.06];
      // (thick enough to drown the channel floor's terraces)
      r.pushRaw('box', x, y + 0.5, z, 0, yaw, 0, w, 1.4, len, c, 1, 0, hot > 0.15 ? 2 : 0, hot, null);
      var c2 = Math.cos(yaw), s2 = Math.sin(yaw);
      // the skin crusting over: dull plates floating on it, more as it cools
      var plates = hot > 0.9 ? (age > 4 ? 1 : 0) : (hot > 0.4 ? 2 : 3);
      for (var k = 0; k < plates; k++) {
        var ox = (h1(seed * 3 + k) - 0.5) * w * 0.7, oz = (h1(seed * 5 + k) - 0.5) * len * 0.6;
        r.pushRaw('box', x + c2 * ox + s2 * oz, y + 1.24, z - s2 * ox + c2 * oz, 0, yaw + k * 0.7, 0,
                  w * (0.22 + 0.1 * h1(seed + k)), 0.1, len * (0.3 + 0.15 * h1(seed * 7 + k)),
                  hot > 0.4 ? [0.42, 0.14, 0.06] : [0.2, 0.15, 0.13], 1, 0, 0, 0, null);
      }
      // bright seams and bubbles on the hot lava
      if (hot > 0.6) {
        r.pushRaw('box', x - s2 * 0, y + 1.22, z, 0, yaw + 0.3 * Math.sin(seed), 0, w * 0.5, 0.06, 0.35, [1, 0.85, 0.35], 1, 0, 2, 1, null);
        if (h1(seed + Math.floor(time * 2)) > 0.72) {
          r.pushRaw('sph', x + (h1(seed) - 0.5) * w * 0.6, y + 1.3, z, 0, 0, 0, 0.9, 0.7, 0.9, [1, 0.8, 0.3], 1, 0, 2, 1, null);
        }
      }
    }
    function drawBand(r, band, path, fnMolten, time, eye, lane) {
      var step = 3.0, L = band.length;
      for (var s = 0; s < L; s += step) {
        var m = fnMolten(s + step / 2);
        if (!m) continue;
        var a = band.at(s + step / 2);
        if (eye && Math.hypot(a[0] - eye[0], a[1] - eye[2]) > 420) continue;
        blob(r, a[0], a[3], a[1], a[2], half * 1.8, step + 0.4, m.age, m.cool, time, Math.floor(s / step) + lane * 1000);
      }
      // the head of the flow: a bright lip and splashes
      var head = -1;
      for (var s2 = 0; s2 < L; s2 += step) { var m2 = fnMolten(s2 + step / 2); if (m2 && m2.cool === 0 && m2.age < 0.6) head = s2; }
      if (head >= 0) {
        var p = band.at(head + step);
        r.pushRaw('box', p[0], p[3] + 0.9, p[1], 0, p[2], 0, half * 1.9, 2.0, 2.4, [1, 0.78, 0.25], 1, 0, 2, 1, null);
        for (var k = 0; k < 6; k++) {
          var u = (time * 1.4 + k / 6) % 1;
          r.pushRaw('box', p[0] + Math.sin(k * 2.3) * u * 3, p[3] + 1.6 + Math.sin(u * Math.PI) * 3, p[1] + Math.cos(k * 1.7) * u * 3,
                    0, u * 5, 0, 0.5, 0.5, 0.5, [1, 0.6, 0.2], 1, 0, 2, 1, null);
        }
        // its heat shimmer and smoke where it meets grass and sleepers
        for (var q = 0; q < 3; q++) {
          var v = (time * 0.5 + q / 3) % 1;
          r.pushRaw('sph', p[0] + Math.sin(q * 2.1) * 2, p[3] + 2 + v * 9, p[1] + Math.cos(q * 1.3) * 2, 0, 0, 0,
                    2 + v * 4, 2 + v * 3, 2 + v * 4, [0.35, 0.33, 0.32], 0.5 * (1 - v), 0, 0, 0, null);
        }
      }
    }

    function draw(renderer, time, dt) {
      if (!main) return;
      var eye = ctx.eye ? ctx.eye() : ctx.client.local.pos, me = ctx.client.local.pos, mine = ctx.myLane();
      var t = tFlow();
      if (st.phase === 'flow') {
        drawBand(renderer, main.band, main.path, function (s) {
          return moltenMain(s, t) ? { age: ageMain(s, t), cool: Math.max(0, t - (FLOW + s / V)) } : null;
        }, time, eye, 7);
        branches.forEach(function (br) {
          drawBand(renderer, br.band, br.path, function (s) { return moltenBranch(br.i, s, t); }, time, eye, br.i);
          // the pool at its end, if the lava has got there
          var m = moltenBranch(br.i, br.band.length - 1, t), pl = pools[br.i];
          if (m && pl) {
            renderer.pushRaw('cyl', pl[0], pl[1] + 0.2, pl[2], 0, 0, 0, 18, 0.2, 18, [1, 0.4, 0.1], 0.9, 0, 2, 1 - m.cool / HOT, null);
            for (var k = 0; k < 6; k++) {
              var u = (time * 0.4 + k / 6) % 1;
              renderer.pushRaw('sph', pl[0] + Math.sin(k * 2.1) * 4, pl[1] + 2 + u * 18, pl[2] + Math.cos(k * 1.4) * 4, 0, 0, 0,
                               3 + u * 6, 3 + u * 5, 3 + u * 6, [0.92, 0.92, 0.92], 0.5 * (1 - u), 0, 0, 0, null);
            }
          }
        });
        if (flat(me, main.path[0]) < 260 && time - hissAt > 1.4) {
          hissAt = time;
          ctx.client.audio.play('rr_fm_hiss', { volume: 0.35 });
        }
      }
      if (st.phase === 'warn' && time - rumbleAt > 2.4) {
        rumbleAt = time;
        ctx.client.audio.play('rr_fm_rumble', { volume: 0.6 });
      }
      // the gate: an iron flap hinged on the wedge's nose, swung across the
      // mouth of the branch it does not feed (through straight up the main
      // channel as it goes over)
      if (forkP) {
        var want = st.gate ? 1 : -1;
        swing += (want - swing) * Math.min(1, dt * 2.5);
        var hx = forkP[0], hy = forkP[1], hz = forkP[2] + 4.6;
        var yawG = Math.PI + (Math.PI - GATE_YAW) * swing, Lg = 9.6;
        var sx = Math.sin(yawG), sz = Math.cos(yawG);
        renderer.pushRaw('box', hx + sx * Lg / 2, hy + 1.9, hz + sz * Lg / 2, 0, yawG, 0, 0.9, 3.8, Lg,
                         [0.3, 0.29, 0.28], 1, 1, 1, 0, null);
        for (var rb = 0; rb < 3; rb++) {
          var u2 = (rb + 0.5) / 3;
          renderer.pushRaw('box', hx + sx * Lg * u2, hy + 3.9, hz + sz * Lg * u2, 0, yawG, 0, 1.2, 0.3, 0.5,
                           [0.5, 0.2, 0.12], 1, 0, 1, 0, null);
        }
        renderer.pushRaw('cyl', hx, hy + 2.4, hz, 0, 0, 0, 1.4, 4.8, 1.4, [0.22, 0.22, 0.23], 1, 0, 1, 0, null);
        renderer.pushRaw('cyl', hx, hy + 4.9, hz, 0, 0, 0, 1.8, 0.4, 1.8, [0.72, 0.5, 0.18], 1, 0, 1, 0, null);
      }
      if (gateP) {
        // the wheel: a big iron handwheel flat on its pedestal, spinning
        // while the gate swings over
        wheel += dt * (st.rest > since() ? 2.4 : 0);
        var w = gateP, wy = w[1] + 2.35, wz = w[2] - 0.6;
        renderer.pushRaw('torus', w[0], wy, wz, 0, wheel, 0, 4.4, 3.0, 4.4, [0.62, 0.16, 0.1], 1, 0, 1, 0, null);
        for (var sp = 0; sp < 3; sp++) {
          renderer.pushRaw('box', w[0], wy, wz, 0, wheel + sp * Math.PI / 3, 0, 0.3, 0.26, 3.6, [0.24, 0.22, 0.2], 1, 0, 1, 0, null);
        }
        renderer.pushRaw('cyl', w[0], wy - 0.1, wz, 0, 0, 0, 0.8, 0.9, 0.8, [0.72, 0.5, 0.18], 1, 0, 1, 0, null);
        for (var hk = 0; hk < 6; hk++) {
          var ha = wheel + hk * Math.PI / 3;
          renderer.pushRaw('cyl', w[0] + Math.sin(ha) * 1.95, wy + 0.45, wz + Math.cos(ha) * 1.95, 0, 0, 0, 0.3, 0.7, 0.3,
                           [0.5, 0.36, 0.22], 1, 0, 0, 0, null);
        }
        var active = st.phase === 'warn' || st.phase === 'flow';
        var atUs = branches[st.gate] && branches[st.gate].lane === mine;
        if (flat(me, w) < 80) {
          var k2 = 0.5 + 0.5 * Math.sin(time * 4);
          renderer.pushRaw('cyl', w[0], w[1] - 0.4, w[2], 0, 0, 0, GATE_R * 2, 0.06, GATE_R * 2,
                           active ? (atUs ? [0.4, 1, 0.5] : [1, 0.6, 0.2]) : [0.7, 0.7, 0.7], (active ? 0.16 : 0.06) + 0.12 * k2, 0, 2, 0.5, null);
        }
        if (active && atUs) {
          var bob = Math.sin(time * 3) * 0.6;
          renderer.pushRaw('cone', w[0], w[1] + 12 + bob, w[2], Math.PI, 0, 0, 2.2, 2.4, 2.2, [1, 0.5, 0.2], 0.9, 0, 2, 0.8, null);
          renderer.pushRaw('cyl', w[0], w[1] + 24, w[2], 0, 0, 0, 0.8, 20, 0.8, [1, 0.5, 0.2], 0.22, 0, 2, 0.6, null);
        }
      }
    }

    function here(p) {
      if (!gateP || flat(p, gateP) > GATE_R || Math.abs(p[1] - gateP[1]) > 4) return null;
      var left = Math.max(0, st.rest - since());
      if (left > 0) return { k: 'x', text: 'The gate is still swinging (' + Math.ceil(left) + 's)' };
      var br = branches[st.gate];
      if (!br) return null;
      if (br.lane === ctx.myLane()) return { k: 'swing', text: 'Hold <b>E</b> to swing the diverter -- it points at YOUR line' };
      return { k: 'swing', text: 'The diverter points at their line (holding E swings it back at yours)' };
    }

    function hud() {
      var br = branches[st.gate];
      if (!br) return '';
      var who = teamName(br.lane);
      if (st.phase === 'warn') return '<b>The mountain is rumbling</b> &bull; the diverter points at ' + who + "'s line";
      if (st.phase === 'flow') return '<b>ERUPTION</b> &bull; lava down ' + ctx.esc(br.name) + ' at ' + who + "'s line";
      var nx = Math.max(0, st.next - since());
      return 'the mountain is quiet' + (nx > 0 ? ' -- the next eruption in about ' + Math.ceil(nx) + 's' : '') +
             ' &bull; the diverter points at ' + who + "'s line";
    }

    function message(msg) {
      var me = ctx.client.myTeam, mine = ctx.myLane();
      if (msg.k === 'lava') {
        if (msg.state === 'warn') {
          var br = branches[msg.gate] || branches[0];
          var atUs = br && br.lane === mine;
          ctx.say('lava', 'ERUPTION!', atUs ? 'bad' : 'go', 'rr_fm_rumble',
                  atUs ? 'The diverter points at OUR line -- get to the wheel' : 'The diverter points at their line -- hold the wheel');
        } else if (msg.state === 'cut') {
          ctx.say('lavacut', msg.lane === mine ? 'LAVA ON OUR LINE' : 'LAVA ON THEIR LINE', msg.lane === mine ? 'bad' : 'go', 'rr_fm_hiss');
        }
        return true;
      }
      if (msg.k === 'gate') {
        var near = gateP && flat(ctx.client.local.pos, gateP) < 120;
        ctx.client.audio.play('rr_fm_clank', { volume: near ? 0.8 : 0.3 });
        var at = msg.lane === mine;
        if (st.phase !== 'idle') {
          ctx.say('gate', at ? 'DIVERTER SWUNG AT US' : 'DIVERTER SWUNG AT THEM', at ? 'bad' : 'go', null,
                  ctx.esc(msg.by || '') + (msg.team === me ? ' swung it' : ' swung it -- swing it back'));
        }
        return true;
      }
      return false;
    }

    return {
      load: load, apply: apply, draw: draw, here: here, hud: hud, message: message,
      held: function (reason) { return reason === 'lava' ? 'LAVA ON THE LINE' : ''; },
      labels: { swing: 'Swinging the diverter' },
      carryName: function (kind) { return kind; }
    };
  };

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
    function lavaState(ctx) {
      var tw = ctx.twist ? ctx.twist() : null;
      return (tw && tw.lava) || { phase: 'idle' };
    }
    /* Somebody in the pen's frame: one of the map's mannequins
       (static/js/game/mannequin.js), in whatever hat and kit ``o`` says and
       doing whatever its pose says.  Without that module there is nobody to
       draw, rather than somebody drawn wrong. */
    function person(pen, f, o) {
      var M = global.Mannequin;
      return M && o ? M.draw(pen, f, o) : null;
    }
    function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
    function ease(v, want, rate, dt) { return v + (want - v) * (1 - Math.exp(-rate * dt)); }
    function mix(a, b, k) { return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; }
    function facing(a, b) { return Math.atan2(b[0] - a[0], b[2] - a[2]); }
    function wrap(a) {
      while (a > Math.PI) a -= TAU;
      while (a < -Math.PI) a += TAU;
      return a;
    }
    /* The trunk frame a mannequin drawn in ``f`` with pose ``o`` will have
       (standing, or sat on a chair), so a hand can be aimed at something
       in the world: inFrame(trunk, worldPoint) is what aimL / aimR take. */
    function trunkOf(f, o) {
      var B = global.Mannequin.body();
      var g = o.scale && o.scale !== 1 ? child(f, [0, 0, 0], 0, 0, 0, o.scale) : f;
      var waist = o.sit === 'chair' ? (o.seat === undefined ? 1.2 : o.seat) + B.leg.size[2] / 2 : B.waist + (o.bob || 0);
      var P = child(g, [0, waist, 0], 0, o.hipTurn || 0, 0);
      return child(P, [0, 0, 0], o.lean || 0, o.twist || 0, o.sway || 0);
    }
    function inFrame(F, w) {
      var l = Rigs.local(F, [w[0] - F.p[0], w[1] - F.p[1], w[2] - F.p[2]]);
      return [l[0] / F.s, l[1] / F.s, l[2] / F.s];
    }
    /* A rod through two world points, carried on past each end. */
    function through(pen, a, b, back, on, w, colour, o) {
      var d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(d[0], d[1], d[2]) || 1;
      var e = [b[0] + d[0] / l * on, b[1] + d[1] / l * on, b[2] + d[2] / l * on];
      pen.rod([a[0] - d[0] / l * back, a[1] - d[1] / l * back, a[2] - d[2] / l * back], e, w, colour, o);
      return e;
    }
    /* Knees bent by ``k`` with the feet kept flat under the hips. */
    function crouch(k) {
      return { ll: -k, rl: -k, lk: 2 * k, rk: 2 * k, bob: -2.0 * (1 - Math.cos(k)) };
    }
    /* Somebody going to and fro along a line ``len`` long at ``v``: a stop
       of ``dwell`` at each end, turning round in it.  -> {d: how far along,
       yaw: which way the body faces (relative to the line), phase: the
       stride, matched to the ground covered, walking}. */
    function pacing(t, len, v, dwell, off) {
      var walkT = len / v, cyc = 2 * (walkT + dwell);
      var tm = (((t + off) % cyc) + cyc) % cyc, back = tm >= walkT + dwell, lt = back ? tm - walkT - dwell : tm;
      if (lt < walkT) {
        var d = lt * v;
        return { d: back ? len - d : d, yaw: back ? Math.PI : 0, phase: d / 3.8 * TAU, walking: true };
      }
      var k = smooth((lt - walkT) / dwell);
      return { d: back ? 0 : len, yaw: (back ? Math.PI : 0) + Math.PI * k, phase: 0, walking: false,
               steps: (lt - walkT) * 7, k: k };
    }

    // ---- what the island's people wear and carry
    var FLOWERS = ['#e83a5a', '#f2e23a', '#f2f2ee', '#f2a52a', '#e86ab8'];
    /* A lei round the neck, lying on the shoulders and down the chest. */
    function lei(pen, fr, c) {
      var B = global.Mannequin.body(), T = fr.trunk, y = B.neck.y;
      for (var k = 0; k < 14; k++) {
        var a = k / 14 * TAU, fr2 = Math.max(0, Math.cos(a));
        pen.part(T, 'sph', [Math.sin(a) * 0.72, y - 0.02 - fr2 * fr2 * 0.42, Math.cos(a) * (0.55 + fr2 * 0.02)],
                 [0.3, 0.26, 0.3], k % 3 === 1 ? '#f2f2ee' : c);
      }
    }
    /* A grass skirt from the hips to the knees, swinging with them. */
    function grassSkirt(pen, fr, sway) {
      var P = fr.pelvis, c = '#c8b860';
      pen.part(P, 'rbox', [0, 0.12, 0], [2.14, 0.3, 1.24], '#8a6a3a');
      for (var k = 0; k < 16; k++) {
        var a = k / 16 * TAU;
        var g = child(P, [Math.sin(a) * 1.0, 0.05, Math.cos(a) * 0.6], Math.cos(a) * sway * 0.25 + 0.06 * Math.cos(a),
                      0, -Math.sin(a) * (0.1 + sway * 0.2));
        pen.part(g, 'box', [0, -0.6, 0], [0.42, 1.2, 0.14], k % 2 ? c : '#b8a850', { ry: a });
      }
    }
    /* A flower over the left ear (and a crown of them, for a dancer). */
    function flowerHat(colour, crown) {
      return function (pen, top) {
        var g = child(top, [0.78, -0.55, 0.12], 0, 0, -0.3);
        for (var k = 0; k < 5; k++) {
          var a = k / 5 * TAU;
          pen.part(g, 'sph', [0, Math.sin(a) * 0.17, Math.cos(a) * 0.17], [0.1, 0.24, 0.24], colour);
        }
        pen.part(g, 'sph', [0.05, 0, 0], [0.12, 0.12, 0.12], '#f2e23a');
        if (!crown || pen.near === false) return;
        for (var j = 0; j < 12; j++) {
          var b = j / 12 * TAU;
          pen.part(top, 'sph', [Math.sin(b) * 0.8, -0.14, Math.cos(b) * 0.76], [0.24, 0.2, 0.24],
                   j % 2 ? '#3a8a3a' : FLOWERS[j % FLOWERS.length]);
        }
      };
    }
    /* The paniolo's hat: a straw cowboy with a lei of flowers for a band. */
    function panioloHat(pen, top, o) {
      global.Mannequin.HATS.cowboy(pen, top, o);
      if (pen.near === false) return;
      for (var k = 0; k < 12; k++) {
        var a = k / 12 * TAU;
        pen.part(top, 'sph', [Math.sin(a) * 0.82, 0.16, Math.cos(a) * 0.78], [0.26, 0.24, 0.26], FLOWERS[k % 3]);
      }
    }
    var GEAR = {
      // a shave ice in its paper cone, a rainbow on top
      shaveIce: function (pen, h, o) {
        pen.part(h, 'cone', [0, 0.1, 0.3], [0.4, 0.6, 0.4], '#f2f2ee', { rx: Math.PI });
        var c = ['#e83a3a', '#3a8ae8', '#f2e23a'];
        for (var k = 0; k < 3; k++) pen.part(h, 'sph', [(k - 1) * 0.1, 0.48, 0.3], [0.26, 0.3, 0.3], c[(k + (o.seed || 0)) % 3]);
      },
      // a baseball mitt
      mitt: function (pen, h) {
        pen.part(h, 'rbox', [0, 0.1, 0.25], [0.5, 0.62, 0.32], '#8a5a2a');
        pen.part(h, 'rbox', [0, 0.38, 0.32], [0.42, 0.16, 0.2], '#6a4220');
      },
      // a paper cup (a toast; a cold drink at the ball game)
      cup: function (pen, h, o) {
        pen.part(h, 'cyl', [0, 0.2, 0.3], [0.34, 0.5, 0.34], o.propColour || '#f2c42a');
        pen.part(h, 'cyl', [0, 0.46, 0.3], [0.36, 0.04, 0.36], '#f2f2ee');
      },
      // a mouthful of kalua pig
      bite: function (pen, h) {
        pen.part(h, 'sph', [0, 0.12, 0.3], [0.3, 0.2, 0.26], '#8a5a3a');
      },
      // the coil of a lariat's tail
      coil: function (pen, h) {
        pen.part(h, 'torus', [0, -0.25, 0.2], [0.9, 0.12, 0.9], '#c8a878', { rx: Math.PI / 2 });
        pen.part(h, 'torus', [0, -0.3, 0.24], [0.8, 0.12, 0.8], '#b89868', { rx: Math.PI / 2 + 0.2 });
      }
    };
    var STRAW = '#e8d8a8';

    // ---- coconut palms: fronds tossing in the trade wind
    Rigs.register('fm_palms', function (spec) {
      var crowns = spec.crowns || [], cx = 0, cz = 0, R = 0;
      crowns.forEach(function (c) { cx += c[0]; cz += c[2]; });
      cx /= Math.max(1, crowns.length); cz /= Math.max(1, crowns.length);
      crowns.forEach(function (c) { R = Math.max(R, Math.hypot(c[0] - cx, c[2] - cz)); });
      return {
        radius: R + 80, at: [cx, crowns.length ? crowns[0][1] : 0, cz],
        draw: function (pen, t) {
          crowns.forEach(function (c, i) {
            var s = c[3] || 1;
            for (var k = 0; k < 8; k++) {
              var a = k / 8 * TAU + i;
              var gust = Math.sin(t * 1.3 + i + k * 0.6) * 0.12 + Math.sin(t * 0.4 + i) * 0.08;
              var f = child(frame([c[0], c[1], c[2]], a), [0, 0, 0], 0.5 + gust + (k % 2) * 0.25, 0, 0);
              pen.part(f, 'box', [0, 0, 3.2 * s], [1.6 * s, 0.12, 6.4 * s], k % 3 ? '#3a8a3a' : '#4a9a40');
              pen.part(child(f, [0, 0, 6.2 * s], 0.5, 0, 0), 'box', [0, 0, 1.4 * s], [1.0 * s, 0.1, 2.8 * s], '#2e7a34');
            }
          });
        }
      };
    });

    // ---- steam off the lava pools, heavier when the lava is in them
    Rigs.register('fm_steam', function (spec, ctx) {
      var small = !!spec.small, seed = spec.seed || 0;
      return {
        radius: 140,
        draw: function (pen, t) {
          var lv = lavaState(ctx), k = (lv.phase === 'flow' ? 1.6 : 0.6) * (small ? 0.55 : 1);
          var n = small ? 5 : 6, rate = small ? 0.4 : 0.25, p = spec.p;
          for (var i = 0; i < n; i++) {
            var u = (t * rate + i / n + seed * 0.13) % 1;
            var drift = u * u * (small ? 6 : 10);
            pen.part(frame([p[0] + Math.sin(i * 2.1 + t * 0.2) * (small ? 1.2 : 5) + drift, p[1] + 1 + u * 16 * k,
                            p[2] + Math.cos(i * 1.3) * (small ? 1.2 : 5) + drift * 0.6], 0), 'sph',
                     [0, 0, 0], [2 + u * 6 * k, 2 + u * 5 * k, 2 + u * 6 * k], '#f2f2f0', { a: (small ? 0.5 : 0.4) * (1 - u) });
          }
        }
      };
    });

    // ---- blocky birds on the ground: pecking, scattering when you come
    function groundBirds(spec, ctx, o) {
      var n = spec.n || 4, seed = spec.seed || 0, list = [], said = -20, g = spec.ground;
      for (var i = 0; i < n; i++) list.push({ x: spec.p[0] + (hash(seed + i) - 0.5) * 10, z: spec.p[2] + (hash(seed * 3 + i) - 0.5) * 10, yaw: hash(i) * TAU, run: 0 });
      return {
        radius: 80, at: spec.p,
        update: function (dt, t) {
          var nr = nearest(ctx, spec.p);
          list.forEach(function (b, i) {
            var near = nearest(ctx, [b.x, 0, b.z]);
            if (near.p && near.d < 7) {
              var ax = b.x - near.p.pos[0], az = b.z - near.p.pos[2], l = Math.hypot(ax, az) || 1;
              b.x += ax / l * o.flee * dt; b.z += az / l * o.flee * dt; b.yaw = Math.atan2(ax, az); b.run = 1;
              if (t - said > 4) { said = t; if (ctx.sound) ctx.sound(o.call, [b.x, spec.p[1], b.z], 0.6); }
            } else {
              b.run = 0;
              b.yaw += Math.sin(t * 0.7 + i * 3) * dt;
              b.x += Math.sin(b.yaw) * 0.6 * dt; b.z += Math.cos(b.yaw) * 0.6 * dt;
            }
            b.x = clamp(b.x, spec.p[0] - 18, spec.p[0] + 18); b.z = clamp(b.z, spec.p[2] - 18, spec.p[2] + 18);
          });
          void nr;
        },
        draw: function (pen, t) {
          list.forEach(function (b, i) {
            var y = groundAt(g, b.x, b.z, spec.p[1]);
            var peck = b.run ? 0 : Math.max(0, Math.sin(t * 3 + i * 1.7)) * 0.7;
            var f = frame([b.x, y, b.z], b.yaw, o.s);
            pen.part(f, 'box', [0, 1.0, 0], [0.9, 0.8, 1.4], o.body);
            pen.part(child(f, [0, 1.3, 0.6], peck, 0, 0), 'box', [0, o.neck / 2, 0.1], [0.35, o.neck, 0.35], o.head);
            pen.part(child(f, [0, 1.3, 0.6], peck, 0, 0), 'box', [0, o.neck, 0.35], [0.4, 0.4, 0.6], o.head);
            if (o.comb) pen.part(child(f, [0, 1.3, 0.6], peck, 0, 0), 'box', [0, o.neck + 0.3, 0.3], [0.1, 0.3, 0.4], o.comb);
            for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.2, 0.3, 0], [0.1, 0.6 + (b.run ? Math.sin(t * 20 + s) * 0.2 : 0), 0.1], '#d8a83a');
            pen.part(f, 'box', [0, 1.3, -0.8], [0.6, 0.6, 0.4], o.tail);
          });
        }
      };
    }
    Rigs.register('fm_chickens', function (spec, ctx) {
      return groundBirds(spec, ctx, { s: 1.0, body: '#b8542a', head: '#c8622e', comb: '#e02a1a', tail: '#2a4a2a', neck: 0.6, flee: 9, call: 'rr_fm_chicken' });
    });
    Rigs.register('fm_nene', function (spec, ctx) {
      return groundBirds(spec, ctx, { s: 1.3, body: '#a8988a', head: '#1a1a1a', tail: '#3a3a3a', neck: 1.2, flee: 6, call: 'rr_fm_honk' });
    });

    // ---- the surf breaking on the reef and running up the sand
    Rigs.register('fm_surf', function (spec, ctx) {
      var W = spec.w || 800, heard = -10;
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          for (var k = 0; k < 3; k++) {
            var u = (t * 0.08 + k / 3) % 1;
            var z = spec.p[2] + 10 - u * 26, a = Math.sin(u * Math.PI);
            for (var s = 0; s < 8; s++) {
              var x = spec.p[0] - W / 2 + (s + 0.5) * W / 8;
              pen.part(frame([x, spec.p[1] + 0.1 + a * 0.4, z + Math.sin(s * 1.7 + k) * 2], 0), 'box', [0, 0, 0],
                       [W / 8 + 2, 0.5 + a * 0.6, 1.4 + a * 1.4], '#f4f8f8', { a: 0.75 * a });
            }
          }
          if (t - heard > 3.2 && pen.eye && Math.abs(pen.eye[2] - spec.p[2]) < 70) {
            heard = t;
            if (ctx.sound) ctx.sound('rr_fm_splash', [pen.eye[0], 0, spec.p[2]], 0.35);
          }
        }
      };
    });

    // ---- surfers riding the waves in: sat astride the board waiting for
    // one, a pop-up, then riding it in -- side on, knees bent, arms out --
    // and back to sitting once it has broken
    Rigs.register('fm_surfers', function (spec) {
      var n = spec.n || 4;
      return {
        radius: 400,
        draw: function (pen, t) {
          var M = global.Mannequin;
          for (var i = 0; i < n; i++) {
            var u = (t * 0.07 + i / n) % 1, x = spec.p[0] + (i - n / 2) * 60 + Math.sin(t * 0.3 + i) * 10 + u * 40;
            var z = spec.p[2] + 14 - u * 20, standing = u > 0.3 && u < 0.9;
            var f = frame([x, spec.p[1] + 0.2, z], Math.PI / 2 + 0.6);
            pen.part(f, 'box', [0, 0, 0], [1.2, 0.2, 5.0], ['#f2c42a', '#e83a5a', '#3a8ae8', '#f2f2ee'][i % 4]);
            if (!M) continue;
            var o, g;
            if (standing) {
              // up from a crouch over the first moment, then riding it
              var up = smooth((u - 0.3) / 0.035), k = i * 3 + 1;
              var carve = Math.sin(t * 1.3 + i);
              o = M.merge(crouch(0.85 - up * 0.5), {
                spread: 0.32, lean: 0.55 - up * 0.4, sway: carve * 0.08, twist: -0.5, turn: -0.65 - carve * 0.15,
                la: -0.3 + carve * 0.2, ra: 0.2 - carve * 0.2, lx: 1.15 - (1 - up) * 0.8, rx: 1.0 - (1 - up) * 0.8,
                hat: i % 2 ? null : 'cap', hatColour: '#3a8ae8', backwards: true, t: t, seed: k
              });
              g = child(f, [0, 0.1, -0.4], carve * 0.06, Math.PI / 2, 0);
            } else {
              // sat astride, legs in the water, paddling round now and then
              var pad = Math.sin(t * 3 + i);
              o = M.merge(M.idle(t, i), { sit: 'astride', la: -0.2 + pad * 0.25, ra: -0.2 - pad * 0.25, lx: 0.3, rx: 0.3,
                                           turn: Math.sin(t * 0.4 + i) * 0.6, hat: i % 2 ? null : 'cap',
                                           hatColour: '#3a8ae8', backwards: true, t: t });
              g = child(f, [0, 0.1, -0.6], 0, 0, 0);
            }
            person(pen, g, o);
          }
        }
      };
    });

    // ---- an outrigger canoe paddled round offshore: six in the crew in
    // headbands, stroking together and swapping sides every so often --
    // the reach forward, the pull back to the hip, the blade out and
    // forward again, the steersman's paddle trailing
    Rigs.register('fm_canoe', function (spec) {
      var R = spec.r || 90;
      return {
        radius: R + 200,
        draw: function (pen, t) {
          var a = t * 0.06;
          var x = spec.p[0] + Math.cos(a) * R, z = spec.p[2] + 30 + Math.sin(a) * 20;
          var f = frame([x, spec.p[1] + 0.3, z], a + Math.PI / 2 + 1.57);
          // the hull a little broader than the crew's hips, so they sit in it
          pen.part(f, 'box', [0, 0, 0], [2.3, 1.0, 14], '#c8302a');
          pen.part(f, 'box', [3.6, -0.2, 0], [0.6, 0.5, 9], '#e8e0c8');
          for (var k = -1; k <= 1; k += 2) pen.part(f, 'box', [2.15, 0.4, k * 3], [2.9, 0.2, 0.3], '#6a4a30');
          var M = global.Mannequin;
          if (!M) return;
          var swap = Math.floor(t / 9) % 2 ? 1 : -1;
          for (var p = 0; p < 6; p++) {
            var side = (p % 2 ? 1 : -1) * swap, ph = ((t * 0.64 - p * 0.03) % 1 + 1) % 1;
            // 0..0.55 in the water, pulling back; then out and forward
            var pull = ph < 0.55 ? ph / 0.55 : 0, back = ph < 0.55 ? 0 : (ph - 0.55) / 0.45;
            var zz = ph < 0.55 ? 1.25 - pull * 1.9 : -0.65 + smooth(back) * 1.9;
            var lift = ph < 0.55 ? 0 : Math.sin(back * Math.PI) * 0.55;
            var steer = p === 5;
            var o = { sit: 'chair', seat: 0.5, hat: 'headband', hatColour: '#f2c42a', t: t,
                      lean: steer ? 0.05 : 0.28 - pull * 0.3 + lift * 0.1, twist: side * (steer ? 0.5 : 0.35 - pull * 0.5),
                      aimL: null, aimR: null };
            var low = steer ? [side * 1.7, 0.7, -0.9] : [side * 1.65, 0.45 + lift, zz];
            var high = steer ? [side * 0.5, 2.2, 0.1] : [side * 0.35, 2.55 + lift * 0.4, zz + 0.45];
            if (side > 0) { o.aimL = low; o.aimR = high; } else { o.aimR = low; o.aimL = high; }
            var fr = person(pen, child(f, [0, -0.6, -5.2 + p * 2.05], 0, 0, 0), o);
            if (!fr) continue;
            var top = side > 0 ? fr.hand.r.p : fr.hand.l.p, bot = side > 0 ? fr.hand.l.p : fr.hand.r.p;
            var tip = through(pen, top, bot, 0.25, 1.7, 0.12, '#6a4a30');
            var blade = frame(tip, facing(bot, tip));
            pen.part(child(blade, [0, 0, 0], -Math.atan2(tip[1] - bot[1], Math.hypot(tip[0] - bot[0], tip[2] - bot[2])), 0, 0),
                     'box', [0, 0, -0.5], [0.08, 0.55, 1.0], '#8a5a30');
          }
        }
      };
    });

    // ---- a humpback breaching out past the reef, now and then
    Rigs.register('fm_whale', function (spec, ctx) {
      var heard = -50;
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          var cyc = 38, u = (t % cyc) / cyc;
          var x = spec.p[0] + Math.sin(Math.floor(t / cyc) * 2.4) * 200, z = spec.p[2];
          if (u < 0.12) {
            var k = u / 0.12, y = spec.p[1] - 6 + Math.sin(k * Math.PI) * 26;
            var f = child(frame([x, y, z], 0.4), [0, 0, 0], -1.2 + k * 2.2, 0, 0.6);
            pen.part(f, 'box', [0, 0, 0], [6, 6, 26], '#2a3a4a');
            pen.part(f, 'box', [0, -2.4, 2], [5.4, 1.6, 20], '#e8e8e8');
            for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 3, 0, 4], 0, 0, s * 0.6), 'box', [s * 5, 0, 0], [10, 0.6, 3], '#2a3a4a');
            pen.part(f, 'box', [0, 0, -14], [12, 0.6, 3], '#2a3a4a');
            if (t - heard > cyc / 2 && ctx.sound) { heard = t; ctx.sound('rr_fm_whale', [x, 0, z], 0.8); }
          } else if (u < 0.2) {
            var w = (u - 0.12) / 0.08;
            pen.part(frame([x, spec.p[1] + 2 + w * 8, z], 0), 'sph', [0, 0, 0], [20 + w * 20, 10 * (1 - w), 20 + w * 20], '#f4f8f8', { a: 0.7 * (1 - w) });
          }
        }
      };
    });

    // ---- the luau: hula dancers in grass skirts, leis and flowers in
    // their hair -- the side step, the hips swaying under level shoulders,
    // both arms telling the story out to one side and then the other --
    // and the drummers on their stools at the pahu
    Rigs.register('fm_hula', function (spec, ctx) {
      var n = spec.n || 4, playAt = -10;
      return {
        radius: 90,
        draw: function (pen, t) {
          var p = spec.p, M = global.Mannequin;
          for (var d = 0; d < 2; d++) {
            var df = frame([p[0] + 6.6, p[1], p[2] - 1.4 + d * 2.8], -Math.PI / 2);
            // the stool, and the drum standing in front of the shins
            pen.part(df, 'box', [0, 0.25, -0.25], [1.6, 0.5, 1.2], '#6a4a2a');
            pen.part(df, 'cyl', [0, 0.9, 2.35], [1.6, 1.8, 1.6], '#6a4a2a');
            pen.part(df, 'cyl', [0, 1.82, 2.35], [1.5, 0.06, 1.5], '#e8dcc0');
            if (!M) continue;
            var o = { sit: 'chair', seat: 0.5, lean: 0.34, kit: [], t: t, nod: 0.25 };
            var T = trunkOf(df, o);
            var hl = Math.max(0, Math.sin(t * 6 + d * 1.3)), hr = Math.max(0, Math.sin(t * 6 + d * 1.3 + Math.PI));
            o.aimL = inFrame(T, Rigs.point(df, [0.36, 1.9 + hl * 0.7, 2.25]));
            o.aimR = inFrame(T, Rigs.point(df, [-0.36, 1.9 + hr * 0.7, 2.25]));
            var fr = person(pen, df, o);
            if (fr) lei(pen, fr, '#3a9a3a');
          }
          if (M) {
            for (var i = 0; i < n; i++) {
              var beat = t * 1.3 + i * 0.4, step = Math.sin(t * 2.6 + i * 0.4), side = smooth(0.5 + Math.sin(beat) * 1.6);
              var x = p[0] - 4.5 + i * 3 + step * 0.25;
              // the hips swing: the body rolled about the feet, the
              // shoulders kept level by the trunk
              var f = child(frame([x, p[1], p[2]], Math.PI), [0, 0, 0], 0, 0, step * 0.07);
              var s2 = side * 2 - 1, wave = Math.sin(t * 2.2 + i) * 0.25;
              var o2 = M.merge(crouch(0.22), {
                sway: -step * 0.07, hipTurn: step * 0.12, twist: -step * 0.06, rl: -0.22 + Math.max(0, step) * 0.12,
                ll: -0.22 + Math.max(0, -step) * 0.12, turn: s2 * 0.35, nod: 0.05, tilt: -s2 * 0.08,
                aimL: s2 > 0 ? [2.9, 2.35 + wave, 0.9] : [-0.4, 2.0 + wave * 0.5, 1.9],
                aimR: s2 > 0 ? [0.4, 2.0 - wave * 0.5, 1.9] : [-2.9, 2.35 - wave, 0.9],
                hat: flowerHat(FLOWERS[i % FLOWERS.length], true), t: t
              });
              var fr2 = person(pen, f, o2);
              if (fr2) { grassSkirt(pen, fr2, step); lei(pen, fr2, FLOWERS[(i + 1) % FLOWERS.length]); }
            }
          }
          if (t - playAt > 4 && pen.eye && Math.hypot(pen.eye[0] - p[0], pen.eye[2] - p[2]) < 70) {
            playAt = t;
            if (ctx.sound) ctx.sound('rr_fm_drums', p, 0.7);
          }
        }
      };
    });

    // ---- the wharf crane swinging sugar down into the steamer's hold
    Rigs.register('fm_crane', function (spec) {
      return {
        radius: 120,
        draw: function (pen, t) {
          var u = (t * 0.06) % 1, a = Math.sin(u * TAU) * 1.2 + 1.2;
          var f = frame(spec.p, a);
          pen.part(f, 'box', [0, 3, 0], [1.2, 6, 1.2], '#c8a03a', { m: 'metal' });
          pen.part(f, 'box', [0, 6.2, 6], [0.8, 0.8, 14], '#c8a03a', { m: 'metal' });
          var drop = 3 + Math.abs(Math.sin(u * TAU * 2)) * 6;
          var tip = Rigs.point(f, [0, 6.2, 12.6]);
          pen.rod(tip, [tip[0], tip[1] - drop, tip[2]], 0.1, '#2a2a2a');
          pen.part(frame([tip[0], tip[1] - drop - 1.0, tip[2]], a), 'box', [0, 0, 0], [2.4, 1.6, 2.0], '#e8dcc0');
        }
      };
    });

    // ---- the light's beam sweeping out to sea
    Rigs.register('fm_beam', function (spec) {
      return {
        radius: 600,
        draw: function (pen, t) {
          var f = frame(spec.p, t * 0.5);
          pen.part(f, 'box', [0, 0, 30], [3, 3, 60], '#fff2c0', { m: 'neon', a: 0.1 });
          pen.part(f, 'box', [0, 0, 15], [1.6, 1.6, 30], '#fff2c0', { m: 'neon', a: 0.18 });
        }
      };
    });

    // ---- a honu basking on the black sand; it slips off to sea if you
    // come close, and comes back up the beach later
    Rigs.register('fm_honu', function (spec, ctx) {
      var gone = -100;
      return {
        radius: 80,
        draw: function (pen, t) {
          var nr = nearest(ctx, spec.p);
          if (nr.d < 8 && t - gone > 40) { gone = t; if (ctx.sound) ctx.sound('rr_fm_splash', spec.p, 0.4); }
          var away = t - gone;
          var k = away < 6 ? away / 6 : (away < 34 ? 1 : (away < 40 ? (40 - away) / 6 : 0));
          if (away > 6 && away < 34) return;            // (out at sea)
          var p = spec.p, z = p[2] + k * 16, y = p[1] - k * 3;
          var f = frame([p[0], y, z], 0.2 + Math.sin(t * 0.2) * 0.1);
          pen.part(f, 'box', [0, 0.6, 0], [3.4, 1.2, 4.0], '#5a6a3a');
          pen.part(f, 'box', [0, 1.2, 0], [2.8, 0.4, 3.4], '#6a5a3a');
          pen.part(f, 'box', [0, 0.6, 2.6], [1.0, 0.8, 1.2], '#7a8a5a');
          var flap = Math.sin(t * (k > 0 ? 6 : 0.6)) * 0.4;
          for (var s = -1; s <= 1; s += 2) {
            pen.part(child(f, [s * 1.8, 0.4, 1.0], 0, s * flap, 0), 'box', [s * 1.0, 0, 0.4], [2.0, 0.2, 1.0], '#7a8a5a');
            pen.part(f, 'box', [s * 1.4, 0.3, -1.8], [0.8, 0.2, 0.8], '#7a8a5a');
          }
        }
      };
    });

    // ---- the tiki on the cove: stand before it and its eyes kindle
    Rigs.register('fm_tiki', function (spec, ctx) {
      var drummed = -20;
      return {
        radius: 60,
        draw: function (pen, t) {
          var nr = nearest(ctx, spec.p), lit = nr.d < 7;
          if (!lit) return;
          var k = 0.7 + 0.3 * Math.sin(t * 6);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(frame([spec.p[0] + s * 0.5, spec.p[1], spec.p[2]], 0), 'box', [0, 0, 0], [0.4, 0.4, 0.1], '#ff3a1a', { m: 'neon', a: k });
          }
          pen.part(frame(spec.p, 0), 'sph', [0, 0, 0.5], [3, 2, 1], '#ff5a1a', { m: 'neon', a: 0.15 * k });
          if (t - drummed > 12 && ctx.sound) { drummed = t; ctx.sound('rr_fm_drums', spec.p, 0.7); }
        }
      };
    });

    // ---- the cane train going round its loop: a little saddle-tank
    // engine and four cars heaped with cane
    Rigs.register('fm_canetrain', function (spec, ctx) {
      var R = spec.r || 30, whistleAt = -20;
      return {
        radius: R + 120,
        draw: function (pen, t) {
          var base = t * 0.12;
          for (var c = 0; c < 5; c++) {
            var a = base - c * (7.6 / R);
            var x = spec.p[0] + Math.cos(a) * R, z = spec.p[2] + Math.sin(a) * R;
            var f = frame([x, spec.p[1], z], -a);
            if (c === 0) {
              pen.part(f, 'box', [0, 1.8, 0], [3.0, 2.4, 6.0], '#2a2a2a');
              pen.part(f, 'box', [0, 3.2, -2.0], [3.0, 2.6, 2.2], '#c8302a');
              pen.part(f, 'cyl', [0, 3.8, 2.0], [0.9, 2.0, 0.9], '#1a1a1a');
              pen.part(f, 'box', [0, 3.2, 1.0], [2.4, 1.2, 3.0], '#3a6a3a');
            } else {
              pen.part(f, 'box', [0, 1.2, 0], [3.0, 1.0, 6.4], '#6a4a30');
              pen.part(f, 'box', [0, 2.4, 0], [2.6, 1.6, 5.8], '#9aaa5a');
            }
          }
          var lead = [spec.p[0] + Math.cos(base) * R, spec.p[1], spec.p[2] + Math.sin(base) * R];
          for (var k = 0; k < 5; k++) {
            var u = (t * 0.6 + k / 5) % 1;
            pen.part(frame([lead[0] - u * 4, lead[1] + 5 + u * 10, lead[2]], 0), 'sph', [0, 0, 0], [1.4 + u * 3, 1.2 + u * 2.6, 1.4 + u * 3],
                     '#e8e8e8', { a: 0.6 * (1 - u) });
          }
          if (t - whistleAt > 16 && pen.eye && Math.hypot(pen.eye[0] - lead[0], pen.eye[2] - lead[2]) < 120) {
            whistleAt = t;
            if (ctx.sound) ctx.sound('rr_fm_whistle', lead, 0.7);
          }
        }
      };
    });

    // ---- the mill's cane carrier: bundles of cane riding up into the mill
    Rigs.register('fm_carrier', function (spec) {
      var a = spec.p, b = spec.q || spec.p;
      return {
        radius: 80, at: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2],
        draw: function (pen, t) {
          pen.rod(a, b, 1.6, '#5a4a3a', null, 'box');
          var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
          for (var k = 0; k < 8; k++) {
            var u = (t * 0.06 + k / 8) % 1;
            pen.part(frame([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + 1.2, a[2] + (b[2] - a[2]) * u], yaw), 'box',
                     [0, 0, 0], [1.4, 0.8, 2.4], '#8a9a4a');
          }
        }
      };
    });

    // ---- the diverter's bell: it rings when the mountain rumbles
    Rigs.register('fm_bell', function (spec, ctx) {
      var rungAt = -10, lastPhase = 'idle';
      return {
        radius: 300,
        draw: function (pen, t) {
          var lv = lavaState(ctx);
          if (lv.phase === 'warn' && lastPhase !== 'warn') { rungAt = t; if (ctx.sound) ctx.sound('rr_fm_bell', spec.p, 1.0); }
          lastPhase = lv.phase;
          var swing = t - rungAt < 3 ? Math.sin((t - rungAt) * 8) * 0.5 * (1 - (t - rungAt) / 3) : 0;
          var f = child(frame(spec.p, 0), [0, 0, 0], swing, 0, 0);
          pen.part(frame(spec.p, 0), 'box', [0, 0.35, 0], [0.9, 0.7, 0.3], '#3a2a22');
          pen.part(f, 'cone', [0, -1.0, 0], [1.6, 1.8, 1.6], '#b8862a', { m: 'metal' });
          pen.part(f, 'cyl', [0, -1.95, 0], [1.7, 0.2, 1.7], '#8a6420', { m: 'metal' });
          pen.part(f, 'sph', [0, -2.1, 0], [0.4, 0.4, 0.4], '#5a4a2a');
        }
      };
    });

    // ---- the seismograph in the observatory window, its pen scribbling
    Rigs.register('fm_seismo', function (spec, ctx) {
      var trace = [];
      return {
        radius: 60,
        draw: function (pen, t) {
          var lv = lavaState(ctx), amp = lv.phase === 'flow' ? 1.0 : (lv.phase === 'warn' ? 0.7 : 0.08);
          var p = spec.p;
          for (var k = 0; k < 12; k++) {
            var v = Math.sin(t * 20 + k * 1.7) * Math.sin(t * 7 + k) * amp;
            pen.part(frame([p[0] - 2.4 + k * 0.4, p[1] + v * 0.6, p[2]], 0), 'box', [0, 0, 0], [0.36, 0.08 + Math.abs(v) * 0.8, 0.06], '#1a1a1a');
          }
          void trace;
        }
      };
    });

    // ---- the volcano's plume: grey-brown cloud boiling up and leaning
    // off on the wind, its foot glowing red; it towers when it erupts
    Rigs.register('fm_plume', function (spec, ctx) {
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          var lv = lavaState(ctx), k = lv.phase === 'flow' ? 1.5 : (lv.phase === 'warn' ? 1.2 : 0.8);
          var p = spec.p;
          for (var i = 0; i < 14; i++) {
            var u = (t * 0.02 + i / 14) % 1;
            var g = 0.36 + 0.3 * u;
            pen.part(frame([p[0] + u * u * 260, p[1] + u * 220 * k, p[2] + Math.sin(i * 1.3) * 30], 0), 'sph', [0, 0, 0],
                     [60 + u * 140, 50 + u * 100, 60 + u * 140], hex3(g, g * 0.94, g * 0.9),
                     { a: 0.7 * (1 - u * 0.7) });
          }
          pen.part(frame([p[0], p[1] - 10, p[2]], 0), 'sph', [0, 0, 0], [120, 50, 120], '#ff5a1a', { m: 'neon', a: 0.25 * k });
          // lava bombs flung up out of the crater, arcing down the flanks
          var nb = lv.phase === 'flow' ? 16 : (lv.phase === 'warn' ? 9 : 4);
          for (var j = 0; j < nb; j++) {
            var v = (t * 0.32 + j * 0.618) % 1, a = j * 2.4, sp = 40 + (j % 5) * 14;
            var bx = p[0] + Math.cos(a) * sp * v, bz = p[2] + Math.sin(a) * sp * v * 0.6;
            var by = p[1] - 4 + v * (1 - v) * 4 * (60 + (j % 3) * 30);
            pen.part(frame([bx, by, bz], t + j), 'box', [0, 0, 0], [7, 7, 7], v > 0.75 ? '#c84a1a' : '#ffb02a', { m: 'neon' });
          }
        }
      };
    });

    // ---- the vent at the channel's head
    Rigs.register('fm_fountain', function (spec, ctx) {
      // the vent at the head of the channel: a lava lake simmering in its
      // throat, then -- when the mountain rumbles and erupts -- a fountain
      // of molten rock spurting up out of it and splashing back down
      var blobs = [];
      for (var i = 0; i < 26; i++) blobs.push({ a: hash(i) * TAU, v: 0.4 + hash(i * 7) * 0.6, o: hash(i * 3) });
      return {
        radius: 700,
        draw: function (pen, t) {
          var lv = lavaState(ctx), full = lv.phase === 'flow' ? 1 : (lv.phase === 'warn' ? 0.4 : 0.08);
          var p = spec.p;
          pen.part(frame([p[0], p[1] + 0.4, p[2]], 0), 'cyl', [0, 0, 0], [9, 0.6, 9], '#ff6a1a', { m: 'neon' });
          pen.part(frame([p[0], p[1] + 0.8, p[2]], t * 0.3), 'box', [Math.sin(t) * 1.5, 0, 0], [3, 0.3, 2], '#ffd24a', { m: 'neon' });
          if (full < 0.1) return;
          var H = 6 + 24 * full;
          for (var k = 0; k < blobs.length; k++) {
            var b = blobs[k], u = (t * (0.7 + b.v * 0.5) + b.o) % 1;
            var r = u * (2 + 7 * full) * b.v, y = 4 * u * (1 - u) * H * b.v;
            var c = y > H * 0.5 ? '#ffe07a' : (u > 0.7 ? '#e8521a' : '#ff9a2a');
            pen.part(frame([p[0] + Math.cos(b.a) * r, p[1] + 1 + y, p[2] + Math.sin(b.a) * r], t * 3 + k), 'box', [0, 0, 0],
                     [1.0 + full, 1.0 + full, 1.0 + full], c, { m: 'neon' });
          }
          pen.part(frame([p[0], p[1] + H * 0.45, p[2]], 0), 'cyl', [0, 0, 0], [2.4 + 2 * full, H * 0.9, 2.4 + 2 * full], '#ffb02a',
                   { m: 'neon', a: 0.85 });
          pen.part(frame([p[0], p[1] + 4, p[2]], 0), 'sph', [0, 0, 0], [16 + 8 * full, 8, 16 + 8 * full], '#ff7a1a', { m: 'neon', a: 0.3 });
        }
      };
    });

    // ---- a spatter cone's throat: glowing, and now and then a gout of
    // spatter flung up out of it (much more when the mountain erupts)
    Rigs.register('fm_spatter', function (spec, ctx) {
      var seed = spec.seed || 0;
      return {
        radius: 160,
        draw: function (pen, t) {
          var lv = lavaState(ctx), busy = lv.phase === 'flow' ? 1 : (lv.phase === 'warn' ? 0.6 : 0.2);
          var p = spec.p, k = 0.6 + 0.4 * Math.sin(t * 2.2 + seed);
          pen.part(frame(p, 0), 'box', [0, 0.05, 0], [3.8, 0.2, 2.8], k > 0.8 ? '#ffd24a' : '#ff8a2a', { m: 'neon' });
          var burst = (t * 0.35 + seed * 0.37) % 1;
          if (burst > busy) return;
          var u = burst / Math.max(0.05, busy);
          for (var i = 0; i < 6; i++) {
            var a = i * 1.05 + seed, r = u * 4, y = 4 * u * (1 - u) * (8 + 8 * busy);
            pen.part(frame([p[0] + Math.cos(a) * r, p[1] + y, p[2] + Math.sin(a) * r], t * 4 + i), 'box', [0, 0, 0],
                     [0.8, 0.8, 0.8], u > 0.7 ? '#c84a1a' : '#ffb02a', { m: 'neon' });
          }
        }
      };
    });

    // ---- a waterfall down the pali: white water sliding down the cliff
    // face, spray and mist at its foot, a rainbow in the mist
    Rigs.register('fm_falls', function (spec) {
      var H = spec.h || 30, dir = spec.dir || 1, w = 5.5;
      return {
        radius: H + 120,
        draw: function (pen, t) {
          var p = spec.p, yaw = dir > 0 ? Math.PI / 2 : -Math.PI / 2;
          var f = frame([p[0], p[1], p[2]], yaw);
          // the lip, the sheet behind, white streaks racing down it
          pen.part(f, 'box', [0, H - 0.4, 0.9], [w + 1.2, 0.8, 1.6], '#dff2f8', { a: 0.9 });
          pen.part(f, 'box', [0, H / 2, 0.45], [w, H, 0.3], '#7cc0d8', { a: 0.6 });
          for (var k = 0; k < 16; k++) {
            var u = (t * (0.5 + (k % 4) * 0.06) + hash(k)) % 1;
            var sx = (hash(k * 3) - 0.5) * (w - 1), len = H * (0.12 + 0.1 * hash(k * 5));
            pen.part(f, 'box', [sx, H * (1 - u) - len / 2, 0.7 + u * 0.5], [0.7 + hash(k) * 0.9, len, 0.3],
                     k % 3 ? '#f4fbfd' : '#cfe8f0', { a: 0.85 });
          }
          // spray and mist at the foot
          for (var m = 0; m < 6; m++) {
            var v = (t * 0.5 + m / 6) % 1;
            pen.part(f, 'sph', [Math.sin(m * 1.9) * 3, 0.5 + v * 5, 2.5 + v * 4], [3 + v * 4, 2 + v * 3, 3 + v * 4], '#f4fbfd',
                     { a: 0.5 * (1 - v) });
          }
          pen.part(f, 'cyl', [0, 0.15, 3.5], [10, 0.25, 7], '#d8eef4', { a: 0.6 });
        }
      };
    });

    // ---- the menehune: a little fellow quietly building his wall up in
    // the ohia -- fetching stones from the heap, laying them one by one --
    // who vanishes (with a giggle) the moment anybody comes near, and
    // only comes back once they have gone
    Rigs.register('fm_menehune', function (spec, ctx) {
      var wall = spec.wall_p || spec.p, pile = spec.pile_p || spec.p, slots = spec.slots || [];
      var hidden = 0, away = 0, giggled = -20;
      return {
        radius: 120,
        update: function (dt, t) {
          var nr = nearest(ctx, spec.p);
          if (nr.d < 15) { away = 0; if (hidden < 1 && t - giggled > 6) { giggled = t; if (ctx.sound) ctx.sound('rr_fm_giggle', spec.p, 0.8); } }
          else away += dt;
          hidden = clamp(hidden + (nr.d < 15 ? 4 : (away > 6 ? -1.5 : 0)) * dt, 0, 1);
        },
        draw: function (pen, t) {
          // the stones he has laid this time round (then a fresh start --
          // nobody ever sees the wall finished)
          var trips = slots.length + 1, cyc = 12 * trips, u = (t % cyc) / cyc, laid = Math.min(slots.length, Math.floor(u * trips));
          for (var i = 0; i < laid; i++) {
            pen.part(frame(slots[i], 0), 'box', [0, 0, 0], [1.6 - (i % 2) * 0.1, 0.9, 1.15 - (i % 2) * 0.05], '#4a4440', { st: 1 });
          }
          if (hidden >= 0.99) return;
          // trudging between the heap and the end of the wall, a stone in
          // his arms one way
          var leg = (u * trips) % 1, carrying = leg < 0.5, f = carrying ? leg * 2 : 2 - leg * 2;
          var x = pile[0] + (wall[0] - pile[0]) * f, z = pile[2] + (wall[2] - pile[2]) * f;
          var y = pile[1] + (wall[1] - pile[1]) * f;
          var yaw = Math.atan2((wall[0] - pile[0]) * (carrying ? 1 : -1), (wall[2] - pile[2]) * (carrying ? 1 : -1));
          var s = 0.5 * (1 - hidden);
          var g = frame([x, y - hidden * 1.5, z], yaw, s);
          var M = global.Mannequin;
          if (!M) return;
          // his stride matched to the ground he covers (he is half size)
          var run = Math.hypot(wall[0] - pile[0], wall[2] - pile[2]) * (carrying ? f : 2 - f);
          var o = M.merge(M.walk(run / (1.9 * s / 0.5 || 1) * TAU, 0.5), { t: t, hat: flowerHat('#f2e23a', false) });
          if (carrying) { o.aimL = [0.62, 1.15, 1.85]; o.aimR = [-0.62, 1.15, 1.85]; o.lean = 0.12; o.nod = 0.15; }
          var fr = person(pen, g, o);
          if (fr) {
            lei(pen, fr, '#3a9a3a');
            if (carrying) {
              var hl = fr.hand.l.p, hr = fr.hand.r.p;
              pen.part(frame([(hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2, (hl[2] + hr[2]) / 2], yaw, s), 'box', [0, 0.1, 0.15],
                       [1.6, 0.9, 1.15], '#4a4440', { st: 1 });
            }
          }
        }
      };
    });

    // ---- a paniolo in the corral among the horses: lei round his hat,
    // the loop of his lariat spinning flat over his head from a circling
    // right hand, the coils of its tail in his left, turning on the spot
    // (in small steps) to follow the horse he means to rope
    Rigs.register('fm_paniolo', function (spec) {
      return {
        radius: 90,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M) return;
          var p = spec.p, look = t * 0.4, yaw = Math.sin(look) * 1.0, rate = Math.abs(Math.cos(look));
          var f = frame(p, (spec.face || 0) + yaw);
          var spin = t * 5, R = 2.1;
          var o = M.merge(M.idle(t, 9), M.walk(yaw * 7, 0.12 * rate), {
            hat: panioloHat, hatColour: STRAW, band: '#5a3a22', kit: ['neckerchief'], t: t,
            aimR: [-0.55 + Math.cos(spin) * 0.22, 3.95, 0.25 + Math.sin(spin) * 0.22],
            aimL: [1.0, 0.9, 1.3], holdL: GEAR.coil, nod: -0.25, turn: 0.15, spread: 0.08
          });
          var fr = person(pen, f, o);
          if (!fr) return;
          // the loop rides out from the hand, the hand at its near edge
          var hand = fr.hand.r.p, c = Rigs.point(f, [0, 0, 0]);
          var ax = Math.cos(spin), az = Math.sin(spin);
          var w = Rigs.point(f, [ax, 0, az]);
          var dx = w[0] - c[0], dz = w[2] - c[2];
          var centre = [hand[0] + dx * R, hand[1] + 0.25, hand[2] + dz * R];
          pen.part(frame(centre, spin), 'torus', [0, 0, 0], [R * 2, 0.6, R * 2], '#c8a878', { rx: 0.08 });
          pen.rod(hand, [hand[0] + dx * 0.4, hand[1] + 0.22, hand[2] + dz * 0.4], 0.12, '#c8a878');
          pen.rod(hand, fr.hand.l.p, 0.08, '#b89868');
        }
      };
    });

    // ---- the ranch's cattle out in the pasture, each grazing its own
    // patch of the slope (under the monkeypod's shade, some of them)
    Rigs.register('fm_cows', function (spec, ctx) {
      var an = spec.anchors || [], ys = spec.ys || [];
      if (!global.Fauna || !global.Fauna.Herd || !an.length) return { radius: 1, draw: function () {} };
      var xs = an.map(function (a) { return a[0]; }), zs = an.map(function (a) { return a[1]; });
      return global.Fauna.Herd(spec, ctx, {
        kind: 'cow', n: an.length, seed: spec.seed || 0, anchors: an, ys: ys, roam: 2.0, margin: 0,
        area: [Math.min.apply(null, xs) - 6, Math.max.apply(null, xs) + 6, Math.min.apply(null, zs) - 6, Math.max.apply(null, zs) + 6]
      });
    });

    // ---- Sunday ball game on the camp field: the pitcher sets, winds up
    // and throws over the top, the batter swings -- mostly misses, the
    // catcher taking it in the mitt -- and every so often a crack, a fly
    // ball out to centre, the fielder running under it, the bleachers on
    // their feet
    var TEAM = '#2a4a8a';
    Rigs.register('fm_ballgame', function (spec, ctx) {
      var heard = -10;
      return {
        radius: 140,
        draw: function (pen, t) {
          var h = spec.p, P = 5.0, k = Math.floor(t / P), u = (t % P) / P, hit = k % 4 === 3;
          function at(dx, dz) { return [h[0] + dx, h[1], h[2] + dz]; }
          function look(from, to) { return Math.atan2(to[0] - from[0], to[2] - from[2]); }
          var mound = at(9, -9), plate = at(0, 0);
          // the ball
          var ball;
          if (u >= 0.3 && u < 0.46) {
            var fb = (u - 0.3) / 0.16;
            ball = [mound[0] + (plate[0] - mound[0]) * fb, h[1] + 4.6 - fb * 1.6, mound[2] + (plate[2] - mound[2]) * fb];
          } else if (hit && u >= 0.46) {
            var g = Math.min(1, (u - 0.46) / 0.45);
            ball = [h[0] + g * 34, h[1] + 3.4 + Math.sin(g * Math.PI) * 22, h[2] - g * 34];
            if (t - heard > P / 2 && ctx.sound) { heard = t; ctx.sound('rr_fm_bat', plate, 0.8); ctx.sound('rr_fm_cheer', at(27, 5), 0.6); }
          }
          var inMitt = !hit && u >= 0.46 && u < 0.6;
          if (ball) pen.part(frame(ball, 0), 'sph', [0, 0, 0], [0.5, 0.5, 0.5], '#f8f8f4');
          var M = global.Mannequin;
          if (!M) {
            if (inMitt) pen.part(frame([h[0] - 1.4, h[1] + 3.0, h[2] + 1.8], 0), 'sph', [0, 0, 0], [0.5, 0.5, 0.5], '#f8f8f4');
            return;
          }
          var cap = { hat: 'cap', hatColour: TEAM, t: t };

          // the pitcher: the set, the leg kick, the throw over the top
          var o = M.merge(M.idle(t, 21), cap, { holdL: GEAR.mitt });
          if (u < 0.3) {
            var w = smooth((u - 0.16) / 0.14);
            o.aimL = [0.25, 1.45, 1.5]; o.aimR = [-0.25, 1.45, 1.5];
            o.ll = -1.05 * w; o.lk = 1.3 * w; o.twist = 0.45 * w; o.lean = -0.08 * w; o.nod = 0.1;
          } else {
            var th = smooth((u - 0.3) / 0.12), rest = smooth((u - 0.62) / 0.3);
            o.ll = -0.45 * (1 - rest); o.rl = 0.45 * (1 - rest); o.lean = 0.38 * th * (1 - rest);
            o.twist = 0.45 * (1 - th) - 0.35 * th * (1 - rest);
            o.ra = (1.2 + 4.4 * th) * (1 - rest); o.rx = 0.15;
            o.aimL = rest > 0.5 ? [0.25, 1.45, 1.5] : null; o.la = -0.9; o.lx = 0.3;
            if (rest > 0.5) { o.aimR = [-0.25, 1.45, 1.5]; }
          }
          person(pen, frame(mound, look(mound, plate)), o);

          // the catcher squatting behind the plate, the mitt up as a target
          var cpos = at(-1.4, 1.4), catchK = !hit && u > 0.42 && u < 0.62 ? 1 : 0;
          var oc = M.merge(M.idle(t, 22), { sit: 'chair', seat: 0.5, spread: 0.3, hat: 'cap', hatColour: '#3a3a3a', backwards: true,
                                            holdL: GEAR.mitt, aimL: [0.35, 1.2 + catchK * 0.25, 1.65], aimR: [-0.95, 0.4, 0.9],
                                            lean: 0.18, t: t });
          var frc = person(pen, frame(cpos, look(cpos, mound)), oc);
          if (frc && inMitt) pen.part(frame(Rigs.point(frc.hand.l, [0, 0.25, 0.45]), 0), 'sph', [0, 0, 0], [0.5, 0.5, 0.5], '#f8f8f4');

          // the batter side on to the plate, the bat up over his shoulder,
          // the swing round and through
          var bpos = at(1.2, 0.6), sw = u > 0.42 && u < 0.55 ? (u - 0.42) / 0.13 : (u >= 0.55 ? 1 : 0);
          var back = sw >= 1 ? smooth((u - 0.75) / 0.2) : 0, swk = smooth(sw) * (1 - back);
          var ob = M.merge(M.idle(t, 23), { hat: 'cap', hatColour: '#c8302a', t: t, spread: 0.22,
                                            twist: 0.45 - swk * 1.7, turn: 1.15 - swk * 0.9, lean: 0.12,
                                            aimL: [0.05, 1.45, 1.55], aimR: [-0.05, 1.25, 1.55], ll: -0.1 * swk, rl: 0.1 * swk });
          var bf = frame(bpos, look(bpos, mound) - Math.PI / 2);
          var fb2 = person(pen, bf, ob);
          if (fb2) {
            // the bat, from the hands: up over the right shoulder, round
            // level through the zone, wrapped round over the left after
            var ang = -2.3 + swk * 4.1, el = 0.95 - Math.sin(Math.min(1, swk * 1.15) * Math.PI) * 0.95 + swk * 0.2;
            var hb = fb2.hand.l.p, hr = fb2.hand.r.p, grip = [(hb[0] + hr[0]) / 2, (hb[1] + hr[1]) / 2, (hb[2] + hr[2]) / 2];
            var Tt = fb2.trunk, dirT = [Math.sin(ang) * Math.cos(el), Math.sin(el), Math.cos(ang) * Math.cos(el)];
            var d = Rigs.point(Tt, dirT), o0 = Rigs.point(Tt, [0, 0, 0]);
            var end = [grip[0] + (d[0] - o0[0]) * 2.7, grip[1] + (d[1] - o0[1]) * 2.7, grip[2] + (d[2] - o0[2]) * 2.7];
            pen.rod(grip, end, 0.24, '#c8a060');
          }

          // the fielders, crouched ready; centre field runs under a fly
          var ready = M.merge(crouch(0.3), cap, { lean: 0.35, la: -0.45, ra: -0.35, lx: 0.2, rx: 0.2, holdL: GEAR.mitt });
          var cf = hit && u > 0.46 ? smooth(Math.min(1, (u - 0.46) / 0.4)) : 0;
          var cfp = at(30 + cf * 4, -30 - cf * 4), moving = hit && u > 0.46 && u < 0.86;
          var ocf = moving ? M.merge(M.walk(cf * 5.66 / 3.8 * TAU, 0.5), cap, { holdL: GEAR.mitt, nod: -0.45 })
                           : M.merge(ready, cf >= 1 ? { aimL: [0.4, 3.8, 0.9], la: 0, nod: -0.6, lean: 0, ll: 0, rl: 0, lk: 0, rk: 0, bob: 0 } : null);
          person(pen, frame(cfp, look(cfp, plate) + (moving ? Math.PI : 0)), ocf);
          var first = at(19, -2), short = at(8, -20);
          person(pen, frame(first, look(first, plate)), M.merge(ready, { turn: Math.sin(t * 0.3) * 0.3 }));
          person(pen, frame(short, look(short, plate)), M.merge(ready, { turn: Math.sin(t * 0.37 + 1) * 0.3 }));
        }
      };
    });

    // ---- the mill's flywheel turning, belt and all
    Rigs.register('fm_flywheel', function (spec) {
      return {
        radius: 120,
        draw: function (pen, t) {
          var p = spec.p, a = t * 1.6;
          var f = child(frame(p, Math.PI / 2), [0, 0, 0], 0, 0, a);
          pen.part(f, 'torus', [0, 0, 0], [9.6, 2.2, 9.6], '#3a3a3a', { m: 'metal', rx: Math.PI / 2 });
          for (var k = 0; k < 3; k++) pen.part(f, 'box', [0, 0, 0], [8.2, 0.5, 0.5], '#5a5a5a', { m: 'metal', rz: k * Math.PI / 3 });
          pen.part(f, 'cyl', [0, 0, 0], [1.2, 1.0, 1.2], '#b8862a', { m: 'metal', rx: Math.PI / 2 });
        }
      };
    });

    // ---- the mill whistle: every so often a shriek and a jet of steam
    Rigs.register('fm_whistle', function (spec, ctx) {
      var blew = -100;
      return {
        radius: 200,
        draw: function (pen, t) {
          var cyc = 75, u = t % cyc;
          if (u < 2.5) {
            if (t - blew > 10) { blew = t; if (ctx.sound) ctx.sound('rr_fm_mill', spec.p, 1.0); }
            for (var k = 0; k < 6; k++) {
              var v = (t * 1.6 + k / 6) % 1;
              pen.part(frame([spec.p[0] + v * 2, spec.p[1] + v * 9, spec.p[2] + v], 0), 'sph', [0, 0, 0], [1 + v * 4, 1 + v * 3, 1 + v * 4],
                       '#ffffff', { a: 0.7 * (1 - v) });
            }
          }
        }
      };
    });

    // ---- a rainbow over the cane after a shower
    Rigs.register('fm_rainbow', function (spec) {
      var cols = ['#e83a3a', '#f28a2a', '#f2e23a', '#3ac85a', '#3a8ae8', '#5a3ac8', '#a83ae8'];
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          var cyc = (t % 90) / 90, k = Math.sin(clamp((cyc - 0.2) / 0.5, 0, 1) * Math.PI);
          if (k <= 0.02) return;
          var R = spec.r || 160, p = spec.p;
          for (var b = 0; b < cols.length; b++) {
            var rr = R - b * 3;
            for (var s = 0; s < 18; s++) {
              var a = (s + 0.5) / 18 * Math.PI;
              pen.part(child(frame([p[0] + Math.cos(a) * rr, p[1] + Math.sin(a) * rr, p[2]], 0), [0, 0, 0], 0, 0, a - Math.PI / 2),
                       'box', [0, 0, 0], [3.2, rr * Math.PI / 18 + 1, 0.4], cols[b], { m: 'neon', a: 0.32 * k });
            }
          }
        }
      };
    });

    // ---- a passing shower: a dark cloud and its rain drifting across
    Rigs.register('fm_shower', function (spec) {
      var half = spec.half || 400;
      return {
        radius: 100000, at: spec.p,
        draw: function (pen, t) {
          var u = (t * 0.008) % 1.6;
          if (u > 1) return;
          var x = spec.p[0] - half + u * half * 2, z = spec.p[2] - 60 + Math.sin(t * 0.01) * 80, y = spec.p[1];
          // a heaped trade-wind cloud: a broad grey base, white heads above
          for (var c = 0; c < 11; c++) {
            var cx = x + (hash(c) - 0.5) * 70, cz = z + (hash(c * 3) - 0.5) * 36;
            var top = c > 5, sz = 22 + hash(c * 7) * 18;
            pen.part(frame([cx, y + (top ? 9 + hash(c * 5) * 6 : 0), cz], 0), 'sph', [0, 0, 0],
                     [sz, top ? sz * 0.7 : 10, sz * 0.8], top ? '#f2f4f6' : '#a8aeb6', { a: top ? 0.92 : 0.85 });
          }
          for (var r = 0; r < 40; r++) {
            var rx = x + (h1(r) - 0.5) * 80, rz = z + (h1(r * 3) - 0.5) * 40, ry = y - ((t * 30 + r * 7) % y);
            pen.part(frame([rx, ry, rz], 0), 'box', [0, 0, 0], [0.12, 3, 0.12], '#c8d8e8', { a: 0.5 });
          }
        }
      };
    });

    // ---- frigatebirds riding the wind high over the island
    Rigs.register('fm_birds', function (spec) {
      var n = spec.n || 6, R = spec.r || 60;
      return {
        radius: R + 300,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = t * 0.1 + i * 1.05;
            var f = frame([spec.p[0] + Math.cos(a) * R * (1 + i * 0.1), spec.p[1] + i * 6, spec.p[2] + Math.sin(a) * R], -a);
            pen.part(f, 'box', [0, 0, 0], [0.5, 0.4, 2.0], '#1a1a1a');
            for (var s = -1; s <= 1; s += 2) pen.part(child(f, [s * 0.3, 0, 0], 0, 0, s * (0.25 + Math.sin(t * 1.5 + i) * 0.05)), 'box', [s * 2.4, 0, 0], [4.8, 0.1, 0.9], '#1a1a1a');
          }
        }
      };
    });

    // ---- folk: shoppers at the store, workers carrying sugar at the mill,
    // kids queueing for shave ice, visitors on the observatory roof,
    // fishermen off the wharf, guests at the luau, fans at the ball game,
    // taro farmers in the lo'i
    var SHOPPERS = [{ hat: 'sunhat', band: '#e83a5a', hold: 'bag' }, { hat: 'cap', hatColour: '#3a8ae8', hold: 'bag' },
                    { hat: flowerHat('#e83a5a', false), hold: 'bag', kit: [{ k: 'satchel', c: '#c8a060' }] }];
    var KIDS = [{ hat: 'cap', hatColour: '#e83a5a' }, { hat: 'bucket', hatColour: '#f2e23a' }, { hat: 'cap', hatColour: '#3a8ae8', backwards: true },
                { hat: flowerHat('#f2a52a', false) }, { hat: 'visor', hatColour: '#3ac85a' }];
    var VISITORS = [{ act: 'photo', hat: 'sunhat', kit: ['sunnies'], hold: 'camera' },
                    { act: 'binoculars', hat: 'bucket', hatColour: '#e8dcc0', holdL: null },
                    { act: 'point', hat: 'cap', hatColour: '#2a5a3a', kit: ['backpack'] }];
    var GUESTS = [{ hat: flowerHat('#e83a5a', true) }, { hat: 'akubra', hatColour: STRAW, band: '#2a5a3a' }, { hat: null },
                  { hat: flowerHat('#f2e23a', false) }, { hat: 'cap', hatColour: '#c8302a' }];
    var FANS = [{ hat: 'cap', hatColour: TEAM }, { hat: 'sunhat', band: TEAM }, { hat: 'cap', hatColour: '#c8302a' }];
    Rigs.register('fm_folk', function (spec, ctx) {
      var a = spec.p, b = spec.q || spec.p, role = spec.role || 'shoppers', seed = spec.seed || 0;
      var spots = spec.spots || null;
      function at(f) { return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f]; }
      var len = Math.hypot(b[0] - a[0], b[2] - a[2]), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
      var side = [Math.cos(yaw), -Math.sin(yaw)];     // to the line's left
      var looks = [], last = null;
      function turnTo(i, want, rate, dt) { looks[i] = ease(looks[i] || 0, want, rate, dt); return looks[i]; }
      return {
        radius: 80, at: at(0.5),
        draw: function (pen, t) {
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1);
          last = t;
          var M = global.Mannequin;
          if (!M) return;
          if (role === 'guests' || role === 'fans') guests(pen, t, dt, M);
          else if (role === 'farmers') farmers(pen, t, M);
          else if (role === 'fishers') fishers(pen, t, M);
          else if (role === 'queue') queue(pen, t, M);
          else if (role === 'tourists') tourists(pen, t, M);
          else walkers(pen, t, M);
        }
      };

      // shoppers with their bags, and the mill hands carrying sugar from
      // the dock (a sack hugged to the chest one way, empty-handed back):
      // each to and fro on a line of their own, stopping at the ends
      function walkers(pen, t, M) {
        var workers = role === 'workers';
        for (var i = 0; i < 3; i++) {
          var k = seed * 7 + i, pc = pacing(t, len, workers ? 2.2 : 2.6, workers ? 1.6 : 2.4, i * len * 0.9 + seed * 3);
          var lane = (i - 1) * 1.7, p = at(pc.d / (len || 1));
          p = [p[0] + side[0] * lane, p[1], p[2] + side[1] * lane];
          var o = pc.walking ? M.walk(pc.phase, 0.5) : M.merge(M.idle(t, k), M.walk(pc.steps, 0.12));
          if (workers) {
            // going away from the dock (along the line) with a sack
            // (the sack put down at the far end, picked up at the dock)
            var loaded = pc.walking ? pc.yaw === 0 : (pc.d > len / 2 ? pc.k < 0.5 : pc.k > 0.5);
            o = M.merge(o, { hat: 'akubra', hatColour: STRAW, band: '#5a3a22', t: t });
            if (loaded) { o.aimL = [0.66, 1.4, 1.8]; o.aimR = [-0.66, 1.4, 1.8]; o.lean = -0.06; o.nod = 0.1; }
            var fr = person(pen, frame(p, yaw + pc.yaw), o);
            if (fr && loaded) {
              var hl = fr.hand.l.p, hr = fr.hand.r.p;
              pen.part(frame([(hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2 + 0.15, (hl[2] + hr[2]) / 2], yaw + pc.yaw), 'rbox',
                       [0, 0, 0.2], [1.3, 1.1, 0.9], '#e8dcc0');
            }
          } else {
            o = M.merge(o, SHOPPERS[(i + seed) % 3], { t: t, turn: Math.sin(t * 0.5 + i) * 0.3 });
            o.ra = (o.ra || 0) * 0.35;
            person(pen, frame(p, yaw + pc.yaw), o);
          }
        }
      }

      // the kids queueing at the shave ice counter: the one at the front
      // getting hers, the rest fidgeting, craning round to see
      function queue(pen, t, M) {
        var q = spots || [0, 1, 2, 3, 4].map(function (i) { var p = at(i / 4); return [p[0], p[1], p[2], Math.PI]; });
        q.forEach(function (sp, i) {
          var k = seed * 13 + i, o = M.merge(M.idle(t, k), KIDS[i % KIDS.length], { scale: 0.78, t: t, seed: Math.floor(t / 5) + i });
          if (i === 0) {
            var u = (t % 5) / 5;
            if (u > 0.35) { o.hold = GEAR.shaveIce; o.aimR = [-0.5, 1.4 + smooth((u - 0.35) / 0.2) * 0.6, 1.55]; o.nod = 0.2; }
            else { o.aimR = [-0.35, 1.0, 1.75]; o.nod = 0.05; }
          } else {
            o.turn = Math.sin(t * 0.6 + i * 1.7) * 0.7;
            o.ll = Math.sin(t * 2.3 + i) * 0.06; o.rl = -o.ll;
            if (i % 2) { o.lean = Math.max(0, Math.sin(t * 0.4 + i)) * 0.12; o.sway = Math.sin(t * 0.4 + i) * 0.08; }
          }
          person(pen, frame([sp[0], sp[1], sp[2]], sp[3]), o);
        });
      }

      // the visitors at the observatory roof's edge: a photograph of the
      // mountain, binoculars on the plume, something pointed out
      function tourists(pen, t, M) {
        for (var i = 0; i < 3; i++) {
          var p = at(i / 2), look = VISITORS[(i + seed) % 3], k = seed * 5 + i;
          var f = frame(p, -Math.PI / 2 + (i - 1) * 0.2);
          var o = M.merge(M.idle(t, k), look, { t: t });
          if (look.act === 'photo') {
            var up = smooth(Math.sin(t * 0.37 + i * 2.0) * 2.5 + 0.8);
            o.aimR = [-0.2 - (1 - up) * 1.15, 2.72 - (1 - up) * 2.3, 1.4 - (1 - up) * 0.5];
            o.aimL = up > 0.5 ? [0.2, 2.72, 1.4] : null;
            o.nod = up > 0.5 ? -0.12 : 0.18;
          } else if (look.act === 'binoculars') {
            o.aimL = [0.18, 2.78, 1.3]; o.aimR = [-0.18, 2.78, 1.3]; o.hold = 'binoculars';
            o.twist = Math.sin(t * 0.25 + i) * 0.35; o.nod = -0.2;
          } else {
            var pt = Math.sin(t * 0.45 + i);
            if (pt > 0.25) o.aimL = [1.6, 2.9 + pt * 0.4, 2.0];
            var tk = M.talk(t, k, -1);
            o.ra = tk.ra; o.rx = tk.rx;
            o.turn = pt > 0.25 ? 0.1 : -0.9 + Math.sin(t * 0.3 + i) * 0.3;
          }
          person(pen, f, o);
        }
      }

      // luau guests on a bench at the long table: eating, talking,
      // laughing, the odd toast, their heads turning to the hula (and the
      // ball fans on the bleachers, up on their feet for a hit)
      function guests(pen, t, dt, M) {
        var face = spec.face || 0, fans = role === 'fans';
        var hitNow = fans && (Math.floor(t / 5) % 4 === 3) && (t % 5) / 5 > 0.46;
        var show = spec.show_p;
        for (var i = 0; i < 3; i++) {
          var p = at(i / 2), k = seed * 9 + i, ph = t * 1.3 + i * 2.1 + seed;
          var back = fans ? -0.6 : 0.25;
          var f = frame([p[0] - Math.sin(face) * back, p[1], p[2] - Math.cos(face) * back], face);
          var look = fans ? FANS[(i + seed) % 3] : GUESTS[(i + seed * 2) % GUESTS.length];
          var o = M.merge(M.idle(t, k), look, { sit: 'chair', seat: 0, t: t, seed: k });
          if (fans) {
            var up = turnTo(i, hitNow ? 1 : 0, hitNow ? 5 : 1.5, dt);
            o.sitK = 1 - up;
            if (up > 0.5) o = M.merge(o, M.cheer(t, k), { sit: 'chair', seat: 0, sitK: 1 - up });
            else if (Math.sin(ph * 0.31) > 0.6) { var sp = M.sip(t, k, -1); o.hold = GEAR.cup; o.aimR = sp.aimR; o.tip = sp.tip; o.nod = sp.nod; }
            else { var tk = M.talk(t, k, 1); o.la = tk.la; o.lx = tk.lx; }
            o.turn = Math.sin(t * 0.3 + i) * 0.3;
          } else {
            // the table's edge is in front, at about the waist
            var eat = Math.sin(ph * 0.31) > 0.85 ? 'toast' : (i % 3 === 1 ? 'talk' : 'eat');
            // a forearm's worth of hand on the table top, at the chest
            o.aimL = [0.5, 0.92, 1.5]; o.lean = 0.06;
            if (eat === 'toast') { o.hold = GEAR.cup; o.ra = -2.9; o.rx = 0.15; o.aimR = null; }
            else if (eat === 'eat') {
              var sp2 = M.sip(t * 1.2, k, -1);
              o.hold = sp2.tip > 0.3 ? GEAR.bite : null;
              o.aimR = sp2.tip > 0.3 ? sp2.aimR : [-0.5, 0.92, 1.5]; o.nod = 0.15 + sp2.nod;
            }
            else { var tk2 = M.talk(t, k, -1); o.ra = tk2.ra; o.rx = tk2.rx; o.nod = tk2.nod; }
            if (show) {
              var want = clamp(wrap(facing(p, show) - face), -1.5, 1.5) * (Math.sin(t * 0.21 + i * 1.9) > -0.2 ? 1 : 0.2);
              o.turn = turnTo(i, want, 1.5, dt); o.twist = o.turn * 0.25;
            }
          }
          person(pen, f, o);
        }
      }

      // taro farmers knee deep in the lo'i, bent double to the planting,
      // stepping back along the row as they go
      function farmers(pen, t, M) {
        for (var i = 0; i < 2; i++) {
          // side by side on neighbouring rows, 3.4 apart (bent double, a
          // body reaches nearly three units ahead of its feet)
          var fpos = 0.5 + 0.5 * Math.sin(t * 0.05 + i * 2.2 + seed), p = at(fpos);
          var side = (i - 0.5) * 3.4;
          p = [p[0] + Math.cos(yaw) * side, p[1], p[2] - Math.sin(yaw) * side];
          var fy = yaw + Math.PI;
          var dip = Math.max(0, Math.sin(t * 1.1 + i * 1.7));
          var walked = fpos * len * (i ? -1 : 1);
          var o = M.merge(M.walk(walked / (3.8 * 0.2 / 0.5) * TAU, 0.2), crouch(0.25), {
            lean: 0.95 + dip * 0.25, la: 0.75 - dip * 0.35, ra: 0.6 + dip * 0.2, lx: 0.15, rx: 0.15, nod: -0.3,
            hat: 'akubra', hatColour: STRAW, band: '#3a6a3a', t: t
          });
          person(pen, frame([p[0], p[1] - 1.1, p[2]], fy), o);
        }
      }

      // fishermen off the end of the wharf: rods out in both hands, lines
      // down to the water, the floats bobbing -- and now and then a fish
      function fishers(pen, t, M) {
        for (var i = 0; i < 3; i++) {
          var p = at(i / 2), fr0 = frame(p, -Math.PI / 2 + (i - 1) * 0.15), k = seed * 3 + i;
          var bite = Math.sin(t * 0.21 + i * 2.3) > 0.94, jerk = bite ? Math.abs(Math.sin(t * 9)) * 0.3 : 0;
          var o = M.merge(M.idle(t, k), {
            hat: i === 1 ? 'akubra' : 'cap', hatColour: i === 1 ? STRAW : ['#2a4a6a', '#3a6a3a', '#c8302a'][i], t: t,
            aimR: [-0.15, 0.75 + jerk, 1.25], aimL: [0.3, 1.45 + jerk * 1.5, 1.6], nod: 0.25
          });
          var fr = person(pen, fr0, o);
          if (!fr) continue;
          var tip = through(pen, fr.hand.r.p, fr.hand.l.p, 0.6, 5.2, 0.1, '#5a3a22');
          var fy = spec.water !== undefined ? spec.water : p[1] - 3.0;
          var flt = [tip[0], fy + (bite ? -0.3 : Math.sin(t * 2 + i) * 0.1), tip[2]];
          pen.rod(tip, flt, 0.04, '#e8e8e8');
          pen.part(frame(flt, 0), 'sph', [0, 0.15, 0], [0.45, 0.45, 0.45], '#e83a2a');
          if (bite) {
            var j = Math.sin(t * 18) * 0.6;
            pen.part(frame([flt[0], flt[1] + 0.8 + Math.abs(j), flt[2]], t * 3), 'box', [0, 0, 0], [0.3, 0.6, 1.2], '#9ab8c8',
                     { rz: j });
          }
        }
      }
    });
  }

  // ===================================================== arrival scene
  /* A bright trade-wind morning on the island.  The mountain rumbles and
     the ground shakes; its crater flares and flings out bombs, and the
     lava comes down its face to the diverter -- off down the west branch
     at first, until the gate clangs over and sends it east, the west
     crusting black behind it.  The flume strides in to the mill, its
     chimney smoking; the cane sways, the cane train chuffs along its foot,
     a whale breaches past the reef -- and the name comes up carved on a
     longboard with a lei over its nose. */
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, lerp = K.lerp, outBack = K.outBack, inOut = K.inOut;
    var dot = K.dot, additive = K.additive, between = K.between, rgba = K.rgba, fitSize = K.fitSize;

    // the lava's way down the mountain: the summit to the diverter, then
    // the west branch and the east one
    var TRUNK = [[800, 236], [790, 280], [812, 330], [796, 372], [800, 404]];
    var WEST = [[800, 404], [742, 430], [680, 452], [612, 480], [560, 512]];
    var EAST = [[800, 404], [858, 430], [920, 452], [988, 480], [1040, 512]];
    function along(path, f) {
      // the point a fraction ``f`` of the way down a polyline (by segments)
      var n = path.length - 1, x = clamp(f, 0, 1) * n, i = Math.min(n - 1, Math.floor(x)), u = x - i;
      return [lerp(path[i][0], path[i + 1][0], u), lerp(path[i][1], path[i + 1][1], u)];
    }
    function stroke(ctx, path, f0, f1, width, colour) {
      if (f1 <= f0) return;
      ctx.strokeStyle = colour; ctx.lineWidth = width; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      ctx.beginPath();
      var p = along(path, f0);
      ctx.moveTo(p[0], p[1]);
      for (var k = 1; k <= 16; k++) { p = along(path, lerp(f0, f1, k / 16)); ctx.lineTo(p[0], p[1]); }
      ctx.stroke();
    }

    Intro.register('rr_firemountain', {
      name: 'Fire Mountain',
      tagline: 'Swing the diverter and send the lava across THEIR line.',
      accent: '#ff7a2a',
      cues: [[0.2, 'rr_fm_rumble', 0.7], [0.9, 'rr_fm_whistle', 0.5], [1.5, 'rr_fm_rumble', 0.9], [1.9, 'rr_fm_hiss', 0.6],
             [3.3, 'rr_fm_clank', 0.9], [3.4, 'rr_fm_bell', 0.5], [4.0, 'rr_fm_whale', 0.4], [4.5, 'rr_fm_drums', 0.7],
             [4.9, 'slam', 0.25]],
      shakes: [[1.5, 7, 0.6], [4.9, 4, 0.25]],
      tagY: 470, tagAt: 5.1,
      setup: function (r) {
        var d = { puffs: [], cane: [], drops: [], clouds: [] };
        for (var i = 0; i < 34; i++) d.puffs.push({ at: i * 0.18 - 1.5, r: between(r, 40, 90), life: between(r, 3, 5), w: between(r, -1, 1) });
        for (i = 0; i < 70; i++) d.cane.push({ x: i * 24 + r() * 8, h: between(r, 44, 74), lean: between(r, -0.3, 0.3) });
        for (i = 0; i < 46; i++) d.drops.push({ a: -Math.PI * between(r, 0.1, 0.9), v: between(r, 140, 300), at: 1.5 + r() * 3.2 });
        for (i = 0; i < 5; i++) d.clouds.push({ x: between(r, 0, VW), y: between(r, 120, 260), s: between(r, 0.7, 1.3) });
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, 600);
        sky.addColorStop(0, '#2f6ad0'); sky.addColorStop(0.7, '#9ccbea'); sky.addColorStop(1, '#f2e8d0');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, 600);
        // trade-wind clouds sailing by
        d.clouds.forEach(function (c, i) {
          var x = (c.x + t * 22 * c.s) % (VW + 300) - 150;
          ctx.fillStyle = rgba('#ffffff', 0.85);
          for (var k = 0; k < 4; k++) {
            ctx.beginPath(); ctx.ellipse(x + k * 38 * c.s, c.y - (k % 2) * 14 * c.s, 46 * c.s, 22 * c.s, 0, 0, K.TAU); ctx.fill();
          }
        });
        // the plume boiling up off the summit and leaning away on the wind
        d.puffs.forEach(function (pf) {
          var age = t - pf.at;
          if (age < 0 || age > pf.life) return;
          var k = age / pf.life;
          ctx.fillStyle = rgba(k < 0.2 ? '#8a6a5a' : '#6a6460', 0.75 * (1 - k * 0.6));
          ctx.beginPath(); ctx.arc(800 + k * k * 460 + pf.w * 30 * k, 226 - k * 280, pf.r * (0.6 + k * 1.7), 0, K.TAU); ctx.fill();
        });
        // the mountain, a glow round its crater
        var erupt = seg(t, 1.4, 2.2);
        ctx.fillStyle = '#3e3836';
        ctx.beginPath(); ctx.moveTo(140, 600); ctx.quadraticCurveTo(600, 300, 750, 236); ctx.lineTo(850, 236);
        ctx.quadraticCurveTo(1000, 300, 1460, 600); ctx.fill();
        ctx.fillStyle = '#4a4440';
        ctx.beginPath(); ctx.moveTo(850, 236); ctx.quadraticCurveTo(1000, 300, 1460, 600); ctx.lineTo(1200, 600);
        ctx.quadraticCurveTo(960, 330, 850, 236); ctx.fill();
        additive(ctx, function () {
          dot(ctx, '#ff6a1a', 800, 232, 110 + erupt * 90, 0.45 + erupt * 0.4, 70 + erupt * 40);
        });
        // lava bombs flung out of the crater
        d.drops.forEach(function (dp) {
          var age = t - dp.at;
          if (age < 0 || age > 1.7) return;
          var x = 800 + Math.cos(dp.a) * dp.v * age, y = 228 + Math.sin(dp.a) * dp.v * age + 170 * age * age;
          ctx.fillStyle = age > 1.2 ? '#c84a1a' : '#ffc04a'; ctx.fillRect(x - 4, y - 4, 8, 8);
        });
        // the lava down the mountainside to the diverter; west at first,
        // until the gate swings over and sends it east -- the west branch
        // crusting black behind it
        var down = seg(t, 1.6, 2.6), swung = seg(t, 3.2, 3.5);
        additive(ctx, function () {
          var p = along(TRUNK, down);
          if (down > 0) dot(ctx, '#ff8a2a', p[0], p[1], 50, 0.8, 30);
        });
        stroke(ctx, TRUNK, 0, down, 20, '#ff5a12');
        stroke(ctx, TRUNK, 0, down, 8, '#ffd24a');
        var west = seg(t, 2.6, 3.4), east = seg(t, 3.45, 4.4);
        stroke(ctx, WEST, 0, west, 18, swung > 0 ? rgba('#6a2a1a', 1) : '#ff5a12');
        if (swung < 1) stroke(ctx, WEST, swung * west, west, 7, '#ffd24a');
        stroke(ctx, EAST, 0, east, 18, '#ff5a12');
        stroke(ctx, EAST, 0, east, 7, '#ffd24a');
        // the diverter: a stone wedge at the fork, the iron gate swinging
        // from across the east mouth to across the west
        ctx.fillStyle = '#2a2624';
        ctx.beginPath(); ctx.moveTo(782, 424); ctx.lineTo(800, 404); ctx.lineTo(818, 424); ctx.closePath(); ctx.fill();
        ctx.save(); ctx.translate(800, 406); ctx.rotate(lerp(-0.9, 0.9, inOut(swung)));
        ctx.fillStyle = '#5a5a5a'; ctx.fillRect(-4, -46, 8, 46);
        ctx.restore();
        // the wheel on its platform below, spinning as the gate goes
        ctx.save(); ctx.translate(800, 452); ctx.rotate(swung * 7);
        ctx.strokeStyle = '#8a2a1a'; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(0, 0, 13, 0, K.TAU); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(-13, 0); ctx.lineTo(13, 0); ctx.moveTo(0, -13); ctx.lineTo(0, 13); ctx.stroke();
        ctx.restore();
        // the flume striding across on its trestle to the mill's tank
        ctx.strokeStyle = '#6a4a30'; ctx.lineWidth = 4;
        for (var b = 0; b < 12; b++) {
          var bx = 1600 - b * 30, by = 470 + b * 4;
          ctx.beginPath(); ctx.moveTo(bx, by); ctx.lineTo(bx - 4, 572); ctx.moveTo(bx - 14, by); ctx.lineTo(bx - 10, 572); ctx.stroke();
        }
        ctx.fillStyle = '#7a5a3a'; ctx.beginPath(); ctx.moveTo(1600, 462); ctx.lineTo(1262, 506); ctx.lineTo(1262, 514); ctx.lineTo(1600, 470); ctx.fill();
        ctx.fillStyle = '#8a6a48'; ctx.fillRect(1236, 498, 34, 30);
        // the mill and its chimney, smoking
        ctx.fillStyle = '#e8e4dc'; ctx.fillRect(1100, 520, 140, 52);
        ctx.fillStyle = '#8a2a20'; ctx.beginPath(); ctx.moveTo(1090, 522); ctx.lineTo(1170, 494); ctx.lineTo(1250, 522); ctx.fill();
        ctx.fillStyle = '#a8523a'; ctx.fillRect(1200, 440, 14, 82);
        for (var s = 0; s < 5; s++) {
          var sk = ((t * 0.4 + s / 5) % 1);
          ctx.fillStyle = rgba('#e8e4dc', 0.7 * (1 - sk));
          ctx.beginPath(); ctx.arc(1207 + sk * 60, 432 - sk * 90, 10 + sk * 22, 0, K.TAU); ctx.fill();
        }
        // the cane, leafy, swaying, and the cane train along its foot
        ctx.fillStyle = '#4a9a3a'; ctx.fillRect(0, 566, VW, 140);
        ctx.fillStyle = '#3a7a30'; ctx.fillRect(0, 540, VW, 30);
        ctx.beginPath(); ctx.moveTo(0, 540);
        for (var cb = 0; cb <= 40; cb++) ctx.lineTo(cb * 40, 528 + Math.sin(cb * 1.7) * 6);
        ctx.lineTo(VW, 560); ctx.lineTo(0, 560); ctx.fill();
        d.cane.forEach(function (c, i) {
          var sway = Math.sin(t * 2 + i * 0.7) * 4;
          ctx.fillStyle = i % 2 ? '#6aae3e' : '#5a9a36';
          ctx.fillRect(c.x - 8, 590 - c.h, 16, c.h + 30);
          ctx.strokeStyle = i % 3 ? '#8ad05a' : '#7ac84a'; ctx.lineWidth = 6;
          ctx.beginPath(); ctx.moveTo(c.x, 594 - c.h); ctx.quadraticCurveTo(c.x - 18 + sway, 570 - c.h, c.x - 30 + sway, 590 - c.h);
          ctx.moveTo(c.x, 594 - c.h); ctx.quadraticCurveTo(c.x + 18 + sway, 568 - c.h, c.x + 30 + sway, 588 - c.h); ctx.stroke();
        });
        var tx = lerp(-260, 1900, seg(t, 0.3, 7.0));
        for (var c2 = 0; c2 < 5; c2++) {
          var cx = tx - c2 * 70;
          ctx.fillStyle = c2 ? '#6a4a30' : '#2a2a2a'; ctx.fillRect(cx, 610, 62, 28);
          ctx.fillStyle = c2 ? '#9aaa5a' : '#c8302a'; ctx.fillRect(cx + 4, c2 ? 592 : 586, 54, c2 ? 20 : 26);
          ctx.fillStyle = '#1a1a1a'; ctx.beginPath(); ctx.arc(cx + 14, 640, 8, 0, K.TAU); ctx.arc(cx + 48, 640, 8, 0, K.TAU); ctx.fill();
        }
        for (var q = 0; q < 4; q++) {
          var qk = ((t * 0.8 + q / 4) % 1);
          ctx.fillStyle = rgba('#f2f2f0', 0.8 * (1 - qk));
          ctx.beginPath(); ctx.arc(tx + 40 - qk * 50, 572 - qk * 60, 8 + qk * 14, 0, K.TAU); ctx.fill();
        }
        // the sand, the sea, the surf, a whale out past the reef
        ctx.fillStyle = '#e8d8a8'; ctx.fillRect(0, 660, VW, 28);
        var sea = ctx.createLinearGradient(0, 688, 0, VH);
        sea.addColorStop(0, '#2a8ab8'); sea.addColorStop(1, '#1a5a8a');
        ctx.fillStyle = sea; ctx.fillRect(0, 688, VW, VH - 688);
        for (var w = 0; w < 5; w++) {
          var wy = 696 + ((t * 26 + w * 40) % 200);
          ctx.fillStyle = rgba('#f4f8f8', 0.6 * (1 - (wy - 696) / 200)); ctx.fillRect(0, wy, VW, 4);
        }
        var wk = seg(t, 3.7, 4.8);
        if (wk > 0 && wk < 1) {
          ctx.save(); ctx.translate(1240, 792 - Math.sin(wk * Math.PI) * 76); ctx.rotate(-0.9 + wk * 1.8);
          ctx.fillStyle = '#2a3a4a'; ctx.beginPath(); ctx.ellipse(0, 0, 86, 24, 0, 0, K.TAU); ctx.fill();
          ctx.fillStyle = '#e8e8e8'; ctx.beginPath(); ctx.ellipse(6, 10, 66, 10, 0, 0, K.TAU); ctx.fill();
          ctx.restore();
          ctx.fillStyle = rgba('#ffffff', 0.7 * Math.sin(wk * Math.PI));
          ctx.beginPath(); ctx.ellipse(1240, 790, 120 * wk, 14, 0, 0, K.TAU); ctx.fill();
        }
        // palms in the foreground, tossing in the trade wind
        [[110, -0.2], [250, 0.15], [1390, 0.25], [1510, -0.1]].forEach(function (pm, i) {
          ctx.strokeStyle = '#8a7058'; ctx.lineWidth = 15;
          var topX = pm[0] + pm[1] * 300, sway = Math.sin(t * 1.6 + i) * 0.12;
          ctx.beginPath(); ctx.moveTo(pm[0], VH); ctx.quadraticCurveTo(pm[0] + pm[1] * 200, 640, topX, 430); ctx.stroke();
          for (var f = 0; f < 8; f++) {
            var a = f / 8 * Math.PI * 2 + sway;
            ctx.fillStyle = f % 2 ? '#3a8a3a' : '#2e7a34';
            ctx.save(); ctx.translate(topX, 430); ctx.rotate(a);
            ctx.beginPath(); ctx.ellipse(72, 12, 84, 14, 0.35, 0, K.TAU); ctx.fill(); ctx.restore();
          }
          ctx.fillStyle = '#6a5a2a';
          ctx.beginPath(); ctx.arc(topX - 6, 440, 9, 0, K.TAU); ctx.arc(topX + 8, 444, 9, 0, K.TAU); ctx.fill();
        });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'Fire Mountain').toUpperCase();
        var k = outBack(seg(t, 4.6, 5.1), 1.4);
        if (k <= 0) return;
        ctx.save();
        ctx.translate(800, 250 - (1 - k) * 320);
        ctx.rotate(-0.035);
        // a longboard, the name carved along it, a lei draped over its nose
        var w = 1000, h = 156;
        ctx.fillStyle = 'rgba(0,0,0,0.25)';
        ctx.beginPath(); ctx.ellipse(10, 14, w / 2, h / 2, 0, 0, K.TAU); ctx.fill();
        var board = ctx.createLinearGradient(0, -h / 2, 0, h / 2);
        board.addColorStop(0, '#ffe27a'); board.addColorStop(1, '#f2b82a');
        ctx.fillStyle = board;
        ctx.beginPath(); ctx.ellipse(0, 0, w / 2, h / 2, 0, 0, K.TAU); ctx.fill();
        ctx.strokeStyle = '#e83a5a'; ctx.lineWidth = 6;
        ctx.beginPath(); ctx.ellipse(0, 0, w / 2 - 16, h / 2 - 14, 0, 0, K.TAU); ctx.stroke();
        ctx.strokeStyle = '#2a2420'; ctx.lineWidth = 6;
        ctx.beginPath(); ctx.ellipse(0, 0, w / 2, h / 2, 0, 0, K.TAU); ctx.stroke();
        var size = fitSize(ctx, name, 'bold #px ' + HEAVY, 90, w - 260, 0.04);
        ctx.font = 'bold ' + size + 'px ' + HEAVY;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = 'rgba(122,42,20,0.35)'; ctx.fillText(name, -20, 8);
        ctx.fillStyle = '#2a2420'; ctx.fillText(name, -24, 4);
        // the lei: a ring of plumeria hung over the nose of the board
        for (var f = 0; f < 22; f++) {
          var a = f / 22 * K.TAU;
          var fx = w / 2 - 92 + Math.cos(a) * 46, fy = 4 + Math.sin(a) * 62;
          ctx.fillStyle = ['#f8f4e8', '#ffd04a', '#f8f4e8', '#e83a5a'][f % 4];
          ctx.beginPath(); ctx.arc(fx, fy, 10, 0, K.TAU); ctx.fill();
          ctx.fillStyle = '#f2b82a'; ctx.beginPath(); ctx.arc(fx, fy, 3, 0, K.TAU); ctx.fill();
        }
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
    Thumbs.registerWorld('rr_firemountain', {
      sky: { top: '#2f6ad0', horizon: '#d8eef8', sun: [0.4, 0.6, -0.5], clouds: 0.9, tint: '#fff4e0' },
      camera: [[-44, 27, 46], [0, 7, -16], 54],
      build: function (parts, k) {
        var LAVA = '#ff7a1a', HOT = '#ffc04a', CRUST = '#3a2a24', ROCK = '#2e2a28';
        // the grass, and the old black flows rising toward the mountain
        k.box([0, -0.3, 10], [260, 0.6, 170], '#5aa83e', { st: 1 });
        k.box([-65, 0.9, -64], [130, 2.4, 70], '#4a4440', { st: 1 });
        k.box([69, 0.9, -64], [122, 2.4, 70], '#4a4440', { st: 1 });
        k.box([-50, 2.4, -84], [90, 2.4, 40], '#3e3834', { st: 1 });
        k.box([70, 2.2, -80], [80, 2.0, 30], '#56504a', { st: 1 });
        // the volcano filling the sky: crater aglow, lava down its face, the plume
        k.shape('cone', [20, 70, -230], [320, 170, 210], '#3e3836');
        k.shape('sph', [20, 152, -228], [44, 16, 30], '#ff6a1a', { m: 'neon' });
        var prev = null;
        for (var y = 146; y > 30; y -= 16) {
          var z = -230 + 105 * (155 - y) / 170 + 2, x = 20 + Math.sin(y / 23) * 7;
          if (prev) {
            var dy = y - prev[1], dz = z - prev[2], dx = x - prev[0], len = Math.sqrt(dx * dx + dy * dy + dz * dz);
            k.box([(x + prev[0]) / 2, (y + prev[1]) / 2, (z + prev[2]) / 2], [9, 2, len + 1], LAVA,
                  { m: 'neon', r: [Math.asin(-dy / len), Math.atan2(dx, dz), 0] });
          }
          prev = [x, y, z];
        }
        for (var p = 0; p < 7; p++) {
          k.shape('sph', [20 + p * p * 3, 168 + p * 16, -232 - p * 4], [36 + p * 12, 26 + p * 8, 36 + p * 12],
                  p < 2 ? '#8a6a5a' : '#7a7470', { a: 0.8 });
        }
        // the channel down to the diverter: banks of black rock, lava in it
        k.box([4, 0.8, -56], [6, 1.6, 84], LAVA, { m: 'neon' });
        k.box([4, 1.65, -56], [2.4, 0.1, 80], HOT, { m: 'neon' });
        k.box([0.2, 1.3, -56], [1.6, 2.6, 84], ROCK, { st: 1 });
        k.box([7.8, 1.3, -56], [1.6, 2.6, 84], ROCK, { st: 1 });
        // the fork: the stone wedge, the iron gate swung across the east mouth
        k.box([4, 1.4, -10], [4.6, 2.8, 4], '#4a4440', { st: 1 });
        k.box([7.6, 1.9, -15.4], [0.8, 3.8, 7.4], '#5a5a5a', { m: 'metal', r: [0, 0.75, 0] });
        // the west branch, running hot down toward the line in front ...
        k.box([-9, 0.45, -1], [6, 0.9, 30], LAVA, { m: 'neon', r: [0, -0.85, 0] });
        k.box([-9, 0.95, -1], [2.2, 0.1, 26], HOT, { m: 'neon', r: [0, -0.85, 0] });
        k.box([-22.5, 0.45, 10.5], [6, 0.9, 10], LAVA, { m: 'neon', r: [0, -0.85, 0] });
        // ... and the east branch it was sent down last time, crusting black
        k.box([17, 0.42, -1], [6, 0.84, 30], CRUST, { r: [0, 0.85, 0] });
        k.box([15, 0.88, -3], [1.6, 0.1, 3], '#c84a1a', { r: [0, 0.4, 0] });
        k.box([20, 0.88, 1], [1.4, 0.1, 2], '#a83a1a', { r: [0, 1.2, 0] });
        // the wheel on its platform under a tin roof, a fight on for it
        k.box([4, 0.6, -2], [9, 1.2, 6], '#4a4440', { st: 1 });
        k.box([4, 2.2, -2.6], [1.4, 2.0, 1.4], '#4a4a4a', { m: 'metal' });
        k.shape('cyl', [4, 3.35, -2.6], [4.2, 0.4, 4.2], '#9a2a1a', { m: 'metal' });
        k.box([4, 3.6, -2.6], [3.8, 0.3, 0.4], '#3a3a3a', { m: 'metal' });
        k.box([4, 3.6, -2.6], [0.4, 0.3, 3.8], '#3a3a3a', { m: 'metal' });
        for (var px = -1; px <= 1; px += 2) k.box([4 + px * 4.2, 4.6, -4.4], [0.5, 7.0, 0.5], '#5a4030');
        k.box([4, 8.3, -3.2], [10, 0.5, 5], '#a8aeb2', { m: 'metal' });
        k.player(5.6, -0.4, -2.4, { anim: 'idle', time: 0.2, y: 1.2, wear: cap(RED) });
        k.player(2.2, -1.2, 2.3, { anim: 'idle', time: 0.6, y: 1.2, wear: cap(BLUE) });
        k.player(16, 8, -2.0, { anim: 'run', time: 0.4, wear: cap(BLUE) });
        // the line in front, the lava across it, our cart held short of it
        k.box([-24, 0.16, 18], [5.6, 0.32, 120], '#6a5a4a', { r: [0, 0.62, 0] });
        k.box([-24.9, 0.4, 18.6], [0.3, 0.2, 120], '#8a8a8a', { m: 'metal', r: [0, 0.62, 0] });
        k.box([-23.1, 0.4, 17.4], [0.3, 0.2, 120], '#8a8a8a', { m: 'metal', r: [0, 0.62, 0] });
        cart(k, -24, 0.1, 18, -2.52, RED);
        k.player(-20.6, 23.4, -2.52, { anim: 'run', time: 0.1, wear: cap(RED) });
        k.player(-27.4, 21.6, -2.3, { anim: 'idle', time: 0.5, wear: cap(RED) });
        // palms, the flume striding in to the mill's tank, the chimney smoking
        [[-46, 8, 0.2], [30, 18, -0.25], [-12, -30, 0.15]].forEach(function (pm) {
          k.shape('cyl', [pm[0], 7, pm[1]], [1.0, 14, 1.0], '#8a7058', { r: [0, 0, pm[2]] });
          var tx = pm[0] - Math.sin(pm[2]) * 7;
          for (var f = 0; f < 7; f++) {
            k.box([tx + Math.sin(f * 0.9) * 3, 13.6, pm[1] + Math.cos(f * 0.9) * 3], [1.6, 0.14, 7], f % 2 ? '#3a8a3a' : '#2e7a34',
                  { r: [0.45, f * 0.9, 0] });
          }
        });
        for (var b = 0; b < 8; b++) {
          var bx = 30 + b * 9, bz = -46 - b * 6;
          k.box([bx - 1.4, 6, bz], [0.6, 12, 0.6], '#5a4030');
          k.box([bx + 1.4, 6, bz], [0.6, 12, 0.6], '#5a4030');
        }
        k.box([61.5, 12.6, -67], [2.8, 1.2, 76], '#7a5a3a', { r: [0, 0.98, 0] });
        k.shape('cyl', [28, 15, -44], [7, 6, 7], '#8a6a48');
        k.shape('cyl', [10, 18, -60], [5, 36, 5], '#a8523a');
        for (var q = 0; q < 5; q++) k.shape('sph', [10 + q * 3, 39 + q * 5, -60 - q * 2], [5 + q * 2, 4 + q * 2, 5 + q * 2], '#e8e4dc', { a: 0.6 });
      }
    });
  }
})(window);
