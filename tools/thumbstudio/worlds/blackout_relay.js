/* Blackout Relay: capture the flag, red against blue.  Every map is the
   middle of a run: someone sprinting the other side's flag home under its
   beacon, their team covering them, the defenders opening up on them, a
   rocket landing among them, pets tearing along at their owners' heels. */
(function (global) {
  'use strict';
  var Shoot = global.Shoot, R = global.Rig;
  var TEAM = { red: '#c4281c', blue: '#0d69ac' };
  var NEON = { red: '#ff6a54', blue: '#63c0ff' };

  function relay(scene, shot, opts, extra) {
    extra = extra || {};
    var carried = false;
    scene.teamBattle({
      looks: { red: 'relay_red', blue: 'relay_blue' },
      gear: { red: ['use_rifle', 'use_smg', 'use_shotgun', 'use_rocket', 'use_sniper'],
              blue: ['use_smg', 'use_rifle', 'use_shotgun', 'use_pistol', 'use_rocket'] },
      petSet: 'action',
      count: extra.count,
      blast: extra.blast,
      camera: Object.assign({ elev: 30, fit: true }, extra.camera || {}),
      role: function (role, slot) {
        // the set's flag-holder runs the flag home, the game's way: it floats
        // over them under a beacon in their own colour
        if (carried || !slot || !slot.holding || slot.holding === 'gun' || typeof slot.holding !== 'object') return;
        carried = true;
        role.action = 'run';
        role.fire = false;
        role.gear = 'use_pistol';
        role.yaw = slot.yaw;
        var theirs = role.team === 'red' ? 'blue' : 'red';
        role.after = function (parts, S) {
          S.add(Shoot.FXextra.carried(role.at, TEAM[theirs], NEON[role.team], parts.yaw));
          S.focus.push(R.add(role.at, [0, 11, 0]));
        };
      }
    });
  }
  Shoot.FXextra = Shoot.FXextra || {};
  Shoot.FXextra.carried = function (at, flag, beacon, yaw) {
    return global.FX.carriedFlag(at, flag, beacon, { yaw: yaw || 0 });
  };

  Shoot.Direct.blackout_relay = function (scene, shot, opts) {
    scene.crowdSpec = function (S2, at, i, r) {
      var team = i % 2 ? 'blue' : 'red', c = S2.heroCentre || S2.camera.target;
      return { at: at, look: S2.dress(team === 'red' ? 'relay_red' : 'relay_blue'), gear: i % 2 ? 'use_rifle' : 'use_smg',
               action: r() < 0.5 ? 'run' : 'aim', yaw: Math.atan2(c[0] - at[0], c[2] - at[2]), target: [c[0], c[1] + 3, c[2]], fire: r() < 0.5 };
    };
    relay(scene, shot, opts, scene.direct(shot.id === 'card' ? { count: 10 } : {}));
  };
})(window);
