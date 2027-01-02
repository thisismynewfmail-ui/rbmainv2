/* The Glass Orchard -- the decals, sounds, planted glass, moving scenery,
   arrival scene and world-page picture of the Blackout Relay's island of
   glassblowers (app/game/maps/relay/glassorchard.py).

   What grows (the map's trees, tulips, crystals, the Mother Tree herself, the
   other islands and the mountain) is sent as one short line apiece and grown
   here once, into the static world: see GROW.

   The rig kinds:
     glassorchard_orchard    grows the bed; the fruit that swells, turns and
                             drops with a ring; the blush of every tree a
                             stolen flag goes by; the wave of the scorer's
                             colour through them all on a capture
     glassorchard_mother     the hundred fruit hung round the Mother Tree,
                             which go out when her flag is taken
     glassorchard_giant      the Giant's Breath: the furnace blows a bubble as
                             big as a house and lets it go over the island
     glassorchard_crucible   the melt in the great pot, sparks up the cone
     glassorchard_blower     glassblowers: at the iron, the bench, the pot
     glassorchard_pour       the ladle over the casting table
     glassorchard_lehr       the day's glass going down the belts, cooling
     glassorchard_drip       a drop of melt through the cellar's roof
     glassorchard_lava       the lava riding down its aqueduct
     glassorchard_volcano    smoke and stones; it answers a capture
     glassorchard_prism      the Prism Light, one white ray in, seven out
     glassorchard_sunroad    the sun's road on the lagoon
     glassorchard_caustics   light webbing on the fish vault's floor, and the
                             eye of the old fish in the ice (easter egg)
     glassorchard_smoke      the chimney pots' tinted smoke
     glassorchard_frost      glitter in the winter grove's air
     glassorchard_harp       the ice harp the wind plays
     glassorchard_chimes     wind chimes, swung in turn
     glassorchard_birds      glass birds, from crown to crown
     glassorchard_flies      butterflies, two panes each
     glassorchard_fox        the glass fox on the parapet, who watches
                             whoever has a flag
     glassorchard_deer       glass deer in the snow
     glassorchard_ducks      a kiln full of rubber ducks (easter egg)
     glassorchard_worm       the glass apple's glass tenant (easter egg)
     glassorchard_bottled    the blower who blew himself into a bottle
                             (easter egg)
     glassorchard_bather     the bath in the glass house (easter egg)
     glassorchard_eyes       the Eyemaker's window, which looks at you
     glassorchard_folk       islanders selling, sweeping, watering, fishing,
                             carrying trays of glasses very carefully
     glassorchard_lift       the pickers' baskets
     glassorchard_washing    sheets of coloured glass hung out to cool
     glassorchard_trickle    sand out of a hopper
     glassorchard_crane      the quay's crane and its grab
     glassorchard_buckets    the bucket chain up to the glasshouse's gutter
     glassorchard_barge      sand barges out past the mole
     glassorchard_cart       the cellars' sand cart */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  // ================================================================ decals
  var T = global.Textures;
  if (T && T.registerPainter) {
    var S = 128;
    var dice = function (seed) {
      var s = seed % 2147483647;
      if (s <= 0) s += 2147483646;
      return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
    };
    /* A pool of light lying on the ground under a lit tree: bright in the
       middle, gone at the rim, with the web of brighter lines that light
       makes coming through blown glass. */
    var pool = function (name, r, g, b, seed) {
      T.registerPainter('glassorchard_pool_' + name, function (ctx) {
        ctx.clearRect(0, 0, S, S);
        var rnd = dice(seed);
        var gr = ctx.createRadialGradient(64, 64, 2, 64, 64, 63);
        gr.addColorStop(0, 'rgba(' + r + ',' + g + ',' + b + ',0.78)');
        gr.addColorStop(0.35, 'rgba(' + r + ',' + g + ',' + b + ',0.46)');
        gr.addColorStop(0.7, 'rgba(' + r + ',' + g + ',' + b + ',0.16)');
        gr.addColorStop(1, 'rgba(' + r + ',' + g + ',' + b + ',0)');
        ctx.fillStyle = gr; ctx.fillRect(0, 0, S, S);
        ctx.save();
        ctx.globalCompositeOperation = 'source-atop';
        ctx.lineCap = 'round';
        for (var i = 0; i < 15; i++) {
          var a = rnd() * TAU, d = rnd() * 40, cx = 64 + Math.cos(a) * d, cy = 64 + Math.sin(a) * d;
          var rr = 7 + rnd() * 13;
          ctx.strokeStyle = 'rgba(255,255,255,' + (0.16 + rnd() * 0.26) + ')';
          ctx.lineWidth = 1 + rnd() * 1.6;
          ctx.beginPath();
          for (var k = 0; k <= 7; k++) {
            var ka = k / 7 * TAU, kr = rr * (0.7 + 0.5 * Math.sin(ka * 3 + i));
            ctx[k ? 'lineTo' : 'moveTo'](cx + Math.cos(ka) * kr, cy + Math.sin(ka) * kr * 0.8);
          }
          ctx.stroke();
        }
        ctx.restore();
      });
    };
    pool('ruby', 255, 48, 84, 11);
    pool('amber', 255, 172, 40, 12);
    pool('lime', 176, 240, 60, 13);
    pool('cobalt', 64, 112, 255, 14);
    pool('aqua', 40, 232, 226, 15);
    pool('emerald', 30, 220, 140, 16);
    pool('ice', 214, 236, 255, 17);
    pool('ember', 255, 128, 44, 18);
    pool('violet', 168, 96, 255, 19);

    // a furnace mouth: white at the heart, bars across it, coals below
    T.registerPainter('glassorchard_fire', function (ctx) {
      var g = ctx.createRadialGradient(64, 74, 4, 64, 70, 76);
      g.addColorStop(0, '#fffbe0'); g.addColorStop(0.3, '#ffd860'); g.addColorStop(0.65, '#ff8a2a'); g.addColorStop(1, '#a8301a');
      ctx.fillStyle = g; ctx.fillRect(0, 0, S, S);
      var rnd = dice(5);
      for (var i = 0; i < 26; i++) {
        ctx.fillStyle = ['#ff6a1a', '#ffb03a', '#fff0a0', '#d8401a'][i % 4];
        ctx.beginPath(); ctx.arc(rnd() * S, 106 + rnd() * 20, 5 + rnd() * 8, 0, TAU); ctx.fill();
      }
      ctx.fillStyle = 'rgba(255,250,210,0.75)';
      for (i = 0; i < 6; i++) {
        var x = 14 + i * 20, h = 34 + rnd() * 40;
        ctx.beginPath(); ctx.moveTo(x - 9, 104); ctx.quadraticCurveTo(x - 7, 104 - h * 0.6, x + rnd() * 8 - 4, 104 - h);
        ctx.quadraticCurveTo(x + 7, 104 - h * 0.6, x + 9, 104); ctx.fill();
      }
      ctx.fillStyle = '#4a2a30';
      for (i = 1; i < 4; i++) ctx.fillRect(i * 32 - 3, 0, 6, S);
      ctx.fillRect(0, 0, S, 7); ctx.fillRect(0, 121, S, 7); ctx.fillRect(0, 0, 7, S); ctx.fillRect(121, 0, 7, S);
    });
    // a tall leaded window with the fires behind it: diamonds under an arch
    T.registerPainter('glassorchard_lancet', function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 0, S);
      g.addColorStop(0, '#ff9a3a'); g.addColorStop(0.5, '#ffc85a'); g.addColorStop(1, '#fff0b0');
      ctx.fillStyle = g; ctx.fillRect(0, 0, S, S);
      var cols = ['rgba(255,70,90,0.55)', 'rgba(255,255,230,0.5)', 'rgba(255,140,30,0.5)', 'rgba(255,220,90,0.4)', 'rgba(190,90,255,0.35)'];
      var k = 0;
      for (var y = -1; y < 9; y++) for (var x = -1; x < 6; x++) {
        var cx = x * 26 + (y % 2 ? 13 : 0), cy = y * 16;
        ctx.fillStyle = cols[(k++ * 7) % 5];
        ctx.beginPath(); ctx.moveTo(cx, cy - 16); ctx.lineTo(cx + 13, cy); ctx.lineTo(cx, cy + 16); ctx.lineTo(cx - 13, cy); ctx.fill();
      }
      ctx.strokeStyle = '#4a2a38'; ctx.lineWidth = 2;
      for (var i = -10; i < 14; i++) {
        ctx.beginPath(); ctx.moveTo(i * 26, 0); ctx.lineTo(i * 26 + 104, 128); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(i * 26, 0); ctx.lineTo(i * 26 - 104, 128); ctx.stroke();
      }
      ctx.lineWidth = 9; ctx.strokeRect(2, 2, 124, 124);
      ctx.fillStyle = '#4a2a38'; ctx.fillRect(61, 0, 6, S);
    });
    // shelf over shelf of bottles with the light behind them (tinted by the wall)
    T.registerPainter('glassorchard_bottles', function (ctx) {
      ctx.clearRect(0, 0, S, S);
      var rnd = dice(77);
      ctx.fillStyle = 'rgba(255,255,255,0.16)'; ctx.fillRect(0, 0, S, S);
      for (var row = 0; row < 4; row++) {
        var foot = row * 32 + 28, x = 1;
        while (x < 124) {
          var w = 8 + Math.floor(rnd() * 8), h = 15 + rnd() * 9, kind = Math.floor(rnd() * 4), al = 0.18 + rnd() * 0.5;
          if (x + w > 127) break;
          ctx.fillStyle = rnd() < 0.55 ? 'rgba(255,255,255,' + al * 0.8 + ')' : 'rgba(30,10,50,' + al * 0.55 + ')';
          if (kind === 0) { ctx.beginPath(); ctx.arc(x + w / 2, foot - w / 2, w / 2, 0, TAU); ctx.fill(); ctx.fillRect(x + w / 2 - 1.5, foot - h, 3, h - w * 0.6); }
          else if (kind === 1) { ctx.fillRect(x, foot - h * 0.62, w, h * 0.62); ctx.fillRect(x + w * 0.3, foot - h, w * 0.4, h * 0.4); }
          else if (kind === 2) { ctx.beginPath(); ctx.moveTo(x, foot); ctx.lineTo(x + w * 0.4, foot - h); ctx.lineTo(x + w * 0.6, foot - h); ctx.lineTo(x + w, foot); ctx.fill(); }
          else { ctx.fillRect(x + 1, foot - h * 0.85, w - 2, h * 0.85); ctx.fillRect(x + w * 0.3, foot - h, w * 0.4, h * 0.2); }
          ctx.fillStyle = 'rgba(255,255,255,0.85)'; ctx.fillRect(x + 2, foot - h * 0.5, 1.5, h * 0.34);
          x += w + 1.5;
        }
        ctx.fillStyle = 'rgba(48,30,66,0.95)'; ctx.fillRect(0, foot, S, 4);
      }
      ctx.fillStyle = 'rgba(48,30,66,0.95)'; ctx.fillRect(0, 0, 3, S); ctx.fillRect(125, 0, 3, S);
    });
    // the side of a crate: boards, straw, a glass and a broken one
    T.registerPainter('glassorchard_fragile', function (ctx) {
      ctx.fillStyle = '#d89a62'; ctx.fillRect(0, 0, S, S);
      for (var i = 0; i < 4; i++) {
        ctx.fillStyle = i % 2 ? '#cc8c54' : '#e2a86e'; ctx.fillRect(0, i * 32, S, 30);
        ctx.fillStyle = 'rgba(90,50,30,0.35)'; ctx.fillRect(0, i * 32 + 30, S, 2);
      }
      ctx.fillStyle = '#a8683c'; ctx.fillRect(0, 0, 12, S); ctx.fillRect(116, 0, 12, S);
      ctx.fillStyle = '#5a3020';
      [[6, 8], [6, 120], [122, 8], [122, 120]].forEach(function (p) { ctx.beginPath(); ctx.arc(p[0], p[1], 2.4, 0, TAU); ctx.fill(); });
      ctx.fillStyle = '#b02038'; ctx.strokeStyle = '#b02038'; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.moveTo(46, 26); ctx.lineTo(82, 26); ctx.lineTo(72, 58); ctx.lineTo(56, 58); ctx.fill();
      ctx.fillRect(61, 56, 6, 20); ctx.fillRect(50, 74, 28, 6);
      ctx.strokeStyle = '#e2a86e'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(66, 24); ctx.lineTo(60, 38); ctx.lineTo(70, 44); ctx.lineTo(62, 58); ctx.stroke();
      ctx.fillStyle = '#b02038'; ctx.font = 'bold 21px Verdana, sans-serif'; ctx.textAlign = 'center'; ctx.fillText('FRAGILE', 64, 106);
    });
    // a leaf pressed between two panes: the great doors' panels
    T.registerPainter('glassorchard_leafpane', function (ctx) {
      ctx.clearRect(0, 0, S, S);
      ctx.fillStyle = 'rgba(255,255,255,0.18)'; ctx.fillRect(0, 0, S, S);
      ctx.fillStyle = 'rgba(255,255,255,0.6)';
      ctx.beginPath(); ctx.moveTo(64, 10); ctx.quadraticCurveTo(108, 50, 64, 112); ctx.quadraticCurveTo(20, 50, 64, 10); ctx.fill();
      ctx.strokeStyle = 'rgba(60,20,50,0.55)'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(64, 14); ctx.lineTo(64, 122); ctx.stroke();
      ctx.lineWidth = 2;
      for (var i = 0; i < 5; i++) {
        ctx.beginPath(); ctx.moveTo(64, 38 + i * 15); ctx.lineTo(84 - i, 26 + i * 14); ctx.moveTo(64, 38 + i * 15); ctx.lineTo(44 + i, 26 + i * 14); ctx.stroke();
      }
      ctx.lineWidth = 8; ctx.strokeRect(4, 4, 120, 120);
    });
    // a house window at dusk: warm, curtained, somebody's bottles on the sill
    T.registerPainter('glassorchard_window', function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 0, S);
      g.addColorStop(0, '#ffd070'); g.addColorStop(1, '#fff2c0');
      ctx.fillStyle = g; ctx.fillRect(0, 0, S, S);
      ctx.fillStyle = 'rgba(255,110,120,0.75)';
      ctx.beginPath(); ctx.moveTo(6, 6); ctx.lineTo(48, 6); ctx.quadraticCurveTo(40, 60, 12, 92); ctx.lineTo(6, 92); ctx.fill();
      ctx.beginPath(); ctx.moveTo(122, 6); ctx.lineTo(80, 6); ctx.quadraticCurveTo(88, 60, 116, 92); ctx.lineTo(122, 92); ctx.fill();
      [['#28b8c8', 26, 13, 30], ['#c83a6a', 50, 10, 38], ['#5a9a2a', 72, 15, 24], ['#6a4ad8', 96, 11, 34]].forEach(function (b) {
        ctx.fillStyle = b[0]; ctx.fillRect(b[1] - b[2] / 2, 118 - b[3] * 0.66, b[2], b[3] * 0.66); ctx.fillRect(b[1] - 2.5, 118 - b[3], 5, b[3] * 0.4);
      });
      ctx.fillStyle = '#5a3a4a'; ctx.fillRect(61, 0, 6, S); ctx.fillRect(0, 54, S, 6);
      ctx.lineWidth = 9; ctx.strokeStyle = '#fff4e0'; ctx.strokeRect(3, 3, 122, 122);
    });
    // a louvred shutter (over the colour of its board)
    T.registerPainter('glassorchard_shutter', function (ctx) {
      ctx.clearRect(0, 0, S, S);
      for (var i = 0; i < 11; i++) {
        ctx.fillStyle = 'rgba(0,0,0,0.28)'; ctx.fillRect(14, 12 + i * 10, 100, 3.5);
        ctx.fillStyle = 'rgba(255,255,255,0.24)'; ctx.fillRect(14, 15.5 + i * 10, 100, 3);
      }
      ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 6; ctx.strokeRect(5, 5, 118, 118);
    });
    // a plank door with a round light in it
    T.registerPainter('glassorchard_door', function (ctx) {
      ctx.fillStyle = '#9a5a6a'; ctx.fillRect(0, 0, S, S);
      for (var i = 0; i < 5; i++) { ctx.fillStyle = i % 2 ? '#8a4e60' : '#a86878'; ctx.fillRect(8 + i * 22.4, 6, 21, 122); }
      ctx.fillStyle = '#4a2a38'; ctx.fillRect(4, 86, 120, 7); ctx.fillRect(4, 26, 120, 7);
      var g = ctx.createRadialGradient(64, 54, 2, 64, 54, 18);
      g.addColorStop(0, '#fff6c0'); g.addColorStop(1, '#ffb03a');
      ctx.fillStyle = '#4a2a38'; ctx.beginPath(); ctx.arc(64, 54, 21, 0, TAU); ctx.fill();
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(64, 54, 17, 0, TAU); ctx.fill();
      ctx.fillStyle = '#4a2a38'; ctx.fillRect(62, 36, 4, 36); ctx.fillRect(46, 52, 36, 4);
      ctx.fillStyle = '#ffd860'; ctx.beginPath(); ctx.arc(108, 74, 5, 0, TAU); ctx.fill();
      ctx.lineWidth = 8; ctx.strokeStyle = '#f2e4d0'; ctx.strokeRect(3, 3, 122, 130);
    });
  }

  // ================================================== glass, and what grows of it
  /* The families of glass, as the place has them (FAM in glassorchard.py, in
     its order: a tree is sent as a number into this list). */
  var FAM = [
    { n: 'ruby', deep: '#9c1238', main: '#ff2c54', light: '#ff94a8', neon: '#ff5468', core: '#ffc2b0' },
    { n: 'amber', deep: '#b05c10', main: '#ffa822', light: '#ffd98c', neon: '#ffbc3c', core: '#fff0b4' },
    { n: 'lime', deep: '#5a8a14', main: '#a8e82c', light: '#dcff94', neon: '#c0f440', core: '#f2ffc0' },
    { n: 'cobalt', deep: '#1c3098', main: '#3462ff', light: '#94b4ff', neon: '#5a8aff', core: '#c4dcff' },
    { n: 'aqua', deep: '#107a8a', main: '#22d8d8', light: '#9cfaf2', neon: '#4cf0ea', core: '#d4fffa' },
    { n: 'emerald', deep: '#0e7a4a', main: '#1cd88c', light: '#98f8cc', neon: '#40f0a4', core: '#d0ffe8' },
    { n: 'ice', deep: '#8a9cd0', main: '#e4f0ff', light: '#ffffff', neon: '#d8ecff', core: '#ffffff' },
    { n: 'violet', deep: '#5a28a8', main: '#a05cff', light: '#d4b4ff', neon: '#b478ff', core: '#ecdcff' }
  ];
  var byName = {};
  FAM.forEach(function (f) { byName[f.n] = f; });
  var TEAM = { red: '#c4281c', blue: '#0d69ac' };
  var TEAM_NEON = { red: '#ff6a54', blue: '#63c0ff' };
  var MOLTEN = '#ffb642', EMBER = '#ff8436', WHITE_HOT = '#fff0b4', LAMP = '#ffe0a0', IRON = '#5e5678', IRON_LIGHT = '#8e86a8';

  function seeded(seed) {
    var s = Math.floor(Math.abs(seed) * 7919 + 13) % 2147483647;
    if (s <= 0) s += 2147483646;
    var f = function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
    f(); f();
    return f;
  }
  function blend(a, b, k) {
    var p = parseInt(a.slice(1), 16), q = parseInt(b.slice(1), 16), out = 0;
    for (var sh = 16; sh >= 0; sh -= 8) {
      var u = (p >> sh) & 255, v = (q >> sh) & 255;
      out = out * 256 + Math.round(u + (v - u) * k);
    }
    return '#' + ('000000' + out.toString(16)).slice(-6);
  }

  /* A tree is fifty pieces of glass, a clump of tulips a dozen, and there are
     hundreds of them: the map sends one short line for each -- what it is, where,
     how big, of which glass, which of its kind -- and they are grown here, once,
     into the static world, where they cost a frame no more than the walls do.
     Nothing grown is solid (what a body can bump into is in the map itself). */
  function Bed() { this.parts = []; }
  Bed.prototype.add = function (t, x, y, z, w, h, d, c, m, a, r, more) {
    var p = { t: t, p: [x, y, z], s: [w, h, d], c: c };
    if (m) p.m = m;
    if (a !== undefined && a !== null && a < 1) p.a = a;
    if (r) p.r = r;
    if (more) for (var k in more) p[k] = more[k];
    this.parts.push(p);
  };
  /* A bar from a to c, ``w`` thick (``d``: its other thickness). */
  Bed.prototype.rod = function (a, c, w, col, m, al, kind, d) {
    var dx = c[0] - a[0], dy = c[1] - a[1], dz = c[2] - a[2];
    var len = Math.sqrt(dx * dx + dy * dy + dz * dz);
    if (len < 1e-4) return;
    this.add(kind || 'box', (a[0] + c[0]) / 2, (a[1] + c[1]) / 2, (a[2] + c[2]) / 2, w, len, d || w, col, m, al,
             [Math.acos(Math.max(-1, Math.min(1, dy / len))), Math.atan2(dx, dz), 0]);
  };
  /* A twisted cane: square slabs, each turned a little on the one below. */
  Bed.prototype.cane = function (x, y, z, h, w0, w1, cols, step, turn, al) {
    var n = Math.max(2, Math.round(h / step)), dy = h / n;
    for (var i = 0; i < n; i++) {
      var u = (i + 0.5) / n, w = w0 + (w1 - w0) * u;
      var c = cols[Math.min(cols.length - 1, Math.floor(u * cols.length))];
      this.add('box', x, y + dy * (i + 0.5), z, w, dy * 0.94, w, i % 2 ? c : blend(c, '#ffffff', 0.3), i % 2 ? 'neon' : 'glass',
               i % 2 ? al : al + 0.2, [0, turn * i + 0.2, 0]);
    }
  };
  /* A blown bubble: its light, its clear skin, the seed it was blown round. */
  Bed.prototype.bubble = function (x, y, z, r, c, rim, core, a, k) {
    this.add('sph', x, y, z, 1.9 * r, 1.9 * r, 1.9 * r, c, 'neon', a);
    if (rim) this.add('sph', x, y, z, 2 * r, 2 * r, 2 * r, rim, 'glass', 0.1);
    k = k || 0.34;
    if (core) this.add('sph', x, y, z, 2 * k * r, 2 * k * r, 2 * k * r, core, 'neon');
  };

  var GROW = {
    // a crown of bubbles on arms of drawn glass, square leaves all over it
    bubble: function (b, x, y, z, s, f, rnd, seed, lite) {
      b.cane(x, y, z, 11 * s, 2.8 * s, 1.8 * s, [f.deep, f.deep, f.main], 1.3, 0.34, 0.5);
      var k, a, top = y + 11 * s;
      for (k = 0; k < 4; k++) {
        a = k * TAU / 4 + seed;
        b.rod([x + Math.cos(a) * s, y + 1.8 * s, z + Math.sin(a) * s], [x + Math.cos(a) * 3.2 * s, y + 0.15, z + Math.sin(a) * 3.2 * s],
              0.8 * s, f.deep, 'neon', 0.7);
      }
      var crown = [[0, 4.4, 0, 4.5]], n = lite ? 4 : 5;
      for (k = 0; k < n; k++) {
        a = k * TAU / n + seed * 1.7 + (rnd() - 0.5) * 0.4;
        var d = 3.8 + rnd() * 0.8;
        crown.push([Math.cos(a) * d, 1.8 + rnd() * 1.4, Math.sin(a) * d, 2.6 + rnd() * 0.7]);
      }
      for (k = 0; k < (lite ? 1 : 2); k++) {
        a = k * Math.PI + seed * 0.9;
        crown.push([Math.cos(a) * 2.4, 6.8 + rnd(), Math.sin(a) * 2.4, 2.2 + rnd() * 0.6]);
      }
      crown.forEach(function (q, i) {
        var cx = x + q[0] * s, cy = top + q[1] * s, cz = z + q[2] * s;
        if (i > 0 && i <= n) b.rod([x, top - 0.6 * s, z], [cx, cy, cz], 0.5 * s, f.light, 'neon', 0.75);
        b.bubble(cx, cy, cz, q[3] * s, [f.main, f.main, f.neon, f.deep][i % 4], i < 3 && !lite ? f.light : '', i % 2 ? f.light : f.core, i ? 0.42 : 0.32);
      });
      var m = lite ? 9 : 15;
      for (k = 0; k < m; k++) {
        a = k * 2.399 + seed;
        var v = 1 - 2 * (k + 0.5) / m, rr = Math.sqrt(Math.max(0, 1 - v * v)) * 6.6, w = (1.4 + rnd() * 0.9) * s;
        b.add('box', x + Math.cos(a) * rr * s, top + (4 + v * 4.6) * s, z + Math.sin(a) * rr * s, w, 0.22 * s, w, [f.light, f.neon, f.main][k % 3],
              'neon', 0.82, [rnd() * 1.4 - 0.7, a, rnd() * 1.4 - 0.7]);
      }
    },
    // square leaves of coloured glass threaded on a lit stem
    pane: function (b, x, y, z, s, f, rnd, seed, g) {
      g = FAM[g] || f;
      b.cane(x, y, z, 7.2 * s, 2.4 * s, 1.5 * s, [f.deep, f.main], 1.3, 0.34, 0.5);
      for (var k = 0; k < 9; k++) {
        var w = (9.6 * Math.pow(1 - k / 8, 0.8) + 1.6) * s;
        if (k === 0) w = 7.4 * s;
        b.add('box', x, y + (9 + 1.25 * k) * s, z, w, 0.62 * s, w, [f.main, g.main, f.light, g.neon, f.neon][(k + seed) % 5], k % 2 ? 'neon' : 'glass',
              k % 2 ? 0.6 : 0.8, [0, 0.42 * k + seed, 0], { st: 1 });
      }
      b.add('gem', x, y + 20.6 * s, z, 1.8 * s, 2.8 * s, 1.8 * s, f.neon, 'neon');
    },
    // frosted boughs in tiers, a fringe of icicles on every one
    icicle: function (b, x, y, z, s, f, rnd, seed) {
      b.cane(x, y, z, 17 * s, 2.4 * s, 0.9 * s, ['#b4c4f0', '#dce6ff', '#ffffff'], 1.7, 0.34, 0.55);
      [[9.6, 5.6, 8], [13, 4.2, 6], [16, 2.8, 4]].forEach(function (q, t) {
        b.add('cone', x, y + (q[0] + 1.6) * s, z, 2 * q[1] * s, 3.6 * s, 2 * q[1] * s, ['#c8dcff', '#dce8ff', '#f4f8ff'][t], 'neon', 0.62);
        for (var k = 0; k < q[2]; k++) {
          var a = k * TAU / q[2] + seed + t * 0.4, ln = (1.6 + rnd() * 1.4) * s;
          b.add('icicle', x + Math.cos(a) * (q[1] - 0.5) * s, y + (q[0] - 0.1) * s - ln / 2, z + Math.sin(a) * (q[1] - 0.5) * s, 0.8 * s, ln, 0.8 * s,
                '#f4faff', 'neon', 0.85);
        }
      });
      b.add('star', x, y + 19.6 * s, z, 2.6 * s, 2.6 * s, 0.7 * s, '#ffffff', 'neon');
    },
    // threads of drawn glass with cut drops on them, off arched canes
    willow: function (b, x, y, z, s, f, rnd, seed) {
      b.cane(x, y, z, 13 * s, 2.6 * s, 1.6 * s, [f.deep, f.main], 1.3, 0.34, 0.5);
      var top = y + 13 * s;
      b.bubble(x, top + 0.8 * s, z, 2.6 * s, f.main, f.light, f.core, 0.45);
      for (var k = 0; k < 11; k++) {
        var a = k * TAU / 11 + seed, r = (4.6 + rnd() * 1.8) * s, ca = Math.cos(a), sa = Math.sin(a);
        var e = [x + ca * r, top + (rnd() * 1.8 - 0.6) * s, z + sa * r], m = [x + ca * r * 0.55, top + 2.4 * s, z + sa * r * 0.55];
        b.rod([x, top - 0.4 * s, z], m, 0.46 * s, f.light, 'neon', 0.8);
        b.rod(m, e, 0.34 * s, f.light, 'neon', 0.8);
        var ln = (5 + rnd() * 3.4) * s;
        b.add('box', e[0], e[1] - ln / 2, e[2], 0.13, ln, 0.13, f.light, 'neon', 0.75);
        b.add('teardrop', e[0], e[1] - ln * 0.45, e[2], 0.7 * s, 1.05 * s, 0.7 * s, k % 2 ? f.neon : f.main, 'neon', 0.85);
        b.add('teardrop', e[0], e[1] - ln, e[2], 1.05 * s, 1.6 * s, 1.05 * s, k % 2 ? f.main : f.neon, 'neon', 0.85);
      }
    },
    // a palm: blades of green glass and a bunch of bubbles for nuts
    palm: function (b, x, y, z, s, f, rnd, seed) {
      var k, a;
      for (k = 0; k < 7; k++) {
        var w = (2 - 0.9 * (k + 0.5) / 7) * s;
        b.add('box', x, y + 13 * s * (k + 0.5) / 7, z, w, 13 * s / 7 * 0.92, w, k % 2 ? '#ffb84e' : '#ffd98c', k % 2 ? 'glass' : 'neon', 0.8, [0, 0.5 * k, 0]);
      }
      var top = y + 13 * s;
      for (k = 0; k < 7; k++) {
        a = k * TAU / 7 + seed;
        var c = Math.cos(a), d = Math.sin(a);
        b.rod([x, top, z], [x + c * 3.4 * s, top + 2 * s, z + d * 3.4 * s], 1.6 * s, f.deep, 'neon', 0.85, 'leaf', 0.2);
        b.rod([x + c * 2.2 * s, top + 1.6 * s, z + d * 2.2 * s], [x + c * 7.6 * s, top - (0.6 + 0.9 * (k % 2)) * s, z + d * 7.6 * s], 3 * s,
              k % 2 ? f.neon : f.main, 'neon', 0.75, 'leaf', 0.2);
      }
      for (k = 0; k < 3; k++) {
        a = k * TAU / 3 + seed;
        b.bubble(x + Math.cos(a) * s, top - 0.9 * s, z + Math.sin(a) * s, 0.8 * s, '#ffa822', '', '#fff0b4', 0.6);
      }
    },
    // a clump of glass tulips
    posy: function (b, x, y, z, s, f, rnd, seed) {
      for (var k = 0; k < 3; k++) {
        var a = k * 2.1 + seed, px = x + Math.cos(a) * 0.7 * s, pz = z + Math.sin(a) * 0.7 * s, h = (1.6 + 0.7 * ((k + seed) % 3)) * s;
        var c = [f.main, f.neon, f.light][k];
        b.add('box', px, y + h / 2, pz, 0.16, h, 0.16, byName.lime.main, 'neon', 0.9);
        b.add('box', px, y + h + 0.25 * s, pz, 0.62 * s, 0.6 * s, 0.62 * s, c, 'neon', 0.95, [0, a, 0]);
        b.add('box', px, y + h + 0.62 * s, pz, 0.86 * s, 0.5 * s, 0.24 * s, c, 'neon', 0.95, [0, a, 0]);
        b.add('box', px, y + h + 0.62 * s, pz, 0.24 * s, 0.5 * s, 0.86 * s, c, 'neon', 0.95, [0, a, 0]);
      }
    },
    // glass grass
    tuft: function (b, x, y, z, s, f, rnd, seed) {
      for (var k = 0; k < 4; k++) {
        var a = k * 1.7 + seed, ln = (1.8 + 0.5 * (k % 3)) * s;
        b.rod([x, y, z], [x + Math.cos(a) * 0.9 * s, y + ln, z + Math.sin(a) * 0.9 * s], 0.5 * s, [f.main, f.neon, f.light, f.deep][k], 'neon', 0.85, 'leaf', 0.12);
      }
    },
    // one cut crystal, ``w`` across, ``s`` long, pointing along (lean, turn)
    crystal: function (b, x, y, z, s, f, rnd, shade, w, lean, turn) {
      var d = [Math.sin(lean) * Math.cos(turn), Math.cos(lean), Math.sin(lean) * Math.sin(turn)];
      var c = [f.main, f.neon, f.light, f.deep][shade % 4], e = [x + d[0] * s, y + d[1] * s, z + d[2] * s];
      b.rod([x, y, z], e, w, c, 'neon', 0.85, 'hexprism');
      b.rod(e, [e[0] + d[0] * w * 1.1, e[1] + d[1] * w * 1.1, e[2] + d[2] * w * 1.1], w, blend(c, '#ffffff', 0.4), 'neon', 0.85, 'cone');
    },
    // a hanging basket, trailing
    basket: function (b, x, y, z, s, f) {
      b.add('box', x, y - 1, z, 0.16, 2, 0.16, '#f0f4f8');
      b.add('cone', x, y - 2.8, z, 2.9, 1.7, 2.9, '#a06c46', '', 1, [Math.PI, 0, 0]);
      b.add('sph', x, y - 2, z, 2.7, 1.5, 2.7, f.main, 'neon', 0.8);
      for (var k = 0; k < 5; k++) {
        var a = k * TAU / 5, ln = 1.6 + 0.7 * (k % 3), px = x + Math.cos(a) * 1.25, pz = z + Math.sin(a) * 1.25;
        b.add('box', px, y - 2.6 - ln / 2, pz, 0.12, ln, 0.12, f.light, 'neon', 0.8);
        b.add('gem', px, y - 2.7 - ln, pz, 0.6, 0.7, 0.6, f.neon, 'neon');
      }
    },
    // a fish caught in the set glass, in boxes, an eye that goes on looking
    fish: function (b, x, y, z, s, f, rnd, kind, yaw, big) {
      var koi = [['#ff8a2a', '#fff4e0'], ['#fff4e0', '#ff5a2a'], ['#ffd23a', '#fff4e0'], ['#5a4a7a', '#ffb43a'], ['#ff5a3a', '#ffd0b0'], ['#6a7aa8', '#a8b8e0']];
      var body = koi[kind][0], patch = koi[kind][1], cy = Math.cos(yaw), sy = Math.sin(yaw);
      var at = function (dx, dy, dz, w, h, d, c, lit) {
        b.add('box', x + (dx * cy + dz * sy) * s, y + dy * s, z + (-dx * sy + dz * cy) * s, w * s, h * s, d * s, c, lit ? 'neon' : '', lit ? 0.92 : 1, [0, yaw, 0]);
      };
      at(0, 0, 0, 3.2, 1, 1.1, body, 1); at(1.9, 0, 0, 1, 0.8, 0.9, patch, 1); at(-0.5, 0.06, 0, 1.1, 1.04, 1.16, patch, 1);
      at(-1.9, 0, 0, 0.9, 0.7, 0.7, body, 1); at(-2.9, 0.1, 0, 1.3, 1.5, 0.2, patch, 1); at(0.2, 0.7, 0, 1.4, 0.6, 0.16, patch, 1);
      for (var sd = -1; sd <= 1; sd += 2) {
        at(0.7, -0.3, sd * 0.85, 0.9, 0.14, 0.8, patch, 1); at(2, 0.16, sd * 0.47, 0.26, 0.26, 0.08, '#1a1420');
        if (big) { at(2.6, -0.2, sd * 0.5, 0.9, 0.08, 0.1, body, 1); at(3, -0.35, sd * 0.7, 0.6, 0.08, 0.1, body, 1); }
      }
    },
    // the broken edges bristling out of a heap of cullet
    shards: function (b, x, y, z, s, f, rnd, seed, rx, rz, levels) {
      for (var k = 0; k < 30; k++) {
        var a = rnd() * TAU, q = Math.sqrt(0.02 + rnd() * 0.98), w = 1 + rnd() * 1.9;
        var lev = Math.min(levels, Math.max(0, (1 - q) / 0.74 * (levels - 1) + 1));
        b.add('box', x + Math.cos(a) * rx * q * 0.96, y + 1.7 * lev - 0.3, z + Math.sin(a) * rz * q * 0.96, w, 0.2 + rnd() * 0.3, w * (0.6 + rnd() * 0.7),
              [f.neon, f.light, f.main, '#ffffff'][k % 4], 'neon', 0.8, [rnd() * 2.6 - 1.3, rnd() * 3, rnd() * 1.2 - 0.6]);
      }
    },
    // a run of blown balusters along x (or z), ``n`` of them, ``s`` apart
    drops: function (b, x, y, z, s, f, rnd, n, g, along) {
      g = FAM[g] || f;
      for (var k = 0; k < n; k++) {
        b.add('teardrop', x + (along ? 0 : k * s), y, z + (along ? k * s : 0), 0.95, 1.7, 0.95, k % 2 ? g.main : f.main, 'neon', 0.9);
      }
    },
    // the splash that never fell, in the middle of the pond
    splash: function (b, x, y, z) {
      b.add('box', x, y + 4.4, z, 1.2, 8.8, 1.2, '#eaffff', 'neon');
      for (var k = 0; k < 14; k++) {
        var a = k * TAU / 14, c = Math.cos(a), s = Math.sin(a), reach = k % 2 ? 6.6 : 5, up = k % 2 ? 7.4 : 9.4;
        b.rod([x + c * 2, y, z + s * 2], [x + c * 4.2, y + 4.4, z + s * 4.2], 1.5, '#9cf4ff', 'neon', 0.55, 'box', 0.5);
        b.rod([x + c * 4.2, y + 4.4, z + s * 4.2], [x + c * reach, y + up, z + s * reach], 0.8, '#dcfcff', 'neon', 0.7, 'box', 0.4);
        b.add('teardrop', x + c * (reach + 0.4), y + up + 0.9, z + s * (reach + 0.4), 0.9, 1.3, 0.9, '#ffffff', 'neon', 0.85);
      }
      [8.5, 12.5, 17].forEach(function (r, i) { b.add('ring', x, y + 0.05, z, 2 * r, 0.06, 2 * r, '#eaffff', 'neon', [0.3, 0.2, 0.12][i]); });
    },
    // the petals of a lotus round its lamp
    lotus: function (b, x, y, z, s, f) {
      b.add('sph', x, y + 4.6, z, 2.4, 2.4, 2.4, f.core, 'neon');
      for (var j = 0; j < 8; j++) {
        var a = j * TAU / 8, c = Math.cos(a), d = Math.sin(a);
        b.rod([x + c * 1.6, y + 0.6, z + d * 1.6], [x + c * 3.8, y + 4.8 - 0.6 * (j % 2), z + d * 3.8], 2.6, j % 2 ? f.light : f.main, 'neon', 0.85, 'leaf', 0.3);
      }
    },
    // bulrushes
    rushes: function (b, x, y, z) {
      for (var j = 0; j < 5; j++) {
        var px = x + (j - 2) * 0.7, pz = z + ((j * 3) % 5 - 2) * 0.4, h = 4 + (j * 7 % 4) * 0.9;
        b.add('box', px, y + h / 2, pz, 0.18, h, 0.18, byName.lime.main, 'neon', 0.9);
        b.add('box', px, y + h + 0.6, pz, 0.46, 1.4, 0.46, '#ff9a4a', 'neon', 0.9);
      }
    },
    // the Mother Tree: roots like the ribs of a tent, trunk, boughs, crown
    mother: function (b, x, y, z, s, f, rnd, which, g, t3) {
      g = FAM[g]; t3 = FAM[t3];
      var pts = [[2.6, 28.5], [6.4, 23], [9.6, 16], [12.2, 10], [13.8, y + 0.1]], ws = [3, 2.6, 2.2, 1.9], sx = x < 0 ? -1 : 1, k, a;
      [30, 75, 120, 165, 195, 240, 285, 330].forEach(function (deg) {
        a = deg * Math.PI / 180;
        var ca = Math.cos(a) * sx, sa = Math.sin(a);
        for (var j = 0; j < 4; j++) {
          var p = [x + ca * pts[j][0], pts[j][1], z + sa * pts[j][0]], q = [x + ca * pts[j + 1][0], pts[j + 1][1], z + sa * pts[j + 1][0]];
          b.rod(p, q, ws[j] + 0.5, [f.main, f.light, f.main, f.neon][j], 'neon', 0.5);
          b.rod(p, q, ws[j] * 0.5, f.core, 'neon');
        }
        for (j = 0; j < 2; j++) {
          var a2 = a + (j - 0.5) * 0.9;
          b.rod([x + ca * 14, y + 1.2, z + sa * 14], [x + Math.cos(a2) * 17.4 * sx, y + 0.1, z + Math.sin(a2) * 17.4], 0.7, f.main, 'neon', 0.8);
        }
      });
      b.cane(x, 26, z, 28, 7.6, 5.2, [f.deep, f.main, f.main], 1.9, 0.22, 0.5);
      var crown = [[0, 70, 0, 10.5]];
      for (k = 0; k < 7; k++) {
        a = k * TAU / 7 + 0.3;
        var d = 12 + rnd() * 2.5;
        crown.push([Math.cos(a) * d, 63.5 + rnd() * 4.5, Math.sin(a) * d, 6.6 + rnd() * 1.8]);
      }
      for (k = 0; k < 4; k++) { a = k * TAU / 4 + 0.9; crown.push([Math.cos(a) * 7, 77 + rnd() * 3, Math.sin(a) * 7, 5 + rnd() * 1.4]); }
      crown.push([0.5, 84.5, -0.6, 4.6]);
      crown.forEach(function (q, i) {
        if (i > 0 && i < 8) {
          b.rod([x, 48, z], [x + q[0] * 0.5, 57, z + q[2] * 0.5], 1.7, f.light, 'neon', 0.8);
          b.rod([x + q[0] * 0.5, 57, z + q[2] * 0.5], [x + q[0], q[1], z + q[2]], 1.2, f.light, 'neon', 0.8);
        }
        b.bubble(x + q[0], q[1], z + q[2], q[3], [f.main, g.main, f.neon, f.deep, f.main, t3.main][i % 6], f.light, f.core, i ? 0.4 : 0.3, 0.28);
      });
      for (k = 0; k < 46; k++) {
        a = k * 2.399;
        var v = 1 - 2 * (k + 0.5) / 46, rr = Math.sqrt(Math.max(0, 1 - v * v)) * 20, w = 3.4 + rnd() * 2.2;
        b.add('box', x + Math.cos(a) * rr, 72 + v * 14, z + Math.sin(a) * rr, w, 0.5, w, [f.light, g.neon, f.main, f.neon][k % 4], 'neon', 0.8,
              [rnd() * 1.6 - 0.8, a, rnd() * 1.6 - 0.8]);
      }
      // her roof's panes, on the floor where they fell
      for (k = 0; k < 12; k++) {
        a = k * 2.2 + 0.4;
        var r = 16 + (k * 5 % 7), px = Math.cos(a) * r, pz = Math.sin(a) * r;
        if ((Math.abs(pz) < 7 && px > 8) || Math.abs(pz) > 18.5) continue;
        b.add('box', x + px * sx, y + 0.3, z + pz, 2.4, 0.1, 1.6, f.light, 'neon', 0.6, [0.09, a * 2, 0.06]);
      }
    },
    // strings of beads hung up to dry, the rainbow along the rail
    beads: function (b, x, y, z, s, f, rnd, which, n, len) {
      var order = ['ruby', 'amber', 'lime', 'emerald', 'aqua', 'cobalt', 'violet'];
      for (var k = 0; k < n; k++) {
        var g = byName[order[Math.floor(k * 7 / n)]], px = x + k * s, pz = z - 0.5 * (k % 2), ln = len * (0.76 + 0.24 * ((k * 5) % 4) / 3);
        b.add('box', px, y - ln / 2, pz, 0.12, ln, 0.12, g.light, 'neon', 0.7);
        for (var j = 0; j < 4; j++) b.add('gem', px, y - 0.8 - (ln - 1) * j / 3, pz, 0.8, 0.9, 0.8, j % 2 ? g.neon : g.main, 'neon', 0.95);
      }
    },
    // a ceiling full of lamps
    lamps: function (b, x, y, z, s, f, rnd, which, n, w, d) {
      var cols = Math.ceil(Math.sqrt(n * w / d)), rows = Math.ceil(n / cols);
      for (var k = 0; k < n; k++) {
        var px = x + ((k % cols) + 0.5) / cols * w - w / 2 + (rnd() - 0.5) * 1.4, pz = z + (Math.floor(k / cols) + 0.5) / rows * d - d / 2 + (rnd() - 0.5) * 1.4;
        var drop = 0.8 + rnd() * 2.2, g = FAM[(k * 3) % 8];
        b.add('box', px, y - drop / 2, pz, 0.12, drop, 0.12, IRON);
        b.add(['sph', 'teardrop', 'gem', 'sph'][k % 4], px, y - drop - 0.7, pz, 1.5, 1.7, 1.5, k % 2 ? g.core : g.neon, 'neon', 0.95);
      }
    },
    // glass on a shelf along x (or z), ``n`` pieces, ``s`` apart
    wares: function (b, x, y, z, s, f, rnd, seed, n, more, along) {
      var kinds = ['cone', 'teardrop', 'gem', 'cyl', 'teardrop', 'hexprism'];
      for (var k = 0; k < n; k++) {
        var g = FAM[(k * 3 + seed) % 8], h = 1.3 + 0.6 * ((k * 7 + seed) % 3), t = kinds[(k * 5 + seed) % 6];
        b.add(t, x + (along ? 0 : k * s), y + h / 2, z + (along ? k * s : 0), t === 'cyl' ? 0.8 : 1.1, h, t === 'cyl' ? 0.8 : 1.1, k % 2 ? g.neon : g.main, 'neon', 0.9);
      }
    },
    // one of the other islands, its own orchard lit
    isle: function (b, x, y, z, s, f, rnd, which, kiln) {
      var k, w, greys = ['#5a4a78', '#6a588c', '#7c68a2'];
      for (k = 0; k < 3; k++) {
        w = s * (1 - 0.26 * k);
        b.add('box', x, y + 3 * k + 1.5, z, 2 * w, 3, 1.2 * w, greys[k]);
      }
      for (k = 0; k < 6; k++) {
        var a = rnd() * TAU, px = x + Math.cos(a) * s * 0.42, pz = z + Math.sin(a) * s * 0.24, h = 4 + rnd() * 3;
        b.add('box', px, y + 9 + h * 0.8, pz, 1.4, h * 1.6, 1.4, f.core, 'neon');
        b.add('sph', px, y + 9 + h * 2.2, pz, h * 2, h * 1.8, h * 2, k % 2 ? f.neon : f.main, 'neon', 0.75);
      }
      if (kiln) {
        for (k = 0; k < 5; k++) { w = 18 - 3 * k; b.add('box', x, y + 12.5 + 7 * k, z, w, 7, w, ['#f07a52', '#e2663e', '#ff9268', '#cc5838', '#ec7048'][k]); }
        b.add('cyl', x, y + 44.4, z, 6, 0.8, 6, MOLTEN, 'neon');
      }
    },
    // the mountain: rings of blocks up to the crater, rivers of it down the face
    volcano: function (b, x, y, z, s, f, rnd) {
      var tones = ['#4a3a66', '#54446f', '#5e4c7a', '#685684', '#5a4874', '#4e3e68'], k, j;
      for (k = 0; k < 11; k++) {
        var r = 300 - 25 * k, n = 22 - k, yy = y - 2 + 17 * k;
        for (j = 0; j < n; j++) {
          var a = Math.PI + Math.PI * (j + 0.5) / n, w = TAU * r * 0.62 / n + 4 + rnd() * 8, top = yy + 17 + rnd() * 9;
          b.add('box', x + Math.cos(a) * r * 1.35, (yy + top) / 2 - 4, z + Math.sin(a) * r * 0.82, w, top - yy + 8, 44, tones[(j + k) % 6], '', 1, [0, -a - Math.PI / 2, 0]);
        }
      }
      b.add('cyl', x, y + 186, z, 96, 4, 80, MOLTEN, 'neon');
      b.add('sph', x, y + 190, z, 130, 60, 100, EMBER, 'neon', 0.2);
      [-8, -96, 96].forEach(function (x0, i) {
        var px = x0 * 0.35, r = 40, yy = 186;
        while (yy > 60) {
          var nr = r + 25, nx = px + (x0 - px) * 0.25 + (rnd() - 0.5) * 24, ny = yy - 17;
          b.rod([x + px, y + yy + 6, z - r * 0.82 - 20], [x + nx, y + ny + 6, z - nr * 0.82 - 20], i ? 5 : 9, i ? EMBER : MOLTEN, 'neon', 1, 'box', 3);
          px = nx; r = nr; yy = ny;
        }
      });
    }
  };
  var SOWN = ['bubble', 'pane', 'icicle', 'willow', 'palm', 'posy', 'tuft', 'crystal', 'basket', 'fish', 'shards', 'drops', 'splash', 'lotus', 'rushes',
              'mother', 'beads', 'lamps', 'wares', 'isle', 'volcano'];

  /* The whole bed, grown: ``sown`` is the map's list, a line for each --
     [kind, x, y, z, size, glass, which, ...its own]. */
  function grow(sown) {
    var bed = new Bed();
    for (var i = 0; i < sown.length; i++) {
      var q = sown[i], fn = GROW[SOWN[q[0]]];
      if (fn) fn(bed, q[1], q[2], q[3], q[4], FAM[q[5]] || FAM[0], seeded(q[6] + i * 0.37 + 1), q[6], q[7], q[8], q[9], q[10]);
    }
    return bed.parts;
  }

  // ================================================================ sounds
  /* Everything here rings: struck glass is a note with two thin partials well
     above it, none of them quite in tune. */
  var GA = global.GameAudio;
  if (GA) {
    var ring = function (au, f, dur, gain) {
      au.tone({ type: 'sine', freq: f, dur: dur, gain: gain });
      au.tone({ type: 'sine', freq: f * 2.76, dur: dur * 0.6, gain: gain * 0.35 });
      au.tone({ type: 'sine', freq: f * 5.4, dur: dur * 0.3, gain: gain * 0.16 });
    };
    GA.register('br_glassorchard_ting', function (vol) {
      ring(this, 1180 + Math.floor(vol * 97 % 5) * 130, 0.9, 0.045 * vol);
      this.later(170, function () { ring(this, 1490, 0.4, 0.018 * vol); });
      this.later(290, function () { ring(this, 1490, 0.25, 0.01 * vol); });
    });
    GA.register('br_glassorchard_chime', function (vol) {
      [880, 1175, 1319, 1760, 1568].forEach(function (f, i) {
        this.later(i * 140 + (i % 2) * 60, function () { ring(this, f, 1.4, 0.016 * vol); });
      }, this);
    });
    GA.register('br_glassorchard_harp', function (vol) {
      [523, 659, 784, 988, 1175, 1319, 1568].forEach(function (f, i) {
        this.later(i * 75, function () { ring(this, f, 1.8, 0.022 * vol); });
      }, this);
    });
    GA.register('br_glassorchard_chord', function (vol) {
      [262, 392, 523, 659, 784, 1047, 1319].forEach(function (f, i) {
        this.later(i * 55, function () { ring(this, f, 2.6, 0.034 * vol); });
      }, this);
      this.noise({ filter: 'highpass', freq: 6000, freqEnd: 3500, dur: 1.4, gain: 0.02 * vol });
    });
    GA.register('br_glassorchard_breath', function (vol) {
      this.noise({ filter: 'bandpass', freq: 420, freqEnd: 760, dur: 1.5, gain: 0.05 * vol });
      this.tone({ type: 'sine', freq: 150, freqEnd: 235, dur: 1.5, gain: 0.025 * vol });
    });
    GA.register('br_glassorchard_pop', function (vol) {
      this.tone({ type: 'sine', freq: 620, freqEnd: 140, dur: 0.16, gain: 0.09 * vol });
      this.later(60, function () {
        for (var i = 0; i < 7; i++) (function (au, k) { au.later(k * 70, function () { ring(au, 1300 + k * 210, 0.7, 0.014 * vol); }); })(this, i);
      });
    });
    GA.register('br_glassorchard_hiss', function (vol) {
      this.noise({ filter: 'highpass', freq: 2600, freqEnd: 5200, dur: 0.8, gain: 0.05 * vol });
      this.noise({ filter: 'lowpass', freq: 500, freqEnd: 200, dur: 0.5, gain: 0.04 * vol });
    });
    GA.register('br_glassorchard_roar', function (vol) {
      this.noise({ filter: 'lowpass', freq: 240, freqEnd: 170, dur: 2.2, gain: 0.07 * vol });
      this.tone({ type: 'sawtooth', freq: 46, freqEnd: 40, dur: 2.0, gain: 0.018 * vol });
    });
    GA.register('br_glassorchard_quack', function (vol) {
      [0, 210].forEach(function (d) {
        this.later(d, function () {
          this.tone({ type: 'sawtooth', freq: 720, freqEnd: 480, dur: 0.12, gain: 0.05 * vol });
          this.tone({ type: 'square', freq: 1440, freqEnd: 960, dur: 0.1, gain: 0.014 * vol });
        });
      }, this);
    });
    GA.register('br_glassorchard_knock', function (vol) {
      [0, 180, 360].forEach(function (d) { this.later(d, function () { ring(this, 640, 0.18, 0.05 * vol); }); }, this);
    });
    GA.register('br_glassorchard_rumble', function (vol) {
      this.noise({ filter: 'lowpass', freq: 150, freqEnd: 60, dur: 2.6, gain: 0.16 * vol });
      this.tone({ type: 'sine', freq: 52, freqEnd: 30, dur: 2.2, gain: 0.08 * vol });
    });
    GA.register('br_glassorchard_fox', function (vol) {
      ring(this, 1568, 0.3, 0.03 * vol);
      this.later(120, function () { ring(this, 2093, 0.5, 0.026 * vol); });
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var child = Rigs.child, point = Rigs.point, frame = Rigs.frame, hash = Rigs.hash, clamp = Rigs.clamp;
    var approach = Rigs.approach, approachAngle = Rigs.approachAngle, wander = Rigs.wander, PI = Math.PI;
    var dist = function (a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); };
    var flat = function (a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); };
    var smooth = function (k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
    var part = function (u, a, b) { return clamp((u - a) / (b - a), 0, 1); };
    var eyeOf = function (ctx) { var v = ctx.viewer ? ctx.viewer() : null; return v && v.eye ? v.eye : null; };
    var near = function (ctx, p, r) { var e = eyeOf(ctx); return !!e && dist(e, p) < r; };
    var nearest = function (ctx, p, range) {
      var list = ctx.players ? ctx.players() : [], best = null, bd = range;
      for (var i = 0; i < list.length; i++) {
        if (!list[i].pos) continue;
        var d = dist(list[i].pos, p);
        if (d < bd) { bd = d; best = list[i]; }
      }
      return best;
    };
    /* The flags that are off their pedestals: where, and whose. */
    var strays = function (ctx) {
      return (ctx.flagSpots ? ctx.flagSpots() : []).filter(function (f) { return f.state && f.state !== 'home' && f.pos; });
    };
    var say = function (ctx, name, at, vol) { if (ctx.sound) ctx.sound('br_glassorchard_' + name, at, vol); };
    /* The island's people are the shared mannequins, through RelayFolk in
       blackout_relay_rigs.js. */
    var folk = function () { return global.Mannequin && global.RelayFolk ? global.RelayFolk : null; };
    var person = function (pen, f, o, fine) { var F = folk(); return F ? F.person(pen, f, o, fine) : null; };
    var LIT = { m: 'neon' };
    var lit = function (a) { return { m: 'neon', a: a }; };
    var hot = function (k) { return k < 0.5 ? blend(WHITE_HOT, MOLTEN, k * 2) : blend(MOLTEN, EMBER, k * 2 - 1); };
    var RAINBOW = ['#ff3c48', '#ff8a2a', '#ffd83c', '#4cf07a', '#38c8ff', '#4a6cff', '#b45cff'];

    // ------------------------------------------------------- the orchard
    /* Grows the bed (see GROW) into the static world, once for every time the
       world is built; then minds the trees: the fruit on them swells, turns
       and drops with a ring; a tree a stolen flag goes by blushes in that
       flag's colour; and a capture sends a wave of the scorer's colour out
       from the furnace through every tree on the island. */
    var CROWN = [[15.4, 6.6], [14, 5.4], [13, 5], [11.5, 6.2], [12.5, 6.4]];     // how high a kind's middle is, how wide
    var HANG = [[10.2, 4.6, 4], [8.2, 3.8, 3], [8.0, 4.8, 3], null, [11.6, 1.4, 2]];  // where its fruit hangs, and how many
    Rigs.register('glassorchard_orchard', function (spec, ctx) {
      var sown = spec.sown || [], bed = grow(sown), planted = null;
      var me = { radius: 1e5, at: spec.p, wave: -100, team: 'red' };
      var trees = [];
      sown.forEach(function (q, i) {
        if (q[0] < 5) trees.push({ p: [q[1], q[2], q[3]], s: q[4], f: FAM[q[5]], k: q[0], id: i, lvl: 0, team: 'red', fell: -1,
                                   far: Math.hypot(q[1] - spec.p[0], q[3] - spec.p[2]) });
      });
      me.trees = trees;
      me.event = function (kind, msg) {
        if (kind === 'flag_capture') {
          me.wave = Rigs.clock(); me.team = (msg && msg.team) || 'red';
          var e = eyeOf(ctx);
          if (e) say(ctx, 'chord', [e[0], e[1] + 3, e[2]], 1);
        }
      };
      var cycle = function (tr, j, t) {
        var T = 15 + hash(tr.id * 3.1 + j) * 9, u = t / T + hash(tr.id * 1.7 + j * 5.3), n = Math.floor(u);
        return { n: n, u: (u - n) * T, T: T };
      };
      me.update = function (dt, t) {
        var gone = strays(ctx), e = eyeOf(ctx);
        for (var i = 0; i < trees.length; i++) {
          var tr = trees[i], want = 0;
          for (var g = 0; g < gone.length; g++) {
            var d = flat(gone[g].pos, tr.p);
            if (d < 42) { var w = 1 - (d / 42) * (d / 42); if (w > want) { want = w; tr.team = gone[g].team; } }
          }
          tr.lvl = approach(tr.lvl, want, want > tr.lvl ? 5 : 1.1, dt);
          // a fruit coming down near you rings on the ground
          if (e && HANG[tr.k] && flat(e, tr.p) < 42) {
            for (var j = 0; j < HANG[tr.k][2]; j++) {
              var c = cycle(tr, j, t), hit = c.T - 3.2 + 0.72;
              if (c.u > hit && c.u < hit + 0.3 && tr.fell !== c.n * 10 + j) { tr.fell = c.n * 10 + j; say(ctx, 'ting', tr.p, 0.55 + 0.4 * hash(tr.id + j)); }
            }
          }
        }
        if (e && (!me.rang || t - me.rang > 9)) {
          for (i = 0; i < trees.length; i++) if (flat(e, trees[i].p) < 30) { me.rang = t + hash(t) * 5; say(ctx, 'chime', trees[i].p, 0.6); break; }
        }
      };
      me.draw = function (pen, t) {
        var r = pen.r;
        if (r.staticParts !== planted) { r.appendStatic(bed); planted = r.staticParts; }
        var since = t - me.wave, on = since > 0 && since < 7;
        if (on && since < 3.4) {
          var R = since * 120;
          pen.part(frame([spec.p[0], 3.4, spec.p[2]], 0, 1), 'ring', [0, 0, 0], [2 * R, 0.5, 2 * R], TEAM_NEON[me.team], lit(0.5 * (1 - since / 3.4)));
        }
        for (var i = 0; i < trees.length; i++) {
          var tr = trees[i], away = pen.away(tr.p), lvl = tr.lvl, team = tr.team;
          if (on) {
            var q = since - tr.far / 120;
            if (q > 0) { var b = Math.min(1, q * 6) * Math.exp(-q * 0.8) * (0.8 + 0.2 * Math.sin(q * 16)); if (b > lvl) { lvl = b; team = me.team; } }
          }
          var s = tr.s, mid = CROWN[tr.k];
          if (lvl > 0.02 && away < 420) {
            var c = TEAM_NEON[team], f = frame([tr.p[0], tr.p[1] + mid[0] * s, tr.p[2]], 0, s);
            var w = mid[1] * 2 * (1.06 + 0.05 * Math.sin(t * 5 + tr.id));
            pen.part(f, 'sph', [0, 0, 0], [w, w * 0.92, w], c, lit(0.34 * lvl));
            pen.part(f, 'sph', [0, 0, 0], [w * 1.3, w * 1.2, w * 1.3], c, lit(0.13 * lvl));
            pen.part(f, 'cyl', [0, 0.24 / s - mid[0], 0], [w * 1.7, 0.05, w * 1.7], c, lit(0.26 * lvl));
            if (away < 150) {
              for (var k = 0; k < 6; k++) {
                var a = k * TAU / 6 + t * 0.9, up = ((t * 0.5 + k / 6 + tr.id * 0.13) % 1);
                pen.part(f, 'gem', [Math.cos(a) * mid[1] * 1.1, (up - 0.6) * 9, Math.sin(a) * mid[1] * 1.1], [0.5, 0.8, 0.5], '#ffffff', lit(0.9 * lvl * (1 - up)));
              }
            }
          }
          if (away > 130 || !HANG[tr.k]) continue;
          // the fruit
          var hang = HANG[tr.k];
          for (var j = 0; j < hang[2]; j++) {
            var cy = cycle(tr, j, t), an = hash(tr.id * 7.7 + j * 2.9 + cy.n * 1.3) * TAU, rad = hang[1] * s * (0.5 + 0.5 * hash(tr.id + j * 3.7 + cy.n));
            var gu = cy.u, ripe = part(gu, 0, cy.T * 0.7), size = (0.35 + 1.05 * smooth(ripe)) * s;
            var x = tr.p[0] + Math.cos(an) * rad, z = tr.p[2] + Math.sin(an) * rad, y0 = tr.p[1] + hang[0] * s, y = y0 - size * 0.7;
            var fall = gu - (cy.T - 3.2), al = 0.95, col = ripe < 0.5 ? blend(FAM[2].neon, FAM[1].neon, ripe * 2) : blend(FAM[1].neon, tr.f.neon, ripe * 2 - 1);
            if (tr.k === 2) col = '#e8f4ff';
            var sway = Math.sin(t * 1.4 + x * 0.05 + tr.id) * 0.16;
            if (fall > 0) {
              // down, two bounces, a roll, and out like a lamp
              var g0 = tr.p[1] + size * 0.5, h = y - g0, tf = Math.sqrt(Math.max(0.1, h) / 26);
              if (fall < tf) y -= 26 * fall * fall;
              else {
                var q2 = fall - tf, bn = q2 < 0.44 ? 1 : (q2 < 0.7 ? 2 : 3);
                y = g0 + (bn === 1 ? 2.2 * (1 - Math.pow(q2 / 0.22 - 1, 2)) : (bn === 2 ? 0.7 * (1 - Math.pow((q2 - 0.44) / 0.13 - 1, 2)) : 0));
                x += Math.cos(an) * Math.min(2.6, q2 * 1.8); z += Math.sin(an) * Math.min(2.6, q2 * 1.8);
                al = 0.95 * (1 - part(q2, 1.5, 2.4));
              }
              sway = 0;
            } else pen.part(frame([x + sway * 0.4, y0 - 0.05, z], 0, 1), 'box', [0, -0.12, 0], [0.12, 0.5, 0.12], byName.lime.deep);
            if (al < 0.03) continue;
            var ff = frame([x + sway, y, z], t * (fall > 0 ? 3 : 0.3) + j, 1);
            pen.part(ff, 'sph', [0, 0, 0], [size, size * 1.1, size], col, lit(al));
            if (away < 60) pen.part(ff, 'sph', [size * 0.2, size * 0.24, size * 0.26], [size * 0.3, size * 0.3, size * 0.3], '#ffffff', lit(al * 0.8));
          }
        }
      };
      return me;
    });

    // ------------------------------------------------------- the Mother Tree
    /* A hundred fruit on threads down through the broken roof, hung round the
       trunk like a chandelier.  While her flag is under her they glow and
       turn; when it is taken they go out one by one and shiver, all but a few
       that blink; when it comes home they light again from the top down. */
    Rigs.register('glassorchard_mother', function (spec, ctx) {
      var f = byName[spec.fam] || FAM[0], g = byName[spec.fam2] || FAM[1], team = spec.team, N = 96;
      var me = { radius: 120, at: spec.p, lit: 1, seen: 'home', turn: -100, wave: -100 };
      var home = function () {
        var list = ctx.flagSpots ? ctx.flagSpots() : [];
        for (var i = 0; i < list.length; i++) if (list[i].team === team) return !list[i].state || list[i].state === 'home';
        return true;
      };
      me.event = function (kind) { if (kind === 'flag_capture') me.wave = Rigs.clock(); };
      me.update = function (dt, t) {
        var h = home();
        if (h !== me.was) { if (me.was !== undefined) { me.turn = t; say(ctx, h ? 'harp' : 'chime', spec.p, 1); } me.was = h; }
        me.lit = approach(me.lit, h ? 1 : 0, h ? 1.2 : 0.8, dt);
      };
      me.draw = function (pen, t) {
        var away = pen.away(spec.p), fine = away < 120, step = fine ? 1 : 3, x = spec.p[0], y = spec.p[1], z = spec.p[2];
        for (var i = 0; i < N; i += step) {
          var a = i * 2.399, u = (i + 0.5) / N, rad = 4.8 + 12.4 * Math.sqrt(u), top = y + 40 - 7 * u;
          var len = 5 + 15 * hash(i * 3.7), shiver = (1 - me.lit) * Math.sin(t * 23 + i) * 0.12;
          var px = x + Math.cos(a + t * 0.03) * rad + shiver, pz = z + Math.sin(a + t * 0.03) * rad + Math.sin(t * 0.9 + i) * 0.14;
          if (fine) pen.part(frame([px, top - len / 2, pz], 0, 1), 'box', [0, 0, 0], [0.07, len, 0.07], f.light, lit(0.5));
          var on = clamp(me.lit * 1.6 - hash(i * 1.9) * 0.6, 0, 1);
          if (!me.was && i % 7 === 0) on = (Math.sin(t * 6 + i) > 0.2) ? 1 : 0.1;
          if (t - me.wave < 5) on = 0.5 + 0.5 * Math.sin((t - me.wave) * 9 - top * 0.4);
          var s = 0.9 + 0.9 * hash(i * 5.1), kind = i % 3, c = i % 5 === 0 ? g : f;
          pen.part(frame([px, top - len - s * 0.5, pz], t * 0.5 + i, 1), ['sph', 'teardrop', 'gem'][kind], [0, 0, 0], [s, s * (kind ? 1.5 : 1.05), s],
                   on > 0.5 ? c.neon : blend(c.deep, c.neon, on * 2), lit(0.55 + 0.4 * on));
        }
        // the light in her trunk climbs, slowly, like something being drunk
        for (var k = 0; k < 5; k++) {
          var v = ((t * 0.09 + k / 5) % 1);
          pen.part(frame([x, y + 21 + v * 27, z], 0, 1), 'cyl', [0, 0, 0], [7.8 - v * 2, 1.4, 7.8 - v * 2], f.core, lit(0.4 * me.lit * Math.sin(v * PI)));
        }
      };
      return me;
    });

    /* The glass apple in the pickers' nest, and who lives in it. */
    Rigs.register('glassorchard_worm', function (spec, ctx) {
      var me = { radius: 30, at: spec.p, yaw: 0, out: 0.4 };
      me.update = function (dt, t) {
        var e = eyeOf(ctx), close = e && dist(e, spec.p) < 9;
        if (e) me.yaw = approachAngle(me.yaw, Math.atan2(e[0] - spec.p[0], e[2] - spec.p[2]), 4, dt);
        me.out = approach(me.out, close ? 1 : 0.35 + 0.35 * Math.sin(t * 0.6), 3, dt);
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 90) return;
        var f = frame(spec.p, 0, 1);
        pen.part(f, 'box', [0, 0.35, 0], [2.6, 0.7, 2.6], '#b0304a');
        pen.part(f, 'box', [0, 0.72, 0], [2.2, 0.14, 2.2], '#ffd84a');
        pen.part(f, 'sph', [0, 2.0, 0], [2.7, 2.5, 2.7], byName.lime.main, lit(0.55));
        pen.part(f, 'sph', [0, 2.0, 0], [2.9, 2.7, 2.9], '#ffffff', { m: 'glass', a: 0.14 });
        pen.part(f, 'box', [0, 3.5, 0], [0.18, 0.9, 0.18], '#7a5236', { rz: 0.2 });
        pen.part(f, 'leaf', [0.6, 3.8, 0], [0.7, 1.4, 0.1], byName.emerald.neon, { m: 'neon', rz: -1.1 });
        // the worm: six beads, the last of them a face
        var w = child(f, [0, 2.3, 0], 0, me.yaw, 0), n = 6;
        for (var k = 0; k < n; k++) {
          var u = k / (n - 1) * me.out, bend = Math.sin(t * 2.2 + k * 0.7) * 0.12;
          pen.part(w, 'box', [bend, Math.sin(u * 2.2) * 1.0, 0.7 + u * 2.0], [0.62, 0.62, 0.62], k % 2 ? '#ff9ac8' : '#ffc0dc', { m: 'neon', a: 0.9, rx: -u });
          if (k === n - 1) {
            for (var sd = -1; sd <= 1; sd += 2) {
              pen.part(w, 'box', [bend + sd * 0.18, Math.sin(u * 2.2) + 0.16, 1.02 + u * 2.0], [0.2, 0.24, 0.1], '#ffffff', LIT);
              pen.part(w, 'box', [bend + sd * 0.18, Math.sin(u * 2.2) + 0.15, 1.08 + u * 2.0], [0.1, 0.13, 0.1], '#1a1420');
            }
          }
        }
      };
      return me;
    });

    // ------------------------------------------------- the furnace's own work
    /* The crucible: the melt seething in the great pot, a gather of it winding
       round the giant's iron, sparks going up the cone and out at the top. */
    Rigs.register('glassorchard_crucible', function (spec, ctx) {
      var me = { radius: 130, at: spec.p, heard: -10 };
      me.update = function (dt, t) { if (t - me.heard > 6 && near(ctx, spec.p, 38)) { me.heard = t; say(ctx, 'roar', spec.p, 0.8); } };
      me.draw = function (pen, t) {
        var f = frame(spec.p, 0, 1), i, a, u;
        for (i = 0; i < 9; i++) {
          u = (t * 0.45 + hash(i * 3.3)) % 1; a = hash(i * 5.7 + Math.floor(t * 0.45 + hash(i * 3.3))) * TAU;
          var r = 1.6 + 5.4 * hash(i * 2.1), b = Math.sin(u * PI);
          pen.part(f, 'sph', [Math.cos(a) * r, 0.1, Math.sin(a) * r], [2.6 * b, 1.6 * b, 2.6 * b], hot(0.3 + 0.5 * hash(i)), lit(0.9));
        }
        // the gather: a rope of light winding on to the iron
        var g = child(f, [0, 4.4, 0], 0, t * 0.8, 0);
        pen.part(g, 'sph', [0, 0, 0], [5.6 + 0.3 * Math.sin(t * 2), 4.4, 5.6 + 0.3 * Math.cos(t * 2)], MOLTEN, lit(0.92));
        pen.part(g, 'sph', [0, -0.2, 0], [6.8, 5.4, 6.8], EMBER, lit(0.26));
        for (i = 0; i < 6; i++) {
          a = i * TAU / 6;
          pen.part(g, 'box', [Math.cos(a) * 2.5, Math.sin(a * 2) * 0.7, Math.sin(a) * 2.5], [0.5, 2.8, 0.9], WHITE_HOT, { m: 'neon', ry: -a, rz: 0.7 });
        }
        pen.part(f, 'cone', [0, 1.4, 0], [2.6, 2.8, 2.6], MOLTEN, LIT);
        for (i = 0; i < 8; i++) {
          u = (t * 0.7 + i / 8) % 1; a = i * TAU / 8 + t * 0.2;
          pen.part(f, 'flame', [Math.cos(a) * 7.6, 0.6 + u * 1.6, Math.sin(a) * 7.6], [1.6 * (1 - u * 0.6), 3.4 * (1 - u * 0.4), 0.5], i % 2 ? '#ff7a2a' : '#ffd84a',
                   { m: 'neon', a: 0.8 * (1 - u), ry: -a + PI / 2 });
        }
        for (i = 0; i < 26; i++) {
          u = (t * (0.1 + 0.05 * hash(i)) + hash(i * 7.1)) % 1; a = i * 2.4 + t * 0.5 + u * 4;
          var rr = (1 - u) * (6 + 6 * hash(i * 1.3)) + 2;
          pen.part(f, 'box', [Math.cos(a) * rr, 2 + u * 108, Math.sin(a) * rr], [0.34, 0.34, 0.34], i % 3 ? '#ffb03a' : '#ff6a2a', { m: 'neon', a: 1 - u * u, ry: a, rx: a });
        }
        var glow = 0.12 + 0.04 * Math.sin(t * 2.3) + 0.02 * Math.sin(t * 7.1);
        pen.part(f, 'sph', [0, 3, 0], [26, 16, 26], EMBER, lit(glow));
      };
      return me;
    });

    /* The Giant's Breath: the furnace blows a bubble the size of a house from
       its own chimney; it swells for twenty seconds, lets go, and drifts off
       over somebody's half of the island until it bursts.  One in three has
       somebody in it.  A capture bursts it in the scorer's colour. */
    Rigs.register('glassorchard_giant', function (spec, ctx) {
      var T = 56, me = { radius: 1e5, at: spec.p, burst: -100, team: 'red', n: -1, popped: -1 };
      var where = function (u, n) {
        // the wind: over red's half, over blue's, out to the lagoon
        var way = [[-1, 0.12], [1, 0.12], [0.25, -1]][n % 3], k = smooth(part(u, 24, 54)), d = 230 * k * (0.6 + 0.4 * k);
        return [spec.p[0] + way[0] * d + Math.sin(u * 0.5) * 6 * k, spec.p[1] + 15.5 + 46 * k + Math.sin(u * 0.9) * 2 * k, spec.p[2] + way[1] * d];
      };
      me.event = function (kind, msg) { if (kind === 'flag_capture') { me.burst = Rigs.clock(); me.team = (msg && msg.team) || 'red'; } };
      me.update = function (dt, t) {
        var n = Math.floor(t / T), u = t - n * T;
        if (u > 54 && me.popped !== n) { me.popped = n; say(ctx, 'pop', where(54, n), 1.4); }
        if (n !== me.n && u < 2) { me.n = n; if (near(ctx, spec.p, 240)) say(ctx, 'breath', spec.p, 1.6); }
      };
      var shell = function (pen, p, r, t, hotness, tint, al) {
        var w = 1 + 0.035 * Math.sin(t * 2.1), h = 1 - 0.035 * Math.sin(t * 2.1), f = frame(p, t * 0.12, 1);
        var c = hotness > 0.02 ? blend('#cfeaff', MOLTEN, hotness) : '#cfeaff';
        pen.part(f, 'sph', [0, 0, 0], [2 * r * w, 2 * r * h, 2 * r * w], c, { m: hotness > 0.4 ? 'neon' : 'glass', a: al * (0.2 + 0.4 * hotness) });
        // the colours that run about on the skin of a bubble
        for (var i = 0; i < 7; i++) {
          var a = i * TAU / 7 + t * 0.3, e = Math.sin(t * 0.4 + i * 1.3) * 0.7;
          pen.part(f, 'sph', [Math.cos(a) * Math.cos(e) * r * 0.62, Math.sin(e) * r * 0.62, Math.sin(a) * Math.cos(e) * r * 0.62], [r * 0.8, r * 0.7, r * 0.8],
                   tint || RAINBOW[i], lit(al * (0.12 + (tint ? 0.12 : 0)) * (1 - hotness * 0.7)));
        }
        pen.part(f, 'sph', [-r * 0.36, r * 0.46, -r * 0.6], [r * 0.34, r * 0.24, r * 0.2], '#ffffff', lit(al * 0.75));
        pen.part(f, 'sph', [r * 0.4, -r * 0.4, r * 0.62], [r * 0.2, r * 0.14, r * 0.12], '#ffffff', lit(al * 0.4));
      };
      var dust = function (pen, p, r, k, tint) {
        for (var i = 0; i < 34; i++) {
          var a = i * 2.399, v = 1 - 2 * (i + 0.5) / 34, q = Math.sqrt(1 - v * v), d = r * (1 + k * 1.6);
          pen.part(frame([p[0] + Math.cos(a) * q * d, p[1] + v * d - k * k * 26, p[2] + Math.sin(a) * q * d], a + k * 5, 1), 'box', [0, 0, 0],
                   [1.5 * (1 - k * 0.6), 0.2, 1.1 * (1 - k * 0.6)], tint || RAINBOW[i % 7], { m: 'neon', a: 1 - k, rx: a * 3 + k * 6 });
        }
      };
      me.draw = function (pen, t) {
        var n = Math.floor(t / T), u = t - n * T, since = t - me.burst;
        if (since > 0 && since < 2.2) { dust(pen, u < 54 ? where(u, n) : [spec.p[0], spec.p[1] + 16, spec.p[2]], 16, since / 2.2, TEAM_NEON[me.team]); if (u > 20) return; }
        if (u < 24) {
          var k = smooth(u / 23), r = 2.6 + 13.4 * k;
          shell(pen, [spec.p[0], spec.p[1] + r * 0.98, spec.p[2]], r, t, 1 - part(u, 3, 20), '', 1);
          pen.part(frame([spec.p[0], spec.p[1] + 1, spec.p[2]], 0, 1), 'cone', [0, 0, 0], [6 + 2 * k, 5, 6 + 2 * k], MOLTEN, lit(0.8 * (1 - part(u, 18, 24)) + 0.1));
        } else if (u < 54) {
          var p = where(u, n);
          shell(pen, p, 16, t, 0, '', 1);
          if (n % 3 === 1) {
            // somebody leaned too close to the pipe
            var F = folk(), M = global.Mannequin;
            if (F) {
              var o = M.merge(M.idle(t, 3), M.wave(t, 1), { hat: 'cap', hatColour: '#c4281c', kit: [{ k: 'apron', c: '#8a5a3a' }], t: t, ll: Math.sin(t * 2) * 0.4, rl: -Math.sin(t * 2) * 0.4 });
              person(pen, child(frame([p[0], p[1] - 5.5, p[2]], t * 0.3, 2.2), [0, 0, 0], Math.sin(t * 0.8) * 0.3, 0, Math.sin(t * 0.6) * 0.35), o);
            }
          } else if (n % 3 === 0) {
            // or a tree, already
            var tf = frame([p[0], p[1] - 9, p[2]], t * 0.2, 1), fam = FAM[(n * 5) % 8];
            pen.part(tf, 'box', [0, 3.4, 0], [1.1, 7, 1.1], fam.core, LIT);
            [[0, 9.6, 0, 6.4], [3, 7.6, 1, 4], [-3, 7.8, -1, 4.2], [0.6, 7.4, -3, 3.8], [-0.6, 7.6, 3, 3.8]].forEach(function (q, i) {
              pen.part(tf, 'sph', [q[0], q[1], q[2]], [q[3], q[3], q[3]], i % 2 ? fam.neon : fam.main, lit(0.6));
            });
          }
        } else dust(pen, where(54, n), 16, (u - 54) / 2, '');
      };
      return me;
    });

    /* A glassblower at work.  ``act``: 'blow' (stood, a pipe at the lips, a
       bubble swelling on the end of it), 'turn' (sat at the bench, rolling
       the iron along its arms), 'gather' (at the pot, winding melt on to an
       iron and carrying it off). */
    Rigs.register('glassorchard_blower', function (spec, ctx) {
      var fam = byName[spec.fam] || FAM[1], act = spec.act || 'blow', seed = spec.seed || 0;
      var me = { radius: 40, at: spec.p, blew: -1 };
      var IRONB = { m: 'metal' };
      me.update = function (dt, t) {
        if (act !== 'blow') return;
        var n = Math.floor((t + seed * 3) / 11);
        if (n !== me.blew && near(ctx, spec.p, 24)) { me.blew = n; say(ctx, 'breath', spec.p, 0.6); }
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 170) return;
        var F = folk(), M = global.Mannequin, f = frame(spec.p, spec.yaw, 1);
        if (!F) return;
        var kit = [{ k: 'apron', c: ['#8a5a3a', '#4a5a7a', '#7a3a4a'][Math.floor(seed) % 3] }], hat = ['cap', 'beanie', 'headscarf', 'straw'][Math.floor(seed) % 4];
        var o, u, r, c, a, b;
        if (act === 'blow') {
          u = ((t + seed * 3) % 11) / 11;
          r = 0.35 + 1.35 * smooth(part(u, 0.08, 0.72)); c = u < 0.5 ? hot(1 - u) : blend(EMBER, fam.neon, part(u, 0.5, 0.8));
          var puff = Math.max(0, Math.sin(u * 26)) * (u < 0.72 ? 1 : 0), dip = Math.sin(t * 1.1) * 0.12;
          a = [0, 4.5, 0.85]; b = [0, 1.9 + dip, 6.4];
          o = M.merge(M.idle(t, seed), { lean: 0.1 + puff * 0.05, nod: 0.12, t: t, kit: kit, hat: hat, hatColour: fam.main });
          o.aimR = F.trunk([-0.12, 3.9, 1.9], o); o.aimL = F.trunk([0.14, 3.3, 3.0], o);
          person(pen, f, o);
          pen.rod(point(f, a), point(f, b), 0.17, IRON_LIGHT, IRONB);
          if (u < 0.93) {
            var bp = point(f, [0, 1.9 + dip - r * 0.32, 6.4 + r * 0.9]), g = frame(bp, t * 1.6, 1);
            pen.part(g, 'sph', [0, 0, 0], [2 * r, 2 * r * (1.05 + 0.05 * puff), 2 * r], c, lit(0.62));
            pen.part(g, 'sph', [r * 0.3, r * 0.4, -r * 0.4], [r * 0.4, r * 0.4, r * 0.4], '#ffffff', lit(0.7));
          }
        } else if (act === 'turn') {
          u = ((t + seed * 5) % 9) / 9; c = blend(MOLTEN, fam.neon, smooth(u));
          var roll = Math.sin(t * 2.6) * 0.45;
          o = M.merge({ sit: 'chair', seat: 1.75 }, { lean: 0.22, nod: 0.3, t: t, kit: kit, hat: hat, hatColour: fam.main, turn: -0.35 });
          o.aimR = F.trunk([-0.7, 2.55, 1.5 + roll], o); o.aimL = F.trunk([1.0, 2.55, 1.6 + roll * 0.7], o);
          person(pen, f, o);
          var z = 1.7 + roll;
          pen.rod(point(f, [1.6, 2.35, z]), point(f, [-4.6, 2.3, z]), 0.17, IRON_LIGHT, IRONB);
          var gb = child(f, [-5.2, 2.3, z], t * 5, 0, 0);
          pen.part(gb, 'sph', [0, 0, 0], [2.0, 1.5 + 0.12 * Math.sin(t * 5), 1.5], c, lit(0.85));
          pen.part(gb, 'box', [0.2, 0.62, 0], [0.9, 0.2, 0.4], WHITE_HOT, lit(0.9 * (1 - u)));
        } else {
          // to the pot, a turn or two on the melt, off with it and back
          u = ((t + seed * 4) % 14) / 14;
          var back = u < 0.3 ? 0 : (u < 0.42 ? smooth(part(u, 0.3, 0.42)) : (u < 0.62 ? 1 : 1 - smooth(part(u, 0.62, 0.74)))), wk = (u > 0.3 && u < 0.42) || (u > 0.62 && u < 0.74);
          var q = child(f, [0, 0, -back * 5.2], 0, u > 0.3 && u < 0.74 ? PI * smooth(part(u, 0.3, 0.36)) * (1 - smooth(part(u, 0.6, 0.66))) : 0, 0);
          o = M.merge(wk ? M.walk(t * 7, 0.5) : M.idle(t, seed), { lean: back < 0.1 ? 0.16 : 0.04, t: t, kit: kit, hat: hat, hatColour: fam.main });
          var tip = back < 0.1 ? [0, 9.4 - 4.2, 5.0] : [0.2, 3.4, 5.2];
          a = [-0.3, 4.2, 0.6]; b = tip;
          o.aimR = F.trunk([-0.24, 4.3, 1.2], o); o.aimL = F.trunk([0.16, 4.4, 2.2], o);
          person(pen, q, o);
          pen.rod(point(q, a), point(q, b), 0.17, IRON_LIGHT, IRONB);
          if (u > 0.12 && u < 0.72) pen.part(child(q, b, t * 4, 0, 0), 'sph', [0, 0, 0], [1.3, 1.3, 1.6], hot(part(u, 0.3, 0.7)), LIT);
        }
      };
      return me;
    });

    /* The casting: a ladle runs out along its rail over the table, tips, and
       what it pours spreads, cools through orange to the hall's own colour,
       and is lifted away. */
    Rigs.register('glassorchard_pour', function (spec, ctx) {
      var fam = byName[spec.fam] || FAM[0], sx = spec.sx || 1, me = { radius: 60, at: spec.p, n: -1 };
      me.update = function (dt, t) {
        var n = Math.floor(t / 18);
        if (n !== me.n && t - n * 18 > 5) { me.n = n; if (near(ctx, spec.p, 34)) say(ctx, 'hiss', spec.p, 0.8); }
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 170) return;
        var u = t % 18, f = frame(spec.p, 0, 1), go = u < 3 ? smooth(u / 3) : (u < 8.5 ? 1 : 1 - smooth(part(u, 8.5, 11)));
        var x = -sx * 8 * (1 - go), tip = smooth(part(u, 3.4, 4.6)) * (1 - smooth(part(u, 7.2, 8.4)));
        // the rail it hangs from, the trolley, the chain
        pen.part(f, 'box', [-sx * 3, 11.2, 0], [22, 0.5, 0.8], IRON, { m: 'metal' });
        pen.part(f, 'box', [x, 10.7, 0], [2.2, 0.7, 1.6], IRON_LIGHT, { m: 'metal' });
        pen.rod([spec.p[0] + x, spec.p[1] + 10.6, spec.p[2]], [spec.p[0] + x, spec.p[1] + 6.6, spec.p[2]], 0.22, IRON, { m: 'metal' });
        var l = child(f, [x, 5.6, 0], 0, 0, -sx * tip * 1.1);
        pen.part(l, 'cyl', [0, 0, 0], [2.8, 2.6, 2.8], IRON, { m: 'metal' });
        pen.part(l, 'cyl', [0, 1.32, 0], [2.3, 0.1, 2.3], u < 7.6 ? WHITE_HOT : EMBER, LIT);
        pen.part(l, 'cyl', [0, -0.9, 0], [3.0, 0.3, 3.0], EMBER, lit(0.8));
        if (tip > 0.6) {
          var sway = Math.sin(t * 9) * 0.12;
          pen.rod([spec.p[0] + x + sx * 2.0, spec.p[1] + 5.7, spec.p[2]], [spec.p[0] + sx * 1.8 + sway, spec.p[1] + 0.1, spec.p[2] + sway], 0.7, WHITE_HOT, LIT);
          for (var i = 0; i < 7; i++) {
            var q = (t * 1.9 + i / 7) % 1, a = i * 2.4;
            pen.part(f, 'box', [sx * 1.8 + Math.cos(a) * q * 2.6, 0.2 + Math.sin(q * PI) * 1.6, Math.sin(a) * q * 2.6], [0.24, 0.24, 0.24], '#ffd84a', lit(1 - q));
          }
        }
        var spread = smooth(part(u, 4.4, 8.4)), lift = smooth(part(u, 14.5, 17.4)), cool = part(u, 8, 13.6);
        if (spread > 0.02) {
          var w = 5.2 * spread;
          pen.part(f, 'rbox', [sx * 0.6 * (1 - spread), 0.22 + lift * 9.5, 0], [w, 0.34, w * 0.72], blend(blend(WHITE_HOT, EMBER, cool), fam.neon, part(cool, 0.5, 1)), lit(0.95 - 0.2 * cool));
          if (lift > 0) for (var s = -1; s <= 1; s += 2) pen.rod([spec.p[0] + s * 2, spec.p[1] + 0.4 + lift * 9.5, spec.p[2]], [spec.p[0] + s * 2, spec.p[1] + 11, spec.p[2]], 0.12, IRON);
        }
      };
      return me;
    });

    /* The lehr's belt: the day's glass going down it, orange at the furnace's
       end, its own colour by the time it is halfway. */
    Rigs.register('glassorchard_lehr', function (spec) {
      var len = spec.len, side = spec.side === 'blue' ? [3, 4, 5, 7] : [0, 1, 2, 7], me = { radius: len / 2 + 20, at: [spec.p[0], spec.p[1], spec.p[2] - len / 2] };
      var KIND = ['teardrop', 'cyl', 'gem', 'cone', 'sph', 'hexprism'];
      me.draw = function (pen, t) {
        var n = Math.floor(len / 5.2), run = t * 1.5, i;
        for (i = 0; i < n; i++) {
          var at = (run + i * 5.2) % (n * 5.2), id = Math.floor((run + i * 5.2) / (n * 5.2)) * 31 + i, p = [spec.p[0], spec.p[1], spec.p[2] - at];
          if (pen.away(p) > 130) continue;
          var u = at / len, fam = FAM[side[id % 4]], c = u < 0.16 ? hot(u * 4) : blend(EMBER, fam.neon, smooth(part(u, 0.16, 0.5)));
          var s = 1.3 + 0.7 * hash(id * 3.1), k = KIND[id % 6], f = frame(p, id, 1);
          pen.part(f, k, [0, s * 0.62 + 0.02, 0], [s, s * 1.24, s], c, lit(u < 0.2 ? 1 : 0.85));
          pen.part(f, 'box', [0, 0.05, 0], [2.2, 0.1, 2.2], IRON);
        }
        for (i = 0; i < 18; i++) {
          var rp = [spec.p[0], spec.p[1] - 0.1, spec.p[2] - (i + 0.5) * len / 18];
          if (pen.away(rp) > 60) continue;
          pen.part(frame(rp, 0, 1), 'cyl', [0, 0, 0], [0.5, 3.9, 0.5], IRON_LIGHT, { rz: PI / 2, m: 'metal' });
        }
      };
      return me;
    });

    /* The drip under the furnace: once in a while a drop of melt comes through
       the cellar's roof, stretches, lets go and sizzles on the heap that all
       the others have made. */
    Rigs.register('glassorchard_drip', function (spec, ctx) {
      var H = spec.h || 8, me = { radius: 40, at: spec.p, n: -1 };
      me.update = function (dt, t) {
        var n = Math.floor(t / 5), u = t - n * 5;
        if (n !== me.n && u > 3.4) { me.n = n; if (near(ctx, spec.p, 40)) say(ctx, 'hiss', spec.p, 0.55); }
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 120) return;
        var u = t % 5, f = frame(spec.p, 0, 1), k = smooth(u / 2.8), y = H, fell = u - 2.9;
        if (fell < 0) {
          pen.part(f, 'teardrop', [0, y - 0.4 - k * 1.2, 0], [0.8 + 0.5 * k, 1.6 + 2.2 * k, 0.8 + 0.5 * k], hot(0.3), LIT);
        } else if (fell < 0.55) {
          pen.part(f, 'teardrop', [0, y - 2 - (y - 2.4) * Math.pow(fell / 0.55, 2), 0], [1.1, 2.2, 1.1], WHITE_HOT, LIT);
        } else {
          var q = part(fell, 0.55, 1.6);
          pen.part(f, 'sph', [0, 0.1, 0], [1 + 3.4 * q, 0.9 * (1 - q) + 0.1, 1 + 3.4 * q], hot(q), lit(1 - q));
          for (var i = 0; i < 9; i++) pen.part(f, 'box', [Math.cos(i * 0.7) * q * 5, Math.sin(q * PI) * (1.6 + (i % 3)), Math.sin(i * 0.7) * q * 5], [0.26, 0.26, 0.26], '#ffd84a', lit(1 - q));
        }
        var g = 0.16 + 0.05 * Math.sin(t * 2);
        pen.part(f, 'sph', [0, 1.5, 0], [12, 9, 12], EMBER, lit(g));
      };
      return me;
    });

    /* The lava in its channel: black plates of crust riding down it, brighter
       between them; now and then some comes over the side. */
    Rigs.register('glassorchard_lava', function (spec, ctx) {
      var z0 = spec.p[2], z1 = spec.z1, L = z1 - z0, W = spec.w || 7, me = { radius: L, at: [spec.p[0], spec.p[1], (z0 + z1) / 2], n: -1 };
      me.update = function (dt, t) {
        var n = Math.floor(t / 4);
        if (n !== me.n) { me.n = n; var p = [spec.p[0], 4, z0 + L * hash(n * 3.7)]; if (near(ctx, p, 36)) say(ctx, 'hiss', p, 0.4); }
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < 30; i++) {
          var z = z1 - ((t * 3.2 + i * L / 30) % L), h = hash(i * 3.1), p = [spec.p[0] + (h - 0.5) * W * 0.6, spec.p[1], z];
          if (pen.away(p) > 330) continue;
          var f = frame(p, h * 3 + Math.sin(t * 0.3 + i) * 0.2, 1), w = 1.6 + 1.8 * hash(i * 5.3);
          pen.part(f, 'box', [0, 0.02, 0], [w, 0.16, w * 0.8], i % 3 ? '#8a2a1a' : '#5a2028');
          pen.part(f, 'box', [0, -0.02, 0], [w + 0.5, 0.12, w * 0.8 + 0.5], '#ff6a1a', LIT);
        }
        for (i = 0; i < 9; i++) {
          var hz = z1 - ((t * 7 + i * L / 9) % L);
          pen.part(frame([spec.p[0], spec.p[1] - 0.02, hz], 0, 1), 'box', [Math.sin(t + i) * 1.4, 0, 0], [0.7, 0.1, 5], WHITE_HOT, lit(0.8));
        }
        // a drip over the side
        var n = Math.floor(t / 4), u = t - n * 4, side = hash(n * 1.9) < 0.5 ? -1 : 1, dz = z0 + 6 + (L - 14) * hash(n * 3.7);
        if (u < 1.3) {
          var y = spec.p[1] - 1.2 - 24 * u * u;
          pen.part(frame([spec.p[0] + side * 7.3, y, dz], 0, 1), 'teardrop', [0, 0, 0], [0.8, 1.5, 0.8], MOLTEN, LIT);
        }
        // the fall at the spring, always a little different
        for (i = 0; i < 5; i++) {
          var fy = 52 - ((t * 16 + i * 4.8) % 23);
          pen.part(frame([spec.p[0] + (i - 2) * 1.3, fy, z1 - 2.7], 0, 1), 'box', [0, 0, 0], [1.1, 4.6, 0.3], i % 2 ? WHITE_HOT : '#ff7a2a', lit(0.85));
        }
      };
      return me;
    });

    /* The mountain: a lid of smoke lit from under, a stone thrown up now and
       then; and it answers a capture. */
    Rigs.register('glassorchard_volcano', function (spec, ctx) {
      var me = { radius: 1e5, at: spec.p, blew: -100, team: 'red' };
      me.event = function (kind, msg) {
        if (kind !== 'flag_capture') return;
        me.blew = Rigs.clock() + 2.6; me.team = (msg && msg.team) || 'red';
        var e = eyeOf(ctx);
        if (e) say(ctx, 'rumble', [e[0], e[1] + 6, e[2]], 0.9);
      };
      me.draw = function (pen, t) {
        var i, u, x = spec.p[0], y = spec.p[1], z = spec.p[2], big = t - me.blew, mad = big > 0 && big < 7;
        for (i = 0; i < 9; i++) {
          u = (t * 0.018 + i / 9) % 1;
          var s = 46 + 150 * u, a = i * 2.4;
          pen.part(frame([x + Math.cos(a) * 16 + u * 150, y + 6 + u * 190, z + Math.sin(a) * 12 + u * 40], i, 1), 'sph', [0, 0, 0], [s, s * 0.62, s * 0.9],
                   blend('#ff8a4a', '#6a4a86', Math.min(1, u * 3.2)), lit(0.34 * (1 - u) * Math.min(1, u * 12)));
        }
        var n = mad ? 26 : 5, every = mad ? 2.2 : 5;
        for (i = 0; i < n; i++) {
          u = (t / every + i / n) % 1;
          var q = hash(i * 3.3 + Math.floor(t / every + i / n) * 1.7), dir = q * TAU, r = (mad ? 150 : 70) * u * (0.4 + 0.6 * hash(i * 7.1));
          var h = (mad ? 130 : 60) * (4 * u * (1 - u)) - 40 * u;
          pen.part(frame([x + Math.cos(dir) * r, y + h, z - Math.abs(Math.sin(dir)) * r * 0.8], u * 9, 1), 'box', [0, 0, 0], [5, 5, 5], mad && i % 2 ? TEAM_NEON[me.team] : (i % 2 ? '#ff6a2a' : MOLTEN), lit(1 - u * 0.6));
        }
        pen.part(frame([x, y + 6, z], 0, 1), 'sph', [0, 0, 0], [96, 30 + 6 * Math.sin(t * 1.3), 74], mad ? TEAM_NEON[me.team] : EMBER, lit(0.3 + (mad ? 0.2 : 0)));
      };
      return me;
    });

    // ------------------------------------------------------- light and air
    /* The Prism Light: one white ray in, seven out, sweeping the island. */
    Rigs.register('glassorchard_prism', function (spec, ctx) {
      var me = { radius: 1e5, at: spec.p, hit: -10 }, R = spec.r || 240;
      me.update = function (dt, t) {
        var e = eyeOf(ctx);
        if (!e || t - me.hit < 12) return;
        var a = Math.atan2(e[0] - spec.p[0], e[2] - spec.p[2]), d = Math.atan2(Math.sin(a - t * 0.26), Math.cos(a - t * 0.26));
        if (Math.abs(d) < 0.03 && flat(e, spec.p) < 120) { me.hit = t; say(ctx, 'chime', e, 0.5); }
      };
      me.draw = function (pen, t) {
        var f = frame(spec.p, t * 0.26, 1), i;
        pen.part(f, 'tri', [0, 0, 0], [5.6, 5.6, 9.6], '#f4fbff', { m: 'neon', a: 0.72, ry: PI / 2 });
        pen.part(f, 'tri', [0, 0, 0], [6.2, 6.2, 9.9], '#ffffff', { m: 'glass', a: 0.2, ry: PI / 2 });
        for (i = 0; i < 7; i++) {
          var a = t * 0.26 + (i - 3) * 0.042, end = [spec.p[0] + Math.sin(a) * R, spec.p[1] - 34, spec.p[2] + Math.cos(a) * R];
          pen.rod([spec.p[0] + Math.sin(a) * 2, spec.p[1], spec.p[2] + Math.cos(a) * 2], end, 5.6, RAINBOW[i], lit(0.17), 'box');
          // and where it lands on the way: a splash of the colour underfoot
          for (var k = 1; k < 4; k++) {
            var d = R * (0.22 + 0.2 * k);
            pen.part(frame([spec.p[0] + Math.sin(a) * d, spec.p[1] - 34 * d / R, spec.p[2] + Math.cos(a) * d], a, 1), 'sph', [0, 0, 0], [6, 3, 14], RAINBOW[i], lit(0.09));
          }
        }
        // the ray it splits comes in from the sun
        pen.rod([spec.p[0] + 40, spec.p[1] + 90, spec.p[2] - 260], spec.p, 1.3, '#fff6e0', lit(0.5), 'box');
        pen.part(frame(spec.p, 0, 1), 'sph', [0, 0, 0], [15, 13, 15], '#fff0ff', lit(0.16 + 0.05 * Math.sin(t * 3)));
      };
      return me;
    });

    /* The sun's road on the lagoon, in broken pieces. */
    Rigs.register('glassorchard_sunroad', function (spec) {
      var me = { radius: 1e5, at: spec.p };
      me.draw = function (pen, t) {
        for (var i = 0; i < 44; i++) {
          var u = i / 44, z = spec.p[2] - 24 - 520 * u * u - 40 * u, x = spec.p[0] - (z - spec.p[2]) * 0.143 + Math.sin(i * 2.7) * (4 + 34 * u), s = Math.sin(t * (1.1 + hash(i)) + i * 1.9);
          pen.part(frame([x, spec.p[1] + 0.3, z], 0, 1), 'box', [0, 0, 0], [(8 + 46 * u) * (0.6 + 0.4 * s), 0.1, 1.4 + 5 * u], i % 3 ? '#ffd89a' : '#ffb0a0', lit(0.42 + 0.34 * s));
        }
      };
      return me;
    });

    /* Light coming down through a pool, webbing and drifting on a floor. */
    Rigs.register('glassorchard_caustics', function (spec) {
      var W = spec.w, D = spec.d, me = { radius: Math.max(W, D), at: spec.p };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 110) return;
        for (var i = 0; i < 14; i++) {
          var x = Math.sin(t * 0.23 + i * 2.1) * W * 0.44, z = Math.cos(t * 0.19 + i * 1.3) * D * 0.44, s = 5 + 3 * Math.sin(t * 0.8 + i);
          pen.part(frame([spec.p[0] + x, spec.p[1] + 0.12 + i * 0.012, spec.p[2] + z], i + t * 0.1, 1), 'ring', [0, 0, 0], [s * 1.6, 0.03, s], i % 2 ? '#c8ffff' : '#8ae8ff', lit(0.22 + 0.1 * Math.sin(t * 1.7 + i)));
        }
        // the old one's eye: it never stopped
        if (spec.eye_p) {
          var e = spec.eye_p, bl = (t % 6.3) < 0.16;
          pen.part(frame(e, spec.eyaw || 0, 1), 'box', [0, 0, 0], [1.3, bl ? 0.16 : 1.3, 0.5], '#fff6c0', LIT);
          if (!bl) pen.part(frame(e, spec.eyaw || 0, 1), 'box', [Math.sin(t * 0.4) * 0.3, 0.05, 0.04], [0.5, 0.8, 0.5], '#1a1030');
        }
      };
      return me;
    });

    /* Smoke from the chimney pots, tinted by what is in each kiln. */
    Rigs.register('glassorchard_smoke', function (spec) {
      var pots = spec.pots || [], me = { radius: 1e5, at: spec.p };
      me.draw = function (pen, t) {
        for (var i = 0; i < pots.length; i++) {
          var p = pots[i], d = pen.away(p);
          if (d > 380) continue;
          var n = d < 170 ? 5 : 3, c = FAM[p[3]].light;
          for (var k = 0; k < n; k++) {
            var u = (t * 0.13 + k / n + hash(i * 3.7)) % 1, s = 1.4 + 4.6 * u;
            pen.part(frame([p[0] + Math.sin(t * 0.5 + i + u * 3) * 1.2 * u + u * 5, p[1] + u * 15, p[2] + u * 3], 0, 1), 'sph', [0, 0, 0], [s, s * 0.85, s], c, lit(0.36 * (1 - u) * Math.min(1, u * 8)));
          }
        }
      };
      return me;
    });

    /* Frost in the air of the winter grove: it does not fall so much as think
       about it. */
    Rigs.register('glassorchard_frost', function (spec) {
      var me = { radius: 90, at: spec.p };
      me.draw = function (pen, t) {
        var e = pen.eye;
        if (!e || Math.abs(e[0] - spec.p[0]) > spec.hx + 30 || Math.abs(e[2] - spec.p[2]) > spec.hz + 30) return;
        for (var i = 0; i < 70; i++) {
          var x = spec.p[0] + (hash(i * 3.1) - 0.5) * 2 * spec.hx + Math.sin(t * 0.4 + i) * 2, z = spec.p[2] + (hash(i * 7.7) - 0.5) * 2 * spec.hz + Math.cos(t * 0.3 + i) * 2;
          var u = (t * 0.045 + hash(i * 5.9)) % 1, y = spec.p[1] + 26 * (1 - u), tw = 0.5 + 0.5 * Math.sin(t * 5 + i * 1.7);
          pen.part(frame([x, y, z], t + i, 1), 'box', [0, 0, 0], [0.32, 0.32, 0.06], i % 5 ? '#ffffff' : '#b8e8ff', { m: 'neon', a: 0.25 + 0.75 * tw, rx: t * 1.3 + i });
        }
      };
      return me;
    });

    /* The ice harp: the wind walks along it, string by string. */
    Rigs.register('glassorchard_harp', function (spec, ctx) {
      var n = 9, me = { radius: 30, at: spec.p, rang: -10 };
      me.update = function (dt, t) { if (t - me.rang > 7.5 && near(ctx, spec.p, 30)) { me.rang = t; say(ctx, 'harp', spec.p, 0.8); } };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 170) return;
        var w = (t - me.rang) * 7;
        for (var i = 0; i < n; i++) {
          var z = spec.p[2] - spec.w / 2 + (i + 0.5) * spec.w / n, top = spec.p[1] + spec.h * (1 - i * 0.032), hit = Math.exp(-Math.pow((w - i) * 0.9, 2)) + 0.15;
          var x = spec.p[0] + Math.sin(t * 30 + i) * 0.1 * hit;
          pen.rod([spec.p[0], top, z], [x, spec.p[1] + 0.4, z], 0.2 + 0.24 * hit, blend('#bfe8ff', RAINBOW[i % 7], hit), lit(0.6 + 0.4 * hit));
          pen.part(frame([x, spec.p[1] + 1.4, z], 0, 1), 'gem', [0, 0, 0], [0.6, 1.0, 0.6], RAINBOW[i % 7], lit(0.9));
        }
      };
      return me;
    });

    /* Wind chimes on a bar: tubes of glass, swung in turn as the wind crosses. */
    Rigs.register('glassorchard_chimes', function (spec, ctx) {
      var n = spec.n || 6, fam = byName[spec.fam] || FAM[4], me = { radius: 20, at: spec.p, rang: -20 };
      me.update = function (dt, t) { if (t - me.rang > 13 && near(ctx, spec.p, 22)) { me.rang = t + hash(t) * 4; say(ctx, 'chime', spec.p, 0.7); } };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 120) return;
        var f = frame(spec.p, spec.yaw, 1), w = spec.w || 5;
        pen.part(f, 'box', [0, 0, 0], [w, 0.22, 0.3], '#a06c46');
        for (var i = 0; i < n; i++) {
          var gust = Math.sin(t * 0.7 - i * 0.5 + spec.p[0] * 0.05), a = gust * 0.22 + Math.sin(t * 2.3 + i) * 0.05, c = child(f, [(i + 0.5) / n * w - w / 2, -0.1, 0], a, 0, a * 0.6);
          var ln = 1.6 + 0.5 * i * 0.6;
          pen.part(c, 'box', [0, -0.3, 0], [0.06, 0.6, 0.06], '#ffffff');
          pen.part(c, 'cyl', [0, -0.6 - ln / 2, 0], [0.34, ln, 0.34], i % 2 ? fam.neon : fam.light, lit(0.8));
        }
      };
      return me;
    });

    // ------------------------------------------------------- the animals (boxes, every one)
    /* Little birds of blown glass, in a flock that goes from tree to tree:
       a body, a tail, two panes for wings. */
    Rigs.register('glassorchard_birds', function (spec, ctx) {
      var stops = spec.stops, n = spec.n || 7, cols = (spec.fams || ['ruby']).map(function (k) { return byName[k]; }), T = 13, me = { radius: 1e5, at: spec.p };
      var spot = function (k, i) {
        var s = stops[((k % stops.length) + stops.length) % stops.length], a = i * 2.4 + k;
        return [s[0] + Math.cos(a) * (1.6 + (i % 3)), s[1] + (i % 4) * 0.8, s[2] + Math.sin(a) * (1.6 + (i % 3))];
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var tt = t + i * 0.35 + (spec.seed || 0) * 4, k = Math.floor(tt / T), u = tt - k * T, a = spot(k, i), b = spot(k + 1, i), fl = part(u, T - 5.2, T), p, yaw, flap, pitch = 0;
          if (fl <= 0) { p = a.slice(); p[1] += Math.abs(Math.sin(t * 3 + i * 2)) > 0.96 ? 0.3 : 0; yaw = i * 1.7 + Math.floor(t * 0.5 + i * 0.37) * 1.1; flap = 0.05; pitch = 0.1; } else {
            var s = smooth(fl), h = Math.sin(fl * PI) * (6 + (i % 3) * 2);
            p = [a[0] + (b[0] - a[0]) * s + Math.sin(fl * 9 + i) * 1.5, a[1] + (b[1] - a[1]) * s + h, a[2] + (b[2] - a[2]) * s + Math.cos(fl * 8 + i) * 1.5];
            yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + Math.cos(fl * 9 + i) * 0.4; flap = Math.sin(t * 15 + i * 2) * 1.0; pitch = -Math.cos(fl * PI) * 0.4;
          }
          if (pen.away(p) > 210) continue;
          var c = cols[i % cols.length], f = child(frame(p, yaw, 0.9), [0, 0.5, 0], pitch, 0, 0);
          pen.part(f, 'box', [0, 0, 0], [0.62, 0.62, 1.2], c.main, lit(0.8));
          pen.part(f, 'box', [0, 0.36, 0.66], [0.5, 0.5, 0.5], c.neon, lit(0.9));
          pen.part(f, 'box', [0, 0.32, 1.0], [0.16, 0.16, 0.34], '#ffd84a', LIT);
          pen.part(f, 'box', [0, 0.1, -0.95], [0.5, 0.08, 0.9], c.light, lit(0.75));
          for (var sd = -1; sd <= 1; sd += 2) {
            var w = child(f, [sd * 0.3, 0.2, 0], 0, 0, sd * (fl > 0 ? flap : -1.2));
            pen.part(w, 'box', [sd * 0.75, 0, -0.05], [1.5, 0.07, 0.86], c.light, lit(0.7));
            pen.part(f, 'box', [sd * 0.26, 0.42, 0.74], [0.06, 0.13, 0.13], '#1a1420');
          }
        }
      };
      return me;
    });

    /* Butterflies, two flat panes each. */
    Rigs.register('glassorchard_flies', function (spec) {
      var n = spec.n || 6, me = { radius: 50, at: spec.p };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 110) return;
        for (var i = 0; i < n; i++) {
          var s = (spec.seed || 0) * 7 + i * 3.1, w = t * 0.35, x = spec.p[0] + wander(w, s) * spec.hx, z = spec.p[2] + wander(w, s + 9) * spec.hz, y = spec.p[1] + 2.2 + wander(w * 2.3, s + 4) * 1.6;
          var x2 = spec.p[0] + wander(w + 0.03, s) * spec.hx, z2 = spec.p[2] + wander(w + 0.03, s + 9) * spec.hz, c = FAM[(i * 3 + Math.floor(s)) % 8], fl = Math.sin(t * 11 + i * 2) * 0.9;
          var f = frame([x, y + Math.sin(t * 5 + i) * 0.2, z], Math.atan2(x2 - x, z2 - z), 1);
          pen.part(f, 'box', [0, 0, 0], [0.12, 0.12, 0.7], '#3a2a4a');
          for (var sd = -1; sd <= 1; sd += 2) {
            var g = child(f, [sd * 0.06, 0, 0], 0, 0, sd * fl);
            pen.part(g, 'box', [sd * 0.45, 0, 0.18], [0.8, 0.05, 0.6], c.neon, lit(0.85));
            pen.part(g, 'box', [sd * 0.34, 0, -0.3], [0.55, 0.05, 0.42], c.light, lit(0.85));
          }
        }
      };
      return me;
    });

    /* The glass fox.  It pads along the parapet over the lower street and back,
       stops at the ends to sit and look about; and when somebody runs by with
       a flag it stops wherever it is, sits, and turns its head to watch them
       all the way past, the light in it going to that flag's colour.  Hold
       still near it and it looks at you instead. */
    Rigs.register('glassorchard_fox', function (spec, ctx) {
      var fam = byName[spec.fam] || FAM[1], fam2 = byName[spec.fam2] || FAM[2], A = spec.a_p, B = spec.b_p, L = dist(A, B), me = { radius: L, at: [(A[0] + B[0]) / 2, A[1], A[2]] };
      var s = { x: L * hash(spec.seed || 1), dir: 1, sit: 0, wait: 3, yaw: 0, look: 0, up: 0, glow: 0, team: 'red', step: 0, seen: false };
      me.update = function (dt, t) {
        var ux = (B[0] - A[0]) / L, uz = (B[2] - A[2]) / L, p = [A[0] + ux * s.x, A[1], A[2] + uz * s.x], gone = strays(ctx), prey = null, bd = 95;
        for (var i = 0; i < gone.length; i++) { var d = dist(gone[i].pos, p); if (d < bd) { bd = d; prey = gone[i]; } }
        if (prey && !s.seen) { s.seen = true; say(ctx, 'fox', p, 1); } else if (!prey) s.seen = false;
        var you = prey ? null : nearest(ctx, p, 26), mind = prey ? prey.pos : (you ? you.pos : null);
        s.glow = approach(s.glow, prey ? 1 : 0, prey ? 5 : 1, dt); if (prey) s.team = prey.team;
        if (mind) s.wait = Math.max(s.wait, 1.4);
        s.wait -= dt;
        var still = s.wait > 0;
        s.sit = approach(s.sit, still ? 1 : 0, 6, dt);
        if (!still && s.sit < 0.15) {
          s.x += s.dir * 6.2 * dt; s.step += 6.2 * dt;
          if (s.x > L) { s.x = L; s.dir = -1; s.wait = 5 + 4 * hash(t); }
          if (s.x < 0) { s.x = 0; s.dir = 1; s.wait = 5 + 4 * hash(t); }
        }
        s.yaw = approachAngle(s.yaw, Math.atan2(ux * s.dir, uz * s.dir), 5, dt);
        var want = 0, tilt = 0;
        if (mind) {
          want = Math.atan2(mind[0] - p[0], mind[2] - p[2]) - s.yaw; tilt = clamp((p[1] + 2 - mind[1] - 3) / Math.max(4, flat(mind, p)), -0.7, 0.7);
          want = Math.atan2(Math.sin(want), Math.cos(want));
          if (Math.abs(want) > 1.9) { s.yaw = approachAngle(s.yaw, s.yaw + want, 3, dt); want = clamp(want, -1.9, 1.9); }
        } else if (still) want = Math.sin(t * 0.8) * 0.9;
        s.look = approachAngle(s.look, want, 7, dt); s.up = approach(s.up, tilt, 6, dt); s.p = p;
      };
      me.draw = function (pen, t) {
        if (!s.p || pen.away(s.p) > 260) return;
        var f = frame(s.p, s.yaw, 0.92), k = smooth(s.sit), c = s.glow > 0.02 ? blend(fam.main, TEAM_NEON[s.team], s.glow) : fam.main, c2 = s.glow > 0.02 ? blend(fam.neon, TEAM_NEON[s.team], s.glow) : fam.neon, w = s.step * 1.9;
        var tr = child(f, [0, 1.85 - 0.2 * k, 0], -0.62 * k, 0, 0), b = 0.84;
        pen.part(tr, 'box', [0, 0, 0], [1.05, 1.05, 2.7], c, lit(b));
        pen.part(tr, 'box', [0, 0.02, 1.0], [1.18, 1.2, 1.0], c2, lit(0.8));
        pen.part(tr, 'box', [0, -0.2, 0.9], [0.7, 0.9, 1.3], '#ffffff', lit(0.55));
        pen.part(tr, 'box', [0, 0, 0], [0.42, 0.42, 2.2], fam.core, LIT);          // the light in it
        // legs, and white socks on them
        for (var i = 0; i < 4; i++) {
          var fr = i < 2, sd = i % 2 ? 1 : -1, sw = Math.sin(w + (i === 0 || i === 3 ? 0 : PI)) * 0.55 * (1 - k), hz = fr ? 1.05 : -1.0;
          var hip = child(f, [sd * 0.38, 1.5 - (fr ? 0 : 0.75 * k), hz + (fr ? -0.05 * k : 0.5 * k)], sw - (fr ? 0 : 1.2 * k), 0, 0);
          pen.part(hip, 'box', [0, -0.55, 0], [0.36, 1.2, 0.42], c, lit(b));
          pen.part(hip, 'box', [0, -1.2 + 0.1 * k, 0.06], [0.4, 0.5, 0.52], '#3a2440', lit(0.9));
        }
        // the brush, up when it is interested
        var tl = child(tr, [0, 0.1, -1.3], 0.5 + 0.6 * k - 0.5 * s.glow + Math.sin(t * 1.7) * 0.1, Math.sin(t * 1.3) * 0.35, 0);
        pen.part(tl, 'box', [0, 0, -0.75], [0.62, 0.62, 1.5], c, lit(b)); pen.part(tl, 'box', [0, 0.06, -1.8], [0.84, 0.84, 1.1], c2, lit(0.8)); pen.part(tl, 'box', [0, 0.1, -2.6], [0.56, 0.56, 0.7], '#ffffff', lit(0.85));
        // the head, which goes where the flag goes
        var n = child(f, [0, 2.5 + 1.0 * k, 1.35 - 0.55 * k], 0, s.look, 0), h = child(n, [0, 0.35, 0.15], s.up, 0, Math.sin(t * 0.5) * 0.06);
        pen.part(n, 'box', [0, -0.15, 0], [0.7, 0.9, 0.7], c, lit(b));
        pen.part(h, 'box', [0, 0.2, 0.25], [1.15, 0.95, 1.0], c2, lit(0.88)); pen.part(h, 'box', [0, 0.0, 0.95], [0.5, 0.42, 0.8], '#ffffff', lit(0.85)); pen.part(h, 'box', [0, 0.14, 1.38], [0.24, 0.2, 0.16], '#2a1a30');
        for (var e = -1; e <= 1; e += 2) {
          var ear = child(h, [e * 0.4, 0.75, 0.05], -0.12 + 0.1 * Math.sin(t * 2 + e), 0, -e * 0.16);
          pen.part(ear, 'box', [0, 0.2, 0], [0.36, 0.5, 0.2], c, lit(b)); pen.part(ear, 'box', [0, 0.5, 0], [0.2, 0.26, 0.16], '#3a2440', lit(0.9));
          pen.part(h, 'box', [e * 0.34, 0.36, 0.77], [0.2, (t % 4.7) < 0.12 ? 0.04 : 0.24, 0.06], s.glow > 0.4 ? '#ffffff' : fam2.neon, LIT);
        }
      };
      return me;
    });

    /* Glass deer in the snow: they graze, and lift their heads when somebody
       comes, and stand very still, which glass is good at. */
    Rigs.register('glassorchard_deer', function (spec, ctx) {
      var fam = byName[spec.fam] || FAM[3], seed = spec.seed || 0, me = { radius: 30, at: spec.p, head: 0, look: 0 };
      me.update = function (dt, t) {
        var you = nearest(ctx, spec.p, 34), graze = Math.sin(t * 0.35 + seed * 2) > -0.3;
        me.head = approach(me.head, you ? 0 : (graze ? 1 : 0), 2.4, dt);
        var want = you ? Math.atan2(you.pos[0] - spec.p[0], you.pos[2] - spec.p[2]) - spec.yaw : Math.sin(t * 0.4 + seed) * 0.5 * (1 - me.head);
        want = clamp(Math.atan2(Math.sin(want), Math.cos(want)), -1.5, 1.5);
        me.look = approachAngle(me.look, want, 3.5, dt);
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 200) return;
        var f = frame(spec.p, spec.yaw, 1.15), c = '#dcecff', a = 0.62, i;
        pen.part(f, 'box', [0, 3.3, 0], [1.4, 1.5, 3.4], c, lit(a)); pen.part(f, 'box', [0, 3.3, 0], [0.5, 0.5, 2.8], fam.neon, LIT);
        pen.part(f, 'box', [0, 3.5, 1.4], [1.5, 1.6, 1.0], '#f4faff', lit(a)); pen.part(f, 'box', [0, 3.9, -1.85], [0.5, 0.6, 0.4], '#ffffff', LIT);
        for (i = 0; i < 4; i++) pen.part(f, 'box', [i % 2 ? 0.5 : -0.5, 1.35, i < 2 ? 1.35 : -1.3], [0.36, 2.7, 0.4], c, lit(0.7));
        for (i = 0; i < 5; i++) pen.part(f, 'box', [0.72 * (i % 2 ? 1 : -1), 3.5 + 0.2 * (i % 3), -1.2 + i * 0.55], [0.06, 0.3, 0.3], '#ffffff', LIT);
        var nk = child(f, [0, 3.9, 1.7], 0.35 + me.head * 1.65, me.look * (1 - me.head * 0.8), 0);
        pen.part(nk, 'box', [0, 1.0, 0], [0.66, 2.2, 0.74], c, lit(a)); pen.part(nk, 'box', [0, 1.0, 0], [0.24, 2.0, 0.24], fam.neon, LIT);
        var h = child(nk, [0, 2.2, 0.1], 0.1 - me.head * 0.5, 0, 0);
        pen.part(h, 'box', [0, 0.1, 0.45], [0.8, 0.76, 1.3], '#eaf4ff', lit(0.75)); pen.part(h, 'box', [0, -0.05, 1.2], [0.5, 0.46, 0.5], '#ffffff', lit(0.85));
        for (var sd = -1; sd <= 1; sd += 2) {
          pen.part(h, 'box', [sd * 0.42, 0.25, 0.6], [0.08, 0.2, 0.2], '#2a2440');
          pen.part(h, 'box', [sd * 0.62, 0.42, 0.0], [0.6, 0.24, 0.12], c, { m: 'neon', a: 0.8, rz: sd * (0.35 + 0.12 * Math.sin(t * 1.9 + seed)) });
          var an = child(h, [sd * 0.24, 0.5, 0.0], -0.2, 0, -sd * 0.4);
          pen.part(an, 'box', [0, 0.8, 0], [0.16, 1.6, 0.16], fam.light, LIT); pen.part(an, 'box', [sd * 0.3, 1.0, 0], [0.7, 0.14, 0.14], fam.light, LIT);
          pen.part(an, 'box', [sd * 0.62, 1.35, 0], [0.14, 0.7, 0.14], fam.light, LIT); pen.part(an, 'box', [0, 1.35, 0.3], [0.14, 0.14, 0.6], fam.light, LIT);
        }
      };
      return me;
    });

    /* A kiln full of rubber ducks.  Nobody will say who ordered them. */
    Rigs.register('glassorchard_ducks', function (spec, ctx) {
      var me = { radius: 24, at: spec.p, turn: 0, last: -20 };
      me.update = function (dt, t) {
        var e = eyeOf(ctx), close = e && dist(e, spec.p) < 26;
        me.turn = approach(me.turn, close ? 1 : 0, 4, dt);
        if (e) me.to = Math.atan2(e[0] - spec.p[0], e[2] - spec.p[2]) - spec.yaw;
        if (close && dist(e, spec.p) < 15 && t - me.last > 8) { me.last = t; say(ctx, 'quack', spec.p, 0.9); }
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 120) return;
        var f = frame(spec.p, spec.yaw, 1);
        for (var i = 0; i < 17; i++) {
          var row = i < 7 ? 0 : (i < 13 ? 1 : 2), col = row === 0 ? i - 3 : (row === 1 ? i - 9.5 : i - 14.5), hop = (t - me.last < 1 && i === 9) ? Math.sin((t - me.last) * PI) * 0.7 : 0;
          var yaw = (me.to || 0) * me.turn + (1 - me.turn) * (hash(i) - 0.5) * 2.4 + Math.sin(t * 0.8 + i) * 0.08;
          var d = child(f, [col * 0.92, row * 0.92 + Math.abs(Math.sin(t * 1.4 + i)) * 0.06 + hop, -row * 0.7 + hash(i * 3) * 0.3], 0, yaw, 0);
          pen.part(d, 'box', [0, 0.3, 0], [0.7, 0.56, 0.86], i === 9 ? '#ff9ac8' : '#ffd23a', lit(0.96)); pen.part(d, 'box', [0, 0.76, 0.2], [0.5, 0.46, 0.48], i === 9 ? '#ffb0d8' : '#ffdc5a', lit(0.97));
          pen.part(d, 'box', [0, 0.72, 0.52], [0.34, 0.14, 0.24], '#ff7a1a', LIT);
          for (var sd = -1; sd <= 1; sd += 2) pen.part(d, 'box', [sd * 0.17, 0.84, 0.45], [0.09, 0.12, 0.04], '#1a1420');
        }
        pen.part(f, 'box', [0, 2.4, -2.6], [6, 4.4, 0.3], hot(0.6 + 0.3 * Math.sin(t * 5)), lit(0.8));
        pen.part(f, 'sph', [0, 1.6, 0], [9, 6, 7], EMBER, lit(0.16));
      };
      return me;
    });

    // ------------------------------------------------------- the islanders
    /* The blower who has blown himself into a bottle.  He has had time to get
       used to it; he still knocks when somebody comes in. */
    Rigs.register('glassorchard_bottled', function (spec, ctx) {
      var fam = byName[spec.fam] || FAM[4], me = { radius: 20, at: spec.p, up: 0, knock: -20 };
      me.update = function (dt, t) {
        var close = near(ctx, spec.p, 20), e = eyeOf(ctx);
        me.up = approach(me.up, close ? 1 : 0, 2.5, dt);
        if (close && t - me.knock > 6.5) { me.knock = t; say(ctx, 'knock', spec.p, 0.9); }
        if (e) me.yaw = approachAngle(me.yaw || 0, Math.atan2(e[0] - spec.p[0], e[2] - spec.p[2]), 3, dt);
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 100) return;
        var F = folk(), M = global.Mannequin, f = frame([spec.p[0], spec.p[1] + 1.0, spec.p[2]], 0, 1), q = child(f, [0, 0.2, 0], 0, me.yaw || 0, 0);
        // the bottle's neck and lip (its belly is in the map), a cork, the label
        pen.part(f, 'cone', [0, 8.4, 0], [5.5, 3.2, 5.5], fam.light, { m: 'glass', a: 0.24 }); pen.part(f, 'cyl', [0, 9.6, 0], [1.9, 2.6, 1.9], fam.light, { m: 'glass', a: 0.34 });
        pen.part(f, 'cyl', [0, 10.9, 0], [2.3, 0.5, 2.3], fam.main, lit(0.7)); pen.part(f, 'cyl', [0, 11.4, 0], [1.5, 0.9, 1.5], '#d8a870');
        if (!F) return;
        var o, k = part(t - me.knock, 0, 1), tap = k < 1 ? Math.max(0, Math.sin(k * PI * 6)) : 0;
        if (me.up > 0.5) {
          o = M.merge(M.idle(t, 2), { hat: 'beanie', hatColour: '#c4281c', kit: [{ k: 'apron', c: '#8a5a3a' }], t: t, lean: 0.12 });
          o.aimR = F.trunk([-0.7, 3.9, 1.35 + tap * 0.4], o); o.aimL = F.trunk([0.8, 3.7, 1.7], o);
          person(pen, child(q, [0, 0, 0.3], 0, 0, 0), o);
        } else {
          o = M.merge({ sit: 'ground' }, { hat: 'beanie', hatColour: '#c4281c', kit: [{ k: 'apron', c: '#8a5a3a' }], t: t, nod: 0.35, lean: 0.12 });
          person(pen, child(q, [0, 0, -0.5], 0, 0, 0), o);
        }
      };
      return me;
    });

    /* The one bath in the glass house, and the one time it was used. */
    Rigs.register('glassorchard_bather', function (spec, ctx) {
      var me = { radius: 20, at: spec.p, shy: 0 };
      me.update = function (dt, t) { me.shy = approach(me.shy, near(ctx, spec.p, 22) ? 1 : 0, 5, dt); };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 110) return;
        var F = folk(), M = global.Mannequin, f = frame(spec.p, spec.yaw, 1);
        if (F) {
          var o = M.merge({ sit: 'ground' }, { lean: -0.22 + 0.3 * me.shy, t: t, turn: me.shy * Math.sin(t * 5) * 0.4, hat: 'headscarf', hatColour: '#ff9ac8' });
          if (me.shy > 0.5) { o.aimL = [0.1, 1.5, 0.95]; o.aimR = [-0.1, 1.1, 1.0]; } else { o.aimL = [0.9, 1.6 + Math.sin(t * 3) * 0.4, 0.9]; o.aimR = [0.5, 1.4 + Math.sin(t * 3) * 0.6, 1.0]; }
          person(pen, child(f, [0, -0.6, -1.2], 0, 0, 0), o);
        }
        for (var i = 0; i < 16; i++) {
          var u = (t * 0.2 + hash(i * 3.3)) % 1, s = 0.5 + 0.7 * hash(i * 1.7);
          pen.part(f, 'sph', [(hash(i * 5.1) - 0.5) * 3, 1.2 + (i < 10 ? 0.2 : u * 4), (hash(i * 7.3) - 0.5) * 5], [s, s, s], i % 3 ? '#ffffff' : '#c8f0ff', { m: 'glass', a: i < 10 ? 0.7 : 0.5 * (1 - u) });
        }
      };
      return me;
    });

    /* The Eyemaker's window: every eye in it turns to look at you -- or, if one
       goes by, at whoever has the flag. */
    Rigs.register('glassorchard_eyes', function (spec, ctx) {
      var W = spec.w, H = spec.h, me = { radius: 30, at: spec.p }, IRIS = ['#2a8ad8', '#2ab86a', '#8a5ad8', '#c87a2a', '#d83a5a', '#22c0c0'], eyes = [];
      for (var i = 0; i < 17; i++) eyes.push({ x: ((i % 6) - 2.5) * W / 6.2 + (Math.floor(i / 6) % 2 ? 0.6 : 0), y: 1.0 + Math.floor(i / 6) * 2.05, z: 0, s: 1.1 + 0.55 * hash(i * 3.1), c: IRIS[i % 6], a: 0, b: 0 });
      me.update = function (dt, t) {
        var gone = strays(ctx), e = eyeOf(ctx), to = e, bd = 60, d;
        for (var g = 0; g < gone.length; g++) { d = dist(gone[g].pos, spec.p); if (d < bd) { bd = d; to = [gone[g].pos[0], gone[g].pos[1] + 3, gone[g].pos[2]]; } }
        me.wide = approach(me.wide || 0, to !== e ? 1 : 0, 5, dt);
        if (!to || dist(to, spec.p) > 90) to = null;
        for (var i = 0; i < eyes.length; i++) {
          var E = eyes[i], want = [Math.sin(t * 0.4 + i) * 0.5, Math.sin(t * 0.3 + i * 2) * 0.25];
          if (to) { var v = Rigs.local(frame([0, 0, 0], spec.yaw, 1), [to[0] - spec.p[0], to[1] - spec.p[1], to[2] - spec.p[2]]); want = [Math.atan2(v[0] - E.x, v[2]), Math.atan2(v[1] - E.y, Math.hypot(v[0] - E.x, v[2]))]; }
          E.a = approach(E.a, clamp(want[0], -1.2, 1.2), 5 + 6 * hash(i), dt); E.b = approach(E.b, clamp(want[1], -0.8, 0.8), 5 + 6 * hash(i), dt);
        }
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 120) return;
        var f = frame(spec.p, spec.yaw, 1);
        for (var r = 0; r < 3; r++) pen.part(f, 'box', [0, 0.12 + r * 2.05, -0.2], [W, 0.16, 1.4], '#7a5236');
        for (var i = 0; i < eyes.length; i++) {
          var E = eyes[i], bl = ((t + hash(i) * 0.4) % 5.2) < 0.13, s = E.s * (1 + 0.14 * me.wide), g = child(f, [E.x, E.y, E.z], -E.b, E.a, 0);
          pen.part(g, 'sph', [0, 0, 0], [s, bl ? s * 0.24 : s, s], '#ffffff', lit(0.98));
          if (bl) continue;
          pen.part(g, 'sph', [0, 0, s * 0.27], [s * 0.6, s * 0.6, s * 0.52], E.c, LIT); pen.part(g, 'sph', [0, 0, s * 0.42], [s * 0.3 * (1 + 0.4 * me.wide), s * 0.3 * (1 + 0.4 * me.wide), s * 0.3], '#120a1a');
          pen.part(g, 'sph', [s * 0.14, s * 0.16, s * 0.52], [s * 0.12, s * 0.12, s * 0.1], '#ffffff', LIT);
        }
      };
      return me;
    });

    /* Islanders about their evening.  ``act``: 'sell' (behind a stall, holding
       something up to the light), 'sweep', 'water' (a can of light over the
       seedlings), 'carry' (a stroll between two points with a tray of glasses,
       very carefully), 'watch' (sat on the mole, looking at the sun go down),
       'fish', 'wave' (somebody up on a roof). */
    Rigs.register('glassorchard_folk', function (spec) {
      var act = spec.act, seed = spec.seed || 0, fam = byName[spec.fam] || FAM[1], me = { radius: 60, at: spec.p };
      var HAT = ['straw', 'headscarf', 'cap', 'beret', 'boater', 'sunhat', 'beanie'], hat = spec.hat || HAT[Math.floor(seed) % HAT.length];
      me.draw = function (pen, t) {
        var F = folk(), M = global.Mannequin;
        if (!F || pen.away(spec.p) > 190) return;
        var f = frame(spec.p, spec.yaw, 1), o = M.merge(M.idle(t, seed), { t: t, hat: hat, hatColour: fam.main });
        if (act === 'sell') {
          var up = smooth(0.5 + 0.8 * Math.sin(t * 0.5 + seed));
          o.kit = [{ k: 'apron', c: fam.deep }]; o.aimR = F.trunk([-0.5, 3.4 + up * 1.6, 1.4], o); o.aimL = F.trunk([0.9, 3.0, 1.3], o); o.turn = Math.sin(t * 0.3 + seed) * 0.5; o.nod = -0.25 * up;
          var fr = person(pen, f, o);
          if (fr) pen.part(fr.hand.r, 'gem', [0, 0.5, 0.3], [0.9, 1.2, 0.9], fam.neon, { m: 'neon', ry: t });
        } else if (act === 'sweep') {
          var sw = Math.sin(t * 2.4 + seed);
          o.lean = 0.24; o.twist = sw * 0.24; o.aimR = F.trunk([-0.2 + sw * 0.4, 3.1, 1.3], o); o.aimL = F.trunk([0.3 + sw * 0.8, 2.2, 1.7], o); o.nod = 0.3;
          person(pen, f, o);
          pen.rod(point(f, [-0.2 + sw * 0.4, 3.9, 1.2]), point(f, [0.5 + sw * 1.5, 0.5, 2.5]), 0.16, '#c89a5a', null, 'box'); pen.part(child(f, [0.5 + sw * 1.5, 0.3, 2.5], 0, sw * 0.3, 0), 'box', [0, 0, 0], [1.5, 0.6, 0.5], '#e8d08a');
        } else if (act === 'water') {
          var ti = smooth(0.5 + 0.9 * Math.sin(t * 0.6 + seed));
          o.lean = 0.1; o.aimR = F.trunk([-0.6, 2.9 + 0.3 * ti, 1.7], o);
          var wr = person(pen, f, o);
          if (wr) {
            var can = child(wr.hand.r, [0, -0.3, 0.4], ti * 0.7, 0, 0);
            pen.part(can, 'cyl', [0, 0, 0], [0.9, 1.0, 0.9], '#5cc0ac', { m: 'metal' }); pen.part(can, 'cyl', [0, 0.1, 0.9], [0.18, 1.3, 0.18], '#5cc0ac', { m: 'metal', rx: 1.1 });
            if (ti > 0.5) for (var i = 0; i < 6; i++) { var u = (t * 1.6 + i / 6) % 1, s = point(can, [0, 0.4, 1.5]); pen.part(frame([s[0] + (i - 2.5) * 0.12, s[1] - u * u * 2.6, s[2]], 0, 1), 'box', [0, 0, 0], [0.14, 0.4, 0.14], fam.neon, lit(1 - u * 0.5)); }
          }
        } else if (act === 'carry') {
          var A = spec.p, B = spec.q, L = dist(A, B), T = L / 3.2 + 3, w = (t + seed * 11) % (2 * T), out = w < T, d = Math.min(L, (out ? w : w - T) * 3.2), go = d < L, k = out ? d / L : 1 - d / L;
          var p = [A[0] + (B[0] - A[0]) * k, A[1] + (B[1] - A[1]) * k, A[2] + (B[2] - A[2]) * k], yw = Math.atan2(B[0] - A[0], B[2] - A[2]) + (out ? 0 : PI);
          if (pen.away(p) > 150) return;
          o = M.merge(go ? M.walk(d * 1.7, 0.42) : M.idle(t, seed), { t: t, hat: hat, hatColour: fam.main, nod: 0.2 });
          o.aimR = F.trunk([-0.6, 3.1, 1.5], o); o.aimL = F.trunk([0.6, 3.1, 1.5], o);
          var g = frame(p, yw, 1);
          person(pen, g, o);
          var tray = child(g, [0, 3.0 + Math.sin(d * 3.4) * 0.06, 1.75], Math.sin(t * 1.9) * 0.04, 0, Math.sin(t * 1.4) * 0.05);
          pen.part(tray, 'box', [0, 0, 0], [2.4, 0.14, 1.4], '#c89a5a');
          for (var j = 0; j < 6; j++) pen.part(tray, j % 2 ? 'teardrop' : 'cyl', [(j % 3 - 1) * 0.75, 0.52, (j < 3 ? -0.3 : 0.35)], [0.42, 0.9, 0.42], FAM[(j + Math.floor(seed)) % 8].neon, lit(0.9));
        } else if (act === 'watch') {
          o = M.merge(M.idle(t, seed), { sit: 'ground', t: t, hat: hat, hatColour: fam.main, lean: -0.12, turn: Math.sin(t * 0.25 + seed) * 0.35, nod: -0.1 });
          person(pen, f, o);
        } else if (act === 'fish') {
          var tug = Math.max(0, Math.sin(t * 0.7 + seed)) > 0.96 ? 0.3 : 0;
          o.aimR = F.trunk([-0.2, 3.2 + tug, 1.4], o); o.aimL = F.trunk([0.2, 3.4 + tug, 1.9], o);
          person(pen, f, o);
          var tip = point(f, [0, 7.4 + tug * 2, 7.2]);
          pen.rod(point(f, [0, 3.0, 1.0]), tip, 0.14, '#c89a5a', null, 'box'); pen.rod(tip, [tip[0], spec.p[1] - 2.2, tip[2]], 0.05, '#ffffff'); pen.part(frame([tip[0], spec.p[1] - 2.1 + Math.sin(t * 2) * 0.1, tip[2]], 0, 1), 'sph', [0, 0, 0], [0.7, 0.7, 0.7], fam.neon, LIT);
        } else {
          person(pen, f, M.merge(M.idle(t, seed), Math.sin(t * 0.4 + seed) > 0.2 ? M.wave(t, 1) : {}, { t: t, hat: hat, hatColour: fam.main }));
        }
      };
      return me;
    });

    // ------------------------------------------------------- things that carry things
    /* A picking basket on its rope, up through the crown and down again, with a
       picker in it reaching for what is ripe. */
    Rigs.register('glassorchard_lift', function (spec) {
      var fam = byName[spec.fam] || FAM[0], top = spec.top, y0 = spec.p[1], me = { radius: 40, at: spec.p };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 200) return;
        var u = (t + (spec.seed || 0) * 3.1) % 30, k = u < 11 ? smooth(u / 11) : (u < 17 ? 1 : (u < 27 ? 1 - smooth((u - 17) / 10) : 0)), y = y0 + 0.4 + (top - y0 - 9.6) * k;
        var f = child(frame([spec.p[0], y, spec.p[2]], 0, 1), [0, 0, 0], Math.sin(t * 0.9) * 0.02, 0, Math.sin(t * 1.1) * 0.03);
        pen.rod([spec.p[0], top, spec.p[2]], [spec.p[0], y + 7.4, spec.p[2]], 0.16, '#e8d8b0', null, 'box');
        pen.part(f, 'box', [0, 0.15, 0], [3.8, 0.3, 3.8], '#a06c46');
        for (var s = -1; s <= 1; s += 2) {
          pen.part(f, 'box', [s * 1.8, 1.4, 0], [0.24, 2.4, 3.8], '#d89a62'); pen.part(f, 'box', [0, 1.4, s * 1.8], [3.6, 2.4, 0.24], '#c88a54');
          for (var e = -1; e <= 1; e += 2) pen.rod(point(f, [s * 1.7, 2.6, e * 1.7]), point(f, [0, 7.4, 0]), 0.1, '#e8d8b0', null, 'box');
        }
        for (var i = 0; i < 9; i++) if (i / 9 < (u < 17 ? u / 17 : 1 - (u - 17) / 13)) pen.part(f, 'sph', [(i % 3 - 1) * 1.05, 0.9 + (i > 5 ? 0.6 : 0), (Math.floor(i / 3) - 1) * 1.05], [1.05, 1.05, 1.05], i % 2 ? fam.neon : fam.main, lit(0.95));
        var F = folk(), M = global.Mannequin;
        if (F) {
          var r = u > 10 && u < 18 ? 1 : 0, o = M.merge(M.idle(t, spec.seed || 0), { t: t, hat: 'straw', hatColour: '#ffd98c' });
          if (r) { o.aimR = [-1.2, 3.2 + Math.sin(t * 2) * 0.4, 1.2 + Math.sin(t * 1.4) * 0.5]; o.nod = -0.4; }
          person(pen, child(f, [0, 0.3, 0], 0, (spec.seed || 0) + t * 0.05, 0), o);
        }
      };
      return me;
    });

    /* Sheets of coloured glass hung out to cool, like washing. */
    Rigs.register('glassorchard_washing', function (spec) {
      var a = spec.p, b = spec.q, L = dist(a, b), n = Math.max(3, Math.floor(L / 2.1)), me = { radius: L, at: a };
      me.draw = function (pen, t) {
        if (pen.away(a) > 150) return;
        var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + PI / 2;
        pen.rod(a, b, 0.1, '#ffffff', null, 'box');
        for (var i = 0; i < n; i++) {
          var u = (i + 0.5) / n, f = child(frame([a[0] + (b[0] - a[0]) * u, a[1], a[2] + (b[2] - a[2]) * u], yaw, 1), [0, 0, 0], Math.sin(t * 1.3 + i * 0.6 + (spec.seed || 0)) * 0.16, 0, 0), c = FAM[(i * 3 + Math.floor(Math.abs(spec.seed || 0))) % 8];
          pen.part(f, 'box', [0, -1.4, 0], [1.6, 2.6, 0.12], c.main, lit(0.6)); pen.part(f, 'box', [0, -1.4, 0], [1.1, 2.0, 0.16], c.light, lit(0.4));
          for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.6, 0, 0], [0.14, 0.4, 0.2], '#a06c46');
        }
      };
      return me;
    });

    /* Sand running out of a hopper. */
    Rigs.register('glassorchard_trickle', function (spec) {
      var me = { radius: 14, at: spec.p };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 170) return;
        var p = spec.p, h = spec.h, w = 0.42 + 0.08 * Math.sin(t * 9);
        pen.rod(p, [p[0], p[1] - h, p[2]], w, '#fffaf0', lit(0.8));
        for (var i = 0; i < 6; i++) { var u = (t * 1.3 + i / 6) % 1, a = i * 2.4; pen.part(frame([p[0] + Math.cos(a) * u * 1.6, p[1] - h + 0.3 * Math.sin(u * PI), p[2] + Math.sin(a) * u * 1.6], 0, 1), 'box', [0, 0, 0], [0.22, 0.16, 0.22], '#ffffff', lit(1 - u)); }
      };
      return me;
    });

    /* The quay's crane: round it goes from the barge to the hopper, a grab of
       sand at a time. */
    Rigs.register('glassorchard_crane', function (spec) {
      var fam = byName[spec.fam] || FAM[1], sx = spec.sx || 1, me = { radius: 60, at: spec.p };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 330) return;
        var u = t % 32, out = u < 7 ? 0 : (u < 13 ? smooth((u - 7) / 6) : (u < 21 ? 1 : (u < 27 ? 1 - smooth((u - 21) / 6) : 0)));
        var yaw = PI + sx * (0.55 - out * 2.1), dip = u < 7 ? Math.sin(part(u, 0, 7) * PI) : (u > 13 && u < 21 ? Math.sin(part(u, 13, 21) * PI) * 0.35 : 0), full = u > 3.5 && u < 17;
        var f = frame(spec.p, yaw, 1);
        pen.part(f, 'box', [0, 0.6, 0], [4.4, 1.2, 4.4], IRON, { m: 'metal' }); pen.part(f, 'box', [0, 2.8, -0.6], [3.6, 3.4, 3.8], fam.main); pen.part(f, 'box', [0, 3.0, 1.35], [2.8, 1.6, 0.12], LAMP, LIT);
        pen.part(f, 'box', [0, 1.6, -4.2], [3.2, 2.4, 3.2], IRON, { m: 'metal' });
        var tip = point(f, [0, 13, 22]), foot = point(f, [0, 2, 2]);
        for (var s = -1; s <= 1; s += 2) pen.rod(point(f, [s * 1.3, 2, 2]), point(f, [s * 0.4, 13, 22]), 0.6, fam.main, null, 'box');
        for (var i = 1; i < 7; i++) { var v = i / 7; pen.part(child(f, [0, 2 + 11 * v, 2 + 20 * v], 0, 0, 0), 'box', [0, 0, 0], [2.4 - 1.6 * v, 0.3, 0.3], IRON_LIGHT, { m: 'metal' }); }
        pen.rod(point(f, [0, 7.4, -0.8]), tip, 0.16, IRON); pen.rod(point(f, [0, 4.4, -0.8]), point(f, [0, 7.4, -0.8]), 0.6, IRON, { m: 'metal' });
        var hook = [tip[0], tip[1] - 9 - dip * 15.5, tip[2]];
        pen.rod(tip, hook, 0.14, '#2a2440');
        var g = frame(hook, yaw + 0.4, 1), jaw = full ? 0.1 : 0.55;
        pen.part(g, 'box', [0, -0.3, 0], [1.4, 0.8, 1.4], IRON_LIGHT, { m: 'metal' });
        for (s = -1; s <= 1; s += 2) pen.part(child(g, [0, -0.7, 0], s * jaw, 0, 0), 'box', [0, -1.0, s * 0.8], [2.6, 1.9, 1.5], IRON, { m: 'metal' });
        if (full) pen.part(g, 'box', [0, -1.0, 0], [2.3, 1.2, 2.2], '#fff6e8');
        if (u > 16.6 && u < 19) for (i = 0; i < 8; i++) { var q = part(u, 16.6, 19) * 1.6 - i * 0.07; if (q > 0 && q < 1) pen.part(frame([hook[0] + (i % 3 - 1) * 0.5, hook[1] - 2 - q * 9, hook[2]], 0, 1), 'box', [0, 0, 0], [0.7, 1.2, 0.7], '#fff6e8', lit(0.9)); }
      };
      return me;
    });

    /* Buckets of sand going up the ramp on an endless chain. */
    Rigs.register('glassorchard_buckets', function (spec) {
      var a = spec.p, b = spec.q, L = dist(a, b), n = Math.floor(L / 5), fam = byName[spec.fam] || FAM[1], yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), me = { radius: L, at: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2] };
      me.draw = function (pen, t) {
        if (pen.away(me.at) > 260) return;
        pen.rod([a[0], a[1] + 1.4, a[2]], [b[0], b[1] + 1.4, b[2]], 0.18, IRON, { m: 'metal' }); pen.rod([a[0], a[1] - 0.9, a[2]], [b[0], b[1] - 0.9, b[2]], 0.18, IRON, { m: 'metal' });
        for (var i = 0; i < 2 * n; i++) {
          var u = (t * 0.045 + i / (2 * n)) % 1, up = u < 0.5, k = up ? u * 2 : 2 - u * 2, p = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + (up ? 1.4 : -0.9), a[2] + (b[2] - a[2]) * k];
          var f = frame(p, yaw, 1);
          pen.part(f, 'box', [0, -0.75, 0], [1.4, 1.1, 1.4], i % 2 ? fam.main : fam.light);
          if (up) pen.part(f, 'box', [0, -0.12, 0], [1.2, 0.36, 1.2], '#fffaf0');
        }
        for (var e = 0; e < 2; e++) pen.part(frame([e ? b[0] : a[0], (e ? b[1] : a[1]) + 0.25, e ? b[2] : a[2]], yaw, 1), 'cyl', [0, 0, 0], [2.7, 0.7, 2.7], IRON_LIGHT, { rz: PI / 2, m: 'metal' });
      };
      return me;
    });

    /* A sand barge going by outside the mole, her skipper at the tiller. */
    Rigs.register('glassorchard_barge', function (spec, ctx) {
      var X = spec.r || 420, v = spec.v || 7, fam = byName[spec.fam] || FAM[1], me = { radius: 1e5, at: spec.p };
      me.draw = function (pen, t) {
        var L = 2 * X, s = (t * v + (spec.seed || 0) * 200) % L, dir = spec.dir || 1, x = spec.p[0] + dir * (s - X), p = [x, spec.p[1] + 0.25 + Math.sin(t * 0.8) * 0.12, spec.p[2]];
        if (pen.away(p) > 520) return;
        var f = child(frame(p, dir > 0 ? PI / 2 : -PI / 2, 1), [0, 0, 0], Math.sin(t * 0.7) * 0.01, 0, Math.sin(t * 0.9) * 0.015), i;
        pen.part(f, 'box', [0, 0.9, 0], [9, 2.6, 34], '#8a5a3e'); pen.part(f, 'box', [0, 1.9, 0], [9.4, 0.7, 34.4], fam.main); pen.part(f, 'box', [0, 1.6, 18.4], [6, 2.6, 4], '#a06c46'); pen.part(f, 'box', [0, 2.2, 20.8], [3, 3.2, 1.6], fam.main);
        for (i = 0; i < 3; i++) pen.part(f, 'box', [0, 2.8 + i * 1.3, 3], [7 - i * 1.9, 1.3, 20 - i * 5], ['#f2e8da', '#fbf4ea', '#ffffff'][i]);
        pen.part(f, 'box', [0, 4.8, -11], [6, 5.4, 6], fam.light); pen.part(f, 'box', [0, 7.9, -11], [7, 0.8, 7], fam.deep); pen.part(f, 'box', [0, 5.4, -7.94], [3.4, 1.8, 0.1], LAMP, LIT);
        pen.part(f, 'cyl', [2, 9.8, -12], [1, 3.4, 1], IRON); pen.part(f, 'box', [0, 5, 14], [0.4, 6, 0.4], '#a06c46'); pen.part(f, 'sph', [0, 8.4, 14], [1.4, 1.4, 1.4], fam.neon, LIT);
        for (i = 0; i < 4; i++) { var u = (t * 0.3 + i / 4) % 1; pen.part(f, 'sph', [2 + u, 12 + u * 8, -12 - u * 9], [1.6 + 3 * u, 1.4 + 2.4 * u, 1.6 + 3 * u], '#ffd8c8', lit(0.36 * (1 - u))); }
        for (i = 0; i < 8; i++) { var w = (t * 0.35 + i / 8) % 1; pen.part(f, 'box', [(i % 2 ? 1 : -1) * (4.6 + w * 7), -0.1, 14 - w * 40], [1.6 * (1 - w), 0.12, 7], '#ffffff', lit(0.5 * (1 - w))); }
        var F = folk(), M = global.Mannequin;
        if (F) person(pen, child(f, [0, 2.2, -15.4], 0, 0, 0), M.merge(M.idle(t, 5), { t: t, hat: 'cap', hatColour: '#f4f4f4', aimR: [-0.6, 1.4, 1.4], aimL: [0.5, 1.6, 1.3] }));
      };
      return me;
    });

    /* The sand cart that has had the same eighty yards of cellar to itself for
       a hundred years. */
    Rigs.register('glassorchard_cart', function (spec, ctx) {
      var a = spec.p, b = spec.q, L = dist(a, b), me = { radius: L, at: a };
      me.draw = function (pen, t) {
        var T = L / 5 + 4, w = (t + (spec.seed || 0) * 7) % (2 * T), d = Math.min(L, (w < T ? w : w - T) * 5), k = w < T ? d / L : 1 - d / L, p = [a[0] + (b[0] - a[0]) * k, a[1], a[2] + (b[2] - a[2]) * k];
        if (pen.away(p) > 120) return;
        var f = frame(p, Math.atan2(b[0] - a[0], b[2] - a[2]), 1), sp = k * L;
        pen.part(f, 'box', [0, 1.5, 0], [2.2, 1.6, 4.2], '#a06c46'); pen.part(f, 'box', [0, 2.2, 0], [2.5, 0.3, 4.5], IRON, { m: 'metal' }); pen.part(f, 'box', [0, 2.6, 0], [1.8, 0.8, 3.4], '#fff6e8'); pen.part(f, 'box', [0, 3.1, 0.2], [1.1, 0.5, 2.0], '#ffffff');
        for (var i = 0; i < 4; i++) pen.part(child(f, [i % 2 ? 0.7 : -0.7, 0.75, i < 2 ? 1.3 : -1.3], sp, 0, 0), 'cyl', [0, 0, 0], [1.1, 0.26, 1.1], IRON_LIGHT, { rz: PI / 2, m: 'metal' });
        pen.part(f, 'box', [0, 2.7, 2.2], [0.5, 0.6, 0.3], LAMP, LIT);
      };
      return me;
    });
  }

  // ==== arrival and picture ====
  // (short and plain for now)
  var Intro = global.AreaIntro;
  if (Intro && Intro.register) {
    var K = Intro.kit;
    Intro.register('br_glassorchard', {
      tagline: 'The fruit is ripe tonight.',
      accent: '#ff7a5c',
      cues: [[0.4, 'br_glassorchard_breath', 0.9], [3.2, 'br_glassorchard_chord', 0.9]],
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var g = ctx.createLinearGradient(0, 0, 0, K.VH);
        g.addColorStop(0, '#3a1f7c'); g.addColorStop(1, '#ff9a68');
        ctx.fillStyle = g; ctx.fillRect(0, 0, K.VW, K.VH);
        var r = 40 + 240 * K.inOut(K.seg(t, 0.4, 3.2));
        K.dot(ctx, '#ffb642', K.VW / 2, 360, r * 1.5, 0.5);
        ctx.fillStyle = 'rgba(255,236,214,0.35)'; ctx.beginPath(); ctx.arc(K.VW / 2, 360, r, 0, Math.PI * 2); ctx.fill();
      },
      title: function (ctx, t, d, run) {
        var name = (run.info.name || 'The Glass Orchard').toUpperCase(), k = K.seg(t, 3.0, 3.6);
        if (k <= 0) return;
        ctx.save();
        ctx.globalAlpha *= k;
        var size = K.fitSize(ctx, name, 'bold #px ' + K.HEAVY, 110, 1300, 0.06);
        ctx.font = 'bold ' + size + 'px ' + K.HEAVY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = K.mix('#fff0b4', '#ffb0a0', K.seg(t, 3.4, 5.0));
        K.spaced(ctx, name, K.VW / 2, 680, size * 0.06);
        ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('br_glassorchard', {
      camera: [[-30, 20, 46], [0, 12, 0], 56],
      sky: { top: '#5432ac', horizon: '#ff9a68', sun: [0.12, 0.42, -0.84], clouds: 0.42, tint: '#ffb884' },
      build: function (parts, k) {
        k.box([0, -0.5, 0], [200, 1, 200], '#84709e', { st: 1 });
        k.box([0, 0.2, 0], [24, 0.4, 120], '#e0d0c0', { st: 1 });
        for (var i = 0; i < 6; i++) k.box([0, 5 + i * 7, -34], [26 - i * 3.4, 7, 26 - i * 3.4], ['#f07a52', '#e2663e', '#ff9268'][i % 3]);
        grow([[0, -22, 0, 4, 1.1, 0, 1, 0], [0, -24, 0, -18, 1.2, 1, 2, 0], [0, 22, 0, 4, 1.1, 3, 3, 0], [1, 24, 0, -18, 1.2, 4, 1, 5]]).forEach(function (p) { parts.push(p); });
        k.player(-6, 16, 0.4, { anim: 'run', time: 0.3 });
        k.player(7, 4, 0.2, { anim: 'run', time: 0.7 });
      }
    });
  }
})(window);
