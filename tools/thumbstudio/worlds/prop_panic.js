/* Prop Panic: hide and seek, where the hiders are the furniture.  Every map
   is the hunt: seekers sweeping the room with prop poppers (a yellow pop
   landing on a teapot that is not a teapot), a glitter bomb going off over
   a suspicious lamp, a hider caught -- confetti and gold cubes bursting out
   of it -- and the seekers' pets nosing about.  (The hiders are the set's
   own props, exactly as the game draws a hider: just the prop.) */
(function (global) {
  'use strict';
  var Shoot = global.Shoot, R = global.Rig, FX = global.FX;
  var POP = '#ffd23a';

  Shoot.Direct.prop_panic = function (S, shot, opts) {
    var card = shot.id === 'card';
    var D = S.direct();
    var slots = S.slots();
    var hiders = S.env.hiders.slice();
    var team = (shot.id.length % 2) ? 'seek_blue' : 'seek_red';
    var centre = hiders.length ? hiders[0].at : (slots.length ? slots[0].at : S.camera.target);
    if (slots.length) {
      var c = [0, 0, 0];
      slots.forEach(function (s) { c = R.add(c, s.at); });
      centre = R.lerp3(R.scale(c, 1 / slots.length), centre, 0.5);
    }
    if (D.centre) centre = D.centre;
    var tools = ['pp_popper', 'pp_glitter', 'pp_popper', 'pp_sniff'];
    var ti = 0, found = false, glitter = false;
    function target(at) {
      var h = hiders.length ? hiders[Math.floor(S.r() * hiders.length)] : null;
      return h ? R.add(h.at, [0, 1.4, 0]) : R.add(at, [Math.sin(S.r() * 6) * 8, 1.2, Math.cos(S.r() * 6) * 8]);
    }
    function seeker(at, yaw, key) {
      var tool = tools[ti++ % tools.length];
      var aimAt = target(at);
      var role = { at: at, key: key, look: S.dress(team), gear: tool, target: aimAt, petSet: 'action',
                   pet: S.r() < 0.5 ? true : null };
      if (tool === 'pp_popper') {
        role.action = 'aim'; role.fire = true; role.hit = aimAt; role.color = POP;
        if (!found && hiders.length) {
          // the pop that finds one: confetti and gold cubes burst out of it
          found = true;
          role.after = function (parts, S2) {
            S2.add(FX.confetti(R.add(aimAt, [0, 1, 0]), { count: 46, radius: 3.2, seed: 9 }));
            S2.add(FX.confetti(R.add(aimAt, [0, 1.6, 0]), { count: 14, radius: 2.4, seed: 4, colors: [POP, '#ffe58a'] }));
          };
        }
      } else if (tool === 'pp_glitter') {
        role.action = 'throwing';
        if (!glitter) {
          glitter = true;
          role.after = function (parts, S2) { S2.add(FX.glitter(R.add(aimAt, [0, 1.6, 0]), { radius: 2.6, seed: 6 })); };
        }
      } else {
        role.action = 'point';
      }
      return role;
    }
    slots.forEach(function (s) { S.actor(seeker(s.at, s.yaw, true)); });
    hiders.forEach(function (h) { S.focus.push(R.add(h.at, [0, 1.5, 0])); });
    [[7, 0], [-7, 0], [0, 7], [0, -7]].forEach(function (d) { S.focus.push(R.add(centre, [d[0], 1, d[1]])); });
    S.frameShot(Object.assign({ elev: 30, fit: true, swing: 10 }, D.camera || {}));
    S.people.slice().forEach(function (p) { if (p.key && !S.visible(p)) S.drop(p.owner); });
    var want = D.count || (card ? 4 : 3);
    var count = function () { return S.people.filter(function (p) { return p.key && p.r > 1.4; }).length; };
    for (var k = 0; k < 14 && count() < want; k++) {
      var at = S.spot(centre, 4, 11, { margin: 0.08, dy: 3 });
      if (at) S.actor(seeker(at, 0, true));
    }
    // a hider on the move: a scuff of dust where a prop just shuffled
    if (hiders.length > 1) S.add(FX.dust(hiders[1].at, [1, 0, 0], { seed: 3, color: '#e8dcc8' }));
  };
})(window);
