/* Whodunit's twists that are more than the lights going out -- the client's
   half of each (the rules are in app/game/worlds/whodunit.py, ``_tw_<kind>_*``).
   These are the first places'; a newer place's is in its own script, with the
   rest of it (WdTwists.place, in whodunit.js).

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

  // ============================================================ the quake
  /* Thalassa Deep: the seismograph jumps, the alarm whoops, and the station
     lurches (the server's shoves, the same as the airship's rough air);
     the lights flicker, red; the hull groans. */
  /* Dar Zellij: the chergui.  The medina goes the colour of the desert and
     nobody sees past arm's length; in the open the gusts shove (the server
     says which way: ``lurch``), and sand streams past the eye. */
  WdTwists.register('sandstorm', function (api) {
    var on = false, kick = null, wind = [1, 0];
    var grains = [];
    for (var i = 0; i < 70; i++) grains.push([Math.random(), Math.random(), Math.random(), Math.random()]);
    return {
      text: { warn: 'THE CHERGUI IS RISING', warnSub: 'A wall of sand is coming in off the desert -- get indoors',
              on: 'SANDSTORM', onSub: 'Nobody can see who is who -- and out in the open the wind takes you',
              off: 'The wind drops', colour: '#e8b870', chip: 'SANDSTORM',
              warnSound: 'wd_sand_warn', onSound: 'wd_sand_gust', offSound: 'wd_sand_calm' },
      reset: function () { on = false; kick = null; },
      start: function () { on = true; },
      end: function () { on = false; },
      message: function (msg) {
        if (msg.what !== 'lurch') return;
        kick = { at: api.now(), x: msg.x || 0, z: msg.z || 0, p: msg.p || 1 };
        wind = [msg.x || 1, msg.z || 0];
        api.play('wd_sand_gust', null, 0.4 * (msg.p || 1));
      },
      step: function (dt, time) {
        if (!on) return null;
        return { fog: 1, fogColor: [0.74, 0.56, 0.36], fogFar: 30, dark: 0.3,
                 veil: 'radial-gradient(ellipse at center, rgba(210,160,100,0.08) 15%, rgba(160,100,45,0.75) 100%)',
                 veilAlpha: 0.85 + 0.1 * Math.sin(time * 3) };
      },
      draw: function (renderer, dt, time) {
        if (!on) return;
        var eye = api.eye();
        if (!eye) return;
        var sand = api.rgb('#e8c08a');
        grains.forEach(function (g) {
          var u = (g[0] + time * (0.5 + g[3] * 0.6)) % 1;
          var along = (u - 0.5) * 30, side = (g[1] - 0.5) * 24, up = (g[2] - 0.3) * 10;
          var x = eye[0] + wind[0] * along - wind[1] * side, z = eye[2] + wind[1] * along + wind[0] * side;
          renderer.pushRaw('box', x, eye[1] + up, z, 0, Math.atan2(wind[0], wind[1]), 0, 0.08, 0.08, 1.6, sand, 0.55, 0, 0, 0, null);
        });
      },
      jolt: function () {
        if (!kick) return null;
        var k = api.now() - kick.at;
        if (k > 0.9) { kick = null; return null; }
        var swing = Math.exp(-4 * k) * Math.sin(k * 11) * kick.p * 0.6;
        return [kick.x * swing, 0, kick.z * swing, (kick.z - kick.x) * swing * 0.03];
      }
    };
  });

  WdTwists.register('quake', function (api) {
    var on = false, kick = null, flick = 0;
    return {
      text: { warn: 'SEAQUAKE WARNING', warnSub: 'The seismograph is jumping -- get inside the station',
              on: 'SEAQUAKE', onSub: 'The station shakes -- out on the seabed the current takes you',
              off: 'The sea is calm again', colour: '#6ad8ff', chip: 'SEAQUAKE',
              warnSound: 'wd_sonar_alarm', onSound: 'wd_quake_rumble', offSound: 'wd_sonar_ping' },
      reset: function () { on = false; kick = null; },
      start: function () { on = true; },
      end: function () { on = false; },
      message: function (msg) {
        if (msg.what !== 'lurch') return;
        kick = { at: api.now(), x: msg.x || 0, z: msg.z || 0, p: msg.p || 1 };
        api.play('wd_quake_rumble', null, 0.5 * (msg.p || 1));
        api.play('wd_creak', null, 0.6);
      },
      step: function (dt, time) {
        if (!on) return null;
        flick = Math.sin(time * 19) * Math.sin(time * 6.1) > 0.5 ? 0.45 : 0.15;
        return { dark: flick, veil: '#5a0a0a', veilAlpha: 0.08 + 0.08 * Math.max(0, Math.sin(time * 6)) };
      },
      jolt: function () {
        if (!kick) return null;
        var k = api.now() - kick.at;
        if (k > 1.2) { kick = null; return null; }
        var swing = Math.exp(-3.2 * k) * Math.sin(k * 13) * kick.p;
        return [kick.x * swing * 1.2, Math.abs(swing) * -0.5, kick.z * swing * 1.2, (kick.z - kick.x) * swing * 0.05];
      }
    };
  });

  // ============================================================ the raid
  /* The Blue Parrot: the lookout's whistle, the band stopping dead, the
     lights out and the coppers' flashlights coming through the rooms (the
     server moves them, ``ax.rb``); stand in one and you are collared, and
     then you are in the paddy wagon (``ax.rj``) till it is over. */
  WdTwists.register('raid', function (api) {
    var on = false, beams = [], shown = [], jail = {}, flash = 0;
    function lerp(a, b, k) { return a + (b - a) * k; }
    return {
      text: { warn: 'THE COPS!', warnSub: 'A whistle from the street -- hide the hooch, and yourself',
              on: 'RAID!', onSub: 'Keep out of the flashlights, or you go in the wagon',
              off: 'The coast is clear', colour: '#ffd86a', chip: 'RAID',
              warnSound: 'wd_whistle', onSound: 'wd_klaxon', offSound: 'wd_whistle' },
      reset: function () { on = false; beams = []; shown = []; jail = {}; },
      start: function () { on = true; },
      end: function () { on = false; beams = []; shown = []; jail = {}; },
      snapshot: function (ax) {
        beams = (ax && ax.rb) || [];
        jail = {};
        ((ax && ax.rj) || []).forEach(function (id) { jail[String(id)] = true; });
      },
      message: function (msg) {
        if (msg.what === 'collar') {
          flash = api.now();
          api.play('wd_cuffs', api.playerPos(msg.id), 1.0);
          if (String(msg.id) === String(api.client.myId)) {
            api.arena.banner('COLLARED!', 'Hands where I can see them -- you are going in the wagon', 'red', 3000);
          }
        } else if (msg.what === 'wagon') {
          api.arena.banner('IN THE PADDY WAGON', 'Sit tight till the raid is over', 'area', 3000);
        } else if (msg.what === 'seen') {
          api.arena.banner('CAUGHT IN THE FLASHLIGHT', 'Everybody saw it' + (msg.where ? ' -- ' + api.esc(msg.where) : ''),
                           'red', 3600);
          api.play('wd_scream', null, 1);
        }
      },
      step: function (dt) {
        if (!on) return null;
        // the beams ease after the server's
        while (shown.length < beams.length) shown.push(beams[shown.length].slice());
        shown.length = beams.length;
        for (var i = 0; i < beams.length; i++) {
          var k = Math.min(1, dt * 8);
          shown[i][0] = lerp(shown[i][0], beams[i][0], k);
          shown[i][1] = beams[i][1];
          shown[i][2] = lerp(shown[i][2], beams[i][2], k);
        }
        return { dark: 0.85, veil: '#06060c', veilAlpha: 0.25 };
      },
      draw: function (renderer, dt, time) {
        if (!on) return;
        var light = api.rgb('#fff1b8');
        var W = global.WdRig, R = global.Rigs;
        var pen = W && R ? new R.Pen(renderer) : null;
        if (pen) { pen.near = true; pen.eye = null; }
        shown.forEach(function (b, i) {
          // the pool on the floor, and the copper going round it with his
          // flashlight on it: one of the map's mannequins in his peaked cap,
          // walking his circle (his stride matched to it), his torso turned
          // in and his arm pointing the light down at the pool
          renderer.pushRaw('cyl', b[0], b[1] + 0.07, b[2], 0, 0, 0, 12, 0.05, 12, light, 0.4, 0, 2, 0, null);
          var ang = time * 0.7 + i * 2.1;
          var hx = b[0] + Math.cos(ang) * 4.2, hz = b[2] + Math.sin(ang) * 4.2;
          var heading = Math.atan2(-Math.sin(ang), Math.cos(ang));
          var src = [hx, b[1] + 4.0, hz];
          if (pen) {
            var o = W.mix(W.pose('walk', ang * 4.2 / 1.9 * Math.PI, 0.5), W.ROLES.copper, {
              t: time, twist: -0.45, turn: -0.5, nod: 0.35, aimR: [-4.0, -1.7, 0.9] });
            var fr = W.person(pen, R.frame([hx, b[1], hz], heading, 1), o);
            if (fr) {
              var A = fr.arm.r;
              pen.part(A, 'cyl', [0, -2.0, 0], [0.34, 0.9, 0.34], '#2a2a2e', { m: 'metal' });
              pen.part(A, 'cyl', [0, -2.48, 0], [0.46, 0.12, 0.46], '#fff4c8', { m: 'neon' });
              src = R.point(A, [0, -2.5, 0]);
            }
          }
          var dx = b[0] - src[0], dz = b[2] - src[2], dy = b[1] - src[1];
          var len = Math.sqrt(dx * dx + dy * dy + dz * dz);
          var face = Math.atan2(dx, dz);
          var pitch = Math.atan2(Math.sqrt(dx * dx + dz * dz), dy);
          for (var s = 0; s < 5; s++) {
            var u = (s + 0.5) / 5;
            var w = 0.6 + u * 9.0;
            renderer.pushRaw('cyl', src[0] + dx * u, src[1] + dy * u, src[2] + dz * u, pitch, face, 0,
                             w, len / 5, w, light, 0.06, 0, 2, 0, null);
          }
        });
      },
      nameTag: function (player) {
        if (!on || !player) return null;
        if (jail[String(player.id)]) return { colour: '#ffd86a', sub: 'NICKED' };
        return null;
      }
    };
  });

  /* The statues' hour (Villa Luminosa): the tower bell tolls, the lights
     go out, and whoever moves glows for everybody to see -- their name over
     their head -- while the still are just more marble in the dark. */
  WdTwists.register('statues', function (api) {
    var on = false, shown = {};
    return {
      text: { warn: 'THE BELL', warnSub: "The statues' hour is coming -- when it tolls, stand still",
              on: 'STATUES!', onSub: 'Freeze. Whoever moves is seen by everybody',
              off: 'The hour is over', colour: '#e8e4dc', chip: 'STATUES',
              warnSound: 'wd_bell_toll', onSound: 'wd_bell_toll', offSound: 'wd_marble' },
      reset: function () { on = false; shown = {}; },
      start: function () { on = true; },
      end: function () { on = false; shown = {}; },
      snapshot: function (ax) {
        shown = {};
        ((ax && ax.sv) || []).forEach(function (id) { shown[String(id)] = true; });
      },
      message: function (msg) {
        if (msg.what === 'moved') {
          shown[String(msg.id)] = true;
          if (String(msg.id) === String(api.client.myId)) {
            api.arena.banner('YOU MOVED', 'Everybody saw that -- be a statue', 'red', 1500);
            api.play('wd_marble', null, 0.6);
          }
        } else if (msg.what === 'seen') {
          api.arena.banner('SEEN ON THE MOVE', "A murder in the statues' hour" + (msg.where ? ' -- ' + api.esc(msg.where) : ''),
                           'red', 3600);
          api.play('wd_scream', null, 1);
        }
      },
      step: function (dt) {
        if (!on) return null;
        return { dark: 0.8, veil: '#0a0e1a', veilAlpha: 0.3 };
      },
      draw: function (renderer, dt, time) {
        if (!on) return;
        var glow = api.rgb('#ffe8a8');
        Object.keys(shown).forEach(function (id, i) {
          var p = api.playerPos(id);
          if (!p) return;
          var pulse = 0.22 + 0.12 * Math.sin(time * 8 + i);
          renderer.pushRaw('cyl', p[0], p[1] + 3.0, p[2], 0, 0, 0, 3.4, 6.4, 3.4, glow, pulse, 0, 2, 0, null);
          renderer.pushRaw('cyl', p[0], p[1] + 0.06, p[2], 0, 0, 0, 5.0, 0.05, 5.0, glow, 0.35, 0, 2, 0, null);
        });
      },
      nameTag: function (player) {
        if (!on || !player) return null;
        if (shown[String(player.id)]) return { colour: '#ffe8a8', sub: 'MOVED' };
        return { hide: true };
      }
    };
  });

  if (GA && GA.register) {
    GA.register('wd_bell_toll', function (vol) {
      // the tower bell: a deep strike, its hum, its overtones dying away
      [0, 1700].forEach(function (d) {
        this.later(d, function () {
          this.tone({ type: 'sine', freq: 196, dur: 2.6, gain: 0.11 * vol });
          this.tone({ type: 'sine', freq: 392 * 1.19, dur: 1.8, gain: 0.04 * vol });
          this.tone({ type: 'sine', freq: 587, dur: 1.2, gain: 0.03 * vol });
          this.noise({ filter: 'bandpass', freq: 1200, dur: 0.06, gain: 0.08 * vol });
        });
      }, this);
    });
    GA.register('wd_marble', function (vol) {
      // stone grinding on stone
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 220, dur: 0.8, gain: 0.16 * vol });
      this.tone({ type: 'sawtooth', freq: 60, freqEnd: 48, dur: 0.7, gain: 0.03 * vol });
    });
    GA.register('wd_sand_warn', function (vol) {
      // the wind getting up: a rising moan, the shutters rattling
      this.noise({ filter: 'bandpass', freq: 300, freqEnd: 900, dur: 2.4, gain: 0.12 * vol });
      [600, 900, 1150].forEach(function (d) {
        this.later(d, function () { this.noise({ filter: 'highpass', freq: 1800, dur: 0.06, gain: 0.08 * vol }); });
      }, this);
    });
    GA.register('wd_sand_gust', function (vol) {
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 300, dur: 1.4, gain: 0.16 * vol });
      this.noise({ filter: 'highpass', freq: 3000, dur: 1.0, gain: 0.04 * vol });
    });
    GA.register('wd_sand_calm', function (vol) {
      this.noise({ filter: 'lowpass', freq: 400, freqEnd: 120, dur: 1.6, gain: 0.08 * vol });
    });
    GA.register('wd_sonar_alarm', function (vol) {
      // the station's alarm: a whoop, three times
      [0, 520, 1040].forEach(function (d) {
        this.later(d, function () { this.tone({ type: 'square', freq: 320, freqEnd: 760, dur: 0.42, gain: 0.04 * vol }); });
      }, this);
    });
    GA.register('wd_quake_rumble', function (vol) {
      this.noise({ filter: 'lowpass', freq: 160, freqEnd: 60, dur: 1.6, gain: 0.3 * vol });
      this.tone({ type: 'sawtooth', freq: 42, freqEnd: 30, dur: 1.4, gain: 0.06 * vol });
    });
    GA.register('wd_sonar_ping', function (vol) {
      this.tone({ type: 'sine', freq: 1240, freqEnd: 1180, dur: 0.9, gain: 0.05 * vol });
    });
    GA.register('wd_whistle', function (vol) {
      // the lookout's police whistle, trilling
      for (var i = 0; i < 6; i++) {
        this.later(i * 90, function () { this.tone({ type: 'square', freq: 2600, freqEnd: 2400, dur: 0.08, gain: 0.03 * vol }); });
      }
    });
    GA.register('wd_klaxon', function (vol) {
      // the wagon's klaxon: awooga
      this.tone({ type: 'sawtooth', freq: 220, freqEnd: 440, dur: 0.45, gain: 0.06 * vol });
      this.later(480, function () { this.tone({ type: 'sawtooth', freq: 220, freqEnd: 440, dur: 0.45, gain: 0.06 * vol }); });
    });
    GA.register('wd_cuffs', function (vol) {
      this.noise({ filter: 'highpass', freq: 3000, dur: 0.06, gain: 0.12 * vol });
      this.later(90, function () { this.noise({ filter: 'highpass', freq: 3600, dur: 0.05, gain: 0.1 * vol }); });
    });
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
