/* The LZ Aurelia (app/game/maps/events/whodunit/airship.py): its painted
   surfaces, its moving parts, its arrival and its picture.

   Rigs (all airship_*): the four propellers and the diesels' pistons (a
   mechanic at each), cloud banks streaming past below, alongside and above,
   a skein of geese, a biplane that comes to have a look, the ship's shadow
   on the cloud sea, the navigation lights, the rudders and elevators, the
   line's pennant off the top fin, the helm and the elevator wheel (and the
   emergency wheel in the lower fin), the engine telegraphs, the aluminium
   piano and its pianist, pendant lamps that swing when the ship lurches,
   glasses walking along the bar, the wireless operator at his key, a crate
   in the freight room with something alive in it, the mooring winch, the
   sailmaker at her table, a stowaway and his cat in the Empty Cell, the
   slack gas cell's folds, the cells breathing round the bays and along the
   gangway, and the lookout on the top of the hull with his glasses. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var NAVY = '#1e2e58', RED = '#b02838', SILVER = '#c8ccd4', ALU = '#b8bcc6', FABRIC = '#e4d4a8';

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    // art deco carpet: zigzags and fans on deep red
    paint('airship_carpet', function (ctx) {
      ctx.fillStyle = '#7a2232'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#c89a3a'; ctx.lineWidth = 2;
      for (var r = 0; r < 4; r++) {
        ctx.beginPath();
        for (var k = 0; k <= 8; k++) ctx.lineTo(k * 16, r * 32 + 8 + (k % 2) * 12);
        ctx.stroke();
      }
      ctx.fillStyle = 'rgba(30,46,88,0.6)';
      [[32, 64], [96, 64], [64, 16], [64, 112]].forEach(function (p) {
        ctx.beginPath(); ctx.moveTo(p[0], p[1] + 10); ctx.arc(p[0], p[1] + 10, 14, Math.PI, 0); ctx.closePath(); ctx.fill();
      });
      ctx.strokeStyle = '#2a0a12'; ctx.lineWidth = 3; ctx.strokeRect(1.5, 1.5, 125, 125);
    });
    // the corridors' runner: a navy stripe either side
    paint('airship_runner', function (ctx) {
      ctx.fillStyle = '#7a2232'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#1e2e58'; ctx.fillRect(0, 0, 14, 128); ctx.fillRect(114, 0, 14, 128);
      ctx.fillStyle = '#c89a3a'; ctx.fillRect(14, 0, 3, 128); ctx.fillRect(111, 0, 3, 128);
      for (var y = 8; y < 128; y += 32) {
        ctx.beginPath(); ctx.moveTo(64, y); ctx.lineTo(76, y + 12); ctx.lineTo(64, y + 24); ctx.lineTo(52, y + 12); ctx.closePath(); ctx.fill();
      }
    });
    // pale ash parquet in squares
    paint('airship_parquet', function (ctx) {
      for (var i = 0; i < 4; i++) {
        for (var j = 0; j < 4; j++) {
          for (var s = 0; s < 4; s++) {
            ctx.fillStyle = ['#c8a878', '#b89868', '#d0b080', '#a88a5a'][(i + j + s) % 4];
            if ((i + j) % 2) ctx.fillRect(i * 32 + s * 8, j * 32, 8, 32);
            else ctx.fillRect(i * 32, j * 32 + s * 8, 32, 8);
          }
        }
      }
      ctx.strokeStyle = 'rgba(60,40,20,0.35)'; ctx.lineWidth = 1;
      for (var g = 0; g <= 4; g++) { ctx.strokeRect(0, 0, g * 32, g * 32); }
    });
    // the line's routes: the Atlantic, Rio, Lakehurst, the Alps, a dotted line
    paint('airship_map', function (ctx) {
      ctx.fillStyle = '#e8dcb8'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#9ab8c8'; ctx.fillRect(4, 4, 120, 120);
      ctx.fillStyle = '#c8b888';
      ctx.beginPath(); ctx.moveTo(8, 20); ctx.lineTo(40, 14); ctx.lineTo(44, 40); ctx.lineTo(30, 60); ctx.lineTo(36, 90);
      ctx.lineTo(26, 116); ctx.lineTo(16, 80); ctx.lineTo(8, 50); ctx.closePath(); ctx.fill();
      ctx.beginPath(); ctx.moveTo(78, 14); ctx.lineTo(118, 18); ctx.lineTo(120, 70); ctx.lineTo(96, 100); ctx.lineTo(86, 60);
      ctx.lineTo(76, 40); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = '#b02838'; ctx.lineWidth = 2; ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.moveTo(90, 30); ctx.quadraticCurveTo(60, 10, 30, 30); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(90, 30); ctx.quadraticCurveTo(70, 80, 32, 96); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = '#1e2e58'; [[90, 30], [30, 30], [32, 96]].forEach(function (p) { ctx.fillRect(p[0] - 3, p[1] - 3, 6, 6); });
      ctx.fillStyle = '#1e2e58'; ctx.font = 'bold 11px Georgia'; ctx.textAlign = 'center';
      ctx.fillText('AURELIA LINE', 64, 124);
    });
    // the Aurelia over a sea of clouds, in a frame
    paint('airship_voyages', function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, '#2a3470'); g.addColorStop(0.6, '#ffb27a'); g.addColorStop(1, '#f6e2d8');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#ffe8a0'; ctx.beginPath(); ctx.arc(30, 80, 12, 0, TAU); ctx.fill();
      ctx.fillStyle = '#c8ccd4'; ctx.beginPath(); ctx.ellipse(70, 50, 40, 11, -0.05, 0, TAU); ctx.fill();
      ctx.fillStyle = '#9aa0ac'; ctx.fillRect(66, 59, 10, 5);
      ctx.beginPath(); ctx.moveTo(32, 42); ctx.lineTo(24, 34); ctx.lineTo(36, 48); ctx.fill();
      ctx.fillStyle = '#f6e2d8';
      for (var k = 0; k < 9; k++) { ctx.beginPath(); ctx.arc(k * 16, 110 + (k % 2) * 4, 14, 0, TAU); ctx.fill(); }
      ctx.fillStyle = '#6a6274'; ctx.beginPath(); ctx.moveTo(90, 108); ctx.lineTo(104, 78); ctx.lineTo(118, 108); ctx.fill();
      ctx.fillStyle = '#f8e4e4'; ctx.beginPath(); ctx.moveTo(99, 89); ctx.lineTo(104, 78); ctx.lineTo(109, 89); ctx.fill();
    });
    // the gas and ballast board: rows of toggles and gauges
    paint('airship_board', function (ctx) {
      ctx.fillStyle = '#2a2a30'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#c8c0a8';
      for (var i = 0; i < 4; i++) {
        for (var j = 0; j < 3; j++) {
          ctx.beginPath(); ctx.arc(18 + i * 30, 20 + j * 34, 11, 0, TAU); ctx.fill();
          ctx.strokeStyle = '#2a2a30'; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.moveTo(18 + i * 30, 20 + j * 34);
          ctx.lineTo(18 + i * 30 + Math.cos(i + j) * 8, 20 + j * 34 - Math.sin(i + j) * 8); ctx.stroke();
        }
      }
      ctx.fillStyle = '#b02838'; for (var k = 0; k < 8; k++) ctx.fillRect(8 + k * 15, 112, 8, 10);
    });
    // a chart of the Alps with the course laid off in pencil
    paint('airship_chart', function (ctx) {
      ctx.fillStyle = '#efe4c4'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = 'rgba(120,100,70,0.5)'; ctx.lineWidth = 1;
      for (var r = 0; r < 6; r++) {
        ctx.beginPath(); ctx.ellipse(40 + r * 9, 60, 30 - r * 4, 18 - r * 2.5, 0.4, 0, TAU); ctx.stroke();
      }
      ctx.strokeStyle = '#3a3a5a'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(6, 110); ctx.lineTo(60, 64); ctx.lineTo(122, 20); ctx.stroke();
      ctx.fillStyle = '#b02838'; ctx.beginPath(); ctx.arc(60, 64, 4, 0, TAU); ctx.fill();
    });
    // the mail room's pigeonholes' labels
    paint('airship_mail', function (ctx) {
      ctx.fillStyle = '#e8dcb8'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#1e2e58'; ctx.font = 'bold 22px Georgia'; ctx.textAlign = 'center';
      ctx.fillText('LUFTPOST', 64, 52);
      ctx.fillStyle = '#b02838'; ctx.font = 'bold 16px Georgia'; ctx.fillText('PAR AVION', 64, 86);
      for (var k = 0; k < 8; k++) { ctx.fillStyle = k % 2 ? '#b02838' : '#1e2e58'; ctx.fillRect(k * 16, 0, 16, 8); ctx.fillRect(k * 16, 120, 16, 8); }
    });
    paint('airship_noflame', function (ctx) {
      ctx.fillStyle = '#f2f0ea'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#b02838'; ctx.lineWidth = 10;
      ctx.beginPath(); ctx.arc(64, 54, 36, 0, TAU); ctx.stroke();
      ctx.fillStyle = '#e8a030'; ctx.beginPath(); ctx.moveTo(64, 30); ctx.quadraticCurveTo(84, 60, 64, 76);
      ctx.quadraticCurveTo(44, 60, 64, 30); ctx.fill();
      ctx.beginPath(); ctx.moveTo(38, 28); ctx.lineTo(90, 80); ctx.stroke();
      ctx.fillStyle = '#1a1a1a'; ctx.font = 'bold 13px Arial'; ctx.textAlign = 'center';
      ctx.fillText('NO NAKED FLAMES', 64, 114);
    });
    // bottles on glass shelves
    paint('airship_bottles', function (ctx) {
      ctx.fillStyle = '#3a2418'; ctx.fillRect(0, 0, 128, 128);
      var cols = ['#4a8a3a', '#c89a3a', '#8a2a2a', '#d8e8f0', '#5a3a8a', '#e8c060'];
      for (var row = 0; row < 3; row++) {
        ctx.fillStyle = 'rgba(200,220,230,0.5)'; ctx.fillRect(4, 40 + row * 40, 120, 3);
        for (var k = 0; k < 9; k++) {
          ctx.fillStyle = cols[(row * 3 + k) % cols.length];
          var h = 18 + ((k * 7 + row) % 4) * 4;
          ctx.fillRect(8 + k * 13, 40 + row * 40 - h, 8, h);
          ctx.fillRect(10 + k * 13, 40 + row * 40 - h - 6, 4, 6);
        }
      }
    });
    // a dial: the wireless's, the engine car's gauges
    paint('airship_dial', function (ctx) {
      ctx.fillStyle = '#2a2a30'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#e8dcb8';
      [[40, 44], [88, 44]].forEach(function (p) {
        ctx.beginPath(); ctx.arc(p[0], p[1], 22, 0, TAU); ctx.fill();
        ctx.strokeStyle = '#2a2a30'; ctx.lineWidth = 2;
        for (var a = 0; a < 10; a++) {
          var an = Math.PI * 0.8 + a * Math.PI * 1.4 / 9;
          ctx.beginPath(); ctx.moveTo(p[0] + Math.cos(an) * 16, p[1] + Math.sin(an) * 16);
          ctx.lineTo(p[0] + Math.cos(an) * 20, p[1] + Math.sin(an) * 20); ctx.stroke();
        }
      });
      ctx.fillStyle = '#c89a3a'; for (var k = 0; k < 5; k++) { ctx.beginPath(); ctx.arc(20 + k * 22, 100, 7, 0, TAU); ctx.fill(); }
    });
    // the line's crest on the fin: a winged A on navy
    paint('airship_crest', function (ctx) {
      ctx.fillStyle = '#1e2e58'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#f4ecd8';
      ctx.beginPath(); ctx.moveTo(64, 22); ctx.lineTo(92, 100); ctx.lineTo(78, 100); ctx.lineTo(64, 58); ctx.lineTo(50, 100);
      ctx.lineTo(36, 100); ctx.closePath(); ctx.fill();
      ctx.fillRect(48, 76, 32, 9);
      for (var s = -1; s <= 1; s += 2) {
        for (var f = 0; f < 4; f++) {
          ctx.beginPath(); ctx.moveTo(64 + s * 20, 60 + f * 6); ctx.lineTo(64 + s * (58 - f * 6), 50 + f * 9);
          ctx.lineTo(64 + s * (54 - f * 6), 56 + f * 9); ctx.closePath(); ctx.fill();
        }
      }
      ctx.strokeStyle = '#b02838'; ctx.lineWidth = 5; ctx.strokeRect(6, 6, 116, 116);
    });
    // the biplane's banner
    paint('airship_banner', function (ctx) {
      ctx.fillStyle = '#f4ecd8'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#b02838'; ctx.font = 'bold 30px Georgia'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('BON', 64, 40); ctx.fillText('VOYAGE', 64, 86);
    });
  }

  // ================================================================ rigs
  var Rigs = global.Rigs, W = global.WdRig;
  if (Rigs && W) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash;
    var person = W.person, dist = W.dist, mix = W.mix, pose = W.pose, grip = W.grip;
    var HATS = W.HATS, WEAR = W.WEAR, PROPS = W.PROPS, clamp = W.clamp;
    var Z0 = frame([0, 0, 0], 0, 1);           // the world itself, for parts placed in it
    // the crew: the officers in their peaked caps, the mechanics in theirs
    var OFFICER = { hat: 'peaked', hatColour: '#1e2a4a', band: '#141a2a', kit: [{ k: 'tie', c: '#1a1a1a' }] };
    var MECHANIC = { hat: HATS.flatcap, hatColour: '#3a3e44', kit: [{ k: 'neckerchief', c: '#c8302a' }] };
    function viewerAt(ctx) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return v && v.eye ? v.eye : null;
    }
    function viewerNear(ctx, p, r) {
      var e = viewerAt(ctx);
      return !!(e && dist(e, p) < r);
    }
    function rough(ctx) {
      var tw = ctx.twist ? ctx.twist() : null;
      return !!(tw && tw.on);
    }
    // every rig that sways keeps a kick from the last lurch, decaying
    function lurchKick(state, kind, msg) {
      if (kind === 'tw' && msg && msg.what === 'lurch') {
        state.kick = Math.min(1.4, (state.kick || 0) * 0.4 + (msg.p || 1));
        state.dir = [msg.x || 0, msg.z || 0];
      }
    }

    /* A propeller at the back of an engine car: four blades on a spinner,
       turning fast, a faint disc where they blur. */
    Rigs.register('airship_prop', function (spec) {
      var R = spec.r || 5.5, seed = spec.seed || 0;
      return {
        radius: R + 20,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          var hub = child(f, [0, 0, 0], t * 13 + seed, 0, 0);
          pen.part(f, 'sph', [-0.4, 0, 0], [1.8, 1.4, 1.4], '#3a3a40', { m: 'metal' });
          for (var k = 0; k < 4; k++) {
            var b = child(hub, [0, 0, 0], k * Math.PI / 2, 0, 0);
            pen.part(b, 'box', [0, R / 2 + 0.4, 0], [0.3, R, 0.9], '#6a4a2a', { a: 0.55 });
          }
          pen.part(f, 'cyl', [0.1, 0, 0], [R * 2.1, 0.04, R * 2.1], '#d8d8e0', { rz: Math.PI / 2, a: 0.12 });
        }
      };
    });

    /* The diesel's rockers going, its exhaust, the mechanic minding it
       (who grabs for a handhold when the ship lurches). */
    Rigs.register('airship_engine', function (spec, ctx) {
      var side = spec.side || 1, st = {};
      var played = -99;
      return {
        radius: 30,
        event: function (kind, msg) { lurchKick(st, kind, msg); },
        update: function (dt) { st.kick = Math.max(0, (st.kick || 0) - dt * 0.8); },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          for (var k = 0; k < 6; k++) {
            var up = Math.max(0, Math.sin(t * 22 + k * 2.1)) * 0.5;
            pen.part(f, 'cyl', [-1.5 + (k % 3) * 1.5, 0.4 + up, -0.7 + Math.floor(k / 3) * 1.4], [0.7, 0.8, 0.7], '#8a8e96', { m: 'metal' });
          }
          pen.part(f, 'cyl', [1.2, 1.6, 0], [0.6, 3.2, 0.6], '#2a2a30', { m: 'metal' });
          // the mechanic on the car's floor at the diesel's end, minding it
          // with his wrench -- and grabbing for the rail overhead when the
          // ship lurches
          var m = child(f, [3.45, -4.4, -side * 0.9], 0, -Math.PI / 2, 0);
          var hold = st.kick > 0.2;
          var work = Math.max(0, Math.sin(t * 0.7));
          person(pen, m, mix(MECHANIC, hold ? { la: -2.85, ra: -2.75, lx: 0.12, rx: 0.12, lean: -0.08, nod: -0.25, t: t } :
                 mix(pose('idle', t, side + 2), { lean: 0.12, nod: 0.32 + work * 0.1, t: t,
                     aimL: grip(1, 0.45, 0.75 + Math.sin(t * 1.3) * 0.05, 0.12),
                     aimR: grip(-1, -0.35 + work * 0.2, 0.55 + work * 0.7, 0.12), hold: PROPS.wrench, tip: 0.2 })));
          if (pen.near && ctx.sound && t - played > 3.2 && viewerNear(ctx, spec.p, 26)) {
            played = t; ctx.sound('wd_airship_drone', spec.p, 0.5);
          }
        }
      };
    });

    /* Banks of cloud streaming past (the ship is making sixty knots): puffs
       of spheres, peach on their sunward side, wrapping round a box that
       keeps clear of the hull. */
    Rigs.register('airship_clouds', function (spec) {
      var n = spec.n || 8, S = spec.spread || 500, lo = spec.lo || 0, hi = spec.hi || 40;
      var gap = spec.gap || 0, speed = spec.speed || 16, seed = spec.seed || 0, thin = !!spec.thin;
      var clouds = [];
      for (var i = 0; i < n; i++) {
        var side = hash(seed + i * 3) < 0.5 ? -1 : 1;
        var z = side * (gap + hash(seed + i * 5 + 1) * (S - gap));
        var puffs = [];
        var m = 4 + Math.floor(hash(seed + i * 7) * 4);
        for (var k = 0; k < m; k++) {
          puffs.push([(hash(seed + i * 11 + k) - 0.5) * 50, (hash(seed + i * 13 + k) - 0.3) * 10,
                      (hash(seed + i * 17 + k) - 0.5) * 28, 14 + hash(seed + i * 19 + k) * 18]);
        }
        clouds.push({ x0: hash(seed + i * 23) * 2 * S, y: lo + hash(seed + i * 29) * (hi - lo), z: z, puffs: puffs });
      }
      return {
        radius: S * 1.5 + 200,
        at: spec.p,
        draw: function (pen, t) {
          clouds.forEach(function (c) {
            var x = ((c.x0 - t * speed) % (2 * S) + 2 * S) % (2 * S) - S;
            var at = [spec.p[0] + x, c.y, spec.p[2] + c.z];
            if (pen.away(at) > 1200) return;
            c.puffs.forEach(function (p, k) {
              var s = p[3];
              pen.part(Z0, 'sph', [at[0] + p[0], at[1] + p[1], at[2] + p[2]],
                       [s * 1.4, s * (thin ? 0.25 : 0.6), s], k % 3 ? '#fbe8de' : '#f2c8b8', { a: thin ? 0.45 : 0.9 });
            });
          });
        }
      };
    });

    /* A skein of geese, flapping, round the ship and away. */
    Rigs.register('airship_geese', function (spec, ctx) {
      var R = spec.r || 220, n = spec.n || 9;
      var honked = -99;
      return {
        radius: R + 200,
        draw: function (pen, t) {
          var a = t * 0.05;
          var cx = spec.p[0] + Math.cos(a) * R, cz = spec.p[2] + Math.sin(a) * R * 0.7;
          var heading = Math.atan2(-Math.sin(a) * R, Math.cos(a) * R * 0.7);
          var lead = frame([cx, spec.p[1] + Math.sin(t * 0.3) * 6, cz], heading, 1.6);
          for (var i = 0; i < n; i++) {
            var row = Math.ceil(i / 2), sideK = i % 2 ? 1 : -1;
            var g = child(lead, [sideK * row * 3.2, 0, -row * 3.6], 0, 0, 0);
            var flap = Math.sin(t * 6 + i) * 0.6;
            pen.part(g, 'box', [0, 0, 0], [0.9, 0.8, 2.6], '#6a6058');
            pen.part(g, 'box', [0, 0.4, 1.6], [0.4, 0.4, 1.2], '#1a1a1a');
            pen.part(child(g, [0.4, 0.2, 0], 0, 0, flap), 'box', [1.4, 0, 0], [2.8, 0.15, 1.2], '#8a8070');
            pen.part(child(g, [-0.4, 0.2, 0], 0, 0, -flap), 'box', [-1.4, 0, 0], [2.8, 0.15, 1.2], '#8a8070');
          }
          if (ctx.sound && t - honked > 7 && viewerNear(ctx, [cx, spec.p[1], cz], 120)) {
            honked = t; ctx.sound('wd_airship_honk', [cx, spec.p[1], cz], 0.6);
          }
        }
      };
    });

    /* A biplane that comes up to look at the ship: it circles, banking, its
       propeller a blur, a banner streaming behind -- BON VOYAGE -- and when
       it passes close the pilot waves. */
    Rigs.register('airship_biplane', function (spec, ctx) {
      var R = spec.r || 210, buzzed = -99;
      return {
        radius: R + 300,
        draw: function (pen, t) {
          var a = -t * 0.11;
          var r = R * (0.75 + 0.25 * Math.sin(t * 0.07));
          var x = spec.p[0] + Math.cos(a) * r, z = spec.p[2] + Math.sin(a) * r * 0.55;
          var y = spec.p[1] + Math.sin(t * 0.21) * 22;
          var dx = Math.sin(a) * r, dz = -Math.cos(a) * r * 0.55;
          var heading = Math.atan2(dx, dz);
          var f = frame([x, y, z], heading, 1.2);
          var b = child(f, [0, 0, 0], 0, 0, -0.35);
          pen.part(b, 'box', [0, 0, 0], [1.6, 1.6, 7.0], '#c83a2a');
          pen.part(b, 'box', [0, 0.95, 0.6], [13.0, 0.25, 2.0], '#e8d8a8');
          pen.part(b, 'box', [0, -0.75, 0.6], [12.0, 0.25, 2.0], '#e8d8a8');
          for (var s = -1; s <= 1; s += 2) pen.part(b, 'box', [s * 4.2, 0.1, 0.6], [0.18, 1.7, 0.18], '#5a3a24');
          pen.part(b, 'box', [0, 0.6, -3.2], [0.2, 1.6, 1.4], '#c83a2a');
          pen.part(b, 'box', [0, 0.1, -3.3], [4.2, 0.2, 1.2], '#e8d8a8');
          // the pilot in the cockpit (a mannequin to the plane's scale): his
          // flying helmet and his scarf streaming; he waves as he passes
          var near = viewerNear(ctx, [x, y, z], 90);
          var po = { sit: 'chair', seat: 0, scale: 0.62, t: t, hat: HATS.aviator, wear: [WEAR.windscarf('#f2f0ea')],
                     aimR: [-0.35, 0.75, 1.3], nod: -0.05, turn: near ? -0.5 : Math.sin(t * 0.4) * 0.3 };
          if (near) { po.la = -2.65; po.lx = 0.3 + Math.sin(t * 8) * 0.35; } else { po.aimL = [0.6, 0.6, 1.2]; }
          person(pen, child(b, [0, -0.83, -0.4], 0, 0, 0), po);
          var prop = child(b, [0, 0, 3.6], 0, 0, t * 30);
          pen.part(prop, 'box', [0, 0, 0], [5.0, 0.3, 0.1], '#3a2a1a', { a: 0.5 });
          pen.part(b, 'cyl', [0, 0, 3.6], [5.2, 0.04, 5.2], '#d8d8e0', { rx: Math.PI / 2, a: 0.12 });
          // the banner, on a towline, snaking
          for (var k = 0; k < 5; k++) {
            var bz = -6.5 - k * 3.2;
            pen.part(child(b, [Math.sin(t * 5 - k) * 0.4 * k, -1.0, bz], 0, Math.sin(t * 5 - k) * 0.12, 0),
                     'box', [0, 0, 0], [0.06, 2.4, 3.2], '#f4ecd8', k === 2 ? { dec: 'airship_banner' } : {});
          }
          if (near && ctx.sound && t - buzzed > 2.5) { buzzed = t; ctx.sound('wd_airship_biplane', [x, y, z], 0.7); }
        }
      };
    });

    /* The ship's shadow, long, on the cloud sea far below. */
    Rigs.register('airship_shadow', function (spec) {
      var len = spec.len || 260, w = spec.w || 60;
      return {
        radius: 900,
        draw: function (pen, t) {
          var drift = Math.sin(t * 0.05) * 6;
          pen.part(Z0, 'cyl', [spec.p[0] + 60, spec.p[1], spec.p[2] - 70 + drift], [len, 0.06, w], '#5a5070', { a: 0.22 });
          pen.part(Z0, 'cyl', [spec.p[0] - 60, spec.p[1] + 0.02, spec.p[2] - 70 + drift], [w * 0.6, 0.06, w * 1.6], '#5a5070', { a: 0.12 });
        }
      };
    });

    /* The navigation lights: green to starboard, red to port, white fore
       and aft, the tail's strobe. */
    Rigs.register('airship_navlights', function (spec) {
      var pts = spec.pts || [];
      var colours = ['#3aff6a', '#ff3a3a', '#ffffff', '#ffffff', '#ffffff', '#ffc84a'];
      var mid = [0, 0, 0];
      pts.forEach(function (p) { mid[0] += p[0] / pts.length; mid[1] += p[1] / pts.length; mid[2] += p[2] / pts.length; });
      return {
        radius: 400,
        at: mid,
        draw: function (pen, t) {
          pts.forEach(function (p, i) {
            var on = i < 2 ? 1 : (i === 2 || i === 3 ? (Math.sin(t * 4 + i) > 0.6 ? 1 : 0.15) : (Math.sin(t * 2.2) > 0 ? 1 : 0.3));
            pen.part(Z0, 'sph', p, [1.4, 1.4, 1.4], colours[i] || '#ffffff', { m: 'neon', a: 0.4 + on * 0.6 });
            if (on > 0.9) pen.part(Z0, 'sph', p, [4.5, 4.5, 4.5], colours[i] || '#ffffff', { m: 'neon', a: 0.12 });
          });
        }
      };
    });

    /* The rudders and the elevators, hinged on the fins' trailing edges:
       the helmsman's corrections, wilder in rough air. */
    Rigs.register('airship_rudder', function (spec, ctx) {
      var st = {};
      return {
        radius: 140,
        event: function (kind, msg) { lurchKick(st, kind, msg); },
        update: function (dt) { st.kick = Math.max(0, (st.kick || 0) - dt * 0.5); },
        draw: function (pen, t) {
          var wild = rough(ctx) ? 1 : 0;
          var swing = Math.sin(t * 0.4) * 0.12 + Math.sin(t * 1.7) * 0.08 * wild + (st.kick || 0) * 0.15 * Math.sin(t * 5);
          var lift = Math.sin(t * 0.3 + 1) * 0.08 + Math.sin(t * 2.1) * 0.06 * wild;
          var f = frame(spec.p, 0, 1);
          var up = child(f, [0, 0, 0], 0, swing, 0);
          pen.part(up, 'box', [-2.6, 30.0, 0], [5.2, 54.0, 1.2], SILVER);
          pen.part(up, 'box', [-4.9, 30.0, 0], [0.6, 54.0, 1.3], RED);
          var down = child(f, [0, 0, 0], 0, swing, 0);
          pen.part(down, 'box', [-2.6, -28.0, 0], [5.2, 50.0, 1.2], SILVER);
          pen.part(down, 'box', [-4.9, -28.0, 0], [0.6, 50.0, 1.3], RED);
          for (var s = -1; s <= 1; s += 2) {
            var el = child(f, [0, 0, 0], 0, 0, lift * s);
            pen.part(el, 'box', [-2.6, 0, s * 24.0], [5.2, 1.2, 44.0], SILVER);
            pen.part(el, 'box', [-4.9, 0, s * 24.0], [0.6, 1.3, 44.0], NAVY);
          }
        }
      };
    });

    /* The Aurelia Line's pennant streaming from the top of the fin. */
    Rigs.register('airship_pennant', function (spec) {
      return {
        radius: 100,
        draw: function (pen, t) {
          pen.part(Z0, 'cyl', [spec.p[0], spec.p[1] + 3, spec.p[2]], [0.4, 6, 0.4], '#d8b040', { m: 'metal' });
          for (var k = 0; k < 10; k++) {
            var x = spec.p[0] - 1 - k * 2.4;
            var z = spec.p[2] + Math.sin(t * 4 - k * 0.7) * (0.3 + k * 0.18);
            var h = 3.2 - k * 0.25;
            pen.part(Z0, 'box', [x, spec.p[1] + 4.6 - (k * 0.05), z], [2.5, h, 0.12], k % 4 === 3 ? RED : NAVY);
          }
          pen.part(Z0, 'box', [spec.p[0] - 3.4, spec.p[1] + 4.6, spec.p[2] + Math.sin(t * 4 - 1) * 0.4], [1.2, 1.2, 0.14], '#ffd23a');
        }
      };
    });

    /* A wheel: the helm, the elevator wheel, the emergency wheel in the
       lower fin -- turning a little this way and that, spinning in rough
       air, the officer at it holding on. */
    Rigs.register('airship_wheel', function (spec, ctx) {
      var st = {}, R = spec.r || 1.6;
      return {
        radius: 30,
        event: function (kind, msg) { lurchKick(st, kind, msg); },
        update: function (dt) { st.kick = Math.max(0, (st.kick || 0) - dt * 0.6); },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          var turn = Math.sin(t * 0.5) * 0.4 + Math.sin(t * 0.13) * 0.8 + (st.kick || 0) * Math.sin(t * 6) * 1.5 +
                     (rough(ctx) ? Math.sin(t * 2.3) * 0.8 : 0);
          var w = child(f, [0, 0, 0], 0, 0, turn);
          pen.part(w, 'torus', [0, 0, 0], [R * 2, 0.3, R * 2], '#6a4a2a', { rx: Math.PI / 2 });
          pen.part(w, 'cyl', [0, 0, 0], [0.5, 0.5, 0.5], '#c89a3a', { m: 'metal', rx: Math.PI / 2 });
          for (var k = 0; k < 8; k++) {
            var sp = child(w, [0, 0, 0], 0, 0, k * Math.PI / 4);
            pen.part(sp, 'box', [0, R * 0.55, 0], [0.16, R * 1.5, 0.16], '#8a6a44');
          }
          pen.part(f, 'box', [0, 0, 0.5], [0.3, 0.3, 1.0], '#c89a3a', { m: 'metal' });
          if (spec.crew) {
            // the officer behind it, both hands on the rim (they go round
            // with it as far as they can, and slip when it spins)
            var hub = spec.hub || 3.6;
            var man = child(f, [0, -hub, -1.8], 0, 0, 0);
            var g = clamp(turn * 0.35, -0.22, 0.22);
            var rimL = 1.02 - g, rimR = 1.02 + g, hy = hub - 2.0;
            person(pen, man, mix(OFFICER, pose('idle', t, 4), {
              t: t, lean: (st.kick || 0) * 0.1, twist: -g * 0.4, nod: 0.05,
              aimL: [Math.sin(rimL) * R, hy + Math.cos(rimL) * R, 1.8], aimR: [-Math.sin(rimR) * R, hy + Math.cos(rimR) * R, 1.8] }));
          }
        }
      };
    });

    /* The engine telegraphs: four dials, their handles rung over now and
       then, the bell answering from the cars. */
    Rigs.register('airship_telegraph', function (spec, ctx) {
      var n = spec.n || 4, dx = spec.dx || 1.3, rang = -99;
      return {
        radius: 30,
        draw: function (pen, t) {
          for (var k = 0; k < n; k++) {
            var f = frame([spec.p[0] + k * dx, spec.p[1], spec.p[2]], Math.PI, 1);
            pen.part(f, 'cyl', [0, 0.9, 0], [1.2, 0.3, 1.2], '#f4ecd8', { rx: Math.PI / 2 });
            pen.part(f, 'cyl', [0, 0.9, -0.17], [1.3, 0.1, 1.3], '#c89a3a', { m: 'metal', rx: Math.PI / 2 });
            var phase = Math.floor((t + k * 7) / 9);
            var pos = (hash(phase * 13 + k) - 0.5) * 2.2;
            var h = child(f, [0, 0.9, 0.25], 0, 0, pos);
            pen.part(h, 'box', [0, 0.45, 0], [0.12, 0.9, 0.12], '#2a2a30');
            pen.part(h, 'box', [0, 0.95, 0], [0.5, 0.25, 0.3], '#c89a3a', { m: 'metal' });
          }
          var change = Math.floor(t / 9);
          if (ctx.sound && change !== rang && viewerNear(ctx, spec.p, 30)) { rang = change; ctx.sound('wd_airship_ding', spec.p, 0.6); }
        }
      };
    });

    /* The aluminium baby grand: its lid propped, the pianist at it, notes
       going up; near enough and you hear him. */
    Rigs.register('airship_piano', function (spec, ctx) {
      var played = -99, st = {};
      return {
        radius: 40,
        event: function (kind, msg) { lurchKick(st, kind, msg); },
        update: function (dt) { st.kick = Math.max(0, (st.kick || 0) - dt * 0.6); },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          // the lid, propped open on its stick behind the music desk
          var lid = child(f, [0, 3.55, -2.1], -0.55, 0, 0);
          pen.part(lid, 'box', [0, 0, 2.1], [5.0, 0.1, 4.2], '#d8dce4', { m: 'metal' });
          pen.part(f, 'box', [1.8, 4.5, 0.2], [0.1, 1.9, 0.1], '#8a8e96');
          pen.part(f, 'box', [0, 3.9, 1.8], [2.4, 0.9, 0.1], '#d8dce4', { m: 'metal' });
          // the pianist on the bench, playing (the lurches throw his hands)
          var man = child(f, [0, 0, 3.9], 0, Math.PI, 0);
          var k = st.kick || 0;
          person(pen, man, {
            t: t, sit: 'chair', seat: 1.8, wear: [WEAR.bowtie('#1a1a1e'), WEAR.waistcoat('#1a1a1e')],
            lean: 0.1, nod: 0.28 + Math.sin(t * 2) * 0.08, sway: Math.sin(t * 0.8) * 0.05,
            aimL: grip(1, 0.42 + Math.sin(t * 1.3) * 0.25, 1.06 + Math.max(0, Math.sin(t * 9)) * 0.12 + k * 1.1, 0.1),
            aimR: grip(-1, -0.42 + Math.sin(t * 0.9) * 0.25, 1.06 + Math.max(0, Math.cos(t * 11)) * 0.12 + k * 0.9, 0.1) });
          // the notes
          for (var n = 0; n < 4; n++) {
            var u = ((t * 0.5 + n * 0.25) % 1);
            pen.part(f, 'box', [Math.sin(n * 2 + t) * 1.2, 4.4 + u * 4, 1.6 - u * 1.5], [0.35, 0.5, 0.1], '#1a1a2a', { a: 1 - u });
          }
          if (ctx.sound && pen.near && t - played > 6.4 && viewerNear(ctx, spec.p, 24)) {
            played = t; ctx.sound('wd_airship_piano', spec.p, 0.7);
          }
        }
      };
    });

    /* A pendant lamp: a frosted globe on its cord, swinging when the ship
       lurches. */
    Rigs.register('airship_pendant', function (spec) {
      var drop = spec.drop || 3, st = {}, big = !!spec.big;
      return {
        radius: 30,
        event: function (kind, msg) { lurchKick(st, kind, msg); },
        update: function (dt) { st.kick = Math.max(0, (st.kick || 0) - dt * 0.35); },
        draw: function (pen, t) {
          var k = st.kick || 0, d = st.dir || [0, 1];
          var amp = 0.04 + k * 0.35;
          var sw = Math.sin(t * 2.1) * amp;
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], d[1] * sw, 0, -d[0] * sw + Math.sin(t * 0.7) * 0.02);
          pen.part(f, 'cyl', [0, -drop / 2, 0], [0.1, drop, 0.1], '#2a2a30');
          pen.part(f, 'cyl', [0, -drop, 0], [big ? 2.4 : 1.4, 0.3, big ? 2.4 : 1.4], '#c89a3a', { m: 'metal' });
          pen.part(f, 'sph', [0, -drop - (big ? 1.0 : 0.6), 0], big ? [2.6, 2.0, 2.6] : [1.5, 1.2, 1.5], '#fff4d8', { m: 'neon' });
        }
      };
    });

    /* Glasses on the bar: they walk along it when the ship lurches, and
       ring. */
    Rigs.register('airship_glasses', function (spec, ctx) {
      var st = {}, slide = 0, clinked = -99;
      return {
        radius: 25,
        event: function (kind, msg) {
          lurchKick(st, kind, msg);
          if (kind === 'tw' && msg && msg.what === 'lurch') {
            slide = Math.max(-2, Math.min(2, slide + (msg.z || msg.x || 0) * 0.5));
            if (ctx.sound && viewerNear(ctx, spec.p, 30)) ctx.sound('wd_airship_clink', spec.p, 0.7);
          }
        },
        update: function (dt) { st.kick = Math.max(0, (st.kick || 0) - dt); slide *= Math.pow(0.6, dt * 0.1); },
        draw: function (pen, t) {
          var k = st.kick || 0;
          for (var i = 0; i < 6; i++) {
            var x = spec.p[0] - 3 + i * 1.2 + slide * (0.5 + hash(i) * 0.5);
            var hop = k > 0.2 ? Math.abs(Math.sin(t * 20 + i)) * 0.15 * k : 0;
            pen.part(Z0, 'cyl', [x, spec.p[1] + 0.35 + hop, spec.p[2] + (i % 2 ? 0.3 : -0.3)], [0.4, 0.7, 0.4], '#d8f0ff', { m: 'glass', a: 0.6 });
            if (i % 2) pen.part(Z0, 'cyl', [x, spec.p[1] + 0.2 + hop, spec.p[2] + 0.3], [0.32, 0.3, 0.32], i % 4 === 1 ? '#c8402a' : '#e8c060');
          }
          pen.part(Z0, 'cyl', [spec.p[0] + 3.2 + slide * 0.3, spec.p[1] + 0.7, spec.p[2]], [0.6, 1.4, 0.6], '#d8dce4', { m: 'metal' });
        }
      };
    });

    /* The wireless operator at his key, the sets' valves glowing, the
       Morse going out. */
    Rigs.register('airship_radio', function (spec, ctx) {
      var sent = -99;
      return {
        radius: 30,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          var tap = Math.sin(t * 18) > 0.3 && Math.sin(t * 2.3) > -0.2 ? 0.25 : 0;
          // the operator at his table in his headphones, his hand on the key
          var man = child(f, [0, 0, -2.0], 0, 0, 0);
          // (on a tall stool of his own, his feet on its ring)
          pen.part(man, 'cyl', [0, 1.5, -0.1], [1.4, 0.2, 1.4], '#3a3a40', { m: 'metal' });
          pen.part(man, 'cyl', [0, 0.75, -0.1], [0.24, 1.5, 0.24], '#5a5e66', { m: 'metal' });
          pen.part(man, 'cyl', [0, 0.04, -0.1], [1.2, 0.08, 1.2], '#3a3a40', { m: 'metal' });
          pen.part(man, 'torus', [0, 1.02, 0.2], [1.5, 0.1, 1.5], '#8a8e96', { m: 'metal' });
          person(pen, man, { t: t, sit: 'chair', seat: 1.6, hat: HATS.headset, kit: [{ k: 'tie', c: NAVY }],
                             lean: 0.1, nod: 0.3 + Math.sin(t * 0.5) * 0.05,
                             aimL: grip(1, 0.6, 0.82 + Math.max(0, Math.sin(t * 0.37)) * 0.25, 0.1),
                             aimR: grip(-1, -0.4, 0.82 + tap * 0.4, 0.1) });
          for (var k = 0; k < 3; k++) {
            for (var v = 0; v < 3; v++) {
              var on = Math.sin(t * (3 + k) + v * 2) > 0 ? 1 : 0.3;
              pen.part(f, 'box', [-2.4 + k * 2.6 + (v - 1) * 0.5, 4.6, 2.43], [0.3, 0.3, 0.06], v === 1 ? '#ff6a3a' : '#ffd23a', { m: 'neon', a: on });
            }
          }
          if (ctx.sound && pen.near && t - sent > 4 && viewerNear(ctx, spec.p, 20)) { sent = t; ctx.sound('wd_airship_morse', spec.p, 0.5); }
        }
      };
    });

    /* A crate in the freight room, stencilled for a circus in Milan, with
       something in it: the lid bumps, eyes catch the light between the
       slats, it growls if you come close. */
    Rigs.register('airship_bearcrate', function (spec, ctx) {
      var growled = -99;
      return {
        radius: 25,
        draw: function (pen, t) {
          var near = viewerNear(ctx, spec.p, 10);
          var bump = Math.max(0, Math.sin(t * (near ? 3.1 : 0.9))) * (near ? 0.5 : 0.18);
          var f = frame([spec.p[0], spec.p[1] + bump, spec.p[2]], Math.sin(t * 2) * 0.03, 1);
          pen.part(f, 'box', [0, 0.12, 0], [2.2, 0.25, 2.2], '#7a5a3a');
          var glint = 0.6 + 0.4 * Math.sin(t * 5);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(Z0, 'sph', [spec.p[0] + 1.05, spec.p[1] - 0.7, spec.p[2] + s * 0.35], [0.22, 0.22, 0.22], '#ffd23a', { m: 'neon', a: glint });
          }
          if (near) pen.part(Z0, 'box', [spec.p[0] + 1.1, spec.p[1] - 1.6, spec.p[2] + Math.sin(t * 3) * 0.5], [0.4, 0.5, 0.7], '#3a2a1e');
          if (near && ctx.sound && t - growled > 4) { growled = t; ctx.sound('wd_airship_growl', spec.p, 0.8); }
        }
      };
    });

    /* The mooring winch's drum turning, a line coming off it. */
    Rigs.register('airship_winch', function (spec) {
      return {
        radius: 25,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1);
          var d = child(f, [0, 0, 0], 0, 0, t * 0.4);
          pen.part(d, 'cyl', [0, 0, 0], [2.0, 8.2, 2.0], '#6a5a44', { rx: Math.PI / 2 });
          for (var k = 0; k < 6; k++) pen.part(d, 'cyl', [0, 0, -3.5 + k * 1.4], [2.3, 0.5, 2.3], '#c8b888', { rx: Math.PI / 2 });
          pen.part(f, 'box', [1.1, -1.2, 2.0], [0.18, 2.4, 0.18], '#c8b888');
        }
      };
    });

    /* The sailmaker stitching a patch for the Empty Cell. */
    Rigs.register('airship_sailmaker', function (spec) {
      return {
        radius: 25,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          // on his stool at the cutting table, stitching the patch spread on
          // it: the left hand holding it flat, the right drawing the needle
          // up and out to the length of the thread
          var pull = Math.max(0, Math.sin(t * 2.2));
          var fr = person(pen, f, { t: t, sit: 'chair', seat: 1.55, hat: 'beanie', hatColour: '#5a4a3a',
                                    kit: [{ k: 'apron', c: '#8a6a44' }], nod: 0.45, lean: 0.14,
                                    aimL: grip(1, 0.3, 1.02, 0.14), aimR: grip(-1, -0.2 - pull * 0.6, 1.02 + pull * 0.8, 0.14) });
          pen.part(f, 'box', [0, 1.3, 0], [2.0, 0.5, 1.6], '#6a5a44');
          if (fr && pen.near) pen.rod(Rigs.point(fr.hand.l, [-0.3, -0.1, 0.2]), fr.hand.r.p, 0.03, '#f2ead8');
        }
      };
    });

    /* Up on the Empty Cell's far ledge, a stowaway and his cat. He ducks
       under his blanket when anybody comes near; the cat does not. */
    Rigs.register('airship_stowaway', function (spec, ctx) {
      var hide = 0;
      return {
        radius: 40,
        update: function (dt) {
          var want = viewerNear(ctx, spec.p, 16) ? 1 : 0;
          hide += (want - hide) * Math.min(1, dt * 3);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          if (hide < 0.6) {
            // sat on the ledge with his knees up, in his cap, a crust in his
            // hand; he ducks down under the blanket
            person(pen, child(f, [0, -hide * 2.4, -0.3], 0, 0, 0), {
              t: t, sit: 'ground', seat: 0.35, hat: HATS.flatcap, hatColour: '#4a4038', kit: [{ k: 'scarf', c: '#6a7a5a' }],
              lk: 0, rk: 0, nod: Math.sin(t * 0.3) * 0.3 + hide * 0.6, turn: Math.sin(t * 0.21) * 0.5,
              aimL: [0.6, 0.55, 1.4], aimR: [-0.55, 0.6 + Math.max(0, Math.sin(t * 0.6)) * 1.5, 1.2] });
          }
          pen.part(f, 'box', [0, 0.4 + (1 - hide) * 0.2, 0.2], [3.2, 0.8 + hide * 1.6, 2.4], '#8a5a4a');
          // the cat, washing
          var c = child(f, [1.9, 0, 1.0], 0, -0.6, 0);
          pen.part(c, 'box', [0, 0.45, 0], [0.6, 0.6, 1.2], '#e89a3a');
          pen.part(c, 'box', [0, 0.95, 0.55], [0.6, 0.55, 0.55], '#e89a3a');
          pen.part(c, 'box', [-0.18, 1.3, 0.55], [0.14, 0.2, 0.1], '#e89a3a');
          pen.part(c, 'box', [0.18, 1.3, 0.55], [0.14, 0.2, 0.1], '#e89a3a');
          pen.part(child(c, [0, 0.4, -0.6], 0.8 + Math.sin(t * 2) * 0.3, 0, 0), 'box', [0, 0.5, 0], [0.14, 1.0, 0.14], '#e89a3a');
        }
      };
    });

    /* The slack gas cell: its folds hanging from the top of the Empty Cell
       on the far side, moving in the draught. */
    Rigs.register('airship_slackcell', function (spec, ctx) {
      var w = spec.w || 20, drop = spec.drop || 36, st = {};
      return {
        radius: 80,
        event: function (kind, msg) { lurchKick(st, kind, msg); },
        update: function (dt) { st.kick = Math.max(0, (st.kick || 0) - dt * 0.4); },
        draw: function (pen, t) {
          // the girder it hangs from, then the sheets: each a run of thin
          // panels down its drop, bellying out and stirring in the draught
          pen.part(Z0, 'box', [spec.p[0], spec.p[1] + 0.4, spec.p[2]], [w + 2, 0.6, 0.6], '#a8acb4', { m: 'metal' });
          var n = 7, segs = 9, k = st.kick || 0;
          for (var i = 0; i < n; i++) {
            var x = spec.p[0] - w / 2 + (i + 0.5) * w / n;
            for (var j = 0; j < segs; j++) {
              var u = (j + 0.5) / segs;
              var y = spec.p[1] - u * drop;
              var belly = Math.sin(u * Math.PI) * (2.2 + (i % 3) * 0.8);
              var stir = Math.sin(t * 0.6 + i * 1.3 + u * 2.2) * (0.5 + u * 0.9) * (1 + k * 1.5);
              pen.part(Z0, 'box', [x, y, spec.p[2] + belly + stir + (i % 2) * 0.6],
                       [w / n + 0.8, drop / segs + 0.3, 0.16], i % 2 ? '#ecdcb4' : '#dcc89c', { a: 0.9 });
            }
          }
        }
      };
    });

    /* The gas cells either side of a bay, breathing: panels of fabric a
       little proud of the cell walls, swelling and settling. */
    Rigs.register('airship_cells', function (spec) {
      var x0 = spec.x0, x1 = spec.x1;
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          [[x0, 1], [x1, -1]].forEach(function (side) {
            for (var i = 0; i < 4; i++) {
              for (var j = 0; j < 3; j++) {
                var z = -18 + i * 12, y = 16 + j * 14;
                if (Math.abs(z) < 5 && Math.abs(y - 36) < 6) continue;
                var swell = 0.25 + 0.2 * Math.sin(t * 0.5 + i + j * 1.7);
                pen.part(Z0, 'box', [side[0] + side[1] * (0.15 + swell / 2), y, z], [swell, 11, 10], FABRIC, { a: 0.5 });
              }
            }
          });
        }
      };
    });

    /* The ring girders' trusses across the walls of a bay: duralumin
       lattice, every panel braced corner to corner. */
    Rigs.register('airship_truss', function (spec) {
      var x0 = spec.x0, x1 = spec.x1, bars = [];
      // panels (z0, z1, y0, y1) on each wall, clear of the keel's and the
      // gangway's openings
      for (var zi = -4; zi < 4; zi++) {
        for (var yi = 0; yi < 8; yi++) {
          var za = zi * 5 + 0.2, zb = zi * 5 + 4.8, ya = 12 + yi * 6, yb = ya + 5.6;
          var half = 30.5 - 2.5 - Math.abs(ya + 3 - 34) * 0.55;
          if (Math.abs(za) > half || Math.abs(zb) > half) continue;
          if (za < 3.5 && zb > -3.5 && ya < 41 && yb > 31) continue;
          bars.push([za, zb, ya, yb]);
        }
      }
      return {
        radius: 70,
        draw: function (pen) {
          if (!pen.near) return;
          [[x0, 0.25], [x1, -0.25]].forEach(function (wall) {
            var x = spec.p[0] - (x0 + x1) / 2 + wall[0] + wall[1];
            bars.forEach(function (b) {
              var cz = spec.p[2] + (b[0] + b[1]) / 2, cy = (b[2] + b[3]) / 2;
              var w = b[1] - b[0], h = b[3] - b[2], len = Math.hypot(w, h), ang = Math.atan2(h, w);
              var f = frame([x, cy, cz], Math.PI / 2, 1);
              pen.part(f, 'box', [0, 0, 0], [len, 0.22, 0.18], '#c8ccd4', { m: 'metal', rz: ang });
              pen.part(f, 'box', [0, 0, 0], [len, 0.22, 0.18], '#c8ccd4', { m: 'metal', rz: -ang });
              pen.part(f, 'box', [0, h / 2, 0], [w, 0.3, 0.22], '#a8acb4', { m: 'metal' });
            });
          });
        }
      };
    });

    /* The cells along the gangway: soft bulges between the frames. */
    Rigs.register('airship_gasbags', function (spec) {
      var x0 = spec.x0, x1 = spec.x1;
      return {
        radius: (x1 - x0) / 2 + 40,
        at: [spec.p[0] + (x0 + x1) / 2, spec.p[1] + 4, spec.p[2]],
        draw: function (pen, t) {
          for (var x = x0 + 4; x < x1 - 2; x += 8) {
            var at = [spec.p[0] + x, spec.p[1] + 4, spec.p[2]];
            if (pen.away(at) > 70) continue;
            for (var s = -1; s <= 1; s += 2) {
              var swell = 0.18 + 0.14 * Math.sin(t * 0.6 + x * 0.3 + s);
              pen.part(Z0, 'box', [at[0], at[1], spec.p[2] + s * (2.95 - swell / 2)], [6.4, 6.6, swell], FABRIC, { a: 0.55 });
            }
          }
        }
      };
    });

    /* The lookout on the top of the hull, his glasses sweeping the sky; he
       points the biplane out when it comes, and crouches in rough air. */
    Rigs.register('airship_lookout', function (spec, ctx) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var crouch = rough(ctx);
          var f = frame(spec.p, (spec.yaw || 0) + Math.sin(t * 0.25) * 1.2, 1);
          // in his watch cap, his scarf streaming in the slipstream: the
          // glasses up at the sky, or down in a crouch with a hand on the
          // platform when the air is rough
          var look = { t: t, hat: 'beanie', hatColour: '#2a3a4a', wear: [WEAR.windscarf('#c8302a')] };
          person(pen, f, mix(look, crouch ?
            { ll: -1.05, rl: -1.05, lk: 1.05, rk: 1.05, bob: -0.46, lean: 0.45, nod: -0.4, spread: 0.12,
              aimL: [0.9, -0.3, 1.2], aimR: [-0.9, -0.3, 1.2] } :
            mix(pose('idle', t, 7), { aimL: [0.18, 2.8, 1.3], aimR: [-0.18, 2.8, 1.3], hold: 'binoculars', nod: -0.2 })));
        }
      };
    });
  }

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('wd_airship_drone', function (vol) {
      this.tone({ type: 'sawtooth', freq: 62, freqEnd: 64, dur: 3.4, gain: 0.04 * vol });
      this.tone({ type: 'square', freq: 124, freqEnd: 126, dur: 3.4, gain: 0.015 * vol });
    });
    GA.register('wd_airship_piano', function (vol) {
      // a few bars of something from a revue
      var tune = [523, 659, 784, 659, 698, 587, 523, 494, 523, 659, 784, 1046];
      tune.forEach(function (f, i) {
        this.later(i * 260, function () {
          this.tone({ type: 'triangle', freq: f, dur: 0.5, gain: 0.05 * vol });
          if (i % 2 === 0) this.tone({ type: 'sine', freq: f / 2, dur: 0.6, gain: 0.03 * vol });
        });
      }, this);
    });
    GA.register('wd_airship_morse', function (vol) {
      var code = [1, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1];
      var at = 0;
      code.forEach(function (c) {
        var len = c ? 180 : 70;
        this.later(at, function () { this.tone({ type: 'sine', freq: 880, dur: len / 1000, gain: 0.04 * vol }); });
        at += len + 70;
      }, this);
    });
    GA.register('wd_airship_growl', function (vol) {
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 48, dur: 1.1, gain: 0.09 * vol });
      this.noise({ filter: 'lowpass', freq: 400, freqEnd: 180, dur: 1.0, gain: 0.12 * vol });
    });
    GA.register('wd_airship_clink', function (vol) {
      [2600, 3100, 2800].forEach(function (f, i) {
        this.later(i * 60, function () { this.tone({ type: 'sine', freq: f, dur: 0.25, gain: 0.04 * vol }); });
      }, this);
    });
    GA.register('wd_airship_ding', function (vol) {
      this.tone({ type: 'sine', freq: 1320, dur: 0.6, gain: 0.06 * vol });
      this.later(140, function () { this.tone({ type: 'sine', freq: 1320, dur: 0.6, gain: 0.05 * vol }); });
    });
    GA.register('wd_airship_honk', function (vol) {
      [0, 220, 380].forEach(function (d) {
        this.later(d, function () { this.tone({ type: 'square', freq: 330, freqEnd: 300, dur: 0.16, gain: 0.03 * vol }); });
      }, this);
    });
    GA.register('wd_airship_biplane', function (vol) {
      this.tone({ type: 'sawtooth', freq: 120, freqEnd: 90, dur: 2.2, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 300, dur: 2.0, gain: 0.05 * vol });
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

    function ship(ctx, x, y, s, t) {
      // the Aurelia side on: the silver hull, the fins, the cars, the name
      ctx.save();
      ctx.translate(x, y); ctx.scale(s, s);
      ctx.fillStyle = '#9aa0ac';
      ctx.beginPath(); ctx.moveTo(-330, -6); ctx.lineTo(-420, -110); ctx.lineTo(-372, -112); ctx.lineTo(-300, -40); ctx.fill();
      ctx.beginPath(); ctx.moveTo(-330, 6); ctx.lineTo(-420, 110); ctx.lineTo(-372, 112); ctx.lineTo(-300, 40); ctx.fill();
      var g = ctx.createLinearGradient(0, -80, 0, 80);
      g.addColorStop(0, '#f0e4dc'); g.addColorStop(0.45, '#c8ccd4'); g.addColorStop(1, '#6a6474');
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.ellipse(0, 0, 360, 72, 0, 0, TAU); ctx.fill();
      ctx.strokeStyle = 'rgba(90,90,110,0.35)'; ctx.lineWidth = 2;
      for (var r = -300; r <= 300; r += 50) {
        var hh = 72 * Math.sqrt(Math.max(0, 1 - (r / 360) * (r / 360)));
        ctx.beginPath(); ctx.moveTo(r, -hh); ctx.lineTo(r, hh); ctx.stroke();
      }
      ctx.fillStyle = '#b02838'; ctx.fillRect(-250, -10, 160, 5);
      ctx.fillStyle = '#1e2e58'; ctx.font = 'bold 30px ' + SERIF; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('LZ AURELIA', 120, -4);
      // the promenade's windows, lit
      for (var w = -120; w < 90; w += 16) {
        ctx.fillStyle = rgba('#ffd88a', 0.7 + 0.3 * Math.sin(t * 2 + w));
        ctx.fillRect(w, 34, 11, 9);
      }
      // the control car, the engine cars and their propellers
      ctx.fillStyle = '#1e2e58'; roundRect(ctx, 210, 66, 70, 22, 8); ctx.fill();
      ctx.fillStyle = '#ffd88a'; ctx.fillRect(250, 70, 22, 8);
      [[-40, 92], [-190, 86]].forEach(function (e) {
        ctx.strokeStyle = '#8a909c'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.moveTo(e[0] + 10, e[1] - 12); ctx.lineTo(e[0] + 30, 52); ctx.stroke();
        ctx.fillStyle = '#c8ccd4'; roundRect(ctx, e[0], e[1] - 10, 46, 20, 8); ctx.fill();
        var bl = Math.sin(t * 40) * 16;
        ctx.fillStyle = 'rgba(60,40,30,0.6)'; ctx.fillRect(e[0] - 6, e[1] - Math.abs(bl), 4, Math.abs(bl) * 2);
      });
      ctx.restore();
    }

    function sky(ctx, t, d) {
      var g = ctx.createLinearGradient(0, 0, 0, VH);
      g.addColorStop(0, '#22285e'); g.addColorStop(0.45, '#c86a7a'); g.addColorStop(0.62, '#ffb27a'); g.addColorStop(1, '#f6e2d8');
      ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
      additive(ctx, function () {
        dot(ctx, '#ffd890', 380, 560, 420, 0.55);
        dot(ctx, '#fff4c0', 380, 560, 120, 0.9);
      });
      ctx.fillStyle = '#ffe8a8'; ctx.beginPath(); ctx.arc(380, 560, 58, 0, TAU); ctx.fill();
      // the Alps standing out of the cloud sea, pink on their sunward side
      d.peaks.forEach(function (p) {
        ctx.fillStyle = '#5a5268';
        ctx.beginPath(); ctx.moveTo(p[0] - p[2], 660); ctx.lineTo(p[0], 660 - p[1]); ctx.lineTo(p[0] + p[2], 660); ctx.fill();
        ctx.fillStyle = '#f8d8d8';
        ctx.beginPath(); ctx.moveTo(p[0] - p[2] * 0.3, 660 - p[1] * 0.7); ctx.lineTo(p[0], 660 - p[1]);
        ctx.lineTo(p[0] + p[2] * 0.3, 660 - p[1] * 0.7); ctx.fill();
      });
      // the cloud sea, rolling past
      for (var row = 0; row < 3; row++) {
        ctx.fillStyle = ['#f6e2d8', '#f2d0c8', '#fbeee4'][row];
        for (var k = 0; k < 14; k++) {
          var x = ((k * 150 - t * (40 + row * 30)) % 2100 + 2100) % 2100 - 200;
          ctx.beginPath(); ctx.arc(x, 650 + row * 70 + (k % 3) * 10, 90 + (k % 4) * 20, 0, TAU); ctx.fill();
        }
      }
    }

    Intro.register('wd_airship', {
      name: 'The LZ Aurelia',
      tagline: 'Sixty passengers, a hundred tons of hydrogen, the Alps at sunset -- and a murderer with nowhere to get off.',
      accent: '#9fd8ff',
      cues: [[0.2, 'wd_airship_drone', 0.8], [1.6, 'wd_gust', 0.6], [2.6, 'wd_seatbelt', 0.6], [3.2, 'wd_airship_ding', 0.6],
             [4.4, 'wd_sting', 0.5]],
      shakes: [[2.7, 0.5, 6]],
      tagY: 492, tagAt: 4.0,
      setup: function (r) {
        var d = { peaks: [], birds: [] };
        for (var i = 0; i < 9; i++) d.peaks.push([between(r, 0, VW), between(r, 110, 260), between(r, 120, 220)]);
        for (var k = 0; k < 7; k++) d.birds.push([between(r, -200, 0), between(r, 120, 260), between(r, 0, 6)]);
        return d;
      },
      draw: function (ctx, t, d) {
        sky(ctx, t, d);
        // the ship comes in bow first from the left, passing before the
        // sun; the camera closes on her as she goes
        var come = outCubic(seg(t, 0.0, 2.8));
        var zoom = 1 + seg(t, 2.4, 3.6) * 0.9;
        ctx.save();
        ctx.translate(800, 420); ctx.scale(zoom, zoom); ctx.translate(-800, -420);
        var lurch = Math.sin(seg(t, 2.6, 3.4) * Math.PI * 3) * 14 * (1 - seg(t, 3.0, 3.8));
        ctx.save(); ctx.translate(0, lurch); ctx.rotate(lurch * 0.002);
        ship(ctx, lerp(-420, 780, come), 330, 1.05, t);
        ctx.restore();
        ctx.restore();
        // geese going the other way
        ctx.strokeStyle = '#3a3048'; ctx.lineWidth = 3;
        d.birds.forEach(function (b, i) {
          var bx = b[0] + t * 160 + i * 30, by = b[1] + Math.abs(i - 3) * 14;
          var fl = Math.sin(t * 10 + b[2]) * 8;
          ctx.beginPath(); ctx.moveTo(bx - 12, by - fl); ctx.lineTo(bx, by); ctx.lineTo(bx + 12, by - fl); ctx.stroke();
        });
      },
      title: function (ctx, t, d, run) {
        // the title comes on an airmail envelope, stamped and postmarked
        var at = 3.0, into = seg(t, at, at + 0.6);
        if (into <= 0) return;
        var k = outBack(into, 1.3);
        ctx.save();
        ctx.translate(800, 676 + (1 - k) * 400);
        ctx.rotate(-0.03 + wobble(t, at + 0.6, 0.03, 8, 3));
        ctx.globalAlpha = run.alpha;
        ctx.fillStyle = '#f6f0e2'; roundRect(ctx, -480, -110, 960, 220, 8); ctx.fill();
        for (var i = 0; i < 40; i++) {
          ctx.fillStyle = i % 2 ? '#b02838' : '#1e2e58';
          ctx.fillRect(-480 + i * 24, -110, 12, 10); ctx.fillRect(-468 + i * 24, 100, 12, 10);
        }
        ctx.fillStyle = '#1e2e58'; ctx.font = 'bold 18px ' + SERIF; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
        ctx.fillText('PAR AVION  ~  BY AIRSHIP  ~  LUFTPOST', -440, -72);
        var name = (run.info.name || 'The LZ Aurelia').toUpperCase();
        ctx.textAlign = 'center';
        var size = fitSize(ctx, name, 'bold #px ' + SERIF, 74, 700, 0.04);
        ctx.font = 'bold ' + size + 'px ' + SERIF;
        ctx.fillStyle = 'rgba(0,0,0,0.2)'; ctx.fillText(name, -37, 13);
        ctx.fillStyle = '#1a1a2a'; ctx.fillText(name, -40, 10);
        ctx.font = 'italic 20px ' + SERIF; ctx.fillStyle = '#5a4a3a';
        ctx.fillText('Friedrichshafen to Milan, over the Alps, by night', -40, 70);
        // the stamp and its postmark
        ctx.fillStyle = '#c8ccd4'; ctx.fillRect(330, -86, 110, 120);
        ctx.strokeStyle = '#1e2e58'; ctx.lineWidth = 3; ctx.strokeRect(336, -80, 98, 108);
        ctx.fillStyle = '#1e2e58'; ctx.beginPath(); ctx.ellipse(385, -26, 36, 10, 0, 0, TAU); ctx.fill();
        ctx.strokeStyle = 'rgba(40,40,60,0.7)'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.arc(330, -30, 46, 0, TAU); ctx.stroke();
        for (var wv = 0; wv < 4; wv++) {
          ctx.beginPath(); ctx.moveTo(380, -50 + wv * 12);
          for (var sx = 0; sx < 6; sx++) ctx.quadraticCurveTo(392 + sx * 14, -56 + wv * 12, 402 + sx * 14, -50 + wv * 12);
          ctx.stroke();
        }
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
    /* On top of the hull at sunset, the cloud sea below and a peak beyond:
       the murderer on the walk with the knife out, the detective coming up
       out of the hatch, the lookout's glasses dropped at the rail. */
    Thumbs.registerWorld('wd_airship', {
      sky: { top: '#2a3470', horizon: '#ffb27a', sun: [-0.7, 0.2, 0.5], clouds: 0.4, tint: '#ffdcc0' },
      camera: [[26, 15, 26], [-8, 0, -4], 50],
      build: function (parts, k) {
        // the hull's top, stepped down its flank
        var bands = [[0, 14], [-4, 21], [-9.5, 25.5], [-14, 27], [-19.5, 29]];
        bands.forEach(function (b, i) {
          k.box([0, b[0] - 2, 0], [90, 4 + (i ? 1.5 : 0), b[1] * 2], i % 2 ? '#c4c8d0' : '#ccd0d8');
        });
        k.box([0, 0.03, 0], [90, 0.06, 6], '#8a7458', { dec: 'planks', dw: 1 });
        for (var x = -40; x <= 40; x += 6) {
          k.box([x, 1.6, 11], [0.4, 3.2, 0.4], '#8a909c');
          k.box([x, 1.6, -11], [0.4, 3.2, 0.4], '#8a909c');
        }
        k.box([0, 3.3, 11], [90, 0.25, 0.5], '#d8dce4', { m: 'metal' });
        k.box([0, 3.3, -11], [90, 0.25, 0.5], '#d8dce4', { m: 'metal' });
        // the hatch, the detective coming up it
        k.box([-12, 0.02, 6.4], [8, 0.06, 6], '#2a2a30');
        k.box([-16.3, 1.7, 6.4], [0.5, 3.4, 6.6], '#8a909c');
        // the clouds below and the Alps beyond
        k.box([0, -46, 0], [900, 1, 900], '#f6e2d8');
        [[-60, 60, 70], [10, 90, 90], [70, 30, 60], [-120, -40, 80], [60, -110, 70]].forEach(function (c) {
          k.shape('sph', [c[0], -44, c[1]], [c[2], 14, c[2] * 0.7], '#fbeee4');
        });
        k.shape('cone', [-120, -6, -170], [110, 120, 100], '#5a5268');
        k.shape('cone', [-120, 38, -170], [38, 32, 34], '#f8e0e0');
        k.shape('cone', [-30, -16, -220], [90, 80, 80], '#4a4458');
        // the top fin aft, the line's crest on it, the pennant
        k.box([-36, 9, 0], [12, 18, 1.2], '#c4c8d0');
        k.box([-36, 13, 0.63], [6, 6, 0.06], '#1e2e58', { dec: 'airship_crest' });
        k.box([-30.6, 9, 0], [1.2, 18, 1.3], '#b02838');
        k.box([-40, 19.6, 0], [8, 1.2, 0.1], '#1e2e58');
        k.player(-4, -2, 0.6, { y: 0, anim: 'idle', time: 0.4, holding: KNIFE, face: 'face_angry',
                               wear: [{ t: 'cyl', p: [0, 5.95, 0], s: [2.5, 0.14, 2.5], c: '#1a1a1e' },
                                      { t: 'cyl', p: [0, 6.85, 0], s: [1.6, 1.8, 1.6], c: '#1a1a1e' }] });
        k.player(-12, 5.6, 2.4, { y: -2.4, anim: 'walk', time: 0.6, holding: REVOLVER,
                                 wear: [{ t: 'sph', p: [0, 5.75, 0], s: [2.3, 1.1, 2.3], c: '#8a6a48' }] });
        k.player(6, -6, -1.2, { y: 0, anim: 'idle', time: 0.2, holding: null,
                               wear: [{ t: 'box', p: [0, 5.6, 0], s: [2.2, 0.7, 2.2], c: '#3a4a5a' }] });
      }
    });
  }
})(window);
