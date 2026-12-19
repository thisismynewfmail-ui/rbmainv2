/* Dar Zellij (app/game/maps/events/whodunit/riad.py): its painted
   surfaces, its moving parts, its arrival and its picture.

   Rigs (all riad_*): the courtyard's fountain, pierced brass lanterns
   throwing their stars, the jazz trio of the Club Sirocco, the snake
   charmer and his cobra, the storyteller and his circle, the Gnawa
   drummers, the orange-juice seller, carpets hung over the souk's street,
   the wireless set upstairs (its valves, its morse key), the black falcon
   on the radio room's shelf that turns its head while nobody looks, the
   hammam's tiled panel and the tea room's cedar screen that are doors, the
   storks on the minaret and the minzah, the medina's cats, dust devils that
   come up in the sandstorm, the muezzin's lamp and the garden's long pool. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var ZEL = ['#2a7a6a', '#2a5ab8', '#f2e6d0', '#d8a83a', '#1a1a2a', '#b8443a'];
  var BRASS = '#d8a83a', CEDAR = '#7a4a2a';

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    function star(ctx, x, y, r, n, inner) {
      ctx.beginPath();
      for (var i = 0; i < n * 2; i++) {
        var a = i * Math.PI / n - Math.PI / 2, rr = i % 2 ? r * inner : r;
        if (i) ctx.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); else ctx.moveTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr);
      }
      ctx.closePath();
    }
    // zellige: eight-pointed stars in green, blue and white, cut and set
    paint('riad_zellige', function (ctx) {
      ctx.fillStyle = '#f2e6d0'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 2; i++) for (var j = 0; j < 2; j++) {
        var x = i * 64 + 32, y = j * 64 + 32;
        ctx.fillStyle = (i + j) % 2 ? '#2a5ab8' : '#2a7a6a'; star(ctx, x, y, 26, 8, 0.62); ctx.fill();
        ctx.fillStyle = '#f2e6d0'; star(ctx, x, y, 14, 8, 0.62); ctx.fill();
        ctx.fillStyle = '#d8a83a'; ctx.beginPath(); ctx.arc(x, y, 5, 0, TAU); ctx.fill();
        ctx.fillStyle = '#1a1a2a';
        ctx.fillRect(i * 64, j * 64, 6, 6);
      }
    });
    // plain fired tiles
    paint('riad_tiles', function (ctx) {
      ctx.fillStyle = '#8a4a30'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        ctx.fillStyle = ['#c8784e', '#b86a44', '#d08458'][(i + j * 2) % 3];
        ctx.fillRect(i * 32 + 2, j * 32 + 2, 28, 28);
      }
    });
    // the courtyard's floor: white marble and green zellige in a border
    paint('riad_courtyard', function (ctx) {
      ctx.fillStyle = '#f2ece0'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#2a7a6a';
      for (var i = 0; i < 8; i++) { ctx.fillRect(i * 16 + 6, 0, 4, 128); ctx.fillRect(0, i * 16 + 6, 128, 4); }
      ctx.fillStyle = '#2a5ab8';
      for (var a = 0; a < 8; a++) for (var b = 0; b < 8; b++) if ((a + b) % 2 === 0) ctx.fillRect(a * 16 + 6, b * 16 + 6, 4, 4);
    });
    // a painted cedar ceiling: a star in a lattice of beams
    paint('riad_cedar', function (ctx) {
      ctx.fillStyle = '#8a5a34'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#4a2c1a'; ctx.lineWidth = 6;
      for (var k = 0; k <= 2; k++) { ctx.beginPath(); ctx.moveTo(k * 64, 0); ctx.lineTo(k * 64, 128); ctx.moveTo(0, k * 64); ctx.lineTo(128, k * 64); ctx.stroke(); }
      for (var i = 0; i < 2; i++) for (var j = 0; j < 2; j++) {
        ctx.fillStyle = '#c83a3a'; star(ctx, i * 64 + 32, j * 64 + 32, 20, 8, 0.55); ctx.fill();
        ctx.fillStyle = '#d8a83a'; star(ctx, i * 64 + 32, j * 64 + 32, 10, 8, 0.55); ctx.fill();
        ctx.fillStyle = '#2a7a6a'; ctx.beginPath(); ctx.arc(i * 64 + 32, j * 64 + 32, 3, 0, TAU); ctx.fill();
      }
    });
    // the cistern's old brick
    paint('riad_brick', function (ctx) {
      ctx.fillStyle = '#5a4a3a'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 8; r++) for (var c = -1; c < 5; c++) {
        ctx.fillStyle = ['#8a6a4a', '#7a5a3e', '#9a7a56'][(r + c + 3) % 3];
        ctx.fillRect(c * 32 + (r % 2) * 16 + 1, r * 16 + 1, 30, 14);
      }
    });
    // the lanes' paving
    paint('riad_paving', function (ctx) {
      ctx.fillStyle = '#a8845a'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 6; r++) for (var c = -1; c < 5; c++) {
        ctx.fillStyle = ['#c8a478', '#b89468', '#d0ac80'][(r * 2 + c + 3) % 3];
        ctx.fillRect(c * 30 + (r % 2) * 15 + 2, r * 21.3 + 2, 26, 17);
      }
    });
    // carved stucco over the arches: horseshoe arches, a band of script
    paint('riad_arches', function (ctx) {
      ctx.fillStyle = '#f2ead8'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#c8b898'; ctx.lineWidth = 2;
      for (var i = 0; i < 4; i++) {
        ctx.beginPath(); ctx.arc(i * 32 + 16, 70, 14, Math.PI * 0.85, Math.PI * 2.15); ctx.stroke();
        for (var k = 0; k < 6; k++) { ctx.beginPath(); ctx.arc(i * 32 + 16, 70, 18 + k * 2, Math.PI * 1.1, Math.PI * 1.9); ctx.stroke(); }
      }
      ctx.fillStyle = '#2a7a6a'; ctx.fillRect(0, 0, 128, 18);
      ctx.fillStyle = '#d8a83a'; for (var s = 0; s < 16; s++) ctx.fillRect(s * 8 + 2, 6, 4, 6);
      ctx.fillStyle = '#2a5ab8'; ctx.fillRect(0, 110, 128, 18);
    });
    // a Berber carpet: lozenges on madder red
    paint('riad_carpet', function (ctx) {
      ctx.fillStyle = '#8a1a24'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#f2e6d0'; ctx.lineWidth = 3; ctx.strokeRect(6, 6, 116, 116);
      for (var i = 0; i < 3; i++) {
        var y = 24 + i * 40;
        ctx.fillStyle = ['#d8a83a', '#2a2a5a', '#f2e6d0'][i];
        ctx.beginPath(); ctx.moveTo(64, y - 14); ctx.lineTo(90, y); ctx.lineTo(64, y + 14); ctx.lineTo(38, y); ctx.closePath(); ctx.fill();
        ctx.fillStyle = '#1a1a2a'; ctx.beginPath(); ctx.arc(64, y, 4, 0, TAU); ctx.fill();
      }
    });
    // the club's striped awning
    paint('riad_awning', function (ctx) {
      for (var i = 0; i < 8; i++) { ctx.fillStyle = i % 2 ? '#f2e6d0' : '#c83a3a'; ctx.fillRect(i * 16, 0, 16, 128); }
    });
    // jars and sacks
    paint('riad_jars', function (ctx) {
      ctx.fillStyle = '#4a2c1a'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 3; r++) {
        ctx.fillStyle = '#7a4a2a'; ctx.fillRect(0, r * 42 + 38, 128, 4);
        for (var c = 0; c < 5; c++) {
          ctx.fillStyle = ['#c8583a', '#e8a83a', '#2a7a6a', '#d8c8a8'][(r + c) % 4];
          ctx.beginPath(); ctx.ellipse(14 + c * 25, r * 42 + 26, 9, 12, 0, 0, TAU); ctx.fill();
        }
      }
    });
    // book spines in leather and gold
    paint('riad_books', function (ctx) {
      ctx.fillStyle = '#2a1a12'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 4; r++) {
        var x = 2;
        while (x < 124) {
          var w = 5 + ((x * 3 + r * 7) % 6);
          ctx.fillStyle = ['#7a2a2a', '#2a5a4a', '#5a3a1a', '#2a2a5a', '#8a6a3a'][(x + r) % 5];
          ctx.fillRect(x, r * 32 + 4, w - 1, 26);
          ctx.fillStyle = '#d8a83a'; ctx.fillRect(x + 1, r * 32 + 10, w - 3, 2);
          x += w;
        }
      }
    });
    // a map of North Africa, a route pencilled to Lisbon
    paint('riad_map', function (ctx) {
      ctx.fillStyle = '#7aa8c8'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#e8d8b0';
      ctx.beginPath(); ctx.moveTo(0, 60); ctx.lineTo(40, 52); ctx.lineTo(70, 64); ctx.lineTo(128, 56); ctx.lineTo(128, 128); ctx.lineTo(0, 128); ctx.fill();
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(60, 0); ctx.lineTo(50, 30); ctx.lineTo(20, 44); ctx.lineTo(0, 40); ctx.fill();
      ctx.strokeStyle = '#c82a1a'; ctx.lineWidth = 2; ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.moveTo(40, 96); ctx.lineTo(30, 60); ctx.lineTo(16, 30); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = '#c82a1a'; ctx.beginPath(); ctx.arc(40, 96, 4, 0, TAU); ctx.arc(16, 30, 4, 0, TAU); ctx.fill();
    });
    // the souk's goods: spice cones, lanterns, slippers, brass, pots
    paint('riad_spices', function (ctx) {
      ctx.fillStyle = '#5a3a24'; ctx.fillRect(0, 0, 128, 128);
      ['#e8a81a', '#c83a1a', '#8a5a2a', '#d8c03a', '#5a8a3a', '#e85a2a'].forEach(function (c, i) {
        var x = 12 + (i % 3) * 40, y = i < 3 ? 60 : 118;
        ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 16, y - 46); ctx.lineTo(x + 32, y); ctx.fill();
      });
    });
    paint('riad_lanterns', function (ctx) {
      ctx.fillStyle = '#2a1a12'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 6; i++) {
        var x = 14 + (i % 3) * 40, y = 20 + Math.floor(i / 3) * 60;
        ctx.fillStyle = BRASS; ctx.fillRect(x + 6, y, 12, 4);
        ctx.fillStyle = ['#ffd27a', '#e85a8a', '#5ac8e8'][i % 3];
        ctx.beginPath(); ctx.moveTo(x + 12, y + 4); ctx.lineTo(x + 24, y + 22); ctx.lineTo(x + 12, y + 44); ctx.lineTo(x, y + 22); ctx.fill();
      }
    });
    paint('riad_slippers', function (ctx) {
      ctx.fillStyle = '#4a2c1a'; ctx.fillRect(0, 0, 128, 128);
      for (var r = 0; r < 4; r++) for (var c = 0; c < 5; c++) {
        ctx.fillStyle = ['#f2d23a', '#c83a3a', '#2a5ab8', '#f2e6d0', '#2a7a4a'][(r + c) % 5];
        ctx.beginPath(); ctx.ellipse(14 + c * 25, 18 + r * 31, 9, 13, 0, 0, TAU); ctx.fill();
      }
    });
    paint('riad_brass', function (ctx) {
      ctx.fillStyle = '#3a2418'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 4; i++) {
        var x = 32 + (i % 2) * 64, y = 32 + Math.floor(i / 2) * 64;
        ctx.fillStyle = BRASS; ctx.beginPath(); ctx.arc(x, y, 26, 0, TAU); ctx.fill();
        ctx.strokeStyle = '#8a6a24'; ctx.lineWidth = 2; star(ctx, x, y, 18, 8, 0.6); ctx.stroke();
      }
    });
    paint('riad_pots', function (ctx) {
      ctx.fillStyle = '#5a3a24'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 6; i++) {
        var x = 20 + (i % 3) * 42, y = 40 + Math.floor(i / 3) * 56;
        ctx.fillStyle = ['#2a5ab8', '#2a7a6a', '#c8583a'][i % 3];
        ctx.beginPath(); ctx.ellipse(x, y, 16, 18, 0, 0, TAU); ctx.fill();
        ctx.fillStyle = '#f2e6d0'; ctx.fillRect(x - 14, y - 2, 28, 4);
      }
    });
  }

  // ================================================================ rigs
  var Rigs = global.Rigs, W = global.WdRig;
  if (Rigs && W) {
    var frame = Rigs.frame, child = Rigs.child;
    var person = W.person, dist = W.dist, mix = W.mix, pose = W.pose, grip = W.grip;
    var HATS = W.HATS, WEAR = W.WEAR, PROPS = W.PROPS;
    var Z0 = frame([0, 0, 0], 0, 1);
    function viewer(ctx) { return ctx.viewer ? ctx.viewer() : null; }
    function viewerNear(ctx, p, r) {
      var v = viewer(ctx);
      return !!(v && v.eye && dist(v.eye, p) < r);
    }
    function storm(ctx) { var tw = ctx.twist ? ctx.twist() : null; return !!(tw && tw.kind === 'sandstorm' && tw.on); }
    function looking(ctx, q, cone) {
      var v = viewer(ctx);
      if (!v || !v.eye || !v.dir) return true;
      var dx = q[0] - v.eye[0], dy = q[1] - v.eye[1], dz = q[2] - v.eye[2];
      var d = Math.sqrt(dx * dx + dy * dy + dz * dz);
      if (d > 60) return false;
      return (dx * v.dir[0] + dy * v.dir[1] + dz * v.dir[2]) / Math.max(d, 0.01) > (cone || 0.5);
    }
    function nearest(ctx, p, r) {
      var best = null, bd = r;
      (ctx.players ? ctx.players() : []).forEach(function (pl) {
        var d = dist(pl.pos, p);
        if (d < bd) { bd = d; best = pl; }
      });
      return best;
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
          return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, Math.atan2(b[0] - a[0], b[2] - a[2])];
        }
        d -= lens[i - 1];
      }
      return [path[0][0], path[0][1], path[0][2], 0];
    }
    function pathLength(path) {
      var total = 0;
      for (var i = 1; i < path.length; i++) total += Math.hypot(path[i][0] - path[i - 1][0], path[i][2] - path[i - 1][2]);
      return total;
    }
    function wrap(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }
    // the souk's people: a white turban, or a fez
    var TURBAN = { hat: HATS.turban, hatColour: '#f2ece0' };
    var FEZ = { hat: HATS.fez, hatColour: '#b8242a' };
    // sat on the ground: on the heels, the knees in front (the shins folded
    // under the thighs), or with the legs out
    var KNEEL = { sit: 'ground', seat: 1.0, lk: Math.PI - 0.12, rk: Math.PI - 0.12 };
    var LEGS_OUT = { sit: 'ground', seat: 0 };

    /* The courtyard's fountain: water rising from the brass ball, spilling
       over the bowl of zellige. */
    Rigs.register('riad_fountain', function (spec, ctx) {
      var p = spec.p, basin = spec.basin, burbled = -99;
      return {
        radius: 60,
        draw: function (pen, t) {
          for (var j = 0; j < 12; j++) {
            var a = j * TAU / 12;
            for (var k = 0; k < (pen.near ? 6 : 2); k++) {
              var u = (t * 0.9 + k / 6 + j * 0.07) % 1;
              var r = 1.7 + u * 0.3, y = p[1] - 1.0 - u * u * 2.0;
              if (y < basin) continue;
              pen.part(Z0, 'sph', [p[0] + Math.cos(a) * r, y, p[2] + Math.sin(a) * r], [0.2, 0.36, 0.2], '#cfe8ff', { a: 0.7, m: 'glass' });
            }
          }
          for (var s = 0; s < 5; s++) {
            var v = (t * 1.3 + s / 5) % 1;
            pen.part(Z0, 'sph', [p[0], p[1] + 0.6 + 1.4 * Math.sin(v * Math.PI), p[2]], [0.26, 0.36, 0.26], '#e8f6ff', { a: 0.75, m: 'glass' });
          }
          if (ctx.sound && t - burbled > 3.2 && viewerNear(ctx, p, 20)) { burbled = t; ctx.sound('wd_riad_water', p, 0.3); }
        }
      };
    });

    /* Pierced brass lanterns: each a glow inside its cage, and the stars it
       throws on the floor under it, turning as it sways. */
    Rigs.register('riad_lanterns', function (spec, ctx) {
      var pts = spec.pts || [spec.p], seed = spec.seed || 0;
      var mid = [0, 0, 0];
      pts.forEach(function (q) { mid[0] += q[0] / pts.length; mid[1] += q[1] / pts.length; mid[2] += q[2] / pts.length; });
      return {
        radius: 90,
        at: mid,
        draw: function (pen, t) {
          var dim = storm(ctx) ? 0.5 : 1;
          pts.forEach(function (q, i) {
            if (pen.away(q) > 120) return;
            var sw = Math.sin(t * 1.3 + i + seed) * 0.12;
            var f = child(frame(q, t * 0.2 + i, 1), [0, 0, 0], sw, 0, 0);
            pen.part(f, 'box', [0, 0.8, 0], [0.08, 1.6, 0.08], '#2a2a2a');
            pen.part(f, 'cone', [0, -0.1, 0], [1.2, 0.6, 1.2], BRASS, { m: 'metal' });
            pen.part(f, 'cyl', [0, -0.9, 0], [1.1, 1.0, 1.1], '#ffc860', { m: 'neon', a: 0.85 * dim });
            pen.part(f, 'cone', [0, -1.7, 0], [1.2, 0.6, 1.2], BRASS, { m: 'metal', rx: Math.PI });
            if (pen.near) {
              for (var k = 0; k < 6; k++) {
                var a = k * TAU / 6 + t * 0.2 + i;
                pen.part(Z0, 'box', [q[0] + Math.cos(a) * 2.2, q[1] - 9.9, q[2] + Math.sin(a) * 2.2], [0.5, 0.02, 0.5], '#ffd890',
                         { m: 'neon', a: 0.25 * dim, ry: a });
              }
            }
          });
        }
      };
    });

    /* The Club Sirocco's trio: a pianist at an upright, a saxophone, a
       double bass -- and in the sandstorm they play on, faster. */
    Rigs.register('riad_band', function (spec, ctx) {
      var played = -99;
      var LOOK = { wear: [WEAR.bowtie('#1a1a1a')] };
      return {
        radius: 60,
        draw: function (pen, t) {
          var f0 = frame(spec.p, spec.yaw || 0, 1);
          var tempo = storm(ctx) ? 1.6 : 1.0;
          var ph = t * tempo;
          // the upright piano (its keys, its lid), the bench, and its player
          var pf = child(f0, [-3, 0, 1.4], 0, 0, 0);
          pen.part(pf, 'box', [0, 2.2, 0.2], [4.0, 4.4, 1.2], '#1a1210');
          pen.part(pf, 'box', [0, 2.95, -0.62], [3.8, 0.2, 0.7], '#f2ece0');
          pen.part(pf, 'box', [0, 3.2, -0.5], [3.8, 0.3, 0.5], '#1a1210');
          pen.part(child(f0, [-3, 0, -0.2], 0, 0, 0), 'box', [0, 0.75, 0], [2.6, 0.3, 1.2], '#1a1210');
          pen.part(child(f0, [-3, 0, -0.2], 0, 0, 0), 'box', [0, 0.3, 0], [2.2, 0.6, 0.9], '#2a1a14');
          person(pen, child(f0, [-3, 0, -0.2], 0, 0, 0), mix(LOOK, {
            t: t, sit: 'chair', seat: 0.9, lean: 0.12, nod: 0.3 + Math.sin(ph * 1.1) * 0.06,
            aimL: grip(1, 0.42 + Math.sin(ph * 1.3) * 0.22, 1.08 + Math.max(0, Math.sin(ph * 9)) * 0.12, 0.12),
            aimR: grip(-1, -0.42 + Math.sin(ph * 0.9) * 0.22, 1.08 + Math.max(0, Math.cos(ph * 11)) * 0.12, 0.12) }));
          // the saxophone, swaying, in a pork-pie hat
          var sx = W.play('sax', ph, 1);
          var sfr = person(pen, child(f0, [0, 0, 0], 0, Math.sin(ph * 2) * 0.15, 0), mix(sx.o, LOOK, { t: t, hat: HATS.fedora, hatColour: '#1a1a1a' }));
          if (sfr) sx.draw(pen, sfr);
          // the bass, plucked
          var bs = W.play('bass', ph, 2);
          var bfr = person(pen, child(f0, [3.2, 0, 0], 0, -0.2, 0), mix(bs.o, LOOK, { t: t }));
          if (bfr) bs.draw(pen, bfr);
          if (ctx.sound && t - played > 6.0 / tempo && viewerNear(ctx, spec.p, 46)) { played = t; ctx.sound('wd_riad_jazz', spec.p, 0.6); }
        }
      };
    });

    /* The snake charmer on his mat: the pungi swaying, the cobra rising out
       of the basket and swaying with it. */
    Rigs.register('riad_snake', function (spec, ctx) {
      var played = -99;
      return {
        radius: 50,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          var sw = Math.sin(t * 1.8) * 0.3;
          // sat back on his heels on the mat in his turban, the pungi at his
          // lips, swaying with it
          var fr = person(pen, child(f, [0, 0, -0.7], 0, 0, 0), mix(KNEEL, TURBAN, {
            t: t, kit: [{ k: 'neckerchief', c: '#2a7a6a' }], nod: 0.15, twist: sw * 0.25, turn: sw * 0.2,
            aimL: [0.18, 2.15, 1.45], aimR: [-0.18, 2.05, 1.45] }));
          if (fr) {
            var mouth = Rigs.point(fr.head, [0, 0.3, 0.72]);
            var gp = [(fr.hand.l.p[0] + fr.hand.r.p[0]) / 2, (fr.hand.l.p[1] + fr.hand.r.p[1]) / 2, (fr.hand.l.p[2] + fr.hand.r.p[2]) / 2];
            var gf = frame(gp, (spec.yaw || 0) + sw * 0.2, 1);
            pen.rod(mouth, gp, 0.12, '#c8a058');
            pen.part(gf, 'sph', [0, -0.1, 0.25], [0.6, 0.55, 0.75], '#c8a058');
            pen.rod(Rigs.point(gf, [0.08, -0.2, 0.55]), Rigs.point(gf, [0.1, -0.5, 1.3]), 0.1, '#8a6a3a');
          }
          var rise = 0.6 + 0.4 * Math.sin(t * 0.4);
          for (var k = 0; k < 6; k++) {
            var u = k / 5;
            pen.part(Z0, 'sph', [spec.p[0] + Math.sin(sw + u * 1.6) * u * 0.6, spec.p[1] + 1.0 + u * 2.6 * rise, spec.p[2] + 1.4 + u * 0.4],
                     [0.5 - u * 0.1, 0.6, 0.5 - u * 0.1], '#4a5a2a');
          }
          var hd = [spec.p[0] + Math.sin(sw + 1.6) * 0.6, spec.p[1] + 1.0 + 2.8 * rise, spec.p[2] + 1.8];
          pen.part(frame(hd, (spec.yaw || 0) + sw, 1), 'box', [0, 0, 0], [1.2, 0.8, 0.3], '#5a6a2a');
          if (ctx.sound && t - played > 5 && viewerNear(ctx, spec.p, 26)) { played = t; ctx.sound('wd_riad_pungi', spec.p, 0.5); }
        }
      };
    });

    /* The storyteller -- the hlaykia -- and the circle round him, hanging on
       every word; his arms tell the tale. */
    Rigs.register('riad_storyteller', function (spec, ctx) {
      var n = spec.n || 6;
      return {
        radius: 50,
        draw: function (pen, t) {
          var c = spec.p;
          // the storyteller in his fez, turning slowly to the circle, his
          // arms telling the tale
          var turnTo = Math.sin(t * 0.3) * 1.2;
          person(pen, frame(c, turnTo, 1), mix(FEZ, { t: t, kit: [{ k: 'scarf', c: '#c8a040' }],
            la: -1.3 - Math.sin(t * 2.1) * 0.8, ra: -0.9 - Math.cos(t * 1.7) * 0.9, lx: 0.4, rx: 0.3,
            nod: Math.sin(t * 1.3) * 0.15, twist: Math.sin(t * 0.7) * 0.2, bob: Math.max(0, Math.sin(t * 1.9)) * 0.05 }));
          // the circle round him on the ground, hanging on every word
          for (var i = 0; i < n; i++) {
            var a = i * TAU / n;
            var q = [c[0] + Math.sin(a) * 5.4, c[1], c[2] + Math.cos(a) * 5.4];
            var listen = i % 2 ? mix(TURBAN, LEGS_OUT) : mix(FEZ, KNEEL, { hatColour: '#8a1a24' });
            person(pen, frame(q, a + Math.PI, 1), mix(listen, {
              t: t, aimL: grip(1, 0.6, i % 2 ? 0.35 : 0.55), aimR: grip(-1, -0.6, i % 2 ? 0.35 : 0.55),
              nod: 0.1 + Math.sin(t * 1.1 + i) * 0.05, lean: 0.06 }));
          }
        }
      };
    });

    /* The Gnawa: drummers and the qraqeb's iron clatter, a dancer turning,
       his cap's tassel flying. */
    Rigs.register('riad_gnawa', function (spec, ctx) {
      var n = spec.n || 4, played = -99;
      // in their cowrie caps: two on the big tbel drums, two with the iron
      // qraqeb clattering in both hands, and a dancer spinning
      var LOOK = { hat: HATS.gnawa, hatColour: '#c83a3a' };
      function qraqeb(pen, h) {
        pen.part(h, 'cyl', [0, 0.05, 0.25], [0.6, 0.08, 0.36], '#5a5a60', { m: 'metal', rx: 0.3 });
        pen.part(h, 'cyl', [0, 0.2, 0.25], [0.6, 0.08, 0.36], '#5a5a60', { m: 'metal', rx: -0.3 });
      }
      function drumStick(pen, h) { pen.part(h, 'cyl', [0, -0.05, 0.45], [0.08, 1.0, 0.08], '#8a6a44', { rx: 1.3 }); }
      return {
        radius: 60,
        draw: function (pen, t) {
          var f0 = frame(spec.p, spec.yaw || 0, 1);
          for (var i = 0; i < n; i++) {
            var hit = Math.max(0, Math.sin(t * 6.3 + i * 1.7));
            var step = Math.sin(t * 3.15 + i);
            var g = child(f0, [(i - (n - 1) / 2) * 3.3, 0, 0], 0, (i - (n - 1) / 2) * -0.1, 0);
            var o = mix(LOOK, { t: t, ll: step * 0.12, rl: -step * 0.12, bob: Math.abs(step) * 0.05, nod: 0.1 + hit * 0.06,
                                tassel: 0.2, tasselYaw: 0 });
            if (i % 3 === 0) {
              // the tbel on its strap at the hip, struck with a stick
              o.aimR = grip(-1, -0.7, 0.45 + hit * 0.5); o.hold = drumStick;
              o.aimL = grip(1, 0.6, 0.55); o.tipL = 0;
              var fr = person(pen, g, o);
              if (fr) {
                pen.part(fr.trunk, 'cyl', [-0.35, 0.2, 0.95], [1.4, 0.9, 1.4], '#c8a070', { rx: Math.PI / 2 - 0.3, rz: 0.3 });
                pen.part(fr.trunk, 'box', [0.1, 1.2, 0.56], [0.12, 2.4, 0.06], '#5a3a24', { rz: -0.6 });
              }
            } else {
              // the qraqeb, clapped together in front of the chest
              var cl = 0.42 + Math.abs(Math.sin(t * 6.3 + i)) * 0.4;
              o.aimL = [cl, 1.3, 1.45]; o.aimR = [-cl, 1.3, 1.45]; o.hold = qraqeb; o.holdL = qraqeb;
              person(pen, g, o);
            }
          }
          var spin = t * 4;
          person(pen, child(f0, [0, 0, 3.8], 0, spin, 0), mix(LOOK, { t: t, la: -2.6, ra: -2.6, lx: 0.4, rx: 0.4, nod: -0.25,
            tassel: 1.25, tasselYaw: Math.PI, bob: Math.abs(Math.sin(t * 8)) * 0.15, ll: Math.sin(t * 8) * 0.2, rl: -Math.sin(t * 8) * 0.2 }));
          if (ctx.sound && t - played > 3.4 && viewerNear(ctx, spec.p, 36)) { played = t; ctx.sound('wd_riad_qraqeb', spec.p, 0.5); }
        }
      };
    });

    /* The orange-juice seller pressing oranges behind his cart. */
    Rigs.register('riad_juice', function (spec, ctx) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          var press = Math.abs(Math.sin(t * 2.2));
          // in his fez and his green apron at the cart's edge, bearing down
          // on the press (an orange under his hand on the cart's top)
          person(pen, f, mix(FEZ, pose('idle', t, 3), {
            t: t, kit: [{ k: 'apron', c: '#2a7a4a' }], lean: 0.2, nod: 0.35,
            aimR: grip(-1, -0.6, 1.85 + (1 - press) * 0.3, 0.2), aimL: grip(1, 0.55, 1.6, 0.2) }));
          pen.part(f, 'cyl', [-0.6, 3.55 + (1 - press) * 0.3, 1.75], [0.5, 0.5, 0.5], '#ff9a1a');
          pen.part(f, 'cyl', [-0.6, 3.45, 1.75], [0.9, 0.1, 0.9], '#c8ccd4', { m: 'metal' });
        }
      };
    });

    /* Carpets hung out over the souk's street, swaying. */
    Rigs.register('riad_carpets', function (spec) {
      var pts = spec.pts || [spec.p], seed = spec.seed || 0;
      var cols = ['#8a1a24', '#2a2a5a', '#c8783a', '#2a6a4a'];
      return {
        radius: 70,
        at: pts[0],
        draw: function (pen, t) {
          pts.forEach(function (q, i) {
            var f = child(frame(q, spec.face || 0, 1), [0, 0, 0], Math.sin(t * 1.1 + i + seed) * 0.08, 0, 0);
            pen.part(f, 'box', [0, -2.6, 0.1], [0.08, 5.2, 3.2], cols[(i + seed) % cols.length], { dec: 'riad_carpet' });
            pen.part(f, 'box', [0, 0, 0.1], [0.2, 0.2, 3.6], '#4a2c1a');
          });
        }
      };
    });

    /* The wireless set in the radio room: its valves glowing, its needle
       wandering, a hand on the morse key -- and somebody listening. */
    Rigs.register('riad_radio', function (spec, ctx) {
      var keyed = -99;
      return {
        radius: 30,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 1.0, 0], [3.0, 2.0, 1.4], '#3a3a30');
          pen.part(f, 'box', [0, 1.0, 0.71], [2.6, 1.6, 0.04], '#1a1a14');
          for (var k = 0; k < 4; k++) {
            pen.part(f, 'cyl', [-1.0 + k * 0.66, 2.3, -0.2], [0.3, 0.6, 0.3], '#ff8a3a', { m: 'neon', a: 0.6 + 0.3 * Math.sin(t * 3 + k) });
          }
          pen.part(child(f, [0.6, 1.3, 0.75], 0, 0, Math.sin(t * 0.7) * 0.8), 'box', [0, 0.25, 0], [0.04, 0.5, 0.02], '#f2e6d0');
          var tap = Math.sin(t * 17) > 0.2 && Math.sin(t * 2.3) > -0.3;
          pen.part(f, 'box', [-1.0, 0.1 + (tap ? 0 : 0.08), 1.4], [0.6, 0.12, 0.3], BRASS, { m: 'metal' });
          pen.part(f, 'sph', [0.4, 1.2, 0.95], [0.18, 0.18, 0.18], tap ? '#ff3a2a' : '#5a1a14', { m: 'neon' });
          if (tap && ctx.sound && t - keyed > 0.25 && viewerNear(ctx, spec.p, 16)) { keyed = t; ctx.sound('wd_riad_morse', spec.p, 0.3); }
        }
      };
    });

    /* The black falcon on the shelf: the stuff that dreams are made of.
       Look at it and it is lead.  Look away and it turns to watch you. */
    Rigs.register('riad_falcon', function (spec, ctx) {
      var st = { turn: 0, want: 0 };
      return {
        radius: 30,
        update: function (dt) {
          if (looking(ctx, spec.p, 0.7)) return;
          var pl = nearest(ctx, spec.p, 20);
          if (pl) st.want = Math.max(-1.4, Math.min(1.4, wrap(Math.atan2(pl.pos[0] - spec.p[0], pl.pos[2] - spec.p[2]) - (spec.yaw || 0))));
          st.turn += (st.want - st.turn) * Math.min(1, dt * 3);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'box', [0, 0.15, 0], [1.0, 0.3, 1.0], '#2a2a2a');
          pen.part(f, 'box', [0, 0.9, 0], [0.7, 1.2, 0.7], '#141414', { m: 'metal' });
          var h = child(f, [0, 1.6, 0.1], 0, st.turn, 0);
          pen.part(h, 'box', [0, 0.2, 0], [0.5, 0.5, 0.6], '#141414', { m: 'metal' });
          pen.part(h, 'cone', [0, 0.1, 0.45], [0.2, 0.4, 0.2], '#141414', { m: 'metal', rx: Math.PI / 2 });
          pen.part(h, 'box', [0.15, 0.3, 0.3], [0.08, 0.08, 0.04], '#d8a83a', { m: 'neon' });
          pen.part(h, 'box', [-0.15, 0.3, 0.3], [0.08, 0.08, 0.04], '#d8a83a', { m: 'neon' });
        }
      };
    });

    /* A secret door: the hammam's panel of zellige, or the tea room's carved
       cedar screen -- come close and it swings away from the stair. */
    Rigs.register('riad_secret', function (spec, ctx) {
      var w = spec.w || 5.4, st = { open: 0 };
      var alongX = spec.axis === 'x';
      return {
        radius: 40,
        update: function (dt) {
          var want = nearest(ctx, spec.p, 7) ? 1 : 0;
          if (want && st.open < 0.05 && ctx.sound) ctx.sound('wd_riad_creak', spec.p, 0.5);
          st.open += (want - st.open) * Math.min(1, dt * 2.2);
        },
        draw: function (pen, t) {
          var hinge = alongX ? frame([spec.p[0], spec.p[1], spec.p[2] - 0.3], Math.PI / 2, 1)
                             : frame([spec.p[0] + 0.3, spec.p[1], spec.p[2] + w / 2], 0, 1);
          var leaf = child(hinge, [0, 0, 0], 0, st.open * (alongX ? -1.4 : 1.4), 0);
          pen.part(leaf, 'box', [0, 3.8, -w / 2], [0.4, 7.6, w], spec.tiles ? '#f2e6d0' : '#5a3418');
          pen.part(leaf, 'box', [0.22, 3.8, -w / 2], [0.06, 7.0, w - 0.6], spec.tiles ? '#2a7a6a' : CEDAR,
                   { dec: spec.tiles ? 'riad_zellige' : 'riad_arches' });
        }
      };
    });

    /* Storks on their nest of sticks, clacking their bills. */
    Rigs.register('riad_storks', function (spec, ctx) {
      var clacked = -99;
      return {
        radius: 120,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          pen.part(f, 'cyl', [0, 0.4, 0], [4.0, 0.8, 4.0], '#6a5a3a');
          [-0.9, 0.9].forEach(function (dx, i) {
            var b = child(f, [dx, 0.8, 0], 0, i * 2.4 + Math.sin(t * 0.5 + i) * 0.3, 0);
            pen.part(b, 'box', [0, 1.4, 0], [0.9, 1.0, 1.8], '#f2f2ee');
            pen.part(b, 'box', [0, 1.4, -0.7], [0.92, 0.6, 0.6], '#1a1a1a');
            var clack = i === 0 && Math.sin(t * 0.8) > 0.6;
            var neck = child(b, [0, 1.8, 0.7], clack ? -1.2 + Math.sin(t * 24) * 0.2 : -0.2, 0, 0);
            pen.part(neck, 'box', [0, 0.8, 0], [0.3, 1.6, 0.3], '#f2f2ee');
            pen.part(neck, 'box', [0, 1.6, 0.6], [0.14, 0.14, 1.2], '#c83a1a');
            pen.part(b, 'box', [0.2, 0.4, 0], [0.12, 1.6, 0.12], '#c83a1a');
            pen.part(b, 'box', [-0.2, 0.4, 0], [0.12, 1.6, 0.12], '#c83a1a');
            if (clack && ctx.sound && t - clacked > 8 && viewerNear(ctx, spec.p, 60)) { clacked = t; ctx.sound('wd_riad_clack', spec.p, 0.5); }
          });
        }
      };
    });

    /* The medina's cats: they slink their round, and one of them takes a
       liking to you and follows a while. */
    Rigs.register('riad_cats', function (spec, ctx) {
      var path = spec.path || [spec.p, spec.p], len = Math.max(1, pathLength(path));
      var st = { u: 0, dir: 1, x: path[0][0], z: path[0][2], yaw: 0, follow: null, until: 0 };
      var FUR = ['#c87a3a', '#3a3a3a', '#e8e0d0'][(spec.seed || 0) % 3];
      return {
        radius: 160,
        at: spec.p,
        update: function (dt) {
          var now = (global.performance ? global.performance.now() : Date.now()) / 1000;
          var q = along(path, st.u);
          var pl = nearest(ctx, [st.x, q[1], st.z], 9);
          if (pl && !st.follow) { st.follow = pl.id; st.until = now + 20; }
          if (st.follow && now > st.until) st.follow = null;
          var target = null;
          if (st.follow) {
            (ctx.players ? ctx.players() : []).forEach(function (p) { if (p.id === st.follow) target = p.pos; });
            if (!target) st.follow = null;
          }
          var tx, tz;
          if (target) { tx = target[0]; tz = target[2]; if (Math.hypot(tx - st.x, tz - st.z) < 3) { tx = st.x; tz = st.z; } }
          else {
            st.u += st.dir * dt * 2.4 / len;
            if (st.u > 1) { st.u = 1; st.dir = -1; }
            if (st.u < 0) { st.u = 0; st.dir = 1; }
            tx = q[0]; tz = q[2];
          }
          var dx = tx - st.x, dz = tz - st.z, d = Math.hypot(dx, dz);
          if (d > 0.1) {
            var step = Math.min(d, dt * (target ? 5 : 3));
            st.x += dx / d * step; st.z += dz / d * step;
            st.yaw += wrap(Math.atan2(dx, dz) - st.yaw) * Math.min(1, dt * 6);
            st.moving = true;
          } else st.moving = false;
        },
        draw: function (pen, t) {
          var y = along(path, st.u)[1];
          var f = frame([st.x, y, st.z], st.yaw, 1);
          var walk = st.moving ? Math.sin(t * 10) : 0;
          pen.part(f, 'box', [0, 0.9, 0], [0.7, 0.6, 1.6], FUR);
          var h = child(f, [0, 1.3, 0.9], 0, 0, 0);
          pen.part(h, 'box', [0, 0.1, 0.1], [0.6, 0.5, 0.5], FUR);
          [-0.2, 0.2].forEach(function (ex) { pen.part(h, 'cone', [ex, 0.45, 0.05], [0.18, 0.3, 0.18], FUR); });
          if (pen.near) [-0.14, 0.14].forEach(function (ex) { pen.part(h, 'box', [ex, 0.15, 0.36], [0.08, 0.06, 0.03], '#c8e83a', { m: 'neon' }); });
          [[-0.22, 0.6], [0.22, 0.6], [-0.22, -0.6], [0.22, -0.6]].forEach(function (lg, i) {
            pen.part(child(f, [lg[0], 0.6, lg[1]], walk * (i % 2 ? 0.5 : -0.5), 0, 0), 'box', [0, -0.3, 0], [0.18, 0.6, 0.18], FUR);
          });
          pen.part(child(f, [0, 1.0, -0.8], 0.9 + Math.sin(t * 2) * 0.2, Math.sin(t * 1.4) * 0.4, 0), 'box', [0, 0, -0.5], [0.14, 0.14, 1.1], FUR);
        }
      };
    });

    /* In the sandstorm a dust devil comes up and wanders. */
    Rigs.register('riad_sand', function (spec, ctx) {
      var r = spec.r || 14, seed = spec.seed || 0, k = { a: 0 };
      return {
        radius: 120,
        update: function (dt) { k.a += ((storm(ctx) ? 1 : 0) - k.a) * Math.min(1, dt * 0.8); },
        draw: function (pen, t) {
          if (k.a < 0.02) return;
          var cx = spec.p[0] + Math.sin(t * 0.13 + seed) * r, cz = spec.p[2] + Math.cos(t * 0.11 + seed * 2) * r;
          for (var i = 0; i < (pen.near ? 18 : 8); i++) {
            var u = i / 18, a = t * 5 + i * 0.9;
            var rr = 0.6 + u * 3.4;
            pen.part(Z0, 'sph', [cx + Math.cos(a) * rr, spec.p[1] + u * 12, cz + Math.sin(a) * rr], [1.4 + u, 1.0 + u, 1.4 + u], '#d8a868',
                     { a: 0.35 * k.a });
          }
        }
      };
    });

    /* The minaret's lamp, and the call to prayer at the turn of the hour. */
    Rigs.register('riad_muezzin', function (spec, ctx) {
      var called = -999;
      return {
        radius: 400,
        draw: function (pen, t) {
          pen.part(Z0, 'box', [spec.p[0], spec.p[1], spec.p[2]], [2.6, 3.4, 2.6], '#7ad86a', { m: 'neon', a: 0.55 + 0.25 * Math.sin(t) });
          if (ctx.sound && t - called > 120 && viewerNear(ctx, spec.p, 200)) { called = t; ctx.sound('wd_riad_call', spec.p, 0.6); }
        }
      };
    });

    /* The garden's long pool: ripples, the lanterns' light on it. */
    Rigs.register('riad_pool', function (spec) {
      var l = spec.l || 18;
      return {
        radius: 60,
        draw: function (pen, t) {
          for (var k = 0; k < (pen.near ? 6 : 2); k++) {
            var u = (t * 0.25 + k / 6) % 1;
            var x = spec.p[0] + (k / 6 - 0.5) * l * 0.8;
            pen.part(Z0, 'cyl', [x, spec.p[1] + 0.01, spec.p[2]], [0.4 + u * 2.6, 0.02, 0.4 + u * 2.6], '#e8f6ff', { a: 0.4 * (1 - u) });
          }
        }
      };
    });
  }

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('wd_riad_water', function (vol) { this.noise({ filter: 'bandpass', freq: 1600, freqEnd: 1300, dur: 2.6, gain: 0.04 * vol }); });
    GA.register('wd_riad_jazz', function (vol) {
      [[0, 233], [300, 277], [600, 311], [900, 349], [1500, 311], [1800, 277]].forEach(function (m) {
        this.later(m[0], function () { this.tone({ type: 'sawtooth', freq: m[1], dur: 0.28, gain: 0.025 * vol }); });
      }, this);
      [0, 600, 1200, 1800].forEach(function (d, i) {
        this.later(d, function () { this.tone({ type: 'triangle', freq: [87, 98, 117, 98][i], dur: 0.4, gain: 0.06 * vol }); });
      }, this);
    });
    GA.register('wd_riad_pungi', function (vol) {
      [440, 466, 523, 466, 440, 415].forEach(function (f, i) {
        this.later(i * 220, function () { this.tone({ type: 'square', freq: f, freqEnd: f * 1.02, dur: 0.24, gain: 0.025 * vol }); });
      }, this);
    });
    GA.register('wd_riad_qraqeb', function (vol) {
      [0, 140, 280, 560, 700, 840].forEach(function (d) {
        this.later(d, function () { this.noise({ filter: 'highpass', freq: 4000, dur: 0.05, gain: 0.07 * vol }); });
      }, this);
      [0, 420, 840].forEach(function (d) {
        this.later(d, function () { this.tone({ type: 'sine', freq: 70, freqEnd: 50, dur: 0.2, gain: 0.1 * vol }); });
      }, this);
    });
    GA.register('wd_riad_morse', function (vol) { this.tone({ type: 'sine', freq: 700, dur: 0.08, gain: 0.04 * vol }); });
    GA.register('wd_riad_creak', function (vol) { this.tone({ type: 'sawtooth', freq: 160, freqEnd: 240, dur: 0.8, gain: 0.03 * vol }); });
    GA.register('wd_riad_clack', function (vol) {
      for (var i = 0; i < 8; i++) this.later(i * 60, function () { this.noise({ filter: 'bandpass', freq: 1800, dur: 0.03, gain: 0.08 * vol }); });
    });
    GA.register('wd_riad_call', function (vol) {
      // the adhan's first long phrase, far off
      [[0, 294, 1.2], [1200, 330, 0.8], [2000, 294, 1.6], [3600, 262, 1.4]].forEach(function (m) {
        this.later(m[0], function () { this.tone({ type: 'triangle', freq: m[1], freqEnd: m[1] * 1.03, dur: m[2], gain: 0.04 * vol }); });
      }, this);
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
    function medina(ctx, t, sand) {
      // the minaret, the roofs of the red city, a riad's door in the lane
      ctx.fillStyle = '#b8664e';
      ctx.fillRect(1080, 160, 110, 420);
      ctx.fillStyle = '#9a5240'; ctx.fillRect(1080, 150, 110, 18); ctx.fillRect(1112, 92, 46, 60);
      ctx.fillStyle = '#d8a83a'; [[1135, 80, 12], [1135, 62, 8], [1135, 50, 5]].forEach(function (b) { ctx.beginPath(); ctx.arc(b[0], b[1], b[2], 0, TAU); ctx.fill(); });
      ctx.fillStyle = rgba('#7ad86a', 0.6 + 0.3 * Math.sin(t * 2)); ctx.fillRect(1124, 104, 22, 30);
      [[0, 480, 300, 180], [260, 430, 260, 230], [500, 470, 300, 190], [780, 440, 300, 220], [1180, 460, 420, 200]].forEach(function (b, i) {
        ctx.fillStyle = ['#c8765e', '#d8826a', '#b8664e', '#c8765e', '#d8826a'][i];
        ctx.fillRect(b[0], b[1], b[2], b[3]);
        ctx.fillStyle = '#9a5240'; for (var m = 0; m < b[2] / 26; m++) ctx.fillRect(b[0] + m * 26, b[1] - 10, 14, 10);
      });
      // the door: a horseshoe arch, zellige round it, lamplight
      ctx.fillStyle = '#2a7a6a'; ctx.beginPath(); ctx.moveTo(640, 660); ctx.lineTo(640, 560); ctx.arc(700, 560, 60, Math.PI, 0); ctx.lineTo(760, 660); ctx.fill();
      ctx.fillStyle = '#5a3418'; ctx.beginPath(); ctx.moveTo(656, 660); ctx.lineTo(656, 566); ctx.arc(700, 566, 44, Math.PI, 0); ctx.lineTo(744, 660); ctx.fill();
      ctx.fillStyle = '#d8a83a'; for (var s = 0; s < 6; s++) { ctx.beginPath(); ctx.arc(676 + (s % 2) * 48, 590 + Math.floor(s / 2) * 22, 4, 0, TAU); ctx.fill(); }
      additive(ctx, function () { dot(ctx, '#ffc860', 600, 540, 50, 0.7 + 0.2 * Math.sin(t * 6)); dot(ctx, '#ffc860', 800, 540, 50, 0.7 + 0.2 * Math.cos(t * 5)); });
      ctx.fillStyle = BRASS; [600, 800].forEach(function (x) { ctx.fillRect(x - 10, 520, 20, 36); });
      if (sand > 0) { ctx.fillStyle = rgba('#c89058', 0.55 * sand); ctx.fillRect(0, 0, VW, VH); }
    }
    Intro.register('wd_riad', {
      name: 'Dar Zellij',
      tagline: "Marrakech, 1942: a riad full of people waiting on exit visas, a wireless set upstairs, a band on the roof -- and when the chergui blows, the sandstorm blinds the medina and the wind takes anyone caught outside.",
      accent: '#e8b870',
      cues: [[0.3, 'wd_riad_call', 0.8], [1.6, 'wd_riad_jazz', 0.6], [2.8, 'wd_sand_gust', 0.8], [4.4, 'wd_sting', 0.5]],
      shakes: [[2.9, 0.25, 3]],
      tagY: 250, tagAt: 4.2,
      setup: function (r) {
        var d = { grains: [], stars: [] };
        for (var i = 0; i < 160; i++) d.grains.push([between(r, 0, VW), between(r, 0, VH), between(r, 2, 8), between(r, 0, 6)]);
        for (var k = 0; k < 50; k++) d.stars.push([between(r, 0, VW), between(r, 0, 300)]);
        return d;
      },
      draw: function (ctx, t, d) {
        var g = ctx.createLinearGradient(0, 0, 0, VH * 0.7);
        g.addColorStop(0, '#1e2a5a'); g.addColorStop(0.6, '#c86a5a'); g.addColorStop(1, '#ffb070');
        ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
        d.stars.forEach(function (s) { ctx.fillStyle = 'rgba(255,255,255,0.5)'; ctx.fillRect(s[0], s[1], 2, 2); });
        var zoom = 1 + outCubic(seg(t, 0, 4.8)) * 0.18;
        var sand = seg(t, 2.6, 3.6) * 0.8;
        ctx.save(); ctx.translate(700, 600); ctx.scale(zoom, zoom); ctx.translate(-700, -600);
        medina(ctx, t, sand);
        ctx.restore();
        if (t > 2.6) {
          d.grains.forEach(function (gr) {
            var x = (gr[0] + (t - 2.6) * 900 * gr[2] / 5) % (VW + 100) - 50;
            ctx.fillStyle = rgba('#f2d0a0', 0.5); ctx.fillRect(x, gr[1] + Math.sin(t * 3 + gr[3]) * 10, 14 * gr[2] / 4, 2);
          });
        }
      },
      title: function (ctx, t, d, run) {
        // the title on an exit visa, stamped
        var at = 3.2, into = seg(t, at, at + 0.6);
        if (into <= 0) return;
        var k = outBack(into, 1.3);
        ctx.save();
        ctx.translate(800, 640 + (1 - k) * 420);
        ctx.rotate(-0.04 + wobble(t, at + 0.6, 0.03, 8, 3));
        ctx.globalAlpha = run.alpha;
        ctx.fillStyle = '#efe4c8'; roundRect(ctx, -480, -120, 960, 240, 6); ctx.fill();
        ctx.strokeStyle = '#2a5ab8'; ctx.lineWidth = 3; roundRect(ctx, -464, -104, 928, 208, 4); ctx.stroke();
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.font = 'bold 18px ' + SERIF; ctx.fillStyle = '#5a4a3a';
        ctx.fillText('LAISSEZ-PASSER  ~  VISA DE SORTIE  ~  MARRAKECH 1942', 0, -70);
        var name = (run.info.name || 'Dar Zellij').toUpperCase();
        var size = fitSize(ctx, name, 'bold #px ' + SERIF, 84, 700, 0.08);
        ctx.font = 'bold ' + size + 'px ' + SERIF; ctx.fillStyle = '#2a2a3a'; ctx.fillText(name, 0, 6);
        ctx.font = 'italic 20px ' + SERIF; ctx.fillStyle = '#5a4a3a';
        ctx.fillText('a riad in the medina  ~  the Club Sirocco on the roof', 0, 72);
        ctx.save(); ctx.translate(360, 40); ctx.rotate(-0.3);
        ctx.strokeStyle = 'rgba(184,36,42,0.85)'; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(0, 0, 56, 0, TAU); ctx.stroke();
        ctx.font = 'bold 22px ' + SERIF; ctx.fillStyle = 'rgba(184,36,42,0.85)'; ctx.fillText('APPROVED', 0, 2);
        ctx.restore();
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
    var FEZ = [{ t: 'cyl', p: [0, 5.75, 0], s: [1.0, 0.8, 1.0], c: '#b8242a' }];
    /* The courtyard in the sandstorm: the fountain and its zellige, the
       arches, lanterns -- a body by the fountain, a man in a fez with the
       knife, the detective coming through the arch, sand on the wind. */
    Thumbs.registerWorld('wd_riad', {
      sky: { top: '#5a3a2a', horizon: '#d8a060', sun: [-0.7, 0.08, 0.4], clouds: 0.6, tint: '#ffc890' },
      camera: [[16, 9, 18], [-2, 4.5, -4], 50],
      build: function (parts, k) {
        k.box([0, -0.5, 0], [70, 1, 70], '#f2ece0', { dec: 'riad_courtyard', dw: 1 });
        k.shape('cyl', [0, 0.8, 0], [9, 1.6, 9], '#2a7a6a', { dec: 'riad_zellige' });
        k.shape('cyl', [0, 1.55, 0], [8.2, 0.1, 8.2], '#3a8ab8', { m: 'glass', a: 0.8 });
        k.shape('cyl', [0, 2.6, 0], [1.2, 2.0, 1.2], '#e8dcc8');
        k.shape('cyl', [0, 3.8, 0], [3.6, 0.5, 3.6], '#2a7a6a');
        k.shape('sph', [0, 4.6, 0], [1.0, 1.0, 1.0], BRASS, { m: 'metal' });
        for (var c = 0; c < 6; c++) {
          k.shape('cyl', [-20 + c * 7, 5.5, -14], [1.2, 11, 1.2], '#2a7a6a');
          k.shape('cyl', [-14, 5.5, -20 + c * 7], [1.2, 11, 1.2], '#2a7a6a');
        }
        k.box([0, 10.2, -14], [44, 2.4, 0.5], '#f2ead8', { dec: 'riad_arches' });
        k.box([-14, 10.2, 0], [0.5, 2.4, 44], '#f2ead8', { dec: 'riad_arches' });
        k.box([0, 12, -17.4], [44, 1.2, 7], '#7a4a2a');
        k.box([-17.4, 12, 0], [7, 1.2, 44], '#7a4a2a');
        k.box([0, 10, -21], [44, 20, 0.6], '#f2e6d0');
        k.box([-21, 10, 0], [0.6, 20, 44], '#f2e6d0');
        k.box([0, 1.5, -20.6], [44, 3, 0.1], '#2a7a6a', { dec: 'riad_zellige' });
        k.box([-20.6, 1.5, 0], [0.1, 3, 44], '#2a7a6a', { dec: 'riad_zellige' });
        k.box([-3, 3.8, -20.5], [5.4, 7.6, 0.2], '#3a2418');
        for (var l = 0; l < 4; l++) {
          k.shape('cyl', [-10.5 + l * 7, 8.6, -17.4], [1.1, 1.0, 1.1], '#ffc860', { m: 'neon' });
          k.shape('cyl', [-17.4, 8.6, -10.5 + l * 7], [1.1, 1.0, 1.1], '#ffc860', { m: 'neon' });
        }
        [[-10, 9], [9, -10]].forEach(function (p) {
          k.shape('cyl', [p[0], 1.1, p[1]], [2.6, 2.2, 2.6], '#b8583a');
          k.shape('sph', [p[0], 5.4, p[1]], [4.4, 3.6, 4.4], '#2a6a2a');
          for (var o = 0; o < 6; o++) k.shape('sph', [p[0] + Math.cos(o) * 1.8, 5.0, p[1] + Math.sin(o) * 1.8], [0.5, 0.5, 0.5], '#ff9a1a');
        });
        k.player(-6, 6, 0.8, { anim: 'idle', time: 0.0, holding: KNIFE, wear: FEZ, face: 'face_angry' });
        k.player(9.5, 4.5, -2.4, { anim: 'idle', time: 0.4 });
        k.attach(5.2, 0.08, -1.0, 2.2, [
          { t: 'box', p: [0, 0.5, 0], s: [2.0, 1.0, 2.6], c: '#1a1a1e' },
          { t: 'box', p: [0, 0.58, 2.1], s: [1.2, 1.1, 1.2], c: '#f5cd30' },
          { t: 'box', p: [1.45, 0.4, 0.4], s: [0.9, 0.8, 2.4], c: '#1a1a1e' },
          { t: 'box', p: [-1.45, 0.4, 0.2], s: [0.9, 0.8, 2.4], c: '#1a1a1e' },
          { t: 'box', p: [0.55, 0.42, -2.55], s: [0.95, 0.85, 2.6], c: '#1a1a1e' },
          { t: 'box', p: [-0.55, 0.42, -2.55], s: [0.95, 0.85, 2.6], c: '#1a1a1e' },
          { t: 'cyl', p: [0.8, 0.03, 1.2], s: [2.4, 0.04, 1.8], c: '#6a0a12' }]);
        k.player(-11, -9, 0.9, { anim: 'walk', time: 0.6, holding: REVOLVER,
                                 wear: [{ t: 'sph', p: [0, 5.75, 0], s: [2.3, 1.1, 2.3], c: '#e8e0d0' }] });
        // sand streaming through the courtyard
        for (var s = 0; s < 40; s++) {
          var x = -20 + (s * 7.3) % 40, y = 2 + (s * 3.1) % 12, z = -16 + (s * 5.7) % 30;
          k.box([x, y, z], [2.4, 0.08, 0.08], '#e8c08a', { a: 0.6, r: [0, 0.3, 0] });
        }
      }
    });
  }
})(window);
