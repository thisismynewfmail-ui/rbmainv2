/* Whodunit's twists that are more than the lights going out -- the client's
   half of each (the rules are in app/game/worlds/whodunit.py, ``_tw_<kind>_*``).

   Each registers with the plugin (whodunit.js):

     WdTwists.register(kind, function (api) { return {
       text: {warn, warnSub, on, onSub, off, colour, chip, warnSound, onSound, offSound},
       map(map), reset(), warn(msg), start(msg), end(msg), message(msg),
       snapshot(ax), step(dt, time) -> {dark, fog, fogColor, fogFar, ambient, veil, veilAlpha},
       draw(renderer, dt, time), nameTag(player), avatarParts(player, parts, self),
       disguised(player), moveScale(), jolt()
     }; });

   ``api`` is the plugin's: arena, client, extra(), centre(), local(p), play(name,
   at, vol), now(), rgb(hex), hash(n), esc(text), drawParts(...), playerPos(id),
   nameOf(id), inPlay(), eye(), role(), ax(), rigs(). */
(function (global) {
  'use strict';
  var WdTwists = global.WdTwists = global.WdTwists || {
    kinds: {},
    register: function (kind, factory) { this.kinds[kind] = factory; }
  };
  var GA = global.GameAudio;

  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }

  // ========================================================= the overture
  /* The Paragon Opera House: the house lights go down and the follow spot
     comes up.  Dark everywhere -- no names but on whoever is close -- and a
     circle of light on the boards that picks out one guest after another:
     whoever is in it is lit for the whole house to see.  The beam is drawn
     from the lamp in the gods (extra.spot_from) to the circle. */
  WdTwists.register('overture', function (api) {
    var spot = null, shown = null, on = false, flash = 0;
    var motes = [];
    for (var i = 0; i < 26; i++) motes.push([Math.random(), Math.random(), Math.random() * 6.28]);
    function from() {
      var ex = api.extra();
      return ex.spot_from || null;
    }
    function lit(p) {
      return !!(shown && p && flat(p, shown) < shown[3] && Math.abs(p[1] - shown[1]) < 4);
    }
    return {
      text: { warn: 'THE OVERTURE', warnSub: 'The house lights are going down...',
              on: 'CURTAIN UP', onSub: 'A dark house -- whoever stands in the spotlight is seen by all',
              off: 'The house lights come up', colour: '#fff1a8', chip: 'SPOTLIGHT',
              warnSound: 'wd_tuning', onSound: 'wd_spot', offSound: 'wd_applause' },
      reset: function () { spot = null; shown = null; on = false; },
      start: function () { on = true; },
      end: function () { on = false; spot = null; shown = null; },
      snapshot: function (ax) { spot = ax.sp || null; if (!spot) shown = null; },
      message: function (msg) {
        if (msg.what === 'spotlit') {
          api.arena.banner('MURDER IN THE SPOTLIGHT', 'The whole house saw it' +
            (msg.where ? ' -- ' + api.esc(msg.where) : ''), 'red', 3600);
          api.play('wd_scream', null, 1);
          flash = api.now() + 0.4;
        }
      },
      step: function (dt) {
        if (!on) return null;
        if (spot) {
          if (!shown) shown = spot.slice();
          var k = Math.min(1, dt * 10);
          for (var j = 0; j < 4; j++) shown[j] += (spot[j] - shown[j]) * k;
          shown[4] = spot[4];
        }
        return { dark: 0.9, veil: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 30%, rgba(4,2,10,0.62) 100%)' };
      },
      draw: function (renderer, dt, time) {
        if (!on || !shown) return;
        var col = api.rgb('#fff1c8');
        var hot = api.now() < flash ? 1.6 : 1;
        // the circle on the boards, its bright rim, and the beam from the gods
        renderer.pushRaw('cyl', shown[0], shown[1] + 0.07, shown[2], 0, 0, 0, shown[3] * 2, 0.05, shown[3] * 2,
                         col, 0.42 * hot, 0, 2, 0, null);
        renderer.pushRaw('cyl', shown[0], shown[1] + 0.09, shown[2], 0, 0, 0, shown[3] * 2.12, 0.03,
                         shown[3] * 2.12, api.rgb('#ffffff'), 0.25, 0, 2, 0, null);
        var src = from();
        if (src) {
          var dx = shown[0] - src[0], dy = shown[1] + 1 - src[1], dz = shown[2] - src[2];
          var len = Math.sqrt(dx * dx + dy * dy + dz * dz);
          var yaw = Math.atan2(dx, dz), pitch = Math.atan2(Math.sqrt(dx * dx + dz * dz), dy);
          // a cone, point at the lamp: drawn as stacked rings of thin light
          for (var s = 0; s < 6; s++) {
            var u = (s + 0.5) / 6;
            var w = 1.2 + u * shown[3] * 1.6;
            renderer.pushRaw('cyl', src[0] + dx * u, src[1] + dy * u, src[2] + dz * u, pitch, yaw, 0,
                             w, len / 6, w, col, 0.05, 0, 2, 0, null);
          }
          // dust turning in the beam
          motes.forEach(function (m, i) {
            var u2 = (m[0] + time * 0.03) % 1;
            var r = (0.3 + u2 * shown[3] * 0.8) * (m[1] - 0.5);
            renderer.pushRaw('box', src[0] + dx * u2 + Math.cos(m[2] + time) * r,
                             src[1] + dy * u2 + Math.sin(time * 0.7 + i) * 0.4,
                             src[2] + dz * u2 + Math.sin(m[2] + time) * r, 0, 0, 0, 0.12, 0.12, 0.12,
                             col, 0.7, 0, 2, 0, null);
          });
        }
      },
      nameTag: function (player) {
        if (!on) return null;
        if (lit(player.pos)) return { colour: '#fff1a8', sub: 'IN THE SPOTLIGHT' };
        var me = api.client.local.pos;
        // in the dark you know the guest at your elbow, nobody further
        if (flat(me, player.pos) > 12) return { hide: true };
        return null;
      }
    };
  });

  // ======================================================= the turbulence
  /* The LZ Aurelia: the seat-belt sign, and then the ship lurching -- the
     view thrown sideways with every lurch (the server shoves the body; this
     shakes the eye), the girders groaning, the lamps flickering. */
  WdTwists.register('turbulence', function (api) {
    var on = false, kick = null, flick = 0;
    return {
      text: { warn: 'ROUGH AIR AHEAD', warnSub: 'Fasten your seat belts -- and keep off the catwalks',
              on: 'TURBULENCE', onSub: 'The ship lurches -- hold on, and keep away from the rail',
              off: 'Smooth air again', colour: '#9fd8ff', chip: 'TURBULENCE',
              warnSound: 'wd_seatbelt', onSound: 'wd_creak', offSound: 'wd_seatbelt' },
      reset: function () { on = false; kick = null; },
      start: function () { on = true; },
      end: function () { on = false; },
      message: function (msg) {
        if (msg.what !== 'lurch') return;
        kick = { at: api.now(), x: msg.x || 0, z: msg.z || 0, p: msg.p || 1 };
        api.play('wd_creak', null, 0.7);
        api.play('wd_gust', null, 0.6 * (msg.p || 1));
      },
      step: function (dt, time) {
        if (!on) return null;
        flick = Math.sin(time * 23) * Math.sin(time * 7.7) > 0.55 ? 0.35 : 0.08;
        return { dark: flick };
      },
      jolt: function () {
        if (!kick) return null;
        var k = api.now() - kick.at;
        if (k > 1.2) { kick = null; return null; }
        var swing = Math.exp(-3.2 * k) * Math.sin(k * 11) * kick.p;
        return [kick.x * swing * 1.2, Math.abs(swing) * -0.4, kick.z * swing * 1.2, (kick.z - kick.x) * swing * 0.05];
      }
    };
  });

  if (GA && GA.register) {
    GA.register('wd_seatbelt', function (vol) {
      // the cabin chime: two notes, and the captain clearing his throat
      this.tone({ type: 'sine', freq: 880, dur: 0.5, gain: 0.08 * vol });
      this.later(320, function () { this.tone({ type: 'sine', freq: 660, dur: 0.7, gain: 0.08 * vol }); });
    });
    GA.register('wd_creak', function (vol) {
      // girders groaning under the strain
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 52, dur: 0.9, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 320, freqEnd: 180, dur: 0.7, gain: 0.08 * vol });
      this.later(240, function () { this.tone({ type: 'square', freq: 95, freqEnd: 80, dur: 0.3, gain: 0.03 * vol }); });
    });
    GA.register('wd_gust', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 300, dur: 1.2, gain: 0.18 * vol });
    });
    GA.register('wd_tuning', function (vol) {
      // the orchestra tuning to the oboe's A, then a hush
      [440, 442, 438, 220, 660, 330].forEach(function (f, i) {
        this.later(i * 90, function () {
          this.tone({ type: i % 2 ? 'sawtooth' : 'triangle', freq: f, freqEnd: f * 1.003, dur: 1.6,
                      gain: 0.035 * vol });
        });
      }, this);
    });
    GA.register('wd_spot', function (vol) {
      // the follow spot's shutter thrown open: a clunk and the arc's hum
      this.noise({ filter: 'lowpass', freq: 700, freqEnd: 160, dur: 0.12, gain: 0.35 * vol });
      this.tone({ type: 'square', freq: 110, dur: 0.6, gain: 0.03 * vol });
      this.later(180, function () {
        [392, 494, 587, 784].forEach(function (f, i) {
          this.later(i * 70, function () { this.tone({ type: 'triangle', freq: f, dur: 0.9, gain: 0.05 * vol }); });
        }, this);
      });
    });
    GA.register('wd_applause', function (vol) {
      for (var i = 0; i < 10; i++) {
        this.later(i * 120, function () {
          this.noise({ filter: 'bandpass', freq: 2200 + Math.random() * 1200, dur: 0.5, gain: 0.05 * vol });
        });
      }
    });
  }
})(window);
