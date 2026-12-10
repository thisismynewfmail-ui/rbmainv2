/* Rail Rivals -- Cloud Tea Zigzag (app/game/maps/events/rail_rivals/zigzag.py).

   One script for the line, loaded with the game after the world's own and
   on the world page for its picture:

   * its sounds: the monks' long horns, the points going over, the toy
     train's whistle, the prayer wheels' little bells, the temple bell;
   * its twist as the Game View draws it (RailTwists.zigzag, for the
     plugin in rail_rivals.js): the points at every reversal -- the
     switch blades swinging, the ground-frame lever thrown over, the target
     disc on its post turning green -- the rings that say what E does at a
     lever, and the cart backing up the middle leg of each zig-zag;
   * its moving scenery (rigs): prayer flags and lungta, prayer wheels
     that spin as you pass, the gompa's horns and butter lamps, tea pickers
     along the rows, langurs on the roofs, the chai-wallah's long pour,
     the toy train round the Loop Garden, the ropeway, the bridge's cables,
     the crowd at Sunrise Point, the falls, kites, griffons, yaks, banks of
     cloud drifting below -- and somebody large behind a rock in the snow;
   * its arrival scene and its world-page picture. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var FLAGS = ['#2f6ad8', '#f4f4f0', '#d8302a', '#3aa84a', '#f2c42a'];

  function rgbOf(hex) {
    var n = parseInt(String(hex).slice(1), 16);
    return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
  }
  function flat(a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); }

  // ============================================================= sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('rr_zigzag_horn', function (vol) {
      // the dungchen: a long low bray, two horns a fifth apart, a slow swell
      this.tone({ type: 'sawtooth', freq: 73, freqEnd: 76, dur: 2.6, gain: 0.08 * vol });
      this.tone({ type: 'sawtooth', freq: 110, freqEnd: 112, dur: 2.4, gain: 0.05 * vol });
      this.tone({ type: 'square', freq: 146, freqEnd: 150, dur: 2.2, gain: 0.02 * vol });
      this.noise({ filter: 'bandpass', freq: 300, dur: 2.4, gain: 0.03 * vol });
    });
    GA.register('rr_zigzag_points', function (vol) {
      // the lever over, the rods, the blades clunking home
      this.noise({ filter: 'bandpass', freq: 1600, freqEnd: 700, dur: 0.22, gain: 0.16 * vol });
      this.later(180, function () {
        this.tone({ type: 'square', freq: 140, freqEnd: 90, dur: 0.12, gain: 0.12 * vol });
        this.noise({ freq: 2400, freqEnd: 600, dur: 0.12, gain: 0.14 * vol });
      });
    });
    GA.register('rr_zigzag_whistle', function (vol) {
      // the toy train's shrill little whistle: two peeps
      this.tone({ type: 'square', freq: 1480, freqEnd: 1500, dur: 0.16, gain: 0.05 * vol });
      this.later(230, function () { this.tone({ type: 'square', freq: 1480, freqEnd: 1420, dur: 0.42, gain: 0.05 * vol }); });
    });
    GA.register('rr_zigzag_ding', function (vol) {
      this.tone({ type: 'triangle', freq: 2350, freqEnd: 2330, dur: 0.6, gain: 0.05 * vol });
      this.tone({ type: 'sine', freq: 4700, freqEnd: 4680, dur: 0.3, gain: 0.02 * vol });
    });
    GA.register('rr_zigzag_bell', function (vol) {
      this.tone({ type: 'triangle', freq: 880, freqEnd: 870, dur: 1.4, gain: 0.08 * vol });
      this.tone({ type: 'sine', freq: 1760, freqEnd: 1748, dur: 1.0, gain: 0.03 * vol });
      this.tone({ type: 'sine', freq: 2640, freqEnd: 2620, dur: 0.6, gain: 0.015 * vol });
    });
  }

  // ========================================================= the twist
  /* The zig-zags' points, drawn from the race's state: at each reversal
     the switch blades (lying for the headshunt, or thrown for the leg
     out), the lever in its ground frame, the target disc on its post (red
     and square on, green and edge on), and -- when you can work it -- a
     ring on the ground round the lever. */
  var Twists = global.RailTwists || (global.RailTwists = {});
  Twists.zigzag = function (ctx) {
    var POINTS_R = 4.8, LOCK = 3.0;
    var revs = {};

    function load(map) {
      var extra = ((map && map.markers) || {}).extra || {};
      var zz = extra.zigzag || {};
      revs = {};
      Object.keys(zz).forEach(function (lane) {
        revs[lane] = zz[lane].slice().sort(function (a, b) { return a.s - b.s; }).map(function (r, i) {
          return { i: i, s: r.s, out: r.out, lever: r.lever, post: r.post, toe: r.toe, hs: r.hs || [1, 0],
                    name: r.name, set: 0, done: 0, swing: 0, disc: 0 };
        });
      });
    }
    function apply(tw) {
      var z = tw.zigzag || {};
      Object.keys(z).forEach(function (lane) {
        (z[lane] || []).forEach(function (st, i) {
          var r = (revs[lane] || [])[i];
          if (r) { r.set = st.set; r.done = st.done; }
        });
      });
    }
    function cartD(lane) {
      var d = ctx.shown(ctx.teamOfLane(lane));
      return d === undefined ? 0 : d;
    }
    function ahead(lane) {
      var d = cartD(lane), list = revs[lane] || [];
      for (var i = 0; i < list.length; i++) if (!list[i].done && d <= list[i].s + 0.05) return list[i];
      return null;
    }
    function backwards(lane, d) {
      var n = 0;
      (revs[lane] || []).forEach(function (r) { if (d > r.s) n += 1; });
      return n % 2 === 1;
    }
    function outDir(lane, r) {
      var path = ctx.lanes()[lane];
      if (!path) return [-r.hs[0], -r.hs[1]];
      var a = path.at(r.out), b = path.at(r.out + 5);
      var len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      return [(b[0] - a[0]) / len, (b[1] - a[1]) / len];
    }

    function draw(renderer, time, dt) {
      var p = ctx.client.local.pos, me = ctx.client.myTeam, mine = ctx.myLane();
      Object.keys(revs).forEach(function (lane) {
        var team = ctx.teamOfLane(lane);
        var waiting = (ctx.carts()[team] || {}).held === 'points';
        (revs[lane] || []).forEach(function (r) {
          r.swing += ((r.set ? 1 : 0) - r.swing) * Math.min(1, dt * 5);
          r.disc += ((r.set ? 1 : 0) - r.disc) * Math.min(1, dt * 3);
          // the switch blades: from the toe, swung between the headshunt
          // and the leg out
          var od = outDir(lane, r), hs = r.hs;
          var bx = -hs[0] + (od[0] + hs[0]) * r.swing, bz = -hs[1] + (od[1] + hs[1]) * r.swing;
          var bl = Math.hypot(bx, bz) || 1;
          bx /= bl; bz /= bl;
          var byaw = Math.atan2(bx, bz), rx = Math.cos(byaw), rz = -Math.sin(byaw);
          for (var side = -1; side <= 1; side += 2) {
            renderer.pushRaw('box', r.toe[0] + bx * 3.4 + rx * 1.6 * side, r.toe[1] + 0.5, r.toe[2] + bz * 3.4 + rz * 1.6 * side,
                             0, byaw, 0, 0.32, 0.16, 6.8, [0.78, 0.78, 0.8], 1, 0, 1, 0, null);
          }
          // the lever, thrown toward the leg out when the points are set
          var yaw = Math.atan2(hs[0], hs[1]);
          var sw = -0.6 + 1.3 * r.swing;
          var off = [Math.sin(sw) * Math.sin(yaw), Math.cos(sw), Math.sin(sw) * Math.cos(yaw)];
          var pv = [r.lever[0], r.lever[1] - 0.2, r.lever[2]];
          renderer.pushRaw('box', pv[0] + off[0] * 1.6, pv[1] + off[1] * 1.6, pv[2] + off[2] * 1.6, sw, yaw, 0,
                           0.3, 3.2, 0.3, [0.85, 0.85, 0.88], 1, 0, 1, 0, null);
          renderer.pushRaw('sph', pv[0] + off[0] * 3.3, pv[1] + off[1] * 3.3, pv[2] + off[2] * 3.3, 0, 0, 0,
                           0.8, 0.8, 0.8, r.set ? [0.3, 0.95, 0.4] : [0.95, 0.25, 0.2], 1, 0, 2, 0.6, null);
          // the target disc on its post, turning edge-on when set
          var dyaw = yaw + r.disc * Math.PI / 2;
          var col = r.set ? [0.25, 0.85, 0.35] : [0.9, 0.2, 0.15];
          renderer.pushRaw('cyl', r.post[0], r.post[1] + 1.4, r.post[2], Math.PI / 2, dyaw, 0, 2.6, 0.2, 2.6, col, 1, 0, 0, 0, null);
          renderer.pushRaw('cyl', r.post[0], r.post[1] + 1.4, r.post[2], Math.PI / 2, dyaw, 0, 2.8, 0.14, 2.8,
                           [0.95, 0.95, 0.92], 1, 0, 0, 0, null);
          renderer.pushRaw('sph', r.post[0], r.post[1] + 3.1, r.post[2], 0, 0, 0, 0.7, 0.7, 0.7, col, 1, 0, 2,
                           0.6 + 0.4 * Math.sin(time * 4), null);
          if (r.done || flat(p, r.lever) > 70) return;
          // what E does here, ringed on the ground
          var d = cartD(lane), locked = d >= r.s - LOCK;
          var canSet = lane === mine && !r.set, canBack = lane !== mine && r.set && !locked;
          if (canSet || canBack) {
            var k = 0.5 + 0.5 * Math.sin(time * 4);
            renderer.pushRaw('cyl', r.lever[0], r.lever[1] - 1.5, r.lever[2], 0, 0, 0, POINTS_R * 2, 0.06, POINTS_R * 2,
                             canSet ? [0.4, 1, 0.5] : [1, 0.7, 0.25], 0.16 + 0.14 * k, 0, 2, 0.5, null);
          }
          if (canSet && waiting && ahead(lane) === r) {
            // our cart is waiting on these: a beacon over the lever
            var bob = Math.sin(time * 3) * 0.6;
            renderer.pushRaw('cone', r.lever[0], r.lever[1] + 7 + bob, r.lever[2], Math.PI, 0, 0, 2.2, 2.4, 2.2,
                             [0.4, 1, 0.5], 0.85, 0, 2, 0.8, null);
            renderer.pushRaw('cyl', r.lever[0], r.lever[1] + 18, r.lever[2], 0, 0, 0, 0.8, 20, 0.8,
                             [0.4, 1, 0.5], 0.22, 0, 2, 0.6, null);
          }
        });
      });
    }

    function here(p) {
      var mine = ctx.myLane();
      var lanes = Object.keys(revs);
      for (var l = 0; l < lanes.length; l++) {
        var lane = lanes[l], list = revs[lane];
        for (var i = 0; i < list.length; i++) {
          var r = list[i];
          if (r.done || flat(p, r.lever) > POINTS_R) continue;
          if (lane === mine) {
            return r.set ? { k: 'points', text: 'The points are set: your cart backs out up the next leg' }
              : { k: 'points', text: 'Hold <b>E</b> to throw the points for your cart' };
          }
          if (!r.set) return { k: 'points', text: 'Their points lie for the headshunt' };
          if (cartD(lane) >= r.s - LOCK) return { k: 'points', text: 'Their cart is on the points' };
          return { k: 'points', text: 'Hold <b>E</b> to throw their points back' };
        }
      }
      return null;
    }

    function hud() {
      var parts = [];
      ['a', 'b'].forEach(function (lane) {
        var who = ctx.esc(ctx.arena.teamName(ctx.teamOfLane(lane)));
        var r = ahead(lane);
        if (!r) parts.push(who + ' through the zig-zags');
        else parts.push(who + ': points ' + (r.set ? '<b>set</b>' : 'not thrown') + ' at ' + ctx.esc(r.name.replace(/^the /, '')));
      });
      return parts.join(' &bull; ');
    }

    function message(msg) {
      var me = ctx.client.myTeam, mine = ctx.myLane();
      if (msg.k === 'points') {
        var list = revs[msg.lane] || [], r = list[msg.i];
        if (r) { r.set = msg.set; }
        var q = ctx.client.local.pos, near = r && flat(q, r.lever) < 120;
        ctx.client.audio.play('rr_zigzag_points', { volume: near ? 0.8 : 0.3 });
        var ours = msg.lane === mine;
        if (msg.set) {
          if (ours) ctx.say('points', 'POINTS THROWN', 'go', null, ctx.esc(msg.by || '') + ' set them for our cart');
        } else if (ours) {
          ctx.say('points', 'POINTS THROWN BACK!', 'bad', 'rr_brake', ctx.esc(msg.by || '') + ' -- throw them again');
        } else if (msg.team === me) {
          ctx.say('points', 'THEIR POINTS THROWN BACK', 'go', null, 'Their cart will stop in the headshunt');
        }
        return true;
      }
      if (msg.k === 'reversed') {
        ctx.client.audio.play('rr_zigzag_whistle', { volume: 0.5 });
        return true;
      }
      return false;
    }

    return {
      load: load, apply: apply, draw: draw, here: here, hud: hud, message: message, backwards: backwards,
      held: function (reason) { return reason === 'points' ? 'IN THE HEADSHUNT' : ''; },
      labels: { points: 'Throwing the points', points_back: 'Throwing their points back' },
      carryName: function (kind) { return kind; }
    };
  };

  // ============================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash, approach = Rigs.approach;

    function nearest(ctx, at) {
      var best = 1e9;
      (ctx.players ? ctx.players() : []).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - at[0], pl.pos[1] - at[1], pl.pos[2] - at[2]);
        if (d < best) best = d;
      });
      return best;
    }
    function viewerNear(ctx, at, r) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return v && v.eye && Math.hypot(v.eye[0] - at[0], v.eye[2] - at[2]) < r;
    }

    /* A blocky person in the pen's frame: legs, body, arms (swing given),
       head; ``o`` colours: skin, top, legs, hat (and its kind). */
    function person(pen, f, o, t) {
      var walk = o.walk || 0, arm = o.arm || 0;
      for (var s = -1; s <= 1; s += 2) {
        var lg = child(f, [s * 0.45, 2.0, 0], Math.sin(walk) * 0.5 * s, 0, 0);
        pen.part(lg, 'box', [0, -1.0, 0], [0.8, 2.0, 0.8], o.legs || '#3a4a6a');
      }
      pen.part(f, 'box', [0, 3.1, 0], [1.9, 2.2, 1.0], o.top || '#c4281c');
      if (o.skirt) pen.part(f, 'box', [0, 1.4, 0], [2.0, 1.6, 1.2], o.skirt);
      for (var a = -1; a <= 1; a += 2) {
        var sh = child(f, [a * 1.25, 4.0, 0], (a > 0 ? arm : (o.arm2 || 0)), 0, a * (o.spread || 0.05));
        pen.part(sh, 'box', [0, -0.9, 0], [0.6, 1.9, 0.6], o.sleeve || o.top || '#c4281c');
        pen.part(sh, 'box', [0, -1.95, 0], [0.55, 0.35, 0.55], o.skin || '#f5cd30');
      }
      var hd = child(f, [0, 4.85, 0], o.nod || 0, o.look || 0, 0);
      pen.part(hd, 'box', [0, 0.55, 0], [1.1, 1.1, 1.1], o.skin || '#f5cd30');
      if (o.hat) pen.part(hd, o.hatKind || 'box', [0, 1.25, 0], o.hatSize || [1.3, 0.5, 1.3], o.hat);
      return hd;
    }

    // ---- prayer flags on a string between two points
    Rigs.register('zigzag_flags', function (spec) {
      var a = spec.p, b = spec.q || spec.p, sag = spec.sag === undefined ? 1.6 : spec.sag;
      var len = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
      var n = Math.max(3, Math.floor(len / 1.7)), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
      function at(f) {
        return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f - Math.sin(Math.PI * f) * sag, a[2] + (b[2] - a[2]) * f];
      }
      return {
        radius: len / 2 + 30, at: at(0.5),
        draw: function (pen, t) {
          var last = null;
          for (var i = 0; i <= n; i++) {
            var pt = at(i / n);
            if (last && pen.near) pen.rod(last, pt, 0.06, '#d8d0c0');
            if (i > 0 && i < n) {
              var flap = Math.sin(t * 5.5 + i * 0.9 + (spec.seed || 0)) * 0.5;
              pen.part(child(frame([pt[0], pt[1], pt[2]], yaw), [0, 0, 0], 0, 0, flap), 'box', [0, -0.55, 0],
                       [0.06, 1.0, 1.3], FLAGS[(i + (spec.seed || 0)) % 5]);
            }
            last = pt;
          }
        }
      };
    });

    // ---- a lungta pole's banner of the five colours, streaming
    Rigs.register('zigzag_lungta', function (spec) {
      var H = spec.h || 12, big = !!spec.big;
      return {
        radius: 30,
        draw: function (pen, t) {
          var f = frame(spec.p, 0);
          pen.part(f, 'box', [0, 0.2, 0], [big ? 4.0 : 2.4, 0.3, 0.3], '#6a4a30');
          var panels = big ? 9 : 5, ph = (big ? 14 : 6) / panels;
          for (var k = 0; k < panels; k++) {
            var wave = Math.sin(t * 3.2 - k * 0.7 + (spec.seed || 0)) * (0.3 + k * 0.05);
            var g = child(f, [0.9, -0.2 - k * ph, 0], 0, 0.6 + wave, 0);
            pen.part(g, 'box', [big ? 2.2 : 1.2, -ph / 2, 0], [big ? 4.2 : 2.2, ph * 0.94, 0.08], FLAGS[k % 5]);
          }
        }
      };
    });

    // ---- a row of prayer wheels: they spin as you walk past, and ding
    Rigs.register('zigzag_wheels', function (spec, ctx) {
      var a = spec.p, b = spec.q || spec.p, n = spec.n || 6, s = spec.s || 1.0;
      var wheels = [];
      for (var i = 0; i < n; i++) {
        var f = (i + 0.5) / n;
        wheels.push({ p: [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f],
                      spin: 0, v: 0.2 + hash(i) * 0.2, turns: 0 });
      }
      return {
        radius: 20 + Math.hypot(b[0] - a[0], b[2] - a[2]) / 2, at: [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2],
        update: function (dt) {
          var players = ctx.players ? ctx.players() : [];
          wheels.forEach(function (w) {
            var push = 0;
            players.forEach(function (pl) {
              if (Math.hypot(pl.pos[0] - w.p[0], pl.pos[2] - w.p[2]) < 3.2 && Math.abs(pl.pos[1] - w.p[1]) < 5) push = 1;
            });
            w.v = push ? Math.min(6, w.v + dt * 14) : approach(w.v, 0.25, 0.6, dt);
            w.spin += w.v * dt;
            var turns = Math.floor(w.spin / TAU);
            if (turns !== w.turns) {
              w.turns = turns;
              if (w.v > 2 && ctx.sound) ctx.sound('rr_zigzag_ding', w.p, 0.3);
            }
          });
        },
        draw: function (pen) {
          wheels.forEach(function (w) {
            var f = frame(w.p, w.spin);
            pen.part(f, 'cyl', [0, 0, 0], [s, s * 1.6, s], '#a8282a');
            pen.part(f, 'cyl', [0, s * 0.62, 0], [s * 1.04, s * 0.16, s * 1.04], '#e8b23a', { m: 'metal' });
            pen.part(f, 'cyl', [0, -s * 0.62, 0], [s * 1.04, s * 0.16, s * 1.04], '#e8b23a', { m: 'metal' });
            pen.part(f, 'box', [s * 0.5, 0, 0], [0.06, s * 0.7, s * 0.3], '#f2d23a');
            pen.part(f, 'cyl', [0, s * 1.0, 0], [0.12, s * 0.7, 0.12], '#3a3a3a', { m: 'metal' });
          });
        }
      };
    });

    // ---- the big prayer wheel in its house at the gompa
    Rigs.register('zigzag_bigwheel', function (spec, ctx) {
      var spin = 0, v = 0.3, turns = 0;
      return {
        radius: 30,
        update: function (dt) {
          var near = nearest(ctx, [spec.p[0], spec.p[1] + 2, spec.p[2]]);
          v = near < 6 ? Math.min(2.4, v + dt * 3) : approach(v, 0.3, 0.4, dt);
          spin += v * dt;
          var k = Math.floor(spin / TAU);
          if (k !== turns) { turns = k; if (ctx.sound && viewerNear(ctx, spec.p, 60)) ctx.sound('rr_zigzag_bell', spec.p, 0.4); }
        },
        draw: function (pen, t) {
          var f = frame([spec.p[0], spec.p[1] + 3.6, spec.p[2]], spin);
          pen.part(f, 'cyl', [0, 0, 0], [4.2, 5.6, 4.2], '#b82a2a');
          for (var k = -1; k <= 1; k++) pen.part(f, 'cyl', [0, k * 2.3, 0], [4.36, 0.5, 4.36], '#e8b23a', { m: 'metal' });
          for (var j = 0; j < 8; j++) {
            var a = j * TAU / 8;
            pen.part(f, 'box', [Math.cos(a) * 2.12, 0, Math.sin(a) * 2.12], [0.1, 3.0, 1.2], '#f2d23a', { ry: -a + Math.PI / 2 });
          }
          pen.part(frame(spec.p, 0), 'cyl', [0, 3.6, 0], [0.4, 7.2, 0.4], '#3a3a3a', { m: 'metal' });
          // the striker and its bell on the house's frame
          var ring = (spin % TAU) < 0.3 ? Math.sin((spin % TAU) / 0.3 * Math.PI) * 0.4 : 0;
          var g = frame([spec.p[0] + 3.4, spec.p[1] + 6.4, spec.p[2]], 0);
          pen.part(g, 'cone', [0, -0.6, 0], [1.0, 1.0, 1.0], '#e8b23a', { m: 'metal', rz: ring });
          pen.part(g, 'box', [0, 0, 0], [0.2, 0.4, 0.2], '#3a3a3a');
        }
      };
    });

    // ---- the gompa's long horns, blown from the roof now and then
    Rigs.register('zigzag_horns', function (spec, ctx) {
      var blown = -1;
      return {
        radius: 80,
        update: function (dt, t) {
          var slot = Math.floor(t / 42);
          if (slot !== blown && t - slot * 42 < 0.2 && ctx.sound && viewerNear(ctx, spec.p, 260)) {
            blown = slot;
            ctx.sound('rr_zigzag_horn', spec.p, 0.9);
          }
        },
        draw: function (pen, t) {
          var into = t % 42, blow = into < 7 ? Math.min(1, into * 2) * Math.min(1, (7 - into) * 2) : 0;
          for (var s = -1; s <= 1; s += 2) {
            var f = frame([spec.p[0] + s * 4.0, spec.p[1], spec.p[2]], Math.PI);
            var hd = person(pen, f, { top: '#f2a52a', legs: '#8a2630', skirt: '#8a2630', sleeve: '#8a2630',
                                      arm: -1.2 - blow * 0.2, arm2: -1.2 - blow * 0.2, skin: '#f5cd30',
                                      nod: -0.1 + Math.sin(t * 1.3 + s) * 0.04 }, t);
            var horn = child(f, [0, 4.6, 1.0], 1.45 - blow * 0.38, 0, 0);
            pen.part(horn, 'cone', [0, 3.0, 0], [1.4, 6.4, 1.4], '#d8b050', { m: 'metal', rx: Math.PI });
            pen.part(horn, 'cyl', [0, 0.4, 0], [0.5, 1.2, 0.5], '#8a6a2a', { m: 'metal' });
            for (var r = 0; r < 3; r++) pen.part(horn, 'cyl', [0, 1.4 + r * 1.6, 0], [0.7 + r * 0.25, 0.2, 0.7 + r * 0.25], '#f2d23a', { m: 'metal' });
          }
        }
      };
    });

    // ---- butter lamps in a row, flickering
    Rigs.register('zigzag_lamps', function (spec) {
      var n = spec.n || 5;
      return {
        radius: 20,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var f = frame([spec.p[0] + (i - (n - 1) / 2) * 1.2, spec.p[1], spec.p[2]], 0);
            pen.part(f, 'cyl', [0, 0.25, 0], [0.7, 0.5, 0.7], '#e8b23a', { m: 'metal' });
            var fl = 0.8 + 0.25 * Math.sin(t * 13 + i * 2.1 + (spec.seed || 0)) + 0.1 * Math.sin(t * 29 + i);
            pen.part(f, 'cone', [0, 0.8 * fl, 0], [0.3, 0.7 * fl, 0.3], '#ffcf5a', { m: 'neon' });
            pen.part(f, 'sph', [0, 0.75, 0], [0.9, 0.9, 0.9], '#ffb84a', { m: 'neon', a: 0.18 * fl });
          }
        }
      };
    });

    // ---- a temple bell, rung by whoever passes under it
    Rigs.register('zigzag_bell', function (spec, ctx) {
      var swing = 0, v = 0, rang = -10;
      return {
        radius: 20,
        update: function (dt, t) {
          if (t - rang > 6 && nearest(ctx, [spec.p[0], spec.p[1] - 4, spec.p[2]]) < 3.4) {
            rang = t;
            v = 3.2;
            if (ctx.sound) ctx.sound('rr_zigzag_bell', spec.p, 0.6);
          }
          v += -swing * 18 * dt - v * 1.2 * dt;
          swing += v * dt;
        },
        draw: function (pen) {
          var f = child(frame([spec.p[0], spec.p[1] + 0.6, spec.p[2]], 0), [0, 0, 0], swing * 0.4, 0, 0);
          pen.part(f, 'cone', [0, -0.6, 0], [1.05, 1.25, 1.05], '#e8c050', { m: 'metal' });
          pen.part(f, 'sph', [0, -1.25, 0], [0.3, 0.3, 0.3], '#8a6a2a', { m: 'metal' });
        }
      };
    });

    // ---- tea pickers working along a row, baskets on their backs
    Rigs.register('zigzag_pickers', function (spec) {
      var a = spec.p, b = spec.q || spec.p, n = spec.n || 3;
      var len = Math.hypot(b[0] - a[0], b[2] - a[2]), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
      var saris = ['#e83a7a', '#f2a52a', '#3aa84a', '#8a3ad8', '#2f8ad8'];
      return {
        radius: len / 2 + 20, at: [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2],
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var u = ((t * 0.012 + i / n + (spec.seed || 0) * 0.17) % 1);
            var k = u < 0.5 ? u * 2 : 2 - u * 2;              // up the row and back
            var pick = Math.max(0, Math.sin(t * 2.3 + i * 1.7));
            var x = a[0] + (b[0] - a[0]) * k, z = a[2] + (b[2] - a[2]) * k, y = a[1] + (b[1] - a[1]) * k;
            var face = yaw + (u < 0.5 ? 0 : Math.PI) + Math.PI / 2 * (i % 2 ? 1 : -1) * 0.6;
            var f = frame([x, y + 0.6, z], face);
            var col = saris[(i + (spec.seed || 0)) % saris.length];
            person(pen, f, { top: col, skirt: col, legs: '#6a4a3a', sleeve: '#f2e6d0', skin: '#c8945a',
                             arm: -0.9 - pick * 0.6, arm2: -0.6 - (1 - pick) * 0.5, nod: 0.35, hat: '#f2e6d0',
                             hatSize: [1.3, 0.4, 1.4] }, t);
            // the doko on her back, its strap round her forehead
            pen.part(f, 'cone', [0, 4.0, -1.2], [2.2, 2.6, 2.0], '#c8a060', { rx: Math.PI, rz: 0.05 });
            pen.part(f, 'sph', [0, 5.0, -1.2], [1.8, 0.5, 1.6], '#4e9a40');
            pen.part(f, 'box', [0, 5.6, -0.4], [1.2, 0.12, 1.6], '#8a6a3a', { rx: -0.6 });
          }
        }
      };
    });

    // ---- a langur on a roof: sitting, looking about; off along the ridge
    //      when somebody comes near
    Rigs.register('zigzag_langur', function (spec, ctx) {
      var x = 0, want = 0, look = 0, fled = -10;
      return {
        radius: 30,
        update: function (dt, t) {
          var near = nearest(ctx, spec.p);
          if (near < 11 && t - fled > 6) { fled = t; want = want > 0 ? -2.2 : 2.2; }
          x = approach(x, want, 3, dt);
          look = Math.sin(t * 0.7 + (spec.seed || 0) * 3) * 0.9;
        },
        draw: function (pen, t) {
          var moving = Math.abs(x - want) > 0.2;
          var f = frame([spec.p[0] + x, spec.p[1], spec.p[2]], (spec.seed || 0) * 1.3 + (moving ? (want > x ? Math.PI / 2 : -Math.PI / 2) : 0));
          var grey = '#a8a49c';
          pen.part(f, 'box', [0, 0.9, 0], [1.0, 1.4, 0.9], grey, { rx: moving ? 0.9 : 0.2 });
          var hd = child(f, [0, 1.8, 0.3], 0, look, 0);
          pen.part(hd, 'box', [0, 0.3, 0], [0.8, 0.8, 0.7], '#c8c4bc');
          pen.part(hd, 'box', [0, 0.25, 0.36], [0.6, 0.5, 0.06], '#1e1e1e');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 0.4, 0.35, 0.4], [0.3, 0.7, 0.3], grey, { rx: moving ? Math.sin(t * 14 + s) * 0.8 : -0.4 });
          }
          // the long tail hanging down over the eaves
          var prev = [0, 0.4, -0.4];
          for (var k = 1; k <= 6; k++) {
            var sway = Math.sin(t * 1.6 + k * 0.6) * 0.25 * k;
            var nx = [sway * 0.4, 0.4 - k * 0.45, -0.4 - k * 0.25];
            pen.rod(Rigs.point(f, prev), Rigs.point(f, nx), 0.18, grey);
            prev = nx;
          }
        }
      };
    });

    // ---- the chai-wallah's long pour
    Rigs.register('zigzag_chai', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, spec.yaw || 0);
          var pour = (Math.sin(t * 1.4) + 1) / 2;
          person(pen, f, { top: '#f2f2ee', legs: '#6a6a72', skin: '#c8945a', arm: -2.0 - pour * 0.9, arm2: -0.7,
                           hat: '#2a2a2e', hatSize: [1.2, 0.5, 1.2], nod: 0.1 }, t);
          var hi = Rigs.point(f, [1.3, 4.1 + 1.6 + pour * 1.6, 1.0]), lo = Rigs.point(f, [-1.2, 2.2, 0.9]);
          pen.part(frame(hi, 0), 'cyl', [0, 0, 0], [0.5, 0.6, 0.5], '#d8d8e0', { m: 'metal' });
          pen.part(frame(lo, 0), 'cyl', [0, 0, 0], [0.5, 0.6, 0.5], '#d8d8e0', { m: 'metal' });
          pen.rod(hi, lo, 0.12, '#b8783a');
          // the kettle on its brazier, steaming
          var k = Rigs.point(f, [0, 0, 3.0]);
          pen.part(frame(k, 0), 'cyl', [0, 0.6, 0], [1.4, 1.2, 1.4], '#3a3a3e', { m: 'metal' });
          pen.part(frame(k, 0), 'sph', [0, 0.6, 0], [1.0, 0.6, 1.0], '#ff7a2a', { m: 'neon' });
          pen.part(frame(k, 0), 'cyl', [0, 1.8, 0], [1.2, 1.2, 1.2], '#c8c8d0', { m: 'metal' });
          for (var s = 0; s < 3; s++) {
            var u = (t * 0.6 + s / 3) % 1;
            pen.part(frame([k[0] + u * 0.6, k[1] + 2.6 + u * 3, k[2]], 0), 'sph', [0, 0, 0], [0.6 + u, 0.6 + u, 0.6 + u],
                     '#f4f4f4', { a: 0.5 * (1 - u) });
          }
        }
      };
    });

    // ---- the toy train round the Loop Garden, stopping at the halt
    Rigs.register('zigzag_toytrain', function (spec, ctx) {
      var R = spec.r || 22, LAP = 60, STOP = 9;
      var whistled = -1;
      function angle(t) {
        // a lap a minute with a stop at the halt (angle 0)
        var into = t % LAP;
        if (into < STOP) return 0;
        var k = (into - STOP) / (LAP - STOP);
        return k * k * (3 - 2 * k) * TAU;
      }
      return {
        radius: R + 30,
        update: function (dt, t) {
          var lap = Math.floor(t / LAP);
          if (lap !== whistled && t % LAP > STOP - 0.3 && t % LAP < STOP && ctx.sound && viewerNear(ctx, spec.p, 140)) {
            whistled = lap;
            ctx.sound('rr_zigzag_whistle', spec.p, 0.8);
          }
        },
        draw: function (pen, t) {
          var a0 = angle(t);
          var moving = (t % LAP) >= STOP;
          [0, 1, 2].forEach(function (k) {
            var a = a0 - k * 0.32;
            var p = [spec.p[0] + Math.cos(a) * R, spec.p[1], spec.p[2] + Math.sin(a) * R];
            var f = frame(p, -a);                    // facing along the loop
            if (k === 0) {
              pen.part(f, 'box', [0, 1.0, 0], [2.2, 0.8, 4.4], '#1e1e22', { m: 'metal' });
              pen.part(f, 'cyl', [0, 2.2, 0.6], [1.8, 2.8, 1.8], '#2f5aa8', { rx: Math.PI / 2 });
              pen.part(f, 'box', [0, 2.6, -1.4], [2.4, 2.6, 1.6], '#2f5aa8');
              pen.part(f, 'box', [0, 4.0, -1.4], [2.6, 0.3, 1.9], '#1e1e22');
              pen.part(f, 'cyl', [0, 3.6, 1.6], [0.6, 1.4, 0.6], '#1e1e22');
              pen.part(f, 'cyl', [0, 3.3, 0.2], [0.6, 0.6, 0.6], '#e8b23a', { m: 'metal' });
              pen.part(f, 'box', [0, 2.2, 2.05], [0.7, 0.6, 0.06], '#fff2c0', { m: 'neon' });
              for (var w = -1; w <= 1; w += 2) {
                pen.part(f, 'cyl', [w * 1.15, 0.7, 1.0], [1.0, 0.2, 1.0], '#c4402e', { rz: Math.PI / 2, rx: moving ? t * 6 : 0 });
                pen.part(f, 'cyl', [w * 1.15, 0.7, -1.0], [1.0, 0.2, 1.0], '#c4402e', { rz: Math.PI / 2, rx: moving ? t * 6 : 0 });
              }
              var puffs = moving ? 4 : 2;
              for (var s = 0; s < puffs; s++) {
                var u = (t * (moving ? 1.2 : 0.4) + s / puffs) % 1;
                pen.part(frame(Rigs.point(f, [0, 4.6 + u * 3, 1.6 - u * 3]), 0), 'sph', [0, 0, 0],
                         [0.8 + u * 1.6, 0.8 + u * 1.4, 0.8 + u * 1.6], '#f2f2f0', { a: 0.7 * (1 - u) });
              }
            } else {
              pen.part(f, 'box', [0, 1.0, 0], [2.0, 0.6, 3.8], '#1e1e22', { m: 'metal' });
              pen.part(f, 'box', [0, 2.3, 0], [2.3, 2.0, 3.8], k === 1 ? '#2f5aa8' : '#e8dcc0');
              pen.part(f, 'box', [0, 3.45, 0], [2.5, 0.3, 4.0], '#5a5a5a');
              for (var h = -1; h <= 1; h += 2) pen.part(f, 'box', [0.5 * h, 3.0, 0.4 * h], [0.5, 0.5, 0.5], '#f5cd30');
            }
          });
        }
      };
    });

    // ---- the ropeway: chests of tea riding the cables over the gorge
    Rigs.register('zigzag_ropeway', function (spec) {
      var a = spec.p, b = spec.q || spec.p, n = spec.n || 4;
      var len = Math.hypot(b[0] - a[0], b[2] - a[2]);
      function cable(f, off) {
        return [a[0] + (b[0] - a[0]) * f + off, a[1] + (b[1] - a[1]) * f - Math.sin(Math.PI * f) * len * 0.05,
                a[2] + (b[2] - a[2]) * f];
      }
      return {
        radius: len / 2 + 30, at: [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2],
        draw: function (pen, t) {
          for (var side = -1; side <= 1; side += 2) {
            var last = null;
            for (var k = 0; k <= 12; k++) {
              var pt = cable(k / 12, side * 1.4);
              if (last) pen.rod(last, pt, 0.16, '#3a3a3a', { m: 'metal' });
              last = pt;
            }
            for (var i = 0; i < n; i++) {
              var u = ((t * 0.02 + i / n) % 1);
              if (side > 0) u = 1 - u;
              var c = cable(u, side * 1.4);
              var g = frame([c[0], c[1], c[2]], Math.atan2(b[0] - a[0], b[2] - a[2]));
              var sway = Math.sin(t * 1.7 + i) * 0.1;
              var h = child(g, [0, 0, 0], sway, 0, 0);
              pen.part(h, 'box', [0, -1.2, 0], [0.2, 2.4, 0.2], '#3a3a3a', { m: 'metal' });
              pen.part(h, 'box', [0, -3.2, 0], [2.6, 1.6, 2.0], '#6a4a30');
              pen.part(h, 'box', [0, -2.0, 0], [1.6, 0.9, 1.4], '#b8875a');
            }
          }
          // the wheels in the stations turning
          [a, b].forEach(function (p) {
            pen.part(frame([p[0], p[1] + 0.2, p[2]], t * 0.6), 'cyl', [0, 0, 0], [3.4, 0.3, 3.4], '#5a5a5a', { m: 'metal' });
          });
        }
      };
    });

    // ---- the suspension bridge's cables and the flags on them
    Rigs.register('zigzag_cable', function (spec) {
      var H = spec.half || 96, sag = spec.sag || 13, g = spec.gap || 3.2;
      function at(side, z) {
        return [spec.p[0] + side * g, spec.p[1] - sag * (1 - (z / H) * (z / H)), spec.p[2] + z];
      }
      return {
        radius: H + 40,
        draw: function (pen, t) {
          for (var side = -1; side <= 1; side += 2) {
            var last = null;
            for (var k = 0; k <= 24; k++) {
              var z = -H + k * H / 12;
              var pt = at(side, z);
              if (last) pen.rod(last, pt, 0.35, '#4a4a4a', { m: 'metal' });
              if (k > 0 && k < 24 && pen.near) {
                for (var j = 0; j < 2; j++) {
                  var q = at(side, z - H / 24 * j);
                  var flap = Math.sin(t * 5 + k + j * 1.7 + side) * 0.5;
                  pen.part(child(frame(q, 0), [0, 0, 0], 0, 0, flap), 'box', [0, -0.6, 0], [0.06, 1.0, 1.2],
                           FLAGS[(k * 2 + j) % 5]);
                }
              }
              last = pt;
            }
          }
        }
      };
    });

    // ---- the early risers at Sunrise Point, cameras out
    Rigs.register('zigzag_crowd', function (spec) {
      var n = spec.n || 8;
      var jackets = ['#c4281c', '#2f6aa8', '#e8b23a', '#3a8a5a', '#8a3a8a', '#f28ab0', '#5a5a6a'];
      return {
        radius: 40,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = -1.2 + i * 2.4 / (n - 1);
            var x = spec.p[0] + Math.sin(a) * 12, z = spec.p[2] - Math.cos(a) * 9 - 2;
            var f = frame([x, spec.p[1], z], Math.PI + Math.sin(t * 0.3 + i) * 0.2);
            var cam = i % 3 === 0, flash = cam && hash(Math.floor(t * 0.7) + i * 13) < 0.12;
            person(pen, f, { top: jackets[i % jackets.length], legs: '#3a3a4a', skin: '#f5cd30',
                             arm: cam ? -1.6 : -0.1 + (i === 4 ? Math.max(0, Math.sin(t * 3)) * -2.6 : 0),
                             arm2: cam ? -1.6 : -0.1, hat: ['#c8282a', '#2a6ab8', '#f2f2ee'][i % 3],
                             hatSize: [1.2, 0.7, 1.2], look: Math.sin(t * 0.4 + i * 2) * 0.3 }, t);
            if (cam) {
              pen.part(f, 'box', [0, 4.9, 1.2], [0.9, 0.6, 0.5], '#2a2a2e');
              if (flash) pen.part(f, 'sph', [0, 5.0, 1.5], [1.6, 1.6, 1.6], '#ffffff', { m: 'neon', a: 0.8 });
            }
          }
        }
      };
    });

    // ---- somebody large behind the rock in the old snow
    Rigs.register('zigzag_yeti', function (spec, ctx) {
      var peek = 0;
      return {
        radius: 60,
        update: function (dt, t) {
          var slot = Math.floor(t / 37), into = t - slot * 37;
          var want = into < 5 && hash(slot * 3.7) < 0.7 && nearest(ctx, spec.p) > 28 ? 1 : 0;
          if (into > 2.5 && into < 4.5 && hash(slot * 5.1) < 0.25) want = 2;
          peek = approach(peek, want, want ? 2.5 : 6, dt);
        },
        draw: function (pen, t) {
          if (peek < 0.02) return;
          var stand = Math.max(0, peek - 1);
          var f = frame([spec.p[0] - 2.4 + Math.min(1, peek) * 0.2, spec.p[1], spec.p[2] + 2.6 * Math.min(1, peek)],
                        (spec.yaw || 0) + Math.PI * 0.15);
          var fur = '#eef0f4';
          var body = child(f, [0, 0, 0], 0, 0, -0.5 * (1 - stand));
          pen.part(body, 'box', [0, 4.2, 0], [3.2, 5.0, 2.6], fur);
          pen.part(body, 'box', [0, 7.4, 0.2], [2.4, 2.2, 2.2], fur);
          pen.part(body, 'box', [0, 7.2, 1.3], [1.6, 1.2, 0.2], '#8a9ab0');
          pen.part(body, 'box', [-0.4, 7.5, 1.42], [0.3, 0.3, 0.06], '#1a1a1a');
          pen.part(body, 'box', [0.4, 7.5, 1.42], [0.3, 0.3, 0.06], '#1a1a1a');
          pen.part(body, 'box', [1.9, 5.0 + stand * 2, 0.6], [0.9, 3.0, 0.9], fur, { rz: stand * 2.4 + Math.sin(t * 6) * stand * 0.3 });
          pen.part(body, 'box', [-1.9, 5.0, 0.6], [0.9, 3.0, 0.9], fur);
          for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.8, 1.0, 0], [1.1, 2.0, 1.4], fur);
        }
      };
    });

    // ---- the falls: water tumbling off the lip into the pool
    Rigs.register('zigzag_falls', function (spec) {
      var H = spec.h || 12, W = spec.w || 12;
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, Math.PI / 2);
          pen.part(f, 'box', [0, -H / 2, 0.6], [W, H, 0.3], '#cfe8f4', { a: 0.55 });
          for (var i = 0; i < 18; i++) {
            var u = ((t * 1.3 + hash(i) ) % 1);
            var x = (hash(i * 3) - 0.5) * W * 0.9;
            pen.part(f, 'box', [x, -u * H, 0.9 + u * 1.2], [0.5, 2.2, 0.2], '#f6fbff', { a: 0.8 * (1 - u * 0.5) });
          }
          for (var s = 0; s < 6; s++) {
            var v = (t * 0.5 + s / 6) % 1;
            pen.part(f, 'sph', [(hash(s + 9) - 0.5) * W, -H + 0.6 + v * 3, 2.6 + v * 2], [2 + v * 3, 1.4 + v * 2, 2 + v * 3],
                     '#ffffff', { a: 0.35 * (1 - v) });
          }
        }
      };
    });

    // ---- paper kites over the bazaar, on long strings from the roofs
    Rigs.register('zigzag_kites', function (spec) {
      var n = spec.n || 4, cols = ['#d8302a', '#f2c42a', '#2f6ad8', '#3aa84a', '#e83a9a'];
      return {
        radius: 120,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var sd = (spec.seed || 0) + i;
            var ax = spec.p[0] + (hash(sd) - 0.5) * 60, az = spec.p[2] + (hash(sd + 7) - 0.5) * 50;
            var kx = ax + 18 + Math.sin(t * 0.4 + sd) * 10, ky = spec.p[1] + 42 + Math.sin(t * 0.7 + sd * 2) * 5;
            var kz = az + Math.cos(t * 0.33 + sd) * 12;
            var tilt = Math.sin(t * 1.3 + sd) * 0.4;
            var f = frame([kx, ky, kz], Math.sin(t * 0.2 + sd) * 0.5);
            pen.part(f, 'box', [0, 0, 0], [2.4, 2.4, 0.06], cols[sd % 5], { rz: Math.PI / 4 + tilt });
            pen.part(f, 'box', [0, -2.4, 0], [0.12, 2.2, 0.06], '#f4f4f0', { rz: Math.sin(t * 3 + sd) * 0.4 });
            if (pen.near) pen.rod([kx, ky - 1, kz], [ax, spec.p[1] + 14, az], 0.05, '#e8e0d0');
          }
        }
      };
    });

    // ---- griffons wheeling over the gorge; yaks on the high pasture
    Rigs.register('zigzag_griffons', function (spec, ctx) {
      return global.Fauna.Flock(spec, ctx, { kind: 'vulture', mode: 'soar', n: spec.n || 3, r: spec.r || 40 });
    });
    Rigs.register('zigzag_yaks', function (spec, ctx) {
      var W = (spec.w || 30) / 2, D = (spec.d || 20) / 2;
      return global.Fauna.Herd(spec, ctx, {
        kind: 'bull', n: spec.n || 4, seed: 11,
        area: [spec.p[0] - W, spec.p[0] + W, spec.p[2] - D, spec.p[2] + D], margin: 3, spread: Math.min(W, D)
      });
    });

    // ---- the townsfolk: porters bent under their loads, ladies with
    //      umbrellas, schoolchildren in pairs, monks walking the kora round
    //      the chorten, traders with baskets -- each going to and fro
    Rigs.register('zigzag_folk', function (spec, ctx) {
      var a = spec.p, b = spec.q || spec.p, role = spec.role || 'lady', sd = spec.seed || 0;
      var len = Math.hypot(b[0] - a[0], b[2] - a[2]) || 1;
      var kora = role.indexOf('kora') === 0;
      var looks = {
        lady: { top: '#e83a7a', skirt: '#e83a7a', legs: '#6a4a3a', skin: '#f5cd30', hat: '#2a2a2e', speed: 3.0 },
        lady2: { top: '#3aa84a', skirt: '#2f6ad8', legs: '#6a4a3a', skin: '#f5cd30', hat: '#f2e6d0', speed: 2.8 },
        porter: { top: '#8a7a64', legs: '#4a4a52', skin: '#c8945a', hat: '#2a2a2e', speed: 2.2, load: '#b8875a' },
        porter2: { top: '#6a7a8a', legs: '#4a4a52', skin: '#c8945a', hat: '#c4402e', speed: 2.0, load: '#b8875a' },
        kids: { top: '#2f4a8a', legs: '#2f4a8a', skin: '#f5cd30', hat: '#c4281c', speed: 3.4, kids: 1 },
        kids2: { top: '#8a2a2a', legs: '#3a3a4a', skin: '#f5cd30', hat: '#2f4a8a', speed: 3.2, kids: 1 },
        trader: { top: '#f2a52a', legs: '#4a3a2a', skin: '#c8945a', hat: '#f2f2ee', speed: 2.6, basket: 1 },
        monk: { top: '#f2a52a', skirt: '#8a2630', legs: '#8a2630', sleeve: '#8a2630', skin: '#f5cd30', speed: 2.0 },
        kora: { top: '#f2a52a', skirt: '#8a2630', legs: '#8a2630', sleeve: '#8a2630', skin: '#f5cd30', speed: 2.4 },
        kora2: { top: '#e8dcc8', skirt: '#4a3a6a', legs: '#4a3a6a', skin: '#c8945a', hat: '#c4402e', speed: 2.0 }
      };
      var o = looks[role] || looks.lady;
      return {
        radius: len / 2 + 30, at: kora ? a : [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2],
        draw: function (pen, t) {
          var x, z, face, y = a[1];
          if (kora) {
            // round the chorten, clockwise, spinning a hand wheel
            var R = len, ang = -t * o.speed / R + sd * 2.0;
            x = a[0] + Math.cos(ang) * R; z = a[2] + Math.sin(ang) * R;
            face = Math.atan2(Math.sin(ang), -Math.cos(ang));
          } else {
            var dist = (t * o.speed + sd * 17) % (len * 2 + 8), k;
            if (dist < len) { k = dist / len; face = Math.atan2(b[0] - a[0], b[2] - a[2]); }
            else if (dist < len + 4) { k = 1; face = Math.atan2(a[0] - b[0], a[2] - b[2]); }
            else if (dist < len * 2 + 4) { k = 1 - (dist - len - 4) / len; face = Math.atan2(a[0] - b[0], a[2] - b[2]); }
            else { k = 0; face = Math.atan2(b[0] - a[0], b[2] - a[2]); }
            x = a[0] + (b[0] - a[0]) * k; z = a[2] + (b[2] - a[2]) * k; y = a[1] + (b[1] - a[1]) * k;
          }
          var walk = t * o.speed * 2.2 + sd;
          var count = o.kids ? 2 : 1;
          for (var c = 0; c < count; c++) {
            var f = frame([x + (c ? Math.cos(face) * 2.0 : 0), y, z - (c ? Math.sin(face) * 2.0 : 0)], face, o.kids ? 0.7 : 1);
            var lean = o.load ? 0.35 : 0;
            var g = child(f, [0, 0, 0], lean * 0.5, 0, 0);
            person(pen, g, { top: o.top, skirt: o.skirt, legs: o.legs, sleeve: o.sleeve, skin: o.skin, hat: o.hat,
                             walk: walk + c * 1.3, arm: o.load || o.basket ? -2.6 : Math.sin(walk) * 0.5,
                             arm2: o.load ? -2.6 : -Math.sin(walk) * 0.5, nod: o.load ? 0.3 : 0 }, t);
            if (o.load) {
              pen.part(g, 'box', [0, 4.2, -1.6], [2.4, 2.8, 1.6], o.load);
              pen.part(g, 'box', [0, 5.9, -0.2], [1.3, 0.14, 2.2], '#6a4a30', { rx: -0.5 });
            }
            if (o.basket) pen.part(g, 'cyl', [0, 6.6, 0], [2.2, 0.8, 2.2], '#c8a060');
            if (role === 'lady' || role === 'lady2') {
              var u = child(g, [1.2, 4.2, 0.3], -0.25, 0, -0.15);
              pen.part(u, 'box', [0, 1.6, 0], [0.12, 3.4, 0.12], '#3a3a3a');
              pen.part(u, 'cone', [0, 3.5, 0], [4.2, 1.2, 4.2], role === 'lady' ? '#2a2a3a' : '#c4402e');
            }
            if (kora) {
              var w = child(g, [1.3, 3.4, 0.8], 0, t * 6, 0);
              pen.part(w, 'cyl', [0, 0.6, 0], [0.6, 0.7, 0.6], '#e8b23a', { m: 'metal' });
            }
          }
        }
      };
    });

    // ---- the school's swings, children swinging high
    Rigs.register('zigzag_swings', function (spec) {
      var n = spec.n || 3;
      return {
        radius: 30,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var x = spec.p[0] - 4 + i * 4;
            var sw = Math.sin(t * 2.2 + i * 1.9) * (0.5 + 0.2 * i);
            var f = child(frame([x, spec.p[1], spec.p[2]], 0), [0, 0, 0], sw, 0, 0);
            pen.rod(Rigs.point(f, [-0.7, 0, 0]), Rigs.point(f, [-0.7, -5.2, 0]), 0.08, '#3a3a3a');
            pen.rod(Rigs.point(f, [0.7, 0, 0]), Rigs.point(f, [0.7, -5.2, 0]), 0.08, '#3a3a3a');
            pen.part(f, 'box', [0, -5.3, 0], [1.8, 0.2, 0.8], '#6a4a30');
            if (i !== 1) {
              var kid = child(f, [0, -5.3, 0], 0, 0, 0, 0.6);
              person(pen, kid, { top: i ? '#2f4a8a' : '#8a2a2a', legs: '#2f4a8a', skin: '#f5cd30', arm: -2.6, arm2: -2.6,
                                 hat: '#c4281c' }, t);
            }
          }
        }
      };
    });

    // ---- the town's cows, wandering the street as they please
    Rigs.register('zigzag_cows', function (spec, ctx) {
      var W = (spec.w || 30) / 2, D = (spec.d || 16) / 2;
      return global.Fauna.Herd(spec, ctx, {
        kind: 'cow', n: spec.n || 2, seed: 5,
        area: [spec.p[0] - W, spec.p[0] + W, spec.p[2] - D, spec.p[2] + D], margin: 3, spread: Math.min(W, D)
      });
    });

    // ---- banks of cloud drifting through the valleys below
    Rigs.register('zigzag_clouds', function (spec) {
      var a = spec.p, b = spec.q || spec.p, s = spec.s || 1;
      return {
        radius: 400, at: [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2],
        draw: function (pen, t) {
          var u = (Math.sin(t * 0.008 + (spec.seed || 0) * 2.1) + 1) / 2;
          var c = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
          for (var k = 0; k < 6; k++) {
            var ox = (hash(k + (spec.seed || 0) * 7) - 0.5) * 70 * s, oz = (hash(k * 3 + 1) - 0.5) * 30 * s;
            var r = (24 + hash(k * 5 + 2) * 20) * s;
            pen.part(frame([c[0] + ox, c[1] + Math.sin(t * 0.1 + k) * 1.5, c[2] + oz], 0), 'sph', [0, 0, 0],
                     [r * 1.6, r * 0.5, r], '#fbf6f4', { a: 0.42 });
          }
        }
      };
    });
  }

  // ===================================================== arrival scene
  /* Dawn over the hills.  The snows catch the first pink light above a
     sea of cloud; tea terraces step down the hillside in stripes; and the
     little blue engine climbs the zig-zag -- up the first leg, into the
     headshunt, a stop, the points thrown with a clank, and back it goes up
     the middle leg, smoke rolling, then forward again up the last.  A monk
     blows the long horn from a roof; prayer flags flutter across the top;
     and the name comes down on a station board, the height painted under
     it. */
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, lerp = K.lerp, outBack = K.outBack, outCubic = K.outCubic, inOut = K.inOut;
    var dot = K.dot, additive = K.additive, between = K.between, rgba = K.rgba, fitSize = K.fitSize;

    // the Z on the hillside, in stage pixels: leg 1, headshunt, leg 2, headshunt, leg 3
    var ZP = { a: [180, 760], p1: [1080, 640], s1: [1230, 622], p2: [330, 520], s2: [190, 506], e: [1500, 360] };

    function along(a, b, k) { return [lerp(a[0], b[0], k), lerp(a[1], b[1], k)]; }
    /* Where the train is at time t: [x, y, heading (1 right, -1 left), moving] */
    function trainAt(t) {
      if (t < 0.4) return [ZP.a[0], ZP.a[1], 1, 0];
      if (t < 1.7) { var k = inOut(seg(t, 0.4, 1.7)); var q = along(ZP.a, ZP.s1, k); return [q[0], q[1], 1, 1]; }
      if (t < 2.5) return [ZP.s1[0], ZP.s1[1], 1, 0];                       // waiting for the points
      if (t < 3.7) {
        var k2 = inOut(seg(t, 2.5, 3.7)), q2 = k2 < 0.14 ? along(ZP.s1, ZP.p1, k2 / 0.14) : along(ZP.p1, ZP.s2, (k2 - 0.14) / 0.86);
        return [q2[0], q2[1], 1, 1];
      }
      if (t < 4.0) return [ZP.s2[0], ZP.s2[1], 1, 0];
      var k3 = inOut(seg(t, 4.0, 6.6)), q3 = k3 < 0.1 ? along(ZP.s2, ZP.p2, k3 / 0.1) : along(ZP.p2, ZP.e, (k3 - 0.1) / 0.9);
      return [q3[0], q3[1], 1, 1];
    }

    function engine(ctx, x, y, s, t, moving) {
      ctx.save();
      ctx.translate(x, y);
      ctx.scale(s, s);
      ctx.fillStyle = '#2f5aa8';
      ctx.fillRect(-46, -40, 64, 26);            // the saddle tank
      ctx.fillRect(-62, -62, 26, 48);            // the cab
      ctx.fillStyle = '#1e2430';
      ctx.fillRect(-66, -68, 34, 7);
      ctx.fillRect(4, -64, 10, 26);               // the stack
      ctx.fillRect(0, -70, 18, 7);
      ctx.fillStyle = '#e8b23a';
      ctx.fillRect(-20, -48, 10, 8);              // the dome
      ctx.fillRect(-46, -20, 70, 4);
      ctx.fillStyle = '#ffeaa0';
      ctx.fillRect(-58, -56, 12, 12);             // the cab window, lit
      ctx.fillStyle = '#c4402e';
      for (var w = 0; w < 3; w++) {
        ctx.beginPath(); ctx.arc(-40 + w * 26, -6, 10, 0, K.TAU); ctx.fill();
      }
      ctx.strokeStyle = 'rgba(255,255,255,0.4)'; ctx.lineWidth = 2;
      for (var w2 = 0; w2 < 3; w2++) {
        var a = moving ? t * 10 + w2 : w2;
        ctx.beginPath(); ctx.moveTo(-40 + w2 * 26, -6); ctx.lineTo(-40 + w2 * 26 + Math.cos(a) * 9, -6 + Math.sin(a) * 9); ctx.stroke();
      }
      ctx.restore();
    }

    Intro.register('rr_zigzag', {
      name: 'Cloud Tea Zigzag',
      tagline: 'Throw the points at every reversal -- or throw theirs back.',
      accent: '#ffb0c8',
      cues: [[0.15, 'rr_zigzag_horn', 0.7], [0.5, 'rr_zigzag_whistle', 0.6], [0.6, 'rr_chug', 0.4], [1.2, 'rr_chug', 0.4],
             [2.2, 'rr_zigzag_points', 0.9], [2.55, 'rr_chug', 0.45], [3.2, 'rr_chug', 0.45], [4.0, 'rr_zigzag_whistle', 0.6],
             [4.2, 'rr_chug', 0.5], [4.4, 'rr_zigzag_ding', 0.6], [4.9, 'slam', 0.25]],
      shakes: [[4.9, 4, 0.25]],
      tagY: 470, tagAt: 5.1,
      setup: function (r) {
        var d = { peaks: [], clouds: [], flags: [], puffs: [], rows: [] };
        var x = -80;
        while (x < VW + 100) {
          var w = between(r, 180, 360);
          d.peaks.push({ x: x, w: w, h: between(r, 200, 380) });
          x += w * between(r, 0.5, 0.8);
        }
        for (var i = 0; i < 22; i++) d.clouds.push({ x: r() * (VW + 400) - 200, y: between(r, 400, 470), s: between(r, 60, 140), v: between(r, 6, 18) });
        for (i = 0; i < 34; i++) d.flags.push({ c: i % 5, ph: r() * 6 });
        for (i = 0; i < 46; i++) d.puffs.push({ at: i * 0.13, life: between(r, 1.2, 2.0), r: between(r, 10, 20) });
        return d;
      },
      draw: function (ctx, t, d) {
        var sky = ctx.createLinearGradient(0, 0, 0, 520);
        sky.addColorStop(0, '#3a4a9a');
        sky.addColorStop(0.5, '#c07aa8');
        sky.addColorStop(1, '#ffd0a8');
        ctx.fillStyle = sky;
        ctx.fillRect(0, 0, VW, 522);
        var rise = seg(t, 0, 6);
        additive(ctx, function () { dot(ctx, '#ffe0b0', 1240, 430 - rise * 60, 320, 0.5, 220); });
        // the snows, catching the dawn
        d.peaks.forEach(function (pk, i) {
          var base = 470;
          ctx.fillStyle = i % 2 ? '#7a7aa8' : '#6a6a9a';
          ctx.beginPath(); ctx.moveTo(pk.x, base); ctx.lineTo(pk.x + pk.w / 2, base - pk.h); ctx.lineTo(pk.x + pk.w, base); ctx.fill();
          var glow = 0.5 + 0.5 * seg(t, 0.2, 3.0);
          ctx.fillStyle = rgba('#ffd8e8', 0.55 + 0.4 * glow);
          ctx.beginPath(); ctx.moveTo(pk.x + pk.w * 0.32, base - pk.h * 0.64); ctx.lineTo(pk.x + pk.w / 2, base - pk.h);
          ctx.lineTo(pk.x + pk.w * 0.68, base - pk.h * 0.64); ctx.lineTo(pk.x + pk.w * 0.55, base - pk.h * 0.7);
          ctx.lineTo(pk.x + pk.w * 0.45, base - pk.h * 0.6); ctx.fill();
        });
        // the sea of cloud
        d.clouds.forEach(function (c) {
          var cx = ((c.x + t * c.v) % (VW + 400)) - 200;
          ctx.fillStyle = 'rgba(255,240,240,0.85)';
          ctx.beginPath(); ctx.ellipse(cx, c.y, c.s, c.s * 0.32, 0, 0, K.TAU); ctx.fill();
        });
        // the hill and its terraces of tea
        ctx.fillStyle = '#3e7a34';
        ctx.beginPath(); ctx.moveTo(0, VH); ctx.lineTo(0, 470); ctx.quadraticCurveTo(700, 300, 1600, 330); ctx.lineTo(1600, VH); ctx.fill();
        for (var row = 0; row < 18; row++) {
          var y = 470 + row * 26;
          ctx.strokeStyle = row % 2 ? '#5aa846' : '#4e9a40';
          ctx.lineWidth = 9;
          ctx.beginPath();
          for (var xx = 0; xx <= VW; xx += 40) {
            var yy = y - (xx / VW) * (150 - row * 4) + Math.sin(xx / 90 + row) * 4;
            if (xx === 0) ctx.moveTo(xx, yy); else ctx.lineTo(xx, yy);
          }
          ctx.stroke();
        }
        // the Z of track
        ctx.lineCap = 'round';
        [[ZP.a, ZP.s1], [ZP.p1, ZP.s2], [ZP.p2, ZP.e]].forEach(function (lg) {
          ctx.strokeStyle = '#6a5a48'; ctx.lineWidth = 16;
          ctx.beginPath(); ctx.moveTo(lg[0][0], lg[0][1]); ctx.lineTo(lg[1][0], lg[1][1]); ctx.stroke();
          ctx.strokeStyle = '#9a9690'; ctx.lineWidth = 3;
          ctx.beginPath(); ctx.moveTo(lg[0][0], lg[0][1] - 4); ctx.lineTo(lg[1][0], lg[1][1] - 4); ctx.stroke();
        });
        // the points lever at the first reversal, thrown at 2.2
        var thrown = seg(t, 2.0, 2.3);
        ctx.save(); ctx.translate(ZP.p1[0] + 40, ZP.p1[1] + 34);
        ctx.fillStyle = '#4a4642'; ctx.fillRect(-18, -8, 36, 14);
        ctx.rotate(-0.6 + thrown * 1.2);
        ctx.fillStyle = '#d8d8dc'; ctx.fillRect(-3, -54, 6, 52);
        ctx.fillStyle = thrown > 0.5 ? '#4ae05a' : '#e83a2a';
        ctx.beginPath(); ctx.arc(0, -56, 8, 0, K.TAU); ctx.fill();
        ctx.restore();
        // the smoke, then the train
        var tr = trainAt(t);
        d.puffs.forEach(function (pf) {
          var age = t - pf.at;
          if (age < 0 || age > pf.life) return;
          var at = trainAt(pf.at), k = age / pf.life;
          ctx.fillStyle = 'rgba(240,240,236,' + (0.7 * (1 - k)).toFixed(3) + ')';
          ctx.beginPath(); ctx.arc(at[0] + 4 - k * 40, at[1] - 70 - k * 90, pf.r * (1 + k * 2), 0, K.TAU); ctx.fill();
        });
        engine(ctx, tr[0], tr[1], 1.0, t, tr[3]);
        for (var c2 = 1; c2 < 3; c2++) {
          ctx.fillStyle = c2 % 2 ? '#2f5aa8' : '#e8dcc0';
          ctx.fillRect(tr[0] - 70 - c2 * 66, tr[1] - 44, 60, 34);
          ctx.fillStyle = '#ffe8a8';
          ctx.fillRect(tr[0] - 64 - c2 * 66, tr[1] - 38, 14, 10); ctx.fillRect(tr[0] - 40 - c2 * 66, tr[1] - 38, 14, 10);
        }
        // the monk and his long horn on the roof at the right
        ctx.fillStyle = '#f2eee4'; ctx.fillRect(1300, 560, 260, 140);
        ctx.fillStyle = '#8a2630'; ctx.fillRect(1290, 548, 280, 16);
        ctx.fillStyle = '#e8b23a'; ctx.beginPath(); ctx.moveTo(1280, 548); ctx.lineTo(1430, 470); ctx.lineTo(1580, 548); ctx.fill();
        var blow = seg(t, 0.1, 0.6) * (1 - seg(t, 3.0, 3.6));
        ctx.save(); ctx.translate(1390, 470);
        ctx.fillStyle = '#8a2630'; ctx.fillRect(-14, -50, 28, 50);
        ctx.fillStyle = '#f5cd30'; ctx.fillRect(-10, -74, 20, 22);
        ctx.rotate(-0.25 - blow * 0.25);
        ctx.fillStyle = '#d8b050';
        ctx.beginPath(); ctx.moveTo(6, -62); ctx.lineTo(-230, -40); ctx.lineTo(-236, -20); ctx.lineTo(6, -56); ctx.fill();
        ctx.restore();
        // the flags across the top
        for (var f = 0; f < d.flags.length; f++) {
          var fx = 20 + f * 46, fy = 40 + Math.sin(f / 33 * Math.PI) * 50;
          var flap = Math.sin(t * 5 + d.flags[f].ph) * 8;
          ctx.fillStyle = ['#2f6ad8', '#f4f4f0', '#d8302a', '#3aa84a', '#f2c42a'][d.flags[f].c];
          ctx.beginPath(); ctx.moveTo(fx, fy); ctx.lineTo(fx + 38, fy + 2); ctx.lineTo(fx + 36 + flap, fy + 44); ctx.lineTo(fx + flap * 0.6, fy + 42); ctx.fill();
        }
        ctx.strokeStyle = '#e8e0d0'; ctx.lineWidth = 2;
        ctx.beginPath();
        for (var g = 0; g <= 34; g++) { var gx = 20 + g * 46, gy = 40 + Math.sin(g / 33 * Math.PI) * 50; if (g) ctx.lineTo(gx, gy); else ctx.moveTo(gx, gy); }
        ctx.stroke();
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'Cloud Tea Zigzag').toUpperCase();
        var k = outBack(seg(t, 4.6, 5.1), 1.4);
        if (k <= 0) return;
        var swing = Math.sin(t * 4) * 0.03 * Math.max(0, 1 - seg(t, 5.1, 6.4));
        ctx.save();
        ctx.translate(800, 200 - (1 - k) * 260);
        ctx.rotate(swing);
        ctx.strokeStyle = '#3a3a3a'; ctx.lineWidth = 4;
        ctx.beginPath(); ctx.moveTo(-380, -60); ctx.lineTo(-360, 0); ctx.moveTo(380, -60); ctx.lineTo(360, 0); ctx.stroke();
        var w = 900, h = 170;
        ctx.fillStyle = '#1e1e1e'; ctx.fillRect(-w / 2 - 8, -8, w + 16, h + 16);
        ctx.fillStyle = '#f2c83a'; ctx.fillRect(-w / 2, 0, w, h);
        var size = fitSize(ctx, name, 'bold #px ' + HEAVY, 92, w - 80, 0.04);
        ctx.font = 'bold ' + size + 'px ' + HEAVY;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#1e1e1e';
        ctx.fillText(name, 0, h * 0.42);
        ctx.font = 'bold 30px ' + HEAVY;
        ctx.fillText('HEIGHT ABOVE MEAN SEA LEVEL  7407 FT', 0, h * 0.82);
        ctx.textAlign = 'left';
        for (var q = 0; q < 15; q++) {
          ctx.fillStyle = ['#2f6ad8', '#f4f4f0', '#d8302a', '#3aa84a', '#f2c42a'][q % 5];
          var fl = Math.sin(t * 6 + q) * 4;
          ctx.fillRect(-w / 2 + 14 + q * 60, -30 + fl * 0.2, 40, 24 + fl);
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
    function track(k, x0, z0, x1, z1, y) {
      var len = Math.hypot(x1 - x0, z1 - z0), yaw = Math.atan2(x1 - x0, z1 - z0);
      k.box([(x0 + x1) / 2, y + 0.16, (z0 + z1) / 2], [5.6, 0.3, len], '#8a7a66', { r: [0, yaw, 0] });
      var n = Math.floor(len / 3.2);
      for (var i = 0; i < n; i++) {
        var f = (i + 0.5) / n;
        k.box([x0 + (x1 - x0) * f, y + 0.37, z0 + (z1 - z0) * f], [4.8, 0.14, 0.9], '#5e4630', { r: [0, yaw, 0] });
      }
      var rx = Math.cos(yaw) * 1.6, rz = -Math.sin(yaw) * 1.6;
      k.box([(x0 + x1) / 2 + rx, y + 0.53, (z0 + z1) / 2 + rz], [0.36, 0.18, len], '#8c8a86', { r: [0, yaw, 0], m: 'metal' });
      k.box([(x0 + x1) / 2 - rx, y + 0.53, (z0 + z1) / 2 - rz], [0.36, 0.18, len], '#8c8a86', { r: [0, yaw, 0], m: 'metal' });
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
    Thumbs.registerWorld('rr_zigzag', {
      sky: { top: '#4f6cc0', horizon: '#ffd0b4', sun: [0.7, 0.2, -0.5], clouds: 0.8, tint: '#ffe8d8' },
      camera: [[-34, 30, 78], [8, 4, 12], 50],
      build: function (parts, k) {
        // the terraced hillside: tiers of tea stepping up to the north
        k.box([0, -0.3, 70], [220, 0.6, 60], '#3f8a38', { st: 1 });
        k.box([0, 1.6 / 2, 37], [220, 1.6, 6], '#2f7232', { st: 1 });
        for (var tier = 0; tier < 8; tier++) {
          var y = (tier + 2) * 1.6, zf = 34 - tier * 9 - (tier ? 4 : 0);
          var depth = tier ? 9 : 13;
          k.box([0, y / 2, zf - depth / 2], [220, y, depth], tier % 2 ? '#3f8a38' : '#2f7232', { st: 1 });
          for (var b = 0; b < 16; b++) {
            if ((b + tier) % 4 === 0 || (tier < 3 && b > 4 && b < 12)) continue;
            k.shape('sph', [-96 + b * 13 + (tier % 2) * 5, y + 0.5, zf - 6], [8, 1.6, 3], tier % 3 ? '#5aa846' : '#4e9a40');
          }
        }
        k.box([0, 14.4 / 2, -82], [220, 14.4, 60], '#3f8a38', { st: 1 });
        // the Z: the lower leg into the headshunt (the cart waiting at its
        // buffer), the leg out climbing back onto the terrace above
        track(k, -100, 26, 22, 26, 3.2);
        track(k, 22, 26, 48, 26, 3.2);
        var run = Math.hypot(26, 17), pitch = Math.atan2(3.2, run), yaw = Math.atan2(-26, -17);
        k.box([9, 3.2 + 1.6 + 0.16, 17.5], [5.6, 0.3, run + 1], '#8a7a66', { r: [-pitch, yaw, 0] });
        for (var sl = 0; sl < 9; sl++) {
          var fz = (sl + 0.5) / 9;
          k.box([22 - 26 * fz, 3.2 + 3.2 * fz + 0.37, 26 - 17 * fz], [4.8, 0.14, 0.9], '#5e4630', { r: [-pitch, yaw, 0] });
        }
        for (var rs = -1; rs <= 1; rs += 2) {
          k.box([9 + Math.cos(yaw) * 1.6 * rs, 4.8 + 0.53, 17.5 - Math.sin(yaw) * 1.6 * rs], [0.36, 0.18, run + 1], '#8c8a86',
                { r: [-pitch, yaw, 0], m: 'metal' });
        }
        track(k, -4, 9, -100, 9, 6.4);
        k.box([50, 3.2 + 1.5, 26], [2.0, 3.0, 6.4], '#5a3a22');
        k.box([50, 3.2 + 3.5, 26], [2.4, 1.0, 7.2], '#8a2630');
        k.box([50, 3.2 + 4.4, 26], [0.8, 0.8, 0.8], '#ff3a2a', { m: 'neon' });
        cart(k, 42, 3.2, 26, Math.PI / 2, RED);
        // the points lever, a player throwing it, the target disc gone green
        k.box([26, 3.2 + 0.6, 33], [2.4, 1.2, 1.2], '#4a4642', { m: 'metal' });
        k.box([27.0, 3.2 + 2.6, 33], [0.3, 3.2, 0.3], '#d8d8dc', { r: [0, 0, -0.6], m: 'metal' });
        k.shape('sph', [28.0, 3.2 + 4.0, 33], [0.8, 0.8, 0.8], '#4ae05a', { m: 'neon' });
        k.player(23.6, 33.6, 1.3, { anim: 'idle', time: 0.2, wear: cap(RED) });
        k.box([31, 3.2 + 3.5, 33], [0.5, 7.0, 0.5], '#3a3a3e', { m: 'metal' });
        k.shape('cyl', [31, 3.2 + 8.4, 33], [2.6, 0.2, 2.6], '#3ad04a', { r: [Math.PI / 2, Math.PI / 2, 0] });
        k.player(34, 22, -1.6, { anim: 'run', time: 0.4, wear: cap(BLUE) });
        k.player(36, 30, -2.2, { anim: 'idle', time: 0.6, wear: cap(RED) });
        k.player(-20, 30, 1.6, { anim: 'run', time: 0.1, wear: cap(RED) });
        // the pointsman's hut
        k.box([12, 3.2 + 3.0, 34], [6, 6, 6], '#f2eee4');
        k.box([12, 3.2 + 6.3, 34], [6.8, 0.6, 6.8], '#c4402e');
        // the chorten and the monastery up the hill, prayer flags
        k.box([-30, 8.6, -30], [10, 1.2, 10], '#f2eee4');
        k.shape('sph', [-30, 12.4, -30], [6, 5.6, 6], '#f2eee4');
        k.box([-30, 15.6, -30], [2.6, 2, 2.6], GOLDC);
        k.shape('cone', [-30, 18.6, -30], [1.6, 4, 1.6], GOLDC);
        k.box([30, 16, -46], [26, 12, 16], '#f2eee4');
        k.box([30, 21, -37.8], [26.4, 2, 0.4], '#8a2630');
        k.box([30, 22.8, -46], [28, 1.2, 18], '#8a2630');
        k.box([30, 25.6, -46], [12, 4.4, 8], GOLDC, { m: 'metal' });
        var cols = ['#2f6ad8', '#f4f4f0', '#d8302a', '#3aa84a', '#f2c42a'];
        for (var f = 0; f < 22; f++) {
          var u = f / 21;
          k.box([-30 + u * 60, 19 - Math.sin(u * Math.PI) * 3, -30 - u * 8], [0.1, 1.0, 1.4], cols[f % 5]);
        }
        // the snows and the cloud
        k.shape('cone', [-40, 40, -170], [130, 150, 100], '#8a8aa8');
        k.shape('cone', [-40, 88, -170], [50, 56, 38], '#fbe4ec');
        k.shape('cone', [60, 30, -190], [120, 120, 90], '#7a7a9a');
        k.shape('cone', [60, 70, -190], [44, 44, 32], '#fbe4ec');
        for (var c = 0; c < 6; c++) k.shape('sph', [-80 + c * 32, 20 + (c % 2) * 3, -100], [40, 10, 22], '#fbf6f4', { a: 0.85 });
        k.shape('cone', [-46, 6, 6], [6, 12, 6], '#2e5a3c');
        k.shape('cone', [-52, 5, 16], [5, 10, 5], '#2e5a3c');
      }
    });
  }
})(window);
