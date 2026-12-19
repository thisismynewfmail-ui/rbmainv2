/* Thalassa Deep (app/game/maps/events/whodunit/station.py): its painted
   surfaces, its moving parts, its arrival and its picture.

   Rigs (all station_*): fish schooling round the station, a manta ray, a
   whale far overhead, jellyfish, the kelp swaying, bubbles off the vents,
   shafts of light from the surface, the mini-sub (moored in the moon pool,
   then out on its rounds), the sonar's sweep, the reactor's glow, fish in
   the lab's tanks, divers walking their circuit, an octopus at the trench's
   lip, the giant clam, crabs, a turtle, the Corazon's treasure and the
   floodlights' beams. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var ORANGE = '#e8783a', YELLOW = '#f2c83a';

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    function text(ctx, s, x, y, font, col, align) {
      ctx.font = font; ctx.fillStyle = col; ctx.textAlign = align || 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(s, x, y);
    }
    // the decks' plating: tread plate, rivets, a yellow edge
    paint('station_deck', function (ctx) {
      ctx.fillStyle = '#5a646e'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = 'rgba(200,210,220,0.25)'; ctx.lineWidth = 2;
      for (var y = 8; y < 128; y += 16) {
        for (var x = 8; x < 128; x += 16) {
          ctx.beginPath(); ctx.moveTo(x - 4, y - 2); ctx.lineTo(x + 4, y + 2); ctx.stroke();
        }
      }
      ctx.fillStyle = 'rgba(20,24,30,0.6)'; ctx.fillRect(0, 0, 128, 3); ctx.fillRect(0, 0, 3, 128);
      ctx.fillStyle = '#c8d0d8';
      [[6, 6], [122, 6], [6, 122], [122, 122]].forEach(function (p) { ctx.beginPath(); ctx.arc(p[0], p[1], 2, 0, TAU); ctx.fill(); });
    });
    // the seabed: rippled sand, shells, a starfish
    paint('station_sand', function (ctx) {
      ctx.fillStyle = '#c8b888'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = 'rgba(140,120,80,0.35)'; ctx.lineWidth = 3;
      for (var y = 10; y < 128; y += 14) {
        ctx.beginPath(); ctx.moveTo(0, y);
        for (var x = 0; x <= 128; x += 16) ctx.quadraticCurveTo(x + 8, y - 5, x + 16, y);
        ctx.stroke();
      }
      ctx.fillStyle = '#e8785a';
      ctx.save(); ctx.translate(92, 40);
      for (var k = 0; k < 5; k++) { ctx.rotate(TAU / 5); ctx.fillRect(-2, 0, 4, 10); }
      ctx.restore();
      ctx.fillStyle = '#f2ece0'; ctx.beginPath(); ctx.arc(30, 92, 4, 0, TAU); ctx.fill();
    });
    // the mess's notice board
    paint('station_board', function (ctx) {
      ctx.fillStyle = '#b89868'; ctx.fillRect(0, 0, 128, 128);
      [['DIVE ROTA', '#f2f0ea', 8, 8], ['SUB: 0900', '#f2e8a8', 66, 12], ['NO SWIMMING\nIN THE MOON POOL', '#f2f0ea', 10, 66],
       ['PARTY FRI', '#a8d8f2', 70, 72]].forEach(function (n) {
        ctx.fillStyle = n[1]; ctx.fillRect(n[2], n[3], 52, 46);
        ctx.fillStyle = '#c83a2a'; ctx.beginPath(); ctx.arc(n[2] + 26, n[3] + 4, 3, 0, TAU); ctx.fill();
        ctx.fillStyle = '#1a1a1e'; ctx.font = 'bold 8px sans-serif'; ctx.textAlign = 'left';
        n[0].split('\n').forEach(function (line, i) { ctx.fillText(line, n[2] + 4, n[3] + 18 + i * 10); });
      });
    });
    // the chart of the reef
    paint('station_chart', function (ctx) {
      ctx.fillStyle = '#e8dcc0'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = 'rgba(40,80,120,0.5)'; ctx.lineWidth = 1;
      for (var r = 10; r < 90; r += 10) { ctx.beginPath(); ctx.ellipse(64, 64, r * 1.2, r, 0.3, 0, TAU); ctx.stroke(); }
      ctx.fillStyle = '#c83a2a'; ctx.fillRect(60, 60, 8, 8);
      text(ctx, 'THALASSA', 64, 112, 'bold 10px Georgia', '#1e3a5a');
      text(ctx, 'X', 98, 30, 'bold 14px Georgia', '#c83a2a');
    });
    // a fish's skeleton, framed
    paint('station_fishbones', function (ctx) {
      ctx.fillStyle = '#1e2a3a'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#f2ece0'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(10, 64); ctx.lineTo(108, 64); ctx.stroke();
      for (var x = 24; x < 100; x += 10) {
        ctx.beginPath(); ctx.moveTo(x, 64); ctx.lineTo(x + 6, 40); ctx.moveTo(x, 64); ctx.lineTo(x + 6, 88); ctx.stroke();
      }
      ctx.beginPath(); ctx.arc(112, 64, 10, 0, TAU); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(10, 64); ctx.lineTo(2, 50); ctx.lineTo(2, 78); ctx.closePath(); ctx.stroke();
    });
  }

  // ================================================================ rigs
  var Rigs = global.Rigs, W = global.WdRig;
  if (Rigs && W) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash;
    var person = W.person, dist = W.dist, mix = W.mix;
    var Z0 = frame([0, 0, 0], 0, 1);
    function viewerNear(ctx, p, r) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && dist(v.eye, p) < r);
    }
    function quake(ctx) { var tw = ctx.twist ? ctx.twist() : null; return !!(tw && tw.on && tw.kind === 'quake'); }
    function fish(pen, f, col, s) {
      pen.part(f, 'box', [0, 0, 0], [0.5 * s, 0.9 * s, 1.6 * s], col);
      pen.part(f, 'box', [0, 0, -1.1 * s], [0.12 * s, 0.8 * s, 0.6 * s], col);
    }

    /* Schools of fish wheeling round the station, every colour of the reef. */
    Rigs.register('station_fish', function (spec) {
      var n = spec.n || 5, R = spec.r || 50;
      var cols = ['#f2c83a', '#3a8ae8', '#e8783a', '#c8e8f2', '#a8e86a', '#e85a8a'];
      return {
        radius: R + 80,
        draw: function (pen, t) {
          for (var s = 0; s < n; s++) {
            var a = t * (0.06 + s * 0.012) * (s % 2 ? 1 : -1) + s * 1.3;
            var r = R * (0.5 + 0.5 * hash(s * 7));
            var cx = spec.p[0] + Math.cos(a) * r, cz = spec.p[2] + Math.sin(a) * r;
            var cy = spec.p[1] + (hash(s * 3) - 0.5) * 16 + Math.sin(t * 0.3 + s) * 3;
            if (pen.away([cx, cy, cz]) > 140) continue;
            var yaw = a + (s % 2 ? Math.PI / 2 : -Math.PI / 2);
            for (var k = 0; k < (pen.near ? 14 : 6); k++) {
              var ox = (hash(s * 31 + k) - 0.5) * 6, oy = (hash(s * 17 + k) - 0.5) * 3, oz = (hash(s * 13 + k) - 0.5) * 6;
              var f = frame([cx + ox, cy + oy + Math.sin(t * 2 + k) * 0.3, cz + oz], yaw + Math.sin(t * 6 + k) * 0.15, 1);
              fish(pen, f, cols[s % cols.length], 0.9);
            }
          }
        }
      };
    });

    /* A manta ray flying slow circles over the reef. */
    Rigs.register('station_manta', function (spec) {
      var R = spec.r || 40;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          var a = t * 0.07;
          var f = frame([spec.p[0] + Math.cos(a) * R, spec.p[1] + Math.sin(t * 0.2) * 4, spec.p[2] + Math.sin(a) * R], a + Math.PI, 1.4);
          var flap = Math.sin(t * 1.4) * 0.4;
          pen.part(f, 'box', [0, 0, 0], [3.0, 0.6, 4.0], '#2a3038');
          pen.part(child(f, [1.4, 0, 0], 0, 0, flap), 'box', [2.4, 0, -0.4], [4.8, 0.2, 3.0], '#2a3038');
          pen.part(child(f, [-1.4, 0, 0], 0, 0, -flap), 'box', [-2.4, 0, -0.4], [4.8, 0.2, 3.0], '#2a3038');
          pen.part(f, 'box', [0, 0, -3.6], [0.2, 0.2, 4.0], '#2a3038');
          pen.part(f, 'box', [0, -0.3, 0], [2.8, 0.06, 3.6], '#e8e4dc');
        }
      };
    });

    /* A whale going over, high above the station, slow as weather. */
    Rigs.register('station_whale', function (spec, ctx) {
      var S = spec.span || 220, sang = -99;
      return {
        radius: S + 200,
        at: spec.p,
        draw: function (pen, t) {
          var c = t % 90;
          if (c > 50) return;
          var x = spec.p[0] - S / 2 + c / 50 * S;
          var f = frame([x, spec.p[1] + Math.sin(c * 0.1) * 3, spec.p[2] + 20], Math.PI / 2, 2.4);
          var tail = Math.sin(t * 0.9) * 0.3;
          pen.part(f, 'box', [0, 0, 0], [4.6, 4.0, 14.0], '#3a4a5a');
          pen.part(f, 'box', [0, -1.4, 1.0], [4.0, 1.4, 11.0], '#c8ccd0');
          pen.part(f, 'box', [0, 0.4, 7.6], [4.0, 3.0, 2.0], '#3a4a5a');
          pen.part(child(f, [0, 0, -7.0], tail, 0, 0), 'box', [0, 0, -2.4], [7.0, 0.4, 2.6], '#3a4a5a');
          pen.part(f, 'box', [2.6, -1.0, 3.0], [3.0, 0.3, 1.4], '#3a4a5a');
          pen.part(f, 'box', [-2.6, -1.0, 3.0], [3.0, 0.3, 1.4], '#3a4a5a');
          if (ctx.sound && t - sang > 30 && viewerNear(ctx, spec.p, 200)) { sang = t; ctx.sound('wd_station_whale', [x, spec.p[1], spec.p[2]], 0.8); }
        }
      };
    });

    /* Jellyfish pulsing up and drifting down, faintly lit. */
    Rigs.register('station_jellies', function (spec) {
      var n = spec.n || 6, R = spec.r || 30;
      return {
        radius: R + 50,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var pulse = Math.max(0, Math.sin(t * 1.6 + i));
            var x = spec.p[0] + (hash(i * 5) - 0.5) * 2 * R + Math.sin(t * 0.1 + i) * 3;
            var z = spec.p[2] + (hash(i * 9) - 0.5) * 2 * R;
            var y = spec.p[1] + ((t * 0.4 + i * 3) % 14) - 7;
            var f = frame([x, y, z], t * 0.2 + i, 1);
            pen.part(f, 'sph', [0, 0, 0], [2.0 + pulse * 0.4, 1.2 - pulse * 0.2, 2.0 + pulse * 0.4], '#e8b8f2', { a: 0.5, m: 'neon' });
            for (var k = 0; k < 4; k++) {
              pen.part(f, 'box', [Math.cos(k * 1.57) * 0.5, -1.6, Math.sin(k * 1.57) * 0.5], [0.06, 2.6 + Math.sin(t * 2 + k) * 0.4, 0.06], '#f2d8ff', { a: 0.5 });
            }
          }
        }
      };
    });

    /* Kelp: tall strands in clumps, swaying in the current (and thrashing
       in a quake). */
    Rigs.register('station_kelp', function (spec, ctx) {
      var pts = spec.pts || [];
      return {
        radius: 200,
        at: spec.p,
        draw: function (pen, t) {
          var q = quake(ctx) ? 2.2 : 1;
          pts.forEach(function (p, i) {
            if (pen.away(p) > 130) return;
            for (var s = 0; s < 5; s++) {
              var bx = p[0] + (hash(i * 7 + s) - 0.5) * 6, bz = p[2] + (hash(i * 11 + s) - 0.5) * 6;
              var h = 12 + hash(i * 3 + s) * 14, segs = 6;
              var f = frame([bx, p[1], bz], s, 1);
              for (var k = 0; k < segs; k++) {
                f = child(f, [0, k ? h / segs : 0, 0], Math.sin(t * 0.8 + k * 0.6 + s) * 0.08 * q, 0, Math.cos(t * 0.6 + k * 0.5 + i) * 0.1 * q);
                pen.part(f, 'box', [0, h / segs / 2, 0], [0.5, h / segs, 1.2], k % 2 ? '#4a7a2a' : '#5a8a32');
              }
            }
          });
        }
      };
    });

    /* Bubbles streaming up off the vents in the seabed. */
    Rigs.register('station_bubbles', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 200,
        at: spec.p,
        draw: function (pen, t) {
          pts.forEach(function (p, i) {
            if (pen.away(p) > 90) return;
            for (var k = 0; k < 10; k++) {
              var u = (t * 0.25 + k / 10 + i * 0.3) % 1;
              var s = 0.3 + u * 0.5;
              pen.part(Z0, 'sph', [p[0] + Math.sin(t * 2 + k) * 0.6 * u, p[1] + u * 30, p[2] + Math.cos(t * 1.7 + k) * 0.6 * u], [s, s, s], '#e8f6ff', { a: 0.6 * (1 - u), m: 'glass' });
            }
          });
        }
      };
    });

    /* Shafts of light coming down from the surface, slowly swaying. */
    Rigs.register('station_shafts', function (spec) {
      var n = spec.n || 6, R = spec.r || 60;
      return {
        radius: 300,
        at: spec.p,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var x = spec.p[0] + (hash(i * 3) - 0.5) * 2 * R + Math.sin(t * 0.1 + i) * 6;
            var z = spec.p[2] + (hash(i * 7) - 0.5) * 2 * R;
            var a = 0.05 + 0.04 * Math.sin(t * 0.4 + i * 1.7);
            pen.part(Z0, 'box', [x, spec.p[1] / 2, z], [4 + hash(i) * 6, spec.p[1], 1.0], '#bfe8ff', { a: a, m: 'neon', rz: 0.15, ry: i });
          }
        }
      };
    });

    /* The mini-sub: moored in the moon pool, bobbing; now and then out on
       its rounds about the station, its lamps on, and back. */
    Rigs.register('station_minisub', function (spec, ctx) {
      var moor = spec.moored_p || spec.moored || spec.p, R = spec.loop_r || 40, hummed = -99;
      function sub(pen, f, t) {
        pen.part(f, 'sph', [0, 0, 0], [3.6, 3.4, 7.0], YELLOW);
        pen.part(f, 'sph', [0, 0.6, 2.4], [2.2, 2.0, 2.2], '#9fd8ff', { m: 'glass', a: 0.5 });
        pen.part(f, 'box', [0, 2.0, -0.6], [1.0, 1.4, 2.0], YELLOW);
        pen.part(child(f, [0, 0, -3.6], 0, 0, t * 12), 'box', [0, 0, 0], [2.4, 0.3, 0.2], '#3a3a40');
        pen.part(f, 'sph', [0.9, -0.6, 3.2], [0.6, 0.6, 0.6], '#fff4c8', { m: 'neon' });
        pen.part(f, 'sph', [-0.9, -0.6, 3.2], [0.6, 0.6, 0.6], '#fff4c8', { m: 'neon' });
      }
      return {
        radius: R + 80,
        at: spec.p,
        draw: function (pen, t) {
          var c = t % 70;
          if (c < 30) {
            sub(pen, frame([moor[0], moor[1] + Math.sin(t * 1.1) * 0.15, moor[2]], 0, 1), t * 0.2);
          } else {
            var u = (c - 30) / 40, a = u * TAU;
            var dive = Math.min(1, u * 6, (1 - u) * 6);
            var x = moor[0] + Math.sin(a) * R, z = moor[2] - R + Math.cos(a) * R;
            var y = moor[1] - dive * 2 + dive * 6;
            sub(pen, frame([x, y, z], a + Math.PI / 2, 1), t);
            if (ctx.sound && t - hummed > 8 && viewerNear(ctx, [x, y, z], 40)) { hummed = t; ctx.sound('wd_station_sub', [x, y, z], 0.6); }
          }
        }
      };
    });

    /* The sonar's screen: the sweep going round, contacts lighting up. */
    Rigs.register('station_sonar', function (spec, ctx) {
      var pinged = -99;
      return {
        radius: 30,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'cyl', [0, 0, 0], [2.6, 0.1, 2.6], '#0a2a1a', { rx: Math.PI / 2 });
          var a = t * 1.6;
          pen.part(child(f, [0, 0, 0.08], 0, 0, a), 'box', [0, 0.6, 0], [0.12, 1.2, 0.04], '#6aff8a', { m: 'neon' });
          for (var k = 0; k < 4; k++) {
            var ka = hash(k * 3) * TAU, kr = 0.4 + hash(k * 5) * 0.8;
            var lit = Math.max(0, 1 - ((a - ka) % TAU + TAU) % TAU);
            pen.part(f, 'box', [Math.sin(ka) * kr, Math.cos(ka) * kr, 0.1], [0.14, 0.14, 0.04], '#8aff9a', { m: 'neon', a: 0.2 + lit * 0.8 });
          }
          if (ctx.sound && t - pinged > 3.9 && viewerNear(ctx, spec.p, 18)) { pinged = t; ctx.sound('wd_sonar_ping', spec.p, 0.5); }
        }
      };
    });

    /* The reactor: its core glowing through its ports, pulsing; in a quake
       it flickers. */
    Rigs.register('station_reactor', function (spec, ctx) {
      var hummed = -99;
      return {
        radius: 40,
        draw: function (pen, t) {
          var q = quake(ctx);
          var glow = 0.5 + 0.3 * Math.sin(t * 2.4) + (q ? (Math.sin(t * 30) > 0.3 ? 0.3 : -0.3) : 0);
          for (var k = 0; k < 6; k++) {
            var a = k * Math.PI / 3;
            pen.part(Z0, 'box', [spec.p[0] + Math.cos(a) * 3.52, spec.p[1], spec.p[2] + Math.sin(a) * 3.52], [0.12, 2.4, 1.2], '#6affd8', { m: 'neon', a: Math.max(0.15, glow), ry: -a });
          }
          pen.part(Z0, 'cyl', [spec.p[0], spec.p[1] + 3.6, spec.p[2]], [2.0, 0.4, 2.0], '#6affd8', { m: 'neon', a: Math.max(0.2, glow) });
          if (ctx.sound && t - hummed > 4 && viewerNear(ctx, spec.p, 24)) { hummed = t; ctx.sound('wd_station_hum', spec.p, 0.5); }
        }
      };
    });

    /* Little fish in the lab's tanks. */
    Rigs.register('station_tanks', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          pts.forEach(function (p, i) {
            for (var k = 0; k < 4; k++) {
              var a = t * (0.6 + k * 0.2) + k * 1.6 + i;
              var f = frame([p[0] + Math.sin(a * 0.7) * 0.5, p[1] + Math.sin(t + k) * 1.0, p[2] + Math.cos(a) * 1.8], a + Math.PI / 2, 1);
              fish(pen, f, ['#f2c83a', '#e8783a', '#3a8ae8', '#e85a8a'][(i + k) % 4], 0.4);
            }
          });
        }
      };
    });

    /* Two divers in their brass helmets walking their circuit of the
       station, a lamp each. */
    Rigs.register('station_divers', function (spec) {
      var path = spec.path || [spec.p, spec.p];
      // in the brass helmet and its corselet, a lamp in the hand
      var SUIT = { hat: W.HATS.diving, wear: [W.WEAR.corselet('#c89a3a')], hold: W.PROPS.lantern };
      var total = 0;
      for (var i = 0; i < path.length; i++) {
        var a0 = path[i], b0 = path[(i + 1) % path.length];
        total += Math.hypot(b0[0] - a0[0], b0[2] - a0[2]);
      }
      function at(u) {
        u = ((u % 1) + 1) % 1;
        var n = path.length, seg = u * n, k = Math.floor(seg), f = seg - k;
        var a = path[k % n], b = path[(k + 1) % n];
        return [a[0] + (b[0] - a[0]) * f, a[1], a[2] + (b[2] - a[2]) * f, Math.atan2(b[0] - a[0], b[2] - a[2])];
      }
      return {
        radius: 140,
        at: spec.p,
        draw: function (pen, t) {
          for (var d = 0; d < 2; d++) {
            var q = at(t * 0.008 + d * 0.5);
            if (pen.away(q) > 120) continue;
            // the heavy, slow tread of a man in lead boots, the stride
            // matched to the ground he covers round the circuit
            var walked = (t * 0.008 + d * 0.5) * total;
            var o = mix(W.pose('walk', walked / 1.6 * Math.PI, 0.42), SUIT, { t: t, lean: 0.14, nod: 0.1 });
            o.ra = -0.7; o.rx = 0.15;
            person(pen, frame([q[0], q[1], q[2]], q[3], 1), o);
            if (pen.near) {
              var u = (t * 0.6 + d) % 1;
              pen.part(Z0, 'sph', [q[0], q[1] + 7 + u * 6, q[2]], [0.4, 0.4, 0.4], '#e8f6ff', { a: 0.6 * (1 - u), m: 'glass' });
            }
          }
        }
      };
    });

    /* An octopus at the lip of the trench: an arm comes up over the edge,
       feels about, and goes back down. */
    Rigs.register('station_octopus', function (spec, ctx) {
      return {
        radius: 70,
        draw: function (pen, t) {
          var c = t % 26, up = c < 10 ? Math.sin(c / 10 * Math.PI) : 0;
          if (up <= 0.01) return;
          for (var arm = 0; arm < 3; arm++) {
            var f = frame([spec.p[0] + arm * 4.0, spec.p[1], spec.p[2] - arm], arm, 1);
            for (var k = 0; k < 8; k++) {
              f = child(f, [0, k ? 1.4 : 0, 0], -0.25 * up + Math.sin(t * 1.5 + k * 0.6 + arm) * 0.12, 0, Math.sin(t + arm) * 0.1);
              pen.part(f, 'box', [0, 0.7, 0], [0.9 - k * 0.08, 1.5, 0.9 - k * 0.08], k % 2 ? '#a83a4a' : '#c84a5a');
            }
          }
        }
      };
    });

    /* A giant clam, opening and closing; a pearl inside. */
    Rigs.register('station_clam', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var open = 0.2 + 0.5 * Math.max(0, Math.sin(t * 0.4));
          var f = frame(spec.p, 0.4, 1);
          pen.part(f, 'box', [0, 0.6, 0], [4.0, 1.2, 3.0], '#6a7a9a');
          pen.part(child(f, [0, 1.2, -1.4], -open, 0, 0), 'box', [0, 0.5, 1.4], [4.0, 1.0, 3.0], '#7a8aaa');
          pen.part(f, 'sph', [0, 1.5, 0.2], [0.8, 0.8, 0.8], '#f2f0f8', { m: 'metal' });
        }
      };
    });

    /* Crabs sidling along the sand. */
    Rigs.register('station_crabs', function (spec) {
      var path = spec.path || [spec.p, spec.p];
      return {
        radius: 60,
        at: spec.p,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 3; i++) {
            var u = (Math.sin(t * 0.15 + i * 2.1) + 1) / 2;
            var x = path[0][0] + (path[1][0] - path[0][0]) * u, z = path[0][2] + (path[1][2] - path[0][2]) * u + i * 2;
            var f = frame([x, path[0][1], z], 0, 1);
            pen.part(f, 'box', [0, 0.35, 0], [1.4, 0.5, 1.0], '#d85a3a');
            for (var s = -1; s <= 1; s += 2) {
              pen.part(f, 'box', [s * 0.9, 0.5, 0.6], [0.5, 0.3, 0.5], '#e86a4a');
              pen.part(f, 'box', [s * 0.9, 0.2, -0.2 + Math.sin(t * 12 + i) * 0.1], [0.6, 0.1, 0.1], '#c84a2a');
            }
          }
        }
      };
    });

    /* A sea turtle paddling round the station. */
    Rigs.register('station_turtle', function (spec) {
      var R = spec.r || 50;
      return {
        radius: R + 60,
        draw: function (pen, t) {
          var a = -t * 0.05;
          var f = frame([spec.p[0] + Math.cos(a) * R, spec.p[1] + Math.sin(t * 0.3) * 3, spec.p[2] + Math.sin(a) * R], a - Math.PI / 2, 1.2);
          var flap = Math.sin(t * 1.8) * 0.5;
          pen.part(f, 'sph', [0, 0, 0], [3.0, 1.2, 3.6], '#5a6a3a');
          pen.part(f, 'sph', [0, 0, 2.2], [1.0, 0.8, 1.2], '#8a9a6a');
          pen.part(child(f, [1.4, 0, 1.0], 0, flap, 0), 'box', [1.0, 0, 0], [2.0, 0.2, 0.8], '#8a9a6a');
          pen.part(child(f, [-1.4, 0, 1.0], 0, -flap, 0), 'box', [-1.0, 0, 0], [2.0, 0.2, 0.8], '#8a9a6a');
        }
      };
    });

    /* The Corazon's strongbox in her hold, burst open, gold glinting. */
    Rigs.register('station_treasure', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var f = frame(spec.p, 0.3, 1);
          pen.part(f, 'box', [0, 0.8, 0], [3.0, 1.6, 2.0], '#5a3a1a');
          pen.part(child(f, [0, 1.6, -1.0], -1.1, 0, 0), 'box', [0, 0.1, 1.0], [3.0, 0.2, 2.0], '#5a3a1a');
          for (var k = 0; k < 7; k++) {
            pen.part(f, 'cyl', [(k % 4 - 1.5) * 0.6, 1.7 + Math.floor(k / 4) * 0.15, (k % 3 - 1) * 0.5], [0.5, 0.1, 0.5], '#f2c83a', { m: 'metal' });
          }
          if (pen.near) {
            var g = Math.max(0, Math.sin(t * 3));
            pen.part(f, 'box', [0.4, 2.2, 0.2], [0.3 * g, 0.3 * g, 0.3 * g], '#ffffff', { m: 'neon', a: g });
          }
        }
      };
    });

    /* The floodlights' beams on the sand, swinging (and wild in a quake). */
    Rigs.register('station_searchlights', function (spec, ctx) {
      var pts = spec.pts || [];
      return {
        radius: 200,
        at: spec.p,
        draw: function (pen, t) {
          var q = quake(ctx) ? 3 : 1;
          pts.forEach(function (p, i) {
            var a = Math.sin(t * 0.3 * q + i * 1.7) * 0.8 + i * 1.57;
            var x = p[0] + Math.cos(a) * 9, z = p[2] + Math.sin(a) * 9;
            pen.part(Z0, 'cyl', [x, 0.06, z], [9, 0.04, 9], '#fff4c8', { m: 'neon', a: 0.18 });
          });
        }
      };
    });
  }

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('wd_station_whale', function (vol) {
      this.tone({ type: 'sine', freq: 180, freqEnd: 420, dur: 1.6, gain: 0.05 * vol });
      this.later(1500, function () { this.tone({ type: 'sine', freq: 400, freqEnd: 160, dur: 2.0, gain: 0.04 * vol }); });
    });
    GA.register('wd_station_sub', function (vol) {
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 76, dur: 2.0, gain: 0.03 * vol });
      this.noise({ filter: 'lowpass', freq: 300, dur: 1.8, gain: 0.05 * vol });
    });
    GA.register('wd_station_hum', function (vol) {
      this.tone({ type: 'sine', freq: 60, dur: 3.0, gain: 0.05 * vol });
      this.tone({ type: 'sine', freq: 120, dur: 3.0, gain: 0.02 * vol });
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

    Intro.register('wd_station', {
      name: 'Thalassa Deep',
      tagline: 'Forty fathoms down, a day from the surface, twelve scientists in a steel bubble on the sea floor -- and one of them has a knife.',
      accent: '#6ad8ff',
      cues: [[0.2, 'wd_station_hum', 0.6], [1.0, 'wd_sonar_ping', 0.7], [2.4, 'wd_station_whale', 0.7],
             [4.2, 'wd_sting', 0.5]],
      tagY: 250, tagAt: 4.0,
      setup: function (r) {
        var d = { bubbles: [], fish: [], rays: [] };
        for (var i = 0; i < 60; i++) d.bubbles.push([between(r, 0, VW), between(r, 0, VH), between(r, 0.5, 1.5)]);
        for (var k = 0; k < 40; k++) d.fish.push([between(r, 0, 1), between(r, 200, 600), between(r, 0, 6)]);
        for (var j = 0; j < 7; j++) d.rays.push([between(r, 100, 1500), between(r, 40, 120)]);
        return d;
      },
      draw: function (ctx, t, d) {
        var g = ctx.createLinearGradient(0, 0, 0, VH);
        g.addColorStop(0, '#1a6a9a'); g.addColorStop(0.5, '#0a3a5a'); g.addColorStop(1, '#021420');
        ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
        additive(ctx, function () {
          d.rays.forEach(function (r, i) {
            ctx.fillStyle = rgba('#bfe8ff', 0.06 + 0.03 * Math.sin(t + i));
            ctx.beginPath(); ctx.moveTo(r[0], 0); ctx.lineTo(r[0] + r[1], 0); ctx.lineTo(r[0] + r[1] * 3, VH); ctx.lineTo(r[0] + r[1] * 1.5, VH); ctx.fill();
          });
        });
        // the station comes up out of the gloom as the camera sinks to it
        var sink = outCubic(seg(t, 0, 4.0));
        ctx.save();
        ctx.translate(0, lerp(-180, 0, sink));
        ctx.fillStyle = '#c8b888'; ctx.fillRect(0, 780, VW, 200);
        ctx.fillStyle = '#5a5e66';
        [[420, 700], [700, 700], [900, 700], [1180, 700]].forEach(function (l) { ctx.fillRect(l[0], l[1], 16, 90); });
        ctx.fillStyle = '#d8dce0';
        roundRect(ctx, 300, 600, 340, 110, 30); ctx.fill();
        roundRect(ctx, 960, 600, 340, 110, 30); ctx.fill();
        roundRect(ctx, 640, 540, 320, 170, 40); ctx.fill();
        ctx.fillStyle = 'rgba(159,216,255,0.35)';
        ctx.beginPath(); ctx.arc(800, 540, 120, Math.PI, 0); ctx.fill();
        ctx.fillStyle = '#e8783a'; ctx.fillRect(300, 640, 340, 10); ctx.fillRect(960, 640, 340, 10); ctx.fillRect(640, 600, 320, 12);
        for (var w = 0; w < 14; w++) {
          var px = 330 + w * 70;
          ctx.fillStyle = rgba('#ffe8a8', 0.7 + 0.3 * Math.sin(t * 3 + w));
          ctx.beginPath(); ctx.arc(px, 670, 9, 0, TAU); ctx.fill();
        }
        ctx.strokeStyle = '#2a2a30'; ctx.lineWidth = 4;
        ctx.beginPath(); ctx.moveTo(800, 420); ctx.lineTo(800, -200); ctx.stroke();
        // the sub nosing out of the moon pool
        var sx = lerp(820, 1500, seg(t, 1.5, 6.5));
        ctx.fillStyle = '#f2c83a'; ctx.beginPath(); ctx.ellipse(sx, 760, 60, 26, 0, 0, TAU); ctx.fill();
        ctx.fillStyle = 'rgba(159,216,255,0.6)'; ctx.beginPath(); ctx.arc(sx + 34, 752, 14, 0, TAU); ctx.fill();
        additive(ctx, function () { dot(ctx, '#fff4c8', sx + 70, 764, 80, 0.3); });
        ctx.restore();
        // fish, bubbles
        d.fish.forEach(function (f, i) {
          var x = ((f[0] * VW + t * (60 + (i % 5) * 20)) % (VW + 100)) - 50;
          ctx.fillStyle = ['#f2c83a', '#3a8ae8', '#e8783a'][i % 3];
          ctx.beginPath(); ctx.ellipse(x, f[1] + Math.sin(t * 2 + f[2]) * 6, 10, 5, 0, 0, TAU); ctx.fill();
        });
        ctx.fillStyle = 'rgba(230,246,255,0.5)';
        d.bubbles.forEach(function (b) {
          var y = (b[1] - t * 120 * b[2] + VH * 3) % VH;
          ctx.beginPath(); ctx.arc(b[0] + Math.sin(t * 2 + b[2]) * 8, y, 3 * b[2], 0, TAU); ctx.fill();
        });
      },
      title: function (ctx, t, d, run) {
        // the title on a diver's slate, stencilled, clipped to a lanyard
        var at = 3.0, into = seg(t, at, at + 0.6);
        if (into <= 0) return;
        var k = outBack(into, 1.3);
        ctx.save();
        ctx.translate(800, 640 + (1 - k) * 420);
        ctx.rotate(0.03 + wobble(t, at + 0.6, 0.03, 8, 3));
        ctx.globalAlpha = run.alpha;
        ctx.fillStyle = '#e8e4d8'; roundRect(ctx, -460, -116, 920, 232, 18); ctx.fill();
        ctx.strokeStyle = '#e8783a'; ctx.lineWidth = 10; roundRect(ctx, -446, -102, 892, 204, 12); ctx.stroke();
        ctx.fillStyle = '#3a3a40'; ctx.beginPath(); ctx.arc(-420, -86, 10, 0, TAU); ctx.fill();
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        var name = (run.info.name || 'Thalassa Deep').toUpperCase();
        var size = fitSize(ctx, name, 'bold #px "Courier New", monospace', 80, 760, 0.04);
        ctx.font = 'bold ' + size + 'px "Courier New", monospace';
        ctx.fillStyle = '#1e3a5a'; ctx.fillText(name, 0, -6);
        ctx.font = 'bold 22px "Courier New", monospace'; ctx.fillStyle = '#e8783a';
        ctx.fillText('UNDERSEA RESEARCH STATION  ~  240 FT  ~  1964', 0, 64);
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
    var HELMET = [{ t: 'sph', p: [0, 5.4, 0], s: [2.6, 2.6, 2.6], c: '#c89a3a', m: 'metal' },
                  { t: 'cyl', p: [0, 5.4, 1.25], s: [1.2, 0.12, 1.2], c: '#9fd8ff', m: 'glass', a: 0.6, r: [Math.PI / 2, 0, 0] }];
    /* The observation dome: the sea all round, a whale going over, the body
       of the station's diver at the foot of the telescope, the murderer
       slipping down the stair, a scientist frozen with her clipboard. */
    Thumbs.registerWorld('wd_station', {
      sky: { top: '#021018', horizon: '#0a4a6a', sun: [0.2, 0.9, 0.3], clouds: 0, tint: '#7ad8ff' },
      camera: [[16, 11, 16], [-2, 4, -2], 54],
      build: function (parts, k) {
        k.box([0, -0.3, 0], [32, 0.6, 32], '#2a3a4a', { dec: 'station_deck', dw: 1 });
        k.shape('sph', [0, 0, 0], [32, 28, 32], '#9fd8ff', { m: 'glass', a: 0.16 });
        for (var r = 0; r < 8; r++) {
          var a = r * Math.PI / 4;
          k.box([Math.cos(a) * 15.5, 5, Math.sin(a) * 15.5], [0.5, 10, 0.5], '#6a727c', { m: 'metal' });
        }
        k.box([0, -30, 0], [400, 1, 400], '#c8b888');
        for (var f = 0; f < 30; f++) {
          var fx = Math.cos(f * 2.1) * (20 + f), fz = Math.sin(f * 2.1) * (20 + f);
          k.box([fx, 4 + (f % 7), fz], [0.5, 0.9, 1.6], ['#f2c83a', '#3a8ae8', '#e8783a'][f % 3]);
        }
        k.box([-20, 22, -40], [10, 8, 30], '#3a4a5a');
        k.box([-20, 19.6, -40], [8, 2, 26], '#c8ccd0');
        // a rail, the stair's well, armchairs, the telescope
        k.box([4, 1.6, 0], [0.5, 3.2, 12], '#f2c83a');
        k.box([7, -2, 0], [6, 4, 12], '#1a2a3a');
        [[-10, 6], [-8, -8], [8, 10]].forEach(function (c) { k.box([c[0], 1.0, c[1]], [2.2, 2.0, 2.2], '#2a6a8a'); });
        k.shape('cyl', [-6, 2.4, 4], [0.3, 4.8, 0.3], '#6a727c', { m: 'metal' });
        k.shape('cyl', [-6, 5.0, 4.6], [0.8, 2.4, 0.8], '#c89a3a', { m: 'metal', r: [1.2, 0, 0] });
        k.attach(-3, 0.08, 1, 2.2, [
          { t: 'box', p: [0, 0.5, 0], s: [2.0, 1.0, 2.6], c: '#b8a878' },
          { t: 'sph', p: [0, 0.9, 2.3], s: [2.2, 2.2, 2.2], c: '#c89a3a', m: 'metal' },
          { t: 'box', p: [1.45, 0.4, 0.4], s: [0.9, 0.8, 2.4], c: '#b8a878' },
          { t: 'box', p: [-1.45, 0.4, 0.2], s: [0.9, 0.8, 2.4], c: '#b8a878' },
          { t: 'box', p: [0.55, 0.42, -2.55], s: [0.95, 0.85, 2.6], c: '#b8a878' },
          { t: 'box', p: [-0.55, 0.42, -2.55], s: [0.95, 0.85, 2.6], c: '#b8a878' },
          { t: 'cyl', p: [0.8, 0.03, 1.2], s: [2.4, 0.04, 1.8], c: '#6a0a12' }]);
        k.player(6, -6, 2.6, { y: -1.6, anim: 'run', time: 0.3, holding: KNIFE, face: 'face_angry' });
        k.player(-9, -3, 1.0, { anim: 'idle', time: 0.2, holding: null, wear: HELMET });
        k.player(2, 9, -2.8, { anim: 'idle', time: 0.6, holding: null });
      }
    });
  }
})(window);
