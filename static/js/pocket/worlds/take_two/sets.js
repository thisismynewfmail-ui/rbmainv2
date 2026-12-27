/* TAKE TWO! -- the sets: all sixteen films, three scenes each, undressed.

   What stands where, what each shot asks for, and a cut that does it.  Every
   one of these scenes has been finished, with these very numbers, by the cut
   written under it (node tools: see "how to test" in take_two.js), so nothing
   that is solid may be moved, added or taken away here without proving the
   scene again.  Dressing -- everything with no weight in it -- is the maps'
   business, and there is no limit to that.

   A shot:  the test (see f.shot in film.js) and, for its card,
     on   the thing it is about: the id of a thing or a zone, or a picture of
          the card's own: 'yous' 'five' 'bricks' 'cake' 'glass' 'splash'
     how  the badge: 'burst' break it, 'drop' knock it over or down, 'hand' get
          there, 'ring' hit it, 'clock' at the same time, 'two' it takes two
   The last shot of a scene is its star shot.
   cut:  [degrees, pull, cue, tap, hold] a take                              */
(function (global) {
  'use strict';
  var PK = global.PK;
  var TT = PK.TT = PK.TT || {};
  var S = TT.SETS = {};

  // ======================================================== 1. Sir Cardboard
  S.sir_cardboard = { stunt: 'slam', scenes: [
    { name: 'The Drawbridge', par: 2,
      build: function (f) {
        TT.flap(f, 'gate', 1, 0.5, 8.6, 1); f.slab(0.5, 14, 11.5); f.wall(13.7, 5.5, 0.6, 11);
        f.put('balsa', 11.6, 4.7, 3.4, 9.4, { id: 'pinata' });
        for (var i = 0; i < 4; i++) f.put('foam', 2 + i * 3.4, 12.5, 2, 2);
        f.pile('card', 10.5, 13.5, 3, 3, 3); f.pile('card', 3.6, 13.5, 3, 3, 4);
        f.put('card', 3.6, 26.2, 2.4, 1.4, { id: 'crown' }); f.pile('card', 7.2, 13.5, 2, 2, 2);
        f.nooger(-11, 45);
      },
      shots: [{ q: 'drop:gate', on: 'gate', how: 'drop' }, { both: ['drop:gate', 'smash:pinata'], win: 9, diff: true, on: 'pinata', how: 'two' }],
      cut: [[16.8, 0.64, 0], [21.2, 0.56, 0.78]] },
    { name: 'The Banana Tower', par: 2,
      build: function (f) {
        f.tower(3, 0, 5, { w: 7, h: 5, leg: 1.6, mat: 'foam' });
        for (var i = 0; i < 4; i++) f.put('crate', 3, 1.5 + i * 5, 3, 3);
        f.ball('rubber', 3, 26.6, 1.6, { id: 'duck', re: 0.35 });
        f.zones.pool = { x0: 7, y0: -1, x1: 15, y1: 5, id: 'pool' }; f.wall(7.3, 0.5, 0.6, 1);
        splash(f, 'duck', 'pool', 'duck_pool', 150);
      },
      shots: [{ count: 'knock:', n: 6, on: 'bricks', how: 'drop' }, { q: 'in:duck_pool', on: 'duck', how: 'drop' }, { q: 'airborne:2', on: 'yous', how: 'clock' }],
      cut: [[65, 0.86, 0], [46.6, 0.84, 0]] },
    { name: 'The Dragon', par: 3,
      build: function (f) {
        f.pile('foam', -1, 0, 2.4, 3, 2); f.pile('foam', 9, 0, 2.4, 3, 2); f.put('foam', 4, 7.25, 15.4, 2.5, { m: 6, id: 'belly' });
        TT.flap(f, 'wing', -3, 9, 11, 1);
        f.pile('foam', 0.8, 8.5, 2.4, 3, 4); f.put('crate', 1.4, 22, 5, 3, { id: 'lefty', brk: 0 });
        f.pile('foam', 10.4, 8.5, 2.4, 3, 5); f.put('crate', 10.6, 25, 4.6, 3, { id: 'righty', brk: 0 });
        f.pile('card', 4, 0, 2, 2, 2); f.pile('card', 5.6, 8.5, 2, 1.6, 3); f.put('foam', 13, 1, 2, 2);
      },
      shots: [{ q: 'knock:lefty', on: 'lefty', how: 'drop' }, { q: 'knock:righty', on: 'righty', how: 'drop' }, { q: 'gag:airfive', on: 'five', how: 'two' }],
      cut: [[80, 0.7, 0], [74.6, 1, 0.56], [54, 0.8, 1]] }
  ] };

  // ============================================== 2. The House That Missed
  S.house_missed = { stunt: 'glide', scenes: [
    { name: 'Moving Day', par: 2,
      build: function (f) {
        TT.front(f, 'house', -2.5, 23, [[9, 16]], 1, { strut: [-4.6, 14, 2.6, 2.6] }); TT.cement(f, 7, 13, 0);
        f.pile('foam', 1.6, 0, 2.2, 2, 3); f.pile('crate', 4.6, 0, 2.4, 2.4, 2);
      },
      shots: [{ q: 'get:mark1', on: 'mark1', how: 'hand' }, { q: 'drop:house', on: 'house_x', how: 'drop' }, { both: ['drop:house', 'gag:house'], win: 3, diff: true, on: 'house', how: 'two' }],
      cut: [[46.6, 0.84, 0, 0.16, 0.6], [56.7, 0.56, 0]] },
    { name: 'Two Houses', par: 2,
      build: function (f) {
        TT.front(f, 'left', -4.5, 17, [[7, 13.5]], 1, { strut: [-6.4, 12, 2.4, 2.4] });
        TT.front(f, 'right', 13.5, 21, [[5, 11.5]], -1, { strut: [11.2, 17.5, 2.8, 2.8] });
        TT.cement(f, 2.5, 8.5, 0); f.pile('foam', -1.6, 0, 2, 2, 4); f.pile('foam', 10.4, 0, 1.8, 2, 3);
      },
      shots: [{ q: 'gag:left', on: 'left_x', how: 'hand' }, { q: 'gag:right', on: 'right_x', how: 'hand' }, { both: ['gag:left', 'gag:right', 'drop:right'], win: 4, diff: true, on: 'mark1', how: 'two' }],
      cut: [[48.5, 0.56, 0], [24.6, 0.91, 0.98]] },
    { name: 'The Big One', par: 2,
      build: function (f) {
        TT.front(f, 'hotel', -6, 25, [[5, 11], [14.5, 20.5]], 1, { strut: [-7.9, 17, 2.6, 3], dur: 1.8 });
        TT.cement(f, -0.8, 4.8, 0); TT.cement(f, 8.7, 14.3, 0);
        f.pile('foam', 6.8, 0, 2.4, 2.2, 5); f.pile('crate', -3, 0, 2.2, 2.2, 2); f.nooger(-13.6, 22);
      },
      shots: [{ any: ['get:mark1', 'get:mark2'], on: 'mark1', how: 'hand' }, { q: 'drop:hotel', on: 'hotel_x', how: 'drop' }, { q: 'gag:hotel:all2', on: 'hotel', how: 'two' }],
      cut: [[49.7, 0.39, 0], [22.7, 0.57, 0]] }
  ] };

  // ============================================== 3. A Slice of the Action
  S.slice_action = { stunt: 'drill', scenes: [
    { name: 'Going In', par: 2,
      build: function (f) {
        TT.cake(f, -4, 0, 2, ['..ccccc..', '..sssss..', '..sjjjs..', '.cccccccc', '.ssssssss', '.sshhhhss', '.ssh..hss', '.ssh..hss', '.sshhhhss', 'ccccccccc', 'sssssssss', 'sjjjjjjjs', 'sssssssss', 'sssssssss']);
        f.put('glass', 5, 14, 2.4, 2.4, { id: 'ring', type: 0, brk: 3, cost: 0 });
        f.put('foam', 3.6, 29.5, 1, 3, { id: 'bride' }); f.put('foam', 6.4, 29.5, 1, 3, { id: 'groom' }); f.nooger(11, 5);
      },
      shots: [{ count: 'dig:', n: 14, on: 'cake', how: 'burst' }, { q: 'dig:h', on: 'choc', how: 'hand' }, { both: ['dig:h', 'smash:ring'], win: 4, diff: true, on: 'ring', how: 'two' }],
      cut: [[47, 0.35, 0, 0.33], [78.5, 0.99, 0.53, 0.86]] },
    { name: 'All the Way Through', par: 2,
      build: function (f) {
        TT.cake(f, -2, 0, 2, ['..cccc..', '..ssss..', '..sjjs..', '.cccccc.', '.ssssss.', '.sjjjjs.', '.ssssss.', 'cccccccc', 'ssssssss', 'ssjjjjss', 'ssssssss', 'tttttttt', 'tttttttt']);
        f.zone('out', 12.6, 4, 15.2, 22);
        f.put('foam', 6, 27.5, 1, 3, { id: 'bride' }); f.put('foam', 1.2, 23.3, 0.7, 2.6); f.put('foam', 10.8, 23.3, 0.7, 2.6);
        f.every(function () {
          if (f.flags.hf || !f.hits['five:five']) return;
          var l = f.ev.filter(function (e) { return e.type === 'five'; }), e = l[l.length - 1];
          if (e.x > -1 && e.x < 13 && e.y < 26 && e.y > 3) { f.flags.hf = 1; f.emit('gag', 'cakefive', e.by, e.x, e.y); }
        });
      },
      shots: [{ count: 'dig:', n: 30, on: 'cake', how: 'burst' }, { q: 'get:out', on: 'out', how: 'hand' }, { q: 'gag:cakefive', on: 'five', how: 'two' }],
      cut: [[17.7, 0.93, 0, 0.71], [77.1, 0.57, 0.94, 1.9]] },
    { name: 'The Top Tier', par: 2,
      build: function (f) {
        TT.cake(f, -5, 0, 2, ['.cccccccc.', '.ssssssss.', '.sjjjjjjs.', 'cccccccccc', 'ssssssssss', 'sshhhhhhss', 'ssssssssss', 'jjjjjjjjjj', 'ssssssssss']);
        var c1 = f.put('balsa', -2.2, 24, 2, 12, { id: 'cane1', type: 0, brk: 9 }), c2 = f.put('balsa', 12.2, 24, 2.2, 12, { id: 'cane2', type: 0, brk: 9 });
        var T = f.kin('foam', 5, 27, 12, 6, { id: 'tier' }), n = 0;
        f.put('foam', 3.6, 31.5, 1, 3, { id: 'bride' }); f.put('foam', 6.4, 31.5, 1, 3, { id: 'groom' }); f.put('crate', 5, 19.5, 5, 3, { id: 'custard' });
        c1.data.onbreak = c2.data.onbreak = function () {
          n++;
          f.tween(T, n === 1 ? { da: c1.dead ? 0.24 : -0.24, dur: 0.4, dy: -1 } : { dy: -4.6, da: -T.a, dur: 0.45 });
          if (n === 2) f.after(0.45, function () { f.emit('drop', 'tier', -1, 5, 22, 200); f.shock(5, 20, 14, 26, -1); });
        };
      },
      shots: [{ q: 'smash:cane1', on: 'cane1', how: 'burst' }, { q: 'smash:cane2', on: 'cane2', how: 'burst' }, { both: ['smash:cane1', 'smash:cane2'], win: 1.6, diff: true, on: 'tier', how: 'clock' }],
      cut: [[79.2, 0.9, 0], [64, 1, 1.8]] }
  ] };

  // ===================================================== 4. The Enormous Me
  S.enormous_me = { stunt: 'slam', sizes: [0.7, 1.0, 1.45, 2.0, 2.7], scenes: [
    { name: 'Breakfast City', par: 3,
      build: function (f) {
        f.wall(10.2, 22, 9.6, 2); f.wall(13.6, 25.6, 2.2, 5.2); f.wall(10.2, 32.2, 9.6, 8); f.bell('bell', 8, 25.4, 1.4); f.wall(13.9, 10.5, 1.2, 21);
        f.put('steel', -1.6, 7.5, 5, 15, { id: 'bank', m: 130, pts: 150 });
        f.pile('foam', -5.4, 0, 1.6, 2.4, 2); f.put('foam', 7, 37.6, 2, 2.8); f.put('foam', 12, 37.6, 2, 2.8);
        f.pile('card', 3, 0, 1.8, 2, 3); f.pile('card', 6, 0, 1.8, 2.2, 2); f.pile('foam', 9, 0, 2, 2.4, 3); f.pile('card', 11.8, 0, 1.6, 2, 2);
      },
      shots: [{ q: 'ring:bell', on: 'bell', how: 'ring' }, { q: 'knock:bank', on: 'bank', how: 'drop' }, { both: ['ring:bell', 'knock:bank'], win: 2.0, diff: true, on: 'yous', how: 'clock' }],
      cut: [[68.3, 0.53, 0], [63.5, 0.56, 0.26], [40.7, 0.88, 0.53]] },
    { name: 'Three Beds', par: 3,
      build: function (f) {
        function bed(n, x0, y, h, roof) {
          var b = f.wall((x0 - 2.2 + 15) / 2, y - 0.5, 17.2 - x0, 1, { mat: 'mat', id: 'cot' + n });
          b.re = 0;
          f.wall((x0 + 15) / 2, y + h + roof / 2, 15 - x0, roof); f.zone('bed' + n, x0 + 0.6, y, 15, y + h);
          b.data.hit = function (f2, Y) { if (!Y.data.inbed && Y.x > x0 + 0.6) { Y.data.inbed = true; f.after(0, function () { Y.vx *= 0.25; Y.vy *= 0.1; Y.w *= 0.2; }); } };
        }
        bed(3, 2, 5, 7.6, 1.8); bed(1, 4.5, 15.4, 4.6, 3); bed(2, 6.5, 24, 6.2, 5); f.pile('foam', -6, 0, 2, 3, 1);
        for (var i = 0; i < 4; i++) f.pile('foam', 7.6 + i * 2, 35.2, 1.5, 2.4, 1 + i % 2);
        f.nooger(11.6, 1.6);
        f.every(function () {
          var m = [1, 2, 3].filter(function (k) { var q = f.zones['bed' + k]; return f.yous.some(function (Y) { return Y.x > q.x0 && Y.x < q.x1 && Y.y > q.y0 && Y.y < q.y1; }); }).length;
          if (m > (f.flags.m || 0)) { for (var j = (f.flags.m || 0) + 1; j <= m; j++) f.emit('gag', 'beds' + j, -1, 9, 18, 100 * j); f.flags.m = m; }
        });
      },
      shots: [{ q: 'get:bed1', on: 'bed1', how: 'hand' }, { q: 'get:bed2', on: 'bed2', how: 'hand' }, { q: 'gag:beds3', on: 'bed3', how: 'two' }],
      cut: [[55, 0.45, 0], [65.5, 0.63, 0.2], [18, 1, 0.2]] },
    { name: 'The Duck Wins', par: 3,
      build: function (f) {
        f.slab(-1.5, 6.5, 9); f.wall(-1, 9.3, 0.6, 0.6); f.wall(5.4, 9.3, 0.6, 0.6);
        f.ball('rubber', 1.8, 12.2, 3.2, { id: 'duck', m: 90, re: 0.2, fr: 0.9 }); f.put('foam', 1.8, 16.2, 2.2, 1.6, { id: 'crown' });
        f.zones.bath = { x0: 6.8, y0: -1, x1: 15, y1: 7, id: 'bath' }; splash(f, 'duck', 'bath', 'duck_bath', 300);
        f.pile('crate', 0.4, 0, 2.6, 2.6, 3, { brk: 0 }); f.pile('crate', 4.6, 0, 2.6, 2.6, 3, { brk: 0 });
        f.bell('siren', 11, 31, 1.6); f.slab(9, 15, 21); f.pile('foam', 12.6, 21, 2, 2.6, 3); f.pile('foam', 10, 21, 1.4, 2, 2);
      },
      shots: [{ q: 'knock:crown', on: 'crown', how: 'drop' }, { q: 'in:duck_bath', on: 'duck', how: 'drop' }, { both: ['in:duck_bath', 'ring:siren'], win: 1.5, diff: true, on: 'siren', how: 'clock' }],
      cut: [[73.2, 0.97, 0], [70.2, 0.51, 3], [38.4, 0.86, 0.85]] }
  ] };

  // =========================================================== 5. Stuck at B7
  S.stuck_b7 = { stunt: 'burst', solve: { lo: 40, hi: 112 }, scenes: [
    { name: 'Coin In', par: 2, sling: { x: -8, y: 4.5 },
      build: function (f) {
        TT.shelf(f, 'A', -2.5, 14, 14); TT.shelf(f, 'B', -2.5, 14, 26); f.wall(14.3, 26, 0.8, 26); TT.keypad(f, 'A', -14.2, 18, 2.2);
        for (var i = 0; i < 3; i++) f.put('card', 0.2 + i * 4.4, 16.8, 2.6, 5.6, { id: 'crisps' + i });
        for (i = 0; i < 4; i++) f.put('foam', 0.2 + i * 3.6, 28.5, 1.8, 5);
        f.nooger(-13.8, 2.2); TT.catcher(f, 'tray', -14, -1, -3, 3.4);
      },
      shots: [{ q: 'ring:A', on: 'A', how: 'ring' }, { q: 'in:tray', on: 'crisps0', how: 'drop' }, { both: ['ring:A', 'ride:A'], win: 3, diff: true, on: 'shelfA', how: 'two' }],
      cut: [[72, 0.42, 0], [112, 0.7, 1.5]] },
    { name: 'Stuck', par: 2, sling: { x: -8, y: 4.5 },
      build: function (f) {
        TT.shelf(f, 'A', -2.5, 14, 12); TT.shelf(f, 'B', -2.5, 14, 24); TT.shelf(f, 'C', -2.5, 14, 35); f.wall(14.3, 26, 0.8, 26);
        TT.keypad(f, 'A', -14.2, 14, 1.6); TT.keypad(f, 'B', -14.2, 27, 2.2);
        var i;
        for (i = 0; i < 3; i++) f.put('card', 0.4 + i * 4.4, 14.8, 2.6, 5.6, { id: 'crisps' + i });
        for (i = 0; i < 3; i++) f.ball('steel', 1 + i * 4, 36.6, 1.5, { m: 1.6, fr: 0.6, id: 'can' + i });
        var bar = f.put('foam', -1.2, 27, 2, 6, { id: 'b7', type: 0, m: 2 });
        for (i = 0; i < 3; i++) f.put('foam', 2.6 + i * 3.4, 27, 2, 6);
        bar.data.hit = function (f2, Y, O, vn) {
          if (bar.type === 0 && vn > 6 && f.ids.shelfB.data.on > f.t) f.after(0, function () {
            bar.setType(1); bar.sleep = false; bar.vx = -9; bar.vy = 5; bar.w = 3; f.w.cells = null; bar.by = Y.data.you;
            f.emit('drop', 'b7', Y.data.you, bar.x, bar.y, 200);
          });
        };
        TT.catcher(f, 'tray', -14, -1, -3, 3.4);
      },
      shots: [{ q: 'ring:B', on: 'B', how: 'ring' }, { q: 'in:tray', on: 'crisps0', how: 'drop' }, { both: ['ring:B', 'drop:b7'], win: 3, diff: true, on: 'b7', how: 'two' }],
      cut: [[101.6, 0.51, 0], [82.3, 0.58, 0.37]] },
    { name: 'Tilt', par: 2, sling: { x: -8, y: 4.5 },
      build: function (f) {
        var ids = ['A', 'B', 'C'], ys = [12, 23, 34], i;
        ids.forEach(function (q, k) { TT.shelf(f, q, -2.5, 14, ys[k]); TT.keypad(f, q, -14.2, ys[k] + 3, 1.3); });
        f.wall(14.3, 26, 0.8, 30);
        for (i = 0; i < 4; i++) f.put('card', 0.2 + i * 3.6, 14.5, 2.4, 5, { id: 'crisps' + i });
        for (i = 0; i < 4; i++) f.put('foam', 0 + i * 3.4, 25.5, 2, 5);
        for (i = 0; i < 4; i++) f.ball('steel', 0.2 + i * 3.6, 35.5, 1.5, { m: 1.6, fr: 0.6, id: 'can' + i });
        TT.catcher(f, 'tray', -14, -1, -3, 3.4, null, 60);
        f.every(function () {
          if (f.flags.tilt) return;
          var on = ids.filter(function (q) { return (f.hits['ring:' + q] || []).some(function (t) { return f.t - t < 2.5; }); }), who = {};
          if (on.length < 3) return;
          ids.forEach(function (q) { var w = f.who['ring:' + q]; who[w[w.length - 1]] = 1; });
          if (Object.keys(who).length > 1) { f.flags.tilt = 1; f.emit('drop', 'jackpot', -1, 0, 22, 300); ids.forEach(function (q) { f.shelves[q].data.run(-1, 3); }); }
        });
      },
      shots: [{ q: 'ring:C', on: 'C', how: 'ring' }, { count: 'in:tray', n: 3, on: 'crisps0', how: 'drop' }, { q: 'drop:jackpot', on: 'B', how: 'clock' }],
      cut: [[99.4, 0.91, 0], [107.8, 0.96, 0.22, 0.35]] }
  ] };

  // =============================================== 6. Moustache of Betrayal
  S.moustache = { stunt: 'turn', twin: true, scenes: [
    { name: 'The Reunion', par: 2,
      build: function (f) {
        f.bell('bellL', -5.5, 27, 1.5); f.bell('bellR', 5.5, 17, 1.5); f.tower(0, 0, 2, { w: 6, h: 5, leg: 1.4 });
        f.put('glass', 0, 12, 2, 4, { id: 'vase' }); f.slab(-14, -9.5, 20); f.slab(9.5, 14, 20);
        f.pile('foam', -12, 20, 2.4, 3, 3); f.pile('foam', 12, 20, 2.4, 3, 3); f.nooger(12.4, 36);
      },
      shots: [{ q: 'five:five', on: 'five', how: 'two' }, { q: 'smash:vase', on: 'vase', how: 'burst' }, { both: ['ring:bellL', 'ring:bellR'], win: 1.0, diff: true, on: 'bellL', how: 'clock' }],
      cut: [[56.2, 0.85, 0], [76.6, 0.8, 2.06]] },
    { name: 'The Will', par: 4,
      build: function (f) {
        f.wall(0, 11, 1.2, 22);
        var dl = f.kin('foam', -3.4, 25.2, 5.6, 1, { id: 'lidL' }), dr = f.kin('foam', 3.4, 13.2, 5.6, 1, { id: 'lidR' });
        function slide(b, way) { return function () { f.tween(b, { dx: 6 * way, dur: 0.4 }); f.after(2.4, function () { f.tween(b, { dx: -6 * way, dur: 0.4 }); }); }; }
        f.button('btnR', 13.8, 12, 1.4, 4, slide(dl, -1)); f.button('btnL', -13.8, 26, 1.4, 4, slide(dr, 1));
        f.wall(-6.4, 22, 0.8, 5.4); f.wall(6.4, 10, 0.8, 5.4); f.slab(-6.4, 0, 19.8); f.slab(0, 6.4, 7.8);
        f.put('glass', -3.2, 21, 2.4, 2.4, { id: 'will', type: 0, brk: 3, cost: 0 }); f.put('glass', 3.2, 9, 2.4, 2.4, { id: 'jewels', type: 0, brk: 3, cost: 0 });
        f.pile('foam', -8.5, 0, 2, 3, 3); f.pile('foam', 8.5, 0, 2, 3, 3);
      },
      shots: [{ any: ['ring:btnL', 'ring:btnR'], on: 'btnL', how: 'ring' }, { any: ['smash:will', 'smash:jewels'], on: 'will', how: 'hand' }, { all: ['smash:will', 'smash:jewels'], on: 'jewels', how: 'two' }],
      cut: [[85.7, 0.725, 0], [82.7, 0.37, 0.4], [96, 0.85, 1.1], [104, 0.3, 1.2]] },
    { name: 'The Wedding', par: 2,
      build: function (f) {
        f.put('balsa', -7.5, 28, 2.4, 2.4, { id: 'knotL', type: 0 }); f.put('balsa', 7.5, 28, 2.4, 2.4, { id: 'knotR', type: 0 });
        var ch = f.put('steel', 0, 26, 9, 2.4, { id: 'chandelier', m: 40, fr: 0.4 });
        var a = f.w.rope(null, ch, -7.5, 38, -3.5, 27.2, 11.6), b = f.w.rope(null, ch, 7.5, 38, 3.5, 27.2, 11.6);
        f.ropes = [a, b];
        f.ids.knotL.data.onbreak = function () { a.dead = true; ch.wake(); f.w.wakeAround(ch); };
        f.ids.knotR.data.onbreak = function () { b.dead = true; ch.wake(); f.w.wakeAround(ch); };
        f.put('crate', 0, 2, 8, 4, { id: 'cake1', brk: 20 }); f.put('crate', 0, 6, 6, 4, { id: 'cake2', brk: 18 }); f.put('crate', 0, 9.5, 4, 3, { id: 'cake3', brk: 16 });
        [-1, 1].forEach(function (q) { f.pile('foam', q * 6.6, 0, 1.6, 2.6, 4); f.put('glass', q * 6.6, 11.6, 1.4, 2.4); });
        f.every(function () { if (!f.flags.ch && ch.y < 14) { f.flags.ch = 1; f.emit('drop', 'chandelier', ch.by, ch.x, ch.y, 200); } });
      },
      shots: [{ q: 'drop:chandelier', on: 'chandelier', how: 'drop' }, { q: 'smash:cake1', on: 'cake1', how: 'burst' }, { both: ['drop:chandelier', 'five:five'], win: 0.8, diff: true, on: 'five', how: 'clock' }],
      cut: [[77.5, 1, 0], [45.3, 0.42, 1.39]] }
  ] };

  // ======================================================== 7. Auntie Gravity
  function cottage(f) { f.wall(4.5, 37, 22, 2); f.wall(-6.2, 33.8, 0.8, 5); }
  S.auntie_gravity = { stunt: 'bounce', scenes: [
    { name: 'Tea Is Upstairs', par: 2,
      build: function (f) {
        cottage(f); f.button('bell', -2.5, 17, 2.6, 2.6, TT.flipper(f, 2.4)); f.slab(4.5, 11.5, 4);
        f.ball('foam', 8, 5.3, 1.3, { id: 'teapot', m: 2 }); f.wall(8, 32, 7, 0.8);
        f.zone('ceiling', -6, 29, 15, 36); TT.arrive(f, 'teapot', 4.4, 27.5, 11.6, 31.8, 'tea');
        [5.2, 6.2, 10, 11].forEach(function (x) { f.put('foam', x, 4.5, 0.8, 1); });
        f.put('crate', 0.5, 1.5, 3, 3, { brk: 0 }); f.pile('foam', 13.2, 0, 2, 2.6, 4); f.pile('foam', -3.6, 0, 1.6, 1, 4); f.ball('foam', 2.8, 0.8, 0.8);
      },
      shots: [{ q: 'ring:bell', on: 'bell', how: 'ring' }, { q: 'in:tea', on: 'teapot', how: 'drop' }, { both: ['ring:bell', 'get:ceiling'], win: 2.4, diff: true, on: 'ceiling', how: 'two' }],
      cut: [[59, 0.57, 0], [50.7, 0.94, 0.25]] },
    { name: 'The Goldfish Moves House', par: 2,
      build: function (f) {
        cottage(f); f.slab(-1.5, 3.6, 18); f.slab(9.2, 15, 18);
        var tg = TT.flipper(f, 0, true);
        f.button('bellA', -3.4, 11, 2.4, 2.4, tg); f.button('bellB', 0, 27, 2.4, 2.4, tg); f.wall(8.5, 33.4, 14, 0.8, { a: 0.2 });
        f.ball('rubber', 6.4, 1.6, 1.6, { id: 'bowl', m: 3, re: 0.15 }); TT.arrive(f, 'bowl', -2, 19, 15, 36, 'up');
        f.every(function () {
          var b = f.ids.bowl;
          if (!f.flags.safe && !f.flags.up && b.y > 18.5 && b.y < 21 && b.x > 9 && b.vx * b.vx + b.vy * b.vy < 9) { f.flags.safe = 1; f.emit('in', 'safe', b.by, b.x, b.y, 200); }
        });
        [11, 13].forEach(function (x) { f.put('foam', x, 20, 1.4, 4); });
        f.put('crate', 1, 19.5, 2.4, 3, { brk: 0 }); f.pile('crate', 12.4, 0, 2.6, 2.6, 3, { brk: 0 }); f.pile('foam', 2, 0, 2, 1.2, 4); f.nooger(-4.6, 34.6);
      },
      shots: [{ any: ['ring:bellA', 'ring:bellB'], on: 'bellA', how: 'ring' }, { q: 'in:up', on: 'bowl', how: 'drop' }, { both: ['up:gravity', 'down:gravity', 'in:safe'], win: 8, diff: true, on: 'bellB', how: 'two' }],
      cut: [[60, 0.4, 0], [60, 0.4, 2.4]] },
    { name: 'Dinner for Three', par: 3,
      build: function (f) {
        cottage(f); f.button('bell', 2, 22, 2.6, 2.6, TT.flipper(f, 2.6)); f.zone('ceiling', -6, 28.5, 15, 36); f.slab(4, 13, 5);
        var i;
        for (i = 0; i < 6; i++) f.put('foam', 4.8 + i * 1.5, 5.8, 0.9, 1.6);
        f.ball('foam', 11, 0.9, 0.9); f.ball('foam', 13, 0.9, 0.9);
        for (i = 0; i < 3; i++) f.put('crate', -3 + i * 2.6, 1.2, 1.8, 2.4, { brk: 0 });
        f.wall(8.5, 33, 9, 0.8);
      },
      shots: [{ count: 'knock:', n: 8, on: 'bricks', how: 'drop' }, { q: 'group2:ceiling', on: 'yous', how: 'two' }, { q: 'group3:ceiling', on: 'ceiling', how: 'two' }],
      cut: [[67.7, 0.9, 0], [28.1, 0.26, 0.41], [60.2, 0.96, 2.97]] }
  ] };

  // ============================================================= 8. Underduck
  var DECK = { x: -11, y: 9 };
  function ducks(f, xs) { xs.forEach(function (x) { f.ball('rubber', x, 4.8, 1, { m: 1, data: { float: 2.4 } }); }); }
  S.underduck = { stunt: 'slam', scenes: [
    { name: 'Heat One', par: 2, sling: DECK, nofloor: true,
      build: function (f) {
        TT.pool(f, -7, 15, 4, -4); f.ball('rubber', 4, 5, 1.4, { id: 'duck', m: 3, data: { float: 2.4, home: 4 } }); ducks(f, [-4, 9, 12]);
        var bl = f.wall(4, 19, 13, 0.8, { id: 'bells' });
        f.pairing = function (A, B) { return !((A === bl && f.isYou(B)) || (B === bl && f.isYou(A))); };
        bl.data.hitany = function (f2, H) { if (H === f.ids.duck && !f.flags.db) { f.flags.db = 1; f.emit('gag', 'duckbell', H.by, H.x, 19); } };
        f.slab(9, 15, 25); f.pile('foam', 11, 25, 2, 3, 3);
      },
      shots: [{ q: 'splash:x1', on: 'splash', how: 'hand' }, { q: 'splash:x2', on: 'splash', how: 'clock' }, { q: 'gag:duckbell', on: 'duck', how: 'two' }],
      cut: [[81, 0.55, 0], [81.2, 0.55, 0.05]] },
    { name: 'The Penguins', par: 3, sling: DECK, nofloor: true,
      build: function (f) {
        TT.pool(f, -7, 15, 4, -4);
        var T = [5, 8.2, 11.4].map(function (x, i) { return f.kin('set', x, 24, 3.2, 0.8, { id: 'board' + i }); });
        [5, 8.2, 11.4].forEach(function (x, i) { f.put('foam', x, 26, 2, 3.2, { id: 'peng' + i, m: 4, data: { diver: true } }); });
        ducks(f, [-4, 13]); f.nooger(-5.6, -2.4);
        f.button('lever', -14, 25, 1.6, 4, function () {
          if (f.flags.lv) return;
          f.flags.lv = 1;
          T.forEach(function (b) { f.tween(b, { da: -1.5, pivot: [b.x - 1.6, 24], dur: 0.12, p: 1 }); });
        });
      },
      shots: [{ q: 'ring:lever', on: 'lever', how: 'ring' }, { q: 'splash:x3', on: 'peng1', how: 'clock' }, { q: 'splash:x5', on: 'splash', how: 'two' }],
      cut: [[101, 0.8, 0], [83, 0.2, 0], [81, 0.2, 0]] },
    { name: 'The Final', par: 4, sling: DECK, nofloor: true,
      build: function (f) {
        TT.pool(f, -7, 15, 4, -4); f.slab(1.2, 6.8, 30); f.wall(1.5, 30.6, 0.6, 1); f.wall(6.5, 30.6, 0.6, 1);
        f.ball('rubber', 4, 32.2, 2, { id: 'cup', m: 3 }); f.ball('rubber', 4, 5, 1.6, { id: 'duck', m: 3, data: { float: 2.4 } });
        f.bell('gong', 4, 24, 1.4); f.slab(10, 15, 16); f.pile('foam', 12, 16, 2.4, 3, 4); ducks(f, [-4, 9]);
      },
      shots: [{ q: 'splash:x2', on: 'splash', how: 'clock' }, { q: 'splash:x3', on: 'splash', how: 'clock' }, { both: ['splash:x4', 'ring:gong'], win: 2, on: 'gong', how: 'two' }],
      cut: [[81, 0.55, 0], [81.5, 0.55, 0], [80.5, 0.55, 0.05], [82, 0.55, 0.05]] }
  ] };

  // ======================================================== 9. Mind the Piano
  S.mind_piano = { stunt: 'statue', scenes: [
    { name: 'The See-Saw', par: 2,
      build: function (f) {
        TT.seesaw(f, 'saw', 3.5, 3.4, 17, { top: 30 }); f.wall(3.5, 1.4, 1.4, 2.8); f.slab(0.4, 5, 14); f.wall(0.4, 14.6, 0.6, 1);
        f.pile('crate', 13.4, 0, 2.4, 3, 2, { brk: 0 }); f.slab(8, 15, 27); f.pile('foam', 11, 27, 2, 3, 3); f.slab(12, 15, 14);
        f.put('crate', 13.6, 15, 1.2, 2); f.put('foam', 3.8, 15, 1.4, 2);
      },
      shots: [{ q: 'sit:saw', on: 'seat', how: 'hand' }, { q: 'drop:saw', on: 'saw', how: 'drop' }, { both: ['drop:saw', 'gag:attic'], win: 2, on: 'yous', how: 'two' }],
      cut: [[82.5, 0.26, 0], [81.9, 0.88, 0.1]] },
    { name: 'Third Floor, Please', par: 2,
      build: function (f) {
        TT.hoist(f, { x: -1.5, y: 27, w: 7.4, px: 9.6, py: 1.4, pw: 8, step: 7, max: 21 });
        [9, 16, 23].forEach(function (y) { f.slab(13.8, 15, y); f.slab(3, 5.2, y); f.put('crate', 4, y + 1, 1.2, 2); });
        f.pile('crate', 2.8, 0, 2.6, 3, 2, { brk: 0 }); f.slab(6, 15, 34); f.pile('foam', 8, 34, 2, 3, 2); f.pile('foam', 11, 34, 2, 3, 2);
      },
      shots: [{ q: 'gag:floor1', on: 'basket', how: 'hand' }, { q: 'gag:floor2', on: 'lift', how: 'drop' }, { q: 'gag:floor3', on: 'piano', how: 'two' }],
      cut: [[84.5, 0.87, 0], [84.2, 0.73, 0.73, 1.54]] },
    { name: 'Mind Out Below', par: 3, tall: 60,
      build: function (f) {
        TT.seesaw(f, 'saw', 3.5, 3.4, 17, { vx: 1, top: 51.5 }); f.wall(3.5, 1.4, 1.4, 2.8);
        var k = f.put('balsa', 10, 38.2, 2.8, 2.8, { id: 'knot', type: 0 }), P = f.put('steel', 10, 32.6, 7, 4.8, { id: 'piano', type: 0, m: 60 });
        k.data.onbreak = function (f2, H) { P.setType(1); P.sleep = false; P.by = f.isYou(H) ? H.data.you : H.by; f.w.cells = null; };
        f.slab(0.6, 5.6, 17); f.wall(0.6, 17.6, 0.6, 1);
        for (var i = 0; i < 3; i++) f.put('foam', 1.8 + i * 1.6, 18.4, 1, 2.8);
        [24, 15].forEach(function (y) { f.put('balsa', 11, y, 7.6, 0.8, { type: 0, brk: 8, id: 'awning' + y }); });
        f.nooger(-1.6, 54);
      },
      shots: [{ q: 'smash:knot', on: 'knot', how: 'burst' }, { q: 'gag:flung', on: 'seat', how: 'hand' }, { q: 'gag:roof2', on: 'yous', how: 'two' }],
      cut: [[79.7, 0.33, 0], [81.2, 0.37, 0.72], [72.2, 0.96, 2.42]] }
  ] };

  // ==================================================== 10. Wrong Door, Darling
  S.wrong_door = { stunt: 'turn', scenes: [
    { name: 'The Duke\u2019s Suite', par: 2,
      build: function (f) {
        f.slab(-2, 15, 12); f.slab(-4, 15, 24); f.wall(3.5, 29.5, 0.8, 11); f.slab(3.5, 15, 35.5); f.bell('duke', 12.5, 27, 1.3); f.put('glass', 9.5, 25.5, 1.2, 3);
        f.pile('crate', 11.5, 12, 2.4, 3, 2, { brk: 0 }); f.pile('foam', 2.4, 0, 2.4, 3, 2); f.pile('crate', 13, 0, 2, 2.4, 3, { brk: 0 });
        for (var i = 0; i < 2; i++) f.put('glass', 0 + i * 2, 13.4, 1, 2.8);
        f.nooger(13.6, 33.6);
        TT.doors(f, [{ id: 'r1', x: 5, y: 15, to: 'r2' }, { id: 'r2', x: 6, y: 27.4, to: 'r1', face: 1 }, { id: 'b1', x: 9, y: 3, to: 'b2' }, { id: 'b2', x: -1, y: 27.2, to: 'b1', face: 1 }]);
      },
      shots: [{ q: 'door:n1', on: 'door_r1', how: 'hand' }, { q: 'ring:duke', on: 'duke', how: 'ring' }, { q: 'gag:chase', on: 'door_r2', how: 'two' }],
      cut: [[69.1, 0.31, 0], [54.1, 0.4, 0.22]] },
    { name: 'Round and Round', par: 2,
      build: function (f) {
        TT.doors(f, [{ id: 'f', x: 5, y: 2, w: 7, h: 5, to: 't' }, { id: 't', x: 5, y: 38, w: 7, h: 0.1, to: 'f' }]);
        f.wall(9.6, 20, 0.8, 34); f.wall(0.4, 11, 0.8, 16); f.pile('foam', -2, 0, 2.4, 3, 3); f.put('glass', 5, 22, 3, 0.8, { id: 'tray', type: 0, brk: 4 });
        f.slab(10, 15, 20); f.pile('foam', 12.4, 20, 2.4, 3, 3);
      },
      shots: [{ q: 'door:n3', on: 'door_f', how: 'hand' }, { q: 'door:n6', on: 'door_t', how: 'hand' }, { q: 'door:n5', n: 2, on: 'yous', how: 'two' }],
      cut: [[78.3, 0.65, 0, 1.96], [73.5, 0.56, 1.99]] },
    { name: 'Nine Doors', par: 2, clock: true,
      build: function (f) {
        [11, 21, 31].forEach(function (y) { f.slab(-3.5, 15, y); });
        TT.doors(f, [{ id: 'a', x: 1, y: 3, to: 'e' }, { id: 'b', x: 8, y: 3, to: 'h' }, { id: 'c', x: -1, y: 14, to: 'i' }, { id: 'd', x: 5, y: 14, to: 'g' }, { id: 'e', x: 11.5, y: 14, to: 'c', face: -1 },
          { id: 'f', x: 1, y: 24, to: 'b' }, { id: 'g', x: 11.5, y: 24, to: 'f', face: -1 }, { id: 'h', x: 1, y: 34, to: 'd', face: 1 }, { id: 'i', x: 9, y: 34, to: 'a', face: -1 }]);
        [[4.6, 0], [8, 11], [4.6, 21], [8, 21], [5.4, 31]].forEach(function (q) { f.pile('crate', q[0], q[1], 1.8, 1.8, 2, { brk: 0 }); });
        f.pile('foam', 13.4, 31, 1.8, 2.4, 3); f.pile('foam', 12.6, 0, 2, 2.4, 3);
        var D = f.kin('crate', 13, 13.3, 2, 4.6, { id: 'duke' }), path = [[13, 13.3, -13, 1.5], [13, 23.3, -13, 1.5], [0, 33.3, 13, 1.5]];
        D.brk = 0;
        function go(i) { var p = path[i % 3]; D.x = p[0]; D.y = p[1]; D.xf(); f.tween(D, { dx: p[2], dur: p[3], p: 1, then: function () { f.after(0.02, function () { go(i + 1); }); } }); }
        f.after(0.02, function () { go(0); });
        D.data.hit = function (f2, Y, O, vn) { if (vn > 5 && (!D.data.cd || f.t > D.data.cd)) { D.data.cd = f.t + 0.8; f.emit('gag', 'bonk', Y.data.you, D.x, D.y); } };
      },
      shots: [{ q: 'gag:bonk', on: 'duke', how: 'ring' }, { q: 'door:n3', on: 'door_a', how: 'hand' }, { both: ['gag:bonk', 'gag:chase'], win: 2.5, diff: true, on: 'yous', how: 'two' }],
      cut: [[65.4, 0.55, 0], [59.7, 1, 2.12]] }
  ] };

  // ============================================================ 11. Digger Lake
  S.digger_lake = { stunt: 'leap', solve: { taps: 0.9 }, scenes: [
    { name: 'Overture', par: 3, clock: true,
      build: function (f) {
        TT.crane(f, 'c1', 0, 44, 22, 0.55, 2.61, 0.75); f.slab(8.5, 15, 24); f.zone('lily', 8.5, 24, 15.2, 34); f.pile('foam', 13.6, 24, 1.8, 2.6, 3);
        f.tower(3, 0, 3, { w: 6, h: 4 }); f.pile('foam', 10, 0, 2.4, 3, 4);
      },
      shots: [{ q: 'grab:n1', on: 'hook_c1', how: 'hand' }, { both: ['grab:n1', 'get:lily'], win: 5, on: 'lily', how: 'hand' }, { q: 'grab:you', on: 'yous', how: 'two' }],
      cut: [[74.1, 0.86, 0, 1.49], [91, 0.93, 0.07, 2.1], [74.3, 0.71, 0.75]] },
    { name: 'Corps de Ballet', par: 2, clock: true,
      build: function (f) {
        TT.crane(f, 'c1', -3, 46, 21, 0.42, 2.61, 0.75); TT.crane(f, 'c2', 8.5, 46, 20, 0.36, 2.61, 0.25); f.bell('chime', 13.6, 38, 1.4);
        f.tower(5, 0, 3, { w: 5, h: 4.5 }); f.pile('foam', 11, 0, 2.4, 3, 4); f.pile('foam', -2, 0, 2, 2.6, 3);
      },
      shots: [{ any: ['grab:c1', 'grab:c2'], on: 'hook_c1', how: 'hand' }, { q: 'grab:n2', on: 'hook_c2', how: 'hand' }, { both: ['grab:c1', 'grab:c2'], win: 1.0, diff: true, on: 'yous', how: 'clock' }],
      cut: [[79.1, 0.73, 0, 0.89], [82.7, 0.54, 0.38, 2.01]] },
    { name: 'The Swan', par: 2, clock: true,
      build: function (f) {
        TT.crane(f, 'c1', -2, 46, 22, 0.42, 2.61, 0.75);
        f.every(function () {
          if (f.flags.pas || !f.hits['knock:swan']) return;
          f.flags.pas = 1;
          for (var i = 0; i < f.yous.length; i++) { var Y = f.yous[i]; if (Y.data.hang) { f.emit('gag', 'pas', Y.data.you, Y.x, Y.y, 300); return; } }
        });
        var L = 24, px = 2, py = 46, B = f.w.add({ type: 2, x: px - 15, y: py - 18.7, r: 2.6, mat: 'steel', d: 1, tag: 'ball' });
        f.ids.ball = B; f.ball_ = { px: px, py: py, len: L };
        f.put('balsa', -8.2, 30.5, 2.6, 2.6, { id: 'pin', type: 0 });
        f.ids.pin.data.onbreak = function (f2, H) {
          var t0 = f.t;
          f.emit('drop', 'ball', f.isYou(H) ? H.data.you : -1, B.x, B.y);
          f.every(function (f3, dt) {
            var u = f.t + dt - t0, a = -0.68 * TT.sin(1.5707963 + 6.2831853 * u / 3.26);
            B.vx = (px + L * TT.sin(a) - B.x) / dt; B.vy = (py - L * TT.sin(a + 1.5707963) - B.y) / dt; B.by = 0;
          });
        };
        f.tower(11.2, 0, 5, { w: 6, h: 5, leg: 1.4 }); f.put('foam', 11.2, 26.5, 3, 3, { id: 'swan' }); f.pile('foam', 3, 0, 2.2, 3, 4); f.nooger(8, 43);
      },
      shots: [{ q: 'smash:pin', on: 'pin', how: 'burst' }, { q: 'knock:swan', on: 'swan', how: 'drop' }, { both: ['smash:pin', 'gag:pas'], win: 9, diff: true, on: 'hook_c1', how: 'two' }],
      cut: [[66, 0.75, 0.25], [86, 0.85, 0.9]] }
  ] };

  // ======================================================= 12. Explode Quietly
  S.explode_quietly = { stunt: 'glide', scenes: [
    { name: 'Tiptoe', par: 2,
      build: function (f) {
        TT.hush(f, { x: 13, y: 40 }); TT.cushion(f, 'sofa', 5.5, 1.5, 8, 3); TT.cushion(f, 'bed', 11.5, 16, 7, 3); f.wall(11.5, 13.9, 7, 1);
        f.pile('steel', -2.6, 0, 2.6, 2.2, 4, { m: 2.2 }); f.put('glass', 1.5, 21, 2, 2, { id: 'key', type: 0, brk: 2, cost: 0 });
        TT.softly(f, 1, 'soft1'); TT.softly(f, 2, 'soft2'); f.wall(12.5, 34, 6, 1); f.slab(-1, 4, 11);
        for (var i = 0; i < 4; i++) f.put('glass', -0.4 + i * 1.3, 12.2, 0.8, 2.4);
        f.nooger(13, 38);
      },
      shots: [{ q: 'smash:key', on: 'key', how: 'hand' }, { q: 'gag:soft1', on: 'sofa', how: 'hand' }, { q: 'gag:soft2', on: 'bed', how: 'two' }],
      cut: [[64.5, 0.45, 0], [82.2, 0.77, 0.2]] },
    { name: 'The Quietest Bang', par: 2,
      build: function (f) {
        var boom = 0;
        TT.hush(f, { x: 13, y: 40 }); TT.cushion(f, 'bomb', 3, 1.6, 5, 3.2); TT.cushion(f, 'rug', 11.5, 0.4, 7, 0.8); f.wall(12.5, 34, 6, 1);
        f.slab(0, 6, 16); f.pile('foam', 1.4, 16, 2, 2.6, 3); f.pile('foam', 4.6, 16, 2, 2.6, 3); f.slab(10.6, 15, 18); f.zone('lap', -0.5, 2, 6.5, 9);
        f.button('plunger', 13, 19.2, 2, 2.4, function (f2, Y) {
          if (boom) return;
          boom = f.t + 0.01;
          f.busy = function () { return f.t < boom + 1.2; };
          var by = Y.data.you;
          f.after(1.0, function () {
            var m = f.yous.filter(function (q) { return !q.dead && Math.abs(q.x - 3) < 3.6 && q.y < 9; }), muff = m.length > 0;
            f.emit('bang', muff ? 'muffled' : 'loud', by, 3, 3, muff ? 300 : 100);
            f.shock(3, 1, muff ? 7 : 16, muff ? 16 : 34, by);
            if (!muff) f.addNoise(120, 3, 3, by); else { f.addNoise(15, 3, 3, by); if (!f.crying) f.emit('gag', 'poof', m[0].data.you, 3, 3); }
          });
        });
      },
      shots: [{ q: 'ring:plunger', on: 'plunger', how: 'ring' }, { q: 'soft:bomb', on: 'bomb', how: 'hand' }, { both: ['ring:plunger', 'gag:poof'], win: 2, diff: true, on: 'lap', how: 'two' }],
      cut: [[9, 0.33, 0], [73.8, 0.63, 0]] },
    { name: 'All Right, Wake Him', par: 2,
      build: function (f) {
        TT.hush(f, { x: 13, y: 40 }); f.wall(-1.4, 7.6, 0.8, 1.8); f.slab(-1.8, 5.2, 9); TT.cushion(f, 'cupboard', 1.8, 0.5, 6, 1); f.zone('hide', -1.4, 0, 5.2, 8.4);
        var i;
        for (i = 0; i < 5; i++) f.put('steel', 0.2 + (i % 3) * 1.9, 10.2 + Math.floor(i / 3) * 2.4, 1.8, 2.4, { m: 3 });
        f.pile('plaster', 11, 0, 3.4, 5, 5, { m: 7, brk: 0 }); f.put('foam', 11, 26.4, 2.4, 2.8, { id: 'villain' }); f.wall(12.5, 34, 6, 1); f.pile('foam', 7.2, 0, 1.6, 2, 2);
        for (i = 0; i < 4; i++) f.put('foam', -0.8 + i * 1.6, i < 3 ? 14.8 : 12.4, 1, 2);
      },
      shots: [{ q: 'cry:baby', on: 'baby', how: 'ring' }, { q: 'knock:villain', on: 'villain', how: 'drop' }, { both: ['cry:baby', 'get:hide'], win: 2.0, diff: true, on: 'hide', how: 'two' }],
      cut: [[8, 0.4, 0], [33, 0.9, 1]] }
  ] };

  // ================================================= 13. The Last Meatball West
  var HILL = { x: -12, y: 6 };
  S.last_meatball = { stunt: 'burst', solve: { clock: true, tmax: 4, hi: 102 }, loop: 8, scenes: [
    { name: 'High Noon', par: 2, sling: HILL, clock: true,
      build: function (f) {
        TT.plank(f, 'p1', 2.5, 33, 14, 1); TT.plank(f, 'p2', 7.5, 19, 11, 1, { tilt: 0.22, dur: 0.35 }); TT.meatball(f, 0, 41, 0.5, { vx: 3 });
        f.wall(-9.2, 2.4, 0.8, 4.8); f.wall(-1.4, 0.9, 0.8, 1.8); TT.arrive(f, 'meatball', -8.8, 0, -1.6, 5, 'plate', 300, TT.dinner(-8.8, -1.6));
        f.zone('plate', -8.8, 0, -1.6, 6); TT.soft(f, -8.6, -1.8, 0);
        f.pile('crate', 9.8, 0, 2.6, 3, 3, { brk: 0 }); f.pile('foam', 12.8, 0, 2, 3, 3); f.tower(3.4, 0, 2, { w: 6, h: 4 });
      },
      shots: [{ any: ['drop:p1', 'drop:p2'], on: 'p2', how: 'drop' }, { q: 'in:plate', on: 'meatball', how: 'drop' }, { both: ['drop:p2', 'gag:sauced'], win: 9, diff: true, on: 'plate', how: 'two' }],
      cut: [[83, 0.1, 0], [54, 0.7, 2.2]] },
    { name: 'Three Cheese Pass', par: 3, sling: HILL, clock: true, solve: { tmax: 1.5 },
      build: function (f) {
        TT.plank(f, 'p1', 6.5, 34, 13, 1); f.wall(1.2, 20.6, 9, 0.9, { a: -0.34, id: 'ramp' }); TT.plank(f, 'p3', 8, 12.5, 11, 1, { tilt: 0.22, dur: 0.35 });
        f.wall(-5.4, 34.2, 0.8, 6.6); f.nooger(-5.4, 39); TT.meatball(f, 12.3, 34.9, -1); f.wall(-9.2, 2.4, 0.8, 4.8); f.wall(-0.6, 0.9, 0.8, 1.8);
        TT.arrive(f, 'meatball', -8.8, 0, -0.8, 5, 'plate', 300, TT.dinner(-8.8, -0.8)); f.zone('plate', -8.8, 0, -0.8, 6);
        f.pile('foam', 12.4, 0, 2.4, 3, 3); f.tower(4, 0, 1, { w: 6, h: 4 });
        var c = f.ball('rubber', 11.4, 27.4, 1.6, { id: 'cheese', m: 8, type: 0, re: 0.1 });
        f.wall(12.4, 25.4, 5, 0.8);
        f.button('valve', -14.2, 26, 1.4, 5, function () { if (c.type === 0) { c.setType(1); c.sleep = false; c.vx = -7; f.w.cells = null; } });
        TT.arrive(f, 'cheese', -8.8, 0, 15, 6, 'cheese', 200);
        f.every(function () {
          if (f.flags.din || !f.hits['in:plate'] || !f.hits['in:cheese']) return;
          f.flags.din = 1;
          var who = {};
          ['drop:p1', 'drop:p3', 'ring:valve'].forEach(function (q) { (f.who[q] || []).forEach(function (w) { who[w] = 1; }); });
          if (Object.keys(who).length > 1) f.emit('gag', 'dinner', -1, -4, 3, 200);
        });
      },
      shots: [{ q: 'drop:p1', on: 'p1', how: 'drop' }, { q: 'in:plate', on: 'meatball', how: 'drop' }, { q: 'gag:dinner', on: 'cheese', how: 'two' }],
      cut: [[72, 1, 0], [30, 0.8, 0.6], [98, 0.8, 0.3]] },
    { name: 'Open Wide', par: 3, sling: HILL, clock: true, solve: { tmax: 2.0 },
      build: function (f) {
        TT.plank(f, 'p1', 7, 36, 12, 1); f.wall(1.8, 23.4, 9, 0.9, { a: -0.34, id: 'ramp' }); TT.plank(f, 'p3', 8, 15, 11, 1, { tilt: 0.22, dur: 0.35 });
        f.wall(-5, 36.4, 0.8, 6.6); TT.meatball(f, 12.3, 36.9, -1);
        var J = f.kin('crate', -4.4, 5.4, 7.6, 1.2, { id: 'lip' });
        J.brk = 0; f.wall(-8.6, 2.4, 0.8, 4.8); f.wall(-0.2, 2.4, 0.8, 4.8);
        function chew(i) { f.tween(J, { dx: i % 2 ? -8 : 8, dur: 0.3 }); f.after(i % 2 ? 1.1 : 1.9, function () { chew(i + 1); }); }
        f.after(0.9, function () { chew(0); });
        TT.arrive(f, 'meatball', -8.2, 0, -0.6, 4.2, 'gulp', 400, TT.dinner(-8.2, -0.6)); f.zone('tongue', -8.2, 0, -0.6, 4.6); TT.soft(f, -8.2, -0.6, 0);
        f.pile('foam', 9.5, 0, 2.4, 3, 3); f.pile('crate', 12.6, 0, 2.4, 3, 3, { brk: 0 });
      },
      shots: [{ q: 'drop:p1', on: 'p1', how: 'drop' }, { q: 'in:gulp', on: 'meatball', how: 'drop' }, { both: ['drop:p3', 'gag:sauced'], win: 9, diff: true, on: 'tongue', how: 'two' }],
      cut: [[83, 0.1, 1.3], [73.5, 0.97, 0], [34, 0.7, 0.9]] }
  ] };

  // ============================================= 14. The Elephant Sings at Nine
  function pane(f, x, y, w, h, brk, cost, id) { f.put('glass', x, y, w, h, { type: 0, brk: brk, cost: cost, id: id }); }
  S.elephant_opera = { stunt: 'drill', scenes: [
    { name: 'House Lights', par: 2,
      build: function (f) {
        f.wall(1.4, 17, 0.8, 30); f.wall(9.4, 17, 0.8, 30);
        [9, 16, 23, 31].forEach(function (y) { pane(f, 5.4, y, 7.2, 0.7, 22, 16); });
        f.zone('tuba', 1.8, 0, 9, 6); f.wall(5.4, 0.4, 7, 0.8);
        f.button('gong', 13.6, 30, 1.6, 4, function (f2, Y) { TT.note(f, 12.6, 4, 60, Y.data.you); }); f.slab(10, 15, 18);
        for (var i = 0; i < 3; i++) f.put('glass', 11 + i * 1.6, 19.6, 1, 3);
        f.pile('foam', -3, 0, 2.4, 3, 4);
      },
      shots: [{ q: 'note:ella', on: 'gong', how: 'ring' }, { count: 'smash:', n: 5, on: 'glass', how: 'burst' }, { both: ['note:ella', 'get:tuba'], win: 3, diff: true, on: 'tuba', how: 'two' }],
      cut: [[76.5, 0.99, 0], [73.6, 1, 0.71]] },
    { name: 'The Royal Box', par: 2, clock: true,
      build: function (f) {
        var i;
        f.zone('box', 3.7, 22, 13, 33);
        f.after(2.8, function () {
          var n = f.yous.filter(function (Y) { return !Y.dead && Y.x > 3.7 && Y.x < 13 && Y.y > 22 && Y.y < 33; }).length;
          for (var j = 1; j <= n; j++) f.emit('gag', 'boxed' + j, f.yous.length - 1, 8, 27, 150 * j);
          TT.note(f, 12, 3, 60, -1);
        });
        f.slab(-2, 5, 12); f.slab(3, 13, 22); f.wall(13.4, 27, 0.8, 11); f.slab(3, 13.8, 33.5); pane(f, 3.2, 27.2, 0.8, 10, 20, 14, 'royal1'); f.bell('crown', 11, 24.5, 1.3);
        for (i = 0; i < 4; i++) f.put('glass', -1 + i * 1.7, 13.8, 1, 3.4);
        for (i = 0; i < 4; i++) f.put('glass', 6 + i * 1.6, 1.8, 1, 3.6);
        pane(f, 9.5, 12, 7, 0.7, 20, 14); f.pile('foam', 11, 12.4, 2, 2.4, 3); f.nooger(-13.6, 33);
      },
      shots: [{ count: 'smash:', n: 8, on: 'glass', how: 'burst' }, { q: 'ring:crown', on: 'crown', how: 'ring' }, { all: ['gag:boxed2', 'group2:box'], on: 'box', how: 'two' }],
      cut: [[78.6, 0.5, 0, 0.99], [74.7, 0.32, 1.59, 0.6]] },
    { name: 'Encore', par: 3,
      build: function (f) {
        var ids = ['do', 'mi', 'so'], at = [[-13.8, 18], [13.8, 27], [4, 38]], i;
        at.forEach(function (p, k) { f.button(ids[k], p[0], p[1], k === 2 ? 4 : 1.6, k === 2 ? 1.6 : 4, function (f2, Y) { TT.note(f, p[0], p[1], 22, Y.data.you); }); });
        [10, 18, 26].forEach(function (y) { for (i = 0; i < 4; i++) pane(f, -0.5 + i * 3.2, y, 3, 0.7, 18, 9); });
        for (i = 0; i < 5; i++) f.put('glass', -1 + i * 3, 12, 1, 3);
        for (i = 0; i < 5; i++) f.put('glass', -1 + i * 3, 20, 1, 3);
        f.pile('foam', 0, 0, 2.2, 3, 2); f.pile('foam', 9, 0, 2.2, 3, 2); f.put('steel', 4, 27.35, 8, 2, { id: 'chandelier', m: 25 });
        f.every(function () {
          if (f.flags.ch) return;
          if (ids.every(function (q) { return (f.hits['ring:' + q] || []).some(function (t) { return f.t - t < 1.5; }); })) { f.flags.ch = 1; f.emit('gag', 'chord', -1, 4, 20, 500); TT.note(f, 4, 20, 60, -1, 50); }
        });
      },
      shots: [{ count: 'smash:', n: 10, on: 'glass', how: 'burst' }, { q: 'knock:chandelier', on: 'chandelier', how: 'drop' }, { q: 'gag:chord', on: 'so', how: 'clock' }],
      cut: [[80.9, 1, 0], [83.5, 1, 0.3], [103, 0.7, 2.2]] }
  ] };

  // ==================================================== 15. Nobody Drop the Egg
  S.drop_the_egg = { stunt: 'leap', solve: { taps: 0.95 }, scenes: [
    { name: 'Ground Floor Flat', par: 2,
      build: function (f) {
        TT.egg(f, -5.5, 14); f.slab(6, 15, 26); f.wall(6.4, 27, 0.8, 2); TT.nest(f, 10.5, 26.4, 8, 0.8); TT.arrive(f, 'egg', 6.4, 26, 15, 30, 'nest', 300);
        f.slab(4, 9, 12); f.pile('foam', 7, 12, 2, 2.6, 2); f.tower(4, 0, 2, { w: 6, h: 5 });
      },
      shots: [{ q: 'grab:egg', on: 'egg', how: 'hand' }, { q: 'gag:catch1', on: 'yous', how: 'two' }, { all: ['gag:catch1', 'in:nest'], on: 'nest', how: 'two' }],
      cut: [[71.8, 0.67, 0, 0.87], [78.6, 0.76, 1.3]] },
    { name: 'The Flamingos on Four', par: 3,
      build: function (f) {
        TT.egg(f, -5.5, 14); f.slab(5, 15, 34); f.wall(5.4, 35, 0.8, 2); TT.nest(f, 10, 34.4, 9, 0.8); TT.arrive(f, 'egg', 5.4, 34, 15, 39, 'nest', 300);
        f.slab(5, 15, 22); [7, 10, 13].forEach(function (x, i) { f.pile('foam', x, 22, 1.4, 3.6, 1, { id: 'flamingo' + i }); }); f.slab(1, 9, 11);
      },
      shots: [{ q: 'gag:catch1', on: 'egg', how: 'two' }, { q: 'gag:catch2', on: 'yous', how: 'two' }, { all: ['gag:catch2', 'in:nest'], on: 'nest', how: 'two' }],
      cut: [[78.4, 0.47, 0, 0.66], [81.9, 1, 0.08], [82, 0.97, 0.11, 2.03]] },
    { name: 'Penthouse', par: 3, clock: true,
      build: function (f) {
        TT.egg(f, -5.5, 14); f.slab(5.5, 15, 41); f.wall(5.9, 42, 0.8, 2); TT.nest(f, 10.4, 41.4, 8.4, 0.8); TT.arrive(f, 'egg', 5.6, 41, 15, 46.5, 'nest', 400);
        f.slab(7, 15, 26); f.slab(9, 15, 13); f.pile('foam', 11, 26, 2, 3, 3); f.pile('foam', 12, 13, 2, 3, 3);
        var c = f.kin('foam', -13, 32, 2.4, 1.6, { id: 'crow' });
        c.data.hit = function (f2, Y) { if (!f.flags.nooger) { f.flags.nooger = 1; f.emit('found', 'nooger', Y.data.you, c.x, c.y, 0); } };
        function fly(i) { f.tween(c, { dx: i % 2 ? -26 : 26, dur: 2.6, p: 1, then: function () { f.after(0.02, function () { fly(i + 1); }); } }); }
        f.after(0.02, function () { fly(0); });
      },
      shots: [{ q: 'gag:catch1', on: 'egg', how: 'two' }, { q: 'gag:catch2', on: 'yous', how: 'two' }, { all: ['gag:catch2', 'in:nest'], on: 'nest', how: 'two' }],
      cut: [[72.3, 0.79, 0, 0.39], [76.9, 1, 0.78], [77.1, 1, 3.12]] }
  ] };

  // =============================================== 16. The Chimney That Fell Up
  S.chimney_up = { stunt: 'statue', solve: { clock: true, tmax: 4.6 }, scenes: [
    { name: 'Once Upon a Bang', par: 3, clock: true,
      build: function (f) {
        TT.chimney(f, 3, 11, 12, 0.5, 4.0, 4.4); f.pile('foam', 7, 0, 2.2, 1.6, 3);
        var g = f.nooger(-4.6, 1.2);
        g.data.ghost = true; f.after(4.0, function () { g.data.ghost = false; });
      },
      shots: [{ q: 'ride:brick', on: 'brick', how: 'hand' }, { q: 'gag:inside1', on: 'pot', how: 'hand' }, { q: 'gag:inside2', on: 'yous', how: 'two' }],
      cut: [[15, 0.5, 0], [82, 0.95, 0.6], [82.3, 0.95, 1]] },
    { name: 'The Window Mends Itself', par: 2, clock: true,
      build: function (f) {
        f.wall(4, 8, 1.2, 16); f.wall(4, 31.5, 1.2, 15);
        var g = [], i;
        for (i = 0; i < 4; i++) g.push({ x: 4, y: 17.2 + i * 2.1, w: 0.9, h: 2, fx: 7 + i * 1.6, fy: 0.6 + (i % 2), fa: 1.2 - i, t: 1.7 + i * 0.12, dur: 0.7, arc: 8, id: 'pane' + i });
        TT.unfall(f, g, { end: 3 }); f.slab(8, 15, 14); f.bell('clock', 12.6, 18, 1.4); f.pile('foam', 9.6, 14, 1.8, 2.6, 3); f.wall(9.5, 39, 11, 1);
        f.pile('crate', 13, 0, 2.2, 2.4, 3, { brk: 0 }); f.slab(8, 15, 27); f.pile('foam', 10, 27, 1.6, 2.4, 3); f.pile('foam', 13, 27, 1.6, 2.4, 3);
        f.zone('room', 4.8, 0, 15.2, 38);
        f.every(function () {
          if (f.t < 3.0 || f.flags.w) return;
          f.flags.w = 1;
          var n = f.yous.filter(function (Y) { return Y.x > 4.6 && Y.y < 38; }).length;
          for (var j = 1; j <= n; j++) f.emit('gag', 'mended' + j, f.yous.length - 1, 4, 20, 200);
        });
      },
      shots: [{ q: 'gag:mended1', on: 'room', how: 'hand' }, { q: 'ring:clock', on: 'clock', how: 'ring' }, { q: 'gag:mended2', on: 'yous', how: 'two' }],
      cut: [[58, 0.6, 0], [55, 0.75, 0.5]] },
    { name: 'The First Brick Last', par: 3, clock: true,
      build: function (f) {
        TT.chimney(f, 1.5, 12, 14, 0.4, 5.0, 5.5); f.bell('lamp', 6.7, 24, 1.8);
        f.ids.lamp.data.hit = function () { return false; };
        f.pile('foam', 6.7, 0, 2.6, 1.8, 4);
      },
      shots: [{ q: 'gag:inside1', on: 'pot', how: 'hand' }, { q: 'ring:lamp', on: 'lamp', how: 'ring' }, { q: 'gag:inside3', on: 'yous', how: 'two' }],
      cut: [[82, 0.85, 1], [83, 0.93, 1.3], [83.7, 1, 2]] }
  ] };

  /* the duck, once it is in the water */
  function splash(f, bid, zid, ev, pts) {
    f.every(function () {
      var b = f.ids[bid], z = f.zones[zid];
      if (!b || b.dead || f.flags['z' + ev]) return;
      if (b.x > z.x0 && b.x < z.x1 && b.y > z.y0 && b.y < z.y1) { f.flags['z' + ev] = 1; f.emit('in', ev, b.by, b.x, b.y, pts); }
    });
  }
  /* the cuts, written out as takes */
  for (var id in S) S[id].scenes.forEach(function (s) { s.cut = s.cut.map(function (q) { return TT.take(q[0], q[1], q[2], q[3], q[4]); }); });
})(typeof window !== 'undefined' ? window : globalThis);
