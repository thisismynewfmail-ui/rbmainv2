/* Plunder Bay -- The Unfinished Map (app/game/maps/events/plunder_bay/
   inkwell.py; the quill's rules are app/game/worlds/area_rules/plunder_bay/
   inkwell.py).

   Everything here that is drawn rather than built moves the way a drawing
   does: its lines are gone over again eight times a second and never land
   in quite the same place twice.

     iw_giant       the cartographer, colossal, bent over the sheet from the
                    south, and the quill in their hand: writing in the
                    margin, dipping, thinking -- and, when the twist comes
                    round, drawing on the island you are standing on
     iw_cat         the cat asleep on the books -- until the quill moves
     iw_candle      the candle's flame, a moth going round it
     iw_steam       steam off the coffee
     iw_clouds      clouds hatched in with a pen, drifting over the desk
     iw_winds       the wind faces in the corners, puffing across the sheet
     iw_waves       inked waves, rows of them, going by
     iw_gulls       gulls folded out of paper
     iw_dragon      what lives where it says HERE BE DRAGONS
     iw_dividers    a pair of brass dividers walking along the top of the map,
                    measuring it
     iw_eraser      a rubber rubbing an islet out beyond the border (somebody
                    draws it in again)
     iw_voyage      a ship only in outline, sailing the red dotted line to its X
     iw_needle      the compass rose's needle: it points at the nearest X
     iw_eyes        what lives in the ink, as far as anybody has seen of it
     iw_mill        the sails of the mills in the square
     iw_fountain    the water in the middle of it
     iw_motes       dust in the candlelight, all round you
     iw_crumbs      a crumb of somebody's lunch coming down like a boulder
     iw_doodles     what has been doodled on the walls of the Blank Spaces: a
                    duel, a horse, a ship, a fish that swims from room to room
     iw_chalk       chalk pirates on the black walls of the gallery
     iw_inkfall     the crater draining into the gallery's pool
     iw_drips       ink running down the blot, and off it into the folds
     iw_press       the press in the hill, printing this map
     iw_table       the Surveyor's model of the island, a pin for everybody on it
     iw_survey      the surveyor at the theodolite, the one holding the staff
     iw_painters    two who are supposed to be painting the rest of it
     iw_embers      the burnt corner, still alight; iw_moth, who eats the other
     iw_sugar       the lumps in the lagoon, fizzing */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, PI = Math.PI;
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function mod(a, n) { return ((a % n) + n) % n; }
  function wrap(a) { while (a > PI) a -= TAU; while (a < -PI) a += TAU; return a; }
  function v3(a, b, k) { return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; }
  function len3(v) { return Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]); }
  function unit(v) { var n = len3(v) || 1; return [v[0] / n, v[1] / n, v[2] / n]; }
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function along(a, d, k) { return [a[0] + d[0] * k, a[1] + d[1] * k, a[2] + d[2] * k]; }

  var INK = '#1d1712', PAPER = '#faf5e8', RED = '#c8382c', GOLD = '#e0b040', PENCIL = '#8d8c90';
  var CORAL = '#ef7d62', TEAL = '#35a79c', LEAF = '#4fa85a', BLUE = '#1f4a7c';
  var PAINTS = [CORAL, TEAL, '#f6cc3a', '#8c6cbc', LEAF, '#3a7bd0'];

  // ============================================================ the painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    var stroke = function (c, pts, w, colour) {
      c.strokeStyle = colour || INK; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round';
      c.beginPath(); c.moveTo(pts[0], pts[1]);
      for (var i = 2; i < pts.length; i += 2) c.lineTo(pts[i], pts[i + 1]);
      c.stroke();
    };
    /* The shading of a cliff: strokes let down from its rim, close together,
       some long and some short, thinning as they go. */
    var hachure = function (seed, tone) {
      return function (c) {
        for (var i = 0; i < 27; i++) {
          var x = 2 + i * 4.7 + (hash(seed * 31 + i) - 0.5) * 2.4;
          var n = 26 + Math.pow(hash(seed * 7 + i * 1.7), 1.6) * 100;
          if (i % 5 === 2) n = 100 + hash(seed + i) * 26;
          c.fillStyle = 'rgba(' + (tone || '40,28,18') + ',' + (0.5 + hash(i + seed) * 0.3) + ')';
          c.beginPath(); c.moveTo(x - 1.25, 0); c.lineTo(x + 1.25, 0); c.lineTo(x + (hash(i * 3 + seed) - 0.5) * 3, n); c.closePath(); c.fill();
        }
      };
    };
    paint('iw_hach0', hachure(1)); paint('iw_hach1', hachure(2)); paint('iw_hach2', hachure(3));
    // (in sepia, for the half of the island that has been coloured in)
    paint('iw_hach3', hachure(4, '92,52,24')); paint('iw_hach4', hachure(5, '92,52,24')); paint('iw_hach5', hachure(6, '92,52,24'));

    // two engraved copper plates: a ship under full sail, a hill with its hatching
    paint('iw_plate0', function (c) {
      c.fillStyle = '#c9824e'; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = '#7a4222'; c.lineWidth = 3; c.strokeRect(7, 7, 114, 114);
      for (var i = 0; i < 9; i++) stroke(c, [12, 92 + i * 3.4, 40, 90 + i * 3.4, 66, 93 + i * 3.4, 92, 90 + i * 3.4, 116, 92 + i * 3.4], 1, '#7a4222');
      c.fillStyle = '#7a4222'; c.beginPath(); c.moveTo(30, 80); c.lineTo(98, 80); c.lineTo(88, 94); c.lineTo(40, 94); c.fill();
      [[46, 34], [64, 24], [82, 36]].forEach(function (m) {
        stroke(c, [m[0], 80, m[0], m[1]], 2, '#7a4222');
        for (var k = 0; k < 3; k++) { c.strokeStyle = '#7a4222'; c.lineWidth = 1.4; c.strokeRect(m[0] - 9 + k, m[1] + 4 + k * 13, 18 - k, 10); }
      });
    });
    paint('iw_plate1', function (c) {
      c.fillStyle = '#c07a48'; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = '#6e3a1e'; c.lineWidth = 3; c.strokeRect(7, 7, 114, 114);
      for (var r = 0; r < 6; r++) {
        c.lineWidth = 1.5; c.beginPath(); c.ellipse(64, 66, 48 - r * 8, 40 - r * 7, 0.2, 0, TAU); c.stroke();
      }
      for (var k = 0; k < 40; k++) {
        var a = k * TAU / 40, q = 22 + (k % 3) * 9;
        stroke(c, [64 + Math.cos(a) * q, 66 + Math.sin(a) * q * 0.84, 64 + Math.cos(a) * (q + 6), 66 + Math.sin(a) * (q + 6) * 0.84], 1, '#6e3a1e');
      }
    });
    // a sheet off the press: this map, very small, both halves of it
    paint('iw_print', function (c) {
      c.fillStyle = '#faf5e8'; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = INK; c.lineWidth = 4; c.setLineDash([7, 7]); c.strokeRect(8, 8, 112, 112); c.setLineDash([]);
      c.fillStyle = '#8fd0c4'; c.fillRect(12, 12, 104, 58);
      c.fillStyle = '#f3ecd9'; c.fillRect(12, 70, 104, 46);
      c.fillStyle = '#a8cf78'; c.fillRect(26, 18, 22, 44); c.fillRect(80, 18, 22, 44);
      c.fillStyle = '#ffffff'; c.fillRect(26, 62, 22, 44); c.fillRect(80, 62, 22, 44); c.fillRect(54, 18, 20, 90);
      c.fillStyle = BLUE; c.fillRect(48, 18, 6, 88); c.fillRect(74, 18, 6, 88);
      c.fillStyle = '#2b2833'; c.beginPath(); c.arc(64, 32, 10, 0, TAU); c.fill();
      c.strokeStyle = '#b98a56'; c.lineWidth = 3; c.beginPath(); c.arc(64, 90, 8, 0, TAU); c.stroke();
      c.fillStyle = CORAL; c.fillRect(55, 56, 18, 6);
    });
    // an inked wave: two crests and what trails off them
    paint('iw_wave', function (c) {
      c.strokeStyle = INK; c.lineCap = 'round';
      c.lineWidth = 7; c.beginPath(); c.moveTo(6, 84); c.bezierCurveTo(28, 84, 30, 40, 56, 44); c.bezierCurveTo(72, 47, 66, 68, 54, 62); c.stroke();
      c.lineWidth = 6; c.beginPath(); c.moveTo(58, 84); c.bezierCurveTo(82, 84, 84, 44, 108, 48); c.bezierCurveTo(122, 51, 116, 70, 106, 64); c.stroke();
      c.lineWidth = 4; c.beginPath(); c.moveTo(26, 102); c.lineTo(66, 102); c.moveTo(82, 100); c.lineTo(110, 100); c.stroke();
    });
    // the engraver's cloud: curls of hatching under a scalloped edge
    paint('iw_cloud', function (c) {
      c.fillStyle = '#fdf8ea'; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = 'rgba(60,44,30,0.75)'; c.lineCap = 'round';
      for (var i = 0; i < 15; i++) {
        var y = 52 + i * 5;
        c.lineWidth = 1.2 + i * 0.09; c.beginPath(); c.moveTo(6 + hash(i) * 16, y);
        c.bezierCurveTo(40, y + 4, 84, y - 4, 122 - hash(i + 4) * 18, y); c.stroke();
      }
      c.lineWidth = 3;
      for (var k = 0; k < 4; k++) { c.beginPath(); c.arc(16 + k * 32, 40, 17, PI * 1.05, PI * 1.95); c.stroke(); }
      c.lineWidth = 2;
      [[34, 34], [82, 38]].forEach(function (p) { c.beginPath(); c.arc(p[0], p[1], 8, 0.2, PI * 1.5); c.stroke(); });
    });
    // a wind's face, eyes shut, cheeks full
    paint('iw_wind', function (c) {
      c.fillStyle = '#fbf3dc'; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = INK; c.lineCap = 'round'; c.lineWidth = 5;
      [-1, 1].forEach(function (s) {
        c.beginPath(); c.arc(64 + s * 26, 44, 11, 0.15 * PI, 0.85 * PI); c.stroke();
        c.beginPath(); c.arc(64 + s * 27, 24, 14, 1.2 * PI, 1.8 * PI); c.stroke();
        c.fillStyle = 'rgba(239,125,98,0.55)'; c.beginPath(); c.arc(64 + s * 38, 82, 20, 0, TAU); c.fill();
        c.lineWidth = 2;
        for (var k = 0; k < 4; k++) { c.beginPath(); c.moveTo(64 + s * (28 + k * 5), 92); c.lineTo(64 + s * (32 + k * 5), 76); c.stroke(); }
        c.lineWidth = 5;
      });
      c.fillStyle = INK; c.beginPath(); c.ellipse(64, 92, 9, 11, 0, 0, TAU); c.fill();
      c.beginPath(); c.moveTo(64, 48); c.quadraticCurveTo(74, 66, 60, 68); c.stroke();
    });
    // the cartographer's shopping list
    paint('iw_list', function (c) {
      c.fillStyle = '#fff2a8'; c.fillRect(0, 0, 128, 128);
      c.fillStyle = 'rgba(0,0,0,0.08)'; c.fillRect(0, 0, 128, 14);
      c.fillStyle = '#2a3a7a'; c.font = 'bold 14px "Comic Sans MS", "Segoe Print", cursive'; c.textAlign = 'left';
      ['ink', 'MORE ink', 'biscuits', 'string', 'a smaller cat', 'an island'].forEach(function (s, i) {
        c.fillText('- ' + s, 8, 32 + i * 17);
      });
      stroke(c, [18, 28, 44, 27], 2.4, RED); stroke(c, [18, 113, 92, 111], 2.4, RED);
    });
    // ... and a number to ring if it is found
    paint('iw_phone', function (c) {
      c.fillStyle = '#bfe4f2'; c.fillRect(0, 0, 128, 128);
      c.fillStyle = 'rgba(0,0,0,0.08)'; c.fillRect(0, 0, 128, 14);
      c.fillStyle = INK; c.textAlign = 'center'; c.font = 'bold 15px "Comic Sans MS", "Segoe Print", cursive';
      c.fillText('if found', 64, 38); c.fillText('please ring', 64, 56);
      c.font = 'bold 21px "Comic Sans MS", "Segoe Print", cursive'; c.fillStyle = RED;
      c.fillText('555 0137', 64, 84);
      c.font = '12px "Comic Sans MS", "Segoe Print", cursive'; c.fillStyle = INK; c.fillText('(ask for the giant)', 64, 106);
    });
  }

  // ================================================================ the quill
  /* What the quill is doing, as the twist tells it (its client half is
     further down) and as the cartographer's rig and the rest of them use it:
     do -- cross / ink / mark / shake / rub / lift, or '' when it is not over
     the island; n -- where its nib is; sd -- which side of the sheet; ink,
     out, x -- the pair it is inking, the pairs it scratches out, its two X's;
     live -- the X's there are; nib -- where it is drawn, right now. */
  var Q = global.PBQuill = { doing: '', n: null, sd: 1, ink: -1, out: [], x: [], live: [], wet: [], puddles: [], up: [0, 2],
                             nib: [0, 60, 150], seen: -99, snapped: -99, jab: 0, centre: [0, 0, 0] };

  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var near = function (ctx, p, r) {
      var v = ctx && ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && Math.hypot(v.eye[0] - p[0], v.eye[2] - p[2]) < r);
    };
    var players = function (ctx) { return ctx && ctx.players ? ctx.players() : []; };
    var person = function (pen, f, o) { var M = global.Mannequin; return M && o ? M.draw(pen, f, o) : null; };
    var folk = function () { return global.PBFolk; };
    var dress = function (look) {
      var o = {}, F = folk();
      for (var k in look) if (look.hasOwnProperty(k)) o[k] = look[k];
      if (typeof o.hat === 'string' && F && F.HATS[o.hat]) o.hat = F.HATS[o.hat];
      return o;
    };
    var aimAt = function (f, o, p) { var F = folk(); return F ? F.toTrunk(F.trunk(f, o), p) : [0, 0, 1]; };
    var ease = function (v, want, rate, dt) { return v + (want - v) * (1 - Math.exp(-rate * dt)); };

    /* A drawing on a wall (or a page): ``lines`` are runs of [u, v] in the
       frame ``f`` -- u to the right as you look at it, v up, the wall behind
       it -- and every stroke boils: it is drawn again eight times a second,
       a hair off. */
    var sketch = function (pen, f, lines, colour, w, t, seed) {
      var tick = Math.floor(t * 8), j = w * 0.45;
      for (var i = 0; i < lines.length; i++) {
        var run = lines[i], px = 0, py = 0;
        for (var k = 0; k < run.length; k++) {
          var x = run[k][0] + (hash(tick * 1.3 + i * 7.1 + k * 3.7 + seed) - 0.5) * j;
          var y = run[k][1] + (hash(tick * 2.1 + i * 5.3 + k * 1.9 + seed) - 0.5) * j;
          if (k) {
            var dx = x - px, dy = y - py, n = Math.hypot(dx, dy);
            if (n > 0.01) pen.part(f, 'box', [(x + px) / 2, (y + py) / 2, 0.05], [n + w * 0.7, w, 0.06], colour, { rz: Math.atan2(dy, dx) });
          }
          px = x; py = y;
        }
      }
    };
    var ring = function (u, v, r, n, squash) {
      var out = [];
      for (var i = 0; i <= n; i++) out.push([u + Math.cos(i * TAU / n) * r, v + Math.sin(i * TAU / n) * r * (squash || 1)]);
      return out;
    };
    /* A stick pirate, feet at (u, 0): lean, the arms' and legs' swings, a
       hat, a cutlass in the hand on the ``way`` side. */
    var stick = function (u, v, s, o) {
      o = o || {};
      var lean = o.lean || 0, way = o.way || 1;
      var hip = [u, v + 1.7 * s], neck = [u + Math.sin(lean) * 1.5 * s, v + 1.7 * s + Math.cos(lean) * 1.5 * s];
      var head = [neck[0] + Math.sin(lean) * 0.55 * s, neck[1] + 0.55 * s];
      function limb(from, a, b, l) {
        var q = [from[0] + Math.sin(a) * l * s, from[1] - Math.cos(a) * l * s];
        return [from, q, [q[0] + Math.sin(b) * l * s, q[1] - Math.cos(b) * l * s]];
      }
      var sh = [lerp(hip[0], neck[0], 0.86), lerp(hip[1], neck[1], 0.86)];
      var la = o.la === undefined ? -0.6 : o.la, ra = o.ra === undefined ? 0.6 : o.ra;
      var armA = limb(sh, la, la + (o.le || 0.4), 0.72), armB = limb(sh, ra, ra + (o.re || -0.4), 0.72);
      var out = [[hip, neck], ring(head[0], head[1], 0.5 * s, 8), armA, armB,
                 limb(hip, o.ll === undefined ? -0.3 : o.ll, (o.ll === undefined ? -0.3 : o.ll) - (o.lk || 0), 0.86),
                 limb(hip, o.rl === undefined ? 0.3 : o.rl, (o.rl === undefined ? 0.3 : o.rl) - (o.rk || 0), 0.86)];
      if (o.hat) out.push([[head[0] - 0.8 * s, head[1] + 0.36 * s], [head[0], head[1] + 1.1 * s], [head[0] + 0.8 * s, head[1] + 0.36 * s], [head[0] - 0.8 * s, head[1] + 0.36 * s]]);
      if (o.blade !== undefined) {
        var h = way > 0 ? armB[2] : armA[2];
        out.push([h, [h[0] + Math.sin(o.blade) * 1.7 * s, h[1] + Math.cos(o.blade) * 1.7 * s]]);
      }
      return out;
    };

    // ========================================================== round the desk
    /* The quill itself, from its nib ``n`` up the line ``a``: the steel (black
       with ink while it is wet), the shaft, the vane barred teal and white
       and nibbled at the edge, trembling as it works. */
    var LONG = 122;
    var drawQuill = function (pen, n, a, t, o) {
      var yaw = Math.atan2(a[0], a[2]), pitch = Math.atan2(Math.hypot(a[0], a[2]), a[1]);
      var f = child({ p: n, r: Rigs.rot(pitch, yaw, 0), s: 1 }, [0, 0, 0], 0, (o && o.roll) || 0.5, 0);
      if (!(o && o.broken)) {
        pen.part(f, 'cone', [0, 3.1, 0], [2.0, 6.4, 0.9], '#2a2a30', { rx: PI, m: 'metal' });
        pen.part(f, 'box', [0, 3.4, 0.4], [0.2, 4.6, 0.3], '#0c0b10');
        pen.part(f, 'cyl', [0, 7.6, 0], [2.2, 4.0, 2.2], GOLD, { m: 'metal' });
        pen.part(f, 'sph', [0, 0.7, 0], [1.3, 1.6, 1.3], '#14121b');
      }
      pen.part(f, 'cyl', [0, 24, 0], [2.6, 30, 2.6], '#fbf6e6');
      pen.part(f, 'cyl', [0, 58, 0], [2.0, 40, 2.0], '#f4ecd6');
      pen.part(f, 'cyl', [0, 95, 0], [1.3, 40, 1.3], '#ece2c8');
      for (var i = 0; i < 15; i++) {
        var u = i / 14, y = 40 + u * 78;
        var w = (9 + Math.sin(Math.min(1, u * 1.25 + 0.12) * PI) * 13) * (i % 5 === 3 ? 0.86 : 1);
        var flap = Math.sin(t * 9 + i * 0.7) * 0.03 * (o && o.busy ? 2.4 : 1);
        var col = i % 4 === 1 ? '#f7f1df' : (u > 0.82 ? CORAL : (i % 2 ? '#2f8f8a' : '#3aa79e'));
        for (var s = -1; s <= 1; s += 2) {
          var g = child(f, [s * 0.8, y, 0], 0, s * 0.16, s * (0.62 - u * 0.2) + flap * s);
          pen.part(g, 'box', [s * w / 2, 0, 0], [w * (s > 0 ? 1 : 0.72), 5.4, 0.5], col);
        }
      }
      var tip = child(f, [0, 119, 0], 0, 0, 0.12);
      pen.part(tip, 'box', [0, 2, 0], [7, 7, 0.5], CORAL);
      return f;
    };

    /* The cartographer.  A mannequin sixty times life size, sat at the desk to
       the south of the sheet, in an eyeshade and spectacles, a clerk's black
       half-sleeves over the forearms.  The left hand keeps the sheet flat;
       the right has the quill, and the whole of them leans after it.  Left to
       themselves they dip it, write along the bottom margin, sit back and
       think; when the twist comes round they reach right over the island. */
    Rigs.register('iw_giant', function (spec, ctx) {
      var S = spec.s || 60, C = spec.c_p || [0, 0, 0], WELL = spec.ink_p || [C[0] + 266, 5, C[2] + 120];
      var base = spec.p;                               // where they sit, on the desk
      var st = { nib: [C[0] + 40, 20, C[2] + 150], ax: unit([0.34, 0.8, 0.5]), x: base[0], z: base[2], lean: 0.34, turn: 0, nod: 0.2, last: null };
      var dipAt = 0, writeAt = 0;
      function idle(t) {
        var c = mod(t, 46), dip = c < 7;
        if (dip) {
          var d = Math.sin(clamp((c - 1.2) / 4.6, 0, 1) * PI * 3);
          return { p: [WELL[0] - 2, WELL[1] + 6 - Math.max(0, d) * 9, WELL[2] - 2], a: unit([0.12, 0.94, 0.3]), what: 'dip' };
        }
        if (c < 26) {                                  // a line of small writing along the margin
          var k = (c - 7) / 19, row = Math.floor(k * 2), u = mod(k * 2, 1);
          return { p: [C[0] - 74 + u * 150, 0.6 + Math.abs(Math.sin(t * 9)) * 1.6, C[2] + 138 + row * 4 + Math.sin(t * 13) * 1.4],
                   a: unit([0.36, 0.78, 0.5]), what: 'write' };
        }
        if (c < 37) {                                  // sat back, thinking it over
          return { p: [C[0] + 74 + Math.sin(t * 0.7) * 5, 96 + Math.sin(t * 1.1) * 4, C[2] + 232], a: unit([-0.1 + Math.sin(t * 2.3) * 0.08, 0.95, 0.2]), what: 'think' };
        }
        // measuring it up from above, one eye shut
        var m = (c - 37) / 9;
        return { p: [C[0] + Math.sin(m * TAU) * 60, 62 + Math.sin(t * 1.7) * 3, C[2] + 70 - Math.sin(m * PI) * 70], a: unit([0.3, 0.82, 0.48]), what: 'measure' };
      }
      return {
        radius: 700,
        at: C,
        event: function (kind, msg) {
          // (for a picture: the quill put to work by hand)
          if (kind !== 'iw_quill') return;
          Q.doing = msg.doing || ''; Q.sd = msg.sd || 1; Q.seen = Rigs.clock(); Q.hold = 1;
          Q.n = msg.from || msg.n || null;
          ['ink', 'out', 'x', 'live', 'up', 'wet'].forEach(function (k) { if (msg[k] !== undefined) Q[k] = msg[k]; });
        },
        update: function (dt, t) {
          var busy = Q.doing && Q.n && (Q.hold || t - Q.seen < 1.2);
          var goal = busy ? { p: Q.n, a: unit(Q.doing === 'rub' ? [0.2 + Math.sin(t * 16) * 0.05, 0.86, 0.42] : [0.3, 0.8, 0.5]), what: Q.doing } : idle(t);
          dt = clamp(dt, 0, 0.1);
          if (st.last === null) { st.nib = goal.p.slice(); st.ax = goal.a; }
          st.last = t;
          var rate = busy ? 22 : 3.4;
          for (var i = 0; i < 3; i++) { st.nib[i] = ease(st.nib[i], goal.p[i], rate, dt); st.ax[i] = ease(st.ax[i], goal.a[i], busy ? 8 : 2.4, dt); }
          st.ax = unit(st.ax);
          st.busy = busy; st.what = goal.what;
          Q.nib = st.nib.slice();
          // the whole of them goes after it
          var north = clamp((C[2] + 170 - st.nib[2]) / 280, 0, 1);
          st.x = ease(st.x, base[0] + clamp((st.nib[0] - C[0]) * 0.5, -78, 70), 1.8, dt);
          st.z = ease(st.z, base[2] - north * 74, 1.8, dt);
          st.lean = ease(st.lean, 0.26 + north * 0.5 + (goal.what === 'think' ? -0.12 : 0), 1.8, dt);
          if (goal.what === 'dip' && t - dipAt > 2.6 && Math.sin(clamp((mod(t, 46) - 1.2) / 4.6, 0, 1) * PI * 3) > 0.9) {
            dipAt = t; if (ctx.sound) ctx.sound('pb_inkwell_dip', WELL, 0.5);
          }
          if (goal.what === 'write' && t - writeAt > 1.1 && near(ctx, st.nib, 120) && ctx.sound) { writeAt = t; ctx.sound('pb_inkwell_scribble', st.nib, 0.25); }
        },
        draw: function (pen, t) {
          var M = global.Mannequin, F = folk();
          if (!M || !F) return;
          var B = M.body();
          var f = frame([st.x, base[1], st.z], PI, S);
          var breath = Math.sin(t * 0.9);
          var o = { t: t, sit: 'chair', seat: 0.9, lean: st.lean + breath * 0.008, hat: 'visor', hatColour: '#2f7a4a', band: '#1f5a38',
                    sway: clamp((st.nib[0] - st.x) / 900, -0.1, 0.1) };
          var tr = F.trunk(f, o);
          // the head looks where the nib is
          var hp = point(tr, [0, B.headPivot + 0.6, 0]);
          var to = Rigs.local(tr, sub(st.what === 'think' ? [C[0] - 40, 30, C[2] - 40] : st.nib, hp));
          o.turn = clamp(Math.atan2(to[0], to[2]), -0.9, 0.9) * 0.8;
          o.nod = clamp(-Math.atan2(to[1], Math.hypot(to[0], to[2])), -0.3, 0.75) * 0.8;
          o.tilt = st.what === 'think' ? 0.14 : Math.sin(t * 0.5) * 0.03;
          // the right arm: to the grip on the quill, the elbow out and up
          function arm(side, wrist) {
            var sh = point(tr, [side * B.arm.x, B.arm.y, 0]);
            var L1 = 2.02 * S, L2 = 2.2 * S, d = Math.min(len3(sub(wrist, sh)), 900), dir = unit(sub(wrist, sh));
            if (d > (L1 + L2) * 0.97) { var k = d / ((L1 + L2) * 0.97); L1 *= k; L2 *= k; }
            var a = (L1 * L1 - L2 * L2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, L1 * L1 - a * a));
            var pole = [side < 0 ? 0.8 : -0.8, 0.42, 0.42], dp = pole[0] * dir[0] + pole[1] * dir[1] + pole[2] * dir[2];
            pole = unit([pole[0] - dir[0] * dp, pole[1] - dir[1] * dp, pole[2] - dir[2] * dp]);
            return { sh: sh, el: along(along(sh, dir, a), pole, h), wr: wrist };
          }
          var grip = along(st.nib, st.ax, 33);
          var wr = [grip[0] + 9, grip[1] + 7, grip[2] + 17];
          var R = arm(-1, wr);
          var drum = st.what === 'think' ? Math.max(0, Math.sin(t * 7)) : 0;
          var rest = [C[0] - 104 + clamp((st.nib[0] - C[0]) * 0.1, -14, 14), 7, C[2] + 172];
          var L = arm(1, rest);
          o.aimR = F.toTrunk(tr, R.el); o.aimL = F.toTrunk(tr, L.el);
          o.kit = [function (p, body, fr) {
            // spectacles: two gold rims with the light in them, and a pencil
            // behind the ear
            var h = fr.head, y = body.head.y + 0.08, z = body.head.size[2] / 2 + 0.05;
            for (var s = -1; s <= 1; s += 2) {
              p.part(h, 'torus', [s * 0.36, y, z], [0.72, 0.36, 0.72], GOLD, { rx: PI / 2, m: 'metal' });
              p.part(h, 'cyl', [s * 0.36, y, z], [0.54, 0.05, 0.54], '#e8f6f4', { rx: PI / 2, m: 'glass', a: 0.75 });
              p.part(h, 'box', [s * 0.76, y + 0.04, 0.1], [0.05, 0.06, 1.3], GOLD, { m: 'metal' });
            }
            p.part(h, 'box', [0, y + 0.06, z + 0.04], [0.16, 0.06, 0.05], GOLD, { m: 'metal' });
            p.part(h, 'box', [0.84, y + 0.2, 0.1], [0.12, 0.12, 1.5], '#f2bf34', { rx: 0.14 });
            p.part(h, 'cone', [0.84, y + 0.09, 0.93], [0.12, 0.24, 0.12], '#ecd0a0', { rx: PI / 2 + 0.14 });
            // a fringe of white hair round the back of a bald head
            p.part(h, 'rbox', [0, body.head.y - 0.1, -0.5], [1.62, 0.62, 0.66], '#f2ece0');
            for (s = -1; s <= 1; s += 2) p.part(h, 'rbox', [s * 0.74, body.head.y - 0.06, -0.2], [0.22, 0.56, 0.8], '#f2ece0');
            // the shoulders, so the arms are on them; a collar and a bow
            var T = fr.trunk, W1 = body.torso[0].size, fz = W1[2] / 2;
            for (s = -1; s <= 1; s += 2) p.part(T, 'sph', [s * (W1[0] / 2 + 0.12), body.arm.y - 0.3, 0], [1.16, 1.22, 1.14], '#f6f0e0');
            p.part(T, 'rbox', [0, body.arm.y - 0.06, 0], [W1[0] + 0.5, 0.5, W1[2] + 0.06], '#f6f0e0');
            for (s = -1; s <= 1; s += 2) p.part(T, 'box', [s * 0.27, body.neck.y - 0.02, 0.36], [0.5, 0.26, 0.3], '#ffffff', { rz: s * 0.34 });
            for (s = -1; s <= 1; s += 2) p.part(T, 'box', [s * 0.24, body.neck.y - 0.24, fz + 0.06], [0.44, 0.32, 0.14], CORAL, { rz: s * 0.24 });
            p.part(T, 'box', [0, body.neck.y - 0.24, fz + 0.09], [0.16, 0.2, 0.16], '#c85a48');
            // the waistcoat: lapels, buttons, two pockets, and a watch chain
            p.part(T, 'box', [0, 1.15, fz + 0.03], [W1[0] - 0.1, 1.5, 0.06], '#3a5a72');
            for (s = -1; s <= 1; s += 2) {
              p.part(T, 'box', [s * 0.5, 1.5, fz + 0.07], [0.34, 0.9, 0.06], '#4a6c86', { rz: s * 0.26 });
              p.part(T, 'box', [s * 0.62, 0.7, fz + 0.07], [0.5, 0.07, 0.05], '#2a4458');
            }
            for (var b = 0; b < 4; b++) p.part(T, 'cyl', [0, 1.42 - b * 0.3, fz + 0.08], [0.11, 0.05, 0.11], GOLD, { rx: PI / 2, m: 'metal' });
            for (b = 0; b < 6; b++) p.part(T, 'box', [0.1 + b * 0.1, 0.84 - Math.sin(b / 5 * PI) * 0.12, fz + 0.1], [0.1, 0.05, 0.04], GOLD, { m: 'metal' });
            p.part(T, 'box', [-0.66, 0.82, fz + 0.1], [0.3, 0.26, 0.05], '#fbf3dc');
            p.part(T, 'box', [-0.6, 0.98, fz + 0.1], [0.07, 0.34, 0.07], '#f2bf34', { rz: 0.12 });
          }];
          M.draw(pen, f, o);
          // the forearms in their black half-sleeves, the hands
          [R, L].forEach(function (q, k) {
            var way = unit(sub(q.wr, q.el)), mid = along(q.wr, way, -S * 0.42);
            pen.rod(q.el, mid, S * 0.74, '#26282f', null, 'rlimb');
            pen.rod(along(mid, way, -S * 0.12), along(mid, way, S * 0.06), S * 0.82, '#1a1c22', null, 'rlimb');
            pen.rod(along(mid, way, -2), q.wr, S * 0.46, M.SKIN, null, 'rlimb');
            void k;
          });
          // the right hand: the palm behind the shaft, fingers over it
          var hd = unit(sub(grip, R.wr)), hy = Math.atan2(hd[0], hd[2]);
          var H = child(frame(R.wr, hy, 1), [0, 0, 0], -Math.asin(clamp(hd[1], -1, 1)), 0, 0);
          pen.part(H, 'rbox', [0, 0, 5], [25, 15, 24], M.SKIN);
          for (var i = 0; i < 4; i++) {
            pen.part(H, 'rbox', [-9 + i * 6, 6.5, 17 + (i % 3)], [5.4, 6.4, 15], M.SKIN, { rx: 0.35 });
            pen.part(H, 'rbox', [-9 + i * 6, 1.0, 25 + (i % 3)], [5.2, 12, 5.8], M.SKIN, { rx: -0.25 });
          }
          pen.part(H, 'rbox', [12, -3, 15], [6.4, 7, 20], M.SKIN, { ry: -0.34, rx: 0.1 });
          // the left, flat on the margin, the fingers drumming while they think
          var hl = frame([rest[0], rest[1], rest[2]], PI - 0.1, 1);
          pen.part(hl, 'rbox', [0, 0, 6], [30, 11, 30], M.SKIN);
          for (var j = 0; j < 4; j++) {
            var up = drum && Math.floor(t * 9) % 4 === j ? 0.32 : 0;
            pen.part(child(hl, [-11 + j * 7.2, 0.5, 19], -up, (j - 1.5) * 0.09, 0), 'rbox', [0, -1.4, 12], [6.4, 7.4, 26 - Math.abs(j - 1.4) * 3], M.SKIN);
          }
          pen.part(child(hl, [15, 0, 4], 0, 0.7, 0), 'rbox', [0, -1, 9], [7.4, 8, 22], M.SKIN);
          drawQuill(pen, st.nib, st.ax, t, { busy: st.busy, broken: t - Q.snapped < 9 });
          // a drop gathering at the nib, and falling
          var fall = mod(t * 0.55, 1);
          if (st.what !== 'dip' && st.nib[1] > 12) {
            var y0 = st.nib[1] - 1 - fall * fall * 40;
            if (y0 > -1) pen.part(frame([st.nib[0], y0, st.nib[2]], 0, 1), 'sph', [0, 0, 0], [0.9, 1.5, 0.9], '#14121b');
          }
        }
      };
    });

    /* The cat on the books: a ginger tabby, all boxes, asleep with its chin
       on its paws, its tail hanging off the edge -- until the quill is at
       work, when its head comes up and its paw with it. */
    Rigs.register('iw_cat', function (spec) {
      var up = 0, look = 0, last = null;
      var FUR = '#e39a48', DARK = '#c47a30', WHITE = '#fbf3e4', STRIPE = { dec: 'fa_brindle', dw: true };
      return {
        blocks: true, radius: 500,
        draw: function (pen, t) {
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1);
          last = t;
          var awake = !!(Q.doing && (Q.doing === 'ink' || Q.doing === 'mark' || Q.doing === 'rub'));
          up = ease(up, awake ? 1 : 0, 1.6, dt);
          var f = frame(spec.p, spec.yaw || 0, spec.s || 1), br = Math.sin(t * 1.1) * 0.6 * (1 - up * 0.5);
          pen.part(f, 'box', [0, 16 + br / 2, -14], [40, 30 + br, 58], FUR, STRIPE);
          pen.part(f, 'box', [0, 14, 17], [34, 26, 16], FUR, STRIPE);
          pen.part(f, 'box', [0, 10, 25.4], [22, 18, 2], WHITE);
          pen.part(f, 'box', [-15, 9, -34], [16, 18, 26], DARK, STRIPE);
          pen.part(f, 'box', [15, 9, -34], [16, 18, 26], DARK, STRIPE);
          var bat = awake ? Math.max(0, Math.sin(t * 2.6)) : 0;
          pen.part(f, 'box', [-9, 4, 32], [9, 8, 18], FUR);
          pen.part(f, 'box', [-9, 3.4, 41.6], [9.4, 7, 2.4], WHITE);
          var paw = child(f, [9, 7, 26], -bat * 1.1 * up, bat * 0.3, 0);
          pen.part(paw, 'box', [0, -3, 8], [9, 8, 18], FUR);
          pen.part(paw, 'box', [0, -3.4, 17.6], [9.4, 7, 2.4], WHITE);
          // the head, following the nib when it is up
          var want = 0;
          if (awake) { var l = Rigs.local(f, sub(Q.nib, f.p)); want = clamp(Math.atan2(l[0], l[2]), -1, 1); }
          look = ease(look, want + (1 - up) * 0.12, 3, dt);
          var h = child(f, [0, 13 + up * 19, 26 + up * 3], (1 - up) * 0.12 - up * 0.05, look, (1 - up) * 0.1);
          pen.part(h, 'box', [0, 4, 2], [27, 22, 21], FUR, STRIPE);
          pen.part(h, 'box', [0, 0, 13.4], [14, 9, 5], WHITE);
          pen.part(h, 'box', [0, 4.6, 14.4], [4.4, 3, 3.6], '#e88a9a');
          for (var s = -1; s <= 1; s += 2) {
            var tw = hash(Math.floor(t * 0.5) + s) > 0.8 ? Math.sin(t * 22) * 0.15 : 0;
            pen.part(h, 'box', [s * 9, 17, -1], [8, 9, 4], DARK, { rz: -s * 0.24 + tw });
            pen.part(h, 'box', [s * 9, 16.4, 1.3], [4.6, 5.6, 0.6], '#f2b8b0', { rz: -s * 0.24 + tw });
            var open = up * (hash(Math.floor(t * 3)) > 0.06 ? 1 : 0.1);
            pen.part(h, 'box', [s * 7, 7, 12.6], [6, 0.8 + open * 5.2, 0.8], open > 0.3 ? '#8fd05a' : INK);
            if (open > 0.3) pen.part(h, 'box', [s * 7, 7, 13.1], [1.6, 4.6 * open, 0.6], INK);
            for (var w = 0; w < 3; w++) pen.part(h, 'box', [s * 12.5, 1.6 - w * 2, 13], [13, 0.5, 0.5], '#fdfaf0', { rz: s * (0.16 - w * 0.16) });
          }
          // the tail, over the edge of the pile, its tip never still
          var tf = child(f, [16, 12, -42], 0, -0.5, 0);
          for (var k = 0; k < 6; k++) {
            var sw = Math.sin(t * (1.1 + up * 2.2) - k * 0.6) * (0.07 + k * 0.035) * (1 + up);
            tf = child(tf, [0, 0, k ? -12 : 0], k < 3 ? 0.24 : -0.3, 0.1 + sw, 0);
            pen.part(tf, 'box', [0, 0, -6], [9 - k * 0.7, 9 - k * 0.7, 13], k % 2 ? DARK : FUR);
          }
          // dreaming
          if (up < 0.3) {
            var v = ctxFace(f, pen);
            for (var z = 0; z < 3; z++) {
              var u = mod(t * 0.16 + z / 3, 1), q = 3 + u * 6;
              var zf = { p: point(f, [6 + u * 14, 34 + u * 46, 26]), r: v, s: 1 };
              sketch(pen, zf, [[[0, q], [q, q], [0, 0], [q, 0]]], INK, 0.9, t, z);
            }
          }
        }
      };
    });
    /* A rotation that turns a page to whoever is looking at it. */
    function ctxFace(f, pen) {
      var e = pen.eye || [0, 0, 0];
      return Rigs.rot(0, Math.atan2(e[0] - f.p[0], e[2] - f.p[2]), 0);
    }

    /* The candle's flame, leaning in whatever draught there is, and the moth
       that will not leave it alone. */
    Rigs.register('iw_candle', function (spec) {
      return {
        radius: 500,
        draw: function (pen, t) {
          var g = Math.sin(t * 7.3) * 0.5 + Math.sin(t * 11.7) * 0.3, lean = Math.sin(t * 0.8) * 0.12 + g * 0.03;
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], lean, 0, lean * 0.6);
          pen.part(f, 'sph', [0, 15, 0], [13, 26 + g * 2, 13], '#ff9a34', { m: 'neon', a: 0.85 });
          pen.part(f, 'cone', [0, 31, 0], [9, 20 + g * 3, 9], '#ffb84a', { m: 'neon', a: 0.8 });
          pen.part(f, 'sph', [0, 11, 0], [7.4, 15, 7.4], '#fff2b8', { m: 'neon' });
          pen.part(f, 'sph', [0, 18, 0], [84 + g * 4, 84 + g * 4, 84 + g * 4], '#ffd890', { m: 'neon', a: 0.1 });
          pen.part(f, 'sph', [0, 18, 0], [50 + g * 3, 50 + g * 3, 50 + g * 3], '#ffd070', { m: 'neon', a: 0.12 });
          var a = t * 0.9, r = 34 + Math.sin(t * 0.63) * 14;
          moth(pen, [spec.p[0] + Math.cos(a) * r, spec.p[1] + 20 + Math.sin(t * 1.7) * 15, spec.p[2] + Math.sin(a) * r], -a, 2.6, t);
        }
      };
    });
    function moth(pen, p, yaw, s, t) {
      var f = child(frame(p, yaw, s), [0, 0, 0], -0.3, 0, 0), fl = Math.sin(t * 16) * 0.8;
      pen.part(f, 'box', [0, 0, 0], [0.9, 0.9, 3], '#8a6a4a');
      pen.part(f, 'box', [0, 0.1, 1.8], [0.8, 0.8, 0.8], '#6a4a30');
      for (var e = -1; e <= 1; e += 2) {
        var w = child(f, [e * 0.4, 0.3, 0.3], 0, 0, e * fl);
        pen.part(w, 'box', [e * 1.9, 0, 0.3], [3.4, 0.12, 2.6], '#d8c09a', { ry: e * 0.25 });
        pen.part(w, 'box', [e * 1.4, 0, -1.6], [2.4, 0.12, 1.9], '#c4a67c', { ry: -e * 0.3 });
        pen.part(w, 'box', [e * 2.2, 0.09, 0.3], [0.9, 0.06, 0.9], '#5a3a24');
        pen.part(f, 'box', [e * 0.4, 0.7, 2.6], [0.08, 0.08, 1.4], '#6a4a30', { ry: e * 0.4, rx: -0.4 });
      }
    }

    /* Steam off the coffee, in two slow ropes. */
    Rigs.register('iw_steam', function (spec) {
      return {
        radius: 500,
        draw: function (pen, t) {
          for (var k = 0; k < 12; k++) {
            var u = mod(t * 0.07 + k / 12, 1), s = k % 2 ? 1 : -1;
            var x = spec.p[0] + s * (10 + Math.sin(u * 7 + t * 0.4 + k) * 11) + u * 26, y = spec.p[1] + u * 120;
            var q = 14 + u * 34;
            pen.part(frame([x, y, spec.p[2] + Math.cos(u * 6 + k) * 9], 0, 1), 'sph', [0, 0, 0], [q, q * 1.3, q], '#ffffff',
                     { a: 0.34 * Math.sin(Math.min(1, u * 1.5) * PI) });
          }
        }
      };
    });

    /* Clouds as an engraver does them: flat curls of paper with the hatching
       cut in, sailing over the desk in a row. */
    Rigs.register('iw_clouds', function (spec) {
      var n = spec.n || 6, W = spec.w || 900, seed = spec.seed || 0;
      return {
        radius: W,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var h = hash(i * 3.3 + seed), x = spec.p[0] - W / 2 + mod(h * W + i * W / n + t * (2.2 + h * 1.6), W);
            var y = spec.p[1] + (hash(i * 5.1 + seed) - 0.5) * 60 + Math.sin(t * 0.2 + i) * 3, s = 0.8 + hash(i + seed) * 0.8;
            var edge = clamp(Math.min(x - spec.p[0] + W / 2, spec.p[0] + W / 2 - x) / 90, 0, 1);
            var f = frame([x, y, spec.p[2] + (hash(i * 7.7 + seed) - 0.5) * 70], spec.yaw || 0, s * (0.35 + edge * 0.65));
            [[0, 0, 0, 78, 34], [-44, -7, 4, 46, 22], [44, -8, 4, 50, 22], [-16, 17, -3, 42, 20], [20, 15, -3, 34, 17]].forEach(function (q, k) {
              pen.part(f, 'box', [q[0], q[1], q[2]], [q[3], q[4], 9], '#fdf8ea', { dec: 'iw_cloud', dw: false });
              pen.part(f, 'box', [q[0], q[1] + q[4] / 2 + 0.6, q[2]], [q[3] + 2.4, 1.6, 9.6], INK);
              if (k !== 0) pen.part(f, 'box', [q[0] + (q[0] < 0 ? -1 : 1) * (q[3] / 2 + 0.6), q[1], q[2]], [1.6, q[4], 9.6], INK);
            });
            pen.part(f, 'box', [0, -18.4, 3], [138, 1.6, 9], INK);
          }
        }
      };
    });

    /* A wind, as old maps have them in the corners: a head of cloud, cheeks
       full, that draws itself up, purses its lips and blows -- and what it
       blows goes streaming out over the sheet. */
    Rigs.register('iw_winds', function (spec, ctx) {
      var seed = spec.seed || 0, blewAt = 0;
      return {
        radius: 300,
        update: function (dt, t) {
          var c = mod(t + seed * 4.1, 16);
          if (c > 5 && c < 5.2 && t - blewAt > 4) { blewAt = t; if (ctx.sound && near(ctx, spec.p, 110)) ctx.sound('pb_inkwell_wind', spec.p, 0.4); }
        },
        draw: function (pen, t) {
          var c = mod(t + seed * 4.1, 16), full = c < 5 ? smooth(c / 5) : 1 - smooth((c - 5) / 4);
          var f = child(frame([spec.p[0], spec.p[1] + Math.sin(t * 0.8 + seed) * 1.4, spec.p[2]], spec.yaw, 1), [0, 0, 0], c < 5 ? -full * 0.16 : 0.06, 0, 0);
          var W = 21 + full * 5, b = 19 + full * 2;
          pen.part(f, 'box', [0, 0, 0], [W, b, 15], '#fbf3dc', { dec: 'iw_wind' });
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * (W / 2 + 1.6), -3, 0], [5 + full * 3, 11 + full * 3, 11], '#f6ead0', { dec: 'iw_cloud' });
            pen.part(f, 'box', [s * W / 2 * 0.72, b / 2 + 2.6, -1], [W * 0.4, 7, 12], '#fdf8ea', { dec: 'iw_cloud' });
            pen.part(f, 'box', [s * W / 2 * 0.72, b / 2 + 6.4, -1], [W * 0.44, 0.7, 12.4], INK);
          }
          pen.part(f, 'box', [0, b / 2 + 4.6, -1], [W * 0.42, 9, 11], '#fdf8ea', { dec: 'iw_cloud' });
          pen.part(f, 'box', [0, b / 2 + 9.4, -1], [W * 0.46, 0.7, 11.4], INK);
          pen.part(f, 'box', [0, -6, 8.4], [5.4 - full * 1.6, 5.4 - full * 1.6, 3], '#f2b8a0');
          if (c > 5 && c < 13) {
            for (var k = 0; k < 14; k++) {
              var u = (c - 5) * 0.55 - k * 0.075;
              if (u < 0 || u > 1.5) continue;
              var a = (hash(k * 3.1 + seed) - 0.5) * 0.7, d = 10 + u * 74, sp = Math.sin(u * 9 + k) * 2;
              pen.part(child(f, [Math.sin(a) * d, -6 - u * 13 + sp, Math.cos(a) * d], 0.12, a, 0), 'box', [0, 0, 0], [0.32, 0.32, 9 + u * 6], INK, { a: 0.75 * (1 - u / 1.5) });
            }
          }
        }
      };
    });

    // ============================================================= on the sheet
    /* Inked waves going by in rows, the way a map fills its sea: teal where
       the wash is, plain ink where it is not. */
    Rigs.register('iw_waves', function (spec) {
      var W = spec.w || 50, D = spec.d || 100, n = spec.n || 24, seed = spec.seed || 0;
      return {
        radius: Math.max(W, D),
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var row = Math.floor(hash(i * 1.7 + seed) * Math.floor(D / 7)), z = -D / 2 + 4 + row * 7;
            var x = -W / 2 + mod(hash(i * 3.9 + seed) * W + t * (0.7 + (row % 3) * 0.25) * (row % 2 ? 1 : -1), W);
            var fade = clamp(Math.min(x + W / 2, W / 2 - x) / 5, 0, 1);
            if (fade < 0.15) continue;
            var s = (3.4 + hash(i + seed) * 1.6) * (0.6 + fade * 0.4);
            pen.part(frame([spec.p[0] + x, spec.p[1] + 0.04 + Math.sin(t * 1.4 + i) * 0.03, spec.p[2] + z + Math.sin(t * 0.9 + i * 1.3) * 0.25], 0, 1), 'box',
                     [0, 0, 0], [s, 0.05, s * 0.62], '#ffffff', { a: -1, dec: 'iw_wave', dw: true });
          }
        }
      };
    });

    /* Gulls folded out of paper: a crease for a back, two wings that beat a
       fold at a time, a pinched beak. */
    Rigs.register('iw_gulls', function (spec) {
      var R = spec.r || 40, n = spec.n || 5, seed = spec.seed || 0;
      return {
        blocks: true, radius: R + 60,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = t * (0.16 + hash(i + seed) * 0.08) * (i % 2 ? 1 : -1) + i * TAU / n, r = R * (0.6 + hash(i * 2.3 + seed) * 0.4);
            var dir = i % 2 ? 1 : -1, y = spec.p[1] + Math.sin(t * 0.5 + i * 2) * 4 + i * 1.7;
            var f = child(frame([spec.p[0] + Math.cos(a) * r, y, spec.p[2] + Math.sin(a) * r], dir > 0 ? -a : PI - a, 1.25), [0, 0, 0], 0, 0, dir * 0.24);
            var glide = Math.sin(t * 0.4 + i * 3) > 0.2, fl = glide ? 0.16 : Math.sin(t * 7 + i) * 0.55;
            pen.part(f, 'wedge', [0, 0, 0.2], [0.7, 0.8, 3.4], PAPER);
            pen.part(f, 'box', [0, 0.42, 0], [0.12, 0.12, 3.6], INK);
            pen.part(f, 'box', [0, 0.1, 2.3], [0.36, 0.36, 1.1], '#efcd84');
            pen.part(f, 'box', [0, 0.1, -2.2], [1.3, 0.1, 1.4], '#efe5cd');
            for (var s = -1; s <= 1; s += 2) {
              var w1 = child(f, [s * 0.3, 0.3, 0.1], 0, 0, s * fl);
              pen.part(w1, 'box', [s * 1.25, 0, 0], [2.5, 0.1, 1.9], '#fdfaf0');
              pen.part(w1, 'box', [s * 1.25, 0.02, 0.98], [2.5, 0.14, 0.12], INK);
              var w2 = child(w1, [s * 2.5, 0, 0], 0, s * -0.28, -s * fl * 0.9);
              pen.part(w2, 'box', [s * 1.2, 0, -0.1], [2.4, 0.1, 1.4], '#f1e8d3');
              pen.part(w2, 'box', [s * 1.2, 0.02, 0.64], [2.4, 0.14, 0.12], INK);
            }
          }
        }
      };
    });

    /* HERE BE DRAGONS, and there is one: drawn, not painted -- paper blocks
       with ink round them -- paddling a slow circle in its corner of the sea,
       humps up and down, and stopping to look at anybody who comes near. */
    Rigs.register('iw_dragon', function (spec, ctx) {
      var side = spec.side || 1, a = side, last = null, turn = 0, gape = 0;
      function block(pen, f, o, s, c, r) {
        pen.part(f, 'box', o, s, c || '#fdf9ec', r);
        var e = 0.16, x = s[0] / 2, y = s[1] / 2, z = s[2] / 2, g = r ? child(f, o, r.rx || 0, r.ry || 0, r.rz || 0) : child(f, o, 0, 0, 0);
        for (var i = -1; i <= 1; i += 2) for (var j = -1; j <= 1; j += 2) {
          pen.part(g, 'box', [i * x, j * y, 0], [e, e, s[2] + e], INK);
          pen.part(g, 'box', [i * x, 0, j * z], [e, s[1], e], INK);
          pen.part(g, 'box', [0, i * y, j * z], [s[0], e, e], INK);
        }
      }
      return {
        blocks: true, radius: 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1);
          last = t;
          var who = null, bd = 34;
          players(ctx).forEach(function (pl) { var d = Math.hypot(pl.pos[0] - spec.p[0], pl.pos[2] - spec.p[2]); if (d < bd) { bd = d; who = pl; } });
          a += dt * (who ? 0.05 : 0.22) * side;
          var R = spec.r || 13, x = spec.p[0] + Math.cos(a) * R, z = spec.p[2] + Math.sin(a) * R, yaw = side > 0 ? -a : PI - a;
          var f = frame([x, spec.p[1] - 0.4, z], yaw, 1);
          var want = 0;
          if (who) { var l = Rigs.local(f, sub(who.pos, f.p)); want = clamp(Math.atan2(l[0], l[2]), -1.6, 1.6); }
          turn = ease(turn, want, 2.4, dt); gape = ease(gape, who ? 0.5 : 0.06, 2, dt);
          // the neck, up out of the water in three, the head on it
          var g = child(f, [0, 0, 1.6], -0.5, 0, 0);
          block(pen, g, [0, 2, 0], [2.6, 5, 2.8]);
          var g2 = child(g, [0, 4.4, 0], 0.3, turn * 0.4, Math.sin(t * 0.9) * 0.05);
          block(pen, g2, [0, 1.8, 0], [2.2, 4.4, 2.3]);
          var h = child(g2, [0, 4.4, 0.2], 0.28 + Math.sin(t * 1.1) * 0.04, turn * 0.6, 0);
          block(pen, h, [0, 0.8, 1.1], [2.8, 2.4, 4.0]);
          block(pen, h, [0, 0.3, 4.0], [2.2, 1.3, 2.6]);
          var jaw = child(h, [0, -0.5, 2.0], gape, 0, 0);
          block(pen, jaw, [0, -0.3, 1.8], [2.0, 0.7, 3.8]);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(h, 'box', [s * 1.44, 1.3, 1.9], [0.14, 0.7, 0.7], INK);
            pen.part(h, 'box', [s * 0.8, 2.6, -0.2], [0.36, 1.9, 0.36], INK, { rx: -0.6 });
            pen.part(h, 'box', [s * 1.9, 0.9, -0.7], [1.3, 1.7, 0.2], CORAL, { ry: s * 0.6 });
            for (var q = 0; q < 3; q++) pen.part(h, 'box', [s * 0.86, -0.5, 3.3 + q * 0.7], [0.2, 0.5, 0.2], '#ffffff');
          }
          // a comb down its back, three humps, the tail
          for (var k = 0; k < 3; k++) {
            var y = Math.sin(t * 1.6 - k * 1.2) * 1.0;
            var hf = child(f, [Math.sin(k * 0.9) * 1.2 * side, y, -3.6 - k * 4.6], Math.cos(t * 1.6 - k * 1.2) * 0.16, 0, 0);
            block(pen, hf, [0, 0, 0], [3.0 - k * 0.4, 3.6 - k * 0.5, 3.6]);
            pen.part(hf, 'box', [0, 2.3 - k * 0.3, 0], [0.24, 1.4, 1.5], CORAL, { rx: 0.7 });
          }
          var tl = child(f, [1.6 * side, 0.6, -17], 0.6 + Math.sin(t * 1.6) * 0.15, 0, 0);
          block(pen, tl, [0, 1.2, 0], [0.9, 3.4, 0.9]);
          block(pen, tl, [0, 3.4, 0], [2.6, 1.6, 0.4], CORAL);
          // rings of smoke, politely
          for (var m = 0; m < 3; m++) {
            var u = mod(t * 0.3 + m / 3, 1), nose = point(h, [0, 0.8, 5.6 + u * 4]), sz = 0.8 + u * 2.4;
            pen.part({ p: [nose[0], nose[1] + u * 3, nose[2]], r: h.r, s: 1 }, 'torus', [0, 0, 0], [sz, 0.5, sz], INK, { rx: PI / 2, a: 0.5 * (1 - u) });
          }
        }
      };
    });

    /* Brass dividers as tall as a mast, walking along the top of the map a
       step at a time: one point down, the other swung over it. */
    Rigs.register('iw_dividers', function (spec, ctx) {
      var W = spec.w || 260, STEP = 15, LEG = 26, tickAt = 0;
      return {
        radius: W, at: spec.p,
        draw: function (pen, t) {
          var pace = 1.5, n = Math.floor(W / STEP), k = mod(t / pace, n * 2), i = Math.floor(k), u = smooth(clamp((k - i) * 1.35, 0, 1));
          var back = i >= n, at = back ? 2 * n - i : i, d = back ? -1 : 1;
          var x0 = spec.p[0] - W / 2 + at * STEP;                       // the point that is down
          var ang = PI * u, z = spec.p[2];
          var q = [x0 - Math.cos(ang) * STEP * d, spec.p[1] + Math.sin(ang) * 7, z + Math.sin(ang) * 1.5 * (i % 2 ? 1 : -1)];
          var a = [x0, spec.p[1] - 1.5, z], top = [(a[0] + q[0]) / 2, spec.p[1] + Math.sqrt(LEG * LEG - STEP * STEP / 4) + Math.sin(ang) * 2.6, z];
          [a, q].forEach(function (p, j) {
            var knee = v3(top, p, 0.6);
            pen.rod(top, knee, 1.3, GOLD, { m: 'metal' }, 'box');
            pen.rod(knee, p, 0.6, '#5a5f66', { m: 'metal' });
            pen.part(frame(knee, 0, 1), 'cyl', [0, 0, 0], [1.6, 1.0, 1.6], '#b88a2a', { m: 'metal', rx: PI / 2 });
            void j;
          });
          pen.part(frame(top, 0, 1), 'cyl', [0, 0, 0], [3.4, 1.5, 3.4], GOLD, { m: 'metal', rx: PI / 2 });
          pen.part(frame(top, 0, 1), 'cyl', [0, 2.6, 0], [0.9, 3.6, 0.9], '#b88a2a', { m: 'metal' });
          pen.part(frame(a, 0, 1), 'torus', [0, 1.7, 0], [2 + (1 - u) * 3, 0.2, 2 + (1 - u) * 3], INK, { a: 0.5 * u + 0.1 });
          if (u > 0.97 && t - tickAt > 0.8 && near(ctx, a, 50) && ctx.sound) { tickAt = t; ctx.sound('pb_inkwell_tick', a, 0.3); }
        }
      };
    });

    /* Out on the margin there is an islet nobody is happy with: a rubber goes
       backwards and forwards over it until it has gone; a pencil comes and
       puts it back, in a slightly different place. */
    Rigs.register('iw_eraser', function (spec) {
      return {
        radius: 260,
        draw: function (pen, t) {
          var c = mod(t, 30), i = Math.floor(t / 30), dx = (hash(i) - 0.5) * 14, f = frame([spec.p[0] + dx, spec.p[1], spec.p[2]], 0, 1);
          var here = c < 12 ? 1 : (c < 19 ? 1 - (c - 12) / 7 : (c < 21 ? 0 : (c < 28 ? (c - 21) / 7 : 1)));
          var a = Math.max(0.04, here);
          if (here > 0.02) {
            pen.part(f, 'box', [0, 0.7, 0], [18, 1.4, 11], '#e6da8c', { a: a });
            pen.part(f, 'box', [-1, 2.4, -0.6], [12, 2.0, 7], '#a8cf78', { a: a });
            pen.part(f, 'box', [-2, 5.0, -1], [6, 3.2, 4], '#d99256', { a: a });
            pen.part(f, 'box', [5, 5.6, 1], [0.8, 7, 0.8], '#a8734a', { a: a });
            pen.part(f, 'box', [5, 9.6, 1], [5, 1.6, 4], LEAF, { a: a });
          }
          if (c > 11 && c < 20) {                                       // the rubber
            var k = clamp((c - 11) * 2, 0, 1) * clamp((20 - c) * 2, 0, 1), s = Math.sin(t * 9) * 9;
            var e = child(f, [s, 9 + (1 - k) * 30, Math.sin(t * 2.3) * 3], 0, 0.3, Math.cos(t * 9) * 0.14 + 0.3);
            pen.part(e, 'box', [0, 3, 0], [16, 9, 10], '#f4f1ea');
            pen.part(e, 'box', [4, 3, 0], [8.4, 9.2, 10.2], '#3a7bd0');
            for (var m = 0; m < 7; m++) {
              var u = mod(t * 1.3 + m / 7, 1);
              pen.part(f, 'box', [s + (hash(m) - 0.5) * 20 * u, 5 + u * 5 - u * u * 11, 7 + u * 6], [1.2, 0.4, 0.5], '#d8c8c8', { ry: m });
            }
          }
          if (c > 21 && c < 28) {                                       // the pencil
            var w = (c - 21) / 7 * TAU * 3, p = point(f, [Math.cos(w) * 9, 1.6, Math.sin(w) * 5.4]), d = unit([0.4, 0.9, -0.3]);
            pen.rod(p, along(p, d, 3), 1.0, '#3a3a40', null, 'cone');
            pen.rod(along(p, d, 2.4), along(p, d, 7), 2.4, '#ecd0a0');
            pen.rod(along(p, d, 7), along(p, d, 52), 3.0, '#f2bf34', null, 'box');
            pen.rod(along(p, d, 52), along(p, d, 58), 3.2, '#e8707a');
          }
        }
      };
    });

    /* The voyage: a ship that is only its outline, following the red dots
       across the bare part of the sea to the X at the end of them -- where
       there is nothing at all, so it goes back and starts again. */
    Rigs.register('iw_voyage', function (spec) {
      var side = spec.side || 1;
      function at(k) { return [spec.p[0] + side * (118 + k * 3.4), spec.p[2] + 40 + 14 * Math.sin(k * 0.5) + k * 1.6]; }
      return {
        radius: 90, at: [spec.p[0] + side * 142, spec.p[1], spec.p[2] + 55],
        draw: function (pen, t) {
          if (!pen.near) return;
          var c = mod(t * 0.32 + side, 16), k = Math.min(13.4, c), a = at(k), b = at(k + 0.1), yaw = Math.atan2(b[0] - a[0], b[1] - a[1]);
          var fade = clamp(Math.min(c * 1.5, (16 - c) * 1.2), 0, 1);
          if (fade <= 0.02) return;
          var f = child(frame([a[0], spec.p[1] + 0.3, a[1]], yaw, 1.5), [0, 0, 0], Math.sin(t * 1.7) * 0.06, PI / 2, Math.sin(t * 1.3) * 0.05);
          sketch(pen, f, [[[-3, 1.5], [-2.2, 0], [2.4, 0], [3.4, 1.7], [-3, 1.5]], [[-1.4, 1.5], [-1.4, 6]], [[1.2, 1.6], [1.2, 5.4]],
                          [[-2.8, 2.4], [-2.2, 4], [-2.7, 5.4], [0, 5.4], [0.4, 4], [-0.1, 2.4], [-2.8, 2.4]],
                          [[0.4, 2.4], [0.8, 3.6], [0.4, 4.8], [2.4, 4.8], [2.8, 3.6], [2.4, 2.4], [0.4, 2.4]],
                          [[-1.4, 6], [-0.2, 6.4], [-1.4, 6.8]], [[3.4, 1.7], [4.8, 2.6]]], INK, 0.16, t, 3);
          if (c > 13.4) sketch(pen, child(f, [0.6, 9, 0], 0, 0, 0), [[[0, 1.6], [0.5, 2.2], [1.1, 1.6], [0.6, 1], [0.6, 0.4]], [[0.6, 0], [0.6, 0.1]]], RED, 0.2, t, 5);
        }
      };
    });

    /* The needle of the compass rose.  It has no time for north: it points at
       the nearest X there is to dig. */
    Rigs.register('iw_needle', function (spec, ctx) {
      var a = 0, v = 0, last = null;
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          var dt = last === null ? 0 : clamp(t - last, 0, 0.05);
          last = t;
          var want = Math.sin(t * 0.21) * 2.2, best = 1e9;
          (Q.live || []).forEach(function (i) {
            var d = (Q.digs || [])[i];
            if (!d) return;
            var n = Math.hypot(d.p[0] - spec.p[0], d.p[2] - spec.p[2]);
            if (n < best) { best = n; want = Math.atan2(d.p[0] - spec.p[0], d.p[2] - spec.p[2]); }
          });
          v += (wrap(want - a) * 9 - v * 2.6) * dt; a += v * dt;        // it swings past, and settles
          var f = child(frame(spec.p, a, 1), [0, 0, 0], Math.sin(t * 2.1) * 0.02, 0, Math.sin(t * 1.7) * 0.02);
          pen.part(f, 'cone', [0, 0.2, 2.7], [1.3, 5.4, 0.36], RED, { rx: PI / 2 });
          pen.part(f, 'cone', [0, 0.2, -2.2], [1.3, 4.4, 0.36], INK, { rx: -PI / 2 });
          pen.part(f, 'cyl', [0, 0.36, 0], [1.2, 0.4, 1.2], GOLD, { m: 'metal' });
          void ctx;
        }
      };
    });

    /* Every so often a crumb: a shadow first, then something the size of a
       cottage, end over end, into the sea. */
    Rigs.register('iw_crumbs', function (spec, ctx) {
      var EVERY = 19, thudAt = 0;
      return {
        radius: 260,
        draw: function (pen, t) {
          var i = Math.floor(t / EVERY), c = mod(t, EVERY), s = i % 2 ? 1 : -1;
          var x = spec.p[0] + s * (124 + hash(i * 1.9) * 36), z = spec.p[2] - 40 + hash(i * 4.3) * 150, w = spec.p[1], size = 3 + hash(i) * 2.4;
          if (c < 2.6) {
            var u = c / 2.6, y = w + 130 * (1 - u * u);
            pen.part(frame([x, w + 0.05, z], 0, 1), 'cyl', [0, 0, 0], [size * (0.5 + u), 0.05, size * (0.5 + u)], INK, { a: 0.3 * u });
            var f = child(frame([x, y, z], t * 2, 1), [0, 0, 0], t * 3.1, 0, t * 1.7);
            pen.part(f, 'box', [0, 0, 0], [size, size * 0.8, size * 0.9], '#ecd0a0');
            pen.part(f, 'box', [0.2 * size, size * 0.42, 0], [size * 0.8, size * 0.3, size * 0.7], '#b8793e');
          } else if (c < 9) {
            var k = c - 2.6, sink = clamp((k - 3) / 3, 0, 1), bob = Math.sin(k * 3) * 0.3 * Math.exp(-k * 0.5);
            var g = child(frame([x, w + 0.1 + bob - sink * 3, z], 1, 1), [0, 0, 0], 0.2, 0, 0.3);
            pen.part(g, 'box', [0, 0, 0], [size, size * 0.8, size * 0.9], '#e2c490');
            pen.part(g, 'box', [0.2 * size, size * 0.42, 0], [size * 0.8, size * 0.3, size * 0.7], '#a86c34');
            for (var r = 0; r < 3; r++) {
              var q = k * 7 - r * 3;
              if (q > 0 && q < 26) pen.part(frame([x, w + 0.08, z], 0, 1), 'torus', [0, 0, 0], [q * 2, 0.24, q * 2], INK, { a: 0.4 * (1 - q / 26) });
            }
            if (k < 0.2 && t - thudAt > 5) { thudAt = t; if (near(ctx, [x, w, z], 80) && ctx.sound) ctx.sound('pb_inkwell_plop', [x, w, z], 0.5); }
          }
        }
      };
    });

    /* Dust in the candlelight: motes as big as your hand, going nowhere,
       wherever you happen to be. */
    Rigs.register('iw_motes', function (spec, ctx) {
      var n = spec.n || 34, R = 34;
      return {
        radius: 400, at: spec.p,
        draw: function (pen, t) {
          var e = pen.eye;
          if (!e) return;
          for (var i = 0; i < n; i++) {
            var x = mod(hash(i * 1.1) * 2 * R + Math.sin(t * 0.21 + i) * 3 + t * 0.35 - e[0], 2 * R) - R;
            var y = mod(hash(i * 2.3) * 24 + Math.sin(t * 0.33 + i * 1.7) * 1.6 + t * 0.12 - e[1], 24) - 9;
            var z = mod(hash(i * 3.7) * 2 * R + Math.cos(t * 0.17 + i) * 3 - e[2], 2 * R) - R;
            var d = Math.sqrt(x * x + y * y + z * z), a = clamp((R - d) / 12, 0, 1) * clamp((d - 3) / 4, 0, 1) * (0.5 + 0.5 * Math.sin(t * 1.3 + i * 2));
            if (a < 0.04) continue;
            pen.part(frame([e[0] + x, e[1] + y, e[2] + z], t * 0.6 + i, 1), 'box', [0, 0, 0], [0.16, 0.16, 0.04], '#fff0c0', { m: 'neon', a: a * 0.7, rx: t * 0.7 + i });
          }
          void ctx;
        }
      };
    });

    // ===================================================== the Blank Spaces
    /* The doodles on the walls.  ``kind``:
         duel    two stick pirates at it with cutlasses, neither ever winning
         horse   a horse going at full stretch and getting nowhere
         ship    a ship on a wave, up and down
         fish    a fish swimming the length of the wall
         clock   a clock with no idea
         sun     a sun with a face that shuts its eyes at you
         door    a door that is only drawn, and what keeps opening it
         plank   somebody walking the plank, over and over
         mop     somebody with a mop, at the edge of the ink
         run     somebody else, going the other way */
    Rigs.register('iw_doodles', function (spec, ctx) {
      var kind = spec.what || 'duel', w = spec.len || 20, seed = spec.seed || 0, s = spec.s || 1, col = spec.colour || INK;
      return {
        radius: 36,
        draw: function (pen, t) {
          if (!pen.near || !near(ctx, spec.p, 64)) return;
          var f = frame(spec.p, spec.yaw || 0, 1), L = 0.15 * s, k, u, i;
          if (kind === 'duel') {
            var c = mod(t * 1.3, 4), lunge = c < 2 ? Math.sin(c * PI / 2) : 0, back = c >= 2 ? Math.sin((c - 2) * PI / 2) : 0;
            sketch(pen, f, stick(-2.6 * s + lunge * 1.1 - back * 0.7, 0, s, { hat: 1, lean: 0.12 + lunge * 0.3 - back * 0.25, way: 1, ra: 1.2 + lunge * 0.4, re: 0.3, blade: 0.9 - lunge * 0.2 + Math.sin(t * 9) * 0.1, la: -1.9, le: -0.6, rl: 0.5 + lunge * 0.4, ll: -0.4 }), col, L, t, seed);
            sketch(pen, f, stick(2.6 * s + lunge * 0.6 - back * 1.1, 0, s, { hat: 1, lean: -0.12 + lunge * 0.2 - back * 0.3, way: -1, la: -1.2 - back * 0.4, le: -0.3, blade: -0.9 + back * 0.2 - Math.sin(t * 8) * 0.1, ra: 1.9, re: 0.6, ll: -0.5 - back * 0.4, rl: 0.4 }), RED, L, t, seed + 9);
            if ((c > 0.8 && c < 1.2) || (c > 2.8 && c < 3.2)) {
              for (i = 0; i < 6; i++) { u = i * TAU / 6 + 0.3; sketch(pen, f, [[[Math.cos(u) * 0.5 * s, 4.4 * s + Math.sin(u) * 0.5 * s], [Math.cos(u) * 1.2 * s, 4.4 * s + Math.sin(u) * 1.2 * s]]], '#e8a020', L, t, i); }
            }
          } else if (kind === 'horse') {
            u = t * 9;
            var gal = Math.sin(u) * 0.35, hx = Math.sin(t * 0.5) * w * 0.32, by = 3.2 * s + gal * s;
            var run = [[[hx - 2.2 * s, by], [hx + 1.8 * s, by + 0.2 * s], [hx + 2.0 * s, by + 1.4 * s], [hx - 2.0 * s, by + 1.5 * s], [hx - 2.2 * s, by]],
                       [[hx + 1.9 * s, by + 1.4 * s], [hx + 3.2 * s, by + 3.0 * s], [hx + 4.4 * s, by + 2.5 * s], [hx + 4.2 * s, by + 1.9 * s], [hx + 3.0 * s, by + 2.0 * s], [hx + 2.2 * s, by + 0.6 * s]],
                       [[hx - 2.1 * s, by + 1.3 * s], [hx - 3.4 * s, by + 1.8 * s + Math.sin(t * 7) * 0.3], [hx - 4.4 * s, by + 0.9 * s]], ring(hx + 3.6 * s, by + 2.6 * s, 0.12 * s, 4)];
            for (i = 0; i < 4; i++) {
              var a1 = Math.sin(u + i * 1.6) * 0.95, a2 = a1 + Math.max(0, Math.cos(u + i * 1.6)) * (i < 2 ? -1.1 : 1.1), lx = hx + (i < 2 ? -1.8 : 1.5) * s;
              run.push([[lx, by], [lx + Math.sin(a1) * 1.5 * s, by - Math.cos(a1) * 1.5 * s], [lx + Math.sin(a1) * 1.5 * s + Math.sin(a2) * 1.5 * s, by - Math.cos(a1) * 1.5 * s - Math.cos(a2) * 1.5 * s]]);
            }
            sketch(pen, f, run, col, L, t, seed);
            for (i = 0; i < 5; i++) { k = mod(-t * 9 + i * 5, w); sketch(pen, f, [[[k - w / 2, 0.2], [k - w / 2 + 1.6, 0.2]]], PENCIL, L, t, i); }
          } else if (kind === 'ship') {
            var roll = Math.sin(t * 0.9) * 0.16, g = child(f, [Math.sin(t * 0.23) * w * 0.3, 2.6 * s + Math.sin(t * 1.2) * 0.4, 0], 0, 0, roll, s);
            sketch(pen, g, [[[-3.6, 1.4], [-2.6, -0.6], [2.4, -0.6], [3.8, 1.6], [2.6, 1.1], [-2.4, 1.0], [-3.6, 1.4]], [[-1.4, 1], [-1.4, 6.4]], [[1.2, 1], [1.2, 5.8]],
                             [[-2.9, 2], [-2.4, 3.6], [-2.9, 5.4], [0, 5.4], [0.5, 3.6], [0, 2], [-2.9, 2]], [[0.4, 2], [0.8, 3.4], [0.4, 4.8], [2.6, 4.8], [3, 3.4], [2.6, 2], [0.4, 2]]], col, 0.15, t, seed);
            sketch(pen, g, [[[-1.4, 6.4], [-0.2, 6.6 + Math.sin(t * 5) * 0.2], [-0.2, 7.3 + Math.sin(t * 5) * 0.2], [-1.4, 7.2]]], RED, 0.15, t, seed + 1);
            var sea = [];
            for (i = 0; i <= 18; i++) sea.push([-w / 2 + i * w / 18, 1.5 * s + Math.sin(i * 0.9 - t * 1.6) * 0.5]);
            sketch(pen, f, [sea], '#2f8f8a', L * 1.2, t, seed + 2);
          } else if (kind === 'fish') {
            u = mod(t * 1.6 + seed * 3, w * 2); var dirn = u < w ? 1 : -1, fx = (u < w ? u : w * 2 - u) - w / 2, wag = Math.sin(t * 8) * 0.35;
            var F = child(f, [fx, 0, 0], 0, dirn > 0 ? 0 : 0, 0);
            var m = function (x, y) { return [x * dirn * s, y * s + Math.sin(t * 1.3) * 0.6]; };
            sketch(pen, F, [[m(2.2, 0), m(1.1, 0.9), m(-0.6, 0.8), m(-1.8, 0), m(-0.6, -0.8), m(1.1, -0.9), m(2.2, 0)], [m(-1.7, 0), m(-2.9, 0.9 + wag), m(-2.5, 0), m(-2.9, -0.9 + wag), m(-1.7, 0)],
                            [m(0.6, 0.8), m(0.4, 0), m(0.6, -0.8)], [m(1.5, 0.3), m(1.55, 0.34)]], spec.colour || CORAL, L, t, seed);
            for (i = 0; i < 3; i++) { k = mod(t * 0.6 + i / 3, 1); sketch(pen, F, [ring((2.6 + i * 0.3) * dirn * s, 0.6 + k * 3, 0.16 + k * 0.16, 5)], PENCIL, L * 0.7, t, i); }
          } else if (kind === 'clock') {
            var hh = -t * 0.9, mm = t * 2.4 + Math.sin(t * 3) * 0.6;
            sketch(pen, f, [ring(0, 0, 2.6 * s, 18), [[0, 0], [Math.sin(mm) * 2.1 * s, Math.cos(mm) * 2.1 * s]], [[0, 0], [Math.sin(hh) * 1.3 * s, Math.cos(hh) * 1.3 * s]]], col, L * 1.2, t, seed);
            for (i = 0; i < 12; i++) { u = i * TAU / 12; sketch(pen, f, [[[Math.sin(u) * 2.1 * s, Math.cos(u) * 2.1 * s], [Math.sin(u) * 2.4 * s, Math.cos(u) * 2.4 * s]]], i % 3 ? PENCIL : RED, L, t, i); }
          } else if (kind === 'sun') {
            var shy = near(ctx, spec.p, 16);
            sketch(pen, f, [ring(0, 0, 1.7 * s, 14)], '#e8a020', L * 1.4, t, seed);
            for (i = 0; i < 10; i++) { u = i * TAU / 10 + Math.sin(t * 0.7) * 0.2; k = 2.9 + (i % 2) * 0.6 + Math.sin(t * 3 + i) * 0.2; sketch(pen, f, [[[Math.cos(u) * 2.1 * s, Math.sin(u) * 2.1 * s], [Math.cos(u) * k * s, Math.sin(u) * k * s]]], '#e8a020', L * 1.2, t, i); }
            [-0.6, 0.6].forEach(function (e) { sketch(pen, f, shy ? [[[e * s - 0.3 * s, 0.4 * s], [e * s, 0.25 * s], [e * s + 0.3 * s, 0.4 * s]]] : [ring(e * s, 0.4 * s, 0.16 * s, 6)], col, L, t, seed); });
            sketch(pen, f, [[[-0.7 * s, -0.4 * s], [0, -0.8 * s], [0.7 * s, -0.4 * s]]], col, L, t, seed + 4);
          } else if (kind === 'door') {
            c = mod(t, 9); u = c < 2 ? 0 : (c < 3 ? smooth(c - 2) : (c < 5.4 ? 1 : (c < 5.9 ? 1 - smooth((c - 5.4) * 2) : 0)));
            sketch(pen, f, [[[-2.4, 0], [-2.4, 7.6], [2.4, 7.6], [2.4, 0]]], col, L * 1.3, t, seed);
            var x2 = 2.2 - 4.4 * (1 - u * 0.62), lift = u * 0.5;
            sketch(pen, f, [[[2.2, 0.1], [2.2, 7.4], [x2, 7.4 + lift], [x2, -lift + 0.1], [2.2, 0.1]], ring(x2 + 0.5, 3.6, 0.22, 6)], col, L, t, seed + 1);
            if (u > 0.4) { sketch(pen, f, [ring(-0.9 - (u - 0.4), 4.2, 0.34, 7), ring(0.1 - (u - 0.4), 4.2, 0.34, 7)], RED, L, t, 2); sketch(pen, f, [[[-1.3 - (u - 0.4), 3.2], [-0.4 - (u - 0.4), 2.8], [0.4 - (u - 0.4), 3.2]]], RED, L, t, 3); }
          } else if (kind === 'mop') {
            // somebody doing something about the ink, and the ink
            c = Math.sin(t * 3.2); var mx = 0.6 + c * 1.1;
            sketch(pen, f, stick(-1.6, 0, s, { lean: 0.16 + c * 0.05, la: 1.1 + c * 0.24, le: 0.3, ra: 1.3 + c * 0.24, re: 0.2, ll: -0.3, rl: 0.34 }), col, L, t, seed);
            sketch(pen, f, [[[-0.5 + c * 0.2, 3.9 * s], [mx, 0.5]], [[mx - 0.5, 0.5], [mx + 0.5, 0.5]], [[mx - 0.4, 0.5], [mx - 0.6, 0]], [[mx, 0.5], [mx, 0]], [[mx + 0.4, 0.5], [mx + 0.6, 0]]], col, L, t, seed + 1);
            sketch(pen, f, [[[-4.2, 0], [-4.4, 1.3], [-2.9, 1.3], [-3.1, 0], [-4.2, 0]], [[-4.4, 1.3], [-3.65, 2.1], [-2.9, 1.3]]], '#2f8f8a', L, t, seed + 2);
            for (i = 0; i < 4; i++) { k = mod(t * 1.1 + i / 4, 1); sketch(pen, f, [ring(mx + 0.8 + k * 1.2, 0.3 + k * (1.4 + i * 0.3) - k * k * 1.5, 0.14, 4)], col, L * 0.8, t, i); }
          } else if (kind === 'run') {
            // somebody who has seen it, and would sooner not
            u = t * 8; c = mod(t * 0.6, 1);
            sketch(pen, f, stick(1.2 + Math.sin(t * 0.8) * 1.6, Math.abs(Math.sin(u)) * 0.3, s, { hat: 1, lean: 0.34, la: -2.5, ra: 2.3 + Math.sin(u) * 0.3, le: 0.5, re: -0.5, ll: Math.sin(u) * 1.0, rl: -Math.sin(u) * 1.0 }), RED, L, t, seed);
            sketch(pen, f, [[[3.4 + Math.sin(t * 0.8) * 1.6, 6.2 * s], [3.3 + Math.sin(t * 0.8) * 1.6, 5.2 * s]], [[3.26 + Math.sin(t * 0.8) * 1.6, 4.9 * s], [3.25 + Math.sin(t * 0.8) * 1.6, 4.7 * s]]], RED, L * 1.3, t, seed + 1);
            for (i = 0; i < 3; i++) { k = mod(-t * 7 + i * 3, 9); sketch(pen, f, [[[k - 5, 0.3 + i * 0.9], [k - 3.8, 0.3 + i * 0.9]]], PENCIL, L, t, i); }
            void c;
          } else {
            c = mod(t, 8); u = clamp(c / 4, 0, 1); var drop = c > 4.4 ? (c - 4.4) : 0, px2 = -1.6 + u * 5.2, py2 = 5 - drop * drop * 9;
            sketch(pen, f, [[[-w / 2, 4.9], [4.6, 4.9 - (c > 3 && c < 4.6 ? 0.4 : 0)]], [[-w / 2, 4.9], [-w / 2 + 1, 1], [-3, 1], [-2.4, 4.9]]], col, L, t, seed);
            if (py2 > -0.6) sketch(pen, f, stick(px2, Math.max(-3, py2), 0.8 * s, { hat: 1, lean: drop ? 0.5 : -0.05, la: drop ? -2.6 : -0.3, ra: drop ? 2.6 : 0.3, ll: Math.sin(t * 5) * 0.4 * (drop ? 1 : 1 - (u >= 1)), rl: -Math.sin(t * 5) * 0.4 * (drop ? 1 : 1 - (u >= 1)) }), RED, L, t, seed + 1);
            var se = [];
            for (i = 0; i <= 12; i++) se.push([i * 0.8 - 1.6, 0.4 + Math.sin(i * 1.1 - t * 2) * 0.25]);
            sketch(pen, f, [se], '#2f8f8a', L, t, seed + 2);
            sketch(pen, f, [[[1 + Math.sin(t) * 2, 0.5], [1.7 + Math.sin(t) * 2, 1.7], [2.2 + Math.sin(t) * 2, 0.5]]], INK, L, t, seed + 3);
          }
        }
      };
    });

    /* The sails of a mill somebody has drawn: a frame and a few lines across
       it, and the wind does not know the difference. */
    Rigs.register('iw_mill', function (spec) {
      var side = spec.side || 1;
      return {
        radius: 12,
        draw: function (pen, t) {
          var hub = frame(spec.p, PI, 1), a = (t * 0.55 + side) * side + Math.sin(t * 0.4) * 0.2;
          pen.part(hub, 'box', [0, 0, 0.1], [0.7, 0.7, 0.5], INK);
          for (var i = 0; i < 4; i++) {
            var f = child(hub, [0, 0, 0.36], 0, 0, a + i * PI / 2);
            pen.part(f, 'box', [0, 2.3, 0], [0.18, 4.4, 0.16], INK);
            pen.part(f, 'box', [0.75, 2.8, -0.03], [1.3, 3.2, 0.06], '#fefcf5');
            pen.part(f, 'box', [1.4, 2.8, 0], [0.12, 3.3, 0.12], INK);
            for (var k = 0; k < 4; k++) pen.part(f, 'box', [0.75, 1.2 + k * 1.06, 0], [1.36, 0.1, 0.11], INK);
          }
        }
      };
    });

    /* The fountain in the square: water, as far as a pen can do it. */
    Rigs.register('iw_fountain', function (spec, ctx) {
      return {
        radius: 10,
        draw: function (pen, t) {
          if (!pen.near || !near(ctx, spec.p, 90)) return;
          for (var i = 0; i < 5; i++) {
            var f = frame(spec.p, i * TAU / 5 + 0.3, 1), u = mod(t * 1.2 + i * 0.37, 1);
            sketch(pen, f, [[[0, 0], [0.28, 0.9], [0.7, 1.25], [1.15, 0.8], [1.45, -0.6], [1.6, -3.6]]], '#2f8f8a', 0.13, t, i);
            var x = u * 1.6, y = 0.2 + u * 3.4 - u * u * 7.2;
            pen.part(f, 'box', [x, y, 0], [0.24, 0.24, 0.24], '#ffffff', { rz: t * 4 });
          }
          for (var k = 0; k < 2; k++) { var q = mod(t * 0.7 + k / 2, 1); pen.part(frame([spec.p[0], spec.p[1] - 3.8, spec.p[2]], 0, 1), 'torus', [0, 0, 0], [0.8 + q * 2.8, 0.14, 0.8 + q * 2.8], '#2f8f8a', { a: 0.8 * (1 - q) }); }
        }
      };
    });

    /* The same hand, in chalk on black. */
    Rigs.register('iw_chalk', function (spec, ctx) {
      var kind = spec.what || 'crew', seed = spec.seed || 0;
      return {
        radius: 36,
        draw: function (pen, t) {
          if (!pen.near || !near(ctx, spec.p, 60)) return;
          var f = frame(spec.p, spec.yaw || 0, 1), C = '#f4ecd8', G = '#ffce56', i, u;
          if (kind === 'crew') {                                        // a file of them with a chest between two
            for (i = 0; i < 5; i++) {
              u = t * 4 + i * 1.3;
              sketch(pen, f, stick(-8 + i * 3.6 + Math.sin(t * 0.4) * 1.2, Math.abs(Math.sin(u)) * 0.2, 0.95, { hat: i % 2, ll: Math.sin(u) * 0.5, rl: -Math.sin(u) * 0.5, la: -0.4 - (i === 2 ? 0.9 : 0), ra: 0.4 + (i === 1 ? 0.9 : 0), lean: 0.08 }), C, 0.15, t, i + seed);
            }
            u = -2.6 + Math.sin(t * 0.4) * 1.2;
            sketch(pen, f, [[[u - 0.9, 1.6], [u + 0.9, 1.6], [u + 0.9, 2.8], [u, 3.3], [u - 0.9, 2.8], [u - 0.9, 1.6]], [[u - 0.9, 2.4], [u + 0.9, 2.4]]], G, 0.15, t, 7);
          } else if (kind === 'stars') {                                // the sky they steered by
            var pts = [[-6, 1], [-4, 3.4], [-1.6, 2.6], [0.4, 5], [3.2, 4.2], [4.6, 1.6], [6.8, 3]];
            sketch(pen, f, [pts], '#8a84a0', 0.08, t, seed);
            pts.forEach(function (p, k) { var r = 0.34 + 0.12 * Math.sin(t * 3 + k * 2); sketch(pen, f, [[[p[0] - r, p[1]], [p[0] + r, p[1]]], [[p[0], p[1] - r], [p[0], p[1] + r]], [[p[0] - r * 0.6, p[1] - r * 0.6], [p[0] + r * 0.6, p[1] + r * 0.6]]], G, 0.1, t, k); });
          } else {                                                      // a hand, and the X it is pointing at
            sketch(pen, f, [[[-3, 1], [-0.4, 1.2], [1.8, 1.3], [1.8, 1.8], [-0.2, 1.9], [0.1, 2.6], [-0.5, 2.8], [-1.2, 2], [-3, 2.2]]], C, 0.15, t, seed);
            u = 1 + 0.12 * Math.sin(t * 4);
            sketch(pen, f, [[[3 - 0.7 * u, 0.8], [3 + 0.7 * u, 2.2]], [[3 - 0.7 * u, 2.2], [3 + 0.7 * u, 0.8]]], '#ff6a5a', 0.2, t, 2);
          }
        }
      };
    });

    /* Something lives in the ink.  All there is of it is eyes: they open in
       the black when nobody is close, follow whoever is about, blink, and are
       not there when you get to them. */
    Rigs.register('iw_eyes', function (spec, ctx) {
      var pts = spec.pts || [], shut = pts.map(function () { return 1; }), last = null;
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1), e = pen.eye;
          last = t;
          for (var i = 0; i < pts.length; i++) {
            var q = pts[i], f = frame([spec.p[0] + q[0], q[1], spec.p[2] + q[2]], q[3], q[4] || 1);
            var l = Rigs.local(f, sub(e, f.p)), d = Math.hypot(l[0], l[1], l[2]) * (q[4] || 1);
            var wake = d > 8 && l[2] > 0 && mod(t * 0.07 + hash(i * 3.3), 1) < 0.78;
            shut[i] = ease(shut[i], wake ? 0 : 1, wake ? 3 : 9, dt);
            var open = (1 - shut[i]) * (mod(t + hash(i) * 9, 3.7) < 0.14 ? 0.12 : 1);
            if (open < 0.06) continue;
            var n = Math.max(0.1, Math.hypot(l[0], l[1], l[2])), lx = clamp(l[0] / n, -1, 1) * 0.17, ly = clamp(l[1] / n, -1, 1) * 0.16;
            for (var s = -1; s <= 1; s += 2) {
              pen.part(f, 'cyl', [s * 0.46, 0, 0.04], [0.76, 0.08, 0.92 * open], '#fffdf2', { rx: PI / 2, m: 'neon' });
              pen.part(f, 'cyl', [s * 0.46 + lx, ly * open, 0.08], [0.36, 0.08, 0.42 * open], '#14121b', { rx: PI / 2 });
            }
          }
          void ctx;
        }
      };
    });

    /* The crater emptying into the gallery: a rope of ink out of the dome,
       straight down into the pool, and what it does when it gets there. */
    Rigs.register('iw_inkfall', function (spec) {
      var top = spec.top || 17, low = spec.low || 1, lake = spec.lake || 22;
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var k = 0; k < 7; k++) {
            var u = mod(t * 1.5 + k / 7, 1), y = lerp(top, low, u * u), n = 1.6 + u * 2.6;
            pen.part(frame([spec.p[0] + Math.sin(t * 3 + k) * 0.12, y, spec.p[2] + Math.cos(t * 2.6 + k) * 0.12], 0, 1), 'cyl', [0, 0, 0], [0.9 - u * 0.3, n, 0.9 - u * 0.3], '#100e16');
          }
          pen.rod([spec.p[0], top, spec.p[2]], [spec.p[0], low, spec.p[2]], 0.5, '#15131c');
          for (var r = 0; r < 4; r++) {
            var q = mod(t * 0.7 + r / 4, 1);
            pen.part(frame([spec.p[0], low + 0.03, spec.p[2]], 0, 1), 'torus', [0, 0, 0], [1 + q * 7, 0.2, 1 + q * 7], '#6a6478', { a: 0.7 * (1 - q) });
          }
          for (var d = 0; d < 6; d++) {
            var e = mod(t * 1.7 + d / 6, 1), a = d * 1.05 + Math.floor(t * 1.7 + d / 6) * 2.1;
            pen.part(frame([spec.p[0] + Math.cos(a) * e * 2.2, low + e * 2.4 - e * e * 2.6, spec.p[2] + Math.sin(a) * e * 2.2], 0, 1), 'sph', [0, 0, 0], [0.24, 0.24, 0.24], '#100e16');
          }
          // up top it goes round and round before it goes down
          for (var s = 0; s < 3; s++) {
            var w = 3 + s * 3.4;
            pen.part(child(frame([spec.p[0], lake + 0.04, spec.p[2]], t * (1.6 - s * 0.4), 1), [0.3, 0, 0], 0, 0, 0), 'torus', [0, 0, 0], [w, 0.12, w * 0.92], '#5a5468', { a: 0.5 });
          }
        }
      };
    });

    /* Runs of ink creeping down the mountain's sides and off the edge of it
       into the folds, a bead at the end of each. */
    Rigs.register('iw_drips', function (spec) {
      var ways = spec.ways || [];
      return {
        radius: 50,
        draw: function (pen, t) {
          if (!pen.near) return;
          ways.forEach(function (w, i) {
            var u = mod(t * 0.09 + hash(i * 3.3), 1), y = lerp(w[1], w[2], u), out = w[4];
            var p = [spec.p[0] + w[0], 0, spec.p[2] + w[3]];
            pen.part(frame([p[0] + out * 0.1, (w[1] + y) / 2, p[2]], 0, 1), 'box', [0, 0, 0], [0.24, w[1] - y, 0.6 + hash(i) * 0.5], '#15131c');
            pen.part(frame([p[0] + out * 0.16, y, p[2]], 0, 1), 'sph', [0, 0, 0], [0.5, 1.5, 1.1], '#15131c');
          });
        }
      };
    });

    // ============================================================ people at work
    /* The press in the hill.  One pulls the bar and the platen comes down on
       the paper; the other rolls ink out on the slab; what has been printed
       -- this map, both halves of it -- hangs drying on two lines. */
    Rigs.register('iw_press', function (spec, ctx) {
      var side = spec.side || 1, y = spec.p[1], thumpAt = 0;
      function X(u) { return spec.p[0] + side * u; }
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near || !near(ctx, spec.p, 70)) return;
          var M = global.Mannequin, Z = spec.p[2], c = mod(t, 5.2);
          var pull = c < 1.3 ? smooth(c / 1.3) : (c < 2.0 ? 1 : (c < 3.4 ? 1 - smooth((c - 2) / 1.4) : 0));
          if (pull > 0.98 && t - thumpAt > 3) { thumpAt = t; if (ctx.sound && near(ctx, spec.p, 34)) ctx.sound('pb_inkwell_press', spec.p, 0.45); }
          var py = y + 5.2 - pull * 1.9;
          pen.part(frame([X(0), py, Z], 0, 1), 'box', [0, 0, 0], [3.4, 0.5, 4.4], '#4a4e56', { m: 'metal' });
          pen.rod([X(0), py, Z], [X(0), y + 7.6, Z], 0.9, '#8a9098', { m: 'metal' });
          var ang = -0.9 + pull * 1.5, bar = [X(0) - side * Math.cos(ang) * 4.4, py + 1.2, Z + Math.sin(ang) * 4.4];
          pen.rod([X(0), py + 1.2, Z], bar, 0.34, '#6a4a2e');
          pen.part(frame([X(0), y + 2.76, Z], 0, 1), 'box', [0, 0, 0], [3.2, 0.06, 4.0], '#ffffff', { dec: c > 2 && c < 4.2 ? 'iw_print' : null, dw: true });
          // the wheel that moves the bed
          var w = frame([X(3.7), y + 3.4, Z], 0, 1);
          for (var k = 0; k < 4; k++) pen.part(child(w, [0, 0, 0], t * 1.2 + k * PI / 4, 0, 0), 'box', [0, 0, 0], [0.24, 5.2, 0.3], '#6a4a2e');
          pen.part(w, 'torus', [0, 0, 0], [6.6, 1.2, 6.6], '#7a5232', { rz: PI / 2 });
          // the sheets on the lines
          for (var l = 0; l < 2; l++) {
            var lz = Z - 6.4 + l * 13.4, a = [X(-12.6), y + 9.0, lz], b = [X(3.6), y + 9.0, lz];
            pen.rod(a, b, 0.08, INK);
            for (var s = 0; s < 5; s++) {
              var sw = Math.sin(t * 1.3 + s * 1.7 + l) * 0.12;
              var sf = child(frame([lerp(a[0], b[0], (s + 0.6) / 5.2), y + 9.0, lz], 0, 1), [0, 0, 0], sw, 0, 0);
              pen.part(sf, 'box', [0, -1.35, 0], [2.3, 2.6, 0.06], '#ffffff', { dec: 'iw_print', dw: true });
              pen.part(sf, 'box', [-0.8, 0, 0], [0.16, 0.4, 0.2], CORAL); pen.part(sf, 'box', [0.8, 0, 0], [0.16, 0.4, 0.2], CORAL);
            }
          }
          if (!M) return;
          // the one at the bar
          var me = [X(-5.6), y, Z + 0.4], fr = frame(me, side > 0 ? PI / 2 : -PI / 2, 1);
          var o = M.merge(M.idle(t, 2), dress({ hat: 'flatcap', hatColour: '#3a4a5a', kit: [{ k: 'apron', c: '#d8c8a0' }] }), { t: t, lean: 0.12 + pull * 0.26, spread: 0.14 });
          o.aimR = aimAt(fr, o, [bar[0], bar[1], bar[2] + 0.2]); o.aimL = aimAt(fr, o, [bar[0], bar[1], bar[2] - 0.3]);
          person(pen, fr, o);
          // the one at the slab, with a roller
          var roll = Math.sin(t * 2.4), slab = [X(-11.9), y + 2.9, Z - 7.2 + roll * 0.8], f2 = frame([X(-9.6), y, Z - 7.2], side > 0 ? -PI / 2 : PI / 2, 1);
          var o2 = M.merge(M.idle(t, 5), dress({ hat: 'bandana', hatColour: CORAL, kit: [{ k: 'apron', c: '#c8b890' }] }), { t: t, lean: 0.24, nod: 0.3 });
          o2.aimR = aimAt(f2, o2, slab); o2.aimL = aimAt(f2, o2, [slab[0], slab[1], slab[2] + side * 0.5]);
          person(pen, f2, o2);
          pen.part(frame(slab, 0, 1), 'cyl', [0, 0, 0], [0.7, 1.7, 0.7], '#2a2830', { rx: PI / 2, ry: 0 });
        }
      };
    });

    /* The Surveyor's model: the whole island on a table, the bridges that are
       standing at this moment, and a pin for everybody on it -- red, blue,
       and one with a gold collar for you. */
    Rigs.register('iw_table', function (spec, ctx) {
      var K = 0.0255, C = spec.c_p || [0, 0, 0];
      var LAND = [[84, 0, 56, 236, 0.10, '#f7f0de'], [86, -78, 46, 66, 0.10, '#bdd77e'], [86, -80, 32, 34, 0.20, '#e5a764'], [86, -80, 14, 14, 0.34, '#b86d42'],
                  [84, 45, 30, 26, 0.20, '#fffdf6'], [84, 45, 16, 13, 0.34, '#ffffff'], [70, 0, 26, 16, 0.34, CORAL], [97, -33, 24, 14, 0.14, '#3a3c44'], [82, 76, 26, 12, 0.24, '#58aee0']];
      return {
        radius: 20,
        draw: function (pen, t) {
          if (!pen.near || !near(ctx, spec.p, 44)) return;
          var f = frame(spec.p, 0, 1), i, s;
          pen.part(f, 'box', [0, 0.03, 0], [9.0, 0.06, 6.3], '#ecdfbd');
          pen.part(f, 'box', [0, 0.05, -1.6], [8.8, 0.06, 3.0], '#86ccc0');
          for (s = -1; s <= 1; s += 2) {
            LAND.forEach(function (q) { pen.part(f, 'box', [s * q[0] * K, 0.06 + q[4] / 2, q[1] * K], [q[2] * K, q[4], q[3] * K], q[5] === CORAL && s < 0 ? TEAL : q[5]); });
            pen.part(f, 'box', [s * 146 * K, 0.2, 0], [15 * K, 0.24, 62 * K], '#5a3a22');
            pen.part(f, 'box', [s * 146 * K, 0.62, 0.1], [0.05, 0.7, 0.3], s > 0 ? '#2a5aa8' : '#b8282a');
            (Q.up || []).forEach(function (p) {
              var z = [-96, -56, 56, 96][p];
              pen.part(f, 'box', [s * 46 * K, 0.18, z * K], [22 * K, 0.05, 8 * K], '#ffffff');
              pen.part(f, 'box', [s * 46 * K, 0.2, z * K], [22 * K, 0.04, 1.6 * K], INK);
            });
            pen.part(f, 'box', [s * 46 * K, 0.31, 0], [28 * K, 0.03, 10 * K], '#ecd994');
          }
          pen.part(f, 'box', [0, 0.11, 0], [72 * K, 0.10, 236 * K], '#fffdf6');
          pen.part(f, 'box', [0, 0.24, 0], [72 * K, 0.28, 64 * K], '#ffffff');
          pen.part(f, 'box', [0, 0.52, -10 * K], [54 * K, 0.3, 6 * K], CORAL);
          pen.part(f, 'box', [0, 0.24, -76 * K], [58 * K, 0.28, 48 * K], '#2b2833');
          pen.part(f, 'box', [0, 0.42, -76 * K], [30 * K, 0.24, 26 * K], '#24212a');
          for (i = 0; i < 10; i++) { var a = i * TAU / 10; pen.part(f, 'box', [Math.cos(a) * 22 * K, 0.18, 86 * K + Math.sin(a) * 22 * K], [0.36, 0.06, 0.16], '#b98a56', { ry: -a + PI / 2 }); }
          // where the quill is
          if (Q.doing) pen.rod(point(f, [(Q.nib[0] - C[0]) * K, 0.3, (Q.nib[2] - C[2]) * K]), point(f, [(Q.nib[0] - C[0]) * K + 0.3, 1.4, (Q.nib[2] - C[2]) * K + 0.4]), 0.06, TEAL);
          // everybody
          players(ctx).forEach(function (pl) {
            var x = (pl.pos[0] - C[0]) * K, z = (pl.pos[2] - C[2]) * K;
            if (Math.abs(x) > 4.6 || Math.abs(z) > 3.4) return;
            var y = 0.12 + clamp(pl.pos[1], 0, 40) * 0.016, bob = pl.me ? Math.abs(Math.sin(t * 3)) * 0.1 : 0;
            pen.rod(point(f, [x, y, z]), point(f, [x, y + 0.62 + bob, z]), 0.035, '#8a9098');
            pen.part(f, 'sph', [x, y + 0.72 + bob, z], [0.24, 0.24, 0.24], pl.team === 'blue' ? '#3a7bd0' : (pl.team === 'red' ? '#d8382e' : '#8a9098'));
            if (pl.me) pen.part(f, 'torus', [x, y + 0.6 + bob, z], [0.34, 0.12, 0.34], GOLD, { m: 'metal' });
          });
        }
      };
    });

    /* On the Surveyor's roof the theodolite on its legs and somebody at it,
       bent to the eyepiece and swinging it round; out on the terrace the
       other one, with the staff, being waved a little to the left. */
    Rigs.register('iw_survey', function (spec, ctx) {
      var side = spec.side || 1, Sp = spec.staff_p || [spec.p[0] - 14, spec.p[1] - 10, spec.p[2]];
      return {
        radius: 50,
        draw: function (pen, t) {
          if (!pen.near) return;
          var M = global.Mannequin, p = spec.p, a = Math.atan2(Sp[0] - p[0], Sp[2] - p[2]) + Math.sin(t * 0.16) * 0.5;
          for (var k = 0; k < 3; k++) { var g = a + 0.5 + k * TAU / 3; pen.rod([p[0], p[1] + 3.6, p[2]], [p[0] + Math.sin(g) * 1.3, p[1], p[2] + Math.cos(g) * 1.3], 0.18, '#8a5a2e'); }
          var h = frame([p[0], p[1] + 3.8, p[2]], a, 1);
          pen.part(h, 'cyl', [0, 0, 0], [0.9, 0.24, 0.9], GOLD, { m: 'metal' });
          pen.part(h, 'box', [-0.34, 0.5, 0], [0.12, 0.8, 0.3], GOLD, { m: 'metal' }); pen.part(h, 'box', [0.34, 0.5, 0], [0.12, 0.8, 0.3], GOLD, { m: 'metal' });
          pen.part(h, 'cyl', [0, 0.72, 0.1], [0.42, 1.7, 0.42], '#2a2a30', { rx: PI / 2, m: 'metal' });
          if (!M) return;
          var F = frame([p[0] - Math.sin(a) * 1.75, p[1], p[2] - Math.cos(a) * 1.75], a, 1);
          var o = M.merge(M.idle(t, side + 2), dress({ hat: 'straw', band: RED, kit: ['satchel'] }), { t: t, lean: 0.42, nod: -0.2, spread: 0.12 });
          o.turn = 0; o.aimR = aimAt(F, o, point(h, [0.3, 0.5, -0.3])); o.la = -2.3 + Math.sin(t * 2.2) * 0.25; o.lx = 0.4 + Math.sin(t * 2.2) * 0.3;
          person(pen, F, o);
          // the staff, red and white, plumb more or less
          var sy = Math.atan2(p[0] - Sp[0], p[2] - Sp[2]), nudge = Math.sin(t * 0.7) * 0.5;
          var G = frame([Sp[0] + Math.cos(sy) * nudge, Sp[1], Sp[2] - Math.sin(sy) * nudge], sy, 1);
          var q = child(G, [0, 0, 1.3], 0, 0, Math.sin(t * 1.1) * 0.05);
          for (var i = 0; i < 6; i++) pen.part(q, 'box', [0, 0.8 + i * 1.6, 0], [0.5, 1.6, 0.16], i % 2 ? '#fbf6ea' : RED);
          var o2 = M.merge(M.idle(t, side * 3 + 7), dress({ hat: 'flatcap', hatColour: '#6a5a3a' }), { t: t });
          o2.aimR = aimAt(G, o2, point(q, [-0.1, 2.9, 0])); o2.aimL = aimAt(G, o2, point(q, [0.1, 3.5, 0]));
          person(pen, G, o2);
          void ctx;
        }
      };
    });

    /* Two who are supposed to be painting the rest of it.  One is: a brush as
       long as they are, a stroke of green that is dry before the next.  The
       other is sat on the pot. */
    Rigs.register('iw_painters', function (spec, ctx) {
      var side = spec.side || 1, GREEN = '#94c674';
      return {
        radius: 34,
        draw: function (pen, t) {
          if (!pen.near) return;
          var p = spec.p, M = global.Mannequin, c = mod(t * 0.42, 6), i = Math.floor(c), u = c - i, k, z = p[2] + 2.0;
          for (k = 0; k <= 6; k++) {                              // the strokes laid so far, the oldest drying out
            var age = mod(i - k, 6) + u, n = k === i ? smooth(u * 1.3) : 1, a = clamp(1.15 - age / 6, 0, 1);
            if (k > 5 || a <= 0) continue;
            var x = p[0] + side * (-3.4 + k * 1.3);
            pen.part(frame([x, p[1] + 0.035 + k * 0.004, z + 2.4 * n], 0, 1), 'box', [0, 0, 0], [1.24, 0.05, 4.8 * n], GREEN, { a: a * 0.85 });
          }
          var bx = p[0] + side * (-3.4 + i * 1.3), bz = z + 4.8 * smooth(u * 1.3), w = Math.sin(smooth(u * 1.3) * PI);
          var brush = [bx, p[1] + 0.5 + (u > 0.8 ? (u - 0.8) * 5 : 0), bz], hand = [bx - side * 0.2, p[1] + 3.3, z - 1.1 + w];
          pen.rod(brush, hand, 0.22, '#c8a060'); pen.rod([brush[0], brush[1], brush[2]], v3(brush, hand, 0.16), 0.8, '#c9ced2', { m: 'metal' }, 'box');
          pen.part(frame(brush, 0, 1), 'box', [0, -0.2, 0.1], [1.0, 0.6, 0.6], GREEN);
          if (!M) return;
          var f = frame([bx - side * 0.1, p[1], z - 2.6 + w * 0.8], 0, 1);
          var o = M.merge(M.idle(t, side), dress({ hat: 'beret', hatColour: CORAL, kit: [{ k: 'apron', c: '#e8dcc0' }] }), { t: t, lean: 0.2 + w * 0.12, nod: 0.3 });
          o.aimR = aimAt(f, o, v3(hand, brush, -0.05)); o.aimL = aimAt(f, o, v3(hand, brush, 0.24));
          person(pen, f, o);
          var g = frame([p[0] + side * 5.2, p[1], p[2] - 1.6], side > 0 ? -1.0 : 1.0, 1);
          person(pen, g, M.merge(M.idle(t, 9 + side), dress({ hat: 'straw', kit: [{ k: 'apron', c: '#d8c8a8' }] }), M.sip(t, 3 + side, -1), { t: t, sit: 'chair', seat: 1.9, hold: 'mug', propColour: TEAL }));
          void ctx;
        }
      };
    });

    // ================================================================= the corners
    /* The burnt corner is still going: sparks off the edges, a thread of
       smoke, the glow coming and going in the cracks. */
    Rigs.register('iw_embers', function (spec) {
      var pts = spec.pts || [[0, 3, 0]];
      return {
        radius: 40,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length * 3; i++) {
            var q = pts[i % pts.length], u = mod(t * 0.22 + hash(i * 2.7), 1), s = hash(i * 5.1);
            pen.part(frame([spec.p[0] + q[0] + Math.sin(t * 1.2 + i) * u * 2 + (s - 0.5) * 3, q[1] + 0.2 + u * 9, spec.p[2] + q[2] + (hash(i) - 0.5) * 3 - u * 2], t * 3 + i, 1), 'box',
                     [0, 0, 0], [0.3, 0.3, 0.3], u < 0.5 ? '#ffb03a' : '#ff6a1a', { m: 'neon', a: 1 - u });
          }
          if (!pen.near) return;
          pts.forEach(function (p, j) {
            var g = 0.5 + 0.5 * Math.sin(t * 1.4 + j * 2);
            pen.part(frame([spec.p[0] + p[0], p[1] + 0.1, spec.p[2] + p[2]], j, 1), 'cyl', [0, 0, 0], [3 + g, 0.06, 2.4 + g], '#ff7a2a', { m: 'neon', a: 0.12 + g * 0.16 });
            for (var k = 0; k < 3; k++) {
              var u = mod(t * 0.13 + k / 3 + j * 0.4, 1);
              pen.part(frame([spec.p[0] + p[0] + Math.sin(u * 5 + j) * 0.8 + u * 3, p[1] + 0.6 + u * 13, spec.p[2] + p[2] - u * 3], 0, 1), 'sph', [0, 0, 0], [0.6 + u * 2.4, 0.7 + u * 2.4, 0.6 + u * 2.4], '#5a4e48', { a: 0.4 * (1 - u) });
            }
          });
        }
      };
    });

    /* ... and the other one has a moth, the size of a dog, that settles by a
       hole, eats at the edge of it and moves on to the next. */
    Rigs.register('iw_moth', function (spec, ctx) {
      var pts = spec.pts || [[0, 3, 0], [6, 3, 4]], startle = -99;
      return {
        blocks: true, radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          var n = pts.length, c = t / 7, i = mod(Math.floor(c), n), u = c - Math.floor(c), a = pts[i], b = pts[(i + 1) % n], go = smooth((u - 0.62) / 0.38);
          var p = [spec.p[0] + lerp(a[0], b[0], go), lerp(a[1], b[1], go) + 0.7 + Math.sin(go * PI) * 5, spec.p[2] + lerp(a[2], b[2], go)];
          players(ctx).forEach(function (pl) { if (Math.hypot(pl.pos[0] - p[0], pl.pos[2] - p[2]) < 5) startle = t; });
          var up = smooth(1 - (t - startle) / 2.4);
          p[1] += up * 6;
          var yaw = go > 0 && go < 1 ? Math.atan2(b[0] - a[0], b[2] - a[2]) : t * 0.12 + i;
          moth(pen, p, yaw, 1.1, go > 0 || up > 0.02 ? t : t * 0.16);
          if (go <= 0 && up < 0.05) for (var k = 0; k < 3; k++) { var q = mod(t * 1.8 + k / 3, 1); pen.part(frame([p[0] + Math.sin(yaw) * 3 + (hash(k) - 0.5) * q * 3, p[1] - 0.4 + q * 1.2 - q * q * 1.6, p[2] + Math.cos(yaw) * 3], 0, 1), 'box', [0, 0, 0], [0.24, 0.1, 0.24], '#e9dcba'); }
        }
      };
    });

    /* The lumps of sugar, going: bubbles up their sides, a grain or two off
       the top. */
    Rigs.register('iw_sugar', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < pts.length * 4; i++) {
            var q = pts[i % pts.length], u = mod(t * 0.5 + hash(i * 3.7), 1), a = hash(i * 1.3) * TAU, r = 2.1 + hash(i) * 0.7;
            pen.part(frame([spec.p[0] + q[0] + Math.cos(a) * r, spec.p[1] - 1.6 + u * 1.7, spec.p[2] + q[1] + Math.sin(a) * r], 0, 1), 'sph', [0, 0, 0], [0.16 + u * 0.3, 0.16 + u * 0.3, 0.16 + u * 0.3], '#ffffff', { a: 0.7 * (1 - u * 0.5) });
          }
        }
      };
    });
  }

  // ======================================================= the quill, the twist
  /* The client half of the quill (app/game/worlds/area_rules/plunder_bay/
     inkwell.py).  What it is doing rides the snapshots (tw: do, n, sd, ink,
     out, x, wet, pu, lx); this hands it on to the cartographer's rig, which
     draws the quill, and draws what is on the island: the bridges it is going
     to ink in, dotted; the ones it is going to scratch out, scored through in
     red and shaking; ink still wet on a stroke it has just laid; the strokes
     it has scratched out, falling; the X's while they are wet; its blots. */
  var EXT = global.PBTwists = global.PBTwists || { kinds: {}, register: function (kind, def) { this.kinds[kind] = def; } };
  var conf = null, falling = [], fresh = [], drops = [], snap = null, mine = 0, saidAt = 0, scratchAt = 0;

  function conf_(api) {
    if (!conf) {
      var ex = api.ex() || {}, q = ex.quill || {};
      conf = { spans: q.spans || [], x0: q.x0 || 36, x1: q.x1 || 56, w: q.w || 8, cuts: q.cuts || 5, tape: q.tape || null, c: api.centre() || [0, 0, 0] };
    }
    return conf;
  }
  function reset_(api) {
    conf = null; falling = []; fresh = []; drops = []; snap = null; mine = 0;
    Q.doing = ''; Q.n = null; Q.ink = -1; Q.out = []; Q.x = []; Q.wet = []; Q.live = []; Q.puddles = []; Q.snapped = -99; Q.hold = 0;
    var map = api.client.map || {}, pts = ((map.markers || {}).points || {}).dig || [];
    Q.digs = pts.slice().sort(function (a, b) { return a.i - b.i; });
    Q.up = (((api.ex() || {}).quill || {}).up || [0, 2]).slice();
    conf_(api);
  }
  function cutParts(api, p, c) {
    var dyn = ((api.client.map || {}).markers || {}).dynamic || {}, out = [];
    ['e', 'w'].forEach(function (s) { var d = dyn['quill_' + p + '_' + s + '_' + c]; if (d) out = out.concat(d.parts || []); });
    return out;
  }
  function standing(api, p, c) {
    var on = (api.arena && api.arena.dynOn) || {};
    return !!on['quill_' + p + '_e_' + c];
  }
  var MAT = { metal: 1, neon: 2, glass: 3 };

  EXT.register('quill', {
    text: { warn: 'THE QUILL IS COMING DOWN', warnSub: 'Dotted: what it will ink in. Red: what it will scratch out',
            on: 'MIND THE NIB!', onSub: 'New bridges, wet X\'s -- and an old bridge is going. Break the nib to save it',
            off: 'The cartographer sits back to look at it', colour: '#ef7d62', chip: 'QUILL' },
    npcKinds: { 24: 'quill' },
    map: function (api) { reset_(api); },
    reset: function (api) { reset_(api); },
    message: function (msg, api) {
      if (msg.k !== 'tw_quill') return;
      var t = api.now(), me = api.client.myId, C = conf_(api), parts, i;
      if (msg.s === 'plan') {
        Q.ink = msg.ink; Q.out = msg.out || []; Q.x = msg.x || []; Q.sd = msg.sd || 1;
        if (!msg.quiet) {
          var lines = ['Hmm. No. That bridge was never right.', 'Now where did I mean this one to go...', 'It wants a bridge there. And not there.',
                       'Who put all these little people on my map?', 'X marks the... yes, there will do.', 'It only wants a touch more ink.'];
          api.toast('&ldquo;' + lines[Math.floor(api.hash(Math.floor(t)) * lines.length) % lines.length] + '&rdquo;');
          api.client.audio.play('pb_inkwell_hmm', { volume: 0.8 });
        }
      } else if (msg.s === 'seg') {
        fresh.push({ p: msg.p, c: msg.c, t0: t });
        for (i = -1; i <= 1; i += 2) api.playAt('pb_inkwell_stroke', spanPoint(C, i, msg.p, msg.c), 0.8);
        if (msg.c === C.cuts - 1) { if (Q.up.indexOf(msg.p) < 0) Q.up.push(msg.p); api.toast('A new pair of bridges -- and the ink holds'); }
      } else if (msg.s === 'rub') {
        api.playAt('pb_inkwell_scratch', spanPoint(C, Q.sd, msg.p, msg.c), 1);
      } else if (msg.s === 'gone') {
        cutParts(api, msg.p, msg.c).forEach(function (q, k) { falling.push({ q: q, t0: t, k: k }); });
        for (i = -1; i <= 1; i += 2) api.playAt('pb_inkwell_tear', spanPoint(C, i, msg.p, msg.c), 0.8);
        if (msg.c === C.cuts - 1) Q.up = Q.up.filter(function (p) { return p !== msg.p; });
        if ((msg.fell || []).indexOf(me) >= 0) { api.banner('SCRATCHED OUT!', 'The bridge under you was a mistake, it turns out', 'bad', 2000); api.client.audio.play('pb_inkwell_plop', { volume: 0.7 }); }
      } else if (msg.s === 'x') {
        (msg.x || []).forEach(function (j) { var d = Q.digs[j]; if (d) api.playAt('pb_inkwell_x', d.p, 1); });
        var d0 = Q.digs[(msg.x || [])[0]];
        api.toast('Two fresh X\'s' + (d0 && d0.name ? ' -- ' + api.esc(d0.name) : '') + '. Dig while the ink is wet!');
      } else if (msg.s === 'wet') {
        if (msg.p) {
          api.playAt('pb_inkwell_jackpot', msg.p, 1);
          parts = api.particles();
          if (parts) parts.burst('confetti', [msg.p[0], msg.p[1] + 1.5, msg.p[2]], { radius: 4 });
        }
        if (msg.by === me) api.banner('THE INK WAS STILL WET!', 'Bars and a jewel came up with the chest -- a feat', 'good', 2600);
      } else if (msg.s === 'drop') {
        drops.push({ a: msg.a, b: msg.at, T: msg.t || 1.5, t0: t });
        api.ring({ at: msg.at, r: msg.r || 4.6, until: t + (msg.t || 1.5), kind: 'blot', colour: '#2a62b0' });
      } else if (msg.s === 'splash') {
        if (msg.who === me) {
          mine = t + (msg.t || 3);
          api.flash('rgba(20,18,27,0.82)', 900);
          if (t - saidAt > 6) { saidAt = t; api.banner('INKED!', 'Covered in it -- you are slow until it runs off', 'bad', 1500); }
          api.client.audio.play('pb_inkwell_splat', { volume: 0.8 });
        } else if (api.playerPos(msg.who)) api.playAt('pb_inkwell_splat', api.playerPos(msg.who), 0.5);
      } else if (msg.s === 'tink') {
        if (Q.nib) api.playAt('pb_inkwell_tink', Q.nib, 0.5);
      } else if (msg.s === 'snap') {
        Q.snapped = t; Q.out = [];
        (msg.saved || []).forEach(function (p) { if (Q.up.indexOf(p) < 0) Q.up.push(p); });
        snap = { p: msg.p, t0: t };
        api.playAt('pb_inkwell_snap', msg.p, 1);
        api.client.audio.play('pb_inkwell_ow', { volume: 0.7 });
        api.shake(0.5, 0.5);
        parts = api.particles();
        if (parts && msg.p) {
          for (i = 0; i < 34; i++) {
            parts.spawn({ p: [msg.p[0], msg.p[1] + 3 + Math.random() * 6, msg.p[2]], v: [(Math.random() - 0.5) * 26, 6 + Math.random() * 16, (Math.random() - 0.5) * 26], life: 1.4,
              size: 0.9, grow: 0.2, gravity: -34, blend: 'normal', shape: 'spark', colors: i % 3 ? ['#2b2833', '#14121b'] : ['#ffd860', '#e0b040'] });
          }
        }
        api.toast('The nib has snapped! The bridge stands after all');
      }
    },
    blast: function (msg, api) {
      if (msg.w !== 'blot') return false;
      api.playAt('pb_inkwell_splat', msg.p, 0.9);
      var parts = api.particles();
      if (parts) {
        for (var i = 0; i < 26; i++) {
          var a = Math.random() * TAU, v = 5 + Math.random() * 13;
          parts.spawn({ p: [msg.p[0], msg.p[1] + 0.5, msg.p[2]], v: [Math.cos(a) * v, 7 + Math.random() * 11, Math.sin(a) * v], life: 0.9, size: 0.8, grow: 0.3, gravity: -36,
            blend: 'normal', shape: 'spark', colors: ['#2b2833', '#14121b', '#1f4a7c'] });
        }
      }
      return true;
    },
    draw: function (r, dt, time, api) {
      var t = api.now(), C = conf_(api), tw = (api.ax() || {}).tw || {}, c = C.c, i, p, k, s;
      // ---- what the rules say of it, for the rig that draws it
      Q.centre = c; Q.hold = 0;
      if (tw['do']) {
        if (Q.doing !== tw['do']) scratchAt = 0;
        Q.doing = tw['do']; Q.n = tw.n; Q.sd = tw.sd || 1; Q.seen = global.Rigs ? global.Rigs.clock() : t;
      } else { Q.doing = ''; Q.n = null; }
      if (tw.ink !== undefined) { Q.ink = tw.ink; Q.out = Q.snapped > t - 20 ? [] : (tw.out || []); Q.x = tw.x || []; }
      else { Q.ink = -1; Q.out = []; Q.x = []; }
      Q.live = tw.lx || []; Q.wet = tw.wet || []; Q.puddles = tw.pu || [];
      var up = ((api.pb() || {}).tw || {}).up;
      if (up && !Q.doing) Q.up = up.slice();
      if ((Q.doing === 'ink' || Q.doing === 'mark') && t - scratchAt > 0.32 && Q.n) { scratchAt = t; api.playAt('pb_inkwell_scribble', Q.n, 0.6); }
      var step = (C.x1 - C.x0) / C.cuts, half = C.w / 2, blink = 0.5 + 0.5 * Math.sin(t * 6);
      // ---- its shadow, where it is working -- and on the other half, where
      // what it does is being printed, the same shape in the paper
      if (Q.n && Q.doing !== 'lift') {
        var ph = api.physics(), high = Q.nib[1] + 2, drop = ph && ph.rayDistance ? ph.rayDistance([Q.nib[0], high, Q.nib[2]], [0, -1, 0], 90) : 2;
        var gy = high - drop + 0.1, near0 = clamp(1 - drop / 60, 0.15, 1), w0 = 9 - near0 * 4;
        for (s = -1; s <= 1; s += 2) {
          var px = c[0] + s * Math.abs(Q.nib[0] - c[0]), main = (Q.nib[0] - c[0]) * s > 0;
          api.put(r, 'cyl', px, gy, Q.nib[2], 0, 0, 0, w0, 0.05, w0, '#14121b', (main ? 0.42 : 0.24) * near0, 0, 0);
          api.put(r, 'box', px + 9, gy + 0.02, Q.nib[2] + 13, 0, Math.atan2(9, 13), 0, 3.4, 0.05, 32, '#14121b', (main ? 0.2 : 0.08) * near0, 0, 0);
          if (!main && (Q.doing === 'ink' || Q.doing === 'rub' || Q.doing === 'mark')) {
            api.put(r, 'torus', px, gy + 0.3, Q.nib[2], 0, t * 3, 0, 6 + Math.sin(t * 9) * 1.2, 0.5, 6 + Math.sin(t * 9) * 1.2, '#2b2833', 0.5, 0, 0);
          }
        }
      }
      // ---- the bridges it is going to ink in: dotted, both of the pair
      if (Q.ink >= 0 && C.spans[Q.ink]) {
        var sp = C.spans[Q.ink];
        for (s = -1; s <= 1; s += 2) {
          for (k = 0; k < C.cuts; k++) {
            if (standing(api, Q.ink, k)) continue;
            var x = c[0] + s * (C.x1 - step * (k + 0.5)), z = c[2] + sp.z, y = sp.y - 0.1;
            for (i = 0; i < 2; i++) {
              var u = (i + 0.5) / 2 - 0.5;
              api.put(r, 'box', x + u * step, y, z - half, 0, 0, 0, step * 0.28, 0.24, 0.24, INK, 0.45 + 0.4 * blink, 0, 0);
              api.put(r, 'box', x + u * step, y, z + half, 0, 0, 0, step * 0.28, 0.24, 0.24, INK, 0.45 + 0.4 * blink, 0, 0);
            }
            api.put(r, 'box', x, y, z, 0, 0, 0, 0.2, 0.2, C.w * 0.5, INK, 0.25 + 0.3 * blink, 0, 0);
          }
          tick(r, api, c[0] + s * (C.x1 + 1.4), sp.y + 6.4, c[2] + sp.z, t);
          tick(r, api, c[0] + s * (C.x0 - 1.4), sp.y + 6.4, c[2] + sp.z, t);
        }
      }
      // ---- the ones it is going to scratch out: scored through, shaking
      (Q.out || []).forEach(function (q) {
        var so = C.spans[q];
        if (!so) return;
        for (var e = -1; e <= 1; e += 2) {
          for (var n = 0; n < C.cuts; n++) {
            if (!standing(api, q, n)) continue;
            var ox = c[0] + e * (C.x1 - step * (n + 0.5)), oz = c[2] + so.z, j = Math.sin(t * 38 + n * 2) * 0.12;
            for (var m = -1; m <= 1; m += 2) {
              api.put(r, 'box', ox + j, so.y + 0.14 + j * 0.3, oz, 0, m * Math.atan2(C.w * 0.9, step), 0, Math.hypot(step, C.w * 0.9), 0.1, 0.44, RED, 0.5 + 0.45 * blink, 0, 0);
            }
            api.put(r, 'box', ox, so.y + 0.08, oz, 0, 0, 0, step, 0.06, C.w, RED, 0.12 + 0.16 * blink, 0, 0);
          }
          cross(r, api, c[0] + e * (C.x1 + 1.4), so.y + 6.4, c[2] + so.z, t);
          cross(r, api, c[0] + e * (C.x0 - 1.4), so.y + 6.4, c[2] + so.z, t);
        }
      });
      // ---- where the X's are going to be, and the ones still wet
      (Q.x || []).forEach(function (n) {
        var d = Q.digs[n];
        if (!d || Q.live.indexOf(n) >= 0) return;
        for (var a = 0; a < 10; a++) {
          var g = a * TAU / 10 + t * 0.5;
          api.put(r, 'box', d.p[0] + Math.cos(g) * 3.4, d.p[1] + 0.14, d.p[2] + Math.sin(g) * 3.4, 0, -g, 0, 0.3, 0.08, 1.2, RED, 0.4 + 0.5 * blink, 0, 0);
        }
      });
      Q.wet.forEach(function (w) {
        var d = Q.digs[w[0]];
        if (!d || Q.live.indexOf(w[0]) < 0) return;
        var left = w[1], a = clamp(left / 6, 0.2, 1);
        api.put(r, 'cyl', d.p[0], d.p[1] + 0.06, d.p[2], 0, 0, 0, 7.6 + Math.sin(t * 2) * 0.4, 0.05, 7.6 + Math.sin(t * 2.4) * 0.4, '#14121b', 0.55 * a, 3, 0);
        for (var b = 0; b < 6; b++) { var h = b * 1.05 + w[0]; api.put(r, 'cyl', d.p[0] + Math.cos(h) * 4.6, d.p[1] + 0.05, d.p[2] + Math.sin(h) * 4.6, 0, 0, 0, 0.8 + (b % 3) * 0.4, 0.05, 0.8 + (b % 3) * 0.4, '#14121b', 0.5 * a, 3, 0); }
        api.put(r, 'cyl', d.p[0], d.p[1] + 15, d.p[2], 0, 0, 0, 1.6, 30, 1.6, GOLD, 0.16 * a, 2, 1);
        for (var e = 0; e < 4; e++) {
          var q = mod(t * 0.6 + e / 4, 1), ga = e * 1.7 + t;
          api.put(r, 'box', d.p[0] + Math.cos(ga) * (1 + q * 2.4), d.p[1] + 0.6 + q * 5, d.p[2] + Math.sin(ga) * (1 + q * 2.4), t * 3, t * 2, 0, 0.36, 0.36, 0.1, GOLD, (1 - q) * a, 2, 1);
        }
      });
      // ---- a stroke just laid: the ink on it still running
      fresh = fresh.filter(function (f) { return t - f.t0 < 2.6; });
      fresh.forEach(function (f) {
        var a = 1 - (t - f.t0) / 2.6, so = C.spans[f.p];
        for (var e = -1; e <= 1; e += 2) {
          var x2 = c[0] + e * (C.x1 - step * (f.c + 0.5));
          api.put(r, 'box', x2, so.y + 0.07, c[2] + so.z, 0, 0, 0, step * 1.02, 0.08, C.w * 1.02, '#14121b', 0.85 * a * a, 3, 0);
          for (var n = 0; n < 4; n++) {
            var q = clamp((t - f.t0) * 1.6 - n * 0.12, 0, 1), dz = (n - 1.5) * C.w / 3.4;
            if (q > 0 && q < 1) api.put(r, 'sph', x2 + (hash(n + f.c) - 0.5) * step, so.y - 1.2 - q * q * 8, c[2] + so.z + dz, 0, 0, 0, 0.5, 1.1, 0.5, '#14121b', 1, 0, 0);
          }
        }
      });
      // ---- strokes scratched out: they come off the page and fall
      falling = falling.filter(function (f) { return t - f.t0 < 1.7; });
      falling.forEach(function (f) {
        var e = t - f.t0, q = f.q, a = clamp((1.7 - e) * 1.6, 0, 1), sx = hash(f.k * 1.9) - 0.5, sz = hash(f.k * 3.3) - 0.5, rr = q.r || [0, 0, 0];
        api.put(r, q.t || 'box', q.p[0] + sx * e * 5, q.p[1] + e * 3 - e * e * 13, q.p[2] + sz * e * 5, rr[0] + sx * e * 5, rr[1] + e * sz * 3, rr[2] + sz * e * 5,
                q.s[0], q.s[1], q.s[2], q.c, (q.a === undefined ? 1 : q.a) * a, MAT[q.m] || 0, 0);
      });
      // ---- its blots: on their way, and what they left
      drops = drops.filter(function (f) { return t - f.t0 < f.T; });
      drops.forEach(function (f) {
        var u = (t - f.t0) / f.T, y2 = lerp(f.a[1], f.b[1], u) + Math.sin(u * PI) * 6, g = 1.6 + Math.sin(t * 20) * 0.12;
        api.put(r, 'sph', lerp(f.a[0], f.b[0], u), y2, lerp(f.a[2], f.b[2], u), 0, 0, 0, g * 1.5, g * 2.2, g * 1.5, '#14121b', 1, 0, 0);
        api.put(r, 'sph', lerp(f.a[0], f.b[0], u - 0.03), y2 + 2.4, lerp(f.a[2], f.b[2], u - 0.03), 0, 0, 0, 0.9, 1.6, 0.9, '#14121b', 1, 0, 0);
      });
      Q.puddles.forEach(function (q) {
        var a = clamp(q[4] / 2.5, 0, 1), n = q[3], seed = Math.round(q[0] * 7 + q[2] * 3);
        api.put(r, 'cyl', q[0], q[1] + 0.06, q[2], 0, 0, 0, n * 1.7, 0.06, n * 1.6, '#14121b', 0.86 * a, 3, 0);
        for (var b = 0; b < 9; b++) {
          var h = b * TAU / 9 + hash(seed + b) * 0.5, d = n * (0.78 + hash(seed + b * 2) * 0.3), w2 = 0.7 + hash(seed + b * 3) * 1.7;
          api.put(r, 'cyl', q[0] + Math.cos(h) * d, q[1] + 0.05, q[2] + Math.sin(h) * d, 0, 0, 0, w2, 0.05, w2, '#14121b', 0.86 * a, 3, 0);
        }
      });
      // ---- the broken nib, going its own way
      if (snap && t - snap.t0 < 3) {
        var ee = t - snap.t0;
        api.put(r, 'cone', snap.p[0] + ee * 6, snap.p[1] + 4 + ee * 12 - ee * ee * 22, snap.p[2] + ee * 3, PI + ee * 7, 0, ee * 5, 2.0, 6.4, 0.9, '#2a2a30', clamp(3 - ee, 0, 1), 1, 0);
      } else snap = null;
      if (t < mine && Math.random() < 0.4) {
        var pp = api.particles(), me = api.myPos();
        if (pp) pp.spawn({ p: [me[0] + (Math.random() - 0.5) * 2, me[1] + 1 + Math.random() * 4, me[2] + (Math.random() - 0.5) * 2], v: [0, -3, 0], life: 0.7, size: 0.5, grow: 0, gravity: -20, blend: 'normal', shape: 'spark', colors: ['#14121b', '#2b2833'] });
      }
    },
    /* The nib is drawn with the hand that holds it; only how much of it is
       left is shown here, while it can be broken. */
    drawNpc: function (r, n, id, time, t, api) {
      if (Q.doing === 'rub' && n.hp !== undefined && n.p) {
        api.hpBar(r, [n.p[0], n.p[1] + 13, n.p[2]], n.hp, '#ef7d62');
        if (n.hp < (n.lastHp === undefined ? 1 : n.lastHp) - 0.001) n.hurtAt = t;
        n.lastHp = n.hp;
        if (n.hurtAt && t - n.hurtAt < 0.14) api.put(r, 'sph', n.p[0], n.p[1] + 5, n.p[2], 0, 0, 0, 5, 9, 5, '#ff6a4a', 0.3, 2, 1);
      }
      return true;
    },
    downText: function () { return { title: 'YOU BROKE THE NIB!', sub: 'The bridge stands, and its gold leaf is anybody\'s', sound: 'pb_inkwell_snap' }; },
    moveScale: function (api) {
      var C = conf_(api), me = api.myPos(), t = api.now(), T4 = C.tape, s = 1;
      var ax = Math.abs(me[0] - C.c[0]), z = me[2] - C.c[2];
      if (T4 && ax > T4[0] && ax < T4[1] && z > T4[2] && z < T4[3] && me[1] > T4[4] && me[1] < T4[4] + 1.6) s = 0.62;
      if (t < mine) return Math.min(s, 0.6);
      Q.puddles.forEach(function (q) { if (Math.hypot(me[0] - q[0], me[2] - q[2]) < q[3] && Math.abs(me[1] - q[1]) < 1.5) s = Math.min(s, 0.72); });
      return s;
    },
    prompt: function (api) {
      var C = conf_(api), me = api.myPos(), ax = Math.abs(me[0] - C.c[0]), z = me[2] - C.c[2], T4 = C.tape, i, p;
      for (i = 0; i < (Q.out || []).length; i++) {
        p = C.spans[Q.out[i]];
        if (p && ax > C.x0 - 1 && ax < C.x1 + 1 && Math.abs(z - p.z) < C.w / 2 + 1 && Math.abs(me[1] - p.y) < 6) return 'THIS BRIDGE IS BEING SCRATCHED OUT -- get off it!';
      }
      if (Q.doing === 'rub' && Q.n && Math.hypot(me[0] - Q.n[0], me[2] - Q.n[2]) < 60) return 'Shoot the nib while it scratches -- break it and the bridge stands';
      if (Q.n && Math.hypot(me[0] - Q.n[0], me[2] - Q.n[2]) < 9 && Math.abs(me[1] - Q.n[1]) < 9) return 'MIND THE NIB -- stand clear, or get inked';
      if (T4 && ax > T4[0] && ax < T4[1] && z > T4[2] && z < T4[3] && me[1] > T4[4] && me[1] < T4[4] + 1.6) return 'Sticky tape -- it is slow going';
      return '';
    }
  });
  /* Over the ends of a pair: a tick, it is coming; a cross, it is going. */
  function bar(r, api, x, y, z, yaw, dx, dy, lean, long, colour) {
    api.put(r, 'box', x + dx * Math.cos(yaw), y + dy, z - dx * Math.sin(yaw), 0, yaw, lean, long + 0.3, 0.8, 0.4, INK, 0.9, 0, 0);
    api.put(r, 'box', x + dx * Math.cos(yaw), y + dy, z - dx * Math.sin(yaw), 0, yaw, lean, long, 0.5, 0.52, colour, 0.95, 2, 1);
  }
  function cross(r, api, x, y, z, t) {
    bar(r, api, x, y, z, t * 1.4, 0, 0, PI / 4, 3.0, '#e8402e');
    bar(r, api, x, y, z, t * 1.4, 0, 0, -PI / 4, 3.0, '#e8402e');
  }
  function tick(r, api, x, y, z, t) {
    bar(r, api, x, y, z, t * 1.4, -1.0, -0.5, -PI / 4, 1.7, '#22c8b4');
    bar(r, api, x, y, z, t * 1.4, 0.5, 0.1, PI / 4, 3.2, '#22c8b4');
  }
  function spanPoint(C, side, p, k) {
    var s = C.spans[p] || { y: 3, z: 0 }, step = (C.x1 - C.x0) / C.cuts;
    return [C.c[0] + side * (C.x1 - step * (k + 0.5)), s.y, C.c[2] + s.z];
  }

  // ================================================================== the sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    // a nib on paper: a dry scratch with a little squeak in it
    GA.register('pb_inkwell_scribble', function (vol) {
      for (var i = 0; i < 4; i++) {
        this.later(i * 70, function () { this.noise({ filter: 'bandpass', freq: 3400 + Math.random() * 1400, freqEnd: 2600, dur: 0.06, gain: 0.16 * vol }); });
      }
    });
    GA.register('pb_inkwell_stroke', function (vol) {
      this.noise({ filter: 'bandpass', freq: 2200, freqEnd: 4200, dur: 0.34, gain: 0.26 * vol });
      this.tone({ type: 'sine', freq: 420, freqEnd: 640, dur: 0.16, gain: 0.07 * vol });
      this.later(180, function () { this.tone({ type: 'sine', freq: 640, freqEnd: 630, dur: 0.24, gain: 0.05 * vol }); });
    });
    GA.register('pb_inkwell_scratch', function (vol) {
      for (var i = 0; i < 7; i++) {
        this.later(i * 120, function () { this.noise({ filter: 'bandpass', freq: 1500 + Math.random() * 900, freqEnd: 3600, dur: 0.1, gain: 0.34 * vol }); });
      }
    });
    GA.register('pb_inkwell_tear', function (vol) {
      this.noise({ filter: 'highpass', freq: 1800, freqEnd: 5200, dur: 0.3, gain: 0.22 * vol });
      this.later(240, function () { this.noise({ filter: 'lowpass', freq: 900, freqEnd: 200, dur: 0.5, gain: 0.3 * vol }); });
    });
    GA.register('pb_inkwell_x', function (vol) {
      this.noise({ filter: 'bandpass', freq: 2600, freqEnd: 3800, dur: 0.18, gain: 0.3 * vol });
      this.later(260, function () { this.noise({ filter: 'bandpass', freq: 3800, freqEnd: 2600, dur: 0.18, gain: 0.3 * vol }); });
      this.later(520, function () { this.tone({ type: 'triangle', freq: 784, freqEnd: 780, dur: 0.4, gain: 0.08 * vol }); });
    });
    GA.register('pb_inkwell_jackpot', function (vol) {
      [523, 659, 784, 1047].forEach(function (f, i) { this.later(i * 90, function () { this.tone({ type: 'triangle', freq: f, freqEnd: f, dur: 0.3, gain: 0.08 * vol }); }); }, this);
    });
    GA.register('pb_inkwell_splat', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1300, freqEnd: 180, dur: 0.28, gain: 0.45 * vol });
      this.tone({ type: 'sine', freq: 210, freqEnd: 70, dur: 0.2, gain: 0.16 * vol });
    });
    GA.register('pb_inkwell_plop', function (vol) {
      this.tone({ type: 'sine', freq: 180, freqEnd: 520, dur: 0.14, gain: 0.14 * vol });
      this.noise({ filter: 'lowpass', freq: 700, freqEnd: 150, dur: 0.6, gain: 0.34 * vol });
    });
    GA.register('pb_inkwell_tink', function (vol) {
      this.tone({ type: 'triangle', freq: 2900, freqEnd: 2700, dur: 0.16, gain: 0.05 * vol });
    });
    GA.register('pb_inkwell_snap', function (vol) {
      this.noise({ filter: 'highpass', freq: 2600, freqEnd: 900, dur: 0.1, gain: 0.6 * vol });
      this.tone({ type: 'square', freq: 900, freqEnd: 120, dur: 0.12, gain: 0.12 * vol });
      this.later(120, function () { this.tone({ type: 'triangle', freq: 1600, freqEnd: 1500, dur: 0.7, gain: 0.07 * vol }); });
    });
    // somebody very large: a hum, thinking; and a yelp
    GA.register('pb_inkwell_hmm', function (vol) {
      this.tone({ type: 'sawtooth', freq: 62, freqEnd: 74, dur: 0.55, gain: 0.12 * vol });
      this.tone({ type: 'sine', freq: 124, freqEnd: 148, dur: 0.55, gain: 0.12 * vol });
      this.later(520, function () { this.tone({ type: 'sawtooth', freq: 74, freqEnd: 58, dur: 0.8, gain: 0.12 * vol }); this.tone({ type: 'sine', freq: 148, freqEnd: 112, dur: 0.8, gain: 0.12 * vol }); });
    });
    GA.register('pb_inkwell_ow', function (vol) {
      this.tone({ type: 'sawtooth', freq: 130, freqEnd: 210, dur: 0.16, gain: 0.16 * vol });
      this.later(150, function () { this.tone({ type: 'sawtooth', freq: 210, freqEnd: 84, dur: 0.6, gain: 0.16 * vol }); });
    });
    GA.register('pb_inkwell_dip', function (vol) {
      this.tone({ type: 'sine', freq: 260, freqEnd: 420, dur: 0.12, gain: 0.08 * vol });
      this.later(140, function () { this.tone({ type: 'triangle', freq: 1900, freqEnd: 1850, dur: 0.22, gain: 0.03 * vol }); });
    });
    GA.register('pb_inkwell_wind', function (vol) {
      this.noise({ filter: 'bandpass', freq: 380, freqEnd: 900, dur: 1.1, gain: 0.2 * vol });
      this.later(900, function () { this.noise({ filter: 'bandpass', freq: 900, freqEnd: 320, dur: 1.6, gain: 0.2 * vol }); });
    });
    GA.register('pb_inkwell_tick', function (vol) {
      this.tone({ type: 'triangle', freq: 1500, freqEnd: 1400, dur: 0.05, gain: 0.06 * vol });
      this.noise({ filter: 'bandpass', freq: 1200, freqEnd: 800, dur: 0.04, gain: 0.12 * vol });
    });
    GA.register('pb_inkwell_press', function (vol) {
      this.noise({ filter: 'lowpass', freq: 420, freqEnd: 90, dur: 0.24, gain: 0.4 * vol });
      this.tone({ type: 'sine', freq: 96, freqEnd: 60, dur: 0.2, gain: 0.14 * vol });
      this.later(700, function () { this.tone({ type: 'sawtooth', freq: 300, freqEnd: 420, dur: 0.24, gain: 0.02 * vol }); });
    });
    // the twist itself: a long breath, a chair creaking, a nib tapped twice on glass
    GA.register('pb_twist_quill', function (vol) {
      this.noise({ filter: 'lowpass', freq: 240, freqEnd: 620, dur: 1.1, gain: 0.3 * vol });
      this.later(700, function () { this.tone({ type: 'sawtooth', freq: 88, freqEnd: 132, dur: 0.5, gain: 0.05 * vol }); });
      this.later(1250, function () { this.tone({ type: 'triangle', freq: 1700, freqEnd: 1660, dur: 0.24, gain: 0.08 * vol }); });
      this.later(1500, function () { this.tone({ type: 'triangle', freq: 1700, freqEnd: 1660, dur: 0.5, gain: 0.08 * vol }); });
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit, VW = K.VW, VH = K.VH;
    Intro.register('pb_inkwell', {
      name: 'The Unfinished Map',
      tagline: 'It is still being drawn. Mind the nib.',
      accent: CORAL,
      cues: [[0.4, 'pb_inkwell_scribble', 0.8], [1.4, 'pb_inkwell_stroke', 0.8], [2.6, 'pb_inkwell_splat', 0.9], [3.0, 'pb_twist_quill', 0.7]],
      shakes: [[2.6, 3, 0.4]],
      tagY: 650, tagAt: 3.8,
      setup: function () { return {}; },
      draw: function (c, t) {
        c.fillStyle = '#efe2c2'; c.fillRect(0, 0, VW, VH);
        // a coast, a hill, a line at a time; then a blot, and the sea in it
        var u = K.seg(t, 0.3, 2.4), n = Math.floor(u * 120);
        c.strokeStyle = INK; c.lineWidth = 6; c.lineCap = 'round'; c.beginPath();
        for (var i = 0; i <= n; i++) { var x = 260 + i * 9, y = 520 + Math.sin(i * 0.21) * 34 - 210 * Math.exp(-Math.pow((i - 60) / 17, 2)); if (i) c.lineTo(x, y); else c.moveTo(x, y); }
        c.stroke();
        if (t > 2.6) {
          var q = K.outBack(K.seg(t, 2.6, 3.3), 1.4) * 520;
          c.fillStyle = '#2b2833'; c.beginPath(); c.arc(800, 430, q, 0, TAU); c.fill();
          c.fillStyle = '#35a79c'; c.beginPath(); c.arc(800, 430, Math.max(0, q - 40), 0, TAU); c.fill();
        }
      },
      title: function (c, t, d, run) {
        if (t < 3.0) return;
        c.globalAlpha = run.alpha; c.fillStyle = '#fbf3dc'; c.fillRect(330, 350, 940, 160);
        c.strokeStyle = INK; c.lineWidth = 8; c.strokeRect(342, 362, 916, 136);
        c.fillStyle = INK; c.font = 'bold 74px Georgia, serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText((run.info && run.info.name) || 'The Unfinished Map', 800, 432);
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pb_inkwell', {
      sky: { top: '#a9d9d2', horizon: '#f6ecd2', sun: [0.34, 0.78, 0.42], clouds: 0, tint: '#fff6e0' },
      camera: [[-26, 20, 34], [0, 3, 0], 46],
      build: function (parts, k) {
        k.box([0, -1, 0], [90, 1, 70], '#ecdfbd');
        k.box([0, -0.4, -16], [80, 0.4, 30], '#86ccc0');
        k.box([0, 0.6, 0], [34, 2, 44], '#faf5e8');
        for (var i = 0; i < 5; i++) k.box([9, 1.6 + i * 1.3, -12], [15 - i * 2.6, 1.4, 15 - i * 2.6], ['#a8cf78', '#e6da8c', '#edbb74', '#d99256', '#b86d42'][i]);
        k.box([-8, 4, 0], [12, 6, 2], '#fbf3dc'); k.box([-8, 7.4, 0], [13, 1, 3], CORAL);
        k.box([10, 20, 12], [1, 34, 1], '#fbf6e6', { r: [0.5, 0, -0.35] });
        k.player(-6, 14, 0.4, { y: 1.6, anim: 'run', time: 0.35 });
      }
    });
  }
})(window);
