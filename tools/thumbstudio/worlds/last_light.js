/* Last Light: a handful of survivors and the horde coming at them.  Every
   map's own infected, turned on the survivors and coming on -- the near ones
   clawing, the rest running, a leaper in the air -- and the survivors holding
   the line: shotguns and rifles firing into them, a blade for the one that
   got too close, a rocket going off in the thick of the pack, a medkit for
   whoever is hurt, pets bristling at their sides. */
(function (global) {
  'use strict';
  var Shoot = global.Shoot, R = global.Rig, FX = global.FX;
  var A = { WALK: 0, RUN: 1, ATTACK: 2, LEAP: 3, SCREAM: 4, CHARGE: 10, SLAM: 14 };

  /* Shots set by hand (see Scene.direct): where the action is, which of the
     set's stand-ins to use, extra survivors, the camera's bearing. */
  var SHOTS = {
    // the card: a last stand on Main Street -- the survivors in the road,
    // the horde pouring down it at them, seen three-quarters on so both
    // the faces and the charge read
    card: { centre: [6, 0.5, 15], skip: [0, 1], front: 8,
            slots: [{ at: [-2, 0.5, 10.5], yaw: 1.5 }, { at: [-6, 0.5, 14], yaw: 1.4 }, { at: [-1, 0.5, 23], yaw: 1.7 }],
            camera: { az: 48, elevExact: 27, fit: true, margin: 0.08 } },
    // the abbey's gate at low tide: the pair on the causeway, the infected
    // coming up off the sands at them, the abbey rising behind
    mount: { centre: [0, 2, -60], camera: { az: 235, elevExact: 22, fit: true, swing: 20, margin: 0.08 } },
    // the Cathedral Room: the team at the Pillar's foot, the pillar in its
    // colours behind them, the tour coming out of the stalagmites
    caverns: { camera: { az: -135, elevExact: 18, fit: true, swing: 24, margin: 0.08 } }
  };

  Shoot.Direct.last_light = function (S, shot, opts) {
    S.crowdSpec = function (S2, at, i, r) {
      var c = S2.heroCentre || S2.camera.target;
      return { at: at, look: S2.dress('survivors'), gear: ['use_rifle', 'use_shotgun', 'use_smg'][i % 3], action: 'run',
               yaw: Math.atan2(c[0] - at[0], c[2] - at[2]) };
    };
    var card = shot.id === 'card';
    var D = S.direct(SHOTS[shot.id]);
    var slots = S.slots();
    var hero = S.hero(30);
    var Z = S.env.zombies.slice();
    function nearestSlot(p) {
      var best = null, bd = 1e9;
      slots.forEach(function (s) { var d = R.len3(R.sub(s.at, p)); if (d < bd) { bd = d; best = s; } });
      return { s: best, d: bd };
    }
    function chest(p, k) { return R.add(p, [0, 3.2 * (k || 1), 0]); }

    // 1. the horde, turned on the survivors and coming on: the nearest of
    // them brought in close (the front line, clawing and running at the
    // survivors, a leaper in the air), the rest left where the set put them,
    // running in
    var zombies = [];
    var c0 = hero.centre;
    var hz = [0, 0, 0];
    Z.forEach(function (zc) { hz = R.add(hz, zc.z.pos); });
    hz = Z.length ? R.scale(hz, 1 / Z.length) : R.add(c0, [0, 0, 30]);
    var towards = Math.atan2(hz[0] - c0[0], hz[2] - c0[2]);
    Z.sort(function (a, b) { return R.len3(R.sub(a.z.pos, c0)) - R.len3(R.sub(b.z.pos, c0)); });
    var front = Math.min(Z.length, D.front || (card ? 7 : 6));
    Z.forEach(function (zc, i) {
      var z = JSON.parse(JSON.stringify(zc.z));
      if (i < front) {
        var near = i < 2 ? [6, 10] : [9, 20];
        var at = S.spot(c0, near[0], near[1], { angle: towards + (i % 2 ? 1 : -1) * (0.15 + S.r() * 0.5), spread: 0.4,
                                                 dy: 25, reach: 2, apart: 0.05, margin: 0.02, anywhere: true });
        if (at) z.pos = at;
      }
      var n = nearestSlot(z.pos);
      if (n.s) z.yaw = Math.atan2(n.s.at[0] - z.pos[0], n.s.at[2] - z.pos[2]);
      var special = z.kind !== 'common' && z.kind !== 'runner';
      if (!special || z.anim === A.WALK) {
        if (n.d < 11) z.anim = A.ATTACK;
        else z.anim = A.RUN;
      }
      if (z.kind === 'leaper' && n.d < 30) { z.anim = A.LEAP; z.pos = [z.pos[0], z.pos[1] + 2.6, z.pos[2]]; }
      if (z.kind === 'tank' || z.kind === 'brute') z.anim = n.d < 14 ? A.SLAM : A.CHARGE;
      var parts = S.zombie(z, zc.area, 0.3 + i * 0.37);
      zombies.push({ z: z, d: n.d, parts: parts, front: i < front });
    });
    zombies.sort(function (a, b) { return a.d - b.d; });
    function nearestZombie(p, skip) {
      var best = null, bd = 1e9;
      zombies.forEach(function (zz) {
        if (skip && skip.indexOf(zz) >= 0) return;
        var d = R.len3(R.sub(zz.z.pos, p));
        if (d < bd) { bd = d; best = zz; }
      });
      return best ? { zz: best, d: bd } : null;
    }

    // 2. the survivors, holding the line
    var guns = ['use_shotgun', 'use_rifle', 'use_smg', 'use_sniper', 'use_pistol'];
    var gi = Math.floor(S.r() * guns.length), sword = false, rocket = D.rocket === false, medic = false;
    function arm(at, i, total) {
      var n = nearestZombie(at);
      var role = { at: at, look: S.dress('survivors'), team: 'survivors', petSet: 'action',
                   pet: S.r() < 0.55 ? true : null };
      if (n && n.d < 8.5 && !sword) {
        sword = true;
        role.action = 'swing'; role.gear = 'use_sword'; role.target = chest(n.zz.z.pos);
        return role;
      }
      if (n && !rocket && (i === 1 || total === 1) && zombies.length > 4) {
        rocket = true;
        // into the thick of the pack, further off
        var far = zombies[Math.min(zombies.length - 1, Math.floor(zombies.length * 0.6))];
        role.action = 'aim'; role.gear = 'use_rocket'; role.target = chest(far.z.pos, 0.6);
        role.rocketAt = far.z.pos;
        return role;
      }
      role.action = 'aim';
      role.gear = guns[gi++ % guns.length];
      role.target = n ? chest(n.zz.z.pos, 0.95) : R.add(at, [0, 3, 12]);
      role.fire = true;
      role.hit = role.target;
      return role;
    }
    var rocketShot = null;
    slots.forEach(function (s, i) {
      var role = arm(s.at, i, slots.length);
      role.key = hero.slots.indexOf(s) >= 0;
      if (role.rocketAt) {
        var dest = role.rocketAt;
        role.after = function (parts, S2) { rocketShot = { from: parts.muzzle || R.add(role.at, [0, 4, 0]), to: R.add(dest, [0, 2, 0]) }; };
      }
      S.actor(role);
    });
    // the threat is part of the picture: the near infected are in the frame
    zombies.forEach(function (zz) {
      if (!zz.front) return;
      S.focus.push(R.add(zz.z.pos, [0, 4.4, 0]));
      S.focus.push(R.add(zz.z.pos, [0, 0.2, 0]));
    });
    [[9, 0], [-9, 0], [0, 9], [0, -9]].forEach(function (d) { S.focus.push(R.add(hero.centre, [d[0], 1, d[1]])); });
    S.frameShot(D.camera || { elev: card ? 26 : 32, fit: true, margin: 0.1 });
    S.people.slice().forEach(function (p) { if (p.key && !S.visible(p)) S.drop(p.owner); });

    // 3. more survivors, back to back with the ones there
    var want = D.count || (card ? 6 : 5);
    var count = function () { return S.people.filter(function (p) { return p.key && p.r > 1.4; }).length; };
    for (var k = 0; k < 12 && count() < want; k++) {
      var z0 = zombies.length ? zombies[0].z.pos : R.add(hero.centre, [0, 0, 20]);
      var away = Math.atan2(hero.centre[0] - z0[0], hero.centre[2] - z0[2]);
      var at = S.spot(hero.centre, 3, 10, { angle: away + (S.r() - 0.5) * 2.4, spread: 1.6, margin: 0.09 });
      if (!at) continue;
      var role = arm(at, 2 + k, 9);
      if (!medic && k === 1 && S.r() < 0.6) {
        // a medic, kit out, patching up the nearest of them
        medic = true;
        var mate = S.people.filter(function (p) { return p.key && p.r > 1.4; })[0];
        if (mate) {
          role = { at: at, look: S.dress('survivors'), action: 'point', gear: 'use_medkit',
                   target: R.add(mate.at, [0, 2, 0]), pet: S.r() < 0.5 ? true : null, petSet: 'action' };
          role.after = function (parts, S2) { S2.add(FX.sparkle(R.add(mate.at, [0, 3.2, 0]), { color: '#8ef2a0', count: 9, seed: 5 })); };
        }
      }
      S.actor(role);
    }

    // 4. the rocket, and where it lands: in the thick of the pack
    if (rocketShot) {
      S.add(FX.rocket(rocketShot.from, rocketShot.to, { at: 0.45, seed: 3 }));
      var bp = S.blastSpot(rocketShot.to, 0, 7, 3, { keyOnly: true, gap: 0.16 });
      if (bp && D.blast !== false) S.add(FX.explosion(R.add(bp, [0, 1.7, 0]), { radius: 3, seed: 7, ground: bp[1] }));
    } else if (zombies.length > 2 && D.blast !== false) {
      var mid = zombies[Math.min(zombies.length - 1, 2)].z.pos;
      var bp2 = S.blastSpot(mid, 0, 8, 2.8, { keyOnly: true, gap: 0.16 });
      if (bp2) S.add(FX.explosion(R.add(bp2, [0, 1.6, 0]), { radius: 2.8, seed: 9, ground: bp2[1] }));
    }
  };
})(window);
