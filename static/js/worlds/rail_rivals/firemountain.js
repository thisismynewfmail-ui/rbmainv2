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
    function person(pen, f, o) {
      var walk = o.walk || 0;
      for (var s = -1; s <= 1; s += 2) {
        var lg = child(f, [s * 0.45, 2.0, 0], Math.sin(walk) * 0.5 * s + (o.sit ? -1.4 : 0), 0, 0);
        pen.part(lg, 'box', [0, -1.0, 0], [0.8, 2.0, 0.8], o.legs || '#3a4a6a');
      }
      pen.part(f, 'box', [0, 3.1, 0], [1.9, 2.2, 1.0], o.top || '#c4281c');
      if (o.skirt) pen.part(f, 'box', [0, 1.6, 0], [2.2, 1.8, 1.4], o.skirt);
      if (o.lei) pen.part(f, 'box', [0, 4.0, 0.1], [1.6, 0.4, 1.2], o.lei);
      for (var a = -1; a <= 1; a += 2) {
        var sh = child(f, [a * 1.25, 4.0, 0], a > 0 ? (o.arm || 0) : (o.arm2 || 0), 0, a * (o.spread || 0.05));
        pen.part(sh, 'box', [0, -0.9, 0], [0.6, 1.9, 0.6], o.sleeve || o.top || '#c4281c');
        pen.part(sh, 'box', [0, -1.95, 0], [0.55, 0.35, 0.55], o.skin || '#f5cd30');
        if (a > 0 && o.hold) pen.part(sh, 'box', o.holdAt || [0, -2.3, -0.3], o.hold[0], o.hold[1]);
      }
      var hd = child(f, [0, 4.85, 0], o.nod || 0, o.look || 0, 0);
      pen.part(hd, 'box', [0, 0.55, 0], [1.1, 1.1, 1.1], o.skin || '#f5cd30');
      if (o.hat) { pen.part(hd, 'box', [0, 1.15, 0], [1.9, 0.14, 1.9], o.hat); pen.part(hd, 'box', [0, 1.45, 0], [1.1, 0.5, 1.1], o.hat); }
      if (o.flower) pen.part(hd, 'box', [0.56, 0.9, 0.2], [0.3, 0.5, 0.5], o.flower);
      return hd;
    }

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

    // ---- surfers riding the waves in
    Rigs.register('fm_surfers', function (spec) {
      var n = spec.n || 4;
      return {
        radius: 400,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var u = (t * 0.07 + i / n) % 1, x = spec.p[0] + (i - n / 2) * 60 + Math.sin(t * 0.3 + i) * 10 + u * 40;
            var z = spec.p[2] + 14 - u * 20, standing = u > 0.3 && u < 0.9;
            var f = frame([x, spec.p[1] + 0.2, z], Math.PI / 2 + 0.6);
            pen.part(f, 'box', [0, 0, 0], [1.2, 0.2, 5.0], ['#f2c42a', '#e83a5a', '#3a8ae8', '#f2f2ee'][i % 4]);
            person(pen, child(f, [0, standing ? 0.1 : -1.6, 0], 0, standing ? Math.PI / 2 : 0, 0), {
              top: '#2a2a2a', legs: '#2a6a9a', skin: ['#c88a5a', '#e8b88a', '#8a5a3a', '#f5cd30'][i % 4], sit: !standing,
              arm: standing ? -1.4 : -0.4, arm2: standing ? 1.2 : -0.4, spread: standing ? 0.6 : 0
            });
          }
        }
      };
    });

    // ---- an outrigger canoe paddled round offshore
    Rigs.register('fm_canoe', function (spec) {
      var R = spec.r || 90;
      return {
        radius: R + 200,
        draw: function (pen, t) {
          var a = t * 0.06;
          var x = spec.p[0] + Math.cos(a) * R, z = spec.p[2] + 30 + Math.sin(a) * 20;
          var f = frame([x, spec.p[1] + 0.3, z], a + Math.PI / 2 + 1.57);
          pen.part(f, 'box', [0, 0, 0], [1.6, 1.0, 14], '#c8302a');
          pen.part(f, 'box', [3.6, -0.2, 0], [0.6, 0.5, 9], '#e8e0c8');
          for (var k = -1; k <= 1; k += 2) pen.part(f, 'box', [1.8, 0.4, k * 3], [3.6, 0.2, 0.3], '#6a4a30');
          for (var p = 0; p < 6; p++) {
            var stroke = Math.sin(t * 4 + p * 0.3);
            person(pen, child(f, [0, -1.2, -5 + p * 2], 0, 0, 0), { sit: true, top: p % 2 ? '#f2c42a' : '#2a6a9a', legs: '#2a2a2a', skin: '#c88a5a',
                                                               arm: -1.2 + stroke * 0.6, arm2: -1.2 + stroke * 0.6 });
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

    // ---- the luau: hula dancers in grass skirts, drummers, the ukulele
    Rigs.register('fm_hula', function (spec, ctx) {
      var n = spec.n || 4, playAt = -10;
      return {
        radius: 90,
        draw: function (pen, t) {
          var p = spec.p;
          for (var i = 0; i < n; i++) {
            var sway = Math.sin(t * 2.6 + i * 0.4), x = p[0] - 4.5 + i * 3;
            var f = child(frame([x + sway * 0.3, p[1], p[2]], Math.PI), [0, 0, 0], 0, 0, sway * 0.08);
            person(pen, f, { top: '#f2a0b0', legs: '#c88a5a', skin: '#c88a5a', skirt: '#c8b860', lei: '#f2e23a', flower: '#e83a5a',
                             arm: -1.5 + Math.sin(t * 1.3 + i) * 0.6, arm2: -1.5 - Math.sin(t * 1.3 + i) * 0.6, spread: 0.5 });
          }
          for (var d = 0; d < 2; d++) {
            var df = frame([p[0] + 6.6, p[1], p[2] - 1.4 + d * 2.8], -Math.PI / 2);
            person(pen, df, { sit: true, top: '#f2f2ee', legs: '#2a2a2a', skin: '#8a5a3a', arm: -1.2 + Math.abs(Math.sin(t * 6 + d)) * 0.8,
                              arm2: -1.2 + Math.abs(Math.sin(t * 6 + d + 1)) * 0.8, lei: '#3a9a3a' });
            pen.part(df, 'cyl', [0, 0.9, 1.2], [1.6, 1.8, 1.6], '#6a4a2a');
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
          var o = { walk: t * 9, top: '#7a5a3a', legs: '#5a4030', skin: '#c88a5a', hat: null, lei: '#3a9a3a',
                    arm: carrying ? -1.2 : Math.sin(t * 9) * 0.5, arm2: carrying ? -1.2 : -Math.sin(t * 9) * 0.5 };
          if (carrying) { o.hold = [[1.4, 1.0, 1.2], '#4a4440']; o.holdAt = [-1.2, -2.0, -0.8]; }
          person(pen, g, o);
        }
      };
    });

    // ---- a paniolo in the corral, his lariat spinning over his head
    Rigs.register('fm_paniolo', function (spec) {
      return {
        radius: 90,
        draw: function (pen, t) {
          var p = spec.p, look = t * 0.4;
          var f = frame(p, Math.sin(look) * 1.2);
          person(pen, f, { top: '#c8302a', legs: '#3a4a6a', skin: '#c88a5a', hat: '#e8d8a8', lei: '#f2e23a', arm: -2.6, arm2: -0.2 });
          var spin = t * 5;
          var loop = child(f, [1.3, 7.6, 0], 0, spin, 0);
          pen.part(loop, 'torus', [1.4, 0, 0], [4.2, 0.6, 4.2], '#c8a878');
          pen.rod(Rigs.point(f, [1.3, 6.2, 0]), Rigs.point(loop, [0, 0, 0]), 0.12, '#c8a878');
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

    // ---- Sunday ball game on the camp field: the pitcher winds up and
    // throws, the batter swings -- mostly misses -- and every so often a
    // crack, a fly ball out to centre, the fielder running under it, the
    // bleachers on their feet
    Rigs.register('fm_ballgame', function (spec, ctx) {
      var heard = -10;
      return {
        radius: 140,
        draw: function (pen, t) {
          var h = spec.p, P = 5.0, k = Math.floor(t / P), u = (t % P) / P, hit = k % 4 === 3;
          function at(dx, dz) { return [h[0] + dx, h[1], h[2] + dz]; }
          function look(from, to) { return Math.atan2(to[0] - from[0], to[2] - from[2]); }
          var mound = at(9, -9), plate = at(0, 0);
          // the pitcher: wind up, throw
          var wind = u < 0.3 ? u / 0.3 : 0, thrown = u >= 0.3;
          person(pen, frame(mound, look(mound, plate)), { top: '#f2f2ee', legs: '#2a4a8a', skin: '#c88a5a', hat: '#2a4a8a',
            arm: thrown ? -0.6 - Math.max(0, 0.5 - u) * 4 : -2.6 * wind, arm2: -0.6 });
          // the catcher crouched behind the plate, the batter beside it
          person(pen, frame(at(-1.4, 1.4), look(at(-1.4, 1.4), mound)), { sit: true, top: '#3a3a3a', legs: '#2a4a8a', skin: '#e8b88a',
            arm: -1.4, arm2: -1.2, hat: '#3a3a3a' });
          var swing = u > 0.42 && u < 0.55 ? (u - 0.42) / 0.13 : (u >= 0.55 ? 1 : 0);
          var bf = frame(at(1.2, 0.6), look(at(1.2, 0.6), mound) - 1.2 + swing * 2.2);
          person(pen, bf, { top: '#c8302a', legs: '#f2f2ee', skin: '#8a5a3a', hat: '#c8302a', arm: -1.6, arm2: -1.6 });
          pen.part(child(bf, [0.2, 4.2, 0.6], 0, 0, -1.2 + swing * 0.4), 'cyl', [0, 0.9, 0], [0.25, 2.4, 0.25], '#c8a060');
          // the ball
          var ball;
          if (u >= 0.3 && u < 0.46) {
            var f = (u - 0.3) / 0.16;
            ball = [mound[0] + (plate[0] - mound[0]) * f, h[1] + 4.6 - f * 1.2, mound[2] + (plate[2] - mound[2]) * f];
          } else if (hit && u >= 0.46) {
            var g = Math.min(1, (u - 0.46) / 0.45);
            ball = [h[0] + g * 34, h[1] + 3.4 + Math.sin(g * Math.PI) * 22, h[2] - g * 34];
            if (t - heard > P / 2 && ctx.sound) { heard = t; ctx.sound('rr_fm_bat', plate, 0.8); ctx.sound('rr_fm_cheer', at(27, 5), 0.6); }
          } else if (!hit && u >= 0.46 && u < 0.6) {
            ball = at(-1.4, 1.8); ball[1] += 3.0;
          }
          if (ball) pen.part(frame(ball, 0), 'sph', [0, 0, 0], [0.5, 0.5, 0.5], '#f8f8f4');
          // the fielders: first, short, centre (who runs under a fly ball)
          var cf = hit && u > 0.46 ? Math.min(1, (u - 0.46) / 0.4) : 0;
          var cpos = at(30 + cf * 4, -30 - cf * 4);
          person(pen, frame(cpos, look(cpos, plate)), { walk: cf > 0 && cf < 1 ? t * 10 : 0, top: '#f2f2ee', legs: '#2a4a8a',
            skin: '#f5cd30', hat: '#2a4a8a', arm: cf >= 1 ? -2.8 : -0.4, arm2: -0.4 });
          person(pen, frame(at(19, -2), look(at(19, -2), plate)), { top: '#f2f2ee', legs: '#2a4a8a', skin: '#e8b88a',
            hat: '#2a4a8a', arm: -0.9, arm2: -0.9 });
          person(pen, frame(at(8, -20), look(at(8, -20), plate)), { top: '#f2f2ee', legs: '#2a4a8a', skin: '#8a5a3a',
            hat: '#2a4a8a', arm: -0.9, arm2: -0.9, nod: 0.3 });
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

    // ---- folk: shoppers at the store, kids queueing for shave ice,
    // visitors on the observatory roof
    Rigs.register('fm_folk', function (spec, ctx) {
      var a = spec.p, b = spec.q || spec.p, role = spec.role || 'shoppers', seed = spec.seed || 0;
      var skins = ['#f5cd30', '#e8b88a', '#c88a5a', '#8a5a3a'];
      var tops = ['#e83a5a', '#f2f2ee', '#3a8ae8', '#3ac85a', '#f2a52a', '#a83ae8'];
      function at(f) { return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f]; }
      return {
        radius: 80, at: at(0.5),
        draw: function (pen, t) {
          var n = role === 'queue' ? 5 : 3;
          if (role === 'guests' || role === 'fans') { guests(pen, t); return; }
          if (role === 'farmers') { farmers(pen, t); return; }
          if (role === 'fishers') { fishers(pen, t); return; }
          for (var i = 0; i < n; i++) {
            var p = at(n === 1 ? 0.5 : i / (n - 1));
            var o = { top: tops[(i + seed) % tops.length], legs: i % 2 ? '#2a6a9a' : '#f2e8d8', skin: skins[(i + seed) % 4] };
            var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
            if (role === 'queue') {
              o.arm = i === 0 ? -1.4 : -0.2 + Math.sin(t * 2 + i) * 0.2; o.hold = i === 0 ? [[0.6, 0.9, 0.6], ['#e83a3a', '#3a8ae8', '#f2e23a'][Math.floor(t / 5) % 3]] : null;
              person(pen, frame(p, Math.PI + Math.sin(t * 0.5 + i) * 0.2), o);
            } else if (role === 'tourists') {
              var snap = Math.sin(t * 0.9 + i * 2.1) > 0.3;
              o.arm = snap ? -1.6 : -0.3; o.arm2 = snap ? -1.6 : 0; o.hold = [[0.8, 0.6, 0.5], '#1a1a1a']; o.hat = i % 2 ? '#f2f2ee' : null;
              person(pen, frame(p, -Math.PI / 2 + Math.sin(t * 0.3 + i) * 0.4), o);
            } else {
              var u = (t * 0.05 + i * 0.33 + seed * 0.2) % 2, back = u > 1, f = back ? 2 - u : u;
              o.walk = t * 6 + i;
              if (role === 'workers') {
                // a sack of sugar on the shoulder one way, empty-handed back
                o.hat = '#e8d8a8'; o.top = ['#f2f2ee', '#3a6aa8', '#8a5a3a'][i % 3];
                if (!back) { o.arm = -2.8; o.hold = [[1.2, 0.9, 1.8], '#e8dcc0']; o.holdAt = [0, -2.1, 0.2]; }
              } else {
                o.hold = [[0.8, 1.0, 1.2], '#e8dcc0'];
              }
              person(pen, frame(at(f), yaw + (back ? Math.PI : 0)), o);
            }
          }
        }
      };
      // luau guests on a bench: eating, talking, laughing, the odd toast
      // (and the ball fans on the bleachers, up on their feet for a hit)
      function guests(pen, t) {
        var face = spec.face || 0, fans = role === 'fans';
        var cheer = fans && (Math.floor(t / 5) % 4 === 3) && (t % 5) / 5 > 0.5;
        for (var i = 0; i < 3; i++) {
          var p = at(i / 2), ph = t * 1.3 + i * 2.1 + seed;
          var o = { sit: true, top: ['#e83a5a', '#f2a52a', '#3a8ae8', '#f2f2ee', '#a83ae8'][(i + seed) % 5], legs: '#2a2a2a',
                    skin: skins[(i + seed * 3) % 4], lei: ['#f2e23a', '#e83a5a', '#f2f2ee'][(i + seed) % 3],
                    arm: Math.sin(ph) > 0.4 ? -2.2 : -0.9, arm2: -0.7, nod: Math.sin(ph * 1.7) * 0.15,
                    look: Math.sin(ph * 0.4) * 0.6 };
          if (Math.sin(ph * 0.31) > 0.85) { o.arm = -2.9; o.hold = [[0.5, 0.8, 0.5], fans ? '#f2f2ee' : '#f2c42a']; }
          if (cheer) { o.sit = false; o.arm = -2.9 + Math.sin(t * 9 + i) * 0.3; o.arm2 = -2.9; o.hold = null;
                       person(pen, frame([p[0], p[1], p[2]], face), o); continue; }
          person(pen, frame([p[0], p[1] + 0.4 - 2.0, p[2]], face), o);
        }
      }
      // taro farmers knee deep in the lo'i, bent to the planting, edging
      // along the rows
      function farmers(pen, t) {
        for (var i = 0; i < 2; i++) {
          var f = 0.5 + 0.5 * Math.sin(t * 0.05 + i * 2.2 + seed), p = at(f), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + i * Math.PI;
          var dip = Math.max(0, Math.sin(t * 1.1 + i * 1.7));
          var fr = frame([p[0] + i * 2.2, p[1] - 1.1, p[2] + i * 1.4], yaw);
          var body = child(fr, [0, 2.0, 0], 0.6 + dip * 0.3, 0, 0);
          person(pen, child(body, [0, -2.0, 0], 0, 0, 0), { top: i ? '#3a6aa8' : '#f2f2ee', legs: '#2a2a2a', skin: '#c88a5a',
            hat: '#e8d8a8', arm: -0.9 - dip * 0.6, arm2: -0.9 - dip * 0.5 });
        }
      }
      // fishermen off the end of the wharf: rods out, lines down to the
      // water, the floats bobbing -- and now and then a fish
      function fishers(pen, t) {
        for (var i = 0; i < 3; i++) {
          var p = at(i / 2), fr = frame(p, -Math.PI / 2 + (i - 1) * 0.15);
          person(pen, fr, { top: ['#f2f2ee', '#3a6aa8', '#c8302a'][i], legs: '#3a4a6a', skin: skins[(i + 2) % 4],
                            hat: i === 1 ? '#e8d8a8' : '#2a4a6a', arm: -1.0, arm2: -0.8 });
          var hand = Rigs.point(fr, [1.2, 3.0, 1.2]);
          var tip = Rigs.point(fr, [1.4, 6.6 + Math.sin(t * 0.8 + i) * 0.3, 8.0]);
          pen.rod(hand, tip, 0.12, '#5a3a22');
          var bite = Math.sin(t * 0.21 + i * 2.3) > 0.94;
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
