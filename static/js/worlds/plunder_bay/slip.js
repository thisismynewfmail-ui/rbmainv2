/* Plunder Bay -- Shipwright's Slip (app/game/maps/events/plunder_bay/slip.py).

   The island's own moving scenery, its arrival scene and its picture.  The
   launch itself -- the hull going down the slip, the plunge, the wave -- is
   the twist's (static/js/worlds/plunder_bay_twists.js), which hands on how
   it is going in ``PBLaunch`` ({st: ready / knocking / sliding / afloat,
   t0, splash, hull: where she is drawn now}).

     slip_bunting     bunting strung from pole to pole, fluttering
     slip_flags       the festival flags at the tops of the poles
     slip_crowd       the crowd in the stands -- and on their feet, hats in the
                      air, when she goes
     slip_band        the shipyard band on the hilltop, playing
     slip_sawyers     two sawyers at the saw pit, the top man and the pit man
     slip_forge       the smith at his anvil, sparks flying, the bellows going
     slip_steambox    the steam box steaming, a plank drawn out of it to bend
     slip_ropewalk    a rope being laid down the rope walk, the strands twisting
     slip_crane       the quay cranes lifting their loads up and down
     slip_dignitary   the sponsors on the christening stands with their
                      bottles -- one breaks first time, one does not
     slip_caulkers    caulkers on the scaffolding, mallets going
     slip_dog         the yard's dog, trotting about -- and barking at the launch
     slip_cat         the ship's cat, who will not get off -- and rides her down
     slip_boats       rowing boats going round the basin
     slip_confetti    confetti over the stands at the launch
     slip_smoke       smoke from the forge's chimney and the steam box's stack
     slip_bell        the launch bell in its frame by the stands, rung while
                      the mallets go and again as she goes
     slip_salute      the saluting battery's guns: a salute as she goes down
                      the ways, and again when the next hull is on them */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  var BUNT = ['#c8302a', '#f2ece0', '#2a5aa8', '#e0b040', '#3a8a4a'];

  /* The launch as the twist tells it: is she going (or just gone)? */
  function launch() { return global.PBLaunch || { st: 'ready' }; }
  function cheering(t) {
    var L = launch();
    if (L.st === 'sliding') return 1;
    if (L.st === 'afloat' && t - (L.splash || 0) < 6) return 1;
    return 0;
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var players = function (ctx) { return ctx && ctx.players ? ctx.players() : []; };
    var near = function (ctx, p, r) {
      var v = ctx && ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[2] - p[2]) < r);
    };

    /* Somebody in the yard: one of the map's mannequins (static/js/game/
       mannequin.js), in the hat and kit of their trade or their day out,
       from Plunder Bay's people (PBFolk, plunder_bay_rigs.js).  Without the
       mannequin there is nobody to draw, rather than somebody drawn wrong. */
    var person = function (pen, f, o) { var M = global.Mannequin; return M && o ? M.draw(pen, f, o) : null; };
    var folk = function () { return global.PBFolk; };
    var dress = function (look) {
      var o = {}, F = folk();
      for (var k in look) if (look.hasOwnProperty(k)) o[k] = look[k];
      if (typeof o.hat === 'string' && F && F.HATS[o.hat]) o.hat = F.HATS[o.hat];
      return o;
    };
    var wrap = function (a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; };
    var facing = function (a, b) { return Math.atan2(b[0] - a[0], b[2] - a[2]); };
    var ease = function (v, want, rate, dt) { return v + (want - v) * (1 - Math.exp(-rate * dt)); };
    var smooth = function (k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
    /* A world point in the trunk coords pose ``o`` puts the body in (for
       aimL / aimR: a hand on a saw, an oar, a bottle's rope). */
    var aimAt = function (f, o, p) { var F = folk(); return F ? F.toTrunk(F.trunk(f, o), p) : [0, 0, 1]; };
    var nearest = function (ctx, p, r) {
      var best = null, bd = r;
      players(ctx).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - p[0], pl.pos[2] - p[2]);
        if (d < bd) { bd = d; best = pl; }
      });
      return best;
    };
    /* A brass spyglass held up to the eye, in the trunk. */
    var spyglass = function (pen, T) {
      pen.rod(point(T, [-0.02, 2.74, 0.78]), point(T, [-0.1, 2.84, 2.3]), 0.24, '#c8a040', { m: 'metal' });
      pen.rod(point(T, [-0.02, 2.74, 0.72]), point(T, [-0.04, 2.76, 1.1]), 0.16, '#3a2a1a');
    };

    // ------------------------------------------------------------- festival
    /* Bunting strung from one pole to the next, sagging, the pennants
       fluttering in the breeze. */
    Rigs.register('slip_bunting', function (spec) {
      var a = spec.p, b = spec.q || [spec.p[0] + 10, spec.p[1], spec.p[2]], seed = spec.seed || 0;
      var span = Math.hypot(b[0] - a[0], b[2] - a[2]), n = Math.max(4, Math.round(span / 1.6));
      var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
      return {
        radius: span / 2 + 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var sag = 0.6 + span * 0.06, prev = null;
          for (var i = 0; i <= n; i++) {
            var u = i / n, sway = Math.sin(t * 1.3 + seed) * 0.25 * Math.sin(u * Math.PI);
            var pt = [lerp(a[0], b[0], u) + Math.cos(yaw) * sway, lerp(a[1], b[1], u) - Math.sin(u * Math.PI) * sag,
                      lerp(a[2], b[2], u) - Math.sin(yaw) * sway];
            if (prev) pen.rod(prev, pt, 0.07, '#e8e0cc');
            if (i < n) {
              var f = child(frame(pt, yaw + Math.PI / 2, 1), [0, 0, 0], Math.sin(t * 5 + i * 0.7 + seed) * 0.35, 0, 0);
              pen.part(f, 'box', [0, -0.45, 0], [0.8, 0.9, 0.05], BUNT[(i + seed) % BUNT.length]);
            }
            prev = pt;
          }
        }
      };
    });

    /* A flag at a pole's top, flying out and rippling. */
    Rigs.register('slip_flags', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var big = spec.big ? 1.7 : 1;
          var f = frame(spec.p, -0.6, 1), H = 1.8 * big, W = 3.0 * big, n = spec.big ? 7 : 5;
          for (var i = 0; i < n; i++) {
            var u = (i + 0.5) / n, wav = Math.sin(t * 6 - u * 5 + seed) * u * 0.6;
            pen.part(f, 'box', [0.3 + u * W, -H / 2, wav], [W / n + 0.05, H, 0.06], spec.colour || BUNT[seed % BUNT.length],
                     { ry: wav * 0.3 });
          }
        }
      };
    });

    /* The crowd in the stands, at the spots the map gives them (``spots``:
       [x, y, z, yaw, sit | stand | kid]): sat on the front edge of a tier
       with their feet on the one below, or stood up on the top one, all
       facing the slip in their Sunday hats.  While she stands on the ways
       they chat, point her out, wave their little flags and watch whoever
       is about; when she goes they are up on their feet a moment apart,
       cheering, flags going, hats thrown in the air -- every head following
       the hull down into the basin. */
    var CROWD = [
      { hat: 'tophat', kit: ['tie'] }, { hat: 'bonnet', hatColour: '#e8a8c8' }, { hat: 'flatcap', hatColour: '#5a5a62' },
      { hat: 'boater', band: '#2a3a6a' }, { hat: 'bowler' }, { hat: 'bonnet', hatColour: '#a8c8e8', kit: [{ k: 'scarf', c: '#f2ece0' }] },
      { hat: 'flatcap', hatColour: '#3a4a6a', kit: ['neckerchief'] }, { hat: 'boater', band: '#c8302a' },
      { hat: 'tophat', hatColour: '#3a2a20', band: '#1a1a1a' }, { hat: 'bonnet', hatColour: '#f2e2a0', band: '#c8302a' },
      { hat: 'peaked', hatColour: '#1f2f4a' }, { hat: 'bowler', hatColour: '#4a3a2a', kit: [{ k: 'scarf', c: '#2a5aa8' }] }
    ];
    var KIDS = [{ hat: 'cap', hatColour: '#2a5aa8', scale: 0.78 }, { hat: 'boater', band: '#3a8a4a', scale: 0.78 }];
    var WAITS = { sit: ['talk', 'watch', 'talk', 'point', 'watch', 'flag', 'talk', 'watch'],
                  stand: ['glass', 'watch', 'talk'], kid: ['wave'] };
    var CHEERS = ['cheer', 'throw', 'flag', 'cheer', 'clap', 'throw', 'cheer', 'flag'];
    Rigs.register('slip_crowd', function (spec, ctx) {
      var side = spec.side || 1, seed = spec.seed || 0;
      var hull0 = spec.hull_p || [spec.p[0] - side * 18, 17, spec.p[2] - 63];
      var crowd = (spec.spots || []).map(function (s, i) {
        var k = i * 1.7 + seed * 5.3, waits = WAITS[s[4]] || WAITS.sit;
        return { p: [s[0], s[1], s[2]], yaw: s[3], act: s[4], k: k,
                 look: s[4] === 'kid' ? KIDS[(i + seed) % KIDS.length] : CROWD[(i * 5 + seed) % CROWD.length],
                 wait: waits[(i + seed) % waits.length], cheer: CHEERS[(i * 3 + seed) % CHEERS.length],
                 sat: s[4] === 'sit' ? 1 : 0, head: 0, late: hash(k) * 0.7 };
      });
      var last = null, centre = spec.p;
      return {
        radius: 50, at: centre,
        draw: function (pen, t) {
          var M = global.Mannequin, F = folk();
          if (!pen.near || !M || !F) return;
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1);
          last = t;
          var L = launch(), go = cheering(t), h = L.hull;
          var since = L.st === 'sliding' || L.st === 'afloat' ? t - (L.t0 || 0) : -1;
          var hull = h ? [hull0[0], hull0[1] + h.dy, hull0[2] + h.dz] : hull0;
          var who = nearest(ctx, centre, 30);
          crowd.forEach(function (q, i) {
            var up = go && since > q.late;
            if (q.act === 'sit') q.sat = ease(q.sat, up ? 0 : 1, 3.2, dt);
            // a sitter getting up steps forward off the tier onto the one below
            var e = smooth(q.sat), fw = q.act === 'sit' ? (1 - e) * 1.05 : 0;
            var at = [q.p[0] + Math.sin(q.yaw) * fw, q.p[1], q.p[2] + Math.cos(q.yaw) * fw];
            var f = frame(at, q.yaw, 1);
            var act = go ? q.cheer : q.wait;
            // where the head goes: the hull -- or a neighbour, or whoever
            // is walking about below
            var target = hull;
            if (!go && act === 'talk') target = null;
            if (!go && act === 'watch' && who && i % 2) target = who.pos;
            var want = target ? clamp(wrap(facing(at, target) - q.yaw), -1.25, 1.25)
                              : (i % 2 ? 0.95 : -0.95) * (Math.sin(t * 0.23 + q.k) > -0.6 ? 1 : 0.2);
            q.head = ease(q.head, want, 2.6, dt);
            var dist = target ? Math.hypot(target[0] - at[0], target[2] - at[2]) : 10;
            var lift = target ? clamp(Math.atan2(target[1] - at[1] - 4.6, Math.max(2, dist)), -0.35, 0.6) : 0;
            var o = M.merge(M.idle(t, q.k), dress(q.look), { t: t, seed: q.k });
            if (q.act === 'sit') {
              var pr = F.perch(0.8);
              o.sit = 'chair'; o.seat = 0.8; o.sitK = q.sat;
              o.ll = pr.ll * e; o.rl = pr.rl * e; o.lk = pr.lk * e; o.rk = pr.rk * e;
            }
            if (act === 'cheer' || act === 'throw') {
              o = M.merge(o, M.cheer(t, q.k));
            } else if (act === 'clap') {
              o = M.merge(o, M.clap(t * 1.4, q.k));
            } else if (act === 'flag') {
              var w = Math.sin(t * (go ? 7 : 3) + q.k);
              o.hold = 'flag'; o.holdColour = BUNT[(i + seed) % BUNT.length];
              o.ra = go ? -2.5 + w * 0.3 : -0.9 + w * 0.12; o.rx = 0.25 + w * (go ? 0.15 : 0.04);
            } else if (act === 'talk') {
              o = M.merge(o, M.talk(t, q.k, i % 2 ? 1 : -1));
            } else if (act === 'point') {
              if (Math.sin(t * 0.4 + q.k) > 0.1) {
                o.aimL = aimAt(f, o, [hull[0], hull[1] + 2, hull[2]]);
                o.lx = 0;
              }
            } else if (act === 'wave') {
              o = M.merge(o, M.wave(t + q.k, 1));
            }
            if (!go && act === 'glass') {
              o.twist = clamp(q.head, -0.9, 0.9); o.turn = q.head - o.twist; o.nod = -lift * 0.5;
              o.aimR = [-0.12, 2.76, 1.4]; o.aimL = [0.12, 2.74, 1.4];
            } else {
              o.turn = q.head * 0.8 + (o.turn || 0) * 0.2; o.twist = q.head * 0.22;
              o.nod = (o.nod || 0) - lift * 0.6;
            }
            if (act === 'throw' && up) o.hat = null;
            var fr = person(pen, f, o);
            if (fr && !go && act === 'glass') spyglass(pen, fr.trunk);
            if (act === 'throw' && up && q.look.hat) {
              // the hat up in the air over them, spinning, caught and thrown again
              var hy = 6.4 + Math.abs(Math.sin(t * 2.6 + q.k)) * 3.2;
              var hf = child(frame([at[0], at[1] + hy, at[2]], t * 3 + q.k, 1), [0, 0, 0], Math.sin(t * 5 + q.k) * 0.5, 0, 0);
              var hat = dress(q.look);
              if (typeof hat.hat === 'function') hat.hat(pen, hf, hat);
              else if (M.HATS[hat.hat]) M.HATS[hat.hat](pen, hf, hat);
            }
          });
        }
      };
    });

    /* The yard band on the hilltop by the altar, in their peaked caps, in an
       arc facing down the slip (``spots``: [x, y, z, yaw, what]): the big
       drum on the chest, a tuba, the horns -- swaying in time, a foot going;
       notes going up when it plays. */
    Rigs.register('slip_band', function (spec, ctx) {
      var tuneAt = 0, spots = spec.spots || [];
      var CAP = { hat: 'peaked', hatColour: '#1f2f4a', badge: '#e0b040' };
      return {
        radius: 40,
        update: function (dt, t) {
          if (t - tuneAt > 9 && near(ctx, spec.p, 60) && ctx.sound) { tuneAt = t; ctx.sound('slip_band', spec.p, 0.5); }
        },
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!pen.near || !M) return;
          var beat = t * 6;                       // the same beat as the tune
          spots.forEach(function (s, i) {
            var what = s[4], k = i * 2.3;
            var f = frame([s[0], s[1], s[2]], s[3], 1);
            var tap = Math.max(0, Math.sin(beat / 2 + k));
            var o = M.merge(dress(CAP), { t: t, sway: Math.sin(beat / 4 + k) * 0.035, rl: -tap * 0.1, rk: tap * 0.22,
                                          nod: Math.sin(beat / 2 + k) * 0.04 });
            var fr, T;
            if (what === 'drum') {
              // the big drum on its strap across his chest, the beater in his
              // right hand coming down on its head on the beat
              var hit = Math.pow(Math.max(0, Math.sin(beat / 2 + k)), 3);
              o.aimR = [-1.15, 1.25 + (1 - hit) * 0.55, 1.2 - (1 - hit) * 0.2];
              o.aimL = [0.45, 1.85, 1.35];
              fr = person(pen, f, o);
              if (fr) {
                T = fr.trunk;
                pen.part(T, 'cyl', [0, 0.95, 1.2], [2.0, 1.0, 2.0], '#f2ece0', { rz: Math.PI / 2 });
                pen.part(T, 'cyl', [0, 0.95, 1.2], [2.06, 0.6, 2.06], '#c8302a', { rz: Math.PI / 2 });
                pen.part(T, 'box', [0.55, 1.4, 0.55], [0.12, 1.6, 0.06], '#3a2a1a', { rz: 0.7 });
                var hp = fr.hand.r.p, tip = point(T, [-0.55, 1.0, 1.2]);
                pen.rod(hp, tip, 0.09, '#8a5a2a');
                pen.part(frame(tip, 0, 1), 'sph', [0, 0, 0], [0.34, 0.34, 0.34], '#f2ece0');
              }
            } else if (what === 'tuba') {
              // the tuba in his arms, its bell up over his left shoulder
              o.aimR = [-0.3, 1.25, 1.4]; o.aimL = [0.55, 0.75, 1.35];
              o.nod -= 0.06;
              fr = person(pen, f, o);
              if (fr) {
                T = fr.trunk;
                pen.part(T, 'torus', [0.1, 1.0, 1.0], [1.6, 0.42, 1.6], '#e0b040', { m: 'metal', rx: 1.2, rz: 0.2 });
                pen.rod(point(T, [0.35, 1.3, 0.9]), point(T, [0.75, 2.7, 0.55]), 0.4, '#e0b040', { m: 'metal' });
                pen.part(T, 'cone', [0.8, 3.2, 0.5], [1.5, 1.1, 1.5], '#e0b040', { m: 'metal', rx: Math.PI, rz: -0.25 });
                pen.rod(point(T, [0, 2.55, 0.75]), point(T, [-0.05, 1.6, 1.15]), 0.1, '#c89a28', { m: 'metal' });
              }
            } else {
              // a horn up to where his mouth would be, the bell lifting
              var lift = 0.5 + 0.5 * Math.sin(beat / 8 + k);
              o.lean = -0.05 - lift * 0.07; o.nod -= 0.08;
              o.aimR = [-0.2, 2.62, 1.45]; o.aimL = [0.12, 2.5, 1.3];
              fr = person(pen, f, o);
              if (fr) {
                T = fr.trunk;
                pen.rod(point(T, [0, 2.6, 0.78]), point(T, [0, 2.76, 2.5]), 0.15, '#e0b040', { m: 'metal' });
                pen.part(child(T, [0, 2.78, 2.6], -0.09, 0, 0), 'cone', [0, 0, 0], [0.75, 0.55, 0.75], '#e0b040',
                         { m: 'metal', rx: -Math.PI / 2 });
                pen.part(T, 'box', [-0.12, 2.73, 1.45], [0.28, 0.28, 0.38], '#c89a28', { m: 'metal' });
              }
            }
          });
          for (var n = 0; n < 4; n++) {
            var u = ((t * 0.4 + n / 4) % 1);
            var nf = frame([spec.p[0] + Math.sin(n * 2 + t) * 4, spec.p[1] + 7 + u * 5, spec.p[2] + 1], Math.PI, 1);
            pen.part(nf, 'sph', [0, 0, 0], [0.5, 0.4, 0.2], '#1a1a1e', { a: 1 - u });
            pen.part(nf, 'box', [0.22, 0.6, 0], [0.08, 1.2, 0.08], '#1a1a1e', { a: 1 - u });
          }
        }
      };
    });

    // ----------------------------------------------------------- the trades
    /* Two sawyers at the saw pit, ripping a log lengthways: the top man
       stood on the log at the tiller, the pit man down in the sawdust at the
       box, both hands on the saw's handles as it goes up and down between
       them -- bending into each down stroke. */
    Rigs.register('slip_sawyers', function (spec) {
      var pit = spec.pit || 4.2, seed = spec.seed || 0;
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          var stroke = Math.sin(t * 3.2 + seed), A = 0.9;
          var f = frame(spec.p, Math.PI / 2, 1);
          var sy = 2.6 + stroke * A;                 // the blade's middle
          pen.part(f, 'box', [0, sy, 0], [0.1, 6.4, 1.0], '#c8ccd0', { m: 'metal' });
          pen.part(f, 'box', [0, sy + 3.25, 0], [1.4, 0.18, 0.18], '#8a5a2a');      // the tiller
          pen.part(f, 'box', [0, sy - 3.25, 0], [1.2, 0.18, 0.18], '#8a5a2a');      // the box
          for (var k = 0; k < 6; k++) {
            var u = ((t * 1.3 + k / 6) % 1);
            pen.part(f, 'box', [(hash(k + seed) - 0.5) * 0.8, 1.8 - u * (pit + 1.6), (hash(k * 3) - 0.5) * 0.6], [0.12, 0.12, 0.12], '#e8d0a0',
                     { a: 1 - u });
          }
          var M = global.Mannequin;
          if (!M) return;
          var down = (1 - stroke) / 2;               // 1 at the bottom of the stroke
          var top = child(f, [0, 2.9, -1.2], 0, 0, 0);
          var o1 = M.merge(dress({ hat: 'straw' }), { t: t, lean: 0.12 + down * 0.3, bob: -down * 0.15, nod: 0.35, spread: 0.12 });
          o1.aimL = aimAt(top, o1, point(f, [-0.45, sy + 3.25, 0])); o1.aimR = aimAt(top, o1, point(f, [0.45, sy + 3.25, 0]));
          person(pen, top, o1);
          var low = child(f, [0, -pit, 1.25], 0, Math.PI, 0);
          var o2 = M.merge(dress({ hat: 'flatcap', hatColour: '#6a6a5a' }), { t: t, lean: 0.1 + down * 0.5, nod: -0.25 + down * 0.3, spread: 0.1 });
          o2.aimL = aimAt(low, o2, point(f, [0.4, sy - 3.25, 0])); o2.aimR = aimAt(low, o2, point(f, [-0.4, sy - 3.25, 0]));
          person(pen, low, o2);
        }
      };
    });

    /* The smith at his anvil (``anvil_p``, the middle of its face): the
       iron glowing on it in his tongs, the hammer up and down on it, sparks
       at every blow, the bellows going, the hearth breathing. */
    Rigs.register('slip_forge', function (spec, ctx) {
      var side = spec.side || 1, lastHit = 0;
      var anvil = spec.anvil_p || [spec.p[0] - side * 1.3, spec.p[1] + 2.0, spec.p[2] + 1.2];
      var iron = [anvil[0] + side * 0.25, anvil[1] + 0.1, anvil[2]];
      var me = [anvil[0] + side * 2.3, spec.p[1], anvil[2]];
      return {
        radius: 40,
        update: function (dt, t) {
          var ph = (t * 1.6) % 1;
          if (ph < 0.08 && t - lastHit > 0.4) {
            lastHit = t;
            if (near(ctx, spec.p, 45) && ctx.sound) ctx.sound('slip_anvil', spec.p, 0.5);
          }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var ph = (t * 1.6) % 1, lift = ph < 0.15 ? 0 : Math.sin((ph - 0.15) / 0.85 * Math.PI);
          pen.part(frame(iron, 0, 1), 'box', [0, 0, 0], [0.3, 0.2, 1.2], '#ff8a2a', { m: 'neon' });
          if (ph < 0.25) {
            for (var k = 0; k < 8; k++) {
              var a = k * TAU / 8, u = ph / 0.25;
              pen.part(frame(iron, 0, 1), 'box', [Math.cos(a) * u * 1.8, u * 1.4 - u * u * 1.6, Math.sin(a) * u * 1.8], [0.12, 0.12, 0.12],
                       '#ffd060', { m: 'neon', a: 1 - u });
            }
          }
          var glow = 0.6 + 0.4 * Math.sin(t * 2.2);
          pen.part(frame([spec.p[0] + side * 5.8, spec.p[1] + 2.6, spec.p[2] - 1.8], 0, 1), 'sph', [0, 0, 0], [2.6, 1.0, 2.2], '#ff7a2a',
                   { m: 'neon', a: 0.35 * glow });
          var bel = 0.8 + 0.3 * Math.sin(t * 2.2);
          pen.part(frame([spec.p[0] + side * 3.0, spec.p[1] + 1.2, spec.p[2] - 2.2], 0, 1), 'box', [0, 0, 0], [2.0, 0.8 * bel, 1.2], '#6a4a2a');
          var M = global.Mannequin;
          if (!M) return;
          // facing the anvil, the tongs holding the iron, the hammer coming
          // down on it: the hammer head where the arm points, at the iron
          var f = frame(me, side > 0 ? -Math.PI / 2 : Math.PI / 2, 1);
          var o = M.merge(dress({ kit: [{ k: 'apron', c: '#5a3a22' }] }), { t: t, nod: 0.42, lean: 0.12, spread: 0.1 });
          var on = aimAt(f, o, [iron[0] + side * 0.1, iron[1] + 0.12, iron[2] - 0.15]);
          var raised = [-0.7, 3.5, 0.6];
          o.aimR = [on[0] + (raised[0] - on[0]) * lift, on[1] + (raised[1] - on[1]) * lift, on[2] + (raised[2] - on[2]) * lift];
          o.aimL = aimAt(f, o, [iron[0] + side * 0.5, iron[1] + 0.05, iron[2] + 0.35]);
          var fr = person(pen, f, o);
          if (!fr) return;
          var B = M.body(), reach = Math.hypot(on[0] + B.arm.x, on[1] - B.arm.y, on[2]);
          var handle = clamp(reach - 1.9, 0.9, 1.6);
          var ra = fr.arm.r;
          pen.part(ra, 'box', [0, -2.02 - handle / 2 + 0.2, 0], [0.16, handle, 0.16], '#6a4a2a');
          pen.part(ra, 'box', [0, -2.02 - handle + 0.2, -0.1], [0.5, 0.42, 0.85], '#3a3a40', { m: 'metal' });
          var la = fr.arm.l, lreach = Math.hypot(o.aimL[0] - B.arm.x, o.aimL[1] - B.arm.y, o.aimL[2]);
          var tongs = clamp(lreach - 1.9, 0.5, 1.6);
          pen.part(la, 'box', [0.06, -2.02 - tongs / 2 + 0.2, 0], [0.08, tongs, 0.08], '#2a2a2e', { m: 'metal' });
          pen.part(la, 'box', [-0.06, -2.02 - tongs / 2 + 0.2, 0], [0.08, tongs, 0.08], '#2a2a2e', { m: 'metal' });
        }
      };
    });

    /* The steam box steaming along its seams; now and then a shipwright
       draws a plank out of it, limp with steam, hand over hand as he backs
       away, turns under it to take its end on his shoulder, drags it off to
       the plank pile, lays it down -- and walks back for the next. */
    Rigs.register('slip_steambox', function (spec) {
      var side = spec.side || 1, PL = 7.0;
      var toBox = side > 0 ? Math.PI / 2 : -Math.PI / 2, u = side;        // +x toward the box (east side)
      var x0 = spec.p[0] - side * 9.5, z = spec.p[2] + 0.2, gy = spec.p[1];
      var PULL = 4.0, TURN = 1.0, CARRY = 6.0, SET = 1.4, TURN2 = 0.8, BACK = 7.2;
      var CYC = PULL + TURN + CARRY + SET + TURN2 + BACK;
      var OUT = 6.0, AWAY = 10.7;                  // how far he backs out, how far he carries it
      function plankAt(pen, H, tail) {
        var dx = tail[0] - H[0], dy = tail[1] - H[1];
        var m = [(H[0] + tail[0]) / 2, (H[1] + tail[1]) / 2, z];
        var g = child(frame(m, Math.PI / 2, 1), [0, 0, 0], Math.atan2(dy, Math.abs(dx)) * (dx > 0 ? -1 : 1), 0, 0);
        pen.part(g, 'box', [0, 0, 0], [0.4, 0.3, PL], '#d8b080');
      }
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var k = 0; k < 8; k++) {
            var q = ((t * 0.5 + k / 8) % 1), sx = spec.p[0] + side * (-6 + k * 1.6);
            pen.part(frame([sx, spec.p[1] + 3.4 + q * 4, spec.p[2] + Math.sin(t + k) * 0.4], 0, 1), 'sph', [0, 0, 0],
                     [0.8 + q * 2, 0.6 + q * 1.6, 0.8 + q * 2], '#f4f6f8', { a: 0.5 * (1 - q) });
          }
          var M = global.Mannequin, F = folk();
          var xd = x0 - u * (OUT + AWAY);           // where he lays it down
          // the planks laid down by the pile, the last of them on top
          plankAt(pen, [xd, gy + 0.15], [xd + u * PL, gy + 0.15]);
          var c = ((t % CYC) + CYC) % CYC, x, yaw, H = null, o = null, walk = null;
          var hands = 2.45, shoulder = 4.3;
          if (c < PULL) {
            var d1 = c / PULL * OUT;
            x = x0 - u * d1; yaw = toBox;
            walk = F ? F.walk(-d1, 0.3) : null;
            o = { aimL: [0.3, 0.5, 1.5], aimR: [-0.3, 0.5, 1.5], nod: 0.3 };
            H = [x + u * 1.5, gy + hands];
          } else if (c < PULL + TURN) {
            var k1 = smooth((c - PULL) / TURN);
            x = x0 - u * OUT; yaw = toBox + Math.PI * k1;
            o = { aimL: [0.75 * k1 + 0.3 * (1 - k1), 0.5 + 1.6 * k1, 1.5 - 0.9 * k1], aimR: [-0.3, 0.5 + 1.4 * k1, 1.5 - 0.5 * k1] };
            if (k1 > 0.5) o = { aimL: [0.3 + 0.45 * k1, 2.1, 0.6], aimR: [-0.55, 1.9, 1.0] };
            H = [x + u * 1.5 * (1 - k1) - u * 0.2 * k1, gy + hands + (shoulder - hands) * k1];
          } else if (c < PULL + TURN + CARRY) {
            var d2 = (c - PULL - TURN) / CARRY * AWAY;
            x = x0 - u * (OUT + d2); yaw = toBox + Math.PI;
            walk = F ? F.walk(d2, 0.45) : null;
            o = { aimL: [0.75, 2.1, 0.6], aimR: [-0.55, 1.9, 1.0], lean: 0.08 };
            H = [x - u * 0.2, gy + shoulder];
          } else if (c < PULL + TURN + CARRY + SET) {
            var k2 = smooth((c - PULL - TURN - CARRY) / SET);
            x = xd + u * 0.2; yaw = toBox + Math.PI;
            o = { lean: 0.45 * Math.sin(k2 * Math.PI), aimL: [0.75, 2.1 - 1.8 * k2, 0.6 + 0.9 * k2], aimR: [-0.55, 1.9 - 1.5 * k2, 1.0 + 0.5 * k2] };
            H = [xd, gy + shoulder - (shoulder - 0.15) * k2];
          } else if (c < PULL + TURN + CARRY + SET + TURN2) {
            x = xd + u * 0.2; yaw = toBox + Math.PI * (1 + smooth((c - PULL - TURN - CARRY - SET) / TURN2));
            o = {};
          } else {
            var d3 = (c - CYC + BACK) / BACK * (OUT + AWAY - 0.2);
            x = xd + u * (0.2 + d3); yaw = toBox;
            walk = F ? F.walk(d3, 0.5) : null;
            o = {};
          }
          if (H) {
            // the plank from his hands (or his shoulder) back toward the box,
            // its tail inside the box -- or, once out, dragging on the ground
            var drop = c < PULL ? 0 : (c < PULL + TURN ? smooth((c - PULL) / TURN) : 1);
            var ty = gy + 2.3 - 2.15 * drop;
            var run = Math.sqrt(Math.max(1, PL * PL - (H[1] - ty) * (H[1] - ty)));
            plankAt(pen, H, [H[0] + u * run, ty]);
          }
          if (!M) return;
          var look = dress({ hat: 'flatcap', hatColour: '#4a5a6a', kit: [{ k: 'apron', c: '#d8ccb0' }] });
          person(pen, frame([x, gy, z - u * 0.0], yaw, 1), M.merge(M.idle(t, 3), walk, look, o, { t: t }));
        }
      };
    });

    /* A rope being laid down the rope walk: the jack at the head turning its
       hooks, three strands running down the walk twisting as they go, the
       top cart following them in -- the spinner walking backwards behind it,
       its tow in his hands, the hemp wrapped round his middle.  When it is
       laid he walks back up for the next. */
    Rigs.register('slip_ropewalk', function (spec) {
      var z0 = spec.z0 || spec.p[2] - 32, z1 = spec.z1 || spec.p[2] + 34, side = spec.side || 1, steps = spec.steps || [];
      var LAY = 50, BACK = 22, CYC = LAY + BACK;
      return {
        radius: 70,
        draw: function (pen, t) {
          if (!pen.near) return;
          var x = spec.p[0], len = z1 - z0, cyc = ((t % CYC) + CYC) % CYC;
          var c = Math.min(1, cyc / LAY), zc = z0 + 6 + c * (len - 10);
          // the terrace under a point of the walk (``steps``: [z where it
          // starts, its height], from the map)
          var ground = function (z) {
            var y = steps.length ? steps[0][1] : 2.2;
            for (var q = 0; q < steps.length; q++) if (z >= steps[q][0]) y = steps[q][1];
            return y;
          };
          var jy = ground(z0) + 2.4;
          var spin = cyc < LAY ? t * 4 : LAY * 4;
          var jack = child(frame([x, jy, z0], 0, 1), [0, 0, 0], 0, 0, 0);
          pen.part(jack, 'box', [0, -1.2, 0], [2.4, 2.4, 0.6], '#6a4a2a');
          pen.part(child(jack, [0, 0.2, 0.4], 0, 0, spin), 'box', [0, 0, 0], [2.0, 0.2, 0.2], '#3a3a40', { m: 'metal' });
          for (var s = 0; s < 3; s++) {
            var a = spin + s * TAU / 3;
            var prev = null;
            for (var k = 0; k <= 8; k++) {
              var u = k / 8, z = lerp(z0 + 0.5, zc, u), y = lerp(jy, ground(zc) + 2.4, u) - Math.sin(u * Math.PI) * 0.4;
              var tw = a + u * 6, pt = [x + Math.cos(tw) * 0.25 * (1 - u * 0.6), y + Math.sin(tw) * 0.25 * (1 - u * 0.6), z];
              if (prev) pen.rod(prev, pt, 0.12, ['#d8b880', '#c8a870', '#e0c090'][s]);
              prev = pt;
            }
          }
          var cart = frame([x, ground(zc), zc], 0, 1);
          pen.part(cart, 'box', [0, 1.2, 0], [1.6, 1.0, 1.2], '#7a5a3a');
          pen.part(cart, 'cyl', [0.9, 0.6, 0], [1.2, 0.2, 1.2], '#4a3a2a', { rz: Math.PI / 2 });
          pen.part(cart, 'cyl', [-0.9, 0.6, 0], [1.2, 0.2, 1.2], '#4a3a2a', { rz: Math.PI / 2 });
          var M = global.Mannequin;
          if (!M) return;
          var look = dress({ hat: 'straw', band: '#3a6a8a' }), wz, o, f;
          if (cyc < LAY) {
            // backing down the walk behind the cart, its tow pole in his hands
            wz = zc + 3.2;
            var walked = c * (len - 10);
            f = frame([x + side * 0.2, ground(wz), wz], Math.PI, 1);
            o = M.merge(folk().walk(-walked, 0.3), look, { t: t, nod: 0.15 });
            var grip = [x + side * 0.2, ground(wz) + 2.35, wz - 1.55];
            o.aimL = aimAt(f, o, [grip[0] - 0.3, grip[1], grip[2]]); o.aimR = aimAt(f, o, [grip[0] + 0.3, grip[1], grip[2]]);
            pen.rod([x, ground(zc) + 1.4, zc + 0.6], grip, 0.12, '#6a4a2a');
          } else {
            // laid: up the walk for the next, past the finished rope
            var k2 = (cyc - LAY) / BACK, d = k2 * (len - 7.2);
            wz = z1 - 0.8 - d;
            f = frame([x + side * 1.5, ground(wz), wz], Math.PI, 1);
            o = M.merge(folk().walk(d, 0.5), look, { t: t });
          }
          var fr = person(pen, f, o);
          if (fr) {
            // the hemp round his middle
            pen.part(fr.pelvis, 'cyl', [0, 0.45, 0], [2.3, 0.5, 1.5], '#d8c090');
            pen.part(fr.pelvis, 'cyl', [0, 0.45, 0], [2.36, 0.12, 1.56], '#b89a60');
          }
        }
      };
    });

    /* A crane on the quay lifting its load up and down, the windlass turning. */
    Rigs.register('slip_crane', function (spec) {
      var drop = spec.drop || 8, seed = spec.seed || 0;
      return {
        radius: 30,
        draw: function (pen, t) {
          var c = ((t * 0.05 + seed * 0.3) % 1), up = c < 0.5 ? c * 2 : 2 - c * 2;
          var y = spec.p[1] - drop + up * (drop - 2);
          pen.rod([spec.p[0], spec.p[1], spec.p[2]], [spec.p[0], y + 1.4, spec.p[2]], 0.12, '#c8a878');
          var f = frame([spec.p[0], y, spec.p[2]], t * 0.2 * (up > 0 ? 1 : 0), 1);
          pen.part(f, 'box', [0, 1.6, 0], [0.4, 0.4, 0.4], '#3a3a40', { m: 'metal' });
          if (seed % 2) {
            pen.part(f, 'cyl', [0, 0.4, 0], [1.6, 2.0, 1.6], '#7a5232');
            pen.part(f, 'cyl', [0, 0.4, 0], [1.7, 0.2, 1.7], '#3a3a40', { m: 'metal' });
          } else {
            pen.part(f, 'box', [0, 0.2, 0], [2.4, 1.6, 2.4], '#a07a52', { dec: 'planks' });
          }
          pen.part(frame([spec.p[0], spec.p[1] - 11.0, spec.p[2]], 0, 1), 'cyl', [0, 0, 0], [1.6, 1.2, 1.6], '#5a4a3a',
                   { rx: Math.PI / 2, rz: t * (c < 0.5 ? 1 : -1) });
        }
      };
    });

    /* The sponsors on the christening stands, the bottles on ropes from the
       frames: while she stands on the ways each holds hers by the rope just
       over its neck, the other hand waving to the crowd now and then; when
       she goes each swings it at the bow.  One bottle bursts in a shower of
       froth; the other bounces off, comes back to his hand, and goes again
       -- and bursts. */
    Rigs.register('slip_dignitary', function (spec, ctx) {
      var side = spec.side || 1;
      var LOOK = side > 0 ? { hat: 'bonnet', hatColour: '#c86a9a', band: '#f4f0f0', kit: [{ k: 'scarf', c: '#f4f0f0' }] }
                          : { hat: 'tophat', kit: ['tie'] };
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          var L = launch(), since = L.st === 'sliding' || L.st === 'afloat' ? t - (L.t0 || 0) : 99;
          // the bottle on its rope from the frame
          var pivot = [spec.p[0] - side * 0.6, spec.p[1] + 6.2, spec.p[2]];
          var swingA = 0, burst = false;
          if (since < 1.2) swingA = Math.sin(since / 1.2 * Math.PI) * 1.1;
          else if (since < 2.4 && side < 0) swingA = Math.sin((since - 1.2) / 1.2 * Math.PI) * 1.1;
          if (since >= 0.6 && (side > 0 || since >= 1.8)) burst = true;
          if (since > 30) burst = false;
          var len = 5.0, bx = pivot[0] - side * Math.sin(swingA) * len, by = pivot[1] - Math.cos(swingA) * len;
          pen.rod(pivot, [bx, by + 0.6, pivot[2]], 0.06, '#e8e0cc');
          if (!burst) {
            pen.part(frame([bx, by, pivot[2]], 0, 1), 'cyl', [0, 0, 0], [0.5, 1.2, 0.5], '#2a5a3a', { m: 'glass', a: 0.9, rz: -side * swingA });
            pen.part(frame([bx, by, pivot[2]], 0, 1), 'box', [0, 0.75, 0], [0.26, 0.4, 0.26], '#e0b040', { m: 'metal' });
          } else if (since < 2.6 + (side < 0 ? 1.2 : 0)) {
            var k = (since - (side > 0 ? 0.6 : 1.8)) / 1.4;
            for (var j = 0; j < 9; j++) {
              var a = j * TAU / 9;
              pen.part(frame([bx, by, pivot[2]], 0, 1), 'sph', [Math.cos(a) * k * 1.6, k * 0.8 - k * k * 2, Math.sin(a) * k * 1.6],
                       [0.4, 0.4, 0.4], j % 2 ? '#fff6d8' : '#cfe8d8', { a: 1 - k });
            }
          }
          var M = global.Mannequin;
          if (!M) return;
          var f = frame([spec.p[0] + side * 0.4, spec.p[1], spec.p[2] + 1.0], side > 0 ? -Math.PI / 2 : Math.PI / 2, 1);
          var o = M.merge(M.idle(t, side * 3), dress(LOOK), { t: t });
          var rope = [bx, by + 1.45 * Math.cos(swingA), pivot[2]];   // just over the bottle's neck
          // her hand is on the rope until she lets it go (and his again when
          // it comes back to him)
          var holding = since < 0.18 || (side < 0 && since > 1.1 && since < 1.38) || (since > 30 && !burst);
          if (holding || since === 99) {
            o.aimR = aimAt(f, o, rope); o.tip = 0;
            var w = M.wave(t, 1);
            if (Math.sin(t * 0.35 + side) > 0.55) { o.la = w.la; o.lx = w.lx; }
          } else if (since < 6) {
            // after it: arms up, a wave to the crowd
            var ch = M.cheer(t, side * 2);
            o.la = ch.la; o.lx = ch.lx; o.ra = -2.4 + Math.sin(t * 8) * 0.3; o.rx = 0.3;
            o.turn = clamp(-0.6 + since * 0.15, -0.6, 0.6) * side;
          } else {
            var w2 = M.wave(t * 0.7, -1);
            if (Math.sin(t * 0.3 + side) > 0.2) { o.ra = w2.ra; o.rx = w2.rx; }
          }
          person(pen, f, o);
        }
      };
    });

    /* Caulkers on the scaffolding at the stage's inner edge, driving oakum
       into her seams: an iron held to the seam, the mallet coming down on
       it -- and when she goes, standing back to cheer her on her way. */
    Rigs.register('slip_caulkers', function (spec, ctx) {
      var side = spec.side || 1, seed = spec.seed || 0;
      var LOOKS = [{ hat: 'flatcap', hatColour: '#5a4a3a', kit: [{ k: 'apron', c: '#c8b890' }] },
                   { hat: 'flatcap', hatColour: '#3a4a5a', kit: [{ k: 'apron', c: '#b8a880' }] }];
      var zs = spec.zs || [spec.p[2] - 3.5, spec.p[2] + 3.5];
      var span = Math.abs(zs[zs.length - 1] - zs[0]) / 2;
      return {
        radius: 40 + span,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!pen.near || !M) return;
          var L = launch(), working = L.st === 'ready' || L.st === 'knocking';
          var hull = spec.p[0] - side * 3.6;         // her side, where the seams are
          for (var i = 0; i < zs.length; i++) {
            var z = zs[i];
            var f = frame([spec.p[0] - side * 0.85, spec.p[1], z], side > 0 ? -Math.PI / 2 : Math.PI / 2, 1);
            var k = i * 1.7 + seed * 2.3;
            var o = M.merge(M.idle(t, k), dress(LOOKS[(i + seed) % 2]), { t: t });
            if (working) {
              // the iron's point on the seam, its butt toward him; the mallet
              // swung back and brought down on the butt
              var sy = spec.p[1] + 3.3 + (i ? 0.25 : -0.15);
              var tipW = [hull + side * 0.05, sy, z + 0.3], butW = [hull + side * 1.2, sy - 0.05, z + 0.35];
              // the mallet swung back, brought down hard, and back again
              var ph = ((t * 1.25 + k * 0.37) % 1 + 1) % 1;
              var hit = ph < 0.12 ? 1 - smooth(ph / 0.12) : (ph < 0.25 ? 0 : smooth((ph - 0.25) / 0.6));
              o.nod = 0.15; o.lean = 0.06;
              o.aimL = aimAt(f, o, [butW[0] + side * 0.2, butW[1] - 0.05, butW[2] + 0.1]);
              var on = aimAt(f, o, butW), back = [-1.6, 2.6, 0.6];
              o.aimR = [on[0] + (back[0] - on[0]) * hit, on[1] + (back[1] - on[1]) * hit, on[2] + (back[2] - on[2]) * hit];
              pen.rod(tipW, butW, 0.14, '#5a5a60', { m: 'metal' });
              var fr = person(pen, f, o);
              if (fr) {
                var B = M.body(), reach = Math.hypot(on[0] + B.arm.x, on[1] - B.arm.y, on[2]);
                var hl = clamp(reach - 1.9, 0.5, 1.2), ra = fr.arm.r;
                pen.part(ra, 'box', [0, -2.02 - hl / 2 + 0.2, 0], [0.14, hl, 0.14], '#8a6a42');
                pen.part(ra, 'cyl', [0, -2.02 - hl + 0.2, 0], [0.55, 0.9, 0.55], '#6a4a2a', { rx: Math.PI / 2 });
              }
            } else {
              var ch = M.cheer(t, k);
              o = M.merge(o, ch);
              person(pen, f, o);
            }
          }
          void ctx;
        }
      };
    });

    /* The yard's dog: trotting about the lower yard, nose down -- and down to
       the edge of the basin barking when she goes in. */
    Rigs.register('slip_dog', function (spec, ctx) {
      var R = spec.r || 26, barkAt = 0, at = null, last = null;
      return {
        radius: R + 30,
        update: function (dt, t) {
          if (cheering(t) && t - barkAt > 0.9 && near(ctx, spec.p, 70) && ctx.sound) { barkAt = t; ctx.sound('slip_bark', spec.p, 0.6); }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          // round and round the quay in front of the east stands (not
          // through the crowd in them), and off to the edge of the slip to
          // bark at her when she goes
          var go = cheering(t), a = t * 0.25;
          var x = spec.p[0] + 20 + Math.cos(a) * 8, z = spec.p[2] + 9 + Math.sin(a) * 1.6;
          var yaw = Math.atan2(-Math.sin(a) * 8, Math.cos(a) * 1.6);
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1);
          last = t;
          if (go) { x = spec.p[0] + 11.2; z = spec.p[2] + 10.4; yaw = -Math.PI / 2; }
          if (!at) at = [x, z, yaw];
          var run = Math.hypot(x - at[0], z - at[1]);
          if (run > 0.05) {
            var step = Math.min(run, (go ? 9 : 4) * dt);
            at[0] += (x - at[0]) / run * step; at[1] += (z - at[1]) / run * step;
            if (run > 1) yaw = Math.atan2(x - at[0], z - at[1]);
          }
          at[2] += wrap(yaw - at[2]) * Math.min(1, dt * 6);
          var f = frame([at[0], spec.p[1], at[1]], at[2], 1);
          var trot = go ? Math.abs(Math.sin(t * 10)) * 0.4 : Math.abs(Math.sin(t * 8)) * 0.2;
          pen.part(f, 'box', [0, 1.1 + trot, 0], [0.8, 0.8, 1.8], '#8a5a2a');
          pen.part(f, 'box', [0, 1.6 + trot, 1.1], [0.7, 0.7, 0.8], '#8a5a2a');
          pen.part(f, 'box', [0, 1.4 + trot, 1.6], [0.4, 0.3, 0.4], '#1a1a1a');
          pen.part(f, 'box', [-0.3, 2.0 + trot, 1.0], [0.15, 0.4, 0.3], '#5a3a1a');
          pen.part(f, 'box', [0.3, 2.0 + trot, 1.0], [0.15, 0.4, 0.3], '#5a3a1a');
          pen.part(child(f, [0, 1.4 + trot, -0.9], 0.7 + Math.sin(t * 14) * 0.3, 0, 0), 'box', [0, 0, -0.3], [0.15, 0.15, 0.7], '#8a5a2a');
          for (var k = 0; k < 4; k++) {
            var lx = k < 2 ? -0.25 : 0.25, lz = k % 2 ? 0.6 : -0.6;
            pen.part(f, 'box', [lx, 0.4, lz + Math.sin(t * 12 + k) * 0.15], [0.2, 0.8, 0.2], '#7a4a22');
          }
        }
      };
    });

    /* The ship's cat, who will not get off for the launch: on her forecastle
       washing a paw while she stands on the ways -- and riding her down the
       slip and out into the basin when she goes. */
    Rigs.register('slip_cat', function (spec) {
      return {
        radius: 80,
        draw: function (pen, t) {
          var L = launch(), h = L.hull, p = spec.p;
          var at = [p[0], p[1], p[2]], pitch = 0;
          if ((L.st === 'sliding' || L.st === 'afloat') && h) {
            at = [p[0], p[1] + h.dy - (p[2] - h.mid) * h.pitch, p[2] + h.dz];
            pitch = h.pitch;
          } else if (L.st !== 'ready' && L.st !== 'knocking') return;
          var f = child(frame(at, Math.PI + Math.sin(t * 0.4) * 0.3, 1), [0, 0, 0], pitch, 0, 0);
          pen.part(f, 'box', [0, 0.45, 0], [0.7, 0.7, 1.2], '#e8873a');
          pen.part(f, 'box', [0, 1.0, 0.55], [0.6, 0.55, 0.55], '#e8873a');
          pen.part(f, 'box', [-0.2, 1.35, 0.6], [0.14, 0.24, 0.1], '#e8873a');
          pen.part(f, 'box', [0.2, 1.35, 0.6], [0.14, 0.24, 0.1], '#e8873a');
          pen.part(f, 'box', [-0.14, 1.05, 0.83], [0.08, 0.08, 0.02], '#2a8a3a');
          pen.part(f, 'box', [0.14, 1.05, 0.83], [0.08, 0.08, 0.02], '#2a8a3a');
          pen.part(child(f, [0, 0.5, -0.6], -0.9 + Math.sin(t * 2) * 0.3, Math.sin(t * 1.7) * 0.4, 0), 'box', [0, 0.5, 0], [0.14, 1.0, 0.14], '#e8873a');
          var lick = L.st === 'ready' ? Math.max(0, Math.sin(t * 0.8)) : 0;
          pen.part(f, 'box', [0.2, 0.4 + lick * 0.5, 0.6], [0.16, 0.4, 0.16], '#f2ece0');
        }
      };
    });

    /* Rowing boats going round the basin: the oarsman on the middle thwart
       facing her stern, a pair of oars in his hands -- reaching forward,
       blades in, pulling through and leaning back, blades out and forward
       again -- and a passenger sat in the stern facing him, out to watch
       the launch. */
    var PASSENGERS = [
      { look: { hat: 'bonnet', hatColour: '#f2e2a0', band: '#c8302a' }, parasol: '#e8a8c8' },
      { look: { hat: 'tophat', kit: ['tie'] }, parasol: null }
    ];
    Rigs.register('slip_boats', function (spec, ctx) {
      var R = spec.r || 9, seed = spec.seed || 0;
      var LOCK = [1.6, 1.05, -0.3], ROWER = 0.6, STERN_SEAT = -3.0;
      return {
        radius: R + 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var w = ctx && ctx.water ? ctx.water() : spec.p[1];
          var a = t * 0.12 + seed;
          var f = child(frame([spec.p[0] + Math.cos(a) * R, w + 0.1 + Math.sin(t * 1.5) * 0.08, spec.p[2] + Math.sin(a) * R * 1.4],
                              Math.atan2(-Math.sin(a), Math.cos(a) * 1.4), 1), [0, 0, 0], Math.sin(t * 1.3) * 0.04, 0, Math.sin(t * 1.1) * 0.05);
          var col = seed % 2 ? '#2a5aa8' : '#c8302a';
          // the boat: her hull, the bottom boards, the gunwales, her bow
          // drawn in, the thwart, the stern seat and the stretcher
          pen.part(f, 'box', [0, 0.15, 0], [3.2, 0.9, 8.0], col);
          pen.part(f, 'box', [0, 0.25, 4.6], [2.2, 0.7, 1.4], col, { rx: -0.25 });
          pen.part(f, 'box', [0, 0.62, -0.2], [2.8, 0.06, 7.2], '#c8a070');
          for (var e = -1; e <= 1; e += 2) pen.part(f, 'box', [e * 1.5, 0.82, 0], [0.2, 0.3, 8.0], '#e8e0cc');
          pen.part(f, 'box', [0, 0.92, ROWER + 0.1], [2.8, 0.5, 0.8], '#a87a4a');
          pen.part(f, 'box', [0, 0.92, STERN_SEAT - 0.1], [2.8, 0.5, 1.0], '#a87a4a');
          pen.part(f, 'box', [0, 0.75, -1.15], [2.2, 0.25, 0.15], '#8a6a42');
          var M = global.Mannequin;
          if (!M) return;
          // the stroke: drive (blades in) for 40%, recovery the rest
          var ph = ((t * 0.42 + seed * 0.37) % 1 + 1) % 1, drive = ph < 0.4;
          var k = drive ? smooth(ph / 0.4) : 1 - smooth((ph - 0.4) / 0.6);
          var catchH = [0.72, 0.75, 1.75], finH = [1.25, 0.35, 0.6];
          var y = drive ? 0.22 * Math.sin(k * Math.PI) : -0.12 * Math.sin(k * Math.PI);
          var hand = [catchH[0] + (finH[0] - catchH[0]) * k, catchH[1] + (finH[1] - catchH[1]) * k + y, catchH[2] + (finH[2] - catchH[2]) * k];
          var rf = child(f, [0, 0.67, ROWER], 0, Math.PI, 0);
          var o = M.merge(dress(seed % 2 ? { hat: 'boater', band: '#2a5aa8' } : { hat: 'straw' }),
                          { t: t, sit: 'chair', seat: 0.5, lean: 0.3 - 0.55 * k, nod: -0.1 + 0.15 * k,
                            aimL: hand, aimR: [-hand[0], hand[1], hand[2]], ll: 0.25 * k, rl: 0.25 * k, lk: -0.35 * k, rk: -0.35 * k,
                            turn: Math.sin(t * 0.3 + seed) > 0.8 ? 0.9 : 0 });
          var fr = person(pen, rf, o);
          if (fr) {
            // each oar from his hand through its rowlock and out to the blade
            [[fr.hand.l, -1], [fr.hand.r, 1]].forEach(function (h) {
              var lock = point(f, [h[1] * LOCK[0], LOCK[1], LOCK[2]]), hp = h[0].p;
              var d = [lock[0] - hp[0], lock[1] - hp[1], lock[2] - hp[2]], dl = Math.hypot(d[0], d[1], d[2]) || 1;
              var blade = [lock[0] + d[0] / dl * 3.4, lock[1] + d[1] / dl * 3.4, lock[2] + d[2] / dl * 3.4];
              pen.rod(hp, blade, 0.14, '#c8a070');
              var bf = frame(blade, Math.atan2(d[0], d[2]), 1);
              pen.part(bf, 'box', [0, 0, 0], [0.08, 0.6, 1.2], '#c8a070');
              pen.part(frame(lock, 0, 1), 'box', [0, -0.12, 0], [0.12, 0.3, 0.12], '#3a3a40', { m: 'metal' });
            });
          }
          // the passenger in the stern, facing him
          var pass = PASSENGERS[seed % 2], pf = child(f, [0, 0.67, STERN_SEAT], 0, 0, 0);
          var po = M.merge(M.idle(t, seed + 4), dress(pass.look), { t: t, sit: 'chair', seat: 0.5,
                           turn: Math.sin(t * 0.21 + seed) * 0.6 });
          if (pass.parasol) {
            po.aimR = [-0.55, 1.0, 0.9];
            po.hold = function (pen2, hf) {
              pen2.part(hf, 'cyl', [0, 1.5, 0], [0.08, 3.2, 0.08], '#5a3a22');
              pen2.part(hf, 'cone', [0, 3.2, 0], [3.2, 0.9, 3.2], pass.parasol);
              pen2.part(hf, 'sph', [0, 3.7, 0], [0.18, 0.18, 0.18], '#f4f0f0');
            };
            po.aimL = [1.5, 0.15, 0.6];
          } else {
            po.aimL = [1.45, 0.25, 0.3]; po.aimR = [-1.45, 0.25, 0.3];
          }
          person(pen, pf, po);
        }
      };
    });

    /* Confetti and streamers over the stands when she goes. */
    Rigs.register('slip_confetti', function (spec) {
      var R = spec.r || 12, seed = spec.seed || 0;
      return {
        radius: R + 30,
        draw: function (pen, t) {
          if (!pen.near || !cheering(t)) return;
          for (var i = 0; i < 40; i++) {
            var u = ((t * 0.3 + hash(i + seed)) % 1);
            var x = spec.p[0] + (hash(i * 3 + seed) - 0.5) * 2 * R + Math.sin(t * 2 + i) * 0.6;
            var z = spec.p[2] + (hash(i * 7 + seed) - 0.5) * 2 * R;
            pen.part(frame([x, spec.p[1] - u * 10, z], t * 3 + i, 1), 'box', [0, 0, 0], [0.35, 0.05, 0.25], BUNT[i % BUNT.length],
                     { rx: t * 5 + i, rz: t * 4 });
          }
        }
      };
    });

    /* The launch bell in its frame: still while she stands on the ways, rung
       hard while the mallets knock the wedges home and as she goes, dying
       away once she is afloat. */
    Rigs.register('slip_bell', function (spec, ctx) {
      var ringAt = 0;
      var swing = function (t) {
        var L = launch(), since = t - (L.splash || 0);
        if (L.st === 'knocking') return Math.sin(t * 5) * 0.75;
        if (L.st === 'sliding') return Math.sin(t * 6.5) * 0.95;
        if (L.st === 'afloat' && since < 5) return Math.sin(t * 5) * 0.75 * (1 - since / 5);
        return Math.sin(t * 0.7) * 0.03;
      };
      return {
        radius: 40,
        update: function (dt, t) {
          var a = swing(t);
          if (Math.abs(a) > 0.55 && t - ringAt > 0.45 && near(ctx, spec.p, 90) && ctx.sound) {
            ringAt = t;
            ctx.sound('slip_bell', spec.p, 0.7);
          }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var a = swing(t), f = child(frame(spec.p, 0, 1), [0, 0, 0], a, 0, 0);
          pen.part(f, 'box', [0, -0.3, 0], [1.8, 0.6, 0.8], '#5a3a1a');
          pen.part(f, 'cyl', [0, -0.95, 0], [1.1, 0.7, 1.1], '#c89a3a', { m: 'metal' });
          pen.part(f, 'cyl', [0, -1.75, 0], [1.6, 0.9, 1.6], '#c89a3a', { m: 'metal' });
          pen.part(f, 'cyl', [0, -2.35, 0], [2.2, 0.35, 2.2], '#b88a2a', { m: 'metal' });
          var cl = child(f, [0, -1.0, 0], -a * 0.5, 0, 0);
          pen.part(cl, 'box', [0, -0.7, 0], [0.12, 1.4, 0.12], '#3a3a40', { m: 'metal' });
          pen.part(cl, 'sph', [0, -1.5, 0], [0.45, 0.45, 0.45], '#3a3a40', { m: 'metal' });
          pen.rod([spec.p[0], spec.p[1] - 0.3, spec.p[2] + 0.4], [spec.p[0] + 0.6, spec.p[1] - 7.4, spec.p[2] + 0.9 + a * 0.6], 0.06, '#e8e0cc');
        }
      };
    });

    /* The saluting battery: as she goes down the ways the two guns fire a
       salute, turn and turn about -- a flash, a bang, smoke rolling out over
       the harbour -- and again when the next hull is on the ways. */
    Rigs.register('slip_salute', function (spec, ctx) {
      var side = spec.side || 1, last = null, shots = [];
      return {
        radius: 70,
        update: function (dt, t) {
          var st = launch().st;
          if (st !== last) {
            if (st === 'sliding' || (last === 'afloat' && st === 'ready')) {
              for (var i = 0; i < 4; i++) shots.push({ at: t + 0.4 + i * 0.9, gun: i % 2, fired: false });
            }
            last = st;
          }
          shots.forEach(function (s) {
            if (!s.fired && t >= s.at) {
              s.fired = true;
              if (near(ctx, spec.p, 170) && ctx.sound) ctx.sound('slip_salute', spec.p, 0.8);
            }
          });
          shots = shots.filter(function (s) { return t - s.at < 4.5; });
        },
        draw: function (pen, t) {
          shots.forEach(function (s) {
            var e = t - s.at;
            if (e < 0) return;
            var mx = spec.p[0] + (s.gun ? 2 : -2) * side, my = spec.p[1] + 1.4, mz = spec.p[2] + 3.6;
            if (e < 0.16) pen.part(frame([mx, my, mz + 0.8], 0, 1), 'sph', [0, 0, 0], [2.6, 2.6, 2.6], '#ffd060', { m: 'neon', a: 1 - e / 0.16 });
            var u = clamp(e / 4.2, 0, 1);
            for (var k = 0; k < 6; k++) {
              var d = (1 + k * 0.8) * Math.sqrt(u) * 4, sz = 1.4 + u * 5 + k * 0.5;
              pen.part(frame([mx + Math.sin(k * 2.1 + s.at) * (0.5 + u * 2.5), my + u * 3.5 + k * 0.25, mz + d], 0, 1), 'sph', [0, 0, 0],
                       [sz, sz * 0.8, sz], k % 2 ? '#e2e2dc' : '#cfcfc8', { a: 0.6 * (1 - u) });
            }
          });
        }
      };
    });

    /* Smoke from a chimney, rising and drifting off. */
    Rigs.register('slip_smoke', function (spec) {
      var seed = spec.seed || 0, thin = spec.thin ? 0.6 : 1;
      return {
        radius: 40,
        draw: function (pen, t) {
          for (var k = 0; k < 6; k++) {
            var u = ((t * 0.18 + k / 6 + seed * 0.1) % 1), sz = (1.0 + u * 4) * thin;
            pen.part(frame([spec.p[0] + u * 4 + Math.sin(t * 0.5 + k) * 0.6, spec.p[1] + u * 12, spec.p[2] - u * 2], 0, 1), 'sph',
                     [0, 0, 0], [sz, sz * 0.8, sz], u < 0.3 ? '#8a8a8a' : '#c8c8c8', { a: 0.45 * (1 - u) });
          }
        }
      };
    });
  }

  // ========================================================== the sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('slip_band', function (vol) {
      var tune = [392, 440, 494, 523, 494, 440, 392, 523];
      for (var i = 0; i < tune.length; i++) {
        (function (k) {
          this.later(k * 260, function () { this.tone({ type: 'sawtooth', freq: tune[k], freqEnd: tune[k], dur: 0.24, gain: 0.03 * vol }); });
        }).call(this, i);
      }
      for (var j = 0; j < 4; j++) {
        this.later(j * 520, function () { this.tone({ type: 'sine', freq: 90, freqEnd: 70, dur: 0.18, gain: 0.08 * vol }); });
      }
    });
    GA.register('slip_anvil', function (vol) {
      this.tone({ type: 'triangle', freq: 1800, freqEnd: 1700, dur: 0.35, gain: 0.06 * vol });
      this.noise({ filter: 'highpass', freq: 3000, freqEnd: 2000, dur: 0.12, gain: 0.15 * vol });
    });
    GA.register('slip_bell', function (vol) {
      this.tone({ type: 'sine', freq: 523, freqEnd: 521, dur: 1.9, gain: 0.07 * vol });
      this.tone({ type: 'sine', freq: 1246, freqEnd: 1242, dur: 1.2, gain: 0.035 * vol });
      this.tone({ type: 'triangle', freq: 1568, freqEnd: 1560, dur: 0.6, gain: 0.02 * vol });
      this.noise({ filter: 'highpass', freq: 4000, freqEnd: 3000, dur: 0.05, gain: 0.08 * vol });
    });
    GA.register('slip_salute', function (vol) {
      this.noise({ filter: 'lowpass', freq: 400, freqEnd: 60, dur: 0.9, gain: 0.5 * vol });
      this.tone({ type: 'sine', freq: 90, freqEnd: 34, dur: 0.6, gain: 0.25 * vol });
      this.later(140, function () { this.noise({ filter: 'lowpass', freq: 200, freqEnd: 50, dur: 1.2, gain: 0.15 * vol }); });
    });
    GA.register('slip_bark', function (vol) {
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 500, dur: 0.12, gain: 0.35 * vol });
      this.tone({ type: 'square', freq: 320, freqEnd: 240, dur: 0.1, gain: 0.04 * vol });
    });
  }

  // =========================================================== the arrival
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH, HEAVY = K.HEAVY;
    var seg = K.seg, outBack = K.outBack, dot = K.dot, additive = K.additive;
    var roundRect = K.roundRect, between = K.between, wobble = K.wobble;
    var PB = global.PBIntro || {};

    /* The hull side on, bow to the right: red bottom, white boot-top, black
       topsides, the gold stripe, gunports, the stern gallery. */
    var hullSide = function (ctx, x, y, s, tilt) {
      ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.scale(s, s);
      ctx.fillStyle = '#a8382a';
      ctx.beginPath(); ctx.moveTo(-230, 0); ctx.lineTo(200, 0); ctx.quadraticCurveTo(250, -10, 270, -60); ctx.lineTo(-240, -60); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#f2ece0'; ctx.fillRect(-242, -70, 514, 10);
      ctx.fillStyle = '#2a2420';
      ctx.beginPath(); ctx.moveTo(-246, -70); ctx.lineTo(272, -70); ctx.lineTo(296, -170); ctx.lineTo(240, -170); ctx.lineTo(-200, -160);
      ctx.lineTo(-210, -200); ctx.lineTo(-250, -200); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#e0b040'; ctx.fillRect(-240, -128, 520, 7); ctx.fillRect(-252, -208, 48, 10);
      ctx.fillStyle = '#141010';
      for (var g = 0; g < 8; g++) ctx.fillRect(-170 + g * 52, -108, 18, 14);
      ctx.fillStyle = '#ffe6a0'; ctx.fillRect(-244, -188, 30, 12);
      ctx.strokeStyle = '#b88a5a'; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(280, -160); ctx.lineTo(380, -230); ctx.stroke();
      ctx.fillStyle = '#e0b040'; ctx.beginPath(); ctx.arc(298, -140, 16, 0, TAU); ctx.fill();
      // her lower masts and their tops, and the flags she is dressed in from
      // the end of the bowsprit over the mastheads to her stern
      var heads = [[380, -230], [160, -340], [20, -372], [-150, -310], [-236, -206]];
      [[160, -340], [20, -372], [-150, -310]].forEach(function (m) {
        ctx.fillStyle = '#a87a4a'; ctx.fillRect(m[0] - 7, m[1], 14, (m[0] < -100 ? -200 : -165) - m[1]);
        ctx.fillStyle = '#b88a5a'; ctx.fillRect(m[0] - 26, m[1] + 46, 52, 8);
        ctx.fillStyle = '#2a2420'; ctx.fillRect(m[0] - 10, m[1] - 6, 20, 8);
        ctx.strokeStyle = 'rgba(200,184,140,0.8)'; ctx.lineWidth = 2;
        for (var sh = -1; sh <= 1; sh += 2) {
          ctx.beginPath(); ctx.moveTo(m[0] + sh * 22, m[1] + 50); ctx.lineTo(m[0] + sh * 40, m[0] < -100 ? -204 : -172); ctx.stroke();
        }
      });
      ctx.strokeStyle = '#e8e0cc'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(heads[0][0], heads[0][1]);
      for (var hq = 1; hq < heads.length; hq++) ctx.lineTo(heads[hq][0], heads[hq][1]);
      ctx.stroke();
      var fk = 0;
      for (var hs = 0; hs < heads.length - 1; hs++) {
        var A = heads[hs], B = heads[hs + 1], nf = Math.floor(Math.hypot(B[0] - A[0], B[1] - A[1]) / 26);
        for (var fj = 1; fj < nf; fj++) {
          var fx = A[0] + (B[0] - A[0]) * fj / nf, fy = A[1] + (B[1] - A[1]) * fj / nf;
          ctx.fillStyle = BUNT[fk++ % 5];
          ctx.beginPath(); ctx.moveTo(fx - 8, fy); ctx.lineTo(fx + 8, fy); ctx.lineTo(fx, fy + 20); ctx.closePath(); ctx.fill();
        }
      }
      ctx.restore();
    };

    Intro.register('pb_slip', {
      name: 'Shipwright\'s Slip',
      tagline: 'Launch day at the shipyard. Clear the ways when they knock her free -- and mind the wave.',
      accent: '#e0b040',
      cues: [[0.2, 'pb_gull', 0.5], [0.5, 'slip_band', 0.7], [1.0, 'pb_twist_launch', 0.9], [1.4, 'pb_launch_rumble', 0.9],
             [2.5, 'pb_launch_splash', 1.0], [2.7, 'pb_launch_cheer', 0.8], [3.2, 'pb_coins', 0.5]],
      shakes: [[2.5, 4, 0.45]],
      tagY: 650, tagAt: 4.0,
      setup: function (r) {
        var d = { crowd: [], confetti: [] };
        for (var i = 0; i < 40; i++) {
          var tier = i % 3;
          d.crowd.push([between(r, 30, 760), 556 + tier * 22, r(), Math.floor(r() * 5)]);
        }
        d.crowd.sort(function (a, b) { return a[1] - b[1]; });
        d.cobbles = [];
        for (var q = 0; q < 90; q++) d.cobbles.push([between(r, 0, VW), between(r, 726, VH), between(r, 18, 34), r()]);
        for (var j = 0; j < 70; j++) d.confetti.push([between(r, 0, VW), between(r, -200, 0), r(), Math.floor(r() * 5)]);
        return d;
      },
      draw: function (ctx, t, d) {
        // a clear launch-day morning
        var sky = ctx.createLinearGradient(0, 0, 0, 520);
        sky.addColorStop(0, '#2a76cc'); sky.addColorStop(0.7, '#9ac8f0'); sky.addColorStop(1, '#f2ead6');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        additive(ctx, function () { dot(ctx, '#fff6d8', 260, 110, 180, 0.5); dot(ctx, '#ffffff', 260, 110, 40, 1); });
        // the hill and the yard sloping down to the water
        ctx.fillStyle = '#6a9a4a';
        ctx.beginPath(); ctx.moveTo(0, 330); ctx.lineTo(520, 300); ctx.lineTo(VW, 330); ctx.lineTo(VW, 520); ctx.lineTo(0, 520); ctx.fill();
        ctx.fillStyle = '#d8bc80';
        ctx.beginPath(); ctx.moveTo(0, 360); ctx.lineTo(460, 340); ctx.lineTo(1180, 500); ctx.lineTo(0, 520); ctx.fill();
        // the mould loft on the hilltop, the forge chimney smoking
        ctx.fillStyle = '#e8e0cc'; ctx.fillRect(80, 250, 180, 80);
        ctx.fillStyle = '#4e5864'; ctx.beginPath(); ctx.moveTo(70, 252); ctx.lineTo(170, 200); ctx.lineTo(270, 252); ctx.fill();
        ctx.fillStyle = '#a8a296'; ctx.fillRect(1300, 280, 26, 90);
        for (var sm = 0; sm < 5; sm++) {
          var u = ((t * 0.3 + sm / 5) % 1);
          ctx.fillStyle = 'rgba(200,200,200,' + (0.5 * (1 - u)) + ')';
          ctx.beginPath(); ctx.arc(1313 + u * 60, 270 - u * 120, 14 + u * 30, 0, TAU); ctx.fill();
        }
        // the slip running down to the basin, the water at the bottom
        ctx.fillStyle = '#a89878';
        ctx.beginPath(); ctx.moveTo(180, 400); ctx.lineTo(1250, 610); ctx.lineTo(1250, 640); ctx.lineTo(180, 430); ctx.fill();
        var sea = ctx.createLinearGradient(0, 600, 0, VH);
        sea.addColorStop(0, '#2a7ab0'); sea.addColorStop(1, '#4aa8d0');
        ctx.fillStyle = sea; ctx.fillRect(0, 610, VW, VH - 610);
        if (PB.waves) PB.waves(ctx, 612, '#6ab8e0', t, 4, 1.0, 0.7);
        // the hull: standing on the ways, then away down the slip and into the water
        var go = seg(t, 1.3, 2.5), k = go * go;
        var hx = lerp(540, 1120, k), hy = lerp(470, 640, k) + (t > 2.5 ? Math.sin((t - 2.5) * 3) * 6 : 0);
        var tilt = 0.19 - (t > 2.5 ? Math.min(0.19, (t - 2.5) * 0.4) : 0);
        hullSide(ctx, hx, hy, 0.95, tilt);
        // bunting along the yard, the crowd in the stands, confetti once she goes
        for (var b = 0; b < 3; b++) {
          ctx.strokeStyle = '#e8e0cc'; ctx.lineWidth = 2; ctx.beginPath();
          for (var q = 0; q <= 20; q++) {
            var bx = 120 + b * 480 + q * 22, by = 230 + b * 30 + Math.sin(q / 20 * Math.PI) * 30;
            if (q === 0) ctx.moveTo(bx, by); else ctx.lineTo(bx, by);
            if (q < 20) {
              ctx.fillStyle = BUNT[(q + b) % 5]; ctx.beginPath(); ctx.moveTo(bx, by); ctx.lineTo(bx + 18, by + 2);
              ctx.lineTo(bx + 9, by + 22 + Math.sin(t * 5 + q) * 3); ctx.fill(); ctx.beginPath(); ctx.moveTo(bx, by);
            }
          }
          ctx.stroke();
        }
        var cheer = t > 1.3;
        // the stands beside the slip: tiers of benches, the crowd on them
        for (var st = 0; st < 3; st++) {
          ctx.fillStyle = ['#c8a070', '#b88a5a', '#a87a4a'][st];
          ctx.fillRect(10, 556 + st * 22, 770, 22);
        }
        ctx.fillStyle = '#8a6a42'; ctx.fillRect(10, 622, 770, 8);
        d.crowd.forEach(function (c, i) {
          var j = cheer ? Math.abs(Math.sin(t * 7 + i)) * 12 : 0;
          ctx.fillStyle = BUNT[c[3]]; ctx.fillRect(c[0], c[1] - 26 - j, 14, 20);
          ctx.fillStyle = '#f2c8a0'; ctx.fillRect(c[0] + 2, c[1] - 38 - j, 10, 10);
          if (cheer && i % 3 === 0) { ctx.fillStyle = '#1a1a1e'; ctx.fillRect(c[0] - 2, c[1] - 60 - j - Math.abs(Math.sin(t * 4 + i)) * 20, 18, 4); }
        });
        if (cheer) {
          d.confetti.forEach(function (c, i) {
            var y = c[1] + ((t - 1.3) * 160 + c[2] * 400) % 700;
            ctx.fillStyle = BUNT[c[3]]; ctx.save(); ctx.translate(c[0] + Math.sin(t * 3 + i) * 10, y); ctx.rotate(t * 5 + i);
            ctx.fillRect(-4, -2, 8, 4); ctx.restore();
          });
        }
        // the bottle swinging at her bow -- and bursting
        var sw = seg(t, 0.7, 1.15);
        if (t < 1.4) {
          var ang = Math.sin(sw * Math.PI * 0.5) * 1.1, px = 800, py = 300;
          var bxp = px - Math.sin(ang) * 120, byp = py + Math.cos(ang) * 120;
          ctx.strokeStyle = '#e8e0cc'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(bxp, byp); ctx.stroke();
          if (t < 1.15) { ctx.fillStyle = '#2a5a3a'; ctx.fillRect(bxp - 6, byp, 12, 30); }
          else additive(ctx, function () { dot(ctx, '#fff6d8', bxp, byp + 10, 60 * (t - 1.15) * 4, 0.8); });
        }
        // the splash as she goes in, and the wave running out
        if (t > 2.5) {
          var e = t - 2.5;
          for (var s = 0; s < 18; s++) {
            var sa = s / 18 * Math.PI;
            ctx.fillStyle = 'rgba(255,255,255,' + Math.max(0, 0.85 - e * 0.5) + ')';
            ctx.beginPath(); ctx.arc(1150 + Math.cos(sa) * (60 + e * 120), 620 - Math.sin(sa) * (90 + e * 60) + e * e * 80, 16 + (s % 3) * 6, 0, TAU); ctx.fill();
          }
          ctx.strokeStyle = 'rgba(255,255,255,' + Math.max(0, 0.8 - e * 0.4) + ')'; ctx.lineWidth = 8;
          ctx.beginPath(); ctx.ellipse(1150, 650, 80 + e * 380, 14 + e * 40, 0, 0, TAU); ctx.stroke();
        }
        // the quay in front: its granite kerb, the cobbles, a bollard
        ctx.fillStyle = '#6e8e94'; ctx.fillRect(0, 684, VW, 22);
        ctx.fillStyle = '#8e887c'; ctx.fillRect(0, 718, VW, VH - 718);
        ctx.fillStyle = '#bcb6aa'; ctx.fillRect(0, 704, VW, 16);
        ctx.fillStyle = '#a8a296'; ctx.fillRect(0, 716, VW, 4);
        d.cobbles.forEach(function (c) {
          ctx.fillStyle = c[3] < 0.5 ? '#9a948a' : '#a6a094';
          roundRect(ctx, c[0], c[1], c[2], c[2] * 0.55, 6); ctx.fill();
        });
        ctx.fillStyle = '#3a3a40'; roundRect(ctx, 1290, 700, 46, 52, 10); ctx.fill();
        ctx.fillStyle = '#5a5a60'; roundRect(ctx, 1282, 694, 62, 14, 7); ctx.fill();
        // the wave comes over the kerb in a sheet of spray ...
        if (t > 2.75) {
          var w = seg(t, 2.75, 3.4), fade = 1 - seg(t, 3.4, 4.2);
          for (var sp = 0; sp < 26; sp++) {
            var sx = 1500 - w * 1200 + (sp % 13) * 46, sy = 700 - Math.sin(sp * 1.7) * 30 - (1 - w) * 30;
            ctx.fillStyle = 'rgba(255,255,255,' + (0.8 * fade) + ')';
            ctx.beginPath(); ctx.arc(sx, sy, 16 + (sp % 4) * 7, 0, TAU); ctx.fill();
          }
          ctx.fillStyle = 'rgba(170,220,240,' + (0.55 * fade) + ')';
          ctx.fillRect(Math.max(0, 1500 - w * 1300), 718, VW, 26 * fade);
        }
        // ... and knocks our Corsair, gold bar and all, flat on his back
        if (PB.pirate) {
          var knocked = seg(t, 3.0, 3.35);
          ctx.save(); ctx.translate(560, 772); ctx.rotate(-knocked * 1.35); ctx.translate(-560, -772);
          PB.pirate(ctx, 560, 772, 1.0, t, 0, knocked > 0 ? 1 : 0, -1);
          ctx.restore();
          var fly = seg(t, 3.0, 3.8);
          ctx.save(); ctx.translate(540 - fly * 160, 704 - Math.sin(fly * Math.PI) * 170 + fly * 50); ctx.rotate(fly * 7);
          ctx.fillStyle = '#ffd040'; ctx.fillRect(-16, -7, 32, 14); ctx.fillStyle = '#fff2a0'; ctx.fillRect(-12, -5, 14, 4);
          ctx.restore();
        }
      },
      title: function (ctx, t, d, run) {
        // a ship's name board: dark blue, scrolled ends, gilt letters
        var at = 3.0;
        if (t < at) return;
        var k = outBack(seg(t, at, at + 0.45), 1.6);
        ctx.save();
        ctx.translate(800, 200);
        ctx.scale(k * 0.86, k * 0.86);
        ctx.rotate(wobble(t, at + 0.45, 0.02, 9, 5));
        ctx.fillStyle = 'rgba(0,0,0,0.35)'; roundRect(ctx, -500, -54, 1010, 140, 60); ctx.fill();
        var g = ctx.createLinearGradient(0, -70, 0, 70);
        g.addColorStop(0, '#1e3a6a'); g.addColorStop(1, '#0e1e3e');
        ctx.fillStyle = g; roundRect(ctx, -510, -68, 1020, 140, 64); ctx.fill();
        ctx.strokeStyle = '#e0b040'; ctx.lineWidth = 6; roundRect(ctx, -496, -56, 992, 116, 54); ctx.stroke();
        [-1, 1].forEach(function (e) {
          ctx.strokeStyle = '#e0b040'; ctx.lineWidth = 5;
          ctx.beginPath(); ctx.arc(e * 470, 2, 26, 0, TAU); ctx.stroke();
          ctx.beginPath(); ctx.arc(e * 470, 2, 12, 0, TAU); ctx.stroke();
        });
        ctx.globalAlpha = run.alpha;
        ctx.font = 'bold 22px ' + HEAVY; ctx.textAlign = 'center'; ctx.fillStyle = '#e0b040';
        ctx.fillText('PLUNDER BAY', 0, -82);
        if (PB.titleText) PB.titleText(ctx, (run.info.name || 'Shipwright\'s Slip').toUpperCase(), 0, 4, 840, 82, '#f6d878', '#3a2a08', 8);
        ctx.restore();
      }
    });
  }

  // ======================================================== the picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var bandana = function (colour) {
      return [{ t: 'sph', p: [0, 5.55, 0], s: [2.3, 1.1, 2.3], c: colour }, { t: 'box', p: [0, 5.3, -1.2], s: [0.5, 0.5, 0.4], c: colour }];
    };
    var GOLDBAR = { data: { parts: [
      { t: 'box', p: [0, 0.1, 0.9], s: [1.2, 0.5, 1.8], c: '#ffe27a', m: 'metal' }] } };
    Thumbs.registerWorld('pb_slip', {
      sky: { top: '#3a86d8', horizon: '#f2ead6', sun: [0.35, 0.78, 0.5], clouds: 0.3, tint: '#fff4e2' },
      camera: [[-30, 9.0, 34], [2, 12.0, -14], 50],
      build: function (parts, k) {
        k.box([0, -1.2, -60], [900, 0.4, 800], '#2a7ab0', { m: 'glass', a: 0.6 });
        k.box([0, -3.0, -60], [900, 0.4, 800], '#6e8e94');
        // the yard behind, terraces climbing the hill; the mould loft
        for (var tr = 0; tr < 7; tr++) {
          k.box([0, -0.5 + tr * 1.4, -44 - tr * 9], [220, 3.0 + tr * 0.0, 9], ['#e2cc94', '#d8bc80', '#ceb276'][tr % 3]);
        }
        k.box([0, 10, -120], [260, 4, 40], '#6a9a4a');
        k.box([-34, 15.5, -104], [26, 9, 12], '#e8e0cc');
        k.box([-34, 20.6, -104], [27, 1.4, 13], '#4e5864');
        k.box([30, 15.5, -104], [26, 9, 12], '#e8e0cc');
        k.box([30, 20.6, -104], [27, 1.4, 13], '#4e5864');
        // the slip, the stands of folk either side of it
        for (var i = 0; i < 10; i++) {
          k.box([0, 2.8 - i * 0.6 - 2, -40 + i * 5], [16, 4, 5], i % 2 ? '#a89878' : '#9c8c6c');
        }
        k.box([-26, 0.0, -18], [34, 3.2, 34], '#9a948a');
        k.box([26, 0.0, -18], [34, 3.2, 34], '#9a948a');
        for (var sd = -1; sd <= 1; sd += 2) {
          for (var tier = 0; tier < 3; tier++) {
            k.box([sd * (13 + tier * 3), 1.0 + tier * 0.8, -18], [3, 2.0 + tier * 1.6, 22], ['#c8a070', '#b88a5a'][tier % 2]);
          }
        }
        for (var c = 0; c < 8; c++) {
          var sd2 = c < 4 ? -1 : 1, tr2 = c % 3;
          k.player(sd2 * (13 + tr2 * 3), -26 + (c % 4) * 5, sd2 > 0 ? -Math.PI / 2 : Math.PI / 2,
                   { y: 2.0 + tr2 * 1.6, anim: 'jump', time: c * 0.37, wear: bandana(BUNT[c % 5]), face: 'face_grin' });
        }
        // the hull going down the ways, bow first, pitched down, the splash at her forefoot
        var pitch = 0.07, piv = [0, 4, -16];
        var H = function (kind, p, sz, col, o) {
          var dy = p[1] - piv[1], dz = p[2] - piv[2];
          var cy = Math.cos(pitch), sy = Math.sin(pitch);
          var q = [p[0], piv[1] + dy * cy - dz * sy, piv[2] + dy * sy + dz * cy];
          o = o || {};
          o.r = [pitch + ((o.r && o.r[0]) || 0), (o.r && o.r[1]) || 0, (o.r && o.r[2]) || 0];
          if (kind === 'box') k.box(q, sz, col, o); else k.shape(kind, q, sz, col, o);
        };
        H('box', [0, 0.6, -18], [5.2, 1.4, 34], '#a8382a');
        H('box', [0, 2.0, -18], [9.0, 1.4, 38], '#a8382a');
        H('box', [0, 3.0, -18], [11.4, 0.6, 40], '#f2ece0');
        H('box', [0, 6.6, -18], [12, 6.6, 40], '#2a2420');
        H('box', [0, 7.9, -17.9], [12.12, 0.5, 40], '#e0b040', { m: 'metal' });
        for (var g = 0; g < 6; g++) {
          [-1, 1].forEach(function (e) {
            H('box', [e * 6.05, 5.4, -32 + g * 5.5], [0.12, 1.1, 1.1], '#141010');
            H('box', [e * 6.5, 6.25, -32 + g * 5.5], [0.12, 1.1, 1.2], '#a8382a', { r: [0, 0, -e * 0.9] });
          });
        }
        H('box', [0, 6.2, 3.0], [8.4, 7.4, 2.6], '#2a2420');
        H('box', [0, 6.6, 5.0], [4.6, 6.6, 1.6], '#2a2420');
        H('box', [0, 2.6, 4.2], [3.6, 2.4, 2.4], '#a8382a');
        H('sph', [0, 7.6, 6.6], [1.8, 1.8, 1.8], '#e0b040', { m: 'metal' });
        H('box', [0, 11.5, 11.4], [0.8, 0.8, 12], '#b88a5a', { r: [-0.5, 0, 0] });
        H('box', [0, 10.8, -34], [12, 2.6, 8], '#2a2420');
        H('box', [0, 12.6, -37.6], [11, 1.0, 0.6], '#e0b040', { m: 'metal' });
        [[-6, 15], [-18, 17], [-31, 12]].forEach(function (m) {
          var top = m[0] < -28 ? 12.4 : 10.2;
          H('cyl', [0, top + m[1] / 2, m[0]], [1.2, m[1], 1.2], '#a87a4a');
          H('box', [0, top + m[1] * 0.72, m[0]], [3.6, 0.4, 3.0], '#b88a5a');
        });
        // dressed overall: flags from the bowsprit over the mastheads
        var pts = [[0, 16.8, 16.4], [0, 25.6, -6], [0, 27.6, -18], [0, 24.6, -31], [0, 13.2, -37.8]];
        var fl = 0;
        for (var sg = 0; sg < pts.length - 1; sg++) {
          var a = pts[sg], b2 = pts[sg + 1], L = Math.hypot(b2[1] - a[1], b2[2] - a[2]), n = Math.floor(L / 2.4);
          for (var j = 1; j < n; j++) {
            var u = j / n;
            H('box', [0, a[1] + (b2[1] - a[1]) * u - 0.7, a[2] + (b2[2] - a[2]) * u], [0.08, 1.2, 1.0], BUNT[fl++ % 5]);
          }
        }
        // the splash at her forefoot
        for (var s2 = 0; s2 < 14; s2++) {
          var ang = s2 / 14 * Math.PI;
          k.shape('sph', [Math.cos(ang) * 7.5, 0.6 + Math.sin(ang) * 3.4 + (s2 % 3) * 0.8, 9 + Math.sin(ang) * 3.0],
                  [3.0 + (s2 % 2), 3.4, 3.0], '#ffffff', { a: 0.78 });
        }
        // bunting over it all, pole to pole
        [[-16, -2], [16, -2]].forEach(function (p) {
          k.box([p[0], 7, p[1]], [0.5, 14, 0.5], '#f2ece0');
          k.shape('sph', [p[0], 14.3, p[1]], [0.8, 0.8, 0.8], '#e0b040', { m: 'metal' });
        });
        for (var bf = 0; bf < 14; bf++) {
          var bu = (bf + 0.5) / 14, bx = -16 + 32 * bu, by = 13.4 - Math.sin(bu * Math.PI) * 2.6;
          k.box([bx, by - 0.5, -2], [1.0, 1.0, 0.06], BUNT[bf % 5], { r: [0, 0, (bf % 2 ? 0.2 : -0.2)] });
        }
        // the quay in front; our Corsair running clear of the wave with a gold bar
        k.box([-4, 0.0, 26], [70, 4.2, 18], '#9a948a');
        k.box([-4, 2.15, 17.2], [70, 0.3, 1.2], '#bcb6aa');
        k.player(-12, 24, -0.4, { y: 2.1, anim: 'run', time: 0.35, holding: GOLDBAR, wear: bandana('#c8302a'), face: 'face_grin' });
      }
    });
  }
})(window);
