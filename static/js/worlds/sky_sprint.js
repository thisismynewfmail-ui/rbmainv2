/* Sky Sprint -- the Game View half of the obstacle-course race
   (app/game/worlds/sky_sprint.py).

   The server keeps the score, the checkpoints and the power-ups; this
   moves your own body the way the course moves everybody's: the jump pads
   and the jelly throw you up, the belts carry you, the speed strips fling
   you, the wind leans on you on the bridges, and the hammers and the
   sweepers knock you flying (a laser sends you back to your checkpoint --
   that one is the server's to do, told by a message).  Bots are moved by
   the same rules on the server, from the same four clocks it sends here
   many times a second, so the hammer you see swing is the one that hits
   them.

   It draws whatever moves: the sweepers in each place's style (steel
   girders, candy canes with a lollipop on the end, neon bars, bamboo with a
   lantern), the hammers, the laser beams, the belts' stripes, the jelly's
   wobble, a warning flash on a tile about to blink out and its ghost while
   it is gone, the power-ups turning on their spots, the gusts across a
   bridge, and a beam on your next checkpoint.

   Each place's twist: the Foundry's belts run backwards (and its hammers
   swing faster), Candy Clouds' sugar rush, Neon Grid's drop (the beat
   doubles) and the Jade Temple's typhoon.

   The newer machinery, the same way: turntables carry you round (the
   hammer clock turns them), updrafts lift you up their column, bumpers
   throw you off them, rollers -- balls, barrels, boulders, snowballs --
   come rolling across the line on the laser clock and knock you flying,
   crushers slam down on the hammer clock and flame jets burst on the beat
   (either: the server sends you back to your checkpoint, told by a
   message), bubbles of low gravity float every jump, and logs roll in
   their gaps (belts).  And each course's moving scenery (extra.rigs: the
   rigs of sky_sprint_rigs.js, plunder_bay_rigs.js and rail_rivals_rigs.js).

   The arrival scenes are registered at the bottom. */
(function (global) {
  'use strict';
  var Arena = global.Arena || { register: function () {} };

  var TEAM = { red: '#e8463a', blue: '#3a8ae8' };
  var TEAM_LIGHT = { red: '#ff8a7a', blue: '#8ac4ff' };
  var POWERS = {
    spring: { name: 'SPRING SHOES', colour: '#7aea5a', line: 'You jump higher' },
    rocket: { name: 'A ROCKET', colour: '#ff8a3a', line: 'Press E to blast off' },
    feather: { name: 'A FEATHER', colour: '#f4f0ff', line: 'You fall slowly' },
    shield: { name: 'A BUBBLE', colour: '#8ad8ff', line: 'Nothing can knock you about' }
  };
  var TWISTS = {
    reverse: { warn: 'THE BELTS ARE GRINDING', warnSub: 'Everything is about to run backwards...',
               on: 'REVERSE!', onSub: 'The belts run backwards and the hammers swing faster',
               off: 'The belts run true again', colour: '#ffb35a', chip: 'REVERSED' },
    sugar_rush: { warn: 'SUGAR INCOMING', warnSub: 'The candy is kicking in...',
                  on: 'SUGAR RUSH!', onSub: 'Everybody runs faster and jumps higher',
                  off: 'The sugar wears off', colour: '#ff7ac8', chip: 'SUGAR RUSH' },
    drop: { warn: 'THE BEAT IS BUILDING', warnSub: 'Wait for the drop...',
            on: 'THE DROP!', onSub: 'The tiles blink twice as fast and the lasers sweep faster',
            off: 'The beat settles down', colour: '#3ad8ff', chip: 'THE DROP' },
    typhoon: { warn: 'THE WIND IS RISING', warnSub: 'Hold on to something...',
               on: 'TYPHOON!', onSub: 'A gale blows across every bridge without a break',
               off: 'The typhoon passes', colour: '#9ae8c8', chip: 'TYPHOON' },
    multiball: { warn: 'BALL SAVE LIT', warnSub: 'The table is loading up...',
                 on: 'MULTIBALL!', onSub: 'The balls come twice as often and the bumpers kick harder',
                 off: 'Back to one ball', colour: '#ff4ad8', chip: 'MULTIBALL' },
    midnight: { warn: 'THE CLOCK IS STRIKING', warnSub: 'Eleven... twelve...',
                on: 'MIDNIGHT!', onSub: 'The gears and the pendulums race',
                off: 'The clockwork slows', colour: '#e8c060', chip: 'MIDNIGHT' },
    full_burn: { warn: 'THE BURNERS ARE ROARING', warnSub: 'Mind your eyebrows...',
                 on: 'FULL BURN!', onSub: 'The updrafts lift harder and the flames fire twice as often',
                 off: 'The burners settle', colour: '#ff9a3a', chip: 'FULL BURN' },
    gravity_off: { warn: 'GRAVITY GENERATOR FAILING', warnSub: 'Hold on to the floor...',
                   on: 'GRAVITY FAILURE!', onSub: 'Everybody floats -- every jump goes twice as far',
                   off: 'Gravity is back on', colour: '#8ad8ff', chip: 'NO GRAVITY' },
    eclipse: { warn: 'THE SUN IS DARKENING', warnSub: 'The temple wakes...',
               on: 'ECLIPSE!', onSub: 'The crushers and the boulders quicken in the dark',
               off: 'The sun comes back', colour: '#ffb84a', chip: 'ECLIPSE' },
    dragon_wakes: { warn: 'THE DRAGON STIRS', warnSub: 'Something big is waking up...',
                    on: 'THE DRAGON WAKES!', onSub: 'The flames fire twice as often',
                    off: 'The dragon dozes off', colour: '#ff5a3a', chip: 'DRAGON AWAKE' },
    flash_flood: { warn: 'THE RIVER IS RISING', warnSub: 'Hear that roar upstream?',
                   on: 'FLASH FLOOD!', onSub: 'The logs roll nearly twice as fast',
                   off: 'The river runs calm', colour: '#5ab8e8', chip: 'FLOOD' },
    broadside: { warn: 'ENEMY FLEET OFF THE BOW', warnSub: 'The Black Squadron is running out its guns...',
                 on: 'BROADSIDE!', onSub: 'Cannonballs are flying across the decks -- jump them!',
                 off: 'The Black Squadron reloads', colour: '#ff7a3a', chip: 'BROADSIDE' },
    crescendo: { warn: 'THE ORCHESTRA IS SWELLING', warnSub: 'Louder... faster...',
                 on: 'CRESCENDO!', onSub: 'The notes are called twice as fast and the hammers race',
                 off: 'The music softens', colour: '#ff7ac8', chip: 'CRESCENDO' },
    swarm: { warn: 'THE HIVE IS HUMMING', warnSub: 'Something has upset the bees...',
             on: 'THE SWARM!', onSub: 'Bees swarm across the decks -- jump them -- and the honey rises faster',
             off: 'The bees settle down', colour: '#ffb020', chip: 'THE SWARM' },
    storm: { warn: 'THE BAROMETER IS FALLING', warnSub: 'Somebody has left the storm valve open...',
             on: 'THE STORM!', onSub: 'Hail bounces across the decks -- jump it -- and the rain tank fills faster',
             off: 'The storm blows over', colour: '#5a7ad8', chip: 'THE STORM' },
    fee_fi_fo_fum: { warn: 'FEE... FI... FO...', warnSub: 'The ground is shaking -- the giant is awake...',
                     on: 'FEE-FI-FO-FUM!', onSub: 'The giant stamps on the clouds -- mind his boots -- and the boots kick faster',
                     off: 'The giant nods off again', colour: '#8ad84a', chip: 'FEE-FI-FO-FUM' },
    dice_roll: { warn: 'SOMEBODY IS SHAKING THE DICE', warnSub: 'Rattle... rattle... rattle...',
                 on: 'THE DICE ROLL!', onSub: 'Giant dice tumble across the boards -- jump them -- and the rooks charge faster',
                 off: 'The dice settle', colour: '#ffd23a', chip: 'DICE ROLL' },
    deep_freeze: { warn: 'THE AIR IS GROWING COLD', warnSub: 'The ice queen draws a breath...',
                   on: 'DEEP FREEZE!', onSub: 'Every floor on the course is ice -- you slide everywhere',
                   off: 'The floors thaw', colour: '#5ad8ff', chip: 'DEEP FREEZE' },
    witching_hour: { warn: 'THE CLOCK IS STRIKING TWELVE', warnSub: 'Something is stirring in the crypt...',
                     on: 'THE WITCHING HOUR!', onSub: 'Ghosts swoop across the bridges and the mirrors lie more often',
                     off: 'The ghosts fade away', colour: '#8a5ad8', chip: 'WITCHING HOUR' },
    avalanche: { warn: 'THE MOUNTAIN RUMBLES', warnSub: 'Look up the slope...',
                 on: 'AVALANCHE!', onSub: 'The snowballs come twice as often',
                 off: 'The snow settles', colour: '#d8f0ff', chip: 'AVALANCHE' }
  };
  // keep these in step with app/game/worlds/sky_sprint.py
  var SPRING_SCALE = 1.3, SUGAR_JUMP = 1.15, SUGAR_SPEED = 1.3, BOOST_SCALE = 2.2;
  var FEATHER_GRAVITY = 0.42;
  var SWEEP_KNOCK = 32, HAMMER_KNOCK = 40, KNOCK_UP = 16, KNOCK_FOR = 0.55, HIT_COOL = 0.7;
  var WIND_MAX = 16;          // the most a gust carries a person, who steers against it
  var CRUMBLE_AFTER = 0.6, CRUMBLE_BACK = 2.6;
  var HEIGHT = 5.4;
  // the lollipop on the end of a Candy sweeper's arm (LOLLY_* in sky_sprint.py)
  var LOLLY = { at: -0.9, up: 0.4, r: 1.7, t: 0.5 };
  // the newer machinery (keep in step with sky_sprint.py)
  var BUMP_UP = 12, ROLL_KNOCK = 36, ROLL_UP = 14, MULTIBALL_BUMP = 1.4, FULL_BURN_LIFT = 1.35;
  var GRAVITY_OFF = 0.55, FLOOD_BELTS = 1.8;

  function rgb(hex) {
    var n = parseInt(String(hex).slice(1), 16);
    return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
  }
  function esc(text) {
    return String(text == null ? '' : text).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function now() { return performance.now() / 1000; }
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function ordinal(n) {
    var s = ['th', 'st', 'nd', 'rd'], v = n % 100;
    return n + (s[(v - 20) % 10] || s[v] || s[0]);
  }
  function inRect(rect, p, pad) {
    pad = pad || 0;
    return rect[0] - pad <= p[0] && p[0] <= rect[1] + pad && rect[2] - pad <= p[2] && p[2] <= rect[3] + pad;
  }

  // ======================================================== the motion
  // The same formulas as app/game/worlds/sky_sprint.py: keep them in step.
  function hammerAngle(h, t) {
    var a = 2 * Math.PI / h.period * t + h.ph;
    return [h.amp * Math.sin(a), Math.cos(a) >= 0 ? 1 : -1];
  }
  function hammerHead(h, t) {
    var ang = hammerAngle(h, t);
    var s = Math.sin(ang[0]) * h.len, c = Math.cos(ang[0]) * h.len;
    var p = h.pivot;
    return { p: h.axis === 'x' ? [p[0] + s, p[1] - c, p[2]] : [p[0], p[1] - c, p[2] + s],
             theta: ang[0], going: ang[1] };
  }
  function hammerHit(h, t, pos) {
    var head = hammerHead(h, t), hp = head.p;
    var sx = h.head[0], sy = h.head[1], sz = h.head[2];
    if (Math.abs(pos[0] - hp[0]) > sx / 2 + 1.2 || Math.abs(pos[2] - hp[2]) > sz / 2 + 0.9) return null;
    if (pos[1] > hp[1] + sy / 2 || pos[1] + HEIGHT < hp[1] - sy / 2) return null;
    return h.axis === 'x' ? [head.going, 0] : [0, head.going];
  }
  function sweeperHit(sw, t, pos) {
    var c = sw.c, bar = c[1] + sw.h, half = sw.t / 2;
    var lolly = sw.look === 'lolly', head = bar + LOLLY.up;
    var top = lolly ? Math.max(bar + half, head + LOLLY.r) : bar + half;
    var low = lolly ? Math.min(bar - half, head - LOLLY.r) : bar - half;
    if (pos[1] > top || pos[1] + HEIGHT < low) return null;
    var dx = pos[0] - c[0], dz = pos[2] - c[2];
    if (Math.hypot(dx, dz) > sw.r + (lolly ? LOLLY.at + LOLLY.r + 1.0 : 1.4)) return null;
    var turn = sw.ph + sw.w * t, sign = sw.w >= 0 ? 1 : -1;
    for (var k = 0; k < sw.arms; k++) {
      var a = turn + k * 2 * Math.PI / sw.arms;
      var ux = Math.cos(a), uz = Math.sin(a);
      var along = dx * ux + dz * uz, across = -dx * uz + dz * ux;
      // the bar
      if (along >= -1.2 && along <= sw.r + 1.2 && Math.abs(across) < half + 1.3 &&
          pos[1] <= bar + half && pos[1] + HEIGHT >= bar - half) return [-uz * sign, ux * sign];
      // the lollipop on its end: a disc stood on edge across the arm's way
      if (lolly && Math.abs(across) < LOLLY.t / 2 + 1.3) {
        var offAlong = Math.max(0, Math.abs(along - (sw.r + LOLLY.at)) - 1.0);
        var offUp = Math.max(0, pos[1] - head, head - (pos[1] + HEIGHT));
        if (Math.hypot(offAlong, offUp) < LOLLY.r) return [-uz * sign, ux * sign];
      }
    }
    return null;
  }
  function laserBeam(lz, t) {
    var k = Math.sin(2 * Math.PI * t / lz.period + lz.ph);
    return [[lz.a[0] + lz.move[0] * k, lz.a[1] + lz.move[1] * k, lz.a[2] + lz.move[2] * k],
            [lz.b[0] + lz.move[0] * k, lz.b[1] + lz.move[1] * k, lz.b[2] + lz.move[2] * k]];
  }
  function laserHit(lz, t, pos) {
    var ab = laserBeam(lz, t), a = ab[0], b = ab[1];
    if (!(pos[1] - 0.2 < a[1] && a[1] < pos[1] + HEIGHT)) return false;
    var vx = b[0] - a[0], vz = b[2] - a[2], l2 = vx * vx + vz * vz;
    var f = l2 < 1e-6 ? 0 : Math.max(0, Math.min(1, ((pos[0] - a[0]) * vx + (pos[2] - a[2]) * vz) / l2));
    return Math.hypot(pos[0] - (a[0] + vx * f), pos[2] - (a[2] + vz * f)) < 1.3;
  }
  function blinkPhase(spec, beat) {
    var x = (beat + spec.ph) % spec.period;
    if (x < 0) x += spec.period;
    return x / spec.period;
  }
  function windNow(spec, t) {
    var k = Math.sin(2 * Math.PI * t / spec.period + spec.ph);
    return Math.max(0, (k - 0.25) / 0.75);
  }

  function turntablePush(tt, rate, pos) {
    var dx = pos[0] - tt.c[0], dz = pos[2] - tt.c[2];
    if (Math.hypot(dx, dz) > tt.r || Math.abs(pos[1] - tt.c[1]) > 0.5) return null;
    var w = tt.w * rate;
    return [-w * dz, w * dx];
  }
  function inUpdraft(ud, pos) {
    return inRect(ud.rect, pos) && pos[1] > ud.y - 1 && pos[1] < ud.top;
  }
  function bumperHit(bm, pos) {
    if (pos[1] > bm.c[1] + bm.h || pos[1] + HEIGHT < bm.c[1]) return null;
    var dx = pos[0] - bm.c[0], dz = pos[2] - bm.c[2], d = Math.hypot(dx, dz);
    if (d > bm.r + 1.25) return null;
    return d < 1e-3 ? [1, 0] : [dx / d, dz / d];
  }
  function rollerBall(rl, t) {
    var u = (((t + rl.ph) % rl.period) + rl.period) % rl.period / rl.travel;
    if (u > 1) return null;
    var a = rl.a, b = rl.b;
    return { p: [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + rl.r, a[2] + (b[2] - a[2]) * u], u: u };
  }
  function rollerHit(rl, t, pos) {
    var ball = rollerBall(rl, t);
    if (!ball) return null;
    var c = ball.p, r = rl.r;
    if (pos[1] > c[1] + r || pos[1] + HEIGHT < c[1] - r) return null;
    if (Math.hypot(pos[0] - c[0], pos[2] - c[2]) > r + 1.1) return null;
    var dx = rl.b[0] - rl.a[0], dz = rl.b[2] - rl.a[2], d = Math.hypot(dx, dz) || 1;
    return [dx / d, dz / d];
  }
  function crusherDrop(cr, t) {
    var u = (((t + cr.ph) % cr.period) + cr.period) % cr.period / cr.period, up = cr.up, f;
    if (u < 0.55) return up;
    if (u < 0.62) { f = (u - 0.55) / 0.07; return up * (1 - f * f); }
    if (u < 0.74) return 0;
    f = (u - 0.74) / 0.26;
    return up * f * f * (3 - 2 * f);
  }
  function crusherHit(cr, t, pos) {
    if (!inRect(cr.rect, pos, 0.6)) return false;
    var bottom = cr.y + crusherDrop(cr, t);
    return pos[1] + 5.0 > bottom && pos[1] < bottom + cr.t;
  }
  function flamesPhase(fl, beat) {
    return ((((beat + fl.ph) % fl.period) + fl.period) % fl.period) / fl.period;
  }
  function flamesHit(fl, beat, pos) {
    return flamesPhase(fl, beat) < fl.on && inRect(fl.rect, pos, 0.3) && pos[1] > fl.y - 0.6 && pos[1] < fl.y + fl.h - 1;
  }
  function lowgScale(zones, pos) {
    for (var i = 0; i < zones.length; i++) {
      var z = zones[i];
      if (inRect(z.rect, pos) && pos[1] >= z.y0 && pos[1] <= z.y1) return z.g;
    }
    return 1;
  }

  // ===================================================== the newest kit
  // Cannons, ziplines and slides, carriers (swings, trapezes, lifts),
  // portals, colour floors, punchers, ice and tides: the same formulas as
  // app/game/worlds/sky_obstacles.py -- keep them in step.
  var HANG = 6.6, CANNON_FUSE = 0.8, CANNON_G = 62, LAND_CLEAR = 0.4, SWING_DOCK = 0.985;
  var ICE_GRIP = 30, ICE_DRAG = 7, FREEZE_GRIP = 40, PUNCH_KNOCK = 44, PUNCH_UP = 14, PORTAL_COOL = 0.9;
  function clamp01(f) { return f < 0 ? 0 : (f > 1 ? 1 : f); }
  function smooth(f) { f = clamp01(f); return f * f * (3 - 2 * f); }
  function phaseOf(t, period, ph) {
    var x = ((t + (ph || 0)) % period) / period;
    return x < 0 ? x + 1 : x;
  }
  function inZone(zone, zy, pos) { return inRect(zone, pos) && pos[1] - zy > -1.2 && pos[1] - zy < 1.6; }
  function lerp3(a, b, f) { return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f]; }

  // ---- ziplines (and slides)
  function zipPoints(z) {
    if (z._pts) return z._pts;
    var pts = [];
    if (z.path) pts = z.path.map(function (p) { return p.slice(); });
    else {
      var a = z.a, b = z.b, sag = z.sag || 0, n = 12;
      for (var k = 0; k <= n; k++) {
        var f = k / n;
        pts.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f - 4 * sag * f * (1 - f), a[2] + (b[2] - a[2]) * f]);
      }
    }
    var lens = [0];
    for (var i = 1; i < pts.length; i++) {
      lens.push(lens[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]));
    }
    z._pts = pts; z._lens = lens;
    return pts;
  }
  function zipLength(z) { zipPoints(z); return z._lens[z._lens.length - 1]; }
  function zipTime(z) { return zipLength(z) / z.speed + (z.ease === undefined ? 0.5 : z.ease) / 2; }
  function zipAt(z, s) {
    var pts = zipPoints(z), lens = z._lens, L = lens[lens.length - 1];
    s = Math.max(0, Math.min(L, s));
    for (var k = 1; k < pts.length; k++) {
      if (s <= lens[k] || k === pts.length - 1) {
        var seg = Math.max(1e-6, lens[k] - lens[k - 1]), f = (s - lens[k - 1]) / seg, p = pts[k - 1], q = pts[k];
        return { p: lerp3(p, q, f), d: [(q[0] - p[0]) / seg, (q[1] - p[1]) / seg, (q[2] - p[2]) / seg] };
      }
    }
    return { p: pts[pts.length - 1].slice(), d: [0, 0, 1] };
  }
  function zipRider(z, tau) {
    var v = z.speed, ease = z.ease === undefined ? 0.5 : z.ease, s, speed;
    if (tau < ease) { s = v * tau * tau / (2 * ease); speed = v * tau / ease; }
    else { s = v * (tau - ease / 2); speed = v; }
    var at = zipAt(z, s), hang = z.hang === undefined ? HANG : z.hang;
    return { p: [at.p[0], at.p[1] - hang, at.p[2]], v: [at.d[0] * speed, at.d[1] * speed, at.d[2] * speed],
             done: s >= zipLength(z), d: at.d };
  }
  function zipRelease(z) {
    var d = zipAt(z, zipLength(z)).d, flat = Math.hypot(d[0], d[2]) || 1, hop = z.hop === undefined ? 6 : z.hop;
    return { p: z.land.slice(), v: [d[0] / flat * hop, 4, d[2] / flat * hop] };
  }

  // ---- cannons
  function cannonYaw(c, hc) {
    return c.amp ? c.yaw + c.amp * Math.sin(2 * Math.PI * hc / c.period + (c.ph || 0)) : c.yaw;
  }
  function cannonMuzzle(c, yaw) {
    var L = c.barrel || 4, cp = Math.cos(c.pitch);
    return [c.p[0] + Math.sin(yaw) * cp * L, c.p[1] + Math.sin(c.pitch) * L - 2.7, c.p[2] + Math.cos(yaw) * cp * L];
  }
  function cannonVelocity(c, yaw) {
    var cp = Math.cos(c.pitch);
    return [Math.sin(yaw) * cp * c.speed, Math.sin(c.pitch) * c.speed, Math.cos(yaw) * cp * c.speed];
  }
  function cannonFlight(c, yaw) {
    var m = cannonMuzzle(c, yaw), vy = cannonVelocity(c, yaw)[1], g = c.g || CANNON_G;
    var drop = m[1] - (c.land_y + LAND_CLEAR);
    return (vy + Math.sqrt(Math.max(0, vy * vy + 2 * g * drop))) / g;
  }
  function cannonRider(c, yaw, tau) {
    var m = cannonMuzzle(c, yaw), v = cannonVelocity(c, yaw), g = c.g || CANNON_G, end = cannonFlight(c, yaw);
    var done = tau >= end;
    tau = Math.min(tau, end);
    return { p: [m[0] + v[0] * tau, m[1] + v[1] * tau - 0.5 * g * tau * tau, m[2] + v[2] * tau],
             v: [v[0], v[1] - g * tau, v[2]], done: done };
  }
  function cannonRelease(c, yaw) {
    var r = cannonRider(c, yaw, cannonFlight(c, yaw));
    return { p: r.p, v: [r.v[0] * 0.12, -6, r.v[2] * 0.12] };
  }

  // ---- carriers
  function shuttleU(cr, x) {
    var d = cr.dwell === undefined ? 0.2 : cr.dwell;
    if (x < d) return 0;
    if (x < 0.5) return smooth((x - d) / (0.5 - d));
    if (x < 0.5 + d) return 1;
    return 1 - smooth((x - 0.5 - d) / (0.5 - d));
  }
  function carrierDeck(cr, hc) {
    var x = phaseOf(hc, cr.period, cr.ph);
    if (cr.kind === 'swing') {
      var th = cr.amp * Math.sin(2 * Math.PI * x), up = cr.inverted ? 1 : -1;
      return [cr.c[0] + cr.u[0] * cr.len * Math.sin(th), cr.c[1] + up * cr.len * Math.cos(th), cr.c[2] + cr.u[1] * cr.len * Math.sin(th)];
    }
    var u = shuttleU(cr, x), a = cr.a, b = cr.b, via = cr.via;
    if (!via) return lerp3(a, b, u);
    var w = 1 - u;
    return [0, 1, 2].map(function (i) { return w * w * a[i] + 2 * w * u * via[i] + u * u * b[i]; });
  }
  function carrierDocked(cr, hc) {
    var x = phaseOf(hc, cr.period, cr.ph);
    if (cr.kind === 'swing') {
      var s = Math.sin(2 * Math.PI * x);
      return [s < -SWING_DOCK, s > SWING_DOCK];
    }
    var d = cr.dwell === undefined ? 0.2 : cr.dwell;
    return [x < d - 0.02, x >= 0.5 && x < 0.5 + d - 0.02];
  }
  function carrierDir(cr) {
    if (cr.u) return cr.u;
    var dx = cr.b[0] - cr.a[0], dz = cr.b[2] - cr.a[2], d = Math.hypot(dx, dz) || 1;
    return [dx / d, dz / d];
  }
  function carrierRider(cr, hc, spread) {
    var p = carrierDeck(cr, hc), u = carrierDir(cr), hang = cr.hang || 0;
    return [p[0] - u[1] * (spread || 0), p[1] - hang + 0.05, p[2] + u[0] * (spread || 0)];
  }

  // ---- portals
  function portalDest(pt, bt) {
    if (pt.alt && phaseOf(bt, pt.period, pt.ph) >= (pt.on === undefined ? 0.5 : pt.on)) {
      return { p: pt.alt.slice(), yaw: pt.alt_yaw === undefined ? (pt.yaw || 0) : pt.alt_yaw, ok: false };
    }
    return { p: pt.dest.slice(), yaw: pt.yaw || 0, ok: true };
  }
  function inPortal(pt, pos) {
    return Math.hypot(pos[0] - pt.c[0], pos[2] - pt.c[2]) < (pt.r || 2) && pos[1] - pt.c[1] > -1 && pos[1] - pt.c[1] < 2.5;
  }

  // ---- colour floors
  function colourOf(seed, k, n) {
    var h = (k * 1103515245 + seed * 12345 + 1013904223) % 2147483648;
    return Math.floor(h / 256) % n;
  }
  function colourState(cf, bt) {
    var P = cf.period, x = ((bt + (cf.ph || 0)) % P + P) % P, k = Math.floor((bt + (cf.ph || 0)) / P);
    var colour = colourOf(cf.seed || 0, k, cf.n);
    if (x < P - cf.warn - cf.drop) return { s: 0, c: colour, left: P - cf.warn - cf.drop - x };
    if (x < P - cf.drop) return { s: 1, c: colour, left: P - cf.drop - x };
    return { s: 2, c: colour, left: P - x };
  }

  // ---- punchers
  function puncherExt(pu, hc) {
    var x = phaseOf(hc, pu.period, pu.ph);
    if (x < 0.5) return 0;
    if (x < 0.62) return -0.12 * Math.sin(Math.PI * (x - 0.5) / 0.12);
    if (x < 0.67) return (x - 0.62) / 0.05;
    if (x < 0.8) return 1;
    return 1 - smooth((x - 0.8) / 0.2);
  }
  function puncherBox(pu, e) {
    var o = pu.o, d = pu.dir, front = Math.max(0, e) * pu.reach, back = front - (pu.depth || 2);
    var w = pu.w, lift = pu.lift === undefined ? 0.4 : pu.lift;
    var ax = o[0] + d[0] * back, az = o[2] + d[1] * back, bx = o[0] + d[0] * front, bz = o[2] + d[1] * front;
    var cx = -d[1] * w / 2, cz = d[0] * w / 2;
    var xs = [ax + cx, ax - cx, bx + cx, bx - cx], zs = [az + cz, az - cz, bz + cz, bz - cz];
    return [[Math.min.apply(null, xs), o[1] + lift, Math.min.apply(null, zs)],
            [Math.max.apply(null, xs), o[1] + lift + pu.h, Math.max.apply(null, zs)]];
  }
  function puncherHit(pu, hc, pos) {
    var x = phaseOf(hc, pu.period, pu.ph);
    if (!(x >= 0.62 && x < 0.8)) return null;
    var e = puncherExt(pu, hc);
    if (e < 0.1) return null;
    var b = puncherBox(pu, e), lo = b[0], hi = b[1];
    if (hi[0] < pos[0] - 1.2 || lo[0] > pos[0] + 1.2 || hi[2] < pos[2] - 0.9 || lo[2] > pos[2] + 0.9) return null;
    if (hi[1] < pos[1] || lo[1] > pos[1] + HEIGHT) return null;
    return [pu.dir[0], pu.dir[1]];
  }

  // ---- tides
  function tideLevel(td, bt) {
    var x = phaseOf(bt, td.period, td.ph), f;
    if (x < 0.4) f = 0;
    else if (x < 0.55) f = smooth((x - 0.4) / 0.15);
    else if (x < 0.8) f = 1;
    else if (x < 0.95) f = 1 - smooth((x - 0.8) / 0.15);
    else f = 0;
    return td.lo + (td.hi - td.lo) * f;
  }
  function tideHit(td, bt, pos) {
    return inRect(td.rect, pos, 0.3) && pos[1] < tideLevel(td, bt) - 0.4 && pos[1] > td.lo - 8;
  }

  // ---- ice
  function iceUnder(zones, pos) {
    for (var i = 0; i < zones.length; i++) {
      if (inRect(zones[i].rect, pos) && Math.abs(pos[1] - zones[i].y) < 0.6) return zones[i];
    }
    return null;
  }
  function iceVelocity(last, want, grip, dt) {
    if (Math.abs(want[0]) < 1e-3 && Math.abs(want[1]) < 1e-3) {
      var speed = Math.hypot(last[0], last[1]);
      if (speed < 1e-3) return [0, 0];
      var k = Math.max(0, speed - ICE_DRAG * dt) / speed;
      return [last[0] * k, last[1] * k];
    }
    var dx = want[0] - last[0], dz = want[1] - last[1], gap = Math.hypot(dx, dz), step = grip * dt;
    if (gap <= step) return [want[0], want[1]];
    return [last[0] + dx * step / gap, last[1] + dz * step / gap];
  }

  // ==================================================== the machine shop
  /* A course's own machines: kinds of obstacle that only it has.  How they
     work is told in app/game/worlds/sky_machines.py -- what of one is solid at
     a moment, what it does to a body, where it carries one -- and the course's
     own script (static/js/worlds/sky_sprint/<course>.js) says the same again
     here, and what it looks like:

       SkySprint.machine('drum', {
         clock: 'beat',                           // as the Python class
         boxes: function (s, t, w) {},            // [[lo, hi], ...]
         touch: function (s, t, b, w) {},         // effects, or null
         ride: function (s, r, age, t, w) {},     // [feet, velocity, done]
         draw: function (pen, s, t, w, cars) {},  // a rigs Pen; cars: its boxes now
         hit: function (s, what, api) {},         // it did something to somebody
         back: 'Drummed off! Back to your checkpoint'
       });

     The names, the arguments and what comes back are the Python's, so a
     formula is written once and read across; SkySprint.kit is what they are
     written with, function for function (path_at there is pathAt here).
     Everything else is this plugin's: it stands you on what moves, shoves you
     out of its way, does what ``touch`` says, takes you on a ride and stands
     everybody else where they really are.

       SkySprint.look('roller', 'meteor', function (pen, s, m) {})
           a look of the course's own for any of the machinery every course
           has ("look=" on the piece): see ``ownLook`` for what m holds.  A
           plain list or object instead of a function is a palette for the
           kinds that have one.
       SkySprint.on('geyser_blew', function (msg, api) {})
           what the course's rules tell() everybody, and everything the race
           itself does (cp, bonk, twist...: ``messages`` below).  'use' is E:
           hand back true when it is the course's rules it is meant for

     Every course's script is on the page at once, and two courses may well
     have a drum each: what a script registers goes on its own course's shelf,
     which is the name of the file it is in, and is found from that course
     only.  (The tools run one course's script by itself, with no file to its
     name: that goes on the common shelf, with the stock movers.) */
  var SHELVES = {};
  function shelf(course) { return SHELVES[course] || (SHELVES[course] = { machines: {}, looks: {}, heard: {} }); }
  function myShelf() {
    var script = global.document && global.document.currentScript;
    var at = /\/worlds\/sky_sprint\/([a-z0-9_]+)\.js/.exec((script && script.src) || '');
    return shelf(at ? at[1] : '');
  }
  var MACHINES = shelf('').machines;
  var RUN_BODY = { w: 2.4, h: HEIGHT, d: 1.8 };
  var FEET = 0.3, STEP = 2.1, LEAP = 120, NUDGE = 0.6;
  var CLOCK_KEYS = { hazard: 'ht', hammer: 'hc', laser: 'lc', beat: 'bt' };

  function cycleOf(t, period, ph) { return Math.floor((t + (ph || 0)) / period); }
  function lerpAll(a, b, f) { return a.map(function (v, i) { return v + (b[i] - v) * f; }); }
  function pick(seed, k, n) {
    var h = (k * 1103515245 + seed * 12345 + 1013904223) % 2147483648;
    return Math.floor((h < 0 ? h + 2147483648 : h) / 256) % n;
  }
  function chance(seed, k) { return pick(seed, k, 65536) / 65536; }
  function slab(x, top, z, w, d, h) {
    h = h === undefined ? 1.2 : h;
    return [[x - w / 2, top - h, z - d / 2], [x + w / 2, top, z + d / 2]];
  }
  function block(x, y, z, w, h, d) { return [[x - w / 2, y - h / 2, z - d / 2], [x + w / 2, y + h / 2, z + d / 2]]; }
  function dist3(a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); }
  function pathLength(points, closed) {
    var total = 0;
    for (var i = 0; i < points.length - (closed ? 0 : 1); i++) total += dist3(points[i], points[(i + 1) % points.length]);
    return total;
  }
  function pathAt(points, s, closed) {
    var legs = points.length - (closed ? 0 : 1);
    if (closed) { var whole = pathLength(points, true); s = ((s % whole) + whole) % whole; }
    s = Math.max(0, s);
    for (var n = 0; n < legs; n++) {
      var p = points[n], q = points[(n + 1) % points.length], d = dist3(p, q);
      if (s <= d || n === legs - 1) {
        var f = d > 1e-9 ? Math.min(1, s / d) : 0;
        return [lerpAll(p, q, f), [(q[0] - p[0]) / (d || 1), (q[1] - p[1]) / (d || 1), (q[2] - p[2]) / (d || 1)]];
      }
      s -= d;
    }
    return [points[0].slice(), [0, 0, 1]];
  }
  function timetable(length, stops, speed, dwell, t) {
    if (!stops || !stops.length) return speed * t;
    var runs = [], whole = 0;
    for (var k = 0; k < stops.length; k++) {
      var nxt = k + 1 < stops.length ? stops[k + 1] : stops[0] + length;
      runs.push([stops[k], nxt - stops[k], dwell + (nxt - stops[k]) / speed * 1.5]);
      whole += runs[k][2];
    }
    var x = ((t % whole) + whole) % whole;
    for (var r = 0; r < runs.length; r++) {
      if (x < runs[r][2]) return runs[r][0] + (x < dwell ? 0 : runs[r][1] * smooth((x - dwell) / (runs[r][2] - dwell)));
      x -= runs[r][2];
    }
    return stops[0];
  }

  // the stock movers (Wheel and Track in sky_machines.py)
  MACHINES.wheel = {
    clock: 'hammer', label: 'the wheel',
    angle: function (s, t) {
      var turn = (t + (s.ph || 0)) / s.period * s.n, rest = s.dwell || 0;
      if (rest) { var whole = Math.floor(turn); turn = whole + smooth((turn - whole - rest) / (1 - rest)); }
      return 2 * Math.PI * turn / s.n * (s.dir === undefined ? 1 : s.dir);
    },
    boxes: function (s, t) {
      var out = [], a0 = this.angle(s, t);
      for (var k = 0; k < s.n; k++) {
        var a = a0 + 2 * Math.PI * k / s.n, along = Math.cos(a) * s.r, up = Math.sin(a) * s.r - (s.drop || 0);
        out.push((s.axis || 'x') === 'x' ? slab(s.p[0] + along, s.p[1] + up, s.p[2], s.car[0], s.car[2], s.car[1])
          : slab(s.p[0], s.p[1] + up, s.p[2] + along, s.car[0], s.car[2], s.car[1]));
      }
      return out;
    }
  };
  MACHINES.track = {
    clock: 'hammer', label: 'the moving decks',
    along: function (s, t, k) {
      var whole = s._len || (s._len = pathLength(s.path_ps, !!s.closed));
      t += s.ph || 0;
      var lead = s.stops ? timetable(whole, s.stops, s.speed, s.dwell === undefined ? 2 : s.dwell, t) : s.speed * t;
      var x = (lead - k * (s.gap || whole / s.n)) % whole;
      return x < 0 ? x + whole : x;
    },
    boxes: function (s, t) {
      var out = [];
      for (var k = 0; k < s.n; k++) {
        var p = pathAt(s.path_ps, this.along(s, t, k), !!s.closed)[0];
        var up = s.bob ? s.bob[0] * Math.sin(2 * Math.PI * (t / s.bob[1] + k * 0.37)) : 0;
        out.push(slab(p[0], p[1] + up, p[2], s.car[0], s.car[2], s.car[1]));
      }
      return out;
    }
  };

  function standingOn(pos, car) {
    return !!car && Math.abs(pos[1] - car[1][1]) <= FEET && car[1][0] > pos[0] - RUN_BODY.w / 2 && car[0][0] < pos[0] + RUN_BODY.w / 2 &&
      car[1][2] > pos[2] - RUN_BODY.d / 2 && car[0][2] < pos[2] + RUN_BODY.d / 2;
  }
  function isOver(pos, car) {
    return car[0][0] <= pos[0] && pos[0] <= car[1][0] && car[0][2] <= pos[2] && pos[2] <= car[1][2];
  }
  /* How far a solid carried whoever is on it between two moments, or null:
     it went (or came round to its beginning) from under them. */
  function shifted(was, now2, dt) {
    if (!was || !now2) return null;
    var d = [(now2[0][0] + now2[1][0] - was[0][0] - was[1][0]) / 2, now2[1][1] - was[1][1],
             (now2[0][2] + now2[1][2] - was[0][2] - was[1][2]) / 2];
    return Math.hypot(d[0], d[1], d[2]) <= LEAP * dt + 1 ? d : null;
  }
  function insideOf(pos, car, skin) {
    var hw = RUN_BODY.w / 2, hd = RUN_BODY.d / 2;
    skin = skin === undefined ? 0.02 : skin;
    return car[1][0] > pos[0] - hw + skin && car[0][0] < pos[0] + hw - skin && car[1][1] > pos[1] + 0.05 + skin &&
      car[0][1] < pos[1] + HEIGHT - skin && car[1][2] > pos[2] - hd + skin && car[0][2] < pos[2] + hd - skin;
  }
  /* A solid on the move has come into a body: which way does it give?  (shove
     in sky_machines.py.)  ``fixed`` is the course without the machines:
     { blocked(x, y, z), move(pos, vel, dt) }. */
  function shove(pos, air, car, speed, fixed, dt) {
    if (!insideOf(pos, car)) return '';
    var lo = car[0], hi = car[1], hw = RUN_BODY.w / 2, hd = RUN_BODY.d / 2;
    var up = hi[1] - pos[1], down = pos[1] + HEIGHT - lo[1], middle = isOver(pos, car), rising = speed[1] > 1;
    // (over your head a moment ago, and coming down: however far it got)
    var falling = speed[1] < -1 && lo[1] - speed[1] * dt > pos[1] + HEIGHT / 2;
    if (!falling && ((middle && up <= STEP + 0.5) || (up <= NUDGE && !(rising && !middle)))) {
      if (fixed.blocked(pos[0], hi[1] + 0.02, pos[2])) return 'squash';
      pos[1] = hi[1];
      return 'up';
    }
    var ways = [[pos[0] + hw - lo[0], -1, 0], [hi[0] - pos[0] + hw, 1, 0], [pos[2] + hd - lo[2], 0, -1], [hi[2] - pos[2] + hd, 0, 1]];
    ways.sort(function (a, b) { return a[0] - b[0]; });
    if (falling || down < ways[0][0]) {
      if (!air || fixed.blocked(pos[0], pos[1] - down - 0.02, pos[2])) return 'squash';
      pos[1] -= down + 0.02;
      return 'down';
    }
    fixed.move(pos, [ways[0][1] * (ways[0][0] + 0.01) / dt, 0, ways[0][2] * (ways[0][0] + 0.01) / dt], dt);
    return insideOf(pos, car, 0.1) ? 'squash' : 'side';
  }

  /* Somebody on a deck that is going up has their head under the edge of
     something: in toward the middle of it, if that is clear (draw_in). */
  function drawIn(pos, car, fixed) {
    var cx = (car[0][0] + car[1][0]) / 2, cz = (car[0][2] + car[1][2]) / 2, far = Math.hypot(cx - pos[0], cz - pos[2]);
    for (var step = 1; step < 11; step++) {
      var f = far > 1e-6 ? Math.min(1, step * 0.2 / far) : 1, x = pos[0] + (cx - pos[0]) * f, z = pos[2] + (cz - pos[2]) * f;
      if (!fixed.blocked(x, car[1][1], z)) { pos[0] = x; pos[2] = z; return true; }
      if (f >= 1) break;
    }
    return false;
  }

  global.SkySprint = {
    machine: function (kind, def) { myShelf().machines[kind] = def; },
    look: function (what, name, value) { myShelf().looks[what + ':' + name] = value; },
    on: function (what, fn) {
      var heard = myShelf().heard;
      (heard[what] || (heard[what] = [])).push(fn);
    },
    machines: MACHINES,
    kit: { TAU: Math.PI * 2, HEIGHT: HEIGHT, clamp01: clamp01, smooth: smooth, inRect: inRect, phase: phaseOf, cycle: cycleOf,
           lerp: lerpAll, pick: pick, chance: chance, slab: slab, block: block, pathLength: pathLength, pathAt: pathAt,
           timetable: timetable, dist: dist3, hash: hash }
  };

  function plugin(arena) {
    var client = arena.client;
    var course = '';              // whose shelf to look on first (the machine shop)
    var ss = {};                  // the race's state (pts, cps, done, racers, hurry, twist...)
    var ax = {};                  // the snapshot extra: clocks, progress, power spots
    var ex = {}, pts = {};
    var cps = [], pads = [], boosts = [], spots = [];
    var clk = { have: false, at: 0, ht: 0, hc: 0, lc: 0, bt: 0, rate: [1, 1, 1, 1] };
    var loc = { ht: 0, hc: 0, lc: 0, bt: 0 };
    var twist = { kind: '', on: false };
    var beltOff = [];
    var boostUntil = 0, carry = null, hitAt = -9, zapAt = -9, padAt = -9, shakeUntil = 0;
    var pw = {};                  // kind -> when it runs out
    var hurryUntil = 0;
    var wobbles = {};             // jelly pad index -> when it was bounced
    var creaks = {};              // crumble key -> when it began to creak
    var fellAt = {};              // crumble key -> when it went
    var flames = {};              // player id -> rockets burning until
    var lastRole = '', lastSide = '', sideAt = 0;
    var veil = null;
    var bumpAt = {};              // bumper id -> when it last fired
    var landed = {};              // crusher id -> the cycle it last hit the deck in
    var letGo = {}, smashed = {};   // roller id -> the cycle it was last let go / smashed in
    var liftAt = -9, spinOn = false, burnAt = -9;
    // the newest kit: the ride you are on, the last portal you took, your
    // slide on the ice, the cannons just fired, the portals just used
    var ride = null, teleAt = -9, slide = null, iceSaid = false, booms = {}, flashes = [];
    // the course's moving scenery (sky_sprint_rigs.js, plunder_bay_rigs.js, rail_rivals_rigs.js)
    var rigs = [];
    var rigCtx = {
      players: function () {
        var out = [];
        if (client.myId && client.local && client.local.alive !== false) {
          out.push({ id: client.myId, pos: client.local.pos, team: client.myTeam, me: true });
        }
        Object.keys(client.players || {}).forEach(function (id) {
          var pl = client.players[id];
          if (pl && pl.pos && pl.alive !== false && String(id) !== String(client.myId)) out.push({ id: id, pos: pl.pos, team: pl.team });
        });
        return out;
      },
      viewer: function () {
        var cam = client.cameraPosition ? client.cameraPosition() : null;
        var at = cam && cam.eye ? cam.eye : client.local.pos;
        var yaw = client.local.yaw || 0, pitch = client.local.pitch || 0, cp = Math.cos(pitch);
        return { eye: at, dir: [Math.sin(yaw) * cp, Math.sin(pitch), Math.cos(yaw) * cp] };
      },
      sound: function (name, at, volume) {
        if (!client.audio || !at) return;
        var v = client.volumeAt ? client.volumeAt(at) : 1;
        client.audio.play(name, { volume: (volume || 1) * v });
      },
      sound2d: function (name, volume) {
        if (client.audio) client.audio.play(name, { volume: volume === undefined ? 1 : volume });
      },
      physics: function () { return client.physics || null; },
      twist: function () { return twist; },
      clocks: function () { return loc; },
      // the course's machinery, so scenery can keep time with it (a
      // conductor calling the note floor's colours, a metronome ticking)
      extra: function () { return ex; },
      // where one of the course's own machines has its boxes now (a lantern
      // hung under a wheel's car), by its id
      cars: function (id) { var it = machineById(id); return it ? it.now : []; }
    };
    function eye() {
      var cam = client.cameraPosition ? client.cameraPosition() : null;
      return cam && cam.eye ? cam.eye : client.local.pos;
    }
    /* A twist's words: the course's own (extra.twist_text) over the stock ones. */
    function twistInfo(kind) {
      var base = TWISTS[kind] || {}, own = (ex.twist === kind && ex.twist_text) || {}, out = {};
      Object.keys(base).forEach(function (k) { out[k] = base[k]; });
      Object.keys(own).forEach(function (k) { out[k] = own[k]; });
      return out;
    }

    function myPos() { return client.local.pos; }
    function inPlay() { return arena.phase === 'active' && !arena.me.out && client.local.alive; }
    function done() { return !!(arena.me.place || 0); }
    function twistOn(kind) { return twist.on && twist.kind === kind; }
    function has(kind) { return (pw[kind] || 0) > now(); }
    function playerPos(id) {
      if (id === client.myId) return myPos();
      var p = client.players[id];
      return p && p.pos ? p.pos : null;
    }
    function playAt(name, pos, vol) {
      var me = myPos();
      var d = pos ? Math.hypot(pos[0] - me[0], pos[1] - me[1], pos[2] - me[2]) : 0;
      var k = Math.max(0, 1 - d / 90);
      if (k > 0.04) client.audio.play(name, { volume: (vol || 1) * k });
    }
    function nameOf(id) {
      if (id === client.myId) return 'You';
      var p = client.players[id];
      return p ? p.name : 'Somebody';
    }

    // ---------------------------------------------------------- the map
    function loadMap(map) {
      var mk = (map && map.markers) || {};
      course = mk.area || '';
      ex = mk.extra || {};
      pts = mk.points || {};
      cps = (pts.cp || []).slice().sort(function (a, b) { return a.i - b.i; });
      pads = pts.pad || [];
      boosts = pts.boost || [];
      spots = pts.power || [];
      beltOff = (ex.belts || []).map(function () { return 0; });
      reset();
      rigs = global.Rigs ? global.Rigs.build(map, rigCtx) : [];
      setShop();
    }

    function reset() {
      ax = {};
      clk.have = false;
      boostUntil = 0; carry = null; hitAt = -9; zapAt = -9; padAt = -9; shakeUntil = 0;
      pw = {}; hurryUntil = 0; wobbles = {}; creaks = {}; fellAt = {}; flames = {};
      bumpAt = {}; landed = {}; liftAt = -9; spinOn = false; burnAt = -9;
      ride = null; teleAt = -9; slide = null; iceSaid = false; booms = {}; flashes = [];
      twist = { kind: ex.twist || '', on: false };
      lastRole = ''; lastSide = '';
      arena.side('');
      setVeil(0, '');
      resetShop();
    }

    function applyState(s) {
      if (!s) return;
      ss = s;
      twist.kind = s.twist || twist.kind;
      twist.on = !!s.on;
      if (s.hurry) hurryUntil = now() + s.hurry;
      roleChip();
    }

    // ---------------------------------------------------------- clocks
    /* The server's four clocks, carried forward from the last snapshot (and
       half a ping on, to where they are now), then eased into so nothing
       on the course ever jumps. */
    function takeClocks() {
      if (ax.ht === undefined) return;
      clk.at = now();
      clk.ht = ax.ht; clk.hc = ax.hc === undefined ? ax.ht : ax.hc;
      clk.lc = ax.lc === undefined ? ax.ht : ax.lc; clk.bt = ax.bt || 0;
      clk.rate = ax.rate || [1, 1, 1, 1];
      if (!clk.have) {
        clk.have = true;
        loc.ht = clk.ht; loc.hc = clk.hc; loc.lc = clk.lc; loc.bt = clk.bt;
      }
    }
    function stepClocks(dt) {
      var r = clk.rate;
      var rates = { ht: 1, hc: r[0] || 1, lc: r[2] || 1, bt: r[1] || 1 };
      var lead = (now() - clk.at) + ((client.net && client.net.ping) || 0) / 2000;
      for (var key in rates) {
        loc[key] += dt * rates[key];
        if (!clk.have) continue;
        var target = clk[key] + Math.min(lead, 1.5) * rates[key];
        var err = target - loc[key];
        if (Math.abs(err) > 0.4) loc[key] = target;
        else loc[key] += err * Math.min(1, dt * 4);
      }
    }

    // ------------------------------------------------- your own body
    function moveScale() {
      var s = 1, t = now(), me = myPos();
      if (boostUntil > t) s *= BOOST_SCALE;
      if (twistOn('sugar_rush')) s *= SUGAR_SPEED;
      (ex.taffy || []).forEach(function (z) {
        if (inRect(z.rect, me) && Math.abs(me[1] - z.y) < 0.8) s *= z.scale || 0.55;
      });
      if (mine) s *= mine.slow;
      return s;
    }
    function jumpScale() {
      return (has('spring') ? SPRING_SCALE : 1) * (twistOn('sugar_rush') ? SUGAR_JUMP : 1);
    }
    function gravityScale() {
      var g = has('feather') && client.local.vel[1] < 0 ? FEATHER_GRAVITY : 1;
      g *= lowgScale(ex.lowg || [], myPos());
      if (twistOn('gravity_off')) g *= GRAVITY_OFF;
      if (mine) g *= mine.pull;
      return g;
    }
    function beltScale() {
      return twistOn('reverse') ? -1 : (twistOn('flash_flood') ? FLOOD_BELTS : 1);
    }

    function knock(local, vx, vy, vz, t, kind) {
      local.vel[1] = Math.max(local.vel[1], vy);
      carry = { v: [vx, vz], until: t + KNOCK_FOR };
      hitAt = t;
      shakeUntil = t + 0.35;
      arena.send(kind || 'hit');
    }

    /* After the client's own step: the course's part in moving you. */
    function afterStep(local, result, dt) {
      // the course's own machines move on, and you with them
      var pinned = shop.length ? stepShop(local, result, dt) : '';
      if (!inPlay()) { carry = null; ride = null; mine = null; return; }
      var t = now(), pos = local.pos;
      if (pinned && t - burnAt > 1.2) { burnAt = t; arena.send('squash'); return; }
      // on a ride (a cannon, a zipline, a swing): it carries you, and
      // nothing else on the course touches you; through a portal: elsewhere
      if ((ride || boardRide(local, t)) && rideStep(local, result, dt, t)) return;
      if (portalStep(local, t)) return;
      pos = local.pos;
      var mx = 0, mz = 0;
      if (shop.length) {
        if (machineTouches(local, result, dt, t)) return;
        mx += mine.push[0]; mz += mine.push[1];
        if (!result.grounded) { mx += leaving[0]; mz += leaving[1]; }
      }
      if (result.grounded) {
        for (var i = 0; i < pads.length; i++) {
          var pad = pads[i];
          if (Math.hypot(pos[0] - pad.p[0], pos[2] - pad.p[2]) < pad.r && Math.abs(pos[1] - pad.p[1]) < 0.7) {
            local.vel[1] = pad.v;
            if (pad.f) carry = { v: [Math.sin(pad.yaw) * pad.f, Math.cos(pad.yaw) * pad.f], until: t + 1.5 };
            result.grounded = false;
            if (t - padAt > 0.3) {
              padAt = t;
              arena.send('pad');
              bounced(i, pad);
            }
            break;
          }
        }
        for (var b = 0; b < boosts.length; b++) {
          var boost = boosts[b];
          var d = Math.hypot(pos[0] - boost.p[0], pos[1] - boost.p[1], pos[2] - boost.p[2]);
          if (d < boost.l / 2 + 0.5) {
            if (boostUntil < t) client.audio.play('ss_whoosh', { volume: 0.7 });
            boostUntil = t + 0.9;
          }
        }
        var sign = beltScale();
        (ex.belts || []).forEach(function (belt) {
          if (inRect(belt.rect, pos) && Math.abs(pos[1] - belt.y) < 0.5) {
            mx += belt.v[0] * sign;
            mz += belt.v[1] * sign;
          }
        });
        var tts = ex.turntables || [], spinning = false;
        for (var q = 0; q < tts.length; q++) {
          var turn = turntablePush(tts[q], (clk.rate && clk.rate[0]) || 1, pos);
          if (turn) { mx += turn[0]; mz += turn[1]; spinning = true; break; }
        }
        if (spinning && !spinOn) arena.send('spin');
        spinOn = spinning;
        (ex.jelly || []).forEach(function (zone) {
          if (inRect(zone.rect, pos) && Math.abs(pos[1] - zone.y) < 0.6) {
            local.vel[1] = zone.v || 46;
            result.grounded = false;
          }
        });
      }
      // ice: your legs only ease you round, and a slide carries on (the
      // step just moved you at its own pace: make that the slide's)
      var iceZone = result.grounded ? iceUnder(ex.ice || [], pos) : null;
      var grip = iceZone ? (iceZone.grip || ICE_GRIP) : (result.grounded && twistOn('deep_freeze') ? FREEZE_GRIP : 0);
      if (!iceZone && result.grounded && mine && mine.grip) grip = mine.grip;
      if (grip) {
        var want = wishVelocity(local);
        var next = iceVelocity(slide || [local.vel[0], local.vel[2]], want, grip, dt);
        mx += next[0] - local.vel[0];
        mz += next[1] - local.vel[2];
        local.vel[0] = next[0];
        local.vel[2] = next[1];
        slide = next;
        if (!iceSaid) { iceSaid = true; arena.send('slide'); }
      } else if (result.grounded) {
        slide = null;
        iceSaid = false;
      }
      // an updraft lifts you up its column
      var uds = ex.updrafts || [];
      for (var u = 0; u < uds.length; u++) {
        if (inUpdraft(uds[u], pos)) {
          var lift = uds[u].lift * (twistOn('full_burn') ? FULL_BURN_LIFT : 1);
          if (local.vel[1] < lift * 0.5 && t - liftAt > 1.0) {
            liftAt = t;
            arena.send('lift');
            client.audio.play('ss_lift', { volume: 0.6 });
          }
          local.vel[1] = Math.max(local.vel[1], lift);
          result.grounded = false;
          break;
        }
      }
      // the wind on the bridges
      var w = windAt(pos);
      if (w) {
        var m = Math.hypot(w[0], w[1]);
        var cap = m > WIND_MAX ? WIND_MAX / m : 1;
        mx += w[0] * cap;
        mz += w[1] * cap;
      }
      if (carry && carry.until > t) { mx += carry.v[0]; mz += carry.v[1]; }
      else carry = null;
      if ((mx || mz) && client.physics) {
        client.physics.move({ pos: local.pos, vel: [mx, 0, mz], size: local.size }, dt);
      }
      // what swings, sweeps and burns
      if (has('shield') || t < hitAt + HIT_COOL) return;
      var hammers = ex.hammers || [];
      for (var h = 0; h < hammers.length; h++) {
        var hit = hammerHit(hammers[h], loc.hc, pos);
        if (hit) {
          knock(local, hit[0] * HAMMER_KNOCK, KNOCK_UP, hit[1] * HAMMER_KNOCK, t);
          result.grounded = false;
          client.audio.play('ss_thwack', { volume: 0.9 });
          return;
        }
      }
      var sweepers = ex.sweepers || [];
      for (var s = 0; s < sweepers.length; s++) {
        var hit2 = sweeperHit(sweepers[s], loc.ht, pos);
        if (hit2) {
          knock(local, hit2[0] * SWEEP_KNOCK, KNOCK_UP, hit2[1] * SWEEP_KNOCK, t);
          result.grounded = false;
          client.audio.play('ss_thwack', { volume: 0.75 });
          return;
        }
      }
      var lasers = ex.lasers || [];
      for (var l = 0; l < lasers.length; l++) {
        if (laserHit(lasers[l], loc.lc, pos) && t - zapAt > 1.2) {
          zapAt = t;
          arena.send('zap');
          return;
        }
      }
      var bumpers = ex.bumpers || [], kick = twistOn('multiball') ? MULTIBALL_BUMP : 1;
      for (var m = 0; m < bumpers.length; m++) {
        var bh = bumperHit(bumpers[m], pos);
        if (bh) {
          var f = bumpers[m].f * kick;
          knock(local, bh[0] * f, BUMP_UP, bh[1] * f, t, 'bump');
          result.grounded = false;
          bumpAt[bumpers[m].id] = t;
          client.audio.play('ss_bumper', { volume: 0.9 });
          return;
        }
      }
      var rollers = ex.rollers || [];
      for (var n = 0; n < rollers.length; n++) {
        if (!live(rollers[n])) continue;
        var rh = rollerHit(rollers[n], loc.lc, pos);
        if (rh) {
          knock(local, rh[0] * ROLL_KNOCK, ROLL_UP, rh[1] * ROLL_KNOCK, t, 'roll');
          result.grounded = false;
          client.audio.play('ss_thwack', { volume: 0.9 });
          return;
        }
      }
      var punchers = ex.punchers || [];
      for (var q = 0; q < punchers.length; q++) {
        if (!live(punchers[q])) continue;
        var ph = puncherHit(punchers[q], loc.hc, pos);
        if (ph) {
          knock(local, ph[0] * PUNCH_KNOCK, PUNCH_UP, ph[1] * PUNCH_KNOCK, t, 'punch');
          result.grounded = false;
          client.audio.play('ss_punch', { volume: 0.95 });
          if (client.particles) client.particles.burst('impact', [pos[0], pos[1] + 3, pos[2]]);
          return;
        }
      }
      if (t - burnAt > 1.2) {
        var crushers = ex.crushers || [];
        for (var c2 = 0; c2 < crushers.length; c2++) {
          if (live(crushers[c2]) && crusherHit(crushers[c2], loc.hc, pos)) { burnAt = t; arena.send('squash'); return; }
        }
        var jets = ex.flames || [];
        for (var j = 0; j < jets.length; j++) {
          if (flamesHit(jets[j], loc.bt, pos)) { burnAt = t; arena.send('burn'); return; }
        }
        var tides = ex.tides || [];
        for (var w2 = 0; w2 < tides.length; w2++) {
          if (tideHit(tides[w2], loc.bt, pos)) { burnAt = t; arena.send('wash'); return; }
        }
      }
    }

    /* A hazard marked ``tw`` only runs while the twist is on. */
    function live(spec) { return !spec.tw || twist.on; }

    /* What your legs are asking for: the keys, the way you face, your pace
       (as client.js works it out). */
    function wishVelocity(local) {
      var k = client.keys || {}, yaw = local.yaw || 0;
      var fwd = (k.forward ? 1 : 0) - (k.back ? 1 : 0), str = (k.right ? 1 : 0) - (k.left ? 1 : 0);
      var wx = Math.sin(yaw) * fwd - Math.cos(yaw) * str, wz = Math.cos(yaw) * fwd + Math.sin(yaw) * str;
      var l = Math.hypot(wx, wz);
      if (l < 1e-3) return [0, 0];
      var speed = ((client.constants && client.constants.walk) || 22) * moveScale() * (k.sprint ? 0.45 : 1);
      return [wx / l * speed, wz / l * speed];
    }

    // ------------------------------------------------- rides and portals
    /* Into a ride's boarding zone: a zipline's trolley or a cannon's breech
       takes you at once, a swing or a lift when it is docked at your edge. */
    function boardRide(local, t) {
      var pos = local.pos, kinds = [['zip', ex.zips], ['cannon', ex.cannons], ['carry', ex.carriers]];
      for (var k = 0; k < kinds.length; k++) {
        var list = kinds[k][1] || [];
        for (var i = 0; i < list.length; i++) {
          var spec = list[i];
          if (!inZone(spec.zone, spec.zy, pos)) continue;
          if (kinds[k][0] === 'carry' && !carrierDocked(spec, loc.hc)[0]) continue;
          var kind = kinds[k][0], length;
          if (kind === 'zip') length = zipTime(spec) + 0.4;
          else if (kind === 'cannon') length = (spec.fuse || CANNON_FUSE) + cannonFlight(spec, spec.yaw) + 1.5;
          else length = spec.period * 0.5 / ((clk.rate && clk.rate[0]) || 1) + 0.6;
          ride = { kind: kind, spec: spec, t0: t, from: pos.slice(), yaw: spec.yaw || 0,
                   spread: kind === 'carry' ? (((client.myId || 0) * 7) % 5 - 2) * 0.7 : 0 };
          arena.send('ride', { r: kind, i: spec.id, d: Math.round(length * 10) / 10 });
          client.audio.play(kind === 'cannon' ? 'ss_load' : (kind === 'zip' ? 'ss_zip' : 'ss_board'), { volume: 0.8 });
          return true;
        }
      }
      return false;
    }

    /* A step of the ride you are on; false once it has let you go (and you
       are your own again this frame). */
    function rideStep(local, result, dt, t) {
      var spec = ride.spec, kind = ride.kind, age = t - ride.t0, pos, vel = [0, 0, 0], done = false;
      if (kind === 'hop') {
        // stepping off a swing onto the far deck
        var f = Math.min(1, age / ride.T);
        pos = lerp3(ride.from, ride.to, f);
        pos[1] += Math.sin(f * Math.PI) * 1.6;
        if (f >= 1) {
          setPos(local, ride.to);
          local.vel = [0, 0, 0];
          ride = null;
          result.grounded = true;
          return true;
        }
        setPos(local, pos);
        local.vel = [0, 0, 0];
        result.grounded = false;
        return true;
      }
      if (kind === 'zip') {
        var zr = zipRider(spec, age);
        pos = zr.p; vel = zr.v; done = zr.done;
      } else if (kind === 'cannon') {
        var fuse = spec.fuse || CANNON_FUSE;
        if (age < fuse) {
          ride.yaw = cannonYaw(spec, loc.hc);
          pos = cannonMuzzle(spec, ride.yaw);
          shakeUntil = Math.max(shakeUntil, t + 0.05);
        } else {
          if (!ride.fired) {
            ride.fired = t;
            ride.yaw = cannonYaw(spec, loc.hc);
            fired(spec, ride.yaw, client.myId);
            arena.send('boom', { c: spec.id, yaw: Math.round(ride.yaw * 1000) / 1000 });
          }
          var cr = cannonRider(spec, ride.yaw, t - ride.fired);
          pos = cr.p; vel = cr.v; done = cr.done;
        }
      } else if (kind === 'own') {
        // one of the course's own: on the machines' clocks, step by step
        ride.age += dt;
        var on = ride.it.k.ride(spec, ride.r, ride.age, machineTime(ride.it), view);
        pos = on[0]; vel = on[1]; done = on[2];
      } else {
        done = carrierDocked(spec, loc.hc)[1];
        pos = carrierRider(spec, loc.hc, ride.spread);
      }
      // let go: a jump off a zipline or a swing (a cannonball is committed)
      if (!done && kind !== 'cannon' && !(kind === 'own' && ride.it.k.held) && age > 0.35 && client.keys && client.keys.jump) {
        local.vel = [vel[0], Math.max(vel[1], 0) + 16, vel[2]];
        if (kind === 'own') {
          arena.send('own', { m: spec.id, e: 'off', d: 1.5 });
          machineHit(ride.it, 'off', client.myId, { jumped: true });
        }
        ride = null;
        arena.send('off');
        return false;
      }
      if (done) {
        if (kind === 'carry') {
          ride = { kind: 'hop', from: pos, to: spec.land.slice(), t0: t, T: 0.32 };
          setPos(local, pos);
          return true;
        }
        if (kind === 'own') {
          setPos(local, pos);
          local.vel = [0, vel[1], 0];
          carry = vel[0] || vel[2] ? { v: [vel[0], vel[2]], until: t + 0.35 } : null;
          arena.send('own', { m: spec.id, e: 'off', d: 1.5 });
          machineHit(ride.it, 'off', client.myId, { jumped: false });
          ride = null;
          result.grounded = false;
          return true;
        }
        var rel = kind === 'zip' ? zipRelease(spec) : cannonRelease(spec, ride.yaw);
        setPos(local, rel.p);
        local.vel = rel.v.slice();
        ride = null;
        result.grounded = false;
        if (kind === 'cannon') client.audio.play('land', { volume: 0.6 });
        return true;
      }
      // eased in from where you stood when it took you
      var ease = Math.min(1, age / 0.22);
      if (ease < 1) pos = lerp3(ride.from, pos, ease);
      setPos(local, pos);
      local.vel = vel;
      result.grounded = kind === 'carry' || (kind === 'own' && !!ride.it.k.stand);
      return true;
    }
    function setPos(local, p) { local.pos[0] = p[0]; local.pos[1] = p[1]; local.pos[2] = p[2]; }

    /* Into a portal: out of its other end (wherever it goes just now). */
    function portalStep(local, t) {
      var portals = ex.portals || [];
      if (!portals.length || t - teleAt < PORTAL_COOL) return false;
      for (var i = 0; i < portals.length; i++) {
        var pt = portals[i];
        if (!inPortal(pt, local.pos)) continue;
        var d = portalDest(pt, loc.bt), from = local.pos.slice();
        // the server hears first, so the jump it is about to see is expected
        arena.send('tele', { i: pt.id, ok: d.ok, from: from.map(round2), to: d.p.map(round2) });
        setPos(local, d.p);
        local.vel = [Math.sin(d.yaw) * 6, 0, Math.cos(d.yaw) * 6];
        local.yaw = d.yaw;
        teleAt = t;
        carry = null; slide = null;
        teleported(pt, from, d.p, d.ok, client.myId);
        if (!d.ok) client.hud.toast('It lied! The portal sent you back', 'bad');
        return true;
      }
      return false;
    }
    function round2(v) { return Math.round(v * 100) / 100; }

    function windAt(pos) {
      var zones = ex.wind || [];
      if (!zones.length) return null;
      var rate = (clk.rate && clk.rate[3]) || 1;
      var wx = 0, wz = 0;
      zones.forEach(function (z) {
        if (!inRect(z.rect, pos) || !(pos[1] - z.y > -1 && pos[1] - z.y < 14)) return;
        var k = twistOn('typhoon') ? 1 : windNow(z, loc.ht);
        wx += z.dir[0] * z.strength * k * rate;
        wz += z.dir[1] * z.strength * k * rate;
      });
      return (wx || wz) ? [wx, wz] : null;
    }

    function bounced(index, pad) {
      if (pad.jelly) {
        wobbles[index] = now();
        playAt('ss_jelly', pad.p, 0.9);
      } else {
        playAt('ss_boing', pad.p, 0.9);
      }
      if (client.particles) client.particles.burst('dust', [pad.p[0], pad.p[1] + 0.3, pad.p[2]]);
    }

    // ---------------------------------------------- the course's own machines
    // (what they are: the machine shop, above; app/game/worlds/sky_machines.py)
    var shop = [];                // { k: its kind, s: its spec, now: its boxes this step }
    var mc = { hazard: 0, hammer: 0, laser: 0, beat: 0 };   // the clocks, step by step
    var steppedAt = -9;
    var under = null;             // the deck you are on: { it, n, at: where on it }
    var leaving = [0, 0];         // the speed it had, which goes with you off it
    var mine = null;              // what the machines do to you just now
    var aboard = {};              // player id -> [machine, box, x, y, z]: who else is on one
    var saidAboard = '', saidAt = 0, launchedAt = -9, putAt = -9;
    var pressing = false;         // E, for one of the machines: until its next step
    var setOff = {};              // machine id -> [state, until]: set off by you, not yet heard back
    var seen = {};                // what each machine's look last did once (view.once)
    /* What a machine is told besides its own clock (View in sky_machines.py):
       w.twist, w.state(s), w.clock('beat') -- and, for its looks only, w.time
       (the wall clock, for whatever idles), w.players() (everybody here) and

         w.once(s, 'boom', k, function (api) {})

       which calls the function when the number k has gone up since the last
       frame: a drum's boom, the puff as a hatch slams, once for each beat
       (k = kit.cycle(t, s.period, s.ph)) and not sixty times. */
    var view = {
      clocks: mc, twist: '', states: {}, time: 0, rates: { hazard: 1, hammer: 1, laser: 1, beat: 1 },
      clock: function (name) { return mc[name || 'hammer']; },
      state: function (s) { var v = view.states[s.id]; return v === undefined ? null : v; },
      players: function () { return rigCtx.players(); },
      once: function (s, name, k, fn) {
        var key = s.id + ':' + name, was = seen[key];
        if (was === undefined || k > was) seen[key] = k;
        if (was !== undefined && k > was && k - was < 3) fn(api);
      }
    };
    /* What a course's script can do about it all: heard events (SkySprint.on),
       a machine's ``hit``. */
    var api = {
      client: client, arena: arena, view: view,
      me: function () { return client.myId; },
      pos: function (id) { return playerPos(id === undefined ? client.myId : id); },
      name: function (id) { return nameOf(id); },
      play: function (name, pos, volume) { playAt(name, pos, volume); },
      burst: function (name, pos, opts) { if (client.particles && pos) client.particles.burst(name, pos, opts); },
      spawn: function (spec) { if (client.particles) client.particles.spawn(spec); },
      shake: function (seconds) { shakeUntil = Math.max(shakeUntil, now() + seconds); },
      toast: function (text, kind) { client.hud.toast(text, kind || ''); },
      banner: function (title, sub, kind, ms) { arena.banner(title, sub, kind, ms); },
      flash: function (colour, ms) { arena.flashScreen(colour, ms); },
      send: function (kind, data) { arena.send(kind, data); },
      machine: function (id) { var it = machineById(id); return it ? it.s : null; },
      cars: function (id) { var it = machineById(id); return it ? it.now : []; },
      extra: function () { return ex; }
    };

    function machineById(id) {
      for (var i = 0; i < shop.length; i++) if (shop[i].s.id === id) return shop[i];
      return null;
    }
    function machineTime(it) { return mc[it.s.clock || it.k.clock || 'hammer']; }
    /* (A machine marked ``tw`` is only there while the twist is on.) */
    function machineLive(it) { return !it.s.tw || twist.on; }
    function machineBoxes(it) {
      if (!it.k.boxes) return [];
      return machineLive(it) ? it.k.boxes(it.s, machineTime(it), view) || [] : [];
    }
    function setShop() {
      shop = [];
      (ex.machines || []).forEach(function (s) {
        var k = shelf(course).machines[s.kind] || MACHINES[s.kind];
        if (!k) {
          if (global.console) console.error('Sky Sprint: no machine called ' + s.kind);
          return;
        }
        shop.push({ k: k, s: s, now: [] });
      });
      resetShop();
    }
    function resetShop() {
      under = null; leaving = [0, 0]; mine = null; aboard = {}; saidAboard = ''; setOff = {}; pressing = false; seen = {};
      view.states = {}; steppedAt = -9; launchedAt = -9; putAt = -9;
      if (shop.length) syncShop();
    }
    /* Every machine to where the clocks say it is, nobody carried. */
    function syncShop() {
      mc.hazard = loc.ht; mc.hammer = loc.hc; mc.laser = loc.lc; mc.beat = loc.bt;
      view.twist = twist.on ? twist.kind : '';
      shop.forEach(function (it) { it.now = machineBoxes(it); });
      feedPhysics();
    }
    function feedPhysics() {
      if (!client.physics || !client.physics.setMoving) return;
      var all = [];
      shop.forEach(function (it) {
        for (var n = 0; n < it.now.length; n++) if (it.now[n]) all.push(it.now[n]);
      });
      client.physics.setMoving(all);
    }

    /* The course as it is without its machines, for moving somebody about in. */
    var ground = {
      without: function (fn) {
        var P = client.physics, held = P.moving;
        P.moving = null;
        try { return fn(P); } finally { P.moving = held; }
      },
      blocked: function (x, y, z) {
        return ground.without(function (P) { return P.blocked(x, y, z, null, RUN_BODY); });
      },
      move: function (pos, vel, dt) {
        ground.without(function (P) { P.move({ pos: pos, vel: vel, size: RUN_BODY }, dt); });
      },
      holds: function (pos) {
        return ground.without(function (P) {
          return P.nearby(pos[0] - 2, pos[0] + 2, pos[2] - 2, pos[2] + 2).some(function (b) {
            return standingOn(pos, [[b.minX, b.minY, b.minZ], [b.maxX, b.maxY, b.maxZ]]) &&
              b.maxX > pos[0] - 1.2 && b.minX < pos[0] + 1.2 && b.maxZ > pos[2] - 0.9 && b.minZ < pos[2] + 0.9;
          });
        });
      }
    };

    /* The deck under your feet: the one under the middle of you, or -- a foot
       on the edge of one and nothing else to stand on -- the nearest. */
    function deckUnder(pos) {
      var best = null, rank = null;
      shop.forEach(function (it) {
        for (var n = 0; n < it.now.length; n++) {
          var car = it.now[n];
          if (!standingOn(pos, car)) continue;
          var far = Math.hypot((car[0][0] + car[1][0]) / 2 - pos[0], (car[0][2] + car[1][2]) / 2 - pos[2]) + (isOver(pos, car) ? 0 : 1000);
          if (rank === null || far < rank) { rank = far; best = { it: it, n: n }; }
        }
      });
      return best && rank >= 1000 && ground.holds(pos) ? null : best;
    }

    /* The clocks, a step on: as the drawn ones run, but never by a jerk --
       whoever is on something that moves feels every one. */
    function stepMachineClocks(dt) {
      var r = clk.rate || [1, 1, 1, 1];
      view.rates.hammer = r[0] || 1; view.rates.beat = r[1] || 1; view.rates.laser = r[2] || 1;
      var jumped = false;
      for (var name in CLOCK_KEYS) {
        var want = loc[CLOCK_KEYS[name]];
        mc[name] += dt * view.rates[name];
        var err = want - mc[name];
        if (Math.abs(err) > 0.4) { mc[name] = want; jumped = true; }
        else mc[name] += err * Math.min(1, dt * 4);
      }
      view.twist = twist.on ? twist.kind : '';
      return jumped;
    }

    /* A step of the machinery: its solids move on, and you with the one you
       are standing on (and out of the way of the ones that come at you).
       "squash" when there was nowhere to go. */
    function stepShop(local, result, dt) {
      var pos = local.pos, said = '';
      var carried = ride ? null : (result.grounded && local.vel[1] <= 0.01 ? deckUnder(pos) : null);
      if (ride) leaving = [0, 0];
      var jumped = stepMachineClocks(dt), first = now() - steppedAt > 0.5;
      steppedAt = now();
      var before = shop.map(function (it) { return it.now; });
      shop.forEach(function (it) { it.now = machineBoxes(it); });
      if (carried) {
        var was = before[shop.indexOf(carried.it)][carried.n], car = carried.it.now[carried.n];
        var d = shifted(was, car, dt);
        if (!d && jumped && was && car) {
          // the clock itself was put right (a stall, a slow line): you stay on it
          d = [(car[0][0] + car[1][0] - was[0][0] - was[1][0]) / 2, car[1][1] - was[1][1], (car[0][2] + car[1][2] - was[0][2] - was[1][2]) / 2];
          pos[0] += d[0]; pos[1] = car[1][1]; pos[2] += d[2];
        } else if (d && d[1] < 0 && ground.blocked(pos[0], car[1][1], pos[2])) {
          // a foot on the edge of something that stays where it is: the deck
          // goes down without you
          d = null;
          leaving = [0, 0];
        } else if (d) {
          pos[1] = car[1][1];
          if (d[1] > 0 && ground.blocked(pos[0], pos[1], pos[2]) && !drawIn(pos, car, ground)) said = 'squash';
          else if (d[0] || d[2]) ground.move(pos, [d[0] / dt, 0, d[2] / dt], dt);
        }
        if (!d || !standingOn(pos, car)) carried = null;
        else {
          leaving = [d[0] / dt, d[2] / dt];
          if (jumped) leaving = [0, 0];
          local.vel[1] = 0;
          result.grounded = true;
        }
      } else if (result.grounded) {
        leaving = [0, 0];
      }
      if (!ride && !said && !first) {
        for (var i = 0; i < shop.length && !said; i++) {
          for (var n = 0; n < shop[i].now.length; n++) {
            var c = shop[i].now[n];
            if (!c || (carried && carried.it === shop[i] && carried.n === n) || !insideOf(pos, c)) continue;
            var dv = shifted(before[i][n], c, dt) || [0, 0, 0];
            var out = shove(pos, !result.grounded, c, [dv[0] / dt, dv[1] / dt, dv[2] / dt], ground, dt);
            if (out === 'squash') { said = out; break; }
            if (out === 'up') {
              carried = { it: shop[i], n: n };
              result.grounded = true;
              local.vel[1] = 0;
              leaving = [dv[0] / dt, dv[2] / dt];
            } else if (out === 'down') local.vel[1] = Math.min(local.vel[1], dv[1] / dt);
          }
        }
      }
      feedPhysics();
      under = carried;
      if (under) {
        var deck = under.it.now[under.n];
        under.at = [pos[0] - (deck[0][0] + deck[1][0]) / 2, pos[1] - deck[1][1], pos[2] - (deck[0][2] + deck[1][2]) / 2];
      }
      sayAboard();
      placeAboard(dt);
      return said;
    }

    /* What the last snapshot says of the machines: what each was set off at,
       and who is standing on which. */
    function takeShop() {
      if (ax.ht === undefined) return;
      var states = {}, t = now();
      (ax.own || []).forEach(function (row) { states[row[0]] = row[1]; });
      for (var id in setOff) {
        // (your own doing, not yet heard back)
        if (setOff[id][1] > t && states[id] === view.states[id]) delete setOff[id];
        else if (setOff[id][1] > t) states[id] = setOff[id][0];
        else delete setOff[id];
      }
      view.states = states;
      var were = aboard;
      aboard = {};
      for (var pid in (ax.on || {})) {
        if (parseInt(pid, 10) === client.myId) continue;
        var a = aboard[pid] = ax.on[pid], b = were[pid], p = client.players[pid];
        // walking about on it: from where they were drawn, not a hop at a time
        if (b && p && p._on && b[0] === a[0] && b[1] === a[1]) for (var i = 0; i < 3; i++) p._on.off[i] += b[i + 2] - a[i + 2];
      }
      for (var other in client.players) if (!aboard[other] && client.players[other]._on) client.players[other]._on = null;
      placeAboard(0);
    }

    /* Where on what you are standing, for everybody else's screen. */
    function sayAboard() {
      var t = now(), text = under ? under.it.s.id + ':' + under.n + ':' + under.at.map(function (v) { return Math.round(v * 4); }).join(',') : '';
      if (text === saidAboard && (!under || t - saidAt < 1)) return;
      if (under && saidAboard && t - saidAt < 0.12) return;
      saidAboard = text; saidAt = t;
      if (under) arena.send('aboard', { m: under.it.s.id, n: under.n, o: under.at.map(round2) });
      else arena.send('aboard', { m: -1 });
    }
    /* Everybody else on one stands where they are on it, not where it was when
       the server last wrote. */
    function placeAboard(dt) {
      for (var id in aboard) {
        var p = client.players[id], a = aboard[id], it = machineById(a[0]);
        var car = it && it.now[a[1]];
        if (!p || !car) continue;
        var spot = [(car[0][0] + car[1][0]) / 2 + a[2], car[1][1] + a[3], (car[0][2] + car[1][2]) / 2 + a[4]];
        if (!p._on || p._on.m !== a[0] || p._on.n !== a[1]) p._on = { m: a[0], n: a[1], off: [p.pos[0] - spot[0], p.pos[1] - spot[1], p.pos[2] - spot[2]] };
        // eased over from wherever they were drawn getting on
        var ease = Math.exp(-dt * 10);
        for (var i = 0; i < 3; i++) {
          p._on.off[i] *= ease;
          p.pos[i] = p.target[i] = spot[i] + p._on.off[i];
        }
      }
    }

    function setMachineOff(it, value) {
      var v = value === true ? machineTime(it) : value;
      view.states[it.s.id] = v;
      setOff[it.s.id] = [v, now() + 0.8];
      arena.send('own', value === true ? { m: it.s.id, e: 'fire' } : { m: it.s.id, e: 'fire', v: v });
    }
    function machineHit(it, what, id, extra) {
      var at = playerPos(id), info = { e: what, id: id, me: id === client.myId, pos: at };
      for (var key in (extra || {})) info[key] = extra[key];
      if (it.k.hit) { it.k.hit(it.s, info, api); return; }
      if (what === 'knock' || what === 'back') {
        playAt(what === 'knock' ? 'ss_thwack' : 'ss_squash', at, 0.9);
        if (at) api.burst('impact', [at[0], at[1] + 3, at[2]]);
      } else if (what === 'launch') playAt('ss_boing', at, 0.8);
      else if (what === 'ride') playAt('ss_board', at, 0.8);
      else if (what === 'to') playAt('ss_tele', at, 0.8);
    }

    /* What the machines do to you where you are now.  True when you are not
       where you were any more. */
    function machineTouches(local, result, dt, t) {
      var safe = has('shield') || t < hitAt + HIT_COOL, pos = local.pos;
      mine = { push: [0, 0], slow: 1, pull: 1, grip: 0 };
      var legs = wishVelocity(local), pace = Math.hypot(legs[0], legs[1]);
      var b = { p: pos, v: local.vel, ground: result.grounded, on: null, want: pace > 0.1 ? [legs[0] / pace, legs[1] / pace] : [0, 0],
                use: pressing };
      pressing = false;
      for (var i = 0; i < shop.length; i++) {
        var it = shop[i];
        if (!it.k.touch || !machineLive(it)) continue;
        b.on = under && under.it === it ? under.n : null;
        var fx = it.k.touch(it.s, machineTime(it), b, view);
        if (!fx) continue;
        if (fx.fire !== undefined && fx.fire !== false && fx.fire !== null) {
          setMachineOff(it, fx.fire);
          machineHit(it, 'fire', client.myId);
        }
        if (fx.back && !safe && t - burnAt > 1.2) {
          burnAt = t;
          arena.send('own', { m: it.s.id, e: 'back' });
          return true;
        }
        if (fx.knock && !safe) {
          local.vel[1] = Math.max(local.vel[1], fx.knock[1]);
          carry = { v: [fx.knock[0], fx.knock[2]], until: t + KNOCK_FOR };
          hitAt = t; shakeUntil = t + 0.35; safe = true;
          result.grounded = false;
          arena.send('own', { m: it.s.id, e: 'knock' });
          machineHit(it, 'knock', client.myId);
        }
        if (fx.launch && t - launchedAt > 0.3) {
          launchedAt = t;
          local.vel[1] = Math.max(local.vel[1], fx.launch[1]);
          carry = { v: [fx.launch[0], fx.launch[2]], until: t + (fx['for'] || 1.5) };
          result.grounded = false;
          arena.send('own', { m: it.s.id, e: 'launch', d: fx['for'] || 1.5 });
          machineHit(it, 'launch', client.myId);
        }
        if (fx.lift) { local.vel[1] = Math.max(local.vel[1], fx.lift); result.grounded = false; }
        if (fx.push) { mine.push[0] += fx.push[0]; mine.push[1] += fx.push[1]; }
        if (fx.slow !== undefined && fx.slow !== null) mine.slow *= fx.slow;
        if (fx.pull !== undefined && fx.pull !== null) mine.pull *= fx.pull;
        if (fx.grip) mine.grip = fx.grip;
        if (fx.to && t - putAt > PORTAL_COOL) {
          putAt = t;
          arena.send('own', { m: it.s.id, e: 'to' });
          machineHit(it, 'to', client.myId, { to: fx.to });
          setPos(local, fx.to);
          local.vel = [0, 0, 0];
          if (fx.yaw !== undefined) local.yaw = fx.yaw;
          carry = null; slide = null; under = null;
          return true;
        }
        if (fx.ride) {
          var r = {};
          for (var key in fx.ride) r[key] = fx.ride[key];
          r.from = pos.slice(); r.t0 = machineTime(it);
          ride = { kind: 'own', it: it, spec: it.s, r: r, t0: t, age: 0, from: pos.slice() };
          under = null; leaving = [0, 0];
          arena.send('own', { m: it.s.id, e: 'ride', d: it.s.takes || 8 });
          machineHit(it, 'ride', client.myId);
          return rideStep(local, result, dt, t);
        }
      }
      return false;
    }

    /* E: does it do anything to one of the machines, from here -- a lever
       within reach, a button underfoot?  Then its next step finds your hand
       on it. */
    function pullLever() {
      var b = { p: client.local.pos, v: client.local.vel, ground: client.local.grounded, on: null, want: [0, 0] };
      var took = shop.some(function (it) {
        if (!it.k.touch || !machineLive(it)) return false;
        b.on = under && under.it === it ? under.n : null;
        b.use = false;
        if (it.k.touch(it.s, machineTime(it), b, view)) return false;
        b.use = true;
        return !!it.k.touch(it.s, machineTime(it), b, view);
      });
      if (took) pressing = true;
      return took;
    }

    function drawShop(r, time, dt) {
      if (!shop.length || !global.Rigs) return;
      if (now() - steppedAt > 0.5) {
        syncShop();                                 // nobody is walking about in it: watching, a picture
        placeAboard(dt || 0);
      }
      view.time = time;
      var pen = new global.Rigs.Pen(r), at = eye(), far = (client.map && client.map.fog) || 900;
      pen.eye = at;
      shop.forEach(function (it) {
        if (it.dead) return;
        var p = it.s.p, d = Math.hypot(p[0] - at[0], p[1] - at[1], p[2] - at[2]);
        if (d > far + 160) return;
        pen.near = d < 170;
        var own = lookOf(it.s.kind, it.s.look || '');
        try {
          if (typeof own === 'function') own(pen, it.s, machineTime(it), view, it.now);
          else if (it.k.draw) it.k.draw(pen, it.s, machineTime(it), view, it.now);
          else it.now.forEach(function (car) {
            if (!car) return;
            var size = [car[1][0] - car[0][0], car[1][1] - car[0][1], car[1][2] - car[0][2]];
            pen.part(global.Rigs.frame([(car[0][0] + car[1][0]) / 2, (car[0][1] + car[1][1]) / 2, (car[0][2] + car[1][2]) / 2], 0, 1),
                     'box', [0, 0, 0], size, it.s.colour || '#ffd23a', { st: 1 });
          });
        } catch (err) {
          it.dead = true;               // its picture is gone, not the frame
          if (global.console) console.error('machine ' + it.s.kind + ':', err);
        }
      });
    }

    /* The line a machine says to somebody new to it, while they stand by it. */
    function machineHint() {
      var me = myPos();
      for (var i = 0; i < shop.length; i++) {
        var s = shop[i].s, at = s.hint_p || s.p;
        if (s.hint && machineLive(shop[i]) && Math.hypot(at[0] - me[0], at[2] - me[2]) < (s.hint_r || 9) &&
            Math.abs(at[1] - me[1]) < 12) return s.hint;
      }
      return '';
    }

    /* A look of the course's own for one of the stock machines (SkySprint.look):
       drawn by its script, told where the thing is now.  ``m`` always has
       ``t`` (the wall clock) and:

         sweeper   turn, y (the bar's height), arms: [{ yaw, dir: [x, z] }]
         hammer    pivot, head (its middle), theta, going
         roller    p (its middle), u (0 to 1 of the way), roll (how far it has
                   turned), yaw, dir: [x, z], r
         crusher   y (its underside), h (over the deck), angry, at: [x, z], w, d
         puncher   lo, hi (its box), out (-0.12 to 1), tell, yaw, dir: [x, z]
         turntable angle
         bumper    lit, age (since it last fired)
         cannon    yaw, dir: [x, y, z], tip, back, age (since it fired), inside
         carrier   p (its deck), yaw, near, far (docked there)
         portal    ok (telling the truth), yaw
         tide      y (its surface)
         flames    k (0 to 1: how high), left (seconds until they burst)
         belt      off (how far it has run), sign, speed
         colours   state, colour, lamp (the lamp's place)
         updraft, zip                                          */
    function ownLook(r, what, name, spec, m) {
      var own = name && lookOf(what, name);
      if (typeof own !== 'function' || !global.Rigs) return false;
      var pen = new global.Rigs.Pen(r), at = eye(), p = spec.p || spec.c || spec.o || spec.pivot || spec.a ||
        (spec.rect ? [(spec.rect[0] + spec.rect[1]) / 2, spec.y || spec.lo || 0, (spec.rect[2] + spec.rect[3]) / 2] : at);
      pen.eye = at;
      pen.near = Math.hypot(p[0] - at[0], p[1] - at[1], p[2] - at[2]) < 170;
      m.t = m.t === undefined ? now() : m.t;
      own(pen, spec, m);
      return true;
    }
    /* A palette of the course's own for a kind of machine that has them. */
    function palette(what, name, table) {
      var own = lookOf(what, name);
      return (own && typeof own !== 'function' && own) || table[name];
    }
    function lookOf(what, name) {
      var key = what + ':' + (name || '');
      return shelf(course).looks[key] || SHELVES[''].looks[key];
    }

    // ---------------------------------------------------------- drawing
    function put(r, kind, x, y, z, rx, ry, rz, sx, sy, sz, colour, alpha, material, emissive) {
      r.pushRaw(kind, x, y, z, rx || 0, ry || 0, rz || 0, sx, sy, sz, typeof colour === 'string' ? rgb(colour) : colour,
                alpha === undefined ? 1 : alpha, 0, material || 0, emissive || 0, null);
    }

    /* A bar from the hub out along direction a (in xz), in segments. */
    function arm(r, sw, a, time, index) {
      var c = sw.c, y = c[1] + sw.h, len = sw.r, th = sw.t;
      var ux = Math.cos(a), uz = Math.sin(a), yaw = Math.atan2(ux, uz);
      var look = sw.look || 'gear';
      var n, k, seg, mid;
      if (look === 'lolly') {
        n = 8; seg = len / n;
        for (k = 0; k < n; k++) {
          mid = seg * (k + 0.5);
          put(r, 'cyl', c[0] + ux * mid, y, c[2] + uz * mid, Math.PI / 2, yaw, 0, th, seg, th,
              k % 2 ? '#ffffff' : '#e8306a');
        }
        // the lollipop on the end, side on to whoever it is coming at
        var tx = -uz, tz = ux;
        var tip = len + LOLLY.at, hy = y + LOLLY.up, d = LOLLY.r * 2, lt = LOLLY.t;
        put(r, 'cyl', c[0] + ux * tip, hy, c[2] + uz * tip, Math.PI / 2, Math.atan2(tx, tz), 0, d, lt, d, '#ff5aa0');
        put(r, 'cyl', c[0] + ux * tip, hy, c[2] + uz * tip, Math.PI / 2, Math.atan2(tx, tz), 0, d * 0.65, lt + 0.06, d * 0.65, '#fff0f6');
        put(r, 'cyl', c[0] + ux * tip, hy, c[2] + uz * tip, Math.PI / 2, Math.atan2(tx, tz), 0, d * 0.3, lt + 0.12, d * 0.3, '#ffb8d8');
      } else if (look === 'spinner') {
        // a board game's spinner: a red arrow, its head on one arm, its
        // flights on the other
        put(r, 'box', c[0] + ux * len * 0.5, y, c[2] + uz * len * 0.5, 0, yaw, 0, th * 1.3, th * 0.45, len, '#e8302a');
        put(r, 'box', c[0] + ux * len * 0.5, y + th * 0.24, c[2] + uz * len * 0.5, 0, yaw, 0, th * 0.35, 0.04, len - 1.0, '#ffffff');
        var tipx = c[0] + ux * len, tipz = c[2] + uz * len;
        if (index % 2 === 0) {
          for (var ah = -1; ah <= 1; ah += 2) {
            var aa = Math.atan2(ux, uz) + ah * 0.62, vx = Math.sin(aa), vz = Math.cos(aa);
            put(r, 'box', tipx - vx * 1.5, y, tipz - vz * 1.5, 0, aa, 0, th * 0.9, th * 0.45, 3.2, '#e8302a');
          }
          put(r, 'box', tipx - ux * 1.2, y, tipz - uz * 1.2, 0, yaw + Math.PI / 4, 0, 1.9, th * 0.44, 1.9, '#e8302a');
        } else {
          for (var fl = -1; fl <= 1; fl += 2) {
            var fa = Math.atan2(ux, uz) + Math.PI + fl * 0.5, wx = Math.sin(fa), wz = Math.cos(fa);
            put(r, 'box', tipx - ux * 0.6 + wx * 1.0, y, tipz - uz * 0.6 + wz * 1.0, 0, fa, 0, th * 0.3, th * 1.6, 2.2, '#ffd23a');
          }
          put(r, 'sph', tipx, y, tipz, 0, 0, 0, th * 1.4, th * 1.4, th * 1.4, '#ffd23a', 1, 1);
        }
      } else if (look === 'ghost') {
        // a ghost reaching out round a tower on its long wisp of an arm: only
        // the outer half shows, a sheet with a face on its end
        n = 6;
        for (k = 0; k < n; k++) {
          var gu = 0.5 + 0.5 * (k + 0.5) / n, gm = len * gu, gwob = Math.sin(time * 4 + k + index * 2) * 0.25;
          var gs = th * (0.6 + k * 0.14);
          put(r, 'sph', c[0] + ux * gm, y + gwob, c[2] + uz * gm, 0, 0, 0, gs, gs, gs, '#e8f0ff', 0.3 + k * 0.06, 3, 0.4);
        }
        var gx = c[0] + ux * len, gz = c[2] + uz * len, gbob = Math.sin(time * 3 + index) * 0.3;
        var gdir = sw.w >= 0 ? 1 : -1, gtx = -uz * gdir, gtz = ux * gdir;
        put(r, 'sph', gx, y + 1.0 + gbob, gz, 0, 0, 0, 2.3, 2.3, 2.3, '#f4f8ff', 0.85, 3, 0.5);
        put(r, 'cone', gx, y - 0.6 + gbob, gz, 0, yaw, 0, 2.8, 2.6, 2.8, '#f4f8ff', 0.8, 3, 0.4);
        for (var ge = -1; ge <= 1; ge += 2) {
          put(r, 'sph', gx + gtx * 1.0 + ux * ge * 0.45, y + 1.2 + gbob, gz + gtz * 1.0 + uz * ge * 0.45, 0, 0, 0,
              0.4, 0.62, 0.3, '#1a1a2a', 1, 0);
        }
        put(r, 'sph', gx + gtx * 1.08, y + 0.5 + gbob, gz + gtz * 1.08, 0, 0, 0, 0.5, 0.62, 0.3, '#1a1a2a', 1, 0);
      } else if (look === 'ribbon') {
        // a ballerina's satin ribbon: pink, rippling as it sweeps the
        // stage, a bow and a gold bead at its tip
        n = 10; seg = len / n;
        for (k = 0; k < n; k++) {
          mid = seg * (k + 0.5);
          var wav = Math.sin(time * 9 - k * 0.9);
          put(r, 'box', c[0] + ux * mid, y + wav * 0.3 * k / n, c[2] + uz * mid, 0, yaw, wav * 0.45,
              th * 0.3, th * 1.5, seg + 0.06, k % 2 ? '#ff8ab8' : '#ffb0d0');
        }
        var rbx = c[0] + ux * (len - 0.3), rbz = c[2] + uz * (len - 0.3);
        put(r, 'box', rbx, y, rbz, 0, yaw + Math.PI / 2, 0.6, 0.3, 1.0, 1.3, '#ff5a9a');
        put(r, 'box', rbx, y, rbz, 0, yaw + Math.PI / 2, -0.6, 0.3, 1.0, 1.3, '#ff5a9a');
        put(r, 'sph', rbx, y, rbz, 0, 0, 0, 0.55, 0.55, 0.55, '#e8c060', 1, 1);
      } else if (look === 'neon') {
        var hue = ['#3ad8ff', '#ff3ad8', '#ffe83a', '#7aff5a'];
        var hueNow = hue[index % hue.length];
        put(r, 'box', c[0] + ux * len / 2, y, c[2] + uz * len / 2, 0, yaw, 0, th * 0.7, th * 0.7, len,
            hueNow, 1, 2, 1);
        put(r, 'box', c[0] + ux * len / 2, y, c[2] + uz * len / 2, 0, yaw, 0, th * 1.5, th * 1.5, len + 0.4,
            hueNow, 0.22, 2, 1);
        put(r, 'sph', c[0] + ux * len, y, c[2] + uz * len, 0, 0, 0, th * 1.6, th * 1.6, th * 1.6, '#ffffff', 1, 2, 1);
      } else if (look === 'bamboo') {
        n = 5; seg = len / n;
        for (k = 0; k < n; k++) {
          mid = seg * (k + 0.5);
          put(r, 'cyl', c[0] + ux * mid, y, c[2] + uz * mid, Math.PI / 2, yaw, 0, th, seg - 0.2, th,
              k % 2 ? '#7ab84a' : '#8ac85a');
          put(r, 'cyl', c[0] + ux * (seg * (k + 1) - 0.1), y, c[2] + uz * (seg * (k + 1) - 0.1),
              Math.PI / 2, yaw, 0, th * 1.15, 0.2, th * 1.15, '#4a7a2a');
        }
        // a paper lantern riding on the end, bobbing
        var bob = Math.sin(time * 4 + a) * 0.12;
        var lx = c[0] + ux * (len - 0.5), lz = c[2] + uz * (len - 0.5);
        put(r, 'cyl', lx, y + th / 2 + 0.1, lz, 0, 0, 0, 0.9, 0.2, 0.9, '#2a1a10');
        put(r, 'sph', lx, y + th / 2 + 0.85 + bob, lz, 0, 0, 0, 1.0, 1.3, 1.0, '#ff5a3a', 0.92, 2, 0.6);
        put(r, 'cyl', lx, y + th / 2 + 1.55 + bob, lz, 0, 0, 0, 0.6, 0.16, 0.6, '#2a1a10');
      } else if (look === 'flipper') {
        // a pinball flipper: a fat white bat tapering to its tip, a red rubber band round it
        n = 6; seg = len / n;
        for (k = 0; k < n; k++) {
          mid = seg * (k + 0.5);
          var fat = th * (1.7 - 0.9 * k / n);
          put(r, 'box', c[0] + ux * mid, y, c[2] + uz * mid, 0, yaw, 0, fat, th * 1.2, seg + 0.05, '#f4f4f8');
          put(r, 'box', c[0] + ux * mid, y, c[2] + uz * mid, 0, yaw, 0, fat + 0.12, th * 0.4, seg + 0.05, '#e8304a');
        }
      } else if (look === 'hand') {
        // a clock's hand: black iron, a scroll near the hub and a spade at the tip
        put(r, 'box', c[0] + ux * len / 2, y, c[2] + uz * len / 2, 0, yaw, 0, th * 0.8, th * 0.5, len, '#1a1a1e', 1, 1);
        put(r, 'torus', c[0] + ux * len * 0.3, y, c[2] + uz * len * 0.3, Math.PI / 2, yaw + Math.PI / 2, 0, th * 2.4, 0.4, th * 2.4, '#1a1a1e', 1, 1);
        put(r, 'box', c[0] + ux * (len - 0.8), y, c[2] + uz * (len - 0.8), 0, yaw + Math.PI / 4, 0, th * 2.2, th * 0.5, th * 2.2, '#1a1a1e', 1, 1);
        put(r, 'sph', c[0] + ux * (len - 0.8), y + th * 0.3, c[2] + uz * (len - 0.8), 0, 0, 0, th * 0.8, th * 0.4, th * 0.8, '#c8a040', 1, 1);
      } else if (look === 'saw') {
        // a steel arm with saw blades spinning along it, teeth and all
        put(r, 'box', c[0] + ux * len / 2, y + 0.5, c[2] + uz * len / 2, 0, yaw, 0, 0.5, 0.5, len, '#5a5e66', 1, 1);
        for (k = 0; k < 3; k++) {
          var bx = c[0] + ux * len * (0.4 + k * 0.28), bz = c[2] + uz * len * (0.4 + k * 0.28);
          var spin = time * 14 + k;
          put(r, 'cyl', bx, y, bz, 0, spin, 0, th * 2.6, 0.18, th * 2.6, '#d8dce4', 1, 1);
          for (var tooth = 0; tooth < 10; tooth++) {
            var ta = spin + tooth * Math.PI / 5;
            put(r, 'box', bx + Math.cos(ta) * th * 1.35, y, bz + Math.sin(ta) * th * 1.35, 0, -ta, 0, 0.5, 0.16, 0.3, '#a8acb4', 1, 1);
          }
          put(r, 'cyl', bx, y + 0.1, bz, 0, 0, 0, 0.6, 0.3, 0.6, '#c83a2a');
        }
      } else if (look === 'tail') {
        // a dragon's tail: scaled segments tapering out to a barbed tip
        n = 9; seg = len / n;
        for (k = 0; k < n; k++) {
          mid = seg * (k + 0.5);
          var tk = th * (1.9 - 1.3 * k / n);
          put(r, 'sph', c[0] + ux * mid, y + Math.sin(time * 6 + k) * 0.15, c[2] + uz * mid, 0, yaw, 0, tk, tk, seg * 1.25,
              k % 2 ? '#7a2a5a' : '#9a3a6a');
          put(r, 'cone', c[0] + ux * mid, y + tk * 0.5, c[2] + uz * mid, 0, yaw, 0, tk * 0.4, tk * 0.6, tk * 0.4, '#e8b830', 1, 1);
        }
        put(r, 'cone', c[0] + ux * (len + 0.4), y, c[2] + uz * (len + 0.4), Math.PI / 2, yaw, 0, th * 1.4, th * 2.0, th * 0.6, '#e8b830', 1, 1);
      } else if (look === 'prop') {
        // a deck fan: a brass propeller blade, broad and twisted, its tip
        // painted red, the hub's spinner in the middle
        put(r, 'box', c[0] + ux * len * 0.55, y, c[2] + uz * len * 0.55, 0, yaw, 0.35, th * 2.2, th * 0.35, len * 0.9,
            '#d8a838', 1, 1);
        put(r, 'box', c[0] + ux * (len - 0.6), y, c[2] + uz * (len - 0.6), 0, yaw, 0.35, th * 2.25, th * 0.4, 1.2,
            '#c8302a', 1, 0);
        put(r, 'sph', c[0], y, c[2], 0, 0, 0, 1.8, 1.4, 1.8, '#a87a28', 1, 1);
      } else if (look === 'capstan') {
        // a capstan's bar: oak, a brass cap on its end, a sailor's rope wound on it
        put(r, 'box', c[0] + ux * len / 2, y, c[2] + uz * len / 2, 0, yaw, 0, th, th, len, '#8a5a2a');
        put(r, 'cyl', c[0] + ux * (len - 0.3), y, c[2] + uz * (len - 0.3), Math.PI / 2, yaw, 0, th * 1.3, 0.6, th * 1.3,
            '#d8a838', 1, 1);
        put(r, 'cyl', c[0] + ux * len * 0.5, y, c[2] + uz * len * 0.5, Math.PI / 2, yaw, 0, th * 1.25, 1.4, th * 1.25,
            '#d8c8a8');
      } else if (look === 'radar') {
        // a radar boom: a white lattice out to the dish at its end
        put(r, 'box', c[0] + ux * len / 2, y, c[2] + uz * len / 2, 0, yaw, 0, th * 0.6, th * 0.6, len, '#e8ecf0', 1, 1);
        for (k = 1; k < 6; k++) {
          put(r, 'box', c[0] + ux * len * k / 6, y, c[2] + uz * len * k / 6, 0, yaw + Math.PI / 4, 0, th * 0.25, th * 1.2, th * 0.25, '#a8b0b8', 1, 1);
        }
        put(r, 'bowl', c[0] + ux * (len - 0.6), y + 0.4, c[2] + uz * (len - 0.6), -Math.PI / 2 + 0.4, yaw, 0, th * 2.6, th * 1.2, th * 2.6, '#f4f6f8', 1, 1);
        put(r, 'sph', c[0] + ux * (len - 0.6), y + 0.4, c[2] + uz * (len - 0.6), 0, 0, 0, 0.5, 0.5, 0.5, '#ff3a3a', 1, 2, 1);
      } else {
        // the Foundry's: a steel girder in hazard stripes, weighted at the tip
        n = 7; seg = len / n;
        for (k = 0; k < n; k++) {
          mid = seg * (k + 0.5);
          put(r, 'box', c[0] + ux * mid, y, c[2] + uz * mid, 0, yaw, 0, th, th, seg,
              k % 2 ? '#1e1e22' : '#e8b830', 1, k % 2 ? 1 : 0);
        }
        put(r, 'box', c[0] + ux * (len - 0.6), y, c[2] + uz * (len - 0.6), 0, yaw, 0, th + 0.8, th + 0.8, 1.6,
            '#4a4e56', 1, 1);
      }
    }

    function drawSweepers(r, time) {
      (ex.sweepers || []).forEach(function (sw) {
        var turn = sw.ph + sw.w * loc.ht;
        if (lookOf('sweeper', sw.look)) {
          var arms = [];
          for (var q = 0; q < sw.arms; q++) {
            var qa = turn + q * 2 * Math.PI / sw.arms;
            arms.push({ yaw: Math.atan2(Math.cos(qa), Math.sin(qa)), dir: [Math.cos(qa), Math.sin(qa)] });
          }
          if (ownLook(r, 'sweeper', sw.look, sw, { t: time, turn: turn, y: sw.c[1] + sw.h, arms: arms })) return;
        }
        for (var k = 0; k < sw.arms; k++) arm(r, sw, turn + k * 2 * Math.PI / sw.arms, time, k);
        // the collar the arms turn in
        put(r, 'cyl', sw.c[0], sw.c[1] + sw.h, sw.c[2], 0, -turn, 0, 3.4, sw.t + 0.5, 3.4,
            sw.look === 'neon' ? '#1a1430' : (sw.look === 'bamboo' ? '#8a3a2a' : (sw.look === 'lolly' ? '#ffffff' : (sw.look === 'ribbon' || sw.look === 'spinner' ? '#e8c060' : '#5a5e66'))),
            1, sw.look === 'neon' || sw.look === 'spinner' || !sw.look ? 1 : 0);
      });
    }

    function drawHammers(r) {
      (ex.hammers || []).forEach(function (h) {
        var head = hammerHead(h, loc.hc), th = head.theta;
        if (ownLook(r, 'hammer', h.look, h, { pivot: h.pivot, head: head.p, theta: th, going: head.going })) return;
        var p = h.pivot, L = h.len, s = h.head, hp = head.p;
        var alongX = h.axis === 'x';
        var rx = alongX ? 0 : -th, rz = alongX ? th : 0;
        // the hammer's own up (back along the arm to the pivot), in the world
        var ux = alongX ? -Math.sin(th) : 0, uy = Math.cos(th), uz = alongX ? 0 : -Math.sin(th);
        if (h.look === 'pendulum') {
          // a clock's pendulum: a brass rod and a great brass bob, its face to the line
          put(r, 'box', p[0] - ux * L / 2, p[1] - uy * L / 2, p[2] - uz * L / 2, rx, 0, rz, 0.5, L, 0.5, '#c8a040', 1, 1);
          // (the bob turns about its own axis as it swings: drawn square to the line)
          var face = alongX ? s[2] : s[0], disc = Math.min(s[1], alongX ? s[0] : s[2]);
          put(r, 'cyl', hp[0], hp[1], hp[2], alongX ? Math.PI / 2 : 0, 0, alongX ? 0 : Math.PI / 2,
              disc, face * 0.8, disc, '#d8b048', 1, 1);
          put(r, 'cyl', hp[0], hp[1], hp[2], alongX ? Math.PI / 2 : 0, 0, alongX ? 0 : Math.PI / 2,
              disc * 0.55, face * 0.9, disc * 0.55, '#f0d070', 1, 1);
          return;
        }
        // the arm, from the pivot down into the head, and the axle it turns on
        put(r, 'box', p[0] - ux * L / 2, p[1] - uy * L / 2, p[2] - uz * L / 2, rx, 0, rz, 0.7, L, 0.7, '#5a5e66', 1, 1);
        put(r, 'cyl', p[0], p[1] - 0.6, p[2], alongX ? Math.PI / 2 : 0, 0, alongX ? 0 : Math.PI / 2,
            1.0, 3.2, 1.0, '#2a2a2e', 1, 1);
        // the head, in three bands: hazard yellow, black, yellow
        for (var k = 0; k < 3; k++) {
          var off = (k - 1) * s[1] / 3;
          put(r, 'box', hp[0] + ux * off, hp[1] + uy * off, hp[2] + uz * off, rx, 0, rz, s[0], s[1] / 3, s[2],
              k === 1 ? '#1e1e22' : '#e8b830', 1, k === 1 ? 1 : 0);
        }
      });
    }

    function drawLasers(r, time) {
      (ex.lasers || []).forEach(function (lz) {
        var ab = laserBeam(lz, loc.lc), a = ab[0], b = ab[1];
        var dx = b[0] - a[0], dz = b[2] - a[2], len = Math.hypot(dx, dz), yaw = Math.atan2(dx, dz);
        var mx = (a[0] + b[0]) / 2, mz = (a[2] + b[2]) / 2;
        var flick = 0.85 + 0.15 * Math.sin(time * 40 + lz.id);
        put(r, 'box', mx, a[1], mz, 0, yaw, 0, 0.22, 0.22, len, '#ff2a4a', 1, 2, 1);
        put(r, 'box', mx, a[1], mz, 0, yaw, 0, 0.7, 0.7, len, '#ff4a6a', 0.25 * flick, 2, 1);
        // the emitters riding their rails at each end
        [a, b].forEach(function (e) {
          put(r, 'box', e[0], e[1], e[2], 0, yaw, 0, 1.2, 1.4, 1.2, '#1a1430', 1, 1);
          put(r, 'sph', e[0], e[1], e[2], 0, 0, 0, 0.7, 0.7, 0.7, '#ff2a4a', 1, 2, 1);
        });
      });
    }

    function drawBelts(r, dt) {
      var sign = beltScale();
      (ex.belts || []).forEach(function (belt, i) {
        var speed = Math.hypot(belt.v[0], belt.v[1]);
        if (!speed) return;
        if (typeof lookOf('belt', belt.look) === 'function') {
          beltOff[i] = (beltOff[i] || 0) + dt * speed * sign;
          if (ownLook(r, 'belt', belt.look, belt, { off: beltOff[i], sign: sign, speed: speed })) return;
        }
        if (belt.look === 'pins') {
          // a music box's cylinder turning in its gap: steel pins standing
          // out of the brass in their rows, coming up over the top to pluck
          // the comb, and bands of darker brass round it
          var alongP = belt.rect[1] - belt.rect[0] >= belt.rect[3] - belt.rect[2];
          var RP = belt.r || 2, cyP = belt.cy === undefined ? belt.y - RP : belt.cy;
          var lenP = alongP ? belt.rect[1] - belt.rect[0] : belt.rect[3] - belt.rect[2];
          var x0P = alongP ? belt.rect[0] : (belt.rect[0] + belt.rect[1]) / 2;
          var z0P = alongP ? (belt.rect[2] + belt.rect[3]) / 2 : belt.rect[2];
          beltOff[i] = (beltOff[i] || 0) + dt * (alongP ? belt.v[1] : belt.v[0]) * sign / RP;
          var nP = Math.min(96, Math.round(lenP * 1.8));
          for (var q = 0; q < nP; q++) {
            var thP = beltOff[i] + hash(q * 3.7 + i * 11) * Math.PI * 2;
            var upP = Math.cos(thP) * (RP + 0.18);
            if (upP < -RP * 0.2) continue;
            var acP = Math.sin(thP) * (RP + 0.18), sP = (q + 0.5) / nP * lenP;
            put(r, 'box', alongP ? x0P + sP : x0P + acP, cyP + upP, alongP ? z0P + acP : z0P + sP,
                alongP ? thP : 0, 0, alongP ? 0 : -thP, 0.3, 0.42, 0.3, '#eef2fa', 1, 1);
          }
          for (var bP = 0; bP < 6; bP++) {
            var sB = (bP + 0.5) / 6 * lenP;
            put(r, 'cyl', alongP ? x0P + sB : x0P, cyP, alongP ? z0P : z0P + sB, alongP ? 0 : Math.PI / 2, 0,
                alongP ? Math.PI / 2 : 0, RP * 2 + 0.12, 0.35, RP * 2 + 0.12, '#b8902a', 1, 1);
          }
          return;
        }
        if (belt.look === 'log') {
          // a log turning in its gap: bark ridges running round it
          var alongX = belt.rect[1] - belt.rect[0] >= belt.rect[3] - belt.rect[2];
          var R = belt.r || 2, cy = belt.cy === undefined ? belt.y - R : belt.cy;
          var len = alongX ? belt.rect[1] - belt.rect[0] : belt.rect[3] - belt.rect[2];
          var cxm = (belt.rect[0] + belt.rect[1]) / 2, czm = (belt.rect[2] + belt.rect[3]) / 2;
          var across = alongX ? belt.v[1] : belt.v[0];
          beltOff[i] = (beltOff[i] || 0) + dt * across * sign / R;
          for (var k = 0; k < 6; k++) {
            var th = beltOff[i] + k * Math.PI / 3;
            var ac = Math.sin(th) * (R + 0.04), up = Math.cos(th) * (R + 0.04);
            put(r, 'box', alongX ? cxm : cxm + ac, cy + up, alongX ? czm + ac : czm, alongX ? th : 0, 0, alongX ? 0 : -th,
                alongX ? len - 0.8 : 0.32, 0.22, alongX ? 0.32 : len - 0.8, k % 2 ? '#4a2e16' : '#6a4222', 1, 0);
          }
          return;
        }
        if (belt.look === 'flume') {
          // water racing down a flume: foam streaks riding the current in
          // three wavering lanes, faster as the water rises
          beltOff[i] = ((beltOff[i] || 0) + dt * speed * sign) % 2.4;
          var fx = Math.abs(belt.v[0]) >= Math.abs(belt.v[1]);
          var fdir = fx ? (belt.v[0] > 0 ? 1 : -1) : (belt.v[1] > 0 ? 1 : -1);
          var f0 = fx ? belt.rect[0] : belt.rect[2], f1 = fx ? belt.rect[1] : belt.rect[3];
          var a0 = fx ? belt.rect[2] : belt.rect[0], a1 = fx ? belt.rect[3] : belt.rect[1];
          var fmid = (a0 + a1) / 2, fw = a1 - a0;
          var foff = ((beltOff[i] * fdir) % 2.4 + 2.4) % 2.4;
          var fn = 0;
          for (var fs = f0 + 0.3 + foff; fs < f1 - 0.3; fs += 2.4, fn++) {
            for (var lane = 0; lane < 3; lane++) {
              var wob = Math.sin(fs * 0.9 + lane * 2.1) * fw * 0.1;
              var acr = fmid + (lane - 1) * fw * 0.28 + wob;
              var fl = 0.8 + hash(fn * 3 + lane + i * 7) * 1.2;
              put(r, 'box', fx ? fs : acr, belt.y + 0.07, fx ? acr : fs, 0, 0, 0, fx ? fl : 0.22, 0.04, fx ? 0.22 : fl,
                  '#f4fcff', 0.75, 0);
            }
          }
          return;
        }
        beltOff[i] = ((beltOff[i] || 0) + dt * speed * sign) % 3;
        var alongX = Math.abs(belt.v[0]) >= Math.abs(belt.v[1]);
        var dir = alongX ? (belt.v[0] > 0 ? 1 : -1) : (belt.v[1] > 0 ? 1 : -1);
        var lo = alongX ? belt.rect[0] : belt.rect[2], hi = alongX ? belt.rect[1] : belt.rect[3];
        var across0 = alongX ? belt.rect[2] : belt.rect[0], across1 = alongX ? belt.rect[3] : belt.rect[1];
        var mid = (across0 + across1) / 2, width = across1 - across0 - 1.2;
        var off = ((beltOff[i] * dir) % 3 + 3) % 3;
        for (var x = lo + 0.6 + off; x < hi - 0.4; x += 3) {
          var px = alongX ? x : mid, pz = alongX ? mid : x;
          put(r, 'box', px, belt.y + 0.08, pz, 0, 0, 0, alongX ? 0.5 : width, 0.06, alongX ? width : 0.5,
              sign < 0 ? '#ff7a3a' : '#e8b830', 1, 0);
        }
      });
    }

    var TT_LOOK = {
      gear: ['#c8a040', '#7a5a22', '#f0d070'], clock: ['#f4ecd8', '#2a2a2e', '#c8a040'],
      pinball: ['#2a1a4a', '#ff4ad8', '#3ad8ff'], moon: ['#9aa4ae', '#4a5664', '#e8f0ff'],
      sun: ['#d8a83a', '#8a3a1a', '#3ac8a8'], snow: ['#f4faff', '#7ab8e8', '#ffffff'],
      ballet: ['#fbe0ea', '#e8c060', '#ff7ac8']
    };
    function drawTurntables(r, time) {
      (ex.turntables || []).forEach(function (tt) {
        var a = tt.ph + tt.w * loc.hc, c = tt.c, R = tt.r;
        if (ownLook(r, 'turntable', tt.look, tt, { t: time, angle: a })) return;
        var look = palette('turntable', tt.look, TT_LOOK) || ['#e8e0d0', '#d8302a', '#ffd84a'];
        put(r, 'cyl', c[0], c[1] + 0.05, c[2], 0, -a, 0, R * 2, 0.1, R * 2, look[0], 1, tt.look === 'gear' ? 1 : 0);
        for (var k = 0; k < 8; k++) {
          var ang = a + k * Math.PI / 4, ux = Math.cos(ang), uz = Math.sin(ang);
          put(r, 'box', c[0] + ux * R * 0.52, c[1] + 0.12, c[2] + uz * R * 0.52, 0, Math.atan2(ux, uz), 0,
              k % 2 ? 0.35 : 0.6, 0.04, R * 0.86, look[1], 1, 0);
          // an arrow near the rim showing the way it turns
          var tx = -uz * (tt.w >= 0 ? 1 : -1), tz = ux * (tt.w >= 0 ? 1 : -1);
          if (k % 2 === 0) {
            put(r, 'chevron', c[0] + ux * R * 0.8, c[1] + 0.14, c[2] + uz * R * 0.8, -Math.PI / 2, Math.atan2(tx, tz), 0,
                1.6, 1.6, 0.4, look[2], 0.9, 2, 1);
          }
        }
        if (tt.look === 'gear' || tt.look === 'clock') {
          for (var g = 0; g < 28; g++) {
            var ga = a + g * Math.PI * 2 / 28;
            put(r, 'box', c[0] + Math.cos(ga) * (R + 0.45), c[1] + 0.12, c[2] + Math.sin(ga) * (R + 0.45), 0,
                Math.atan2(Math.cos(ga), Math.sin(ga)), 0, 0.9, 0.24, 1.0, look[0], 1, 1);
          }
        }
        put(r, 'cyl', c[0], c[1] + 0.2, c[2], 0, -a, 0, 2.6, 0.3, 2.6, look[1], 1, 1);
        put(r, 'cyl', c[0], c[1] + 0.4, c[2], 0, 0, 0, 1.2, 0.2, 1.2, look[2], 1, 2, 0.6);
      });
    }

    var UD_LOOK = { burner: '#ffb84a', vent: '#e8f4ff', moon: '#8ad8ff', dragon: '#ff7a3a', '': '#bfe8ff' };
    function drawUpdrafts(r, time) {
      var burn = twistOn('full_burn') ? FULL_BURN_LIFT : 1;
      (ex.updrafts || []).forEach(function (ud, ui) {
        var x0 = ud.rect[0], x1 = ud.rect[1], z0 = ud.rect[2], z1 = ud.rect[3];
        var cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, w = x1 - x0, d = z1 - z0, H = ud.top - ud.y;
        if (ownLook(r, 'updraft', ud.look, ud, { t: time, burn: burn })) return;
        var col = palette('updraft', ud.look || '', UD_LOOK) || UD_LOOK[''];
        for (var i = 0; i < 22; i++) {
          var seed = hash(i * 3.7 + ui * 11);
          var u = (time * (0.3 + seed * 0.25) * burn + seed) % 1;
          var px = x0 + 0.6 + hash(i * 5.1 + ui) * (w - 1.2), pz = z0 + 0.6 + hash(i * 7.3 + ui) * (d - 1.2);
          put(r, 'box', px + Math.sin(time * 2 + i) * 0.3, ud.y + u * H, pz, 0, 0, 0, 0.12, 2.0 + seed * 2.4, 0.12,
              col, 0.55 * Math.sin(u * Math.PI), 2, 1);
        }
        for (var k = 0; k < 4; k++) {
          var uu = (time * 0.22 * burn + k / 4) % 1, ring = Math.min(w, d) * (0.7 + 0.25 * uu);
          put(r, 'torus', cx, ud.y + 0.5 + uu * H, cz, 0, time * 0.8 + k, 0, ring, 0.5, ring, col, 0.32 * (1 - uu), 2, 1);
        }
        if (ud.look === 'burner' || ud.look === 'dragon') {
          for (var f = 0; f < 5; f++) {
            var fl = 1 + 0.3 * Math.sin(time * 18 + f * 2.1);
            put(r, 'flame', cx + (f - 2) * w * 0.14, ud.y + 1.1 * fl * burn, cz, 0, f, 0, 1.2, 2.2 * fl * burn, 1.2,
                f % 2 ? '#ffd86a' : '#ff8a2a', 0.9, 2, 1);
          }
        }
      });
    }

    function drawBumpers(r, time) {
      var t = now();
      (ex.bumpers || []).forEach(function (bm) {
        var age = t - (bumpAt[bm.id] || -9), lit = age < 0.35, c = bm.c, top = c[1] + bm.h;
        if (ownLook(r, 'bumper', bm.look, bm, { t: time, lit: lit, age: age })) return;
        var pulse = lit ? 1 : 0.5 + 0.5 * Math.sin(time * 3 + bm.id);
        var D = bm.r * 2;
        put(r, 'cyl', c[0], top + 0.62, c[2], 0, 0, 0, D * (lit ? 1.12 : 1), 0.26, D * (lit ? 1.12 : 1),
            lit ? '#ffffff' : '#ffe84a', 1, 2, lit ? 1 : 0.6);
        put(r, 'star', c[0], top + 0.9, c[2], -Math.PI / 2, time * 0.5, 0, D * 0.55, D * 0.55, 0.4, lit ? '#ff4ad8' : '#ffffff', 1, 2, 1);
        var ring = D + 0.6 + (lit ? 2.4 * (1 - age / 0.35) : 0);
        put(r, 'torus', c[0], c[1] + bm.h * 0.5, c[2], 0, 0, 0, ring, 0.6, ring, '#ff4ad8', 0.35 + 0.45 * pulse, 2, 1);
      });
    }

    function drawRollers(r, time) {
      (ex.rollers || []).forEach(function (rl) {
        if (!live(rl)) return;
        var ball = rollerBall(rl, loc.lc);
        // a puff of dust (or snow) where each one is let go, and again where
        // it smashes at the bottom, so nothing just pops in or out of the air
        var cyc = Math.floor((loc.lc + rl.ph) / rl.period);
        // a gold orb bursts into coins; a pinball just drops out of play
        var puff = rl.look === 'orb' ? 'coin' : (rl.look === 'pinball' || rl.look === 'ghost' || rl.look === 'bee' ? '' : 'dust');
        var rlOwn = lookOf('roller', rl.look);
        if (rlOwn) puff = rlOwn.puff === undefined ? 'dust' : rlOwn.puff;
        if (ball && letGo[rl.id] !== cyc) {
          letGo[rl.id] = cyc;
          if (client.particles && puff) client.particles.burst(puff, [rl.a[0], rl.a[1] + 0.4, rl.a[2]], { radius: rl.r * 1.4 });
        } else if (!ball && letGo[rl.id] === cyc && smashed[rl.id] !== cyc) {
          smashed[rl.id] = cyc;
          if (client.particles && puff) client.particles.burst(puff, [rl.b[0], rl.b[1] + 0.4, rl.b[2]], { radius: rl.r * 1.8 });
          if (rl.look === 'boulder' || rl.look === 'snowball' || rl.look === 'log') playAt('ss_squash', rl.b, 0.35);
        }
        if (!ball) return;
        var p = ball.p, R = rl.r;
        var dx = rl.b[0] - rl.a[0], dz = rl.b[2] - rl.a[2], len = Math.hypot(dx, dz) || 1;
        var fx = dx / len, fz = dz / len, yaw = Math.atan2(dx, dz), roll = ball.u * len / R;
        var look = rl.look || '';
        if (ownLook(r, 'roller', look, rl, { t: time, p: p, u: ball.u, roll: roll, yaw: yaw, dir: [fx, fz], r: R })) return;
        function onRim(theta, out) {
          return [p[0] + fx * Math.sin(theta) * (R + out), p[1] + Math.cos(theta) * (R + out), p[2] + fz * Math.sin(theta) * (R + out)];
        }
        if (look === 'barrel' || look === 'tank' || look === 'log') {
          var tank = look === 'tank', logl = look === 'log';
          put(r, 'cyl', p[0], p[1], p[2], 0, yaw, Math.PI / 2, R * 2, R * (logl ? 3.4 : 2.2), R * 2,
              tank ? '#f4f4f8' : (logl ? '#8a5a32' : '#8a5a2a'), 1, tank ? 1 : 0);
          for (var hb = -1; hb <= 1; hb += 2) {
            put(r, 'cyl', p[0] + Math.cos(yaw) * hb * R * (logl ? 1.7 : 0.7), p[1], p[2] - Math.sin(yaw) * hb * R * (logl ? 1.7 : 0.7),
                0, yaw, Math.PI / 2, R * (logl ? 1.8 : 2.06), logl ? 0.1 : 0.25, R * (logl ? 1.8 : 2.06),
                tank ? '#ff7a2a' : (logl ? '#c8a070' : '#3a3a42'), 1, logl ? 0 : 1);
          }
          for (var st = 0; st < 4; st++) {
            var q = onRim(roll + st * Math.PI / 2, 0.02);
            put(r, 'box', q[0], q[1], q[2], 0, yaw + Math.PI / 2, 0, R * (logl ? 3.3 : 2.1), 0.12, 0.25,
                tank ? '#2a2a32' : (logl ? '#4a2e16' : '#5a3a1a'));
          }
          return;
        }
        if (look === 'bee') {
          // a cloud of bees boiling across: a big one in front, the rest
          // circling it, wings a blur
          for (var bk = 0; bk < 7; bk++) {
            var bang = time * 9 + bk * 0.9, brr = bk ? R * 1.1 : 0;
            var bx = p[0] + Math.cos(bang) * brr - fx * bk * 0.3, by = p[1] + Math.sin(time * 7 + bk) * 0.5 + (bk ? 0.3 : 0);
            var bz = p[2] + Math.sin(bang) * brr - fz * bk * 0.3, bs = bk ? 0.55 : 1.0;
            put(r, 'sph', bx, by, bz, 0, yaw, 0, 1.2 * bs, 1.0 * bs, 1.6 * bs, '#ffc820');
            put(r, 'box', bx, by, bz, 0, yaw, 0, 1.24 * bs, 0.3 * bs, 0.3 * bs, '#1a1a1e');
            put(r, 'box', bx, by + 0.6 * bs, bz, 0, yaw, Math.sin(time * 60 + bk) * 0.5, 1.8 * bs, 0.05, 0.6 * bs,
                '#e8f4ff', 0.55, 3, 0.3);
          }
          return;
        }
        if (look === 'ghost') {
          // a ghost swooping across: a sheet with its arms out, wailing, a
          // wisp trailing behind it
          var gb = Math.sin(time * 6 + rl.id) * 0.3, cyw = Math.cos(yaw), syw = Math.sin(yaw);
          put(r, 'sph', p[0], p[1] + 0.6 + gb, p[2], 0, 0, 0, R * 1.4, R * 1.4, R * 1.4, '#f0f6ff', 0.85, 3, 0.6);
          put(r, 'cone', p[0], p[1] - 0.7 + gb, p[2], 0, yaw, 0, R * 1.8, R * 1.7, R * 1.8, '#f0f6ff', 0.8, 3, 0.5);
          for (var gs2 = -1; gs2 <= 1; gs2 += 2) {
            put(r, 'sph', p[0] + fx * R * 0.62 + cyw * gs2 * R * 0.3, p[1] + 0.85 + gb, p[2] + fz * R * 0.62 - syw * gs2 * R * 0.3,
                0, 0, 0, 0.36, 0.56, 0.3, '#1a1a2a', 1, 0);
            put(r, 'box', p[0] + cyw * gs2 * R * 0.95, p[1] + gb, p[2] - syw * gs2 * R * 0.95, 0, yaw, gs2 * 0.6,
                0.5, 0.5, R * 1.2, '#f0f6ff', 0.75, 3, 0.4);
          }
          for (var gw = 1; gw < 6; gw++) {
            var gws = R * (1.2 - gw * 0.15);
            put(r, 'sph', p[0] - fx * gw * 1.1, p[1] + Math.sin(time * 5 + gw) * 0.3, p[2] - fz * gw * 1.1, 0, 0, 0,
                gws, gws, gws, '#e8f0ff', 0.4 - gw * 0.06, 3, 0.3);
          }
          return;
        }
        if (look === 'dice') {
          drawDie(r, p, R, fx, fz, roll, rl.id);
          return;
        }
        if (look === 'hail') {
          var hb = Math.abs(Math.sin(ball.u * Math.PI * 5)) * R * 1.2;
          put(r, 'sph', p[0], p[1] + hb, p[2], roll, yaw, 0, R * 2, R * 2, R * 2, '#e8f8ff', 0.92, 3, 0.15);
          for (var kn = 0; kn < 6; kn++) {
            var qa = onRim(roll + kn * 1.05, -0.25);
            put(r, 'sph', qa[0] + Math.cos(kn * 2.1) * R * 0.3, qa[1] + hb, qa[2] + Math.sin(kn * 2.1) * R * 0.3, 0, 0, 0,
                R * 0.8, R * 0.7, R * 0.8, '#cfeefc', 0.9, 3, 0.1);
          }
          return;
        }
        if (look === 'cannonball') {
          // a round shot: black iron, a trail of smoke and sparks behind it
          put(r, 'sph', p[0], p[1], p[2], 0, 0, 0, R * 2, R * 2, R * 2, '#1e1e24', 1, 1);
          for (var tr = 1; tr < 6; tr++) {
            var back = tr * 1.3;
            put(r, 'sph', p[0] - fx * back, p[1] + tr * 0.06, p[2] - fz * back, 0, 0, 0, R * (0.9 + tr * 0.25), R * (0.9 + tr * 0.25),
                R * (0.9 + tr * 0.25), tr < 2 ? '#ffb84a' : '#c8c4bc', (0.55 - tr * 0.09), tr < 2 ? 2 : 3, tr < 2 ? 1 : 0.1);
          }
          return;
        }
        var body = { pinball: '#e8ecf4', boulder: '#9a8a70', snowball: '#f8fcff', bowling: '#2a1a3a', orb: '#ffd84a',
                     pea: '#6ac83a' }[look] || '#c8c8d0';
        put(r, 'sph', p[0], p[1], p[2], roll, yaw, 0, R * 2, R * 2, R * 2, body, 1, look === 'pinball' || look === 'orb' ? 1 : 0,
            look === 'orb' ? 0.4 : 0);
        var marks = look === 'bowling' ? 3 : (look === 'pinball' || look === 'pea' ? 0 : 5);
        for (var m = 0; m < marks; m++) {
          var qm = onRim(roll + m * 1.3, look === 'bowling' ? -0.12 : -0.2);
          var side = (m % 3 - 1) * 0.35 * R;
          qm[0] += Math.cos(yaw) * side; qm[2] -= Math.sin(yaw) * side;
          put(r, 'sph', qm[0], qm[1], qm[2], 0, 0, 0, R * (look === 'bowling' ? 0.28 : 0.7), R * (look === 'bowling' ? 0.28 : 0.6),
              R * (look === 'bowling' ? 0.28 : 0.7), look === 'bowling' ? '#0a0a10' : (look === 'snowball' ? '#e8f4ff' : '#7a6a52'));
        }
        if (look === 'snowball' && client.particles && Math.random() < 0.3) {
          client.particles.spawn({ p: [p[0], p[1] - R + 0.3, p[2]], v: [(Math.random() - 0.5) * 4, 3, (Math.random() - 0.5) * 4],
            life: 0.6, size: 0.6, grow: 0.5, gravity: -10, spin: 2, blend: 'normal', shape: 'smoke', colors: ['#ffffff', '#e8f4ff'] });
        }
      });
    }

    /* A die tumbling along (fx, fz): a white cube turning over and over,
       every face with its pips (opposite faces add up to seven). */
    var DIE_FACES = [[[0, 1, 0], 1], [[0, -1, 0], 6], [[1, 0, 0], 2], [[-1, 0, 0], 5], [[0, 0, 1], 3], [[0, 0, -1], 4]];
    var DIE_PIPS = { 1: [[0, 0]], 2: [[-1, -1], [1, 1]], 3: [[-1, -1], [0, 0], [1, 1]], 4: [[-1, -1], [-1, 1], [1, -1], [1, 1]],
                     5: [[-1, -1], [-1, 1], [0, 0], [1, -1], [1, 1]], 6: [[-1, -1], [-1, 0], [-1, 1], [1, -1], [1, 0], [1, 1]] };
    function drawDie(r, p, R, fx, fz, roll, id) {
      // it turns about the level axis across its way: about x going along
      // z, about z going along x
      var alongZ = Math.abs(fz) >= Math.abs(fx), th = alongZ ? (fz >= 0 ? roll : -roll) : (fx >= 0 ? -roll : roll);
      var c = Math.cos(th), sn = Math.sin(th);
      function turn(v) {
        return alongZ ? [v[0], v[1] * c - v[2] * sn, v[1] * sn + v[2] * c] : [v[0] * c - v[1] * sn, v[0] * sn + v[1] * c, v[2]];
      }
      var cy = p[1] + R * 0.15, h = R * 0.95;
      put(r, 'box', p[0], cy, p[2], alongZ ? th : 0, 0, alongZ ? 0 : th, h * 2, h * 2, h * 2, '#fbf8f0');
      DIE_FACES.forEach(function (fc) {
        var nrm = fc[0], pips = DIE_PIPS[fc[1]], k = h * 0.5;
        var ua = nrm[0] ? [0, 1, 0] : [1, 0, 0], va = nrm[2] ? [0, 1, 0] : [0, 0, 1];
        if (nrm[1]) { ua = [1, 0, 0]; va = [0, 0, 1]; }
        pips.forEach(function (pp) {
          var q = turn([nrm[0] * h * 1.01 + (ua[0] * pp[0] + va[0] * pp[1]) * k, nrm[1] * h * 1.01 + (ua[1] * pp[0] + va[1] * pp[1]) * k,
                        nrm[2] * h * 1.01 + (ua[2] * pp[0] + va[2] * pp[1]) * k]);
          put(r, 'sph', p[0] + q[0], cy + q[1], p[2] + q[2], 0, 0, 0, h * 0.34, h * 0.34, h * 0.34, fc[1] === 1 ? '#e8302a' : '#1a1a1e');
        });
      });
    }

    var CR_LOOK = { stone: ['#c8a868', '#8a6a3a', '#3ad8a8'], toy: ['#ff5a8a', '#ffd84a', '#3ad8ff'],
                    iron: ['#5a5e66', '#2a2a2e', '#ff6a2a'], ice: ['#bfe4f4', '#7ab8e8', '#ffffff'] };
    /* A giant's boot coming down out of the sky, his trouser leg going up
       out of sight; or his fork, held in a fist the size of a cottage.  The
       giant is one of the maps' mannequins (static/js/game/mannequin.js),
       so his leg and his fist are in its colours. */
    var MQ = global.Mannequin;
    var GIANT = { legs: MQ ? MQ.LEGS : '#3a3d42', cuff: MQ ? MQ.shade(MQ.LEGS, -0.25) : '#2b2d31',
                  skin: MQ ? MQ.SKIN : '#e8d9b8', knuckle: MQ ? MQ.shade(MQ.SKIN, -0.08) : '#d6c8a9' };
    function drawGiantCrusher(r, cr, h, time) {
      var x0 = cr.rect[0], x1 = cr.rect[1], z0 = cr.rect[2], z1 = cr.rect[3];
      var cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, w = x1 - x0, d = z1 - z0, bot = cr.y + h, t = cr.t;
      var alongX = w >= d, L = Math.max(w, d), W = Math.min(w, d);
      var yaw = alongX ? Math.PI / 2 : 0;
      if (cr.look === 'boot') {
        put(r, 'box', cx, bot + 0.4, cz, 0, yaw, 0, W, 0.8, L, '#2a1a10');
        put(r, 'box', cx, bot + t * 0.45, cz, 0, yaw, 0, W * 0.94, t * 0.7, L * 0.96, '#6a3a1e');
        var fx = alongX ? 1 : 0, fz = alongX ? 0 : 1;
        put(r, 'sph', cx + fx * L * 0.38, bot + t * 0.42, cz + fz * L * 0.38, 0, yaw, 0, W * 0.95, t * 0.8, L * 0.35, '#7a4424');
        put(r, 'box', cx - fx * L * 0.2, bot + t + 4, cz - fz * L * 0.2, 0, yaw, 0, W * 0.9, 8.5, L * 0.5, '#6a3a1e');
        for (var lc = 0; lc < 4; lc++) {
          put(r, 'box', cx + fx * (L * 0.08 - lc * 1.0), bot + t * 0.82 + lc * 0.5, cz + fz * (L * 0.08 - lc * 1.0), 0, yaw, 0,
              W * 0.6, 0.18, 0.3, '#e8d8a8');
        }
        // (the giant is one of the maps' mannequins: his trousers are its charcoal)
        var legTop = cr.y + cr.up + t + 60;
        put(r, 'cyl', cx - fx * L * 0.2, (bot + t + 8 + legTop) / 2, cz - fz * L * 0.2, 0, 0, 0, W * 1.3, legTop - bot - t - 8, W * 1.3, GIANT.legs);
        put(r, 'cyl', cx - fx * L * 0.2, bot + t + 8.4, cz - fz * L * 0.2, 0, 0, 0, W * 1.36, 1.2, W * 1.36, GIANT.cuff);
      } else {
        // the fork: four tines whose points are what comes down
        for (var k = 0; k < 4; k++) {
          var off = (k - 1.5) / 1.5 * (L / 2 - 0.4);
          put(r, 'box', cx + (alongX ? off : 0), bot + t / 2, cz + (alongX ? 0 : off), 0, 0, 0, 0.5, t, 0.5, '#d8dce4', 1, 1);
          put(r, 'cone', cx + (alongX ? off : 0), bot - 0.3, cz + (alongX ? 0 : off), Math.PI, 0, 0, 0.5, 0.6, 0.5, '#d8dce4', 1, 1);
        }
        put(r, 'box', cx, bot + t + 0.4, cz, 0, yaw, 0, 1.0, 1.2, L, '#d8dce4', 1, 1);
        put(r, 'box', cx, bot + t + 4.0, cz, 0, yaw, 0, 1.2, 6.0, 2.0, '#d8dce4', 1, 1);
        put(r, 'cyl', cx, bot + t + 16, cz, 0, 0, 0, 1.6, 18, 1.6, '#c8a040', 1, 1);
        // (his fist and his forearm are the mannequin's beige)
        put(r, 'sph', cx, bot + t + 26, cz, 0, 0, 0, 9, 8, 7, GIANT.skin);
        for (var fg = 0; fg < 4; fg++) put(r, 'sph', cx + 3.4, bot + t + 23 + fg * 1.6, cz - 1.5 + fg * 1.0, 0, 0, 0, 3, 2, 2.4, GIANT.knuckle);
        put(r, 'cyl', cx, bot + t + 40, cz, 0, 0, 0, 8, 22, 8, GIANT.skin);
      }
    }
    function drawCrushers(r, time) {
      (ex.crushers || []).forEach(function (cr) {
        if (!live(cr)) return;
        var h = crusherDrop(cr, loc.hc);
        if (typeof lookOf('crusher', cr.look) === 'function') {
          var ou = ((((loc.hc + cr.ph) % cr.period) + cr.period) % cr.period) / cr.period, ocyc = Math.floor((loc.hc + cr.ph) / cr.period);
          var oc = [(cr.rect[0] + cr.rect[1]) / 2, (cr.rect[2] + cr.rect[3]) / 2];
          ownLook(r, 'crusher', cr.look, cr, { t: time, y: cr.y + h, h: h, angry: ou > 0.42 && ou < 0.62, at: oc,
                                               w: cr.rect[1] - cr.rect[0], d: cr.rect[3] - cr.rect[2] });
          if (h <= 0.02 && landed[cr.id] !== ocyc) {
            landed[cr.id] = ocyc;
            playAt(lookOf('crusher', cr.look).sound || 'ss_squash', [oc[0], cr.y, oc[1]], 0.6);
            if (client.particles) client.particles.burst('dust', [oc[0], cr.y + 0.4, oc[1]], { radius: 3 });
          }
          return;
        }
        if (cr.look === 'boot' || cr.look === 'fork') {
          drawGiantCrusher(r, cr, h, time);
          var gcyc = Math.floor((loc.hc + cr.ph) / cr.period);
          if (h <= 0.02 && landed[cr.id] !== gcyc) {
            landed[cr.id] = gcyc;
            var gc = [(cr.rect[0] + cr.rect[1]) / 2, cr.y, (cr.rect[2] + cr.rect[3]) / 2];
            playAt(cr.look === 'boot' ? 'ss_beanstalk_stomp' : 'ss_squash', gc, 0.8);
            if (client.particles) client.particles.burst('dust', [gc[0], gc[1] + 0.4, gc[2]], { radius: 4 });
            var me0 = myPos();
            if (cr.look === 'boot' && Math.hypot(gc[0] - me0[0], gc[2] - me0[2]) < 40) shakeUntil = Math.max(shakeUntil, now() + 0.4);
          }
          return;
        }
        var x0 = cr.rect[0], x1 = cr.rect[1], z0 = cr.rect[2], z1 = cr.rect[3];
        var cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, w = x1 - x0, d = z1 - z0, by = cr.y + h + cr.t / 2;
        var look = palette('crusher', cr.look, CR_LOOK) || CR_LOOK.stone;
        var u = ((((loc.hc + cr.ph) % cr.period) + cr.period) % cr.period) / cr.period;
        var angry = u > 0.42 && u < 0.62;
        put(r, 'box', cx, by, cz, 0, 0, 0, w - 0.1, cr.t, d - 0.1, look[0], 1, cr.look === 'iron' ? 1 : 0);
        put(r, 'box', cx, by - cr.t / 2 + 0.2, cz, 0, 0, 0, w, 0.4, d, look[1], 1, 0);
        // a face on each of its four sides, so it glares at you whichever way
        // the course comes at it: brows, eyes that glow before it drops, a grim mouth
        [[0, -1], [0, 1], [-1, 0], [1, 0]].forEach(function (s) {
          var onZ = s[0] === 0, span = onZ ? w : d;
          var fx = onZ ? cx : cx + s[0] * (w / 2 - 0.02), fz = onZ ? cz + s[1] * (d / 2 - 0.02) : cz;
          function feature(off, y, along, tall, deep, tilt, colour, glow) {
            if (onZ) {
              put(r, 'box', fx + off, y, fz, 0, 0, tilt, along, tall, deep, colour, 1, glow ? 2 : 0, glow ? 1 : 0);
            } else {
              put(r, 'box', fx, y, fz + off, -tilt, 0, 0, deep, tall, along, colour, 1, glow ? 2 : 0, glow ? 1 : 0);
            }
          }
          for (var e = -1; e <= 1; e += 2) {
            feature(e * span * 0.22, by + cr.t * 0.14, span * 0.18, cr.t * 0.18, 0.12, 0, angry ? look[2] : '#1a1410', angry);
            feature(e * span * 0.22, by + cr.t * 0.32, span * 0.26, cr.t * 0.08, 0.14, e * 0.3, look[1], false);
          }
          feature(0, by - cr.t * 0.22, span * 0.5, cr.t * 0.1, 0.12, 0, '#1a1410', false);
        });
        // its chains up to the beam
        var top = cr.y + cr.up + cr.t + 1.0;
        for (var c2 = -1; c2 <= 1; c2 += 2) {
          var cy = (by + cr.t / 2 + top) / 2;
          put(r, 'box', cx + c2 * w * 0.3, cy, cz, 0, 0, 0, 0.25, Math.max(0.1, top - by - cr.t / 2), 0.25, '#3a3a42', 1, 1);
        }
        var cyc = Math.floor((loc.hc + cr.ph) / cr.period);
        if (h <= 0.02 && landed[cr.id] !== cyc) {
          landed[cr.id] = cyc;
          playAt('ss_squash', [cx, cr.y, cz], 0.55);
          if (client.particles) client.particles.burst('dust', [cx, cr.y + 0.4, cz], { radius: Math.max(w, d) / 2 });
        }
      });
    }

    function drawFlames(r, time) {
      var rate = (clk.rate && clk.rate[1]) || 1;
      (ex.flames || []).forEach(function (fl, fi) {
        var ph = flamesPhase(fl, loc.bt);
        if (typeof lookOf('flames', fl.look) === 'function') {
          ownLook(r, 'flames', fl.look, fl, { t: time, left: ph < fl.on ? 0 : (1 - ph) * fl.period / rate,
                                              k: ph < fl.on ? Math.min(1, ph / 0.04) * Math.min(1, (fl.on - ph) / 0.04) : 0 });
          return;
        }
        var x0 = fl.rect[0], x1 = fl.rect[1], z0 = fl.rect[2], z1 = fl.rect[3];
        var w = x1 - x0, d = z1 - z0;
        var nx = Math.max(1, Math.round(w / 2.4)), nz = Math.max(1, Math.round(d / 2.4));
        var blue = fl.look === 'blue';
        if (ph < fl.on) {
          var k = Math.min(1, ph / 0.04) * Math.min(1, (fl.on - ph) / 0.04);
          for (var i = 0; i < nx; i++) {
            for (var j = 0; j < nz; j++) {
              var px = x0 + (i + 0.5) * w / nx, pz = z0 + (j + 0.5) * d / nz;
              var fk = 0.8 + 0.25 * Math.sin(time * 22 + i * 1.7 + j * 2.3);
              var H = fl.h * k * fk;
              put(r, 'flame', px, fl.y + H * 0.5, pz, 0, time * 3 + i, 0, 2.2, H, 2.2, blue ? '#5ab8ff' : '#ff6a1a', 0.85, 2, 1);
              put(r, 'flame', px, fl.y + H * 0.35, pz, 0, -time * 2 + j, 0, 1.2, H * 0.7, 1.2, blue ? '#e8f4ff' : '#ffe08a', 0.95, 2, 1);
            }
          }
          put(r, 'box', (x0 + x1) / 2, fl.y + fl.h * 0.5 * k, (z0 + z1) / 2, 0, 0, 0, w + 1.5, fl.h * k, d + 1.5,
              blue ? '#5ab8ff' : '#ff7a2a', 0.12, 2, 1);
        } else {
          var left = (1 - ph) * fl.period / rate;
          if (left < 0.7) {
            for (var e = 0; e < nx * nz * 3; e++) {
              var ex2 = x0 + hash(e * 3.1 + fi) * w, ez = z0 + hash(e * 5.7 + fi) * d;
              put(r, 'sph', ex2, fl.y + 0.3 + hash(e + time * 6) * 0.8, ez, 0, 0, 0, 0.25, 0.25, 0.25,
                  blue ? '#8ad8ff' : '#ffb84a', 0.5 + 0.5 * Math.sin(time * 30 + e), 2, 1);
            }
          }
        }
      });
    }

    function drawLowG(r, time) {
      (ex.lowg || []).forEach(function (z, zi) {
        var w = z.rect[1] - z.rect[0], d = z.rect[3] - z.rect[2], H = z.y1 - z.y0;
        var n = Math.min(40, Math.round(w * d / 60) + 8);
        for (var i = 0; i < n; i++) {
          var seed = hash(i * 9.1 + zi * 4.3);
          var u = (time * (0.03 + seed * 0.04) + seed) % 1;
          var x = z.rect[0] + hash(i * 2.3 + zi) * w + Math.sin(time * 0.5 + i) * 0.8;
          var zz = z.rect[2] + hash(i * 6.7 + zi) * d + Math.cos(time * 0.4 + i) * 0.8;
          put(r, 'sph', x, z.y0 + 0.5 + u * H, zz, 0, 0, 0, 0.35, 0.35, 0.35, i % 3 ? '#bfe8ff' : '#e0c8ff',
              0.6 * Math.sin(u * Math.PI), 2, 1);
        }
      });
    }

    // ------------------------------------------- drawing the newest kit
    /* A rod from a to b (a rope, a cable, a barrel): a cylinder along it. */
    function rod(r, a, b, w, colour, alpha, material, emissive, kind) {
      var dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], len = Math.hypot(dx, dy, dz);
      if (len < 1e-4) return;
      put(r, kind || 'cyl', (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2,
          Math.atan2(Math.hypot(dx, dz), dy), Math.atan2(dx, dz), 0, w, len, w, colour, alpha, material, emissive);
    }

    var CANNON_LOOK = {
      iron: { barrel: '#2a2a32', band: '#c8a040', carriage: '#a8322a', ring: '#5a5e66', fire: '#ffb84a' },
      pea: { barrel: '#4aa83a', band: '#8ad85a', carriage: '#2a6a22', ring: '#3a7a2a', fire: '#c8ff8a' },
      toy: { barrel: '#2a5ae8', band: '#ffd23a', carriage: '#e8302a', ring: '#f4f4f8', fire: '#ffe85a' },
      brass: { barrel: '#c8a040', band: '#8a6a2a', carriage: '#3a2a1a', ring: '#5a4a32', fire: '#ffb84a' }
    };
    /* A witch's cauldron on three legs over a fire, green brew bubbling:
       climb in and it fires you straight up in a burst of green smoke. */
    function drawCauldron(r, c, time, t) {
      var pc = c.p, fy = c.zy, boom = booms[c.id], hot = boom && t - boom < 0.7;
      put(r, 'sph', pc[0], fy + 2.2, pc[2], 0, 0, 0, 4.6, 3.8, 4.6, '#1e1e24', 1, 1);
      put(r, 'torus', pc[0], fy + 3.8, pc[2], 0, 0, 0, 4.2, 0.5, 4.2, '#2a2a32', 1, 1);
      put(r, 'cyl', pc[0], fy + 3.7, pc[2], 0, 0, 0, 3.6, 0.1, 3.6, '#6aff8a', 0.9, 2, 0.8);
      for (var lg = 0; lg < 3; lg++) {
        var la = lg * Math.PI * 2 / 3;
        put(r, 'box', pc[0] + Math.cos(la) * 1.6, fy + 0.5, pc[2] + Math.sin(la) * 1.6, 0, -la, 0.3, 0.4, 1.2, 0.4, '#1e1e24', 1, 1);
      }
      for (var bb = 0; bb < 5; bb++) {
        var bu = (time * 0.8 + bb / 5) % 1, bs = 0.5 + bu * 0.4;
        put(r, 'sph', pc[0] + Math.sin(bb * 2.1) * 1.0, fy + 3.8 + bu * 1.5, pc[2] + Math.cos(bb * 1.7) * 1.0, 0, 0, 0,
            bs, bs, bs, '#8aff9a', 0.7 * (1 - bu), 2, 0.6);
      }
      put(r, 'cone', pc[0], fy + 0.45, pc[2], 0, time * 3, 0, 1.4, 1.0 + 0.3 * Math.sin(time * 14), 1.4, '#ff8a2a', 0.85, 2, 1);
      if (ride && ride.kind === 'cannon' && ride.spec === c && !ride.fired) {
        put(r, 'sph', pc[0], fy + 4.4, pc[2], 0, 0, 0, 2.6, 1.2, 2.6, '#8aff9a', 0.4 + 0.3 * Math.sin(time * 30), 2, 1);
      }
      if (hot) {
        var ha = (t - boom) / 0.7;
        put(r, 'sph', pc[0], fy + 4 + ha * 7, pc[2], 0, 0, 0, 3 + ha * 5, 3 + ha * 7, 3 + ha * 5, '#6aff8a', 0.5 * (1 - ha), 2, 1);
      }
    }
    /* A dice cup on a stand: climb in, it rattles you about, then tips
       you out like a die. */
    function drawCup(r, c, time, t) {
      var yaw = cannonYaw(c, loc.hc), p = c.p, L = c.barrel || 3, cp = Math.cos(c.pitch);
      var dir = [Math.sin(yaw) * cp, Math.sin(c.pitch), Math.cos(yaw) * cp], base = c.zy;
      var inside = ride && ride.kind === 'cannon' && ride.spec === c && !ride.fired;
      var boom = booms[c.id], age = boom ? t - boom : 9;
      var jig = inside ? Math.sin(time * 40) * 0.3 : 0, kick = age < 0.5 ? Math.sin(age / 0.5 * Math.PI) * 0.8 : 0;
      put(r, 'cyl', p[0], base + 0.3, p[2], 0, -yaw, 0, 5.2, 0.6, 5.2, '#6a3a1a');
      put(r, 'cyl', p[0], base + 0.65, p[2], 0, -yaw, 0, 4.6, 0.1, 4.6, '#2a7a4a');
      put(r, 'cyl', p[0], (base + 0.7 + p[1]) / 2, p[2], 0, 0, 0, 1.0, p[1] - base - 0.7, 1.0, '#e8b830', 1, 1);
      var back = [p[0] - dir[0] * (L * 0.3 + kick), p[1] - dir[1] * (L * 0.3 + kick) + jig * 0.3, p[2] - dir[2] * (L * 0.3 + kick)];
      var tip = [p[0] + dir[0] * (L - kick), p[1] + dir[1] * (L - kick) + jig * 0.3, p[2] + dir[2] * (L - kick)];
      var pitch = Math.atan2(Math.hypot(dir[0], dir[2]), dir[1]);
      rod(r, back, tip, 3.6, '#7a3a1c', 1, 0);
      put(r, 'sph', back[0], back[1], back[2], 0, 0, 0, 3.6, 3.6, 3.6, '#7a3a1c');
      put(r, 'torus', tip[0], tip[1], tip[2], pitch, yaw, 0, 3.8, 0.7, 3.8, '#e8b830', 1, 1);
      put(r, 'cyl', tip[0] - dir[0] * 0.25, tip[1] - dir[1] * 0.25, tip[2] - dir[2] * 0.25, pitch, yaw, 0, 3.1, 0.1, 3.1, '#1e1008');
      var mid = lerp3(back, tip, 0.42);
      put(r, 'cyl', mid[0], mid[1], mid[2], pitch, yaw, 0, 3.8, 0.5, 3.8, '#e8302a');
      put(r, 'cyl', mid[0], mid[1], mid[2], pitch, yaw, 0, 3.85, 0.16, 3.85, '#ffd23a');
      // dice rattling at its mouth while somebody is in it; thrown out with them
      if (inside) {
        for (var dk = 0; dk < 2; dk++) {
          var dq = lerp3(back, tip, 0.85);
          put(r, 'box', dq[0] + (dk ? 0.7 : -0.7), dq[1] + 0.4 + Math.abs(Math.sin(time * 30 + dk)) * 0.6, dq[2],
              time * 9 + dk, 0, 0, 1.0, 1.0, 1.0, '#fbf8f0');
        }
      }
      if (age < 0.9) {
        for (var dd = 0; dd < 3; dd++) {
          var at = cannonRider(c, yaw, age * (0.5 + dd * 0.12)).p;
          put(r, 'box', at[0] + (dd - 1) * 1.4, at[1] + 1.6 + dd * 0.4, at[2] + (dd - 1) * 0.9, age * 14 + dd, 0, age * 9, 1.1, 1.1, 1.1, '#fbf8f0');
        }
      }
    }
    /* A pea pod on its stalk: split along its top, three peas inside; climb
       in and it snaps shut and flicks you off its tip. */
    function drawPod(r, c, time, t) {
      var yaw = cannonYaw(c, loc.hc), p = c.p, L = (c.barrel || 4) * 1.4, cp = Math.cos(c.pitch);
      var dir = [Math.sin(yaw) * cp, Math.sin(c.pitch), Math.cos(yaw) * cp], base = c.zy;
      var inside = ride && ride.kind === 'cannon' && ride.spec === c && !ride.fired;
      var boom = booms[c.id], age = boom ? t - boom : 9, flick = age < 0.4 ? Math.sin(age / 0.4 * Math.PI) * 0.6 : 0;
      put(r, 'cyl', p[0], (base + p[1]) / 2, p[2], 0, 0, 0.12, 1.4, p[1] - base, 1.4, '#3a8a2a');
      put(r, 'leaf', p[0] - 1.2, base + 1.2, p[2], 0.6, yaw + 1.2, 0, 3.0, 0.2, 4.4, '#4aa83a');
      put(r, 'leaf', p[0] + 1.2, base + 0.8, p[2], 0.6, yaw - 1.6, 0, 2.6, 0.2, 4.0, '#5ab84a');
      var back = [p[0] - dir[0] * L * 0.45, p[1] - dir[1] * L * 0.45 - flick, p[2] - dir[2] * L * 0.45];
      var tip = [p[0] + dir[0] * L * 0.55, p[1] + dir[1] * L * 0.55 + flick, p[2] + dir[2] * L * 0.55];
      var pitch = Math.atan2(Math.hypot(dir[0], dir[2]), dir[1]);
      var open = inside ? 0.05 : 0.6;
      for (var hs = -1; hs <= 1; hs += 2) {
        var sx = Math.cos(yaw) * hs * open, sz = -Math.sin(yaw) * hs * open;
        rod(r, [back[0] + sx, back[1], back[2] + sz], [tip[0] + sx, tip[1], tip[2] + sz], 2.2, hs > 0 ? '#5ac83a' : '#4ab02a', 1, 0);
      }
      put(r, 'sph', back[0], back[1], back[2], 0, 0, 0, 2.6, 2.6, 2.6, '#4ab02a');
      put(r, 'cone', tip[0], tip[1], tip[2], pitch, yaw, 0, 2.2, 2.0, 2.2, '#5ac83a');
      for (var pk = 0; pk < 3; pk++) {
        var q = lerp3(back, tip, 0.25 + pk * 0.22);
        put(r, 'sph', q[0], q[1] + 0.5 + (inside ? Math.abs(Math.sin(time * 20 + pk)) * 0.3 : 0), q[2], 0, 0, 0, 1.6, 1.6, 1.6, '#7ad84a');
      }
      if (age < 0.9) {
        for (var pf = 0; pf < 3; pf++) {
          var at = cannonRider(c, yaw, age * (0.55 + pf * 0.1)).p;
          put(r, 'sph', at[0] + (pf - 1) * 1.2, at[1] + 2.0 + pf * 0.5, at[2], 0, 0, 0, 1.4, 1.4, 1.4, '#7ad84a');
        }
      }
    }
    function drawCannons(r, time) {
      var t = now();
      (ex.cannons || []).forEach(function (c) {
        if (c.look === 'cauldron') { drawCauldron(r, c, time, t); return; }
        if (c.look === 'cup') { drawCup(r, c, time, t); return; }
        if (c.look === 'pod') { drawPod(r, c, time, t); return; }
        var yaw = cannonYaw(c, loc.hc), look = palette('cannon', c.look, CANNON_LOOK) || CANNON_LOOK.iron;
        var p = c.p, L = c.barrel || 4, cp = Math.cos(c.pitch), dir = [Math.sin(yaw) * cp, Math.sin(c.pitch), Math.cos(yaw) * cp];
        if (ownLook(r, 'cannon', c.look, c, {
          t: time, yaw: yaw, dir: dir, tip: [p[0] + dir[0] * L, p[1] + dir[1] * L, p[2] + dir[2] * L],
          back: [p[0] - dir[0] * L * 0.35, p[1] - dir[1] * L * 0.35, p[2] - dir[2] * L * 0.35],
          age: booms[c.id] ? t - booms[c.id] : 9, inside: !!(ride && ride.kind === 'cannon' && ride.spec === c && !ride.fired) })) return;
        var base = c.zy;
        // the swivel and the carriage turning on it
        put(r, 'cyl', p[0], base + 0.25, p[2], 0, -yaw, 0, 5.6, 0.5, 5.6, look.ring, 1, 1);
        for (var s = -1; s <= 1; s += 2) {
          var cx = p[0] + Math.cos(yaw) * s * 1.5, cz = p[2] - Math.sin(yaw) * s * 1.5;
          put(r, 'box', cx, (base + 0.5 + p[1] + 0.6) / 2, cz, 0, yaw, 0, 0.5, p[1] + 0.6 - base - 0.5, 3.4, look.carriage);
          put(r, 'cyl', cx + Math.cos(yaw) * s * 0.4, base + 1.4, cz - Math.sin(yaw) * s * 0.4, 0, yaw, Math.PI / 2,
              2.4, 0.4, 2.4, look.band, 1, 1);
        }
        // the barrel, banded, its mouth flared, cocked back on the bang
        var kick = 0, boom = booms[c.id];
        if (boom && t - boom < 0.5) kick = Math.sin((t - boom) / 0.5 * Math.PI) * 0.9;
        var back = [p[0] - dir[0] * (L * 0.35 + kick), p[1] - dir[1] * (L * 0.35 + kick), p[2] - dir[2] * (L * 0.35 + kick)];
        var tip = [p[0] + dir[0] * (L - kick), p[1] + dir[1] * (L - kick), p[2] + dir[2] * (L - kick)];
        var pitch = Math.atan2(Math.hypot(dir[0], dir[2]), dir[1]);
        rod(r, back, tip, 2.4, look.barrel, 1, c.look === 'pea' ? 0 : 1);
        for (var k = 0; k < 3; k++) {
          var f = 0.15 + k * 0.32, q = lerp3(back, tip, f);
          put(r, 'cyl', q[0], q[1], q[2], pitch, yaw, 0, 2.7, 0.35, 2.7, look.band, 1, 1);
        }
        put(r, 'torus', tip[0], tip[1], tip[2], pitch, yaw, 0, 3.0, 0.7, 3.0, look.band, 1, 1);
        put(r, 'sph', back[0], back[1], back[2], 0, 0, 0, 2.5, 2.5, 2.5, look.barrel, 1, 1);
        // the fuse spitting while somebody is in it
        if (ride && ride.kind === 'cannon' && ride.spec === c && !ride.fired) {
          put(r, 'sph', back[0], back[1] + 1.4, back[2], 0, 0, 0, 0.5, 0.5, 0.5, '#ffe85a', 0.6 + 0.4 * Math.sin(time * 40), 2, 1);
        }
        // a swivel's aim, for whoever is timing it: dots along the arc it
        // would fire you on now, and a ring where it would set you down
        if (c.amp) {
          var T = cannonFlight(c, yaw);
          for (var d = 1; d < 9; d++) {
            var u = ((d / 9) + time * 0.4) % 1, at = cannonRider(c, yaw, T * u).p;
            put(r, 'sph', at[0], at[1] + 2.7, at[2], 0, 0, 0, 0.55, 0.55, 0.55, look.fire, 0.55, 2, 1);
          }
          var land = cannonRider(c, yaw, T).p;
          put(r, 'torus', land[0], land[1] - LAND_CLEAR + 0.15, land[2], 0, time, 0, 4.2, 0.4, 4.2, look.fire, 0.7, 2, 1);
        }
      });
    }

    var ZIP_LOOK = {
      rope: { cable: '#c8b08a', frame: '#5a5e66', wheel: '#2a2a32', bar: '#e8302a' },
      steel: { cable: '#a8b0bc', frame: '#3a3e46', wheel: '#1a1a1e', bar: '#ffd23a' },
      ice: { cable: '#e8f8ff', frame: '#7ab8e8', wheel: '#bfe8ff', bar: '#ffffff' },
      vine: { cable: '#3a8a2a', frame: '#6a4a2a', wheel: '#2a5a1a', bar: '#8ad85a' },
      rainbow: { cable: '#ffffff', frame: '#ff5a8a', wheel: '#ffd23a', bar: '#3ac8ff' }
    };
    function trolley(r, top, d, look, swing) {
      var yaw = Math.atan2(d[0], d[2]);
      put(r, 'cyl', top[0], top[1] + 0.2, top[2], 0, yaw, Math.PI / 2, 0.9, 0.5, 0.9, look.wheel, 1, 1);
      put(r, 'box', top[0], top[1] - 0.35, top[2], 0, yaw, 0, 0.3, 1.1, 1.4, look.frame, 1, 1);
      var bar = [top[0] + Math.sin(swing) * 0.2, top[1] - 1.1, top[2]];
      put(r, 'box', bar[0], bar[1], bar[2], 0, yaw + Math.PI / 2, 0, 0.3, 0.3, 2.4, look.bar, 1, 0);
      rod(r, [top[0], top[1] - 0.6, top[2]], bar, 0.12, look.frame, 1, 1);
    }
    function drawZips(r, time) {
      var zips = ex.zips || [];
      if (!zips.length) return;
      zips.forEach(function (z) {
        if (z.path) return;                       // a slide: the chute is the course's
        var pts = zipPoints(z), look = palette('zip', z.look, ZIP_LOOK) || ZIP_LOOK.rope;
        if (ownLook(r, 'zip', z.look, z, { t: time, points: pts })) return;
        for (var k = 1; k < pts.length; k++) rod(r, pts[k - 1], pts[k], 0.24, look.cable, 1, 0);
        // the next trolley waiting at the top
        var top = zipAt(z, 0.8);
        trolley(r, top.p, top.d, look, Math.sin(time * 2) * 0.3);
      });
      // everybody riding one hangs from a trolley of their own
      var pr = ax.pr || {};
      Object.keys(pr).forEach(function (key) {
        var id = parseInt(key, 10), flags = pr[key][3] || 0;
        if (!(flags & 16)) return;
        if (id === client.myId && !client.thirdPerson && ride) return;
        var pos = playerPos(id);
        if (!pos) return;
        var best = null, bd = 1e9;
        zips.forEach(function (z) {
          if (z.path) return;
          var pts = zipPoints(z);
          for (var k = 0; k < pts.length; k++) {
            var dd = Math.hypot(pts[k][0] - pos[0], pts[k][2] - pos[2]);
            if (dd < bd) { bd = dd; best = z; }
          }
        });
        if (!best || bd > 12) return;
        var look = palette('zip', best.look, ZIP_LOOK) || ZIP_LOOK.rope, a = best.a, b = best.b;
        var d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(d[0], d[1], d[2]) || 1;
        trolley(r, [pos[0], pos[1] + (best.hang === undefined ? HANG : best.hang), pos[2]], [d[0] / l, d[1] / l, d[2] / l], look, 0);
      });
    }

    var CARRIER_LOOK = {
      trapeze: ['#e8302a', '#ffd23a', '#d8c8a8'], platform: ['#a8763a', '#5a3a1e', '#d8c8a8'],
      metronome: ['#5a2a1a', '#c8a040', '#2a1a10'], chandelier: ['#e8f8ff', '#bfe8ff', '#c8d8e8'],
      vine: ['#4aa83a', '#2a6a22', '#3a8a2a'], cargo: ['#8a5a2a', '#c8a040', '#a8a8a8'],
      cloud: ['#ffffff', '#e8f0ff', '#ffffff'], bee: ['#ffd23a', '#1a1a1e', '#e8f4ff'],
      lift: ['#5a6a7a', '#ffd23a', '#2a2a32'], ladder: ['#c8302a', '#ffd23a', '#8a5a2a']
    };
    function drawCarriers(r, time) {
      (ex.carriers || []).forEach(function (cr) {
        var d = carrierDeck(cr, loc.hc), look = palette('carrier', cr.look, CARRIER_LOOK) || CARRIER_LOOK.platform;
        var u = carrierDir(cr), yaw = Math.atan2(u[0], u[1]), dims = cr.deck || [5, 5];
        var docked = carrierDocked(cr, loc.hc), hang = cr.hang || 0;
        if (ownLook(r, 'carrier', cr.look, cr, { t: time, p: d, yaw: yaw, near: docked[0], far: docked[1] })) return;
        var w = dims[0], dd = dims[1], cy = Math.cos(yaw), sy = Math.sin(yaw);
        function corner(a, b) { return [d[0] + cy * a + sy * b, d[1], d[2] - sy * a + cy * b]; }
        if (cr.kind === 'swing' && !cr.inverted) {
          // the ropes up to the pivot, from the deck's corners or the bar's ends
          var c = cr.c;
          if (hang) {
            rod(r, c, corner(-w / 2, 0), 0.18, look[2], 1, 0);
            rod(r, c, corner(w / 2, 0), 0.18, look[2], 1, 0);
          } else {
            [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (s) {
              rod(r, c, corner(s[0] * w * 0.45, s[1] * dd * 0.45), 0.16, look[2], 1, 0);
            });
          }
          put(r, 'cyl', c[0], c[1], c[2], 0, yaw, Math.PI / 2, 1.2, 1.6, 1.2, '#5a5e66', 1, 1);
        } else if (cr.kind === 'swing') {
          // a metronome's rod standing on its pivot, the weight riding it
          rod(r, cr.c, d, 0.9, look[1], 1, 1);
          put(r, 'cyl', cr.c[0], cr.c[1], cr.c[2], 0, yaw, Math.PI / 2, 2.2, 2.0, 2.2, look[1], 1, 1);
        }
        var lk = cr.look || 'platform';
        if (hang) {
          // a bar to hang from
          put(r, 'cyl', d[0], d[1], d[2], 0, yaw, Math.PI / 2, 0.45, w, 0.45, look[0], 1, lk === 'trapeze' ? 0 : 1);
          if (lk === 'vine') {
            for (var lv = 0; lv < 3; lv++) {
              put(r, 'leaf', d[0] + cy * (lv - 1) * 1.2, d[1] + 0.5, d[2] - sy * (lv - 1) * 1.2, 0.4, yaw + lv, 0, 1.4, 0.2, 2.0, look[1]);
            }
          }
        } else if (lk === 'cloud') {
          put(r, 'sph', d[0], d[1] - 1.0, d[2], 0, 0, 0, w * 1.15, 2.6, dd * 1.15, look[0], 1, 0);
          for (var cl = 0; cl < 5; cl++) {
            var ca = cl / 5 * Math.PI * 2 + time * 0.3;
            put(r, 'sph', d[0] + Math.cos(ca) * w * 0.45, d[1] - 1.2 + Math.sin(time + cl) * 0.2, d[2] + Math.sin(ca) * dd * 0.45,
                0, 0, 0, w * 0.5, 2.2, dd * 0.5, look[1], 1, 0);
          }
        } else if (lk === 'bee') {
          // a bumblebee carrying a basket: its body over the deck, wings a blur
          put(r, 'box', d[0], d[1] - 0.35, d[2], 0, yaw, 0, w, 0.7, dd, '#c8902a', 1, 0);
          var by = d[1] + 6.5;
          put(r, 'sph', d[0], by, d[2], 0, yaw, 0, 3.6, 3.2, 5.2, look[0]);
          for (var st = -1; st <= 1; st++) put(r, 'box', d[0] + sy * st * 1.4, by, d[2] + cy * st * 1.4, 0, yaw, 0, 3.7, 3.3, 0.5, look[1]);
          put(r, 'sph', d[0] + sy * 2.9, by + 0.4, d[2] + cy * 2.9, 0, yaw, 0, 2.4, 2.4, 2.4, look[1]);
          var flap = Math.sin(time * 40) * 0.5;
          for (var wg = -1; wg <= 1; wg += 2) {
            put(r, 'box', d[0] + cy * wg * 2.6, by + 1.6, d[2] - sy * wg * 2.6, 0, yaw, wg * (0.4 + flap), 3.6, 0.1, 2.6, look[2], 0.55, 3, 0.3);
          }
          [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (s) {
            rod(r, [d[0], by - 1.5, d[2]], corner(s[0] * w * 0.42, s[1] * dd * 0.42), 0.12, '#1a1a1e', 1, 0);
          });
        } else if (lk === 'metronome') {
          put(r, 'box', d[0], d[1] - 1.1, d[2], 0, yaw, 0, w, 2.2, dd, look[1], 1, 1);
          put(r, 'box', d[0], d[1] - 0.1, d[2], 0, yaw, 0, w + 0.3, 0.2, dd + 0.3, look[0], 1, 0);
        } else if (lk === 'chandelier') {
          put(r, 'cyl', d[0], d[1] - 0.3, d[2], 0, time * 0.2, 0, w, 0.6, dd, look[1], 0.9, 3, 0.2);
          for (var cc = 0; cc < 10; cc++) {
            var a2 = cc / 10 * Math.PI * 2;
            put(r, 'cone', d[0] + Math.cos(a2) * w * 0.46, d[1] - 1.4, d[2] + Math.sin(a2) * dd * 0.46, Math.PI, 0, 0, 0.5, 1.8, 0.5,
                look[0], 0.85, 2, 0.6);
          }
        } else {
          // a deck: planks (a swing's seat, a pallet, a lift's floor)
          put(r, 'box', d[0], d[1] - 0.4, d[2], 0, yaw, 0, w, 0.8, dd, look[0], 1, lk === 'lift' ? 1 : 0);
          put(r, 'box', d[0], d[1] - 0.9, d[2], 0, yaw, 0, w - 0.6, 0.3, dd - 0.6, look[1], 1, 0);
          if (lk === 'cargo') {
            put(r, 'box', d[0] + cy * w * 0.3, d[1] + 0.9, d[2] - sy * w * 0.3, 0, yaw, 0, 1.6, 1.8, 1.6, '#c8a070');
          }
        }
        // the lamp at the boarding zone: green while it docks, amber while it comes
        var z = cr.zone, zx = (z[0] + z[1]) / 2, zz = (z[2] + z[3]) / 2;
        put(r, 'cyl', zx, cr.zy + 0.06, zz, 0, 0, 0, Math.min(z[1] - z[0], z[3] - z[2]), 0.06,
            Math.min(z[1] - z[0], z[3] - z[2]), docked[0] ? '#5aff8a' : '#ffb84a', 0.35 + (docked[0] ? 0.3 : 0.1 * Math.sin(time * 6)), 2, 1);
      });
    }

    var PORTAL_LOOK = {
      mirror: { yes: '#7ad8ff', no: '#ff3a5a', rim: '#c8a040' }, door: { yes: '#8aff7a', no: '#ff5a3a', rim: '#5a3a2a' },
      square: { yes: '#5aff6a', no: '#ff3a3a', rim: '#e8b830' },
      '': { yes: '#8a7aff', no: '#ff4a8a', rim: '#ffffff' }
    };
    function drawPortals(r, time) {
      (ex.portals || []).forEach(function (pt) {
        var d = portalDest(pt, loc.bt), look = palette('portal', pt.look, PORTAL_LOOK) || PORTAL_LOOK[''];
        var c = pt.c, R = (pt.r || 2) * 1.25, yaw = pt.face === undefined ? (pt.yaw || 0) : pt.face;
        if (ownLook(r, 'portal', pt.look, pt, { t: time, ok: d.ok, yaw: yaw })) return;
        var col = d.ok ? look.yes : look.no, cy = c[1] + R * 1.15;
        if (pt.look === 'square') {
          // a square of snakes and ladders: its edge lit green while it is
          // a ladder (a little ladder stands on it), red while it is a snake
          // (a snake rears out of it, hissing)
          var sq = (pt.r || 2) * 2.1, fy = c[1] + 0.14, glow = 0.7 + 0.3 * Math.sin(time * 6);
          for (var e = 0; e < 4; e++) {
            var ea = e * Math.PI / 2;
            put(r, 'box', c[0] + Math.cos(ea) * sq / 2, fy, c[2] + Math.sin(ea) * sq / 2, 0, ea, 0, 0.4, 0.16, sq + 0.4, col, glow, 2, 1);
          }
          put(r, 'cyl', c[0], c[1] + 3.2, c[2], 0, 0, 0, sq * 0.85, 6.2, sq * 0.85, col, 0.1 + 0.05 * Math.sin(time * 3), 2, 0.6);
          if (d.ok) {
            for (var lr = -1; lr <= 1; lr += 2) put(r, 'box', c[0], c[1] + 1.7, c[2] + lr * 0.75, 0, 0, 0, 0.25, 3.2, 0.25, '#e8a85a');
            for (var lg = 0; lg < 4; lg++) put(r, 'box', c[0], c[1] + 0.5 + lg * 0.8, c[2], 0, 0, 0, 0.2, 0.2, 1.5, '#ffd27a');
          } else {
            var rear = 0.5 + 0.5 * Math.sin(time * 5);
            put(r, 'torus', c[0], c[1] + 0.35, c[2], 0, time, 0, 2.4, 0.7, 2.4, '#3aa84a');
            put(r, 'cyl', c[0], c[1] + 1.3, c[2], 0, 0, 0.15 * Math.sin(time * 4), 0.8, 1.8, 0.8, '#3aa84a');
            put(r, 'sph', c[0], c[1] + 2.4 + rear * 0.3, c[2], 0, 0, 0, 1.3, 0.9, 1.6, '#3aa84a');
            for (var se = -1; se <= 1; se += 2) {
              put(r, 'sph', c[0] - 0.4, c[1] + 2.6 + rear * 0.3, c[2] + se * 0.35, 0, 0, 0, 0.3, 0.3, 0.3, '#ff3a2a', 1, 2, 1);
            }
            if (Math.sin(time * 9) > 0.3) put(r, 'box', c[0] - 0.9, c[1] + 2.3 + rear * 0.3, c[2], 0, 0, 0, 0.8, 0.06, 0.12, '#ff3a5a');
          }
          if (pt.alt) {
            var sx2 = phaseOf(loc.bt, pt.period, pt.ph), son = pt.on === undefined ? 0.5 : pt.on;
            if ((Math.abs(sx2 - son) < 0.04 || sx2 > 0.96) && Math.sin(time * 50) > 0) {
              put(r, 'box', c[0], c[1] + 0.2, c[2], 0, 0, 0, sq, 0.1, sq, '#ffffff', 0.5, 2, 1);
            }
          }
          return;
        }
        if (pt.look === 'mirror') {
          var mc = d.ok ? '#bfe8ff' : '#ff5a6a';
          put(r, 'cyl', c[0], cy + 0.4, c[2], Math.PI / 2, yaw, 0, R * 2, 0.1, R * 2.9, mc, 0.6, 3, d.ok ? 0.3 : 0.7);
          put(r, 'torus', c[0], cy + 0.4, c[2], Math.PI / 2, yaw, 0, R * 2.2, 0.35, R * 3.1, look.rim, 1, 1);
          var shm = ((time * 0.5 + pt.id * 0.37) % 1.5) - 0.25;
          if (shm > 0 && shm < 1) {
            put(r, 'box', c[0], cy + 0.4 + (0.5 - shm) * R * 2.4, c[2], 0, yaw, 0.6, R * 1.5, 0.22, 0.14, '#ffffff', 0.55, 2, 1);
          }
          if (pt.alt) {
            var mx = phaseOf(loc.bt, pt.period, pt.ph), mon = pt.on === undefined ? 0.5 : pt.on;
            if ((Math.abs(mx - mon) < 0.04 || mx > 0.96) && Math.sin(time * 50) > 0) {
              put(r, 'cyl', c[0], cy + 0.4, c[2], Math.PI / 2, yaw, 0, R * 2.1, 0.14, R * 3.0, '#ffffff', 0.6, 2, 1);
            }
          }
          return;
        }
        // the swirl: a disc stood on edge across the way in, turning
        put(r, 'cyl', c[0], cy, c[2], Math.PI / 2, yaw, time * (d.ok ? 1.5 : -3), R * 2, 0.12, R * 2.6, col, 0.55, 2, 0.8);
        for (var k = 0; k < 3; k++) {
          var s = ((time * 0.7 + k / 3) % 1);
          put(r, 'torus', c[0], cy, c[2], Math.PI / 2, yaw, 0, R * 2 * (1 - s * 0.8), 0.25, R * 2.6 * (1 - s * 0.8),
              '#ffffff', 0.6 * s, 2, 1);
        }
        // a lying portal flickers as it turns
        if (pt.alt) {
          var x = phaseOf(loc.bt, pt.period, pt.ph), on = pt.on === undefined ? 0.5 : pt.on;
          var turning = Math.abs(x - on) < 0.04 || x > 0.96;
          if (turning && Math.sin(time * 50) > 0) {
            put(r, 'cyl', c[0], cy, c[2], Math.PI / 2, yaw, 0, R * 2.1, 0.16, R * 2.7, '#ffffff', 0.5, 2, 1);
          }
        }
      });
      // where somebody just went through: a flash at either end
      var t = now();
      flashes = flashes.filter(function (f) { return t - f.t < 0.6; });
      flashes.forEach(function (f) {
        var k = (t - f.t) / 0.6;
        put(r, 'sph', f.p[0], f.p[1] + 2.7, f.p[2], 0, 0, 0, 3 + k * 5, 5 + k * 6, 3 + k * 5, f.c, 0.5 * (1 - k), 2, 1);
      });
    }

    function drawColours(r, time) {
      var on = arena.dynOn || {};
      (ex.colours || []).forEach(function (cf) {
        var st = colourState(cf, loc.bt), called = cf.colours[st.c];
        var rate = (clk.rate && clk.rate[1]) || 1;
        if (cf.lamp && !ownLook(r, 'colours', cf.look, cf, { t: time, state: st.s, colour: called, lamp: cf.lamp })) {
          var L = cf.lamp, lit = st.s > 0;
          if (cf.look === 'notes') {
            // a great note on its stand, lit in the colour called
            var nc = lit ? called : '#fff8e8', sw = Math.sin(time * 1.5) * 0.08;
            put(r, 'sph', L[0] - 1.3, L[1] - 3.0, L[2], 0, 0, -0.45 + sw, 4.6, 3.2, 2.0, nc, 1, 2, lit ? 1 : 0.3);
            put(r, 'box', L[0] + 0.7, L[1] + 1.4, L[2], 0, 0, sw, 0.7, 8.8, 0.7, nc, 1, 2, lit ? 1 : 0.3);
            put(r, 'box', L[0] + 2.0, L[1] + 4.6, L[2], 0, 0, -0.55 + sw, 3.2, 0.9, 0.7, nc, 1, 2, lit ? 1 : 0.3);
            put(r, 'box', L[0] + 2.0, L[1] + 3.2, L[2], 0, 0, -0.55 + sw, 3.0, 0.9, 0.7, nc, 1, 2, lit ? 1 : 0.3);
          } else {
            put(r, 'sph', L[0], L[1], L[2], 0, time, 0, 3.4, 3.4, 3.4, lit ? called : '#fff8e8', 1, 2, lit ? 1 : 0.25);
          }
          if (lit) {
            var pulse = (time * 2) % 1;
            put(r, 'torus', L[0], L[1], L[2], 0, 0, 0, 4 + pulse * 6, 0.5, 4 + pulse * 6, called, 0.6 * (1 - pulse), 2, 1);
          } else {
            // the colours going round, calling none yet
            for (var k = 0; k < cf.n; k++) {
              var a = time * 2 + k * Math.PI * 2 / cf.n;
              put(r, 'sph', L[0] + Math.cos(a) * 2.6, L[1], L[2] + Math.sin(a) * 2.6, 0, 0, 0, 0.9, 0.9, 0.9, cf.colours[k], 1, 2, 0.8);
            }
          }
        }
        cf.tiles.forEach(function (tile) {
          var key = tile[0], box = tileBox(key);
          if (!box) return;
          if (st.s === 1) {
            if (tile[1] !== st.c) {
              var left = st.left / rate, fast = left < 0.8 ? 30 : 12;
              var p2 = 0.5 + 0.5 * Math.sin(now() * fast);
              overlay(r, box, 0.12, '#1a1a1e', 0.25 + 0.3 * p2, 0);
            } else {
              overlay(r, box, 0.14, '#ffffff', 0.2 + 0.15 * Math.sin(time * 8), 2);
            }
          } else if (st.s === 2 && !on[key]) {
            var back = st.left / rate, soon = back < 0.6 ? 1 - back / 0.6 : 0;
            overlay(r, box, 0.06, cf.colours[tile[1]], 0.1 + 0.3 * soon, 3);
          }
        });
      });
    }

    var PUNCH_LOOK = {
      glove: ['#e5352c', '#f4f1ea', '#c8c8d0'], hammer: ['#f4ecd8', '#8a5a2a', '#c8a040'],
      coffin: ['#4a3a5a', '#8a7a9a', '#2a1a2a'], ram: ['#5a5e66', '#c8a040', '#3a3e46'],
      rook: ['#f4ecd8', '#e8b830', '#c8c0b0'], rookd: ['#2e2630', '#e8b830', '#4a4048'],
      boot: ['#5a3a1e', '#2a1a10', '#8a8e96'], '': ['#e8b830', '#1e1e22', '#5a5e66']
    };
    /* The front of a puncher's head: (cx, cz) pushed half its depth along d. */
    function child3(cx, cz, d, depth) { return [cx + d[0] * depth * 0.4, cz + d[1] * depth * 0.4]; }
    function drawPunchers(r, time) {
      (ex.punchers || []).forEach(function (pu) {
        var e = live(pu) ? puncherExt(pu, loc.hc) : 0, b = puncherBox(pu, e), lo = b[0], hi = b[1];
        var look = palette('puncher', pu.look, PUNCH_LOOK) || PUNCH_LOOK[''], d = pu.dir, o = pu.o;
        var yaw = Math.atan2(d[0], d[1]), depth = pu.depth || 2;
        var cx = (lo[0] + hi[0]) / 2, cyy = (lo[1] + hi[1]) / 2, cz = (lo[2] + hi[2]) / 2;
        var x = phaseOf(loc.hc, pu.period, pu.ph), tell = live(pu) && x > 0.5 && x < 0.62;
        var jig = tell ? Math.sin(time * 60) * 0.06 : 0;
        if (ownLook(r, 'puncher', pu.look, pu, { t: time, lo: lo, hi: hi, out: e, tell: tell, yaw: yaw, dir: d })) return;
        // the shaft from the wall to the back of the head
        var front = Math.max(0, e) * pu.reach, backF = front - depth;
        var lk = pu.look || '';
        if (lk === 'boot') {
          // a giant's boot, toe first: sole, toecap, laces, its shaft behind
          var byb = lo[1], bh = pu.h, kick = tell ? Math.sin(time * 28) * 0.08 : 0;
          var bf = child3(cx, cz, d, depth);
          put(r, 'box', cx, byb + 0.3, cz, 0, yaw, 0, pu.w, 0.6, depth, '#2a1a10');
          put(r, 'box', cx - d[0] * depth * 0.05, byb + 0.6 + bh * 0.2, cz - d[1] * depth * 0.05, kick, yaw, 0, pu.w * 0.92, bh * 0.4, depth * 0.9, look[0]);
          put(r, 'sph', bf[0], byb + 0.6 + bh * 0.2, bf[1], 0, yaw, 0, pu.w * 0.92, bh * 0.45, depth * 0.45, '#7a4424');
          put(r, 'box', cx - d[0] * depth * 0.28, byb + bh * 0.62, cz - d[1] * depth * 0.28, kick, yaw, 0, pu.w * 0.86, bh * 0.75, depth * 0.42, look[0]);
          put(r, 'box', cx - d[0] * depth * 0.28, byb + bh - 0.1, cz - d[1] * depth * 0.28, 0, yaw, 0, pu.w * 0.9, 0.4, depth * 0.46, '#2a1a10');
          for (var lc2 = 0; lc2 < 3; lc2++) {
            put(r, 'box', cx + d[0] * (0.2 - lc2 * 0.5), byb + bh * 0.42 + lc2 * 0.4, cz + d[1] * (0.2 - lc2 * 0.5), 0, yaw, 0,
                pu.w * 0.55, 0.14, 0.24, '#e8d8a8');
          }
          if (tell) put(r, 'box', o[0] + d[0] * 0.2, byb + bh * 0.5, o[2] + d[1] * 0.2, 0, yaw, 0, pu.w, bh, 0.3, '#ffd23a', 0.5, 2, 1);
          return;
        }
        if (lk === 'rook' || lk === 'rookd') {
          // a rook off its square: it rocks back on its base (the tell),
          // charges straight across the file and glides home
          var rc = look[0], R2 = Math.min(pu.w, depth) * 0.5, by = lo[1], rh = pu.h, rxp = cx + jig, rzp = cz;
          var lean = tell ? Math.sin(time * 30) * 0.05 : 0;
          put(r, 'cyl', rxp, by + 0.4, rzp, 0, 0, 0, R2 * 2, 0.8, R2 * 2, rc);
          put(r, 'cyl', rxp, by + 0.95, rzp, 0, 0, 0, R2 * 1.7, 0.3, R2 * 1.7, rc);
          put(r, 'cyl', rxp, by + 0.8 + (rh - 2.2) / 2, rzp, lean, 0, 0, R2 * 1.4, rh - 2.2, R2 * 1.4, rc);
          put(r, 'cyl', rxp, by + rh - 1.0, rzp, 0, 0, 0, R2 * 1.85, 1.0, R2 * 1.85, rc);
          for (var mm = 0; mm < 4; mm++) {
            var ma = mm * Math.PI / 2 + Math.PI / 4;
            put(r, 'box', rxp + Math.cos(ma) * R2 * 0.68, by + rh - 0.1, rzp + Math.sin(ma) * R2 * 0.68, 0, -ma, 0, 0.9, 0.8, 0.9, rc);
          }
          put(r, 'cyl', rxp, by + rh * 0.55, rzp, 0, 0, 0, R2 * 1.46, 0.3, R2 * 1.46, look[1], 1, 1);
          if (tell) put(r, 'torus', rxp, by + rh - 0.4, rzp, 0, 0, 0, R2 * 2.2, 0.3, R2 * 2.2, '#ff3a2a', 0.85, 2, 1);
          if (x >= 0.62 && x < 0.7) {
            for (var st = 1; st < 4; st++) {
              put(r, 'cyl', rxp - d[0] * st * 1.3, by + rh * 0.45, rzp - d[1] * st * 1.3, 0, 0, 0, R2 * 1.7, rh * 0.8, R2 * 1.7,
                  rc, 0.22 / st, 3, 0.2);
            }
          }
          return;
        }
        if (backF > 0.05 && lk !== 'coffin' && lk !== 'boot') {
          rod(r, [o[0], cyy, o[2]], [o[0] + d[0] * backF, cyy, o[2] + d[1] * backF], Math.min(pu.h, pu.w) * 0.35, look[2], 1, 1);
        }
        if (lk === 'glove') {
          put(r, 'sph', cx + d[0] * 0.3 + jig, cyy, cz + d[1] * 0.3, 0, yaw, 0, pu.w * 0.95, pu.h * 0.9, depth * 1.3, look[0], 1, 3, 0.1);
          put(r, 'cyl', cx - d[0] * depth * 0.45, cyy, cz - d[1] * depth * 0.45, Math.PI / 2, yaw, 0, pu.w * 0.7, depth * 0.4, pu.h * 0.6, look[1]);
          // a spring coiled behind it
          for (var k = 0; k < 4; k++) {
            var f = backF * k / 4;
            if (f > 0) put(r, 'torus', o[0] + d[0] * f, cyy, o[2] + d[1] * f, Math.PI / 2, yaw, 0, 1.6, 0.4, 1.6, look[2], 1, 1);
          }
        } else {
          put(r, 'box', cx + jig, cyy, cz, 0, yaw, 0, pu.w - 0.1, pu.h - 0.1, depth - 0.1, look[0], 1, lk === 'ram' ? 1 : 0);
          put(r, 'box', cx + d[0] * (depth / 2 - 0.1), cyy, cz + d[1] * (depth / 2 - 0.1), 0, yaw, 0, pu.w, pu.h * 0.3, 0.3,
              tell ? '#ff3a2a' : look[1], 1, tell ? 2 : 0, tell ? 1 : 0);
          if (lk === 'coffin') {
            put(r, 'box', cx + d[0] * (depth / 2 + 0.02), cyy + pu.h * 0.12, cz + d[1] * (depth / 2 + 0.02), 0, yaw, 0,
                pu.w * 0.16, pu.h * 0.55, 0.12, '#c8a040', 1, 1);
            put(r, 'box', cx + d[0] * (depth / 2 + 0.02), cyy + pu.h * 0.22, cz + d[1] * (depth / 2 + 0.02), 0, yaw, 0,
                pu.w * 0.45, pu.h * 0.1, 0.12, '#c8a040', 1, 1);
            // its shoulders and foot, the handles down its sides, and a green
            // glow in the niche while it is pulling back to come out
            put(r, 'box', cx, hi[1] + 0.2, cz, 0, yaw, 0, pu.w * 0.7, 0.4, depth - 0.3, look[0]);
            put(r, 'box', cx, lo[1] - 0.15, cz, 0, yaw, 0, pu.w * 0.7, 0.3, depth - 0.3, look[0]);
            for (var hk = -1; hk <= 1; hk += 2) {
              put(r, 'box', cx + Math.cos(yaw) * hk * (pu.w / 2 + 0.05), cyy, cz - Math.sin(yaw) * hk * (pu.w / 2 + 0.05), 0, yaw, 0,
                  0.12, 0.3, depth * 0.6, '#c8a040', 1, 1);
            }
            if (tell) put(r, 'box', o[0] + d[0] * 0.2, cyy, o[2] + d[1] * 0.2, 0, yaw, 0, pu.w, pu.h, 0.3, '#6aff8a', 0.6, 2, 1);
          }
        }
      });
    }

    var TIDE_LOOK = { water: ['#3a9ae8', '#e8f8ff'], honey: ['#f0a020', '#ffe08a'], ecto: ['#4aff8a', '#d8ffe8'],
                      rain: ['#5a8ac8', '#e8f4ff'], '': ['#3a9ae8', '#e8f8ff'] };
    /* Ice: a sheen sliding across it and frost glinting; in the deep
       freeze, frost creeping round whoever is standing near. */
    function drawIce(r, time) {
      (ex.ice || []).forEach(function (z, i) {
        var x0 = z.rect[0], x1 = z.rect[1], z0 = z.rect[2], z1 = z.rect[3], w = x1 - x0, d = z1 - z0;
        var u = ((time * 0.1 + i * 0.37) % 1.5) - 0.25;
        if (u > 0 && u < 1) put(r, 'box', x0 + u * w, z.y + 0.03, (z0 + z1) / 2, 0, 0, 0, 1.4, 0.02, d, '#ffffff', 0.2, 2, 0.6);
        for (var k = 0; k < 8; k++) {
          var tw = Math.sin(time * 2 + k * 1.7 + i);
          if (tw < 0.6) continue;
          put(r, 'box', x0 + hash(k * 3.1 + i) * w, z.y + 0.06, z0 + hash(k * 7.7 + i) * d, 0, time + k, 0,
              0.7 * tw, 0.04, 0.14, '#ffffff', tw, 2, 1);
        }
      });
      if (twistOn('deep_freeze')) {
        var me = myPos();
        for (var f = 0; f < 10; f++) {
          var fa = f / 10 * Math.PI * 2 + time * 0.2, fr = 3 + (f % 3) * 1.6;
          put(r, 'box', me[0] + Math.cos(fa) * fr, me[1] + 0.05, me[2] + Math.sin(fa) * fr, 0, fa, 0, 1.6, 0.04, 0.2,
              '#e8f8ff', 0.5, 2, 0.6);
        }
      }
    }
    function drawTides(r, time) {
      (ex.tides || []).forEach(function (td, ti) {
        var lvl = tideLevel(td, loc.bt), look = palette('tide', td.look, TIDE_LOOK) || TIDE_LOOK[''];
        if (ownLook(r, 'tide', td.look, td, { t: time, y: lvl })) return;
        var x0 = td.rect[0], x1 = td.rect[1], z0 = td.rect[2], z1 = td.rect[3], w = x1 - x0, d = z1 - z0;
        var cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, base = td.lo - 1.5, glow = td.look === 'ecto' ? 2 : 3;
        var thick = Math.max(0.3, lvl - base);
        put(r, 'box', cx, base + thick / 2, cz, 0, 0, 0, w, thick, d, look[0], td.look === 'honey' ? 0.78 : 0.5, glow,
            td.look === 'ecto' ? 0.7 : 0.15);
        put(r, 'box', cx, lvl + 0.04, cz, 0, 0, 0, w + 0.2, 0.08, d + 0.2, look[1], 0.35 + 0.1 * Math.sin(time * 2), 3, 0.3);
        // ripples riding across it, and something bubbling up
        var n = Math.max(3, Math.round(w / 6));
        for (var k = 0; k < n; k++) {
          var u = (time * 0.15 + k / n) % 1;
          put(r, 'box', x0 + u * w, lvl + 0.1, cz, 0, 0, 0, 0.6, 0.06, d * 0.9, look[1], 0.3 * Math.sin(u * Math.PI), 2, 0.4);
        }
        for (var bb = 0; bb < 8; bb++) {
          var s = hash(bb * 3.3 + ti), v = (time * (0.3 + s * 0.3) + s) % 1;
          put(r, 'sph', x0 + hash(bb * 7.1 + ti) * w, base + v * (lvl - base), z0 + hash(bb * 5.3 + ti) * d, 0, 0, 0,
              0.5, 0.5, 0.5, look[1], 0.5 * (1 - v), 3, 0.3);
        }
      });
    }

    /* Somebody went off in a cannon: a bang, smoke, the barrel kicks. */
    function fired(c, yaw, who) {
      booms[c.id] = now();
      var m = cannonMuzzle(c, yaw), witch = c.look === 'cauldron', cup = c.look === 'cup', pod = c.look === 'pod';
      // (one that looks like the course's own goes off like it: ``sound`` and
      // ``burst`` on the look its script gave it)
      var its = lookOf('cannon', c.look) || {};
      playAt(its.sound || (witch ? 'ss_spookspire_whoosh' : (cup ? 'ss_gamenight_rattle' : (pod ? 'ss_beanstalk_pop' : 'ss_cannon'))), m, 1.0);
      if (client.particles && its.burst) {
        client.particles.burst(its.burst, [m[0], m[1] + 2.7, m[2]], { radius: 2 });
      } else if (client.particles && witch) {
        client.particles.burst('soul', [m[0], m[1] + 2.7, m[2]], { radius: 2 });
      } else if (client.particles && pod) {
        client.particles.burst('pickup', [m[0], m[1] + 2.7, m[2]], { radius: 2 });
      } else if (client.particles && cup) {
        client.particles.burst('confetti', [m[0], m[1] + 2.7, m[2]], { radius: 2 });
      } else if (client.particles) {
        client.particles.burst('explosion', [m[0], m[1] + 2.7, m[2]], { radius: 2 });
        for (var i = 0; i < 12; i++) {
          client.particles.spawn({ p: [m[0], m[1] + 2.7, m[2]], v: [Math.sin(yaw) * (6 + Math.random() * 8) + (Math.random() - 0.5) * 4,
            2 + Math.random() * 4, Math.cos(yaw) * (6 + Math.random() * 8) + (Math.random() - 0.5) * 4],
            life: 0.9 + Math.random() * 0.6, size: 1.4, grow: 1.6, gravity: -2, spin: 1, blend: 'normal', shape: 'smoke',
            colors: ['#f4f0e8', '#c8c4bc', '#8a8680'] });
        }
      }
      var me = myPos();
      if (Math.hypot(m[0] - me[0], m[2] - me[2]) < 30) shakeUntil = Math.max(shakeUntil, now() + 0.35);
    }
    /* Somebody went through a portal: a flash where they went in and where
       they came out (red if it lied). */
    function teleported(pt, from, to, ok, who) {
      var look = PORTAL_LOOK[pt && pt.look] || PORTAL_LOOK[''], col = ok ? look.yes : look.no, t = now();
      if (from) flashes.push({ p: from, t: t, c: col });
      if (to) flashes.push({ p: to, t: t, c: col });
      var tele = pt && pt.look === 'square' ? (ok ? 'ss_gamenight_ladder' : 'ss_gamenight_hiss') : 'ss_tele';
      if (from) playAt(tele, from, 0.8);
      if (to) playAt(tele, to, 0.8);
      if (client.particles && to) client.particles.burst('pickup', [to[0], to[1] + 2.5, to[2]]);
    }

    function drawBoosts(r, time) {
      boosts.forEach(function (bo, i) {
        var k = (time * 1.6 + i * 0.3) % 1;
        var off = (k - 0.5) * bo.l;
        var x = bo.p[0] + Math.sin(bo.yaw) * off, z = bo.p[2] + Math.cos(bo.yaw) * off;
        put(r, 'box', x, bo.p[1] + 0.26, z, 0, bo.yaw, 0, bo.w * 0.86, 0.08, 0.8, '#ffffff',
            0.75 * Math.sin(k * Math.PI), 2, 1);
      });
    }

    function drawJelly(r, time) {
      var t = now();
      pads.forEach(function (pad, i) {
        if (!pad.jelly) return;
        var age = t - (wobbles[i] || -9);
        var top = pad.p[1], size = pad.s || [pad.r * 2, pad.r * 2];
        var w = age < 1.0 ? Math.sin(age * 26) * Math.exp(-age * 4.5) : 0.04 * Math.sin(time * 3 + i);
        var grow = Math.max(0, w), squash = Math.max(0, -w);
        var sy = 2.1 + 0.8 * squash;
        put(r, 'box', pad.p[0], top - 2.05 + sy / 2, pad.p[2], 0, 0, 0,
            size[0] + 0.2 + 1.2 * grow, sy, size[1] + 0.2 + 1.2 * grow, pad.c || '#e83a5a', 0.32, 3, 0.2);
      });
    }

    function tileBox(key) {
      var d = arena.dynamic && arena.dynamic[key];
      var boxes = d && d.boxes;
      return boxes && boxes.length ? boxes[0] : null;
    }
    function overlay(r, box, grow, colour, alpha, material, jitter) {
      var lo = box[0], hi = box[1];
      var j = jitter || 0;
      put(r, 'box', (lo[0] + hi[0]) / 2 + (hash(now() * 60) - 0.5) * j, (lo[1] + hi[1]) / 2,
          (lo[2] + hi[2]) / 2 + (hash(now() * 60 + 3) - 0.5) * j, 0, 0, 0,
          hi[0] - lo[0] + grow, hi[1] - lo[1] + grow, hi[2] - lo[2] + grow, colour, alpha, material || 3, 0.5);
    }

    function drawTiles(r) {
      var dyn = arena.dynamic || {}, on = arena.dynOn || {};
      var rate = (clk.rate && clk.rate[1]) || 1;
      (ex.blink || []).forEach(function (spec) {
        var phase = blinkPhase(spec, loc.bt);
        var left = (spec.on - phase) * spec.period / rate;            // to going out
        var back = (1 - phase) * spec.period / rate;                  // to coming on
        Object.keys(dyn).forEach(function (key) {
          if (dyn[key].group !== spec.group) return;
          var box = tileBox(key);
          if (!box) return;
          if (on[key]) {
            if (left > 0 && left < 0.75) {
              var pulse = 0.5 + 0.5 * Math.sin(now() * 30);
              overlay(r, box, 0.12, '#ff4a3a', 0.25 + 0.35 * pulse, 2);
            }
          } else {
            var soon = back < 0.6 ? 1 - back / 0.6 : 0;
            overlay(r, box, 0.06, soon > 0 ? '#ffffff' : '#9ab8d8', 0.08 + 0.3 * soon, 3);
          }
        });
      });
      var t = now();
      (ex.crumble || []).forEach(function (tile) {
        var box = tileBox(tile.key);
        if (!box) return;
        if (on[tile.key]) {
          var age = t - (creaks[tile.key] || -9);
          if (age < CRUMBLE_AFTER + 0.2) overlay(r, box, 0.1, '#5a3a1a', 0.45, 0, 0.3);
        } else {
          var gone = t - (fellAt[tile.key] || t);
          overlay(r, box, 0.06, '#d8c8a8', 0.06 + 0.22 * Math.min(1, gone / CRUMBLE_BACK), 3);
        }
      });
    }

    var POWER_ART = {
      spring: function (r, x, y, z, spin) {
        for (var k = 0; k < 4; k++) put(r, 'torus', x, y - 0.75 + k * 0.42, z, 0, spin, 0, 1.3, 1.6, 1.3, '#7aea5a', 1, 1);
        put(r, 'cyl', x, y + 1.0, z, 0, spin, 0, 1.5, 0.3, 1.5, '#2a7a2a');
      },
      rocket: function (r, x, y, z, spin) {
        put(r, 'rocket', x, y, z, 0.5, spin, 0.3, 1.4, 2.4, 1.4, '#ff8a3a', 1, 1);
      },
      feather: function (r, x, y, z, spin, time) {
        put(r, 'feather', x, y, z, 0.2 * Math.sin(time * 2), spin, 0.4, 1.4, 2.6, 1.4, '#f4f0ff');
      },
      shield: function (r, x, y, z, spin, time) {
        put(r, 'sph', x, y, z, 0, 0, 0, 2.2, 2.2, 2.2, '#8ad8ff', 0.45, 3, 0.3);
        put(r, 'sparkle', x + 0.5, y + 0.6, z, 0, spin, 0, 0.8, 0.8, 0.8, '#ffffff', 0.9 + 0.1 * Math.sin(time * 6), 2, 1);
      }
    };

    function drawPowers(r, time) {
      (ax.pw || []).forEach(function (entry) {
        var spot = spots[entry[0]], art = POWER_ART[entry[1]];
        if (!spot || !art) return;
        var p = spot.p, bob = Math.sin(time * 2.4 + entry[0]) * 0.35;
        art(r, p[0], p[1] + 2.4 + bob, p[2], time * 1.8 + entry[0], time);
        put(r, 'cyl', p[0], p[1] + 0.25, p[2], 0, 0, 0, 2.6 + 0.3 * Math.sin(time * 4), 0.06, 2.6 + 0.3 * Math.sin(time * 4),
            POWERS[entry[1]].colour, 0.55, 2, 1);
      });
    }

    function drawWind(r, time) {
      var zones = ex.wind || [];
      zones.forEach(function (z, zi) {
        var k = twistOn('typhoon') ? 1 : windNow(z, loc.ht);
        if (k < 0.05) return;
        var w = z.rect[1] - z.rect[0], d = z.rect[3] - z.rect[2];
        var along = Math.abs(z.dir[0]) > 0.5;
        var span = along ? w + 16 : d + 16;
        var count = Math.round((along ? d : w) / 2.4);
        var speed = z.strength * 2.2 * ((clk.rate && clk.rate[3]) || 1);
        for (var i = 0; i < count; i++) {
          var seed = hash(i * 7.1 + zi * 31);
          var run = ((time * speed + seed * span) % span) - 8;
          var cross = (i + 0.5) / count;
          var y = z.y + 1.2 + hash(i * 3.3 + zi) * 9;
          var x, zz;
          if (along) { x = (z.dir[0] > 0 ? z.rect[0] + run : z.rect[1] - run); zz = z.rect[2] + cross * d; }
          else { zz = (z.dir[1] > 0 ? z.rect[2] + run : z.rect[3] - run); x = z.rect[0] + cross * w; }
          put(r, 'box', x, y, zz, 0, along ? Math.PI / 2 : 0, 0, 0.08, 0.08, 3 + seed * 3, '#ffffff', 0.35 * k, 3, 0.2);
        }
      });
    }

    function drawBeacon(r, time) {
      if (arena.phase !== 'active' && arena.phase !== 'setup') return;
      var reached = arena.me.cp || 0;
      var next = cps[reached];
      if (!next || done()) return;
      var p = next.p, gold = !!next.finish;
      var colour = gold ? '#ffd23a' : (TEAM_LIGHT[client.myTeam] || '#ffffff');
      put(r, 'cyl', p[0], p[1] + 34, p[2], 0, 0, 0, 2.2, 68, 2.2, colour, 0.16, 2, 1);
      // a ring hovering over the line, breathing
      var ring = next.r * 2 * (1 + 0.04 * Math.sin(time * 3));
      put(r, 'torus', p[0], p[1] + 0.8 + Math.sin(time * 2) * 0.2, p[2], 0, time * 0.6, 0,
          ring, 2.2, ring, colour, 0.75, 2, 1);
      var me = myPos();
      var dist = Math.hypot(me[0] - p[0], me[1] - p[1], me[2] - p[2]);
      if (r.queueTag && dist > 14) {
        r.queueTag('ss_cp', gold ? 'FINISH' : 'CHECKPOINT ' + next.i, colour, Math.round(dist) + ' studs',
                   [p[0], p[1] + 14, p[2]], dist > 70 ? 1.5 : 1.1);
      }
    }

    function drawRacers(r, time) {
      var pr = ax.pr || {}, t = now();
      Object.keys(pr).forEach(function (key) {
        var id = parseInt(key, 10), flags = pr[key][3] || 0;
        var mine = id === client.myId;
        if (mine && !client.thirdPerson) return;
        var pos = playerPos(id);
        if (!pos) return;
        if (flags & 4) put(r, 'sph', pos[0], pos[1] + 2.8, pos[2], 0, 0, 0, 6.2, 7.0, 6.2, '#8ad8ff', 0.18, 3, 0.25);
        if (flags & 2) {
          put(r, 'feather', pos[0] + 0.9, pos[1] + 7.0 + Math.sin(time * 3 + id) * 0.2, pos[2], 0, time + id, 0.5,
              0.8, 1.5, 0.8, '#f4f0ff');
        }
        if (flags & 1) {
          for (var k = 0; k < 3; k++) {
            put(r, 'torus', pos[0] + 0.55, pos[1] - 0.1 + k * 0.28, pos[2], 0, 0, 0, 0.8, 1.0, 0.8, '#7aea5a', 1, 1);
            put(r, 'torus', pos[0] - 0.55, pos[1] - 0.1 + k * 0.28, pos[2], 0, 0, 0, 0.8, 1.0, 0.8, '#7aea5a', 1, 1);
          }
        }
      });
      // rockets burning
      Object.keys(flames).forEach(function (key) {
        var id = parseInt(key, 10);
        if (flames[key] < t) { delete flames[key]; return; }
        var pos = playerPos(id);
        if (!pos || !client.particles) return;
        var p = id === client.myId ? client.local : client.players[id];
        var yaw = (p && p.yaw) || 0;
        for (var i = 0; i < 2; i++) {
          client.particles.spawn({ p: [pos[0] - Math.sin(yaw) * 1.2, pos[1] + 2.6, pos[2] - Math.cos(yaw) * 1.2],
            v: [-Math.sin(yaw) * 10 + (Math.random() - 0.5) * 3, (Math.random() - 0.5) * 3, -Math.cos(yaw) * 10],
            life: 0.3, size: 0.9, grow: -1.5, gravity: 0, spin: 4, blend: 'add', shape: 'flame',
            colors: ['#fff3b0', '#ffb347', '#ff5a1a'] });
        }
      });
    }

    // -------------------------------------------------------- the veil
    function makeVeil() {
      if (veil) return veil;
      var host = document.querySelector('#game-root .hud') || document.body;
      veil = document.createElement('div');
      veil.id = 'ss-veil';
      veil.style.cssText = 'position:absolute;left:0;top:0;right:0;bottom:0;pointer-events:none;' +
        'opacity:0;transition:opacity .3s;z-index:1';
      host.appendChild(veil);
      return veil;
    }
    var veilColour = '';
    function setVeil(alpha, colour) {
      var v = veil || (alpha > 0 ? makeVeil() : null);
      if (!v) return;
      if (colour && colour !== veilColour) {
        veilColour = colour;
        // the eclipse darkens the whole sky, deepest at the rim; the rest
        // only tint the edges of the view
        v.style.background = colour === 'eclipse'
          ? 'radial-gradient(ellipse at center, rgba(16,8,30,0.5) 20%, rgba(8,4,14,0.94) 100%)'
          : 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, ' + colour + ' 100%)';
      }
      if (v.style.opacity !== String(alpha)) v.style.opacity = String(alpha);
    }
    function stepVeil(time) {
      if (!twist.on || arena.phase !== 'active') {
        if (veil && veil.style.opacity !== '0') setVeil(0);
        return;
      }
      var info = twistInfo(twist.kind);
      var alpha = 0.55;
      if (twist.kind === 'drop') alpha = 0.25 + 0.5 * Math.pow(1 - blinkPhase({ ph: 0, period: 0.5 }, loc.bt), 3);
      if (twist.kind === 'sugar_rush') alpha = 0.45 + 0.12 * Math.sin(time * 8);
      if (twist.kind === 'multiball') alpha = 0.35 + 0.2 * Math.max(0, Math.sin(time * 10));
      if (twist.kind === 'eclipse') { alpha = 0.85; info = { colour: '#0a0610' }; }
      if (twist.kind === 'gravity_off') alpha = 0.4 + 0.1 * Math.sin(time * 1.5);
      if (twist.kind === 'dragon_wakes' || twist.kind === 'full_burn') alpha = 0.45 + 0.15 * Math.sin(time * 6);
      // (a twist of the course's own: how strong, how much it swells, how fast)
      if (info.veil) alpha = info.veil[0] + (info.veil[1] || 0) * Math.sin(time * (info.veil[2] || 0));
      var ease = twist.kind === 'drop' ? 'none' : (twist.kind === 'eclipse' ? 'opacity 1.6s' : 'opacity .3s');
      if (veil && veil.style.transition !== ease) veil.style.transition = ease;
      setVeil(alpha.toFixed(2), twist.kind === 'eclipse' ? 'eclipse' : (info.colour || '#ffffff') + '88');
    }

    // ------------------------------------------------------------ HUD
    function standings() {
      var pr = ax.pr || {};
      return Object.keys(pr).map(function (key) {
        var e = pr[key];
        return { id: parseInt(key, 10), prog: e[0] || 0, cp: e[1] || 0, place: e[2] || 0 };
      }).sort(function (a, b) {
        if (a.place || b.place) return (a.place || 999) - (b.place || 999);
        return (b.cp - a.cp) || (b.prog - a.prog);
      });
    }

    function roleChip() {
      var team = client.myTeam;
      if (!team || !TEAM_LIGHT[team]) { if (lastRole) { arena.setRole(''); lastRole = ''; } return; }
      var bits = [];
      var t = now();
      ['spring', 'feather', 'shield'].forEach(function (kind) {
        if ((pw[kind] || 0) > t) bits.push('<b style="color:' + POWERS[kind].colour + '">' + POWERS[kind].name + ' ' + Math.ceil(pw[kind] - t) + 's</b>');
      });
      var rockets = arena.me.rocket || 0;
      if (rockets) bits.push('<b style="color:' + POWERS.rocket.colour + '">ROCKET x' + rockets + ' (E)</b>');
      if (twist.on && twistInfo(twist.kind).chip) bits.push('<b style="color:' + twistInfo(twist.kind).colour + '">' + twistInfo(twist.kind).chip + '</b>');
      var html = '<b style="color:' + TEAM_LIGHT[team] + '">' + esc(arena.teamName(team).toUpperCase()) + '</b>' +
        (bits.length ? ' &bull; ' + bits.join(' &bull; ') : '');
      if (html !== lastRole) { arena.setRole(html, team); lastRole = html; }
    }

    function sidePanel() {
      var t = now();
      if (t - sideAt < 0.5) return;
      sideAt = t;
      if (arena.phase !== 'active') { if (lastSide) { arena.side(''); lastSide = ''; } return; }
      var list = standings().slice(0, 6);
      var html = '<div class="ar-side-h">THE RACE</div>' + list.map(function (e, n) {
        var p = e.id === client.myId ? { name: 'You', team: client.myTeam } : client.players[e.id];
        if (!p) return '';
        var colour = TEAM_LIGHT[p.team] || '#ffffff';
        var where = e.place ? ordinal(e.place) + ' home' : (e.cp ? 'CP ' + e.cp : 'start');
        return '<div' + (e.id === client.myId ? ' style="font-weight:700"' : '') + '>' + (n + 1) + '. <b style="color:' +
          colour + '">' + esc(p.name) + '</b> <span style="opacity:.75">' + where + '</span></div>';
      }).join('');
      if (html !== lastSide) { arena.side(html); lastSide = html; }
    }

    function hud(state) {
      roleChip();
      sidePanel();
      var points = ss.pts || {};
      var out = {
        left: { value: points.red || 0, label: arena.teamName('red'), colour: TEAM_LIGHT.red },
        right: { value: points.blue || 0, label: arena.teamName('blue'), colour: TEAM_LIGHT.blue },
        bars: []
      };
      if (arena.phase === 'setup') {
        out.title = 'ON YOUR MARKS';
        out.sub = 'The gates drop at GO &bull; checkpoints and your finishing place score for your team';
        return out;
      }
      if (arena.phase !== 'active') return out;
      var total = ss.cps || cps.length;
      var reached = arena.me.cp || 0;
      var place = arena.me.place || 0;
      var list = standings();
      var at = 0;
      for (var i = 0; i < list.length; i++) if (list[i].id === client.myId) { at = i + 1; break; }
      if (place) {
        out.title = 'FINISHED ' + ordinal(place).toUpperCase() + (arena.me.time ? ' &bull; ' + Arena.fmt(arena.me.time) : '');
        out.sub = (ss.done || 0) + ' of ' + (ss.racers || 0) + ' home &bull; cheer the rest on';
      } else {
        var next = cps[reached];
        out.title = next && next.finish ? 'THE FINISH IS NEXT' : 'CHECKPOINT ' + Math.min(total, reached + 1) + ' OF ' + total;
        out.sub = next ? 'Next: <b>' + esc(next.finish ? 'the finish' : next.name) + '</b>' : '';
        if (ss.done) out.sub += ' &bull; ' + ss.done + ' home';
      }
      var hurry = hurryUntil - now();
      if (hurry > 0) {
        out.timer = 'HURRY! ' + Arena.fmt(hurry);
        out.urgent = hurry < 10;
      }
      var mine = (ax.pr || {})[String(client.myId)];
      if (mine && client.myTeam) {
        out.bars.push({ label: 'Course', value: place ? 1 : (mine[0] || 0), colour: TEAM[client.myTeam] || '#ffffff',
                        text: at ? ordinal(at) + ' of ' + list.length : '' });
      }
      var t = now();
      ['spring', 'feather', 'shield'].forEach(function (kind) {
        var left = (pw[kind] || 0) - t;
        if (left > 0) out.bars.push({ label: POWERS[kind].name.replace('A ', ''), value: left / 14, colour: POWERS[kind].colour,
                                       text: Math.ceil(left) + 's' });
      });
      if (twist.on && twistInfo(twist.kind).chip && ss.left) {
        out.bars.push({ label: twistInfo(twist.kind).chip, value: 1, colour: twistInfo(twist.kind).colour, text: 'on' });
      }
      return out;
    }

    function prompt() {
      if (!inPlay()) return undefined;
      if ((arena.me.rocket || 0) > 0) return 'Rocket ready -- press E to blast off the way you are facing';
      if (done()) return 'Home! Watch the rest come in -- or bonk a rival off the finish';
      if (shop.length) return machineHint();
      return '';
    }

    // -------------------------------------------------------- messages
    /* The course's own script hears whatever happens (SkySprint.on); true if
       it said it had dealt with it. */
    function tellCourse(k, msg) {
      var took = false;
      (SHELVES[''].heard[k] || []).concat((course && shelf(course).heard[k]) || []).forEach(function (fn) {
        try { took = fn(msg, api) === true || took; } catch (err) { if (global.console) console.error('Sky Sprint, ' + k + ':', err); }
      });
      return took;
    }
    var messages = {
      sss: function (msg) { applyState(msg.s && msg.s.ss); },
      ssx: function (msg) {
        var k = msg.k, me = client.myId, t = now();
        var info;
        if (k === 'go') {
          client.audio.play('ss_go', { volume: 0.8 });
        } else if (k === 'cp') {
          var mark = cps[(msg.i || 1) - 1];
          if (msg.id === me) {
            if (msg.finish) {
              arena.banner('FINISHED ' + ordinal(msg.place).toUpperCase() + '!', '+' + msg.gain + ' for your team', 'good', 3600);
              client.audio.play('ss_finish', { volume: 0.9 });
              arena.flashScreen('rgba(255,230,120,0.35)', 400);
            } else {
              arena.banner('CHECKPOINT ' + msg.i, (msg.first ? '<b>FIRST THERE!</b> ' : '') + esc(msg.name || '') +
                           ' &bull; +' + msg.gain, msg.first ? 'good' : 'area', 2200);
              client.audio.play(msg.first ? 'ss_first' : 'ss_cp', { volume: 0.8 });
            }
          } else if (msg.finish) {
            client.hud.toast(esc(nameOf(msg.id)) + ' finished ' + ordinal(msg.place), msg.place === 1 ? 'good' : '');
            if (mark) playAt('ss_cp', mark.p, 0.6);
          } else if (msg.first) {
            client.hud.toast(esc(nameOf(msg.id)) + ' reached ' + esc(msg.name || 'checkpoint ' + msg.i) + ' first');
          }
          if (mark && client.particles) {
            client.particles.burst(msg.finish ? 'confetti' : 'pickup', [mark.p[0], mark.p[1] + 4, mark.p[2]],
                                   { radius: msg.finish ? 10 : 4 });
          }
        } else if (k === 'hurry') {
          hurryUntil = t + (msg['in'] || 25);
          arena.banner('HURRY UP!', 'Half the field is home &bull; ' + Math.round(msg['in'] || 25) + 's left', 'bad', 3000);
          client.audio.play('ss_hurry', { volume: 0.8 });
        } else if (k === 'twist_warn') {
          info = twistInfo(msg.twist);
          arena.banner(info.warn || 'SOMETHING IS COMING', info.warnSub || '', 'bad', 2600);
          client.audio.play('ss_warn', { volume: 0.7 });
        } else if (k === 'twist') {
          info = twistInfo(msg.twist);
          twist.kind = msg.twist || twist.kind;
          twist.on = !!msg.on;
          if (msg.on) {
            arena.banner(info.on || 'THE TWIST!', info.onSub || '', 'bad', 3200);
            client.audio.play('ss_twist_' + msg.twist, { volume: 0.85 });
            arena.flashScreen((info.colour || '#ffffff') + '55', 350);
          } else {
            client.hud.toast(info.off || 'The course settles down');
          }
          roleChip();
        } else if (k === 'fell') {
          if (msg.id === me) {
            client.audio.play('ss_fall', { volume: 0.7 });
            arena.flashScreen('rgba(20,30,60,0.45)', 300);
            client.hud.toast('Back to your last checkpoint');
            carry = null;
          }
        } else if (k === 'ring_out') {
          if (msg.by === me) {
            arena.banner('RING OUT!', 'You bonked ' + esc(nameOf(msg.who)) + ' off the course &bull; +2', 'good', 2400);
            client.audio.play('ss_ringout', { volume: 0.85 });
          } else if (msg.who === me) {
            client.hud.toast(esc(nameOf(msg.by)) + ' bonked you off!', 'bad');
          }
        } else if (k === 'swing') {
          var from = playerPos(msg.id);
          if (msg.id !== me) playAt('ss_swing', from, 0.6);
          if (msg.hit) {
            var to = playerPos(msg.hit);
            playAt('ss_bonk', to, 0.9);
            if (to && client.particles) client.particles.burst('impact', [to[0], to[1] + 3, to[2]]);
            if (msg.hit === me) { shakeUntil = t + 0.3; carry = null; }
          }
        } else if (k === 'bubble') {
          var bp = playerPos(msg.id);
          playAt('ss_bubble', bp, 0.8);
          if (bp && client.particles) client.particles.burst('heal', [bp[0], bp[1] + 3, bp[2]]);
        } else if (k === 'power') {
          var power = POWERS[msg.kind] || {};
          if (msg.kind !== 'rocket') pw[msg.kind] = t + (msg['for'] || 10);
          arena.banner(power.name || 'A POWER-UP', power.line || '', 'good', 2200);
          client.audio.play('ss_power', { volume: 0.8 });
          roleChip();
        } else if (k === 'took') {
          var spot = spots[msg.spot];
          if (spot) {
            playAt('ss_power', spot.p, 0.4);
            if (client.particles) client.particles.burst('pickup', [spot.p[0], spot.p[1] + 2.4, spot.p[2]]);
          }
        } else if (k === 'rocket') {
          flames[msg.id] = t + 0.8;
          playAt('ss_rocket', playerPos(msg.id), 0.9);
          if (msg.id === me) shakeUntil = t + 0.4;
        } else if (k === 'pad') {
          var pp = playerPos(msg.id);
          if (pp) {
            for (var i = 0; i < pads.length; i++) {
              if (Math.hypot(pads[i].p[0] - pp[0], pads[i].p[2] - pp[2]) < pads[i].r + 2) { bounced(i, pads[i]); break; }
            }
          }
        } else if (k === 'thwack') {
          var hp = playerPos(msg.id);
          playAt('ss_thwack', hp, 0.8);
          if (hp && client.particles) client.particles.burst('impact', [hp[0], hp[1] + 3, hp[2]]);
        } else if (k === 'zap') {
          var zp = playerPos(msg.id);
          playAt('ss_zap', zp, 0.9);
          if (msg.id === me) {
            arena.flashScreen('rgba(255,40,70,0.45)', 350);
            client.hud.toast('Zapped! Back to your checkpoint', 'bad');
            carry = null;
          }
        } else if (k === 'bump') {
          var bmp = playerPos(msg.id);
          if (msg.b !== undefined) bumpAt[msg.b] = t;
          if (msg.id !== me) playAt('ss_bumper', bmp, 0.8);
          if (bmp && client.particles) client.particles.burst('impact', [bmp[0], bmp[1] + 3, bmp[2]]);
        } else if (k === 'roll') {
          var rp = playerPos(msg.id);
          if (msg.id !== me) playAt('ss_thwack', rp, 0.8);
          if (rp && client.particles) client.particles.burst('impact', [rp[0], rp[1] + 2, rp[2]]);
        } else if (k === 'squash' || k === 'burn') {
          var sp = playerPos(msg.id);
          playAt(k === 'squash' ? 'ss_squash' : 'ss_burn', sp, 0.95);
          if (sp && client.particles) client.particles.burst(k === 'squash' ? 'dust' : 'impact', [sp[0], sp[1] + 1, sp[2]]);
          if (msg.id === me) {
            arena.flashScreen(k === 'squash' ? 'rgba(40,30,20,0.55)' : 'rgba(255,120,30,0.5)', 380);
            client.hud.toast(k === 'squash' ? 'Squashed! Back to your checkpoint' : 'Scorched! Back to your checkpoint', 'bad');
            carry = null;
          }
        } else if (k === 'creak') {
          creaks[msg.key] = t;
          var box = tileBox(msg.key);
          if (box) playAt('ss_creak', [(box[0][0] + box[1][0]) / 2, box[1][1], (box[0][2] + box[1][2]) / 2], 0.8);
        } else if (k === 'ride') {
          // somebody else got on a ride
          if (msg.id !== me) {
            var rp2 = playerPos(msg.id);
            playAt(msg.r === 'cannon' ? 'ss_load' : (msg.r === 'zip' ? 'ss_zip' : 'ss_board'), rp2, 0.6);
          }
        } else if (k === 'boom') {
          var cn = (ex.cannons || []).filter(function (c) { return c.id === msg.c; })[0];
          if (cn && msg.id !== me) fired(cn, msg.yaw === undefined ? cn.yaw : msg.yaw, msg.id);
        } else if (k === 'tele') {
          if (msg.id !== me) {
            var pt = (ex.portals || []).filter(function (q) { return q.id === msg.i; })[0];
            teleported(pt, msg.from, msg.to, msg.ok !== false, msg.id);
          }
        } else if (k === 'punch') {
          if (msg.id !== me) {
            var pp2 = playerPos(msg.id);
            playAt('ss_punch', pp2, 0.85);
            if (pp2 && client.particles) client.particles.burst('impact', [pp2[0], pp2[1] + 3, pp2[2]]);
          }
        } else if (k === 'wash') {
          var wp = playerPos(msg.id);
          playAt('ss_splash', wp, 0.95);
          if (wp && client.particles) client.particles.burst('dust', [wp[0], wp[1] + 1, wp[2]], { radius: 3 });
          if (msg.id === me) {
            arena.flashScreen('rgba(40,120,220,0.45)', 380);
            client.hud.toast('Washed away! Back to your checkpoint', 'bad');
            carry = null; ride = null; slide = null;
          }
        } else if (k === 'own') {
          // one of the course's own machines did something to somebody
          var it = machineById(msg.m);
          if (it && (msg.id !== me || msg.e === 'back')) machineHit(it, msg.e, msg.id);
          if (it && msg.id === me && msg.e === 'back') {
            arena.flashScreen(it.k.flash || 'rgba(255,90,60,0.45)', 380);
            client.hud.toast(it.k.back || 'Caught! Back to your checkpoint', 'bad');
            carry = null; ride = null; slide = null;
          }
        }
        tellCourse(k, msg);
        // the course's moving scenery hears it too (a bell rung at a
        // checkpoint, an admiral saluting a finisher)
        if (rigs.length && global.Rigs) global.Rigs.notify(rigs, k, msg, rigCtx);
      }
    };

    function onDynamic(changes) {
      var t = now();
      for (var key in changes) {
        if (changes[key]) continue;
        var d = arena.dynamic[key];
        if (!d || d.group !== 'crumble') continue;
        fellAt[key] = t;
        var box = tileBox(key);
        if (!box) continue;
        var c = [(box[0][0] + box[1][0]) / 2, box[1][1], (box[0][2] + box[1][2]) / 2];
        playAt('ss_crumble', c, 0.9);
        if (client.particles) {
          for (var i = 0; i < 14; i++) {
            client.particles.spawn({ p: [c[0] + (Math.random() - 0.5) * (box[1][0] - box[0][0]), c[1] - 0.5,
                                         c[2] + (Math.random() - 0.5) * (box[1][2] - box[0][2])],
              v: [(Math.random() - 0.5) * 4, -2 - Math.random() * 4, (Math.random() - 0.5) * 4],
              life: 1.0 + Math.random() * 0.5, size: 0.5 + Math.random() * 0.5, grow: -0.2, gravity: -30,
              spin: 5, blend: 'normal', shape: 'spark', colors: ['#c8a068', '#8a6a3a', '#5a3a1a'] });
          }
        }
      }
    }

    // ------------------------------------------------------------ hooks
    return {
      messages: messages,
      onMap: loadMap,
      onArea: function () { arena.setRole(''); reset(); },
      onState: function (state) { applyState(state.ss); },
      onSnapshot: function (msg) {
        ax = msg.ax || {};
        takeClocks();
        if (shop.length) takeShop();
      },
      onMe: function (me) {
        var t = now();
        var held = me.pw || {};
        ['spring', 'feather', 'shield'].forEach(function (kind) {
          pw[kind] = held[kind] ? t + held[kind] : 0;
        });
        roleChip();
      },
      onPhase: function (msg) {
        if (msg.phase === 'setup') {
          pw = {}; hurryUntil = 0; carry = null; boostUntil = 0; twist.on = false;
          roleChip();
        }
        if (msg.phase !== 'active') { arena.side(''); lastSide = ''; setVeil(0); }
      },
      onDynamic: onDynamic,
      onEnd: function (msg) {
        twist.on = false;
        setVeil(0);
        arena.side(''); lastSide = '';
        var place = arena.me.place || 0;
        if (place) client.hud.toast('You finished ' + ordinal(place) + (arena.me.time ? ' in ' + Arena.fmt(arena.me.time) : ''), place <= 3 ? 'good' : '');
        else if (client.myTeam) client.hud.toast('You reached checkpoint ' + (arena.me.cp || 0) + ' -- the clock beat you');
      },
      goLine: function () { return 'Race to the finish -- bonk your rivals off the course!'; },
      // home already, the glove still swings -- at rivals home too (the server decides)
      canFire: function () { return arena.phase === 'active'; },
      isCustom: function (stats) { return !!(stats && String(stats.kind || '').indexOf('ss_') === 0); },
      localFire: function (stats) {
        if (stats.kind === 'ss_bonk') {
          client.audio.play('ss_swing', { volume: 0.8 });
          return true;
        }
        return false;
      },
      useDown: function () {
        if (!inPlay()) return false;
        if (shop.length && pullLever()) return true;
        if (tellCourse('use', {})) return false;       // the course's rules want it: on to the server
        if ((arena.me.rocket || 0) <= 0) {
          client.hud.toast('No rocket -- look for one on the course');
          return true;
        }
        return false;
      },
      moveScale: moveScale,
      jumpScale: jumpScale,
      gravityScale: gravityScale,
      afterStep: afterStep,
      jolt: function () {
        var left = shakeUntil - now();
        if (left <= 0) return null;
        var k = left * 1.6;
        return [Math.sin(now() * 71) * 0.18 * k, Math.cos(now() * 63) * 0.12 * k, 0, Math.sin(now() * 57) * 0.01 * k];
      },
      draw: function (renderer, dt, time) {
        stepClocks(dt);
        stepVeil(time);
        drawSweepers(renderer, time);
        drawHammers(renderer);
        drawLasers(renderer, time);
        drawBelts(renderer, dt);
        drawBoosts(renderer, time);
        drawJelly(renderer, time);
        drawTiles(renderer);
        drawPowers(renderer, time);
        drawWind(renderer, time);
        drawTurntables(renderer, time);
        drawUpdrafts(renderer, time);
        drawBumpers(renderer, time);
        drawRollers(renderer, time);
        drawCrushers(renderer, time);
        drawFlames(renderer, time);
        drawLowG(renderer, time);
        drawCannons(renderer, time);
        drawZips(renderer, time);
        drawCarriers(renderer, time);
        drawPortals(renderer, time);
        drawColours(renderer, time);
        drawPunchers(renderer, time);
        drawTides(renderer, time);
        drawIce(renderer, time);
        drawShop(renderer, time, dt);
        drawBeacon(renderer, time);
        drawRacers(renderer, time);
        if (rigs.length && global.Rigs) {
          global.Rigs.draw(rigs, renderer, dt, eye(), rigCtx, (client.map && client.map.fog) || 900);
        }
      },
      nameTag: function (player) {
        if (arena.phase !== 'active') return null;
        var e = (ax.pr || {})[String(player.id)];
        if (!e) return null;
        return { sub: e[2] ? ordinal(e[2]) + ' home' : 'CP ' + (e[1] || 0) };
      },
      hud: hud,
      prompt: prompt,
      scoreHead: function () {
        return '<th>Player</th><th>Place</th><th>Checkpoints</th><th>Score</th>';
      },
      scoreRow: function (row) {
        return '<td>' + (row.place ? ordinal(row.place) : '-') + '</td><td>' + (row.cp || 0) + '</td><td>' + (row.score || 0) + '</td>';
      },
      introInfo: function () { return { kicker: 'THE NEXT COURSE' }; },
      // for the tools that walk a person about the course without a browser
      // (tools/skycheck.js): a machine's boxes now, or ``ahead`` seconds on,
      // and the deck underfoot
      shopNow: function (id, ahead) {
        var it = machineById(id);
        return !it ? null : (ahead && it.k.boxes ? it.k.boxes(it.s, machineTime(it) + ahead, view) : it.now);
      },
      shopUnder: function () { return under ? [under.it.s.id, under.n] : null; }
    };
  }
  Arena.register('sky_sprint', plugin);
  global.SkySprint.plugin = plugin;

  /* The course at one moment with all its machinery on it, drawn by the plugin
     itself: for a picture of a course that nobody is playing (tools/
     areacheck.py, tools/skycheck.py).  ``o``: t (every clock's time), twist (on
     or not), eye, players ([{ id, pos, team }]) and dt. */
  global.AreaStills = global.AreaStills || {};
  global.AreaStills.sky_sprint = function (renderer, map, o) {
    o = o || {};
    var still = global.AreaStills._sky_sprint;
    if (!still || still.map !== map) {
      var c = (map.markers || {}).centre || [0, 0, 0], quiet = function () {};
      var client = {
        myId: 0, myTeam: 'red', players: {}, keys: {}, map: map, thirdPerson: true, net: null, constants: {},
        local: { pos: [c[0], 9000, c[2]], vel: [0, 0, 0], yaw: 0, pitch: 0, alive: true },
        audio: { play: quiet }, particles: null, hud: { toast: quiet, setPrompt: quiet },
        physics: global.Physics ? new global.Physics(map, {}) : null,
        cameraPosition: function () { return { eye: still.eye }; }
      };
      var dynamic = (map.markers || {}).dynamic || {}, on = {};
      Object.keys(dynamic).forEach(function (key) { on[key] = !!dynamic[key].on; });
      // (nobody's race: no beam on a next checkpoint, no veil over the view)
      var arena = { client: client, me: {}, phase: 'picture', dynamic: dynamic, dynOn: on, send: quiet, side: quiet, banner: quiet,
                    setRole: quiet, flashScreen: quiet, teamName: function (t) { return t; } };
      still = global.AreaStills._sky_sprint = { map: map, client: client, plugin: plugin(arena), eye: c };
      still.plugin.onMap(map);
    }
    still.eye = o.eye || still.eye;
    still.client.players = {};
    (o.players || []).forEach(function (p) { still.client.players[p.id] = { id: p.id, pos: p.pos, target: p.pos, team: p.team, alive: true }; });
    var t = o.t || 0, twist = ((map.markers || {}).extra || {}).twist || '';
    still.plugin.onState({ ss: { twist: twist, on: !!o.twist } });
    still.plugin.onSnapshot({ ax: { ht: t, hc: t, lc: t, bt: t, rate: [1, 1, 1, 1], own: o.own || [], tw: o.twist ? twist : undefined } });
    still.plugin.draw(renderer, o.dt || 0, o.time === undefined ? t : o.time);
  };

  // ============================================================ sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('ss_go', function (vol) {
      [523, 659, 784, 1046].forEach(function (f, i) {
        this.later(i * 90, function () { this.tone({ type: 'square', freq: f, dur: 0.18, gain: 0.08 * vol }); });
      }, this);
      this.later(360, function () { this.noise({ filter: 'highpass', freq: 3000, dur: 0.4, gain: 0.1 * vol }); });
    });
    GA.register('ss_cp', function (vol) {
      this.tone({ type: 'triangle', freq: 880, dur: 0.14, gain: 0.12 * vol });
      this.later(100, function () { this.tone({ type: 'triangle', freq: 1318, dur: 0.3, gain: 0.11 * vol }); });
    });
    GA.register('ss_first', function (vol) {
      [659, 784, 988, 1318].forEach(function (f, i) {
        this.later(i * 70, function () { this.tone({ type: 'square', freq: f, dur: 0.16, gain: 0.07 * vol }); });
      }, this);
      this.later(300, function () { this.tone({ type: 'triangle', freq: 1568, dur: 0.4, gain: 0.1 * vol }); });
    });
    GA.register('ss_finish', function (vol) {
      [[523, 0, 0.12], [523, 130, 0.12], [523, 260, 0.12], [659, 390, 0.5], [587, 640, 0.14], [659, 790, 0.14],
       [784, 940, 0.7]].forEach(function (n) {
        this.later(n[1], function () {
          this.tone({ type: 'square', freq: n[0], dur: n[2], gain: 0.07 * vol });
          this.tone({ type: 'triangle', freq: n[0] / 2, dur: n[2], gain: 0.08 * vol });
        });
      }, this);
      this.later(940, function () { this.noise({ filter: 'highpass', freq: 4000, dur: 0.9, gain: 0.12 * vol }); });
    });
    GA.register('ss_boing', function (vol) {
      this.tone({ type: 'sine', freq: 160, freqEnd: 720, dur: 0.26, gain: 0.22 * vol });
      this.tone({ type: 'triangle', freq: 320, freqEnd: 1440, dur: 0.2, gain: 0.05 * vol });
    });
    GA.register('ss_jelly', function (vol) {
      this.tone({ type: 'sine', freq: 200, freqEnd: 520, dur: 0.16, gain: 0.2 * vol });
      [120, 220, 310].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'sine', freq: 420 - i * 60, freqEnd: 300 - i * 40, dur: 0.1, gain: (0.12 - i * 0.03) * vol }); });
      }, this);
    });
    GA.register('ss_whoosh', function (vol) {
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 3400, dur: 0.38, gain: 0.25 * vol });
    });
    GA.register('ss_swing', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1900, freqEnd: 500, dur: 0.15, gain: 0.22 * vol });
    });
    GA.register('ss_bonk', function (vol) {
      this.tone({ type: 'square', freq: 540, freqEnd: 150, dur: 0.12, gain: 0.12 * vol });
      this.tone({ type: 'sine', freq: 95, freqEnd: 50, dur: 0.16, gain: 0.3 * vol });
      this.noise({ filter: 'lowpass', freq: 1400, dur: 0.06, gain: 0.25 * vol });
    });
    GA.register('ss_thwack', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 120, dur: 0.32, gain: 0.5 * vol });
      this.tone({ type: 'sine', freq: 72, freqEnd: 34, dur: 0.32, gain: 0.35 * vol });
      this.tone({ type: 'square', freq: 210, freqEnd: 90, dur: 0.08, gain: 0.08 * vol });
    });
    GA.register('ss_zap', function (vol) {
      this.tone({ type: 'sawtooth', freq: 1900, freqEnd: 110, dur: 0.3, gain: 0.12 * vol });
      this.noise({ filter: 'highpass', freq: 4200, dur: 0.16, gain: 0.14 * vol });
    });
    GA.register('ss_fall', function (vol) {
      this.tone({ type: 'sine', freq: 980, freqEnd: 170, dur: 0.85, gain: 0.12 * vol });
    });
    GA.register('ss_power', function (vol) {
      [784, 1046, 1318, 1568].forEach(function (f, i) {
        this.later(i * 55, function () { this.tone({ type: 'triangle', freq: f, dur: 0.14, gain: 0.1 * vol }); });
      }, this);
      this.later(200, function () { this.noise({ filter: 'highpass', freq: 5000, dur: 0.3, gain: 0.08 * vol }); });
    });
    GA.register('ss_rocket', function (vol) {
      this.noise({ filter: 'lowpass', freq: 400, freqEnd: 2600, dur: 0.65, gain: 0.4 * vol });
      this.tone({ type: 'sawtooth', freq: 80, freqEnd: 240, dur: 0.6, gain: 0.07 * vol });
    });
    GA.register('ss_bubble', function (vol) {
      this.tone({ type: 'sine', freq: 300, freqEnd: 900, dur: 0.08, gain: 0.18 * vol });
      this.later(110, function () { this.tone({ type: 'sine', freq: 520, freqEnd: 1300, dur: 0.07, gain: 0.14 * vol }); });
    });
    GA.register('ss_creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 150, freqEnd: 105, dur: 0.55, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 520, freqEnd: 380, dur: 0.55, gain: 0.12 * vol });
    });
    GA.register('ss_crumble', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1500, freqEnd: 180, dur: 0.6, gain: 0.42 * vol });
      [90, 200, 330].forEach(function (ms) {
        this.later(ms, function () { this.noise({ filter: 'bandpass', freq: 900, dur: 0.05, gain: 0.2 * vol }); });
      }, this);
    });
    GA.register('ss_hurry', function (vol) {
      for (var i = 0; i < 6; i++) {
        (function (k) {
          this.later(k * 150, function () { this.tone({ type: 'square', freq: k % 2 ? 1318 : 988, dur: 0.1, gain: 0.07 * vol }); });
        }).call(this, i);
      }
    });
    GA.register('ss_warn', function (vol) {
      [[440, 0], [330, 220], [440, 440], [330, 660]].forEach(function (n) {
        this.later(n[1], function () { this.tone({ type: 'square', freq: n[0], dur: 0.18, gain: 0.07 * vol }); });
      }, this);
    });
    GA.register('ss_ringout', function (vol) {
      this.tone({ type: 'sawtooth', freq: 392, freqEnd: 370, dur: 0.3, gain: 0.07 * vol });
      this.later(300, function () { this.tone({ type: 'sawtooth', freq: 370, freqEnd: 196, dur: 0.6, gain: 0.07 * vol }); });
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 500, dur: 0.9, gain: 0.08 * vol });
    });
    GA.register('ss_twist_reverse', function (vol) {
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 38, dur: 1.1, gain: 0.12 * vol });
      this.noise({ filter: 'bandpass', freq: 320, freqEnd: 160, dur: 1.1, gain: 0.25 * vol });
      [200, 480, 760].forEach(function (ms) {
        this.later(ms, function () { this.tone({ type: 'square', freq: 260, freqEnd: 180, dur: 0.07, gain: 0.08 * vol }); });
      }, this);
    });
    GA.register('ss_twist_sugar_rush', function (vol) {
      [523, 659, 784, 1046, 1318, 1568, 2093].forEach(function (f, i) {
        this.later(i * 45, function () { this.tone({ type: 'triangle', freq: f, dur: 0.12, gain: 0.09 * vol }); });
      }, this);
      this.later(330, function () { this.tone({ type: 'sine', freq: 600, freqEnd: 1800, dur: 0.4, gain: 0.08 * vol }); });
    });
    GA.register('ss_twist_drop', function (vol) {
      this.noise({ filter: 'highpass', freq: 400, freqEnd: 6000, dur: 0.7, gain: 0.16 * vol });
      this.later(700, function () {
        this.tone({ type: 'sine', freq: 150, freqEnd: 40, dur: 0.4, gain: 0.5 * vol });
        this.tone({ type: 'sawtooth', freq: 55, dur: 0.6, gain: 0.08 * vol });
      });
    });
    GA.register('ss_bumper', function (vol) {
      this.tone({ type: 'square', freq: 880, freqEnd: 1320, dur: 0.08, gain: 0.08 * vol });
      this.later(60, function () { this.tone({ type: 'triangle', freq: 1760, freqEnd: 990, dur: 0.18, gain: 0.07 * vol }); });
    });
    GA.register('ss_squash', function (vol) {
      this.noise({ filter: 'lowpass', freq: 300, freqEnd: 80, dur: 0.4, gain: 0.5 * vol });
      this.tone({ type: 'sine', freq: 70, freqEnd: 40, dur: 0.35, gain: 0.25 * vol });
    });
    GA.register('ss_burn', function (vol) {
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 300, dur: 0.6, gain: 0.3 * vol });
      this.noise({ filter: 'highpass', freq: 3000, freqEnd: 1500, dur: 0.4, gain: 0.08 * vol });
    });
    GA.register('ss_lift', function (vol) {
      this.noise({ filter: 'bandpass', freq: 400, freqEnd: 1600, dur: 0.9, gain: 0.12 * vol });
    });
    GA.register('ss_twist_multiball', function (vol) {
      [523, 784, 1046, 1568].forEach(function (f, i) {
        this.later(i * 80, function () { this.tone({ type: 'square', freq: f, dur: 0.12, gain: 0.06 * vol }); });
      }, this);
    });
    GA.register('ss_twist_midnight', function (vol) {
      for (var i = 0; i < 4; i++) {
        this.later(i * 380, function () {
          this.tone({ type: 'sine', freq: 392, dur: 1.2, gain: 0.08 * vol });
          this.tone({ type: 'sine', freq: 784, dur: 0.8, gain: 0.03 * vol });
        });
      }
    });
    GA.register('ss_twist_full_burn', function (vol) {
      this.noise({ filter: 'lowpass', freq: 400, freqEnd: 900, dur: 1.4, gain: 0.35 * vol });
    });
    GA.register('ss_twist_gravity_off', function (vol) {
      this.tone({ type: 'sine', freq: 660, freqEnd: 110, dur: 1.4, gain: 0.08 * vol });
      this.tone({ type: 'triangle', freq: 990, freqEnd: 165, dur: 1.4, gain: 0.04 * vol });
    });
    GA.register('ss_twist_eclipse', function (vol) {
      this.tone({ type: 'sine', freq: 110, dur: 2.2, gain: 0.12 * vol });
      this.tone({ type: 'sine', freq: 116, dur: 2.2, gain: 0.08 * vol });
      this.noise({ filter: 'lowpass', freq: 200, dur: 1.6, gain: 0.15 * vol });
    });
    GA.register('ss_twist_dragon_wakes', function (vol) {
      this.tone({ type: 'sawtooth', freq: 90, freqEnd: 60, dur: 1.2, gain: 0.12 * vol });
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 200, dur: 1.2, gain: 0.3 * vol });
    });
    GA.register('ss_twist_flash_flood', function (vol) {
      this.noise({ filter: 'lowpass', freq: 600, freqEnd: 1200, dur: 1.6, gain: 0.3 * vol });
      this.noise({ filter: 'highpass', freq: 2500, dur: 1.6, gain: 0.05 * vol });
    });
    GA.register('ss_twist_avalanche', function (vol) {
      this.noise({ filter: 'lowpass', freq: 160, freqEnd: 90, dur: 2.0, gain: 0.5 * vol });
      this.tone({ type: 'sine', freq: 45, dur: 1.8, gain: 0.2 * vol });
    });
    GA.register('ss_twist_broadside', function (vol) {
      [0, 180, 330, 520, 640].forEach(function (ms, i) {
        this.later(ms, function () {
          this.tone({ type: 'sine', freq: 80 - i * 4, freqEnd: 30, dur: 0.5, gain: 0.45 * vol });
          this.noise({ filter: 'lowpass', freq: 1400, freqEnd: 120, dur: 0.5, gain: 0.35 * vol });
        });
      }, this);
    });
    GA.register('ss_twist_crescendo', function (vol) {
      [196.0, 261.6, 329.6, 392.0, 523.3].forEach(function (f, i) {
        this.later(i * 110, function () {
          this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 1.02, dur: 1.5 - i * 0.15, gain: 0.05 * vol });
          this.tone({ type: 'sine', freq: f * 2, dur: 1.2 - i * 0.1, gain: 0.04 * vol });
        });
      }, this);
      this.later(560, function () {
        this.noise({ filter: 'bandpass', freq: 900, freqEnd: 3200, dur: 0.9, gain: 0.08 * vol });
        this.tone({ type: 'triangle', freq: 1046.5, dur: 1.0, gain: 0.06 * vol });
      });
    });
    GA.register('ss_twist_storm', function (vol) {
      // a crack of lightning, the thunder rolling after it, rain coming on
      this.noise({ filter: 'highpass', freq: 2000, freqEnd: 600, dur: 0.25, gain: 0.2 * vol });
      this.later(180, function () {
        this.noise({ filter: 'lowpass', freq: 260, freqEnd: 60, dur: 1.8, gain: 0.3 * vol });
        this.tone({ type: 'sine', freq: 50, freqEnd: 32, dur: 1.6, gain: 0.2 * vol });
      });
      this.later(900, function () { this.noise({ filter: 'bandpass', freq: 3000, freqEnd: 2600, dur: 1.4, gain: 0.08 * vol }); });
    });
    GA.register('ss_twist_fee_fi_fo_fum', function (vol) {
      // four great stamps, each lower, and the hall shaking
      [0, 520, 1040, 1560].forEach(function (ms, i) {
        this.later(ms, function () {
          this.tone({ type: 'sine', freq: 70 - i * 6, freqEnd: 32, dur: 0.6, gain: 0.3 * vol });
          this.noise({ filter: 'lowpass', freq: 380, freqEnd: 90, dur: 0.45, gain: 0.22 * vol });
          this.tone({ type: 'sawtooth', freq: 140 - i * 12, freqEnd: 110 - i * 12, dur: 0.35, gain: 0.05 * vol });
        });
      }, this);
    });
    GA.register('ss_twist_dice_roll', function (vol) {
      // a cup of dice shaken, then thrown and clattering across the board
      for (var i = 0; i < 7; i++) {
        this.later(i * 90, function () { this.noise({ filter: 'bandpass', freq: 2400, freqEnd: 1800, dur: 0.06, gain: 0.12 * vol }); });
      }
      [0, 130, 230, 310, 370].forEach(function (ms, i) {
        this.later(700 + ms, function () {
          this.noise({ filter: 'bandpass', freq: 1500 - i * 120, dur: 0.07, gain: (0.16 - i * 0.02) * vol });
          this.tone({ type: 'triangle', freq: 520 - i * 40, dur: 0.06, gain: 0.05 * vol });
        });
      }, this);
      this.later(1150, function () {
        [523.25, 659.25, 783.99, 1046.5].forEach(function (f, i) {
          this.later(i * 70, function () { this.tone({ type: 'square', freq: f, dur: 0.25, gain: 0.04 * vol }); });
        }, this);
      });
    });
    GA.register('ss_twist_swarm', function (vol) {
      for (var i = 0; i < 6; i++) {
        this.later(i * 140, function () {
          var f = 190 + Math.random() * 40;
          this.tone({ type: 'sawtooth', freq: f, freqEnd: f * 1.06, dur: 0.6, gain: 0.05 * vol });
          this.tone({ type: 'square', freq: f * 1.5, dur: 0.4, gain: 0.02 * vol });
        });
      }
      this.noise({ filter: 'bandpass', freq: 400, freqEnd: 900, dur: 1.4, gain: 0.08 * vol });
    });
    GA.register('ss_twist_deep_freeze', function (vol) {
      this.noise({ filter: 'highpass', freq: 2400, freqEnd: 7000, dur: 1.6, gain: 0.12 * vol });
      [1318.5, 1567.98, 1975.5, 2637.0].forEach(function (f, i) {
        this.later(i * 140, function () { this.tone({ type: 'sine', freq: f, dur: 1.2, gain: 0.05 * vol }); });
      }, this);
      this.later(700, function () { this.tone({ type: 'triangle', freq: 220, freqEnd: 110, dur: 1.4, gain: 0.08 * vol }); });
    });
    GA.register('ss_twist_witching_hour', function (vol) {
      [0, 560, 1120].forEach(function (ms) {
        this.later(ms, function () {
          this.tone({ type: 'sine', freq: 196, freqEnd: 194, dur: 1.6, gain: 0.16 * vol });
          this.tone({ type: 'sine', freq: 466, dur: 1.0, gain: 0.05 * vol });
          this.tone({ type: 'triangle', freq: 98, dur: 1.8, gain: 0.09 * vol });
        });
      }, this);
      this.later(1700, function () {
        [0, 80, 160, 240, 320, 400].forEach(function (ms, i) {
          this.later(ms, function () {
            this.tone({ type: 'sawtooth', freq: 980 - i * 50, freqEnd: 760 - i * 50, dur: 0.07, gain: 0.05 * vol });
          });
        }, this);
      });
    });
    GA.register('ss_twist_typhoon', function (vol) {
      this.noise({ filter: 'bandpass', freq: 300, freqEnd: 1100, dur: 1.2, gain: 0.3 * vol });
      this.later(900, function () { this.noise({ filter: 'bandpass', freq: 1100, freqEnd: 260, dur: 1.3, gain: 0.25 * vol }); });
    });
    // the newest kit
    GA.register('ss_load', function (vol) {
      this.tone({ type: 'square', freq: 220, freqEnd: 180, dur: 0.08, gain: 0.08 * vol });
      this.later(120, function () { this.noise({ filter: 'highpass', freq: 3200, freqEnd: 5200, dur: 0.6, gain: 0.08 * vol }); });
    });
    GA.register('ss_cannon', function (vol) {
      this.tone({ type: 'sine', freq: 90, freqEnd: 30, dur: 0.6, gain: 0.6 * vol });
      this.noise({ filter: 'lowpass', freq: 1800, freqEnd: 120, dur: 0.7, gain: 0.55 * vol });
      this.later(60, function () { this.noise({ filter: 'bandpass', freq: 700, freqEnd: 200, dur: 0.5, gain: 0.25 * vol }); });
    });
    GA.register('ss_zip', function (vol) {
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 2400, dur: 1.4, gain: 0.14 * vol });
      this.tone({ type: 'sawtooth', freq: 180, freqEnd: 420, dur: 1.2, gain: 0.03 * vol });
    });
    GA.register('ss_board', function (vol) {
      this.tone({ type: 'triangle', freq: 330, dur: 0.1, gain: 0.1 * vol });
      this.later(90, function () { this.tone({ type: 'triangle', freq: 495, dur: 0.14, gain: 0.09 * vol }); });
    });
    GA.register('ss_tele', function (vol) {
      this.tone({ type: 'sine', freq: 1200, freqEnd: 200, dur: 0.35, gain: 0.12 * vol });
      this.tone({ type: 'triangle', freq: 300, freqEnd: 1800, dur: 0.35, gain: 0.06 * vol });
      this.noise({ filter: 'highpass', freq: 4000, dur: 0.25, gain: 0.08 * vol });
    });
    GA.register('ss_punch', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1200, freqEnd: 200, dur: 0.18, gain: 0.5 * vol });
      this.tone({ type: 'sine', freq: 160, freqEnd: 60, dur: 0.2, gain: 0.35 * vol });
      this.tone({ type: 'square', freq: 640, freqEnd: 320, dur: 0.06, gain: 0.06 * vol });
    });
    GA.register('ss_splash', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1400, freqEnd: 300, dur: 0.7, gain: 0.4 * vol });
      this.later(80, function () { this.noise({ filter: 'highpass', freq: 3000, dur: 0.4, gain: 0.12 * vol }); });
    });
    GA.register('ss_call', function (vol) {
      [880, 1175, 880, 1175].forEach(function (f, i) {
        this.later(i * 110, function () { this.tone({ type: 'triangle', freq: f, dur: 0.1, gain: 0.08 * vol }); });
      }, this);
    });
    // for the arrival scenes
    GA.register('ss_clank', function (vol) {
      [310, 466, 622].forEach(function (f) { this.tone({ type: 'square', freq: f, freqEnd: f * 0.96, dur: 0.22, gain: 0.05 * vol }); }, this);
      this.noise({ filter: 'bandpass', freq: 2400, dur: 0.06, gain: 0.25 * vol });
    });
    GA.register('ss_hiss', function (vol) {
      this.noise({ filter: 'highpass', freq: 2600, freqEnd: 5200, dur: 1.2, gain: 0.16 * vol });
    });
    GA.register('ss_pop', function (vol) {
      this.tone({ type: 'sine', freq: 520, freqEnd: 1500, dur: 0.06, gain: 0.2 * vol });
    });
    GA.register('ss_kick', function (vol) {
      this.tone({ type: 'sine', freq: 140, freqEnd: 40, dur: 0.24, gain: 0.5 * vol });
      this.noise({ filter: 'lowpass', freq: 600, dur: 0.03, gain: 0.2 * vol });
    });
    GA.register('ss_synth', function (vol) {
      [220, 262, 330, 440, 330, 262, 220, 196].forEach(function (f, i) {
        this.later(i * 125, function () { this.tone({ type: 'sawtooth', freq: f * 2, dur: 0.11, gain: 0.045 * vol }); });
      }, this);
    });
    GA.register('ss_gong', function (vol) {
      [[110, 0.3], [167, 0.12], [233, 0.08], [331, 0.05]].forEach(function (p) {
        this.tone({ type: 'sine', freq: p[0], freqEnd: p[0] * 0.98, dur: 3.2, gain: p[1] * vol });
      }, this);
      this.noise({ filter: 'lowpass', freq: 800, freqEnd: 120, dur: 0.6, gain: 0.25 * vol });
    });
    GA.register('ss_chime', function (vol) {
      [1175, 1319, 1568, 1760, 2093].forEach(function (f, i) {
        this.later(i * 110, function () { this.tone({ type: 'triangle', freq: f, dur: 0.6, gain: 0.05 * vol }); });
      }, this);
    });
  }

  // =================================================== arrival scenes
  var Intro = global.AreaIntro;
  if (!Intro) return;
  var K = Intro.kit;
  var VW = K.VW, VH = K.VH, TAU = K.TAU, HEAVY = K.HEAVY;
  var seg = K.seg, lerp = K.lerp, outCubic = K.outCubic, outBack = K.outBack, inOut = K.inOut;
  var dot = K.dot, additive = K.additive, roundRect = K.roundRect, fitSize = K.fitSize;
  var between = K.between, wobble = K.wobble, makeStars = K.makeStars, stars = K.stars;
  var SKIN = '#f5cd30', TORSO = '#c4281c', LEGS = '#0d69ac';

  /* A racer in the classic colours -- yellow head and arms, red torso,
     blue legs -- running, or tucked for a jump; (x, y) is the feet. */
  function racer(ctx, x, y, s, t, phase, air, face) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(s * (face || 1), s);
    var swing = air ? 0.7 : Math.sin(t * 14 + phase) * 0.75;
    function limb(px, py, w, h, ang, colour) {
      ctx.save(); ctx.translate(px, py); ctx.rotate(ang);
      ctx.fillStyle = colour; ctx.fillRect(-w / 2, 0, w, h);
      ctx.restore();
    }
    limb(-7, -40, 13, 40, air ? -0.9 : swing, LEGS);
    limb(7, -40, 13, 40, air ? 0.5 : -swing, LEGS);
    limb(-21, -79, 11, 37, air ? -2.1 : -swing * 0.9, SKIN);
    ctx.fillStyle = TORSO; ctx.fillRect(-15, -81, 30, 43);
    limb(21, -79, 11, 37, air ? 2.1 : swing * 0.9, SKIN);
    ctx.fillStyle = SKIN; roundRect(ctx, -12, -107, 24, 25, 6); ctx.fill();
    ctx.fillStyle = '#1a1a1a';
    ctx.fillRect(-6, -99, 3, 5); ctx.fillRect(4, -99, 3, 5);
    ctx.strokeStyle = '#1a1a1a'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(1, -93, 5, 0.25, Math.PI - 0.25); ctx.stroke();
    ctx.restore();
  }

  function titleText(ctx, text, x, y, max, size0, fill, stroke, lw, font) {
    var size = fitSize(ctx, text, 'bold #px ' + (font || HEAVY), size0 || 110, max, 0.04);
    ctx.font = 'bold ' + size + 'px ' + (font || HEAVY);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.lineJoin = 'round';
    if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw || 10; ctx.strokeText(text, x, y); }
    ctx.fillStyle = fill;
    ctx.fillText(text, x, y);
    ctx.textAlign = 'left';
    return size;
  }

  // the shared figures, for the courses whose arrival scenes live in a
  // script of their own (static/js/worlds/sky_sprint/<course>.js, loaded
  // after this one)
  global.SkySprintScenes = { racer: racer, titleText: titleText,
                             // the machinery's motion, for the courses' scenery
                             phaseOf: phaseOf, colourState: colourState, carrierDeck: carrierDeck,
                             puncherExt: puncherExt, tideLevel: tideLevel };

  // ------------------------------------------------ The Foundry
  Intro.register('ss_foundry', {
    name: 'The Foundry',
    tagline: 'Over the pour, along the girders, under the hammers -- and do not touch the steel.',
    accent: '#ff8a2a',
    cues: [[0.3, 'ss_clank', 0.6], [0.9, 'ss_hiss', 0.5], [1.75, 'ss_thwack', 0.9], [2.5, 'ss_clank', 0.7],
           [3.35, 'ss_thwack', 0.8], [4.2, 'ss_go', 0.6]],
    shakes: [[1.75, 6, 0.4], [3.35, 4, 0.35]],
    tagY: 560, tagAt: 3.5,
    setup: function (r) {
      var d = { sparks: [], stacks: [], smoke: [] };
      for (var i = 0; i < 70; i++) d.sparks.push([between(r, -1, 1), between(r, 0.3, 1), between(r, 0, 2), between(r, 2, 5)]);
      for (var s = 0; s < 6; s++) d.stacks.push([120 + s * 260 + between(r, -40, 40), between(r, 160, 320), between(r, 40, 70)]);
      for (var m = 0; m < 30; m++) d.smoke.push([between(r, 0, 6), between(r, 0, 1), between(r, 30, 80)]);
      return d;
    },
    draw: function (ctx, t, d) {
      var sky = ctx.createLinearGradient(0, 0, 0, VH);
      sky.addColorStop(0, '#120a0a'); sky.addColorStop(0.55, '#4a1e10'); sky.addColorStop(1, '#a0441a');
      ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
      // the stacks and their smoke
      d.stacks.forEach(function (st, i) {
        ctx.fillStyle = '#1a0e0c';
        ctx.fillRect(st[0] - st[2] / 2, st[1], st[2], VH - st[1]);
        ctx.fillStyle = '#c8a030'; ctx.fillRect(st[0] - st[2] / 2, st[1] + 30, st[2], 8);
        d.smoke.forEach(function (sm, k) {
          if (k % d.stacks.length !== i) return;
          var age = (t * 0.5 + sm[1] * 3) % 3;
          ctx.fillStyle = 'rgba(60,40,36,' + (0.5 * (1 - age / 3)) + ')';
          ctx.beginPath(); ctx.arc(st[0] + age * 40, st[1] - age * 90, sm[2] * (0.4 + age / 3), 0, TAU); ctx.fill();
        });
      });
      // the works: a long shed, its windows glowing
      ctx.fillStyle = '#140c0a'; ctx.fillRect(0, 560, VW, 340);
      for (var w = 0; w < 22; w++) {
        ctx.fillStyle = 'rgba(255,150,60,' + (0.55 + 0.25 * Math.sin(t * 3 + w)) + ')';
        ctx.fillRect(30 + w * 72, 600, 40, 26);
      }
      // the ladle tipping, the pour, the mould glowing
      var tip = inOut(seg(t, 0.4, 1.4)) * 0.75;
      ctx.save(); ctx.translate(1150, 330); ctx.rotate(tip);
      ctx.fillStyle = '#3a2e2a'; ctx.beginPath(); ctx.moveTo(-90, -60); ctx.lineTo(90, -60); ctx.lineTo(70, 70); ctx.lineTo(-70, 70); ctx.fill();
      ctx.fillStyle = '#ffb040'; ctx.fillRect(-84, -62, 168, 12);
      ctx.restore();
      ctx.fillStyle = '#2a2420'; ctx.fillRect(1146, 120, 8, 170);
      if (t > 1.1) {
        var pour = seg(t, 1.1, 1.5);
        additive(ctx, function () {
          var g = ctx.createLinearGradient(1230, 300, 1240, 640);
          g.addColorStop(0, '#fff2a0'); g.addColorStop(1, '#ff6a1a');
          ctx.fillStyle = g;
          ctx.fillRect(1226 + Math.sin(t * 20) * 2, 300, 20, 340 * pour);
          dot(ctx, '#ff8a2a', 1236, 650, 160, 0.7 * pour);
        });
      }
      ctx.fillStyle = '#ff7a20'; ctx.fillRect(1120, 640, 240, 20);
      // sparks spraying off the pour
      if (t > 1.2) {
        additive(ctx, function () {
          d.sparks.forEach(function (s) {
            var age = (t - 1.2 + s[2]) % 1.4;
            var x = 1236 + s[0] * 260 * age, y = 640 - s[1] * 320 * age + 380 * age * age;
            ctx.fillStyle = 'rgba(255,' + Math.round(180 + 70 * s[1]) + ',90,' + (1 - age / 1.4) + ')';
            ctx.fillRect(x, y, s[3], s[3]);
          });
        });
      }
      // girders across the foreground, a racer leaping between them
      ctx.fillStyle = '#2a2a30';
      ctx.fillRect(0, 760, 520, 40); ctx.fillRect(760, 720, 840, 40);
      ctx.fillStyle = '#e8b830';
      for (var g2 = 0; g2 < 13; g2++) ctx.fillRect(g2 * 40, 760, 20, 8);
      for (var g3 = 0; g3 < 21; g3++) ctx.fillRect(760 + g3 * 40, 720, 20, 8);
      var leap = seg(t, 1.9, 2.9);
      var rx = leap > 0 ? lerp(420, 860, leap) : lerp(120, 420, seg(t, 0.4, 1.9));
      var ry = leap > 0 ? lerp(760, 720, leap) - Math.sin(leap * Math.PI) * 180 : 760;
      if (t > 2.9) { rx = lerp(860, 1700, seg(t, 2.9, 5)); ry = 720; }
      racer(ctx, rx, ry, 1.05, t, 0, leap > 0 && leap < 1);
      // the hammer swinging through
      var a = Math.sin((t - 1.0) * 2.1) * 1.0;
      ctx.save(); ctx.translate(600, -40); ctx.rotate(-a);
      ctx.fillStyle = '#5a5e66'; ctx.fillRect(-10, 0, 20, 560);
      ctx.fillStyle = '#3a3e44'; ctx.fillRect(-90, 540, 180, 140);
      ctx.fillStyle = '#e8b830'; ctx.fillRect(-90, 540, 180, 40); ctx.fillRect(-90, 640, 180, 40);
      ctx.restore();
    },
    title: function (ctx, t, d, run) {
      // a steel plate slammed down, hazard-striped and riveted, the name stamped in it
      var at = 1.7, k = outBack(seg(t, at, at + 0.35), 1.6);
      ctx.save();
      ctx.translate(800, 250 - (1 - k) * 420);
      ctx.rotate(-0.025 + wobble(t, at + 0.35, 0.03, 18, 5));
      ctx.fillStyle = '#4a4e56'; roundRect(ctx, -540, -125, 1080, 250, 10); ctx.fill();
      ctx.save(); roundRect(ctx, -540, -125, 1080, 250, 10); ctx.clip();
      for (var s = -14; s < 16; s++) {
        ctx.fillStyle = s % 2 ? '#1e1e22' : '#e8b830';
        ctx.beginPath(); ctx.moveTo(s * 40, -125); ctx.lineTo(s * 40 + 40, -125); ctx.lineTo(s * 40, -95); ctx.lineTo(s * 40 - 40, -95); ctx.fill();
        ctx.beginPath(); ctx.moveTo(s * 40, 95); ctx.lineTo(s * 40 + 40, 95); ctx.lineTo(s * 40, 125); ctx.lineTo(s * 40 - 40, 125); ctx.fill();
      }
      ctx.restore();
      ctx.fillStyle = '#8a8e96';
      [[-510, -70], [510, -70], [-510, 70], [510, 70]].forEach(function (rv) {
        ctx.beginPath(); ctx.arc(rv[0], rv[1], 10, 0, TAU); ctx.fill();
      });
      ctx.globalAlpha = run.alpha;
      ctx.font = 'bold 26px ' + HEAVY; ctx.textAlign = 'center'; ctx.fillStyle = '#e8b830';
      ctx.fillText('SKY SPRINT', 0, -62);
      titleText(ctx, (run.info.name || 'The Foundry').toUpperCase(), 0, 18, 920, 104, '#ffd07a', '#1e1e22', 10);
      var glow = 1 - seg(t, at + 0.3, at + 1.6);
      if (glow > 0) {
        ctx.globalAlpha = run.alpha * glow;
        titleText(ctx, (run.info.name || 'The Foundry').toUpperCase(), 0, 18, 920, 104, '#ff6a1a');
      }
      ctx.restore();
    }
  });

  // ------------------------------------------------ Candy Clouds
  Intro.register('ss_candy', {
    name: 'Candy Clouds',
    tagline: 'Bounce the jelly, wade the taffy, and mind the lollipops on the way to the cake.',
    accent: '#ff7ac8',
    cues: [[0.3, 'ss_pop', 0.6], [0.55, 'ss_pop', 0.5], [0.8, 'ss_pop', 0.6], [1.5, 'ss_jelly', 0.8],
           [2.4, 'ss_boing', 0.8], [3.0, 'ss_twist_sugar_rush', 0.6], [4.1, 'ss_pop', 0.5]],
    shakes: [],
    tagY: 560, tagAt: 3.4,
    setup: function (r) {
      var d = { clouds: [], drops: [], hills: [] };
      for (var i = 0; i < 9; i++) d.clouds.push([between(r, -100, VW), between(r, 60, 420), between(r, 60, 130), between(r, 8, 22)]);
      for (var s = 0; s < 120; s++) d.drops.push([between(r, 0, VW), between(r, 0, VH), between(r, 0, TAU), Math.floor(between(r, 0, 5))]);
      for (var h = 0; h < 7; h++) d.hills.push([h * 260 + between(r, -40, 40), between(r, 120, 220)]);
      return d;
    },
    draw: function (ctx, t, d) {
      var sky = ctx.createLinearGradient(0, 0, 0, VH);
      sky.addColorStop(0, '#ffb8e0'); sky.addColorStop(0.5, '#ffd8c0'); sky.addColorStop(1, '#c8f0e0');
      ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
      // cotton-candy clouds drifting
      d.clouds.forEach(function (c, i) {
        var x = (c[0] + t * c[3]) % (VW + 300) - 150;
        ctx.fillStyle = i % 2 ? 'rgba(255,214,240,0.92)' : 'rgba(214,236,255,0.92)';
        for (var p = 0; p < 5; p++) {
          ctx.beginPath(); ctx.arc(x + (p - 2) * c[2] * 0.42, c[1] - Math.sin(p * 1.3) * c[2] * 0.25, c[2] * (0.38 + 0.12 * Math.sin(p * 2.1)), 0, TAU); ctx.fill();
        }
      });
      // gumdrop hills and candy-cane posts
      var gum = ['#ff5a8a', '#7ad8ff', '#b8ff7a', '#ffd84a', '#c88aff'];
      d.hills.forEach(function (h, i) {
        ctx.fillStyle = gum[i % gum.length];
        ctx.beginPath(); ctx.ellipse(h[0], 900, 170, h[1] + 80, 0, Math.PI, 0); ctx.fill();
        ctx.fillStyle = 'rgba(255,255,255,0.35)';
        ctx.beginPath(); ctx.ellipse(h[0] - 50, 900 - h[1] * 0.75, 30, 16, -0.4, 0, TAU); ctx.fill();
      });
      // the chocolate river
      ctx.fillStyle = '#6a3a1e';
      ctx.beginPath(); ctx.moveTo(0, 820); ctx.quadraticCurveTo(800, 760 + Math.sin(t * 2) * 6, VW, 830); ctx.lineTo(VW, VH); ctx.lineTo(0, VH); ctx.fill();
      ctx.strokeStyle = 'rgba(160,100,60,0.6)'; ctx.lineWidth = 3;
      for (var wv = 0; wv < 8; wv++) {
        var wx = (wv * 230 + t * 60) % (VW + 100) - 50;
        ctx.beginPath(); ctx.moveTo(wx, 850); ctx.quadraticCurveTo(wx + 30, 842, wx + 60, 850); ctx.stroke();
      }
      // the great swirl lollipop
      ctx.fillStyle = '#ffffff'; ctx.fillRect(296, 380, 18, 460);
      ctx.save(); ctx.translate(305, 330); ctx.rotate(t * 1.4);
      for (var ring = 0; ring < 6; ring++) {
        ctx.fillStyle = ring % 2 ? '#ffffff' : '#ff3a7a';
        ctx.beginPath(); ctx.arc(0, 0, 120 - ring * 20, ring * 0.6, ring * 0.6 + TAU * 0.98); ctx.lineTo(0, 0); ctx.fill();
      }
      ctx.restore();
      // a jelly block, a racer bouncing off it
      var hop = (t * 0.9) % 1;
      var squash = hop < 0.12 ? Math.sin(hop / 0.12 * Math.PI) : 0;
      ctx.save(); ctx.translate(1180, 780);
      ctx.scale(1 + squash * 0.18, 1 - squash * 0.22);
      ctx.fillStyle = 'rgba(232,58,90,0.85)'; roundRect(ctx, -130, -120, 260, 120, 22); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,0.35)'; roundRect(ctx, -110, -110, 120, 26, 12); ctx.fill();
      ctx.restore();
      var y = 780 - 120 * (1 - squash * 0.22) - Math.sin(hop * Math.PI) * 300;
      racer(ctx, 1180, y, 1.1, t, 0, hop > 0.12, 1);
      // sprinkles raining
      var colours = ['#ff3a7a', '#3ab0ff', '#ffe03a', '#7aff5a', '#ffffff'];
      d.drops.forEach(function (s) {
        var yy = (s[1] + t * 220) % VH;
        ctx.save(); ctx.translate(s[0] + Math.sin(t + s[2]) * 10, yy); ctx.rotate(s[2] + t * 3);
        ctx.fillStyle = colours[s[3]]; roundRect(ctx, -7, -2.5, 14, 5, 2.5); ctx.fill();
        ctx.restore();
      });
    },
    title: function (ctx, t, d, run) {
      // the name in bubbly candy letters, each one bouncing in
      var name = (run.info.name || 'Candy Clouds').toUpperCase();
      ctx.save();
      ctx.translate(800, 240);
      ctx.globalAlpha = run.alpha * seg(t, 1.0, 1.3);
      ctx.font = 'bold 30px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.lineWidth = 8; ctx.strokeStyle = '#ffffff'; ctx.strokeText('SKY SPRINT', 0, -96);
      ctx.fillStyle = '#ff3a7a'; ctx.fillText('SKY SPRINT', 0, -96);
      var size = fitSize(ctx, name, 'bold #px ' + HEAVY, 120, 1000, 0.06);
      ctx.font = 'bold ' + size + 'px ' + HEAVY;
      var widths = name.split('').map(function (ch) { return ctx.measureText(ch).width + size * 0.06; });
      var total = widths.reduce(function (a, b) { return a + b; }, 0);
      var x = -total / 2;
      var fills = ['#ff5aa0', '#7ac8ff', '#ffd84a', '#8ae85a', '#c88aff'];
      name.split('').forEach(function (ch, i) {
        var at = 1.2 + i * 0.07, k = outBack(seg(t, at, at + 0.45), 2.2);
        var cx = x + widths[i] / 2;
        x += widths[i];
        if (k <= 0 || ch === ' ') return;
        var bob = Math.sin(t * 4 + i * 0.7) * 5 * seg(t, at + 0.5, at + 1);
        ctx.save();
        ctx.translate(cx, 20 + bob + (1 - k) * -60);
        ctx.scale(k, k);
        ctx.globalAlpha = run.alpha;
        ctx.lineJoin = 'round';
        ctx.lineWidth = 16; ctx.strokeStyle = '#8a2a5a'; ctx.strokeText(ch, 0, 6);
        ctx.lineWidth = 10; ctx.strokeStyle = '#ffffff'; ctx.strokeText(ch, 0, 0);
        ctx.fillStyle = fills[i % fills.length]; ctx.fillText(ch, 0, 0);
        ctx.fillStyle = 'rgba(255,255,255,0.45)';
        ctx.fillRect(-widths[i] * 0.22, -size * 0.3, widths[i] * 0.16, size * 0.18);
        ctx.restore();
      });
      ctx.restore();
    }
  });

  // ------------------------------------------------ Neon Grid
  Intro.register('ss_neon', {
    name: 'Neon Grid',
    tagline: 'Ride the beat. The floor blinks, the lasers sweep, and the drop is coming.',
    accent: '#3ad8ff',
    cues: [[0.25, 'ss_kick', 0.8], [0.75, 'ss_kick', 0.8], [1.0, 'ss_synth', 0.6], [1.25, 'ss_kick', 0.8],
           [1.75, 'ss_kick', 0.8], [2.0, 'ss_zap', 0.5], [2.25, 'ss_kick', 0.9], [2.6, 'ss_twist_drop', 0.8],
           [3.3, 'ss_kick', 0.9], [3.8, 'ss_kick', 0.9], [4.3, 'ss_kick', 0.9]],
    shakes: [[3.3, 4, 0.3]],
    tagY: 560, tagAt: 3.5,
    setup: function (r) {
      var d = { stars: makeStars(r, 90, 0, 360), city: [] };
      for (var i = 0; i < 34; i++) d.city.push([i * 50 + between(r, -10, 10), between(r, 80, 260), between(r, 36, 60), Math.floor(between(r, 0, 3))]);
      return d;
    },
    draw: function (ctx, t, d) {
      var beat = (t - 0.25) % 0.5, hit = t > 0.25 ? Math.pow(1 - beat / 0.5, 4) : 0;
      if (t > 3.3) hit *= 1.6;
      var sky = ctx.createLinearGradient(0, 0, 0, 520);
      sky.addColorStop(0, '#0a0420'); sky.addColorStop(0.7, '#3a0a4a'); sky.addColorStop(1, '#ff3a8a');
      ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, 520);
      stars(ctx, d.stars, t, 0.8);
      // the striped sun
      var sunY = 430 - 30 * outCubic(seg(t, 0, 2));
      ctx.save();
      ctx.beginPath(); ctx.arc(800, sunY, 210, 0, TAU); ctx.clip();
      var sg = ctx.createLinearGradient(0, sunY - 210, 0, sunY + 210);
      sg.addColorStop(0, '#ffe83a'); sg.addColorStop(0.6, '#ff6a3a'); sg.addColorStop(1, '#ff2a8a');
      ctx.fillStyle = sg; ctx.fillRect(590, sunY - 210, 420, 420);
      ctx.fillStyle = '#3a0a4a';
      for (var b = 0; b < 7; b++) ctx.fillRect(590, sunY + 10 + b * 28 - (t * 20) % 28, 420, 6 + b * 1.6);
      ctx.restore();
      // the city against it
      d.city.forEach(function (c) {
        ctx.fillStyle = '#12061e';
        ctx.fillRect(c[0], 520 - c[1], c[2], c[1]);
        var hue = ['#3ad8ff', '#ff3ad8', '#ffe83a'][c[3]];
        ctx.fillStyle = hue;
        ctx.globalAlpha = 0.5 + 0.5 * hit;
        ctx.fillRect(c[0], 520 - c[1], c[2], 3);
        ctx.globalAlpha = 1;
        for (var wy = 520 - c[1] + 14; wy < 510; wy += 18) {
          if (Math.sin(wy * 1.7 + c[0]) > 0.4) { ctx.fillStyle = 'rgba(255,220,255,0.35)'; ctx.fillRect(c[0] + 8, wy, 6, 6); }
        }
      });
      // the grid running at us
      ctx.fillStyle = '#0a0418'; ctx.fillRect(0, 520, VW, VH - 520);
      additive(ctx, function () {
        ctx.strokeStyle = 'rgba(58,216,255,' + (0.55 + 0.45 * hit) + ')';
        ctx.lineWidth = 2;
        for (var gx = -20; gx <= 20; gx++) {
          ctx.beginPath(); ctx.moveTo(800 + gx * 14, 520); ctx.lineTo(800 + gx * 160, VH); ctx.stroke();
        }
        var scroll = (t * 1.4) % 1;
        for (var gz = 0; gz < 14; gz++) {
          var k = Math.pow((gz + scroll) / 14, 2.2);
          var y = 520 + k * (VH - 520);
          ctx.globalAlpha = Math.min(1, k * 3);
          ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(VW, y); ctx.stroke();
        }
        ctx.globalAlpha = 1;
        // two lasers sweeping the floor
        [0, 1].forEach(function (n) {
          var lx = 800 + Math.sin(t * 2.2 + n * 2.4) * 520;
          ctx.strokeStyle = 'rgba(255,42,74,0.9)'; ctx.lineWidth = 4;
          ctx.beginPath(); ctx.moveTo(lx, 520); ctx.lineTo(lx + (lx - 800) * 0.8, VH); ctx.stroke();
          dot(ctx, '#ff2a4a', lx, 520, 40, 0.8);
        });
      });
      // a racer sprinting along the grid, speed lines behind them
      var rx = lerp(-120, 1720, seg(t, 0.6, 5.4));
      ctx.strokeStyle = 'rgba(58,216,255,0.6)'; ctx.lineWidth = 3;
      for (var sl = 0; sl < 5; sl++) {
        ctx.beginPath(); ctx.moveTo(rx - 40 - sl * 20, 760 - sl * 22); ctx.lineTo(rx - 160 - sl * 30, 760 - sl * 22); ctx.stroke();
      }
      racer(ctx, rx, 830, 1.15, t * 1.4, 0, false);
      // the beat, flashing the screen
      if (hit > 0.05) {
        ctx.fillStyle = 'rgba(255,58,216,' + (0.12 * hit) + ')';
        ctx.fillRect(0, 0, VW, VH);
      }
    },
    title: function (ctx, t, d, run) {
      var name = (run.info.name || 'Neon Grid').toUpperCase();
      ctx.save();
      ctx.translate(800, 230);
      // chrome kicker
      ctx.globalAlpha = run.alpha * seg(t, 0.9, 1.2);
      ctx.font = 'italic bold 34px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      var cg = ctx.createLinearGradient(0, -120, 0, -80);
      cg.addColorStop(0, '#ffffff'); cg.addColorStop(0.5, '#8ac8ff'); cg.addColorStop(0.52, '#3a2a6a'); cg.addColorStop(1, '#ff8ad8');
      ctx.fillStyle = cg; ctx.fillText('SKY SPRINT', 0, -100);
      // the name as neon tube, sputtering on
      var on = K.sputter(t, 1.3, 4) * (t > 2.6 && t < 2.75 ? 0.2 : 1);
      ctx.globalAlpha = run.alpha * (0.15 + 0.85 * on);
      var size = fitSize(ctx, name, 'bold #px ' + HEAVY, 120, 980, 0.04);
      ctx.font = 'bold ' + size + 'px ' + HEAVY;
      ctx.lineJoin = 'round';
      ctx.shadowColor = '#ff3ad8'; ctx.shadowBlur = 40 * on;
      ctx.strokeStyle = '#ff3ad8'; ctx.lineWidth = 10; ctx.strokeText(name, 0, 10);
      ctx.shadowColor = '#3ad8ff'; ctx.shadowBlur = 20 * on;
      ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 3; ctx.strokeText(name, 0, 10);
      ctx.shadowBlur = 0;
      ctx.restore();
    }
  });

  // ------------------------------------------------ Jade Temple
  Intro.register('ss_jade', {
    name: 'Jade Temple',
    tagline: 'Up through the clouds to the temple bell -- and the wind wants you off the bridges.',
    accent: '#5ad8a0',
    cues: [[0.3, 'ss_chime', 0.6], [1.0, 'ss_twist_typhoon', 0.35], [2.1, 'ss_gong', 0.9], [3.4, 'ss_chime', 0.5]],
    shakes: [[2.1, 3, 0.5]],
    tagY: 560, tagAt: 3.4,
    setup: function (r) {
      var d = { petals: [], cranes: [], peaks: [] };
      for (var i = 0; i < 60; i++) d.petals.push([between(r, 0, VW), between(r, 0, VH), between(r, 0, TAU), between(r, 0.6, 1.4)]);
      for (var c = 0; c < 4; c++) d.cranes.push([between(r, 0, 1), between(r, 120, 300), between(r, 0.8, 1.2)]);
      for (var p = 0; p < 4; p++) {
        var row = [];
        for (var k = 0; k < 7; k++) row.push([k * 280 + between(r, -60, 60), between(r, 120, 260) + p * 60]);
        d.peaks.push(row);
      }
      return d;
    },
    draw: function (ctx, t, d) {
      var sky = ctx.createLinearGradient(0, 0, 0, VH);
      sky.addColorStop(0, '#f8d890'); sky.addColorStop(0.45, '#f8b8a0'); sky.addColorStop(1, '#a8e0d0');
      ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
      additive(ctx, function () { dot(ctx, '#fff0c0', 1240, 230, 220, 0.6); });
      ctx.fillStyle = '#fff4d8'; ctx.beginPath(); ctx.arc(1240, 230, 70, 0, TAU); ctx.fill();
      // the ranges, far to near, in wash
      var tones = ['#b8c8c0', '#8aa8a0', '#5a8a80', '#2a5a50'];
      d.peaks.forEach(function (row, depth) {
        ctx.fillStyle = tones[depth];
        var drift = t * (4 + depth * 6);
        row.forEach(function (pk) {
          var x = (pk[0] - drift + VW + 300) % (VW + 300) - 150;
          var top = 360 + pk[1] * 0.6 + depth * 40;
          ctx.beginPath(); ctx.moveTo(x - 220, VH); ctx.quadraticCurveTo(x - 40, top + 40, x, top);
          ctx.quadraticCurveTo(x + 40, top + 40, x + 220, VH); ctx.fill();
        });
        // a band of cloud between each range
        ctx.fillStyle = 'rgba(255,255,255,' + (0.35 + depth * 0.1) + ')';
        for (var c = 0; c < 9; c++) {
          var cx = (c * 210 + t * (10 + depth * 8)) % (VW + 200) - 100;
          ctx.beginPath(); ctx.ellipse(cx, 640 + depth * 60, 160, 34, 0, 0, TAU); ctx.fill();
        }
      });
      // the temple on its peak, the bell in its tower
      ctx.fillStyle = '#1e3a34';
      ctx.beginPath(); ctx.moveTo(560, VH); ctx.lineTo(800, 470); ctx.lineTo(1040, VH); ctx.fill();
      for (var tier = 0; tier < 4; tier++) {
        var w = 220 - tier * 44, y = 470 - tier * 62;
        ctx.fillStyle = '#b8202a'; ctx.fillRect(800 - w / 2 + 16, y - 50, w - 32, 50);
        ctx.fillStyle = '#1a2a24';
        ctx.beginPath(); ctx.moveTo(800 - w / 2 - 30, y - 44); ctx.quadraticCurveTo(800, y - 70, 800 + w / 2 + 30, y - 44);
        ctx.lineTo(800 + w / 2 - 10, y - 62); ctx.lineTo(800 - w / 2 + 10, y - 62); ctx.fill();
        ctx.fillStyle = '#e8b830'; ctx.fillRect(800 - w / 2 + 16, y - 6, w - 32, 6);
      }
      ctx.fillStyle = '#e8b830'; ctx.fillRect(796, 166, 8, 40);
      var ring = seg(t, 2.1, 2.2) * (1 - seg(t, 2.2, 3.4));
      if (ring > 0) {
        ctx.strokeStyle = 'rgba(255,230,160,' + ring + ')'; ctx.lineWidth = 4;
        for (var rr = 0; rr < 3; rr++) {
          ctx.beginPath(); ctx.arc(800, 280, 60 + rr * 50 + (t - 2.1) * 220, 0, TAU); ctx.stroke();
        }
      }
      // the rope bridge between two near peaks, a racer crossing in the wind
      ctx.fillStyle = '#163028';
      ctx.beginPath(); ctx.moveTo(-40, VH); ctx.lineTo(160, 640); ctx.lineTo(330, VH); ctx.fill();
      ctx.beginPath(); ctx.moveTo(1270, VH); ctx.lineTo(1450, 620); ctx.lineTo(1640, VH); ctx.fill();
      var sway = Math.sin(t * 3) * 10 * (0.4 + seg(t, 1.0, 2.0));
      ctx.strokeStyle = '#6a4a2a'; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.moveTo(170, 650); ctx.quadraticCurveTo(800, 760 + sway, 1440, 630); ctx.stroke();
      ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(170, 610); ctx.quadraticCurveTo(800, 716 + sway, 1440, 590); ctx.stroke();
      for (var pl = 0; pl < 30; pl++) {
        var u = (pl + 0.5) / 30, bx = lerp(170, 1440, u);
        var by = (1 - u) * (1 - u) * 650 + 2 * u * (1 - u) * (760 + sway) + u * u * 630;
        ctx.fillStyle = '#8a6a3a'; ctx.fillRect(bx - 18, by - 3, 36, 8);
      }
      var cu = seg(t, 0.3, 5.6);
      var cx2 = lerp(170, 1440, cu), cy2 = (1 - cu) * (1 - cu) * 650 + 2 * cu * (1 - cu) * (760 + sway) + cu * cu * 630;
      racer(ctx, cx2 + Math.sin(t * 2.4) * 6, cy2 - 3, 0.9, t, 0, false);
      // cranes flying
      d.cranes.forEach(function (c, i) {
        var x = ((c[0] * VW + t * 90 * c[2]) % (VW + 200)) - 100, y = c[1] + Math.sin(t * 1.4 + i) * 12;
        var flap = Math.sin(t * 6 + i) * 18;
        ctx.strokeStyle = '#f8f4ec'; ctx.lineWidth = 4;
        ctx.beginPath(); ctx.moveTo(x - 36, y - flap); ctx.quadraticCurveTo(x - 10, y - 8, x, y); ctx.quadraticCurveTo(x + 10, y - 8, x + 36, y - flap); ctx.stroke();
        ctx.fillStyle = '#c8202a'; ctx.fillRect(x + 4, y - 3, 6, 4);
      });
      // petals on the wind
      d.petals.forEach(function (p) {
        var x = (p[0] + t * 120 * p[3]) % (VW + 40) - 20, y = (p[1] + t * 40 + Math.sin(t * 2 + p[2]) * 20) % VH;
        ctx.save(); ctx.translate(x, y); ctx.rotate(p[2] + t * 2);
        ctx.fillStyle = 'rgba(255,184,208,0.9)';
        ctx.beginPath(); ctx.ellipse(0, 0, 8, 4, 0, 0, TAU); ctx.fill();
        ctx.restore();
      });
    },
    title: function (ctx, t, d, run) {
      // a red lacquer board on cords, swinging from the strike of the gong
      var at = 1.4, k = outCubic(seg(t, at, at + 0.6));
      var swing = wobble(t, 2.1, 0.05, 6, 1.6) + Math.sin(t * 1.3) * 0.006;
      ctx.save();
      ctx.translate(800, 40);
      ctx.rotate(swing);
      ctx.globalAlpha = run.alpha * k;
      ctx.strokeStyle = '#3a2a1a'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(-300, 0); ctx.lineTo(-420, 110 + (1 - k) * -80); ctx.moveTo(300, 0); ctx.lineTo(420, 110 + (1 - k) * -80); ctx.stroke();
      ctx.translate(0, 210 - (1 - k) * 80);
      ctx.fillStyle = '#9a1a22'; roundRect(ctx, -530, -100, 1060, 200, 14); ctx.fill();
      ctx.strokeStyle = '#e8b830'; ctx.lineWidth = 6; roundRect(ctx, -510, -82, 1020, 164, 8); ctx.stroke();
      ctx.lineWidth = 2; roundRect(ctx, -496, -68, 992, 136, 6); ctx.stroke();
      ctx.font = 'bold 24px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = '#f8d890'; ctx.fillText('SKY SPRINT', 0, -48);
      titleText(ctx, (run.info.name || 'Jade Temple').toUpperCase(), 0, 16, 900, 96, '#f8d060', '#5a0a10', 8,
                'Georgia, "Times New Roman", serif');
      ctx.restore();
    }
  });

  // a point along a path of keyframes [[t, x, y], ...]
  function along(keys, t) {
    if (t <= keys[0][0]) return [keys[0][1], keys[0][2]];
    for (var i = 1; i < keys.length; i++) {
      if (t <= keys[i][0]) {
        var a = keys[i - 1], b = keys[i], k = (t - a[0]) / (b[0] - a[0]);
        return [lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
      }
    }
    var e = keys[keys.length - 1];
    return [e[1], e[2]];
  }

  // ------------------------------------------------ Pinball Palace
  Intro.register('ss_pinball', {
    name: 'Pinball Palace',
    tagline: 'Plunger, bumpers, flippers, jackpot -- and this time you are the ball.',
    accent: '#ff4ad8',
    cues: [[0.35, 'ss_kick', 0.7], [1.15, 'ss_bumper', 0.6], [1.35, 'ss_bumper', 0.6], [1.55, 'ss_bumper', 0.7],
           [2.2, 'ss_kick', 0.6], [2.25, 'ss_boing', 0.6], [3.3, 'ss_twist_multiball', 0.45]],
    shakes: [[1.55, 3, 0.25], [2.2, 4, 0.3]],
    tagY: 560, tagAt: 3.4,
    setup: function (r) {
      var d = { sparks: [], stars: makeStars(r, 80, 100, 800) };
      for (var i = 0; i < 40; i++) d.sparks.push([between(r, -1, 1), between(r, -1, 1), between(r, 0.5, 1)]);
      return d;
    },
    draw: function (ctx, t, d) {
      var bg = ctx.createLinearGradient(0, 0, 0, VH);
      bg.addColorStop(0, '#0a0620'); bg.addColorStop(0.6, '#2a0a48'); bg.addColorStop(1, '#4a0a5a');
      ctx.fillStyle = bg; ctx.fillRect(0, 0, VW, VH);
      stars(ctx, d.stars, t, 0.7);
      // the playfield: its walls, lanes and lit arrows
      ctx.fillStyle = '#1a0a30'; roundRect(ctx, 380, 100, 1100, 760, 60); ctx.fill();
      ctx.strokeStyle = '#ff4ad8'; ctx.lineWidth = 8; roundRect(ctx, 380, 100, 1100, 760, 60); ctx.stroke();
      ctx.strokeStyle = '#3ad8ff'; ctx.lineWidth = 3; roundRect(ctx, 396, 116, 1068, 728, 50); ctx.stroke();
      ctx.fillStyle = '#2a1050'; ctx.fillRect(1380, 180, 70, 660);
      for (var a = 0; a < 6; a++) {
        var lit = Math.floor(t * 8 - a) % 6 === 0 ? 1 : 0.25;
        ctx.fillStyle = 'rgba(255,220,60,' + lit + ')';
        ctx.beginPath(); ctx.moveTo(1415, 700 - a * 80); ctx.lineTo(1440, 730 - a * 80); ctx.lineTo(1390, 730 - a * 80); ctx.fill();
      }
      // the chasing bulbs round the field
      for (var b = 0; b < 44; b++) {
        var u = b / 44, bx, by;
        if (u < 0.5) { bx = lerp(420, 1440, u * 2); by = 132; } else { bx = lerp(1440, 420, (u - 0.5) * 2); by = 830; }
        var on = (b + Math.floor(t * 10)) % 4 === 0;
        dot(ctx, on ? '#ffe04a' : '#ff4ad8', bx, by, on ? 18 : 9, on ? 0.95 : 0.4);
      }
      // the ball's run: up the plunger lane, round the top, off the bumpers, down to the flipper and back up
      var keys = [[0.35, 1415, 790], [0.75, 1415, 200], [0.95, 1220, 150], [1.15, 1010, 300], [1.35, 790, 230],
                  [1.55, 630, 390], [1.85, 700, 640], [2.2, 760, 770], [2.6, 930, 330], [3.0, 1120, 460],
                  [3.4, 870, 620], [3.8, 990, 760], [4.3, 1180, 250]];
      var bumpers = [[1010, 330, 1.15, '#ff3a5a'], [790, 260, 1.35, '#3ad8ff'], [630, 420, 1.55, '#ffd84a'],
                     [1120, 500, 3.0, '#3aff8a']];
      bumpers.forEach(function (bm, i) {
        var hit = 1 - seg(t, bm[2], bm[2] + 0.35);
        if (t < bm[2]) hit = 0;
        additive(ctx, function () { dot(ctx, bm[3], bm[0], bm[1], 90 + hit * 60, 0.35 + hit * 0.6); });
        ctx.fillStyle = '#f4f4f8'; ctx.beginPath(); ctx.arc(bm[0], bm[1], 52, 0, TAU); ctx.fill();
        ctx.fillStyle = bm[3]; ctx.beginPath(); ctx.arc(bm[0], bm[1], 44 + hit * 6, 0, TAU); ctx.fill();
        ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(bm[0], bm[1], 16, 0, TAU); ctx.fill();
        if (t > bm[2] && t < bm[2] + 0.9) {
          var k = seg(t, bm[2], bm[2] + 0.9);
          ctx.globalAlpha = 1 - k;
          ctx.font = 'bold 34px ' + HEAVY; ctx.textAlign = 'center'; ctx.fillStyle = '#ffffff';
          ctx.fillText('+' + (500 * (i + 1)), bm[0], bm[1] - 70 - k * 60);
          ctx.globalAlpha = 1; ctx.textAlign = 'left';
        }
      });
      // the flippers, kicking up as the ball comes down to them
      var flip = Math.max(seg(t, 2.1, 2.2) * (1 - seg(t, 2.35, 2.6)), seg(t, 3.7, 3.8) * (1 - seg(t, 3.95, 4.2)));
      [[640, 780, 1], [900, 780, -1]].forEach(function (f) {
        ctx.save(); ctx.translate(f[0], f[1]); ctx.rotate(f[2] * (0.45 - flip * 0.9));
        ctx.fillStyle = '#f4f4f8'; roundRect(ctx, f[2] > 0 ? -16 : -180, -16, 196, 32, 16); ctx.fill();
        ctx.fillStyle = '#ff4ad8'; roundRect(ctx, f[2] > 0 ? -8 : -172, -8, 180, 16, 8); ctx.fill();
        ctx.restore();
      });
      // a racer on the inlane, flung up by the left flipper
      var air = seg(t, 2.2, 3.1);
      var rx = air > 0 ? lerp(560, 470, air) : lerp(420, 560, seg(t, 0.3, 2.1));
      var ry = air > 0 ? lerp(790, 260, air) - Math.sin(air * Math.PI) * 120 : 790;
      if (t > 3.1) { rx = lerp(470, 560, seg(t, 3.1, 5)); ry = 260; }
      if (t > 3.1) { ctx.fillStyle = '#3ad8ff'; ctx.fillRect(400, 262, 220, 14); }
      racer(ctx, rx, ry, 0.9, t, 0, air > 0 && air < 1);
      // the ball, chrome, with a trail
      var p = along(keys, t);
      for (var tr = 1; tr < 6; tr++) {
        var q = along(keys, t - tr * 0.025);
        dot(ctx, '#bfe8ff', q[0], q[1], 26 - tr * 3, 0.35 - tr * 0.05);
      }
      var g = ctx.createRadialGradient(p[0] - 8, p[1] - 8, 2, p[0], p[1], 24);
      g.addColorStop(0, '#ffffff'); g.addColorStop(0.5, '#c8d0e0'); g.addColorStop(1, '#5a6070');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p[0], p[1], 22, 0, TAU); ctx.fill();
      // multiball: two more balls launched at the end
      if (t > 3.3) {
        [[0, -1], [1, 1]].forEach(function (mb, i) {
          var k = seg(t, 3.3 + i * 0.25, 4.4 + i * 0.25);
          var mx = 1415 - k * (260 + i * 180), my = 790 - Math.sin(k * Math.PI * 0.9) * 560;
          ctx.fillStyle = '#e8ecf4'; ctx.beginPath(); ctx.arc(mx, my, 20, 0, TAU); ctx.fill();
        });
      }
      additive(ctx, function () {
        d.sparks.forEach(function (s) {
          [1.15, 1.35, 1.55].forEach(function (hitAt, h) {
            var age = t - hitAt;
            if (age < 0 || age > 0.5) return;
            var c = bumpers[h];
            ctx.fillStyle = 'rgba(255,240,180,' + (1 - age * 2) + ')';
            ctx.fillRect(c[0] + s[0] * 160 * age * s[2], c[1] + s[1] * 160 * age * s[2], 4, 4);
          });
        });
      });
    },
    title: function (ctx, t, d, run) {
      // the backglass: a black panel, its bulbs chasing, the name in neon flickering on
      var at = 1.5, k = outBack(seg(t, at, at + 0.4), 1.4);
      ctx.save();
      ctx.translate(800, 250);
      ctx.scale(k, k);
      ctx.globalAlpha = run.alpha * Math.min(1, k + 0.001);
      ctx.fillStyle = '#0a0418'; roundRect(ctx, -560, -125, 1120, 250, 22); ctx.fill();
      ctx.strokeStyle = '#ffd84a'; ctx.lineWidth = 6; roundRect(ctx, -560, -125, 1120, 250, 22); ctx.stroke();
      for (var b = 0; b < 30; b++) {
        var u = b / 30, x, y;
        if (u < 0.5) { x = lerp(-530, 530, u * 2); y = -108; } else { x = lerp(530, -530, (u - 0.5) * 2); y = 108; }
        var on = (b + Math.floor(t * 12)) % 3 === 0;
        dot(ctx, on ? '#fff07a' : '#ff4ad8', x, y, on ? 16 : 8, on ? 1 : 0.5);
      }
      var flick = t < at + 0.5 ? (Math.sin(t * 90) > 0 ? 1 : 0.25) : 1;
      ctx.font = 'bold 24px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = '#3ad8ff'; ctx.fillText('SKY SPRINT', 0, -66);
      ctx.globalAlpha = run.alpha * flick;
      additive(ctx, function () {
        titleText(ctx, (run.info.name || 'Pinball Palace').toUpperCase(), 0, 16, 960, 100, '#ff4ad8', '#ff4ad8', 16);
      });
      titleText(ctx, (run.info.name || 'Pinball Palace').toUpperCase(), 0, 16, 960, 100, '#ffe0f8', '#ff1ab8', 4);
      ctx.restore();
    }
  });

  // ------------------------------------------------ Clockwork Tower
  function gearShape(ctx, x, y, r, teeth, ang, colour, hub) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
    ctx.fillStyle = colour;
    ctx.beginPath();
    for (var i = 0; i < teeth * 2; i++) {
      var a0 = i * Math.PI / teeth, rr = i % 2 ? r : r * 1.14;
      ctx.lineTo(Math.cos(a0) * rr, Math.sin(a0) * rr);
      ctx.lineTo(Math.cos(a0 + Math.PI / teeth) * rr, Math.sin(a0 + Math.PI / teeth) * rr);
    }
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = hub;
    ctx.beginPath(); ctx.arc(0, 0, r * 0.72, 0, TAU); ctx.fill();
    ctx.fillStyle = colour;
    for (var s = 0; s < 5; s++) {
      ctx.save(); ctx.rotate(s * TAU / 5); ctx.fillRect(-r * 0.08, 0, r * 0.16, r * 0.72); ctx.restore();
    }
    ctx.beginPath(); ctx.arc(0, 0, r * 0.2, 0, TAU); ctx.fill();
    ctx.restore();
  }
  Intro.register('ss_clockwork', {
    name: 'Clockwork Tower',
    tagline: 'Ride the gears, duck the pendulums, beat the bell -- it is nearly midnight.',
    accent: '#e8b830',
    cues: [[0.5, 'ss_clank', 0.35], [1.0, 'ss_clank', 0.35], [1.5, 'ss_clank', 0.4], [2.0, 'ss_clank', 0.4],
           [2.5, 'ss_clank', 0.45], [3.0, 'ss_clank', 0.5], [3.4, 'ss_gong', 0.9], [4.1, 'ss_gong', 0.7]],
    shakes: [[3.4, 4, 0.5]],
    tagY: 600, tagAt: 3.6,
    setup: function (r) {
      var d = { dust: [] };
      for (var i = 0; i < 50; i++) d.dust.push([between(r, 0, VW), between(r, 0, VH), between(r, 0, TAU), between(r, 0.4, 1)]);
      return d;
    },
    draw: function (ctx, t, d) {
      var bg = ctx.createLinearGradient(0, 0, 0, VH);
      bg.addColorStop(0, '#1a1210'); bg.addColorStop(1, '#3a2614');
      ctx.fillStyle = bg; ctx.fillRect(0, 0, VW, VH);
      // the great clock face, its hands closing on midnight
      var cx = 800, cy = 420;
      additive(ctx, function () { dot(ctx, '#ffd88a', cx, cy, 460, 0.35); });
      ctx.fillStyle = '#f4ecd8'; ctx.beginPath(); ctx.arc(cx, cy, 300, 0, TAU); ctx.fill();
      ctx.strokeStyle = '#c8a040'; ctx.lineWidth = 18; ctx.beginPath(); ctx.arc(cx, cy, 300, 0, TAU); ctx.stroke();
      ctx.fillStyle = '#2a2a2e';
      for (var h = 0; h < 60; h++) {
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(h * TAU / 60);
        if (h % 5 === 0) ctx.fillRect(-5, -282, 10, 34); else ctx.fillRect(-1.5, -282, 3, 14);
        ctx.restore();
      }
      var tick = Math.floor(t * 2) / 2 + seg(t % 0.5, 0, 0.08) * 0.5;
      var minute = -TAU * (1 - seg(tick, 0, 3.4)) * 0.18, hour = minute / 12 - 0.02;
      [[hour, 170, 16], [minute, 250, 9]].forEach(function (hd) {
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(hd[0]);
        ctx.fillStyle = '#1a1a1e'; ctx.fillRect(-hd[2] / 2, -hd[1], hd[2], hd[1] + 30);
        ctx.restore();
      });
      ctx.fillStyle = '#c8a040'; ctx.beginPath(); ctx.arc(cx, cy, 20, 0, TAU); ctx.fill();
      var ring = t > 3.4 ? 1 - seg(t, 3.4, 4.8) : 0;
      if (ring > 0) {
        ctx.strokeStyle = 'rgba(255,220,140,' + ring + ')'; ctx.lineWidth = 5;
        for (var rr = 0; rr < 3; rr++) { ctx.beginPath(); ctx.arc(cx, cy, 320 + rr * 60 + (t - 3.4) * 260, 0, TAU); ctx.stroke(); }
      }
      // the gears round it, meshing
      var spin = t * 0.9;
      gearShape(ctx, 170, 720, 210, 16, spin, '#8a6a2a', '#2a1a10');
      gearShape(ctx, 470, 860, 120, 10, -spin * 1.75 + 0.15, '#a8823a', '#3a2614');
      gearShape(ctx, 1450, 690, 240, 18, -spin * 0.85, '#7a5a22', '#2a1a10');
      gearShape(ctx, 1170, 860, 110, 9, spin * 1.9, '#c8a040', '#3a2614');
      gearShape(ctx, 120, 170, 130, 11, -spin * 1.3, '#6a4a1a', '#1a1210');
      // the pendulum swinging across in front
      var sw = Math.sin(t * 2.2) * 0.62;
      ctx.save(); ctx.translate(800, -20); ctx.rotate(sw);
      ctx.fillStyle = '#c8a040'; ctx.fillRect(-7, 0, 14, 640);
      var bob = ctx.createRadialGradient(-20, 650, 10, 0, 660, 90);
      bob.addColorStop(0, '#fff0b0'); bob.addColorStop(0.5, '#c8a040'); bob.addColorStop(1, '#6a4a1a');
      ctx.fillStyle = bob; ctx.beginPath(); ctx.arc(0, 660, 86, 0, TAU); ctx.fill();
      ctx.restore();
      // a racer leaping from the big gear's rim to the next
      var hop = seg(t, 1.2, 2.0);
      var gx = hop > 0 ? lerp(330, 1270, hop) : lerp(60, 330, seg(t, 0.2, 1.2));
      var gy = hop > 0 ? lerp(520, 470, hop) - Math.sin(hop * Math.PI) * 260 : 520;
      if (t > 2.0) { gx = lerp(1270, 1650, seg(t, 2.0, 4.5)); gy = 470; }
      ctx.fillStyle = '#5a4020'; ctx.fillRect(0, 520, 340, 18); ctx.fillRect(1260, 470, 340, 18);
      racer(ctx, gx, gy, 0.95, t, 0, hop > 0 && hop < 1);
      // dust in the light
      d.dust.forEach(function (p) {
        var x = (p[0] + t * 12 * p[3]) % VW, y = (p[1] + Math.sin(t + p[2]) * 20) % VH;
        ctx.fillStyle = 'rgba(255,230,170,' + (0.25 * p[3]) + ')'; ctx.fillRect(x, y, 3, 3);
      });
    },
    title: function (ctx, t, d, run) {
      // an engraved brass plate, screwed on, jolting with every tick; little gears turning at its ends
      var at = 1.5, k = outCubic(seg(t, at, at + 0.5));
      var jolt = t > at + 0.5 ? (seg(t % 0.5, 0, 0.06) < 1 ? 2 : 0) : 0;
      ctx.save();
      ctx.translate(800, 200 + jolt);
      ctx.globalAlpha = run.alpha * k;
      var plate = ctx.createLinearGradient(0, -110, 0, 110);
      plate.addColorStop(0, '#f0d27a'); plate.addColorStop(0.5, '#c8a040'); plate.addColorStop(1, '#8a6a22');
      ctx.fillStyle = plate; roundRect(ctx, -520, -100, 1040, 200, 18); ctx.fill();
      ctx.strokeStyle = '#5a4012'; ctx.lineWidth = 4; roundRect(ctx, -500, -82, 1000, 164, 10); ctx.stroke();
      [[-485, -68], [485, -68], [-485, 68], [485, 68]].forEach(function (s) {
        ctx.fillStyle = '#8a6a22'; ctx.beginPath(); ctx.arc(s[0], s[1], 9, 0, TAU); ctx.fill();
        ctx.strokeStyle = '#3a2a0a'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(s[0] - 6, s[1]); ctx.lineTo(s[0] + 6, s[1]); ctx.stroke();
      });
      gearShape(ctx, -560, 0, 54, 9, t * 2, '#a8823a', '#5a4012');
      gearShape(ctx, 560, 0, 54, 9, -t * 2, '#a8823a', '#5a4012');
      ctx.font = 'bold 22px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = '#5a4012'; ctx.fillText('SKY SPRINT', 0, -54);
      titleText(ctx, (run.info.name || 'Clockwork Tower').toUpperCase(), 0, 18, 900, 92, '#2a1a08', null, 0,
                'Georgia, "Times New Roman", serif');
      ctx.globalAlpha = run.alpha * k * 0.5;
      titleText(ctx, (run.info.name || 'Clockwork Tower').toUpperCase(), 0, 16, 900, 92, '#fff0c0', null, 0,
                'Georgia, "Times New Roman", serif');
      ctx.restore();
    }
  });

  // ------------------------------------------------ Balloon Fiesta
  function balloon(ctx, x, y, s, c1, c2, burn, sway) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(sway || 0); ctx.scale(s, s);
    ctx.strokeStyle = '#4a3020'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(-50, 60); ctx.lineTo(-22, 150); ctx.moveTo(50, 60); ctx.lineTo(22, 150); ctx.stroke();
    ctx.save();
    ctx.beginPath(); ctx.moveTo(0, -150); ctx.bezierCurveTo(130, -150, 120, 30, 30, 80); ctx.lineTo(-30, 80);
    ctx.bezierCurveTo(-120, 30, -130, -150, 0, -150); ctx.clip();
    // gores of the two colours, painted widest first so each narrower one shows
    for (var st = 4; st >= 0; st--) {
      ctx.fillStyle = st % 2 ? c1 : c2;
      ctx.beginPath(); ctx.ellipse(0, -40, st * 30 + 15, 130, 0, 0, TAU); ctx.fill();
    }
    ctx.restore();
    ctx.fillStyle = '#8a5a2a'; ctx.fillRect(-22, 150, 44, 30);
    ctx.fillStyle = '#5a3a1a'; ctx.fillRect(-24, 148, 48, 6);
    if (burn > 0) {
      additive(ctx, function () {
        dot(ctx, '#ffb84a', 0, 110, 60 * burn, 0.9);
        ctx.fillStyle = 'rgba(255,240,170,' + burn + ')';
        ctx.beginPath(); ctx.moveTo(-10, 140); ctx.quadraticCurveTo(0, 90 - burn * 30, 10, 140); ctx.fill();
      });
    }
    ctx.restore();
  }
  Intro.register('ss_balloons', {
    name: 'Balloon Fiesta',
    tagline: 'Basket to basket over the canyon at sunrise -- ride the burners up.',
    accent: '#ffb84a',
    cues: [[0.5, 'ss_whoosh', 0.6], [1.3, 'ss_lift', 0.6], [2.2, 'ss_whoosh', 0.7], [3.0, 'ss_boing', 0.5],
           [3.4, 'ss_twist_full_burn', 0.35]],
    shakes: [],
    tagY: 600, tagAt: 3.4,
    setup: function (r) {
      var d = { balloons: [], mesas: [] };
      var cols = [['#e8302a', '#ffd84a'], ['#2a8ae8', '#f4f0e8'], ['#3ac85a', '#ffd84a'], ['#ff5ab8', '#ffffff'],
                  ['#8a3ae8', '#ffb84a'], ['#ff7a1a', '#2a2a6a'], ['#3ad8d8', '#e8302a']];
      for (var i = 0; i < 7; i++) {
        d.balloons.push([between(r, 80, 1520), between(r, 0, 1), between(r, 0.35, 0.8), cols[i], between(r, 0, TAU)]);
      }
      for (var m = 0; m < 3; m++) {
        var row = [];
        for (var k = 0; k < 6; k++) row.push([k * 320 + between(r, -60, 60), between(r, 60, 180), between(r, 140, 260)]);
        d.mesas.push(row);
      }
      return d;
    },
    draw: function (ctx, t, d) {
      var sky = ctx.createLinearGradient(0, 0, 0, VH);
      sky.addColorStop(0, '#5a6ad0'); sky.addColorStop(0.45, '#ff9a7a'); sky.addColorStop(0.75, '#ffd08a'); sky.addColorStop(1, '#ffb05a');
      ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
      var sunY = lerp(760, 600, seg(t, 0, 5));
      additive(ctx, function () { dot(ctx, '#fff0b0', 800, sunY, 360, 0.7); });
      ctx.fillStyle = '#fff4d0'; ctx.beginPath(); ctx.arc(800, sunY, 90, 0, TAU); ctx.fill();
      // the mesas, far to near
      ['#c8705a', '#a8503a', '#7a3424'].forEach(function (tone, depth) {
        ctx.fillStyle = tone;
        d.mesas[depth].forEach(function (m) {
          var x = (m[0] - t * (5 + depth * 6) + VW + 320) % (VW + 320) - 160;
          var top = 620 + depth * 50 - m[1];
          ctx.beginPath(); ctx.moveTo(x - m[2] / 2 - 40, VH); ctx.lineTo(x - m[2] / 2, top); ctx.lineTo(x + m[2] / 2, top);
          ctx.lineTo(x + m[2] / 2 + 40, VH); ctx.fill();
          ctx.fillStyle = 'rgba(255,200,150,0.25)'; ctx.fillRect(x - m[2] / 2, top, m[2], 8); ctx.fillStyle = tone;
        });
      });
      ctx.fillStyle = 'rgba(255,230,200,0.5)';
      ctx.beginPath(); ctx.moveTo(500, VH); ctx.quadraticCurveTo(820, 780, 1100, VH); ctx.fill();
      // balloons rising all over the sky, burners flaring
      d.balloons.forEach(function (b, i) {
        var y = VH + 200 - ((t * 60 * b[2] + b[1] * 900) % 1300);
        var burn = Math.max(0, Math.sin(t * 2 + b[4]) - 0.6) * 2.5;
        balloon(ctx, b[0] + Math.sin(t * 0.7 + b[4]) * 20, y, b[2], b[3][0], b[3][1], burn, Math.sin(t + b[4]) * 0.05);
      });
      // the big one rising into frame, a racer in its basket; a second basket to jump to
      var by = lerp(1050, 560, outCubic(seg(t, 0.2, 2.0))), burn2 = Math.max(seg(t, 0.4, 0.6) * (1 - seg(t, 1.2, 1.6)),
        seg(t, 2.1, 2.3) * (1 - seg(t, 2.8, 3.2)));
      balloon(ctx, 420, by - 320, 1.6, '#e8302a', '#ffd84a', burn2, Math.sin(t * 1.2) * 0.03);
      var by2 = lerp(1100, 460, outCubic(seg(t, 0.6, 2.4)));
      balloon(ctx, 1200, by2 - 320, 1.5, '#2a8ae8', '#f4f0e8', seg(t, 2.6, 2.8) * (1 - seg(t, 3.4, 3.8)), Math.sin(t * 1.1 + 1) * 0.03);
      var jump = seg(t, 2.6, 3.4);
      var rx = jump > 0 ? lerp(420, 1200, jump) : 420, ry = jump > 0 ? lerp(by - 40, by2 - 52, jump) - Math.sin(jump * Math.PI) * 220 : by - 40;
      if (t > 3.4) { rx = 1200; ry = by2 - 52; }
      racer(ctx, rx, ry, 0.9, t, 0, jump > 0 && jump < 1);
    },
    title: function (ctx, t, d, run) {
      // a long pennant banner hanging between two balloons' ropes, rippling
      var at = 1.6, k = outCubic(seg(t, at, at + 0.7));
      ctx.save();
      ctx.translate(800, 240 + (1 - k) * -260);
      ctx.globalAlpha = run.alpha * k;
      ctx.strokeStyle = '#4a3020'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(-560, -160); ctx.lineTo(-520, -90); ctx.moveTo(560, -160); ctx.lineTo(520, -90); ctx.stroke();
      ctx.beginPath();
      for (var i = 0; i <= 40; i++) {
        var u = i / 40, x = lerp(-520, 520, u), y = -90 + Math.sin(u * 6 + t * 3) * 8;
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      for (var j = 40; j >= 0; j--) {
        var u2 = j / 40, x2 = lerp(-520, 520, u2), y2 = 100 + Math.sin(u2 * 6 + t * 3 + 0.6) * 8;
        ctx.lineTo(x2, y2);
      }
      ctx.closePath();
      ctx.fillStyle = '#fff4e0'; ctx.fill();
      ctx.strokeStyle = '#e8302a'; ctx.lineWidth = 10; ctx.stroke();
      for (var s = 0; s < 12; s++) {
        ctx.fillStyle = ['#e8302a', '#ffd84a', '#2a8ae8', '#3ac85a'][s % 4];
        ctx.beginPath(); var px = -500 + s * 90;
        ctx.moveTo(px, 104); ctx.lineTo(px + 40, 104); ctx.lineTo(px + 20, 140 + Math.sin(t * 4 + s) * 4); ctx.fill();
      }
      ctx.font = 'bold 24px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = '#e8302a'; ctx.fillText('SKY SPRINT', 0, -56);
      titleText(ctx, (run.info.name || 'Balloon Fiesta').toUpperCase(), 0, 20, 920, 96, '#2a5ad8', '#ffffff', 10);
      ctx.restore();
    }
  });

  // ------------------------------------------------ Luna-7
  Intro.register('ss_moonbase', {
    name: 'Luna-7',
    tagline: 'Low gravity, lasers and a rocket waiting at the end -- float the craters.',
    accent: '#8ad8ff',
    cues: [[0.4, 'ss_synth', 0.5], [1.4, 'ss_zap', 0.35], [1.6, 'ss_zap', 0.35], [1.8, 'ss_zap', 0.35],
           [2.4, 'ss_twist_gravity_off', 0.4], [3.7, 'ss_rocket', 0.8]],
    shakes: [[3.7, 5, 0.9]],
    tagY: 600, tagAt: 3.4,
    setup: function (r) {
      var d = { stars: makeStars(r, 220, 0, VH), craters: [], smoke: [] };
      for (var i = 0; i < 9; i++) d.craters.push([between(r, 0, VW), between(r, 720, 860), between(r, 40, 120)]);
      for (var s = 0; s < 40; s++) d.smoke.push([between(r, -1, 1), between(r, 0, 1), between(r, 30, 70)]);
      return d;
    },
    draw: function (ctx, t, d) {
      ctx.fillStyle = '#02040a'; ctx.fillRect(0, 0, VW, VH);
      stars(ctx, d.stars, t, 1);
      // the Earth rising over the lunar horizon
      var ey = lerp(780, 380, outCubic(seg(t, 0, 3.2)));
      additive(ctx, function () { dot(ctx, '#4a9aff', 1180, ey, 330, 0.4); });
      ctx.fillStyle = '#1a5ab8'; ctx.beginPath(); ctx.arc(1180, ey, 200, 0, TAU); ctx.fill();
      ctx.save(); ctx.beginPath(); ctx.arc(1180, ey, 200, 0, TAU); ctx.clip();
      ctx.fillStyle = '#3a9a4a';
      [[-60, -40, 90, 60], [70, 40, 70, 90], [-20, 110, 110, 40]].forEach(function (c) {
        ctx.beginPath(); ctx.ellipse(1180 + c[0] + t * 6, ey + c[1], c[2], c[3], 0.4, 0, TAU); ctx.fill();
      });
      ctx.fillStyle = 'rgba(255,255,255,0.75)';
      for (var cl = 0; cl < 6; cl++) {
        ctx.beginPath(); ctx.ellipse(1180 - 160 + cl * 70 + t * 12, ey - 120 + cl * 45, 90, 16, 0.2, 0, TAU); ctx.fill();
      }
      ctx.fillStyle = 'rgba(0,0,0,0.45)'; ctx.beginPath(); ctx.arc(1260, ey + 40, 210, 0, TAU); ctx.fill();
      ctx.restore();
      // the regolith, its craters, the habitat dome and the antenna
      ctx.fillStyle = '#8a8e96'; ctx.beginPath(); ctx.moveTo(0, 700); ctx.quadraticCurveTo(800, 650, VW, 710); ctx.lineTo(VW, VH); ctx.lineTo(0, VH); ctx.fill();
      d.craters.forEach(function (c) {
        ctx.fillStyle = '#6a6e76'; ctx.beginPath(); ctx.ellipse(c[0], c[1], c[2], c[2] * 0.25, 0, 0, TAU); ctx.fill();
        ctx.fillStyle = '#a8acb4'; ctx.beginPath(); ctx.ellipse(c[0], c[1] - c[2] * 0.05, c[2] * 0.8, c[2] * 0.16, 0, 0, Math.PI); ctx.fill();
      });
      ctx.fillStyle = '#d8dce4'; ctx.beginPath(); ctx.arc(260, 690, 120, Math.PI, 0); ctx.fill();
      ctx.strokeStyle = '#8a8e96'; ctx.lineWidth = 3;
      for (var dl = 1; dl < 4; dl++) { ctx.beginPath(); ctx.arc(260, 690, 120, Math.PI + dl * 0.785, Math.PI + dl * 0.785 + 0.01); ctx.lineTo(260, 690); ctx.stroke(); }
      dot(ctx, '#8ad8ff', 260, 640, 30, 0.6 + 0.3 * Math.sin(t * 3));
      // the rocket on its pad, the countdown, lift-off
      var lift = seg(t, 3.7, 6.0), ry = 640 - lift * lift * 900;
      ctx.fillStyle = '#4a4e56'; ctx.fillRect(1460, 650, 140, 30);
      if (t > 3.5) {
        additive(ctx, function () {
          d.smoke.forEach(function (s) {
            var age = (t - 3.5 + s[1] * 0.6) % 1.4;
            dot(ctx, '#ffb84a', 1530 + s[0] * 60 * age, ry + 80 + age * 120, s[2] * (0.5 + age), 0.6 * (1 - age / 1.4));
          });
        });
        d.smoke.forEach(function (s) {
          var age = (t - 3.5 + s[1]) % 2;
          ctx.fillStyle = 'rgba(200,204,212,' + (0.5 * (1 - age / 2)) + ')';
          ctx.beginPath(); ctx.arc(1530 + s[0] * 200 * age, 660 - age * 20, s[2] * (0.6 + age * 0.8), 0, TAU); ctx.fill();
        });
      }
      ctx.save(); ctx.translate(1530, ry);
      ctx.fillStyle = '#f4f4f8'; ctx.fillRect(-26, -180, 52, 200);
      ctx.fillStyle = '#e8302a'; ctx.beginPath(); ctx.moveTo(-26, -180); ctx.lineTo(0, -250); ctx.lineTo(26, -180); ctx.fill();
      ctx.beginPath(); ctx.moveTo(-26, 20); ctx.lineTo(-56, 50); ctx.lineTo(-26, -20); ctx.fill();
      ctx.beginPath(); ctx.moveTo(26, 20); ctx.lineTo(56, 50); ctx.lineTo(26, -20); ctx.fill();
      ctx.fillStyle = '#3ad8ff'; ctx.beginPath(); ctx.arc(0, -120, 13, 0, TAU); ctx.fill();
      ctx.restore();
      if (t < 3.7) {
        var n = Math.max(0, 3 - Math.floor((t - 0.7)));
        ctx.font = 'bold 40px ' + HEAVY; ctx.textAlign = 'center'; ctx.fillStyle = '#8ad8ff';
        ctx.fillText('T-' + n, 1400, 560); ctx.textAlign = 'left';
      }
      // a racer bounding across in long, slow, low-gravity arcs
      var bound = (t * 0.55) % 1, base = lerp(80, 1300, seg(t, 0, 6));
      racer(ctx, base, 700 - Math.sin(bound * Math.PI) * 260, 0.85, t * 0.4, 0, true);
      // a laser fence sweeping across the foreground
      var lz = 740 + Math.sin(t * 2.4) * 30;
      additive(ctx, function () {
        ctx.strokeStyle = 'rgba(255,60,90,0.9)'; ctx.lineWidth = 4;
        ctx.beginPath(); ctx.moveTo(0, lz); ctx.lineTo(VW, lz - 40); ctx.stroke();
        dot(ctx, '#ff3a5a', 0, lz, 40, 0.8); dot(ctx, '#ff3a5a', VW, lz - 40, 40, 0.8);
      });
    },
    title: function (ctx, t, d, run) {
      // a mission HUD: brackets, scanlines, the name typed in letter by letter
      var at = 1.3, k = seg(t, at, at + 0.3);
      var name = (run.info.name || 'Luna-7').toUpperCase();
      var shown = name.slice(0, Math.floor(seg(t, at + 0.1, at + 0.9) * name.length + 0.999));
      ctx.save();
      ctx.translate(800, 230);
      ctx.globalAlpha = run.alpha * k;
      ctx.fillStyle = 'rgba(10,40,70,0.55)'; ctx.fillRect(-520, -110, 1040, 220);
      ctx.strokeStyle = '#8ad8ff'; ctx.lineWidth = 5;
      [[-520, -110, 1, 1], [520, -110, -1, 1], [-520, 110, 1, -1], [520, 110, -1, -1]].forEach(function (c) {
        ctx.beginPath(); ctx.moveTo(c[0] + c[2] * 60, c[1]); ctx.lineTo(c[0], c[1]); ctx.lineTo(c[0], c[1] + c[3] * 60); ctx.stroke();
      });
      ctx.fillStyle = 'rgba(138,216,255,0.08)';
      for (var s = -110; s < 110; s += 6) ctx.fillRect(-520, s, 1040, 2);
      ctx.font = 'bold 22px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = '#8ad8ff'; ctx.fillText('SKY SPRINT  //  MISSION', 0, -66);
      var size = titleText(ctx, shown, 0, 14, 900, 104, '#e8f8ff', '#0a3a6a', 8);
      if (Math.floor(t * 3) % 2 === 0 && shown.length < name.length + 1) {
        ctx.font = 'bold ' + size + 'px ' + HEAVY;
        var w = ctx.measureText(shown).width;
        ctx.fillStyle = '#8ad8ff'; ctx.fillRect(w / 2 + 10, 14 - size * 0.35, size * 0.4, size * 0.7);
      }
      ctx.font = 'bold 20px ' + HEAVY; ctx.fillStyle = '#ffd84a';
      ctx.fillText('LOW GRAVITY   O2 NOMINAL   LASERS ARMED', 0, 80);
      ctx.restore();
    }
  });

  // ------------------------------------------------ Sun Temple
  Intro.register('ss_suntemple', {
    name: 'Sun Temple',
    tagline: 'Crushers, boulders and serpents breathing fire -- climb to the sun altar.',
    accent: '#e8b830',
    cues: [[0.3, 'ss_chime', 0.4], [1.8, 'ss_squash', 0.9], [2.5, 'ss_thwack', 0.6], [3.3, 'ss_gong', 0.7],
           [4.6, 'ss_twist_eclipse', 0.3]],
    shakes: [[1.8, 7, 0.45]],
    tagY: 600, tagAt: 3.4,
    setup: function (r) {
      var d = { canopy: [], parrots: [], dust: [] };
      for (var i = 0; i < 30; i++) d.canopy.push([between(r, -60, VW + 60), between(r, 0, 1), between(r, 60, 140)]);
      for (var p = 0; p < 4; p++) d.parrots.push([between(r, 0, 1), between(r, 160, 360), between(r, 0.8, 1.3)]);
      for (var s = 0; s < 40; s++) d.dust.push([between(r, -1, 1), between(r, 0, 1), between(r, 10, 26)]);
      return d;
    },
    draw: function (ctx, t, d) {
      var sky = ctx.createLinearGradient(0, 0, 0, VH);
      sky.addColorStop(0, '#2a7ae8'); sky.addColorStop(0.7, '#a8d8ff'); sky.addColorStop(1, '#e8f8ff');
      ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
      // the sun, its rays turning, the moon creeping over it at the end
      var sy = 300;
      additive(ctx, function () { dot(ctx, '#fff0a0', 800, sy, 420, 0.75); });
      ctx.save(); ctx.translate(800, sy); ctx.rotate(t * 0.15);
      for (var ray = 0; ray < 16; ray++) {
        ctx.rotate(TAU / 16);
        ctx.fillStyle = ray % 2 ? '#ffd86a' : '#ffb84a';
        ctx.beginPath(); ctx.moveTo(-26, -150); ctx.lineTo(0, -260 - (ray % 2) * 40); ctx.lineTo(26, -150); ctx.fill();
      }
      ctx.restore();
      ctx.fillStyle = '#ffe07a'; ctx.beginPath(); ctx.arc(800, sy, 140, 0, TAU); ctx.fill();
      ctx.fillStyle = '#e8a830';
      ctx.fillRect(760, sy - 40, 22, 14); ctx.fillRect(818, sy - 40, 22, 14); ctx.fillRect(770, sy + 30, 60, 12);
      ctx.fillStyle = '#c8321e'; ctx.beginPath(); ctx.moveTo(790, sy + 42); ctx.lineTo(810, sy + 42); ctx.lineTo(800, sy + 80); ctx.fill();
      var ecl = seg(t, 4.4, 6.5);
      if (ecl > 0) { ctx.fillStyle = 'rgba(20,16,30,0.92)'; ctx.beginPath(); ctx.arc(800 + 300 - ecl * 300, sy - 20 + ecl * 20, 142, 0, TAU); ctx.fill(); }
      // the jungle canopy rolling away below
      d.canopy.forEach(function (c, i) {
        ctx.fillStyle = ['#2e7a32', '#3a8a3a', '#2a6a2e', '#4a9a3a'][i % 4];
        ctx.beginPath(); ctx.ellipse(c[0], 760 + c[1] * 80, c[2], c[2] * 0.5, 0, 0, TAU); ctx.fill();
      });
      // the step pyramid, its stair, the shrine at the top
      for (var tier = 0; tier < 5; tier++) {
        var w = 760 - tier * 120, y = 760 - tier * 70;
        ctx.fillStyle = tier % 2 ? '#c8a868' : '#b89858'; ctx.fillRect(800 - w / 2, y - 70, w, 70);
        ctx.fillStyle = '#c8321e'; ctx.fillRect(800 - w / 2 + 20, y - 52, w - 40, 14);
        ctx.fillStyle = '#e0c890'; ctx.fillRect(800 - w / 2, y - 70, w, 8);
      }
      ctx.fillStyle = '#e0c890'; ctx.fillRect(740, 410, 120, 350);
      for (var st = 0; st < 25; st++) { ctx.fillStyle = st % 2 ? '#c8a868' : '#d8b878'; ctx.fillRect(740, 410 + st * 14, 120, 7); }
      ctx.fillStyle = '#8a6a3a'; ctx.fillRect(720, 330, 160, 80);
      ctx.fillStyle = '#c8321e'; ctx.fillRect(712, 316, 176, 18);
      ctx.fillStyle = '#e8b830'; ctx.beginPath(); ctx.arc(800, 370, 26, 0, TAU); ctx.fill();
      // a boulder bounding down the stair after a racer who leaps clear
      var roll = seg(t, 2.3, 3.6);
      if (roll > 0 && roll < 1) {
        var byy = lerp(400, 760, roll) - Math.abs(Math.sin(roll * 12)) * 16;
        ctx.save(); ctx.translate(800, byy); ctx.rotate(roll * 18);
        ctx.fillStyle = '#9a8a70'; ctx.beginPath(); ctx.arc(0, -40, 40, 0, TAU); ctx.fill();
        ctx.fillStyle = '#7a6a52'; ctx.beginPath(); ctx.arc(12, -50, 12, 0, TAU); ctx.arc(-14, -28, 9, 0, TAU); ctx.fill();
        ctx.restore();
      }
      var leap = seg(t, 2.6, 3.2);
      var rx = leap > 0 ? lerp(810, 980, leap) : 800, ry = leap > 0 ? lerp(560, 620, leap) - Math.sin(leap * Math.PI) * 120 : lerp(760, 560, seg(t, 0.4, 2.6));
      if (t > 3.2) { rx = lerp(980, 1100, seg(t, 3.2, 5)); ry = 620; }
      racer(ctx, rx, ry, 0.7, t, 0, leap > 0 && leap < 1);
      // a crusher head on the causeway in front, slamming down
      var drop = t < 1.6 ? 0 : (t < 1.8 ? seg(t, 1.6, 1.8) : 1 - seg(t, 2.6, 3.6));
      var cy = lerp(520, 760, drop * drop);
      ctx.fillStyle = '#6a5a3a'; ctx.fillRect(220, 330, 18, 450); ctx.fillRect(482, 330, 18, 450); ctx.fillRect(210, 320, 300, 20);
      ctx.fillStyle = '#c8a868'; ctx.fillRect(240, cy - 160, 240, 160);
      ctx.fillStyle = '#8a6a3a'; ctx.fillRect(240, cy - 20, 240, 20);
      var angry = t > 1.3 && t < 1.85;
      ctx.fillStyle = angry ? '#3ad8a8' : '#2a1a10';
      ctx.fillRect(280, cy - 120, 50, 30); ctx.fillRect(390, cy - 120, 50, 30);
      ctx.fillStyle = '#2a1a10'; ctx.fillRect(310, cy - 60, 100, 18);
      ctx.fillStyle = '#8a6a3a'; ctx.fillRect(0, 760, 700, 40);
      if (t > 1.8 && t < 2.6) {
        d.dust.forEach(function (s) {
          var age = t - 1.8;
          ctx.fillStyle = 'rgba(200,180,140,' + (0.7 * (1 - age / 0.8)) + ')';
          ctx.beginPath(); ctx.arc(360 + s[0] * 260 * age, 760 - s[1] * 60 * age, s[2] * (0.5 + age), 0, TAU); ctx.fill();
        });
      }
      // parrots across the sky
      d.parrots.forEach(function (p, i) {
        var x = ((p[0] * VW + t * 160 * p[2]) % (VW + 200)) - 100, y = p[1] + Math.sin(t * 2 + i) * 14;
        var flap = Math.sin(t * 9 + i) * 14;
        ctx.fillStyle = ['#d8281e', '#2a8ad8', '#3ab84a', '#ffd04a'][i % 4];
        ctx.beginPath(); ctx.ellipse(x, y, 18, 7, 0, 0, TAU); ctx.fill();
        ctx.beginPath(); ctx.moveTo(x - 4, y); ctx.lineTo(x - 16, y - flap - 10); ctx.lineTo(x + 8, y); ctx.fill();
        ctx.fillRect(x - 32, y - 2, 16, 4);
      });
    },
    title: function (ctx, t, d, run) {
      // a sandstone slab slammed down with the crusher, the name cut deep and gilded, a sun boss each end
      var at = 1.62, k = outBack(seg(t, at, at + 0.22), 1.2);
      ctx.save();
      ctx.translate(800, 200 - (1 - k) * 360);
      ctx.rotate(wobble(t, at + 0.22, 0.02, 20, 6));
      ctx.globalAlpha = run.alpha;
      var slab = ctx.createLinearGradient(0, -110, 0, 110);
      slab.addColorStop(0, '#e0c890'); slab.addColorStop(1, '#a88848');
      ctx.fillStyle = slab; ctx.fillRect(-540, -105, 1080, 210);
      ctx.fillStyle = '#c8321e'; ctx.fillRect(-540, -105, 1080, 16); ctx.fillRect(-540, 89, 1080, 16);
      for (var g = 0; g < 18; g++) { ctx.fillStyle = g % 2 ? '#3ac8a8' : '#e8b830'; ctx.fillRect(-520 + g * 58, -98, 30, 6); ctx.fillRect(-520 + g * 58, 94, 30, 6); }
      [-600, 600].forEach(function (x) {
        additive(ctx, function () { dot(ctx, '#ffe07a', x, 0, 110, 0.6); });
        ctx.fillStyle = '#e8b830'; ctx.beginPath(); ctx.arc(x, 0, 62, 0, TAU); ctx.fill();
        ctx.fillStyle = '#c8901a'; ctx.beginPath(); ctx.arc(x, 0, 40, 0, TAU); ctx.fill();
        ctx.fillStyle = '#ffe07a'; ctx.beginPath(); ctx.arc(x, 0, 22, 0, TAU); ctx.fill();
      });
      ctx.font = 'bold 22px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = '#6a4a1a'; ctx.fillText('SKY SPRINT', 0, -60);
      titleText(ctx, (run.info.name || 'Sun Temple').toUpperCase(), 3, 21, 900, 104, '#4a3010');
      titleText(ctx, (run.info.name || 'Sun Temple').toUpperCase(), 0, 18, 900, 104, '#e8b830', '#6a4a1a', 4);
      ctx.restore();
    }
  });

  // ------------------------------------------------ Dragon's Roost
  function dragonShape(ctx, x, y, s, t, fire) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    var flap = Math.sin(t * 5) * 0.6;
    ctx.fillStyle = '#2a0a24';
    // the tail, the body, the neck and head
    ctx.beginPath(); ctx.moveTo(-60, 0); ctx.quadraticCurveTo(-180, 20 + Math.sin(t * 3) * 20, -260, -10);
    ctx.quadraticCurveTo(-180, 10, -60, 14); ctx.fill();
    ctx.beginPath(); ctx.ellipse(0, 0, 70, 26, 0, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.moveTo(50, -10); ctx.quadraticCurveTo(100, -40, 130, -30); ctx.lineTo(160, -24); ctx.lineTo(132, -12);
    ctx.quadraticCurveTo(100, -18, 60, 10); ctx.fill();
    ctx.beginPath(); ctx.moveTo(128, -34); ctx.lineTo(118, -56); ctx.lineTo(136, -36); ctx.fill();
    // the wings, beating
    [[1, 0], [-1, 0.3]].forEach(function (wg) {
      ctx.save(); ctx.rotate(wg[0] * flap * 0.5 + wg[1]);
      ctx.beginPath(); ctx.moveTo(-20, -10); ctx.lineTo(-60, -150 * (0.4 + Math.abs(flap))); ctx.lineTo(10, -120 * (0.4 + Math.abs(flap)));
      ctx.lineTo(40, -150 * (0.4 + Math.abs(flap))); ctx.lineTo(30, -10); ctx.fill();
      ctx.restore();
    });
    ctx.fillStyle = '#ffb84a'; ctx.beginPath(); ctx.arc(140, -28, 4, 0, TAU); ctx.fill();
    if (fire > 0) {
      additive(ctx, function () {
        for (var f = 0; f < 10; f++) {
          var u = (t * 3 + f / 10) % 1;
          dot(ctx, f % 2 ? '#ffb84a' : '#ff5a1a', 170 + u * 260, -20 + u * 40, (20 + u * 70) * fire, 0.85 * (1 - u));
        }
      });
    }
    ctx.restore();
  }
  Intro.register('ss_dragonroost', {
    name: "Dragon's Roost",
    tagline: 'Through the skull, past the hoard, up to the roost -- and do not wake it.',
    accent: '#ff7a3a',
    cues: [[0.5, 'ss_twist_dragon_wakes', 0.4], [2.0, 'ss_burn', 0.9], [2.7, 'ss_gong', 0.5], [4.2, 'ss_burn', 0.5]],
    shakes: [[2.0, 4, 0.5]],
    tagY: 600, tagAt: 3.4,
    setup: function (r) {
      var d = { stars: makeStars(r, 90, 90, 420), embers: [], glints: [], peaks: [] };
      for (var i = 0; i < 60; i++) d.embers.push([between(r, 0, VW), between(r, 0, 1), between(r, 0.4, 1.2), between(r, 0, TAU)]);
      for (var g = 0; g < 16; g++) d.glints.push([between(r, 660, 940), between(r, 550, 680), between(r, 0, TAU)]);
      for (var p = 0; p < 8; p++) d.peaks.push([between(r, 0, VW), between(r, 300, 520), between(r, 90, 200), p % 3 === 0]);
      return d;
    },
    draw: function (ctx, t, d) {
      var sky = ctx.createLinearGradient(0, 0, 0, VH);
      sky.addColorStop(0, '#1a0a3a'); sky.addColorStop(0.5, '#6a2a6a'); sky.addColorStop(0.8, '#ff7a5a'); sky.addColorStop(1, '#ffb07a');
      ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
      stars(ctx, d.stars, t, 0.6);
      // the moon, the far peaks smoking
      additive(ctx, function () { dot(ctx, '#f4ecff', 1300, 420, 190, 0.45); });
      ctx.fillStyle = '#f4ecff'; ctx.beginPath(); ctx.arc(1300, 420, 100, 0, TAU); ctx.fill();
      ctx.fillStyle = '#d8cce8'; ctx.beginPath(); ctx.arc(1272, 392, 16, 0, TAU); ctx.arc(1326, 446, 22, 0, TAU); ctx.arc(1334, 384, 11, 0, TAU); ctx.fill();
      d.peaks.forEach(function (pk) {
        ctx.fillStyle = '#2e2238';
        ctx.beginPath(); ctx.moveTo(pk[0] - pk[2], VH); ctx.lineTo(pk[0], pk[1] + 200); ctx.lineTo(pk[0] + pk[2], VH); ctx.fill();
        if (pk[3]) {
          additive(ctx, function () { dot(ctx, '#ff5a1a', pk[0], pk[1] + 200, 50, 0.8); });
          for (var sm = 0; sm < 5; sm++) {
            var age = (t * 0.4 + sm / 5) % 1;
            ctx.fillStyle = 'rgba(70,50,70,' + (0.5 * (1 - age)) + ')';
            ctx.beginPath(); ctx.arc(pk[0] + age * 60, pk[1] + 190 - age * 160, 20 + age * 30, 0, TAU); ctx.fill();
          }
        }
      });
      // the cloud sea, pink at dusk
      for (var c = 0; c < 12; c++) {
        ctx.fillStyle = c % 2 ? 'rgba(255,200,220,0.85)' : 'rgba(200,150,190,0.85)';
        ctx.beginPath(); ctx.ellipse((c * 160 + t * 14) % (VW + 200) - 100, 800 + (c % 3) * 16, 170, 46, 0, 0, TAU); ctx.fill();
      }
      // the spire, its ledges glinting with gold, the dragon coiled on top
      ctx.fillStyle = '#3a2a4a';
      ctx.beginPath(); ctx.moveTo(560, VH); ctx.lineTo(640, 520); ctx.lineTo(700, 450); ctx.lineTo(900, 450); ctx.lineTo(960, 520); ctx.lineTo(1040, VH); ctx.fill();
      ctx.fillStyle = '#4a3a5a'; ctx.fillRect(680, 560, 240, 16); ctx.fillRect(650, 660, 300, 16);
      additive(ctx, function () {
        ctx.strokeStyle = 'rgba(255,90,26,0.9)'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.moveTo(760, 590); ctx.lineTo(748, 620); ctx.lineTo(770, 650); ctx.lineTo(752, 700); ctx.stroke();
        d.glints.forEach(function (g) { dot(ctx, '#ffd84a', g[0], g[1], 10, 0.4 + 0.6 * Math.abs(Math.sin(t * 3 + g[2]))); });
      });
      ctx.fillStyle = '#5a1a3a';
      for (var seg2 = 0; seg2 < 9; seg2++) {
        var a = Math.PI + seg2 * 0.36;
        ctx.beginPath(); ctx.arc(800 + Math.cos(a) * 90, 440 + Math.sin(a) * 18, 30 - seg2, 0, TAU); ctx.fill();
      }
      var open = seg(t, 1.0, 1.4);
      ctx.fillStyle = '#5a1a3a'; ctx.beginPath(); ctx.ellipse(700, 410, 46, 28, -0.2, 0, TAU); ctx.fill();
      ctx.fillStyle = '#ffb84a'; ctx.fillRect(684, 400, 16, 3 + open * 6);
      additive(ctx, function () { dot(ctx, '#ffb84a', 692, 402, 26, open * 0.8); });
      // the dragon on the wing, across the moon, breathing fire
      var fx = lerp(-300, 1900, seg(t, 0.4, 4.6)), fy = 420 + Math.sin(t * 1.4) * 30;
      dragonShape(ctx, fx, fy, 1.1, t, seg(t, 1.9, 2.1) * (1 - seg(t, 2.6, 3.0)));
      // a racer running the breath ledge as the vents burst behind
      ctx.fillStyle = '#4a3a5a'; ctx.fillRect(0, 740, 640, 40);
      for (var v = 0; v < 4; v++) {
        var on = Math.floor(t * 2.5 - v) % 4 === 0;
        if (on) {
          additive(ctx, function () {
            for (var fl = 0; fl < 4; fl++) dot(ctx, v % 2 ? '#5ab8ff' : '#ff6a1a', 90 + v * 150, 740 - fl * 26, 30 - fl * 4, 0.9);
          });
        }
      }
      racer(ctx, lerp(40, 600, seg(t, 0.3, 4.0)), 740, 0.8, t, 0, false);
      d.embers.forEach(function (e) {
        var y = VH - ((t * 60 * e[2] + e[1] * VH) % VH), x = e[0] + Math.sin(t + e[3]) * 20;
        additive(ctx, function () { dot(ctx, '#ff8a3a', x, y, 5, 0.7); });
      });
    },
    title: function (ctx, t, d, run) {
      // a crest of black iron and gold filigree, a burst of fire behind it as the dragon breathes
      var at = 1.9, k = outBack(seg(t, at, at + 0.35), 1.3);
      ctx.save();
      ctx.translate(800, 230);
      ctx.scale(lerp(0.6, 1, k), lerp(0.6, 1, k));
      ctx.globalAlpha = run.alpha * Math.min(1, k);
      var burst = 1 - seg(t, at, at + 1.2);
      if (burst > 0) additive(ctx, function () { dot(ctx, '#ff6a1a', 0, 0, 700 * (1 - burst * 0.3), burst * 0.8, 260); });
      ctx.fillStyle = '#1a1018';
      ctx.beginPath(); ctx.moveTo(-560, -100); ctx.lineTo(560, -100); ctx.lineTo(600, 0); ctx.lineTo(560, 100); ctx.lineTo(-560, 100); ctx.lineTo(-600, 0); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = '#ffc83a'; ctx.lineWidth = 6; ctx.stroke();
      ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(-530, -80); ctx.lineTo(530, -80); ctx.lineTo(566, 0); ctx.lineTo(530, 80); ctx.lineTo(-530, 80); ctx.lineTo(-566, 0); ctx.closePath(); ctx.stroke();
      for (var sc = 0; sc < 2; sc++) {
        ctx.save(); ctx.scale(sc ? -1 : 1, 1);
        ctx.beginPath(); ctx.moveTo(-520, -40); ctx.quadraticCurveTo(-470, -70, -450, -30); ctx.quadraticCurveTo(-430, 10, -470, 20);
        ctx.quadraticCurveTo(-500, 30, -490, 50); ctx.stroke();
        ctx.restore();
      }
      ctx.font = 'bold 22px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = '#ffb86a'; ctx.fillText('SKY SPRINT', 0, -54);
      titleText(ctx, (run.info.name || "Dragon's Roost").toUpperCase(), 0, 18, 880, 96, '#ffd86a', '#5a1a0a', 8,
                'Georgia, "Times New Roman", serif');
      ctx.restore();
    }
  });

  // ------------------------------------------------ Timber Falls
  Intro.register('ss_timberfalls', {
    name: 'Timber Falls',
    tagline: 'Upstream on the trestles -- spinning logs, the flume, the saws, the great falls.',
    accent: '#e8702a',
    cues: [[0.4, 'ss_creak', 0.5], [1.55, 'ss_thwack', 0.6], [1.7, 'ss_creak', 0.4], [2.4, 'ss_whoosh', 0.5],
           [3.3, 'ss_twist_flash_flood', 0.35]],
    shakes: [[1.55, 3, 0.3]],
    tagY: 600, tagAt: 3.4,
    setup: function (r) {
      var d = { leaves: [], streaks: [], trees: [] };
      for (var i = 0; i < 70; i++) d.leaves.push([between(r, 0, VW), between(r, 0, VH), between(r, 0, TAU), between(r, 0.5, 1.4), Math.floor(between(r, 0, 4))]);
      for (var s = 0; s < 40; s++) d.streaks.push([between(r, 620, 980), between(r, 0, 1), between(r, 40, 120)]);
      for (var tr = 0; tr < 18; tr++) d.trees.push([tr < 9 ? between(r, 0, 520) : between(r, 1080, VW), between(r, 150, 260), between(r, 40, 80), Math.floor(between(r, 0, 4))]);
      return d;
    },
    draw: function (ctx, t, d) {
      var sky = ctx.createLinearGradient(0, 0, 0, VH);
      sky.addColorStop(0, '#3a7ad8'); sky.addColorStop(1, '#ffe2b8');
      ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
      var leafCols = ['#e8502a', '#ff8a2a', '#ffc83a', '#c8321e'];
      // the great falls at the head of the gorge, its mist and rainbow
      ctx.fillStyle = '#9a6a52'; ctx.fillRect(560, 150, 480, 60);
      var fall = ctx.createLinearGradient(0, 200, 0, VH);
      fall.addColorStop(0, '#bfe8ff'); fall.addColorStop(1, '#f4fcff');
      ctx.fillStyle = fall; ctx.fillRect(620, 200, 360, 700);
      d.streaks.forEach(function (s) {
        var y = 200 + ((t * 600 + s[1] * 700) % 700);
        ctx.fillStyle = 'rgba(90,150,210,0.45)'; ctx.fillRect(s[0], y, 4, s[2]);
      });
      additive(ctx, function () {
        for (var m = 0; m < 8; m++) dot(ctx, '#ffffff', 640 + m * 46, 820 + Math.sin(t * 2 + m) * 10, 90, 0.35);
        ['#ff4a4a', '#ff9a3a', '#ffe04a', '#5ad85a', '#4aa8ff', '#a05ad8'].forEach(function (col, i) {
          ctx.strokeStyle = col; ctx.globalAlpha = 0.28; ctx.lineWidth = 10;
          ctx.beginPath(); ctx.arc(800, 900, 300 - i * 10, Math.PI * 1.1, Math.PI * 1.9); ctx.stroke();
        });
        ctx.globalAlpha = 1;
      });
      // the gorge walls, ablaze with trees along their rims
      ['#8a5a44', '#6a4a3e'].forEach(function (tone, side) {
        ctx.fillStyle = tone;
        ctx.beginPath();
        if (side === 0) { ctx.moveTo(0, 220); ctx.lineTo(560, 200); ctx.lineTo(620, VH); ctx.lineTo(0, VH); }
        else { ctx.moveTo(VW, 230); ctx.lineTo(1040, 200); ctx.lineTo(980, VH); ctx.lineTo(VW, VH); }
        ctx.fill();
        ctx.fillStyle = 'rgba(255,220,180,0.12)';
        for (var b = 0; b < 6; b++) ctx.fillRect(side ? 1000 : 0, 300 + b * 90, 600, 8);
      });
      d.trees.forEach(function (tr) {
        ctx.fillStyle = '#5a3a1e'; ctx.fillRect(tr[0] - 5, tr[1], 10, 50);
        ctx.fillStyle = leafCols[tr[3]]; ctx.beginPath(); ctx.arc(tr[0], tr[1], tr[2] * 0.6, 0, TAU); ctx.fill();
        ctx.fillStyle = leafCols[(tr[3] + 1) % 4]; ctx.beginPath(); ctx.arc(tr[0] + 14, tr[1] - 14, tr[2] * 0.4, 0, TAU); ctx.fill();
      });
      // the trestle across the foreground, a log spinning on it, a racer running it
      ctx.fillStyle = '#6a4426';
      for (var p = 0; p < 7; p++) {
        var px = 100 + p * 240;
        ctx.fillRect(px - 8, 760, 16, 200);
        ctx.save(); ctx.translate(px, 860); ctx.rotate(0.5); ctx.fillRect(-4, -110, 8, 220); ctx.restore();
        ctx.save(); ctx.translate(px, 860); ctx.rotate(-0.5); ctx.fillRect(-4, -110, 8, 220); ctx.restore();
      }
      ctx.fillStyle = '#8a5a2a'; ctx.fillRect(0, 740, VW, 24);
      var lx = lerp(1700, -200, seg(t, 0.8, 4.8));
      ctx.save(); ctx.translate(lx, 706); ctx.rotate(-t * 4);
      ctx.fillStyle = '#5a3a1e'; ctx.beginPath(); ctx.arc(0, 0, 34, 0, TAU); ctx.fill();
      ctx.fillStyle = '#d8b080'; ctx.beginPath(); ctx.arc(0, 0, 26, 0, TAU); ctx.fill();
      ctx.strokeStyle = '#a87a4a'; ctx.lineWidth = 2;
      for (var ring = 1; ring < 4; ring++) { ctx.beginPath(); ctx.arc(0, 0, ring * 7, 0, TAU); ctx.stroke(); }
      ctx.restore();
      var rx = lerp(60, 1500, seg(t, 0.3, 5.5));
      var hop = Math.abs(rx - lx) < 140 ? Math.sin((1 - Math.abs(rx - lx) / 140) * Math.PI / 2) : 0;
      racer(ctx, rx, 740 - hop * 120, 0.85, t, 0, hop > 0.1);
      // the saw spinning in the corner of the mill
      ctx.save(); ctx.translate(1480, 600); ctx.rotate(t * 9);
      ctx.fillStyle = '#d8dce4';
      ctx.beginPath();
      for (var tooth = 0; tooth < 24; tooth++) {
        var a = tooth / 24 * TAU;
        ctx.lineTo(Math.cos(a) * 96, Math.sin(a) * 96); ctx.lineTo(Math.cos(a + 0.13) * 80, Math.sin(a + 0.13) * 80);
      }
      ctx.fill();
      ctx.fillStyle = '#c83a2a'; ctx.beginPath(); ctx.arc(0, 0, 16, 0, TAU); ctx.fill();
      ctx.restore();
      // leaves on the wind
      d.leaves.forEach(function (l) {
        var x = (l[0] + t * 90 * l[3]) % (VW + 40) - 20, y = (l[1] + t * 70 * l[3] + Math.sin(t * 2 + l[2]) * 20) % VH;
        ctx.save(); ctx.translate(x, y); ctx.rotate(l[2] + t * 3);
        ctx.fillStyle = leafCols[l[4]];
        ctx.beginPath(); ctx.ellipse(0, 0, 9, 5, 0, 0, TAU); ctx.fill();
        ctx.restore();
      });
    },
    title: function (ctx, t, d, run) {
      // a sign of planks swinging in on two chains, the name burned into the wood
      var at = 1.2, k = outCubic(seg(t, at, at + 0.35));
      var swing = wobble(t, at + 0.35, 0.07, 5, 1.4);
      ctx.save();
      ctx.translate(800, 30 - (1 - k) * 300);
      ctx.rotate(swing);
      ctx.globalAlpha = run.alpha;
      ctx.strokeStyle = '#3a3a42'; ctx.lineWidth = 6;
      for (var c = -1; c <= 1; c += 2) {
        for (var link = 0; link < 7; link++) {
          ctx.beginPath(); ctx.ellipse(c * 420, 18 + link * 16, 5, 9, 0, 0, TAU); ctx.stroke();
        }
      }
      ctx.translate(0, 210);
      for (var pl = 0; pl < 3; pl++) {
        ctx.fillStyle = pl % 2 ? '#a8763a' : '#b8864a';
        ctx.fillRect(-520, -96 + pl * 64, 1040, 62);
        ctx.strokeStyle = 'rgba(90,58,30,0.5)'; ctx.lineWidth = 2;
        for (var gr = 0; gr < 6; gr++) {
          ctx.beginPath(); ctx.moveTo(-500, -84 + pl * 64 + gr * 9); ctx.quadraticCurveTo(0, -78 + pl * 64 + gr * 9 + Math.sin(gr + pl) * 6, 500, -84 + pl * 64 + gr * 9); ctx.stroke();
        }
      }
      ctx.fillStyle = '#5a3a1e'; [-490, 490].forEach(function (x) { [-70, 70].forEach(function (y) { ctx.beginPath(); ctx.arc(x, y, 8, 0, TAU); ctx.fill(); }); });
      ctx.font = 'bold 22px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = '#5a2a10'; ctx.fillText('SKY SPRINT', 0, -64);
      additive(ctx, function () { titleText(ctx, (run.info.name || 'Timber Falls').toUpperCase(), 0, 14, 920, 98, '#ff6a1a', null, 0); });
      titleText(ctx, (run.info.name || 'Timber Falls').toUpperCase(), 0, 14, 920, 98, '#2a1408', null, 0);
      ctx.restore();
    }
  });

  // ------------------------------------------------ Snowball Summit
  Intro.register('ss_snowball', {
    name: 'Snowball Summit',
    tagline: 'Dodge the snowballs, cross the floes, ride the cannons -- to the summit cross.',
    accent: '#3a8ae8',
    cues: [[0.4, 'ss_whoosh', 0.5], [1.6, 'ss_thwack', 0.7], [2.55, 'ss_boing', 0.6], [3.2, 'ss_squash', 0.9],
           [3.6, 'ss_twist_avalanche', 0.35]],
    shakes: [[3.2, 6, 0.5]],
    tagY: 600, tagAt: 3.4,
    setup: function (r) {
      var d = { flakes: [], puff: [], pines: [], peaks: [] };
      for (var i = 0; i < 120; i++) d.flakes.push([between(r, 0, VW), between(r, 0, VH), between(r, 1.5, 4), between(r, 0, TAU)]);
      for (var p = 0; p < 40; p++) d.puff.push([between(r, -1, 1), between(r, 0.2, 1), between(r, 10, 30)]);
      for (var q = 0; q < 14; q++) d.pines.push([between(r, 0, VW), between(r, 700, 820), between(r, 0.7, 1.3)]);
      for (var k = 0; k < 3; k++) {
        var row = [];
        for (var m = 0; m < 6; m++) row.push([m * 320 + between(r, -80, 80), between(r, 0, 120)]);
        d.peaks.push(row);
      }
      return d;
    },
    draw: function (ctx, t, d) {
      var sky = ctx.createLinearGradient(0, 0, 0, VH);
      sky.addColorStop(0, '#3a7ae8'); sky.addColorStop(1, '#e8f4ff');
      ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
      additive(ctx, function () { dot(ctx, '#fffbe0', 1300, 180, 220, 0.6); });
      // the ranges, snow on their tops, blue in their shadows
      [['#a8b8d0', '#f4f8fc'], ['#7a8aa8', '#e8f0f8'], ['#5a6a88', '#d8e4f0']].forEach(function (tone, depth) {
        d.peaks[depth].forEach(function (pk) {
          var x = (pk[0] - t * (4 + depth * 5) + VW + 320) % (VW + 320) - 160, top = 300 + depth * 90 + pk[1];
          ctx.fillStyle = tone[0];
          ctx.beginPath(); ctx.moveTo(x - 260, VH); ctx.lineTo(x, top); ctx.lineTo(x + 260, VH); ctx.fill();
          ctx.fillStyle = tone[1];
          ctx.beginPath(); ctx.moveTo(x - 80, top + 92); ctx.lineTo(x, top); ctx.lineTo(x + 80, top + 92);
          ctx.lineTo(x + 40, top + 76); ctx.lineTo(x, top + 98); ctx.lineTo(x - 40, top + 76); ctx.fill();
        });
      });
      // the chairlift's cable across the sky, chairs riding it
      ctx.strokeStyle = '#2a2a32'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(0, 360); ctx.lineTo(VW, 140); ctx.stroke();
      for (var ch = 0; ch < 6; ch++) {
        var u = (t * 0.06 + ch / 6) % 1, cx = u * VW, cy = 360 - u * 220;
        ctx.strokeStyle = '#4a4a52'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx, cy + 40); ctx.stroke();
        ctx.fillStyle = '#e8302a'; ctx.fillRect(cx - 22, cy + 40, 44, 8); ctx.fillRect(cx - 22, cy + 22, 6, 20);
        if (ch % 2) { ctx.fillStyle = '#2a8ae8'; ctx.fillRect(cx - 8, cy + 24, 14, 16); ctx.fillStyle = '#f5cd30'; ctx.fillRect(cx - 6, cy + 14, 10, 10); }
      }
      // the slope, and the snowball growing as it rolls down it after the racer
      ctx.fillStyle = '#f4f8fc';
      ctx.beginPath(); ctx.moveTo(VW, 360); ctx.lineTo(VW, VH); ctx.lineTo(0, VH); ctx.lineTo(0, 820); ctx.fill();
      ctx.fillStyle = '#d8e4f0';
      ctx.beginPath(); ctx.moveTo(VW, 400); ctx.lineTo(VW, 440); ctx.lineTo(0, 850); ctx.lineTo(0, 830); ctx.fill();
      function slopeY(x) { return 820 - x * (460 / VW); }
      var roll = seg(t, 0.6, 3.2);
      var bx = lerp(1550, 300, roll), br = lerp(30, 120, roll);
      if (t < 3.2) {
        var by = slopeY(bx) - br;
        ctx.save(); ctx.translate(bx, by); ctx.rotate(-roll * 14);
        ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(0, 0, br, 0, TAU); ctx.fill();
        ctx.fillStyle = '#e8f0f8'; ctx.beginPath(); ctx.arc(br * 0.3, br * 0.2, br * 0.3, 0, TAU); ctx.arc(-br * 0.4, -br * 0.3, br * 0.2, 0, TAU); ctx.fill();
        ctx.restore();
        for (var tr = 1; tr < 8; tr++) { ctx.fillStyle = 'rgba(255,255,255,0.5)'; ctx.beginPath(); ctx.arc(bx + tr * 26, slopeY(bx + tr * 26) - 6, 10 - tr, 0, TAU); ctx.fill(); }
      } else if (t < 4.2) {
        var age = t - 3.2;
        d.puff.forEach(function (p) {
          ctx.fillStyle = 'rgba(255,255,255,' + (1 - age) + ')';
          ctx.beginPath(); ctx.arc(300 + p[0] * 300 * age, slopeY(300) - 60 - p[1] * 200 * age + 160 * age * age, p[2] * (0.6 + age), 0, TAU); ctx.fill();
        });
      }
      var rx = lerp(1300, 200, seg(t, 0.4, 4.2));
      var jump = seg(t, 2.35, 2.95);
      racer(ctx, rx, slopeY(rx) - 4 - Math.sin(jump * Math.PI) * 220, 0.85, t, 0, jump > 0 && jump < 1, -1);
      // pines along the bottom, snow on their boughs
      d.pines.forEach(function (pn) {
        var s = pn[2];
        ctx.fillStyle = '#5a3a1e'; ctx.fillRect(pn[0] - 5 * s, pn[1], 10 * s, 26 * s);
        for (var tier = 0; tier < 3; tier++) {
          var w = (60 - tier * 16) * s, top = pn[1] - (30 + tier * 34) * s;
          ctx.fillStyle = tier % 2 ? '#2a5a3a' : '#1e4a2e';
          ctx.beginPath(); ctx.moveTo(pn[0] - w, pn[1] - tier * 34 * s); ctx.lineTo(pn[0], top - 20 * s); ctx.lineTo(pn[0] + w, pn[1] - tier * 34 * s); ctx.fill();
          ctx.fillStyle = '#f4f8fc';
          ctx.beginPath(); ctx.moveTo(pn[0] - w * 0.5, top + 6 * s); ctx.lineTo(pn[0], top - 20 * s); ctx.lineTo(pn[0] + w * 0.5, top + 6 * s); ctx.fill();
        }
      });
      // snow coming down
      d.flakes.forEach(function (f) {
        var x = (f[0] + t * 30 + Math.sin(t + f[3]) * 20) % VW, y = (f[1] + t * 50 * f[2]) % VH;
        ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.beginPath(); ctx.arc(x, y, f[2], 0, TAU); ctx.fill();
      });
    },
    title: function (ctx, t, d, run) {
      // a ski-resort sign: timber, a thick cap of snow, icicles hanging; it lands with a puff
      var at = 1.4, k = outBack(seg(t, at, at + 0.25), 1.3);
      ctx.save();
      ctx.translate(800, 230 - (1 - k) * 380);
      ctx.rotate(wobble(t, at + 0.25, 0.025, 14, 4));
      ctx.globalAlpha = run.alpha;
      ctx.fillStyle = '#8a5a32'; roundRect(ctx, -540, -100, 1080, 200, 16); ctx.fill();
      ctx.strokeStyle = '#5a3a1e'; ctx.lineWidth = 8; roundRect(ctx, -526, -86, 1052, 172, 10); ctx.stroke();
      ctx.fillStyle = '#ffffff';
      ctx.beginPath(); ctx.moveTo(-560, -96);
      for (var bump = 0; bump <= 14; bump++) ctx.quadraticCurveTo(-560 + bump * 80 - 40, -150 - (bump % 2) * 14, -560 + bump * 80, -110);
      ctx.lineTo(560, -86); ctx.lineTo(-560, -86); ctx.fill();
      ctx.fillStyle = 'rgba(200,232,248,0.95)';
      for (var ic = 0; ic < 16; ic++) {
        var len = 22 + (ic * 37 % 5) * 9, ix = -500 + ic * 66;
        ctx.beginPath(); ctx.moveTo(ix - 8, 100); ctx.lineTo(ix + 8, 100); ctx.lineTo(ix, 100 + len); ctx.fill();
      }
      if (t > at + 0.2 && t < at + 1.2) {
        var age = t - at - 0.2;
        for (var pf = 0; pf < 14; pf++) {
          ctx.fillStyle = 'rgba(255,255,255,' + (1 - age) + ')';
          ctx.beginPath(); ctx.arc(-500 + pf * 77, -130 - age * 60 - (pf % 3) * 10, 14 + age * 20, 0, TAU); ctx.fill();
        }
      }
      ctx.font = 'bold 22px ' + HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = '#ffd84a'; ctx.fillText('SKY SPRINT', 0, -54);
      titleText(ctx, (run.info.name || 'Snowball Summit').toUpperCase(), 0, 18, 930, 96, '#e8302a', '#ffffff', 10);
      ctx.restore();
    }
  });
})(window);
