/* TAKE TWO! -- the tricks: one rule for each film, ready to be built into a
   set.  Each is called from a scene's build(f) and hooks itself up.  They
   keep film.js's promises: no chance, no clock, no Math.sin.

   What each one tells the pictures is in brackets: events (S.since('type:id')
   is how long ago in the film one happened) and gauges (S.gauge('name')).

     TT.flap(f, id, x, y, len, dir, {dur})        a wall hinged at its foot that folds
                                                  flat for good  [drop:id]
     TT.front(f, id, x, tall, holes, dir, {strut: [x, y, w, h], dur})
                                                  a house front that falls over yous;
                                                  holes [[from, to]...] up the wall
                                                  [drop:id, gag:id saved, splat:id]
     TT.cement(f, x0, x1, y)                      lands you, keeps you  [stick:mark]
     TT.cake(f, x0, y0, size, rows)               bricks that are eaten  [dig:letter]
     TT.shelf(f, id, x0, x1, y)                   a belt that runs left when told
     TT.keypad(f, id, x, y, sec)                  ...the button that tells it  [belt_id]
     TT.catcher(f, ev, x0, y0, x1, y1, test, pts) counts what falls in  [in:ev]
     TT.flipper(f, sec, toggle)                   for a button: gravity turns over
                                                  [up:gravity, down:gravity, gauge up]
     TT.pool(f, x0, x1, top, bed)                 water; splashes add up
                                                  [splash:xN, jet:xN (x is where)]
     TT.seesaw(f, id, x, y, len, {top, vx})       throws who sits on the low end
                                                  [sit:id, drop:id, gag:flung]
     TT.hoist(f, {x, y, w, px, py, pw, step, max})   basket down, lift up [gag:floorN]
     TT.doors(f, [{id, x, y, to, face, w, h}])    in at one, out at another
                                                  [door:id, door:nN, gag:chase]
     TT.crane(f, id, px, py, rope, swing, period, phase)   a hook to hang from
                                                  [grab:id, grab:you]
     TT.hush(f, {x, y})                           the noise meter and the baby at x, y
                                                  [cry:baby, gauge noise]
     TT.cushion(f, id, x, y, w, h)                a soft thing to land on  [soft:id]
     TT.plank(f, id, x, y, len, side, {tilt, dur})   rocks over when kicked  [drop:id]
     TT.meatball(f, x, y, t, o)                   waits, then rolls  [splat:sauced]
     TT.note(f, x, y, reach, by, speed)           a ring of sound; glass goes  [note:ella]
     TT.egg(f, x, y, o)                           catch it by touch, throw it by tap
                                                  [grab:egg, gag:catchN, gauge held]
     TT.unfall(f, bricks, {end})                  rubble that leaps into place [un:brick]
     TT.chimney(f, xl, xr, courses, t0, t1, shut)  ...a whole chimney of it [gag:insideN]
     TT.soft(f, x0, x1, y)                        a plate, a bed: stops you
     TT.arrive(f, thing, x0, y0, x1, y1, ev, pts, fn)   a thing gets somewhere  [in:ev] */
(function (global) {
  'use strict';
  var PK = global.PK;
  var TT = PK.TT = PK.TT || {};
  var sin = TT.sin, cos = TT.cos, mix = TT.mix;
  var HALF = 1.5707963267948966, TAU = 6.283185307179586;

  function doer(f, b) { return f.isYou(b) ? b.data.you : b.by; }

  // --------------------------------------------------- things that get places
  TT.arrive = function (f, bid, x0, y0, x1, y1, ev, pts, fn) {
    f.zones['b_' + ev] = { x0: x0, y0: y0, x1: x1, y1: y1, deco: true };
    f.every(function () {
      var b = f.ids[bid];
      if (!b || b.dead || f.flags['z' + ev]) return;
      if (b.x > x0 && b.x < x1 && b.y > y0 && b.y < y1) { f.flags['z' + ev] = 1; f.emit('in', ev, b.by, b.x, b.y, pts === undefined ? 150 : pts); if (fn) fn(f, b); }
    });
  };
  TT.catcher = function (f, ev, x0, y0, x1, y1, test, pts) {
    f.zones[ev] = f.zones[ev] || { x0: x0, y0: y0, x1: x1, y1: y1, id: ev, deco: true };
    f.every(function () {
      f.w.bodies.forEach(function (b) {
        if (b.type !== 1 || f.isYou(b) || b.data.bit || b.data['c' + ev]) return;
        if (b.x > x0 && b.x < x1 && b.y > y0 && b.y < y1 && (!test || test(b))) { b.data['c' + ev] = true; f.emit('in', ev, b.by, b.x, b.y, pts === undefined ? 75 : pts, b); }
      });
    });
  };
  TT.soft = function (f, x0, x1, y) {
    var b = f.wall((x0 + x1) / 2, y - 0.4, x1 - x0, 1, { mat: 'mat' });
    b.re = 0;
    b.data.hit = function (f2, Y) {
      var k = 's' + b.id;
      if (!Y.data[k]) { Y.data[k] = 1; f.after(0, function () { Y.vx *= 0.2; Y.vy *= 0.1; Y.w *= 0.2; }); }
    };
    return b;
  };

  // --------------------------------------------- 1: walls that become bridges
  TT.flap = function (f, id, x, y, L, dir, o) {
    o = o || {};
    var b = f.kin('card', x, y + L / 2, 1, L, { id: id });
    function go(by) {
      if (b.data.down) return;
      b.data.down = true;
      f.emit('drop', id, by, x, y, undefined, b);
      f.tween(b, { da: -dir * Math.PI / 2, pivot: [x, y], dur: o.dur || 0.5, p: 2 });
    }
    // it takes your speed: whoever opens the way is never who goes through it
    b.data.hit = function (f2, Y, O, vn) { if (vn > 5 && !b.data.down) { go(Y.data.you); f.after(0, function () { Y.vx = -7 * dir; Y.vy *= 0.3; }); } };
    b.data.hitany = function (f2, H, O, vn) { if (H.m > 2 && vn > 6) go(H.by); };
    b.data.go = go; b.data.flap = { x: x, y: y, len: L, dir: dir };
    return b;
  };

  // ------------------------------------------------ 2: house fronts, and cement
  TT.front = function (f, id, x, L, gaps, dir, o) {
    o = o || {};
    var segs = [], solid = [], a = 0, T = o.dur || 1.5, st = { down: false, id: id };
    gaps.forEach(function (g) { solid.push([a, g[0]]); a = g[1]; });
    solid.push([a, L]);
    solid.forEach(function (s, i) { if (s[1] - s[0] > 0.05) segs.push(f.kin('foam', x, (s[0] + s[1]) / 2, 1, s[1] - s[0], { id: i ? id + i : id, data: { grp: id, front: { x: x, tall: L, holes: gaps, dir: dir, from: s[0], to: s[1], n: i } } })); });
    function go(by) {
      if (st.down) return;
      st.down = true;
      f.emit('drop', id, by, x, L / 2);
      segs.forEach(function (b) { f.tween(b, { da: -dir * Math.PI / 2, pivot: [x, 0.5], dur: T, p: 2.6 }); });
      f.after(T * 0.965, function () { land(by); });
    }
    /* the moment it lies down: a you in a window is untouched, a you (or a
       prop) under the wall is flat as paper */
    function land(by) {
      var saved = 0;
      f.yous.forEach(function (Y) {
        if (Y.dead || Y.data.flat) return;
        var d = (Y.x - x) * dir;
        if (d < 0.8 || d > L || Y.y > 6) return;
        for (var g = 0; g < gaps.length; g++) if (d > gaps[g][0] + 0.4 && d < gaps[g][1] - 0.4) { saved++; f.emit('gag', id + ':w' + g, Y.data.you, Y.x, Y.y); f.emit('gag', id, Y.data.you, Y.x, Y.y, 0); return; }
        Y.data.flat = true; Y.data.ghost = true; Y.setType(0); Y.vx = Y.vy = Y.w = 0; f.w.cells = null;
        f.emit('splat', id, Y.data.you, Y.x, Y.y, 30);
      });
      if (saved > 1) f.emit('gag', id + ':all' + saved, -1, x, 0, 0);
      f.w.bodies.forEach(function (b) {
        if (b.type !== 1 || f.isYou(b) || b.y > 5) return;
        var d = (b.x - x) * dir;
        if (d < 0.5 || d > L || gaps.some(function (q) { return d > q[0] && d < q[1]; })) return;
        f.emit('smash', 'squash', by, b.x, b.y, 50, b);
        f.w.remove(b);
      });
    }
    segs.forEach(function (b) { b.data.hit = function (f2, Y, O, vn) { if (vn > 6 && Y.y > (o.minh || 5)) go(Y.data.you); }; });
    if (o.strut) {
      var s = f.put('balsa', o.strut[0], o.strut[1], o.strut[2] || 3, o.strut[3] || 3, { type: 0, id: id + '_x' });
      s.data.onbreak = function (f2, H) { go(f.isYou(H) ? H.data.you : H.by); };
    }
    st.go = go;
    return st;
  };
  /* wet: whoever lands in it stays there, upright, up to the ankles */
  TT.cement = function (f, x0, x1, y) {
    f.zone('mark' + (++f.marks), x0, y - 1, x1, y + 6);
    var b = f.wall((x0 + x1) / 2, y - 0.45, x1 - x0, 1, { mat: 'mat' });
    b.data.cement = true;
    b.data.hit = function (f2, Y) {
      if (Y.data.stuck) return;
      Y.data.stuck = true; Y.data.fly = false;
      f.after(0, function () {
        Y.x = Math.max(x0 + 1.2, Math.min(x1 - 1.2, Y.x)); Y.y = y + 2.5; Y.c = 1; Y.s = 0; Y.a = 0; Y.vx = Y.vy = Y.w = 0;
        Y.setType(0); Y.xf(); f.w.cells = null;
        f.emit('stick', 'mark', Y.data.you, Y.x, Y.y, 20);
      });
    };
    return b;
  };

  // ------------------------------------------------------------- 3: digging
  TT.CAKE = { s: { cost: 2.0, min: 9, pts: 4 }, c: { cost: 0.7, min: 5, pts: 3 }, j: { cost: 4.0, min: 9, pts: 6 }, h: { cost: 12, min: 30, pts: 25 }, t: null };
  TT.cake = function (f, x0, y0, S, rows) {
    var n = rows.length;
    rows.forEach(function (row, r) {
      for (var i = 0; i < row.length; i++) {
        var ch = row[i];
        if (ch === '.' || ch === ' ') continue;
        var b = f.put('set', x0 + (i + 0.5) * S, y0 + (n - 1 - r + 0.5) * S, S, S, { type: 0, fr: 0.6, tag: 'cake' });
        b.data.cell = ch; b.data.at = [i, n - 1 - r];
      }
    });
    function eat(Y, O) {
      var k = TT.CAKE[O.data.cell];
      if (!k) return true;
      var sp = Math.sqrt(Y.vx * Y.vx + Y.vy * Y.vy), dr = Y.data.drill > f.t;
      if (sp < k.min * (dr ? 0.5 : 1)) return true;
      var c = (dr ? 0.25 : 1) * k.cost * 10 / Y.m, q = Math.max(0, sp - c) / sp;
      Y.vx *= q; Y.vy *= q;
      f.emit('dig', O.data.cell, Y.data.you, O.x, O.y, k.pts, O);
      f.w.remove(O);
      return false;
    }
    f.early = function (A, B) {
      if (f.isYou(A) && B.data.cell) { if (eat(A, B) === false) return false; }
      else if (f.isYou(B) && A.data.cell) { if (eat(B, A) === false) return false; }
      return undefined;
    };
  };

  // ---------------------------------------------------- 5: buttons and coils
  TT.shelf = function (f, id, x0, x1, y, o) {
    o = o || {};
    var b = f.slab(x0, x1, y, { id: 'shelf' + id });
    b.fr = 1;
    f.shelves = f.shelves || {}; f.shelves[id] = b;
    b.data.on = 0;
    b.data.run = function (by, sec) {
      b.data.on = f.t + (sec || 1.5); b.surf = -(o.sp || 7);
      f.w.bodies.forEach(function (q) { if (q.type === 1 && q.y > y - 1 && q.y < y + 9) f.w.wakeAround(q); });
      f.after((sec || 1.5) + 0.01, function () { if (f.t >= b.data.on - 0.01) b.surf = 0; });
    };
    f.gauge('belt_' + id, function () { return b.data.on > f.t ? 1 : 0; });
    f.every(function () {
      if (!(b.data.on > f.t)) return;
      f.yous.forEach(function (Y) {
        if (Y.dead || Y.type !== 1) return;
        if (Y.x > x0 - 1 && Y.x < x1 + 1 && Y.y > y && Y.y < y + 8 && Y.vx < -2) {
          Y.data.ride = (Y.data.ride || 0) + 1 / 120;
          if (Y.data.ride > 0.25 && !Y.data.rode) { Y.data.rode = true; f.emit('ride', id, Y.data.you, Y.x, Y.y, 100); }
        }
      });
    });
    return b;
  };
  TT.keypad = function (f, id, x, y, sec) { return f.button(id, x, y, 1.4, 4.4, function (f2, Y) { f.shelves[id].data.run(doer(f, Y), sec); }, { re: 0.4 }); };

  // ------------------------------------------------- 7: gravity turns over
  TT.flipper = function (f, sec, toggle) {
    f.gauge('up', function () { return f.w.gy > 0 ? 1 : 0; });
    function set(up, by) {
      f.w.gy = up ? 40 : -40; f.flags.up = up;
      f.w.bodies.forEach(function (b) { if (b.type === 1) { b.sleep = false; b.still = 0; if (!f.isYou(b) && by !== undefined) b.by = by; } });
      f.emit(up ? 'up' : 'down', 'gravity', by === undefined ? -1 : by, 4, 18, up ? 100 : 25);
    }
    return function (f2, Y) {
      var by = doer(f, Y);
      if (toggle) { set(!f.flags.up, by); return; }
      f.flags.upt = f.t + sec;
      if (!f.flags.up) set(true, by);
      f.after(sec + 0.01, function () { if (f.flags.up && f.t >= f.flags.upt) set(false); });
    };
  };

  // --------------------------------------------------- 8: splashes add up
  /* how high one, two, three... in the same blink throw the water */
  TT.JET = [0, 7, 18, 29, 40, 51, 62];
  TT.BLINK = 0.4;
  TT.pool = function (f, x0, x1, ys, yb) {
    f.wall((x0 - 16) / 2, (ys + yb) / 2 - 0.2, 16 + x0, ys - yb + 0.4, { id: 'deck' });
    f.wall((x0 + x1) / 2, yb - 1, x1 - x0 + 4, 2, { id: 'poolbed' });
    f.water = { x0: x0, x1: x1, y: ys, bed: yb };
    f.jets = [];
    f.w.force = function (b, dt) {
      var hh = b.r || (b.data.hh || 5) / 2, low = b.y - hh, i, j;
      if (b.data.home !== undefined && b.y < ys + 3) { b.vx += (b.data.home - b.x) * 60 * dt; b.vx *= 1 / (1 + 6 * dt); }
      if (b.x > x0 && b.x < x1 && low < ys) {
        var sub = Math.min(1, (ys - low) / (2 * hh));
        b.vy += 40 * (b.data.float || 1.25) * sub * dt; b.vy *= 1 / (1 + 5 * sub * dt); b.vx *= 1 / (1 + 3 * sub * dt); b.w *= 1 / (1 + 4 * sub * dt);
      }
      for (i = 0; i < f.jets.length; i++) {
        j = f.jets[i];
        if (f.t < j.t1 && Math.abs(b.x - j.x) < j.w && b.y > ys - 3 && b.y < j.top && b.m < 9) {
          var v = Math.sqrt(2 * 40 * Math.max(0.5, j.top - b.y));
          if (b.vy < v) b.vy = v;
          b.by = j.by;
        }
      }
    };
    // everything within 0.4 s of the first is one fountain, and it goes up as the 0.4 s run out
    var W = null;
    function splash(b, by) {
      if (!W || f.t > W.t + TT.BLINK) {
        var w = W = { t: f.t, l: [] };
        f.after(TT.BLINK, function () {
          var n = Math.min(5, w.l.length), x = 0, last = w.l[w.l.length - 1].by;
          w.l.forEach(function (q) { x += q.x; });
          x /= w.l.length;
          f.jets.push({ x: x, w: 3 + n * 1.3, top: ys + TT.JET[n], t1: f.t + 0.3, by: last });
          f.emit('jet', 'x' + n, last, x, ys, 0);
          f.w.bodies.forEach(function (q) { if (q.type === 1 && Math.abs(q.x - x) < 12) f.w.wakeAround(q); });
        });
      }
      W.l.push({ x: b.x, by: by });
      var c = Math.min(6, W.l.length);
      f.emit('splash', 'x' + c, by, b.x, ys, [0, 75, 200, 400, 700, 1000, 1200][c]);
    }
    f.gauge('blink', function () { return W && f.t <= W.t + TT.BLINK ? 1 - (f.t - W.t) / TT.BLINK : 0; });
    f.gauge('count', function () { return W && f.t <= W.t + TT.BLINK + 1.2 ? Math.min(6, W.l.length) : 0; });
    f.every(function () {
      f.w.bodies.forEach(function (b) {
        if (b.type !== 1 || b.x < x0 || b.x > x1) return;
        var you = f.isYou(b);
        if (!you && !b.data.diver) return;
        var now = b.y - 1 < ys;
        if (now && !b.data.wet && b.vy < -12) splash(b, you ? b.data.you : (b.by === undefined ? -1 : b.by));
        b.data.wet = b.y - 1 < ys + 1.5 && (now || b.data.wet);
      });
    });
  };

  // ---------------------------------------------------- 9: counterweights
  TT.seesaw = function (f, id, x, y, L, o) {
    o = o || {};
    var lo = 0.22, P = f.kin('foam', x, y, L, 1, { id: id, a: lo }), seat = [x - L / 2 + 1.6, y - 1.6], S = { on: [], up: false };
    f.zone('seat', seat[0] - 2.6, y - 3, seat[0] + 2.6, y + 5);
    function fire(vn, m, by) {
      if (S.up) return;
      S.up = true;
      f.tween(P, { da: -2 * lo, dur: 0.12, p: 1 });
      f.emit('drop', id, by, x, y, 100);
      var M = S.on.reduce(function (a, q) { return a + q.m0; }, 0) || 1, v = Math.min(66, 1.12 * vn * Math.min(1.6, Math.sqrt(m / M)));
      S.on.forEach(function (Y, i) {
        f.after(0.03, function () {
          Y.setType(1); Y.vx = (o.vx || 0) + i * 1.5; Y.vy = v; Y.data.fly = true; Y.data.t0 = f.t; Y.data.flung = by; Y.data.seated = false; Y.sleep = false;
          f.emit('gag', 'flung', by, Y.x, Y.y, 150);
        });
      });
    }
    P.data.hit = function (f2, Y, O, vn) {
      if (Y.data.seated || S.up) return;
      var side = Y.x < x - 1 ? -1 : (Y.x > x + 1 ? 1 : 0);
      if (!side) return;
      if (side < 0) {
        Y.data.seated = true; Y.data.fly = false; S.on.push(Y);
        f.after(0, function () {
          Y.setType(2); Y.x = seat[0] + (S.on.length - 1) * 1.6 - 0.8; Y.y = seat[1] + 3.2; Y.c = 1; Y.s = 0; Y.a = 0; Y.vx = Y.vy = Y.w = 0; Y.xf();
          f.emit('sit', id, Y.data.you, Y.x, Y.y, 25);
        });
      } else if (vn > 6) fire(Math.max(vn, 26), Y.m, Y.data.you);
    };
    P.data.hitany = function (f2, H, O, vn) { if (H.x > x + 1 && vn > 6 && H.m > 6) fire(vn, H.m, H.by === undefined ? -1 : H.by); };
    if (o.top) f.every(function () {
      var n = 0;
      f.yous.forEach(function (Y) { if (Y.data.flung !== undefined && Y.y > o.top) { n++; if (!Y.data.topped) { Y.data.topped = true; f.emit('gag', 'attic', Y.data.you, Y.x, Y.y); } } });
      if (n > (f.flags.top || 0)) { f.flags.top = n; f.emit('gag', 'roof' + n, -1, 0, o.top, 200 * n); }
    });
    return S;
  };
  TT.hoist = function (f, o) {
    var B = [f.kin('steel', o.x, o.y, o.w, 0.8, { id: 'basket' }), f.kin('steel', o.x - o.w / 2, o.y + 1.8, 0.7, 4, { id: 'basketL' }), f.kin('steel', o.x + o.w / 2, o.y + 1.8, 0.7, 4, { id: 'basketR' })];
    var L = f.kin('set', o.px, o.py, o.pw, 0.8, { id: 'lift' }), d = 0;
    f.put('steel', o.px, o.py + 0.4 + 2.4, 7, 4.8, { id: 'piano', m: 30, fr: 0.9 });
    B[0].fr = 1;
    f.gauge('lift', function () { return d; });
    f.every(function (f2, dt) {
      var n = 0;
      f.yous.forEach(function (Y) { if (!Y.dead && Y.type === 1 && Math.abs(Y.x - B[0].x) < o.w / 2 && Y.y > B[0].y && Y.y < B[0].y + 9 && !Y.data.fly) n += Y.m / 10; });
      var want = Math.min(o.max, Math.floor(n + 0.5) * o.step), v = Math.max(-12, Math.min(12, (want - d) * 6));
      d += v * dt;
      var q = Math.floor(d / o.step + 0.06);
      for (var i = 1; i <= q; i++) if (!f.flags['fl' + i]) { f.flags['fl' + i] = 1; f.emit('gag', 'floor' + i, f.yous.length - 1, o.px, o.py + d, 150 * i); }
      B.forEach(function (b) { b.vy = -v; });
      L.vy = v;
      if (Math.abs(v) > 0.05) { B.forEach(function (b) { b.vx = 0; }); L.vx = 0; }
    });
  };

  // ------------------------------------------------------------ 10: doors
  TT.doors = function (f, list) {
    var outs = {};
    f.doors = {};
    list.forEach(function (d) {
      f.doors[d.id] = mix({ w: 3, h: 6 }, d);
      f.zones['door_' + d.id] = { x0: d.x - 1.5, x1: d.x + 1.5, y0: d.y - 3, y1: d.y + 3, deco: true };
    });
    f.each = function (Y) {
      var D = Y.data;
      if (D.dcool > f.t) return;
      for (var id in f.doors) {
        var d = f.doors[id];
        if (Math.abs(Y.x - d.x) >= d.w / 2 || Math.abs(Y.y - d.y) >= d.h / 2) continue;
        var o = f.doors[d.to];
        D.passes = (D.passes || 0) + 1; D.dcool = f.t + 0.35;
        Y.x = o.x + (Y.x - d.x) * 0.3; Y.y = o.y + (Y.y - d.y) * 0.5;
        if (o.face) Y.vx = Math.abs(Y.vx) * o.face;
        Y.xf();
        f.emit('door', id, D.you, d.x, d.y, D.passes <= 8 ? 30 : 0);
        f.emit('door', 'n' + D.passes, D.you, o.x, o.y, 0);
        var l = outs[d.to] = outs[d.to] || [], prev = l.some(function (q) { return q.by % 5 !== D.you % 5 && f.t - q.t < 0.8; });
        l.push({ t: f.t, by: D.you });
        if (prev) f.emit('gag', 'chase', D.you, o.x, o.y);
        return;
      }
    };
    // the aim line goes in and out as well
    f.arcAt = function (q) {
      if (q.cool > 0) { q.cool -= q.dt; return; }
      for (var id in f.doors) {
        var d = f.doors[id];
        if (Math.abs(q.x - d.x) >= d.w / 2 || Math.abs(q.y - d.y) >= d.h / 2) continue;
        var o = f.doors[d.to];
        q.x = o.x + (q.x - d.x) * 0.3; q.y = o.y + (q.y - d.y) * 0.5; q.cool = 0.35; q.jump = true;
        if (o.face) q.vx = Math.abs(q.vx) * o.face;
        return;
      }
    };
  };

  // ------------------------------------------------- 11: hooks on the swing
  TT.crane = function (f, id, px, py, L, A, T, ph) {
    f.hooks = f.hooks || {};
    var h = f.hooks[id] = { id: id, px: px, py: py, len: L, x: 0, y: 0, vx: 0, vy: 0 };
    h.pos = function (t) { var th = A * sin(TAU * (t / T + (ph || 0))); return [px + L * sin(th), py - L * cos(th)]; };
    var p = h.pos(0);
    h.x = p[0]; h.y = p[1];
    f.zones['hook_' + id] = { x0: p[0] - 1, x1: p[0] + 1, y0: p[1] - 1, y1: p[1] + 1, deco: true };
    if (f.hookstep) return h;
    f.hookstep = true;
    f.busy = function () { return f.yous.some(function (Y) { return Y.data.hang && f.t - Y.data.t0 < 5; }); };
    f.every(function (f2, dt) {
      var k, q, Y, D, i;
      for (k in f.hooks) {
        q = f.hooks[k];
        var a = q.pos(f.t), b = q.pos(f.t + dt);
        q.x = a[0]; q.y = a[1]; q.vx = (b[0] - a[0]) / dt; q.vy = (b[1] - a[1]) / dt;
      }
      for (i = 0; i < f.yous.length; i++) {
        Y = f.yous[i]; D = Y.data;
        if (Y.dead || D.ghost) continue;
        if (D.hang) { hang(Y, D, dt); continue; }
        if (!D.fly || D.letgo > f.t - 0.12 || f.t - D.t0 < 0.12) continue;
        grab(Y, D);
      }
    });
    function hang(Y, D, dt) {
      var g = D.hang, gx = g.you ? g.you.x : g.x, gy = g.you ? g.you.y - 4.6 : g.y - 3;
      Y.vx = (gx + (g.you ? g.you.vx : g.vx) * dt - Y.x) / dt; Y.vy = (gy + (g.you ? g.you.vy : g.vy) * dt - Y.y) / dt;
      Y.c = 1; Y.s = 0; Y.w = 0;
      D.hv = g.you ? g.you.data.hv : [g.vx, g.vy];
    }
    /* within four of a hook, or of the ankles of somebody on one */
    function grab(Y, D) {
      var best = null, bd = 4.0, dx, dy, d;
      for (var k in f.hooks) {
        var q = f.hooks[k];
        if (D.last === q.id && f.t - (D.letgo || -9) < 0.8) continue;
        if (f.yous.some(function (z) { return z.data.hang === q; })) continue;
        dx = Y.x - q.x; dy = Y.y + 2 - q.y; d = Math.sqrt(dx * dx + dy * dy);
        if (d < bd) { bd = d; best = q; }
      }
      f.yous.forEach(function (z) {
        if (z === Y || !z.data.hang || f.yous.some(function (v) { return v.data.hang && v.data.hang.you === z; })) return;
        dx = Y.x - z.x; dy = Y.y + 2 - (z.y - 3); d = Math.sqrt(dx * dx + dy * dy);
        if (d < bd) { bd = d; best = { you: z, id: 'you' }; }
      });
      if (!best) return;
      D.hang = best; Y.setType(2); D.last = best.id; D.n = (D.n || 0) + 1;
      f.emit('grab', best.id, D.you, Y.x, Y.y, best.you ? 200 : 100);
      f.emit('grab', 'n' + D.n, D.you, Y.x, Y.y, 0);
    }
    // a tap lets go; with nobody holding you it is the costume's
    f.onTap = function (Y) {
      var D = Y.data;
      if (!D.hang) return false;
      var v = D.hv || [0, 0];
      D.hang = null; D.letgo = f.t;
      Y.setType(1); Y.vx = v[0] * 1.35; Y.vy = Math.max(v[1] * 1.35, 0) + 16; D.fly = true; Y.sleep = false;
      f.emit('stunt', 'letgo', D.you, Y.x, Y.y);
      return true;
    };
    return h;
  };

  // ------------------------------------------------- 12: do not wake the baby
  TT.hush = function (f, o) {
    f.noise = 0; f.crying = 0;
    f.addNoise = function (q, x, y, by) {
      if (f.crying) return;
      f.noise += q;
      if (q > 12) f.emit('noise', 'n', by, x, y, 0);
      if (f.noise > 100) { f.crying = f.t; f.emit('cry', 'baby', by === undefined ? -1 : by, o.x, o.y, 0); }
    };
    f.gauge('noise', function () { return f.crying ? 100 : f.noise; });
    f.every(function (f2, dt) {
      f.noise = Math.max(0, f.noise - 40 * dt);
      if (!f.crying) return;
      var r = (f.t - f.crying) * 34;
      f.w.bodies.forEach(function (b) {
        if (b.type !== 1 || b.data.cried) return;
        var dx = b.x - o.x, dy = b.y - o.y, d = Math.sqrt(dx * dx + dy * dy);
        if (d >= r) return;
        b.data.cried = true;
        f.w.wakeAround(b);
        var k = 30 * Math.min(1, 5 / Math.max(1, b.m));
        b.vx += dx / (d || 1) * k; b.vy += dy / (d || 1) * k * 0.4 + 5;
      });
    });
    f.after_ = function (A, B, M, vn, fresh) {
      if (vn < 7 || !fresh) return true;
      var soft = A.data.soft || B.data.soft, ya = f.isYou(A), yb = f.isYou(B), m = Math.min(ya || A.type !== 1 ? 10 : A.m, yb || B.type !== 1 ? 10 : B.m), Y = ya ? A : (yb ? B : null);
      var q = (soft ? 0.08 : 1) * ((A.mat === 'steel' && A.type === 1) || (B.mat === 'steel' && B.type === 1) ? 3 : 1) * vn * Math.min(10, m) / 10 * 0.9;
      f.addNoise(q, M.px[0], M.py[0], Y ? Y.data.you : A.by);
      if (soft && Y && !Y.data.sofa) { Y.data.sofa = true; f.emit('soft', soft, Y.data.you, Y.x, Y.y, 100); f.after(0, function () { Y.vx *= 0.1; Y.vy *= 0.1; Y.w *= 0.2; }); }
      return true;
    };
  };
  TT.cushion = function (f, id, x, y, w, h) { var b = f.wall(x, y, w, h, { mat: 'mat', id: id }); b.data.soft = id; b.fr = 1; return b; };
  /* n yous down softly and nobody awake */
  TT.softly = function (f, n, ev) {
    f.every(function () {
      if (f.crying || f.flags[ev]) return;
      if (f.yous.filter(function (Y) { return Y.data.sofa; }).length >= n) { f.flags[ev] = 1; f.emit('gag', ev, f.yous.length - 1, 0, 0, 200); }
    });
  };

  // ---------------------------------------------------- 13: planks and dinner
  TT.plank = function (f, id, x, y, L, side, o) {
    o = o || {};
    var T = o.tilt || 0.34, P = f.kin('crate', x, y, L, 0.9, { id: id, a: -side * T });
    P.brk = 0; P.fr = 0.7; P.data.side = side;
    P.data.hit = function (f2, Y, O, vn) {
      if (vn < 5 || P.data.locked) return;
      P.data.locked = true;
      var want = -P.data.side;
      P.data.side = want;
      f.tween(P, { da: -want * T - P.a, dur: o.dur || 0.22, p: 1 });
      f.emit('drop', id, Y.data.you, x, y, 75, P);
    };
    return P;
  };
  TT.meatball = function (f, x, y, t0, o) {
    o = o || {};
    if (t0 < 0) { f.after(0, function () { var b0 = f.ids.meatball; b0.setType(1); b0.sleep = false; f.w.cells = null; }); t0 = 999; }
    f.early = function (A, B) {                     // it rolls straight over yous
      var q = A.tag === 'meatball' ? B : (B.tag === 'meatball' ? A : null);
      if (!q || !f.isYou(q)) return undefined;
      if (!q.data.sauced) { q.data.sauced = true; f.emit('splat', 'sauced', q.data.you, q.x, q.y, 75); }
      return false;
    };
    var b = f.ball('steel', x, y, o.r || 2.4, mix({ id: 'meatball', m: 55, fr: 0.9, re: 0.12, type: 0 }, o));
    f.after(t0, function () { b.setType(1); b.sleep = false; b.vx = o.vx || 0; f.w.cells = null; });
    f.busy = function () { return !b.sleep && b.vx * b.vx + b.vy * b.vy > 4; };
    return b;
  };
  /* whoever is on the plate when dinner lands */
  TT.dinner = function (x0, x1) {
    return function (f) {
      for (var i = 0; i < f.yous.length; i++) { var Y = f.yous[i]; if (!Y.dead && Y.x > x0 && Y.x < x1 && Y.y < 7) { f.emit('gag', 'sauced', Y.data.you, Y.x, Y.y, 300); return; } }
    };
  };

  // --------------------------------------------------------- 14: the high note
  TT.note = function (f, x, y, R, by, sp) {
    f.rings = f.rings || [];
    f.rings.push({ x: x, y: y, R: R, t: f.t, by: by, sp: sp || 34, hit: {} });
    f.emit('note', 'ella', by === undefined ? -1 : by, x, y, 100);
    if (f.ringstep) return;
    f.ringstep = true;
    f.every(function () {
      f.rings.forEach(function (q) {
        var r = (f.t - q.t) * q.sp;
        if (r > q.R) return;
        f.w.bodies.forEach(function (b) {
          if (q.hit[b.id] || b.dead) return;
          var dx = b.x - q.x, dy = b.y - q.y;
          if (dx * dx + dy * dy > r * r) return;
          q.hit[b.id] = 1;
          if (b.mat === 'glass') {
            f.emit('smash', b.tag || 'glass', q.by === undefined ? -1 : q.by, b.x, b.y, 35, b);
            if (b.data.onbreak) b.data.onbreak(f, { data: {}, by: q.by });
            f.w.remove(b);
          } else if (b.type === 1 && b.m < 6) { f.w.wakeAround(b); b.vy += 9; }
        });
      });
    });
  };

  // ------------------------------------------------------- 15: throw and catch
  TT.egg = function (f, x, y, o) {
    o = o || {};
    var e = f.ball('rubber', x, y, 1.3, { id: 'egg', m: 1.5, re: 0.25, type: 0 }), who = null, D = e.data;
    D.last = -1; f.eggN = 0;
    f.gauge('held', function () { return who ? 1 : 0; });
    f.gauge('loose', function () { return !who && !e.dead && e.type === 1 && !e.sleep ? 1 : 0; });
    function grab(Y) {
      if (who || Y.dead || e.dead || (D.last === Y.data.you && f.t - D.tt < 0.6)) return;
      who = Y;
      var first = D.last < 0, k = o.slow || 0.75;
      e.setType(2); D.nc = Y; D.ghost = true; Y.data.egg = true; f.w.cells = null;
      if (!first && D.last !== Y.data.you) { f.eggN++; f.emit('gag', 'catch' + f.eggN, Y.data.you, Y.x, Y.y, 200 * f.eggN); }
      else if (first) f.emit('grab', 'egg', Y.data.you, Y.x, Y.y, 50);
      Y.vx *= k; Y.vy *= k;
    }
    f.every(function (f2, dt) {
      var Y, i;
      if (who) {
        Y = who;
        e.vx = 0; e.vy = 0; e.x = Y.x + Y.vx * dt; e.y = Y.y + 3.4; e.xf();
        if (!Y.data.fly || Y.dead) { who = null; Y.data.egg = false; e.setType(1); D.ghost = false; e.sleep = false; D.last = Y.data.you; D.tt = f.t; e.vx = 0; e.vy = 6; }
        return;
      }
      for (i = 0; i < f.yous.length; i++) {
        Y = f.yous[i];
        if (Y.dead || !Y.data.fly || f.t - Y.data.t0 < 0.05) continue;
        var dx = Y.x - e.x, dy = Y.y - e.y;
        if (dx * dx + dy * dy < 13) { grab(Y); break; }
      }
    });
    f.onTap = function (Y) {
      if (who !== Y) return false;
      who = null; Y.data.egg = false;
      e.setType(1); e.sleep = false; D.ghost = false; D.last = Y.data.you; D.tt = f.t;
      e.vx = Y.vx * 0.5 + Y.data.dir * 5; e.vy = Math.max(Y.vy * 0.5, 0) + (o.up || 36); Y.vy -= 8; e.by = Y.data.you;
      f.emit('stunt', 'throw', Y.data.you, Y.x, Y.y);
      return true;
    };
    f.after_ = function (A, B, M, vn) {
      if ((A === e || B === e) && !f.isYou(A) && !f.isYou(B) && e.type === 1 && vn > (o.brk || 30) && !(A.data.nest || B.data.nest)) { f.emit('splat', 'egg', e.by, e.x, e.y, 0); f.w.remove(e); return false; }
      return true;
    };
    return e;
  };
  TT.nest = function (f, x, y, w, h) { var n = f.wall(x, y, w, h, { mat: 'mat', id: 'nest' }); n.data.nest = true; return n; };

  // -------------------------------------------------------- 16: un-falling
  /* bricks: [{x, y, w, h  where it ends, fx, fy, fa  where it starts, t its
     moment, dur, arc, id, then}] */
  TT.unfall = function (f, bricks, o) {
    bricks.forEach(function (q) {
      var b = f.kin('crate', q.fx, q.fy, q.w, q.h, { id: q.id, a: q.fa || 0 }), dur = q.dur || 0.6, g = q.arc || 6;
      b.brk = 0; b.data.grp = 'un'; b.data.brick = q;
      f.after(q.t, function () {
        var x0 = b.x, y0 = b.y, a0 = b.a, t0 = f.t;
        b.data.moving = true;
        f.emit('un', 'brick', -1, q.x, q.y, 5, b);
        f.every(function (f2, dt) {
          if (b.data.done) return;
          var u = Math.min(1, (f.t + dt - t0) / dur), e = u * (2 - u);
          var tx = x0 + (q.x - x0) * u, ty = y0 + (q.y - y0) * e + 4 * g * u * (1 - u) * 0.25, ta = a0 * (1 - u);
          b.vx = (tx - b.x) / dt; b.vy = (ty - b.y) / dt; b.w = (ta - b.a) / dt;
          if (u < 1) return;
          b.data.done = true;
          f.after(1 / 100, function () { b.x = q.x; b.y = q.y; b.a = 0; b.c = 1; b.s = 0; b.vx = b.vy = b.w = 0; b.xf(); b.data.moving = false; if (q.then) q.then(f); });
        });
      });
      b.data.hit = function (f2, Y) {
        if (b.data.moving && b.vy > 8 && Y.y > b.y - 0.5) { Y.data.lift = (Y.data.lift || 0) + 1; if (Y.data.lift === 6) f.emit('ride', 'brick', Y.data.you, Y.x, Y.y, 150); }
      };
    });
    f.busy = function () { return f.t < (o.end || 5.2); };
  };
  /* courses of two bricks go back up, left and right, and the pot lands last
     and shuts the lid */
  TT.chimney = function (f, xl, xr, n, t0, t1, tc) {
    var h = 2.6, B = [], i, top = n * h;
    for (i = 0; i < n; i++) {
      var t = t0 + (t1 - t0) * (i / (n - 1));
      B.push({ x: xl, y: h / 2 + i * h, w: 1.6, h: h - 0.04, fx: -3.6 + (i % 4) * 1.1 - 1, fy: 0.9 + (i % 3) * 0.9, fa: 0.7 - (i % 5) * 0.4, t: t, dur: 0.55, arc: 7 });
      B.push({ x: xr, y: h / 2 + i * h, w: 1.6, h: h - 0.04, fx: xr + 1.6 - (i % 3) * 1.4, fy: 0.9 + (i % 3) * 0.9, fa: -0.6 + (i % 4) * 0.4, t: t + 0.12, dur: 0.55, arc: 7 });
    }
    B.push({ x: (xl + xr) / 2, y: top + 1, w: xr - xl + 3, h: 2, fx: -9, fy: 1, fa: 0.4, t: tc - 0.7, dur: 0.7, arc: 14, id: 'pot', then: function () {
      var m = f.yous.filter(function (Y) { return !Y.dead && Y.x > xl && Y.x < xr && Y.y < top; }).length;
      for (var j = 1; j <= m; j++) f.emit('gag', 'inside' + j, f.yous.length - 1, (xl + xr) / 2, top, 200 * j);
      f.emit('drop', 'pot', -1, (xl + xr) / 2, top, 0);
    } });
    f.stack = { xl: xl, xr: xr, top: top, shut: tc };
    TT.unfall(f, B, { end: tc + 0.2 });
  };
  TT.HALF = HALF;
})(typeof window !== 'undefined' ? window : globalThis);
