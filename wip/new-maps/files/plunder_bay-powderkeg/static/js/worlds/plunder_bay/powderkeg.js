/* Plunder Bay -- Powderkeg Point (app/game/maps/events/plunder_bay/powderkeg.py).

   The gunpowder works that is also a bank: its decals, its moving scenery,
   its sounds, and the client's half of its twist, the lit fuse
   (app/game/worlds/area_rules/plunder_bay/powderkeg.py has the rules).
   What the fuse is doing is handed on to the scenery in ``PKFuse`` ({st: idle
   / lit / open / shut, line, s, boom: the wall-clock second the door last
   came off}), so that the goats look up, the overseer dives under his
   mattress and the organist hits a wrong chord.

   Everybody here goes in slippers.

     the works   pk_wheel, pk_flume, pk_wash     the waterwheel, what turns it,
                                                 and where the water goes
                 pk_tun, pk_kegrail, pk_kegrun   the Great Tun on its rollers and
                                                 the kegs that go in and come out
                 pk_hammers, pk_runner,          the mill's trip hammers, its edge runner,
                 pk_lineshaft, pk_cat            what drives them, and who sleeps through it
                 pk_cask, pk_coopers             a cask trussed over its fire
                 pk_vat, pk_spinner, pk_cordwalk the Fuse House: wax, the wheel, the cord
                 pk_colliers, pk_ash             the charcoal burners
                 pk_ropeway, pk_crane            buckets of powder overhead
     the range   pk_grumble, pk_argument         the two ridiculous guns, their crews,
                                                 the barges they have never hit
                 pk_volunteer, pk_mortars        the volunteers
     the bank    pk_brazier, pk_glitter
     cathedral   pk_organ, pk_chandelier, pk_motes
     the basin   pk_bubbles, pk_steam, pk_hotfall
     people      pk_roller, pk_tiptoe, pk_sweeper, pk_signwriter, pk_overseer,
                 pk_dozer and pk_kettle (the tea room), pk_sunbather, pk_players,
                 pk_queue (the bank's customers)
     animals     pk_goats (one has eaten a fuse), pk_ducks (hard hats),
                 pk_lizards, pk_crows, pk_flies
     the wind    pk_devil (dust and somebody's hat; petals and a slipper)
     and         pk_flag, pk_kite, pk_vane, pk_windsock, pk_washing, pk_smoke,
                 pk_glint, pk_ember, pk_pepper, pk_volcano */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, PI = Math.PI;
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }
  function frac(v) { return v - Math.floor(v); }
  function mix3(a, b, k) { return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; }

  var FUSE = global.PKFuse = global.PKFuse || { st: 'idle', line: -1, s: 0, boom: -1e9 };
  /* How long ago the door last came off (a long time, if it never has). */
  function sinceBoom(t) { return t - (FUSE.boom || -1e9); }

  // ================================================================ decals
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    var disc = function (c, x, y, r, col) { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
    var ring = function (c, x, y, r, w, col) { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.arc(x, y, r, 0, TAU); c.stroke(); };
    var line = function (c, pts, w, col) {
      c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round';
      c.beginPath(); c.moveTo(pts[0][0], pts[0][1]);
      for (var i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]);
      c.stroke();
    };
    var poly = function (c, pts, col) {
      c.fillStyle = col; c.beginPath(); c.moveTo(pts[0][0], pts[0][1]);
      for (var i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]);
      c.closePath(); c.fill();
    };
    var star = function (c, x, y, r1, r2, n, col, turn) {
      var pts = [];
      for (var i = 0; i < n * 2; i++) {
        var a = i * PI / n + (turn || 0), r = i % 2 ? r2 : r1;
        pts.push([x + Math.sin(a) * r, y - Math.cos(a) * r]);
      }
      poly(c, pts, col);
    };

    // a quilted pad: puffed between its seams, stitched, a button in the middle
    paint('pk_quilt', function (c) {
      [[32, 32], [96, 32], [32, 96], [96, 96]].forEach(function (q) {
        var g = c.createRadialGradient(q[0] - 6, q[1] - 6, 2, q[0], q[1], 46);
        g.addColorStop(0, 'rgba(255,255,255,0.30)'); g.addColorStop(0.7, 'rgba(255,255,255,0.0)');
        g.addColorStop(1, 'rgba(30,10,0,0.22)');
        c.fillStyle = g; c.fillRect(q[0] - 32, q[1] - 32, 64, 64);
      });
      c.fillStyle = 'rgba(30,10,0,0.30)';
      c.fillRect(0, 0, 128, 4); c.fillRect(0, 124, 128, 4); c.fillRect(0, 0, 4, 128); c.fillRect(124, 0, 4, 128);
      c.setLineDash([7, 5]);
      line(c, [[12, 12], [116, 12], [116, 116], [12, 116], [12, 12]], 2.4, 'rgba(255,255,255,0.75)');
      line(c, [[14, 14], [114, 114]], 2.2, 'rgba(255,255,255,0.6)');
      line(c, [[114, 14], [14, 114]], 2.2, 'rgba(255,255,255,0.6)');
      c.setLineDash([]);
      disc(c, 65, 66, 8, 'rgba(30,10,0,0.35)'); disc(c, 64, 64, 7, '#fff6dc');
      disc(c, 61.5, 62, 1.4, '#7a4a2a'); disc(c, 66.5, 62, 1.4, '#7a4a2a');
      disc(c, 61.5, 67, 1.4, '#7a4a2a'); disc(c, 66.5, 67, 1.4, '#7a4a2a');
    });
    // the cathedral's roof: a painted sky, gilt stars, a gilt line round it
    paint('pk_stars', function (c) {
      var g = c.createRadialGradient(64, 64, 8, 64, 64, 90);
      g.addColorStop(0, 'rgba(120,160,255,0.35)'); g.addColorStop(1, 'rgba(10,14,60,0.35)');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      [[20, 24, 7], [64, 18, 4], [104, 28, 6], [40, 52, 5], [84, 56, 8], [18, 74, 4], [60, 84, 6], [108, 84, 4], [30, 106, 6], [80, 110, 5], [112, 112, 4], [56, 58, 2.4], [102, 60, 2.4], [38, 84, 2.4], [84, 84, 2.4], [46, 30, 2.4]].forEach(function (q, i) {
        star(c, q[0], q[1], q[2], q[2] * 0.36, i % 3 ? 5 : 8, i % 4 === 1 ? '#fff6d0' : '#ffd24a', i);
      });
      line(c, [[3, 3], [125, 3], [125, 125], [3, 125], [3, 3]], 4, '#e8b030');
      line(c, [[9, 9], [119, 9], [119, 119], [9, 119], [9, 9]], 1.2, '#ffe28a');
    });
    // its floor: tiles, four stars to a tile
    paint('pk_tiles', function (c) {
      for (var j = 0; j < 4; j++) {
        for (var i = 0; i < 4; i++) {
          var x = i * 32, y = j * 32, odd = (i + j) % 2;
          c.fillStyle = odd ? 'rgba(70,130,214,0.85)' : 'rgba(250,252,255,0.95)'; c.fillRect(x, y, 32, 32);
          star(c, x + 16, y + 16, 13, 5.4, 4, odd ? '#f4f8ff' : '#3a78d0', PI / 4);
          star(c, x + 16, y + 16, 7, 3, 4, odd ? '#f0b83a' : '#f8d878', 0);
          c.strokeStyle = 'rgba(30,60,120,0.5)'; c.lineWidth = 1.4; c.strokeRect(x + 0.7, y + 0.7, 30.6, 30.6);
        }
      }
    });
    // two paintings in the vault: the first mill on its opening day, at ten
    // in the morning and at ten past
    paint('pk_before', function (c) {
      var g = c.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, '#8ac8f4'); g.addColorStop(0.7, '#f8ecc8'); g.addColorStop(0.71, '#7cb85a'); g.addColorStop(1, '#4e8a3c');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      disc(c, 102, 24, 10, '#fff2b0');
      c.fillStyle = '#c24a2e'; c.fillRect(34, 52, 48, 44); poly(c, [[28, 54], [58, 30], [88, 54]], '#7a2f26');
      c.fillStyle = '#4a2a1a'; c.fillRect(52, 72, 12, 24); c.fillStyle = '#ffe9a0'; c.fillRect(39, 60, 9, 9); c.fillRect(68, 60, 9, 9);
      ring(c, 92, 84, 15, 4, '#8a5a2e'); for (var i = 0; i < 4; i++) line(c, [[92 - Math.cos(i * PI / 4) * 15, 84 - Math.sin(i * PI / 4) * 15], [92 + Math.cos(i * PI / 4) * 15, 84 + Math.sin(i * PI / 4) * 15]], 2.4, '#8a5a2e');
      c.fillStyle = '#2a2a34'; c.fillRect(14, 84, 5, 12); c.fillRect(21, 84, 5, 12); c.fillRect(13, 68, 14, 17); disc(c, 20, 61, 6, '#e8d9b8'); c.fillStyle = '#1b1b22'; c.fillRect(12, 54, 16, 3); c.fillRect(15, 45, 10, 10);
    });
    paint('pk_after', function (c) {
      var g = c.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, '#8ac8f4'); g.addColorStop(0.7, '#f8ecc8'); g.addColorStop(0.71, '#7cb85a'); g.addColorStop(1, '#4e8a3c');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      disc(c, 102, 24, 10, '#fff2b0');
      poly(c, [[26, 96], [36, 86], [50, 104], [68, 106], [84, 90], [96, 84], [104, 96], [92, 114], [40, 116]], '#3a2a26');
      [[58, 78, 9], [66, 62, 12], [56, 46, 14], [70, 30, 16]].forEach(function (q, i) { disc(c, q[0], q[1], q[2], ['#6a6470', '#8a8490', '#a8a2ac', '#c4bec8'][i]); });
      c.fillStyle = '#2a2a34'; c.fillRect(13, 88, 6, 8); c.fillRect(21, 88, 6, 8); c.fillRect(13, 93, 9, 4); c.fillRect(21, 93, 9, 4);
      line(c, [[16, 86], [15, 78], [18, 72]], 2, 'rgba(90,90,100,0.8)'); line(c, [[24, 86], [25, 78], [22, 70]], 2, 'rgba(90,90,100,0.8)');
      c.save(); c.translate(108, 56); c.rotate(0.5); c.fillStyle = '#1b1b22'; c.fillRect(-8, 0, 16, 3); c.fillRect(-5, -9, 10, 10); c.restore();
    });
    // a draughts board for playing with kegs
    paint('pk_draughts', function (c) {
      for (var j = 0; j < 8; j++) for (var i = 0; i < 8; i++) {
        c.fillStyle = (i + j) % 2 ? 'rgba(74,38,20,0.92)' : 'rgba(250,232,196,0.95)'; c.fillRect(i * 16, j * 16, 16, 16);
        c.fillStyle = 'rgba(255,255,255,0.10)'; c.fillRect(i * 16, j * 16, 16, 3);
      }
      line(c, [[1, 1], [127, 1], [127, 127], [1, 127], [1, 1]], 3, '#b8862a');
    });
    // mattress ticking: blue stripes, tufts pulled in, a piped edge
    paint('pk_tick', function (c) {
      for (var i = 0; i < 8; i++) {
        c.fillStyle = 'rgba(38,82,170,0.72)'; c.fillRect(5 + i * 16, 0, 4, 128);
        c.fillStyle = 'rgba(38,82,170,0.35)'; c.fillRect(11 + i * 16, 0, 1.6, 128);
      }
      [[32, 32], [96, 32], [32, 96], [96, 96]].forEach(function (q) {
        var g = c.createRadialGradient(q[0], q[1], 2, q[0], q[1], 24);
        g.addColorStop(0, 'rgba(30,30,60,0.55)'); g.addColorStop(1, 'rgba(30,30,60,0)');
        c.fillStyle = g; c.fillRect(q[0] - 26, q[1] - 26, 52, 52);
        disc(c, q[0], q[1], 4.6, '#fff8ea'); disc(c, q[0], q[1], 1.6, '#b04030');
      });
      c.fillStyle = 'rgba(180,50,40,0.85)';
      c.fillRect(0, 0, 128, 4); c.fillRect(0, 124, 128, 4); c.fillRect(0, 0, 4, 128); c.fillRect(124, 0, 4, 128);
    });
    // kegs stacked on their sides: their heads, hooped, some of them marked
    paint('pk_kegwall', function (c) {
      c.fillStyle = 'rgba(28,14,6,0.86)'; c.fillRect(0, 0, 128, 128);
      for (var j = 0; j < 3; j++) {
        for (var i = 0; i < 3; i++) {
          var x = 21.3 + i * 42.7, y = 21.3 + j * 42.7;
          disc(c, x, y, 20.4, '#2b2b32'); disc(c, x, y, 17.6, ['#c08a54', '#b07a46', '#cc965e'][(i + j * 2) % 3]);
          c.save(); c.beginPath(); c.arc(x, y, 17.6, 0, TAU); c.clip();
          for (var k = -2; k <= 2; k++) { c.fillStyle = 'rgba(60,30,10,0.35)'; c.fillRect(x + k * 7.4 - 0.6, y - 18, 1.3, 36); }
          c.fillStyle = 'rgba(60,30,10,0.28)'; c.fillRect(x - 18, y - 1.5, 36, 3);
          c.restore();
          ring(c, x, y, 18.9, 1.2, 'rgba(255,255,255,0.22)');
          var m = (i * 5 + j * 3) % 7;
          if (m === 0) { c.fillStyle = '#7a1a12'; c.font = 'bold 15px Verdana'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('XX', x, y + 1); }
          else if (m === 3) { disc(c, x, y - 2, 6, '#241a14'); c.fillStyle = '#241a14'; c.fillRect(x - 3.6, y + 2, 7.2, 4.4); disc(c, x - 2.3, y - 2, 1.5, '#c08a54'); disc(c, x + 2.3, y - 2, 1.5, '#c08a54'); }
          else { disc(c, x + 6, y + 8, 2, '#3a2412'); }
        }
      }
    });
    // cordwood, the sawn ends
    paint('pk_logs', function (c) {
      c.fillStyle = 'rgba(30,18,8,0.8)'; c.fillRect(0, 0, 128, 128);
      for (var j = 0; j < 3; j++) {
        for (var i = 0; i < 6; i++) {
          var x = (i + (j % 2) * 0.5) * 22 + 8, y = 21 + j * 43, r = 13 + hash(i + j * 9) * 6;
          c.save(); c.translate(x, y); c.scale(1, 1.6);
          disc(c, 0, 0, r * 0.82, '#6a4426'); disc(c, 0, 0, r * 0.68, '#dcb27a');
          ring(c, 0, 0, r * 0.45, 1, 'rgba(130,80,40,0.7)'); ring(c, 0, 0, r * 0.22, 1, 'rgba(130,80,40,0.7)');
          c.restore();
        }
      }
    });
    // cord wound on a drum
    paint('pk_cord', function (c) {
      for (var i = 0; i < 16; i++) {
        c.fillStyle = 'rgba(255,255,255,0.30)'; c.fillRect(0, i * 8 + 1, 128, 2.4);
        c.fillStyle = 'rgba(0,0,0,0.34)'; c.fillRect(0, i * 8 + 6, 128, 2);
        for (var k = 0; k < 16; k++) { c.fillStyle = 'rgba(0,0,0,0.12)'; c.fillRect(k * 8 + (i % 2) * 4, i * 8 + 2, 1.6, 4); }
      }
    });
    // an iron plate, riveted round its edge
    paint('pk_plate', function (c) {
      c.fillStyle = 'rgba(255,255,255,0.16)'; c.fillRect(0, 0, 128, 5); c.fillRect(0, 0, 5, 128);
      c.fillStyle = 'rgba(0,0,0,0.55)'; c.fillRect(0, 122, 128, 6); c.fillRect(122, 0, 6, 128);
      var g = c.createLinearGradient(0, 0, 128, 128);
      g.addColorStop(0, 'rgba(150,170,220,0.20)'); g.addColorStop(0.5, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.22)');
      c.fillStyle = g; c.fillRect(5, 5, 117, 117);
      for (var i = 0; i < 5; i++) {
        [[16 + i * 24, 15], [16 + i * 24, 112], [15, 16 + i * 24], [112, 16 + i * 24]].forEach(function (q) {
          disc(c, q[0] + 1.4, q[1] + 1.8, 4.6, 'rgba(0,0,0,0.6)'); disc(c, q[0], q[1], 4.2, '#5e6272'); disc(c, q[0] - 1.2, q[1] - 1.4, 1.6, '#aab2c6');
        });
      }
    });
    // the bank's round door
    paint('pk_vaultdoor', function (c) {
      disc(c, 64, 64, 62, '#8b94a0'); ring(c, 64, 64, 58, 6, '#5c6470'); ring(c, 64, 64, 54, 2, '#c8d0da');
      disc(c, 64, 64, 44, '#9aa4b0'); ring(c, 64, 64, 44, 3, '#5c6470'); ring(c, 64, 64, 30, 4, '#6c7480'); disc(c, 64, 64, 20, '#aeb8c4');
      for (var i = 0; i < 16; i++) {
        var a = i * TAU / 16, x = 64 + Math.cos(a) * 50, y = 64 + Math.sin(a) * 50;
        disc(c, x + 0.8, y + 1, 4.2, '#3e444e'); disc(c, x, y, 3.6, '#ffd75a');
      }
      for (var k = 0; k < 40; k++) {
        var b = k * TAU / 40, r0 = k % 5 ? 34 : 31;
        line(c, [[64 + Math.cos(b) * r0, 64 + Math.sin(b) * r0], [64 + Math.cos(b) * 38, 64 + Math.sin(b) * 38]], 1.4, '#3e444e');
      }
    });
    // deposit boxes, numbered; one has been left on the latch
    paint('pk_deposit', function (c) {
      for (var j = 0; j < 4; j++) {
        for (var i = 0; i < 4; i++) {
          var x = i * 32, y = j * 32, open = i === 2 && j === 1;
          c.fillStyle = open ? '#1c1c22' : ['#98a2ae', '#a4aebb', '#8c96a2'][(i + j) % 3]; c.fillRect(x + 1.5, y + 1.5, 29, 29);
          c.fillStyle = 'rgba(255,255,255,0.35)'; c.fillRect(x + 1.5, y + 1.5, 29, 2.2);
          c.fillStyle = 'rgba(0,0,0,0.35)'; c.fillRect(x + 1.5, y + 28, 29, 2.4);
          if (open) { c.fillStyle = '#ffd75a'; c.fillRect(x + 8, y + 18, 16, 8); continue; }
          c.fillStyle = '#ffd75a'; c.fillRect(x + 8, y + 7, 16, 8);
          c.fillStyle = '#2a2a32'; c.font = 'bold 7px Verdana'; c.textAlign = 'center'; c.textBaseline = 'middle';
          c.fillText(String(101 + i + j * 4), x + 16, y + 11.4);
          disc(c, x + 16, y + 21.5, 2.4, '#2a2a32'); c.fillRect(x + 15, y + 22, 2, 4.4);
        }
      }
    });
    // doubloons in a heap
    paint('pk_coins', function (c) {
      for (var i = 0; i < 150; i++) {
        var x = hash(i * 3.1) * 140 - 6, y = hash(i * 7.7) * 140 - 6, r = 7 + hash(i * 1.9) * 3;
        c.save(); c.translate(x, y); c.rotate(hash(i * 5.3) * 3); c.scale(1, 0.55 + hash(i) * 0.4);
        disc(c, 0.8, 1.6, r, 'rgba(110,60,0,0.6)'); disc(c, 0, 0, r, ['#ffd23a', '#ffe37a', '#f2b420'][i % 3]);
        ring(c, 0, 0, r * 0.68, 1.1, 'rgba(140,85,0,0.65)');
        c.restore();
      }
      disc(c, 40, 80, 4, '#ff4a5a'); disc(c, 94, 36, 4, '#4ad8ff'); disc(c, 84, 104, 3.4, '#5aff8a');
    });
    // rings to shoot at, and what came of it
    paint('pk_bullseye', function (c) {
      c.fillStyle = '#fff6e2'; c.fillRect(0, 0, 128, 128);
      [[60, '#d8302a'], [49, '#fff6e2'], [38, '#d8302a'], [27, '#fff6e2'], [16, '#d8302a'], [6, '#ffd23a']].forEach(function (q) {
        disc(c, 64, 64, q[0], q[1]);
      });
      [[22, 30], [102, 88], [36, 104], [110, 24], [84, 12]].forEach(function (q) {
        disc(c, q[0], q[1], 6, '#2a2026'); star(c, q[0], q[1], 13, 5, 7, 'rgba(42,32,38,0.45)', q[0]);
      });
    });
    // where a shot went in
    paint('pk_shot', function (c) {
      star(c, 64, 64, 60, 18, 9, 'rgba(30,14,10,0.34)', 0.3); star(c, 64, 64, 44, 20, 11, 'rgba(30,14,10,0.42)', 0.9);
      disc(c, 64, 64, 24, 'rgba(24,10,8,0.72)');
      for (var i = 0; i < 7; i++) {
        var a = i * 0.9 + 0.2, r = 40 + hash(i) * 22;
        line(c, [[64 + Math.cos(a) * 20, 64 + Math.sin(a) * 20], [64 + Math.cos(a + 0.14) * r * 0.7, 64 + Math.sin(a + 0.14) * r * 0.7],
                 [64 + Math.cos(a) * r, 64 + Math.sin(a) * r]], 2.2, 'rgba(24,10,8,0.7)');
      }
    });
    paint('pk_boom', function (c) {
      star(c, 64, 64, 62, 34, 11, '#ffb02a', 0.1); star(c, 64, 64, 50, 28, 11, '#ff5a2a', 0.36); star(c, 64, 64, 38, 22, 9, '#fff2b0', 0.0);
      c.fillStyle = '#8a1a14'; c.font = 'bold 27px Verdana'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.save(); c.translate(64, 65); c.rotate(-0.14); c.fillText('BOOM', 0, 0); c.restore();
    });
    paint('pk_nosmoking', function (c) {
      c.fillStyle = '#fff6e2'; c.fillRect(0, 0, 128, 128);
      c.save(); c.translate(64, 52); c.scale(0.8, 1);
      line(c, [[-26, 12], [4, 12], [22, -4]], 7, '#4a2a16');
      c.fillStyle = '#7a4422'; c.beginPath(); c.moveTo(-40, -8); c.lineTo(-18, -8); c.lineTo(-20, 18); c.quadraticCurveTo(-29, 26, -38, 18); c.closePath(); c.fill();
      c.fillStyle = '#ff8a2a'; c.fillRect(-39, -11, 20, 4);
      line(c, [[-28, -16], [-22, -24], [-30, -31], [-24, -40]], 3.4, 'rgba(90,90,96,0.75)');
      ring(c, -4, -2, 44, 9, '#d8302a'); line(c, [[-34, -33], [27, 28]], 9, '#d8302a');
      c.restore();
      c.fillStyle = '#d8302a'; c.fillRect(0, 100, 128, 28);
      c.fillStyle = '#fff6e2'; c.font = 'bold 17px Verdana'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('NO SMOKING', 64, 115);
    });
    paint('pk_slippers', function (c) {
      c.fillStyle = 'rgba(122,74,42,1)'; c.fillRect(20, 10, 88, 7);
      [[38, '#d8443a'], [90, '#2a62d0']].forEach(function (q) {
        c.fillStyle = q[1]; c.beginPath(); c.ellipse(q[0], 68, 21, 42, 0, 0, TAU); c.fill();
        c.fillStyle = 'rgba(0,0,0,0.35)'; c.beginPath(); c.ellipse(q[0], 48, 14, 20, 0, 0, TAU); c.fill();
        disc(c, q[0], 88, 8, '#fff6e2'); disc(c, q[0] - 3, 85, 3, '#ffffff');
        c.fillStyle = '#5a3a22'; c.fillRect(q[0] - 2, 14, 4, 14);
      });
    });
    // the bank's arms: a keg between two lit matches
    paint('pk_boss', function (c) {
      disc(c, 64, 64, 62, '#ffce3a'); disc(c, 64, 64, 54, '#24242e'); ring(c, 64, 64, 48, 3, '#ffce3a');
      line(c, [[26, 98], [98, 30]], 6, '#f2e6cc'); line(c, [[102, 98], [30, 30]], 6, '#f2e6cc');
      [[98, 30], [30, 30]].forEach(function (q) { star(c, q[0], q[1], 13, 6, 6, '#ff7a1e'); disc(c, q[0], q[1], 4.6, '#fff2b0'); });
      c.fillStyle = '#b0763e'; c.beginPath(); c.moveTo(46, 40); c.lineTo(82, 40); c.quadraticCurveTo(92, 66, 82, 94); c.lineTo(46, 94); c.quadraticCurveTo(36, 66, 46, 40); c.fill();
      c.fillStyle = '#ffce3a'; c.fillRect(42, 48, 44, 5); c.fillRect(42, 81, 44, 5);
      c.fillStyle = '#24242e'; c.font = 'bold 26px Georgia'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('P', 64, 68);
    });
    // stained glass: a pointed light of it, the wall round the outside
    var lancet = function (c, sky, glass) {
      c.fillStyle = '#f2f7ff'; c.fillRect(0, 0, 128, 128);
      c.save();
      c.beginPath(); c.moveTo(12, 126); c.lineTo(12, 46); c.quadraticCurveTo(18, 14, 64, 3); c.quadraticCurveTo(110, 14, 116, 46); c.lineTo(116, 126); c.closePath();
      c.fillStyle = '#1c2440'; c.fill(); c.clip();
      for (var i = 0; i < 6; i++) {
        for (var j = 0; j < 7; j++) {
          c.fillStyle = sky[(i * 3 + j * 5 + (i * j) % 3) % sky.length];
          c.fillRect(13 + i * 17.4, 3 + j * 18, 16, 16.6);
        }
      }
      glass(c);
      c.restore();
      c.strokeStyle = '#8a96b0'; c.lineWidth = 4;
      c.beginPath(); c.moveTo(12, 126); c.lineTo(12, 46); c.quadraticCurveTo(18, 14, 64, 3); c.quadraticCurveTo(110, 14, 116, 46); c.lineTo(116, 126); c.stroke();
    };
    var lead = '#1c2440';
    paint('pk_glass1', function (c) {
      lancet(c, ['#2f7ff0', '#4a9cff', '#1f5fd0', '#6ab8ff'], function () {
        star(c, 64, 62, 46, 24, 12, lead); star(c, 64, 62, 42, 22, 12, '#ffd23a'); star(c, 64, 62, 32, 18, 12, '#ff8a2a');
        disc(c, 64, 62, 21, lead); disc(c, 64, 62, 18, '#b0763e'); c.fillStyle = lead; c.fillRect(46, 54, 36, 3); c.fillRect(46, 68, 36, 3);
        c.fillStyle = '#4ad86a'; c.fillRect(13, 104, 102, 22); c.fillStyle = lead; c.fillRect(13, 101, 102, 3);
      });
    });
    paint('pk_glass2', function (c) {
      // the blessed goat, who ate the fuse and was spared
      lancet(c, ['#ff7ab8', '#ff9ad0', '#e85a9a', '#ffb8dc'], function () {
        ring(c, 84, 38, 15, 7, lead); ring(c, 84, 38, 15, 4, '#ffe27a');
        c.fillStyle = lead; c.fillRect(28, 58, 50, 32); c.fillRect(70, 30, 30, 34); c.fillRect(30, 86, 9, 26); c.fillRect(64, 86, 9, 26);
        c.fillStyle = '#fff8ea'; c.fillRect(31, 61, 44, 26); c.fillRect(73, 33, 24, 28); c.fillRect(32, 88, 5, 22); c.fillRect(66, 88, 5, 22);
        line(c, [[78, 32], [70, 18]], 4, '#a8783a'); line(c, [[90, 32], [94, 16]], 4, '#a8783a'); disc(c, 91, 44, 3, lead);
        line(c, [[96, 56], [106, 62], [100, 74], [110, 84]], 3.4, '#ffd23a'); star(c, 110, 86, 9, 4, 6, '#ff5a2a');
      });
    });
    paint('pk_glass3', function (c) {
      lancet(c, ['#ffd84a', '#ffb82a', '#ffe88a', '#ffa01a'], function () {
        disc(c, 64, 76, 34, lead); disc(c, 64, 76, 30, '#3a4270'); disc(c, 53, 64, 8, '#8a9ad8');
        c.fillStyle = lead; c.fillRect(56, 34, 16, 14); line(c, [[64, 36], [70, 24], [82, 26]], 5, lead); line(c, [[64, 36], [70, 24], [82, 26]], 2.4, '#f2e6cc');
        star(c, 86, 25, 16, 7, 8, '#ff4a2a'); disc(c, 86, 25, 5, '#fff2b0');
      });
    });
    paint('pk_glass4', function (c) {
      // Saint Barbara and her tower
      lancet(c, ['#3fd8a0', '#6af0c0', '#2ab884', '#9affd8'], function () {
        disc(c, 48, 38, 17, lead); disc(c, 48, 38, 15, '#ffe27a'); disc(c, 48, 38, 10, '#f2d8b8');
        poly(c, [[30, 118], [36, 56], [60, 56], [66, 118]], lead); poly(c, [[34, 116], [39, 59], [57, 59], [62, 116]], '#c8303a');
        poly(c, [[44, 116], [46, 59], [52, 59], [54, 116]], '#fff6e2');
        c.fillStyle = lead; c.fillRect(74, 52, 30, 66); c.fillStyle = '#c8b8e8'; c.fillRect(77, 55, 24, 60);
        c.fillStyle = lead; c.fillRect(74, 44, 7, 10); c.fillRect(85.5, 44, 7, 10); c.fillRect(97, 44, 7, 10); c.fillRect(85, 66, 8, 13); c.fillRect(85, 90, 8, 13);
      });
    });
    paint('pk_rose', function (c) {
      c.fillStyle = '#f2f7ff'; c.fillRect(0, 0, 128, 128);
      disc(c, 64, 64, 62, '#1c2440');
      var cols = ['#ff5a6a', '#ffd23a', '#4a9cff', '#5ae89a', '#ff9a3a', '#c88aff', '#4ae0f0', '#ff8ac8'];
      for (var i = 0; i < 16; i++) {
        var a = i * TAU / 16;
        disc(c, 64 + Math.cos(a) * 50, 64 + Math.sin(a) * 50, 8.4, cols[i % 8]);
        poly(c, [[64 + Math.cos(a) * 20, 64 + Math.sin(a) * 20], [64 + Math.cos(a - 0.15) * 39, 64 + Math.sin(a - 0.15) * 39],
                 [64 + Math.cos(a) * 43, 64 + Math.sin(a) * 43], [64 + Math.cos(a + 0.15) * 39, 64 + Math.sin(a + 0.15) * 39]], cols[(i * 3) % 8]);
      }
      disc(c, 64, 64, 18, '#1c2440'); star(c, 64, 64, 16, 8, 8, '#ffe27a'); disc(c, 64, 64, 6, '#ff5a2a');
    });
    // the medallion at the crossing of the nave: a compass whose needle is a match
    paint('pk_medal', function (c) {
      disc(c, 64, 64, 62, '#2458d0'); ring(c, 64, 64, 56, 4, '#ffd23a'); disc(c, 64, 64, 46, '#eef4ff');
      star(c, 64, 64, 44, 10, 4, '#2458d0', PI / 4); star(c, 64, 64, 54, 11, 4, '#ffb52a'); disc(c, 64, 64, 9, '#c8303a'); disc(c, 64, 64, 4, '#fff2b0');
    });
    // the head of the Great Tun
    paint('pk_tunhead', function (c) {
      disc(c, 64, 64, 63, '#2b2b32'); disc(c, 64, 64, 57, '#c8924e');
      c.save(); c.beginPath(); c.arc(64, 64, 57, 0, TAU); c.clip();
      for (var k = -5; k <= 5; k++) { c.fillStyle = k % 2 ? 'rgba(90,50,16,0.20)' : 'rgba(255,240,200,0.14)'; c.fillRect(64 + k * 11 - 5.5, 0, 11, 128); c.fillStyle = 'rgba(50,26,8,0.6)'; c.fillRect(64 + k * 11 + 4.8, 0, 1.4, 128); }
      c.restore();
      ring(c, 64, 64, 52, 3, '#7a1a12');
      disc(c, 64, 58, 19, '#1e1a1c'); c.fillStyle = '#1e1a1c'; c.fillRect(52, 70, 24, 13); disc(c, 57, 58, 5, '#c8924e'); disc(c, 71, 58, 5, '#c8924e');
      poly(c, [[64, 65], [61, 71], [67, 71]], '#c8924e'); line(c, [[34, 88], [94, 104]], 6, '#1e1a1c'); line(c, [[94, 88], [34, 104]], 6, '#1e1a1c');
      c.fillStyle = '#7a1a12'; c.font = 'bold 15px Verdana'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('KEEP COOL', 64, 27);
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var WOOD = '#a47044', WOOD2 = '#8a5c36', DARK = '#5c3c24', IRON = '#3a3a42', STEEL = '#7a828c', GOLD = '#f4ba2e',
        BLACK = '#24242c', CREAM = '#fff6e2', RED = '#d8302a', BLUE = '#2458d0', CORDS = ['#e23a2a', '#2a62d8', '#f4c62e', '#3aa858'];
    var STEELY = { m: 'metal' }, LIT = { m: 'neon' };

    var eyeOf = function (ctx) { var v = ctx && ctx.viewer ? ctx.viewer() : null; return v && v.eye ? v.eye : null; };
    var near = function (ctx, p, r) {
      var e = eyeOf(ctx);
      return !!(e && Math.hypot(e[0] - p[0], e[1] - p[1], e[2] - p[2]) < r);
    };
    var wrap = function (a) { while (a > PI) a -= TAU; while (a < -PI) a += TAU; return a; };
    var ease = function (v, want, rate, dt) { return v + (want - v) * (1 - Math.exp(-rate * dt)); };
    var folk = function () { return global.PBFolk; };
    var nearestTo = function (ctx, p, r) {
      var best = null, bd = r;
      (ctx && ctx.players ? ctx.players() : []).forEach(function (pl) {
        var d = Math.hypot(pl.pos[0] - p[0], pl.pos[2] - p[2]);
        if (d < bd && Math.abs(pl.pos[1] - p[1]) < 9) { bd = d; best = pl; }
      });
      return best;
    };
    /* ``pt`` in the trunk of a figure stood at ``f`` in pose ``o``: what its
       hands are pointed at. */
    var reach = function (f, o, pt) { var F = folk(); return F ? F.toTrunk(F.trunk(f, o), pt) : [0, 1, 1]; };

    /* Somebody of the works: one of the maps' mannequins, in the hat and
       kit of their trade -- and in slippers, whatever they are doing. */
    var SLIPPERS = ['#d8443a', '#2a62d0', '#eda43a', '#7a4ab8', '#3aa06a'];
    var person = function (pen, f, o, slip) {
      var M = global.Mannequin;
      if (!M) return null;
      if (typeof o.hat === 'string' && folk() && folk().HATS[o.hat]) o.hat = folk().HATS[o.hat];
      var fr = M.draw(pen, f, o);
      if (fr && pen.near && slip !== null) {
        var c = SLIPPERS[(slip || 0) % SLIPPERS.length];
        ['l', 'r'].forEach(function (k) {
          var F = fr.foot[k];
          pen.part(F, 'rbox', [0, 0.12, 0.2], [1.2, 0.5, 1.66], c);
          pen.part(F, 'sph', [0, 0.44, 0.74], [0.44, 0.44, 0.44], CREAM);
        });
      }
      return fr;
    };
    var merge = function () { var M = global.Mannequin; return M ? M.merge.apply(null, arguments) : {}; };

    /* A keg lying in frame ``f`` along its x, turned by ``roll``. */
    var kegAt = function (pen, f, roll, s, c, band) {
      s = s || 1;
      var g = child(f, [0, 0, 0], roll, 0, 0);
      pen.part(g, 'cyl', [0, 0, 0], [2.3 * s, 3.0 * s, 2.3 * s], c || WOOD, { rz: PI / 2 });
      pen.part(g, 'cyl', [0, 0, 0], [2.52 * s, 1.5 * s, 2.52 * s], c || WOOD, { rz: PI / 2 });
      if (!pen.near) return;
      [-1.05, 1.05].forEach(function (x) { pen.part(g, 'cyl', [x * s, 0, 0], [2.44 * s, 0.3 * s, 2.44 * s], band || IRON, { rz: PI / 2, m: 'metal' }); });
      pen.part(g, 'box', [0, 1.18 * s, 0], [0.5 * s, 0.24 * s, 0.5 * s], DARK);
    };
    /* Where something ``d`` along a run of points is: {p, yaw, pitch, k}. */
    var measure = function (path) {
      var L = [0];
      for (var i = 1; i < path.length; i++) {
        L.push(L[i - 1] + Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1], path[i][2] - path[i - 1][2]));
      }
      return L;
    };
    var along = function (path, L, d) {
      var n = path.length - 1, i = 0;
      while (i < n - 1 && L[i + 1] < d) i++;
      var a = path[i], b = path[i + 1], len = L[i + 1] - L[i] || 1, k = clamp((d - L[i]) / len, 0, 1);
      return { p: mix3(a, b, k), yaw: Math.atan2(b[0] - a[0], b[2] - a[2]),
               pitch: -Math.atan2(b[1] - a[1], Math.hypot(b[0] - a[0], b[2] - a[2])), i: i };
    };
    var puff = function (pen, p, size, c, a, sy) {
      if (a > 0.01) pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [size, size * (sy || 0.85), size], c, { a: a });
    };
    var say = function (ctx, st, key, every, t, name, p, vol, r) {
      if (t - (st[key] || -1e9) < every || !near(ctx, p, r || 60)) return;
      st[key] = t;
      if (ctx.sound) ctx.sound(name, p, vol);
    };

    // ------------------------------------------------------------ the wheel
    /* The mill's waterwheel, twenty-four units high: two rims on eight
       spokes a side, buckets filling under the flume at the top, carrying
       their water down the seaward half and dropping it at the bottom. */
    Rigs.register('pk_wheel', function (spec, ctx) {
      var R = spec.r || 12, W = 2.35, SEG = 18, B = 24, st = {};
      return {
        radius: R + 40,
        update: function (dt, t) { say(ctx, st, 'at', 2.4, t, 'pb_powderkeg_wheel', spec.p, 0.55, 75); },
        draw: function (pen, t) {
          var a = t * 0.36, F = child(frame(spec.p, 0, 1), [0, 0, 0], a, 0, 0), i, k;
          pen.part(F, 'cyl', [0, 0, 0], [3.4, 6.2, 3.4], WOOD2, { rz: PI / 2 });
          pen.part(F, 'cyl', [0, 0, 0], [1.5, 11.4, 1.5], IRON, { rz: PI / 2, m: 'metal' });
          for (i = 0; i < SEG; i++) {
            var g = child(F, [0, 0, 0], i * TAU / SEG, 0, 0), len = TAU * (R - 0.7) / SEG * 1.03;
            for (k = -1; k <= 1; k += 2) {
              pen.part(g, 'box', [k * W, R - 0.75, 0], [0.55, 1.5, len], i % 2 ? '#2c62d8' : '#2456c4');
              if (pen.near) pen.part(g, 'box', [k * (W + 0.32), R - 0.75, 0], [0.12, 0.5, 0.5], GOLD, STEELY);
            }
            if (i % 2 === 0) {
              for (k = -1; k <= 1; k += 2) pen.part(g, 'box', [k * W, (R - 1) / 2, 0], [0.5, R - 1.2, 0.85], WOOD);
            }
            pen.part(g, 'box', [0, 6.2, 0], [0.4 + W * 2, 0.4, TAU * 6.2 / SEG * 1.03], WOOD2);
          }
          for (i = 0; i < B; i++) {
            var b = i * TAU / B, h = child(F, [0, 0, 0], b, 0, 0);
            pen.part(h, 'box', [0, R - 0.9, 0.2], [W * 2 - 0.3, 1.9, 0.24], '#c28a58', { rx: 0.55 });
            pen.part(h, 'box', [0, R - 1.75, 0.95], [W * 2 - 0.3, 0.22, 1.6], WOOD);
            // full from the top to a little short of the bottom, going down
            // the side it is turning toward
            var w = wrap(a + b);
            if (w > 0.05 && w < 2.35) pen.part(frame(point(h, [0, R - 1.15, 0.8]), 0, 1), 'box', [0, 0, 0], [W * 2 - 0.5, 1.0, 1.5], '#6ad0f4', { m: 'glass', a: 0.75 });
            if (w > 2.1 && w < 3.0 && pen.near) {
              var q = point(h, [0, R - 1, 0.8]), sea = -1.0;
              pen.part(frame([q[0], (q[1] + sea) / 2, q[2]], 0, 1), 'box', [0, 0, 0], [W * 1.7, Math.max(0.2, q[1] - sea), 0.4], '#c8f0ff', { m: 'glass', a: 0.45 });
            }
          }
          // the race at its foot
          for (i = 0; i < 9; i++) {
            var u = frac(t * 0.5 + i / 9);
            puff(pen, [spec.p[0] + (hash(i) - 0.5) * 6, -0.9 + Math.sin(u * PI) * 1.2, spec.p[2] + 5 + u * 7 - 3], 2.4 + u * 2.2, '#ffffff', 0.6 * (1 - u));
          }
        }
      };
    });

    /* Water running down a trough: a sheet of it, and white streaks going by;
       off the end of the flume it falls onto the wheel. */
    var stream = function (pen, path, L, w, t, speed, depth) {
      for (var i = 0; i < path.length - 1; i++) {
        var a = path[i], b = path[i + 1], len = L[i + 1] - L[i];
        if (len < 0.01) continue;
        var flat = Math.hypot(b[0] - a[0], b[2] - a[2]);
        var f = child(frame(mix3(a, b, 0.5), Math.atan2(b[0] - a[0], b[2] - a[2]), 1), [0, 0, 0], -Math.atan2(b[1] - a[1], flat), 0, 0);
        pen.part(f, 'box', [0, depth, 0], [w, 0.24, len + 0.3], '#4ec4f4', { m: 'glass', a: 0.72 });
      }
      var total = L[L.length - 1], n = Math.min(26, Math.round(total / 3.2));
      for (var k = 0; k < n; k++) {
        var q = along(path, L, frac(k / n + t * speed / total) * total);
        var g = child(frame(q.p, q.yaw, 1), [0, 0, 0], q.pitch, 0, 0);
        pen.part(g, 'box', [(hash(k * 3.3) - 0.5) * w * 0.8, depth + 0.16, 0], [0.3, 0.06, 1.6 + hash(k) * 1.6], '#ffffff', { a: 0.85 });
      }
    };
    Rigs.register('pk_flume', function (spec) {
      var path = (spec.run_path || []).map(function (p) { return [p[0], p[1] + 0.7, p[2]]; }), L = measure(path);
      return {
        radius: 80,
        draw: function (pen, t) {
          stream(pen, path, L, 3.7, t, 10, 0);
          var e = path[path.length - 1], n = 5;
          for (var i = 0; i < n; i++) {
            var u0 = i / n, u1 = (i + 1) / n;
            var a = [e[0], e[1] - u0 * u0 * 2.6, e[2] + u0 * 2.4], b = [e[0], e[1] - u1 * u1 * 2.6, e[2] + u1 * 2.4];
            pen.part(child(frame(mix3(a, b, 0.5), 0, 1), [0, 0, 0], -Math.atan2(b[1] - a[1], b[2] - a[2]), 0, 0), 'box', [0, 0, 0],
                     [3.6, 0.3, Math.hypot(b[1] - a[1], b[2] - a[2]) + 0.2], '#7adcff', { m: 'glass', a: 0.75 });
          }
          for (var k = 0; k < 7; k++) {
            var u = frac(t * 1.3 + k / 7);
            puff(pen, [e[0] + (hash(k * 2.1) - 0.5) * 4, e[1] - 2.6 + u * 1.8, e[2] + 2.4 + u * 1.4], 1 + u * 1.6, '#ffffff', 0.75 * (1 - u));
          }
        }
      };
    });
    Rigs.register('pk_wash', function (spec) {
      var path = (spec.run_path || []).map(function (p) { return [p[0], p[1] + 0.42, p[2]]; }), L = measure(path);
      return {
        radius: 70,
        draw: function (pen, t) {
          stream(pen, path, L, 5.4, t, 13, 0);
          var e = path[path.length - 1];
          for (var k = 0; k < 9; k++) {
            var u = frac(t * 0.9 + k / 9);
            puff(pen, [e[0] + (hash(k * 5.1) - 0.5) * 6, e[1] + Math.sin(u * PI) * 0.9, e[2] - 0.6 + u * 1.4], 1.2 + u * 1.6, '#ffffff', 0.7 * (1 - u));
          }
        }
      };
    });

    // --------------------------------------------------------------- the tun
    /* The Great Tun, turning on its rollers while the coopers char it: staves
       and hoops, a skull on its head -- and on top of it a cooper in
       slippers, jogging to stay there. */
    Rigs.register('pk_tun', function (spec, ctx) {
      var R = (spec.r || 12) - 0.2, side = spec.side || 1, N = 22, st = {};
      return {
        radius: R + 40,
        update: function (dt, t) { say(ctx, st, 'at', 3.1, t, 'pb_powderkeg_tun', spec.p, 0.5, 70); },
        draw: function (pen, t) {
          var a = -t * 0.3, F = child(frame(spec.p, 0, 1), [0, 0, 0], a, 0, 0), i;
          for (i = 0; i < N; i++) {
            var g = child(F, [0, 0, 0], i * TAU / N, 0, 0);
            pen.part(g, 'box', [0, R - 0.6, 0], [5.6, 0.9, TAU * (R - 0.4) / N * 1.02], i % 2 ? '#c8924e' : '#b8803e');
          }
          pen.part(F, 'cyl', [side * 2.3, 0, 0], [R * 1.9, 0.3, R * 1.9], '#a8743a', { rz: PI / 2 });
          pen.part(F, 'cyl', [-side * 2.3, 0, 0], [R * 1.9, 0.3, R * 1.9], '#a8743a', { rz: PI / 2 });
          pen.part(child(F, [side * 2.5, 0, 0], 0, side * PI / 2, 0), 'box', [0, 0, 0], [R * 1.86, R * 1.86, 0.04], '#ffffff', { a: -1, dec: 'pk_tunhead' });
          [-2.1, 0, 2.1].forEach(function (x) {
            for (var k = 0; k < 24; k++) {
              var h = child(F, [0, 0, 0], k * TAU / 24, 0, 0);
              pen.part(h, 'box', [x, R - 0.02, 0], [0.7, 0.28, TAU * R / 24 * 1.02], x ? IRON : GOLD, STEELY);
            }
          });
          // the cradle, its rollers going the other way
          for (var e = -1; e <= 1; e += 2) {
            var ra = e * 0.62, ry = spec.p[1] - Math.cos(ra) * (R + 1.5), rz = spec.p[2] + Math.sin(ra) * (R + 1.5);
            pen.part(child(frame([spec.p[0], ry, rz], 0, 1), [0, 0, 0], -a * R / 1.5, 0, 0), 'cyl', [0, 0, 0], [3.0, 6.4, 3.0], STEEL, { rz: PI / 2, m: 'metal' });
            for (var k2 = -1; k2 <= 1; k2 += 2) pen.part(frame([spec.p[0] + k2 * 2.9, (ry - 3) / 2, rz], 0, 1), 'box', [0, 0, 0], [0.7, Math.abs(ry + 3), 1.6], DARK);
          }
          if (!pen.near) return;
          var M = global.Mannequin, F2 = folk();
          if (!M || !F2) return;
          var wob = Math.sin(t * 2.3) * 0.12 + Math.sin(t * 5.1) * 0.05;
          var o = merge(M.walk(t * 7.0, 0.5), { t: t, hat: 'flatcap', hatColour: '#7a4a2a', kit: [{ k: 'apron', c: '#d8c8a0' }],
                                                la: -0.2 + wob, ra: -0.2 - wob, lx: 1.2 + wob * 2, rx: 1.2 - wob * 2, sway: wob });
          person(pen, frame([spec.p[0] + Math.sin(t * 0.7) * 0.8, spec.p[1] + R + 0.12, spec.p[2] - 0.3], 0, 1), o, 2);
        }
      };
    });
    /* Kegs trundling along the rail from the Fuse House and dropping in. */
    Rigs.register('pk_kegrail', function (spec) {
      var path = spec.run_path || [], L = measure(path), total = L[L.length - 1] || 1, N = 7;
      return {
        radius: 80,
        draw: function (pen, t) {
          for (var i = 0; i < N; i++) {
            var d = frac(i / N + t * 5.2 / (total + 6)) * (total + 6), drop = Math.max(0, d - total);
            var q = along(path, L, Math.min(d, total));
            if (drop > 3) continue;
            var p = [q.p[0], q.p[1] + 1.25 - drop * drop * 0.32, q.p[2] + drop * 0.7];
            kegAt(pen, frame(p, q.yaw, 1), d / 1.2, 1, [WOOD, '#b8824e', WOOD2][i % 3]);
          }
        }
      };
    });
    /* ... and out of the cooperage, rolling and hopping down the run to the
       wharf, where a mattress stops them. */
    Rigs.register('pk_kegrun', function (spec, ctx) {
      var path = spec.run_path || [], L = measure(path), total = L[L.length - 1] || 1, N = 5, st = {}, REST = 6;
      return {
        radius: 70,
        update: function (dt, t) { say(ctx, st, 'at', 1.7, t, 'pb_powderkeg_kegs', spec.p, 0.4, 45); },
        draw: function (pen, t) {
          for (var i = 0; i < N; i++) {
            var d = frac(i / N + t * 11 / (total + REST * 3)) * (total + REST * 3);
            var q = along(path, L, Math.min(d, total)), end = clamp((d - total) / (REST * 3), 0, 1);
            var hop = d < total ? Math.abs(Math.sin(d * 1.75)) * 0.55 : Math.max(0, Math.sin(end * 9)) * 0.7 * (1 - end);
            var p = [q.p[0] + (hash(i * 7) - 0.5) * 2.4, q.p[1] + 1.25 + hop, q.p[2] - end * 0.9];
            if (end > 0.75) continue;
            kegAt(pen, frame(p, q.yaw + Math.sin(d * 0.5 + i) * 0.14, 1), Math.min(d, total) / 1.2, 1, [WOOD, '#b8824e', '#c89258'][i % 3]);
          }
        }
      };
    });

    // -------------------------------------------------------- inside the mill
    /* Three trip hammers off the wheel's shaft: up slowly on the cam, and
       down, one after another -- each in a sock, so as not to strike a
       spark. */
    Rigs.register('pk_hammers', function (spec, ctx) {
      var hit = [0, 0, 0];
      return {
        radius: 40,
        update: function (dt, t) {
          for (var i = 0; i < 3; i++) {
            var n = Math.floor(t * 0.62 + i / 3);
            if (n !== hit[i]) { hit[i] = n; if (near(ctx, spec.p, 45) && ctx.sound) ctx.sound('pb_powderkeg_thump', spec.p, 0.6); }
          }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0, 1);
          pen.part(child(f, [0, 5.2, 1.7], t * 0.62 * TAU / 2, 0, 0), 'cyl', [0, 0, 0], [0.9, 8.4, 0.9], DARK, { rz: PI / 2 });
          for (var i = 0; i < 3; i++) {
            var c = frac(t * 0.62 + i / 3), up = c < 0.8 ? smooth(c / 0.8) : 1 - Math.pow((c - 0.8) / 0.2, 2);
            var x = (i - 1) * 2.8, y = 2.0 + up * 2.3;
            pen.part(f, 'box', [x, y + 4.4, 0], [0.8, 6.4, 0.8], WOOD);
            pen.part(f, 'box', [x, y + 0.75, 0], [1.5, 1.5, 1.5], ['#d8443a', '#f2e6cc', '#2a62d0'][i], { dec: 'pk_quilt', dw: 1 });
            pen.part(f, 'box', [x, y + 1.6, 0], [1.6, 0.24, 1.6], CREAM);
            pen.part(f, 'box', [x, y + 5.0, 0.7], [0.5, 0.5, 1.0], IRON, STEELY);
            pen.part(child(f, [x, 5.2, 1.7], t * 0.62 * TAU + i * TAU / 3, 0, 0), 'box', [0, 0.8, 0], [0.5, 1.2, 0.4], IRON, STEELY);
            if (c < 0.22) {
              var u = c / 0.22;
              for (var k = 0; k < 6; k++) {
                var a = k * TAU / 6 + i;
                puff(pen, point(f, [x + Math.cos(a) * u * 1.6, 2.1 + u * 0.8, Math.sin(a) * u * 1.4]), 0.5 + u * 0.8, '#4a4652', 0.6 * (1 - u));
              }
            }
          }
        }
      };
    });
    /* The edge runner: two millstones on their edges going round and round
       in the powder, a sweeper board behind them. */
    Rigs.register('pk_runner', function (spec, ctx) {
      var st = {};
      return {
        radius: 40,
        update: function (dt, t) { say(ctx, st, 'at', 1.9, t, 'pb_powderkeg_grind', spec.p, 0.4, 40); },
        draw: function (pen, t) {
          if (!pen.near) return;
          var a = t * 0.62, F = frame(spec.p, a, 1);
          pen.part(F, 'cyl', [0, 2.5, 0], [0.7, 7.4, 0.7], IRON, { rz: PI / 2, m: 'metal' });
          pen.part(F, 'box', [0, 2.5, 0], [1.9, 1.3, 1.9], DARK);
          for (var e = -1; e <= 1; e += 2) {
            var g = child(F, [e * 2.9, 2.5, 0], -e * a * 2.9 / 2.5, 0, 0);
            pen.part(g, 'cyl', [0, 0, 0], [5.0, 1.4, 5.0], '#cfc8bc', { rz: PI / 2 });
            pen.part(g, 'cyl', [e * 0.05, 0, 0], [4.2, 1.46, 4.2], '#bcb4a6', { rz: PI / 2 });
            for (var k = 0; k < 4; k++) pen.part(child(g, [e * 0.76, 0, 0], k * PI / 4, 0, 0), 'box', [0, 0, 0], [0.1, 4.0, 0.3], '#8e867a');
            pen.part(F, 'box', [e * 4.2, 0.35, -2.4], [0.2, 0.7, 1.8], WOOD, { ry: e * 0.5 });
          }
          for (var q = 0; q < 8; q++) {
            var u = frac(t * 0.7 + q / 8), b = a - 0.3 - u;
            puff(pen, [spec.p[0] + Math.sin(b + (q % 2) * PI + PI / 2) * 2.9, spec.p[1] + 0.4 + u, spec.p[2] + Math.cos(b + (q % 2) * PI + PI / 2) * 2.9], 0.5 + u * 0.7, '#5a5664', 0.4 * (1 - u));
          }
        }
      };
    });

    /* What the wheel drives: three gears climbing the wall, a line shaft
       under the beams, a belt down to the hammers, a crown wheel over the
       edge runner. */
    Rigs.register('pk_lineshaft', function (spec) {
      var gear = function (pen, f, r, n, a, c) {
        var g = child(f, [0, 0, 0], a, 0, 0);
        pen.part(g, 'cyl', [0, 0, 0], [r * 1.86, 0.7, r * 1.86], c, { rz: PI / 2 });
        pen.part(g, 'cyl', [0, 0, 0], [1.1, 1.3, 1.1], IRON, { rz: PI / 2, m: 'metal' });
        for (var k = 0; k < n; k++) pen.part(child(g, [0, 0, 0], k * TAU / n, 0, 0), 'box', [0, r, 0], [0.62, 0.62, r * 0.3], '#f4ba2e');
        for (k = 0; k < 2; k++) pen.part(child(g, [0.38, 0, 0], k * PI / 2 + 0.3, 0, 0), 'box', [0, 0, 0], [0.1, r * 1.5, 0.5], WOOD2);
      };
      return {
        radius: 40,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0, 1), a = t * 0.36, b = -a * 2.2 / 2.5, c = a * 2.2 / 1.7, k;
          gear(pen, child(f, [-12.5, -8.7, 1.6], 0, 0, 0), 2.2, 12, a, '#8c4a22');
          gear(pen, child(f, [-12.5, -4.2, 0.8], 0, 0, 0), 2.5, 14, b + 0.1, '#a8602c');
          gear(pen, child(f, [-12.5, 0, 0], 0, 0, 0), 1.7, 10, c, '#8c4a22');
          pen.part(child(f, [0.6, 0, 0], c, 0, 0), 'cyl', [0, 0, 0], [0.6, 26, 0.6], IRON, { rz: PI / 2, m: 'metal' });
          // the belt to the hammers' cams: its two runs, and the stitches going round
          var A = [4.9, 0, 0], B = [4.9, -5.4, 3.9], pa = point(f, A), pb = point(f, B);
          pen.part(child(f, A, c, 0, 0), 'cyl', [0, 0, 0], [2.0, 1.0, 2.0], '#d8443a', { rz: PI / 2 }); pen.part(child(f, B, c, 0, 0), 'cyl', [0, 0, 0], [2.0, 1.0, 2.0], '#2a62d0', { rz: PI / 2 });
          var n = [0, -3.9 / 6.66, -5.4 / 6.66];               // square to the belt's run
          for (k = -1; k <= 1; k += 2) {
            var o = [0, n[1] * k, -n[2] * k], flap = k > 0 ? Math.sin(t * 9) * 0.14 : 0;
            var mid = mix3(pa, pb, 0.5), m = [mid[0], mid[1] + o[1] + flap, mid[2] + o[2] + flap];
            var p0 = [pa[0], pa[1] + o[1], pa[2] + o[2]], p1 = [pb[0], pb[1] + o[1], pb[2] + o[2]];
            pen.rod(p0, m, 0.3, '#6a4a30'); pen.rod(m, p1, 0.3, '#6a4a30');
            for (var q = 0; q < 3; q++) { var u = frac(t * 0.34 * k + q / 3), s = u < 0.5 ? mix3(p0, m, u * 2) : mix3(m, p1, u * 2 - 1); pen.part(frame(s, 0, 1), 'box', [0, 0, 0], [0.42, 0.42, 0.42], CREAM); }
          }
          // the cross shaft and the crown wheel over the edge runner
          pen.part(child(f, [-7.5, -0.2, -2.6], 0, 0, -c), 'cyl', [0, 0, 0], [0.5, 5.4, 0.5], IRON, { rx: PI / 2, m: 'metal' });
          var g = child(f, [-7.5, 0.3, -5.9], 0, t * 0.62, 0);
          pen.part(g, 'cyl', [0, 0, 0], [4.4, 0.5, 4.4], '#a8602c');
          for (k = 0; k < 12; k++) pen.part(child(g, [0, 0, 0], 0, k * TAU / 12, 0), 'box', [0, 0, 2.3], [0.5, 0.6, 0.5], '#f4ba2e');
        }
      };
    });
    /* The mill cat: on the sacks, fast asleep, in slippers like everybody
       else.  An ear goes when a hammer comes down. */
    Rigs.register('pk_cat', function (spec) {
      return {
        radius: 34,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0.5, 1), br = Math.sin(t * 1.5) * 0.04, tw = frac(t * 0.62) < 0.1 ? 0.3 : 0, FUR = '#e8903a', PALE = '#fff0d8', DARKF = '#b8641e', i;
          pen.part(f, 'box', [0, 0.42 + br / 2, 0], [2.0, 0.84 + br, 1.0], FUR);
          for (i = 0; i < 3; i++) pen.part(f, 'box', [-0.6 + i * 0.5, 0.5 + br / 2, 0], [0.16, 0.74 + br, 1.04], DARKF);
          var h = child(f, [1.15, 0.5, 0.25], 0, 0.5, -0.1);
          pen.part(h, 'box', [0, 0, 0], [0.8, 0.66, 0.84], FUR); pen.part(h, 'box', [0.42, -0.14, 0], [0.16, 0.28, 0.44], PALE); pen.part(h, 'box', [0.51, -0.04, 0], [0.06, 0.1, 0.14], '#e0707a');
          for (i = -1; i <= 1; i += 2) { pen.part(child(h, [-0.05, 0.42, i * 0.26], i > 0 ? tw : 0, 0, 0), 'box', [0, 0, 0], [0.16, 0.3, 0.22], DARKF); pen.part(h, 'box', [0.41, 0.06, i * 0.22], [0.06, 0.05, 0.2], '#3a1e10'); }
          for (i = 0; i < 4; i++) pen.part(f, 'box', [(i < 2 ? 0.95 : -0.7) + (i % 2) * 0.3, 0.16, 0.56 + (i % 2) * 0.12], [0.44, 0.3, 0.34], i < 2 ? '#d8443a' : '#2a62d0');
          for (i = 0; i < 5; i++) { var a = i * 0.5 + 0.3; pen.part(f, 'box', [-1.0 - Math.sin(a) * 0.4 + i * 0.1, 0.2, Math.cos(a) * 0.5 - 0.1 + i * 0.1], [0.34, 0.28, 0.34], i % 2 ? DARKF : FUR); }
          for (i = 0; i < 3; i++) { var u = frac(t * 0.3 + i / 3); pen.part(f, 'box', [1.6 + u * 0.8, 1.2 + u * 2.2, 0.4], [0.3 + u * 0.3, 0.07, 0.07], '#ffffff', { a: 1 - u }); pen.part(f, 'box', [1.6 + u * 0.8, 0.95 + u * 2.0, 0.4], [0.3 + u * 0.3, 0.07, 0.07], '#ffffff', { a: 1 - u }); pen.part(f, 'box', [1.6 + u * 0.8, 1.08 + u * 2.1, 0.4], [0.07, 0.3 + u * 0.2, 0.07], '#ffffff', { a: 1 - u, rz: -0.7 }); }
        }
      };
    });

    // --------------------------------------------------- inside the cooperage
    /* A cask as big as a cottage being trussed over its fire: the staves
       drawn in by hoops, two coopers going round and round it, one tap at a
       time. */
    Rigs.register('pk_cask', function (spec, ctx) {
      var last = 0;
      return {
        radius: 40,
        update: function (dt, t) {
          var n = Math.floor(t * 2.4);
          if (n !== last) { last = n; if (near(ctx, spec.p, 40) && ctx.sound) ctx.sound('pb_powderkeg_tap', spec.p, 0.4); }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0, 1), i, N = 14;
          for (i = 0; i < N; i++) {
            var g = child(f, [0, 0, 0], 0, i * TAU / N, 0), c = i % 2 ? '#c8924e' : '#b8803e';
            pen.part(g, 'box', [0, 1.7, 2.35], [1.12, 2.6, 0.34], c, { rx: 0.10 });
            pen.part(g, 'box', [0, 4.1, 2.5], [1.16, 2.4, 0.34], c, { rx: -0.02 });
            pen.part(g, 'box', [0, 6.3, 2.62 + 0.1 * Math.sin(t * 0.7)], [1.12, 2.4, 0.34], c, { rx: 0.10 });
          }
          [0.9, 2.9, 5.1].forEach(function (y, k) { pen.part(f, 'torus', [0, y, 0], [6.3 + k * 0.06, 2.6, 6.3 + k * 0.06], IRON, STEELY); });
          var fl = 0.8 + 0.2 * Math.sin(t * 9);
          pen.part(f, 'cone', [0, 1.4, 0], [2.2, 2.6 * fl, 2.2], '#ff9a2a', LIT);
          pen.part(f, 'sph', [0, 3.0, 0], [4.4, 4.0, 4.4], '#ff8a2a', { m: 'neon', a: 0.18 * fl });
          for (i = 0; i < 5; i++) { var u = frac(t * 0.3 + i / 5); puff(pen, [spec.p[0] + Math.sin(i * 2 + t) * 0.8, spec.p[1] + 7.6 + u * 4, spec.p[2] + Math.cos(i * 2) * 0.8], 1 + u * 2.4, '#d8d0c8', 0.35 * (1 - u)); }
          var M = global.Mannequin, F = folk();
          if (!M || !F) return;
          for (i = 0; i < 2; i++) {
            var a = t * 0.32 + i * PI, R = 4.0, at = [spec.p[0] + Math.sin(a) * R, spec.p[1], spec.p[2] + Math.cos(a) * R];
            var pf = frame(at, a + PI / 2, 1);              // walking round it, the cask on the left
            var hit = Math.pow(Math.max(0, Math.sin(t * 2.4 * PI + i * PI / 2)), 4);
            var o = merge(F.walk(a * R, 0.32), { t: t, hat: 'flatcap', hatColour: ['#5a6a3a', '#7a3a2a'][i], kit: [{ k: 'apron', c: '#c8b890' }], twist: 0.35 });
            o.aimL = [1.5, 1.7 + (1 - hit) * 1.0, 0.5]; o.aimR = [0.4, 1.2, 1.5];
            var fr = person(pen, pf, o, i + 1);
            if (fr) {
              pen.part(fr.hand.l, 'box', [0, 0.5, 0.1], [0.16, 1.4, 0.16], WOOD);
              pen.part(fr.hand.l, 'box', [0.1, 1.2, 0.1], [0.9, 0.5, 0.5], IRON, STEELY);
            }
          }
        }
      };
    });
    /* Two coopers at the blocks, driving hoops onto kegs. */
    Rigs.register('pk_coopers', function (spec) {
      return {
        radius: 36,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0, 1), M = global.Mannequin;
          for (var i = 0; i < 3; i++) {
            var x = (i - 1) * 2.8 + 0.2;
            pen.part(f, 'cyl', [x, 3.6, 0], [1.9, 2.5, 1.9], [WOOD, '#b8824e', WOOD2][i]);
            pen.part(f, 'cyl', [x, 3.6, 0], [2.1, 1.2, 2.1], [WOOD, '#b8824e', WOOD2][i]);
            pen.part(f, 'cyl', [x, 4.4, 0], [2.02, 0.26, 2.02], IRON, STEELY);
            pen.part(f, 'cyl', [x, 2.8, 0], [2.02, 0.26, 2.02], IRON, STEELY);
          }
          if (!M) return;
          [[-2.6, 0], [3.0, 1]].forEach(function (q) {
            var at = child(f, [q[0], 0.9, -1.75], 0, 0, 0), c = frac(t * 1.15 + q[1] * 0.43), h = c < 0.6 ? smooth(c / 0.6) : 1 - smooth((c - 0.6) / 0.16);
            var o = merge(M.idle(t, q[1] * 3), { t: t, hat: q[1] ? 'bandana' : 'flatcap', hatColour: q[1] ? '#c8302a' : '#4a4a52', kit: [{ k: 'apron', c: '#d8c8a0' }], lean: 0.12, nod: 0.3 });
            o.aimR = [-0.5, 1.9 + h * 1.5, 1.5 - h * 0.5]; o.aimL = [0.7, 1.4, 1.5];
            var fr = person(pen, at, o, 3 + q[1]);
            if (fr) {
              pen.part(fr.hand.r, 'box', [0, 0.1, 0.6], [0.16, 0.16, 1.5], WOOD);
              pen.part(fr.hand.r, 'box', [0, 0.05, 1.3], [0.5, 0.9, 0.5], IRON, STEELY);
            }
          });
        }
      };
    });

    // -------------------------------------------------------- the Fuse House
    /* A vat of wax, turning over; a hank of cord let down into it and
       drawn up again, dripping. */
    Rigs.register('pk_vat', function (spec) {
      var seed = spec.seed || 0, c = spec.colour || RED;
      return {
        radius: 26,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 4; i++) {
            var u = frac(t * 0.6 + i / 4 + seed * 0.21), a = i * 2.3 + seed;
            pen.part(frame([spec.p[0] + Math.cos(a) * 0.9, spec.p[1] + u * 0.2, spec.p[2] + Math.sin(a) * 0.9], 0, 1), 'sph', [0, 0, 0], [0.3 + u * 0.5, 0.2 + u * 0.3, 0.3 + u * 0.5], c, { a: 1 - u * 0.6 });
          }
          var y = 2.4 + Math.sin(t * 0.55 + seed * 1.7) * 1.7, top = 5.2;
          pen.rod([spec.p[0], spec.p[1] + top, spec.p[2]], [spec.p[0], spec.p[1] + y + 0.6, spec.p[2]], 0.08, '#d8c8a0');
          pen.part(frame([spec.p[0], spec.p[1] + top, spec.p[2]], 0, 1), 'box', [0, 0, 0.4], [0.3, 0.3, 1.6], DARK);
          for (var k = 0; k < 3; k++) pen.part(frame([spec.p[0], spec.p[1] + y - 0.2 - k * 0.1, spec.p[2]], k * 1.1 + t * 0.2, 1), 'torus', [0, 0, 0], [1.5, 1.4, 0.8], c, { rx: PI / 2 });
        }
      };
    });
    /* A spinner at the great wheel, the cord running off it onto a bobbin. */
    Rigs.register('pk_spinner', function (spec) {
      return {
        radius: 26,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0, 1), g = child(f, [0, 2.9, 2.6], t * 2.4, 0, 0), i;
          for (i = 0; i < 12; i++) pen.part(child(g, [0, 0, 0], i * TAU / 12, 0, 0), 'box', [0, 2.3, 0], [0.24, 0.22, 1.24], '#eda43a');
          for (i = 0; i < 4; i++) pen.part(child(g, [0, 0, 0], i * PI / 4, 0, 0), 'box', [0, 0, 0], [0.14, 4.5, 0.14], WOOD);
          pen.part(f, 'box', [0.4, 1.4, 2.6], [0.24, 2.9, 0.5], DARK); pen.part(f, 'box', [-0.4, 1.4, 2.6], [0.24, 2.9, 0.5], DARK);
          pen.part(f, 'box', [0, 0.5, -1.4], [1.6, 1.0, 1.4], WOOD2);
          pen.rod(point(f, [0, 5.2, 2.6]), point(f, [2.0, 3.0, 0.4]), 0.07, RED); pen.rod(point(f, [0, 0.6, 2.6]), point(f, [2.0, 2.8, 0.4]), 0.07, RED);
          var M = global.Mannequin;
          if (!M) return;
          var o = merge({ t: t, sit: 'chair', seat: 1.0, hat: 'bonnet', hatColour: '#f2e6cc', band: '#d8443a', kit: [{ k: 'apron', c: '#ffffff' }], nod: 0.15 });
          o.aimR = [-0.5, 1.6 + Math.sin(t * 2.4) * 0.4, 1.6]; o.aimL = [0.9, 1.4, 1.4];
          person(pen, child(f, [0, 0, -1.4], 0, 0, 0), o, 0);
        }
      };
    });
    /* Two of them carrying a new length of cord across the terrace between
       them, on tiptoe, in step, there and back. */
    Rigs.register('pk_cordwalk', function (spec) {
      var a = spec.p, b = spec.q || [a[0] + 20, a[1], a[2]], len = Math.hypot(b[0] - a[0], b[2] - a[2]), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
      return {
        radius: len + 20,
        draw: function (pen, t) {
          var F = folk(), M = global.Mannequin;
          if (!pen.near || !M || !F) return;
          var gap = 9, span = len - gap, cyc = frac(t * 2.4 / (span * 2)) * 2, back = cyc > 1, d = (back ? 2 - cyc : cyc) * span;
          var hands = [];
          for (var i = 0; i < 2; i++) {
            var k = (d + i * gap) / len, at = [lerp(a[0], b[0], k), a[1] + 0.35, lerp(a[2], b[2], k)];
            var f = frame(at, yaw + (back ? PI : 0), 1);
            var o = merge(F.walk(d + i, 0.34), { t: t, hat: ['cap', 'bonnet'][i], hatColour: ['#2a62d0', '#f0b8a0'][i], bob: 0.12 * Math.abs(Math.sin(d)), nod: 0.05 });
            o.aimR = [-1.0, 2.6, 0.7]; o.aimL = [1.0, 0.7, 0.8];
            var fr = person(pen, f, o, 1 + i * 2);
            if (fr) hands.push(fr.hand.r.p);
          }
          if (hands.length < 2) return;
          var prev = null;
          for (var s = 0; s <= 8; s++) {
            var u = s / 8, q = mix3(hands[0], hands[1], u);
            q[1] -= Math.sin(u * PI) * (1.7 + Math.sin(t * 3 + u * 5) * 0.2);
            if (prev) pen.rod(prev, q, 0.24, s % 2 ? CORDS[1] : '#5a8af0');
            prev = q;
          }
        }
      };
    });

    // ---------------------------------------------------------- the kilns
    /* The charcoal burners: one raking, one asleep on a shovel. */
    Rigs.register('pk_colliers', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!pen.near || !M) return;
          var f = frame(spec.p, 0.4, 1), rake = Math.sin(t * 1.5);
          var o = merge(M.idle(t, 2), { t: t, hat: 'flatcap', hatColour: '#2a2630', kit: [{ k: 'neckerchief', c: RED }], lean: 0.2 + rake * 0.1, nod: 0.25 });
          o.aimR = [-0.5, 1.4, 1.6 + rake * 0.3]; o.aimL = [0.5, 0.9, 1.7 + rake * 0.3];
          var fr = person(pen, f, o, 0);
          if (fr) {
            var tip = point(f, [0, 0.2, 5.0 + rake * 0.9]);
            pen.rod(point(f, [0, 3.2, 0.9 + rake * 0.3]), tip, 0.16, WOOD);
            pen.part(frame(tip, 0.4, 1), 'box', [0, 0, 0], [1.6, 0.4, 0.3], IRON, STEELY);
          }
          var g = child(f, [6.5, 0, -1.5], 0, -0.9, 0), doze = Math.sin(t * 0.9) * 0.06, wake = sinceBoom(t) < 6;
          var o2 = wake ? merge(M.cheer(t, 3), { t: t, hat: 'straw' }) : merge({ t: t, hat: 'straw', lean: 0.16 + doze, nod: 0.6 + doze, aimR: [-0.3, 1.7, 1.2], aimL: [0.3, 1.7, 1.2] });
          person(pen, g, o2, 4);
          if (!wake) {
            pen.rod(point(g, [0, 4.0, 1.4]), point(g, [0, 0, 1.9]), 0.18, WOOD); pen.part(g, 'box', [0, 0.5, 1.9], [1.1, 1.3, 0.14], IRON, STEELY);
            for (var i = 0; i < 3; i++) { var u = frac(t * 0.35 + i / 3); pen.part(frame(point(g, [0.8 + u, 5.8 + u * 2.4, 0]), 0, 1), 'box', [0, 0, 0], [0.3 + u * 0.3, 0.08, 0.08], CREAM, { a: 1 - u, rz: 0.0 }); }
          }
        }
      };
    });
    Rigs.register('pk_ash', function (spec) {
      var R = spec.r || 20;
      return {
        radius: R + 20,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 22; i++) {
            var u = frac(t * 0.07 + hash(i)), a = hash(i * 3.7) * TAU, r = Math.sqrt(hash(i * 9.1)) * R, hot = i % 3 === 0;
            pen.part(frame([spec.p[0] + Math.cos(a) * r + u * 8 + Math.sin(t + i) * 0.8, spec.p[1] - 4 + u * 18, spec.p[2] + Math.sin(a) * r], t + i, 1), 'box', [0, 0, 0],
                     [0.18, 0.06, 0.18], hot ? '#ff9a3a' : '#6a6470', { a: 1 - u, rx: t * 2 + i, m: hot ? 'neon' : undefined });
          }
        }
      };
    });

    // ----------------------------------------------------- overhead, the wharf
    /* The overseer's rope railway: an endless rope over the pylons, buckets
       of powder going out along one side of it and home along the other.
       One has a passenger.  One has a goat. */
    Rigs.register('pk_ropeway', function (spec) {
      var stops = spec.stops_path || [], gap = (spec.gap || 4.8) / 2, SAG = 2.2, loop = [], i, k;
      var span = function (a, b, off, rev) {
        for (var s = 0; s < 6; s++) {
          var u = s / 6, uu = rev ? 1 - u : u, q = mix3(a, b, uu);
          loop.push([q[0], q[1] - Math.sin(uu * PI) * SAG, q[2] + off]);
        }
      };
      for (i = 0; i < stops.length - 1; i++) span(stops[i], stops[i + 1], gap, false);
      if (stops.length) loop.push([stops[stops.length - 1][0], stops[stops.length - 1][1], stops[stops.length - 1][2] + gap]);
      for (i = stops.length - 2; i >= 0; i--) span(stops[i], stops[i + 1], -gap, true);
      if (stops.length) { loop.push([stops[0][0], stops[0][1], stops[0][2] - gap]); loop.push(loop[0].slice()); }
      var L = measure(loop), total = L[L.length - 1] || 1, N = 11, goat = null;
      return {
        radius: 150,
        draw: function (pen, t) {
          for (k = 0; k < loop.length - 1; k++) pen.rod(loop[k], loop[k + 1], 0.2, '#4a3a2c');
          for (k = 0; k < N; k++) {
            var q = along(loop, L, frac(k / N + t * 4.2 / total) * total), sw = Math.sin(t * 1.4 + k * 1.9) * 0.08;
            var f = child(frame(q.p, q.yaw, 1), [0, 0, 0], sw * 0.6, 0, sw);
            pen.part(f, 'cyl', [0, 0.1, 0], [0.9, 0.3, 0.9], IRON, { rz: PI / 2, m: 'metal' });
            pen.part(f, 'box', [0, -1.6, 0], [0.16, 3.2, 0.16], IRON);
            pen.part(f, 'box', [0, -3.1, 0], [0.24, 0.2, 3.0], IRON);
            var c = ['#d8443a', '#2a62d0', '#eda43a'][k % 3];
            pen.part(f, 'box', [0, -4.4, 0], [2.7, 1.9, 2.9], c); pen.part(f, 'box', [0, -3.5, 0], [3.0, 0.3, 3.2], CREAM);
            if (k === 2 && global.Mannequin && pen.near) {
              person(pen, child(f, [0, -5.2, 0], 0, 0, 0), merge(global.Mannequin.wave(t, -1), { t: t, hat: 'boater', band: RED, turn: Math.sin(t * 0.5) * 0.8 }), null);
            } else if (k === 7 && global.Fauna) {
              var F = global.Fauna;
              if (!goat) goat = { A: F.quad('goat', 31, { scale: 0.8 }), S: F.state([0, 0, 0], 0, 31) };
              var g = point(f, [0, -5.6, 0]);
              goat.S.yaw = q.yaw; pen.blocks = true;
              F.drive(goat.A, goat.S, g, 1 / 60, t, { alert: 0.4 }); goat.S.yaw = q.yaw;
              F.draw(pen, goat.A, goat.S, t, 1); pen.blocks = false;
            } else {
              pen.part(f, 'cyl', [-0.65, -3.2, -0.6], [1.2, 1.4, 1.2], WOOD); pen.part(f, 'cyl', [0.65, -3.2, 0.1], [1.2, 1.4, 1.2], '#b8824e'); pen.part(f, 'cyl', [-0.4, -3.2, 0.8], [1.1, 1.4, 1.1], WOOD2);
            }
          }
        }
      };
    });
    /* The wharf's crane, letting a net of kegs down and taking it up. */
    Rigs.register('pk_crane', function (spec) {
      var drop = spec.drop || 10, seed = spec.seed || 0;
      return {
        radius: 34,
        draw: function (pen, t) {
          var c = frac(t * 0.045 + seed * 0.37), up = c < 0.4 ? 1 - smooth(c / 0.4) : (c < 0.5 ? 0 : (c < 0.9 ? smooth((c - 0.5) / 0.4) : 1));
          var y = spec.p[1] - drop + up * (drop - 3.4);
          pen.rod(spec.p, [spec.p[0], y + 3.4, spec.p[2]], 0.16, '#d8b880');
          var f = child(frame([spec.p[0], y, spec.p[2]], t * 0.25, 1), [0, 0, 0], Math.sin(t * 1.3) * 0.04, 0, 0);
          pen.part(f, 'box', [0, 3.3, 0], [0.4, 0.5, 0.4], IRON, STEELY);
          for (var i = 0; i < 4; i++) { var a = i * PI / 2 + PI / 4; pen.rod(point(f, [0, 3.2, 0]), point(f, [Math.cos(a) * 1.6, 0.4, Math.sin(a) * 1.6]), 0.09, '#d8b880'); }
          pen.part(f, 'box', [0, 0.2, 0], [3.2, 0.24, 3.2], DARK);
          for (var k = 0; k < 4; k++) pen.part(f, 'cyl', [(k % 2 - 0.5) * 1.4, 1.2, (k > 1 ? 0.7 : -0.7)], [1.3, 1.7, 1.3], [WOOD, '#b8824e'][k % 2]);
        }
      };
    });

    // ------------------------------------------------------------- the range
    /* Out at sea, a raft with a target on it that nobody has ever hit, and
       somebody sunbathing beside it who has stopped looking up -- except to
       hold up a card with the score. */
    var barge = function (pen, p, t, seed, since, crew) {
      var bob = Math.sin(t * 0.9 + seed) * 0.4, f = child(frame([p[0], p[1] + 0.3 + bob, p[2]], PI, 1), [0, 0, 0], Math.sin(t * 0.7 + seed) * 0.04, 0, Math.sin(t * 0.8 + seed * 2) * 0.05), i;
      for (i = 0; i < 5; i++) pen.part(f, 'box', [-6 + i * 3, 0, 0], [2.8, 1.2, 9], i % 2 ? WOOD : '#b8824e');
      for (i = -1; i <= 1; i += 2) pen.part(f, 'box', [i * 3.6, 5, -2.4], [0.5, 9.4, 0.5], DARK);
      pen.part(f, 'box', [0, 6.4, -2.1], [9.4, 9.4, 0.4], CREAM, { dec: 'pk_bullseye' });
      pen.part(f, 'cyl', [-5.4, 4.4, 1.4], [0.24, 7.6, 0.24], CREAM);
      pen.part(f, 'cone', [-5.4, 8.6, 1.4], [6.4, 1.8, 6.4], crew);
      pen.part(f, 'box', [-4.6, 1.3, 1.8], [3.0, 0.3, 5.0], '#eda43a');
      var M = global.Mannequin;
      if (!M) return;
      var g = child(f, [-4.6, 1.5, 3.9], 0, PI, 0), score = since > 1.5 && since < 5;
      var fr = person(pen, child(g, [0, 0.1, 0], -1.25, 0, 0), { t: t, kit: ['sunnies'], hat: null, aimL: score ? [0.3, 4.2, 1.0] : [1.5, 0.6, 0.3], aimR: [-1.4, 0.4, 0.3] }, 2);
      if (fr && score) {
        pen.part(frame(point(fr.hand.l, [0, 0.9, 0]), PI, 1), 'box', [0, 0, 0], [1.9, 2.0, 0.12], CREAM, { dec: 't~0~#fff6e2~#d8302a~1.0' });
      }
    };
    var shellArc = function (a, b, u, h) { var p = mix3(a, b, u); p[1] += Math.sin(u * PI) * h; return p; };
    var splash = function (pen, p, e) {
      if (e < 0 || e > 2.6) return;
      for (var i = 0; i < 12; i++) {
        var a = i * TAU / 12, r = 2 + e * 5, y = Math.max(0, 16 * e - 14 * e * e) * (0.6 + hash(i) * 0.6);
        puff(pen, [p[0] + Math.cos(a) * r, p[1] + y, p[2] + Math.sin(a) * r], 2.6, '#eaf8ff', 0.8 * (1 - e / 2.6));
      }
      pen.part(frame([p[0], p[1] + Math.max(0, 14 - Math.pow(e * 3.4 - 2.4, 2) * 2), p[2]], 0, 1), 'cone', [0, 0, 0], [4.5, 18, 4.5], '#dff4ff', { a: 0.6 * (1 - e / 2.6) });
      pen.part(frame([p[0], p[1] + 0.2, p[2]], 0, 1), 'torus', [0, 0, 0], [8 + e * 22, 1.6, 8 + e * 22], '#ffffff', { a: 0.6 * (1 - e / 2.6) });
    };
    /* What the two guns have in common: the crew, the firing, the shell that
       goes wide.  ``cyc`` seconds to a shot, ``body`` draws the gun at a
       given recoil. */
    var gun = function (spec, ctx, o) {
      var seed = spec.seed || 0, len = spec.length || 29, n0 = -1, st = {}, far = spec.barge_p || [spec.p[0], -1, spec.p[2] + 110];
      return {
        radius: 170,
        update: function (dt, t) {
          var n = Math.floor((t + seed * 7) / o.cyc);
          if (n !== n0) {
            if (n0 >= 0) {
              if (near(ctx, spec.p, 190) && ctx.sound) ctx.sound(o.sound, [spec.p[0], spec.p[1], spec.p[2] + len], 0.9);
              st.splash = false;
            }
            n0 = n;
          }
          var c = (t + seed * 7) - n * o.cyc;
          if (!st.splash && c > o.fly) { st.splash = true; if (near(ctx, far, 190) && ctx.sound) ctx.sound('pb_powderkeg_splash', far, 0.7); }
        },
        draw: function (pen, t) {
          var T0 = t + seed * 7, n = Math.floor(T0 / o.cyc), c = T0 - n * o.cyc, i;
          var kick = c < 0.12 ? c / 0.12 : Math.max(0, 1 - (c - 0.12) / 3.2), jolt = -4.0 * smooth(kick);
          o.body(pen, frame([spec.p[0], spec.p[1], spec.p[2] + jolt], 0, 1), t, c, len);
          var mz = [spec.p[0], spec.p[1], spec.p[2] + len + 1];
          var wide = [(hash(n * 3.1 + seed) < 0.5 ? -1 : 1) * (11 + hash(n * 1.7) * 16), 0, (hash(n * 5.3) - 0.5) * 34];
          var to = [far[0] + wide[0], -1, far[2] + wide[2]];
          o.shot(pen, mz, to, t, c, n);
          for (i = 0; i < 12; i++) {                           // the smoke rolling out over the water
            var u = clamp(c / 6, 0, 1), d = 3 + Math.sqrt(u) * (12 + i * 2.2);
            if (c < 6) puff(pen, [mz[0] + (hash(i + n) - 0.5) * (3 + u * 14), mz[1] + (hash(i * 3 + n) - 0.3) * 3 + u * 7, mz[2] + d], 3.4 + u * 9 + hash(i) * 2, i % 2 ? '#f2f0ea' : '#d8d4cc', 0.62 * (1 - u));
          }
          splash(pen, to, c - o.fly);
          barge(pen, far, t, seed, c - o.fly, seed % 2 ? RED : BLUE);
          // the crew: one with the slow-match, one with both hands over the ears
          var M = global.Mannequin, F = folk();
          if (!M || !F || !pen.near) return;
          var left = o.cyc - c, bang = c < 1.2 || left < 2.2, back = clamp(1 - left / 2.6, 0, 1), y = spec.p[1] - 6.8;
          var gx = spec.p[0] - 5.0, gz = spec.p[2] - 2.6 + (c < 2 ? -smooth(1 - c / 2) * 0 : 0);
          var gf = frame([gx + back * 0.8, y, gz], PI / 2 - 0.35, 1);
          var go = merge(M.idle(t, seed), { t: t, hat: 'hardhat', hatColour: '#ffd23a' });
          if (bang) { go.aimR = [-0.3, 2.4, 1.9]; go.aimL = [0.85, 2.72, 0.1]; go.turn = 0.7; go.lean = -0.08; } else { go.aimR = [-0.8, 0.8, 1.2]; }
          var fr = person(pen, gf, go, 1);
          if (fr) {
            pen.part(fr.hand.r, 'box', [0, 0.3, 1.2], [0.14, 0.14, 3.4], WOOD);
            pen.part(fr.hand.r, 'sph', [0, 0.3, 2.9], [0.4, 0.4, 0.4], '#ff8a2a', LIT);
          }
          var eo = merge(M.idle(t, seed + 5), { t: t, hat: 'hardhat', hatColour: seed % 2 ? '#d8443a' : '#2a62d0' });
          if (bang) { eo.aimL = [0.85, 2.72, 0.05]; eo.aimR = [-0.85, 2.72, 0.05]; eo.nod = 0.35; eo.lean = 0.18; } else eo = merge(eo, M.talk(t, seed, 1));
          person(pen, frame([spec.p[0] + 5.4, y, spec.p[2] - 3.4], -0.7, 1), eo, 2);
        }
      };
    };
    var wheels = function (pen, f, zs, d, roll) {
      zs.forEach(function (z) {
        for (var e = -1; e <= 1; e += 2) {
          var g = child(f, [e * 3.7, d / 2 - 5.9, z], roll, 0, 0);
          pen.part(g, 'cyl', [0, 0, 0], [d, 0.7, d], WOOD2, { rz: PI / 2 });
          pen.part(g, 'cyl', [e * 0.1, 0, 0], [d * 0.8, 0.76, d * 0.8], WOOD, { rz: PI / 2 });
          pen.part(g, 'cyl', [e * 0.3, 0, 0], [1.3, 0.8, 1.3], GOLD, { rz: PI / 2, m: 'metal' });
          for (var k = 0; k < 4; k++) pen.part(child(g, [e * 0.42, 0, 0], k * PI / 4, 0, 0), 'box', [0, 0, 0], [0.1, d * 0.8, 0.4], DARK);
        }
      });
    };
    /* Old Grumble: one barrel, twenty-nine units of it, with a face painted
       round the muzzle.  It is not happy. */
    Rigs.register('pk_grumble', function (spec, ctx) {
      return gun(spec, ctx, {
        cyc: 17, fly: 3.6, sound: 'pb_powderkeg_gun',
        body: function (pen, f, t, c, len) {
          var cy = function (z0, z1, d, col, o) { pen.part(f, 'cyl', [0, 0, (z0 + z1) / 2], [d, z1 - z0, d], col, Rigs && merge({ rx: PI / 2 }, o || STEELY)); };
          for (var e = -1; e <= 1; e += 2) {
            pen.part(f, 'box', [e * 2.75, -2.6, 8.6], [0.9, 4.6, 12.4], WOOD); pen.part(f, 'box', [e * 2.75, -4.4, 4.2], [0.9, 2.2, 5.6], WOOD2);
            pen.part(f, 'cyl', [e * 2.9, 0, 10.4], [2.0, 1.0, 2.0], IRON, { rz: PI / 2, m: 'metal' });
          }
          pen.part(f, 'box', [0, -3.6, 5.6], [5.4, 0.7, 3.0], DARK);
          wheels(pen, f, [4.6, 12.6], 4.6, f.p[2] * 0.4);
          cy(0, 7, 5.8, '#2c2c36'); cy(7, 15, 5.3, '#30303c'); cy(15, 23, 4.8, '#2c2c36'); cy(23, len - 1.6, 4.4, '#30303c');
          cy(len - 1.8, len, 5.5, '#26262e'); cy(len, len + 0.12, 3.5, '#0c0c10', {});
          [0.4, 6.8, 14.8, 22.8].forEach(function (z, k) { cy(z, z + 0.7, 6.2 - k * 0.42, GOLD); });
          pen.part(f, 'sph', [0, 0, -1.4], [2.6, 2.6, 2.6], '#26262e', STEELY); pen.part(f, 'cyl', [0, 0, -0.4], [3.6, 1.0, 3.6], GOLD, { rx: PI / 2, m: 'metal' });
          // the face
          var cross = c < 1.4 ? 1 : 0.5 + 0.2 * Math.sin(t * 0.8);
          for (e = -1; e <= 1; e += 2) {
            pen.part(f, 'sph', [e * 1.35, 2.35, len - 1.2], [1.7, 1.7, 1.2], '#fff6e2');
            pen.part(f, 'sph', [e * 1.25, 2.3, len - 0.7], [0.75, 0.75, 0.6], '#1a1a20');
            pen.part(f, 'box', [e * 1.35, 3.15 + cross * 0.0, len - 0.7], [2.1, 0.55, 0.7], '#e23a2a', { rz: e * cross * 0.7 });
          }
          for (var k = -2; k <= 2; k++) pen.part(f, 'cone', [k * 0.72, -1.55 + Math.abs(k) * 0.16, len + 0.1], [0.6, 0.9, 0.4], '#fff6e2');
          if (c > 14 && c < 17) { var u = (c - 14) / 3; pen.part(f, 'sph', [0, 3.0, 1.6 + Math.sin(t * 40) * 0.05], [0.4 + u * 0.4, 0.4 + u * 0.4, 0.4 + u * 0.4], '#ffd23a', LIT); puff(pen, point(f, [0, 3.6 + frac(t * 2) * 1.4, 1.6]), 0.8, '#e8e4dc', 0.6); }
        },
        shot: function (pen, mz, to, t, c, n) {
          if (c < 0.16) pen.part(frame(mz, 0, 1), 'sph', [0, 0, 1.5], [9, 9, 11], '#ffd060', { m: 'neon', a: 1 - c / 0.2 });
          if (c < 0.5) pen.part(frame(mz, 0, 1), 'torus', [0, 0, c * 22], [5 + c * 16, 3, 5 + c * 16], '#f6f2ea', { rx: PI / 2, a: 0.7 * (1 - c * 2) });
          if (c < 3.6) { var p = shellArc(mz, to, c / 3.6, 40); pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [3.2, 3.2, 3.2], '#1e1e26', STEELY); for (var i = 1; i < 6; i++) if (c / 3.6 - i * 0.012 > 0) puff(pen, shellArc(mz, to, c / 3.6 - i * 0.012, 40), 1.6, '#c8c4bc', 0.4 - i * 0.06); }
        }
      });
    });
    /* The Argument: nine barrels in a square frame.  It always has the last
       word, and the eight before it. */
    Rigs.register('pk_argument', function (spec, ctx) {
      return gun(spec, ctx, {
        cyc: 15, fly: 3.9, sound: 'pb_powderkeg_volley',
        body: function (pen, f, t, c, len) {
          for (var e = -1; e <= 1; e += 2) {
            pen.part(f, 'box', [e * 2.85, -2.4, 8.6], [0.8, 5.0, 12.4], '#d8443a'); pen.part(f, 'box', [e * 2.85, 0.2, 8.6], [0.9, 0.6, 12.8], GOLD, STEELY);
          }
          pen.part(f, 'box', [0, -3.6, 5.6], [5.4, 0.7, 3.0], DARK);
          wheels(pen, f, [4.6, 12.6], 4.6, f.p[2] * 0.4);
          for (var j = 0; j < 3; j++) {
            for (var i = 0; i < 3; i++) {
              var k = j * 3 + i, x = (i - 1) * 1.72, y = (j - 1) * 1.62, own = c - k * 0.17, back = own > 0 && own < 1 ? -1.4 * Math.exp(-own * 6) : 0;
              pen.part(f, 'cyl', [x, y, len / 2 + back], [1.5, len, 1.5], k % 2 ? '#c89a4a' : '#b8863a', { rx: PI / 2, m: 'metal' });
              pen.part(f, 'cyl', [x, y, len + back - 0.3], [1.74, 0.8, 1.74], '#8a6424', { rx: PI / 2, m: 'metal' });
              pen.part(f, 'cyl', [x, y, len + back + 0.14], [1.0, 0.1, 1.0], '#120e0a', { rx: PI / 2 });
              if (own > 0 && own < 0.14) pen.part(f, 'sph', [x, y, len + 1.6], [3.4, 3.4, 5], '#ffd060', { m: 'neon', a: 1 - own / 0.16 });
            }
          }
          [2.4, 10.5, 19, 26].forEach(function (z) { pen.part(f, 'box', [0, 0, z], [5.6, 5.4, 0.7], IRON, STEELY); });
          pen.part(f, 'box', [0, 0, 0.6], [5.4, 5.2, 1.6], '#2c2c36', STEELY);
          pen.part(child(f, [3.3, 0.4, 0.4], t * 0.4, 0, 0), 'cyl', [0, 0, 0], [2.4, 0.4, 2.4], GOLD, { rz: PI / 2, m: 'metal' });
        },
        shot: function (pen, mz, to, t, c, n) {
          for (var k = 0; k < 9; k++) {
            var own = c - k * 0.17;
            if (own < 0 || own > 3.7) continue;
            var q = [to[0] + (hash(k + n) - 0.5) * 16, to[1], to[2] + (hash(k * 5 + n) - 0.5) * 16], p = shellArc([mz[0] + (k % 3 - 1) * 1.7, mz[1] + (Math.floor(k / 3) - 1) * 1.6, mz[2]], q, own / 3.7, 32 + k * 1.6);
            pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [1.3, 1.3, 1.3], '#1e1e26', STEELY);
            puff(pen, shellArc(mz, q, Math.max(0, own / 3.7 - 0.02), 32 + k * 1.6), 1.0, '#c8c4bc', 0.35);
          }
        }
      });
    });
    /* A volunteer going over: a tin hat, a wave, and out to sea, where there
       is a splash and, presently, another wave. */
    Rigs.register('pk_volunteer', function (spec, ctx) {
      var CYC = 27, FLY = 3.7, n0 = -1, at = spec.p, to = spec.down_p || [0, -1, 168];
      return {
        radius: 150,
        update: function (dt, t) {
          var n = Math.floor(t / CYC);
          if (n !== n0) { n0 = n; if (near(ctx, at, 130) && ctx.sound) ctx.sound('pb_powderkeg_mortar', at, 0.8); }
        },
        draw: function (pen, t) {
          var c = t - Math.floor(t / CYC) * CYC, f = frame(at, 0, 1), M = global.Mannequin;
          var g = child(f, [0, 1.6, 0], 0.62, 0, 0);          // the little mortar, tipped out to sea
          pen.part(f, 'box', [0, 0.6, 0], [3.8, 1.2, 4.2], DARK);
          pen.part(g, 'cyl', [0, 0.9, 0], [3.2, 3.8, 3.2], '#2c2c36', STEELY); pen.part(g, 'cyl', [0, 2.6, 0], [3.8, 0.7, 3.8], GOLD, STEELY); pen.part(g, 'cyl', [0, 2.98, 0], [2.6, 0.1, 2.6], '#0c0c10');
          if (!M) return;
          var mouth = point(g, [0, 2.6, 0]), o = { t: t, hat: 'hardhat', hatColour: '#ffd23a' };
          if (c > CYC - 9) {                                 // getting in, waving to everybody
            var up = clamp((c - CYC + 9) / 2, 0, 1), left = CYC - c;
            var q = merge(M.wave(t, -1), o, { la: left < 1.6 ? -2.6 : 0.1, turn: Math.sin(t * 0.9) * 0.7 });
            person(pen, child(g, [0, -3.0 + up * 2.0, 0], 0, PI, 0), q, 1);
            if (left < 3) pen.part(child(f, [1.7, 1.0, -1.4], 0, 0, 0), 'sph', [0, Math.sin(t * 30) * 0.1, 0], [0.5, 0.5, 0.5], '#ffd23a', LIT);
          } else if (c < FLY) {
            var u = c / FLY, p = shellArc(mouth, to, u, 46), p2 = shellArc(mouth, to, Math.min(1, u + 0.01), 46);
            var ff = child(frame(p, Math.atan2(p2[0] - p[0], p2[2] - p[2]), 1), [0, 0, 0], PI / 2 - Math.atan2(p2[1] - p[1], Math.hypot(p2[0] - p[0], p2[2] - p[2])), 0, Math.sin(t * 3) * 0.2);
            person(pen, child(ff, [0, -3, 0], 0, 0, 0), merge(o, { la: -3.0, ra: -3.0, lx: 0.2, rx: 0.2, spread: 0.12, ll: Math.sin(t * 14) * 0.25, rl: -Math.sin(t * 14) * 0.25 }), 1);
            for (var i = 1; i < 9; i++) if (u - i * 0.018 > 0) puff(pen, shellArc(mouth, to, u - i * 0.018, 46), 1.4 + i * 0.35, '#eceae4', 0.5 - i * 0.05);
            if (c < 0.2) pen.part(frame(mouth, 0, 1), 'sph', [0, 0, 0], [6, 6, 6], '#ffd060', { m: 'neon', a: 1 - c / 0.2 });
          } else {
            splash(pen, to, c - FLY);
            if (c > FLY + 2.2 && c < FLY + 11) {
              var bob = Math.sin(t * 2) * 0.3 - 3.4 - Math.max(0, c - FLY - 10) * 3;
              person(pen, frame([to[0], to[1] + bob, to[2]], PI, 1), merge(M.wave(t * 0.8, 1), o), null);
              pen.part(frame([to[0], to[1] + 0.1, to[2]], 0, 1), 'torus', [0, 0, 0], [4, 1.2, 4], '#ffffff', { a: 0.5 });
            }
          }
          for (var s = 0; s < 6; s++) { var v = clamp(c / 4, 0, 1); if (c < 4) puff(pen, [mouth[0] + (hash(s) - 0.5) * 4 * (1 + v), mouth[1] + 1 + v * 6, mouth[2] + (hash(s * 3) - 0.3) * 6 * v], 2 + v * 5, '#e8e4dc', 0.6 * (1 - v)); }
        }
      };
    });
    /* The volunteers' own mortars: a wisp of slow-match by each, and when one
       has somebody in it (PKFuse.mortar) it shakes, fizzes and goes. */
    Rigs.register('pk_mortars', function (spec) {
      var bowls = spec.bowls || [];
      return {
        radius: 130,
        draw: function (pen, t) {
          bowls.forEach(function (m, i) {
            var p = [m[0], m[1], m[2]], M = (FUSE.mortar || {})[i] || {}, load = M.load ? t - M.load : 99, shot = M.shot ? t - M.shot : 99;
            var pulse = 0.5 + 0.5 * Math.sin(t * 3 + i);
            pen.part(frame([p[0], p[1] + 0.18, p[2]], 0, 1), 'torus', [0, 0, 0], [5.0, 0.8, 5.0], '#ffb52a', { m: 'neon', a: 0.35 + 0.35 * pulse });
            for (var k = 0; k < 3; k++) {                      // chevrons: up and out of here
              var u = frac(t * 0.7 + k / 3), s = 1 - u * 0.4;
              pen.part(frame([p[0], p[1] + 1.0 + u * 7, p[2]], 0, 1), 'torus', [0, 0, 0], [3.4 * s, 0.5, 3.4 * s], '#ffd86a', { m: 'neon', a: 0.55 * (1 - u) });
            }
            if (load < 1.1) {
              var sp = [p[0] + 3.4, p[1] + 3.6 - load * 2.6, p[2] - 3.4];
              pen.part(frame(sp, t * 9, 1), 'box', [0, 0, 0], [0.8, 0.8, 0.8], '#fff2b0', LIT);
              for (var q = 0; q < 5; q++) { var v = frac(t * 5 + q / 5), a = q * 2.4 + t; pen.part(frame([sp[0] + Math.cos(a) * v * 1.4, sp[1] + v * 1.2, sp[2] + Math.sin(a) * v * 1.4], 0, 1), 'box', [0, 0, 0], [0.18, 0.18, 0.18], '#ff9a2a', { m: 'neon', a: 1 - v }); }
            }
            if (shot < 3) {
              if (shot < 0.18) pen.part(frame([p[0], p[1] + 4, p[2]], 0, 1), 'sph', [0, 0, 0], [10, 10, 10], '#ffd060', { m: 'neon', a: 1 - shot / 0.2 });
              for (var r = 0; r < 9; r++) { var w = clamp(shot / 3, 0, 1), b = r * TAU / 9; puff(pen, [p[0] + Math.cos(b) * (1.6 + w * 6), p[1] + 2.6 + w * 6 + hash(r) * 2, p[2] + Math.sin(b) * (1.6 + w * 6)], 2.6 + w * 5, r % 2 ? '#f2f0ea' : '#d2cec6', 0.7 * (1 - w)); }
            }
          });
        }
      };
    });

    // -------------------------------------------------------------- the bank
    Rigs.register('pk_brazier', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 24,
        draw: function (pen, t) {
          for (var i = 0; i < 5; i++) {
            var u = frac(t * 1.3 + i / 5 + seed * 0.3), s = (1 - u) * 1.7;
            pen.part(frame([spec.p[0] + Math.sin(t * 5 + i * 2 + seed) * 0.3, spec.p[1] + 0.3 + u * 3.0, spec.p[2] + Math.cos(t * 4 + i) * 0.25], t * 2 + i, 1), 'box', [0, 0, 0], [s, s * 1.3, s], ['#fff2b0', '#ffc23a', '#ff8a1e', '#ff5a1a'][Math.min(3, Math.floor(u * 4))], { m: 'neon', a: 0.95 - u * 0.5, rz: 0.6 });
          }
        }
      };
    });
    Rigs.register('pk_glitter', function (spec) {
      var R = spec.r || 8, seed = spec.seed || 0;
      return {
        radius: R + 14,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 16; i++) {
            var u = frac(t * 0.8 + hash(i + seed)), n = Math.floor(t * 0.8 + hash(i + seed)), s = Math.sin(u * PI);
            var x = (hash(i * 3 + n * 1.3 + seed) - 0.5) * 2 * R, z = (hash(i * 7 + n * 2.1) - 0.5) * 2 * R * 0.9, h = 3.4 - (Math.abs(x) + Math.abs(z)) * 0.32;
            var f = frame([spec.p[0] + x, spec.p[1] + h, spec.p[2] + z], 0.7, 1);
            pen.part(f, 'box', [0, 0, 0], [0.12, 1.5 * s, 0.12], '#fff6c8', LIT); pen.part(f, 'box', [0, 0, 0], [1.1 * s, 0.12, 0.12], '#fff6c8', LIT);
          }
        }
      };
    });
    /* A lit end, fizzing. */
    Rigs.register('pk_glint', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 14,
        draw: function (pen, t) {
          var s = 0.55 + 0.25 * Math.sin(t * 17 + seed) + 0.15 * Math.sin(t * 31 + seed * 2), f = frame(spec.p, t * 4 + seed, 1);
          pen.part(f, 'box', [0, 0, 0], [s, s, s], '#fff2b0', { m: 'neon', rx: 0.7 }); pen.part(f, 'sph', [0, 0, 0], [s * 2, s * 2, s * 2], '#ff9a2a', { m: 'neon', a: 0.35 });
          if (!pen.near) return;
          for (var i = 0; i < 4; i++) { var u = frac(t * 2.2 + i / 4 + seed * 0.13), a = i * 1.9 + Math.floor(t * 2.2 + i / 4) * 2.4; pen.part(frame([spec.p[0] + Math.cos(a) * u * 1.3, spec.p[1] + u * 1.1 - u * u * 1.4, spec.p[2] + Math.sin(a) * u * 1.3], 0, 1), 'box', [0, 0, 0], [0.13, 0.13, 0.13], '#ffc23a', { m: 'neon', a: 1 - u }); }
        }
      };
    });

    // --------------------------------------------------------- the cathedral
    /* The organist, in slippers, at a console with too many pedals; every
       pipe puffs on its own note.  When the bank goes up they play the big
       chord. */
    Rigs.register('pk_organ', function (spec, ctx) {
      var pipes = spec.pipes_path || [], st = {}, boomed = 0;
      return {
        radius: 50,
        update: function (dt, t) {
          say(ctx, st, 'at', 13, t, 'pb_powderkeg_organ', spec.p, 0.5, 62);
          if (FUSE.boom && FUSE.boom !== boomed) { boomed = FUSE.boom; if (near(ctx, spec.p, 90) && ctx.sound) ctx.sound('pb_powderkeg_chord', spec.p, 0.9); }
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          var M = global.Mannequin, wild = sinceBoom(t) < 8, beat = t * (wild ? 9 : 3.2), f = frame(spec.p, 0, 1);
          for (var k = 0; k < 9; k++) pen.part(f, 'box', [(k - 4) * 0.46, 1.02, 1.95], [0.36, 0.12, 0.9], k % 2 ? '#2a2a32' : '#ffffff');
          for (var i = 0; i < pipes.length; i++) {
            var u = frac(beat * 0.25 + i * 0.37), p = pipes[i];
            if ((i * 5 + Math.floor(beat * 0.25 + i * 0.37)) % 3 === 0) puff(pen, [p[0], p[1] + u * 2.4, p[2] - u], 0.5 + u * 1.2, CRYST[i % 5], 0.7 * (1 - u));
          }
          if (!M) return;
          var o = { t: t, sit: 'chair', seat: 0.0, hat: 'tophat', hatColour: '#2a2a32', band: '#d8443a', lean: 0.1 + Math.sin(beat * 0.5) * 0.12, sway: Math.sin(beat * 0.25) * 0.12, nod: Math.sin(beat) * 0.12 };
          o.aimR = [-0.9 + Math.sin(beat * 0.7) * 0.6, 1.5 + Math.max(0, Math.sin(beat * 2)) * (wild ? 1.4 : 0.4), 1.9]; o.aimL = [0.9 + Math.sin(beat * 0.6 + 1) * 0.6, 1.5 + Math.max(0, Math.sin(beat * 2 + 2)) * (wild ? 1.4 : 0.4), 1.9];
          person(pen, child(f, [0, -1.2, 0], 0, 0, 0), merge(o, { seat: 1.2 }), 3);
        }
      };
    });
    var CRYST = ['#6ad8ff', '#ff9ad0', '#ffd86a', '#8af0b8', '#b8a0ff'];
    /* A wheel of safety lamps on chains over the crossing, turning a little. */
    Rigs.register('pk_chandelier', function (spec) {
      var D = spec.drop || 5;
      return {
        radius: 30,
        draw: function (pen, t) {
          var hit = Math.max(0, 1 - sinceBoom(t) / 9), a = Math.sin(t * 0.8) * (0.03 + hit * 0.25), f = child(frame(spec.p, 0, 1), [0, 0, 0], a, 0, Math.cos(t * 0.63) * (0.02 + hit * 0.18)), g = child(f, [0, -D, 0], 0, t * 0.12, 0), i;
          pen.part(f, 'box', [0, -D / 2 + 0.8, 0], [0.24, D - 1.6, 0.24], IRON);
          for (i = 0; i < 12; i++) pen.part(child(g, [0, 0, 0], 0, i * TAU / 12, 0), 'box', [0, 0, 3.4], [1.84, 0.4, 0.4], GOLD, STEELY);
          for (i = 0; i < 6; i++) {
            var h = child(g, [0, 0, 0], 0, i * TAU / 6, 0);
            pen.rod(point(h, [0, 0.1, 3.4]), point(f, [0, -1.6, 0]), 0.12, IRON);
            pen.part(h, 'box', [0, 0.35, 3.4], [0.9, 0.24, 0.9], IRON); pen.part(h, 'box', [0, -0.9, 3.4], [0.8, 1.3, 0.8], CRYST[i % 5], LIT); pen.part(h, 'box', [0, -1.65, 3.4], [1.0, 0.24, 1.0], IRON);
          }
        }
      };
    });
    Rigs.register('pk_motes', function (spec) {
      var R = spec.r || 30;
      return {
        radius: R + 10,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 26; i++) {
            var x = (hash(i * 3.1) - 0.5) * 2 * R, u = frac(hash(i) + t * 0.02), z = (hash(i * 5.7) - 0.5) * 26;
            pen.part(frame([spec.p[0] + x + Math.sin(t * 0.5 + i) * 1.2, spec.p[1] + 1 + u * 17, spec.p[2] + z], t * 0.4 + i, 1), 'box', [0, 0, 0], [0.13, 0.13, 0.13], CRYST[i % 5], { m: 'neon', a: 0.7 * Math.sin(u * PI) });
          }
        }
      };
    });

    // ------------------------------------------------------------- the basin
    Rigs.register('pk_bubbles', function (spec, ctx) {
      var seed = spec.seed || 0, w = spec.w || 6, d = spec.d || 3, st = {};
      return {
        radius: 24,
        update: function (dt, t) { say(ctx, st, 'at', 2.3 + hash(seed) * 2, t, 'pb_powderkeg_bubble', spec.p, 0.35, 26); },
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 6; i++) {
            var u = frac(t * 0.55 + i / 6 + hash(seed)), n = Math.floor(t * 0.55 + i / 6 + hash(seed));
            var x = (hash(i * 3 + n * 7 + seed) - 0.5) * w, z = (hash(i * 5 + n * 3 + seed) - 0.5) * d, s = (0.5 + hash(i + n) * 1.0) * (u < 0.85 ? smooth(u / 0.85) : 1 + (u - 0.85) * 3);
            pen.part(frame([spec.p[0] + x, spec.p[1] + s * 0.12, spec.p[2] + z], 0, 1), 'sph', [0, 0, 0], [s, s * 0.9, s], u < 0.85 ? '#ffffff' : spec.colour, { a: u < 0.85 ? 0.5 : 0.5 * (1 - (u - 0.85) / 0.15) });
            pen.part(frame([spec.p[0] + x, spec.p[1] + 0.03, spec.p[2] + z], 0, 1), 'torus', [0, 0, 0], [s * 1.5 + u, 0.2, s * 1.5 + u], '#ffffff', { a: 0.35 * (1 - u) });
          }
        }
      };
    });
    Rigs.register('pk_steam', function (spec, ctx) {
      var seed = spec.seed || 0, st = {};
      return {
        radius: 40,
        update: function (dt, t) { if (frac(t / 7 + hash(seed)) < 0.04) say(ctx, st, 'at', 3, t, 'pb_powderkeg_hiss', spec.p, 0.4, 30); },
        draw: function (pen, t) {
          var big = frac(t / 7 + hash(seed)) < 0.3 ? 1 : 0.5;
          for (var i = 0; i < 7; i++) { var u = frac(t * 0.34 + i / 7 + seed * 0.13); puff(pen, [spec.p[0] + Math.sin(t * 0.8 + i + seed) * 0.6 * u + u * 1.6, spec.p[1] + u * 11 * big, spec.p[2]], (0.8 + u * 3.6) * (0.6 + big * 0.5), '#fffbe0', 0.5 * (1 - u)); }
        }
      };
    });
    /* The hot fall down the cliff at the head of the basin. */
    Rigs.register('pk_hotfall', function (spec, ctx) {
      var D = spec.drop || 14, W = spec.w || 9, st = {};
      return {
        radius: 60,
        update: function (dt, t) { say(ctx, st, 'at', 2.2, t, 'pb_powderkeg_fall', spec.p, 0.4, 55); },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), i;
          for (i = 0; i < 6; i++) pen.part(f, 'box', [(i - 2.5) * W / 6, -D / 2, 0.5 + (i % 2) * 0.24], [W / 6 + 0.1, D, 0.5], ['#ffe84a', '#ffd02a', '#fff08a'][i % 3], { a: 0.86 });
          for (i = 0; i < 16; i++) { var u = frac(t * 0.9 + hash(i)); pen.part(f, 'box', [(hash(i * 3) - 0.5) * W, -u * D, 0.95], [0.4 + hash(i * 5) * 0.7, 2.2, 0.14], '#ffffff', { a: 0.75 }); }
          for (i = 0; i < 10; i++) { var v = frac(t * 0.7 + i / 10); puff(pen, point(f, [(hash(i * 7) - 0.5) * W * 1.2, -D + v * 3.4, 1.4 + v * 2]), 1.8 + v * 2.6, '#fffbe0', 0.6 * (1 - v)); }
        }
      };
    });

    // --------------------------------------------------------------- animals
    /* The goats of the point, who eat anything with wax on it.  Two are
       chewing on a line; one looks on; and one, some time ago, ate one that
       was lit: it glows, it ticks, it has a spark where its tail was, and
       every so often it hiccups. */
    Rigs.register('pk_goats', function (spec, ctx) {
      var F = global.Fauna, herd = [], hic = 0;
      if (!F) return null;
      (spec.spots || []).forEach(function (s, i) {
        herd.push({ p: [s[0], s[1], s[2]], yaw: s[3], what: s[4], A: F.quad('goat', 40 + i * 7, { scale: s[4] === 'glow' ? 1.15 : 1 }), S: F.state([s[0], s[1], s[2]], s[3], 40 + i) });
      });
      return {
        radius: 60, blocks: true,
        update: function (dt, t) {
          herd.forEach(function (g) {
            var who = nearestTo(ctx, g.p, 40), c = frac(t / 11);
            var jump = g.what === 'glow' && c < 0.05 ? Math.sin(c / 0.05 * PI) * 1.8 : 0;
            F.drive(g.A, g.S, [g.p[0], g.p[1] + jump, g.p[2]], dt, t, { graze: g.what === 'chew' && FUSE.st !== 'lit' ? 0.9 : 0, look: who ? who.pos : null, alert: FUSE.st === 'lit' ? 1 : (who ? 0.5 : 0), face: g.yaw });
            if (g.what === 'glow' && c < 0.03 && t - hic > 5) { hic = t; if (near(ctx, g.p, 80) && ctx.sound) ctx.sound('pb_powderkeg_hiccup', g.p, 0.8); }
          });
        },
        draw: function (pen, t) {
          herd.forEach(function (g, i) {
            F.draw(pen, g.A, g.S, t, pen.near ? 2 : 1);
            var f = frame([g.S.pos[0], g.S.pos[1], g.S.pos[2]], g.S.yaw, g.A.k || 1);
            if (g.what === 'chew') {
              var c = CORDS[i % 4];
              for (var k = 0; k < 4; k++) pen.part(f, 'box', [0.3 + Math.sin(t * 6 + k) * 0.05, 0.7 - k * 0.16, 2.9 + k * 0.5], [0.16, 0.16, 0.62], c, { rx: 0.4 + Math.sin(t * 6) * 0.1 });
            }
            if (g.what === 'glow') {
              var b = Math.pow(0.5 + 0.5 * Math.sin(t * 4.2), 3), s = 0.45 + 0.2 * Math.sin(t * 23);
              pen.part(f, 'box', [0, 2.8, 0], [2.0, 2.0, 3.3], '#ffb52a', { m: 'neon', a: 0.25 + b * 0.5 });
              pen.part(f, 'box', [0, 3.9 + Math.sin(t * 9) * 0.1, -2.1], [s, s, s], '#fff2b0', { m: 'neon', rx: t * 8 });
              for (var q = 0; q < 5; q++) { var u = frac(t * 2 + q / 5), a = q * 2.1 + Math.floor(t * 2 + q / 5); pen.part(f, 'box', [Math.cos(a) * u * 1.2, 3.9 + u * 0.8 - u * u * 1.2, -2.1 - Math.abs(Math.sin(a)) * u * 1.6], [0.16, 0.16, 0.16], '#ffc23a', { m: 'neon', a: 1 - u }); }
              var h = frac(t / 11) * 11;
              if (h < 2.6) for (var r = 0; r < 3; r++) pen.part(f, 'box', [0.2 * r, 4.4 + h * 1.6 + r * 0.7, 2.6 + h * 0.8], [0.5 + h * 0.4, 0.5 + h * 0.4, 0.5 + h * 0.4], '#4a4652', { a: 0.6 * (1 - h / 2.6) });
            }
          });
        }
      };
    });
    /* Ducks on what used to be a mill, in hard hats, going round after one
       another. */
    Rigs.register('pk_ducks', function (spec, ctx) {
      var F = global.Fauna, R = spec.r || 6, n = spec.n || 4, seed = spec.seed || 0, birds = [], quack = 0;
      if (!F) return null;
      for (var i = 0; i < n; i++) birds.push({ A: F.bird('duck', 500 + seed * 9 + i * 3, { scale: i ? 0.95 : 1.25 }), S: {} });
      return {
        radius: R + 24, blocks: true,
        update: function (dt, t) {
          if (t - quack > 6 + hash(Math.floor(t)) * 5 && near(ctx, spec.p, 34) && ctx.sound) { quack = t; ctx.sound('fa_quack', spec.p, 0.5); }
          birds.forEach(function (b, i) {
            var a = -t * 0.16 - i * 0.62 + seed, r = R * (0.55 + 0.2 * Math.sin(t * 0.11 + seed));
            F.place(b.A, b.S, [spec.p[0] + Math.cos(a) * r, spec.p[1] + Math.sin(t * 1.7 + i) * 0.05, spec.p[2] + Math.sin(a) * r], t, 'swim', { tailUp: Math.sin(t * 0.6 + i * 1.7) > 0.96 ? 0.9 : 0 });
          });
        },
        draw: function (pen, t) {
          if (!pen.near) return;
          birds.forEach(function (b, i) {
            F.draw(pen, b.A, b.S, t, 2);
            if (!b.S.pos || (b.S.tailUp || 0) > 0.4) return;
            var f = frame(b.S.pos, b.S.yaw || 0, b.A.k), c = i ? '#ffd23a' : '#d8443a';
            pen.part(f, 'box', [0, 1.34, 0.86], [0.56, 0.26, 0.56], c); pen.part(f, 'box', [0, 1.22, 0.94], [0.72, 0.08, 0.82], c);
          });
        }
      };
    });
    /* Lizards on the warm rocks doing press-ups, and gone when you look. */
    Rigs.register('pk_lizards', function (spec, ctx) {
      var spots = spec.spots || [spec.p], seed = spec.seed || 0, hid = spots.map(function () { return 0; });
      return {
        radius: 44, blocks: true,
        update: function (dt) { spots.forEach(function (s, i) { hid[i] = ease(hid[i], nearestTo(ctx, s, 7) ? 1 : 0, 6, dt); }); },
        draw: function (pen, t) {
          if (!pen.near) return;
          spots.forEach(function (s, i) {
            if (hid[i] > 0.96) return;
            var up = Math.sin(t * 0.7 + i * 2 + seed) > 0 ? Math.abs(Math.sin(t * 5)) * 0.3 : 0, yaw = i * 2.1 + seed, c = ['#3fd88a', '#ff7a3a', '#4ac8f0'][(i + seed) % 3];
            var f = frame([s[0] + Math.sin(yaw) * hid[i] * 5, s[1], s[2] + Math.cos(yaw) * hid[i] * 5], yaw, 1.15 * (1 - hid[i] * 0.5));
            pen.part(f, 'box', [0, 0.45 + up * 0.6, 0], [0.8, 0.4, 1.9], c, { rx: -up * 0.5 }); pen.part(f, 'box', [0, 0.72 + up, 1.25], [0.66, 0.42, 0.8], c, { rx: -up * 0.4 });
            pen.part(f, 'box', [0.24, 0.98 + up, 1.35], [0.16, 0.16, 0.16], '#1a1a20'); pen.part(f, 'box', [-0.24, 0.98 + up, 1.35], [0.16, 0.16, 0.16], '#1a1a20');
            pen.part(child(f, [0, 0.4, -0.9], 0, Math.sin(t * 1.3 + i) * 0.5, 0), 'box', [0, 0, -0.9], [0.34, 0.24, 1.9], c);
            pen.part(f, 'box', [0, 0.68 + up * 0.6, -0.1], [0.3, 0.1, 1.6], '#fff2b0');
            for (var e = -1; e <= 1; e += 2) { pen.part(f, 'box', [e * 0.6, 0.22 + up * 0.3, 0.6], [0.6, 0.2, 0.24], c, { rz: e * 0.5 }); pen.part(f, 'box', [e * 0.6, 0.2, -0.6], [0.6, 0.2, 0.24], c, { rz: e * 0.4 }); }
          });
        }
      };
    });
    Rigs.register('pk_crows', function (spec, ctx) { return global.Fauna ? global.Fauna.Flock(spec, ctx, { kind: 'crow', mode: 'perch', n: 3, r: 12, perches: spec.perches || [[spec.p[0], spec.p[1], spec.p[2]], [spec.p[0] - 4, spec.p[1] - 2, spec.p[2] + 5], [spec.p[0] + 4, spec.p[1] - 2, spec.p[2] - 5]] }) : null; });
    /* Butterflies round the coloured wax. */
    Rigs.register('pk_flies', function (spec) {
      var R = spec.r || 18;
      return {
        radius: R + 20, blocks: true,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 9; i++) {
            var a = t * (0.2 + hash(i) * 0.2) + i * 2.1, r = R * (0.3 + 0.6 * hash(i * 3)), x = spec.p[0] + Math.cos(a) * r + Math.sin(t * 1.7 + i) * 2, z = spec.p[2] + Math.sin(a * 1.3) * r * 0.7, y = spec.p[1] + Math.sin(t * 1.1 + i * 2) * 2.4;
            var f = frame([x, y, z], -a + PI, 1), w = Math.sin(t * 16 + i) * 1.0, c = CORDS.concat(CRYST)[i];
            pen.part(f, 'box', [0, 0, 0], [0.1, 0.12, 0.6], '#2a2a32');
            for (var e = -1; e <= 1; e += 2) pen.part(child(f, [0, 0, 0], 0, 0, e * w), 'box', [e * 0.42, 0, 0], [0.8, 0.05, 0.8], c);
          }
        }
      };
    });

    // ---------------------------------------------------------------- people
    /* A walk round a run of points, stepped by the ground covered. */
    var beat = function (spec, speed, back) {
      var path = (spec.walk_path || []).slice();
      if (path.length < 2) path = [spec.p, [spec.p[0] + 10, spec.p[1], spec.p[2]]];
      if (back) path = path.concat(path.slice(0, -1).reverse()); else path.push(path[0]);
      var L = measure(path), total = L[L.length - 1] || 1, yaw = null, last = null;
      return function (t) {
        var d = frac(t * speed / total + hash(spec.seed || 0)) * total, q = along(path, L, d);
        var dt = last === null ? 1 : clamp(t - last, 0, 0.2); last = t;
        yaw = yaw === null || dt >= 0.2 ? q.yaw : yaw + wrap(q.yaw - yaw) * Math.min(1, dt * 7);
        return { p: q.p, yaw: yaw, d: d };
      };
    };
    /* Somebody rolling a keg along the quilts, very carefully. */
    Rigs.register('pk_roller', function (spec) {
      var go = beat(spec, 4.4, false), seed = spec.seed || 0;
      return {
        radius: 60,
        draw: function (pen, t) {
          var F = folk(), w = go(t);
          if (!pen.near || !F) return;
          var f = frame(w.p, w.yaw, 1), run = FUSE.st === 'lit' ? 0.12 : 0;
          var o = merge(F.walk(w.d, 0.36), { t: t, hat: ['cap', 'bandana', 'straw', 'flatcap'][seed % 4], hatColour: ['#2a62d0', '#d8443a', '#e2c878', '#5a6a3a'][seed % 4], lean: 0.42, nod: -0.25 + run, kit: [{ k: 'neckerchief', c: '#eda43a' }] });
          o.aimR = [-0.55, 1.3, 1.7]; o.aimL = [0.55, 1.3, 1.7];
          person(pen, f, o, seed);
          kegAt(pen, child(f, [0, 1.25, 3.0], 0, 0, 0), w.d / 1.25, 1, [WOOD, '#b8824e'][seed % 2]);
        }
      };
    });
    /* Somebody on tiptoe with a tray of powder, a finger to where the lips
       would be. */
    Rigs.register('pk_tiptoe', function (spec) {
      var go = beat(spec, 3.0, true), seed = spec.seed || 0;
      return {
        radius: 60,
        draw: function (pen, t) {
          var F = folk(), w = go(t);
          if (!pen.near || !F) return;
          var st = Math.sin(w.d * 1.6), scared = sinceBoom(t) < 5;
          var o = merge(F.walk(w.d, 0.42), { t: t, hat: 'chef', bob: 0.16 + Math.abs(st) * 0.12, lean: 0.12, lk: 0.25 + 0.2 * st, rk: 0.25 - 0.2 * st, nod: 0.05, kit: [{ k: 'apron', c: '#fff6e2' }] });
          o.aimL = [0.9, 1.6 + st * 0.05, 1.4]; o.aimR = scared ? [-0.85, 2.7, 0.1] : [-0.1, 2.75, 1.0];
          var fr = person(pen, frame(w.p, w.yaw, 1), o, seed + 1);
          if (fr) {
            var h = fr.hand.l;
            pen.part(h, 'box', [0, 0.2, 0.3], [2.2, 0.16, 1.7], '#c89a4a'); pen.part(h, 'cone', [0, 0.8, 0.3], [1.5, 1.1, 1.2], '#2e2a34');
          }
        }
      };
    });
    /* A sweeper on the wharf, sweeping towards the ship. */
    Rigs.register('pk_sweeper', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!pen.near || !M) return;
          var s = Math.sin(t * 2.2), f = frame([spec.p[0], spec.p[1], spec.p[2] + Math.sin(t * 0.12) * 4], (spec.face || 0) + Math.sin(t * 0.12) * 0.4, 1);
          var o = merge(M.idle(t, spec.seed), { t: t, hat: 'bandana', hatColour: '#eda43a', lean: 0.2, twist: s * 0.25, nod: 0.3 });
          o.aimR = [-0.3 + s * 0.4, 1.9, 1.3]; o.aimL = [0.5 + s * 0.4, 1.1, 1.5];
          var fr = person(pen, f, o, spec.seed);
          if (!fr) return;
          var tip = point(f, [s * 1.7, 0.4, 2.8]);
          pen.rod(point(f, [-0.4 + s * 0.4, 4.6, 0.9]), tip, 0.16, WOOD);
          pen.part(frame(tip, (spec.face || 0) + s * 0.4, 1), 'box', [0, 0, 0], [1.5, 0.9, 0.5], '#e2c878');
          for (var i = 0; i < 4; i++) { var u = frac(t * 0.7 + i / 4); puff(pen, [tip[0] + Math.sin(i * 2) * u * 2, tip[1] + u, tip[2] + Math.cos(i * 2) * u * 2], 0.5 + u * 0.8, '#d8b88a', 0.4 * (1 - u)); }
        }
      };
    });
    /* The signwriter, on a plank hung down the cliff, painting out the nought
       on DAYS SINCE LAST EXPLOSION and painting in another. */
    Rigs.register('pk_signwriter', function (spec) {
      var side = spec.side || 1;
      return {
        radius: 40,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!pen.near) return;
          var sb = sinceBoom(t), sway = Math.sin(t * 0.9) * (0.25 + Math.max(0, 1 - sb / 8) * 1.6), p = [spec.p[0], spec.p[1], spec.p[2] + sway];
          var f = frame(p, side > 0 ? -PI / 2 : PI / 2, 1);     // facing the board
          pen.part(f, 'box', [0, -0.15, 0], [7.0, 0.3, 2.0], WOOD);
          for (var e = -1; e <= 1; e += 2) pen.rod(point(f, [e * 3.2, 0, 0.4]), [spec.p[0] - side * 1.6, 24.4, point(f, [e * 3.2, 0, 0])[2] - sway], 0.14, '#d8b880');
          pen.part(f, 'cyl', [2.4, 0.5, 0.2], [0.9, 1.0, 0.9], RED); pen.part(f, 'cyl', [1.3, 0.5, 0.2], [0.9, 1.0, 0.9], CREAM);
          if (!M) return;
          var o = merge(M.idle(t, 5), { t: t, hat: 'beret', hatColour: '#d8443a' }), tall = Math.sin(t * 1.7);
          if (sb < 7) o = merge(o, sb < 3 ? { aimL: [0.85, 2.7, 0.1], aimR: [-0.85, 2.7, 0.1], nod: 0.5 } : { la: -2.2, ra: -2.2, lx: 0.7, rx: 0.7, nod: -0.4 });
          else { o.aimR = [-0.3 + Math.cos(t * 1.7) * 0.6, 2.2 + tall * 0.7, 1.7]; o.nod = -tall * 0.15; }
          var fr = person(pen, child(f, [-0.4, 0, -0.1], 0, 0, 0), o, 4);
          if (fr && sb >= 7) { pen.part(fr.hand.r, 'box', [0, 0.1, 0.5], [0.12, 0.12, 1.2], WOOD); pen.part(fr.hand.r, 'box', [0, 0.1, 1.15], [0.3, 0.3, 0.3], RED); }
        }
      };
    });
    /* The overseer at home: in the rocking chair, a saucepan for a hat and a
       pillow tied on fore and aft -- and under the table when it goes. */
    Rigs.register('pk_overseer', function (spec) {
      return {
        radius: 24,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!pen.near || !M) return;
          var sb = sinceBoom(t), dive = sb < 9 || (FUSE.st === 'lit' && (FUSE.left || 99) < 5), rock = Math.sin(t * 1.4) * 0.12, f = frame(spec.p, -0.7, 1), g = child(f, [0, 0, 0], dive ? 0 : rock, 0, 0);
          for (var e = -1; e <= 1; e += 2) { pen.part(g, 'box', [e * 1.1, 0.16, 0], [0.24, 0.32, 3.6], WOOD2); pen.part(g, 'box', [e * 1.1, 1.0, 0.8], [0.24, 1.7, 0.24], WOOD2); pen.part(g, 'box', [e * 1.1, 2.2, -0.9], [0.24, 4.2, 0.24], WOOD2); }
          pen.part(g, 'box', [0, 1.5, 0], [2.4, 0.3, 2.2], '#d8443a', { dec: 'pk_quilt', dw: 1 }); pen.part(g, 'box', [0, 3.2, -0.95], [2.2, 2.0, 0.24], '#d8443a', { dec: 'pk_quilt', dw: 1 });
          var pan = function (pen2, top) { pen2.part(top, 'cyl', [0, 0.05, 0], [1.9, 0.9, 1.9], STEEL, STEELY); pen2.part(top, 'box', [0, 0.1, -1.6], [0.24, 0.14, 1.6], IRON); };
          var pillow = function (pen2, B, fr) { for (var z = -1; z <= 1; z += 2) pen2.part(fr.trunk, 'rbox', [0, 1.1, z * 0.8], [1.9, 1.7, 0.6], CREAM); pen2.part(fr.trunk, 'box', [0, 1.1, 0], [2.3, 0.2, 1.9], '#d8b880'); };
          var o = { t: t, hat: pan, kit: [pillow] };
          if (dive) {
            var q = child(f, [0.6, 0, 3.4], 0, 0.6, 0);
            person(pen, q, merge(o, { sit: 'ground', lean: 0.9, nod: 0.5, aimL: [0.6, 2.9, 0.3], aimR: [-0.6, 2.9, 0.3], sway: Math.sin(t * 30) * 0.02 }), 1);
          } else {
            var fr = person(pen, g, merge(o, { sit: 'chair', seat: 1.65, aimL: [0.6, 1.5, 1.4], aimR: [-0.6, 1.5, 1.4], nod: 0.25 }), 1);
            if (fr) pen.part(fr.trunk, 'box', [0, 1.6, 1.5], [2.0, 1.4, 0.06], CREAM, { rx: -0.3, dec: 't~THE DAILY FUSE~#fff6e2~#2a1a12~1.4' });
          }
        }
      };
    });

    /* The queue at the bank: open by appointment or explosion, and nobody
       here has an appointment.  Fingers in ears when a fuse gets close. */
    Rigs.register('pk_queue', function (spec) {
      var F = global.Fauna, goat = null, p = spec.p;
      return {
        radius: 34,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!M || pen.away(p) > 130) return;
          var sb = sinceBoom(t), hurrah = sb < 7, ears = FUSE.st === 'lit' && (FUSE.left || 99) < 6;
          var who = [{ hat: 'tophat', kit: ['tie'] }, { hat: 'sunhat', hatColour: '#f2b0c8', kit: [{ k: 'satchel', c: '#8a4a2a' }] }, null, { hat: 'flatcap', kit: ['neckerchief'] }];
          for (var i = 0; i < 4; i++) {
            var q = [p[0] - i * 3.1, p[1], p[2] + (i % 2) * 0.35], o;
            if (i === 2) {                                   // a goat.  Nobody has said anything
              if (!F) continue;
              if (!goat) goat = { A: F.quad('goat', 77, { scale: 0.92 }), S: F.state(q.slice(), PI / 2, 77) };
              pen.blocks = true;
              F.drive(goat.A, goat.S, q, 1 / 60, t, { face: PI / 2, alert: ears || hurrah ? 1 : 0.2 }); goat.S.yaw = PI / 2;
              F.draw(pen, goat.A, goat.S, t, pen.near ? 2 : 1); pen.blocks = false;
              continue;
            }
            if (hurrah) o = M.merge(M.cheer(t, i * 3), who[i]);
            else if (ears) o = M.merge(M.idle(t, i), who[i], { aimL: [0.95, 2.9, 0.1], aimR: [-0.95, 2.9, 0.1], lean: 0.35, nod: 0.3, bob: -0.25, lk: 0.5, rk: 0.5 });
            else if (i === 0) { var w = frac(t / 7); o = M.merge(M.idle(t, 2), who[0], w < 0.3 ? { aimL: [0.1, 1.7, 1.2], nod: 0.5 } : {}, { rl: Math.max(0, Math.sin(t * 7)) * -0.12 }); }
            else if (i === 1) { var l = smooth(clamp(Math.sin(t * 0.7) * 2 - 0.6, 0, 1)); o = M.merge(M.idle(t, 5), who[1], { sway: l * 0.35, turn: -l * 0.3 }); }
            else o = M.merge(M.talk(t, 9, 1), who[3], { turn: Math.sin(t * 0.5) * 0.5 });
            o.t = t;
            var fr = person(pen, frame(q, PI / 2, 1), o, i);
            if (fr && i === 3 && !hurrah) pen.part(fr.hand.l, 'rbox', [0, -0.7, 0], [1.3, 1.5, 1.0], '#e2d2a8', { dec: 't~TO BE FILLED~#e2d2a8~#5a3a1a~1' });
          }
        }
      };
    });
    /* Somebody asleep: the letters going up. */
    var zeds = function (pen, f, at, t) {
      for (var i = 0; i < 3; i++) {
        var u = frac(t * 0.26 + i / 3), s = 0.45 + u * 0.55, x = at[0] + Math.sin(u * 5 + i) * 0.3 + u * 0.6, y = at[1] + u * 3.0, a = { a: 1 - u };
        pen.part(f, 'box', [x, y + s / 2, at[2]], [s, 0.1, 0.1], '#ffffff', a); pen.part(f, 'box', [x, y - s / 2, at[2]], [s, 0.1, 0.1], '#ffffff', a);
        pen.part(f, 'box', [x, y, at[2]], [s * 1.25, 0.1, 0.1], '#ffffff', { a: 1 - u, rz: 0.78 });
      }
    };
    /* The tea room in the cold kiln: the kettle on the stove, its lid
       going, and whoever it was put on for, asleep in front of it. */
    Rigs.register('pk_kettle', function (spec) {
      return {
        radius: 24,
        draw: function (pen, t) {
          if (!pen.near) return;
          var f = frame(spec.p, 0.6, 1), j = Math.abs(Math.sin(t * 17)) * 0.1, i;
          pen.part(f, 'cyl', [0, 0.45, 0], [1.3, 0.9, 1.3], '#b0603a', { m: 'metal' }); pen.part(f, 'cyl', [0, 0.95 + j, 0], [0.9, 0.16, 0.9], '#d07a46', { m: 'metal' }); pen.part(f, 'sph', [0, 1.1 + j, 0], [0.26, 0.26, 0.26], DARK);
          pen.part(f, 'box', [0, 0.62, 0.85], [0.26, 0.26, 0.8], '#b0603a', { rx: -0.5, m: 'metal' }); pen.part(f, 'box', [0, 1.5, 0], [0.16, 0.14, 1.2], IRON); pen.part(f, 'box', [0, 1.2, 0.55], [0.14, 0.6, 0.14], IRON); pen.part(f, 'box', [0, 1.2, -0.55], [0.14, 0.6, 0.14], IRON);
          for (i = 0; i < 5; i++) { var u = frac(t * 0.7 + i / 5); puff(pen, point(f, [Math.sin(u * 6 + i) * 0.2 * u, 0.95 + u * 2.6, 1.3 + u * 0.7]), 0.3 + u * 0.9, '#f4f4f4', 0.55 * (1 - u)); }
        }
      };
    });
    Rigs.register('pk_dozer', function (spec) {
      return {
        radius: 26,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!pen.near || !M) return;
          var f = frame(spec.p, spec.yaw || PI / 2, 1), br = Math.sin(t * 1.3), jump = sinceBoom(t) < 2.5 ? 1 : 0;
          var fr = person(pen, f, { t: t, sit: 'chair', seat: 1.25, lean: -0.22 + br * 0.03, nod: jump ? -0.3 : 0.62 + br * 0.05, tilt: 0.2, hat: 'flatcap', kit: ['apron'], aimL: jump ? [1.4, 3.6, 0.6] : [0.5, 0.7, 0.95], aimR: jump ? [-1.4, 3.6, 0.6] : [-0.5, 0.7, 0.95] }, 2);
          if (fr && !jump) zeds(pen, f, [0.9, 5.6, 0.4], t);
        }
      };
    });
    /* On the mill's roof: the afternoon off, flat out on a mattress. */
    Rigs.register('pk_sunbather', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!pen.near || !M) return;
          var f = child(frame(spec.p, 0, 1), [0, 0.52, 2.5], -PI / 2, 0, 0), foot = Math.sin(t * 2.2) * 0.12;
          var fr = person(pen, f, { t: t, la: -2.7, ra: -2.7, lx: 0.5, rx: 0.5, spread: 0.1, rl: 0.0, ll: -0.35 + foot, lk: 0.5, kit: ['sunnies'] }, 0);
          var g = frame([spec.p[0], spec.p[1], spec.p[2]], 0, 1);
          pen.part(g, 'cyl', [1.7, 0.25, -1.6], [0.8, 1.3, 0.8], '#f0c020'); pen.part(g, 'box', [1.75, 1.2, -1.55], [0.1, 1.0, 0.1], '#d8443a', { rz: -0.3 });
          if (fr) zeds(pen, g, [-1.2, 1.9, -1.8], t);
        }
      };
    });
    /* On the cooperage's: two coopers at draughts with kegs.  One of them has
       been about to move since the afternoon before last. */
    Rigs.register('pk_players', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var M = global.Mannequin;
          if (!pen.near || !M) return;
          var c = frac(t / 11), point1 = c < 0.35 ? smooth(Math.min(c / 0.06, (0.35 - c) / 0.06)) : 0, shake = c > 0.42 && c < 0.6 ? Math.sin(t * 9) * 0.4 : 0;
          person(pen, frame([spec.p[0] - 1.8, spec.p[1], spec.p[2]], PI, 1), { t: t, sit: 'chair', seat: 1.95, lean: 0.25, nod: 0.3, turn: point1 * 0.2, hat: 'flatcap', kit: ['apron'], aimL: [0.3, 2.3 - point1 * 0.9, 0.7 + point1 * 1.5], aimR: [-0.5, 0.5, 1.0] }, 0);
          person(pen, frame([spec.p[0] + 1.8, spec.p[1], spec.p[2]], PI, 1), { t: t, sit: 'chair', seat: 1.95, lean: 0.1, nod: 0.12, turn: shake + (c > 0.6 ? 0.7 : 0), hat: 'boater', band: BLUE, kit: ['vest'], aimL: [0.6, 0.6, 0.9], aimR: c > 0.6 ? [-0.9, 1.6 + Math.sin(t * 7) * 0.3, 1.3] : [-0.5, 0.6, 0.9] }, 1);
        }
      };
    });

    // --------------------------------------------------------- and the rest
    Rigs.register('pk_flag', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 30,
        draw: function (pen, t) {
          var f = frame(spec.p, -0.5 + Math.sin(t * 0.3 + seed) * 0.2, 1), n = 7, W = 6.2, H = 3.6, y = 0;
          for (var i = 0; i < n; i++) {
            var u = (i + 0.5) / n, z = Math.sin(t * 5.2 - u * 5 + seed) * u * 0.95;
            pen.part(f, 'box', [0.4 + u * W, -H / 2 + y, z], [W / n + 0.06, H, 0.08], spec.colour || RED, { ry: Math.cos(t * 5.2 - u * 5 + seed) * u * 0.6 });
            if (pen.near && i > 1 && i < 5) pen.part(f, 'box', [0.4 + u * W, -H / 2, z], [W / n + 0.07, i === 3 ? 1.9 : 1.2, 0.12], CREAM, { ry: Math.cos(t * 5.2 - u * 5 + seed) * u * 0.6 });
          }
        }
      };
    });
    /* The wind off the volcano, going round in circles: over the Old Works
       a devil of red dust with somebody's hat in it, and a slipper; over the
       garden one of petals, with the other slipper. */
    Rigs.register('pk_devil', function (spec) {
      var p = spec.p, seed = spec.seed || 0, petals = spec.what === 'petals', R = spec.r || 18;
      var C = petals ? ['#ff9ad0', '#ffffff', '#ffd23a', '#ff6a8a'] : ['#c8643c', '#e08a54', '#a84a2c', '#f0b078'];
      return {
        radius: R + 20,
        draw: function (pen, t) {
          var a = t * 0.13 + seed, at = [p[0] + Math.sin(a) * R, p[1], p[2] + Math.sin(a * 2) * R * 0.55], i, H = 15;
          var spot = function (u, w, k) { var r = 0.7 + u * u * 4.4; return [at[0] + Math.sin(t * 1.3 + u * 2.4) * u * 1.6 + Math.cos(w) * r * k, at[1] + u * H, at[2] + Math.cos(t * 1.1 + u * 2) * u * 1.2 + Math.sin(w) * r * k]; };
          for (i = 0; i < 34; i++) {
            var u = frac(t * 0.24 + i / 34), w = -t * 5.2 - i * 2.4 + u * 5, sz = 0.3 + u * 0.55;
            pen.part(frame(spot(u, w, 1), -w, 1), 'box', [0, 0, 0], petals ? [sz * 0.9, 0.08, sz * 0.7] : [sz, sz * 0.7, sz], C[i % 4], { a: Math.min(1, u * 6) * (1 - u * u) * 0.95, rx: t * 4 + i, rz: i });
          }
          for (i = 0; i < 4; i++) { var v = frac(t * 0.9 + i / 4); puff(pen, [at[0] + Math.cos(i * 1.9 + t) * v * 2.6, at[1] + 0.3, at[2] + Math.sin(i * 1.9 + t) * v * 2.6], 0.8 + v * 2, petals ? '#dff0c8' : '#d08a5a', 0.4 * (1 - v), 0.5); }
          var b = spot(0.55 + 0.1 * Math.sin(t * 0.9), -t * 4.4, 1.15), f = frame(b, t * 4.4, 1);
          if (petals) { pen.part(f, 'box', [0, 0, 0], [0.9, 0.5, 1.5], '#d8443a', { rx: Math.sin(t * 3) * 0.6 }); pen.part(f, 'box', [0, 0.34, 0.5], [0.4, 0.4, 0.4], CREAM); } else {
            pen.part(f, 'box', [0, 0, 0], [1.9, 0.14, 1.9], '#1e1e26', { rx: 0.4 }); pen.part(f, 'box', [0, 0.6, 0], [1.1, 1.1, 1.1], '#1e1e26', { rx: 0.4 });
            pen.part(frame(spot(0.72, -t * 4.4 + 2.6, 1.1), t * 4.4, 1), 'box', [0, 0, 0], [0.9, 0.5, 1.5], '#d8443a', { rx: t * 2 });
          }
        }
      };
    });
    /* A kite over the powder magazine, with a key on the string. */
    Rigs.register('pk_kite', function (spec) {
      var seed = spec.seed || 0, side = spec.side || 1;
      return {
        radius: 60,
        draw: function (pen, t) {
          var k = [spec.p[0] + side * 9 + Math.sin(t * 0.5 + seed) * 5, spec.p[1] + 24 + Math.sin(t * 0.8 + seed) * 2.6, spec.p[2] + 6 + Math.cos(t * 0.6 + seed) * 4], prev = spec.p, i;
          for (i = 1; i <= 7; i++) { var u = i / 7, q = mix3(spec.p, k, u); q[1] -= Math.sin(u * PI) * 2.6; pen.rod(prev, q, 0.07, CREAM); if (i === 2) { var kf = frame(q, t, 1); pen.part(kf, 'torus', [0, -0.5, 0], [0.8, 0.8, 0.8], GOLD, { rx: PI / 2, m: 'metal' }); pen.part(kf, 'box', [0, -1.3, 0], [0.2, 1.2, 0.16], GOLD, STEELY); } prev = q; }
          var f = child(frame(k, Math.sin(t * 0.7) * 0.4 + 0.4, 1), [0, 0, 0], -0.6, 0, Math.sin(t * 1.9 + seed) * 0.25);
          pen.part(f, 'box', [0, 0, 0], [2.9, 2.9, 0.1], side > 0 ? BLUE : RED, { rz: PI / 4 }); pen.part(f, 'box', [0, 0, 0.08], [1.5, 1.5, 0.1], '#ffd23a', { rz: PI / 4 });
          prev = point(f, [0, -2.1, 0]);
          for (i = 0; i < 6; i++) { var n = [prev[0] + Math.sin(t * 3 - i * 0.8) * 0.5, prev[1] - 0.95, prev[2] + 0.4]; pen.rod(prev, n, 0.06, CREAM); pen.part(frame(n, t + i, 1), 'box', [0, 0, 0], [0.9, 0.24, 0.12], ['#ffd23a', '#d8443a', '#2a62d0'][i % 3]); prev = n; }
        }
      };
    });
    /* On the mill a boot that turns with the wind, on the cooperage a keg. */
    Rigs.register('pk_vane', function (spec) {
      return {
        radius: 20,
        draw: function (pen, t) {
          var f = frame([spec.p[0], spec.p[1] + 0.4, spec.p[2]], Math.sin(t * 0.21 + spec.seed) * 0.8 + Math.sin(t * 0.9) * 0.14, 1);
          pen.part(f, 'box', [0, 0, 0], [0.16, 0.16, 4.8], GOLD, STEELY); pen.part(f, 'cone', [0, 0, 2.7], [0.8, 1.2, 0.3], GOLD, { rx: PI / 2, m: 'metal' }); pen.part(f, 'box', [0, 0, -2.3], [0.1, 1.2, 1.1], GOLD, STEELY);
          if (spec.what === 'boot') { pen.part(f, 'box', [0, 1.5, -0.4], [0.8, 2.2, 1.0], '#b87c34', STEELY); pen.part(f, 'box', [0, 0.7, 0.4], [0.8, 0.7, 2.0], '#b87c34', STEELY); }
          else kegAt(pen, child(f, [0, 1.3, 0], 0, PI / 2, 0), t * 0.6, 0.7, '#e0a030', GOLD);
        }
      };
    });
    Rigs.register('pk_windsock', function (spec) {
      return {
        radius: 24,
        draw: function (pen, t) {
          var f = frame([spec.p[0], spec.p[1] + 9, spec.p[2]], PI / 2 + Math.sin(t * 0.3) * 0.3, 1);
          pen.part(frame(spec.p, 0, 1), 'box', [0, 4.6, 0], [0.24, 9.2, 0.24], CREAM);
          for (var i = 0; i < 5; i++) { f = child(f, [0, 0, i ? 1.1 : 0.7], 0.10 + Math.sin(t * 4 - i * 0.7) * 0.10, Math.sin(t * 2.6 - i) * 0.08, 0); pen.part(f, 'cyl', [0, 0, 0], [1.5 - i * 0.18, 1.14, 1.5 - i * 0.18], i % 2 ? CREAM : '#ff7a2a', { rx: PI / 2 }); }
        }
      };
    });
    /* The washing: slippers, by the pair, and one suit of long johns. */
    Rigs.register('pk_washing', function (spec) {
      var a = spec.p, b = spec.q || [a[0], a[1], a[2] + 11];
      return {
        radius: 24,
        draw: function (pen, t) {
          if (!pen.near) return;
          var prev = null, yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
          for (var i = 0; i <= 10; i++) {
            var u = i / 10, q = mix3(a, b, u); q[1] -= Math.sin(u * PI) * 0.8;
            if (prev) pen.rod(prev, q, 0.07, '#d8c8a0');
            prev = q;
            if (i === 0 || i === 10) continue;
            var f = child(frame(q, yaw + PI / 2, 1), [0, 0, 0], Math.sin(t * 2.4 + i) * 0.22, 0, 0);
            if (i === 5) { pen.part(f, 'box', [0, -1.0, 0], [1.5, 1.7, 0.2], CREAM); pen.part(f, 'box', [-0.4, -2.6, 0], [0.6, 1.8, 0.2], CREAM); pen.part(f, 'box', [0.4, -2.6, 0], [0.6, 1.8, 0.2], CREAM); pen.part(f, 'box', [-1.0, -0.8, 0], [0.6, 1.2, 0.2], CREAM); pen.part(f, 'box', [1.0, -0.8, 0], [0.6, 1.2, 0.2], CREAM); }
            else { pen.part(f, 'box', [0, -0.75, 0], [0.6, 1.3, 0.34], SLIPPERS[i % 5]); pen.part(f, 'box', [0, -1.2, 0.24], [0.3, 0.3, 0.3], CREAM); }
          }
        }
      };
    });
    Rigs.register('pk_smoke', function (spec) {
      var seed = spec.seed || 0, k = spec.wisp ? 0.32 : (spec.thin ? 0.6 : (spec.big ? 1.6 : 1)), n = spec.wisp ? 4 : (spec.big ? 9 : 6);
      var cols = spec.dark ? ['#3a3640', '#6a646e', '#9a949c'] : ['#b8b2aa', '#d8d2c8', '#efeae2'];
      return {
        radius: 50,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var u = frac(t * 0.15 / Math.sqrt(k) + i / n + seed * 0.17);
            puff(pen, [spec.p[0] + (u * u * 9 + Math.sin(t * 0.6 + i + seed) * 0.7 * u) * k, spec.p[1] + u * 15 * k, spec.p[2] - u * 2 * k], (0.9 + u * 4.6) * k, cols[Math.min(2, Math.floor(u * 3))], 0.55 * (1 - u) * Math.min(1, u * 8));
          }
        }
      };
    });
    Rigs.register('pk_ember', function (spec) {
      var R = spec.r || 6, seed = spec.seed || 0;
      return {
        radius: R + 16,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 10; i++) { var u = frac(t * 0.3 + hash(i + seed)), a = hash(i * 3 + seed) * TAU, r = R * Math.sqrt(hash(i * 7 + seed)); pen.part(frame([spec.p[0] + Math.cos(a) * r + Math.sin(t + i) * 0.5, spec.p[1] + 0.2 + u * 7, spec.p[2] + Math.sin(a) * r], t * 2 + i, 1), 'box', [0, 0, 0], [0.2, 0.2, 0.2], '#ff8a2a', { m: 'neon', a: 1 - u }); }
        }
      };
    });
    /* The keg that is pepper: it puffs, and whoever stands by it sneezes. */
    Rigs.register('pk_pepper', function (spec, ctx) {
      var at = -100;
      return {
        radius: 24,
        update: function (dt, t) { if (t - at > 3.2 && nearestTo(ctx, spec.p, 5)) { at = t; if (ctx.sound) ctx.sound('pb_powderkeg_sneeze', spec.p, 0.9); } },
        draw: function (pen, t) {
          if (!pen.near) return;
          var e = t - at;
          for (var i = 0; i < 6; i++) { var u = frac(t * 0.4 + i / 6), a = i * 1.7; pen.part(frame([spec.p[0] + Math.cos(a) * u * 1.6, spec.p[1] + 0.2 + u * 1.6, spec.p[2] + Math.sin(a) * u * 1.6], t + i, 1), 'box', [0, 0, 0], [0.12, 0.12, 0.12], ['#2a2a2a', '#b01a1a'][i % 2], { a: 1 - u }); }
          if (e < 1.4) for (var k = 0; k < 14; k++) { var v = e / 1.4, b = k * TAU / 14; puff(pen, [spec.p[0] + Math.cos(b) * v * 6, spec.p[1] + 0.6 + v * 2, spec.p[2] + Math.sin(b) * v * 6], 0.8 + v * 2, k % 3 ? '#5a4a44' : '#b8564a', 0.6 * (1 - v)); }
        }
      };
    });
    /* The volcano the point is a splinter of, minding its own business. */
    Rigs.register('pk_volcano', function (spec) {
      var r = spec.r || 14, s = 1;
      return {
        radius: 900,
        draw: function (pen, t) {
          for (var i = 0; i < 11; i++) {
            var u = frac(t * 0.014 + i / 11), c = u < 0.18 ? '#ff9a4a' : (u < 0.42 ? '#8a5a54' : '#b8a49c');
            puff(pen, [spec.p[0] + u * u * 150 + Math.sin(i * 2.1) * 9 * u, spec.p[1] + 6 + u * 120, spec.p[2] + Math.cos(i * 1.7) * 9 * u], (22 + u * 84) * s, c, 0.66 * (1 - u) * Math.min(1, u * 9), 0.72);
          }
          var g = 0.7 + 0.3 * Math.sin(t * 1.3), hot = sinceBoom(t) < 7 ? 1 : frac(t / 19) < 0.12 ? 0.6 : 0;
          pen.part(frame(spec.p, 0, 1), 'sph', [0, 2, 0], [r * 3.0, r * 1.3, r * 3.0], '#ff8a2a', { m: 'neon', a: 0.30 * g });
          if (hot) for (var k = 0; k < 12; k++) { var v = frac(t * 0.5 + k / 12), a = k * 2.4; pen.part(frame([spec.p[0] + Math.cos(a) * v * 44, spec.p[1] + 60 * v - 70 * v * v, spec.p[2] + Math.sin(a) * v * 44], a, 1), 'box', [0, 0, 0], [5, 5, 5], '#ffb03a', { m: 'neon', a: hot * (1 - v), rx: t * 2 }); }
        }
      };
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    var snd = function (name, fn) { GA.register('pb_powderkeg_' + name, fn); };
    // the works
    snd('wheel', function (v) {
      this.noise({ filter: 'lowpass', freq: 520, freqEnd: 380, dur: 2.3, gain: 0.16 * v });
      this.tone({ type: 'triangle', freq: 82, freqEnd: 70, dur: 0.5, gain: 0.05 * v });
      this.later(1150, function () { this.tone({ type: 'triangle', freq: 74, freqEnd: 84, dur: 0.5, gain: 0.045 * v }); });
    });
    snd('tun', function (v) {
      this.noise({ filter: 'lowpass', freq: 160, freqEnd: 120, dur: 2.6, gain: 0.24 * v });
      this.tone({ type: 'sine', freq: 58, freqEnd: 50, dur: 1.2, gain: 0.07 * v });
    });
    snd('kegs', function (v) {
      [0, 210, 430, 660].forEach(function (ms) { this.later(ms, function () { this.noise({ filter: 'bandpass', freq: 240, freqEnd: 150, dur: 0.12, gain: 0.3 * v }); this.tone({ type: 'triangle', freq: 128, freqEnd: 84, dur: 0.1, gain: 0.06 * v }); }); }, this);
    });
    snd('thump', function (v) {
      this.noise({ filter: 'lowpass', freq: 260, freqEnd: 70, dur: 0.22, gain: 0.42 * v });
      this.tone({ type: 'sine', freq: 86, freqEnd: 44, dur: 0.24, gain: 0.16 * v });
    });
    snd('grind', function (v) { this.noise({ filter: 'bandpass', freq: 300, freqEnd: 240, dur: 1.8, gain: 0.12 * v }); });
    snd('tap', function (v) { this.tone({ type: 'triangle', freq: 940, freqEnd: 820, dur: 0.07, gain: 0.05 * v }); this.noise({ filter: 'bandpass', freq: 1500, dur: 0.04, gain: 0.12 * v }); });
    snd('bubble', function (v) { [0, 190].forEach(function (ms, i) { this.later(ms, function () { this.tone({ type: 'sine', freq: 170 + i * 60, freqEnd: 420 + i * 90, dur: 0.12, gain: 0.07 * v }); }); }, this); });
    snd('hiss', function (v) { this.noise({ filter: 'highpass', freq: 2600, freqEnd: 1600, dur: 1.4, gain: 0.12 * v }); });
    snd('fall', function (v) { this.noise({ filter: 'lowpass', freq: 900, freqEnd: 760, dur: 2.2, gain: 0.14 * v }); });
    snd('hiccup', function (v) { this.tone({ type: 'sawtooth', freq: 310, freqEnd: 720, dur: 0.09, gain: 0.08 * v }); this.later(120, function () { this.noise({ filter: 'highpass', freq: 1800, freqEnd: 900, dur: 0.5, gain: 0.1 * v }); }); });
    snd('sneeze', function (v) {
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 1300, dur: 0.42, gain: 0.16 * v });
      this.later(460, function () { this.noise({ filter: 'highpass', freq: 1300, freqEnd: 500, dur: 0.3, gain: 0.5 * v }); this.tone({ type: 'sawtooth', freq: 420, freqEnd: 170, dur: 0.2, gain: 0.08 * v }); });
    });
    // the range
    snd('gun', function (v) {
      this.noise({ filter: 'lowpass', freq: 1200, freqEnd: 60, dur: 1.6, gain: 0.85 * v });
      this.tone({ type: 'sine', freq: 74, freqEnd: 26, dur: 1.1, gain: 0.45 * v });
      this.later(320, function () { this.noise({ filter: 'lowpass', freq: 220, freqEnd: 50, dur: 2.0, gain: 0.26 * v }); });
    });
    snd('volley', function (v) {
      for (var i = 0; i < 9; i++) this.later(i * 170, function () { this.noise({ filter: 'lowpass', freq: 1700, freqEnd: 160, dur: 0.32, gain: 0.42 * v }); this.tone({ type: 'sine', freq: 128, freqEnd: 52, dur: 0.22, gain: 0.18 * v }); });
    });
    snd('splash', function (v) { this.noise({ filter: 'lowpass', freq: 1500, freqEnd: 220, dur: 1.5, gain: 0.32 * v }); });
    snd('mortar', function (v) {
      this.tone({ type: 'sine', freq: 190, freqEnd: 46, dur: 0.5, gain: 0.4 * v }); this.noise({ filter: 'lowpass', freq: 900, freqEnd: 120, dur: 0.7, gain: 0.5 * v });
      this.later(180, function () { this.tone({ type: 'sine', freq: 500, freqEnd: 1250, dur: 0.9, gain: 0.05 * v }); });
    });
    snd('load', function (v) { for (var i = 0; i < 4; i++) this.later(i * 210, function () { this.noise({ filter: 'highpass', freq: 3200, dur: 0.14, gain: 0.12 * v }); this.tone({ type: 'square', freq: 660, freqEnd: 700, dur: 0.05, gain: 0.03 * v }); }); });
    snd('feathers', function (v) { this.noise({ filter: 'lowpass', freq: 700, freqEnd: 180, dur: 0.4, gain: 0.35 * v }); this.tone({ type: 'sine', freq: 150, freqEnd: 90, dur: 0.18, gain: 0.12 * v }); });
    // the cathedral
    var pipe = function (self, f, ms, dur, g) {
      self.later(ms, function () { this.tone({ type: 'triangle', freq: f, freqEnd: f, dur: dur, gain: 0.05 * g }); this.tone({ type: 'sine', freq: f * 2, freqEnd: f * 2, dur: dur, gain: 0.025 * g }); this.tone({ type: 'sine', freq: f / 2, freqEnd: f / 2, dur: dur, gain: 0.04 * g }); });
    };
    snd('organ', function (v) {
      var tune = [[294, 0], [349, 420], [392, 840], [440, 1260], [392, 1890], [349, 2310], [330, 2730], [294, 3150]];
      for (var i = 0; i < tune.length; i++) pipe(this, tune[i][0], tune[i][1], 0.55, v);
      pipe(this, 147, 0, 1.6, v); pipe(this, 131, 1890, 1.6, v);
    });
    snd('chord', function (v) { [147, 185, 220, 294, 370, 440, 587].forEach(function (f) { pipe(this, f, 0, 2.8, v * 1.2); }, this); [156, 196, 233].forEach(function (f) { pipe(this, f, 3000, 0.4, v); }, this); });
    // the fuse
    GA.register('pb_twist_fuse', function (v) {
      this.noise({ filter: 'highpass', freq: 1800, freqEnd: 5200, dur: 0.5, gain: 0.4 * v });
      this.later(420, function () { this.noise({ filter: 'highpass', freq: 4200, freqEnd: 3000, dur: 2.2, gain: 0.22 * v }); });
      [0, 160, 320, 480, 640].forEach(function (ms, i) { this.later(700 + ms, function () { this.tone({ type: 'sawtooth', freq: 262 + i * 44, freqEnd: 270 + i * 44, dur: 0.13, gain: 0.05 * v }); }); }, this);
    });
    snd('fizz', function (v) {
      this.noise({ filter: 'highpass', freq: 3600, freqEnd: 4400, dur: 0.62, gain: 0.2 * v });
      for (var i = 0; i < 4; i++) this.later(i * 140 + 30, function () { this.noise({ filter: 'bandpass', freq: 5200, dur: 0.03, gain: 0.3 * v }); });
    });
    snd('stamp', function (v) { for (var i = 0; i < 4; i++) this.later(i * 230, function () { this.noise({ filter: 'lowpass', freq: 420, freqEnd: 130, dur: 0.1, gain: 0.5 * v }); this.noise({ filter: 'highpass', freq: 2600, freqEnd: 1500, dur: 0.18, gain: 0.12 * v }); }); });
    snd('out', function (v) { this.noise({ filter: 'highpass', freq: 3000, freqEnd: 700, dur: 1.2, gain: 0.32 * v }); this.later(320, function () { this.tone({ type: 'sine', freq: 520, freqEnd: 210, dur: 0.6, gain: 0.08 * v }); }); this.later(900, function () { this.tone({ type: 'triangle', freq: 660, freqEnd: 880, dur: 0.24, gain: 0.08 * v }); }); });
    snd('keg', function (v) { this.noise({ filter: 'lowpass', freq: 2200, freqEnd: 90, dur: 0.8, gain: 0.7 * v }); this.tone({ type: 'sine', freq: 112, freqEnd: 38, dur: 0.55, gain: 0.34 * v }); });
    snd('boom', function (v) {
      this.noise({ filter: 'lowpass', freq: 3200, freqEnd: 40, dur: 2.8, gain: 1.0 * v }); this.tone({ type: 'sine', freq: 66, freqEnd: 20, dur: 2.2, gain: 0.6 * v });
      this.later(140, function () { this.tone({ type: 'square', freq: 196, freqEnd: 184, dur: 1.8, gain: 0.06 * v }); this.tone({ type: 'triangle', freq: 392, freqEnd: 380, dur: 1.4, gain: 0.07 * v }); });
      for (var i = 0; i < 16; i++) this.later(700 + i * 95, function () { this.tone({ type: 'triangle', freq: 1500 + Math.random() * 1700, freqEnd: 1400, dur: 0.12, gain: 0.045 * v }); });
    });
    snd('roll', function (v) {
      for (var i = 0; i < 13; i++) (function (k) { this.later(k * 230 - k * k * 5, function () { this.noise({ filter: 'lowpass', freq: 320, freqEnd: 90, dur: 0.16, gain: 0.5 * v }); this.tone({ type: 'square', freq: 118 + (k % 3) * 11, freqEnd: 100, dur: 0.14, gain: 0.05 * v }); }); }).call(this, i);
    });
    snd('strike', function (v) { for (var i = 0; i < 12; i++) this.later(Math.random() * 420, function () { this.tone({ type: 'triangle', freq: 420 + Math.random() * 460, freqEnd: 260, dur: 0.12, gain: 0.12 * v }); this.noise({ filter: 'bandpass', freq: 1300, dur: 0.06, gain: 0.3 * v }); }); });
    snd('bell', function (v) { for (var i = 0; i < 7; i++) this.later(i * 260, function () { this.tone({ type: 'square', freq: 1180, freqEnd: 1160, dur: 0.2, gain: 0.045 * v }); this.tone({ type: 'triangle', freq: 1770, dur: 0.24, gain: 0.04 * v }); }); });
    snd('shutter', function (v) { for (var i = 0; i < 6; i++) this.later(i * 55, function () { this.noise({ filter: 'bandpass', freq: 900, freqEnd: 500, dur: 0.07, gain: 0.34 * v }); }); this.later(350, function () { this.noise({ filter: 'lowpass', freq: 500, freqEnd: 60, dur: 0.7, gain: 0.7 * v }); this.tone({ type: 'square', freq: 92, freqEnd: 80, dur: 0.6, gain: 0.1 * v }); }); });
    snd('match', function (v) { this.noise({ filter: 'bandpass', freq: 2200, freqEnd: 5200, dur: 0.35, gain: 0.4 * v }); this.later(330, function () { this.noise({ filter: 'highpass', freq: 3000, freqEnd: 1800, dur: 0.6, gain: 0.2 * v }); }); });
  }

  // =========================================================== the lit fuse
  /* The client's half of the twist.  The three lines are drawn here: waxed
     cord in the line's own colour, pinned down with brass staples, a glow
     running along it toward the vault all day long; and once one is lit, the
     spark, the charred cord behind it, the rings round the kegs.  When it
     gets there, the door: off its hinges, over onto its edge, down the
     stair, through the skittles, twice off the water and under. */
  var EXT = global.PBTwists = global.PBTwists || { kinds: {}, register: function (kind, def) { this.kinds[kind] = def; } };
  var LINE = [['#d8302a', '#ff8a7a'], ['#2a5fe0', '#8ac0ff'], ['#f0c020', '#fff2a0'], ['#f0c020', '#fff2a0']];
  var REACH = 4.6, RISE = 4.5, BRAZIER = 5.0, STAMP = 1.0, LIGHT = 1.2, CRAWL = 0.12, ROLL0 = 15, ROLL1 = 4.4, HALF = 3.4, RADIUS = 5.4;
  var conf = null, spark = { s: 0, line: -1, v: 0, on: false }, burnt = null, held = null, fly = null, pins = null, door = null, fizzAt = 0, shutAt = 0, rolled = 0, light = 0, leaf = 0, trailAt = 0;
  var strikes = 412;                                     // (as it says on the board)

  function wall() { return global.Rigs ? global.Rigs.clock() : Date.now() / 1000; }
  function lengths(pts) {
    var L = [0];
    for (var i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]));
    return L;
  }
  function onLine(line, s) {
    var P = line.pts, L = line.marks, n = P.length - 1, i = 0;
    while (i < n - 1 && L[i + 1] < s) i++;
    return mix3(P[i], P[i + 1], clamp((s - L[i]) / ((L[i + 1] - L[i]) || 1), 0, 1));
  }
  function setup(api) {
    var ex = (api.ex() || {}).fuse, c = api.centre() || [0, 0, 0];
    if (!ex) { conf = null; return; }
    var at = function (q) { return [q[0] + c[0], q[1], q[2] + c[2]]; };
    conf = { lines: (ex.lines || []).map(function (l, n) {
               var P = l.pts.map(at), L = lengths(P), off = [-0.3, 0.3, -0.9, 0.9][n] || 0;
               // (drawn side by side where they share the middle of the stair and of the carpet)
               var D = P.map(function (q) { return Math.abs(q[0] - c[0]) < 0.05 ? [q[0] + off, q[1], q[2]] : q; });
               return { pts: P, shown: D, marks: L, len: L[L.length - 1], name: l.name, kegs: l.kegs.map(at) };
             }),
             braziers: (ex.braziers || []).map(function (q) { return { p: at(q), line: q[3] }; }), mortars: (ex.mortars || []).map(function (m) { return { p: at(m.p), to: at(m.to), kind: m.kind }; }),
             door: at(ex.door), front: ex.front + c[2], roll: { pts: ex.roll.map(at) }, inside: (ex.inside || []).map(at),
             vault: [ex.vault[0] + c[0], ex.vault[1] + c[0], ex.vault[2] + c[2], ex.vault[3] + c[2], ex.vault[4], ex.vault[5]] };
    conf.roll.marks = lengths(conf.roll.pts); conf.roll.len = conf.roll.marks[conf.roll.marks.length - 1];
  }
  function resetFuse() {
    spark = { s: 0, line: -1, v: 0, on: false }; burnt = null; held = null; fly = null; pins = null; door = null; shutAt = 0; rolled = 0; light = 0; leaf = 0;
    FUSE.st = 'idle'; FUSE.line = -1; FUSE.left = 99; FUSE.mortar = {}; FUSE.boom = -1e9;
  }
  function letGo(api) { if (held) { held = null; api.arena.setHold(null); } }
  function inVault(p) { var v = conf && conf.vault; return !!v && p[0] > v[0] && p[0] < v[1] && p[2] > v[2] && p[2] < v[3] && p[1] > v[4] && p[1] < v[5]; }
  function by(p, q, r) { return Math.hypot(p[0] - q[0], p[2] - q[2]) < r && Math.abs(p[1] - q[1]) < RISE; }
  function sparkAt() { var l = conf && conf.lines[spark.line]; return l ? onLine({ pts: l.shown, marks: l.marks }, spark.s) : null; }
  function brazierBy(p) {
    var best = null, d = BRAZIER;
    conf.braziers.forEach(function (b) { var k = Math.hypot(b.p[0] - p[0], b.p[2] - p[2]); if (k < d && Math.abs(b.p[1] - p[1]) < 3.4) { d = k; best = b; } });
    return best;
  }
  var bits = function (api, p, n, o) {
    var parts = api.particles();
    if (!parts) return;
    for (var i = 0; i < n; i++) {
      var a = Math.random() * TAU, sp = o.speed * (0.4 + Math.random() * 0.8);
      parts.spawn({ p: [p[0] + (Math.random() - 0.5) * (o.spread || 1), p[1] + (o.lift || 0.4), p[2] + (Math.random() - 0.5) * (o.spread || 1)],
        v: [Math.cos(a) * sp, (o.up || 6) * (0.5 + Math.random() * 0.8), Math.sin(a) * sp + (o.z || 0)], life: (o.life || 0.8) * (0.7 + Math.random() * 0.6), size: o.size || 0.4, grow: o.grow === undefined ? -0.2 : o.grow,
        gravity: o.g === undefined ? -26 : o.g, spin: 3, blend: o.blend || 'normal', shape: o.shape || 'spark', colors: o.colors });
    }
  };
  var FIRE = ['#fff6d0', '#ffd040', '#ff8a2a', '#ff4a1a'], SMOKE = ['#f2eee6', '#c8c2b8', '#8a847c'], GOLDS = ['#fff2b0', '#ffd75a', '#f4b020'];

  /* The door in the air, on its edge, or asleep on the bottom. */
  function drawDoor(pen, R, api, t) {
    if (!door) return;
    var e = t - door.t0 - 0.25, roll = conf.roll, d = e > 0 ? ROLL0 * e + ROLL1 * e * e : 0;
    var turn = smooth(clamp((t - door.t0) / 0.7, 0, 1)), p, spin = d / RADIUS, sink = 0;
    if (d < roll.len) {
      p = onLine({ pts: roll.pts, marks: roll.marks }, d);
      p[1] += RADIUS + Math.abs(Math.sin(d * 0.36)) * 1.3 * clamp(d / 12, 0, 1) + Math.sin(turn * PI) * 3.4;
      if (d > 10 && t - trailAt > 0.05) { trailAt = t; bits(api, [p[0], p[1] - RADIUS + 0.3, p[2] - 1.5], 3, { speed: 4, up: 5, spread: 2.4, size: 0.9, grow: 1.4, life: 0.9, g: -4, shape: 'smoke', colors: ['#d8b890', '#b89a78', '#e8d4b4'] }); bits(api, [p[0], p[1] - RADIUS + 0.3, p[2]], 2, { speed: 6, up: 8, size: 0.22, colors: FIRE, blend: 'add' }); }
    } else {                                   // off the end of the beach: two skips, and under
      var o = e - door.end;
      if (door.end === undefined) { door.end = e; o = 0; }
      var z = o * 34, hop = Math.floor(z / 24), u = frac(z / 24), last = roll.pts[roll.pts.length - 1];
      if (hop !== door.hop) { door.hop = hop; if (hop < 4) { api.playAt('pb_powderkeg_splash', [last[0], 0, last[2] + z], 1); bits(api, [last[0], -0.6, last[2] + hop * 24], 26, { speed: 9, up: 15, spread: 5, size: 0.9, grow: 0.6, life: 1.4, colors: ['#ffffff', '#dff4ff', '#a8d8ee'] }); } }
      if (hop >= 3) { sink = (z - 72) * 0.22; if (sink > 14) { door = null; return; } }
      p = [last[0], -1 + RADIUS * (hop >= 3 ? 0.6 : 1) + Math.sin(u * PI) * (hop < 3 ? 6 - hop * 1.8 : 0) - sink, last[2] + (hop >= 3 ? 72 + (z - 72) * 0.2 : z)];
    }
    var f = R.child(R.frame(p, turn * PI / 2, 1), [0, 0, 0], 0, 0, spin * (d > 0 ? 1 : 0));
    pen.part(f, 'cyl', [0, 0, 0], [10.8, 1.6, 10.8], '#7a828c', { rx: PI / 2, m: 'metal' }); pen.part(f, 'cyl', [0, 0, -0.1], [11.3, 1.1, 11.3], '#f4ba2e', { rx: PI / 2, m: 'metal' });
    pen.part(f, 'box', [0, 0, 0.86], [10, 10, 0.06], '#ffffff', { a: -1, dec: 'pk_vaultdoor' });
    for (var k = 0; k < 3; k++) pen.part(f, 'box', [0, 0, 1.2], [0.5, 5.2, 0.4], '#ffdc60', { rz: k * PI / 3, m: 'metal' });
    pen.part(f, 'cyl', [0, 0, 1.2], [1.7, 0.8, 1.7], '#ffdc60', { rx: PI / 2, m: 'metal' });
    if (d < roll.len && t - rolled > 2.8) { rolled = t; api.playAt('pb_powderkeg_roll', p, 1); }
    if (d < roll.len) { var me = api.myPos(), far = Math.hypot(me[0] - p[0], me[2] - p[2]); if (far < 40 && Math.random() < 0.3) api.shake(0.35 * (1 - far / 40), 0.2); }
  }
  /* The skittles, wherever the door has put them. */
  function drawPins(pen, R, t) {
    if (!pins) return;
    var e = t - pins.t0;
    if (e > 6) return;
    pins.list.forEach(function (q, i) {
      var y = Math.max(0.9, q.p[1] + q.v[1] * e - 31 * e * e), down = q.p[1] + q.v[1] * e - 31 * e * e < 0.9, k = Math.min(e, q.land);
      var f = R.child(R.frame([q.p[0] + q.v[0] * k, y + 3.2, q.p[2] + q.v[2] * k], q.a, 1), [0, 0, 0], down ? PI / 2 : e * q.w, 0, 0), a = clamp(6 - e, 0, 1);
      pen.part(f, 'cyl', [0, -2.4, 0], [2.3, 2.7, 2.3], '#fbf6ea', { a: a }); pen.part(f, 'cyl', [0, -0.4, 0], [1.7, 1.6, 1.7], '#fbf6ea', { a: a }); pen.part(f, 'cyl', [0, 0.6, 0], [1.8, 0.4, 1.8], '#d8302a', { a: a }); pen.part(f, 'sph', [0, 2.2, 0], [1.9, 1.9, 1.9], '#fbf6ea', { a: a });
    });
  }

  var TEXT = { warn: 'SOMEBODY HAS A MATCH', warnSub: 'A fuse is about to be lit -- mind the kegs beside it', on: 'THE FUSE IS LIT!',
               onSub: 'Stamp it out (hold E on the spark) -- or let it burn, and rob the bank', off: '', colour: '#ffb52a', chip: 'LIT FUSE' };
  EXT.register('fuse', {
    text: TEXT,
    map: function (api) { resetFuse(); setup(api); },
    reset: function (api) { letGo(api); resetFuse(); if (!conf) setup(api); },
    message: function (msg, api) {
      if (!conf) setup(api);
      if (!conf) return;
      var t = api.now(), me = api.client.myId, s = msg.s, p, i;
      if (msg.k === 'tw_mortar') {
        FUSE.mortar = FUSE.mortar || {};
        if (s === 'load') { FUSE.mortar[msg.i] = { load: wall() }; api.playAt('pb_powderkeg_load', conf.mortars[msg.i] && conf.mortars[msg.i].p, 0.9); }
        else if (s === 'fire') {
          FUSE.mortar[msg.i] = { shot: wall() }; p = conf.mortars[msg.i] && conf.mortars[msg.i].p;
          if (p) { api.playAt('pb_powderkeg_mortar', p, 1); bits(api, [p[0], p[1] + 2, p[2]], 22, { speed: 7, up: 16, spread: 3, size: 0.4, colors: FIRE, blend: 'add' }); }
        } else if (s === 'fly') {
          var L = api.client.local;
          fly = { vx: msg.v[0], vz: msg.v[2], from: t, until: t + msg.t + 0.35 };
          L.vel[0] = msg.v[0]; L.vel[1] = msg.v[1]; L.vel[2] = msg.v[2]; L.grounded = false;
          api.shake(0.8, 0.5); api.flash('rgba(255,220,120,0.4)', 220);
        }
        return;
      }
      if (s === 'lit') {
        spark = { s: 0, line: msg.line, v: msg.v, on: true }; burnt = null; FUSE.st = 'lit'; FUSE.line = msg.line; TEXT.chip = 'LIT FUSE'; TEXT.off = 'The fuse is out';
        p = sparkAt(); api.toast('It is burning along ' + conf.lines[msg.line].name + '!');
        if (p) api.playAt('pb_powderkeg_match', p, 1);
      } else if (s === 'keg') {
        api.ring({ at: msg.at, r: msg.r, until: t + (msg['in'] || 1.3), kind: 'bomb' });
        if (Math.hypot(api.myPos()[0] - msg.at[0], api.myPos()[2] - msg.at[2]) < 26) api.playAt('pb_powderkeg_load', msg.at, 0.7);
      } else if (s === 'soon') {
        api.ring({ at: msg.at, r: msg.r, until: t + (msg['in'] || 2.6), kind: 'bomb' }); api.playAt('pb_powderkeg_bell', conf.door, 1);
      } else if (s === 'stamp') {
        if (msg.who === me) { held = { t0: t, what: 'stamp' }; }
        p = api.playerPos(msg.who); if (p) api.playAt('pb_powderkeg_stamp', p, 1);
      } else if (s === 'out') {
        spark.on = false; burnt = { line: spark.line, s: spark.s, t0: t }; FUSE.st = 'idle'; letGo(api);
        api.playAt('pb_powderkeg_out', msg.p, 1); bits(api, msg.p, 26, { speed: 3, up: 5, spread: 1.6, size: 1.2, grow: 1.8, life: 1.6, g: 3, shape: 'smoke', colors: SMOKE });
        if (msg.who === me) { api.banner('STAMPED IT OUT!', 'A wet purse for your trouble -- with ' + Math.max(1, Math.round(msg.left)) + ' s to spare', 'good', 2600); }
        else api.toast(api.esc(api.nameOf(msg.who)) + ' stamped out the fuse', api.teamOf(msg.who) === api.myTeam() ? 'good' : 'bad');
      } else if (s === 'match') {
        api.toast(api.esc(api.nameOf(msg.who)) + ' has lit the fuse!', 'bad'); letGo(api);
      } else if (s === 'boom') {
        burnt = { line: spark.line, s: 1e9, t0: t }; spark.on = false; letGo(api); FUSE.st = 'open'; FUSE.boom = wall(); TEXT.chip = 'BANK OPEN'; TEXT.off = 'The shutter is down. The bank thanks you for your custom';
        shutAt = t + (msg.t || 24); door = { t0: t, hop: -1 }; rolled = 0; leaf = t + 9;
        api.banner('BOOM! THE BANK IS OPEN', 'Gold all over the terraces, more inside -- until the shutter drops', 'good', 3800);
        api.client.audio.play('pb_powderkeg_boom', { volume: 1 }); api.flash('rgba(255,236,170,0.75)', 500);
        var m = api.myPos(), d = Math.hypot(m[0] - conf.door[0], m[2] - conf.door[2]); api.shake(clamp(1.3 - d / 130, 0.4, 1.2), 1.4);
        bits(api, [conf.door[0], conf.door[1], conf.front + 1], 70, { speed: 16, up: 22, z: 10, spread: 5, size: 0.5, life: 1.8, colors: GOLDS }); bits(api, [conf.door[0], conf.door[1], conf.front + 1], 30, { speed: 10, up: 9, z: 8, spread: 6, size: 3, grow: 3.4, life: 2.6, g: 1, shape: 'smoke', colors: SMOKE });
      } else if (s === 'bowled') {
        if (msg.who === me) { api.banner('BOWLED OVER!', 'The sign did say to mind the door', 'bad', 2000); api.shake(1, 0.6); }
        if (msg.p) api.playAt('pb_slam', msg.p, 0.9);
      } else if (s === 'strike') {
        var c = api.centre(), dyn = ((api.client.map || {}).markers || {}).dynamic || {}, boxes = (dyn.skittles || {}).boxes || [], seen = {};
        pins = { t0: t, list: [] };
        boxes.forEach(function (b, n) {
          var x = (b[0][0] + b[1][0]) / 2, z = (b[0][2] + b[1][2]) / 2, key = Math.round(x) + ':' + Math.round(z);
          if (seen[key]) return;
          seen[key] = 1;
          var out = x - c[0] || (hash(n) - 0.5) * 2, up = 14 + hash(n * 3) * 16;
          pins.list.push({ p: [x, 3.5, z], v: [out * (1.6 + hash(n * 7)) + (hash(n * 5) - 0.5) * 6, up, 10 + hash(n * 11) * 16], a: hash(n * 13) * TAU, w: 5 + hash(n) * 7, land: up / 31 });
        });
        api.playAt('pb_powderkeg_strike', [c[0], 4, c[2] + 84], 1); strikes++; api.toast('STRIKE! Door ' + strikes + ', skittles 0');
      } else if (s === 'pins') { pins = null;
      } else if (s === 'plunge') { /* the splashes are drawn with it */
      } else if (s === 'shutter') {
        api.playAt('pb_powderkeg_bell', conf.door, 1);
        if (inVault(api.myPos())) api.banner('THE SHUTTER IS COMING DOWN!', 'Out by the door -- or take the night exit, at the back', 'bad', 2600);
      } else if (s === 'shut') {
        FUSE.st = 'shut'; shutAt = 0; api.playAt('pb_powderkeg_shutter', conf.door, 1);
        if (inVault(api.myPos())) api.banner('SHUT IN!', 'The night exit is in the floor at the back. Mind the drop', 'bad', 3000);
      } else if (s === 'door') { FUSE.st = 'idle';
      } else if (s === 'late') {
        FUSE.st = msg.st; spark = { s: 0, line: msg.line, v: msg.v || 9, on: msg.st === 'lit' };
      }
    },
    blast: function (msg, api) {
      var p = msg.p, me = api.myPos(), d = Math.hypot(me[0] - p[0], me[1] - p[1], me[2] - p[2]);
      if (msg.w === 'keg') {
        api.playAt('pb_powderkeg_keg', p, 1); if (d < 50) api.shake(0.8 * (1 - d / 50), 0.45);
        bits(api, [p[0], p[1] + 1.4, p[2]], 34, { speed: 13, up: 14, spread: 1.6, size: 0.5, life: 0.9, colors: FIRE, blend: 'add' }); bits(api, [p[0], p[1] + 1.4, p[2]], 14, { speed: 4, up: 7, spread: 2, size: 2.2, grow: 3, life: 1.6, g: 2, shape: 'smoke', colors: ['#5a5460', '#3a3640', '#8a8490'] });
        bits(api, [p[0], p[1] + 1.4, p[2]], 12, { speed: 11, up: 15, size: 0.8, life: 1.3, colors: ['#8a5c36', '#a47044', '#5c3c24'] });
        return true;
      }
      if (msg.w === 'bankdoor') { if (api.particles()) api.particles().burst('explosion', [p[0], p[1] + 5, p[2]], { radius: 9 }); return true; }
      return false;
    },
    draw: function (r, dt, time, api) {
      var R = global.Rigs;
      if (!conf || !R) return;
      var t = api.now(), eye = api.eye(), pen = new R.Pen(r), tw = (api.ax() || {}).tw || {}, i, k;
      pen.near = true; pen.eye = eye;
      light = tw.m || 0;
      if (tw.st === 2 && FUSE.st !== 'open' && FUSE.st !== 'shut') FUSE.st = 'open';        // (came in while it stood open)
      if (tw.st === 2 && !shutAt) shutAt = t + (tw.sh || 0);
      // where the spark is: run on from the last word of it
      if (spark.on && conf.lines[spark.line]) {
        var stamped = (tw.h || []).length > 0;
        spark.s += spark.v * dt * (stamped ? CRAWL : 1);
        if (tw.st === 1 && tw.l === spark.line) spark.s += (tw.s - spark.s) * Math.min(1, dt * 5);
        spark.s = Math.min(spark.s, conf.lines[spark.line].len);
        FUSE.left = (conf.lines[spark.line].len - spark.s) / (spark.v || 9);
      }
      // ---- the lines
      conf.lines.forEach(function (line, n) {
        var c = LINE[n] || LINE[0], gone = spark.on && spark.line === n ? spark.s : (burnt && burnt.line === n && t - burnt.t0 < 14 ? burnt.s : -1), P = line.shown, L = line.marks, way = { pts: P, marks: L };
        for (i = 0; i < P.length - 1; i++) {
          if (Math.min(pen.away(P[i]), pen.away(P[i + 1])) > 330) continue;
          if (gone <= L[i]) pen.rod(P[i], P[i + 1], 0.36, c[0]);
          else if (gone >= L[i + 1]) pen.rod(P[i], P[i + 1], 0.24, '#2a2226');
          else { var q = onLine(way, gone); pen.rod(P[i], q, 0.24, '#2a2226'); pen.rod(q, P[i + 1], 0.36, c[0]); }
        }
        var lit = spark.on && spark.line === n, step = 6, run = t * (lit ? 22 : 7);
        for (k = 0; k * step < line.len; k++) {
          var s = k * step + 1, w = onLine(way, s);
          if (pen.away(w) > 95) continue;
          pen.part(R.frame([w[0], w[1] - 0.04, w[2]], 0.6, 1), 'box', [0, 0, 0], [0.7, 0.34, 0.7], '#e0a92a', { m: 'metal' });
        }
        // the glow running along it, toward the bank
        var gap = 26, m = Math.floor(line.len / gap);
        for (k = 0; k < m; k++) {
          var g = (k * gap + run) % line.len;
          if (g < gone) continue;
          var a = onLine(way, g), b = onLine(way, Math.min(line.len, g + 1.8));
          if (pen.away(a) < 260) pen.rod(a, b, 0.56, c[1], { m: 'neon' }, 'box');
        }
      });
      // ---- the slow-matches
      conf.braziers.forEach(function (b, n) {
        var up = light && FUSE.st === 'idle' ? 1 : 0.35;
        for (k = 0; k < 4; k++) { var u = frac(t * 1.2 + k / 4 + n * 0.3), z = (1 - u) * 1.3 * (0.5 + up * 0.6); pen.part(R.frame([b.p[0] + Math.sin(t * 5 + k * 2) * 0.2, b.p[1] + 4.0 + u * 2.4 * up, b.p[2]], t * 2 + k, 1), 'box', [0, 0, 0], [z, z * 1.3, z], ['#fff2b0', '#ffc23a', '#ff8a1e', '#ff5a1a'][Math.min(3, Math.floor(u * 4))], { m: 'neon', a: 0.95 - u * 0.5, rz: 0.6 }); }
        if (up === 1) pen.part(R.frame([b.p[0], b.p[1] + 0.16, b.p[2]], 0, 1), 'torus', [0, 0, 0], [7 + Math.sin(t * 3) * 0.5, 0.5, 7 + Math.sin(t * 3) * 0.5], '#ffb52a', { m: 'neon', a: 0.4 });
      });
      // ---- the spark
      if (spark.on) {
        var p = sparkAt();
        if (p) {
          var fl = 0.8 + 0.3 * Math.sin(t * 31) + 0.2 * Math.sin(t * 47), f = R.frame([p[0], p[1] + 0.3, p[2]], t * 7, 1), stamping = (tw.h || []).length > 0;
          if (stamping) fl *= 0.5;
          for (k = 0; k < 4; k++) pen.part(f, 'box', [0, 0, 0], [0.4 * fl, 3.6 * fl, 0.4 * fl], '#fff2b0', { m: 'neon', rx: k * 0.8 + t * 3, rz: k * 1.7 });
          pen.part(f, 'sph', [0, 0, 0], [1.5 * fl, 1.5 * fl, 1.5 * fl], '#ffffff', { m: 'neon' }); pen.part(f, 'sph', [0, 0, 0], [3.4 * fl, 3.4 * fl, 3.4 * fl], '#ffb02a', { m: 'neon', a: 0.45 }); pen.part(f, 'sph', [0, 0, 0], [7 * fl, 7 * fl, 7 * fl], '#ff7a1e', { m: 'neon', a: 0.16 });
          pen.part(R.frame([p[0], p[1] + 34, p[2]], 0, 1), 'cyl', [0, 0, 0], [1.1, 68, 1.1], '#ffb02a', { m: 'neon', a: 0.16 });
          pen.part(R.frame([p[0], p[1] - 0.05, p[2]], 0, 1), 'torus', [0, 0, 0], [REACH * 2, 0.5, REACH * 2], stamping ? '#8ad8ff' : '#ffd86a', { m: 'neon', a: 0.5 + 0.25 * Math.sin(t * 8) });
          if (r.queueTag) r.queueTag('pk_spark', stamping ? 'STAMPING IT OUT' : 'LIT FUSE', stamping ? '#8ad8ff' : '#ffb52a', Math.max(0, Math.ceil(FUSE.left)) + ' s to the vault', [p[0], p[1] + 5.4, p[2]], 1.1);
          if (t - trailAt > 0.035) { trailAt = t; bits(api, p, 3, { speed: 5, up: 7, size: 0.24, life: 0.5, colors: FIRE, blend: 'add' }); if (Math.random() < 0.4) bits(api, p, 1, { speed: 0.6, up: 2.4, size: stamping ? 1.4 : 0.8, grow: 1.4, life: 1.4, g: 2, shape: 'smoke', colors: SMOKE }); }
          if (t - fizzAt > 0.55) { fizzAt = t; api.playAt('pb_powderkeg_fizz', p, 0.9); }
        }
      }
      // ---- the bank, open
      if (FUSE.st === 'open') {
        var o = conf.door, left = shutAt - t, beam = 0.75 + 0.25 * Math.sin(t * 5);
        for (k = 0; k < 4; k++) pen.part(R.frame([o[0], o[1] - 0.6, conf.front + 3 + k * 4.4], 0, 1), 'box', [0, 0, 0], [9 + k * 2.2, 10 + k * 0.8, 4.4], '#ffdf80', { m: 'neon', a: 0.13 * beam * (1 - k * 0.2) });
        pen.part(R.frame([o[0], o[1], conf.front - 1], 0, 1), 'box', [0, 0, 0], [8.8, 9.8, 0.2], '#fff0b0', { m: 'neon', a: 0.25 * beam });
        if (r.queueTag && left > 0) r.queueTag('pk_bank', left < 4 ? 'SHUTTER!' : 'THE BANK IS OPEN', left < 4 ? '#ff6a5a' : '#ffd75a', Math.ceil(left) + ' s', [o[0], o[1] + 9, conf.front + 3], 1.3);
        if (left < 4 && left > 0) for (k = 0; k < 3; k++) pen.part(R.frame([o[0], 34 - k * 1.4 - (4 - left) * 0.5, conf.front - 1], 0, 1), 'box', [0, 0, 0], [9, 1.3, 0.8], '#6a727a', { m: 'metal' });
      }
      drawDoor(pen, R, api, t);
      drawPins(pen, R, t);
      // gold leaf coming down for a while after
      if (t < leaf) { var par = api.particles(), mp = api.myPos(); if (par && Math.random() < 0.6) par.spawn({ p: [mp[0] + (Math.random() - 0.5) * 60, mp[1] + 16 + Math.random() * 12, mp[2] + (Math.random() - 0.5) * 60], v: [(Math.random() - 0.5) * 3, -4, (Math.random() - 0.5) * 3], life: 5, size: 0.4, grow: 0, gravity: -1.5, spin: 5, blend: 'normal', shape: 'spark', colors: GOLDS }); }
      // ---- E held at the spark, or at a slow-match
      var mine = api.myPos(), sp = spark.on ? sparkAt() : null;
      if (held && api.arena.useHeld === false) letGo(api);
      if (held && held.what === 'stamp' && (!sp || !by(mine, sp, REACH + 1.4) || (tw.st === 1 && t - held.t0 > 0.45 && (tw.h || []).indexOf(api.client.myId) < 0))) letGo(api);
      if (held && held.what === 'match' && (!light || !brazierBy(mine) || t - held.t0 > LIGHT + 0.5)) letGo(api);
      if (held) api.arena.setHold(clamp((t - held.t0) / (held.what === 'stamp' ? STAMP : LIGHT), 0, 1), held.what === 'stamp' ? 'STAMPING IT OUT' : 'LIGHTING THE FUSE');
    },
    afterStep: function (local, result, dt, api) {
      if (!fly) return;
      var t = api.now(), age = t - fly.from;
      if (t > fly.until || (result && result.grounded && age > 0.3)) {
        if (age > 0.6) { bits(api, [local.pos[0], local.pos[1] + 0.3, local.pos[2]], 26, { speed: 6, up: 8, spread: 2, size: 0.5, grow: 0, life: 2.2, g: -5, colors: ['#ffffff', '#f4f0e6', '#e8e2d4'] }); api.client.audio.play('pb_powderkeg_feathers', { volume: 0.8 }); }
        fly = null;
        return;
      }
      if (result && result.hitWall && age > 0.4) { fly.vx *= 0.3; fly.vz *= 0.3; }
      local.vel[0] = fly.vx; local.vel[2] = fly.vz;
    },
    prompt: function (api) {
      if (!conf) return '';
      var me = api.myPos(), t = api.now(), p = spark.on ? sparkAt() : null, dx = Math.abs(me[0] - conf.door[0]);
      if (fly) return 'WHEEEEE -- mind the landing';
      if (p && by(me, p, REACH)) return held ? 'Stamping -- keep holding E' : 'HOLD E -- STAMP IT OUT!';
      if (door && door.end === undefined && dx < HALF + 2 && me[2] > conf.front) return 'THE DOOR IS ON ITS WAY DOWN -- GET OFF THE STAIR!';
      if (p && FUSE.left < 4 && Math.hypot(me[0] - conf.door[0], me[2] - conf.front - 3) < 13) return 'STAND CLEAR OF THE DOOR!';
      if (inVault(me)) return FUSE.st === 'open' ? 'Help yourself -- the shutter drops in ' + Math.max(0, Math.ceil(shutAt - t)) + ' s' : 'The night exit is the hole in the floor, at the back';
      for (var i = 0; i < conf.mortars.length; i++) if (Math.hypot(me[0] - conf.mortars[i].p[0], me[2] - conf.mortars[i].p[2]) < 2.9 && Math.abs(me[1] - conf.mortars[i].p[1]) < 2.4) return 'Fingers in your ears, and hold on to your hat';
      var b = brazierBy(me);
      if (b && FUSE.st === 'idle') return light ? (api.carrying() ? 'Your hands are full -- no matches' : (held ? 'Lighting it -- keep holding E' : 'Hold E -- light ' + conf.lines[b.line].name)) : 'The slow-match is not ready to light another yet';
      if (FUSE.st === 'open' && !api.carrying() && dx < 30 && me[2] < conf.front + 40) return 'THE BANK IS OPEN -- in at the front';
      return '';
    },
    use: function (api) {
      if (!conf) return false;
      var me = api.myPos(), p = spark.on ? sparkAt() : null;
      if (p && by(me, p, REACH)) return true;
      if (light && FUSE.st === 'idle' && !api.carrying() && brazierBy(me)) { held = { t0: api.now(), what: 'match' }; return true; }
      return false;
    }
  });

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    Intro.register('pb_powderkeg', {
      name: 'Powderkeg Point',
      tagline: 'The island is a bank, the bank is on a gunpowder works, and somebody has a match.',
      accent: '#ffb52a',
      cues: [[0.2, 'pb_powderkeg_match', 0.9], [0.8, 'pb_powderkeg_fizz', 0.8], [1.6, 'pb_powderkeg_fizz', 0.8], [3.0, 'pb_powderkeg_boom', 0.9]],
      shakes: [[3.0, 8, 0.6]],
      tagY: 650, tagAt: 3.8,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        var K = Intro.kit, W = K.VW, H = K.VH, k = clamp(t / 3, 0, 1), i;
        var g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#2458d0'); g.addColorStop(1, '#ffd9a2'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
        ctx.fillStyle = '#a03c2e'; ctx.fillRect(0, H * 0.66, W, H * 0.34);
        ctx.fillStyle = '#24242e'; ctx.fillRect(W * 0.62, H * 0.3, W * 0.3, H * 0.36); ctx.fillStyle = '#f4ba2e'; ctx.fillRect(W * 0.61, H * 0.36, W * 0.32, 14);
        ctx.strokeStyle = '#d8302a'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(60, H * 0.72); ctx.lineTo(W * 0.77, H * 0.6); ctx.stroke();
        var x = 60 + (W * 0.77 - 60) * k, y = H * 0.72 - H * 0.12 * k;
        for (i = 0; i < 12; i++) { ctx.fillStyle = i % 2 ? '#ffd040' : '#ff8a2a'; ctx.beginPath(); ctx.arc(x + Math.cos(i * 2.4 + t * 20) * 26, y + Math.sin(i * 1.7 + t * 23) * 26, 6, 0, TAU); ctx.fill(); }
        if (t > 3) { ctx.fillStyle = 'rgba(255,236,170,' + clamp(1 - (t - 3) / 0.8, 0, 1) + ')'; ctx.fillRect(0, 0, W, H); }
      },
      title: function (ctx, t, d, run) {
        if (t < 3.2) return;
        var K = Intro.kit;
        ctx.save(); ctx.globalAlpha = run.alpha; ctx.textAlign = 'center'; ctx.fillStyle = '#ffd75a'; ctx.strokeStyle = '#5a1a10'; ctx.lineWidth = 14; ctx.font = 'bold 104px ' + K.HEAVY;
        ctx.strokeText('POWDERKEG POINT', K.VW / 2, 250); ctx.fillText('POWDERKEG POINT', K.VW / 2, 250); ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('pb_powderkeg', {
      sky: { top: '#4388ee', horizon: '#fff0d0', sun: [-0.42, 0.72, 0.55], clouds: 0.2, tint: '#fff2dc' },
      camera: [[-22, 13, 40], [0, 11, 0], 46],
      build: function (parts, k) {
        k.box([0, -1, 0], [400, 1, 400], '#1f6fae');
        k.box([0, 3, 0], [60, 7, 40], '#c24a2e'); k.box([0, 8, -4], [44, 3, 26], '#e47244');
        k.box([0, 14, -6], [26, 9, 14], '#30303c', { m: 'metal' }); k.box([0, 18.9, -6], [26.6, 0.8, 14.6], '#f4ba2e', { m: 'metal' }); k.box([0, 21, -6], [26, 3.4, 11], '#404050', { m: 'metal' });
        [-10, 10].forEach(function (x) { k.box([x, 15.6, -6], [2, 12.6, 14.7], '#f4ba2e', { m: 'metal' }); });
        k.shape('cyl', [0, 13.6, 1.4], [7, 1, 7], '#7a828c', { r: [PI / 2, 0, 0], m: 'metal' });
        k.player(-9, 14, 2.6, { y: 6.5, anim: 'run', time: 0.3, face: 'face_grin' });
      }
    });
  }
})(window);
