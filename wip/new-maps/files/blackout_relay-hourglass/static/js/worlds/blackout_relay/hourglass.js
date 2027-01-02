/* The Hourglass -- the glass itself, the study it lies in, the sand running
   through it, the decals, sounds, arrival scene and world-page picture of the
   Blackout Relay's map inside an hourglass (app/game/maps/relay/hourglass.py).

   Everything here goes by one clock.  Every two minutes the watchmaker picks
   the case up, tips it end over end and lays it down again the other way
   round: ``turnAt(t)`` says how far through that is, which way the sand is
   running and how the room outside stands -- and the river, the falls, the
   lamps, the lost things and the light all ask it, so they move together.

   The rig kinds, all ``hourglass_``:
     the room     world (the study, and whose light it is), glass, watcher (the
                  watchmaker and his eye, the candle, the cat, the gloves),
                  shafts
     the neck     river, works (the great dials' hands and wheels), train,
                  foucault, bench, timer, topiary
     clocks       dial, pendulum, clockwork and weights (in the towers),
                  finial, calendar, lock, cuckoo, backclock, alarm, watch,
                  sundial
     the street   gutter, channel, runaway, phone, clerk, umbrellas, barrow
     the station  board, hangsign, skeleton, commuters, steam, busstop, teacher
     the pictures film, projector, popcorn, marquee, barkeep, sheetfilm
     Lost Hours   below, diner, party, bedtime, waiting, disco, jam, daylight,
                  witching, sheep
     the sands    carousel, washing, missing, datepalm, tide, trickle, devil,
                  scorpion, drifters, floaters, piano, campfire
     the ship     sail, pennant, lantern, wheel
     outside      crack, cap, spring, loupe, wax, flame, matchlabel

   Easter eggs: the sundial and the pocket watch are right, whatever the other
   clocks say; the missing sock; the skeleton on hold, who will be with you in
   a moment; the sheep, which are counted; the thing under the bed; a ringing
   phone that stops when you get to it; the cat. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, PI = Math.PI;
  var TEAM = { red: '#c4281c', blue: '#0d69ac' };
  var TEAM_NEON = { red: '#ff6a54', blue: '#63c0ff' };
  var BRASS = '#e2ae45', BRASS_DARK = '#b07c30', BRASS_LIGHT = '#ffd878';
  var COPPER = '#c8703e';
  var IVORY = '#fff6df', INK = '#2a2230', WALNUT = '#5a3422';
  // the sand of the two halves, dark to light
  var SAND = { red: ['#c07f2c', '#d69638', '#e8ac45', '#f4c058', '#fcd67c'],
               blue: ['#6f84b6', '#879ccc', '#9fb5e0', '#b9cdf0', '#d6e4fc'] };

  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function span(v, a, b) { return clamp((v - a) / (b - a), 0, 1); }
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function frac(x) { return x - Math.floor(x); }

  // ============================================================ the glass
  /* The same table as PROFILE in hourglass.py: how far across (z) and how
     high (y) the glass stands at each distance from the middle, round an
     axis forty up. */
  var AXIS = 40, NECK_X = 58, END_X = 300;
  var HOLE = [100, 112, 14];             // the way out through it, both sides
  var PROFILE = [[58, 77, 69], [66, 81, 73], [76, 91, 83], [88, 107, 97], [100, 124, 110], [114, 143, 123],
                 [130, 161, 135], [150, 179, 146], [170, 192, 152], [190, 200, 155], [210, 203, 156],
                 [230, 200, 154], [250, 190, 148], [268, 172, 137], [282, 147, 120], [292, 116, 101],
                 [300, 88, 82]];

  // where the river comes out of the neck and where it lands (see MOUND)
  var FALL = { x0: 60, x1: 112, y1: -1.2 };

  function profile(x, column) {
    var P = PROFILE, n = P.length;
    if (x <= P[0][0]) return P[0][column];
    if (x >= P[n - 1][0]) return P[n - 1][column];
    var i = 0;
    while (P[i + 1][0] < x) i++;
    var slope = function (k) {
      var lo = Math.max(0, k - 1), hi = Math.min(n - 1, k + 1);
      return (P[hi][column] - P[lo][column]) / (P[hi][0] - P[lo][0]);
    };
    var d = P[i + 1][0] - P[i][0], t = (x - P[i][0]) / d;
    var p0 = P[i][column], p1 = P[i + 1][column], m0 = slope(i) * d, m1 = slope(i + 1) * d;
    return (2 * t * t * t - 3 * t * t + 1) * p0 + (t * t * t - 2 * t * t + t) * m0 +
           (-2 * t * t * t + 3 * t * t) * p1 + (t * t * t - t * t) * m1;
  }
  /* A point of the glass: ``sx`` which bulb, ``x`` out from the middle, ``a``
     round the axis (0 is the station's side, PI/2 overhead). */
  function onGlass(sx, x, a, off) {
    var w = profile(x, 1) + (off || 0), h = profile(x, 2) + (off || 0);
    return [sx * x, AXIS + Math.sin(a) * h, Math.cos(a) * w];
  }

  // ------------------------------------------------------------- meshes
  /* The big curved things -- the bulbs, the brass that holds them -- are
     meshes of their own, baked here before the renderer is made (this
     script is loaded with the page).  A surface is a grid of points; its
     normals are measured off it. */
  var META = {};
  function Surface() { this.p = []; this.n = []; this.u = []; this.i = []; }
  Surface.prototype.grid = function (nu, nv, fn, side, skip) {
    var base = this.p.length / 3, i, j;
    var e = 1e-3;
    for (i = 0; i <= nu; i++) {
      for (j = 0; j <= nv; j++) {
        var u = i / nu, v = j / nv;
        var p = fn(u, v);
        var a = fn(Math.min(1, u + e), v), b = fn(Math.max(0, u - e), v);
        var c = fn(u, v + e), d = fn(u, v - e);
        var x1 = a[0] - b[0], y1 = a[1] - b[1], z1 = a[2] - b[2];
        var x2 = c[0] - d[0], y2 = c[1] - d[1], z2 = c[2] - d[2];
        var nx = y1 * z2 - z1 * y2, ny = z1 * x2 - x1 * z2, nz = x1 * y2 - y1 * x2;
        var l = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1;
        this.p.push(p[0], p[1], p[2]);
        this.n.push(side * nx / l, side * ny / l, side * nz / l);
        this.u.push(u, v);
      }
    }
    for (i = 0; i < nu; i++) {
      for (j = 0; j < nv; j++) {
        if (skip && skip(fn((i + 0.5) / nu, (j + 0.5) / nv))) continue;
        var q = base + i * (nv + 1) + j;
        this.i.push(q, q + 1, q + nv + 2, q, q + nv + 2, q + nv + 1);
      }
    }
  };
  function bake(name, s) {
    if (!global.Geometry || !global.Geometry.register) return;
    var p = s.p, n = s.n, idx = s.i, k, t;
    for (t = 0; t < idx.length; t += 3) {
      var a = idx[t] * 3, b = idx[t + 1] * 3, c = idx[t + 2] * 3;
      var ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2];
      var vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2];
      var dot = (uy * vz - uz * vy) * n[a] + (uz * vx - ux * vz) * n[a + 1] + (ux * vy - uy * vx) * n[a + 2];
      if (dot < 0) { k = idx[t + 1]; idx[t + 1] = idx[t + 2]; idx[t + 2] = k; }
    }
    var lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (t = 0; t < p.length; t++) {
      k = t % 3;
      if (p[t] < lo[k]) lo[k] = p[t];
      if (p[t] > hi[k]) hi[k] = p[t];
    }
    var size = [hi[0] - lo[0] || 1e-3, hi[1] - lo[1] || 1e-3, hi[2] - lo[2] || 1e-3];
    var mid = [(hi[0] + lo[0]) / 2, (hi[1] + lo[1]) / 2, (hi[2] + lo[2]) / 2];
    var pos = new Float32Array(p.length);
    for (t = 0; t < p.length; t++) pos[t] = (p[t] - mid[t % 3]) / size[t % 3];
    global.Geometry.register(name, {
      positions: pos, normals: new Float32Array(n), uvs: new Float32Array(s.u),
      indices: p.length / 3 > 65535 ? new Uint32Array(idx) : new Uint16Array(idx)
    });
    META[name] = { size: size, mid: mid };
  }
  /* A profile [radius, along] spun round the x axis, ``k`` its height over
     its width (the bulbs are a little flattened). */
  function spun(points, nv, k, side) {
    var s = new Surface();
    for (var i = 0; i < points.length - 1; i++) {
      (function (a, b) {
        s.grid(1, nv, function (u, v) {
          var r = lerp(a[0], b[0], u), x = lerp(a[1], b[1], u), t = v * TAU;
          return [x, Math.sin(t) * r * k, Math.cos(t) * r];
        }, side || 1);
      })(points[i], points[i + 1]);
    }
    return s;
  }

  (function () {
    [-1, 1].forEach(function (sx) {
      var fn = function (u, v) { return onGlass(sx, lerp(NECK_X, END_X, u), v * TAU); };
      var gone = function (p) {
        var x = Math.abs(p[0]);
        return p[1] < HOLE[2] + (p[2] > 0 ? 2.5 * Math.sin(x * 1.9) : 0.5) && p[1] > -20 &&
          x > HOLE[0] - 1 && x < HOLE[1] + 1;
      };
      var s = new Surface();
      s.grid(56, 72, fn, sx, gone);
      s.grid(56, 72, fn, -sx, gone);
      bake('hourglass_bulb_' + (sx < 0 ? 'w' : 'e'), s);
      // where the window shines in it: a patch of the inside, printed with
      // the window's soft image (its own mesh, for a print to follow a curve)
      var g = new Surface();
      g.grid(26, 14, function (u, v) { return onGlass(sx, lerp(96, 262, u), lerp(1.40, 0.62, v), -1.5); }, sx);
      g.grid(30, 2, function (u, v) { return onGlass(sx, lerp(72, 284, u), lerp(2.72, 2.62, v), -1.5); }, sx);
      bake('hourglass_glint_' + (sx < 0 ? 'w' : 'e'), g);
    });
    // the ring of brass round the waist's edge, the glass let into it
    bake('hourglass_rim', spun([[77.5, 0], [81.5, 0], [83.5, 1.2], [83.5, 4.8], [81.5, 6], [77.5, 6], [76, 4.5],
                                [76, 1.5], [77.5, 0]], 72, 0.897));
    // a plain hoop: rings on the dial, bands round the tube
    bake('hourglass_hoop', spun([[0.47, 0], [0.5, 0.06], [0.5, 0.94], [0.47, 1], [0.44, 0.94], [0.44, 0.06], [0.47, 0]],
                                64, 1));
    // the cap each bulb is closed with, seen from inside: turned brass
    bake('hourglass_cap', spun([[0, 5], [6, 4.6], [8, 1.5], [15, 1.2], [17, 3], [31, 3.6], [33, 0.6], [37, 0.2],
                                [39, 2.8], [56, 4.4], [59, 1.0], [64, 0.6], [66, 3.4], [82, 5.6], [86, 9], [91, 9],
                                [94, 6], [94, -8], [89, -8]], 72, 0.93, -1));
    // the tube the river runs in, inside and out
    var t = new Surface();
    [1, -1].forEach(function (side) {
      t.grid(1, 40, function (u, v) {
        return [u - 0.5, Math.sin(v * TAU) * 0.5, Math.cos(v * TAU) * 0.5];
      }, side);
    });
    bake('hourglass_tube', t);
    /* The river's fall, mouth to mound, for the side it falls on: a rope of
       sand, thick where it comes out and drawn in as it drops. */
    var f = new Surface();
    f.grid(30, 20, function (u, v) {
      var a = v * TAU, dx = FALL.x1 - FALL.x0, dy = -2 * (AXIS - FALL.y1) * u, l = Math.hypot(dx, dy);
      var r = lerp(9.4, 4.4, Math.pow(u, 0.6)) * (1 + 0.05 * Math.sin(u * 21) + 0.04 * Math.sin(a * 3 + u * 9)) ;
      return [FALL.x0 + dx * u - dy / l * Math.sin(a) * r, AXIS - (AXIS - FALL.y1) * u * u + dx / l * Math.sin(a) * r, Math.cos(a) * r];
    }, 1);
    bake('hourglass_fall', f);
  })();

  // ============================================================= the turn
  /* Every PERIOD seconds the case is turned over; the turn itself takes the
     last TURN of them.  ``u`` runs 0..1 through it, ``flow`` is which way
     the river runs and how hard (+1 from red to blue), ``lift`` how far the
     case is off the desk, ``away`` the turn at its height (0..1..0: what is
     loose floats), and ``room`` the rotation the room outside is seen in. */
  var PERIOD = 120, TURN = 13, TILT = 0.06;
  var RM = global.Rigs || null;
  var turnMemo = { t: -1, v: null };
  function turnAt(t) {
    if (turnMemo.t === t) return turnMemo.v;
    var k = Math.floor(t / PERIOD), into = t - k * PERIOD, side = k & 1 ? 1 : -1;
    var u = into < PERIOD - TURN ? 0 : (into - PERIOD + TURN) / TURN;
    var v = { k: k, u: u, into: into, left: PERIOD - TURN - into, moving: u > 0, side: side, flow: side, lift: 0, away: 0,
              room: null };
    var settle = into < 1.6 ? into / 1.6 : 1;          // the thud, and the new stream finding its feet
    v.thud = into < 1.6 ? 1 - settle : 0;
    v.flow = side * smooth(settle);
    if (u > 0) {
      v.flow = side * (1 - smooth(u / 0.16));
      v.lift = smooth(u / 0.22) * (1 - smooth((u - 0.8) / 0.2));
      v.away = smooth(u / 0.18) * (1 - smooth((u - 0.86) / 0.14));
    }
    var a = smooth((u - 0.06) / 0.6), b = smooth((u - 0.36) / 0.58);
    var base = RM.rot(0, k & 1 ? PI : 0, 0);
    v.room = RM.mul(RM.mul(base, RM.mul(RM.rot(0, 0, PI * a), RM.rot(PI * b, 0, 0))), RM.rot(0, 0, -TILT));
    turnMemo.t = t; turnMemo.v = v;
    return v;
  }

  // ================================================================ decals
  var T = global.Textures;
  if (T && T.registerPainter) {
    // ---- the study: soft, warm, out of focus
    T.registerPainter('hourglass_panel', function (ctx) {
      ctx.fillStyle = 'rgba(0,0,0,0.12)'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 2; i++) {
        var x = 6 + i * 62;
        ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.fillRect(x, 10, 54, 108);
        ctx.fillStyle = 'rgba(255,190,130,0.20)'; ctx.fillRect(x + 4, 14, 46, 100);
        ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.fillRect(x + 10, 22, 34, 84);
        ctx.fillStyle = 'rgba(255,200,140,0.14)'; ctx.fillRect(x + 12, 24, 30, 80);
      }
      ctx.fillStyle = 'rgba(255,210,150,0.35)'; ctx.fillRect(0, 0, 128, 4);
    });
    T.registerPainter('hourglass_paper', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      for (var i = -1; i < 5; i++) {
        for (var j = -1; j < 5; j++) {
          var x = i * 32 + (j % 2 ? 16 : 0) + 8, y = j * 32 + 8;
          ctx.fillStyle = 'rgba(226,190,110,0.30)';
          ctx.beginPath(); ctx.moveTo(x, y - 12); ctx.quadraticCurveTo(x + 13, y, x, y + 12); ctx.quadraticCurveTo(x - 13, y, x, y - 12); ctx.fill();
          ctx.fillStyle = 'rgba(20,34,30,0.55)';
          ctx.beginPath(); ctx.arc(x, y, 3.4, 0, Math.PI * 2); ctx.fill();
        }
      }
    });
    T.registerPainter('hourglass_books', function (ctx) {
      ctx.fillStyle = '#2b1911'; ctx.fillRect(0, 0, 128, 128);
      var cols = ['#7a2e34', '#2e5470', '#b07c30', '#3c6646', '#5c3a70', '#c8b088', '#8a4a2a', '#28405c'];
      var n = 0;
      for (var row = 0; row < 3; row++) {
        var y1 = 40 + row * 42, x = 4;
        while (x < 122) {
          var w = 5 + (n * 7) % 6, h = 24 + (n * 5) % 11;
          if ((n * 3) % 17 === 5 && x < 100) {          // a clock between the books
            ctx.fillStyle = '#c89a44'; ctx.fillRect(x + 1, y1 - 24, 20, 24);
            ctx.fillStyle = '#fff2d0'; ctx.beginPath(); ctx.arc(x + 11, y1 - 13, 8, 0, Math.PI * 2); ctx.fill();
            ctx.strokeStyle = '#2a1a14'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(x + 11, y1 - 13); ctx.lineTo(x + 11, y1 - 19);
            ctx.moveTo(x + 11, y1 - 13); ctx.lineTo(x + 15, y1 - 11); ctx.stroke();
            x += 24;
          } else {
            ctx.fillStyle = cols[n % cols.length]; ctx.fillRect(x, y1 - h, w, h);
            ctx.fillStyle = 'rgba(255,220,150,0.5)'; ctx.fillRect(x, y1 - h + 4, w, 1.4); ctx.fillRect(x, y1 - 6, w, 1.4);
            x += w + 1;
          }
          n++;
        }
        ctx.fillStyle = '#6a4028'; ctx.fillRect(0, y1, 128, 5);
        ctx.fillStyle = 'rgba(255,200,130,0.35)'; ctx.fillRect(0, y1, 128, 1.4);
      }
    });
    // everybody else's hourglasses, each running, each lit
    T.registerPainter('hourglass_shelves', function (ctx) {
      ctx.fillStyle = '#4a260f'; ctx.fillRect(0, 0, 128, 128);
      for (var row = 0; row < 3; row++) {
        for (var c = 0; c < 4; c++) {
          var x = 16 + c * 32, y = 21 + row * 43, k = ((row * 5 + c * 3) % 7) / 7;
          var g = ctx.createRadialGradient(x, y, 2, x, y, 22);
          g.addColorStop(0, 'rgba(255,214,120,0.95)'); g.addColorStop(1, 'rgba(255,150,50,0)');
          ctx.fillStyle = g; ctx.fillRect(x - 16, y - 21, 32, 42);
          ctx.fillStyle = 'rgba(255,246,220,0.55)';
          ctx.beginPath(); ctx.moveTo(x - 8, y - 14); ctx.lineTo(x + 8, y - 14); ctx.lineTo(x + 1, y); ctx.lineTo(x + 8, y + 14); ctx.lineTo(x - 8, y + 14); ctx.lineTo(x - 1, y); ctx.fill();
          ctx.fillStyle = '#ffb52e';
          var h = 11 * (1 - k); ctx.beginPath(); ctx.moveTo(x - 7 * h / 13, y - h); ctx.lineTo(x + 7 * h / 13, y - h); ctx.lineTo(x, y); ctx.fill();
          var q = 11 * k + 2; ctx.beginPath(); ctx.moveTo(x - 8, y + 14); ctx.lineTo(x + 8, y + 14); ctx.lineTo(x, y + 14 - q); ctx.fill();
          ctx.fillStyle = '#8a5a24'; ctx.fillRect(x - 10, y - 17, 20, 3); ctx.fillRect(x - 10, y + 14, 20, 3);
        }
        ctx.fillStyle = '#7a4a24'; ctx.fillRect(0, 38 + row * 43, 128, 4);
      }
    });
    T.registerPainter('hourglass_moon', function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, '#0e1e4c'); g.addColorStop(1, '#2f5ea6'); ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = 'rgba(200,226,255,0.25)'; ctx.beginPath(); ctx.arc(78, 52, 40, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(214,234,255,0.4)'; ctx.beginPath(); ctx.arc(78, 52, 30, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#f4f8ff'; ctx.beginPath(); ctx.arc(78, 52, 22, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(150,176,216,0.6)'; [[70, 46, 5], [84, 58, 6], [80, 42, 3], [70, 60, 3]].forEach(function (c) {
        ctx.beginPath(); ctx.arc(c[0], c[1], c[2], 0, Math.PI * 2); ctx.fill(); });
      ctx.fillStyle = '#ffffff'; for (var i = 0; i < 26; i++) ctx.fillRect((i * 41) % 128, (i * 29) % 120, 1.6, 1.6);
      ctx.fillStyle = '#4a2a1c'; ctx.fillRect(60, 0, 7, 128); ctx.fillRect(0, 60, 128, 6); ctx.fillRect(0, 0, 128, 5);
    });
    T.registerPainter('hourglass_roofs', function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, '#2f5ea6'); g.addColorStop(1, '#6a96cc'); ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#16264c';
      [[0, 70, 30], [26, 54, 22], [46, 78, 28], [72, 60, 18], [88, 74, 26], [110, 50, 20]].forEach(function (b, i) {
        ctx.fillRect(b[0], b[1], b[2], 80);
        ctx.beginPath(); ctx.moveTo(b[0] - 3, b[1]); ctx.lineTo(b[0] + b[2] / 2, b[1] - 16); ctx.lineTo(b[0] + b[2] + 3, b[1]); ctx.fill();
        ctx.fillStyle = i % 2 ? '#ffd27a' : '#16264c'; ctx.fillRect(b[0] + 6, b[1] + 12, 5, 7); ctx.fillStyle = '#ffd27a';
        ctx.fillRect(b[0] + b[2] - 10, b[1] + 24, 5, 7); ctx.fillStyle = '#16264c';
      });
      ctx.fillStyle = '#4a2a1c'; ctx.fillRect(60, 0, 7, 128); ctx.fillRect(0, 58, 128, 6); ctx.fillRect(0, 122, 128, 6);
    });
    // the window, as the glass bends it
    [['hourglass_glint', 0.36], ['hourglass_glint2', 0.15]].forEach(function (g) {
      T.registerPainter(g[0], function (ctx) {
        ctx.clearRect(0, 0, 128, 128);
        for (var i = 0; i < 2; i++) {
          for (var j = 0; j < 2; j++) {
            for (var k = 0; k < 5; k++) {
              ctx.fillStyle = 'rgba(236,246,255,' + (g[1] * (i ? 0.16 : 0.24)) + ')';
              ctx.fillRect(10 + i * 58 + k * 2, 8 + j * 60 + k * 2, 50 - k * 4, 52 - k * 4);
            }
          }
        }
      });
    });

    // ---- the case, and what is inside the glass
    T.registerPainter('hourglass_quilt', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      var S = 32;
      for (var i = -1; i <= 4; i++) {
        for (var j = -1; j <= 8; j++) {
          var x = i * S + (j % 2 ? S / 2 : 0), y = j * S / 2;
          var g = ctx.createRadialGradient(x + S / 2 - 3, y + S / 4 - 3, 1, x + S / 2, y + S / 4, S * 0.52);
          g.addColorStop(0, 'rgba(255,255,255,0.20)'); g.addColorStop(0.55, 'rgba(255,255,255,0.03)'); g.addColorStop(1, 'rgba(0,0,0,0.30)');
          ctx.fillStyle = g;
          ctx.beginPath(); ctx.moveTo(x + S / 2, y - S / 4); ctx.lineTo(x + S, y + S / 4); ctx.lineTo(x + S / 2, y + S * 0.75); ctx.lineTo(x, y + S / 4); ctx.fill();
        }
      }
      ctx.fillStyle = '#ffd878';
      for (i = 0; i <= 4; i++) for (j = 0; j <= 8; j++) { ctx.beginPath(); ctx.arc(i * S + (j % 2 ? S / 2 : 0), j * S / 2 - S / 4, 2.1, 0, Math.PI * 2); ctx.fill(); }
    });
    // falling sand, in three frames that follow on from one another
    [0, 1, 2].forEach(function (n) {
      T.registerPainter('hourglass_grain' + n, function (ctx) {
        ctx.clearRect(0, 0, 128, 128);
        for (var i = 0; i < 150; i++) {
          var y = (i * 53) % 128, x = ((i * 89) % 128 + n * 42.7) % 128, l = 14 + (i * 7) % 26, k = i % 3;
          ctx.fillStyle = k === 0 ? 'rgba(255,255,255,0.34)' : (k === 1 ? 'rgba(60,40,40,0.16)' : 'rgba(255,255,255,0.16)');
          ctx.fillRect(x, y, l, 1.6 + k * 0.6); ctx.fillRect(x - 128, y, l, 1.6 + k * 0.6);
        }
      });
    });
    T.registerPainter('hourglass_panes', function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, '#fff6d0'); g.addColorStop(1, '#ffc66a'); ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = 'rgba(160,80,30,0.28)'; ctx.fillRect(0, 70, 128, 58);
      ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.beginPath(); ctx.moveTo(10, 128); ctx.lineTo(50, 0); ctx.lineTo(72, 0); ctx.lineTo(32, 128); ctx.fill();
      ctx.fillStyle = '#fff8ea'; ctx.fillRect(0, 0, 128, 9); ctx.fillRect(0, 119, 128, 9); ctx.fillRect(0, 0, 9, 128); ctx.fillRect(119, 0, 9, 128);
      ctx.fillRect(60, 0, 8, 128); ctx.fillRect(0, 40, 128, 7); ctx.fillRect(0, 81, 128, 7);
    });
    T.registerPainter('hourglass_engrave', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      ctx.strokeStyle = 'rgba(60,34,10,0.75)'; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.arc(64, 64, 56, 0, Math.PI * 2); ctx.stroke();
      ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(64, 64, 49, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = 'rgba(255,236,170,0.9)';
      ctx.beginPath(); ctx.moveTo(38, 30); ctx.lineTo(90, 30); ctx.lineTo(68, 64); ctx.lineTo(90, 98); ctx.lineTo(38, 98); ctx.lineTo(60, 64); ctx.fill();
      ctx.strokeStyle = 'rgba(60,34,10,0.85)'; ctx.lineWidth = 4; ctx.stroke();
      ctx.fillRect(32, 22, 64, 8); ctx.fillRect(32, 98, 64, 8); ctx.strokeRect(32, 22, 64, 8); ctx.strokeRect(32, 98, 64, 8);
      ctx.fillStyle = 'rgba(200,110,20,0.9)'; ctx.beginPath(); ctx.moveTo(48, 98); ctx.lineTo(80, 98); ctx.lineTo(64, 80); ctx.fill(); ctx.fillRect(63, 60, 2, 34);
    });
    T.registerPainter('hourglass_door', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      ctx.fillStyle = 'rgba(0,0,0,0.28)'; ctx.fillRect(0, 0, 128, 5); ctx.fillRect(0, 0, 6, 128); ctx.fillRect(122, 0, 6, 128);
      [[14, 10, 100, 46], [14, 66, 44, 52], [70, 66, 44, 52]].forEach(function (p, i) {
        ctx.fillStyle = i ? 'rgba(0,0,0,0.25)' : 'rgba(255,240,190,0.85)'; ctx.fillRect(p[0], p[1], p[2], p[3]);
        ctx.strokeStyle = 'rgba(255,230,180,0.4)'; ctx.lineWidth = 3; ctx.strokeRect(p[0], p[1], p[2], p[3]);
      });
      ctx.fillStyle = 'rgba(0,0,0,0.3)'; ctx.fillRect(61, 10, 5, 46);
      ctx.fillStyle = '#ffd878'; ctx.beginPath(); ctx.arc(108, 62, 6, 0, Math.PI * 2); ctx.fill();
    });
    T.registerPainter('hourglass_posters', function (ctx) {
      ctx.fillStyle = '#8a6a4a'; ctx.fillRect(0, 0, 128, 128);
      var bill = function (x, y, w, h, bg, ink, lines, tilt) {
        ctx.save(); ctx.translate(x + w / 2, y + h / 2); ctx.rotate(tilt);
        ctx.fillStyle = 'rgba(0,0,0,0.3)'; ctx.fillRect(-w / 2 + 2, -h / 2 + 2, w, h);
        ctx.fillStyle = bg; ctx.fillRect(-w / 2, -h / 2, w, h);
        ctx.fillStyle = ink; ctx.textAlign = 'center';
        lines.forEach(function (l, i) { ctx.font = 'bold ' + l[1] + 'px Verdana, sans-serif'; ctx.fillText(l[0], 0, -h / 2 + l[2]); void i; });
        ctx.restore();
      };
      bill(3, 4, 56, 74, '#f4e6c0', '#a02a2a', [['LOST', 17, 20], ['1 HOUR', 13, 38], ['last seen', 9, 52], ['in March', 9, 64]], -0.04);
      bill(66, 2, 58, 58, '#ffd23a', '#2a2230', [['TIME', 17, 22], ['FLIES', 17, 40], ['swat it', 9, 53]], 0.05);
      bill(8, 82, 50, 42, '#bfe4e0', '#1c4a5a', [['WANTED', 11, 15], ['more of it', 8, 28], ['(ditto)', 8, 38]], 0.03);
      bill(64, 64, 60, 60, '#e8523e', '#fff6dc', [['SALE', 18, 22], ['ENDED', 13, 38], ['tomorrow', 10, 52]], -0.03);
    });
    // what is in the shops' windows: lit, one print to a shop
    var window_ = function (name, back, paint) {
      T.registerPainter('hourglass_shop_' + name, function (ctx) {
        var g = ctx.createLinearGradient(0, 0, 0, 128);
        g.addColorStop(0, '#fff3cc'); g.addColorStop(1, back); ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
        ctx.fillStyle = '#7a4a2a'; ctx.fillRect(0, 62, 128, 5); ctx.fillRect(0, 112, 128, 16);
        paint(ctx);
        ctx.fillStyle = 'rgba(255,255,255,0.28)'; ctx.beginPath(); ctx.moveTo(6, 128); ctx.lineTo(44, 0); ctx.lineTo(62, 0); ctx.lineTo(24, 128); ctx.fill();
        ctx.strokeStyle = '#4a2a1a'; ctx.lineWidth = 8; ctx.strokeRect(0, 0, 128, 128); ctx.fillStyle = '#4a2a1a'; ctx.fillRect(62, 0, 5, 128);
      });
    };
    var disc = function (ctx, c, x, y, r) { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill(); };
    window_('news', '#f0c070', function (ctx) {
      for (var i = 0; i < 6; i++) {
        var x = 10 + (i % 3) * 38, y = i < 3 ? 20 : 72;
        ctx.fillStyle = '#fffaf0'; ctx.fillRect(x, y, 32, 40); ctx.fillStyle = '#2a2230'; ctx.fillRect(x + 3, y + 3, 26, 6);
        ctx.fillStyle = '#8a8478'; for (var k = 0; k < 5; k++) ctx.fillRect(x + 3, y + 22 + k * 3.4, 26, 1.5);
        ctx.fillStyle = ['#b8a890', '#c86a4a', '#6a8aa8'][i % 3]; ctx.fillRect(x + 3, y + 11, 12, 9);
      }
    });
    window_('cafe', '#f0a050', function (ctx) {
      [[22, 50], [50, 50], [86, 50], [110, 50]].forEach(function (p, i) {
        ctx.fillStyle = ['#e8523e', '#3a8ad8', '#4ab06a', '#ffc83a'][i]; ctx.fillRect(p[0] - 9, p[1] - 8, 18, 17); disc(ctx, '#5a3018', p[0], p[1] - 8, 8);
        ctx.strokeStyle = 'rgba(255,255,255,0.8)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(p[0], p[1] - 18); ctx.quadraticCurveTo(p[0] + 6, p[1] - 26, p[0], p[1] - 34); ctx.stroke();
      });
      disc(ctx, '#f8e0c0', 34, 100, 20); ctx.fillStyle = '#ff8ab8'; ctx.fillRect(16, 82, 36, 9); disc(ctx, '#d8302a', 34, 78, 5);
      ctx.fillStyle = '#c87838'; ctx.beginPath(); ctx.arc(92, 104, 20, Math.PI, 0); ctx.fill();
    });
    window_('barber', '#a0c8d8', function (ctx) {
      for (var i = 0; i < 9; i++) { ctx.fillStyle = ['#d8302a', '#ffffff', '#2a5ab8'][i % 3]; ctx.save(); ctx.beginPath(); ctx.rect(14, 14, 16, 92); ctx.clip(); ctx.translate(0, i * 14 - 8); ctx.beginPath(); ctx.moveTo(8, 14); ctx.lineTo(38, 0); ctx.lineTo(38, 14); ctx.lineTo(8, 28); ctx.fill(); ctx.restore(); }
      [[58, 40, '#5a3018'], [88, 40, '#e8b83a'], [112, 40, '#2a2230']].forEach(function (p) { disc(ctx, '#e8d0b0', p[0], p[1] + 8, 9); ctx.fillStyle = p[2]; ctx.beginPath(); ctx.arc(p[0], p[1] + 4, 12, Math.PI, 0); ctx.fill(); ctx.fillRect(p[0] - 12, p[1] + 3, 5, 10); });
      ctx.strokeStyle = '#6a7480'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(60, 74); ctx.lineTo(100, 106); ctx.moveTo(100, 74); ctx.lineTo(60, 106); ctx.stroke();
    });
    window_('pawn', '#c89ad8', function (ctx) {
      [[64, 18], [48, 40], [80, 40]].forEach(function (p) { disc(ctx, '#c8902a', p[0], p[1], 10); disc(ctx, '#ffe08a', p[0] - 3, p[1] - 3, 4); });
      [[24, 94], [60, 94], [98, 94]].forEach(function (p, i) { disc(ctx, '#e2ae45', p[0], p[1], 14); disc(ctx, '#fff8e6', p[0], p[1], 11); ctx.strokeStyle = '#2a2230'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(p[0], p[1] - 8); ctx.moveTo(p[0], p[1]); ctx.lineTo(p[0] + 4 - i * 4, p[1] + 5); ctx.stroke(); });
    });
    window_('butcher', '#f0d0c0', function (ctx) {
      for (var i = 0; i < 9; i++) { ctx.fillStyle = '#b8523a'; ctx.beginPath(); ctx.ellipse(12 + i * 13, 22 + (i % 2) * 5, 8, 5, 0.4, 0, Math.PI * 2); ctx.fill(); }
      [[28, 92], [66, 92], [104, 92]].forEach(function (p) { ctx.fillStyle = '#c83a3a'; ctx.beginPath(); ctx.ellipse(p[0], p[1], 17, 12, 0.2, 0, Math.PI * 2); ctx.fill(); ctx.strokeStyle = '#fff0e0'; ctx.lineWidth = 3; ctx.stroke(); disc(ctx, '#fff0e0', p[0] - 5, p[1] - 2, 3.4); });
    });
    window_('baker', '#e8b068', function (ctx) {
      [[26, 48], [64, 48], [102, 48]].forEach(function (p) { ctx.fillStyle = '#c87a34'; ctx.beginPath(); ctx.ellipse(p[0], p[1], 16, 11, 0, 0, Math.PI * 2); ctx.fill(); ctx.strokeStyle = '#ffd89a'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(p[0] - 8, p[1] - 3); ctx.lineTo(p[0] - 2, p[1] + 5); ctx.moveTo(p[0] + 1, p[1] - 4); ctx.lineTo(p[0] + 7, p[1] + 4); ctx.stroke(); });
      [[30, 98], [66, 98], [100, 98]].forEach(function (p, i) { ctx.fillStyle = ['#fff2d8', '#ff9ac0', '#a86a3a'][i]; ctx.fillRect(p[0] - 14, p[1] - 6, 28, 18); ctx.fillStyle = '#e8483a'; ctx.beginPath(); ctx.arc(p[0], p[1] - 10, 5, 0, Math.PI * 2); ctx.fill(); });
    });
    T.registerPainter('hourglass_checker', function (ctx) {
      for (var i = 0; i < 4; i++) for (var j = 0; j < 8; j++) { ctx.fillStyle = (i + j) % 2 ? '#f4f2ec' : '#2c2a36'; ctx.fillRect(i * 32, j * 16, 32, 16); }
    });
    T.registerPainter('hourglass_party', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      [[20, 24, '#e8486a'], [70, 18, '#3a8ad8'], [108, 44, '#ffc83a'], [40, 70, '#5ac86a'], [90, 90, '#c05ac8'], [16, 104, '#ff8a3a']].forEach(function (b) {
        ctx.strokeStyle = 'rgba(120,60,90,0.5)'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(b[0], b[1] + 11); ctx.quadraticCurveTo(b[0] + 5, b[1] + 22, b[0] - 2, b[1] + 32); ctx.stroke();
        ctx.fillStyle = b[2]; ctx.beginPath(); ctx.ellipse(b[0], b[1], 9, 11, 0, 0, Math.PI * 2); ctx.fill(); disc(ctx, 'rgba(255,255,255,0.6)', b[0] - 3, b[1] - 4, 2.4);
      });
    });
    T.registerPainter('hourglass_stars', function (ctx) {
      ctx.clearRect(0, 0, 128, 128);
      for (var i = 0; i < 40; i++) { var x = (i * 47) % 126, y = (i * 71) % 126, s = 1 + (i % 3); ctx.fillStyle = ['#fff6d0', '#c8d8ff', '#ffd878'][i % 3]; ctx.fillRect(x, y, s, s); }
      [[28, 30, 9], [96, 82, 7], [70, 22, 5]].forEach(function (p) {
        ctx.fillStyle = '#ffe49a'; ctx.beginPath();
        for (var k = 0; k < 10; k++) { var a = k * Math.PI / 5 - Math.PI / 2, r = k % 2 ? p[2] * 0.42 : p[2]; ctx.lineTo(p[0] + Math.cos(a) * r, p[1] + Math.sin(a) * r); }
        ctx.fill();
      });
      ctx.fillStyle = '#fff2c4'; ctx.beginPath(); ctx.arc(34, 94, 13, 0, Math.PI * 2); ctx.fill();
      ctx.globalCompositeOperation = 'destination-out'; ctx.beginPath(); ctx.arc(41, 90, 12, 0, Math.PI * 2); ctx.fill(); ctx.globalCompositeOperation = 'source-over';
    });
    T.registerPainter('hourglass_meadow', function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, '#101c4e'); g.addColorStop(0.7, '#33509a'); g.addColorStop(1, '#6a86c4'); ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 34; i++) { ctx.fillStyle = i % 4 ? '#ffffff' : '#ffe49a'; ctx.fillRect((i * 37) % 128, (i * 23) % 76, 1.6, 2.6); }
      disc(ctx, 'rgba(255,246,208,0.25)', 98, 30, 21); disc(ctx, '#fff6d0', 98, 30, 14);
      ctx.fillStyle = '#24523e'; ctx.beginPath(); ctx.moveTo(0, 96); ctx.quadraticCurveTo(34, 78, 66, 94); ctx.quadraticCurveTo(100, 108, 128, 88); ctx.lineTo(128, 128); ctx.lineTo(0, 128); ctx.fill();
      ctx.fillStyle = '#326c4e'; ctx.beginPath(); ctx.moveTo(0, 114); ctx.quadraticCurveTo(50, 98, 128, 116); ctx.lineTo(128, 128); ctx.lineTo(0, 128); ctx.fill();
    });
    T.registerPainter('hourglass_ticket', function (ctx) {
      ctx.fillStyle = '#ffe9b0'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#6a4030'; ctx.beginPath(); ctx.arc(64, 58, 18, 0, Math.PI * 2); ctx.fill(); ctx.fillRect(32, 78, 64, 34);
      ctx.fillStyle = '#28405c'; ctx.fillRect(42, 34, 44, 9); ctx.fillRect(48, 24, 32, 12);
      ctx.strokeStyle = '#a8803a'; ctx.lineWidth = 4; for (var x = 14; x < 128; x += 16) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, 104); ctx.stroke(); }
      ctx.fillStyle = '#7a4a2a'; ctx.fillRect(0, 104, 128, 24); ctx.fillStyle = '#fff6dc'; ctx.fillRect(42, 100, 20, 8); ctx.fillRect(66, 102, 20, 8);
      ctx.strokeStyle = '#7a4a2a'; ctx.lineWidth = 9; ctx.strokeRect(0, 0, 128, 128);
    });
    T.registerPainter('hourglass_scale', function (ctx) {
      ctx.fillStyle = '#fff8e6'; ctx.fillRect(0, 0, 128, 128); disc(ctx, '#e2ae45', 64, 64, 60); disc(ctx, '#fffaf0', 64, 64, 52);
      ctx.strokeStyle = '#2a2230'; ctx.lineWidth = 3;
      for (var k = 0; k < 16; k++) { var a = k * Math.PI / 8; ctx.beginPath(); ctx.moveTo(64 + Math.cos(a) * 40, 64 + Math.sin(a) * 40); ctx.lineTo(64 + Math.cos(a) * 49, 64 + Math.sin(a) * 49); ctx.stroke(); }
      ctx.strokeStyle = '#d8302a'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(64, 64); ctx.lineTo(88, 30); ctx.stroke();
      ctx.fillStyle = '#2a2230'; ctx.font = 'bold 14px Verdana, sans-serif'; ctx.textAlign = 'center'; ctx.fillText('YOUR AGE', 64, 90);
    });
    T.registerPainter('hourglass_fair', function (ctx) {
      ctx.fillStyle = '#fff4d8'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#e2ae45'; ctx.lineWidth = 8; ctx.strokeRect(5, 5, 118, 118);
      var g = ctx.createLinearGradient(20, 16, 108, 112); g.addColorStop(0, '#dff4ff'); g.addColorStop(0.5, '#9fc8dc'); g.addColorStop(1, '#eafaff');
      ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(64, 60, 36, 42, 0, 0, Math.PI * 2); ctx.fill(); ctx.strokeStyle = '#c8522e'; ctx.lineWidth = 5; ctx.stroke();
      ['#e8486a', '#3a8ad8', '#4ab06a', '#ffc83a'].forEach(function (c, i) { disc(ctx, c, i % 2 ? 110 : 18, i < 2 ? 18 : 110, 8); });
      ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.beginPath(); ctx.moveTo(44, 86); ctx.lineTo(66, 26); ctx.lineTo(76, 26); ctx.lineTo(54, 90); ctx.fill();
    });
    [['hourglass_film_0', ['#123a4a', '#e8a03a', '#fff2d0'], 'THE LATE', 'TRAIN', 'a slow film'], ['hourglass_film_1', ['#5a1a3a', '#ff8a5a', '#ffe9bc'], 'AS TIME', 'WENT BY', 'and by, and by']].forEach(function (f, n) {
      T.registerPainter(f[0], function (ctx) {
        ctx.fillStyle = f[1][0]; ctx.fillRect(0, 0, 128, 128);
        disc(ctx, f[1][1], 64, 60, 34);
        ctx.fillStyle = f[1][0];
        if (n) { ctx.fillRect(48, 44, 10, 42); disc(ctx, f[1][0], 53, 38, 7); ctx.fillRect(68, 48, 10, 38); disc(ctx, f[1][0], 73, 42, 7); }
        else { ctx.fillRect(38, 58, 52, 18); ctx.fillRect(74, 46, 16, 14); ctx.fillRect(44, 48, 6, 12); for (var w = 0; w < 4; w++) disc(ctx, f[1][0], 44 + w * 13, 78, 6); }
        ctx.fillStyle = f[1][2]; ctx.textAlign = 'center'; ctx.font = 'bold 19px Verdana, sans-serif';
        ctx.fillText(f[2], 64, 22); ctx.fillText(f[3], 64, 108); ctx.font = 'bold 9px Verdana, sans-serif'; ctx.fillText(f[4], 64, 121);
        ctx.strokeStyle = f[1][2]; ctx.lineWidth = 4; ctx.strokeRect(2, 2, 124, 124);
      });
    });
    T.registerPainter('hourglass_blackboard', function (ctx) {
      ctx.fillStyle = '#2a5a48'; ctx.fillRect(0, 0, 128, 128); ctx.fillStyle = 'rgba(255,255,255,0.06)'; for (var k = 0; k < 9; k++) ctx.fillRect((k * 31) % 100, (k * 17) % 110, 40, 6);
      ctx.save(); ctx.scale(0.52, 1); ctx.fillStyle = '#f4f8ee'; ctx.font = 'bold 17px Comic Sans MS, Verdana, sans-serif';
      for (var i = 0; i < 5; i++) ctx.fillText('I must not waste time', 12, 24 + i * 21); ctx.fillText('I must not was', 12, 129); ctx.restore();
      ctx.strokeStyle = '#8a5638'; ctx.lineWidth = 5; ctx.strokeRect(0, 0, 128, 128);
    });
    T.registerPainter('hourglass_blackboard2', function (ctx) {
      ctx.fillStyle = '#2a5a48'; ctx.fillRect(0, 0, 128, 128);
      ctx.save(); ctx.scale(0.52, 1); ctx.fillStyle = '#f4f8ee'; ctx.textAlign = 'center'; ctx.font = 'bold 34px Comic Sans MS, Verdana, sans-serif';
      ctx.fillText('NOW + LATER', 123, 46); ctx.fillText('= NEVER', 123, 84); ctx.font = 'bold 16px Comic Sans MS, Verdana, sans-serif'; ctx.fillText('(show your working)', 123, 112); ctx.restore();
      ctx.strokeStyle = '#8a5638'; ctx.lineWidth = 5; ctx.strokeRect(0, 0, 128, 128);
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    // the glass being turned over: a groan in the brass, the room going round
    GA.register('br_hourglass_turn', function (vol) {
      this.tone({ type: 'sine', freq: 52, freqEnd: 84, dur: 6.0, gain: 0.16 * vol });
      this.tone({ type: 'triangle', freq: 104, freqEnd: 167, dur: 6.0, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 160, freqEnd: 520, dur: 5.0, gain: 0.06 * vol });
      [0, 700, 1500, 2500, 3700].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'sine', freq: 1320 + i * 190, freqEnd: 1180 + i * 190, dur: 1.6, gain: 0.022 * vol }); });
      }, this);
      this.later(6200, function () { this.tone({ type: 'sine', freq: 84, freqEnd: 46, dur: 5.0, gain: 0.14 * vol }); this.noise({ filter: 'bandpass', freq: 520, freqEnd: 140, dur: 4.6, gain: 0.05 * vol }); });
    });
    GA.register('br_hourglass_thud', function (vol) {
      this.noise({ freq: 220, freqEnd: 50, dur: 0.7, gain: 0.30 * vol });
      this.tone({ type: 'sine', freq: 70, freqEnd: 34, dur: 0.9, gain: 0.22 * vol });
      this.later(120, function () { this.noise({ filter: 'highpass', freq: 3600, freqEnd: 2200, dur: 1.4, gain: 0.05 * vol }); });
    });
    GA.register('br_hourglass_sand', function (vol) {
      this.noise({ filter: 'bandpass', freq: 3400, freqEnd: 2900, dur: 2.4, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 760, dur: 2.4, gain: 0.03 * vol });
    });
    GA.register('br_hourglass_tick', function (vol) {
      this.tone({ type: 'square', freq: 1900, freqEnd: 1500, dur: 0.025, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 2600, dur: 0.03, gain: 0.07 * vol });
    });
    GA.register('br_hourglass_tock', function (vol) {
      this.tone({ type: 'square', freq: 1250, freqEnd: 980, dur: 0.03, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 1500, dur: 0.035, gain: 0.07 * vol });
    });
    GA.register('br_hourglass_bell', function (vol) {
      this.tone({ type: 'sine', freq: 294, freqEnd: 291, dur: 2.6, gain: 0.17 * vol });
      this.tone({ type: 'sine', freq: 702, freqEnd: 698, dur: 1.7, gain: 0.07 * vol });
      this.tone({ type: 'triangle', freq: 1180, dur: 0.6, gain: 0.03 * vol });
    });
    GA.register('br_hourglass_alarm', function (vol) {
      for (var i = 0; i < 12; i++) this.later(i * 66, function () { this.tone({ type: 'square', freq: 2350, dur: 0.035, gain: 0.03 * vol }); this.tone({ type: 'sine', freq: 3100, dur: 0.05, gain: 0.03 * vol }); });
    });
    GA.register('br_hourglass_ring', function (vol) {
      for (var i = 0; i < 2; i++) this.later(i * 420, function () { for (var k = 0; k < 8; k++) this.later(k * 40, function () { this.tone({ type: 'sine', freq: k % 2 ? 1480 : 1180, dur: 0.05, gain: 0.04 * vol }); }); });
    });
    GA.register('br_hourglass_cuckoo', function (vol) {
      this.tone({ type: 'sine', freq: 784, dur: 0.2, gain: 0.09 * vol });
      this.later(260, function () { this.tone({ type: 'sine', freq: 622, dur: 0.3, gain: 0.09 * vol }); });
    });
    GA.register('br_hourglass_flap', function (vol) {
      for (var i = 0; i < 7; i++) this.later(i * 32, function () { this.noise({ filter: 'bandpass', freq: 1700 + Math.random() * 900, dur: 0.02, gain: 0.08 * vol }); });
    });
    GA.register('br_hourglass_reel', function (vol) {
      for (var i = 0; i < 14; i++) this.later(i * 88, function () { this.noise({ filter: 'bandpass', freq: 2300, dur: 0.02, gain: 0.03 * vol }); });
    });
    GA.register('br_hourglass_honk', function (vol) {
      this.tone({ type: 'sawtooth', freq: 349, dur: 0.34, gain: 0.03 * vol }); this.tone({ type: 'sawtooth', freq: 440, dur: 0.34, gain: 0.03 * vol });
    });
    GA.register('br_hourglass_hop', function (vol) {
      this.tone({ type: 'sine', freq: 320, freqEnd: 640, dur: 0.16, gain: 0.04 * vol });
      this.later(700, function () { this.tone({ type: 'triangle', freq: 240, freqEnd: 180, dur: 0.12, gain: 0.05 * vol }); });
    });
    // the watchmaker's fingernail on the glass
    GA.register('br_hourglass_tink', function (vol) {
      [0, 210].forEach(function (ms) {
        this.later(ms, function () {
          this.tone({ type: 'sine', freq: 2093, freqEnd: 2070, dur: 0.9, gain: 0.08 * vol });
          this.tone({ type: 'sine', freq: 3520, dur: 0.5, gain: 0.04 * vol });
          this.tone({ type: 'sine', freq: 196, freqEnd: 170, dur: 0.5, gain: 0.08 * vol });
        });
      }, this);
    });
    GA.register('br_hourglass_piano', function (vol) {
      [[262, 0], [330, 0], [392, 0], [523, 420], [494, 760], [392, 1100], [440, 1500], [349, 1900], [262, 2300]].forEach(function (n) {
        this.later(n[1], function () { this.tone({ type: 'triangle', freq: n[0], dur: 1.1, gain: 0.045 * vol }); this.tone({ type: 'sine', freq: n[0] * 2, dur: 0.5, gain: 0.015 * vol }); });
      }, this);
    });
    GA.register('br_hourglass_waltz', function (vol) {
      [392, 494, 587, 494, 440, 523].forEach(function (f, i) {
        this.later(i * 270, function () { this.tone({ type: 'triangle', freq: f, dur: 0.3, gain: 0.04 * vol }); if (i % 3 === 0) this.tone({ type: 'sine', freq: f / 4, dur: 0.3, gain: 0.05 * vol }); });
      }, this);
    });
  }

  // ================================================================ rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var child = Rigs.child, point = Rigs.point, approach = Rigs.approach;
    var dist = function (a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); };
    var flat = function (a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); };
    var NEON = { m: 'neon' }, METAL = { m: 'metal' };
    var near = function (ctx, p, r) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && dist(v.eye, p) < r);
    };
    var nearest = function (ctx, p, range) {
      var list = ctx.players ? ctx.players() : [], best = null, bd = range;
      for (var i = 0; i < list.length; i++) {
        if (!list[i].pos) continue;
        var d = dist(list[i].pos, p);
        if (d < bd) { bd = d; best = list[i]; }
      }
      return best;
    };
    /* The flag that is out, if one is: where it is and whose it was. */
    var stray = function (ctx) {
      var list = ctx.flagSpots ? ctx.flagSpots() : [];
      for (var i = 0; i < list.length; i++) if (list[i].state === 'carried' && list[i].pos) return list[i];
      for (i = 0; i < list.length; i++) if (list[i].state === 'dropped' && list[i].pos) return list[i];
      return null;
    };
    var folk = function () { return global.Mannequin && global.RelayFolk ? global.RelayFolk : null; };
    var person = function (pen, f, o, fine) { var F = folk(); return F ? F.person(pen, f, o, fine) : null; };
    var rgbs = {};
    var rgb = function (hex) { return rgbs[hex] || (rgbs[hex] = Rigs.rgb(hex)); };
    /* One of the big baked shapes, where it was modelled (``at`` its origin). */
    var baked = function (pen, name, at, colour, alpha, material, scale) {
      var m = META[name], k = scale || [1, 1, 1];
      if (!m || !pen.r.dynamic[name]) return false;
      pen.r.pushRaw(name, at[0] + m.mid[0] * k[0], at[1] + m.mid[1] * k[1], at[2] + m.mid[2] * k[2], 0, 0, 0,
                    m.size[0] * Math.abs(k[0]), m.size[1] * k[1], m.size[2] * k[2], rgb(colour),
                    alpha === undefined ? 1 : alpha, 0, material || 0, 0, null, false);
      return true;
    };

    // ------------------------------------------------ the study outside
    /* The room the case stands in.  It is a hundred times too big to draw
       where it is, so whatever would lie past the far plane is drawn nearer
       and smaller by the same factor about the eye, which looks exactly the
       same.  It is described in the room's own coordinates -- the case at
       the origin, the desk top at DESK -- and seen through turnAt()'s
       ``room``: when the case is turned over, all of it wheels round. */
    var DESK = -44, PIVOT = [0, 20, 0], LIFT = 430;
    var roomFrame = function (O, T) {
      var c = Rigs.point({ p: [0, 0, 0], r: T.room, s: 1 }, [-PIVOT[0], -PIVOT[1] - T.lift * LIFT, -PIVOT[2]]);
      return { p: [O[0] + PIVOT[0] + c[0], O[1] + PIVOT[1] + c[1], O[2] + PIVOT[2] + c[2]], r: T.room, s: 1 };
    };
    var far = function (pen, f, kind, at, size, colour, o) {
      var c = point(f, at), e = pen.eye || c, lim = Math.max(200, (pen.r.far || 900) * 0.965);
      var r = f.r;
      if (o && (o.rx || o.ry || o.rz)) r = Rigs.mul(r, Rigs.rot(o.rx || 0, o.ry || 0, o.rz || 0));
      var d = [c[0] - e[0], c[1] - e[1], c[2] - e[2]], sum = 0;
      for (var i = 0; i < 3; i++) {
        var along = Math.abs(r[i] * d[0] + r[i + 3] * d[1] + r[i + 6] * d[2]) + size[i] * f.s / 2;
        sum += along * along;
      }
      var reach = Math.sqrt(sum), k = reach > lim ? lim / reach : 1;
      pen.part({ p: [e[0] + d[0] * k, e[1] + d[1] * k, e[2] + d[2] * k], r: r, s: f.s * k }, kind, [0, 0, 0], size,
               colour, o ? { a: o.a, m: o.m, dec: o.dec, dw: o.dw } : null);
    };

    var ROOM = [], UNDER = [];        // (the desk under the case is only there to see once it is off it)
    var put = function (kind, x, y, z, w, h, d, colour, o) { ROOM.push([kind, [x, y, z], [w, h, d], colour, o || null]); };
    (function () {
      var X = 1500, Z = 1250, TOP = 1090, i, j;
      var wall = function (side, u, y, w, h, colour, o) {
        o = o || {};
        var q = { dec: o.dec, m: o.m };
        if (side === 'n') { q.ry = PI; put('box', u, y, Z + 12, w, h, 24, colour, q); }
        if (side === 's') { put('box', u, y, -Z - 12, w, h, 24, colour, q); }
        if (side === 'w') { q.ry = PI / 2; put('box', -X - 12, y, u, w, h, 24, colour, q); }
        if (side === 'e') { q.ry = -PI / 2; put('box', X + 12, y, u, w, h, 24, colour, q); }
      };
      // the long walls: panelling, then paper, then a frieze; the bookcases
      for (i = 0; i < 6; i++) {
        var u = -1250 + i * 500;
        ['n', 's'].forEach(function (s, k) {
          var shelf = (i + k) % 2 === 0;
          wall(s, u, -650, 503, 503, '#3a2218');
          wall(s, u, -150, 503, 503, '#4c2d1f', { dec: 'hourglass_panel' });
          wall(s, u, 350, 503, 503, shelf ? '#3a2218' : '#345049', { dec: shelf ? 'hourglass_books' : 'hourglass_paper' });
          wall(s, u, 850, 503, 503, shelf ? '#3a2218' : '#345049', { dec: shelf ? 'hourglass_books' : 'hourglass_paper' });
        });
      }
      // the short walls: at one end the window and the moon, at the other
      // the shelves where he keeps everybody else's hourglass, all lit up
      for (i = 0; i < 5; i++) {
        var v = -1000 + i * 500;
        wall('w', v, -650, 503, 503, '#3a2218');
        wall('e', v, -650, 503, 503, '#3a2218');
        wall('w', v, -150, 503, 503, '#4c2d1f', { dec: 'hourglass_panel' });
        wall('e', v, -150, 503, 503, '#2c3550', { dec: 'hourglass_panel' });
        for (j = 0; j < 2; j++) {
          wall('w', v, 350 + j * 500, 503, 503, '#6a3a1c', { dec: 'hourglass_shelves', m: 'neon' });
          if (i !== 2) wall('e', v, 350 + j * 500, 503, 503, '#2c4058', { dec: 'hourglass_paper' });
        }
      }
      wall('e', 0, 850, 520, 520, '#1c3a78', { dec: 'hourglass_moon', m: 'neon' });
      wall('e', 0, 330, 520, 520, '#2a4f94', { dec: 'hourglass_roofs', m: 'neon' });
      put('box', X - 20, 600, -285, 60, 1080, 50, '#5a3422'); put('box', X - 20, 600, 285, 60, 1080, 50, '#5a3422');
      put('box', X - 20, 1120, 0, 60, 50, 620, '#5a3422'); put('box', X - 34, 60, 0, 90, 40, 640, '#6a4028');
      [-1, 1].forEach(function (s) {
        put('box', X - 50, 590, s * 390, 60, 1060, 170, '#6d2740');
        put('box', X - 62, 590, s * 350, 60, 1040, 60, '#8a3550');
      });
      // the ceiling and its beams, the carpet a long way down
      for (i = 0; i < 6; i++) {
        for (j = 0; j < 5; j++) {
          put('box', -1250 + i * 500, TOP + 12, -1000 + j * 500, 503, 24, 503, (i + j) % 2 ? '#4a4038' : '#524639');
          put('box', -1250 + i * 500, -900, -1000 + j * 500, 503, 24, 503, (i + j) % 2 ? '#4a2434' : '#54283a');
        }
        put('box', -1250 + i * 500, TOP - 30, 0, 60, 70, 900, '#33201a');
        put('box', -1250 + i * 500, TOP - 30, 860, 60, 70, 800, '#33201a');
        put('box', -1250 + i * 500, TOP - 30, -860, 60, 70, 800, '#33201a');
      }
      // the desk, in planks round where the case stands, the blotter on it
      for (i = -5; i < 5; i++) {
        for (j = -3; j < 3; j++) {
          if (i >= -2 && i < 2 && j >= -1 && j < 1) continue;
          put('box', i * 200 + 100, DESK - 20, j * 220 + 110, 201, 221, 40, (i + j) % 2 ? '#6b4029' : '#734630', { dec: 'planks', rx: -PI / 2 });
        }
      }
      UNDER = [[-200, -110], [200, -110], [-200, 110], [200, 110]].map(function (p) { return ['box', [p[0], DESK - 21, p[1]], [401, 40, 221], '#5f3825', null]; });
      put('box', 0, DESK + 0.6, 372, 760, 1.4, 180, '#2c5a48'); put('box', 0, DESK + 0.6, -372, 760, 1.4, 180, '#2c5a48');
      put('box', 450, DESK + 0.6, 0, 130, 1.4, 920, '#2c5a48'); put('box', -450, DESK + 0.6, 0, 130, 1.4, 920, '#2c5a48');
      put('box', 0, DESK + 1.2, 452, 1020, 1.4, 6, BRASS); put('box', 0, DESK + 1.2, -452, 1020, 1.4, 6, BRASS);
      for (i = -5; i < 5; i++) {
        put('box', i * 200 + 100, DESK - 90, 668, 200, 100, 16, '#56311f'); put('box', i * 200 + 100, DESK - 90, -668, 200, 100, 16, '#56311f');
      }
      // what is on it: books, an ink bottle and its pen, tweezers, a loupe
      var books = [['#8a2e3a', 250, 40], ['#2e5a7a', 230, 34], ['#c08a3a', 240, 46], ['#3a6a4a', 210, 30], ['#6a3a7a', 190, 36]];
      var y = DESK;
      books.forEach(function (b, k) {
        put('box', -560 + (k % 2) * 14, y + b[2] / 2, 420 - (k % 3) * 10, b[1], b[2], 160, b[0], { ry: k * 0.11 - 0.2 });
        put('box', -560 + (k % 2) * 14, y + b[2] / 2, 420 - (k % 3) * 10, b[1] + 4, b[2] - 12, 150, '#f0e2c0', { ry: k * 0.11 - 0.2 });
        y += b[2];
      });
      put('box', 560, DESK + 40, -430, 90, 80, 90, '#28324e', { ry: 0.3 }); put('cyl', 560, DESK + 92, -430, 50, 26, 50, '#28324e');
      put('cyl', 560, DESK + 108, -430, 60, 14, 60, BRASS_DARK, { m: 'metal' });
      put('box', 640, DESK + 6, 120, 16, 10, 330, '#c8d0d8', { ry: 0.5, m: 'metal' });
      put('box', 662, DESK + 16, 132, 16, 10, 330, '#c8d0d8', { ry: 0.56, m: 'metal' });
    })();

    var AMB = {        // the light at the shelves' end, in the middle, at the window's end
      sky: [[0.50, 0.40, 0.29], [0.38, 0.37, 0.41], [0.27, 0.35, 0.53]],
      ground: [[0.30, 0.20, 0.13], [0.21, 0.19, 0.20], [0.12, 0.16, 0.27]],
      fog: [[0.66, 0.44, 0.27], [0.47, 0.41, 0.46], [0.27, 0.35, 0.56]]
    };
    var blend = function (table, w) {
      var a = w < 0 ? table[1] : table[2], b = w < 0 ? table[0] : table[1], k = w < 0 ? -w : 1 - w;
      return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
    };

    Rigs.register('hourglass_world', function (spec, ctx) {
      var O = spec.p;
      var me = { radius: 9000, at: O, kind: 'hourglass_world', w: null, turned: -1 };
      me.update = function (dt, t) {
        var T = turnAt(t);
        if (T.moving && me.turned !== T.k) {
          me.turned = T.k;
          var v = ctx.viewer ? ctx.viewer() : null;
          if (v && v.eye && ctx.sound) ctx.sound('br_hourglass_turn', v.eye, 1.0);
        }
        if (T.thud > 0 && me.landed !== T.k) {
          me.landed = T.k;
          var q = ctx.viewer ? ctx.viewer() : null;
          if (q && q.eye && ctx.sound) ctx.sound('br_hourglass_thud', q.eye, 0.9);
        }
      };
      me.draw = function (pen, t) {
        var T = turnAt(t), F = roomFrame(O, T), r = pen.r, e = pen.eye || O;
        /* The light.  One end of the room is a wall of lit hourglasses, the
           other a window with the moon in it: whichever end of the glass you
           are in, that is the light you are in, and turning the glass over
           changes ends. */
        var toWindow = T.room[0];                       // the window's way (+x in the room) along our x
        var want = clamp((e[0] - O[0]) * toWindow / 130, -1, 1);
        me.w = me.w === null || Math.abs(me.w - want) > 0.9 ? want : approach(me.w, want, 5, 1 / 60);
        r.skyAmbient = blend(AMB.sky, me.w);
        r.groundAmbient = blend(AMB.ground, me.w);
        r.fogColor = blend(AMB.fog, me.w);
        var L = Rigs.point({ p: [0, 0, 0], r: T.room, s: 1 }, [0.42 * me.w, 0.8, 0.40]);
        var ly = Math.max(0.42, Math.abs(L[1])), ll = Math.hypot(L[0], ly, L[2]) || 1;
        r.sky = { top: r.sky.top, horizon: r.sky.horizon, sun: [L[0] / ll, ly / ll, L[2] / ll], clouds: 0, tint: r.sky.tint };
        for (var i = 0; i < ROOM.length; i++) {
          var q = ROOM[i];
          far(pen, F, q[0], q[1], q[2], q[3], q[4]);
        }
        for (i = 0; i < 4 && T.lift > 0.15; i++) far(pen, F, UNDER[i][0], UNDER[i][1], UNDER[i][2], UNDER[i][3], null);
      };
      return me;
    });

    // --------------------------------------------------------- the glass
    /* The bulbs, their highlights -- the window, bent round the inside of
       the glass, sliding as the room turns -- and the brass at both ends. */
    Rigs.register('hourglass_glass', function (spec) {
      var O = spec.p;
      var me = { radius: 9000, at: O, kind: 'hourglass_glass' };
      me.draw = function (pen, t) {
        var T = turnAt(t);
        baked(pen, 'hourglass_bulb_w', O, '#fff0d8', 0.07, 3);
        baked(pen, 'hourglass_bulb_e', O, '#e0f0ff', 0.07, 3);
        // the window's image, bent round the glass on the side the room has
        // it; gone while the case is in the air
        if (T.away < 0.6 && pen.r.dynamic.hourglass_glint_w) {
          var cell = global.Textures && global.Textures.decal(T.away > 0.12 ? 'hourglass_glint2' : 'hourglass_glint');
          var odd = T.room[8] < 0;
          for (var sx = -1; sx <= 1; sx += 2) {
            var name = (sx < 0) !== odd ? 'hourglass_glint_w' : 'hourglass_glint_e', g = META[name];
            pen.r.pushRaw(name, O[0] + (odd ? -1 : 1) * g.mid[0], O[1] + g.mid[1], O[2] + (odd ? -1 : 1) * g.mid[2], 0, odd ? PI : 0, 0,
                          g.size[0], g.size[1], g.size[2], [1, 1, 1], -1, 0, 2, 0, cell, true);
          }
        }
        for (var s = -1; s <= 1; s += 2) {
          var m = META.hourglass_rim;
          if (m && pen.r.dynamic.hourglass_rim) {
            pen.r.pushRaw('hourglass_rim', O[0] + s * (NECK_X + 2.4), O[1] + AXIS, O[2], 0, 0, 0, m.size[0], m.size[1], m.size[2],
                          rgb(s < 0 ? BRASS_LIGHT : '#dfe6f2'), 1, 0, 1, 0, null, false);
          }
          m = META.hourglass_cap;
          if (m && pen.r.dynamic.hourglass_cap) {
            pen.r.pushRaw('hourglass_cap', O[0] + s * (END_X + 3.4 - m.mid[0]), O[1] + AXIS, O[2], 0, s > 0 ? PI : 0, 0,
                          m.size[0], m.size[1], m.size[2], rgb(s < 0 ? BRASS : '#b4c0d6'), 1, 0, 1, 0, null, false);
          }
        }
      };
      return me;
    });

    // --------------------------------------------------------- the river
    /* The sand going through the neck: along its glass tube, out of one
       mouth and down onto the square there, and up off the other square into
       the other mouth.  What falls into a bulb is the other bulb's sand.
       While the case is in the air it hangs where it is, and drifts. */
    var MIX = [];
    (function () {
      var hex = function (c) { return ('0' + Math.round(clamp(c, 0, 1) * 255).toString(16)).slice(-2); };
      for (var i = 0; i <= 12; i++) {
        var a = Rigs.rgb(SAND.red[3]), b = Rigs.rgb(SAND.blue[3]), k = smooth(i / 12);
        MIX.push('#' + hex(lerp(a[0], b[0], k)) + hex(lerp(a[1], b[1], k)) + hex(lerp(a[2], b[2], k)));
      }
    })();
    var hoop = function (pen, O, x, long, wide, high, colour, material) {
      var m = META.hourglass_hoop;
      if (!m || !pen.r.dynamic.hourglass_hoop) return;
      pen.r.pushRaw('hourglass_hoop', O[0] + x, O[1], O[2], 0, 0, 0, long, high, wide, rgb(colour), 1, 0, material === undefined ? 1 : material, 0, null, false);
    };
    Rigs.register('hourglass_river', function (spec, ctx) {
      var O = spec.p, R = spec.tube || 11, X0 = spec.mouth || 58, X1 = spec.reach || 112, Y1 = spec.land || -2;
      var me = { radius: 520, at: O, kind: 'hourglass_river', heard: -10 };
      var grains = [];
      for (var i = 0; i < 64; i++) grains.push({ a: hash(i * 1.7) * TAU, r: 0.35 + hash(i * 3.1) * 0.65, u: hash(i * 5.3), v: 0.8 + hash(i * 7.7) * 0.4, s: 0.5 + hash(i * 9.1) * 0.7 });
      /* The fall's line, s from the mouth (0) to the ground (1). */
      var line = function (sx, s) { return [O[0] + sx * (X0 + 2 + (X1 - X0 - 2) * s), O[1] - (O[1] - Y1) * s * s, O[2]]; };
      me.update = function (dt, t) {
        var T = turnAt(t);
        if (!ctx.viewer || !ctx.sound || Math.abs(T.flow) < 0.3 || t - me.heard < 2.1) return;
        var v = ctx.viewer();
        if (!v || !v.eye) return;
        var sx = v.eye[0] < O[0] ? -1 : 1, p = [O[0] + sx * X1, Y1, O[2]];
        if (dist(v.eye, p) < 90 || dist(v.eye, O) < 70) { me.heard = t; ctx.sound('br_hourglass_sand', dist(v.eye, O) < 70 ? O : p, 0.8); }
      };
      // a capture, and for a while it runs in the colour of whoever made it
      var WON = { red: ['#b0201a', '#d83424', '#f0503a', '#ff7a5a', '#ffb49a'], blue: ['#1650a8', '#2a74d8', '#3f96f4', '#74bcff', '#b8e0ff'] };
      me.event = function (kind, msg) { if (kind === 'flag_capture') { me.won = (msg && msg.team) === 'blue' ? 'blue' : 'red'; me.at2 = Rigs.clock(); } };
      me.draw = function (pen, t) {
        var T = turnAt(t), F = T.flow, f = Math.abs(F), i, k, g, p, won = me.won && Rigs.clock() - me.at2 < 14 ? WON[me.won] : null;
        var run = t * 0.9;
        // in the tube
        var seen = pen.away(O) < 420;
        for (i = 0; i < 12; i++) {
          var x = -53 + i * 9.6, wob = Math.sin(x * 0.21 - t * 5 * T.side) * 0.5 + Math.sin(x * 0.09 - t * 3.1 * T.side) * 0.6;
          var w = (R * 1.02 + wob) * (0.35 + 0.65 * f) + 0.6;
          pen.part({ p: [O[0] + x, O[1] - (R * 0.86 - w / 2) * 0.55, O[2]], r: Rigs.rot(0, 0, PI / 2), s: 1 }, 'cyl', [0, 0, 0], [w, 9.8, w * 1.12], won ? won[2 + i % 2] : MIX[i], won ? NEON : null);
        }
        if (seen) {
          for (i = 0; i < 40; i++) {
            g = grains[i];
            var u = frac(g.u + run * 0.42 * g.v * T.side * (f > 0.02 ? 1 : 0)), gx = -56 + u * 112;
            var hang = T.away * (1 + Math.sin(t * 0.7 + i) * 0.4);
            pen.part({ p: [O[0] + gx, O[1] + Math.sin(g.a + t * 0.3) * R * 0.78 * lerp(g.r * 0.8, 0.95, hang), O[2] + Math.cos(g.a + t * 0.3) * R * 0.78 * lerp(g.r * 0.8, 0.95, hang)],
                       r: Rigs.rot(t * g.v, t, 0), s: 1 }, 'box', [0, 0, 0], [g.s, g.s, g.s], won ? won[4] : MIX[Math.round(u * 12)]);
          }
        }
        var tm = META.hourglass_tube;
        if (tm && pen.r.dynamic.hourglass_tube) {
          pen.r.pushRaw('hourglass_tube', O[0], O[1], O[2], 0, 0, 0, 2 * X0 + 2, 2 * R, 2 * R, [0.92, 0.98, 1], 0.12, 0, 3, 0, null, false);
        }
        for (i = -2; i <= 2; i++) hoop(pen, O, i * 26, 2.6, 2 * R + 1.8, 2 * R + 1.8, i % 2 ? BRASS_DARK : BRASS);
        for (var sx = -1; sx <= 1; sx += 2) {
          hoop(pen, O, sx * (X0 + 1.6), 5.4, 2 * R + 5.4, 2 * R + 5.4, sx < 0 ? BRASS : '#c2cce0');
          hoop(pen, O, sx * (X0 + 4.4), 1.6, 2 * R + 7.6, 2 * R + 7.6, sx < 0 ? BRASS_LIGHT : '#e6ecf8');
          var falls = sx === T.side, sand = won || SAND[(sx < 0) === falls ? 'blue' : 'red'];
          var foot = line(sx, 1);
          if (falls) {
            // a rope of it, its streaks running down, and a curtain of grains
            var m = META.hourglass_fall, cell = global.Textures && global.Textures.decal('hourglass_grain' + Math.floor(t * 11) % 3);
            if (m && pen.r.dynamic.hourglass_fall && f > 0.03) {
              pen.r.pushRaw('hourglass_fall', O[0] + sx * m.mid[0], m.mid[1], O[2] - 0 + m.mid[2], 0, sx < 0 ? PI : 0, 0, m.size[0], m.size[1], m.size[2] * (0.15 + 0.85 * f), rgb(sand[3]), 1, 0, 0, 0, cell, true);
            }
            for (k = 0; k < (seen ? 22 : 8) && f > 0.03; k++) {
              var s0 = frac(hash(k * 2.3) + t * 1.15), s1 = Math.min(1, s0 + 0.09), a = line(sx, s0), b = line(sx, s1), an = hash(k * 5.9) * TAU;
              var r0 = lerp(9.6, 4.6, Math.pow(s0, 0.6)) * (0.15 + 0.85 * f), r1 = lerp(9.6, 4.6, Math.pow(s1, 0.6)) * (0.15 + 0.85 * f);
              pen.rod([a[0], a[1] + Math.sin(an) * r0, a[2] + Math.cos(an) * r0], [b[0], b[1] + Math.sin(an) * r1, b[2] + Math.cos(an) * r1], 0.6 + hash(k) * 0.7, sand[k % 2 ? 4 : 1], null, 'box');
            }
            // where it lands: a cone that builds and slumps, and the dust
            var fill = frac(t / 17), cone = (1.4 + 3.4 * Math.min(1, fill * 1.15) * (fill > 0.9 ? (1 - fill) * 10 : 1)) * (0.3 + 0.7 * f);
            pen.part({ p: [foot[0], foot[1] + cone / 2 - 0.1, foot[2]], r: Rigs.rot(0, t * 0.05, 0), s: 1 }, 'cone', [0, 0, 0], [11 + cone * 1.7, cone, 11 + cone * 1.7], sand[3]);
          } else {
            // rising: the same line, as a slow helix of three ribbons
            for (k = 0; k < 20; k++) {
              s0 = k / 20; s1 = (k + 1) / 20; a = line(sx, s0); b = line(sx, s1);
              for (var q = 0; q < 5; q++) {
                an = q * TAU / 5 + s0 * 9 + t * 2.6;
                var off = lerp(R * 0.55, 6.5, s0) * (0.75 + 0.25 * Math.sin(s0 * 9 - t * 2)); 
                var c2 = an + 0.45, o2 = lerp(R * 0.55, 6.5, s1) * (0.75 + 0.25 * Math.sin(s1 * 9 - t * 2));
                if (f > 0.03) pen.rod([a[0], a[1] + Math.sin(an) * off * 0.6, a[2] + Math.cos(an) * off],
                                      [b[0], b[1] + Math.sin(c2) * o2 * 0.6, b[2] + Math.cos(c2) * o2], lerp(2.6, 0.7, s0) * f, sand[1 + q % 4]);
              }
            }
          }
          if (!seen && pen.away(foot) > 300) continue;
          for (i = 0; i < 64; i++) {
            g = grains[i];
            var way = falls ? 1 : -1;
            var s = frac(g.u + way * run * 0.62 * g.v);
            var still = 1 - Math.min(1, f * 1.6);
            if (still > 0.02) s = lerp(s, g.u, still);
            p = line(sx, falls ? s : s);
            var wide = falls ? 1.6 + s * 3.4 : 1.2 + s * 6.5;
            var ang = g.a + (falls ? 0 : s * 9 + t * 2.6);
            var drift = still * (2 + 5 * g.r) * T.away;
            pen.part({ p: [p[0] + Math.sin(g.a * 3 + t * 0.4) * drift, p[1] + Math.sin(ang) * wide * g.r + Math.sin(t * 0.6 + i) * drift * 0.8, p[2] + Math.cos(ang) * wide * g.r + Math.cos(t * 0.5 + i * 2) * drift],
                       r: Rigs.rot(t * 2 * g.v, t * g.v + i, 0), s: 1 }, 'box', [0, 0, 0], [g.s, g.s, g.s], sand[1 + i % 4]);
          }
          for (i = 0; i < 9; i++) {
            var life = frac(t * 0.55 + i / 9), ga = i * 2.4 + Math.floor(t * 0.55 + i / 9) * 1.3, d = 3 + life * 11;
            pen.part({ p: [foot[0] + Math.cos(ga) * d, foot[1] + 0.8 + life * (falls ? 2.4 : 6), foot[2] + Math.sin(ga) * d], r: Rigs.rot(0, ga, 0), s: 1 },
                     'sph', [0, 0, 0], [3 + life * 5, 1.6 + life * 3, 3 + life * 5], sand[4], { a: 0.30 * (1 - life) * f + 0.001 });
          }
        }
      };
      return me;
    });

    // ----------------------------------------------- the dials' machinery
    /* The two great faces of the neck.  On red's side it is always one minute
       to midnight and the seconds are running out; on blue's midnight has
       just gone.  Round the river's mouth a ring gear turns the train. */
    Rigs.register('hourglass_works', function (spec, ctx) {
      var O = spec.p, sx = spec.side < 0 ? -1 : 1, R = spec.r || 60, K = 0.896;
      var me = { radius: 700, at: O, kind: 'hourglass_works', gone: 0, lost: false };
      var M = sx < 0 ? [BRASS, BRASS_DARK, BRASS_LIGHT] : ['#c2cce0', '#8c9ab8', '#eef3fc'];
      // a point of the dial: clockwise angle from twelve, how far out, how proud
      var at = function (a, r, off) { return [O[0] + sx * off, O[1] + Math.cos(a) * r * K, O[2] - sx * Math.sin(a) * r]; };
      var hand = function (pen, a, r0, r1, w, colour, off, o) {
        pen.rod(at(a, r0, off), at(a, r1, off), w, colour, o || null, 'box');
      };
      me.event = function (kind, msg) {
        if (kind === 'flag_take') { me.lost = (msg && msg.team) === (sx < 0 ? 'red' : 'blue'); me.gone = Rigs.clock(); }
        if (kind === 'flag_return' || kind === 'flag_capture') me.lost = false;
      };
      me.draw = function (pen, t) {
        var T = turnAt(t), sec = frac(t / 60) * TAU, tick = Math.floor(t) + smooth((t - Math.floor(t)) * 6);
        var spin = t * 0.16 * T.side + T.k * 2;
        // the ring gear round the mouth, and the wheels it drives
        hoop(pen, O, sx * 1.6, 2.2, 40, 40 * K, M[0]);
        for (var i = 0; i < 20; i++) {
          var a = spin + i * TAU / 20;
          pen.rod(at(a, 19.4, 1.6), at(a, 22.4, 1.6), 2.6, M[0], METAL, 'box');
          if (i % 4 === 0) pen.rod(at(a, 14.2, 1.4), at(a, 19, 1.4), 1.2, M[1], METAL, 'box');
        }
        var wheels = [[-0.70, 33, 23], [0.0, 32, 21], [0.70, 33, 23], [-1.28, 34, 20], [1.28, 34, 20]];
        for (i = 0; i < wheels.length; i++) {
          var w = wheels[i], c = at(w[0], w[1], 1.5 + (i % 2) * 0.9);
          var turn = -spin * 20 / (w[2] * 0.52) * (i % 2 ? 1 : -1);
          var f = { p: c, r: Rigs.rot(0, sx * PI / 2, 0), s: 1 };
          pen.part(f, 'cog', [0, 0, 0], [w[2], w[2] * K, 1.6], M[i % 2 ? 0 : 1], { rz: turn, m: 'metal' });
          pen.part(f, 'cyl', [0, 0, 1.2], [w[2] * 0.34, 1.4, w[2] * 0.34], M[2], { rx: PI / 2, m: 'metal' });
        }
        // the hands
        var minute, hour, second;
        if (sx < 0) { minute = -TAU / 60 + sec / 60; hour = -0.02; second = sec; }
        else { minute = sec / 60; hour = 0.01; second = Math.floor(t % 60) / 60 * TAU + smooth(frac(t) * 5) * TAU / 60 - TAU / 60; }
        if (me.lost) {                       // the flag under it is out: the hands run
          var h = Rigs.clock() - me.gone;
          minute += h * 2.6; hour += h * 0.5; second += h * 5;
        }
        if (T.moving) { minute += smooth(T.u) * TAU * 2 * T.side; hour += smooth(T.u) * TAU * T.side; }
        hand(pen, hour, -12, 30, 4.4, INK, 4.4); hand(pen, hour, 30, 40, 2.4, INK, 4.4);
        pen.part({ p: at(hour, 32, 4.6), r: Rigs.rot(0, sx * PI / 2, 0), s: 1 }, 'heart', [0, 0, 0], [11, 11 * K, 1.4], INK, { rz: -hour * 1 });
        hand(pen, minute, -14, 48, 3.0, INK, 5.6); hand(pen, minute, 48, R - 1, 1.6, INK, 5.6);
        pen.part({ p: at(minute, 44, 5.8), r: Rigs.rot(0, sx * PI / 2, 0), s: 1 }, 'gem', [0, 0, 0], [7, 9, 1.4], INK, { rz: -minute });
        hand(pen, second, -20, R + 2, 1.0, me.lost ? '#ffffff' : '#e8482e', 6.8, me.lost ? NEON : null);
        pen.part({ p: at(second, -18, 6.8), r: Rigs.rot(0, sx * PI / 2, 0), s: 1 }, 'cyl', [0, 0, 0], [5, 0.9, 5], '#e8482e', { rx: PI / 2 });
        hoop(pen, O, sx * 6.6, 2.0, 31, 31, M[2]);
        void tick;
      };
      return me;
    });

    // ------------------------------------------------------ clocks of all sorts
    var say = function (text, back, ink, aspect) { return 't~' + text + '~' + back + '~' + ink + '~' + aspect.toFixed(2); };
    /* The hours in strokes, laid in ``f``'s x-y plane round (0, 0). */
    var NUM = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'];
    var numeral = function (pen, f, n, a, r, h, z, c) {
      var W = { I: 0.34, V: 0.72, X: 0.76 }, text = NUM[n], total = 0, i;
      for (i = 0; i < text.length; i++) total += W[text[i]] * h;
      var g = child(f, [Math.sin(a) * r, Math.cos(a) * r, z], 0, 0, -a), at = -total / 2;
      var bar = function (x0, y0, x1, y1, w) { var dx = x1 - x0, dy = y1 - y0; pen.part(g, 'box', [(x0 + x1) / 2, (y0 + y1) / 2, 0], [w * h, Math.hypot(dx, dy), 0.08], c, { rz: Math.atan2(-dx, dy) }); };
      for (i = 0; i < text.length; i++) {
        var w = W[text[i]] * h, m = at + w / 2, q = w / 2 - 0.09 * h, t0 = h / 2;
        if (text[i] === 'I') bar(m, -t0, m, t0, 0.18);
        else if (text[i] === 'V') { bar(m - q, t0, m, -t0, 0.18); bar(m + q, t0, m, -t0, 0.12); }
        else { bar(m - q, t0, m + q, -t0, 0.18); bar(m + q, t0, m - q, -t0, 0.12); }
        at += w;
      }
    };
    // a card with a Z on it, for whoever is asleep
    var ZED = say('Z', '#33263a', '#ffe9bc', 1);
    var smoothTick = function (t) { return Math.floor(t) + smooth(frac(t) * 6); };
    var local = function (t) {                    // seconds since midnight, by this screen's own clock
      var d = new Date(t * 1000);
      return d.getHours() * 3600 + d.getMinutes() * 60 + d.getSeconds() + frac(t);
    };
    var teamOf = function (run) { return run < 0 ? 'red' : 'blue'; };
    /* Watching one team's flag: ``me.out`` while it is away from home. */
    var minds = function (me, team) {
      me.out = false; me.since = 0;
      me.event = function (kind, msg) {
        var whose = msg && msg.team;
        if (kind === 'flag_take' && whose === team) { me.out = true; me.since = Rigs.clock(); }
        if ((kind === 'flag_return' || kind === 'flag_capture') && me.out) me.out = false;
      };
      return me;
    };
    /* The hands of a face lying in ``f``'s x-y plane, looking along +z. */
    var hands = function (pen, f, r, h, m, s, ink, red, z) {
      var one = function (a, r0, r1, w, c, dz) {
        var mid = (r0 + r1) / 2;
        pen.part(f, 'box', [Math.sin(a) * mid, Math.cos(a) * mid, z + dz], [w, r1 - r0, 0.05 * r], c, { rz: -a });
      };
      one(h, -0.12 * r, 0.52 * r, 0.12 * r, ink, 0.02 * r);
      one(m, -0.14 * r, 0.8 * r, 0.08 * r, ink, 0.05 * r);
      if (s !== null) one(s, -0.2 * r, 0.86 * r, 0.03 * r, red, 0.08 * r);
    };
    Rigs.register('hourglass_dial', function (spec) {
      var r = spec.r || 2, seed = spec.seed || 0, run = spec.run || 0;
      var me = { radius: r * 8 + 60, at: spec.p, kind: 'hourglass_dial' };
      if (run) minds(me, teamOf(run));
      var rate = spec.how === 'any' ? [1, -1, 7, 40, -13, 1, 0][Math.floor(hash(seed * 3.7) * 7)] : 1;
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), away = pen.away(spec.p);
        if (away > 60 + r * 90) return;
        var fine = away < 30 + r * 26, k, h, m, s;
        if (spec.real) { var w = local(t); h = w / 43200 * TAU; m = w / 3600 * TAU; s = smoothTick(w) / 60 * TAU; }
        else if (run) {
          s = (run < 0 ? smoothTick(t % 60) : smoothTick(t % 60)) / 60 * TAU;
          m = run < 0 ? -TAU / 60 + s / 60 : s / 60; h = run < 0 ? -0.01 : 0.01;
          if (me.out) { var q = Rigs.clock() - me.since; s = q * 9; m = q * 4 * run; h = q * 0.9 * run; }
        } else { var z = t * rate * (Math.abs(rate) > 2 ? 1 : 1) + seed * 977; h = z / 43200 * TAU; m = z / 3600 * TAU; s = Math.abs(rate) > 2 ? null : smoothTick(z) / 60 * TAU; }
        var glow = spec.back || run;
        pen.part(f, 'cyl', [0, 0, 0.08 * r], [r * 2.16, 0.18 * r, r * 2.16], spec.d || BRASS, { rx: PI / 2, m: 'metal' });
        pen.part(f, 'cyl', [0, 0, 0.14 * r], [r * 1.9, 0.12 * r, r * 1.9], me.out ? '#ff8a6a' : (glow ? '#fff0cc' : IVORY), { rx: PI / 2, m: glow ? 'neon' : null });
        for (k = 0; k < 12; k++) {
          if (!fine && k % 3) continue;
          var a = k * TAU / 12, big = k % 3 === 0;
          pen.part(f, 'box', [Math.sin(a) * r * 0.78, Math.cos(a) * r * 0.78, 0.21 * r], [r * (big ? 0.1 : 0.055), r * (big ? 0.22 : 0.15), 0.04 * r], INK, { rz: -a });
        }
        hands(pen, f, r, h, m, fine ? s : null, INK, '#e8482e', 0.22 * r);
        if (fine) pen.part(f, 'cyl', [0, 0, 0.32 * r], [r * 0.16, 0.08 * r, r * 0.16], BRASS, { rx: PI / 2, m: 'metal' });
      };
      return me;
    });

    Rigs.register('hourglass_pendulum', function (spec) {
      var L = spec.long || 5, seed = spec.seed || 0;
      var me = { radius: L + 50, at: spec.p, kind: 'hourglass_pendulum' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 110) return;
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), a = Math.sin(t * PI + seed) * 0.16;
        if (spec.box) {
          pen.part(f, 'box', [0, -L / 2 - 0.1, 0.03], [1.9, L + 0.9, 0.06], '#2a1810');
          pen.part(f, 'box', [0, -L / 2 - 0.1, 0.05], [1.5, L + 0.5, 0.06], '#5a3a22');
        }
        var g = child(f, [0, 0, 0.12], 0, 0, a);
        pen.part(g, 'box', [0, -L * 0.45, 0], [0.12, L * 0.9, 0.06], BRASS, METAL);
        pen.part(g, 'cyl', [0, -L * 0.9, 0.02], [0.95, 0.12, 0.95], BRASS_LIGHT, { rx: PI / 2, m: 'metal' });
      };
      return me;
    });

    /* A clock's train on the wall of the gear hall: wheel driving wheel, and
       the two weights, one going down as the other comes up. */
    Rigs.register('hourglass_train', function (spec) {
      var me = { radius: 90, at: spec.p, kind: 'hourglass_train' };
      var W = [[0, 6.5, 7.4, 0], [-10.6, 9.6, 4.4, 1], [10.6, 9.6, 4.4, 1], [-17.4, 5.0, 3.6, 0], [17.4, 5.0, 3.6, 0], [0, 17.6, 4.0, 1], [-7.4, 17.0, 3.0, 0], [7.4, 17.0, 3.0, 0]];
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw, 1), T = turnAt(t);
        var spin = t * 0.25 * T.side;
        for (var i = 0; i < W.length; i++) {
          var w = W[i], a = spin * 7.4 / w[2] * (w[3] ? -1 : 1) + i;
          pen.part(f, 'cog', [w[0], w[1] - 6, 0.5 + (i % 3) * 0.5], [w[2] * 2.1, w[2] * 2.1, 1.0], [BRASS, COPPER, BRASS_LIGHT][i % 3], { rz: a, m: 'metal' });
          pen.part(f, 'cyl', [w[0], w[1] - 6, 0.9 + (i % 3) * 0.5], [w[2] * 0.6, 0.8, w[2] * 0.6], BRASS_DARK, { rx: PI / 2, m: 'metal' });
          if (w[2] > 4) for (var s = 0; s < 5; s++) { var b = a + s * TAU / 5; pen.part(f, 'cyl', [w[0] + Math.cos(b) * w[2] * 0.6, w[1] - 6 + Math.sin(b) * w[2] * 0.6, 0.98 + (i % 3) * 0.5], [w[2] * 0.36, 0.14, w[2] * 0.36], '#3a2418', { rx: PI / 2 }); }
        }
        var u = 0.5 + 0.5 * Math.sin(t * 0.13);
        for (var sx = -1; sx <= 1; sx += 2) {
          var y = 2 - 12 * (sx > 0 ? u : 1 - u);
          pen.part(f, 'box', [sx * 24, (y + 16) / 2, 1.1], [0.22, 16 - y, 0.22], '#3a3440');
          pen.part(f, 'cyl', [sx * 24, y - 1.6, 1.2], [2.0, 4.0, 2.0], BRASS, METAL);
          pen.part(f, 'cyl', [sx * 24, 16, 0.8], [2.6, 0.7, 2.6], BRASS_DARK, { rx: PI / 2, m: 'metal' });
        }
      };
      return me;
    });

    /* A sand timer: a stack of plates, two bulbs, the sand going down -- and
       turned over when the great one is. */
    Rigs.register('hourglass_timer', function (spec) {
      var s = spec.s || 1, seed = spec.seed || 0;
      var me = { radius: s * 6 + 60, at: spec.p, kind: 'hourglass_timer' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 90 + s * 60) return;
        var T = turnAt(t + hash(seed) * 3), u = clamp(T.into / (PERIOD - TURN), 0, 1);
        var f = child(Rigs.frame(spec.p, seed, s), [0, 1.35, 0], 0, 0, smooth(T.u) * PI);
        var wood = spec.big ? BRASS : '#8a5636', left = 1 - u;
        [-1, 1].forEach(function (k) {
          pen.part(f, 'cyl', [0, k * 1.24, 0], [1.5, 0.2, 1.5], wood, spec.big ? METAL : null);
          pen.part(f, 'cone', [0, k * 0.6, 0], [1.16, 1.1, 1.16], '#e8fbff', { a: 0.28, m: 'glass', rx: k > 0 ? PI : 0 });
        });
        for (var p = 0; p < 3; p++) { var a = p * TAU / 3; pen.part(f, 'box', [Math.cos(a) * 0.62, 0, Math.sin(a) * 0.62], [0.09, 2.4, 0.09], wood); }
        if (T.moving) { pen.part(f, 'sph', [Math.sin(t * 3) * 0.2, Math.sin(t * 2) * 0.5, 0], [0.7, 0.7, 0.7], spec.c || '#ffd35a'); return; }
        if (left > 0.02) pen.part(f, 'cone', [0, 0.06 + left * 0.46, 0], [left * 0.98, left * 0.92, left * 0.98], spec.c || '#ffd35a', { rx: PI });
        pen.part(f, 'cone', [0, -1.12 + u * 0.3, 0], [0.55 + u * 0.5, 0.06 + u * 0.6, 0.55 + u * 0.5], spec.c || '#ffd35a');
        pen.part(f, 'box', [0, -0.5, 0], [0.05, 1.0, 0.05], spec.c || '#ffd35a');
      };
      return me;
    });

    Rigs.register('hourglass_bench', function (spec) {
      var me = { radius: 50, at: spec.p, kind: 'hourglass_bench' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 80) return;
        var f = Rigs.frame(spec.p, 0, 1);
        pen.part(f, 'cyl', [-3, 0.1, 0], [1.6, 0.2, 1.6], BRASS_DARK, METAL);
        pen.rod(point(f, [-3, 0.1, 0]), point(f, [-2.2, 2.2, 0.2]), 0.14, BRASS_DARK);
        pen.part(f, 'cone', [-1.9, 2.2, 0.3], [1.5, 1.0, 1.5], '#2f8a5a', { rx: 0.3 });
        pen.part(f, 'sph', [-1.85, 1.85, 0.4], [0.7, 0.5, 0.7], '#fff2c0', NEON);
        for (var i = 0; i < 4; i++) pen.part(f, 'cog', [0.2 + i * 1.05, 0.62 + (i % 2) * 0.22, 0.1], [1.25, 1.25, 0.22], [BRASS, COPPER, '#c2cce0'][i % 3], { rz: t * (i % 2 ? -1.6 : 1.6) + i * 0.3, m: 'metal' });
        pen.part(f, 'box', [1.8, 0.08, 0.7], [4.2, 0.12, 0.3], '#5a3422');
      };
      return me;
    });

    /* Box trees, cut the only shape anybody here can cut. */
    Rigs.register('hourglass_topiary', function (spec) {
      var me = { radius: 60, at: spec.p, kind: 'hourglass_topiary' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 260) return;
        var f = child(Rigs.frame(spec.p, spec.seed || 0, 1), [0, 0, 0], Math.sin(t * 0.9 + spec.seed) * 0.015, 0, 0);
        pen.part(f, 'box', [0, 0.5, 0], [0.7, 1.4, 0.7], '#7a5030');
        for (var k = 0; k < 3; k++) {
          pen.part(f, 'box', [0, 1.4 + k * 0.72, 0], [4.0 - k * 1.2, 0.8, 4.0 - k * 1.2], k % 2 ? spec.d : spec.c);
          pen.part(f, 'box', [0, 5.7 - k * 0.72, 0], [4.0 - k * 1.2, 0.8, 4.0 - k * 1.2], k % 2 ? spec.d : spec.c);
        }
        pen.part(f, 'box', [0, 3.55, 0], [1.0, 1.0, 1.0], spec.c);
      };
      return me;
    });

    Rigs.register('hourglass_cuckoo', function (spec, ctx) {
      var me = { radius: 50, at: spec.p, kind: 'hourglass_cuckoo', beat: -1 };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 90) return;
        var f = Rigs.frame(spec.p, spec.yaw, 1), into = t % 9, out = into < 3 ? Math.max(0, Math.sin(into * PI / 1.5)) : 0;
        var b = Math.floor(t / 9) * 10 + Math.floor(into / 1.5);
        if (into < 3 && b !== me.beat) { me.beat = b; if (near(ctx, spec.p, 30) && ctx.sound) ctx.sound('br_hourglass_cuckoo', spec.p, 0.7); }
        pen.part(f, 'box', [0, 0, 0.6], [3.2, 3.0, 1.2], WALNUT);
        pen.part(f, 'box', [-1.05, 2.0, 0.65], [2.8, 0.4, 1.6], '#8a5638', { rz: 0.62 }); pen.part(f, 'box', [1.05, 2.0, 0.65], [2.8, 0.4, 1.6], '#8a5638', { rz: -0.62 });
        pen.part(f, 'cyl', [0, -0.4, 1.24], [1.7, 0.1, 1.7], IVORY, { rx: PI / 2 });
        hands(pen, child(f, [0, -0.4, 1.3], 0, 0, 0), 0.8, -t * 0.7, -t * 2.1, null, INK, INK, 0);
        pen.part(f, 'box', [-0.36, 1.1, 1.22 + out * 0.2], [0.7, 0.9, 0.08], '#c8503a', { ry: -out * 1.6 }); pen.part(f, 'box', [0.36, 1.1, 1.22 + out * 0.2], [0.7, 0.9, 0.08], '#c8503a', { ry: out * 1.6 });
        var bird = child(f, [0, 1.05, 0.6 + out * 1.7], 0, 0, 0);
        if (out > 0.05) {
          pen.part(bird, 'box', [0, 0, 0], [0.62, 0.62, 0.9], '#3aa0d8'); pen.part(bird, 'box', [0, 0.45, 0.4], [0.5, 0.46, 0.5], '#58b8ea');
          pen.part(bird, 'box', [0, 0.42, 0.78 + 0], [0.18, 0.12 + 0.1 * Math.abs(Math.sin(t * 9)), 0.34], '#ffb02a'); pen.part(bird, 'box', [0, -0.35, -0.6], [0.44, 0.1, 0.6], '#2a80b8');
          for (var e = -1; e <= 1; e += 2) { pen.part(bird, 'box', [e * 0.27, 0.52, 0.5], [0.05, 0.12, 0.12], '#1a1a1a'); pen.part(bird, 'box', [e * 0.38, 0.05, -0.05], [0.12, 0.4, 0.7], '#2a80b8', { rz: e * Math.sin(t * 16) * 0.5 }); }
        }
        for (var w = -1; w <= 1; w += 2) { var y = -2.6 - 0.9 * Math.sin(t * 0.3 + w); pen.part(f, 'box', [w * 0.7, (y - 1.5) / 2, 0.6], [0.05, -1.5 - y, 0.05], BRASS_DARK); pen.part(f, 'cyl', [w * 0.7, y - 0.5, 0.6], [0.34, 1.1, 0.34], BRASS, METAL); }
      };
      return me;
    });

    /* The tower's works: the great pendulum over the flag, the wheel that
       lets it go tick by tick, the bell that tells everybody. */
    Rigs.register('hourglass_clockwork', function (spec, ctx) {
      var me = minds({ radius: 140, at: spec.p, kind: 'hourglass_clockwork', tolled: -1, ticked: -1 }, teamOf(spec.run));
      me.update = function (dt, t) {
        if (!ctx.sound) return;
        if (me.out) {
          var n = Math.floor((Rigs.clock() - me.since) / 1.6);
          if (n !== me.tolled && n < 9) { me.tolled = n; ctx.sound('br_hourglass_bell', spec.p, 1.0); }
        } else me.tolled = -1;
        var k = Math.floor(t);
        if (k !== me.ticked) { me.ticked = k; if (near(ctx, [spec.p[0], -12, spec.p[2]], 46)) ctx.sound(k % 2 ? 'br_hourglass_tick' : 'br_hourglass_tock', spec.p, 0.9); }
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, 0, 1), fast = me.out ? 2 : 1, a = Math.sin(t * PI * fast) * 0.42;
        var g = child(f, [0, -0.4, 0], 0, 0, a), c = me.out ? '#ff5a3a' : spec.c;
        pen.part(g, 'box', [0, -11.6, 0], [0.9, 23.2, 0.4], BRASS, METAL);
        pen.part(g, 'cyl', [0, -24.2, 0], [7.4, 1.3, 7.4], BRASS_DARK, { rx: PI / 2, m: 'metal' });
        pen.part(g, 'cyl', [0, -24.2, 0], [6.4, 1.5, 6.4], BRASS_LIGHT, { rx: PI / 2, m: 'metal' });
        pen.part(g, 'cyl', [0, -24.2, 0], [3.6, 1.7, 3.6], c, { rx: PI / 2, m: 'neon' });
        // the escape wheel and its anchor, up under the roof
        var step = (Math.floor(t * fast) + smooth(frac(t * fast) * 5)) * TAU / 30;
        pen.part(f, 'cog', [0, -4.2, 2.4], [11, 11, 0.8], BRASS, { rz: step, m: 'metal' });
        pen.part(f, 'cog', [7.6, -3.0, 3.2], [7, 7, 0.8], COPPER, { rz: -step * 1.6, m: 'metal' });
        pen.part(f, 'cog', [-7.6, -3.0, 3.2], [7, 7, 0.8], COPPER, { rz: -step * 1.6 + 0.2, m: 'metal' });
        pen.part(f, 'box', [0, 1.0 - 1.4, 2.4], [8.4, 0.7, 0.9], BRASS_DARK, { rz: a * 0.35, m: 'metal' });
        pen.part(f, 'box', [0, -0.6, 0], [20, 1.0, 1.0], WALNUT);
        // two bells swinging for the flag
        for (var s = -1; s <= 1; s += 2) {
          var b = child(f, [s * 11.5, -0.6, 0], 0, 0, me.out ? Math.sin(t * 6 + s) * 0.7 : Math.sin(t * 0.7 + s) * 0.03);
          pen.part(b, 'bell', [0, -2.6, 0], [4.6, 4.4, 4.6], BRASS, METAL);
          pen.part(b, 'sph', [0, -4.8, 0], [0.9, 0.9, 0.9], BRASS_DARK, METAL);
        }
        // the lamplight standing in the shaft
        pen.part(f, 'cyl', [0, (spec.floor - spec.p[1]) / 2 - 2, 0], [15, spec.p[1] - spec.floor - 6, 15], c, { a: me.out ? 0.10 + 0.05 * Math.sin(t * 8) : 0.055, m: 'neon' });
      };
      return me;
    });

    Rigs.register('hourglass_finial', function (spec) {
      var me = minds({ radius: 900, at: spec.p, kind: 'hourglass_finial' }, spec.p[0] < 0 ? 'red' : 'blue');
      me.draw = function (pen, t) {
        var f = child(Rigs.frame(spec.p, 0, 1), [0, 5.4, 0], 0, t * 0.5, 0), T = turnAt(t);
        pen.part(Rigs.frame(spec.p, 0, 1), 'cyl', [0, 0.8, 0], [1.0, 1.8, 1.0], BRASS, METAL);
        var g = child(f, [0, 0, 0], 0, 0, smooth(T.u) * PI);
        for (var k = -1; k <= 1; k += 2) {
          pen.part(g, 'cyl', [0, k * 3.7, 0], [5.0, 0.6, 5.0], BRASS, METAL);
          pen.part(g, 'cone', [0, k * 1.75, 0], [4.0, 3.4, 4.0], me.out && Math.sin(t * 9) > 0 ? '#ff5a3a' : spec.c, { rx: k > 0 ? PI : 0, m: 'neon' });
        }
        for (var p = 0; p < 4; p++) { var a = p * PI / 2; pen.part(g, 'box', [Math.cos(a) * 2.1, 0, Math.sin(a) * 2.1], [0.3, 7, 0.3], BRASS, METAL); }
        if (me.out) pen.part(f, 'sph', [0, 0, 0], [16, 16, 16], '#ff5a3a', { a: 0.12 + 0.1 * Math.sin(t * 9), m: 'neon' });
      };
      return me;
    });

    /* A page-a-day calendar on the arcade, which has only one day on it, and
       the pages it has lost, away down the wind. */
    Rigs.register('hourglass_calendar', function (spec) {
      var me = { radius: 90, at: spec.p, kind: 'hourglass_calendar' };
      var page = say(spec.side === 'LAST' ? '31 DEC' : '1 JAN', '#fffaf0', '#c8302a', 0.86);
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 190) return;
        var f = Rigs.frame(spec.p, spec.yaw, 1), e = 3.6, into = t % e;
        pen.part(f, 'box', [0, 0, 0.12], [4.6, 5.8, 0.24], WALNUT);
        pen.part(f, 'box', [0, 2.3, 0.4], [4.2, 0.8, 0.4], '#c8302a');
        pen.part(f, 'box', [0, -0.3, 0.32], [3.9, 4.5, 0.2], '#fffaf0', { dec: page });
        var lift = smooth(into / 0.9);
        pen.part(child(f, [0, 1.95, 0.46], -lift * 1.4, 0, 0), 'box', [0, -2.25, 0.03], [3.9, 4.5, 0.04], '#fffaf0', { dec: page });
        for (var i = 0; i < 4; i++) {
          var u = (into + i * e) / (4 * e), a = i * 1.7 + Math.floor(t / e) * 2.3;
          var g = child(f, [(u * 26 + Math.sin(u * 14 + a) * 2.6) * (Math.sin(a) > 0 ? 1 : -1), 1 + u * 12 - u * u * 13 + Math.sin(u * 20 + a) * 0.8, 1.5 + u * 22], u * 18 + a, u * 13, u * 9);
          pen.part(g, 'box', [0, 0, 0], [3.4, 3.9, 0.06], '#fffaf0', { dec: page });
        }
      };
      return me;
    });

    /* The time lock on the end of the gallery: bolts, a wheel somebody inside
       keeps trying, and the works behind it. */
    Rigs.register('hourglass_lock', function (spec) {
      var R = spec.r || 6, me = { radius: 70, at: spec.p, kind: 'hourglass_lock' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 260) return;
        var f = Rigs.frame(spec.p, spec.yaw, 1), i, a;
        pen.part(f, 'cyl', [0, 0, 0.35], [R * 2.2, 0.7, R * 2.2], '#5a5668', { rx: PI / 2, m: 'metal' });
        pen.part(f, 'cyl', [0, 0, 0.7], [R * 1.92, 0.7, R * 1.92], spec.c, { rx: PI / 2, m: 'metal' });
        for (i = 0; i < 12; i++) { a = i * TAU / 12; pen.part(f, 'cyl', [Math.cos(a) * R * 0.86, Math.sin(a) * R * 0.86, 1.1], [0.75, 0.4, 0.75], spec.d, { rx: PI / 2, m: 'metal' }); }
        var g = t * 0.4;
        [[0.46, 0.3, 0.62, 1], [-0.42, 0.36, 0.5, -1.24], [0.1, -0.5, 0.56, -1.1]].forEach(function (w, k) {
          pen.part(f, 'cog', [w[0] * R, w[1] * R, 1.12 + k * 0.12], [w[2] * R, w[2] * R, 0.3], [COPPER, BRASS_DARK, '#c2cce0'][k], { rz: g * w[3], m: 'metal' });
        });
        var hold = t % 7, turn = hold < 2.4 ? Math.sin(hold * PI / 1.2) * 0.9 : (hold < 3.4 ? Math.sin(hold * 40) * 0.05 : 0);
        var wh = child(f, [0, 0, 2.0], 0, 0, turn);
        for (i = 0; i < 4; i++) pen.part(wh, 'box', [0, 0, 0], [R * 0.92, 0.3, 0.3], spec.d, { rz: i * PI / 4, m: 'metal' });
        for (i = 0; i < 8; i++) { a = i * TAU / 8; pen.part(wh, 'sph', [Math.cos(a) * R * 0.48, Math.sin(a) * R * 0.48, 0], [0.7, 0.7, 0.7], spec.d, METAL); }
        pen.part(f, 'cyl', [0, 0, 1.6], [1.5, 1.4, 1.5], '#5a5668', { rx: PI / 2, m: 'metal' });
      };
      return me;
    });

    /* The pendulum in the middle of the neck, hung from the river's tube over
       the glass eye in the floor: its swing goes round with the day, and it
       knocks down a peg at a time as it goes. */
    Rigs.register('hourglass_foucault', function (spec, ctx) {
      var me = { radius: 60, at: spec.p, kind: 'hourglass_foucault', side: 0 }, L = spec.long, R = spec.r;
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 190) return;
        var T = turnAt(t), w = TAU / 7.2, swing = Math.sin(t * w), a = -t / 240 * TAU, amp = Math.asin(R / L) * (1 - T.away * 0.8);
        var s = swing > 0 ? 1 : -1;
        if (s !== me.side) { me.side = s; if (ctx.sound && near(ctx, [spec.p[0], 6, spec.p[2]], 42)) ctx.sound(s > 0 ? 'br_hourglass_tick' : 'br_hourglass_tock', spec.p, 0.8); }
        var f = child(Rigs.frame(spec.p, a, 1), [0, 0, 0], swing * amp, 0, 0);
        pen.part(Rigs.frame(spec.p, 0, 1), 'cyl', [0, -0.5, 0], [3.0, 1.0, 3.0], BRASS, METAL);
        pen.part(f, 'box', [0, -L / 2, 0], [0.22, L, 0.22], BRASS_LIGHT, METAL);
        pen.part(f, 'sph', [0, -L, 0], [4.6, 4.6, 4.6], BRASS, METAL); pen.part(f, 'cyl', [0, -L, 0], [4.9, 0.5, 4.9], BRASS_DARK, METAL); pen.part(f, 'cone', [0, -L - 2.9, 0], [1.0, 1.6, 1.0], BRASS_LIGHT, { rx: PI, m: 'metal' });
        // the pegs round the ring, down where it has been since the hour
        var done = frac(t / 240) * 48;
        for (var i = 0; i < 48; i++) {
          var b = -i / 48 * TAU, down = ((done - i) % 24 + 24) % 24, fell = down < 12 ? smooth(Math.min(1, down * 3)) : 0;
          var g = child(Rigs.frame([spec.p[0] + Math.sin(b) * 14.4, 0, spec.p[2] + Math.cos(b) * 14.4], b, 1), [0, 0, 0], fell * 1.5, 0, 0);
          pen.part(g, 'box', [0, 0.75, 0], [0.34, 1.5, 0.34], i % 4 ? '#fff6df' : '#e8482e');
        }
      };
      return me;
    });

    // ------------------------------------------------- the street, the station
    var hat = function (name) {
      var M = global.Mannequin, F = folk();
      return M && M.HATS[name] ? name : (F && F.HATS[name]) || null;
    };
    var LOST = ['#e8523e', '#3a8ad8', '#ffc83a', '#4ab06a', '#c05ac8', '#ff8a3a', '#3ac8c0', '#f4f0e4'];
    /* Sand running along the ground from a to b: long low tongues of it and
       the grains on top, the way the river runs. */
    var runs = function (pen, a, b, w, t, dir, colours, n, seed) {
      var L = dist(a, b), ux = (b[0] - a[0]) / L, uz = (b[2] - a[2]) / L, yaw = Math.atan2(ux, uz);
      for (var i = 0; i < n; i++) {
        var u = frac(hash(i * 3.7 + seed) + dir * t * (0.055 + 0.03 * hash(i * 1.3)) * 60 / L), off = (hash(i * 7.1 + seed) - 0.5) * w * 0.8;
        off += Math.sin(u * 19 + i) * w * 0.1;
        var p = [a[0] + ux * u * L + uz * off, a[1], a[2] + uz * u * L + ux * off];
        if (pen.away(p) > 170) continue;
        var k = Math.sin(u * PI), big = i % 3 === 0, s = big ? 1 : 0.35;
        pen.part({ p: [p[0], p[1] + (big ? 0.06 + (i % 5) * 0.012 : 0.16), p[2]], r: Rigs.rot(0, yaw, 0), s: 1 }, 'box', [0, 0, 0],
                 [(big ? w * 0.3 : 0.4) * (0.3 + 0.7 * k), big ? 0.1 : 0.3, (big ? 6 : 0.7) * (0.3 + 0.7 * k)], colours[1 + (i % 4)]);
      }
    };
    var sandOf = function (O, falls) { return SAND[(O < 0) === falls ? 'blue' : 'red']; };
    ['hourglass_gutter', 'hourglass_runaway'].forEach(function (kind) {
      Rigs.register(kind, function (spec) {
        var me = { radius: 140, at: [(spec.p[0] + spec.q[0]) / 2, spec.p[1], spec.p[2]], kind: kind };
        me.draw = function (pen, t) {
          var T = turnAt(t), falls = spec.side === T.side;
          runs(pen, spec.p, spec.q, spec.w, t * (0.25 + 0.75 * Math.abs(T.flow)), falls ? 1 : -1, sandOf(spec.side, falls), kind === 'hourglass_runaway' ? 54 : 34, spec.w);
        };
        return me;
      });
    });
    // the aqueduct's channel, and where it spills over into the street
    Rigs.register('hourglass_channel', function (spec, ctx) {
      var me = { radius: 160, at: spec.p, kind: 'hourglass_channel', heard: -9 };
      var S = spec.spill_p;
      me.update = function (dt, t) {
        if (ctx.sound && t - me.heard > 2.6 && near(ctx, [S[0], spec.floor + 4, S[2]], 34)) { me.heard = t; ctx.sound('br_hourglass_sand', S, 0.5); }
      };
      me.draw = function (pen, t) {
        var T = turnAt(t), own = SAND[spec.side < 0 ? 'red' : 'blue'], f = 0.3 + 0.7 * Math.abs(T.flow);
        runs(pen, spec.p, spec.q, spec.w, t, 1, own, 44, 2.0);
        if (pen.away(S) > 200) return;
        var out = spec.side, H = S[1] - spec.floor;
        for (var i = 0; i < 9; i++) {
          var z = S[2] - 2.4 + i * 0.6, w = (0.5 + 0.35 * Math.sin(t * 5 + i * 2)) * f;
          var prev = [S[0] - out * 0.4, S[1] + 0.2, z];
          for (var k = 1; k <= 6; k++) {
            var s = k / 6, q = [S[0] + out * (0.2 + 1.6 * Math.sqrt(s)), S[1] + 0.2 - H * s * s, z + Math.sin(t * 3 + i + k) * 0.12];
            pen.rod(prev, q, w * (1 - 0.35 * s), own[2 + (i + k + Math.floor(t * 9)) % 3], null, 'box'); prev = q;
          }
        }
        pen.part(Rigs.frame([S[0] + out * 1.8, spec.floor + 0.5, S[2]], 0, 1), 'cone', [0, 0, 0], [5.4, 1.4, 6.2], own[3]);
        for (var d = 0; d < 7; d++) { var l = frac(t * 0.6 + d / 7); pen.part(Rigs.frame([S[0] + out * 1.8 + Math.cos(d * 2.4) * (1 + l * 4), spec.floor + 0.6 + l * 2.6, S[2] + Math.sin(d * 2.4) * (1.4 + l * 4)], d, 1), 'sph', [0, 0, 0], [1.2 + l * 2.4, 0.9 + l * 1.4, 1.2 + l * 2.4], own[4], { a: 0.26 * (1 - l) }); }
      };
      return me;
    });

    /* The phone boxes: every so often one of them rings; go near and it stops. */
    Rigs.register('hourglass_phone', function (spec, ctx) {
      var me = { radius: 40, at: spec.p, kind: 'hourglass_phone', rung: -9 }, seed = spec.seed || 0;
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 120) return;
        var into = (t + hash(seed * 2.3) * 40) % 40, ring = into < 9 && into % 3 < 1.6;
        var who = nearest(ctx, spec.p, 13);
        if (ring && !who && t - me.rung > 1.9 && ctx.sound && near(ctx, spec.p, 60)) { me.rung = t; ctx.sound('br_hourglass_ring', spec.p, 0.7); }
        var f = Rigs.frame(spec.p, spec.yaw, 1), j = ring && !who ? Math.sin(t * 60) * 0.09 : 0;
        pen.part(f, 'box', [j, 2.0, 0], [1.1, 0.7, 1.1], ring && !who ? '#fff2c0' : '#c8a860', ring && !who ? NEON : null);
        if (who) {                               // somebody has picked up: hold music
          for (var i = 0; i < 3; i++) { var l = frac(t * 0.4 + i / 3); pen.part(f, 'box', [Math.sin(l * 6 + i * 2) * 1.2, 2.6 + l * 5, 0.4], [0.5, 0.36, 0.16], '#ffe08a', { a: 1 - l, m: 'neon' }); pen.part(f, 'box', [Math.sin(l * 6 + i * 2) * 1.2 + 0.22, 3.1 + l * 5, 0.4], [0.08, 1.0, 0.1], '#ffe08a', { a: 1 - l, m: 'neon' }); }
        }
      };
      return me;
    });

    Rigs.register('hourglass_clerk', function (spec, ctx) {
      var me = { radius: 40, at: spec.p, kind: 'hourglass_clerk', turn: 0 };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 90) return;
        var F = folk(), M = global.Mannequin, f = Rigs.frame(spec.p, spec.yaw, 1);
        pen.part(f, 'bell', [1.9, spec.top + 0.3, 3.6], [0.7, 0.5, 0.7], BRASS, METAL);
        pen.part(f, 'box', [-1.6, spec.top + 0.12, 3.5], [1.8, 0.2, 1.3], '#7a2432'); pen.part(f, 'box', [-1.6, spec.top + 0.24, 3.5], [1.6, 0.08, 1.1], '#fff8e6');
        if (!F) return;
        var who = nearest(ctx, spec.p, 20), k = (t * 0.2) % 1, item = Math.floor(t * 0.2) % LOST.length;
        var o = M.merge(M.idle(t, 4), { hat: 'peaked', hatColour: '#28405c', t: t, kit: ['vest'] });
        if (who) { var l = Rigs.local(f, [who.pos[0] - spec.p[0], 0, who.pos[2] - spec.p[2]]); o.turn = clamp(Math.atan2(l[0], l[2]), -1.1, 1.1); }
        // holds a thing up: is this yours?
        var up = smooth(Math.min(k * 5, (1 - k) * 5));
        o.aimR = [-0.5, 1.4 + up * 1.7, 1.5];
        o.hold = function (pn, h) { pn.part(h, 'box', [0, 0.35, 0.3], [0.8, 0.8, 0.8], LOST[item], { ry: t }); };
        person(pen, f, o);
      };
      return me;
    });
    Rigs.register('hourglass_umbrellas', function (spec) {
      var me = { radius: 30, at: spec.p, kind: 'hourglass_umbrellas' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 80) return;
        var f = Rigs.frame(spec.p, 0, 1);
        pen.part(f, 'cyl', [0, 1.2, 0], [2.6, 2.4, 2.6], '#7a4a2a'); pen.part(f, 'cyl', [0, 2.2, 0], [2.8, 0.3, 2.8], BRASS, METAL);
        for (var i = 0; i < 5; i++) {
          var a = i * TAU / 5, open = smooth(Math.sin(t * 0.7 + i * 1.9) * 2 - 0.7);
          var g = child(f, [Math.cos(a) * 0.7, 2.2, Math.sin(a) * 0.7], Math.sin(a) * 0.35, 0, -Math.cos(a) * 0.35);
          pen.part(g, 'cyl', [0, 1.4, 0], [0.12, 3.0, 0.12], '#3a2a24');
          pen.part(g, 'cone', [0, 2.7 - open * 0.2, 0], [0.5 + open * 2.4, 1.5 - open * 0.6, 0.5 + open * 2.4], LOST[i]);
        }
      };
      return me;
    });
    Rigs.register('hourglass_barrow', function (spec) {
      var me = { radius: 40, at: spec.p, kind: 'hourglass_barrow' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 130) return;
        var f = Rigs.frame(spec.p, 0, 1);
        for (var i = 0; i < 10; i++) {
          var x = -2.7 + (i % 5) * 1.35, z = i < 5 ? -0.8 : 0.8, j = Math.sin(t * 13 + i * 2) > 0.86 ? 0.12 : 0;
          pen.part(f, 'cyl', [x, 0.62 + j, z], [1.05, 0.5, 1.05], LOST[i % 8], { rx: PI / 2 }); pen.part(f, 'cyl', [x, 0.62 + j, z + 0.27], [0.82, 0.06, 0.82], IVORY, { rx: PI / 2 });
          pen.part(f, 'box', [x, 0.75 + j, z + 0.32], [0.07, 0.3, 0.04], INK); pen.part(f, 'box', [x + 0.1, 0.62 + j, z + 0.32], [0.2, 0.07, 0.04], INK);
        }
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 3.1, 2.6, -1.4], [0.2, 5.2, 0.2], '#5a3422');
        for (i = 0; i < 6; i++) pen.part(f, 'box', [-2.75 + i * 1.1, 5.2 + Math.sin(t * 1.4 + i) * 0.05, 0], [1.1, 0.14, 4.2], i % 2 ? '#fff4d8' : '#e8523e', { rx: 0.12 });
      };
      return me;
    });

    // ---- the station
    var DIGIT = function (n) { return say(String(n), '#2a2230', '#ffe9bc', 0.62); };
    Rigs.register('hourglass_board', function (spec, ctx) {
      var me = { radius: 60, at: spec.p, kind: 'hourglass_board', flip: -1 };
      var ROWS = [['8:15 EVERNEAR', 'DELAYED A CENTURY'], ['9:00 TOMORROW', 'CANCELLED'], ['NOON  HIGH', 'BOARDING'], ['12:01 TOO LATE', 'JUST LEFT'], ['ANY  SOMEDAY', 'ON TIME']];
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 90) return;
        var f = Rigs.frame(spec.p, spec.yaw, 1), i, k = Math.floor(t / 9), into = t - k * 9;
        pen.part(f, 'box', [0, 0, 0.3], [15.6, 7.4, 0.6], '#2a2230'); pen.part(f, 'box', [0, 3.2, 0.62], [15.2, 0.9, 0.06], '#7a2432', { dec: say('DEPARTURES', '#7a2432', '#ffe9bc', 16) });
        for (i = 0; i < 5; i++) {
          var fl = into - 5 - i * 0.22, sq = fl > 0 && fl < 1.5 ? Math.abs(Math.cos(fl * 14)) : 1;
          var y = 2.1 - i * 0.98, r = ROWS[(i + (fl > 0.8 ? k + 1 : k)) % 5];
          pen.part(f, 'box', [-3.7, y, 0.62], [7.4, 0.84 * Math.max(0.08, sq), 0.08], '#33263a', { dec: say(r[0], '#33263a', '#ffe9bc', 8.8) });
          pen.part(f, 'box', [3.8, y, 0.62], [7.2, 0.84 * Math.max(0.08, sq), 0.08], '#33263a', { dec: say(r[1], '#33263a', '#ffc04a', 8.6) });
        }
        // the year: it runs, and stops where it likes
        var year = into > 5 ? 1700 + Math.floor(hash(Math.floor(t * 12)) * 700) : 1850 + Math.floor(hash(k * 3.1) * 420);
        for (i = 0; i < 4; i++) pen.part(f, 'box', [-1.2 + i * 0.8, -2.95, 0.62], [0.72, 1.1, 0.1], '#2a2230', { dec: DIGIT(Math.floor(year / Math.pow(10, 3 - i)) % 10) });
        if (into > 5 && into < 6.8) { var b = Math.floor(t * 7); if (b !== me.flip) { me.flip = b; if (ctx.sound && near(ctx, spec.p, 40)) ctx.sound('br_hourglass_flap', spec.p, 0.6); } }
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 6.4, 4.4, 0.3], [0.2, 1.6, 0.2], BRASS, METAL);
      };
      return me;
    });
    Rigs.register('hourglass_backclock', function (spec) {
      var me = { radius: 40, at: spec.p, kind: 'hourglass_backclock' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 110) return;
        var f = Rigs.frame(spec.p, 0, 1), w = -t * 4;
        pen.part(f, 'cyl', [0, -0.9, 0], [0.24, 1.8, 0.24], spec.c, METAL);
        for (var s = 0; s < 2; s++) {
          var g = child(f, [0, -3.6, 0], 0, PI / 2 + s * PI, 0);
          pen.part(g, 'cyl', [0, 0, 0.35], [4.6, 0.7, 4.6], spec.c, { rx: PI / 2, m: 'metal' }); pen.part(g, 'cyl', [0, 0, 0.68], [4.0, 0.12, 4.0], spec.d, { rx: PI / 2, m: 'neon' });
          for (var k = 0; k < 12; k++) { var a = k * TAU / 12; pen.part(g, 'box', [Math.sin(a) * 1.68, Math.cos(a) * 1.68, 0.76], [0.13, 0.42, 0.04], INK, { rz: -a }); }
          hands(pen, g, 1.9, w / 720 * TAU / 6, w / 60 * TAU / 6, w / 60 * TAU, INK, '#e8482e', 0.76);
        }
      };
      return me;
    });
    Rigs.register('hourglass_hangsign', function (spec) {
      var me = { radius: 30, at: spec.p, kind: 'hourglass_hangsign' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 130) return;
        var f = child(Rigs.frame(spec.p, 0, 1), [0, 0, 0], Math.sin(t * 1.1 + spec.seed) * 0.07, 0, 0), one = spec.text.length < 3;
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * (one ? 0.9 : 2.6), -0.6, 0], [0.1, 1.2, 0.1], '#4a4652');
        pen.part(f, 'box', [0, -2.1, 0], [one ? 2.6 : 6.4, 1.9, 0.24], '#33263a', { dec: say(spec.text, '#33263a', '#ffe9bc', one ? 1.37 : 3.37) });
        pen.part(child(f, [0, -2.1, -0.02], 0, PI, 0), 'box', [0, 0, 0.12], [one ? 2.5 : 6.3, 1.8, 0.04], '#33263a', { dec: say(spec.text, '#33263a', '#ffe9bc', one ? 1.37 : 3.37) });
      };
      return me;
    });
    /* Still waiting for the 8:15, still on hold. */
    Rigs.register('hourglass_skeleton', function (spec, ctx) {
      var me = { radius: 30, at: spec.p, kind: 'hourglass_skeleton', look: 0, up: 0, t: 0 }, B = '#f4eedc', D = '#2a2430';
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 110) return;
        var dt = clamp(t - me.t, 0, 0.1); me.t = t;
        var f = Rigs.frame(spec.p, spec.yaw, 1), who = nearest(ctx, spec.p, 15), i;
        var l = who ? Rigs.local(f, [who.pos[0] - spec.p[0], 0, who.pos[2] - spec.p[2]]) : null;
        me.look = approach(me.look, l ? clamp(Math.atan2(l[0], l[2]), -1.3, 1.3) : 0.15 * Math.sin(t * 0.4), 5, dt);
        me.up = approach(me.up, who ? 1 : 0, 6, dt);
        pen.part(f, 'box', [0, 0.35, 0], [1.4, 0.5, 0.9], B);
        for (i = 0; i < 4; i++) pen.part(f, 'box', [0, 1.05 + i * 0.42, 0], [1.5 - i * 0.08, 0.2, 0.9], B);
        pen.part(f, 'box', [0, 1.6, -0.2], [0.26, 2.4, 0.26], B); pen.part(f, 'box', [0, 2.75, -0.05], [2.0, 0.26, 0.5], B);
        for (var s = -1; s <= 1; s += 2) {
          pen.part(f, 'box', [s * 0.45, 0.3, 0.95], [0.3, 0.3, 1.5], B); pen.part(f, 'box', [s * 0.45, -0.65, 1.65], [0.28, 1.7, 0.28], B);
          pen.part(f, 'box', [s * 0.45, -1.4, 1.95 ], [0.36, 0.2, 0.9], D, { rx: s > 0 ? -Math.max(0, Math.sin(t * 5)) * 0.3 : 0 });
        }
        var h = child(f, [0, 3.05, 0], 0.12, me.look, 0);
        pen.part(h, 'box', [0, 0.55, 0], [1.15, 1.05, 1.15], B); pen.part(h, 'box', [0, -0.06, 0.1], [0.8, 0.26, 0.86], B);
        pen.part(h, 'box', [-0.27, 0.6, 0.58], [0.3, 0.34, 0.06], D); pen.part(h, 'box', [0.27, 0.6, 0.58], [0.3, 0.34, 0.06], D); pen.part(h, 'box', [0, 0.32, 0.58], [0.14, 0.16, 0.06], D);
        for (i = 0; i < 4; i++) pen.part(h, 'box', [-0.27 + i * 0.18, 0.02, 0.55], [0.12, 0.16, 0.06], '#ffffff');
        pen.part(h, 'cyl', [0, 1.15, 0], [1.9, 0.12, 1.9], '#3a3440'); pen.part(h, 'cyl', [0, 1.5, 0], [1.1, 0.7, 1.1], '#3a3440'); pen.part(h, 'cyl', [0, 1.26, 0], [1.14, 0.16, 1.14], '#c8302a');
        // the receiver at the ear, its cord away to nowhere; the other hand says one moment
        pen.part(h, 'box', [-0.72, 0.4, 0.15], [0.24, 1.1, 0.3], D); pen.part(h, 'box', [-0.72, 0.85, 0.3], [0.32, 0.34, 0.4], D); pen.part(h, 'box', [-0.72, -0.08, 0.3], [0.32, 0.34, 0.4], D);
        var ear = point(h, [-0.72, 0.1, 0.2]), sh = point(f, [-0.95, 2.7, 0]), el = point(f, [-1.6, 1.7, 0.5]);
        pen.rod(sh, el, 0.24, B, null, 'box'); pen.rod(el, ear, 0.24, B, null, 'box');
        var sh2 = point(f, [0.95, 2.7, 0]), el2 = point(f, [1.5, 1.6, 0.5 + me.up * 0.4]), ha = point(f, [1.3 - me.up * 0.1, lerp(0.7, 3.4, me.up), lerp(1.3, 1.5, me.up)]);
        pen.rod(sh2, el2, 0.24, B, null, 'box'); pen.rod(el2, ha, 0.24, B, null, 'box');
        pen.part(Rigs.frame(ha, 0, 1), 'box', [0, 0.15, 0], [0.34, 0.34, 0.26], B); if (me.up > 0.3) pen.part(Rigs.frame(ha, 0, 1), 'box', [0, 0.55, 0], [0.12, 0.6, 0.12], B);
        var g = child(f, [2.6, 4.7 + Math.sin(t * 1.5) * 0.1, 0.4], 0, 0, 0);
        pen.part(g, 'box', [0, 0, 0], [3.6, 1.1, 0.16], '#fffaf0', { dec: say(who ? 'ONE MOMENT' : 'ON HOLD (1911)', '#fffaf0', '#7a2432', 3.3) });
        pen.part(g, 'box', [-1.5, -0.75, 0], [0.3, 0.5, 0.12], '#fffaf0', { rz: 0.6 });
        // a cobweb from the hat to the bench
        pen.rod(point(h, [0.8, 1.2, 0]), point(f, [2.6, -1.0, -0.8]), 0.04, '#ffffff', { a: 0.5 }); pen.rod(point(h, [0.5, 1.2, -0.4]), point(f, [2.2, 0.4, -0.8]), 0.04, '#ffffff', { a: 0.5 });
      };
      return me;
    });
    /* The passengers: they get about the platform the way a second hand
       does, a step to the tick and stock still between. */
    Rigs.register('hourglass_commuters', function (spec) {
      var me = { radius: spec.half + 40, at: spec.p, kind: 'hourglass_commuters' };
      var WHO = [['bowler', '#2a2430', 'bag'], ['sunhat', '#e8c890', null], ['tophat', '#2a2430', null], ['boater', '#e8d49a', 'bag'], ['peaked', '#28405c', 'flag'], ['beret', '#a02a3a', 'bag'], ['cap', '#4a6a5a', 'bag']];
      me.draw = function (pen, t) {
        var F = folk(), M = global.Mannequin;
        if (!F || pen.away(spec.p) > spec.half + 130) return;
        var T = turnAt(t), k = Math.floor(t), go = smooth(frac(t) * 3.4), H = spec.half - 3, STEP = 2.2;
        for (var i = 0; i < WHO.length; i++) {
          var dir = i % 2 ? 1 : -1, len = 4 * H, d = ((hash(i * 3.3 + spec.seed) * len + (k + go) * STEP) % len + len) % len;
          var x = d < 2 * H ? -H + d : 3 * H - d, face = d < 2 * H ? 1 : -1;
          x *= dir; face *= dir;
          var at = [spec.p[0] + x, spec.p[1], spec.p[2] + (i % 3 - 1) * 1.1];
          if (pen.away(at) > 130) continue;
          var o = M.merge(M.walk((k + go) * PI + PI / 2, 0.42), { hat: hat(WHO[i][0]), hatColour: WHO[i][1], hold: WHO[i][2], t: k });
          if (T.moving) { o = M.merge(M.idle(t, i), { hat: hat(WHO[i][0]), hatColour: WHO[i][1], la: -2.4, ra: -2.4, lx: 0.4, rx: 0.4, nod: -0.4 }); at[1] += T.away * (1.2 + (i % 3)); }
          person(pen, Rigs.frame(at, face > 0 ? PI / 2 : -PI / 2, 1), o, pen.away(at) < 60);
        }
      };
      return me;
    });
    Rigs.register('hourglass_steam', function (spec) {
      var me = { radius: 60, at: spec.p, kind: 'hourglass_steam' }, s = spec.s || 1;
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 330) return;
        for (var i = 0; i < 7; i++) {
          var l = frac(t * 0.16 + i / 7), a = Math.floor(t * 0.16 + i / 7) + i * 2.1;
          pen.part(Rigs.frame([spec.p[0] + Math.sin(a) * l * 4 * s + l * l * 6 * s, spec.p[1] + l * 17 * s, spec.p[2] + Math.cos(a) * l * 3 * s], a, 1), 'sph', [0, 0, 0],
                   [(1.6 + l * 5) * s, (1.4 + l * 4) * s, (1.6 + l * 5) * s], spec.c, { a: 0.42 * (1 - l) * Math.min(1, l * 6) });
        }
      };
      return me;
    });
    Rigs.register('hourglass_teacher', function (spec) {
      var me = { radius: 60, at: spec.p, kind: 'hourglass_teacher' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 190) return;
        var f = Rigs.frame(spec.p, 0, 1), F = folk(), M = global.Mannequin;
        pen.part(f, 'sph', [-1.6, 0.5, 0.2], [0.8, 0.8, 0.8], '#d8302a'); pen.part(f, 'box', [-1.6, 1.0, 0.2], [0.08, 0.3, 0.08], '#5a3a1a');
        var g = child(f, [1.5, 1.2, 0], 0.4, 0, 0); pen.part(g, 'sph', [0, 0, 0], [1.6, 1.6, 1.6], '#3a8ad8'); g = child(g, [0, 0, 0], 0, t * 0.8, 0);
        pen.part(g, 'sph', [0.5, 0.2, 0.4], [0.8, 0.7, 0.8], '#5ab05a'); pen.part(g, 'sph', [-0.5, -0.1, -0.4], [0.8, 0.9, 0.7], '#5ab05a'); pen.part(f, 'cyl', [1.5, 0.15, 0], [0.9, 0.3, 0.9], BRASS, METAL);
        if (F) {
          var o = M.merge(M.idle(t, 2), M.talk(t, 1, 1), { hat: hat('tophat'), hatColour: '#2a2430', hold: F.PROPS.stick, t: t });
          var tap = Math.max(0, Math.sin(t * 2.2));
          o.aimR = [-1.6, 2.4 + tap * 0.4, 0.6]; o.turn = Math.sin(t * 0.5) * 0.5;
          person(pen, Rigs.frame([spec.p[0] - 4.2, spec.floor, spec.p[2] - 2.0], 0.3, 1), o);
        }
        for (var i = 0; i < 3; i++) {                       // paper darts, from nobody
          var u = frac(t * 0.11 + i / 3), a = i * 2.2 + Math.floor(t * 0.11 + i / 3) * 1.9;
          var p = [spec.p[0] + Math.sin(a) * 9 + Math.sin(u * 7 + a) * 7, spec.floor - 6 + Math.sin(u * PI) * 13 + u * 3, spec.p[2] + 17 - u * 24];
          var d = Rigs.frame(p, PI + Math.cos(u * 7 + a) * 0.8, 1), q = child(d, [0, 0, 0], -Math.cos(u * PI) * 0.7, 0, Math.sin(u * 9) * 0.5);
          pen.part(q, 'box', [0.26, 0.05, 0], [0.55, 0.05, 1.5], '#ffffff', { rz: 0.35 }); pen.part(q, 'box', [-0.26, 0.05, 0], [0.55, 0.05, 1.5], '#f0f0ea', { rz: -0.35 }); pen.part(q, 'box', [0, -0.16, -0.1], [0.05, 0.36, 1.3], '#e4e4dc');
        }
      };
      return me;
    });

    // ---- the picture house
    /* The film: four short scenes over and over, in sepia, between scratches. */
    Rigs.register('hourglass_film', function (spec, ctx) {
      var W = spec.w, H = spec.h, me = { radius: 60, at: spec.p, kind: 'hourglass_film', heard: -9 };
      var A = '#fff0cc', M1 = '#c8a878', D = '#3a2a1e';
      me.update = function (dt, t) { if (ctx.sound && t - me.heard > 1.3 && near(ctx, spec.from_p, 38)) { me.heard = t; ctx.sound('br_hourglass_reel', spec.from_p, 0.5); } };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 170) return;
        var f = Rigs.frame(spec.p, 0, 1), sc = Math.floor(t / 7) % 4, u = frac(t / 7), i;
        var flick = 0.92 + 0.08 * Math.sin(t * 47), jump = Math.floor(t * 12) % 29 === 0 ? 0.5 : 0;
        f = child(f, [0, jump, 0], 0, 0, 0);
        var q = function (x, y, w, h, c, z, o) { pen.part(f, 'box', [x, y, 0.05 + (z || 0) * 0.05], [w, h, 0.05], c, o ? { rz: o, m: 'neon' } : NEON); };
        q(0, 0, W, H, flick > 0.98 ? '#fff6dc' : A);
        if (sc === 0) {                                     // the leader, which never gets to one
          var n = 5 - Math.floor(u * 4);
          pen.part(f, 'cyl', [0, 0, 0.16], [H * 0.86, 0.05, H * 0.86], M1, { rx: PI / 2, m: 'neon' }); pen.part(f, 'cyl', [0, 0, 0.2], [H * 0.78, 0.05, H * 0.78], A, { rx: PI / 2, m: 'neon' });
          q(0, 0, W, 0.2, D, 4); q(0, 0, 0.2, H, D, 4); q(0, 0, 0.35, H * 0.8, M1, 5, -u * 4 * TAU);
          pen.part(f, 'box', [0, 0, 0.34], [4.4, 6.4, 0.05], D, { dec: DIGIT(n) });
        } else if (sc === 1) {                              // the train, always coming
          q(0, -H * 0.32, W, H * 0.36, M1, 1); for (i = 0; i < 7; i++) q(-W / 2 + frac(i / 7 + t * 0.05) * W, 0.6 + (i % 3) * 0.8, 3.4, 2.4 + (i % 3), '#d8bc90', 1);
          var x = -W * 0.32 + u * W * 0.5; q(x, -1.2, 9, 3.4, D, 2); q(x - 3, 1.6, 3.4, 2.6, D, 2); q(x + 3.4, 1.2, 1.0, 2.0, D, 2);
          for (i = 0; i < 4; i++) pen.part(f, 'cyl', [x - 3.4 + i * 2.2, -3.2, 0.2], [1.8, 0.05, 1.8], D, { rx: PI / 2, m: 'neon' });
          for (i = 0; i < 4; i++) { var l = frac(t * 0.8 + i / 4); pen.part(f, 'sph', [x + 3.4 - l * 7, 2.6 + l * 3.0, 0.24], [1 + l * 2.4, 0.8 + l * 1.8, 0.1], '#fff8e8', { m: 'neon' }); }
        } else if (sc === 2) {                              // a chase, and then the same chase the other way
          q(0, -H * 0.36, W, H * 0.28, M1, 1); q(W * 0.3, 0, 4, 7, '#d8bc90', 1); q(-W * 0.34, -0.6, 5, 6, '#d8bc90', 1);
          var dir = u < 0.5 ? 1 : -1, px = (frac(u * 2) - 0.5) * W * 0.8 * dir;
          for (i = 0; i < 2; i++) {
            var bx = px - dir * i * 5.6, st = Math.sin(t * 16 + i);
            q(bx, -1.0, 1.4, 2.4, D, 2, -dir * 0.2); q(bx + dir * 0.4, 0.9, 1.1, 1.1, D, 2); q(bx + dir * 0.4, 1.6, i ? 1.8 : 1.3, 0.5, D, 2);
            q(bx + st * 0.7, -2.9, 0.5, 1.7, D, 2, st * 0.7); q(bx - st * 0.7, -2.9, 0.5, 1.7, D, 2, -st * 0.7); q(bx + dir * 1.0, -0.5, 1.7, 0.45, D, 2, st * 0.6);
          }
        } else pen.part(f, 'box', [0, 0, 0.16], [W * 0.8, H * 0.5, 0.05], A, { dec: say(u < 0.6 ? 'THE END' : 'IS NOT YET', '#fff0cc', '#3a2a1e', 3.4), m: 'neon' });
        for (i = 0; i < 3; i++) q((hash(Math.floor(t * 9) + i * 7) - 0.5) * W, 0, 0.07, H, '#8a7258', 7);
        // the beam, and the dust in it
        var P = spec.from_p, C = spec.p;
        [[-1, -1], [1, -1], [-1, 1], [1, 1], [0, 0]].forEach(function (c, k) { pen.rod(P, [C[0] + c[0] * W * 0.42, C[1] + c[1] * H * 0.4, C[2] + 0.6], k === 4 ? 3.6 : 1.8, '#fff2cc', { a: 0.045 * flick, m: 'neon' }); });
        for (i = 0; i < 16; i++) { var s = frac(hash(i) + t * 0.02), w2 = (hash(i * 3) - 0.5) * s; pen.part(Rigs.frame([lerp(P[0], C[0], s) + w2 * W * 0.8, lerp(P[1], C[1], s) + (hash(i * 5) - 0.5) * s * H * 0.8 + Math.sin(t * 0.7 + i) * 0.3, lerp(P[2], C[2], s)], t + i, 1), 'box', [0, 0, 0], [0.12, 0.12, 0.12], '#fff6dc', NEON); }
      };
      return me;
    });
    Rigs.register('hourglass_projector', function (spec) {
      var me = { radius: 40, at: spec.p, kind: 'hourglass_projector' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 110) return;
        var f = Rigs.frame(spec.p, spec.yaw, 1);
        pen.part(f, 'box', [0, 1.1, 0], [1.7, 2.0, 2.8], '#4a4652'); pen.part(f, 'cyl', [0, 1.5, 1.8], [0.9, 1.0, 0.9], BRASS, { rx: PI / 2, m: 'metal' }); pen.part(f, 'cyl', [0, 1.5, 2.34], [0.7, 0.1, 0.7], '#fff8dc', { rx: PI / 2, m: 'neon' });
        for (var s = 0; s < 2; s++) {
          var g = child(f, [0, 3.0, s ? 0.95 : -0.95], 0, 0, 0), a = -t * (s ? 3.1 : 2.6);
          pen.part(g, 'cyl', [0, 0, 0], [2.0, 0.34, 2.0], '#8c9ab8', { rz: PI / 2, m: 'metal' });
          for (var k = 0; k < 3; k++) pen.part(g, 'cyl', [0, Math.cos(a + k * TAU / 3) * 0.56, Math.sin(a + k * TAU / 3) * 0.56], [0.5, 0.4, 0.5], '#2a2430', { rz: PI / 2 });
        }
        for (k = 0; k < 4; k++) { var l = frac(t * 0.3 + k / 4); pen.part(f, 'sph', [0, 2.2 + l * 2.4, -1.4], [0.4 + l, 0.4 + l, 0.4 + l], '#e8e0d0', { a: 0.2 * (1 - l) }); }
      };
      return me;
    });
    Rigs.register('hourglass_popcorn', function (spec, ctx) {
      var me = { radius: 40, at: spec.p, kind: 'hourglass_popcorn' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 100) return;
        var f = Rigs.frame(spec.p, 0, 1), i;
        pen.part(f, 'box', [-1.8, 0.3, 0], [3.0, 0.6, 2.4], spec.c); pen.part(f, 'box', [-1.8, 4.0, 0], [3.2, 0.5, 2.6], spec.c); pen.part(f, 'box', [-1.8, 4.5, 0], [2.4, 0.5, 1.9], '#fff4d8', { dec: say('POP. THEN.', '#fff4d8', '#a02a34', 4.8) });
        for (var sx = -1; sx <= 1; sx += 2) for (var sz = -1; sz <= 1; sz += 2) pen.part(f, 'box', [-1.8 + sx * 1.4, 2.2, sz * 1.1], [0.16, 3.4, 0.16], BRASS, METAL);
        for (i = 0; i < 26; i++) { var pop = Math.max(0, Math.sin(t * 5 + i * 2.9)) * (i % 4 === 0 ? 1.7 : 0.1); pen.part(f, 'box', [-2.9 + hash(i) * 2.2, 0.8 + hash(i * 3) * 0.7 + pop, -0.8 + hash(i * 7) * 1.6], [0.4, 0.36, 0.4], i % 3 ? '#fff6d8' : '#ffe49a', { ry: i }); }
        for (i = 0; i < 4; i++) { pen.part(f, 'box', [0.6 + i * 0.95, 0.65, 0.7], [0.7, 1.3, 0.7], i % 2 ? '#fff4d8' : spec.c); pen.part(f, 'box', [0.6 + i * 0.95, 1.4, 0.7], [0.62, 0.3, 0.62], '#ffe49a'); }
        var F = folk(), M = global.Mannequin;
        if (F) { var who = nearest(ctx, spec.p, 22), o = M.merge(M.idle(t, 7), who ? M.wave(t, -1) : null, { hat: 'peaked', hatColour: '#a02a34', t: t, kit: ['vest'] }); person(pen, Rigs.frame([spec.p[0] + 1.4, spec.p[1] - 3.9, spec.p[2] - 4.4], 0, 1), o); }
      };
      return me;
    });
    Rigs.register('hourglass_marquee', function (spec) {
      var me = { radius: 160, at: spec.p, kind: 'hourglass_marquee' };
      me.draw = function (pen, t) {
        var away = pen.away(spec.p); if (away > 420) return;
        var f = Rigs.frame(spec.p, 0, 1), n = away < 200 ? 26 : 13, H = spec.half;
        for (var i = 0; i <= n; i++) for (var s = -1; s <= 1; s += 2) {
          var on = (i + (s > 0 ? 0 : 2) + Math.floor(t * 7)) % 4 === 0;
          pen.part(f, 'box', [-H + i * 2 * H / n, s * 1.08, 0.2], [0.55, 0.34, 0.4], on ? '#fffbe0' : '#c88a3a', on ? NEON : null);
        }
        // a star at each end, turning
        for (s = -1; s <= 1; s += 2) pen.part(f, 'star', [s * (H - 0.4), 2.6, 0.1], [4.2, 4.2, 0.6], '#ffd23a', { rz: t * 0.7 * s, m: 'neon' });
      };
      return me;
    });

    // --------------------------------------------------------- the Lost Hours
    /* What lies under the glass floor of the gallery: whatever slipped
       through, going slowly by. */
    var thing = function (pen, f, k, c) {
      k = k % 9;
      if (k === 0) { pen.part(f, 'cyl', [0, 0.9, 0], [0.9, 0.16, 0.9], BRASS, { rx: PI / 2, m: 'metal' }); pen.part(f, 'box', [0, -0.3, 0], [0.18, 1.8, 0.16], BRASS, METAL); pen.part(f, 'box', [0.3, -1.0, 0], [0.5, 0.18, 0.16], BRASS, METAL); pen.part(f, 'box', [0.26, -0.6, 0], [0.4, 0.16, 0.16], BRASS, METAL); }
      else if (k === 1) { pen.part(f, 'box', [0, 0.4, 0], [0.8, 1.6, 0.5], c); pen.part(f, 'box', [0.35, -0.6, 0], [1.5, 0.6, 0.5], c); pen.part(f, 'box', [0, 1.05, 0], [0.86, 0.3, 0.56], '#ffffff'); }
      else if (k === 2) { pen.part(f, 'cone', [0, 0.5, 0], [2.6, 0.9, 2.6], c); pen.part(f, 'cyl', [0, -0.5, 0], [0.12, 1.9, 0.12], '#3a2a24'); }
      else if (k === 3) { pen.part(f, 'box', [0, 0, 0], [1.9, 1.2, 0.08], '#fffaf0'); pen.part(f, 'box', [0.6, 0.3, 0.05], [0.36, 0.36, 0.04], c); pen.part(f, 'box', [-0.2, -0.1, 0.05], [0.9, 0.1, 0.04], '#8a8478'); }
      else if (k === 4) { pen.part(f, 'box', [0, 0, 0], [1.7, 1.2, 0.6], c); pen.part(f, 'box', [0, 0.72, 0], [0.7, 0.24, 0.16], '#3a2a24'); }
      else if (k === 5) { pen.part(f, 'cyl', [0, 0, 0], [1.9, 0.12, 1.9], c); pen.part(f, 'cyl', [0, 0.4, 0], [1.1, 0.8, 1.1], c); pen.part(f, 'cyl', [0, 0.2, 0], [1.14, 0.2, 1.14], '#2a2230'); }
      else if (k === 6) { pen.part(f, 'cyl', [0, 0, 0], [1.3, 0.24, 1.3], IVORY, { rx: PI / 2 }); pen.part(f, 'cyl', [0, 0, -0.06], [1.5, 0.26, 1.5], BRASS, { rx: PI / 2, m: 'metal' }); pen.part(f, 'box', [0, 0.2, 0.16], [0.1, 0.5, 0.04], INK); pen.part(f, 'box', [0.15, 0, 0.16], [0.36, 0.1, 0.04], INK); }
      else if (k === 7) { pen.part(f, 'cyl', [-0.5, 0, 0], [0.84, 0.1, 0.84], '#bfe8f4', { rx: PI / 2, a: 0.6 }); pen.part(f, 'cyl', [0.5, 0, 0], [0.84, 0.1, 0.84], '#bfe8f4', { rx: PI / 2, a: 0.6 }); pen.part(f, 'box', [0, 0.1, 0], [0.3, 0.1, 0.1], INK); pen.part(f, 'box', [-0.95, 0.1, -0.4], [0.08, 0.08, 0.9], INK); pen.part(f, 'box', [0.95, 0.1, -0.4], [0.08, 0.08, 0.9], INK); }
      else { pen.part(f, 'box', [0, 0, 0], [1.0, 1.0, 1.0], '#fffaf0'); pen.part(f, 'box', [0, 0, 0.51], [0.24, 0.24, 0.04], INK); pen.part(f, 'box', [0.3, 0.3, 0.51], [0.2, 0.2, 0.04], INK); pen.part(f, 'box', [-0.3, -0.3, 0.51], [0.2, 0.2, 0.04], INK); pen.part(f, 'box', [0, 0.51, 0], [0.24, 0.04, 0.24], INK); }
    };
    Rigs.register('hourglass_below', function (spec) {
      var me = { radius: spec.half + 40, at: spec.p, kind: 'hourglass_below' };
      me.draw = function (pen, t) {
        if (!pen.eye || pen.eye[1] > -8 || pen.eye[1] < -40) return;
        var glow = spec.seed < 0 ? '#9a5a24' : (spec.seed > 0 ? '#2c4a94' : '#5a4a5c'), deep = spec.seed < 0 ? '#7a421a' : (spec.seed > 0 ? '#22397a' : '#463a4c'), W = spec.wide || 15, i, p;
        for (i = 0; i < 12; i++) pen.part(Rigs.frame([spec.p[0] - spec.half + (i + 0.5) * spec.half * 2 / 12, spec.p[1] - 9 - (i % 2) * 0.5, spec.p[2]], 0, 1), 'box', [0, 0, 0], [spec.half * 2 / 12 + 0.1, 1, W + 9], i % 2 ? glow : deep, NEON);
        for (i = 0; i < (spec.wide ? 64 : 46); i++) {
          var u = frac(hash(i * 1.9) + t * 0.004 * (0.6 + hash(i)) * (spec.seed < 0 ? 1 : -1));
          p = [spec.p[0] - spec.half + u * spec.half * 2, spec.p[1] - 2.2 - hash(i * 3.3) * 4.4 + Math.sin(t * 0.4 + i) * 0.4, spec.p[2] + (hash(i * 5.7) - 0.5) * (W - 1)];
          if (pen.away(p) > 62) continue;
          thing(pen, child(Rigs.frame(p, i, 1.15), [0, 0, 0], t * 0.17 + i, t * 0.11, i * 2), i, LOST[i % 8]);
        }
      };
      return me;
    });
    var room = function (kind, range, draw) {
      Rigs.register(kind, function (spec, ctx) {
        var me = { radius: 40, at: spec.p, kind: kind, seen: 0 };
        me.draw = function (pen, t) {
          if (!pen.eye || pen.eye[1] > spec.p[1] + 24 || pen.away(spec.p) > range) return;
          draw(pen, Rigs.frame(spec.p, 0, 1), t, spec, ctx, me, folk(), global.Mannequin);
        };
        return me;
      });
    };
    // 3 A.M.: one customer, asleep; the coffee; the box that plays by itself
    room('hourglass_diner', 95, function (pen, f, t, spec, ctx, me, F, M) {
      if (F) {
        var o = { sit: 'chair', seat: 2.7, lean: 0.75 + Math.sin(t * 0.9) * 0.02, nod: 0.5, hat: hat('fedora'), hatColour: '#4a4038', t: t, aimL: [0.7, 1.3, 1.5], aimR: [-0.7, 1.3, 1.5] };
        person(pen, child(f, [4.6, 0, -2.8], 0, 0, 0), o);
        var w = M.merge(M.idle(t, 5), { hat: hat('visor'), hatColour: '#e8486a', kit: [{ k: 'apron', c: '#fff4f8' }], hold: 'mug', holdColour: '#ffffff', t: t });
        w.aimL = [0.4 + Math.sin(t * 5) * 0.35, 1.5, 1.4]; w.aimR = [-0.3, 1.5, 1.4];
        person(pen, child(f, [Math.sin(t * 0.3) * 5, 0, 5.2], 0, PI, 0), w);
        for (var z = 0; z < 3; z++) { var l = frac(t * 0.3 + z / 3); pen.part(child(f, [4.6 + l * 1.6, 5.0 + l * 3, -1.4], 0, PI, 0), 'box', [0, 0, 0], [0.5 + l * 0.7, 0.5 + l * 0.7, 0.06], '#33263a', { dec: ZED }); }
      }
      for (var i = 0; i < 3; i++) for (var k = 0; k < 3; k++) { var s = frac(t * 0.5 + k / 3 + i * 0.2); pen.part(f, 'sph', [-6 + i * 5, 4.2 + s * 2.2, 1.6 + Math.sin(s * 6 + i) * 0.2], [0.3 + s * 0.5, 0.5, 0.3 + s * 0.5], '#ffffff', { a: 0.4 * (1 - s) }); }
      for (i = 0; i < 3; i++) pen.part(f, 'cyl', [-6 + i * 5, 4.15, 1.6], [0.7, 0.5, 0.7], '#fff8f0');
      for (i = 0; i < 6; i++) pen.part(f, 'box', [13.2 + i * 0.56, 5.0 + (i % 2) * 0.3, 1.85], [0.42, 0.9 + 0.5 * Math.abs(Math.sin(t * 6 + i)), 0.08], ['#ff5aa8', '#3ad8c8', '#8a6aff'][(i + Math.floor(t * 3)) % 3], NEON);
      for (i = 0; i < 2; i++) { var n = frac(t * 0.33 + i / 2); pen.part(f, 'box', [14.6 + Math.sin(n * 7) * 1.2, 6 + n * 5, 2], [0.4, 0.3, 0.1], '#ffd23a', { a: 1 - n, m: 'neon' }); pen.part(f, 'box', [14.78 + Math.sin(n * 7) * 1.2, 6.5 + n * 5, 2], [0.08, 0.9, 0.08], '#ffd23a', { a: 1 - n, m: 'neon' }); }
    });
    // the birthday nobody came to: one guest in a paper hat, the candles still lit
    room('hourglass_party', 95, function (pen, f, t, spec, ctx, me, F, M) {
      var i;
      for (i = 0; i < 7; i++) { var a = i * TAU / 7; pen.part(f, 'cyl', [Math.cos(a) * 1.2, 6.7, Math.sin(a) * 1.2], [0.18, 0.8, 0.18], LOST[i % 7]); pen.part(f, 'teardrop', [Math.cos(a) * 1.2, 7.35, Math.sin(a) * 1.2], [0.22, 0.5 + 0.12 * Math.sin(t * 13 + i * 2), 0.22], '#ffd23a', NEON); }
      for (i = 0; i < 6; i++) { var x = -14 + i * 5.4, y = 11.2 + Math.sin(t * 0.8 + i) * 0.35, z = -7 + (i % 3) * 6; pen.part(f, 'balloon', [x, y, z], [2.2, 2.8, 2.2], LOST[i]); pen.rod(point(f, [x, y - 1.4, z]), point(f, [x + Math.sin(t + i) * 0.4, y - 5.4, z]), 0.05, '#ffffff'); }
      if (F) {
        var who = nearest(ctx, spec.p, 26), pose = who ? M.wave(t, -1) : { nod: 0.35 };
        person(pen, child(f, [0, 0, -7.4], 0, 0, 0), M.merge(M.idle(t, 3), pose, { scale: 0.8, sit: who ? null : 'chair', seat: 1.6, t: t, hat: function (pn, top) { pn.part(top, 'cone', [0, 0.7, 0], [1.0, 1.7, 1.0], '#ff5aa8'); pn.part(top, 'sph', [0, 1.6, 0], [0.4, 0.4, 0.4], '#ffd23a'); } }));
      }
      for (i = 0; i < 14; i++) { var l = frac(t * 0.07 + hash(i)); pen.part(child(f, [(hash(i * 3) - 0.5) * 28, 15 - l * 15, (hash(i * 7) - 0.5) * 18], t * 2 + i, t + i, 0), 'box', [0, 0, 0], [0.36, 0.05, 0.24], LOST[i % 8]); }
    });
    // bedtime: the lamp that puts stars on the ceiling, and what is under the bed
    room('hourglass_bedtime', 95, function (pen, f, t, spec, ctx, me, F, M) {
      var i, L = spec.lamp_p, g = Rigs.frame(L, t * 0.3, 1);
      pen.part(g, 'cyl', [0, 0.5, 0], [1.6, 1.0, 1.6], '#8a5a34'); pen.part(g, 'hemi', [0, 1.5, 0], [1.9, 1.3, 1.9], '#ffe49a', NEON);
      for (i = 0; i < 16; i++) { var a = i * 2.4 + t * 0.12, r = 3 + (i * 1.7) % 11; pen.part(Rigs.frame([spec.p[0] + 4 + Math.cos(a) * r, spec.p[1] + 15.86, spec.p[2] - 4 + Math.sin(a) * r * 0.9], a, 1), 'box', [0, 0, 0], [0.9, 0.06, 0.9], '#fff2b0', { m: 'neon', a: 0.85 }); }
      if (F) person(pen, child(f, [0, 3.5, 3.6], -PI / 2, PI, 0), { t: t, hat: 'beanie', hatColour: '#d8402e', la: 0, ra: 0, bob: Math.sin(t * 0.8) * 0.05 });
      pen.part(f, 'box', [0, 4.4 + Math.sin(t * 0.8) * 0.08, -1.6], [11.4, 1.0, 7.0], spec.seed < 0 ? '#e0503a' : '#3a8ae0'); pen.part(f, 'box', [0, 4.5, 2.2], [11.5, 0.9, 1.0], '#ffffff');
      for (i = 0; i < 3; i++) { var l = frac(t * 0.25 + i / 3); pen.part(child(f, [2 + l * 3, 6 + l * 5, 3], 0, PI, 0), 'box', [0, 0, 0], [0.6 + l, 0.6 + l, 0.06], '#33263a', { dec: ZED }); }
      var who = nearest(ctx, spec.p, 15), blink = frac(t * 0.23) > 0.94 ? 0.1 : 1, open = who ? 1 : 0.35 * (Math.sin(t * 0.5) > 0.4 ? 1 : 0);
      for (i = -1; i <= 1; i += 2) if (open > 0.05) { pen.part(f, 'box', [i * 0.9 + 1, 1.1, -5.07], [0.9, 0.7 * open * blink, 0.06], '#c8ff5a', NEON); pen.part(f, 'box', [i * 0.9 + 1 + Math.sin(t) * 0.15, 1.1, -5.12], [0.24, 0.6 * open * blink, 0.06], '#1a1a1a'); }
      var c = child(f, [13, 0, -4.6], 0, Math.sin(t * 0.6) * 0.1, 0);      // a night train round the bricks
      var d = t * 0.7; pen.part(child(c, [Math.cos(d) * 3.4, 0.5, Math.sin(d) * 3.4], 0, -d, 0), 'box', [0, 0, 0], [0.8, 0.9, 1.6], '#d8402e'); pen.part(child(c, [Math.cos(d - 0.5) * 3.4, 0.4, Math.sin(d - 0.5) * 3.4], 0, -d + 0.5, 0), 'box', [0, 0, 0], [0.8, 0.7, 1.4], '#3a8ad8');
    });
    // the waiting room: some of them have been here some time
    room('hourglass_waiting', 95, function (pen, f, t, spec, ctx, me, F, M) {
      var i;
      if (F) {
        var H = [['bowler', '#2a2430'], ['sunhat', '#e8c890'], ['cap', '#3a6a8a']];
        [-13, -4.2, 9].forEach(function (x, k) {
          var o = M.merge(M.idle(t, k * 3), { sit: 'chair', seat: 1.8, hat: H[k][0], hatColour: H[k][1], t: t });
          if (k === 1) { o.aimR = [-0.4, 1.5, 1.3]; o.aimL = [0.4, 1.5, 1.3]; o.hold = F.PROPS.book; o.holdColour = '#7a2432'; o.nod = 0.4; }
          if (k === 0) { o.lean = 0.25; o.rl = -0.0 - Math.max(0, Math.sin(t * 7)) * 0.14; }
          if (k === 2) { o.nod = 0.5 + Math.sin(t * 0.7) * 0.12; o.tilt = 0.3; }
          person(pen, child(f, [x, 0, 0], 0, 0, 0), o);
        });
      }
      var b = '#f4eedc', g = child(f, [13.4, 1.8, 0.2], 0, -0.2, 0);          // the one who was here first
      pen.part(g, 'box', [0, 0.35, 0], [1.3, 0.5, 0.8], b); for (i = 0; i < 4; i++) pen.part(g, 'box', [0, 1.0 + i * 0.42, 0.05], [1.5 - i * 0.1, 0.18, 0.8], b); pen.part(g, 'box', [0, 1.4, -0.2], [0.24, 2.4, 0.24], b);
      pen.part(g, 'box', [0.25, 3.25, 0.1], [1.1, 1.1, 1.1], b, { rz: -0.35 }); pen.part(g, 'box', [0.0, 3.3, 0.68], [0.28, 0.32, 0.05], INK); pen.part(g, 'box', [0.55, 3.2, 0.68], [0.28, 0.32, 0.05], INK);
      for (var s = -1; s <= 1; s += 2) { pen.part(g, 'box', [s * 0.45, 0.25, 0.9], [0.28, 0.28, 1.4], b); pen.part(g, 'box', [s * 0.45, -0.8, 1.55], [0.26, 1.8, 0.26], b); pen.part(g, 'box', [s * 0.95, 1.4, 0.5], [0.22, 0.22, 1.5], b, { rx: 0.7 }); }
      pen.part(g, 'box', [0, 1.0, 1.1], [1.6, 0.08, 1.2], '#3a8ad8', { rx: -0.5 });
      var K = spec.tank_p;                                          // the tank, and who is in it
      for (i = 0; i < 6; i++) { var u = Math.sin(t * (0.3 + hash(i) * 0.4) + i * 2), dir = Math.cos(t * (0.3 + hash(i) * 0.4) + i * 2) > 0 ? 1 : -1; var fi = child(Rigs.frame([K[0] + u * 1.7, K[1] - 0.9 + (i % 4) * 0.55, K[2] + 0.12], 0, 1), [0, 0, 0], 0, 0, Math.sin(t * 5 + i) * 0.1); pen.part(fi, 'box', [0, 0, 0], [0.5, 0.3, 0.06], ['#ff8a2a', '#ffd23a', '#ff5aa8'][i % 3]); pen.part(fi, 'box', [-dir * 0.32, 0, 0], [0.2, 0.34, 0.05], '#ffffff'); }
      for (i = 0; i < 4; i++) { var l = frac(t * 0.5 + i / 4); pen.part(Rigs.frame([K[0] + 1.6, K[1] - 1.3 + l * 2.6, K[2] + 0.14], 0, 1), 'box', [0, 0, 0], [0.14, 0.14, 0.05], '#ffffff', { a: 0.8 }); }
      var c = child(f, [0, 13.6, -1.95], 0, 0, 0);
      pen.part(c, 'cyl', [0, 0, 0.1], [2.6, 0.2, 2.6], '#2a6a5a', { rx: PI / 2 }); pen.part(c, 'cyl', [0, 0, 0.22], [2.2, 0.1, 2.2], '#ffffff', { rx: PI / 2 }); hands(pen, c, 1.0, 3.4, 5.9 + Math.sin(t * PI) * 0.05, null, INK, INK, 0.28);
    });
    // happy hour, with no end to it
    room('hourglass_disco', 105, function (pen, f, t, spec, ctx, me, F, M) {
      var i, y0 = spec.floor - spec.p[1];
      pen.part(f, 'cyl', [0, -0.7, 0], [0.1, 1.4, 0.1], '#4a4652');
      var ball = child(f, [0, -2.8, 0], 0, t * 0.8, 0); pen.part(ball, 'sph', [0, 0, 0], [3.0, 3.0, 3.0], '#c8d0e0', METAL);
      for (i = 0; i < 18; i++) { var la = Math.asin((i + 0.5) / 9 - 1), lo = i * 2.4; pen.part(ball, 'box', [Math.cos(la) * Math.cos(lo) * 1.5, Math.sin(la) * 1.5, Math.cos(la) * Math.sin(lo) * 1.5], [0.42, 0.42, 0.42], ['#ffffff', '#ff5aa8', '#3ad8c8', '#ffd23a'][(i + Math.floor(t * 4)) % 4], NEON); }
      for (i = 0; i < 14; i++) { var a = i * TAU / 14 + t * 0.8, r = 5 + (i % 4) * 2.2; pen.part(f, 'box', [Math.cos(a) * r, y0 + 0.14 + (i % 3) * 0.02, Math.sin(a) * r * 0.8], [1.1, 0.05, 1.1], ['#ffffff', '#ff8ac8', '#8af0e0'][i % 3], { m: 'neon', a: 0.75, ry: a }); }
      for (i = 0; i < 3; i++) pen.rod(point(f, [0, -2.8, 0]), point(f, [Math.cos(t * 0.8 + i * 2.1) * 9, y0 + 0.2, Math.sin(t * 0.8 + i * 2.1) * 7]), 0.7, ['#ff5aa8', '#3ad8c8', '#ffd23a'][i], { a: 0.16, m: 'neon' });
      if (!F) return;
      var beat = t * 4.2, H = [['sunhat', '#ffd23a'], ['cowboy', '#c05ac8'], ['tophat', '#2a2430'], ['headband', '#3ad8c8']];
      for (i = 0; i < 4; i++) {
        var b = beat + i * 0.6, u = Math.sin(b), o = { hat: H[i][0], hatColour: H[i][1], t: t, bob: -Math.abs(u) * 0.22, twist: u * 0.35, lk: 0.3 + 0.2 * u, rk: 0.3 - 0.2 * u, ll: -0.15 - u * 0.12, rl: -0.15 + u * 0.12, spread: 0.12 };
        if (i % 2) { o.la = -2.6 + u * 0.3; o.ra = -0.6 - u * 0.5; } else { o.la = -1.2 + u * 0.7; o.ra = -1.2 - u * 0.7; o.lx = 0.4; o.rx = 0.4; }
        person(pen, child(f, [-4.4 + i * 3.0, y0 + 0.08, (i % 2 ? 2.6 : -2.4)], 0, Math.sin(t * 0.4 + i) + i, 0), o);
      }
      person(pen, child(f, [-15.6, y0, 2 + Math.sin(t * 0.5) * 4], 0, PI / 2, 0), M.merge(M.idle(t, 9), { hold: F.PROPS.tray, aimR: [-0.9, 2.4, 1.0], hat: null, kit: ['vest'], t: t }));
    });
    // rush hour, all of it, in here
    room('hourglass_jam', 100, function (pen, f, t, spec, ctx, me, F, M) {
      var i, C = [[-9, -6.5], [1.5, -6.5], [-4, 6], [7.6, 6]], o = spec.seed < 0 ? -1 : 1;
      C.forEach(function (c, k) {
        var x = -c[0] * -o, z = -c[1];
        var on = Math.sin(t * 1.3 + k * 1.9) > -0.2;
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [x - o * 4.62, 2.3, z + s * 1.6], [0.12, 0.66, 1.1], on ? '#ff3a2a' : '#7a1a14', on ? NEON : null);
        for (i = 0; i < 3; i++) { var l = frac(t * 0.5 + i / 3 + k * 0.2); pen.part(f, 'sph', [x - o * (5 + l * 2.4), 0.9 + l * 1.2, z + 1.4], [0.5 + l * 1.2, 0.5 + l, 0.5 + l * 1.2], '#c8ccd2', { a: 0.3 * (1 - l) }); }
      });
      var g = Math.floor(t / 6) % 3 ? 0 : 1;                          // it never gets past amber
      pen.part(f, 'box', [o * 13.94, 8.2, 0.5], [0.12, 1.1, 0.9], g ? '#5a1a14' : '#ff3a2a', g ? null : NEON); pen.part(f, 'box', [o * 13.94, 6.8, 0.5], [0.12, 1.1, 0.9], g ? '#ffb02a' : '#5a4a1a', g ? NEON : null);
      if (F) person(pen, child(f, [o * -1, 0, 0.6], 0, PI / 2 * o, 0), M.merge(M.talk(t, 3, 1), M.talk(t + 1, 5, -1), { hat: 'peaked', hatColour: '#28405c', nod: -0.1, turn: Math.sin(t) * 0.7, t: t }));
      if (ctx.sound && near(ctx, spec.p, 34) && t - me.seen > 5 + hash(Math.floor(t)) * 6) { me.seen = t; ctx.sound('br_hourglass_honk', spec.p, 0.6); }
    });
    // the Daylight Savings Bank: what they saved, in the vault
    room('hourglass_daylight', 95, function (pen, f, t, spec, ctx, me, F, M) {
      var i;
      [-5, 0, 5].forEach(function (x, k) {
        for (i = 0; i < 5; i++) pen.part(f, 'cyl', [x + Math.sin(i * 2.4) * 0.8, 0.25 + i * 0.3, -0.2 + Math.cos(i * 2.4) * 0.6], [1.5, 0.28, 1.5], i % 2 ? '#ffd23a' : '#fff0a0', NEON);
        var y = 3.4 + Math.sin(t * 0.9 + k * 2) * 0.4, g = child(f, [x, y, 0], 0, 0, t * 0.4 + k);
        pen.part(g, 'cyl', [0, 0, 0], [1.6, 0.4, 1.6], '#ffd23a', { rx: PI / 2, m: 'neon' }); for (i = 0; i < 8; i++) pen.part(g, 'box', [Math.cos(i * PI / 4) * 1.3, Math.sin(i * PI / 4) * 1.3, 0], [0.7, 0.2, 0.2], '#ffb02a', { rz: i * PI / 4, m: 'neon' });
        pen.part(f, 'cyl', [x, 5.6, 0], [3.4, 11, 3.4], '#ffe28a', { a: 0.10, m: 'neon' });
      });
      if (F) { var who = nearest(ctx, spec.p, 24), o = M.merge(M.idle(t, 6), { hat: hat('visor'), hatColour: '#3a7a4a', t: t }); if (who) o = M.merge(o, M.talk(t, 1, 1)); else { o.nod = 0.35; o.aimR = [-0.2 + Math.sin(t * 6) * 0.2, 1.5, 1.4]; o.aimL = [0.4, 1.5, 1.4]; } person(pen, child(f, [2.4, -2.6, -3.0], 0, PI, 0), o); }
    });
    // the witching hour
    room('hourglass_witching', 95, function (pen, f, t, spec, ctx, me, F, M) {
      var i;
      for (i = 0; i < 9; i++) { var l = frac(t * (0.4 + hash(i) * 0.4) + hash(i * 3)), a = i * 2.4; pen.part(f, 'sph', [Math.cos(a) * 1.7, 0.1 + l * 0.9, Math.sin(a) * 1.7], [0.9 * l + 0.2, 0.8 * l + 0.2, 0.9 * l + 0.2], '#a8ff7a', { m: 'neon', a: 0.9 }); }
      for (i = 0; i < 8; i++) { l = frac(t * 0.2 + i / 8); a = i * 1.9 + l * 5; pen.part(f, 'sph', [Math.cos(a) * (1 + l * 2.4), 1 + l * 9, Math.sin(a) * (1 + l * 2.4)], [1 + l * 2.6, 0.9 + l * 1.8, 1 + l * 2.6], i % 2 ? '#8aff6a' : '#b07aff', { a: 0.22 * (1 - l) }); }
      if (F) {
        var o = { t: t, lean: 0.22, nod: 0.2, hat: function (pn, top) { pn.part(top, 'cyl', [0, -0.02, 0], [2.5, 0.12, 2.5], '#2a1c44'); pn.part(top, 'cone', [0, 1.0, 0], [1.4, 2.1, 1.4], '#2a1c44', { rz: 0.12 }); pn.part(top, 'cyl', [0, 0.2, 0], [1.36, 0.3, 1.36], '#b07aff'); } };
        var st = t * 1.5; o.aimR = [-0.3 + Math.cos(st) * 0.5, 1.2, 1.4 + Math.sin(st) * 0.4]; o.aimL = [0.3 + Math.cos(st) * 0.5, 1.4, 1.4 + Math.sin(st) * 0.4];
        o.hold = function (pn, h) { pn.part(h, 'box', [0.1, -0.8, 0.5], [0.2, 4.0, 0.2], '#8a5a34', { rx: -0.3 }); };
        person(pen, child(f, [0, -3.8, 5.2], 0, PI, 0), o);
      }
      var bx = Math.sin(t * 0.5) * 6 + 8, g = child(f, [bx, -3.7, 5], 0, t * 0.2, Math.sin(t * 4) * 0.35);      // a broom that does its own sweeping
      pen.part(g, 'cyl', [0, 3.4, 0], [0.24, 5.0, 0.24], '#a87a44'); pen.part(g, 'box', [0, 0.7, 0], [1.4, 1.5, 0.7], '#e0b860'); pen.part(g, 'box', [0, 1.5, 0], [1.1, 0.2, 0.76], '#7a2432');
      for (i = 0; i < 4; i++) { a = t * (1.1 + i * 0.17) + i * 1.7; var b = child(f, [Math.cos(a) * (6 + i * 2) + 6, 8 + Math.sin(a * 2 + i) * 1.6, Math.sin(a) * (4 + i)], 0, -a, 0), w = Math.sin(t * 15 + i) * 0.7; pen.part(b, 'box', [0, 0, 0], [0.5, 0.6, 0.8], '#3a2a56'); pen.part(b, 'box', [-0.9, 0, 0], [1.4, 0.1, 0.8], '#4a3a6a', { rz: -w }); pen.part(b, 'box', [0.9, 0, 0], [1.4, 0.1, 0.8], '#4a3a6a', { rz: w }); pen.part(b, 'box', [-0.13, 0.12, 0.42], [0.1, 0.1, 0.04], '#ffd23a', NEON); pen.part(b, 'box', [0.13, 0.12, 0.42], [0.1, 0.1, 0.04], '#ffd23a', NEON); }
    });
    /* The Small Hours' sheep: over the fence, one, and the next, and the
       count of them on the gate.  Stand and look and they look back. */
    Rigs.register('hourglass_sheep', function (spec, ctx) {
      var Fa = global.Fauna, me = { radius: 60, at: spec.p, kind: 'hourglass_sheep', blocks: true, said: -1 };
      if (!Fa) return null;
      var flock = [], n = 4, EACH = 3.2, i;
      for (i = 0; i < n; i++) flock.push({ A: Fa.quad('sheep', i * 3 + 1), S: Fa.state([spec.p[0], spec.p[1], spec.p[2]], 0, i) });
      var way = function (u, k) {                       // u 0..1 across the meadow, a hop in the middle
        var z = lerp(-spec.span / 2, spec.span / 2, u), h = Math.abs(z) < 4.2 ? 5.0 * (1 - (z / 4.2) * (z / 4.2)) : 0;
        return [spec.p[0] + (k % 2 ? 0.7 : -0.7), spec.p[1] + h, spec.p[2] + z];
      };
      me.draw = function (pen, t) {
        if (!pen.eye || pen.eye[1] > 0 || pen.away(spec.p) > 110) return;
        var count = Math.floor(t / EACH), who = nearest(ctx, spec.p, 24);
        for (i = 0; i < n; i++) {
          var u = frac((t / EACH + i) / n), p = way(u, i), s = flock[i];
          Fa.drive(s.A, s.S, p, clamp(t - (s.t || t), 0.001, 0.1), t, who ? { look: [who.pos[0], who.pos[1] + 4, who.pos[2]], alert: 0.7 } : null);
          s.t = t; Fa.draw(pen, s.A, s.S, t, Fa.lod(pen, p));
        }
        pen.blocks = false;
        var g = Rigs.frame([spec.p[0] + (spec.seed < 0 ? 2.8 : -2.8), spec.p[1] + 5.4, spec.p[2] + 5.0], spec.seed < 0 ? PI / 2 : -PI / 2, 1);
        pen.part(g, 'box', [0, -2.6, -0.1], [0.4, 5.4, 0.3], '#f8f0e0'); pen.part(g, 'box', [0, 0.6, 0], [4.4, 2.0, 0.3], '#2a3a86');
        for (i = 0; i < 4; i++) pen.part(g, 'box', [-1.5 + i * 1.0, 0.6, 0.18], [0.92, 1.5, 0.06], '#2a2230', { dec: DIGIT(Math.floor(count / Math.pow(10, 3 - i)) % 10) });
        pen.blocks = true;
        if (count !== me.said) { me.said = count; if (ctx.sound && near(ctx, spec.p, 30)) ctx.sound('br_hourglass_hop', spec.p, 0.6); }
      };
      return me;
    });

    // ------------------------------------------------------- out on the sand
    /* The alarm clocks.  Each goes off when it feels like it; the big one on
       top goes off when that side's flag is taken. */
    Rigs.register('hourglass_alarm', function (spec, ctx) {
      var r = spec.r, seed = spec.seed || 0, me = { radius: 60 + r * 4, at: spec.p, kind: 'hourglass_alarm', heard: -9 };
      if (spec.king) minds(me, spec.p[0] < 0 ? 'red' : 'blue');
      me.draw = function (pen, t) {
        var away = pen.away(spec.p); if (away > 420) return;
        var e = 17 + hash(seed) * 20, into = (t + hash(seed * 3) * e) % e, ring = spec.king ? me.out && Rigs.clock() - me.since < 14 : into < 2.4;
        if (ring && ctx.sound && t - me.heard > 0.9 && near(ctx, spec.p, spec.king ? 150 : 55)) { me.heard = t; ctx.sound('br_hourglass_alarm', spec.p, spec.king ? 0.9 : 0.4); }
        var j = ring ? Math.sin(t * 70) * 0.05 * r : 0, f = child(Rigs.frame(spec.p, 0, 1), [0, ring ? Math.abs(j) : 0, 0], 0, 0, ring ? Math.sin(t * 55) * 0.05 : 0);
        for (var s = -1; s <= 1; s += 2) {
          var g = child(f, [0, 0, s * 1.72], 0, s > 0 ? 0 : PI, 0);
          pen.part(g, 'cyl', [0, 0, 0.12], [r * 2.02, 0.5, r * 2.02], spec.c, { rx: PI / 2 }); pen.part(g, 'cyl', [0, 0, 0.36], [r * 1.66, 0.16, r * 1.66], ring ? '#fff6c0' : IVORY, { rx: PI / 2, m: ring ? 'neon' : null });
          if (away < 200) for (var k = 0; k < 12; k++) { var a = k * TAU / 12; pen.part(g, 'box', [Math.sin(a) * r * 0.68, Math.cos(a) * r * 0.68, 0.46], [r * 0.07, r * (k % 3 ? 0.13 : 0.22), 0.06], INK, { rz: -a }); }
          hands(pen, g, r * 0.8, 3.6 + seed, t * (1 + hash(seed)) * 0.35, null, INK, INK, 0.46);
        }
        for (s = -1; s <= 1; s += 2) {
          pen.part(f, 'hemi', [s * r * 0.5, r * 1.12, 0], [r * 0.78, r * 0.44, r * 0.78], '#c2cce0', { rz: -s * 0.45, m: 'metal' }); pen.part(f, 'box', [s * r * 0.42, r * 0.92, 0], [r * 0.1, r * 0.4, r * 0.1], '#8c9ab8', { rz: -s * 0.4 });
          pen.part(f, 'box', [s * r * 0.55, -r * 0.86, 0], [r * 0.2, r * 0.36, r * 0.24], '#8c9ab8', { rz: s * 0.4 });
        }
        pen.part(child(f, [0, r * 0.96, 0], 0, 0, ring ? Math.sin(t * 60) * 0.6 : 0.15), 'box', [0, r * 0.16, 0], [r * 0.1, r * 0.36, r * 0.1], INK);
        if (ring) for (k = 0; k < 6; k++) { a = -0.9 + k * 0.36; var l = frac(t * 3 + k * 0.17); pen.part(f, 'box', [Math.sin(a) * r * (1.6 + l * 0.5), Math.cos(a) * r * (1.6 + l * 0.5), 0], [r * 0.07, r * 0.3, r * 0.07], '#ffd23a', { rz: -a, m: 'neon', a: 1 - l * 0.7 }); }
      };
      return me;
    });

    // ---- the ship that sails tomorrow
    Rigs.register('hourglass_sail', function (spec) {
      var me = { radius: 90, at: spec.p, kind: 'hourglass_sail' }, W = spec.w, H = spec.top;
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 420) return;
        var f = Rigs.frame(spec.p, spec.yaw, 1), T = turnAt(t), gust = (0.5 + 0.5 * Math.sin(t * 0.5 + spec.seed)) * (1 + T.away * 2), i, j;
        for (var lvl = 0; lvl < 2; lvl++) {
          var w = W * (lvl ? 0.7 : 1), h = H * (lvl ? 0.72 : 0.92), y0 = lvl * 11.0, prev = null;
          for (j = 0; j < 5; j++) {
            var v = j / 5, v2 = (j + 1) / 5, b0 = Math.sin(v * PI) * (1.2 + gust * 1.8), b1 = Math.sin(v2 * PI * 0.94) * (1.2 + gust * 1.8);
            for (i = 0; i < 3; i++) {
              var wob = Math.sin(t * 2.2 + i * 1.4 + j * 0.8 + lvl) * 0.12;
              pen.part(f, 'box', [(i - 1) * w / 3, y0 - (v + 0.5 / 5) * h, (b0 + b1) / 2 + wob + 0.5], [w / 3 + 0.05, Math.hypot(h / 5, b1 - b0) + 0.12, 0.12], (i + j) % 2 ? spec.c : '#fff8e8', { rx: -Math.atan2(b1 - b0, h / 5) });
            }
          }
          void prev;
          // a patch: the list of what is still to do
          if (!lvl) pen.part(f, 'box', [w * 0.2, -h * 0.44, 1.5 + gust * 1.75], [5.2, 4.6, 0.1], '#fff2c8', { dec: say(spec.n === 1 ? '1 WAKE 2 SAIL 3 NAP' : 'TO DO: LATER', '#fff2c8', '#7a2432', 1.13) });
        }
      };
      return me;
    });
    Rigs.register('hourglass_pennant', function (spec) {
      var me = { radius: 120, at: spec.p, kind: 'hourglass_pennant' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 500) return;
        var q = Rigs.frame([spec.p[0], spec.p[1] - 1.6, spec.p[2]], 0.6 + Math.sin(t * 0.3) * 0.3, 1);
        for (var i = 0; i < 8; i++) { q = child(q, [0, 0, i ? 1.3 : 0.6], 0, Math.sin(t * 5 - i * 0.8) * 0.22, 0); pen.part(q, 'box', [0, 0, 0.65], [0.1, 3.0 - i * 0.32, 1.34], i % 3 === 1 ? '#fff4d8' : spec.c); }
      };
      return me;
    });
    Rigs.register('hourglass_lantern', function (spec) {
      var me = { radius: 90, at: spec.p, kind: 'hourglass_lantern' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 300) return;
        var f = Rigs.frame(spec.p, 0, 1), k = 0.9 + 0.1 * Math.sin(t * 11) * Math.sin(t * 3.1);
        pen.part(f, 'box', [0, 0.8, 0], [0.4, 1.6, 0.4], BRASS, METAL); pen.part(f, 'box', [0, 2.7, 0], [1.5 * k, 2.2, 1.5 * k], spec.c, NEON); pen.part(f, 'box', [0, 4.0, 0], [2.2, 0.5, 2.2], BRASS, METAL); pen.part(f, 'box', [0, 1.6, 0], [2.0, 0.3, 2.0], BRASS, METAL);
        pen.part(f, 'sph', [0, 2.7, 0], [6, 6, 6], spec.c, { a: 0.13 * k, m: 'neon' });
      };
      return me;
    });
    Rigs.register('hourglass_wheel', function (spec) {
      var me = { radius: 40, at: spec.p, kind: 'hourglass_wheel' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 170) return;
        var f = Rigs.frame(spec.p, spec.yaw, 1), a = Math.sin(t * 0.23) * 2.4, i;
        pen.part(f, 'box', [0, 1.5, -0.5], [0.8, 3.0, 0.8], spec.d);
        var w = child(f, [0, 3.0, 0.2], 0, 0, a);
        for (i = 0; i < 4; i++) pen.part(w, 'box', [0, 0, 0], [5.0, 0.24, 0.24], spec.c, { rz: i * PI / 4 });
        for (i = 0; i < 12; i++) pen.part(w, 'box', [Math.cos(i * TAU / 12) * 1.75, Math.sin(i * TAU / 12) * 1.75, 0], [0.96, 0.3, 0.34], spec.d, { rz: i * TAU / 12 + PI / 2 });
        // the captain, who will see to it tomorrow
        var F = folk(), M = global.Mannequin, g = child(f, [5.4, 0, 1.0], 0, -0.5, 0);
        pen.part(g, 'box', [0, 0.9, 0.2], [2.4, 0.24, 3.2], '#e8523e', { rx: 0.12 }); pen.part(g, 'box', [0, 2.2, -1.9], [2.4, 2.9, 0.24], '#fff4d8', { rx: -0.5 });
        if (F) person(pen, g, { sit: 'chair', seat: 1.0, lean: -0.5, nod: 0.45, t: t, hat: 'peaked', hatColour: '#28405c', aimL: [0.4, 1.0, 1.0], aimR: [-0.4, 1.0, 1.0], bob: Math.sin(t * 0.9) * 0.04, ll: 0.5, rl: 0.45, lk: -1.0, rk: -1.0 });
        for (i = 0; i < 2; i++) { var l = frac(t * 0.3 + i / 2); pen.part(child(g, [0.6 + l * 1.4, 4.2 + l * 2.6, -1.0], 0, 0, 0), 'box', [0, 0, 0], [0.4 + l * 0.7, 0.4 + l * 0.7, 0.06], '#33263a', { dec: ZED }); }
      };
      return me;
    });

    /* The carousel: it has run down.  It creaks back and forth a little; and
       when the glass is turned over it goes round again, backwards. */
    Rigs.register('hourglass_carousel', function (spec, ctx) {
      var R = spec.r, me = { radius: 120, at: spec.p, kind: 'hourglass_carousel', heard: -9 }, HORSE = ['#fff8f0', '#8a5a3a', '#f0c088', '#5a5668', '#ffd8e0', '#c8b0a0', '#fff0c0', '#a8b8d8'];
      me.draw = function (pen, t) {
        var away = pen.away(spec.p); if (away > 520) return;
        var T = turnAt(t), i, a, go = T.moving ? smooth(T.u) * TAU * 2 : 0, turn = -T.k * TAU * 2 % TAU - go + Math.sin(t * 0.4) * 0.05;
        if (T.moving && ctx.sound && t - me.heard > 1.7 && near(ctx, spec.p, 120)) { me.heard = t; ctx.sound('br_hourglass_waltz', spec.p, 0.8); }
        var f = child(Rigs.frame(spec.p, 0, 1), [0, 0, 0], 0, turn, 0);
        for (i = 0; i < 14; i++) {                            // the canopy, in striped leaves, and its scallops
          a = i * TAU / 14; var g = child(f, [0, 0, 0], 0, a, 0), c = i % 2 ? '#fff4d8' : spec.c, w = 2 * R * Math.tan(PI / 14);
          pen.part(g, 'box', [0, 13.6, R * 0.52], [w * 0.62, 0.3, R * 1.08], c, { rx: 0.30 });
          pen.part(g, 'box', [0, 12.2, R * 0.82], [w * 0.98, 0.3, R * 0.42], c, { rx: 0.30 });
          pen.part(g, 'box', [0, 11.0, R * 1.0], [w * 1.0, 1.7, 0.3], c); pen.part(g, 'box', [0, 10.0, R * 1.0], [w * 0.5, 0.6, 0.28], i % 2 ? spec.c : spec.d);
          var on = (i + Math.floor(t * (T.moving ? 9 : 1.5))) % 3 === 0; pen.part(g, 'box', [w * 0.5, 11.9, R * 1.02], [0.5, 0.5, 0.5], on ? '#fffbe0' : '#c88a3a', on ? NEON : null);
        }
        pen.part(f, 'cyl', [0, 15.6, 0], [3.0, 1.0, 3.0], spec.e, METAL); pen.part(f, 'cone', [0, 17.4, 0], [1.8, 3.0, 1.8], spec.c); pen.part(f, 'sph', [0, 19.2, 0], [1.2, 1.2, 1.2], spec.d, NEON);
        for (i = 0; i < 8; i++) {
          a = i * TAU / 8; var out = i % 2 ? R * 0.52 : R * 0.8, up = Math.sin((T.moving ? t * 3 : t * 0.3) + i * 1.7) * (T.moving ? 0.8 : 0.12);
          var h = child(f, [Math.sin(a) * out, 0, Math.cos(a) * out], 0, a - PI / 2, 0), H = HORSE[i], S = LOST[i];
          pen.part(h, 'box', [0, 5.6, 0], [0.24, 11.2, 0.24], spec.e, METAL);
          var b = child(h, [0, 2.9 + up, 0], 0, 0, 0);
          pen.part(b, 'box', [0, 0, 0], [1.3, 1.4, 3.2], H); pen.part(b, 'box', [0, 1.1, 1.55], [0.8, 1.9, 0.9], H, { rx: 0.45 }); pen.part(b, 'box', [0, 2.0, 2.35], [0.72, 0.8, 1.5], H, { rx: 0.25 });
          pen.part(b, 'box', [0, 1.6, 1.15], [0.3, 1.9, 0.5], S, { rx: 0.45 }); pen.part(b, 'box', [0, -0.1, -1.95], [0.4, 1.5, 0.4], S, { rx: 0.35 });
          pen.part(b, 'box', [0, 0.74, -0.1], [1.44, 0.3, 1.5], S); pen.part(b, 'box', [0, 0.05, -0.1], [1.42, 1.1, 0.4], spec.d);
          if (away < 160) for (var s = -1; s <= 1; s += 2) {
            pen.part(b, 'box', [s * 0.45, -1.2, 1.3], [0.36, 1.5, 0.4], H, { rx: -0.8 }); pen.part(b, 'box', [s * 0.45, -1.2, -1.3], [0.36, 1.5, 0.4], H, { rx: 0.6 });
            pen.part(b, 'box', [s * 0.2, 2.6, 1.75], [0.16, 0.4, 0.2], H); pen.part(b, 'box', [s * 0.38, 2.12, 2.3], [0.06, 0.2, 0.2], INK);
          }
        }
      };
      return me;
    });

    // ---- the socks
    var sock = function (pen, f, c, d) {
      pen.part(f, 'box', [0, -1.0, 0], [1.1, 2.2, 0.5], c); pen.part(f, 'box', [0, -2.3, 0.05], [1.12, 0.6, 0.56], d); pen.part(f, 'box', [0.75, -2.5, 0], [1.5, 0.9, 0.5], c); pen.part(f, 'box', [1.6, -2.5, 0], [0.5, 0.86, 0.54], d);
      pen.part(f, 'box', [0, 0.02, 0], [1.24, 0.5, 0.62], d); pen.part(f, 'box', [0, -0.7, 0], [1.14, 0.3, 0.54], d); pen.part(f, 'box', [0, -1.4, 0], [1.14, 0.3, 0.54], d);
    };
    Rigs.register('hourglass_washing', function (spec) {
      var me = { radius: 60, at: spec.p, kind: 'hourglass_washing' }, L = dist(spec.p, spec.q), yaw = Math.atan2(spec.q[0] - spec.p[0], spec.q[2] - spec.p[2]) - PI / 2;
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 260) return;
        var prev = spec.p, n = 7, T = turnAt(t);
        for (var i = 1; i <= n; i++) {
          var u = i / n, p = [lerp(spec.p[0], spec.q[0], u), lerp(spec.p[1], spec.q[1], u) - Math.sin(u * PI) * 1.4, spec.p[2]];
          pen.rod(prev, p, 0.1, '#e8e0d0'); prev = p;
          if (i < n) { var f = child(Rigs.frame(p, yaw, 1.15), [0, 0, 0], Math.sin(t * 1.9 + i) * 0.3 + T.away * PI * 0.9, 0, Math.sin(t * 1.3 + i * 2) * 0.1); sock(pen, f, LOST[(i * 3 + (spec.seed > 0 ? 2 : 0)) % 8], LOST[(i * 5 + 1) % 8]); pen.part(f, 'box', [0.3, 0.3, 0], [0.14, 0.5, 0.2], '#d8b070'); }
        }
        void L;
      };
      return me;
    });
    /* The missing sock, on show; come close and it takes a bow. */
    Rigs.register('hourglass_missing', function (spec, ctx) {
      var me = { radius: 80, at: spec.p, kind: 'hourglass_missing' };
      me.draw = function (pen, t) {
        var away = pen.away(spec.p); if (away > 420) return;
        var f = Rigs.frame(spec.p, 0, 1), who = nearest(ctx, spec.p, 14), i;
        var g = child(f, [0, 3.0 + Math.sin(t * 1.4) * 0.15, 0], who ? 0.5 + 0.3 * Math.sin(t * 3) : 0, t * 0.8, 0);
        sock(pen, child(g, [0, 1.3, 0], 0, 0, 0, 0.9), '#ff5aa8', '#3ad8c8');
        pen.part(f, 'cyl', [0, 2.2, 0], [3.4, 4.2, 3.4], '#e8fbff', { a: 0.16, m: 'glass' }); pen.part(f, 'hemi', [0, 5.0, 0], [3.4, 1.7, 3.4], '#e8fbff', { a: 0.2, m: 'glass' }); pen.part(f, 'sph', [0, 6.1, 0], [0.6, 0.6, 0.6], BRASS, METAL);
        pen.part(f, 'cyl', [0, 26, 0], [2.6, 44, 2.6], '#ffd8f0', { a: 0.10, m: 'neon' });
        for (i = 0; i < 6; i++) { var a = i * TAU / 6 + t * 0.6, l = 0.5 + 0.5 * Math.sin(t * 3 + i * 2); pen.part(child(f, [Math.cos(a) * 2.8, 2.2 + Math.sin(t + i) * 1.6, Math.sin(a) * 2.8], 0, -a, 0), 'sparkle', [0, 0, 0], [0.9 * l, 0.9 * l, 0.14], '#fff2b0', NEON); }
      };
      return me;
    });

    // ---- the oasis
    var DATES = ['30 FEB', '31 JUN', '0 MAY'];
    Rigs.register('hourglass_datepalm', function (spec) {
      var me = { radius: 90, at: spec.p, kind: 'hourglass_datepalm' };
      me.draw = function (pen, t) {
        var away = pen.away(spec.p); if (away > 460) return;
        var f = Rigs.frame(spec.p, spec.seed, 1), T = turnAt(t), i, k;
        for (i = 0; i < 9; i++) {
          var sway = Math.sin(t * 1.1 + i + spec.seed) * 0.05 + T.away * 0.7, g = child(f, [0, 0, 0], 0, i * TAU / 9, 0), q = child(g, [0, 0.2, 0.3], -0.35 - sway, 0, 0);
          for (k = 0; k < 4; k++) {
            pen.part(q, 'box', [0, 0, 1.25], [1.9 - k * 0.36, 0.2, 2.6], k % 2 ? spec.d : spec.c); pen.part(q, 'box', [0, 0.12, 1.25], [0.22, 0.1, 2.6], '#d8c070');
            q = child(q, [0, 0, 2.5], 0.36 - sway * 0.4, 0, 0);
          }
        }
        for (i = 0; i < 3; i++) {
          var h = child(f, [0, -0.2, 0], 0, i * TAU / 3 + 0.5, 0), s = child(h, [0, -0.4, 1.3], Math.sin(t * 1.6 + i * 2) * 0.12 + T.away * 1.2, 0, 0);
          pen.part(s, 'box', [0, -0.5, 0], [0.12, 1.2, 0.12], '#8a6a2a');
          if (away < 150) for (k = 0; k < 4; k++) pen.part(child(s, [(k % 2 ? 0.55 : -0.55), -1.5 - Math.floor(k / 2) * 1.2, (k % 2) * 0.1], 0, 0, Math.sin(t * 2 + k + i) * 0.14), 'box', [0, 0, 0], [1.05, 1.1, 0.08], '#fffaf0', { dec: say(DATES[(i + k) % 3], '#fffaf0', '#c8302a', 0.95) });
          else pen.part(s, 'box', [0, -2.0, 0], [2.0, 2.2, 0.5], '#fff2e0');
        }
      };
      return me;
    });
    Rigs.register('hourglass_tide', function (spec, ctx) {
      var me = { radius: 60, at: spec.p, kind: 'hourglass_tide' }, Fa = global.Fauna, duck = Fa ? { A: Fa.bird('duck', 3), S: Fa.state(spec.p, 0, 3) } : null;
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 240) return;
        var f = Rigs.frame(spec.p, 0, 1), i;
        for (i = 0; i < 9; i++) { var u = frac(t * 0.05 + i / 9), z = (u - 0.5) * spec.d * 0.9; pen.part(f, 'box', [Math.sin(i * 2.7) * spec.w * 0.2, 0.05, z], [spec.w * (0.28 + 0.2 * hash(i)), 0.05, 0.22], '#ffffff', { a: 0.5 * Math.sin(u * PI) }); }
        // a boat with nowhere to go, and somebody fishing out of it for a watch
        var b = child(f, [-4 + Math.sin(t * 0.11) * 3, 0.1 + Math.sin(t * 1.1) * 0.07, 1.4], 0, 0.5 + Math.sin(t * 0.13) * 0.4, Math.sin(t * 0.9) * 0.03);
        pen.part(b, 'box', [0, 0.35, 0], [2.6, 0.3, 6.4], '#8a5636'); for (var s = -1; s <= 1; s += 2) { pen.part(b, 'box', [s * 1.3, 0.8, 0], [0.24, 1.0, 6.4], '#d8402e'); pen.part(b, 'box', [0, 0.8, s * 3.2], [2.6, 1.0, 0.24], '#d8402e'); }
        pen.part(b, 'box', [0, 1.0, -0.8], [2.4, 0.24, 1.0], '#c89058');
        var F = folk(); if (F) { person(pen, child(b, [0, 0.5, -0.8], 0, 0, 0), { sit: 'chair', seat: 0.7, t: t, hat: 'sunhat', hatColour: '#e8c890', aimR: [-0.3, 1.5, 1.4], aimL: [0.3, 1.3, 1.3], nod: 0.15 });
          var tip = point(b, [0, 5.6, 6.6]), at = point(b, [0, -0.2 + Math.sin(t * 2) * 0.1, 7.0]); pen.rod(point(b, [0, 3.2, 0.6]), tip, 0.12, '#5a3a1a'); pen.rod(tip, at, 0.04, '#ffffff'); pen.part(Rigs.frame(at, t, 1), 'cyl', [0, 0, 0], [0.8, 0.2, 0.8], BRASS, { rx: PI / 2, m: 'metal' }); }
        if (duck) {
          var a = t * 0.16, p = [spec.p[0] + 6 + Math.cos(a) * 4, spec.p[1], spec.p[2] + Math.sin(a) * 6]; var bl = pen.blocks; pen.blocks = true;
          Fa.place(duck.A, duck.S, p, t, 'swim', {}); Fa.draw(pen, duck.A, duck.S, t, Fa.lod(pen, p)); pen.blocks = bl;
        }
      };
      return me;
    });

    // ---- behind the towers: the sundial that is right
    Rigs.register('hourglass_sundial', function (spec) {
      var me = { radius: 40, at: spec.p, kind: 'hourglass_sundial' }, R = spec.r;
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 150) return;
        var f = Rigs.frame(spec.p, spec.p[0] < 0 ? PI / 2 : -PI / 2, 1), w = local(t) / 43200 * TAU;
        pen.part(f, 'cyl', [0, 0.08, 0], [R * 2, 0.16, R * 2], spec.d);
        for (var k = 0; k < 12; k++) { var a = k * TAU / 12; pen.part(f, 'box', [Math.sin(a) * R * 0.8, 0.19, -Math.cos(a) * R * 0.8], [k % 3 ? 0.12 : 0.22, 0.06, k % 3 ? 0.4 : 0.7], INK, { ry: -a }); }
        pen.part(f, 'box', [Math.sin(w) * R * 0.42, 0.18, -Math.cos(w) * R * 0.42], [0.42, 0.05, R * 0.86], '#5a4a6a', { ry: -w });
        pen.part(f, 'box', [0, 0.95, -0.1], [0.16, 1.9, 1.5], spec.c, { rx: -0.7, m: 'metal' });
      };
      return me;
    });

    // ---- the thin streams from overhead
    Rigs.register('hourglass_trickle', function (spec) {
      var me = { radius: 170, at: [spec.p[0], (spec.p[1] + spec.foot) / 2, spec.p[2]], kind: 'hourglass_trickle' }, own = SAND[spec.p[0] < 0 ? 'red' : 'blue'];
      me.draw = function (pen, t) {
        var away = Math.hypot(pen.eye[0] - spec.p[0], pen.eye[2] - spec.p[2]); if (away > 460) return;
        var T = turnAt(t), e = 26 + hash(spec.seed) * 10, u = frac(t / e + hash(spec.seed * 3)), on = (u < 0.8 ? 1 : 0) * (1 - T.away), w = spec.w, y0 = spec.foot, y1 = spec.p[1], i;
        var full = u < 0.8 ? smooth(u / 0.8) : 1 - smooth((u - 0.8) / 0.12) * 0.75, hgt = 0.8 + full * 3.0;
        pen.part(Rigs.frame([spec.p[0], y0 + hgt / 2 - 0.1, spec.p[2]], spec.seed, 1), 'cone', [0, 0, 0], [3 + full * 7 + (u > 0.8 ? 3 : 0), hgt, 3 + full * 7 + (u > 0.8 ? 3 : 0)], own[4]);
        if (on < 0.05) { for (i = 0; i < 12 && T.away > 0.05; i++) pen.part(Rigs.frame([spec.p[0] + Math.sin(i * 2.4 + t * 0.3) * 3 * T.away, y0 + 4 + i * (y1 - y0) / 14, spec.p[2] + Math.cos(i * 1.9 + t * 0.4) * 3 * T.away], t + i, 1), 'box', [0, 0, 0], [0.8, 0.8, 0.8], own[4]); return; }
        var n = away < 200 ? 9 : 4, seg = (y1 - y0 - hgt) / n;
        for (i = 0; i < n; i++) pen.part(Rigs.frame([spec.p[0] + Math.sin(t * 2 + i) * 0.08 * w, y0 + hgt + (i + 0.5) * seg, spec.p[2]], 0, 1), 'box', [0, 0, 0], [w * (0.42 + 0.14 * Math.sin(t * 11 - i * 2)), seg + 0.1, w * 0.42], own[3 + (i + Math.floor(t * 8)) % 2]);
        if (away < 160) for (i = 0; i < 6; i++) { var l = frac(t * 0.9 + i / 6), a = i * 2.4; pen.part(Rigs.frame([spec.p[0] + Math.cos(a) * l * 3.4, y0 + hgt * (1 - l * 0.7) + Math.sin(l * PI) * 0.9, spec.p[2] + Math.sin(a) * l * 3.4], a, 1), 'box', [0, 0, 0], [0.3, 0.3, 0.3], own[4]); }
      };
      return me;
    });

    /* A sand devil about its business, with somebody's sock. */
    Rigs.register('hourglass_devil', function (spec) {
      var me = { radius: 60, at: spec.p, kind: 'hourglass_devil' };
      me.draw = function (pen, t) {
        var a = t * 0.13 + spec.seed * 2, p = [spec.p[0] + Math.cos(a) * spec.rx, spec.p[1], spec.p[2] + Math.sin(a * 1.7) * spec.rz], away = pen.away(p);
        if (away > 330) return;
        var i, n = away < 150 ? 34 : 16;
        for (i = 0; i < n; i++) {
          var u = frac(i / n + t * 0.17), w = 0.8 + u * u * 5.4, b = i * 2.4 + t * (7 - u * 3), s = 0.4 + u * 0.9;
          pen.part(Rigs.frame([p[0] + Math.sin(t * 1.3 + u * 4) * u * 1.6 + Math.cos(b) * w, p[1] + u * 15, p[2] + Math.cos(t * 1.1 + u * 4) * u * 1.6 + Math.sin(b) * w], b, 1), 'box', [0, 0, 0], [s * 1.6, s * 0.5, s * 0.6], i % 4 ? spec.c : '#fff6dc', { a: 0.9 * (1 - u * 0.7) });
        }
        if (away < 150) { b = t * 5; sock(pen, child(Rigs.frame([p[0] + Math.cos(b) * 3.2, p[1] + 8 + Math.sin(t) * 2, p[2] + Math.sin(b) * 3.2], -b, 0.8), [0, 0, 0], t * 2, 0, t * 1.4), '#ff5aa8', '#3ad8c8'); for (i = 0; i < 3; i++) thing(pen, child(Rigs.frame([p[0] + Math.cos(b + i * 2) * (2 + i), p[1] + 5 + i * 3.6, p[2] + Math.sin(b + i * 2) * (2 + i)], b, 0.8), [0, 0, 0], t * 3, 0, t * 2 + i), 3 + i * 2, LOST[i]); }
      };
      return me;
    });

    /* The clockwork scorpions: brass boxes, a key in the back, the hands of
       a clock for a sting.  They tick about; stand in the way and they stop,
       turn and put their claws up. */
    Rigs.register('hourglass_scorpion', function (spec, ctx) {
      var me = { radius: 70, at: spec.p, kind: 'hourglass_scorpion', blocks: true, d: 0, last: 0, yaw: 0, claws: 0, ticked: 0, pos: spec.p.slice() };
      me.draw = function (pen, t) {
        var dt = clamp(t - me.last, 0, 0.1); me.last = t;
        if (!me.ready) { me.ready = 1; me.d = hash(spec.seed) * 40 + (t % 400) * 0; }
        var who = nearest(ctx, me.pos, 13), stop = who ? 0 : (Math.sin(t * 0.7 + spec.seed) > -0.5 ? 1 : 0);
        me.d += dt * 3.4 * stop;
        var a = me.d / 9, p = [spec.p[0] + Math.cos(a) * spec.rx, spec.p[1], spec.p[2] + Math.sin(a) * spec.rz];
        var want = who ? Math.atan2(who.pos[0] - p[0], who.pos[2] - p[2]) : Math.atan2(-Math.sin(a) * spec.rx, Math.cos(a) * spec.rz);
        me.yaw = Rigs.approachAngle(me.yaw, want, 5, dt); me.claws = approach(me.claws, who ? 1 : 0, 6, dt); me.pos = p;
        if (pen.away(p) > 190) return;
        if (stop && ctx.sound && t - me.ticked > 0.5 && near(ctx, p, 22)) { me.ticked = t; ctx.sound('br_hourglass_tick', p, 0.5); }
        var f = Rigs.frame(p, me.yaw, 1.25), i, s, C = spec.c, D = spec.d, st = me.d * 2.2;
        pen.part(f, 'box', [0, 1.2, 0], [2.2, 0.9, 3.0], C, METAL); pen.part(f, 'box', [0, 1.75, -0.1], [1.7, 0.4, 2.3], D, METAL); pen.part(f, 'box', [0, 1.3, 1.85], [1.5, 0.8, 0.9], D, METAL);
        for (s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.4, 1.6, 2.32], [0.3, 0.3, 0.12], '#ff4a2a', NEON); }
        for (i = 0; i < 4; i++) for (s = -1; s <= 1; s += 2) {
          var ph = st + i * 1.6 + (s > 0 ? PI : 0), lift = Math.max(0, Math.sin(ph)) * 0.5 * stop, sw = Math.cos(ph) * 0.4 * stop, z = 1.0 - i * 0.75;
          var h0 = point(f, [s * 1.0, 1.3, z]), k0 = point(f, [s * 2.2, 2.1 + lift * 0.5, z + sw * 0.6]), ft = point(f, [s * 2.9, lift, z + sw]);
          pen.rod(h0, k0, 0.26, D, METAL, 'box'); pen.rod(k0, ft, 0.22, C, METAL, 'box');
        }
        for (s = -1; s <= 1; s += 2) {
          var up = me.claws * (1.5 + Math.sin(t * 9 + s) * 0.3), e = point(f, [s * 1.7, 1.5 + up * 0.6, 2.7]), w = child(f, [s * 1.5, 1.6 + up, 3.7], -me.claws * 0.6, -s * 0.2, 0), op = 0.2 + me.claws * 0.35 + 0.1 * Math.sin(t * 3 + s);
          pen.rod(point(f, [s * 0.8, 1.3, 2.0]), e, 0.34, D, METAL, 'box'); pen.rod(e, point(w, [0, 0, 0]), 0.34, D, METAL, 'box');
          pen.part(w, 'box', [0, 0, 0.3], [0.9, 0.6, 0.9], C, METAL); pen.part(child(w, [0.25, 0, 0.7], 0, op, 0), 'box', [0, 0, 0.5], [0.3, 0.4, 1.1], C, METAL); pen.part(child(w, [-0.25, 0, 0.7], 0, -op, 0), 'box', [0, 0, 0.5], [0.3, 0.4, 1.1], C, METAL);
        }
        var q = child(f, [0, 1.6, -1.5], -0.5, 0, 0);
        for (i = 0; i < 5; i++) { pen.part(q, 'box', [0, 0, -0.45], [0.8 - i * 0.08, 0.7 - i * 0.06, 0.96], i % 2 ? D : C, METAL); q = child(q, [0, 0, -0.9], -0.52 + me.claws * 0.08 * Math.sin(t * 7) + Math.sin(t * 1.3 + i) * 0.04, 0, 0); }
        pen.part(q, 'box', [0, 0, -0.8], [0.2, 0.16, 1.9], INK); pen.part(q, 'box', [0, 0.1, -1.8], [0.5, 0.16, 0.5], INK, { ry: PI / 4 });
        var key = child(f, [0, 2.3, 0.1], 0, t * (stop ? 3 : 0.4), 0);
        pen.part(key, 'box', [0, 0.1, 0], [0.18, 0.7, 0.18], '#c2cce0', METAL); pen.part(key, 'box', [0.45, 0.7, 0], [0.7, 0.6, 0.14], '#c2cce0', METAL); pen.part(key, 'box', [-0.45, 0.7, 0], [0.7, 0.6, 0.14], '#c2cce0', METAL);
      };
      return me;
    });

    /* Small lost things going by on the air: letters, paper darts, umbrellas
       that got away, a balloon or two. */
    Rigs.register('hourglass_drifters', function (spec) {
      var me = { radius: 330, at: spec.p, kind: 'hourglass_drifters' }, sx = spec.seed < 0 ? -1 : 1;
      me.draw = function (pen, t) {
        var T = turnAt(t);
        for (var i = 0; i < 18; i++) {
          var e = 60 + hash(i) * 50, u = frac(t / e + hash(i * 3.1)), a = u * TAU + i, rx = 60 + hash(i * 5) * 44, rz = 50 + hash(i * 7) * 70;
          var p = [spec.p[0] + sx * 4 + Math.cos(a) * rx, 22 + hash(i * 11) * 62 + Math.sin(t * 0.5 + i) * 3, spec.p[2] + Math.sin(a) * rz];
          if (pen.away(p) > 300) continue;
          var f = child(Rigs.frame(p, -a, i % 5 === 1 ? 1.6 : 1.25), [0, 0, 0], Math.sin(t * 0.9 + i) * 0.35 + T.away * t, 0, Math.sin(t * 0.7 + i * 2) * 0.3);
          if (i % 5 === 0) { pen.part(f, 'balloon', [0, 1.2, 0], [2.0, 2.5, 2.0], LOST[i % 8]); pen.part(f, 'box', [0, -1.6, 0], [0.05, 3.2, 0.05], '#ffffff'); }
          else thing(pen, f, [2, 3, 5, 3][i % 4], LOST[(i * 3) % 8]);
        }
      };
      return me;
    });
    /* While the case is in the air, everything that was only lying about
       lets go of the ground. */
    Rigs.register('hourglass_floaters', function (spec) {
      var me = { radius: 330, at: spec.p, kind: 'hourglass_floaters' }, sx = spec.seed < 0 ? -1 : 1;
      me.draw = function (pen, t) {
        var T = turnAt(t); if (T.away < 0.02) return;
        for (var i = 0; i < 90; i++) {
          var p = [spec.p[0] + (hash(i * 1.3) - 0.5) * 190, 0, spec.p[2] + (hash(i * 2.9) - 0.5) * 250 * (0.7 + 0.3 * hash(i))];
          var up = smooth(clamp(T.away * 1.5 - hash(i * 4.1) * 0.5, 0, 1)); p[1] = -5 + up * (9 + hash(i * 6.3) * 22);
          if (up < 0.03 || pen.away(p) > 170) continue;
          var f = child(Rigs.frame(p, i, 1.2 + hash(i * 8) * 0.7), [0, 0, 0], t * (0.4 + hash(i)) + i, t * 0.5, i);
          if (i % 9 === 1) sock(pen, f, LOST[i % 8], LOST[(i + 3) % 8]); else thing(pen, f, i, LOST[(i * 5) % 8]);
        }
        void sx;
      };
      return me;
    });

    /* The light of whichever end of the room it is, standing in the glass. */
    Rigs.register('hourglass_shafts', function (spec) {
      var O = spec.p, me = { radius: 900, at: O, kind: 'hourglass_shafts' };
      var S = [[100, 60, 20], [150, -40, 26], [196, 40, 22], [236, -66, 24], [176, 118, 20], [128, -118, 18]];
      me.draw = function (pen, t) {
        var T = turnAt(t), k = 1 - T.away; if (k < 0.03) return;
        for (var sx = -1; sx <= 1; sx += 2) {
          var warm = sx * T.room[0] < 0, c = warm ? '#ffc878' : '#a8c8ff', lean = -T.room[0] * 0.34;
          for (var i = 0; i < S.length; i++) {
            var s = S[i], x = O[0] + sx * s[0], z = O[2] + s[1], H = 118, br = 0.75 + 0.25 * Math.sin(t * 0.23 + i * 2 + sx);
            pen.rod([x + lean * H * 0.5 * (warm ? 1 : 1), H, z + 34], [x - lean * H * 0.5, -2, z - 8], s[2], c, { a: 0.052 * k * br, m: 'neon' });
            pen.rod([x + lean * H * 0.5, H, z + 34], [x - lean * H * 0.5, -2, z - 8], s[2] * 0.55, c, { a: 0.06 * k * br, m: 'neon' });
          }
        }
      };
      return me;
    });

    // ------------------------------------------------------ out of the glass
    /* The crack: the lines that run from the hole over the glass, a glint
       going along one of them now and then, the bright edges of the hole. */
    Rigs.register('hourglass_crack', function (spec) {
      var O = [spec.p[0] - spec.sx * 106, 0, spec.p[2] - 120], me = { radius: 160, at: spec.p, kind: 'hourglass_crack' }, sx = spec.sx;
      // each a walk over the glass: along x, round the axis
      var seedA = Math.asin((HOLE[2] - AXIS) / profile(106, 2)), LINES = [], i, k;
      for (i = 0; i < 9; i++) {
        var a = -0.5 + i * 0.44, x = 106 + Math.cos(a) * 6.4, g = seedA - 0.02 + Math.sin(a) * 0.06, pts = [onGlass(sx, x, g, -0.4)], len = 3 + Math.floor(hash(i) * 4);
        for (k = 0; k < len; k++) { a += (hash(i * 7 + k * 3) - 0.5) * 1.1; x = clamp(x + Math.cos(a) * 7, 70, 200); g = Math.max(seedA - 0.1, g + Math.abs(Math.sin(a)) * 0.055 + 0.012); pts.push(onGlass(sx, x, g, -0.4)); }
        LINES.push(pts);
      }
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 420) return;
        for (var i = 0; i < LINES.length; i++) {
          var L = LINES[i], at = frac(t * 0.09 + hash(i)) * 3 * L.length;
          for (var k = 0; k < L.length - 1; k++) {
            var hot = at > k && at < k + 1.4, p = L[k], q = L[k + 1];
            pen.rod([O[0] + p[0], p[1], O[2] + p[2]], [O[0] + q[0], q[1], O[2] + q[2]], (hot ? 0.42 : 0.24) * (1 - 0.6 * k / L.length), hot ? '#ffffff' : '#d8f4ff', { m: 'neon', a: hot ? 0.95 : 0.45 }, 'box');
          }
        }
        var prev = null;                                  // the ragged edge over the way through
        for (k = 0; k <= 10; k++) { var x = 99 + k * 1.4, y = 13.2 + Math.sin(k * 2.7) * 1.3 + (k === 0 || k === 10 ? -2 : 0), a = Math.asin(clamp((y - AXIS) / profile(x, 2), -1, 1)), e = onGlass(sx, x, a, -0.3); e = [O[0] + e[0], e[1], O[2] + e[2]]; if (prev) pen.rod(prev, e, 0.6, '#eafaff', NEON, 'box'); prev = e; }
      };
      return me;
    });
    Rigs.register('hourglass_cap', function (spec) {
      var me = { radius: 60, at: spec.p, kind: 'hourglass_cap' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 260) return;
        var f = child(Rigs.frame(spec.p, spec.sx < 0 ? -0.9 : 0.9, 1), [0, 0, 0], 0, Math.sin(t * 0.5) * 0.12, 0), R = spec.r;
        var g = child(f, [spec.sx * R, 0, 0], 0, 0, 0);
        pen.part(g, 'cyl', [0, 0, 0], [R * 2, 1.0, R * 2], spec.c, { rx: PI / 2, m: 'metal' }); pen.part(g, 'cyl', [0, 0, -0.2], [R * 1.7, 1.2, R * 1.7], spec.d, { rx: PI / 2, m: 'metal' });
        for (var i = 0; i < 10; i++) pen.part(g, 'cyl', [Math.cos(i * TAU / 10) * R * 0.92, Math.sin(i * TAU / 10) * R * 0.92, 0.1], [0.9, 1.2, 0.9], '#fff2d0', { rx: PI / 2, m: 'metal' });
        pen.part(g, 'box', [0, 0, 0.7], [R * 1.1, 1.0, 0.6], spec.c, METAL);
        for (i = -1; i <= 1; i += 2) pen.part(f, 'cyl', [0, i * R * 0.5, 0], [1.4, 2.4, 1.4], spec.d, METAL);
      };
      return me;
    });
    Rigs.register('hourglass_spring', function (spec) {
      var me = { radius: 40, at: spec.p, kind: 'hourglass_spring' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 220) return;
        var b = Math.abs(Math.sin(t * 1.1)), h = 5.6 + (t % 9 < 1.2 ? Math.sin(t * 14) * 1.4 * (1.2 - t % 9) : 0) + b * 0.3, f = Rigs.frame(spec.p, 0, 1);
        for (var i = 0; i < 40; i++) { var a = i * 0.62, p = [Math.cos(a) * 2.6, 0.3 + h * i / 40, Math.sin(a) * 2.6], q = [Math.cos(a + 0.62) * 2.6, 0.3 + h * (i + 1) / 40, Math.sin(a + 0.62) * 2.6]; pen.rod(point(f, p), point(f, q), 0.42, spec.c, METAL, 'box'); }
      };
      return me;
    });
    Rigs.register('hourglass_loupe', function (spec) {
      var me = { radius: 60, at: spec.p, kind: 'hourglass_loupe' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 330) return;
        var O = [spec.p[0], spec.p[1] + 7.4, spec.p[2]];
        hoop(pen, O, 0, 3.0, 19, 19, spec.c, 0); hoop(pen, O, 0.6, 3.6, 17.4, 17.4, BRASS);
        var f = Rigs.frame(O, PI / 2, 1);
        pen.part(f, 'cyl', [0, 0, 0], [15.4, 0.3, 15.4], '#c8f0ff', { rx: PI / 2, a: 0.15, m: 'glass' });
        var g = Math.sin(t * 0.6) * 4; pen.part(f, 'box', [g, 1, 0.3], [1.2, 11, 0.05], '#ffffff', { rz: 0.5, a: 0.22, m: 'neon' }); pen.part(f, 'box', [g + 2.2, 0.6, 0.3], [0.5, 9, 0.05], '#ffffff', { rz: 0.5, a: 0.2, m: 'neon' });
      };
      return me;
    });
    /* The pocket watch in the tray: it is a giant's, it is going, and it is
       right. */
    Rigs.register('hourglass_watch', function (spec, ctx) {
      var R = spec.r, me = { radius: 160, at: spec.p, kind: 'hourglass_watch', ticked: 0 };
      me.draw = function (pen, t) {
        var away = pen.away(spec.p); if (away > 520) return;
        var k = Math.floor(t); if (k !== me.ticked) { me.ticked = k; if (ctx.sound && near(ctx, spec.p, 46)) ctx.sound(k % 2 ? 'br_hourglass_tick' : 'br_hourglass_tock', spec.p, 0.8); }
        // lying on its back: the face's up is away from the winder
        var f = { p: spec.p, r: Rigs.rot(-PI / 2, 0, 0), s: 1 }, w = local(t), i, a;
        var m = META.hourglass_hoop;
        if (m && pen.r.dynamic.hourglass_hoop) { pen.r.pushRaw('hourglass_hoop', spec.p[0], spec.p[1] - 0.1, spec.p[2], 0, 0, PI / 2, 2.6, R * 2 + 6.4, R * 2 + 6.4, rgb(BRASS), 1, 0, 1, 0, null, false); }
        for (i = 0; i < 60; i++) { a = i * TAU / 60; if (away > 180 && i % 5) continue; pen.part(f, 'box', [Math.sin(a) * R * 0.95, Math.cos(a) * R * 0.95, 0.05], [i % 5 ? 0.24 : 0.7, i % 5 ? 1.0 : 1.7, 0.08], INK, { rz: -a }); }
        for (i = 0; i < 12; i++) { a = i * TAU / 12; if (i === 6) continue; numeral(pen, f, i, a, R * 0.78, 5.0, 0.05, INK); }
        // the seconds, on a dial of their own, and the balance going under a window
        var g = child(f, [0, -R * 0.52, 0.06], 0, 0, 0); pen.part(g, 'cyl', [0, 0, 0], [13, 0.12, 13], '#efe2c0', { rx: PI / 2 }); for (i = 0; i < 12; i++) { a = i * TAU / 12; pen.part(g, 'box', [Math.sin(a) * 5.6, Math.cos(a) * 5.6, 0.1], [0.24, 1.0, 0.08], INK, { rz: -a }); }
        pen.part(child(g, [0, 0, 0.16], 0, 0, -smoothTick(w) / 60 * TAU), 'box', [0, 2.2, 0], [0.4, 7, 0.1], '#c8302a');
        var b = child(f, [R * 0.44, R * 0.1, 0.05], 0, 0, Math.sin(t * 9) * 1.6); pen.part(f, 'cyl', [R * 0.44, R * 0.1, 0], [9.4, 0.14, 9.4], '#5a3422', { rx: PI / 2 });
        pen.part(b, 'cog', [0, 0, 0.12], [8, 8, 0.2], BRASS_LIGHT, METAL); pen.part(b, 'box', [0, 0, 0.26], [7.4, 0.7, 0.14], COPPER, METAL);
        var hand = function (an, r0, r1, wd, z) { pen.part(child(f, [0, 0, z], 0, 0, -an), 'box', [0, (r0 + r1) / 2, 0], [wd, r1 - r0, 0.28], '#28325a'); };
        hand(w / 43200 * TAU, -3, R * 0.5, 1.8, 0.5); hand(w / 3600 * TAU, -4, R * 0.84, 1.2, 0.9); pen.part(f, 'cyl', [0, 0, 0.8], [3, 1.2, 3], BRASS, { rx: PI / 2, m: 'metal' });
        // the lid, open behind, bright as a glass
        var L = spec.lid, y = spec.p[1] + 22.5, z = spec.p[2] + R + 3 + 2.7;
        pen.part(Rigs.frame([spec.p[0], y, z], 0, 1), 'cyl', [0, 0, 0], [L * 2, 1.3, L * 2], BRASS, { rx: PI / 2, m: 'metal' }); pen.part(Rigs.frame([spec.p[0], y, z - 0.4], 0, 1), 'cyl', [0, 0, 0], [L * 1.86, 1.0, L * 1.86], BRASS_LIGHT, { rx: PI / 2, m: 'metal' });
        // its chain, away to the corner of the tray
        for (i = 0; i < 13; i++) pen.part({ p: [spec.p[0] + 6 + i * 3.6, spec.p[1] - 1.5, spec.p[2] - R - 11 - Math.sin(i * 0.5) * 5], r: Rigs.rot(i % 2 ? PI / 2 : 0.2, 0.4, 0), s: 1 }, 'torus', [0, 0, 0], [4.4, 3.4, 2.8], BRASS, METAL);
      };
      return me;
    });
    // ---- the candle's edge
    Rigs.register('hourglass_wax', function (spec) {
      var me = { radius: 130, at: spec.p, kind: 'hourglass_wax' }, A = spec.p, B = spec.far_p;
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 330) return;
        for (var i = 0; i < 7; i++) {                         // hot drops, tier to tier
          var u = frac(t * 0.035 + i / 7 + hash(spec.seed)), n = spec.tiers, k = u * n, st = Math.floor(k), v = k - st, x = A[0] + (hash(i * 3 + spec.seed) - 0.5) * 40 * (0.4 + u);
          var z = lerp(A[2], B[2], (st + smooth(v * 1.25)) / n), y = A[1] - spec.rise * st - (v > 0.8 ? (v - 0.8) * 5 * spec.rise : 0) + 0.1;
          pen.part(Rigs.frame([x, y + 0.25, z], 0, 1), 'sph', [0, 0, 0], [2.4 - u, 0.9, 3.2 - u], '#ffd27a', NEON); pen.part(Rigs.frame([x, y + 0.08, z - 2.0], 0, 1), 'box', [0, 0, 0], [1.1, 0.16, 4.4], '#ffe2a0', { a: 0.8, m: 'neon' });
        }
        for (i = 0; i < 5; i++) { var l = frac(t * 0.12 + i / 5); pen.part(Rigs.frame([A[0] - 16 + i * 8 + Math.sin(t * 0.7 + i) * 2, A[1] + l * 12, A[2] + 8], i, 1), 'sph', [0, 0, 0], [3 + l * 5, 2 + l * 4, 3 + l * 5], '#fff0d0', { a: 0.13 * (1 - l) }); }
      };
      return me;
    });
    Rigs.register('hourglass_matchlabel', function (spec) {
      var me = { radius: 60, at: spec.p, kind: 'hourglass_matchlabel' };
      me.draw = function (pen) {
        if (pen.away(spec.p) > 260) return;
        var up = spec.p[0] < 0 ? 0 : 0, f = { p: spec.p, r: Rigs.rot(-PI / 2, up, 0), s: 1 };
        pen.part(f, 'box', [0, 0, 0.05], [spec.w, spec.d, 0.1], '#fff2d0', { dec: say('STRIKE ANY TIME', '#fff2d0', '#a02a34', spec.w / spec.d) });
      };
      return me;
    });

    // ------------------------------------------------------- odds and ends
    /* The tower's two weights, one coming down the shaft as the other is
       wound up it. */
    Rigs.register('hourglass_weights', function (spec) {
      var me = { radius: 90, at: spec.p, kind: 'hourglass_weights' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 200) return;
        var u = Math.abs(frac(t / 46) * 2 - 1);
        for (var s = -1; s <= 1; s += 2) {
          var y = lerp(spec.low, spec.high, s > 0 ? u : 1 - u), x = spec.p[0] + s * 8, z = spec.p[2] + s * 9;
          pen.rod([x, spec.p[1] - 1, z], [x, y + 3, z], 0.3, '#3a3440', METAL, 'box');
          var f = Rigs.frame([x, y, z], t * 0.1, 1);
          pen.part(f, 'cyl', [0, 0, 0], [3.0, 6.0, 3.0], BRASS, METAL); pen.part(f, 'cyl', [0, 3.0, 0], [3.4, 0.5, 3.4], BRASS_LIGHT, METAL); pen.part(f, 'cyl', [0, -3.0, 0], [3.4, 0.5, 3.4], BRASS_LIGHT, METAL); pen.part(f, 'torus', [0, 3.7, 0], [1.2, 1.2, 1.2], BRASS_DARK, { rx: PI / 2, m: 'metal' });
        }
      };
      return me;
    });
    // the queue for the last bus: one hat, one umbrella, one who will wait
    Rigs.register('hourglass_busstop', function (spec) {
      var me = { radius: 50, at: spec.p, kind: 'hourglass_busstop' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 160) return;
        var f = Rigs.frame(spec.p, 0, 1), F = folk(), M = global.Mannequin;
        pen.part(f, 'box', [0, 4.2, 0], [0.5, 8.4, 0.5], '#f4f0e4'); pen.part(f, 'cyl', [0, 9.2, 0], [3.0, 0.4, 3.0], '#d83a2a', { rx: PI / 2 }); pen.part(f, 'cyl', [0, 9.2, 0], [2.0, 0.46, 2.0], '#fff8e6', { rx: PI / 2 }); pen.part(f, 'box', [0, 9.2, 0], [3.2, 0.7, 0.5], '#28405c');
        if (!F) return;
        var look = Math.floor(t / 4) % 3 === 0 ? 1 : 0;
        var o = M.merge(M.idle(t, 2), { hat: 'bowler', hatColour: '#2a2430', t: t, turn: look ? 1.1 : 0.1, hold: 'bag' }); if (look) { o.aimL = [0.3, 1.9, 1.3]; o.nod = 0.4; o.turn = 0.1; }
        person(pen, Rigs.frame([spec.p[0], spec.p[1], spec.p[2] + 2.6], PI, 1), o);
        person(pen, Rigs.frame([spec.p[0] - 0.4, spec.p[1], spec.p[2] + 5.6], PI, 1), M.merge(M.idle(t, 8), { hat: 'sunhat', hatColour: '#e8c890', t: t, ra: -1.5, hold: function (pn, h) { pn.part(h, 'box', [0, 1.4, 0], [0.12, 3.2, 0.12], '#3a2a24'); pn.part(h, 'cone', [0, 3.1, 0], [4.2, 1.2, 4.2], '#c05ac8'); } }));
      };
      return me;
    });
    /* A piano in the desert, playing what it was playing when it was lost;
       nobody is at it, and the keys go down. */
    Rigs.register('hourglass_piano', function (spec, ctx) {
      var me = { radius: 60, at: spec.p, kind: 'hourglass_piano', heard: -9 }, K = spec.keys_p;
      me.update = function (dt, t) { if (ctx.sound && t - me.heard > 3.4 && near(ctx, spec.p, 44)) { me.heard = t; ctx.sound('br_hourglass_piano', spec.p, 0.8); } };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 200) return;
        var f = Rigs.frame(spec.p, 0, 1), i;
        pen.part(f, 'box', [-3.6, 2.0, -0.4], [0.3, 4.6, 5.2], '#241e2c', { rz: 0.45 }); pen.part(f, 'box', [2.8, 1.2, 0.6], [0.16, 2.8, 0.16], BRASS, { rz: 0.5, m: 'metal' });
        pen.part(f, 'box', [0, 0.06, -0.4], [6.8, 0.1, 4.4], '#c89a44', METAL); for (i = 0; i < 9; i++) pen.part(f, 'box', [-3 + i * 0.74, 0.16 + Math.abs(Math.sin(t * 30 + i)) * 0.03, -0.4], [0.06, 0.05, 4.0], '#fff2d0');
        pen.part(f, 'box', [0, 1.3, 2.4], [3.6, 1.9, 0.1], '#fffaf0', { rx: -0.2 });
        for (i = 0; i < 18; i++) { var d = Math.max(0, Math.sin(t * 4.6 - i * 0.9)) > 0.93 ? 0.09 : 0; pen.part(Rigs.frame(K, 0, 1), 'box', [-3.3 + i * 0.39, 0.06 - d, 0.1], [0.35, 0.12, 1.2], '#ffffff'); if (i % 7 !== 2 && i % 7 !== 6) pen.part(Rigs.frame(K, 0, 1), 'box', [-3.1 + i * 0.39, 0.16, -0.14], [0.2, 0.12, 0.7], '#1a161e'); }
        for (i = 0; i < 4; i++) { var l = frac(t * 0.22 + i / 4), x = Math.sin(l * 6 + i * 2) * 1.6, y = 3 + l * 9; pen.part(f, 'box', [x, y, 0], [0.7, 0.5, 0.2], LOST[i], { a: 1 - l, rz: 0.3 }); pen.part(f, 'box', [x + 0.3, y + 0.9, 0], [0.12, 1.5, 0.12], LOST[i], { a: 1 - l }); pen.part(f, 'box', [x + 0.55, y + 1.5, 0], [0.5, 0.3, 0.12], LOST[i], { a: 1 - l }); }
      };
      return me;
    });
    Rigs.register('hourglass_campfire', function (spec) {
      var me = { radius: 60, at: spec.p, kind: 'hourglass_campfire' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 220) return;
        var f = Rigs.frame(spec.p, 0, 1), i, F = folk(), M = global.Mannequin;
        for (i = 0; i < 7; i++) pen.part(f, 'box', [Math.cos(i * TAU / 7) * 1.7, 0.3, Math.sin(i * TAU / 7) * 1.7], [0.8, 0.7, 0.8], i % 2 ? '#8a8478' : '#a49c8e', { ry: i });
        for (i = 0; i < 3; i++) pen.part(f, 'box', [0, 0.5, 0], [0.4, 0.4, 2.8], '#6a4226', { ry: i * PI / 3, rx: 0.12 });
        for (i = 0; i < 5; i++) { var k = 1 + 0.25 * Math.sin(t * 11 + i * 2); pen.part(f, 'teardrop', [Math.cos(i * 2.4) * 0.5, 1.3 + (i % 2) * 0.3, Math.sin(i * 2.4) * 0.5], [0.9, (i ? 1.7 : 2.6) * k, 0.9], i % 2 ? '#ffd23a' : '#ff8a2a', NEON); }
        pen.part(f, 'sph', [0, 1.4, 0], [8, 7, 8], '#ffa83a', { a: 0.10, m: 'neon' });
        for (i = 0; i < 6; i++) { var l = frac(t * 0.5 + i / 6); pen.part(f, 'box', [Math.sin(i * 3 + l * 4) * 0.9, 2 + l * 6, Math.cos(i * 2 + l * 3) * 0.9], [0.16, 0.16, 0.16], '#ffd23a', { m: 'neon', a: 1 - l }); }
        if (F) person(pen, child(f, [-7.0 * (spec.seed < 0 ? -1 : 1), 0, 0.6], 0, (spec.seed < 0 ? -1 : 1) * 0.9, 0), { sit: 'chair', seat: 1.3, lean: -0.3, t: t, hat: 'bucket', hatColour: '#4a9a8a', aimR: [-0.3, 1.6, 1.6], hold: 'toast', nod: 0.1, ll: 0.2, rl: 0.1 });
      };
      return me;
    });
    Rigs.register('hourglass_flame', function (spec) {
      var me = { radius: 50, at: spec.p, kind: 'hourglass_flame' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 330) return;
        var f = Rigs.frame(spec.p, 0, 1), k = 1 + 0.14 * Math.sin(t * 10 + spec.seed * 7) + 0.08 * Math.sin(t * 23 + spec.seed), l = Math.sin(t * 2.1 + spec.seed) * 0.16;
        pen.part(f, 'box', [0, 0.3, 0], [0.16, 0.8, 0.16], INK); pen.part(f, 'teardrop', [l, 1.9, 0], [1.2, 2.8 * k, 1.2], '#ff9a2a', NEON); pen.part(f, 'teardrop', [l * 0.6, 1.6, 0], [0.7, 1.7 * k, 0.7], '#fff0a0', NEON); pen.part(f, 'sph', [0, 1.9, 0], [8 * k, 8 * k, 8 * k], '#ffb04a', { a: 0.10, m: 'neon' });
      };
      return me;
    });
    Rigs.register('hourglass_barkeep', function (spec, ctx) {
      var me = { radius: 30, at: spec.p, kind: 'hourglass_barkeep' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 70) return;
        var F = folk(), M = global.Mannequin; if (!F) return;
        var who = nearest(ctx, spec.p, 18), o = M.merge(M.idle(t, 3), { kit: ['vest', { k: 'tie', c: '#a02a34' }], t: t, aimL: [0.5, 1.5, 1.3], aimR: [0.1 + Math.cos(t * 4) * 0.25, 1.7, 1.3 + Math.sin(t * 4) * 0.2], hold: 'mug' });
        if (who) { var f = Rigs.frame(spec.p, spec.yaw, 1), l = Rigs.local(f, [who.pos[0] - spec.p[0], 0, who.pos[2] - spec.p[2]]); o.turn = clamp(Math.atan2(l[0], l[2]), -1.1, 1.1); }
        F.wear(pen, person(pen, Rigs.frame(spec.p, spec.yaw, 1), o), 'bowtie', '#1a1a1e');
      };
      return me;
    });
    // screen two: a sheet on the roof, a bouncing ball, a word now and then
    Rigs.register('hourglass_sheetfilm', function (spec) {
      var me = { radius: 60, at: spec.p, kind: 'hourglass_sheetfilm' }, W = spec.w, H = spec.h;
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 230) return;
        var f = Rigs.frame(spec.p, spec.yaw, 1), u = t % 16, q = function (x, y, w, h, c, k) { pen.part(f, k || 'box', [x, y, 0.1], [w, h, 0.06], c, NEON); };
        q(0, 0, W, H, '#dff0f4');
        if (u < 11) { q(0, -H * 0.36, W, H * 0.28, '#9fc4a8'); var x = -W * 0.42 + u / 11 * W * 0.84, b = Math.abs(Math.sin(u * 2.6)) * H * 0.5; pen.part(f, 'sph', [x, -H * 0.18 + b, 0.2], [1.3, 1.3, 0.2], '#e8523e', NEON); q(x - 2.6, -H * 0.1 + Math.abs(Math.sin(u * 8)) * 0.16, 1.0, 1.0, '#3a3440'); q(x - 2.2, H * 0.06, 0.8, 0.7, '#3a3440'); q(x - 2.9 + Math.sin(u * 12) * 0.2, -H * 0.22, 0.3, 0.8, '#3a3440'); q(x - 2.3 - Math.sin(u * 12) * 0.2, -H * 0.22, 0.3, 0.8, '#3a3440'); }
        else pen.part(f, 'box', [0, 0, 0.16], [W * 0.8, H * 0.5, 0.05], '#dff0f4', { dec: say('INTERMISSION', '#dff0f4', '#3a3440', W * 1.6 / H) });
      };
      return me;
    });

    // ------------------------------------------------- who is in the study
    /* The watchmaker, the candle he works by, his cat -- and his gloves,
       when the glass is turned.  He sits back most of the time.  When a flag
       is on the run he leans in with his loupe to his eye, and the eye goes
       wherever the carrier goes, with the lamplight it gathers falling on
       them; underground he loses them, and hunts about. */
    var GLOVE = '#fffaf0', SKINT = '#c89a78', SHADE = '#a87a5c';
    Rigs.register('hourglass_watcher', function (spec, ctx) {
      var O = spec.p, me = { radius: 9000, at: O, kind: 'hourglass_watcher', lean: 0, ix: 0, iy: 0, yaw: PI, pitch: 0, lit: 0, last: 0, nod: 0, seen: null, peer: 0, tinked: -99 };
      me.event = function (kind, msg) {
        void msg;
        if (kind === 'flag_capture') me.nod = 1;
        if (kind === 'flag_take' && ctx.viewer && ctx.sound) { var v = ctx.viewer(); if (v && v.eye) ctx.sound('br_hourglass_tink', v.eye, 0.8); }
      };
      var candle = function (pen, F, t) {
        var c = [-70, DESK, -400], i, w = function (k, y, s, col, o) { far(pen, F, k, [c[0], c[1] + y, c[2]], s, col, o); };
        w('cyl', 7, [230, 14, 230], BRASS_DARK, METAL); w('cyl', 16, [190, 8, 190], BRASS, METAL); w('cyl', 150, [88, 270, 88], '#ffeec4'); w('cyl', 288, [96, 16, 96], '#fff6dc');
        for (i = 0; i < 6; i++) { var a = i * 1.05 + 0.3; far(pen, F, 'capsule', [c[0] + Math.cos(a) * 45, c[1] + 250 - hash(i) * 70, c[2] + Math.sin(a) * 45], [17, 90 + hash(i * 3) * 90, 17], '#fff6dc'); }
        w('cyl', 306, [6, 26, 6], '#2a2018');
        var fl = 1 + 0.07 * Math.sin(t * 9) + 0.05 * Math.sin(t * 23), lean = Math.sin(t * 1.7) * 3;
        far(pen, F, 'teardrop', [c[0] + lean, c[1] + 352 + fl * 4, c[2]], [44, 104 * fl, 44], '#ff9a2a', NEON); far(pen, F, 'teardrop', [c[0] + lean * 0.7, c[1] + 342, c[2]], [28, 70 * fl, 28], '#ffe48a', NEON);
        far(pen, F, 'sph', [c[0], c[1] + 346, c[2]], [240 * fl, 240 * fl, 240 * fl], '#ffb84a', { a: 0.10, m: 'neon' }); far(pen, F, 'sph', [c[0], c[1] + 346, c[2]], [420, 420, 420], '#ffa83a', { a: 0.05, m: 'neon' });
        for (i = 0; i < 4; i++) {                                 // the moths
          var b = t * (0.9 + i * 0.23) + i * 1.9, r = 70 + 34 * Math.sin(t * 0.6 + i * 2), p = [c[0] + Math.cos(b) * r, c[1] + 350 + Math.sin(b * 1.7) * 46, c[2] + Math.sin(b) * r], fp = Math.sin(t * 24 + i) * 0.9;
          far(pen, F, 'box', p, [5, 5, 15], '#8a7a68', { ry: -b }); far(pen, F, 'box', [p[0], p[1] + 2, p[2]], [34 * Math.abs(Math.cos(fp)) + 4, 2, 17], '#d8c8a8', { ry: -b, rz: fp * 0.3 });
        }
      };
      // the regulator on the far wall, which everything in here is late by
      var regulator = function (pen, F, t) {
        var w = local(t), f = child(F, [250, 640, 1226], 0, PI, 0), q = function (kind, at, size, c, o) { far(pen, f, kind, at, size, c, o); }, i, a;
        q('box', [0, -280, 0], [250, 700, 40], '#5a3422'); q('box', [0, -330, 24], [180, 520, 8], '#2a1810'); q('box', [0, 92, 4], [330, 40, 60], '#6a4028');
        q('cyl', [0, 0, 30], [380, 50, 380], '#8a5636', { rx: PI / 2 }); q('cyl', [0, 0, 50], [330, 20, 330], '#fff2d0', { rx: PI / 2, m: 'neon' });
        for (i = 0; i < 12; i++) { a = i * TAU / 12; q('box', [Math.sin(a) * 138, Math.cos(a) * 138, 62], [i % 3 ? 9 : 16, i % 3 ? 26 : 38, 4], INK, { rz: -a }); }
        [[w / 43200 * TAU, 84, 15, 66], [w / 3600 * TAU, 128, 10, 70], [smoothTick(w) / 60 * TAU, 140, 4, 74]].forEach(function (h, k) { q('box', [Math.sin(h[0]) * h[1] * 0.4, Math.cos(h[0]) * h[1] * 0.4, h[3]], [h[2], h[1] * 1.2, 4], k === 2 ? '#c8302a' : INK, { rz: -h[0] }); });
        var g = child(f, [0, -110, 34], 0, 0, Math.sin(t * PI) * 0.15); far(pen, g, 'box', [0, -180, 0], [9, 360, 6], BRASS, METAL); far(pen, g, 'cyl', [0, -370, 4], [96, 14, 96], BRASS_LIGHT, { rx: PI / 2, m: 'metal' });
      };
      var cat = function (pen, F, t) {
        /* Asleep along the edge of the desk with its tail over the rim; now
           and then it gets its chin up to see what is going on in there. */
        var into = t % 97, up = me.peer, C = '#6c6a7c', D = '#4c4a5c', L = '#e8e4ec', x = 150, z = 338, y = DESK, br = Math.sin(t * 1.1) * 3, i, s;
        var want = into > 58 && into < 80 || me.lit > 0.5 ? 1 : 0; me.peer = approach(me.peer, want, 1.3, me.dt);
        var q = function (at, size, c, o) { far(pen, F, 'box', [x + at[0], y + at[1], z + at[2]], size, c, o); };
        q([70, 58 + br / 2, 30], [190, 112 + br, 118], C); for (i = 0; i < 4; i++) q([10 + i * 36, 60 + br / 2, 30], [13, 114 + br, 119], D); q([150, 44, 20], [66, 86, 124], C);
        var hx = -58, hy = 62 + up * 88, hz = 8 - up * 40, turn = Math.sin(t * 0.3) * 0.25 * up, H = child(F, [x + hx, y + hy, z + hz], up * 0.16, PI + turn, 0);
        q([-30, 40 + up * 34, 10], [70, 78 + up * 70, 80], C); q([-34, 34 + up * 40, -32], [50, 60 + up * 60, 8], L);
        var hq = function (at, size, c, o) { far(pen, H, 'box', at, size, c, o); };
        hq([0, 0, 0], [92, 76, 74], C); hq([0, -16, 40], [46, 30, 16], L); hq([0, -6, 49], [13, 9, 5], '#ff9ab0'); hq([0, 30, 38], [10, 18, 3], D); hq([-20, 32, 38], [8, 14, 3], D); hq([20, 32, 38], [8, 14, 3], D);
        for (s = -1; s <= 1; s += 2) {
          var fk = Math.sin(t * 0.9 + s) > 0.96 ? 0.35 : 0; hq([s * 32, 48, 4], [28, 34, 14], C, { rz: -s * (0.24 + fk) }); hq([s * 32, 46, 12], [16, 22, 3], '#e8a0b0', { rz: -s * (0.24 + fk) });
          var bl = t % 5.3 < 0.16 ? 0.12 : 1, open = Math.max(0.09, up * bl); hq([s * 23, 7, 38], [22, 19 * open, 3], '#b8e84a', open > 0.2 ? NEON : null); if (open > 0.2) hq([s * 23 + clamp(me.ix * 6, -5, 5), 7, 40], [7, 17 * open, 3], '#1a1420');
          for (i = 0; i < 2; i++) hq([s * 46, -14 - i * 8, 42], [44, 1.6, 1.6], '#ffffff', { rz: -s * 0.12 * (i ? -1 : 1) });
        }
        if (up > 0.25) for (s = -1; s <= 1; s += 2) { far(pen, F, 'box', [x - 58 + s * 38, y + 42 + up * 32, z - 78], [36, 24, 52], L); far(pen, F, 'box', [x - 58 + s * 38, y + 20 + up * 20, z - 58], [30, 60, 30], C); }
        // the tail, along the rim, its end never quite still
        var p = child(F, [x + 172, y + 34, z + 10], 0, PI / 2 + 1.9, 0); for (i = 0; i < 8; i++) { p = child(p, [0, 0, i ? 27 : 0], 0.13 - Math.max(0, Math.sin(t * 0.8 - i * 0.35)) * 0.16, 0.16 + Math.sin(t * 1.3 - i * 0.5) * 0.06, 0); far(pen, p, 'box', [0, 0, 14], [24 - i * 1.2, 24 - i * 1.2, 30], i % 2 ? D : C); }
      };
      var face = function (pen, F, t, T, eye) {
        var k = me.lean, hx = clamp(me.tx || 0, -170, 170) * k, bob = Math.sin(t * 0.7) * 5, i, s;
        var base = [hx, lerp(560, 400, k) + bob - (me.nod > 0 ? Math.abs(Math.sin(me.nod * PI * 3)) * 40 : 0), lerp(980, 640, k)];
        var H = child(F, base, me.pitch, PI + me.yaw, 0), q = function (kind, at, size, c, o) { far(pen, H, kind, at, size, c, o); };
        // shirt, waistcoat, neckerchief; his sleeves on the edge of the desk
        var B = child(F, [hx * 0.5, base[1] - 330, base[2] + 110], -0.10 * k, PI, 0), v = function (kind, at, size, c, o) { far(pen, B, kind, at, size, c, o); };
        v('rbox', [0, -60, 0], [430, 420, 250], '#efe6d6'); v('capsule', [0, 110, -10], [190, 520, 200], '#efe6d6', { rz: PI / 2 });
        for (s = -1; s <= 1; s += 2) {
          v('rbox', [s * 104, -66, 20], [196, 400, 232], '#7c3440'); v('box', [s * 62, 62, 139], [66, 168, 8], '#94424e', { rz: s * 0.34 });
          v('rbox', [s * 128, -150, 138], [104, 74, 10], '#692a36');
          var el = [s * 330, -120, 120], hd = [s * 190, -lerp(250, 300, k), 330 + 60 * k], sh = [s * 244, 96, 0];
          [[sh, el, 116], [el, hd, 92]].forEach(function (L) { var a = L[0], b = L[1], d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(d[0], d[1], d[2]); far(pen, { p: point(B, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]), r: Rigs.mul(B.r, Rigs.rot(Math.atan2(Math.hypot(d[0], d[2]), d[1]), Math.atan2(d[0], d[2]), 0)), s: 1 }, 'capsule', [0, 0, 0], [L[2], l + L[2] * 0.7, L[2]], '#f6eee0'); });
          v('cyl', [(el[0] + hd[0]) / 2, (el[1] + hd[1]) / 2, (el[2] + hd[2]) / 2], [104, 16, 104], '#3a2c38', { rx: 1.0 });
          if (!T.moving) { v('rbox', hd, [92, 70, 96], GLOVE); for (i = 0; i < 4; i++) v('capsule', [hd[0] - 34 + i * 23, hd[1] - 12, hd[2] + 66], [22, 74, 22], GLOVE, { rx: PI / 2 + 0.2 + (i === 1 ? 0.14 * Math.max(0, Math.sin(t * 7)) : 0) }); }
        }
        for (i = 0; i < 4; i++) v('cyl', [0, 40 - i * 74, 141], [20, 8, 20], BRASS, { rx: PI / 2, m: 'metal' });
        for (i = 0; i < 9; i++) v('torus', [-96 + i * 24, -120 - Math.sin(i / 8 * PI) * 46, 148], [30, 22, 18], BRASS, { rx: i % 2 ? PI / 2 : 0, m: 'metal' });
        v('box', [0, 150, 96], [120, 46, 40], '#2f6a50'); v('box', [-44, 148, 120], [86, 40, 20], '#3a8a66', { rz: 0.3 }); v('box', [44, 148, 120], [86, 40, 20], '#3a8a66', { rz: -0.3 });
        q('rhead', [0, 0, 0], [300, 330, 300], SKINT); q('cyl', [0, -190, -30], [150, 120, 150], SHADE);
        q('box', [0, -34, 146], [44, 90, 60], SHADE); q('mustache', [0, -92, 156], [250, 92, 60], '#f4f0ea');
        for (s = -1; s <= 1; s += 2) { q('rbox', [s * 152, 0, -20], [36, 84, 60], SHADE); q('sph', [s * 140, 60, -40], [80, 130, 150], '#f4f0ea'); }
        q('cyl', [0, 118, -4], [316, 26, 316], '#2f6a50'); q('box', [0, 104, 190], [270, 12, 130], '#3a8a66', { rx: 0.18 }); q('box', [0, 66, 152], [230, 30, 24], '#efe9e0', { rz: 0.03 });
        q('box', [78, 18, 150], [70, 14, 10], '#8a6a54');                       // the other eye, shut
        // the loupe, and the eye in it
        var E = child(H, [-68, 14, 150], 0, 0, 0), e = function (kind, at, size, c, o) { far(pen, E, kind, at, size, c, o); };
        e('cyl', [0, 0, 26], [156, 74, 156], '#241e28', { rx: PI / 2 }); e('cyl', [0, 0, 66], [170, 18, 170], BRASS, { rx: PI / 2, m: 'metal' });
        e('cyl', [0, 0, 67], [146, 20, 146], '#fffaf2', { rx: PI / 2, m: 'neon' });
        var ix = me.ix * 34, iy = me.iy * 30, big = 1 + me.lit * 0.12;
        e('cyl', [ix, iy, 75], [84 * big, 12, 84 * big], me.lit > 0.5 ? '#ffb02a' : '#5aa0c8', { rx: PI / 2, m: 'neon' }); e('cyl', [ix, iy, 77], [74 * big, 12, 74 * big], me.lit > 0.5 ? '#ffd86a' : '#8ac8e4', { rx: PI / 2, m: 'neon' });
        for (i = 0; i < 12; i++) { var a = i * TAU / 12; e('box', [ix + Math.sin(a) * 31 * big, iy + Math.cos(a) * 31 * big, 84], [3.4, i % 3 ? 8 : 13, 2], '#2a2230', { rz: -a }); }
        e('cyl', [ix * 1.1, iy * 1.1, 80], [34 - me.lit * 8, 12, 34 - me.lit * 8], '#120e16', { rx: PI / 2 });
        e('box', [ix + Math.sin(-t * 0.9) * 9, iy + Math.cos(-t * 0.9) * 9, 87], [3, 20, 2], '#fff2d0', { rz: t * 0.9, m: 'neon' }); e('sph', [ix - 13, iy + 15, 88], [13, 13, 4], '#ffffff', NEON);
        // the lids: a blink now and then, narrowed when he is after somebody
        var bl = t % 4.7, shut = bl < 0.22 ? Math.sin(bl / 0.22 * PI) : 0, lid = Math.max(shut, me.lit * 0.24), low = Math.max(shut, me.lit * 0.16);
        e('box', [0, 74 - lid * 42, 84], [140, 12 + lid * 84, 8], SKINT); e('box', [0, -74 + low * 40, 84], [140, 12 + low * 80, 8], SKINT);
        e('cyl', [0, 0, 92], [150, 4, 150], '#dff6ff', { rx: PI / 2, a: 0.16, m: 'glass' }); e('box', [-30, 32, 96], [16, 62, 2], '#ffffff', { rz: -0.7, a: 0.4, m: 'neon' });
        void T; void eye;
        return point(E, [0, 0, 90]);
      };
      var gloves = function (pen, T, t) {
        // his fingers round the brass at both ends of the glass
        var k = smooth(T.u / 0.10) * (1 - smooth((T.u - 0.93) / 0.07)); if (k < 0.01) return;
        var G = Rigs.frame(O, 0, 1);
        for (var s = -1; s <= 1; s += 2) {
          for (var i = 0; i < 5; i++) {
            var th = i === 4, a = th ? -2.0 : 0.72 + i * 0.36, away = (1 - k) * 190, c = Math.cos(a) * s, d = Math.sin(a);
            var P = function (x, r) { return [s * (x + away), AXIS + d * r * 0.93, c * r]; };
            var J = [P(356, 84), P(338, 112), P(308, 116), P(284, th ? 104 : 108 + Math.sin(t * 5 + i) * 0.8)];
            for (var j = 0; j < 3; j++) {
              var m = [(J[j][0] + J[j + 1][0]) / 2, (J[j][1] + J[j + 1][1]) / 2, (J[j][2] + J[j + 1][2]) / 2], v = [J[j + 1][0] - J[j][0], J[j + 1][1] - J[j][1], J[j + 1][2] - J[j][2]], l = Math.hypot(v[0], v[1], v[2]);
              far(pen, { p: point(G, m), r: Rigs.rot(Math.atan2(Math.hypot(v[0], v[2]), v[1]), Math.atan2(v[0], v[2]), 0), s: 1 }, 'capsule', [0, 0, 0], [th ? 34 : 29, l + 26, th ? 34 : 29], j % 2 ? '#fff4e4' : GLOVE);
            }
          }
          far(pen, G, 'rbox', [s * (392 + away), AXIS - 6, 0], [84, 190, 210], GLOVE); far(pen, G, 'cyl', [s * (450 + away), AXIS - 20, 0], [180, 60, 180], '#f0e6d4', { rz: PI / 2 }); far(pen, G, 'cyl', [s * (610 + away), AXIS - 60, 30], [230, 280, 230], '#3a2c38', { rz: PI / 2 + s * 0.2 });
        }
      };
      me.draw = function (pen, t) {
        var T = turnAt(t), F = roomFrame(O, T); me.dt = clamp(t - me.last, 0, 0.1); me.last = t;
        me.nod = Math.max(0, me.nod - me.dt * 0.5);
        candle(pen, F, t); cat(pen, F, t); regulator(pen, F, t);
        // who he is looking at: a flag on the run, or whoever is about
        var flag = stray(ctx), who = null, lost = false, at;
        if (flag) { lost = flag.pos[1] < O[1] - 11; at = flag.pos; }
        else { var list = ctx.players ? ctx.players() : []; if (list.length) who = list[Math.floor(t / 11) % list.length]; at = who ? who.pos : null; }
        var idle = t % 53 > 36 && t % 53 < 50, want = T.moving ? 0.55 : (flag ? 1 : (idle ? 0.8 : 0));
        me.lean = approach(me.lean, want, 1.6, me.dt); me.lit = approach(me.lit, flag && !lost && !T.moving ? 1 : 0, 3, me.dt);
        var gx = 0, gy = -0.35;
        if (at && !lost) {
          var v = Rigs.local(F, [at[0] - F.p[0], at[1] - F.p[1], at[2] - F.p[2]]); me.tx = approach(me.tx || 0, v[0], 1.5, me.dt);
          var dx = v[0] - me.tx * me.lean * 0.9, dy = v[1] - 400, dz = v[2] - 640; gx = clamp(-Math.atan2(dx, -dz) * 1.5, -1, 1); gy = clamp(Math.atan2(dy, Math.hypot(dx, dz)) * 1.2 + 0.25, -1, 0.8);
        } else { gx = Math.sin(t * 2.1) * 0.9; gy = -0.3 + Math.sin(t * 1.3) * 0.5; }
        me.ix = approach(me.ix, -gx, 6, me.dt); me.iy = approach(me.iy, gy, 6, me.dt);
        me.yaw = approach(me.yaw > 2 ? 0 : me.yaw, -gx * 0.32, 2.2, me.dt); me.pitch = approach(me.pitch, 0.30 * me.lean + 0.08, 2, me.dt);
        var lens = face(pen, F, t, T, pen.eye);
        gloves(pen, T, t);
        // the light he gathers, on whoever has the flag
        if (me.lit > 0.05 && at) {
          var c = flag.team === 'red' ? TEAM_NEON.red : TEAM_NEON.blue, g = [at[0], at[1] + 0.12, at[2]], n = 6, e = pen.eye;
          var L = [lens[0] - g[0], lens[1] - g[1], lens[2] - g[2]], len = Math.hypot(L[0], L[1], L[2]), q = Math.min(1, 380 / len), up = [g[0] + L[0] * q, g[1] + L[1] * q, g[2] + L[2] * q];
          pen.rod(g, up, 9, '#ffe9a8', { a: 0.075 * me.lit, m: 'neon' }); pen.rod(g, up, 4.6, '#fff6d8', { a: 0.10 * me.lit, m: 'neon' });
          for (var i = 0; i < 12; i++) { var a = i * TAU / 12 - t * 0.8; pen.part(Rigs.frame([g[0] + Math.sin(a) * n, g[1] + 0.1, g[2] + Math.cos(a) * n], a, 1), 'box', [0, 0, 0], [i % 3 ? 0.5 : 1.0, 0.12, i % 3 ? 1.1 : 1.9], i % 3 ? '#ffe9a8' : c, { m: 'neon', a: 0.85 * me.lit }); }
          void e;
        }
      };
      return me;
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    Intro.register('br_hourglass', {
      tagline: 'You are running out of it.',
      accent: '#ffcf5e',
      cues: [[0.2, 'br_hourglass_sand', 0.9], [2.2, 'br_hourglass_turn', 0.8], [3.0, 'br_hourglass_bell', 0.8]],
      shakes: [[3.0, 4, 0.3]],
      tagY: 780, tagAt: 3.6,
      setup: function (r) {
        var g = [];
        for (var i = 0; i < 160; i++) g.push({ x: r() * K.VW, y: r() * K.VH, v: K.between(r, 160, 520), s: K.between(r, 2, 6) });
        return { grains: g };
      },
      draw: function (ctx, t, d) {
        var g = ctx.createLinearGradient(0, 0, K.VW, 0);
        g.addColorStop(0, '#7a3a1a'); g.addColorStop(0.5, '#2a1c2a'); g.addColorStop(1, '#1c2f66');
        ctx.fillStyle = g; ctx.fillRect(0, 0, K.VW, K.VH);
        d.grains.forEach(function (p) {
          ctx.fillStyle = p.x < K.VW / 2 ? '#ffcf6a' : '#c8dcff';
          ctx.fillRect(p.x, (p.y + t * p.v) % K.VH, p.s, p.s);
        });
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'The Hourglass').toUpperCase(), k = K.outBack(K.seg(t, 2.8, 3.3));
        if (k <= 0) return;
        var size = K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 130, 1200, 0.06);
        ctx.save(); ctx.translate(K.VW / 2, 440); ctx.scale(k, k);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = '#2a1c2a'; K.spaced(ctx, name, 5, 6, size * 0.06);
        ctx.fillStyle = '#ffd878'; K.spaced(ctx, name, 0, 0, size * 0.06);
        ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('br_hourglass', {
      camera: [[0, 26, 74], [0, 12, 0], 50],
      sky: { top: '#3a2434', horizon: '#a86a4a', sun: [-0.3, 0.8, 0.5], clouds: 0, tint: '#ffd8a0' },
      build: function (parts, k) {
        k.box([0, -1, 0], [120, 2, 70], '#5a3422', { st: 1 });
        [-1, 1].forEach(function (s) {
          k.shape('sph', [s * 22, 14, 0], [40, 28, 34], s < 0 ? '#ffe8c0' : '#d0e4ff', { a: 0.25, m: 'glass' });
          k.shape('cyl', [s * 22, 3.4, 0], [30, 4, 26], s < 0 ? '#eab964' : '#a4b9e4', { st: 1 });
          k.shape('cyl', [s * 42, 14, 0], [24, 3, 24], s < 0 ? '#e2ae45' : '#c2cce0', { r: [0, 0, Math.PI / 2], m: 'metal' });
          k.box([s * 26, 9, -2], [6, 10, 6], s < 0 ? '#d0644a' : '#4a74c4'); k.shape('cone', [s * 26, 17, -2], [7, 6, 7], s < 0 ? '#983a2c' : '#304688');
        });
        k.shape('cyl', [0, 14, 0], [11, 10, 11], '#e2ae45', { r: [0, 0, Math.PI / 2], m: 'metal' });
        k.player(-12, 9, 1.5, { anim: 'run', time: 0.3 });
        k.player(12, 9, -1.5, { anim: 'run', time: 0.7 });
      }
    });
  }
})(window);
