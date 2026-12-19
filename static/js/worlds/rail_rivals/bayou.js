/* Rail Rivals -- Bayou Fifolet (app/game/maps/events/rail_rivals/bayou.py).

   One script for the line, loaded with the game after the world's own and
   on the world page for its picture:

   * its sounds: the ferry's horn and its chain, the gators, the frogs,
     the fiddle and the accordion at the dance hall, the showboat's
     calliope, the airboats, an owl;
   * its twist as the Game View draws it (RailTwists.ferry, for the plugin
     in rail_rivals.js): the two chain ferries -- their barges, the rails on
     their decks, the chains from bank to bank, the capstans turning in the
     winch houses -- the rings that say what E does at each winch, and a
     beacon over your far winch while your cart is out on the water;
   * its moving scenery (rigs): Spanish moss stirring on every tree,
     fireflies, frogs on the lily pads, herons stalking the shallows, the
     gators, a man poling his pirogue down the bayou, the band on the
     dance hall's gallery and the dancers in the street, the crawfish boil,
     folk rocking on their porches, the showboat's paddle wheel, the light's
     beam, airboats on the marsh, the shrimper's nets, the crawfish farmer,
     the candles on the tombs, the neon -- and a rope swing, a glint under
     Lafitte's tree, and a light out in the east oaks that will not let you
     near it (le feu follet);
   * its arrival scene and its world-page picture. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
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
    GA.register('rr_bayou_horn', function (vol) {
      this.tone({ type: 'sawtooth', freq: 147, freqEnd: 145, dur: 1.4, gain: 0.07 * vol });
      this.tone({ type: 'square', freq: 220, freqEnd: 218, dur: 1.3, gain: 0.03 * vol });
    });
    GA.register('rr_bayou_chain', function (vol) {
      for (var i = 0; i < 4; i++) {
        this.later(i * 110, function () {
          this.noise({ filter: 'bandpass', freq: 2400, freqEnd: 1600, dur: 0.06, gain: 0.08 * vol });
          this.tone({ type: 'triangle', freq: 900, freqEnd: 700, dur: 0.05, gain: 0.03 * vol });
        });
      }
    });
    GA.register('rr_bayou_gator', function (vol) {
      // a bull gator's bellow, low and rumbling
      this.tone({ type: 'sawtooth', freq: 48, freqEnd: 40, dur: 1.2, gain: 0.12 * vol });
      this.noise({ filter: 'lowpass', freq: 220, dur: 1.1, gain: 0.08 * vol });
    });
    GA.register('rr_bayou_frog', function (vol) {
      this.tone({ type: 'square', freq: 180, freqEnd: 120, dur: 0.12, gain: 0.05 * vol });
      this.later(160, function () { this.tone({ type: 'square', freq: 170, freqEnd: 110, dur: 0.14, gain: 0.05 * vol }); });
    });
    GA.register('rr_bayou_fiddle', function (vol) {
      // a Cajun waltz turn on the fiddle, the accordion under it
      [392, 440, 494, 587, 494, 440, 392, 330].forEach(function (f, i) {
        this.later(i * 140, function () {
          this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 1.01, dur: 0.16, gain: 0.03 * vol });
        });
      }, this);
      this.tone({ type: 'square', freq: 196, dur: 1.1, gain: 0.02 * vol });
      this.tone({ type: 'square', freq: 247, dur: 1.1, gain: 0.015 * vol });
    });
    GA.register('rr_bayou_calliope', function (vol) {
      [523, 659, 784, 659, 523, 784].forEach(function (f, i) {
        this.later(i * 180, function () { this.tone({ type: 'sine', freq: f, dur: 0.2, gain: 0.04 * vol }); });
      }, this);
    });
    GA.register('rr_bayou_airboat', function (vol) {
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 76, dur: 1.4, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 400, dur: 1.4, gain: 0.04 * vol });
    });
    GA.register('rr_bayou_splash', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1200, freqEnd: 300, dur: 0.4, gain: 0.12 * vol });
    });
    GA.register('rr_bayou_owl', function (vol) {
      this.tone({ type: 'sine', freq: 392, freqEnd: 370, dur: 0.35, gain: 0.05 * vol });
      this.later(450, function () { this.tone({ type: 'sine', freq: 392, freqEnd: 360, dur: 0.6, gain: 0.05 * vol }); });
    });
    GA.register('rr_bayou_wisp', function (vol) {
      this.tone({ type: 'sine', freq: 880, freqEnd: 1320, dur: 0.8, gain: 0.03 * vol });
      this.tone({ type: 'sine', freq: 1108, freqEnd: 1661, dur: 0.8, gain: 0.02 * vol });
    });
  }

  // ========================================================= the twist
  /* The chain ferries, drawn from the race's state: each barge where its
     ferry is (riding exactly under the cart when the cart is aboard), its
     deck and its rails, the rope rails along its sides; the chain from the
     near winch's capstan through the barge's guides to the far one, the
     capstans turning as it moves; and where E does something, a ring --
     green where winding helps you, orange where it hurts them. */
  var Twists = global.RailTwists || (global.RailTwists = {});
  Twists.ferry = function (ctx) {
    var R = 4.6, PULL = 3.4, SLIP = 7.0, WATER = -0.9;
    var ferries = {}, stAt = 0, hornAt = -10, chainAt = -10;

    function now() { return performance.now() / 1000; }
    function load(map) {
      var extra = ((map && map.markers) || {}).extra || {};
      ferries = {};
      Object.keys(extra.ferry || {}).forEach(function (lane) {
        var f = extra.ferry[lane];
        ferries[lane] = { lane: lane, on: f.on, off: f.off, len: f.off - f.on, near: f.near, far: f.far,
                          landing: f.landing, name: f.name, deck: f.deck || 2.5, pos: 0, pull: 0, spin: 0, shown: 0 };
      });
    }
    function apply(tw) {
      var fs = tw.ferry || {};
      Object.keys(fs).forEach(function (lane) {
        var f = ferries[lane];
        if (!f) return;
        f.pos = fs[lane].pos; f.pull = fs[lane].pull || 0;
      });
      stAt = now();
    }
    function cartD(lane) {
      var d = ctx.shown(ctx.teamOfLane(lane));
      return d === undefined ? -1e9 : d;
    }
    function aboard(f) { var d = cartD(f.lane); return d >= f.on - 0.05 && d < f.off - 0.05; }
    /* Where the ferry's middle is, as a distance along its lane. */
    function centre(f) {
      if (aboard(f)) return clamp(cartD(f.lane), f.on, f.off);
      return f.on + clamp(f.pos + f.pull * PULL * Math.min(1.5, now() - stAt), 0, f.len);
    }

    function draw(renderer, time, dt) {
      var lanes = ctx.lanes(), p = ctx.client.local.pos, mine = ctx.myLane();
      Object.keys(ferries).forEach(function (lane) {
        var f = ferries[lane], path = lanes[lane];
        if (!path) return;
        var c = centre(f);
        var moved = c - f.shown;
        f.shown = c;
        f.spin += moved * 0.5;
        var a = path.at(c), x = a[0], z = a[1], yaw = a[2], y = f.deck;
        var fx = Math.sin(yaw), fz = Math.cos(yaw), rx = Math.cos(yaw), rz = -Math.sin(yaw);
        // the barge: hull, deck, the rails across it, rope rails each side
        renderer.pushRaw('box', x, (WATER - 1.2 + y - 0.3) / 2, z, 0, yaw, 0, 10, y - 0.3 - WATER + 1.2, SLIP * 2,
                         [0.36, 0.34, 0.3], 1, 1, 0, 0, null);
        renderer.pushRaw('box', x, y - 0.15, z, 0, yaw, 0, 9.6, 0.3, SLIP * 2 - 0.4, [0.52, 0.4, 0.28], 1, 1, 0, 0, null);
        for (var s = -1; s <= 1; s += 2) {
          renderer.pushRaw('box', x + rx * 1.6 * s, y + 0.2, z + rz * 1.6 * s, 0, yaw, 0, 0.36, 0.44, SLIP * 2 - 0.6,
                           [0.6, 0.6, 0.62], 1, 0, 1, 0, null);
          renderer.pushRaw('box', x + rx * 4.6 * s, y + 1.3, z + rz * 4.6 * s, 0, yaw, 0, 0.2, 0.2, SLIP * 2 - 1,
                           [0.82, 0.76, 0.6], 1, 0, 0, 0, null);
          for (var k = -2; k <= 2; k++) {
            renderer.pushRaw('box', x + rx * 4.6 * s + fx * k * 3.2, y + 0.7, z + rz * 4.6 * s + fz * k * 3.2, 0, yaw, 0,
                             0.24, 1.2, 0.24, [0.4, 0.3, 0.22], 1, 0, 0, 0, null);
          }
          // the chain guide on this side
          renderer.pushRaw('cyl', x + rx * 5.2 * s, y - 0.2, z + rz * 5.2 * s, Math.PI / 2, yaw, 0, 0.9, 1.4, 0.9,
                           [0.2, 0.2, 0.22], 1, 0, 1, 0, null);
        }
        // the lamp on its post at each end
        for (var e = -1; e <= 1; e += 2) {
          var lx = x + fx * (SLIP - 1) * e + rx * 4.0, lz = z + fz * (SLIP - 1) * e + rz * 4.0;
          renderer.pushRaw('box', lx, y + 1.5, lz, 0, yaw, 0, 0.2, 3.0, 0.2, [0.2, 0.2, 0.2], 1, 0, 1, 0, null);
          renderer.pushRaw('sph', lx, y + 3.2, lz, 0, 0, 0, 0.6, 0.6, 0.6, [1, 0.85, 0.5], 1, 0, 2, 1, null);
        }
        // the chain: from the near capstan down through the guide, on to the far one
        var side = z > 0 ? 1 : -1;
        var gx = x + rx * 5.2 * (rz * side > 0 ? 1 : -1), gz = z + rz * 5.2 * (rz * side > 0 ? 1 : -1);
        [f.near, f.far].forEach(function (w) {
          var mx = (w[0] + gx) / 2, mz = (w[2] + gz) / 2, my = Math.min(w[1] + 0.8, y - 0.2) - 1.2;
          renderer.pushRaw('box', (w[0] + mx) / 2, (w[1] + 0.8 + my) / 2, (w[2] + mz) / 2, 0,
                           Math.atan2(mx - w[0], mz - w[2]), 0, 0.25, 0.25, Math.hypot(mx - w[0], mz - w[2]) + 0.5,
                           [0.18, 0.18, 0.2], 1, 0, 1, 0, null);
          renderer.pushRaw('box', (mx + gx) / 2, (my + y - 0.2) / 2, (mz + gz) / 2, 0,
                           Math.atan2(gx - mx, gz - mz), 0, 0.25, 0.25, Math.hypot(gx - mx, gz - mz) + 0.5,
                           [0.18, 0.18, 0.2], 1, 0, 1, 0, null);
        });
        // the capstans in their winch houses, turning as the ferry moves
        [f.near, f.far].forEach(function (w, i) {
          var cy = w[1] + 0.8;
          renderer.pushRaw('cyl', w[0], cy + 1.4, w[2], 0, f.spin * (i ? 1 : -1), 0, 2.2, 1.2, 2.2, [0.5, 0.4, 0.3], 1, 0, 0, 0, null);
          for (var bar = 0; bar < 4; bar++) {
            var ba = f.spin * (i ? 1 : -1) + bar * Math.PI / 2;
            renderer.pushRaw('box', w[0] + Math.sin(ba) * 1.9, cy + 2.2, w[2] + Math.cos(ba) * 1.9, 0, ba, 0, 0.3, 0.3, 2.6,
                             [0.6, 0.46, 0.3], 1, 0, 0, 0, null);
          }
        });
        // what E does here, ringed
        ['near', 'far'].forEach(function (key) {
          var w = f[key];
          if (flat(p, w) > 70) return;
          if ((key === 'far' && f.pos >= f.len - 0.05) || (key === 'near' && f.pos <= 0.05)) return;
          var ours = lane === mine;
          var helps = ours ? (key === 'far' ? aboard(f) || cartD(lane) > f.on : true) : (key === 'near' ? aboard(f) : !aboard(f));
          var k2 = 0.5 + 0.5 * Math.sin(time * 4 + (key === 'far' ? 1 : 0));
          renderer.pushRaw('cyl', w[0], w[1] - 0.36, w[2], 0, 0, 0, R * 2, 0.06, R * 2,
                           helps ? (ours ? [0.4, 1, 0.5] : [1, 0.6, 0.2]) : [0.6, 0.6, 0.6], 0.14 + 0.12 * k2, 0, 2, 0.5, null);
        });
        if (lane === mine && aboard(f) && f.pos < f.len - 0.5) {
          var bob = Math.sin(time * 3) * 0.6, w2 = f.far;
          renderer.pushRaw('cone', w2[0], w2[1] + 11 + bob, w2[2], Math.PI, 0, 0, 2.2, 2.4, 2.2, [0.4, 1, 0.5], 0.85, 0, 2, 0.8, null);
          renderer.pushRaw('cyl', w2[0], w2[1] + 22, w2[2], 0, 0, 0, 0.8, 20, 0.8, [0.4, 1, 0.5], 0.22, 0, 2, 0.6, null);
        }
        if (Math.abs(moved) > 0.01 && flat(p, a.length ? [x, y, z] : p) < 90 && time - chainAt > 0.5) {
          chainAt = time;
          ctx.client.audio.play('rr_bayou_chain', { volume: 0.4 });
        }
      });
    }

    function here(p) {
      var mine = ctx.myLane();
      var lanes = Object.keys(ferries);
      for (var i = 0; i < lanes.length; i++) {
        var f = ferries[lanes[i]];
        var keys = ['near', 'far'];
        for (var j = 0; j < 2; j++) {
          var key = keys[j], w = f[key];
          if (flat(p, w) > R || Math.abs(p[1] - w[1]) > 4) continue;
          if ((key === 'far' && f.pos >= f.len - 0.05) || (key === 'near' && f.pos <= 0.05)) {
            return { k: 'x', text: 'The ferry is at this bank' };
          }
          var ours = f.lane === mine;
          if (ours && key === 'far') return { k: 'crank', text: 'Hold <b>E</b> to wind your ferry over to this bank' };
          if (ours) return { k: 'crank', text: 'Hold <b>E</b> to wind your ferry back to the slip' };
          if (key === 'near') return { k: 'crank', text: aboard(f) ? 'Hold <b>E</b> to wind their ferry back' :
                                       'Hold <b>E</b> to wind their ferry back to their slip (it helps them)' };
          return { k: 'crank', text: aboard(f) ? 'This winch hauls THEIR ferry over -- leave it' :
                   'Hold <b>E</b> to send their empty ferry off before their cart gets here' };
        }
      }
      return null;
    }

    function hud() {
      var parts = [];
      ['a', 'b'].forEach(function (lane) {
        var f = ferries[lane];
        if (!f) return;
        var who = ctx.esc(ctx.arena.teamName(ctx.teamOfLane(lane)));
        var d = cartD(lane), k = Math.round(100 * (centre(f) - f.on) / f.len);
        if (d >= f.off - 0.05) parts.push(who + ' across the bayou');
        else if (aboard(f)) parts.push(who + ' <b>on the ferry</b> (' + k + '% across)');
        else if (f.pos > 0.5) parts.push(who + ': ferry <b>away from the slip</b>');
        else parts.push(who + ': ferry at the slip');
      });
      return parts.join(' &bull; ');
    }

    function message(msg) {
      if (msg.k !== 'ferry') return false;
      var me = ctx.client.myTeam, mine = ctx.myLane(), f = ferries[msg.lane];
      if (!f) return true;
      if (msg.state === 'sent') {
        if (msg.lane === mine) ctx.say('ferry', 'FERRY CAST OFF!', 'bad', 'rr_brake',
                                       ctx.esc(msg.by || '') + ' sent our ferry away -- wind it back at the near winch');
        else if (msg.team === me) ctx.say('ferry', 'THEIR FERRY CAST OFF', 'go', null, 'Their cart will wait at the slip');
      } else if (msg.state === 'landed') {
        var t = now();
        if (t - hornAt > 3) { hornAt = t; ctx.client.audio.play('rr_bayou_horn', { volume: 0.7 }); }
        if (msg.lane === mine) ctx.say('ferry', 'ACROSS THE BAYOU', 'go', null, 'Push her off the far slip');
        else ctx.say('ferry', 'THEY ARE ACROSS THE BAYOU', 'bad');
      }
      return true;
    }

    return {
      load: load, apply: apply, draw: draw, here: here, hud: hud, message: message,
      held: function (reason) { return reason === 'ferry_away' ? 'FERRY AWAY' : (reason === 'ferry' ? 'ON THE FERRY' : ''); },
      labels: { crank: 'Winding the ferry' },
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
    /* Somebody in the pen's frame: one of the map's mannequins
       (static/js/game/mannequin.js), in whatever hat and kit ``o`` says and
       doing whatever its pose says.  Without that module there is nobody to
       draw, rather than somebody drawn wrong. */
    function person(pen, f, o) {
      var M = global.Mannequin;
      return M && o ? M.draw(pen, f, o) : null;
    }
    function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
    /* Ease a value toward ``want`` at ``rate`` a second (frame-rate free). */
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
    /* Where on the line from world point a to b a straight arm from the
       ``side`` shoulder (1 left, -1 right) of trunk T reaches: the point an
       aim at it puts the hand on (the one nearer b), in T's own coords. */
    function reachOn(T, side, a, b) {
      var B = global.Mannequin.body(), R = B.arm.size[1] - 0.12;
      var A = inFrame(T, a), C = inFrame(T, b), S = [side * B.arm.x, B.arm.y, 0];
      var d = [C[0] - A[0], C[1] - A[1], C[2] - A[2]], m = [A[0] - S[0], A[1] - S[1], A[2] - S[2]];
      var qa = d[0] * d[0] + d[1] * d[1] + d[2] * d[2], qb = 2 * (d[0] * m[0] + d[1] * m[1] + d[2] * m[2]);
      var qc = m[0] * m[0] + m[1] * m[1] + m[2] * m[2] - R * R, disc = qb * qb - 4 * qa * qc;
      var u = disc < 0 ? -qb / (2 * qa) : (-qb + Math.sqrt(disc)) / (2 * qa);
      u = clamp(u, 0, 1);
      return [A[0] + d[0] * u, A[1] + d[1] * u, A[2] + d[2] * u];
    }
    /* A rod through two world points, carried on past each end. */
    function through(pen, a, b, back, on, w, colour) {
      var d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(d[0], d[1], d[2]) || 1;
      pen.rod([a[0] - d[0] / l * back, a[1] - d[1] / l * back, a[2] - d[2] / l * back],
              [b[0] + d[0] / l * on, b[1] + d[1] / l * on, b[2] + d[2] / l * on], w, colour);
    }

    // ---- what the bayou's people carry and play
    var GEAR = {
      // a boiled crawfish, peeled at the table
      crawfish: function (pen, h) {
        pen.part(h, 'rbox', [0, 0.05, 0.32], [0.2, 0.18, 0.5], '#d8402a', { rx: 0.5 });
        pen.part(h, 'box', [0.1, 0.1, 0.6], [0.08, 0.06, 0.24], '#c8301e', { ry: 0.4 });
      },
      // a tall glass of iced tea with its slice of lemon
      tea: function (pen, h) {
        pen.part(h, 'cyl', [0, 0.2, 0.3], [0.38, 0.8, 0.38], '#e8f0f2', { m: 'glass', a: 0.5 });
        pen.part(h, 'cyl', [0, 0.12, 0.3], [0.32, 0.6, 0.32], '#a8541e', { a: 0.9 });
        pen.part(h, 'cyl', [0.16, 0.56, 0.3], [0.2, 0.04, 0.2], '#f2e23a', { rz: 1.2 });
      },
      // a palmetto fan, waved at the heat
      fan: function (pen, h, o) {
        var w = Math.sin((o.t || 0) * 9 + (o.seed || 0)) * 0.5;
        var g = child(h, [0, 0.05, 0.25], 0, w, 0);
        pen.part(g, 'cyl', [0, 0.35, 0], [0.06, 0.7, 0.06], '#a8844a');
        pen.part(g, 'cyl', [0, 1.0, 0], [1.0, 0.04, 0.9], '#c8b070', { rx: Math.PI / 2 });
      },
      // the triangle hanging from its loop of string, and its beater
      triangle: function (pen, h) {
        pen.part(h, 'box', [0, -0.12, 0.2], [0.03, 0.24, 0.03], '#e8e0d0');
        var v = [Rigs.point(h, [0, -0.24, 0.2]), Rigs.point(h, [-0.45, -1.02, 0.2]), Rigs.point(h, [0.45, -1.02, 0.2])];
        for (var k = 0; k < 3; k++) pen.rod(v[k], v[(k + 1) % 3], 0.06, '#d8d8d0', { m: 'metal' });
      },
      beater: function (pen, h) {
        pen.part(h, 'cyl', [0, 0.08, 0.45], [0.05, 0.8, 0.05], '#d8d8d0', { m: 'metal', rx: Math.PI / 2 - 0.2 });
      }
    };
    var STRAW = '#e8d8a0';

    // ---- Spanish moss: grey-green strands hanging from the limbs,
    // stirring in the air
    Rigs.register('bayou_moss', function (spec) {
      var strands = spec.strands || [];
      var cx = 0, cz = 0;
      strands.forEach(function (s) { cx += s[0]; cz += s[2]; });
      cx /= Math.max(1, strands.length); cz /= Math.max(1, strands.length);
      var R = 0;
      strands.forEach(function (s) { R = Math.max(R, Math.hypot(s[0] - cx, s[2] - cz)); });
      return {
        radius: R + 60, at: [cx, strands.length ? strands[0][1] : 0, cz],
        draw: function (pen, t) {
          strands.forEach(function (s, i) {
            var len = s[3] || 3;
            for (var k = 0; k < 3; k++) {
              var ox = (k - 1) * 0.7, sway = Math.sin(t * 0.9 + i * 1.7 + k) * 0.12;
              var f = child(frame([s[0] + ox, s[1], s[2] + (k % 2) * 0.5], i * 0.7), [0, 0, 0], sway, 0, sway * 0.6);
              pen.part(f, 'box', [0, -len * (0.4 + 0.15 * k) / 2, 0], [0.5, len * (0.4 + 0.15 * k), 0.12], k === 1 ? '#a8b496' : '#98a488',
                       { a: 0.92 });
            }
          });
        }
      };
    });

    // ---- fireflies: a cloud of green-gold sparks drifting and winking
    Rigs.register('bayou_fireflies', function (spec) {
      var n = spec.n || 40, R = spec.r || 30, seed = spec.seed || 0;
      return {
        radius: R + 80,
        draw: function (pen, t) {
          var c = spec.p;
          for (var i = 0; i < n; i++) {
            var a = hash(seed * 31 + i) * TAU, r = Math.sqrt(hash(seed * 17 + i * 3)) * R;
            var x = c[0] + Math.cos(a + t * 0.05 * (i % 3 - 1)) * r + Math.sin(t * 0.4 + i) * 2;
            var z = c[2] + Math.sin(a + t * 0.05 * (i % 3 - 1)) * r + Math.cos(t * 0.33 + i * 1.3) * 2;
            var y = c[1] + hash(seed + i * 7) * 6 + Math.sin(t * 0.7 + i) * 1.2;
            var blink = Math.sin(t * (1.3 + hash(i) * 1.6) + i * 2.3);
            if (blink < 0.35) continue;
            pen.part(frame([x, y, z], 0), 'sph', [0, 0, 0], [0.28, 0.28, 0.28], '#d8ff6a', { m: 'neon', a: (blink - 0.35) * 1.5 });
          }
        }
      };
    });

    // ---- frogs on the lily pads: croaking, and in with a plop if you
    // come close
    Rigs.register('bayou_frogs', function (spec, ctx) {
      var n = spec.n || 3, seed = spec.seed || 0, croakAt = -10, gone = -100;
      return {
        radius: 50,
        draw: function (pen, t) {
          var c = spec.p, nr = nearest(ctx, c);
          if (nr.d < 6 && t - gone > 20) { gone = t; if (ctx.sound) ctx.sound('rr_bayou_splash', c, 0.6); }
          if (t - gone < 20) return;
          for (var i = 0; i < n; i++) {
            var x = c[0] + (hash(seed * 7 + i) - 0.5) * 6, z = c[2] + (hash(seed * 11 + i) - 0.5) * 8;
            var f = frame([x, c[1] + 0.06, z], hash(i + seed) * TAU);
            pen.part(f, 'cyl', [0, 0, 0], [2.2, 0.06, 2.2], '#4a8a3a');
            var puff = Math.max(0, Math.sin(t * 3 + i * 2.1)) * 0.3;
            pen.part(f, 'box', [0, 0.35, 0], [0.8, 0.55, 1.0], '#5a7a2a');
            pen.part(f, 'box', [0, 0.3, 0.55], [0.5 + puff, 0.35 + puff, 0.3], '#c8c88a');
            pen.part(f, 'box', [0.25, 0.7, 0.3], [0.2, 0.2, 0.2], '#e8d84a');
            pen.part(f, 'box', [-0.25, 0.7, 0.3], [0.2, 0.2, 0.2], '#e8d84a');
          }
          if (t - croakAt > 2.6 && pen.eye && Math.hypot(pen.eye[0] - c[0], pen.eye[2] - c[2]) < 50) {
            croakAt = t;
            if (ctx.sound) ctx.sound('rr_bayou_frog', c, 0.6);
          }
        }
      };
    });

    // ---- a great blue heron stalking the shallows, striking now and
    // then, flapping off if you come too near
    Rigs.register('bayou_heron', function (spec, ctx) {
      var seed = spec.seed || 0, off = -100, base = spec.p;
      return {
        radius: 80,
        draw: function (pen, t) {
          var nr = nearest(ctx, base);
          if (nr.d < 12 && t - off > 25) off = t;
          var away = t - off, fly = away < 25, k = fly ? Math.min(1, away / 4) : 0;
          var x = base[0] + Math.sin(t * 0.05 + seed) * 4 + k * 30, z = base[2] + Math.cos(t * 0.04 + seed) * 3;
          var y = base[1] + k * k * 26;
          if (fly && away > 4 && away < 23) return;
          var yaw = fly ? Math.PI / 2 : Math.sin(t * 0.1 + seed) * 1.4;
          var f = frame([x, y, z], yaw);
          var strike = !fly && Math.sin(t * 0.7 + seed * 3) > 0.96;
          pen.part(f, 'box', [0, 4.2, 0], [1.0, 1.2, 2.2], '#7a8aa0');
          var neck = child(f, [0, 4.8, 0.9], strike ? -0.9 : -0.2, 0, 0);
          pen.part(neck, 'box', [0, 1.3, 0], [0.4, 2.6, 0.4], '#8a9ab0');
          pen.part(neck, 'box', [0, 2.7, 0.3], [0.5, 0.5, 0.8], '#e8e8e8');
          pen.part(neck, 'box', [0, 2.6, 1.1], [0.16, 0.16, 1.2], '#d8a83a');
          for (var s = -1; s <= 1; s += 2) {
            if (fly) {
              var wf = Math.sin(t * 7) * 0.7;
              pen.part(child(f, [s * 0.5, 4.6, 0], 0, 0, s * wf), 'box', [s * 2.2, 0, 0], [4.4, 0.12, 1.6], '#6a7a90');
            } else {
              pen.part(f, 'box', [s * 0.3, 1.8, 0], [0.14, 3.6, 0.14], '#5a5040');
            }
          }
        }
      };
    });

    // ---- the gators: snouts and eyes cruising the water, the odd
    // tail-sweep, a bellow; one turns toward you if you stand at the edge
    Rigs.register('bayou_gators', function (spec, ctx) {
      var n = spec.n || 2, seed = spec.seed || 0, W = (spec.w || 30) / 2, D = (spec.d || 40) / 2, bellowAt = -20;
      return {
        radius: Math.max(W, D) + 60,
        draw: function (pen, t) {
          var c = spec.p;
          for (var i = 0; i < n; i++) {
            var ph = t * 0.03 + seed * 1.3 + i * 2.7;
            var x = c[0] + Math.sin(ph) * W * 0.8, z = c[2] + Math.sin(ph * 0.7 + i) * D * 0.8;
            var yaw = Math.atan2(Math.cos(ph) * W, Math.cos(ph * 0.7 + i) * D * 0.7);
            var nr = nearest(ctx, [x, 0, z]);
            if (nr.p && nr.d < 14) yaw = Math.atan2(nr.p.pos[0] - x, nr.p.pos[2] - z);
            var dive = Math.sin(t * 0.11 + i * 3 + seed) > 0.85;
            var f = frame([x, c[1] - (dive ? 0.8 : 0.05), z], yaw);
            pen.part(f, 'box', [0, 0.1, 0], [1.8, 0.5, 5.0], '#3a4a2a');
            for (var r = -2; r <= 2; r++) pen.part(f, 'box', [0, 0.38, r * 0.9], [0.9, 0.14, 0.4], '#2e3a22');
            pen.part(f, 'box', [0, 0.16, 3.4], [1.1, 0.36, 2.0], '#3e4e2e');
            pen.part(f, 'box', [0.4, 0.42, 2.4], [0.3, 0.26, 0.3], '#d8c83a');
            pen.part(f, 'box', [-0.4, 0.42, 2.4], [0.3, 0.26, 0.3], '#d8c83a');
            var tail = child(f, [0, 0.1, -2.5], 0, Math.sin(t * 1.4 + i) * 0.35, 0);
            pen.part(tail, 'box', [0, 0, -2.0], [0.9, 0.36, 4.0], '#34442a');
          }
          if (t - bellowAt > 14 && pen.eye && Math.hypot(pen.eye[0] - c[0], pen.eye[2] - c[2]) < 80 && hash(Math.floor(t / 14) + seed) < 0.5) {
            bellowAt = t;
            if (ctx.sound) ctx.sound('rr_bayou_gator', c, 0.8);
          }
        }
      };
    });

    // ---- a man poling his pirogue down the bayou and back
    Rigs.register('bayou_pirogue', function (spec) {
      var half = spec.half || 200;
      return {
        radius: half + 80,
        draw: function (pen, t) {
          var c = spec.p, u = (t * 0.012) % 2, back = u > 1, k = back ? 2 - u : u;
          var z = c[2] - half + k * half * 2, x = c[0] + Math.sin(k * 9) * 6;
          var f = frame([x, c[1] + 0.1, z], back ? Math.PI : 0);
          pen.part(f, 'box', [0, 0.2, 0], [1.4, 0.6, 7.0], '#6a4a30');
          pen.part(f, 'wedge', [0, 0.2, 4.0], [1.4, 0.6, 1.0], '#6a4a30');
          var M = global.Mannequin;
          if (!M) return;
          // standing in the stern, poling on the right: the pole planted
          // behind and pushed on hand over hand with a lean into it, then
          // lifted and swung forward to plant again
          var s = (t * 0.42) % 1, push = s < 0.62 ? s / 0.62 : 0, rec = s < 0.62 ? 0 : (s - 0.62) / 0.38;
          var reach = s < 0.62 ? push : 1 - smooth(rec);
          var o = M.merge(M.idle(t, 7), {
            hat: 'akubra', hatColour: '#c8b070', band: '#5a4026', t: t, twist: -0.32, turn: 0.2,
            lean: 0.08 + Math.sin(push * Math.PI) * 0.22, rl: -0.12, ll: 0.12,
            aimL: mix([-0.6, 3.3, 0.9], [-0.35, 2.45, 0.9], reach),
            aimR: mix([-1.2, 1.9, 1.0], [-1.25, 0.95, -0.45], reach)
          });
          var fr = person(pen, child(f, [0, 0.5, -1.6], 0, 0, 0), o);
          if (fr) through(pen, fr.hand.l.p, fr.hand.r.p, 1.3, 6.6, 0.16, '#8a7a5a');
        }
      };
    });

    /* A fiddler, Cajun fashion: the fiddle held against the chest rather
       than under the chin, its neck up and out to the left along the
       straight left arm, resting on the hand; the bow in the right hand
       sawing across the strings by the bridge (the stroke runs along the
       circle a straight arm's hand can make, so the hand keeps to it). */
    function fiddler(pen, f, o, t, seed) {
      var saw = Math.sin(t * 8.5 + seed * 2.1);
      o.aimL = [1.72, 2.62, 1.6];
      o.aimR = [-0.2 + saw * 0.3, 1.6 + saw * 0.22, 1.4 - saw * 0.22];
      o.nod = (o.nod || 0) + 0.2; o.turn = (o.turn || 0) + 0.25; o.tilt = (o.tilt || 0) - 0.1;
      var fr = person(pen, f, o);
      if (!fr) return;
      var T = fr.trunk, tail = [0.22, 1.5, 0.78], hand = inFrame(T, fr.hand.l.p);
      var tip = [hand[0], hand[1] + 0.36, hand[2]];
      var v = [tip[0] - tail[0], tip[1] - tail[1], tip[2] - tail[2]], L = Math.hypot(v[0], v[1], v[2]);
      var G = child(T, tail, -Math.atan2(v[1], Math.hypot(v[0], v[2])), Math.atan2(v[0], v[2]), -0.9);
      var wood = '#a8582a';
      pen.part(G, 'cyl', [0, 0, 0.36], [0.86, 0.26, 0.72], wood);
      pen.part(G, 'cyl', [0, 0, 1.0], [0.7, 0.26, 0.62], wood);
      pen.part(G, 'box', [0, 0, 0.68], [0.46, 0.24, 0.5], wood);
      pen.part(G, 'box', [0, 0.14, 0.7], [0.34, 0.06, 0.06], '#e8d8b0');
      pen.part(G, 'box', [0, 0.12, (1.25 + L) / 2], [0.14, 0.12, L - 1.25], '#1e1a16');
      pen.part(G, 'sph', [0, 0.08, L + 0.08], [0.22, 0.24, 0.28], wood);
      var bridge = Rigs.point(G, [0, 0.18, 0.7]);
      through(pen, fr.hand.r.p, bridge, 0.2, 1.2, 0.05, '#5a3a22');
    }
    /* An accordion squeezed in and out between the two hands, held at the
       chest; each hand where a straight arm reaches at that width. */
    function accordion(pen, f, o, t, seed) {
      var B = global.Mannequin.body(), sh = B.arm.x, y = 1.12, dy = y - B.arm.y;
      var a = 0.58 + 0.34 * (0.5 + 0.5 * Math.sin(t * 2.6 + seed));
      var z = Math.sqrt(Math.max(0.2, 4.08 - (sh - a) * (sh - a) - dy * dy));
      o.aimL = [a, y, z]; o.aimR = [-a, y, z]; o.nod = (o.nod || 0) + 0.18;
      var fr = person(pen, f, o);
      if (!fr) return;
      var l = inFrame(fr.trunk, fr.hand.l.p), r = inFrame(fr.trunk, fr.hand.r.p);
      var w = l[0] - r[0] - 0.62, mid = [(l[0] + r[0]) / 2, (l[1] + r[1]) / 2 - 0.05, (l[2] + r[2]) / 2];
      var A = child(fr.trunk, mid, 0, 0, 0);
      for (var s = -1; s <= 1; s += 2) {
        pen.part(A, 'box', [s * (w / 2 + 0.15), 0, 0], [0.3, 1.2, 0.86], '#c8202a');
        pen.part(A, 'box', [s * (w / 2 + 0.15), 0.02, 0.44], [0.24, 0.9, 0.04], '#f2ece0');
      }
      var n = 7;
      for (var k = 0; k < n; k++) {
        pen.part(A, 'box', [-w / 2 + (k + 0.5) * w / n, 0, 0], [w / n + 0.01, 1.08 - (k % 2) * 0.1, 0.8 - (k % 2) * 0.08],
                 k % 2 ? '#1e1a1e' : '#e8dcc0');
      }
    }
    /* The triangle held up in the left hand, the beater rattling inside it. */
    function triangle(pen, f, o, t, seed) {
      var trem = Math.abs(Math.sin(t * 12 + seed));
      o.holdL = GEAR.triangle; o.hold = GEAR.beater;
      o.aimL = [0.55, 2.35, 1.8];
      o.aimR = [-0.15 + trem * 0.18, 1.45 + trem * 0.22, 1.85];
      o.nod = (o.nod || 0) + 0.1; o.turn = (o.turn || 0) + 0.15;
      person(pen, f, o);
    }

    // ---- the Cajun band on the dance hall's gallery, playing to the
    // dancers in the street: fiddle, accordion, triangle and guitar, each
    // nodding along, the whole band rocking on the beat
    var BAND = {
      fiddle: { hat: 'cowboy', hatColour: STRAW, band: '#7a2a1a', play: fiddler },
      accordion: { hat: 'boater', band: '#b8302a', play: accordion },
      triangle: { hat: 'cap', hatColour: '#2a5a8a', play: triangle },
      guitar: { hat: 'cowboy', hatColour: '#5a4030', kit: ['neckerchief'], play: null }
    };
    Rigs.register('bayou_band', function (spec, ctx) {
      var a = spec.p, b = spec.q || spec.p, tuneAt = -20;
      var spots = spec.spots || ['fiddle', 'accordion', 'triangle', 'guitar'].map(function (role, i) {
        var u = i / 3;
        return [a[0] + (b[0] - a[0]) * u, a[1], a[2] + (b[2] - a[2]) * u, 0, role];
      });
      var mid = [0, 0, 0];
      spots.forEach(function (s) { for (var i = 0; i < 3; i++) mid[i] += s[i] / spots.length; });
      return {
        radius: 90, at: mid,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M) return;
          var beat = Math.sin(t * 6.2);
          spots.forEach(function (s, i) {
            var look = BAND[s[4]] || BAND.guitar, k = 11 + i * 3;
            var o = M.merge(M.idle(t, k), look, { t: t, seed: k, play: look.play ? null : 'guitar',
                                                    bob: Math.max(0, beat) * 0.06, nod: beat * 0.05,
                                                    sway: Math.sin(t * 3.1 + i) * 0.04 });
            var f = frame([s[0], s[1], s[2]], s[3]);
            if (look.play) look.play(pen, f, o, t, k);
            else person(pen, f, o);
          });
          if (t - tuneAt > 6 && pen.eye && Math.hypot(pen.eye[0] - mid[0], pen.eye[2] - mid[2]) < 70) {
            tuneAt = t;
            if (ctx.sound) ctx.sound('rr_bayou_fiddle', mid, 0.7);
          }
        }
      };
    });

    // ---- the showboat's paddle wheel, turning slow and dripping
    Rigs.register('bayou_paddle', function (spec, ctx) {
      var R = spec.r || 5, W = spec.w || 12, playAt = -20;
      return {
        radius: 120,
        draw: function (pen, t) {
          var f = child(frame(spec.p, Math.PI / 2), [0, 0, 0], 0, 0, 0);
          var spin = t * 0.6;
          for (var k = 0; k < 10; k++) {
            var a = spin + k * TAU / 10;
            pen.part(child(f, [0, 0, 0], a, 0, 0), 'box', [0, R * 0.55, 0], [W, R * 0.9, 0.3], k % 2 ? '#c8302a' : '#a82420');
          }
          pen.part(f, 'cyl', [0, 0, 0], [1.2, W + 0.6, 1.2], '#2a2a2a', { rz: Math.PI / 2 });
          for (var s = -1; s <= 1; s += 2) pen.part(f, 'cyl', [s * W / 2, 0, 0], [R * 2.1, 0.3, R * 2.1], '#f2f0ea', { rz: Math.PI / 2 });
          if (t - playAt > 9 && pen.eye && Math.hypot(pen.eye[0] - spec.p[0], pen.eye[2] - spec.p[2]) < 120) {
            playAt = t;
            if (ctx.sound) ctx.sound('rr_bayou_calliope', spec.p, 0.5);
          }
        }
      };
    });

    // ---- the light's beam sweeping the lake
    Rigs.register('bayou_beam', function (spec) {
      return {
        radius: 600,
        draw: function (pen, t) {
          var a = t * 0.6, p = spec.p;
          var f = frame(p, a);
          pen.part(f, 'box', [0, 0, 30], [3, 3, 60], '#fff2c0', { m: 'neon', a: 0.12 });
          pen.part(f, 'box', [0, 0, 15], [1.6, 1.6, 30], '#fff2c0', { m: 'neon', a: 0.2 });
        }
      };
    });

    // ---- the rope swing on the old oak: a kid sat on the tyre with both
    // hands up the rope, pumping -- legs out and leaning back on the way
    // forward, tucked on the way back
    Rigs.register('bayou_swing', function (spec, ctx) {
      var L = spec.len || 6, KID = 0.78;
      return {
        radius: 50,
        draw: function (pen, t) {
          var a = Math.sin(t * 1.25) * 0.55, p = spec.p;
          var f = child(frame(p, 0.4), [0, 0, 0], a, 0, 0);
          pen.part(f, 'box', [0, -L / 2, 0], [0.12, L, 0.12], '#c8b890');
          pen.part(f, 'cyl', [0, -L, 0], [1.8, 0.5, 1.8], '#1a1a1a', { rx: Math.PI / 2 });
          var M = global.Mannequin;
          if (!M) return;
          // swinging toward the way the kid faces (the frame's -z), the
          // legs kick out and the body leans back on the rope
          var pump = Math.cos(t * 1.25);
          // sat on the tyre's top just behind the rope, so it runs up past
          // the chest between the knees
          var K = child(f, [0, -L + 0.9 - 0.5 * KID, 0.5 * KID], -0.06 - pump * 0.1, Math.PI, 0, KID);
          var o = { sit: 'chair', seat: 0.5, spread: 0.12, hat: 'cap', hatColour: '#d8302a', t: t,
                    lk: -0.25 - pump * 0.65, rk: -0.25 - pump * 0.65, nod: -0.1 - pump * 0.08 };
          var T = trunkOf(K, o);
          var lo = Rigs.point(f, [0, -L + 2.4, 0]), hi = Rigs.point(f, [0, -L + 5.2, 0]);
          o.aimL = reachOn(T, 1, lo, hi);
          o.aimR = reachOn(T, -1, lo, Rigs.point(f, [0, -L + 4.4, 0]));
          person(pen, K, o);
        }
      };
    });

    // ---- Lafitte's gold, glinting under his tree
    Rigs.register('bayou_treasure', function (spec, ctx) {
      var heard = -20;
      return {
        radius: 60,
        draw: function (pen, t) {
          var p = spec.p, g = Math.max(0, Math.sin(t * 1.3));
          for (var k = 0; k < 5; k++) {
            pen.part(frame([p[0] + (k - 2) * 0.4, p[1] + 0.1 + (k % 2) * 0.1, p[2] + (k % 3 - 1) * 0.3], k), 'cyl', [0, 0, 0],
                     [0.5, 0.12, 0.5], '#ffd24a', { m: 'metal' });
          }
          if (g > 0.9) {
            var s = (g - 0.9) * 10;
            pen.part(frame([p[0], p[1] + 0.8, p[2]], t), 'box', [0, 0, 0], [0.1, 1.8 * s, 0.1], '#ffffff', { m: 'neon' });
            pen.part(frame([p[0], p[1] + 0.8, p[2]], t), 'box', [0, 0, 0], [1.8 * s, 0.1, 0.1], '#ffffff', { m: 'neon' });
          }
          if (t - heard > 15 && pen.eye && Math.hypot(pen.eye[0] - p[0], pen.eye[2] - p[2]) < 10) {
            heard = t;
            if (ctx.sound) ctx.sound('rr_bayou_calliope', p, 0.4);
          }
        }
      };
    });

    // ---- the shrimp boat at its moorings, nets up and down on its arms
    Rigs.register('bayou_shrimper', function (spec) {
      return {
        radius: 90,
        draw: function (pen, t) {
          var p = spec.p, k = 0.5 + 0.5 * Math.sin(t * 0.15);
          for (var s = -1; s <= 1; s += 2) {
            var arm = child(frame([p[0], p[1] + 4.0, p[2]], 0), [0, 0, 0], 0, 0, s * (0.6 + k * 0.7));
            pen.part(arm, 'box', [0, 6, 0], [0.3, 12, 0.3], '#4a4a4a', { m: 'metal' });
            var tip = Rigs.point(arm, [0, 12, 0]);
            pen.rod(tip, [tip[0], tip[1] - 5 - k * 3, tip[2]], 0.08, '#2a2a2a');
            pen.part(frame([tip[0], tip[1] - 6 - k * 3, tip[2]], 0), 'box', [0, 0, 0], [3.0, 2.4, 1.4], '#6a8a7a', { a: 0.85 });
          }
          pen.part(frame([p[0] - 2, p[1] + 4.0, p[2]], 0), 'box', [0, 6, 0], [0.4, 12, 0.4], '#4a4a4a', { m: 'metal' });
        }
      };
    });

    // ---- airboats racing round the marsh
    Rigs.register('bayou_airboat', function (spec, ctx) {
      var R = spec.r || 30, seed = spec.seed || 0, heard = -10;
      return {
        radius: R + 120,
        draw: function (pen, t) {
          var a = t * (0.35 + seed * 0.05) + seed * 2;
          var x = spec.p[0] + Math.cos(a) * R * 1.4, z = spec.p[2] + Math.sin(a) * R * 0.5;
          var yaw = Math.atan2(-Math.sin(a) * R * 1.4, Math.cos(a) * R * 0.5);
          var f = frame([x, spec.p[1], z], yaw);
          pen.part(f, 'box', [0, 0.3, 0], [4.0, 0.6, 8.0], seed ? '#2a6a9a' : '#c8302a');
          pen.part(f, 'box', [0, 1.4, -0.5], [1.6, 1.6, 1.4], '#d8d8d8');
          pen.part(f, 'cyl', [0, 3.0, -2.6], [4.4, 0.3, 4.4], '#3a3a3a', { rx: Math.PI / 2, a: 0.5 });
          pen.part(child(f, [0, 3.0, -2.5], 0, 0, t * 40), 'box', [0, 0, 0], [4.0, 0.3, 0.1], '#1a1a1a');
          // the driver up on the high seat in front of the fan, his feet on
          // the rest, the left hand on the rudder stick and the right on
          // his knee, watching the water ahead (and where the boat turns)
          pen.part(f, 'box', [0, 1.6, 0.95], [1.5, 0.12, 0.5], '#b8b8b8', { m: 'metal' });
          pen.part(f, 'box', [0, 1.1, 0.75], [0.14, 1.0, 0.14], '#b8b8b8', { m: 'metal' });
          var lean = Math.sin(t * 0.35 + seed) * 0.2;
          var stick = child(f, [1.25, 0.6, -0.05], -0.35 + lean * 0.8, 0, 0);
          pen.part(stick, 'cyl', [0, 1.3, 0], [0.1, 2.6, 0.1], '#2a2a2a', { m: 'metal' });
          pen.part(stick, 'sph', [0, 2.62, 0], [0.26, 0.26, 0.26], '#c8302a');
          var M = global.Mannequin;
          if (M) {
            var df = child(f, [0, 0.6, -0.3], 0, 0, 0);
            var o = { sit: 'chair', seat: 1.6, hat: 'cap', hatColour: seed ? '#c8302a' : '#3a5a3a', t: t,
                      kit: ['sunnies'], turn: 0.3 + lean * 0.6, nod: 0.05, twist: 0.06,
                      aimR: [-0.75, 0.45, 1.1] };
            o.aimL = inFrame(trunkOf(df, o), Rigs.point(stick, [0, 2.5, 0]));
            person(pen, df, o);
          }
          for (var k = 0; k < 6; k++) {
            var u = ((t * 2 + k / 6) % 1);
            pen.part(frame([x - Math.sin(yaw) * (4 + u * 10), spec.p[1] + 0.3, z - Math.cos(yaw) * (4 + u * 10)], 0), 'box', [0, 0, 0],
                     [2 + u * 2, 0.15, 2 + u * 2], '#d8e8f0', { a: 0.5 * (1 - u) });
          }
          if (t - heard > 1.5 && pen.eye && Math.hypot(pen.eye[0] - x, pen.eye[2] - z) < 110) {
            heard = t;
            if (ctx.sound) ctx.sound('rr_bayou_airboat', [x, 0, z], 0.5);
          }
        }
      };
    });

    // ---- the crawfish farmer working his traps from a little boat:
    // stooping over the side to the trap in the water, and up with it
    // dripping, tipping the catch into the boat
    Rigs.register('bayou_crawboat', function (spec) {
      var a = spec.p, b = spec.q || spec.p, len = Math.hypot(b[0] - a[0], b[2] - a[2]);
      return {
        radius: len / 2 + 40, at: [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2],
        draw: function (pen, t) {
          var u = (t * 0.02 + (spec.seed || 0) * 0.3) % 2, k = u > 1 ? 2 - u : u, back = u > 1;
          var p = [a[0] + (b[0] - a[0]) * k, a[1], a[2] + (b[2] - a[2]) * k];
          var f = frame(p, Math.atan2(b[0] - a[0], b[2] - a[2]) + (back ? Math.PI : 0));
          pen.part(f, 'box', [0, 0.2, 0], [2.4, 0.6, 5.0], '#8a8a8a', { m: 'metal' });
          var M = global.Mannequin;
          if (!M) return;
          var lift = Math.max(0, Math.sin(t * 1.5 + (spec.seed || 0)));
          var down = 1 - smooth(lift * 1.6);
          // a squat and a stoop over the side, arms straight down to the
          // trap; then up straight with it held out in front
          var kn = 0.6 * down;
          var o = { hat: 'cap', hatColour: '#2a5a8a', kit: [{ k: 'apron', c: '#e8c84a' }], t: t,
                    ll: -kn, rl: -kn, lk: kn * 2, rk: kn * 2, bob: -2.0 * (1 - Math.cos(kn)),
                    lean: 0.12 + down * 0.88, la: -1.25 + down * 2.15, ra: -1.25 + down * 2.15, lx: 0.16, rx: 0.16,
                    nod: 0.25 - down * 0.35 };
          var fr = person(pen, child(f, [0, 0.5, 0.6], 0, 0.9, 0), o);
          if (!fr) return;
          var hl = fr.hand.l.p, hr = fr.hand.r.p, mid = [(hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2, (hl[2] + hr[2]) / 2];
          var tf = frame([mid[0], mid[1] - 0.75, mid[2]], facing(p, mid));
          pen.part(tf, 'box', [0, 0, 0], [0.9, 1.2, 0.9], '#3a8a4a', { a: 0.8 });
          pen.part(tf, 'box', [0, 0.66, 0], [0.5, 0.12, 0.08], '#2a2a2a');
        }
      };
    });

    // ---- a candle on a tomb, flickering
    Rigs.register('bayou_candle', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = 0.7 + 0.3 * Math.sin(t * 13 + (spec.seed || 0) * 2) * Math.sin(t * 7.3);
          var p = spec.p;
          for (var k = -1; k <= 1; k += 2) {
            pen.part(frame([p[0] + k * 0.4, p[1] + 0.7, p[2]], 0), 'cyl', [0, 0, 0], [0.24, 0.6, 0.24], '#f2eee0');
            pen.part(frame([p[0] + k * 0.4, p[1] + 1.15, p[2]], 0), 'cone', [0, 0, 0], [0.22, 0.4 * f, 0.22], '#ffc84a', { m: 'neon' });
          }
          pen.part(frame([p[0], p[1] + 1.2, p[2]], 0), 'sph', [0, 0, 0], [2.4, 2.4, 2.4], '#ffb84a', { m: 'neon', a: 0.12 * f });
        }
      };
    });

    // ---- neon over a door: a glow that hums and stutters
    Rigs.register('bayou_neon', function (spec) {
      return {
        radius: 160,
        draw: function (pen, t) {
          var stutter = Math.sin(t * 23 + (spec.seed || 0)) > 0.97 ? 0.3 : 1;
          var p = spec.p;
          pen.part(frame(p, 0), 'box', [0, 0, 0], [spec.w + 1.2, spec.h + 1.0, 0.2], spec.colour || '#ff6ad8',
                   { m: 'neon', a: 0.22 * stutter });
        }
      };
    });

    // ---- a rocking chair on a porch, somebody in it: rocking back off
    // their feet and forward onto them, fanning themselves, dozing under a
    // hat, a glass of iced tea, a wave for whoever comes by
    var ROCKERS = [
      { act: 'fan', hat: 'sunhat', band: '#c8484a' },
      { act: 'doze', hat: 'cowboy', hatColour: STRAW, band: '#5a3a22' },
      { act: 'tea', hat: 'boater', band: '#2a5a3a' },
      { act: 'wave', hat: 'cap', hatColour: '#5a2a6a' },
      { act: 'tea', hat: 'cowboy', hatColour: '#6a5038' },
      { act: 'fan', hat: 'bandana', hatColour: '#2a5a8a' }
    ];
    Rigs.register('bayou_rocker', function (spec, ctx) {
      var seed = spec.seed || 0, look = ROCKERS[seed % ROCKERS.length], yaw = spec.yaw || 0, turned = 0, last = null;
      var wood = '#7a5a3a', dark = '#6a4a30';
      return {
        radius: 50,
        draw: function (pen, t) {
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1);
          last = t;
          // tipped back off the feet and down onto them again
          var rock = -0.13 * (0.5 + 0.5 * Math.sin(t * 1.6 + seed));
          var f = child(frame(spec.p, yaw), [0, 0, 0], rock, 0, 0);
          // the chair: the curved rockers, the seat, the slatted back
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 0.95, 0.14, 0.1], [0.18, 0.26, 2.9], dark);
            pen.part(f, 'box', [s * 0.95, 0.2, 1.55], [0.18, 0.2, 0.4], dark, { rx: -0.45 });
            pen.part(f, 'box', [s * 0.95, 0.2, -1.35], [0.18, 0.2, 0.4], dark, { rx: 0.45 });
            for (var e = -1; e <= 1; e += 2) pen.part(f, 'box', [s * 0.95, 0.32, e * 0.75], [0.16, 0.36, 0.16], wood);
            pen.part(f, 'box', [s * 0.95, 1.95, -1.0], [0.16, 3.0, 0.18], wood, { rx: -0.1 });
          }
          pen.part(f, 'box', [0, 0.4, 0], [2.1, 0.2, 1.9], wood);
          for (var k = 0; k < 3; k++) pen.part(f, 'box', [0, 1.4 + k * 0.85, -1.04 - k * 0.085], [1.74, 0.34, 0.12], wood, { rx: -0.1 });
          var M = global.Mannequin;
          if (!M) return;
          var n = nearest(ctx, spec.p), by = n.p && n.d < 22 ? n.p : null;
          turned = ease(turned, by ? clamp(wrap(facing(spec.p, by.pos) - yaw), -1.2, 1.2) : Math.sin(t * 0.2 + seed) * 0.3, 2, dt);
          var k2 = seed * 5 + 3;
          var o = M.merge(M.idle(t, k2), look, { sit: 'chair', seat: 0.5, t: t, seed: k2, turn: turned,
                                                  aimL: [0.55, 0.15, 0.95], aimR: [-0.55, 0.15, 0.95] });
          if (look.act === 'fan') {
            o.hold = GEAR.fan; o.aimR = [-0.9, 2.1, 1.3]; o.tip = -0.2;
          } else if (look.act === 'doze') {
            o.turn = 0; o.nod = 0.45 + Math.sin(t * 0.5) * 0.04; o.tilt = 0.15;
          } else if (look.act === 'tea') {
            var sp = M.sip(t, k2, -1);
            o.hold = GEAR.tea; o.aimR = sp.aimR; o.tip = sp.tip; o.nod = (o.nod || 0) + sp.nod;
          } else if (look.act === 'wave' && by && n.d < 16) {
            o = M.merge(o, M.wave(t, -1)); o.aimR = null;
          }
          person(pen, child(f, [0, 0, -0.3], 0, 0, 0), o);
        }
      };
    });

    // ---- le feu follet: a pale light drifting among the east oaks, that
    // slips away from anybody who goes after it
    Rigs.register('bayou_feufollet', function (spec, ctx) {
      var x = spec.p[0], z = spec.p[2], g = spec.ground, heard = -20;
      return {
        radius: 200,
        update: function (dt, t) {
          var tx = spec.p[0] + Math.sin(t * 0.13) * 18, tz = spec.p[2] + Math.sin(t * 0.09) * 14;
          var nr = nearest(ctx, [x, 0, z]);
          if (nr.p && nr.d < 16) {
            var ax = x - nr.p.pos[0], az = z - nr.p.pos[2], l = Math.hypot(ax, az) || 1;
            tx = x + ax / l * 20; tz = z + az / l * 20;
            if (t - heard > 8) { heard = t; if (ctx.sound) ctx.sound('rr_bayou_wisp', [x, 0, z], 0.7); }
          }
          tx = clamp(tx, spec.p[0] - 30, spec.p[0] + 30); tz = clamp(tz, spec.p[2] - 28, spec.p[2] + 28);
          x += (tx - x) * Math.min(1, dt * 0.8); z += (tz - z) * Math.min(1, dt * 0.8);
        },
        draw: function (pen, t) {
          var y = groundAt(g, x, z, spec.p[1] - 3) + 3 + Math.sin(t * 1.7) * 0.8;
          var k = 0.7 + 0.3 * Math.sin(t * 5);
          pen.part(frame([x, y, z], 0), 'sph', [0, 0, 0], [0.9, 0.9, 0.9], '#c8f0ff', { m: 'neon' });
          pen.part(frame([x, y, z], 0), 'sph', [0, 0, 0], [3.6, 3.6, 3.6], '#8ad8ff', { m: 'neon', a: 0.2 * k });
        }
      };
    });

    // ---- the moon's path across Lake Fifolet
    Rigs.register('bayou_moonlight', function (spec) {
      var lake = spec.lake || null;
      return {
        radius: 100000,
        draw: function (pen, t) {
          if (!lake) return;
          var y = spec.water === undefined ? -0.9 : spec.water;
          for (var k = 0; k < 14; k++) {
            var x = lake[0] + 4 + k * (lake[1] - lake[0] - 8) / 13;
            var w = 2 + Math.sin(t * 1.3 + k * 1.7) * 1.4;
            pen.part(frame([x, y + 0.03, (lake[2] + lake[3]) / 2 - 6 + Math.sin(t * 0.7 + k) * 2], 0), 'box', [0, 0, 0],
                     [w, 0.04, 1.0 + (k % 3) * 0.4], '#fff6d8', { m: 'neon', a: 0.35 });
          }
        }
      };
    });

    // ---- the folk: couples two-stepping in the street in front of the
    // band, crawfish eaters at the long tables, a fiddler in the gazebo
    var COUPLES = [
      [{ hat: 'cowboy', hatColour: STRAW, band: '#7a2a1a' }, { hat: 'sunhat', band: '#c8302a' }],
      [{ hat: 'cap', hatColour: '#5a2a6a', backwards: true }, { kit: [{ k: 'scarf', c: '#e8a030' }] }],
      [{ hat: 'cowboy', hatColour: '#3a2a1e' }, { hat: 'bandana', hatColour: '#c8302a' }],
      [{ hat: 'boater', band: '#2a3a6a' }, { hat: 'sunhat', hatColour: '#f2ece0', band: '#3a7a4a' }]
    ];
    var EATERS = [
      { act: 'peel', hat: 'cap', hatColour: '#5a2a8a', band: '#f2c42a' },
      { act: 'talk', hat: 'cowboy', hatColour: STRAW },
      { act: 'peel', hat: 'bucket', hatColour: '#e8dcc0' },
      { act: 'drink', hat: 'cap', hatColour: '#c8302a' },
      { act: 'peel', hat: 'visor', hatColour: '#2a5a8a', kit: ['sunnies'] },
      { act: 'drink', hat: 'bandana', hatColour: '#2a5a3a' },
      { act: 'talk', hat: 'cap', hatColour: '#f2c42a', band: '#5a2a8a' }
    ];
    Rigs.register('bayou_folk', function (spec, ctx) {
      var a = spec.p, b = spec.q || spec.p, role = spec.role || 'dancers', seed = spec.seed || 0;
      function at(f) { return [a[0] + (b[0] - a[0]) * f, a[1], a[2] + (b[2] - a[2]) * f]; }

      // two-steppers: each couple face to face holding both hands low
      // between them, stepping to the beat and turning together
      function dancers(pen, t, M) {
        for (var c = 0; c < 4; c++) {
          var mid = at(0.15 + c * 0.23), spin = t * 0.9 + c * 1.7, dir = [Math.sin(spin), Math.cos(spin)];
          var beat = t * 4.4 + c * 0.7, bob = Math.abs(Math.sin(beat)) * 0.08;
          var swing = Math.sin(t * 2.2 + c) * 0.25;
          for (var s = 0; s < 2; s++) {
            var sg = s ? 1 : -1, k = seed * 7 + c * 2 + s;
            var p = [mid[0] + dir[0] * 1.3 * sg, mid[1], mid[2] + dir[1] * 1.3 * sg];
            var o = M.merge(M.walk(beat + s * Math.PI, 0.2), COUPLES[c][s], { t: t, seed: k });
            o.bob = (o.bob || 0) + bob;
            // the joined hands swing from side to side between them
            var sw = s ? -swing : swing;
            o.aimL = [0.62 + sw, 0.62 + sw * 0.4, 1.3]; o.aimR = [-0.62 + sw, 0.62 - sw * 0.4, 1.3];
            o.turn = (s ? -0.1 : 0.1) + Math.sin(t * 0.7 + c + s) * 0.2; o.nod = 0.08;
            person(pen, frame(p, spin + (s ? Math.PI : 0)), o);
          }
        }
      }

      // the eaters on the bench along one side of a table heaped with
      // crawfish: peeling, eating, a can now and then, a yarn
      function eaters(pen, t, M) {
        var face = seed % 2 ? 0 : Math.PI, seat = 1.025;
        for (var i = 0; i < 5; i++) {
          var q = at(i / 4), look = EATERS[(i + seed * 3) % EATERS.length], k = seed * 11 + i;
          var back = -0.35;
          var f = frame([q[0] + Math.sin(face) * back, q[1], q[2] + Math.cos(face) * back], face);
          var o = M.merge(M.idle(t, k), look, { sit: 'chair', seat: seat, lean: 0.24, t: t, seed: k });
          var twistHands = Math.sin(t * 3.1 + i) * 0.12;
          o.aimL = [0.34 + twistHands, 0.5, 1.75]; o.aimR = [-0.34 + twistHands, 0.5, 1.75];
          o.hold = GEAR.crawfish; o.holdL = GEAR.crawfish;
          o.nod = 0.3 + Math.sin(t * 1.7 + i) * 0.05;
          if (look.act === 'peel') {
            var sp = M.sip(t * 1.4, k, -1);
            if (sp.tip > 0.3) { o.aimR = sp.aimR; o.nod = 0.1 + sp.nod; }
          } else if (look.act === 'drink') {
            var dr = M.sip(t, k, -1);
            o.hold = 'stubby'; o.aimR = dr.aimR; o.tip = dr.tip; o.nod = 0.15 + dr.nod;
          } else {
            var tk = M.talk(t, k, -1);
            o.aimR = null; o.ra = tk.ra - 0.5; o.rx = tk.rx; o.hold = null;
            o.nod = 0.05 + tk.nod; o.turn = Math.sin(t * 0.4 + i) * 0.6;
          }
          person(pen, f, o);
        }
      }

      // the fiddler in the gazebo, playing to the square and turning to
      // whoever comes up the steps, his foot going
      var look = 0, last = null;
      function fiddle(pen, t, M) {
        var dt = last === null ? 0 : clamp(t - last, 0, 0.1);
        last = t;
        var c = at(0.5), base = spec.face === undefined ? Math.PI / 2 : spec.face;
        var n = nearest(ctx, c);
        look = ease(look, n.p && n.d < 20 ? clamp(wrap(facing(c, n.p.pos) - base), -1.3, 1.3) : Math.sin(t * 0.3) * 0.5, 1.5, dt);
        var tap = Math.max(0, Math.sin(t * 6.2));
        var o = M.merge(M.idle(t, 5), { hat: 'cowboy', hatColour: '#6a5038', band: '#2a1a10', kit: ['neckerchief'],
                                         t: t, rl: -tap * 0.12, sway: Math.sin(t * 3.1) * 0.05 });
        fiddler(pen, frame(c, base + look), o, t, 3);
      }

      return {
        radius: 80, at: at(0.5),
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M) return;
          if (role === 'dancers') dancers(pen, t, M);
          else if (role === 'eaters') eaters(pen, t, M);
          else fiddle(pen, t, M);
        }
      };
    });
  }

  // ===================================================== arrival scene
  /* Blue hour on the bayou.  The moon swells up out of the cypress, the
     sky goes from rose to deep blue, the moss hangs black against it;
     fireflies come out over the water; the ferry inches across with the
     cart on it, its lamps lit, the chain rising dripping out of the water;
     a gator's eyes slide past, a heron lifts off -- and the name comes on in
     neon, a letter at a time, over the dance hall door. */
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, lerp = K.lerp, outBack = K.outBack, inOut = K.inOut;
    var dot = K.dot, additive = K.additive, between = K.between, rgba = K.rgba, fitSize = K.fitSize;

    function cypressShape(ctx, x, base, h, w) {
      ctx.fillRect(x - w * 0.12, base - h, w * 0.24, h);
      ctx.beginPath(); ctx.moveTo(x - w * 0.4, base); ctx.lineTo(x - w * 0.12, base - h * 0.3); ctx.lineTo(x + w * 0.12, base - h * 0.3);
      ctx.lineTo(x + w * 0.4, base); ctx.fill();
      for (var k = 0; k < 3; k++) {
        ctx.beginPath(); ctx.ellipse(x + (k - 1) * w * 0.25, base - h - k * 10, w * (0.7 - k * 0.15), 16, 0, 0, K.TAU); ctx.fill();
      }
    }

    Intro.register('rr_bayou', {
      name: 'Bayou Fifolet',
      tagline: 'Wind your ferry over the bayou -- and theirs back again.',
      accent: '#9ad0ff',
      cues: [[0.1, 'rr_bayou_frog', 0.6], [0.6, 'rr_bayou_owl', 0.5], [1.3, 'rr_bayou_chain', 0.6], [1.9, 'rr_bayou_chain', 0.6],
             [2.6, 'rr_bayou_gator', 0.7], [3.3, 'rr_bayou_fiddle', 0.6], [4.4, 'rr_bayou_horn', 0.8], [4.9, 'slam', 0.25]],
      shakes: [[4.9, 4, 0.25]],
      tagY: 470, tagAt: 5.1,
      setup: function (r) {
        var d = { trees: [], flies: [], moss: [] };
        for (var i = 0; i < 12; i++) d.trees.push({ x: i * 150 - 60 + r() * 60, h: between(r, 180, 320), w: between(r, 70, 130), far: i % 2 });
        for (i = 0; i < 90; i++) d.flies.push({ x: r() * VW, y: between(r, 380, 700), ph: r() * 6, sp: between(r, 0.6, 1.8) });
        for (i = 0; i < 40; i++) d.moss.push({ x: r() * VW, y: between(r, 120, 300), l: between(r, 40, 120) });
        return d;
      },
      draw: function (ctx, t, d) {
        var dusk = seg(t, 0, 6.5);
        var sky = ctx.createLinearGradient(0, 0, 0, 600);
        sky.addColorStop(0, lerp(0, 1, dusk) > 0.5 ? '#141a40' : '#24306a');
        sky.addColorStop(0.55, '#5a5a9a');
        sky.addColorStop(1, '#e8909a');
        ctx.fillStyle = sky;
        ctx.fillRect(0, 0, VW, 600);
        // the moon swelling up out of the trees
        var my = lerp(560, 330, inOut(seg(t, 0, 5)));
        additive(ctx, function () { dot(ctx, '#fff4d8', 1120, my, 260, 0.35, 220); });
        ctx.fillStyle = '#fff4d8';
        ctx.beginPath(); ctx.arc(1120, my, 90, 0, K.TAU); ctx.fill();
        ctx.fillStyle = 'rgba(200,190,170,0.35)';
        ctx.beginPath(); ctx.arc(1095, my - 20, 18, 0, K.TAU); ctx.arc(1150, my + 25, 12, 0, K.TAU); ctx.fill();
        // the far cypress line, the water under it
        ctx.fillStyle = '#1a2a2a';
        d.trees.forEach(function (tr) { if (tr.far) cypressShape(ctx, tr.x, 600, tr.h * 0.6, tr.w * 0.7); });
        var water = ctx.createLinearGradient(0, 600, 0, VH);
        water.addColorStop(0, '#2a3a5a'); water.addColorStop(1, '#0e1624');
        ctx.fillStyle = water;
        ctx.fillRect(0, 600, VW, VH - 600);
        // the moon's path on the water
        for (var k = 0; k < 16; k++) {
          var wy = 610 + k * 18, ww = 40 + k * 10 + Math.sin(t * 2 + k) * 14;
          ctx.fillStyle = rgba('#fff4d8', 0.5 - k * 0.025);
          ctx.fillRect(1120 - ww / 2 + Math.sin(t * 1.3 + k) * 8, wy, ww, 3);
        }
        // the ferry inching across with the cart on it
        var fx = lerp(260, 900, inOut(seg(t, 0.8, 4.4)));
        ctx.strokeStyle = '#141414'; ctx.lineWidth = 4;
        ctx.beginPath(); ctx.moveTo(0, 668); ctx.quadraticCurveTo(fx, 700, VW, 668); ctx.stroke();
        ctx.fillStyle = '#3a3630'; ctx.fillRect(fx - 170, 640, 340, 40);
        ctx.fillStyle = '#6a5038'; ctx.fillRect(fx - 170, 632, 340, 10);
        ctx.fillStyle = '#c4281c'; ctx.fillRect(fx - 60, 570, 110, 60);
        ctx.fillStyle = '#2e2c2a'; ctx.fillRect(fx - 70, 590, 30, 40);
        ctx.fillStyle = '#e8b23a'; ctx.fillRect(fx - 50, 560, 70, 12);
        [-150, 150].forEach(function (o) {
          ctx.fillStyle = '#222'; ctx.fillRect(fx + o - 3, 572, 6, 60);
          additive(ctx, function () { dot(ctx, '#ffd27a', fx + o, 566, 30, 0.8, 22); });
        });
        // the near cypress, black, the moss hanging
        ctx.fillStyle = '#0c1210';
        d.trees.forEach(function (tr) { if (!tr.far && (tr.x < 300 || tr.x > 1300)) cypressShape(ctx, tr.x, VH + 40, tr.h * 1.6, tr.w * 1.4); });
        ctx.fillStyle = '#0c1210';
        ctx.fillRect(0, 0, VW, 60);
        d.moss.forEach(function (ms, i) {
          var sway = Math.sin(t * 0.8 + i) * 6;
          ctx.fillStyle = rgba('#3a4a3a', 0.8);
          ctx.beginPath(); ctx.moveTo(ms.x - 8, 40); ctx.lineTo(ms.x + 8, 40); ctx.lineTo(ms.x + sway + 2, 40 + ms.l); ctx.lineTo(ms.x + sway - 3, 40 + ms.l * 0.9);
          ctx.fill();
        });
        // a gator's eyes sliding by
        var gx = lerp(1500, 1000, seg(t, 1.8, 6.4));
        ctx.fillStyle = '#1a2416'; ctx.fillRect(gx - 40, 760, 90, 10);
        ctx.fillStyle = '#e8d84a'; ctx.fillRect(gx - 20, 754, 8, 6); ctx.fillRect(gx + 4, 754, 8, 6);
        // fireflies
        additive(ctx, function () {
          d.flies.forEach(function (fl) {
            var on = Math.sin(t * 3 * fl.sp + fl.ph);
            if (on < 0.3) return;
            dot(ctx, '#d8ff6a', fl.x + Math.sin(t * fl.sp + fl.ph) * 20, fl.y + Math.cos(t * 0.7 + fl.ph) * 10, 6, on, 5);
          });
        });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'Bayou Fifolet').toUpperCase();
        if (t < 4.5) return;
        ctx.save();
        ctx.translate(800, 250);
        var w = 940, h = 170;
        ctx.fillStyle = 'rgba(20,10,30,0.85)'; ctx.fillRect(-w / 2, -h / 2, w, h);
        ctx.strokeStyle = '#2a1a3a'; ctx.lineWidth = 10; ctx.strokeRect(-w / 2, -h / 2, w, h);
        var size = fitSize(ctx, name, 'bold #px ' + HEAVY, 96, w - 80, 0.06);
        ctx.font = 'bold ' + size + 'px ' + HEAVY;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        // the neon coming on letter by letter, one stuttering
        var lit = Math.floor(seg(t, 4.5, 5.2) * name.length);
        var full = ctx.measureText(name).width, xx = -full / 2;
        for (var i = 0; i < name.length; i++) {
          var cw = ctx.measureText(name[i]).width;
          var on = i < lit && !(i === 3 && Math.sin(t * 30) > 0.6);
          ctx.fillStyle = on ? '#ff8ae0' : 'rgba(255,138,224,0.15)';
          ctx.shadowColor = '#ff6ad8'; ctx.shadowBlur = on ? 30 : 0;
          ctx.fillText(name[i], xx + cw / 2, -6);
          xx += cw;
        }
        ctx.shadowBlur = 0;
        ctx.font = 'bold 28px ' + HEAVY;
        ctx.fillStyle = '#9ad0ff';
        ctx.fillText('FERRY LANDING  ~  FAIS DO-DO TONIGHT', 0, h * 0.34);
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
    function cypress(k, x, z, y, s) {
      k.shape('cyl', [x, y + 1.0 * s, z], [2.6 * s, 2.0 * s, 2.6 * s], '#6a5040');
      k.shape('cyl', [x, y + 8 * s, z], [1.2 * s, 14 * s, 1.2 * s], '#6a5040');
      k.shape('sph', [x, y + 15 * s, z], [10 * s, 2.4 * s, 9 * s], '#4a6a3a');
      k.shape('sph', [x + 1.8 * s, y + 16.4 * s, z - 1], [7 * s, 2.2 * s, 6.4 * s], '#5a7046');
      k.shape('sph', [x - 1.6 * s, y + 17.4 * s, z + 1], [5 * s, 2 * s, 4.6 * s], '#4e6a3a');
      for (var m = 0; m < 4; m++) k.box([x + (m - 1.5) * 2.2 * s, y + 11.2 * s, z + (m % 2) * 1.2], [0.6, 4.8 - (m % 3) * 0.8, 0.14], '#a8b496');
    }
    Thumbs.registerWorld('rr_bayou', {
      sky: { top: '#26306c', horizon: '#e8909a', sun: [-0.7, 0.08, -0.5], clouds: 0.4, tint: '#c8c8f0' },
      camera: [[-40, 22, 52], [6, 2, 0], 52],
      build: function (parts, k) {
        // the two banks and the dark water between
        k.box([-60, 1.2, 0], [60, 2.4, 160], '#56763e', { st: 1 });
        k.box([60, 1.2, 0], [60, 2.4, 160], '#56763e', { st: 1 });
        k.box([0, -0.6, 0], [60, 0.4, 160], '#2e5a5e', { a: 0.85, m: 'glass' });
        // the track to the slip on the near bank, and on from the far one
        k.box([-58, 2.56, 10], [56, 0.3, 5.6], '#7a6a52');
        k.box([58, 2.56, 10], [56, 0.3, 5.6], '#7a6a52');
        for (var r = -1; r <= 1; r += 2) {
          k.box([-58, 2.9, 10 + r * 1.6], [56, 0.18, 0.36], '#8c8a86', { m: 'metal' });
          k.box([58, 2.9, 10 + r * 1.6], [56, 0.18, 0.36], '#8c8a86', { m: 'metal' });
        }
        // the ferry mid-stream, the cart on it, the chain
        k.box([2, 0.6, 10], [16, 3.4, 10], '#3a3630');
        k.box([2, 2.35, 10], [15.6, 0.3, 9.6], '#6a5038');
        for (var r2 = -1; r2 <= 1; r2 += 2) k.box([2, 2.7, 10 + r2 * 1.6], [15, 0.44, 0.36], '#9a9a9c', { m: 'metal' });
        cart(k, 2, 2.5, 10, Math.PI / 2, RED);
        k.box([-15, 1.4, 16.2], [30, 0.25, 0.25], '#222');
        k.box([17, 1.4, 16.2], [32, 0.25, 0.25], '#222');
        k.shape('sph', [-6, 3.6, 15], [0.8, 0.8, 0.8], '#ffd27a', { m: 'neon' });
        k.shape('sph', [10, 3.6, 15], [0.8, 0.8, 0.8], '#ffd27a', { m: 'neon' });
        // the winch house on the far bank, players winding
        k.box([36, 9.6, 22], [9.6, 0.6, 9.6], '#a8aeb2');
        for (var px = -1; px <= 1; px += 2) for (var pz = -1; pz <= 1; pz += 2) k.box([36 + px * 3.4, 6.2, 22 + pz * 3.4], [0.6, 6.8, 0.6], '#5a4230');
        k.shape('cyl', [36, 4.4, 22], [2.2, 1.4, 2.2], '#5a4a3a');
        k.player(33, 20, 1.4, { anim: 'run', time: 0.3, wear: cap(RED) });
        k.player(39, 24, -1.6, { anim: 'idle', time: 0.1, wear: cap(RED) });
        k.player(-36, 22, 0.8, { anim: 'run', time: 0.6, wear: cap(BLUE) });
        k.player(-30, 4, 1.6, { anim: 'idle', time: 0.2, wear: cap(RED) });
        // a gator in the water, lily pads, cypress with moss, the moon
        k.box([-8, -0.3, -12], [1.8, 0.5, 5], '#3a4a2a', { r: [0, 0.6, 0] });
        k.shape('sph', [-6.6, 0.0, -9.6], [0.4, 0.3, 0.4], '#e8d84a');
        for (var lp = 0; lp < 7; lp++) k.shape('cyl', [-20 + lp * 7, -0.3, -24 + (lp % 3) * 6], [2.2, 0.08, 2.2], '#4a8a3a');
        cypress(k, -44, -20, 2.4, 1.1);
        cypress(k, -26, -36, 2.4, 0.9);
        cypress(k, 40, -26, 2.4, 1.2);
        cypress(k, 14, -46, -0.6, 1.0);
        cypress(k, -50, 18, 2.4, 0.8);
        cypress(k, 52, 2, 2.4, 1.0);
        cypress(k, -12, -64, -0.6, 1.3);
        k.shape('sph', [90, 60, -220], [40, 40, 40], '#fff4d8', { m: 'neon' });
        for (var ff = 0; ff < 14; ff++) k.shape('sph', [-30 + ff * 5, 4 + (ff % 4), -6 - (ff % 5) * 4], [0.3, 0.3, 0.3], '#d8ff6a', { m: 'neon' });
      }
    });
  }
})(window);
