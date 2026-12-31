/* Plunder Bay: the Scarlet Corsairs and the Azure Buccaneers hauling
   treasure.  Every map is a raid: somebody running a chest home in both
   arms (gold spilling), blades out, pistols cracking, a cannonball on its
   way in and another landing, pets in sailor tops at their heels. */
(function (global) {
  'use strict';
  var Shoot = global.Shoot, R = global.Rig, FX = global.FX;

  Shoot.Direct.plunder_bay = function (S, shot, opts) {
    S.crowdSpec = function (S2, at, i, r) {
      var team = i % 2 ? 'blue' : 'red', c = S2.heroCentre || S2.camera.target;
      return { at: at, look: S2.dress(team === 'red' ? 'pirate_red' : 'pirate_blue'), gear: i % 3 ? 'use_sword' : 'pb_chest',
               action: i % 3 ? 'run' : 'carry', yaw: Math.atan2(c[0] - at[0], c[2] - at[2]) + (r() - 0.5) };
    };
    var card = shot.id === 'card';
    var D = S.direct();
    var chest = false;
    S.teamBattle({
      looks: { red: 'pirate_red', blue: 'pirate_blue' },
      gear: { red: ['use_sword', 'use_pistol', 'use_jl26_long_rifle', 'use_ea26_court_rapier'],
              blue: ['use_pistol', 'use_sword', 'use_jl26_long_rifle', 'use_ea26_court_rapier'] },
      petSet: 'pirate',
      color: '#fff0c0',
      count: D.count || (card ? 9 : 7),
      blast: D.blast,
      blastSize: 2.8,
      camera: Object.assign({ elev: 30, fit: true }, D.camera || {}),
      role: function (role, slot, i) {
        // the treasure, in both arms, running for home
        if (!chest && (role.action === 'run' || (slot && slot.holding && slot.holding !== 'gun' && typeof slot.holding === 'object'))) {
          chest = true;
          role.action = 'carry';
          role.gear = S.r() < 0.25 ? 'pb_idol' : 'pb_chest';
          role.fire = false;
          role.after = function (parts, S2) {
            S2.add(FX.coins(R.add(role.at, [0, 3.6, 0]), { count: 10, radius: 1.6, seed: 21 }));
          };
          return;
        }
        // blades: a swing at whoever is closest
        if ((role.gear === 'use_sword' || role.gear === 'use_ea26_court_rapier') && role.target) {
          role.action = 'swing'; role.fire = false;
        }
      }
    });
    // a cannonball on its way in
    var foes = S.people.filter(function (p) { return p.key && p.r > 1.4; });
    if (foes.length > 1) {
      var a = foes[0].at, b = foes[foes.length - 1].at;
      var from = R.add(R.lerp3(a, b, -0.6), [0, 6, 0]), to = R.add(R.lerp3(a, b, 0.5), [0, 0, 0]);
      var mid = R.lerp3(from, to, 0.6);
      if (S.inFrame(R.add(mid, [0, 6, 0]), 0.1) && S.clearOf(R.add(mid, [0, 6, 0]), 0.1, true)) {
        S.add(FX.cannonball(from, to, { at: 0.62, arc: 10, seed: 5 }));
      }
    }
  };
})(window);
