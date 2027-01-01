/* Lake Harrow Ice Derby -- Last Light's frozen lake: its painted surfaces,
   its sounds, its moving scenery, what the infected wear there, its arrival
   scene and its world-page picture (app/game/maps/lastlight/icederby.py
   builds the place and names the rigs). */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  // ============================================================= painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    var seeded = function (seed) {
      var s = seed;
      return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
    };
    var words = function (c, s, x, y, font, col, align) {
      c.font = font; c.fillStyle = col; c.textAlign = align || 'center'; c.textBaseline = 'middle';
      c.fillText(s, x, y);
    };

    // pools of light on the snow, one to a colour
    [['warm', '255,196,96', 0.62], ['cyan', '74,242,255', 0.5], ['green', '90,255,160', 0.5],
     ['pink', '255,90,184', 0.52], ['red', '255,84,58', 0.55], ['violet', '160,96,255', 0.5]].forEach(function (g) {
      paint('icederby_glow_' + g[0], function (c) {
        var gr = c.createRadialGradient(64, 64, 2, 64, 64, 63);
        gr.addColorStop(0, 'rgba(' + g[1] + ',' + g[2] + ')');
        gr.addColorStop(0.35, 'rgba(' + g[1] + ',' + (g[2] * 0.55).toFixed(3) + ')');
        gr.addColorStop(0.7, 'rgba(' + g[1] + ',' + (g[2] * 0.16).toFixed(3) + ')');
        gr.addColorStop(1, 'rgba(' + g[1] + ',0)');
        c.fillStyle = gr; c.fillRect(0, 0, 128, 128);
      });
    });

    // cracks in the ice: a spray of white forks from one knock
    [11, 23].forEach(function (seed, k) {
      paint('icederby_crack' + (k + 1), function (c) {
        var r = seeded(seed * 977);
        c.lineCap = 'round';
        for (var i = 0; i < 7; i++) {
          var a = i / 7 * TAU + r() * 0.6, x = 64, y = 64, w = 2.6;
          for (var s = 0; s < 7; s++) {
            var nx = x + Math.cos(a) * (6 + r() * 5), ny = y + Math.sin(a) * (6 + r() * 5);
            c.strokeStyle = 'rgba(236,252,255,' + (0.85 - s * 0.1).toFixed(2) + ')';
            c.lineWidth = w;
            c.beginPath(); c.moveTo(x, y); c.lineTo(nx, ny); c.stroke();
            if (s % 2) {
              var b = a + (r() > 0.5 ? 0.7 : -0.7);
              c.lineWidth = w * 0.5;
              c.beginPath(); c.moveTo(nx, ny); c.lineTo(nx + Math.cos(b) * 12, ny + Math.sin(b) * 12); c.stroke();
            }
            x = nx; y = ny; w *= 0.8; a += (r() - 0.5) * 0.9;
          }
        }
      });
    });

    // encaustic tiles: cream and sea green, a star in every other one
    paint('icederby_tiles', function (c) {
      c.fillStyle = '#e8e4cc'; c.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 4; i++) {
        for (var j = 0; j < 4; j++) {
          var x = i * 32, y = j * 32;
          if ((i + j) % 2) {
            c.fillStyle = '#1c6e68'; c.fillRect(x, y, 32, 32);
            c.fillStyle = '#e2a83a';
            c.beginPath(); c.moveTo(x + 16, y + 5); c.lineTo(x + 20, y + 12); c.lineTo(x + 27, y + 16);
            c.lineTo(x + 20, y + 20); c.lineTo(x + 16, y + 27); c.lineTo(x + 12, y + 20); c.lineTo(x + 5, y + 16);
            c.lineTo(x + 12, y + 12); c.closePath(); c.fill();
          } else {
            c.strokeStyle = '#a8323a'; c.lineWidth = 2; c.strokeRect(x + 7, y + 7, 18, 18);
            c.fillStyle = '#1c6e68'; c.fillRect(x + 13, y + 13, 6, 6);
          }
        }
      }
      c.strokeStyle = 'rgba(20,40,40,0.35)'; c.lineWidth = 1;
      for (var g = 0; g <= 128; g += 32) {
        c.beginPath(); c.moveTo(g, 0); c.lineTo(g, 128); c.moveTo(0, g); c.lineTo(128, g); c.stroke();
      }
    });
    // ---- cloths and claddings: ink over the part's own colour
    paint('icederby_boards', function (c) {
      var r = seeded(311);
      for (var i = 0; i < 8; i++) {
        var x = i * 16;
        c.fillStyle = r() > 0.5 ? 'rgba(255,255,255,' + (r() * 0.08).toFixed(3) + ')' : 'rgba(0,0,0,' + (r() * 0.12).toFixed(3) + ')';
        c.fillRect(x, 0, 16, 128);
        c.fillStyle = 'rgba(0,0,0,0.42)'; c.fillRect(x, 0, 2, 128);
        c.fillStyle = 'rgba(255,255,255,0.16)'; c.fillRect(x + 2, 0, 1, 128);
        c.fillStyle = 'rgba(0,0,0,0.35)';
        c.fillRect(x + 8, 6, 2, 2); c.fillRect(x + 8, 120, 2, 2);
        if (r() > 0.45) {
          var y = 20 + r() * 80;
          c.beginPath(); c.ellipse(x + 9, y, 2.4, 4, 0, 0, TAU); c.fill();
        }
      }
    });
    paint('icederby_logs', function (c) {
      for (var i = 0; i < 6; i++) {
        var y = i * 128 / 6, h = 128 / 6;
        var g = c.createLinearGradient(0, y, 0, y + h);
        g.addColorStop(0, 'rgba(255,240,210,0.30)'); g.addColorStop(0.35, 'rgba(255,240,210,0.04)');
        g.addColorStop(0.82, 'rgba(0,0,0,0.26)'); g.addColorStop(1, 'rgba(0,0,0,0.5)');
        c.fillStyle = g; c.fillRect(0, y, 128, h);
      }
    });
    paint('icederby_tin', function (c) {
      for (var i = 0; i < 16; i++) {
        var g = c.createLinearGradient(i * 8, 0, i * 8 + 8, 0);
        g.addColorStop(0, 'rgba(0,0,0,0.34)'); g.addColorStop(0.5, 'rgba(255,255,255,0.22)'); g.addColorStop(1, 'rgba(0,0,0,0.30)');
        c.fillStyle = g; c.fillRect(i * 8, 0, 8, 128);
      }
      c.fillStyle = 'rgba(120,60,20,0.28)';
      [[14, 90, 16, 38], [70, 60, 9, 68], [100, 100, 20, 28]].forEach(function (q) { c.fillRect(q[0], q[1], q[2], q[3]); });
    });
    // a serving hatch: shelves, bottles and an urn, lit from inside
    paint('icederby_hatch', function (c) {
      var g = c.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, '#fff0b0'); g.addColorStop(1, '#ffb450');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      c.fillStyle = '#8a4a20'; c.fillRect(0, 40, 128, 5); c.fillRect(0, 76, 128, 5);
      var cols = ['#c83a2a', '#2a7ac8', '#2a9a5a', '#e8e0d0', '#7a3a8a', '#d8902a'], r = seeded(77);
      for (var row = 0; row < 2; row++) {
        for (var x = 6; x < 118;) {
          var w = 7 + r() * 9, h = 14 + r() * 16;
          c.fillStyle = cols[Math.floor(r() * cols.length)];
          c.fillRect(x, 40 + row * 36 - h, w, h);
          c.fillStyle = 'rgba(255,255,255,0.35)'; c.fillRect(x + 1, 42 + row * 36 - h, 2, h - 6);
          x += w + 3 + r() * 8;
        }
      }
      c.fillStyle = '#b8c0c8'; c.fillRect(20, 84, 26, 40);
      c.fillStyle = '#7a828a'; c.fillRect(17, 82, 32, 5); c.fillRect(30, 108, 6, 8);
      c.fillStyle = '#5a3018'; c.fillRect(66, 100, 46, 26);
      c.fillStyle = '#e8d0a0'; c.fillRect(70, 94, 16, 10); c.fillRect(90, 92, 16, 12);
      c.strokeStyle = 'rgba(60,24,8,0.8)'; c.lineWidth = 6; c.strokeRect(3, 3, 122, 122);
    });
    // the derby's banner: a leaping fish over the word
    paint('icederby_banner', function (c) {
      c.fillStyle = 'rgba(255,255,255,0.95)';
      c.fillRect(8, 6, 112, 3); c.fillRect(8, 119, 112, 3);
      c.save(); c.translate(64, 50); c.rotate(-0.5);
      c.beginPath(); c.ellipse(0, 0, 38, 16, 0, 0, TAU); c.fill();
      c.beginPath(); c.moveTo(30, 0); c.lineTo(54, -18); c.lineTo(50, 0); c.lineTo(54, 18); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(-6, -14); c.lineTo(8, -28); c.lineTo(14, -12); c.closePath(); c.fill();
      c.fillStyle = '#10203a'; c.beginPath(); c.arc(-24, -4, 3.4, 0, TAU); c.fill();
      c.restore();
      words(c, 'DERBY', 64, 102, 'bold 27px Verdana, sans-serif', '#ffffff');
    });
    paint('icederby_faceoff', function (c) {
      c.strokeStyle = '#d8302c'; c.lineWidth = 6;
      c.beginPath(); c.arc(64, 64, 56, 0, TAU); c.stroke();
      c.fillStyle = '#d8302c'; c.beginPath(); c.arc(64, 64, 9, 0, TAU); c.fill();
      c.lineWidth = 3;
      [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (q) {
        c.beginPath(); c.moveTo(64 + q[0] * 14, 64 + q[1] * 26); c.lineTo(64 + q[0] * 14, 64 + q[1] * 12);
        c.lineTo(64 + q[0] * 32, 64 + q[1] * 12); c.stroke();
      });
    });
    // buffalo plaid, over the cloth's own colour
    paint('icederby_plaid', function (c) {
      c.fillStyle = 'rgba(0,0,0,0.42)';
      for (var i = 0; i < 4; i++) { c.fillRect(i * 32, 0, 16, 128); c.fillRect(0, i * 32, 128, 16); }
      c.fillStyle = 'rgba(255,255,255,0.10)';
      for (i = 0; i < 4; i++) { c.fillRect(i * 32 + 23, 0, 2, 128); c.fillRect(0, i * 32 + 23, 128, 2); }
    });
    // the hall's rug: a pike chasing its tail in a border of hooks
    paint('icederby_rug', function (c) {
      c.fillStyle = '#7a2430'; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = '#e8c070'; c.lineWidth = 5; c.strokeRect(8, 8, 112, 112);
      c.strokeStyle = '#1c6e68'; c.lineWidth = 8; c.strokeRect(17, 17, 94, 94);
      c.strokeStyle = '#e8dcc0'; c.lineWidth = 15; c.beginPath(); c.arc(64, 64, 27, 0.5, 5.7); c.stroke();
      c.fillStyle = '#e8dcc0';
      c.beginPath(); c.moveTo(92, 72); c.lineTo(106, 96); c.lineTo(78, 86); c.closePath(); c.fill();
      c.beginPath(); c.arc(87, 47, 10, 0, TAU); c.fill();
      c.fillStyle = '#7a2430'; c.beginPath(); c.arc(89, 45, 2.6, 0, TAU); c.fill();
      c.strokeStyle = '#1c6e68'; c.lineWidth = 2;
      for (var i = 0; i < 9; i++) { var a = 0.9 + i * 0.5; c.beginPath(); c.moveTo(64 + Math.cos(a) * 20, 64 + Math.sin(a) * 20); c.lineTo(64 + Math.cos(a) * 34, 64 + Math.sin(a) * 34); c.stroke(); }
    });
    paint('icederby_checks', function (c) {
      for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) {
        c.fillStyle = (i + j) % 2 ? '#1a2036' : '#f4f6fa'; c.fillRect(i * 32, j * 32, 32, 32);
        c.fillStyle = 'rgba(255,255,255,0.08)'; c.fillRect(i * 32 + 2, j * 32 + 2, 28, 3);
      }
    });
    // the sawn ends of a log pile
    paint('icederby_logends', function (c) {
      c.fillStyle = '#3a2214'; c.fillRect(0, 0, 128, 128);
      for (var j = 0; j < 4; j++) for (var i = 0; i < 5; i++) {
        var x = 14 + i * 27 + (j % 2) * 13 - 6, y = 17 + j * 32, r = 13 + ((i * 3 + j) % 3) * 1.4;
        c.fillStyle = '#7a4a28'; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill();
        c.fillStyle = ['#e0b078', '#d29c62', '#e8bc88'][(i + j) % 3]; c.beginPath(); c.arc(x, y, r - 2.4, 0, TAU); c.fill();
        c.strokeStyle = 'rgba(120,70,30,0.55)'; c.lineWidth = 1.4;
        c.beginPath(); c.arc(x, y, r * 0.55, 0, TAU); c.stroke(); c.beginPath(); c.arc(x, y, r * 0.25, 0, TAU); c.stroke();
      }
    });
    // courses of cut ice (or painted plywood): a running bond, frost in it
    paint('icederby_blocks', function (c) {
      var r = seeded(909);
      for (var j = 0; j < 6; j++) {
        var y = j * 128 / 6;
        for (var i = -1; i < 4; i++) {
          var x = i * 42 + (j % 2) * 21;
          c.fillStyle = r() > 0.5 ? 'rgba(255,255,255,' + (r() * 0.16).toFixed(3) + ')' : 'rgba(10,30,90,' + (r() * 0.12).toFixed(3) + ')';
          c.fillRect(x, y, 42, 128 / 6);
          c.fillStyle = 'rgba(20,40,90,0.42)'; c.fillRect(x, y, 2, 128 / 6);
          c.fillStyle = 'rgba(255,255,255,0.3)'; c.fillRect(x + 2, y + 2, 39, 1.4);
        }
        c.fillStyle = 'rgba(20,40,90,0.42)'; c.fillRect(0, y, 128, 2);
      }
    });
    // a trout's freckles
    paint('icederby_spots', function (c) {
      var r = seeded(5150);
      c.strokeStyle = 'rgba(255,255,255,0.10)'; c.lineWidth = 1.2;
      for (var j = 0; j < 9; j++) for (var i = 0; i < 9; i++) { c.beginPath(); c.arc(i * 16 + (j % 2) * 8, j * 16, 8, 0.2, Math.PI - 0.2); c.stroke(); }
      for (i = 0; i < 22; i++) {
        var x = 8 + r() * 112, y = 8 + r() * 112, q = 2.2 + r() * 3.4;
        c.fillStyle = i % 4 ? 'rgba(16,34,30,0.72)' : 'rgba(255,110,90,0.9)';
        c.beginPath(); c.arc(x, y, q, 0, TAU); c.fill();
      }
    });
    // stained glass: a fish, a hook and a star in lead
    paint('icederby_stained', function (c) {
      var cols = ['#1fb8c8', '#2a6ae0', '#38d8a0', '#7a4ae0', '#1a90d0'], r = seeded(40);
      for (var i = 0; i < 8; i++) for (var j = 0; j < 8; j++) {
        c.fillStyle = cols[Math.floor(r() * 5)]; c.fillRect(i * 16, j * 16, 16, 16);
      }
      c.fillStyle = '#ffd24a'; c.beginPath(); c.arc(64, 26, 15, 0, TAU); c.fill();
      c.fillStyle = '#ff7a4a'; c.beginPath(); c.ellipse(58, 72, 36, 17, 0, 0, TAU); c.fill();
      c.beginPath(); c.moveTo(88, 72); c.lineTo(114, 54); c.lineTo(114, 90); c.closePath(); c.fill();
      c.fillStyle = '#ffd24a'; c.fillRect(40, 64, 30, 6); c.fillRect(46, 76, 26, 5);
      c.fillStyle = '#fff'; c.beginPath(); c.arc(36, 68, 5, 0, TAU); c.fill();
      c.fillStyle = '#10182c'; c.beginPath(); c.arc(35, 68, 2.4, 0, TAU); c.fill();
      c.strokeStyle = '#141c34'; c.lineWidth = 2.6;
      for (i = 0; i <= 4; i++) { c.beginPath(); c.moveTo(i * 32, 0); c.lineTo(i * 32, 128); c.moveTo(0, i * 32); c.lineTo(128, i * 32); c.stroke(); }
      c.beginPath(); c.ellipse(58, 72, 36, 17, 0, 0, TAU); c.stroke();
      c.beginPath(); c.arc(64, 26, 15, 0, TAU); c.stroke();
      c.lineWidth = 5; c.strokeRect(2, 2, 124, 124);
    });
    paint('icederby_slots', function (c) {
      c.fillStyle = '#fff6d8'; c.fillRect(0, 0, 128, 128);
      c.fillStyle = '#7a1e3a'; c.fillRect(0, 0, 128, 26); c.fillRect(0, 96, 128, 32);
      words(c, 'FISH FISH FISH', 64, 14, 'bold 13px Verdana, sans-serif', '#ffe08a');
      for (var i = 0; i < 3; i++) {
        c.fillStyle = '#ffffff'; c.fillRect(8 + i * 39, 34, 34, 54);
        c.strokeStyle = '#3a2410'; c.lineWidth = 3; c.strokeRect(8 + i * 39, 34, 34, 54);
        c.fillStyle = ['#e8622a', '#e8622a', '#3a7ac8'][i];
        c.beginPath(); c.ellipse(24 + i * 39, 61, 11, 6, 0, 0, TAU); c.fill();
        c.beginPath(); c.moveTo(32 + i * 39, 61); c.lineTo(40 + i * 39, 54); c.lineTo(40 + i * 39, 68); c.closePath(); c.fill();
      }
      words(c, 'LOOSE', 64, 112, 'bold 20px Verdana, sans-serif', '#ffe08a');
    });
    paint('icederby_felt', function (c) {
      c.fillStyle = '#14703e'; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = '#f4e8b0'; c.lineWidth = 2;
      for (var i = 0; i < 4; i++) for (var j = 0; j < 7; j++) {
        c.fillStyle = (i + j) % 2 ? '#c8242a' : '#181818'; c.fillRect(20 + i * 22, 8 + j * 12, 20, 10);
        c.strokeRect(20 + i * 22, 8 + j * 12, 20, 10);
      }
      c.strokeRect(6, 4, 116, 120); words(c, 'NO BAIT ON TABLE', 64, 110, 'bold 11px Verdana, sans-serif', '#f4e8b0');
    });
    // sledge tracks, footprints, the wear of a street
    paint('icederby_tracks', function (c) {
      var r = seeded(8);
      c.fillStyle = 'rgba(60,86,140,0.34)';
      [30, 44, 82, 96].forEach(function (y) { c.fillRect(0, y, 128, 5); });
      c.fillStyle = 'rgba(60,86,140,0.26)';
      for (var i = 0; i < 26; i++) { c.fillRect(i * 5, 30, 2, 19); c.fillRect(i * 5 + 2, 82, 2, 19); }
      c.fillStyle = 'rgba(70,96,150,0.5)';
      for (i = 0; i < 9; i++) { c.fillRect(4 + i * 14, 60 + (i % 2) * 8 + r() * 3, 6, 3.4); }
    });
    // the town map; you are here
    paint('icederby_map', function (c) {
      c.fillStyle = '#bfe4f6'; c.fillRect(0, 0, 128, 128);
      c.fillStyle = '#e8f4ff'; c.fillRect(0, 0, 128, 30);
      c.fillStyle = '#7a94c4'; c.fillRect(4, 62, 60, 6); c.fillRect(30, 34, 6, 60); c.fillRect(10, 46, 46, 4); c.fillRect(10, 78, 46, 4);
      c.fillStyle = '#fff'; c.fillRect(70, 52, 34, 26); c.strokeStyle = '#d8302c'; c.lineWidth = 2; c.strokeRect(70, 52, 34, 26);
      c.fillStyle = '#58b4e0'; c.fillRect(66, 98, 26, 24); c.fillRect(100, 98, 22, 24);
      c.fillStyle = '#8a5230'; c.fillRect(48, 12, 22, 12); c.fillStyle = '#c8382e'; c.fillRect(76, 28, 12, 10);
      var cols = ['#e8622a', '#4a2a7a', '#2fae66', '#ff6fae', '#ffce3a', '#2a6ae0'], r = seeded(61);
      for (var i = 0; i < 16; i++) { c.fillStyle = cols[i % 6]; c.fillRect(8 + (i % 8) * 6.6, (i < 8 ? 53 : 70) + r() * 2, 5, 5); }
      c.fillStyle = '#d8201a'; c.beginPath(); c.arc(22, 58, 4.4, 0, TAU); c.fill();
      words(c, 'YOU ARE HERE', 64, 112, 'bold 13px Verdana, sans-serif', '#7a1420'); words(c, '(SORRY)', 64, 123, 'bold 8px Verdana, sans-serif', '#7a1420');
    });
    var poster = function (name, bg, top, mid, low, col) {
      paint(name, function (c) {
        c.fillStyle = bg; c.fillRect(0, 0, 128, 128);
        c.strokeStyle = col; c.lineWidth = 4; c.strokeRect(6, 6, 116, 116);
        words(c, top, 64, 26, 'bold 22px Verdana, sans-serif', col);
        mid(c);
        words(c, low, 64, 108, 'bold 12px Verdana, sans-serif', col);
      });
    };
    poster('icederby_poster1', '#fff2c8', 'LOST', function (c) {
      c.fillStyle = '#5a3a22'; c.fillRect(48, 44, 22, 34); c.fillRect(48, 66, 40, 14); c.fillStyle = '#2a1a10'; c.fillRect(46, 80, 44, 6);
    }, 'ONE BOOT. ONE FOOT.', '#8a2418');
    poster('icederby_poster2', '#cfe8ff', 'DERBY', function (c) {
      c.fillStyle = '#e8622a'; c.beginPath(); c.ellipse(60, 64, 30, 14, 0, 0, TAU); c.fill();
      c.beginPath(); c.moveTo(84, 64); c.lineTo(104, 48); c.lineTo(104, 80); c.closePath(); c.fill();
      c.fillStyle = '#fff'; c.beginPath(); c.arc(44, 60, 4, 0, TAU); c.fill();
    }, 'BIGGEST FISH WINS', '#1c2c5c');
    poster('icederby_poster3', '#f4e4c0', 'WANTED', function (c) {
      c.fillStyle = '#6fae55'; c.fillRect(44, 42, 40, 42); c.fillStyle = '#141414'; c.fillRect(52, 54, 6, 6); c.fillRect(70, 54, 6, 6); c.fillRect(58, 68, 12, 10);
      c.fillStyle = '#c83a2a'; c.fillRect(40, 36, 48, 9);
    }, 'BIT A MARSHAL', '#5a2a10');
    paint('icederby_books', function (c) {
      var r = seeded(1889), cols = ['#a8322a', '#2a5a9a', '#2f7a54', '#c89a3a', '#6a3a7a', '#e8dcc0', '#1c2c44'];
      c.fillStyle = '#2a1a12'; c.fillRect(0, 0, 128, 128);
      for (var x = 2; x < 126;) {
        var w = 5 + r() * 8, h = 84 + r() * 38;
        c.fillStyle = cols[Math.floor(r() * 7)]; c.fillRect(x, 128 - h, w - 1, h);
        c.fillStyle = 'rgba(255,230,160,0.7)'; c.fillRect(x + 1, 128 - h + 16, w - 3, 3); c.fillRect(x + 1, 108, w - 3, 3);
        x += w;
      }
    });
    paint('icederby_gauge', function (c) {
      c.fillStyle = '#fff6dc'; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = '#3a2a1a'; c.lineWidth = 6; c.strokeRect(5, 5, 118, 118);
      for (var i = 0; i < 4; i++) { c.fillStyle = '#1c1c22'; c.fillRect(14 + i * 26, 36, 22, 34); words(c, '0031'.charAt(i), 25 + i * 26, 54, 'bold 26px Verdana, sans-serif', '#ffffff'); }
      words(c, 'FISH', 64, 94, 'bold 24px Verdana, sans-serif', '#c8242a');
    });
    paint('icederby_dial', function (c) {
      c.fillStyle = '#fbf0d4'; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = '#2a1c10'; c.lineWidth = 3; c.beginPath(); c.arc(64, 70, 50, Math.PI * 0.86, Math.PI * 2.14); c.stroke();
      for (var i = 0; i <= 10; i++) {
        var a = Math.PI * (0.86 + 1.28 * i / 10), r = i % 5 ? 42 : 36;
        c.lineWidth = i % 5 ? 2 : 4; c.beginPath(); c.moveTo(64 + Math.cos(a) * 50, 70 + Math.sin(a) * 50); c.lineTo(64 + Math.cos(a) * r, 70 + Math.sin(a) * r); c.stroke();
      }
      words(c, 'LIES', 26, 84, 'bold 12px Verdana, sans-serif', '#2a1c10'); words(c, 'FISH', 64, 34, 'bold 12px Verdana, sans-serif', '#2a1c10'); words(c, 'WHALE', 100, 84, 'bold 11px Verdana, sans-serif', '#c8242a');
      words(c, 'HARROW SCALES', 64, 112, 'bold 11px Verdana, sans-serif', '#c8242a');
    });
    paint('icederby_door', function (c) {
      c.fillStyle = '#8a4a2a'; c.fillRect(0, 0, 128, 128);
      c.fillStyle = '#6a3418'; c.fillRect(16, 12, 40, 44); c.fillRect(72, 12, 40, 44); c.fillRect(16, 68, 40, 48); c.fillRect(72, 68, 40, 48);
      c.fillStyle = 'rgba(255,220,170,0.25)'; c.fillRect(16, 12, 40, 3); c.fillRect(72, 12, 40, 3); c.fillRect(16, 68, 40, 3); c.fillRect(72, 68, 40, 3);
      c.fillStyle = '#ffd24a'; c.beginPath(); c.arc(116, 66, 5, 0, TAU); c.fill();
    });
    // a lit window somebody has shut the curtains of
    paint('icederby_window', function (c) {
      var g = c.createRadialGradient(64, 58, 6, 64, 64, 84);
      g.addColorStop(0, '#fff0b8'); g.addColorStop(1, '#ff9a38'); c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      c.fillStyle = 'rgba(200,50,40,0.72)';
      c.beginPath(); c.moveTo(0, 0); c.lineTo(46, 0); c.quadraticCurveTo(30, 60, 8, 128); c.lineTo(0, 128); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(128, 0); c.lineTo(82, 0); c.quadraticCurveTo(98, 60, 120, 128); c.lineTo(128, 128); c.closePath(); c.fill();
      c.fillStyle = '#f4f8ff'; c.fillRect(60, 0, 8, 128); c.fillRect(0, 60, 128, 8);
      c.lineWidth = 12; c.strokeStyle = '#f4f8ff'; c.strokeRect(4, 4, 120, 120);
      c.fillStyle = 'rgba(236,248,255,0.9)';
      [[10, 118, 20], [118, 118, 18], [66, 58, 9], [34, 122, 12]].forEach(function (q) { c.beginPath(); c.arc(q[0], q[1], q[2], 0, TAU); c.fill(); });
    });
    // a tent's zip door with somebody's shadow on it
    paint('icederby_tentdoor', function (c) {
      var g = c.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, '#ff9a38'); g.addColorStop(1, '#ffe09a'); c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      c.fillStyle = 'rgba(80,30,10,0.55)';
      c.fillRect(48, 62, 34, 40); c.fillRect(52, 40, 24, 22); c.fillRect(36, 70, 14, 8); c.fillRect(40, 100, 50, 18);
      c.strokeStyle = 'rgba(80,30,10,0.7)'; c.lineWidth = 2; c.beginPath(); c.moveTo(36, 72); c.lineTo(16, 34); c.stroke();
      c.strokeStyle = '#7a3a18'; c.lineWidth = 5; c.beginPath(); c.moveTo(10, 128); c.lineTo(10, 40); c.quadraticCurveTo(64, -18, 118, 40); c.lineTo(118, 128); c.stroke();
    });
    // ---- ice, lit from inside: courses of cut blocks, brighter at the foot
    paint('icederby_lit', function (c) {
      var g = c.createLinearGradient(0, 0, 0, 128), r = seeded(4242);
      g.addColorStop(0, 'rgba(8,16,70,0.42)'); g.addColorStop(0.55, 'rgba(255,255,255,0.02)'); g.addColorStop(1, 'rgba(235,252,255,0.5)');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      for (var j = 0; j < 6; j++) {
        var y = j * 128 / 6;
        for (var i = -1; i < 4; i++) {
          var x = i * 42 + (j % 2) * 21;
          c.fillStyle = r() > 0.5 ? 'rgba(255,255,255,' + (r() * 0.2).toFixed(3) + ')' : 'rgba(0,20,90,' + (r() * 0.2).toFixed(3) + ')';
          c.fillRect(x, y, 42, 128 / 6);
          c.fillStyle = 'rgba(6,26,84,0.55)'; c.fillRect(x, y, 2, 128 / 6);
          c.fillStyle = 'rgba(255,255,255,0.42)'; c.fillRect(x + 3, y + 2, 37, 1.4);
          if (r() > 0.6) { c.fillStyle = 'rgba(255,255,255,0.5)'; c.fillRect(x + 6 + r() * 26, y + 5 + r() * 9, 3, 2); }
        }
        c.fillStyle = 'rgba(6,26,84,0.55)'; c.fillRect(0, y, 128, 2);
      }
    });
    // one carved piece of it: a frosted edge, veins, a glow in the middle
    paint('icederby_ice', function (c) {
      var g = c.createRadialGradient(64, 70, 8, 64, 64, 92), r = seeded(733);
      g.addColorStop(0, 'rgba(240,254,255,0.34)'); g.addColorStop(0.6, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(4,20,90,0.4)');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      c.strokeStyle = 'rgba(255,255,255,0.75)'; c.lineWidth = 5; c.strokeRect(1.5, 1.5, 125, 125);
      c.lineWidth = 1.6; c.strokeStyle = 'rgba(255,255,255,0.4)';
      for (var i = 0; i < 6; i++) {
        var x = r() * 128, y = r() * 128;
        c.beginPath(); c.moveTo(x, y);
        for (var k = 0; k < 3; k++) { x += (r() - 0.4) * 44; y += (r() - 0.3) * 40; c.lineTo(x, y); }
        c.stroke();
      }
      c.fillStyle = 'rgba(255,255,255,0.6)';
      for (i = 0; i < 12; i++) c.fillRect(8 + r() * 110, 8 + r() * 110, 2.2, 2.2);
    });
    [['icederby_stripes', 0], ['icederby_stripes2', 1]].forEach(function (q) {
      paint(q[0], function (c) {
        c.fillStyle = '#fff0d2'; c.fillRect(0, 0, 128, 128);
        c.fillStyle = '#e0322c';
        for (var i = 0; i < 5; i++) { if (q[1]) c.fillRect(0, i * 25.6, 128, 12.8); else c.fillRect(i * 25.6, 0, 12.8, 128); }
      });
    });
    // yesterday's paper, round the chips
    paint('icederby_news', function (c) {
      c.fillStyle = '#f4ecd8'; c.fillRect(0, 0, 128, 128);
      words(c, 'HARROW HERALD', 64, 16, 'bold 13px Verdana, sans-serif', '#2a2418');
      c.fillStyle = 'rgba(42,36,24,0.55)';
      for (var j = 0; j < 15; j++) for (var i = 0; i < 3; i++) if (!(i === 1 && j < 7)) c.fillRect(6 + i * 41, 30 + j * 6.4, 34 - (j % 4) * 4, 2.4);
      c.fillStyle = '#6a6250'; c.fillRect(47, 30, 34, 40); c.fillStyle = '#d8cfb8'; c.fillRect(54, 40, 20, 12); c.fillRect(58, 54, 12, 14);
    });
    paint('icederby_finish', function (c) {
      for (var i = 0; i < 16; i++) for (var j = 0; j < 4; j++) { c.fillStyle = (i + j) % 2 ? '#14161e' : '#ffffff'; c.fillRect(i * 8, j < 2 ? j * 14 : 72 + j * 14, 8, 14); }
      c.fillStyle = '#ffffff'; c.fillRect(0, 28, 128, 72);
      words(c, 'HARROW 100', 64, 65, 'bold 20px Verdana, sans-serif', '#d8242a');
    });
    // where one pair of skates has been round and round
    paint('icederby_skates', function (c) {
      var r = seeded(66);
      c.lineCap = 'round';
      for (var i = 0; i < 26; i++) {
        c.strokeStyle = 'rgba(235,250,255,' + (0.16 + r() * 0.36).toFixed(2) + ')'; c.lineWidth = 0.7 + r() * 1.2;
        c.beginPath();
        var e = 0.8 + r() * 0.34, o = (r() - 0.5) * 10;
        for (var a = 0; a <= 40; a++) {
          var u = a / 40 * TAU, x = 64 + Math.sin(u) * 52 * e + o, y = 64 + Math.sin(u * 2) * 40 * e + o * 0.5;
          if (a) c.lineTo(x, y); else c.moveTo(x, y);
        }
        c.stroke();
      }
    });
    // the northern lights: curtains, bright along the hem, rays going up
    [['icederby_aurora1', [[70, 255, 130], [40, 240, 170], [150, 90, 255]], 17], ['icederby_aurora2', [[255, 100, 220], [190, 90, 255], [90, 110, 255]], 29],
     ['icederby_aurora3', [[60, 255, 190], [80, 255, 120], [120, 90, 255]], 43]].forEach(function (q) {
      paint(q[0], function (c) {
        var r = seeded(q[2]), k = q[1];
        for (var x = 0; x < 128; x += 2) {
          var ray = 0.45 + 0.55 * Math.abs(Math.sin(x * 0.31 + r() * 1.4)) * (0.6 + r() * 0.4);
          var edge = Math.min(1, x / 10, (127 - x) / 10);
          var g = c.createLinearGradient(0, 0, 0, 128);
          var stop = function (at, col, a) { g.addColorStop(at, 'rgba(' + col[0] + ',' + col[1] + ',' + col[2] + ',' + (a * ray * (0.55 + 0.45 * edge)).toFixed(3) + ')'); };
          stop(0.02, k[2], 0); stop(0.26, k[2], 0.26); stop(0.56, k[1], 0.46); stop(0.84, k[0], 0.86); stop(0.93, k[0], 0.6); stop(0.985, k[0], 0);
          c.fillStyle = g; c.fillRect(x, 0, 2, 128);
        }
      });
    });
    paint('icederby_moon', function (c) {
      c.fillStyle = '#f4f8ff'; c.fillRect(0, 0, 128, 128);
      c.fillStyle = '#d4e0f4';
      [[18, 22, 30, 24], [70, 14, 22, 20], [44, 58, 40, 30], [12, 86, 24, 22], [90, 80, 24, 30], [58, 104, 18, 14]].forEach(function (q) {
        c.fillStyle = '#d0dcf2'; c.fillRect(q[0], q[1], q[2], q[3]);
        c.fillStyle = '#b8c8e6'; c.fillRect(q[0] + 4, q[1] + 4, q[2] - 8, q[3] - 8);
      });
    });
    // a sturgeon's hide: grey-green, a row of plates down it, pale below
    paint('icederby_hide', function (c) {
      var r = seeded(1914);
      for (var i = 0; i < 90; i++) { c.fillStyle = 'rgba(20,30,40,' + (0.05 + r() * 0.12).toFixed(2) + ')'; c.fillRect(r() * 128, r() * 128, 4 + r() * 8, 2); }
      for (i = 0; i < 6; i++) {
        c.fillStyle = 'rgba(240,236,210,0.85)'; c.beginPath(); c.moveTo(56, 6 + i * 21); c.lineTo(72, 6 + i * 21); c.lineTo(64, 22 + i * 21); c.closePath(); c.fill();
        c.fillStyle = 'rgba(20,30,40,0.45)'; c.fillRect(58, 6 + i * 21, 12, 2);
      }
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA) {
    GA.register('ll_icederby_horn', function (vol) {
      // the derby's air horn: a hiss, then two long notes a truck would be
      // ashamed of, and the lake giving them back
      this.noise({ filter: 'highpass', freq: 2200, freqEnd: 5000, dur: 0.35, gain: 0.12 * vol });
      var blast = function (self, at, dur, k) {
        [[98, 0.16], [123.5, 0.12], [147, 0.12], [196, 0.06]].forEach(function (n) {
          self.later(at, function () {
            this.tone({ type: 'sawtooth', freq: n[0] * 0.96, freqEnd: n[0], dur: dur, gain: n[1] * vol * k });
            this.tone({ type: 'square', freq: n[0] * 1.004, dur: dur, gain: n[1] * 0.35 * vol * k });
          });
        });
      };
      blast(this, 220, 1.1, 1.0);
      blast(this, 1500, 2.2, 1.0);
      blast(this, 4100, 1.4, 0.22);
      blast(this, 5200, 1.2, 0.08);
      this.later(3700, function () { this.noise({ filter: 'bandpass', freq: 1800, freqEnd: 500, dur: 0.7, gain: 0.1 * vol }); });
    });
    GA.register('ll_icederby_groan', function (vol) {
      // the ice taking up its bed: a long bend down and a ping running off
      this.tone({ type: 'sine', freq: 190, freqEnd: 46, dur: 1.9, gain: 0.16 * vol });
      this.tone({ type: 'triangle', freq: 96, freqEnd: 38, dur: 2.1, gain: 0.1 * vol });
      this.later(500, function () { this.tone({ type: 'sine', freq: 1500, freqEnd: 210, dur: 0.7, gain: 0.05 * vol }); });
      this.later(860, function () { this.tone({ type: 'sine', freq: 980, freqEnd: 160, dur: 0.8, gain: 0.035 * vol }); });
    });
    GA.register('ll_icederby_crack', function (vol) {
      this.noise({ filter: 'highpass', freq: 1400, dur: 0.06, gain: 0.2 * vol });
      this.tone({ type: 'sine', freq: 2400, freqEnd: 260, dur: 0.45, gain: 0.07 * vol });
    });
    GA.register('ll_icederby_bell', function (vol) {
      [523, 1046, 1396, 2093].forEach(function (f, i) { this.tone({ type: 'sine', freq: f, dur: 2.2 - i * 0.4, gain: (0.12 - i * 0.025) * vol }); }, this);
      this.noise({ filter: 'highpass', freq: 3200, dur: 0.05, gain: 0.05 * vol });
    });
    GA.register('ll_icederby_howl', function (vol) {
      this.tone({ type: 'triangle', freq: 330, freqEnd: 620, dur: 0.6, gain: 0.05 * vol });
      this.later(480, function () { this.tone({ type: 'triangle', freq: 620, freqEnd: 590, dur: 0.9, gain: 0.06 * vol }); });
      this.later(1300, function () { this.tone({ type: 'triangle', freq: 590, freqEnd: 300, dur: 0.8, gain: 0.05 * vol }); });
    });
    GA.register('ll_icederby_bubble', function (vol) {
      for (var i = 0; i < 6; i++) {
        this.later(i * 95 + (i % 2) * 40, function () { this.tone({ type: 'sine', freq: 260 + Math.random() * 220, freqEnd: 760, dur: 0.09, gain: 0.05 * vol }); });
      }
    });
    GA.register('ll_icederby_slap', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 200, dur: 0.14, gain: 0.2 * vol });
      this.noise({ filter: 'highpass', freq: 2600, dur: 0.05, gain: 0.08 * vol });
    });
    GA.register('ll_icederby_phone', function (vol) {
      for (var k = 0; k < 2; k++) {
        for (var i = 0; i < 9; i++) {
          this.later(k * 620 + i * 44, function () {
            this.tone({ type: 'sine', freq: 1320, dur: 0.05, gain: 0.05 * vol }); this.tone({ type: 'sine', freq: 1680, dur: 0.04, gain: 0.03 * vol });
          });
        }
      }
    });
    GA.register('ll_icederby_whoosh', function (vol) {
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 1900, dur: 2.4, gain: 0.09 * vol });
      this.later(300, function () { this.tone({ type: 'triangle', freq: 520, freqEnd: 1040, dur: 1.6, gain: 0.03 * vol }); });
    });
    GA.register('ll_icederby_thud', function (vol) {
      this.tone({ type: 'sine', freq: 110, freqEnd: 40, dur: 0.4, gain: 0.2 * vol });
      this.noise({ filter: 'lowpass', freq: 700, freqEnd: 120, dur: 0.5, gain: 0.16 * vol });
    });
    GA.register('ll_icederby_organ', function (vol) {
      // the rink organ, for a wave seen off: a climb and a stamp
      [[0, 262], [130, 330], [260, 392], [390, 494], [520, 440], [650, 587], [900, 659], [1130, 784]].forEach(function (n, i) {
        this.later(n[0], function () {
          var d = i > 5 ? 0.5 : 0.16;
          this.tone({ type: 'square', freq: n[1], dur: d, gain: 0.035 * vol }); this.tone({ type: 'sine', freq: n[1] * 2, dur: d, gain: 0.04 * vol });
          this.tone({ type: 'sine', freq: n[1] / 2, dur: d, gain: 0.05 * vol });
        });
      }, this);
    });
    GA.register('ll_icederby_tap', function (vol) {
      [0, 210, 640].forEach(function (at) {
        this.later(at, function () { this.tone({ type: 'sine', freq: 1180, freqEnd: 900, dur: 0.12, gain: 0.08 * vol }); this.noise({ filter: 'bandpass', freq: 2400, dur: 0.03, gain: 0.06 * vol }); });
      }, this);
    });
    GA.register('ll_icederby_song', function (vol) {
      // somebody very large, a long way down
      this.tone({ type: 'sine', freq: 150, freqEnd: 240, dur: 1.4, gain: 0.08 * vol });
      this.later(1200, function () { this.tone({ type: 'sine', freq: 240, freqEnd: 170, dur: 1.8, gain: 0.08 * vol }); });
      this.later(1500, function () { this.tone({ type: 'sine', freq: 480, freqEnd: 350, dur: 1.4, gain: 0.02 * vol }); });
    });
    GA.register('ll_icederby_scrape', function (vol) {
      this.noise({ filter: 'bandpass', freq: 3200, freqEnd: 2200, dur: 0.35, gain: 0.05 * vol });
    });
    GA.register('ll_icederby_sled', function (vol) {
      for (var i = 0; i < 16; i++) {
        this.later(i * 90, function () { this.tone({ type: 'sawtooth', freq: 86, freqEnd: 74, dur: 0.07, gain: 0.05 * vol }); this.noise({ filter: 'lowpass', freq: 420, dur: 0.05, gain: 0.04 * vol }); });
      }
    });
    GA.register('ll_icederby_putt', function (vol) {
      this.tone({ type: 'square', freq: 62, freqEnd: 44, dur: 0.16, gain: 0.07 * vol });
      this.noise({ filter: 'lowpass', freq: 500, dur: 0.12, gain: 0.08 * vol });
    });
    GA.register('ll_icederby_twang', function (vol) {
      this.tone({ type: 'triangle', freq: 170, freqEnd: 82, dur: 0.35, gain: 0.12 * vol });
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 1600, dur: 0.6, gain: 0.05 * vol });
    });
    GA.register('ll_icederby_moan', function (vol) {
      this.tone({ type: 'sawtooth', freq: 140, freqEnd: 92, dur: 1.1, gain: 0.045 * vol });
      this.noise({ filter: 'bandpass', freq: 520, freqEnd: 280, dur: 1.0, gain: 0.03 * vol });
    });
  }

  // ================================================================= rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var frame = Rigs.frame, child = Rigs.child, point = Rigs.point;
    var hash = Rigs.hash, wander = Rigs.wander, clamp = Rigs.clamp, approach = Rigs.approach, approachAngle = Rigs.approachAngle;
    var RED = '#e23a34', BLUE = '#2a6ae0', GOLD = '#ffc83a', WHITE = '#f6f8fb', DARK = '#20242e', SNOW = '#e4f1ff', STEEL = '#8a96a8';
    var CYAN = '#4af2ff', PINK = '#ff5ab8', AMBER = '#ffc04a', GREEN = '#5affa0', SKIN = '#6fae55', ICE = '#a8ecff';
    var NEON = { m: 'neon' }, METAL = { m: 'metal' };

    var viewer = function (ctx) { var v = ctx && ctx.viewer ? ctx.viewer() : null; return v && v.eye ? v : null; };
    var viewerNear = function (ctx, p, d) {
      var v = viewer(ctx);
      return !!(v && Math.hypot(v.eye[0] - p[0], v.eye[1] - p[1], v.eye[2] - p[2]) < d);
    };
    /* The nearest of everybody's list to p, within d: {pos} or null. */
    var nearest = function (list, p, d) {
      var best = null;
      for (var i = 0; i < list.length; i++) {
        var q = list[i].pos || list[i].p;
        if (!q) continue;
        var e = Math.hypot(q[0] - p[0], q[2] - p[2]);
        if (e < d) { d = e; best = q; }
      }
      return best;
    };
    var people = function (ctx) { return ctx.players ? ctx.players() : []; };
    var dead = function (ctx) { return ctx.zombies ? ctx.zombies() : []; };
    var smooth = function (k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
    var lerp = function (a, b, k) { return a + (b - a) * k; };
    var mix3 = function (a, b, k) { return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; };
    var glow = function (a) { return { m: 'neon', a: a }; };

    /* ---------------------------------------------------------- the sky
       The northern lights: three curtains strung across it, each a row of
       tall panes painted with rays, wandering and folding; stars; the moon,
       square, where the light comes from; now and then a shooting star. */
    Rigs.register('icederby_sky', function (spec) {
      var c = spec.p, stars = [];
      for (var i = 0; i < 100; i++) {
        var az = hash(i * 3.1) * TAU, el = 0.16 + Math.pow(hash(i * 7.7), 1.3) * 1.25;
        stars.push([Math.cos(az) * Math.cos(el), Math.sin(el), Math.sin(az) * Math.cos(el), 1.0 + hash(i * 1.9) * 1.7, hash(i) * 9]);
      }
      var CURTAINS = [
        { dec: 'icederby_aurora1', n: 34, x0: -600, x1: 600, z: 380, y: 118, h: 210, amp: 74, sp: 0.05, k: 5.2, s: 1 },
        { dec: 'icederby_aurora2', n: 26, x0: 560, x1: -520, z: 90, y: 250, h: 190, amp: 120, sp: 0.037, k: 3.7, s: 5 },
        { dec: 'icederby_aurora3', n: 30, x0: -580, x1: 600, z: -330, y: 128, h: 150, amp: 66, sp: 0.044, k: 4.4, s: 9 }
      ];
      function at(q, u, t) {
        return [c[0] + lerp(q.x0, q.x1, u), 0,
                c[2] + q.z + Math.sin(u * q.k + t * q.sp * 3 + q.s) * q.amp + Math.sin(u * q.k * 2.7 - t * q.sp * 5 + q.s * 2) * q.amp * 0.34];
      }
      return {
        radius: 3000,
        draw: function (pen, t) {
          var e = pen.eye || c, i, q;
          // under the lake there is no sky to see but through the panes
          for (i = 0; i < stars.length; i++) {
            q = stars[i];
            var tw = 0.75 + 0.25 * Math.sin(t * 2.1 + q[4] * 7);
            pen.part({ p: [e[0] + q[0] * 760, e[1] + q[1] * 760, e[2] + q[2] * 760], r: Rigs.rot(0, q[4], 0), s: 1 }, 'box', [0, 0, 0],
                     [q[3] * tw * 1.6, q[3] * tw * 1.6, q[3] * tw * 1.6], i % 7 === 0 ? '#ffe8c0' : '#ffffff', NEON);
          }
          var m = [0.44, 0.78, -0.52], ml = Math.hypot(m[0], m[1], m[2]);
          var mp = [e[0] + m[0] / ml * 700, e[1] + m[1] / ml * 700, e[2] + m[2] / ml * 700];
          pen.part({ p: mp, r: Rigs.rot(0.9, Math.atan2(-m[0], -m[2]), 0), s: 1 }, 'box', [0, 0, 0], [62, 62, 62], '#ffffff', { m: 'neon', dec: 'icederby_moon', dw: true });
          for (var k = 0; k < CURTAINS.length; k++) {
            q = CURTAINS[k];
            for (i = 0; i < q.n; i++) {
              var a = at(q, i / q.n, t), b2 = at(q, (i + 1) / q.n, t);
              var len = Math.hypot(b2[0] - a[0], b2[2] - a[2]), yaw = Math.atan2(-(b2[2] - a[2]), b2[0] - a[0]);
              var u = (i + 0.5) / q.n;
              var hh = q.h * (0.55 + 0.3 * Math.sin(u * 9 + t * 0.23 + q.s) + 0.24 * Math.sin(u * 23 - t * 0.4 + q.s));
              if (hh < 30) hh = 30;
              var base = q.y + Math.sin(u * 6 + t * 0.11 + q.s) * 16;
              // painted on the one face, and that turned to whoever is looking
              var px = (a[0] + b2[0]) / 2, pz = (a[2] + b2[2]) / 2;
              if (Math.sin(yaw) * (e[0] - px) + Math.cos(yaw) * (e[2] - pz) < 0) yaw += Math.PI;
              pen.part({ p: [px, base + hh / 2, pz], r: Rigs.rot(0, yaw, 0), s: 1 }, 'box', [0, 0, 0],
                       [len + 0.6, hh, 0.2], '#ffffff', { m: 'neon', a: -1, dec: q.dec });
            }
          }
          var cyc = Math.floor(t / 17), v = (t - cyc * 17) / 1.1;
          if (v < 1) {
            var a0 = hash(cyc) * TAU, el2 = 0.5 + hash(cyc + 0.5) * 0.4;
            var dir = [Math.cos(a0 + v * 0.35) * Math.cos(el2 - v * 0.2), Math.sin(el2 - v * 0.2), Math.sin(a0 + v * 0.35) * Math.cos(el2 - v * 0.2)];
            var dir2 = [Math.cos(a0 + v * 0.35 - 0.09) * Math.cos(el2 - v * 0.2 + 0.05), Math.sin(el2 - v * 0.2 + 0.05), Math.sin(a0 + v * 0.35 - 0.09) * Math.cos(el2 - v * 0.2 + 0.05)];
            pen.rod([e[0] + dir[0] * 700, e[1] + dir[1] * 700, e[2] + dir[2] * 700], [e[0] + dir2[0] * 700, e[1] + dir2[1] * 700, e[2] + dir2[2] * 700],
                    2.4, '#ffffff', glow(0.9 * (1 - v)), 'box');
          }
        }
      };
    });

    /* The fishing holes.  Each has a tip-up over it: the water simmers, the
       flag springs, and an arm comes up in somebody's good coat, waves,
       slaps the ice and goes back down. */
    Rigs.register('icederby_holes', function (spec) {
      var pts = spec.points || [], heard = [];
      var COATS = ['#c8382e', '#2a6ae0', '#2fae66', '#e8a03a', '#7a3a8a'];
      function phase(i, t) { var c = 19 + hash(i) * 16; return { n: Math.floor((t + hash(i * 5) * c) / c), u: (t + hash(i * 5) * c) % c }; }
      return {
        radius: 420,
        update: function (dt, t, ctx) {
          for (var i = 0; i < pts.length; i++) {
            var q = phase(i, t);
            if (q.u > 3.0 && q.u < 3.3 && heard[i] !== q.n) { heard[i] = q.n; if (ctx.sound && viewerNear(ctx, pts[i], 60)) ctx.sound('ll_icederby_bubble', pts[i], 0.7); }
            if (q.u > 6.9 && q.u < 7.2 && heard[i] !== q.n + 0.5) { heard[i] = q.n + 0.5; if (ctx.sound && viewerNear(ctx, pts[i], 60)) ctx.sound('ll_icederby_slap', pts[i], 0.9); }
          }
        },
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], far = pen.away(p);
            if (far > 300) continue;
            var u = phase(i, t).u, yaw = hash(i * 9) * TAU;
            var f = frame([p[0], p[1] + 0.4, p[2]], yaw);
            // the tip-up: a cross of lath, a mast, the flag down or sprung
            var up = u > 2.6 && u < 12 ? smooth((u - 2.6) * 5) : 0;
            pen.part(f, 'box', [2.7, 0.14, 0], [0.3, 0.2, 3.4], '#c89a58');
            pen.part(f, 'box', [2.2, 0.3, 0], [3.6, 0.2, 0.3], '#c89a58');
            var mast = child(f, [2.9, 0.4, 0], 0, 0, -(1 - up) * 1.35 + (up ? Math.sin((u - 2.6) * 26) * 0.24 * Math.exp(-(u - 2.6) * 2.4) : 0));
            pen.part(mast, 'box', [0, 1.6, 0], [0.12, 3.2, 0.12], '#3a4458');
            pen.part(mast, 'box', [-0.7, 2.8, 0], [1.3, 0.9, 0.08], up ? '#ff5a2a' : '#c8482a', up ? NEON : null);
            if (far > 130) continue;
            // the water, simmering harder and harder
            var boil = u < 7.5 ? smooth((u - 1.0) / 2.6) : 0;
            for (var k = 0; k < 5; k++) {
              var v = (t * (0.7 + boil) + k * 0.2 + hash(k + i)) % 1, a = k * 2.4 + i, s = (0.16 + v * 0.34) * (0.5 + boil * 0.9);
              if (boil < 0.1 && k > 1) break;
              pen.part(f, 'box', [Math.cos(a) * 0.8, 0.02 + v * (0.2 + boil * 0.5), Math.sin(a) * 0.8], [s, s, s], '#c8ffee', glow(0.8 * (1 - v)));
            }
            if (u < 3.6 || u > 9.4) continue;
            var rise = smooth((u - 3.6) / 0.6) * (1 - smooth((u - 8.6) / 0.8));
            var waving = u < 6.4, slap = smooth((u - 6.6) / 0.35);
            var arm = child(f, [0, -2.6 + rise * 2.4, 0], waving ? Math.sin(t * 2.3) * 0.12 : slap * 1.0, 0, waving ? Math.sin(t * 6.4) * 0.36 : 0);
            pen.part(arm, 'box', [0, 1.1, 0], [0.86, 2.3, 0.86], COATS[i % 5]);
            pen.part(arm, 'box', [0, 2.3, 0], [1.02, 0.4, 1.02], WHITE);
            pen.part(arm, 'box', [0, 2.95, 0], [0.74, 1.0, 0.5], SKIN);
            for (k = 0; k < 4; k++) pen.part(child(arm, [-0.28 + k * 0.19, 3.4, 0], 0.2 + Math.sin(t * 9 + k) * 0.3 * (waving ? 1 : 0), 0, (k - 1.5) * 0.12), 'box', [0, 0.26, 0], [0.15, 0.56, 0.2], SKIN);
            pen.part(child(arm, [0.4, 2.9, 0], 0, 0, -0.7), 'box', [0, 0.28, 0], [0.18, 0.56, 0.2], SKIN);
          }
        }
      };
    });

    /* The ice machine, going round the rink on its own: no driver, a hat on
       the wheel.  It lays a wet shine behind it, and hoots at the horn. */
    Rigs.register('icederby_zamboni', function (spec) {
      var c = spec.p, rx = spec.rx, rz = spec.rz, R = 13, st = { lure: -100, hum: 0 };
      var sx = rx - R, sz = rz - R, arc = Math.PI / 2 * R, L = 4 * sx + 4 * sz + 4 * arc;
      function at(s) {
        s = ((s % L) + L) % L;
        var legs = [[2 * sx, 0], [arc, 1], [2 * sz, 0], [arc, 1], [2 * sx, 0], [arc, 1], [2 * sz, 0], [arc, 1]];
        var x = -sx, z = -rz, yaw = Math.PI / 2;            // along the south side, heading +x
        for (var i = 0; i < 8; i++) {
          var len = legs[i][0], turn = legs[i][1];
          var go = Math.min(s, len);
          if (turn) {
            // turning left: round a centre R to the left of the heading
            var cx = x + Math.sin(yaw - Math.PI / 2) * R, cz = z + Math.cos(yaw - Math.PI / 2) * R, h = yaw - go / R;
            x = cx - Math.sin(h - Math.PI / 2) * R; z = cz - Math.cos(h - Math.PI / 2) * R; yaw = h;
          } else { x += Math.sin(yaw) * go; z += Math.cos(yaw) * go; }
          s -= go;
          if (s <= 0) break;
        }
        return [c[0] + x, c[1], c[2] + z, yaw];
      }
      return {
        radius: 80,
        event: function (kind) { if (kind === 'lure') st.lure = Rigs.clock(); },
        update: function (dt, t, ctx) {
          var a = at(t * 8.5);
          if (t - st.hum > 1.3 && ctx.sound && viewerNear(ctx, a, 45)) { st.hum = t; ctx.sound('ll_icederby_putt', a, 0.5); }
        },
        draw: function (pen, t) {
          var s = t * 8.5, a = at(s), hot = t - st.lure < 8;
          var f = child(frame(a, a[3]), [0, 0, 0], 0, 0, Math.sin(t * 17) * 0.006);
          for (var k = 1; k < 9; k++) {
            var w = at(s - k * 5.2);
            pen.part(frame([w[0], w[1] + 0.05, w[2]], w[3]), 'box', [0, 0, 0], [7.0, 0.03, 5.3], '#d8f6ff', glow(0.34 * (1 - k / 9)));
          }
          pen.part(f, 'box', [0, 1.5, 0], [6.4, 1.6, 11.6], '#1c4aa8');
          pen.part(f, 'box', [0, 3.9, 2.2], [6.2, 3.4, 6.4], WHITE);
          pen.part(f, 'box', [0, 5.8, 2.2], [6.4, 0.5, 6.6], '#1c4aa8');
          pen.part(f, 'box', [0, 3.6, 5.46], [5.4, 1.2, 0.12], '#d8dce4', { dec: 't~WE FIX HOLES~#f6f8fb~#1c4aa8~4.5' });
          pen.part(f, 'box', [3.14, 3.8, 2.2], [0.1, 1.4, 5.4], RED); pen.part(f, 'box', [-3.14, 3.8, 2.2], [0.1, 1.4, 5.4], RED);
          pen.part(f, 'box', [0, 0.7, -5.4], [7.4, 1.4, 1.6], STEEL, METAL);
          pen.part(f, 'box', [0, 2.8, -3.6], [3.0, 1.0, 2.2], DARK);
          pen.part(f, 'box', [0, 4.0, -4.6], [3.0, 2.2, 0.6], DARK);
          pen.part(child(f, [0, 3.6, -1.6], -0.6, Math.sin(t * 0.7) * 0.5, 0), 'box', [0, 0.8, 0], [2.0, 0.2, 2.0], DARK);
          pen.part(f, 'box', [0.3, 4.9, -1.5], [2.0, 0.24, 2.0], '#5a3a22'); pen.part(f, 'box', [0.3, 5.5, -1.5], [1.2, 1.0, 1.2], '#5a3a22');
          for (var x = -1; x <= 1; x += 2) for (var z = -1; z <= 1; z += 2) pen.part(child(f, [x * 2.9, 1.1, z * 3.6], t * 7, 0, 0), 'box', [0, 0, 0], [1.1, 2.0, 2.0], '#15171e');
          var on = hot ? Math.floor(t * 8) % 2 : Math.floor(t * 1.6) % 2;
          pen.part(f, 'box', [0, 6.5, 4.6], [1.2, 0.9, 1.2], on ? '#ffa020' : '#7a4a10', on ? NEON : null);
          for (x = -1; x <= 1; x += 2) pen.part(f, 'box', [x * 2.2, 2.6, 5.88], [1.0, 0.8, 0.1], '#fff2c0', NEON);
        }
      };
    });

    /* The scoreboard over centre ice: US the wave, THEM what is left of it,
       and a clock that runs on the horn. */
    var SEG = ['1110111', '0010010', '1011101', '1011011', '0111010', '1101011', '1101111', '1010010', '1111111', '1111011'];
    function digit(pen, f, x, y, z, n, s, col) {
      var on = SEG[n];
      for (var k = 0; k < 7; k++) {
        if (on.charAt(k) !== '1') continue;
        var flat = k === 0 || k === 3 || k === 6;
        var sx = flat ? 0 : (k === 1 || k === 4 ? -0.5 : 0.5), sy = k === 0 ? 1 : (k === 6 ? -1 : (k === 3 ? 0 : (k < 3 ? 0.5 : -0.5)));
        pen.part(f, 'box', [x + sx * s, y + sy * s, z], flat ? [s * 0.8, s * 0.2, 0.12] : [s * 0.2, s * 0.8, 0.12], col, NEON);
      }
    }
    function number(pen, f, x, y, z, v, s, col, places) {
      v = Math.max(0, Math.floor(v));
      for (var k = 0; k < places; k++) {
        digit(pen, f, x - k * s * 1.55, y, z, v % 10, s, col);
        v = Math.floor(v / 10);
        if (!v) break;
      }
    }
    Rigs.register('icederby_score', function (spec, ctx) {
      var p = spec.p, st = { lure: -100, clear: -100, heard: -1 };
      return {
        radius: 60,
        event: function (kind) {
          if (kind === 'lure') st.lure = Rigs.clock();
          if (kind === 'cleared') { st.clear = Rigs.clock(); if (ctx.sound) ctx.sound('ll_icederby_organ', p, 1.0); }
        },
        draw: function (pen, t, cx) {
          var w = cx && cx.wave ? cx.wave() : {}, e = pen.eye || [p[0], 0, p[2] + 40];
          var hot = t - st.lure < 12, won = t - st.clear < 6, left = w.phase === 'active' ? (w.zleft || 0) : 0;
          var mode = hot ? '#ff4a3a' : (won ? GREEN : AMBER), clock = hot ? 12 - (t - st.lure) : (w.left || (t % 60));
          for (var side = 0; side < 4; side++) {
            var yaw = side * Math.PI / 2, nx = Math.sin(yaw), nz = Math.cos(yaw);
            if ((e[0] - p[0]) * nx + (e[2] - p[2]) * nz < 4) continue;
            var f = child(frame(p, yaw), [0, 0, 6.56], 0, 0, 0);
            pen.part(f, 'box', [0, 0, 0], [12.2, 8.6, 0.06], won && Math.floor(t * 6) % 2 ? '#0c4a2a' : (hot && Math.floor(t * 8) % 2 ? '#4a0c12' : '#0a1024'));
            pen.part(f, 'box', [-3.4, 3.3, 0.06], [4.6, 1.3, 0.06], '#1c2c5c', { dec: 't~US~#1c2c5c~#ffffff~3.5' });
            pen.part(f, 'box', [3.4, 3.3, 0.06], [4.6, 1.3, 0.06], '#1c2c5c', { dec: 't~THEM~#1c2c5c~#ffffff~3.5' });
            number(pen, f, -2.5, 0.9, 0.08, w.wave || 1, 1.25, '#6af0ff', 2);
            number(pen, f, 5.0, 0.9, 0.08, left, 1.25, '#ff6a4a', 3);
            pen.part(f, 'box', [0, 0.9, 0.06], [0.16, 3.6, 0.06], '#3a5a9a');
            var mm = Math.floor(clock / 60), ss = Math.floor(clock % 60);
            digit(pen, f, -2.2, -2.7, 0.08, clamp(mm, 0, 9), 0.86, mode); digit(pen, f, 0.7, -2.7, 0.08, Math.floor(ss / 10), 0.86, mode); digit(pen, f, 2.3, -2.7, 0.08, ss % 10, 0.86, mode);
            if (Math.floor(t * 2) % 2) { pen.part(f, 'box', [-0.8, -2.3, 0.08], [0.24, 0.24, 0.12], mode, NEON); pen.part(f, 'box', [-0.8, -3.1, 0.08], [0.24, 0.24, 0.12], mode, NEON); }
          }
        }
      };
    });

    /* The air horn: the compressor thumps, a wheel turns, it sweats steam --
       and when it is blown the whole sled jumps, square rings of noise roll
       out over the ice from its mouth, and it blows off. */
    Rigs.register('icederby_horn', function (spec) {
      var p = spec.p, lever = spec.lever_p, tank = spec.tank_p, st = { lure: -100, putt: 0 };
      function blowing(u) { return (u > 0.2 && u < 1.35) || (u > 1.5 && u < 3.75); }
      return {
        radius: 90,
        event: function (kind) { if (kind === 'lure') st.lure = Rigs.clock(); },
        update: function (dt, t, ctx) { if (t - st.putt > 0.9 && ctx.sound && viewerNear(ctx, tank, 34)) { st.putt = t; ctx.sound('ll_icederby_putt', tank, 0.35); } },
        draw: function (pen, t) {
          var u = t - st.lure, on = blowing(u), shake = on ? 0.14 : 0;
          // the engine: a flywheel, a piston, the stack
          var w = child(frame([tank[0], tank[1] - 2.6, tank[2] - 3.5], 0), [0, 0, 0], 0, 0, t * (on ? 14 : 5));
          pen.part(w, 'box', [0, 0, 0], [3.0, 0.5, 0.3], DARK, METAL); pen.part(w, 'box', [0, 0, 0], [0.5, 3.0, 0.3], DARK, METAL);
          pen.part(frame([tank[0] + 1.2, tank[1] + 0.8 + Math.abs(Math.sin(t * (on ? 14 : 5))) * 0.8, tank[2]], 0), 'box', [0, 0, 0], [0.8, 1.6, 0.8], STEEL, METAL);
          for (var k = 0; k < 4; k++) {
            var v = (t * 0.7 + k / 4) % 1, s = 0.6 + v * 1.8;
            pen.part(frame([tank[0] - 1.4 + Math.sin(k * 5 + t) * v, tank[1] + 0.8 + v * 6, tank[2] + v * 1.4], k + t * 0.4), 'box', [0, 0, 0], [s, s, s], '#e8f2ff', { a: 0.3 * (1 - v) });
          }
          // the red button, waiting
          var b2 = 0.5 + 0.5 * Math.sin(t * (on ? 30 : 4));
          pen.part(frame(lever, 0), 'box', [0, 0.1 + b2 * 0.05, 0], [1.9, 0.2, 1.9], '#ff5a3a', glow(0.35 + b2 * 0.5));
          var arrow = lever[1] + 3.2 + Math.sin(t * 3) * 0.4;
          pen.part(child(frame([lever[0], arrow, lever[2]], 0), [0, 0, 0], 0, Math.PI / 4, 0), 'cone', [0, 0, 0], [1.4, 1.4, 1.4], AMBER, { m: 'neon', rx: Math.PI });
          if (u > 6) return;
          // rings of noise: four bars each, growing as they go
          for (k = 0; k < 9; k++) {
            var born = 0.3 + k * 0.36, age = u - born;
            if (age < 0 || age > 1.9 || !blowing(born)) continue;
            var q = age / 1.9, x = p[0] - q * 74, r = 4.4 + q * 17, th = 0.7 * (1 - q) + 0.2, o = glow(0.62 * (1 - q)), f = frame([x, lerp(p[1], 7.5, q), p[2]], 0);
            var col = ['#ffe08a', '#6af0ff', '#ff9ad8'][k % 3];
            pen.part(f, 'box', [0, r, 0], [th, th, r * 2 + th], col, o); pen.part(f, 'box', [0, -r + (r > 7 ? r - 7 : 0), 0], [th, th, r * 2 + th], col, o);
            pen.part(f, 'box', [0, 0, r], [th, r * 2 - th, th], col, o); pen.part(f, 'box', [0, 0, -r], [th, r * 2 - th, th], col, o);
          }
          if (on) for (k = 0; k < 6; k++) {
            var g = (t * 3 + k / 6) % 1;
            pen.part(frame([p[0] - 1 - g * 12, p[1] + Math.sin(k * 2.2) * 3 * g + shake * Math.sin(t * 60), p[2] + Math.cos(k * 2.2) * 4 * g], k), 'box', [0, 0, 0],
                     [1 + g * 3, 1 + g * 3, 1 + g * 3], '#ffffff', { a: 0.5 * (1 - g) });
          }
          if (u > 3.7) for (k = 0; k < 8; k++) {
            var j = clamp((u - 3.7) / 2.2, 0, 1), a = k / 8 * TAU;
            pen.part(frame([tank[0] + Math.cos(a) * j * 7, tank[1] + 1 + j * 5, tank[2] + Math.sin(a) * j * 7], a), 'box', [0, 0, 0], [1 + j * 4, 1 + j * 4, 1 + j * 4], '#f2f8ff', { a: 0.5 * (1 - j) });
          }
        }
      };
    });

    /* The stage's six lamps, sweeping the rink in colour; the two on the
       towers feeling about in the sky.  At the horn they all go mad. */
    Rigs.register('icederby_beams', function (spec) {
      var c = spec.p, pts = spec.points || [], sky = spec.lamps || [], st = { lure: -100 };
      var COL = [PINK, CYAN, AMBER, GREEN, '#a87aff', '#ff7a4a'], POOL = ['pink', 'cyan', 'warm', 'green', 'violet', 'red'];
      return {
        radius: 260,
        event: function (kind) { if (kind === 'lure') st.lure = Rigs.clock(); },
        draw: function (pen, t) {
          var hot = clamp(1 - (t - st.lure - 14) / 3, 0, 1) * (t > st.lure ? 1 : 0), i;
          for (i = 0; i < pts.length; i++) {
            var sp = 0.32 + hot * 1.5, x = c[0] + 8 + Math.sin(t * sp + i * 1.7) * 38, z = c[2] + Math.sin(t * sp * 1.37 + i * 2.6) * 23;
            var k = hot > 0.5 ? (i + Math.floor(t * 3)) % 6 : i, a = 0.055 + hot * 0.09;
            pen.rod(pts[i], [x, c[1], z], 1.0 + hot * 0.8, COL[k], glow(a), 'box');
            pen.rod(pts[i], [x, c[1], z], 3.0 + hot * 1.4, COL[k], glow(a * 0.5), 'box');
            pen.part(frame([x, c[1] + 0.09, z], 0), 'box', [0, 0, 0], [15 + hot * 6, 15 + hot * 6, 0.04], '#ffffff', { rx: -Math.PI / 2, m: 'neon', a: -1, dec: 'icederby_glow_' + POOL[k] });
          }
          for (i = 0; i < sky.length; i++) {
            var y = t * (0.13 + hot * 0.7) + i * 2.4, el = 0.95 + Math.sin(t * 0.21 + i) * 0.25, d = 330;
            var q = [sky[i][0] + Math.cos(y) * Math.cos(el) * d, sky[i][1] + Math.sin(el) * d, sky[i][2] + Math.sin(y) * Math.cos(el) * d];
            pen.rod(sky[i], q, 4.2, '#bfe4ff', glow(0.05 + hot * 0.05), 'box');
            pen.rod(sky[i], mix3(sky[i], q, 0.6), 2.0, '#e8f6ff', glow(0.07 + hot * 0.07), 'box');
            pen.part(frame(sky[i], -y), 'box', [0, 0, 0], [2.2, 2.2, 2.2], '#f4fbff', NEON);
          }
        }
      };
    });

    /* Harold: thirty-two feet of sturgeon on a hook, turning on his line.
       He is dead, everybody says.  His eye follows you. */
    Rigs.register('icederby_sturgeon', function (spec, ctx) {
      var p = spec.p, st = { lure: -100, eye: 0, look: 0 };
      return {
        radius: 60,
        event: function (kind) { if (kind === 'lure' || kind === 'roar') st.lure = Rigs.clock(); },
        update: function (dt, t, cx) {
          var q = nearest(people(cx), p, 46);
          st.eye = approach(st.eye, q ? 1 : 0, 2, dt);
          if (q) st.look = approachAngle(st.look, Math.atan2(q[0] - p[0], q[2] - p[2]), 1.2, dt);
        },
        draw: function (pen, t) {
          var wild = Math.exp(-Math.max(0, t - st.lure) * 0.25) * (t > st.lure ? 1 : 0);
          var top = child(frame(p, 0), [0, 0, 0], Math.sin(t * 0.8) * (0.035 + wild * 0.12), 0, Math.sin(t * 0.63 + 1) * (0.04 + wild * 0.14));
          pen.part(top, 'box', [0, -1.8, 0], [0.24, 3.8, 0.24], '#c8d2e0', METAL);
          pen.part(top, 'box', [0, -4.1, 0], [0.9, 1.0, 0.9], GOLD, METAL); pen.part(top, 'box', [0, -5.2, 0.5], [0.4, 1.8, 0.4], '#c8d2e0', METAL);
          pen.part(top, 'box', [0, -6.0, 0.0], [0.4, 0.4, 1.4], '#c8d2e0', METAL);
          var f = child(top, [0, -5.4, 0], 0, Math.sin(t * 0.31) * 0.7 + st.look * st.eye * 0.4, 0);
          var hide = '#6a8078', back = '#4c625e', pale = '#dcd8c2', B = { dec: 'icederby_hide', dw: true };
          // snout up, head, then the long of him in five lengths, each a
          // little out of true with the last
          pen.part(f, 'box', [0, 0.6, 0.1], [1.4, 2.4, 1.6], back); pen.part(f, 'box', [0, -1.4, 0.1], [2.7, 2.6, 2.6], hide, B);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 1.4, -1.2, 0.4], [0.16, 0.9, 0.9], GOLD); pen.part(f, 'box', [s * 1.5, -1.2 + st.eye * 0.0, 0.4 + Math.sin(t * 0.9) * 0.14], [0.1, 0.5, 0.42], DARK);
            if ((t + 2) % 7 < 0.18) pen.part(f, 'box', [s * 1.52, -1.2, 0.4], [0.14, 1.0, 1.0], hide);
            pen.part(child(f, [s * 0.5, -0.2, 1.2], 0.5 + Math.sin(t * 1.7 + s) * 0.1, 0, 0), 'box', [0, -0.7, 0], [0.14, 1.4, 0.14], pale);
          }
          var g = child(f, [0, -2.6, 0], 0, 0, 0), W = [3.8, 4.6, 4.4, 3.4, 2.2], H = 4.8;
          for (var k = 0; k < 5; k++) {
            pen.part(g, 'box', [0, -H / 2, 0], [W[k], H + 0.1, W[k] * 0.92], hide, B);
            pen.part(g, 'box', [0, -H / 2, W[k] * 0.4], [W[k] * 0.8, H, W[k] * 0.3], pale);
            pen.part(g, 'box', [0, -H / 2, -W[k] * 0.49], [0.9, H * 0.7, 0.7], back);
            if (k === 0 || k === 3) for (s = -1; s <= 1; s += 2) pen.part(child(g, [s * W[k] * 0.46, -2.0, 0.6], 0, 0, s * (0.7 + Math.sin(t * 1.3 + s) * 0.08)), 'box', [0, -1.6, 0], [0.3, 3.2, 1.8], back);
            g = child(g, [0, -H, 0], Math.sin(t * 0.9 - k * 0.6) * (0.03 + wild * 0.08), 0, Math.sin(t * 0.7 - k * 0.7) * 0.025);
          }
          pen.part(g, 'box', [0, -1.4, 0], [1.2, 3.0, 1.4], hide); pen.part(child(g, [0, -2.4, 0], 0.5, 0, 0), 'box', [0, -2.4, 0], [0.5, 5.4, 1.8], back);
          pen.part(child(g, [0, -2.4, 0], -0.7, 0, 0), 'box', [0, -1.4, 0], [0.5, 3.2, 1.4], back);
          pen.part(child(f, [1.9, -3.4, 1.4], 0, 0.3, 0.2), 'box', [0, 0, 0], [1.6, 2.0, 0.12], '#ffce3a', { dec: 't~1st~#ffce3a~#a81e2a~0.8' });
          // the needle on the scale behind him, not sure
          var w2 = spec.dial_p, nd = child(frame(w2, Math.PI), [0, 0, 0], 0, 0, -0.9 + Math.sin(t * 0.8) * 0.1 + wild * Math.sin(t * 7) * 0.8);
          pen.part(nd, 'box', [0, 2.0, 0.1], [0.36, 4.6, 0.12], '#c8242a'); pen.part(nd, 'box', [0, 0, 0.16], [1.1, 1.1, 0.2], DARK);
        }
      };
    });

    /* ------------------------------------------------------ under the ice
       One big fish, ``f`` at its middle, nose to +z, ``L`` long: a body in
       lengths that follow each other round the bend, fins that scull. */
    function bigFish(pen, f, L, look, t, seed) {
      var k = L / 10, w = Math.sin(t * look.beat + seed);
      var o = look.dec ? { dec: look.dec, dw: true } : null;
      pen.part(f, 'box', [0, 0, 0], [1.9 * k, look.tall * k, 3.6 * k], look.c, o);
      pen.part(f, 'box', [0, look.tall * 0.46 * k, 0], [1.3 * k, 0.5 * k, 3.4 * k], look.back);
      pen.part(f, 'box', [0, -look.tall * 0.44 * k, 0.2 * k], [1.4 * k, 0.5 * k, 3.4 * k], look.pale);
      var h = child(f, [0, 0, 1.7 * k], 0, -w * 0.12, 0);
      pen.part(h, 'box', [0, 0, 0.9 * k], [1.6 * k, look.tall * 0.84 * k, 2.0 * k], look.c, o);
      pen.part(h, 'box', [0, -0.16 * k, 2.4 * k], [1.2 * k, look.tall * 0.42 * k, look.snout * k], look.back);
      pen.part(h, 'box', [0, -0.5 * k, 2.2 * k], [1.0 * k, 0.2 * k, look.snout * 0.9 * k], look.pale);
      for (var s = -1; s <= 1; s += 2) {
        pen.part(h, 'box', [s * 0.82 * k, 0.24 * k, 1.3 * k], [0.1 * k, 0.5 * k, 0.5 * k], look.eye || '#ffe08a', NEON);
        pen.part(h, 'box', [s * 0.88 * k, 0.24 * k, 1.36 * k], [0.08 * k, 0.24 * k, 0.24 * k], DARK);
        pen.part(child(f, [s * 0.95 * k, -0.6 * k, 0.9 * k], 0, s * (0.5 + Math.sin(t * 1.4 + seed) * 0.25), s * -0.5), 'box', [s * 0.7 * k, 0, -0.3 * k], [1.5 * k, 0.14 * k, 0.9 * k], look.fin);
      }
      pen.part(child(f, [0, look.tall * 0.5 * k, look.dorsal * k], -0.3, 0, 0), 'box', [0, 0.5 * k, 0], [0.16 * k, 1.2 * k, 1.7 * k], look.fin);
      var g = child(f, [0, 0, -1.7 * k], 0, w * 0.2, 0), T = [1.4, 1.0, 0.6];
      for (var j = 0; j < 3; j++) {
        var len = [2.0, 1.7, 1.2][j] * k;
        pen.part(g, 'box', [0, 0, -len / 2], [T[j] * k, look.tall * (0.84 - j * 0.24) * k, len + 0.1], look.c, o);
        g = child(g, [0, 0, -len], 0, Math.sin(t * look.beat + seed - (j + 1) * 0.8) * 0.3, 0);
      }
      pen.part(child(g, [0, 0, 0], 0.55, 0, 0), 'box', [0, 0.9 * k, -0.6 * k], [0.2 * k, 2.2 * k, 0.9 * k], look.fin);
      pen.part(child(g, [0, 0, 0], -0.55, 0, 0), 'box', [0, -0.9 * k, -0.6 * k], [0.2 * k, 2.2 * k, 0.9 * k], look.fin);
    }
    var PIKE = { c: '#5a8a4a', back: '#3a6238', pale: '#d8dca8', fin: '#c87a3a', tall: 1.5, snout: 2.2, beat: 1.7, dorsal: -2.6, dec: 'icederby_spots' };
    var TROUT = { c: '#6aae7a', back: '#3f8a5a', pale: '#f4c8b8', fin: '#ff9a8a', tall: 2.3, snout: 1.0, beat: 2.3, dorsal: 0.0, dec: 'icederby_spots' };
    var CARP = { c: '#e8782a', back: '#c84a1e', pale: '#ffe0b0', fin: '#ff9a4a', tall: 2.8, snout: 0.9, beat: 1.9, dorsal: 0.2, dec: null };
    var STURGEON = { c: '#6a8078', back: '#44584f', pale: '#dcd8c2', fin: '#4c625e', tall: 1.7, snout: 2.0, beat: 1.1, dorsal: -3.0, dec: 'icederby_hide' };

    /* The lake's big fish: five of them on their rounds outside the glass,
       and small fry in a shoal that parts and closes.  Seen from below, and
       as shapes going under the clear ice. */
    Rigs.register('icederby_fishes', function (spec) {
      var A = spec.area, bed = spec.bed, W = spec.keep_p;
      var east = [(W[0] + 30 + A[1]) / 2 - 1, (A[1] - W[0] - 30) / 2 - 9], west = [(A[0] + W[0] - 14) / 2, (W[0] - 14 - A[0]) / 2 - 8];
      var ROUNDS = [
        { look: STURGEON, L: 27, x: east[0], rx: east[1], z: W[2] - 12, rz: 84, y: -13, sp: 0.040, s: 0 },
        { look: PIKE, L: 17, x: east[0] + 2, rx: east[1] - 5, z: W[2] + 20, rz: 52, y: -17, sp: -0.062, s: 2 },
        { look: CARP, L: 13, x: west[0], rx: west[1], z: W[2] + 54, rz: 30, y: -14, sp: 0.075, s: 1 },
        { look: TROUT, L: 16, x: west[0], rx: west[1], z: W[2] - 62, rz: 44, y: -12, sp: -0.066, s: 4 },
        { look: TROUT, L: 11, x: east[0] - 2, rx: east[1] - 3, z: W[2] - 60, rz: 40, y: -9, sp: 0.09, s: 5 }];
      function at(q, t) {
        var a = t * q.sp + q.s;
        return [q.x + Math.cos(a) * q.rx, q.y + Math.sin(a * 3 + q.s) * 2.6, q.z + Math.sin(a) * q.rz];
      }
      return {
        radius: 150,
        draw: function (pen, t) {
          var e = pen.eye || W;
          if (e[1] > 14) return;
          var under = e[1] < -2, i, k;
          for (i = 0; i < ROUNDS.length; i++) {
            var q = ROUNDS[i], a = at(q, t), d = pen.away(a);
            if (d > (under ? 150 : 70)) continue;
            var b2 = at(q, t + 0.1 * (q.sp > 0 ? 1 : 1));
            var yaw = Math.atan2(b2[0] - a[0], b2[2] - a[2]), pitch = -Math.atan2(b2[1] - a[1], Math.hypot(b2[0] - a[0], b2[2] - a[2]));
            bigFish(pen, child(frame(a, yaw), [0, 0, 0], pitch * 0.8, 0, 0), q.L, q.look, t, q.s * 3);
          }
          if (!under) return;
          for (k = 0; k < 2; k++) {
            var c0 = k ? west[0] : east[0] - 10, s0 = t * 0.13 + k * 2.2;
            var c = [c0 + Math.cos(s0) * 13, -11 + Math.sin(s0 * 2.1) * 3, W[2] + (k ? 34 : -34) + Math.sin(s0) * 17];
            if (pen.away(c) > 100) continue;
            var head = Math.atan2(-Math.sin(s0) * 13, Math.cos(s0) * 17);
            for (i = 0; i < 20; i++) {
              var r = 2.4 + hash(i * 3 + k) * 5.2, an = hash(i * 7 + k) * TAU + Math.sin(t * 0.5 + i) * 0.5;
              var f = frame([c[0] + Math.cos(an) * r, c[1] + (hash(i * 11) - 0.5) * 5 + Math.sin(t * 1.1 + i) * 0.4, c[2] + Math.sin(an) * r], head + Math.sin(t * 0.8 + i) * 0.18);
              pen.part(f, 'box', [0, 0, 0], [0.26, 0.6, 1.4], k ? '#ffd86a' : '#c8f4ff', NEON);
              pen.part(child(f, [0, 0, -0.7], 0, Math.sin(t * 9 + i) * 0.5, 0), 'box', [0, 0, -0.3], [0.12, 0.7, 0.6], k ? '#ff9a4a' : '#6ad8f0');
            }
          }
        }
      };
    });

    /* A cousin of somebody famous.  Every so often she comes up out of the
       dark to the Great Window, has a look in with her head on one side --
       and if anybody is in there, taps. */
    Rigs.register('icederby_cousin', function (spec) {
      var p = spec.p, room = spec.eye_p, CYC = 54, st = { tap: -1, song: -1, eye: 0 };
      return {
        radius: 90,
        update: function (dt, t, ctx) {
          var n = Math.floor(t / CYC), u = t - n * CYC;
          if (u > 2 && u < 2.3 && st.song !== n) { st.song = n; if (ctx.sound && viewerNear(ctx, room, 60)) ctx.sound('ll_icederby_song', p, 1.0); }
          if (u > 13 && u < 13.3 && st.tap !== n) { st.tap = n; if (ctx.sound && viewerNear(ctx, room, 34)) ctx.sound('ll_icederby_tap', p, 1.0); }
        },
        draw: function (pen, t) {
          var e = pen.eye || p, u = t % CYC;
          if (e[1] > 2 || pen.away(p) > 100 || u > 26) return;
          var here = smooth(u / 6) * (1 - smooth((u - 20) / 6));
          var tapping = u > 13 && u < 14.2 ? Math.abs(Math.sin((u - 13) * 9)) * 0.8 : 0;
          var head = [lerp(p[0] + 34, p[0] + 3.6 - tapping, here), lerp(-22, p[1] + Math.sin(t * 0.7) * 1.1, here), p[2] + lerp(26, Math.sin(t * 0.33) * 5.5, here)];
          var root = [p[0] + 40, -25.5, p[2] + 22], mid = [lerp(p[0] + 38, p[0] + 21, here), lerp(-24, -20, here), p[2] + 15];
          var c = '#3aa89a', back = '#24786e', pale = '#c8f4d8', last = root;
          for (var i = 1; i <= 9; i++) {
            var v = i / 9, a = mix3(root, mid, v), b2 = mix3(mid, head, v), q = mix3(a, b2, v), w = 5.0 - v * 2.9;
            q[1] += Math.sin(t * 1.1 - i * 0.7) * 0.5 * (1 - v * 0.6);
            pen.rod(last, q, w, i % 2 ? c : '#33998c', { dec: 'icederby_spots', dw: true }, 'box');
            pen.part(frame([(last[0] + q[0]) / 2, (last[1] + q[1]) / 2 + w * 0.56, (last[2] + q[2]) / 2], 0), 'box', [0, 0, 0], [0.8, 1.1, 0.8], back);
            last = q;
          }
          var f = child(frame(head, -Math.PI / 2), [0, 0, 0], Math.sin(t * 0.9) * 0.08, Math.sin(t * 0.5) * 0.25, Math.sin(t * 0.42) * 0.3);
          pen.part(f, 'box', [0, 0.4, 0], [3.4, 2.8, 3.6], c); pen.part(f, 'box', [0, -0.2, 2.6], [2.6, 1.7, 2.6], c); pen.part(f, 'box', [0, -1.1, 2.3], [2.2, 0.5, 2.8], pale);
          var wink = (t % 5.3) < 0.2;
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 1.3, 1.5, 1.2], [1.2, 1.3, 1.2], c);
            pen.part(f, 'box', [s * 1.3, 1.5, 1.84], [0.9, wink ? 0.14 : 0.9, 0.1], wink ? back : '#fff6c0', wink ? null : NEON);
            if (!wink) pen.part(f, 'box', [s * 1.3 + Math.sin(t * 0.7) * 0.2, 1.45, 1.92], [0.34, 0.5, 0.06], DARK);
            pen.part(f, 'box', [s * 0.6, 0.3, 3.94], [0.3, 0.3, 0.08], back);
            pen.part(child(f, [s * 1.0, 2.0, -0.6], -0.3, 0, s * -0.4), 'box', [0, 0.8, 0], [0.4, 1.6, 0.4], pale);
          }
          pen.part(f, 'box', [0, -0.62, 3.94], [1.7, 0.16, 0.08], back);
        }
      };
    });

    /* The weed: ribbons of it standing off the bottom, all leaning the way
       the water goes. */
    Rigs.register('icederby_weed', function (spec) {
      var pts = spec.points || [], C = ['#1f8a5a', '#2fae6a', '#58c878', '#1a7a68'];
      return {
        radius: 70,
        draw: function (pen, t) {
          var e = pen.eye || spec.p;
          if (e[1] > 12) return;
          for (var i = 0; i < pts.length; i++) {
            if (pen.away(pts[i]) > (e[1] < -2 ? 90 : 40)) continue;
            var f = frame(pts[i], hash(i * 3) * TAU), n = 4 + i % 3, h = 2.4 + hash(i) * 1.1;
            for (var k = 0; k < n; k++) {
              f = child(f, [0, k ? h : 0, 0], Math.sin(t * 0.8 - k * 0.6 + i * 0.4) * 0.13 + 0.05, 0, Math.sin(t * 0.6 - k * 0.5 + i) * 0.1);
              pen.part(f, 'box', [0, h / 2, 0], [1.5 - k * 0.18, h + 0.1, 0.24], C[(i + k) % 4]);
            }
          }
        }
      };
    });

    /* --------------------------------------------- lights, smoke and fire */
    /* Strings of bulbs, strung end to end and swinging a little. */
    Rigs.register('icederby_strings', function (spec) {
      var pts = spec.lines_path || [], C = ['#ffd86a', '#ff6a5a', '#6af0ff', '#8aff9a', '#ff9ad8'];
      return {
        radius: 460,
        draw: function (pen, t) {
          for (var r = 0; r + 1 < pts.length; r += 2) {
            var a = pts[r], b2 = pts[r + 1], mid = mix3(a, b2, 0.5), far = pen.away(mid);
            if (far > 340) continue;
            var len = Math.hypot(b2[0] - a[0], b2[1] - a[1], b2[2] - a[2]), n = Math.max(4, Math.round(len / (far > 160 ? 9 : 4.5))), sag = Math.min(7, len * 0.07), last = a;
            for (var i = 1; i <= n; i++) {
              var u = i / n, bow = Math.sin(u * Math.PI), q = mix3(a, b2, u);
              q[1] -= bow * sag; q[0] += Math.sin(t * 0.9 + r) * 0.3 * bow; q[2] += Math.cos(t * 0.8 + r) * 0.3 * bow;
              if (far < 190) pen.rod(last, q, 0.1, '#1c2434', null, 'box');
              if (i < n) {
                var on = (Math.floor(t * 1.3) + i + r) % 4 !== 0;
                pen.part(frame([q[0], q[1] - 0.42, q[2]], 0), 'box', [0, 0, 0], [0.5, 0.64, 0.5], on ? C[(i + r) % 5] : '#7a7468', on ? NEON : null);
              }
              last = q;
            }
          }
        }
      };
    });

    /* Smoke off every stovepipe, in square puffs, all leaning one way. */
    Rigs.register('icederby_smoke', function (spec) {
      var pts = spec.points || [];
      return {
        radius: 420,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var far = pen.away(pts[i]);
            if (far > 320) continue;
            for (var k = 0; k < (far < 150 ? 5 : 3); k++) {
              var n = far < 150 ? 5 : 3, v = (t * 0.16 + k / n + hash(i)) % 1, s = 0.9 + v * 3.6;
              pen.part(frame([pts[i][0] + v * 6.5 + Math.sin(t * 0.5 + k * 2 + i) * v, pts[i][1] + v * 12, pts[i][2] + v * 2.6], k + v * 1.4), 'box', [0, 0, 0], [s, s, s], '#c8d4ea', { a: 0.42 * (1 - v) * Math.min(1, v * 8) });
            }
          }
        }
      };
    });
    /* Steam: the tub on the roof, the sugar pan, the vats, the plunge. */
    Rigs.register('icederby_steam', function (spec) {
      var pts = spec.points || [];
      return {
        radius: 420,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            if (pen.away(pts[i]) > 130) continue;
            for (var k = 0; k < 5; k++) {
              var v = (t * 0.3 + k / 5 + hash(i * 3)) % 1, s = 0.8 + v * 2.6;
              pen.part(frame([pts[i][0] + Math.sin(k * 2.4 + i) * 1.8 + Math.sin(t * 0.6 + k) * v, pts[i][1] + v * 5, pts[i][2] + Math.cos(k * 3.1 + i) * 1.4], k + t * 0.2), 'box', [0, 0, 0], [s, s * 0.8, s], '#f4faff', { a: 0.24 * (1 - v) });
            }
            for (k = 0; k < 3; k++) {
              var b2 = (t * 1.7 + k / 3 + i * 0.3) % 1, z = 0.2 + b2 * 0.3;
              pen.part(frame([pts[i][0] + Math.sin(k * 2 + Math.floor(t * 1.7 + k / 3 + i * 0.3) * 1.3) * 1.3, pts[i][1] - 0.1 + b2 * 0.2, pts[i][2] + Math.cos(k * 4 + i) * 0.7], 0), 'box', [0, 0, 0], [z, z, z], '#fff6d8', glow(0.8 * (1 - b2)));
            }
          }
        }
      };
    });
    /* Fires in barrels, in the grate, on the totems, on the candles. */
    Rigs.register('icederby_fires', function (spec) {
      var pts = spec.points || [];
      return {
        radius: 420,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], far = pen.away(p);
            if (far > 240) continue;
            for (var k = 0; k < 5; k++) {
              var h = 1.3 + Math.sin(t * 9 + i * 2 + k * 1.9) * 0.45 + (k === 0 ? 0.9 : 0), a = k * 1.26 + i;
              pen.part(frame([p[0] + (k ? Math.cos(a) * 0.55 : 0), p[1] + h / 2, p[2] + (k ? Math.sin(a) * 0.55 : 0)], a + Math.sin(t * 5 + k) * 0.3), 'box', [0, 0, 0], [0.75 - k * 0.05, h, 0.75 - k * 0.05], ['#fff0a0', '#ffc83a', '#ff8a2a', '#ff6a1e', '#ffb03a'][k], glow(0.86));
            }
            if (far > 90) continue;
            for (k = 0; k < 4; k++) {
              var v = (t * 0.6 + k / 4 + i * 0.17) % 1;
              pen.part(frame([p[0] + Math.sin(k * 3 + t) * v, p[1] + 1.4 + v * 6, p[2] + Math.cos(k * 2 + t * 1.2) * v], 0), 'box', [0, 0, 0], [0.16, 0.16, 0.16], '#ffb84a', glow(1 - v));
            }
          }
        }
      };
    });
    /* A pennant on every mast. */
    Rigs.register('icederby_flags', function (spec) {
      var pts = spec.points || [], C = [RED, BLUE, GOLD, '#2fae66', '#ff6fae', '#8a4ad8'];
      return {
        radius: 460,
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], far = pen.away(p);
            if (far > 360) continue;
            var f = frame(p, 0.4 + Math.sin(t * 0.2 + i) * 0.3), n = far < 160 ? 4 : 2;
            for (var k = 0; k < n; k++) {
              f = child(f, [k ? 4.4 / n : 0, 0, 0], 0, Math.sin(t * 5 - k * 1.1 + i) * 0.3, 0);
              pen.part(f, 'box', [2.2 / n, -0.7, 0], [4.4 / n + 0.06, 2.0 * (1 - k / n * 0.6), 0.1], C[i % 6]);
            }
          }
        }
      };
    });

    /* ------------------------------------------------------- the dog yard
       A husky in blocks, ``f`` at its feet facing +z.  mode: 0 curled up
       asleep, 1 sitting (howl 0..1 throws the head back), 2 standing. */
    function husky(pen, f, coat, mode, howl, t, seed, near) {
      var pale = '#f2f6ff';
      if (mode === 0) {
        var br = 1 + Math.sin(t * 1.6 + seed) * 0.03;
        pen.part(f, 'box', [0, 0.75, 0], [2.5, 1.5 * br, 3.2], coat); pen.part(f, 'box', [0, 0.5, 0.4], [2.7, 0.9, 2.2], pale);
        pen.part(f, 'box', [0.7, 0.7, 1.7], [1.2, 1.1, 1.3], coat); pen.part(f, 'box', [-0.1, 0.45, 1.9], [0.9, 0.5, 0.6], pale);
        pen.part(child(f, [-1.0, 0.6, -1.0], 0, 0.6 + Math.sin(t * 0.8 + seed) * 0.1, 0), 'box', [0, 0, 1.1], [0.7, 0.8, 2.4], pale);
        for (var e = -1; e <= 1; e += 2) pen.part(f, 'box', [0.7 + e * 0.4, 1.45, 1.4], [0.34, 0.5, 0.2], coat);
        if (near) for (e = 0; e < 3; e++) { var z = (t * 0.35 + e / 3 + seed) % 1; pen.part(frame([f.p[0] + 0.8 + z * 1.4, f.p[1] + 2.2 + z * 3.4, f.p[2]], 0), 'box', [0, 0, 0], [0.3 + z * 0.4, 0.3 + z * 0.4, 0.1], '#ffffff', { a: 0.7 * (1 - z) }); }
        return;
      }
      var sit = mode === 1, b2 = child(f, [0, sit ? 1.7 : 2.3, 0], sit ? -0.62 : Math.sin(t * 6 + seed) * 0.02, 0, 0);
      pen.part(b2, 'box', [0, 0, 0], [1.6, 1.7, 3.4], coat); pen.part(b2, 'box', [0, -0.5, 0.2], [1.7, 0.9, 3.0], pale); pen.part(b2, 'box', [0, 0.1, 1.5], [1.7, 1.8, 1.0], pale);
      for (var l = 0; l < 4; l++) {
        var lx = l % 2 ? 0.5 : -0.5;
        if (l < 2) pen.part(f, 'box', [lx, sit ? 1.0 : 0.85, sit ? 1.1 : 1.2], [0.46, sit ? 2.0 : 1.7, 0.5], pale);
        else if (sit) pen.part(f, 'box', [lx * 1.5, 0.45, -0.5], [0.6, 0.9, 1.7], coat);
        else pen.part(f, 'box', [lx, 0.85, -1.2], [0.46, 1.7, 0.5], pale);
      }
      var wag = Math.sin(t * (howl > 0.1 ? 3 : 11) + seed) * 0.5;
      pen.part(child(b2, [0, 0.7, -1.7], sit ? 1.3 : 0.5, wag, 0), 'box', [0, 0.5, -0.8], [0.7, 0.8, 2.0], coat);
      var n = child(f, [0, sit ? 3.0 : 3.0, 1.5], -howl * 1.0 + (sit ? 0 : Math.sin(t * 0.9 + seed) * 0.1), Math.sin(t * 0.6 + seed) * 0.5 * (1 - howl), 0);
      pen.part(n, 'box', [0, 0.5, 0.2], [1.3, 1.3, 1.3], coat); pen.part(n, 'box', [0, 0.3, 0.9], [1.1, 0.9, 0.3], pale);
      pen.part(n, 'box', [0, 0.2, 1.3], [0.66, 0.6, 1.0], pale); pen.part(n, 'box', [0, 0.42, 1.84], [0.3, 0.24, 0.16], DARK);
      if (howl > 0.1) pen.part(n, 'box', [0, -0.16, 1.24], [0.5, 0.3, 0.8], '#7a2a30');
      for (var s = -1; s <= 1; s += 2) { pen.part(n, 'box', [s * 0.42, 1.36, 0.0], [0.34, 0.7, 0.26], coat); pen.part(n, 'box', [s * 0.34, 0.66, 0.9], [0.22, 0.22, 0.1], '#8ae0ff', NEON); }
      pen.part(b2, 'box', [0, 0.6, 1.2], [1.76, 0.3, 0.4], RED);
    }
    /* Six dogs: they sleep, get up and stretch, sit and look -- and sing,
       all together, at the lights in the sky and when a wave comes. */
    Rigs.register('icederby_dogs', function (spec, ctx) {
      var pts = spec.points || [], c = spec.p, st = { wave: -100, heard: -1 }, COAT = ['#5a6a80', '#3a4458', '#8a6a4a', '#6a7a92', '#2f3850', '#a8805a'];
      return {
        radius: 70, blocks: true,
        event: function (kind) { if (kind === 'wave' || kind === 'lure') st.wave = Rigs.clock(); },
        update: function (dt, t, cx) {
          var n = Math.floor(t / 47), u = t - n * 47, sing = u > 1 && u < 1.3;
          if ((sing && st.heard !== n) || (t - st.wave > 0.6 && t - st.wave < 0.9 && st.heard !== st.wave)) {
            st.heard = sing ? n : st.wave;
            if (cx.sound && viewerNear(cx, c, 150)) { cx.sound('ll_icederby_howl', c, 0.9); }
          }
        },
        draw: function (pen, t) {
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], far = pen.away(p);
            if (far > 220) continue;
            var slot = Math.floor(t / 13 + hash(i) * 4), mood = hash(slot * 3.7 + i * 1.3);
            var singing = Math.max(smooth(1 - Math.abs((t % 47) - 3.2) / 2.6), t - st.wave < 7 ? smooth((t - st.wave) * 2) * smooth((7 - t + st.wave)) : 0);
            var mode = singing > 0.05 ? 1 : (mood < 0.42 ? 0 : (mood < 0.7 ? 1 : 2));
            var home = p[2] < c[2] ? 0 : Math.PI, yaw = home + (hash(slot + i * 5) - 0.5) * 1.6;
            var f = frame([p[0] + (hash(i * 8 + slot) - 0.5) * 2, p[1], p[2] + (hash(i * 6 + slot) - 0.5) * 2], yaw);
            husky(pen, f, COAT[i % 6], mode, mode === 1 ? singing : 0, t, i * 2.1, far < 60);
            if (far < 120) pen.rod([p[0], p[1] + 1.6, p[2]], [p[0], 6.1, c[2]], 0.1, '#c8b080', null, 'box');
          }
        }
      };
    });

    /* The chairlift: a cable up one side of the pylons and down the other,
       chairs going round with nobody working it, a few people still on. */
    Rigs.register('icederby_lift', function (spec) {
      var top = spec.cable_path || [], OFF = 3.6, legs = [], L = 0, i;
      for (i = 0; i + 1 < top.length; i++) { var d = Math.hypot(top[i + 1][0] - top[i][0], top[i + 1][1] - top[i][1], top[i + 1][2] - top[i][2]); legs.push([L, d]); L += d; }
      function at(s) {
        for (var k = 0; k < legs.length; k++) if (s <= legs[k][0] + legs[k][1] || k === legs.length - 1) {
          var u = clamp((s - legs[k][0]) / legs[k][1], 0, 1), q = mix3(top[k], top[k + 1], u);
          q[1] -= Math.sin(u * Math.PI) * legs[k][1] * 0.03;
          return [q, Math.atan2(top[k + 1][0] - top[k][0], top[k + 1][2] - top[k][2])];
        }
      }
      return {
        radius: 130,
        draw: function (pen, t) {
          var k, s, o = { a: 1 };
          for (k = 0; k < legs.length; k++) for (s = -1; s <= 1; s += 2) {
            var last = null;
            for (i = 0; i <= 4; i++) {
              var q = at(legs[k][0] + legs[k][1] * i / 4), n = [Math.cos(q[1]) * OFF * s, 0, -Math.sin(q[1]) * OFF * s], w = [q[0][0] + n[0], q[0][1] + 0.7, q[0][2] + n[2]];
              if (last) pen.rod(last, w, 0.2, '#1c2434', o, 'box');
              last = w;
            }
          }
          var N = 14, run = t * 5.2;
          for (i = 0; i < N; i++) {
            s = (run + i * 2 * L / N) % (2 * L);
            var up = s < L, g = at(up ? s : 2 * L - s), m = up ? 1 : -1;
            var f = child(frame([g[0][0] + Math.cos(g[1]) * OFF * m, g[0][1] + 0.6, g[0][2] - Math.sin(g[1]) * OFF * m], g[1] + (up ? 0 : Math.PI)), [0, 0, 0], Math.sin(t * 1.1 + i * 2) * 0.05, 0, Math.sin(t * 0.9 + i) * 0.05);
            pen.part(f, 'box', [0, -2.2, 0], [0.2, 4.6, 0.2], STEEL, METAL);
            pen.part(f, 'box', [0, -4.9, 0.3], [4.2, 0.3, 1.8], i % 2 ? RED : BLUE); pen.part(f, 'box', [0, -3.9, -0.6], [4.2, 1.8, 0.24], i % 2 ? RED : BLUE);
            if (i % 5 === 1 && pen.away(f.p) < 170 && global.LastLightFolk) {
              // whoever was on it when it all began
              var F = global.LastLightFolk;
              F.person(pen, child(f, [0.9, -6.6, 0.0], 0, 0, 0), { sit: 'chair', seat: 1.7, t: t, hat: 'beanie', hatColour: i > 6 ? '#ffce3a' : '#2fae66', kit: ['scarf'],
                                                                      nod: 0.2 + Math.sin(t * 0.7 + i) * 0.1, turn: Math.sin(t * 0.4 + i) * 0.6, la: -0.9, ra: -0.9 });
              for (var z = -1; z <= 1; z += 2) pen.part(f, 'box', [0.9 + z * 0.5, -6.9, 1.8], [0.3, 0.12, 4.6], '#ff8a2a');
            }
          }
          for (k = 0; k < top.length; k += top.length - 1) for (s = 0; s < 2; s++) pen.part(child(frame([top[k][0], top[k][1] + 0.6, top[k][2]], 0), [0, 0, 0], 0, t * 1.4 + s * Math.PI / 2, 0), 'box', [0, 0, 0], [7.4, 0.3, 0.7], STEEL, METAL);
        }
      };
    });

    /* The Drop: every so often a toboggan with three aboard comes over the
       lip of the tower, arms in the air, and goes straight into the splat;
       a burst of snow, three pairs of legs. */
    Rigs.register('icederby_toboggan', function (spec) {
      var a = spec.from_p, b2 = spec.to_p, sp = spec.splat_p, CYC = 31, RUN = 5.4, st = { go: -1, hit: -1 };
      var pitch = Math.atan2(a[1] - b2[1], a[2] - b2[2]);
      function at(u) {
        var k = clamp(u / RUN, 0, 1); k = k * k * 0.72 + k * 0.28;
        return [a[0], a[1] + (b2[1] - a[1]) * k + 0.9, a[2] + (b2[2] - a[2]) * k];
      }
      return {
        radius: 130,
        update: function (dt, t, ctx) {
          var n = Math.floor(t / CYC), u = t - n * CYC;
          if (u > 0.1 && u < 0.5 && st.go !== n) { st.go = n; if (ctx.sound && viewerNear(ctx, spec.p, 150)) ctx.sound('ll_icederby_whoosh', at(2), 1.0); }
          if (u > RUN + 0.6 && u < RUN + 0.9 && st.hit !== n) { st.hit = n; if (ctx.sound && viewerNear(ctx, sp, 130)) ctx.sound('ll_icederby_thud', sp, 1.0); }
        },
        draw: function (pen, t) {
          var u = t % CYC, F = global.LastLightFolk, M = global.Mannequin, k;
          var HAT = ['#ffce3a', '#ff6fae', '#4af2ff'];
          if (u < RUN + 0.7) {
            var p = u < RUN ? at(u) : [b2[0], b2[1] + 0.9 + (sp[1] - b2[1]) * (u - RUN) / 0.7 * 0.6, lerp(b2[2], sp[2] + 4, (u - RUN) / 0.7)];
            var f = child(frame(p, Math.PI), [0, 0, 0], u < RUN ? pitch : -0.1, 0, Math.sin(t * 9) * 0.03);
            pen.part(f, 'box', [0, 0, 0], [3.0, 0.3, 11.0], '#c8783a'); pen.part(child(f, [0, 0.1, 5.4], -0.9, 0, 0), 'box', [0, 0, 0.8], [3.0, 0.3, 1.9], '#c8783a');
            for (k = 0; k < 3 && F && M; k++) {
              F.person(pen, child(f, [0, 0.1, 2.6 - k * 3.1], 0, 0, 0), { sit: 'ground', t: t, hat: 'beanie', hatColour: HAT[k], kit: ['scarf'], la: -2.7 + Math.sin(t * 11 + k) * 0.3, ra: -2.7 + Math.cos(t * 10 + k) * 0.3, lx: 0.3, rx: 0.3, lean: -0.15 });
            }
            for (k = 0; k < 7; k++) { var v = (t * 3 + k / 7) % 1; pen.part(frame([p[0] + (k % 2 ? 2 : -2) * (1 + v), p[1] + v * 1.6, p[2] + 5 + v * 7], k), 'box', [0, 0, 0], [0.7 + v, 0.7 + v, 0.7 + v], '#ffffff', { a: 0.6 * (1 - v) }); }
          }
          var h = u - RUN - 0.6;
          if (h > 0 && h < 1.6) for (k = 0; k < 16; k++) {
            var an = k / 16 * TAU, r = (5 + hash(k) * 8) * h, y = sp[1] + (8 + hash(k * 3) * 9) * h - 13 * h * h, s = 1.6 - h * 0.7;
            pen.part(frame([sp[0] + Math.cos(an) * r, Math.max(0.4, y), sp[2] + Math.sin(an) * r], k + h * 4), 'box', [0, 0, 0], [s, s, s], SNOW);
          }
          if (h > 0 && h < 17) for (k = 0; k < 3; k++) {
            // three pairs of legs, going
            var g = frame([sp[0] - 4 + k * 4, sp[1] - 0.9 - smooth((h - 15) / 2) * 3, sp[2] + (k === 1 ? 0 : 2)], k * 0.7);
            for (var l = -1; l <= 1; l += 2) {
              var lf = child(g, [l * 0.55, 0, 0], Math.sin(t * (6 - k) + l + k) * 0.5 * (h < 12 ? 1 : 0.2), 0, l * 0.18);
              pen.part(lf, 'box', [0, 1.1, 0], [0.9, 2.4, 0.9], ['#2a6ae0', '#c8382e', '#2fae66'][k]); pen.part(lf, 'box', [0, 2.5, 0.3], [1.0, 0.6, 1.5], DARK);
            }
          }
        }
      };
    });

    /* ---------------------------------------------------------- the town
       The Golden Minnow, swimming on its stand over the casino in a ring of
       bulbs that chase each other round it. */
    Rigs.register('icederby_minnow', function (spec) {
      var p = spec.p;
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = child(frame([p[0], p[1] + Math.sin(t * 1.6) * 0.35, p[2]], Math.PI / 2 + Math.sin(t * 0.7) * 0.18), [0, 0, 0], Math.sin(t * 1.6 + 1) * 0.06, 0, 0);
          var G = '#ffc02a', H = '#ff9a1e', o = NEON;
          pen.part(f, 'box', [0, 0, 1.6], [2.2, 3.8, 4.6], G, o); pen.part(f, 'box', [0, 0.2, 4.6], [1.9, 2.8, 2.0], G, o); pen.part(f, 'box', [0, 0.1, 6.0], [1.4, 1.5, 1.0], H, o);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 1.0, 0.7, 4.8], [0.2, 1.1, 1.1], '#ffffff', o); pen.part(f, 'box', [s * 1.12, 0.7, 5.0], [0.1, 0.5, 0.5], DARK);
            pen.part(child(f, [s * 1.1, -0.6, 2.2], 0, s * (0.5 + Math.sin(t * 5) * 0.4), 0), 'box', [s * 0.9, 0, -0.4], [2.0, 0.2, 1.3], H, o);
            for (var k = 0; k < 4; k++) pen.part(f, 'box', [s * 1.13, 1.0 - (k % 2) * 1.6, 2.8 - k * 0.9], [0.06, 0.7, 0.7], '#ffe07a', o);
          }
          pen.part(f, 'box', [0, 2.3, 1.2], [0.4, 1.3, 2.8], H, o);
          var g = child(f, [0, 0, -0.7], 0, Math.sin(t * 5) * 0.2, 0);
          pen.part(g, 'box', [0, 0, -1.1], [1.7, 2.6, 2.4], G, o);
          g = child(g, [0, 0, -2.2], 0, Math.sin(t * 5 - 0.9) * 0.3, 0);
          pen.part(g, 'box', [0, 0, -0.8], [1.1, 1.5, 1.8], G, o);
          g = child(g, [0, 0, -1.6], 0, Math.sin(t * 5 - 1.8) * 0.4, 0);
          pen.part(child(g, [0, 0, 0], 0.6, 0, 0), 'box', [0, 1.0, -0.8], [0.3, 2.6, 1.2], H, o); pen.part(child(g, [0, 0, 0], -0.6, 0, 0), 'box', [0, -1.0, -0.8], [0.3, 2.6, 1.2], H, o);
          var far = pen.away(p) > 170, n = far ? 14 : 28;
          for (var i = 0; i < n; i++) {
            var a = i / n * TAU, on = (i + Math.floor(t * 9)) % 4 < 2;
            pen.part(frame([p[0] + Math.cos(a) * 9.4, p[1] + Math.sin(a) * 4.6, p[2] - 0.6], 0), 'box', [0, 0, 0], [0.55, 0.55, 0.55], on ? '#fff0a8' : '#8a6a2a', on ? o : null);
          }
        }
      };
    });

    /* St. Elmo's bell, which tolls for every wave; and the weather-fish. */
    Rigs.register('icederby_bell', function (spec) {
      var p = spec.p, v = spec.vane_p, st = { at: -100, n: 0 };
      return {
        radius: 60,
        event: function (kind) { if (kind === 'wave' || kind === 'wipe') { st.at = Rigs.clock(); st.n = 0; } },
        update: function (dt, t, ctx) {
          var u = t - st.at, k = Math.floor(u / 1.35);
          if (u >= 0 && k < 6 && k >= st.n) { st.n = k + 1; if (ctx.sound) ctx.sound('ll_icederby_bell', p, 0.9); }
        },
        draw: function (pen, t) {
          var u = t - st.at, go = u >= 0 && u < 11 ? Math.min(1, (11 - u) / 3) : 0, sw = Math.sin(u * TAU / 2.7) * 0.75 * go + Math.sin(t * 0.8) * 0.04;
          pen.part(frame(p, 0), 'box', [0, 0.3, 0], [7.6, 0.6, 0.6], '#5a3a22');
          var f = child(frame(p, 0), [0, 0, 0], sw, 0, 0), B = '#e2a83a';
          pen.part(f, 'box', [0, -0.5, 0], [1.4, 1.0, 1.4], B, METAL); pen.part(f, 'box', [0, -1.7, 0], [2.4, 1.6, 2.4], B, METAL);
          pen.part(f, 'box', [0, -2.9, 0], [3.1, 1.0, 3.1], B, METAL); pen.part(f, 'box', [0, -3.6, 0], [3.7, 0.5, 3.7], '#c88a24', METAL);
          pen.part(child(f, [0, -2.0, 0], -sw * 0.8, 0, 0), 'box', [0, -1.6, 0], [0.7, 0.9, 0.7], DARK);
          var g = frame(v, wander(t * 0.12, 3) * 2.4);
          pen.part(g, 'box', [0, 0, 0], [0.24, 1.1, 2.4], GOLD, METAL); pen.part(child(g, [0, 0, -1.2], 0, 0, 0), 'box', [0, 0, -0.5], [0.2, 1.6, 0.8], GOLD, METAL); pen.part(g, 'box', [0, 0, 1.5], [0.2, 0.6, 0.8], GOLD, METAL);
        }
      };
    });

    /* The barber's pole, stripes climbing for ever. */
    Rigs.register('icederby_pole', function (spec) {
      var p = spec.p, C = [RED, WHITE, BLUE, WHITE];
      return {
        radius: 30,
        draw: function (pen, t) {
          var f = frame(p, 0), H = 6.6, n = 8, h = H / n, run = t * 0.9;
          for (var i = 0; i <= n; i++) {
            var y = ((i + run) % (n + 1)) * h - H / 2 - h / 2, lo = Math.max(-H / 2, y - h / 2), hi = Math.min(H / 2, y + h / 2);
            if (hi - lo < 0.02) continue;
            pen.part(f, 'box', [0, (lo + hi) / 2, 0], [1.3, hi - lo, 1.3], C[((i % 4) + 4) % 4], glow(1));
          }
          pen.part(f, 'box', [0, 4.1, 0], [1.2, 0.8, 1.2], '#fff2c0', NEON);
        }
      };
    });

    /* The floor of the Dancing Cod: tiles that change on the beat, a ball of
       mirrors with its spots going round the walls, two records. */
    Rigs.register('icederby_dance', function (spec) {
      var A = spec.area, y = spec.p[1], ceil = spec.ceil, cx = (A[0] + A[1]) / 2, cz = (A[2] + A[3]) / 2, C = [PINK, CYAN, AMBER, GREEN, '#a87aff', '#ff6a4a'];
      return {
        radius: 30,
        draw: function (pen, t) {
          if (pen.away([cx, y, cz]) > 100) return;
          var beat = Math.floor(t * 2.1), nx = 6, nz = 5, w = (A[1] - A[0]) / nx, d = (A[3] - A[2]) / nz, i, j;
          for (i = 0; i < nx; i++) for (j = 0; j < nz; j++) {
            var k = Math.floor(hash(i * 13 + j * 7 + beat * 3.3) * 7), lit = k < 6;
            pen.part(frame([A[0] + (i + 0.5) * w, y + 0.16, A[2] + (j + 0.5) * d], 0), 'box', [0, 0, 0], [w - 0.3, 0.06, d - 0.3], lit ? C[k] : '#241c40', lit ? glow(0.86) : null);
          }
          var b2 = frame([cx, ceil - 2.7, cz], t * 0.9);
          pen.part(frame([cx, ceil - 0.8, cz], 0), 'box', [0, 0, 0], [0.16, 1.6, 0.16], DARK);
          pen.part(b2, 'box', [0, 0, 0], [2.0, 2.0, 2.0], '#dfe8f6', METAL); pen.part(child(b2, [0, 0, 0], 0.78, 0.78, 0), 'box', [0, 0, 0], [2.0, 2.0, 2.0], '#c4d2ea', METAL);
          pen.part(child(b2, [0, 0, 0], 0, 0.78, 0.78), 'box', [0, 0, 0], [2.0, 2.0, 2.0], '#eef4ff', METAL);
          for (i = 0; i < 26; i++) {
            var a = i / 26 * TAU + t * 0.9, el = (hash(i) - 0.35) * 0.9, dx = Math.cos(a), dz = Math.sin(a);
            var r = Math.min(Math.abs((dx > 0 ? A[1] + 2.0 - cx : cx - A[0] + 2.0) / (dx || 1e-3)), Math.abs((dz > 0 ? A[3] + 2.0 - cz : cz - A[2] + 4.0) / (dz || 1e-3)));
            var hy = clamp(ceil - 2.7 - el * r, y + 0.3, ceil - 0.2);
            pen.part(frame([cx + dx * r, hy, cz + dz * r], -a), 'box', [0, 0, 0], [0.12, 0.6, 0.6], C[i % 6], glow(0.9));
          }
          for (i = -1; i <= 1; i += 2) pen.part(child(frame([cx + i * 2.4, y + 4.46, A[2] - 2.4], t * 3.4 * i), [0, 0, 0], 0, 0, 0), 'box', [0, 0, 0], [1.5, 0.08, 0.3], i > 0 ? PINK : CYAN, NEON);
        }
      };
    });

    /* His Worship: a walleye in a top hat, going up and down his tank.  The
       red telephone's cord goes to the hole; it rings; nobody dares. */
    Rigs.register('icederby_mayor', function (spec) {
      var p = spec.p, ph = spec.phone_p, hole = spec.hole_p, CYC = 38, st = { rang: -1 };
      return {
        radius: 30,
        update: function (dt, t, ctx) {
          var n = Math.floor(t / CYC), u = t - n * CYC;
          if (u < 0.3 && st.rang !== n) { st.rang = n; if (ctx.sound && viewerNear(ctx, ph, 60)) ctx.sound('ll_icederby_phone', ph, 0.8); }
        },
        draw: function (pen, t) {
          if (pen.away(p) > 150) return;
          var u = t % 9, dir = u < 4.5 ? 1 : -1, x = (u < 4.5 ? u / 4.5 : 2 - u / 4.5) * 1.5 - 0.75, turn = smooth(Math.min(u % 4.5, 4.5 - u % 4.5) * 3);
          var f = child(frame([p[0] + x, p[1] - 0.1 + Math.sin(t * 1.7) * 0.14, p[2]], dir * Math.PI / 2 * turn + (1 - turn) * Math.PI), [0, 0, 0], 0, 0, 0);
          pen.part(f, 'box', [0, 0, 0], [0.5, 0.8, 1.2], '#a8a04a'); pen.part(f, 'box', [0, -0.3, 0.1], [0.44, 0.3, 1.1], '#f4eec8'); pen.part(f, 'box', [0, 0.02, 0.8], [0.42, 0.6, 0.5], '#a8a04a');
          for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 0.24, 0.12, 0.8], [0.06, 0.3, 0.3], '#ffffff', NEON); pen.part(f, 'box', [s * 0.28, 0.12, 0.84], [0.04, 0.14, 0.14], DARK); }
          pen.part(child(f, [0, 0, -0.6], 0, Math.sin(t * 7) * 0.5, 0), 'box', [0, 0, -0.35], [0.1, 0.8, 0.6], '#7a7434');
          pen.part(f, 'box', [0, 0.46, 0.6], [0.9, 0.08, 0.9], DARK); pen.part(f, 'box', [0, 0.78, 0.6], [0.6, 0.6, 0.6], DARK); pen.part(f, 'box', [0, 0.58, 0.6], [0.64, 0.14, 0.64], RED);
          for (var k = 0; k < 3; k++) { var v = (t * 0.6 + k / 3) % 1; pen.part(f, 'box', [0.1, 0.1 + v * 1.0, 1.1], [0.12, 0.12, 0.12], '#dffcff', glow(0.8 * (1 - v))); }
          // the receiver, jumping on its hook while it rings
          var r = t % CYC, ring = r < 0.45 || (r > 0.62 && r < 1.05);
          pen.part(child(frame(ph, 0), [0, ring ? 0.3 + Math.abs(Math.sin(t * 40)) * 0.14 : 0.3, 0], 0, 0, ring ? Math.sin(t * 50) * 0.16 : 0), 'box', [0, 0, 0], [2.3, 0.36, 0.6], '#ff3a2e', ring ? NEON : null);
          var last = [ph[0] - 1.0, ph[1] - 0.3, ph[2]], edge = [ph[0] - 2.6, ph[1] - 0.4, ph[2] - 0.2];
          for (k = 1; k <= 9; k++) {
            var w = k / 9, q = w < 0.25 ? mix3(last, edge, 1) : mix3(edge, hole, (w - 0.25) / 0.75);
            if (w >= 0.25) q[1] = lerp(edge[1], hole[1], Math.pow((w - 0.25) / 0.75, 0.45)) + 0.1;
            pen.rod(last, q, 0.16, '#e8221e', null, 'box');
            last = q;
          }
          for (k = 0; k < 3; k++) { v = (t * 0.8 + k / 3) % 1; pen.part(frame([hole[0] + Math.sin(k * 3) * 0.6, hole[1] + 0.4 + v * 0.6, hole[2] + Math.cos(k * 3) * 0.6], 0), 'box', [0, 0, 0], [0.3, 0.3, 0.3], '#c8ffee', glow(1 - v)); }
        }
      };
    });

    /* The mast of WORM 98.6: three red lamps, and the station going out. */
    Rigs.register('icederby_mast', function (spec) {
      var p = spec.p;
      return {
        radius: 60,
        draw: function (pen, t) {
          for (var k = 0; k < 3; k++) {
            var on = Math.sin(t * 2.2 - k * 0.8) > 0.2;
            pen.part(frame([p[0], p[1] - k * 13, p[2]], 0), 'box', [0, 0, 0], [1.3, 1.3, 1.3], on ? '#ff3a2a' : '#6a1a14', on ? NEON : null);
          }
          for (k = 0; k < 3; k++) {
            var v = (t * 0.45 + k / 3) % 1, r = 1 + v * 11, o = glow(0.5 * (1 - v)), f = child(frame(p, 0), [0, 0, 0], 0, Math.PI / 4, 0), w = 0.24;
            pen.part(f, 'box', [0, 0, r], [r * 2, w, w], CYAN, o); pen.part(f, 'box', [0, 0, -r], [r * 2, w, w], CYAN, o); pen.part(f, 'box', [r, 0, 0], [w, w, r * 2], CYAN, o); pen.part(f, 'box', [-r, 0, 0], [w, w, r * 2], CYAN, o);
          }
        }
      };
    });

    /* The belt at Raw Deal: twelve plates round a square counter, for ever. */
    Rigs.register('icederby_sushi', function (spec) {
      var p = spec.p, hx = 5.2, hz = 3.0, L = 4 * (hx + hz), C = [WHITE, '#ffce3a', '#ff8a7a', '#8ad8f0'];
      return {
        radius: 24,
        draw: function (pen, t) {
          if (pen.away(p) > 110) return;
          for (var i = 0; i < 12; i++) {
            var s = (t * 1.6 + i * L / 12) % L, x, z;
            if (s < 2 * hx) { x = -hx + s; z = -hz; } else if (s < 2 * hx + 2 * hz) { x = hx; z = -hz + s - 2 * hx; }
            else if (s < 4 * hx + 2 * hz) { x = hx - (s - 2 * hx - 2 * hz); z = hz; } else { x = -hx; z = hz - (s - 4 * hx - 2 * hz); }
            var f = frame([p[0] + x, p[1] + 0.08, p[2] + z], t * 0.3 + i);
            pen.part(f, 'box', [0, 0.06, 0], [1.2, 0.12, 1.2], C[i % 4]);
            if (i % 5 === 4) { pen.part(f, 'box', [0, 0.5, 0], [0.8, 0.8, 0.8], '#ff7a4a'); pen.part(f, 'box', [0.2, 0.66, 0.42], [0.2, 0.2, 0.06], DARK); pen.part(f, 'box', [-0.2, 0.66, 0.42], [0.2, 0.2, 0.06], DARK); }
            else { pen.part(f, 'box', [0, 0.26, 0], [0.8, 0.3, 0.44], '#fffaf0'); pen.part(f, 'box', [0, 0.48, 0], [0.9, 0.16, 0.5], i % 2 ? '#ff7a5a' : '#ffb03a'); }
          }
        }
      };
    });

    /* On the roof of the shack that says NO FISHING: a man, fishing.  Now
       and then he gets something.  It is always the other boot. */
    Rigs.register('icederby_angler', function (spec) {
      var p = spec.p, CYC = 26;
      return {
        radius: 40,
        draw: function (pen, t) {
          var F = global.LastLightFolk;
          if (pen.away(p) > 190 || !F) return;
          var u = t % CYC, haul = smooth((u - 18) / 1.4) * (1 - smooth((u - 23.4) / 1.4)), bob = Math.sin(t * 1.4) * 0.1;
          var f = frame(p, 0), tip = null;
          F.person(pen, child(f, [0, -1.5, 0], 0, 0, 0), {
            sit: 'chair', seat: 1.0, t: t, hat: 'beanie', hatColour: '#2fae66', kit: ['scarf'], nod: 0.32 - haul * 0.5, turn: Math.sin(t * 0.3) * 0.2,
            aimR: [-0.5, 1.2 + haul * 0.7, 1.5], aimL: [0.6, 1.0, 1.5], lean: 0.1 - haul * 0.25,
            hold: function (pen2, h) { var g = child(h, [0, 0, 0], -0.32 - haul * 0.55 + bob * 0.2, 0, 0); pen2.part(g, 'box', [0, 0, 2.6], [0.12, 0.12, 6.0], '#8a4a22'); tip = point(g, [0, 0, 5.6]); }
          });
          tip = tip || point(f, [0, 2.4, 6]);
          var end = [tip[0], lerp(0.5, tip[1] - 2.4, haul), lerp(p[2] + 4.0, tip[2], haul)];
          pen.rod(tip, end, 0.05, '#f2f6ff', null, 'box');
          if (haul > 0.05) { var b2 = child(frame(end, Math.sin(t * 2) * 0.8), [0, 0, 0], 0, 0, Math.sin(t * 3) * 0.2); pen.part(b2, 'box', [0, -0.9, 0], [0.7, 1.6, 0.8], '#6a3a1e'); pen.part(b2, 'box', [0, -1.6, 0.4], [0.7, 0.6, 1.5], '#6a3a1e'); }
          else pen.part(frame([end[0], 0.62 + bob, end[2]], 0), 'box', [0, 0, 0], [0.4, 0.4, 0.4], '#ff4a3a', NEON);
        }
      };
    });

    /* The lighthouse (in case of boats). */
    Rigs.register('icederby_lighthouse', function (spec) {
      var p = spec.p;
      return {
        radius: 120,
        draw: function (pen, t) {
          var a = t * 0.55;
          for (var k = 0; k < 2; k++) {
            var y = a + k * Math.PI, e = [p[0] + Math.sin(y) * 120, p[1] - 8, p[2] + Math.cos(y) * 120], m = mix3(p, e, 0.45);
            pen.rod(p, e, 7.0, '#fff2b8', glow(0.05), 'box'); pen.rod(p, m, 4.0, '#fff6cc', glow(0.09), 'box'); pen.rod(p, mix3(p, e, 0.16), 2.4, '#fffbe4', glow(0.2), 'box');
          }
          pen.part(frame(p, a), 'box', [0, 0, 0], [1.2, 3.2, 4.2], '#fffbe0', NEON);
        }
      };
    });

    /* The traffic light at Perch and Auger, on its cable. */
    Rigs.register('icederby_traffic', function (spec) {
      var p = spec.p, ends = spec.posts_path, st = { wave: -100 };
      return {
        radius: 40,
        event: function (kind) { if (kind === 'wave') st.wave = Rigs.clock(); },
        draw: function (pen, t) {
          if (pen.away(p) > 260) return;
          for (var i = 0; i < 2; i++) { pen.part(frame([ends[i][0], ends[i][1] / 2, ends[i][2]], 0), 'box', [0, 0, 0], [0.7, ends[i][1], 0.7], '#2c3a58'); pen.rod(ends[i], [p[0], p[1] + 0.4, p[2]], 0.14, '#1c2434', null, 'box'); }
          var f = child(frame(p, 0), [0, 0.2, 0], Math.sin(t * 1.1) * 0.07, Math.PI / 4 * 0, Math.sin(t * 0.8) * 0.06);
          pen.part(f, 'box', [0, -2.2, 0], [1.9, 4.6, 1.9], '#e8b02a'); pen.part(f, 'box', [0, 0.3, 0], [2.4, 0.4, 2.4], SNOW);
          var alarm = t - st.wave < 9, c = t % 14, on = alarm ? (Math.floor(t * 5) % 2 ? 0 : 9) : (c < 6 ? 2 : (c < 7.6 ? 1 : 0));
          for (var s = 0; s < 4; s++) for (var k = 0; k < 3; k++) {
            pen.part(child(f, [0, 0, 0], 0, s * Math.PI / 2, 0), 'box', [0, -0.8 - k * 1.4, 0.98], [1.0, 1.0, 0.1], on === k ? ['#ff3a2a', '#ffc02a', '#3aff7a'][k] : ['#4a1a18', '#4a3a14', '#143a22'][k], on === k ? NEON : null);
          }
        }
      };
    });

    /* The sign on the lodge's roof: a fish in tubes, jumping. */
    Rigs.register('icederby_neonfish', function (spec) {
      var p = spec.p;
      return {
        radius: 30,
        draw: function (pen, t) {
          var k = Math.floor(t * 2.2) % 4, P = [[-6, 0.0, 0.6], [-2.4, 3.2, 0.25], [2.4, 3.2, -0.25], [6, 0.0, -0.6]];
          for (var x = -1; x <= 1; x += 2) pen.part(frame([p[0] + x * 8.0, p[1] - 1.4, p[2]], 0), 'box', [0, 0, 0], [0.4, 8.6, 0.4], '#3a4458', METAL);
          pen.part(frame([p[0], p[1] - 1.8, p[2]], 0), 'box', [0, 0, 0], [16.4, 0.3, 0.3], '#3a4458', METAL);
          for (var i = 0; i < 4; i++) {
            var on = i === k, f = child(frame([p[0] + P[i][0], p[1] + P[i][1], p[2]], 0), [0, 0, 0], 0, 0, P[i][2]), o = glow(on ? 1 : 0.13), c = [CYAN, PINK, AMBER, GREEN][i];
            pen.part(f, 'box', [0, 0.8, 0], [3.0, 0.26, 0.26], c, o); pen.part(f, 'box', [0, -0.8, 0], [3.0, 0.26, 0.26], c, o);
            pen.part(child(f, [1.9, 0, 0], 0, 0, 0.8), 'box', [0, 0.46, 0], [1.2, 0.26, 0.26], c, o); pen.part(child(f, [1.9, 0, 0], 0, 0, -0.8), 'box', [0, -0.46, 0], [1.2, 0.26, 0.26], c, o);
            pen.part(child(f, [-2.0, 0, 0], 0, 0, 0.7), 'box', [0, 0, 0], [2.2, 0.26, 0.26], c, o); pen.part(child(f, [-2.0, 0, 0], 0, 0, -0.7), 'box', [0, 0, 0], [2.2, 0.26, 0.26], c, o);
            pen.part(f, 'box', [1.4, 0.24, 0], [0.36, 0.36, 0.3], '#ffffff', o);
          }
          for (i = 0; i < 5; i++) pen.part(frame([p[0] - 6 + i * 3, p[1] - 1.5 + Math.sin(t * 3 + i) * 0.16, p[2]], 0), 'box', [0, 0, 0], [2.2, 0.24, 0.24], '#3a8aff', NEON);
        }
      };
    });

    /* The county plough's beacon. */
    Rigs.register('icederby_beacon', function (spec) {
      var p = spec.p;
      return {
        radius: 40,
        draw: function (pen, t) {
          if (pen.away(p) > 240) return;
          var a = t * 3.2;
          pen.part(frame(p, a), 'box', [0, 0.5, 0], [1.2, 1.0, 1.2], '#ffa020', NEON);
          for (var k = 0; k < 2; k++) pen.rod([p[0], p[1] + 0.5, p[2]], [p[0] + Math.sin(a + k * Math.PI) * 26, p[1] - 2, p[2] + Math.cos(a + k * Math.PI) * 26], 1.6, '#ffb040', glow(0.1), 'box');
        }
      };
    });

    /* The Keep's catapult: winds itself down, and lobs a snowball into the
       town every so often on principle. */
    Rigs.register('icederby_catapult', function (spec) {
      var p = spec.p, q = spec.target_p, CYC = 34, st = { shot: -1, hit: -1, wave: -100 };
      var yaw = Math.atan2(q[0] - p[0], q[2] - p[2]);
      return {
        radius: 120,
        update: function (dt, t, ctx) {
          var n = Math.floor(t / CYC), u = t - n * CYC;
          if (u > 20 && u < 20.3 && st.shot !== n) { st.shot = n; if (ctx.sound && viewerNear(ctx, p, 110)) ctx.sound('ll_icederby_twang', p, 0.9); }
          if (u > 23.2 && u < 23.5 && st.hit !== n) { st.hit = n; if (ctx.sound && viewerNear(ctx, q, 90)) ctx.sound('ll_icederby_thud', q, 0.7); }
        },
        draw: function (pen, t) {
          if (pen.away(p) > 320) return;
          var u = t % CYC, a = u < 20 ? -1.25 + Math.max(0, 1 - u / 12) * 1.9 : (u < 20.25 ? -1.25 + (u - 20) / 0.25 * 1.95 : 0.7);
          var f = child(frame(p, yaw), [0, 0, 0], a, 0, 0);
          pen.part(f, 'box', [0, 2.6, 0], [0.7, 7.4, 0.7], '#8a5a34'); pen.part(f, 'box', [0, 6.4, 0], [2.4, 0.6, 2.0], '#5a3a22'); pen.part(f, 'box', [0, -1.0, 0], [2.0, 1.4, 1.6], STEEL, METAL);
          if (u > 12 && u < 20.2) pen.part(f, 'box', [0, 7.3, 0], [1.8, 1.8, 1.8], SNOW);
          var g = (u - 20.2) / 3.0;
          if (g > 0 && g < 1) pen.part(frame([lerp(p[0], q[0], g), lerp(p[1] + 6, q[1], g) + Math.sin(g * Math.PI) * 26, lerp(p[2], q[2], g)], t * 4), 'box', [0, 0, 0], [1.9, 1.9, 1.9], SNOW);
          var h = u - 23.2;
          if (h > 0 && h < 1.2) for (var k = 0; k < 12; k++) { var an = k / 12 * TAU, r = (4 + hash(k) * 5) * h; pen.part(frame([q[0] + Math.cos(an) * r, q[1] + Math.max(0.2, 7 * h - 8 * h * h), q[2] + Math.sin(an) * r], k), 'box', [0, 0, 0], [1.0 - h * 0.6, 1.0 - h * 0.6, 1.0 - h * 0.6], SNOW); }
        }
      };
    });

    /* ------------------------------------------------- the south of the lake
       The plane's propeller, still trying; its lamps; the spit of a wire. */
    Rigs.register('icederby_prop', function (spec) {
      var p = spec.p, L = spec.points || [], CYC = 11, st = { n: -1 };
      return {
        radius: 80,
        update: function (dt, t, ctx) { var n = Math.floor(t / CYC); if (t - n * CYC < 0.3 && st.n !== n) { st.n = n; if (ctx.sound && viewerNear(ctx, p, 70)) { ctx.sound('ll_icederby_putt', p, 1.0); } } },
        draw: function (pen, t) {
          var n = Math.floor(t / CYC), u = t - n * CYC, k;
          var a = n * 2.1 + (u < 2.4 ? (1 - Math.pow(1 - u / 2.4, 3)) * 2.1 + Math.sin(u * 9) * 0.1 * (2.4 - u) : 2.1);
          var f = child(frame(p, 0), [0, 0, 0], 0, 0, a);
          pen.part(f, 'box', [0, 0, -0.3], [1.3, 1.3, 1.4], RED); pen.part(f, 'box', [0, 3.0, 0], [1.0, 5.0, 0.3], DARK); pen.part(f, 'box', [0, -2.6, 0], [1.0, 4.0, 0.3], DARK); pen.part(f, 'box', [0, 5.2, 0], [1.02, 0.8, 0.32], YELLOW);
          if (u < 3) for (k = 0; k < 6; k++) { var v = clamp(u / 3 - k * 0.05, 0, 1), s = 0.8 + v * 3.4; pen.part(frame([p[0] + 2 + Math.sin(k * 2) * v * 3, p[1] + 1.4 + v * 9, p[2] + 2 + k * 0.4], k), 'box', [0, 0, 0], [s, s, s], '#6a7284', { a: 0.5 * (1 - v) }); }
          for (k = 0; k < L.length; k++) { var on = Math.floor(t * 1.4 + k * 0.5) % 2; pen.part(frame(L[k], 0), 'box', [0, 0, 0], [1.1, 1.1, 1.1], on ? (k ? '#ffffff' : '#ff3a2a') : '#5a2420', on ? NEON : null); }
        }
      };
    });
    var YELLOW = '#ffce3a';

    /* The yeti's head.  It turns to look at you -- but only while you are
       looking at something else. */
    Rigs.register('icederby_yeti', function (spec) {
      var p = spec.p, st = { yaw: Math.PI, seen: false };
      return {
        radius: 40,
        update: function (dt, t, ctx) {
          var v = viewer(ctx), want = Math.PI;
          if (v) {
            var dx = p[0] - v.eye[0], dz = p[2] - v.eye[2], d = Math.hypot(dx, dz) || 1, look = v.dir || [0, 0, 1];
            st.seen = (dx * look[0] + dz * look[2]) / d > 0.62;
            if (d < 90) want = Math.atan2(-dx, -dz);
          }
          if (!st.seen) st.yaw = approachAngle(st.yaw, want, 1.6, dt);
        },
        draw: function (pen, t) {
          var f = frame(p, st.yaw), I = { m: 'neon', dec: 'icederby_ice', dw: true }, c = '#58b8dc';
          pen.part(f, 'box', [0, 2.6, 0], [6.4, 6.2, 5.6], c, I); pen.part(f, 'box', [0, 6.0, -0.2], [4.6, 1.2, 4.6], '#8adcf0', I);
          pen.part(f, 'box', [0, 3.6, 2.9], [5.4, 0.9, 0.8], '#8adcf0', I); pen.part(f, 'box', [0, 1.0, 3.0], [3.6, 1.7, 1.0], '#8adcf0', I);
          pen.part(f, 'box', [0, 0.9, 3.54], [2.4, 0.8, 0.1], '#0c2a5a');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 1.3, 2.7, 2.86], [1.2, 0.8, 0.12], st.seen ? '#d4f4ff' : '#ffe08a', NEON);
            pen.part(f, 'box', [s * 0.8, 1.2, 3.62], [0.4, 0.7, 0.12], '#ffffff', NEON); pen.part(f, 'box', [s * 3.4, 3.0, 0], [0.7, 1.6, 1.6], '#8adcf0', I);
          }
        }
      };
    });

    /* STILL LIFE.  He is not as still as all that. */
    Rigs.register('icederby_still', function (spec) {
      var p = spec.p, st = { moan: 0, near: 0 };
      return {
        radius: 30,
        update: function (dt, t, ctx) {
          var q = nearest(people(ctx), p, 18); st.near = approach(st.near, q ? 1 : 0, 1.5, dt);
          if (q && t - st.moan > 9) { st.moan = t; if (ctx.sound && viewerNear(ctx, p, 40)) ctx.sound('ll_icederby_moan', p, 0.4); }
        },
        draw: function (pen, t) {
          if (pen.away(p) > 120) return;
          var blink = (t % 4.7) < 0.24 || (t % 11) < 0.2;
          for (var s = -1; s <= 1; s += 2) pen.part(frame([p[0] + s * 0.35, p[1], p[2]], 0), 'box', [0, 0, 0.02], [0.44, blink ? 0.1 : 0.42, 0.06], blink ? '#4a8a3a' : '#f4ffd8', blink ? null : NEON);
          if (!blink) for (s = -1; s <= 1; s += 2) pen.part(frame([p[0] + s * 0.35 + Math.sin(t * 0.8) * 0.08, p[1], p[2]], 0), 'box', [0, 0, 0.07], [0.18, 0.22, 0.04], '#141414');
          for (var k = 0; k < 4; k++) { var v = (t * 0.4 + k / 4) % 1; pen.part(frame([p[0] + Math.sin(k * 4) * 0.8, p[1] - 0.6 + v * 2.8, p[2] + 0.5], 0), 'box', [0, 0, 0], [0.18, 0.18, 0.18], '#e4ffff', glow(0.8 * (1 - v))); }
          if (st.near > 0.1) pen.part(frame([p[0] + Math.sin(t * 3) * 0.04, p[1] - 0.4, p[2] + 3.24], 0), 'box', [0, 0, 0], [3.6, 3.6, 0.06], '#ffffff', { a: -1, m: 'neon', dec: 'icederby_crack2' });
        }
      };
    });

    /* A snowflake the size of a door, turning over the palace gate. */
    Rigs.register('icederby_flake', function (spec) {
      var p = spec.p;
      return {
        radius: 40,
        draw: function (pen, t) {
          var pulse = 0.72 + Math.sin(t * 1.7) * 0.2, f = child(frame([p[0], p[1] + Math.sin(t * 0.9) * 0.4, p[2]], Math.sin(t * 0.5) * 0.5), [0, 0, 0], 0, 0, t * 0.22);
          for (var k = 0; k < 6; k++) {
            var g = child(f, [0, 0, 0], 0, 0, k / 6 * TAU), c = k % 2 ? '#8af0ff' : '#c8a8ff';
            pen.part(g, 'box', [0, 2.2, 0], [0.42, 4.0, 0.42], c, glow(pulse));
            for (var s = -1; s <= 1; s += 2) { pen.part(child(g, [0, 1.9, 0], 0, 0, s * 0.9), 'box', [0, 0.8, 0], [0.32, 1.6, 0.32], c, glow(pulse)); pen.part(child(g, [0, 3.1, 0], 0, 0, s * 0.9), 'box', [0, 0.55, 0], [0.28, 1.1, 0.28], c, glow(pulse)); }
          }
          pen.part(f, 'box', [0, 0, 0], [1.0, 1.0, 0.6], '#ffffff', NEON);
        }
      };
    });

    /* On the throne: a queen in ice, who lifts her chin as you come up the
       carpet and follows you round the room; over it, the chandelier. */
    Rigs.register('icederby_queen', function (spec) {
      var p = spec.p, c = spec.crystal_p, st = { yaw: 0, wake: 0 };
      return {
        radius: 60,
        update: function (dt, t, ctx) {
          var q = nearest(people(ctx), p, 50);
          st.wake = approach(st.wake, q ? 1 : 0, 0.9, dt);
          if (q) st.yaw = approachAngle(st.yaw, clamp(Math.atan2(q[0] - p[0], q[2] - p[2]), -1.2, 1.2), 1.8, dt);
        },
        draw: function (pen, t) {
          if (pen.away(p) > 190) return;
          var F = global.LastLightFolk, k, i, f = frame([p[0], p[1] - 2.0, p[2] + 0.4], 0);
          if (F) F.person(F.ghost(pen, 0.62 + st.wake * 0.2), child(f, [0, 0, 0], 0, 0, 0, 1.24), {
            sit: 'chair', seat: 1.62, t: t, nod: 0.36 - st.wake * 0.5, turn: st.yaw * st.wake * 0.8, aimR: [-1.9, 0.9, 1.1], aimL: [1.9, 0.8, 1.0],
            hat: function (pen2, h) { for (var j = 0; j < 7; j++) { var a = j / 7 * TAU; pen2.part(h, 'box', [Math.sin(a) * 0.74, 0.3 + (j % 2) * 0.12, Math.cos(a) * 0.72], [0.22, 0.9 + (j % 2) * 0.4, 0.22], '#c8a8ff', NEON); } pen2.part(h, 'box', [0, -0.06, 0], [1.62, 0.26, 1.58], '#ffe08a', NEON); },
            hold: function (pen2, h) { pen2.part(h, 'box', [0, 1.2, 0.1], [0.16, 5.0, 0.16], '#dff8ff', NEON); pen2.part(child(h, [0, 3.9, 0.1], 0, t, 0.78), 'box', [0, 0, 0], [0.9, 0.9, 0.9], '#c8a8ff', NEON); }
          });
          for (k = 0; k < 6; k++) { var v = (t * 0.25 + k / 6) % 1, a = k * 1.05 + t * 0.4; pen.part(frame([p[0] + Math.cos(a) * 3.6, p[1] - 2 + v * 9, p[2] + Math.sin(a) * 2.4], a), 'box', [0, 0, 0], [0.24, 0.24, 0.24], '#ffffff', glow(Math.sin(v * Math.PI))); }
          for (k = 0; k < 3; k++) {
            var r = 6.4 - k * 2.0, n = 10 - k * 2, y = -k * 1.5, dir = k % 2 ? -1 : 1;
            for (i = 0; i < n; i++) {
              var b2 = i / n * TAU + t * 0.14 * dir, h = 1.7 + (i % 2) * 0.8;
              pen.part(frame([c[0] + Math.cos(b2) * r, c[1] + y, c[2] + Math.sin(b2) * r], b2), 'box', [0, -h / 2, 0], [0.5, h, 0.5], [CYAN, '#c8a8ff', '#ffffff'][(i + k) % 3], glow(0.8));
            }
            if (k < 2) for (i = 0; i < 4; i++) pen.rod([c[0], c[1] + 3.4, c[2]], [c[0] + Math.cos(i / 4 * TAU) * r, c[1] + y, c[2] + Math.sin(i / 4 * TAU) * r], 0.12, '#dff4ff', null, 'box');
          }
        }
      };
    });

    /* The ice harvest, carrying on by itself: blocks riding the hoist up to
       the barn, blocks afloat in the channel, bumping. */
    Rigs.register('icederby_hoist', function (spec) {
      var a = spec.from_p, b2 = spec.to_p, A = spec.area, I = { a: 0.88, dec: 'icederby_ice', dw: true };
      return {
        radius: 90,
        draw: function (pen, t) {
          var k, v;
          for (k = 0; k < 5; k++) {
            v = (t * 0.07 + k / 5) % 1; var q = mix3(a, b2, v);
            pen.part(child(frame([q[0], q[1] + 1.0, q[2]], 0), [0, 0, 0], -1.02 + smooth((v - 0.86) * 8) * 1.02, 0, 0), 'box', [0, 0, 0], [3.4, 3.0, 1.8], '#a8e8fa', I);
          }
          for (v = -1; v <= 1; v += 2) pen.rod([a[0] + v * 1.3, a[1], a[2]], [b2[0] + v * 1.3, b2[1], b2[2]], 0.24, STEEL, METAL, 'box');
          for (k = 0; k < 9; k++) {
            var s = hash(k * 4), z = A[2] + 6 + ((s * 88 + t * (0.5 + s * 0.4)) % (A[3] - A[2] - 12)), x = (A[0] + A[1]) / 2 + (hash(k * 9) - 0.5) * 15;
            pen.part(child(frame([x, -0.85 + Math.sin(t * 0.9 + k) * 0.16, z], hash(k) * 3 + Math.sin(t * 0.2 + k) * 0.3), [0, 0, 0], Math.sin(t * 0.7 + k) * 0.05, 0, Math.cos(t * 0.8 + k) * 0.05), 'box', [0, 0, 0], [4.2, 1.7, 4.2], k % 2 ? '#a8e8fa' : '#c8f2fc', I);
          }
        }
      };
    });

    /* The Groaner: cracks that light up blue along its foot, run, and go out
       with a noise; all of them together at the horn, or for a Tank. */
    Rigs.register('icederby_cracks', function (spec) {
      var pts = spec.points || [], st = { all: -100, heard: -1 };
      function fire(i, t) { var c = 21 + hash(i) * 14, u = (t + hash(i * 3) * c) % c; return u < 3 ? Math.sin(u / 3 * Math.PI) : 0; }
      return {
        radius: 420,
        event: function (kind, msg, ctx) { if (kind === 'lure' || kind === 'roar') { st.all = Rigs.clock(); if (ctx && ctx.sound && pts.length) ctx.sound('ll_icederby_groan', pts[Math.floor(pts.length / 2)], 1.0); } },
        update: function (dt, t, ctx) {
          var n = Math.floor(t / 23);
          if (n !== st.heard) { st.heard = n; var p = pts[n % pts.length]; if (p && ctx.sound && viewerNear(ctx, p, 130)) ctx.sound(n % 3 ? 'll_icederby_crack' : 'll_icederby_groan', p, 0.8); }
        },
        draw: function (pen, t) {
          var all = t - st.all < 5 ? Math.sin(clamp((t - st.all) / 5, 0, 1) * Math.PI) : 0;
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i], k = Math.max(all, fire(i, t));
            if (k < 0.04 || pen.away(p) > 260) continue;
            var x = p[0] - 6, y = p[1] - 1.0, last = [x, y, p[2]];
            for (var j = 1; j <= 7; j++) {
              var q = [x + j * 1.8 * (0.4 + k * 0.6), y + 0.4 + hash(i * 7 + j) * 3.4, p[2] + 0.2 + Math.sin(j * 2.3 + i) * 0.5];
              pen.rod(last, q, 0.16 + k * 0.24, '#8af8ff', glow(0.4 + k * 0.6), 'box');
              last = q;
            }
            pen.part(frame([p[0], 0.98, p[2] + 6], 0), 'box', [0, 0, 0], [12 + k * 10, 12 + k * 10, 0.04], '#ffffff', { rx: -Math.PI / 2, m: 'neon', a: -1, dec: 'icederby_glow_cyan' });
          }
        }
      };
    });

    /* ------------------------------------------------------ on the open ice
       One of the infected, on skates, who cannot stop: figures of eight on
       the old pond, arms going. */
    Rigs.register('icederby_skater', function (spec) {
      var A = spec.area, y = spec.p[1], cx = spec.p[0], cz = spec.p[2], rx = (A[1] - A[0]) / 2 - 5, rz = (A[3] - A[2]) / 2 - 5, st = { s: 0 };
      function at(u) { return [cx + Math.sin(u) * rx, y, cz + Math.sin(u * 2) * rz * 0.86]; }
      return {
        radius: 60,
        update: function (dt, t, ctx) { var p = at(t * 0.62); if (t - st.s > 1.9 && ctx.sound && viewerNear(ctx, p, 40)) { st.s = t; ctx.sound(Math.floor(t) % 4 ? 'll_icederby_scrape' : 'll_icederby_moan', p, 0.6); } },
        draw: function (pen, t) {
          var u = t * 0.62, a = at(u), b2 = at(u + 0.02), b3 = at(u + 0.12), yaw = Math.atan2(b2[0] - a[0], b2[2] - a[2]), next = Math.atan2(b3[0] - b2[0], b3[2] - b2[2]);
          if (pen.away(a) > 230) return;
          var turn = next - yaw; while (turn > Math.PI) turn -= TAU; while (turn < -Math.PI) turn += TAU;
          var spin = t % 19 < 1.6 ? (t % 19) / 1.6 * TAU * 2 : 0, wob = Math.sin(t * 5.3);
          var f = child(frame(a, yaw + spin), [0, 0, 0], 0.18 + wob * 0.08, 0, clamp(-turn * 0.9, -0.5, 0.5));
          var st1 = Math.sin(t * 2.6) * 0.4;
          for (var s = -1; s <= 1; s += 2) {
            var leg = child(f, [s * 0.55, 2.2, 0], st1 * s, 0, s * (0.12 + Math.max(0, st1 * s) * 0.4));
            pen.part(leg, 'box', [0, -0.9, 0], [0.95, 1.8, 0.95], '#1c2c5c'); pen.part(leg, 'box', [0, -1.7, 0.2], [0.9, 0.5, 1.3], WHITE); pen.part(leg, 'box', [0, -2.05, 0.2], [0.16, 0.26, 1.8], STEEL, METAL);
            var arm = child(f, [s * 1.3, 4.1, 0], Math.sin(t * 6 + s) * 0.5, 0, s * (1.3 + Math.sin(t * 7.3 + s * 2) * 0.4));
            pen.part(arm, 'box', [0, -0.8, 0], [0.8, 1.6, 0.8], '#ff6fae'); pen.part(arm, 'box', [0, -1.8, 0], [0.7, 0.7, 0.7], SKIN);
          }
          pen.part(f, 'box', [0, 3.3, 0], [2.0, 2.3, 1.1], '#ff6fae'); pen.part(f, 'box', [0, 2.2, 0], [2.9, 0.4, 2.2], '#ffb8d8');
          var h = child(f, [0, 4.6, 0], -0.2 + Math.sin(t * 3.1) * 0.15, Math.sin(t * 1.3) * 0.5, Math.sin(t * 2.2) * 0.2);
          pen.part(h, 'box', [0, 0.7, 0], [1.46, 1.4, 1.4], SKIN); pen.part(h, 'box', [0, 1.5, -0.1], [1.6, 0.4, 1.5], '#7a4a22'); pen.part(h, 'box', [0, 1.5, -1.0], [0.8, 0.8, 0.8], '#7a4a22');
          for (s = -1; s <= 1; s += 2) pen.part(h, 'box', [s * 0.34, 0.86, 0.71], [0.24, 0.24, 0.04], '#141414');
          pen.part(h, 'box', [0, 0.36, 0.71], [0.44, 0.5, 0.04], '#3a1010');
          for (var k = 1; k < 6; k++) { var q = at(u - k * 0.05); pen.part(frame([q[0], y + 0.06, q[2]], yaw), 'box', [0, 0, 0], [0.2, 0.03, 1.7], '#e8fbff', glow(0.8 - k * 0.13)); }
        }
      };
    });

    /* The runaway: a snowmobile with its throttle stuck, up and down the
       trail with nobody on it, its headlamp a long white bar. */
    Rigs.register('icederby_runaway', function (spec) {
      var x0 = spec.x0, x1 = spec.x1, y = spec.p[1], z = spec.p[2], CYC = 40, st = { h: 0 };
      function at(t) {
        var u = t % CYC, half = CYC / 2, back = u >= half, v = (u % half) / half, k = clamp(v / 0.3, 0, 1);
        if (v > 0.3) return null;                      // off the end of it, behind the trees
        return { x: back ? lerp(x1, x0, k) : lerp(x0, x1, k), yaw: back ? -Math.PI / 2 : Math.PI / 2, z: z + (back ? 2.6 : -2.6), k: k };
      }
      return {
        radius: 90,
        update: function (dt, t, ctx) { var q = at(t); if (q && t - st.h > 1.3) { st.h = t; if (ctx.sound && viewerNear(ctx, [q.x, y, q.z], 100)) ctx.sound('ll_icederby_sled', [q.x, y, q.z], 0.9); } },
        draw: function (pen, t) {
          var q = at(t); if (!q) return;
          var fade = Math.min(1, q.k * 12, (1 - q.k) * 12), hop = Math.abs(Math.sin(q.x * 0.21)) * 0.7;
          var f = child(frame([q.x, y + hop, q.z], q.yaw), [0, 0, 0], Math.cos(q.x * 0.21) * -0.14, 0, Math.sin(t * 13) * 0.03, 0.4 + fade * 0.6);
          for (var s = -1; s <= 1; s += 2) { pen.part(f, 'box', [s * 1.3, 0.25, 3.0], [0.5, 0.5, 4.4], DARK); pen.part(f, 'box', [s * 1.3, 0.8, 5.1], [0.5, 1.0, 0.4], DARK); }
          pen.part(f, 'box', [0, 0.8, -1.6], [1.5, 1.6, 6.0], DARK); pen.part(f, 'box', [0, 2.0, 2.0], [2.8, 1.7, 3.8], '#8a4ad8'); pen.part(f, 'box', [0, 1.6, 4.1], [2.2, 1.2, 1.0], '#8a4ad8');
          pen.part(f, 'box', [0, 2.2, -1.5], [1.6, 1.0, 4.4], '#1c1c28'); pen.part(child(f, [0, 3.0, 1.4], -0.5, Math.sin(t * 9) * 0.3, 0), 'box', [0, 0.5, 0], [3.0, 0.24, 0.24], STEEL, METAL);
          pen.part(f, 'box', [0, 2.2, 4.66], [1.4, 0.7, 0.1], '#fffbe0', NEON);
          var a = point(f, [0, 2.2, 4.8]), b2 = point(f, [0, 0.4, 40]);
          pen.rod(a, b2, 3.4, '#fff8d8', glow(0.08 * fade), 'box'); pen.rod(a, mix3(a, b2, 0.5), 1.8, '#fffce8', glow(0.13 * fade), 'box');
          for (var k = 0; k < 9; k++) { var v = (t * 3 + k / 9) % 1, w = point(f, [Math.sin(k * 5) * (1 + v * 2.6), 0.6 + v * 3.4, -4.6 - v * 9]); pen.part(frame(w, k), 'box', [0, 0, 0], [0.6 + v * 1.7, 0.6 + v * 1.7, 0.6 + v * 1.7], '#ffffff', { a: 0.55 * (1 - v) * fade }); }
        }
      };
    });

    /* The crowd: the snowmen's heads, following whatever is nearest to them
       on the ice, and jumping off their shoulders when a wave is beaten. */
    Rigs.register('icederby_fans', function (spec) {
      var pts = spec.points || [], st = { clear: -100, lure: -100, yaw: [] }, C = [RED, BLUE, GOLD, '#2fae66', '#ff8a2a'];
      return {
        radius: 80,
        event: function (kind) { if (kind === 'cleared') st.clear = Rigs.clock(); if (kind === 'lure') st.lure = Rigs.clock(); },
        update: function (dt, t, ctx) {
          var z = dead(ctx), h = people(ctx);
          for (var i = 0; i < pts.length; i++) {
            var q = nearest(z, pts[i], 60) || nearest(h, pts[i], 50) || [spec.p[0] + Math.sin(t * 0.18) * 40, 0, spec.p[2] + Math.cos(t * 0.18) * 14];
            st.yaw[i] = approachAngle(st.yaw[i] || 0, Math.atan2(q[0] - pts[i][0], q[2] - pts[i][2]), 2.4, dt);
          }
        },
        draw: function (pen, t) {
          var joy = Math.max(t - st.clear < 7 ? 1 : 0, t - st.lure < 5 ? 0.5 : 0);
          for (var i = 0; i < pts.length; i++) {
            var p = pts[i];
            if (pen.away(p) > 240) continue;
            var hop = joy * Math.abs(Math.sin(t * 7 + i * 1.3)) * 1.5, f = child(frame([p[0], p[1] + hop, p[2]], st.yaw[i] || 0), [0, 0, 0], 0, 0, Math.sin(t * 1.2 + i) * 0.07);
            pen.part(f, 'box', [0, 0.95, 0], [1.9, 1.8, 1.8], '#f2f8ff');
            for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.42, 1.25, 0.92], [0.26, 0.3, 0.1], DARK);
            pen.part(f, 'box', [0, 0.9, 1.2], [0.28, 0.28, 0.9], '#ff8a2a');
            if (joy) pen.part(f, 'box', [0, 0.4, 0.92], [0.7, 0.4, 0.08], '#3a1a22'); else pen.part(f, 'box', [0, 0.44, 0.92], [0.7, 0.12, 0.08], DARK);
            if (i % 3 === 0) { pen.part(f, 'box', [0, 1.95, 0], [2.6, 0.2, 2.5], DARK); pen.part(f, 'box', [0, 2.6, 0], [1.6, 1.3, 1.5], DARK); }
            else { pen.part(f, 'box', [0, 2.0, 0], [2.0, 0.6, 1.9], C[i % 5]); pen.part(f, 'box', [0, 2.6, 0], [0.7, 0.7, 0.7], WHITE); }
            if (i % 4 === 1) { var g = child(frame([p[0], p[1] - 1.4, p[2]], st.yaw[i] || 0), [1.7, 0, 0.2], Math.sin(t * (2 + joy * 6) + i) * 0.3, 0, -0.3 - joy * 0.3); pen.part(g, 'box', [0, 1.6, 0], [1.5, 2.2, 0.5], GOLD); pen.part(g, 'box', [0.1, 3.3, 0], [0.5, 1.6, 0.45], GOLD); }
          }
        }
      };
    });

    /* A periscope.  It comes up through a hole, has a good look round, finds
       you, and thinks better of it. */
    Rigs.register('icederby_periscope', function (spec) {
      var p = spec.p, CYC = 29, st = { shy: 0, yaw: 0 };
      return {
        radius: 30,
        update: function (dt, t, ctx) {
          var q = nearest(people(ctx), p, 46), close = nearest(people(ctx), p, 15);
          st.shy = approach(st.shy, close ? 1 : 0, close ? 7 : 0.5, dt);
          st.yaw = q ? approachAngle(st.yaw, Math.atan2(q[0] - p[0], q[2] - p[2]), 1.5, dt) : st.yaw + dt * 0.7;
        },
        draw: function (pen, t) {
          if (pen.away(p) > 170) return;
          var u = t % CYC, up = smooth(u / 2.5) * (1 - smooth((u - 22) / 1.6)) * (1 - st.shy);
          if (up < 0.03) return;
          var f = frame([p[0], p[1] - 5.6 + up * 5.4, p[2]], st.yaw);
          pen.part(f, 'box', [0, 2.4, 0], [1.1, 5.4, 1.1], '#5a6a5a', METAL); pen.part(f, 'box', [0, 5.4, 0.3], [1.5, 1.3, 2.2], '#5a6a5a', METAL);
          pen.part(f, 'box', [0, 5.4, 1.44], [1.1, 0.9, 0.12], '#9af0ff', NEON); pen.part(f, 'box', [Math.sin(t * 1.3) * 0.2, 5.4, 1.52], [0.4, 0.5, 0.06], DARK);
          for (var k = 0; k < 4; k++) { var a = k / 4 * TAU + t; pen.part(frame([p[0] + Math.cos(a) * 1.1, p[1] + 0.5 + Math.abs(Math.sin(t * 3 + k)) * 0.2, p[2] + Math.sin(a) * 1.1], a), 'box', [0, 0, 0], [0.4, 0.3, 0.4], '#c8ffee', glow(0.7)); }
        }
      };
    });
  }

  // ==================================================== what they wear here
  /* The derby's dead, in what they had on for the coldest night of the year:
     the classic; a competitor in her parka, number and all; the Harrow
     Haddocks' defence; a man in a hat with ear flaps; a figure skater; the
     Trout (the mascot, or most of him); a judge with his ribbon; an ice
     carver in goggles.  (The second, fifth and eighth are women.) */
  var Zombies = global.Zombies;
  if (Zombies && Zombies.wardrobe) {
    var D = Zombies.dress, CLASSIC = D.CLASSIC, shirt = D.shirt, pants = D.pants, hat = D.hat;
    Zombies.wardrobe('icederby', [
      CLASSIC,
      { shirt: shirt('#e8622a', '#e8622a', { stripe: '#1c2c5c', hood: true }), pants: pants('#1c2c5c'),
        hat: hat([{ t: 'box', p: [0, -0.62, -0.1], s: [1.9, 1.7, 1.6], c: '#e8622a' }, { t: 'box', p: [0, -0.6, 0.72], s: [1.96, 1.76, 0.2], c: '#f4ead8' },
                  { t: 'box', p: [0, -0.6, 0.84], s: [1.34, 1.2, 0.1], c: '#7fb069' }, { t: 'box', p: [-0.3, -0.42, 0.9], s: [0.22, 0.22, 0.04], c: '#141414' },
                  { t: 'box', p: [0.3, -0.42, 0.9], s: [0.22, 0.22, 0.04], c: '#141414' }, { t: 'box', p: [0, -0.92, 0.9], s: [0.42, 0.44, 0.04], c: '#3a1010' },
                  { t: 'box', p: [0, -2.3, 0.62], s: [1.0, 0.8, 0.06], c: '#ffffff' }, { t: 'box', p: [0, -2.3, 0.66], s: [0.5, 0.5, 0.04], c: '#c8242a' }]) },
      { shirt: shirt('#1c5aa8', '#1c5aa8', { stripes: 3, stripe: '#ffffff' }), pants: pants('#c8242a', { stripe: '#ffffff' }),
        hat: hat([{ t: 'rbox', p: [0, -0.1, -0.04], s: [1.8, 0.9, 1.8], c: '#c8242a' }, { t: 'box', p: [0, -0.46, 0.86], s: [1.5, 0.08, 0.08], c: '#c8d2e0', m: 'metal' },
                  { t: 'box', p: [0, -0.8, 0.86], s: [1.5, 0.08, 0.08], c: '#c8d2e0', m: 'metal' }, { t: 'box', p: [0, -0.7, 0.88], s: [0.08, 0.7, 0.08], c: '#c8d2e0', m: 'metal' },
                  { t: 'box', p: [-0.92, -0.7, 0.2], s: [0.12, 0.9, 0.9], c: '#c8242a' }, { t: 'box', p: [0.92, -0.7, 0.2], s: [0.12, 0.9, 0.9], c: '#c8242a' }]) },
      { shirt: shirt('#a8322a', '#a8322a', { weave: 'flannel' }), pants: pants('#5a4632', { weave: 'canvas' }),
        hat: hat([{ t: 'rbox', p: [0, -0.02, 0], s: [1.8, 0.8, 1.74], c: '#6a4426' }, { t: 'box', p: [0, 0.0, 0.84], s: [1.5, 0.66, 0.24], c: '#d8b888' },
                  { t: 'box', p: [-0.94, -0.72, -0.05], s: [0.3, 1.3, 1.0], c: '#d8b888' }, { t: 'box', p: [0.94, -0.72, -0.05], s: [0.3, 1.3, 1.0], c: '#d8b888' }]) },
      { shirt: shirt('#4ad8e8', '#8af0f4', { weave: 'sequins' }), pants: pants('#f4e4d8'),
        hat: hat([{ t: 'box', p: [0, -3.55, 0], s: [2.9, 0.24, 2.3], c: '#8af0f4' }, { t: 'box', p: [0, -3.75, 0], s: [3.5, 0.2, 2.8], c: '#4ad8e8' },
                  { t: 'box', p: [0, 0.05, 0], s: [1.62, 0.3, 1.58], c: '#7a4a22' }, { t: 'box', p: [0, 0.4, -0.5], s: [0.9, 0.8, 0.9], c: '#7a4a22' },
                  { t: 'box', p: [0, 0.12, 0.62], s: [0.9, 0.24, 0.3], c: '#ffe08a', m: 'metal' }]) },
      { shirt: shirt('#6aae7a', '#6aae7a', { decal: 'icederby_spots' }), pants: pants('#ff8aa0'),
        hat: hat([{ t: 'box', p: [0, 0.5, 0.2], s: [2.3, 1.5, 3.0], c: '#6aae7a' }, { t: 'box', p: [0, 0.36, 1.9], s: [1.9, 0.9, 0.8], c: '#5a9a6a' },
                  { t: 'box', p: [0, -0.16, 1.7], s: [1.8, 0.24, 1.2], c: '#f4c8b8' }, { t: 'box', p: [-1.18, 0.8, 0.9], s: [0.14, 0.7, 0.7], c: '#ffffff' },
                  { t: 'box', p: [1.18, 0.8, 0.9], s: [0.14, 0.7, 0.7], c: '#ffffff' }, { t: 'box', p: [-1.26, 0.8, 1.0], s: [0.06, 0.34, 0.34], c: '#141414' },
                  { t: 'box', p: [1.26, 0.8, 1.0], s: [0.06, 0.34, 0.34], c: '#141414' }, { t: 'box', p: [0, 1.6, -0.2], s: [0.3, 0.9, 1.6], c: '#ff8aa0' },
                  { t: 'box', p: [0, -2.4, -0.8], s: [0.4, 2.2, 0.8], c: '#ff8aa0' }]) },
      { shirt: shirt('#23283a', '#23283a', { decal: 'tux' }), pants: pants('#23283a'),
        hat: hat([{ t: 'box', p: [0, 0.02, 0], s: [2.5, 0.16, 2.4], c: '#23283a' }, { t: 'box', p: [0, 0.62, 0], s: [1.6, 1.1, 1.5], c: '#23283a' },
                  { t: 'box', p: [0, 0.24, 0], s: [1.66, 0.28, 1.56], c: '#c8a030' }, { t: 'box', p: [0.52, -1.9, 0.62], s: [0.8, 0.8, 0.12], c: '#2a6ae0' },
                  { t: 'box', p: [0.52, -1.9, 0.7], s: [0.4, 0.4, 0.08], c: '#ffffff' }, { t: 'box', p: [0.36, -2.7, 0.62], s: [0.24, 0.9, 0.08], c: '#2a6ae0' },
                  { t: 'box', p: [0.7, -2.6, 0.62], s: [0.24, 0.7, 0.08], c: '#2a6ae0' }]) },
      { shirt: shirt('#e8f0fa', '#c8d8ee', { hood: true }), pants: pants('#7a94b8', { weave: 'patched_denim' }),
        hat: hat([{ t: 'rbox', p: [0, 0.02, 0], s: [1.76, 0.6, 1.7], c: '#2fae66' }, { t: 'box', p: [0, 0.5, 0], s: [0.5, 0.5, 0.5], c: '#ffffff' },
                  { t: 'box', p: [0, -0.32, 0.78], s: [1.5, 0.46, 0.24], c: '#ff8a2a' }, { t: 'box', p: [0, -0.32, 0.92], s: [1.24, 0.3, 0.06], c: '#8af0ff', m: 'glass' },
                  { t: 'box', p: [0, -2.7, 0.64], s: [1.5, 1.7, 0.1], c: '#6a4a2a' }, { t: 'box', p: [0.4, -2.4, 0.74], s: [0.2, 0.9, 0.1], c: '#c8d2e0', m: 'metal' }]) }
    ]);
  }

  // ==== arrival and picture ====
  /* (Placeholders: the scene and the diorama proper go here.) */
  var Intro = global.AreaIntro;
  if (Intro && Intro.register && Intro.kit) {
    var K = Intro.kit;
    Intro.register('icederby', {
      tagline: 'The coldest night of the year. They are biting.',
      accent: '#5affc0',
      cues: [[0.4, 'll_icederby_groan', 0.9], [2.4, 'll_icederby_horn', 0.7]],
      shakes: [[2.6, 6, 0.6]],
      setup: function (r) {
        var d = { stars: [], floes: [] };
        for (var i = 0; i < 70; i++) d.stars.push([r() * K.VW, r() * 360, 1 + r() * 2]);
        for (i = 0; i < 18; i++) d.floes.push([r() * K.VW, 560 + r() * 320, 80 + r() * 200]);
        return d;
      },
      draw: function (ctx, t, d) {
        var g = ctx.createLinearGradient(0, 0, 0, K.VH);
        g.addColorStop(0, '#0d1856'); g.addColorStop(0.55, '#2f58a6'); g.addColorStop(0.56, '#2a7ab0'); g.addColorStop(1, '#0c3a6c');
        ctx.fillStyle = g; ctx.fillRect(0, 0, K.VW, K.VH);
        ctx.fillStyle = '#ffffff';
        d.stars.forEach(function (s) { ctx.fillRect(s[0], s[1], s[2], s[2]); });
        for (var i = 0; i < 40; i++) {
          var h = 170 + Math.sin(i * 0.5 + t) * 60, a = ctx.createLinearGradient(0, 380 - h, 0, 380);
          a.addColorStop(0, 'rgba(130,110,255,0)'); a.addColorStop(0.8, 'rgba(90,255,170,0.4)'); a.addColorStop(1, 'rgba(90,255,170,0)');
          ctx.fillStyle = a; ctx.fillRect(i * 41, 380 - h + Math.sin(i * 0.3 + t * 0.7) * 34, 40, h);
        }
        ctx.fillStyle = 'rgba(220,246,255,0.35)';
        d.floes.forEach(function (f) { ctx.fillRect(f[0], f[1], f[2], 5); });
      }
    });
  }

  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('ll_icederby', {
      camera: [[24, 16, 46], [0, 6, -20], 58],
      sky: { top: '#0d1856', horizon: '#2f58a6', sun: [0.44, 0.78, -0.52], clouds: 0.08, tint: '#b0d0ff' },
      build: function (parts, k) {
        k.box([0, -0.5, -40], [320, 1, 300], '#4fb4e0', { st: 1 });
        k.box([0, 0.2, -14], [70, 0.4, 40], '#dff0fb');
        k.box([-34, 6, -40], [22, 12, 16], '#c8382e'); k.box([-34, 13, -40], [24, 2, 18], '#e4f1ff');
        k.box([30, 5, -44], [18, 10, 14], '#4a2a7a'); k.box([30, 11, -44], [20, 2, 16], '#e4f1ff');
        k.horde(10, 0, -20, 40, 10, 0, 'icederby', 5);
        k.survivor(4, 14, Math.PI, 0, 0.4); k.survivor(12, 15, Math.PI, 1, 0.4);
      }
    });
  }
})(window);
