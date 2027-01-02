/* Rail Rivals: the Crimson Line and the Bluebird Express racing their carts
   to the terminus, fighting over the track with their own hotbars. */
(function (global) {
  'use strict';
  var S = global.Shoot;
  S.Direct.rail_rivals = function (scene, shot, opts) {
    scene.crowdSpec = function (S2, at, i, r) {
      var team = i % 2 ? 'blue' : 'red', c = S2.heroCentre || S2.camera.target;
      return { at: at, look: S2.dress(team === 'red' ? 'rail_red' : 'rail_blue'), gear: i % 2 ? 'use_rifle' : 'use_smg',
               action: r() < 0.5 ? 'run' : 'aim', yaw: Math.atan2(c[0] - at[0], c[2] - at[2]), target: [c[0], c[1] + 3, c[2]], fire: r() < 0.5 };
    };
    var D = scene.direct();
    scene.teamBattle({
      looks: { red: 'rail_red', blue: 'rail_blue' },
      gear: { red: ['use_rifle', 'use_shotgun', 'use_smg', 'use_rocket'],
              blue: ['use_smg', 'use_rifle', 'use_pistol', 'use_shotgun'] },
      petSet: 'action',
      count: D.count,
      blast: D.blast,
      camera: Object.assign({ elev: 30, fit: true }, D.camera || {})
    });
  };
})(window);
