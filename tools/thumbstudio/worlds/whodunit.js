/* Whodunit: one murderer, one detective, everybody else a suspect.  Every
   map is the moment it all comes out: the masked culprit, knife raised,
   going for a guest; the detective's revolver going off at them; the
   guests scattering or pointing; clues glowing where they were dropped and
   the culprit's footprints glowing behind them; pets in bow ties and
   monocles bolting. */
(function (global) {
  'use strict';
  var Shoot = global.Shoot, R = global.Rig, FX = global.FX;
  // shots by hand: the liner's bridge stand-in is a deck away from the rest,
  // and the deck reads from abeam, the funnels going off behind
  var SHOTS = {
    liner: { skip: [2], centre: [-62, 31, 3], camera: { az: -40, elev: 28, swing: 16, fit: true, margin: 0.1 } },
    // the stage from the front of the stalls, close enough to read faces
    opera: { camera: { elev: 24, fit: true, swing: 10, margin: 0.05 } },
    // the terrace: free to swing round for the lake and away from the wall
    villa: { camera: { elev: 26, fit: true, swing: 34, margin: 0.08 } }
  };

  Shoot.Direct.whodunit = function (S, shot, opts) {
    var card = shot.id === 'card';
    var D = S.direct(SHOTS[shot.id]);
    var slots = S.slots();
    var hero = S.hero(26);
    var people = [];
    // who is who: the culprit and the detective a little apart, guests round
    var guests = Looks.deal(Looks.LOOKS.guests.slice(1), 10, S.r);
    var gi = 0;
    var culprit = slots.length ? slots[slots.length - 1] : null;
    var detective = slots.length > 1 ? slots[0] : null;
    slots.forEach(function (s, i) { people.push({ s: s, role: s === culprit ? 'culprit' : (s === detective ? 'detective' : 'guest') }); });
    [[8, 0], [-8, 0], [0, 8], [0, -8]].forEach(function (d) { S.focus.push(R.add(hero.centre, [d[0], 1, d[1]])); });
    function chest(p) { return R.add(p, [0, 3.3, 0]); }
    var victim = null;
    function cast(p) {
      var s = p.s, key = p.key !== undefined ? p.key : hero.slots.indexOf(s) >= 0;
      if (p.role === 'culprit') {
        var mark = people.filter(function (q) { return q.role === 'guest'; })[0];
        var at = mark ? mark.s.at : R.add(s.at, [4, 0, 4]);
        victim = at;
        return S.actor({ at: s.at, key: key, look: Looks.LOOKS.culprit[Math.floor(S.r() * 2)], gear: 'wd_knife',
                         action: 'swing', target: chest(at), pet: null,
                         after: function (parts, S2) {
                           // footprints, glowing behind the culprit
                           var back = [-Math.sin(parts.yaw), 0, -Math.cos(parts.yaw)];
                           for (var k = 1; k < 6; k++) {
                             var f = R.add(s.at, R.add(R.scale(back, k * 1.7), [(k % 2 ? 0.5 : -0.5) * Math.cos(parts.yaw), 0.06, -(k % 2 ? 0.5 : -0.5) * Math.sin(parts.yaw)]));
                             S2.add([FX.mark({ t: 'box', p: f, s: [0.55, 0.05, 0.95], c: '#ff2a4a', m: 'neon', a: 0.75 - k * 0.1, r: [0, parts.yaw, 0] })]);
                           }
                         } });
      }
      if (p.role === 'detective') {
        var aim = culprit ? chest(culprit.at) : R.add(s.at, [0, 3, 10]);
        return S.actor({ at: s.at, key: key, look: Looks.LOOKS.guests[0], gear: 'wd_revolver', action: 'aim',
                         target: aim, fire: true, color: '#ffe2a0', hit: R.add(aim, [1.4, 0.8, -1.2]),
                         pet: 'luna_dapper' });
      }
      var look = guests[gi++ % guests.length];
      var from = culprit ? culprit.at : hero.centre;
      if (S.r() < 0.5) {
        return S.actor({ at: s.at, key: key, look: look, action: 'run', yaw: Math.atan2(s.at[0] - from[0], s.at[2] - from[2]),
                         pet: S.r() < 0.5 ? true : null, petSet: 'mystery' });
      }
      return S.actor({ at: s.at, key: key, look: look, action: 'point', target: chest(from), pet: S.r() < 0.5 ? true : null, petSet: 'mystery' });
    }
    people.forEach(cast);
    S.frameShot(D.camera || { elev: 30, fit: true, swing: 12 });
    S.people.slice().forEach(function (p) { if (p.key && !S.visible(p)) S.drop(p.owner); });
    var want = D.count || (card ? 6 : 5);
    var count = function () { return S.people.filter(function (p) { return p.key && p.r > 1.4; }).length; };
    for (var k = 0; k < 14 && count() < want; k++) {
      var at = S.spot(hero.centre, 3, 10, { margin: 0.08, dy: 3 });
      if (!at) continue;
      cast({ s: { at: at, yaw: 0 }, role: 'guest', key: true });
    }
    // clues, glowing where they fell
    // (behind the action and clear of every face: a clue is something seen
    // past the people, never a pillar of light across them)
    for (var c = 0; c < 2; c++) {
      var cp = S.blastSpot(hero.centre, 4, 14, 1, { gap: 0.12, keyOnly: true });
      if (cp) S.add(FX.beam(cp, { height: 5, width: 0.5, color: '#ffd27a' }).concat(FX.sparkle(R.add(cp, [0, 0.4, 0]), { color: '#ffd27a', count: 4, radius: 0.6, seed: c + 3 })));
    }
  };
})(window);
