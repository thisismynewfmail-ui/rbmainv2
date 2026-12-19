/* The Tomb of Amenkhet (app/game/maps/events/whodunit/tomb.py): its
   painted surfaces, its moving parts, its arrival and its picture.

   Rigs (all tomb_*): the generator chugging in the camp and the electric
   lamps it lights down in the tomb and on the poles (out when the curse
   stirs), the spoil cart running on its rails, the donkeys, the
   expedition's photographer and his flash, Anubis on his shrine (his eyes
   kindle in the curse, and he turns to watch you), the mummy in the annex
   that sits up while nobody looks, the guardians either side of the sealed
   doorway, scarabs on the burial chamber's floor, dust in the lamplight,
   the painted wall in the treasury that slides away, the flag on the dig
   house, the workmen at their sieves. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var GOLD = '#e8b83a', BLACK = '#1a1612', LAPIS = '#2a4a9a', OCHRE = '#c8783a', TURQ = '#3ab8a8';

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    function figureSide(ctx, x, y, s, skin, kilt, head) {
      // an Egyptian figure in profile: head, shoulders square on, kilt, legs striding
      ctx.fillStyle = skin; ctx.beginPath(); ctx.arc(x, y, 5 * s, 0, TAU); ctx.fill();
      ctx.fillStyle = head; ctx.fillRect(x - 6 * s, y - 6 * s, 9 * s, 7 * s);
      ctx.fillStyle = skin; ctx.fillRect(x - 6 * s, y + 5 * s, 12 * s, 12 * s);
      ctx.fillStyle = kilt; ctx.beginPath(); ctx.moveTo(x - 6 * s, y + 17 * s); ctx.lineTo(x + 8 * s, y + 17 * s); ctx.lineTo(x + 6 * s, y + 28 * s); ctx.lineTo(x - 6 * s, y + 28 * s); ctx.fill();
      ctx.fillStyle = skin; ctx.fillRect(x - 5 * s, y + 28 * s, 3 * s, 12 * s); ctx.fillRect(x + 3 * s, y + 28 * s, 3 * s, 12 * s);
    }
    function glyphs(ctx, x0, y0, w, h, seed) {
      ctx.fillStyle = '#1a1a1a';
      for (var i = 0; i < 12; i++) {
        var x = x0 + ((i * 37 + seed * 13) % w), y = y0 + ((i * 53 + seed * 7) % h);
        var k = (i + seed) % 5;
        if (k === 0) { ctx.beginPath(); ctx.arc(x, y, 3, 0, TAU); ctx.stroke(); }
        else if (k === 1) ctx.fillRect(x - 3, y - 1, 7, 2);
        else if (k === 2) { ctx.beginPath(); ctx.moveTo(x, y - 4); ctx.lineTo(x + 3, y + 3); ctx.lineTo(x - 3, y + 3); ctx.fill(); }
        else if (k === 3) { ctx.fillRect(x - 1, y - 4, 2, 8); ctx.fillRect(x - 3, y - 4, 6, 2); }
        else { ctx.beginPath(); ctx.ellipse(x, y, 4, 2, 0, 0, TAU); ctx.fill(); }
      }
    }
    paint('tomb_sand', function (ctx) {
      ctx.fillStyle = '#d0aa74'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 80; i++) {
        ctx.fillStyle = ['#c09a64', '#e0ba84', '#b88e5a'][i % 3];
        ctx.fillRect((i * 37) % 128, (i * 59 + (i >> 3) * 7) % 128, 2 + i % 3, 2);
      }
    });
    // a frieze of the king's names in their cartouches
    paint('tomb_frieze', function (ctx) {
      ctx.fillStyle = '#e8d0a0'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = LAPIS; ctx.fillRect(0, 0, 128, 14); ctx.fillRect(0, 114, 128, 14);
      ctx.fillStyle = GOLD; for (var i = 0; i < 16; i++) ctx.fillRect(i * 8 + 2, 4, 4, 6);
      ctx.strokeStyle = '#1a1a1a'; ctx.lineWidth = 2;
      for (var c = 0; c < 2; c++) {
        ctx.beginPath(); ctx.ellipse(32 + c * 64, 64, 22, 40, 0, 0, TAU); ctx.stroke();
        glyphs(ctx, 18 + c * 64, 34, 28, 60, c + 1);
      }
    });
    // the burial chamber's walls: the king before the gods, baboons, the barque
    paint('tomb_painted', function (ctx) {
      ctx.fillStyle = '#e8c060'; ctx.fillRect(0, 0, 128, 128);
      figureSide(ctx, 30, 30, 1.6, '#b8603a', '#f2ece0', LAPIS);
      figureSide(ctx, 80, 30, 1.6, '#3a6a3a', '#f2ece0', '#1a1a1a');
      ctx.fillStyle = '#1a1a1a'; ctx.beginPath(); ctx.moveTo(86, 28); ctx.lineTo(96, 20); ctx.lineTo(92, 32); ctx.fill();
      glyphs(ctx, 4, 6, 120, 14, 3);
      ctx.fillStyle = '#2a2a5a'; ctx.fillRect(0, 118, 128, 10);
    });
    paint('tomb_opening', function (ctx) {
      ctx.fillStyle = '#e8c060'; ctx.fillRect(0, 0, 128, 128);
      figureSide(ctx, 34, 34, 1.5, '#f2ece0', '#f2ece0', GOLD);
      figureSide(ctx, 84, 34, 1.5, '#b8603a', '#f2ece0', LAPIS);
      ctx.fillStyle = '#c8a040'; ctx.fillRect(60, 40, 6, 40);
      glyphs(ctx, 4, 4, 120, 18, 5);
      ctx.fillStyle = '#2a2a5a'; ctx.fillRect(0, 118, 128, 10);
    });
    paint('tomb_baboons', function (ctx) {
      ctx.fillStyle = '#e8c060'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 2; r++) for (var c = 0; c < 4; c++) {
        var x = 16 + c * 32, y = 34 + r * 54;
        ctx.fillStyle = '#7a6a5a'; ctx.beginPath(); ctx.ellipse(x, y + 8, 9, 12, 0, 0, TAU); ctx.fill();
        ctx.beginPath(); ctx.arc(x, y - 6, 6, 0, TAU); ctx.fill();
        ctx.fillStyle = '#c87a5a'; ctx.beginPath(); ctx.arc(x + 3, y - 5, 3, 0, TAU); ctx.fill();
      }
      ctx.fillStyle = '#2a2a5a'; ctx.fillRect(0, 0, 128, 8);
    });
    // a ceiling of gold stars on blue
    paint('tomb_stars', function (ctx) {
      ctx.fillStyle = '#1e2a6a'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = GOLD;
      for (var i = 0; i < 16; i++) {
        var x = (i % 4) * 32 + 16, y = Math.floor(i / 4) * 32 + 16;
        ctx.beginPath();
        for (var k = 0; k < 10; k++) {
          var a = k * Math.PI / 5 - Math.PI / 2, r = k % 2 ? 3 : 8;
          if (k) ctx.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); else ctx.moveTo(x + Math.cos(a) * r, y + Math.sin(a) * r);
        }
        ctx.fill();
      }
    });
    // the gilded shrine: djed pillars and tyet knots in blue glaze
    paint('tomb_shrine', function (ctx) {
      ctx.fillStyle = '#e8b83a'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 4; i++) {
        var x = 16 + i * 32;
        ctx.fillStyle = LAPIS; ctx.fillRect(x - 4, 20, 8, 88);
        for (var k = 0; k < 4; k++) ctx.fillRect(x - 10, 24 + k * 6, 20, 3);
        ctx.fillStyle = '#c84a3a'; ctx.beginPath(); ctx.arc(x + 16, 64, 6, 0, TAU); ctx.fill();
      }
      ctx.strokeStyle = '#a8782a'; ctx.lineWidth = 4; ctx.strokeRect(4, 4, 120, 120);
    });
    // the golden throne's back: the king and queen under the sun's rays
    paint('tomb_throne', function (ctx) {
      ctx.fillStyle = GOLD; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#f2c84a'; ctx.beginPath(); ctx.arc(64, 22, 12, 0, TAU); ctx.fill();
      ctx.strokeStyle = '#c89a2a'; ctx.lineWidth = 2;
      for (var r = 0; r < 9; r++) { var a = Math.PI * (0.15 + r * 0.0875); ctx.beginPath(); ctx.moveTo(64, 22); ctx.lineTo(64 + Math.cos(a) * 60, 22 + Math.sin(a) * 60); ctx.stroke(); }
      figureSide(ctx, 44, 60, 1.2, '#b8603a', TURQ, LAPIS);
      figureSide(ctx, 84, 60, 1.2, '#b8603a', TURQ, LAPIS);
    });
    paint('tomb_glyphs', function (ctx) {
      ctx.fillStyle = '#e8d0a0'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#1a1a1a'; ctx.lineWidth = 2;
      for (var c = 0; c < 4; c++) { ctx.beginPath(); ctx.moveTo(c * 32, 0); ctx.lineTo(c * 32, 128); ctx.stroke(); glyphs(ctx, c * 32 + 6, 8, 22, 112, c + 7); }
    });
    paint('tomb_finds', function (ctx) {
      ctx.fillStyle = '#5a4028'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 3; r++) {
        ctx.fillStyle = '#7a5a38'; ctx.fillRect(0, r * 42 + 38, 128, 4);
        for (var c = 0; c < 5; c++) {
          ctx.fillStyle = ['#f2ece0', '#e8b83a', '#c86a4a', '#2a4a9a', '#3ab8a8'][(r + c) % 5];
          ctx.fillRect(8 + c * 24, r * 42 + 18, 14, 20);
          ctx.fillStyle = '#f2ece0'; ctx.fillRect(9 + c * 24, r * 42 + 30, 8, 4);
        }
      }
    });
    // the excavators' plan of the tomb, pinned up
    paint('tomb_plan', function (ctx) {
      ctx.fillStyle = '#f2ead8'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#2a3a6a'; ctx.lineWidth = 2;
      ctx.strokeRect(54, 90, 20, 30); ctx.strokeRect(58, 60, 12, 30); ctx.strokeRect(30, 40, 68, 20);
      ctx.strokeRect(12, 44, 18, 14); ctx.strokeRect(40, 12, 48, 28); ctx.strokeRect(88, 8, 24, 30);
      ctx.fillStyle = '#c82a1a'; ctx.font = 'bold 10px Georgia, serif'; ctx.fillText('?', 112, 30);
    });
  }

  // ================================================================ rigs
  var Rigs = global.Rigs, W = global.WdRig;
  if (Rigs && W) {
    var frame = Rigs.frame, child = Rigs.child;
    var person = W.person, statue = W.statue, dist = W.dist, mix = W.mix, pose = W.pose, grip = W.grip;
    var Z0 = frame([0, 0, 0], 0, 1);
    function viewer(ctx) { return ctx.viewer ? ctx.viewer() : null; }
    function viewerNear(ctx, p, r) { var v = viewer(ctx); return !!(v && v.eye && dist(v.eye, p) < r); }
    function curse(ctx) { var tw = ctx.twist ? ctx.twist() : null; return tw && tw.kind === 'storm' ? (tw.on ? 2 : (tw.warn ? 1 : 0)) : 0; }
    function looking(ctx, q, cone) {
      var v = viewer(ctx);
      if (!v || !v.eye || !v.dir) return true;
      var dx = q[0] - v.eye[0], dy = q[1] - v.eye[1], dz = q[2] - v.eye[2];
      var d = Math.sqrt(dx * dx + dy * dy + dz * dz);
      if (d > 50) return false;
      return (dx * v.dir[0] + dy * v.dir[1] + dz * v.dir[2]) / Math.max(d, 0.01) > (cone || 0.5);
    }
    function nearest(ctx, p, r) {
      var best = null, bd = r;
      (ctx.players ? ctx.players() : []).forEach(function (pl) { var d = dist(pl.pos, p); if (d < bd) { bd = d; best = pl; } });
      return best;
    }
    function along(path, u) {
      u = Math.max(0, Math.min(1, u));
      var total = 0, i, lens = [];
      for (i = 1; i < path.length; i++) { var l = Math.hypot(path[i][0] - path[i - 1][0], path[i][2] - path[i - 1][2]); lens.push(l); total += l; }
      var d = u * total;
      for (i = 1; i < path.length; i++) {
        if (d <= lens[i - 1] || i === path.length - 1) {
          var k = lens[i - 1] > 0 ? Math.min(1, d / lens[i - 1]) : 0;
          var a = path[i - 1], b = path[i];
          return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, Math.atan2(b[0] - a[0], b[2] - a[2])];
        }
        d -= lens[i - 1];
      }
      return [path[0][0], path[0][1], path[0][2], 0];
    }
    function wrap(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }
    // the workmen in their white turbans
    var WORKER = { hat: W.HATS.turban, hatColour: '#f2ece0', kit: [{ k: 'scarf', c: '#c8a070' }] };

    /* The generator: its flywheel, its chug, its exhaust. */
    Rigs.register('tomb_generator', function (spec, ctx) {
      var chugged = -99;
      return {
        radius: 60,
        draw: function (pen, t) {
          var off = curse(ctx) === 2;
          var f = frame(spec.p, 0, 1);
          pen.part(child(f, [2.1, 1.8, 0], off ? 0 : t * 9, 0, 0), 'cyl', [0, 0, 0], [2.2, 0.3, 2.2], '#5a5a60', { m: 'metal', rz: Math.PI / 2 });
          pen.part(f, 'box', [-1.0, 3.4 + (off ? 0 : Math.abs(Math.sin(t * 18)) * 0.1), 0], [0.6, 0.6, 0.6], '#2a2a2a', { m: 'metal' });
          if (!off && ctx.sound && t - chugged > 2.4 && viewerNear(ctx, spec.p, 30)) { chugged = t; ctx.sound('wd_tomb_generator', spec.p, 0.4); }
        }
      };
    });

    /* Electric lamps on their cables: in the tomb and on the camp's poles.
       When the curse stirs they flicker, and then they go out. */
    Rigs.register('tomb_lamps', function (spec, ctx) {
      var pts = spec.pts || [spec.p];
      var mid = [0, 0, 0];
      pts.forEach(function (q) { mid[0] += q[0] / pts.length; mid[1] += q[1] / pts.length; mid[2] += q[2] / pts.length; });
      return {
        radius: 160,
        at: mid,
        draw: function (pen, t) {
          var c = curse(ctx);
          pts.forEach(function (q, i) {
            if (pen.away(q) > 140) return;
            var lit = c === 2 ? 0.05 : (c === 1 ? (Math.sin(t * 23 + i) > 0.3 ? 1 : 0.2) : 0.9);
            var sw = Math.sin(t * 0.9 + i) * 0.05;
            var f = child(frame(q, 0, 1), [0, 0, 0], sw, 0, 0);
            pen.part(f, 'box', [0, 0.8, 0], [0.06, 1.6, 0.06], '#2a2a2a');
            pen.part(f, 'cone', [0, 0.1, 0], [1.2, 0.5, 1.2], '#3a3a3a', { m: 'metal' });
            pen.part(f, 'sph', [0, -0.3, 0], [0.5, 0.6, 0.5], '#fff2c0', { m: 'neon', a: lit });
            if (pen.near && lit > 0.5) pen.part(f, 'sph', [0, -0.3, 0], [3.0, 3.0, 3.0], '#ffe2a0', { m: 'neon', a: 0.08 });
          });
        }
      };
    });

    /* The spoil cart rolling down its rails to the heap and back, the
       workman pushing it. */
    Rigs.register('tomb_cart', function (spec, ctx) {
      var path = spec.path || [spec.p, spec.p];
      var len = W.pathLength(path), steps = W.strider(2 * len, 0.45);
      return {
        radius: 80,
        at: path[0],
        draw: function (pen, t) {
          var c = (t * 0.05) % 2, u = c < 1 ? c : 2 - c;
          var q = along(path, u);
          var f = frame([q[0], q[1], q[2]], q[3] + (c < 1 ? 0 : Math.PI), 1);
          pen.part(f, 'box', [0, 1.4, 0], [2.4, 1.4, 3.0], '#5a5a60', { m: 'metal' });
          pen.part(f, 'box', [0, 2.2, 0], [2.2, 0.4, 2.8], c < 1 ? '#c8a070' : '#4a4a50');
          [[-0.9, 1.0], [0.9, 1.0], [-0.9, -1.0], [0.9, -1.0]].forEach(function (w) {
            pen.part(child(f, [w[0], 0.5, w[1]], t * 3, 0, 0), 'cyl', [0, 0, 0], [0.9, 0.2, 0.9], '#2a2a2a', { rz: Math.PI / 2 });
          });
          // the workman behind it, leaning into it, both hands on its back
          // edge, his steps matched to the rails' run
          person(pen, child(f, [0, 0, -2.75], 0, 0, 0), mix(steps(c * len), WORKER, { t: t, lean: 0.45, nod: -0.3,
            aimL: grip(1, 0.55, 0.12, 0.45), aimR: grip(-1, -0.55, 0.12, 0.45) }));
        }
      };
    });

    /* Donkeys with panniers, plodding between the heaps. */
    Rigs.register('tomb_donkeys', function (spec, ctx) {
      var path = spec.path || [spec.p, spec.p], brayed = -99;
      return {
        radius: 100,
        at: spec.p,
        draw: function (pen, t) {
          for (var i = 0; i < 2; i++) {
            var c = ((t * 0.02) + i * 0.15) % 2, u = c < 1 ? c : 2 - c;
            var q = along(path, u);
            var f = frame([q[0], q[1], q[2]], q[3] + (c < 1 ? 0 : Math.PI), 0.8);
            var step = Math.sin(t * 5 + i);
            pen.part(f, 'box', [0, 2.6, 0], [1.4, 1.4, 3.0], '#7a7068');
            pen.part(child(f, [0, 3.0, 1.5], -0.5, 0, 0), 'box', [0, 0.6, 0.4], [0.8, 1.6, 0.8], '#7a7068');
            pen.part(child(f, [0, 4.0, 2.0], 0.3, 0, 0), 'box', [0, 0, 0.5], [0.7, 0.7, 1.4], '#6a6058');
            [-0.3, 0.3].forEach(function (ex) { pen.part(f, 'box', [ex, 4.8, 2.0], [0.15, 1.0, 0.3], '#6a6058'); });
            [[-0.45, 1.0], [0.45, 1.0], [-0.45, -1.0], [0.45, -1.0]].forEach(function (lg, k) {
              pen.part(child(f, [lg[0], 1.9, lg[1]], step * (k % 2 ? 0.4 : -0.4), 0, 0), 'box', [0, -0.95, 0], [0.35, 1.9, 0.35], '#5a5048');
            });
            [-1.0, 1.0].forEach(function (sd) { pen.part(f, 'box', [sd, 2.8, 0], [0.6, 1.2, 1.6], '#a87a3a'); });
          }
          if (ctx.sound && t - brayed > 26 && viewerNear(ctx, spec.p, 50)) { brayed = t; ctx.sound('wd_tomb_donkey', spec.p, 0.5); }
        }
      };
    });

    /* The expedition's photographer at his tripod: now and then the
       flash-powder goes up in a white burst and a curl of smoke. */
    Rigs.register('tomb_photographer', function (spec, ctx) {
      var flashed = -99;
      return {
        radius: 50,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          // in his sun helmet, close up behind the camera, a hand on it, the
          // flash-pan held up high in the other
          var c0 = t % 11;
          var pfr = person(pen, child(f, [0, 0, 0.6], 0, 0, 0), mix(pose('idle', t, 4), {
            t: t, hat: W.HATS.pith, kit: [{ k: 'neckerchief', c: '#c8a040' }], lean: 0.12, nod: 0.15,
            aimR: [-0.45, 2.5, 1.5], aimL: [0.95, 3.6, 1.1], turn: c0 < 3 ? 0 : Math.sin(t * 0.4) * 0.3 }));
          var fl = pfr ? Rigs.point(pfr.hand.l, [0, 0.45, 0]) : Rigs.point(f, [0.8, 6.2, 2.2]);
          pen.part(f, 'box', [0, 4.6, 2.0], [1.2, 1.0, 1.4], '#2a1a12');
          pen.part(f, 'box', [0, 4.6, 2.9], [0.6, 0.6, 0.4], '#5a5a60', { m: 'metal' });
          [[-0.5, 1.6], [0.5, 1.6], [0, 2.6]].forEach(function (l) { pen.part(child(f, [l[0], 2.0, l[1]], (l[1] - 2.0) * 0.2, 0, -l[0] * 0.3), 'box', [0, 0, 0], [0.1, 4.2, 0.1], '#5a4028'); });
          var c = c0, FW = frame(fl, spec.yaw || 0, 1);
          if (c < 0.25) {
            pen.part(FW, 'sph', [0, 0.4, 0], [3.0, 3.0, 3.0], '#ffffff', { m: 'neon', a: 1 - c * 4 });
            if (t - flashed > 5 && ctx.sound && viewerNear(ctx, spec.p, 30)) { flashed = t; ctx.sound('wd_tomb_flash', spec.p, 0.6); }
          }
          if (c < 3) pen.part(FW, 'sph', [0, 0.8 + c * 0.8, 0], [0.6 + c * 0.6, 0.6 + c * 0.6, 0.6 + c * 0.6], '#d8d8d8', { a: 0.4 * (1 - c / 3) });
          pen.part(FW, 'box', [0, 0, 0], [0.6, 0.1, 0.4], '#5a5a60', { m: 'metal' });
          pen.part(FW, 'box', [0, -0.25, 0], [0.08, 0.5, 0.08], '#3a3a40');
        }
      };
    });

    /* Anubis, the jackal on his shrine: in the curse his eyes kindle, and
       he turns to watch whoever is nearest. */
    Rigs.register('tomb_anubis', function (spec, ctx) {
      var st = { turn: 0 };
      return {
        radius: 40,
        update: function (dt) {
          var want = 0;
          var pl = nearest(ctx, spec.p, 14);
          if (pl && (curse(ctx) || !looking(ctx, spec.p, 0.7))) want = Math.max(-1.2, Math.min(1.2, wrap(Math.atan2(pl.pos[0] - spec.p[0], pl.pos[2] - spec.p[2]) - (spec.yaw || 0))));
          st.turn += (want - st.turn) * Math.min(1, dt * 2);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 0.6, -0.2], [1.2, 1.2, 3.0], BLACK);
          [[-0.35, 1.2], [0.35, 1.2]].forEach(function (lg) { pen.part(f, 'box', [lg[0], 0.6, lg[1]], [0.3, 1.2, 0.4], BLACK); });
          pen.part(f, 'box', [0, 1.6, 0.9], [0.9, 1.2, 0.9], BLACK);
          var h = child(f, [0, 2.2, 1.0], 0, st.turn, 0);
          pen.part(h, 'box', [0, 0.3, 0.2], [0.8, 0.7, 0.9], BLACK);
          pen.part(h, 'box', [0, 0.1, 0.9], [0.4, 0.35, 0.8], BLACK);
          [-0.25, 0.25].forEach(function (ex) { pen.part(h, 'cone', [ex, 1.1, 0.0], [0.3, 0.9, 0.3], BLACK); });
          var eye = curse(ctx) ? '#4aff6a' : GOLD;
          [-0.22, 0.22].forEach(function (ex) { pen.part(h, 'box', [ex, 0.45, 0.66], [0.12, 0.08, 0.04], eye, { m: 'neon' }); });
          pen.part(f, 'box', [0, 2.0, 0.6], [1.0, 0.2, 0.3], GOLD, { m: 'metal' });
        }
      };
    });

    /* The mummy in its coffin in the annex: while nobody looks it sits up;
       look, and it lies down again. */
    Rigs.register('tomb_mummy', function (spec, ctx) {
      var st = { up: 0 };
      return {
        radius: 40,
        update: function (dt) {
          var watched = looking(ctx, spec.p, 0.6) && viewerNear(ctx, spec.p, 26);
          st.up += ((watched ? 0 : 1) - st.up) * Math.min(1, dt * (watched ? 5 : 0.3));
        },
        draw: function (pen, t) {
          var f = frame([spec.p[0], spec.p[1] + 1.0, spec.p[2]], spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 0.3, -1.0], [1.0, 0.6, 2.4], '#d8ccb0');
          var torso = child(f, [0, 0.4, 0.2], -st.up * 1.3, 0, 0);
          pen.part(torso, 'box', [0, 0, 1.0], [1.1, 0.7, 2.0], '#e8dcc0');
          pen.part(torso, 'box', [0, 0.05, 2.4], [0.8, 0.8, 0.8], '#e8dcc0');
          for (var k = 0; k < 4; k++) pen.part(torso, 'box', [0, 0.37, 0.4 + k * 0.5], [1.12, 0.04, 0.08], '#b8ac90');
          if (st.up > 0.5 && pen.near) [-0.18, 0.18].forEach(function (ex) { pen.part(torso, 'box', [ex, 0.2, 2.81], [0.1, 0.08, 0.04], '#4aff6a', { m: 'neon' }); });
        }
      };
    });

    /* The guardians, black and gold, either side of the sealed doorway:
       their eyes follow you, and kindle in the curse. */
    Rigs.register('tomb_guardians', function (spec, ctx) {
      var pts = spec.pts || [spec.p], turns = pts.map(function () { return 0; });
      return {
        radius: 50,
        at: pts[0],
        update: function (dt) {
          pts.forEach(function (q, i) {
            var pl = nearest(ctx, q, 16), want = 0;
            if (pl) want = Math.max(-0.7, Math.min(0.7, wrap(Math.atan2(pl.pos[0] - q[0], pl.pos[2] - q[2]))));
            turns[i] += (want - turns[i]) * Math.min(1, dt * 1.5);
          });
        },
        draw: function (pen, t) {
          var LOOK = { skin: BLACK, shirt: BLACK, pants: GOLD, sleeve: BLACK, hands: BLACK, eyes: curse(ctx) ? '#4aff6a' : '#f2ece0', mouth: BLACK,
                       hat: function (pen2, h) { pen2.part(h, 'box', [0, 0.8, -0.2], [1.5, 1.4, 1.4], GOLD, { m: 'metal' }); } };
          pts.forEach(function (q, i) {
            var f = frame(q, 0, 1.15);
            statue(pen, f, LOOK, { la: 0.2, ra: 1.0, rx: 0.2, turn: turns[i], hold: function (pen2, hand, side) {
              if (side > 0) pen2.part(hand, 'box', [0, -1.6, 0], [0.18, 4.6, 0.18], GOLD, { m: 'metal' });
            } });
            pen.part(f, 'box', [0, 2.4, 0.5], [1.6, 1.0, 0.1], GOLD, { m: 'metal' });
          });
        }
      };
    });

    /* Scarabs on the burial chamber's floor -- and in the curse, a swarm. */
    Rigs.register('tomb_scarabs', function (spec, ctx) {
      var r = spec.r || 8, scuttled = -99;
      return {
        radius: 40,
        draw: function (pen, t) {
          var n = curse(ctx) === 2 ? 40 : 6;
          for (var i = 0; i < n; i++) {
            var a = t * (0.3 + (i % 5) * 0.1) + i * 2.4, rr = (i * 0.37) % 1 * r;
            var x = spec.p[0] + Math.cos(a) * rr, z = spec.p[2] + Math.sin(a) * rr * 0.6;
            pen.part(frame([x, spec.p[1] + 0.1, z], a + Math.PI / 2, 1), 'box', [0, 0, 0], [0.35, 0.18, 0.5], i % 7 ? '#1a3a2a' : TURQ, { m: 'metal' });
          }
          if (n > 6 && ctx.sound && t - scuttled > 2 && viewerNear(ctx, spec.p, 20)) { scuttled = t; ctx.sound('wd_tomb_scuttle', spec.p, 0.5); }
        }
      };
    });

    /* Dust turning in the lamplight. */
    Rigs.register('tomb_dust', function (spec) {
      var rx = spec.rx || 10, rz = spec.rz || 5, seed = spec.seed || 0;
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 24; i++) {
            var u = (i * 0.618 + seed) % 1, v = (i * 0.37 + seed * 0.5) % 1;
            pen.part(Z0, 'box', [spec.p[0] + (u - 0.5) * 2 * rx + Math.sin(t * 0.3 + i) * 0.6, spec.p[1] + Math.sin(t * 0.2 + i * 1.3) * 2.0,
                                 spec.p[2] + (v - 0.5) * 2 * rz], [0.08, 0.08, 0.08], '#fff2c0', { m: 'neon', a: 0.4 });
          }
        }
      };
    });

    /* The painted wall in the treasury that is a door: come close and it
       grinds aside. */
    Rigs.register('tomb_secret', function (spec, ctx) {
      var w = spec.w || 6, st = { open: 0 };
      return {
        radius: 40,
        update: function (dt) {
          var want = nearest(ctx, spec.p, 7) ? 1 : 0;
          if (want && st.open < 0.05 && ctx.sound) ctx.sound('wd_tomb_grind', spec.p, 0.6);
          st.open += (want - st.open) * Math.min(1, dt * 1.5);
        },
        draw: function (pen, t) {
          var f = frame([spec.p[0] - 0.3, spec.p[1], spec.p[2] + st.open * (w - 0.6)], 0, 1);
          pen.part(f, 'box', [0, 3.0, 0], [0.5, 6.0, w], '#e8d0a0');
          pen.part(f, 'box', [-0.27, 3.0, 0], [0.04, 5.4, w - 0.6], '#e8c060', { dec: 'tomb_painted' });
        }
      };
    });

    /* The flag over the dig house, in the hot wind. */
    Rigs.register('tomb_flag', function (spec) {
      return {
        radius: 120,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 4.0, 0], [0.2, 8.0, 0.2], '#d8d8d8', { m: 'metal' });
          for (var k = 0; k < 6; k++) {
            var wv = Math.sin(t * 3 - k * 0.7) * 0.25 * k / 6;
            pen.part(f, 'box', [0.0 + wv, 7.2, -0.35 - k * 0.6], [0.06, 1.6, 0.6], k % 2 ? '#c82a2a' : '#f2f2f2');
          }
        }
      };
    });

    /* A workman at the sieve, shaking the sand through. */
    Rigs.register('tomb_sieve', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          // the sieve held out in both hands, shaken from side to side, the
          // sand sifting down out of it
          var sh = Math.sin(t * 9) * 0.22;
          var sfr = person(pen, f, mix(WORKER, { t: t, lean: 0.25, nod: 0.45, twist: sh * 0.3,
            aimL: grip(1, 0.62 + sh, 0.75, 0.25), aimR: grip(-1, -0.62 + sh, 0.75, 0.25) }));
          if (sfr) {
            var mid = [(sfr.hand.l.p[0] + sfr.hand.r.p[0]) / 2, (sfr.hand.l.p[1] + sfr.hand.r.p[1]) / 2 + 0.25,
                       (sfr.hand.l.p[2] + sfr.hand.r.p[2]) / 2];
            var sv = frame(mid, spec.yaw || 0, 1);
            pen.part(sv, 'cyl', [0, 0, 0.35], [2.0, 0.34, 1.6], '#8a6a44');
            pen.part(sv, 'cyl', [0, -0.12, 0.35], [1.8, 0.04, 1.4], '#c8b888', { a: 0.75 });
            for (var k = 0; k < 4; k++) {
              var u = (t * 1.5 + k / 4) % 1;
              pen.part(sv, 'box', [Math.sin(k) * 0.5, -0.3 - u * (mid[1] - spec.p[1] - 0.3), 0.35 + Math.cos(k * 1.3) * 0.4], [0.1, 0.3, 0.1], '#d8b888', { a: 0.7 });
            }
          }
        }
      };
    });
  }

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('wd_tomb_generator', function (vol) {
      for (var i = 0; i < 6; i++) this.later(i * 160, function () { this.tone({ type: 'square', freq: 55, dur: 0.08, gain: 0.05 * vol }); });
    });
    GA.register('wd_tomb_flash', function (vol) {
      this.noise({ filter: 'highpass', freq: 2500, dur: 0.25, gain: 0.12 * vol });
      this.tone({ type: 'sine', freq: 90, freqEnd: 50, dur: 0.3, gain: 0.06 * vol });
    });
    GA.register('wd_tomb_scuttle', function (vol) {
      for (var i = 0; i < 10; i++) this.later(i * 40, function () { this.noise({ filter: 'highpass', freq: 5000, dur: 0.02, gain: 0.04 * vol }); });
    });
    GA.register('wd_tomb_grind', function (vol) {
      this.noise({ filter: 'lowpass', freq: 400, freqEnd: 180, dur: 1.4, gain: 0.16 * vol });
    });
    GA.register('wd_tomb_donkey', function (vol) {
      this.tone({ type: 'sawtooth', freq: 500, freqEnd: 900, dur: 0.4, gain: 0.04 * vol });
      this.later(400, function () { this.tone({ type: 'sawtooth', freq: 300, freqEnd: 200, dur: 0.5, gain: 0.04 * vol }); });
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, seg = K.seg, outCubic = K.outCubic, outBack = K.outBack;
    var dot = K.dot, additive = K.additive, roundRect = K.roundRect, fitSize = K.fitSize;
    var between = K.between, rgba = K.rgba, wobble = K.wobble;
    var SERIF = 'Georgia, "Times New Roman", serif';
    Intro.register('wd_tomb', {
      name: 'The Tomb of Amenkhet',
      tagline: "The Valley of the Kings, November 1922: sixteen steps down to a sealed door, and beyond it gold everywhere -- but when the curse stirs the lamps gutter out, and in the dark nobody can see who is who.",
      accent: '#e8b83a',
      cues: [[0.4, 'wd_tomb_grind', 0.7], [1.8, 'wd_tomb_flash', 0.6], [3.0, 'wd_thunder', 0.5], [4.4, 'wd_sting', 0.5]],
      shakes: [[3.05, 0.3, 4]],
      tagY: 250, tagAt: 4.2,
      setup: function (r) {
        var d = { glints: [], motes: [] };
        for (var i = 0; i < 60; i++) d.glints.push([between(r, 300, 1300), between(r, 380, 720), between(r, 0, 6)]);
        for (var k = 0; k < 40; k++) d.motes.push([between(r, 0, VW), between(r, 0, VH), between(r, 0, 6)]);
        return d;
      },
      draw: function (ctx, t, d) {
        // through the hole in the sealed door: the candle, then the gold
        ctx.fillStyle = '#0c0806'; ctx.fillRect(0, 0, VW, VH);
        var open = outCubic(seg(t, 0.4, 2.2));
        var lamp = t < 3.0 ? 1 : Math.max(0.15, Math.sin(t * 30) > 0 ? 0.7 : 0.2);
        ctx.save();
        ctx.beginPath(); ctx.rect(800 - 640 * open, 360 - 330 * open, 1280 * open, 660 * open); ctx.clip();
        additive(ctx, function () { dot(ctx, '#ffb84a', 800, 520, 600, 0.55 * lamp); });
        // the antechamber's treasures, gold in the light
        ctx.fillStyle = rgba('#e8b83a', 0.9 * lamp);
        ctx.fillRect(360, 560, 340, 30); ctx.fillRect(380, 520, 20, 40); ctx.fillRect(660, 520, 20, 40);
        ctx.beginPath(); ctx.arc(700, 500, 34, 0, TAU); ctx.fill();
        ctx.fillRect(880, 470, 120, 180); ctx.fillRect(1060, 520, 180, 120);
        ctx.fillStyle = rgba('#1a1612', lamp);
        [[560, 330], [1120, 330]].forEach(function (g) { ctx.fillRect(g[0], g[1], 70, 300); ctx.fillStyle = rgba('#e8b83a', 0.9 * lamp); ctx.fillRect(g[0] - 6, g[1] - 40, 82, 44); ctx.fillStyle = rgba('#1a1612', lamp); });
        d.glints.forEach(function (g) {
          var a = Math.max(0, Math.sin(t * 3 + g[2])) * lamp;
          additive(ctx, function () { dot(ctx, '#fff0a0', g[0], g[1], 6, a); });
        });
        ctx.restore();
        d.motes.forEach(function (m) { ctx.fillStyle = rgba('#ffe2a0', 0.25); ctx.fillRect(m[0] + Math.sin(t + m[2]) * 20, m[1] + Math.cos(t * 0.7 + m[2]) * 10, 3, 3); });
        // the curse: the light goes, two green eyes in the dark
        if (t > 3.0) {
          ctx.fillStyle = rgba('#000000', Math.min(0.75, (t - 3.0) * 0.6)); ctx.fillRect(0, 0, VW, VH);
          additive(ctx, function () { dot(ctx, '#4aff6a', 770, 420, 12, 0.9); dot(ctx, '#4aff6a', 830, 420, 12, 0.9); });
        }
      },
      title: function (ctx, t, d, run) {
        // the title on a page of the excavator's notebook
        var at = 3.3, into = seg(t, at, at + 0.6);
        if (into <= 0) return;
        var k = outBack(into, 1.3);
        ctx.save();
        ctx.translate(800, 640 + (1 - k) * 420);
        ctx.rotate(0.03 + wobble(t, at + 0.6, 0.03, 8, 3));
        ctx.globalAlpha = run.alpha;
        ctx.fillStyle = '#efe4c8'; roundRect(ctx, -470, -120, 940, 240, 4); ctx.fill();
        ctx.strokeStyle = 'rgba(42,58,106,0.35)'; ctx.lineWidth = 1;
        for (var l = -90; l <= 100; l += 24) { ctx.beginPath(); ctx.moveTo(-450, l); ctx.lineTo(450, l); ctx.stroke(); }
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.font = 'italic 22px ' + SERIF; ctx.fillStyle = '#3a3a5a';
        ctx.fillText('Nov. 26th 1922  ~  "Can you see anything?"  ~  "Yes, wonderful things."', 0, -74);
        var name = (run.info.name || 'The Tomb of Amenkhet').toUpperCase();
        var size = fitSize(ctx, name, 'bold #px ' + SERIF, 66, 820, 0.05);
        ctx.font = 'bold ' + size + 'px ' + SERIF; ctx.fillStyle = '#2a2a3a'; ctx.fillText(name, 0, 4);
        ctx.font = 'italic 20px ' + SERIF; ctx.fillStyle = '#5a4a3a';
        ctx.fillText('Valley of the Kings  ~  tomb no. 63', 0, 70);
        ctx.strokeStyle = '#c8a040'; ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(380, 70, 40, 22, 0, 0, TAU); ctx.stroke();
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
    /* The antechamber by lamplight: the guardians either side of the
       sealed doorway, the golden couch, the caskets -- a body on the floor,
       the murderer by the guardian, the detective at the corridor's mouth. */
    Thumbs.registerWorld('wd_tomb', {
      sky: { top: '#1a1410', horizon: '#3a2a1a', sun: [0.2, 0.9, 0.2], clouds: 0.0, tint: '#ffd8a0' },
      camera: [[10, 6, 12], [-2, 3.5, -6], 54],
      build: function (parts, k) {
        k.box([0, -0.5, 0], [40, 1, 40], '#c8a878', { dec: 'tomb_sand', dw: 1 });
        k.box([0, 4, -10.3], [34, 9, 0.6], '#e8d0a0');
        k.box([-16.3, 4, 0], [0.6, 9, 22], '#e8d0a0');
        k.box([0, 6.6, -9.95], [33, 1.6, 0.1], '#e8c060', { dec: 'tomb_frieze' });
        k.box([0, 8.6, 0], [34, 0.4, 22], '#c8b088');
        k.box([0, 2.6, -9.9], [6, 5.4, 0.1], '#3a2a1a');
        [-4.6, 4.6].forEach(function (x) {
          k.box([x, 0.8, -8.6], [1.8, 1.6, 1.8], '#1a1612');
          k.attach(x, 1.6, -8.6, 0.6 * (x < 0 ? 1 : -1), [
            { t: 'box', p: [0, 1.3, 0], s: [1.9, 2.6, 1.0], c: '#e8b83a', m: 'metal' },
            { t: 'box', p: [0, 3.6, 0], s: [1.9, 2.0, 0.96], c: '#1a1612' },
            { t: 'box', p: [0, 5.2, 0], s: [1.2, 1.2, 1.2], c: '#1a1612' },
            { t: 'box', p: [0, 5.9, -0.2], s: [1.5, 1.4, 1.4], c: '#e8b83a', m: 'metal' },
            { t: 'box', p: [1.3, 3.0, 0.4], s: [0.18, 5.0, 0.18], c: '#e8b83a', m: 'metal' }]);
        });
        k.box([-11, 2.0, -2], [6, 0.4, 2.2], '#e8b83a', { m: 'metal' });
        k.box([-8.2, 3.4, -2], [0.6, 2.4, 1.6], '#e8b83a', { m: 'metal' });
        k.box([-7.8, 4.6, -2], [1.2, 1.2, 1.4], '#e8c870', { m: 'metal' });
        [[-13, -8.4], [-9, -8.6], [9, -8.4], [13, -8.6]].forEach(function (c, i) {
          k.box([c[0], 1.0, c[1]], [2.6, 2.0, 1.6], i % 2 ? '#3a2a1a' : '#f2e8d0');
          k.box([c[0], 2.1, c[1]], [2.8, 0.2, 1.8], '#e8b83a', { m: 'metal' });
        });
        k.player(-6.6, -6.0, 0.6, { anim: 'idle', time: 0.0, holding: KNIFE, face: 'face_angry' });
        k.attach(1.0, 0.08, -3.0, 1.9, [
          { t: 'box', p: [0, 0.5, 0], s: [2.0, 1.0, 2.6], c: '#1a1a1e' },
          { t: 'box', p: [0, 0.58, 2.1], s: [1.2, 1.1, 1.2], c: '#f5cd30' },
          { t: 'box', p: [1.45, 0.4, 0.4], s: [0.9, 0.8, 2.4], c: '#1a1a1e' },
          { t: 'box', p: [-1.45, 0.4, 0.2], s: [0.9, 0.8, 2.4], c: '#1a1a1e' },
          { t: 'box', p: [0.55, 0.42, -2.55], s: [0.95, 0.85, 2.6], c: '#1a1a1e' },
          { t: 'box', p: [-0.55, 0.42, -2.55], s: [0.95, 0.85, 2.6], c: '#1a1a1e' },
          { t: 'cyl', p: [0.8, 0.03, 1.2], s: [2.4, 0.04, 1.8], c: '#6a0a12' }]);
        k.player(7.5, -2.5, -2.2, { anim: 'walk', time: 0.6, holding: REVOLVER,
                                   wear: [{ t: 'cyl', p: [0, 5.7, 0], s: [2.4, 0.15, 2.4], c: '#d8c898' }, { t: 'box', p: [0, 6.0, 0], s: [1.2, 0.6, 1.2], c: '#d8c898' }] });
        [[-2, 0.0], [5, -4.0], [-8, 2.0]].forEach(function (l) {
          k.shape('sph', [l[0], 7.6, l[1]], [0.6, 0.7, 0.6], '#fff2c0', { m: 'neon' });
          k.box([l[0], 8.2, l[1]], [0.06, 1.0, 0.06], '#2a2a2a');
        });
      }
    });
  }
})(window);
