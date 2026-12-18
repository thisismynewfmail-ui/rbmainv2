/* Sky Sprint: the Red Rockets and the Blue Comets racing the course in the
   sky.  Every map is the pack mid-race: sprinting along the course, leaping
   the gaps, a bonk glove landing on somebody's back (stars and a stumble),
   jetpacks burning, pets racing alongside -- Pixel on her jet boots. */
(function (global) {
  'use strict';
  var Shoot = global.Shoot, R = global.Rig, FX = global.FX;

  var SHOTS = {
    // the card: off the start line -- the pack bursting through the gate,
    // leaping for the sweeper's platform, the finish far off over the clouds
    card: { centre: [1, 4.5, 6], camera: { eye: [27, 33, 44], target: [2, 5.5, 4], fov: 46, shiftY: 0.18 }, count: 11 }
  };
  Shoot.Direct.sky_sprint = function (S, shot, opts) {
    var D = S.direct(SHOTS[shot.id]);
    S.crowdSpec = function (S2, at, i, r) {
      return { at: at, look: S2.dress(i % 2 ? 'sprint_blue' : 'sprint_red'), gear: 'ss_glove', action: r() < 0.5 ? 'jump' : 'run',
               height: 2, yaw: r() * 6.28 };
    };
    var card = shot.id === 'card';
    var slots = S.slots();
    var hero = S.hero(28);
    slots.forEach(function (s, i) { if (s.team !== 'red' && s.team !== 'blue') s.team = i % 2 ? 'blue' : 'red'; });
    // the way the race runs: where most of them are facing
    var fx0 = 0, fz0 = 0;
    slots.forEach(function (s) { fx0 += Math.sin(s.yaw); fz0 += Math.cos(s.yaw); });
    var course = Math.atan2(fx0, fz0);
    var bonked = false;
    function racer(at, yaw, team, anim, key, i) {
      var role = { at: at, yaw: yaw, team: team, key: key, look: S.dress(team === 'red' ? 'sprint_red' : 'sprint_blue'),
                   gear: 'ss_glove', petSet: 'race', pet: S.r() < 0.45 ? true : null, phase: i % 2 ? 1 : -1 };
      if (anim === 'jump' || (anim === 'run' && S.r() < 0.3)) { role.action = 'jump'; role.height = 2.2 + S.r() * 1.6; }
      else role.action = 'run';
      // jetpacks burn
      role.after = function (parts, S2) {
        if (role.look.items.back === 'back_jetpack' && role.action === 'jump') {
          var back = R.add(role.at, R.add([-Math.sin(yaw) * 1.1, (role.height || 0) + 2.4, -Math.cos(yaw) * 1.1], [0, 0, 0]));
          S2.add(FX.muzzle(back, [-Math.sin(yaw) * 0.4, -1, -Math.cos(yaw) * 0.4], { size: 1.2, seed: 3 }));
        }
      };
      return role;
    }
    var actors = [];
    slots.forEach(function (s, i) {
      var yaw = s.anim === 'idle' ? course : s.yaw;
      actors.push(S.actor(racer(s.at, yaw, s.team, s.anim, hero.slots.indexOf(s) >= 0, i)));
    });
    [[9, 0], [-9, 0], [0, 9], [0, -9]].forEach(function (d) { S.focus.push(R.add(hero.centre, [d[0], 1, d[1]])); });
    S.frameShot(D.camera || { elev: 32, fit: true });
    S.people.slice().forEach(function (p) { if (p.key && !S.visible(p)) S.drop(p.owner); });

    // the rest of the pack, on the course round them
    var want = D.count || (card ? 9 : 7), n = 0;
    var count = function () { return S.people.filter(function (p) { return p.key && p.r > 1.4; }).length; };
    for (var k = 0; k < 16 && count() < want; k++) {
      var at = S.spot(hero.centre, 3, 15, { margin: 0.09, dy: 4 });
      var leap = false;
      if (!at && k % 2) {
        // nowhere to stand: mid-leap over the gap, high over the course
        var a = S.r() * Math.PI * 2, d = 4 + S.r() * 9;
        var p = R.add(hero.centre, [Math.sin(a) * d, 1 + S.r() * 3, Math.cos(a) * d]);
        if (S.room(p, 1.2, 5) && S.inFrame(R.add(p, [0, 4, 0]), 0.1) && S.sees(R.add(p, [0, 4, 0])) && S.apartOnScreen(p, 0.08)) { at = p; leap = true; }
      }
      if (!at) continue;
      var team = k % 2 ? 'blue' : 'red';
      var role = racer(at, course + (S.r() - 0.5) * 0.5, team, leap || S.r() < 0.35 ? 'jump' : 'run', true, k + 1);
      if (leap) role.height = 0;
      // one of them lands a bonk on the racer ahead
      if (!bonked) {
        var ahead = S.people.filter(function (p) { return p.key && p.r > 1.4 && p.parts.team && p.parts.team !== team; })
          .sort(function (a, b) { return R.len3(R.sub(a.at, at)) - R.len3(R.sub(b.at, at)); })[0];
        if (ahead && R.len3(R.sub(ahead.at, at)) < 9) {
          bonked = true;
          var hit = R.add(ahead.at, [0, 3.2, 0]);
          role.action = 'aim'; role.target = hit; role.yaw = undefined; role.legs = [-0.7, 0.5]; role.lean = 0.22;
          role.after = function (parts, S2) {
            S2.add(FX.impact(hit, R.norm(R.sub(role.at, ahead.at)), { size: 1.6, seed: 4, puff: '#fff3b0' }));
            S2.add(FX.sparkle(R.add(hit, [0, 1.6, 0]), { color: '#ffd23f', count: 6, radius: 1.2, seed: 8 }));
          };
        }
      }
      S.actor(role);
      n++;
    }
    // dust off the course where the pack is running
    S.add(FX.sparkle(R.add(hero.centre, [0, 6, 0]), { color: '#fff3b0', count: 4, radius: 5, seed: 12 }));
  };
})(window);
