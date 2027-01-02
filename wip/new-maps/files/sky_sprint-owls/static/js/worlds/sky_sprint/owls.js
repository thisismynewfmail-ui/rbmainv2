/* Parliament of Owls (app/game/maps/events/sky_sprint/owls.py): an ancient
   wood at midnight where owls as tall as towers sit in judgement.  This script
   carries what moves there, how the course's machines look, the browser's half
   of its own (app/game/worlds/area_rules/sky_sprint/owls.py), its sounds, its
   arrival scene and its world-page picture.

   The owls and their business
     owls_head      an owl's head: the face, the eyes and their lids (which keep
                    time with its gaze), the wig, cap, nightcap or spectacles
     owls_judge     the Judge's eyes and brows, and what they say when the gavel
                    comes down
     owls_gavel     the gavel; owls_scales the beam, the chains, the other pan
     owls_clerk     the hedgehog clerk at their stump
     owls_public    the public gallery, turning their heads to follow the race
     owls_accused   a very small mouse in a very small dock
     owls_pigeon    somebody who is not an owl
     owls_prisoner  the cells' guests (a mouse, a snail, that pigeon's cousin)
     owls_mice      the mice going home by lantern-light
     owls_weaver    the spider who takes the minutes
     owls_mender, owls_reader, owls_ladder, owls_knock, owls_frog,
     owls_periscope, owls_treasure   what goes on in corners
   Light, weather and cloth
     owls_moon      the moon: a shadow across it until it is full
     owls_stars     the stars, and an owl among them that lights when somebody
                    is caught
     owls_dark      eyes in the wood; owls_bats; owls_moths; owls_motes
     owls_lantern, owls_shaft, owls_glowworms, owls_well, owls_fireflies,
     owls_ring, owls_ripples, owls_leaffall, owls_gale, owls_sock,
     owls_banner, owls_clock, owls_acorns, owls_leaves (the full moon's)

   Every animal here is made of blocks. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, H = Math.PI / 2;
  var AMBER = '#ffb52a', LAMP = '#ffd27a', CREAM = '#fff0d2', INK = '#17141c', GOLD = '#eec152', GOLD_D = '#b4862a';
  var IRON = '#2c3040', WIG = '#f2f4f0', WIG_D = '#c9d2d6', SILVER = '#c4d6e2', SCARLET = '#d02234', GLOW = '#7affe0';
  var COURT = ['#d23a48', '#e8a83c', '#62b04c', '#34b0a4', '#4c86d8', '#8a62cc', '#d85a9a'];
  var caught = -99;                       // when an owl last caught somebody

  // ============================================================= pictures
  var T = global.Textures;
  if (T && T.registerPainter) {
    var S = T.CELL || 128;
    var seeded = function (seed) {
      var s = seed;
      return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
    };
    // bark: long furrows, a knot or two, a thread of moss (laid over any wood)
    T.registerPainter('owls_bark', function (c) {
      var r = seeded(911);
      c.clearRect(0, 0, S, S);
      for (var i = 0; i < 34; i++) {
        var x = r() * S, w = 1.4 + r() * 3.8, y = r() * S * 0.7 - 10, h = 30 + r() * 90;
        c.fillStyle = r() < 0.6 ? 'rgba(18,10,18,0.36)' : 'rgba(255,232,214,0.20)';
        c.beginPath(); c.moveTo(x, y);
        c.quadraticCurveTo(x + w * 2.2, y + h * 0.5, x + (r() - 0.5) * 6, y + h);
        c.quadraticCurveTo(x - w * 1.2, y + h * 0.5, x, y); c.fill();
      }
      for (i = 0; i < 2; i++) {
        var kx = 20 + r() * 88, ky = 24 + r() * 80;
        c.strokeStyle = 'rgba(18,10,18,0.45)'; c.lineWidth = 2.4;
        c.beginPath(); c.ellipse(kx, ky, 8, 13, 0, 0, TAU); c.stroke();
        c.beginPath(); c.ellipse(kx, ky, 4, 7, 0, 0, TAU); c.stroke();
      }
      for (i = 0; i < 14; i++) {
        c.fillStyle = 'rgba(80,210,160,0.20)';
        c.beginPath(); c.arc(r() * S, r() * S, 2 + r() * 5, 0, TAU); c.fill();
      }
    });
    // the same, for a root or a bough: flecks that run no way in particular
    T.registerPainter('owls_limb', function (c) {
      var r = seeded(271);
      c.clearRect(0, 0, S, S);
      for (var i = 0; i < 150; i++) {
        var x = r() * S, y = r() * S, a = r() * TAU, l = 3 + r() * 8;
        c.strokeStyle = r() < 0.62 ? 'rgba(18,10,18,0.30)' : 'rgba(255,232,214,0.17)'; c.lineWidth = 1.5 + r() * 2.5;
        c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke();
      }
      for (i = 0; i < 12; i++) { c.fillStyle = 'rgba(80,210,160,0.22)'; c.beginPath(); c.arc(r() * S, r() * S, 1.5 + r() * 3.5, 0, TAU); c.fill(); }
    });
    // planed wood: a grain in long waves, and the joints of the boards
    T.registerPainter('owls_grain', function (c) {
      var r = seeded(613);
      c.clearRect(0, 0, S, S);
      for (var i = 0; i < 26; i++) {
        var y = i * 5 + r() * 2;
        c.strokeStyle = i % 4 ? 'rgba(70,34,10,0.20)' : 'rgba(255,238,206,0.30)'; c.lineWidth = i % 4 ? 1.3 : 2;
        c.beginPath();
        for (var x = 0; x <= S; x += 8) { var yy = y + Math.sin(x * 0.05 + i * 0.7) * 2.2; if (x) c.lineTo(x, yy); else c.moveTo(x, yy); }
        c.stroke();
      }
      c.fillStyle = 'rgba(60,28,8,0.34)'; c.fillRect(0, 0, S, 3); c.fillRect(0, 63, S, 3); c.fillRect(42, 0, 2, 64); c.fillRect(92, 64, 2, 64);
      [[24, 34], [104, 98]].forEach(function (k) { c.strokeStyle = 'rgba(70,34,10,0.5)'; c.lineWidth = 2; c.beginPath(); c.ellipse(k[0], k[1], 7, 4, 0, 0, TAU); c.stroke(); c.beginPath(); c.ellipse(k[0], k[1], 3, 1.6, 0, 0, TAU); c.stroke(); });
    });
    // leaves: big ones, overlapping, dark under and bright over
    T.registerPainter('owls_leaves', function (c) {
      var r = seeded(417);
      c.clearRect(0, 0, S, S);
      for (var i = 0; i < 64; i++) {
        var a = r() * TAU, l = 12 + r() * 10, dark = i < 30, x = r() * S, y = r() * S;
        c.fillStyle = dark ? 'rgba(2,24,38,0.42)' : (r() < 0.62 ? 'rgba(140,244,206,0.26)' : 'rgba(226,255,238,0.34)');
        for (var wx = -1; wx <= 1; wx++) {
          for (var wy = -1; wy <= 1; wy++) {
            c.save(); c.translate(x + wx * S, y + wy * S); c.rotate(a);
            c.beginPath(); c.moveTo(-l, 0); c.quadraticCurveTo(-l * 0.1, -l * 0.72, l, 0); c.quadraticCurveTo(-l * 0.1, l * 0.72, -l, 0); c.fill();
            if (!dark) { c.strokeStyle = 'rgba(2,40,48,0.4)'; c.lineWidth = 1.4; c.beginPath(); c.moveTo(-l, 0); c.lineTo(l * 0.8, 0); c.stroke(); }
            c.restore();
          }
        }
      }
    });
    // one feather: a shaft, barbs either side, a pale tip and dark bars
    T.registerPainter('owls_vane', function (c) {
      c.clearRect(0, 0, S, S);
      c.fillStyle = 'rgba(30,14,6,0.20)';
      for (var i = 0; i < 4; i++) {
        c.beginPath(); c.moveTo(0, 16 + i * 30); c.lineTo(64, 28 + i * 30); c.lineTo(128, 16 + i * 30);
        c.lineTo(128, 27 + i * 30); c.lineTo(64, 39 + i * 30); c.lineTo(0, 27 + i * 30); c.fill();
      }
      c.strokeStyle = 'rgba(20,10,6,0.16)'; c.lineWidth = 1.4;
      for (i = -6; i < 26; i++) {
        c.beginPath(); c.moveTo(64, i * 6 + 8); c.lineTo(0, i * 6 - 18); c.moveTo(64, i * 6 + 8); c.lineTo(128, i * 6 - 18); c.stroke();
      }
      c.fillStyle = 'rgba(255,248,232,0.32)'; c.fillRect(0, 112, 128, 16);
      c.fillStyle = 'rgba(255,250,240,0.55)'; c.fillRect(61, 0, 6, 128);
      c.fillStyle = 'rgba(20,10,6,0.30)'; c.fillRect(0, 0, 128, 7); c.fillRect(0, 0, 5, 128); c.fillRect(123, 0, 5, 128);
    });
    // a great feather's vane, seen from above: bars and barbs, no shaft
    T.registerPainter('owls_barb', function (c) {
      c.clearRect(0, 0, S, S);
      c.strokeStyle = 'rgba(40,24,10,0.20)'; c.lineWidth = 1.5;
      for (var i = -10; i < 24; i++) { c.beginPath(); c.moveTo(0, i * 8); c.lineTo(128, i * 8 + 40); c.stroke(); }
      c.fillStyle = 'rgba(255,255,255,0.28)'; c.fillRect(0, 0, 128, 10); c.fillRect(0, 118, 128, 10);
    });
    // the rings of a felled tree
    T.registerPainter('owls_rings', function (c) {
      c.clearRect(0, 0, S, S);
      for (var k = 0; k < 13; k++) {
        c.strokeStyle = k % 3 ? 'rgba(110,60,26,0.34)' : 'rgba(80,38,14,0.55)'; c.lineWidth = k % 3 ? 1.6 : 2.6;
        c.beginPath();
        for (var j = 0; j <= 40; j++) {
          var a = j / 40 * TAU, rr = 4 + k * 5 + Math.sin(a * 3 + k * 0.4) * (1 + k * 0.12);
          if (j) c.lineTo(62 + Math.cos(a) * rr, 66 + Math.sin(a) * rr); else c.moveTo(62 + Math.cos(a) * rr, 66 + Math.sin(a) * rr);
        }
        c.stroke();
      }
      c.strokeStyle = 'rgba(80,38,14,0.5)'; c.lineWidth = 1.6;
      [0.5, 2.3, 4.4].forEach(function (a) { c.beginPath(); c.moveTo(62, 66); c.lineTo(62 + Math.cos(a) * 58, 66 + Math.sin(a) * 58); c.stroke(); });
    });
    // a leaf to hide under, and the mark it leaves on the ground
    T.registerPainter('owls_leaf', function (c) {
      c.clearRect(0, 0, S, S);
      c.strokeStyle = 'rgba(210,255,190,0.65)'; c.lineWidth = 5;
      c.beginPath(); c.moveTo(64, 0); c.lineTo(64, 128); c.stroke();
      c.lineWidth = 3;
      for (var i = 0; i < 7; i++) {
        var y = 12 + i * 17;
        c.beginPath(); c.moveTo(64, y); c.quadraticCurveTo(30, y + 2, 4, y - 14); c.moveTo(64, y); c.quadraticCurveTo(98, y + 2, 124, y - 14); c.stroke();
      }
      c.fillStyle = 'rgba(10,60,34,0.28)'; c.fillRect(0, 0, 6, 128); c.fillRect(122, 0, 6, 128);
    });
    T.registerPainter('owls_leafmark', function (c) {
      c.clearRect(0, 0, S, S);
      c.fillStyle = 'rgba(122,255,190,0.80)'; c.strokeStyle = 'rgba(122,255,190,0.9)'; c.lineWidth = 5;
      c.strokeRect(5, 5, 118, 118);
      c.beginPath(); c.moveTo(64, 20); c.quadraticCurveTo(112, 48, 64, 108); c.quadraticCurveTo(16, 48, 64, 20); c.fill();
      c.strokeStyle = 'rgba(16,70,60,0.95)'; c.lineWidth = 4;
      c.beginPath(); c.moveTo(64, 26); c.lineTo(64, 116); c.moveTo(64, 56); c.lineTo(84, 44); c.moveTo(64, 56); c.lineTo(44, 44);
      c.moveTo(64, 78); c.lineTo(82, 64); c.moveTo(64, 78); c.lineTo(46, 64); c.stroke();
    });
    // an eye: the amber, its spokes and its dark rim (the pupil is a block)
    T.registerPainter('owls_eye', function (c) {
      var g = c.createRadialGradient(64, 64, 14, 64, 64, 66);
      g.addColorStop(0, '#ffe67a'); g.addColorStop(0.55, '#ffb81e'); g.addColorStop(0.82, '#f07a10'); g.addColorStop(1, '#4a1c08');
      c.fillStyle = '#2a140c'; c.fillRect(0, 0, S, S);
      c.fillStyle = g; c.beginPath(); c.arc(64, 64, 60, 0, TAU); c.fill();
      c.strokeStyle = 'rgba(150,60,8,0.45)'; c.lineWidth = 2;
      for (var k = 0; k < 30; k++) {
        var a = k / 30 * TAU;
        c.beginPath(); c.moveTo(64 + Math.cos(a) * 24, 64 + Math.sin(a) * 24); c.lineTo(64 + Math.cos(a) * (46 + (k % 3) * 5), 64 + Math.sin(a) * (46 + (k % 3) * 5)); c.stroke();
      }
    });
    T.registerPainter('owls_pupil', function (c) {
      c.clearRect(0, 0, S, S);
      c.fillStyle = '#0a070c'; c.beginPath(); c.arc(64, 64, 60, 0, TAU); c.fill();
      c.fillStyle = '#ffffff'; c.beginPath(); c.arc(84, 42, 14, 0, TAU); c.fill();
      c.fillStyle = 'rgba(255,255,255,0.7)'; c.beginPath(); c.arc(46, 84, 6, 0, TAU); c.fill();
    });
    // the disc of feathers round an eye
    T.registerPainter('owls_face', function (c) {
      c.clearRect(0, 0, S, S);
      for (var k = 0; k < 44; k++) {
        var a = k / 44 * TAU;
        c.strokeStyle = k % 2 ? 'rgba(90,50,24,0.26)' : 'rgba(255,255,255,0.30)'; c.lineWidth = 3;
        c.beginPath(); c.moveTo(64 + Math.cos(a) * 30, 64 + Math.sin(a) * 30); c.lineTo(64 + Math.cos(a + 0.1) * 88, 64 + Math.sin(a + 0.1) * 88); c.stroke();
      }
    });
    // a roll of a wig, end on
    T.registerPainter('owls_curl', function (c) {
      c.fillStyle = '#f4f6f2'; c.fillRect(0, 0, S, S);
      c.strokeStyle = '#a9b8c2'; c.lineWidth = 7;
      c.beginPath();
      for (var j = 0; j <= 90; j++) {
        var a = j / 90 * TAU * 2.6, r = 6 + j * 0.56;
        if (j) c.lineTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r); else c.moveTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r);
      }
      c.stroke();
      c.strokeStyle = 'rgba(150,168,180,0.6)'; c.lineWidth = 6; c.strokeRect(3, 3, 122, 122);
    });
    // the House's arms: an owl on a gavel under a moon
    T.registerPainter('owls_crest', function (c) {
      c.clearRect(0, 0, S, S);
      c.strokeStyle = GOLD; c.lineWidth = 5; c.strokeRect(6, 6, 116, 116);
      c.fillStyle = GOLD;
      c.beginPath(); c.moveTo(38, 40); c.lineTo(46, 26); c.lineTo(56, 36); c.lineTo(72, 36); c.lineTo(82, 26); c.lineTo(90, 40);
      c.lineTo(92, 74); c.quadraticCurveTo(64, 104, 36, 74); c.fill();
      c.fillStyle = '#2a1a10'; c.beginPath(); c.arc(52, 50, 9, 0, TAU); c.arc(76, 50, 9, 0, TAU); c.fill();
      c.fillStyle = '#fff6d0'; c.beginPath(); c.arc(52, 50, 4, 0, TAU); c.arc(76, 50, 4, 0, TAU); c.fill();
      c.fillStyle = '#2a1a10'; c.beginPath(); c.moveTo(59, 58); c.lineTo(69, 58); c.lineTo(64, 70); c.fill();
      c.fillStyle = GOLD; c.fillRect(26, 100, 76, 7); c.fillRect(20, 94, 14, 19);
    });
    // how it is done: a mouse running past shut eyes; one stock still under open
    var eyes = function (c, open) {
      [38, 90].forEach(function (x) {
        c.fillStyle = '#8a5a34'; c.beginPath(); c.arc(x, 34, 25, 0, TAU); c.fill();
        if (open) {
          c.fillStyle = '#ffb81e'; c.beginPath(); c.arc(x, 34, 19, 0, TAU); c.fill();
          c.fillStyle = '#100c10'; c.beginPath(); c.arc(x, 34, 9, 0, TAU); c.fill();
        } else {
          c.strokeStyle = '#2a160c'; c.lineWidth = 5; c.beginPath(); c.arc(x, 30, 16, 0.25, Math.PI - 0.25); c.stroke();
        }
      });
      c.fillStyle = '#e8a832'; c.beginPath(); c.moveTo(56, 40); c.lineTo(72, 40); c.lineTo(64, 56); c.fill();
    };
    var mouseGlyph = function (c, x, y, run) {
      c.fillStyle = '#4a4654';
      c.beginPath(); c.ellipse(x, y, 17, 10, run ? -0.18 : 0, 0, TAU); c.fill();
      c.beginPath(); c.arc(x + 16, y - 8, 8, 0, TAU); c.arc(x + 12, y - 16, 6, 0, TAU); c.fill();
      c.strokeStyle = '#4a4654'; c.lineWidth = 4;
      c.beginPath(); c.moveTo(x - 16, y); c.quadraticCurveTo(x - 32, y - (run ? 16 : -4), x - 40, y - (run ? 6 : -8)); c.stroke();
      c.beginPath();
      if (run) { c.moveTo(x - 10, y + 6); c.lineTo(x - 22, y + 14); c.moveTo(x + 8, y + 6); c.lineTo(x + 20, y + 13); }
      else { c.moveTo(x - 9, y + 6); c.lineTo(x - 9, y + 15); c.moveTo(x + 8, y + 6); c.lineTo(x + 8, y + 15); }
      c.stroke();
    };
    T.registerPainter('owls_run', function (c) {
      c.fillStyle = '#d8f2dc'; c.fillRect(0, 0, S, S); eyes(c, false); mouseGlyph(c, 70, 100, true);
      c.strokeStyle = '#2f8a56'; c.lineWidth = 5;
      [86, 98, 110].forEach(function (y) { c.beginPath(); c.moveTo(6, y); c.lineTo(22, y); c.stroke(); });
    });
    T.registerPainter('owls_freeze', function (c) {
      c.fillStyle = '#ffd8cc'; c.fillRect(0, 0, S, S); eyes(c, true); mouseGlyph(c, 60, 100, false);
      c.fillStyle = '#c8281e'; c.font = 'bold 34px Verdana, sans-serif'; c.textAlign = 'center'; c.fillText('!', 108, 110);
    });
    T.registerPainter('owls_moult', function (c) {
      c.fillStyle = '#e6f2f8'; c.fillRect(0, 0, S, S);
      c.save(); c.translate(64, 48); c.rotate(0.5);
      c.fillStyle = '#d8a058'; c.beginPath(); c.moveTo(-46, 0); c.quadraticCurveTo(0, -26, 48, 0); c.quadraticCurveTo(0, 26, -46, 0); c.fill();
      c.strokeStyle = '#6a3a18'; c.lineWidth = 4; c.beginPath(); c.moveTo(-58, 0); c.lineTo(44, 0); c.stroke(); c.restore();
      c.fillStyle = '#20304a'; c.font = 'bold 17px Verdana, sans-serif'; c.textAlign = 'center';
      c.fillText('MIND THE', 64, 104); c.fillText('FEATHERS', 64, 122);
    });
    T.registerPainter('owls_ticket', function (c) {
      c.fillStyle = '#ffffff'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#d02234'; c.fillRect(0, 0, S, 40); c.fillStyle = '#fff'; c.font = 'bold 20px Verdana'; c.textAlign = 'center';
      c.fillText('YOUR NO.', 64, 28); c.fillStyle = INK; c.font = 'bold 24px Verdana'; c.fillText('9999999', 64, 88);
    });
    T.registerPainter('owls_poster', function (c) {
      c.fillStyle = '#f2e2b8'; c.fillRect(0, 0, S, S); c.strokeStyle = '#6a4a2a'; c.lineWidth = 5; c.strokeRect(4, 4, 120, 120);
      c.fillStyle = '#d8902a'; c.beginPath(); c.moveTo(22, 88); c.lineTo(106, 88); c.lineTo(64, 34); c.fill();
      c.fillStyle = '#ffe07a'; [[50, 74, 8], [74, 78, 6], [64, 56, 5]].forEach(function (h) { c.beginPath(); c.arc(h[0], h[1], h[2], 0, TAU); c.fill(); });
      c.fillStyle = '#6a2a1a'; c.font = 'bold 15px Verdana'; c.textAlign = 'center'; c.fillText('VISIT CHEESE', 64, 110);
    });
    // shelves of books, two rows to a picture; and of pellets
    var books = function (seed) {
      return function (c) {
        var r = seeded(seed), tints = ['#c23a4a', '#2f6fb0', '#3f8a6c', '#e8a83c', '#6a46a4', '#c8693a', '#e8dcc0', '#2a8a94', '#8e2a4a'];
        c.fillStyle = '#2a120e'; c.fillRect(0, 0, S, S);
        for (var row = 0; row < 2; row++) {
          var base = 60 + row * 64, x = 3;
          while (x < 122) {
            var w = 6 + r() * 8, h = 38 + r() * 14, col = tints[Math.floor(r() * tints.length)];
            if (r() < 0.08) { x += w; continue; }
            c.fillStyle = col; c.fillRect(x, base - h, w - 1, h);
            c.fillStyle = 'rgba(255,240,200,0.75)'; c.fillRect(x + 1, base - h + 7, w - 3, 3); c.fillRect(x + 1, base - 12, w - 3, 2);
            c.fillStyle = 'rgba(0,0,0,0.28)'; c.fillRect(x + w - 3, base - h, 2, h);
            x += w;
          }
          c.fillStyle = '#a4543a'; c.fillRect(0, base, S, 5);
        }
      };
    };
    T.registerPainter('owls_books', books(33));
    T.registerPainter('owls_books2', books(77));
    T.registerPainter('owls_books3', books(1201));
    T.registerPainter('owls_pellets', function (c) {
      var r = seeded(55);
      c.fillStyle = '#2a120e'; c.fillRect(0, 0, S, S);
      for (var row = 0; row < 2; row++) {
        var base = 60 + row * 64;
        for (var k = 0; k < 3; k++) {
          var x = 22 + k * 42;
          c.fillStyle = '#8a8078'; c.beginPath(); c.ellipse(x, base - 15, 17, 14, 0, 0, TAU); c.fill();
          for (var f = 0; f < 22; f++) { c.fillStyle = r() < 0.5 ? '#6a6058' : '#a89e92'; c.fillRect(x - 15 + r() * 28, base - 27 + r() * 22, 4, 3); }
          c.fillStyle = '#fff6d8'; c.fillRect(x - 12, base - 6, 24, 9);
          c.fillStyle = '#ffd24a'; c.strokeStyle = '#ffd24a'; c.lineWidth = 3;
          var what = (k + row) % 3;
          if (what === 0) { c.beginPath(); c.arc(x - 4, base - 34, 5, 0, TAU); c.stroke(); c.fillRect(x, base - 36, 14, 3); c.fillRect(x + 9, base - 34, 3, 5); }
          else if (what === 1) { c.beginPath(); c.moveTo(x - 11, base - 28); c.lineTo(x - 11, base - 42); c.lineTo(x - 4, base - 35); c.lineTo(x, base - 44); c.lineTo(x + 5, base - 35); c.lineTo(x + 11, base - 42); c.lineTo(x + 11, base - 28); c.fill(); }
          else { c.beginPath(); c.ellipse(x - 6, base - 34, 5, 7, 0, 0, TAU); c.fill(); c.fillRect(x - 2, base - 36, 15, 3); }
        }
        c.fillStyle = '#a4543a'; c.fillRect(0, base, S, 5);
      }
    });
    T.registerPainter('owls_text', function (c) {
      var r = seeded(9);
      c.fillStyle = 'rgba(70,46,30,0.6)';
      for (var i = 0; i < 13; i++) {
        var y = 12 + i * 8.6, x = 10;
        if (i === 6) continue;
        while (x < 112) { var w = 5 + r() * 14; if (x + w > 118) break; c.fillRect(x, y, w, 3); x += w + 4; }
      }
    });
    // webs: one to land on, and one with the minutes written in it
    var spin = function (c, rings, hub) {
      c.clearRect(0, 0, S, S);
      c.strokeStyle = 'rgba(244,252,255,0.95)'; c.lineWidth = 2.2;
      for (var k = 0; k < 12; k++) { var a = k / 12 * TAU + 0.13; c.beginPath(); c.moveTo(64, 64); c.lineTo(64 + Math.cos(a) * 63, 64 + Math.sin(a) * 63); c.stroke(); }
      c.lineWidth = 1.8;
      for (var q = hub; q <= rings; q++) {
        c.beginPath();
        for (var j = 0; j <= 12; j++) {
          var b = j / 12 * TAU + 0.13, rr = q * 60 / rings, m = b - TAU / 24;
          if (j) c.quadraticCurveTo(64 + Math.cos(m) * rr * 0.86, 64 + Math.sin(m) * rr * 0.86, 64 + Math.cos(b) * rr, 64 + Math.sin(b) * rr);
          else c.moveTo(64 + Math.cos(b) * rr, 64 + Math.sin(b) * rr);
        }
        c.stroke();
      }
    };
    T.registerPainter('owls_web', function (c) { spin(c, 7, 1); });
    T.registerPainter('owls_minutes', function (c) {
      spin(c, 8, 5);
      c.fillStyle = 'rgba(250,254,255,0.98)'; c.font = 'bold 17px Verdana, sans-serif'; c.textAlign = 'center';
      c.fillText('THE OWLS', 64, 54); c.fillText('SAID', 64, 72); c.fillText('WHO.', 64, 90);
    });
    T.registerPainter('owls_z', function (c) {
      c.clearRect(0, 0, S, S);
      c.strokeStyle = '#1a3a5a'; c.lineWidth = 30; c.lineJoin = 'miter';
      for (var k = 0; k < 2; k++) {
        c.beginPath(); c.moveTo(28, 30); c.lineTo(98, 30); c.lineTo(30, 98); c.lineTo(100, 98); c.stroke();
        c.strokeStyle = '#dff4ff'; c.lineWidth = 17;
      }
    });
    T.registerPainter('owls_mothwing', function (c) {
      c.clearRect(0, 0, S, S);
      c.strokeStyle = 'rgba(255,240,200,0.6)'; c.lineWidth = 4;
      for (var i = 0; i < 5; i++) { c.beginPath(); c.moveTo(64, 0); c.lineTo(8 + i * 28, 128); c.stroke(); }
      [[64, 76, 30]].forEach(function (e) {
        c.fillStyle = '#2a1840'; c.beginPath(); c.arc(e[0], e[1], e[2], 0, TAU); c.fill();
        c.fillStyle = '#ffb52a'; c.beginPath(); c.arc(e[0], e[1], e[2] * 0.72, 0, TAU); c.fill();
        c.fillStyle = '#14100c'; c.beginPath(); c.arc(e[0], e[1], e[2] * 0.36, 0, TAU); c.fill();
        c.fillStyle = '#fff'; c.beginPath(); c.arc(e[0] + 8, e[1] - 8, 4, 0, TAU); c.fill();
      });
      c.fillStyle = 'rgba(42,24,64,0.6)'; c.fillRect(0, 118, 128, 10);
    });
  }

  // ================================================================= rigs
  var R = global.Rigs, M = global.SkyMachines;
  if (R) {
    var frame = R.frame, child = R.child, point = R.point, hash = R.hash, approach = R.approach, clamp = R.clamp, wander = R.wander;
    var smooth = function (f) { f = clamp(f, 0, 1); return f * f * (3 - 2 * f); };
    var lerp = function (a, b, f) { return a + (b - a) * f; };
    var mod = function (a, n) { return ((a % n) + n) % n; };
    var N = { m: 'neon' }, METAL = { m: 'metal' };
    /* One of the race's clocks (the wall's, where there is no race on). */
    var clock = function (ctx, which, t) {
      var c = ctx && ctx.clocks ? ctx.clocks() : null;
      return c && c[which] !== undefined ? c[which] : t;
    };
    var twistOn = function (ctx) { var tw = ctx && ctx.twist ? ctx.twist() : null; return !!(tw && tw.on); };
    var say = function (ctx, name, at, vol) { if (ctx && ctx.sound) ctx.sound(name, at, vol); };
    var near = function (ctx, at, radius, dy) {
      var best = null, bd = radius, list = ctx && ctx.players ? ctx.players() : [];
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos;
        if (!q) continue;
        var d = Math.hypot(q[0] - at[0], q[2] - at[2]);
        if (d < bd && Math.abs(q[1] - at[1]) < (dy || 14)) { bd = d; best = list[i]; }
      }
      return best;
    };
    var turnTo = function (from, yaw, to) {
      var a = Math.atan2(to[0] - from[0], to[2] - from[2]) - yaw;
      while (a > Math.PI) a -= TAU;
      while (a < -Math.PI) a += TAU;
      return a;
    };
    /* How open a bench's eyes are at beat time ``b``: g = [period, shut, wake,
       phase] (as the gaze has them). */
    var lids = function (g, b) {
      var x = mod(b + g[3], g[0]) / g[0];
      if (x < g[1]) return { lid: x > 0.035 ? 0 : 1 - x / 0.035, stare: false, wake: 0, x: x };
      if (x < g[1] + g[2]) {
        var f = (x - g[1]) / g[2];
        return { lid: 0.34 * f + 0.2 * Math.pow(Math.sin(f * 9 * Math.PI), 2) * f, stare: false, wake: f, x: x };
      }
      return { lid: Math.min(1, 0.4 + (x - g[1] - g[2]) / 0.02), stare: true, wake: 1, x: x };
    };

    // ----------------------------------------------------- an owl's head
    /* ``f`` stands on the neck, facing +z, a unit to a unit of the owl's own
       size.  o: c its colours, lid 0..1, glow 0..1 (the warning), look [x, y]
       where the pupils are, jaw 0..1, hat, cross how hard it frowns. */
    var TUFTS = { '#a06a3c': 1, '#7c5446': 1, '#8e9cac': 1, '#c0623a': 1 };
    var head = function (pen, f, o) {
      var c = o.c, lid = o.lid, look = o.look || [0, 0], fine = pen.near !== false;
      pen.part(f, 'box', [0, 1.8, 0], [4.9, 3.6, 4.2], c[0]);
      pen.part(f, 'box', [0, 3.75, -0.1], [4.2, 0.8, 3.5], c[1]);
      pen.part(f, 'box', [0, 1.9, -2.2], [4.0, 3.0, 0.5], c[2], { dec: 'owls_vane' });
      pen.part(f, 'box', [2.5, 1.6, 0.4], [0.5, 2.9, 2.9], c[6]);
      pen.part(f, 'box', [-2.5, 1.6, 0.4], [0.5, 2.9, 2.9], c[6]);
      for (var s = -1; s <= 1; s += 2) {
        var d = child(f, [s * 1.2, 1.75, 2.1], 0, s * 0.14, s * -0.07);
        pen.part(d, 'box', [0, 0, 0], [2.7, 3.15, 0.4], c[6]);
        pen.part(d, 'box', [0, 0.02, 0.16], [2.36, 2.76, 0.36], c[5], { dec: 'owls_face' });
        pen.part(d, 'box', [0, 0.1, 0.32], [1.72, 1.72, 0.26], '#2a160e');
        if (lid > 0.02) {
          pen.part(d, 'box', [0, 0.1, 0.42], [1.5, 1.5, 0.24], '#ffb81e', { m: 'neon', dec: 'owls_eye' });
          var p = 0.62 + (o.wide || 0) * 0.2;
          pen.part(d, 'box', [look[0] * 0.3, 0.1 + look[1] * 0.24, 0.56], [p, p, 0.06], '#0a070c', { a: -1, dec: 'owls_pupil' });
        }
        if (lid < 0.98) {
          // the lids, meeting a little under the middle, and their lashes
          var up = 1.62 * (1 - lid) * 0.72, lo = 1.62 * (1 - lid) * 0.30;
          pen.part(d, 'box', [0, 0.91 - up / 2, 0.52], [1.62, up, 0.34], c[3]);
          pen.part(d, 'box', [0, -0.71 + lo / 2, 0.52], [1.62, lo, 0.34], c[4]);
          pen.part(d, 'box', [0, 0.91 - up, 0.6], [1.7, 0.13, 0.34], o.glow > 0.02 ? '#ffd23a' : '#2a160e', o.glow > 0.02 ? { m: 'neon' } : null);
        }
        var b = child(f, [s * 1.35, 3.25, 2.05], -0.15, s * 0.1, s * (0.26 + (o.cross || 0) * 0.2));
        pen.part(b, 'box', [0, 0, 0.15], [2.5, 0.62, 0.9], c[2]);
        pen.part(b, 'box', [s * 0.2, 0.34, 0.05], [2.1, 0.4, 0.8], c[1]);
        if (TUFTS[c[0]] && o.hat !== 'cap' && o.hat !== 'nightcap') {
          var e = child(f, [s * 1.95, 3.9, 0.3], 0, 0, s * -0.42);
          pen.part(e, 'box', [0, 0.6, 0], [1.1, 1.6, 0.8], c[1]);
          pen.part(e, 'box', [s * 0.1, 1.6, 0], [0.7, 1.2, 0.6], c[2]);
          pen.part(e, 'box', [s * 0.16, 2.3, 0], [0.36, 0.7, 0.4], c[6]);
        }
      }
      pen.part(f, 'box', [0, 1.3, 2.62], [0.86, 1.0, 0.8], c[7]);
      pen.part(f, 'box', [0, 0.78, 2.78], [0.58, 0.66, 0.66], c[7]);
      pen.part(f, 'box', [0, 0.42, 2.84], [0.34, 0.4, 0.4], '#2a262c');
      if (o.jaw > 0.03) pen.part(child(f, [0, 0.9, 2.4], 0.3 + o.jaw * 0.7, 0, 0), 'box', [0, -0.24, 0.3], [0.52, 0.24, 0.8], c[7]);
      hats(pen, f, o, fine);
    };
    /* What an owl has on its head. */
    var hats = function (pen, f, o, fine) {
      var k, s, hat = o.hat;
      if (hat === 'wig' || hat === 'wigs') {
        var long = hat === 'wigs' ? 5 : 3;
        pen.part(f, 'box', [0, 4.1, -0.25], [4.7, 0.9, 3.7], WIG);
        pen.part(f, 'box', [0, 4.62, -0.25], [0.5, 0.3, 3.5], WIG_D);
        for (k = 0; k < 5; k++) pen.part(f, 'box', [(k - 2) * 0.98, 3.95 + (k % 2) * 0.1, 1.75], [0.94, 0.9, 0.9], k % 2 ? WIG_D : WIG, { dec: 'owls_curl' });
        for (s = -1; s <= 1; s += 2) {
          for (k = 0; k < long; k++) {
            pen.part(child(f, [s * (2.78 + k * 0.05), 3.4 - k * 0.86, 0.35], 0, 0, s * 0.06), 'box', [0, 0, 0], [0.9, 0.82, 2.5], k % 2 ? WIG_D : WIG, { dec: 'owls_curl' });
          }
        }
        pen.part(f, 'box', [0, 2.2, -2.7], [0.7, 2.6, 0.6], WIG);
        pen.part(f, 'box', [0, 2.9, -2.9], [1.8, 0.6, 0.4], INK);
      } else if (hat === 'cap') {
        pen.part(f, 'box', [0, 4.2, -0.1], [4.6, 1.0, 3.9], '#20345e');
        pen.part(f, 'box', [0, 3.75, 1.9], [4.4, 0.3, 1.5], INK, { rx: 0.2 });
        pen.part(f, 'box', [0, 3.95, -0.1], [4.7, 0.34, 4.0], GOLD, METAL);
        pen.part(f, 'box', [0, 4.45, 1.9], [0.9, 0.9, 0.2], GOLD, { m: 'metal', dec: 'owls_crest' });
      } else if (hat === 'nightcap') {
        pen.part(f, 'box', [0, 3.95, 0], [4.9, 0.8, 4.2], '#f4f0e8');
        var g = child(f, [0, 4.3, 0], 0, 0, 0.35 + Math.sin(o.t * 1.1) * 0.05);
        pen.part(g, 'box', [0, 0.7, 0], [3.9, 1.5, 3.3], SCARLET);
        pen.part(g, 'box', [0, 1.35, 0], [4.0, 0.34, 3.4], '#f4f0e8');
        g = child(g, [0.3, 1.5, 0], 0, 0, 0.6);
        pen.part(g, 'box', [0, 0.8, 0], [2.6, 1.6, 2.2], SCARLET);
        g = child(g, [0.2, 1.5, 0], 0, 0, 0.7);
        pen.part(g, 'box', [0, 0.7, 0], [1.4, 1.5, 1.2], SCARLET);
        pen.part(g, 'box', [0, 1.7, 0], [1.1, 1.1, 1.1], '#f4f0e8');
      } else if (hat === 'specs') {
        for (s = -1; s <= 1; s += 2) {
          var q = child(f, [s * 1.22, 1.85, 2.95], 0, s * 0.14, 0);
          for (k = -1; k <= 1; k += 2) {
            pen.part(q, 'box', [0, k * 1.05, 0], [2.3, 0.2, 0.2], GOLD, METAL);
            pen.part(q, 'box', [k * 1.05, 0, 0], [0.2, 2.3, 0.2], GOLD, METAL);
          }
          pen.part(q, 'box', [0, 0, 0], [2.0, 2.0, 0.08], '#fff2c0', { m: 'neon', a: 0.34 });
          pen.part(f, 'box', [s * 2.6, 1.95, 1.6], [0.16, 0.2, 2.6], GOLD, METAL);
        }
        pen.part(f, 'box', [0, 2.0, 3.0], [0.7, 0.2, 0.2], GOLD, METAL);
        pen.part(f, 'box', [0, 4.35, -0.1], [3.0, 1.0, 2.6], '#8e3a5a');
        pen.part(f, 'box', [0, 4.9, -0.1], [0.6, 0.3, 0.6], GOLD);
      }
    };
    /* Light from a pair of eyes to spots on the ground, thin and gold. */
    var beams = function (pen, f, eyes, spots, a) {
      for (var i = 0; i < eyes.length; i++) {
        var from = point(f, eyes[i]);
        for (var j = 0; j < spots.length; j++) pen.rod(spots[j], from, 1.3, '#ffcf5a', { m: 'neon', a: a }, 'box');
      }
    };

    R.register('owls_head', function (spec) {
      var g = spec.g, seed = spec.p[0] * 0.13 + spec.p[2] * 0.07, turn = 0, nod = 0, was = 0, look = [0, 0], woke = -99, stirred = -99;
      var spins = -1;
      return {
        radius: 60, blocks: true,
        update: function (dt, t, ctx) {
          var want = 0, bow = 0, who = near(ctx, spec.p, g ? 60 : 46, 60), eye = [0, 0];
          if (who) {
            var a = turnTo(spec.p, spec.yaw || 0, who.pos);
            eye = [clamp(a * 0.9, -1, 1), clamp((who.pos[1] + 4 - spec.p[1]) / 30, -1, 0.6)];
          }
          if (g) {
            var L = lids(g, clock(ctx, 'bt', t)), cyc = Math.floor((clock(ctx, 'bt', t) + g[3]) / g[0]);
            // asleep on the bench: nodding, drifting aside -- and now and then
            // the whole way round, as they can
            if (L.lid < 0.05 || L.x < g[1]) {
              want = wander(t * 0.5, seed) * 0.5; bow = 0.16 + Math.sin(t * 1.1 + seed) * 0.04;
              if (mod(cyc + Math.floor(seed * 7), 4) === 1 && L.x > 0.1 && L.x < g[1] * 0.95) {
                spins = smooth((L.x - 0.1) / (g[1] * 0.95 - 0.1));
                want = 0;
              } else spins = -1;
            } else { bow = -0.06 * L.wake; spins = -1; }
            if (L.wake > 0 && was === 0) woke = t;
            was = L.wake;
            if (L.stare) { want = clamp(eye[0], -0.5, 0.5) * 0.5; bow = 0.16; }
          } else if (spec.sleep) {
            bow = 0.3 + Math.sin(t * 0.9) * 0.05;
            if (who && t - stirred > 9 && Math.hypot(who.pos[0] - spec.p[0], who.pos[2] - spec.p[2]) < 13 && Math.abs(who.pos[1] - spec.p[1]) < 9) {
              stirred = t; say(ctx, 'ss_owls_grumble', spec.p, 0.7);
            }
            if (t - stirred < 2.4) bow = 0.05;
          } else if (spec.moult) {
            var m = mod(t, 7);
            bow = m < 2.2 ? 0.5 + Math.sin(t * 16) * 0.1 : 0.06; want = m < 2.2 ? 0.9 : wander(t * 0.4, 3) * 0.7;
          } else if (spec.lamps) {
            want = Math.sin(t * 0.36) * 0.7; bow = 0.5;
          } else {
            want = who ? clamp(turnTo(spec.p, spec.yaw || 0, who.pos), -1.4, 1.4) : wander(t * 0.4, seed) * 1.0;
          }
          turn = approach(turn, want, g && was > 0 ? 9 : 3, dt);
          nod = approach(nod, bow, 4, dt);
          look = [approach(look[0], eye[0], 6, dt), approach(look[1], eye[1], 6, dt)];
        },
        draw: function (pen, t, ctx) {
          var o = { c: spec.c, hat: spec.hat, lid: 1, glow: 0, look: look, jaw: 0, cross: 0.4, t: t };
          if (g) {
            var L = lids(g, clock(ctx, 'bt', t));
            o.lid = L.lid; o.glow = L.wake > 0 && !L.stare ? L.wake : 0; o.wide = L.stare ? 0.4 : 1; o.cross = L.stare ? 1 : 0.2;
            o.jaw = t - woke < 0.7 ? Math.sin((t - woke) / 0.7 * Math.PI) : 0;
          } else if (spec.sleep) {
            o.lid = 0; o.cross = 0;
          } else {
            o.lid = mod(t + seed * 3, 5.3) < 0.16 ? 0 : (spec.lamps ? 1 : 0.92);
            // the librarian only ever blinks at you
            if (spec.lamps && ctx && ctx.viewer) {
              var v = ctx.viewer();
              if (v) o.lid = mod(t, 3.1) < 0.2 ? 0 : 1;
            }
          }
          var f = child(frame(spec.p, spec.yaw || 0, spec.s || 1), [0, 0, 0], nod, turn + (spins >= 0 ? spins * TAU : 0), Math.sin(t * 0.7 + seed) * 0.03);
          head(pen, f, o);
          if (spec.sleep) {
            var one = t - stirred;
            if (one < 2.0) {
              // one eye, for as long as it takes to see who it is
              var k = Math.sin(clamp(one / 2.0, 0, 1) * Math.PI) * 0.6, d = child(f, [1.2, 1.75, 2.1], 0, 0.14, -0.07);
              pen.part(d, 'box', [0, 0.1, 0.72], [1.4, 1.4 * k, 0.1], '#ffb81e', { m: 'neon', dec: 'owls_eye' });
              pen.part(d, 'box', [0, 0.1, 0.8], [0.5, 0.5 * k, 0.06], '#0a070c');
            } else {
              for (var z = 0; z < 3; z++) {
                var u = mod(t * 0.3 + z / 3, 1), at = point(f, [1.6 + u * 2.2, 4.4 + u * 6, 1.0]);
                pen.part(frame(at, spec.yaw || 0, (spec.s || 1) * (0.9 + u * 1.4)), 'box', [0, 0, 0], [1, 1, 0.12], '#ffffff', { a: -1, dec: 'owls_z' });
              }
            }
          }
          if (spec.moult && mod(t, 7) < 2.2) {
            // a foot up behind the ear, going like a dog's
            var ff = frame(spec.p, spec.yaw || 0, spec.s || 1), leg = child(ff, [-3.4, -1.6, 0.6], Math.sin(t * 22) * 0.35, 0, 0.5);
            pen.part(leg, 'box', [0, 1.4, 0], [1.1, 3.4, 1.1], spec.c[3]);
            pen.part(leg, 'box', [0.2, 3.2, 0.3], [1.4, 0.5, 1.3], spec.c[4]);
          }
          if (spec.moult && pen.near) {
            for (var q = 0; q < 10; q++) {
              var w = mod(t * 0.22 + hash(q * 3.1), 1), side = (hash(q) - 0.5) * 9;
              pen.part(frame([spec.p[0] - 6 - w * 14 + Math.sin(t * 2 + q) * 1.4, spec.p[1] - w * 40, spec.p[2] + side], t + q, 1), 'box',
                       [0, 0, 0], [1.5, 0.1, 0.5], q % 2 ? '#fff1d8' : '#e0a452', { rx: Math.sin(t * 3 + q) * 0.6 });
            }
          }
        }
      };
    });

    // ----------------------------------------------------------- the Judge
    /* The gavel's stroke: how far down it is (1 on the block) and how long since
       it last knocked, from the pan's own clock: two knocks before it goes up. */
    var stroke = function (cyc, h) {
      var u = mod(h + cyc[2], cyc[0]), hits = [cyc[1] - 0.62, cyc[1] - 0.12], down = 0, since = 99, i;
      for (i = 0; i < 2; i++) {
        var d = u - hits[i];
        if (d >= 0) since = d;
        if (d > -0.16 && d <= 0) down = Math.max(down, 1 - Math.pow(-d / 0.16, 2));
        else if (d > 0 && d < 0.3) down = Math.max(down, 1 - smooth(d / 0.3) * (i ? 1 : 0.55));
      }
      if (u > hits[0] + 0.3 && u < hits[1] - 0.16) down = Math.max(down, 0.45);
      return { down: down, since: since, u: u };
    };
    R.register('owls_judge', function (spec) {
      var g = spec.g, look = [0, 0], brow = 0;          // (a brow goes up for whoever gets home)
      return {
        radius: 900,
        event: function (kind, msg) { if (kind === 'cp' && msg && msg.finish) brow = 1; },
        update: function (dt, t, ctx) {
          var who = near(ctx, spec.p, 110, 90), want = [0, -0.4];
          if (who) want = [clamp(turnTo(spec.p, spec.yaw, who.pos) * 1.1, -1, 1), clamp((who.pos[1] - spec.p[1]) / 24, -1, 0.7)];
          look = [approach(look[0], want[0], 4, dt), approach(look[1], want[1], 4, dt)];
          brow = approach(brow, 0, 0.6, dt);
        },
        draw: function (pen, t, ctx) {
          var L = lids(g, clock(ctx, 'bt', t)), f = frame(spec.p, spec.yaw, 1), fur = '#f0d8ac';
          for (var s = -1; s <= 1; s += 2) {
            var d = child(f, [s * 9.0, 13.6, 4.5], 0, 0, s * 0.09);
            if (L.lid > 0.02) {
              pen.part(d, 'box', [0, 0, 0], [9.2, 9.2, 0.8], '#ffb81e', { m: 'neon', dec: 'owls_eye' });
              pen.part(d, 'box', [look[0] * 1.8, look[1] * 1.5, 0.6], [4.4, 4.4, 0.2], '#0a070c', { a: -1, dec: 'owls_pupil' });
            }
            if (L.lid < 0.98) {
              var up = 10 * (1 - L.lid) * 0.72, lo = 10 * (1 - L.lid) * 0.3;
              pen.part(d, 'box', [0, 5.0 - up / 2, 0.7], [10, up, 1.4], '#e2c492', { dec: 'owls_vane' });
              pen.part(d, 'box', [0, -5.0 + lo / 2, 0.7], [10, lo, 1.4], '#d0ac76');
              pen.part(d, 'box', [0, 5.0 - up, 1.1], [10.4, 0.6, 1.4], L.wake > 0 && !L.stare ? '#ffd23a' : '#3a221a', L.wake > 0 && !L.stare ? N : null);
            }
            var b = child(f, [s * 8.8, 22.0 + brow * 2.5, 4.2], -0.1, 0, s * (0.16 + (L.stare ? 0.16 : 0) - brow * 0.3));
            pen.part(b, 'box', [0, 0, 0], [16.6, 3.4, 3.4], '#6e4632', { dec: 'owls_vane' });
            pen.part(b, 'box', [s * 1.4, 1.9, -0.4], [14.4, 2.0, 3.0], '#96664a');
          }
          if (L.stare) {
            var spots = [];
            for (var k = -1; k <= 1; k++) spots.push([spec.p[0] - 17 - Math.abs(k) * 5, spec.p[1] - 15, spec.p[2] + k * 9]);
            beams(pen, f, [[-9, 13.6, 5], [9, 13.6, 5]], spots, 0.07);
          }
        }
      };
    });

    R.register('owls_gavel', function (spec) {
      var hit = 0;
      return {
        radius: 120,
        draw: function (pen, t, ctx) {
          var st = stroke(spec.cyc, clock(ctx, 'hc', t)), p = spec.p, q = spec.q;
          var dx = q[0] - p[0], dy = q[1] + 2.4 - p[1], dz = q[2] - p[2], len = Math.hypot(dx, dy, dz);
          var yaw = Math.atan2(dx, dz), pitch = Math.atan2(-dy, Math.hypot(dx, dz)) - 1.05 * (1 - st.down);
          var f = child(frame(p, yaw, 1), [0, 0, 0], pitch, 0, 0);
          // the sleeve and the feathers that hold it, the handle, the head
          pen.part(f, 'box', [0, 0, 1.5], [5.4, 5.4, 6.4], SCARLET);
          pen.part(f, 'box', [0, 0, 4.9], [6.2, 6.2, 1.4], '#fbf7ef');
          for (var k = 0; k < 3; k++) pen.part(f, 'box', [(k - 1) * 1.5, -1.2, 6.8], [1.3, 1.3, 3.6], k % 2 ? '#96664a' : '#6e4632');
          pen.part(f, 'box', [0, 0, 6.6], [3.8, 1.2, 3.0], '#96664a');
          pen.part(f, 'box', [0, 0, len / 2 + 2], [1.3, 1.3, len - 5], '#8e4a2c');
          pen.part(f, 'box', [0, 0, len], [4.6, 9.0, 4.6], '#a85a34', { dec: 'owls_bark' });
          for (k = -1; k <= 1; k++) pen.part(f, 'box', [0, k * 3.6, len], [5.1, 0.9, 5.1], GOLD, METAL);
          if (st.since < 0.5) {
            var r = 3 + st.since * 26;
            pen.part(frame([q[0], q[1] - 1.9, q[2]], 0, 1), 'torus', [0, 0, 0], [r, 1.0, r], '#ffe6a0', { m: 'neon', a: 0.5 * (1 - st.since * 2) });
          }
          if (st.since < 0.1 && t - hit > 0.3) { hit = t; say(ctx, 'ss_owls_gavel', q, 1); }
          // what the Judge has to say about it
          var a = st.since < 1.5 && st.u > spec.cyc[1] - 0.2 ? Math.min(1, st.since * 6) : 0;
          if (a > 0) {
            var w = child(frame([p[0] - 16, p[1] + 14, p[2] - 28], -H, 1), [0, Math.sin(st.since * 20) * 0.5 * (1 - st.since), 0], 0, 0, 0.06);
            pen.part(w, 'box', [0, 0, 0], [22 * a, 6 * a, 0.5], '#fff6e0', { dec: 't~ORDER!~#fff6e0~#8e1526~3.67' });
            pen.part(w, 'box', [0, 0, -0.3], [23 * a, 7 * a, 0.3], SCARLET);
          }
        }
      };
    });

    R.register('owls_scales', function (spec) {
      var L = spec.arm, cyc = spec.cyc, trip = cyc[0] / 2 - cyc[1];
      return {
        radius: 160,
        draw: function (pen, t, ctx) {
          var u = mod(clock(ctx, 'hc', t) + cyc[2], cyc[0]);
          var k = u < cyc[1] ? 0 : (u < cyc[1] + trip ? smooth((u - cyc[1]) / trip) : (u < cyc[1] * 2 + trip ? 1 : 1 - smooth((u - cyc[1] * 2 - trip) / trip)));
          var up = lerp(-9, 9, k), tilt = Math.asin(clamp(up / L, -1, 1)), p = spec.p, cos = Math.cos(tilt) * L;
          var f = frame(p, 0, 1), b = child(f, [0, 0, 0], tilt, 0, 0);
          pen.part(b, 'box', [0, 0, 0], [1.5, 2.0, L * 2], GOLD, METAL);
          pen.part(b, 'box', [0, 1.5, 0], [1.1, 1.2, L * 0.9], GOLD_D, METAL);
          pen.part(b, 'box', [0, 3.6, 0], [0.5, 4.4, 0.5], SCARLET);
          pen.part(f, 'box', [0, 0, 0], [3.4, 4.4, 4.4], GOLD, METAL);
          pen.part(f, 'box', [0, 4.4, 0], [2.0, 4.6, 0.8], GOLD_D, { m: 'metal', dec: 'owls_crest' });
          var ends = [[p[0], p[1] + up, p[2] - cos, p[1] - 30 + up], [p[0], p[1] - up, p[2] + cos, p[1] - 26.5 - up]];
          ends.forEach(function (e, i) {
            pen.part(frame(e, 0, 1), 'box', [0, 0, 0], [2.2, 2.2, 2.2], GOLD, METAL);
            [[-3.4, -3.4], [3.4, -3.4], [-3.4, 3.4], [3.4, 3.4]].forEach(function (q) {
              pen.rod([e[0] + q[0], e[3] + 0.2, e[2] + q[1]], [e[0], e[1] - 1, e[2]], 0.3, GOLD_D, METAL, 'box');
            });
            if (!i) return;
            // the other pan, and the dozen mice who jump in when the gavel falls
            var g = frame([e[0], e[3], e[2]], 0, 1);
            pen.part(g, 'cyl', [0, -0.4, 0], [9, 0.9, 9], GOLD, METAL);
            pen.part(g, 'cyl', [0, -1.1, 0], [6.4, 0.8, 6.4], GOLD_D, METAL);
            for (var m = 0; m < 12; m++) {
              var a = m / 12 * TAU, rr = m % 2 ? 2.7 : 1.4, hop = Math.abs(Math.sin(t * 6 + m)) * (k > 0.02 && k < 0.98 ? 0.8 : 0.2);
              mouse(pen, child(g, [Math.sin(a) * rr, 0.05 + hop, Math.cos(a) * rr], 0, a + Math.PI, 0, 1.0), t + m, { arms: k > 0.05 ? 1 : 0 });
            }
          });
        }
      };
    });

    // -------------------------------------------------- the smaller animals
    /* A mouse on its hind legs, about 1.7 high, facing +z.  o: coat, arms (up),
       walk (a phase), wear 'stripes'|'coat', lamp, hat. */
    var mouse = function (pen, f, t, o) {
      o = o || {};
      var c = o.coat || '#8d8794', d = '#6b6574', step = o.walk ? Math.sin(o.walk) : 0;
      pen.part(f, 'box', [0.18, 0.16, 0.08 + step * 0.16], [0.24, 0.32, 0.42], '#e8b0a8');
      pen.part(f, 'box', [-0.18, 0.16, 0.08 - step * 0.16], [0.24, 0.32, 0.42], '#e8b0a8');
      pen.part(f, 'box', [0, 0.62, 0], [0.74, 0.78, 0.62], o.wear ? (o.wear === 'stripes' ? '#f2f2ee' : o.wear) : c);
      if (o.wear === 'stripes') for (var q = 0; q < 3; q++) pen.part(f, 'box', [0, 0.38 + q * 0.24, 0], [0.76, 0.1, 0.64], '#2a2a34');
      var h = child(f, [0, 1.2, 0.06], Math.sin(t * 1.3) * 0.08 - (o.up || 0), (o.turn || 0) + Math.sin(t * 0.8) * 0.2, 0);
      pen.part(h, 'box', [0, 0, 0], [0.62, 0.52, 0.6], c);
      pen.part(h, 'box', [0, -0.08, 0.4], [0.3, 0.26, 0.34], c);
      pen.part(h, 'box', [0, -0.02, 0.6], [0.14, 0.12, 0.1], '#e88a94');
      pen.part(h, 'box', [0.17, 0.08, 0.31], [0.1, 0.13, 0.04], INK);
      pen.part(h, 'box', [-0.17, 0.08, 0.31], [0.1, 0.13, 0.04], INK);
      pen.part(h, 'box', [0.33, 0.36, -0.06], [0.36, 0.42, 0.1], d);
      pen.part(h, 'box', [-0.33, 0.36, -0.06], [0.36, 0.42, 0.1], d);
      pen.part(h, 'box', [0.33, 0.36, 0.0], [0.22, 0.28, 0.04], '#e8b0a8');
      pen.part(h, 'box', [-0.33, 0.36, 0.0], [0.22, 0.28, 0.04], '#e8b0a8');
      var up = o.arms ? -2.4 + Math.sin(t * 9) * 0.3 : (o.lamp ? -1.3 : -0.5 + step * 0.3);
      pen.part(child(f, [0.44, 0.88, 0.05], up, 0, 0), 'box', [0, -0.24, 0], [0.18, 0.52, 0.2], c);
      pen.part(child(f, [-0.44, 0.88, 0.05], o.arms ? up : -0.5 - step * 0.3, 0, 0), 'box', [0, -0.24, 0], [0.18, 0.52, 0.2], c);
      pen.part(child(f, [0, 0.3, -0.3], 0.5 + Math.sin(t * 2) * 0.1, Math.sin(t * 1.7) * 0.3, 0), 'box', [0, 0, -0.5], [0.1, 0.1, 1.1], '#e8b0a8');
      if (o.lamp) {
        pen.part(f, 'box', [0.5, 1.3, 0.8], [0.09, 0.09, 1.3], '#5a3a24', { rx: -0.35 });
        pen.part(f, 'box', [0.5, 1.2 + Math.sin(t * 3) * 0.04, 1.4], [0.42, 0.52, 0.42], LAMP, N);
        pen.part(f, 'box', [0.5, 1.5, 1.4], [0.5, 0.12, 0.5], GOLD_D);
        if (pen.near) pen.part(f, 'box', [0.5, 1.2, 1.4], [1.5, 1.5, 1.5], '#ffb84a', { a: 0.12, m: 'neon' });
      }
    };
    /* A hedgehog, about 3 high on its hind legs. */
    var hedgehog = function (pen, f, t, o) {
      o = o || {};
      pen.part(f, 'box', [0.45, 0.2, 0.3], [0.5, 0.4, 0.9], '#6a4a38');
      pen.part(f, 'box', [-0.45, 0.2, 0.3], [0.5, 0.4, 0.9], '#6a4a38');
      pen.part(f, 'box', [0, 1.15, 0.1], [1.7, 1.7, 1.4], '#e0bc92');
      for (var r = 0; r < 4; r++) {
        for (var k = 0; k < 4; k++) {
          pen.part(f, 'box', [(k - 1.5) * 0.52, 0.6 + r * 0.58, -0.72 - (r % 2) * 0.1], [0.4, 0.75, 0.5], (r + k) % 2 ? '#5a4032' : '#7a5a44', { rx: -0.5 });
        }
        pen.part(f, 'box', [0.98, 0.7 + r * 0.5, -0.2], [0.4, 0.62, 1.0], r % 2 ? '#5a4032' : '#7a5a44', { rz: -0.3 });
        pen.part(f, 'box', [-0.98, 0.7 + r * 0.5, -0.2], [0.4, 0.62, 1.0], r % 2 ? '#5a4032' : '#7a5a44', { rz: 0.3 });
      }
      var h = child(f, [0, 2.3, 0.2], (o.nod || 0) + Math.sin(t * 1.4) * 0.05, o.turn || 0, 0);
      pen.part(h, 'box', [0, 0, 0], [1.3, 1.05, 1.2], '#e0bc92');
      pen.part(h, 'box', [0, -0.15, 0.8], [0.62, 0.5, 0.6], '#e0bc92');
      pen.part(h, 'box', [0, -0.02, 1.14], [0.28, 0.24, 0.16], INK);
      for (var s = -1; s <= 1; s += 2) {
        pen.part(h, 'box', [s * 0.34, 0.14, 0.62], [0.2, 0.24, 0.06], INK);
        pen.part(h, 'box', [s * 0.62, 0.5, -0.1], [0.4, 0.4, 0.2], '#c89a70');
        for (k = -1; k <= 1; k += 2) {
          pen.part(h, 'box', [s * 0.34, 0.14 + k * 0.24, 0.7], [0.54, 0.07, 0.07], GOLD, METAL);
          pen.part(h, 'box', [s * 0.34 + k * 0.24, 0.14, 0.7], [0.07, 0.54, 0.07], GOLD, METAL);
        }
      }
      for (k = 0; k < 3; k++) pen.part(h, 'box', [(k - 1) * 0.46, 0.62, -0.25], [0.4, 0.6, 0.8], k % 2 ? '#5a4032' : '#7a5a44', { rx: -0.6 });
      var arm = o.arm === undefined ? -1.0 : o.arm;
      pen.part(child(f, [0.95, 1.75, 0.3], arm, 0, 0.1), 'box', [0, -0.5, 0], [0.36, 1.05, 0.4], '#c89a70');
      pen.part(child(f, [-0.95, 1.75, 0.3], o.arm2 === undefined ? -1.0 : o.arm2, 0, -0.1), 'box', [0, -0.5, 0], [0.36, 1.05, 0.4], '#c89a70');
    };

    R.register('owls_clerk', function (spec) {
      var turn = 0;
      return {
        radius: 40, blocks: true,
        update: function (dt, t, ctx) {
          var who = near(ctx, spec.p, 30, 12);
          turn = approach(turn, who ? clamp(turnTo(spec.p, spec.yaw || 0, who.pos), -0.9, 0.9) : 0, 3, dt);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1.15), u = mod(t, 6), stamp = u > 4.6 ? Math.abs(Math.sin((u - 4.6) * 7)) : 0;
          hedgehog(pen, f, t, { nod: 0.16, turn: u < 4 ? turn * 0.6 : 0, arm: -1.2 - stamp * 0.7, arm2: -1.15 });
          // a quill in one paw, the great ledger open on the stump
          pen.part(f, 'box', [0.95, 2.3 + stamp * 0.6, 1.1], [0.1, 1.5, 0.3], '#f4faff', { rx: 0.4 });
          var d = child(f, [0, 2.45, 3.0], 0.12, 0, 0);
          for (var s = -1; s <= 1; s += 2) pen.part(d, 'box', [s * 0.92, 0.1, 0], [1.8, 0.16, 2.0], '#fff6e2', { rz: s * 0.08, dec: 'owls_text', dw: 1 });
          pen.part(d, 'box', [0, -0.02, 0], [3.9, 0.12, 2.2], SCARLET);
          var page = smooth((u - 3.6) / 0.8);
          if (page > 0 && page < 1) pen.part(child(d, [0, 0.2, 0], 0, 0, Math.PI * page), 'box', [0.9, 0, 0], [1.8, 0.05, 1.9], '#fffdf4');
          // scrolls in a stack beside them
          for (var k = 0; k < 6; k++) pen.part(f, 'box', [-2.4 + (k % 3) * 0.55, 0.3 + (k > 2 ? 0.5 : 0), 0.4], [0.46, 0.46, 1.9], k % 2 ? CREAM : '#e8d8b0');
        }
      };
    });

    /* The clerk's page: to and fro with more scrolls than anybody can carry. */
    R.register('owls_page', function (spec) {
      return {
        radius: 40, blocks: true,
        draw: function (pen, t) {
          var u = mod(t * 0.13, 1), v = u < 0.44 ? smooth(u / 0.44) : (u < 0.5 ? 1 : (u < 0.94 ? 1 - smooth((u - 0.5) / 0.44) : 0)), back = u >= 0.47 && u < 0.97, go = (u < 0.44 || (u > 0.5 && u < 0.94)) ? 1 : 0;
          var g = child(frame(spec.p, spec.yaw || 0, 1), [0, Math.abs(Math.sin(t * 6)) * 0.14 * go, (v * 2 - 1) * spec.reach], 0, back ? Math.PI : 0, Math.sin(t * 6) * 0.06 * go);
          hedgehog(pen, g, t, { arm: -1.35, arm2: -1.35, nod: -0.1 });
          for (var k = 0; k < 11; k++) {
            var tip = Math.sin(t * 6 - k * 0.3) * 0.05 * k * go;
            pen.part(g, 'box', [tip + (k % 2) * 0.16, 1.35 + k * 0.42, 1.25], [1.9, 0.42, 0.44], k % 3 ? CREAM : '#e8d8b0', { ry: (k % 3 - 1) * 0.16 });
            pen.part(g, 'box', [tip + (k % 2) * 0.16, 1.35 + k * 0.42, 1.25], [0.2, 0.46, 0.48], SCARLET, { ry: (k % 3 - 1) * 0.16 });
          }
        }
      };
    });

    R.register('owls_mice', function (spec) {
      var path = spec.path, n = spec.n || 6, cum = [0], i;
      for (i = 1; i < path.length; i++) cum.push(cum[i - 1] + Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1], path[i][2] - path[i - 1][2]));
      var len = cum[cum.length - 1];
      var at = function (d) {
        for (var j = 1; j < path.length; j++) {
          if (d <= cum[j] || j === path.length - 1) {
            var u = (d - cum[j - 1]) / (cum[j] - cum[j - 1]), a = path[j - 1], b = path[j];
            return { p: [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)], yaw: Math.atan2(b[0] - a[0], b[2] - a[2]) };
          }
        }
      };
      return {
        radius: len, blocks: true,
        draw: function (pen, t) {
          for (var k = 0; k < n; k++) {
            var d = mod(t * spec.speed - k * spec.gap, len + 14) - 7;
            if (d < 0 || d > len) continue;
            var q = at(d), hop = Math.abs(Math.sin(t * 7 + k)) * 0.14;
            mouse(pen, frame([q.p[0], q.p[1] + hop, q.p[2]], q.yaw, k ? 1.25 : 1.6), t + k, { walk: t * 7 + k, lamp: k % 2 === 0, wear: k ? ['#3f8a6c', '#c23a4a', '#35528a'][k % 3] : '#5a3a78' });
          }
        }
      };
    });

    R.register('owls_prisoner', function (spec) {
      return {
        radius: 40, blocks: true,
        draw: function (pen, t, ctx) {
          var f = frame(spec.p, spec.yaw || 0, 1.9), who = near(ctx, spec.p, 16, 10), k;
          if (spec.who === 'mouse') {
            // at the bars with a tin cup
            mouse(pen, child(f, [Math.sin(t * 0.5) * 0.5, 0, 0.5], 0, Math.sin(t * 0.5) * 0.2, 0), t, { wear: 'stripes', walk: t * 2 });
            pen.part(f, 'box', [0.7 + Math.sin(t * 9) * (who ? 0.4 : 0.05), 1.3, 1.25], [0.3, 0.36, 0.3], SILVER, METAL);
            for (k = 0; k < 9; k++) pen.part(f, 'box', [-1.4 + k * 0.17, 2.6, -1.35], [0.05, 0.5, 0.03], CREAM, { rz: k % 5 === 4 ? 1.1 : 0 });
          } else if (spec.who === 'snail') {
            var s = child(f, [Math.sin(t * 0.12) * 0.7, 0, 0.3], 0, H + (Math.cos(t * 0.12) > 0 ? 0 : Math.PI), 0);
            pen.part(s, 'box', [0, 0.16, 0], [0.7, 0.32, 2.3], '#e0c088');
            pen.part(s, 'box', [0, 0.5, 1.0], [0.5, 0.8, 0.5], '#e0c088', { rx: 0.2 });
            for (k = -1; k <= 1; k += 2) {
              pen.part(s, 'box', [k * 0.16, 1.15 + Math.sin(t * 1.5 + k) * 0.05, 1.05], [0.09, 0.6, 0.09], '#e0c088');
              pen.part(s, 'box', [k * 0.16, 1.5 + Math.sin(t * 1.5 + k) * 0.05, 1.08], [0.18, 0.18, 0.18], INK);
            }
            [[1.7, 1.5, '#c8693a'], [1.25, 1.1, '#e8a83c'], [0.8, 0.7, '#c8693a'], [0.36, 0.3, '#fff0c0']].forEach(function (q, i) {
              pen.part(s, 'box', [0, 0.98, -0.2], [0.72 + i * 0.12, q[1], q[0]], q[2], { rx: 0.4 + i * 0.4 });
            });
            pen.part(s, 'box', [0.62, 1.0, -0.2], [0.05, 0.8, 0.8], '#ffffff', { ry: H, dec: 't~7~#ffffff~#c8281e~1.00' });
            pen.part(s, 'box', [0, 0.8, 1.22], [0.66, 0.24, 0.2], '#2f6fb0');            // racing goggles
          } else {
            pigeon(pen, child(f, [0, 0, 0.4], 0, Math.sin(t * 0.9) * 0.4, 0), t, who ? 1 : 0);
          }
        }
      };
    });

    /* A pigeon with a paper owl's face on elastic; ``slip`` it has slid up. */
    var pigeon = function (pen, f, t, slip) {
      var bob = Math.sin(t * 5) * 0.06;
      pen.part(f, 'box', [0.2, 0.16, 0.1], [0.16, 0.32, 0.3], '#d8504a');
      pen.part(f, 'box', [-0.2, 0.16, 0.1], [0.16, 0.32, 0.3], '#d8504a');
      pen.part(f, 'box', [0, 0.85, 0], [1.05, 1.1, 1.2], '#8c94a6');
      pen.part(f, 'box', [0, 0.75, 0.55], [0.86, 0.8, 0.3], '#a8b0c0');
      pen.part(f, 'box', [0.56, 0.86, -0.1], [0.16, 0.86, 1.3], '#6c748a');
      pen.part(f, 'box', [-0.56, 0.86, -0.1], [0.16, 0.86, 1.3], '#6c748a');
      pen.part(f, 'box', [0, 0.6, -0.9], [0.7, 0.2, 0.9], '#4a5266', { rx: -0.3 });
      pen.part(f, 'box', [0, 1.5, 0.12], [0.66, 0.36, 0.7], '#4a9a7a');
      var h = child(f, [0, 1.9 + bob, 0.2 + bob], 0, Math.sin(t * 0.7) * 0.4, 0);
      pen.part(h, 'box', [0, 0, 0], [0.62, 0.6, 0.66], '#626a86');
      pen.part(h, 'box', [0, -0.08, 0.46], [0.18, 0.16, 0.36], '#2a2a30');
      pen.part(h, 'box', [0.33, 0.08, 0.1], [0.04, 0.16, 0.16], '#ff9a3a');
      pen.part(h, 'box', [-0.33, 0.08, 0.1], [0.04, 0.16, 0.16], '#ff9a3a');
      var m = child(h, [0, 0.06 + slip * 0.55, 0.62], -slip * 0.7, 0, Math.sin(t * 2.3) * 0.06);
      pen.part(m, 'box', [0, 0, 0], [1.3, 1.1, 0.07], '#c88a48');
      for (var s = -1; s <= 1; s += 2) {
        pen.part(m, 'box', [s * 0.32, 0.1, 0.05], [0.54, 0.54, 0.05], '#fff6e0');
        pen.part(m, 'box', [s * 0.32, 0.08, 0.09], [0.24, 0.24, 0.05], INK);
        pen.part(m, 'box', [s * 0.5, 0.7, 0], [0.3, 0.42, 0.06], '#c88a48', { rz: -s * 0.4 });
        pen.part(h, 'box', [s * 0.42, 0.1 + slip * 0.3, 0.3], [0.03, 0.05, 0.8], '#ffffff', { rx: slip * 0.6 });
      }
      pen.part(m, 'box', [0, -0.2, 0.07], [0.2, 0.26, 0.08], '#e8a832');
    };
    R.register('owls_pigeon', function (spec) {
      var slip = 0, cooed = -99;
      return {
        radius: 40, blocks: true,
        update: function (dt, t, ctx) {
          var who = near(ctx, spec.p, 13, 12);
          slip = approach(slip, who ? 1 : 0, 5, dt);
          if (who && t - cooed > 7) { cooed = t; say(ctx, 'ss_owls_coo', spec.p, 0.7); }
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 2.6);
          pigeon(pen, f, t, slip);
          pen.part(f, 'box', [0, 2.34, 0.16], [0.7, 0.2, 0.7], WIG);
          pen.part(f, 'box', [1.4, 1.0, 0.7], [1.5, 0.9, 0.08], CREAM, { dec: slip > 0.5 ? 't~COO- I MEAN HOO~#fff0d2~#3a1c0c~1.67' : 't~DEFINITELY AN OWL~#fff0d2~#3a1c0c~1.67' });
          pen.part(f, 'box', [1.4, 0.3, 0.66], [0.1, 0.8, 0.08], '#6b4a2a');
        }
      };
    });

    /* The gallery: three rows of whoever came -- mice, hedgehogs, owlets and
       rabbits -- whose heads all go the same way as the race does. */
    R.register('owls_public', function (spec) {
      var turn = 0, gasp = -99, cheer = -99, folk = [];
      for (var i = 0; i < spec.n; i++) folk.push({ r: i % 3, x: ((Math.floor(i / 3) + 0.5) / Math.ceil(spec.n / 3) - 0.5) * 21 + (hash(i + spec.seed) - 0.5) * 1.6, k: Math.floor(hash(i * 3.7 + spec.seed) * 4), h: hash(i * 7.1 + spec.seed) });
      return {
        radius: 60, blocks: true,
        event: function (kind, msg) {
          if (kind === 'cp' && msg && msg.finish) cheer = R.clock();
          if (kind === 'mx' && msg && msg.e === 'gazed') gasp = R.clock();
        },
        update: function (dt, t, ctx) {
          var who = near(ctx, spec.p, 95, 60);
          turn = approach(turn, who ? clamp(turnTo(spec.p, spec.yaw || 0, who.pos), -1.1, 1.1) : wander(t * 0.3, spec.seed) * 0.6, 5, dt);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), g = t - gasp, up = t - cheer < 4;
          folk.forEach(function (q, i) {
            var jump = up ? Math.abs(Math.sin(t * 8 + i)) * 1.0 : (g < 0.5 ? Math.sin(g / 0.5 * Math.PI) * 0.9 : 0);
            var p = child(f, [q.x, q.r * 2.4 + jump, 4.0 - q.r * 4.0], 0, 0, 0), lag = turn * (0.85 + q.h * 0.3);
            if (q.k === 0) mouse(pen, child(p, [0, 0, 0], 0, 0, 0, 1.7), t + i, { turn: lag, arms: up ? 1 : 0, wear: COURT[1 + i % 6] });
            else if (q.k === 1) hedgehog(pen, child(p, [0, 0, 0], 0, 0, 0, 1.0), t + i, { turn: lag, arm: up ? -2.6 : -0.8, arm2: up ? -2.6 : -0.8 });
            else if (q.k === 2) owlet(pen, child(p, [0, 0, 0], 0, 0, 0, 1.3), t + i, lag, q.h, g < 0.8);
            else rabbit(pen, child(p, [0, 0, 0], 0, 0, 0, 1.5), t + i, lag, up);
          });
        }
      };
    });
    var owlet = function (pen, f, t, turn, seed, wide) {
      var c = seed < 0.5 ? ['#c8a078', '#f0dcb8'] : ['#9aa8b8', '#e6eef4'];
      pen.part(f, 'box', [0, 0.75, 0], [1.2, 1.4, 1.1], c[0]);
      pen.part(f, 'box', [0, 0.7, 0.5], [0.9, 1.1, 0.2], c[1]);
      pen.part(f, 'box', [0.3, 0.06, 0.5], [0.3, 0.14, 0.5], '#e8a832');
      pen.part(f, 'box', [-0.3, 0.06, 0.5], [0.3, 0.14, 0.5], '#e8a832');
      var h = child(f, [0, 1.75, 0], 0, turn, Math.sin(t * 1.1) * 0.12), blink = mod(t + seed * 9, 4) < 0.14 ? 0.1 : 1;
      pen.part(h, 'box', [0, 0, 0], [1.3, 1.0, 1.1], c[0]);
      for (var s = -1; s <= 1; s += 2) {
        pen.part(h, 'box', [s * 0.31, 0.04, 0.56], [0.58, 0.66, 0.1], c[1]);
        pen.part(h, 'box', [s * 0.31, 0.06, 0.62], [0.4, 0.4 * blink, 0.06], '#ffc63a', N);
        pen.part(h, 'box', [s * 0.31, 0.06, 0.66], [wide ? 0.26 : 0.18, (wide ? 0.26 : 0.18) * blink, 0.04], INK);
      }
      pen.part(h, 'box', [0, -0.2, 0.64], [0.18, 0.24, 0.16], '#e8a832');
    };
    var rabbit = function (pen, f, t, turn, up) {
      var c = '#b89a80';
      pen.part(f, 'box', [0, 0.6, 0], [0.9, 1.1, 0.8], c);
      pen.part(f, 'box', [0, 0.55, 0.4], [0.6, 0.8, 0.1], '#efe2d2');
      pen.part(f, 'box', [0.24, 0.1, 0.3], [0.3, 0.2, 0.8], c);
      pen.part(f, 'box', [-0.24, 0.1, 0.3], [0.3, 0.2, 0.8], c);
      var h = child(f, [0, 1.4, 0.05], 0, turn, 0);
      pen.part(h, 'box', [0, 0, 0], [0.76, 0.66, 0.7], c);
      pen.part(h, 'box', [0, -0.12, 0.4], [0.4, 0.3, 0.2], '#efe2d2');
      pen.part(h, 'box', [0.2, 0.08, 0.36], [0.12, 0.16, 0.04], INK);
      pen.part(h, 'box', [-0.2, 0.08, 0.36], [0.12, 0.16, 0.04], INK);
      for (var s = -1; s <= 1; s += 2) {
        var e = child(h, [s * 0.2, 0.3, 0], up ? 0 : -0.15 + Math.sin(t * 1.3 + s) * 0.1, 0, -s * 0.12);
        pen.part(e, 'box', [0, 0.5, 0], [0.24, 1.0, 0.14], c);
        pen.part(e, 'box', [0, 0.5, 0.08], [0.12, 0.8, 0.02], '#e8b0a8');
        pen.part(child(f, [s * 0.5, 0.9, 0.1], up ? -2.6 : -0.7, 0, 0), 'box', [0, -0.3, 0], [0.2, 0.6, 0.22], c);
      }
    };

    R.register('owls_accused', function (spec) {
      return {
        radius: 60, blocks: true,
        draw: function (pen, t, ctx) {
          var f = frame(spec.p, 0, 1), k, up = Math.floor(mod(clock(ctx, 'bt', t), 11.9) / 1.7);
          // the dock: a rail on posts, and in it somebody who only took one crumb
          for (k = 0; k < 8; k++) {
            var a = k / 8 * TAU;
            pen.part(f, 'box', [Math.sin(a) * 2.3, 0.8, Math.cos(a) * 2.3], [0.26, 1.6, 0.26], '#8e4a2c');
            pen.part(f, 'box', [Math.sin(a + TAU / 16) * 2.16, 1.66, Math.cos(a + TAU / 16) * 2.16], [1.9, 0.26, 0.4], GOLD_D, { ry: a + TAU / 16, m: 'metal' });
          }
          var face = H - up * TAU / 7;
          mouse(pen, child(f, [Math.sin(t * 31) * 0.03, 0.1, 0], 0, face, 0, 1.9), t * 1.6, { up: 0.5 });
          pen.part(f, 'box', [0.9, 0.5, 1.0], [0.36, 0.3, 0.3], '#ffd24a');                          // the crumb
          pen.part(f, 'box', [0.9, 0.2, 1.0], [0.9, 0.3, 0.7], CREAM, { dec: 't~A~#fff0d2~#8e1526~1.2' });
          pen.part(f, 'cyl', [0, 16, 0], [4.6, 32, 4.6], '#fff2c8', { m: 'neon', a: 0.07 });
        }
      };
    });

    R.register('owls_weaver', function (spec) {
      return {
        radius: 40, blocks: true,
        draw: function (pen, t) {
          // writes for a while, then runs along a thread to the next line
          var u = t * 0.16, i = Math.floor(u), v = smooth(clamp((u - i) * 3, 0, 1)), rr = (spec.r || 10) * 0.82;
          var spot = function (n) { return [(hash(n * 1.7) - 0.5) * 2 * rr, (hash(n * 2.9) - 0.5) * 1.6 * rr]; };
          var a = spot(i), b = spot(i + 1), x = lerp(a[0], b[0], v), y = lerp(a[1], b[1], v), run = v > 0 && v < 1 ? 1 : 0.15;
          var f = child(frame(spec.p, spec.yaw || 0, 1), [x, y, 0.6], 0, 0, Math.atan2(b[1] - a[1], b[0] - a[0]) - H);
          pen.part(f, 'box', [0, -1.6, 0.9], [2.6, 3.0, 2.0], '#3a2a4a');
          pen.part(f, 'box', [0, -1.6, 1.95], [1.2, 1.6, 0.2], GOLD);
          pen.part(f, 'box', [0, 0.5, 0.7], [1.7, 1.5, 1.4], '#4a385e');
          for (var e = 0; e < 4; e++) pen.part(f, 'box', [(e - 1.5) * 0.4, 0.95, 1.45], [0.26, 0.26, 0.1], '#ffe07a', N);
          pen.part(f, 'box', [0, 1.0, 1.7], [1.5, 0.2, 0.2], '#20202a');
          for (var k = 0; k < 8; k++) {
            var s = k % 2 ? 1 : -1, r = Math.floor(k / 2), sw = Math.sin(t * 13 + k * 1.7) * 0.25 * run;
            var l = child(f, [s * 0.8, 0.4 - r * 0.35, 0.6], 0, 0, s * (0.9 - r * 0.62) + sw);
            pen.part(l, 'box', [s * 1.5, 0, 0.3], [3.0, 0.3, 0.3], '#3a2a4a');
            pen.part(child(l, [s * 2.9, 0, 0.3], 0, 0, s * -1.0), 'box', [s * 1.3, 0, -0.2], [2.8, 0.22, 0.22], '#6a5486');
          }
          pen.rod(point(frame(spec.p, spec.yaw || 0, 1), [x, y - 2.6, 0.3]), point(frame(spec.p, spec.yaw || 0, 1), [a[0], a[1], 0.2]), 0.12, '#eefaff', { a: 0.8 }, 'box');
        }
      };
    });

    R.register('owls_mender', function (spec) {
      return {
        radius: 30, blocks: true,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1);
          mouse(pen, child(f, [0, 0, 0], 0, 0, 0, 2.0), t, { wear: '#35528a', arms: 0 });
          var g = child(f, [0, 3.9, 3.4], 0, 0.4, 0), beat = Math.sin(t * 20) * (mod(t, 5) < 2 ? 0.5 : 0.02);
          pen.part(g, 'box', [0, 0, 0], [0.5, 0.5, 1.5], GOLD, METAL);
          pen.part(child(g, [0.2, 0.2, 0], 0, 0, 0.2 + beat), 'box', [0.9, 0, 0], [1.6, 0.08, 1.3], '#8a5ac8', { dec: 'owls_mothwing', dw: 1 });
          pen.part(child(g, [-0.2, 0.2, 0], 0, 0, -0.2 - beat), 'box', [-0.9, 0, 0], [1.6, 0.08, 1.3], '#8a5ac8', { dec: 'owls_mothwing', dw: 1 });
          if (mod(t, 5) > 3.2) for (var k = 0; k < 5; k++) { var u = mod(t * 3 + k / 5, 1); pen.part(g, 'box', [Math.sin(k * 2.1) * u * 1.6, 0.4 + u * 1.2 - u * u * 1.6, Math.cos(k * 1.3) * u * 1.4], [0.12, 0.12, 0.12], '#ffe07a', N); }
        }
      };
    });

    R.register('owls_reader', function (spec) {
      return {
        radius: 30, blocks: true,
        draw: function (pen, t) {
          // a mole, nose to the page, in glasses that do not help
          var f = frame(spec.p, spec.yaw || 0, 1.5), nod = 0.3 + Math.sin(t * 0.7) * 0.05;
          pen.part(f, 'box', [0, 0.7, 0], [1.3, 1.4, 1.1], '#3a3440');
          var h = child(f, [0, 1.7, 0.2], nod, Math.sin(t * 0.5) * 0.3, 0);
          pen.part(h, 'box', [0, 0, 0.1], [0.95, 0.8, 1.0], '#4a4452');
          pen.part(h, 'box', [0, -0.1, 0.75], [0.3, 0.26, 0.36], '#f0a0a8');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(h, 'box', [s * 0.26, 0.12, 0.64], [0.44, 0.44, 0.08], '#cfeaff', { m: 'glass', a: 0.7 });
            pen.part(child(f, [s * 0.7, 1.1, 0.3], -1.2, 0, 0), 'box', [0, -0.35, 0], [0.4, 0.8, 0.3], '#3a3440');
            pen.part(f, 'box', [s * 0.45, 2.36, 1.55], [0.9, 0.06, 1.1], '#fff6e2', { rz: s * 0.1, dec: 'owls_text', dw: 1 });
          }
        }
      };
    });

    R.register('owls_ladder', function (spec) {
      return {
        radius: 40, blocks: true,
        draw: function (pen, t) {
          // slides along its rail, stops, slides on; one pushes, one reads out
          var u = t * 0.14, i = Math.floor(u), v = smooth(clamp((u - i) * 2.2, 0, 1)), z = lerp(hash(i) - 0.5, hash(i + 1) - 0.5, v) * 2 * spec.reach;
          var h = spec.h || 12, f = frame([spec.p[0], spec.p[1], spec.p[2] + z], 0, 1), way = hash(i + 1) > hash(i) ? 1 : -1, go = v > 0 && v < 1;
          var l = child(f, [1.6, 0, 0], 0, 0, 0.13);
          for (var s = -1; s <= 1; s += 2) pen.part(l, 'box', [0, h / 2, s * 0.8], [0.26, h, 0.26], '#e8b46c');
          for (var k = 1; k < 9; k++) pen.part(l, 'box', [0, k * h / 9, 0], [0.24, 0.2, 1.5], '#e8b46c');
          pen.part(f, 'box', [1.7, 0.2, 0.8], [0.5, 0.4, 0.4], GOLD, METAL);
          pen.part(f, 'box', [1.7, 0.2, -0.8], [0.5, 0.4, 0.4], GOLD, METAL);
          mouse(pen, child(f, [2.3, 0, -way * 2.0], 0, way > 0 ? 0 : Math.PI, 0, 1.4), t, { walk: go ? t * 14 : 0, wear: '#8e3a5a' });
          mouse(pen, child(l, [0.4, h * 0.66, 0], 0, -H, 0, 1.4), t + 3, { wear: '#3f8a6c', arms: go ? 0 : 1 });
        }
      };
    });

    R.register('owls_knock', function (spec) {
      var asked = -99, open = 0;
      return {
        radius: 30, blocks: true,
        update: function (dt, t, ctx) {
          var who = near(ctx, spec.p, 8, 6);
          if (who && t - asked > 9) { asked = t; say(ctx, 'ss_owls_knock', spec.p, 0.8); }
          open = approach(open, t - asked > 4.4 && t - asked < 7.4 ? 1 : 0, 6, dt);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), age = t - asked;
          pen.part(f, 'box', [0, 2.0, 0.1], [3.4, 4.0, 0.2], '#5a3420');
          pen.part(f, 'box', [0, 1.9, 0.16], [2.6, 3.6, 0.2], '#14100e');
          pen.part(child(f, [-1.3, 0, 0.3], 0, -open * 1.9, 0), 'box', [1.3, 1.9, 0], [2.6, 3.6, 0.2], '#3a7ac8');
          pen.part(child(f, [-1.3, 0, 0.3], 0, -open * 1.9, 0), 'box', [2.2, 1.8, 0.16], [0.26, 0.26, 0.2], GOLD, METAL);
          if (open > 0.3) owlet(pen, child(f, [0, 0.1, 0.1 + open * 0.5], 0, 0, 0, 1.25), t, 0, 0.2, true);
          var word = age < 1.2 ? 'KNOCK KNOCK' : (age < 2.8 ? 'WHO?' : (age < 4.4 ? 'WHO WHO?' : (age < 7.4 ? 'OH, IT IS YOU' : 'KNOCK KNOCK')));
          pen.part(f, 'box', [0, 4.7, 0.2], [4.6, 1.2, 0.2], CREAM, { dec: 't~' + word + '~#fff0d2~#3a1c0c~3.83' });
        }
      };
    });

    R.register('owls_frog', function (spec) {
      var croak = -99;
      return {
        radius: 40, blocks: true,
        update: function (dt, t, ctx) { if (t - croak > 6.4) { croak = t; say(ctx, 'ss_owls_croak', spec.p, 0.5); } },
        draw: function (pen, t) {
          var a = t - croak, puff = a < 1.4 ? Math.abs(Math.sin(a * 6.7)) : 0, f = frame(spec.p, spec.yaw || 0, 1.3);
          pen.part(f, 'box', [0, 0.5, 0], [1.3, 0.8, 1.4], '#58b060');
          pen.part(f, 'box', [0, 0.95, 0.35], [1.2, 0.5, 0.9], '#66c06c');
          pen.part(f, 'box', [0, 0.52, 0.72 + puff * 0.2], [0.9 + puff * 0.5, 0.5 + puff * 0.4, 0.3 + puff * 0.5], '#e8f0b0');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 0.4, 1.3, 0.4], [0.36, 0.36, 0.36], '#66c06c');
            pen.part(f, 'box', [s * 0.4, 1.32, 0.6], [0.24, mod(t + 1, 4.3) < 0.15 ? 0.04 : 0.24, 0.04], '#ffd23a', N);
            pen.part(f, 'box', [s * 0.4, 1.32, 0.63], [0.1, 0.16, 0.03], INK);
            pen.part(f, 'box', [s * 0.72, 0.25, -0.3], [0.4, 0.5, 1.1], '#4a9a54');
            pen.part(f, 'box', [s * 0.6, 0.08, 0.7], [0.5, 0.16, 0.5], '#4a9a54');
          }
          pen.part(f, 'box', [0, 1.62, 0.2], [0.9, 0.12, 0.9], INK); pen.part(f, 'box', [0, 1.9, 0.2], [0.56, 0.5, 0.56], INK);
        }
      };
    });

    R.register('owls_periscope', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var up = smooth(clamp(Math.sin(t * 0.4) * 1.6 + 0.8, 0, 1)), f = child(frame(spec.p, 0, 1), [0, -2.6 + up * 2.6, 0], 0, Math.sin(t * 0.7) * 2.2, 0);
          pen.part(f, 'cyl', [0, 1.6, 0], [0.7, 3.4, 0.7], '#7f98ac', METAL);
          pen.part(f, 'box', [0, 3.4, 0.3], [0.9, 0.9, 1.4], '#7f98ac', METAL);
          pen.part(f, 'box', [0, 3.4, 1.05], [0.66, 0.66, 0.1], '#9ff0ff', N);
          pen.part(frame(spec.p, 0, 1), 'cyl', [0, 0.1, 0], [2.4, 0.3, 2.4], '#5a3c2c');
        }
      };
    });

    R.register('owls_treasure', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), g = child(f, [0, 2.2 + Math.sin(t * 1.4 + spec.k) * 0.12, 0], 0, t * 0.7, 0), k;
          pen.part(f, 'box', [0, 0.3, 0], [2.6, 0.6, 2.4], '#8a8078', { ry: 0.2 });
          pen.part(f, 'box', [0.3, 0.7, 0.2], [1.7, 0.5, 1.6], '#a89e92', { ry: 0.7 });
          if (spec.k === 0) {
            for (k = 0; k < 3; k++) {
              var q = child(g, [0, 0, 0], 0, 0, (k - 1) * 0.7);
              pen.part(q, 'torus', [0, 0.1, 0], [0.8, 0.5, 0.8], '#ffd24a', { rx: H, m: 'metal' });
              pen.part(q, 'box', [0, -0.9, 0], [0.18, 1.5, 0.18], '#ffd24a', METAL);
              pen.part(q, 'box', [0.22, -1.45, 0], [0.4, 0.2, 0.16], '#ffd24a', METAL);
            }
          } else if (spec.k === 1) {
            pen.part(g, 'cyl', [0, -0.4, 0], [2.0, 0.5, 2.0], '#ffd24a', METAL);
            for (k = 0; k < 7; k++) { var a = k / 7 * TAU; pen.part(g, 'box', [Math.sin(a) * 0.9, 0.2, Math.cos(a) * 0.9], [0.4, 0.9, 0.16], '#ffd24a', { ry: a, m: 'metal' }); pen.part(g, 'box', [Math.sin(a) * 0.95, 0.76, Math.cos(a) * 0.95], [0.22, 0.22, 0.22], k % 2 ? '#ff5a6a' : GLOW, N); }
          } else {
            pen.part(g, 'cyl', [0, 0, 0], [0.24, 2.4, 0.24], '#ffd24a', { rx: H, m: 'metal' });
            pen.part(g, 'cone', [0, 0, 1.5], [1.3, 1.0, 1.3], '#ffd24a', { rx: -H, m: 'metal' });
            for (k = 0; k < 3; k++) pen.part(g, 'cyl', [0, 0.3, -0.3 + k * 0.34], [0.18, 0.5, 0.18], '#fff2c0', METAL);
          }
          for (k = 0; k < 3; k++) { var u = mod(t * 0.6 + k / 3, 1); pen.part(f, 'box', [Math.sin(k * 2.4 + t) * 1.2, 1.4 + u * 2, Math.cos(k * 1.7) * 1.0], [0.14 * (1 - u), 0.14 * (1 - u), 0.14 * (1 - u)], '#fff6c0', N); }
        }
      };
    });

    /* A herald on the crown: a mouse with a trumpet, who blows it for whoever
       comes in, and paper flying. */
    R.register('owls_herald', function (spec) {
      var blew = -99;
      return {
        radius: 60, blocks: true,
        event: function (kind, msg, ctx) { if (kind === 'cp' && msg && msg.finish) { blew = R.clock(); if (spec.side > 0) say(ctx, 'ss_owls_fanfare', spec.p, 0.8); } },
        draw: function (pen, t) {
          var a = t - blew, f = frame(spec.p, spec.yaw || 0, 1.9), up = a < 2.4 ? 1 : 0, k;
          mouse(pen, f, t + spec.side, { wear: SCARLET, arms: 0 });
          var g = child(f, [0, 1.1, 0.7], up ? -0.35 + Math.sin(a * 14) * 0.05 : 0.7, spec.side * 0.14, 0);
          pen.part(g, 'box', [0, 0, 0.9], [0.12, 0.12, 1.9], GOLD, METAL);
          pen.part(g, 'box', [0, 0, 1.9], [0.4, 0.4, 0.3], GOLD, METAL);
          pen.part(g, 'box', [0, 0, 2.1], [0.6, 0.6, 0.16], GOLD_D, METAL);
          pen.part(g, 'box', [0, -0.42, 1.0], [0.06, 0.7, 0.9], SCARLET, { ry: 0, dec: 'owls_crest' });
          if (a < 3.4) for (k = 0; k < 26; k++) {
            var u = a * (0.7 + hash(k) * 0.5), w = (hash(k * 3.1) - 0.5) * 2.4;
            pen.part(frame([spec.p[0] + 2 + u * 7 * (0.4 + hash(k * 1.7)), spec.p[1] + 3 + u * 9 - u * u * 3.2, spec.p[2] + w * u * 4], t * 4 + k, 1), 'box', [0, 0, 0], [0.5, 0.06, 0.34], COURT[k % 7], { rx: t * 7 + k, m: 'neon' });
          }
        }
      };
    });

    // ------------------------------------------------ light, weather, cloth
    /* The moon.  Most nights a shadow lies across two thirds of it; as the full
       moon comes the shadow slides off -- and the moon, which has an owl's face
       if you look, opens its eyes. */
    R.register('owls_moon', function (spec) {
      var full = 0, r = spec.r || 90;
      return {
        radius: 4000,
        update: function (dt, t, ctx) { full = approach(full, twistOn(ctx) ? 1 : 0, 1.1, dt); },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), k, s, q;
          var flat = child(f, [0, 0, 0], H, 0, 0);
          var disc = function (x, y, z, d, c, o) {
            pen.part(flat, 'cyl', [x, z, -y], [d, 2, d], c, o);
            if (!o.a) pen.part(flat, 'cyl', [x, z - 0.05, -y], [d, 2, d], c, { m: o.m, ry: TAU / 36 });
          };
          for (k = 3; k > 0; k--) pen.part(f, 'cyl', [0, 0, -3 * k], [r * (2 + k * (0.24 + full * 0.22)), 1, r * (2 + k * (0.24 + full * 0.22))], '#bfeaf6', { rx: H, m: 'neon', a: 0.055 + full * 0.05 });
          disc(0, 0, 0, r * 2, '#c8d8de', N);
          disc(-r * 0.03, r * 0.03, 0.8, r * 1.88, '#d4e4e8', N);
          // its seas: two rings for eyes, a beak, a breast, tufts
          var sea = '#a9c0c8';
          for (s = -1; s <= 1; s += 2) {
            pen.part(f, 'cyl', [s * r * 0.34, r * 0.22, 1.4], [r * 0.56, 2, r * 0.56], sea, { rx: H, m: 'neon' });
            pen.part(f, 'cyl', [s * r * 0.34, r * 0.22, 1.7], [r * 0.4, 2, r * 0.4], '#c8d8de', { rx: H, m: 'neon' });
            pen.part(f, 'box', [s * r * 0.5, r * 0.6, 1.5], [r * 0.16, r * 0.34, 2], sea, { rz: -s * 0.5, m: 'neon' });
            if (full > 0.5) {
              q = (full - 0.5) * 2 * (mod(t, 6.7) < 0.2 ? 0.1 : 1);
              pen.part(f, 'cyl', [s * r * 0.34, r * 0.22, 2.4], [r * 0.36, 2, r * 0.36 * q], '#ffc02a', { rx: H, m: 'neon' });
              pen.part(f, 'cyl', [s * r * 0.34, r * 0.22, 3.0], [r * 0.16, 2, r * 0.16 * q], '#20140c', { rx: H });
            }
          }
          pen.part(f, 'box', [0, r * 0.06, 1.8], [r * 0.12, r * 0.18, 2], '#b9ccd2', { rz: H / 2, m: 'neon' });
          [[-0.4, -0.42, 0.24], [0.2, -0.5, 0.34], [0.52, -0.28, 0.16], [-0.1, -0.68, 0.14], [-0.66, -0.1, 0.12]].forEach(function (c) {
            pen.part(f, 'cyl', [c[0] * r, c[1] * r, 1.3], [c[2] * r, 2, c[2] * r], sea, { rx: H, m: 'neon' });
          });
          // the shadow, just the colour of the sky it is in front of
          var off = lerp(0.52, 2.5, smooth(full));
          if (off < 2.3) disc(-off * r, off * r * 0.16, 5, r * 2.02, '#0e3350', N);
          // bats going over it
          for (k = 0; k < 5; k++) {
            var u = mod(t * 0.035 + k * 0.23, 1.5) - 0.25;
            if (u < 0 || u > 1) continue;
            bat(pen, child(f, [(u - 0.5) * r * 3.2, Math.sin(u * 7 + k) * r * 0.24 + (k - 2) * r * 0.16, 12], 0, H, 0, 4.2), t + k);
          }
        }
      };
    });
    var bat = function (pen, f, t) {
      var flap = Math.sin(t * 13) * 0.8;
      pen.part(f, 'box', [0, 0, 0], [0.6, 0.6, 1.1], '#14101c');
      pen.part(f, 'box', [0.18, 0.4, 0.4], [0.14, 0.4, 0.1], '#14101c');
      pen.part(f, 'box', [-0.18, 0.4, 0.4], [0.14, 0.4, 0.1], '#14101c');
      for (var s = -1; s <= 1; s += 2) {
        var w = child(f, [s * 0.3, 0.1, 0], 0, 0, s * flap);
        pen.part(w, 'box', [s * 0.9, 0, 0], [1.7, 0.08, 0.9], '#241a30');
        pen.part(child(w, [s * 1.7, 0, 0], 0, 0, s * flap * 0.7), 'box', [s * 0.7, 0, -0.1], [1.4, 0.07, 0.7], '#241a30');
      }
    };
    R.register('owls_bats', function (spec) {
      return {
        radius: spec.r + 60, blocks: true,
        draw: function (pen, t) {
          for (var k = 0; k < spec.n; k++) {
            var a = t * (0.5 + hash(k) * 0.4) * (k % 2 ? 1 : -1) + k * 2.1, r = spec.r * (0.5 + 0.5 * hash(k * 3.3));
            var p = [spec.p[0] + Math.cos(a) * r, spec.p[1] + Math.sin(t * 1.7 + k) * 5 + hash(k * 5.1) * 12, spec.p[2] + Math.sin(a) * r];
            bat(pen, frame(p, k % 2 ? -a : -a + Math.PI, 1.3), t + k);
          }
        }
      };
    });

    R.register('owls_stars', function (spec) {
      // an owl among them, joined up when somebody has been caught
      var owl = [[-4, 9], [-2.6, 6.8], [0, 7.4], [2.6, 6.8], [4, 9], [3.6, 3], [2.4, -3], [0, -5.6], [-2.4, -3], [-3.6, 3], [-1.5, 5], [1.5, 5], [0, 3.6]];
      var lines = [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [7, 8], [8, 9], [9, 0], [10, 12], [11, 12]], shoot = 0;
      return {
        radius: 4000,
        draw: function (pen, t, ctx) {
          var i, r = spec.r || 560;
          for (i = 0; i < (spec.n || 100); i++) {
            var a = hash(i * 1.7) * TAU, el = 0.12 + hash(i * 3.1) * 0.95;
            if (el < 0.62 && Math.abs(Math.sin(a) + 0.16) < 0.3 && Math.cos(a) > 0) continue;       // (the moon is there)
            var tw = 0.55 + 0.45 * Math.sin(t * (0.7 + hash(i) * 2) + i), s = (1.1 + hash(i * 9.1) * 2.0) * tw;
            pen.part(frame([spec.p[0] + Math.cos(a) * Math.cos(el) * r, spec.p[1] + Math.sin(el) * r * 0.62, spec.p[2] + Math.sin(a) * Math.cos(el) * r], a, 1), 'box', [0, 0, 0], [s, s, s],
                     hash(i * 4.3) < 0.2 ? '#ffe6b0' : '#f0fbff', { rz: 0.78, m: 'neon' });
          }
          var lit = clamp(1 - (t - caught) / 5, 0, 1), f = frame(spec.owl_p, Math.atan2(spec.p[0] - spec.owl_p[0], spec.p[2] - spec.owl_p[2]), 9);
          for (i = 0; i < owl.length; i++) {
            var eye = i === 10 || i === 11, w = (eye ? 0.62 : 0.34) * (1 + lit * 0.7);
            pen.part(f, 'box', [owl[i][0], owl[i][1], 0], [w, w, w], eye && lit > 0 ? '#ffb52a' : '#ffffff', { rz: 0.78, m: 'neon' });
          }
          lines.forEach(function (l) {
            pen.rod(point(f, [owl[l[0]][0], owl[l[0]][1], 0]), point(f, [owl[l[1]][0], owl[l[1]][1], 0]), 0.5 + lit * 0.9, '#bfeaff', { m: 'neon', a: 0.16 + lit * 0.7 }, 'box');
          });
          // one falls, now and then
          var u = mod(t, 17) / 1.1, n = Math.floor(t / 17);
          if (u < 1) {
            var x = (hash(n) - 0.5) * 500, z = -260 - hash(n * 2.2) * 160, y = 260 - u * 90;
            pen.rod([spec.p[0] + x + u * 210, y, spec.p[2] + z], [spec.p[0] + x + u * 210 - 60 * Math.sin(u * Math.PI), y + 26, spec.p[2] + z], 1.6, '#f4fdff', { m: 'neon', a: Math.sin(u * Math.PI) }, 'box');
          }
        }
      };
    });

    /* Eyes in the wood, a pair here and a pair there: shut, open, gone. */
    R.register('owls_dark', function (spec) {
      return {
        radius: 2000,
        draw: function (pen, t, ctx) {
          var on = twistOn(ctx);
          spec.at.forEach(function (p, i) {
            var u = mod(t * (on ? 0.5 : 0.21) + hash(i * 2.7) * 9, 1.4), open = clamp(Math.min(u, 1.0 - u) * 9, 0, 1), blink = mod(t + i * 1.7, 5) < 0.16 ? 0.1 : 1;
            if (open <= 0) return;
            var f = frame(p, Math.atan2(spec.p[0] - p[0], spec.p[2] - p[2]), p[3] || 1);
            for (var s = -1; s <= 1; s += 2) {
              pen.part(f, 'box', [s * 2.1, 0, 0], [2.7, 2.7 * open * blink, 0.6], '#ffb52a', N);
              pen.part(f, 'box', [s * 2.1 + Math.sin(t * 0.6 + i) * 0.4, 0, 0.4], [1.2, 1.4 * open * blink, 0.4], '#160e08');
            }
          });
        }
      };
    });

    R.register('owls_moths', function (spec) {
      var n = spec.n || 6, h = spec.h || 3, sd = spec.seed || 0;
      return {
        radius: spec.r + h + 40, blocks: true,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var k = 0; k < n; k++) {
            var i = k + sd * 9, a = t * (0.7 + hash(i) * 0.8) * (k % 2 ? 1 : -1) + i, r = spec.r * (0.55 + 0.45 * Math.sin(t * 1.9 + i * 2.3));
            var p = [spec.p[0] + Math.cos(a) * r, spec.p[1] + Math.sin(t * 1.4 + i) * h * 0.5, spec.p[2] + Math.sin(a) * r];
            var f = frame(p, -a + (k % 2 ? 0 : Math.PI), spec.big ? 0.9 : 0.6), flap = Math.sin(t * 24 + i) * 0.9;
            pen.part(f, 'box', [0, 0, 0], [0.24, 0.24, 0.8], '#e8dcc0');
            pen.part(child(f, [0.1, 0.05, 0], 0, 0, flap), 'box', [0.5, 0, 0], [0.9, 0.05, 0.8], k % 3 ? '#fff2d8' : '#f0c890');
            pen.part(child(f, [-0.1, 0.05, 0], 0, 0, -flap), 'box', [-0.5, 0, 0], [0.9, 0.05, 0.8], k % 3 ? '#fff2d8' : '#f0c890');
          }
        }
      };
    });

    /* Fireflies: they come on, drift and go off. */
    R.register('owls_motes', function (spec) {
      var n = spec.n || 20;
      return {
        radius: spec.w + 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < n; i++) {
            var glow = Math.max(0, Math.sin(t * (0.8 + hash(i) * 0.8) + i * 2.4));
            if (glow < 0.08) continue;
            var p = [spec.p[0] + (hash(i * 3.1) - 0.5) * spec.w + Math.sin(t * 0.5 + i) * 2.4, spec.p[1] + (hash(i * 5.7) - 0.5) * spec.h + Math.sin(t * 0.8 + i * 1.7) * 1.2,
                     spec.p[2] + (hash(i * 7.9) - 0.5) * spec.w + Math.cos(t * 0.45 + i) * 2.4];
            var c = spec.warm ? '#ffd27a' : (i % 3 ? '#d8ff7a' : GLOW), s = 0.2 + glow * 0.16;
            pen.part(frame(p, t + i, 1), 'box', [0, 0, 0], [s, s, s], c, N);
            pen.part(frame(p, 0, 1), 'sph', [0, 0, 0], [s * 5, s * 5, s * 5], c, { m: 'neon', a: 0.16 * glow });
          }
        }
      };
    });

    R.register('owls_lantern', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), h = spec.h, k;
          for (k = 0; k < 7; k++) {
            var u = mod(t * 0.35 + k / 7, 1), w = (1 - u) * 2.6 + 0.5;
            for (var s = 0; s < 4; s++) pen.part(child(f, [0, 0, 0], 0, s * H, 0), 'box', [Math.sin(t * 3 + k * 2) * 0.5, (u - 0.5) * h * 0.9, 2.24], [w, 2.6 * (1 - u) + 0.6, 0.08], k % 2 ? '#ff9a3a' : '#fff6c8', N);
          }
          pen.part(f, 'sph', [0, 0, 0], [19 + Math.sin(t * 2.3), h * 1.25, 19 + Math.sin(t * 2.3)], '#ffb84a', { m: 'neon', a: 0.075 });
          pen.part(f, 'sph', [0, 0, 0], [12, h * 1.1, 12], '#ffd27a', { m: 'neon', a: 0.09 });
        }
      };
    });

    /* A shaft of moonlight, down to where it falls. */
    R.register('owls_shaft', function (spec) {
      var lean = spec.lean || [0, 0];
      return {
        radius: spec.h + 60,
        draw: function (pen, t, ctx) {
          var k, on = twistOn(ctx) ? 1.8 : 1, p = spec.p, top = [p[0] + lean[0] * spec.h, p[1] + spec.h, p[2] + lean[1] * spec.h];
          for (k = 0; k < 3; k++) pen.rod(p, top, spec.r * 2 * (1 - k * 0.27) * (1 + Math.sin(t * 0.7 + k) * 0.03), '#cfeefa', { m: 'neon', a: 0.055 * on });
          for (k = 0; k < 12 && pen.near; k++) {
            var u = mod(t * 0.03 + hash(k), 1), a = hash(k * 3) * TAU + t * 0.1, r = spec.r * 0.8 * hash(k * 5);
            pen.part(frame([lerp(top[0], p[0], u) + Math.cos(a) * r, lerp(top[1], p[1], u), lerp(top[2], p[2], u) + Math.sin(a) * r], t, 1), 'box', [0, 0, 0], [0.16, 0.16, 0.16], '#ffffff', N);
          }
        }
      };
    });

    R.register('owls_glowworms', function (spec) {
      return {
        radius: spec.w + 40,
        draw: function (pen, t, ctx) {
          var who = ctx && ctx.players ? ctx.players() : [];
          for (var i = 0; i < spec.n; i++) {
            var x = spec.p[0] + (hash(i * 3.3) - 0.5) * spec.w, z = spec.p[2] + (hash(i * 7.7) - 0.5) * spec.d, h = 0.5 + hash(i * 1.9) * 2.2, bright = 0.45 + 0.35 * Math.sin(t * 1.3 + i * 1.7);
            for (var k = 0; k < who.length; k++) if (who[k].pos && Math.hypot(who[k].pos[0] - x, who[k].pos[2] - z) < 5) bright = 1;
            var f = frame([x, spec.p[1], z], 0, 1), sway = Math.sin(t * 0.9 + i) * 0.06;
            pen.part(child(f, [0, 0, 0], sway, 0, sway), 'box', [0, -h / 2, 0], [0.07, h, 0.07], '#4fd8c8', { m: 'neon', a: 0.55 });
            pen.part(f, 'box', [sway * h, -h - 0.08, -sway * h], [0.2, 0.26, 0.2], bright > 0.8 ? '#c8fff2' : (bright > 0.5 ? GLOW : '#3aa898'), N);
            if (pen.near && i % 3 === 0) pen.part(f, 'sph', [0, -h, 0], [1.6, 1.6, 1.6], GLOW, { m: 'neon', a: 0.07 + bright * 0.06 });
          }
        }
      };
    });

    /* The Well of the Court: light coming up it in rings. */
    R.register('owls_well', function (spec) {
      return {
        radius: spec.h + 60,
        draw: function (pen, t, ctx) {
          var on = twistOn(ctx) ? 1 : 0, f = frame(spec.p, 0, 1), r = spec.r, k;
          for (k = 0; k < 6; k++) {
            var u = mod(t * 0.11 + k / 6, 1), w = r * 2 * (0.94 - u * 0.12);
            pen.part(f, 'torus', [0, u * spec.h - 8, 0], [w, 1.4, w], '#cfeefa', { m: 'neon', a: 0.3 * Math.sin(u * Math.PI) });
          }
          pen.part(f, 'cyl', [0, 4, 0], [r * 1.96, 1, r * 1.96], '#dff6ff', { m: 'neon', a: 0.75 });
          pen.part(f, 'cyl', [0, 24, 0], [r * 1.5, 40, r * 1.5], '#cfeefa', { m: 'neon', a: 0.05 + on * 0.06 });
          for (k = 0; k < 18; k++) {
            var v = mod(t * (0.05 + hash(k) * 0.06) + hash(k * 3), 1), a = k * 2.4 + t * 0.2, q = r * (0.3 + 0.6 * hash(k * 7));
            pen.part(f, 'box', [Math.cos(a) * q, v * 66, Math.sin(a) * q], [0.3, 0.3, 0.3], '#f4fdff', { m: 'neon', ry: a });
          }
        }
      };
    });

    /* A ring of lamps hung over the floor by ropes: jars with fireflies in. */
    R.register('owls_fireflies', function (spec) {
      return {
        radius: spec.top + 60,
        draw: function (pen, t) {
          var f = child(frame(spec.p, t * 0.07, 1), [0, 0, 0], Math.sin(t * 0.5) * 0.02, 0, Math.cos(t * 0.4) * 0.02), k, r = spec.r;
          for (k = 0; k < 14; k++) {
            var a = k / 14 * TAU, x = Math.sin(a) * r, z = Math.cos(a) * r, m = a + TAU / 28;
            pen.part(f, 'box', [Math.sin(m) * r * 0.99, 0, Math.cos(m) * r * 0.99], [r * 0.47, 0.7, 0.9], GOLD_D, { ry: m, m: 'metal' });
            pen.part(f, 'box', [x, -1.4, z], [0.12, 2.4, 0.12], IRON);
            pen.part(f, 'cyl', [x, -3.6, z], [1.7, 2.4, 1.7], '#dff6ff', { m: 'glass', a: 0.3 });
            pen.part(f, 'cyl', [x, -2.3, z], [1.3, 0.4, 1.3], GOLD, METAL);
            for (var q = 0; q < 3; q++) pen.part(f, 'box', [x + Math.sin(t * 2 + q * 2 + k) * 0.45, -3.7 + Math.sin(t * 1.6 + q * 3 + k) * 0.7, z + Math.cos(t * 1.8 + q + k) * 0.45], [0.26, 0.26, 0.26], q ? '#e8ff8a' : '#ffd27a', N);
            if (pen.near) pen.part(f, 'sph', [x, -3.6, z], [4, 4, 4], '#ffe07a', { m: 'neon', a: 0.09 });
          }
          for (k = 0; k < 4; k++) { var b = k / 4 * TAU; pen.rod(point(f, [Math.sin(b) * r, 0.3, Math.cos(b) * r]), [spec.p[0], spec.p[1] + spec.top * 0.7, spec.p[2]], 0.4, '#6a5a4a', null, 'box'); }
        }
      };
    });

    R.register('owls_ring', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = child(frame(spec.p, 0, 1), [0, 0, 0], Math.sin(t * 0.8) * 0.02, 0, 0), r = spec.r, k;
          for (k = 0; k < 14; k++) {
            var a = k / 14 * TAU;
            pen.part(f, 'box', [Math.sin(a) * r, 0, Math.cos(a) * r], [r * 0.47, 0.7, 1.0], GOLD, { ry: a, m: 'metal' });
            if (k % 2) continue;
            pen.part(f, 'box', [Math.sin(a) * r, 1.0, Math.cos(a) * r], [0.44, 1.5, 0.44], '#fff6e2');
            pen.part(f, 'box', [Math.sin(a) * r, 2.0 + Math.sin(t * 13 + k) * 0.06, Math.cos(a) * r], [0.26, 0.6, 0.26], '#ffd27a', N);
          }
          for (k = 0; k < 2; k++) pen.part(f, 'box', [0, 0, 0], [k ? 1.0 : r * 2, 0.6, k ? r * 2 : 1.0], GOLD_D, METAL);
          pen.part(f, 'cyl', [0, 0.35, 0], [6.4, 0.3, 6.4], '#8e3a5a');
          for (k = 0; k < 4; k++) { var b = (k + 0.5) / 4 * TAU; pen.rod(point(f, [Math.sin(b) * r, 0.3, Math.cos(b) * r]), [spec.p[0] + Math.sin(b) * 1.5, spec.top, spec.p[2] + Math.cos(b) * 1.5], 0.26, GOLD_D, METAL, 'box'); }
        }
      };
    });

    R.register('owls_ripples', function (spec) {
      return {
        radius: spec.r + 60,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), k;
          for (k = 0; k < 7; k++) {
            var n = Math.floor(t * 0.4 + k / 7), u = mod(t * 0.4 + k / 7, 1), a = hash(n * 3.1 + k) * TAU, d = spec.r * 0.8 * Math.sqrt(hash(n * 1.3 + k * 5));
            var w = 1 + u * 9;
            if (d + w / 2 < spec.r) pen.part(f, 'torus', [Math.cos(a) * d, 0, Math.sin(a) * d], [w, 0.2, w], '#dff6ff', { m: 'neon', a: 0.4 * (1 - u) });
          }
          for (k = 0; k < 6; k++) {
            // lily pads, one in flower
            var b = k * 1.13 + 0.5, q = spec.r * (0.82 + 0.07 * Math.sin(k * 3)), p = child(f, [Math.cos(b) * q, 0.03 + Math.sin(t + k) * 0.03, Math.sin(b) * q], 0, k, 0);
            pen.part(p, 'cyl', [0, 0, 0], [3.0, 0.14, 3.0], k % 2 ? '#3f9a5e' : '#58b060');
            if (k % 2) for (var e = 0; e < 5; e++) pen.part(child(p, [0, 0.1, 0], 0, e / 5 * TAU, 0), 'box', [0, 0.35, 0.34], [0.5, 0.8, 0.12], e % 2 ? '#ffd6ea' : '#ffffff', { rx: 0.6 });
          }
          for (k = 0; k < 2; k++) {
            // two silver carp, going round under the moon
            var c = t * 0.22 * (k ? 1 : -1) + k * 2.2, rr = spec.r * (0.52 + k * 0.2), g = frame([spec.p[0] + Math.cos(c) * rr, spec.p[1] - 1.6, spec.p[2] + Math.sin(c) * rr], k ? -c : -c + Math.PI, 1.3), sw = Math.sin(t * 5 + k);
            pen.part(g, 'box', [0, 0, 0.4], [0.9, 0.9, 2.2], k ? '#ff9a4a' : '#eaf4fa');
            pen.part(child(g, [0, 0, -0.7], 0, sw * 0.3, 0), 'box', [0, 0, -0.6], [0.6, 0.7, 1.3], k ? '#ffffff' : '#c8d8e4');
            pen.part(child(g, [0, 0, -1.8], 0, sw * 0.6, 0), 'box', [0, 0, -0.5], [0.12, 1.2, 1.0], k ? '#ff9a4a' : '#eaf4fa');
          }
        }
      };
    });

    var TINTS = ['#f0963a', '#d86a2a', '#c23a34', '#e8b440', '#58b094', '#8ed0a0'];
    /* Leaves coming down, each its own way. */
    R.register('owls_leaffall', function (spec) {
      return {
        radius: spec.w + 60,
        draw: function (pen, t) {
          if (!pen.near) return;
          var sd = (spec.seed || 0) * 31;
          for (var i = 0; i < spec.n; i++) {
            var k = i + sd, u = mod(t * (0.045 + hash(k) * 0.03) + hash(k * 2.3), 1), sw = Math.sin(t * 1.5 + k);
            var p = [spec.p[0] + (hash(k * 5.1) - 0.5) * spec.w + sw * 2, spec.p[1] + (0.5 - u) * spec.h, spec.p[2] + (hash(k * 8.7) - 0.5) * spec.d + Math.cos(t * 1.2 + k) * 1.6];
            pen.part(frame(p, k + t * 0.6, 1), 'box', [0, 0, 0], [1.1, 0.07, 0.7], TINTS[k % 6], { rz: sw * 0.8, rx: Math.cos(t * 1.7 + k) * 0.5 });
          }
        }
      };
    });
    /* The Windfall's wind: leaves going by in it, and the streaks it makes. */
    R.register('owls_gale', function (spec) {
      return {
        radius: spec.w + 60,
        draw: function (pen, t) {
          for (var i = 0; i < spec.n; i++) {
            var gust = 0.7 + 0.3 * Math.sin(t * 1.43 + 0.4), u = mod(-t * (0.16 + hash(i) * 0.12) + hash(i * 2.3), 1);
            var p = [spec.p[0] + (u - 0.5) * spec.w, spec.p[1] + (hash(i * 4.1) - 0.5) * spec.h + Math.sin(t * 2 + i + u * 9) * 2.4, spec.p[2] + (hash(i * 6.7) - 0.5) * spec.d + Math.sin(u * 7 + i) * 4];
            if (i % 4) pen.part(frame(p, i + t * 3, 1), 'box', [0, 0, 0], [1.3, 0.08, 0.8], TINTS[i % 4], { rx: t * 4 + i, rz: t * 2.6 });
            else pen.part(frame(p, 0, 1), 'box', [0, 0, 0], [12 + hash(i) * 14, 0.14, 0.14], '#eafcff', { m: 'neon', a: 0.3 * gust * Math.sin(u * Math.PI) });
          }
        }
      };
    });
    R.register('owls_sock', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), g = child(f, [0, 0, 0], 0, Math.sin(t * 0.7) * 0.2, 0.25 - 0.15 * Math.sin(t * 1.43));
          pen.part(f, 'box', [0, -7, 0], [0.4, 15, 0.4], IRON);
          for (var k = 0; k < 6; k++) {
            pen.part(g, 'cyl', [-0.9, 0, 0], [2.1 - k * 0.2, 1.8, 2.1 - k * 0.2], k % 2 ? '#fff6e2' : '#e0603a', { rz: H });
            g = child(g, [-1.75, 0, 0], 0, Math.sin(t * 5 - k) * 0.12, Math.sin(t * 4 - k * 0.8) * 0.12 + 0.05);
          }
        }
      };
    });
    /* A pinwheel somebody has stuck in the planks: it says how hard it blows. */
    R.register('owls_pinwheel', function (spec) {
      var a = 0, last = null;
      return {
        radius: 30,
        draw: function (pen, t) {
          var gust = 1.2 + 4.5 * Math.max(0, Math.sin(TAU * t / 4.4 + 0.4 + spec.k * 0.2));
          if (last !== null) a += clamp(t - last, 0, 0.1) * gust * 2.4;
          last = t;
          var f = frame(spec.p, H + Math.sin(t * 0.8 + spec.k) * 0.2, 1), c = [COURT[spec.k % 7], CREAM];
          pen.part(f, 'box', [0, 1.9, 0], [0.2, 3.8, 0.2], '#6b4a2a');
          for (var k = 0; k < 8; k++) pen.part(child(f, [0, 3.8, 0.24], 0, 0, a + k * TAU / 8), 'box', [0.28, 0.72, 0], [0.62, 1.1, 0.07], c[k % 2], { ry: 0.5 });
          pen.part(f, 'box', [0, 3.8, 0.4], [0.3, 0.3, 0.2], GOLD, METAL);
        }
      };
    });
    R.register('owls_banner', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), w = spec.w, n = 8, h = spec.h / n, c = COURT[spec.k % 7], g;
          pen.part(f, 'box', [0, 0.2, 0.4], [w + 1.4, 0.6, 0.6], GOLD, METAL);
          g = child(f, [0, 0, 0.5], 0.05, 0, 0);
          for (var k = 0; k < n; k++) {
            g = child(g, [0, 0, 0], Math.sin(t * 1.7 - k * 0.7 + spec.k) * 0.06, 0, 0);
            pen.part(g, 'box', [0, -h / 2, 0], [w, h + 0.05, 0.18], c);
            pen.part(g, 'box', [w / 2 - 0.3, -h / 2, 0.1], [0.4, h + 0.05, 0.1], GOLD);
            pen.part(g, 'box', [-w / 2 + 0.3, -h / 2, 0.1], [0.4, h + 0.05, 0.1], GOLD);
            if (w > 5 && k === 2) pen.part(g, 'box', [0, -h * 0.75, 0.14], [w * 0.7, w * 0.7, 0.1], c, { a: -1, dec: 'owls_crest' });
            g = child(g, [0, -h, 0], 0, 0, 0);
          }
          for (k = -1; k <= 1; k++) pen.part(g, 'box', [k * w * 0.32, -0.5, 0], [w * 0.28, 1.4 - Math.abs(k) * 0.4, 0.16], c);
        }
      };
    });

    /* The clock-tree: a face for the hours and one for the moon, which comes
       round to full as the full moon does; and what is behind the little door. */
    R.register('owls_clock', function (spec) {
      var full = 0, out = 0, struck = -99, was = false;
      return {
        radius: 160,
        update: function (dt, t, ctx) {
          var on = twistOn(ctx);
          if (on && !was) { struck = t; say(ctx, 'ss_owls_clock', spec.p, 0.9); }
          was = on;
          full = approach(full, on ? 1 : 0, 1.4, dt);
          out = approach(out, t - struck < 6 || mod(t, 60) < 4 ? 1 : 0, 6, dt);
        },
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), r = spec.r, k;
          pen.part(f, 'cyl', [0, 0, 0.3], [r * 2.2, 0.8, r * 2.2], GOLD_D, { rx: H, m: 'metal' });
          pen.part(f, 'cyl', [0, 0, 0.6], [r * 1.96, 0.8, r * 1.96], '#fff2cc', { rx: H, m: 'neon' });
          for (k = 0; k < 12; k++) { var a = k / 12 * TAU; pen.part(f, 'box', [Math.sin(a) * r * 0.82, Math.cos(a) * r * 0.82, 1.1], [0.5, k % 3 ? 1.0 : 1.8, 0.2], '#3a1c0c', { rz: -a }); }
          var m = t / 3600 % 1 * TAU, h = t / 43200 % 1 * TAU;
          pen.part(child(f, [0, 0, 1.2], 0, 0, -h), 'box', [0, r * 0.24, 0], [0.7, r * 0.5, 0.2], '#3a1c0c');
          pen.part(child(f, [0, 0, 1.4], 0, 0, -m), 'box', [0, r * 0.36, 0], [0.45, r * 0.76, 0.2], '#3a1c0c');
          pen.part(child(f, [0, 0, 1.5], 0, 0, -t % TAU * 0.105 * 10 / 10), 'box', [0, r * 0.34, 0], [0.16, r * 0.86, 0.1], SCARLET);
          // the moon's own dial, under it
          var d = child(f, [0, -r * 1.75, 0.5], 0, 0, 0), q = r * 0.52, off = lerp(0.6, 2.2, smooth(full));
          pen.part(d, 'cyl', [0, 0, 0], [q * 2.3, 0.7, q * 2.3], GOLD_D, { rx: H, m: 'metal' });
          pen.part(d, 'cyl', [0, 0, 0.2], [q * 2, 0.7, q * 2], '#f4fbff', { rx: H, m: 'neon' });
          if (off < 2) pen.part(d, 'cyl', [-off * q * 0.5, 0, 0.4], [q * 2 * (1 - off * 0.24), 0.7, q * 2], '#20345e', { rx: H });
          // the pendulum, in its slot
          var p = child(f, [0, -r * 2.5, 0.6], 0, 0, Math.sin(t * 1.6) * 0.24);
          pen.part(p, 'box', [0, -8, 0], [0.5, 16, 0.3], GOLD, METAL);
          pen.part(p, 'cyl', [0, -16.6, 0], [4.6, 0.7, 4.6], GOLD, { rx: H, m: 'metal' });
          pen.part(p, 'cyl', [0, -16.6, 0.3], [3.0, 0.6, 3.0], '#fff2cc', { rx: H, m: 'neon' });
          // cuckoo
          var c = child(f, [0, r * 1.75, 0.4 + out * 3.6], 0, 0, 0);
          pen.part(child(f, [-1.9, r * 1.75, 0.8], 0, -out * 2, 0), 'box', [0.95, 0.4, 0], [1.9, 4.2, 0.3], '#3f8a6c');
          pen.part(child(f, [1.9, r * 1.75, 0.8], 0, out * 2, 0), 'box', [-0.95, 0.4, 0], [1.9, 4.2, 0.3], '#3f8a6c');
          if (out > 0.05) {
            pen.part(f, 'box', [0, r * 1.75 - 1.3, 0.4 + out * 1.8], [0.5, 0.4, out * 3.6], GOLD_D, METAL);
            owlet(pen, child(c, [0, -1.2, 0], Math.sin(t * 6) * 0.2, 0, 0, 1.6), t, 0, 0.2, true);
          }
        }
      };
    });

    /* The acorns, over where the race has its rollers. */
    R.register('owls_acorns', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t, ctx) {
          var ex = ctx && ctx.extra ? ctx.extra() : null, list = ex && ex.rollers || [], h = clock(ctx, 'lc', t);
          list.forEach(function (r) {
            if (spec.ids.indexOf(r.id) < 0) return;
            var u = mod(h + r.ph, r.period) / r.travel;
            if (u > 1) return;
            var len = Math.hypot(r.b[0] - r.a[0], r.b[2] - r.a[2]), p = [lerp(r.a[0], r.b[0], u), lerp(r.a[1], r.b[1], u) + r.r, lerp(r.a[2], r.b[2], u)];
            var f = child(frame(p, Math.atan2(r.b[0] - r.a[0], r.b[2] - r.a[2]), r.r), [0, 0, 0], u * len / r.r, 0, 0);
            pen.part(f, 'sph', [0, 0, 0], [2.3, 2.3, 2.3], '#d8943e');
            pen.part(f, 'sph', [0.42, 0, 0], [2.36, 2.44, 2.44], '#7a4a28');
            pen.part(f, 'cyl', [1.5, 0, 0], [0.34, 0.8, 0.34], '#5a3420', { rz: H });
            pen.part(f, 'cone', [-1.24, 0, 0], [0.4, 0.4, 0.4], '#5a3420', { rz: H });
            for (var k = 0; k < 6; k++) { var a = k / 6 * TAU; pen.part(f, 'box', [0.62, Math.cos(a) * 1.05, Math.sin(a) * 1.05], [0.5, 0.3, 0.3], '#94602e', { rx: a }); }
          });
        }
      };
    });

    /* The leaves the full moon brings down, to hide under: they drift in,
       hang over their patch of ground glowing, and are gone when it is. */
    R.register('owls_leaves', function (spec) {
      var in_ = 0;
      return {
        radius: 400,
        update: function (dt, t, ctx) { in_ = approach(in_, twistOn(ctx) ? 1 : 0, twistOn(ctx) ? 2.2 : 3.5, dt); },
        draw: function (pen, t, ctx) {
          if (in_ < 0.03) return;
          spec.at.forEach(function (q, i) {
            // q = [x, y, z, w, d]: a leaf in slips, broad in the middle, its
            // stalk and its veins, thin enough to see the owls through
            var w = Math.max(q[3], q[4]), y = q[1] + 9.2 + (1 - in_) * 30 + Math.sin(t * 1.3 + i) * 0.25, k;
            var f = child(frame([q[0], y, q[2]], i * 0.9, 1), [0, 0, 0], Math.sin(t * 0.9 + i) * 0.06, 0, Math.sin(t * 1.1 + i * 2) * 0.07);
            for (k = 0; k < 6; k++) {
              var z = (k - 2.5) * w * 0.19, wide = w * [0.5, 0.86, 1.0, 0.92, 0.64, 0.26][k], lift = -Math.pow(Math.abs(k - 2.2) / 3, 2) * 1.6;
              pen.part(f, 'box', [0, lift, z], [wide, 0.16, w * 0.185], k % 2 ? '#3fd890' : '#52e8a0', { m: 'neon', a: 0.42 });
              pen.part(f, 'box', [0, lift + 0.12, z], [0.34, 0.14, w * 0.2], '#d8ffe8', { m: 'neon', a: 0.8 });
              if (k > 0 && k < 5) for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * wide * 0.25, lift + 0.1, z - 0.3], [wide * 0.48, 0.08, 0.14], '#d8ffe8', { m: 'neon', a: 0.6, ry: s * 0.4 });
            }
            pen.part(f, 'box', [0, -0.7, -w * 0.66], [0.3, 0.24, w * 0.3], '#3fbf80', { rx: -0.3 });
            var g = frame([q[0], q[1] + 0.09, q[2]], 0, 1);
            pen.part(g, 'box', [0, 0, 0], [q[3], 0.05, q[4]], '#1d5a52', { a: 0.5 * in_, dec: 'owls_leafmark', dw: 1 });
            for (k = 0; k < 4; k++) pen.part(g, 'box', [k < 2 ? (k ? 0.5 : -0.5) * q[3] : 0, 0.3, k < 2 ? 0 : (k > 2 ? 0.5 : -0.5) * q[4]], [k < 2 ? 0.16 : q[3], 0.6, k < 2 ? q[4] : 0.16], '#7affc0', { m: 'neon', a: 0.5 * in_ });
          });
        }
      };
    });

    // ========================================================== machines
    if (M) {
      var def = M.KINDS, P = M.p;
      /* Owls hoot as they wake, each of them a note of its own, so that the
         seven of the Grand Chamber go round like a tune; and what is caught
         lights the owl in the stars. */
      var hoot = function (m, L, ctx, at, note) {
        if (L.wake > 0 && !m.st.awake) { m.st.awake = true; say(ctx, 'ss_owls_hoot' + (note || 0), at, 0.9); }
        if (L.stare && !m.st.open) { m.st.open = true; say(ctx, 'ss_owls_stare', at, 0.5); }
        if (!L.wake) m.st.awake = m.st.open = false;
      };
      var heard = function (m, e, msg, ctx) {
        if (e !== 'gazed') return;
        caught = R.clock();
        var at = M.where(ctx, msg);
        say(ctx, 'ss_owls_puff', at, msg.me ? 1 : 0.6);
        if (at) puffs.push({ p: at.slice(), t: R.clock() });
        if (msg.me && ctx && ctx.toast) ctx.toast(m.kind === 'owls_lamp' ? 'Shhh! Not while the lamp is on you' : 'It saw you move! Freeze when they open', 'bad');
        return true;
      };
      var hidden = function (m, pos) {
        var s = m.s, i, rows = s.covers || [];
        for (i = 0; i < rows.length; i++) if (M.inRect(rows[i], pos)) return true;
        if (m.twisted) for (rows = s.leaves || [], i = 0; i < rows.length; i++) if (M.inRect(rows[i], pos)) return true;
        return false;
      };
      var kin = function (own) {
        var out = {}, k;
        for (k in def.gaze) out[k] = def.gaze[k];
        for (k in own) out[k] = own[k];
        return out;
      };
      M.register('owls_gaze', kin({
        sees: function (m, pos) {
          return M.inRect(m.s.rect, pos) && pos[1] >= m.s.y0 && pos[1] <= m.s.y1 && !hidden(m, pos);
        }
      }));
      M.register('owls_wedge', kin({
        sees: function (m, pos) {
          var s = m.s, dx = pos[0] - s.mid[0], dz = pos[2] - s.mid[1], r = Math.hypot(dx, dz);
          return pos[1] >= s.y0 && pos[1] <= s.y1 && r >= s.r0 && r <= s.r1 && Math.abs(M.wrap(Math.atan2(dz, dx) - s.way)) <= s.half && !hidden(m, pos);
        }
      }));
      M.register('owls_lamp', kin({
        spot: function (m, t) { var s = m.s; return M.along(s.pts, s.cum, M.phase(t, s.period, s.ph) * s.cum[s.cum.length - 1]); },
        lid: function () { return 1; },
        staring: function () { return 1; },
        sees: function (m, pos) {
          return M.inRect(m.s.rect, pos) && pos[1] >= m.s.y0 && pos[1] <= m.s.y1 && !hidden(m, pos);
        },
        watches: function (m, pos, t) {
          if (!this.sees(m, pos)) return false;
          var q = this.spot(m, t);
          return Math.hypot(pos[0] - q[0], pos[2] - q[2]) < m.s.r;
        }
      }));
      M.register('owls_pool', {
        clock: 'hazard',
        touch: function (m, body) {
          var p = m.s.p, pos = body.pos;
          if (pos[1] > p[1] - 12 && pos[1] < p[1] - 1.2 && Math.hypot(pos[0] - p[0], pos[2] - p[2]) < m.s.r) return { back: true, e: 'splash' };
          return null;
        },
        draw: function () {},
        heard: function (m, e, msg, ctx) {
          say(ctx, 'ss_owls_splash', M.where(ctx, msg), 1);
          if (msg.me && ctx && ctx.toast) ctx.toast('Fished out. The clerk has made a note of it', 'bad');
        }
      });
      M.register('owls_record', {
        clock: 'hazard', draw: function () {},
        heard: function (m, e, msg, ctx) {
          if (e !== 'acquitted') return;
          say(ctx, 'ss_owls_acquitted', M.where(ctx, msg), 0.9);
          if (msg.me && ctx && ctx.toast) ctx.toast('NOT GUILTY -- not one owl saw you', 'good');
        }
      });

      // a ring of breath where somebody was blown away, feathers in it
      var puffs = [];
      R.register('owls_puffs', function () {
        return {
          radius: 4000,
          draw: function (pen, t) {
            puffs = puffs.filter(function (q) { return t - q.t < 1.1; });
            puffs.forEach(function (q) {
              var u = (t - q.t) / 1.1, f = frame([q.p[0], q.p[1] + 2.6, q.p[2]], 0, 1), w = 3 + u * 15;
              pen.part(f, 'torus', [0, 0, 0], [w, 3 * (1 - u) + 0.6, w], '#eafcff', { m: 'neon', a: 0.55 * (1 - u) });
              for (var k = 0; k < 9; k++) {
                var a = k / 9 * TAU + 0.4, r = 1 + u * (5 + (k % 3) * 2);
                pen.part(f, 'box', [Math.sin(a) * r, Math.sin(u * 3) * 3 - u * u * 3 + (k % 2), Math.cos(a) * r], [1.3, 0.12, 0.5], k % 2 ? '#fff1d8' : '#c88a48', { ry: a + t * 3, rx: t * 5 + k });
              }
            });
          }
        };
      });

      /* The First Bench's light on the birch: a tile of it for every patch they
         can see, so what the leaves hide stays dark. */
      M.look('owls_eyes', {
        draw: function (pen, m, t, ctx) {
          var s = m.s, L = lids([s.period, s.shut, s.wake, s.ph], t), r = s.rect, a = L.stare ? 0.36 : L.wake * 0.16;
          hoot(m, L, ctx, s.eyes[1], 0);
          if (a < 0.02) return;
          for (var x = r[0] + 1.9; x < r[1]; x += 3.8) {
            for (var z = r[2] + 2.6; z < r[3] - 1; z += 3.6) {
              if (s.gap && x > s.gap[0] && x < s.gap[1]) continue;
              if (!def.owls_gaze.sees(m, [x, s.y0 + 4, z])) continue;
              pen.part(frame([x, s.y0 + 4.1, z], 0, 1), 'box', [0, 0, 0], [3.7, 0.05, 3.5], L.stare ? '#ffb52a' : '#ffe08a', { m: 'neon', a: a });
            }
          }
          if (L.stare) s.eyes.forEach(function (e, i) {
            var f = frame([e[0], e[1] + 1.4, e[2] - 1], Math.PI, 1);
            beams(pen, f, [[-4, 0, 0], [4, 0, 0]], [[e[0] - 9, s.y0 + 4, r[2] + 6], [e[0], s.y0 + 4, r[2] + 9], [e[0] + 9, s.y0 + 4, r[2] + 6]], 0.06);
          });
        },
        heard: heard
      });
      M.look('owls_wedge', {
        draw: function (pen, m, t, ctx) {
          var s = m.s, L = lids([s.period, s.shut, s.wake, s.ph], t), k = (s.id !== undefined ? s.id : m.id), a = L.stare ? 0.5 : L.wake * 0.26;
          var note = COURT.indexOf(s.colour);
          hoot(m, L, ctx, [s.mid[0] + Math.cos(s.way) * 30, s.y0 + 12, s.mid[1] + Math.sin(s.way) * 30], Math.max(0, note));
          if (a < 0.02) return;
          var bright = L.stare ? '#ffcf4a' : s.colour, y = s.y0 + 3;
          for (var r = 15.6; r < 32; r += 3.2) {
            for (var i = -2; i <= 2; i++) {
              var w = s.way + i / 5 * s.half * 2;
              pen.part(frame([s.mid[0] + Math.cos(w) * r, y + (r > 28 ? 1.4 : 0.1), s.mid[1] + Math.sin(w) * r], -w, 1), 'box', [0, 0, 0], [3.1, 0.06, r * s.half * 0.4], bright, { m: 'neon', a: a });
            }
          }
          // its edge, so that you can see where to stop
          for (i = -1; i <= 1; i += 2) {
            w = s.way + i * s.half;
            pen.part(frame([s.mid[0] + Math.cos(w) * 23, y + 0.9, s.mid[1] + Math.sin(w) * 23], -w, 1), 'box', [0, 0, 0], [17, 1.8, 0.3], bright, { m: 'neon', a: 0.4 + a * 0.6 });
          }
          if (L.stare) {
            var e = s.eyes[0], far = Math.hypot(e[0] - s.mid[0], e[2] - s.mid[1]), spots = [];
            [[18, -0.28], [18, 0.28], [27, -0.2], [27, 0.2]].forEach(function (q) { spots.push([s.mid[0] + Math.cos(s.way + q[1]) * q[0], y, s.mid[1] + Math.sin(s.way + q[1]) * q[0]]); });
            var f = frame([e[0], e[1] + 1.6, e[2]], Math.atan2(s.mid[0] - e[0], s.mid[1] - e[2]), 1);
            beams(pen, f, [[-1.9, 0, 3.4], [1.9, 0, 3.4]], spots, 0.07);
          }
        },
        heard: heard
      });
      M.look('owls_lamp', {
        draw: function (pen, m, t) {
          var s = m.s, q = def.owls_lamp.spot(m, t), y = s.y0 + 2, e = s.eyes[0], w = s.r * 2;
          var f = frame([q[0], y, q[2]], 0, 1);
          pen.part(f, 'cyl', [0, 0.14, 0], [w, 0.08, w], '#ffe08a', { m: 'neon', a: 0.42 });
          pen.part(f, 'cyl', [0, 0.2, 0], [w * 0.66, 0.08, w * 0.66], '#fff6cc', { m: 'neon', a: 0.4 });
          pen.part(f, 'torus', [0, 0.24, 0], [w * 1.03, 0.5, w * 1.03], '#ffb52a', { m: 'neon', a: 0.9 });
          pen.rod([q[0], y + 0.1, q[2]], e, w * 0.96, '#ffe6a0', { m: 'neon', a: 0.09 }, 'cone');
        },
        heard: heard
      });

      /* A clockwork moth, going round: brass ribs, silk wings with eyes on
         them, a key in its back; its saddle is what you stand on. */
      M.look('owls_moth', function (pen, m, t, ctx) {
        for (var k = 0; k < m.bodies; k++) {
          var a = M.pose(m, k, t), b = M.pose(m, k, t + 0.12), s, i;
          if (!a || !b) continue;
          var still = Math.hypot(b[0] - a[0], b[2] - a[2]) < 0.05;
          var ang = Math.atan2(a[2] - (m.s.pts[0][2]), a[0] - (m.s.pts[0][0] - 7));     // round the lantern
          var yaw = -ang, f = frame([a[0], a[1], a[2]], yaw, 1), beat = Math.sin(t * (still ? 5 : 17) + k * 2);
          pen.part(f, 'box', [0, -0.35, 0], [2.3, 0.7, 5.7], '#e8c25a', METAL);
          for (i = 0; i < 4; i++) pen.part(f, 'box', [0, -0.75, -2.3 + i * 1.4], [2.0 - i * 0.1, 0.9, 1.0], i % 2 ? '#b4862a' : '#eec152', METAL);
          pen.part(f, 'box', [0, -0.5, 3.3], [1.5, 1.1, 1.2], '#8a5ac8');
          for (s = -1; s <= 1; s += 2) {
            // the inner wings make up the deck; the outer ones beat
            pen.part(f, 'box', [s * 2.05, -0.2, 0], [1.9, 0.36, 5.5], '#b48ae0', { st: 1 });
            pen.part(f, 'box', [s * 2.9, -0.34, 0], [0.3, 0.5, 5.7], '#eec152', METAL);
            var w = child(f, [s * 3.0, -0.3, 0.4], 0, 0, s * (0.16 + beat * 0.42));
            pen.part(w, 'box', [s * 2.1, 0, 0.5], [4.2, 0.16, 4.6], '#a070d8', { dec: 'owls_mothwing', dw: 1 });
            pen.part(child(w, [s * 0.4, 0, -2.3], 0, s * 0.3, s * beat * 0.12), 'box', [s * 1.4, 0, -0.8], [3.0, 0.14, 2.8], '#ffb45a', { dec: 'owls_mothwing', dw: 1 });
            pen.part(f, 'box', [s * 0.5, -0.1, 3.85], [0.6, 0.6, 0.3], '#fff2c0', N);
            for (i = 0; i < 3; i++) pen.part(child(f, [s * 0.4, 0.1, 3.7], 0.7, s * (0.3 + i * 0.1), 0), 'box', [0, 0.5 + i * 0.55, 0], [0.5 + i * 0.12, 0.5, 0.1], '#eec152');
          }
          var key = child(f, [0, -0.7, -3.0], 0, 0, t * 3);
          pen.part(key, 'box', [0, 0, -0.5], [0.3, 0.3, 1.2], GOLD_D, METAL);
          pen.part(key, 'box', [0.6, 0, -1.2], [0.9, 0.7, 0.24], GOLD, METAL);
          pen.part(key, 'box', [-0.6, 0, -1.2], [0.9, 0.7, 0.24], GOLD, METAL);
          if (still && !m.st['s' + k]) { m.st['s' + k] = 1; say(ctx, 'ss_owls_flutter', a, 0.5); }
          if (!still) m.st['s' + k] = 0;
        }
      });

      /* A falling feather, rocking on the way: a shaft, and vanes in slips
         that curl up at the ends. */
      M.look('owls_feather', function (pen, m, t) {
        var c = m.s.c, s = m.s;
        for (var k = 0; k < m.bodies; k++) {
          var a = M.pose(m, k, t), b = M.pose(m, k, t + 0.1), i, q;
          if (!a) continue;
          var way = b && Math.abs(b[1] - a[1]) < 6 ? (b[0] - a[0]) / 0.1 : 0, end = s.pts[s.pts.length - 1][1], low = clamp((a[1] - end) / 5, 0, 1), top = clamp((s.pts[0][1] - a[1]) / 5, 0, 1);
          var f = child(frame([a[0], a[1], a[2]], 0, 1), [0, 0, 0], (1 - low) * 1.4, 0, -way * 0.028 - (1 - low) * 0.8, 0.35 + 0.65 * Math.min(low + 0.3, 1) * top);
          pen.part(f, 'box', [-0.4, -0.06, 0], [12.6, 0.34, 0.46], '#fff8ea');
          pen.part(f, 'box', [-6.9, -0.1, 0], [2.0, 0.24, 0.24], '#f0e2c4');
          for (i = 0; i < 6; i++) {
            var x = -4.4 + i * 1.86, d = [2.1, 2.62, 2.72, 2.6, 2.2, 1.4][i], lift = Math.pow(Math.abs(i - 2.5) / 2.5, 2) * 0.42;
            for (q = -1; q <= 1; q += 2) {
              pen.part(child(f, [x, lift * 0.5, q * 0.2], q * -0.05, q * -0.12, (i - 2.5) * 0.05), 'box', [0, -0.12, q * d / 2], [1.92, 0.26, d], i % 2 ? c[1] : c[0], { st: 0, dec: 'owls_barb', dw: 1 });
            }
          }
          pen.part(f, 'box', [6.0, 0.36, 0], [1.4, 0.24, 1.5], c[1]);
        }
      });

      /* A web slung flat between saplings, drops on it, that gives and throws. */
      M.look('owls_web', {
        draw: function (pen, m, t) {
          var at = M.pose(m, 0, t), hit = m.st.hit === undefined ? 9 : t - m.st.hit, dip = hit < 1.2 ? Math.cos(hit * 14) * Math.exp(-hit * 3.4) * 1.8 : 0;
          var f = frame([at[0], at[1] - Math.max(0, dip) * 0.6, at[2]], 0, 1), k;
          pen.part(f, 'cyl', [0, -0.3, 0], [9.6, 0.3, 9.6], '#dff2fa', { m: 'glass', a: 0.4 });
          pen.part(f, 'box', [0, 0.02, 0], [10.4, 0.05, 10.4], '#ffffff', { a: -1, dec: 'owls_web', dw: 1 });
          pen.part(f, 'torus', [0, -0.2, 0], [9.8, 0.9, 9.8], '#f4fcff', { m: 'neon', a: 0.75 });
          (m.s.posts || []).forEach(function (p) {
            var a = Math.atan2(p[2] - at[2], p[0] - at[0]);
            for (var j = -1; j <= 1; j++) pen.rod([at[0] + Math.cos(a + j * 0.34) * 4.8, at[1] - 0.2, at[2] + Math.sin(a + j * 0.34) * 4.8], [p[0], p[1] + j * 0.5, p[2]], 0.16, '#f4fcff', { a: 0.85 }, 'box');
          });
          for (k = 0; k < 10; k++) {
            var b = k / 10 * TAU + 0.2, r = k % 2 ? 4.4 : 3.0;
            pen.part(f, 'sph', [Math.cos(b) * r, 0.16 + Math.abs(dip) * 0.4, Math.sin(b) * r], [0.36, 0.36, 0.36], '#dffcff', N);
          }
        },
        heard: function (m, e, msg, ctx) {
          if (e !== 'bounce') return;
          m.st.hit = R.clock();
          say(ctx, 'ss_owls_boing', M.where(ctx, msg), msg.me ? 0.9 : 0.5);
          return true;
        }
      });

      /* The moon, on the water. */
      M.look('owls_disc', function (pen, m, t) {
        var c = m.s.c;
        for (var k = 0; k < m.bodies; k++) {
          var a = M.pose(m, k, t), i;
          if (!a) continue;
          var f = frame([a[0], a[1], a[2]], 0, 1), r = 4.3;
          pen.part(f, 'cyl', [0, -0.3, 0], [r * 2, 0.6, r * 2], c[0], N);
          pen.part(f, 'cyl', [0, -0.27, 0], [r * 1.84, 0.6, r * 1.84], c[2], N);
          pen.part(f, 'cyl', [0, -0.62, 0], [r * 2.1, 0.2, r * 2.1], c[1]);
          [[1.6, 1.2, 1.9], [-1.5, 0.7, 2.6], [0.2, -1.9, 1.5], [-0.4, 2.6, 1.1], [2.6, -1.0, 0.8]].forEach(function (q) { pen.part(f, 'cyl', [q[0], 0.03, q[1]], [q[2], 0.05, q[2]], c[1], N); pen.part(f, 'cyl', [q[0] + 0.1, 0.05, q[1] + 0.1], [q[2] * 0.7, 0.05, q[2] * 0.7], c[0], N); });
          for (i = 0; i < 2; i++) { var u = mod(t * 0.6 + i / 2 + k * 0.3, 1); pen.part(f, 'torus', [0, -0.72, 0], [r * (2.1 + u * 0.9), 0.2, r * (2.1 + u * 0.9)], '#dff6ff', { m: 'neon', a: 0.5 * (1 - u) }); }
          pen.part(f, 'cyl', [0, -4.4, 0], [r * 1.7, 7, r * 1.7], '#cfeefa', { m: 'neon', a: 0.12 });
        }
      });

      /* A bough on its hinge, its end in leaf. */
      M.look('owls_bough', function (pen, m, t, ctx) {
        var a = M.pose(m, 0, t), b = M.pose(m, 0, t + 0.08), c = m.s.c, q = m.s.pivot, k;
        var way = Math.atan2(a[0] - q[0], a[2] - q[2]), len = Math.hypot(a[0] - q[0], a[2] - q[2]), go = Math.hypot(b[0] - a[0], b[2] - a[2]) > 0.06;
        var f = frame([a[0], a[1], a[2]], 0, 1), g = frame([q[0], lerp(q[1], a[1], 0.5), q[2]], way, 1);
        pen.part(g, 'box', [0, -1.9, len * 0.42], [3.0, 2.6, len * 0.9], '#5c4a50', { dec: 'owls_limb', dw: 1 });
        pen.part(g, 'box', [0, -1.8, len * 0.82], [4.4, 1.9, len * 0.42], '#7a646a', { dec: 'owls_limb', dw: 1 });
        for (k = 0; k < 3; k++) pen.part(f, 'box', [0, -0.45, (k - 1) * 2.3], [6.9, 0.9, 2.24], ['#9a7e70', '#a88a7a', '#8a6e62'][k], { st: 1 });
        for (k = 0; k < 10; k++) {
          var e = k / 10 * TAU, sway = Math.sin(t * 3 + k * 1.3) * 0.16;
          pen.part(child(f, [Math.sin(e) * 4.2, -1.0 + (k % 3) * 0.22, Math.cos(e) * 4.2], sway, e, 0.2), 'box', [0, -0.2, 0.7], [2.5, 0.8, 2.3], c[1 + k % 3], { dec: 'owls_leaves', dw: 1 });
        }
        pen.part(f, 'box', [2.9, 1.3, -2.9], [0.24, 2.6, 0.24], '#5c4a50');
        pen.part(f, 'box', [2.9, 2.9, -2.9], [0.8, 0.9, 0.8], LAMP, N);
        if (go && !m.st.go) say(ctx, 'ss_owls_creak', a, 0.6);
        m.st.go = go;
      });

      /* The pan of the scales. */
      M.look('owls_pan', function (pen, m, t) {
        var a = M.pose(m, 0, t), f = frame([a[0], a[1], a[2]], 0, 1), k;
        pen.part(f, 'box', [0, -0.34, 0], [7.6, 0.68, 7.6], GOLD, METAL);
        pen.part(f, 'box', [0, 0.02, 0], [6.6, 0.1, 6.6], SCARLET, { st: 1 });
        pen.part(f, 'cyl', [0, -1.1, 0], [7.4, 0.9, 7.4], GOLD_D, METAL);
        pen.part(f, 'cyl', [0, -1.8, 0], [4.6, 0.7, 4.6], GOLD, METAL);
        for (k = 0; k < 4; k++) pen.part(f, 'box', [k < 2 ? (k ? 3.7 : -3.7) : 0, 0.12, k < 2 ? 0 : (k > 2 ? 3.7 : -3.7)], [k < 2 ? 0.3 : 7.6, 0.4, k < 2 ? 7.6 : 0.3], '#fff0c0', METAL);
      });
    }
  }

  // =============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    // each owl its own note, low and round, two calls to a waking
    [196.0, 220.0, 261.6, 293.7, 329.6, 392.0, 440.0].forEach(function (f, i) {
      GA.register('ss_owls_hoot' + i, function (vol) {
        [[0, 0.16, 0.7], [240, 0.42, 1]].forEach(function (n) {
          this.later(n[0], function () {
            this.tone({ type: 'sine', freq: f * 1.06, freqEnd: f, dur: n[1], gain: 0.13 * vol * n[2] });
            this.tone({ type: 'triangle', freq: f * 2.02, freqEnd: f * 2, dur: n[1] * 0.7, gain: 0.02 * vol * n[2] });
          });
        }, this);
      });
    });
    GA.register('ss_owls_stare', function (vol) {
      this.tone({ type: 'sine', freq: 1240, freqEnd: 1180, dur: 0.5, gain: 0.03 * vol });
      this.tone({ type: 'sine', freq: 1318, freqEnd: 1250, dur: 0.5, gain: 0.03 * vol });
    });
    GA.register('ss_owls_puff', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1200, freqEnd: 260, dur: 0.7, gain: 0.32 * vol });
      this.tone({ type: 'sine', freq: 330, freqEnd: 150, dur: 0.5, gain: 0.12 * vol });
    });
    GA.register('ss_owls_gavel', function (vol) {
      this.tone({ type: 'triangle', freq: 210, freqEnd: 90, dur: 0.16, gain: 0.34 * vol });
      this.noise({ filter: 'bandpass', freq: 1500, freqEnd: 500, dur: 0.08, gain: 0.32 * vol });
    });
    GA.register('ss_owls_flutter', function (vol) {
      for (var i = 0; i < 7; i++) this.later(i * 46, function () { this.noise({ filter: 'bandpass', freq: 700, dur: 0.035, gain: 0.1 * vol }); });
      this.later(60, function () { this.tone({ type: 'square', freq: 1700, dur: 0.02, gain: 0.02 * vol }); });
    });
    GA.register('ss_owls_creak', function (vol) {
      for (var i = 0; i < 5; i++) this.later(i * 80 + Math.random() * 30, function () { this.tone({ type: 'sawtooth', freq: 130 + Math.random() * 60, freqEnd: 90, dur: 0.07, gain: 0.05 * vol }); });
    });
    GA.register('ss_owls_boing', function (vol) {
      this.tone({ type: 'sine', freq: 190, freqEnd: 760, dur: 0.3, gain: 0.2 * vol });
      [880, 1175, 1568].forEach(function (f, i) { this.later(60 + i * 50, function () { this.tone({ type: 'sine', freq: f, dur: 0.3, gain: 0.035 * vol }); }); }, this);
    });
    GA.register('ss_owls_splash', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1600, freqEnd: 260, dur: 0.6, gain: 0.36 * vol });
      for (var i = 0; i < 5; i++) this.later(220 + i * 70, function () { this.tone({ type: 'sine', freq: 500 + Math.random() * 500, freqEnd: 1100, dur: 0.06, gain: 0.05 * vol }); });
    });
    GA.register('ss_owls_acquitted', function (vol) {
      [523, 659, 784, 1047].forEach(function (f, i) { this.later(i * 110, function () { this.tone({ type: 'triangle', freq: f, dur: 0.32, gain: 0.11 * vol }); }); }, this);
    });
    GA.register('ss_owls_fanfare', function (vol) {
      [[0, 392, 0.12], [130, 523, 0.12], [260, 659, 0.12], [390, 784, 0.5], [700, 659, 0.14], [850, 784, 0.6]].forEach(function (n) {
        this.later(n[0], function () { this.tone({ type: 'square', freq: n[1], dur: n[2], gain: 0.055 * vol }); this.tone({ type: 'sawtooth', freq: n[1] * 2, dur: n[2], gain: 0.014 * vol }); });
      }, this);
    });
    GA.register('ss_owls_grumble', function (vol) {
      this.tone({ type: 'sine', freq: 170, freqEnd: 120, dur: 0.5, gain: 0.14 * vol });
      this.later(420, function () { this.tone({ type: 'sine', freq: 150, freqEnd: 105, dur: 0.6, gain: 0.12 * vol }); });
    });
    GA.register('ss_owls_coo', function (vol) {
      [0, 300].forEach(function (ms) { this.later(ms, function () { this.tone({ type: 'sine', freq: 420, freqEnd: 350, dur: 0.24, gain: 0.1 * vol }); }); }, this);
      this.later(760, function () { this.tone({ type: 'sine', freq: 300, freqEnd: 240, dur: 0.5, gain: 0.13 * vol }); });
    });
    GA.register('ss_owls_croak', function (vol) {
      [0, 460].forEach(function (ms) { this.later(ms, function () { this.tone({ type: 'sawtooth', freq: 105, freqEnd: 80, dur: 0.22, gain: 0.05 * vol }); this.noise({ filter: 'bandpass', freq: 420, dur: 0.2, gain: 0.05 * vol }); }); }, this);
    });
    GA.register('ss_owls_knock', function (vol) {
      [0, 160].forEach(function (ms) { this.later(ms, function () { this.tone({ type: 'triangle', freq: 260, freqEnd: 170, dur: 0.07, gain: 0.24 * vol }); }); }, this);
      this.later(1200, function () { this.tone({ type: 'sine', freq: 392, freqEnd: 330, dur: 0.4, gain: 0.1 * vol }); });
      this.later(2800, function () { this.tone({ type: 'sine', freq: 392, freqEnd: 440, dur: 0.18, gain: 0.1 * vol }); });
      this.later(3050, function () { this.tone({ type: 'sine', freq: 392, freqEnd: 330, dur: 0.4, gain: 0.1 * vol }); });
    });
    GA.register('ss_owls_clock', function (vol) {
      [0, 700, 1400].forEach(function (ms) { this.later(ms, function () { [523, 1046, 1318].forEach(function (f, k) { this.tone({ type: 'sine', freq: f, dur: 1.4 - k * 0.3, gain: (0.1 - k * 0.03) * vol }); }, this); }); }, this);
    });
    // the full moon: a chord coming up out of the dark, and the whole wood answering
    GA.register('ss_twist_full_moon', function (vol) {
      [196, 293.7, 392, 587.3].forEach(function (f, i) { this.later(i * 140, function () { this.tone({ type: 'triangle', freq: f, dur: 1.6 - i * 0.2, gain: 0.07 * vol }); }); }, this);
      [330, 262, 220, 294].forEach(function (f, i) { this.later(620 + i * 190, function () { this.tone({ type: 'sine', freq: f * 1.05, freqEnd: f, dur: 0.36, gain: 0.1 * vol }); }); }, this);
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    Intro.register('ss_owls', {
      name: 'Parliament of Owls',
      tagline: 'Run while their eyes are shut. When they open, do not move a feather.',
      accent: '#ffb52a',
      cues: [[0.6, 'ss_owls_hoot2', 0.8], [2.0, 'ss_owls_hoot4', 0.8], [3.2, 'ss_owls_gavel', 0.8]],
      tagY: 640, tagAt: 3.0,
      setup: function () { return {}; },
      draw: function (ctx, t) {
        ctx.fillStyle = '#071a33'; ctx.fillRect(0, 0, K.VW, K.VH);
        [600, 1000].forEach(function (x) {
          var open = K.seg(t, 0.8, 1.2) * (t % 3 < 0.15 ? 0.1 : 1);
          ctx.fillStyle = '#ffb52a'; ctx.beginPath(); ctx.ellipse(x, 380, 120, 120 * open, 0, 0, TAU); ctx.fill();
          ctx.fillStyle = '#0a070c'; ctx.beginPath(); ctx.ellipse(x, 380, 52, 60 * open, 0, 0, TAU); ctx.fill();
        });
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('ss_owls', {
      sky: { top: '#10305a', horizon: '#2f93a0', sun: [-0.36, 0.62, -0.7], clouds: 0.3, tint: '#b8e4f0' },
      camera: [[30, 18, 44], [0, 12, 0], 50],
      build: function (parts, k) {
        k.box([0, -2, 0], [60, 4, 40], '#3aa06c', { st: 1 });
        k.box([0, 8, -4], [16, 16, 12], '#a06a3c');
        k.box([0, 20, -3], [14, 9, 11], '#a06a3c');
        [-3.6, 3.6].forEach(function (x) {
          k.box([x, 20.4, 2.7], [6, 6.4, 0.6], '#f0d8ac');
          k.box([x, 20.4, 3.1], [3.6, 3.6, 0.4], '#ffb52a', { m: 'neon' });
          k.box([x, 20.4, 3.4], [1.5, 1.5, 0.2], '#0a070c');
        });
        k.player(12, 12, 2.4, { y: 0, anim: 'idle', time: 0.3 });
      }
    });
  }
})(window);
