/* Villa Luminosa (app/game/maps/events/whodunit/villa.py): its painted
   surfaces, its moving parts, its arrival and its picture.

   Rigs (all villa_*): the marble statues in the gallery, the garden and the
   grotto (whose heads turn after anyone who moves in the statues' hour), the
   stone angel in the cypress walk that comes closer while nobody is looking,
   the fountain's jets, the bell in the belvedere, the garden lanterns that
   go out when it tolls, the paddle steamer, the sailing boats, the swans, the
   runabout at the jetty, a fisherman rowing, the seaplane that comes down on
   the lake, the sculptor at his block, the pianist, the dinner party on the
   terrace, fireflies, the flag on the roof, a peacock, the tower clock's
   works and the drips in the grotto. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var MARBLE = '#f2efe8', GOLD = '#d8a838', STUCCO = '#e8b888';

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    function text(ctx, s, x, y, font, col, align) {
      ctx.font = font; ctx.fillStyle = col; ctx.textAlign = align || 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(s, x, y);
    }
    // marble in squares and diamonds, veined
    paint('villa_marble', function (ctx) {
      ctx.fillStyle = '#efe9de'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#8a7a6a';
      [[0, 0], [64, 64]].forEach(function (o) { ctx.fillRect(o[0], o[1], 64, 64); });
      ctx.fillStyle = '#e8e0d0';
      [[0, 0], [64, 64]].forEach(function (o) {
        ctx.beginPath(); ctx.moveTo(o[0] + 32, o[1] + 4); ctx.lineTo(o[0] + 60, o[1] + 32); ctx.lineTo(o[0] + 32, o[1] + 60);
        ctx.lineTo(o[0] + 4, o[1] + 32); ctx.closePath(); ctx.fill();
      });
      ctx.strokeStyle = 'rgba(120,110,100,0.25)'; ctx.lineWidth = 1;
      for (var v = 0; v < 6; v++) {
        ctx.beginPath(); ctx.moveTo(v * 22, 0); ctx.quadraticCurveTo(v * 22 + 30, 60, v * 22 - 10, 128); ctx.stroke();
      }
    });
    // ashlar: courses of dressed stone, weathered
    paint('villa_ashlar', function (ctx) {
      ctx.fillStyle = '#b8b0a0'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 6; r++) {
        var off = (r % 2) * 20;
        for (var c = -1; c < 4; c++) {
          ctx.fillStyle = ['#c8c0b0', '#b0a898', '#bcb4a4', '#a8a090'][(r * 3 + c + 4) % 4];
          ctx.fillRect(c * 40 + off + 2, r * 21.3 + 2, 36, 17.3);
        }
      }
      ctx.fillStyle = 'rgba(60,70,40,0.18)'; ctx.fillRect(0, 96, 128, 32);
    });
    // the cliffs: grey rock in ledges, bushes in the cracks
    paint('villa_rock', function (ctx) {
      ctx.fillStyle = '#8a8478'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 9; i++) {
        var y = i * 15 + 4;
        ctx.fillStyle = ['#9a9488', '#7a7468', '#868074'][i % 3];
        ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(30 + (i * 37) % 50, y - 6); ctx.lineTo(80, y + 3);
        ctx.lineTo(128, y - 4); ctx.lineTo(128, y + 12); ctx.lineTo(0, y + 12); ctx.fill();
      }
      ctx.fillStyle = '#4a6a3a';
      [[20, 30], [90, 60], [50, 100], [110, 18], [8, 84]].forEach(function (p) {
        ctx.beginPath(); ctx.arc(p[0], p[1], 7, 0, TAU); ctx.fill();
      });
    });
    // herringbone parquet
    paint('villa_parquet', function (ctx) {
      ctx.fillStyle = '#9a6a3a'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 8; r++) {
        for (var c = 0; c < 8; c++) {
          ctx.fillStyle = ['#a87848', '#8a5a2a', '#b88858', '#9a6a3a'][(r + c) % 4];
          if ((r + c) % 2) ctx.fillRect(c * 16, r * 16, 16, 6); else ctx.fillRect(c * 16, r * 16, 6, 16);
        }
      }
      ctx.strokeStyle = 'rgba(60,30,10,0.35)';
      for (var g = 0; g <= 128; g += 16) {
        ctx.beginPath(); ctx.moveTo(g, 0); ctx.lineTo(g, 128); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(0, g); ctx.lineTo(128, g); ctx.stroke();
      }
    });
    paint('villa_runner', function (ctx) {
      ctx.fillStyle = '#7a2a2a'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#d8a838'; ctx.fillRect(8, 0, 4, 128); ctx.fillRect(116, 0, 4, 128);
      for (var y = 16; y < 128; y += 32) {
        ctx.strokeStyle = '#d8a838'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.arc(64, y, 10, 0, TAU); ctx.stroke();
      }
    });
    // a Persian carpet
    paint('villa_carpet', function (ctx) {
      ctx.fillStyle = '#5a2a3a'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#d8b878'; ctx.lineWidth = 5; ctx.strokeRect(6, 6, 116, 116);
      ctx.strokeStyle = '#2a4a6a'; ctx.lineWidth = 3; ctx.strokeRect(16, 16, 96, 96);
      ctx.fillStyle = '#d8b878';
      ctx.beginPath(); ctx.ellipse(64, 64, 30, 20, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#2a4a6a';
      ctx.beginPath(); ctx.ellipse(64, 64, 16, 10, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#c86a4a';
      [[30, 30], [98, 30], [30, 98], [98, 98]].forEach(function (p) { ctx.beginPath(); ctx.arc(p[0], p[1], 6, 0, TAU); ctx.fill(); });
    });
    // a coffered ceiling, gilt rosettes
    paint('villa_coffer', function (ctx) {
      ctx.fillStyle = '#efe6d4'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 2; i++) {
        for (var j = 0; j < 2; j++) {
          var x = i * 64, y = j * 64;
          ctx.fillStyle = '#d8ccb4'; ctx.fillRect(x + 6, y + 6, 52, 52);
          ctx.fillStyle = '#e8dcc4'; ctx.fillRect(x + 12, y + 12, 40, 40);
          ctx.fillStyle = GOLD; ctx.beginPath(); ctx.arc(x + 32, y + 32, 7, 0, TAU); ctx.fill();
          ctx.strokeStyle = '#b89848'; ctx.lineWidth = 2; ctx.strokeRect(x + 12, y + 12, 40, 40);
        }
      }
    });
    // a painting of the lake: mountains, a sail, the evening
    paint('villa_lake', function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, '#f8c898'); g.addColorStop(0.55, '#e8a8a8'); g.addColorStop(0.56, '#6a8aa8'); g.addColorStop(1, '#3a5a7a');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#6a5a7a';
      ctx.beginPath(); ctx.moveTo(0, 72); ctx.lineTo(30, 30); ctx.lineTo(56, 60); ctx.lineTo(84, 24); ctx.lineTo(128, 70); ctx.lineTo(128, 72); ctx.fill();
      ctx.fillStyle = '#f2efe8';
      ctx.beginPath(); ctx.moveTo(90, 98); ctx.lineTo(90, 78); ctx.lineTo(100, 98); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#5a3a2a'; ctx.fillRect(84, 98, 20, 3);
    });
    // a lady in a portrait, pearls, a fan
    paint('villa_portrait', function (ctx) {
      ctx.fillStyle = '#3a4a3a'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#4a2a4a';
      ctx.beginPath(); ctx.moveTo(20, 128); ctx.quadraticCurveTo(64, 70, 108, 128); ctx.fill();
      ctx.fillStyle = '#f2d8c0'; ctx.beginPath(); ctx.ellipse(64, 56, 18, 24, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#3a2418'; ctx.beginPath(); ctx.ellipse(64, 40, 24, 16, 0, Math.PI, 0); ctx.fill();
      ctx.fillStyle = '#1a1a1e'; ctx.fillRect(56, 54, 4, 3); ctx.fillRect(68, 54, 4, 3);
      ctx.fillStyle = '#b02838'; ctx.fillRect(60, 68, 8, 3);
      ctx.strokeStyle = '#f2f0ea'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.arc(64, 82, 14, 0.2, Math.PI - 0.2); ctx.stroke();
      ctx.fillStyle = GOLD; ctx.beginPath(); ctx.moveTo(84, 100); ctx.arc(84, 100, 18, -2.4, -1.0); ctx.closePath(); ctx.fill();
    });
  }

  // ================================================================ rigs
  var Rigs = global.Rigs, W = global.WdRig;
  if (Rigs && W) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash;
    var person = W.person, statue = W.statue, dist = W.dist, mix = W.mix, pose = W.pose, grip = W.grip;
    var HATS = W.HATS, WEAR = W.WEAR, PROPS = W.PROPS;
    var Z0 = frame([0, 0, 0], 0, 1);
    var STONE_LOOK = { skin: MARBLE, shirt: MARBLE, pants: MARBLE, shoes: MARBLE, hands: MARBLE, hair: '#e2ddd2',
                       eyes: '#d8d2c6', mouth: '#d8d2c6' };
    function viewer(ctx) { return ctx.viewer ? ctx.viewer() : null; }
    function viewerNear(ctx, p, r) {
      var v = viewer(ctx);
      return !!(v && v.eye && dist(v.eye, p) < r);
    }
    function statuesOn(ctx) { var tw = ctx.twist ? ctx.twist() : null; return !!(tw && tw.on && tw.kind === 'statues'); }
    function tolling(ctx) { var tw = ctx.twist ? ctx.twist() : null; return !!(tw && tw.kind === 'statues' && (tw.on || tw.warn)); }
    // who is moving in the statues' hour (the server's list), where they are
    function movers(ctx) {
      var ax = ctx.snap ? ctx.snap() : null;
      var ids = (ax && ax.sv) || [];
      if (!ids.length || !ctx.players) return [];
      var set = {};
      ids.forEach(function (id) { set[String(id)] = true; });
      return ctx.players().filter(function (pl) { return set[String(pl.id)]; });
    }
    function along(path, u) {
      u = Math.max(0, Math.min(1, u));
      var total = 0, i, lens = [];
      for (i = 1; i < path.length; i++) {
        var l = Math.hypot(path[i][0] - path[i - 1][0], path[i][2] - path[i - 1][2]);
        lens.push(l); total += l;
      }
      var d = u * total;
      for (i = 1; i < path.length; i++) {
        if (d <= lens[i - 1] || i === path.length - 1) {
          var k = lens[i - 1] > 0 ? Math.min(1, d / lens[i - 1]) : 0;
          var a = path[i - 1], b = path[i];
          return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k,
                  Math.atan2(b[0] - a[0], b[2] - a[2])];
        }
        d -= lens[i - 1];
      }
      return [path[0][0], path[0][1], path[0][2], 0];
    }
    function wrap(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }

    var POSES = [
      { la: 0.25, ra: 2.75, rx: 0.15, ll: 0.15, rl: -0.1, lean: 0.04 },
      { la: 0.3, ra: 2.3, rx: -0.7, nod: 0.38, lean: 0.12 },
      { la: 0.9, lx: 0.7, ra: -0.9, rx: 0.4, lean: 0.35, ll: 0.5, rl: -0.4 },
      { la: 1.6, ra: 1.6, lx: 1.25, rx: 1.25, ll: -0.4, nod: -0.15 },
      { la: 0.4, ra: 1.1, rx: 0.3, nod: -0.1 }
    ];
    /* A marble statue on its plinth: a classical pose, a drape -- and in the
       statues' hour its head turns after whoever is moving. */
    Rigs.register('villa_statue', function (spec, ctx) {
      var pose = POSES[(spec.pose || 0) % POSES.length], s = spec.scale || 1.1, look = { turn: 0 };
      return {
        radius: 60,
        update: function (dt) {
          var want = 0;
          if (statuesOn(ctx)) {
            var p = spec.p, best = null, bd = 50;
            movers(ctx).forEach(function (pl) {
              var d = dist(pl.pos, p);
              if (d < bd) { bd = d; best = pl; }
            });
            if (best) want = Math.max(-1.3, Math.min(1.3, wrap(Math.atan2(best.pos[0] - p[0], best.pos[2] - p[2]) - (spec.yaw || 0))));
          }
          look.turn += (want - look.turn) * Math.min(1, dt * 2.5);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, s);
          var po = {};
          Object.keys(pose).forEach(function (k) { po[k] = pose[k]; });
          po.turn = (po.turn || 0) + look.turn;
          if ((spec.pose || 0) === 4) {
            po.hold = function (pen2, hand, side) {
              if (side < 0) return;
              pen2.part(hand, 'box', [0, 0.4, 0], [0.16, 7.0, 0.16], MARBLE);
              [-0.45, 0, 0.45].forEach(function (dx) { pen2.part(hand, 'box', [dx, 3.9, 0], [0.12, 1.0, 0.12], MARBLE); });
              pen2.part(hand, 'box', [0, 3.4, 0], [1.1, 0.14, 0.14], MARBLE);
            };
          }
          statue(pen, f, STONE_LOOK, po);
          pen.part(f, 'box', [0.2, 2.4, 0.05], [2.2, 1.4, 1.2], '#e8e4dc', { rz: 0.25 });
          pen.part(f, 'box', [-0.6, 3.6, 0.1], [0.9, 2.2, 1.1], '#e8e4dc', { rz: -0.3 });
        }
      };
    });

    /* The angel at the end of the cypress walk, her hands over her face:
       look away and she is nearer; look at her and she is stone. */
    Rigs.register('villa_angel', function (spec, ctx) {
      var path = spec.path || [spec.p, spec.p], st = { u: 0, hold: 0 };
      var LOOK = { skin: '#c8c4bc', shirt: '#c8c4bc', pants: '#c8c4bc', shoes: '#c8c4bc', hands: '#c8c4bc',
                   hair: '#b8b4ac', eyes: '#b8b4ac', mouth: '#b8b4ac' };
      function seen(ctx2, q) {
        var v = viewer(ctx2);
        if (!v || !v.eye || !v.dir) return true;
        var dx = q[0] - v.eye[0], dy = q[1] + 3 - v.eye[1], dz = q[2] - v.eye[2];
        var d = Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (d > 120) return false;
        return (dx * v.dir[0] + dy * v.dir[1] + dz * v.dir[2]) / Math.max(d, 0.01) > 0.45;
      }
      return {
        radius: 140,
        at: spec.p,
        update: function (dt) {
          var q = along(path, st.u);
          if (!seen(ctx, q)) {
            st.u = Math.min(1, st.u + dt * 0.03);
            if (st.u >= 1) { st.hold += dt; if (st.hold > 20) { st.u = 0; st.hold = 0; } }
          }
        },
        draw: function (pen, t) {
          var q = along(path, st.u);
          var f = frame([q[0], q[1], q[2]], q[3] + Math.PI, 1.15);
          var h = statue(pen, f, LOOK, { la: 2.5, ra: 2.5, lx: -0.5, rx: -0.5, nod: 0.5 });
          pen.part(f, 'box', [0, 1.4, 0], [2.4, 2.8, 1.6], '#c8c4bc');
          pen.part(child(f, [-0.8, 4.4, -0.6], 0.3, -0.5, 0.4), 'box', [0, 0.6, -1.6], [0.3, 3.6, 3.0], '#d0ccc4');
          pen.part(child(f, [0.8, 4.4, -0.6], 0.3, 0.5, -0.4), 'box', [0, 0.6, -1.6], [0.3, 3.6, 3.0], '#d0ccc4');
          pen.part(Z0, 'box', [q[0], q[1] + 0.2, q[2]], [2.6, 0.4, 2.6], '#a8a49c');
        }
      };
    });

    /* The fountain: jets arching off the upper tier into the basin, a spout
       on top, rings spreading where they fall. */
    Rigs.register('villa_fountain', function (spec, ctx) {
      var p = spec.p, basin = spec.basin, burbled = -99;
      return {
        radius: 70,
        draw: function (pen, t) {
          var n = pen.near ? 10 : 4;
          for (var j = 0; j < 8; j++) {
            var a = j * TAU / 8;
            for (var k = 0; k < n; k++) {
              var u = ((t * 0.9 + k / n + j * 0.13) % 1);
              var r = 1.8 + u * 1.6;
              var y = p[1] + 0.3 + 2.2 * u - 3.6 * u * u * 1.4;
              if (y < basin) continue;
              pen.part(Z0, 'sph', [p[0] + Math.cos(a) * r, y, p[2] + Math.sin(a) * r], [0.22, 0.32, 0.22], '#cfe8ff', { a: 0.7, m: 'glass' });
            }
          }
          for (var s = 0; s < (pen.near ? 8 : 3); s++) {
            var v = ((t * 1.2 + s / 8) % 1);
            pen.part(Z0, 'sph', [p[0] + Math.sin(s * 2.3) * 0.2 * v, p[1] + 0.4 + 2.8 * Math.sin(v * Math.PI), p[2] + Math.cos(s * 1.7) * 0.2 * v],
                     [0.3, 0.4, 0.3], '#e8f6ff', { a: 0.75, m: 'glass' });
          }
          if (pen.near) {
            for (var q = 0; q < 6; q++) {
              var ag = (t * 0.7 + q / 6) % 1, aa = q * 1.05;
              pen.part(Z0, 'cyl', [p[0] + Math.cos(aa) * 3.2, basin + 0.02, p[2] + Math.sin(aa) * 3.2], [0.3 + ag * 1.6, 0.02, 0.3 + ag * 1.6],
                       '#e8f6ff', { a: 0.5 * (1 - ag) });
            }
          }
          if (ctx.sound && t - burbled > 3.0 && viewerNear(ctx, p, 22)) { burbled = t; ctx.sound('wd_villa_fountain', p, 0.4); }
        }
      };
    });

    /* The bell in the belvedere, swinging and tolling the statues' hour. */
    Rigs.register('villa_bell', function (spec, ctx) {
      var p = spec.p, sw = { a: 0, v: 0 };
      return {
        radius: 120,
        update: function (dt) {
          var drive = tolling(ctx) ? 1 : 0;
          sw.v += (-sw.a * 6 - sw.v * (drive ? 0.2 : 1.4)) * dt + drive * Math.cos(sw.a * 2) * dt * 3.5 * Math.sign(sw.v || 1);
          sw.a += sw.v * dt;
          sw.a = Math.max(-1.1, Math.min(1.1, sw.a));
        },
        draw: function (pen, t) {
          var f = frame(p, 0, 1);
          pen.part(f, 'box', [0, 0, 0], [5.0, 0.6, 0.6], '#5a3a24');
          var b = child(f, [0, -0.2, 0], sw.a, 0, 0);
          pen.part(b, 'cyl', [0, -0.6, 0], [1.2, 0.8, 1.2], '#8a6a2a', { m: 'metal' });
          pen.part(b, 'cone', [0, -2.0, 0], [3.0, 2.6, 3.0], '#a8782a', { m: 'metal' });
          pen.part(b, 'cyl', [0, -3.3, 0], [3.4, 0.5, 3.4], '#a8782a', { m: 'metal' });
          pen.part(child(b, [0, -1.2, 0], -sw.a * 0.6, 0, 0), 'sph', [0, -1.8, 0], [0.6, 0.6, 0.6], '#5a4a2a', { m: 'metal' });
        }
      };
    });

    /* Lanterns on posts round the gardens: lit, but out the moment the bell
       begins the statues' hour. */
    Rigs.register('villa_lanterns', function (spec, ctx) {
      var pts = spec.pts || [];
      return {
        radius: 200,
        at: spec.p,
        draw: function (pen, t) {
          var out = statuesOn(ctx);
          pts.forEach(function (q, i) {
            if (pen.away(q) > 160) return;
            pen.part(Z0, 'box', [q[0], q[1] + 2.0, q[2]], [0.3, 4.0, 0.3], '#2a2a30', { m: 'metal' });
            pen.part(Z0, 'box', [q[0], q[1] + 4.4, q[2]], [1.0, 1.0, 1.0], out ? '#3a3a40' : '#ffe2a8', { m: out ? '' : 'neon' });
            pen.part(Z0, 'cone', [q[0], q[1] + 5.2, q[2]], [1.3, 0.6, 1.3], '#2a2a30', { m: 'metal' });
            if (!out && pen.near) {
              pen.part(Z0, 'sph', [q[0], q[1] + 4.4, q[2]], [3.0, 3.0, 3.0], '#ffd88a', { m: 'neon', a: 0.12 + 0.03 * Math.sin(t * 5 + i) });
            }
          });
        }
      };
    });

    /* The paddle steamer working up the lake and back: white, a red funnel
       with its smoke, the wheels churning, lit along its saloon. */
    Rigs.register('villa_steamer', function (spec, ctx) {
      var S = spec.span || 260, hooted = -99;
      return {
        radius: S + 200,
        at: spec.p,
        draw: function (pen, t) {
          var ph = t * 0.018, x = spec.p[0] + Math.sin(ph) * S / 2, dir = Math.cos(ph) >= 0 ? 1 : -1;
          var at = [x, spec.p[1], spec.p[2]];
          if (pen.away(at) > 900) return;
          var f = frame(at, dir > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
          pen.part(f, 'box', [0, 1.0, 0], [6.4, 3.2, 30.0], '#f2efe8');
          pen.part(f, 'box', [0, -0.4, 0], [6.6, 0.6, 30.4], '#1a1a1e');
          pen.part(f, 'box', [0, 3.6, -2.0], [5.0, 2.2, 18.0], '#e8e4dc');
          for (var w = 0; w < 7; w++) pen.part(f, 'box', [2.52, 3.6, -9.0 + w * 2.6], [0.06, 1.0, 1.4], '#ffe2a8', { m: 'neon' });
          for (var v = 0; v < 7; v++) pen.part(f, 'box', [-2.52, 3.6, -9.0 + v * 2.6], [0.06, 1.0, 1.4], '#ffe2a8', { m: 'neon' });
          pen.part(f, 'cyl', [0, 7.0, 2.0], [1.6, 4.6, 1.6], '#b02838');
          pen.part(f, 'cyl', [0, 9.6, 2.0], [1.7, 0.8, 1.7], '#1a1a1e');
          for (var sd = -1; sd <= 1; sd += 2) {
            pen.part(f, 'cyl', [sd * 3.6, 1.6, 2.0], [5.0, 1.2, 5.0], '#e8e4dc', { rz: Math.PI / 2 });
            var wheel = child(f, [sd * 3.6, 1.2, 2.0], t * 2.0 * dir, 0, Math.PI / 2);
            for (var k = 0; k < 4; k++) pen.part(child(wheel, [0, 0, 0], 0, k * Math.PI / 4, 0), 'box', [0, 0, 0], [0.3, 1.3, 4.4], '#8a2a2a');
          }
          for (var s = 0; s < 5; s++) {
            var ag = (t * 0.3 + s / 5) % 1;
            pen.part(f, 'sph', [0, 10.4 + ag * 7, 2.0 - dir * ag * 6], [1.6 + ag * 3, 1.2 + ag * 2, 1.6 + ag * 3], '#8a8a90', { a: 0.4 * (1 - ag) });
          }
          if (ctx.sound && t - hooted > 40 && viewerNear(ctx, at, 260)) { hooted = t; ctx.sound('wd_villa_steamer', at, 0.8); }
        }
      };
    });

    /* Sailing boats tacking about the lake in the evening breeze. */
    Rigs.register('villa_sailboats', function (spec) {
      var n = spec.n || 4, S = spec.span || 200;
      return {
        radius: S + 200,
        at: spec.p,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var ph = t * (0.012 + i * 0.003) + i * 1.7;
            var x = spec.p[0] + Math.sin(ph) * S / 2, z = spec.p[2] + (hash(i * 3) - 0.5) * 60 + Math.cos(ph * 1.3) * 10;
            var dir = Math.cos(ph) >= 0 ? 1 : -1;
            var f = frame([x, spec.p[1], z], dir > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
            var heel = 0.15 + 0.05 * Math.sin(t * 0.7 + i);
            var hull = child(f, [0, 0, 0], 0, 0, heel * dir);
            pen.part(hull, 'box', [0, 0.4, 0], [2.4, 1.2, 8.0], i % 2 ? '#f2efe8' : '#3a5a8a');
            pen.part(hull, 'box', [0, 5.5, 0.4], [0.2, 9.0, 0.2], '#6a4a2a');
            pen.part(hull, 'box', [0.15, 5.2, -1.2], [0.06, 7.6, 3.6], '#f8f4ea');
            pen.part(hull, 'box', [0.15, 3.6, 2.2], [0.06, 4.4, 2.6], '#f8f4ea');
          }
        }
      };
    });

    /* Swans gliding round the shallows. */
    Rigs.register('villa_swans', function (spec) {
      var n = spec.n || 3, R = spec.r || 10;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = t * 0.08 + i * TAU / n;
            var x = spec.p[0] + Math.cos(a) * R, z = spec.p[2] + Math.sin(a) * R * 0.6;
            var f = frame([x, spec.p[1] + Math.sin(t * 1.3 + i) * 0.05, z], a + Math.PI, 1);
            pen.part(f, 'sph', [0, 0.5, 0], [1.6, 1.0, 2.6], '#f8f8f4');
            pen.part(f, 'box', [0, 1.4, 1.0], [0.35, 1.8, 0.35], '#f8f8f4', { rx: -0.2 });
            pen.part(f, 'box', [0, 2.3, 1.35], [0.4, 0.4, 0.7], '#f8f8f4');
            pen.part(f, 'box', [0, 2.25, 1.8], [0.2, 0.2, 0.4], '#e87a2a');
          }
        }
      };
    });

    /* The runabout tied up at the jetty, rocking. */
    Rigs.register('villa_motorboat', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var p = spec.p, rock = Math.sin(t * 1.1) * 0.05;
          var f = child(frame([p[0], p[1] + Math.sin(t * 0.8) * 0.12, p[2]], 0, 1), [0, 0, 0], rock, 0, rock * 0.5);
          pen.part(f, 'box', [0, 0.3, 0], [3.2, 1.6, 12.0], '#8a4a22');
          pen.part(f, 'box', [0, 1.15, 0], [3.0, 0.1, 11.6], '#c8a070');
          pen.part(f, 'box', [0, 0.2, 6.6], [2.0, 1.2, 1.6], '#8a4a22', { rx: 0.4 });
          pen.part(f, 'box', [0, 1.9, 2.0], [2.8, 1.2, 0.1], '#cfe8ff', { m: 'glass', a: 0.5 });
          pen.part(f, 'box', [0, 1.5, -1.0], [2.6, 0.6, 2.0], '#f2efe8');
          pen.part(f, 'box', [0, 2.2, -5.6], [0.1, 1.4, 0.1], '#d8d8d8');
          pen.part(f, 'box', [0, 2.7, -6.1 - Math.sin(t * 4) * 0.1], [0.04, 0.6, 1.0], '#2a5a9a');
        }
      };
    });

    /* A fisherman rowing slowly round, his line out. */
    Rigs.register('villa_rowboat', function (spec) {
      // the fisherman in his straw hat on the thwart, facing the stern as
      // a rower does, pulling on both oars (they pivot in their rowlocks,
      // the blades dipping on the pull)
      var LOOK = { hat: 'sunhat', hatColour: '#d8c898', band: '#3a3a4a', kit: [{ k: 'neckerchief', c: '#2a5a9a' }] };
      return {
        radius: 120,
        at: spec.p,
        draw: function (pen, t) {
          var a = t * 0.04, x = spec.p[0] + Math.cos(a) * 14, z = spec.p[2] + Math.sin(a) * 9;
          var head = Math.atan2(-Math.sin(a) * 14, Math.cos(a) * 9);
          var f = frame([x, spec.p[1] + Math.sin(t * 1.2) * 0.08, z], head, 1);
          pen.part(f, 'box', [0, 0.3, 0], [2.6, 1.0, 7.0], '#6a4a2a');
          pen.part(f, 'box', [0, 0.32, 0.7], [2.4, 0.16, 0.9], '#8a6a4a');
          var stroke = Math.sin(t * 2.2), pull = Math.cos(t * 2.2);
          var fr = person(pen, child(f, [0, -0.2, 0.7], 0, Math.PI, 0), mix(LOOK, { t: t, sit: 'chair', seat: 0.6,
            lean: -stroke * 0.25, nod: 0.05,
            aimL: [0.55, 0.25 + pull * 0.1, 1.1 + stroke * 0.4], aimR: [-0.55, 0.25 + pull * 0.1, 1.1 + stroke * 0.4] }));
          for (var sd = -1; sd <= 1; sd += 2) {
            // each oar from the hand out to its blade in the water (in on the
            // pull, lifted clear on the way back), over its rowlock
            var hand = fr ? fr.hand[sd > 0 ? 'r' : 'l'].p : Rigs.point(f, [sd * 0.5, 1.4, -0.4]);
            var blade = Rigs.point(f, [sd * 4.4, pull > 0 ? -0.1 : 0.35, -0.4 - stroke * 1.6]);
            pen.rod(hand, blade, 0.14, '#8a6a4a');
            pen.part(frame(blade, head, 1), 'box', [0, 0, 0], [0.9, 0.08, 0.45], '#8a6a4a', { rz: sd * 0.25 });
            pen.part(f, 'cyl', [sd * 1.3, 0.95, -0.4], [0.12, 0.3, 0.12], '#3a3a40', { m: 'metal' });
          }
        }
      };
    });

    /* A seaplane: it comes in low over the lake, lands, taxis, and is off
       again. */
    Rigs.register('villa_seaplane', function (spec, ctx) {
      var S = spec.span || 300, buzzed = -99;
      return {
        radius: S + 200,
        at: spec.p,
        draw: function (pen, t) {
          var c = t % 130, x, y, pitch = 0, z = spec.p[2];
          var water = spec.p[1] + 0.8;
          if (c < 22) { var u = c / 22; x = -S + u * S; y = water + (1 - u) * (1 - u) * 60; pitch = -0.08 * (1 - u); }
          else if (c < 62) { x = (c - 22) * 1.5; y = water; }
          else if (c < 84) { var v = (c - 62) / 22; x = 60 + v * S; y = water + v * v * 70; pitch = 0.12 * v; }
          else return;
          var at = [spec.p[0] + x, y, z];
          var f = child(frame(at, Math.PI / 2, 1.2), [0, 0, 0], -pitch, 0, 0);
          pen.part(f, 'box', [0, 2.0, 0], [1.6, 1.6, 9.0], '#c8c0a0');
          pen.part(f, 'box', [0, 3.4, 0.8], [14.0, 0.2, 2.2], '#d8c8a0');
          pen.part(f, 'box', [0, 1.0, 0.8], [12.0, 0.2, 2.0], '#d8c8a0');
          for (var sd = -1; sd <= 1; sd += 2) {
            pen.part(f, 'box', [sd * 2.0, -0.4, 0.4], [0.8, 0.6, 6.0], '#e8e4dc');
            pen.part(f, 'box', [sd * 2.0, 0.3, 0.4], [0.12, 1.2, 0.12], '#5a4a3a');
            pen.part(f, 'box', [sd * 4.6, 2.2, 0.8], [0.12, 2.4, 0.12], '#5a4a3a');
          }
          pen.part(f, 'box', [0, 3.0, -4.4], [0.2, 2.0, 1.4], '#b02838');
          pen.part(f, 'box', [0, 2.0, -4.4], [4.0, 0.1, 1.2], '#d8c8a0');
          pen.part(f, 'cyl', [0, 2.0, 4.7], [3.0, 0.05, 3.0], '#d8d8e0', { rx: Math.PI / 2, a: 0.2 });
          if (ctx.sound && t - buzzed > 25 && viewerNear(ctx, at, 200)) { buzzed = t; ctx.sound('wd_villa_seaplane', at, 0.8); }
        }
      };
    });

    /* The sculptor at his block: a figure coming out of the marble, chips
       flying at every blow of the mallet. */
    Rigs.register('villa_sculptor', function (spec, ctx) {
      var block = spec.block, tapped = -99;
      // the sculptor in his beret and smock-apron: the chisel held to the
      // marble in his left hand, the mallet coming down on it in his right
      var LOOK = { hat: 'beret', hatColour: '#2a2a30', kit: [{ k: 'apron', c: '#e8e4dc' }] };
      return {
        radius: 40,
        draw: function (pen, t) {
          var blow = Math.max(0, Math.sin(t * 5));
          var f = frame(spec.p, spec.yaw || 0, 1);
          var lf = [0.25, 1.75, 1.5], rf = [-0.1, 2.15 + (1 - blow) * 0.7, 1.15 - (1 - blow) * 0.2];
          person(pen, f, mix(LOOK, { t: t, lean: 0.1, nod: 0.05, twist: 0.1, aimL: lf, holdL: PROPS.chisel, tipL: -0.4,
                                     aimR: rf, hold: PROPS.mallet, tip: 1.2 - blow * 0.6 }));
          // the half-made figure rising out of the block
          var bf = frame(block, Math.PI, 1);
          pen.part(bf, 'box', [0, 1.6, 0], [1.9, 1.8, 1.0], MARBLE);
          pen.part(bf, 'box', [0, 3.0, 0], [1.2, 1.1, 1.1], MARBLE);
          pen.part(bf, 'box', [-1.2, 1.4, 0], [0.7, 1.6, 0.8], '#e8e4dc', { rz: 0.4 });
          if (pen.near) {
            for (var c = 0; c < 4; c++) {
              var ag = ((t * 5 / TAU) + c / 4) % 1;
              pen.part(Z0, 'box', [block[0] + Math.sin(c * 2.3) * ag * 2, block[1] + 2.4 + ag * 1.5 - ag * ag * 3, block[2] + 1.6 + ag * 1.2],
                       [0.15, 0.15, 0.15], MARBLE, { a: 1 - ag });
            }
          }
          if (ctx.sound && t - tapped > 1.2 && viewerNear(ctx, block, 24)) { tapped = t; ctx.sound('wd_villa_chisel', block, 0.5); }
        }
      };
    });

    /* The pianist at the grand piano in the music room. */
    Rigs.register('villa_pianist', function (spec, ctx) {
      var played = -99, LOOK = { wear: [WEAR.bowtie('#1a1a1e'), WEAR.waistcoat('#1a1a1e')] };
      return {
        radius: 40,
        draw: function (pen, t) {
          // on the bench (its top 1.8 up) at the keys (3.4 up), playing --
          // and in the statues' hour, hands still on them
          var f = frame(spec.p, spec.yaw || 0, 1);
          var still = statuesOn(ctx), tt = still ? 0 : t;
          person(pen, f, mix(LOOK, { t: t, sit: 'chair', seat: 1.8, lean: 0.1, nod: 0.22 + Math.sin(tt * 1.1) * 0.08,
            sway: Math.sin(tt * 0.8) * 0.05,
            aimL: grip(1, 0.45 + Math.sin(tt * 1.3) * 0.3, 1.2 + (still ? 0 : Math.max(0, Math.sin(t * 7)) * 0.12), 0.1),
            aimR: grip(-1, -0.45 + Math.sin(tt * 0.9) * 0.3, 1.2 + (still ? 0 : Math.max(0, Math.cos(t * 9)) * 0.12), 0.1) }));
          if (!statuesOn(ctx) && ctx.sound && t - played > 5.6 && viewerNear(ctx, spec.p, 40)) {
            played = t; ctx.sound('wd_villa_piano', spec.p, 0.6);
          }
        }
      };
    });

    /* The dinner party out on the terrace: six at the table, talking,
       raising their glasses -- and in the statues' hour, frozen. */
    Rigs.register('villa_dinner', function (spec, ctx) {
      var p = spec.p, clinked = -99;
      var seats = [[-3.0, -5.4, 1], [-3.0, -1.8, 1], [-3.0, 1.8, 1], [3.0, -1.8, -1], [3.0, 1.8, -1], [3.0, 5.4, -1]];
      // black tie: the gents' bow ties, the ladies' pearls and the flowers
      // in their hair
      function bloom(c) {
        return function (pen, f) {
          pen.part(f, 'rbox', [0, -0.3, 0], [1.56, 0.12, 1.5], '#1a1a1e');
          pen.part(f, 'sph', [0.6, -0.22, 0.42], [0.46, 0.4, 0.3], c);
        };
      }
      var GENT = { wear: [WEAR.bowtie('#1a1a1e')] };
      var looks = [GENT, { hat: bloom('#e83a5a'), wear: [WEAR.pearls] }, GENT, { hat: bloom('#f2f0ea'), wear: [WEAR.pearls] },
                   GENT, { hat: bloom('#e8b83a'), wear: [WEAR.pearls] }];
      return {
        radius: 50,
        draw: function (pen, t) {
          var still = statuesOn(ctx);
          seats.forEach(function (s, i) {
            // on the stools (1.8 up) along the table, a glass each, talking
            // across it and now and then a toast -- all still as stone in
            // the statues' hour
            var f = frame([p[0] + s[0], p[1], p[2] + s[1]], s[2] > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
            var tt = still ? 3.3 : t;
            var toast = !still && ((t + i * 3) % 14) < 1.6;
            var sp = pose('sip', tt, i, -1), tk = pose('talk', tt, i, 1);
            var o = mix(looks[i], { t: t, sit: 'chair', seat: 1.8, hold: PROPS.coupe, nod: (sp.nod || 0) + (tk.nod || 0),
                                    turn: Math.sin(tt * 0.5 + i) * 0.45, tilt: tk.tilt });
            if (toast) { o.aimR = [-0.9, 3.1, 1.2]; o.tip = 0; } else { o.aimR = sp.aimR; o.tip = sp.tip; }
            o.la = tk.la; o.lx = tk.lx;
            person(pen, f, o);
          });
          if (!still && ctx.sound && t - clinked > 9 && viewerNear(ctx, p, 30)) { clinked = t; ctx.sound('wd_villa_clink', p, 0.4); }
        }
      };
    });

    /* Fireflies in the dusk, blinking. */
    Rigs.register('villa_fireflies', function (spec) {
      var n = spec.n || 30, rx = spec.rx || 40, rz = spec.rz || 10, seed = spec.seed || 0;
      return {
        radius: Math.max(rx, rz) + 60,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var x = spec.p[0] + (hash(seed + i * 3) - 0.5) * 2 * rx + Math.sin(t * 0.3 + i) * 2;
            var z = spec.p[2] + (hash(seed + i * 7) - 0.5) * 2 * rz + Math.cos(t * 0.25 + i * 1.3) * 2;
            var y = spec.p[1] + Math.sin(t * 0.5 + i * 2.1) * 1.5;
            var at = [x, y, z];
            if (pen.away(at) > 70) continue;
            var blink = Math.max(0, Math.sin(t * 2.2 + i * 1.9));
            if (blink < 0.2) continue;
            pen.part(Z0, 'box', at, [0.2, 0.2, 0.2], '#d8ff6a', { m: 'neon', a: blink });
          }
        }
      };
    });

    /* The house flag on the roof, waving. */
    Rigs.register('villa_flag', function (spec) {
      return {
        radius: 80,
        draw: function (pen, t) {
          for (var k = 0; k < 6; k++) {
            var wave = Math.sin(t * 3 - k * 0.8) * 0.25 * (k + 1) / 6;
            pen.part(Z0, 'box', [spec.p[0] + 0.4 + k * 0.8, spec.p[1] - 1.0, spec.p[2] + wave], [0.8, 2.0, 0.08], k % 2 ? GOLD : '#1e3a7a');
          }
        }
      };
    });

    /* A peacock about the terrace; now and then the tail goes up. */
    Rigs.register('villa_peacock', function (spec, ctx) {
      var path = spec.path || [spec.p, spec.p], cried = -99;
      return {
        radius: 50,
        at: spec.p,
        draw: function (pen, t) {
          var cyc = t % 24, show = cyc > 16 && cyc < 22;
          var s = (t * 0.02) % 2, u = s < 1 ? s : 2 - s;
          var q = along(path, u);
          var f = frame([q[0], q[1], q[2]], q[3] + (s >= 1 ? Math.PI : 0), 1);
          pen.part(f, 'box', [0, 1.6, 0], [0.9, 1.0, 1.6], '#1e4a8a');
          pen.part(f, 'box', [0, 2.8, 0.7], [0.4, 1.6, 0.4], '#1e5aaa');
          pen.part(f, 'box', [0, 3.6, 0.85], [0.45, 0.45, 0.6], '#1e5aaa');
          pen.part(f, 'box', [0, 4.1, 0.8], [0.08, 0.5, 0.08], '#1e8a6a');
          pen.part(f, 'box', [0.2, 0.6, 0], [0.12, 1.2, 0.12], '#8a7a5a');
          pen.part(f, 'box', [-0.2, 0.6, 0], [0.12, 1.2, 0.12], '#8a7a5a');
          if (show) {
            for (var k = 0; k < 11; k++) {
              var a = (k - 5) * 0.28;
              var fe = child(f, [0, 1.8, -0.6], -0.4, a, 0);
              pen.part(fe, 'box', [0, 2.2, -0.2], [0.5, 4.4, 0.08], '#1e7a5a');
              pen.part(fe, 'box', [0, 3.9, -0.25], [0.5, 0.5, 0.06], '#3a5aaa');
            }
            if (ctx.sound && t - cried > 20 && viewerNear(ctx, q, 40)) { cried = t; ctx.sound('wd_villa_peacock', q, 0.6); }
          } else {
            pen.part(f, 'box', [0, 1.3, -1.8], [0.6, 0.3, 2.8], '#1e7a5a', { rx: 0.15 });
          }
        }
      };
    });

    /* The tower clock's works: wheels turning, the pendulum swinging. */
    Rigs.register('villa_clockwork', function (spec, ctx) {
      var ticked = -99;
      return {
        radius: 30,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          [[-1.0, 0.8, 1.6, 0.6], [0.6, 1.4, 1.1, -0.9], [0.9, -0.6, 0.8, 1.6], [-0.6, -1.2, 1.2, -0.4]].forEach(function (g) {
            var w = child(f, [g[0], g[1], 1.36], Math.PI / 2, 0, 0);
            pen.part(child(w, [0, 0, 0], 0, t * g[3], 0), 'cyl', [0, 0, 0], [g[2] * 2, 0.2, g[2] * 2], '#c89a3a', { m: 'metal' });
            pen.part(child(w, [0, 0.12, 0], 0, t * g[3], 0), 'box', [0, 0, 0], [g[2] * 1.8, 0.1, 0.2], '#8a6a2a');
          });
          pen.part(child(f, [0, -2.6, 1.5], 0, 0, Math.sin(t * 3.1) * 0.25), 'box', [0, -1.2, 0], [0.12, 2.4, 0.12], '#c89a3a', { m: 'metal' });
          pen.part(child(f, [0, -2.6, 1.5], 0, 0, Math.sin(t * 3.1) * 0.25), 'cyl', [0, -2.5, 0], [0.9, 0.9, 0.15], '#c89a3a', { m: 'metal', rx: Math.PI / 2 });
          if (ctx.sound && t - ticked > 1.0 && viewerNear(ctx, spec.p, 14)) { ticked = t; ctx.sound('wd_villa_tick', spec.p, 0.4); }
        }
      };
    });

    /* Drips off the grotto's stalactites into its pool, rings spreading. */
    Rigs.register('villa_grottodrips', function (spec, ctx) {
      var dripped = -99;
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 4; i++) {
            var x = spec.p[0] - 4 + i * 2.6, z = spec.p[2] + Math.sin(i * 1.3) * 1.2;
            var u = (t * 0.6 + i * 0.27) % 1;
            pen.part(Z0, 'box', [x, spec.p[1] + 5.4 - u * u * 5.4, z], [0.12, 0.3, 0.12], '#cfe8ff', { a: 0.8 });
            var ag = (t * 0.6 + i * 0.27 + 0.5) % 1;
            pen.part(Z0, 'cyl', [x, spec.p[1] + 0.02, z], [0.2 + ag * 1.4, 0.02, 0.2 + ag * 1.4], '#e8f6ff', { a: 0.6 * (1 - ag) });
          }
          if (ctx.sound && t - dripped > 2.2 && viewerNear(ctx, spec.p, 16)) { dripped = t; ctx.sound('wd_villa_drip', spec.p, 0.4); }
        }
      };
    });
  }

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('wd_villa_piano', function (vol) {
      // a nocturne's opening: a rising arpeggio under a slow melody
      var left = [131, 196, 262, 330, 196, 262, 147, 220, 294, 349, 220, 294];
      left.forEach(function (f, i) {
        this.later(i * 230, function () { this.tone({ type: 'triangle', freq: f, dur: 0.6, gain: 0.03 * vol }); });
      }, this);
      [[0, 659], [920, 587], [1380, 523], [1840, 587], [2300, 698]].forEach(function (m) {
        this.later(m[0], function () { this.tone({ type: 'sine', freq: m[1], dur: 0.9, gain: 0.045 * vol }); });
      }, this);
    });
    GA.register('wd_villa_chisel', function (vol) {
      [0, 140].forEach(function (d, i) {
        this.later(d, function () {
          this.tone({ type: 'square', freq: i ? 1900 : 2400, dur: 0.04, gain: 0.04 * vol });
          this.noise({ filter: 'highpass', freq: 3000, dur: 0.05, gain: 0.06 * vol });
        });
      }, this);
    });
    GA.register('wd_villa_fountain', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1800, freqEnd: 1400, dur: 2.8, gain: 0.05 * vol });
    });
    GA.register('wd_villa_steamer', function (vol) {
      this.tone({ type: 'sawtooth', freq: 147, dur: 1.6, gain: 0.05 * vol });
      this.tone({ type: 'sawtooth', freq: 185, dur: 1.6, gain: 0.04 * vol });
    });
    GA.register('wd_villa_seaplane', function (vol) {
      this.tone({ type: 'sawtooth', freq: 95, freqEnd: 130, dur: 3.0, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 400, dur: 2.8, gain: 0.05 * vol });
    });
    GA.register('wd_villa_clink', function (vol) {
      [2900, 3300, 3100].forEach(function (f, i) {
        this.later(i * 70, function () { this.tone({ type: 'sine', freq: f, dur: 0.3, gain: 0.03 * vol }); });
      }, this);
    });
    GA.register('wd_villa_peacock', function (vol) {
      // may-AWE
      this.tone({ type: 'sawtooth', freq: 700, freqEnd: 1100, dur: 0.25, gain: 0.04 * vol });
      this.later(260, function () { this.tone({ type: 'sawtooth', freq: 1200, freqEnd: 800, dur: 0.5, gain: 0.04 * vol }); });
    });
    GA.register('wd_villa_tick', function (vol) {
      this.tone({ type: 'square', freq: 1500, dur: 0.02, gain: 0.03 * vol });
      this.later(500, function () { this.tone({ type: 'square', freq: 1200, dur: 0.02, gain: 0.03 * vol }); });
    });
    GA.register('wd_villa_drip', function (vol) {
      this.tone({ type: 'sine', freq: 900, freqEnd: 1600, dur: 0.08, gain: 0.04 * vol });
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, seg = K.seg, lerp = K.lerp, outCubic = K.outCubic, outBack = K.outBack;
    var dot = K.dot, additive = K.additive, roundRect = K.roundRect, fitSize = K.fitSize;
    var between = K.between, rgba = K.rgba, wobble = K.wobble;
    var SERIF = 'Georgia, "Times New Roman", serif';

    function villa(ctx, t, swing) {
      // the hill, the terraces, the villa and its tower, the cypresses
      ctx.fillStyle = '#2a3a2a';
      ctx.beginPath(); ctx.moveTo(300, 660); ctx.lineTo(420, 420); ctx.lineTo(700, 330); ctx.lineTo(1100, 340);
      ctx.lineTo(1320, 450); ctx.lineTo(1420, 660); ctx.fill();
      ctx.fillStyle = '#b8a888'; ctx.fillRect(400, 600, 900, 30); ctx.fillRect(460, 540, 780, 26);
      ctx.fillStyle = '#e8b888'; ctx.fillRect(560, 390, 560, 150);
      ctx.fillStyle = '#c89870'; ctx.fillRect(560, 380, 560, 14);
      ctx.fillStyle = '#e8b888'; ctx.fillRect(790, 270, 100, 112);
      ctx.fillStyle = '#b8583a'; ctx.beginPath(); ctx.moveTo(780, 272); ctx.lineTo(840, 236); ctx.lineTo(900, 272); ctx.fill();
      ctx.fillStyle = '#1a1a2a'; ctx.fillRect(805, 282, 70, 46);
      // the bell, swinging
      ctx.save(); ctx.translate(840, 288); ctx.rotate(swing);
      ctx.fillStyle = '#a8782a'; ctx.beginPath(); ctx.moveTo(-16, 30); ctx.lineTo(-10, 4); ctx.lineTo(10, 4); ctx.lineTo(16, 30); ctx.fill();
      ctx.restore();
      for (var r = 0; r < 2; r++) {
        for (var w = 0; w < 9; w++) {
          ctx.fillStyle = rgba('#ffd890', 0.65 + 0.3 * Math.sin(t * 2 + w + r));
          ctx.fillRect(590 + w * 58, 412 + r * 62, 20, 32);
        }
      }
      ctx.fillStyle = '#f2efe8';
      for (var c = 0; c < 10; c++) ctx.fillRect(580 + c * 56, 500, 10, 40);
      ctx.fillStyle = '#1e3a24';
      [[440, 520], [480, 500], [1220, 500], [1260, 520], [690, 330], [990, 330]].forEach(function (p) {
        ctx.beginPath(); ctx.moveTo(p[0] - 14, p[1] + 80); ctx.quadraticCurveTo(p[0], p[1] - 40, p[0] + 14, p[1] + 80); ctx.fill();
      });
    }

    Intro.register('wd_villa', {
      name: 'Villa Luminosa',
      tagline: "A summer evening on Lake Como: dinner on the terrace, the sculptor's marble in every room -- and when the tower bell tolls the statues' hour, nobody moves. Nobody.",
      accent: '#ffe8a8',
      cues: [[0.3, 'wd_villa_fountain', 0.5], [1.4, 'wd_bell_toll', 0.9], [2.9, 'wd_marble', 0.6], [4.4, 'wd_sting', 0.5]],
      shakes: [[1.45, 0.3, 4]],
      tagY: 250, tagAt: 4.0,
      setup: function (r) {
        var d = { flies: [], hills: [] };
        for (var i = 0; i < 40; i++) d.flies.push([between(r, 300, 1400), between(r, 480, 700), between(r, 0, 6)]);
        for (var k = 0; k < 8; k++) d.hills.push([between(r, 0, VW), between(r, 120, 260), between(r, 160, 300)]);
        return d;
      },
      draw: function (ctx, t, d) {
        var g = ctx.createLinearGradient(0, 0, 0, VH * 0.6);
        g.addColorStop(0, '#1e2a5a'); g.addColorStop(0.6, '#c87a7a'); g.addColorStop(1, '#ffb87a');
        ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
        additive(ctx, function () { dot(ctx, '#ffd890', 1300, 480, 300, 0.35); });
        // the mountains across the lake, and their reflections
        d.hills.forEach(function (h) {
          ctx.fillStyle = '#4a4a6a';
          ctx.beginPath(); ctx.moveTo(h[0] - h[2], 520); ctx.lineTo(h[0], 520 - h[1]); ctx.lineTo(h[0] + h[2], 520); ctx.fill();
        });
        var lake = ctx.createLinearGradient(0, 520, 0, VH);
        lake.addColorStop(0, '#d89a8a'); lake.addColorStop(1, '#2a3a5a');
        ctx.fillStyle = lake; ctx.fillRect(0, 520, VW, VH - 520);
        ctx.strokeStyle = 'rgba(255,230,200,0.35)'; ctx.lineWidth = 2;
        for (var l = 0; l < 14; l++) {
          var y = 540 + l * 24, x = (l * 133 + t * 30) % VW;
          ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 80, y); ctx.stroke();
        }
        // the villa comes up out of the dusk; the camera drifts in on it
        var zoom = 1 + outCubic(seg(t, 0, 4.5)) * 0.25;
        ctx.save();
        ctx.translate(840, 480); ctx.scale(zoom, zoom); ctx.translate(-840, -480);
        var swing = (t > 1.3 ? Math.sin((t - 1.3) * 4) * 0.5 * Math.max(0, 1 - (t - 1.3) / 3) : 0);
        villa(ctx, t, swing);
        // the steamer crossing in front, lit
        var sx = lerp(-200, 1900, seg(t, 0, 6.5));
        ctx.fillStyle = '#f2efe8'; ctx.fillRect(sx, 700, 220, 28);
        ctx.fillStyle = '#b02838'; ctx.fillRect(sx + 120, 660, 18, 42);
        for (var w = 0; w < 8; w++) { ctx.fillStyle = '#ffe2a8'; ctx.fillRect(sx + 20 + w * 22, 708, 10, 8); }
        ctx.restore();
        // the toll: rings going out from the tower
        if (t > 1.4) {
          for (var k = 0; k < 3; k++) {
            var a = (t - 1.4 - k * 0.35);
            if (a < 0 || a > 1.6) continue;
            ctx.strokeStyle = rgba('#ffe8a8', 0.5 * (1 - a / 1.6)); ctx.lineWidth = 3;
            ctx.beginPath(); ctx.arc(840, 300, 30 + a * 260, 0, TAU); ctx.stroke();
          }
        }
        // fireflies over the lower garden
        d.flies.forEach(function (f) {
          var bl = Math.max(0, Math.sin(t * 2.4 + f[2]));
          ctx.fillStyle = rgba('#d8ff6a', bl);
          ctx.fillRect(f[0] + Math.sin(t + f[2]) * 6, f[1] + Math.cos(t * 0.7 + f[2]) * 4, 4, 4);
        });
      },
      title: function (ctx, t, d, run) {
        // the title on an engraved invitation, a gilt edge, a wax seal
        var at = 3.0, into = seg(t, at, at + 0.6);
        if (into <= 0) return;
        var k = outBack(into, 1.3);
        ctx.save();
        ctx.translate(800, 640 + (1 - k) * 420);
        ctx.rotate(-0.03 + wobble(t, at + 0.6, 0.03, 8, 3));
        ctx.globalAlpha = run.alpha;
        ctx.fillStyle = '#f8f2e4'; roundRect(ctx, -470, -120, 940, 240, 6); ctx.fill();
        ctx.strokeStyle = GOLD; ctx.lineWidth = 6; roundRect(ctx, -454, -104, 908, 208, 4); ctx.stroke();
        ctx.lineWidth = 2; roundRect(ctx, -440, -90, 880, 180, 3); ctx.stroke();
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.font = 'italic 20px ' + SERIF; ctx.fillStyle = '#6a5a4a';
        ctx.fillText('The Count and Countess Albrizzi request the pleasure of your company at', 0, -62);
        var name = (run.info.name || 'Villa Luminosa').toUpperCase();
        var size = fitSize(ctx, name, 'bold #px ' + SERIF, 76, 760, 0.06);
        ctx.font = 'bold ' + size + 'px ' + SERIF;
        ctx.fillStyle = 'rgba(0,0,0,0.15)'; ctx.fillText(name, 3, 7);
        ctx.fillStyle = '#3a2a1a'; ctx.fillText(name, 0, 4);
        ctx.font = 'italic 20px ' + SERIF; ctx.fillStyle = '#6a5a4a';
        ctx.fillText('Lake Como  ~  dinner on the terrace at eight  ~  1912', 0, 66);
        ctx.fillStyle = '#9a1a24'; ctx.beginPath(); ctx.arc(400, 80, 34, 0, TAU); ctx.fill();
        ctx.fillStyle = '#c83a3a'; ctx.font = 'bold 26px ' + SERIF; ctx.fillText('A', 400, 82);
        ctx.restore();
      }
    });
  }

  // ========================================================= the picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var KNIFE = { data: { parts: [
      { t: 'box', p: [0, 0, -0.1], s: [0.22, 0.28, 0.7], c: '#2a1a12' },
      { t: 'box', p: [0, 0, 0.32], s: [0.5, 0.16, 0.14], c: '#c8a040', m: 'metal' },
      { t: 'wedge', p: [0, 0.04, 1.02], s: [0.08, 0.36, 1.3], c: '#d8dce4', m: 'metal' }] } };
    var REVOLVER = { data: { parts: [
      { t: 'box', p: [0, 0.12, 0.62], s: [0.2, 0.2, 1.3], c: '#5a5e66', m: 'metal' },
      { t: 'cyl', p: [0, 0.14, 0.05], s: [0.46, 0.5, 0.46], c: '#6a6e76', m: 'metal', r: [Math.PI / 2, 0, 0] },
      { t: 'box', p: [0, -0.32, -0.2], s: [0.3, 0.8, 0.42], c: '#5a3a24', r: [-0.35, 0, 0] }] } };
    // a marble figure on a plinth, an arm up or out
    function statue(k, x, z, yaw, arm) {
      var M = '#f2efe8';
      k.box([x, 1.2, z], [3.0, 2.4, 3.0], M);
      k.box([x, 2.55, z], [3.4, 0.3, 3.4], '#d8d0c0');
      k.attach(x, 2.7, z, yaw, [
        { t: 'box', p: [-0.45, 1.3, 0], s: [0.86, 2.6, 0.92], c: M },
        { t: 'box', p: [0.45, 1.3, 0], s: [0.86, 2.6, 0.92], c: M },
        { t: 'box', p: [0, 3.6, 0], s: [1.9, 2.0, 0.96], c: M },
        { t: 'box', p: [0, 5.2, 0], s: [1.2, 1.2, 1.2], c: M },
        { t: 'box', p: [-1.33, 3.6, 0], s: [0.76, 1.9, 0.86], c: M },
        { t: 'box', p: [1.33, arm ? 5.4 : 3.6, arm ? 0 : 0], s: [0.76, 1.9, 0.86], c: M },
        { t: 'box', p: [0.3, 2.6, 0.1], s: [2.2, 1.4, 1.2], c: '#e8e4dc', r: [0, 0, 0.25] }]);
    }
    /* The terrace in the statues' hour: the lake and the mountains behind
       in the last of the light, marble figures on their plinths -- and one
       of them a guest standing stock still with a knife, a body at the foot
       of a plinth, the detective glowing as he moves in. */
    Thumbs.registerWorld('wd_villa', {
      sky: { top: '#1e2a5a', horizon: '#ffb87a', sun: [0.8, 0.18, 0.4], clouds: 0.3, tint: '#ffd8c0' },
      camera: [[25, 15, 25], [-3, 3.5, -5], 46],
      build: function (parts, k) {
        k.box([0, -0.5, 0], [60, 1, 50], '#d8c8a8', { dec: 'tiles', dw: 1 });
        k.box([0, -20, -90], [600, 1, 120], '#3a5a7a', { m: 'glass', a: 0.9 });
        for (var b = 0; b < 12; b++) {
          k.box([-26 + b * 4.6, 1.6, -18], [0.6, 3.2, 0.6], '#d8d0c0');
        }
        k.box([0, 3.3, -18], [56, 0.4, 1.0], '#d8d0c0');
        k.shape('cone', [-60, 10, -200], [180, 120, 120], '#4a4a6a');
        k.shape('cone', [40, 0, -220], [200, 140, 140], '#5a5a7a');
        k.shape('cone', [120, -10, -180], [140, 90, 110], '#4a4a6a');
        // the villa's corner and its tower behind on the left
        k.box([-26, 9, 14], [14, 18, 12], '#e8b888');
        k.box([-26, 22, 14], [7, 10, 7], '#e8b888');
        k.shape('cone', [-26, 28.4, 14], [9, 3, 9], '#b8583a');
        for (var w = 0; w < 3; w++) k.box([-19.1, 6 + w * 5, 10 + (w % 2) * 4], [0.1, 3, 2], '#ffd890', { m: 'neon' });
        statue(k, -12, -6, 0.6, true);
        statue(k, 6, -10, -0.3, false);
        statue(k, -2, 6, 2.6, true);
        // the murderer, a statue among statues, the knife held still
        k.box([-6, 1.2, -2], [3.0, 2.4, 3.0], '#f2efe8');
        k.player(-6, -2, 0.7, { y: 2.4, anim: 'idle', time: 0.0, holding: KNIFE, face: 'face_angry' });
        // the body at the foot of a plinth
        k.attach(3.6, 0.08, -4, 1.1, [
          { t: 'box', p: [0, 0.5, 0], s: [2.0, 1.0, 2.6], c: '#1a1a1e' },
          { t: 'box', p: [0, 0.58, 2.1], s: [1.2, 1.1, 1.2], c: '#f5cd30' },
          { t: 'box', p: [1.45, 0.4, 0.4], s: [0.9, 0.8, 2.4], c: '#1a1a1e' },
          { t: 'box', p: [-1.45, 0.4, 0.2], s: [0.9, 0.8, 2.4], c: '#1a1a1e' },
          { t: 'box', p: [0.55, 0.42, -2.55], s: [0.95, 0.85, 2.6], c: '#1a1a1e' },
          { t: 'box', p: [-0.55, 0.42, -2.55], s: [0.95, 0.85, 2.6], c: '#1a1a1e' },
          { t: 'cyl', p: [0.8, 0.03, 1.2], s: [2.4, 0.04, 1.8], c: '#6a0a12' }]);
        // the detective moving -- and glowing for it
        k.player(12, 6, -2.4, { anim: 'walk', time: 0.6, holding: REVOLVER,
                                wear: [{ t: 'sph', p: [0, 5.75, 0], s: [2.3, 1.1, 2.3], c: '#8a6a48' }] });
        k.shape('cyl', [12, 3.2, 6], [3.6, 6.4, 3.6], '#ffe8a8', { m: 'neon', a: 0.22 });
        k.shape('cyl', [12, 0.06, 6], [5.0, 0.05, 5.0], '#ffe8a8', { m: 'neon', a: 0.35 });
        // lemon trees in pots, a lantern gone dark
        [[14, -12], [-18, 2]].forEach(function (p) {
          k.shape('cyl', [p[0], 1.0, p[1]], [2.2, 2.0, 2.2], '#b8583a');
          k.shape('sph', [p[0], 4.0, p[1]], [3.0, 2.6, 3.0], '#3a7a3a');
          for (var l = 0; l < 5; l++) k.shape('sph', [p[0] + Math.cos(l * 1.3) * 1.2, 4.0 + Math.sin(l) * 0.8, p[1] + Math.sin(l * 1.3) * 1.2], [0.4, 0.4, 0.4], '#ffd83a');
        });
        k.box([8, 2.0, 12], [0.3, 4.0, 0.3], '#2a2a30');
        k.box([8, 4.4, 12], [1.0, 1.0, 1.0], '#3a3a40');
      }
    });
  }
})(window);
