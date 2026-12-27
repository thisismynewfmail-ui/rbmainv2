/* TALL ORDER -- everything on the road, as it looks: hatches with a chef and a
   pile, tables with a hand up, bells on strings, lamps, dogs, trolleys, other
   waiters, dropped ice creams and the doorways between rooms.

   What each does is in rules.js.  Here each is a factory: TO.art.hatch({...})
   gives back a maker, and a map puts makers of its own (or these with other
   colours) under the letter they stand for:

     art: { T: TO.art.hatch({counter: '#3f9a6a', awning: ['#fff', '#e8584a']}), S: TO.art.table({cloth: '#ffd23a'}) }

   A maker is function (w, e) and gives back a thing, all of it optional:
     bake(b, h)      what never moves, once, into the scenery.  b is a PK.kit
                     builder standing at the thing's own place on the road and
                     looking back at the player: +x is the right of the screen,
                     +z comes towards the camera.  h is the same for what hangs
     update(dt, d)   d studs still to go
     draw(g, d)      world coordinates: x = -s, z = e.z
     on: {take, serve, bump, ...}   told when the rules do that to it
     free()  */
(function (global) {
  'use strict';
  var PK = global.PK, TO = PK.TO, X = PK.xf, K = TO.K, D = TO.D, TAU = Math.PI * 2, PI = Math.PI;
  var sin = Math.sin, cos = Math.cos, abs = Math.abs, max = Math.max, min = Math.min;
  var clamp = PK.clamp, lerp = PK.lerp, shade = PK.color.shade, smooth = PK.smooth;
  var A = TO.art = {};
  var FACE = X.make(0, 0, 0, 0, PI, 0, 1);

  // ================================================================== shared
  if (global.Textures && Textures.registerPainter) {
    var plate = function (c, x, y, r) { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); c.lineWidth = 7; c.stroke(); c.beginPath(); c.arc(x, y, r * 0.58, 0, TAU); c.stroke(); };
    Textures.registerPainter('to_take', function (c) {          // a plate, coming up
      c.strokeStyle = '#a85a10'; c.fillStyle = '#fff6d8'; c.lineJoin = 'round'; plate(c, 64, 82, 34);
      c.fillStyle = '#ffffff'; c.beginPath(); c.moveTo(64, 6); c.lineTo(96, 42); c.lineTo(76, 42); c.lineTo(76, 60); c.lineTo(52, 60); c.lineTo(52, 42); c.lineTo(32, 42); c.closePath(); c.stroke(); c.fill();
    });
    Textures.registerPainter('to_give', function (c) {          // a knife and a fork
      c.strokeStyle = '#0f6a3a'; c.fillStyle = '#f2fff2'; c.lineJoin = 'round'; plate(c, 64, 64, 31);
      c.lineCap = 'round'; c.lineWidth = 9; c.strokeStyle = '#ffffff';
      [[14, 26, 14, 104], [6, 26, 6, 48], [22, 26, 22, 48], [6, 48, 22, 48], [114, 24, 114, 104], [120, 28, 120, 60]].forEach(function (l) { c.beginPath(); c.moveTo(l[0], l[1]); c.lineTo(l[2], l[3]); c.stroke(); });
    });
    Textures.registerPainter('to_star', function (c) {
      c.fillStyle = '#ffd23a'; c.strokeStyle = '#a85a10'; c.lineWidth = 8; c.lineJoin = 'round'; c.beginPath();
      for (var i = 0; i < 10; i++) { var a = -PI / 2 + i * PI / 5, r = i % 2 ? 26 : 54; c[i ? 'lineTo' : 'moveTo'](64 + cos(a) * r, 66 + sin(a) * r); }
      c.closePath(); c.stroke(); c.fill();
    });
  }
  /* A mat on the road beside an offer: gold gives you plates, green takes
     them.  It covers just what counts. */
  TO.mat = function (b, e, kind, o) {
    o = o || {};
    var q = o.offer || { reach: 2.2, deep: 4 }, s0 = q.reach - 0.6, s1 = o.out || 6.7, wide = s1 - s0, x = e.side * (s0 + s1) / 2, long = q.deep * 2 + 0.4;
    var c = o.c || (kind === 'take' ? '#ffc42e' : '#39bf66');
    b.box(x, 0.02, 0, wide, 0.13, long, shade(c, -0.22), { t: 'pk_soft' });
    b.box(x, 0.06, 0, wide - 0.5, 0.12, long - 0.5, c, { t: 'pk_soft', glow: 0.35, st: 1 });
    b.add('box', x, 0.20, 0, min(wide, 3.6), 3.6, 0.01, '#ffffff', { r: [-PI / 2, 0, 0], a: -1, dec: o.dec || (kind === 'take' ? 'to_take' : 'to_give'), glow: 0.4 });
  };
  /* How many, on a board over the pile or the table.  k 0..1 lets it pop in and out. */
  TO.board = function (g, w, x, y, z, n, kind, k) {
    if (k <= 0.01) return;
    var t = w.t, s = PK.ease.outBack(k), m = X.mul(X.make(x, y + sin(t * 3 + z) * 0.12, z, 0, 0, sin(t * 2.1 + z) * 0.04, s), FACE), gold = kind === 'take', wide = n > 9 ? 3.5 : 2.9;
    g.pushXf('pk_soft', X.mul(m, X.make(0, 0, -0.06, 0, 0, 0, wide + 0.3, 2.1, 0.12)), gold ? '#8a4a10' : '#0f5a32', 1, 0, 0, 0.3);
    g.pushXf('pk_soft', X.mul(m, X.make(0, 0, 0, 0, 0, 0, wide, 1.8, 0.14)), gold ? '#ffc42e' : '#39bf66', 1, 0, 0, 0.55);
    g.pushXf('pk_taper', X.mul(m, X.make(0, -1.05, -0.02, PI, 0, 0, 0.8, 0.5, 0.1)), gold ? '#ffc42e' : '#39bf66', 1, 0, 0, 0.55);
    TO.number(g, X.mul(m, X.make(0, 0, 0.09, 0, 0, 0, 1)), (gold ? '+' : '-') + n, 1.62, 'white');
  };
  /* somebody at a table made of a few blocks, for the back of the room */
  TO.sitter = function (b, x, y, z, yaw, o) {
    o = o || {};
    var skin = o.skin || TO.SKINS[PK.hash(x + '/' + z) % 6], top = o.top || ['#d8584a', '#4a86d8', '#e8b23a', '#5aa86a', '#a86ad0', '#f2f2ee'][PK.hash(z + ':' + x) % 6], legs = o.legs || '#3a4152';
    b.push(x, y, z, 0, yaw, 0);
    b.box(0, 1.55, 0, 1.9, 1.95, 1.0, top); b.box(0, 1.35, 0.8, 1.7, 0.8, 2.0, legs); b.box(-0.46, 0, 1.6, 0.8, 1.6, 0.8, legs); b.box(0.46, 0, 1.6, 0.8, 1.6, 0.8, legs);
    b.box(-1.35, 1.7, 0.35, 0.75, 0.75, 1.9, top); b.box(1.35, 1.7, 0.35, 0.75, 0.75, 1.9, top); b.up('pk_plump', 0, 3.55, 0, 1.25, 1.25, 1.25, skin);
    if (o.hair !== 0) b.up('pk_soft', 0, 4.35, -0.1, 1.4, 0.65, 1.4, o.hair || ['#3a2a22', '#8a5a2e', '#d8b04a', '#2a2a30', '#b8b8c0'][PK.hash(z + '-' + x) % 5]);
    b.pop();
  };
  function yawIn(side) { return side > 0 ? PI / 2 : -PI / 2; }        // a puppet beside the road, facing it

  // ================================================================== offers
  /* A hatch.  o: counter, top, awning [two colours], pole, chef (w, e) -> a
     puppet or null, at (how far out the pile is), high (how high it stands),
     stand (b, e) builds something else instead of the counter */
  A.hatch = function (o) {
    o = o || {};
    var at0 = o.at || 7.7, high = o.high === undefined ? 3.45 : o.high;
    return function (w, e) {
      var side = e.side, x = -side * at0, chef = o.chef === null ? null : (o.chef ? o.chef(w, e) : TO.dress('chef', { skin: TO.SKINS[Math.floor(e.r * 6)] })), left = e.n, k = 0, bob = 0, cheer = 0;
      if (chef) { chef.pos = [-side * (at0 + 2.5), o.chefY || 0, e.z]; chef.yaw = yawIn(side); chef.to('idle', 0); chef.update(e.r); }
      if (!e.pile) { e.pile = []; for (var i = 0; i < e.n; i++) e.pile.push(w.S.hue()); if (e.odd) e.pile[min(2, e.n - 1)] = e.odd; }
      return {
        bake: function (b, h) {
          TO.mat(b, e, 'take', { offer: w.S.offers[e.k], c: o.mat });
          if (o.stand) o.stand(b, e, h); else {
            var c = o.counter || '#d8584a', aw = o.awning || ['#ffffff', '#e8584a'], z, sx = side * at0;
            b.box(sx, 0, 0, 2.3, high - 0.3, 6.4, c); b.box(sx, high - 0.32, 0, 2.9, 0.32, 7, o.top || '#fff2d8'); b.box(sx - side * 1.17, 0.5, 0, 0.12, high - 1.3, 5.6, shade(c, 0.22));
            b.box(sx + side * 0.9, high, -3.1, 0.3, 4.6, 0.3, o.pole || '#fff2d8'); b.box(sx + side * 0.9, high, 3.1, 0.3, 4.6, 0.3, o.pole || '#fff2d8');
            for (z = 0; z < 6; z++) b.add('box', sx + side * 0.2, high + 4.7, -2.95 + z * 1.18, 3.5, 0.24, 1.18, aw[z % 2], { r: [0, 0, side * 0.24] });
          }
        },
        update: function (dt, d) {
          k = PK.approach(k, d < 72 && !e.off ? 1 : 0, 9, dt);
          if (chef && d < 70 && d > -14) {
            cheer = max(0, cheer - dt); chef.to(cheer > 0 ? 'cheer' : d < 26 && !e.off ? 'wave_on' : 'idle', 0.15); chef.update(dt);
          }
          bob = max(0, bob - dt * 6);
          left = e.off ? w.pileLeft(e) : e.n;
        },
        draw: function (g, d) {
          var i, T = w.tower;
          for (i = 0; i < left; i++) T.one(g, e.pile[i], [x + jig(i) * 0.05, high + 0.02 + i * K.pitch * (1 - bob * 0.1), e.z + jig(i + 9) * 0.05], [0, 0, 0], 1, null);
          if (chef) chef.draw(g, { far: d > 45, plain: 1 });
          TO.board(g, w, x - side * 0.2, max(high + 2.0 + e.n * K.pitch, 7.2), e.z, e.n, 'take', k);
        },
        /* where plate i of the pile is taken from */
        from: function (i) { return [x, high + 0.2 + (e.n - 1 - i) * K.pitch, e.z]; },
        on: { take: function () { cheer = 1.4; bob = 1; } }
      };
    };
  };
  function jig(i) { var v = sin(i * 91.7 + 13.1) * 43758.5453; return (v - Math.floor(v)) * 2 - 1; }

  /* A table with somebody at it who has asked for plates.  o: cloth, wood,
     at, high (its top), who (w, e, i) -> puppet, seats, stand (b, e) */
  A.table = function (o) {
    o = o || {};
    var at0 = o.at || 8.7, high = o.high === undefined ? 2.95 : o.high;
    return function (w, e) {
      var side = e.side, x = -side * at0, folk = [], k = 0, n = o.seats || 2, i, a, got = 0, critic = e.k === 'C';
      for (i = 0; i < n; i++) {
        a = critic && i === 0 ? TO.dress('critic') : o.who ? o.who(w, e, i) : i === 0 ? w.someone() : PK.mannequin({ skin: TO.SKINS[(i + e.beat) % 6], top: ['#5a86d8', '#e8785a', '#5ab88a', '#d8a83a'][(e.beat + i * 2) % 4], legs: '#3a4152' });
        if (critic && i) break;
        a = new TO.Guest(w, a, { s: side * (at0 + 2.5), z: e.z + (n < 2 || critic ? 0 : (i - (n - 1) / 2) * 3.4), yaw: yawIn(side) });
        folk.push(a); w.guests.push(a);
      }
      var hand = folk[0];
      return {
        folk: folk,
        bake: function (b, h) {
          TO.mat(b, e, 'give', critic ? { dec: 'to_star' } : null);
          if (o.stand) { o.stand(b, e, h); return; }
          var c = o.cloth || '#ffffff', sx = side * at0;
          b.box(sx, high - 0.28, 0, 4.0, 0.28, 7.6, c); b.box(sx, high - 1.05, 0, 4.1, 0.8, 7.7, shade(c, -0.06), { t: 'pk_soft' });
          b.legs(0, 0, 0, 0, '#000');
          b.box(sx - 1.5, 0, -3.1, 0.42, high - 0.3, 0.42, o.wood || '#8a5a34'); b.box(sx + 1.5, 0, -3.1, 0.42, high - 0.3, 0.42, o.wood || '#8a5a34'); b.box(sx - 1.5, 0, 3.1, 0.42, high - 0.3, 0.42, o.wood || '#8a5a34'); b.box(sx + 1.5, 0, 3.1, 0.42, high - 0.3, 0.42, o.wood || '#8a5a34');
          for (var i = 0; i < folk.length; i++) {
            var z = -(folk[i].a.pos[2] - e.z);
            b.box(side * (at0 + 2.6), 0, z, 1.9, 1.62, 1.9, o.wood || '#8a5a34'); b.box(side * (at0 + 3.6), 1.4, z, 0.3, 3.0, 1.9, o.chair || '#c8784a');
          }
        },
        update: function (dt, d) {
          k = PK.approach(k, d < 72 && !e.off ? 1 : 0, 9, dt);
          if (hand && !e.off && d < 60 && d > -4 && hand.busy <= 0) hand.act(critic ? 'think' : 'wave', critic ? 2.2 : 1.6);
        },
        draw: function (g, d) {
          for (var i = 0; i < folk.length; i++) folk[i].draw(g, d > 45);
          TO.board(g, w, x, 7.1, e.z, e.n, 'give', k);
        },
        /* where plate i of so many comes down */
        seat: function (i, of) { var row = min(4, of), c = i % 4, r = Math.floor(i / 4); return [x + side * (1.0 - (r % 2) * 1.6), high + 0.02 + Math.floor(r / 2) * 0.3, e.z + (c - (row - 1) / 2) * 1.75]; },
        on: {
          serve: function () { folk.forEach(function (f) { f.act('cheer', 1.6, 'star'); }); },
          off: function () { got++; }
        }
      };
    };
  };

  // ============================================================== for the top
  /* five bells on cords, always at the height of the top of your stack */
  A.bells = function (o) {
    o = o || {};
    return function (w, e) {
      var g = w.g, pf = A.bells.pf && A.bells.g === g ? A.bells.pf : (A.bells.g = g, A.bells.pf = g.prefab([
        { t: 'bell', p: [0, 0, 0], s: [1.25, 1.3, 1.25], c: '#ffc02e', m: 'metal' }, { t: 'pk_loop', p: [0, -0.52, 0], s: [1.42, 0.5, 1.42], c: '#ffe07a', m: 'metal' }, { t: 'pk_ball', p: [0, -0.68, 0], s: [0.36, 0.36, 0.36], c: '#c8801a', m: 'metal' },
        { t: 'pk_ball', p: [0, 0.72, 0], s: [0.3, 0.3, 0.3], c: '#ff5a6a' }]));
      var swing = [0, 0, 0, 0, 0], t = e.r * 9, y = 0;
      return {
        update: function (dt, d) { t += dt; for (var i = 0; i < 5; i++) if (swing[i]) swing[i] = max(0, swing[i] - dt * 0.9); var to = w.S.height() + K.tray + 0.5; y = y ? PK.approach(y, to, 7, dt) : to; },
        draw: function (g) {
          for (var i = 0; i < 5; i++) {
            var z = e.z + (i - 2) * 3.2, x = -TO.bellS(e, i), a = w.hang + sin(t * 2 + i) * 0.03 + sin(t * 15) * swing[i] * 0.75, up = y + 0.75, len = 15, gone = e.many === 5 ? 1 : 0, rung = e.rung && e.rung[i];
            var m = X.mul(X.make(x, up + len, z, 0, 0, a, 1), X.make(0, -len, 0, 0, 0, 0, 1));
            g.pushXf('pk_stick', X.mul(m, X.make(0, len / 2 + 0.7, 0, 0, 0, 0, 0.09, len, 0.09)), '#fff2d0', 1, 0, 0, 0.3);
            OPT.glow = rung ? 0.55 : 0.12; OPT.flash = swing[i] > 0.85 ? 0.5 : 0; g.stampXf(pf, m, OPT);
          }
        },
        on: { bell: function (i) { swing[i] = 1; if (e.many === 5) swing = [1, 1, 1, 1, 1]; } }
      };
    };
  };
  var OPT = {};

  /* A chef who throws.  o: chef (w, e), call (what he shouts), item (his own
     way of throwing) */
  A.thrower = function (o) {
    o = o || {};
    return function (w, e) {
      var side = e.r2 < 0.5 ? -1 : 1, goal = TO.onto(e) * 2.8, chef = o.chef ? o.chef(w, e) : TO.dress('chef'), thrown = false, t = 0, k = 0, ids = [w.S.hue(), w.S.hue(), w.S.hue()], from = [-side * 8.2, 5.2, e.z], ring = 1, miss = null;
      if (goal) side = PK.sign(goal);
      chef.pos = [-side * 9, 1.4, e.z]; chef.yaw = PI + side * 0.75; chef.to('idle', 0); from[0] = -side * 8.4;
      chef.update(0.5);
      return {
        bake: function (b) { b.box(side * 9, 0, 0, 3.2, 1.4, 3.2, '#c08a54', { t: 'pk_soft' }); b.box(side * 9, 1.0, 0, 3.4, 0.4, 3.4, '#d9ab6c', { st: 1 }); },
        update: function (dt, d) {
          var eta = w.S.eta(e);
          k = PK.approach(k, d < 60 && !e.off ? 1 : 0, 8, dt); ring = PK.approach(ring, e.got ? 0 : 1, 14, dt);
          if (!thrown && eta < 1.5 && d > 0) { thrown = true; chef.to('throw', 0.05); chef.squash(0.3); w.play('whoosh', { pitch: 3, vol: 0.7 }); w.play('whistle', { vol: 0.35, pitch: 2 }); }
          if (thrown && chef.t > 0.6) chef.to(e.got ? 'cheer' : 'idle', 0.2);
          if (thrown && !e.off) t = clamp(1 - eta / 1.5, 0, 1);
          chef.update(dt);
        },
        draw: function (g, d) {
          var T = w.tower, y = K.tray + w.S.height() + 0.1, i, u, p;
          chef.draw(g, { far: d > 45, plain: 1 });
          if (d > 0 && !e.off) {
            var r = 1 + 0.08 * sin(w.t * 8) + (1 - t) * 0.5;
            g.pushXf('torus', X.make(-goal, y, e.z, 0, w.t * 2, w.hang, 3.1 * r * k, 1.1, 3.1 * r * k), '#fff6b0', 1, 0, 2, 1);
            g.pushXf('pk_drum', X.make(-goal, y, e.z, 0, 0, w.hang, 2.7 * r * k, 0.05, 2.7 * r * k), '#fff6b0', 0.22, 0, 2, 1);
            g.pushXf('box', X.make(-goal, 0.10, e.z, -PI / 2, 0, 0, 2.6 * k, 2.6 * k, 0.02), '#ffffff', -0.35 * k, 0, 0, 1, Textures.decal('pk_blob'));
            if (!thrown && d < 48) w.shout(g, [-side * 8.6, 10.4, e.z], o.call || 'ORDER UP!');
          }
          for (i = 0; i < 3; i++) {
            if (!thrown) { T.one(g, ids[i], [-side * 9.2, 5.7 + i * K.pitch, e.z - 1.2], [0, 0, 0], 1, null); continue; }
            if (e.off) continue;
            u = clamp(t * 1.12 - i * 0.05, 0, 1); p = [lerp(from[0], -goal, u), lerp(6, y + i * K.pitch, u) + sin(u * PI) * 6, e.z - (1 - u) * 1.5];
            T.one(g, ids[i], p, [(1 - u) * 0.6, u * 15 + i, sin(u * 9) * 0.25 * (1 - u)], 1, null);
          }
        },
        ids: ids,
        on: {}
      };
    };
  };

  /* A low lamp: only a tall stack reaches it.  o: c (its shade), glow, prop (g, m) */
  A.lamp = function (o) {
    o = o || {};
    return function (w, e) {
      var s = TO.onto(e) * 2.8, sway = 0, v = 0, pf = o.pf ? o.pf(w.g) : w.g.prefab([{ t: 'pk_cup', p: [0, 0.75, 0], s: [2.7, 1.5, 2.7], c: o.c || '#ff7a3a', r: [PI, 0, 0] }, { t: 'pk_ball', p: [0, 0.15, 0], s: [1.15, 1.15, 1.15], c: o.glow || '#fff0b0', m: 'neon', glow: 1 },
        { t: 'pk_loop', p: [0, 0.05, 0], s: [2.8, 0.6, 2.8], c: shade(o.c || '#ff7a3a', 0.35) }, { t: 'cyl', p: [0, 1.6, 0], s: [0.6, 0.5, 0.6], c: '#3a3040' }]);
      return {
        update: function (dt) { v += (-sway * 30 - v * 1.6) * dt; sway += v * dt; },
        draw: function (g) {
          var len = 16, m = X.mul(X.make(-s, 10.2 + len, e.z, 0, 0, w.hang + sway, 1), X.make(0, -len, 0, 0, 0, 0, 1));
          g.pushXf('pk_stick', X.mul(m, X.make(0, len / 2 + 1.8, 0, 0, 0, 0, 0.13, len, 0.13)), '#3a3040', 1, 0, 0, 0);
          g.stampXf(pf, m, null);
          g.pushXf('box', X.make(-s, 0.09, e.z, -PI / 2, 0, 0, 7, 7, 0.02), '#ffffff', -0.5, 0, 0, 1, Textures.decal('to_pool'));
        },
        on: { lamp: function (way) { v += -way * 5; } }
      };
    };
  };
  if (global.Textures && Textures.registerPainter) Textures.registerPainter('to_pool', function (c) {
    var q = c.createRadialGradient(64, 64, 4, 64, 64, 62); q.addColorStop(0, 'rgba(255,244,190,.95)'); q.addColorStop(0.6, 'rgba(255,236,160,.45)'); q.addColorStop(1, 'rgba(255,236,160,0)'); c.fillStyle = q; c.fillRect(0, 0, 128, 128);
  });

  // ============================================================= for the feet
  /* somebody pushes a chair back, right into the road */
  A.chair = function (o) {
    o = o || {};
    return function (w, e) {
      var side = TO.onto(e), a = o.who ? o.who(w, e) : w.someone(), out = 0, said = 0, pose = 'think';
      a.to('sit', 0); a.yaw = yawIn(side) + PI; a.pos = [0, 0, e.z]; a.update(0.3);
      return {
        bake: function (b) { var sx = side * 10.2; b.box(sx, 2.7, 0, 4, 0.3, 5.4, o.cloth || '#ffffff', { t: 'pk_soft' }); b.up('cyl', sx, 0, 0, 0.7, 2.7, 0.7, '#5a4a3a'); b.up('cyl', sx, 0, 0, 2.4, 0.3, 2.4, '#5a4a3a'); },
        update: function (dt, d) {
          var eta = w.S.eta(e);
          if (eta < 2.4 && !said) { said = 1; }
          if (eta < 1.45 && said === 1) { said = 2; w.play('creak', { pitch: 5, vol: 0.8 }); a.to('sit', 0.1); a.squash(0.25); }
          out = PK.approach(out, said > 1 ? 1 : 0, 8, dt);
          a.pos[0] = -side * lerp(7.0, 2.05, PK.ease.outBack(clamp(out, 0, 1)));
          a.update(dt);
          if (said === 1) { a.out.ra = -1.5; a.out.ro = -0.5; a.out.nod = 0.45; a.out.turn = -0.3; }
        },
        draw: function (g, d) {
          var x = a.pos[0], c = o.chair || '#c8784a';
          a.draw(g, { far: d > 45, plain: 1 });
          g.shape('box', x, 0.85, e.z, 2.0, 1.55, 2.0, c); g.shape('box', x + side * 1.05, 2.9, e.z, 0.3, 3.2, 2.0, shade(c, 0.15));
          if (said && d > 2) w.bang(g, [x, 7.4, e.z], out);
        },
        on: { bump: function () { a.face('shock', 1); a.play('hit', 0.5, true); } }
      };
    };
  };
  /* a pudding trolley going across, 3 wide */
  A.trolley = function (o) {
    o = o || {};
    return function (w, e) {
      var way = TO.onto(e), mid = way * (0.9 + e.r * 0.8), a = o.who ? o.who(w, e) : TO.dress('porter', { skin: TO.SKINS[Math.floor(e.r2 * 6)] }), s = way * -14, pf, wob = 0, ph = 0, sq = 0;
      pf = o.pf ? o.pf(w.g) : trolley(w.g, o);
      a.to('push', 0);
      return {
        update: function (dt, d) {
          var eta = max(-1.6, d / max(4, w.S.v)), was = s;
          s = mid - way * eta * 5.2; ph += dt * 9; wob = max(0, wob - dt * 2);
          a.pos = [-(s - way * 3.3), 0, e.z]; a.yaw = -way * PI / 2; a.speed = 5.2; a.update(dt);
          if ((sq -= dt) < 0 && abs(d) < 34) { sq = 0.42; w.play('squeak', { vol: 0.16 * clamp(1 - abs(d) / 34, 0, 1), pitch: -5 }); }
          void was;
        },
        draw: function (g, d) {
          if (abs(s) > 15) return;
          a.draw(g, { far: d > 45, plain: 1 });
          g.stampXf(pf, X.make(-s, 0, e.z, 0, -way * PI / 2, sin(ph) * 0.012 + sin(ph * 3) * wob * 0.1, 1), null);
          if (d > 2 && d < 40) w.bang(g, [-s, 7.6, e.z], 1);
        },
        on: { bump: function () { wob = 1; a.face('shock', 1); a.play('hit', 0.5, true); } }
      };
    };
  };
  function trolley(g, o) {
    var b = PK.kit(5), c = o.c || '#4a86d8';
    b.wheel(-1.1, 0.4, 1.1, 0.8, 0.25); b.wheel(1.1, 0.4, 1.1, 0.8, 0.25); b.wheel(-1.1, 0.4, -1.1, 0.8, 0.25); b.wheel(1.1, 0.4, -1.1, 0.8, 0.25);
    b.box(0, 0.8, 0, 2.6, 0.3, 3.0, c, { t: 'pk_soft' }); b.box(0, 2.6, 0, 2.6, 0.3, 3.0, c, { t: 'pk_soft' }); b.legs(2.5, 2.9, 2.7, 0.18, '#e8eef5', { m: 'metal' });
    b.put('trifle', -0.2, 2.9, 0.5, { k: 0.62 }); b.put('jelly', 0.2, 2.9, -0.9, { k: 0.55, col: '#5ad06a' }); b.put('cupcake', 0.5, 1.1, 0.4, { k: 0.6 }); b.put('cupcake', -0.5, 1.1, -0.5, { k: 0.6 });
    return g.prefab(b.parts);
  }
  A.trolley.build = trolley;

  /* another waiter, coming the other way, with more plates than you */
  A.waiter = function (o) {
    o = o || {};
    return function (w, e) {
      var s = TO.onto(e) * 2.2, a = o.who ? o.who(w, e) : w.someone(), n = 38 + Math.floor(e.r * 12), z = 0, t = e.r * 9, tut = 0;
      a.carry = { two: 1, load: 0.8, lean: 0, sway: 0, strain: 0, air: -1 }; a.to('to_carry', 0); a.yaw = PI;
      return {
        update: function (dt, d) {
          t += dt; z = e.z + clamp(d / max(4, w.S.v), -2, 4) * 5; tut = max(0, tut - dt);
          a.pos = [-s, 0, z]; a.speed = 6; a.carry.lean = -sin(t * 1.3) * 0.03; a.update(dt);
          if (tut > 0) { a.out.turn = sin(t * 14) * 0.4; }
        },
        draw: function (g, d) {
          if (d > 90) return;
          var T = w.tower, i, x = -s, y = 6.35, lean = sin(t * 1.3) * 0.035;
          a.draw(g, { far: d > 45, plain: 1 });
          g.stamp(T.tray, x, 6.3, z, null);
          for (i = 0; i < n; i++) { T.one(g, i * 3 + e.beat, [x - sin(lean * i / 8) * i * 0.1, y + 0.05 + i * K.pitch, z], [0, 0, lean], 1, null); }
          if (d > 2 && d < 34) w.bang(g, [x, 6.5, z - 2.2], 1);
        },
        on: { bump: function () { tut = 0.8; w.play('laugh', { vol: 0.3, pitch: 2 }); } }
      };
    };
  };

  /* somebody has dropped an ice cream */
  A.ice = function (o) {
    o = o || {};
    return function (w, e) {
      var s = TO.onto(e) * 2.6, c = o.c || ['#ff9fd0', '#8fe0c0', '#ffe08a'][Math.floor(e.r * 3)], kid = PK.mannequin({ skin: TO.SKINS[Math.floor(e.r2 * 6)], top: '#ff7a5a', legs: '#4a6ad8', scale: 0.68 }), side = s ? PK.sign(s) : e.r < 0.5 ? -1 : 1, splat = 0;
      kid.pos = [-side * 6.9, 0, e.z + 1]; kid.yaw = yawIn(side) + side * 0.4; kid.to('sad', 0); kid.face('sad', 1e9); kid.update(0.4);
      return {
        bake: function (b) {
          b.up('cyl', s, 0.02, 0, 3.0, 0.10, 2.7, c); b.up('cyl', s + 0.9, 0.02, 0.7, 1.3, 0.10, 1.2, c); b.up('cyl', s - 1.0, 0.02, -0.6, 1.2, 0.10, 1.1, c); b.up('pk_plump', s - 0.35, 0.05, 0.1, 1.5, 0.85, 1.4, shade(c, 0.3)); b.up('pk_ball', s - 0.1, 0.6, 0.2, 0.42, 0.42, 0.42, '#e0203a');
          b.add('cone', s + 0.75, 0.62, 0.15, 0.95, 1.9, 0.95, '#d99a4a', { r: [0, 0.4, 2.0] });
        },
        update: function (dt, d) { splat = max(0, splat - dt); if (d < 60) kid.update(dt); if (abs(d) < 26) kid.out.turn = clamp(PK.wrapAngle(Math.atan2(-w.S.s - kid.pos[0], w.S.z - kid.pos[2]) - kid.yaw), -1, 1) * 0.6; },
        draw: function (g, d) { kid.draw(g, { far: d > 45, plain: 1 }); if (d > 3 && d < 40) w.bang(g, [-s, 3.4, e.z], 0.7); },
        on: { slip: function () { w.fx.splash([-w.S.s, 0.3, w.S.z], c, 0.7); kid.face('happy', 2); kid.to('clap', 0.1); } }
      };
    };
  };

  /* Frank: asleep right across the road (D), or on his way somewhere (d) */
  A.frank = function (o) {
    o = o || {};
    return function (w, e) {
      var f = new TO.Frank(w, { len: (o.len || 0) + w.frankLen, coat: o.coat }), way = TO.onto(e), asleep = e.k === 'D', head = way || (e.r < 0.5 ? -1 : 1), s = 0, z = e.z, done = 0;
      f.sleep = asleep ? 1 : 0; f.walk = asleep ? 0 : 6;
      var edge = 0.6 + e.r * 1.4;                    // as far as he will be when we meet
      return {
        frank: f,
        update: function (dt, d) {
          f.update(dt);
          if (!asleep) { s = way * edge - way * clamp(d / max(4, w.S.v), -2.5, 6) * 5.4; if (d < 14 && !done && d > 0) { done = 1; w.play('woof', { vol: 0.5, pitch: 3 }); f.bark = 1; } }
        },
        draw: function (g, d) {
          // long enough to lie from wall to wall with his nose poking out at one end
          if (asleep) f.draw(g, TO.lie(-head * (4.4 + f.len * 0.12), 0, z, -head * PI / 2)); else f.draw(g, TO.lie(-s, 0, z, -way * PI / 2));
          if (d > 3 && d < 40) w.bang(g, [asleep ? 0 : -s, asleep ? 3.4 : 4.2, z], 0.7);
        },
        on: { bump: function () { f.yawn = 1; f.sleep = asleep ? 1 : 0; }, nick: function () { f.yawn = 0.8; }, over: function () { f.yawn = 0.7; } }
      };
    };
  };

  // ================================================================ doorways
  /* The wall between two rooms, or a leaning gap in the middle of one.
     o: c (posts), wall, wallTop, tall, stand (b, e, tilt) */
  A.door = function (o) {
    o = o || {};
    return function (w, e) {
      var a = e.a === '/' ? 10 * D : e.a === '\\' ? -10 * D : 0, wide = a ? 2.3 : 2.9, flash = 0;
      return {
        bake: function (b) {
          if (o.stand) { o.stand(b, e, a, wide); return; }
          var c = o.c || '#fff2d8', wall = o.wall || '#e0a878', tall = o.tall || 26, i, s;
          for (i = -1; i < 2; i += 2) {
            s = i * (wide + 0.75);
            b.add('box', s - sin(-a) * tall / 2, tall / 2 * cos(a), 0, 1.3, tall, 1.6, c, { r: [0, 0, -a] });
            for (var y = 2; y < tall; y += 4) b.add('pk_soft', s + sin(a) * y - i * 0.72, y * cos(a), 0, 0.3, 1.1, 1.2, '#ffd23a', { r: [0, 0, -a], glow: 0.5 });
            b.box(i * (wide + 1.4 + 9.6), 0, 0, 19.2, a ? 9 : 11, 1.0, wall); b.box(i * (wide + 1.4 + 9.6), a ? 9 : 11, 0, 19.6, 0.6, 1.5, c);
          }
        },
        update: function (dt) { flash = max(0, flash - dt * 2); },
        on: { door: function (clean) { flash = clean ? 1 : 0; } }
      };
    };
  };
  /* a note that something is happening, for a map that wants to draw nothing */
  A.nothing = function () { return function () { return {}; }; };
  void TAU; void smooth;
})(typeof window !== 'undefined' ? window : globalThis);
