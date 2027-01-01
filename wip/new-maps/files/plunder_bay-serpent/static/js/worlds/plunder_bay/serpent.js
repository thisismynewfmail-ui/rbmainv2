/* Plunder Bay -- Serpent's Coil (app/game/maps/events/plunder_bay/serpent.py).

   The island's own moving scenery, its decals and sounds, and the client half
   of its twist (app/game/worlds/area_rules/plunder_bay/serpent.py).  How her
   humps lie is one thing everybody here reads: PBCoils --

     up      {hump: true / false}   lying up out of the sea or down in it
     moving  {hump: {t0, T, up}}    on its way, and which way
     plan    {up: [...], down: [...]}  what she is about to do (the warning)
     stir    0 asleep, 1 stirring in her sleep (the drums), 2 on the move
     sneeze  {t0, at: when it comes}   somebody has tickled her
     tickle  how far along a tickler is, 0 to 1
     look    who her eyes are on: the richest thief about
     moved   when she last moved (the notice board counts from it)

   (times are the rigs' clock).  The rigs:

     serp_coils     her humps when they are moving, the ridge a sunk one
                    leaves, the foam where she meets the sea, the gleam
                    that runs round her as she breathes, and before she moves:
                    red along the backs that are going down, green light and
                    bubbles where others are coming up
     serp_eyes      her eyes: heavy lids, a gold iris, a slit that follows you
     serp_breath    steam from her nostrils, in and out, down the hole
     serp_frill     the fans behind her cheeks, opening when she stirs
     serp_whiskers  two long whiskers, drifting
     serp_gleam     the gleam running down her neck
     serp_tail      the tip of her tail, by the Scarlet Queen, flicking
     serp_far       the rest of her, hump after hump to the horizon
     serp_runes     the rune stones at the ends of her humps
     serp_eggs, serp_hatch, serp_easter, serp_shaft, serp_spring, serp_baby
     serp_window, serp_kelpwind, serp_steam, serp_skinwind, serp_candles
     serp_fire, serp_feast, serp_drums, serp_gardener, serp_kelper,
     serp_saddler, serp_dentist, serp_carver, serp_brush, serp_scraper,
     serp_keeper, serp_tourist, serp_board (the people, and their notice)
     serp_feather   the feather on the end of her nose
     serp_lamp, serp_vane, serp_sail, serp_chimes, serp_banner
     serp_surf, serp_puffins, serp_seals, serp_orcas, serp_boat, serp_fish,
     serp_sky       the sea, what lives in it, the sun coming through */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function wrap(a) { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; }

  var COILS = global.PBCoils = global.PBCoils || {};
  function coilsReset() {
    COILS.up = {}; COILS.moving = {}; COILS.plan = null; COILS.stir = 0; COILS.sneeze = null; COILS.tickle = 0;
    COILS.look = null; COILS.moved = 0; COILS.warnAt = 0;
  }
  coilsReset();
  function isUp(i) { return COILS.up[i] !== false; }
  /* How far under a hump is, 0 (up) to 1 (down); the rules use the same curve. */
  function sunk(i, t) {
    var m = COILS.moving[i];
    if (!m) return isUp(i) ? 0 : 1;
    var k = smooth((t - m.t0) / m.T);
    return m.up ? 1 - k : k;
  }
  /* Her breath: 0 out, 1 in, once every seven seconds -- quicker when she stirs. */
  function breath(t) { return 0.5 - 0.5 * Math.cos(t * TAU / 7); }

  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    /* Her scales: rows of overlapping shields, lit along the lip and dark in
       the seams, printed over whatever colour the part is.  ``nx`` by ``ny``
       of them to a face, every other row shifted by half. */
    var scales = function (nx, ny, shift) {
      return function (ctx) {
        var S = 128, w = S / nx, h = S / ny;
        ctx.save();
        ctx.beginPath(); ctx.rect(0, 0, S, S); ctx.clip();
        // from the bottom row up, each lying over the one below
        for (var j = ny; j >= -1; j--) {
          for (var i = -1; i <= nx; i++) {
            var x = (i + ((j + (shift || 0)) % 2 ? 0.5 : 0)) * w + w / 2, y = j * h;
            var shield = function (k) {
              ctx.beginPath();
              ctx.moveTo(x - w / 2 * k, y - h * 0.6);
              ctx.lineTo(x - w / 2 * k, y + h * 0.42);
              ctx.quadraticCurveTo(x - w * 0.44 * k, y + h * 0.84, x, y + h * (0.98 + 0.06 * k));
              ctx.quadraticCurveTo(x + w * 0.44 * k, y + h * 0.84, x + w / 2 * k, y + h * 0.42);
              ctx.lineTo(x + w / 2 * k, y - h * 0.6);
              ctx.closePath();
            };
            ctx.save();
            shield(1); ctx.clip();
            ctx.clearRect(x - w, y - h * 2, w * 2, h * 4);
            var g = ctx.createLinearGradient(0, y - h * 0.2, 0, y + h * 1.04);
            g.addColorStop(0, 'rgba(0,38,50,0.66)');
            g.addColorStop(0.36, 'rgba(0,44,50,0.16)');
            g.addColorStop(0.7, 'rgba(190,255,230,0.20)');
            g.addColorStop(1, 'rgba(250,255,205,0.60)');
            ctx.fillStyle = g; ctx.fillRect(x - w, y - h * 2, w * 2, h * 4);
            // the sheen down one side of it
            var sh = ctx.createLinearGradient(x - w / 2, 0, x + w / 2, 0);
            sh.addColorStop(0, 'rgba(255,255,255,0.20)'); sh.addColorStop(0.45, 'rgba(255,255,255,0.0)');
            sh.addColorStop(1, 'rgba(0,20,40,0.24)');
            ctx.fillStyle = sh; ctx.fillRect(x - w, y - h * 2, w * 2, h * 4);
            ctx.restore();
            shield(1);
            ctx.strokeStyle = 'rgba(0,34,44,0.8)'; ctx.lineWidth = Math.max(1.8, Math.min(w, h) * 0.085);
            ctx.stroke();
          }
        }
        ctx.restore();
      };
    };
    paint('serp_back_z0', scales(5, 1, 0));
    paint('serp_back_z1', scales(5, 1, 1));
    paint('serp_back_x0', scales(1, 6, 0));
    paint('serp_back_x1', scales(1, 6, 1));
    paint('serp_side0', scales(1, 1, 0));
    paint('serp_side1', scales(1, 1, 1));
    paint('serp_big', scales(4, 3));
    paint('serp_belly', function (ctx) {
      for (var k = 0; k < 2; k++) {
        var g = ctx.createLinearGradient(0, k * 64, 0, k * 64 + 64);
        g.addColorStop(0, 'rgba(120,64,0,0.5)'); g.addColorStop(0.25, 'rgba(255,255,230,0.34)'); g.addColorStop(1, 'rgba(160,100,10,0.12)');
        ctx.fillStyle = g; ctx.fillRect(0, k * 64, 128, 64);
        ctx.fillStyle = 'rgba(96,48,0,0.6)'; ctx.fillRect(0, k * 64, 128, 5);
      }
    });

    // ------------------------------------------------ the Norse people's things
    /* The runes, as strokes in a box one wide and one high. */
    var RUNES = {
      a: [[0.2, 0, 0.2, 1], [0.2, 0.05, 0.8, 0.3], [0.2, 0.3, 0.8, 0.55]], b: [[0.2, 0, 0.2, 1], [0.2, 0, 0.75, 0.25], [0.75, 0.25, 0.2, 0.5], [0.2, 0.5, 0.75, 0.75], [0.75, 0.75, 0.2, 1]],
      d: [[0.1, 0, 0.1, 1], [0.9, 0, 0.9, 1], [0.1, 0.1, 0.9, 0.9], [0.9, 0.1, 0.1, 0.9]], e: [[0.15, 0, 0.15, 1], [0.85, 0, 0.85, 1], [0.15, 0, 0.5, 0.3], [0.5, 0.3, 0.85, 0]],
      f: [[0.2, 0, 0.2, 1], [0.2, 0.35, 0.8, 0.02], [0.2, 0.65, 0.8, 0.32]], g: [[0.1, 0, 0.9, 1], [0.9, 0, 0.1, 1]], h: [[0.2, 0, 0.2, 1], [0.8, 0, 0.8, 1], [0.2, 0.35, 0.8, 0.65]],
      i: [[0.5, 0, 0.5, 1]], k: [[0.75, 0, 0.25, 0.5], [0.25, 0.5, 0.75, 1]], l: [[0.3, 0, 0.3, 1], [0.3, 0, 0.8, 0.35]],
      m: [[0.12, 0, 0.12, 1], [0.88, 0, 0.88, 1], [0.12, 0, 0.88, 0.45], [0.88, 0, 0.12, 0.45]], n: [[0.5, 0, 0.5, 1], [0.2, 0.35, 0.8, 0.65]],
      o: [[0.5, 0, 0.85, 0.35], [0.85, 0.35, 0.15, 1], [0.5, 0, 0.15, 0.35], [0.15, 0.35, 0.85, 1]], p: [[0.2, 0, 0.2, 1], [0.2, 0, 0.5, 0.25], [0.5, 0.25, 0.8, 0], [0.2, 1, 0.5, 0.75], [0.5, 0.75, 0.8, 1]],
      r: [[0.2, 0, 0.2, 1], [0.2, 0, 0.75, 0.25], [0.75, 0.25, 0.25, 0.5], [0.25, 0.5, 0.8, 1]], s: [[0.75, 0, 0.3, 0.35], [0.3, 0.35, 0.7, 0.65], [0.7, 0.65, 0.25, 1]],
      t: [[0.5, 0, 0.5, 1], [0.5, 0, 0.12, 0.35], [0.5, 0, 0.88, 0.35]], u: [[0.2, 1, 0.2, 0], [0.2, 0, 0.8, 0.35], [0.8, 0.35, 0.8, 1]], w: [[0.2, 0, 0.2, 1], [0.2, 0, 0.75, 0.25], [0.75, 0.25, 0.2, 0.5]]
    };
    var carve = function (ctx, text, x, y, w, h, colour, thick) {
      ctx.strokeStyle = colour; ctx.lineWidth = thick; ctx.lineCap = 'round';
      for (var i = 0; i < text.length; i++) {
        (RUNES[text.charAt(i)] || []).forEach(function (q) {
          ctx.beginPath();
          ctx.moveTo(x + (i * 1.32 + q[0]) * w, y + q[1] * h);
          ctx.lineTo(x + (i * 1.32 + q[2]) * w, y + q[3] * h);
          ctx.stroke();
        });
      }
    };
    var runeStone = function (colour) {
      return function (ctx) {
        ctx.clearRect(0, 0, 128, 128);
        ctx.strokeStyle = colour; ctx.lineWidth = 4;
        ctx.strokeRect(8, 6, 112, 116);
        // the serpent biting her tail round the edge of it, and MIND THE GAP
        carve(ctx, 'mind', 22, 18, 16, 24, colour, 5);
        carve(ctx, 'the', 32, 52, 16, 24, colour, 5);
        carve(ctx, 'gap', 32, 86, 16, 24, colour, 5);
      };
    };
    paint('serp_rune_up', runeStone('#8affd8'));
    paint('serp_rune_warn', runeStone('#ffc24a'));
    paint('serp_rune_down', runeStone('#ff6a4a'));
    paint('serp_knot', function (ctx) {
      // two bands plaited down the length of it
      var band = function (phase, wide, colour) {
        ctx.strokeStyle = colour; ctx.lineWidth = wide; ctx.lineCap = 'butt';
        ctx.beginPath();
        for (var y = -4; y <= 132; y += 3) {
          var x = 64 + Math.sin(y / 128 * TAU * 1.5 + phase) * 34;
          if (y < 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      };
      ctx.fillStyle = 'rgba(30,14,4,0.42)'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = 'rgba(255,220,150,0.35)'; ctx.fillRect(0, 0, 9, 128); ctx.fillRect(119, 0, 9, 128);
      band(0, 24, 'rgba(24,10,2,0.8)'); band(0, 15, '#c8964e'); band(0, 5, '#f0cc88');
      for (var k = 0; k < 3; k++) {
        ctx.save();
        ctx.beginPath(); ctx.rect(0, k * 42.7 - (k ? 0 : 2), 128, 43 + (k ? 0 : 2)); ctx.clip();
        band(Math.PI, 24, 'rgba(24,10,2,0.8)'); band(Math.PI, 15, '#a8703a'); band(Math.PI, 5, '#dcb070');
        if (k % 2) { band(0, 24, 'rgba(24,10,2,0.8)'); band(0, 15, '#c8964e'); band(0, 5, '#f0cc88'); }
        ctx.restore();
      }
    });
    var shield = function (rim, a, b, mark) {
      return function (ctx) {
        ctx.clearRect(0, 0, 128, 128);
        ctx.beginPath(); ctx.arc(64, 64, 62, 0, TAU); ctx.fillStyle = '#2a2420'; ctx.fill();
        ctx.save();
        ctx.beginPath(); ctx.arc(64, 64, 55, 0, TAU); ctx.clip();
        for (var k = 0; k < 8; k++) {
          ctx.fillStyle = k % 2 ? a : b;
          ctx.beginPath(); ctx.moveTo(64, 64); ctx.arc(64, 64, 60, k / 8 * TAU + mark, (k + 1) / 8 * TAU + mark); ctx.closePath(); ctx.fill();
        }
        ctx.strokeStyle = 'rgba(0,0,0,0.25)'; ctx.lineWidth = 2;
        for (var p = 1; p < 6; p++) { ctx.beginPath(); ctx.moveTo(p * 21, 0); ctx.lineTo(p * 21, 128); ctx.stroke(); }
        ctx.restore();
        ctx.strokeStyle = rim; ctx.lineWidth = 7; ctx.beginPath(); ctx.arc(64, 64, 57, 0, TAU); ctx.stroke();
        ctx.fillStyle = '#5a5e66'; ctx.beginPath(); ctx.arc(64, 64, 17, 0, TAU); ctx.fill();
        ctx.fillStyle = '#c8ccd2'; ctx.beginPath(); ctx.arc(60, 59, 9, 0, TAU); ctx.fill();
        ctx.fillStyle = '#e0b040';
        for (var r = 0; r < 12; r++) { ctx.beginPath(); ctx.arc(64 + Math.cos(r / 12 * TAU) * 57, 64 + Math.sin(r / 12 * TAU) * 57, 3, 0, TAU); ctx.fill(); }
      };
    };
    paint('serp_shield0', shield('#8a8e96', '#c8382c', '#f2ecdc', 0));
    paint('serp_shield1', shield('#e0b040', '#2c6cb4', '#f0c040', 0.39));
    paint('serp_shield2', shield('#8a8e96', '#1f9a6a', '#f2ecdc', 0.2));
    paint('serp_raven', function (ctx) {
      ctx.fillStyle = '#b8261e'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#f0c040'; ctx.lineWidth = 8; ctx.strokeRect(8, 8, 112, 112);
      ctx.fillStyle = '#14100e';
      // the raven, wings up
      ctx.beginPath();
      ctx.moveTo(22, 74); ctx.lineTo(40, 40); ctx.lineTo(48, 56); ctx.lineTo(62, 24); ctx.lineTo(70, 52);
      ctx.lineTo(90, 34); ctx.lineTo(88, 60); ctx.lineTo(102, 58); ctx.lineTo(112, 66); ctx.lineTo(98, 70);
      ctx.lineTo(84, 88); ctx.lineTo(58, 94); ctx.lineTo(30, 108); ctx.lineTo(44, 86); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#f0c040'; ctx.beginPath(); ctx.arc(94, 63, 3, 0, TAU); ctx.fill();
      ctx.strokeStyle = '#7a1812'; ctx.lineWidth = 3;
      for (var k = 0; k < 4; k++) { ctx.beginPath(); ctx.moveTo(40 + k * 9, 60 + k * 3); ctx.lineTo(52 + k * 9, 84); ctx.stroke(); }
    });
    paint('serp_hush', function (ctx) {
      ctx.fillStyle = 'rgba(90,60,30,0.18)'; ctx.fillRect(0, 0, 128, 128);
      carve(ctx, 'hush', 12, 26, 20, 74, '#b8261e', 7);
    });
    paint('serp_mother', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      carve(ctx, 'donotwake', 6, 14, 9.8, 42, '#7affe0', 4);
      carve(ctx, 'mother', 24, 72, 10.6, 42, '#7affe0', 4);
    });
    paint('serp_chart', function (ctx) {
      ctx.fillStyle = '#ead9ae'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = 'rgba(140,90,30,0.16)';
      for (var k = 0; k < 26; k++) ctx.fillRect((k * 53) % 128, (k * 37) % 128, 9, 3);
      ctx.strokeStyle = '#4a3218'; ctx.lineWidth = 3; ctx.strokeRect(5, 5, 118, 118);
      ctx.fillStyle = '#8fae6a';
      [[64, 64, 17, 12], [24, 64, 8, 14], [104, 64, 8, 14], [30, 28, 12, 11], [98, 28, 12, 11], [30, 100, 12, 11], [98, 100, 12, 11], [64, 20, 14, 10], [64, 108, 14, 10]].forEach(function (e) {
        ctx.beginPath(); ctx.ellipse(e[0], e[1], e[2], e[3], 0, 0, TAU); ctx.fill(); ctx.strokeStyle = '#4a5a28'; ctx.lineWidth = 1.6; ctx.stroke();
      });
      ctx.strokeStyle = '#1a7a6a'; ctx.lineWidth = 5;
      [[24, 46, 6], [47, 24, 6], [81, 24, 6], [104, 46, 6], [104, 82, 6], [81, 104, 6], [47, 104, 6], [24, 82, 6]].forEach(function (q) {
        ctx.beginPath(); ctx.arc(q[0], q[1] + 3, q[2], Math.PI, 0); ctx.stroke();
      });
      ctx.strokeStyle = '#b8261e'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(58, 58); ctx.lineTo(70, 70); ctx.moveTo(70, 58); ctx.lineTo(58, 70); ctx.stroke();
      ctx.fillStyle = '#4a3218'; ctx.font = 'bold 9px Verdana, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText('SHE WAS HERE', 64, 46); ctx.fillText('(AND HERE)', 64, 90);
    });
    // --------------------------------------------------------- stained glass
    /* A scale planted on end: the light comes through between the leads.  Only
       the leads and the shading are painted; the glass is the part's own. */
    var pane = function (style) {
      return function (ctx) {
        ctx.clearRect(0, 0, 128, 128);
        var lead = function (w) { ctx.strokeStyle = 'rgba(22,26,34,0.95)'; ctx.lineWidth = w; };
        var tint = function (pts, c) { ctx.fillStyle = c; ctx.beginPath(); pts.forEach(function (q, i) { if (i) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); }); ctx.closePath(); ctx.fill(); };
        var k;
        if (style === 0) {
          for (k = 0; k < 7; k++) {
            var a0 = Math.PI + k / 7 * Math.PI, a1 = Math.PI + (k + 1) / 7 * Math.PI;
            tint([[64, 132], [64 + Math.cos(a0) * 190, 132 + Math.sin(a0) * 190], [64 + Math.cos(a1) * 190, 132 + Math.sin(a1) * 190]],
                 k % 2 ? 'rgba(255,255,255,0.30)' : 'rgba(0,10,40,0.16)');
          }
          lead(5);
          for (k = 0; k <= 7; k++) { ctx.beginPath(); ctx.moveTo(64, 132); ctx.lineTo(64 + Math.cos(Math.PI + k / 7 * Math.PI) * 190, 132 + Math.sin(Math.PI + k / 7 * Math.PI) * 190); ctx.stroke(); }
          for (k = 1; k < 4; k++) { ctx.beginPath(); ctx.arc(64, 132, k * 38, Math.PI, TAU); ctx.stroke(); }
        } else if (style === 1) {
          for (var i = -1; i < 4; i++) {
            for (var j = -1; j < 4; j++) {
              if ((i + j) % 2) tint([[i * 43, j * 43 + 21], [i * 43 + 21, j * 43], [i * 43 + 43, j * 43 + 21], [i * 43 + 21, j * 43 + 43]], 'rgba(255,255,255,0.32)');
            }
          }
          lead(4.5);
          for (k = -4; k < 8; k++) { ctx.beginPath(); ctx.moveTo(k * 21.5, 0); ctx.lineTo(k * 21.5 + 128, 128); ctx.moveTo(k * 21.5 + 128, 0); ctx.lineTo(k * 21.5, 128); if (k % 2 === 0) ctx.stroke(); }
        } else {
          ctx.fillStyle = 'rgba(255,255,255,0.34)'; ctx.beginPath(); ctx.arc(64, 64, 22, 0, TAU); ctx.fill();
          for (k = 0; k < 8; k++) if (k % 2) tint([[64, 64], [64 + Math.cos(k / 8 * TAU) * 100, 64 + Math.sin(k / 8 * TAU) * 100], [64 + Math.cos((k + 1) / 8 * TAU) * 100, 64 + Math.sin((k + 1) / 8 * TAU) * 100]], 'rgba(0,10,40,0.18)');
          lead(5);
          ctx.beginPath(); ctx.arc(64, 64, 22, 0, TAU); ctx.stroke(); ctx.beginPath(); ctx.arc(64, 64, 48, 0, TAU); ctx.stroke();
          for (k = 0; k < 8; k++) { ctx.beginPath(); ctx.moveTo(64 + Math.cos(k / 8 * TAU) * 22, 64 + Math.sin(k / 8 * TAU) * 22); ctx.lineTo(64 + Math.cos(k / 8 * TAU) * 100, 64 + Math.sin(k / 8 * TAU) * 100); ctx.stroke(); }
        }
        lead(9); ctx.strokeRect(0, 0, 128, 128);
      };
    };
    paint('serp_pane0', pane(0)); paint('serp_pane1', pane(1)); paint('serp_pane2', pane(2));
    // --------------------------------------------------- weed, skin, bone, wood
    paint('serp_kelp', function (ctx) {
      for (var k = 0; k < 6; k++) {
        ctx.strokeStyle = k % 2 ? 'rgba(20,34,4,0.55)' : 'rgba(220,230,120,0.34)'; ctx.lineWidth = k % 2 ? 7 : 5;
        ctx.beginPath();
        for (var y = -4; y <= 132; y += 6) { var x = 10 + k * 21 + Math.sin(y * 0.09 + k * 1.7) * 6; if (y < 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); }
        ctx.stroke();
      }
      ctx.fillStyle = 'rgba(230,220,110,0.7)';
      for (var b = 0; b < 9; b++) { ctx.beginPath(); ctx.ellipse(12 + (b * 47) % 110, 10 + (b * 29) % 112, 4, 6, 0, 0, TAU); ctx.fill(); }
    });
    paint('serp_skin', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      ctx.strokeStyle = 'rgba(120,96,40,0.62)'; ctx.lineWidth = 2.6;
      for (var j = 0; j < 5; j++) {
        for (var i = -1; i < 4; i++) {
          var x = (i + (j % 2 ? 0.5 : 0)) * 42.7 + 21, y = j * 32 - 8;
          ctx.fillStyle = 'rgba(255,255,240,0.20)';
          ctx.beginPath(); ctx.moveTo(x - 21, y); ctx.quadraticCurveTo(x - 18, y + 30, x, y + 38); ctx.quadraticCurveTo(x + 18, y + 30, x + 21, y); ctx.fill(); ctx.stroke();
        }
      }
    });
    /* Rock she has rubbed against for a thousand years: the print of her
       scales in it, polished, a shine along the lip of each. */
    paint('serp_worn', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      for (var j = 3; j >= -1; j--) {
        for (var i = -1; i < 5; i++) {
          var x = (i + (j % 2 ? 0.5 : 0)) * 32 + 16, y = j * 42.7;
          ctx.beginPath(); ctx.moveTo(x - 16, y); ctx.quadraticCurveTo(x - 14, y + 36, x, y + 43); ctx.quadraticCurveTo(x + 14, y + 36, x + 16, y);
          var g = ctx.createLinearGradient(0, y, 0, y + 43);
          g.addColorStop(0, 'rgba(0,30,30,0.30)'); g.addColorStop(0.6, 'rgba(0,30,30,0.02)'); g.addColorStop(1, 'rgba(160,255,220,0.34)');
          ctx.fillStyle = g; ctx.fill();
          ctx.strokeStyle = 'rgba(0,34,34,0.42)'; ctx.lineWidth = 2.4; ctx.stroke();
        }
      }
    });
    paint('serp_bone', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      var g = ctx.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, 'rgba(255,255,250,0.35)'); g.addColorStop(0.5, 'rgba(255,255,250,0)'); g.addColorStop(1, 'rgba(110,80,40,0.42)');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = 'rgba(96,70,36,0.55)'; ctx.lineWidth = 2;
      [[8, 20, 40, 34, 58, 26], [90, 0, 82, 30, 98, 52], [20, 128, 34, 96, 26, 74], [120, 84, 96, 92, 78, 118], [50, 60, 70, 66, 92, 62]].forEach(function (q) {
        ctx.beginPath(); ctx.moveTo(q[0], q[1]); ctx.lineTo(q[2], q[3]); ctx.lineTo(q[4], q[5]); ctx.stroke();
      });
      ctx.fillStyle = 'rgba(96,70,36,0.4)';
      for (var k = 0; k < 16; k++) { ctx.beginPath(); ctx.arc((k * 41) % 124 + 2, (k * 67) % 120 + 4, 1.4 + (k % 3), 0, TAU); ctx.fill(); }
    });
    paint('serp_grain', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      for (var k = 0; k < 9; k++) {
        ctx.strokeStyle = k % 3 ? 'rgba(70,50,30,0.36)' : 'rgba(255,250,230,0.34)'; ctx.lineWidth = 1.6 + (k % 3);
        ctx.beginPath(); ctx.moveTo(0, 8 + k * 14);
        ctx.bezierCurveTo(40, 2 + k * 14, 70, 22 + k * 14, 128, 8 + k * 14); ctx.stroke();
      }
      ctx.strokeStyle = 'rgba(60,40,20,0.6)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(84, 56, 12, 7, 0, 0, TAU); ctx.stroke();
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var players = function (ctx) { return ctx && ctx.players ? ctx.players() : []; };
    var viewer = function (ctx) { var v = ctx && ctx.viewer ? ctx.viewer() : null; return v && v.eye ? v.eye : null; };
    var close = function (pen, p, r) { return pen.away(p) < r; };
    /* Down in the caves nothing of the islands is in sight; and up there the
       grotto is, only from beside the hole in its roof. */
    var buried = function (pen) { return !!(pen.eye && pen.eye[1] < -5.4); };
    var inGrotto = function (pen, p) { var e = pen.eye; return !e || e[1] < -2 || Math.hypot(e[0] - p[0], e[2] - p[2]) < 26; };
    var nearest = function (ctx, p, r) {
      var best = null, bd = r;
      players(ctx).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - p[0], pl.pos[1] - p[1], pl.pos[2] - p[2]);
        if (d < bd) { bd = d; best = pl; }
      });
      return best;
    };
    var hear = function (ctx, name, p, vol) { if (ctx && ctx.sound) ctx.sound(name, p, vol); };

    // ------------------------------------------------------------ the serpent
    var BED = -5.2, SEA = -1.0, BACK = 5.0, BODY = 6.2;
    // (the same colours the map paints her in)
    var EMERALD = ['#0f7a5a', '#148a60', '#1a9b66', '#22ad6e', '#2bbd78'];
    var JADE = ['#0f938f', '#15a39c', '#1cb3a9', '#27c4b6', '#38d6c4'];
    var GOLD = ['#e9bd4e', '#dba93e', '#f5d06c'];
    var CREST = ['#f0623e', '#f7944a', '#ffc85a'];
    var FOAM = '#f4fbf6';
    var tone = function (list, y, lo, hi) { return list[Math.floor(clamp((y - lo) / (hi - lo), 0, 0.999) * list.length)]; };

    /* A box along a hump's axis: a0..a1 along it, v0..v1 across, y0..y1. */
    var span = function (pen, f, h, a0, a1, v0, v1, y0, y1, colour, o) {
      if (h.axis === 'x') pen.part(f, 'box', [(a0 + a1) / 2, (y0 + y1) / 2, (v0 + v1) / 2], [a1 - a0, y1 - y0, v1 - v0], colour, o);
      else pen.part(f, 'box', [(v0 + v1) / 2, (y0 + y1) / 2, (a0 + a1) / 2], [v1 - v0, y1 - y0, a1 - a0], colour, o);
    };
    var fin = function (pen, f, h, u, v, y, tall, long, lean) {
      [[0, 0.42, -0.5, 0.5, 1.0], [0.42, 0.76, -0.24, 0.52, 0.74], [0.76, 1.0, 0.1, 0.56, 0.5]].forEach(function (q, k) {
        var e0 = u + lean * q[2] * long, e1 = u + lean * q[3] * long;
        span(pen, f, h, Math.min(e0, e1), Math.max(e0, e1), v - q[4] / 2, v + q[4] / 2, y + tall * q[0], y + tall * q[1], CREST[k]);
      });
    };
    /* A whole hump, ``drop`` lower than it stands when it is up: slice for
       slice what the map builds (slice_of_her). */
    var drawHump = function (pen, f, h, drop) {
      var n = h.slices.length, mid = (h.a + h.b) / 2;
      for (var k = 0; k < n; k++) {
        var s = h.slices[k], u0 = s[0], u1 = s[1], top = s[2], side = s[3], low = s[4], long = u1 - u0;
        if (top - drop < BED) continue;
        span(pen, f, h, u0, u1, h.c - BACK, h.c + BACK, top - 1.5 - drop, top - drop, tone(JADE, top + (k % 2) * 1.2, 4, 15),
             { dec: 'serp_back_' + h.axis + (k % 2), dw: 1 });
        var tall = top - 1.5 - side, rows = Math.max(1, Math.round(tall / long / 1.35));
        if (tall > 0.05) {
          for (var j = 0; j < rows; j++) {
            var y0 = side + tall * j / rows, y1 = side + tall * (j + 1) / rows;
            if (y1 - drop < BED) continue;
            span(pen, f, h, u0, u1, h.c - BODY, h.c + BODY, y0 - drop, y1 - drop, tone(EMERALD, y1 + (k % 2) * 0.8, -3, 15),
                 { dec: 'serp_side' + ((j + k) % 2), dw: 1 });
          }
        }
        if (side - low > 0.05 && side - drop > BED) {
          span(pen, f, h, u0, u1, h.c - BODY * 0.8, h.c + BODY * 0.8, low - drop, side - drop, GOLD[k % 3], { dec: 'serp_belly', dw: 1 });
        }
        if (k % 2) {
          var um = (u0 + u1) / 2, e = Math.abs((k + 0.5) / n - 0.5) * 2;
          fin(pen, f, h, um, h.c - (BACK - 0.6), top - 0.06 - drop, 3.4 - e * 1.3, long * 1.5, um < mid ? 1 : -1);
          fin(pen, f, h, um, h.c + (BACK - 0.6), top - 0.06 - drop, 3.4 - e * 1.3, long * 1.5, um < mid ? 1 : -1);
        }
      }
    };

    /* Her humps.  The map draws one that lies still and up (it is a
       switchable solid); everything else about them is here. */
    Rigs.register('serp_coils', function (spec) {
      var f = frame(spec.p, 0, 1), humps = spec.humps || [], wet = {};
      humps.forEach(function (h) {
        // how far along it her legs go: the slices that stand on the bed
        var legs = [[h.a, h.a], [h.b, h.b]];
        h.slices.forEach(function (s) {
          if (s[4] > BED + 0.1) return;
          if (s[1] <= (h.a + h.b) / 2) legs[0][1] = Math.max(legs[0][1], s[1]); else legs[1][0] = Math.min(legs[1][0], s[0]);
        });
        h.legs = legs;
        h.mid = h.axis === 'x' ? [(h.a + h.b) / 2, 4, h.c] : [h.c, 4, (h.a + h.b) / 2];
      });
      return {
        radius: 260,
        event: function (kind, msg, ctx) {
          // (the studio and the picture tool pose her with this)
          if (kind !== 'coils') return;
          var t = Rigs.clock();
          (msg.up || []).forEach(function (i) { COILS.up[i] = true; });
          (msg.down || []).forEach(function (i) { COILS.up[i] = false; });
          (msg.rise || []).forEach(function (i) { COILS.moving[i] = { t0: t - (msg.ago || 0), T: msg.T || 4, up: true }; });
          (msg.sink || []).forEach(function (i) { COILS.moving[i] = { t0: t - (msg.ago || 0), T: msg.T || 4, up: false }; });
          if (msg.plan) { COILS.plan = msg.plan; COILS.stir = 1; COILS.warnAt = t; }
          if (msg.stir !== undefined) COILS.stir = msg.stir;
          if (msg.sneeze !== undefined) COILS.sneeze = { t0: t, at: t + msg.sneeze, aim: msg.aim || 0 };
          void ctx;
        },
        draw: function (pen, t) {
          if (buried(pen)) return;
          var plan = COILS.stir === 1 ? COILS.plan : null;
          humps.forEach(function (h) {
            var world = [spec.p[0] + h.mid[0], 4, spec.p[2] + h.mid[2]], far = pen.away(world);
            if (far > 420) return;
            var m = COILS.moving[h.i], k = sunk(h.i, t), drop = h.down * k;
            var still = !m && isUp(h.i);
            if (!still) drawHump(pen, f, h, drop);
            if (far > 230) return;
            // ---- the foam round her where she goes into the sea, coming and going
            if (k < 0.75) {
              h.legs.forEach(function (lg, li) {
                for (var r = 0; r < 2; r++) {
                  var u = (t * 0.22 + r * 0.5 + h.i * 0.13 + li * 0.27) % 1, g = 0.25 + u * 2.2, a = (1 - u) * 0.62;
                  if (r === 0) { g = 0.3 + 0.18 * Math.sin(t * 1.7 + h.i); a = 0.8; }
                  var e0 = lg[0] - g, e1 = lg[1] + g, v = BODY + g, y = SEA + 0.05 + r * 0.03, o = { a: a };
                  span(pen, f, h, e0, e1, h.c - v - 0.5, h.c - v + 0.1, y, y + 0.1, FOAM, o);
                  span(pen, f, h, e0, e1, h.c + v - 0.1, h.c + v + 0.5, y, y + 0.1, FOAM, o);
                  if (li === 0) span(pen, f, h, e1 - 0.3, e1 + 0.4, h.c - v, h.c + v, y, y + 0.1, FOAM, o);
                  else span(pen, f, h, e0 - 0.4, e0 + 0.3, h.c - v, h.c + v, y, y + 0.1, FOAM, o);
                }
              });
            }
            // ---- the gleam: it goes round the ring of her once a breath
            if (still) {
              var at = ((t / 7 - (h.i <= 8 ? (h.i - 1) / 8 : 0.5 + (h.i - 9) * 0.1)) % 1 + 1) % 1 * 3 - 1;
              if (at > -0.1 && at < 1.1) {
                h.slices.forEach(function (s, q) {
                  var x = (q + 0.5) / h.slices.length - (h.i % 2 ? at : 1 - at), b = Math.exp(-x * x * 90);
                  if (b < 0.08) return;
                  span(pen, f, h, s[0], s[1], h.c - BACK + 1.2, h.c + BACK - 1.2, s[2] + 0.02, s[2] + 0.07, '#b8fff0', { a: b * 0.5, m: 'neon' });
                });
              }
            }
            // ---- on the move: water pouring off her flanks, the sea boiling round her
            if (m) {
              if (m.up) wet[h.i] = t;
              h.slices.forEach(function (s, q) {
                var top = s[2] - drop, over = top - 1.4;
                if (over > SEA) {
                  var pour = 0.34 + 0.16 * Math.sin(t * 13 + q * 2.1);
                  [-1, 1].forEach(function (sg) {
                    span(pen, f, h, s[0] + 0.1, s[1] - 0.1, h.c + sg * (BODY + 0.18) - 0.1, h.c + sg * (BODY + 0.18) + 0.1, SEA, over, '#d8fff4', { a: pour });
                  });
                }
                if (q % 2 === 0) {
                  var bob = Math.abs(Math.sin(t * 7 + q * 1.9));
                  [-1, 1].forEach(function (sg) {
                    span(pen, f, h, s[0] - 0.4, s[1] + 0.4, h.c + sg * (BODY + 1.6 + bob) - 1.2, h.c + sg * (BODY + 1.6 + bob) + 1.2, SEA, SEA + 0.3 + bob * 1.5, FOAM, { a: 0.78 });
                  });
                }
              });
            } else if (wet[h.i] && t - wet[h.i] < 3.2 && still) {
              var dry = 1 - (t - wet[h.i]) / 3.2;
              h.slices.forEach(function (s, q) {
                if (q % 2) return;
                [-1, 1].forEach(function (sg) {
                  span(pen, f, h, s[0] + 0.5, s[1] - 0.5, h.c + sg * (BODY + 0.16) - 0.08, h.c + sg * (BODY + 0.16) + 0.08, SEA, s[2] - 1.6, '#d8fff4', { a: 0.4 * dry });
                });
              });
            }
            // ---- what she is about to do
            if (!plan) return;
            var pulse = 0.5 + 0.5 * Math.sin(t * 9), since = clamp((t - COILS.warnAt) / 6, 0, 1);
            if (plan.down.indexOf(h.i) >= 0) {
              h.slices.forEach(function (s, q) {
                var jig = Math.sin(t * 47 + q * 3) * 0.05 * since;
                [-1, 1].forEach(function (sg) {
                  span(pen, f, h, s[0], s[1], h.c + sg * (BACK + 0.55) - 0.28, h.c + sg * (BACK + 0.55) + 0.28, s[2] - 1.42 + jig, s[2] - 1.1 + jig, '#ff4a3a', { a: 0.45 + 0.5 * pulse, m: 'neon' });
                });
                if (q % 3 === 0) span(pen, f, h, s[0] + 0.3, s[1] - 0.3, h.c - 3.4, h.c + 3.4, s[2] + 0.03, s[2] + 0.1, '#ff5a3a', { a: 0.22 + 0.3 * pulse, m: 'neon' });
              });
            } else if (plan.up.indexOf(h.i) >= 0) {
              // her shadow coming up under the water, and light round where she will be
              span(pen, f, h, h.a + 2, h.b - 2, h.c - BODY + 0.6, h.c + BODY - 0.6, SEA - 0.5, SEA - 0.3, '#063a3a', { a: 0.5 * since });
              var out = 0.3 + pulse * 0.8;
              [-1, 1].forEach(function (sg) {
                span(pen, f, h, h.a - out, h.b + out, h.c + sg * (BODY + out) - 0.3, h.c + sg * (BODY + out) + 0.3, SEA + 0.08, SEA + 0.22, '#5affb0', { a: 0.5 + 0.45 * pulse, m: 'neon' });
              });
              [h.a - out, h.b + out].forEach(function (u) {
                span(pen, f, h, u - 0.3, u + 0.3, h.c - BODY - out, h.c + BODY + out, SEA + 0.08, SEA + 0.22, '#5affb0', { a: 0.5 + 0.45 * pulse, m: 'neon' });
              });
              for (var b2 = 0; b2 < 18; b2++) {
                var life = (t * (0.7 + hash(b2) * 0.6) + hash(b2 * 3.1)) % 1, sz = (0.3 + hash(b2 * 7) * 0.8) * Math.sin(life * Math.PI) * (0.4 + since);
                var ua = lerp(h.a + 2, h.b - 2, hash(b2 * 1.7 + Math.floor(t * 0.7 + b2))), va = h.c + (hash(b2 * 2.3) - 0.5) * 10;
                span(pen, f, h, ua - sz / 2, ua + sz / 2, va - sz / 2, va + sz / 2, SEA, SEA + sz * 0.8, '#e8fff8', { a: 0.75 });
              }
            }
          });
        }
      };
    });

    /* Her eyes, asleep with the lids half down -- all but; the slits find
       whoever is about, the richest first, and now and then she blinks.  When
       she stirs they open wide.  Each is a ball of blocks in its socket, the
       iris a stepped disc on it turned the way she looks. */
    Rigs.register('serp_eyes', function (spec, ctx) {
      var R = spec.r || 2.9, look = { x: 0, y: 0 }, open = 0.42, blinkAt = 0;
      var home = [spec.p[0], spec.p[1], spec.p[2]];
      return {
        radius: 60, blocks: true,
        update: function (dt, t) {
          dt = Math.min(dt, 0.1);
          var target = COILS.look || null;
          if (!target) { var pl = nearest(ctx, home, 90); target = pl ? pl.pos : null; }
          this.target = target;
          var want = COILS.stir === 2 ? 1 : (COILS.stir === 1 ? 0.92 : 0.42 + 0.05 * Math.sin(t * 0.5));
          if (COILS.sneeze) want = t < COILS.sneeze.at ? 0.62 + 0.3 * Math.sin(t * 16) : 0.04;
          else if (COILS.tickle > 0) want = 0.7;
          if (t > blinkAt) blinkAt = t + 4 + hash(Math.floor(t)) * 5;
          if (blinkAt - t < 0.22) want = 0.02;
          open += (want - open) * (1 - Math.exp(-dt * (want < 0.1 ? 26 : 5)));
        },
        draw: function (pen, t) {
          for (var s = -1; s <= 1; s += 2) {
            // a frame at the ball's middle, facing out and forward
            var base = frame([home[0] + s * spec.out, home[1], home[2]], s * 1.02, 1);
            pen.part(base, 'box', [0, 0, 0], [R * 1.72, R * 1.5, R * 1.5], '#f3e29a');
            pen.part(base, 'box', [0, 0, 0.12], [R * 1.3, R * 1.82, R * 1.46], '#f8ecb4');
            pen.part(base, 'box', [0, 0, 0.3], [R * 1.42, R * 1.36, R * 1.62], '#fff4c8');
            var yaw = 0, pitch = 0.12;
            if (this.target) {
              var v = Rigs.local(base, [this.target[0] - base.p[0], this.target[1] + 3 - base.p[1], this.target[2] - base.p[2]]);
              yaw = clamp(Math.atan2(v[0], Math.max(0.1, v[2])), -0.62, 0.62);
              pitch = clamp(-Math.atan2(v[1], Math.hypot(v[0], v[2])), -0.4, 0.5);
            }
            look.x += (yaw - look.x) * 0.06; look.y += (pitch - look.y) * 0.06;
            var g = child(base, [0, 0, 0], look.y, look.x, 0), z = R * 1.0;
            // the iris, stepped round, ringed: ember, gold, a green heart
            [[1.56, 0.9, '#a8501a', 0.86], [1.2, 1.3, '#a8501a', 0.86], [1.34, 0.76, '#f0a024', 0.93], [1.0, 1.12, '#f0a024', 0.93],
             [0.98, 0.56, '#ffd84a', 0.99], [0.74, 0.82, '#ffd84a', 0.99], [0.6, 0.5, '#8af07a', 1.05]].forEach(function (q) {
              pen.part(g, 'box', [0, 0, z * q[3]], [R * q[0] * 0.74, R * q[1] * 0.74, 0.16], q[2], q[3] > 1 ? { m: 'neon' } : null);
            });
            var slit = lerp(0.62, 0.2, clamp(open, 0, 1)) * (0.9 + 0.1 * Math.sin(t * 0.9));
            pen.part(g, 'box', [0, 0, z * 1.1], [R * 0.36 * slit, R * 1.0, 0.14], '#0a1410');
            pen.part(g, 'box', [0, 0, z * 1.1], [R * 0.6 * slit, R * 0.6, 0.14], '#0a1410');
            if (open > 0.6) pen.part(base, 'box', [R * 0.34, R * 0.42, z * 1.12], [0.5, 0.5, 0.12], '#ffffff', { m: 'neon' });
            // the lids: slats of scale coming down over the ball, and up a little
            var shut = 1 - clamp(open, 0, 1);
            for (var k = 0; k < 5; k++) {
              var up = -1.5 + k * 0.42, on = k / 5 < shut * 1.02 ? 1 : 0;
              if (on) {
                var c = child(base, [0, 0, 0], up, 0, 0);
                pen.part(c, 'box', [0, 0, R * 1.16], [R * (1.86 - k * 0.04), R * 0.58, 0.6], k % 2 ? EMERALD[3] : EMERALD[2], { dec: 'serp_side' + (k % 2), dw: 1 });
                pen.part(c, 'box', [0, -R * 0.26, R * 1.25], [R * 1.8, 0.24, 0.46], JADE[4]);
              }
            }
            for (var j = 0; j < 2; j++) {
              var lo = child(base, [0, 0, 0], 1.26 - j * 0.34 * (0.6 + shut * 0.6), 0, 0);
              pen.part(lo, 'box', [0, 0, R * 1.06], [R * 1.8, R * 0.46, 0.44], j ? EMERALD[3] : EMERALD[1]);
            }
          }
        }
      };
    });

    /* Her breath: warm, in and out through her nostrils and down the hole
       onto the eggs -- and when she sneezes, all of it at once. */
    Rigs.register('serp_breath', function (spec, ctx) {
      var hole = spec.hole_p || [spec.p[0], spec.p[1] - 6, spec.p[2] + 5], heardAt = -9;
      return {
        radius: 60,
        update: function (dt, t) {
          var ph = (t / 7) % 1;
          if (ph < 0.05 && t - heardAt > 3) {
            heardAt = t;
            var e = viewer(ctx);
            if (e && Math.hypot(e[0] - spec.p[0], e[2] - spec.p[2]) < 70) hear(ctx, 'pb_serpent_breath', spec.p, 0.5);
          }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var sn = COILS.sneeze, blow = sn && t > sn.at ? clamp(1 - (t - sn.at) / 1.6, 0, 1) : 0;
          var ph = (t / 7) % 1, out = clamp(Math.sin(ph * Math.PI * 1.7), 0, 1);
          for (var s = -1; s <= 1; s += 2) {
            for (var k = 0; k < 9; k++) {
              var u = (ph * 1.7 - k * 0.055);
              if (u < 0 || u > 1) continue;
              var a = 0.34 * Math.sin(u * Math.PI) * out;
              var x = spec.p[0] + s * (3.3 + u * 1.2) * (1 - u * 0.55), z = spec.p[2] + 0.4 + u * 6.2;
              var y = lerp(spec.p[1] - 0.6, hole[1] + 1.5, Math.pow(u, 1.5)) - Math.max(0, u - 0.72) * 34;
              pen.part(frame([x, y, z], k + t * 0.3, 1), 'sph', [0, 0, 0], [1.2 + u * 4.4, 1.0 + u * 3.6, 1.2 + u * 4.4], '#ffffff', { a: a });
            }
          }
          if (blow > 0) {
            var since = t - sn.at;
            for (var b = 0; b < 40; b++) {
              var sp = 46 + hash(b) * 56, d = Math.min(96, since * sp), ang = (sn.aim || 0) + (hash(b * 3.3) - 0.5) * 1.1;
              var bx = spec.p[0] + Math.sin(ang) * d, bz = spec.p[2] + Math.cos(ang) * d;
              pen.part(frame([bx, spec.p[1] - 1 - d * 0.1 + (hash(b * 5.1) - 0.4) * d * 0.2, bz], b, 1), 'sph', [0, 0, 0], [2 + d * 0.1, 1.6 + d * 0.08, 2 + d * 0.1], b % 3 ? '#eafff6' : '#c8f4e4', { a: 0.5 * blow });
            }
          }
        }
      };
    });

    /* The fans behind her cheeks: five ribs and the skin between them. */
    Rigs.register('serp_frill', function (spec) {
      var flare = 0;
      return {
        radius: 50, blocks: true,
        update: function (dt, t) {
          var want = 0.3 + 0.16 * breath(t) + (COILS.stir ? 0.62 : 0) + (COILS.sneeze ? 0.5 : 0);
          flare += (want - flare) * (1 - Math.exp(-Math.min(dt, 0.1) * 4));
        },
        draw: function (pen, t) {
          for (var s = -1; s <= 1; s += 2) {
            var tips = [], root = [spec.p[0] + s * spec.out, spec.p[1], spec.p[2]];
            for (var k = 0; k < 6; k++) {
              var a = lerp(1.25, -0.72, k / 5), back = lerp(1.2, 0.34, flare) + Math.sin(t * 1.3 + k * 0.7) * 0.05 * (1 + flare);
              var long = [6.2, 8.4, 9.6, 9.2, 7.4, 5.2][k];
              var tip = [root[0] + s * Math.cos(a) * Math.cos(back) * long, root[1] + Math.sin(a) * long, root[2] - Math.sin(back) * long];
              tips.push(tip);
              pen.rod(root, tip, 0.5, GOLD[1], null, 'box');
              pen.part(frame(tip, 0, 1), 'box', [0, 0, 0], [0.7, 0.7, 0.7], CREST[0]);
            }
            // the skin between: slats from rib to rib
            for (var j = 0; j < 5; j++) {
              for (var q = 1; q < 6; q++) {
                var u = q / 6, A = tips[j], B = tips[j + 1];
                var p0 = [lerp(root[0], A[0], u), lerp(root[1], A[1], u), lerp(root[2], A[2], u)];
                var p1 = [lerp(root[0], B[0], u), lerp(root[1], B[1], u), lerp(root[2], B[2], u)];
                pen.rod(p0, p1, 1.15, q > 4 ? CREST[2] : (q % 2 ? CREST[1] : CREST[0]), { a: 0.9 }, 'box');
              }
            }
          }
        }
      };
    });

    /* Two whiskers, as long as a boat, drifting on the air by her jaw. */
    Rigs.register('serp_whiskers', function (spec) {
      return {
        radius: 40, blocks: true,
        draw: function (pen, t) {
          for (var s = -1; s <= 1; s += 2) {
            var p = [spec.p[0] + s * spec.out, spec.p[1], spec.p[2]], yaw = s * 1.15, pitch = -0.2, n = 13;
            for (var k = 0; k < n; k++) {
              yaw += Math.sin(t * 0.8 - k * 0.42 + s) * 0.085 - s * 0.055;
              pitch += Math.sin(t * 0.63 - k * 0.5) * 0.06 + (k < 4 ? -0.05 : 0.075);
              var long = 1.55, w = 0.66 * (1 - k / n) + 0.16;
              var q = [p[0] + Math.sin(yaw) * Math.cos(pitch) * long, p[1] + Math.sin(pitch) * long, p[2] + Math.cos(yaw) * Math.cos(pitch) * long];
              pen.rod(p, q, w, k > n - 4 ? CREST[1] : (k % 2 ? JADE[3] : JADE[2]), null, 'box');
              p = q;
            }
            pen.part(frame(p, yaw, 1), 'box', [0, 0.3, 0], [0.16, 1.3, 1.3], CREST[2]);
          }
        }
      };
    });

    /* The gleam down her neck, from her head to the yard, with every breath. */
    Rigs.register('serp_gleam', function (spec) {
      var tops = spec.tops || [], n = tops.length, long = spec.long / n;
      return {
        radius: 90, blocks: true, at: [spec.p[0], 14, spec.p[2] + spec.long / 2],
        draw: function (pen, t) {
          var at = 1.25 - ((t / 7 + 0.35) % 1) * 1.6, f = frame(spec.p, 0, 1);
          for (var k = 0; k < n; k++) {
            var x = (k + 0.5) / n - at, b = Math.exp(-x * x * 60);
            if (b < 0.06) continue;
            pen.part(f, 'box', [0, tops[k] + 0.05, (k + 0.5) * long], [8.0, 0.05, long], '#b8fff0', { a: b * 0.5, m: 'neon' });
            for (var s = -1; s <= 1; s += 2) {
              pen.part(f, 'box', [s * 6.86, tops[k] - 3.0, (k + 0.5) * long], [0.06, 2.6, long], '#8affe0', { a: b * 0.4, m: 'neon' });
            }
          }
          if (COILS.stir === 2) {
            // a ripple going down her as she moves
            for (var r = 0; r < 3; r++) {
              var u = 1 - ((t * 0.6 + r / 3) % 1), i = Math.floor(u * n);
              pen.part(f, 'box', [0, tops[clamp(i, 0, n - 1)] + 0.09, (i + 0.5) * long], [9.6, 0.06, long], '#eafffa', { a: 0.4, m: 'neon' });
            }
          }
        }
      };
    });

    /* The tip of her tail standing up out of the sea by the Scarlet Queen,
       swaying -- and every so often it flicks, and slaps the water. */
    Rigs.register('serp_tail', function (spec, ctx) {
      var slapAt = -9;
      return {
        radius: 40, blocks: true,
        update: function (dt, t) {
          var ph = t % 11;
          if (ph > 8.55 && ph < 8.75 && t - slapAt > 5) { slapAt = t; hear(ctx, 'pb_serpent_slap', spec.p, 0.6); }
        },
        draw: function (pen, t) {
          var ph = t % 11, flick = ph > 7.6 && ph < 9.4 ? Math.sin((ph - 7.6) / 1.8 * Math.PI) : 0;
          var wild = COILS.stir ? 1.7 : 1, p = [spec.p[0], spec.p[1] - 3, spec.p[2]], lean = 0, dir = 0.7;
          for (var k = 0; k < 11; k++) {
            lean += (Math.sin(t * 0.9 * wild - k * 0.45) * 0.07 + 0.055 * (k > 4 ? 1 : 0)) * wild + flick * 0.15;
            var long = 2.3 - k * 0.09, w = 4.4 - k * 0.36;
            var q = [p[0] + Math.sin(dir) * Math.sin(lean) * long, p[1] + Math.cos(lean) * long, p[2] + Math.cos(dir) * Math.sin(lean) * long];
            var f = { p: [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2], r: Rigs.rot(lean, dir, 0), s: 1 };
            pen.part(f, 'box', [0, 0, 0], [w, long + 0.5, w * 0.92], k % 2 ? EMERALD[3] : EMERALD[2], { dec: 'serp_side' + (k % 2), dw: 1 });
            pen.part(f, 'box', [0, 0, w * 0.46 + 0.12], [w * 0.7, long + 0.3, 0.3], GOLD[k % 3]);
            if (k % 2) pen.part(f, 'box', [0, 0.4, -w * 0.46 - 0.6], [0.7, 1.5, 1.4], CREST[k % 3]);
            p = q;
          }
          // the flukes: two sails of coral
          var F = { p: p, r: Rigs.rot(lean + 0.2, dir, 0), s: 1 };
          for (var s = -1; s <= 1; s += 2) {
            pen.part(F, 'box', [s * 1.4, 1.4, 0], [2.6, 3.2, 0.5], CREST[0], { rz: -s * 0.5 });
            pen.part(F, 'box', [s * 2.9, 3.2, 0], [2.0, 3.0, 0.4], CREST[1], { rz: -s * 0.62 });
            pen.part(F, 'box', [s * 4.0, 5.0, 0], [1.1, 2.2, 0.3], CREST[2], { rz: -s * 0.7 });
          }
          // the ring she makes in the water, and the slap
          for (var r = 0; r < 3; r++) {
            var u = (t * 0.3 + r / 3) % 1, g = 3 + u * 5;
            [[g, 0, 0.5, g * 2], [-g, 0, 0.5, g * 2], [0, g, g * 2, 0.5], [0, -g, g * 2, 0.5]].forEach(function (e) {
              pen.part(frame([spec.p[0] + e[0], SEA + 0.06 + r * 0.02, spec.p[2] + e[1]], 0, 1), 'box', [0, 0, 0], [e[2], 0.08, e[3]], FOAM, { a: 0.5 * (1 - u) });
            });
          }
          var sl = t - slapAt;
          if (sl > 0 && sl < 1.4) {
            for (var d = 0; d < 14; d++) {
              var an = d / 14 * TAU, sp = 5 + hash(d) * 6;
              pen.part(frame([spec.p[0] + 7 + Math.cos(an) * sp * sl, SEA + (9 + hash(d * 3) * 6) * sl - 13 * sl * sl, spec.p[2] + 6 + Math.sin(an) * sp * sl], an, 1),
                       'box', [0, 0, 0], [0.9, 0.9, 0.9], FOAM, { a: 1 - sl / 1.4 });
            }
          }
        }
      };
    });

    /* The rest of her.  Nobody has ever seen all of it: hump after hump going
       away north, each rising and sinking a little after the one before. */
    Rigs.register('serp_far', function (spec) {
      var N = 9, S = 11;
      return {
        radius: 700,
        draw: function (pen, t) {
          if (buried(pen)) return;
          for (var k = 0; k < N; k++) {
            var cx = spec.p[0] - 96 + k * 58, cz = spec.p[2] + 34 - k * 40 - Math.sin(k * 0.8) * 16;
            var half = 27 - k * 0.8, high = 27 - k * 0.9, yaw = 0.96 + Math.cos(k * 0.8) * 0.14;
            var low = (Math.sin(t * 0.32 * (COILS.stir === 2 ? 2.2 : 1) - k * 0.95) - 0.1) * 7 - 2;
            var f = frame([cx, SEA + low, cz], yaw, 1);
            for (var j = 0; j < S; j++) {
              var u = ((j + 0.5) / S - 0.5) * 2, top = high * Math.sqrt(1 - u * u * 0.98), in2 = (high - 11) * Math.sqrt(Math.max(0, 1 - u * u * 1.9));
              if (top + low < -2) continue;
              pen.part(f, 'box', [0, (top + in2) / 2 - 1, u * half], [11.4, top - in2 + 1, half * 2 / S + 0.1], tone(EMERALD, top + (j % 2) * 5, 0, 32), k < 3 ? { dec: 'serp_big', dw: 1 } : null);
              pen.part(f, 'box', [0, top + 0.2, u * half], [9.2, 1.2, half * 2 / S + 0.1], tone(JADE, top, 0, 30));
              if (j % 2 === 0) pen.part(f, 'box', [0, top + 2.4, u * half], [1.2, 3.6, 3.0], CREST[j % 3]);
            }
            [-1, 1].forEach(function (e) {
              pen.part(f, 'box', [0, -low + 0.1, e * half], [17, 0.4, 7], FOAM, { a: 0.7 });
            });
          }
        }
      };
    });

    /* The rune stones at the ends of her humps: MIND THE GAP, lit green while
       the hump beside it lies up, amber when it is about to go, red when it
       is down in the sea. */
    Rigs.register('serp_runes', function (spec) {
      var i = spec.i, z = spec.ax === 'x';
      return {
        radius: 14,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 120)) return;
          var plan = COILS.stir === 1 && COILS.plan, soon = plan && (plan.down.indexOf(i) >= 0 || plan.up.indexOf(i) >= 0);
          var state = soon ? 'warn' : (isUp(i) && !(COILS.moving[i] && !COILS.moving[i].up) ? 'up' : 'down');
          if (soon && Math.sin(t * 10 + spec.seed) < -0.3) state = isUp(i) ? 'up' : 'down';
          var f = frame(spec.p, z ? Math.PI / 2 : 0, 1);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [0, 0, s * 0.42], [spec.w * 0.94, 3.7, 0.05], '#ffffff', { a: -1, m: 'neon', dec: 'serp_rune_' + state, ry: s > 0 ? 0 : Math.PI });
          }
          if (soon) pen.part(f, 'box', [0, 3.3, 0], [1.2, 0.8, 1.2], '#ffc24a', { m: 'neon', a: 0.55 + 0.45 * Math.sin(t * 10) });
        }
      };
    });

    // ------------------------------------------------------------- the grotto
    /* An egg: four blocks, wide in the middle, lit from inside, a darker
       freckle here and there; what is in it moves now and then. */
    var egg = function (pen, f, size, hue, seed, t, stir) {
      var warm = 0.5 + 0.5 * Math.sin(t * 0.9 + seed * 1.7), kick = Math.max(0, Math.sin(t * 0.5 + seed * 2.3) - 0.93) * 14 + (stir || 0);
      var g = child(f, [0, 0, 0], Math.sin(t * 21 + seed) * 0.05 * kick, 0, Math.sin(t * 17 + seed * 3) * 0.07 * kick, size);
      pen.part(g, 'box', [0, 0.35, 0], [1.5, 0.7, 1.5], hue, { m: 'neon', a: 0.96 });
      pen.part(g, 'box', [0, 1.3, 0], [2.1, 1.3, 2.1], hue);
      pen.part(g, 'box', [0, 2.35, 0], [1.75, 0.9, 1.75], hue);
      pen.part(g, 'box', [0, 3.0, 0], [1.05, 0.6, 1.05], hue);
      pen.part(g, 'box', [0, 1.34, 0], [2.3, 0.34 + warm * 0.12, 2.3], '#fff4c0', { m: 'neon', a: 0.28 + 0.3 * warm });
      for (var k = 0; k < 4; k++) {
        var a = k * TAU / 4, sx = Math.sin(a), cz = Math.cos(a), y = 0.95 + hash(seed + k) * 1.1;
        pen.part(g, 'box', [sx * (1.03 - (y > 1.9 ? 0.16 : 0)) + cz * (hash(seed * 3 + k) - 0.5), y, cz * (1.03 - (y > 1.9 ? 0.16 : 0)) + sx * (hash(seed * 5 + k) - 0.5)],
                 [Math.abs(sx) > 0.5 ? 0.08 : 0.3, 0.3, Math.abs(cz) > 0.5 ? 0.08 : 0.3], '#7a3a2a', { a: 0.5 });
      }
      return g;
    };
    Rigs.register('serp_eggs', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 92) || !inGrotto(pen, spec.p)) return;
          (spec.eggs || []).forEach(function (e) {
            egg(pen, frame([spec.p[0] + e[0], spec.p[1] + e[1], spec.p[2] + e[2]], e[5] * 1.3, 1), e[3], e[4], e[5], t, COILS.stir * 0.5);
          });
        }
      };
    });

    /* A baby of hers: a neck of little blocks out of whatever it is in, big
       eyes, two buds for horns; it looks at whoever is near. */
    var baby = function (pen, f, t, o) {
      var up = o.up, lx = o.yaw || 0, n = 6, p = [0, 0, 0], a = 0;
      for (var k = 0; k < n; k++) {
        a = Math.sin(t * 1.4 + k * 0.6 + (o.seed || 0)) * 0.13;
        var q = [p[0] + Math.sin(a) * 0.5, p[1] + 0.52 * up, p[2] + 0.06 * k * up];
        pen.part(f, 'box', [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2], [0.92 - k * 0.05, 0.56, 0.92 - k * 0.05], k % 2 ? '#3fd8a0' : '#2bbd8a');
        pen.part(f, 'box', [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2 + 0.42], [0.6, 0.56, 0.14], '#ffe08a');
        if (k % 2) pen.part(f, 'box', [p[0], p[1] + 0.26, p[2] - 0.5], [0.16, 0.36, 0.3], CREST[1]);
        p = q;
      }
      var h = child(f, p, -0.1 + Math.sin(t * 0.8) * 0.08, lx, Math.sin(t * 1.1) * 0.12);
      pen.part(h, 'box', [0, 0.45, 0.1], [1.35, 1.05, 1.25], '#3fd8a0');
      pen.part(h, 'box', [0, 0.24, 0.92], [0.98, 0.6, 0.7], '#56e8b0');
      pen.part(h, 'box', [0, -0.04, 0.86], [0.86, 0.14, 0.62], '#ffe08a');
      var blink = (t + (o.seed || 0)) % 3.7 < 0.14;
      for (var s = -1; s <= 1; s += 2) {
        pen.part(h, 'box', [s * 0.62, 0.62, 0.42], [0.24, blink ? 0.1 : 0.52, 0.5], blink ? '#2bbd8a' : '#fff8d0');
        if (!blink) pen.part(h, 'box', [s * 0.72, 0.62, 0.5], [0.08, 0.38, 0.22], '#101a14');
        pen.part(h, 'box', [s * 0.36, 1.12, -0.2], [0.22, 0.42, 0.22], '#f6efda');
        pen.part(h, 'box', [s * 0.2, 0.46, 1.28], [0.1, 0.1, 0.04], '#1a3a2a');
        pen.part(h, 'box', [s * 0.86, 0.5, -0.3], [0.4, 0.5, 0.12], CREST[0], { ry: -s * 0.5, rz: s * (0.3 + Math.sin(t * 5) * 0.12) });
      }
      if ((t * 0.37 + (o.seed || 0)) % 1 > 0.86) pen.part(h, 'box', [0, 0.06, 1.62], [0.16, 0.05, 0.9], '#f04a5a');
      return h;
    };

    /* One egg by the big nest comes to its time: over a haul's five minutes
       the cracks run round it, the lid lifts, and somebody looks out --
       squeaks at whoever is there -- and goes back in to think about it. */
    Rigs.register('serp_hatch', function (spec, ctx) {
      var squeakAt = -9;
      return {
        radius: 24,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 90) || !inGrotto(pen, spec.p)) return;
          var u = (t / 300) % 1, crack = clamp((u - 0.15) / 0.5, 0, 1), lid = smooth((u - 0.66) / 0.05) * (1 - smooth((u - 0.965) / 0.03));
          var f = frame(spec.p, 0.4, 1.25), peek = lid * (0.55 + 0.45 * smooth(Math.sin(t * 0.7) * 0.5 + 0.5));
          var g = child(f, [0, 0, 0], 0, 0, crack > 0 ? Math.sin(t * 23) * 0.04 * Math.max(0, Math.sin(t * 1.9)) * (0.4 + crack) : 0);
          pen.part(g, 'box', [0, 0.35, 0], [1.5, 0.7, 1.5], '#ff9ad0');
          pen.part(g, 'box', [0, 1.15, 0], [2.1, 1.0, 2.1], '#ffb0dc');
          pen.part(g, 'box', [0, 1.3, 0], [2.26, 0.2, 2.26], '#fff4c0', { m: 'neon', a: 0.5 });
          var L = child(g, [-0.9 * lid, 1.65 + 0.5 * lid, 0], 0, 0, 1.15 * lid);
          pen.part(L, 'box', [0.9 * lid, 0.45, 0], [1.8, 0.9, 1.8], '#ffb0dc');
          pen.part(L, 'box', [0.9 * lid, 1.15, 0], [1.05, 0.6, 1.05], '#ffc6e6');
          for (var k = 0; k < 9; k++) {
            if (k / 9 > crack) break;
            var a = k / 9 * TAU, y = 1.5 + (k % 2 ? 0.24 : -0.1);
            pen.part(g, 'box', [Math.sin(a) * 1.06, y, Math.cos(a) * 1.06], [0.5, 0.1, 0.5], '#5a1a3a', { ry: a, rz: k % 2 ? 0.6 : -0.6 });
          }
          if (peek > 0.02) {
            var who = nearest(ctx, spec.p, 40), yaw = who ? clamp(wrap(Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) - 0.4), -1.3, 1.3) : Math.sin(t * 0.6) * 0.9;
            baby(pen, child(f, [0, 0.7, 0], 0, 0, 0, 0.92), t, { up: peek, yaw: yaw, seed: 3 });
            if (t - squeakAt > 6 && who) { squeakAt = t; hear(ctx, 'pb_serpent_squeak', spec.p, 0.7); }
          }
        }
      };
    });

    /* An egg somebody has painted.  It is hidden, and it is the only one that
       has a bow on it. */
    Rigs.register('serp_easter', function (spec) {
      var bands = ['#ff7ab0', '#fff6c8', '#6ad0ff', '#ffe04a', '#8af07a'];
      return {
        radius: 10,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 50) || !inGrotto(pen, spec.p)) return;
          var g = child(frame(spec.p, 0.5, 1), [0, 0, 0], 0, 0, Math.sin(t * 2) * 0.03, 0.8);
          [[1.4, 0.0, 0.5], [2.0, 0.5, 0.55], [2.2, 1.05, 0.6], [1.9, 1.65, 0.5], [1.3, 2.15, 0.5]].forEach(function (q, k) {
            pen.part(g, 'box', [0, q[1] + q[2] / 2, 0], [q[0], q[2], q[0]], bands[k]);
            for (var i = 0; i < 4; i++) pen.part(g, 'box', [(i - 1.5) * q[0] / 4.4, q[1] + q[2] / 2 + (i % 2 ? 0.09 : -0.09), q[0] / 2 + 0.02], [0.26, 0.2, 0.06], bands[(k + 2) % 5]);
          });
          for (var s = -1; s <= 1; s += 2) pen.part(g, 'box', [s * 0.5, 2.9, 0], [0.8, 0.5, 0.2], '#ff4a6a', { rz: s * 0.4 });
          pen.part(g, 'box', [0, 2.82, 0], [0.3, 0.3, 0.26], '#ffe04a');
        }
      };
    });

    /* The light down the hole onto the nest, dust turning in it, and her
       breath coming down it like weather. */
    Rigs.register('serp_shaft', function (spec) {
      var top = spec.p[1], low = spec.low, high = top - low;
      return {
        radius: 40, at: [spec.p[0], (top + low) / 2, spec.p[2]],
        draw: function (pen, t) {
          if (!close(pen, [spec.p[0], low, spec.p[2]], 90) || !inGrotto(pen, spec.p)) return;
          var g = 0.75 + 0.25 * Math.sin(t * 0.4), f = frame([spec.p[0], (top + low) / 2 - 2, spec.p[2]], 0, 1);
          pen.part(f, 'box', [0, 0, 0], [6.6, high, 6.6], '#ffe9a8', { a: 0.10 * g, m: 'neon' });
          pen.part(f, 'box', [0.6, 0, 0.4], [4.0, high, 4.4], '#fff6d0', { a: 0.12 * g, m: 'neon' });
          pen.part(frame([spec.p[0], low + 0.06, spec.p[2]], 0, 1), 'box', [0, 0, 0], [7.4, 0.05, 7.4], '#fff0b8', { a: 0.3 * g, m: 'neon' });
          for (var k = 0; k < 26; k++) {
            var u = (t * (0.02 + hash(k) * 0.03) + hash(k * 3)) % 1, a = hash(k * 5) * TAU + t * 0.2, r = hash(k * 7) * 3.2;
            pen.part(f, 'box', [Math.cos(a) * r, high * (0.5 - u), Math.sin(a) * r], [0.14, 0.14, 0.14], '#fff8dc', { a: 0.75, m: 'neon' });
          }
          var br = (t / 7) % 1;
          for (var q = 0; q < 7; q++) {
            var v = br * 1.7 - 0.6 - q * 0.05;
            if (v < 0 || v > 1) continue;
            pen.part(frame([spec.p[0] + Math.sin(q * 2.4) * 2.2, lerp(top - 4, low + 2, v), spec.p[2] + Math.cos(q * 2.4) * 2.2], q, 1), 'sph', [0, 0, 0],
                     [3 + v * 5, 2 + v * 2, 3 + v * 5], '#ffffff', { a: 0.2 * Math.sin(v * Math.PI) });
          }
        }
      };
    });

    /* The warm spring: light going over it, bubbles coming up, a steam. */
    Rigs.register('serp_spring', function (spec) {
      return {
        radius: 16,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 70) || !inGrotto(pen, spec.p)) return;
          for (var k = 0; k < 9; k++) {
            var u = (t * (0.5 + hash(k) * 0.4) + hash(k * 3)) % 1, x = (hash(k * 5 + Math.floor(t * 0.5 + hash(k))) - 0.5) * 7, z = (hash(k * 7) - 0.5) * 5.6;
            var s = 0.2 + u * 0.5;
            pen.part(frame([spec.p[0] + x, spec.p[1] + 0.05, spec.p[2] + z], 0, 1), 'box', [0, s * 0.3, 0], [s, s * 0.7, s], '#eafffb', { a: 0.8 * (1 - u) });
          }
          for (var m = 0; m < 5; m++) {
            var v = (t * 0.14 + m / 5) % 1;
            pen.part(frame([spec.p[0] + Math.sin(m * 2 + t * 0.3) * 2.6, spec.p[1] + 0.6 + v * 7, spec.p[2] + Math.cos(m * 3) * 2], m, 1), 'sph', [0, 0, 0], [1.6 + v * 3, 1 + v * 1.6, 1.6 + v * 3], '#d8fff6', { a: 0.16 * Math.sin(v * Math.PI) });
          }
        }
      };
    });

    /* A baby of hers in a bucket: somebody at the Saddlery is keeping it.  It
       comes up to look at you, and spits. */
    Rigs.register('serp_baby', function (spec, ctx) {
      var spitAt = -9;
      return {
        radius: 12,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 80)) return;
          var f = frame(spec.p, spec.yaw || 0, 1), who = nearest(ctx, spec.p, 16);
          this.up = lerp(this.up === undefined ? 0.4 : this.up, who ? 1 : 0.42 + 0.2 * Math.sin(t * 0.5), 0.05);
          for (var k = 0; k < 8; k++) {
            var a = k / 8 * TAU;
            pen.part(f, 'box', [Math.sin(a) * 1.0, 0.95, Math.cos(a) * 1.0], [0.86, 1.9, 0.18], k % 2 ? '#9a6c42' : '#8a5e38', { ry: a });
          }
          pen.part(f, 'box', [0, 1.62, 0], [2.24, 0.2, 2.24], '#8a8e96', { m: 'metal' });
          pen.part(f, 'box', [0, 1.7, 0], [1.8, 0.1, 1.8], '#6af0dc', { m: 'glass', a: 0.8 });
          var yaw = who ? clamp(wrap(Math.atan2(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) - (spec.yaw || 0)), -1.6, 1.6) : Math.sin(t * 0.4) * 1.2;
          var h = baby(pen, child(f, [0, 0.9, 0], 0, 0, 0, 0.9), t, { up: this.up, yaw: yaw, seed: 1 });
          if (who && t - spitAt > 5.5) { spitAt = t; hear(ctx, 'pb_serpent_squeak', spec.p, 0.6); }
          var s = t - spitAt;
          if (s > 0.2 && s < 1.0) {
            for (var q = 0; q < 6; q++) {
              var v = s - 0.2 - q * 0.03;
              if (v > 0) pen.part(h, 'box', [0, 0.3 + 2.4 * v - 9 * v * v, 1.4 + 7 * v], [0.22, 0.22, 0.22], '#a8f4ff', { a: 0.9 });
            }
          }
        }
      };
    });

    // ------------------------------------------------------------- the islets
    /* The Rose Window's light: the sun through her great scale, laid down in
       colours on the grass behind it, moving as the cloud does. */
    var PANES = ['#e8485a', '#f7a43a', '#ffd84a', '#4ad07a', '#3ab8e8', '#8a6af0', '#f078c8'];
    Rigs.register('serp_window', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 170)) return;
          var g = 0.55 + 0.45 * Math.sin(t * 0.21), x0 = spec.p[0] - 6.4, z0 = spec.p[2] - 6.6;
          for (var j = 0; j < 5; j++) {
            for (var i = 0; i < 3; i++) {
              var w = [3.0, 4.2, 4.4, 3.8, 2.4][j];
              pen.part(frame([x0 + (i - 1) * w - j * 0.5, 11.94 + (i + j) * 0.012, z0 + 4.6 - j * 2.3], 0, 1), 'box', [0, 0, 0], [w - 0.2, 0.04, 2.1], PANES[(i * 2 + j * 3) % 7], { a: 0.34 + 0.3 * g, m: 'neon' });
            }
          }
          for (var k = 0; k < 3; k++) {
            pen.rod([spec.p[0] + (k - 1) * 3.4, spec.p[1] - 1, spec.p[2]], [x0 + (k - 1) * 3.6, 11.9, z0], 3.0, PANES[(k * 2 + 1) % 7], { a: 0.09 + 0.06 * g, m: 'neon' }, 'box');
          }
          // a glint crossing the glass
          var u = (t * 0.12) % 1.6;
          if (u < 1) pen.part(frame([spec.p[0] - 7 + u * 14, spec.p[1], spec.p[2] + 0.62], 0, 1), 'box', [0, 0, 0], [0.8, 12, 0.05], '#ffffff', { a: 0.4 * Math.sin(u * Math.PI), rz: 0.35 });
        }
      };
    });

    /* Weed hung on the drying loft, stirring. */
    Rigs.register('serp_kelpwind', function (spec) {
      var G = ['#7d8c32', '#8f9a3c', '#6a7a2a', '#a4a844'];
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 110) || buried(pen)) return;
          for (var j = 0; j < 4; j++) {
            for (var k = 0; k < 9; k++) {
              var x = spec.p[0] - 5.4 + k * 1.35, y = spec.p[1] + 5.6 - j * 3.2, a = Math.sin(t * 1.1 + k * 0.7 + j) * 0.2;
              if (Math.abs(x - spec.p[0]) > [3.6, 5.2, 5.8, 5.4][j]) continue;
              var f = child(frame([x, y, spec.p[2] + 0.8], 0, 1), [0, 0, 0], a, 0, a * 0.4);
              pen.part(f, 'box', [0, -1.0, 0], [0.62, 2.0, 0.1], G[(j + k) % 4]);
              pen.part(child(f, [0, -2.0, 0], a * 0.8, 0, 0), 'box', [0, -0.6, 0], [0.42, 1.2, 0.08], G[(j + k + 1) % 4]);
            }
          }
        }
      };
    });

    Rigs.register('serp_steam', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 90)) return;
          for (var k = 0; k < 8; k++) {
            var u = (t * 0.2 + k / 8) % 1;
            pen.part(frame([spec.p[0] + Math.sin(k * 2.1 + t * 0.6) * (0.6 + u), spec.p[1] + u * 5.4, spec.p[2] + Math.cos(k * 1.7) * 0.8], k, 1), 'sph', [0, 0, 0], [1 + u * 2, 0.8 + u * 1.4, 1 + u * 2], '#f0fae0', { a: 0.34 * Math.sin(u * Math.PI) });
          }
          for (var b = 0; b < 5; b++) {
            var v = (t * 0.9 + b * 0.37) % 1, s = 0.3 + 0.4 * v;
            pen.part(frame([spec.p[0] + (hash(b * 3 + Math.floor(t * 0.9 + b * 0.37)) - 0.5) * 2.6, spec.p[1], spec.p[2] + (hash(b * 5) - 0.5) * 2.6], 0, 1), 'box', [0, 0, 0], [s, s * 0.6, s], '#c8d86a', { a: 1 - v });
          }
        }
      };
    });

    /* The Slough: rags of old skin lifting in the draught that goes through it. */
    Rigs.register('serp_skinwind', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 90)) return;
          for (var k = 0; k < 12; k++) {
            var along = k % 2, u = (k + 0.5) / 12, a = Math.sin(t * 1.6 + k * 1.3) * 0.5;
            var x = along ? spec.p[0] + 30 * u : spec.p[0] - 4.4 + (k % 3) * 4.2, z = along ? spec.p[2] - 4 + (k % 3) * 4 : spec.p[2] - 28 * u;
            var f = child(frame([x, spec.p[1] + 5.0, z], k, 1), [0, 0, 0], a, 0, 0);
            pen.part(f, 'box', [0, -1.1, 0], [1.1, 2.2, 0.06], '#f6f1d8', { a: 0.6, dec: 'serp_skin', dw: 1 });
            pen.part(child(f, [0, -2.2, 0], a * 0.9, 0, 0), 'box', [0, -0.6, 0], [0.7, 1.2, 0.05], '#efe9c8', { a: 0.5 });
          }
          for (var m = 0; m < 14; m++) {
            var v = (t * 0.05 + hash(m)) % 1;
            pen.part(frame([spec.p[0] + 34 * v - 2, spec.p[1] - 1 + Math.sin(t * 0.7 + m) * 2 + hash(m * 3) * 4, spec.p[2] + (hash(m * 5) - 0.5) * 9], t + m, 1), 'box', [0, 0, 0], [0.26, 0.05, 0.26], '#fffbe8', { a: 0.8, rx: t + m });
          }
        }
      };
    });

    var flame = function (pen, p, s, t, seed) {
      for (var k = 0; k < 3; k++) {
        var j = 1 + 0.25 * Math.sin(t * (11 + k * 3) + seed + k * 2);
        pen.part(frame([p[0] + Math.sin(t * 7 + seed + k) * 0.08 * s, p[1] + s * (0.5 - k * 0.1) * j, p[2]], t * 2 + k, 1), 'cone', [0, 0, 0],
                 [s * (0.9 - k * 0.26), s * (1.5 - k * 0.42) * j, s * (0.9 - k * 0.26)], ['#ff7a2a', '#ffb03a', '#fff0a0'][k], { m: 'neon', a: 0.9 });
      }
    };
    Rigs.register('serp_candles', function (spec) {
      return {
        radius: 14,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 70)) return;
          (spec.spots || []).forEach(function (s, i) { flame(pen, [spec.p[0] + s[0], spec.p[1] + s[1], spec.p[2] + s[2]], 0.34, t, i * 2.7); });
        }
      };
    });
    /* The long fire down the middle of the hall: flames, sparks, the smoke
       going up into the hull; a cauldron on its chain over it. */
    Rigs.register('serp_fire', function (spec, ctx) {
      var heard = -9;
      return {
        radius: 24,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 90)) return;
          var e = viewer(ctx);
          if (e && t - heard > 2.6 && Math.hypot(e[0] - spec.p[0], e[2] - spec.p[2]) < 24) { heard = t; hear(ctx, 'pb_serpent_fire', spec.p, 0.4); }
          for (var k = 0; k < 5; k++) flame(pen, [spec.p[0] + (k % 2 ? 0.4 : -0.35), spec.p[1], spec.p[2] - spec.long / 2 + 0.5 + k * (spec.long - 1) / 4], 1.2 + (k % 2) * 0.4, t, k * 3.1);
          for (var s = 0; s < 8; s++) {
            var u = (t * (0.35 + hash(s) * 0.2) + hash(s * 3)) % 1;
            pen.part(frame([spec.p[0] + Math.sin(t * 2 + s * 2) * u * 1.4, spec.p[1] + u * 9, spec.p[2] + (hash(s * 7) - 0.5) * spec.long], 0, 1), 'box', [0, 0, 0], [0.12, 0.12, 0.12], '#ffc05a', { m: 'neon', a: 1 - u });
          }
          for (var m = 0; m < 6; m++) {
            var v = (t * 0.1 + m / 6) % 1;
            pen.part(frame([spec.p[0] + Math.sin(m * 2 + t * 0.4) * 1.2, spec.p[1] + 4 + v * 10, spec.p[2] + Math.cos(m * 3) * 2], m, 1), 'sph', [0, 0, 0], [1.4 + v * 3, 1 + v * 2, 1.4 + v * 3], '#cfc6b8', { a: 0.14 * Math.sin(v * Math.PI) });
          }
          // the cauldron, swinging a little
          var f = child(frame([spec.p[0], spec.p[1] + 14.6, spec.p[2] - 2.2], 0, 1), [0, 0, 0], Math.sin(t * 0.8) * 0.02, 0, Math.sin(t * 0.63) * 0.02);
          pen.part(f, 'box', [0, -5.2, 0], [0.1, 10.6, 0.1], '#3a3a40', { m: 'metal' });
          pen.part(f, 'box', [0, -11.3, 0], [1.3, 1.0, 1.3], '#2c2c32', { m: 'metal' });
          pen.part(f, 'box', [0, -10.72, 0], [1.56, 0.22, 1.56], '#4a4a52', { m: 'metal' });
          pen.part(f, 'box', [0, -10.62, 0], [1.2, 0.1, 1.2], '#c88a3a');
        }
      };
    });

    // -------------------------------------------------------------- the people
    /* The islanders: the maps' mannequins (static/js/game/mannequin.js), who
       they are said with a helmet, a hat, a cloak and what they are at. */
    var person = function (pen, f, o) { var M = global.Mannequin; return M && o ? M.draw(pen, f, o) : null; };
    var folkHat = function (name) { var F = global.PBFolk; return F && F.HATS[name] ? F.HATS[name] : name; };
    /* An iron helmet with a guard down the nose, a gilt band; horns only on
       the ones for sale. */
    var helm = function (pen, f, o) {
      var M = global.Mannequin, c = o.hatColour || '#9aa0a8', b = o.band || '#d8a83a';
      M.place(pen, f, 'hemi', [0, -0.5, 0], [1.76, 2.1, 1.72], c, [0, 0, 0], { m: 'metal' });
      pen.part(f, 'rbox', [0, -0.44, 0], [1.78, 0.24, 1.74], b, { m: 'metal' });
      if (pen.near === false) return;
      pen.part(f, 'box', [0, 0.02, 0], [0.2, 0.9, 1.6], b, { m: 'metal' });
      pen.part(f, 'box', [0, -0.86, 0.82], [0.24, 0.8, 0.12], b, { m: 'metal' });
      if (o.horns) {
        for (var s = -1; s <= 1; s += 2) {
          pen.part(f, 'box', [s * 1.1, -0.2, 0], [0.7, 0.4, 0.4], '#efe6cc');
          pen.part(f, 'box', [s * 1.42, 0.2, 0], [0.36, 0.7, 0.34], '#f6efda');
          pen.part(f, 'box', [s * 1.36, 0.7, 0], [0.22, 0.5, 0.22], '#c8b890');
        }
      }
    };
    var cloak = function (colour) {
      return function (pen, B, fr) {
        var T = fr.trunk, z = -B.torso[0].size[2] / 2 - 0.14;
        pen.part(T, 'box', [0, 0.75, z], [2.1, 2.9, 0.16], colour, { rx: 0.06 });
        pen.part(T, 'box', [0, -1.15, z - 0.12], [2.3, 1.1, 0.14], colour, { rx: 0.12 });
        pen.part(T, 'box', [0, 2.02, 0], [1.9, 0.34, 1.3], '#6a5038');
      };
    };
    var KIN = [
      { hat: helm, kit: [cloak('#b8342a')] }, { hat: helm, hatColour: '#7a8088', kit: [cloak('#2c6cb4')] },
      { hat: 'beanie', hatColour: '#c8963a', kit: [{ k: 'scarf', c: '#2a7a5a' }] }, { hat: helm, kit: [cloak('#3a7a4a')], band: '#b8b8c0' },
      { hat: 'headband', hatColour: '#d8a83a', kit: [cloak('#7a4a9a')] }, { hat: 'beanie', hatColour: '#8a3a2a' }
    ];
    var kin = function (i) { var o = {}, k = KIN[i % KIN.length]; for (var q in k) o[q] = k[q]; return o; };
    /* A drinking horn. */
    var horn = function (pen, h) {
      pen.part(h, 'box', [0, 0.1, 0.24], [0.42, 0.42, 0.42], '#efe0b8', { rx: 0.5 });
      pen.part(h, 'box', [0, -0.16, 0.44], [0.3, 0.3, 0.42], '#c8a868', { rx: 0.9 });
      pen.part(h, 'box', [0, 0.32, 0.14], [0.5, 0.12, 0.5], '#e0b040', { m: 'metal', rx: 0.5 });
    };
    var pole = function (pen, fr, from, to, w, c) { pen.rod(point(fr, from), point(fr, to), w, c, null, 'box'); };

    /* The feast in the Keel Hall: four at the boards, the skald with a lyre,
       somebody large on the high seat -- and all of them on their feet with
       their horns up when the drums start. */
    Rigs.register('serp_feast', function (spec, ctx) {
      var seats = [[-8.9, -4.0, Math.PI / 2, 0], [-8.9, 0.6, Math.PI / 2, 1], [8.9, -3.0, -Math.PI / 2, 2], [8.9, 1.8, -Math.PI / 2, 3]];
      var up = 0, heard = -20;
      return {
        radius: 30,
        update: function (dt) { up += ((COILS.stir ? 1 : 0) - up) * (1 - Math.exp(-Math.min(dt, 0.1) * 3)); },
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M || !close(pen, spec.p, 80)) return;
          var e = viewer(ctx);
          if (e && t - heard > 13 && Math.hypot(e[0] - spec.p[0], e[2] - spec.p[2]) < 26) { heard = t; hear(ctx, 'pb_serpent_lyre', spec.p, 0.45); }
          seats.forEach(function (s, i) {
            var f = frame([spec.p[0] + s[0], spec.p[1], spec.p[2] + s[1]], s[2], 1);
            var o = M.merge(M.idle(t, i * 3.1), kin(s[3]), { t: t, seed: i, hold: horn });
            if (up < 0.95) o = M.merge(o, { sit: 'chair', seat: 1.5, sitK: 1 - up }, i % 2 ? M.sip(t, i * 2.3, -1) : M.talk(t, i * 1.9, 1));
            if (up > 0.5) o = M.merge(o, M.cheer(t, i), { bob: 0 });
            o.hat = o.hat && typeof o.hat === 'string' ? folkHat(o.hat) : o.hat;
            person(pen, f, o);
          });
          // the skald, by the fire, a lyre on the arm
          var g = frame([spec.p[0] + 3.6, spec.p[1], spec.p[2] - 4.4], -2.2, 1);
          var strum = Math.sin(t * 9) * 0.16;
          var fr = person(pen, g, M.merge(M.idle(t, 9), kin(4), { t: t, aimL: [0.5, 1.5, 1.2], aimR: [-0.1 + strum, 1.55, 1.25],
            nod: -0.1 + Math.sin(t * 1.1) * 0.08, tilt: Math.sin(t * 0.8) * 0.1, sway: Math.sin(t * 1.6) * 0.04 }));
          if (fr) {
            var L = child(fr.trunk, [0.25, 1.75, 1.35], 0, 0.1, 0.12);
            pen.part(L, 'box', [0, -0.6, 0], [1.1, 0.5, 0.3], '#a86a34');
            pen.part(L, 'box', [-0.46, 0.2, 0], [0.18, 1.3, 0.2], '#c88a4a');
            pen.part(L, 'box', [0.46, 0.2, 0], [0.18, 1.3, 0.2], '#c88a4a');
            pen.part(L, 'box', [0, 0.9, 0], [1.3, 0.18, 0.22], '#a86a34');
            for (var q = 0; q < 5; q++) pen.part(L, 'box', [-0.3 + q * 0.15, 0.2, 0.06], [0.03, 1.3, 0.03], '#ffe9b0', { m: 'metal' });
          }
          for (var n = 0; n < 3; n++) {
            var u = (t * 0.3 + n / 3) % 1, nf = frame([spec.p[0] + 3.4 - u * 2, spec.p[1] + 5 + u * 4, spec.p[2] - 4 + Math.sin(n * 3 + t) * 0.8], 0.6, 1);
            pen.part(nf, 'box', [0, 0, 0], [0.34, 0.28, 0.1], '#ffd86a', { a: Math.sin(u * Math.PI) });
            pen.part(nf, 'box', [0.15, 0.4, 0], [0.06, 0.8, 0.06], '#ffd86a', { a: Math.sin(u * Math.PI) });
          }
          // the high seat
          var h = frame([spec.p[0], spec.p[1] + 0.9, spec.p[2] - 7.2], 0, 1.06);
          person(pen, h, M.merge(M.idle(t, 5), { hat: helm, horns: true, band: '#ffd24a', kit: [cloak('#8a2a5a')], t: t }, up < 0.6 ?
            M.merge({ sit: 'chair', seat: 1.62, la: -0.7, lx: 0.3 }, M.sip(t, 4.4, -1), { hold: horn }) : { sit: 'chair', seat: 1.62, aimR: [-1.2, 3.2, 1.2], hold: horn, nod: -0.15 }));
        }
      };
    });

    /* The war drums on Skald's Rock.  They keep a slow beat for her to sleep
       to; when it changes, get off her back. */
    Rigs.register('serp_drums', function (spec, ctx) {
      var beatAt = -1;
      return {
        radius: 40,
        update: function (dt, t) {
          var hot = COILS.stir > 0, period = hot ? 0.36 : 2.4, n = Math.floor(t / period);
          if (n !== beatAt) {
            beatAt = n;
            var e = viewer(ctx), d = e ? Math.hypot(e[0] - spec.p[0], e[2] - spec.p[2]) : 999;
            if (hot ? d < 260 : d < 50) hear(ctx, 'pb_serpent_drum', spec.p, hot ? 1 : 0.5);
          }
        },
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M || !close(pen, spec.p, 130) || buried(pen)) return;
          var hot = COILS.stir > 0, period = hot ? 0.36 : 2.4;
          for (var s = -1; s <= 1; s += 2) {
            var ph = (t / period + (s > 0 ? 0 : 0.5)) % 2, l = Math.pow(Math.max(0, Math.cos(ph * Math.PI)), 3), r = Math.pow(Math.max(0, -Math.cos(ph * Math.PI)), 3);
            var f = frame([spec.p[0] + s * 11.4, spec.p[1], spec.p[2] - 3.7], 0, 1);
            var lift = hot ? 1.8 : 1.0;
            var o = M.merge(M.idle(t, s * 3), kin(s > 0 ? 0 : 1), { t: t, aimL: [0.75, 1.4 + (1 - l) * lift, 1.6 - (1 - l) * 0.5], aimR: [-0.75, 1.4 + (1 - r) * lift, 1.6 - (1 - r) * 0.5],
              lean: 0.08 + 0.05 * Math.max(l, r), bob: hot ? -0.08 * Math.max(l, r) : 0, spread: 0.12 });
            var fr = person(pen, f, o);
            if (fr) {
              [['l', l], ['r', r]].forEach(function (q) {
                var h = fr.hand[q[0]], tip = [h.p[0], h.p[1] - 0.15 + (1 - q[1]) * 0.7, h.p[2] + 1.3];
                pen.rod(h.p, tip, 0.14, '#8a5e38', null, 'box');
                pen.part(frame(tip, 0, 1), 'box', [0, 0, 0], [0.4, 0.4, 0.4], '#f2ecdc');
              });
            }
            var hit = Math.max(l, r);
            pen.part(frame([spec.p[0] + s * 11.4, spec.p[1] + 3.08, spec.p[2]], 0, 1), 'cyl', [0, 0, 0], [4.6, 0.05, 4.6], hot ? '#ffb05a' : '#fff4d8', { a: 0.75 * hit, m: 'neon' });
          }
        }
      };
    });

    /* Somebody at work: ``job`` says at what.  One rig for all of them. */
    var JOBS = {
      // watering the seedlings in the Scale House
      water: function (pen, f, t, M) {
        var tip = 0.35 + 0.35 * Math.sin(t * 0.8), fr = person(pen, f, M.merge(M.idle(t, 2), { hat: folkHat('straw'), kit: ['apron'], t: t, aimR: [-0.6, 1.9, 1.5], aimL: [0.7, 0.9, 0.9], turn: Math.sin(t * 0.5) * 0.3 }));
        if (!fr) return;
        var h = child(fr.hand.r, [0, 0, 0.3], tip, 0, 0);
        pen.part(h, 'box', [0, -0.5, 0.2], [0.8, 0.9, 0.9], '#5ab0a0', { m: 'metal' });
        pen.part(h, 'box', [0, -0.3, 1.1], [0.2, 0.2, 1.1], '#5ab0a0', { m: 'metal', rx: -0.4 });
        if (tip > 0.3) for (var k = 0; k < 7; k++) {
          var u = (t * 1.6 + k / 7) % 1, q = point(h, [(k - 3) * 0.05, 0.1 - u * 0.2, 1.7 + u * 0.4]);
          pen.part(frame([q[0], q[1] - u * u * 1.5, q[2]], 0, 1), 'box', [0, 0, 0], [0.08, 0.2, 0.08], '#bff4ff', { a: 0.9 });
        }
      },
      // stirring the vat in the Kelp Works
      stir: function (pen, f, t, M) {
        var a = t * 1.3, x = Math.sin(a) * 0.7, z = 1.5 + Math.cos(a) * 0.5;
        var fr = person(pen, f, M.merge(M.idle(t, 3), { hat: folkHat('sou'), hatColour: '#8a9a3a', kit: [{ k: 'apron', c: '#5a6a3a' }], t: t, aimR: [x - 0.2, 1.9, z], aimL: [x + 0.25, 2.5, z - 0.3], lean: 0.1, twist: x * 0.1 }));
        if (fr) pole(pen, f, [x * 1.1, 5.6, z - 0.6], [x * 1.7, 2.6, z + 1.9], 0.22, '#8a5e38');
      },
      // cutting out a girth as long as a street
      stitch: function (pen, f, t, M) {
        var k = Math.sin(t * 2.4), fr = person(pen, f, M.merge(M.idle(t, 6), { hat: 'beret', hatColour: '#7a3a24', kit: [{ k: 'apron', c: '#a8743c' }], t: t, aimR: [-0.5 + k * 0.5, 1.2 + Math.abs(k) * 0.4, 1.7], aimL: [0.7, 1.05, 1.6], lean: 0.14, nod: 0.3 }));
        if (fr) { var h = fr.hand.r; pen.part(h, 'box', [0, 0.1, 0.4], [0.16, 0.16, 0.9], '#c8ccd2', { m: 'metal' }); pen.part(h, 'box', [0, 0.1, 0], [0.24, 0.24, 0.4], '#6a4022'); }
      },
      // the dentist, up a ladder at a fang with a scrubbing brush
      scrub: function (pen, f, t, M) {
        var k = Math.sin(t * 7), fr = person(pen, f, M.merge(M.idle(t, 1), { hat: 'headband', hatColour: '#f4f4f0', kit: [{ k: 'apron', c: '#f4f8f8' }], t: t, aimR: [-0.3, 2.5 + k * 0.5, 1.5], aimL: [0.3, 1.8 + k * 0.5, 1.4], lean: 0.05, nod: -0.12 }));
        if (!fr) return;
        pole(pen, fr.trunk, [0.1, 1.2 + k * 0.5, 1.4], [-0.2, 3.6 + k * 0.5, 2.0], 0.16, '#e8d8b0');
        pen.part(fr.trunk, 'box', [-0.22, 3.8 + k * 0.5, 2.2], [1.0, 0.4, 0.4], '#3ab8e8');
        pen.part(fr.trunk, 'box', [-0.22, 3.8 + k * 0.5, 2.5], [0.9, 0.34, 0.3], '#ffffff');
        for (var b = 0; b < 7; b++) {
          var u = (t * 0.7 + b / 7) % 1, q = point(fr.trunk, [(hash(b) - 0.5) * 1.8, 3.8 - u * 3.4, 2.7 + hash(b * 3) * 0.5]);
          pen.part(frame(q, t + b, 1), 'box', [0, 0, 0], [0.34, 0.34, 0.34], '#ffffff', { a: 0.85 * (1 - u) });
        }
      },
      // the scrimshander, chisel and mallet
      chisel: function (pen, f, t, M) {
        var k = Math.pow(Math.max(0, Math.sin(t * 4.4)), 2), fr = person(pen, f, M.merge(M.idle(t, 8), { hat: folkHat('flatcap'), kit: [{ k: 'apron', c: '#8a6a42' }], t: t, aimL: [0.15, 2.2, 1.5], aimR: [-0.55, 2.4, 1.5 - k * 0.6], nod: 0.05 }));
        if (!fr) return;
        pole(pen, fr.trunk, [0.1, 2.2, 1.5], [0, 2.25, 2.5], 0.14, '#c8ccd2');
        pen.part(fr.hand.r, 'box', [0, 0.2, 0.3], [0.5, 0.5, 0.8], '#8a5e38');
        if (k < 0.1 && Math.sin(t * 4.4) > 0) for (var c = 0; c < 4; c++) pen.part(frame(point(fr.trunk, [(c - 1.5) * 0.4, 2.0 - k * 2 - c * 0.2, 2.7]), c + t, 1), 'box', [0, 0, 0], [0.14, 0.14, 0.14], '#fffbee');
      },
      // the toothbrush: it takes the whole of somebody to lift it
      brush: function (pen, f, t, M) {
        var k = Math.sin(t * 3.2), fr = person(pen, f, M.merge(M.idle(t, 4), kin(5), { t: t, aimR: [-0.35 + k * 0.4, 1.7, 1.5], aimL: [0.35 + k * 0.4, 2.0, 1.0], lean: 0.12, twist: k * 0.16, spread: 0.16 }));
        if (!fr) return;
        var a = [k * 0.4 + 0.3, 2.5, -0.6], b = [k * 1.5, -0.1, 4.3];
        pole(pen, fr.trunk, a, b, 0.36, '#ff6ab0');
        var B = child(fr.trunk, b, 0.35, 0, 0);
        pen.part(B, 'box', [0, 0, 0.7], [1.0, 0.36, 2.2], '#ff8ac8');
        for (var r = 0; r < 4; r++) pen.part(B, 'box', [0, -0.5, 0.1 + r * 0.45], [0.86, 0.7, 0.3], r % 2 ? '#ffffff' : '#7ad8ff');
        for (var q = 0; q < 8; q++) {
          var u = (t * 0.6 + q / 8) % 1, p = point(B, [(hash(q) - 0.5) * 2.4, -0.6 - u * 2.6, 0.6 + (hash(q * 3) - 0.5) * 2.2]);
          pen.part(frame(p, q + t, 1), 'box', [0, 0, 0], [0.5 - u * 0.2, 0.5 - u * 0.2, 0.5 - u * 0.2], '#ffffff', { a: 0.9 * (1 - u) });
        }
      },
      // the barnacles: a long scraper, and what comes off
      scrape: function (pen, f, t, M) {
        var ph = (t * 0.55) % 1, k = ph < 0.6 ? ph / 0.6 : 1 - (ph - 0.6) / 0.4, fr = person(pen, f, M.merge(M.idle(t, 7), kin(2), { t: t, aimR: [-0.4, 1.4, 1.0 + k * 0.7], aimL: [0.4, 1.0, 1.4 + k * 0.4], lean: 0.05 + k * 0.16, spread: 0.14 }));
        if (!fr) return;
        pole(pen, fr.trunk, [0, 2.4, -0.9 + k * 1.2], [0, 0.0, 3.2 + k * 1.6], 0.2, '#8a5e38');
        pen.part(fr.trunk, 'box', [0, -0.12, 3.5 + k * 1.6], [1.1, 0.12, 0.8], '#c8ccd2', { m: 'metal' });
        for (var c = 0; c < 3; c++) {
          var u = (ph + c * 0.1) % 1, q = point(fr.trunk, [(c - 1) * 0.6, 0.2 + 2.2 * u - 5 * u * u, 4.4 + u * 1.4]);
          pen.part(frame(q, c + t * 4, 1), 'box', [0, 0, 0], [0.4, 0.34, 0.4], '#c8c4b0', { a: 1 - u });
        }
      },
      // the keeper, watching her through the glass
      watch: function (pen, f, t, M) {
        var fr = person(pen, f, M.merge(M.idle(t, 11), { hat: 'peaked', hatColour: '#1f3a4a', kit: [{ k: 'scarf', c: '#c8382c' }], t: t, aimR: [-0.12, 2.76, 1.4], aimL: [0.12, 2.74, 1.4], turn: Math.sin(t * 0.3) * 0.25, twist: Math.sin(t * 0.3) * 0.3, nod: 0.12 }));
        if (fr) { pen.rod(point(fr.trunk, [-0.02, 2.74, 0.78]), point(fr.trunk, [-0.1, 2.7, 2.4]), 0.26, '#c8a040', { m: 'metal' }); pen.rod(point(fr.trunk, [-0.02, 2.74, 0.72]), point(fr.trunk, [-0.04, 2.73, 1.2]), 0.18, '#3a2a1a'); }
      },
      // two visitors: one photographs a palm tree, the other has turned round
      snap: function (pen, f, t, M) {
        var flash = (t % 5.2) < 0.12, fr = person(pen, f, M.merge(M.idle(t, 13), { hat: 'sunhat', kit: ['backpack', { k: 'lanyard', c: '#ff7a5a' }], t: t, aimR: [-0.3, 2.7, 1.4], aimL: [0.3, 2.7, 1.4], hold: 'camera' }));
        if (fr && flash) pen.part(fr.hand.r, 'sph', [0.28, 0.2, 0.8], [1.4, 1.4, 1.4], '#ffffff', { m: 'neon', a: 0.8 });
        var g = child(f, [-3.2, 0, 0.6], 0, Math.PI, 0), pat = Math.sin(t * 9) * 0.12;
        person(pen, g, M.merge(M.idle(t, 14), { hat: helm, horns: true, kit: [{ k: 'satchel', c: '#e8485a' }], t: t, aimL: [0.5, 2.9 + Math.sin(t * 6) * 0.1, 1.6], aimR: [-2.6, 1.9 + pat, -0.6], nod: -0.24, bob: Math.max(0, Math.sin(t * 6)) * 0.12 }));
      }
    };
    Rigs.register('serp_folk', function (spec) {
      return {
        radius: 10,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M || !JOBS[spec.job] || !close(pen, spec.p, 105) || buried(pen)) return;
          JOBS[spec.job](pen, frame(spec.p, spec.yaw || 0, 1), t, M);
        }
      };
    });

    /* DAYS SINCE SHE LAST MOVED: the board does its best. */
    Rigs.register('serp_board', function (spec) {
      var f = frame(spec.p, spec.yaw || 0, 1);
      return {
        radius: 12,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 90)) return;
          var secs = COILS.stir === 2 ? 0 : Math.max(0, Math.floor(t - (COILS.moved || (t - t % 47))));
          var text = '0.' + ('0000' + Math.floor(secs / 86400 * 10000)).slice(-4);
          for (var i = 0; i < text.length; i++) {
            var ch = text.charAt(i), w = 1.06;
            pen.part(f, 'box', [-2.2 + i * w + (i > 1 ? -0.4 : 0), 0, 0.02], [ch === '.' ? 0.5 : 0.94, 1.5, 0.1], '#1a2a28', { dec: 't~' + ch + '~#1a2a28~' + (secs < 8 ? '#ff6a4a' : '#7affc8') + '~0.63' });
          }
        }
      };
    });

    /* Somebody's feather, planted on the end of her nose.  It wants somebody
       to do something about it. */
    Rigs.register('serp_feather', function (spec) {
      var bend = 0;
      return {
        radius: 24,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 190)) return;
          var tick = COILS.tickle > 0 && !COILS.sneeze, want = tick ? Math.sin(t * 15) * 0.42 : Math.sin(t * 0.9) * 0.07 + 0.06 * Math.sin(t * 2.3);
          bend += (want - bend) * (tick ? 0.5 : 0.12);
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], tick ? 0.3 : 0.05, 0, bend * 0.6), n = 9, p = f;
          for (var k = 0; k < n; k++) {
            pen.part(p, 'box', [0, 0.55, 0], [0.24 - k * 0.015, 1.16, 0.2], '#fffbee');
            if (k > 1) {
              var w = [0, 0, 1.5, 2.3, 2.7, 2.7, 2.3, 1.7, 0.9][k], c = k > 6 ? '#ff5a8a' : (k % 2 ? '#fff4d0' : '#ffd86a');
              for (var s = -1; s <= 1; s += 2) pen.part(p, 'box', [s * w * 0.27, 0.72, 0], [w * 0.52, 1.0, 0.1], c, { rz: s * 0.34 });
            }
            p = child(p, [0, 1.1, 0], 0.015, 0, bend * 0.22);
          }
          if (!COILS.sneeze && !tick) {
            var u = (t * 0.5) % 1;
            pen.part(frame([spec.p[0], spec.p[1] - 1.0, spec.p[2] - 1.4], 0, 1), 'torus', [0, 0, 0], [3 + u * 5, 0.4, 3 + u * 5], '#ffd86a', { a: 0.6 * (1 - u), m: 'neon' });
          }
        }
      };
    });

    // --------------------------------------------------------------- the light
    Rigs.register('serp_lamp', function (spec) {
      return {
        radius: 240,
        draw: function (pen, t) {
          var f = frame(spec.p, t * 0.55, 1);
          pen.part(f, 'box', [0, 0, 0], [2.6, 3.0, 2.6], '#fff6c8', { m: 'neon', a: 0.7 });
          for (var s = -1; s <= 1; s += 2) {
            for (var k = 0; k < 5; k++) {
              var z0 = 3 + k * 26, w = 2.2 + k * 3.2;
              pen.part(f, 'box', [0, -k * 1.2, s * (z0 + 13)], [w, w * 0.72, 26], '#fff4bc', { a: 0.13 - k * 0.021, m: 'neon' });
            }
          }
          for (var j = 0; j < 4; j++) pen.part(f, 'box', [Math.sin(j * TAU / 4) * 1.5, 0, Math.cos(j * TAU / 4) * 1.5], [j % 2 ? 0.14 : 1.8, 2.6, j % 2 ? 1.8 : 0.14], '#bff4e8', { a: 0.4, m: 'glass' });
        }
      };
    });
    Rigs.register('serp_vane', function (spec) {
      return {
        radius: 14, blocks: true,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 260)) return;
          pen.part(frame(spec.p, 0, 1), 'box', [0, 1.1, 0], [0.26, 2.2, 0.26], '#3a3a40', { m: 'metal' });
          var f = frame([spec.p[0], spec.p[1] + 2.6, spec.p[2]], Math.sin(t * 0.23) * 1.1 + Math.sin(t * 0.9) * 0.2, 1);
          // a little gilt serpent of her own: three humps, a head, a tail
          [[-1.9, 0.3, 0.8, 0.6], [-1.1, 0.0, 0.7, 0.9], [-0.3, 0.35, 0.8, 0.6], [0.5, 0.0, 0.7, 0.9], [1.3, 0.45, 0.7, 1.1]].forEach(function (q) {
            pen.part(f, 'box', [0, q[1], q[0]], [0.22, q[3], q[2]], '#f0c040', { m: 'metal' });
          });
          pen.part(f, 'box', [0, 1.2, 2.0], [0.3, 0.6, 1.1], '#f0c040', { m: 'metal' });
          pen.part(f, 'box', [0, 0.3, -2.6], [0.12, 0.9, 0.8], '#f0c040', { m: 'metal' });
        }
      };
    });
    /* A sail: the longship's red and white stripes with the raven on them, or
       the driftwood whale's, sewn together out of whatever washed up. */
    Rigs.register('serp_sail', function (spec) {
      var ship = spec.kind2 === 'ship', W = spec.w || 13, H = spec.h || 9;
      var cols = ship ? ['#c8382c', '#f2ecdc'] : ['#e8d8b0', '#7ab8c8', '#f0a868', '#a8c87a', '#e8e0cc', '#d88a9a'];
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 260) || buried(pen)) return;
          var f = frame(spec.p, Math.PI / 2, 1), n = 8, m = 4;
          pen.part(f, 'box', [0, 0, 0], [W + 2, 0.5, 0.5], '#6a4a2e');
          for (var i = 0; i < n; i++) {
            for (var j = 0; j < m; j++) {
              var u = (i + 0.5) / n, v = (j + 0.5) / m, belly = Math.sin(u * Math.PI) * Math.sin(v * Math.PI * 0.9 + 0.2);
              var z = belly * (2.1 + 0.5 * Math.sin(t * 1.1 + i * 0.3)) + Math.sin(t * 3.4 - i * 0.7 + j) * 0.1;
              pen.part(f, 'box', [(u - 0.5) * W, -0.3 - v * H, z], [W / n + 0.05, H / m + 0.05, 0.12], ship ? cols[i % 2] : cols[(i * 3 + j * 5) % 6], { rx: (v - 0.5) * -0.35 * Math.sin(u * Math.PI) });
            }
          }
          if (ship) pen.part(f, 'box', [0, -H * 0.5, 2.95 + 0.5 * Math.sin(t * 1.1 + 1.2)], [4.6, 4.6, 0.1], '#ffffff', { a: -1, dec: 'serp_raven' });
          for (var s = -1; s <= 1; s += 2) pen.rod(point(f, [s * W / 2, -H, 0.2]), point(f, [s * 3.4, -H - 5.6, 0]), 0.12, '#c8a878');
        }
      };
    });
    Rigs.register('serp_chimes', function (spec) {
      var c = ['#f6d8cc', '#a8d8c8', '#fff4d0', '#f2b8a8', '#bfe8f0'];
      return {
        radius: 12,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 80)) return;
          for (var k = 0; k < 8; k++) {
            var a = k / 8 * TAU, sw = Math.sin(t * 2.1 + k * 1.4) * 0.16;
            var f = child(frame([spec.p[0] + Math.sin(a) * 1.7, spec.p[1], spec.p[2] + Math.cos(a) * 1.7], a, 1), [0, 0, 0], sw, 0, sw * 0.6);
            pen.part(f, 'box', [0, -0.9, 0], [0.05, 1.8, 0.05], '#e8e0cc');
            for (var q = 0; q < 3; q++) pen.part(f, 'box', [0, -0.6 - q * 0.62, 0], [0.42, 0.34, 0.14], c[(k + q) % 5]);
          }
          pen.part(frame(spec.p, t * 0.05, 1), 'box', [0, 0, 0], [3.6, 0.2, 0.2], '#a89474');
          pen.part(frame(spec.p, t * 0.05 + Math.PI / 2, 1), 'box', [0, 0, 0], [3.6, 0.2, 0.2], '#b8a686');
        }
      };
    });
    /* A long pennant on a pole, forked at the end. */
    Rigs.register('serp_banner', function (spec) {
      var c = spec.colours || ['#c8382c', '#f0c040'], L = spec.long || 7;
      return {
        radius: 16,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 170) || buried(pen)) return;
          var p = spec.p, yaw = -0.7 + Math.sin(t * 0.2 + p[0]) * 0.25, n = 8;
          for (var k = 0; k < n; k++) {
            var u = k / n, w = Math.sin(t * 4.2 - k * 0.8 + p[2]) * (0.1 + u * 0.42), long = L / n, h = spec.h || 2.0;
            var f = frame(p, yaw + w, 1), q = point(f, [0, 0, long]);
            if (k < n - 2) {
              pen.part(f, 'box', [0, h * 0.25, long / 2], [0.08, h * 0.5, long + 0.08], c[0]);
              pen.part(f, 'box', [0, -h * 0.25, long / 2], [0.08, h * 0.5, long + 0.08], c[1]);
            } else {
              pen.part(f, 'box', [0, h * 0.34, long / 2], [0.08, h * (0.36 - (k - n + 2) * 0.12), long + 0.08], c[0]);
              pen.part(f, 'box', [0, -h * 0.34, long / 2], [0.08, h * (0.36 - (k - n + 2) * 0.12), long + 0.08], c[1]);
            }
            p = [q[0], q[1] - 0.05, q[2]];
          }
        }
      };
    });

    // ---------------------------------------------------------- the sea and its own
    /* The surf round every islet: slips of foam running up the ledges and
       drawing back, each a beat behind the one beside it. */
    Rigs.register('serp_surf', function (spec) {
      var bits = [];
      (spec.isles || []).forEach(function (e, i) {
        var n = Math.round((e[2] + e[3]) * 0.42);
        for (var k = 0; k < n; k++) {
          var a = (k + 0.3 * (i % 3)) / n * TAU, c = Math.cos(a), s = Math.sin(a), p = 2 / e[4];
          var x = Math.sign(c) * Math.pow(Math.abs(c), p), z = Math.sign(s) * Math.pow(Math.abs(s), p);
          bits.push({ x: e[0], z: e[1], ux: x, uz: z, rx: e[2], rz: e[3], turn: Math.abs(z) * e[2] > Math.abs(x) * e[3] ? 0 : 1, k: k + i * 7 });
        }
      });
      return {
        radius: 260,
        draw: function (pen, t) {
          if (buried(pen)) return;
          var P = spec.p;
          bits.forEach(function (b) {
            var u = (t * 0.17 + hash(b.k) * 0.35 + b.k * 0.07) % 1, out = 8.6 - Math.sin(u * Math.PI * 0.62) * 4.4;
            var x = P[0] + b.x + b.ux * (b.rx + out), z = P[2] + b.z + b.uz * (b.rz + out);
            if (pen.away([x, 0, z]) > 125) return;
            var long = 5.4 + hash(b.k * 3) * 4, wide = 0.5 + 1.1 * (1 - u), a = 0.82 * Math.sin(Math.min(1, u * 1.1) * Math.PI);
            pen.part(frame([x, SEA + 0.05 + (b.k % 5) * 0.012, z], 0, 1), 'box', [0, 0, 0], b.turn ? [wide, 0.1, long] : [long, 0.1, wide], FOAM, { a: a });
            if (b.k % 2) pen.part(frame([x + b.ux * 2.6, SEA + 0.03, z + b.uz * 2.6], 0, 1), 'box', [0, 0, 0], b.turn ? [0.4, 0.08, long * 0.6] : [long * 0.6, 0.08, 0.4], FOAM, { a: a * 0.5 });
          });
        }
      };
    });

    /* A puffin: a barrel of a bird in a black coat, a beak too big for it. */
    var puffin = function (pen, f, t, o) {
      if (pen.away(f.p) > 85) {
        pen.part(f, 'box', [0, 1.1, 0], [0.95, 1.6, 0.9], '#1c1c22');
        pen.part(f, 'box', [0, 1.1, 0.3], [0.74, 1.3, 0.5], '#fbfaf4');
        pen.part(f, 'box', [0, 2.3, 0.2], [0.76, 0.7, 1.0], '#f4a04a');
        if (o.fly) pen.part(f, 'box', [0, 1.5 + Math.sin(t * 26 + o.seed) * 0.5, 0], [2.8, 0.14, 0.6], '#26262e');
        return;
      }
      var fly = o.fly || 0, walk = o.walk || 0, w = Math.sin(t * 9 + o.seed) * 0.16 * walk;
      var B = child(f, [0, 0.35 + Math.abs(w) * 0.3, 0], fly ? 1.15 : -0.12, 0, w);
      pen.part(B, 'box', [0, 0.75, 0], [0.95, 1.5, 0.9], '#1c1c22');
      pen.part(B, 'box', [0, 0.66, 0.3], [0.74, 1.2, 0.5], '#fbfaf4');
      var H = child(B, [0, 1.5, 0.05], fly ? -1.0 : 0.05, o.look || 0, 0);
      pen.part(H, 'box', [0, 0.34, 0], [0.76, 0.7, 0.72], '#1c1c22');
      pen.part(H, 'box', [0, 0.32, 0.12], [0.8, 0.46, 0.58], '#f2f0ea');
      pen.part(H, 'box', [0, 0.3, 0.56], [0.26, 0.5, 0.36], '#f4742a');
      pen.part(H, 'box', [0, 0.3, 0.44], [0.28, 0.54, 0.1], '#ffd24a');
      pen.part(H, 'box', [0, 0.26, 0.8], [0.22, 0.34, 0.2], '#e0402a');
      for (var s = -1; s <= 1; s += 2) {
        pen.part(H, 'box', [s * 0.41, 0.42, 0.14], [0.04, 0.13, 0.13], '#1a1a1a');
        var flap = fly ? Math.sin(t * 26 + o.seed) * 0.95 : -1.32 - Math.max(0, Math.sin(t * 0.7 + o.seed * 3) - 0.9) * 6 * Math.abs(Math.sin(t * 14));
        var W = child(B, [s * 0.46, 1.2, 0], 0, 0, s * flap);
        pen.part(W, 'box', [s * 0.62, 0, -0.05], [1.24, 0.12, 0.62], '#26262e');
        pen.part(B, 'box', [s * 0.24, -0.16, 0.2 + (walk ? Math.sin(t * 9 + o.seed + (s > 0 ? 0 : Math.PI)) * 0.2 : 0)], [0.3, 0.3, 0.42], '#f4742a');
      }
      if (o.fish) for (var k = -1; k <= 1; k++) pen.part(H, 'box', [k * 0.2, 0.16, 0.74], [0.1, 0.34, 0.16], '#bfe0ea', { m: 'metal' });
    };
    /* A stack of them: standing about, waddling to the edge, and every so
       often one is off round the rock on wings that can hardly manage it. */
    Rigs.register('serp_puffins', function (spec) {
      var n = spec.n || 6, r = spec.r || 3.2, sweep = spec.sweep || 17;
      return {
        radius: sweep + 10, blocks: true,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 190) || buried(pen)) return;
          for (var i = 0; i < n; i++) {
            var every = 17 + hash(i * 3 + spec.p[0]) * 14, u = (t + hash(i * 7) * every) % every, a0 = i / n * TAU + spec.p[2];
            var home = [spec.p[0] + Math.cos(a0) * r, spec.p[1], spec.p[2] + Math.sin(a0) * r], o = { seed: i * 2.1, look: Math.sin(t * 0.8 + i * 2) * 0.9, fish: i % 3 === 0 };
            var trip = 7.5;
            if (u < trip) {
              // once round the stack and home, dipping to the sea on the far side
              var k = u / trip, e = smooth(k * 5) * smooth((1 - k) * 5), a = a0 + k * TAU, R = r + (sweep - r) * e;
              var p = [spec.p[0] + Math.cos(a) * R, spec.p[1] + 1.4 * e - Math.sin(k * Math.PI) * (spec.dip || 7) * e, spec.p[2] + Math.sin(a) * R];
              o.fly = 1; o.look = 0;
              puffin(pen, frame(p, -a, 1), t, o);
            } else {
              var step = Math.max(0, Math.sin(t * 0.6 + i * 1.9) - 0.5) * 2;
              o.walk = step > 0.05 ? 1 : 0;
              puffin(pen, frame([home[0] + Math.sin(t * 0.3 + i) * 0.7, home[1], home[2] + Math.cos(t * 0.3 + i) * 0.7], a0 + Math.sin(t * 0.3 + i * 5) * 1.4, 1), t, o);
            }
          }
        }
      };
    });

    /* Seals on the skerries: lying like loaves, a head up to watch you by,
       a scratch, a yawn; close to, one barks and claps. */
    Rigs.register('serp_seals', function (spec, ctx) {
      var barked = -9;
      return {
        radius: 14, blocks: true,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 110) || buried(pen)) return;
          var who = nearest(ctx, spec.p, 30);
          if (who && t - barked > 7) { barked = t; hear(ctx, 'pb_serpent_bark', spec.p, 0.5); }
          for (var i = 0; i < (spec.n || 2); i++) {
            var big = i ? 0.74 : 1, yaw0 = (spec.yaw || 0) + i * 2.2 + 0.3;
            var f = frame([spec.p[0] + (i ? 1.7 : -0.8), spec.p[1], spec.p[2] + (i ? 1.0 : -0.5)], yaw0, big);
            var c = i ? '#d8d2c4' : '#7c8088', d = i ? '#efeadd' : '#9aa0a6', br = Math.sin(t * 1.4 + i * 2) * 0.04;
            var want = who ? clamp(wrap(Math.atan2(who.pos[0] - f.p[0], who.pos[2] - f.p[2]) - yaw0), -1.2, 1.2) : Math.sin(t * 0.33 + i * 3) * 0.8;
            var up = who || Math.sin(t * 0.21 + i * 1.7) > 0.1 ? 1 : 0;
            this['u' + i] = lerp(this['u' + i] || 0, up, 0.05); this['y' + i] = lerp(this['y' + i] || 0, want, 0.06);
            var u = this['u' + i], clap2 = who && t - barked < 1.6 ? Math.sin(t * 16) : 0;
            pen.part(f, 'box', [0, 0.72, -0.4], [1.9, 1.44 + br, 2.4], c);
            pen.part(f, 'box', [0, 0.4, 0.2], [1.6, 0.8, 2.6], d);
            pen.part(f, 'box', [0, 0.56, -2.0], [1.4, 1.0, 1.4], c);
            pen.part(f, 'box', [0, 0.34, -3.0], [0.8, 0.5, 1.0], c);
            for (var s = -1; s <= 1; s += 2) {
              pen.part(f, 'box', [s * 0.5, 0.26, -3.7], [0.7, 0.16, 0.8], '#5a5e66', { ry: s * 0.4 });
              pen.part(f, 'box', [s * (1.1 - Math.abs(clap2) * 0.4), 0.36 + Math.abs(clap2) * 0.3, 0.8 + Math.abs(clap2) * 0.3], [0.9, 0.18, 0.6], '#5a5e66', { rz: -s * 0.35, ry: s * clap2 * 0.7 });
            }
            var N = child(f, [0, 0.95, 0.75], -0.75 * u, 0, 0);
            pen.part(N, 'box', [0, 0.1, 0.5], [1.3, 1.2, 1.5], c);
            var H = child(N, [0, 0.35, 1.2], 0.72 * u, this['y' + i], 0);
            pen.part(H, 'box', [0, 0.2, 0.2], [1.05, 0.95, 1.05], c);
            pen.part(H, 'box', [0, 0.02, 0.84], [0.76, 0.5, 0.5], d);
            pen.part(H, 'box', [0, 0.18, 1.1], [0.26, 0.2, 0.1], '#1a1a1e');
            for (var q = -1; q <= 1; q += 2) {
              pen.part(H, 'box', [q * 0.36, 0.36, 0.72], [0.2, 0.22, 0.08], '#101014');
              pen.part(H, 'box', [q * 0.52, -0.02, 0.96], [0.5, 0.03, 0.03], '#f4f0e8', { rz: q * 0.12 });
            }
          }
        }
      };
    });

    /* A pod going by offshore, one behind another: the back, the fin, the
       blow -- and once in a while one of them comes right out. */
    Rigs.register('serp_orcas', function (spec) {
      return {
        radius: 420, blocks: true, at: [spec.p[0], 0, spec.p[2]],
        draw: function (pen, t) {
          if (buried(pen)) return;
          for (var i = 0; i < 4; i++) {
            var a = t * 0.022 + (spec.seed || 0) - i * 0.085, R = spec.r || 260;
            var x = spec.p[0] + Math.sin(a) * R, z = spec.p[2] + Math.cos(a) * R * 0.86, yaw = a + Math.PI / 2;
            var cyc = (t * 0.115 + i * 0.29) % 1, leap = i === 1 && Math.floor(t * 0.115 + i * 0.29) % 4 === 0;
            var y = SEA - 3.4 + Math.sin(cyc * Math.PI) * (leap ? 15 : 3.4), pitch = -Math.cos(cyc * Math.PI) * (leap ? 0.95 : 0.24);
            if (cyc > 0.97) continue;
            var f = child(frame([x, y, z], yaw, i === 3 ? 0.6 : 1.15), [0, 0, 0], pitch, 0, 0), k = '#16181e', w = '#f4f6f4';
            pen.part(f, 'box', [0, 0, 0], [4.4, 4.2, 8.0], k);
            pen.part(f, 'box', [0, -0.8, 5.0], [3.6, 3.2, 3.0], k);
            pen.part(f, 'box', [0, -1.0, 7.0], [2.4, 2.0, 1.6], k);
            pen.part(f, 'box', [0, -1.9, 1.6], [3.6, 0.9, 10.4], w);
            pen.part(f, 'box', [0, 0.1, -5.0], [3.0, 2.8, 3.0], k);
            pen.part(f, 'box', [0, 0.3, -7.4], [1.6, 1.6, 2.6], k);
            pen.part(f, 'box', [0, 0.6, -9.4], [6.0, 0.5, 1.8], k);
            pen.part(f, 'box', [0, 3.0, -0.4], [0.5, 2.2, 2.2], k);
            pen.part(f, 'box', [0, 4.6, -1.0], [0.4, 1.8, 1.2], k);
            for (var s = -1; s <= 1; s += 2) {
              pen.part(f, 'box', [s * 1.9, 0.1, 5.2], [0.3, 0.8, 1.8], w);
              pen.part(f, 'box', [s * 3.0, -1.4, 2.4], [2.6, 0.5, 1.8], k, { rz: -s * 0.4 });
              pen.part(f, 'box', [s * 2.0, 1.4, -2.0], [0.5, 1.2, 2.4], '#9aa0a6');
            }
            if (cyc > 0.34 && cyc < 0.62 && !leap) {
              for (var b = 0; b < 5; b++) {
                var u = clamp((cyc - 0.34) / 0.28 * 1.3 - b * 0.07, 0, 1);
                if (u > 0) pen.part(frame([x + Math.sin(yaw) * 4 + (hash(b) - 0.5) * u * 4, SEA + 2 + u * (7 + b), z + Math.cos(yaw) * 4], b, 1), 'box', [0, 0, 0], [1 + u * 2.4, 1.6 + u, 1 + u * 2.4], '#ffffff', { a: 0.6 * (1 - u) });
              }
            }
            if (y > SEA - 3) pen.part(frame([x, SEA + 0.1, z], yaw, 1), 'box', [0, 0, 0], [9, 0.2, 15], FOAM, { a: 0.5 });
          }
        }
      };
    });

    /* A very small, very brave fishing boat, going round the channel under
       her neck.  When the drums change it goes round it faster. */
    Rigs.register('serp_boat', function (spec) {
      var d = 0, last = null;
      return {
        radius: 70,
        draw: function (pen, t) {
          var M = global.Mannequin, hurry = COILS.stir ? 3.4 : 1;
          if (last === null) d = t * 2.2;
          else d += clamp(t - last, 0, 0.1) * 2.2 * hurry;
          last = t;
          var a = d / 26, p = [spec.p[0] + Math.sin(a) * spec.rx, 0, spec.p[2] + Math.cos(a) * spec.rz];
          var yaw = Math.atan2(Math.cos(a) * spec.rx, -Math.sin(a) * spec.rz), chop = COILS.stir ? 1.9 : 1;
          var f = child(frame([p[0], SEA + 0.15 + Math.sin(t * 1.5) * 0.18 * chop, p[2]], yaw, 1), [0, 0, 0], Math.sin(t * 1.3) * 0.05 * chop, 0, Math.sin(t * 1.0 + 1) * 0.07 * chop);
          if (!close(pen, p, 200) || buried(pen)) return;
          pen.part(f, 'box', [0, 0.1, 0], [2.6, 0.5, 6.4], '#8a5e38');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 1.4, 0.7, 0], [0.3, 1.1, 6.4], s > 0 ? '#e8485a' : '#e8485a');
            pen.part(f, 'box', [s * 1.42, 1.3, 0], [0.42, 0.2, 6.8], '#fff4d8');
            pen.part(f, 'box', [s * 0.7, 0.75, 3.7], [1.2, 1.2, 0.3], '#e8485a', { ry: s * 0.6 });
          }
          pen.part(f, 'box', [0, 0.95, 4.4], [0.4, 2.0, 0.4], '#8a5e38');
          pen.part(f, 'box', [0, 0.7, -3.2], [2.9, 1.1, 0.3], '#e8485a');
          pen.part(f, 'box', [0, 0.95, -0.6], [2.7, 0.2, 0.9], '#b08a58');
          pen.part(f, 'box', [0.7, 0.75, 2.0], [0.9, 0.8, 0.9], '#7a5232');
          pen.part(f, 'box', [0, 2.6, -3.1], [0.14, 3.4, 0.14], '#6a4a2e');
          pen.part(f, 'box', [0, 3.8, -4.1], [0.08, 1.0, 1.9], '#fff4d8', { ry: Math.sin(t * 5) * 0.2 });
          pen.part(f, 'box', [0, 3.8, -4.1], [0.1, 0.34, 1.0], '#e8485a', { ry: Math.sin(t * 5) * 0.2 });
          if (M) {
            var st = d * 1.5, pull = Math.sin(st), dip = Math.cos(st);
            var g = child(f, [0, 0.35, -0.6], 0, Math.PI, 0);
            person(pen, g, M.merge({ hat: folkHat('sou'), kit: [{ k: 'scarf', c: '#2c6cb4' }], t: t, sit: 'chair', seat: 0.7, lean: 0.12 - pull * 0.26,
              aimL: [0.6, 1.0, 1.5 + pull * 0.5], aimR: [-0.6, 1.0, 1.5 + pull * 0.5], turn: COILS.stir ? Math.sin(t * 5) * 0.7 : Math.sin(t * 0.5) * 0.4 }));
            for (var e = -1; e <= 1; e += 2) {
              pen.rod(point(f, [e * 0.5, 2.0, -1.9 - pull * 0.5]), point(f, [e * 5.0, 0.5 + Math.max(0, dip) * 1.1 - 0.7, -1.0 + pull * 1.9]), 0.16, '#d8b888', null, 'box');
              pen.part(f, 'box', [e * 5.1, 0.42 + Math.max(0, dip) * 1.1 - 0.7, -1.0 + pull * 1.95], [1.2, 0.5, 0.14], '#d8b888');
            }
          }
          for (var w = 1; w < 5; w++) pen.part(frame([p[0] - Math.sin(yaw) * (4 + w * 2.4), SEA + 0.05, p[2] - Math.cos(yaw) * (4 + w * 2.4)], yaw, 1), 'box', [0, 0, 0], [1.6 + w * 0.8, 0.07, 1.2], FOAM, { a: 0.6 - w * 0.12 });
        }
      };
    });

    /* Fish: shoals turning together over the windows in the sea bed, and one
       that jumps. */
    Rigs.register('serp_fish', function (spec) {
      var hues = [['#ffb84a', '#ff7a3a'], ['#7ad8ff', '#3a8ae8'], ['#ffe86a', '#f0a02a'], ['#ff9ac8', '#e85a9a']];
      return {
        radius: 40, blocks: true,
        draw: function (pen, t) {
          if (!close(pen, spec.p, 64)) return;
          var h = hues[(spec.seed || 0) % 4], a0 = t * 0.5 + (spec.seed || 0);
          for (var i = 0; i < 11; i++) {
            var a = a0 - hash(i) * 0.9, R = 5 + hash(i * 3) * 4, x = spec.p[0] + Math.sin(a) * R, z = spec.p[2] + Math.cos(a) * R * 0.8;
            var y = spec.p[1] + Math.sin(t * 0.9 + i) * 0.5 + (hash(i * 5) - 0.5) * 1.6, f = frame([x, y, z], a + Math.PI / 2 + Math.sin(t * 7 + i) * 0.16, 0.8 + hash(i * 7) * 0.5);
            pen.part(f, 'box', [0, 0, 0], [0.24, 0.6, 1.1], h[0]);
            pen.part(f, 'box', [0, 0, 0.62], [0.2, 0.4, 0.3], h[1]);
            pen.part(f, 'box', [0, 0, -0.75], [0.08, 0.7, 0.44], h[1], { ry: Math.sin(t * 9 + i) * 0.5 });
          }
          var every = 9 + (spec.seed || 0) % 5, u = ((t + (spec.seed || 0) * 2.7) % every) / 1.1;
          if (u < 1) {
            var g = child(frame([spec.p[0] + 3 - u * 7, SEA + Math.sin(u * Math.PI) * 3.6, spec.p[2] + 4], -Math.PI / 2, 1.6), [0, 0, 0], -Math.cos(u * Math.PI) * 1.0, 0, 0);
            pen.part(g, 'box', [0, 0, 0], [0.3, 0.7, 1.3], '#c8dce4', { m: 'metal' });
            pen.part(g, 'box', [0, 0, -0.9], [0.1, 0.9, 0.5], '#8ab0c0');
          }
        }
      };
    });

    /* Gulls wheeling round the lighthouse, and the two ravens on the keel of
       the hall, who have seen everything. */
    Rigs.register('serp_birds', function (spec, ctx) {
      var F = global.Fauna;
      if (!F || !F.Flock) return null;
      if (spec.of === 'ravens') return new F.Flock(spec, ctx, { kind: 'crow', n: 2, perches: [spec.p, spec.perch_p || spec.p], shy: 5, alt: 12, r: 16 });
      return new F.Flock(spec, ctx, { kind: 'gull', n: spec.n || 6, mode: 'soar', r: spec.r || 26, alt: 6 });
    });

    /* The weather: the storm has just gone over.  Shafts of sun stand on the
       sea and walk about; now and then the tail of a shower comes through,
       and the light in it. */
    Rigs.register('serp_sky', function (spec, ctx) {
      var shafts = [[-60, -40, 26, 0], [40, 30, 20, 1.7], [110, -120, 34, 3.1], [-130, 90, 30, 4.4], [0, -8, 22, 5.6], [70, 130, 28, 2.4]];
      return {
        radius: 2000,
        draw: function (pen, t) {
          if (buried(pen)) return;
          shafts.forEach(function (s, i) {
            var g = clamp(0.5 + 0.7 * Math.sin(t * 0.11 + s[3]), 0, 1);
            if (g < 0.04) return;
            var x = spec.p[0] + s[0] + Math.sin(t * 0.03 + i) * 18, z = spec.p[2] + s[1] + Math.cos(t * 0.027 + i * 2) * 14;
            // (they lean the way the sun does)
            pen.rod([x + 46, 116, z + 50], [x, SEA, z], s[2], '#fff2c0', { a: 0.05 * g, m: 'neon' }, 'box');
            pen.rod([x + 46, 116, z + 50], [x, SEA, z], s[2] * 0.5, '#fffbe8', { a: 0.055 * g, m: 'neon' }, 'box');
          });
          var wet = clamp(Math.sin(t * TAU / 96) * 1.6 - 0.9, 0, 1), e = pen.eye;
          if (wet > 0.02 && e) {
            for (var k = 0; k < 70; k++) {
              var cell = 34, x2 = e[0] + ((hash(k) * cell * 2 - e[0] + t * 5) % (cell * 2) + cell * 2) % (cell * 2) - cell, z2 = e[2] + ((hash(k * 3) * cell * 2 - e[2]) % (cell * 2) + cell * 2) % (cell * 2) - cell;
              var y2 = e[1] + 14 - ((t * 38 + hash(k * 7) * 30) % 30);
              if (y2 < SEA || (e[1] < -4 && Math.abs(e[1] - y2) < 30)) continue;
              pen.part(frame([x2, y2, z2], 0, 1), 'box', [0, 0, 0], [0.05, 1.5, 0.05], '#e8fff8', { a: 0.4 * wet, rz: 0.14 });
            }
          }
          // ... and a bow in it, out over the rest of her
          var bow = 0.07 + 0.2 * clamp(Math.sin(t * TAU / 96 - 0.5) * 1.5 - 0.3, 0, 1);
          if (!buried(pen)) {
            var hues = ['#ff5a5a', '#ffb03a', '#fff06a', '#5ae08a', '#5aa8ff', '#a86ae8'], Rb = 250, N2 = 18;
            for (var b = 0; b < 6; b++) {
              for (var q = 1; q < N2; q++) {
                var am = Math.PI * (q + 0.5) / (N2 + 1), rr = Rb - b * 5.4;
                pen.part(frame([spec.p[0] + 70, -44, spec.p[2] - 430], 0.1, 1), 'box', [Math.cos(am) * rr, Math.sin(am) * rr, 0], [5.4, rr * Math.PI / (N2 + 1) + 0.8, 0.5], hues[b], { a: bow, m: 'neon', rz: am });
              }
            }
          }
          void ctx;
        }
      };
    });
  }

  // ========================================================= the twist, here
  /* THE SERPENT STIRS, the Game View half.  The server says what she is about
     to do, when each hump starts and how she aims her sneeze; the curve a hump
     moves on is the same here as there, so what you see, what you stand on and
     what the rules think you stand on agree.  A hump on its way is a solid of
     this script's own making (the switchable ones are off until it is there):
     it carries you up, lets you down, and washes you out from under its arch. */
  var PBT = global.PBTwists = global.PBTwists || { kinds: {}, register: function (kind, def) { this.kinds[kind] = def; } };
  var GA = global.GameAudio;
  var BED_Y = -5.2, WASH = 11, GUST_WIDE = 0.56, GUST_REACH = 100, NOSE_R = 5.8;
  function clock() { return Rigs ? Rigs.clock() : Date.now() / 1000; }

  var H = { list: [], centre: [0, 0, 0], own: false, chartAt: 0, splash: 0, hold: false };
  function humpsOf(api) {
    var ex = api.ex() || {}, c = api.centre() || [0, 0, 0];
    H.centre = c;
    H.list = (ex.humps || []).map(function (h) {
      return { i: h.i, key: h.key, axis: h.axis, a: h.a, b: h.b, c: h.c, body: h.body, back: h.back, down: h.down, crown: h.crown, slices: h.slices,
               mid: h.axis === 'x' ? [c[0] + (h.a + h.b) / 2, 4, c[2] + h.c] : [c[0] + h.c, 4, c[2] + (h.a + h.b) / 2] };
    });
  }
  function along(h, p) { return h.axis === 'x' ? [p[0] - H.centre[0], p[2] - H.centre[2] - h.c] : [p[2] - H.centre[2], p[0] - H.centre[0] - h.c]; }
  /* Her back under a body at p and her underside over it, or null beside her. */
  function heightOf(h, p, drop) {
    var q = along(h, p), hu = h.axis === 'x' ? 1.2 : 0.9, hv = h.axis === 'x' ? 0.9 : 1.2, top = null, low = null;
    if (Math.abs(q[1]) >= h.body + hv) return null;
    var ledge = Math.abs(q[1]) < h.back + hv ? 0 : 1.5;
    for (var k = 0; k < h.slices.length; k++) {
      var s = h.slices[k];
      if (s[1] > q[0] - hu && s[0] < q[0] + hu) {
        top = top === null ? s[2] : Math.max(top, s[2]);
        low = low === null ? s[4] : Math.min(low, s[4]);
      }
    }
    return top === null ? null : { top: top - ledge - drop, low: low - drop, v: q[1] };
  }
  function movingList() { return H.list.filter(function (h) { return COILS.moving[h.i]; }); }

  /* The solids of this frame: whatever the server has on, and every hump on
     its way where it is right now. */
  function solids(api, t) {
    var ph = api.physics();
    if (!ph || !ph.setDynamic) return;
    var mv = movingList();
    if (!mv.length) {
      if (H.own && api.arena.syncDynamic) { api.arena.syncDynamic(); H.own = false; }
      return;
    }
    H.own = true;
    var boxes = [], dyn = api.arena.dynamic || {}, on = api.arena.dynOn || {};
    Object.keys(dyn).forEach(function (key) { if (on[key]) boxes.push.apply(boxes, dyn[key].boxes || []); });
    mv.forEach(function (h) {
      var drop = h.down * sunk(h.i, t), cx = H.centre[0], cz = H.centre[2];
      h.slices.forEach(function (s) {
        var top = s[2] - drop;
        if (top <= BED_Y + 0.05) return;
        var y0 = Math.max(BED_Y - 0.4, s[4] - drop);
        [[h.body, y0, top - 1.5], [h.back, Math.max(y0, top - 1.5), top]].forEach(function (b) {
          if (b[2] - b[1] < 0.05) return;
          boxes.push(h.axis === 'x' ? [[cx + s[0], b[1], cz + h.c - b[0]], [cx + s[1], b[2], cz + h.c + b[0]]] :
                                      [[cx + h.c - b[0], b[1], cz + s[0]], [cx + h.c + b[0], b[2], cz + s[1]]]);
        });
      });
    });
    ph.setDynamic(boxes);
  }

  // ------------------------------------------------------------ the sea chart
  /* Top right: the islets, and how she lies among them at the moment. */
  var chart = null;
  function chartNode() {
    if (chart || !global.document || !global.document.body) return chart;
    chart = global.document.createElement('canvas');
    chart.width = 300; chart.height = 236;
    chart.style.cssText = 'position:fixed;right:12px;top:262px;width:150px;height:118px;pointer-events:none;z-index:5;opacity:0;' +
      'transition:opacity .25s;border-radius:6px;border:1px solid rgba(255,230,170,.55);box-shadow:0 2px 10px rgba(0,0,0,.4)';
    (global.document.getElementById('game-root') || global.document.body).appendChild(chart);
    global.setInterval(function () { if (chart && clock() - H.chartAt > 0.6) chart.style.opacity = '0'; }, 400);
    return chart;
  }
  var ISLES = [[98, 0, 14, 30], [-98, 0, 14, 30], [80, -85, 23, 22], [-80, -85, 23, 22], [80, 85, 23, 22], [-80, 85, 23, 22], [0, -104, 26, 22], [0, 104, 26, 22], [0, 0, 36, 26]];
  function drawChart(api, t) {
    var node = chartNode();
    if (!node || !node.getContext) return;
    H.chartAt = t;
    node.style.opacity = '0.94';
    if (H.drawn && t - H.drawn < 0.09) return;
    H.drawn = t;
    var c = node.getContext('2d'), S = 1.06, ox = 150, oy = 124;
    var X = function (x) { return ox + x * S; }, Z = function (z) { return oy + z * S * 0.86; };
    c.fillStyle = '#123f43'; c.fillRect(0, 0, 300, 236);
    c.fillStyle = 'rgba(255,236,180,0.10)'; for (var g = 0; g < 7; g++) c.fillRect(0, g * 36, 300, 1);
    ISLES.forEach(function (e) {
      c.fillStyle = '#e9d6a0'; c.beginPath(); c.ellipse(X(e[0]), Z(e[1]), (e[2] + 3) * S, (e[3] + 3) * S * 0.86, 0, 0, TAU); c.fill();
      c.fillStyle = '#6fae52'; c.beginPath(); c.ellipse(X(e[0]), Z(e[1]), e[2] * S, e[3] * S * 0.86, 0, 0, TAU); c.fill();
    });
    // the neck, the bones
    c.lineCap = 'round';
    c.strokeStyle = '#25b6a4'; c.lineWidth = 9; c.beginPath(); c.moveTo(X(0), Z(-92)); c.lineTo(X(0), Z(-10)); c.stroke();
    c.strokeStyle = '#f2ead0'; c.lineWidth = 5; c.beginPath(); c.moveTo(X(0), Z(24)); c.lineTo(X(0), Z(98)); c.stroke();
    c.fillStyle = '#2bd0b8'; c.beginPath(); c.ellipse(X(0), Z(-6), 13, 16, 0, 0, TAU); c.fill();
    c.fillStyle = '#ffd24a'; c.fillRect(X(-8), Z(-10), 5, 4); c.fillRect(X(4), Z(-10), 5, 4);
    var blink = Math.sin(t * 9) > 0, plan = COILS.plan || { up: [], down: [] };
    H.list.forEach(function (h) {
      var p0 = h.axis === 'x' ? [X(h.a), Z(h.c)] : [X(h.c), Z(h.a)], p1 = h.axis === 'x' ? [X(h.b), Z(h.c)] : [X(h.c), Z(h.b)];
      var m = COILS.moving[h.i], up = isUp(h.i), soon = plan.down.indexOf(h.i) >= 0 && up ? -1 : (plan.up.indexOf(h.i) >= 0 && !up ? 1 : 0);
      if (m) soon = m.up ? 1 : -1;
      c.setLineDash(up || m ? [] : [2, 9]);
      c.lineWidth = up || m ? 11 : 4;
      c.strokeStyle = soon && blink ? (soon > 0 ? '#7affa0' : '#ff5a3a') : (up && !(m && !m.up) ? '#25b6a4' : 'rgba(150,220,210,0.55)');
      c.beginPath(); c.moveTo(p0[0], p0[1]); c.lineTo(p1[0], p1[1]); c.stroke();
      c.setLineDash([]);
      if (up && !soon) { c.strokeStyle = '#f7944a'; c.lineWidth = 2; c.beginPath(); c.moveTo(p0[0], p0[1]); c.lineTo(p1[0], p1[1]); c.stroke(); }
    });
    var me = api.myPos(), mx = X(me[0] - H.centre[0]), mz = Z(me[2] - H.centre[2]), yaw = api.client.local.yaw || 0;
    c.save(); c.translate(mx, mz); c.rotate(Math.atan2(Math.sin(yaw), -Math.cos(yaw)));
    c.fillStyle = '#ffffff'; c.strokeStyle = '#10201e'; c.lineWidth = 2;
    c.beginPath(); c.moveTo(0, -9); c.lineTo(6, 7); c.lineTo(0, 4); c.lineTo(-6, 7); c.closePath(); c.fill(); c.stroke();
    c.restore();
  }

  // ----------------------------------------------------------- spray and foam
  function spray(api, p, n, power, wide) {
    var parts = api.particles();
    if (!parts) return;
    for (var i = 0; i < n; i++) {
      var a = Math.random() * TAU, s = power * (0.3 + Math.random() * 0.7);
      parts.spawn({ p: [p[0] + (Math.random() - 0.5) * wide, p[1], p[2] + (Math.random() - 0.5) * wide], v: [Math.cos(a) * s * 0.5, s, Math.sin(a) * s * 0.5],
        life: 1.2, size: 0.9 + Math.random() * 0.8, grow: 0.5, gravity: -30, spin: 1, blend: 'normal', shape: i % 3 ? 'spark' : 'smoke', colors: ['#ffffff', '#dffaf2', '#a8e8dc'] });
    }
  }

  PBT.register('coils', {
    text: { warn: 'THE SERPENT STIRS!', warnSub: 'The drums have changed -- red humps go down, green water is where she comes up',
            on: 'SHE\'S MOVING!', onSub: 'Ride one up out of the sea, or swim for it -- and mind her nose',
            off: 'She settles down again, all in different places', colour: '#3fe0b4', chip: 'THE SERPENT' },
    startShake: true,
    map: function (api) { coilsReset(); humpsOf(api); COILS.moved = clock(); H.own = false; },
    reset: function (api) { coilsReset(); humpsOf(api); COILS.moved = clock(); if (H.hold) { api.arena.setHold(null); H.hold = false; } },
    message: function (msg, api) {
      if (msg.k !== 'tw_coils') return;
      var t = clock(), me = api.client.myId, h, mine = msg.who === me;
      var find = function (i) { return H.list.filter(function (q) { return q.i === i; })[0]; };
      if (!H.list.length) humpsOf(api);
      if (msg.s === 'plan') {
        COILS.plan = { up: msg.up || [], down: msg.down || [] }; COILS.stir = 1; COILS.warnAt = t;
        api.client.audio.play('pb_serpent_groan', { volume: 0.8 });
      } else if (msg.s === 'stir') {
        COILS.stir = 2; COILS.moved = t;
      } else if (msg.s === 'move') {
        COILS.moving[msg.i] = { t0: t, T: msg.t || 4.2, up: !!msg.up };
        COILS.moved = t;
        h = find(msg.i);
        if (h) {
          api.playAt('pb_serpent_rumble', h.mid, 1);
          var got = heightOf(h, api.myPos(), msg.up ? h.down : 0);
          if (got && api.inPlay()) {
            if (msg.up) api.banner('SHE\'S COMING UP UNDER YOU!', 'Hold on -- you are on her back', 'good', 2200);
            else if (api.myPos()[1] > 1) api.banner('THIS ONE IS GOING DOWN!', 'Run for the shore -- or go down with her', 'bad', 2200);
          }
        }
      } else if (msg.s === 'still') {
        COILS.stir = 0; COILS.plan = null; COILS.moved = t;
      } else if (msg.s === 'ride') {
        if (mine) { api.banner('YOU RODE THE SERPENT!', 'Up out of the sea on her back -- and look what she brought up', 'good', 2600); api.client.audio.play('pb_serpent_ride', { volume: 0.9 }); }
      } else if (msg.s === 'dunk') {
        if (mine) api.toast('She let you down into the sea');
      } else if (msg.s === 'swell') {
        if (mine) { api.toast('The swell of her throws you aside'); api.shake(0.4, 0.5); }
      } else if (msg.s === 'ah') {
        COILS.sneeze = { t0: t, at: t + (msg.t || 1.9), aim: msg.a || 0 };
        api.client.audio.play('pb_serpent_inhale', { volume: 0.9 });
        if (msg.by === me) api.banner('AH... AH...', 'You have done it now -- hang on to something', 'good', 1900);
        else api.banner('SHE IS GOING TO SNEEZE!', 'Get a rock between you and her nose', 'bad', 1900);
      } else if (msg.s === 'choo') {
        COILS.sneeze = { t0: t - 1.9, at: t, aim: msg.a || 0 };
        api.client.audio.play('pb_serpent_sneeze', { volume: 1 });
        var mp = api.myPos(), d = Math.hypot(mp[0] - msg.p[0], mp[2] - msg.p[2]);
        api.shake(clamp(1.1 - d / 150, 0.15, 1), 0.9);
        spray(api, [msg.p[0], msg.p[1] + 1, msg.p[2] + 2], 30, 16, 6);
      } else if (msg.s === 'flung') {
        if (mine) { api.banner('ACHOO!', 'Off her nose and over the sea', 'good', 2000); api.flash('rgba(220,255,240,0.5)', 260); }
      } else if (msg.s === 'blown') {
        if (mine) { api.banner('BLESS YOU!', 'Blown clean off your feet', 'bad', 1700); api.shake(0.9, 0.6); }
      } else if (msg.s === 'bless') {
        if (mine) api.toast('Bless you! Her gold is all over the southern islets', 'good');
      } else if (msg.s === 'state') {
        H.list.forEach(function (q) { COILS.up[q.i] = (msg.up || []).indexOf(q.i) >= 0; });
        (msg.mv || []).forEach(function (q) { COILS.moving[q[0]] = { t0: t - q[2], T: msg.t || 4.2, up: !!q[1] }; });
        COILS.plan = msg.plan || null; COILS.stir = msg.on ? 2 : (msg.plan ? 1 : 0); COILS.warnAt = t;
      }
    },
    draw: function (r, dt, time, api) {
      var t = clock(), tw = (api.ax() || {}).tw || {}, on = api.arena.dynOn || {}, me = api.myPos(), parts = api.particles();
      // a hump that has got there is the map's again
      H.list.forEach(function (h) {
        var m = COILS.moving[h.i];
        if (!m || t < m.t0 + m.T) return;
        if (!(m.up ? on[h.key] : on[h.key + '_low']) && t < m.t0 + m.T + 1.2) return;
        COILS.up[h.i] = m.up;
        delete COILS.moving[h.i];
      });
      solids(api, t);
      // (a snapshot says how they all lie: nothing missed can leave one wrong)
      if (tw.u !== undefined && !COILS.stir) {
        H.list.forEach(function (h) { if (!COILS.moving[h.i]) COILS.up[h.i] = !!(tw.u >> h.i & 1); });
      }
      COILS.look = tw.lk ? api.playerPos(tw.lk) : null;
      COILS.tickle = tw.tk ? tw.tk[1] : 0;
      if (COILS.sneeze && t > COILS.sneeze.at + 1.8) COILS.sneeze = null;
      // ---- spray where she breaks the surface, and the ground shaking by her
      var rumble = 0;
      movingList().forEach(function (h) {
        var m = COILS.moving[h.i], k = (t - m.t0) / m.T, d = Math.hypot(me[0] - h.mid[0], me[2] - h.mid[2]);
        if (d < 60) rumble = Math.max(rumble, (1 - d / 60) * Math.sin(clamp(k, 0, 1) * Math.PI));
        if (!parts || d > 170 || Math.random() > dt * 34) return;
        var u = h.a + Math.random() * (h.b - h.a), v = h.c + (Math.random() < 0.5 ? -1 : 1) * (h.body + 1);
        var p = h.axis === 'x' ? [H.centre[0] + u, -0.8, H.centre[2] + v] : [H.centre[0] + v, -0.8, H.centre[2] + u];
        spray(api, p, 5, 9 + 9 * Math.sin(clamp(k, 0, 1) * Math.PI), 3);
      });
      if (rumble > 0.1) api.shake(0.3 * rumble, 0.12);
      if (COILS.stir === 1 && COILS.plan && t > H.splash) {
        H.splash = t + 0.16;
        COILS.plan.down.forEach(function (i) {
          // water dripping off the ones that shake
          var h = H.list.filter(function (q) { return q.i === i; })[0];
          if (!h || !parts) return;
          var s = h.slices[Math.floor(Math.random() * h.slices.length)], v = h.c + (Math.random() < 0.5 ? -1 : 1) * h.body, u = (s[0] + s[1]) / 2;
          parts.spawn({ p: h.axis === 'x' ? [H.centre[0] + u, s[2] - 1.6, H.centre[2] + v] : [H.centre[0] + v, s[2] - 1.6, H.centre[2] + u], v: [0, -1, 0], life: 0.9, size: 0.5, grow: -0.1, gravity: -24, spin: 0,
            blend: 'normal', shape: 'spark', colors: ['#d8fff4', '#8ae8d8'] });
        });
      }
      // ---- which way the sneeze is coming
      var sn = COILS.sneeze;
      if (sn && t < sn.at) {
        var nose = api.ex().nose || [0, 19, 9.6], ox = H.centre[0] + nose[0], oz = H.centre[2] + nose[2], w = 1 - (sn.at - t) / 1.9, pulse = 0.5 + 0.5 * Math.sin(t * 20);
        for (var q = -4; q <= 4; q++) {
          var a = sn.aim + q / 4 * GUST_WIDE;
          for (var s2 = 0; s2 < 5; s2++) {
            var d2 = 10 + s2 * 16 + ((t * 26) % 16);
            if (d2 > GUST_REACH) continue;
            api.put(r, 'box', ox + Math.sin(a) * d2, 15.4 - s2 * 2.2, oz + Math.cos(a) * d2, 0.1, a, 0, 0.3 + w * 0.5, 0.2, 7, Math.abs(q) === 4 ? '#ffb04a' : '#eafff6', (0.25 + 0.35 * pulse) * w + 0.12, 2, 0.8);
          }
        }
      }
      // ---- the feather's label, and how the tickling goes
      var noseMark = (api.arena.markers && api.arena.markers.points && api.arena.markers.points.tickle || [])[0];
      if (noseMark && !sn && !tw.it && r.queueTag && api.inPlay()) {
        var far = Math.hypot(me[0] - noseMark.p[0], me[2] - noseMark.p[2]);
        if (far < 75) r.queueTag('pb_feather', 'THE FEATHER', '#ffd86a', 'hold E to tickle her nose', [noseMark.p[0], noseMark.p[1] + 13.4, noseMark.p[2] + 1.4], far > 30 ? 1.2 : 0.9);
      }
      var mineTk = tw.tk && tw.tk[0] === api.client.myId;
      if (mineTk) { api.arena.setHold(tw.tk[1], 'TICKLING HER NOSE'); H.hold = true; }
      else if (H.hold) { api.arena.setHold(null); H.hold = false; }
      if (api.arena.phase === 'active') drawChart(api, t);
    },
    moveScale: function (api) {
      // (just before the body is moved: what it stands on, where it is now)
      solids(api, clock());
      return 1;
    },
    afterStep: function (local, result, dt, api) {
      var t = clock(), mv = movingList();
      for (var k = 0; k < mv.length; k++) {
        var h = mv[k], m = COILS.moving[h.i], drop = h.down * sunk(h.i, t), got = heightOf(h, local.pos, drop);
        if (!got) continue;
        var y = local.pos[1], off = got.top - y;
        if (off > 0.001 && off < 2.6 && (m.up || local.vel[1] <= 0.1)) {
          // coming up through your feet: you come up with it
          local.pos[1] = got.top + 0.001; if (local.vel[1] < 0) local.vel[1] = 0;
          result.grounded = true; result.landed = false;
        } else if (!m.up && off <= 0 && off > -1.3 && local.vel[1] <= 0.1) {
          // going down under them: you go down with it
          local.pos[1] = got.top; local.vel[1] = 0; result.grounded = true; result.landed = false;
        } else if (off >= 2.6 && got.low > BED_Y + 0.1 && y < got.low && y + 5.4 > got.low - 3.4 && !m.up) {
          // under the arch as it comes down: washed out sideways
          var side = got.v >= 0 ? 1 : -1, ph = api.physics(), vel = h.axis === 'x' ? [0, 0, side * WASH] : [side * WASH, 0, 0];
          if (ph && ph.moveOnce) ph.moveOnce({ pos: local.pos, vel: vel, size: local.size }, dt);
          if (y + 5.4 > got.low - 0.1) { local.pos[1] = got.top + 0.01; local.vel[1] = 0; result.grounded = true; }
        } else if (off >= 2.6 && y + 5.4 > got.low && y > got.low - 0.1) {
          local.pos[1] = got.top + 0.01; local.vel[1] = 0; result.grounded = true;
        }
      }
    },
    use: function (api) {
      var mark = (api.arena.markers && api.arena.markers.points && api.arena.markers.points.tickle || [])[0], me = api.myPos();
      return !!(mark && !api.carrying() && Math.hypot(me[0] - mark.p[0], me[2] - mark.p[2]) < NOSE_R && Math.abs(me[1] - mark.p[1]) < 3);
    },
    prompt: function (api) {
      var me = api.myPos(), tw = (api.ax() || {}).tw || {}, t = clock(), plan = COILS.plan, out = '';
      H.list.forEach(function (h) {
        var q = along(h, me), over = q[0] > h.a - 1 && q[0] < h.b + 1 && Math.abs(q[1]) < h.body + 1;
        if (!over) return;
        var m = COILS.moving[h.i];
        if (m) out = m.up ? 'HOLD ON -- she is coming up under you' : (me[1] > 1 ? 'SHE IS GOING DOWN -- make for the shore' : 'GET OUT FROM UNDER HER');
        else if (plan && COILS.stir === 1) {
          if (plan.down.indexOf(h.i) >= 0 && isUp(h.i)) out = me[1] > 1 ? 'THIS HUMP IS GOING UNDER -- get off it!' : 'THIS HUMP IS COMING DOWN -- get out from under!';
          else if (plan.up.indexOf(h.i) >= 0 && !isUp(h.i)) out = 'SHE COMES UP HERE -- stay, and ride her out of the sea!';
        }
      });
      if (out) return out;
      var sn = COILS.sneeze;
      if (sn && t < sn.at) return 'SHE IS GOING TO SNEEZE -- get a rock between you and her nose!';
      if (this.use(api)) {
        if (tw.tk && tw.tk[0] === api.client.myId) return 'Tickling... keep holding E';
        return tw.it ? 'She has only just sneezed -- she will itch again in ' + Math.ceil(tw.it) + 's' : 'Hold E to tickle her nose with the feather';
      }
      return '';
    }
  });

  // ================================================================ sounds
  if (GA && GA.register) {
    GA.register('pb_twist_coils', function (vol) {
      // the long horn of the hall, and something very large waking up under it
      [[0, 110, 1.5], [420, 146, 1.4], [900, 165, 2.0]].forEach(function (n) {
        this.later(n[0], function () {
          this.tone({ type: 'sawtooth', freq: n[1], freqEnd: n[1] * 1.01, dur: n[2], gain: 0.075 * vol });
          this.tone({ type: 'sawtooth', freq: n[1] * 1.503, freqEnd: n[1] * 1.5, dur: n[2], gain: 0.035 * vol });
        });
      }, this);
      this.noise({ filter: 'lowpass', freq: 140, freqEnd: 420, dur: 3.2, gain: 0.5 * vol });
    });
    GA.register('pb_serpent_groan', function (vol) {
      this.tone({ type: 'sawtooth', freq: 64, freqEnd: 40, dur: 2.6, gain: 0.13 * vol });
      this.tone({ type: 'sine', freq: 92, freqEnd: 55, dur: 2.8, gain: 0.26 * vol });
      this.noise({ filter: 'bandpass', freq: 240, freqEnd: 110, dur: 2.4, gain: 0.3 * vol });
    });
    GA.register('pb_serpent_drum', function (vol) {
      this.tone({ type: 'sine', freq: 88, freqEnd: 42, dur: 0.34, gain: 0.55 * vol });
      this.noise({ filter: 'lowpass', freq: 420, freqEnd: 90, dur: 0.16, gain: 0.34 * vol });
    });
    GA.register('pb_serpent_breath', function (vol) {
      this.noise({ filter: 'bandpass', freq: 260, freqEnd: 520, dur: 2.4, gain: 0.16 * vol });
      this.later(2500, function () { this.noise({ filter: 'bandpass', freq: 460, freqEnd: 170, dur: 3.0, gain: 0.2 * vol }); });
    });
    GA.register('pb_serpent_rumble', function (vol) {
      this.noise({ filter: 'lowpass', freq: 130, freqEnd: 300, dur: 4.2, gain: 0.6 * vol });
      this.tone({ type: 'triangle', freq: 46, freqEnd: 62, dur: 4.0, gain: 0.2 * vol });
      this.later(700, function () { this.noise({ filter: 'highpass', freq: 900, freqEnd: 2600, dur: 2.8, gain: 0.16 * vol }); });
    });
    GA.register('pb_serpent_ride', function (vol) {
      [[0, 392], [110, 523], [220, 659], [330, 784], [480, 1046]].forEach(function (n) {
        this.later(n[0], function () { this.tone({ type: 'triangle', freq: n[1], freqEnd: n[1], dur: 0.26, gain: 0.13 * vol }); });
      }, this);
    });
    GA.register('pb_serpent_slap', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1500, freqEnd: 180, dur: 0.7, gain: 0.5 * vol });
      this.tone({ type: 'sine', freq: 120, freqEnd: 48, dur: 0.24, gain: 0.26 * vol });
    });
    GA.register('pb_serpent_inhale', function (vol) {
      this.noise({ filter: 'bandpass', freq: 300, freqEnd: 1700, dur: 0.8, gain: 0.34 * vol });
      this.later(900, function () { this.noise({ filter: 'bandpass', freq: 420, freqEnd: 2500, dur: 0.95, gain: 0.5 * vol }); });
    });
    GA.register('pb_serpent_sneeze', function (vol) {
      this.noise({ filter: 'lowpass', freq: 5200, freqEnd: 260, dur: 1.5, gain: 0.95 * vol });
      this.tone({ type: 'sawtooth', freq: 320, freqEnd: 62, dur: 0.7, gain: 0.2 * vol });
      this.later(260, function () { this.noise({ filter: 'bandpass', freq: 900, freqEnd: 200, dur: 2.0, gain: 0.4 * vol }); });
    });
    GA.register('pb_serpent_squeak', function (vol) {
      this.tone({ type: 'triangle', freq: 900, freqEnd: 1500, dur: 0.12, gain: 0.14 * vol });
      this.later(150, function () { this.tone({ type: 'triangle', freq: 1300, freqEnd: 820, dur: 0.2, gain: 0.12 * vol }); });
    });
    GA.register('pb_serpent_bark', function (vol) {
      [0, 240].forEach(function (ms) {
        this.later(ms, function () { this.tone({ type: 'sawtooth', freq: 300, freqEnd: 170, dur: 0.16, gain: 0.1 * vol }); this.noise({ filter: 'bandpass', freq: 700, freqEnd: 400, dur: 0.14, gain: 0.16 * vol }); });
      }, this);
    });
    GA.register('pb_serpent_fire', function (vol) {
      for (var i = 0; i < 6; i++) this.later(i * 380 + Math.random() * 200, function () { this.noise({ filter: 'highpass', freq: 1800, dur: 0.04, gain: 0.14 * vol }); });
      this.noise({ filter: 'lowpass', freq: 260, dur: 2.5, gain: 0.12 * vol });
    });
    GA.register('pb_serpent_lyre', function (vol) {
      // the skald's tune: an old mode, plucked
      [[0, 294], [300, 349], [600, 440], [900, 392], [1350, 349], [1650, 330], [1950, 294], [2550, 262], [2850, 294], [3300, 349], [3600, 294]].forEach(function (n) {
        this.later(n[0], function () { this.tone({ type: 'triangle', freq: n[1], freqEnd: n[1] * 0.998, dur: 0.6, gain: 0.1 * vol }); this.tone({ type: 'sine', freq: n[1] * 2, freqEnd: n[1] * 2, dur: 0.3, gain: 0.03 * vol }); });
      }, this);
    });
  }

  // ==== arrival and picture ====
  /* (Short and plain: hump after hump goes by, and then an eye.) */
  var Intro = global.AreaIntro;
  if (Intro && Intro.register) {
    var I = Intro.kit || {}, VW = I.W || 1600, VH = I.H || 900, PB = global.PBIntro || {};
    Intro.register('pb_serpent', {
      name: 'Serpent\'s Coil',
      tagline: 'The bridges are her back. She is asleep. Mostly.',
      accent: '#3fe0b4',
      cues: [[0.3, 'pb_serpent_breath', 0.8], [1.2, 'pb_serpent_rumble', 0.8], [3.4, 'pb_serpent_groan', 0.9]],
      draw: function (ctx, t) {
        var sky = ctx.createLinearGradient(0, 0, 0, 560);
        sky.addColorStop(0, '#1b7f9e'); sky.addColorStop(1, '#ffeebc');
        ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
        for (var k = 0; k < 9; k++) {
          var x = k * 330 - t * 420 + 900, r = 150;
          ctx.fillStyle = '#f0623e';
          for (var f = -2; f <= 2; f++) { ctx.beginPath(); ctx.moveTo(x + f * 58 - 24, 520 - Math.sqrt(r * r - f * f * 3000) + 8); ctx.lineTo(x + f * 58, 470 - Math.sqrt(r * r - f * f * 3000)); ctx.lineTo(x + f * 58 + 24, 520 - Math.sqrt(r * r - f * f * 3000) + 8); ctx.fill(); }
          ctx.strokeStyle = '#1cb3a9'; ctx.lineWidth = 70; ctx.beginPath(); ctx.arc(x, 540, r - 30, Math.PI, 0); ctx.stroke();
          ctx.strokeStyle = '#e9bd4e'; ctx.lineWidth = 16; ctx.beginPath(); ctx.arc(x, 540, r - 72, Math.PI, 0); ctx.stroke();
        }
        ctx.fillStyle = '#1f8a78'; ctx.fillRect(0, 540, VW, VH - 540);
        ctx.fillStyle = 'rgba(244,251,246,0.7)';
        for (var w = 0; w < 14; w++) ctx.fillRect((w * 173 + t * 60) % (VW + 200) - 100, 560 + (w % 7) * 44, 120, 5);
        if (t > 3.2) {
          var e = clamp((t - 3.2) / 0.7, 0, 1), open = smooth(e) * 190;
          ctx.fillStyle = '#148a60'; ctx.fillRect(0, 0, VW, VH * smooth(e * 1.6));
          ctx.fillStyle = '#ffd84a'; ctx.beginPath(); ctx.ellipse(VW / 2, 470, 330, Math.max(1, open), 0, 0, TAU); ctx.fill();
          ctx.fillStyle = '#0a1410'; ctx.beginPath(); ctx.ellipse(VW / 2, 470, 42, Math.max(1, open * 0.92), 0, 0, TAU); ctx.fill();
        }
      },
      title: function (ctx, t, d, run) {
        if (t < 3.9) return;
        ctx.globalAlpha = run && run.alpha !== undefined ? run.alpha : 1;
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        if (PB.titleText) PB.titleText(ctx, 'SERPENT\'S COIL', VW / 2, 170, 1100, 110, '#fff4c8', '#0c3f3c', 10);
        else { ctx.font = 'bold 110px sans-serif'; ctx.fillStyle = '#fff4c8'; ctx.fillText('SERPENT\'S COIL', VW / 2, 170); }
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pb_serpent', {
      sky: { top: '#1b7f9e', horizon: '#ffeebc', sun: [0.46, 0.6, 0.5], clouds: 0.5, tint: '#fff0c0' },
      camera: [[-26, 15, 36], [2, 7, -8], 50],
      build: function (parts, k) {
        k.box([0, -3, -60], [900, 0.4, 800], '#27705f');
        k.box([0, -1, -60], [900, 0.3, 800], '#21907a', { m: 'glass', a: 0.6 });
        [[-26, -18, 9], [0, -4, 12], [30, -24, 10]].forEach(function (h) {
          for (var i = 0; i < 11; i++) {
            var u = ((i + 0.5) / 11 - 0.5) * 2, top = h[2] * Math.sqrt(1 - u * u * 0.98), low = (h[2] - 5) * Math.sqrt(Math.max(0, 1 - u * u * 2));
            k.box([h[0] + u * 12, (top + low) / 2 - 1, h[1]], [2.3, top - low + 1, 7], i % 2 ? '#1a9b66' : '#148a60');
            k.box([h[0] + u * 12, top + 0.1, h[1]], [2.3, 1, 5.6], i % 2 ? '#27c4b6' : '#1cb3a9');
            if (i % 2) k.box([h[0] + u * 12, top + 1.4, h[1]], [1.6, 2.2, 0.8], '#f0623e');
          }
        });
        k.box([-15, -0.4, -12], [12, 5, 16], '#58b347'); k.box([15, -0.4, -14], [12, 5, 16], '#58b347');
        k.player(0, -4, 0.3, { y: 12.4, anim: 'idle', time: 0.4, face: 'face_grin' });
      }
    });
  }
})(window);
