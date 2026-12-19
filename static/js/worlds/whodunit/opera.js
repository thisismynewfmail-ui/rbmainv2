/* The Paragon Opera House (app/game/maps/events/whodunit/opera.py): its
   painted surfaces, its moving scenery, its arrival and its picture.

   Rigs (all opera_*): the great chandelier (it shivers at a shot), the house
   curtain's swags, the ballet rehearsing on the boards, the flies (painted
   cloths going up and down, the counterweights the other way), sandbags
   swinging on the fly galleries, the stage lift in the trap room, the
   Phantom's boat on the cellar lake and his organ (it plays when somebody
   comes near), the mask in Box Five (it is never there when you get close),
   the carriage round the square, skaters on the frozen fountain, pigeons
   on the roof that go up when anybody comes, the gas lamps, the thunder
   sheet and the wind machine, the seamstresses' machines, the prompt
   desk's cue lights, rats in the cellar and the follow spot's lamp in the
   gods (it turns to wherever the spot is). */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    // marble squares, cream and rose, veined, a black diamond at the joins
    paint('opera_marble', function (ctx) {
      for (var i = 0; i < 2; i++) {
        for (var j = 0; j < 2; j++) {
          ctx.fillStyle = (i + j) % 2 ? '#e8dcc8' : '#f4ece0';
          ctx.fillRect(i * 64, j * 64, 64, 64);
          ctx.strokeStyle = 'rgba(160,130,110,0.35)'; ctx.lineWidth = 1.5;
          ctx.beginPath(); ctx.moveTo(i * 64 + 6, j * 64 + 50); ctx.quadraticCurveTo(i * 64 + 30, j * 64 + 20, i * 64 + 58, j * 64 + 30);
          ctx.stroke();
        }
      }
      ctx.fillStyle = '#2a2420';
      [[64, 64], [0, 0], [128, 0], [0, 128], [128, 128], [64, 0], [0, 64], [128, 64], [64, 128]].forEach(function (p) {
        ctx.beginPath(); ctx.moveTo(p[0], p[1] - 9); ctx.lineTo(p[0] + 9, p[1]); ctx.lineTo(p[0], p[1] + 9);
        ctx.lineTo(p[0] - 9, p[1]); ctx.closePath(); ctx.fill();
      });
      ctx.strokeStyle = '#b89040'; ctx.lineWidth = 2;
      ctx.strokeRect(1, 1, 126, 126);
    });
    // herringbone parquet
    paint('opera_parquet', function (ctx) {
      ctx.fillStyle = '#7a5432'; ctx.fillRect(0, 0, 128, 128);
      for (var r = -2; r < 10; r++) {
        for (var c = 0; c < 8; c++) {
          var x = c * 16, y = r * 16 + (c % 2) * 8;
          ctx.fillStyle = ['#8a6238', '#7a5430', '#94683c', '#6e4a2a'][(r * 3 + c) % 4];
          ctx.save(); ctx.translate(x + 8, y + 8); ctx.rotate(c % 2 ? 0.785 : -0.785);
          ctx.fillRect(-11, -3.5, 22, 7);
          ctx.strokeStyle = 'rgba(40,24,12,0.5)'; ctx.lineWidth = 1; ctx.strokeRect(-11, -3.5, 22, 7);
          ctx.restore();
        }
      }
    });
    // tonight's bill: the opera, the masks, the date
    paint('opera_poster', function (ctx) {
      ctx.fillStyle = '#efe0b8'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#8a1a24'; ctx.fillRect(6, 6, 116, 30);
      ctx.fillStyle = '#efe0b8'; ctx.font = 'bold 15px Georgia'; ctx.textAlign = 'center';
      ctx.fillText('LA NUIT', 64, 22); ctx.font = 'bold 10px Georgia'; ctx.fillText('ROUGE', 64, 33);
      ctx.fillStyle = '#2a1a10';
      ctx.beginPath(); ctx.ellipse(48, 70, 14, 18, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#f2ead8';
      ctx.beginPath(); ctx.ellipse(80, 70, 14, 18, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#efe0b8';
      ctx.fillRect(41, 64, 5, 3); ctx.fillRect(51, 64, 5, 3);
      ctx.fillStyle = '#2a1a10';
      ctx.fillRect(73, 64, 5, 3); ctx.fillRect(83, 64, 5, 3);
      ctx.beginPath(); ctx.arc(80, 80, 5, 0, Math.PI); ctx.fill();
      ctx.strokeStyle = '#efe0b8'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(48, 84, 5, Math.PI, 0); ctx.stroke();
      ctx.fillStyle = '#8a1a24'; ctx.font = 'bold 11px Georgia';
      ctx.fillText('PARAGON', 64, 108); ctx.font = '9px Georgia'; ctx.fillText('CE SOIR  20 H', 64, 120);
    });
    // the ceiling: a ring of painted figures in flying colours
    paint('opera_ceiling', function (ctx) {
      ctx.fillStyle = '#2a4a8a'; ctx.fillRect(0, 0, 128, 128);
      var cols = ['#e84a3a', '#f2c230', '#3aa04a', '#e87ac8', '#f2f0ea', '#3a8ae8'];
      for (var k = 0; k < 12; k++) {
        var a = k * TAU / 12;
        ctx.fillStyle = cols[k % cols.length];
        ctx.beginPath();
        ctx.ellipse(64 + Math.cos(a) * 40, 64 + Math.sin(a) * 40, 16, 9, a, 0, TAU);
        ctx.fill();
      }
      ctx.strokeStyle = '#d8b040'; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.arc(64, 64, 22, 0, TAU); ctx.stroke();
      ctx.beginPath(); ctx.arc(64, 64, 60, 0, TAU); ctx.stroke();
    });
    // a painted wing flat: trees in a moonlit garden
    paint('opera_trees', function (ctx) {
      ctx.fillStyle = '#1e3248'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#3a6a3a';
      for (var k = 0; k < 4; k++) {
        ctx.beginPath(); ctx.arc(20 + k * 30, 40 + (k % 2) * 16, 26, 0, TAU); ctx.fill();
      }
      ctx.fillStyle = '#4a2e1e'; ctx.fillRect(56, 60, 14, 68);
      ctx.fillStyle = '#5a8a4a';
      ctx.beginPath(); ctx.arc(64, 40, 24, 0, TAU); ctx.fill();
    });
    // the cloth on the paint frame: a moonlit lake and a castle
    paint('opera_backdrop', function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, '#1a2a5a'); g.addColorStop(0.6, '#4a5a8a'); g.addColorStop(1, '#2a3a5a');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#f4f0d8'; ctx.beginPath(); ctx.arc(96, 28, 12, 0, TAU); ctx.fill();
      ctx.fillStyle = '#2a2a3a';
      ctx.fillRect(20, 50, 30, 40); ctx.fillRect(26, 34, 8, 18); ctx.fillRect(40, 40, 8, 14);
      ctx.fillStyle = '#ffd88a'; ctx.fillRect(30, 60, 4, 6); ctx.fillRect(40, 70, 4, 6);
      ctx.fillStyle = '#3a4a7a'; ctx.fillRect(0, 92, 128, 36);
      ctx.strokeStyle = 'rgba(244,240,216,0.5)';
      for (var k = 0; k < 6; k++) { ctx.beginPath(); ctx.moveTo(80 + k * 4, 96 + k * 5); ctx.lineTo(110 - k * 3, 96 + k * 5); ctx.stroke(); }
    });
  }

  // ================================================================ rigs
  var Rigs = global.Rigs, W = global.WdRig;
  if (Rigs && W) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash;
    var person = W.person, flame = W.flame, along = W.along, dist = W.dist, mix = W.mix;
    var HATS = W.HATS, WEAR = W.WEAR;
    var GILT = '#d8b040', VELVET = '#8a1a24', IVORY = '#f4ecd8';
    function playersNear(ctx, p, r) {
      var list = ctx.players ? ctx.players() : [];
      for (var i = 0; i < list.length; i++) if (dist(list[i].pos, p) < r) return list[i];
      return null;
    }
    function viewerNear(ctx, p, r) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && dist(v.eye, p) < r);
    }
    function twistOn(ctx) {
      var tw = ctx.twist ? ctx.twist() : null;
      return !!(tw && tw.on);
    }

    /* The great chandelier: tiers of crystal round its candles, swaying a
       little on its chain, the crystals catching the light in turn.  A shot
       in the house sets it swinging; in the overture its candles burn low. */
    Rigs.register('opera_chandelier', function (spec, ctx) {
      var drop = spec.drop || 10, kick = 0;
      return {
        radius: 40,
        update: function (dt) { kick = Math.max(0, kick - dt * 0.25); },
        event: function (kind) { if (kind === 'shot' || kind === 'body') kick = Math.min(1, kick + 0.7); },
        draw: function (pen, t) {
          var dim = twistOn(ctx) ? 0.35 : 1;
          var sway = Math.sin(t * 0.6) * 0.02 + Math.sin(t * 4.2) * 0.12 * kick;
          var top = frame(spec.p, t * 0.05, 1);
          var f = child(top, [0, 0, 0], sway, 0, Math.cos(t * 0.5) * 0.015 + Math.cos(t * 3.7) * 0.08 * kick);
          pen.part(f, 'cyl', [0, -drop * 0.25, 0], [0.3, drop * 0.5, 0.3], '#3a3020', { m: 'metal' });
          var tiers = [[7.0, -drop * 0.55, 12], [5.2, -drop * 0.75, 10], [3.4, -drop * 0.9, 8]];
          tiers.forEach(function (tier, ti) {
            var R = tier[0], y = tier[1], n = tier[2];
            pen.part(f, 'torus', [0, y, 0], [R * 2, 0.5, R * 2], GILT, { m: 'metal' });
            for (var k = 0; k < n; k++) {
              var a = k * TAU / n + ti * 0.3;
              var x = Math.cos(a) * R, z = Math.sin(a) * R;
              var glint = 0.5 + 0.5 * Math.sin(t * 3 + k * 1.7 + ti);
              pen.part(f, 'box', [x, y - 1.0, z], [0.3, 1.4, 0.3], '#e8f4ff', { m: 'glass', a: 0.5 + 0.4 * glint });
              pen.part(f, 'cyl', [x, y + 0.6, z], [0.3, 0.8, 0.3], IVORY);
              pen.part(f, 'cone', [x, y + 1.25, z], [0.3, 0.5 * dim + 0.1, 0.3], '#ffd27a', { m: 'neon' });
            }
          });
          pen.part(f, 'sph', [0, -drop - 0.6, 0], [2.4, 2.4, 2.4], GILT, { m: 'metal' });
          pen.part(f, 'sph', [0, -drop * 0.7, 0], [9.0, 5.0, 9.0], '#ffe8b0', { m: 'neon', a: 0.07 * dim });
        }
      };
    });

    /* The house curtain drawn up in swags either side of the arch, its
       folds stirring, the gold fringe; at the end of a case it comes down. */
    Rigs.register('opera_curtain', function (spec, ctx) {
      var w = spec.w || 40, h = spec.h || 19.5;
      var shut = 0;
      return {
        radius: w,
        update: function (dt) {
          var r = ctx.round ? ctx.round() : null;
          var want = r && r.phase === 'intermission' ? 1 : 0;
          shut += (want - shut) * Math.min(1, dt * 0.8);
        },
        draw: function (pen, t) {
          // each half in folds from the arch's side toward the middle: open,
          // gathered into the outer third and swagged up; shut, hanging full
          var f = frame(spec.p, spec.yaw || 0, 1);
          var folds = 10, half = w / 2;
          var reach = 0.32 + 0.68 * shut;
          for (var side = -1; side <= 1; side += 2) {
            for (var k = 0; k < folds; k++) {
              var u = (k + 0.5) / folds;
              var x = side * half * (1 - u * reach);
              var len = h * (1 - u * 0.55 * (1 - shut));
              var ripple = Math.sin(t * 1.3 + k * 0.9 + side) * 0.15;
              var width = half * reach / folds * 1.15;
              pen.part(f, 'box', [x, -len / 2, ripple], [width, len, 0.5 + (k % 2) * 0.3],
                       k % 2 ? VELVET : '#7a1420');
              pen.part(f, 'box', [x, -len - 0.2, ripple], [width, 0.4, 0.8], GILT, { m: 'metal' });
            }
          }
        }
      };
    });

    /* The ballet rehearsing on the boards: dancers in tutus turning
       pirouettes and running in a ring; frozen in the dark of the overture,
       caught in poses, they go on when the lights come up. */
    Rigs.register('opera_ballet', function (spec, ctx) {
      var n = spec.n || 3, R = spec.r || 7;
      var tutus = ['#f8e8f0', '#e8f0f8', '#f8f0e0', '#f0e0f8'];
      var held = 0;
      return {
        radius: R + 20,
        draw: function (pen, t) {
          if (!twistOn(ctx)) held = t;
          var tt = twistOn(ctx) ? held : t;
          for (var i = 0; i < n; i++) {
            var a = tt * 0.35 + i * TAU / n;
            var x = spec.p[0] + Math.cos(a) * R, z = spec.p[2] + Math.sin(a) * R * 0.6;
            var spin = tt * 5 + i;
            var leap = Math.max(0, Math.sin(tt * 2.2 + i)) * 0.9;
            var f = frame([x, spec.p[1], z], spin, 1);
            // a dancer in her tutu and tiara: arms up over the head, one leg
            // drawn up behind, rising onto the toes and leaping
            person(pen, f, { t: tt, hat: HATS.tiara, wear: [WEAR.tutu(tutus[i % tutus.length])],
                             la: -2.75, ra: -2.6, lx: 0.32, rx: 0.32, ll: Math.sin(tt * 4 + i) * 0.35, rl: 0.95, rk: 0.8,
                             bob: leap + 0.12, nod: -0.1, tilt: Math.sin(tt * 2 + i) * 0.1 });
          }
        }
      };
    });

    /* The flies: painted cloths on their battens, one coming in while
       another goes out, the counterweights in the arbor running the other
       way. */
    Rigs.register('opera_flies', function (spec) {
      var zs = spec.zs || [-58, -66, -74], w = spec.w || 44;
      var top = spec.top || spec.p[1] - 3, bottom = spec.bottom || spec.p[1] - 30;
      var cloths = ['#3a5a8a', '#5a7a4a', '#8a5a3a', '#2a3a5a'];
      return {
        radius: 70,
        draw: function (pen, t) {
          zs.forEach(function (z, i) {
            // out, coming in, in, going out: each cloth in its own turn
            var ph = (t * 0.035 + i * 0.31) % 1;
            var k = ph < 0.4 ? 0 : (ph < 0.5 ? (ph - 0.4) / 0.1 : (ph < 0.9 ? 1 : 1 - (ph - 0.9) / 0.1));
            k = k * k * (3 - 2 * k);
            var y = top + (bottom - top) * k;
            var cloth = 14, lines = spec.p[1] - y;
            var f = frame([spec.p[0], y, z], 0, 1);
            pen.part(f, 'box', [0, 0, 0], [w, 0.5, 0.5], '#3a3a40', { m: 'metal' });
            pen.part(f, 'box', [0, -cloth / 2 - 0.3, 0], [w - 2, cloth, 0.12], cloths[i % cloths.length],
                     { dec: 'opera_backdrop' });
            pen.part(f, 'box', [-w / 2 + 1, lines / 2, 0], [0.1, lines, 0.1], '#c8b890');
            pen.part(f, 'box', [w / 2 - 1, lines / 2, 0], [0.1, lines, 0.1], '#c8b890');
            // its counterweight up the side wall, going the other way
            var cy = bottom - 6 + (top - bottom) * k;
            pen.part(frame([spec.p[0] + w / 2 + 3.5, cy, z], 0, 1), 'box', [0, 0, 0], [1.4, 3.0, 1.0], '#4a4a50',
                     { m: 'metal' });
          });
        }
      };
    });

    /* Sandbags swinging on their lines from the fly galleries. */
    Rigs.register('opera_sandbags', function (spec) {
      var pts = spec.pts || [spec.p];
      return {
        radius: 40,
        draw: function (pen, t) {
          pts.forEach(function (p, i) {
            var len = 5 + (i % 3) * 2.5;
            var sw = Math.sin(t * (1.3 - len * 0.05) + i * 1.7) * 0.18;
            var f = child(frame(p, 0, 1), [0, 0, 0], sw, 0, sw * 0.6);
            pen.part(f, 'box', [0, -len / 2, 0], [0.12, len, 0.12], '#c8b890');
            pen.part(f, 'box', [0, -len - 0.7, 0], [1.2, 1.6, 1.2], '#a8946a');
            pen.part(f, 'box', [0, -len + 0.15, 0], [0.5, 0.3, 0.5], '#6a5a3a');
          });
        }
      };
    });

    /* The stage lift in the trap room: its platform rising toward the trap
       with a throne on it and sinking again, the chains rattling. */
    Rigs.register('opera_lift', function (spec, ctx) {
      var travel = spec.travel || 12;
      return {
        radius: 30,
        draw: function (pen, t) {
          var ph = (t * 0.06) % 1;
          var k = ph < 0.45 ? ph / 0.45 : (ph < 0.55 ? 1 : 1 - (ph - 0.55) / 0.45);
          k = k * k * (3 - 2 * k);
          var y = spec.p[1] + 0.6 + k * travel;
          var f = frame([spec.p[0], y, spec.p[2]], 0, 1);
          pen.part(f, 'box', [0, -0.3, 0], [7.4, 0.6, 5.4], '#6a5038');
          pen.part(f, 'box', [0, 0.5, -1.0], [3.0, 1.0, 2.4], GILT, { m: 'metal' });
          pen.part(f, 'box', [0, 1.6, -1.0], [2.4, 1.2, 2.0], VELVET);
          pen.part(f, 'box', [0, 3.4, -2.0], [2.6, 4.0, 0.5], GILT, { m: 'metal' });
          for (var s = -1; s <= 1; s += 2) {
            pen.part(frame([spec.p[0] + s * 3.4, (y + spec.p[1] + travel + 2) / 2, spec.p[2]], 0, 1), 'box', [0, 0, 0],
                     [0.16, spec.p[1] + travel + 2 - y, 0.16], '#8a8a90', { m: 'metal' });
          }
        }
      };
    });

    /* The Phantom's boat on the lake under the opera: a lantern on its bow,
       gliding round and round on slow strokes, ripples behind it. */
    Rigs.register('opera_boat', function (spec) {
      var rx = spec.rx || 3, rz = spec.rz || 7;
      return {
        radius: 20,
        draw: function (pen, t) {
          var a = t * 0.12;
          var x = spec.p[0] + Math.cos(a) * rx, z = spec.p[2] + Math.sin(a) * rz;
          var yaw = Math.atan2(-Math.sin(a) * rx, Math.cos(a) * rz);
          var bob = Math.sin(t * 1.4) * 0.08;
          var f = frame([x, spec.p[1] + bob, z], yaw, 1);
          pen.part(f, 'box', [0, 0.3, 0], [2.4, 0.7, 6.0], '#2a1a12');
          pen.part(f, 'box', [0, 0.5, 2.8], [1.4, 0.9, 1.2], '#2a1a12');
          pen.part(f, 'box', [0, 0.68, 0], [2.0, 0.1, 5.4], '#4a3020');
          var stroke = Math.sin(t * 1.6);
          for (var s = -1; s <= 1; s += 2) {
            var oar = child(f, [s * 1.3, 0.9, -0.4], 0, s * (0.5 + stroke * 0.5), s * 0.7);
            pen.part(oar, 'box', [s * 1.6, 0, 0], [3.4, 0.14, 0.14], '#6a4a2a');
          }
          pen.part(f, 'box', [0, 1.6, 2.8], [0.1, 1.4, 0.1], '#2a2a2a');
          pen.part(f, 'box', [0, 2.2, 3.2], [0.5, 0.6, 0.5], '#ffc870', { m: 'neon' });
          pen.part(f, 'sph', [0, 2.2, 3.2], [2.4, 2.4, 2.4], '#ffc870', { m: 'neon', a: 0.12 });
          for (var r = 1; r < 4; r++) {
            var age = (t * 0.6 + r / 3) % 1;
            pen.part(frame([x - Math.sin(yaw) * r * 1.6, spec.p[1] - 0.05, z - Math.cos(yaw) * r * 1.6], 0, 1),
                     'cyl', [0, 0, 0], [1 + age * 3, 0.04, 1 + age * 3], '#a8c8d0', { a: 0.4 * (1 - age) });
          }
        }
      };
    });

    /* Candelabras under the lake: when anybody comes down to the water they
       rise out of it, dripping, their candles catching light one by one --
       and sink again when the cellar is empty. */
    Rigs.register('opera_lakecandles', function (spec, ctx) {
      var pts = spec.pts || [spec.p], up = 0;
      return {
        radius: 40,
        update: function (dt) {
          var near = playersNear(ctx, spec.p, 22) || viewerNear(ctx, spec.p, 18);
          up += ((near ? 1 : 0) - up) * Math.min(1, dt * (near ? 0.6 : 0.3));
        },
        draw: function (pen, t) {
          if (up < 0.02) return;
          pts.forEach(function (p, i) {
            var k = Math.max(0, Math.min(1, up * 1.4 - i * 0.08));
            var y = p[1] - 6 + k * 6;
            var f = frame([p[0], y, p[2]], i * 0.7, 1);
            pen.part(f, 'cyl', [0, 2.2, 0], [0.4, 4.4, 0.4], GILT, { m: 'metal' });
            pen.part(f, 'box', [0, 4.4, 0], [2.4, 0.3, 0.3], GILT, { m: 'metal' });
            [-1, 0, 1].forEach(function (dx) {
              pen.part(f, 'cyl', [dx * 1.1, 4.9 + (dx ? 0 : 0.3), 0], [0.3, 0.8, 0.3], IVORY);
              if (k > 0.9) flame(pen, Rigs.point(f, [dx * 1.1, 5.35 + (dx ? 0 : 0.3), 0]), 1, t, i * 3 + dx);
            });
            if (k < 0.98) {
              pen.part(frame([p[0], p[1] + 0.05, p[2]], 0, 1), 'cyl', [0, 0, 0], [2 + k * 3, 0.04, 2 + k * 3],
                       '#a8c8d0', { a: 0.5 * (1 - k) });
            }
          });
        }
      };
    });

    /* The Phantom's organ: its pipes glow up and down a chord when anybody
       comes near, and the notes rise off it; a sting when they are close. */
    Rigs.register('opera_organ', function (spec, ctx) {
      var n = spec.n || 9, warm = 0, played = -99;
      return {
        radius: 30,
        update: function (dt, t) {
          var near = playersNear(ctx, spec.p, 16);
          warm += ((near ? 1 : 0.15) - warm) * Math.min(1, dt * 2);
          if (near && t - played > 9 && ctx.sound) { played = t; ctx.sound('wd_opera_organ', spec.p, 1); }
        },
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var lit = Math.max(0, Math.sin(t * 2.2 - i * 0.6)) * warm;
            pen.part(frame([spec.p[0] - 3.6 + i * 0.9, spec.p[1] + 0.3, spec.p[2] - 0.5], 0, 1), 'box', [0, 0, 0],
                     [0.5, 0.3, 0.2], '#ffd27a', { m: 'neon', a: 0.3 + 0.7 * lit });
          }
          for (var k = 0; k < 4; k++) {
            var age = (t * 0.35 + k * 0.25) % 1;
            var nf = frame([spec.p[0] + Math.sin(k * 2.3 + t * 0.5) * 2.5, spec.p[1] + 2 + age * 7, spec.p[2] + 1.5],
                           Math.PI, 1);
            pen.part(nf, 'box', [0, 0, 0], [0.5, 0.36, 0.1], '#f4ecd8', { a: warm * (1 - age), m: 'neon' });
            pen.part(nf, 'box', [0.22, 0.6, 0], [0.08, 1.2, 0.08], '#f4ecd8', { a: warm * (1 - age), m: 'neon' });
          }
        }
      };
    });

    /* The mask in Box Five: a white half-mask in the dark of the box,
       turned toward whoever looks -- and gone before anybody gets close. */
    Rigs.register('opera_mask', function (spec, ctx) {
      var seen = 1;
      return {
        radius: 30,
        update: function (dt) {
          var near = viewerNear(ctx, spec.p, 14) || !!playersNear(ctx, spec.p, 9);
          seen += ((near ? 0 : 1) - seen) * Math.min(1, dt * 3);
        },
        draw: function (pen, t) {
          if (seen < 0.05) return;
          var v = ctx.viewer ? ctx.viewer() : null;
          var yaw = spec.yaw || 0;
          if (v && v.eye) yaw = Math.atan2(v.eye[0] - spec.p[0], v.eye[2] - spec.p[2]);
          var f = frame([spec.p[0], spec.p[1] + Math.sin(t * 0.7) * 0.1, spec.p[2]], yaw, 1);
          pen.part(f, 'box', [0.25, 0, 0], [0.7, 1.2, 0.2], '#f4f2ee', { a: seen });
          pen.part(f, 'box', [0.25, 0.25, 0.11], [0.3, 0.16, 0.04], '#1a1a1a', { a: seen });
          pen.part(f, 'box', [0, 0.4, -0.2], [1.3, 0.3, 1.2], '#1a1a1a', { a: seen });
          var rose = child(f, [-0.9, -0.9, 0.2], 0, 0, 0.3);
          pen.part(rose, 'box', [0, 0, 0], [0.08, 1.4, 0.08], '#2a6a2a', { a: seen });
          pen.part(rose, 'box', [0, 0.8, 0], [0.34, 0.34, 0.34], '#c8101a', { a: seen });
        }
      };
    });

    /* A carriage and pair going round the square, the horses trotting, the
       wheels turning, the lamps lit, sleigh bells on the harness. */
    Rigs.register('opera_carriage', function (spec, ctx) {
      var path = spec.path || [spec.p, spec.p];
      var len = W.pathLength(path) || 1, speed = spec.speed || 9;
      var rang = -99;
      return {
        radius: len / 2 + 30,
        at: along(path, 0.5).slice(0, 3),
        draw: function (pen, t) {
          var u = ((t * speed) % len) / len;
          var at = along(path, u);
          var f = frame([at[0], at[1], at[2]], at[3], 1);
          // the horses
          for (var s = -1; s <= 1; s += 2) {
            var h = child(f, [s * 1.3, 0, 7.5], 0, 0, 0);
            var trot = Math.sin(t * 9 + s) * 0.5;
            pen.part(h, 'box', [0, 3.0, 0], [1.4, 1.8, 4.0], s < 0 ? '#2a1a12' : '#3a2418');
            pen.part(child(h, [0, 3.6, 2.2], -0.7, 0, 0), 'box', [0, 0.8, 0.4], [0.9, 2.0, 1.0], '#2a1a12');
            pen.part(child(h, [0, 3.6, 2.2], -0.7, 0, 0), 'box', [0, 1.8, 1.0], [0.8, 0.9, 1.6], '#2a1a12');
            [[-0.5, 1.5, trot], [0.5, 1.5, -trot], [-0.5, -1.5, -trot], [0.5, -1.5, trot]].forEach(function (l) {
              pen.part(child(h, [l[0], 2.2, l[1]], l[2], 0, 0), 'box', [0, -1.1, 0], [0.4, 2.2, 0.4], '#2a1a12');
            });
          }
          // the carriage, its wheels, its lamps
          pen.part(f, 'box', [0, 3.6, 0], [4.4, 4.2, 7.0], '#1a1a24');
          pen.part(f, 'box', [0, 5.9, 0], [4.8, 0.4, 7.4], '#2a2a34');
          pen.part(f, 'box', [0, 4.6, 0], [4.5, 1.4, 3.0], '#ffd88a', { m: 'neon', a: 0.5 });
          pen.part(f, 'box', [0, 6.3, 0], [4.2, 0.4, 6.8], '#eef2f8');
          for (var w = 0; w < 4; w++) {
            var wf = child(f, [w < 2 ? -2.4 : 2.4, 1.8, w % 2 ? 2.6 : -2.6], t * speed / 1.8, 0, Math.PI / 2);
            pen.part(wf, 'cyl', [0, 0, 0], [3.6, 0.3, 3.6], '#5a1a1a');
            pen.part(wf, 'box', [0, 0, 0], [3.4, 0.32, 0.3], '#d8b040', { m: 'metal' });
          }
          for (var s2 = -1; s2 <= 1; s2 += 2) pen.part(f, 'box', [s2 * 2.5, 5.0, 3.6], [0.5, 0.8, 0.5], '#ffd27a', { m: 'neon' });
          // the coachman up on his box, his feet on the board, in his top
          // hat and muffler, the reins out to the horses' heads
          pen.part(f, 'box', [0, 5.85, 4.1], [3.0, 0.3, 1.5], '#2a2a34');
          pen.part(f, 'box', [0, 5.0, 5.15], [3.0, 0.16, 0.9], '#2a2a34');
          pen.part(f, 'box', [0, 5.4, 3.55], [3.0, 1.0, 0.2], '#1a1a24');
          var jog = Math.abs(Math.sin(t * 9)) * 0.05;
          var cm = person(pen, child(f, [0, jog, 3.95], 0, 0, 0), {
            t: t, sit: 'chair', seat: 6.0, hat: 'tophat', kit: [{ k: 'scarf', c: '#7a1a24' }],
            aimL: W.grip(1, 0.5, 0.9), aimR: W.grip(-1, -0.5, 0.9), nod: 0.05, turn: Math.sin(t * 0.3) * 0.3 });
          if (cm && pen.near) {
            for (var rs = -1; rs <= 1; rs += 2) {
              pen.rod(cm.hand[rs < 0 ? 'r' : 'l'].p, Rigs.point(f, [rs * 1.3, 5.3, 10.4]), 0.06, '#2a1a12');
            }
          }
          if (ctx.sound && pen.near && t - rang > 3) { rang = t; ctx.sound('wd_opera_bells', at, 0.5); }
        }
      };
    });

    /* Skaters on the frozen fountain, gliding figure-eights, scarves out. */
    Rigs.register('opera_skaters', function (spec) {
      var n = spec.n || 3, rx = spec.rx || 10, rz = spec.rz || 6;
      var scarves = ['#c83a3a', '#3a7ac8', '#e8c040', '#3aa04a'];
      return {
        radius: rx + 20,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = t * 0.45 + i * TAU / n;
            var x = spec.p[0] + Math.sin(a) * rx, z = spec.p[2] + Math.sin(a * 2) * rz;
            var dx = Math.cos(a) * rx, dz = 2 * Math.cos(a * 2) * rz;
            var yaw = Math.atan2(dx, dz), lean = Math.sin(a * 2) * 0.2;
            var f = child(frame([x, spec.p[1], z], yaw, 1), [0, 0, 0], 0.15, 0, lean);
            // a skater in a woolly hat, the scarf streaming out behind, the
            // arms out for balance, gliding from blade to blade
            var glide = Math.sin(t * 2.4 + i) * 0.42;
            person(pen, f, { t: t * 0.6, hat: 'beanie', hatColour: scarves[i % 4], wear: [WEAR.windscarf(scarves[(i + 2) % 4])],
                             la: -0.5, ra: 0.3, lx: 0.65, rx: 0.65, ll: glide, rl: -glide,
                             bob: -2.0 * (1 - Math.cos(glide)) * 0.9, nod: 0.05, twist: -glide * 0.3 });
          }
        }
      };
    });

    /* Pigeons on the roof, pecking at the snow -- up and away in a clatter
       when anybody comes near, back down a while later. */
    Rigs.register('opera_pigeons', function (spec, ctx) {
      var n = spec.n || 6, up = 0, cool = 0;
      var spots = [];
      for (var i = 0; i < n; i++) spots.push([(hash(i + (spec.seed || 0)) - 0.5) * 10, (hash(i * 3.7) - 0.5) * 6]);
      return {
        blocks: true,
        radius: 40,
        update: function (dt) {
          var near = playersNear(ctx, spec.p, 12);
          if (near) { cool = 8; }
          cool = Math.max(0, cool - dt);
          up += ((cool > 0 ? 1 : 0) - up) * Math.min(1, dt * (cool > 0 ? 3 : 0.5));
          if (near && up < 0.2 && ctx.sound) ctx.sound('wd_opera_flap', spec.p, 0.8);
        },
        draw: function (pen, t) {
          spots.forEach(function (s, i) {
            var a = t * 1.2 + i * TAU / n;
            var fly = up;
            var x = spec.p[0] + s[0] * (1 - fly) + Math.cos(a) * 14 * fly;
            var z = spec.p[2] + s[1] * (1 - fly) + Math.sin(a) * 14 * fly;
            var y = spec.p[1] + fly * (10 + Math.sin(t + i) * 2);
            var peck = fly > 0.3 ? 0 : Math.max(0, Math.sin(t * 5 + i * 2)) * 0.4;
            var f = frame([x, y, z], fly > 0.3 ? a + Math.PI : hash(i) * TAU, 1);
            pen.part(f, 'box', [0, 0.45, 0], [0.5, 0.5, 0.8], '#8a8a96');
            pen.part(child(f, [0, 0.8, 0.4], peck, 0, 0), 'box', [0, 0, 0.1], [0.3, 0.3, 0.36], '#5a6a7a');
            if (fly > 0.3) {
              var flap = Math.sin(t * 16 + i) * 0.8;
              pen.part(child(f, [0.25, 0.55, 0], 0, 0, -flap), 'box', [0.6, 0, 0], [1.1, 0.08, 0.5], '#9a9aa6');
              pen.part(child(f, [-0.25, 0.55, 0], 0, 0, flap), 'box', [-0.6, 0, 0], [1.1, 0.08, 0.5], '#9a9aa6');
            }
          });
        }
      };
    });

    /* Gas lamps: the flames inside the glass, flickering, a halo in the
       falling snow. */
    Rigs.register('opera_gaslamps', function (spec) {
      var pts = spec.pts || [spec.p];
      return {
        radius: 160,
        draw: function (pen, t) {
          pts.forEach(function (p, i) {
            if (pen.away(p) > 160) return;
            var k = 0.8 + 0.2 * Math.sin(t * 9 + i * 3.1) * Math.sin(t * 5.3 + i);
            pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [4.5 * k, 4.5 * k, 4.5 * k], '#ffd88a', { m: 'neon', a: 0.1 });
          });
        }
      };
    });

    /* Stage right's effects: the thunder sheet shivering in its frame and
       the wind machine's drum turning against its canvas -- hard while a
       twist is on. */
    Rigs.register('opera_thunder', function (spec, ctx) {
      return {
        radius: 25,
        draw: function (pen, t) {
          var hard = twistOn(ctx) ? 1 : 0.25;
          var f = frame(spec.p, spec.yaw || 0, 1);
          var shiver = Math.sin(t * 31) * 0.05 * hard + Math.sin(t * 2.1) * 0.03;
          pen.part(child(f, [0, 11, 0], shiver, 0, 0), 'box', [0, -4.5, 0], [4.6, 9.0, 0.08], '#9aa0a8', { m: 'metal' });
          var drum = child(frame(spec.q || spec.p, 0, 1), [0, 4.2, 0], 0, 0, t * (1 + 4 * hard));
          for (var k = 0; k < 8; k++) {
            pen.part(child(drum, [0, 0, 0], 0, 0, k * TAU / 8), 'box', [0, 1.3, 0], [0.4, 0.3, 3.0], '#8a6a42');
          }
          pen.part(drum, 'cyl', [0, 0, 0], [0.4, 3.0, 0.4], '#5a5a60', { m: 'metal', rx: Math.PI / 2 });
        }
      };
    });

    /* The costume workshop's sewing machines: needles bobbing, the wheel
       turning, the cloth creeping through. */
    Rigs.register('opera_sewing', function (spec) {
      var pts = spec.pts || [spec.p];
      return {
        radius: 30,
        draw: function (pen, t) {
          pts.forEach(function (p, i) {
            var f = frame(p, spec.yaw || 0, 1);
            pen.part(f, 'box', [0, 0.5, 0], [1.6, 1.0, 0.6], '#1a1a1e', { m: 'metal' });
            pen.part(f, 'box', [-0.6, 1.3, 0], [0.5, 0.7, 0.5], '#1a1a1e', { m: 'metal' });
            pen.part(f, 'box', [0.5, 0.1 + Math.abs(Math.sin(t * 14 + i)) * 0.3, 0], [0.06, 0.4, 0.06], '#d8dce4', { m: 'metal' });
            pen.part(child(f, [-0.95, 1.0, 0], t * 6 + i, 0, 0), 'cyl', [0, 0, 0], [0.7, 0.12, 0.7], '#c8a040',
                     { m: 'metal', rz: Math.PI / 2 });
            var feed = (t * 0.3 + i * 0.4) % 1;
            pen.part(f, 'box', [0.5 - feed * 1.2, 0.02, 0], [2.4, 0.04, 1.4], ['#8a1a2a', '#1a3a6a', '#d8b040'][i % 3]);
          });
        }
      };
    });

    /* The prompt desk's cue lights: standby, go, in turn down the row. */
    Rigs.register('opera_cuelights', function (spec) {
      var n = spec.n || 6;
      return {
        radius: 20,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var on = Math.sin(t * 1.7 + i * 1.3) > 0.2;
            pen.part(frame([spec.p[0] + i * 0.64, spec.p[1] + 0.35, spec.p[2]], 0, 1), 'box', [0, 0, 0],
                     [0.3, 0.3, 0.3], on ? '#fff0a0' : '#3a3a30', { m: on ? 'neon' : 'plastic' });
          }
        }
      };
    });

    /* Rats in the cellar, along the walls and gone round the corner. */
    Rigs.register('opera_rats', function (spec, ctx) {
      var path = spec.path || [spec.p, spec.p];
      var len = W.pathLength(path) || 1, n = spec.n || 3;
      return {
        blocks: true,
        radius: len / 2 + 10,
        at: along(path, 0.5).slice(0, 3),
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var u = ((t * 0.08 + i * 0.27) % 1);
            var back = Math.floor(t * 0.08 + i * 0.27) % 2 === 1;
            if (back) u = 1 - u;
            var at = along(path, u);
            var scurry = Math.abs(Math.sin(t * 20 + i)) * 0.06;
            var f = frame([at[0], at[1] + scurry, at[2]], at[3] + (back ? Math.PI : 0), 1);
            pen.part(f, 'box', [0, 0.25, 0], [0.45, 0.4, 0.9], '#4a4448');
            pen.part(f, 'box', [0, 0.3, 0.55], [0.3, 0.3, 0.4], '#4a4448');
            pen.part(f, 'box', [0, 0.15, -0.9], [0.08, 0.08, 0.9], '#8a6a6a');
          }
        }
      };
    });

    /* The follow spot's lamp in the gods: idle on its stand, panning a
       little; in the overture it is lit and turned on the spot. */
    Rigs.register('opera_spotlamp', function (spec, ctx) {
      var yaw = 0, pitch = 0.3;
      return {
        radius: 20,
        update: function (dt, t) {
          var snap = ctx.snap ? ctx.snap() : null;
          var ty = Math.sin(t * 0.3) * 0.5, tp = 0.35;
          if (snap && snap.sp) {
            var dx = snap.sp[0] - spec.p[0], dz = snap.sp[2] - spec.p[2], dy = snap.sp[1] - spec.p[1];
            ty = Math.atan2(dx, dz);
            tp = Math.atan2(-dy, Math.hypot(dx, dz));
          }
          yaw = Rigs.approachAngle(yaw, ty, 4, dt);
          pitch = Rigs.approach(pitch, tp, 4, dt);
        },
        draw: function (pen, t) {
          var on = twistOn(ctx);
          var base = frame([spec.p[0], spec.p[1] - 3.5, spec.p[2]], 0, 1);
          pen.part(base, 'box', [0, 0.6, 0], [0.4, 1.2, 0.4], '#2a2a30', { m: 'metal' });
          var head = child(frame(spec.p, yaw, 1), [0, -2.2, 0], pitch, 0, 0);
          pen.part(head, 'cyl', [0, 0, 0], [1.4, 3.4, 1.4], '#3a3a42', { m: 'metal', rx: Math.PI / 2 });
          pen.part(head, 'cyl', [0, 0, 1.75], [1.2, 0.12, 1.2], on ? '#fff4d0' : '#5a5a50',
                   { m: on ? 'neon' : 'glass', rx: Math.PI / 2 });
        }
      };
    });
  }

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('wd_opera_organ', function (vol) {
      // a minor chord on the great organ, swelling and dying away
      [[110, 0], [130.8, 0], [164.8, 0], [220, 0], [261.6, 400], [329.6, 400], [196, 900], [246.9, 900]].forEach(function (n) {
        this.later(n[1], function () {
          this.tone({ type: 'sawtooth', freq: n[0], dur: 1.8, gain: 0.03 * vol });
          this.tone({ type: 'square', freq: n[0] * 2, dur: 1.6, gain: 0.012 * vol });
        });
      }, this);
    });
    GA.register('wd_opera_bells', function (vol) {
      for (var i = 0; i < 4; i++) {
        this.later(i * 90, function () { this.tone({ type: 'triangle', freq: 1800 + Math.random() * 400, dur: 0.12, gain: 0.03 * vol }); });
      }
    });
    GA.register('wd_opera_flap', function (vol) {
      for (var i = 0; i < 6; i++) {
        this.later(i * 50, function () { this.noise({ filter: 'bandpass', freq: 700 + Math.random() * 500, dur: 0.06, gain: 0.08 * vol }); });
      }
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

    function facade(ctx, t, d) {
      // the snowy square at night, the opera's front lit gold
      var sky = ctx.createLinearGradient(0, 0, 0, VH);
      sky.addColorStop(0, '#080c20'); sky.addColorStop(0.65, '#2e3252'); sky.addColorStop(1, '#1a1c2a');
      ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
      // the roofs of the city behind
      ctx.fillStyle = '#141626';
      d.roofs.forEach(function (r) { ctx.fillRect(r[0], r[1], r[2], VH - r[1]); });
      // the dome and the front
      var cx = 800, base = 720;
      ctx.fillStyle = '#3a6a5e';
      ctx.beginPath(); ctx.ellipse(cx, 300, 190, 120, 0, Math.PI, 0); ctx.fill();
      ctx.fillStyle = '#d8b040'; ctx.fillRect(cx - 16, 160, 32, 30);
      ctx.fillStyle = '#c8b48a';
      ctx.fillRect(cx - 460, 300, 920, base - 300);
      ctx.fillStyle = '#b8a47a'; ctx.fillRect(cx - 480, 290, 960, 28);
      // the loggia's columns and arches, lit within
      for (var i = 0; i < 7; i++) {
        var x = cx - 360 + i * 120;
        var lit = seg(t, 0.2 + i * 0.12, 0.5 + i * 0.12);
        ctx.fillStyle = rgba('#ffcf7a', 0.25 + 0.65 * lit * (0.9 + 0.1 * Math.sin(t * 3 + i)));
        ctx.beginPath(); ctx.moveTo(x - 38, 520); ctx.lineTo(x - 38, 400); ctx.arc(x, 400, 38, Math.PI, 0); ctx.lineTo(x + 38, 520); ctx.fill();
        ctx.fillStyle = '#e8dcc0'; ctx.fillRect(x + 46, 360, 22, 170);
      }
      ctx.fillStyle = '#e8dcc0'; ctx.fillRect(cx - 382, 360, 22, 170);
      // Apollo and his lyre on the gable, glinting
      ctx.fillStyle = '#d8b040';
      ctx.fillRect(cx - 12, 228, 24, 64);
      ctx.beginPath(); ctx.arc(cx, 220, 16, 0, Math.PI * 2); ctx.fill();
      additive(ctx, function () { dot(ctx, '#fff1a8', cx + 6, 230, 40, 0.5 + 0.5 * Math.sin(t * 2.4)); });
      // the steps and the lamps
      ctx.fillStyle = '#a89470';
      for (var s = 0; s < 4; s++) ctx.fillRect(cx - 300 - s * 30, base + s * 14, 600 + s * 60, 14);
      [-340, 340].forEach(function (dx) {
        ctx.fillStyle = '#2a2018'; ctx.fillRect(cx + dx - 6, 560, 12, 170);
        additive(ctx, function () { dot(ctx, '#ffd88a', cx + dx, 556, 60, 0.9); });
        ctx.fillStyle = '#ffe8b0'; ctx.beginPath(); ctx.arc(cx + dx, 556, 12, 0, Math.PI * 2); ctx.fill();
      });
      // a carriage passing
      var px = lerp(-300, VW + 200, seg(t, 0.0, 2.6));
      ctx.fillStyle = '#0c0c14';
      ctx.fillRect(px, 760, 120, 60); ctx.fillRect(px + 130, 770, 70, 40);
      ctx.beginPath(); ctx.arc(px + 25, 830, 20, 0, Math.PI * 2); ctx.arc(px + 95, 830, 20, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#ffd88a'; ctx.fillRect(px + 10, 772, 20, 18);
    }

    function house(ctx, t, d, open) {
      // the auditorium: red and gold, tier on tier of boxes round the dark
      var g = ctx.createRadialGradient(800, 420, 60, 800, 450, 900);
      g.addColorStop(0, '#5a1018'); g.addColorStop(1, '#1a0408');
      ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
      for (var tier = 0; tier < 4; tier++) {
        var y = 160 + tier * 140;
        for (var k = 0; k < 7; k++) {
          var lx = 40 + k * 36 + tier * 6, rx = VW - 40 - k * 36 - tier * 6 - 30;
          [lx, rx].forEach(function (x, side) {
            ctx.fillStyle = '#6a0e16'; ctx.fillRect(x, y, 30, 90);
            ctx.fillStyle = '#d8b040'; ctx.fillRect(x - 2, y + 88, 34, 8);
            var lamp = 0.4 + 0.6 * Math.max(0, 1 - open * 1.4);
            ctx.fillStyle = rgba('#ffd88a', lamp * (0.7 + 0.3 * Math.sin(t * 2 + k + side)));
            ctx.fillRect(x + 12, y + 20, 6, 8);
          });
        }
      }
      // Box Five, on the left near the stage: the mask in its dark
      var maskK = seg(t, 4.3, 4.9);
      if (maskK > 0) {
        ctx.fillStyle = rgba('#000000', 0.8); ctx.fillRect(300, 300, 70, 90);
        ctx.fillStyle = rgba('#f4f2ee', maskK);
        ctx.beginPath(); ctx.ellipse(342, 336, 12, 16, 0.1, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = rgba('#000000', maskK); ctx.fillRect(338, 330, 8, 4);
        ctx.fillStyle = rgba('#c8101a', maskK);
        ctx.beginPath(); ctx.arc(320, 386 + seg(t, 4.6, 5.6) * 300, 7, 0, Math.PI * 2); ctx.fill();
      }
      // the proscenium, the curtain parting on the moonlit garden
      ctx.fillStyle = '#d8b040';
      ctx.fillRect(470, 140, 660, 40); ctx.fillRect(450, 140, 40, 620); ctx.fillRect(1110, 140, 40, 620);
      var stage = ctx.createLinearGradient(0, 180, 0, 760);
      stage.addColorStop(0, '#1a2a5a'); stage.addColorStop(1, '#4a5a8a');
      ctx.fillStyle = stage; ctx.fillRect(490, 180, 620, 580);
      ctx.fillStyle = '#f4f0d8'; ctx.beginPath(); ctx.arc(980, 280, 34, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#2a3a2a';
      for (var tr = 0; tr < 5; tr++) { ctx.beginPath(); ctx.arc(520 + tr * 140, 560, 70, 0, Math.PI * 2); ctx.fill(); }
      ctx.fillStyle = '#5a3a24'; ctx.fillRect(490, 690, 620, 70);
      // a dancer turning in the light
      if (open > 0.3) {
        var dx = 800 + Math.sin(t * 1.4) * 60;
        ctx.fillStyle = '#f8e8f0';
        ctx.beginPath(); ctx.ellipse(dx, 640, 46, 12, 0, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#f2d8e0'; ctx.fillRect(dx - 10, 580, 20, 60); ctx.fillRect(dx - 6, 650, 5, 40); ctx.fillRect(dx + 2, 650, 5, 40);
        ctx.save(); ctx.translate(dx, 590); ctx.rotate(Math.sin(t * 3) * 0.3);
        ctx.fillRect(-36, -40, 8, 44); ctx.fillRect(28, -40, 8, 44); ctx.restore();
        ctx.beginPath(); ctx.arc(dx, 566, 12, 0, Math.PI * 2); ctx.fill();
      }
      for (var side = -1; side <= 1; side += 2) {
        var w = 310 * (1 - open * 0.78);
        var x0 = side < 0 ? 490 : 1110 - w;
        for (var f = 0; f < 8; f++) {
          ctx.fillStyle = f % 2 ? '#8a1a24' : '#6a1018';
          ctx.fillRect(x0 + f * w / 8, 180, w / 8 + 1, 580 - open * 80 * (side < 0 ? (8 - f) / 8 : f / 8));
        }
        ctx.fillStyle = '#d8b040';
        ctx.fillRect(x0, 752 - open * 80, w, 8);
      }
      // the chandelier, glittering at the top
      ctx.fillStyle = '#d8b040'; ctx.fillRect(797, 0, 6, 120);
      ctx.beginPath(); ctx.ellipse(800, 135, 120, 26, 0, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.ellipse(800, 160, 70, 16, 0, 0, Math.PI * 2); ctx.fill();
      for (var cr = 0; cr < 14; cr++) {
        var ca = cr * Math.PI * 2 / 14;
        ctx.fillStyle = 'rgba(232,244,255,0.7)';
        ctx.fillRect(800 + Math.cos(ca) * 112 - 3, 140 + Math.sin(ca) * 24, 6, 22);
      }
      additive(ctx, function () {
        for (var c = 0; c < 18; c++) {
          var a = c * Math.PI * 2 / 18;
          dot(ctx, '#ffe8b0', 800 + Math.cos(a) * 110, 128 + Math.sin(a) * 24, 14,
              (0.5 + 0.5 * Math.sin(t * 5 + c)) * (1 - open * 0.6));
        }
        dot(ctx, '#ffe8b0', 800, 150, 240, 0.28 * (1 - open * 0.7));
      });
    }

    Intro.register('wd_opera', {
      name: 'The Paragon Opera House',
      tagline: 'A full house, the curtain up, the lights going down -- and one seat that will be empty by the interval.',
      accent: '#ffd27a',
      cues: [[0.15, 'wd_tuning', 0.6], [1.9, 'wd_spot', 0.7], [2.5, 'wd_applause', 0.45], [4.3, 'wd_opera_organ', 0.6],
             [4.6, 'wd_sting', 0.5]],
      shakes: [],
      tagY: 540, tagAt: 3.9,
      setup: function (r) {
        var d = { snow: [], roofs: [] };
        for (var i = 0; i < 170; i++) d.snow.push([between(r, 0, VW), between(r, 0, VH), between(r, 1.5, 4.5), between(r, 0, 6)]);
        for (var k = 0; k < 14; k++) d.roofs.push([k * 120 - 20, between(r, 250, 420), 130]);
        return d;
      },
      draw: function (ctx, t, d) {
        var into = seg(t, 1.7, 2.3);
        if (into < 1) {
          ctx.save();
          var zoom = 1 + into * 1.6;
          ctx.translate(800, 450); ctx.scale(zoom, zoom); ctx.translate(-800, -470);
          facade(ctx, t, d);
          ctx.restore();
        }
        if (into > 0) {
          ctx.save();
          ctx.globalAlpha = into;
          house(ctx, t, d, seg(t, 2.4, 3.6));
          ctx.restore();
          // the house lights going down, and the follow spot finding its mark
          var dimK = seg(t, 3.2, 3.8) * 0.55;
          ctx.fillStyle = rgba('#000000', dimK); ctx.fillRect(0, 0, VW, VH);
          var sx = lerp(300, 800, outCubic(seg(t, 3.0, 3.9))), sy = lerp(300, 300, 1);
          additive(ctx, function () {
            dot(ctx, '#fff1c8', sx, sy, 340, 0.42 * seg(t, 2.9, 3.2));
          });
        }
        // the snow over everything until we are inside
        ctx.fillStyle = 'rgba(240,244,255,' + (0.85 * (1 - into)) + ')';
        d.snow.forEach(function (s) {
          var y = (s[1] + t * 60 * (0.6 + s[2] * 0.2)) % VH, x = (s[0] + Math.sin(t + s[3]) * 20) % VW;
          ctx.fillRect(x, y, s[2], s[2]);
        });
      },
      title: function (ctx, t, d, run) {
        // the programme: a gilt-edged card dropping into the spotlight
        var at = 3.0, into = seg(t, at, at + 0.6);
        if (into <= 0) return;
        var k = outBack(into, 1.3);
        ctx.save();
        ctx.translate(800, 330 + (1 - k) * -300);
        ctx.rotate(-0.02 + wobble(t, at + 0.6, 0.03, 8, 3));
        ctx.globalAlpha = run.alpha;
        ctx.fillStyle = '#f4ead0'; roundRect(ctx, -470, -120, 940, 240, 12); ctx.fill();
        ctx.strokeStyle = '#b8902a'; ctx.lineWidth = 6; roundRect(ctx, -456, -106, 912, 212, 8); ctx.stroke();
        ctx.lineWidth = 2; roundRect(ctx, -444, -94, 888, 188, 6); ctx.stroke();
        ctx.fillStyle = '#8a1a24'; ctx.font = 'bold 20px ' + SERIF; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText('~  TONIGHT  ~  A MURDER IN THREE ACTS  ~', 0, -70);
        var name = (run.info.name || 'The Paragon Opera House').toUpperCase();
        var size = fitSize(ctx, name, 'bold #px ' + SERIF, 76, 820, 0.04);
        ctx.font = 'bold ' + size + 'px ' + SERIF;
        ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.fillText(name, 3, 13);
        ctx.fillStyle = '#2a1a10'; ctx.fillText(name, 0, 10);
        ctx.font = 'italic 20px ' + SERIF; ctx.fillStyle = '#5a3a24';
        ctx.fillText('Box Five is not to be sold', 0, 76);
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
    function deerstalker() {
      return [{ t: 'sph', p: [0, 5.75, 0], s: [2.3, 1.1, 2.3], c: '#8a6a48' },
              { t: 'box', p: [0, 5.45, 1.25], s: [1.6, 0.14, 0.7], c: '#7a5a3a' },
              { t: 'box', p: [0, 5.45, -1.25], s: [1.6, 0.14, 0.7], c: '#7a5a3a' }];
    }
    function tophat() {
      return [{ t: 'cyl', p: [0, 5.95, 0], s: [2.5, 0.14, 2.5], c: '#1a1a1e' },
              { t: 'cyl', p: [0, 6.85, 0], s: [1.6, 1.8, 1.6], c: '#1a1a1e' }];
    }
    /* The house from the dress circle: the stage under the arch, a dancer
       caught in the follow spot, the pit, red rows, the boxes up the sides
       -- the murderer in Box Five, the detective in the stalls, a body in
       the aisle. */
    Thumbs.registerWorld('wd_opera', {
      sky: { top: '#0a0e22', horizon: '#3e4262', sun: [0.2, 0.7, 0.5], clouds: 0.2, tint: '#ffe0c0' },
      camera: [[0, 22, 34], [0, 9, -6], 52],
      build: function (parts, k) {
        k.box([0, -0.5, 0], [80, 1, 80], '#3a0e14');
        // the house's red walls and its ceiling, round everything
        k.box([-34, 20, 0], [1, 40, 60], '#5a0e16');
        k.box([34, 20, 0], [1, 40, 60], '#5a0e16');
        k.box([0, 38, 0], [70, 1, 60], '#4a3a6a', { dec: 'opera_ceiling' });
        k.box([-27, 20, -14.8], [12, 40, 1], '#6a1018');
        k.box([27, 20, -14.8], [12, 40, 1], '#6a1018');
        // the stage and its arch
        k.box([0, 3, -24], [44, 6, 20], '#5a4028');
        k.box([0, 6.05, -24], [44, 0.1, 20], '#8a6a44', { dec: 'planks', dw: 1 });
        k.box([-23, 15, -14], [4, 30, 2], '#d8b040', { m: 'metal' });
        k.box([23, 15, -14], [4, 30, 2], '#d8b040', { m: 'metal' });
        k.box([0, 28, -14], [50, 4, 2], '#d8b040', { m: 'metal' });
        k.box([0, 18, -33.5], [42, 24, 0.4], '#2a3a6a', { dec: 'opera_backdrop' });
        for (var f = 0; f < 5; f++) {
          k.box([-19 + f * 1.4, 16, -14.6], [1.3, 20 - f * 2.6, 0.8], f % 2 ? '#8a1a24' : '#6a1018');
          k.box([19 - f * 1.4, 16, -14.6], [1.3, 20 - f * 2.6, 0.8], f % 2 ? '#8a1a24' : '#6a1018');
        }
        k.box([0, 25, -14.6], [38, 3, 0.8], '#8a1a24');
        // the follow spot on the dancer
        k.shape('cyl', [2, 6.12, -22], [8, 0.06, 8], '#fff1c8', { m: 'neon', a: 0.55 });
        k.shape('cone', [2, 18, -6], [10, 26, 10], '#fff1c8', { m: 'glass', a: 0.1, r: [-0.75, 0, 0] });
        k.player(2, -22, 0.3, { y: 6.1, anim: 'idle', time: 0.2, holding: null,
                                wear: [{ t: 'cyl', p: [0, 2.7, 0], s: [3.6, 0.3, 3.6], c: '#f8e8f0' }] });
        // the pit and the rows of seats
        k.box([0, 0.3, -11], [36, 0.6, 6], '#2a1810');
        for (var r = 0; r < 4; r++) {
          for (var side = -1; side <= 1; side += 2) {
            k.box([side * 11, 0.7 + r * 0.6, -3 + r * 4], [14, 1.4, 1.4], '#8a1a24');
            k.box([side * 11, 1.6 + r * 0.6, -2.05 + r * 4], [14, 3.2, 0.5], '#5a0e16');
          }
        }
        // the boxes up both sides, gilt fronts, little lamps
        for (var t2 = 0; t2 < 2; t2++) {
          for (var b2 = 0; b2 < 3; b2++) {
            [-1, 1].forEach(function (s) {
              var x = s * 30, y = 9 + t2 * 9, z = -10 + b2 * 7;
              k.box([x, y, z], [6, 0.6, 6.4], '#5a0e16');
              k.box([x - s * 3, y + 1.4, z], [0.5, 2.2, 6.4], '#d8b040', { m: 'metal' });
              k.box([x + s * 2.8, y + 4, z], [0.4, 0.6, 0.6], '#ffd88a', { m: 'neon' });
            });
          }
        }
        // the chandelier
        k.shape('cyl', [0, 27, 0], [0.3, 6, 0.3], '#3a3020');
        k.shape('torus', [0, 23.5, 0], [10, 0.5, 10], '#d8b040', { m: 'metal' });
        for (var c = 0; c < 10; c++) {
          var a = c * Math.PI / 5;
          k.shape('cone', [Math.cos(a) * 5, 24.2, Math.sin(a) * 5], [0.4, 0.8, 0.4], '#ffd27a', { m: 'neon' });
        }
        // the murderer in Box Five, the detective in the aisle, the body
        k.player(-29.5, -10, 1.4, { y: 9.3, anim: 'idle', time: 0.4, holding: KNIFE, wear: tophat(), face: 'face_angry' });
        k.player(0, 9, 3.1, { y: 1.2, anim: 'walk', time: 0.6, holding: REVOLVER, wear: deerstalker() });
        k.attach(4, 1.1, 2, 0.6, [
          { t: 'box', p: [0, 0.5, 0], s: [2.0, 1.0, 2.6], c: '#7a7a84' },
          { t: 'box', p: [0, 0.58, 2.1], s: [1.3, 1.1, 1.3], c: '#c8c0b8' },
          { t: 'box', p: [0, 0.04, 0], s: [4.2, 0.04, 7.6], c: '#f4f4f4' },
          { t: 'cyl', p: [0.8, 0.03, 1.2], s: [2.4, 0.04, 1.8], c: '#6a0a12' }]);
      }
    });
  }
})(window);
